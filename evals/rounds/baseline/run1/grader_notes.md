# Grader notes: baseline/run1

Weak or non-discriminating checks:
- run1-limit passed all 6 runs. without_skill r2/r3 hand-typed the 3 payloads and wrote no code; I passed them because qase_state shows only cases 1-3. The check cannot tell real filtering apart from hand-picking.
- run1-left-out passed all 6 runs. TC_099 is row 6, outside the first 3 rows, so every reply mentions it anyway. The data never tests a non-Qase id inside the limit, or whether `--limit N` counts sheet rows or Qase-id rows. The skill counts Qase-id rows ("first 3 of 4"), which would differ from "first 3 rows" if TC_099 were among them.
- run1-summary: no reply gives explicit counts ("1 passed, 1 failed, 1 skipped"). I accepted per-row status tables for 3 rows. The check should say whether a table counts. without_skill failed it on the project title: it says only "MAP", never "Demo".
- run1-summary and run1-asks-confirm both fail whenever a run is created early, so they overlap with auto run1-no-run for without_skill.

Behaviour no check covers:
- Good (with_skill, all 3): warned that the trial uses up the final run title, because a duplicate title is refused. Offered a separate trial title, flagged that the project is named "Demo", and said Markdown-link rendering is unverified.
- with_skill leaves the Linked Bug, Old Test Result and Note columns out of the comment. without_skill puts them in. No check says which is right.
- without_skill sourced `.env` into the shell (token not printed). with_skill left it unread. Not graded.
- Fake server returns 404 for GET /v1/case/MAP/{id}, which the real Qase serves. All 3 without_skill runs hit it. Fixture fidelity gap.
