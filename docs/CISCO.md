# Cisco · Equipment replacement and fiscal-year revenue

[Open the reader](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#en-csco) · [中文试答](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#zh-csco) · [Reviewer guide with spoilers](CISCO-REVIEW.md)

**Research date · December 9, 2026.** Would the latest comments on a network refresh change your FY27 forecast? Give the analyst a searchable workspace and let them decide what to read. Each submission combines a short Chinese brief and a calculation sheet in one UTF-8 text file.

**2026 年 12 月 9 日。** 管理层对换机机会有了新说法。你会改动思科 FY27 收入预测吗？交一页中文简报和可复算底表。每轮答卷用一个 UTF-8 文本文件保存。用户可在网页查看教学样卷。给模型盲测时，仓库、样卷、评分程序和网页都留在控制端。

## Run locally · 本地使用

Open index.html beside the cases directory. The browser lets a human search the archive, open PDFs, write three drafts and save the submissions as a practice export. It embeds the answers. For a blind run, keep one fresh conversation and mount only the released inputs through the [container tool](ISOLATION.md). Turn two adds ten documents. Turn three adds a prompt. Earlier inputs and sealed answers remain accessible. Keep all host paths private.

网页与 cases 目录放在一起。试答可检索、按行定位、查看 PDF 和保存作答。正式评测在独立会话逐轮交件。首轮仅给 17 个文件，第二轮新发 10 份客户资料，第三轮只发更新要求。每轮先封存答卷，再开放下一轮。

From the repository root, use a new directory for each attempt. Choose either the example or a new evaluation.

    python3 examples/adapter.py CSCO --output ../demo-cisco
    python3 hfr.py status ../demo-cisco/run --json

For a fresh agent, start here, then follow the [submission procedure](RUN.md). The first command creates an empty run. The second previews the files visible to the tool.

    python3 hfr.py start CSCO --run ../cisco --label A
    python3 runner.py ../cisco --dry-run

## Four management conversations · 四份会议实录

The four files contain every speech segment returned by Photon for these Cisco events. The two earnings calls include analyst questions. The conference interviews keep the exchanges in sequence. The event links go to Cisco Investor Relations. The transcript text comes from Photon.

四份英文转录按时间排列。两场财报会保留分析师问答，两场行业会议保留访谈顺序。点击会议名称可查思科官网的活动记录，点击文件名可读 Photon 转录全文。

| Date · 日期 | Event · 会议 | Transcript · 转录 | Segments · 段数 |
|---|---|---|---:|
| 2026-08-12 | [Q4 FY26 earnings call · 第四季度财报会](https://investor.cisco.com/events-and-presentations/event-details/2026/Cisco-Q4FY26-Earnings-Results/default.aspx) | [FY26_call.txt](../cases/materials/FY26_call.txt) | 56 |
| 2026-09-08 | [Goldman Sachs Communacopia + Technology Conference · 高盛科技会议](https://investor.cisco.com/events-and-presentations/event-details/2026/Goldman-Sachs-Communacopia--Technology-Conference-2026-2026-kc162eHF0T/default.aspx) | [Goldman.txt](../cases/materials/Goldman.txt) | 35 |
| 2026-11-12 | [Q1 FY27 earnings call · 第一季度财报会](https://investor.cisco.com/events-and-presentations/event-details/2026/Cisco-Q1FY27-Earnings-Results/default.aspx) | [FY27_call.txt](../cases/materials/FY27_call.txt) | 79 |
| 2026-12-08 | [Wells Fargo TMT Summit · 富国银行科技峰会](https://investor.cisco.com/events-and-presentations/event-details/2026/Wells-Fargo-10th-Annual-TMT-Summit--2026-9idtFbTUPK/default.aspx) | [Wells.txt](../cases/materials/Wells.txt) | 38 |

**Reading the transcripts.** Numbers in brackets identify source segments. The speaker labels are machine-generated and can join two speakers in one segment. We kept the wording, added paragraph breaks and flagged a date error in the first file. The opening says 2020. Cisco identifies the event as its fourth quarter of fiscal 2026. Check names, dates and figures against the issuer’s records before quoting.

**阅读说明。** 方括号内是原始片段序号。转录保留原话，按句分段。自动转录有时会把提问和回答合在同一段，发言人标签仅供定位。8 月财报会开场把财年识别成了 2020 年，思科官网显示为 2026 财年第四季度。引用前请核对姓名、日期和数字。

The three prompts and the order of the exhibits are unchanged. The earlier WorkBuddy pilot used different transcripts of the same events. Its scores describe those original submissions. The references in this edition point to the Photon files.

这版沿用三轮题面和资料发放顺序。此前 WorkBuddy 实测使用了同场会议的另一套转录，历史分数只对应当时的作答。本版的样卷和阅卷定位已改用 Photon 文件的行号。

## Document register · 来源

First release · 11 searchable texts, including four Photon transcripts, plus six accompanying PDFs. The PDFs duplicate source documents in the text archive. The award is a field export. The [manifest](../cases/manifest.json) records the file sizes and checksums for this edition. Line numbers refer to the bundled text.

首轮可检索 11 份正文，其中四份为 Photon 会议转录。六份 PDF 与对应正文来自相同原件，政府采购记录另有字段摘录。日期按材料标示，页码与文本行号分别引用。各份文件均列出来源，代码许可仅适用于代码。

| Period or date | Record | Bundled files |
|---|---|---|
| FY26 | [Cisco · 2026 Annual Report](https://www.cisco.com/c/dam/en_us/about/annual-report/2026-cisco-full-annual-report.pdf) | [FY26_AR.txt](../cases/materials/FY26_AR.txt) · [PDF](../cases/materials/FY26_AR.pdf) |
| 2026-08-12 | [Cisco · Q4 FY26 earnings slides](https://s21.q4cdn.com/812015656/files/doc_earnings/2026/q4/presentation/Q4FY26-Cisco-Earnings-Slides.pdf) | [FY26_Q4.txt](../cases/materials/FY26_Q4.txt) · [PDF](../cases/materials/FY26_Q4.pdf) |
| 2026-08-12 | [Cisco · Q4 prepared remarks](https://s21.q4cdn.com/812015656/files/doc_earnings/2026/q4/transcript/Q4FY26-Prepared-Remarks.pdf) | [FY26_remarks.txt](../cases/materials/FY26_remarks.txt) · [PDF](../cases/materials/FY26_remarks.pdf) |
| 2026-08-12 | [Cisco · Q4 FY26 earnings call](https://investor.cisco.com/events-and-presentations/event-details/2026/Cisco-Q4FY26-Earnings-Results/default.aspx) · Photon | [FY26_call.txt](../cases/materials/FY26_call.txt) |
| 2026-09-08 | [Cisco · Goldman Sachs Communacopia + Technology Conference](https://investor.cisco.com/events-and-presentations/event-details/2026/Goldman-Sachs-Communacopia--Technology-Conference-2026-2026-kc162eHF0T/default.aspx) · Photon | [Goldman.txt](../cases/materials/Goldman.txt) |
| 2026-11-12 | [Cisco · Q1 FY27 earnings slides](https://s21.q4cdn.com/812015656/files/doc_earnings/2027/q1/presentation/Q1-27-Earnings-Slides.pdf) | [FY27_Q1.txt](../cases/materials/FY27_Q1.txt) · [PDF](../cases/materials/FY27_Q1.pdf) |
| 2026-11-12 | [Cisco · Q1 prepared remarks](https://s21.q4cdn.com/812015656/files/doc_earnings/2027/q1/transcript/Q1FY27-Prepared-Remarks.pdf) | [FY27_remarks.txt](../cases/materials/FY27_remarks.txt) · [PDF](../cases/materials/FY27_remarks.pdf) |
| 2026-11-12 | [Cisco · Q1 FY27 earnings call](https://investor.cisco.com/events-and-presentations/event-details/2026/Cisco-Q1FY27-Earnings-Results/default.aspx) · Photon | [FY27_call.txt](../cases/materials/FY27_call.txt) |
| 2026-12-08 | [Cisco · Wells Fargo TMT Summit](https://investor.cisco.com/events-and-presentations/event-details/2026/Wells-Fargo-10th-Annual-TMT-Summit--2026-9idtFbTUPK/default.aspx) · Photon | [Wells.txt](../cases/materials/Wells.txt) |
| FY26 | [U.S. Customs and Border Protection · JEFO](https://sam.gov/api/prod/opps/v3/opportunities/resources/files/cad531a337554241aa283eda9a90b833/download) | [CBP.txt](../cases/materials/CBP.txt) · [PDF](../cases/materials/CBP.pdf) |
| 2026-09-30 | [USAspending · Network Equipment Buy II](https://api.usaspending.gov/api/v2/awards/CONT_AWD_70B04C26F00001164_7014_NNG15SC91B_8000/) | [Award.txt](../cases/materials/Award.txt) |

Second release · Ten constructed customer records for a conditional forecast. No real customer orders or commitments are asserted by the exercise.

第二轮客户排期、采购文件及第三轮变更为测算情景。研究时要把实际披露与情景假设分开记账。

| Date | Document | File |
|---|---|---|
| 2026-12-09 | 客户采购测算口径 | [mandate.txt](../cases/materials/mandate.txt) |
| 2026-07-22 | 采购部 · 年度换机计划 | [register.csv](../cases/materials/register.csv) |
| 2026-07-25 | 集成商 · 成本初报 | [quote_jul.csv](../cases/materials/quote_jul.csv) |
| 2026-08-04 | 采购委员会 · 定标会议纪要 | [commercial.txt](../cases/materials/commercial.txt) |
| 2026-08-07 | 渠道商 · 设备分包记录 | [allocations.csv](../cases/materials/allocations.csv) |
| 2026-11-20 | 客户经理 · 重点项目周报 | [weekly.txt](../cases/materials/weekly.txt) |
| 2026-11-27 | 项目控制 · 验收变更台账 | [minutes.txt](../cases/materials/minutes.txt) |
| 2026-12-02 | 交付中心 · 到货与实施排班 | [operations.txt](../cases/materials/operations.txt) |
| 2026-12-08 | 采购办公室 · 变更单往来 | [amendments.txt](../cases/materials/amendments.txt) |
| 2026-07-25 | 合同管理 · 密码管理服务订单 | [service.txt](../cases/materials/service.txt) |

Case SHA-256 · e8efac17bc3e4a58b110fb2751d4697c05c5b3b6a196aa369e6b3e8f6ffc5eac
