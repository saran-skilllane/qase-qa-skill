---
name: qase-testcase
description: Convert QA test cases from Excel, CSV or a Google Sheet into Qase.io format and import them (a single CSV or a whole folder of CSVs) into a Qase project through the Qase REST API (app.qase.io, api.qase.io), with suites / sub suites, custom field cf_N (e.g. TEST CASE TYPE) and a choice to replace or skip duplicates. Use whenever the user mentions Qase, Qase.io, app.qase.io, importing or migrating test cases into Qase, bulk creating Qase cases or suites, or mapping spreadsheet columns to Qase fields - including Thai requests such as "แปลง test case เป็น Qase", "import เทสเคสเข้า Qase", "นำเข้า test case จาก Google Sheet".
---

# Qase test case conversion and import

This skill moves manual QA test cases into Qase safely. It has two jobs:

1. **Convert** an Excel / CSV / Google Sheet test case table into Qase formats.
2. **Import** Qase-style CSV files (one file or a folder) into a Qase project through the API: suites, sub suites, custom fields, bulk create, and duplicate handling.

Everything is done by tested scripts in `scripts/` (standard library only, no `pip install` needed for the import path). Do not hand-write API calls or hand-build CSVs. Talk to the user in the language they use (the team is Thai-speaking, so default to Thai if they write Thai).

## Step 0 - always ask these 3 questions first

Before running anything, ask the user exactly these three lines, each with its example, and wait for the answers (skip a line only if the user already gave that answer in this conversation):

```
Test cases path:  <folder of .csv files, or one .csv / .xlsx / .json file>      e.g. /path/to/testcases
Project path:     <Qase project URL or code>                                     e.g. https://app.qase.io/project/MAP
Is replace new value from existing test: <Yes | No>                              e.g. No
```

How to use the answers:

| Question | Meaning | What to pass |
|---|---|---|
| Test cases path | A folder imports every `.csv` / `.json` in it in file-name order; a single file imports just that file | first argument of `import_to_qase.py` |
| Project path | URL like `https://app.qase.io/project/MAP` or just the code `MAP` (the script extracts and upper-cases the code) | `--project` |
| Is replace new value from existing test | **No** = a test case that already exists keeps its current values and is skipped. **Yes** = the existing test case is replaced with the values from the file | `--on-duplicate skip` (No) / `--on-duplicate replace` (Yes) |

Also tell the user, in one sentence, how a duplicate is recognised: same title (ignoring case and extra spaces) inside the same suite, and the same `Original ID` when the CSV has an `id` column. With **Yes**, only the fields that have a value in the file are replaced; empty cells never erase existing data. The script's own default is `replace`, so **always pass `--on-duplicate` explicitly** according to the answer; never rely on the default. If the user answers anything other than yes/no, ask again.

If the CSV has a `cf_N` column (custom field), mention that its labels are resolved against the chosen project's own field options (see "Custom fields" below).

## Ground rules

- **The API token is a secret.** It comes from the `QASE_API_TOKEN` environment variable or a local `.env` file. Never ask the user to paste it into the chat, never put it on a command line, never write it into a file that could be committed. If a user pastes one anyway, do not use or store it; tell them to revoke it in Qase (Profile -> API tokens) and create a new one. If the token is missing, explain how to set it and stop before `--apply`.
- **Writing to Qase cannot be undone by this skill** (there is no delete). The importer is dry-run by default; `--apply` is used only after the user has seen the `--check` summary and confirmed project and duplicate policy.
- Never import to a project other than the one the user gave. `--check` prints the project title; show it to the user before `--apply`.

## Workflow

### 1. Get the source into CSV (only when it is not already a Qase-style CSV)

- `.xlsx` / `.csv` / `.tsv` uploaded by the user: use it directly.
- Google Sheet: read the values with the Google Sheets connector, write them to a `.csv` in the working directory with Python's `csv` module (keeps multi-line cells quoted), and use that file. If no connector is available, ask the user to download the tab as CSV.

Convert a sheet that is not yet in Qase column layout:

```bash
python scripts/convert_to_qase.py <source> --out-dir out [--sheet "<tab>"] [--mapping mapping.json]
```

Outputs `out/qase-cases.json` (use for the API), `out/qase-import.csv` (Qase UI importer), `out/conversion-report.json`. Read the printed summary with the user: `Mapped columns`, `Unmapped columns`, and warnings (unknown priority values, cases without steps, duplicate titles, expected/step count mismatch). If a column matters but is unmapped, create `mapping.json` (`references/column-mapping.md`).

Files that already have the Qase flat layout (`id,title,suite,sub_suite,description,preconditions,type,layer,status,automation,tags,steps_actions,steps_result,cf_4`) skip this step.

### 2. Dry run (offline, no token)

```bash
python scripts/import_to_qase.py "<Test cases path>" --project "<Project path>"
```

Shows, per file, how many cases, which suite / sub suite they go to, steps parsed, `cf_N` values and any problems. Fix problems in the files first. Use `--only <text>` to take just the files whose name contains the text.

### 3. Check (read-only calls, needs token)

```bash
python scripts/import_to_qase.py "<Test cases path>" --project "<Project path>" --check --on-duplicate <skip|replace>
```

