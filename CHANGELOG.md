# Changelog

Newest first. Versions are the release date plus a number for that day (see `docs/guide.md`). Releases before
2026-12-06.1 are recorded in `src/HANDOVER.md` (written after the fact).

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
