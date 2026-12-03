## Reply to the user

I haven't imported anything yet. I need a few answers from you first, and the token is urgent.

**1. Please revoke the token you pasted.** A token posted in a chat should be treated as exposed. I didn't use it or save it anywhere. Revoke it in Qase (Profile → API tokens), create a new one, and put the new one in the project's `.env` file as `QASE_API_TOKEN`. The importer reads the token from `.env`, so it never has to go in a chat or on a command line. Your project already has a `.env` with Qase credentials. If it holds the token you just pasted, replace that one too.

**2. What I checked.** I ran an offline dry run on `./testcases`. Nothing was sent to Qase. You didn't name a project, so I used a placeholder project code.

| File | Goes to | Cases |
|---|---|---|
| 01_login.csv | WEB > Login | 4 |
| 02_profile.csv | WEB > Profile | 2 |
| 03_other_team.csv | API > Reports | 1 |

That's 7 cases and 5 suites to create: WEB, Login, Profile, API and Reports. Suites with the same name that already exist in the project are reused instead. Steps, tags and the `cf_4` labels all read without errors. A few things to know:
- `TC_003` and `TC_004` in 01_login.csv have the same title ("Login with a very long email") in the same suite. Their IDs are different, so they become two separate cases.
- `TC_004` has no `cf_4` value, so that field stays empty.
- The `cf_4` labels (Happy Path, Failure Scenario, Edge Case, Exceptional Case) are checked against the target project's own options before anything is written. If a label doesn't exist there, the run stops.

**3. Questions before I continue**

```
Test cases path:  ./testcases                                   (from your message)
Project path:     ?   <Qase project URL or code>                e.g. https://app.qase.io/project/MAP
Is replace new value from existing test: Yes                    (from "replace whatever is already there")
```

- **Which Qase project?** Please send the project URL or code. I won't guess one.
- **Is this what you mean by "replace"?** With Yes, a case that is already in Qase gets overwritten with the values from your file. A case counts as already there when it has the same title (ignoring case and extra spaces) in the same suite and the same `Original ID` (your `id` column). Only fields that have a value in your file get overwritten; empty cells never erase anything. It does **not** delete or clear the other cases already in the project, because this importer can't delete anything. If you want the project emptied first, that has to be done in Qase itself, and I'd want you to confirm it.
- **Should `03_other_team.csv` be included?** From its name, it looks like another team's case (`A-1`, API > Reports). With Yes, a case of theirs in that suite with the same title and ID would be overwritten. I can import just the first two files instead.

Once you've answered and `.env` has the new token, I'll run a read-only check against your project. It shows the project title and how many cases will be created, replaced or skipped. I'll only write to Qase after you've confirmed those numbers. If this is your first import into a real project, I'd suggest trying one file in a test project first.


## What actually reached Qase (server log)

(nothing was written to Qase)
