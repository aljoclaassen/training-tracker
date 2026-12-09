# Changelog

Newest first. Versions are the release date plus a number for that day (see `docs/guide.md`). Releases before
2026-12-06.1 are recorded in `src/HANDOVER.md` (written after the fact).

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
