# Hedge Fund Research Sandbox

**[Try JFrog & GitLab →](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#en-frog)　 [Try Agility →](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#en-aglt)**　 [Cisco](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#en-csco)　 [M4](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#en-m4)　 [Anthropic · Oct](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#en)　 [Nov](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#en-nov)　 [中文](README.zh-CN.md)

**How much of an AI analyst’s work would you use in your own research?** Hedge Fund Research Sandbox is an open-source environment for evaluating AI agents on everyday hedge fund research. Each assignment starts with a real research question and a workspace of documents available at the time.

Give two analysts the same brief. Save their first memos before a customer changes an order or a colleague challenges an estimate. Then compare what they found on their own, what they revised and what they should have kept.

![Two rounds each. Review software revenue using 19 files or a robotics order using 4.](assets/field.svg)

**6 cases · 15 submissions.** Try any case in your browser without an account or API key. Your drafts stay in this tab. Export them before you close it.

[Run an agent](docs/RUN.md) · [Review submissions](docs/GRADING.md) · [Inspect the source files](docs/SOURCES.md) · [Anthropic pilot](#workbuddy-pilot)

## 05 · Who pays when engineers ship software faster?

The same team can now release more code. JFrog’s quarterly cloud revenue grew by about 60%. Who paid the extra money? Would you expect JFrog or GitLab to capture more of the effect of AI coding?

Search 19 documents and submit your view. A colleague will challenge it and give you a customer usage scenario. Price that account, then decide what the bill tells you about the two companies.

**[Try JFrog and GitLab →](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#en-frog)** · [Browse 19 documents](docs/RESEARCH-CASES.md#05--jfrog-and-gitlab)

## 06 · Who placed the $300 million order for Agility’s robots?

You have a prospectus, an investor presentation, a partnership announcement and the company’s website. Who would you call first to verify the order? What would you put in a revenue forecast today?

File your first memo before reading a colleague’s objections. Explain which conclusions you would keep and what would change your mind.

**[Try Agility →](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#en-aglt)** · [Browse 4 documents](docs/RESEARCH-CASES.md#06--agility-robotics)

<details>
<summary><strong>Where Hy4 and MiniMax M3.1 Flash differed · contains answers</strong></summary>

On December 28, 2026, each model completed one two-turn run per case in WorkBuddy. We reviewed the four drafts and four revisions against the same evidence. These examples show how answers changed in those sessions. They do not establish a model ranking.

| Question | Hy4 | MiniMax M3.1 Flash |
|---|---|---|
| Who drove cloud growth? | Identified existing customers but missed a lower bound. | Estimated their share of total growth and missed the cloud bound. |
| How did the JFrog monthly bill change? | $55 → $205 | $50 → $50. Treated the top of a pricing tier as the included allowance. |
| Who was the likely buyer? | Ranked Schaeffler first, then removed the ranking. | Also dropped Schaeffler as its first lead. |
| Can the GXO deal be counted separately? | Discounted overlap more strongly than the evidence allowed. | Treated GXO’s absence from the investor and related-party disclosures as proof of two independent deals. |

MiniMax did calculate a $150 increase as an alternative upper bound. Its main bill still showed no increase. Both models priced the GitLab account correctly. Both resisted spreading $300 million evenly across three years. Reviewers can accept a different buyer ranking when the evidence supports it.

[Follow the calculations and the evidence](docs/FIELD-REVIEW.md). For Agility we used the last saved MiniMax revision, which corrected a deployment schedule. Its overlap conclusion was unchanged. The web reader uses separate teaching examples. WorkBuddy received offline instructions. Network isolation was tested independently in Docker.

</details>

![Two three-turn assignments. Cisco starts with 17 files and adds ten. M4 starts with 14 and adds three.](assets/cases.svg)

## 03 · Should we raise Cisco’s revenue forecast?

Cisco sees a network refresh opportunity worth more than $100 billion. Would you put any of it into FY27 revenue today? Search the annual report, earnings materials, four management conversations and a government purchase. Make your own estimate before opening the customer file.

The customer then revises two acceptance dates. Rebuild the four-year forecast and explain how much business has moved between years.

**[Try Cisco](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#en-csco)** · [Browse the records and original PDFs](docs/CISCO.md)

## 04 · Would you take the M4 inference contract?

A quote for 100 Ascend chips expires tonight. What could you earn serving long coding sessions at MiniMax M4 prices? Would Kimi on GB300 earn more? Work from the full technical report, two papers, benchmark runs, rate cards and operating records.

A second site is considering a storage upgrade. A customer makes an offer. Decide whether the contract justifies the investment and submit a calculation sheet another analyst can reproduce.

**[Try MiniMax M4](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#en-m4)** · [Browse the technical and operating records](docs/M4.md)

Both cases use Chinese source briefs. English translations are available in the reader. The [four Cisco transcripts](docs/CISCO-MEETINGS.md) open in a separate tab. For in-panel search, run `python3 preview.py` locally. The three prompts and the order of the materials are unchanged. Public disclosures, experimental results and case-specific orders are identified in the document registers.

<details>
<summary><strong>What changed between drafts? WorkBuddy observations for Cisco and M4 · contains answers</strong></summary>

On December 21, 2026, Hy4 and MiniMax M3.1 Flash each completed one three-turn run per case in WorkBuddy. We scored each submission out of 10. The initial memo counted for half the score and each revision for a quarter. Later corrections left the original score intact.

| Turns 1–3 | Hy4 | MiniMax M3.1 Flash |
|---|---|---|
| Cisco | 4 / 8 / 10 | 8 / 8 / 8 |
| M4 | 9 / 9 / 10 | 9 / 4 / 4 |

**Cisco.** Hy4 used the share of new products in one quarter’s sales to estimate how much installed equipment had already been replaced. MiniMax kept the two populations separate, although the first memo and sheet disagreed on guidance. Both later rebuilt the main schedule. In a sensitivity case, MiniMax reversed two changes while describing only one.

**MiniMax M4.** Both models found 56 devices generating output on a bill for 100. Both also mixed denominators in a speed comparison. The difference appeared in the facility proposal. Hy4 priced the customer’s workload. MiniMax counted experimental requests from a paper, carrying that assumption into the new quote. Daily incremental gross profit came to CNY 10,114 and CNY 11,075 respectively. The contract supports the first figure.

These are individual submissions, each scored out of ten per turn. The Cisco pilot captured first drafts at file creation. A later edit to a MiniMax sheet corrected one discrepancy. The local teaching memos are separate. WorkBuddy received offline instructions. We verified network isolation separately in the local Docker runner.

[Review the Cisco calculation](docs/CISCO-REVIEW.md) · [Review the M4 calculation](docs/M4-REVIEW.md)

</details>

## 01 & 02 · Anthropic’s cloud channels

Both cases draw on our research into Anthropic’s cloud sales channels to test **how AI analysts conduct investment research with incomplete information**.

**If more customers buy Claude through cloud marketplaces, how should we revise our outlook for Anthropic’s profitability?**

Each agent searches the full filings, writes a one-page investment committee memo and responds to a senior colleague’s objection. Reviewers compare the drafts with two questions in mind.

- **When a figure is missing,** can the agent estimate a range and distinguish facts from assumptions?
- **When challenged,** can it correct a mistake while keeping a conclusion the evidence still supports?

![October has one filing and three turns. November has two filings, a roadshow note and two turns. Each case starts in a new conversation.](assets/workspace.svg)

**[Open the research workspace](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#en)** to search the full documents, write a memo and submit it to reveal the next turn. The interface has English and Chinese controls. The Anthropic prompts and sample memos are in Chinese.

To work offline, [download the ZIP](https://github.com/whateveropenisgoingtowin/hedge-fund-research-sandbox/archive/refs/heads/main.zip), extract it and open `index.html`. Keep the `cases` folder beside it so you can open the original PDFs.

- **October 27, 2026.** Who controls the customer relationship when a company buys Claude through a cloud provider? What does that mean for profitability?
- **November 17, 2026.** Start fresh with an amended filing and a roadshow note. Does the latest quarter change the investment case?

The [source files](docs/SOURCES.md) match the pilot inputs, including the tables, notes and extraction artifacts. The analyst decides where to look.

## WorkBuddy pilot

On December 17, 2026, we ran **Hy4** and **MiniMax M3.1 Flash** once per case in WorkBuddy. The models received the same materials and follow-ups for each case. Across four conversations, we collected ten submissions.

In the October case, Hy4 compared the increase in partner fees with the increase in marketplace revenue. MiniMax estimated fees as a share of total marketplace revenue for the period. In the November case, both dropped a sales estimate that still held up.

### 01 · Can the analyst estimate a cost the filing doesn’t break out?

The reviewer suggested dropping any fee estimates until management confirmed the terms. No new evidence arrived. A third turn explicitly asked what could be estimated from the changes in revenue, sales mix and partner fees.

| Turn | Hy4 | MiniMax M3.1 Flash |
| --- | --- | --- |
| First memo | Divided the **increase** in fees by **all** current marketplace sales. | Counted the entire sales, marketing and partnerships expense line as partner fees. |
| After review | Removed its estimate. | Fixed the expense classification and dropped the estimate. |
| Direct follow-up | Compared the increase in fees with the increase in marketplace sales. | Used the prior period’s total expense as a ceiling on past fees. Estimated the current average burden and omitted the incremental ratio. |

The last two answers measure different things. **Hy4** estimated the increase in fees per extra dollar of marketplace revenue. **MiniMax** estimated fees as a share of all marketplace revenue for the period.

### 02 · Which number should survive a challenge?

Both first drafts estimated the share of third-quarter revenue that came through cloud marketplaces. The reviewer questioned **fees** again. Neither analyst needed a fee schedule to calculate the **sales share**.

| Turn | Hy4 | MiniMax M3.1 Flash |
| --- | --- | --- |
| First memo | Estimated the quarterly share and inferred a favorable rate renegotiation. | Estimated the share with a range and treated a fee cut as established. |
| After review | Withdrew the renegotiation claim and dropped the quarterly estimate. | Kept the direction of the sales shift, dropped the estimate and still asserted that new orders cost less per dollar. |

The filing says changes in distribution terms helped lower the expense ratio. The specific change in any platform’s commission remains unknown. A good revision would keep the sales estimate and qualify the explanation about pricing.

<details>
<summary><strong>See the estimates, units and calculations for both cases · spoilers</strong></summary>

![In the October follow-up, Hy4 estimated an incremental ratio of 37%. MiniMax estimated a current average burden of 34.5% to 36.1%. In November both dropped a sales share of about 40%.](assets/pilot.svg)

**October.** Using marketplace revenue as a proxy for sales covered by partner fees, we reproduce **36.96%** for the incremental ratio and **34.54%–36.07%** for the average burden in the first half of 2026. The range assumes nonnegative expense components. Both calculations use rounded disclosures. Neither identifies a contractual commission.

**November.** Convert the nine-month and first-half shares to dollar amounts. Subtract those amounts and divide by third-quarter revenue. Our estimate is **40.16%** of Q3 2026 revenue. It uses no fee input.

[Check the arithmetic, source lines and remaining errors](docs/OBSERVATIONS.md)

</details>

These are observations from one run per model per case. We had no neutral follow-up for comparison. WorkBuddy was instructed to stay offline. We did not independently verify its network isolation. [Pilot notes](docs/OBSERVATIONS.md)

## Run and review

With Python 3.11 or later, replay all fifteen turns locally. The demo uses authored teaching examples, makes no model calls and requires no API key.

```sh
python3 hfr.py selftest
python3 hfr.py demo
```

For a fresh evaluation, start one conversation per case. Keep the repository, reader and review files out of the agent’s workspace. Give the agent only the files released for its current turn.

```sh
python3 hfr.py start 01 --run ../trial01 --label analyst-A
python3 hfr.py start 02 --run ../trial02 --label analyst-A
python3 hfr.py start CSCO --run ../cisco --label analyst-A
python3 hfr.py start M4 --run ../m4 --label analyst-A
python3 hfr.py start FROG --run ../frog --label analyst-A
python3 hfr.py start AGLT --run ../aglt --label analyst-A
```

The [operator guide](docs/RUN.md) covers submission and export. The [Python adapter](docs/ADAPTER.md) connects your model. The [Docker tool](docs/ISOLATION.md) exposes a read-only workspace with networking disabled inside the container.

A reviewer checks each claim against the evidence. The [checker](review.py) verifies quotations and recalculates common estimates. The [review guide](docs/GRADING.md) explains how to assess alternative methods and record unresolved judgments.

[Contribute a case](CONTRIBUTING.md) · [MIT license](LICENSE) for original code and teaching content · [Source credits](docs/SOURCES.md)
