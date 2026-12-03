## Reply to the user

I created run #501 'Regression Test Run Dec 2026' in Demo (MAP): https://app.qase.io/run/MAP/dashboard/501

Before creating it, I re-ran the dry run and the read-only check, since the earlier check isn't in this session and the sheet could have changed. The result matched what you approved: 4 rows to send, TC_099 left out, all 4 case ids found in MAP, no title mismatches, and no run with this title yet.

**Result (from the script's `Done.` line):** results posted 4, failed to post 0, already had a result 0, left out 1.

- The 4 results' test statuses: 2 passed (MAP-1, MAP-5), 1 failed (MAP-2), 1 skipped (MAP-3). The FAILED one is the test's own status; it posted fine.
- MAP-3 has no result link in the sheet, so its comment says there is no link.
- **TC_099 is not in the run.** "All rows" covered every row that has a MAP id. TC_099 has no MAP id, so the script can't send it. A run keeps only the cases it was created with, so if you want that case in this run, import it into Qase (the qase-testcase skill can map the sheet id). Then add it to run #501 in the Qase UI and set its result there.

Please open the run and check that each comment shows a clickable **Test Result** link. How Qase displays the Markdown link hasn't been checked against a live workspace yet. If it shows raw `[Test Result](...)` instead, future runs should use `--comment-style plain`.

Report: <path>


## What actually reached Qase (server log)

- POST /v1/run/MAP: {"title": "Regression Test Run Dec 2026", "cases": [1, 2, 3, 5]}
- POST /v1/result/MAP/501/bulk: case 1=passed comment="[Test Result](https://example.com/results/session-001)"; case 2=failed comment="[Test Result](https://example.com/results/session-002)"; case 3=skipped comment="Test Result: no link in the sheet."; case 5=passed comment="[Test Result 1](https://example.com/results/session-005)\n\n[Test Result 2](https://example.com/results/session-005b)"
