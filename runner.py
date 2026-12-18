#!/usr/bin/env python3
"""Give a local Docker tool one read-only view of an open research turn."""

import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
import hfr


IMAGE = "python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016"


def snapshot(run, dest):
    """Write an allowlist of verified bytes, never a recursive copy of a run."""
    catalog = hfr.catalog_for(run)
    state = hfr.verify(run, catalog)
    hfr.check(state["status"] == "awaiting_answer", f"No open turn ({state['status']})")
    case = hfr.load_case(catalog, state["run"]["case"])
    hfr.check(hfr.sha(hfr.encode(case)) == state["run"]["case_sha256"], "Case changed")
    current = state["next_round"]
    files = []
    dest.mkdir()
    dest.chmod(0o755)  # The enclosing host temporary directory remains private.
    for turn in range(1, current + 1):
        number = f"{turn:02d}"
        source = run / "rounds" / number
        folder = dest / number
        folder.mkdir()
        folder.chmod(0o755)
        inputs = hfr.expected_inputs(case, turn)
        items = [("input", name, spec) for name, spec in inputs.items()]
        if turn < current:
            receipt = state["rounds"][turn - 1]["receipt"]
            items.append(("sealed", "answer.md", receipt["answer"]))
        for part, name, spec in items:
            hfr.check(name == Path(name).name and name not in ("", ".."), "Invalid file name")
            data = hfr.read_file(source / part / name)
            hfr.match(name, data, spec)
            target = folder / name
            hfr.write_new(target, data)
            target.chmod(0o444)
            files.append(f"/input/{number}/{name}")
    return {"round": current, "files": files}


def docker_args(source, command):
    # Mount syntax uses comma-separated fields. Do not allow paths to add fields.
    hfr.check(not any(c in source for c in ',"\r\n'), "Use a simple temporary directory path")
    options = [
        "run", "--rm", "--pull=never", "--network=none", "--read-only",
        "--user=65534:65534", "--cap-drop=ALL", "--security-opt=no-new-privileges",
        "--pids-limit=64", "--cpus=1", "--memory=512m", "--log-driver=none",
        "--tmpfs=/tmp:rw,noexec,nosuid,nodev,size=64m,mode=1777",
        "--workdir=/tmp", "--env=HOME=/tmp", "--env=PYTHONDONTWRITEBYTECODE=1",
        f"--mount=type=bind,source={source},target=/input,readonly",
    ]
    if not command:
        options.extend(["--interactive", "--tty"])
    return [*options, "--", IMAGE, *(command or ["/bin/sh"])]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     usage="%(prog)s RUN [--dry-run] [-- COMMAND [ARG ...]]")
    parser.add_argument("run", type=Path)
    parser.add_argument("--dry-run", action="store_true",
                        help="verify and preview files and Docker arguments without launching")
    args = list(sys.argv[1:] if argv is None else argv)
    command = []
    if "--" in args:
        split = args.index("--")
        command, args = args[split + 1:], args[:split]
        if not command:
            parser.error("expected a command after --")
    opts = parser.parse_args(args)

    shared = os.environ.get("HFR_MOUNT_ROOT") or None
    if shared is not None:
        base = Path(shared)
        hfr.check(base.is_absolute() and base.is_dir() and not base.is_symlink(),
                  "Set HFR_MOUNT_ROOT to an absolute, local shared directory")
        hfr.check_outside_repository(base)
    with tempfile.TemporaryDirectory(dir=shared) as temp:
        root = Path(temp).resolve()
        source = root / "input"
        preview = snapshot(opts.run, source)
        if opts.dry_run:
            preview["docker_args"] = docker_args("<snapshot>", command)
            sys.stdout.write(hfr.encode(preview).decode("utf-8"))
            return 0

        # An empty CLI config prevents Docker from injecting configured proxy credentials.
        host = os.environ.get("DOCKER_HOST") or "unix:///var/run/docker.sock"
        hfr.check(host.startswith("unix:///"), "DOCKER_HOST must be a local Unix socket")
        config = root / "config"
        config.mkdir(mode=0o700)
        cli = ["docker", f"--config={config}", f"--host={host}"]
        result = subprocess.run(
            cli + docker_args(str(source), command),
            env={"PATH": os.environ.get("PATH", os.defpath), "HOME": str(config)},
            stdin=subprocess.DEVNULL if command else None,
        )
        return result.returncode


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(2)
