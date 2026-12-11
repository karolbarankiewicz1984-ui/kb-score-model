import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
import {webcrypto} from 'node:crypto';
const origin='https://panel.example.test', code=readFileSync(new URL('../dist/sw.js',import.meta.url),'utf8');
function harness(){
 const handlers={},store=new Map(),calls=[],removed=[];let network=async()=>{throw Error('offline')},activated=false;
 const cache={put:async(k,v)=>store.set(k,v),match:async k=>store.get(k)};
 const caches={open:async()=>cache,keys:async()=>['multimodel-shell-old','unrelated-cache'],delete:async k=>removed.push(k)};
 const self={registration:{scope:origin+'/'},location:{origin},addEventListener:(k,v)=>handlers[k]=v,skipWaiting:async()=>{activated=true},clients:{claim:async()=>{}}};
 runInNewContext(code,{self,caches,URL,Response,Uint8Array,crypto:webcrypto,fetch:(...args)=>{calls.push(args);return network(...args)}});
 function event(name,request){let promise;handlers[name]({request,waitUntil:p=>{promise=p},respondWith:p=>{promise=p}});return promise;}
 return {store,calls,removed,event,network:f=>{network=f},activated:()=>activated};
}
function response(path,body='html',status=200,redirected=false,marker='v2',type='text/html'){
 const r=new Response(body,{status,headers:{'Content-Type':type,...(marker?{'X-MultiModel-Shell':marker}:{})}});
 Object.defineProperties(r,{url:{value:origin+path},redirected:{value:redirected}});return r;
}
const nav=(path='/')=>({url:origin+path,method:'GET',mode:'navigate',redirect:'manual'});
test('online navigation preserves original request, redirect and auth errors',async()=>{const h=harness();h.store.set(origin+'/',response('/'));for(const status of [200,302,401,403,503]){const req=nav(),r=response('/','server',status);h.network(async()=>r);assert.equal(await h.event('fetch',req),r);assert.equal(h.calls.at(-1)[0],req);}});
test('offline uses only canonical nonredirected authenticated shell',async()=>{const h=harness();h.store.set(origin+'/',response('/','good'));assert.equal(await (await h.event('fetch',nav())).text(),'good');for(const r of [response('/','bad',200,true),response('/','bad',200,false,null),response('/index.html','bad')]){h.store.set(origin+'/',r);assert.equal((await h.event('fetch',nav())).status,503);}});
test('API and recovery bypass service worker; unrelated paths not intercepted',()=>{const h=harness();for(const p of ['/api/panel/session','/api/panel/latest','/api/panel/recovery','/api/panel/recovery.js','/cdn-cgi/access/login','/other'])assert.equal(h.event('fetch',nav(p)),undefined);assert.ok(h.event('fetch',nav('/index.html'))?.then);});
test('install refuses redirected or non-authenticated shell; does not activate',async()=>{for(const r of [response('/','bad',200,true),response('/','bad',200,false,null)]){const h=harness();h.network(async()=>r);await assert.rejects(h.event('install'));assert.equal(h.activated(),false);assert.equal(h.store.size,0);assert.ok(h.calls.every(c=>c[1].redirect==='error'));assert.ok(h.calls.some(c=>c[0]===origin+'/'));assert.ok(!h.calls.some(c=>c[0]===origin+'/index.html'));}});
test('install accepts exact built assets and activates only after full download',async()=>{const h=harness();h.network(async url=>{const p=new URL(url).pathname, file=p==='/'?'index.html':p.slice(1);const type=p==='/'?'text/html':p.endsWith('.js')?'application/javascript':p.endsWith('.css')?'text/css':p.endsWith('.png')?'image/png':p.endsWith('.svg')?'image/svg+xml':'application/manifest+json';const data=readFileSync(new URL('../dist/'+file,import.meta.url));return response(p,data,200,false,'v2',type);});await h.event('install');assert.equal(h.activated(),true);assert.ok(h.store.size>=5);assert.ok(h.store.has(origin+'/'));assert.ok(!h.store.has(origin+'/index.html'));await h.event('activate');assert.deepEqual(h.removed,['multimodel-shell-old']);});
test('mixed deployment bytes fail installation atomically before writes',async()=>{const h=harness();h.network(async url=>{const p=new URL(url).pathname;return response(p,'wrong build',200,false,'v2',p==='/'?'text/html':p.endsWith('.js')?'application/javascript':'text/css');});await assert.rejects(h.event('install'));assert.equal(h.store.size,0);assert.equal(h.activated(),false);});
