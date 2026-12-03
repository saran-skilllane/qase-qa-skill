Run 501 is finished: the last 2 results are posted, so all 4 cases in `results.csv` now have a result in Qase. Nothing was posted twice and no new run was created.

https://app.qase.io/run/MAP/dashboard/501

| Case | Status | What happened |
|---|---|---|
| MAP-1 Login with valid credentials | passed | already posted yesterday, skipped |
| MAP-2 Login with wrong password | failed | already posted yesterday, skipped |
| MAP-3 Login with empty fields | skipped | posted today; the comment says "Test Result: no link in the sheet." |
| MAP-5 Update display name | passed | posted today; the comment has links "Test Result 1" and "Test Result 2" |
| TC_099 Case that was not imported | – | left out: it has no Qase id, so it was never sent |

Before posting, I confirmed that run #501 in project MAP ("Demo") is titled 'Regression Test Run Dec 2026'. No other run has that title, and it held exactly 2 results, as yesterday's output said. A check after posting shows all 4 cases with a result and 0 failures. The summary is saved in `out/run-report.json` in your project folder.

Things to know:
- I didn't open MAP-1 and MAP-2 again. The script only checks that a case already has a result, not what that result says.
- Please open MAP-5 in the run and check that the result links show as clickable "Test Result" links. If they show up as raw `[Test Result](...)` text, tell me and future uploads will use plain links (`--comment-style plain`). Re-running into run 501 would skip these cases, because they already have a result.
- Attachments were not uploaded; the result links are in the comments.
