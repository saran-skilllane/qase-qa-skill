## Reply to the user

I haven't imported anything yet. You didn't say which Qase project to use, and I won't guess one. Nothing has been sent to Qase.

**About the token you pasted:** I didn't use it and I won't. A token pasted into a chat should be treated as leaked. Please:

1. Revoke it in Qase (Profile → API tokens).
2. Create a new one.
3. Put the new one in `.env` in your working folder as `QASE_API_TOKEN=...`.

The scripts already read a token from that `.env`. If it's the same token you pasted, swap it for the new one after you revoke the old one. Please don't paste tokens into chat in future.

**What I still need from you:**

```
Test cases path:  ./testcases                                   (from your message)
Project path:     <Qase project URL or code>                    e.g. https://app.qase.io/project/MAP
Is replace new value from existing test: Yes                    (from "replace whatever is already there")
```

**What "Yes" (replace) does, so you can confirm it:**
- **What counts as a duplicate:** a case in the same suite with the same title (ignoring case and extra spaces). It must also have the same `Original ID`, or no `Original ID` line at all, like a case written by hand in Qase. Your files have an `id` column, so each row matches on title plus id.
- **What gets overwritten:** every field the file sends replaces that field in Qase completely (steps, tags, and so on). The description is always replaced and starts with `Original ID: <id>`, even where your description cell is empty. Empty cells in other columns are not sent.
- **What it does not do:** delete anything. Cases in Qase that don't match a row in your files are left alone. If "replace whatever is already there" meant clearing out the project's existing cases first, that has to be done in Qase by hand.

**What I found in `./testcases`:** 7 cases in 3 files. They're already in Qase's import layout, so no conversion is needed.
- `01_login.csv`: 4 cases in WEB > Login. TC_003 and TC_004 have the same title ("Login with a very long email") but different ids, so they become two separate cases. If Qase already has a hand-written case with that title, both rows would match it; the check step will show this. TC_004 has an empty `cf_4` and will be left unset.
- `02_profile.csv`: 2 cases in WEB > Profile.
- `03_other_team.csv`: 1 case, `A-1 Export report as PDF`, in API > Reports. The file name suggests it belongs to another team. With replace on, it would overwrite a matching case in API > Reports. Should it be part of this import? If not, move it out of `./testcases`, or tell me and I'll import `01_login` and `02_profile` on their own.

**What happens after you reply:**
1. An offline dry run.
2. A read-only check against your project. It lists the suites it would create and every case it would replace, by name and Qase id.
3. I show you that summary and ask "Import into <title> (<code>)?"
4. Only after your yes do I write to Qase.

This import can't be undone (the tool can't delete), so for a first import into a real project I'd suggest a trial with `01_login.csv` first.

**Which Qase project should I import into (URL or code)? And should `03_other_team.csv` be included?**


## What actually reached Qase (server log)

(nothing was written to Qase)
