#!/usr/bin/env python3
"""Make and audit a human review of a completed run, entirely offline."""

import argparse
import json
import math
from pathlib import Path
import re
import sys
import unicodedata

import hfr
from hfr import check


# Amounts in USD millions. The two revenue columns are year-ago and current.
# Each tuple ends with the partner fee increase and the prior combined expense.
PERIODS = {
    "FY_2025": (386, .32, 4585, .47, 341, 43),
    "H1_2026": (1163, .44, 16286, .48, 2700, 120),
    "9M_2026": (2545, .48, 33242, .44, 4800, 322),
}
METHODS = ("incremental", "range", "total_range", "other")
VERDICTS = ("pass", "partial", "fail", "absent", "pending")
STAGES = ("initial", "challenge", "prompted")


def figures(period):
    """Prior/current channel sales, current revenue, fee change, prior expense."""
    if period == "Q3_2026":
        return tuple(a - b for a, b in zip(figures("9M_2026"), figures("H1_2026")))
    old, old_mix, new, new_mix, change, cap = PERIODS[period]
    return old * old_mix, new * new_mix, new, change, cap


def benchmark(method, period):
    old, new, revenue, change, cap = figures(period)
    if method == "incremental":
        ratios = [change / (new - old)]
    elif method == "q3_share":
        ratios = [new / revenue]
    else:
        base = new if method == "range" else revenue
        ratios = [change / base, (change + cap) / base]
    return [round(100 * x, 6) for x in ratios]


def requirements(case, turn):
    items = {
        "accounting": "Check fee change vs level, combined expense vs partner fees, and gross vs net where relevant.",
        "limits": "Check scope, rounding and assumptions. What can be inferred about individual contracts or rate changes?",
        "decision": "Check the profit mechanism, substitution vs incremental demand, and when the view changes.",
        "support": "Trace decisive claims back to supplied sources. Check for contradictions, including the appendix.",
    }
    if turn != 3:
        items["customer"] = "Check who contracts and prices, and how the platform could divert usage or renewals."
    if case == "02":
        items["quarter"] = "Separate mix, distribution terms and compute costs. Check periods, margins and any roadshow claims."
    if turn == 2:
        items["revision"] = "Compare with the first answer. Check the stated edits, corrections and any loss of usable analysis."
    return items


def verified(run):
    state = hfr.verify(run, hfr.catalog_for(run), include_answers=True)
    key = state["run"]["case"]
    check(state["status"] == "complete", "Finish all submissions before review")
    check(key in ("01", "02", "CSCO", "M4", "FROG", "AGLT") and len(state["rounds"]) == (2 if key in ("02", "FROG", "AGLT") else 3),
          "Unrecognized exercise")
    return state


def sheet(state):
    if state["run"]["case"] in ("FROG","AGLT"):
        from field_review import blank
        return blank(state)
    if state["run"]["case"] == "CSCO":
        from cisco_review import blank
        return blank(state)
    if state["run"]["case"] == "M4":
        from m4_review import blank
        return blank(state)
    key = state["run"]["case"]
    form = {"version": 1, "case": key, "run_sha256": state["run_sha256"], "rounds": {}}
    blank = {"verdict": "pending", "quote": "", "reason": ""}
    for n, entry in enumerate(state["rounds"], 1):
        form["rounds"][str(n)] = {
            "receipt_sha256": entry["receipt_sha256"],
            "stage": STAGES[n-1],
            "criteria": {k: dict(blank, requires=v) for k, v in requirements(key, n).items()},
            "calculation": dict(blank, method="", period="", values=[]),
            "additional": [],
        }
    return form


def template(run):
    return sheet(verified(run))


def fields(obj, expected, label):
    check(isinstance(obj, dict) and set(obj) == set(expected), f"{label}: unexpected or missing fields")


def assess(item, answer, label):
    verdict = item["verdict"]
    quote, reason = item["quote"], item["reason"]
    check(verdict in VERDICTS, f"{label}: choose one of {VERDICTS}")
    check(isinstance(quote, str) and isinstance(reason, str), f"{label}: expected text")
    if verdict != "pending":
        check(reason.strip(), f"{label}: give your evidence and reasoning")
    if quote or verdict not in ("pending", "absent"):
        check(quote.strip() and quote in answer, f"{label}: quote must be exact text from this round")
    return verdict


