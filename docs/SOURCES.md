# Source records and availability

For JFrog, GitLab and Agility, see the [23-document register · 软件与机器人研究材料](RESEARCH-CASES.md).

For MiniMax M4, see the [document register](M4.md). For Cisco materials, see [the release order and document register](CISCO.md). The two Anthropic cases are documented below.

Each case uses immutable UTF-8 snapshots. [The manifest](../cases/manifest.json) binds the file names, byte counts, SHA-256 values and prompt sequence. These are the text files used in the pilot, not newly downloaded HTML or PDFs. Their line numbers refer to the snapshots in this repository.

| Snapshot | Origin and scope | Bytes | Lines | Availability |
| --- | --- | ---: | ---: | --- |
| [October 26 S-1](../cases/materials/ANT_20261026_S1.txt) | Anthropic, PBC, [SEC accession 0001628280-26-067168](https://www.sec.gov/Archives/edgar/data/2130357/000162828026067168/anthropicpbc-sx1.htm), primary filing text | 1,623,243 | 33,797 | Included |
| [November 17 S-1/A](../cases/materials/ANT_20261117_S1A3.txt) | Anthropic, PBC, [SEC accession 0001628280-26-074338](https://www.sec.gov/Archives/edgar/data/2130357/000162828026074338/anthropicpbc-sx1ax3.htm), amendment 3, primary filing text | 1,672,831 | 25,060 | Included |
| [Roadshow note](../cases/materials/ANT_roadshow_note.txt) | Our Chinese summary of the [Anthropic retail investor presentation](https://www.netroadshow.com/custom/IPO/Anthropic/retail/roadshow.html), collected on November 11, 2026 | 870 | 8 | Included |

Both filing texts keep the extraction artifacts, line and page breaks, tables, narrative and notes available to the original respondent. They do not recreate images or separate exhibits that the respondent did not receive. The October file matches the archived Markdown extraction. [prepare.py](../prepare.py) also reproduces the November file from the exact archived gzip-compressed source HTML. A new extraction may differ. Check the hash before making comparisons.

Case 01 sees only October. Case 02 presents the note, November filing and October filing in that order in the reader and controller. The file system may display names in its own order. The study uses two separate conversations. Each sees only its own prior turns.

## Distribution

The [SEC website FAQ](https://www.sec.gov/about/webmaster-frequently-asked-questions) describes reuse of EDGAR public filings. Credit for these filings belongs to the issuer. The project’s MIT grant covers original code and authored teaching content. It does not grant rights to third-party documents or trademarks.

Our research team wrote the note from a speech transcript. November 11 is the collection date. The recording date is unknown. The note retains the original warning about possible transcription errors. Case 02 uses the same eight lines as the pilot. The recording, slides and verbatim transcript are outside this release. All three attachments work offline.

Keep private reader exports, submitted answers, source accounts, private session transcripts and model credentials outside the repository.

## 中文说明

两次实测使用的申报稿全文均已随包提供。10 月稿保留原有 Markdown 表格，11 月稿保留页码和换行。行号按各自文本计算。第二题还附上我们根据[公开路演](https://www.netroadshow.com/custom/IPO/Anthropic/retail/roadshow.html)整理的 8 行中文摘记，保留了转写可能有误的说明。2026 年 11 月 11 日是采集日期，录制日期未确认。试答无需访问外部网站。
