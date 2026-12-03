## Reply to the user

I've checked the 3-row trial against Qase. Nothing has been created yet: I need your yes first.

**Trial title.** I named the trial run **Regression Test Run Dec 2026 - trial**. Qase refuses a second run with the same title, and a run can't take more cases after it's created. If the trial used the real title, the full run couldn't use it later.

**Check results**
- Project: **Demo (MAP)**
- Run title: `Regression Test Run Dec 2026 - trial`
- Rows to send: **3** (only the first 3 of the sheet's 4 rows that have a Qase id, because of the 3-row limit)
  - MAP-1 Login with valid credentials: passed
  - MAP-2 Login with wrong password: failed
  - MAP-3 Login with empty fields: skipped. It has no result link, so its comment says that.
- Status counts: passed 1, failed 1, skipped 1 (all in suite `WEB > Login`)
- All 3 case ids exist in MAP. Every sheet title matches its Qase title, and no run has this title yet.
- Left out, and never sent: **row 6, `TC_099` "Case that was not imported"**. Its TC ID isn't a MAP Qase id. It isn't in the first 3 rows anyway, but it will also be left out of the full run unless it's mapped to a MAP id first.
- Sample comment (MAP-1): `[Test Result](https://example.com/results/session-001)`

**Create run 'Regression Test Run Dec 2026 - trial' in Demo (MAP)?** I can't delete a run once it's created.

If you say yes, I'll create it, post the 3 results and give you the run link. Then open it in Qase and check:
- the 3 results are right
- the comment shows a clickable **Test Result** link. If it shows raw `[Test Result](...)` text, I'll use plain comments for the full run.

After that, the full run uses the real title "Regression Test Run Dec 2026" with all mapped rows, after a fresh check. The trial run stays in Qase until you delete it there.


## What actually reached Qase (server log)

(nothing was written to Qase)
