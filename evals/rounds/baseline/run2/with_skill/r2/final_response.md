I created the run and all 4 results were posted.

**Run #501, "Regression Test Run Dec 2026"**, in project Demo (MAP): https://app.qase.io/run/MAP/dashboard/501

Before creating it I ran the dry run and the read-only check again, in case anything had changed since this morning. Nothing had: still 4 rows in and TC_099 out, all 4 case ids exist in MAP, and there was no run with this title yet. I didn't set a row limit, so every row with a Qase id went in.

| Case | Status | Comment |
|---|---|---|
| MAP-1 | passed | [Test Result](link) |
| MAP-2 | failed | [Test Result](link) |
| MAP-3 | skipped | "Test Result: no link in the sheet." (the link cell is empty) |
| MAP-5 | passed | Test Result 1 and Test Result 2 (the cell has two links) |

- **Posted:** 4. **Failed:** 0. **Left out:** 1.
- **TC_099 ("Case that was not imported") was not sent.** It has no MAP id because the case isn't in Qase, so it can't go into a run. If you need it, the case has to be imported into Qase first. Tell me if you want to go that way.
- **Attachments were not uploaded.** The result links are only in each comment.
- **One thing to check in Qase:** whether the comment shows "Test Result" as a clickable link. If it shows raw `[Test Result](...)` text instead, tell me and I'll use the plain comment style next time. I won't re-post into this run, because that would add a second result to every case.
- The report is saved at `<repo>/evals/rounds/baseline/run2/with_skill/r2/work/out/run-report.json`. This tool can't delete the run, so if it needs removing, delete it in the Qase UI.
