import copy
from concurrent.futures import ThreadPoolExecutor
import tempfile
import unittest
from pathlib import Path
from github_models.quality_holdout import collect,save_receipt,merge_receipts


def bundle():
    at='2026-12-05T07:00:00Z';f=dict(fixture_id='new',country_code='PL',league_id='L',home_team_id='H',away_team_id='A',kickoff_utc='2026-12-06T15:00:00Z')
    row=dict(fixture_id='new',frozen_at_utc=at,probability=.8)
    return {k:dict(generated_at_utc=at,**{field:[f if k=='queues' else row.copy()]}) for k,field in [('queues','fixtures'),('frozen','predictions'),('markets','markets'),('shadow','candidates')]}


def run(b=None,base=None,at='2026-12-05T08:00:00Z'):
    return collect(b or bundle(),base or [],observed_at=at,source_run='123',source_attempt='1',source_sha='a'*40)


class HoldoutReceiptTests(unittest.TestCase):
    def test_repeated_cycles_and_aliases_do_not_inflate_pool(self):
        r=run();later=copy.deepcopy(r);later['observed_at_utc']='2026-12-05T09:00:00Z'
        self.assertEqual(merge_receipts([r,later,r])['reserved_fixtures'],1)
        later['fixtures'][0]['fixture']['fixture_id']='alias'
        self.assertEqual(merge_receipts([r,later])['reserved_fixtures'],0)

    def test_source_attempt_conflicts_fail_closed(self):
        r=run();other=copy.deepcopy(r);other['source_sha']='b'*40
        with self.assertRaisesRegex(ValueError,'conflicting_source_attempt'):merge_receipts([r,other])

    def test_collection_is_not_independent_validation(self):
        b=bundle();before=copy.deepcopy(b);r=run(b)
        self.assertEqual(len(r['fixtures']),1);self.assertEqual(b,before)
        self.assertFalse(r['independent_validation_ready']);self.assertEqual(r['independent_settled_fixtures'],0)

    def test_cutoff_midnight_and_schedule_delay(self):
        with self.assertRaisesRegex(ValueError,'not_started'):run(at='2026-12-04T22:59:59Z')
        self.assertFalse(run(at='2026-12-06T15:00:00Z')['fixtures'])
        b=bundle();b['frozen']['generated_at_utc']='2026-12-04T23:00:00Z'
        with self.assertRaisesRegex(ValueError,'freeze_outside'):run(b)

    def test_id_alias_and_missing_identity_excluded(self):
        b=bundle();q=copy.deepcopy(b['queues']);q['fixtures'][0]['fixture_id']='old-alias'
        self.assertFalse(run(b,[q])['fixtures'])
        b['queues']['fixtures'][0].pop('home_team_id');self.assertFalse(run(b)['fixtures'])

    def test_no_outcomes_or_revised_freeze(self):
        for field,value in [('hit',True),('frozen_at_utc','2026-12-05T06:00:00Z')]:
            b=bundle();b['shadow']['candidates'][0][field]=value
            self.assertFalse(run(b)['fixtures'])

    def test_duplicate_queue_and_orphan_fail(self):
        b=bundle();b['queues']['fixtures']*=2
        with self.assertRaisesRegex(ValueError,'duplicate'):run(b)
        b=bundle();b['markets']['markets'][0]['fixture_id']='orphan'
        with self.assertRaisesRegex(ValueError,'orphan'):run(b)

    def test_concurrent_idempotent_writes_conflicts_preserve_previous(self):
        r=run()
        with tempfile.TemporaryDirectory() as d:
            with ThreadPoolExecutor(4) as pool:list(pool.map(lambda _:save_receipt(d,r),range(8)))
            path=next(Path(d).glob('*.json'));before=path.read_bytes()
            bad=copy.deepcopy(r);bad['fixtures']=[]
            with self.assertRaisesRegex(ValueError,'immutable_receipt_conflict'):save_receipt(d,bad)
            self.assertEqual(path.read_bytes(),before)

if __name__=='__main__':unittest.main()
