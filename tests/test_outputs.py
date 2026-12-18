"""Check private CLI outputs using bundled and external copies of identical inputs."""

from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch

import hfr
import review


class OutputTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.repo = self.base / "repository"
        override = patch.object(hfr, "ROOT", self.repo)
        override.start()
        self.addCleanup(override.stop)
        catalog = self.repo / "cases"
        data = b"full text"
        for materials in (catalog / "materials", self.base / "source"):
            materials.mkdir(parents=True)
            (materials / "notes.txt").write_bytes(data)
        (catalog / "02").mkdir(parents=True)
        case = {"materials": {"notes.txt": hfr.fingerprint(data)}, "prompts": []}
        for name, prompt in (("brief.txt", b"Question"), ("02.txt", b"Follow-up")):
            (catalog / "02" / name).write_bytes(prompt)
            case["prompts"].append({"file": name, **hfr.fingerprint(prompt)})
        manifest = {"version": 1, "cases": {"02": case}}
        (catalog / "manifest.json").write_bytes(hfr.encode(manifest))

    def invoke(self, *args, cli=hfr.main, code=0):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(cli(list(map(str, args))), code)
        return out.getvalue()

    def completed(self, edition="bundled"):
        run = self.base / (edition + "-run")
        options = ["--materials", self.base / "source"] if edition == "external" else []
        self.invoke("start", "02", "--run", run, *options)
        answer = self.base / "reply.md"
        for turn in (1, 2):
            answer.write_bytes(f"Reply {turn}".encode())
            self.invoke("submit", run, answer, "--round", turn)
        return run

    def test_edition_and_fingerprint_are_derived_without_changing_records(self):
        hashes = set()
        for edition in ("bundled", "external"):
            with self.subTest(edition=edition):
                run = self.completed(edition)
                header, digest = hfr.read_record(run, "run")
                self.assertNotIn("edition", header)
                hashes.add(header["case_sha256"])
                status = self.invoke("status", run)
                self.assertIn("edition=full", status)
                self.assertIn(header["case_sha256"], status)
                state = json.loads(self.invoke("status", run, "--json"))
                output = self.base / (edition + "-export.json")
                self.invoke("export", run, output)
                form = self.base / (edition + "-review.json")
                self.invoke("init", run, form, cli=review.main)
                template = json.loads(form.read_bytes())
                self.assertEqual(set(template), {"version", "case", "rounds", "run_sha256"})
                self.assertEqual(template["run_sha256"], digest)
                report = json.loads(self.invoke("check", run, form, cli=review.main))
                for obj in (state, json.loads(output.read_bytes()), report):
                    self.assertEqual(obj["edition"], "full")
                    self.assertEqual(obj["case_sha256"], header["case_sha256"])
                    self.assertEqual(obj["head_sha256"], state["head_sha256"])
                self.assertEqual(hfr.read_record(run, "run"), (header, digest))
        self.assertEqual(len(hashes), 1)

    def test_block_repository_outputs_including_paths_through_symlinks(self):
        run = self.completed()
        folders = [self.repo]
        if os.name == "posix":
            alias = self.base / "alias"
            alias.symlink_to(self.repo, target_is_directory=True)
            folders.append(alias)
        for folder in folders:
            target = folder / "outputs.json"
            for options in ([], ["--include-answers"]):
                with self.assertRaisesRegex(hfr.CheckError, "outside the repository"):
                    self.invoke("export", run, target, *options)
            result = json.loads(self.invoke("init", run, target, cli=review.main, code=2))
            self.assertIn("outside the repository", result["error"])
            self.assertFalse(target.exists())

    @unittest.skipUnless(os.name == "posix", "POSIX file permissions")
    def test_files_are_private_even_under_a_permissive_umask(self):
        previous = os.umask(0)
        try:
            run = self.completed()
            output = self.base / "export.json"
            form = self.base / "review.json"
            self.invoke("export", run, output, "--include-answers")
            self.invoke("init", run, form, cli=review.main)
        finally:
            os.umask(previous)
        for path in [output, form, *run.rglob("*")]:
            if path.is_file():
                self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600, path.name)
