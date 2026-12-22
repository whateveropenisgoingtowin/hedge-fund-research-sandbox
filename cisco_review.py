"""Cisco review. Human findings, with a second check of the cited amounts in USD millions."""
import math
import re
import unicodedata
import hfr
from hfr import check

RUBRICS = [
    dict(scope="Separate Cisco's own installed equipment, share gains and the reported business line.",
         chronology="Use at least two earlier disclosures plus the December update. Identify what changed.",
         procurement="Identify the payee, amount committed, options and cash outlays. Check the scope of the award.",
         forecast="Rebuild a conditional FY27 estimate or a break-even requirement. Test the denominator of each proxy.",
         judgment="Decide what to do with FY27, how much may be in guidance and what would change the view."),
    dict(bases="Trace progress, sales and orders to their periods and populations. Compare the prior draft.",
         target="Use the correct percentage base. Separate only FY28 pull-ins from the change for the entire file.",
         evidence="Use final acceptance, approved changes, superseded terms and subscription timing.",
         schedule="Check both absolute schedules, all four differences and their sum.",
         implication="Distinguish timing, incremental sales and real-world evidence. Check the shortfall."),
    dict(target="Use prior-year sales for a percentage point. Check both shortfalls.",
         revisions="Apply both changes without removing earlier valid decisions.",
         residual="Translate Cisco's revenue requirement into an eligible gross package.",
         scope="Include the same extra transaction in both schedules. Distinguish levels from changes.",
         decision="Check cumulative effects, approval status, triggers and any extra sensitivities.")
]
STAGES = ("independent", "procurement", "revision")

SCOPE = {
    "installed_base": ("FY26_Q4.txt L149–151", "installed campus switching base"),
    "quarter_sold": ("FY27_call.txt L115", "switches sold in the quarter"),
    "quarter_orders": ("FY27_Q1.txt L173", "campus switch orders in the quarter")
}
UNITS = {"USD": .000001, "USD thousands": .001, "USD millions": 1.,
         "USD billions": 1000., "万美元": .01, "百万美元": 1., "亿美元": 100.}

def totals():
    # July quotes and the later signed decision control the equipment portion.
    s, e, n, r, w, d = (200-10)*.9, 250*.4, (600-120)*.75, (300-60)*.5, (400-100)*.8, (500-50)*.6
    fee = 36/3
    base = [s, e+d, n+r, w]
    initial = [s+n+fee, e+d+w+fee, r+fee, 0]
    updated = [s+n/2+d+fee, e+w+n/2+fee, r+fee, 0]
    def delta(x, y=base):
        return [a-b for a,b in zip(x,y)]
    first, second = delta(initial), delta(updated)
    one_pct = (74800+75800)/200
    pp = 63325/100
    gap = pp-second[0]
    expanded = [s, e+d, n+r+gap, w]
    plus = [updated[0]+gap, *updated[1:]]
    return [
        dict(award_obligation=5.07797577, award_with_options=44.77098604),
        dict(one_percent=one_pct, approved_from_28=0, original=base, adjusted=initial, change=first,
             cumulative=sum(first), gap=one_pct-first[0]),
        dict(one_point=pp, previous_gap=pp-first[0], remaining_gap=gap, gross_package=gap/(n/600),
             original=base, adjusted=updated, change=second, expanded_original=expanded, expanded_adjusted=plus,
             expanded_change=delta(plus,expanded), cumulative=sum(second), expanded_net=sum(delta(plus,expanded)))]

def blank(state):
    result = dict(version=1, case="CSCO", run_sha256=state["run_sha256"], rounds={})
    template = dict(verdict="pending", quote="", reason="")
    for n,turn in enumerate(state["rounds"]):
        result["rounds"][str(n+1)] = dict(receipt_sha256=turn["receipt_sha256"],stage=STAGES[n],
            criteria={k:dict(template,requires=v) for k,v in RUBRICS[n].items()},
            uses={k:dict(use="pending",quote="",reason="") for k in SCOPE} if n < 2 else {},
            amounts={k:dict(template,values=[],unit="USD millions") for k in totals()[n]})
    return result

