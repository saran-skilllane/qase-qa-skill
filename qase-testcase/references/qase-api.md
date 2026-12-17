# Qase API notes used by import_to_qase.py

Sources: developers.qase.io and the official generated client `qase-api-client` 2.0.14 (model definitions inspected). Re-check these when Qase publishes a new API version.

## Basics

- Base URL: `https://api.qase.io/v1` (override with `QASE_API_BASE` or `--base-url`; https only, and a host outside `qase.io` prints a warning because the token is sent to it).
- Auth: header `Token: <API token>`. Tokens are created on the API tokens page of the Qase app and have the rights of their owner's workspace role.
- Rate limits are per workspace, shared by all tokens: Free 150/min (burst 25 per 10 s), Startup 300/min, Business 600/min, Enterprise 1000/min (burst 166). HTTP 429 carries `Retry-After`; the client honours it.
- HTTP 413 on a bulk call means the request is too large; the importer halves the batch.
- Project code: 2-10 characters, appears in the project URL.

## Endpoints used

| Purpose | Call |
|---|---|
| Validate project | `GET /project/{code}` |
| Resolve enum ids | `GET /system_field` (each field has `slug` and `options[{id,title,slug}]`) |
| List suites | `GET /suite/{code}?limit=100&offset=N` (`result.entities[{id,title,parent_id}]`) |
| Create suite | `POST /suite/{code}` body `{title, parent_id?}` -> `result.id` |
| Bulk create cases | `POST /case/{code}/bulk` body `{"cases":[...]}` -> `result.ids` |
| Create one case | `POST /case/{code}` -> `result.id` |
| Custom fields (ids, type, options) | `GET /custom_field?limit=100&offset=N` (`result.entities[{id, title, type, value, is_required, internal_id?}]`) |
| List cases of a suite (duplicate lookup) | `GET /case/{code}?suite_id=N&limit=100&offset=N` |
| Replace one case (duplicate policy `replace`; `update` is the old alias) | `PATCH /case/{code}/{id}` with only the fields that have a value |

## Case payload fields (TestCaseCreate)

`title` (required, max 255), `description`, `preconditions`, `postconditions`, `severity`, `priority`, `behavior`, `type`, `layer`, `status` (all integer option ids), `is_flaky` (int), `suite_id`, `milestone_id`, `automation` (integer 0/1/2) together with `isManual` and `isToBeAutomated` (integers 0/1; booleans are refused with 422). Where `GET /system_field` marks `automation` as deprecated, Qase ignores it and the UI's Automation status comes from `isManual` alone: `0` = Automated, `1` = Manual (verified on a live workspace). That workspace also ignored `isToBeAutomated`, so "To be automated" may land as Manual, `steps_type` (`classic` | `gherkin`), `steps` (`[{action, expected_result, data, position?, attachments?, steps?}]`), `tags` (`[str]`), `parameters`, `attachments` (hashes), `custom_field` (`{ "<field id>": "<string value>" }`, scalar strings only; for select-type fields the value is the **option id** as a string).

The integer ids for severity, priority, type, behavior, layer and status are **not** documented as fixed constants, so the importer reads them from `/system_field`. `qase_common.FALLBACK_IDS` exists only to render an offline dry-run and is never sent to a real workspace.

## Custom fields (cf_N columns)

A CSV column `cf_4` means custom field id 4. At run time the importer reads `GET /custom_field`, finds the field, and for select-type fields (selectbox / radio / multiselect, or any field whose `value` holds options) maps the **label** in the cell to the option id of that workspace (case-insensitive). `value` may arrive as a list, a JSON string or `{"options": [...]}`; all three are parsed. The key sent in `custom_field` is the field's `internal_id` when present, otherwise `id`. An unknown label, or a select field whose options cannot be read, aborts before anything is written. An empty cell (Qase's "Empty Value") is not sent unless `--cf-empty <label>` is given.

## Status

Workspaces can define custom case statuses, and the default status ids are then rejected, so the `status` column is only sent with `--send-status`.

## Duplicates

Existing cases of the target suite are listed once per suite (`GET /case/{code}?suite_id=N`). A CSV case is a duplicate when the normalised title matches and, if the CSV row has an `id`, the existing case's description starts with `Original ID: <id>` (or has no such line). Each existing case is matched at most once, so repeated titles with different ids stay separate. Policy `skip` leaves it alone, policy `replace` sends `PATCH /case/{code}/{id}`.

## Assumptions to verify on the first real run

1. The bulk response `result.ids` is in the same order as the request, which the per-file result counts rely on (the importer records `-1` when the counts differ).
2. The `GET /custom_field` response shape (`value` options, `internal_id`) matches what the importer parses, and the `custom_field` key for a select field is accepted as `{ "<id>": "<option id>" }`.
3. `GET /case/{code}?suite_id=N` lists only cases directly in that suite (the importer also ignores entries whose `suite_id` differs).
4. `/system_field` returns the case option lists under slugs `severity`, `priority`, `type`, `behavior`, `layer`, `status`. If a field is missing, it is left unset with a warning instead of guessed.
5. The bulk endpoint accepts 50 cases per call. No numeric limit is documented; lower `--batch-size` if a 413 splits happen often.

## Error handling in the importer

| Status | Behaviour |
|---|---|
| 429 (any request); 5xx or network error on a GET / PATCH | retry up to 5 times, waiting `Retry-After` or exponential backoff |
| 5xx or network error on a POST (suite, cases) | not sent again, because Qase may have saved it; the cases are reported as failed with `was not sent again`, and `--check` shows what exists before any re-send |
| 413 | split the batch in two and retry each half |
| 400/422 on a batch | re-send the cases one by one; failures are listed in `import-report.json` |
| 401/403/404 | stop immediately (bad token, role without write access, wrong project) |
