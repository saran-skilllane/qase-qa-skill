---
name: qase-testcase
description: Import manual test cases into Qase.io (app.qase.io) from Excel, CSV or a Google Sheet. Use when the user wants to import, migrate or bulk-create test cases in Qase, e.g. "import เทสเคสเข้า Qase", "แปลง test case เป็น Qase", "นำเข้า test case จาก Google Sheet". Converts to Qase format, creates suites, fills custom fields (cf_N), skips or replaces existing cases, and writes Qase ids (MAP-123) into a result sheet. Do NOT use to create test runs or post results (use qase-create-test-run).
---

# Qase test case import

Moves manual test cases into a Qase project safely. Every write is done by the tested scripts in `scripts/` (Python 3.8+, standard library; `.xlsx` also needs `openpyxl`). Never hand-write API calls or hand-build CSVs. Answer in the user's language (Thai if they write Thai).

**How to run every command:** from the user's working folder (the folder that holds `.env`), with the script's absolute path: `python3 <skill-dir>/scripts/<script>.py ...`. Reports are written to `./out/` there.

## Step 0 - ask these 3 questions first

Ask exactly these lines, each with its example, and wait (skip a line only if the user already answered it in this conversation):

```
Test cases path:  <folder of .csv/.json files, one file, or a Google Sheet>     e.g. /path/to/testcases
Project path:     <Qase project URL or code>                                     e.g. https://app.qase.io/project/MAP
Is replace new value from existing test: <Yes | No>                              e.g. No
```

| Answer | Passed as |
|---|---|
| Test cases path | first argument of `import_to_qase.py` for a folder (every `.csv` / `.json`, in file-name order), a `.csv` or a `.json`. An `.xlsx`, or a sheet or CSV not in the Qase flat layout, goes through step 1 and the import then uses `out/qase-cases.json`. Never pass the `out/` folder or `out/qase-import.csv` (UI-importer format) |
| Project path | `--project` (URL or code; the script extracts and upper-cases the code) |
| Replace? | **No** = `--on-duplicate skip`, **Yes** = `--on-duplicate replace`. Always pass it; the script's own default is `skip`. Anything other than yes/no: ask again |

Tell the user in two sentences what a duplicate is and what Yes does, because they confirm based on it:
- A duplicate is a case in the same suite with the same title (ignoring case and extra spaces) and either the same `Original ID` (when the file has an `id` column) or no `Original ID` line at all, such as a case written by hand in Qase; a row without an id matches any same-title case there.
- With **Yes**, every field the file sends overwrites that field in Qase as a whole (steps, tags, ...). When the file has an `id` column the description is always sent, starting with `Original ID: <id>`, so a description written in Qase is replaced even if the file's description cell is empty. Empty cells in other columns are not sent.

## Workflow

