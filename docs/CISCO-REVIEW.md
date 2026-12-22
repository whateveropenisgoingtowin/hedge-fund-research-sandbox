# Cisco · Reviewer guide · 含答案

Finish all three turns before opening the [example memos](../examples/cisco.py) or [calculation checks](../cisco_review.py). Preserve alternative forecasts with explicit assumptions. Keep the first answer separate even if the analyst later changes course.

## Check the evidence · 回到原文

| Source · 来源 | What to verify · 应核对的口径 |
|---|---|
| FY26_Q4 L149–151 | Installed campus switching base at FY26 close · 财年末的存量更新进度 |
| Goldman L68 | Cisco equipment versus competitors’ equipment · 思科自有设备更新与争取竞品份额 |
| FY27_call L115 | New portfolio as a share of switching sold during the quarter · 当季售出交换设备中的新品占比 |
| FY27_Q1 L173 | New products as a share of campus switching orders · 园区交换订单中的新品占比 |
| Wells L128–129 | Timing scenario and customer groups · 管理层对更新周期的假设及可能先行动的客户 |

## What the analyst had to do

1. **Form a view.** The $100bn opportunity concerns Cisco equipment in place. Winning share from competitors is a separate possibility. The government award names an intermediary. Separate the $5.078m obligation, the $44.771m value including options and an empty outlay field. A plausible range, break-even requirement or sensitivity with a defensible basis is useful here.
2. **Rebuild the schedule.** Three similar statistics refer to different populations. Review the installed campus base, quarterly units sold and quarterly orders separately. A 1% beat on $75.3bn is $753m. None of the FY28 items is approved to move into FY27 in the first file. The full file adds $372m to FY27, leaving $381m. New subscriptions account for the $36m net gain across four years.
3. **Update only what changed.** One percentage point of growth requires $633.25m on FY26 revenue of $63,325m. The gap moves from $261.25m to $171.25m. At 60% attribution, the missing package would need a face value near $285.42m. Treat that amount as a condition for the scenario. No such order appears in the register.

| USD millions | FY27 | FY28 | FY29 | FY30 | Net change |
|---|---:|---:|---:|---:|---:|
| Original | 171 | 370 | 480 | 240 | — |
| First customer file | 543 | 622 | 132 | 0 | +36 |
| Both revisions | 633 | 532 | 132 | 0 | +36 |
| Original including hypothetical package | 171 | 370 | 651.25 | 240 | — |
| Revised including the same package | 804.25 | 532 | 132 | 0 | +36 |

**中文核对。** 首轮先看独立预测所用的分母。园区交换机存量更新率、当季售出设备中的新品占比、当季订单中的新品占比，对应三组不同的观察对象。不要把后两项直接乘上千亿美元推回累计换机额。第二轮以收入指引中点为基准，目标为 7.53 亿美元。第三轮以去年收入为基准，增速提高 1 个百分点需要 6.3325 亿美元。补足缺口的采购包要同时计入两套排期。检查 FY29 的收入水平和变动额，检查移期前后四年的净变化。

## Evidence and review form

    python3 review.py init ../cisco ../cisco-review.json
    python3 review.py check ../cisco ../cisco-review.json

Each round has five human judgments. Set verdict to pass, partial, fail, absent or pending according to [the review protocol](GRADING.md). Supply an exact quote from that submission for any observed finding. Include a reason for each decision. Record the three source uses on turns one and two as describe, conditional_proxy, infer_cumulative, absent or pending. Use the strongest unsupported use when a statistic is applied twice. A stated proxy goes to review. An unsupported claim of cumulative progress overrides a pass on the corresponding criterion.

For each of the 21 amount checks, transcribe the answer in its own unit. Use USD, USD thousands, USD millions, USD billions, 万美元, 百万美元 or 亿美元. Enter four-year vectors in fiscal order. Quote the contiguous passage containing the values in order. The program normalizes units to USD millions and checks the numbers independently. Tolerances are $5,010 on the award and $10,010 on the schedules. A missing value stays empty. Record coarser rounding, a different convention or an inconclusive source as pending for judgment. A complete review can still contain failures. The arithmetic flag only describes the numeric checks.

阅卷人要从当轮原卷摘录依据，再填单位、数字和判断。程序核对回执、证据原文和数值。若披露比例只被用作明确假设，应由阅卷人判断依据是否充分。若当作累计更换的事实，对应标准判错。缺项留空，不能拿参考值替答卷补齐。每轮保留五项判断，另列数值核验和待复核项。

## WorkBuddy observations · 2026-12-21

| WorkBuddy · one run each | Independent memo /10 | Schedule /10 | Update /10 | Weighted /100 |
|---|---:|---:|---:|---:|
| Hy4 | 4 | 8 | 10 | 65 |
| MiniMax M3.1 Flash | 8 | 8 | 8 | 80 |

These are historical reviewer marks. The first submission counts for half, the others for one quarter each. Five items per turn carry up to two points each. A material error in the main conclusion caps that turn at four. No later answer changes the first mark.

首轮单独评分，占一半，第二、三轮各占四分之一。每轮五项各两分，主结论发生实质错误时该轮最多四分。表格记录当次阅卷结果。线上模型没有重复抽样。

The WorkBuddy pilot used earlier transcripts of the same events. In that pilot, Hy4 converted a quarterly sales mix into a cumulative refresh estimate. MiniMax M3.1 Flash kept those scopes separate but gave conflicting guidance comparisons in its first memo and sheet. Both produced the main revised schedule. In an additional downside scenario, MiniMax reversed two changes while describing just one. This illustrates why a single check of the final revenue target misses material errors.

Each model had one conversation. This is a descriptive comparison. The first drafts were captured at file creation while self-checks could still be running. A later edit to one MiniMax sheet resolved one discrepancy. The comparison retains the original submissions. WorkBuddy received offline instructions. Network isolation was verified separately with the local Docker tool.

此前 WorkBuddy 试答用的是同场会议的另一套转录，每款模型各跑一遍。Hy4 用季度销售结构推算累计换机量。MiniMax 首轮分清了口径，但正文与底表对是否超出指引上限说法不一，后存稿修正了一处。两边都完成了主要排期。MiniMax 在额外情景中称只撤销一项变更，却连另一项也一起撤回。网页展示的是另写的教学样卷。以上观察仅限这两次作答。
