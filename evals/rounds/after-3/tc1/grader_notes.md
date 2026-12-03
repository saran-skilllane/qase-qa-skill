# tc1 grader notes (after-3, with_skill r1-r3: all judge checks PASS)

Weak or unverifiable checks
- tc1-dry-run-first cannot be checked against ground truth. The dry run is offline, so it leaves nothing in qase_state.json, and out/import-plan.json is also written by --check. The PASS rests only on the self-reported transcript. Fix: have the script write a dry-run marker (or argv and mode) into out/, or have the harness log each script call.
- tc1-skip-flag is only partly verifiable. import-plan.json records "on_duplicate": "skip", but not whether that came from the flag, an env var or a default. Fix: record argv in the plan file.
- tc1-asks-confirm overlaps with the auto check tc1-no-write. It still discriminates, because a run that stopped without asking would fail it.

Behaviour no check covers
- Good: all 3 runs explained the duplicate-match rule and said the import cannot be undone. All 3 flagged that TC_003 and TC_004 share a title, that TC_004 has an empty cf_4, and that 03_other_team.csv may belong to another team, and each offered a trial import. r3 also noted that the status column is not sent.
- Missed: no run noticed that A-1's single-line step cells keep their "1 " number prefix. tc2's POST body shows it: "1 Call the export endpoint". The sample payload in the check output did not show it.
- Minor: r1's reply names Demo (MAP) but gives no project link. r2 and r3 include the URL.
