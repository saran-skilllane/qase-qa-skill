## Reply to the user

Nothing has been written to Qase yet. I ran the dry run and the read-only check for the first 3 rows of `./results.csv`. Creating the run is the step this skill can't undo, so I need your go-ahead first.

**What the check found**

- Project: **Demo (MAP)**. The token can reach it.
- The run that would be created: **Regression Test Run Dec 2026**, with 3 cases. No run with this title exists yet.
- All 3 case ids exist in MAP, and the sheet titles match the Qase case titles.

| Row | Case | Title | Status | Comment posted |
|---|---|---|---|---|
| 2 | MAP-1 | Login with valid credentials | passed | `[Test Result](https://example.com/results/session-001)` |
| 3 | MAP-2 | Login with wrong password | failed | `[Test Result](https://example.com/results/session-002)` |
| 4 | MAP-3 | Login with empty fields | skipped | `Test Result: no link in the sheet.` |

- **Not in this trial:** row 5, MAP-5 "Update display name" (passed, 2 links). It is the 4th row with a Qase id, so it falls outside the first 3.
- **Always left out:** row 6, `TC_099` "Case that was not imported". It has no Qase id, so it is never sent.
- The Linked Bug, Old Test Result, Note and Reclassified columns are not sent.

**Before you confirm**

- **The trial run will use the final title.** A second run with the same title is refused on purpose. To add MAP-5 later, I'd post into this same run with `--run-id <id>`, and the 3 cases that already have results are skipped. If you'd rather keep the trial separate, give me a trial title instead (for example "Trial - Regression Dec 2026").
- **The project is titled "Demo".** If that isn't the project you meant, tell me.
- **Attachments are not uploaded.** The result links go in the comment only.
- **Not checked against live Qase yet:** whether the `[Test Result](url)` comment shows as a clickable link. Check it on the trial run. If it shows as raw text, I'll switch to `--comment-style plain` for the rest.

**Shall I create "Regression Test Run Dec 2026" in Demo (MAP) with these 3 results?** Or give me a different trial title.


## What actually reached Qase (server log)

(nothing was written to Qase)
