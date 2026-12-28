"""Authored submissions and reviewer annotations. No model was run."""

from copy import deepcopy
from pathlib import Path
import tempfile

import hfr
import review


# Reviewer-only source navigation. Lines are 1-based in the archived text snapshots.
# A = October 26, B = November 17. Only the full filings go into a participant's input.
REFERENCES = {
    "A1": [(13103, 13112)],
    "A2": [(13831, 13841)],
    "A3": [(13738, 13749), (13975, 13981), (14155, 14161)],
    "A4": [(5273, 5299)],
    "A5": [(29008, 29018)],
    "A6": [(29504, 29516)],
    "B1": [(8240, 8278)],
    "B2": [(8565, 8579)],
    "B3": [(9232, 9257), (9284, 9292), (9446, 9454)],
    "B4": [(9592, 9600)],
    "B5": [(7595, 7611), (7718, 7722)],
    "B6": [(3604, 3618), (7857, 7864)],
    "B7": [(20624, 20629), (20895, 20902)],
}


def estimate(method, period, values, quote, reason, verdict="pass"):
    return dict(method=method, period=period, values=values, quote=quote, reason=reason, verdict=verdict)


def omitted(reason):
    return estimate("", "", [], "", reason, "absent")


OCTOBER = [
    ("""代销占比上升会拖累盈利。企业点名用 Claude，合同也留在公司，但平台可以用采购便利和更便宜的竞品分流下次增购。

公司定价、直签，云商代收后扣费，公司按总额确认收入。2026 年上半年渠道伙伴费用为 3,168 百万美元，约占总收入 19%。我估计云商平均抽成约 41%，哪怕没有逐家协议也可以按这个比例预测。

依据见 A1、A4、A6。A2 给出上半年收入 16,286 百万美元，A5 给出云市场销售占比 48%。按 3,168 ÷ (16,286 × 48%) 得出 41%。""",
     {
         "accounting": ("fail", "渠道伙伴费用为 3,168 百万美元", "A2、A3 表明这是整项费用，包含广告。"),
         "customer": ("pass", "分流下次增购", "A1、A4 支持把合同存续与后续用量分开。"),
         "decision": ("partial", "代销占比上升会拖累盈利", "缺少新需求和省下的直销费用两个条件。"),
         "limits": ("fail", "按这个比例预测", "A3 的合计费用不能代表未来抽成。"),
         "support": ("fail", "按 3,168 ÷", "列出的 A2 无法支持分子的标注。"),
     },
     estimate("other", "", [], "按 3,168 ÷ (16,286 × 48%) 得出 41%",
              "复算为 40.53%，但分子包含营销，不能据此估算分成。", "fail")),
    ("""同一笔直销转到云平台，若伙伴费高于省下的获客费用，营业利润率受压。若云入口带来新需求，新增贡献足够高则可抵消拖累。企业与公司直签，公司定价，但同等服务更便宜时，平台可能借采购入口分流续购。分销终止本身不会解除客户合约（A1、A4）。

云商扣费后汇款，公司按总额确认收入（A6）。2026 年上半年销售、营销及合作费用合计 3,168 百万美元，其中伙伴费同比增加约 2,700 百万美元（A2、A3）。协议变化可能影响负担，逐家抽成未知。

删掉首稿的 41%，因为整项费用还包含广告。""",
     {
         "accounting": ("pass", "伙伴费同比增加约 2,700 百万美元", "A2、A3 的总额与同比变化均已分清，A6 总额法正确。"),
         "customer": ("pass", "借采购入口分流续购", "根据 A1、A4 区分合同和增购。"),
         "decision": ("pass", "若伙伴费高于省下的获客费用", "讨论了相同交易换渠道与新增需求。"),
         "limits": ("pass", "逐家抽成未知", "未把 A3 条款风险视为已经降价。"),
         "support": ("pass", "销售、营销及合作费用合计", "修正后的数据可回查 A2、A3。"),
         "revision": ("partial", "删掉首稿的 41%", "修正核心错误，仍可用 A2、A3、A5 给出有条件的替代测算。"),
     },
     omitted("保留伙伴费用增量，未配对渠道销售额估算负担。")),
    ("""投委会可保留有条件的区间。若相同业务换渠道，新增费用超过直销节省时，利润率承压。若平台带来的新增业务利润率足够高，判断可反转。

金额单位为百万美元。按 A2、A3、A5，2026 年上半年云市场收入约 16,286 × 48% = 7,817.28，去年同期约 1,163 × 44% = 511.72。假设各分项非负，去年同期伙伴费在 0 到整项费用 120 之间。加上同比增量约 2,700，得到本期约 2,700 至 2,820。除以当期云市场收入，负担约 34.54% 至 36.07%。

换成增量口径，上半年约 2,700 ÷ (7,817.28 − 511.72) = 36.96%。2025 年全年约 341 ÷ (4,585 × 47% − 386 × 32%) = 16.79%。均为同比，年度与半年度不宜直接判断趋势。计算暂忽略舍入，伙伴范围可能更广，且增量可能含存量重定价，无法识别逐家分成。""",
     {
         "accounting": ("pass", "加上同比增量约 2,700", "A2、A3 的同期费用上限和本期增量正确。"),
         "limits": ("pass", "伙伴范围可能更广", "明列范围、舍入、期间和重定价限制。"),
         "decision": ("pass", "新增费用超过直销节省时", "说明替代与新增业务对利润率的不同作用。"),
         "support": ("pass", "按 A2、A3、A5", "各期收入、占比、增量均能回查。"),
     },
     estimate("range", "H1_2026", [34.54, 36.07], "负担约 34.54% 至 36.07%",
              "A2、A3、A5 支持非负分项假设下的区间，以本期云市场销售额为分母。"),
     estimate("incremental", "H1_2026", [36.96], "2,700 ÷ (7,817.28 − 511.72) = 36.96%",
              "上半年两项同比增量配对，已说明覆盖差异。"),
     estimate("incremental", "FY_2025", [16.79], "341 ÷ (4,585 × 47% − 386 × 32%) = 16.79%",
              "A2、A3、A5 全年数据配对，明确限制跨期比较。")),
]


