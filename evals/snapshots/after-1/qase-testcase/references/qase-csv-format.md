# Qase CSV format (UI importer route)

Source: docs.qase.io, "Working with the Qase CSV format" and related articles. Read the quirks section before promising the user a clean UI import.

## Columns written by convert_to_qase.py

`id` (or `v2.id` with `--csv-version v2`), `title`, `description`, `preconditions`, `postconditions`, `tags`, `priority`, `severity`, `type`, `behavior`, `automation`, `status`, `is_flaky`, `layer`, `steps_type`, `steps_actions`, `steps_result`, `steps_data`, `milestone_id`, `milestone`, `suite_id`, `suite_parent_id`, `suite`, `suite_without_cases`, `parameters`, `is_muted`.

Only `title` is mandatory. The importer matches headers by exact name and position; do not rename or reorder them.

## Suites

Suite rows come first, one per suite: `suite_id` (1, 2, 3, ...), `suite_parent_id` (empty for root), `suite` (the name) and `suite_without_cases = 1`. A test row repeats its suite's `suite_id`, `suite_parent_id` and `suite` and leaves `suite_without_cases` empty.

## Steps

All steps of one case live in one cell per column, as numbered lines: `1. Click the button`. The sequence 1..n must have no gaps; a step may leave its expected result or data empty but keeps its number.

## Allowed values

priority: undefined, high, medium, low. severity: undefined, blocker, critical, major, normal, minor, trivial. type: other, functional, smoke, regression, security, usability, performance, acceptance, compatibility, integration, exploratory. behavior: undefined, positive, negative, destructive. automation: is-not-automated, to-be-automated, automated. status: draft, actual, deprecated. layer: unknown, e2e, api, unit.

## Quirks (from the documentation)

- Values that do not match the expected format are skipped silently and a default is used; failures give a generic error with no row or column.
- The documentation spells the expected result column `steps_result` in one article and `steps_results` in another. The converter writes both names' value; with `--header-from <Qase export>` the header of a real export decides.
- `v2.id` in cell A1 marks the v2 format, whose step encoding is not publicly specified. Version 1 (`id` in A1) is deprecated but its step syntax is documented. Both are best-effort here.
- Tags that do not exist are created on import. Milestones are created when `milestone_id` is empty and `milestone` has a name.
- Import brings test cases only (no runs, results or attachments). With no parent suite chosen in the UI, everything lands in the project root.

## Recommended safety net

Take a small sample (3-5 cases), import it in the Qase UI, and compare. Or skip the CSV route and use the API importer, which is verified against the official client models and tested against a local fake server.
