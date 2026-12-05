import copy
import unittest
from tools.mm_quality_verify import calculate,verify_hit

class IndependentOracleTests(unittest.TestCase):
    def test_hand_calculated_metrics_prices_and_cluster_count(self):
        rows=[dict(fixture_id='one',probability=.8,hit=True,price=1.5),dict(fixture_id='one',probability=.4,hit=False,price=None)]
        m=calculate(rows)
        self.assertAlmostEqual(m['brier'],.1);self.assertEqual(m['hit_rate'],.5)
        self.assertEqual(m['simulated_roi'],.5);self.assertEqual(m['independent_fixtures'],1)
    def test_result_oracle_rejects_wrong_side_and_push(self):
        r=dict(fixture_id='f',market='handicap',selection='away',line=1.5,actual_goals=[2,1],hit=True,frozen_at_utc='2026-01-01T00:00:00Z')
        verify_hit(r);r['hit']=False
        with self.assertRaises(AssertionError):verify_hit(r)
        r.update(market='goals',selection='over',line=3)
        with self.assertRaisesRegex(AssertionError,'push'):verify_hit(r)

if __name__=='__main__':unittest.main()
