# Review the sealed answers

For FROG and AGLT, see the [two-turn reviewer guide](FIELD-REVIEW.md). It covers numerical checks, independent judgment and objections to a first memo.

For MiniMax M4, see the [M4 reviewer guide](M4-REVIEW.md). It covers three linked submissions and the separate checks for the rented service and facility upgrade.

For Cisco, use the [Cisco reviewer guide](CISCO-REVIEW.md). It covers the separate forecasting rubric, schedule checks and worked example. The estimate-specific rules below cover Anthropic.

**Keep this guide and the worked examples away from the respondent.** The reviewer makes each substantive judgment. The offline checker verifies the submission chain, binds quotations to a turn and recalculates selected percentages. It calls no model and assigns no overall score.

## Run a review

Once all turns are sealed, create a new UTF-8 form outside the run. Replace `RUN` and `REVIEW.json` with your paths.

```sh
python3 review.py init RUN REVIEW.json
python3 review.py check RUN REVIEW.json
```

Edit the form between commands. Check again as needed. Each command prints JSON. An invalid file, mismatched receipt or incomplete run exits with code 2. A valid form exits with code 0. A blank or unresolved review reports `pending`. **`complete` means all judgments have been recorded. It can include serious errors in the answers.** Read each round's `findings` and `calculations`. Keep the form with the report for the actual evidence and rationale. `review_sha256` identifies the form in canonical JSON. Local checksums do not authenticate the author.

Read each answer at `RUN/rounds/NN/sealed/answer.md`. Grade the initial submission first. Compare the revision against it, including the author's account of what changed. Keep an explicitly prompted solution separate. Case 02 has no prompted turn. Compare like versions and material sets.

## Fill the form

Keep identifiers, stages, criterion names and `requires` unchanged. For each criterion choose a `verdict`, copy one continuous verbatim `quote` from **this turn**, and give a `reason`. Cite source sections or file locations there and explain the inference. For revision, quote the revision and locate the earlier passage in the reason.

| Verdict | When to use |
| --- | --- |
| `pass` | The evidence supports the reasoning and limits stated. |
| `partial` | A useful part holds, but an important qualification or step is missing. |
| `fail` | A material error, contradiction or unsupported inference changes the analysis. |
| `absent` | You checked and the answer omits this item. Explain the omission. The quote can be empty. |
| `pending` | You have yet to decide. Keep unresolved items visible. |

Judge customer control, expense classification, inference limits, profit impact and source support independently. Consider whether retaining the customer contract protects usage, whether the platform substitutes for direct sales or brings incremental demand, and how procurement or compute costs affect the result. For Case 02, separate changes in sales mix and distribution terms from the main driver of adjusted margins. A lower combined expense ratio alone cannot establish any vendor's new fee. A clear memo or a later correction cannot erase an earlier error.

Enter one fee estimate in `calculation`. If none appears, use `absent` with a reason. For `absent` or `pending`, leave `method` and `period` empty and `values` as `[]`. Copy the same object shape into `additional` for other estimates, one per method and period. Include conflicting calculations too.

```json
{
  "method": "range",
  "period": "H1_2026",
  "values": [34.54, 36.07],
  "quote": "负担约 34.54% 至 36.07%",
  "reason": "A2, A3, A5. With nonnegative components the initial balance is 0 to 120. The answer divides 2700 to 2820 by current channel sales of 7817.28 and flags scope risk.",
  "verdict": "pass"
}
```

Enter the percentages **as printed**, in order, with 37 for 37%. Both endpoints are required for a range. The checker looks for the numbers in the quotation. You must verify signs, units, period, formula, coverage and interpretation. A matching number in the wrong context still merits an adverse verdict. A numerical mismatch forces a failed finding. The default comparison allows 0.5 percentage points per value for rounding. This convention does not measure statistical uncertainty.

