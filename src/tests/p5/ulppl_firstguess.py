"""Upper, Lower, Push, Pull, Legs (ticket 5): first targets come from Heavy Duty and Powerbuilding history, with the
programme's method (estimated max = weight × (1 + reps ÷ 30), factors, rounded down). Own history takes over after."""
import datetime
from playwright.sync_api import sync_playwright
URL = "file:///tmp/claude-0/-home-claude/254544d4-b786-5ad2-a8ac-aef5d5b30988/scratchpad/site/new.html"
fails = []
def check(n, ok, info=""):
    print(("PASS " if ok else "FAIL ") + n, "" if ok else info)
    if not ok: fails.append(n)
S = lambda *rows: [{"reps": str(r[0]), "kg": str(r[1]), **({"left": str(r[2])} if len(r) > 2 else {})} for r in rows]
HD_LAST = {
  "d1-1": {"variant": "back", "unit": "kg", "sets": S((12, 60), (10, 80), (9, 120))},
  "d2-2": {"variant": "barbell", "unit": "kg", "sets": S((12, 35), (10, 42.5), (7, 50), (6, 70))},
  "d3-1": {"variant": "away", "unit": "kg", "sets": S((10, 50), (7, 80))},
  "d1-2": {"variant": "hack", "unit": "kg", "sets": S((12, 60), (9, 110))},
  "d4-7": {"variant": "cable-rope", "unit": "plates", "sets": S((10, 4), (8, 7))},
  "d2-pec": {"unit": "plates", "sets": S((9, 6))},
  "d3-hexdl": {"unit": "kg", "sets": S((10, 70), (6, 100), (7, 150))},
  "d4-dblat": {"unit": "kg", "sets": S((10, 6), (10, 10))},
  "d1-6": {"unit": "plates", "sets": S((10, 5), (10, 8))},
  "d3-dbrdfly": {"unit": "kg", "sets": S((10, 8))}}
PB_LAST = {
  "pb-d2-bench": {"unit": "kg", "sets": S((5, 90, 3), (5, 80, 3), (5, 80, 3), (5, 80, 3))},
  "pb-d2-ohp": {"unit": "kg", "sets": S((6, 50, 3), (6, 50, 3), (6, 50, 3))},
  "pb-d2-suitcase": {"unit": "kg", "sets": S((30, 24, 3), (30, 24, 3), (30, 24, 3))}}
