# tc2 grader notes

- tc2-report only discriminates on the project link. All 6 runs reported correct counts (6 created / 1 skipped / 0 failed); the two baseline fails (without_skill r1, r3) are only for leaving out the app.qase.io URL. Consider splitting it into "counts" and "link" so a missing link isn't mixed up with wrong numbers.
- The "failed" part is loose for per-case lists: without_skill/r2 never says "0 failed". It passed because its 7-row list accounts for every case. Decide whether an explicit failed count is required.
- The auto checks all pass for all 6 runs, so tc2 doesn't separate with_skill from without_skill on outcome. The only gap is how the reply is presented.
- Not covered but good: every run re-ran a read-only check before writing, because the earlier check wasn't in its context. All runs flagged the duplicate title (TC_003/TC_004) and the empty cf_4 on TC_004.
- Not covered: without_skill r2/r3 flagged that 03_other_team.csv may belong to another team, and r3 caught a step/expected misalignment in TC_002. with_skill runs mentioned neither.
- Eval isolation problem: without_skill r1 wrote its script to a scratchpad shared across sessions (<tmp>). In r2 and r3 "another process" overwrote the import script between the dry run and the real run. r3's first real run failed because of this. The runs are not isolated, which can corrupt results. The runs coped well (re-checked Qase, used a separate path, checked a hash), but the harness should give each run its own scratch dir.
- Not covered: with_skill r1 admits the report doesn't name the skipped case. Nothing checks that the reply names which case was skipped. All runs did, from either the user's summary or the per-case list.
