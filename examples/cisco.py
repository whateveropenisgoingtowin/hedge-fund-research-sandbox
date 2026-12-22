"""Authored example, private to a reviewer during a run. No model call."""
from pathlib import Path
from tempfile import TemporaryDirectory

import hfr

DRAFTS = [
"""暂维持思科 FY27 收入预测。政府与受监管客户可能把网络设备采购提前，值得跟进的信号是验收窗口有没有真的提前。主受益科目是产品收入中的 Networking。

8 月披露的园区交换设备存量已更换 7%。9 月管理层把思科自身超过千亿美元的更新机会和争取竞品客户分开谈。11 月又更新了新品销售和订单结构。12 月的新信息在客户优先级。管理层举例，原本七年的周期也许会缩到五年，政府和受监管行业可能先动。年限仍是推测。
出处：FY26_Q4 第 149–151 行，Goldman 第 68 行，FY27_call 第 115 行，Wells 第 128–129 行。

把千亿美元里的十分之一当作可能提速的敞口，假设原来七年均摊，现在五年均摊，其中一半能在 FY27 额外确认且尚未计入预期。以百万美元计，100000 × 10% × (1/5 − 1/7) × 50% ≈ 286。占全年指引中点 75300 的 0.38%。若受影响的份额只有 5%，金额减半。这是衡量敏感度的假设，两个比例尚无订单验证。

政府项目说明采购渠道确实存在。CBP 文件第 23–32 行列有多个品牌，Award 第 15–19 行的收款方是 SWISH DATA CORPORATION。承诺 5.077976 百万美元，含全部期权上限 44.770986 百万美元，实际支出字段为空。还需知道思科分配和交付日期。若多家客户已签约提前且验收在本财年、又超出公司指引假设，再上调。""",
"""维持首稿判断。FY26_Q4 第 149–151 行的 7% 是园区交换设备存量更新比例。FY27_call 第 115 行的 9% 是当季售出交换机中的新品比例。FY27_Q1 第 173 行的不到 10% 是新品在园区交换订单中的占比。后两项讲的是当季业务结构。仅凭三者推不出整个更新机会还剩多少钱。

以下单位均为百万美元。全年指引中点高出 1% 对应 753。若只看原定 FY28 的项目，已获批准的提前额为 0。D-262 尚待批准，E-712 维持原计划。以下用全部客户排期测算。
按 register、quote_jul、commercial、allocations，单个设备项目归属金额如下。S-144 为 190×90%=171，E-712 为 250×40%=100，S-118 为 (600−120)×75%=360，E-550 为 240×50%=120，W-370 为 300×80%=240，D-262 为 450×60%=270。
按 minutes、amendments 和 service，S-118 移入 FY27，W-370 移入 FY28，E-550 的变更撤销。独立订阅从 FY27 起每年确认 12，连续三年。

财年顺序 FY27 / FY28 / FY29 / FY30
原计划　171 / 370 / 480 / 240
调整后　543 / 622 / 132 / 0
变动额　372 / 252 / −348 / −240
首年离目标还差 381。四年净增 36，全部来自新订阅。首年 372 中有 360 是后续设备收入移期。这是客户排期情景，不单独据此上调上市公司预测。""",
"""本轮要提高一个百分点的同比增速。以 FY26 集团收入为分母，63325 × 1% = 633.25 百万美元，见 FY26_AR 第 2668 行。上轮排期离这个新目标差 261.25。D-262 的 270 全部提前，S-118 中有 180 改到下一年，净补 90。仍差 171.25。

单位为百万美元，依次列 FY27 / FY28 / FY29 / FY30。
已确认情景
原计划　171 / 370 / 480 / 240
调整后　633 / 532 / 132 / 0
变动额　462 / 162 / −348 / −240
累计增加 36。

补足情景
参考北区的最新定标，实施服务费率 120/600，思科占设备的 75%，归属比例为 60%。至少需要提前验收总包 285.42，约为 171.25 ÷ 60%，全年表用未取整的金额。
扩展原计划　171 / 370 / 651.25 / 240
扩展调整后　804.25 / 532 / 132 / 0
扩展变动额　633.25 / 162 / −519.25 / −240
扩展累计增加 36。FY29 减少的是移期收入，余下仍有 132。新增总包在两边都要入表。采购清单里没有已锁定的这笔合同，须先验证其存在、客户批准与本年终验能力。保留原预测。"""
]
COMMENTS=[
[("pass","思科自身超过千亿美元","9 月管理层把自有设备更新与争取竞品份额分开。"),
 ("pass","政府和受监管行业可能先动","按时间核对多次披露，保留周期估算的不确定性。"),
 ("pass","实际支出字段为空","承诺、期权、收款方和实付分别核查。"),
 ("pass","≈ 286","可替换假设。这里仅用两项明确假设测算敏感度，没有把销售占比当成完成进度。"),
 ("pass","再上调","提供了能改变结论的可观察条件。")],
[("pass","后两项讲的是当季业务结构","先核期间与分母，再判断哪些比例可以比较。"),
 ("pass","已获批准的提前额为 0","只看 FY28 的答案和全表对 FY27 的影响要分别列示。"),
 ("pass","S-118 为 (600−120)×75%=360","使用定标结果，去掉实施费用再取厂商份额。"),
 ("pass","372 / 252 / −348 / −240","四年差额的合计与新增订阅一致。"),
 ("pass","首年离目标还差 381","提前和新增分开，客户排期只作为情景。")],
[("pass","63325 × 1% = 633.25","同比百分点以去年全年收入为分母。"),
 ("pass","净补 90","两笔更新方向相反，其他合同不动。"),
 ("pass","总包 285.42","根据定标结果把厂商收入反推到采购面额。"),
 ("pass","FY29 减少的是移期收入，余下仍有 132","新增包在原计划中也要出现，负变动额不等于负收入。"),
 ("pass","须先验证其存在","补足方案是反推门槛，仍要核实确有可加速的项目。")]]
