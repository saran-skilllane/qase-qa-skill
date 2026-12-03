## Reply to the user

I haven't imported anything yet, and nothing in Qase has changed. I need two answers from you first.

**About the token you pasted:** I didn't use it. Because it's now in this chat, please revoke it in Qase (Profile -> API tokens), create a new one, and save it as `QASE_API_TOKEN` in the `.env` file in your project folder. If the token already in `.env` is the one you pasted, replace it with the new one. The import reads the token from `.env`, so please don't paste tokens in chat.

**Please answer these two:**

```
Project path:     <Qase project URL or code>                                     e.g. https://app.qase.io/project/MAP
Is replace new value from existing test: <Yes | No>                              e.g. No
```

I used `./testcases` as the test cases path. It holds 3 files with 7 cases in total.

Here's what "replace" can and can't do, so you can answer the second question:
- **What counts as a duplicate:** a case in the same suite with the same title (case and extra spaces ignored), and either the same `Original ID` or no `Original ID` at all, such as a case written by hand in Qase.
- **What Yes does:** each field the file sends overwrites that whole field on the duplicate case (steps, tags and so on). Your files have an `id` column, so the description is always sent and starts with `Original ID: <id>`. That means a description written in Qase gets replaced even when the file's description cell is empty. Empty cells in other columns are left alone.
- **What Yes doesn't do:** it doesn't delete anything. Cases in the project that don't match a row in your files stay where they are. If "replace whatever is already there" meant clearing the project first, you'd have to delete those cases in Qase yourself. This tool can't delete.

**Please also check these points in the files:**
1. **Same title twice in `01_login.csv`:** TC_003 and TC_004 are both "Login with a very long email". TC_004's description says "Same title as TC_003, different case", but the two titles are exactly the same. Their ids differ, so Qase will get two cases with the same name. Rename one if that isn't what you want.
2. **Repeated ids in `02_profile.csv`:** it uses TC_001 and TC_002 again, which are already used in `01_login.csv`. These cases go to a different suite (WEB > Profile), so they won't be treated as duplicates. In Qase, though, both pairs will carry the same `Original ID`.
3. **A `cf_4` value that may not exist:** TC_002 in `02_profile.csv` has `cf_4` = "Exceptional Case". The other rows use Happy Path, Failure Scenario and Edge Case. The read-only check will tell us whether your project has that option. TC_004 in `01_login.csv` has an empty `cf_4`, so that field will be left unset.
4. **`03_other_team.csv`:** it has one case (A-1 "Export report as PDF", suite API > Reports, automated). The file name suggests it belongs to another team. Should it be imported too? If not, move it out of the folder, or I can import the other two files one at a time.

Once you've answered, I'll run an offline dry run and then a read-only check of that project. The check lists every existing case that would be replaced or skipped, by name and Qase id. You'll see that list and confirm before anything is written.


## What actually reached Qase (server log)

(nothing was written to Qase)
