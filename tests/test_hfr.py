"""Offline checks. All answer text and external material here are synthetic."""

from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import hfr
from tests.fixtures import fixture


class CatalogTests(unittest.TestCase):
    def test_public_prompt_bytes_and_case_lengths(self):
        catalog = hfr.ROOT / "cases"
        for key, turns, files in [("01", 3, 1), ("02", 2, 3)]:
            case = hfr.load_case(catalog, key)
            self.assertEqual(len(case["prompts"]), turns)
            self.assertEqual(len(case["materials"]), files)
            self.assertEqual({p.name for p in (catalog / key).iterdir()},
                             {item["file"] for item in case["prompts"]})


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.base = Path(work.name)
        self.catalog, self.files = fixture(self.base)
        self.run_dir = self.base / "private"
        self.rounds = self.run_dir / "rounds"
        self.answer = self.base / "answer.md"
        self.answer.write_bytes("仅供测试。\r\n".encode())
        self.result = self.base / "result.json"

    def invoke(self, *args):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(hfr.main(list(map(str, args)), catalog=self.catalog), 0)
        return out.getvalue()

    def start(self, source=None):
        self.invoke("start", "demo", "--materials", source or self.files, "--run", self.run_dir)

    def submit(self, turn):
        self.invoke("submit", self.run_dir, self.answer, "--round", turn)

    def state(self):
        return json.loads(self.invoke("status", self.run_dir, "--json"))

    def archive(self, extra=None):
        path = self.base / "source.zip"
        with zipfile.ZipFile(path, "w") as archive:
            archive.write(self.files / "stock.csv", "stock.csv")
            archive.write(self.catalog / "demo" / "brief.txt", "brief.txt")
            if extra:
                archive.writestr(extra, b"unexpected")
        return path

    def test_staged_inputs_and_chain(self):
        self.start(self.archive())
        self.assertFalse((self.rounds / "02").exists())
        before = self.state()
        self.assertEqual(before["status"], "awaiting_answer")
        self.submit(1)
        first = self.state()
        self.assertEqual(first["rounds"][0]["receipt"]["previous_sha256"], before["run_sha256"])
        self.assertEqual(first["rounds"][0]["receipt"]["answer"],
                         hfr.fingerprint(self.answer.read_bytes()))
        folder = self.rounds / "02" / "input"
        self.assertEqual(list(folder.iterdir()), [folder / "prompt.txt"])
        self.assertEqual((folder / "prompt.txt").read_bytes(),
                         (self.catalog / "demo" / "02.txt").read_bytes())
        self.answer.write_bytes(b"final")
        self.submit(2)
        final = self.state()
        self.assertEqual(final["status"], "complete")
        self.assertEqual(final["rounds"][1]["receipt"]["previous_sha256"], first["head_sha256"])
        self.assertEqual(final["head_sha256"], final["rounds"][1]["receipt_sha256"])
        with self.assertRaises(hfr.CheckError):
            self.submit(2)

    def test_local_directory_uses_only_registered_files(self):
        (self.files / "other-case.txt").write_bytes(b"unrelated")
        self.start()
        self.assertEqual(hfr.members(self.rounds / "01" / "input"), {"stock.csv", "brief.txt"})

    def test_wrong_source_or_prompt_stops_before_run_creation(self):
        for path in [self.files / "stock.csv", self.catalog / "demo" / "02.txt"]:
            original = path.read_bytes()
            path.write_bytes(b"!" + original[1:])
            with self.assertRaises(hfr.CheckError):
                self.start()
            self.assertFalse(self.run_dir.exists())
            path.write_bytes(original)
        (self.files / "brief.txt").write_bytes(b"wrong case")
        with self.assertRaises(hfr.CheckError):
            self.start()

    def test_zip_rejects_extra_members(self):
        with self.assertRaises(hfr.CheckError):
            self.start(self.archive("../extra.txt"))
        self.assertFalse((self.base / "extra.txt").exists())
        self.assertFalse(self.run_dir.exists())

    def test_no_overwriting_or_stale_submission(self):
        self.start()
        with self.assertRaises(hfr.CheckError):
            self.start()
        self.submit(1)
        before = self.state()
        with self.assertRaises(hfr.CheckError):
            self.submit(1)
        self.assertEqual(before, self.state())
        self.invoke("export", self.run_dir, self.result)
        with self.assertRaises(FileExistsError):
            self.invoke("export", self.run_dir, self.result, "--include-answers")
        self.assertEqual(json.loads(self.result.read_bytes()), before)
        with self.assertRaises(hfr.CheckError):
            self.invoke("export", self.run_dir, self.run_dir / "result.json")

    def test_default_export_has_no_plaintext_or_local_paths(self):
        self.start()
        self.submit(1)
        self.invoke("export", self.run_dir, self.result)
        data = self.result.read_text(encoding="utf-8")
        for forbidden in ["仅供测试", "铅笔", "pencil,6,4", str(self.base), "answer_text"]:
            self.assertNotIn(forbidden, data)
        other = self.base / "private.json"
        self.invoke("export", self.run_dir, other, "--include-answers")
        entry = json.loads(other.read_bytes())["rounds"][0]
        self.assertEqual(entry["answer_text"].encode(), self.answer.read_bytes())

    def test_invalid_answers_do_not_open_next_turn(self):
        self.start()
        for data in [b"", b"  \n", b"\x00abc", b"\xff"]:
            self.answer.write_bytes(data)
            with self.assertRaises(ValueError):
                self.submit(1)
            self.assertFalse((self.rounds / "02").exists())
            self.assertEqual(self.state()["next_round"], 1)

    def test_verification_detects_local_edits(self):
        self.start()
        self.submit(1)
        for name in ["01/input/brief.txt", "01/input/stock.csv", "02/input/prompt.txt",
                     "01/sealed/answer.md", "01/sealed/receipt.json", "01/sealed/receipt.sha256"]:
            path = self.rounds / name
            original = path.read_bytes()
            path.write_bytes(original + b"!")
            with self.assertRaises(hfr.CheckError):
                self.submit(2)
            with self.assertRaises(hfr.CheckError):
                self.invoke("export", self.run_dir, self.result)
            path.write_bytes(original)
        self.assertEqual(self.state()["next_round"], 2)

    def test_receipt_is_durable_before_release(self):
        self.start()
        with patch.object(hfr, "release", side_effect=OSError("interrupted")):
            with self.assertRaises(OSError):
                self.submit(1)
        state = self.state()
        self.assertEqual(state["status"], "release_pending")
        self.assertFalse((self.rounds / "02").exists())
        self.invoke("resume", self.run_dir)
        self.assertEqual(self.state()["head_sha256"], state["head_sha256"])
        self.assertEqual(self.state()["next_round"], 2)
        with self.assertRaises(hfr.CheckError):
            self.invoke("resume", self.run_dir)
