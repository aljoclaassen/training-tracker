# Training Tracker Handover

25 October 2026 · @Aljo Claassen · replaces "Powerbuilding App Handover.md" (9 October 2026) as the working brief

## Brief

**One phone app runs both programmes, Heavy Duty (HD) and Powerbuilding (PB), in alternating blocks, works offline, and is shared with friends.** This chat took it from the first powerbuilding build to the current version: a redesigned look, supersets side by side, a calendar where either plan can run longer, strength charts in History, and Powerbuilding predictions. This is a personal project (gym), not BOA Foundation or Cango Wildlife work output.

**Pick up here:** version **2026-10-28.1** is deployed (adds easy weeks, the Back button for open sheets and theme backgrounds). The owner's last instruction pattern is: list changes for review, commit only when he says "commit". Ask him to confirm, then deploy it (see "Pending").

### Where things live

| Item | Location |
| --- | --- |
| Live app | https://aljoclaassen.github.io/training-tracker/ (GitHub Pages, works offline via service worker) |
| Repository | `aljoclaassen/training-tracker`, branch `main`. Holds only the built files: `index.html`, `sw.js`, `theme.css`, plus `backups/` and `theme-previews/`. The build sources are **not** in the repo. |
| Build sources and tests | `training-tracker-src-2026-10-25.zip` (attach it to the new chat). Contains `build/`, `hd.json`, all tests, a README with setup steps, and the uncommitted 2026-10-23.2 build. |
| Last deployed commit | `9e3c4cd` "Calendar, History clean-up and powerbuilding predictions" (version 2026-10-23.1) |
| Earlier briefs (project files) | "Powerbuilding App Handover.md" (programme data and original rules; if they disagree with the code, the code and this doc win), "HANDOVER_Heavy_Duty.md", "Training_Plan_Heavy_Duty.docx" |

## Must not break

- **Storage key `heavy-duty-tracker-v1`: never change it.** Other keys: `training-tracker-archive` (12 finished weeks per plan), `training-tracker-theme` `{palette, mode, contrast, v: 3}`.
- Old saves and exports must keep loading. `cycle.lengths` is optional; missing means 2-week blocks.
- Exercise IDs stay stable (HD ids like `d1-1`, PB ids prefixed `pb-`).
- Plain language: "reps left", "estimated max". **Never show RPE, RIR or e1RM** (test t2 checks this).
- WCAG AA in all 5 themes, light and dark, with and without extra contrast. 44px tap targets. Usable from 320px wide with no sideways scroll.
- South African English, UK spelling, dates like "23 October 2026".
- `sw.js` VERSION must equal `config.appVersion`. Bump both on every deploy (format `YYYY-MM-DD.n`).

## How to build, test and deploy

1. Unzip the sources into the scratchpad and follow `README.md`: move the tests up a level, run the `sed` path fix, then `cd build && python3 build.py`.
2. `build.py` reads `hd.json`, `pb.json`, `config.json`, `logic.js`, `display.js`, `shell.html`, `theme.css` (marker `/*{{THEME}}*/`) and `header.txt` (handover notes written into the file). It writes `../training-tracker.html` and `../site-pages/{index.html, sw.js, theme.css}`. `gen_theme.py` regenerates `theme.css` from the 5 palettes.
3. Copy the build to `site/new.html` and run the tests:
   - `t2`–`t13`: regression. `t2` is flaky with an intermittent timeout, so rerun it. `t5` needs a local server: serve `site-pages` copied into `srv/training-tracker/` on port 8765; its reload race is flaky too.
   - `p3/pair.py`: supersets. `p3/overlap.py`: 840 superset layouts, must be 0 problems. `p3/audit.py`: contrast, must be 0 fails (17,973 checks at last run).
   - `p4/cal.py`: calendar. `p4/chart.py`: History charts. `p4/lilley.py`: History and PB predictions. `p4/calshot.py`: screenshots.
   - `sheetfix.py` wraps Playwright so tests close and open the exercise sheet like a person would.
