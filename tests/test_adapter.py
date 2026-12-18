"""Host adapter checks. All output is temporary and no model is needed."""

from contextlib import redirect_stdout
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import hfr
from examples import adapter
from tests.fixtures import fixture


class AdapterTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.output = self.base / "trial"
        self.run = self.output / "run"

    def test_only_released_text_attachments_and_earlier_messages(self):
        expected = []
        first = hfr.ROOT / "cases/materials/ANT_20261026_S1.txt"

        def respond(*, prompt, attachments, history):
            turn = len(expected) // 2 + 1
            self.assertEqual(history, expected)
            self.assertEqual(attachments, {"ANT_20261026_S1.txt": hfr.read_file(first)})
            self.assertFalse((self.run / "rounds" / f"{turn + 1:02d}").exists())
            name = "brief.txt" if turn == 1 else f"{turn:02d}.txt"
            self.assertEqual(prompt.encode(), (hfr.ROOT / "cases/01" / name).read_bytes())
            answer = f"回答 {turn}\r\n"
            expected.extend([{"role": "user", "content": prompt},
                             {"role": "assistant", "content": answer}])
            attachments.clear()
            if history:
                history[0]["content"] = "discard this local edit"
            return answer

        state = adapter.run_case("01", self.output, respond, label="test")
        self.assertEqual((state["edition"], state["status"]), ("full", "complete"))
        self.assertEqual(len(expected), 6)
        for turn in ("01", "02", "03"):
            draft = (self.output / "answers" / (turn + ".md")).read_bytes()
            self.assertEqual(draft, f"回答 {int(turn)}\r\n".encode())
            self.assertEqual(draft, (self.run / "rounds" / turn / "sealed/answer.md").read_bytes())

    def test_full_mode_with_synthetic_catalog(self):
        catalog, materials = fixture(self.base)
        repo = self.base / "repo"
        repo.mkdir()
        catalog.rename(repo / "cases")
        (materials / "unrelated.txt").write_bytes(b"private")
        callback = Mock(return_value="ok")
        with patch.object(hfr, "ROOT", repo):
            state = adapter.run_case("demo", self.output, callback, materials=materials)
        self.assertEqual(state["edition"], "full")
        self.assertEqual(callback.call_count, 2)
        for call in callback.call_args_list:
            self.assertEqual(set(call.kwargs["attachments"]), {"stock.csv"})

    def test_callback_failure_stops_and_preserves_previous_answer(self):
        callback = Mock(side_effect=["first", TimeoutError("interrupted")])
        with self.assertRaises(TimeoutError):
            adapter.run_case("01", self.output, callback)
        self.assertEqual(callback.call_count, 2)
        state = hfr.verify(self.run, hfr.catalog_for(self.run), include_answers=True)
        self.assertEqual(state["next_round"], 2)
        self.assertEqual(state["rounds"][0]["answer_text"], "first")
        self.assertFalse((self.run / "rounds/03").exists())
        with self.assertRaises(FileExistsError):
            adapter.run_case("01", self.output, callback)
        self.assertEqual(callback.call_count, 2)

    def test_reject_invalid_responses_without_advancing(self):
        for i, value in enumerate([None, b"bytes", "", "\ufeff \n", "bad\x00", "\ud800"]):
            folder = self.base / str(i)
            callback = Mock(return_value=value)
            with self.subTest(i=i), self.assertRaises(ValueError):
                adapter.run_case("01", folder, callback)
            self.assertEqual(callback.call_count, 1)
            self.assertFalse((folder / "run/rounds/02").exists())
            self.assertEqual(list((folder / "answers").iterdir()), [])

    def test_submission_failure_keeps_draft_and_no_retries(self):
        callback = Mock(return_value="first")
        with patch.object(hfr, "submit", side_effect=OSError("stopped")) as submit:
            with self.assertRaises(OSError):
                adapter.run_case("01", self.output, callback)
            self.assertEqual(submit.call_count, 1)
        self.assertEqual(callback.call_count, 1)
        self.assertEqual((self.output / "answers/01.md").read_bytes(), b"first")
        self.assertFalse((self.run / "rounds/02").exists())

    def test_scripted_cli_and_repository_guard(self):
        with self.assertRaises(hfr.CheckError):
            adapter.run_case("02", hfr.ROOT, Mock())
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(adapter.main(["01", "--output", str(self.output)]), 0)
        self.assertIn("No model calls", out.getvalue())
        self.assertIn("3/3 sealed", out.getvalue())
        state = hfr.verify(self.run, hfr.catalog_for(self.run))
        self.assertEqual(state["status"], "complete")
