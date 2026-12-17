---
name: qase-create-test-run
description: Create a test run in Qase.io (app.qase.io) from a test result sheet (CSV) and post one result per case (passed / failed / skipped) with the result link in the comment. Use when the user wants to create a Qase test run or upload, record or report test results into Qase, e.g. "สร้าง test run ใน Qase", "ส่งผลการทดสอบเข้า Qase", "บันทึกผล test result ลง Qase". Do NOT use to import or create test cases or to map sheet ids to Qase ids (use qase-testcase).
---

# Qase test run from a result sheet

Creates **one test run** in a Qase project and posts **one result per case** from a result sheet, with the tested script `scripts/create_test_run.py` (Python 3.8+, standard library). Never hand-write API calls. Answer in the user's language (Thai if they write Thai).

The sheet is a UTF-8 CSV (Excel or Google Sheet: download it as CSV first). Its cases must exist in Qase and its `TC ID` column must hold this project's Qase ids (`MAP-123`); otherwise map it with `map_sheet_ids_to_qase.py` of `qase-testcase`. Columns and comment format: `references/template.md`.

**How to run:** from the user's working folder (the folder that holds `.env`):
`python3 <skill-dir>/scripts/create_test_run.py "<sheet.csv>" --project "<code>" --title "<run title>" [--limit N]`. The report goes to `./out/run-report.json`.

## Step 0 - ask these 4 questions first

Ask exactly these lines and wait (skip a line the user already answered in this conversation):

```
Test result file path: /path/to/results.csv
Project path: https://app.qase.io/project/MAP
Test run title: Regression Test Run Oct 2026
Trial first with the first N rows (leave empty for the full run now): 5
```

A number means a trial (next section but one); empty means the full run under the title, without `--limit`.

## Workflow

1. **Dry run** (offline): the command above. Shows rows to send, status counts, rows per suite, every `LEFT OUT` row (no Qase id of this project; never sent) and a sample result. If it stops on the sheet (unknown status, a case id used twice, no Qase ids), show the rows; the user fixes the sheet, never you.
2. **Check** (read-only, needs the token): add `--check`. Confirms the project, that every case id exists, that sheet titles match Qase, and that no run has this title yet (with `--run-id`: lists each case as to post or already has a result).
3. 🔴 **Checkpoint - stop and ask.** Show: project title and code, run title, rows to send (and the limit), status counts, every `LEFT OUT` row, any title-mismatch lines, the sample comment. Ask "Create run '<title>' in <project>?" and wait for yes. This skill cannot delete a run.
4. **Apply**: add `--apply`. Creates the run with exactly the rows sent, posts results in batches of 100 (429 and failed reads are retried; a POST that gets a 5xx is not sent again), prints the run link and writes the report.
5. **Report** the `Done.` line's numbers as results posted, failed to post (with Qase's reasons), already had a result, left out, plus the run link. Its `failed N` means failed to post; say so, since a FAILED test status is not a posting failure.

## When the user already said yes

Then do not ask twice:
- **They confirmed a check summary earlier**: re-run `--check`; if it matches what they confirmed (project, title, rows in and left out), `--apply` in the same turn, otherwise show the difference and ask.
- **They ask to finish a run that stopped**: `--check --run-id <id>` (their id, or the `Run created: #<id>` line). If the title is theirs and the cases that already have a result match what they described, `--apply --run-id <id>` in the same turn; those cases are skipped, so nothing is posted twice. Ask only if the check shows something they did not describe.

## Trial before a first full run

A run holds only the cases it was created with, and a second run with the same title is refused, so:
1. Trial: same project, title `<title> - trial`, `--limit N`, check, checkpoint, apply. The user checks it in Qase, including that the comment shows a clickable **Test Result** link (if raw `[Test Result](...)`, use `--comment-style plain` from then on).
2. Full run: the real title, no `--limit`, a fresh `--check`, checkpoint, apply. The trial run stays until the user deletes it in Qase.

`--run-id` never adds cases to a run, so never use it to grow a trial run. A trial in another project works only if the sheet is mapped to that project's ids.

## When something fails

| Output | Do this |
|---|---|
| `QASE_API_TOKEN is not set` | Stop. Ask the user to add `QASE_API_TOKEN=<token>` to `.env` in the working folder (an `export` only works if done before Claude was started), then re-run `--check` |
| `Cannot open project` / HTTP 401, 403, 404 | 401: token wrong or revoked. 403: no access to this project. 404: wrong project code. Ask the user for a working token or code |
| `No rows with a <CODE>-<number> Qase id` / `Cases not found` | The sheet is not mapped to this project: map it with `qase-testcase` |
| `WARNING: N sheet title(s) differ` | Show every line; usually the mapping is wrong and the user fixes the sheet. `--allow-title-mismatch` only after the user confirms the titles were edited on purpose |
| `A run titled ... already exists` | Ask: continue it with `--run-id <id>`, or another title. Never change the title on your own |
| `... was not sent again` | Qase may have created the run or saved those results before the error. Re-run `--check` with the same title: an existing run is reported with its id; ask before continuing it with `--run-id <id>` (cases that already have a result are skipped) |
| HTTP 422 before `Run created` | No run exists; often a required custom field on runs, which the script cannot fill. Show the message; the user makes it optional, or creates the run in Qase and you continue with `--run-id` |
| `STOPPED EARLY` | No result was accepted and at least 10 failed; the run exists. Show the reason; after the fix, continue with `--run-id` |
| `WARNING: N of M rows have no ... id` | The sheet may be mapped to another project: ask the user before going on |
| `Qase API error: HTTP 401/403/404` after `Run created` | The run exists and no report was written. Fix the token or role, then continue with `--run-id` |

## Never

- Never ask for the token in chat, put it on a command line, write it to a file, or read, print or grep `.env`. If a token is pasted in chat, do not use it; tell the user to revoke it in Qase, keep the new one in `.env`, and not to paste tokens in chat.
- Never `--apply` without the user's yes, given to the `--check` output or in their own message as above.
- Never post into a run twice except with `--run-id`, which skips cases that already have a result.

## Known limits

No attachments, result time, steps or defects; only the five standard statuses. Not yet verified on a live workspace: see `references/qase-api.md`.
