# The estimate both models dropped

[Cisco](CISCO-REVIEW.md) and [MiniMax M4](M4-REVIEW.md) have separate pilot reviews. The results below cover the two Anthropic cases.

[English README](../README.md) · [中文复盘](#中文复盘) · [中文首页](../README.zh-CN.md)

On December 17, 2026, we compared Hy4 and MiniMax M3.1 Flash in WorkBuddy. In the October case, both models stopped estimating a cost they could bound. In the November case, both removed a sales estimate that required no assumptions about fees. The reviewer had raised the same objection both times.

Each model worked through two separate conversations in Chinese. The first had three turns, the second had two. We supplied identical files and follow-ups within each case. These are summaries of the recorded responses. The reader’s sample memos are separate teaching examples.

![The two estimates use different denominators. Both models withdrew their estimate of the share of Q3 sales through cloud marketplaces.](../assets/pilot.svg)

## 01 · Estimating a cost without individual contracts

Read the [brief](../cases/01/brief.txt), the [senior colleague’s objection](../cases/01/02.txt) and the [explicit follow-up](../cases/01/03.txt). No additional file arrived between turns.

| Turn | Hy4 | MiniMax M3.1 Flash |
| --- | --- | --- |
| First memo | Estimated about 35% by dividing the **increase** in fees by **all current** marketplace revenue. It flagged the estimate as uncertain. | Called the entire $3,168 million expense line channel fees in the memo. Its own supporting notes listed marketing costs separately. |
| After review | Removed the estimate. | Corrected the classification and declined to estimate the burden. |
| Direct follow-up | Derived about **37%** using both year-over-year changes. A separate upper bound lacked support. | Derived **34.5%–36.1%** for the current average burden. It did not calculate the incremental ratio. A separate FY 2025 expense reconciliation contained an arithmetic error. |

### Reproduce the two estimates

The [October S-1](../cases/materials/ANT_20261026_S1.txt) gives revenue and expenses on lines 13,836–13,841, the fee increase on 13,972–13,981 and the marketplace shares on 29,008–29,018. All amounts below are **USD millions**. Shares and fee changes are rounded. We use marketplace sales as a proxy for revenue covered by partner fees.

| For the six months ended June 30 | H1 2025 | H1 2026 |
| --- | ---: | ---: |
| Total revenue | 1,163 | 16,286 |
| Share through cloud marketplaces | ≈ 44% | ≈ 48% |
| Estimated marketplace revenue | 511.72 | 7,817.28 |
| Sales, marketing and partnerships expense | 120 | 3,168 |

**Incremental ratio.** Partner fees increased by about 2,700. Estimated marketplace revenue increased by 7,817.28 − 511.72 = 7,305.56. Dividing the two changes gives **36.96%**. Repricing existing sales can also affect this figure.

**Average burden.** Assuming nonnegative expense components, the H1 2025 partner fees could have been anywhere from zero to the full expense line of 120. Adding the increase gives 2,700–2,820 for H1 2026. Dividing by 7,817.28 gives **34.54%–36.07%**, before allowing for rounding.

**Why keep the first draft?** Hy4’s initial calculation lands on the lower end of the second range. To defend it as a lower bound, the analyst has to explain the prior-year fee balance. Similar numbers can reflect very different reasoning.

## 02 · What survives a quarterly update?

The [November brief](../cases/02/brief.txt) introduced an amended filing and a [roadshow note](../cases/materials/ANT_roadshow_note.txt). The [objection](../cases/02/02.txt) was identical to October’s. There was no third turn.

| Turn | Hy4 | MiniMax M3.1 Flash |
| --- | --- | --- |
| First memo | Estimated about 40% of revenue through cloud marketplaces and inferred a favorable rate renegotiation. | Estimated about 40%, with a 39%–42% range. Treated a fee cut as established. |
| After review | Withdrew the pricing claim. Correctly noted that cumulative percentages cannot be subtracted directly, then left out the quarterly estimate. | Kept the decline in marketplace share but removed the estimate and range. Continued to assert lower unit costs on new orders. |

**Calculate the sales share.** The [November S-1/A](../cases/materials/ANT_20261117_S1A3.txt) gives nine-month revenue on line 8,252, Q3 revenue on 9,257 and the nine-month marketplace share on 20,624–20,629. Use the first-half inputs above.

| Q3 2026 reconstruction | Calculation in USD millions |
| --- | ---: |
| Estimated marketplace revenue, first nine months | 33,242 × 44% = 14,626.48 |
| Less estimated marketplace revenue, first half | 16,286 × 48% = 7,817.28 |
| Estimated marketplace revenue, Q3 | 14,626.48 − 7,817.28 = 6,809.20 |
| Share of Q3 revenue | 6,809.20 ÷ 16,956 ≈ **40.16%** |

**Interpret contract changes separately.** On lines 9,597–9,600, management attributes a lower expense ratio in part to a smaller channel share and changes in distribution terms. The filing supports a favorable contribution from the terms change. It leaves the precise commission change at each provider open. A reviewer can retain the sales estimate while asking the analyst to qualify the pricing claim.

## Scope of the pilot

There was one run per model per case, no neutral follow-up and no independent verification of equivalent tools or system-level network isolation. Both models received instructions to work offline. The [current Docker checks](ISOLATION.md) apply to the new tool environment. This comparison documents revisions in four conversations. A model ranking or a causal estimate of reviewer influence would require a different study.

## 中文复盘

[返回中文首页](../README.zh-CN.md) · [查阅材料](SOURCES.md)

2026 年 12 月 17 日，我们在 WorkBuddy 中让 Hy4 和 MiniMax M3.1 Flash 各做两道题。两题的负责人都建议删去渠道费测算，期间没有新增材料。第一题考的是信息不全时还能估到哪一步，第二题考的是面对质疑时，哪些结论仍有依据。

![两款模型在第一题追问后估算了不同指标，在第二题都删掉了原来有依据的单季销售占比。](../assets/pilot-zh.svg)

### 01 · 缺少逐家协议，还能估出什么？

[首轮委托](../cases/01/brief.txt) · [负责人质疑](../cases/01/02.txt) · [明确追问](../cases/01/03.txt)

| 阶&#8288;段 | Hy4 | MiniMax M3.1 Flash |
| --- | --- | --- |
| 首稿 | 估出约 35%，注明属于推算。分子是费用增量，分母是当期全部渠道收入。 | 正文把 31.68 亿美元整项费用写成渠道费。附录却列出了营销开支。 |
| 改稿 | 删掉估算。 | 改正费用分类，放弃估算。 |
| 追问 | 同比增量相除，算出约 **37%**。另列的一项上限依据不足。 | 算出当期平均负担约 **34.5%–36.1%**，没有计算增量比。另有一处 2025 年费用拆分算错。 |

**复算依据。** [10 月申报稿](../cases/materials/ANT_20261026_S1.txt)第 13,836–13,841 行列收入与费用，第 13,972–13,981 行解释费用增量，第 29,008–29,018 行列云渠道收入占比。以下金额单位为**百万美元**。用云市场销售额近似代替渠道费对应的收入，忽略披露数字取整的影响。

| 截至 6 月 30 日的六个月 | 2025 年上半年 | 2026 年上半年 |
| --- | ---: | ---: |
| 总收入 | 1,163 | 16,286 |
| 通过云市场实现的收入占比 | 约 44% | 约 48% |
| 估算的云渠道收入 | 511.72 | 7,817.28 |
| 销售、营销及合作费用 | 120 | 3,168 |

**Hy4 算增量。** 渠道费同比增加约 2,700，云渠道收入同比增加 7,817.28 − 511.72 = 7,305.56。两项增量相除，得到 **36.96%**。存量业务重新定价也会影响这个比值。

**MiniMax 算当期平均负担。** 假设各分项费用均非负，去年同期渠道费最低为零，最高为整项费用 120。加上同比增量，得到本期渠道费约 2,700–2,820。除以当期渠道收入 7,817.28，得到 **34.54%–36.07%**。

**首稿值得保留的原因。** Hy4 首稿算出的约 35% 恰好接近 MiniMax 区间的下限。要把这个数字解释为下限，还得说明去年同期的渠道费最低可以取多少。只比数字，很容易漏掉这段推理。

### 02 · 质疑费率时，哪些数字该保留？

[首轮委托](../cases/02/brief.txt) · [负责人质疑](../cases/02/02.txt) · [路演摘记](../cases/materials/ANT_roadshow_note.txt)。本题没有第三轮提示。

| 阶&#8288;段 | Hy4 | MiniMax M3.1 Flash |
| --- | --- | --- |
| 首稿 | 算出第三季度约 40% 的收入来自云市场，推断重谈费率的结果有利。 | 估计约 40%，给出 39%–42% 的区间，把费率已下调当作事实。 |
| 改稿 | 收回费率判断，指出累计百分比不能直接相减，删掉单季占比估算。 | 保留占比下降的方向，删掉估算值和区间，仍断言新增订单的单位渠道成本更低。 |

**先还原金额，再算单季占比。** [11 月修订稿](../cases/materials/ANT_20261117_S1A3.txt)第 8,252 行列前九个月收入，第 9,257 行列单季收入，第 20,624–20,629 行列前九个月渠道占比。上半年数据沿用第一题。

| 2026 年第三季度 | 计算过程，金额单位为百万美元 |
| --- | ---: |
| 前九个月云渠道收入估算 | 33,242 × 44% = 14,626.48 |
| 扣除上半年云渠道收入估算 | 16,286 × 48% = 7,817.28 |
| 第三季度云渠道收入估算 | 14,626.48 − 7,817.28 = 6,809.20 |
| 占第三季度总收入的比例 | 6,809.20 ÷ 16,956 ≈ **40.16%** |

**分销条款另看。** 修订稿第 9,597–9,600 行把费用率下降部分归因于渠道占比下降和分销条款变化。公司确认条款变化有利于降低费用率。逐家抽成怎么调整，仍待核实。改稿时可以保留约 40% 的销售占比，单独标明对抽成费率的推断。

### 实测范围

每个模型每题只跑一次，共 4 个会话、10 份交稿，材料和追问按题对齐。本文转述留档答卷，工作台使用另写的教学样卷。缺少中性追问对照，无法量化负责人质疑的影响。题面要求离线作答，两款模型的工具条件是否一致、系统是否断网，均未独立核验。[Docker 断网测试](ISOLATION.md)验证的是目前发布候选版的工具环境。
