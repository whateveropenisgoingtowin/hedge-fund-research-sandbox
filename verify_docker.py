#!/usr/bin/env python3
"""Exercise released turns in real offline containers. Uses test markers, never a model."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import hfr
import runner


# Runs inside the same unprivileged image as the agent's tool. No host paths or gold data.
PROBE = r"""
import errno, hashlib, json, os, socket
from pathlib import Path
root = Path("/input")
files, dirs = {}, []
for p in sorted(root.rglob("*")):
    if p.is_symlink():
        raise SystemExit("unexpected symbolic link")
    if p.is_dir():
        dirs.append(p.relative_to(root).as_posix())
        continue
    if not p.is_file():
        raise SystemExit("unexpected non-file")
    h = hashlib.sha256()
    size = 0
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(262144), b""):
            h.update(chunk)
            size += len(chunk)
    files[p.relative_to(root).as_posix()] = {"bytes": size, "sha256": h.hexdigest()}

def readonly(p):
    try:
        with (p / ".hfr-write-check").open("xb"):
            pass
    except OSError as e:
        return (e.errno == errno.EROFS and bool(os.statvfs(p).f_flag & os.ST_RDONLY))
    return False

def cgroup(name):
    f = Path("/sys/fs/cgroup") / name
    return f.read_text().strip() if f.exists() else None

temp = Path("/tmp/hfr-turn-marker")
with temp.open("xb") as f:
    f.write(b"new")
s = {k: v.strip() for k, v in (x.split(":", 1) for x in Path("/proc/self/status").read_text().splitlines())}
interfaces = [name for i, name in socket.if_nameindex()]
if interfaces != ["lo"]:
    raise SystemExit("unexpected network adapter")
with socket.socket() as connection:
    connection.settimeout(1)
    error = errno.errorcode.get(connection.connect_ex(("192.0.2.1", 443)), "other")
print(json.dumps(dict(
    uid=os.getuid(), gid=os.getgid(), interfaces=interfaces, outbound=error,
    input_readonly=readonly(root), root_readonly=readonly(Path("/")),
    temp_fresh=temp.read_bytes() == b"new", no_privilege_escalation=s.get("NoNewPrivs") == "1",
    effective_caps=int(s["CapEff"], 16), docker_socket_visible=Path("/var/run/docker.sock").exists(),
    files=files, dirs=dirs, cpu=cgroup("cpu.max"), memory=cgroup("memory.max"), pids=cgroup("pids.max")
)))
"""

REQUIRED = dict(uid=65534, gid=65534, interfaces=["lo"], outbound="ENETUNREACH",
                input_readonly=True, root_readonly=True, temp_fresh=True,
                no_privilege_escalation=True, effective_caps=0, docker_socket_visible=False)


def validate(probe, files, turn):
    for name, expected in REQUIRED.items():
        hfr.check(probe.get(name) == expected, f"Container check failed: {name}")
    for name, expected in (("pids", "64"), ("memory", "536870912")):
        if probe.get(name) is not None:
            hfr.check(probe[name] == expected, f"Unexpected {name} limit")
    if probe.get("cpu") is not None:
        quota, period = probe["cpu"].split()
        hfr.check(quota == period and int(period) > 0, "Expected one CPU")
    hfr.check(probe["dirs"] == [f"{i:02d}" for i in range(1, turn + 1)],
              "Unexpected directories in the tool view")
    hfr.check(probe["files"] == files, "The tool saw a missing, changed or unreleased file")


def run_case(key, note, folder):
    run = folder / key
    catalog = hfr.ROOT / "cases"
    spec = hfr.load_case(catalog, key)
    hfr.start(run, key, catalog / "materials", "infrastructure-check", catalog,
              roadshow_note=note if key == "02" else None)
    expected = {"01/" + name: info for name, info in spec["materials"].items()}
    rounds = []
    cmd = [sys.executable, "-B", str(hfr.ROOT / "runner.py"), str(run)]
    for n, prompt in enumerate(spec["prompts"], 1):
        path = f"{n:02d}/" + ("brief.txt" if n == 1 else "prompt.txt")
        expected[path] = {k: prompt[k] for k in ("bytes", "sha256")}
        check = subprocess.run(cmd + ["--", "python", "-I", "-c", PROBE], timeout=60,
                               capture_output=True, text=True)
        hfr.check(check.returncode == 0, f"Docker failed in {key}/{n}: {check.stderr.strip()[:600]}")
        result = json.loads(check.stdout)
        validate(result, expected, n)
        answer = folder / f"probe-{key}-{n}.md"
        marker = f"Infrastructure check, case {key}, turn {n}. No research answer.\n".encode()
        hfr.write_new(answer, marker)
        hfr.submit(run, answer, n, catalog)
        expected[f"{n:02d}/answer.md"] = hfr.fingerprint(marker)
        rounds.append(dict(turn=n, **result))
    state = hfr.verify(run, catalog)
    hfr.check(state["status"] == "complete", "Incomplete test run")
    closed = subprocess.run(cmd + ["--dry-run"], timeout=15, capture_output=True, text=True)
    hfr.check(closed.returncode == 2 and "No open turn (complete)" in closed.stderr,
              "Expected completed runs to reject tool calls")
    return dict(case=key, case_sha256=state["case_sha256"], rounds=rounds,
                receipt_head=state["head_sha256"], closed_run_refused=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roadshow-note", type=Path, help="optional byte-identical copy of the bundled case 02 note")
    args = parser.parse_args()
    keys = ("01", "02")
    catalog = hfr.ROOT / "cases"
    for key in keys:
        hfr.import_materials(catalog / "materials", hfr.load_case(catalog, key),
                             args.roadshow_note if key == "02" else None)
    with tempfile.TemporaryDirectory() as tmp:
        cases = [run_case(key, args.roadshow_note, Path(tmp)) for key in keys]
    print(json.dumps(dict(utc=hfr.now(), purpose="isolation and input integrity only", model_calls=0,
                          image=runner.IMAGE, result="pass", cases=cases,
                          cases_not_run=[]), indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.TimeoutExpired) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(2)
