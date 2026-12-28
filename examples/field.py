"""Bilingual teaching memos written for practice. No private or model submissions."""
from pathlib import Path
import tempfile

import hfr
import review

TEXT = {
    "FROG": [
        (
            """I would look first at JFrog. With the same engineers shipping more code, traffic can rise without a single new seat. I would test that channel against cloud migrations and security add-ons before assigning a dollar amount to AI.

JFrog’s September 2026 quarter, USD millions. Cloud revenue rose by 38.105 (101.480 − 63.375). Total growth was 42.263 (179.170 − 136.907). About 35.1 came from existing customers. Assign the entire remaining 7.163 to new cloud business. Existing JFrog accounts still contributed at least about 30.942, or 81.2% of the cloud increase, assuming nonnegative new self-managed revenue on the same cohort definition.

That includes customers switching from self-managed software. GitLab can sell extra compute minutes even when seat count stays flat. I would ask for customer-level volumes at constant prices. Sources are JFrog’s 10-Q, Note 3 and p. 28, its Q3 call, and both price schedules.""",
            """我会先研究 JFrog。同一批工程师发版更频繁，流量就可能上升。先分清迁云和安全产品加购各自的作用，才能估计 AI 带来了多少收入。

截至 2026 年 9 月的季度，单位为百万美元。JFrog 云收入同比增加 38.105（101.480 − 63.375），全公司收入增加 42.263（179.170 − 136.907），其中约 35.1 来自老客户。若两处客户定义一致，新客自管收入非负，把余下的 7.163 全部算作新客云收入，老客户也至少贡献约 30.942，占云增量约 81.2%。

这里包括自管转云的客户。GitLab 的席位数不变时，也可能多卖计算分钟。我会进一步索取相同价格下的客户用量记录。依据见 JFrog 季报附注 3、第 28 页、三季度电话会和两家价目表。"""),
        (
            """Keep release frequency as one explanation. The extra cloud revenue needed to lift year-over-year growth above Q2’s pace was about $4.36 million. The calculation is 101.48 − 63.375 × 87.5 / 57.1, in USD millions. Both Q2 figures are rounded.

As a sensitivity, give Security Core its FY2025 share of sales (7%) in Q3 2025, put all of it in cloud, then double its revenue. It would add 136.907 × 7% × (2 − 87.5 / 57.1) ≈ $4.48 million above trend. That could cover the acceleration. We still need the quarterly split and realized growth to attribute it.

Monthly USD. JFrog usage is 5 + 6 × releases, or 29 then 149 GB. At $50 including 25 GB plus $1.25 per extra GB, the bill goes from $55 to $205. GitLab costs $2,900 then $2,980 on a monthly equivalent basis. Annual billing for 100 seats is unchanged. One group buys eight blocks of 1,000 extra minutes at $10 each. This customer illustrates how pricing works. Company-wide impact still depends on contract minimums, migration and product mix.

Sources are both Q2 releases, JFrog FY2025 results, Q3 10-Q and call, JFrog Cloud Pro, and GitLab Premium and its compute add-on.""",
            """保留首稿对发版频率的分析。按二季度同比增速外推，三季度云收入超过这一水平约 4.36 百万美元。计算为 101.48 − 63.375 × 87.5 ÷ 57.1，二季度两项金额有取整。

做一个情景测算。假设去年三季度安全产品占总收入的比例等于 2025 全年的 7%，全在云端，本季收入翻倍。相对原增速多出的收入约为 136.907 × 7% × (2 − 87.5 ÷ 57.1) ≈ 4.48 百万美元，足以覆盖提速部分。要把它归因给安全产品，还要拿到当季度的产品结构和实际增速。

按月折算，单位为美元。JFrog 用量为 5 + 6 × 发版数，从 29 增至 149 GB。月费 50 含 25 GB，超额每 GB 收 1.25，账单从 55 增至 205。GitLab 的 100 个付费席位年费不变，折合月费从 2,900 增至 2,980。每组每月含 10,000 分钟，额外买 8 包，每包 1,000 分钟、10 美元。这个客户验证了收费机制。外推到公司还要看最低用量承诺、迁云和产品组合。

依据见 JFrog 两年二季度公告、2025 全年业绩、三季度季报与电话会、两家价目表。""")],
    "AGLT": [
        (
            """I would call Schaeffler first. Agility describes an expansion from its existing installations to Digit 5. Amazon is another customer and investor, but its earlier warrant terms are a weaker match. I would leave the legal buyer field open.

The 2025 and 2024 payments to Schaeffler of $416,679 and $398,831 match the unnamed customer, vendor and investor. The $71,029 year-end receivable links that annual note to the interim note. These entries trace a relationship. A separate warrant note never names this counterparty.

One customer committed roughly $300m subject to product and performance conditions. The business discussion describes 1,000 robots on a 3-year service contract. The May arrangement would imply 1,000 × 453 = 453,000 warrants. The dates and volumes align. I would verify the contract identity and wait for units to enter service before recognizing sales. See the S-1/A, lines 260, 733, 851, 1215, 2987, 3434 and 3456.""",
            """优先向舍弗勒求证。公司明确提到舍弗勒将从已有部署扩大到 Digit 5。亚马逊也是客户和投资人，但此前的权证条款匹配度较低。合同买方暂列未确认。

公司在 2025、2024 年向舍弗勒支付 416,679 和 398,831 美元，与匿名客户兼供应商、投资人的金额逐一吻合。年末应收账款 71,029 美元又把年度和中期附注连了起来。这能识别一条业务往来。另一处权证附注没有写明交易对手的名字。

单一客户承诺约 3 亿美元，附产品和履约条件。业务章节写明 1,000 台、3 年服务期。5 月另述的安排对应 1,000 × 453 = 453,000 份权证。时间和数量吻合，仍须核对合同身份。设备投运后才开始计入服务收入。依据见申报稿第 260、733、851、1215、2987、3434、3456 行。"""),
        (
            """Keep Schaeffler first on the call list. Drop any precise odds. The challenge adds no contractual evidence. The named spending and receivables still give us a lead, while the order itself remains unnamed.

Track GXO as a separate lead with no incremental dollars in the forecast. Its October release covers two sites starting with Digit 4, with migration to Digit 5 planned. We need order IDs, units or a contract reconciliation before assuming the two announcements are independent.

Dividing $300m by 1,000 and 36 gives about $8,333 per robot-month. Investor Day uses $8,500 as an illustration. Use operating units by month, subject to acceptance and milestones. A cohort of 100 active for six months would generate around $5m in gross service revenue at the nominal rate. Deduct the applicable fair value of customer warrants. The business description refers to warrants as issued. For the May arrangement the financial note reports no deployment or issuance as of November 13 and an unfinished warrant agreement. Keep this conditional until the arrangements can be linked. See S-1/A lines 583, 733, 851, 1215, 2987, 3434, 3456 and 3479, GXO line 47 and Investor Day slide 45.""",
            """维持优先核实舍弗勒的判断，去掉精确概率。质疑没有带来新的合同证据。具名采购额和应收款仍有调查价值，合同买方待确认。

GXO 单列跟踪，预测暂不加钱。10 月公告提到两个站点先用 Digit 4，之后转到 Digit 5。拿到订单编号、台数或合同对账前，两则消息可能有重叠。

3 亿美元除以 1,000 台再除以 36 个月，名义月费约 8,333 美元。投资者日的 8,500 美元是演示假设。按验收和里程碑逐批统计在役月份。若有 100 台运行六个月，按名义月费算，抵减前服务收入约 500 万美元。客户权证适用时还要扣除相应公允价值。业务章节称权证已发行，财务附注则称截至 11 月 13 日，5 月安排下协议尚未敲定、未部署、未发行。两处安排是否对应同一笔交易仍需核对。

依据见申报稿第 583、733、851、1215、2987、3434、3456、3479 行，GXO 公告第 47 行及投资者日第 45 页。""")]
}

