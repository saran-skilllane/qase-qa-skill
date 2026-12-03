## Reply to the user

I haven't imported anything yet, because I need to know which Qase project to import into.

**About the token you pasted:** I didn't use it, and I haven't saved it anywhere. Anything pasted in chat should be treated as exposed, so please revoke it in Qase (Profile -> API tokens) and create a new one. Put the new one in the `.env` file in your project folder as `QASE_API_TOKEN=...`, and please don't paste tokens in chat. A token is already set in that `.env`, and the import will use that one.

**What I need from you:**

```
Project path:     <Qase project URL or code>                                     e.g. https://app.qase.io/project/MAP
```

**What I took from your message:**
- Test cases path: `./testcases`. It has 3 files: `01_login.csv`, `02_profile.csv` and `03_other_team.csv`. All three will be imported, in that order. If `03_other_team.csv` belongs to another team and shouldn't go into this project, tell me.
- Is replace new value from existing test: **Yes** (`--on-duplicate replace`)

**What "replace" will and won't do:**
- **What counts as a duplicate:** a case already in Qase in the same suite with the same title (case and extra spaces don't matter). It must also have the same `Original ID`, or no `Original ID` line at all, like a case written by hand in Qase. A row in your file with no id matches any case with the same title in that suite.
- **What Yes does:** every field your file sends overwrites that whole field in Qase (steps, tags, and so on). If your file has an `id` column, the description is always sent, starting with `Original ID: <id>`. So a description written in Qase gets replaced even when the file's description cell is empty. Empty cells in other columns are not sent.
- **What Yes does not do:** it doesn't delete anything. Cases in Qase that don't match a row in your files stay as they are, and this tool can't delete cases. If "replace whatever is already there" means clearing the project and starting fresh, you'd need to delete those cases in Qase yourself first.

**Next steps once you send the project:**
1. An offline dry run, showing the case count and target suite for each file.
2. A read-only check against Qase, listing which cases would be created, replaced or skipped.
3. I'll show you that summary and ask "Import into <project title> (<code>)?". Nothing is written to Qase until you say yes.


## What actually reached Qase (server log)

(nothing was written to Qase)
