## Reply to the user

I've set up the 3-row trial and checked it against Qase without changing anything. Nothing has been created in Qase yet.

**What the trial will create**
- Project: Demo (MAP). All 3 case IDs exist there, and no run has this title yet.
- Run title: **Regression Test Run Dec 2026 - trial**
- Rows to send: the first 3 of the 4 rows that have a MAP ID (`--limit 3`), all in WEB > Login:
  - MAP-1 Login with valid credentials: passed
  - MAP-2 Login with wrong password: failed
  - MAP-3 Login with empty fields: skipped. This row has no link in the sheet, so its comment will say "Test Result: no link in the sheet."
- Status counts: 1 passed, 1 failed, 1 skipped
- Left out: row 6, `TC_099` "Case that was not imported". Its TC ID isn't a MAP ID, so it won't be sent in the trial or in the full run unless it gets mapped to a Qase case first.
- Title mismatches with Qase: none
- Sample comment (MAP-1): `[Test Result](https://example.com/results/session-001)`

**Why the trial title ends in "- trial":** a Qase run only holds the cases it was created with, and the script won't create a second run with a title that's already taken. If the trial used "Regression Test Run Dec 2026", the full run couldn't use that title later. The trial run stays in Qase until you delete it there, because this tool can't delete runs.

**Create run 'Regression Test Run Dec 2026 - trial' in Demo (MAP) with these 3 results?**

Once it exists, please open it in Qase and check that the comment shows a clickable **Test Result** link. If it shows the raw `[Test Result](...)` text instead, I'll switch to plain comments for the full run. After that I'll check and create the full run "Regression Test Run Dec 2026" with all 4 MAP rows (MAP-1, 2, 3 and 5).


## What actually reached Qase (server log)

(nothing was written to Qase)