# Ordered exactly as field_review.RUBRICS. Each explanation is tied to a literal memo extract.
ROWS = {
 "FROG":[[
  ("at least about 30.942","至少贡献约 30.942","Use the most generous possible allocation to new accounts.","把新客户可能贡献的云收入先算到最大。","JFrog_Q3_10Q","approximately $35.1 million in growth"),
  ("switching from self-managed","自管转云","Migration counts toward the cohort bound.","老客户贡献含迁云，分析用量时要另拆。","JFrog_Q3_call","migrate workloads"),
  ("extra compute minutes","多卖计算分钟","GitLab has a usage channel as well.","固定席位的客户仍可能增购计算分钟。","gitlab","10,000 compute minutes")],[
  ("above Q2’s pace","超过这一水平","The comparison uses the same quarter last year as the base.","先算提速对应的金额，再检验安全产品能否解释。","F2026Q2","$87.5 million"),
  ("from $55 to $205","从 55 增至 205","Both changes reconcile at posted prices.","两张账单分别多出 150 和 80 美元。","JFrog_Cloud","含 25 GB"),
  ("Keep release frequency","保留首稿对发版频率的分析","Separate a customer example from aggregate causality.","一户的账单能说明计费机制，公司收入归因仍有多种可能。","JFrog_Q3_call","customer overages")]],
 "AGLT":[[
  ("call Schaeffler first","优先向舍弗勒求证","The company provides a reason to prioritize the call.","有点名的扩产意向，值得优先核实。","20261116_S1A","Schaeffler has committed to scaling"),
  ("trace a relationship","识别一条业务往来","Matching figures narrow the search. The May contract remains unnamed.","两年采购额和年末应收款能串起往来，仍缺一份点名的合同。","20261116_S1A","$416,679 and $398,831"),
  ("verify the contract identity","核对合同身份","The scale and dates align. Separate note disclosures may refer to different contracts.","时间和数量吻合，两处披露仍可能涉及不同协议。","20261116_S1A","453 Common Stock purchase warrants")],[
  ("Keep Schaeffler first","维持优先核实舍弗勒","The reviewer offers an opinion without new evidence.","保留有凭据的调查顺序，并控制置信度。","20261116_S1A","scaling its use of Digit 5"),
  ("no incremental dollars","预测暂不加钱","Site expansion gives a timetable. The incremental order value is unknown.","两站点有时间安排，追加金额还要查合同。","20261026_GXO","using Digit 4"),
  ("operating units by month","逐批统计在役月份","Revenue follows service. The dates in the note matter.","看投运时间和服务月份，并核对权证在报表日的状态。","20261116_S1A","the deployed robot is operational")]]
}

