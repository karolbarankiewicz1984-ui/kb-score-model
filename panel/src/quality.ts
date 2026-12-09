// Local research report only. Never changes the nine-section live snapshot or TOP.
export type QualityRow={fixture_id:string;variant:string;market:string;selection:string;line:number|null;probability:number;status:string;hit?:boolean;price:number|null;league:string;frozen_at_utc:string;kickoff_utc:string;result_published_at_utc?:string;source_fixture_id?:string;source_result_sha256?:string;fixture_identity:{home:string;away:string};actual_goals?:Array<number|null>;actual_events?:Record<string,number[]>|null;quote?:{odds_captured_at_utc:string};reason?:string};
export type QualityMetric={variant:string;positions:number;independent_fixtures:number;priced_positions:number;priced_fixtures?:number;hit_rate:number|null;brier:number|null;log_loss:number|null;mean_probability:number|null;simulated_roi:number|null;ci95:Record<string,[number,number]>;dimension?:string;value?:string|string[];evidence:string};
export type QualityReport={schema:string;as_of_utc:string;summary:QualityMetric[];slices:QualityMetric[];rows:QualityRow[];paired_comparisons:{left:string;right:string;same_exact_forecasts:number;left_metrics:QualityMetric;right_metrics:QualityMetric}[];production_promotion:false;quality_score:{top_eligible:false;production_score:null}};
const variants=['A','B','C','SHADOW'];
const fail=()=>{throw new Error('Niepoprawny lub niespójny raport MM-06');};
function object(v:unknown):Record<string,any>{if(!v||typeof v!=='object'||Array.isArray(v))return fail();return v as Record<string,any>;}
function number(v:unknown,min:number,max=Infinity):v is number{return typeof v==='number'&&Number.isFinite(v)&&v>=min&&v<=max;}
function date(v:unknown):v is string{return typeof v==='string'&&/(Z|[+-]\d\d:\d\d)$/.test(v)&&Number.isFinite(Date.parse(v));}
function metric(raw:unknown){const m=object(raw);for(const k of ['positions','independent_fixtures','priced_positions'])if(!Number.isSafeInteger(m[k])||m[k]<0)fail();if(m.independent_fixtures>m.positions||m.priced_positions>m.positions)fail();for(const k of ['hit_rate','brier','mean_probability'])if(m[k]!==null&&!number(m[k],0,1))fail();if(m.log_loss!==null&&!number(m.log_loss,0))fail();if(m.simulated_roi!==null&&!number(m.simulated_roi,-1))fail();for(const [k,v] of Object.entries(object(m.ci95))){if(!Array.isArray(v)||v.length!==2||!number(v[0],k==='simulated_roi'?-1:k==='overconfidence_gap'?-1:0)||!number(v[1],v[0]))fail();}return m as QualityMetric;}
export function calculate(rows:QualityRow[]){const n=rows.length,priced=rows.filter(r=>r.price!==null);return {positions:n,independent_fixtures:new Set(rows.map(r=>r.fixture_id)).size,priced_positions:priced.length,hit_rate:n?rows.filter(r=>r.hit).length/n:null,brier:n?rows.reduce((s,r)=>s+(r.probability-Number(r.hit))**2,0)/n:null,log_loss:n?-rows.reduce((s,r)=>s+Math.log(Math.max(r.hit?r.probability:1-r.probability,1e-15)),0)/n:null,simulated_roi:priced.length?priced.reduce((s,r)=>s+r.price!*Number(r.hit)-1,0)/priced.length:null};}
export function validateQuality(raw:unknown):QualityReport{
 const r=object(raw);if(r.schema!=='multimodel-quality-audit-v1'||!date(r.as_of_utc)||r.production_promotion!==false||object(r.quality_score).top_eligible!==false||r.quality_score.production_score!==null)fail();
 if(!Array.isArray(r.rows)||r.rows.length>200000||!Array.isArray(r.summary)||r.summary.length!==4||!Array.isArray(r.slices)||r.slices.length>10000||!Array.isArray(r.paired_comparisons)||r.paired_comparisons.length!==6)fail();
 const seen=new Set<string>(),sources=new Map<string,string>();
 for(const rawRow of r.rows){const row=object(rawRow);for(const k of ['fixture_id','market','selection','league'])if(typeof row[k]!=='string'||!row[k])fail();if(!variants.includes(row.variant)||!number(row.probability,0,1)||!['settled','pending_future','pending','unresolved'].includes(row.status)||!(row.line===null||number(row.line,-1000,1000))||!(row.price===null||number(row.price,1.2)))fail();if(!date(row.frozen_at_utc)||!date(row.kickoff_utc)||Date.parse(row.frozen_at_utc)>=Date.parse(row.kickoff_utc)||Date.parse(row.frozen_at_utc)>Date.parse(r.as_of_utc))fail();
  const id=JSON.stringify([row.variant,row.fixture_id,row.market,row.selection,row.line]);if(seen.has(id))fail();seen.add(id);
  const f=object(row.fixture_identity);if(typeof f.home!=='string'||typeof f.away!=='string')fail();
  if(row.status==='settled'){if(typeof row.hit!=='boolean'||typeof row.source_fixture_id!=='string'||!row.source_fixture_id||!date(row.result_published_at_utc)||Date.parse(row.result_published_at_utc)>Date.parse(r.as_of_utc)||Date.parse(row.result_published_at_utc)<=Date.parse(row.kickoff_utc))fail();const prev=sources.get(row.source_fixture_id);if(prev&&prev!==row.fixture_id)fail();sources.set(row.source_fixture_id,row.fixture_id);}
  if(row.price!==null){const q=object(row.quote);if(!date(q.odds_captured_at_utc)||Date.parse(q.odds_captured_at_utc)<Date.parse(row.frozen_at_utc)||Date.parse(q.odds_captured_at_utc)>=Date.parse(row.kickoff_utc)||Date.parse(q.odds_captured_at_utc)>Date.parse(r.as_of_utc))fail();}
 }
 const totals:QualityMetric[]=r.summary.map(metric);if(new Set(totals.map(m=>m.variant)).size!==4||totals.some(m=>!variants.includes(m.variant)))fail();
 for(const total of totals){const computed=calculate(r.rows.filter((row:QualityRow)=>row.status==='settled'&&row.variant===total.variant));for(const [k,v] of Object.entries(computed)){const expected=(total as any)[k];if(v===null?expected!==null:typeof expected!=='number'||Math.abs(v-expected)>1e-10)fail();}}
 r.slices.forEach(metric);for(const pair of r.paired_comparisons){const p=object(pair);metric(p.left_metrics);metric(p.right_metrics);if(!variants.includes(p.left)||!variants.includes(p.right)||p.left===p.right||p.same_exact_forecasts!==p.left_metrics.positions||p.same_exact_forecasts!==p.right_metrics.positions)fail();}
 return r as QualityReport;
}
export function qualityRows(report:QualityReport,variant:string,market:string,league:string,status:string){
 return report.rows.filter(r=>r.variant===variant&&(market==='all'||r.market===market)&&(league==='all'||r.league===league)
  &&(status==='all'||r.status===status||(status==='pending'&&r.status==='pending_future')));
}

