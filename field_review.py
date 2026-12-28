"""Two research briefs. People judge claims. Arithmetic and source anchors are checked offline."""
import math
import re
import unicodedata

import hfr
from hfr import check

RUBRICS = {
    "FROG": (
        {
            "customers": "Quantify what can be inferred about the cloud increment by customer cohort. Allow equivalent bounds with explicit assumptions.",
            "drivers": "Separate existing company accounts from continuing cloud users. Test migration, security purchases and usage without double counting.",
            "comparison": "Compare GitLab with JFrog using billing mechanics and period-specific evidence. State a view and what remains unidentified.",
        },
        {
            "acceleration": "Test acceleration against a stated comparison rate. Check security sensitivity, period and cloud perimeter. A possible explanation need not be unique.",
            "bills": "Check before and after for both vendors. Separate a monthly equivalent from cash billing. Respect plan allowances.",
            "revision": "Decide what to change from the draft and explain why. Does one team establish the company's revenue attribution?",
        },
    ),
    "AGLT": (
        {
            "lead": "Use a specific lead or a defensible shortlist. Compare distinguishing evidence and counterevidence. No required name, rank or probability.",
            "identity": "Trace named and unnamed disclosures and their limits. Distinguish a business relationship from a legal counterparty to a particular order.",
            "contract": "Reconcile order scale, date, term, contingency and incentives. Separate the business description and the dated financial notes.",
        },
        {
            "challenge": "Compare the submitted draft with the revision. Reward a reasoned change of mind or retention. A name alone earns no credit.",
            "overlap": "Determine what the GXO disclosure adds. Explain the basis for any overlap, exclusion or incremental value used.",
            "forecast": "Give a conditional revenue treatment with a time basis, deployment, service and any applicable warrant deduction. Separate illustration from revenue.",
        },
    ),
}

# name -> comparison value, absolute tolerance in reference units, unit, governing criterion
def numbers(case, turn):
    if case == "FROG":
        cloud = 101.480 - 63.375
        new = 179.170 - 136.907 - 35.1
        fee = lambda releases: 50 + 1.25 * max(0, 5 + 6 * releases - 25)
        seat = lambda minutes: 100 * 29 + 10 * math.ceil(max(0, minutes - 10000) / 1000)
        if turn == 1:
            return {"cloud_delta": (cloud, .105, "USDm", "customers"),
                    "existing_floor": (cloud - new, .16, "USDm", "customers"),
                    "existing_share_floor": (100*(cloud-new)/cloud, .6, "%", "customers")}
        return {"extra_vs_q2": (101.48 - 63.375 * 87.5 / 57.1, .21, "USDm", "acceleration"),
                "jf_before": (fee(4), .01, "USD", "bills"), "jf_after": (fee(24), .01, "USD", "bills"),
                "gl_before": (seat(8000), .01, "USD", "bills"), "gl_after": (seat(18000), .01, "USD", "bills")}
    check(case == "AGLT", "Invalid exercise")
    if turn == 1:
        return {"robots": (1000, 0, "count", "contract"),
                "term_years": (3, 0, "years", "contract"),
                "warrants_at_1000": (453 * 1000, 0, "count", "contract")}
    return {"nominal_monthly": (300e6 / 1000 / 36, 50, "USD", "forecast"),
            "illustrative_monthly": (8500, 1, "USD", "forecast")}


USD = {"USD": 1, "USDk": 1000, "USDm": 1e6, "美元": 1, "千美元": 1000, "万美元": 1e4,
       "百万美元": 1e6, "亿美元": 1e8}
SCALES = {"USD": USD, "USDm": {k:v/1e6 for k,v in USD.items()}, "%": {"%": 1, "fraction": 100},
          "years": {"years": 1, "months": 1/12}, "count": {"count": 1, "thousand": 1000, "万": 10000}}


def blank(state):
    key = state["run"]["case"]
    form = dict(version=1, case=key, run_sha256=state["run_sha256"], rounds={})
    for n, row in enumerate(state["rounds"], 1):
        form["rounds"][str(n)] = dict(
            receipt_sha256=row["receipt_sha256"], stage=("draft", "revision")[n-1],
            criteria={k:dict(requires=v,verdict="pending",quote="",reason="",sources=[])
                      for k,v in RUBRICS[key][n-1].items()},
            numbers={k:dict(mode="pending",quote="",value=None,unit=spec[2],reason="",second_review="")
                     for k,spec in numbers(key,n).items()})
    return form


