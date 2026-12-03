## Reply to the user

I created the run in Qase and posted all 4 results. TC_099 is not in it, as in the plan you reviewed.

Your earlier check wasn't in this session, so I ran the dry run and `--check` again before creating anything. The results matched what you reviewed: project **Demo (MAP)**, 4 cases, all 4 found in MAP, sheet titles match the Qase titles, and no run with this title existed yet.

**Run #501 – Regression Test Run Dec 2026**
https://app.qase.io/run/MAP/dashboard/501

| | |
|---|---|
| Results posted | 4: MAP-1 passed, MAP-2 failed, MAP-3 skipped, MAP-5 passed |
| Failed to post | 0 |
| Left out | 1: TC_099 "Case that was not imported" (row 6) |

- **About TC_099:** I took "all rows" to mean no trial limit. TC_099 couldn't be included because it has no Qase id, so there is no Qase case to attach a result to. To add it later:
  1. Import the case into Qase and put its `MAP-…` id in the sheet.
  2. Add that case to run #501 in Qase.
  3. Run the same command again with `--run-id 501 --apply`. The 4 cases that already have a result are skipped, so nothing is posted twice.
- **Comments:** each result has `[Test Result](url)` as a link. MAP-5 has two links (Test Result 1 and 2). MAP-3 has no link in the sheet, so its comment says so.
- **Attachments:** none were uploaded. The links are only in the comments.
- **Please check one comment in Qase.** We haven't yet confirmed that Qase shows the Markdown link as a link. If it shows the raw text, we can use `--comment-style plain` next time. Posting again into #501 would add a second result to every case, so I'd leave this run as it is.

The run report is at `<path>`.


## What actually reached Qase (server log)

- POST /v1/run/MAP: {"title": "Regression Test Run Dec 2026", "cases": [1, 2, 3, 5]}
- POST /v1/result/MAP/501/bulk: case 1=passed comment="[Test Result](https://example.com/results/session-001)"; case 2=failed comment="[Test Result](https://example.com/results/session-002)"; case 3=skipped comment="Test Result: no link in the sheet."; case 5=passed comment="[Test Result 1](https://example.com/results/session-005)\n\n[Test Result 2](https://example.com/results/session-005b)"