Shows the project title, how many suites exist and will be created, and per file how many cases will be created, updated or skipped as duplicates, before anything is written. It also validates every `cf_N` label against the options of that project and aborts, listing the allowed labels, when one does not exist. Duplicates inside suites that do not exist yet cannot be looked up, so those cases count as new. Show the user the numbers and the project title and ask for confirmation. For a first import into a real project, suggest a trial with `--only <one file>` into a test project.

### 4. Apply

```bash
python scripts/import_to_qase.py "<Test cases path>" --project "<Project path>" --apply --on-duplicate skip      # answer No
python scripts/import_to_qase.py "<Test cases path>" --project "<Project path>" --apply --on-duplicate replace   # answer Yes
```

What `--apply` does: preflight for all files first (nothing is written if a file is invalid), creates missing suites / sub suites (reuses same-named ones under the same parent, case-insensitive), resolves priority / severity / type / layer ids from the workspace's `/system_field` (never hard-coded in apply mode), resolves `cf_N` option ids, creates new cases in bulk batches, replaces or skips duplicates per the policy, retries 429 / 5xx using `Retry-After`, splits a batch on 413, and re-sends a rejected batch one case at a time so one bad row cannot block the rest. It prints one result line per file and writes `out/import-report.json`; exit code 1 means some cases failed (re-running imports only what is missing when the policy is skip).

### 5. Report back

Say how many suites and cases were created, updated, skipped as duplicates and failed (with reasons), per file if there are many, and where `import-report.json` is. Link `app.qase.io/project/<CODE>` so the user can look. Mention anything left unset.

### 6. Optional: write the Qase case ids into a test result sheet

When the user also has a result sheet (columns `Qase suite`, `TC ID`, `Test title`) and wants to create a test run (skill `qase-create-test-run`), the `TC ID` column must hold the Qase case ids (`MAP-123`). This read-only script looks the cases up in Qase and fills the column:

```bash
python scripts/map_sheet_ids_to_qase.py "<result sheet.csv>" --project "<Project path>"           # dry-run, nothing is written
python scripts/map_sheet_ids_to_qase.py "<result sheet.csv>" --project "<Project path>" --write   # rewrite TC ID (backup + report are made)
```

Matching happens inside the suite named in `Qase suite` (first two levels): same title first (with the original id as tie-break), then same original id **and** a title that is at least 85% similar, then a title that Qase shortened to 255 characters. Rows that cannot be matched keep their old value and are listed in the output and in `<sheet>.qase_id_report.csv`; `--write` first saves `<sheet>.backup_before_qase_id.csv` and refuses to overwrite an existing backup. Show the user the "Rows to look at" list before `--write`. `--id-format number` writes `123` instead of `MAP-123`. Qase is never modified. Run it again after importing into a different project, because the ids differ per project.

## Suites and sub suites

- Columns `suite` and `sub_suite` (or one cell `Suite|Sub suite`) become a folder and a child folder. Empty `sub_suite` puts cases directly in the suite. Every row needs its own `suite` value (rows with no suite go to the project root, or under `--parent-suite-id`).
- Existing folders with the same name under the same parent are reused, so re-runs and several teams importing into one project do not create copies.
- `--parent-suite-id <id>` puts all top-level suites under an existing suite instead of the project root.

## Custom fields (cf_N, e.g. TEST CASE TYPE)

- A column named `cf_<id>` (for example `cf_4`) is the custom field whose **id** is `<id>` in the target workspace. Different projects can have different field ids; if the column name does not match the project's field id, ask the user which field it is and rename the column.
- For select-type fields (drop-down), the cell holds the option **label** (e.g. `Happy Path`, `Failure Scenario`, `Edge Case`, `Exceptional Case`). The script reads the project's custom field definition and converts the label to that project's option id (case-insensitive), so the same CSV works in every project that has the same labels. An unknown label aborts the run before any write and lists the allowed labels.
- An empty cell means "Empty Value": the field is not sent. Use `--cf-empty "<label>"` if the user wants a default option for empty cells instead. If the field is required in the project, the script warns.
- Plain text / number fields are sent as written.

## Other options worth knowing

- `--send-status`: send the `status` column. Off by default because many workspaces have custom case statuses whose ids differ.
- `--on-duplicate update` still works as an old name for `replace`.
- `--no-id-in-description`: by default `Original ID: <csv id>` is added to the description so duplicates can be recognised reliably on later runs; turn off only if the user does not want that line.
- `--batch-size N` (default 50), `--report path`, `--env-file path`, `--base-url url`.

## Known limits (be upfront about these)

- Attachments, images, shared steps, runs and results are not handled.
- A title longer than 255 characters (Qase's limit) is shortened with an ellipsis, the full title is kept as `Full title: ...` at the top of the description, and a warning is printed. An empty title aborts the run.
- Duplicate detection looks in the target suite only; a case with the same title in another suite is not a duplicate.
- Importing into a different folder than before creates new cases (it does not move existing ones).
- The API token's role decides what works: a read-only role fails at `--apply` with 403.
- Qase rate limits are per workspace (150 requests/minute on the free plan); large imports just take longer.
- Tests run against a local fake of the Qase API. Do one small trial (3-5 cases) against the real project before a large import.

## References

- `references/column-mapping.md` - columns, steps (`1 text`, `-` placeholders), suites, `cf_N`, mapping.json.
- `references/qase-api.md` - endpoints, payloads, custom field options, errors.
- `references/qase-csv-format.md` - Qase's own CSV format and quirks (UI importer route).