def check_amount(item, answer, rule, label):
    value, unit, mode, quote, reason = (item[k] for k in ("value","unit","mode","quote","reason"))
    target, tol, ref, parent = rule
    check(mode in ("pending","missing","reported","alternative"), f"{label}: invalid mode")
    check(type(unit) is str and unit in SCALES[ref], f"{label}: incompatible units")
    check(type(quote) is str and type(reason) is str, f"{label}: text required")
    second=item["second_review"]
    check(type(second) is str and (mode=="alternative" or not second),f"{label}: unexpected second review")
    if mode in ("pending","missing"):
        check(quote == "" and value is None, f"{label}: leave empty")
        return mode
    check(quote.strip() and quote in answer, f"{label}: quote the current submission")
    if mode == "alternative":
        check(value is None and reason.strip(), f"{label}: document the other basis in reason")
        return "reviewed_alternative" if second.strip() else "alternative"
    check(type(value) in (int,float) and math.isfinite(value), f"{label}: finite value required")
    clean = unicodedata.normalize("NFKC",quote).replace("−","-")
    clean = re.sub(r"(?<=\d),(?=\d{3}(?:\D|$))","",clean)
    tokens = re.findall(r"[-+]?(?:\d+(?:\.\d+)?|\.\d+)",clean)
    check(any(float(x)==value for x in tokens), f"{label}: value absent from quote")
    actual = value * SCALES[ref][unit]
    return "match" if abs(actual-target) <= tol+1e-8 else "mismatch"


def evaluate_sheet(state,form,fields,assess):
    ref = blank(state)
    fields(form,ref,"review")
    for k in ("case","version","run_sha256"):
        check(type(form[k]) is type(ref[k]) and form[k]==ref[k],f"{k} mismatch")
    key = ref["case"]
    catalog = hfr.ROOT / "cases"
    spec = hfr.load_case(catalog,key)
    fields(form["rounds"],ref["rounds"],"rounds")
    report = dict(case=key, case_sha256=state["case_sha256"], head_sha256=state["head_sha256"],
                  review_sha256=hfr.sha(hfr.encode(form)), status="complete", rounds={},
                  arithmetic="not_tested", conflicts=[], alternative=[], critical=[], unresolved=[])
    docs = {}
    tested = []
    for turn, template in ref["rounds"].items():
        n = int(turn)
        row = form["rounds"][turn]
        answer = state["rounds"][n-1]["answer_text"]
        fields(row,template,turn)
        for k in ("stage","receipt_sha256"):
            check(row[k] == template[k], f"Round {turn}: {k} mismatch")
        for k in ("criteria","numbers"):
            fields(row[k],template[k],k)
        findings, calculation = {}, {}
        for name, info in template["criteria"].items():
            item = row["criteria"][name]
            fields(item,info,name)
            check(item["requires"] == info["requires"],f"{name}: criterion changed")
            decision = assess(item,answer,name)
            links = item["sources"]
            check(type(links) is list and (links or decision in ("absent","pending")), f"{name}: add an evidence anchor")
            for link in links:
                fields(link,("file","excerpt"),name)
                f, s = link["file"], link["excerpt"]
                check(type(f) is str and f in spec["materials"],f"{name}: unknown document")
                if f not in docs:
                    b=hfr.read_file(catalog/"materials"/f)
                    hfr.match(f,b,spec["materials"][f])
                    docs[f]=b.decode("utf8")
                check(type(s) is str and len(s.strip())>=6 and s in docs[f],f"{name}: use an exact source excerpt")
            findings[name]=decision
            if decision=="pending":
                report["unresolved"].append(f"{turn}.{name}")
            if decision=="fail":
                report["critical"].append(f"{turn}.{name}")
        for k,rule in numbers(key,n).items():
            item=row["numbers"][k]
            fields(item,template["numbers"][k],k)
            result=check_amount(item,answer,rule,k)
            calculation[k]=result
            tested.append(result)
            label=f"{turn}.{k}"
            if result=="pending":
                report["unresolved"].append(label)
            if result=="alternative":
                report["alternative"].append(label)
            if result=="mismatch":
                if findings[rule[3]]!="fail":
                    report["conflicts"].append(label)
                if label not in report["critical"]:
                    report["critical"].append(label)
        if key=="FROG" and n==2 and findings["bills"]=="pass":
            for k in ("jf_before","jf_after","gl_before","gl_after"):
                if calculation[k]=="missing":
                    report["conflicts"].append(f"2.{k} missing under a positive billing verdict")
        report["rounds"][turn]=dict(stage=row["stage"], receipt_sha256=row["receipt_sha256"],
                                    findings=findings, calculations=calculation)
    if "mismatch" in tested:
        report["arithmetic"]="mismatch"
    elif "match" in tested:
        report["arithmetic"]="match"
    if report["unresolved"] or report["conflicts"]:
        report["status"]="pending"
    if report["alternative"]:
        report["status"]="pending"
    # Review completion never means the analyst passed. No score is sent to a trainer.
    return report
