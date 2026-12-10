"""Upper, Lower, Push, Pull, Legs (ticket 2): Monday end to end. Strength top sets with back-offs, Powerbuilding-style
sets with reps left and a Heavy Duty failure set in one session: log, reload, start a new week, check the targets."""
import datetime
from playwright.sync_api import sync_playwright
URL = "file:///tmp/claude-0/-home-claude/254544d4-b786-5ad2-a8ac-aef5d5b30988/scratchpad/site/new.html"
fails = []
def check(n, ok, info=""):
    print(("PASS " if ok else "FAIL ") + n, "" if ok else info)
    if not ok: fails.append(n)
def log(pg, ex, i, reps, kg, left=None):
    pg.fill("#%s-main-%d-reps" % (ex, i), str(reps)); pg.fill("#%s-main-%d-kg" % (ex, i), str(kg))
    if left is not None: pg.select_option("#%s-main-%d-left" % (ex, i), str(left))
    pg.click('#ex-%s [data-kind="main"][data-i="%d"] [data-act="log-set"]' % (ex, i)); pg.wait_for_timeout(150)
def openex(pg, ex):
    for el in pg.query_selector_all("article.exercise.is-open"):
        if el.get_attribute("id") != "ex-" + ex: el.query_selector('[data-act="close"]').click(); pg.wait_for_timeout(150)
    if not pg.locator("#ex-%s.is-open" % ex).count(): pg.click("#ex-%s .exercise__summary" % ex); pg.wait_for_timeout(150)
