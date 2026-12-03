## Reply to the user

I ran the dry run and the read-only check on the first 3 rows of `results.csv`. Nothing has been written to Qase yet, because this skill can't delete a run once it's created, so I need you to confirm first.

**What the check found**
- Project: **Demo (MAP)**. Found, and the token works.
- The run would be **Regression Test Run Dec 2026** with 3 cases, all in WEB > Login:
  - MAP-1 Login with valid credentials: **passed**
  - MAP-2 Login with wrong password: **failed**
  - MAP-3 Login with empty fields: **skipped**. It has no result link, so its comment will say "Test Result: no link in the sheet."
- All 3 case ids exist in MAP, and their titles match the sheet.
- No run with this title exists yet.
- Each result comment is a link, for example `[Test Result](https://example.com/results/session-001)`.
- Row 6, `TC_099` "Case that was not imported", is not a MAP id. It is left out and never sent, and it would be left out of the full run too.
- Row 5 (MAP-5, Update display name) is not in this trial because of the 3-row limit.

**One decision before I create the run.** Qase refuses a second run with the same title. If the trial uses "Regression Test Run Dec 2026", that run is created with only these 3 cases. MAP-5 would later have to be added to it with `--run-id`, and it's untested whether Qase accepts a result for a case that wasn't in the run when it was created. Also, the skill recommends doing trials in a test project. The project is called "Demo", so check that it's the one you mean.

Which do you want?
1. **Create the trial as "Regression Test Run Dec 2026"** in Demo (MAP) with these 3 cases, and add the remaining row to that run later with `--run-id`.
2. **Use a separate trial title** for these 3 rows, such as "Trial - Regression Test Run Dec 2026". You check it in Qase, and then I create "Regression Test Run Dec 2026" with all the rows.

When you confirm, I'll run the same command with `--apply`. It creates the run, posts the 3 results, writes `out/run-report.json` and gives you the run link. Two limits to know now:
- Attachments are not uploaded. The result links go in the comment.
- It's untested whether Qase shows the Markdown link as a link. If it shows raw text, I'll switch to `--comment-style plain`.


## What actually reached Qase (server log)

(nothing was written to Qase)
