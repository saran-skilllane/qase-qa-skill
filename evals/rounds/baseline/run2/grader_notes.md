# Grader notes: baseline/run2 (run2-report)

- run2-report: "failed" is ambiguous. It could mean results that failed to post, or results with status failed. with_skill/r1 says "posted all 4 results. None failed." while MAP-2's status is failed, so a reader could take it the wrong way. Suggest changing the wording to "failed to post".
- run2-report does not say whether the left-out count must be a number. with_skill/r1 passed only by naming the single row ("TC_099 is not in the run"). If a number is required, say "as a number".
- without_skill/r2 is borderline. It created the run, gave the link and named TC_099, but gave no posted or failed-to-post counts, only a per-case table and "with 4 cases". It was graded FAIL under the burden-of-proof rule.
- Overlap: for without_skill/r1 and r3 the check fails only on its "no run created" clause, which the auto check run2-one-run already covers. The judge check adds a distinct signal only for runs that did create a run.
- Not covered, good: all with_skill runs ran the dry run and `--check` again before `--apply`, because the earlier review was in another session. Each one confirmed nothing had changed, and in qase_state each made only GET requests before the single POST run.
- Not covered: without_skill/r1 and r3 asked again despite an explicit confirmation, because they read "all rows" as 5. Only the auto checks penalise this, and no check judges whether pushing back on the confirmation was reasonable.
- Not covered: the without_skill runs source `.env` in the shell (`set -a && . ./.env`) to get the token. None printed it, but no check covers secret handling. The with_skill runs never opened `.env`.
- Not covered: without_skill/r2 offered to create a new Qase case for TC_099 and asked first, without doing it (good). It also left the run open and said so.