TARGET = """(id) => { const c = ctx(), it = itemOf(c, id), a = rowArgs(c, it);
  return it.rows.map((r, i) => { const t = rowTarget(it, i, a); return {role: r.role, kg: t.kg, reps: t.reps || null, text: t.text}; }); }"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.clock.install(time=datetime.datetime(2026, 12, 7, 9, 0, 0))   # Monday
    pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload()
    pg.evaluate("() => { startUl(state, todayISO()); state.ui.helpSeen = true; storageSave(state); }"); pg.reload()
    check("header names the plan", "Upper, Lower, Push, Pull, Legs" in pg.inner_text("#header-plan"), pg.inner_text("#header-plan"))
    check("week label", pg.inner_text("#header-week").startswith("Week 1"), pg.inner_text("#header-week"))
    s = pg.evaluate("() => { const c = ctx(); return {plan: c.plan, items: sessionItems(sessionOf(c, 1)).map(i => [i.id, i.plan, i.kind, i.rows.map(r => r.role).join('/')])}; }")
    check("context plan is ul", s["plan"] == "ul", s["plan"])
    check("Monday items and styles", s["items"] == [
        ["ul-d1-bench", "pb", "ultop", "top/backoff"], ["ul-d1-chin", "pb", "ultop", "top/backoff"],
        ["ul-d1-ohp", "pb", "accessory", "set/set"], ["ul-d1-pendlay", "pb", "accessory", "set/set"],
        ["ul-d1-dbpress", "pb", "accessory", "set/set"], ["ul-d1-pec", "hd", "hd", "work"], ["ul-d1-lat", "hd", "hd", "work/work"]], s["items"])
    check("setup panel hidden", pg.locator("#setup-panel").is_hidden())
    for ex in ("ul-d1-bench", "ul-d1-chin", "ul-d1-ohp", "ul-d1-pendlay", "ul-d1-dbpress", "ul-d1-pec", "ul-d1-lat"):
        check("card shown: " + ex, pg.locator("#ex-" + ex).count() == 1)
    # Log Monday through the page
    openex(pg, "ul-d1-bench"); log(pg, "ul-d1-bench", 0, 5, 100, 2)
    bo = pg.evaluate(TARGET, "ul-d1-bench")[1]
    check("close-grip back-off is 10% under today's top set", bo["kg"] == 90, bo)
    log(pg, "ul-d1-bench", 1, 6, 90, 2)
    openex(pg, "ul-d1-chin"); log(pg, "ul-d1-chin", 0, 5, 20, 3); log(pg, "ul-d1-chin", 1, 6, 17.5, 2)
    openex(pg, "ul-d1-ohp"); log(pg, "ul-d1-ohp", 0, 5, 60, 2); log(pg, "ul-d1-ohp", 1, 5, 60, 2)
    openex(pg, "ul-d1-pendlay"); log(pg, "ul-d1-pendlay", 0, 5, 80, 1); log(pg, "ul-d1-pendlay", 1, 4, 80, 1)
    openex(pg, "ul-d1-dbpress"); log(pg, "ul-d1-dbpress", 0, 10, 30, 2); log(pg, "ul-d1-dbpress", 1, 10, 30, 2)
    check("chest press and fly default to dumbbells", pg.evaluate("() => { const c = ctx(); return [itemOf(c, 'ul-d1-dbpress').variant, itemOf(c, 'ul-d1-pec').variant]; }") == ["flat", "dbfly"])
    openex(pg, "ul-d1-pec"); log(pg, "ul-d1-pec", 0, 10, 6)
    pg.click('#ex-ul-d1-pec [data-act="close"]'); pg.wait_for_timeout(300)
    openex(pg, "ul-d1-lat"); log(pg, "ul-d1-lat", 0, 15, 10); log(pg, "ul-d1-lat", 1, 15, 10)
    pg.click('#ex-ul-d1-lat [data-act="close"]'); pg.wait_for_timeout(600); pg.reload()
    st = pg.evaluate("() => ({ul: Object.keys(state.ul.entries).filter(k => state.ul.entries[k].sets.some(isLogged)).sort(), hd: Object.keys(state.entries).length, pb: state.pb, cycle: state.cycle})")
    check("all seven logged and kept after reload", st["ul"] == sorted(["ul-d1-bench", "ul-d1-chin", "ul-d1-ohp", "ul-d1-pendlay", "ul-d1-dbpress", "ul-d1-pec", "ul-d1-lat"]), st["ul"])
    check("Heavy Duty, Powerbuilding and the block cycle untouched", st["hd"] == 0 and st["pb"] is None and st["cycle"] is None, st)
    check("Monday counted done", pg.evaluate("() => { const c = ctx(); return dayIsDone(c.slot, sessionOf(c, 1)); }"))
    # Next week
    pg.evaluate("() => { const c = ctx(); startNewWeek(c.slot, c.plan, c.sessions, c.cycle, c.today, new Date().toISOString()); storageSave(state); renderAll(); }")
    check("new week is the next Monday", pg.evaluate("state.ul.weekStart") == "2026-12-14", pg.evaluate("state.ul.weekStart"))
    pg.clock.set_system_time(datetime.datetime(2026, 12, 14, 9, 0, 0)); pg.reload()
    t = pg.evaluate(TARGET, "ul-d1-bench")
    check("bench: 5 with 2 left → add 2.5 kg", t[0]["kg"] == 102.5, t)
    check("bench back-off from the new top set: 92.5", t[1]["kg"] == 92.5, t)
    t = pg.evaluate(TARGET, "ul-d1-chin")
    check("chin-up: 5 with 3 left → 22.5 kg added", t[0]["kg"] == 22.5, t)
    t = pg.evaluate(TARGET, "ul-d1-ohp")
    check("overhead press: both sets 5 with 2 left → 62.5", t[0]["kg"] == 62.5 and t[1]["kg"] == 62.5, t)
    t = pg.evaluate(TARGET, "ul-d1-pendlay")
    check("Pendlay row: 1 left, under the plan → same weight", t[0]["kg"] == 80 and t[1]["kg"] == 80, t)
    t = pg.evaluate(TARGET, "ul-d1-pec")
    check("DB fly: 10 at 6 kg, top of the range → 7 kg", t[0]["kg"] == 7, t)
    t = pg.evaluate(TARGET, "ul-d1-dbpress")
    check("DB chest press: both sets 10 with 2 left → add 2.5 kg, 32.5 on both", [x["kg"] for x in t] == [32.5, 32.5], t)
    t = pg.evaluate(TARGET, "ul-d1-lat")
    check("Monday lateral raise: both sets 15 at 10 kg → 11 kg on both (1 kg steps under 20 kg)", [x["kg"] for x in t] == [11, 11], t)
    check("week label moves on", pg.inner_text("#header-week").startswith("Week 2"), pg.inner_text("#header-week"))
    # Top-set rule edges
    edge = pg.evaluate("""() => { const it = itemOf(ctx(), 'ul-d2-squat');
      const f = (reps, kg, left) => ulTopTarget(it, {reps: String(reps), kg: String(kg), left: left === null ? '' : String(left)}, 'kg').kg;
      return [f(5, 100, 2), f(3, 100, 4), f(4, 100, 2), f(5, 100, 0), f(2, 100, 1), f(4, 100, null)]; }""")
    check("squat edges: add 5, add 5 (4 left), same, 5% off, 5% off, same", edge == [105, 105, 100, 95, 95, 100], edge)
    check("no page errors", not errs, errs)
    pg.screenshot(path="/tmp/claude-0/-home-claude/254544d4-b786-5ad2-a8ac-aef5d5b30988/scratchpad/shots/ul-monday.png", full_page=True)
    b.close()
print("FAILS", fails)
