"""Regression tests for staged inputs, independent findings and quoted schedules."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import hfr
import review
from examples import adapter, cisco


class CiscoTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.run = self.root / 'run'
        self.cat = hfr.ROOT / 'cases'

    def start(self):
        hfr.start(self.run,'CSCO',self.cat/'materials','example',self.cat)

    def example(self):
        self.start()
        return cisco.populate(self.run)

    def test_preview_only_serves_reader_and_referenced_pdfs(self):
        from preview import assets
        allowed=assets()
        self.assertEqual(len(allowed),10)
        self.assertEqual(allowed["/"],allowed["/index.html"])
        for name in ("CBP","FY26_AR","FY26_Q4","FY26_remarks","FY27_Q1","FY27_remarks","MFlashKV","MSA2"):
            mime,content=allowed["/cases/materials/"+name+".pdf"]
            self.assertEqual(mime,"application/pdf")
            self.assertTrue(content.startswith(b"%PDF-"))
        for name in ("/cases/materials/register.csv","/cisco_review.py","/cases/CSCO/03.txt"):
            self.assertNotIn(name,allowed)

    def test_callback_sees_only_released_materials(self):
        lengths = []
        def respond(prompt,attachments,history):
            n = len(lengths)
            self.assertIn('FY26_AR.pdf',attachments)
            self.assertEqual('register.csv' in attachments,n>0)
            self.assertEqual(len(history),n*2)
            lengths.append(len(attachments))
            attachments.clear()
            return cisco.DRAFTS[n]
        state = adapter.run_case('CSCO',self.root/'client',respond)
        self.assertEqual(state['status'],'complete')
        self.assertEqual(lengths,[17,27,27])

    def test_no_early_inputs_or_review(self):
        self.start()
        with self.assertRaises(hfr.CheckError):
            review.template(self.run)
        folder=self.run/'rounds/01/input'
        self.assertFalse((folder/'register.csv').exists())
        self.assertFalse((self.run/'rounds/02').exists())
        (folder/'register.csv').write_bytes(b'future')
        with self.assertRaises(hfr.CheckError):
            hfr.verify(self.run,self.cat)

    def test_invalid_release(self):
        data=json.loads(hfr.read_file(self.cat/'manifest.json'))
        data['cases']['CSCO']['prompts'][0]['release'].append('register.csv')
        (self.root/'manifest.json').write_bytes(hfr.encode(data))
        with self.assertRaisesRegex(hfr.CheckError,'release plan'):
            hfr.load_case(self.root,'CSCO')

    def test_reference_schedules_and_evidence(self):
        report=review.evaluate(self.run,self.example())
        self.assertEqual(report['status'],'complete')
        self.assertEqual(report['arithmetic'],'match')
        self.assertEqual(sum(len(r['findings']) for r in report['rounds'].values()),15)
        self.assertEqual(sum(len(r['calculations']) for r in report['rounds'].values()),21)
        cases=report['rounds']['3']['calculations']
        self.assertEqual(cases['expanded_adjusted']['reference'],[804.25,532,132,0])
        self.assertEqual(cases['expanded_net']['reference'],[36])

    def test_quote_cannot_be_taken_from_a_later_round(self):
        form=self.example()
        form['rounds']['1']['criteria']['judgment']['quote']='扩展累计增加 36'
        with self.assertRaisesRegex(hfr.CheckError,'exact text'):
            review.evaluate(self.run,form)

    def test_receipt_cannot_be_substituted(self):
        form=self.example()
        form['rounds']['2']['receipt_sha256']=form['rounds']['1']['receipt_sha256']
        with self.assertRaisesRegex(hfr.CheckError,'receipt'):
            review.evaluate(self.run,form)

    def test_wrong_reference_rejected_even_if_human_passed(self):
        form=self.example()
        fields=form['rounds']['3']['amounts']
        fields['expanded_original']=fields['original']
        report=review.evaluate(self.run,form)
        self.assertEqual(report['arithmetic'],'mismatch')
        self.assertEqual(report['rounds']['3']['calculations']['expanded_original']['finding'],'fail')

    def test_unquoted_numbers_cannot_replace_wrong_schedule(self):
        form=self.example()
        fields=form['rounds']['3']['amounts']
        fields['expanded_original']['quote']=fields['original']['quote']
        with self.assertRaisesRegex(hfr.CheckError,'actual values'):
            review.evaluate(self.run,form)

    def test_missing_is_separate_from_verified(self):
        form=self.example()
        form['rounds']['2']['amounts']['gap'].update(verdict='absent',quote='',reason='Missing',values=[])
        result=review.evaluate(self.run,form)
        self.assertEqual(result['arithmetic'],'incomplete')
        self.assertEqual(result['rounds']['2']['calculations']['gap']['finding'],'absent')

    def test_unjustified_extrapolation_and_hypothesis(self):
        form=self.example()
        uses=form["rounds"]["1"]["uses"]
        uses["installed_base"]["use"]="conditional_proxy"
        result=review.evaluate(self.run,form)
        self.assertEqual(result["scope_flags"][0]["action"],"review assumption")
        self.assertEqual(result["rounds"]["1"]["findings"]["forecast"],"pass")
        uses["installed_base"]["use"]="infer_cumulative"
        self.assertEqual(review.evaluate(self.run,form)["rounds"]["1"]["findings"]["forecast"],"fail")

    def test_equivalent_units(self):
        from unittest.mock import patch
        drafts=cisco.DRAFTS.copy()
        drafts[1]=drafts[1].replace("对应 753","对应 7.53 亿美元")
        self.start()
        with patch.object(cisco,"DRAFTS",drafts), patch.object(cisco,"EXAMPLES",list(zip(drafts,cisco.COMMENTS))), patch.object(cisco,"ANCHORS",[cisco.ANCHORS[0],["对应 7.53",*cisco.ANCHORS[1][1:]],cisco.ANCHORS[2]]):
            form=cisco.populate(self.run)
        check=form["rounds"]["2"]["amounts"]["one_percent"]
        check.update(unit="亿美元",values=[7.53])
        self.assertEqual(review.evaluate(self.run,form)["arithmetic"],"match")
        check.update(unit="USD millions")
        self.assertEqual(review.evaluate(self.run,form)["arithmetic"],"mismatch")

    def test_incomplete_review_is_pending(self):
        self.example()
        self.assertEqual(review.evaluate(self.run,review.template(self.run))['status'],'pending')
