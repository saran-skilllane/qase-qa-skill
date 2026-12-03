# Result sheet template

A CSV file (UTF-8, with or without BOM) with a header row. Multi-line cells are fine.

| Column | Use |
|---|---|
| `TC ID` (required) | Qase case id of this project: `MAP-123` (as shown in the Qase UI). Anything else (`001`, `TC_013`, `TC-009`, `8`, or an id of another project) leaves the row out of the run |
| `Test Status` (required) | `PASSED`, `FAILED`, `SKIPPED` (also `BLOCKED`, `INVALID`); case-insensitive. Any other value on a row that has this project's Qase id stops the run before anything is written (rows left out are not checked) |
| `Qase suite` | only for the summary per suite |
| `Test title` | compared with the Qase case title during `--check` / `--apply` to catch a wrong id mapping (a title shortened by Qase to 255 characters is recognised) |
| `Test Result Link` | every `http(s)://` URL in the cell becomes a link in the result comment, shown as the words `Test Result`: `[Test Result](url)` (several URLs: `Test Result 1`, `Test Result 2`); if the cell has text but no URL the text is kept; empty -> `Test Result: no link in the sheet.` |
| `Linked Bug`, `Old Test Result`, `Note`, `Reclassified`, `ผล automate`, `Result link type` | **ignored**, never read or sent (they may stay in the file) |

Rules checked before anything is written: a case id used on two rows, an unknown status. Rows left out are printed with their row number and reported in `out/run-report.json`.

To get Qase ids into the sheet, use `map_sheet_ids_to_qase.py` of the `qase-testcase` skill (read-only lookup, makes a backup, writes a report).
