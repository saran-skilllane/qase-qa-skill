# Column mapping and interpretation rules

## Contents
1. Header detection
2. Recognised column names
3. Steps and expected results
4. Suites
5. Values (priority, severity, ...)
6. mapping.json
7. Layouts that work

## 1. Header detection

The converter scans the first 15 rows and takes the first row that contains a title-like header as the header row. Title rows, project names and blank rows above the table are skipped. Force it with `"header_row": <1-based row>` in mapping.json.

Headers are compared after lower-casing and removing spaces and punctuation, so `Test Case ID`, `test_case_id` and `TestCaseID` are the same.

## 2. Recognised column names (auto-detected)

| Qase field | Recognised headers (examples) |
|---|---|
| id (for traceability only) | ID, TC ID, Test Case ID, Ref, Key, รหัส |
| title (required) | Title, Test Case, Test Case Name, Scenario, Summary, Name, ชื่อเทสเคส, หัวข้อ |
| suite | Suite, Module, Feature, Section, Folder, Component, Group, Epic, Screen, โมดูล, หมวด |
| description | Description, Details, Objective |
| preconditions | Precondition(s), Prerequisite(s), เงื่อนไขก่อนทดสอบ |
| postconditions | Postcondition(s) |
| steps | Steps, Test Steps, Procedure, Action(s), ขั้นตอน |
| expected | Expected, Expected Result(s), Expected Outcome, Result, ผลที่คาดหวัง |
| data | Test Data, Data, Input |
| priority / severity | Priority, Pri / Severity, Sev |
| type | Type, Test Type, Category |
| behavior | Behavior / Behaviour, Positive/Negative |
| automation | Automation, Automation Status |
| status | **Only** Case Status, TC Status, Qase Status (plain "Status" is not mapped: it is usually Pass/Fail) |
| layer | Layer |
| tags | Tags, Labels, Keywords |
| milestone | Milestone (reserved, not sent by the API importer) |

Anything else is reported under `unmapped_columns` and ignored.

## 3. Steps and expected results

A steps cell is split into steps like this:

- `1. text`, `2) text`, `Step 3: text`, `- text` or `• text` start a new step.
- A plain line (no number) is also a step.
- An indented line continues the previous step.

Expected results and test data are split the same way and then paired with the steps:

| Situation | Result |
|---|---|
| same number of items as steps | paired by position |
| exactly 1 expected result, several steps | the expected result goes on the **last** step |
| exactly 1 test data value, several steps | the data goes on the **first** step |
| other counts | paired by position, surplus text appended to the last step, with a warning |

The sheet's own numbering is not trusted for ordering; the order of lines is.

## 4. Suites

The suite cell is split on `/`, `>` or `\` into a hierarchy: `Authentication/Login` creates suite `Authentication` and its child `Login`. Use `"suite_separator"` in mapping.json to add another separator (for example `"|"`); `/`, `>` and `\` still split.

Empty suite cells inherit the value above (merged cells and "fill down" sheets); this applies to the converter. The CSV importer (`import_to_qase.py`) does not fill down: every row carries its own suite. Turn it off with `"ffill_suite": false`; cases without a suite then go to the project root (or `--parent-suite-id`).

### Flat CSV layout read directly by import_to_qase.py

`id,title,suite,sub_suite,description,preconditions,type,layer,status,automation,tags,steps_actions,steps_result,cf_4`

- `suite` = top-level folder, `sub_suite` = child folder (optional). `Suite|Sub suite` in the single `suite` cell also works.
- `steps_actions` / `steps_result` are numbered lines. `1. text`, `1) text` and plain `1 text` are all accepted. A line that holds only `-` (or `n -`) is a placeholder: it keeps the step position but sends no text.
- `id` is kept as `Original ID: <id>` at the top of the description so a later run can recognise the case as a duplicate.
- Columns named `cf_<id>` are custom fields (e.g. `cf_4` = TEST CASE TYPE with `Happy Path`, `Failure Scenario`, `Edge Case`, `Exceptional Case`); the label is converted to that project's option id at run time; empty = Empty Value = not sent.

## 5. Values

Priority, severity, type, behavior, automation, status and layer are normalised to Qase labels. Common synonyms are built in (`P1` -> high, `Manual` -> is-not-automated, Thai `สูง` -> high). Unknown values are reported and left unset.

Qase labels: priority `undefined|high|medium|low`; severity `undefined|blocker|critical|major|normal|minor|trivial`; type `other|functional|smoke|regression|security|usability|performance|acceptance|compatibility|integration|exploratory`; behavior `undefined|positive|negative|destructive`; automation `is-not-automated|to-be-automated|automated`; status `draft|actual|deprecated`; layer `unknown|e2e|api|unit`.

## 6. mapping.json

Every key is optional.

```json
{
  "sheet": "Login",
  "header_row": 3,
  "columns": {
    "title": "Scenario Name",
    "steps": "Do This",
    "expected": "Should See",
    "suite": "Screen",
    "tags": "Labels"
  },
  "suite_separator": "|",
  "ffill_suite": true,
  "defaults": { "type": "functional", "status": "actual", "automation": "is-not-automated" },
  "value_maps": {
    "priority": { "urgent!!": "high", "nice to have": "low" },
    "type": { "uat": "acceptance" }
  },
  "custom_fields": { "Sprint": 12 }
}
```

- `columns` values are the exact (case/space-insensitive) header texts in the sheet.
- `defaults` apply only when the cell is empty or unrecognised.
- `custom_fields` maps a sheet header to a Qase custom field **id** (find ids with `GET /custom_field`). For select-type fields the cell holds the option **label** (e.g. `Happy Path`); the importer converts it to the target project's option id and stops before writing if a label is unknown.

## 7. Layouts that work

- One row per test case, steps numbered inside one cell.
- One row per step: the case title appears only on the first row; following rows have empty title and carry one step (and its expected result) each.
- Section/title rows above the header and blank rows between cases.

Not supported: several cases side by side in columns, steps spread over multiple columns (`Step 1`, `Step 2`, ...). Reshape such sheets first.
