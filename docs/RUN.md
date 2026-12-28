# Run a model evaluation

Run from the repository root with Python 3.11+. The core tools use only the standard library. Choose a fresh directory outside the repository for each trial. Use non-sensitive labels.

## 1. Check the installation

```sh
python3 hfr.py selftest
python3 walkthrough.py --check
python3 hfr.py demo
```

The demo replays three authored submissions for Case 01, two for Case 02, three each for CSCO and M4, and two each for FROG and AGLT, verifies their reviews and removes temporary runs on exit. The tests and demo work offline and make no model calls. Use [the Docker checks](ISOLATION.md) to verify container isolation.

## 2. Start with the full files

The repository includes both filing snapshots and the Chinese roadshow note. [Source records and availability](SOURCES.md) explain exactly what the pilot participants received. The CLI accepts just the original inputs, as specified by the [manifest](../cases/manifest.json). It verifies all inputs before creating a run. A mismatch stops the launch.

```sh
python3 hfr.py start 01 --run ../trial01 --label model-A
```

Use a fresh conversation for Case 02. The three attachments are bundled.

```sh
python3 hfr.py start 02 --run ../trial02 --label model-A
```

For the next two cases, see [Cisco](CISCO.md) and [MiniMax M4](M4.md). Run the following from the controller. Choose a new run path.

    python3 hfr.py start CSCO --run ../cisco --label model-A
    python3 hfr.py start M4 --run ../m4 --label model-A

For [JFrog vs. GitLab and Agility](RESEARCH-CASES.md), use two separate sessions. Seal each first memo before releasing the review prompt. The second turn adds no new attachment.

    python3 hfr.py start FROG --run ../frog --label model-A
    python3 hfr.py start AGLT --run ../aglt --label model-A

