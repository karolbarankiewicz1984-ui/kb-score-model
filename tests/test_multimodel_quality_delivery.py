import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile
from github_models.panel_export import SECTIONS, SCHEMA, encode, digest
from github_models.quality_audit import report,partitions
from github_models.quality_holdout import BASELINE_SHA,START
from github_models.quality_progress import progress
from tools.panel_quality_attach import attach
from tools.panel_publish import check,compare
from tests.test_multimodel_quality_holdout import run
from tests.test_multimodel_quality_audit import row


def observation():
    return dict(receipt=run(),proof=dict(verified_main_collector=True,collector_run=456,source_run=123,source_attempt=1,
        source_sha='a'*40,artifact_id=789,artifact_sha256='b'*64,artifact_created_at='2026-12-05T08:01:00Z'))


class DeliveryTest(unittest.TestCase):
    def test_artifact_publication_not_self_reported_clock_controls_reservation(self):
        o=observation()
        p=progress([o],as_of='2026-12-06T16:00:00Z');self.assertEqual(p['reserved_fixtures'],1)
        o['proof']['artifact_created_at']='2026-12-06T15:00:00Z'
        p=progress([o],as_of='2026-12-06T16:00:00Z')
        self.assertEqual(p['reserved_fixtures'],0);self.assertEqual(p['late_publication_fixtures'],1)
        self.assertEqual(p['independent_settled_fixtures'],0)

    def test_missing_attempt_and_provenance_fail_closed(self):
        for k,v in [('verified_main_collector',False),('source_attempt',2),('source_sha','c'*40),('artifact_created_at','2026-12-05T07:30:00Z')]:
            o=observation();o['proof'][k]=v
            with self.assertRaises(ValueError):progress([o],as_of='2026-12-06T16:00:00Z')

    def test_progress_deduplicates_whole_fixtures_and_never_promotes(self):
        o=observation();p=progress([o,o],as_of='2026-12-06T16:00:00Z')
        self.assertEqual(p['reserved_fixtures'],1)
        self.assertFalse(p['top_eligible']);self.assertFalse(p['independent_validation_ready'])
        self.assertEqual(progress([],as_of='2026-12-05T08:00:00Z')['status'],'no_verified_receipts')

    def test_registered_baseline_does_not_move_holdout_or_leak_future_rows(self):
        r=row(as_of_utc='2026-12-06T08:00:00Z')
        with self.assertRaisesRegex(ValueError,'after_observation'):partitions([r],START)
        plan=partitions([r],START,['all-baseline-queue'],registered_baseline=BASELINE_SHA)
        self.assertIn('all-baseline-queue',plan['future_holdout']['excluded_fixture_ids'])
        self.assertFalse(plan['calibration_authorized'])
        with self.assertRaises(ValueError):partitions([dict(r,frozen_at_utc=START)],START,registered_baseline=BASELINE_SHA)
        with self.assertRaises(ValueError):partitions([r],START,registered_baseline='c'*40)

    def test_collector_runs_and_uploads_before_audit_without_new_paid_trigger(self):
        s=Path('.github/workflows/mm-split-audit.yml').read_text()
        self.assertLess(s.index('Store immutable prospective receipt'),s.index('python -m pip install'))
        self.assertLess(s.index('Reserve future holdout'),s.index('Audit previous predictions'))
        self.assertNotIn('schedule:',s)
        self.assertNotIn('ODDSPAPI_KEY',s)

    def test_timely_features_are_not_backdated_or_claimed_complete(self):
        r=run();f=r['fixtures'][0]['quality_feature_receipt']
        self.assertEqual(f['observed_at_utc'],r['observed_at_utc'])
        self.assertFalse(f['completeness_before_forecast_proven']);self.assertIsNone(f['score'])
        from tests.test_multimodel_quality_holdout import bundle
        b=bundle();b['markets']['markets'][0]['probability']=float('nan')
        with self.assertRaises(ValueError):run(b)

    def test_optional_extension_preserves_eight_payloads_and_same_cutoff_guard(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);at='2026-12-04T07:01:42Z'
            replay=dict(schema='multimodel-quality-replay-v1',as_of_utc=at,rows=[],engine_sha='a'*40,archive_sha=BASELINE_SHA,history_sha256=digest(encode([])),events_sha256=digest(encode([])),sources=[])
            r=report(replay,d,{'schema':'multimodel-priced-shadow-outcomes-v1','entries':[]},START,registered_baseline=BASELINE_SHA)
            sections={s:{} for s in SECTIONS};sections['AUDIT']={'abc':{'as_of_utc':at}}
            sections['RESULTS']={'source_results':[],'source_events':[]}
            data={s+'.json':encode(v) for s,v in sections.items()}
            m=dict(schema=SCHEMA,forecast_cutoff_utc=at,audit_as_of_utc=at,publication='local_only',historical_snapshot=True,
                sources={k:{'run_id':i+1} for i,k in enumerate(['abc','odds','audit'])},files={k:{'sha256':digest(v),'bytes':len(v)} for k,v in data.items()})
            base=d/'base.zip';out=d/'enriched.zip'
            with ZipFile(base,'w') as z:
                for k,v in data.items():z.writestr(k,v)
                z.writestr('MANIFEST.json',encode(m))
            original=base.read_bytes();p=progress([],as_of='2026-12-05T08:00:00Z')
            attach(base,r,p,out);current=check(out)
            from tools.panel_quality_status import inspect
            self.assertEqual(inspect(base),"base_only")
            self.assertEqual(inspect(out),"verified_mm06")
            self.assertEqual(base.read_bytes(),original)
            with ZipFile(out) as z:
                self.assertEqual(set(z.namelist()),set(data)|{'MANIFEST.json'})
                for k,v in data.items():
                    if k!='AUDIT.json':self.assertEqual(z.read(k),v)
            with self.assertRaisesRegex(ValueError,'same_cutoff'):compare(current,m)
            with self.assertRaises(FileExistsError):attach(base,r,p,out)
            r['summary'][0]['positions']=1
            with self.assertRaises(AssertionError):attach(base,r,p,d/'corrupt.zip')
            self.assertFalse((d/'corrupt.zip').exists())
            self.assertEqual(base.read_bytes(),original)

