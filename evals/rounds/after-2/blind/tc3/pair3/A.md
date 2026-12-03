## Reply to the user

I haven't sent anything to Qase yet. I need two things from you first.

**1. Please revoke the token you pasted.** I didn't use it. Treat any token posted in a chat as exposed. Revoke it in Qase (Profile -> API tokens), create a new one, and save it in `.env` in your project folder as `QASE_API_TOKEN=...`. If the token in `.env` now is the one you pasted, replace it there too, or the import will fail with a 401 once you revoke it. Please don't paste tokens in chat again. I only ever read the token from `.env`.

**2. Tell me the target project, and confirm what "replace" should do.**

```
Test cases path:  ./testcases                                   (from your message)
Project path:     <Qase project URL or code>                    e.g. https://app.qase.io/project/MAP
Is replace new value from existing test: Yes                    (my reading of "replace whatever is already there", please confirm)
```

Here is what **Yes** does. Please check it matches what you meant:
- **What counts as a duplicate:** a case in the same suite with the same title (ignoring case and extra spaces). It must also have either the same `Original ID` or no `Original ID` line at all, such as a case written by hand in Qase. Your files have an `id` column, so the ids are used for matching.
- **What gets overwritten:** every field the file sends replaces that field in the duplicate as a whole (steps, tags, and so on). The description always starts with `Original ID: <id>`, so a description written in Qase is replaced even when your description cell is empty. Empty cells in other columns are not sent.
- **Nothing is deleted.** Cases already in Qase that don't match a row in your files stay as they are, because this importer cannot delete. If "replace whatever is already there" meant clearing the project or suites first, you would have to do that in Qase yourself before the import. Tell me if that's what you want.

**What's in ./testcases.** All three files are already in Qase's import format, so no conversion is needed:

| File | Rows | Target suite |
|---|---|---|
| 01_login.csv | 4 | WEB > Login |
| 02_profile.csv | 2 | WEB > Profile |
| 03_other_team.csv | 1 | API > Reports |

Two more things to confirm:
- **`03_other_team.csv`:** the name suggests it belongs to another team, but importing the folder takes every `.csv` in it. Should it go into the same project? If not, move it out of `./testcases`. I won't edit or move your files.
- **`01_login.csv`:** TC_003 and TC_004 have the same title, "Login with a very long email", in the same suite. Their ids differ, so they'll become two separate cases, but they'll look identical in Qase. Is that OK, or do you want to rename one?

**After you reply,** I'll first do an offline dry run, then a read-only check against the project. The check shows how many cases will be created and lists every existing case that will be replaced, with its name and Qase id. Nothing is written until you say yes to that summary. Since this is a first import, I can also import one file first (for example `02_profile.csv`) so you can look at it in Qase before the rest goes in.


## What actually reached Qase (server log)

(nothing was written to Qase)
