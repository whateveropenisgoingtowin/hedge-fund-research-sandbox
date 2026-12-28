"""The public page must be self-contained and match the checked exercises."""
import json
from pathlib import Path
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET

import hfr
import walkthrough


class PublicReleaseTests(unittest.TestCase):
    def test_page_has_only_the_six_checked_exercises(self):
        page = walkthrough.build()
        self.assertEqual(page, hfr.read_file(hfr.ROOT / 'index.html'))
        data = json.loads(page.decode().split('const payload=', 1)[1].split(';\nconst {cases,files,refs}', 1)[0])
        self.assertEqual(data, json.loads(json.dumps(walkthrough.payload())))
        self.assertIn(data['note'], data['files'])
        self.assertEqual(set(data['files']) | set(data['pdfs'].values()) | set(data['companions']), hfr.members(hfr.ROOT / 'cases/materials'))
        self.assertEqual(len(data['pdfs']), 8)
        for name, text in data['files'].items():
            self.assertEqual(text.encode(), hfr.read_file(hfr.ROOT / 'cases/materials' / name))
        data = data['cases']
        self.assertEqual(set(data), {'01', '02', 'CSCO', 'M4', 'FROG', 'AGLT'})
        for key, n in [('01', 3), ('02', 2), ('CSCO', 3), ('M4', 3), ('FROG', 2), ('AGLT', 2)]:
            spec = hfr.load_case(hfr.ROOT / 'cases', key)
            self.assertEqual(data[key]['case_sha256'], hfr.sha(hfr.encode(spec)))
            self.assertEqual(set(data[key]['names']), {n for n in spec['materials'] if not n.endswith('.pdf')})
            self.assertEqual(len(data[key]['prompts']), n)
            for i, prompt in enumerate(spec['prompts']):
                self.assertEqual(data[key]['prompts'][i].encode(), hfr.read_file(
                    hfr.ROOT / 'cases' / key / prompt['file']))
            self.assertEqual(len(data[key]['samples']), n)
            for sample in data[key]['samples']:
                for verdict, snippet, reason in sample['comments']:
                    self.assertIn(snippet, sample['answer'])
                    self.assertTrue(reason)
                    self.assertIn(verdict, {'absent', 'pass', 'fail', 'partial'})

    def test_companions_are_linked_and_available_in_loopback_preview(self):
        public = walkthrough.payload()
        local = walkthrough.payload(local=True)
        self.assertEqual(set(public["companions"]), set(walkthrough.COMPANIONS))
        self.assertEqual(local["companions"], {})
        self.assertEqual(local["cases"], public["cases"])
        self.assertEqual(set(local["files"]), set(public["files"]) | set(public["companions"]))
        page = walkthrough.build()
        for name, url in public["companions"].items():
            self.assertTrue(url.endswith("/cases/materials/" + name))
            data = hfr.read_file(hfr.ROOT / "cases/materials" / name)
            self.assertEqual(local["files"][name].encode(), data)
            self.assertNotIn(name, public["files"])
            self.assertNotIn(data[:80], page)

    def test_offline_reader_never_interprets_filing_as_markup(self):
        page = walkthrough.build().decode()
        self.assertIn("default-src 'none'", page)
        self.assertIn("connect-src 'none'", page)
        self.assertEqual(page.count("</script>"), 1)
        template = hfr.read_file(hfr.ROOT / 'ui/desk.html').decode()
        self.assertNotRegex(template, r'(?i)https?://|<script\s+src|fetch\(|innerHTML|localStorage')
        self.assertIn("t.append(lines[i].slice", template)
        self.assertNotIn('type="file"', template)
        self.assertNotIn('importNote', template)
        self.assertIn('const pageLines=110;', template)
        self.assertIn("el('after').onclick", template)

    def test_private_page_requires_an_external_destination_and_original_bytes(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            note = folder / "note.txt"
            note.write_bytes(b"not the original")
            with self.assertRaisesRegex(hfr.CheckError, "private --out"):
                walkthrough.main(["--roadshow-note", str(note)])
            with self.assertRaisesRegex(hfr.CheckError, "outside"):
                walkthrough.main(["--roadshow-note", str(note), "--out", str(hfr.ROOT / "index.html")])
            out = folder / "new.html"
            with self.assertRaisesRegex(hfr.CheckError, "differs"):
                walkthrough.main(["--roadshow-note", str(note), "--out", str(out)])
            self.assertFalse(out.exists())

    def test_repository_links(self):
        for folder in ('', 'docs', 'cases'):
            for file in (hfr.ROOT / folder).glob('*.md'):
                for path in re.findall(r'\]\(([^)]+)\)', file.read_text(encoding='utf-8')):
                    if path.startswith(('https://','http://','#')):
                        continue
                    target = (file.parent / path.split('#',1)[0]).resolve()
                    self.assertIn(hfr.ROOT, target.parents)
                    self.assertTrue(target.is_file(), f"{file.name} points to {target}")

    def test_first_screen_and_readmes_leave_the_method_to_the_analyst(self):
        template = hfr.read_file(hfr.ROOT / 'ui/desk.html').decode()
        self.assertIn('let sample=false', template)
        for language in ('', '-zh'):
            name = 'README.zh-CN.md' if language else 'README.md'
            article = hfr.read_file(hfr.ROOT / name).decode()
            opening = re.sub(r'<details>.*?</details>', '', article, flags=re.S).split('## WorkBuddy',1)[0]
            self.assertIn(f'assets/cases{language}.svg', opening)
            for spoiler in ('5.29', '5.75%', '10,114', '56 devices', '56 颗', '633.25', '880.32'):
                self.assertNotIn(spoiler, opening)
            self.assertIn(f'assets/workspace{language}.svg', opening)
            tree = ET.fromstring(hfr.read_file(hfr.ROOT / f'assets/workspace{language}.svg'))
            words = ''.join(tree.itertext())
            self.assertIn('33,797', words)
            self.assertIn('25,060', words)
            for spoiler in ('≈ 37%', '36.96%', '40.16%', '34.54%', 'turns.svg', 'turns-zh.svg'):
                self.assertNotIn(spoiler, opening + words)

    def test_readme_diagrams(self):
        for lang in ('', '-zh'):
            diagram = ET.fromstring(hfr.read_file(hfr.ROOT / f'assets/turns{lang}.svg'))
            self.assertIn('≈ 37%', ''.join(diagram.itertext()))
            self.assertNotIn('script', [n.tag.split('}')[-1] for n in diagram.iter()])
