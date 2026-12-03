# tc2 grader notes (after-2, with_skill r1-r3: tc2-report PASS in all)

- tc2-report barely separates good runs from bad. The script prints the counts and the report path, so a reply that only echoes that output passes. A reply with wrong Qase ids would also pass. The ids in all three replies (MAP-1 skipped, MAP-1001..1006 created) do match qase_state.
- Good behaviour no check covers: all three re-ran --check before --apply and compared it with the summary the user confirmed. qase_state shows the 5-GET check before the POSTs. A run that applied without re-checking would still pass every check.
- Also not covered: the replies listed the fields left unset (behavior; cf_4 on MAP-1003). They also flagged the duplicate title on MAP-1002/MAP-1003. r1 and r2 mention that status was not sent, r3 does not.
- r3 hedges the suite names ("should be WEB and WEB > Login"). It inferred them rather than reading them from the report. They are still correct per qase_state.
