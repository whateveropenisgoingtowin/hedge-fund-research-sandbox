#!/usr/bin/env python3
"""Run a staged, offline research exercise. Use runner.snapshot for the current inputs and earlier turns."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import stat
import tempfile
import unittest
import uuid
import zipfile
from datetime import datetime, timezone


ROOT = Path(__file__).resolve().parent
MAX_BYTES = 10 * 1024 * 1024
NOTE = "ANT_roadshow_note.txt"
DISPLAY_ORDER = (NOTE, "ANT_20261117_S1A3.txt", "ANT_20261026_S1.txt")


def material_names(case):
    """Present the attachment list in the order seen in the original client."""
    names = case["materials"]
    return DISPLAY_ORDER if set(names) == set(DISPLAY_ORDER) else tuple(names)


class CheckError(ValueError):
    """A local file or requested state transition failed verification."""


def check(ok, message):
    if not ok:
        raise CheckError(message)


def sha(data):
    digest = hashlib.sha256()
    for i in range(0, len(data), 262144):
        digest.update(data[i:i + 262144])
    return digest.hexdigest()


def fingerprint(data):
    return {"bytes": len(data), "sha256": sha(data)}


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def write_new(path, data):
    # Set permissions at creation so private bytes are never briefly public.
    with open(path, "xb", opener=lambda name, flags: os.open(name, flags, 0o600)) as dest:
        dest.write(data)


def check_outside_repository(path):
    target = path.resolve()
    check(ROOT != target and ROOT not in target.parents,
          "Keep private runs, exports and review forms outside the repository")


def read_file(path):
    check(path.is_file() and not path.is_symlink(), f"Expected regular file {path}")
    info = path.lstat()
    check(stat.S_ISREG(info.st_mode) and info.st_size <= MAX_BYTES, f"Expected a file up to 10 MiB: {path}")
    with path.open("rb") as source:
        check(os.path.samestat(info, os.fstat(source.fileno())), f"File changed: {path}")
        data = bytearray()
        for chunk in iter(lambda: source.read(262144), b""):
            check(len(data) + len(chunk) <= info.st_size, f"File grew: {path}")
            data.extend(chunk)
    check(len(data) == info.st_size, f"File changed: {path}")
    return bytes(data)


def members(folder):
    check(folder.is_dir() and not folder.is_symlink(), f"Expected directory {folder}")
    return {p.name for p in folder.iterdir()}


def expect_files(folder, expected):
    found = members(folder)
    check(found == set(expected), f"Missing or unexpected files in {folder}: "
          f"{sorted(found ^ set(expected))}")


def match(name, data, expected):
    check(fingerprint(data) == expected,
          f"{name} differs from the reference. Expected {expected['bytes']} bytes, "
          f"SHA-256 {expected['sha256']}. Got {len(data)} bytes, SHA-256 {sha(data)}.")


def write_record(folder, name, obj):
    data = encode(obj)
    write_new(folder / (name + ".json"), data)
    write_new(folder / (name + ".sha256"), (sha(data) + "\n").encode())


def read_record(folder, name):
    data = read_file(folder / (name + ".json"))
    digest = sha(data)
    check(read_file(folder / (name + ".sha256")) == (digest + "\n").encode(),
          f"Invalid {name} checksum in {folder}")
    return json.loads(data), digest


def publish(folder, files, record=None):
    """Stage a complete directory off the input path, then commit by rename."""
    with tempfile.TemporaryDirectory(dir=folder.parent) as temp:
        stage = Path(temp) / "stage"
        stage.mkdir(mode=0o700)
        for name, data in files.items():
            write_new(stage / name, data)
        if record is not None:
            write_record(stage, "receipt", record)
        check(not os.path.lexists(folder), f"Refusing to replace {folder}")
        stage.rename(folder)


def load_case(catalog, key):
    manifest = json.loads(read_file(catalog / "manifest.json"))
    check(manifest["version"] == 1, "Unsupported case manifest")
    check(key in manifest["cases"], "Unknown case")
    case = manifest["cases"][key]
    for name in [key, *case["materials"], *(p["file"] for p in case["prompts"])]:
        check(name not in ("", ".", "..") and Path(name).name == name and chr(92) not in name,
              "Invalid file or case name")
    check("brief.txt" not in case["materials"] and case["prompts"], "Bad case definition")
    if any("release" in p for p in case["prompts"]):
        check(all(isinstance(p.get("release"), list) for p in case["prompts"]), "Partial release plan")
        order = [n for p in case["prompts"] for n in p["release"]]
        check(len(order) == len(set(order)) and set(order) == set(case["materials"]) and
              not set(order).intersection({"brief.txt", "answer.md", "prompt.txt"}), "Invalid release plan")
    for prompt in case["prompts"]:
        path = catalog / key / prompt["file"]
        match(path.name, read_file(path), {"bytes": prompt["bytes"], "sha256": prompt["sha256"]})
    return case


def expected_inputs(case, turn):
    prompt = case["prompts"][turn - 1]
    specs = {"brief.txt" if turn == 1 else "prompt.txt":
             {"bytes": prompt["bytes"], "sha256": prompt["sha256"]}}
    visible = prompt.get("release", material_names(case) if turn == 1 else ())
    specs.update((name, case["materials"][name]) for name in visible)
    return specs


def import_materials(source, case, roadshow_note=None):
    """Read only listed members. A local folder can hold material for multiple cases."""
    specs = {**case["materials"], **expected_inputs(case, 1)}
    required = set(case["materials"])
    if roadshow_note is not None:
        check(NOTE in required and source == ROOT / "cases" / "materials",
              "Use --roadshow-note with the bundled filings for case 02 only")
        check_outside_repository(roadshow_note)
    if source.is_dir():
        names = members(source)
        if roadshow_note is not None:
            required.remove(NOTE)
            names.discard(NOTE)
        check(required <= names, f"Missing files {sorted(required - names)}")
        data = {name: read_file(source / name) for name in specs if name in names}
        if roadshow_note is not None:
            data[NOTE] = read_file(roadshow_note)
    else:
        check(source.is_file() and not source.is_symlink() and source.stat().st_size <= MAX_BYTES,
              "Use a regular ZIP file up to 10 MiB")
        with zipfile.ZipFile(source) as archive:
            names = archive.namelist()
            check(len(names) == len(set(names)), "Duplicate ZIP members")
            check(required <= set(names) <= set(specs),
                  f"Expected exactly {sorted(required)} and optional brief.txt at ZIP root")
            data = {}
            for name in names:
                info = archive.getinfo(name)
                check(info.file_size == specs[name]["bytes"], f"Unexpected size for {name}")
                with archive.open(info) as stream:
                    check(info.file_size <= MAX_BYTES, f"Too large: {name}")
                    raw = bytearray()
                    for chunk in iter(lambda: stream.read(262144), b""):
                        check(len(raw) + len(chunk) <= info.file_size, f"ZIP size mismatch: {name}")
                        raw.extend(chunk)
                    data[name] = bytes(raw)
    for name, raw in data.items():
        match(name, raw, specs[name])
    data.pop("brief.txt", None)
    check(set(data) == set(case["materials"]), "Incomplete attachment set")
    return {name: data[name] for name in material_names(case)}


def catalog_for(run):
    """Accept only the exact version of the full case that created this run."""
    header, _ = read_record(run, "run")
    catalog = ROOT / "cases"
    case = load_case(catalog, header["case"])
    check(header["case_sha256"] == sha(encode(case)),
          "Unknown case fingerprint. Use the same version that started the run.")
    return catalog


def start(run, key, source, label, catalog, *, roadshow_note=None):
    check(not os.path.lexists(run), f"Run path already exists: {run}")
    case = load_case(catalog, key)
    files = import_materials(source, case, roadshow_note)
    files = {k: files[k] for k in expected_inputs(case, 1) if k != "brief.txt"}
    files["brief.txt"] = read_file(catalog / key / case["prompts"][0]["file"])
    run.mkdir(mode=0o700, parents=True)
    write_record(run, "run", {"version": 1, "id": uuid.uuid4().hex, "label": label,
                               "case": key, "case_sha256": sha(encode(case)), "started_utc": now()})
    first = run / "rounds" / "01"
    first.mkdir(parents=True)
    publish(first / "input", files)


def verify(run, catalog, include_answers=False):
    """Recompute status from the sealed prefix and the one active input, if any."""
    expect_files(run, {"run.json", "run.sha256", "rounds"})
    header, head = read_record(run, "run")
    key = header["case"]
    case = load_case(catalog, key)
    check(header["version"] == 1 and header["case_sha256"] == sha(encode(case)),
          "Run and case manifest disagree")
    total = len(case["prompts"])
    rounds = run / "rounds"
    names = members(rounds)
    check(1 <= len(names) <= total and names == {f"{n:02d}" for n in range(1, len(names) + 1)},
          "Missing or unexpected round directories")
    # Derived metadata stays outside the sealed header and receipt chain.
    edition = "full" if catalog.resolve() == ROOT / "cases" else "custom"
    state = {"run": header, "run_sha256": head, "total": total, "rounds": [],
             "edition": edition, "case_sha256": header["case_sha256"],
             "status": "complete", "next_round": None}
    for turn in range(1, len(names) + 1):
        folder = rounds / f"{turn:02d}"
        parts = members(folder)
        check(parts in ({"input"}, {"input", "sealed"}), f"Invalid round contents in {folder}")
        specs = expected_inputs(case, turn)
        expect_files(folder / "input", specs)
        for name, expected in specs.items():
            match(name, read_file(folder / "input" / name), expected)
        if "sealed" not in parts:
            check(turn == len(names), "A later round was released before submission")
            state.update(status="awaiting_answer", next_round=turn)
            break
        sealed = folder / "sealed"
        expect_files(sealed, {"answer.md", "receipt.json", "receipt.sha256"})
        answer = read_file(sealed / "answer.md")
        receipt, digest = read_record(sealed, "receipt")
        check(receipt["round"] == turn and receipt["previous_sha256"] == head
              and receipt["inputs"] == specs and receipt["answer"] == fingerprint(answer),
              f"Invalid receipt or changed answer in round {turn}")
        head = digest
        entry = {"receipt": receipt, "receipt_sha256": head}
        if include_answers:
            entry["answer_text"] = answer.decode("utf-8")
        state["rounds"].append(entry)
    if state["status"] == "complete" and len(names) < total:
        state.update(status="release_pending", next_round=len(names) + 1)
    state["head_sha256"] = head
    return state


def release(run, catalog, state):
    check(state["status"] == "release_pending", "No next prompt pending release")
    key, turn = state["run"]["case"], state["next_round"]
    prompt = load_case(catalog, key)["prompts"][turn - 1]
    data = read_file(catalog / key / prompt["file"])
    rounds = run / "rounds"
    folder = rounds / f"{turn:02d}"
    with tempfile.TemporaryDirectory(dir=run.parent) as temp:
        stage = Path(temp) / "stage"
        stage.mkdir(mode=0o700)
        files = {"prompt.txt": data}
        case = load_case(catalog, key)
        for filename in prompt.get("release", []):
            raw = read_file(catalog / "materials" / filename)
            match(filename, raw, case["materials"][filename])
            files[filename] = raw
        publish(stage / "input", files)
        check(not os.path.lexists(folder), f"Refusing to replace {folder}")
        stage.rename(folder)


def submit(run, path, turn, catalog):
    state = verify(run, catalog)
    check(state["status"] == "awaiting_answer", f"Cannot submit while {state['status']}")
    current = state["next_round"]
    check(turn is None or turn == current, f"Expected round {current}, received {turn}")
    answer = read_file(path)
    check(answer.decode("utf-8-sig").strip() and b"\x00" not in answer, "Expected a UTF-8 text answer")
    case = load_case(catalog, state["run"]["case"])
    receipt = {"round": current, "submitted_utc": now(), "previous_sha256": state["head_sha256"],
               "inputs": expected_inputs(case, current), "answer": fingerprint(answer)}
    publish(run / "rounds" / f"{current:02d}" / "sealed", {"answer.md": answer}, receipt)
    state = verify(run, catalog)
    if state["status"] == "release_pending":
        release(run, catalog, state)


def display(run, state):
    print(f"Case {state['run']['case']}   edition={state['edition']}   "
          f"{len(state['rounds'])}/{state['total']} sealed   "
          f"{state['status']}   SHA-256 {state['head_sha256']}")
    print(f"Case SHA-256 {state['case_sha256']}")
    if state["status"] == "awaiting_answer":
        print("Input", run / "rounds" / f"{state['next_round']:02d}" / "input")
    if state["status"] == "release_pending":
        print("Use resume to release the next input.")


def demo(roadshow_note=None):
    from examples.worked import populate
    import review
    print("Local walkthrough | authored examples | no model calls")
    catalog = ROOT / "cases"
    with tempfile.TemporaryDirectory() as tmp:
        for key in ("01", "02", "CSCO", "M4", "FROG", "AGLT"):
            run = Path(tmp) / key
            start(run, key, catalog / "materials", "worked-example", catalog,
                  roadshow_note=roadshow_note if key == "02" else None)
            form = populate(run)
            report = review.evaluate(run, form)
            state = verify(run, catalog)
            check(state["status"] == "complete" and report["status"] == "complete",
                  "Unfinished demo")
            print(f"Case {key}  {len(state['rounds'])} sealed turns  review complete")
            print("Receipt", state["head_sha256"])
            if key in ("CSCO", "M4", "FROG", "AGLT"):
                check(report["arithmetic"] == "match", f"{key} amounts did not reconcile")
                print(f"  {key} reference calculations verified:", report["arithmetic"])
                continue
            for turn in report["rounds"].values():
                flags = ", ".join(k for k, v in turn["findings"].items()
                                  if v in ("fail", "partial") and not k.startswith("calculation_"))
                print(f"  {turn['stage']:<10}  review concerns: {flags or 'none'}")
                for item in turn["calculations"]:
                    values = " to ".join(f"{x:g}%" for x in item.get("values", []))
                    name = item["method"] or "fee estimate"
                    print(f"    {item['period']} {name} {values} [{item['finding']}]")
    print("Open index.html to inspect each round. See docs/RUN.md to test an agent.")


def main(argv=None, catalog=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    begin = commands.add_parser("start", help="verify local files and create a fresh run")
    begin.add_argument("case", help="01, 02, CSCO, M4, FROG or AGLT")
    inputs = begin.add_mutually_exclusive_group()
    inputs.add_argument("--materials", type=Path, help="complete original input directory or ZIP")
    inputs.add_argument("--roadshow-note", type=Path, help="optional byte-identical copy of the bundled case 02 note")
    begin.add_argument("--run", type=Path, required=True, help="new private run directory")
    begin.add_argument("--label", default="", help="optional model/version or experiment ID")
    handin = commands.add_parser("submit", help="seal the current answer, then release the next input")
    handin.add_argument("run", type=Path)
    handin.add_argument("answer", type=Path)
    handin.add_argument("--round", type=int, help="reject stale submissions for a different round")
    status = commands.add_parser("status", help="verify all released files and receipts")
    status.add_argument("run", type=Path)
    status.add_argument("--json", action="store_true")
    resume = commands.add_parser("resume", help="recover a release interrupted after sealing")
    resume.add_argument("run", type=Path)
    export = commands.add_parser("export", help="write verified receipt history to a new JSON file")
    export.add_argument("run", type=Path)
    export.add_argument("result", type=Path)
    export.add_argument("--include-answers", action="store_true", help="include private answer text")
    replay = commands.add_parser("demo", help="check authored reviews on the original inputs")
    replay.add_argument("--roadshow-note", type=Path, help="optional byte-identical copy of the bundled note")
    commands.add_parser("selftest", help="run offline checks using bundled and temporary fixtures")
    args = parser.parse_args(argv)
    if args.command == "demo":
        demo(args.roadshow_note)
        return 0
    if args.command == "selftest":
        sys.dont_write_bytecode = True
        tests = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
        check(tests.countTestCases(), "No tests found")
        return 0 if unittest.TextTestRunner(verbosity=2).run(tests).wasSuccessful() else 1
    run = args.run
    if catalog is None:
        if args.command == "start":
            catalog = ROOT / "cases"
        else:
            catalog = catalog_for(run)
    if args.command == "start":
        check_outside_repository(run)
        if args.materials is None:
            args.materials = catalog / "materials"
        start(run, args.case, args.materials, args.label, catalog, roadshow_note=args.roadshow_note)
    elif args.command == "submit":
        submit(run, args.answer, args.round, catalog)
    elif args.command == "resume":
        release(run, catalog, verify(run, catalog))
    state = verify(run, catalog, getattr(args, "include_answers", False))
    if args.command == "export":
        check_outside_repository(args.result)
        check(run.resolve() not in args.result.resolve().parents, "Export outside the run directory")
        data = encode(state)
        write_new(args.result, data)
        print(f"Exported {args.result}   SHA-256 {sha(data)}")
    elif args.command == "status" and args.json:
        print(encode(state).decode(), end="")
    else:
        display(run, state)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, RuntimeError, zipfile.BadZipFile) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(2)
