import React,{useEffect,useMemo,useRef,useState} from 'react';
import {createRoot} from 'react-dom/client';
import {readBundle} from './import.ts';
import {restore,save,clear} from './storage.ts';
import {syncLatest} from './sync.ts';
import type {Fixture,LinkRow,Snapshot} from './types.ts';
import {marketIndex, marketLabel, selectionLabel, filterResearch, researchGroups} from './markets.ts';
import {MatchDetail} from './match-detail.tsx';
import {sourceFreshness, warsawTime} from './freshness.ts';
import './style.css';
import {QualityAuditView} from './quality-view.tsx';
import {embeddedQuality} from './quality.ts';

const dateFormat=new Intl.DateTimeFormat('pl-PL',{timeZone:'Europe/Warsaw',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit'});
const dayFormat=new Intl.DateTimeFormat('en-CA',{timeZone:'Europe/Warsaw',year:'numeric',month:'2-digit',day:'2-digit'});
function day(s:string){const p=dayFormat.formatToParts(new Date(s));return ['year','month','day'].map(k=>p.find(x=>x.type===k)?.value).join('-');}
const dt=(s:string)=>dateFormat.format(new Date(s));
const pct=(p:number)=>new Intl.NumberFormat('pl-PL',{style:'percent',maximumFractionDigits:1}).format(p);
const odds=(n:number)=>n.toLocaleString('pl-PL',{minimumFractionDigits:2,maximumFractionDigits:2});
const market=marketLabel;
function selection(r:LinkRow){return market(r.market)+' · '+selectionLabel(r.market,r.selection,r.line);}
const quoteStatus:Record<string,string>={archived_research_quote:'Kurs archiwalny',below_minimum_odds:'Odrzucony: poniżej 1,20',missing_verified_quote:'Brak dopasowania',ambiguous_quote:'Niejednoznaczny kurs'};
type Tab='start'|'matches'|'research'|'audit'|'more';
const tabs:[Tab,string,string][]=[['start','⌂','Start'],['matches','▤','Mecze'],['research','◈','Badania'],['audit','▥','Audyt'],['more','⋯','Więcej']];
function Section({title,children}:{title:string;children:React.ReactNode}){return <section className="card"><h2>{title}</h2>{children}</section>;}
function Metric({label,value}:{label:string;value:React.ReactNode}){return <div className="metric"><span>{label}</span><strong>{value}</strong></div>;}
function SnapshotFreshness({snapshot}:{snapshot:Snapshot}){
 const [now,setNow]=useState(Date.now);
 useEffect(()=>{
  const refresh=()=>setNow(Date.now());
  const timer=window.setInterval(refresh,30_000);
  document.addEventListener('visibilitychange',refresh);
  return ()=>{window.clearInterval(timer);document.removeEventListener('visibilitychange',refresh);};
 },[]);
 const {forecast,odds:quotes,audit}=useMemo(()=>sourceFreshness(snapshot,now),[snapshot,now]);
 return <section className="notice historical" aria-labelledby="source-freshness">
  <h2 id="source-freshness">Aktualność pakietu</h2>
  <dl className="source-freshness">
   {([['Prognozy',forecast],['Kursy archiwalne',quotes],['Audyt',audit]] as const).map(([label,item])=><div key={label}>
    <dt>{label}</dt>
    <dd>{item.status}{item.since!==undefined&&<small>{warsawTime.format(item.since)}
     {item.until!==undefined&&item.until!==item.since&&<> – {warsawTime.format(item.until)}</>}</small>}</dd>
   </div>)}
  </dl>
  <small>Daty źródeł w czasie Warszawy. Kursy zarejestrowano przed meczem.</small>
 </section>;
}
function Row({r}:{r:LinkRow}){return <article className="forecast"><div><strong>{selection(r)}</strong><small>{r.lane==='ABC'?'Wariant '+r.variant:'SHADOW'} · {r.model}</small><small>Surowe p: {pct(r.probability)} · ocena: brak</small>{r.quote&&<small>Superbet · {dt(r.quote.captured_at_utc)}</small>}</div><div className="right"><strong>{r.quote?odds(r.quote.price):'—'}</strong><small>{quoteStatus[r.quote_status]||r.quote_status}</small></div></article>;}
function App(){
 const [s,setS]=useState<Snapshot|null>(null),[tab,setTab]=useState<Tab>('start'),[busy,setBusy]=useState(true),[message,setMessage]=useState(''),[error,setError]=useState(false),[selected,setSelected]=useState<string|null>(null),[query,setQuery]=useState(''),[date,setDate]=useState('all'),[kind,setKind]=useState('all'),[lane,setLane]=useState('all'),[quoteMode,setQuoteMode]=useState<'priced'|'all'|'missing'>('priced'),[minP,setMinP]=useState(0),[minOdds,setMinOdds]=useState(1.2),[line,setLine]=useState('all'),[league,setLeague]=useState('all'),[preview,setPreview]=useState(true),[limit,setLimit]=useState(30);
 const file=useRef<HTMLInputElement>(null);
 useEffect(()=>{restore().then(setS).catch(e=>{setError(true);setMessage('Nie można odczytać lokalnej pamięci: '+String(e));}).finally(()=>setBusy(false));},[]);
 const rowsById=useMemo(()=>{const m=new Map<string,LinkRow[]>();for(const r of s?.rows||[]){const list=m.get(r.fixture_id)||[];list.push(r);m.set(r.fixture_id,list);}return m;},[s]);
 const index=useMemo(()=>marketIndex(s),[s]);
 const leagues=useMemo(()=>Array.from(new Set((s?.fixtures||[]).map(f=>f.league))).sort((a,b)=>a.localeCompare(b,'pl')),[s]);
 const dates=useMemo(()=>Array.from(new Set((s?.fixtures||[]).map(f=>day(f.kickoff_utc)))).sort(),[s]);
 const markets=useMemo(()=>Array.from(new Set((s?.rows||[]).map(r=>r.market))).sort(),[s]);
 const fixtureList=useMemo(()=>(s?.fixtures||[]).filter(f=>(date==='all'||day(f.kickoff_utc)===date)&&(league==='all'||f.league===league)&&[f.home,f.away,f.league].join(' ').toLocaleLowerCase('pl').includes(query.toLocaleLowerCase('pl'))).sort((a,b)=>Date.parse(a.kickoff_utc)-Date.parse(b.kickoff_utc)),[s,date,query,league]);
 const lines=useMemo(()=>Array.from(new Set((s?.rows||[]).filter(r=>kind==='all'||r.market===kind).map(r=>String(r.line)))).sort((a,b)=>a==='null'?-1:b==='null'?1:Number(a)-Number(b)),[s,kind]);
 const research=useMemo(()=>filterResearch(s?.rows||[],new Set(fixtureList.map(f=>f.fixture_id)),{market:kind,variant:lane,minProbability:minP/100,minOdds,quoteMode,line}),[s,fixtureList,kind,lane,minP,minOdds,quoteMode,line]);
 const grouped=useMemo(()=>researchGroups(research,fixtureList,preview),[research,fixtureList,preview]);
 const fixture=selected?s?.fixtures.find(f=>f.fixture_id===selected):undefined;
 const ready=s?.readiness;
 const change=(t:Tab)=>{setTab(t);setSelected(null);setLimit(30);};
 async function load(f?:File){if(!f)return;setBusy(true);setMessage('');setError(false);try{if(f.size>100_000_000)throw new Error('Plik przekracza limit 100 MB');const next=await readBundle(await f.arrayBuffer(),s?.manifest);await save(next);setS(next);setDate('all');setLeague('all');setKind('all');setLine('all');setQuery('');setSelected(null);setLimit(30);setTab('start');setMessage('Pakiet zapisany lokalnie.');}catch(e){setError(true);setMessage('Import odrzucony. Dotychczasowe dane pozostają bez zmian. '+(e instanceof Error?e.message:String(e)));}finally{setBusy(false);if(file.current)file.current.value='';}}
 async function sync(){if(busy)return;setBusy(true);setMessage('Pobieranie prywatnego pakietu…');setError(false);try{const next=await syncLatest(s?.manifest,{origin:window.location.origin,fetcher:window.fetch.bind(window),decode:readBundle,save});setS(next);setDate('all');setLeague('all');setKind('all');setLine('all');setQuery('');setSelected(null);setLimit(30);setTab('start');setMessage('Pobrano i zweryfikowano pakiet. Dane zapisane na urządzeniu.');}catch(e){setError(true);setMessage('Synchronizacja nieudana. Poprzednie dane pozostają bez zmian. '+(e instanceof Error?e.message:String(e)));}finally{setBusy(false);}}
 async function remove(){if(!confirm('Usunąć lokalnie zapisany pakiet?'))return;setBusy(true);try{await clear();setS(null);setSelected(null);setTab('start');setError(false);setMessage('Usunięto lokalne dane.');}catch(e){setError(true);setMessage(String(e));}finally{setBusy(false);}}
 function openFixture(f:Fixture){setSelected(f.fixture_id);window.scrollTo(0,0);}
 function filters(){return <div className="filters"><label>Wyszukaj mecz<input type="search" value={query} placeholder="Drużyna lub liga" onChange={e=>{setQuery(e.target.value);setLimit(30);}}/></label><label>Data spotkania<select value={date} onChange={e=>{setDate(e.target.value);setLimit(30);}}><option value="all">Wszystkie daty pakietu</option>{dates.map(d=><option key={d}>{d}</option>)}</select></label><label>Liga<select value={league} onChange={e=>{setLeague(e.target.value);setLimit(30);}}><option value="all">Wszystkie ligi</option>{leagues.map(l=><option key={l}>{l}</option>)}</select></label></div>;}
 return <><header><div className="brand"><span className="mark">M</span><div><h1>MultiModel</h1><small>Panel lokalny · 0.3.0</small></div></div><span className="tag">{s?'Archiwum':'Brak danych'}</span></header><main>
 <input ref={file} type="file" accept=".zip,application/zip" hidden onChange={e=>void load(e.target.files?.[0])}/>
 {message&&<div role="status" className={error?'notice error':'notice'}>{message}</div>}
 {busy&&<div role="status" className="notice">Odczyt lub weryfikacja danych…</div>}
 {s&&<SnapshotFreshness snapshot={s}/>}
 {fixture&&s?<><button className="secondary" onClick={()=>setSelected(null)}>← Wróć</button><MatchDetail fixture={fixture} cutoff={s.manifest.forecast_cutoff_utc} raw={index.raw.get(fixture.fixture_id)||[]} candidates={rowsById.get(fixture.fixture_id)||[]} blockers={index.blockers.get(fixture.fixture_id)||[]} evidence={index.evidence.get(fixture.fixture_id)||[]} renderRow={r=><Row r={r} key={JSON.stringify(r.forecast_identity)}/>}/></>:<>
 {tab==='start'&&<><Section title="Dane na telefonie"><p>Pobierz ostatni prywatnie opublikowany pakiet. Dane pozostają na tym urządzeniu; synchronizacja nie uruchamia prognoz ani dostawców API.</p><button className="primary" disabled={busy} onClick={()=>void sync()}>Pobierz dane</button><a className="secondary" href="/api/panel/session" target="_blank" rel="noreferrer">Zaloguj / sprawdź sesję</a><button className="secondary" disabled={busy} onClick={()=>file.current?.click()}>Importuj pakiet ZIP (awaryjnie)</button><small>Synchronizacja wymaga skonfigurowanego prywatnego hostingu HTTPS. Na lokalnym podglądzie korzystaj z ZIP.</small><small>{s?'Ostatni import: '+dt(s.importedAt):'Nie zaimportowano jeszcze danych.'}</small></Section>
 {s&&<><div className="metrics"><Metric label="Spotkania" value={s.fixtures.length}/><Metric label="Pozycje badawcze" value={s.rows.length}/><Metric label="Kursy archiwalne ≥ 1,20" value={s.rows.filter(r=>r.quote_status==='archived_research_quote').length}/><Metric label="Różne rozliczone mecze" value={ready?.distinct_fixtures_used_for_gate}/></div><Section title="TOP prognozy"><p>Widok zablokowany: brak zatwierdzonej oceny 67/100. Prawdopodobieństwo nie zastępuje oceny jakości.</p><button className="secondary" onClick={()=>change('research')}>Otwórz widok badawczy</button></Section><Section title="Terminarz">{index.partialDates.length>0&&<p className="muted">Niepełna kolejka: {index.partialDates.join(", ")}. Brak pozycji nie oznacza braku spotkań.</p>}{index.missingDates.length>0&&<p className="muted">Brak lub błąd źródła: {index.missingDates.join(", ")}</p>}<div className="date-grid">{dates.map(d=><button className="secondary" key={d} onClick={()=>{setDate(d);change('matches');}}>{d}<small>{s.fixtures.filter(f=>day(f.kickoff_utc)===d).length} spotkań</small></button>)}</div></Section></>}
 </>}
 {tab==='matches'&&<><h2>Wszystkie mecze</h2>{s? <>{filters()}<p className="muted">{fixtureList.length} spotkań w pakiecie · {index.partialDates.includes(date)?"niepełna kolejka tego dnia":date==="all"&&index.partialDates.length?"częściowe pokrycie kalendarza":"nie jest to gwarancja pełnego kalendarza"}</p>{fixtureList.slice(0,limit).map(f=><button key={f.fixture_id} className="match card" onClick={()=>openFixture(f)}><small>{f.league} · {dt(f.kickoff_utc)}</small><strong>{f.home} – {f.away}</strong><small>{rowsById.get(f.fixture_id)?.length||0} kandydatur A/B/C i SHADOW · {index.raw.get(f.fixture_id)?.length||0} surowych ocen</small></button>)}{limit<fixtureList.length&&<button className="secondary" onClick={()=>setLimit(n=>n+30)}>Pokaż kolejne</button>}</>:<p>Najpierw zaimportuj dane na ekranie Start.</p>}</>}
 {tab==='research'&&<><h2>Widok badawczy</h2><p className="muted">A/B/C: progi p 70%, 75%, 80%. SHADOW jest eksperymentalny. To nie jest zatwierdzony TOP ani bieżąca oferta.</p>{s?<>{filters()}<div className="filters"><label>Rynek<select value={kind} onChange={e=>{setKind(e.target.value);setLine('all');setLimit(30);}}><option value="all">Wszystkie</option>{markets.map(k=><option value={k} key={k}>{market(k)}</option>)}</select></label><label>Linia<select value={line} onChange={e=>{setLine(e.target.value);setLimit(30);}}><option value="all">Wszystkie</option>{lines.map(k=><option key={k} value={k}>{k==='null'?'Bez linii':Number(k).toLocaleString('pl-PL')}</option>)}</select></label><label>Wariant<select value={lane} onChange={e=>{setLane(e.target.value);setLimit(30);}}>{['all','ABC','A','B','C','SHADOW'].map(k=><option value={k} key={k}>{k==='all'?'Wszystkie':k}</option>)}</select></label><label>Status kursu<select value={quoteMode} onChange={e=>{setQuoteMode(e.target.value as typeof quoteMode);setLimit(30);}}><option value="priced">Archiwalny ≥ 1,20</option><option value="missing">Brak zweryfikowanego kursu</option><option value="all">Z kursem ≥ 1,20 lub bez kursu</option></select></label><label>Minimum surowego p: {minP}%<input type="range" min="0" max="100" step="1" value={minP} onChange={e=>{setMinP(Number(e.target.value));setLimit(30);}}/></label><label>Minimalny kurs archiwalny<input type="number" min="1.2" step="0.05" value={minOdds} disabled={quoteMode!=='priced'} onChange={e=>{setMinOdds(Number(e.target.value)||1.2);setLimit(30);}} onBlur={()=>setMinOdds(n=>Math.max(1.2,n))}/></label></div><label className="check"><input type="checkbox" checked={preview} onChange={e=>{setPreview(e.target.checked);setLimit(30);}}/> Skrócony podgląd: maks. 3 różne pozycje na mecz</label><p className="muted">{research.length} pasujących wierszy · {grouped.length} różnych meczów. Kolejność meczów według rozpoczęcia, wiersze według surowego p. Warianty nie są niezależnymi obserwacjami.</p>{!grouped.length&&<p>Brak pozycji spełniających warunki. Zmień filtry.</p>}{grouped.slice(0,limit).map(g=><div className="card" key={g.fixture.fixture_id}><button className="textlink" onClick={()=>openFixture(g.fixture)}>{g.fixture.home} – {g.fixture.away}</button><small>{g.fixture.league} · {dt(g.fixture.kickoff_utc)}</small>{(['ABC','SHADOW'] as const).map(l=>{const rr=g.rows.filter(r=>r.lane===l);return rr.length>0&&<div key={l}><h3>{l==='ABC'?'A/B/C':'SHADOW — eksperymentalny'}</h3>{rr.map(r=><Row r={r} key={JSON.stringify(r.forecast_identity)}/>)}</div>;})}{g.total>g.rows.length&&<small>Pokazano {g.rows.length} z {g.total} wierszy. Wyłącz skrót lub otwórz szczegóły meczu.</small>}</div>)}{limit<grouped.length&&<button className="secondary" onClick={()=>setLimit(n=>n+30)}>Pokaż kolejne mecze</button>}</>:<p>Brak zaimportowanych danych.</p>}</>}
 {tab==='audit'&&<><h2>Audyt i kalibracja</h2><QualityAuditView delivery={s?embeddedQuality(s.sections.AUDIT):null}/>{ready?<><div className="metrics"><Metric label="Rozliczone pozycje ABC" value={ready.abc_settled_quotes}/><Metric label="Różne mecze ABC" value={ready.abc_distinct_settled_fixtures}/><Metric label="Rozliczone pozycje SHADOW" value={ready.shadow_settled_quotes}/><Metric label="Różne mecze SHADOW" value={ready.shadow_distinct_settled_fixtures}/></div><Section title="Gotowość kalibracyjna"><strong className="big">{ready.distinct_fixtures_used_for_gate} / 100</strong><progress max={100} value={Math.min(100,ready.distinct_fixtures_used_for_gate)}/><p>Brakuje do formalnego przeglądu: {ready.fixtures_remaining_to_100_review} różnych meczów.</p><p>Dokładna unia ID: {ready.exact_cross_model_fixture_union_verified?'tak':'nie'}. Holdout: {ready.holdout_evidence_available?'dostępny':'brak'}. Kalibracja zablokowana.</p><small>100 meczów nie oznacza automatycznego wdrożenia. Prywatny audyt MM-06 jest prezentowany powyżej, gdy migawka zawiera zweryfikowany raport. Niezależny holdout MM-07 wymaga przyszłych danych.</small></Section></>:<p>Brak danych audytowych.</p>}</>}
 {tab==='more'&&<><Section title="Dane i bezpieczeństwo"><p>Panel nie odpytuje PitchAPI, OddsPapi ani GitHuba. Pobranie odbywa się z tego samego prywatnego hosta HTTPS. Pakiet pozostaje w IndexedDB. Dane nie są szyfrowane przez aplikację — zabezpiecz urządzenie.</p><button className="secondary" disabled={busy} onClick={()=>file.current?.click()}>Importuj kolejny ZIP</button><button className="secondary" disabled={busy||!s} onClick={()=>void remove()}>Usuń lokalne dane</button></Section><Section title="Status projektu"><p>MM-05: synchronizacja i logowanie wymagają skonfigurowanego prywatnego hostingu. Pełne audyty, kalibracja i asystent są kolejnymi etapami.</p>{s&&<p>Data pakietu: {s.manifest.day}<br/>Schemat: {s.manifest.schema}</p>}</Section></>}
 </>}
 </main><nav aria-label="Nawigacja">{tabs.map(([t,icon,name])=><button key={t} aria-current={tab===t?'page':undefined} className={tab===t?'active':''} onClick={()=>change(t)}><span aria-hidden="true">{icon}</span>{name}</button>)}</nav></>;
}
createRoot(document.getElementById('root')!).render(<App/>);
if(import.meta.env.PROD&&'serviceWorker' in navigator)window.addEventListener('load',()=>{navigator.serviceWorker.register(new URL('./sw.js',document.baseURI)).catch(e=>console.warn('Offline shell unavailable',e));});
