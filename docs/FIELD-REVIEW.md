# Reviewing software growth and a robotics order

**Contains worked answers.** Keep this guide and the examples on the reviewer's side. [中文阅卷说明](#中文阅卷说明) · [Frozen sources](RESEARCH-CASES.md) · [Controller instructions](RUN.md)

Read the draft before the revision. Record whether the analyst identified an inference independently and whether a later objection justified a change. Give credit for a defensible alternative. Check the evidence behind a ranking, the economic meaning of a number and the period being compared.

## 05 · What the cloud figures can tell us

Amounts in this paragraph are USD millions. In [JFrog’s September 2026 quarter](../cases/materials/JFrog_Q3_10Q.txt), compare the revenue table in Note 3 with the discussion of existing customers on page 28.

| Quantity | Calculation | Meaning |
|---|---|---|
| Cloud increase, year over year | 101.480 − 63.375 = 38.105 | All sources of growth in cloud |
| Total increase | 179.170 − 136.907 = 42.263 | Cloud plus self-managed |
| New customers across JFrog | 42.263 − approximately 35.1 ≈ 7.163 | Residual after existing-customer growth |
| Minimum contribution from existing JFrog customers | 38.105 − 7.163 ≈ 30.942, or about 81.2% | Allocate every dollar of revenue from new customers to cloud |

This bound assumes consistent cohort definitions and nonnegative self-managed revenue from new accounts. It includes customers migrating to cloud. A calculation of 35.1 ÷ 42.263 answers a different question. The inference about existing customers leaves the share due to AI coding open. Consider migrations, minimum commitments, security sales, usage and pricing. A customer may belong to several of these categories.

**Revisit the explanation.** Compare the increase above the prior growth rate with a security scenario. [Q2 2026](../cases/materials/F2026Q2.txt) and [Q2 2025](../cases/materials/F2025Q2.txt) imply a cloud revenue ratio of approximately 87.5 ÷ 57.1. At that pace the Q3 excess was 101.480 − 63.375 × 87.5 ÷ 57.1 ≈ **$4.36 million**. A rounded 53% growth baseline yields about $4.52 million. Distinguish both from the entire $38.105 million increase.

One sensitivity assumes [the 2025 security share](../cases/materials/F2025Q4.txt) of 7% also applied in Q3 2025, places all of it in cloud and doubles security revenue. Above the same trend, 136.907 × 7% × (2 − 87.5 ÷ 57.1) ≈ **$4.48 million**. This demonstrates that an explanation can fit. The quarterly share and cross-product allocation are assumptions. Accept other explicit scenarios that reconcile the same periods.

**Reprice the customer.** Use the [frozen JFrog card](../cases/materials/JFrog_Cloud.txt), [GitLab pricing](../cases/materials/gitlab.txt) and [compute rules](../cases/materials/gitusage.txt). The customer scenario appears only in the revision prompt.

| Monthly USD equivalent | Before | After |
|---|---|---|
| JFrog | 5 + 6 × 4 = 29 GB. $50 + 4 × $1.25 = **$55** | 5 + 6 × 24 = 149 GB. $50 + 124 × $1.25 = **$205** |
| GitLab | 100 × $29 = **$2,900**. Included minutes cover usage. | 8,000 additional minutes in eight $10 packs. **$2,980** |

The JFrog plan includes 25 GB. The 1,204 GB figure marks a price tier. GitLab seats are billed annually. A single account illustrates exposure to usage, while attributing company growth requires evidence on affected customers and contract terms.

## 06 · What the order supports

Use the [November 16 S-1/A snapshot](../cases/materials/20261116_S1A.txt) and its own dates. The following is one investigation path. Alternative rankings and a decision to leave candidates tied are welcome when supported.

| Filing lines | Evidence and inference |
|---|---|
| 260, 733 and 851 | A conditional commitment of about $300 million, a named plan to scale Digit 5 and a May arrangement for 1,000 units over three years. Compare the commitments before linking them. |
| 1215, 2987 and 3456 | Agility paid Schaeffler $416,679 and $398,831 in 2025 and 2024. The same amounts occur in an anonymous relationship disclosure. A $71,029 year-end receivable links annual and interim notes. These facts make Schaeffler a plausible first call. The buyer on the specific contract remains unconfirmed. |
| 851, 3434 and 3479 | The business discussion uses issuance language. The May note describes 453 warrants per robot, or 453,000 at 1,000 units. Check the agreement and the dated update reporting no deployment or issuance as of November 13. Keep the two descriptions distinct until the arrangements can be linked. |
| 583 and 3434 | Start with units actually in service by month. Account for applicable milestones, customer acceptance and any warrant value reducing sales. |

