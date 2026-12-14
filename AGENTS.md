# AGENTS.md: rules for this repo

Personal training tracker (not Cango Wildlife or BOA Foundation work). Follow the App Build SOP and the Concepts
handbook in the `build-standards` repo.

- **Never change the storage key** `heavy-duty-tracker-v1`. Old saves and exports must keep loading.
- **Exercise IDs stay stable.** Heavy Duty ids like `d1-1`, Powerbuilding `pb-…`, Upper, Lower, Push, Pull, Legs `ul-d…`.
- **One real copy of each programme:** `src/hd.json`, `src/build/pb.json`, `src/ulppl.json`. Edit those, never the built files.
- **Build and test:** `python3 src/tests/run.py` (builds, then runs every test). All must pass or be listed SKIP with a reason.
- **Release:** raise `appVersion` (`src/build/config.json`) and `VERSION` (`src/build/sw.template.js`) to the same
  value, rebuild, copy `src/site-pages/{index.html, sw.js, theme.css}` to the repo root, update `CHANGELOG.md` and
  `docs/guide.md`, merge to `main` through a pull request.
- **Plain language in the app:** "reps left", "estimated max". Never RPE, RIR or e1RM.
- **Accessibility:** WCAG AA in every theme, 44 px tap targets, usable from 320 px wide.
- **Writing:** South African English, UK spelling, dates like 6 December 2026.
- **Plans:** a built exercise's `plan` field is its style ("hd" or "pb"); the plan it belongs to is `EXERCISES[id].plan`.
  "Is a plan set up?" is `planReady()`, not `state.cycle`. See ADR 0002.
- **Offline helper (`src/build/sw.template.js`):** opening the app must never wait on the network, updates install
  themselves, and the page is never reloaded by the app. Its rules are at the top of the file; see
  `docs/debug-log.md`, 14 December 2026, and keep `src/tests/p6/offline_update.py` passing.