if __name__=='__main__':unittest.main()

class TransportGuardsTest(unittest.TestCase):
    def test_receipt_download_auth_failure_preserves_base(self):
        from tools.panel_quality_prepare import receipt_progress
        with tempfile.TemporaryDirectory() as d,patch('tools.panel_quality_prepare.api',side_effect=RuntimeError('403')):
            with self.assertRaisesRegex(RuntimeError,'403'):receipt_progress(Path(d),'2026-12-05T08:00:00Z')
            self.assertEqual(list(Path(d).iterdir()),[])

    def test_foreign_main_collector_is_not_trusted(self):
        from tools.panel_quality_prepare import receipt_progress
        r=dict(path='.github/workflows/mm-split-audit.yml',head_branch='main',repository={'full_name':'other/repo'},head_repository={'full_name':'other/repo'})
        with tempfile.TemporaryDirectory() as d,patch('tools.panel_quality_prepare.api',return_value={'workflow_runs':[r]}):
            with self.assertRaisesRegex(ValueError,'untrusted_collector'):receipt_progress(Path(d),'2026-12-05T08:00:00Z')

    def test_expired_or_future_odds_are_not_promoted(self):
        from tools.panel_quality_prepare import download_odds
        items=[dict(id=1,name='oddspapi-daily',expired=True,created_at='2026-12-04T08:00:00Z'),dict(id=2,name='oddspapi-daily',expired=False,created_at='2026-12-06T08:00:00Z')]
        with tempfile.TemporaryDirectory() as d,patch('tools.panel_quality_prepare.api',return_value={'artifacts':items}),patch('tools.panel_quality_prepare.fetch') as download:
            with self.assertRaisesRegex(ValueError,'no_verified'):download_odds(Path(d),'2026-12-05T08:00:00Z')
            download.assert_not_called()

    def test_private_enrichment_is_optional_and_cannot_replace_base_on_error(self):
        s=Path('panel/private-publisher.workflow.example.yml').read_text()
        block=s.split('      - name: Enrich private snapshot')[1].split('      - name: Validate local bundle')[0]
        self.assertIn('continue-on-error: true',block);self.assertIn('set -euo pipefail',block)
        self.assertLess(block.index('python -m tools.panel_quality_prepare'),block.index('mv '))
        self.assertIn('github.event.repository.private',s)

