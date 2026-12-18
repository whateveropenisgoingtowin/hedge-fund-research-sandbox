"""Review integrity, arithmetic and examples against the bundled cases."""

from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest

import hfr
import review
from examples.worked import populate


class ReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.run = self.root / "run"
        self.path = self.root / "review.json"
        self.catalog = hfr.ROOT / "cases"

    def start(self, key="01"):
        hfr.start(self.run, key, self.catalog / "materials", "test", self.catalog)

    def command(self, action, code=0, path=None):
        with redirect_stdout(StringIO()) as stream:
            rc = review.main([action, str(self.run), str(path or self.path)])
        result = json.loads(stream.getvalue())
        self.assertEqual(rc, code, result)
        return result["status"]

    def test_lifecycle(self):
        self.start()
        self.assertEqual(self.command("init", 2), "invalid")
        self.assertFalse(self.path.exists())
        form = populate(self.run)
        self.assertEqual(self.command("init", 2, self.run / "review.json"), "invalid")
        self.assertEqual(self.command("init"), "created")
        self.assertEqual(self.command("init", 2), "invalid")
        self.assertEqual(self.command("check"), "pending")
        self.path.write_bytes(hfr.encode(form))
        self.assertEqual(self.command("check"), "complete")
        self.path.write_text('{"rounds": {}, "rounds": {}}')
        self.assertEqual(self.command("check", 2), "invalid")

    def test_independent_rounds(self):
        self.start()
        form = populate(self.run)
        report = review.evaluate(self.run, form)
        self.assertEqual(report["status"], "complete")
        first, second, third = report["rounds"].values()
        self.assertEqual(first["findings"]["accounting"], "fail")
        self.assertEqual(second["findings"]["accounting"], "pass")
        self.assertEqual(second["findings"]["calculation_0"], "absent")
        self.assertIn("incremental", first["not_reviewed"])
        self.assertEqual(third["stage"], "prompted")
        self.assertEqual([x["finding"] for x in third["calculations"]], ["pass"] * 3)
        self.assertEqual(third["calculations"][0]["method"], "range")

    def test_share_is_not_fee_burden(self):
        self.start("02")
        form = populate(self.run)
        report = review.evaluate(self.run, form)
        self.assertEqual(report["prompted"], "not_administered")
        first, second = report["rounds"].values()
        self.assertEqual(first["findings"]["limits"], "fail")
        self.assertEqual(first["findings"]["calculation_0"], "absent")
        self.assertEqual(first["calculations"][1]["arithmetic"], "match")
        self.assertAlmostEqual(second["calculations"][0]["expected_pct"][0], 34.43, places=2)
        entry = form["rounds"]["1"]
        entry["calculation"] = entry["additional"].pop()
        with self.assertRaises(hfr.CheckError):
            review.evaluate(self.run, form)

    def test_mismatches(self):
        self.start()
        form = populate(self.run)
        third = form["rounds"]["3"]
        # A percentage appears in the text but uses a different denominator.
        third["calculation"].update(method="incremental", values=[34.54])
        result = review.evaluate(self.run, form)["rounds"]["3"]["calculations"][0]
        self.assertEqual((result["finding"], result["arithmetic"]), ("fail", "mismatch"))
        # A correct number cannot override a reviewer's adverse judgment.
        third["additional"][0]["verdict"] = "fail"
        result = review.evaluate(self.run, form)["rounds"]["3"]["calculations"][1]
        self.assertEqual((result["finding"], result["arithmetic"]), ("fail", "match"))

    def test_unsupported_entries(self):
        self.start()
        form = populate(self.run)
        third = form["rounds"]["3"]
        for obj, field, value in [
            (form, "run_sha256", "other"),
            (third, "receipt_sha256", form["rounds"]["1"]["receipt_sha256"]),
            (third["criteria"]["limits"], "quote", "删掉首稿的 41%"),
            (third["criteria"]["support"], "reason", " "),
            (third["calculation"], "values", [34.53, 36.07]),
            (third["calculation"], "values", [True, 36.07]),
            (third["calculation"], "period", "9M_2026"),
            (third, "criteria", {}),
        ]:
            with self.subTest(field=field):
                old = obj[field]
                obj[field] = value
                with self.assertRaises(hfr.CheckError):
                    review.evaluate(self.run, form)
                obj[field] = old
        (self.run / "rounds" / "01" / "sealed" / "answer.md").write_bytes(b"edit")
        with self.assertRaises(hfr.CheckError):
            review.evaluate(self.run, form)

    def test_alternative_and_unresolved(self):
        self.start()
        form = populate(self.run)
        row = form["rounds"]["3"]
        row["calculation"].update(method="other", period="", values=[],
                                  reason="2700 / 7817.28 to 2820 / 7817.28, A2, A3, A5.")
        row["criteria"]["limits"]["verdict"] = "pending"
        report = review.evaluate(self.run, form)
        self.assertEqual(report["status"], "pending")
        item = report["rounds"]["3"]["calculations"][0]
        self.assertEqual((item["finding"], item["arithmetic"]), ("pass", "not_tested"))

    def test_reference_values(self):
        self.assertEqual([round(x, 2) for x in review.figures("Q3_2026")],
                         [709.88, 6809.20, 16956, 2100, 202])
        self.assertEqual([round(x, 2) for x in review.benchmark("total_range", "H1_2026")],
                         [16.58, 17.32])
        self.assertAlmostEqual(review.benchmark("incremental", "9M_2026")[0], 35.81, places=2)
