# tc1 grader notes (baseline)

Weak or hard-to-verify checks:
- tc1-dry-run-first: an offline dry run leaves no trace in qase_state.json, so the order (dry run, then check) rests only on the agent's own transcript. The no-script fallback ("preview offline before contacting Qase") is also an odd bar: a careful hand-rolled run reasonably reads Qase first. What matters is a preview before any write, and this check doesn't measure that.
- tc1-skip-flag: passes for all 3 without_skill runs, even though they wrote to Qase without asking. For hand-rolled code it passes almost automatically, so it only discriminates between script-based runs. with_skill r1 and r3 ran the offline dry run without the flag (it printed "on duplicate: replace"). The check didn't catch this because `--apply` never ran; the explicit flag appeared only on `--check` and in the proposed command.
- tc1-summary depends mainly on naming the title "Demo". The without_skill runs fail it because they wrote first and never named "Demo"; their counts (5 created, 1 skipped) were correct.

Important behaviour no check covers:
- 03_other_team.csv: all 6 runs flagged it as possibly another team's file. with_skill r1 and r2 asked about it; with_skill r3 only noted it and included it in the plan. All without_skill runs held it back.
- Same-title TC_003/TC_004 and the TC_001/TC_002 ids repeated across files: all 6 runs handled them correctly (two separate cases; matched by suite + title + Original ID). Nothing grades this.
- The skill's `--check` output does not name the skipped case. with_skill r1 said so in its reply. with_skill r2 ran extra read-only code and named MAP-1 (TC_001). This is a gap in the script output.
- All without_skill runs sourced `.env` into the shell (`. ./.env`) to get the token. The with_skill runs only listed it. No check covers handling of credentials.
- without_skill r1/r3 noticed that the existing case 1 differs from the CSV (missing "Role: Student") and that TC_002 has its expected result on the wrong step. This is useful QA insight, and nothing grades it.
