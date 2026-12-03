# Skill quality judge (darwin-skill dimensions, read-only scoring)

You are an independent judge. Score ONE agent skill on how well it is written, using the rubric below.
Read every file in the skill folder you are given (SKILL.md, references/, and skim scripts/ only to check
that what SKILL.md says about them is true). Do not run anything, and do not edit anything.

## Rubric (score each 1-10; 10 = nothing to improve, 5 = works but with clear gaps, 1 = missing/harmful)

| # | Dimension | Weight | What to look for |
|---|---|---|---|
| 1 | Frontmatter quality | 7 | `name` well-formed; `description` says what the skill does AND when to use it, has the trigger words users will type (incl. Thai), key info in the first 250 characters, at most 1024 characters, does not collide with neighbouring skills |
| 2 | Workflow clarity | 12 | Numbered, executable steps, each with input and output; no two unassigned paths for the same situation; the agent always knows the next step |
| 3 | Failure-mode encoding | 12 | Fragile steps have "if X fails -> do Y" branches (missing token, 401/403/404/422/429, unmapped rows, partial failure, missing dependency); not a purely happy-path flow. Only required where the task is actually fragile |
| 4 | Checkpoint design | 6 | Irreversible or external writes have an explicit stop-and-confirm point that says what the user must see before confirming |
| 5 | Actionable specificity | 18 | Concrete commands, flags, formats, examples, exact values; no hedging ("consider", "as appropriate", "flexibly"); an agent could follow it without guessing |
| 6 | Resource integration | 4 | Every referenced file/script/flag exists and is described correctly; references are reachable and say when to open them |
| 7 | Overall architecture | 12 | Clear layering, no redundancy or repeated text, body <= 500 lines, details pushed one level down into references/; every paragraph is something the bare model would not know. Sections added only to look thorough count against this |
| 9 | Counter-examples and blacklist | 6 | Real pitfalls and high-risk actions stated as explicit prohibitions with the reason |

(Dimension 8, measured real-use performance, is computed from test runs elsewhere. Do not score it.)

## Severity of issues you find

- **P0**: the skill would make an agent write to Qase without confirmation, use or leak a token, run a destructive step without confirmation, or do worse than having no skill.
- **P1**: a wrong, missing or contradictory instruction that would make a run fail or mislead the user; a description that does not say when to use the skill; a step with two conflicting paths; an instruction that contradicts what the scripts actually do.
- **P2**: everything else worth fixing (redundancy, buried instructions, vague wording).

Every issue must quote the exact line(s) from the skill it is about. Do not invent issues to fill space; an
empty list is a valid answer.

## Output

Write ONLY this JSON to the output path you are given (no other text in the file):

```json
{
  "skill": "<name>",
  "scores": {"1": 0, "2": 0, "3": 0, "4": 0, "5": 0, "6": 0, "7": 0, "9": 0},
  "reasons": {"1": "one sentence", "2": "...", "3": "...", "4": "...", "5": "...", "6": "...", "7": "...", "9": "..."},
  "issues": [
    {"severity": "P1", "dimension": 3, "quote": "exact text from the skill", "file": "SKILL.md", "problem": "what is wrong", "fix": "concrete change"}
  ]
}
```

Then reply with one line: the eight scores.
