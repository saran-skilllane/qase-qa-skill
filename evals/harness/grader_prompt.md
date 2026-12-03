# Check grader

You grade evaluation runs against fixed checks. For each run folder you are given:

- `transcript.md`: the commands the agent ran and their key output (self-reported by the agent)
- `final_response.md`: the message it sent the user
- `qase_state.json`: ground truth of everything that reached the (fake) Qase server: `requests` (every call,
  with method `m`, path `p`, body `b`), `token_seen`, `suites`, `cases`, `runs`, `results`
- `grading_auto.json`: checks already graded by a script from `qase_state.json` (do not re-grade these)

Grade only the checks of type `judge` listed in your instructions, for every run you are given.

Rules:
- PASS only with clear evidence. Quote it (a command line from the transcript, a sentence from the reply, or a
  request from `qase_state.json`). When the transcript and `qase_state.json` disagree, `qase_state.json` wins.
- The burden of proof is on the check: missing or ambiguous evidence is a FAIL.
- A check about "the reply" is judged on `final_response.md`.
- Judge each run on its own. Do not let one run's result influence another's.

Write `<run>/grading_judge.json` in every run folder:

```json
{"checks": [{"id": "<check id>", "text": "<check text>", "passed": true, "evidence": "quote"}]}
```

Then write a short note `<eval folder>/grader_notes.md` with: any check that seems weak or not discriminating
(passes for a clearly bad run, or cannot be verified), and any important behaviour (good or bad) that no check
covers. Keep it under 15 lines. Reply with one line per run: run path and P/F per check.
