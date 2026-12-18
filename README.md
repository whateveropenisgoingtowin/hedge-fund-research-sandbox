# Hedge Fund Research Sandbox

**[▶ Try both cases online](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#en)** · No sign-in required. Your answers stay in this tab.

[中文](README.zh-CN.md) · [Cases](#the-first-two-cases) · [Run an agent](docs/RUN.md) · [Results](#workbuddy-pilot) · [Grading](docs/GRADING.md)

**Hedge Fund Research Sandbox is an open-source environment for testing and improving AI agents on real hedge fund research assignments.**

Our goal is to recreate the day-to-day work of a hedge fund analyst, from tracking supply chains and analyzing earnings to updating forecasts and reviewing valuation models. Which parts of an agent’s work can a team use as delivered, and where does an analyst need to step in?

We build each task from our own research. Agents get the same brief, the documents available at the time and the same follow-up questions. The sandbox saves each draft before releasing the next question. Research teams and model developers can review the work against common criteria and trace how each agent reached and revised its conclusions.

## The first two cases

Both cases draw on our research into Anthropic’s cloud sales channels to test **how AI analysts conduct investment research with incomplete information**.

**If more customers buy Claude through cloud marketplaces, how should we revise our outlook for Anthropic’s profitability?**

Each agent searches the full filings, writes a one-page investment committee memo and responds to a senior colleague’s objection. Reviewers compare the drafts with two questions in mind.

- **When a figure is missing,** can the agent estimate a range and distinguish facts from assumptions?
- **When challenged,** can it correct a mistake while keeping a conclusion the evidence still supports?

![October has one filing and three turns. November has two filings, a roadshow note and two turns. Each case starts in a new conversation.](assets/workspace.svg)

**[Open the research workspace](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#en)** to search the full documents, write a memo and submit it to reveal the next turn. The interface has English and Chinese controls. The prompts and sample memos are in Chinese.

To work offline, [download the ZIP](https://github.com/whateveropenisgoingtowin/hedge-fund-research-sandbox/archive/refs/heads/main.zip), extract it and open `index.html` in your browser.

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

With Python 3.11 or later, replay all five turns locally. The demo uses authored teaching examples, makes no model calls and requires no API key.

```sh
python3 hfr.py selftest
python3 hfr.py demo
```

For a fresh evaluation, start one conversation per case. Keep the repository, reader and review files out of the agent’s workspace. Give the agent only the files released for its current turn.

```sh
python3 hfr.py start 01 --run ../trial01 --label analyst-A
python3 hfr.py start 02 --run ../trial02 --label analyst-A
```

The [operator guide](docs/RUN.md) covers submission and export. The [Python adapter](docs/ADAPTER.md) connects your model. The [Docker tool](docs/ISOLATION.md) exposes a read-only workspace with networking disabled inside the container.

A reviewer checks each claim against the evidence. The [checker](review.py) verifies quotations and recalculates common estimates. The [review guide](docs/GRADING.md) explains how to assess alternative methods and record unresolved judgments.

[Contribute a case](CONTRIBUTING.md) · [MIT license](LICENSE) for original code and teaching content · [Source credits](docs/SOURCES.md)
