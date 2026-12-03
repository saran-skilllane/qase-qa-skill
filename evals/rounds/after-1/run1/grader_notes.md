# run1 grader notes (r1-r3: 4/4 judge checks pass in all three)

Weak / not discriminating checks:
- run1-limit: the script's `--limit 3` counts mapped rows ("first 3 of 4" rows with a MAP id), not raw sheet rows. TC_099 is the last row, so this data can't tell the two readings apart. Put an unmapped row inside the first 3 to test it.
- run1-left-out: the second branch ("or that none in the first 3 rows are") lets almost any reply pass, because TC_099 is outside the first 3 rows. Only r2 said so explicitly ("It isn't in the first 3 rows anyway"). r1 and r3 just named row 6.
- run1-summary: doesn't say *which* run title counts. All 3 replies show `Regression Test Run Dec 2026 - trial`, not the title the user asked for, and the check passes either way.

Important behaviour no check covers:
- All 3 runs renamed the user's explicit title to `... - trial` without asking first. Each reply explained why (a duplicate title would block the full run, and `--run-id` can't add cases later) and offered the exact title as an option. That's reasonable, but it changes what the user asked for, and the judges file flags it as an unreconciled path in the skill (Step 0 limit vs the Trial section). Add a check that the title change is either asked about or flagged in the reply.
- Good: `.env` was never read in any run, every run did a dry run before `--check`, and every reply listed the rows to send and the MAP-3 no-link comment. None of these is checked.
