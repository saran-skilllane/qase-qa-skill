# run2 grader notes (after-2)

All 3 runs pass run2-report.

Weak or not discriminating:
- run2-report passes for any run that relays the script's last lines ("Done. Run #501: results posted 4, failed 0, already had a result 0, left out 1." plus the dashboard URL). It cannot tell a careful run from one that pastes the output.

Not covered by any check:
- All 3 runs re-ran `--check` and compared it with the confirmed summary before `--apply`. qase_state shows a second set of GET project/case/run before the POST in every run. A run that applied blindly would still pass every auto and judge check. Suggest an auto check: a read-only GET set comes before POST /v1/run in this turn.
- The "check differs from what the user confirmed, so stop and ask" branch is never tested, because the sheet and Qase always match.
- All 3 replies explained that "failed to post: 0" is not MAP-2's FAILED test status. This prevents a likely misreading. No check covers it.
- r2 reply overclaims a little: it says TC_099 "isn't in Qase". The script only knows that the TC ID is not mapped.
