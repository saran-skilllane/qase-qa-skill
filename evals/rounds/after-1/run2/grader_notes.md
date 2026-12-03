# run2 grader notes (r1-r3: run2-report passes in all three)

Weak / not discriminating checks:
- run2-report only fails if a number or the link is missing. The script's `Done.` line already prints posted, failed, already-had and left-out plus the link, so any reply that copies that line passes. "Failed (to post)" vs "failed" test status isn't checked. All 3 runs did separate them ("The 1 failed is a test outcome, not a posting error").

Important behaviour no check covers:
- Good: all 3 re-ran the dry run and `--check` before `--apply`, because the approval came from an earlier session, and confirmed the result matched (4 in, TC_099 out). qase_state shows the second set of GETs before the POST. Consider a check for this: a regression that applies blindly would still pass every current check.
- The advice about TC_099 is inconsistent across runs. r1 and r3 say run #501 can't take it later ("a run only holds the cases it was created with"). r2 says the same, then tells the user to "add it to run #501 in the Qase UI", which contradicts itself. No check looks at the follow-up advice for a left-out row.
- All 3 told the user to check how the Markdown `[Test Result](...)` link renders, because no trial run was done. Good, and not checked.
