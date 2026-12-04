import copy
import unittest
from github_models.oddspapi_market import normalize_snapshot, complete_market_probabilities
from tests.test_github_models_oddspapi_market import payload, selection, CATALOG


def group(prices=(1.33,1.55,1.39)):
    return [dict(bookmaker='superbet.pl',market_id='dc',period='fulltime',market_type='doublechance',
                 player_prop=False,player_id='0',handicap=0,outcome_name=s,odds=p)
            for s,p in zip(('1X','2X','12'),prices)]


class DCNormalization(unittest.TestCase):
    def test_overlap_and_implied_elementary_probabilities(self):
        rows=group(); before=copy.deepcopy(rows); p=complete_market_probabilities(rows)
        self.assertAlmostEqual(sum(p),2,places=7)
        # P(1)=1-P(X2); P(X)=1-P(12); P(2)=1-P(1X).
        base=[1-p[1],1-p[2],1-p[0]]
        self.assertAlmostEqual(sum(base),1,places=7)
        self.assertTrue(all(0<=v<=1 for v in base))
        self.assertEqual(rows,before)

    def test_impossible_price_set_is_not_clipped(self):
        self.assertIsNone(complete_market_probabilities(group((1.01,100,100))))

    def test_identity_completeness_and_mixed_books_fail_closed(self):
        self.assertIsNone(complete_market_probabilities(group()[:2]))
        for field,value in [('outcome_name','1'),('bookmaker','other'),('market_id','other'),
                            ('period','p1'),('player_id','1'),('player_prop',True),('handicap',1),('odds',float('nan'))]:
            with self.subTest(field=field):
                rows=group();rows[0][field]=value
                self.assertIsNone(complete_market_probabilities(rows))

    def test_adapter_integration_and_exclusive_regression(self):
        raw=payload();catalog=copy.deepcopy(CATALOG)
        catalog.append(dict(marketId='dc',marketName='Double Chance Full Time',marketLength=3,
                            marketType='doublechance',period='fulltime',handicap=0,playerProp=False,
                            outcomes=[dict(outcomeId=str(i),outcomeName=s) for i,s in enumerate(('1X','2X','12'))]))
        raw['bookmakerOdds']['book-a']['markets']['dc']=dict(marketActive=True,outcomes={str(i):selection(p) for i,p in enumerate((1.33,1.55,1.39))})
        original=normalize_snapshot(payload(),CATALOG,captured_at_utc='2026-11-15T12:00:00Z')
        out=normalize_snapshot(raw,catalog,captured_at_utc='2026-11-15T12:00:00Z')
        self.assertEqual([r for r in out['quotes'] if r['market_id']!='dc'],original['quotes'])
        self.assertAlmostEqual(sum(r['no_vig_probability'] for r in out['quotes'] if r['market_id']=='dc'),2,places=7)
        del raw['bookmakerOdds']['book-a']['markets']['dc']['outcomes']['0']
        out=normalize_snapshot(raw,catalog,captured_at_utc='2026-11-15T12:00:00Z')
        self.assertTrue(all(r['no_vig_probability'] is None for r in out['quotes'] if r['market_id']=='dc'))

if __name__=='__main__':unittest.main()
