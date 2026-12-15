import {test} from "node:test";
import assert from "node:assert/strict";
import {checkABC} from "./worker.mjs";
const WIN=Date.parse("2026-12-15T07:43:00Z");
const SUM=Date.parse("2027-07-01T07:43:00Z");
const SHA="a".repeat(40);
const FILES={
  ".github/workflows/github-models-v2-daily-audit.yml":"e7e7a744e3e51991c49fff70d0be02ba312a0c20",
  "tools/mm_paid_claim.py":"1c870dd5297087fd0740cd5f2b59f788ea08192a",
  "tools/panel_prepare.py":"ceaeafa7e78459addda82f1b9fbf357f8812df60"
};
function run(id,created_at="2026-12-14T03:00:00Z",status="completed"){
 return {id,created_at,status,head_branch:"main"};
}
function fixture(o={}){
 const calls=[];let branchReads=0;
 const response=(status,value,headers={})=>({status,json:async()=>value,headers:{get:k=>headers[k]??null}});
 const request=async(url,options)=>{
   assert.ok(url.startsWith("https://api.github.com/repos/karolbarankiewicz1984-ui/kb-score-model/"));
   assert.equal(options.redirect,"manual");
   const p=new URL(url),path=p.pathname.split("/kb-score-model")[1];calls.push({path,method:options.method,auth:!!options.headers.Authorization,body:options.body});
   if(options.method==="POST"){if(o.network)throw Error("network");return response(o.post??204);}
   if(o.fail&&path.includes(o.fail.path))return response(o.fail.status,{},o.fail.headers);
   if(path==="/branches/main")return response(200,{name:"main",protected:o.protected??true,commit:{sha:++branchReads>1&&o.moved?"b".repeat(40):SHA}});
   if(path.startsWith("/contents/")){
     const file=path.slice(10);assert.equal(p.searchParams.get("ref"),SHA);
     return response(200,{type:"file",path:file,sha:o.badFile===file?"c".repeat(40):FILES[file]});
   }
   if(path.includes("/runs")){
     const page=Number(p.searchParams.get("page")),rows=o.rows??[run(1)];
     return response(200,o.badList??{total_count:rows.length,workflow_runs:rows.slice((page-1)*100,page*100)});
   }
   if(path.includes("2026-12-13"))return response(o.knownStatus??200,{ref:"refs/tags/mm-paid-forecast-2026-12-13",object:{sha:o.badKnown?"d".repeat(40):"96305ca1780783f9616141a933ec45f2b9fce5eb"}});
   if(path.includes("/git/ref/"))return response(o.tag??404,{});
   throw Error("unexpected_path");
 };
 return {calls,request};
}
async function check(f,opts={}){
 return checkABC({scheduled:WIN,clock:()=>WIN,mode:"observe",request:f.request,...opts});
}
test("winter and summer slot after GitHub cron, no POST in observe",async()=>{
 for(const stamp of [WIN,SUM]){
   const f=fixture();assert.equal((await check(f,{scheduled:stamp,clock:()=>stamp})).status,"would_dispatch");
   assert.equal(f.calls.filter(c=>c.method==="POST").length,0);
   const other=fixture();assert.equal((await check(other,{scheduled:stamp-3600000,clock:()=>stamp-3600000})).status,"outside_warsaw_window");assert.equal(other.calls.length,0);
 }
 for(const delta of [-1,1200001]){
   const f=fixture();assert.equal((await check(f,{clock:()=>WIN+delta})).status,"outside_warsaw_window");assert.equal(f.calls.length,0);
 }
 const f=fixture();assert.equal((await check(f,{mode:"off"})).status,"disabled");assert.equal(f.calls.length,0);
});
test("exact reviewed workflow, claim and helper blob identities; no text heuristic",async()=>{
 for(const path of Object.keys(FILES)){
   const f=fixture({badFile:path});assert.equal((await check(f)).status,"protected_workflow_not_deployed");assert.ok(f.calls.every(c=>c.method==="GET"));
 }
});
test("full bounded pagination, old active run, today's run and reservation",async()=>{
 for(const [o,want] of [
   [{rows:[run(2,"2026-12-15T05:00:00Z")]},"existing_today_run"],
   [{rows:[run(2,"2026-12-15T05:00:00Z","queued")]},"existing_active_run"],
   [{rows:[...Array.from({length:100},(_,i)=>run(i+1)),run(101,"2026-12-12T00:00:00Z","in_progress")]},"existing_active_run"],
   [{rows:Array.from({length:501},(_,i)=>run(i+1))},"incomplete_run_list"],
   [{tag:200},"paid_attempt_reserved"]]){
   const f=fixture(o);assert.equal((await check(f)).status,want);assert.ok(f.calls.every(c=>c.method==="GET"));
 }
 for(const badList of [{total_count:31,workflow_runs:[]},{total_count:2,workflow_runs:[run(1),run(1)]}]){
   const f=fixture({badList});await assert.rejects(check(f));assert.ok(f.calls.every(c=>c.method==="GET"));
 }
});
test("dispatch gates, exact revision input, no retry after uncertain POST",async()=>{
 const opts={mode:"dispatch",token:"test-placeholder",armed:true};
 await assert.rejects(check(fixture(),{mode:"dispatch"}),/missing_abc_dispatch_token/);
 for(const [o,extra,want] of [[{}, {armed:false},"dispatch_not_armed_or_main_unprotected"],[{protected:false},{},"dispatch_not_armed_or_main_unprotected"],[{badKnown:true},{},"claim_read_permission_unproven"],[{moved:true},{},"main_revision_changed"]]){
   const f=fixture(o);assert.equal((await check(f,{...opts,...extra})).status,want);assert.ok(f.calls.every(c=>c.method==="GET"));
 }
 for(const o of [{post:204},{post:200},{post:302},{post:503},{network:true}]){
   const f=fixture(o);const result=await check(f,opts);
   assert.equal(result.status,(o.post===204||o.post===200)?"dispatch_accepted":"dispatch_unconfirmed");
   const posts=f.calls.filter(c=>c.method==="POST");assert.equal(posts.length,1);assert.equal(posts[0].auth,true);
   assert.deepEqual(JSON.parse(posts[0].body),{ref:"main",inputs:{expected_warsaw_day:"2026-12-15",expected_main_sha:SHA}});
 }
 const f=fixture();let t=0;assert.equal((await check(f,{...opts,clock:()=>++t===1?WIN:WIN+1200001})).status,"window_closed_before_dispatch");assert.ok(f.calls.every(c=>c.method==="GET"));
});
test("authenticated observe only GET; 403/429 diagnostics and redirects fail closed",async()=>{
 const f=fixture();assert.equal((await check(f,{token:"test-placeholder"})).status,"would_dispatch");assert.ok(f.calls.every(c=>c.auth&&c.method==="GET"));
 for(const path of ["/branches/","/contents/","/runs","/git/ref/"]){
   for(const [status,headers,reason] of [[403,{"x-ratelimit-remaining":"0"},"primary_rate_limit"],[429,{"retry-after":"60"},"rate_limit_indicated"],[403,{"retry-after":"secret-looking-string"},"forbidden_unknown"],[307,{},"unexpected_http_status"],[503,{},"unexpected_http_status"]]){
     const f=fixture({fail:{path,status,headers}});
     await assert.rejects(check(f,{mode:"dispatch",token:"test-placeholder",armed:true}),e=>{
       assert.equal(e.readDiagnostic.reason,reason);assert.equal(e.readDiagnostic.http_status,status);
       assert.ok(!JSON.stringify(e.readDiagnostic).includes("test-placeholder"));assert.ok(!JSON.stringify(e.readDiagnostic).includes("secret-looking-string"));return true;
     });assert.ok(f.calls.every(c=>c.method==="GET"));
   }
 }
});
