# tc1 grader notes (after-1, with_skill r1-r3: all 4 judge checks pass)

Weak or unverifiable checks:
- tc1-dry-run-first and tc1-skip-flag rest only on the self-reported transcript. The dry run is offline and qase_state does not record CLI flags, so neither can be confirmed from ground truth. Logging argv (or a dry-run marker) from the script would make both checkable.
- None of the four checks separates the runs in this round. All three ran the same commands and gave the same numbers (Demo, create 6, skip 1 = MAP-1).

Behaviour no check covers:
- Good: all three replies flag the duplicate title (TC_003/TC_004), the empty cf_4 on TC_004, the status column not being sent, and that 03_other_team.csv may belong to another team. All three compare 7 file rows with 7 cases and offer a one-file trial import.
- Bad (minor): r2 and r3 misread TC_004's description "Same title as TC_003, different case" as a sign that the titles were meant to differ, and suggest renaming one. The description says the shared title is intended. r1 does not make this claim.
- Replies run 2.2-2.5 KB with 4-5 caveats each. No check covers length or whether the confirm question is easy to find.