export function pairedConclusion(pair:QualityReport['paired_comparisons'][number]):string {
 const {left,right,left_metrics:a,right_metrics:b}=pair;
 if (!pair.same_exact_forecasts) return 'Brak wspólnych prognoz do porównania.';
 if (Math.min(a.independent_fixtures,b.independent_fixtures)<20) return 'Mniej niż 20 wspólnych meczów. Potrzeba dalszej obserwacji.';
 if (a.brier===null||b.brier===null||a.log_loss===null||b.log_loss===null) return 'Brak obu miar jakości dla wspólnej próby.';
 const brier=a.brier-b.brier,logLoss=a.log_loss-b.log_loss;
 const brierSign=Math.abs(brier)<=1e-10?0:Math.sign(brier);
 const logLossSign=Math.abs(logLoss)<=1e-10?0:Math.sign(logLoss);
 if (brierSign===0&&logLossSign===0) return 'Brier i Log Loss są takie same na wspólnych prognozach.';
 if (brierSign===logLossSign) return `Na wspólnej próbie ${brierSign<0?left:right} ma niższe wartości obu miar. To wynik opisowy tej próby.`;
 return 'Miary nie wskazują tej samej przewagi na wspólnych prognozach.';
}
const DB='multimodel-quality-research-v1';
async function database():Promise<IDBDatabase>{return new Promise((ok,no)=>{const r=indexedDB.open(DB,1);r.onupgradeneeded=()=>r.result.createObjectStore('reports');r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error);r.onblocked=()=>no(new Error('Zamknij inne okna aplikacji'));});}
export async function storeQuality(report:QualityReport){const db=await database();try{await new Promise<void>((ok,no)=>{const t=db.transaction('reports','readwrite');t.objectStore('reports').put(report,'active');t.oncomplete=()=>ok();t.onabort=()=>no(t.error);t.onerror=()=>no(t.error);});}finally{db.close();}}
export async function restoreQuality():Promise<QualityReport|null>{const db=await database();try{return await new Promise((ok,no)=>{const r=db.transaction('reports','readonly').objectStore('reports').get('active');r.onsuccess=()=>{try{ok(r.result?validateQuality(r.result):null);}catch(e){no(e);}};r.onerror=()=>no(r.error);});}finally{db.close();}}
export async function clearQuality(){const db=await database();try{await new Promise<void>((ok,no)=>{const t=db.transaction('reports','readwrite');t.objectStore('reports').delete('active');t.oncomplete=()=>ok();t.onabort=()=>no(t.error);t.onerror=()=>no(t.error);});}finally{db.close();}}

