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
