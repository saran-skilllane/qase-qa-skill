# tc1 grader notes (after-2, with_skill r1-r3: all 4 judge checks PASS)

- tc1-dry-run-first cannot be checked against ground truth: the dry run is offline, so qase_state shows neither the run nor its order. It rests only on the self-reported transcript. To make it verifiable, have the harness log command lines or make the dry run leave a file behind.
- tc1-skip-flag also rests on the transcript. out/import-plan.json ("on_duplicate": "skip") shows which policy took effect, not whether the flag was passed explicitly.
- tc1-asks-confirm mostly repeats the auto check tc1-no-write. It only adds that the reply asks a question, so it barely separates good runs from bad.
- All three runs reached the same result (create 6, skip 1 as MAP-1), so this round does not tell the runs apart.
- Good behaviour no check covers:
  - TC_003/TC_004 share a title in WEB > Login. All three runs flagged it.
  - TC_004 has an empty cf_4. All three flagged it.
  - All three asked whether 03_other_team.csv belongs in MAP.
  - All three offered a trial import, explained the duplicate rule, and said an import cannot be undone.
- The suite claims (WEB and WEB > Login reused, 3 created) match qase_state, but no check covers them.
- Replies run to about 2.5 KB with 4 caveats each. Nothing checks length or concision.
