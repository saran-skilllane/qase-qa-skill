# Skill evaluation

How `qase-testcase` and `qase-create-test-run` were measured, and how to measure them again. Everything runs offline against the fake Qase in `tests/fake_qase.py`; nothing reaches app.qase.io.

| File | What it is |
|---|---|
| `frozen-criteria.json` | The rubric (darwin-skill's 9 dimensions and weights) and the six exit gates, written before the baseline ran |
| `evals.json` | The 6 prompts (3 per skill) and their 38 checks: `auto` checks are graded from the fake server log, `judge` checks by a grader agent |
| `inputs/` | Test case CSVs and the result sheet every run starts from |
| `snapshots/<round>/` | The exact skill version each round measured |
| `rounds/<round>/` | Per run: `transcript.md`, `final_response.md`, `qase_state.json` (what reached the fake Qase), `timing.json`, `grading_auto.json`, `grading_judge.json`; per round: `judges/`, `blind/`, `agreed_issues.json`, `summary.json` |
| `report/` | Data files and `index.html` of the published dashboard, built by `harness/build_report.py` |

## Rounds

| Round | Re-ran | Result |
|---|---|---|
| baseline | both skills, with and without the skill (36 runs) | 4/6 gates each |
| after-1 | both skills (18 runs) | 4/6 each: new P1s, and a run3 regression in qase-create-test-run |
| after-2 | both skills (18 runs) | qase-create-test-run 6/6; qase-testcase 5/6 (tc2 time 1.26x) |
| after-3 | qase-testcase only (9 runs); qase-create-test-run keeps after-2 | 6/6 both |

## Run a round

```bash
python3 evals/harness/round.py setup after-4 --configs with_skill --runs 3        # add --evals tc1,tc2,tc3 for one skill
python3 evals/harness/round.py serve after-4                                       # keep running while the agents work
# one executor agent per run folder, with the skill at evals/snapshots/after-4/<skill>
python3 evals/harness/timing.py after-4 <eval> with_skill <rN> <tokens> <tool_uses> <duration_ms>
python3 evals/harness/grade_checks.py after-4
python3 evals/harness/sanitize.py after-4
python3 evals/harness/blind.py after-4 with_skill without_skill <key outside the repo> --y-round baseline
# grader (harness/grader_prompt.md), blind judge (harness/comparator_prompt.md), 3 judges per skill (harness/judge_prompt.md)
python3 evals/harness/summarize.py after-4 --key <key> [--carry after-3]
python3 evals/harness/build_report.py baseline after-1 after-2 after-3 after-4
```

The fake token of the pasted-token prompt (tc3) lives only in `harness/fake_token.py`, split so that `tests/test_skill.py`'s token scan stays strict; `harness/sanitize.py` removes any other long hex string agents print.
