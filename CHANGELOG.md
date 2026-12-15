# Changelog

Newest first. Versions are the release date plus a number for that day (see `docs/guide.md`). Releases before
2026-12-06.1 are recorded in `src/HANDOVER.md` (written after the fact).

## [2026-12-16.1] - 2026-12-16
### Removed
- Friday: the Nordic curl. Its logs stay in History. Friday is about 55 minutes.

## [2026-12-15.1] - 2026-12-15
### Changed
- Wednesday: the seated DB shoulder press now comes before the lateral raise, and the two are no longer a superset. Each has its own rest (press 2 min, lateral raise 60–90 s). The triceps pair is now pair B. Session about 60–65 min.

## [2026-12-14.1] - 2026-12-14
### Fixed
- After an update, the app could open to a white screen whenever the phone had signal (it opened instantly in airplane mode), and kept offering "Update" when nothing new had been published. The offline helper now always opens the app from the saved copy, falls back to any older saved copy, saves the copy again if the phone clears it, and only replaces the old copy once the new one is complete. See `docs/debug-log.md`.
- The note after switching versions no longer says "no targets yet" when a first target is shown.
### Changed
- Updates install themselves; there is no Update button to tap. The page is never reloaded under you: a bar says the app has updated and offers Reopen now.
- Tuesday: the squat can be a back squat or a Zercher squat, each with its own numbers. Back squat is the default; earlier squat logs stay back squat. The first Zercher target comes from Heavy Duty's Zercher squat.
### Added
- Settings, About this app: the version on screen and the version of the saved offline copy.

## [2026-12-10.1] - 2026-12-10
### Added
- Monday: DB lateral raise at the end, 2 sets of 12–15 to failure at the same weight, no warm-up.
- Thursday: rear-delt fly after the one-arm row, reverse pec deck or dumbbells (each keeps its own numbers), a warm-up and 2 working sets of 10–15.
- Friday: standing calf raise after the seated calf raise, one set of 8–10 to failure, no warm-up.
- First targets for the three new exercises from the Heavy Duty lateral raise, rear-delt fly and standing calf raise.
- Monday: DB chest press after the overhead press, before the Pendlay row, flat or low incline, 2 × 8–10 with 2 left. Strength exercises can now have variations.
- Thursday: one set of DB lateral raise before abs.
- Old pec deck logs saved without a variation are marked as the pec deck once, so they are never read as a DB fly.
### Changed
- Wednesday: the lateral raise has 2 working sets at the same weight; the first goes straight into the shoulder press, the second follows the press.
- Monday's fly defaults to the flat DB fly; the pec deck is the backup. The rear-delt fly defaults to dumbbells; the reverse pec deck is the backup.
- DB shrug moved from Friday to Thursday (same id and history).
- History now has an Upper Lower button (it only had Heavy Duty and Powerbuilding, so Upper Lower weeks were saved but hidden). It is the default while Upper Lower is your plan.
- First-guess text for Heavy Duty-style exercises with named rows no longer shows "× undefined".
- Easy week note: take one when top sets slip or you feel run down; 6 weeks is a reminder.
- Session times: Monday about 65 min, Tuesday, Wednesday and Friday about 60 min, Thursday 60–65 min.

## [2026-12-09.1] - 2026-12-09
### Changed
- Friday: hack squat and leg press are now two exercises, both done every Friday. Hack squat first (2 warm-ups and a working set, 8–10), then leg press (one working set, 10–12, no warm-up, feet higher). The old "hack squat or leg press" choice is gone; first targets come from the Heavy Duty hack squat and leg press.
- Easy week on Friday keeps the hack squat and leg press.

## [2026-12-08.1] - 2026-12-08
### Added
- Tuesday: single-leg standing leg curl, each leg its own row.
- Thursday: weighted back extension; DB hammer curl, with a reverse-grip curl as its variation.
- Friday: Nordic hamstring curl as the finisher, with four levels (band-assisted, lighter band, lower and push back, full), each keeping its own numbers.
- Tuesday and Thursday: "Abs: your choice, to failure", logged with a tick and no numbers.
### Changed
- Wednesday: weighted dips first and on their own, a bodyweight warm-up then two working sets at the same weight (the weight goes up when both reach 10). Incline press: dumbbells (default) or barbell.
- Seated cable row is the one-arm DB row's swap.
- Easy week: a superset counts as one exercise.
- A first target also applies when last time was another variation of the exercise.
### Removed
- Ab-wheel rollout (Tuesday) and hanging leg raise (Friday); their old logs stay in history.

## [2026-12-06.1] - 2026-12-06
### Added
- Upper, Lower, Push, Pull, Legs: a five-day plan (`src/ulppl.json`), followed every week outside the block calendar.
  Monday and Tuesday: ramp, top set with 2 left and a back-off set; Wednesday to Friday: Heavy Duty sets to failure
  with pre-exhaust supersets. Every exercise has its swap; variations keep their own numbers.
- First targets from Heavy Duty and Powerbuilding logs (`CONFIG.ulFirstGuess`).
- Easy week for the new plan, chosen in Plans, Blocks.
- Exports, Load last week and Restore for the new plan (`ulppl-week-*.json`).
- Setup panel and block calendar offer the new plan; Plans, Blocks offers the way back.
- `src/tests/run.py`: runs every test from the repo with one command. Six new tests (`src/tests/p5`).
- Brief (`docs/brief-ulppl.md`) and ADR 0002.
### Changed
- A save from before this version moves to the new plan once. Heavy Duty, Powerbuilding and the block calendar are
  kept exactly as they were.
### Fixed
- The tests no longer need a hand-edited folder path.
