import React,{useEffect,useMemo,useState} from 'react';
import {calculate,clearQuality,qualityRows,restoreQuality,storeQuality,validateQuality,newerQuality,pairedConclusion} from './quality.ts';
import type {QualityMetric,QualityReport,QualityDelivery} from './quality.ts';
import {marketLabel,selectionLabel} from './markets.ts';
const fmt=(n:number|null|undefined,percent=false)=>n==null?'—':new Intl.NumberFormat('pl-PL',{style:percent?'percent':'decimal',maximumFractionDigits:percent?2:4}).format(n);
const time=(s:string)=>new Intl.DateTimeFormat('pl-PL',{dateStyle:'short',timeStyle:'short',timeZone:'Europe/Warsaw'}).format(new Date(s));
function MetricsTable({rows}:{rows:QualityMetric[]}){return <div className="quality-scroll"><table><caption>Wyniki historyczne — przedziały 95% metodą bootstrap całymi meczami</caption><thead><tr>{['Próba','Pozycje / mecze','Trafność','Brier ↓','Log Loss ↓','ROI symulowane','Wycenione pozycje / mecze'].map(x=><th key={x}>{x}</th>)}</tr></thead><tbody>{rows.map((r,i)=><tr key={i}><th>{r.value?JSON.stringify(r.value):r.variant}<small>{r.evidence==='insufficient_sample'?'Mała próba (<20 meczów)':''}</small></th><td>{r.positions} / {r.independent_fixtures}</td>{(['hit_rate','brier','log_loss','simulated_roi'] as const).map(k=><td key={k}>{fmt(r[k],k==='hit_rate'||k==='simulated_roi')}{r.ci95[k]&&<small>[{r.ci95[k].map(x=>fmt(x,k==='hit_rate'||k==='simulated_roi')).join('; ')}]</small>}</td>)}<td>{r.priced_positions} / {r.priced_fixtures??0}</td></tr>)}</tbody></table></div>;}
function Calibration({points}:{points:QualityMetric[]}){const data=points.filter(p=>p.mean_probability!==null&&p.hit_rate!==null);return <figure><figcaption>Kalibracja: średnie p a rzeczywista trafność. Linia przerywana oznacza zgodność. Pionowe odcinki: 95% CI trafności.</figcaption><svg viewBox="0 0 360 285" role="img" aria-label="Wykres kalibracji, oś pozioma średnie prawdopodobieństwo, pionowa trafność"><path d="M40 20V240H340 M40 240L340 20" fill="none" stroke="currentColor" strokeDasharray="4 5"/>{[0,.25,.5,.75,1].map(p=><g key={p}><text x={40+p*300} y={260} textAnchor="middle">{fmt(p,true)}</text><text x={35} y={244-p*220} textAnchor="end">{fmt(p,true)}</text></g>)}{data.map((r,i)=>{const x=40+r.mean_probability!*300,y=240-r.hit_rate!*220,ci=r.ci95.hit_rate;return <g key={i}>{ci&&<line x1={x} x2={x} y1={240-ci[0]*220} y2={240-ci[1]*220} stroke="#f3bb64"/>}<circle cx={x} cy={y} r={5} fill="#65d6c3"><title>{`${JSON.stringify(r.value)}: ${r.independent_fixtures} meczów, p ${fmt(r.mean_probability,true)}, trafność ${fmt(r.hit_rate,true)}`}</title></circle></g>;})}</svg></figure>;}
function Trend({points}:{points:QualityMetric[]}){const data=points.filter(p=>p.brier!==null).sort((a,b)=>String(a.value).localeCompare(String(b.value)));return <figure><figcaption>Brier według daty meczu (UTC), niżej = lepiej. Różne próby każdego dnia.</figcaption><svg viewBox="0 0 360 160" role="img" aria-label="Brier według kolejnych dni meczów"><path d="M25 10V130H340" fill="none" stroke="currentColor"/><polyline points={data.map((r,i)=>`${25+315*i/Math.max(1,data.length-1)},${130-120*r.brier!}`).join(' ')} fill="none" stroke="#65d6c3" strokeWidth={2}/>{data.map((r,i)=><circle key={i} cx={25+315*i/Math.max(1,data.length-1)} cy={130-120*r.brier!} r={3} fill="#f3bb64"><title>{`${String(r.value)}: Brier ${fmt(r.brier)}, ${r.independent_fixtures} meczów`}</title></circle>)}<text x={25} y={150}>{String(data[0]?.value??'')}</text><text x={340} y={150} textAnchor="end">{String(data.at(-1)?.value??'')}</text><text x={2} y={15}>1</text><text x={2} y={130}>0</text></svg></figure>;}
function DataNotes({report,variant}:{report:QualityReport;variant:string}){
 const {pending,unresolved,missingPrices,highProbabilityMisses,highProbability,missedMatches,causes,categories}=useMemo(()=>{
  const byMarket=new Map<string,QualityMetric>();
  for(const metric of report.slices){
   if(metric.variant===variant&&metric.dimension==='market'&&typeof metric.value==='string')byMarket.set(metric.value,metric);
  }
  const markets=new Set<string>(),causes=new Map<string,number>();
  const missedMatches=new Set<string>();
  let pending=0,unresolved=0,missingPrices=0,highProbabilityMisses=0,highProbability=0;
  for(const row of report.rows){
   if(row.variant!==variant)continue;
   markets.add(row.market);
   if(row.status==='pending'||row.status==='pending_future')pending++;
   if(row.status==='unresolved'){
    unresolved++;
    const reason=row.reason||'brak kodu przyczyny';
    causes.set(reason,(causes.get(reason)??0)+1);
   }
   if(row.status==='settled'){
    if(row.price===null)missingPrices++;
    // Same descriptive cutoff as the audit report's high-probability losses.
    if(row.probability>=.8){
     highProbability++;
     if(row.hit===false){highProbabilityMisses++;missedMatches.add(row.fixture_id);}
    }
   }
  }
  const categories=[...markets].sort().map(market=>({market,metric:byMarket.get(market)}));
  return {pending,unresolved,missingPrices,highProbabilityMisses,highProbability,missedMatches:missedMatches.size,
   causes:[...causes].sort((a,b)=>b[1]-a[1]),categories};
 },[report,variant]);
 return <section aria-label="Wnioski i braki danych">
  <h3>Wnioski dla wariantu {variant}</h3>
  {categories.length?<ul>{categories.map(({market,metric})=>{
   const interval=metric?.ci95.overconfidence_gap;
   let finding='brak rozliczonych pozycji';
   if(metric){
    if(metric.independent_fixtures<20)finding=`mała próba (${metric.independent_fixtures} meczów), potrzebna dalsza obserwacja`;
    else if(!interval)finding='brak przedziału dla różnicy między średnim p a trafnością';
    else if(interval[0]>0)finding='średnie prawdopodobieństwo przewyższało trafność w tej próbie';
    else if(interval[1]<0)finding='trafność przewyższała średnie prawdopodobieństwo w tej próbie';
    else finding='przedział różnicy między średnim p a trafnością obejmuje zero';
   }
   return <li key={market}>{marketLabel(market)} · {finding}</li>;
  })}</ul>:<p>Brak danych dla tego wariantu.</p>}
  {categories.length>0&&<p>Wnioski odnoszą się do osobnych prób każdego rynku. Zgodność średnich nie potwierdza jeszcze wiarygodności całej kategorii.</p>}
  {highProbability>0&&<p>Przy p co najmniej 80% nietrafionych było {highProbabilityMisses} z {highProbability} rozliczonych pozycji. Nietrafione pozycje pochodziły z {missedMatches} różnych meczów.</p>}
  <p>Oczekujące pozycje: {pending}. Nierozstrzygnięte pozycje: {unresolved}. Rozliczone pozycje bez zweryfikowanego kursu do ROI: {missingPrices}.</p>
  {causes.length>0&&<details><summary>Przyczyny braku rozliczenia</summary><ul>{causes.map(([reason,count])=><li key={reason}>{reason} · {count} pozycji</li>)}</ul></details>}
 </section>;
}
export function QualityAuditView({initialReport=null,delivery=null}:{initialReport?:QualityReport|null;delivery?:QualityDelivery|null}={}){
 const [report,setReport]=useState<QualityReport|null>(initialReport),[message,setMessage]=useState(''),[busy,setBusy]=useState(true),[variant,setVariant]=useState('A'),[market,setMarket]=useState('all'),[league,setLeague]=useState('all'),[status,setStatus]=useState('settled'),[limit,setLimit]=useState(40),[dimension,setDimension]=useState('market');
 useEffect(()=>{let active=true;setBusy(true);void (async()=>{
  let saved:QualityReport|null=null;
  try{saved=await restoreQuality();}catch{if(active)setMessage('Nie udało się odczytać lokalnego audytu.');}
  const next=newerQuality(saved,delivery?.report??initialReport);
  if(!active)return;setReport(next);
  if(next&&next!==saved){try{await storeQuality(next);if(active)setMessage('Zweryfikowany audyt pobrano z prywatnej migawki.');}catch{if(active)setMessage('Audyt jest dostępny; nie udało się zachować kopii offline.');}}
  if(active)setBusy(false);
 })();return ()=>{active=false;};},[delivery,initialReport]);
 const rows=useMemo(()=>report?qualityRows(report,variant,market,league,status):[],[report,variant,market,league,status]);
 async function load(file?:File){if(!file)return;setBusy(true);try{if(file.size>64_000_000)throw new Error('Limit pliku: 64 MB');const next=validateQuality(JSON.parse(await file.text()));await storeQuality(next);setReport(next);setLimit(40);setMarket('all');setLeague('all');setMessage('Audyt zweryfikowany i zapisany lokalnie. Dane bieżącego cyklu pozostają osobnym pakietem.');}catch(e){setMessage('Import odrzucony; zachowano poprzedni audyt. '+String(e));}finally{setBusy(false);}}
 const slices=report?.slices.filter(s=>s.variant===variant&&s.dimension===dimension)||[];
 const calibration=report?.slices.filter(s=>s.variant===variant&&(market==='all'?s.dimension==='probability_band':s.dimension==='market_probability_band'&&Array.isArray(s.value)&&s.value[0]===market))||[];
 return <section className="card quality-view"><h2>MM-06 — jakość prognoz</h2><p>Zweryfikowany raport jest dostarczany z prywatną migawką MultiModel. Ma własną datę rozliczeń. Import JSON pozostaje opcją dla raportów lokalnych.</p>{delivery?<p role="status">Pakiet zawiera zweryfikowany pełny raport MM-06.</p>:<p className="notice" role="status">Bieżąca migawka nie zawiera pełnego raportu MM-06. Nie oznacza to błędu obliczeń audytu; możliwy jest starszy lub podstawowy pakiet. {report?"Poniższy raport pochodzi z pamięci lokalnej i ma własną datę rozliczeń.":"Pełny raport pojawi się po poprawnej publikacji i pobraniu nowej migawki."}</p>}<label>Importuj audyt JSON<input type="file" accept=".json,application/json" disabled={busy} onChange={e=>{void load(e.target.files?.[0]);e.target.value='';}}/></label>{message&&<p role="status">{message}</p>}<section aria-label="Postęp niezależnego holdoutu"><h3>MM-07 — przyszły holdout</h3>{delivery?<><p>Stan odbioru: {time(delivery.holdout_progress.as_of_utc)} (Warszawa).</p><p>{delivery.holdout_progress.reserved_fixtures} zarezerwowanych meczów · {delivery.holdout_progress.receipt_count} dowodów odbioru.</p><p>Kwarantanna: {delivery.holdout_progress.quarantined_fixtures}. Zapis artefaktu po rozpoczęciu meczu: {delivery.holdout_progress.late_publication_fixtures}.</p><p>Niezależnie zwalidowane mecze: 0. Zbieranie prognoz nie jest zaliczeniem walidacji. Historia treningu, embargo 48 h i zamknięty plan eksperymentu nadal wymagają potwierdzenia.</p><small>Zakres licznika: ostatnie 100 uruchomień kolektora, artefakty do 90 dni. TOP i kalibracja zablokowane.</small></>:<p>Brak zweryfikowanych danych odbioru w tej migawce. Nie potwierdzono aktywnego kolektora.</p>}</section>{report&&<><p>Stan rozliczeń: <strong>{time(report.as_of_utc)} (Warszawa)</strong></p><p>A/B/C są zagnieżdżonymi filtrami i mają różne próby. SHADOW uwzględnia obie strony: 50% trafności jest strukturalne. Brier i Log Loss: mniej oznacza lepiej. ROI dotyczy tylko zapisanych cen, przed podatkiem i opłatami; nie potwierdza wypłaty Superbet.</p><MetricsTable rows={report.summary}/><p>Przedziały nie uwzględniają wielokrotnych porównań ani zależności między kolejnymi meczami tej samej drużyny. To diagnostyka, nie zgoda na kalibrację.</p><div className="filters"><label>Wariant<select value={variant} onChange={e=>{setVariant(e.target.value);setLimit(40);}}>{['A','B','C','SHADOW'].map(v=><option key={v}>{v}</option>)}</select></label><label>Przekrój tabeli<select value={dimension} onChange={e=>setDimension(e.target.value)}>{[['market','Rynek'],['league','Liga'],['line','Linia i strona'],['probability_band','Przedział p'],['odds_band','Przedział kursu'],['market_league','Rynek × liga'],['kickoff_day','Dzień meczu']].map(([v,l])=><option value={v} key={v}>{l}</option>)}</select></label></div><DataNotes report={report} variant={variant}/><MetricsTable rows={slices}/><div className="quality-charts"><Calibration points={calibration}/><Trend points={report.slices.filter(s=>s.variant===variant&&s.dimension==='kickoff_day')}/></div><details><summary>Porównania na identycznych prognozach</summary>{report.paired_comparisons.map(p=><div key={p.left+p.right}><h3>{p.left} / {p.right}: {p.same_exact_forecasts} wspólnych pozycji</h3><p>{pairedConclusion(p)}</p>{p.same_exact_forecasts>0&&<MetricsTable rows={[{...p.left_metrics,variant:p.left},{...p.right_metrics,variant:p.right}]}/>}</div>)}</details><h3>Szczegółowe rozliczenia</h3><div className="filters"><label>Rynek szczegółów i kalibracji<select value={market} onChange={e=>{setMarket(e.target.value);setLimit(40);}}><option value="all">Wszystkie</option>{[...new Set(report.rows.map(r=>r.market))].sort().map(m=><option value={m} key={m}>{marketLabel(m)}</option>)}</select></label><label>Liga szczegółów<select value={league} onChange={e=>{setLeague(e.target.value);setLimit(40);}}><option value="all">Wszystkie</option>{[...new Set(report.rows.map(r=>r.league))].sort().map(l=><option key={l}>{l}</option>)}</select></label><label>Status szczegółów<select value={status} onChange={e=>{setStatus(e.target.value);setLimit(40);}}>{[['all','Wszystkie'],['settled','Rozliczone'],['unresolved','Nierozstrzygnięte'],['pending','Oczekujące']].map(([v,l])=><option value={v} key={v}>{l}</option>)}</select></label></div><p>{rows.length} pozycji / {new Set(rows.map(r=>r.fixture_id)).size} meczów. Brier rozliczonych: {fmt(calculate(rows.filter(r=>r.status==='settled')).brier)}. Wykres trendu i tabela przekrojów obejmują cały wybrany wariant.</p>{rows.slice(0,limit).map((r,i)=><details key={i} className="quality-row"><summary>{r.fixture_identity.home} – {r.fixture_identity.away} · {marketLabel(r.market)} {selectionLabel(r.market,r.selection,r.line)} · {r.status==='settled'?(r.hit?'trafiona':'nietrafiona'):r.status}</summary><p>{r.league} · mecz {time(r.kickoff_utc)}<br/>Zamrożenie {time(r.frozen_at_utc)} · p {fmt(r.probability,true)} · kurs {fmt(r.price)}</p><p>Wynik: {r.actual_events?JSON.stringify(r.actual_events):r.actual_goals?.join(':')||'brak'}{r.reason&&<> · {r.reason}</>}</p><small>ID meczu: {r.fixture_id}<br/>ID wyniku: {r.source_fixture_id||'brak'}<br/>Publikacja wyniku: {r.result_published_at_utc?time(r.result_published_at_utc):'brak'}<br/>Kurs zapisany: {r.quote?.odds_captured_at_utc?time(r.quote.odds_captured_at_utc):'brak'}<br/>SHA-256 dowodu: {r.source_result_sha256||'brak'}</small></details>)}{limit<rows.length&&<button className="secondary" onClick={()=>setLimit(n=>n+40)}>Kolejne rozliczenia</button>}<p>Quality Score: eksperymentalna definicja bez niezależnej walidacji. TOP pozostaje zablokowany.</p><button className="secondary" disabled={busy} onClick={()=>{void clearQuality().then(()=>{setReport(null);setMessage('Usunięto lokalny audyt.');}).catch(e=>setMessage(String(e)));}}>Usuń lokalny audyt MM-06</button></>}</section>;
}
