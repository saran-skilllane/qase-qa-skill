---
name: qase-create-test-run
description: Create a test run in Qase.io (app.qase.io) from a test result sheet (CSV) and post one result per case (passed / failed / skipped) with the result link in the comment. Use when the user wants to create a Qase test run or upload, record or report test results into Qase, e.g. "สร้าง test run ใน Qase", "ส่งผลการทดสอบเข้า Qase", "บันทึกผล test result". Do NOT use to import or create test cases or to map sheet ids to Qase ids (use qase-testcase).
---

# Qase test run from a result sheet

Creates **one test run** in a Qase project and posts **one result per case** from a result sheet, with the tested script `scripts/create_test_run.py` (Python 3.8+, standard library). Never hand-write API calls. Answer in the user's language (Thai if they write Thai).

The cases must already exist in Qase and the sheet's `TC ID` column must hold this project's Qase ids (`MAP-123`); otherwise map the sheet first with `map_sheet_ids_to_qase.py` of the `qase-testcase` skill. Columns, accepted statuses and the comment format: `references/template.md`.

**How to run:** from the user's working folder (the folder that holds `.env`):
`python3 <skill-dir>/scripts/create_test_run.py "<sheet.csv>" --project "<code>" --title "<run title>" [--limit N]`. The report goes to `./out/run-report.json`.

## Step 0 - ask these 4 questions first

Ask exactly these lines and wait (skip a line the user already answered in this conversation):

```
Test result file path: /path/to/results.csv
Project path: https://app.qase.io/project/MAP
Test run title: Regression Test Run Oct 2026
Run only the first N rows as a trial (leave empty for all): 5
```

## Workflow

1. **Dry run** (offline): the command above. Shows rows to send, status counts, rows per suite, every `LEFT OUT` row (no Qase id of this project; never sent) and a sample result. If it stops on the sheet (unknown status, a case id used twice, no row with a Qase id), show the rows to the user and let them fix the sheet; never change a `TC ID` or `Test Status` yourself.
2. **Check** (read-only, needs the token): add `--check`. Confirms the project, that every case id exists, that sheet titles match the Qase titles, and that no run has this title yet.
3. 🔴 **Checkpoint - stop and ask.** Show: project title and code, run title, rows to send (and the limit), status counts, every `LEFT OUT` row, any title-mismatch lines, the sample comment. Ask "Create run '<title>' in <project>?" and wait for yes. This skill cannot delete a run.
4. **Apply**: add `--apply`. Creates the run with exactly the rows sent, posts results in batches of 100 (retries 429 / 5xx, splits on 413, re-sends a rejected batch one by one), prints the run link and writes the report.
5. **Report** with the words of the script's `Done.` line: results posted, failed to post (with Qase's reasons), already had a result, left out, and the run link. Say "failed to post", never just "failed": a FAILED test status is not a posting failure.

## Trial before a first full run

A run holds only the cases it was created with, and a second run with the same title is refused. So a trial uses its own title:
1. Trial: same project, title `<title> - trial`, `--limit 3`-`5`, then check and apply as above. The user opens it in Qase and checks the results and that the comment shows a clickable **Test Result** link (if it shows raw `[Test Result](...)`, use `--comment-style plain` from then on).
2. Full run: the real title, no `--limit`, a fresh `--check`, then apply. Tell the user the trial run stays until they delete it in Qase.

Never use `--run-id` to add rows to a trial run: it only posts results for cases that are already in that run. A trial in another (test) project works only if the sheet is mapped to that project's ids.

## Continue a stopped run

If a run stopped or some results failed to post, continue it with the same command plus `--run-id <id>` (the id is in the `Run created: #<id>` line). Run `--check --run-id <id>` first: it shows how many cases already have a result; those are skipped, so nothing is posted twice.

## When something fails

| Output | Do this |
|---|---|
| `QASE_API_TOKEN is not set` | Stop. Ask the user to add `QASE_API_TOKEN=<token>` to `.env` in the working folder or `export` it in their own terminal, then re-run `--check` |
| `Cannot open project` / HTTP 401, 403, 404 | 401: token wrong or revoked. 403: the token's role cannot create runs. 404: wrong project code |
| `No rows with a <CODE>-<number> Qase id` / `Cases not found` | The sheet is not mapped to this project: map it with the `qase-testcase` skill |
| `WARNING: N sheet title(s) differ` | Show every listed line. Usually the id mapping is wrong and the user fixes the sheet. Add `--allow-title-mismatch` only after the user confirms the titles were edited on purpose |
| `A run titled ... already exists` | Ask the user: continue that run with `--run-id <id>`, or choose another title. Never change the title on your own |
| `STOPPED EARLY` | A batch of up to 100 results had no success and at least 10 failures. The run exists (empty). Show the reason; after the fix, continue with `--run-id` |
| `Qase API error: HTTP 401/403/404` after `Run created` | The run exists and no report was written. Fix the token or role, then continue with `--run-id` |

## Never

- Never ask for the token in chat, put it on a command line, write it to a file, or read, print or grep `.env`. If a token is pasted in chat, do not use it; tell the user to revoke it in Qase and keep the new one in `.env`.
- Never run `--apply` before the user has seen the `--check` output and said yes.
- Never post into the same run twice except with `--run-id`, which skips cases that already have a result.

## Known limits

Attachments are not uploaded (result links go in the comment). Result time, steps and defects are not sent, and only the five standard statuses are supported. Not yet verified against a live workspace: the run-creation response, the `run` filter used by `--run-id`, and how Qase renders the Markdown link; see `references/qase-api.md`.
