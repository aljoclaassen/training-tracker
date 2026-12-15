# Brief: Upper, Lower, Push, Pull, Legs plan
Type: personal   Size: standard   Owner: Aljo   Date: 2026-12-06

## Problem
The new five-day programme (Upper, Lower, Push, Pull, Legs) exists only as a PDF. It cannot be logged, there are no next-session targets, no swaps and no progress history, so it would have to be tracked by hand and the history the app keeps for Heavy Duty and Powerbuilding would be lost.

## Outcome (written as if shipped)
Upper, Lower, Push, Pull, Legs is the plan the app opens on and follows every week, outside the block calendar. Monday and Tuesday log like Powerbuilding (ramp, top set, reps-left check, back-off set); Wednesday to Friday log like Heavy Duty (warm-ups, one set to failure, supersets). Every exercise has its swap and keeps its own numbers. First targets come from Heavy Duty and Powerbuilding history. Heavy Duty, Powerbuilding and all their logs stay untouched, ready for the block redesign.

## Success measure
A full week of all five sessions is logged on the phone, every exercise shows a correct next-session target, and Heavy Duty and Powerbuilding history is unchanged.

## Appetite
2 weeks.

## Rough solution
- `src/ulppl.json`: the one real copy of the programme. Sessions, weekdays, rest days, swaps, and a week type on each session so a later explosive week can be added as a second week type.
- Strength exercises reuse the Powerbuilding top-set logic; failure exercises reuse the Heavy Duty logic.
- The plan gets its own section of saved data under the existing storage key, the same way Powerbuilding has `state.pb`.
- First targets use the app's existing borrow-from-a-related-exercise method, with the factors in the programme PDF (estimated max = weight × (1 + reps ÷ 30); top set of 5 with 2 left = estimated max ÷ 1.233; Pendlay row × 0.9; incline from flat × 0.95).
- The app opens on this plan and does not schedule blocks for it.
- A one-week break (taken before starting) changes nothing: the 90% restart applies only after 3 or more weeks away.

