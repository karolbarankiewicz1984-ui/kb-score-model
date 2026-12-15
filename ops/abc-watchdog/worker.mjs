// Independent ABC trigger; no sport providers or R2 access.
const BASE="https://api.github.com/repos/karolbarankiewicz1984-ui/kb-score-model";
const WORKFLOW="github-models-v2-daily-audit.yml";
const RUNS="/actions/workflows/"+WORKFLOW+"/runs?branch=main&per_page=100";
const DISPATCH="/actions/workflows/"+WORKFLOW+"/dispatches";
const REVIEWED_FILES={
  [".github/workflows/"+WORKFLOW]: "e7e7a744e3e51991c49fff70d0be02ba312a0c20",
  "tools/mm_paid_claim.py": "1c870dd5297087fd0740cd5f2b59f788ea08192a",
  "tools/panel_prepare.py": "ceaeafa7e78459addda82f1b9fbf357f8812df60"
};
const KNOWN_TAG="/git/ref/tags/mm-paid-forecast-2026-12-13";
const KNOWN_TAG_SHA="96305ca1780783f9616141a933ec45f2b9fce5eb";
const MAX_PAGES=5;
const fmt=new Intl.DateTimeFormat("en-GB",{timeZone:"Europe/Warsaw",year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",hourCycle:"h23"});
function local(ms){
  if(!Number.isFinite(ms)) throw new Error("invalid_timestamp");
  const p=Object.fromEntries(fmt.formatToParts(new Date(ms)).map(x=>[x.type,x.value]));
  return {day:`${p.year}-${p.month}-${p.day}`,minute:Number(p.hour)*60+Number(p.minute)};
}
function validWindow(scheduled,now){
  const s=local(scheduled), n=local(now);
  // Fixed UTC slot is 26 minutes AFTER GitHub's 07:17 UTC cron all year.
  const utc=new Date(scheduled);
  return utc.getUTCHours()===7 && utc.getUTCMinutes()===43 && s.day===n.day &&
    now>=scheduled && now-scheduled<=20*60*1000;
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
export async function checkABC({scheduled,mode="off",token="",armed=false,clock=Date.now,request=fetch}){
  if(mode==="off") return {status:"disabled"};
  if(mode!=="observe"&&mode!=="dispatch") throw new Error("invalid_watchdog_mode");
  if(!validWindow(scheduled,clock())) return {status:"outside_warsaw_window"};
  if(mode==="dispatch"&&!token) throw new Error("missing_abc_dispatch_token");
  const day=local(scheduled).day;
  const headers={"User-Agent":"multimodel-abc-watchdog","Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"};
  if(token) headers.Authorization=`Bearer ${token}`;
  const get=async(path,accept)=>request(BASE+path,{method:"GET",headers:{...headers,...(accept?{Accept:accept}:{})},redirect:"manual"});
  const read=async(path,stage)=>{
    const response=await get(path);
    if(response.status!==200) throw readFailure(stage,response,day,!!token);
    return response.json();
  };
  const branch=await read("/branches/main","branch");
  const sha=branch?.commit?.sha;
  if(branch?.name!=="main"||!(/^[a-f0-9]{40}$/.test(sha??""))) throw new Error("invalid_main_revision");
  // Check exact Git blob identity, not strings which could appear in comments.
  for(const [path,reviewed] of Object.entries(REVIEWED_FILES)){
    const file=await read("/contents/"+path+"?ref="+sha,"workflow");
    if(file?.type!=="file"||file.path!==path||file.sha!==reviewed) return {status:"protected_workflow_not_deployed",day};
  }
  let total=null;
  const seen=new Set();
  for(let page=1;page<=MAX_PAGES;page++){
    const data=await read(RUNS+"&page="+page,"run");
    if(!Array.isArray(data.workflow_runs)||!Number.isInteger(data.total_count)||data.total_count<0||
       data.workflow_runs.length!==Math.min(100,Math.max(0,data.total_count-(page-1)*100))||
       (total!==null&&total!==data.total_count)) throw new Error("invalid_or_changed_run_list");
    total=data.total_count;
    let today=false;
    for(const run of data.workflow_runs){
      const t=Date.parse(run.created_at);
      if(!Number.isFinite(t)||!Number.isSafeInteger(run.id)||run.id<=0||seen.has(run.id)||
         typeof run.status!=="string"||run.head_branch!=="main") throw new Error("invalid_run_metadata");
      seen.add(run.id);
      if(run.status!=="completed") return {status:"existing_active_run",day};
      if(local(t).day>=day) today=true;
    }
    // A today's run alone blocks dispatch regardless of any older active run.
    if(today) return {status:"existing_today_run",day};
    if(seen.size===total) break;
    if(page===MAX_PAGES) return {status:"incomplete_run_list",day};
  }
  const tag=await get("/git/ref/tags/mm-paid-forecast-"+day);
  if(tag.status===200) return {status:"paid_attempt_reserved",day};
  if(tag.status!==404) throw readFailure("claim",tag,day,!!token);
  if(!validWindow(scheduled,clock())) return {status:"window_closed_before_dispatch",day};
  if(mode==="observe") return {status:"would_dispatch",day,reviewed_sha:sha,authenticated:!!token};
  // Production prerequisites are fail-closed. Operator must independently
  // approve quota, variables, logs, branch rules and token before arming.
  if(!armed||branch.protected!==true) return {status:"dispatch_not_armed_or_main_unprotected",day};
  const known=await read(KNOWN_TAG,"known_claim");
  if(known?.ref!=="refs/tags/mm-paid-forecast-2026-12-13"||known?.object?.sha!==KNOWN_TAG_SHA)
    return {status:"claim_read_permission_unproven",day};
  const again=await read("/branches/main","branch");
  if(again?.name!=="main"||again?.protected!==true||again?.commit?.sha!==sha)
    return {status:"main_revision_changed",day};
  if(!validWindow(scheduled,clock())) return {status:"window_closed_before_dispatch",day};
  // Exactly one POST per invocation, never retry uncertain responses.
  // GitHub's atomic paid claim is the final cross-trigger race protection.
  let response;
  try {
    response=await request(BASE+DISPATCH,{method:"POST",headers:{...headers,"Content-Type":"application/json"},redirect:"manual",body:JSON.stringify({ref:"main",inputs:{expected_warsaw_day:day,expected_main_sha:sha}})});
  } catch {
    return {status:"dispatch_unconfirmed",day};
  }
  if(response.status!==204&&response.status!==200) return {status:"dispatch_unconfirmed",day,http_status:response.status};
  return {status:"dispatch_accepted",day};
}
async function scheduled(controller,env){
  try{
    const result=await checkABC({scheduled:controller.scheduledTime,mode:env.ABC_WATCHDOG_MODE??"off",token:env.ABC_DISPATCH_TOKEN??"",armed:env.ABC_DISPATCH_ARMED==="true"});
    console.log("ABC_WATCHDOG",JSON.stringify(result));
  }catch(e){
    if(e.readDiagnostic) console.log("ABC_WATCHDOG_READ_FAILURE",JSON.stringify(e.readDiagnostic));
    throw e;
  }
}
export default {scheduled};
