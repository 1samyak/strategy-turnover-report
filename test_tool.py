import unittest
from decimal import Decimal
from tool import analyze


class Tests(unittest.TestCase):
    def p(self):
        return {"cost_bps":10,"rebalance":[{"timestamp":"2026-01-01T00:00:00Z","nav":1000,"before":{"X":"0.6","Y":"0.4"},"after":{"X":"0.3","Y":"0.7"}}]}
    def test_gross(self):
        r=analyze(self.p())["rebalance"][0];self.assertEqual(r["gross_traded_weight"],Decimal(".6"));self.assertEqual(r["cash_inclusive_one_way_turnover"],Decimal(".3"))
    def test_cost(self):self.assertEqual(analyze(self.p())["total_estimated_cost"],Decimal(".6"))
    def test_cash(self):
        p=self.p();p["rebalance"][0].update(before={"CASH":1},after={"X":"0.5","CASH":"0.5"})
        r=analyze(p)["rebalance"][0];self.assertEqual(r["gross_traded_weight"],Decimal(".5"));self.assertEqual(r["cash_inclusive_one_way_turnover"],Decimal(".5"))
    def test_unchanged(self):
        p=self.p();p["rebalance"][0]["after"]=p["rebalance"][0]["before"]
        self.assertEqual(analyze(p)["total_estimated_cost"],0)
    def test_weight_sum(self):
        p=self.p();p["rebalance"][0]["after"]["X"]="0.2"
        with self.assertRaises(ValueError):analyze(p)
    def test_short_unsupported(self):
        p=self.p();p["rebalance"][0]["before"]={"X":"-0.2","CASH":"1.2"}
        with self.assertRaises(ValueError):analyze(p)
    def test_duplicates(self):
        p=self.p();p["rebalance"]*=2
        with self.assertRaises(ValueError):analyze(p)