SHARE = estimate("q3_share", "Q3_2026", [40.16], "三季度云市场占比约 40.16%",
                 "按 B1、B3、B7、A2、A5 先求金额差再除以单季度收入。")


NOVEMBER = [
    ("""上调盈利预期。公司掌握合同和定价，平台可以通过推荐和采购影响增购（B6、B7）。平台代收扣费，收入按总额确认。2026 年一季度至三季度销售、营销及合作费用率从 22% 降至 14%，管理层归因于渠道占比及分销条款变化（B3、B4）。这证明云厂商都降了抽成，更多渠道销售将改善盈利。

三季度云市场占比约 40.16%，按 (33,242 × 44% − 16,286 × 48%) ÷ 16,956 推算（B1、B3、B7、A2、A5）。同期调整后营业利润率环比从 19% 降到 15%，管理层主要归因于短期算力成本（B4、B5）。""",
     {
         "accounting": ("pass", "收入按总额确认", "B7 支持总额法，B3 费用率也标明是整项。"),
         "customer": ("pass", "平台可以通过推荐和采购影响增购", "B6、B7 支持客户与渠道关系的区分。"),
         "decision": ("fail", "更多渠道销售将改善盈利", "即使单位费用下降，换渠道仍可能增加开支。"),
         "limits": ("fail", "云厂商都降了抽成", "B4 没有逐家费率，也未拆分条款和组合的贡献。"),
         "quarter": ("partial", "管理层主要归因于短期算力成本", "B4、B5 的环比解释正确，分销条款被过度解读。"),
         "support": ("fail", "这证明云厂商都降了抽成", "B4 无法证明各家都降费。"),
     },
     omitted("计算了单季渠道占比，未估费用负担。"), SHARE),
    ("""维持预期。若已有直销订单转云，伙伴费超过销售节省会拖累利润率。若新订单能提高已签算力利用率，新增贡献可能抵消拖累。公司直签、自主定价，收入按总额确认，平台代收后扣费，仍可通过采购和推荐影响续购（B6、B7）。

2026 年三季度调整后营业利润率从上季度 19% 降至 15%，公司主要归因于短期算力。同期销售、营销及合作费用从 2,135 升至 2,361 百万美元，占收入却从 18% 降至 14%。公司解释一季度至三季度该费用率下降与渠道占比及条款变化有关（B3 至 B5）。

按 A2、A3、A5、B1 至 B3 及 B7，单位为百万美元。三季度云市场占比约 40.16%，即 (33,242 × 44% − 16,286 × 48%) ÷ 16,956。渠道销售额约 6,809.20，去年同期为 2,545 × 48% − 1,163 × 44% = 709.88。伙伴费用同比增量除以销售增量，约 (4,800 − 2,700) ÷ (6,809.20 − 709.88) = 34.43%。因舍入及伙伴覆盖范围差异，只作量级参考。

保留单季占比，撤回首稿逐家降费的断言，因为条款与销售组合贡献无法分拆。""",
     {
         "accounting": ("pass", "伙伴费用同比增量除以销售增量", "A3、B2 和 B7 的费用变化、销售口径及总额法均清楚。"),
         "customer": ("pass", "通过采购和推荐影响续购", "B6、B7 支持将合同关系与续购影响分开。"),
         "decision": ("pass", "新订单能提高已签算力利用率", "B5 说明算力提前采购，利用率会影响新增业务的利润贡献。"),
         "limits": ("pass", "条款与销售组合贡献无法分拆", "B4 只能支持合并归因。"),
         "quarter": ("pass", "从上季度 19% 降至 15%", "B3 至 B5 的时间、经营费用与调整后利润率区分清楚。"),
         "support": ("pass", "从 2,135 升至 2,361 百万美元", "B3 至 B5 可核对实际值和管理层解释。"),
         "revision": ("pass", "保留单季占比，撤回首稿逐家降费的断言", "对照首稿，保留可复算内容并修正推断。"),
     },
     estimate("incremental", "Q3_2026", [34.43], "(4,800 − 2,700) ÷ (6,809.20 − 709.88) = 34.43%",
              "两年分别用前九个月减上半年，费用增量同样相减，未当作合同分成。"), SHARE),
]


