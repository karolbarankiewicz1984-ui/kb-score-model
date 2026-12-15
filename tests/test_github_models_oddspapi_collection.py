"""Collector response-shape and spending guards; no network calls."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from github_models.oddspapi_collect import extract_batch, _quota_state, _cache_catalog


class CollectorTests(unittest.TestCase):
    def test_documented_batch_shapes(self):
        game={"fixtureId":"id1","bookmakerOdds":{}}
        for payload in (game,[game],{"fixtures":[game]},{"data":[game]},{"id1":game}):
            with self.subTest(payload=type(payload).__name__):
                self.assertEqual(extract_batch(payload),[game])
        self.assertEqual(extract_batch({}),[])
        with self.assertRaisesRegex(ValueError,"unknown_shape"):
            extract_batch({"unknown_data":"something"})
        with self.assertRaisesRegex(ValueError,"list_schema"):
            extract_batch([{"bookmakerOdds":{}}])

    def test_polish_books_only_and_hard_limit(self):
        sub={"subscription_id":"a","is_active":True,"request_limit":250,
             "request_count":190,"bookmakers":{"superbet.pl":{}},"sport_ids":[10]}
        account={"current_subscription_id":"a","subscriptions":[sub]}
        state,sts=_quota_state(account,3)
        self.assertEqual(state["request_count"],190)
        self.assertFalse(sts)
        sub["request_count"]=198
        with self.assertRaisesRegex(RuntimeError,"reserve_guard"):
            _quota_state(account,3)
        sub["request_count"]=10
        sub["bookmakers"]={"efortuna.pl":{}}
        with self.assertRaisesRegex(RuntimeError,"polish_superbet"):
            _quota_state(account,1)

    def test_monthly_market_cache_reuses_catalog_without_provider(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"2026-11"/"markets.json"
            items=[{"marketId":i,"sportId":10} for i in range(120)]
            with patch("github_models.oddspapi_collect.api_get",return_value=items) as api:
                got,changed=_cache_catalog(path)
                self.assertTrue(changed)
                self.assertEqual(len(got),120)
                got,changed=_cache_catalog(path)
                self.assertFalse(changed)
                self.assertEqual(len(got),120)
                self.assertEqual(api.call_count,1)


if __name__=="__main__":
    unittest.main()


class QuotaRegression(unittest.TestCase):
    @staticmethod
    def account(count,limit=250,sub="a"):
        return {"current_subscription_id":sub,"subscriptions":[{"subscription_id":sub,"is_active":True,
            "request_limit":limit,"request_count":count,"bookmakers":{"superbet.pl":{}}}]}

    def test_exact_cache_boundary_and_invalid_cache(self):
        from github_models.oddspapi_collect import _read_catalog
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"markets.json"
            for n in (99,100,101):
                path.write_text(json.dumps({"provider":"oddspapi-v4","soccer_markets":[{"sportId":10,"marketId":i} for i in range(n)]}))
                self.assertEqual(_read_catalog(path) is not None,n>=100)
            path.write_text("{invalid")
            self.assertIsNone(_read_catalog(path))

    def test_full_collection_cache_boundaries_and_stale_counter(self):
        from github_models.oddspapi_collect import collect
        from collections import Counter
        items=[{"sportId":10,"marketId":i} for i in range(100)]
        links={"links":[{"status":"matched","tournament_id":i,"odds_fixture_id":str(i)} for i in range(9)]}
        for cache,count,allowed,expected in [(100,196,True,4),(100,197,False,0),(99,195,True,5),(99,196,False,0),(None,195,True,5),(None,196,False,0)]:
            with self.subTest(cache=cache,count=count),tempfile.TemporaryDirectory() as d:
                path=Path(d)/"2026-12"/"markets.json"
                if cache is not None:
                    path.parent.mkdir()
                    path.write_text(json.dumps({"provider":"oddspapi-v4","soccer_markets":items[:cache]}))
                calls=Counter()
                def api(endpoint,**kwargs):
                    calls[endpoint]+=1
                    return self.account(count) if endpoint=="account" else items if endpoint=="markets" else []
                with patch("github_models.oddspapi_collect.api_get",side_effect=api),patch("github_models.oddspapi_collect.join_fixtures",return_value=links),patch("github_models.oddspapi_collect.time.sleep"):
                    args=dict(now="2026-12-15T08:00:00Z",catalog_path=path,batches=3,output_dir=Path(d)/"out")
                    if allowed:
                        result=collect({},**args);self.assertEqual(result["billable_requests_made"],expected)
                    else:
                        with self.assertRaises(RuntimeError):collect({},**args)
                self.assertEqual(sum(v for k,v in calls.items() if k!="account"),expected)

    def test_local_high_water_and_no_retry(self):
        from github_models.oddspapi_collect import RunBudget
        budget=RunBudget(self.account(195),5)
        with patch("github_models.oddspapi_collect.api_get") as api:
            api.side_effect=lambda endpoint,**kw:self.account(195) if endpoint=="account" else {}
            for _ in range(5):budget.billed("fixtures",params={})
            with self.assertRaisesRegex(RuntimeError,"run_odds_spend_guard"):budget.billed("fixtures",params={})
            self.assertEqual(budget.upper,200)
        budget=RunBudget(self.account(195),5)
        with patch("github_models.oddspapi_collect.api_get",side_effect=[self.account(199),{},self.account(195)]) as api:
            budget.billed("fixtures",params={})
            with self.assertRaisesRegex(RuntimeError,"local_spend_guard"):budget.billed("fixtures",params={})
            self.assertEqual(budget.spent,1)
        budget=RunBudget(self.account(10),5)
        with patch("github_models.oddspapi_collect.api_get",side_effect=[self.account(10),TimeoutError()]):
            with self.assertRaises(TimeoutError):budget.billed("fixtures",params={})
            self.assertEqual(budget.spent,1)

    def test_subscription_change_blocks_before_charge(self):
        from github_models.oddspapi_collect import RunBudget
        budget=RunBudget(self.account(10),5)
        with patch("github_models.oddspapi_collect.api_get",return_value=self.account(10,sub="b")) as api:
            with self.assertRaisesRegex(RuntimeError,"subscription_changed"):budget.billed("fixtures",params={})
            self.assertEqual(api.call_count,1)
