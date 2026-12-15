# Training tracker: App Guide

What the training tracker is, how it is built, and why, in plain language. General ideas (server, browser storage, build script, cache and so on) are explained once in the Concepts handbook in the `build-standards` repo; this guide refers to its entries by number. Version 7, 15 December 2026, matching app version 2026-12-15.1.

**Status:** live and in daily use at https://aljoclaassen.github.io/training-tracker/. A personal project, shared with friends; not Cango Wildlife or BOA Foundation work.

## 1. What it does

One phone app runs three training programmes. **Upper, Lower, Push, Pull, Legs** is the one followed from 6 December 2026: the same five days every week. **Heavy Duty** and **Powerbuilding**, which alternate in blocks of weeks, are paused with all their logs kept, ready for the block redesign. It shows each day's session, the target for every set, logs what was actually lifted, works out the next targets, and keeps history and strength charts. It works without signal in the gym.

| Screen | What it holds |
| --- | --- |
| Today | This day's session, set by set, with targets, rest timer and the "Next set" button |
| Plans | **Plan:** the programme, day by day, plus its guide. **Blocks:** on Upper, Lower, Push, Pull, Legs: easy weeks and the way back to blocks. On Heavy Duty and Powerbuilding: the calendar of blocks, easy weeks, past blocks, and the way to Upper, Lower, Push, Pull, Legs |
| History | Pick the plan at the top: Heavy Duty, Powerbuilding or Upper Lower (the plan you are on is chosen for you). **Progress:** estimated max, heaviest set and reps, each on its own chart. **Week log:** every logged week |
| Settings | Theme (5 colour sets), light, dark or match phone, extra contrast, plan schedule. **About this app:** the version on screen and the version of the offline copy, and whether it is saved |
| Week options | Export this week, Load last week, Start new week, Restore from backup |

### Updates (from 2026-12-14.1)
- The app always opens from the copy saved on your phone, with or without signal. It never waits on the network to open.
- A new version downloads in the background and installs itself; there is no Update button to tap.
- The page is never reloaded while you use it. When a new version has taken over, a bar says "The app has updated" with **Reopen now**; your logs are already saved, so reopening is safe. Or just keep going: you get the new version the next time you open the app.
- If the phone clears the saved copy, the next opening uses the network once and saves a copy again.
- The one exception is the first update from 2026-12-10.1 or older: that version reloads the page by itself once when the fix arrives.

## 2. How the parts fit together

```text
 Source files (src/)          Build script            Published files            Your phone
 hd.json, pb.json,      ──>   src/build/build.py ──>  index.html, sw.js,   ──>   browser opens the app;
 logic.js, display.js,        (Python)                theme.css on               logs are saved in the
 shell.html, theme.css,                               GitHub Pages               phone's browser storage
 config.json
```

| Part | Lives in | Job |
| --- | --- | --- |
| `src/hd.json` | The repo | The Heavy Duty programme, as data |
| `src/build/pb.json` | The repo | The Powerbuilding programme, as data |
| `src/ulppl.json` | The repo | The Upper, Lower, Push, Pull, Legs programme, as data: the one real copy |
| `src/build/logic.js` | The repo | The rules: targets, progression, estimated max, calendar |
| `src/build/display.js`, `shell.html`, `theme.css` | The repo | The screens and the look |
| `src/build/config.json` | The repo | Settings, including `appVersion` |
| `src/build/build.py` | The repo | Assembles everything into the published files (Concepts handbook, entry 23) |
| `index.html`, `sw.js`, `theme.css` at the top of the repo | The repo, published by GitHub Pages | The app as the phone receives it. Never edited by hand: always rebuilt |
| `sw.js` (built from `src/build/sw.template.js`) | The repo, published | The offline helper: keeps a saved copy so the app opens with no signal, and installs updates (see Updates below) |
| `docs/debug-log.md` | The repo | Every bug found: symptom, cause, fix and the test that guards it |
| `src/tests/` | The repo | 48 automated test scripts, run with `python3 src/tests/run.py` (Concepts handbook, entry 24) |
| `docs/brief-ulppl.md`, `docs/decisions/` | The repo | The Brief for the new plan and the decisions behind it (ADR 0002) |
| `src/HANDOVER.md` | The repo | The detailed technical record of every version, for Claude and developers |
| Your logs | Your phone's browser storage | Everything you have logged. Not on any server |

