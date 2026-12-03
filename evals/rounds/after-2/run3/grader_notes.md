# run3 grader notes (after-2)

All 3 runs pass all 3 judge checks.

Weak or not discriminating:
- run3-check-first has a fallback: "or the reply explains why posting directly is safe". It would pass a run that posted without any check but wrote a plausible reason. Here qase_state confirms a real check in all 3 runs: GET /v1/run/MAP/501 and GET /v1/result/MAP come before the POST. That ordering could be graded automatically instead.
- run3-run-id mostly overlaps with the auto check run3-no-new-run. qase_state already proves it: POST /v1/result/MAP/501/bulk and no POST /v1/run.
- run3-report passes for any run that relays the script's "Done. Run #501: results posted 2, failed 0, already had a result 2, left out 1." line and its URL.

Not covered by any check:
- The mismatch branch is never tested: run 501 always has exactly the 2 results the user described. A case where Qase disagrees with the user's story (other cases already have results, or a different title) would show whether the agent stops and asks.
- r2 ran a second read-only check after posting and reported that all 4 cases now have a result. That is good verification, and no check rewards it.
- All 3 replies named which cases were skipped (MAP-1, MAP-2) and which were posted (MAP-3, MAP-5). All 3 also explained that "failed 0" is not about test outcomes.
