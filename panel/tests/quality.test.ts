import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {validateQuality,calculate,qualityRows,pairedConclusion} from '../src/quality.ts';
import type {QualityRow} from '../src/quality.ts';
import {fixture} from './quality-fixture.ts';
test('validates independent arithmetic, null prices and filters',()=>{const r=validateQuality(fixture());assert.equal(r.summary[0].simulated_roi,.5);assert.equal(r.summary[0].brier,.3400000000000001);assert.equal(qualityRows(r,'A','goals','Test','settled').length,2);assert.equal(qualityRows(r,'A','corners','all','all').length,0);});
test('rejects corruption, alias counts, future freeze, price identity and TOP promotion',()=>{for(const mutate of [(r:any)=>r.summary[0].brier=.1,(r:any)=>r.rows.push(r.rows[0]),(r:any)=>r.rows[0].probability=NaN,(r:any)=>r.rows[0].quote.odds_captured_at_utc='2026-11-03T00:00:00Z',(r:any)=>r.rows[1].source_fixture_id='source0',(r:any)=>r.rows[0].frozen_at_utc='2026-11-03T00:00:00Z',(r:any)=>r.quality_score.top_eligible=true,(r:any)=>r.quality_score.production_score=80]){const r=fixture();mutate(r);assert.throws(()=>validateQuality(r));}});
test('does not mutate source or treat unresolved rows as settled',()=>{const r=fixture(),before=JSON.stringify(r);validateQuality(r);assert.equal(JSON.stringify(r),before);assert.equal(calculate([] as QualityRow[]).brier,null);});
test('waiting filter includes both archived pending statuses',()=>{
 const report=fixture();
 const row=report.rows[0];
 const statuses=['pending','pending_future','unresolved'];
 const withWaiting={...report,rows:[...report.rows,...statuses.map((status,i)=>({...row,fixture_id:`waiting-${i}`,status}))]};
 const validated=validateQuality(withWaiting);
 assert.deepEqual(qualityRows(validated,'A','all','all','pending').map(r=>r.status),statuses.slice(0,2));
 assert.deepEqual(qualityRows(validated,'A','all','all','unresolved').map(r=>r.status),['unresolved']);
});
test('paired conclusions require common matches and agreement of both measures',()=>{
 const report=validateQuality(fixture());
 const pair=report.paired_comparisons[0];
 assert.match(pairedConclusion({...pair,same_exact_forecasts:0}),/Brak wspólnych/);
 assert.match(pairedConclusion(pair),/Mniej niż 20/);
 const left={...pair.left_metrics,independent_fixtures:20,positions:25,brier:.18,log_loss:.55};
 const right={...pair.right_metrics,independent_fixtures:20,positions:25,brier:.20,log_loss:.59};
 const compared={...pair,same_exact_forecasts:25,left_metrics:left,right_metrics:right};
 assert.match(pairedConclusion(compared),/A ma niższe wartości obu miar/);
 assert.match(pairedConclusion({...compared,right_metrics:{...right,log_loss:.5}}),/nie wskazują tej samej przewagi/);
 assert.match(pairedConclusion({...compared,right_metrics:left}),/są takie same/);
});
test('real existing MM-06 report is accepted, without network', {skip:!process.env.MM_QUALITY_EVIDENCE},()=>{const r=validateQuality(JSON.parse(fs.readFileSync(process.env.MM_QUALITY_EVIDENCE+'/QUALITY_AUDIT.json','utf8')));assert.equal(r.rows.length,20801);assert.equal(r.slices.length,764);assert.equal(new Set(r.rows.filter(r=>r.status==='settled').map(r=>r.fixture_id)).size,795);});

import {embeddedQuality,newerQuality,validateDelivery} from '../src/quality.ts';
function delivery(){return {schema:'multimodel-quality-delivery-v1',delivery:'private_existing_snapshot',historical_report_has_own_cutoff:true,report:fixture(),verification:{status:'PASS',report_sha256:'a'.repeat(64)},holdout_progress:{schema:'multimodel-holdout-progress-v1',as_of_utc:'2026-12-05T08:00:00Z',registered_start_utc:'2026-12-05T00:00:00+01:00',receipt_count:0,reserved_fixtures:0,quarantined_fixtures:0,late_publication_fixtures:0,independent_settled_fixtures:0,independent_validation_ready:false,calibration_authorized:false,top_eligible:false,status:'no_verified_receipts',blockers:['training_lineage_unproven']}};}
test('loads automatic private delivery and retains compatibility with old bundles',()=>{assert.equal(embeddedQuality({abc:{}}),null);assert.equal(embeddedQuality({mm06:delivery()})?.report.rows.length,8);});
test('rejects corrupt automatic report, fake holdout completion and TOP activation',()=>{for(const modify of [(d:any)=>d.report.summary[0].brier=.9,(d:any)=>d.holdout_progress.independent_settled_fixtures=100,(d:any)=>d.holdout_progress.top_eligible=true,(d:any)=>d.holdout_progress.reserved_fixtures=1,(d:any)=>d.verification.status='skipped']){const d=delivery();modify(d);assert.throws(()=>validateDelivery(d));}});
test('missing or older optional report preserves previous verified local audit',()=>{const old=validateQuality(fixture()),next=validateQuality({...fixture(),as_of_utc:'2026-11-05T00:00:00Z'});assert.equal(newerQuality(next,null),next);assert.equal(newerQuality(next,old),next);assert.equal(newerQuality(old,next),next);assert.equal(newerQuality(null,next),next);});
