// Render the real React screen with local data; no browser, network or deployment.
import {build} from 'esbuild';
import {createRequire} from 'node:module';
import {mkdtempSync,readFileSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import assert from 'node:assert/strict';
const dir=mkdtempSync(join(tmpdir(),'mm-quality-render-'));
try{
 const outfile=join(dir,'render.cjs');
 await build({stdin:{contents:`import React from 'react';import {renderToStaticMarkup} from 'react-dom/server';import {QualityAuditView} from './src/quality-view.tsx';import {validateQuality} from './src/quality.ts';import {fixture} from './tests/quality-fixture.ts';export function render(raw){return renderToStaticMarkup(React.createElement(QualityAuditView,{initialReport:validateQuality(raw||fixture())}));}`,resolveDir:process.cwd()},bundle:true,platform:'node',format:'cjs',outfile,logLevel:'silent'});
 const {render}=createRequire(import.meta.url)(outfile);
 const raw=process.env.MM_QUALITY_EVIDENCE?JSON.parse(readFileSync(join(process.env.MM_QUALITY_EVIDENCE,'QUALITY_AUDIT.json'),'utf8')):undefined;
 const warnings=[];const previous=console.error;let html;
 try{console.error=(...args)=>warnings.push(args.join(' '));html=render(raw);}finally{console.error=previous;}
 assert.deepEqual(warnings,[],'React render warnings');
 for(const label of ['MM-06','Kalibracja:','Brier według daty','Szczegółowe rozliczenia','TOP pozostaje zablokowany','SHA-256 dowodu','Porównania na identycznych prognozach','Wnioski dla wariantu','Oczekujące pozycje','Nierozstrzygnięte pozycje'])assert.ok(html.includes(label),label);
 assert.equal((html.match(/<svg /g)||[]).length,2);
 assert.ok(!html.includes('NaN'));assert.ok(!html.includes('Infinity'));
 console.log('QUALITY_REACT_RENDER=PASS; charts=2; source='+(raw?'existing real report':'synthetic'));
}finally{rmSync(dir,{recursive:true,force:true});}