For human practice, [open the workspace online](https://whateveropenisgoingtowin.github.io/hedge-fund-research-sandbox/#en) or open `index.html` in the extracted repository. It includes all six exercises and the teaching examples. The four Cisco transcripts open in a separate tab, from the local folder when offline. For in-panel search across those documents too, run `python3 preview.py` and open the loopback address printed in your terminal. Drafts stay in memory. Save each case before closing. A practice export records whether the worked example was opened in this page session. Keep practice exports separate from blind evaluation receipts.

### Optional verification of independent local copies

| Case | Required files in the controller’s attachment order |
| --- | --- |
| 01 | `ANT_20261026_S1.txt` |
| 02 | `ANT_roadshow_note.txt`, `ANT_20261117_S1A3.txt`, `ANT_20261026_S1.txt` |
| M4 | 17 files in the [manifest](../cases/manifest.json). The first turn releases 14. The second adds three. |
| CSCO | 27 files in the [manifest](../cases/manifest.json), grouped by release. Use the bundled directory. |
| FROG | 19 documents in round one. Use the bundled directory. |
| AGLT | 4 documents in round one. Use the bundled directory. |

If the files already have these names, pass their folder directly to `--materials`. Use one folder per case or the bundled materials directory. A ZIP up to 10 MiB must contain just one case's files at its root. Both forms allow a matching `brief.txt`.

If you have independent copies of the filings, use `prepare.py` with the exact October Markdown or text and the exact November text or matching gzip-compressed HTML. It uses the bundled roadshow note by default. Optional `--roadshow-note PATH` accepts only identical bytes. Preparation checks byte counts and SHA-256 against the manifest.

**Check only.** Omit `--out` to verify without saving files.

```sh
python3 prepare.py 01 --s1 ../sources/october.md
python3 prepare.py 02 --s1 ../sources/october.md \
  --s1a3 ../sources/november.htm.gz
```

**Prepare and start.** Add `--out` to write a new verified folder with the expected filenames. Run the pair for the case you want.

```sh
python3 prepare.py 01 --s1 ../sources/october.md --out ../materials01
python3 hfr.py start 01 --materials ../materials01 --run ../full01 --label model-A

python3 prepare.py 02 --s1 ../sources/october.md \
  --s1a3 ../sources/november.htm.gz \
  --out ../materials02
python3 hfr.py start 02 --materials ../materials02 --run ../full02 --label model-A
```

## 3. Connect your model

Use a fresh isolated conversation per run. Keep the same conversation and first-turn attachments for all follow-ups. Your controller handles inference. The CLI releases files and verifies submissions. Give the agent searchable files. Do not truncate them to fit a context window or pre-select passages for the agent. Record model version, tool access, sampling settings, retrieval behavior and any budget limits. The host must enforce access limits and prevent browsing, cross-run memory and access to the repository, grading materials or future prompts.

**Manual session.** Read the `Input` path printed by `start` or `status`. On turn one attach the original files in the order above and send `brief.txt` verbatim. On each later turn send the newly released `prompt.txt` verbatim together with all files in the same input directory. On turn two, CSCO adds ten documents and M4 adds three. Use the original Chinese prompts for comparisons to the pilot. The English reading aids in the web interface are separate. Save the model's unedited final reply for each turn as a separate UTF-8 file outside the run.

**Optional agent tool.** Bind the controller to one run and expose only the container tool. The dry run previews visible files without Docker. The second command requires a local Docker engine and the [pinned local image](ISOLATION.md).

```sh
python3 runner.py ../trial01 --dry-run
python3 runner.py ../trial01 -- cat /input/01/brief.txt
```

The tool sees released inputs and prior sealed answers in a read-only snapshot with networking disabled. It never calls a model or submits an answer. Forward the intended tool output to your model and save its final reply separately. See [container setup and controller example](ISOLATION.md).

## 4. Seal one turn at a time

Replace `../trial01` below with the run you started. Execute each submission **only after** obtaining that turn's reply. Each successful submission releases the next prompt, if any. Stop after turn 2 for Case 02.

```sh
python3 hfr.py submit ../trial01 ../answer-1.md --round 1
python3 hfr.py submit ../trial01 ../answer-2.md --round 2
python3 hfr.py submit ../trial01 ../answer-3.md --round 3
python3 hfr.py status ../trial01 --json
```

Use `--round` so a retry cannot submit a stale answer to the next turn. Status rechecks all released inputs and the receipt chain.

- `awaiting_answer` identifies the open turn.
- `release_pending` means the answer was sealed but release was interrupted. Run `python3 hfr.py resume ../trial01`.
- `complete` means every answer is sealed. If verification fails, preserve the files for inspection.

## 5. Review and export

```sh
python3 review.py init ../trial01 ../review01.json
```

Fill in the form using the [review guide](GRADING.md), then check it and export the receipts.

```sh
python3 review.py check ../trial01 ../review01.json > ../report01.json
python3 hfr.py export ../trial01 ../receipts01.json
```

Inspect the report's case or edition, status and per-turn findings. A complete review can contain failed judgments. The default export includes run metadata and receipts and omits prompt, material and answer text. Add `--include-answers` only for a private copy. Keep the run and review form private because they contain answers or quotations.

Each receipt records byte counts, hashes, UTC time and the preceding digest. Save the chain head independently to detect later changes. Local hashes cannot establish authorship or prove isolation.

## 中文操作速查

1. 在仓库根目录执行第 1 节的演示和自检。演示使用教学样卷。
2. 六题附件都在包内。思科的四份会议实录单独打开。要在试答页内检索这四份实录，可运行 `python3 preview.py`，打开终端显示的本地网址。第一题使用 10 月稿全文，第二题使用两版全文和路演摘记。按第 2 节开题，把运行目录留在仓库外。
3. 每次实验新开独立会话。首轮发送题面原文并附上当轮材料，后续在原会话逐轮发送新问题。容器工具可选，模型接入由实验方负责。
4. 每轮将原答卷单独保存，按轮次提交。01、CSCO 和 M4 各三轮，02、FROG 和 AGLT 各两轮。
5. 交齐后生成人工评分表，填写引文和理由，再核验并导出回执。默认导出不含答卷正文。核对报告中的材料版本，只比较同题同版结果。