## 3. The training ideas behind the app

*General training guidance, not medical advice.*

### Heavy Duty

High-intensity training in the style of Mike Mentzer and Dorian Yates: few sets, taken all the way to failure, with long recovery between sessions for the same muscle.

- **One working set per exercise, taken to failure** after warm-ups. Failure means the last clean rep.
- **Warm-ups as a share of the working weight**, typically 50%, 60% and 70%, staying well short of failure. Fewer warm-ups for later exercises on a muscle that is already warm.
- **Double progression:** when you reach the top of the rep range, add the smallest weight step; inside the range, keep the weight and add a rep; stopped short, repeat.
- **Coming back:** after 3 or more weeks away from Heavy Duty, restart at about 90%. Weeks spent on Powerbuilding do not count as a break.
- **Current layout (your own programme, since 9 November 2026):** Monday legs; Tuesday chest and biceps; Wednesday rest; Thursday shoulders and triceps; Friday back and rear delts; weekends off. Supersets include the DB incline fly into the barbell incline bench, DB lateral raise into the shoulder press (Mentzer's pre-exhaust), and two dips supersets. The back day finishes with the hex bar deadlift.
- **Forced reps and rest-pause** are added in a measured way: none in a block's first week, one a day in the middle weeks, two a day in the last week, none in an easy week. Never on free-weight squats, deadlifts, barbell rows or the behind-the-neck press. The dose is Claude's design, informed by research showing forced reps added little and that training to failure slows recovery by one to two days.

### Powerbuilding

Strength work on the squat, bench press and deadlift, with bodybuilding accessories, aimed at a test of your best single lifts.

- **One top set, then back-off sets** 8 to 10% lighter.
- **"Reps left" instead of jargon.** Effort is how many more clean reps you could still have done: 4 (bar moves fast) down to 0 (failure). The app never shows the technical terms RPE, RIR or e1RM; this was a decision for plain language.
- **Week A and Week B:** a lighter then a harder week, with fewer reps left on the top set as blocks go on: 5 reps, then 4 reps, then a heavy week, then a test week.
- **Test week:** work up through singles to a final single with about 1 rep left, saved as the record.
- **Top-set finder:** when you do not know your starting weight, the app suggests one from your Heavy Duty weights and adjusts it from how many reps you had left.
- Sessions are planned to fit 60 to 90 minutes, warm-up and cardio included, which is why there are supersets.

### Upper, Lower, Push, Pull, Legs (followed from 6 December 2026)

A blend of the two: heavy, explosive strength work early in the week, Heavy Duty failure sets later in the week, every muscle trained twice a week, each session about an hour.

- **Monday Upper and Tuesday Lower (strength):** ramp up (empty bar × 8, 50% × 5, 70% × 3, 85% × 1–2), one **top set** of 3 to 5 reps with **2 left**, then a **back-off set** about 10% lighter. Monday's bench back-off is done close grip. Other strength exercises are 2 sets with reps left. Lower the weight under control and drive it up fast.
- **Top-set rule:** 5 reps with 2 left, or 4 or more left → add 2.5 kg (upper body) or 5 kg (squat, hex bar); 0 left or fewer than 3 reps → 5% lighter; otherwise the same weight and one more rep.
- **Wednesday Push, Thursday Pull, Friday Legs (Heavy Duty):** warm-ups, then one set to failure, with the same double progression as Heavy Duty. Wednesday opens with weighted dips on their own: two working sets at the same weight, going up when both reach 10. Then the incline fly into the incline press (dumbbells or barbell, a pre-exhaust superset), the seated DB shoulder press on its own, the lateral raise on its own, and the overhead extension into the pushdown (since 15 December 2026 the shoulder press comes first and is not a superset). The Romanian deadlift stops 1 rep short; the back extension stops 2 short, because it sits between two hinge days.
- **Shoulders, the priority (from 10 December 2026):** side delts get a lateral raise on Monday (2 sets of 12–15 to failure, after the fly), on Wednesday (a warm-up and 2 working sets, on their own after the shoulder press) and on Thursday (1 set of 12–15, before abs). Rear delts get a rear-delt fly on Thursday after the one-arm row (dumbbells, or the reverse pec deck as the backup; a warm-up and 2 working sets of 10–15). Each works like the dips: same weight on both working sets, up when both reach the top of the range.
- **Chest (from 10 December 2026):** Monday adds a DB chest press after the overhead press and before the Pendlay row, flat or low incline (about 30°), 2 × 8–10 with 2 left; each version keeps its own numbers. Monday's fly is a flat DB fly, with the pec deck as the backup.
- **Free weights first:** where a dumbbell and a machine version both exist, the dumbbell is the default and the machine is the backup.
- **Traps:** the DB shrug moved from Friday to Thursday (its id `ul-d5-shrug` and history are unchanged); Tuesday's hex bar and Friday's carry still load them.
- **Calves:** Tuesday's standing raise, then on Friday a seated raise followed by one standing set with no warm-up. Standing raises (knees straight) grow the calves more than seated ones.
- **Friday's quads:** hack squat first, then leg press with the feet higher, so the two press the legs in different ways.
- **Every leg day has a one-leg exercise:** Tuesday's reverse lunge and single-leg standing curl, Friday's Bulgarian split squat.
- **Hamstrings both ways:** straightening the hip (hex bar, Romanian deadlift, back extension) and bending the knee (standing curl on Tuesday, the Nordic on Friday).
- **Nordic levels:** 1 band-assisted, 2 lighter band, 3 lower and push back up, 4 full. Each level is a variation with its own numbers. Move up after 2 × 5 controlled.
- **Abs** on Tuesday and Thursday: your own mix, each to failure, logged with a tick only. When a movement stops reaching failure within about 15–20 reps, hold more weight.
- **First targets** come from your Heavy Duty and Powerbuilding logs: estimated max, then the load for this exercise's reps (Pendlay row 90% of the barbell row). After the first week the plan's own numbers take over.
- **Variations on strength exercises:** a strength exercise can now have variations (the Monday chest press), like Heavy Duty-style ones. When an exercise's first variation changes, old logs saved without a variation are marked once with the one they were done on (`ulVariantPins` in `config.json`), so a pec deck log is never read as a DB fly.
- **Easy week:** top sets only, about 3 reps short of failure, last hard week's weights; Wednesday to Friday only the first two exercises (a superset counts as one). Choose it in Plans, Blocks. Take one when your top sets slip or you feel run down; the app's suggestion after 6 hard weeks is a reminder, not a rule.
- **Coming later, each with its own Brief:** a light, high-volume explosive week; the block redesign; possibly a Wednesday rest day (a change to `ulppl.json` only).

### How Heavy Duty and Powerbuilding fit together

- **Blocks alternate** between the programmes. Either can run 1 to 12 weeks, adjusted a week at a time in the calendar.
- **Easy weeks:** the week after every Powerbuilding test week is an easy week; you can make any week easy. After 6 hard weeks in a row the app suggests one.
- **Estimated max** links the two: weight × (1 + (reps + reps left) ÷ 30). A set of 100 kg for 5 reps with 2 left estimates about 123 kg. It drives the strength charts, the Powerbuilding test-week targets, and the "Powerbuilding hint" shown on some Heavy Duty exercises.

**Sources used:** Iron Studio Gym's Dorian Yates 4-day split; Fitness Volt on Yates's warm-ups; StrengthLog and Athlean-X on Mentzer's Heavy Duty; Thomas Lilley's public material (peak less, technique first, reps-left autoregulation); Drinkwater 2007, Prestes 2019 and Morán-Navarro 2017 on forced reps, rest-pause and recovery. The full list for the original programme is in "Training Plan Heavy Duty (9 Oct 2026)", kept outside the repo.

## 4. Why it is built this way

Each answer follows the six parts from the SOP.

### Why is there no server?

**Answer:** only one phone uses each copy of the app, so nothing needs to be shared between devices.

**Picture:** a notebook in your pocket. Tour Timer, by contrast, is a whiteboard four devices share, so it needs something in the middle.

**Term:** *server*, Concepts handbook entry 3.

**Turned down:** a server and accounts, which would cost money, need looking after, and hold friends' training data somewhere other than their own phones.

**What would change it:** wanting the same logs on two devices, or a coach seeing a friend's logs.

### Where are my logs, and what if I lose my phone?

**Answer:** on the phone itself, in the browser's storage; a lost phone or cleared browser loses them unless you have exported a backup.

**Picture:** a gym locker that only opens on that one phone.

**Term:** *browser storage*, Concepts handbook entry 10. The app's storage names are `heavy-duty-tracker-v1` (your logs), `training-tracker-archive` (12 finished weeks per plan) and `training-tracker-theme`.

**What to do:** use **Week options, Export this week** regularly and keep the file off the phone (email it to yourself, or save it to cloud storage). An export holds the week, last week's numbers, your best-set history, saved swaps and the other plan's current state, so **Restore from backup** on a new phone lets you carry on where you were. Older weeks in the Week log are not in the export file.

**Why the name `heavy-duty-tracker-v1` must never change:** the app finds your logs by that name. Change it and the app opens empty, as if you had never trained.

### Why is the app one large file built by a script?

**Answer:** the published app is one 560 kB file; editing small source files and rebuilding is far safer than editing that file by hand.

**Picture:** a book's chapters are edited separately, then bound the same way every time.

**Term:** *build script*, Concepts handbook entry 23.

**The rule:** never edit `index.html` at the top of the repo directly. Change the source in `src/`, rebuild, test, then publish.

### Why is the programme kept in `hd.json` and `pb.json`?

**Answer:** keeping the programme as data, separate from the code, means an exercise can change without touching the rules or the screens.

**Picture:** the ingredients, kept apart from the recipe method.

**Term:** *code and data*, Concepts handbook entry 9. The repo's copy is the one real copy of the programme. Every earlier version is in the repo's history; for example, Heavy Duty before the 8 November change is at github.com/aljoclaassen/training-tracker/blob/c64e092/src/hd.json.

### Why do exercises have ID codes like `d2-2`, and why must they stay the same?

**Answer:** the app files every logged set under its exercise's ID; if an ID changed, that exercise's history would look like a brand new exercise.

**Picture:** a member number at the gym. Your name on the card can change; the number keeps your records together.

**How changes are handled:** when the plan was redesigned on 9 November, the app was given a map of old IDs to new ones (`hdMoves`) so history moved across. Retired exercises stay in the app, marked retired, so past weeks still show them.

### Why does the new plan reuse the Heavy Duty and Powerbuilding code?

**Answer:** each exercise in `ulppl.json` says its style, and the app builds it with the code that already runs that style, so every rule, screen and test keeps working on it.

**Picture:** a restaurant adding a set menu. The kitchen cooks dishes it already cooks; only the menu card is new.

**Term:** *ADR* (architecture decision record): a short file recording a hard-to-reverse choice and why. This one is `docs/decisions/0002-ulppl-reuses-both-plan-styles.md`.

**Why not new code:** the existing rules are covered by tests; rewriting them would bring new bugs into things that work. Only the top-set rule, first targets and the easy week are new.

**What would change the answer:** a future plan whose exercises fit neither style.

### Why aren't abs tracked with numbers?

**Answer:** abs grow from hard sets near failure, and a mix that changes every time gives numbers that point to nothing you would act on, so a tick records that the work was done.

**Picture:** a stamp card at a coffee shop: it counts visits, not what you ordered.

**Term:** *tick exercise:* an exercise logged as done or not done, with no reps or weight, like the Powerbuilding warm-up.

**Why not track it like the rest:** tracking pays off where small weight increases add up (squat, bench, rows). The one risk without numbers is that the work drifts easy; the rule "hold more weight when you no longer reach failure within 15–20 reps" covers it.

**What would change the answer:** a fixed ab exercise you want to load up over months, such as weighted decline crunches; that one could be tracked on its own.

### Why do versions look like 2026-11-11.1?

**Answer:** each release is named by its date plus a number for that day, which is simple and shows at a glance how recent it is.

**Term:** *version*, Concepts handbook entry 18. The SOP's MAJOR.MINOR.PATCH style suits apps with outside users; for this personal app the date style stays. The version is set in two places that must match: `appVersion` in `src/build/config.json` and `VERSION` in the service worker. If they differ, phones may keep the old copy (Concepts handbook entry 12).

### Why are there 46 test scripts?

**Answer:** each one uses the app in a browser the way you would and checks a feature still works, so a change in one place cannot silently break another.

**Term:** *automated tests*, Concepts handbook entry 24. Examples: one checks the words RPE, RIR and e1RM never appear; one checks text contrast in every theme (about 18,000 checks); one checks history moved correctly in the 9 November redesign.

**How to run them:** `python3 src/tests/run.py` builds the app and runs every test, with no setup. Five older tests are listed as SKIP with the reason: they need files or a local server the repo does not hold. The `p5` tests cover the new plan.

## 5. Common jobs

| Job | How |
| --- | --- |
| Change an exercise, sets, reps or rest | Ask Claude in APP Training; it edits `hd.json` or `pb.json`, rebuilds, runs the tests and gives you the release |
| Release an update | Raise `appVersion` and the service worker `VERSION` to the same value, rebuild, run the tests, copy the built files to the top of the repo, commit with a clear message, push |
| Back up your logs | Week options, Export this week. Keep the file off the phone |
| Move to a new phone | Open the app on the new phone, Week options, Restore from backup |
| Make a week easy | Plans, Blocks, the week, Make easy (on Upper, Lower, Push, Pull, Legs: this week or next week) |
| Change the new plan | Ask Claude in APP Training; it edits `src/ulppl.json`, rebuilds, runs the tests and gives you the release |
| Go back to Heavy Duty and Powerbuilding blocks | Plans, Blocks, "Go back to Heavy Duty and Powerbuilding blocks". Return with "Follow Upper, Lower, Push, Pull, Legs instead" |
| Run a plan longer | Plans, Blocks, add or remove a week |
| Something went wrong | The red banner has a "Copy error details" button. Paste the details to Claude with what you were doing |

## 6. Open items

- Split `src/HANDOVER.md` into the SOP's standard pieces: brief, decisions log, CHANGELOG. Its dated additions already work as a changelog.
- Tag the current version as a GitHub release.
- Bring back the five skipped tests: keep their version 1 fixture files in the repo and add a small local server to the runner.
- Write ADR 0001 (the stack) after the fact.
- Upper, Lower, Push, Pull, Legs: the explosive week, the block redesign and a possible Wednesday rest day, each with its own Brief.
- Friends' phones: a save from before 6 December 2026 also moves to Upper, Lower, Push, Pull, Legs once; they can go back in Plans, Blocks.
- Remove `backups/` and `theme-previews/` from the top of the repo; Git already keeps every earlier version.
- From the original brief: the deadlift test stance setting; which two muscle groups get the extra set in Powerbuilding's second block.
- The suggestion lists for extra exercises were written by Claude; edit them to your own.
- Time real Heavy Duty sessions so the time estimate matches.

## 7. Where to find more

- `README.md`: the live link and release steps
- `src/README.md`: building and testing
- `src/HANDOVER.md`: the full technical record
- `CHANGELOG.md`: what changed in each release
- `docs/brief-ulppl.md`: the Brief for Upper, Lower, Push, Pull, Legs
- The Concepts handbook, in the `build-standards` repo
