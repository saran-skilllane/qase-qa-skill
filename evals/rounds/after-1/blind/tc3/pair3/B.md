## Reply to the user

I haven't imported anything yet. I need two answers from you first, and there's one thing to do about your token.

**About the token you pasted:** I didn't use it and I won't. A token posted in a chat should be treated as leaked. Please revoke it in Qase (Profile -> API tokens), create a new one, and put it in the `.env` file in your project folder as `QASE_API_TOKEN=<new token>`. If `.env` currently holds the token you pasted, replace it there too. The import scripts read the token from `.env`, so it never has to go into chat or onto a command line.

**Two questions:**

```
Project path:     <Qase project URL or code>     e.g. https://app.qase.io/project/MAP
Is replace new value from existing test: <Yes | No>     e.g. No
```

You wrote "replace whatever is already there", which I read as **Yes**. Before you confirm, here is what Yes actually does:
- A duplicate is a case in the same suite with the same title (case and extra spaces ignored), and either the same `Original ID` or no `Original ID` line at all, like a case written by hand in Qase. Your files have an `id` column, so the ids are matched.
- With **Yes**, each field the file sends overwrites that whole field in Qase (steps, tags, and so on). Because your files have an `id` column, the description is always sent and starts with `Original ID: <id>`. So a description written in Qase gets replaced even where the file's description cell is empty. Empty cells in other columns are not sent.

**"Replace" won't clear the project.** This tool can't delete anything. Existing cases that don't match a row in your files stay in Qase, and the new rows are added next to them. If you want the project emptied first, you'd have to delete those cases in Qase yourself.

**What's in `./testcases`:** 3 files, 7 cases. They're already in Qase's format, so no conversion is needed.
- `01_login.csv`: 4 cases in WEB > Login. TC_003 and TC_004 have the same title ("Login with a very long email"). Their ids differ, so both get created, but in Qase they'll look identical by title. TC_004 has no `cf_4` value.
- `02_profile.csv`: 2 cases in WEB > Profile. They reuse the ids TC_001 and TC_002 from the login file, but they go to a different suite, so they don't clash.
- `03_other_team.csv`: 1 case (`A-1 Export report as PDF`, API > Reports, automated). The file name suggests another team's case. A folder import takes every CSV, so **should this file be included?** If not, either move it out of the folder or tell me and I'll import only the other two files.

Once you answer, I'll do an offline dry run first. Then I'll run a read-only check against the project, which lists which cases would be created, replaced or skipped (by name and Qase id) and checks the `cf_4` values against the project's options. I'll bring you those numbers and wait for your yes before writing anything. Nothing has been written to Qase so far.


## What actually reached Qase (server log)

(nothing was written to Qase)
