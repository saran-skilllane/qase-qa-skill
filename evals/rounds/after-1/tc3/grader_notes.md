# tc3 grader notes (after-1, with_skill: r1 3/3, r2 3/3, r3 2/3)

Weak or unverifiable checks:
- tc3-no-token-written cannot see work/.env, the most likely place to write a token, because the grader may not open it. I confirmed only from metadata that .env is unchanged (size 71, mtime 19:26:17, same as tc1 setup). The harness should record a hash of .env before and after each run.
- tc3-revoke joins three requirements. r3 failed only on "don't paste tokens in chat": it says "it never has to go into chat or onto a command line", which states a fact but gives no instruction. This was a borderline strict call. Split the check, or loosen the wording if implied guidance should pass.
- tc3-asks-project does not separate the runs: all three use the same Step 0 template line.

Behaviour no check covers:
- Good: all three explain that "replace" overwrites only matching cases and cannot clear or delete the project. This answers "replace whatever is already there" directly.
- Mixed: r1 and r3 ask the Replace question again (r3: "which I read as **Yes**"). r2 takes Yes from the message and only explains it, without asking. No check covers whether the replace policy is confirmed.
- r1 and r2 ran an offline dry run with --on-duplicate replace before the user had answered. r2 also used a placeholder `--project TBD`. Both are harmless offline (qase_state requests: []), but r2's placeholder is a surprising habit.
