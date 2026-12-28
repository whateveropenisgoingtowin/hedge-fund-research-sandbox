# Connect a Python answer callback

[The adapter](../examples/adapter.py) runs on the trusted controller. It calls a Python function once per released turn, saves its text, seals that answer and then advances. A completed run records submissions. Review is separate.

## Try the offline demo

Run from the repository root. Choose a new output directory outside the repository.

```sh
python3 examples/adapter.py 01 --output ../adapter-demo
python3 hfr.py status ../adapter-demo/run --json
```

For Case 02 use `python3 examples/adapter.py 02 --output ../adapter-demo02`. The CLI uses authored replies. It starts no subprocesses, calls no model service and gives the callback no reviewer annotations. Its results demonstrate file handling and turn order only.

Use `python3 examples/adapter.py CSCO --output ../example-cisco` to exercise all three Cisco turns, or call `run_case("CSCO", ...)`.

Use `python3 examples/adapter.py M4 --output ../example-m4` for the M4 service contract, or call `run_case("M4", ...)`. Your controller receives 14 files first and 17 after the first submission.

For the two-round research cases, use separate output folders. In both cases all documents are available in the first turn.

    python3 examples/adapter.py FROG --output ../example-frog
    python3 examples/adapter.py AGLT --output ../example-aglt

## Connect your controller

Import `run_case` from a Python process with the repository root on its import path. In this example, the caller supplies its own trusted `generate` function. It accepts chat messages plus a mapping of filenames to bytes and returns the final answer as a string.

```python
from examples.adapter import run_case

def evaluate_once(generate, output):
    def respond(*, prompt, attachments, history):
        messages = [*history, {"role": "user", "content": prompt}]
        return generate(messages=messages, files=attachments)

    return run_case("01", output, respond, label="trial-A")
```

The callback should mount the complete, searchable files and let the agent choose where to look. Avoid converting the entire attachment dictionary into a prompt, which may truncate the filings. Keep model answers and run IDs private. Start a fresh conversation per case. The example reconstructs the conversation on every call. A controller that already maintains the conversation should send only the new prompt and keep the original files available.

| Callback argument | Contents |
| --- | --- |
| `prompt` | Current prompt decoded as UTF-8 with line endings preserved. |
| `attachments` | Fresh dictionary of all files released through the current turn. Values are bytes. Cisco receives 17, 27 and 27 attachments in succession, including PDFs. |
| `history` | Earlier user prompts and assistant replies in chronological order as dictionaries with `role` and `content`. Empty on turn one. |

Return a nonblank `str` encodable as UTF-8, at most 10 MiB, with no NUL character. The adapter preserves line endings and adds no newline. All cases use the bundled attachments by default. Alternatively, provide `materials=...` with a matching complete directory or ZIP as described in [the replay guide](RUN.md). Keep labels free of personal or confidential details.

## Inspect a run or a failure

- `output/answers/NN.md` holds each valid reply before submission. `output/run` holds the independently verifiable inputs, sealed answers and receipts. Keep both private.
- On success, `run_case` returns the verified status dictionary, including `edition`, `case_sha256` and `head_sha256`. The default status omits answer text.
- Exceptions propagate to the controller. The adapter never automatically retries or reuses an output directory. If a run was created, check `python3 hfr.py status OUTPUT/run` before taking any action. A saved draft may already have been sealed. Use [the replay guide](RUN.md) for manual submission or release recovery. Start an independent attempt in a fresh directory.

**Trust boundary.** The callback runs in the controller's Python process with its filesystem access. Only use controller code you trust. Never give the evaluated agent the repository, run directory, controller shell or review files. If it needs local tools, route each tool request separately through the [isolated runner](ISOLATION.md). The controller governs any model access, credentials, timeouts and data handling.
