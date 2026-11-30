import unittest
from github_models.abc_filter import evaluate

class FilterTests(unittest.TestCase):
    def test_abc_and_agreement(self):
        p={"predictions":[
            {"fixture_id":"a","model_id":"github-elo","p_home":.81,"p_draw":.10,"p_away":.09},
            {"fixture_id":"a","model_id":"callumfm-dixon-coles","p_home":.78,"p_draw":.12,"p_away":.10}]}
        result=evaluate(p,{"markets":[]})
        by_market = {(row["market"], row["selection"], row["variant"]): row["probability_min"]
                     for row in result["candidates"]}
        expected = {("1X2", "1", variant): .78 for variant in ("A", "B")}
        for side, probability in (("1X", .90), ("12", .88)):
            expected.update({("double_chance", side, variant): probability for variant in ("A", "B", "C")})
        self.assertEqual(len(result["candidates"]), len(expected))
        self.assertEqual(by_market.keys(), expected.keys())
        for key, probability in expected.items():
            self.assertAlmostEqual(by_market[key], probability)
        self.assertEqual(result["counts"], {"A": 3, "B": 3, "C": 2})
    def test_invalid_probabilities_fail_closed(self):
        p={"predictions":[{"fixture_id":"a","model_id":"github-elo","p_home":.9,"p_draw":.9,"p_away":.9}]}
        with self.assertRaises(ValueError):
            evaluate(p,{"markets":[]})
    def test_binary_pair(self):
        p={"predictions":[]}
        events={"markets":[
            {"fixture_id":"a","model_id":"m","market":"goals","line":2.5,"selection":"over","probability":.82},
            {"fixture_id":"a","model_id":"m","market":"goals","line":2.5,"selection":"under","probability":.18}]}
        self.assertEqual(evaluate(p,events)["counts"],{"A":1,"B":1,"C":1})

if __name__=="__main__":
    unittest.main()
