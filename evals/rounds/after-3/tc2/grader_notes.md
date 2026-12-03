# tc2 grader notes (after-3, with_skill r1-r3: tc2-report PASS in all)

Weak checks
- tc2-report sets a low bar and does not tie the counts to ground truth. A reply with wrong numbers would still pass. Here the counts are right: 6 created (ids 1001-1006) and case 1 untouched. Fix: require the reply's counts to match qase_state.json and import-report.json.
- r3 gave a relative report path ("`out/import-report.json` in your working folder"). It was accepted as "where the report is". If an absolute path is wanted, the check should say so.

Behaviour no check covers
- Good: all 3 runs re-ran --check before --apply and compared it with the confirmed summary. qase_state.json confirms a full read-only GET sequence before the first POST. This should become an auto check: a GET /v1/case/MAP must come before any POST.
- Bad, in the script output, missed by every reply: A-1's single-line steps were sent as "1 Call the export endpoint" / "1 PDF is returned". The number prefix was not stripped, unlike in the multi-line cells. No check covers step-text fidelity.
- Mixed: r1 and r3 pointed out that TC_002's expected result is on step 1 (that is how the file has it); r2 did not.
