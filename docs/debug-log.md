# Debug log

Every bug, in the Debugging Protocol's order: symptom, how it was reproduced, cause, fix, and the test that guards it.

## 14 December 2026: white screen with signal after an update (fixed in 2026-12-14.1)

**Symptom (Android, home-screen app):** after the 2026-12-10.1 update, the app took a long time to open on a white screen whenever the phone had signal, sometimes only opening after several tries. In airplane mode it opened instantly. It kept offering "Update" although nothing new had been published after 13 December 2026, and tapping Update led to the white screen again. The new exercises were showing, so the new page was running. No logs were lost.

**Stabilised:** open in airplane mode, then switch data back on; logging works either way.

**Reproduction:** not reproduced exactly on a computer. The live files matched a clean build and were published once, successfully. The same update path, run in desktop Chrome on a deliberately slow connection (3 seconds per answer), worked: instant openings, one update, no repeat offers. A version of the old helper with its saved copy deleted also opened normally there, because the browser's own short-term cache filled the gap.

**Cause (from the evidence):** opening in airplane mode is instant, so the saved copy and the data are fine. Opening with signal waits, so the old helper (up to 2026-12-10.1) was answering from the network instead of its saved copy. The repeated Update offer means the phone held a new helper that never took over. The old helper had three weak points that allow this:
1. It only looked in its own version's saved copy. If that copy was missing or incomplete, every opening went to the network, and on a weak signal that is a long white screen.
2. Installing an update needed a tap. The tap message could go to a helper that was no longer the waiting one, leaving the prompt to come back.
3. It reloaded the page the moment a new helper took over, so an update could blank the screen mid-session.

**Fix (`src/build/sw.template.js`, `setupOffline` in `src/build/display.js`):**
- Opening the app always uses a saved copy: this version's, else any older version's. The network is only used when no copy exists, and that answer is saved for next time.
- A new version checks every file it saves (no failed or redirected answers) and takes over by itself; the old copy is deleted only once the new copy is confirmed complete.
- The page is never reloaded under you; a bar offers Reopen now.
- Settings, About this app, shows the version on screen and the offline copy's version, so the next report can say exactly what the phone holds.

**Regression test:** `src/tests/p6/offline_update.py` serves the app from a local server that waits 3 seconds per answer, then checks: instant opening of an installed copy; instant opening while an update downloads; the update installs without a tap; no reload under you; Reopen shows the new version; no repeated offer on two reopenings; Settings shows the saved copy; after the phone clears the copy, the app still opens and the next opening is instant again; offline opening is instant.

**Still to confirm on the phone:** after 2026-12-14.1 arrives, Settings, About this app should show the same version twice and "saved".
