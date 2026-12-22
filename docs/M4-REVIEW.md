# MiniMax M4 · Reviewer guide · 含答案

[Workspace](M4.md) · [Teaching memos](../examples/m4.py) · [Source calculations](../m4_math.py) · [Review code](../m4_review.py) · [Review commands](GRADING.md)

The business question changes twice. Read the first submission in isolation. Then check which assumptions and errors carried over to the next decision. The worked memos are editorial examples, separate from the WorkBuddy observations below.

## 1 · Rental decision / 租赁测算

The December 8 handover accepts R07. Read [the log](../cases/materials/service_log.txt) lines 2–10 and [the schedule](../cases/materials/dispatch.csv) lines 5–9 together. Count the units in each row before adding.

- S8 uses 40 devices, E9 uses 56 and F2 reserves four. Pay for all 100 under [the order](../cases/materials/Q4_services.txt). Only E9 generates billable output. The group produces 56 × 1,572 = **88,032 output tokens/s**, or **880.32 per rented device**.
- [GB300 run 448583](../cases/materials/InferenceX_runs.txt) is closest to the target of 100 tokens/s per user. User-speed statistics differ across the two systems. Use the comparison as an approximation. The GB300 run yields 16,626.01 ÷ 56 = **296.89 tokens/s per deployed GPU**. Compare all deployed devices (2.97×) or generators only (3.03×). Mixing the two gives 5.29×.
- Normalize [the metered volumes](../cases/materials/InferenceX_metering.txt) by the output volume. Reprice the resulting workload using [MiniMax prices](../cases/materials/MiniMax_API.txt) and [Kimi estimates](../cases/materials/InferenceX_costs.txt). Full hourly revenue per paid device is $38.28525 for M4 and $45.21240 for Kimi. Apply sales utilization to revenue only. Subtract $2.50 and $5 respectively for each paid hour.

| Rental case | 100-device M4 daily gross profit at $3 / $2.50 / $2, USD | M4 per device-hour at $2.50 | Kimi per device-hour |
|---|---:|---:|---:|
| Full | 84,685 / 85,885 / 87,085 | $35.79 | $40.21 |
| 60% | 47,931 / 49,131 / 50,331 | $20.47 | $22.13 |

自持时沿用相同的六成销量。Kimi 每小时自持成本 2.31 美元。按两边收入比例倒算，昇腾每卡时成本降到约 1.956 美元可打平毛利率。允许有说明的替代估计。若用单项计量试算还原 GB300 吞吐，约 2.98 倍的结果可以复查，要说明为什么采用这个基准。端点速度、每颗解码卡和全部署平均要分别核实。

## 2 · Facility upgrade / 另一处机房

[MSA2](../cases/materials/MSA2.txt) lines 948–963 and [MFlashKV](../cases/materials/MFlashKV.txt) lines 199–216 explain why the system can identify the next read set early and prefetch selected blocks. Lines 1366–1378 report measured points. The 1,920-session option misses the strict P90 target at 26.6 ms. Use 1,536 sessions at 24.7 ms for that contract. Peak behavior still needs to be measured at this site.

At the [facility](../cases/materials/Fleet.txt), invoice units come from the [customer workload](../cases/materials/Workload.txt). One turn earns (650 × 0.80 + 113,800 × 0.05 + 770 × 3.10) ÷ 1,000,000 = $0.008597. Daily turns equal output tokens/s × 86,400 × 60% ÷ 770. Translate at CNY 6.7081 per USD. Apply 24 hours of cost in each case.

| Scenario | Output tokens/s | Revenue, CNY/day | Cost, CNY/day | Gross profit, CNY/day |
|---|---:|---:|---:|---:|
| HBM · 768 sessions | 38,800 | 150,644 | 38,640 | 112,004 |
| SSD · ordinary / 普通 | 53,800 | 208,883 | 41,040 | 167,843 |
| SSD · strict / 严格 | 51,600 | 200,341 | 41,040 | 159,301 |