4. Deploy: clone the repo, copy `site-pages/{index.html, sw.js, theme.css}` into it, commit with the attribution lines, push to `main`.

## What the app does now (current state)

**Look (theme v3).** Fitness-app style: large titles, a summary card with a ring and colour-coded metrics, weekday tabs with dots, and a bottom nav (Today, Plans, History). The open exercise is a bottom sheet with a scrim (Escape closes it). The rest timer is a live bar at the bottom, or at the top while a sheet is open. A "Next set" pill button sits above the nav. Five themes: Pulse (default), Dune, Glacier, Forge, Bloom. Older theme names map to new ones (`themeMove`). Weights are moderate (700 for numbers and titles, 600 for labels). Settings has Light, Dark or Match phone, plus Extra contrast.

**Supersets.** An open pair shows both exercises side by side (`.pair-group.is-open`, two columns). After A1 is logged, the partner's set for the same round gets focus with the toast "Set N logged. Now X."; after A2, the rest timer points back to A1's next set. In narrow columns, set rows stack the name above the numbers and steppers put the number above − and +. This was tested at 320–412px and 130% text.

**Swaps.** A swap mirrors the original's set rows. Swaps can be saved to repeat every week ("Do this instead every week"). Holds log seconds plus added weight; carries log metres.

**Calendar (Plans page, top).**
- The cycle is `{start, first, lengths[]}`; blocks alternate plans and `lengths[i]` gives each block's weeks (0 to 12, default 2).
- Both plans add or remove **one week at a time**, from 1 to 12 weeks. Past blocks are locked, and the current block can't end before this week.
- Each block shows an HD or PB badge, a run number, its dates and every week. "Now" and "This week" are marked.
- Each block also has notes on what that plan's rules do across it, a long-run tip (4+ weeks), and a "back after N weeks of the other plan" note.
- Buttons: "Show more blocks", "Switch to X this week" (ends the current block without changing earlier weeks), "Set upcoming blocks to 2 weeks". Today's swap line has a "Change in calendar" link.
- **PB counts its weeks across all PB blocks.** A longer run moves on through block 1 (5 reps), block 2 (4 reps), heavy week, test week, then block 1 again. A run that ends on Week A starts the next run at Week B.
- An empty log is moved to the plan's next week when the schedule changes (`realignSlots`). A week with logged sets is never moved.

**History.**
- Plan toggle (HD or PB), then two tabs: **Progress** (opens first) and **Week log**. Changing a picker keeps it in place on screen.
- **Progress:**
  - The exercise picker sits at the top. Below it is the estimated max with its change since the first week.
  - For PB squat, bench and deadlift, a **Week B check** compares Week B to Week B: 2–5% is on track, with notes for below, above and no rise across 3 checks.
  - Three stacked charts on a shared week axis, never two scales on one chart: **Strength (estimated max)**, **Weight (heaviest set)**, **Reps (on that set)**. Tap, drag or use the arrow keys to read any week. Exercises without weight, carries and timed holds get one chart.
  - "Week by week (n)" is a folded table showing week labels and the estimated max.
- **Week log:**
  - The week picker reads "PB run 3 · Week 1 · 14–20 Dec". Under it, a line gives the full dates, "this week" or "last week", and for PB the programme stage.
  - Totals for days, exercises and working sets.
  - Days are folded: "[PB] Day 1 · Week 1: Heavy Squat · n exercises".

**Week labels (from 2026-10-23.2).** Weeks are numbered within their block ("Week 3 of 4"). Each block has a run number ("HD run 2"). HD and PB badges use the calendar colours, but the letters carry the meaning. PB's own "Week A" and "Week B" (lighter and harder week) now appear only as the programme stage.

## Logic rules (as coded)

