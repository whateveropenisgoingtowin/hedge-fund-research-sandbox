"""Exercise prepare.py with a miniature local manifest and invented inputs."""

from contextlib import redirect_stdout
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import hfr
import prepare


HTML = (
    '<html><head><title>ignore</title></head><body>'
    '<div style="margin:10px auto;--justify:justify"><p>甲  &amp;  乙<br>数据</p>'
    '<table><tr><th>项目</th><th>金额</th></tr><tr><td>收入</td><td>7</td></tr></table></div>'
    '<div style="margin:10px auto;--justify:justify"><p>附录</p></div></body></html>'
).encode()
TEXT = (
    "---- SEC document page 001 ----\n甲 & 乙\n数据\n项目 | 金额\n收入 | 7\n"
    "---- SEC document page 002 ----\n附录\n"
).encode()
FILES = {prepare.S1: b"# October\r\n", prepare.S1A3: TEXT, prepare.NOTE: "记录\n".encode()}


class PrepareTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        base = Path(work.name).resolve()
        root = base / "repo"
        self.manifest = root / "cases" / "manifest.json"
        self.manifest.parent.mkdir(parents=True)
        specs = {name: hfr.fingerprint(data) for name, data in FILES.items()}
        self.cases = {"01": {"materials": {prepare.S1: specs[prepare.S1]}},
                      "02": {"materials": specs}}
        self.write_manifest()
        self.october, self.november, self.note = base / "a.md", base / "b.gz", base / "c.txt"
        self.october.write_bytes(FILES[prepare.S1])
        self.november.write_bytes(gzip.compress(HTML))
        self.note.write_bytes(FILES[prepare.NOTE])
        self.out = base / "out"
        self.extra = ["--s1a3", self.november, "--roadshow-note", self.note]
        # Single-byte reads also exercise UTF-8 characters split across chunks.
        patcher = patch.multiple(prepare, ROOT=root, CHUNK=1, HTML_BYTES=len(HTML),
                                 HTML_SHA256=hashlib.sha256(HTML).hexdigest())
        patcher.start()
        self.addCleanup(patcher.stop)

    def write_manifest(self):
        self.manifest.write_text(json.dumps({"version": 1, "cases": self.cases}), encoding="utf-8")

    def invoke(self, key, *args):
        argv = ["prepare.py", key, "--s1", str(self.october), *map(str, args)]
        output = io.StringIO()
        with patch.object(sys, "argv", argv), redirect_stdout(output):
            prepare.main()
        return output.getvalue()

    def test_check_only_and_october_scope(self):
        self.assertIn("Verified case 01", self.invoke("01"))
        self.assertFalse(self.out.exists())
        with self.assertRaises(hfr.CheckError):
            self.invoke("01", *self.extra, "--out", self.out)
        with self.assertRaises(hfr.CheckError):
            self.invoke("02", "--out", self.out)
        self.invoke("01", "--out", self.out)
        self.assertEqual({p.name: p.read_bytes() for p in self.out.iterdir()},
                         {prepare.S1: FILES[prepare.S1]})

    def test_independent_copies_default_to_bundled_note(self):
        folder = self.manifest.parent / "materials"
        folder.mkdir()
        hfr.write_new(folder / prepare.NOTE, FILES[prepare.NOTE])
        self.invoke("02", "--s1a3", self.november, "--out", self.out)
        self.assertEqual({p.name: hfr.read_file(p) for p in self.out.iterdir()}, FILES)

    def test_gzip_and_preextracted_text_give_identical_materials(self):
        for name, data in [("gzip", gzip.compress(HTML)), ("plain", TEXT)]:
            with self.subTest(source=name):
                self.november.write_bytes(data)
                out = self.out.with_name(name)
                self.invoke("02", *self.extra, "--out", out)
                self.assertEqual({p.name: p.read_bytes() for p in out.iterdir()}, FILES)
                with self.assertRaises(hfr.CheckError):
                    self.invoke("02", *self.extra, "--out", out)

    def test_html_digest_and_expansion_limit_apply_before_text_matching(self):
        # Both altered documents would produce exactly the same visible text.
        for html in [HTML.replace(b"ignore", b"IGNORE"), HTML + b" "]:
            with self.subTest(size=len(html)), self.assertRaises(hfr.CheckError):
                self.november.write_bytes(gzip.compress(html))
                self.invoke("02", *self.extra, "--out", self.out)
            self.assertFalse(self.out.exists())

    def test_each_material_must_match_before_publication(self):
        specs = self.cases["02"]["materials"]
        for name, data in FILES.items():
            with self.subTest(file=name):
                specs[name] = hfr.fingerprint(b"!" + data[1:])
                self.write_manifest()
                with self.assertRaisesRegex(hfr.CheckError, "differs from the reference"):
                    self.invoke("02", *self.extra, "--out", self.out)
                self.assertFalse(self.out.exists())
                specs[name] = hfr.fingerprint(data)

    def test_unexpected_manifest_member(self):
        self.cases["02"]["materials"]["extra.txt"] = hfr.fingerprint(b"extra")
        self.write_manifest()
        with self.assertRaises(hfr.CheckError):
            self.invoke("02", *self.extra, "--out", self.out)
        self.assertFalse(self.out.exists())
