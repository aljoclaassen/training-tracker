"""Upper, Lower, Push, Pull, Legs (ticket 7): easy week rules, the week started from the page (archive and history),
export and import tagged with the plan, a backup restore, and older Heavy Duty exports still loading."""
import datetime, json
from playwright.sync_api import sync_playwright
URL = "file:///tmp/claude-0/-home-claude/254544d4-b786-5ad2-a8ac-aef5d5b30988/scratchpad/site/new.html"
fails = []
def check(n, ok, info=""):
    print(("PASS " if ok else "FAIL ") + n, "" if ok else info)
    if not ok: fails.append(n)
LOG = """(log) => { const c = ctx();
  Object.keys(log).forEach(id => { const it = itemOf(c, id), e = ensureEntry(c.slot, it);
    log[id].forEach((s, i) => { e.sets[i] = {reps: String(s[0]), kg: String(s[1]), left: s.length > 2 ? String(s[2]) : ''}; }); e.doneAt = todayISO(); });
  storageSave(state); renderAll(); }"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844}, accept_downloads=True); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.clock.install(time=datetime.datetime(2026, 12, 7, 9, 0, 0))
    pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload(); pg.click("#button-setup-ul"); pg.wait_for_timeout(200)
    pg.evaluate("() => { state.ui.helpSeen = true; storageSave(state); }")
    pg.evaluate(LOG, {"ul-d1-bench": [[5, 100, 2], [6, 90, 2]], "ul-d1-ohp": [[5, 60, 2], [5, 60, 2]], "ul-d3-incfly": [[10, 10], [8, 16]], "ul-d3-incpress": [[12, 30], [8, 45], [7, 62.5]], "ul-d3-dips": [[8, 0], [10, 10], [9, 10]]})
    # Start the new week from the page: archives the week and carries targets
    pg.click("#button-week-options"); pg.click("#button-new-week"); pg.click("#button-new-week-confirm"); pg.wait_for_timeout(300)
    check("new week from the page", pg.evaluate("state.ul.weekStart") == "2026-12-14", pg.evaluate("state.ul.weekStart"))
    arch = pg.evaluate("() => archiveLoad().ul.map(w => w.weekStart)")
    check("week kept in the history archive under the plan", arch == ["2026-12-07"], arch)
    pg.click('.bottom-nav__button[data-tab="history"]'); pg.wait_for_timeout(200)
    check("History shows the finished week", "Bench Press" in pg.inner_text("#view-hist"))
    # Make next week easy from Plans, Blocks
    pg.clock.set_system_time(datetime.datetime(2026, 12, 14, 9, 0, 0)); pg.reload()
    pg.click('.bottom-nav__button[data-tab="plan"]'); pg.click('[data-plan-section="blocks"]'); pg.wait_for_timeout(150)
    pg.locator('[data-ul-easy]').nth(1).click(); pg.wait_for_timeout(200)
    check("this week normal, next week easy", pg.evaluate("[weekInfo(state.ulCycle, '2026-12-14').easy, weekInfo(state.ulCycle, '2026-12-21').easy, state.ulCycle.only]") == [False, True, "ul"])
    pg.evaluate(LOG, {"ul-d1-bench": [[5, 102.5, 2], [6, 92.5, 2]]})
    pg.evaluate("() => { const c = ctx(); startNewWeek(c.slot, c.plan, c.sessions, c.cycle, c.today, 'x'); storageSave(state); }")
    pg.clock.set_system_time(datetime.datetime(2026, 12, 21, 9, 0, 0)); pg.reload()
    S = pg.evaluate("() => ctx().sessions.map(s => ({n: s.n, easy: s.easy, items: sessionItems(s).map(i => [i.id, !!i.skipped, i.rows.map(r => r.role).join('/')])}))")
    mon = {i[0]: i for i in S[0]["items"]}
    check("easy week marked", all(s["easy"] for s in S))
    check("easy: top sets only, no back-off", mon["ul-d1-bench"][2] == "top" and mon["ul-d1-chin"][2] == "top", mon)
    check("easy: Monday keeps every exercise", not any(i[1] for i in S[0]["items"]))
    wed = [i[0] for i in S[2]["items"] if not i[1]]
    check("easy: Wednesday keeps the dips and the A superset (a superset counts as one)", wed == ["ul-d3-dips", "ul-d3-incfly", "ul-d3-incpress"], wed)
    t = pg.evaluate("() => { const c = ctx(), it = itemOf(c, 'ul-d1-bench'), a = rowArgs(c, it); return rowTarget(it, 0, a); }")
    check("easy bench: last hard week's weight", t["kg"] == 102.5 and "3 reps left" in t["text"], t)
    t = pg.evaluate("() => { const c = ctx(), it = itemOf(c, 'ul-d3-incpress'), a = rowArgs(c, it); return rowTarget(it, 2, a); }")
    check("easy incline: same weight, 3 short", t["kg"] == 62.5 and "3 short" in t["text"], t)
    check("easy-week notice", "Easy week" in pg.inner_text("#week-banner"), pg.inner_text("#week-banner"))
    pg.evaluate(LOG, {"ul-d1-bench": [[5, 102.5, 4]]})
    pg.evaluate("() => { const c = ctx(); startNewWeek(c.slot, c.plan, c.sessions, c.cycle, c.today, 'x'); storageSave(state); }")
    pg.clock.set_system_time(datetime.datetime(2026, 12, 28, 9, 0, 0)); pg.reload()
    t = pg.evaluate("() => { const c = ctx(), it = itemOf(c, 'ul-d1-bench'), a = rowArgs(c, it); return rowTarget(it, 0, a).kg; }")
    check("after the easy week, targets build on the last hard week: 105", t == 105, t)
    # Export: tagged with the plan, no Heavy Duty slot inside
    ex = pg.evaluate("() => { const c = ctx(); const e = ensureEntry(c.slot, itemOf(c, 'ul-d2-squat')); e.sets = [{reps: '5', kg: '125', left: '2'}, {reps: '5', kg: '112.5', left: '3'}]; e.doneAt = todayISO(); storageSave(state); const c2 = ctx(); return buildExport(c2.slot, c2.plan, c2.sessions, null, 'x'); }")
    check("export tagged ul", ex["plan"] == "ul" and "ul-d2-squat" in ex["entries"], ex.get("plan"))
    check("export file name", pg.evaluate("exportFilename('ul', '2026-12-28')") == "ulppl-week-2026-12-28-to-2027-01-03.json")
    with pg.expect_download() as dl:
        pg.click("#button-week-options"); pg.click("#button-export")
    check("export downloads", dl.value.suggested_filename.startswith("ulppl-week-2026-12-28"), dl.value.suggested_filename)
    text = json.dumps(ex)
    # Import as last week, into a fresh install that has never followed the plan
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.check('input[name="setup-first"][value="hd"]'); pg.click("#button-setup-save"); pg.click("#button-help-close")
    pg.evaluate("(t) => doLoad(t)", text); pg.wait_for_timeout(200)
    check("load into the plan's own slot", pg.evaluate("state.ul && state.ul.lastWeek && Object.keys(state.ul.lastWeek.entries)") == ["ul-d2-squat"], pg.evaluate("state.ul && state.ul.lastWeek"))
    check("Heavy Duty slot untouched by the load", pg.evaluate("state.lastWeek") is None and pg.evaluate("ctx().plan") != "ul")
    pg.evaluate("(t) => { previewRestore(t); }", text); pg.click("#button-restore-go") if pg.is_visible("#button-restore-go") else pg.evaluate("() => document.getElementById('button-restore-go').click()")
    pg.wait_for_timeout(200)
    check("restore puts the week back in the plan's slot", pg.evaluate("state.ul.weekStart") == "2026-12-28" and pg.evaluate("state.ul.entries['ul-d2-squat'].sets[0].kg") == "125")
    # An older Heavy Duty export (no plan field) still loads as Heavy Duty
    old = {"app": pg.evaluate("CONFIG.appId"), "version": 1, "weekStart": "2026-11-02", "entries": {"d1-1": {"sets": [{"reps": "9", "kg": "120"}], "unit": "kg"}}}
    pg.evaluate("(t) => doLoad(t)", json.dumps(old)); pg.wait_for_timeout(200)
    check("older Heavy Duty export loads into Heavy Duty", pg.evaluate("state.lastWeek && state.lastWeek.entries['d1-1'].sets[0].kg") == "120")
    check("no page errors", not errs, errs)
    b.close()
print("FAILS", fails)