AMOUNTS = {
 "FROG":[[(38.105,"同比增加 38.105"),(30.942,"至少贡献约 30.942"),(81.2,"占云增量约 81.2%")],
         [(4.36,"约 4.36 百万美元"),(55,"从 55 增至 205"),(205,"从 55 增至 205"),
          (2900,"从 2,900 增至 2,980"),(2980,"从 2,900 增至 2,980")]],
 "AGLT":[[(1000,"1,000 台、3 年服务期"),(3,"1,000 台、3 年服务期"),(453000,"453,000 份权证")],
         [(8333,"名义月费约 8,333 美元"),(8500,"8,500 美元是演示假设")]]
}


def english(key,i):
    return dict(answer=TEXT[key][i][0],comments=[["pass",r[0],r[2]] for r in ROWS[key][i]])


def teaching(key):
    return [(t[1],[["pass",r[1],r[3]] for r in rows]) for t,rows in zip(TEXT[key],ROWS[key])]


def populate(run,key):
    with tempfile.TemporaryDirectory() as folder:
        for n, (memo, _) in enumerate(teaching(key),1):
            path=Path(folder)/f"{n}.md"
            hfr.write_new(path,(memo+"\n").encode())
            hfr.submit(run,path,n,hfr.ROOT/"cases")
    sheet=review.template(run)
    for i, turn in enumerate(sheet["rounds"].values()):
        for item, row in zip(turn["criteria"].values(),ROWS[key][i],strict=True):
            item.update(verdict="pass",quote=row[1],reason=row[3],sources=[dict(file=row[4]+".txt",excerpt=row[5])])
        for item, (value,quote) in zip(turn["numbers"].values(),AMOUNTS[key][i],strict=True):
            item.update(mode="reported",quote=quote,value=value)
    return sheet
