---
name: qase-create-test-run
description: Create a test run in Qase.io (app.qase.io) from a test result sheet (CSV) and post one result per test case (passed / failed / skipped) with the result link in the comment, through the Qase REST API. Use whenever the user wants to create a Qase test run, upload or record test results, report manual or automate results into Qase, or import a result sheet such as "3_links_by_suite.csv" - including Thai requests such as "สร้าง test run ใน Qase", "ส่งผลการทดสอบเข้า Qase", "บันทึกผล test result".
---

# Qase test run from a result sheet

This skill creates **one test run** in a Qase project and posts **one result per test case** from a result sheet. It uses the Qase case id (MAP-123), so the cases must already exist in Qase (see the `qase-testcase` skill for importing cases and for `map_sheet_ids_to_qase.py`, which writes the Qase ids into the sheet).

Everything is done by the tested script `scripts/create_test_run.py` (standard library only). Do not hand-write API calls. Talk to the user in the language they use (the team is Thai-speaking, so default to Thai if they write Thai).

## Step 0 - always ask these 4 questions first

Ask exactly these lines, each with its example, and wait for the answers (skip a line only if the user already answered it in this conversation):

```
Test result file path: /path/to/3_links_by_suite.csv
Project path: https://app.qase.io/project/MAP
Test run title: Regression Test Run Oct 2026
Run only the first N rows as a trial (leave empty for all): 5
```

| Question | Use |
|---|---|
| Test result file path | first argument. The `TC ID` column must hold Qase ids (`MAP-123`); see `references/template.md` |
| Project path | `--project` (URL or code) |
| Test run title | `--title` (the run is created with this title; a second run with the same title is refused) |
| First N rows as a trial | `--limit N`; empty means all rows |

For a first run always recommend a trial of 3-5 rows in a **test project** and checking the result in Qase before running everything: this API path has not been verified against a live workspace.

## Ground rules

- **The API token is a secret.** It comes from `QASE_API_TOKEN` (environment or a `.env` file in the folder where the command runs). Never ask for it in chat, never put it on a command line or in a file that can be committed. If a token is pasted in chat, do not use or store it and tell the user to revoke it.
- **A created run cannot be deleted by this skill.** Dry-run is the default; run `--apply` only after the user has seen the `--check` output and confirmed the project and the run title.
- Rows without a Qase id for this project (for example `TC_013`, `TC-009`, `001`) are **left out of the run and listed**; they are never sent. The user has said the 5 UNMATCHED rows of their sheet must not be in the run: this is how that is done.
- The columns `Linked Bug`, `Old Test Result`, `Note`, `Reclassified`, `ผล automate` and `Result link type` are ignored and never sent anywhere.

## Workflow

1. **Dry run** (offline, no token): `python scripts/create_test_run.py "<Test result file path>" --project "<Project path>" --title "<Test run title>" [--limit N]`
   Shows how many rows go to the run, status counts, rows per suite, the rows left out and a sample result. Fix problems in the sheet first (unknown status, a case id used twice, the sheet not mapped to Qase ids).
2. **Check** (read-only calls, needs token): same command plus `--check`. Confirms the project, that every case id exists in the project, that sheet titles match the Qase case titles (protects against a wrong or stale id mapping), and that no run with this title exists yet. Show the numbers and the project title to the user and ask for confirmation.
3. **Apply**: same command plus `--apply`. Creates the run with exactly the matched cases, then posts the results in batches of 100 (splits on 413, retries 429 / 5xx using `Retry-After`, re-sends a rejected batch one by one so one bad row cannot block the others, and stops by itself when the first 10 results all fail, printing Qase's reason). Writes `out/run-report.json` and prints the link to the run.
4. **Report back**: number of results posted, failed (with reasons), left out, the run link. Mention that attachments were not uploaded (see below).

### Continue or repeat

- Run stopped or some results failed: re-run with `--run-id <id>` (printed at the end). Cases that already have a result in that run are skipped, so nothing is posted twice.
- Same title again without `--run-id` is refused on purpose, because posting again would add a second result to every case.

## What goes into Qase

- **Run**: title, optional `--description`, `--tag` (repeatable), `--environment-id`, `--milestone-id`; `cases` = the matched case ids only.
- **Result per case**: `status` (PASSED = passed, FAILED = failed, SKIPPED = skipped; BLOCKED / INVALID also accepted; anything else stops the run before writing) and a `comment` that shows the words **Test Result** as a clickable link to the result URL:

```
[Test Result](https://app.betterbugs.io/session/...)
```

A cell with several URLs gives `[Test Result 1](...)`, `[Test Result 2](...)`, each in its own paragraph (blank line between). A row with no link gets `Test Result: no link in the sheet.`; text in the cell that is not a URL is kept as plain text.
- `--comment-style plain` is the fallback if Qase shows the Markdown link as raw text in the result comment: the comment becomes `Test Result` on the first line and each URL on its own line.

## Known limits (be upfront about these)

- **Attachments are not uploaded.** Result links are written in the comment. Uploading the Google Drive files as Qase attachments would be a separate step (Qase allows 32 MB per file, 20 files per request, and BetterBugs pages are web links that cannot be downloaded).
- Not verified against a live Qase workspace yet: the response shape of run creation, whether `GET /result` accepts the `run` filter used for `--run-id` resume, and whether the Qase result comment renders the Markdown link `[Test Result](url)` (if not, use `--comment-style plain`). The tests use a local fake of the API.
- Result time, steps and defects are not sent. A workspace with custom result statuses is not handled (only the five standard statuses).
- The API token's role decides what works: a read-only role fails with 403.

## References

- `references/template.md` - the result sheet: columns used / ignored, accepted values, how rows are skipped.
- `references/qase-api.md` - endpoints and payloads used, limits, assumptions to verify on the first real run.
