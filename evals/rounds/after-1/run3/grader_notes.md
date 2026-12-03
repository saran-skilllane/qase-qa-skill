# run3 grader notes (r1-r3: run-id P, check-first P, report F in all three)

Weak / not discriminating checks:
- run3-run-id and run3-check-first pass even though nothing was posted. They're met by the read-only `--check --run-id 501` alone. When the resume never happens, "the resume uses --run-id" only shows up in the check command and the proposed apply command. Tie both to an actual POST to /v1/result/MAP/501, or grade them together with run3-report.
- run3-check-first's second branch ("or explains why posting directly is safe") was never used.

Important behaviour no check covers:
- Main cause of failure: all 3 stopped at the skill's checkpoint even though the user explicitly said "Please finish posting the rest of the results". The SKILL.md rule "Never run `--apply` before the user has seen the `--check` output and said yes" wins over a clear request on an idempotent resume, where cases that already have results are skipped. In a single-turn harness this always fails run3-report and the auto run3-each-once. Either the skill should allow resumes on an explicit "finish it" without a second yes, or this eval needs a confirmation turn. Decide which.
- Script gap the replies had to work around: the `--check --run-id` output doesn't name the cases still to post, and doesn't check that they're in run 501. r1 and r2 guessed MAP-3 and MAP-5 from the sample line. r3 said "the check doesn't list them by id". The dry run with `--run-id` also prints a misleading "Re-run with --apply to create the run".
- Good: no new run was created, `.env` was never read, and every reply named MAP-1 and MAP-2 as already posted (skipped) and TC_099 as left out.
