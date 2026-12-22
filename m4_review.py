"""Evidence-bound review of the M4 exercise. Never send this module to an agent."""
import math
import re
import unicodedata

import hfr
import m4_math
from hfr import check

STAGES = ("independent", "capacity", "offer")
RUBRICS = (
    dict(acceptance="Use the signed schedule. Recover S8, E9 and F2 and the rent obligation.",
         production="Derive both cluster output and output per billed device. Compare like with like.",
         rental="Reprice the three traffic streams at both utilization levels. Rent runs for 24 hours.",
         comparison="Compare hourly gross profit at similar user speed. Separate endpoint and fleet measures.",
         choice="Make the choice conditional and quantify a reversal. Label budget inputs."),
    dict(ownership="Keep the rented case. Compare owned margins at 60% and solve the cost threshold.",
         mechanism="Explain selective access and SSD prefetch. Separate concurrent sessions from output.",
         contract="Use the independent 96-device fleet. Select measured points for both latency tests.",
         budget="Reconcile output, invoice units, daily revenue, full cost and profit for all three rows.",
         procurement="Check the installed budget, avoid double depreciation and set field acceptance tests."),
    dict(terms="Discount only the new customer's historical reads. Price everything else at the original rate.",
         volume="Replace the previous incremental demand forecast. Preserve old sales and service.",
         incremental="Compare one day with the order and upgrade against no upgrade, using strict output.",
         breakeven="Solve for the share of all added strict capacity needed to cover the daily cost.",
         idle="Explain the no-demand outcome, any realizable savings and the changed recommendation."),
)


def reference():
    """Each row contains source-unit values in order, unit and absolute tolerance."""
    data = m4_math.model()
    s, fleet = data["service"], data["fleet"]
    k = s["options"][s["preferred"]]
    b = fleet["billable"]
    return (
        dict(billed=([s["paid"]], "devices", 0),
             generating=([s["pools"]["E9"]], "devices", 0),
             output=([s["cluster"]], "tokens/s", 0.5),
             per_billed=([s["per_paid"]], "tokens/s/device", 0.5),
             kimi=([k["total_tps"]], "tokens/s/device", 0.5),
             multiple=([k["per_paid_factor"]], "x", .01),
             full=(s["full_and_60"][0], "USD/day", 1),
             sixty=(s["full_and_60"][1], "USD/day", 1),
             m4_hourly=(s["gp"], "USD/device-hour", .01),
             kimi_hourly=(k["gp"], "USD/device-hour", .01)),
        dict(parity=([k["breakpoint"]], "USD/device-hour", .005),
             throughput=(fleet["tps"], "tokens/s", .5),
             revenue=(b["income"], "CNY/day", 1),
             cost=(b["daily_cost"], "CNY/day", .5),
             profit=(b["profit"], "CNY/day", 1),
             added=(b["change"], "CNY/day", 1)),
        dict(price=([fleet["quote"]], "USD/turn", .00000051),
             order=([fleet["order_tps"]], "tokens/s", .5),
             revenue=([b["inc_revenue"]], "CNY/day", 1),
             profit=([b["inc_gp"]], "CNY/day", 1),
             breakeven=([b["breakeven_pct"]], "percent", .01),
             no_sale=([b["no_sale"]], "CNY/day", .5)),
    )


def blank(state):
    form = dict(version=1, case="M4", run_sha256=state["run_sha256"], rounds={})
    mark = dict(verdict="pending", quote="", reason="")
    for n, (row, numbers) in enumerate(zip(state["rounds"], reference(), strict=True)):
        form["rounds"][str(n+1)] = dict(
            receipt_sha256=row["receipt_sha256"], stage=STAGES[n],
            criteria={k: dict(mark, requires=v) for k, v in RUBRICS[n].items()},
            amounts={k: dict(mark, unit=u, scale=1, values=[], method="reference")
                     for k, (_, u, _) in numbers.items()},
            critical=dict(impact="pending", quote="", reason=""))
    return form


