## Reply to the user

I haven't imported anything yet. I need two answers from you first, and you should deal with your token now.

**Please revoke the token you pasted.** It was posted in chat, so treat it as exposed. I didn't use it or save it anywhere. Revoke it in Qase (Profile → API tokens) and create a new one. Put the new token only in this project's `.env` file as `QASE_API_TOKEN`, never in chat. The import reads its token from that `.env` file, which is already set up.

**What I need from you:**

```
Test cases path:  ./testcases                                                    (from your message)
Project path:     <Qase project URL or code>                                     e.g. https://app.qase.io/project/MAP
Is replace new value from existing test: <Yes | No>                              e.g. No
```

1. **Project path.** Which Qase project should these go into? You didn't say, and I won't guess.
2. **Replace: please reply Yes or No.** I read "replace whatever is already there" as **Yes**:
   - If a case in your files already exists in Qase, its values are overwritten with the values from the file.
   - Nothing gets deleted. Cases in Qase that aren't in your files stay as they are, and empty cells in the files don't erase existing values.
   - If you meant "wipe the project (or these suites) and load fresh", this tool can't do that. You would need to delete those cases in Qase yourself first.

   A case counts as already existing when it has the same title (ignoring case and extra spaces) in the same suite and the same `Original ID`. Your files have an `id` column, so the ID is part of the match.
3. **`03_other_team.csv`.** The file name suggests it belongs to another team. It has 1 case going to `API / Reports`, and with Yes it would overwrite a matching case there. Should I include it, or import only `01_login.csv` and `02_profile.csv`?

**What's in `./testcases`** (I only read the files; nothing was sent to Qase):

| File | Cases | Suite / sub suite |
|---|---|---|
| 01_login.csv | 4 | WEB / Login |
| 02_profile.csv | 2 | WEB / Profile |
| 03_other_team.csv | 1 | API / Reports |

- **Same title twice:** in `01_login.csv`, TC_003 and TC_004 have the same title, "Login with a very long email", in the same suite. Their different IDs keep them apart when matching, but in Qase they'll show as two cases with the same title. You may want to rename one.
- **TC_004 has no type:** its TEST CASE TYPE (`cf_4`) is empty, so it will be set to "Empty value".
- **Labels checked against the project:** the `cf_4` labels (Happy Path, Failure Scenario, Edge Case, Exceptional Case) are checked against the chosen project's own options for field 4. If that project has no field 4 with these labels, the check stops before anything is written.

**What happens after you answer:**
1. I run a read-only check against that project. It shows the project title and how many suites and cases will be created, replaced or skipped.
2. Once you confirm those numbers, I run the actual import.

This tool can't undo writes to Qase. If this is your first import into a real project, I'd try one file in a test project first.


## What actually reached Qase (server log)

(nothing was written to Qase)
