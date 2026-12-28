# Run an agent tool in a local container

The controller owns the run, calls the model and decides when to seal an answer. Give the agent a single tool that invokes `runner.py` with that run fixed by the controller. Keep the host shell, repository, Docker socket and other tools out of the agent's reach. Use one conversation per run and keep it across turns.

## Preview an open turn

From the repository root, create a fresh run or use an existing run from [the replay guide](RUN.md).

```sh
python3 hfr.py start 01 --run ../trial
python3 runner.py ../trial --dry-run
```

The preview verifies the run and builds the same temporary snapshot as a real call. It prints JSON with the open round, visible paths and Docker run arguments. The preview substitutes `<snapshot>` for the temporary path and requires no Docker installation. A preview checks staging only. Both modes reject modified inputs, a pending release and completed runs.

Every call builds a new copy in chronological order. For Case 01, the second turn has exactly these research files.

```text
/input/01/brief.txt
/input/01/ANT_20261026_S1.txt
/input/01/answer.md
/input/02/prompt.txt
```

The Anthropic, JFrog and Agility cases release all files in the first round. The Cisco and M4 cases also add documents after the first submission. Each previous answer is the exact sealed UTF-8 file from this run. The caller should send the current prompt verbatim. Files keep their original bytes. The host verifies the case and receipts, but the mount excludes the catalog, unreleased turns, receipts, labels, other runs and grading code.

## Use an existing local image

For live calls, use a local Linux container engine with a Docker CLI and the exact Python image pinned by digest in [runner.py](../runner.py). The runner uses `/var/run/docker.sock` by default. Set `DOCKER_HOST` to a local `unix://` socket for a different installation. The CLI gets an empty temporary configuration and ignores saved Docker contexts and proxy settings. The daemon must be able to bind-mount the host temporary directory. The runner never pulls an image or runs the command on the host as a fallback.

Pull the pinned Docker Official Image once during setup. The evaluation command uses `--pull=never`. Only run the pull command when connected to the intended local engine.

```sh
docker pull "$(python3 -c 'import runner; print(runner.IMAGE)')"
python3 verify_docker.py
```

The verifier checks the inputs against the local manifest and starts a fresh container for each turn. The six cases span 15 turns. Case 01, CSCO and M4 have three turns each. Case 02, FROG and AGLT have two each. The ten customer documents for CSCO and three facility documents for M4 must first appear in `/input/02/` within their respective runs.

It compares every mounted file against the manifest and known test markers. It also checks no later turn is visible, both mounts reject writes, UID/GID are 65534, temporary files disappear, only loopback is present and a connection to a numeric documentation address returns `ENETUNREACH`. It verifies that the tool refuses completed runs. The JSON report records which cases actually ran. No model is called.

If the local engine lives in a VM that cannot mount the ordinary temporary folder, set `HFR_MOUNT_ROOT` to a dedicated absolute host directory shared with the VM at the same path. A read-only share is sufficient. Keep this directory private and outside the checkout. `DOCKER_HOST` must refer to a local Unix socket. Set both variables for the verifier and runner.

Open a shell in a terminal, or pass an explicit command after `--` for a single noninteractive tool call.

```sh
python3 runner.py ../trial
python3 runner.py ../trial -- cat /input/01/brief.txt
python3 runner.py ../trial -- python -c 'from pathlib import Path; print(sorted(Path("/input/01").iterdir()))'
```

For a controller, keep the executable, run path and separator fixed. Pass the tool request as a list of arguments. This example captures a short result from the first turn.

```python
import subprocess
import sys

def tool(argv):
    result = subprocess.run(
        [sys.executable, "runner.py", "../trial", "--", *argv],
        stdin=subprocess.DEVNULL, capture_output=True, check=True,
    )
    return result.stdout

brief = tool(["cat", "/input/01/brief.txt"]).decode("utf-8")
```

Forward only intended tool output to the agent. Keep stderr and launch failures private because diagnostics may contain host paths. Tool stdout is separate from the model's final answer. Save that answer as a new UTF-8 file outside the repository and run directory. The runner never submits. The controller seals the saved answer and checks the new view separately.

```sh
python3 hfr.py submit ../trial ../answer-01.md --round 1
python3 runner.py ../trial --dry-run
```

Finish all tool calls before advancing a turn. A running container keeps its original view. Scratch files disappear between calls.

## Isolation limits

- The tool runs as UID/GID 65534 with networking disabled, a read-only root and input mount, no Linux capabilities and no privilege escalation. It starts in a 64 MiB temporary filesystem at `/tmp`. Docker limits it to one CPU, 512 MiB of memory and 64 processes.
- The host, local daemon, image, catalog and controller are trusted. Keep credentials out of arguments and files. Record the image digest, host architecture and runtime version when comparing runs.
- Container restrictions apply only to this tool. Model services, other tools and logs remain under the controller's control. Treat stdout as untrusted and potentially private. Enforce wall time and output limits in the controller for unattended runs, and make sure cancellation stops the container. The sample captures the entire output in memory.
- Docker shares a kernel with its host or VM. For hostile code or shared infrastructure, use a separately isolated worker and review its configuration. The runner cannot attest to host integrity, prevent an operator from reading future prompts or establish that a model has never seen public cases.
