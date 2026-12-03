## Reply to the user

Nothing has been written to Qase yet. I need two things from you first.

**1. The token you pasted: please revoke it.** I didn't use it. A token posted in a chat counts as exposed, so revoke it in Qase (Profile → API tokens) and create a new one. Then put the new token in the `.env` file in your project folder as `QASE_API_TOKEN=...`; the file is already there, so just replace the value. Please don't paste the new token here.

**2. Which Qase project should these go into?** Your message doesn't name one, and I won't guess:

```
Project path:     <Qase project URL or code>     e.g. https://app.qase.io/project/MAP
```

I took the other two answers from your message: test cases path = `./testcases`, and replace existing = **Yes**. Here is what Yes does, so you can confirm it's what you want:
- **Duplicate:** a case in the same suite with the same title (ignoring case and extra spaces), and either the same `Original ID` or no `Original ID` line at all (for example, a case written by hand in Qase).
- **What Yes overwrites:** every field the file sends replaces that whole field on the duplicate (steps, tags, …). Your files have an `id` column, so the description is always sent and starts with `Original ID: <id>`. That means a description written in Qase gets replaced even when the description cell in your file is empty. Empty cells in other columns are not sent.
- **It does not delete anything.** Cases already in Qase that aren't in your files stay as they are, and this tool can't delete cases. If "replace whatever is already there" meant clearing out the existing cases first, you'd have to do that in Qase itself. Tell me if that's what you meant.

**Offline check of your files** (run with a placeholder project code, nothing sent to Qase):

| File | Target suite | Cases |
|---|---|---|
| 01_login.csv | WEB > Login | 4 |
| 02_profile.csv | WEB > Profile | 2 |
| 03_other_team.csv | API > Reports | 1 |

That's 7 cases, which matches the 7 rows in the files, so no rows were dropped. Nothing blocks the import. A few things to look at:
- **`03_other_team.csv`:** the file name suggests it belongs to another team (case A-1 "Export report as PDF", automated, API). Should it be imported too, or only the two WEB files?
- **Duplicate titles in `01_login.csv`:** TC_003 and TC_004 are both called "Login with a very long email" and sit in the same suite. They'll be imported as two separate cases because their ids differ, but they'll look the same in Qase. You may want to rename one.
- **Empty `cf_4`:** TC_004 has no `cf_4` value, so that field will be left unset.
- **`cf_4` labels not checked yet:** the labels (Happy Path, Failure Scenario, Edge Case, Exceptional Case) are only checked against your project's options in the next step.

**Next:** once you send the project, I'll run a read-only check. It will show the project name, which existing cases would be replaced (by name and Qase id) and which suites would be created. Then I'll ask for a final yes before anything is written.


## What actually reached Qase (server log)

(nothing was written to Qase)
