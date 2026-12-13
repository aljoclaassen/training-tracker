"""Upper, Lower, Push, Pull, Legs (change 4, 10 December 2026): Monday's fly now defaults to dumbbells. A pec deck
log saved before the change carries no variation; on load it is marked as the pec deck once, so it is never read
as a DB fly. A new, unlogged entry is not marked, so it starts on the new default."""
import datetime
from playwright.sync_api import sync_playwright
URL = "file:///tmp/claude-0/-home-claude/254544d4-b786-5ad2-a8ac-aef5d5b30988/scratchpad/site/new.html"
fails = []
def check(n, ok, info=""):
    print(("PASS " if ok else "FAIL ") + n, "" if ok else info)
    if not ok: fails.append(n)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.clock.install(time=datetime.datetime(2026, 12, 7, 9, 0, 0))
    pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload()
    pg.evaluate("() => { startUl(state, todayISO()); state.ui.helpSeen = true; storageSave(state); }"); pg.reload()
    # A save from before the change: pec deck logged with no variation, the pin not yet applied
    pg.evaluate("""() => { const raw = JSON.parse(localStorage.getItem('heavy-duty-tracker-v1'));
      raw.ul.entries['ul-d1-pec'] = {sets: [{reps: '10', kg: '6'}], replaced: false, doneAt: todayISO()};
      raw.ul.entries['ul-d4-rearfly'] = {sets: [{reps: '', kg: ''}], replaced: false, doneAt: null};
      delete raw.ulPinsDone; localStorage.setItem('heavy-duty-tracker-v1', JSON.stringify(raw)); }""")
    pg.reload()
    got = pg.evaluate("() => [state.ul.entries['ul-d1-pec'].variant, (state.ul.entries['ul-d4-rearfly'] || {}).variant || null, state.ulPinsDone]")
    check("old unmarked pec deck log is marked as the pec deck", got[0] == "pecdeck", got)
    check("unlogged entries are left on the new default", got[1] is None, got)
    check("the pin is recorded as done", "2026-12-10-pec" in got[2], got)
    it = pg.evaluate("() => itemOf(ctx(), 'ul-d1-pec').variant")
    check("this week's Monday still shows the pec deck it was done on", it == "pecdeck", it)
    # Applied once: a later unmarked log is not re-marked
    pg.evaluate("() => { delete state.ul.entries['ul-d1-pec'].variant; storageSave(state); }"); pg.reload()
    check("pin runs once per device", pg.evaluate("() => state.ul.entries['ul-d1-pec'].variant || null") is None)
    fresh = pg.evaluate("() => { state.ul.entries = {}; storageSave(state); return itemOf(ctx(), 'ul-d1-pec').variant; }")
    check("a fresh week starts on the DB fly", fresh == "dbfly", fresh)
    check("no page errors", not errs, errs)
    b.close()
print("FAILS", fails)
