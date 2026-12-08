"""Upper, Lower, Push, Pull, Legs, change 1 (8 December 2026): ab work as a tick, per-leg standing curl rows, Nordic
levels and hammer-curl variations keep their own numbers, back extension first target, and old logs of the retired
ab wheel and hanging leg raise don't break anything."""
import datetime
from playwright.sync_api import sync_playwright
URL = "file:///tmp/claude-0/-home-claude/254544d4-b786-5ad2-a8ac-aef5d5b30988/scratchpad/site/new.html"
fails = []
def check(n, ok, info=""):
    print(("PASS " if ok else "FAIL ") + n, "" if ok else info)
    if not ok: fails.append(n)
TARGET = """(id) => { const c = ctx(), it = itemOf(c, id), a = rowArgs(c, it); return it.rows.map((r, i) => rowTarget(it, i, a).kg); }"""
LOG = """(log) => { const c = ctx();
  Object.keys(log).forEach(id => { const it = itemOf(c, id), e = ensureEntry(c.slot, it);
    if (log[id].variant) e.variant = log[id].variant;
    log[id].sets.forEach((s, i) => { e.sets[i] = {reps: String(s[0]), kg: String(s[1]), left: s.length > 2 ? String(s[2]) : ''}; }); e.doneAt = todayISO(); });
  storageSave(state); renderAll(); }"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.clock.install(time=datetime.datetime(2026, 12, 8, 9, 0, 0))   # Tuesday
    pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload()
    # A save from release 2026-12-06.1 with logs of the exercises this change retires, and Heavy Duty history
    pg.evaluate("""() => { startUl(state, '2026-12-07'); state.ulDecided = true; state.ui.helpSeen = true;
      state.cycle = {start: '2026-10-05', first: 'hd', lengths: []};
      state.lastWeek = {weekStart: '2026-11-23', entries: {'d3-8': {unit: 'kg', sets: [{reps: '8', kg: '20'}]}, 'd2-10': {variant: 'hammer', unit: 'kg', sets: [{reps: '8', kg: '16'}]}}};
      state.ul.entries['ul-d2-abwheel'] = {sets: [{reps: '12', kg: '0', left: '2'}], doneAt: '2026-12-08'};
      state.ul.lastWeek = {weekStart: '2026-11-30', entries: {'ul-d5-hlr': {sets: [{reps: '15', kg: '0'}]}}};
      storageSave(state); }"""); pg.reload()
    check("Tuesday opens", pg.evaluate("ctx().plan") == "ul" and pg.locator("#ex-ul-d2-legcurl").count() == 1)
    rows = pg.evaluate("() => itemOf(ctx(), 'ul-d2-legcurl').rows.map(r => r.label)")
    check("standing curl: each leg its own row", rows == ["Left leg, set 1", "Right leg, set 1", "Left leg, set 2", "Right leg, set 2"], rows)
    check("standing curl logs in plates", pg.evaluate("() => { const c = ctx(); return unitOf(c.slot.units, itemOf(c, 'ul-d2-legcurl')); }") == "plates")
    # Abs: a tick, nothing else
    ab = pg.evaluate("() => { const it = itemOf(ctx(), 'ul-d2-abs'); return [it.kind, it.rows.map(r => r.role + ':' + r.label)]; }")
    check("abs is a single tick", ab == ["check", ["check:Done: abs to failure"]], ab)
    pg.click("#ex-ul-d2-abs .exercise__summary"); pg.wait_for_timeout(150)
    check("abs card shows a tick box and no weight field", pg.locator("#ex-ul-d2-abs input[data-check]").count() == 1 and pg.locator("#ex-ul-d2-abs input[id$='-kg']").count() == 0)
    pg.check("#ex-ul-d2-abs input[data-check]"); pg.wait_for_timeout(200)
    check("ticking abs logs it", pg.evaluate("() => state.ul.entries['ul-d2-abs'].sets.some(isLogged)"))
    pg.evaluate("() => { state.ui.openEx = null; renderAll(); }")
    # Back extension and hammer curl first targets from Heavy Duty
    check("back extension first target from Heavy Duty 20 × 8: 25.3 ÷ 1.333 → 18 kg for 10 (1 kg steps under 20 kg)", pg.evaluate(TARGET, "ul-d4-backext")[1] == 18, pg.evaluate(TARGET, "ul-d4-backext"))
    check("hammer curl first target from Heavy Duty 16 × 8 → 16 kg for 8", pg.evaluate(TARGET, "ul-d4-hammer")[0] == 16, pg.evaluate(TARGET, "ul-d4-hammer"))
    # Variations keep their own numbers
    pg.evaluate(LOG, {"ul-d5-nordic": {"variant": "band", "sets": [[5, 0], [5, 0]]}, "ul-d4-hammer": {"variant": "reverse", "sets": [[10, 12]]},
      "ul-d2-legcurl": {"sets": [[8, 3, 2], [8, 3, 2], [8, 3, 2], [8, 3, 2]]}})
    pg.evaluate("() => { const c = ctx(); startNewWeek(c.slot, c.plan, c.sessions, c.cycle, c.today, 'x'); storageSave(state); }")
    pg.clock.set_system_time(datetime.datetime(2026, 12, 14, 9, 0, 0)); pg.reload()
    check("standing curl: all four at the top with 2 left → one plate more", pg.evaluate(TARGET, "ul-d2-legcurl") == [4, 4, 4, 4], pg.evaluate(TARGET, "ul-d2-legcurl"))
    pg.evaluate("() => { const c = ctx(); ensureEntry(c.slot, itemOf(c, 'ul-d4-hammer')).variant = 'hammer'; ensureEntry(c.slot, itemOf(c, 'ul-d5-nordic')).variant = 'lightband'; storageSave(state); }"); pg.reload()
    check("hammer curl variation keeps its own first target, not the reverse curl's", pg.evaluate(TARGET, "ul-d4-hammer")[0] == 16, pg.evaluate(TARGET, "ul-d4-hammer"))
    lb = pg.evaluate("() => { const c = ctx(), it = itemOf(c, 'ul-d5-nordic'), a = rowArgs(c, it); return [it.variant, a.last && (a.last.sets || []).some(isLogged) ? 'carries sets' : 'fresh']; }")
    check("Nordic level 2 starts fresh; level 1's sets stay with level 1", lb == ["lightband", "fresh"], lb)
    check("Nordic level 1 history kept", pg.evaluate("() => !!state.ul.varHistory['ul-d5-nordic|band']"))
    # Retired exercises' old logs break nothing
    for tab in ("plan", "history", "train"):
        pg.click('.bottom-nav__button[data-tab="%s"]' % tab); pg.wait_for_timeout(200)
    pg.click("#button-week-options"); pg.click("#button-new-week"); pg.click("#button-new-week-confirm"); pg.wait_for_timeout(300)
    check("new week from the page with retired logs around", pg.evaluate("state.ul.weekStart") == "2026-12-21", pg.evaluate("state.ul.weekStart"))
    check("Plans: Tuesday table lists the standing curl", (pg.click('.bottom-nav__button[data-tab="plan"]') or True) and "Single-Leg Standing Leg Curl" in pg.inner_text("#plan-ul-day-2"))
    check("no page errors", not errs, errs)
    b.close()
print("FAILS", fails)