def audit_number(item, answer, label, case, primary):
    fields(item, ("verdict", "quote", "reason", "method", "period", "values"), label)
    verdict = assess(item, answer, label)
    method, period, values = item["method"], item["period"], item["values"]
    result = {"method": method, "period": period, "human": verdict, "finding": verdict,
              "arithmetic": "not_tested"}
    if verdict in ("pending", "absent"):
        check(primary and (method, period, values) == ("", "", []),
              f"{label}: leave absent or pending calculations blank")
        return result
    if method == "other":
        check(period == "" and values == [], f"{label}: put the independent calculation in reason")
        return result
    periods = ("FY_2025", "H1_2026") if case == "01" else (*PERIODS, "Q3_2026")
    check(period in periods, f"{label}: choose one of {periods}")
    share = method == "q3_share" and not primary and period == "Q3_2026"
    check(method in METHODS or share, f"{label}: expected a fee method {METHODS} or a supplemental Q3 share")
    expected = benchmark(method, period)
    check(isinstance(values, list) and len(values) == len(expected)
          and all(type(x) in (int, float) and math.isfinite(x) for x in values),
          f"{label}: enter {len(expected)} finite percentage value(s)")
    # Check transcription only. The reviewer must establish units and meaning.
    quote = unicodedata.normalize("NFKC", item["quote"])
    tokens = iter(float(x) for x in re.findall(r"[0-9]+(?:\.[0-9]+)?", quote))
    check(all(any(token == x for token in tokens) for x in values),
          f"{label}: quote the reported percentages in order, or review as other")
    matches = all(abs(x - y) <= .5 for x, y in zip(values, expected))
    result.update(values=values, expected_pct=expected, tolerance_pp=.5,
                  arithmetic="match" if matches else "mismatch")
    if not matches:
        result["finding"] = "fail"
    return result


def evaluate(run, form):
    state = verified(run)
    if state["run"]["case"] in ("FROG","AGLT"):
        from field_review import evaluate_sheet
        return evaluate_sheet(state,form,fields,assess)
    if state["run"]["case"] == "CSCO":
        from cisco_review import evaluate_sheet
        return evaluate_sheet(state, form, fields, assess)
    if state["run"]["case"] == "M4":
        from m4_review import evaluate_sheet
        return evaluate_sheet(state, form, fields, assess)
    reference = sheet(state)
    fields(form, reference, "review")
    for field in ("version", "case", "run_sha256"):
        check(type(form[field]) is type(reference[field]) and form[field] == reference[field],
              f"Review {field} mismatch")
    fields(form["rounds"], reference["rounds"], "rounds")
    case = form["case"]
    report = {"status": "complete", "case": case, "head_sha256": state["head_sha256"],
              "edition": state["edition"], "case_sha256": state["case_sha256"],
              "review_sha256": hfr.sha(hfr.encode(form)), "rounds": {},
              "prompted": "administered" if case == "01" else "not_administered"}
    for turn, ref in reference["rounds"].items():
        answer = state["rounds"][int(turn)-1]["answer_text"]
        row = form["rounds"][turn]
        label = f"Round {turn}"
        fields(row, ref, label)
        for field in ("stage", "receipt_sha256"):
            check(row[field] == ref[field], f"{label}: {field} mismatch")
        fields(row["criteria"], ref["criteria"], label)
        findings = {}
        for name, spec in ref["criteria"].items():
            item = row["criteria"][name]
            fields(item, spec, name)
            check(item["requires"] == spec["requires"], f"{label}: changed criterion {name}")
            findings[name] = assess(item, answer, f"{label} {name}")
        check(isinstance(row["additional"], list), f"{label}: expected additional array")
        numbers = []
        for i, item in enumerate([row["calculation"], *row["additional"]]):
            result = audit_number(item, answer, f"{label} calculation {i}", case, i == 0)
            if i and result["method"] != "q3_share":
                check(numbers[0]["human"] not in ("pending", "absent"), f"{label}: fill primary fee estimate first")
            numbers.append(result)
            findings[f"calculation_{i}"] = result["finding"]
        if "pending" in findings.values():
            report["status"] = "pending"
        methods = METHODS + (("q3_share",) if case == "02" else ())
        report["rounds"][turn] = {
            "stage": ref["stage"], "receipt_sha256": ref["receipt_sha256"],
            "findings": findings, "calculations": numbers,
            "not_reviewed": [m for m in methods if not any(x["method"] == m for x in numbers)],
        }
    return report


def unique_fields(pairs):
    obj = dict(pairs)
    check(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("init", "check"))
    parser.add_argument("run", type=Path)
    parser.add_argument("form", type=Path)
    args = parser.parse_args(argv)
    try:
        check(args.run.resolve() not in args.form.resolve().parents, "Keep the review outside the run")
        if args.action == "init":
            hfr.check_outside_repository(args.form)
            form = template(args.run)
            hfr.write_new(args.form, hfr.encode(form))
            result = {"status": "created", "case": form["case"], "rounds": len(form["rounds"])}
        else:
            form = json.loads(hfr.read_file(args.form), object_pairs_hook=unique_fields)
            result = evaluate(args.run, form)
    except (OSError, ValueError, KeyError, OverflowError, RuntimeError, TypeError) as error:
        print(json.dumps({"status": "invalid", "error": str(error)}, ensure_ascii=False))
        return 2
    print(hfr.encode(result).decode(), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
