# ADR 0002: Upper, Lower, Push, Pull, Legs reuses both existing plan styles
Status: Accepted
Date: 2026-12-06

(ADR 0001, the stack, is still to be written after the fact; see the SOP's open items.)

## Context
The new five-day plan mixes two kinds of exercise in one week, and on Monday in one session: heavy strength
sets with reps left (the Powerbuilding style) and warm-ups plus one set to failure (the Heavy Duty style).
The app was built for plans that are one style all the way through. The plan's logs also need a home in the
saved data that cannot disturb Heavy Duty or Powerbuilding logs, and that shape is hard to change once people
have logged weeks in it.

## Options considered
1. New code for the new plan: its own session builder, targets and logging. For: no risk to existing rules.
   Against: rewrites rules that 39 tests already cover; new bugs in things that already work; weeks of work.
2. A third plan, "ul", whose exercises each name their style and are built by the existing builders. For: every
   existing rule, test and screen works on it; only a small top-set rule is new. Against: a built exercise's
   plan field now means "style" ("hd" or "pb"), while the session and the saved data use "ul".
3. Two linked plans (strength days as Powerbuilding, the rest as Heavy Duty). For: no mixing. Against: one
   week split across two logs, two exports, and the block calendar would have to run both at once.

## Decision
We will add plan "ul" (option 2). `src/ulppl.json` gives each exercise a style. "hd" exercises are built by
`hdBuiltItem` and get every Heavy Duty rule; "strength" exercises are built by `ulStrengthItem` and get the
Powerbuilding reps-left logging, with a new `ulTopTarget` for top sets. Logs live in `state.ul`, under the same
storage key; the plan runs on its own one-plan cycle, `state.ulCycle`; `state.activePlan` says which is followed.
Heavy Duty, Powerbuilding and `state.cycle` are not touched.

## Consequences
- Easier: swaps, variations, history, missed days and charts work on the new plan without new code.
- Harder: code that asks "which plan is this exercise from?" must use `EXERCISES[id].plan` ("ul"), not the built
  item's `plan`, which is its style. Code that asks "is the app set up?" must use `planReady()`, not `state.cycle`.
- Watch: any new rule written for "pb" items also reaches the strength exercises of this plan.