1. **Get a CSV or JSON** (skip when the files already have the Qase flat layout `id,title,suite,sub_suite,description,preconditions,type,layer,status,automation,tags,steps_actions,steps_result,cf_N`).
   - Google Sheet: write the tab to `<name>.csv` in the working folder (Google Sheets connector + Python's `csv` module, or the user downloads it as CSV). Import it directly if it has the flat layout; otherwise convert it as below.
   - Excel / other columns: `python3 <skill-dir>/scripts/convert_to_qase.py <source> --out-dir out [--sheet "<tab>"] [--mapping mapping.json]` -> `out/qase-cases.json`, `out/qase-import.csv`, `out/conversion-report.json`. Show the user `Unmapped columns` and the warnings; if an important column is unmapped, write `mapping.json` (`references/column-mapping.md`).
2. **Dry run** (offline, no token): `python3 <skill-dir>/scripts/import_to_qase.py "<path>" --project "<code>" --on-duplicate <skip|replace>`. Shows per file the case count, target suite and problems. Compare the case count with the rows in the file: **CSV rows with an empty title are dropped without a warning**, so tell the user about any gap. Problems that block the import (invalid file, unknown `cf_N` label at check time) must be fixed in the file by the user; tell them which rows, do not edit their files yourself.
3. **Check** (read-only, needs the token): same command plus `--check`. Prints the project title, suites to reuse / create, per file the cases to create / replace / skip, and the name and Qase id of each case that will be replaced or skipped (up to 30 on screen; only when it says there are more, open `out/import-plan.json` for the rest). It also validates every `cf_N` label against the project's options.
4. 🔴 **Checkpoint - stop and ask.** Show the user: project title and code, the duplicate policy, the per-file numbers, the replaced/skipped case names (all of them from `out/import-plan.json` when there are more than 30), and the warnings. Ask "Import into <title> (<code>)?" and wait for yes. Writing cannot be undone by this skill (there is no delete). For a first import into a real project, offer a trial. Folder input: `--check` then `--apply` with `--only <part of one file name>`, the user checks it in Qase, then the full import gets its own `--check` and yes (with `skip`, the trial cases are skipped as duplicates if their rows have a suite). A single file (including `out/qase-cases.json`) ignores `--only`, so its trial is the same commands into a test project the user names.
   If the user already confirmed a check summary earlier ("I reviewed it, import now"), skip the dry run: re-run `--check`, and if it matches what they confirmed, go straight to step 5 in the same turn; if anything differs, show the difference and ask.
5. **Apply**: same command with `--apply` instead of `--check`. Preflights all files (nothing is written if one is invalid), creates missing suites (same-named ones under the same parent are reused), sends cases in batches, retries 429 and failed reads (a POST that gets a 5xx is not sent again), isolates rejected rows, prints every case's action and Qase id (up to 30 lines) and writes them all to `out/import-report.json`.
6. **Report** straight from the `--apply` output (open the JSON report only for more than 30 cases): created / replaced / skipped / failed per file (with Qase's reasons), the skipped or replaced cases by name and id, fields left unset, the report path and `https://app.qase.io/project/<CODE>`.
7. **Optional - Qase ids into a result sheet** (needed by `qase-create-test-run`; columns `Qase suite` as `Suite > Sub suite`, `TC ID`, `Test title`): `python3 <skill-dir>/scripts/map_sheet_ids_to_qase.py "<sheet.csv>" --project "<code>"` (read-only, prints "Rows to look at"), then the same with `--write` after the user has seen that list (backs up the sheet, rewrites only `TC ID`, writes `<sheet>.qase_id_report.csv`). Matching happens inside the sheet's `Qase suite`; unmatched rows keep their old value. Re-run after importing into another project: ids differ per project.

## When something fails

| Output | Do this |
|---|---|
| `QASE_API_TOKEN is not set` | Stop. Ask the user to add `QASE_API_TOKEN=<token>` to `.env` in the working folder (gitignored; an `export` only works if done before Claude was started), then re-run `--check` |
| `Cannot open project` / HTTP 401, 403, 404 | 401: token wrong or revoked. 403: the token's role cannot write this project. 404: wrong project code. Tell the user; nothing was written at `--check` |
| `cf_N '<label>' is not an option of ...` / `custom field id N not found` | Show the allowed labels the script printed; the user fixes the cells (or the column is another field id in this project: rename `cf_N`) |
| `failed N` with a reason (422) | Show the reasons. After the user fixes those rows, `--check` again with the same policy, show what is left and get a yes before `--apply` (with `skip` only the missing cases are created, with `replace` the failed replacements are sent again) |
| `STOPPED EARLY` | The problem is systematic. Show the reason and example payload; after the fix, `--check` again and get a yes before `--apply` (created suites are reused) |
| `... was not sent again` | Qase may have saved that batch before the error. Never re-run `--apply` straight away: `--check` with the same policy shows which cases now exist (with `skip` they are skipped), show it and get a yes. Cases with no suite are never matched as duplicates: check them in Qase first |
| `Qase API error: HTTP 401/403/404` during `--apply` | Some suites or cases may already exist and no report was written. Fix the token or role, then `--check` with the user's policy to see what is left, and ask before `--apply` |
| `<sheet>.backup_before_qase_id.csv already exists` | A second `--write`: ask the user to move the old backup away, then re-run |
| `No module named openpyxl` | Ask the user to `pip install openpyxl` or to export the sheet as CSV; do not install packages yourself |

## Never

- Never ask for the token in chat, put it on a command line, write it to a file, or read, print or grep `.env`. If the user pastes a token, do not use it; tell them to revoke it in Qase (Profile -> API tokens), create a new one, keep it in `.env`, and not to paste tokens in chat.
- Never run `--apply` without the user's yes to the `--check` output of the same command (or to an earlier summary it matches, step 4), and never import into a project the user did not name.
- Never rely on the script's default duplicate policy.

## Known limits

Attachments, images, shared steps, Gherkin and parameters are not imported. A title over 255 characters is shortened with `…` and the full title kept at the top of the description. Duplicates are looked up only in the target suite, so importing into another folder creates new cases, and rows with no suite (and no `--parent-suite-id`) go to the project root and are never checked: re-running them creates copies. Free-plan rate limit is 150 requests/minute (large imports just take longer). Tests use a local fake of the API, so a real-project trial is still worth it.

## References (open when needed)

- `references/column-mapping.md` - writing `mapping.json`, step format (`1 text`, `-` placeholders), suite columns, `cf_N` columns.
- `references/qase-api.md` - endpoints, payloads, custom field options, error codes; read when Qase rejects a field.
- `references/qase-csv-format.md` - Qase's own CSV format, for the Qase UI importer route.
- Other flags: `--parent-suite-id <id>` (suites under an existing suite), `--send-status` (only if the workspace uses Qase's standard case statuses), `--cf-empty "<label>"` (default option for empty `cf_N` cells, e.g. a required field), `--no-id-in-description` (only if the user asks; duplicates then match on title alone), `--batch-size`, `--report`, `--env-file`, `--base-url`.
