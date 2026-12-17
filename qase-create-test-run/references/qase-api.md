# Qase API notes for test runs and results

Sources: developers.qase.io (create-run, create-result, create-result-bulk, upload-attachment). Re-check when Qase publishes a new API version.

| Purpose | Call |
|---|---|
| Validate project | `GET /project/{code}` |
| All cases of the project (existence + title check) | `GET /case/{code}?limit=100&offset=N` |
| Existing runs (same-title guard) | `GET /run/{code}?limit=100&offset=N` |
| One run (`--run-id`) | `GET /run/{code}/{id}` |
| Create run | `POST /run/{code}` body `{title, cases:[ids], description?, tags?, environment_id?, milestone_id?}` -> `result.id` |
| Results already in a run (`--run-id` resume) | `GET /result/{code}?run={id}` |
| Post results | `POST /result/{code}/{run_id}/bulk` body `{"results":[{case_id, status, comment}]}`; max 200 per call (413 above); the script sends 100 |

Result `status`: `passed`, `failed`, `blocked`, `skipped`, `invalid` (custom statuses exist in Qase but are not used here). Other documented result fields not used: `time_ms`, `defect`, `attachments` (list of hashes from `POST /attachment/{code}`, up to 32 MB per file, 20 files per request), `steps`, `stacktrace`, `param`.

Errors: 429 is retried for every request, 5xx and network errors only for reads (honours `Retry-After`); a POST that gets a 5xx or loses its connection is not sent again, because Qase may have created the run or saved the results (`was not sent again` in the error); 413 splits the batch; other 4xx re-send the batch one by one; 401 / 403 / 404 stop at once; 507 on attachments means the workspace storage is full.

## Assumptions to verify on the first real run

1. `POST /run/{code}` returns `result.id` (the docs do not show the response body).
2. `GET /result/{code}` accepts the filter `run` and returns `case_id` on each entity (used only to skip results that already exist when `--run-id` is given; if the call fails the script stops instead of guessing).
3. A result can be posted for every case listed in the run, and the comment is accepted, and Qase renders the Markdown link `[Test Result](url)` as a clickable link. If it shows the raw text, run with `--comment-style plain`.
4. The workspace has no required custom field on runs (a required one would make run creation fail with 422; the message names the field).

The qase-testcase importer showed that a local fake cannot catch a field Qase rejects (`isToBeAutomated`), so do the 3-5 row trial run (own trial title, `--limit`) before the first full run.
