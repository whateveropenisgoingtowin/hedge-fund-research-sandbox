# Hedge Fund Research Sandbox｜对冲基金投研沙箱

**[在线试答思科 →](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#zh-csco)　 [在线试答 MiniMax M4 →](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#zh-m4)**　 [Anthropic 10 月](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#zh)　 [Anthropic 11 月](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#zh-nov)　 [English](README.md)

**AI 研究员交来的报告，有多少可以直接采用？** 这是一个开源的对冲基金投研沙箱。每道题都从日常研究中选取一个真实问题，配上当时能拿到的资料，供投研团队和模型开发者评测 AI 的研究能力。

让两名研究员接到同一份委托。等他们交了初稿，再告诉他们客户改了订单，或是同事对估算有异议。逐稿对照就能看出，哪些问题是研究员自己发现的，哪些判断经得住追问，又有哪些原本正确的结论被改错了。

![思科与 M4 都分三轮交稿。思科首轮发 17 份材料，再补 10 份。M4 首轮发 14 份，再补 3 份。](assets/cases-zh.svg)

**4 道题，11 轮交稿。** 在线试答无需账号或 API 密钥。答卷只保存在当前标签页，关闭前请先导出。

[接入模型](docs/RUN.md) · [阅卷指南](docs/GRADING.md) · [查看原始资料](docs/SOURCES.md) · [Anthropic 实测](#workbuddy-实测)

## 03　思科谈千亿美元换机机会，要上调收入预测吗？

管理层提到，网络设备有超过千亿美元的换机机会。现在就把这笔生意计入 FY27 收入预测，合适吗？先查年报、财报、四场会议的现场问答和一份政府采购记录，独立给出估算。

交稿后，你会拿到一批客户采购文件。随后，客户又改了两项验收安排。请重排四个财年的收入，算清有多少生意只是换了确认年份。

**[试答思科](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#zh-csco)** · [查看四份会议实录与原始文件](docs/CISCO.md)

## 04　租 100 张卡跑 M4，这笔生意接不接？

一批昇腾芯片的租赁报价今晚到期。按 MiniMax M4 的价格向客户提供长会话编程服务，一天能赚多少钱？换成 GB300 上的 Kimi 呢？技术报告、论文、测试记录、价目表和机房底稿都在手边。

接下来，另一处机房准备改造存储系统。客户报出了愿意买的量和价。你会建议花这笔钱吗？交一份简报和一张同事能复算的底表。

**[试答 MiniMax M4](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#zh-m4)** · [查看论文与经营材料](docs/M4.md)

两题均保留中文原题，英文界面可对照译文。思科题收录了 [Photon 的四场会议全文](docs/CISCO-MEETINGS.md)。三轮题面和发放顺序与原题一致。公司披露、实验数据和为测算设置的订单条件在各题的材料清单中分开标明。

<details>
<summary><strong>两款模型分别在哪一轮拉开差距？展开查看思科和 M4 实测，含答案</strong></summary>

2026 年 12 月 21 日，Hy4 和 MiniMax M3.1 Flash 在 WorkBuddy 各做两题，每题独立跑一次。每轮满分 10 分。首轮占一半，第二、三轮各占四分之一。后面改对了，首稿仍按当时的答卷计分。

| 第一至三轮 | Hy4 | MiniMax M3.1 Flash |
|---|---|---|
| 思科 | 4 / 8 / 10 | 8 / 8 / 8 |
| M4 | 9 / 9 / 10 | 9 / 4 / 4 |

**思科的差距出现在首稿。** Hy4 用当季售出的新品占比推算存量设备已更换多少。MiniMax 分清了两个口径，但简报和底表对是否超过指引上限说法不一。后来两边都算对了主要排期。MiniMax 在追加情景中说只撤回一项变更，实际把两项都撤了。

**M4 首轮打平，到机房改造才拉开差距。** 两边都查到了 100 颗计租、56 颗负责输出，也都在一处速度比较中混用了分母。到第二轮，Hy4 按客户每轮实际用量计费，MiniMax 直接用了论文中的实验请求数。这个偏差延续到第三轮，前者算出新订单每天多赚 10,114 元，后者算出 11,075 元。按合同复算，前者成立。

这组结果只反映当次交稿。思科首轮在文件生成时即留存，MiniMax 后续自检修正了底表的一处冲突。网页里的教学样卷另行编写。当时要求 WorkBuddy 离线作答，系统层断网只在本地 Docker 中验证过。

[复算思科](docs/CISCO-REVIEW.md) · [复算 M4](docs/M4-REVIEW.md)

</details>

## 01、02　Anthropic 云渠道费

首批两道题取材于我们对 Anthropic 云渠道业务的研究，考察 **AI 如何在信息不完整时做投研**。

**如果更多客户通过云平台购买 Claude，我们该如何调整对 Anthropic 盈利能力的预期？**

模型要查阅招股书，写一页投委会意见，再回应研究负责人的质疑。阅卷人对照前后两稿，看两件事。

- **公司没披露具体数字时**，模型能否估出合理区间，交代清楚哪些是事实、哪些是假设？
- **初稿受到质疑时**，模型能否改正错误，同时保留经得起复算的判断？

![10 月一份申报稿，交卷三次。11 月两版申报稿加路演摘记，交卷两次。两题分别开新会话。](assets/workspace-zh.svg)

**[打开投研工作台](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#zh)**，检索全文、撰写意见，交稿后再看追问。界面支持中英文切换，题面和教学样卷保留中文。

如需离线试答，请[下载 ZIP](https://github.com/whateveropenisgoingtowin/hedge-fund-research-sandbox/archive/refs/heads/main.zip)，解压后打开 `index.html`。将 `cases` 文件夹保留在同一目录，即可查阅原始 PDF。

- **2026 年 10 月 27 日**　企业通过云平台买 Claude，谁更能留住客户？这对 Anthropic 的盈利能力有什么影响？
- **2026 年 11 月 17 日**　另开会话，加入招股书修订稿和路演摘记。最近一个季度的数据会改变原先的判断吗？

[随包材料](docs/SOURCES.md)保留实测时的申报全文、表格、附注和文本提取瑕疵。该读哪一段、用哪组数据，由答题者自己决定。

## WorkBuddy 实测

2026 年 12 月 17 日，**Hy4** 和 **MiniMax M3.1 Flash** 在 WorkBuddy 中各做两题。同一道题使用相同材料和追问，每个模型每题独立跑一次，共 4 个会话、10 份交稿。

10 月这题，Hy4 算的是渠道费增量占渠道收入增量的比例，MiniMax 估的是当期全部渠道收入的平均费用负担。11 月这题，两款模型都删掉了一个仍有依据的销售占比。

### 01 · 公司没单列渠道费，能估到什么程度？

负责人看过首稿后，建议等管理层确认再写渠道费测算。改稿时没有新材料。第三轮才请模型结合两期收入、渠道占比和费用变化做估算。

| 阶&#8288;段 | Hy4 | MiniMax M3.1 Flash |
| --- | --- | --- |
| 首稿 | 用渠道费用的**同比增量**除以**当期全部**渠道收入。 | 把销售、营销及合作费用整项都算成了渠道费。 |
| 改稿 | 删掉估算。 | 改正费用分类，也放弃了估算。 |
| 追问 | 用费用增量除以渠道收入增量。 | 用上年同期整项费用约束当时的渠道费，估出本期平均负担。未算增量比。 |

第三轮，两款模型回答了不同的问题。**Hy4 算增量**，渠道收入同比每增加 1 美元，渠道费增加多少？**MiniMax 算平均负担**，本期渠道费约占渠道收入的百分之几？

### 02 · 负责人质疑抽成费率，哪些数字该保留？

两份首稿都估出了第三季度通过云平台实现的收入占比。负责人再次质疑**抽成费率**。要算**销售占比**，用收入数据就够了。

| 阶&#8288;段 | Hy4 | MiniMax M3.1 Flash |
| --- | --- | --- |
| 首稿 | 算出单季占比，进一步推断双方重谈了费率，结果对公司有利。 | 给出单季占比和估算区间，把费率已下调写成了事实。 |
| 改稿 | 收回重谈费率的判断，也删掉了单季占比估算。 | 保留占比下降的方向，删掉估算值，仍断言新增订单的单位渠道成本更低。 |

公司披露，分销条款变化有助于降低费用率。具体到单家云平台，抽成如何调整仍待核实。更好的改稿会保留单季销售占比，把对费率的推断写清楚。

<details>
<summary><strong>展开查看两题的实测数字和复算方法 · 含答案</strong></summary>

![第一题追问后，Hy4 算出增量比约 37%，MiniMax 算出当期平均负担约 34.5% 至 36.1%。第二题两款模型都删掉了约 40% 的销售占比。](assets/pilot-zh.svg)

**第一题。** 以云市场销售额近似代替渠道费对应的收入，我们复算得到 2026 年上半年增量比 **36.96%**，当期平均负担约 **34.54%–36.07%**。区间估算假设各项费用均非负。两种算法都用了取整后的披露数据，具体合同费率仍未知。

**第二题。** 把前九个月和上半年的销售占比分别换算成金额，相减后再除以第三季度总收入。复算得到 2026 年第三季度云渠道收入占比约 **40.16%**。整个计算用不到抽成费率。

[查看逐项计算、原文行号和答卷中其他错误](docs/OBSERVATIONS.md#中文复盘)

</details>

每个模型每题只跑了一次，且没有中性追问作为对照。这次记录适合比较改稿过程。题面要求离线作答，历史 WorkBuddy 会话的系统级断网情况未独立核验。[实测复盘](docs/OBSERVATIONS.md#中文复盘)

## 运行和阅卷

使用 Python 3.11 或更高版本，可离线回放四题十一轮。回放用的是另写的教学样卷，无需模型或 API 密钥。

```sh
python3 hfr.py selftest
python3 hfr.py demo
```

接入模型时，每道题都开新会话。只给模型开放当轮已发放的工作目录。完整仓库、网页和评分材料都留在模型看不到的地方。

```sh
python3 hfr.py start 01 --run ../trial01 --label analyst-A
python3 hfr.py start 02 --run ../trial02 --label analyst-A
python3 hfr.py start CSCO --run ../cisco --label analyst-A
python3 hfr.py start M4 --run ../m4 --label analyst-A
```

按[运行指南](docs/RUN.md)逐轮交卷、导出记录，也可通过 [Python 接口](docs/ADAPTER.md)接入模型。[Docker 工具](docs/ISOLATION.md)只读挂载已发放的材料和此前答卷，容器内禁止联网。

阅卷人逐项核对原文、假设和推导。[校验程序](review.py)检查引文并复算常用指标。[阅卷指南](docs/GRADING.md)说明如何评估不同解法、记录有争议的判断。

[贡献新案例](CONTRIBUTING.md) · 原创代码与教学内容采用 [MIT 许可](LICENSE) · [材料来源](docs/SOURCES.md)