export type HoldoutProgress={schema:string;as_of_utc:string;registered_start_utc:string;receipt_count:number;reserved_fixtures:number;quarantined_fixtures:number;late_publication_fixtures:number;independent_settled_fixtures:0;independent_validation_ready:false;calibration_authorized:false;top_eligible:false;status:string;blockers:string[];coverage?:string};
export type QualityDelivery={schema:string;report:QualityReport;holdout_progress:HoldoutProgress};
export function validateDelivery(raw:unknown):QualityDelivery{
 const d=object(raw),p=object(d.holdout_progress),v=object(d.verification);
 if(d.schema!=='multimodel-quality-delivery-v1'||d.delivery!=='private_existing_snapshot'||d.historical_report_has_own_cutoff!==true||v.status!=='PASS'||typeof v.report_sha256!=='string'||!/^[a-f0-9]{64}$/.test(v.report_sha256))fail();
 validateQuality(d.report);
 if(p.schema!=='multimodel-holdout-progress-v1'||!date(p.as_of_utc)||!date(p.registered_start_utc)||p.independent_settled_fixtures!==0||p.independent_validation_ready!==false||p.calibration_authorized!==false||p.top_eligible!==false||!['no_verified_receipts','collecting_unvalidated'].includes(p.status)||!Array.isArray(p.blockers)||p.blockers.some((s:unknown)=>typeof s!=='string'))fail();
 for(const k of ['receipt_count','reserved_fixtures','quarantined_fixtures','late_publication_fixtures'])if(!Number.isSafeInteger(p[k])||p[k]<0)fail();
 if(p.receipt_count===0&&p.reserved_fixtures!==0)fail();
 return d as QualityDelivery;
}
export function embeddedQuality(audit:unknown):QualityDelivery|null{const a=object(audit);return a.mm06===undefined?null:validateDelivery(a.mm06);}
export function newerQuality(previous:QualityReport|null,incoming:QualityReport|null):QualityReport|null{
 return incoming&&(!previous||Date.parse(incoming.as_of_utc)>Date.parse(previous.as_of_utc))?incoming:previous;
}
