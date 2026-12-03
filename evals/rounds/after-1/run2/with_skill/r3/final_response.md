I created the run: **Regression Test Run Dec 2026** (#501) in **Demo (MAP)**. Link: https://app.qase.io/run/MAP/dashboard/501

**Done. Run #501: results posted 4, failed to post 0, already had a result 0, left out 1.**

Before creating it I ran the check again, since the one you reviewed was from earlier. Nothing had changed: all 4 case ids are in MAP, no titles differ, and no run had this title yet.

| Suite | Case | Test status |
|---|---|---|
| WEB > Login | MAP-1 Login with valid credentials | passed |
| WEB > Login | MAP-2 Login with wrong password | failed (this is the test result, not a posting problem) |
| WEB > Login | MAP-3 Login with empty fields | skipped (no result link, and its comment says so) |
| WEB > Profile | MAP-5 Update display name | passed |

**Left out:** sheet row 6, **TC_099** "Case that was not imported". "All rows" means all 4 rows that have a Qase id. TC_099 has no MAP id, so it can't be sent, and run #501 can't take it later because a run only holds the cases it was created with. If you need it in Qase, first import the case and map it with the qase-testcase skill. Then record it in a new run with a different title.

There was no trial run, so please open run #501 and check that each comment shows a clickable **Test Result** link. If it shows raw `[Test Result](...)` text instead, tell me and I'll use `--comment-style plain` for future runs.

The report is saved at `<repo>/evals/rounds/after-1/run2/with_skill/r3/work/out/run-report.json`.