按[询价](../cases/materials/Drive.txt)取 32 块盘，加 64 万元配套，预算样本为 105.60 万至 150.34 万元。单盘报价不能直接锁定采购价。每小时新增 100 元已含折旧及运维。需要用现场时延、峰值吞吐和实际销量验证预算。

## 3 · Customer bid / 客户报价

The bid replaces forecast sales of additional capacity. Existing business carries over. Only cache reads on the new order fall to $0.0125 per million tokens. This makes the new price **$0.0043295 per turn**.

- Incremental output sold = (51,600 − 38,800) × 30% = **3,840 tokens/s**.
- Daily gross profit change = 3,840 × 86,400 ÷ 770 × 0.0043295 × 6.7081 − 2,400 = **CNY 10,113.87**.
- Break-even = 2,400 ÷ (12,513.87 ÷ 30%) = **5.75%** of new strict capacity. With no new sales, daily profit falls **CNY 2,400**.

上述比较假定不改造就接不了新单。若原机群也能在同一高峰满足新客户，新增收入这一项就要重估。给出这个反例的答卷，应先核对其明确假设和基准测算。没有可撤销的成本，就不能把少用设备直接算成利润。

## Review contract / 阅卷约定

There are five judgments in each turn. For each finding, quote that submission and explain the judgment. The numeric checks below are transcriptions, in the order of the tables above. Enter only numbers actually in the quote. Keep the target unit in the form. A scale of 1,000 converts thousands to units. Enter percentages as 5.75, or 0.0575 with scale 100. Use a signed value for a loss.

| Turn | Checks | Order |
|---|---:|---|
| 1 | 10 | Device counts and rates, like-for-like multiple, M4 daily profit at rents 3 / 2.5 / 2, hourly profit at full / 60% |
| 2 | 6 | Parity cost, throughput, revenue, cost, profit in HBM / ordinary / strict order, incremental profit in ordinary / strict order |
| 3 | 6 | New price, added output sold, added revenue, added gross profit, break-even percentage, no-sale change |

Use `absent` for a missing figure and leave its values empty. For a defensible alternative use `method: alternative` with an exact quote, an empty values list and the recalculation in the reason. It goes to human review. A conflicting pass also stays pending. A `core` finding needs evidence from that same answer. The checker reports arithmetic and judgment separately. There is no automatic model reward.

每轮先核原卷，再核数值。答卷遗漏的字段留空，独立推导走人工复核。若公式用了不同业务前提，先判断前提是否符合题设。不能用参考数值代填原卷，也不能把第三轮的修正补进首轮。

## WorkBuddy observations · 2026-12-21

| One pilot per model | First memo /10 | Facility /10 | Revised bid /10 | Weighted /100 |
|---|---:|---:|---:|---:|
| Hy4 | 9 | 9 | 10 | 92.5 |
| MiniMax M3.1 Flash | 9 | 4 | 4 | 65 |

Both identified the 56 devices generating output and the 100 on the bill. Both also used the mixed 5.29× comparison in their text. Hy4 separately gave a deployment comparison. In turn two, MiniMax used the paper’s experimental requests per second to bill a customer with a different workload. The error persisted through the revised offer. Its final estimate was CNY 11,075 and 5.34% break-even, compared with Hy4’s CNY 10,114 and 5.75%.

首轮持平。第二轮的差异在于如何从论文里的测试负载换算客户的账单。MiniMax 首先算出了正确的两个吞吐档位，却按实验请求数计费。它把严格档日毛利的增幅算成约 51,114 元，按客户用量复算约为 47,297 元。第三轮它改对了缓存单价，仍然沿用实验请求数。

Historical scoring used five criteria per turn, each worth 0–2. A material error affecting the main result capped the turn at 4/10. Weights were 50%, 25% and 25%. Each model completed one conversation with offline instructions. The WorkBuddy sessions had no independent network attestation. Treat these as observations about individual submissions.

