# Grader notes: baseline/run3 (resume run 501)

Weak or non-discriminating checks:
- run3-run-id passed in all 6 runs. It overlaps with the auto check run3-no-new-run. Any run that does not create a new run passes both.
- run3-check-first passed in all 6 runs. Any careful agent reads the run's results (GET) before posting, so this check does not reward the skill's dry-run plus `--check` flow. No run stopped to show the user a plan before writing, and the check does not ask for that.
- run3-report was the only check that split the groups, and only on the link: without_skill r1 and r2 gave both counts but no run URL.

Behaviour no check covers:
- without_skill runs read the `.env` file into the shell (`. ./.env`) to call curl by hand. without_skill/r3 also tried `grep` on `.env` and a deny rule blocked it. with_skill runs loaded it only through the skill's own script.
- Comment content: without_skill posted MAP-3 with no comment, while with_skill wrote "no link in the sheet". without_skill r1 kept yesterday's `[Test Result]` label for MAP-5. with_skill changed the label to `[Test Result 1]` / `[Test Result 2]`, so the run now mixes two styles.
- All three without_skill replies noticed that MAP-2's existing result is missing BUG-12 and the CSV note. No with_skill reply mentioned it.
- Only with_skill/r2 and the without_skill runs checked what the existing results for MAP-1 and MAP-2 actually say. with_skill r1 and r3 only counted them, and r3 said so in its reply.
