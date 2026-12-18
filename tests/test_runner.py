"""Exercise the isolated view with a toy run. No Docker or private material needed."""

from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import hfr
import runner
from tests.fixtures import fixture


class RunnerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.catalog, materials = fixture(self.base)
        (materials / "unrelated.txt").write_bytes(b"private")
        self.run_dir = self.base / "run"
        self.answer = self.base / "answer.md"
        self.answer.write_bytes("24 支\r\n".encode())
        hfr.start(self.run_dir, "demo", materials, "private label", self.catalog)
        select = patch.object(hfr, "catalog_for", return_value=self.catalog)
        select.start()
        self.addCleanup(select.stop)

    def preview(self, *args):
        out = io.StringIO()
        with redirect_stdout(out), patch.object(subprocess, "run") as docker:
            self.assertEqual(runner.main([str(self.run_dir), "--dry-run", *args]), 0)
            docker.assert_not_called()
        return json.loads(out.getvalue())

    def test_preview_preserves_order_and_never_submits(self):
        before = hfr.verify(self.run_dir, self.catalog)
        first = self.preview()
        self.assertEqual(first["round"], 1)
        self.assertEqual(first["files"], ["/input/01/brief.txt", "/input/01/stock.csv"])
        self.assertEqual(first["docker_args"][-1], "/bin/sh")
        self.assertIn("--tty", first["docker_args"])
        self.assertEqual(hfr.verify(self.run_dir, self.catalog), before)
        hfr.submit(self.run_dir, self.answer, 1, self.catalog)
        second = self.preview("--", "python", "-c", "print(3)")
        self.assertEqual(second["round"], 2)
        self.assertEqual(second["files"], first["files"] + [
            "/input/01/answer.md", "/input/02/prompt.txt"])
        self.assertNotIn("private label", json.dumps(second))
        self.assertNotIn(str(self.base), json.dumps(second))
        hfr.submit(self.run_dir, self.answer, 2, self.catalog)
        with self.assertRaisesRegex(hfr.CheckError, "complete"):
            self.preview()

    def test_copy_uses_exact_bytes_and_excludes_host_metadata(self):
        hfr.submit(self.run_dir, self.answer, 1, self.catalog)
        dest = self.base / "view"
        runner.snapshot(self.run_dir, dest)
        actual = {p.relative_to(dest).as_posix(): p.read_bytes()
                  for p in dest.rglob("*") if p.is_file()}
        self.assertEqual(actual, {
            "01/brief.txt": (self.catalog / "demo/brief.txt").read_bytes(),
            "01/stock.csv": (self.base / "materials/stock.csv").read_bytes(),
            "01/answer.md": self.answer.read_bytes(),
            "02/prompt.txt": (self.catalog / "demo/02.txt").read_bytes(),
        })
        self.assertEqual((dest / "01/answer.md").stat().st_mode & 0o777, 0o444)

    def test_block_pending_release_and_tampering(self):
        with patch.object(hfr, "release", side_effect=OSError("interrupted")):
            with self.assertRaises(OSError):
                hfr.submit(self.run_dir, self.answer, 1, self.catalog)
        with self.assertRaisesRegex(hfr.CheckError, "release_pending"):
            self.preview()
        (self.run_dir / "rounds/01/sealed/answer.md").write_bytes(b"changed")
        with self.assertRaises(hfr.CheckError):
            self.preview()

    def test_command_stays_after_image_and_only_private_snapshot_is_mounted(self):
        cmd = ["python", "-c", "print(3)", "--network=host", "--", "$HOME"]
        args = self.preview("--", *cmd)["docker_args"]
        flags = args[:args.index("--")]
        self.assertEqual(args[len(flags) + 1:], [runner.IMAGE, *cmd])
        self.assertNotIn("--tty", flags)
        self.assertNotIn("--network=host", flags)
        self.assertTrue({"--rm", "--pull=never", "--read-only", "--network=none",
                         "--user=65534:65534", "--cap-drop=ALL",
                         "--security-opt=no-new-privileges"}.issubset(flags))
        self.assertEqual([s for s in flags if s.startswith("--mount")],
                         ["--mount=type=bind,source=<snapshot>,target=/input,readonly"])
        self.assertTrue(any(s.startswith("--tmpfs=/tmp:") for s in flags))
        with self.assertRaises(hfr.CheckError):
            runner.docker_args("/tmp/a,b", cmd)

    def test_mock_client_rejects_remote_and_discards_credentials(self):
        with patch.dict(os.environ, {"DOCKER_HOST": "tcp://example.invalid:1234",
                                     "HTTP_PROXY": "private"}), patch.object(subprocess, "run") as docker:
            with self.assertRaises(hfr.CheckError):
                runner.main([str(self.run_dir)])
            docker.assert_not_called()
            os.environ["DOCKER_HOST"] = "unix:///var/run/docker.sock"
            docker.return_value.returncode = 7
            self.assertEqual(runner.main([str(self.run_dir), "--", "false"]), 7)
            args, kwargs = docker.call_args
            self.assertIn("--host=unix:///var/run/docker.sock", args[0])
            self.assertEqual(set(kwargs["env"]), {"PATH", "HOME"})
            self.assertEqual(kwargs["stdin"], subprocess.DEVNULL)
            self.assertFalse(Path(kwargs["env"]["HOME"]).parent.exists())