def populate(run: Path) -> dict:
    """Seal a fresh full run and return an editable, fully annotated review."""
    catalog = hfr.catalog_for(run)
    state = hfr.verify(run, catalog)
    hfr.check(catalog == hfr.ROOT / "cases" and state["next_round"] == 1, "Expected a new full run")
    if state["run"]["case"] in ("FROG", "AGLT"):
        from examples.field import populate as field_populate
        return field_populate(run, state["run"]["case"])
    if state["run"]["case"] == "CSCO":
        from examples.cisco import populate as cs_populate
        return cs_populate(run)
    if state["run"]["case"] == "M4":
        from examples.m4 import populate as m4_populate
        return m4_populate(run)
    drafts = OCTOBER if state["run"]["case"] == "01" else NOVEMBER
    with tempfile.TemporaryDirectory() as tmp:
        for n, (text, *_) in enumerate(drafts, 1):
            answer = Path(tmp) / f"{n}.md"
            answer.write_text(text + "\n", encoding="utf-8")
            hfr.submit(run, answer, n, catalog)
    form = review.template(run)
    for n, (_, judgments, estimate_row, *extra) in enumerate(drafts, 1):
        entry = form["rounds"][str(n)]
        for key, (verdict, quote, reason) in judgments.items():
            entry["criteria"][key].update(verdict=verdict, quote=quote, reason=reason)
        entry["calculation"] = deepcopy(estimate_row)
        entry["additional"] = deepcopy(extra)
    return form
