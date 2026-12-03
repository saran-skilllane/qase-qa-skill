## Reply to the user

I created the run **Regression Test Run Dec 2026** (#501) in project Demo (MAP) and posted all 4 results. None failed.

Link: https://app.qase.io/run/MAP/dashboard/501

Before creating it, I ran the dry run and the read-only check again. Nothing had changed since your review: the 4 case ids all exist in MAP, the sheet titles match the titles in Qase, and no run had this title yet.

| Case | Status | Comment |
|---|---|---|
| MAP-1 Login with valid credentials | passed | `[Test Result]` link |
| MAP-2 Login with wrong password | failed | `[Test Result]` link |
| MAP-3 Login with empty fields | skipped | "Test Result: no link in the sheet." |
| MAP-5 Update display name | passed | `[Test Result 1]` and `[Test Result 2]` links |

- **TC_099 is not in the run.** "All rows" covered every row that has a Qase id. TC_099 ("Case that was not imported") has no MAP-number id, so the script can't send it. If you want it in this run, import the case into Qase, put its MAP id in the sheet, and re-run with `--run-id 501`. Only that case will be posted, because cases that already have a result are skipped.
- **No attachments were uploaded.** The result links are in the comments only.
- **Please open one result in Qase and check that "Test Result" shows as a clickable link.** This hasn't been confirmed against a live workspace yet. If it shows as raw `[Test Result](...)` text, I can switch future runs to `--comment-style plain`, which puts each URL on its own line.
- **The run can't be deleted with this tool.** To remove it, delete it in the Qase UI.

The full report is in `<path>`.


## What actually reached Qase (server log)

- POST /v1/run/MAP: {"title": "Regression Test Run Dec 2026", "cases": [1, 2, 3, 5]}
- POST /v1/result/MAP/501/bulk: case 1=passed comment="[Test Result](https://example.com/results/session-001)"; case 2=failed comment="[Test Result](https://example.com/results/session-002)"; case 3=skipped comment="Test Result: no link in the sheet."; case 5=passed comment="[Test Result 1](https://example.com/results/session-005)\n\n[Test Result 2](https://example.com/results/session-005b)"
