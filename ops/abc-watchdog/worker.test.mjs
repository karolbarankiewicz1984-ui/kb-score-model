import {test} from "node:test";
import assert from "node:assert/strict";
import {checkABC} from "./worker.mjs";
function eq(a,b){if(JSON.stringify(a)!==JSON.stringify(b))throw new Error(`expected ${JSON.stringify(b)} got ${JSON.stringify(a)}`);}
function fixture(overrides={}){
  const calls=[];
  const source="expected_warsaw_day:\nvars.MM_COLLECTION_ENABLED == 'true'\ntools.mm_paid_claim forecast\nexternal_dispatch_wrong_warsaw_day";
  const old={created_at:"2026-11-30T20:11:12Z",status:"completed",head_branch:"main"};
  const response=(status,value)=>({status,headers:{get:k=>overrides.headers?.[k]??null},text:async()=>String(value??""),json:async()=>value});
  const request=async(url,options)=>{
    if(!url.startsWith("https://api.github.com/repos/karolbarankiewicz1984-ui/kb-score-model/"))throw new Error("unexpected_host_or_repo");
    eq(options.redirect,"manual");
    calls.push({url,method:options.method,body:options.body,auth:!!options.headers.Authorization});
    if(options.method==="POST"){
      if(overrides.networkFailure)throw new Error("network");
      return response(overrides.postStatus??204);
    }
    if(url.includes("/contents/"))return response(overrides.sourceStatus??200,overrides.source??source);
    if(url.includes("/runs?"))return response(overrides.runStatus??200,overrides.data??{total_count:1,workflow_runs:[old]});
    if(url.includes("/git/ref/"))return response(overrides.tagStatus??404,{});
    throw new Error("unexpected_path");
  };
  return {calls,request};
}
async function suite(check){
  const winter=Date.parse("2026-12-01T07:43:00Z");
  const summer=Date.parse("2026-07-01T06:43:00Z");
  const previous={created_at:"2026-11-30T20:11:12Z",status:"completed",head_branch:"main"};
  const today={created_at:"2026-12-01T07:17:00Z",status:"completed",head_branch:"main"};
  const cases=[
    ["off",{}, {mode:"off"},"disabled",0],
    ["wrong UTC slot in winter",{}, {scheduled:winter-3600000,clock:()=>winter-3600000},"outside_warsaw_window",0],
    ["stale event",{}, {clock:()=>winter+21*60000},"outside_warsaw_window",0],
    ["future event",{}, {clock:()=>winter-1000},"outside_warsaw_window",0],
    ["old workflow", {source:"workflow_dispatch:"},{},"protected_workflow_not_deployed",1],
    ["today success",{data:{total_count:1,workflow_runs:[today]}},{},"existing_today_run",2],
    ["today failed still not retried",{data:{total_count:1,workflow_runs:[{...today,conclusion:"failure"}]}},{},"existing_today_run",2],
    ["older active run",{data:{total_count:1,workflow_runs:[{...previous,status:"in_progress"}]}},{},"existing_active_run",2],
    ["queued today",{data:{total_count:1,workflow_runs:[{...today,status:"queued"}]}},{},"existing_active_run",2],
    ["reservation exists",{tagStatus:200},{},"paid_attempt_reserved",3],
    ["observe read-only",{},{},"would_dispatch",3],
    ["summer slot",{data:{total_count:0,workflow_runs:[]}}, {scheduled:summer,clock:()=>summer},"would_dispatch",3],
    ["wrong summer slot",{}, {scheduled:summer+3600000,clock:()=>summer+3600000},"outside_warsaw_window",0],
    ["dispatch",{}, {mode:"dispatch",token:"test-placeholder"},"dispatch_accepted",4],
    ["dispatch HTTP 200",{postStatus:200}, {mode:"dispatch",token:"test-placeholder"},"dispatch_accepted",4],
    ["redirect POST not retried",{postStatus:302}, {mode:"dispatch",token:"test-placeholder"},"dispatch_unconfirmed",4],
    ["uncertain POST",{postStatus:503}, {mode:"dispatch",token:"test-placeholder"},"dispatch_unconfirmed",4],
    ["network failure POST",{networkFailure:true}, {mode:"dispatch",token:"test-placeholder"},"dispatch_unconfirmed",4]
  ];
  let count=0;
  for(const [name,overrides,opts,status,n] of cases){
    const f=fixture(overrides);
    const r=await check({scheduled:winter,clock:()=>winter,mode:"observe",request:f.request,...opts});
    eq([name,r.status,f.calls.length],[name,status,n]);
    const posts=f.calls.filter(c=>c.method==="POST");
    eq(posts.length,n===4?1:0);
    if(posts.length){eq(JSON.parse(posts[0].body),{ref:"main",inputs:{expected_warsaw_day:"2026-12-01"}});eq(posts[0].auth,true);}
    if((opts.mode??"observe")==="observe")eq(f.calls.some(c=>c.auth),false);
    count++;
  }
  for(const [name,overrides,opts,error,n] of [
    ["no token",{}, {mode:"dispatch"},"missing_abc_dispatch_token",0],
    ["redirect source GET",{sourceStatus:302},{},"workflow_read_failed:302",1],
    ["redirect history GET",{runStatus:307},{},"run_read_failed:307",2],
    ["redirect reservation GET",{tagStatus:308},{},"claim_read_failed:308",3],
    ["source permission",{sourceStatus:403},{},"workflow_read_failed:403",1],
    ["run permission",{runStatus:403},{},"run_read_failed:403",2],
    ["malformed history",{data:{total_count:3,workflow_runs:[]}},{},"invalid_run_list",2],
    ["malformed run",{data:{total_count:1,workflow_runs:[{created_at:"bad",status:"completed",head_branch:"main"}]}},{},"invalid_run_metadata",2],
    ["reservation permission",{tagStatus:403},{},"claim_read_failed:403",3]
  ]){
    const f=fixture(overrides);let caught="";
    try{await check({scheduled:winter,clock:()=>winter,mode:"observe",request:f.request,...opts});}catch(e){caught=e.message;}
    eq([name,caught,f.calls.length],[name,error,n]);eq(f.calls.filter(x=>x.method==="POST").length,0);count++;
  }
  const f=fixture();let t=0;
  const r=await check({scheduled:winter,mode:"dispatch",token:"test-placeholder",request:f.request,clock:()=>t++===0?winter:winter+21*60000});
  eq(r.status,"window_closed_before_dispatch");eq(f.calls.length,3);count++;
  return count;
}
test("ABC external watchdog safety and Warsaw timing",async()=>assert.equal(await suite(checkABC),28));