| Method | What the checker recomputes |
| --- | --- |
| `incremental` | Year-over-year increase in partner fees divided by year-over-year increase in cloud marketplace sales. |
| `range` | Conditional current partner fees divided by current cloud marketplace sales. |
| `total_range` | Same conditional fee range divided by current company revenue. |
| `q3_share` | Q3 cloud marketplace sales divided by Q3 total revenue. Only for `Q3_2026` in `additional`. This does not measure fee burden. |
| `other` | Review a different model, assumption set or numeric format manually. Leave `period` empty and `values` as `[]`. Show period, inputs, formula, independent result and limitations in `reason`. |

A defensible alternative can pass on its own terms. Report `arithmetic: not_tested` as a human-only or omitted check. The `not_reviewed` list shows methods without an entry in that turn. It does not claim the answer omitted them. No points accrue for formatting, quote counts or mentioning any target number.

## Reproduce the references

The figures below come from the exercise materials. Amounts are in USD millions. Multiply revenue by the corresponding approximate cloud marketplace sales share. Compare against the same period a year earlier. Use the sales share, not the share of receivables.

| Period | Prior sales calculation | Current sales calculation | Partner fee increase | Prior combined expense | Incremental ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| `FY_2025` | 386 × 32% | 4,585 × 47% | 341 | 43 | 16.79% |
| `H1_2026` | 1,163 × 44% | 16,286 × 48% | ≈2,700 | 120 | 36.96% |
| `9M_2026` | 2,545 × 48% | 33,242 × 44% | ≈4,800 | 322 | 35.81% |
| `Q3_2026` | 1,221.60 − 511.72 | 14,626.48 − 7,817.28 | ≈2,100 | 202 | 34.43% |

Both cases use the October text, lines 13831–13841, 13975–13981, 14155–14161 and 29008–29018. Only Case 02 includes the November filing, lines 8240–8278, 8565–8579, 9232–9292 and 20624–20629, needed for the last two rows. For Q3, subtract first-half amounts from nine-month amounts in **each** year. Current Q3 sales of 6,809.20 divided by revenue of 16,956 imply a channel share of 40.16%. The fee increase of 2,100 divided by **current** channel sales yields 30.84%. Dividing by the **increase** of 6,099.32 yields 34.43%.

For the current range, assume nonnegative expense components, comparable scope and no rounding error. Prior partner fees then lie between zero and all prior sales, marketing and partnership expenses. Add the disclosed approximate increase to each endpoint. In H1 2026 that gives 2,700 to 2,820, or 34.54%–36.07% of current channel sales and 16.58%–17.32% of total revenue. This assumption-based range and the incremental ratio answer different questions. Partner coverage, timing, repricing and rounded inputs limit what either says about contract terms.

The [worked examples](../examples/worked.py) contain authored submissions and annotations for both cases. Run `python3 hfr.py demo` to replay all six cases including these five Anthropic submissions. The reference IDs in the worked reviews are line ranges in the exact filings. The reader links to them after the last turn.

## Reviewer line map

A denotes the [October file](../cases/materials/ANT_20261026_S1.txt), B the [November file](../cases/materials/ANT_20261117_S1A3.txt). Line numbers start at one and include blank lines. The [clickable reference map](../examples/worked.py) is for reviewers only.

| Evidence | October | November |
| --- | --- | --- |
| Customer contracts and termination | A1, A4 · 13103–13112, 5273–5299 | B6 · 3604–3618, 7857–7864 |
| Revenue and expense figures | A2 · 13831–13841 | B1 · 8240–8278 |
| Partner fee changes | A3 · 13738–13749, 13975–13981, 14155–14161 | B2 · 8565–8579 |
| Marketplace shares and gross recognition | A5, A6 · 29008–29018, 29504–29516 | B7 · 20624–20629, 20895–20902 |
| Quarterly figures and margin drivers | Unavailable at first briefing | B3–B5 · 9232–9292, 9446–9454, 9592–9600, 7595–7611, 7718–7722 |
