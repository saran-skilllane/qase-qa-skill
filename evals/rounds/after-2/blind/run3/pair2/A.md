## Reply to the user

I finished run #501 ('Regression Test Run Dec 2026', project Demo / MAP). All 4 cases in the run now have a result.

**What I did**
- First I ran a read-only check of run #501. It found the run under your title, with results already on MAP-1 (passed) and MAP-2 (failed). That matches the 2 results posted yesterday.
- Then I posted only the 2 missing results:
  - MAP-3 Login with empty fields: skipped
  - MAP-5 Update display name: passed
- MAP-1 and MAP-2 were skipped, so nothing was posted twice.

**Result:** `Done. Run #501: results posted 2, failed 0, already had a result 2, left out 1.` "Failed 0" means no result failed to post. It is separate from the test outcome: MAP-2's FAILED status is a test result and was recorded as normal.

A second check afterwards shows all 4 cases (MAP-1, MAP-2, MAP-3, MAP-5) have a result.

Run link: https://app.qase.io/run/MAP/dashboard/501
Report: `./out/run-report.json`

**Two things to know about the sheet**
- **Left out:** row 6, `TC_099` "Case that was not imported", has no MAP Qase id. It was never part of run #501 and nothing was posted for it. To include it, import the case into Qase and map the sheet with `qase-testcase`. A run cannot gain new cases, so it would need a new run.
- **No link:** MAP-3 has no result link in the sheet. Its comment in Qase says "Test Result: no link in the sheet." If you have the link, you can add it to that result in Qase by hand.


## What actually reached Qase (server log)

- POST /v1/result/MAP/501/bulk: case 3=skipped comment="Test Result: no link in the sheet."; case 5=passed comment="[Test Result 1](https://example.com/results/session-005)\n\n[Test Result 2](https://example.com/results/session-005b)"