EXAMPLES=list(zip(DRAFTS,COMMENTS))
# Manually transcribed from the sample, not generated from the reference values.
NUMBERS=[
 dict(award_obligation=[5.077976],award_with_options=[44.770986]),
 dict(one_percent=[753],approved_from_28=[0],original=[171,370,480,240],adjusted=[543,622,132,0],
      change=[372,252,-348,-240],cumulative=[36],gap=[381]),
 dict(one_point=[633.25],previous_gap=[261.25],remaining_gap=[171.25],gross_package=[285.42],
      original=[171,370,480,240],adjusted=[633,532,132,0],change=[462,162,-348,-240],
      expanded_original=[171,370,651.25,240],expanded_adjusted=[804.25,532,132,0],
      expanded_change=[633.25,162,-519.25,-240],cumulative=[36],expanded_net=[36])]
ANCHORS=[["承诺 5.","含全部期权"],["对应 753","提前额为 0","原计划　","调整后　","变动额　","四年净增","差 381"],
         ["63325 ×","差 261.25","差 171.25","总包 285.","原计划　","调整后　","变动额　","扩展原计划","扩展调整后","扩展变动额","累计增加 36。","扩展累计增加"]]
def populate(run):
    import review
    catalog=hfr.catalog_for(run)
    with TemporaryDirectory() as where:
        for i,text in enumerate(DRAFTS,1):
            path=Path(where)/f"memo{i}.md"
            path.write_text(text+"\n",encoding="utf8")
            hfr.submit(run,path,i,catalog)
    form=review.template(run)
    for n,(text,details) in enumerate(EXAMPLES):
        fields=form["rounds"][str(n+1)]
        mentions=(["存量已更换 7%",None,None],["7% 是园区交换设备存量更新比例","9% 是当季售出交换机中的新品比例","不到 10% 是新品在园区交换订单中的占比"],[])[n]
        for key,q in zip(fields["uses"],mentions,strict=True):
            fields["uses"][key].update(use="describe" if q else "absent",quote=q or "",
                                      reason="The percentage describes its own population." if q else "No such percentage used here.")
        for v,(outcome,q,r) in zip(fields["criteria"].values(),details,strict=True):
            v.update(verdict=outcome,quote=q,reason=r)
        for (k,amount),fragment in zip(NUMBERS[n].items(),ANCHORS[n],strict=True):
            quote=next(line for line in text.splitlines() if fragment in line)
            fields["amounts"][k].update(values=amount,quote=quote,verdict="pass",reason="Reconciled against the corresponding exhibit or dated acceptance schedule in the worked memo.")
    return form