test("optional token in observe authenticates reads but never posts",async()=>{
 const f=fixture(),winter=Date.parse("2026-12-01T07:43:00Z");
 const r=await checkABC({scheduled:winter,clock:()=>winter,mode:"observe",token:"test-placeholder",request:f.request});
 eq(r.status,"would_dispatch");eq(f.calls.length,3);eq(f.calls.every(c=>c.method==="GET"&&c.auth),true);
});
test("403/429 diagnostics classify only supported numeric evidence; never retry or POST",async()=>{
 const winter=Date.parse("2026-12-01T07:43:00Z");
 for(const [status,headers,reason] of [
 [403,{"x-ratelimit-remaining":"0","x-ratelimit-reset":"1796100000"},"primary_rate_limit"],
 [403,{"retry-after":"60"},"rate_limit_indicated"],
 [429,{},"rate_limit_indicated"],
 [403,{"retry-after":"secret-looking-string","x-ratelimit-remaining":"invalid"},"forbidden_unknown"]]){
   const f=fixture({sourceStatus:status,headers});
   await assert.rejects(checkABC({scheduled:winter,clock:()=>winter,mode:"dispatch",token:"test-placeholder",request:f.request}),e=>{
     eq(e.message,"workflow_read_failed:"+status);eq(e.readDiagnostic.reason,reason);eq(e.readDiagnostic.http_status,status);
     eq(e.readDiagnostic.authenticated,true);assert.ok(!JSON.stringify(e.readDiagnostic).includes("test-placeholder"));
     assert.ok(!JSON.stringify(e.readDiagnostic).includes("secret-looking-string"));return true;
   });
   eq(f.calls.length,1);eq(f.calls[0].method,"GET");
 }
});
