"""Freeze the pilot inputs and exercise the fail-closed release path without private data."""

from contextlib import redirect_stdout
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import hfr
import runner
import verify_docker
from examples import adapter
from examples.worked import REFERENCES
from prepare import S1, S1A3, NOTE


CATALOG = hfr.ROOT / "cases"
BUNDLED = CATALOG / "materials"
CASES = {
    "01": "a336c507bdf2e809ee95d19c986b2ab8fb649d26367819f8d783f1ebbe1023a4",
    "02": "bd3ed3870554e2880f1a80ec7ff1da3c26e46e331d1aaee8cb7cec0a22cf19f0",
}


class OriginalTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()

    def test_entire_archived_filings_and_unedited_prompts(self):
        self.assertEqual(hfr.members(BUNDLED), {S1, S1A3, NOTE} | set(hfr.load_case(CATALOG, "CSCO")["materials"]) | set(hfr.load_case(CATALOG, "M4")["materials"])\
                         | set(hfr.load_case(CATALOG, "FROG")["materials"]) | set(hfr.load_case(CATALOG, "AGLT")["materials"]))
        for key, digest in CASES.items():
            spec = hfr.load_case(CATALOG, key)
            self.assertEqual(hfr.sha(hfr.encode(spec)), digest)
            self.assertEqual(hfr.material_names(spec), (S1,) if key == "01" else (NOTE, S1A3, S1))
            for name, info in spec["materials"].items():
                data = hfr.read_file(BUNDLED / name)
                self.assertEqual(hfr.fingerprint(data), info)
                self.assertEqual(len(data.splitlines()), {S1: 33797, S1A3: 25060, NOTE: 8}[name])

    def test_reviewer_line_locations_in_archived_sources(self):
        filings = {k: hfr.read_file(BUNDLED / name).decode().splitlines()
                   for k, name in (("A", S1), ("B", S1A3))}
        anchors = {
            "A1": ["direct contractual relationships"], "A2": ["16,286", "3,168", "120"],
            "A3": ["$2.7", "$341", "advertising"], "A4": ["net of applicable platform"],
            "A5": ["44%", "48%", "47%"], "A6": ["gross basis"],
            "B1": ["2,545", "33,242", "5,529"], "B2": ["$4.8 billion"],
            "B3": ["16,956", "2,135", "2,361", "22 18 14"],
            "B4": ["22%", "14%", "terms of our channel partner distribution"],
            "B5": ["19%", "15%", "short-term compute"],
            "B6": ["direct contractual relationships", "net of applicable platform"],
            "B7": ["48% and 44%", "gross basis"],
        }
        self.assertEqual(anchors.keys(), REFERENCES.keys())
        for code, terms in anchors.items():
            lines = filings[code[0]]
            text = ""
            for low, high in REFERENCES[code]:
                self.assertTrue(0 < low <= high <= len(lines))
                text += " ".join(lines[low-1:high]) + " "
            for term in terms:
                self.assertIn(term, text, code)

    def test_every_released_view_of_first_case(self):
        run, answer = self.base / "run", self.base / "answer.md"
        with redirect_stdout(io.StringIO()):
            hfr.main(["start", "01", "--run", str(run)])
        released = {"01/ANT_20261026_S1.txt": hfr.read_file(BUNDLED / S1)}
        for turn, name in enumerate(("brief.txt", "02.txt", "03.txt"), 1):
            view = self.base / f"turn{turn}"
            released[f"{turn:02d}/" + ("brief.txt" if turn == 1 else "prompt.txt")] = hfr.read_file(
                CATALOG / "01" / name)
            runner.snapshot(run, view)
            self.assertEqual({p.relative_to(view).as_posix(): hfr.read_file(p)
                              for p in view.rglob("*") if p.is_file()}, released)
            data = f"answer {turn}".encode()
            answer.write_bytes(data)
            hfr.submit(run, answer, turn, CATALOG)
            released[f"{turn:02d}/answer.md"] = data
        self.assertEqual(hfr.verify(run, CATALOG)["status"], "complete")

    def test_bundled_case_02_runs_both_turns_without_an_external_file(self):
        cb = Mock(return_value="second case answer")
        state = adapter.run_case("02", self.base / "trial", cb)
        self.assertEqual(state["status"], "complete")
        self.assertEqual(cb.call_count, 2)
        for i, call in enumerate(cb.call_args_list):
            data = call.kwargs
            self.assertEqual(list(data["attachments"]), [NOTE, S1A3, S1])
            for name, raw in data["attachments"].items():
                self.assertEqual(raw, hfr.read_file(BUNDLED / name))
            self.assertEqual(len(data["history"]), i * 2)
            fname = "brief.txt" if i == 0 else "02.txt"
            self.assertEqual(data["prompt"].encode(), hfr.read_file(CATALOG / "02" / fname))

    def test_missing_or_tampered_bundled_note_stops_before_launch(self):
        root = self.base / "repo"
        source = root / "cases/materials"
        source.mkdir(parents=True)
        for rel in ("manifest.json", "materials/" + S1, "materials/" + S1A3, "02/brief.txt", "02/02.txt"):
            dst = root / "cases" / rel
            dst.parent.mkdir(exist_ok=True)
            hfr.write_new(dst, hfr.read_file(CATALOG / rel))
        with patch.object(hfr, "ROOT", root):
            for issue in ("missing", "damaged"):
                if issue == "damaged":
                    hfr.write_new(source / NOTE, b"x" * 870)
                run = self.base / issue
                cb = Mock()
                with self.subTest(issue=issue), self.assertRaisesRegex(hfr.CheckError, NOTE):
                    adapter.run_case("02", run, cb)
                cb.assert_not_called()
                self.assertFalse(run.exists())

    def test_override_cannot_change_the_exercise(self):
        run, note = self.base / "run", self.base / "note.txt"
        for n in (0, 869, 870, 871):
            note.write_bytes(b"X" * n)
            with self.subTest(n=n), self.assertRaisesRegex(hfr.CheckError, "differs"):
                hfr.main(["start", "02", "--run", str(run), "--roadshow-note", str(note)])
            self.assertFalse(run.exists())
            callback = Mock()
            with self.assertRaises(hfr.CheckError):
                adapter.run_case("02", run, callback, roadshow_note=note)
            callback.assert_not_called()
            self.assertFalse(run.exists())
        with self.assertRaises(hfr.CheckError):
            hfr.main(["start", "01", "--run", str(run), "--roadshow-note", str(note)])

    def test_valid_note_import_using_a_disposable_manifest_and_test_data(self):
        # Unit fixture in a private temporary directory. No production manifest mutation.
        root = self.base / "mock-repository"
        catalog = root / "cases"
        source = catalog / "materials"
        source.mkdir(parents=True)
        (catalog / "02").mkdir()
        spec = hfr.load_case(CATALOG, "02")
        for prompt in spec["prompts"]:
            (catalog / "02" / prompt["file"]).write_bytes(hfr.read_file(CATALOG / "02" / prompt["file"]))
        for name in spec["materials"]:
            data = b"unit fixture: " + name.encode()
            spec["materials"][name] = hfr.fingerprint(data)
            ((self.base if name == NOTE else source) / name).write_bytes(data)
        (catalog / "manifest.json").write_bytes(hfr.encode({"version": 1, "cases": {"02": spec}}))
        cb = Mock(return_value="fixture answer")
        with patch.object(hfr, "ROOT", root):
            state = adapter.run_case("02", self.base / "trial", cb, roadshow_note=self.base / NOTE)
        self.assertEqual(state["status"], "complete")
        self.assertEqual(cb.call_count, 2)
        for call in cb.call_args_list:
            self.assertEqual(list(call.kwargs["attachments"]), [NOTE, S1A3, S1])

    def test_probe_rejects_false_positives(self):
        base = dict(verify_docker.REQUIRED, files={"01/brief.txt": {}}, dirs=["01"])
        verify_docker.validate(base, base["files"], 1)
        for k, v in [("files", {}), ("dirs", ["01", "02"]), ("input_readonly", False),
                     ("outbound", "ECONNREFUSED"), ("temp_fresh", False), ("interfaces", ["lo", "eth0"]),
                     ("docker_socket_visible", True), ("effective_caps", 1), ("uid", 0)]:
            with self.subTest(field=k), self.assertRaises(hfr.CheckError):
                verify_docker.validate({**base, k: v}, base["files"], 1)

    def test_demo_replays_both_assignments_without_setup(self):
        output = io.StringIO()
        with redirect_stdout(output):
            hfr.main(["demo"])
        self.assertIn("Case 01  3 sealed turns", output.getvalue())
        self.assertIn("Case 02  2 sealed turns  review complete", output.getvalue())
