// Independent ABC trigger; no sport providers or R2 access.
const BASE="https://api.github.com/repos/karolbarankiewicz1984-ui/kb-score-model";
const WORKFLOW="github-models-v2-daily-audit.yml";
const RUNS="/actions/workflows/github-models-v2-daily-audit.yml/runs?branch=main&per_page=30";
const DISPATCH="/actions/workflows/github-models-v2-daily-audit.yml/dispatches";
const WORKFLOW_FILE="/contents/.github/workflows/github-models-v2-daily-audit.yml?ref=main";
const fmt=new Intl.DateTimeFormat("en-GB",{timeZone:"Europe/Warsaw",year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",hourCycle:"h23"});
function local(ms){
  if(!Number.isFinite(ms)) throw new Error("invalid_timestamp");
  const p=Object.fromEntries(fmt.formatToParts(new Date(ms)).map(x=>[x.type,x.value]));
  return {day:`${p.year}-${p.month}-${p.day}`,minute:Number(p.hour)*60+Number(p.minute)};
}
function validWindow(scheduled,now){
  const s=local(scheduled), n=local(now);
  return s.minute===8*60+43 && s.day===n.day && now>=scheduled && now-scheduled<=20*60*1000;
}
// Log only allowlisted numeric rate-limit metadata; never bodies, tokens or headers wholesale.
function readFailure(stage,response,day,authenticated){
  const number=name=>{
    const v=response.headers?.get?.(name);
    return typeof v==="string"&&/^\d{1,12}$/.test(v)&&Number.isSafeInteger(Number(v))?Number(v):null;
  };
  const remaining=number("x-ratelimit-remaining"),reset=number("x-ratelimit-reset"),retryAfter=number("retry-after");
  const limited=response.status===403||response.status===429;
  const reason=limited&&remaining===0?"primary_rate_limit":
    limited&&(retryAfter!==null||response.status===429)?"rate_limit_indicated":
    response.status===403?"forbidden_unknown":"unexpected_http_status";
  const e=new Error(stage+"_read_failed:"+response.status);
  e.readDiagnostic={stage,day,http_status:response.status,reason,authenticated,
    rate_limit_remaining:remaining,rate_limit_reset:reset,retry_after_seconds:retryAfter};
  return e;
}
export async function checkABC({scheduled,mode="off",token="",clock=Date.now,request=fetch}){
  if(mode==="off") return {status:"disabled"};
  if(mode!=="observe"&&mode!=="dispatch") throw new Error("invalid_watchdog_mode");
  if(!validWindow(scheduled,clock())) return {status:"outside_warsaw_window"};
  if(mode==="dispatch"&&!token) throw new Error("missing_abc_dispatch_token");
  const day=local(scheduled).day;
  const headers={"User-Agent":"multimodel-abc-watchdog","Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"};
  if(token) headers.Authorization=`Bearer ${token}`;
  const get=async(path,accept)=>request(BASE+path,{method:"GET",headers:{...headers,...(accept?{Accept:accept}:{})},redirect:"manual"});
  // Do not dispatch the pre-migration workflow. It lacks the daily reservation.
  const source=await get(WORKFLOW_FILE,"application/vnd.github.raw+json");
  if(source.status!==200) throw readFailure('workflow',source,day,!!token);
  const code=await source.text();
  if(!code.includes("expected_warsaw_day:")||!code.includes("vars.MM_COLLECTION_ENABLED == 'true'")||!code.includes("tools.mm_paid_claim forecast")||!code.includes("external_dispatch_wrong_warsaw_day")) return {status:"protected_workflow_not_deployed",day};
  const history=await get(RUNS);
  if(history.status!==200) throw readFailure('run',history,day,!!token);
  const data=await history.json();
  if(!Array.isArray(data.workflow_runs)||!Number.isInteger(data.total_count)||data.total_count<data.workflow_runs.length||data.workflow_runs.length===0&&data.total_count>0) throw new Error("invalid_run_list");
  let previous=false;
  for(const run of data.workflow_runs){
    const t=Date.parse(run.created_at);
    if(!Number.isFinite(t)||typeof run.status!=="string"||run.head_branch!=="main") throw new Error("invalid_run_metadata");
    if(run.status!=="completed") return {status:"existing_active_run",day};
    if(local(t).day>=day) return {status:"existing_today_run",day};
    previous=true;
  }
  if(data.total_count>data.workflow_runs.length&&!previous) throw new Error("incomplete_run_list");
  const tag=await get(`/git/ref/tags/mm-paid-forecast-${day}`);
  if(tag.status===200) return {status:"paid_attempt_reserved",day};
  if(tag.status!==404) throw readFailure('claim',tag,day,!!token);
  if(!validWindow(scheduled,clock())) return {status:"window_closed_before_dispatch",day};
  if(mode==="observe") return {status:"would_dispatch",day};
  // Exactly one POST per invocation, never retry uncertain responses.
  // GitHub's atomic paid claim is the final cross-trigger race protection.
  let response;
  try {
    response=await request(BASE+DISPATCH,{method:"POST",headers:{...headers,"Content-Type":"application/json"},redirect:"manual",body:JSON.stringify({ref:"main",inputs:{expected_warsaw_day:day}})});
  } catch {
    return {status:"dispatch_unconfirmed",day};
  }
  if(response.status!==204&&response.status!==200) return {status:"dispatch_unconfirmed",day,http_status:response.status};
  return {status:"dispatch_accepted",day};
}
async function scheduled(controller,env){
  try{
    const result=await checkABC({scheduled:controller.scheduledTime,mode:env.ABC_WATCHDOG_MODE??"off",token:env.ABC_DISPATCH_TOKEN??""});
    console.log("ABC_WATCHDOG",JSON.stringify(result));
  }catch(e){
    if(e.readDiagnostic) console.log("ABC_WATCHDOG_READ_FAILURE",JSON.stringify(e.readDiagnostic));
    throw e;
  }
}
export default {scheduled};
