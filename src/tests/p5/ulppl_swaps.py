"""Upper, Lower, Push, Pull, Legs (ticket 4): swaps and variations follow the app's rules. The plan's swap is offered,
a swap keeps its own numbers, the original's targets are untouched by the swap, variations keep their own numbers."""
import datetime
from playwright.sync_api import sync_playwright
URL = "file:///tmp/claude-0/-home-claude/254544d4-b786-5ad2-a8ac-aef5d5b30988/scratchpad/site/new.html"
fails = []
def check(n, ok, info=""):
    print(("PASS " if ok else "FAIL ") + n, "" if ok else info)
    if not ok: fails.append(n)
NEWWEEK = "() => { const c = ctx(); startNewWeek(c.slot, c.plan, c.sessions, c.cycle, c.today, new Date().toISOString()); storageSave(state); }"
def goto_week(pg, d):
    pg.clock.set_system_time(d); pg.reload()
TARGET = """(id) => { const c = ctx(), it = itemOf(c, id), a = rowArgs(c, it); return it.rows.map((r, i) => rowTarget(it, i, a).kg); }"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.clock.install(time=datetime.datetime(2026, 12, 7, 9, 0, 0))
    pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload()
    pg.evaluate("() => { startUl(state, todayISO()); state.ui.helpSeen = true; storageSave(state); }"); pg.reload()
    # The plan's swap is offered on a Heavy Duty-style and on a strength exercise
    for ex, name in (("ul-d1-bench", "Dumbbell bench press"), ("ul-d1-pec", "Flat dumbbell fly")):
        pg.click("#ex-%s .exercise__summary" % ex); pg.wait_for_timeout(150)
        pg.click('#ex-%s [data-act="toggle-swap"]' % ex); pg.wait_for_timeout(200)
        chip = pg.locator('#ex-%s [data-act="use-swap"]' % ex)
        check("plan swap offered: " + ex, chip.count() == 1 and name in chip.inner_text(), chip.all_inner_texts())
        pg.click('#ex-%s [data-act="toggle-swap"]' % ex); pg.wait_for_timeout(150)
        pg.evaluate("() => { state.ui.openEx = null; renderAll(); }"); pg.wait_for_timeout(150)
    # Week 1: bench as planned; pec deck on the pec deck
    pg.evaluate("""() => { const c = ctx();
      let e = ensureEntry(c.slot, itemOf(c, 'ul-d1-bench')); e.sets = [{reps: '5', kg: '100', left: '2'}, {reps: '6', kg: '90', left: '2'}]; e.doneAt = todayISO();
      e = ensureEntry(c.slot, itemOf(c, 'ul-d1-pec')); e.variant = 'pecdeck'; e.sets = [{reps: '10', kg: '6'}]; e.doneAt = todayISO(); storageSave(state); }""")
    pg.evaluate(NEWWEEK); goto_week(pg, datetime.datetime(2026, 12, 14, 9, 0, 0))
    # Week 2: bench swapped for the plan's swap; pec deck done as the DB fly variation
    pg.evaluate("""() => { const c = ctx(), it = itemOf(c, 'ul-d1-bench'), e = ensureEntry(c.slot, it);
      startSwap(e, it, null, todayISO()); e.repl.name = planSwapName(it.swap); e.repl.reason = 'busy';
      e.repl.sets[0] = {reps: '5', kg: '40', left: '2'}; e.repl.sets[1] = {reps: '6', kg: '36', left: '2'}; e.doneAt = todayISO();
      storageSave(state); }""")
    pg.evaluate("""() => { const c = ctx(); let e = ensureEntry(c.slot, itemOf(c, 'ul-d1-pec')); e.variant = 'dbfly'; storageSave(state); renderAll();
      const c2 = ctx(); e = ensureEntry(c2.slot, itemOf(c2, 'ul-d1-pec')); e.sets = [{reps: '9', kg: '14'}]; e.doneAt = todayISO(); storageSave(state); }""")
    fly = pg.evaluate("() => { const c = ctx(), it = itemOf(c, 'ul-d1-pec'); return [it.variant, unitOf(c.slot.units, it)]; }")
    check("DB fly variation in kg", fly == ["dbfly", "kg"], fly)
    pg.evaluate(NEWWEEK); goto_week(pg, datetime.datetime(2026, 12, 21, 9, 0, 0))
    # Week 3: the bench's own target still comes from week 1; the swap kept its own numbers
    t = pg.evaluate(TARGET, "ul-d1-bench")
    check("bench target untouched by the swap: 102.5 from week 1", t[0] == 102.5, t)
    saved = pg.evaluate("() => (state.ul.savedSwaps['ul-d1-bench'] || []).map(x => [x.name, x.sets.map(s => s.kg)])")
    check("swap remembered with its own sets", saved and saved[0][0] == "Dumbbell bench press" and saved[0][1][:2] == ["40", "36"], saved)
    st = pg.evaluate("""() => { const c = ctx(), it = itemOf(c, 'ul-d1-bench'), rec = state.ul.savedSwaps['ul-d1-bench'][0];
      return [swapTarget(it, 0, rec.sets, rec.unit, rec.measure).kg, swapTarget(it, 1, rec.sets, rec.unit, rec.measure).kg]; }""")
    check("swap targets come from the swap's own sets", st[0] is not None and st[0] >= 40 and st[0] < 100, st)
    adv = pg.evaluate("""() => replacementAdvice('Bench Press', 'busy', {kg: 100, reps: 5, unit: 'kg'}, '3–5', 'Dumbbell bench press', 1)""")
    check("return advice: match last time", "100 kg × 5" in adv, adv)
    # Variations keep their own numbers: pec deck target from the pec deck, fly from the fly
    pg.evaluate("() => { const c = ctx(); const e = ensureEntry(c.slot, itemOf(c, 'ul-d1-pec')); e.variant = 'pecdeck'; storageSave(state); }"); pg.reload()
    t = pg.evaluate(TARGET, "ul-d1-pec")
    check("pec deck target from the pec deck (10 at the top → 7 plates)", t[0] == 7, t)
    pg.evaluate("() => { const c = ctx(); const e = ensureEntry(c.slot, itemOf(c, 'ul-d1-pec')); e.variant = 'dbfly'; storageSave(state); }"); pg.reload()
    t = pg.evaluate(TARGET, "ul-d1-pec")
    check("DB fly target from the DB fly (9 in 8–10 → same 14 kg)", t[0] == 14, t)
    check("no page errors", not errs, errs)
    b.close()
print("FAILS", fails)