## Rabbit holes
1. Mixing strength and failure exercises in one plan. The app assumes a plan is all one style. Riskiest unknown: the first slice is Monday alone, end to end (log, save, reload, next week's target).
2. Leaving the block rotation must not trigger missed-week prompts or easy-week nudges for Heavy Duty or Powerbuilding.
3. The easy week needs this plan's own rules: strength lifts top set only; Heavy Duty days keep the first two exercises.
4. Old saves and exports must keep loading.

## No-gos
- No changes to the Heavy Duty or Powerbuilding plans or their logs.
- No change to the storage key `heavy-duty-tracker-v1`.
- No block redesign (its own Brief later).
- No explosive week in this build (its own Brief later).
- No extra rest day yet; rest days live in `ulppl.json` so one can be added by editing that file.
- No intensity techniques; no new themes.

## Data and approvals (work apps)
Personal app. Logs stay in each person's own browser; nothing leaves the phone. No POPIA risk. Owner sign-off only.

## Decision
Go   Signed off by: Aljo, 2026-12-06

## Shape (phase 2): tickets
Build order. Each ticket is one small slice on the `ulppl-plan` branch, ending with evidence.

| # | Ticket | Done when |
| --- | --- | --- |
| 0 | Test harness runs from the repo (replace the hard-coded folder path) | The existing tests pass against today's build, run from the repo |
| 1 | `src/ulppl.json`: all five days, sets, reps, rest, swaps, variations, week type, rest days | The build reads it and a test checks every day's exercise list against the programme PDF |
| 2 | Monday end to end: strength rows (ramp, top set, reps-left check, back-off) and the pec deck failure set in one session | A browser test logs Monday, reloads, and next week shows the right targets |
| 3 | Tuesday to Friday: supersets (Wednesday A, B, C), per-leg and per-arm rows, carry in metres, plank in seconds | A browser test logs a full week |
| 4 | Swaps and variations, app rules (own numbers, no crossover, return advice) | A test swaps, returns, and checks targets on both |
| 5 | First targets from Heavy Duty and Powerbuilding history | Seeded history gives the PDF's worked examples: squat 125 kg, bench 90 kg; incline 70 kg (see note) |
| 6 | Active plan at start-up; no block scheduling; no false prompts for Heavy Duty or Powerbuilding | A test with an existing save shows no missed-week or easy-week prompts and Heavy Duty and Powerbuilding data unchanged |
| 7 | Easy week for this plan; export and import tagged with the plan; old exports still load | Tests pass for all three |
| 8 | Release: App Guide section, CHANGELOG, ADR, version bump | Checked on a phone; version recorded |

**If the appetite runs out:** cut ticket 7 first, then ticket 5 (first weights entered by hand instead).

**Riskiest unknown and its plan:** ticket 2 proves a plan can mix strength and failure exercises before anything else is built on it.

**Note on ticket 5 (6 December 2026):** the PDF's incline example took 90% for pre-exhaust (70 kg × 6 → 62.5 kg). The Heavy
Duty incline press was already done after the same DB incline fly superset, so its numbers are pre-exhausted numbers: the
first target uses them as they are (70 kg). The PDF's own table says × 1.0, which this follows.

## Change 1 (8 December 2026)
Asked for by the owner after the first two sessions. Small change on the same plan: same Brief, same no-gos.

| Day | Change | Why |
| --- | --- | --- |
| Tue | Single-leg standing leg curl, 2 × 6–8 each leg, 2 left. Ab wheel replaced by "Abs: your choice, to failure" (a tick, not tracked) | Knee-bending hamstring work was missing; one-leg work on every leg day; abs twice a week the owner's way |
| Wed | Weighted dips first, on their own: a bodyweight warm-up and 2 working sets at the same weight. Incline press: dumbbells or barbell | Dips and chin-ups get priority and no superset; dumbbells let each arm work on its own without adding time |
| Thu | Weighted back extension (stop 2 short), DB hammer curl (or reverse-grip curl), abs tick. Seated cable row as the one-arm row's swap | Lower back, arm and forearm thickness; Pull day was short |
| Fri | Nordic hamstring curl as the finisher, 2 × 3–5, four levels from band-assisted to full. Hanging leg raise removed | Knee-bending hamstring work from slow lowering, built up safely; makes room in time |

Retired ids: `ul-d2-abwheel`, `ul-d5-hlr` (their old logs stay in history). Easy week: a superset counts as one exercise.

## Change 2 (9 December 2026)
Friday does both the hack squat and the leg press (they were one "or" slot). Leg press: one working set of 10–12 with no warm-up, feet higher and wider, so glutes and inner thighs share the work the hack squat gives mostly to the quads. New id `ul-d5-legpress`; `ul-d5-hack` keeps its id and loses its variations.

## Change 3 (10 December 2026)
From the programme audit of 9 December 2026: side delts had 1 direct set a week, rear delts none, calves 3. The owner named side and rear delts as his weak point. Same Brief, same no-gos. Friday now runs 60–65 min with the standing calf set the owner asked for.

| Day | Change | Why |
| --- | --- | --- |
| Mon | DB lateral raise, 2 × 12–15 to failure, same weight, after the pec deck (`ul-d1-lat`) | Side delts trained twice a week, 4 direct sets instead of 1 |
| Wed | Lateral raise: a warm-up and 2 working sets at the same weight | As above |
| Thu | Rear-delt fly, reverse pec deck or dumbbells, a warm-up and 2 × 10–15 (`ul-d4-rearfly`) | Rear delts had no direct work |
| Fri | Standing calf raise, 1 × 8–10, no warm-up, after the seated raise (`ul-d5-scalf`) | Standing raises grow the calves more; 4 calf sets a week instead of 3 |

Not done: box jumps (not possible in the gym). Explosive, hip and shoulder joint work will be a separate programme with its own Brief.

## Change 4 (10 December 2026)
Asked for by the owner after Thursday's session (the shortest day) and his chest being a lagging part. Free weights are the default wherever a dumbbell and a machine version both exist. Same Brief, same no-gos.

| Day | Change | Why |
| --- | --- | --- |
| Mon | DB chest press, flat or low incline, 2 × 8–10 with 2 left, after the overhead press and before the Pendlay row (`ul-d1-dbpress`). Fly defaults to the flat DB fly, pec deck as the backup | Chest is lagging; Monday had only 3 chest sets, all heavy or isolation. Free weights first |
| Thu | DB shrug moved from Friday (keeps `ul-d5-shrug`). One set of DB lateral raise before abs (`ul-d4-lat`). Rear-delt fly defaults to dumbbells | Thursday was short; Friday ran over an hour; side delts are the priority |
| Fri | DB shrug removed (moved to Thursday) | Back to about 60 minutes |

Built with it: strength-style exercises can have variations; `ulVariantPins` marks old unmarked logs with the variation they were done on, once per device.

## Change 5 (14 December 2026)
Tuesday's squat offers back squat or Zercher squat (`SQUAT` variations on `ul-d2-squat`), each with its own numbers. Back squat stays the first version, so squat logs saved before the change stay back-squat logs. A first Zercher target comes from Heavy Duty's Zercher squat. Asked for by the owner on 13 December 2026 as part of the variation lists; brought forward with the update fix (see `docs/debug-log.md`).

## Change 6 (15 December 2026)
After the Push day audit of 15 December 2026, the owner moved the seated DB shoulder press before the lateral raise and separated them: no superset. The press now gets fresh shoulders and its own 2-minute rest; the lateral raise follows with 60–90 s between sets. The triceps pair is relabelled B. Same ids, so all history is kept.

## Change 7 (16 December 2026)
The owner removed the Nordic curl from Friday. Hamstrings keep the knee-bending standing curl on Tuesday and the hip work (hex bar, Romanian deadlift, back extension). The id `ul-d5-nordic` is retired, so its logs stay in History and old saves keep loading.
