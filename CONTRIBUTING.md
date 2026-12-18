# Contribute a research assignment

Start from a decision an analyst actually has to make. A useful submission makes clear which information was available on the research date and which was introduced later.

1. Write a standalone brief with a reader, as-of date, decision and deliverable. Leave the solution method to the analyst.
2. Retain the full original workspace and document which files can be redistributed. Preserve the original version conflicts, unrelated sections, table structure, units and dates. A restricted file stays local with a checksum. Never make the evaluation easier by extracting the decisive passages for the agent. Keep private conversations, proprietary reports, unpublished model output and account metadata out of the repository and its history.
3. Write a follow-up that tests a revision. State whether the evidence changed. Keep it out of the first turn.
4. Provide a worked memo, a plausible flawed answer and a valid alternative approach. Document the specific claims that distinguish them. Include one example where declining a precise estimate is justified.
5. Recompute the figures independently. Specify rounding, acceptable assumptions, what remains unknowable and which claims require human review.

This first release implements two case-specific rubrics. Adding a manifest entry alone cannot add a graded case. Changes to the task, materials or rubric require new tests and versioned results. Preserve prior manifests for earlier runs. Keep teaching examples and held-out evaluations separate.

Run these checks after changes. Rebuild the page only if you changed its template, cases or worked examples.

```sh
python3 walkthrough.py
python3 walkthrough.py --check
python3 hfr.py selftest
python3 hfr.py demo
```

Review the staged file list and history. Do not attach private runs to issues or pull requests.
