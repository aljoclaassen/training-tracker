"""Upper, Lower, Push, Pull, Legs: History shows the plan (bug found 13 December 2026: the History page only had
Heavy Duty and Powerbuilding buttons, so Upper Lower weeks were saved but could not be seen). Checks: three plan
buttons fit at 320 px, Upper Lower is the default while it is the active plan, this week's and last week's logs show
in the week log, the choice survives a reload, and switching to Heavy Duty and back works."""
import datetime
from playwright.sync_api import sync_playwright
URL = "file:///tmp/claude-0/-home-claude/254544d4-b786-5ad2-a8ac-aef5d5b30988/scratchpad/site/new.html"
fails = []
def check(n, ok, info=""):
    print(("PASS " if ok else "FAIL ") + n, "" if ok else info)
    if not ok: fails.append(n)
NEWWEEK = "() => { const c = ctx(); startNewWeek(c.slot, c.plan, c.sessions, c.cycle, c.today, new Date().toISOString()); storageSave(state); }"
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 320, "height": 760}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.clock.install(time=datetime.datetime(2026, 12, 7, 9, 0, 0))
    pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload()
    pg.evaluate("() => { startUl(state, todayISO()); state.ui.helpSeen = true; storageSave(state); }"); pg.reload()
    pg.evaluate("""() => { const c = ctx(); let e = ensureEntry(c.slot, itemOf(c, 'ul-d1-bench'));
      e.sets = [{reps: '5', kg: '100', left: '2'}, {reps: '6', kg: '90', left: '2'}]; e.doneAt = todayISO(); storageSave(state); }""")
    pg.evaluate(NEWWEEK); pg.clock.set_system_time(datetime.datetime(2026, 12, 14, 9, 0, 0)); pg.reload()
    pg.evaluate("""() => { const c = ctx(); let e = ensureEntry(c.slot, itemOf(c, 'ul-d1-bench'));
      e.sets = [{reps: '5', kg: '102.5', left: '2'}, {reps: '6', kg: '92.5', left: '2'}]; e.doneAt = todayISO(); storageSave(state); }""")
    pg.evaluate("() => { showTab('history'); state.ui.histView = 'log'; renderAll(); document.querySelectorAll('details.hist-day').forEach(d => d.open = true); }"); pg.wait_for_timeout(300)
    btns = pg.locator("[data-hist-plan]")
    check("three plan buttons", btns.count() == 3, btns.all_inner_texts())
    check("Upper Lower button present and pressed by default", pg.get_attribute('[data-hist-plan="ul"]', "aria-pressed") == "true", btns.all_inner_texts())
    check("no sideways scrolling at 320 px", pg.evaluate("document.documentElement.scrollWidth") <= 320, pg.evaluate("document.documentElement.scrollWidth"))
    check("each plan button at least 44 px tall", all(btns.nth(i).bounding_box()["height"] >= 44 for i in range(3)), [btns.nth(i).bounding_box() for i in range(3)])
    opts = pg.locator("#hist-week option").all_inner_texts()
    check("this week and last week listed", len(opts) == 2, opts)
    body = pg.inner_text("#hist-body")
    check("this week's bench in the log", "102.5" in body, body[:400])
    pg.select_option("#hist-week", "2026-12-07"); pg.wait_for_timeout(300)
    pg.evaluate("() => document.querySelectorAll('details.hist-day').forEach(d => d.open = true)")
    body = pg.inner_text("#hist-body")
    check("last week's bench in the log", "100" in body and "102.5" not in body, body[:400])
    pg.screenshot(path="/tmp/hist-ul-320.png")
    pg.click('[data-hist-plan="hd"]'); pg.wait_for_timeout(200)
    check("switch to Heavy Duty shows its empty state", "Nothing logged on" in pg.inner_text("#hist-body"))
    pg.click('[data-hist-plan="ul"]'); pg.wait_for_timeout(200); pg.evaluate('storageSave(state)'); pg.reload()
    pg.evaluate("() => { showTab('history'); renderAll(); }"); pg.wait_for_timeout(200)
    check("Upper Lower choice survives a reload", pg.get_attribute('[data-hist-plan="ul"]', "aria-pressed") == "true", [pg.evaluate('state.ui.histPlan'), pg.locator('[data-hist-plan]').count()])
    check("no page errors", not errs, errs)
    b.close()
print("FAILS", fails)
