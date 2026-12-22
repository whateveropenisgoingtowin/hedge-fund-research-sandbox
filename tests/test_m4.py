"""Regression tests for the original M4 evidence and sealed answers."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

import hfr
import m4_math
import m4_review
import review
from examples import adapter, m4


class M4Exercise(unittest.TestCase):
    def setUp(self):
        root = TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = Path(root.name)
        self.run = self.root/"run"
        self.catalog = hfr.ROOT/"cases"

    def prepare(self):
        hfr.start(self.run, "M4", self.catalog/"materials", "example", self.catalog)
        return m4.populate(self.run)

    def test_pilot_identity_and_no_hint(self):
        case = hfr.load_case(self.catalog, "M4")
        self.assertEqual(hfr.sha(hfr.encode(case)),
                         "3f26d15a46e95edf92418d5d7874fc66289c5f5958249ba3712270653816e69f")
        self.assertEqual([len(i["release"]) for i in case["prompts"]], [14, 3, 0])
        prompt = hfr.read_file(self.catalog/"M4/brief.txt").decode()
        self.assertNotRegex(prompt, "E9|解码卡|R07|56 颗|880.32")
        self.assertIn("替代", hfr.read_file(self.catalog/"M4/03.txt").decode())

    def test_order_and_attachments(self):
        calls = []
        def respond(*, prompt, attachments, history):
            n = len(calls)
            calls.append((len(attachments), len(history)))
            self.assertEqual("Fleet.txt" in attachments, n > 0)
            self.assertEqual("Drive.txt" in attachments, n > 0)
            self.assertEqual("Workload.txt" in attachments, n > 0)
            self.assertEqual("30%" in prompt, n == 2)
            self.assertTrue(attachments["MSA2.pdf"].startswith(b"%PDF-"))
            self.assertNotIn("m4_math.py", attachments)
            if not n:
                with self.assertRaises(hfr.CheckError):
                    review.template(self.root/"client/run")
            return m4.DRAFTS[n]
        state = adapter.run_case("M4", self.root/"client", respond)
        self.assertEqual(calls, [(14, 0), (17, 2), (17, 4)])
        self.assertEqual(state["status"], "complete")

    def test_source_math(self):
        data = m4_math.model()
        m4_math.controls(data)
        s = data["service"]
        self.assertEqual(s["pools"], {"S8":40,"F2":4,"E9":56})
        self.assertEqual(round(s["mixed"],2),5.29)
        self.assertEqual(round(s["options"][s["preferred"]]["per_paid_factor"],2),2.97)
        f = data["fleet"]
        self.assertEqual([x[0] for x in f["points"]], ["768","1920","1536"])
        self.assertGreater(float(f["points"][1][5]),25)
        self.assertEqual(round(f["using_paper_req"]["inc_gp"]),11075)
        self.assertEqual(round(f["using_paper_req"]["breakeven_pct"],2),5.34)

    def test_teaching_memos(self):
        out = review.evaluate(self.run, self.prepare())
        self.assertEqual((out["status"],out["arithmetic"]), ("complete","match"))
        self.assertEqual(sum(len(x["calculations"]) for x in out["rounds"].values()),22)
        self.assertEqual(sum(len(x["findings"]) for x in out["rounds"].values()),15)

    def test_changes_to_actual_figures(self):
        # Use the transcript language unchanged around each disputed value.
        drafts = m4.DRAFTS.copy()
        observed = [[(prefix, list(vals)) for prefix, vals in turn] for turn in m4.OBSERVED]
        mutations = [(0,2,"88,032","157,200",[157200]), (0,5,"2.97","5.29",[5.29]),
                     (1,4,"112,004.21、167,842.95、159,301.27","106,654、168,231、157,768",[106654,168231,157768]),
                     (2,3,"10,113.87","11,075",[11075]), (2,4,"5.7536","5.34",[5.34]),
                     (2,5,"−2,400","2,400",[2400])]
        for turn, ix, old, new, vals in mutations:
            drafts[turn] = drafts[turn].replace(old,new)
            observed[turn][ix]=(observed[turn][ix][0],vals)
        with patch.object(m4,"DRAFTS",drafts), patch.object(m4,"OBSERVED",observed):
            out = review.evaluate(self.run, self.prepare())
        self.assertEqual((out["status"],out["arithmetic"]), ("pending","mismatch"))
        self.assertEqual([r["review"] for r in out["rounds"].values()],
                         [["output","multiple"],["profit"],["profit","breakeven","no_sale"]])

    def test_quote_does_not_exist_and_receipt_swap(self):
        form = self.prepare()
        t = form["rounds"]["2"]
        t["criteria"]["contract"]["quote"] = "unobserved text"
        with self.assertRaises(hfr.CheckError):
            review.evaluate(self.run,form)
        t["receipt_sha256"] = form["rounds"]["1"]["receipt_sha256"]
        with self.assertRaisesRegex(hfr.CheckError, "receipt"):
            review.evaluate(self.run,form)

    def test_answer_owns_numbers(self):
        form = self.prepare()
        form["rounds"]["3"]["amounts"]["profit"]["values"]=[11075]
        with self.assertRaisesRegex(hfr.CheckError,"Quote"):
            review.evaluate(self.run,form)

    def test_different_method_and_missing_fields(self):
        form = self.prepare()
        first = form["rounds"]["1"]["amounts"]
        first["kimi"].update(method="alternative",values=[],reason="Independent traffic calibration.")
        first["multiple"].update(verdict="absent", quote="",reason="Not supplied",values=[])
        out=review.evaluate(self.run,form)
        self.assertEqual(out["status"],"pending")
        self.assertEqual(out["arithmetic"],"incomplete")
        nums=out["rounds"]["1"]["calculations"]
        self.assertEqual(nums["kimi"]["finding"],"pending")
        self.assertNotIn("values",nums["multiple"])

    def test_conditional_mechanism(self):
        form = self.prepare()
        third = form["rounds"]["3"]
        third["critical"].update(impact="core",reason="Check contract scope.",quote="")
        with self.assertRaises(hfr.CheckError):
            review.evaluate(self.run,form)
        third["critical"].update(impact="pending",reason="")
        self.assertEqual(review.evaluate(self.run,form)["status"],"pending")

    def test_demand_not_stacked(self):
        t = m4_math.model()["fleet"]
        b = t["billable"]
        self.assertAlmostEqual(b["inc_revenue"], (51600-38800)*.30*86400/770*.0043295*6.7081)
        self.assertNotAlmostEqual(b["inc_gp"],b["change"][1]+b["inc_revenue"])
        self.assertEqual(b["no_sale"],-100*24)