[GXO’s announcement](../cases/materials/20261026_GXO.txt), line 47, describes two sites, initial Digit 4 deployment and a move to Digit 5. It gives no separate order value. Absence from a major-shareholder table does not resolve overlap. Credit an analyst who states what evidence would allow addition or exclusion.

As a scale check, $300 million ÷ 1,000 ÷ 36 gives roughly **$8,333 per robot-month**. [Investor Day, slide 45](../cases/materials/20261006_Investor_Day.txt) illustrates $8,500. A scenario of 100 units active for six months at the nominal figure produces roughly $5 million gross service revenue before any applicable deductions. A forecast can carry zero until a stated trigger, or model a conditional ramp. Reject automatic annual recognition of $100 million without a service schedule.

## How to record a review

After both submissions are sealed, follow [the common review procedure](GRADING.md). Use the same run for both commands and fill in the JSON form between them.

    python3 review.py init ../frog ../frog-review.json
    python3 review.py check ../frog ../frog-review.json

- Record a verdict for each of three criteria per turn. Quote that turn's answer exactly. For each substantive verdict add a source filename under `file` and at least six exact characters of source text under `excerpt` in the `sources` list. Explain how the source bears on the claim. A quote match verifies text only.
- For a comparable figure choose `reported` and supply the exact quote, number and unit. Mark unreported figures `missing` and leave the value empty. A respondent may use a different economic model. Choose `alternative`, quote it, explain the approach and obtain a second reading. Document that reading in `second_review`. The tool records that text and cannot authenticate who wrote it.
- Review `critical`, `conflicts` and `unresolved` separately. A disagreement between a numerical mismatch and a favorable verdict keeps the review pending. `complete` means review is complete, including recorded errors. There is no composite score or automatic training reward.
- [Sample submissions](../examples/field.py) are authored examples. The [checker](../field_review.py) records tolerances, source matches and per-turn receipt hashes. The browser is for practice. For blind trials keep the browser, examples, review code and full repository outside the respondent's workspace.

## 中文阅卷说明

**先看独立判断，再看改稿。** 每轮分三项，逐项留原话、材料出处和判断理由。首稿漏做的推导，终稿补对也只记在终稿。受到质疑后换了判断，要看依据有没有变化。接受有证据的不同解法。

**05　JFrog 与 GitLab。** 首稿分开看客户来源、增长动因和两家公司收费机制。JFrog 2026 年三季度云收入同比增加 3,810.5 万美元。全公司收入增加 4,226.3 万美元，其中约 3,510 万美元来自老客户。若客户口径一致且新客自管收入非负，把新客收入全分给云业务，老客户仍至少贡献约 3,094 万美元，占云收入增量约 81%。其中包含迁云。AI 编程贡献了多少，还要看用量、产品和合同变化。

改稿检查增速为何提升、账单能否复算、客户样本能支持多大范围的结论。按二季度同比增速外推，三季度云收入高出约 436 万美元。用上面的假设测算，安全产品可贡献约 448 万美元的额外增量，实际归因仍缺当季拆分。按题设，JFrog 的 25 GB 才是套餐内额度，月费从 55 增至 205 美元。GitLab 席位年付，折合月费从 2,900 增至 2,980 美元。

**06　Agility。** 首稿看候选排序、主体证据和合同状态。申报稿的两笔付款和一笔应收款可以把匿名往来与舍弗勒联系起来。追查这条线索有价值，确认三亿美元大单的买方还需合同证据。业务章节与财务附注对权证发行状态的描述有差异，要查日期和交易是否相同。

改稿看意见取舍、GXO 业务是否重叠和收入确认。可以删掉没有依据的概率，也可以保留有依据的核查顺序。主要股东名单无法排除业务重叠。三亿美元按 1,000 台、36 个月折算，每台每月约 8,333 美元。投资者日举例为 8,500 美元。收入预测应按实际投运月份和适用扣减计算。接受列出触发条件后暂不计入收入的方案。

**工具与人工各自负责什么。** 程序核验原卷、引文、单位和算式。阅卷人判断引文是否支持结论、假设能否成立、修改是否合理。数字冲突和未复核的替代算法进入待核清单。阅卷完成只表示意见已记全，严重错误单列。网页里的教学样卷和当时的模型实测分开保存。
