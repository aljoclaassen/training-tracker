"""Upper, Lower, Push, Pull, Legs (ticket 6): an older save moves to the new plan once, Heavy Duty and Powerbuilding
logs are untouched, no false prompts, the Plans page shows the plan, and you can go back to blocks and return."""
import datetime, json
from playwright.sync_api import sync_playwright
URL = "file:///tmp/claude-0/-home-claude/254544d4-b786-5ad2-a8ac-aef5d5b30988/scratchpad/site/new.html"
KEY = "heavy-duty-tracker-v1"
fails = []
def check(n, ok, info=""):
    print(("PASS " if ok else "FAIL ") + n, "" if ok else info)
    if not ok: fails.append(n)
KEEP = "() => JSON.stringify({e: state.entries, lw: state.lastWeek, vh: state.varHistory, h: state.history, cy: state.cycle, pb: state.pb, md: state.missedDays})"
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    # An older save: blocks set up, Heavy Duty mid-week with logs, a Powerbuilding slot, last opened a week ago
    pg.clock.install(time=datetime.datetime(2026, 11, 24, 9, 0, 0))
    pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload()
    check("fresh install: setup panel offers the new plan", pg.is_visible("#setup-panel") and pg.is_visible("#button-setup-ul"))
    pg.check('input[name="setup-first"][value="hd"]'); pg.fill("#setup-start", "2026-11-23"); pg.click("#button-setup-save"); pg.click("#button-help-close")
    pg.evaluate("""() => { const c = ctx(); const e = ensureEntry(c.slot, itemOf(c, 'd1-1')); e.sets = [{reps: '12', kg: '60'}, {reps: '10', kg: '80'}, {reps: '9', kg: '120'}]; e.doneAt = todayISO(); storageSave(state); }""")
    raw = json.loads(pg.evaluate("localStorage.getItem('%s')" % KEY)); raw.pop("ulDecided", None); raw.pop("activePlan", None); raw.pop("ul", None); raw.pop("ulCycle", None)
    pg.evaluate("(t) => localStorage.setItem('%s', t)" % KEY, json.dumps(raw))
    pg.clock.set_system_time(datetime.datetime(2026, 12, 7, 9, 0, 0)); pg.reload()
    before = None
    st = pg.evaluate("() => ({plan: ctx().plan, decided: state.ulDecided, week: state.ul && state.ul.weekStart})")
    check("older save moved to the new plan, this week", st == {"plan": "ul", "decided": True, "week": "2026-12-07"}, st)
    check("header", pg.inner_text("#header-plan") == "Upper, Lower, Push, Pull, Legs", pg.inner_text("#header-plan"))
    keep = pg.evaluate(KEEP)
    check("Heavy Duty log kept", json.loads(keep)["e"]["d1-1"]["sets"][2]["kg"] == "120")
    check("no missed-day prompt", pg.inner_text("#hazard-bar").strip() == "" or pg.is_hidden("#hazard-bar"), pg.inner_text("#hazard-bar"))
    check("no week warning or easy nudge", pg.inner_text("#week-banner").strip() == "", pg.inner_text("#week-banner"))
    check("Monday is today's session", pg.evaluate("state.ui.day") == 1)
    pg.wait_for_timeout(600); pg.reload()
    check("moves only once: still on the plan after reload", pg.evaluate("ctx().plan") == "ul")
    # Plans page
    pg.click('.bottom-nav__button[data-tab="plan"]'); pg.wait_for_timeout(200)
    check("plan switch lists the three plans, new one first", pg.eval_on_selector_all("#plan-switch button", "b => b.map(x => x.textContent)") == ["Upper, Lower, Push, Pull, Legs", "Heavy Duty", "Powerbuilding"])
    check("five day tables", pg.locator("#plan-days .plan-day").count() == 5, pg.locator("#plan-days .plan-day").count())
    check("Monday table lists the bench with its back-off", "Bench Press, then Close-Grip Back-off" in pg.inner_text("#plan-ul-day-1"))
    pg.click('[data-plan-view="hd"]'); pg.wait_for_timeout(150)
    check("viewing Heavy Duty says it is paused", "Paused while you follow" in pg.inner_text("#plan-switch-note"), pg.inner_text("#plan-switch-note"))
    pg.click('[data-plan-section="blocks"]'); pg.wait_for_timeout(150)
    check("Blocks explains the plan has no blocks", "same five days every week" in pg.inner_text("#calendar"))
    pg.click("[data-ul-off]"); pg.wait_for_timeout(200)
    check("back on blocks: Heavy Duty week", pg.evaluate("ctx().plan") in ("hd", "pb") and pg.inner_text("#header-plan") != "Upper, Lower, Push, Pull, Legs", pg.inner_text("#header-plan"))
    check("Heavy Duty data identical after leaving", pg.evaluate(KEEP) == keep)
    pg.wait_for_timeout(600); pg.reload()
    check("going back is kept after reload", pg.evaluate("ctx().plan") != "ul")
    pg.click('.bottom-nav__button[data-tab="plan"]'); pg.click('[data-plan-section="blocks"]'); pg.wait_for_timeout(150)
    pg.click("#calendar [data-ul-on]"); pg.wait_for_timeout(200)
    check("follow again from the calendar", pg.evaluate("ctx().plan") == "ul")
    check("Heavy Duty data identical after returning", pg.evaluate(KEEP) == keep)
    # New install chooses the plan on the setup panel
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.click("#button-setup-ul"); pg.wait_for_timeout(200)
    check("setup button starts the plan", pg.evaluate("ctx().plan") == "ul" and pg.is_hidden("#setup-panel") and pg.is_visible("#view-train"))
    check("no page errors", not errs, errs)
    b.close()
print("FAILS", fails)
# Starting mid-week or at the weekend (added in the release slice)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.clock.install(time=datetime.datetime(2026, 12, 9, 9, 0, 0))   # Wednesday
    pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload(); pg.click("#button-setup-ul"); pg.wait_for_timeout(300)
    check("started on Wednesday: this week", pg.evaluate("state.ul.weekStart") == "2026-12-07")
    check("no missed-day prompt for Monday and Tuesday", pg.evaluate("() => { const c = ctx(); return unansweredDay(c.slot, c.sessions, c.today); }") is None)
    pg.clock.set_system_time(datetime.datetime(2026, 12, 11, 20, 0, 0)); pg.reload()
    check("Thursday missed is still asked on Friday evening", (pg.evaluate("() => { const c = ctx(); const d = unansweredDay(c.slot, c.sessions, c.today); return d && d.n; }")) == 3)
    pg.evaluate("localStorage.clear()"); pg.clock.set_system_time(datetime.datetime(2026, 12, 6, 18, 0, 0)); pg.reload(); pg.click("#button-setup-ul"); pg.wait_for_timeout(300)
    check("started on a Sunday: begins the coming Monday", pg.evaluate("[state.ul.weekStart, ctx().now.before]") == ["2026-12-07", True])
    check("no page errors (mid-week starts)", not errs, errs)
    b.close()
print("FAILS", fails)
