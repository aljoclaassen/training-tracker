"""Upper, Lower, Push, Pull, Legs (14 December 2026): Tuesday's squat can be done as a back squat or a Zercher squat,
each with its own numbers. Back squat stays the default, so squat logs saved before the change stay back-squat logs.
A first Zercher target comes from Heavy Duty's Zercher squat."""
import datetime
from playwright.sync_api import sync_playwright
URL = "file:///tmp/claude-0/-home-claude/254544d4-b786-5ad2-a8ac-aef5d5b30988/scratchpad/site/new.html"
fails = []
def check(n, ok, info=""):
    print(("PASS " if ok else "FAIL ") + n, "" if ok else info)
    if not ok: fails.append(n)
S = lambda *rows: [{"reps": str(r[0]), "kg": str(r[1]), **({"left": str(r[2])} if len(r) > 2 else {})} for r in rows]
TARGET = """(id) => { const c = ctx(), it = itemOf(c, id), a = rowArgs(c, it); return it.rows.map((r, i) => { const t = rowTarget(it, i, a); return [t.kg, t.text]; }); }"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 320, "height": 760}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.clock.install(time=datetime.datetime(2026, 12, 8, 9, 0, 0))
    pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload()
    pg.evaluate("""(hd) => { state.cycle = {start: '2026-10-05', first: 'hd', lengths: []};
      state.lastWeek = {weekStart: '2026-11-23', entries: hd};
      startUl(state, '2026-12-07'); state.ui.helpSeen = true; storageSave(state); }""",
      {"d1-1": {"variant": "zercher", "unit": "kg", "sets": S((12, 60), (9, 100))}})
    pg.reload()
    T = lambda: pg.evaluate(TARGET, "ul-d2-squat")
    it = pg.evaluate("() => { const it = itemOf(ctx(), 'ul-d2-squat'); return [it.name, it.variant, it.variants.map(v => v.label)]; }")
    check("Tuesday squat offers back and Zercher, back by default", it == ["Back or Zercher Squat", "back", ["Back squat", "Zercher squat"]], it)
    # A back squat logged last week before the change, with no version marked
    pg.evaluate("""() => { const c = ctx(); c.slot.lastWeek = {weekStart: '2026-11-30', entries: {'ul-d2-squat':
      {sets: [{reps: '5', kg: '120', left: '2'}, {reps: '5', kg: '107.5', left: '2'}], replaced: false, doneAt: '2026-12-01'}}}; storageSave(state); }""")
    pg.reload()
    t = T(); check("old unmarked squat log counts as back squat: 5 with 2 left → add 5 kg, 125", t[0][0] == 125, t)
    pg.evaluate("() => { const c = ctx(); ensureEntry(c.slot, itemOf(c, 'ul-d2-squat')).variant = 'zercher'; storageSave(state); }"); pg.reload()
    t = T(); check("Zercher: first target from Heavy Duty Zercher 100 × 9: 130 ÷ 1.233 → 105", t[0][0] == 105, t)
    check("Zercher target says where it came from", "Zercher" in t[0][1], t[0][1])
    pg.locator("#ex-ul-d2-squat .exercise__summary").click(); pg.wait_for_timeout(400)
    check("no sideways scrolling at 320 px", pg.evaluate("document.documentElement.scrollWidth") <= 320)
    pg.screenshot(path="/tmp/squat-320.png")
    check("no page errors", not errs, errs)
    b.close()
print("FAILS", fails)