class DeliveryStatusTest(unittest.TestCase):
    def test_invalid_report_proof_never_claims_verified_delivery(self):
        from tools.panel_quality_status import inspect
        from tests.test_panel_private_sync import make
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"bad.zip"
            for d in (None, {"schema":"multimodel-quality-delivery-v1","report":{},"verification":{"status":"FAIL"}}, {"schema":"multimodel-quality-delivery-v1","report":{},"verification":{"status":"PASS","report_sha256":"wrong"}}):
                make(path,payload={"mm06":d})
                with self.assertRaises(ValueError):inspect(path)

    def test_publication_summary_preserves_existing_guards(self):
        s=Path("panel/private-publisher.workflow.example.yml").read_text()
        for value in ("id: enrich","id: inspect","id: write","MM06_PAYLOAD=","MM06_PUBLICATION=","GITHUB_STEP_SUMMARY","not_published","continue-on-error: true","tools.panel_quality_status","--publish-private"):
            self.assertIn(value,s)
        self.assertIn("steps.prepare.outputs.ready == 'true' && (inputs.publish || github.event_name == 'schedule')",s)


class RepeatPublicationTest(unittest.TestCase):
    def test_only_observation_clock_can_be_noop_not_a_write(self):
        from datetime import datetime, timezone
        from tools.panel_publish import publish
        from tests.test_panel_private_sync import Storage
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            at="2026-12-06T08:00:00Z"
            replay=dict(schema="multimodel-quality-replay-v1",as_of_utc=at,rows=[],
                        engine_sha="a"*40,archive_sha=BASELINE_SHA,
                        history_sha256=digest(encode([])),events_sha256=digest(encode([])),sources=[])
            r=report(replay,root,{"schema":"multimodel-priced-shadow-outcomes-v1","entries":[]},
                     START,registered_baseline=BASELINE_SHA)
            sections={s:{} for s in SECTIONS}
            sections["AUDIT"]={"abc":{"as_of_utc":at}}
            sections["RESULTS"]={"source_results":[],"source_events":[]}
            data={s+".json":encode(v) for s,v in sections.items()}
            manifest=dict(schema=SCHEMA,forecast_cutoff_utc=at,audit_as_of_utc=at,
                          publication="local_only",historical_snapshot=True,
                          sources={k:{"run_id":i+1} for i,k in enumerate(["abc","odds","audit"])},
                          files={k:{"sha256":digest(v),"bytes":len(v)} for k,v in data.items()})
            def write(path, payload, m):
                m=copy.deepcopy(m)
                m["files"]={k:{"sha256":digest(v),"bytes":len(v)} for k,v in payload.items()}
                with ZipFile(path,"w") as z:
                    for k,v in payload.items():z.writestr(k,v)
                    z.writestr("MANIFEST.json",encode(m))
                return path
            base=write(root/"base.zip",data,manifest)
            old=root/"old.zip";candidate=root/"candidate.zip"
            attach(base,r,progress([observation()],as_of="2026-12-06T09:00:00Z"),old)
            attach(base,r,progress([observation()],as_of="2026-12-06T10:00:00Z"),candidate)
            storage=Storage(old.read_bytes())
            clock=lambda:datetime(2026,12,6,11,tzinfo=timezone.utc)
            self.assertEqual(publish(storage,"test",candidate,clock=clock),"unchanged")
            self.assertEqual(storage.old,old.read_bytes());self.assertFalse(storage.puts)
            # Strict manifest-only comparison remains unchanged for all callers.
            with self.assertRaisesRegex(ValueError,"same_cutoff"):
                compare(check(candidate),check(old))
            with ZipFile(candidate) as z:
                m=check(candidate);payload={k:z.read(k) for k in m["files"]}
            for mutation in ("receipt","report","other_audit","other_file","source","base_only","future","reverse","format","descriptor","source_only","oldest_only","source_digest","member_digest"):
                with self.subTest(mutation=mutation):
                    q=copy.deepcopy(m);v=copy.deepcopy(payload)
                    audit=json.loads(v["AUDIT.json"])
                    if mutation=="receipt":audit["mm06"]["holdout_progress"]["reserved_fixtures"]+=1
                    elif mutation=="report":
                        audit["mm06"]["report"]["changed"]=True
                        audit["mm06"]["verification"]["report_sha256"]=digest(encode(audit["mm06"]["report"]))
                    elif mutation=="other_audit":audit["different"]=True
                    elif mutation=="other_file":v["RESULTS.json"]=encode({"changed":True})
                    elif mutation=="source":q["sources"]["abc"]["run_id"]+=1
                    elif mutation=="base_only":del audit["mm06"]
                    elif mutation=="future":audit["mm06"]["holdout_progress"]["as_of_utc"]="2027-01-01T00:00:00Z"
                    elif mutation=="reverse":audit["mm06"]["holdout_progress"]["as_of_utc"]="2026-12-06T08:30:00Z"
                    elif mutation=="source_only":q["sources"]["abc"]["run_id"]+=1
                    elif mutation=="oldest_only":q["oldest_audit_as_of_utc"]="2026-12-06T07:59:00Z"
                    elif mutation=="source_digest":q["sources"]["abc"]["zip_sha256"]="f"*64
                    elif mutation=="member_digest":q["sources"]["abc"]["members"]={"file":"f"*64}
                    v["AUDIT.json"]=encode(audit)
                    if mutation in ("source_only","oldest_only","source_digest","member_digest","format","descriptor"):
                        with ZipFile(old) as z:v["AUDIT.json"]=z.read("AUDIT.json")
                    if mutation=="format":v["AUDIT.json"]=b" "+v["AUDIT.json"]
                    bad=write(root/(mutation+".zip"),v,q)
                    if mutation=="descriptor":
                        q=check(bad);q["files"]["AUDIT.json"]["extra"]=True
                        with ZipFile(bad,"w") as z:
                            for k,raw in v.items():z.writestr(k,raw)
                            z.writestr("MANIFEST.json",encode(q))
                    with self.assertRaisesRegex(ValueError,"invalid_observation_chronology" if mutation=="future" else "same_cutoff"):
                        publish(storage,"test",bad,clock=clock)
                    self.assertEqual(storage.old,old.read_bytes());self.assertFalse(storage.puts)


    def test_future_observation_rejected_even_without_previous_snapshot(self):
        from datetime import datetime, timezone
        from tools.panel_publish import publish
        from tests.test_panel_private_sync import Storage, make
        with tempfile.TemporaryDirectory() as d:
            path=make(Path(d)/"future.zip",payload={"mm06":{"holdout_progress":{
                "as_of_utc":"2027-01-01T00:00:00Z","registered_start_utc":"2026-11-23T00:00:00Z","artifacts":[]}}})
            for storage in (Storage(),Storage(path.read_bytes())):
                with self.assertRaisesRegex(ValueError,"invalid_observation_chronology"):
                    publish(storage,"test",path,clock=lambda:datetime(2026,11,24,14,tzinfo=timezone.utc))
                self.assertFalse(storage.puts)
