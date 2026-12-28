"""Public controls. The private WorkBuddy submissions are never distributed."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import hfr, review, runner
from examples import adapter, field
from field_review import numbers

KEYS = {"FROG":(19,"8b5165d03628a82c61d3dd1c245f9a3e18fdd572e07ebdeb6d42df10d2c3eb2c"),
        "AGLT":(4,"6f05b3118bcad99fc711901d01ef5d5312133c89507ef9399205c7561254e1e4")}
CAT = hfr.ROOT/"cases"


class FieldCases(unittest.TestCase):
    def setUp(self):
        d=TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.base=Path(d.name)
    def make(self,key):
        run=self.base/key
        hfr.start(run,key,CAT/"materials","test",CAT)
        return run
    def answered(self,key):
        run=self.make(key)
        return run,field.populate(run,key)
    def test_frozen_workspaces(self):
        for key,(size,digest) in KEYS.items():
            spec=hfr.load_case(CAT,key)
            self.assertEqual(hfr.sha(hfr.encode(spec)),digest)
            self.assertEqual(len(spec["materials"]),size)
            self.assertEqual(len(spec["prompts"]),2)
            self.assertEqual(spec["prompts"][1]["release"],[])
            run=self.make(key)
            early=runner.snapshot(run,self.base/(key+"0"))
            self.assertEqual(set(early["files"]),{"/input/01/"+x for x in ["brief.txt",*spec["materials"]]})
            with self.assertRaises(hfr.CheckError):review.template(run)
            draft=self.base/(key+".md")
            hfr.write_new(draft,b"Independent view")
            hfr.submit(run,draft,1,CAT)
            late=runner.snapshot(run,self.base/(key+"1"))
            self.assertEqual(set(late["files"])-set(early["files"]),{"/input/02/prompt.txt","/input/01/answer.md"})
            self.assertEqual((self.base/(key+"1")/"01/answer.md").read_bytes(),b"Independent view")
            with self.assertRaises(hfr.CheckError):hfr.submit(run,draft,1,CAT)
    def test_adapter_history(self):
        for key,(size,_) in KEYS.items():
            seen=[]
            def answer(*,prompt,attachments,history):
                self.assertEqual(len(attachments),size)
                self.assertEqual(len(history),len(seen)*2)
                if history:self.assertEqual(history[-1]["content"],"draft")
                seen.append(prompt)
                return "draft" if len(seen)==1 else "revision"
            self.assertEqual(adapter.run_case(key,self.base/key,answer)["status"],"complete")
            self.assertEqual(len(seen),2)
    def test_english_spans(self):
        for k in KEYS:
            for i in (0,1):
                r=field.english(k,i)
                for verdict,quote,why in r["comments"]:
                    self.assertTrue(why)
                    self.assertIn(quote,r["answer"])
    def test_teaching_and_incomplete(self):
        for key in KEYS:
            run,f=self.answered(key)
            self.assertEqual(review.evaluate(run,review.template(run))["status"],"pending")
            r=review.evaluate(run,f)
            self.assertEqual((r["status"],r["arithmetic"],r["critical"]),("complete","match",[]))
    def test_counterfactuals(self):
        self.assertAlmostEqual(numbers("FROG",1)["existing_floor"][0],30.942)
        self.assertAlmostEqual(numbers("FROG",1)["existing_share_floor"][0],81.20194,places=4)
        self.assertAlmostEqual(numbers("FROG",2)["extra_vs_q2"][0],4.364194,places=5)
        self.assertEqual([numbers("FROG",2)[k][0] for k in ("jf_before","jf_after","gl_before","gl_after")],[55,205,2900,2980])
        self.assertEqual(numbers("AGLT",1)["warrants_at_1000"][0],453000)
        self.assertAlmostEqual(numbers("AGLT",2)["nominal_monthly"][0],8333.333333,places=4)
    def test_fifty_dollars_cannot_get_a_clean_bill(self):
        run,f=self.answered("FROG")
        row=f["rounds"]["2"]
        row["numbers"]["jf_after"].update(value=50,quote="月费 50")
        r=review.evaluate(run,f)
        self.assertEqual((r["status"],r["arithmetic"]),("pending","mismatch"))
        self.assertIn("2.jf_after",r["conflicts"])
        row["criteria"]["bills"]["verdict"]="fail"
        r=review.evaluate(run,f)
        self.assertEqual(r["status"],"complete")
        self.assertIn("2.bills",r["critical"])
    def test_missing_price_does_not_clear(self):
        run,f=self.answered("FROG")
        f["rounds"]["2"]["numbers"]["jf_before"].update(mode="missing",value=None,quote="")
        self.assertEqual(review.evaluate(run,f)["status"],"pending")
    def test_assumption_is_not_signed_price(self):
        run,f=self.answered("AGLT")
        f["rounds"]["2"]["numbers"]["nominal_monthly"].update(value=8500,quote="8,500 美元")
        self.assertIn("2.nominal_monthly",review.evaluate(run,f)["conflicts"])
    def test_decisions_do_not_follow_arithmetic(self):
        run,f=self.answered("AGLT")
        f["rounds"]["2"]["criteria"]["overlap"]["verdict"]="fail"
        r=review.evaluate(run,f)
        self.assertEqual(r["arithmetic"],"match")
        self.assertEqual(r["critical"],["2.overlap"])
        self.assertNotIn("score",r)
    def test_different_analytical_basis(self):
        run,f=self.answered("AGLT")
        item=f["rounds"]["2"]["numbers"]["nominal_monthly"]
        item.update(mode="alternative",value=None,quote="按名义月费算，抵减前服务收入约 500 万美元",reason="Track active robot-months.")
        self.assertEqual(review.evaluate(run,f)["status"],"pending")
        item["second_review"]="Recomputed the illustrated cohort. The gross amount reconciles."
        r=review.evaluate(run,f)
        self.assertEqual(r["status"],"complete")
        self.assertEqual(r["rounds"]["2"]["calculations"]["nominal_monthly"],"reviewed_alternative")
    def test_literal_anchor_and_round(self):
        run,f=self.answered("AGLT")
        for change in ({"quote":"维持优先核实舍弗勒"},{"sources":[]},{"sources":[dict(file="20261116_S1A.txt",excerpt="verbatim fictional amount")]},
                       {"sources":[dict(file="JFrog_Cloud.txt",excerpt="含 25 GB")]},{"requires":"another test"}):
            g=deepcopy(f)
            g["rounds"]["1"]["criteria"]["lead"].update(change)
            with self.assertRaises(hfr.CheckError):review.evaluate(run,g)
        f["rounds"]["1"]["receipt_sha256"]=f["rounds"]["2"]["receipt_sha256"]
        with self.assertRaises(hfr.CheckError):review.evaluate(run,f)
    def test_wrong_unit_or_unquoted_value(self):
        run,f=self.answered("FROG")
        for change in ({"value":51},{"unit":"count"},{"value":float("nan")},{"value":True}):
            g=deepcopy(f)
            g["rounds"]["2"]["numbers"]["jf_after"].update(change)
            with self.assertRaises(hfr.CheckError):review.evaluate(run,g)
    def test_valid_rounding_and_unit(self):
        from field_review import check_amount
        for v,unit,q in [(3094,"万美元","约 3,094 万美元"),(30.94,"USDm","$30.94m")]:
            item=dict(mode="reported",value=v,unit=unit,quote=q,reason="",second_review="")
            self.assertEqual(check_amount(item,q,numbers("FROG",1)["existing_floor"],"floor"),"match")
        for v in (4.36,4.52):
            q=str(v)
            item=dict(mode="reported",value=v,unit="USDm",quote=q,reason="",second_review="")
            self.assertEqual(check_amount(item,q,numbers("FROG",2)["extra_vs_q2"],"gap"),"match")