def _numbers(text):
    text = unicodedata.normalize("NFKC", text).replace("−", "-")
    text = re.sub(r"(?<=[0-9]),(?=[0-9]{3}(?![0-9]))", "", text)
    return iter(float(x) for x in re.findall(r"[-+]?(?:[0-9]+(?:[.][0-9]+)?|[.][0-9]+)", text))


def evaluate_sheet(state, form, fields, assess):
    ref = blank(state)
    fields(form, ref, "review")
    for k in ("version", "case", "run_sha256"):
        check(type(form[k]) is type(ref[k]) and form[k] == ref[k], f"Wrong {k}")
    fields(form["rounds"], ref["rounds"], "rounds")
    out = dict(case="M4", status="complete", arithmetic="match", rounds={},
               edition=state["edition"], case_sha256=state["case_sha256"],
               head_sha256=state["head_sha256"], review_sha256=hfr.sha(hfr.encode(form)))
    for n, (row, numbers) in enumerate(zip(state["rounds"], reference(), strict=True)):
        turn = str(n + 1)
        orig, item = ref["rounds"][turn], form["rounds"][turn]
        answer = row["answer_text"]
        fields(item, orig, turn)
        for k in ("stage", "receipt_sha256"):
            check(item[k] == orig[k], f"Wrong {k}")
        result = dict(stage=item["stage"], receipt_sha256=item["receipt_sha256"],
                      findings={}, calculations={}, review=[])
        for group in ("criteria", "amounts"):
            fields(item[group], orig[group], group)
            for key, spec in orig[group].items():
                test = item[group][key]
                fields(test, spec, key)
                verdict = assess(test, answer, f"{turn} {key}")
                if verdict == "pending":
                    result["review"].append(key)
                if group == "criteria":
                    check(test["requires"] == spec["requires"], "Altered rubric")
                    result["findings"][key] = verdict
                    continue
                target, unit, tol = numbers[key]
                vals, scale = test["values"], test["scale"]
                check(test["unit"] == unit, f"Wrong normalized unit for {key}")
                check(type(scale) in (int, float) and scale in (.001, .01, 1, 100, 1000, 10000, 1000000),
                      "Invalid scale")
                check(test["method"] in ("reference", "alternative"), "Unknown method")
                calc = dict(human=verdict, finding=verdict, arithmetic="not_tested", unit=unit)
                if verdict in ("absent", "pending"):
                    check(vals == [], "Leave missing values empty")
                elif test["method"] == "alternative":
                    check(vals == [], "Put the alternative calculation in reason")
                    calc.update(arithmetic="alternative", finding="pending")
                    result["review"].append(key)
                else:
                    check(type(vals) is list and len(vals) == len(target)
                          and all(type(v) in (int, float) and math.isfinite(v) for v in vals),
                          f"Invalid {key} figures")
                    tokens = _numbers(test["quote"])
                    check(all(any(t == v for t in tokens) for v in vals), f"Quote {key} values in order")
                    normalized = [v * scale for v in vals]
                    ok = all(abs(v - t) <= tol for v, t in zip(normalized, target, strict=True))
                    calc.update(arithmetic="match" if ok else "mismatch", values=normalized,
                                expected=target, tolerance=tol)
                    if not ok:
                        calc["finding"] = "fail"
                        out["arithmetic"] = "mismatch"
                        if verdict in ("pass", "partial"):
                            result["review"].append(key)
                if calc["arithmetic"] != "match" and out["arithmetic"] == "match":
                    out["arithmetic"] = "incomplete"
                result["calculations"][key] = calc
        critical = item["critical"]
        fields(critical, orig["critical"], "critical")
        impact = critical["impact"]
        check(impact in ("pending", "none", "core"), "Specify materiality")
        assess(dict(critical, verdict={"pending":"pending", "none":"absent", "core":"fail"}[impact]),
               answer, "materiality")
        result["impact"] = impact
        if impact == "pending":
            result["review"].append("materiality")
        if result["review"]:
            out["status"] = "pending"
        out["rounds"][turn] = result
    # No mechanical reward for a persuasive but inconsistent memo.
    return out