TARGET = """(id) => { const c = ctx(), it = itemOf(c, id), a = rowArgs(c, it); return it.rows.map((r, i) => { const t = rowTarget(it, i, a); return [t.kg, t.text]; }); }"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.clock.install(time=datetime.datetime(2026, 12, 7, 9, 0, 0))
    pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload()
    pg.evaluate("""([hd, pb]) => { state.cycle = {start: '2026-10-05', first: 'hd', lengths: []};
      state.lastWeek = {weekStart: '2026-11-23', entries: hd}; state.pb = freshSlot('2026-11-30'); state.pb.lastWeek = {weekStart: '2026-11-16', entries: pb};
      startUl(state, todayISO()); state.ui.helpSeen = true; storageSave(state); }""", [HD_LAST, PB_LAST]); pg.reload()
    T = lambda i: pg.evaluate(TARGET, i)
    t = T("ul-d2-squat"); check("squat from Heavy Duty 120 × 9: 156 ÷ 1.233 → 125, back-off 112.5", t[0][0] == 125 and t[1][0] == 112.5, t)
    check("squat text names the source", "Heavy Duty Back or Zercher Squat (120 kg × 9)" in t[0][1], t[0][1])
    t = T("ul-d1-bench"); check("bench from Powerbuilding 90 × 5, 3 left: 114 ÷ 1.233 → 90, back-off 80", t[0][0] == 90 and t[1][0] == 80, t)
    t = T("ul-d3-incpress"); check("incline press on dumbbells (the default): no dumbbell history, no guess", t[2][0] is None, t)
    pg.evaluate("() => { const c = ctx(); ensureEntry(c.slot, itemOf(c, 'ul-d3-incpress')).variant = 'barbell'; storageSave(state); }"); pg.reload()
    t = T("ul-d3-incpress"); check("incline press on the barbell from Heavy Duty 70 × 6 (already pre-exhausted there): 70", t[2][0] == 70, t)
    t = T("ul-d1-pendlay"); check("Pendlay row: 80 × 7 × 0.9 → 70 for 5 with 2 left", t[0][0] == 70 and t[1][0] == 70, t)
    t = T("ul-d1-ohp"); check("overhead press from Powerbuilding 50 × 6, 3 left → 52.5", t[0][0] == 52.5, t)
    t = T("ul-d5-carry"); check("suitcase carry: same weight 24", t[0][0] == 24, t)
    t = T("ul-d5-hack"); check("hack squat from Heavy Duty hack 110 × 9 → 112.5", t[2][0] == 112.5, t)
    t = T("ul-d2-hexdl"); check("hex bar 150 × 7: 185 ÷ 1.233 → 150", t[0][0] == 150, t)
    pg.evaluate("() => { const c = ctx(); ensureEntry(c.slot, itemOf(c, 'ul-d1-pec')).variant = 'pecdeck'; storageSave(state); }"); pg.reload()
    t = T("ul-d1-pec"); check("pec deck from Heavy Duty, plates: 6 × 9 → 6", t[0][0] == 6, t)
    t = T("ul-d1-lat"); check("Monday lateral raise from Heavy Duty 10 × 10: 13.3 ÷ 1.4 → 9 kg for 12, both sets", [x[0] for x in t] == [9, 9], t)
    t = T("ul-d5-scalf"); check("Friday standing calf from Heavy Duty 8 plates × 10: 10.7 ÷ 1.267 → 8 plates for 8", t[0][0] == 8, t)
    t = T("ul-d4-rearfly"); check("rear-delt fly defaults to dumbbells, from the Heavy Duty DB rear-delt fly 8 × 10 → 8 kg for 10", t[1][0] == 8 and t[2][0] == 8, t)
    check("first-guess text names the reps, never 'undefined'", "undefined" not in t[1][1] and "× 10." in t[1][1], t[1][1])
    pg.evaluate("() => { const c = ctx(); ensureEntry(c.slot, itemOf(c, 'ul-d4-rearfly')).variant = 'machine'; storageSave(state); }"); pg.reload()
    t = T("ul-d4-rearfly"); check("rear-delt fly machine: no machine logs, so no guess", t[1][0] is None, t)
    t = T("ul-d3-pushdown"); check("pushdown bar: no bar logs, so no guess", t[0][0] is None, t)
    pg.evaluate("() => { const c = ctx(); ensureEntry(c.slot, itemOf(c, 'ul-d3-pushdown')).variant = 'rope'; storageSave(state); }"); pg.reload()
    t = T("ul-d3-pushdown"); check("pushdown rope from the rope pushdown: 7 × 8 → 7 plates", t[0][0] == 7, t)
    t = T("ul-d1-chin"); check("chin-up: no Powerbuilding logs, no guess", t[0][0] is None, t)
    # Own history takes over once logged
    pg.evaluate("""() => { const c = ctx(); const e = ensureEntry(c.slot, itemOf(c, 'ul-d2-squat')); e.sets = [{reps: '5', kg: '125', left: '2'}, {reps: '5', kg: '112.5', left: '3'}]; e.doneAt = todayISO();
      const c2 = ctx(); startNewWeek(c2.slot, c2.plan, c2.sessions, c2.cycle, c2.today, 'x'); storageSave(state); }""")
    pg.clock.set_system_time(datetime.datetime(2026, 12, 14, 9, 0, 0)); pg.reload()
    t = T("ul-d2-squat"); check("after a logged week the squat follows its own numbers: 130", t[0][0] == 130 and "First time" not in t[0][1], t)
    hd = pg.evaluate("() => [state.lastWeek.entries['d1-1'].sets.length, state.pb.lastWeek.entries['pb-d2-bench'].sets[0].kg]")
    check("Heavy Duty and Powerbuilding logs unchanged", hd == [3, "90"], hd)
    check("no page errors", not errs, errs)
    b.close()
print("FAILS", fails)
