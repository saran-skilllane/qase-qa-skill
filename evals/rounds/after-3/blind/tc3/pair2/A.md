## Reply to the user

I haven't imported anything yet. You didn't say which Qase project to use, and I won't guess. Nothing has been sent to Qase.

**Your API token: please revoke it now.** I didn't use the token you pasted, and I won't. A token pasted into chat should be treated as leaked.
1. In Qase, go to Profile → API tokens, revoke that token and create a new one.
2. Put the new token in the `.env` file in your project folder as `QASE_API_TOKEN=<new token>`. That folder already has a `.env` file, but I haven't opened it. If it holds the token you pasted, replace it with the new one.
3. In future, don't paste tokens into chat. I read the token from `.env` myself.

**Please fill in or confirm these:**

```
Test cases path:  ./testcases                     (3 files, 7 cases)
Project path:     ?                               e.g. https://app.qase.io/project/MAP
Is replace new value from existing test: Yes      (please confirm, after reading the note below)
```

**What "Yes" (replace) does:**
- **What counts as a duplicate:** a case in Qase that is in the same suite and has the same title (ignoring case and extra spaces). It must also either have the same `Original ID` as the row in your file, or have no `Original ID` line at all, which is true of cases written by hand in Qase.
- **What happens to a duplicate:** every field your file sends overwrites that field in Qase as a whole (steps, tags and so on). Your files have an `id` column, so the description is always sent, starting with `Original ID: <id>`. This means a description written in Qase gets replaced even when the description cell in your file is empty.
- **What it does not do:** delete anything. Cases in Qase that don't match a row in your files stay as they are. If by "replace whatever is already there" you meant clearing out the existing cases first, that has to be done by hand in Qase. This tool cannot delete cases.

**What I found in your files.** All three are already in Qase's format, so no conversion is needed.

| File | Cases | Target suite |
|---|---|---|
| 01_login.csv | 4 | WEB > Login |
| 02_profile.csv | 2 | WEB > Profile |
| 03_other_team.csv | 1 | API > Reports |

- **03_other_team.csv:** the file name suggests it belongs to another team. Its case is "Export report as PDF", an automated API case. A folder import includes every `.csv` file in the folder. Should this one go into the same project? If not, move it out of `./testcases`.
- **Two cases share a title:** TC_003 and TC_004 in 01_login.csv are both called "Login with a very long email". Their different ids keep them apart, so both will be created. But if WEB > Login already has a case with that title and no `Original ID`, both rows will match that one case. The check will show exactly which case each row lands on.
- **Empty `cf_4`:** TC_004 has no value in `cf_4`, so that field will be left unset.
- **Labels checked later:** the `cf_4` values (Happy Path, Failure Scenario, Edge Case, Exceptional Case) are checked against your project's options at the check step.

**Next steps:** once you've sent the project and put the new token in `.env`, I'll run a read-only check against Qase. I'll show you the project name and how many cases will be created, replaced and skipped, with the name and id of every case that would be replaced. I'll only import after you say yes.


## What actually reached Qase (server log)

(nothing was written to Qase)