- **Estimated max** = load × (1 + (reps + reps left) ÷ 30). A single with nothing left is its own max. HD sets go to failure, so this is plain Epley for them. One function, `estMax`, is used everywhere; `loadForReps` reverses it, rounded down.
- **HD (reviewed 23 October 2026, unchanged):**
  - Double progression: at the top of the rep range, add the small step.
  - Inside the range: same weight, +1 rep.
  - After rest-pause or forced reps: same weight, +1 clean rep.
  - Stopped short: repeat.
  - 2 weeks below range: drop about 7.5%.
  - 3 or more HD weeks away: about 90%. Weeks on PB don't count as a break.
  - Warm-ups use your own last warm-up share.
- **PB top set:**
  - Plan rule: at least 1 more rep left than planned → +5 kg (bench +2.5). As planned → same weight. At least 1 fewer → same weight.
  - **Second opinion (`topSetCheck`):** if last week's reps left point to a load at least 3% away, a note is added. Lean lighter if warm-ups feel slow; go heavier only if warm-ups move fast and look the same.
- **PB back-offs:** a percentage lighter than today's top set (10%, then 8%, then 10% by fortnight).
- **PB accessories:** top of the range with the planned reps left on every set → smallest step. Nordic: +1 rep a week up to 6. Carry: +10 kg when all sets felt like 3 left.
- **PB test week (`testTarget`):**
  - Singles are predicted from the freshest estimate: today's last logged single, else last time's best set. The targets are the loads for 1 rep with 3, 2 and 1 left. Example: after 140 kg × 1 with 2 left, 135 / 140 / 142.5 kg.
  - The final single has a technique cue.
  - The extra try is offered only after a clean final single (+5 kg squat and deadlift, +2.5 kg bench).
