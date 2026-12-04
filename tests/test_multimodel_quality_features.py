import copy
from datetime import datetime,timedelta,timezone
import unittest
from github_models.quality_features import components


def sample():
    rows=[];start=datetime(2026,1,1,tzinfo=timezone.utc)
    for i in range(60):
        t=start+timedelta(days=i)
        rows.append(dict(fixture_id=str(i),source_fixture_id='src'+str(i),variant='A',market='goals',selection='over',line=2.5,probability=.8,hit=i%5!=0,status='settled',
                         frozen_at_utc=(t-timedelta(hours=2)).isoformat(),kickoff_utc=t.isoformat(),result_completed_at_utc=(t+timedelta(hours=2)).isoformat(),result_published_at_utc=(t+timedelta(hours=3)).isoformat()))
    target=dict(fixture_id='new',variant='A',market='goals',probability=.8,model_probabilities={'one':.8,'two':.7},frozen_at_utc='2026-03-10T00:00:00Z')
    evidence={'history':dict(available=True,available_at_utc='2026-03-09T00:00:00Z'),'optional':dict(available=False)}
    return target,rows,evidence


class FeatureTests(unittest.TestCase):
    def test_components_and_not_probability_score(self):
        t,r,e=sample();s=components(t,r,e)
        for k,v in dict(historical_reliability=.84,probability=.8,completeness=.5,agreement=.9,stability=1.0).items():self.assertAlmostEqual(s['components'][k],v)
        self.assertEqual(s['score'],47.94);self.assertFalse(s['top_eligible'])
    def test_future_labels_feature_timestamps_and_overlap(self):
        for mode in ('label','feature','target','duplicate','windows','single'):
            t,r,e=sample()
            if mode=='label':r[-1]['result_published_at_utc']=t['frozen_at_utc']
            if mode=='feature':e['history']['available_at_utc']=t['frozen_at_utc']
            if mode=='target':t['fixture_id']='0'
            if mode=='duplicate':r.append(copy.deepcopy(r[0]))
            if mode=='windows':r=r[:-1]
            if mode=='single':t['model_probabilities']={'one':.8}
            with self.subTest(mode=mode):self.assertIsNone(components(t,r,e)['score'])
    def test_monotonic_components_no_input_mutation(self):
        t,r,e=sample();before=copy.deepcopy((t,r,e));a=components(t,r,e)
        self.assertEqual((t,r,e),before)
        t['model_probabilities']['two']=.8
        self.assertGreater(components(t,r,e)['score'],a['score'])

if __name__=='__main__':unittest.main()
