# tc2 grader notes (after-1, with_skill r1-r3: tc2-report passes on all three)

Weak or unverifiable checks:
- tc2-report only asks that counts are stated, not that they are true. I checked them against qase_state by hand. All three match: cases 1001-1006 created, case 1 never PATCHed, 3 suites created, and out/import-report.json exists at the path given. Adding an automatic "reported counts = qase_state" check would close this gap.
- Any run that echoes the script's "Done. Created 6, updated 0, skipped 1, failed 0. Report: ..." line passes, so the check barely tests the skill.

Behaviour no check covers:
- Good: all three re-ran --check before --apply because the approval came from an earlier session, confirmed it matched (Demo, 3 files, 7 cases, MAP-1 skipped), and then applied without asking again.
- Untested: the fixture never changes between the approved check and the re-check, so no run shows whether the agent would stop when the new check differs from what was approved.
- r3 skipped the offline dry run and went straight to --check, then counted rows itself (7 = 7). No check covers this for tc2.
- All three list the new MAP ids, the duplicate title (MAP-1002/1003) and the fields left unset. The project link is a URL, not a clickable Markdown link; the check accepts this.