- **Top-set finder:** unchanged from the original brief (first guess from HD weights, warm-up ladder, reps-left response).
- **Thomas Lilley input:** public material is mostly podcast titles, chapter lists and descriptions. Themes used: peak less (testing more often won't help), technique first, reps-left autoregulation. The owner may send a specific source to check against.

## Decisions made in this chat

- Supersets side by side. The overlap fix stacks set names above their numbers.
- Theme work went through previews (Summit, Tempo, a mix), then a Fitness-style concept with 5 multi-colour themes. The owner chose "Look and layout" and "Replace with the 5 new". The CSS backups are in the repo under `backups/`.
- Either plan can run longer. One-week steps for both plans (PB was 2-week steps until 23 October).
- History strength line added. Charts are separate so two scales never share one chart.
- History week labels: letters (A, B, C) were replaced by numbers plus HD or PB badges and run numbers, at the owner's request ("A of 2" was confusing).
- Workflow: for bigger changes, list them for review before committing. Commit only on the owner's "commit".

## Pending

1. **Deploy 2026-10-23.2** (week numbers, HD and PB badges, run numbers, shorter week picker) once the owner confirms "commit". The files are already built: `site-pages/` in the zip build, or rebuild from the sources. It passed t2–t11, `p4/cal`, `p4/chart`, `p4/lilley` and the audit (0 fails). Commit message suggestion: "History and calendar: numbered weeks, HD and PB badges, run numbers".
2. **Optional:** put the build sources in the repo (for example a `src/` folder) so future chats don't need the zip. Ask first.
3. **On hold (don't build unless asked):** a warm-up % readout and a main-set suggestion.
4. **Open items from the original brief:**
   - deadlift test stance setting;
   - which two muscle groups get the extra set in fortnight 2;
   - HD changes deferred from week-1 review (easy bike in HD weeks; flat-bench variation);
   - whether the Word plan gets a PB section.

*General training guidance, not medical advice.*

## 25 October 2026 addition

- **Legs A to Legs B (HD only):** once Legs A is logged, the Legs B main set for Leg Extension, Standing and Seated Calf Raise (`CONFIG.hdWeekPairs`) starts from that result (weight and reps, same unit only, missed partners ignored). Code: `rowTarget` (`from: "partner"`) and `partnerFor` in display.js. Test: `tests/p4/legsab.py`. Powerbuilding is deliberately untouched: its targets come from the programme.
- **Open:** the owner is considering removing one calf day in HD (probably the Day 3 one). Not started.
- **Superset label (26 October 2026):** paired groups start with a red "Superset" tag in both plans.
- **Extras picker (26 October 2026):** "Add extra exercise" opens a picker. Suggestions come from `CONFIG.extraSuggestions` (per plan and day, 10 each, trimmed of anything already in the day or added). Swap options come from the plan's swap text (PB), saved swaps and other versions of an exercise (HD), each shown as "instead of X" and skipping holds. "Type my own" is the old blank form. Lunges are offered as Dumbbell Walking Lunges, Barbell Walking Lunges and Zercher Lunge. Code: `extraPickOptions`, `extraPickerHTML` in display.js. Test: `tests/p4/extras.py`. The suggestion lists were written by Claude and are for the owner to edit.
- **HD session time (26 October 2026):** each HD day shows "Takes about 50–60 min, warm-up sets and rests included." It is an estimate from the plan's sets and rests (`hdSessionTime` in logic.js, numbers in `CONFIG.hdTime`), with no general warm-up counted. Owner to time real sessions and tune `hdTime`. Test: `tests/p4/hdtime.py`.

## 28 October 2026 addition (version 2026-10-28.1)

- **Easy weeks:** the week after every PB test week is an easy week (for either plan) from `CONFIG.easy.autoFrom` (2 November 2026) on; the owner can also make any current or future week easy, or turn an automatic one off, from the calendar ("Make easy" / "Make normal"). Stored as the optional `cycle.easy` map `{weekNumber: true|false}` (week numbers count from `cycle.start`), sanitised in `normaliseState`, kept by every cycle-changing function (`withEasyOf`, `withEasyWeek`). `weekInfo` is now a one-pass scan that adds `easy`, `easyAuto` and `hardRun`; a PB easy week does not use up a place in the PB block cycle. With 2-week blocks the week after a test week is usually the first HD week, so it shows as an HD easy week.
- **PB easy week:** same exercises. Main lifts 2 x 5 with 4 left, from the best estimated max in last week's sets; other exercises about half the sets, 3 left, same weight as last time; carries, Nordics and sprints skipped; bike and stretching kept; shorter session times. Code: `easyPbItem`, `easyPbTarget`. Settings: `CONFIG.easy.pb`.
- **HD easy week (deload):** only the exercises in `CONFIG.easy.hd.keep` per day (the owner can edit these); the rest show as skipped. Targets are last time's weight for last time's reps minus 3 (`hdDeloadTarget`). Easy weeks do not replace last week's numbers (`startNewWeek` skips `loadAsLastWeek`), so the next hard week builds on the last hard one. The design for the HD deload is Claude's own (no HD-specific research).
- **Nudge:** after `CONFIG.easy.nudgeWeeks` (6) hard weeks in a row, Today and the calendar suggest an easy week (not shown if an easy week is already due within two weeks).
- **Back button:** opening an exercise or superset sheet adds one history entry, and phone Back closes the sheet instead of leaving the app (`syncSheetHistory`, `popstate` handler in display.js).
- **Theme backgrounds:** each theme has a CSS-gradient "canvas" behind the cards (`--canvas` in theme.css, made by `gen_theme.py`, drawn by `body::before`); Extra contrast turns it off. Worst-case text contrast over it was measured (muted text 4.9:1 or better).
- **Tests added:** `tests/p4/easy.py`, `back.py`, `canvas.py` (contrast over the canvas), `easyshot.py`, `canvasshot.py`, `tests/p3/audit_easy.py`. `p4/cal.py` needs the clock fixed to 22 October 2026 (it fails on later dates; this is old).

## 9 November 2026 addition (version 2026-11-09.1): Heavy Duty layout 2

- **Owner's own program (he wrote it; do not rework it without asking):** four days. Day 1 Monday Legs, Day 2 Tuesday Chest and Biceps, Day 3 Wednesday rest (a `rest: true` day in hd.json, built as a rest session like the PB test-week rest), Day 4 Thursday Shoulders and Triceps, Day 5 Friday Back and Rear Delts. Saturday and Sunday off. Optional exercises carry `optional: true` (not counted, not in the time estimate). One superset: DB Incline Fly (A1, `d2-0`) into Barbell Incline Bench Press (A2, `d2-2`).
- **Heavy Duty supersets:** `buildHdSession` now groups consecutive items with the same pair letter into a pair block (the block shows the group title). Rounds line up from the working set back (`logSet` in display.js): the fly keeps 1 warm-up and the bench 3, so bench warm-ups 1 and 2 come first.
- **"Or" slots are one exercise with variations:** Back or Zercher Squat (SQUAT), Hack or Pendulum Squat (HACKPEND), Barbell Curl or Bicep-Biased Pulldown (CURLPD), Preacher or Machine Curl (PREACHER + machine), Hammer or Concentration Curl (HAMCON), Smith or Behind-the-Neck Press (OHP + smith), Tricep Extension or JM Press (TRIEXT + jm-barbell, jm-ez), DB Skull Crusher or DB Tricep Extension (DBEXT, new), One-Arm Pushdown (+ reverse grip). A variation may carry its own `rows` and `reps`.
- **History transfer:** `CONFIG.hdMoves` maps old ids and variations onto the new plan (`hdMove`, `hdMoveSlot`): last week's entries, variation history, units, streaks and saved swaps; where the new id already has last week's entry the moved one goes into variation history. `CONFIG.hdNameMoves` renames best-set history keys. Safe to run repeatedly; runs on load, on "load last week" and on restore. Day-keyed data (extras, saved extras, missed days, swaps log) is renumbered once per device (`hdRemapDays`, old Day 3 to 5, old Day 5 to 1, guarded by `state.hdLayout`). Exports now carry `layout: 2`; archived weeks without it get their extras renumbered on view (`hdArchiveExtras`).
- **Retired exercises** (`hd.json` `retired`, with the day they now show under): Sumo Deadlift, both single-leg curls, Bayesian Curl, the one-arm pulldown and rear delt supersets, Overhead Cable Extension, and the old Legs B and back-day calf ids. They are in `EXERCISES` (marked `retired`) so past weeks still show them, never in a session; a week logged on the old plan exports them as they were.
- **Removed:** the Legs A to B suggestion (`hdWeekPairs` is empty; the partner code stays for a future repeat). `CONFIG.easy.hd.keep` and `extraSuggestions.hd` re-keyed to the new days.
- **Tests:** `tests/p4/hdlayout2.py` (plan shape, variations, history transfer, renumbering, rollover, superset rounds). `legsab.py` and `legsabshot.py` removed; `hdtime.py`, `extras.py`, `easy.py` updated for the rest day.

## 9 November 2026, second addition (version 2026-11-09.2)

- **Plans page in two sections:** Plan (opens first: plan switch, today card, day tiles, guide, day tables) and Blocks (the calendar). `state.ui.planSection`. "Change in calendar" and "Choose an easy week" open Blocks. Blocks has a Now and Next card, a strip of block chips that jump to and open a block, each block folds (current one open by default, `state.ui.calOpen` remembers), and the repeated block rules are one "How blocks work" guide. Rest-day tiles now look like rest.
- **Powerbuilding hint on Heavy Duty (information only, never the target):** `CONFIG.pbHints` maps a Heavy Duty exercise (and variation) to Powerbuilding exercises with a factor. `pbHint` takes the best estimated max (load × (1 + (reps + reps left) ÷ 30)) in the newest Powerbuilding week that logged it, times the factor, and turns it back into a load for the bottom of the Heavy Duty rep range to failure, rounded down. Same unit only. Pairs: back squat, incline bench (flat × 0.95, Claude's assumption), military press, stiff-leg/Romanian deadlift, leg press, leg curl. Lifts done after a pre-exhaust say so.
- **Cable fly** (`d2-4`, was Cable Crossover): high to low, low to high, or both (one set each). Old crossover logs count as high to low.
- **One-arm row option** (`d3-onearm`, optional, back day after the cable row): high-to-low one-arm cable row or machine one-arm row. The old one-arm machine Lat Row history moves here (`hdMoves` variation value "id|variant"); phones that already ran 2026-11-09.1 lost it from variation history, so `hdSeedFromArchive` refills it once from the archived weeks (`CONFIG.hdArchiveSeeds`, marker `hdSeeded`).
- **Incline bench** (`d2-2`) is a choice: barbell on the fixed incline bench, or Smith machine with an adjustable bench (INCBENCH, same 3 warm-ups). Old logs count as barbell. The PB hint covers the barbell only; the PB bench first guess tries barbell, then Smith (`hdSourceVariants`).
- **Shoulder press** (`d4-0`): behind-the-neck or military, on a barbell or the Smith machine (OHP has four options; `smith` is the military Smith press).
- **Fix:** the Powerbuilding squat first guess (`hdWorkingKg`) now reads the back squat variation only, never Zercher.
- **Tests:** `tests/p4/plansections.py`, `tests/p4/pbhint.py`; `hdlayout2.py` and `easy.py` updated.
- **Version 2026-11-09.3:** Past blocks and the forced reps and rest-pause guide below.
- **Past blocks** (Blocks section, `pastBlocksHTML`): every block whose last week is before this week, newest first, with dates, length and easy weeks, plus weeks and blocks per plan. Closed by default. The Now card adds "N hard in a row, counting this one" (from `weekInfo().hardRun`, which counts from `CONFIG.easy.autoFrom`, 2 November 2026). Test: `tests/p4/pastblocks.py`.
- **Forced reps and rest-pause guide (Heavy Duty):** `hdTechWeek` sets the week's phase from the block in the calendar: week 1 re-entry (none), last week peak (two a day), weeks between build (one a day), easy week none, one-week block re-entry; after more than `CONFIG.techniques.capAfterHard` (6) hard weeks in a row a peak stays build. `hdTechPicks` picks per day: the first main lift (`techMain` in hd.json) that allows a technique, and at peak one other exercise after it, from another muscle when possible. Never optional exercises, the first half of a superset, anything before the day's first main lift, or an exercise whose working set last week fell below its rep range. Allowed techniques per exercise or variation: `tech` (`rp` rest-pause, `fr` forced reps) in hd.json; none on free-weight squats, deadlifts, barbell rows or the behind-the-neck barbell press. Shown as a line in the session head, a tag on the card, a how-to in the open card, and a "Forced reps and rest-pause" guide on the Plans page. The 1-then-2 dose is Claude's design, informed by Drinkwater 2007 (forced reps added nothing), Prestes 2019 (rest-pause), Morán-Navarro 2017 (failure slows recovery 24 to 48 h). Test: `tests/p4/techniques.py`.
- **Version 2026-11-09.4, error banner:** the red banner used to say "couldn't run on this browser" for any uncaught error. Now `window.reportAppError` (build.py compat layer) shows "Something in the app went wrong. Your logs are safe.", the error message, a "Copy error details" button (version, place, stack, browser) and Close. The non-essential extras (technique guide, Powerbuilding hint, past blocks, archive refill) run through `safe()` in display.js, so a failure reports but never stops the page drawing. `hdMoveSlot` and `hdSeedFromArchive` skip null records. Test: `tests/p4/errorbanner.py`.
- **Version 2026-11-10.1:** Stiff-leg or Romanian deadlift tracks barbell, dumbbells and Smith machine apart (SLDL; the old "barbell or dumbbell" history counts as barbell; this week's Monday set was moved to dumbbells once by `CONFIG.hdWeekFixes`, marker `hdFixesDone`). Cable fly is two exercises, not optional: Low to High (`d2-cflylow`, new) then High to Low (`d2-4`, keeps the crossover history; old low-to-high logs move to `d2-cflylow`). DB Row (`d3-5`, DBROW) and T-Bar Row (`d3-2`, TBAR) each choose bent over/standing or chest-supported; old DB row logs count as bent over, old T-bar logs as chest-supported (the owner always used it). DB Rear Delt Fly (`d3-dbrdfly`) added after the cable rear delt fly. Test: `tests/p4/split3.py`.
- **Version 2026-11-10.2:** Hex Bar Deadlift (`d3-hexdl`, part of back day, not optional) as the finisher, first in Lower Back so it comes before the back extension. Never done before → first target from `CONFIG.hdFirstGuess`: the heaviest logged set of the Powerbuilding hex-bar farmer's carry (newest week, not swapped; else best-set history) × 1.10, rounded down to 2.5 kg, for the bottom of the rep range. Once logged, its own history takes over. `rowArgs` now carries `pbSlot` for Heavy Duty items. Test: `tests/p4/hexdl.py`.
- **Version 2026-11-11.1, shoulder day:** DB Lateral Raise (`d4-dblat`, new id, A1) supersets into the shoulder press (`d4-0`, A2), Mentzer's pre-exhaust; the press keeps its extra warm-up first (rounds line up from the working set). Machine lateral raises are a separate optional exercise (`d4-machlat`, standing or seated). Old `d4-3` Lateral Raise is retired and its history split by `hdMoves`: dumbbell to `d4-dblat`, standing (and unlabelled) and seated to `d4-machlat`. First DB lateral target with no Heavy Duty history: `hdFirstGuess` mode "reps" from the Powerbuilding lateral raises (best estimated max × 0.95, to the bottom of the range, 1 kg steps). One-arm pushdown renamed Underhand One-Arm Pushdown; its reverse-grip option folded into cable. Overhead Cable Tricep Extension (`d4-ohcable`) is back as optional with its old history. Test: `tests/p4/shoulders2.py`.
- **Dips supersets (same release):** DB Chest Press (`d2-dbpress`, B1) into Chest Dips (`d2-cdips`, B2), and Tricep Pushdown (`d4-7`, B1) into Tricep Dips (`d4-tdips`, B2). One dip set, after the partner's last set (rounds line up from the working set back). Dips log added weight, 0 for bodyweight. Pushdown is now a superset first half, so the peak-week technique pick on Thursday moves to the tricep extension.

## 6 December 2026 addition (version 2026-12-06.1): Upper, Lower, Push, Pull, Legs

- New plan "ul" in `src/ulppl.json`, followed every week outside the block calendar. Design: ADR 0002 (`docs/decisions/`). Brief: `docs/brief-ulppl.md`. From now on `CHANGELOG.md` at the repo root is the release record.
- State: `state.ul` (slot), `state.ulCycle` (one-plan cycle, `only: "ul"`), `state.activePlan` ("ul" or null), `state.ulDecided`. A save without `ulDecided` moves to the plan once. `planReady()` replaces `!!state.cycle` where the page decides whether a plan is set up; `cycleOf()` returns `state.ulCycle` while the plan is followed.
- Built items: Heavy Duty-style exercises via `hdBuiltItem` (plan "hd", `ul: true`); strength exercises via `ulStrengthItem` (plan "pb", `ul: true`, kind "ultop" or "accessory"). New rules: `ulTopTarget`, `ulFirstGuess` (`CONFIG.ulFirstGuess`), `applyUlEasy` and `ulEasyTarget` (`CONFIG.easy.ul`).
- Archive and exports know "ul" (`ulppl-week-*.json`). Tests: `python3 src/tests/run.py`; new tests in `src/tests/p5`.