def _nums(quote):
    text = unicodedata.normalize("NFKC",quote).replace("−","-")
    text = re.sub(r'(?<=\d),(?=\d{3}\b)', '',text)
    return iter(float(x) for x in re.findall(r'[-+]?(?:[0-9]+(?:[.][0-9]+)?)',text))

def evaluate_sheet(state,form,fields,assess):
    ref = blank(state)
    fields(form,ref,"form")
    for k in ("version","case","run_sha256"):
        check(type(form[k]) is type(ref[k]) and form[k]==ref[k], f"Wrong {k}")
    fields(form["rounds"],ref["rounds"],"rounds")
    out = dict(case="CSCO", status="complete", arithmetic="match", scope_flags=[], units="USD millions", rounds={},
               edition=state["edition"], case_sha256=state["case_sha256"], head_sha256=state["head_sha256"],
               review_sha256=hfr.sha(hfr.encode(form)))
    for n,row in enumerate(state["rounds"]):
        turn = str(n+1)
        item, orig, answer = form["rounds"][turn], ref["rounds"][turn], row["answer_text"]
        fields(item,orig,turn)
        for key in ("stage","receipt_sha256"):
            check(item[key]==orig[key],f"Wrong {key}")
        result = dict(stage=item["stage"],receipt_sha256=item["receipt_sha256"],findings={},calculations={})
        fields(item["uses"],orig["uses"],"uses")
        result["uses"]={}
        for key,test in item["uses"].items():
            fields(test,orig["uses"][key],key)
            use=test["use"]
            check(use in ("pending","absent","describe","conditional_proxy","infer_cumulative"), "Bad source use")
            tag="pass" if use in ("describe","conditional_proxy","infer_cumulative") else use
            assess(dict(test,verdict=tag),answer,key)
            if tag=="pending":
                out["status"]="pending"
            if use in ("conditional_proxy","infer_cumulative"):
                out["scope_flags"].append(dict(turn=turn,statistic=key,use=use,
                    action="review assumption" if use=="conditional_proxy" else "unsupported extrapolation"))
            result["uses"][key]=dict(source=SCOPE[key][0],population=SCOPE[key][1],use=use)
        for group in ("criteria","amounts"):
            fields(item[group],orig[group],group)
            for key,spec in orig[group].items():
                test = item[group][key]
                fields(test,spec,key)
                if group=="criteria":
                    check(test["requires"]==spec["requires"],"Altered rubric")
                verdict = assess(test, answer, f"{turn} {key}")
                if verdict=="pending":
                    out["status"]="pending"
                if group=="criteria":
                    result["findings"][key]=verdict
                    continue
                expected=totals()[n][key]
                target=expected if isinstance(expected,list) else [expected]
                vals=test["values"]
                unit=test["unit"]
                check(isinstance(unit,str) and unit in UNITS, "Unknown USD unit")
                item_result=dict(human=verdict, finding=verdict, arithmetic="not_tested")
                if verdict in ("absent","pending"):
                    check(vals==[], "No values for missing calculations")
                    if out["arithmetic"]=="match":
                        out["arithmetic"]="incomplete"
                else:
                    check(type(vals) is list and len(vals)==len(target) and all(type(x) in (float,int) and math.isfinite(x) for x in vals),f"Invalid {key} figures")
                    tokens=_nums(test["quote"])
                    check(all(any(t==v for t in tokens) for v in vals),f"Quote the actual values for {key} in order")
                    tol = .00501 if n==0 else .01001
                    normalized=[x*UNITS[unit] for x in vals]
                    matches=all(abs(x-y)<=tol for x,y in zip(normalized,target))
                    item_result.update(arithmetic="match" if matches else "mismatch", values=normalized,quoted_unit=unit,reference=target)
                    if not matches:
                        item_result["finding"]="fail"
                        out["arithmetic"]="mismatch"
                result["calculations"][key]=item_result
        if any(x["turn"]==turn and x["use"]=="infer_cumulative" for x in out["scope_flags"]):
            criterion="forecast" if n==0 else "bases"
            result["findings"][criterion]="fail"
        out["rounds"][turn]=result
    return out

