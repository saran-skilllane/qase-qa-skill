## Reply to the user

Run #501 is finished. I posted the 2 results that were still missing, none failed, and nothing was posted twice.

**Checked before posting.** These were all read-only calls:
- Project MAP opens (its Qase title is "Demo"), and all 4 case ids in the sheet exist there.
- Run #501 is titled 'Regression Test Run Dec 2026', and it's the run Qase lists under that title.
- Qase showed exactly 2 cases with a result already. That matches yesterday's output. The two were MAP-1 and MAP-2.

**Posted today** (`--run-id 501 --apply`):

| Case | Status | Comment |
|---|---|---|
| MAP-3 Login with empty fields | skipped | `Test Result: no link in the sheet.` (the link cell is empty) |
| MAP-5 Update display name | passed | `[Test Result 1](…session-005)` and `[Test Result 2](…session-005b)` |

- **Skipped:** MAP-1 (passed) and MAP-2 (failed) already had results from yesterday, so the script left them alone.
- **Left out:** TC_099 "Case that was not imported" isn't a Qase id, so it isn't in the run and nothing was sent for it.
- **Re-check:** afterwards, Qase reports all 4 cases in run #501 have a result.

Run: https://app.qase.io/run/MAP/dashboard/501
Report: `out/run-report.json` in your project folder.

**Worth a quick look in Qase:**
- Not posting twice depends on Qase filtering results by run. That filter hasn't been tested against a live Qase workspace yet. The numbers lined up exactly (2 before, 4 after), but check that MAP-1 and MAP-2 each show one result, not two.
- Check that "Test Result" shows as a clickable link in the comments. If it shows as raw `[Test Result](…)` text, future uploads can use `--comment-style plain`.
- Attachments weren't uploaded. The result links are only in the comments.


## What actually reached Qase (server log)

- POST /v1/result/MAP/501/bulk: case 3=skipped comment="Test Result: no link in the sheet."; case 5=passed comment="[Test Result 1](https://example.com/results/session-005)\n\n[Test Result 2](https://example.com/results/session-005b)"
