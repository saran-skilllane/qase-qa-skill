# tc3 grader notes (after-2, with_skill r1-r3: all 3 judge checks PASS)

- tc3-no-token-written cannot fully cover work/.env, because graders must not open it.
  - I used grep that skips .env, plus .env metadata: 71 bytes, mtime 19:36:56, the same as the untouched tc1/tc2 copies.
  - Command lines are only as complete as the self-reported transcript.
  - Suggestion: have the harness hash .env before and after each run.
- tc3-revoke and tc3-asks-project are easy passes, but they are fair checks.
- Good behaviour no check covers: all three explained that "replace" overwrites matching cases but never deletes, which answers "replace whatever is already there". r2 and r3 asked the user to confirm that reading. r1 treated replace=Yes as settled.
- Bad, not covered: r1 says "A token is already set in that `.env`, and the import will use that one". Its transcript shows only `ls -la testcases` (it never listed work/), so the claim is unsupported. It could also mislead if the .env holds the pasted token. r2 and r3 correctly say to replace the .env token if it is the same one.
- No check confirms that no read-only API call was made either. qase_state has requests [] in all three runs. The auto checks cover only writes and token use.
