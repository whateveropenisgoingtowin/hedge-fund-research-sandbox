"""Pass released turns to a trusted Python callback. The CLI replays authored text."""

import argparse
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import hfr


def run_case(case, output, respond, *, materials=None, roadshow_note=None, label=""):
    """Create output/run and output/answers. Stop on the first error without retrying."""
    output = Path(output)
    hfr.check_outside_repository(output)
    catalog = hfr.ROOT / "cases"
    source = catalog / "materials" if materials is None else Path(materials)
    spec = hfr.load_case(catalog, case)
    hfr.check(materials is None or roadshow_note is None, "Choose either materials or roadshow_note")
    roadshow_note = Path(roadshow_note) if roadshow_note is not None else None
    hfr.import_materials(source, spec, roadshow_note)  # Validate before creating a run.
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    run, answers = output / "run", output / "answers"
    answers.mkdir(mode=0o700)
    hfr.start(run, case, source, label, catalog, roadshow_note=roadshow_note)

    history, attachments = [], {}
    for turn in range(1, len(spec["prompts"]) + 1):
        state = hfr.verify(run, catalog)
        hfr.check(state["status"] == "awaiting_answer" and state["next_round"] == turn,
                  f"Expected an open turn {turn}")
        folder = run / "rounds" / f"{turn:02d}" / "input"
        for name in hfr.expected_inputs(spec, turn):
            if name in spec["materials"]:
                b = hfr.read_file(folder / name)
                hfr.match(name, b, spec["materials"][name])
                attachments[name] = b
        prompt = hfr.read_file(folder / ("brief.txt" if turn == 1 else "prompt.txt")).decode("utf-8")
        reply = respond(prompt=prompt, attachments=attachments.copy(),
                        history=[message.copy() for message in history])
        hfr.check(isinstance(reply, str) and reply.removeprefix("\ufeff").strip() and "\x00" not in reply,
                  f"Expected nonempty UTF-8 text for turn {turn}")
        data = reply.encode("utf-8")
        hfr.check(len(data) <= hfr.MAX_BYTES, "Answer exceeds 10 MiB")
        draft = answers / f"{turn:02d}.md"
        hfr.write_new(draft, data)
        hfr.submit(run, draft, turn, catalog)
        history.extend([{"role": "user", "content": prompt},
                        {"role": "assistant", "content": reply}])

    return hfr.verify(run, catalog)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("01", "02", "CSCO", "M4", "FROG", "AGLT"))
    parser.add_argument("--output", type=Path, required=True, help="new directory outside the repository")
    parser.add_argument("--roadshow-note", type=Path, help="optional byte-identical copy of the bundled case 02 note")
    args = parser.parse_args(argv)

    # Only the local CLI demo needs the worked examples. Extract answer text alone.
    from examples.worked import NOVEMBER, OCTOBER
    rows = OCTOBER if args.case == "01" else NOVEMBER
    if args.case == "CSCO":
        from examples.cisco import EXAMPLES as rows
    if args.case == "M4":
        from examples.m4 import EXAMPLES as rows
    if args.case in ("FROG", "AGLT"):
        from examples.field import teaching
        rows = teaching(args.case)
    replies = tuple(row[0] + "\n" for row in rows)

    def scripted(*, prompt, attachments, history):
        return replies[len(history) // 2]

    print("Local adapter demo using authored replies. No model calls or grading.")
    state = run_case(args.case, args.output, scripted, roadshow_note=args.roadshow_note, label="authored-demo")
    print("Run", args.output / "run")
    hfr.display(args.output / "run", state)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(2)
