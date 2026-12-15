"""Upper, Lower, Push, Pull, Legs (ticket 3): Tuesday to Friday. Supersets, per-leg and per-arm sets, the carry in
metres, bodyweight sets; a full week logged, then next week's targets."""
import datetime
from playwright.sync_api import sync_playwright
URL = "file:///tmp/claude-0/-home-claude/254544d4-b786-5ad2-a8ac-aef5d5b30988/scratchpad/site/new.html"
fails = []
def check(n, ok, info=""):
    print(("PASS " if ok else "FAIL ") + n, "" if ok else info)
    if not ok: fails.append(n)
LOG = """(log) => { const c = ctx();
  Object.keys(log).forEach(id => { const it = itemOf(c, id), e = ensureEntry(c.slot, it);
    log[id].forEach((s, i) => { e.sets[i] = {reps: String(s[0]), kg: String(s[1]), left: s.length > 2 ? String(s[2]) : ''}; });
    e.doneAt = todayISO(); });
  storageSave(state); renderAll(); }"""
TARGET = """(id) => { const c = ctx(), it = itemOf(c, id), a = rowArgs(c, it);
  return it.rows.map((r, i) => { const t = rowTarget(it, i, a); return t.kg; }); }"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.clock.install(time=datetime.datetime(2026, 12, 9, 9, 0, 0))   # Wednesday
    pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload()
    pg.evaluate("() => { startUl(state, '2026-12-07'); state.ui.helpSeen = true; storageSave(state); }"); pg.reload()
    S = pg.evaluate("""() => ctx().sessions.map(s => ({n: s.n, title: s.title, groups: s.groups.map(g => ({pair: g.pair, items: g.items.map(i => i.id + ':' + i.plan + ':' + i.rows.map(r => r.label).join('/'))}))}))""")
    by = {s["n"]: s for s in S}
    check("five sessions", [s["title"] for s in S] == ["Upper", "Lower", "Push", "Pull", "Legs"])
    check("Wednesday: dips alone, superset A, shoulder press alone, lateral raise alone, superset B", [g["pair"] for g in by[3]["groups"]] == [None, "A", None, None, "B"], [g["pair"] for g in by[3]["groups"]])
    check("incline press rows", "ul-d3-incpress:hd:Warm-up 1/Warm-up 2/Working" in by[3]["groups"][1]["items"], by[3]["groups"][1])
    check("dips rows: bodyweight warm-up, two working sets", by[3]["groups"][0]["items"] == ["ul-d3-dips:hd:Warm-up, bodyweight/Working 1, stop 1 short/Working 2, to failure"], by[3]["groups"][0])
    flat = {i.split(":")[0]: i for s in S for g in s["groups"] for i in g["items"]}
    check("split squat per leg", flat["ul-d5-bss"].endswith("Left leg/Right leg"), flat["ul-d5-bss"])
    check("one-arm row per arm", flat["ul-d4-onearm"].endswith("Left arm/Right arm"), flat["ul-d4-onearm"])
    check("carry: three sets, strength style", flat["ul-d5-carry"] == "ul-d5-carry:pb:Set 1/Set 2/Set 3", flat["ul-d5-carry"])
    check("lunge: two sets", flat["ul-d2-lunge"] == "ul-d2-lunge:pb:Set 1/Set 2", flat["ul-d2-lunge"])
    check("Wednesday shows two superset blocks on Today", pg.locator(".pair-group").count() == 2, pg.locator(".pair-group").count())
    units = pg.evaluate("() => { const c = ctx(); return ['ul-d3-pushdown','ul-d5-hack','ul-d2-calf','ul-d5-calf','ul-d5-carry','ul-d4-pulldown','ul-d5-legpress'].map(id => unitOf(c.slot.units, itemOf(c, id))); }")
    check("units: pushdown plates, hack kg, calves plates, carry kg, pulldown plates", units == ["plates", "kg", "plates", "plates", "kg", "plates", "kg"], units)
    pg.evaluate(LOG, {
      "ul-d2-squat": [[5, 120, 2], [5, 107.5, 3]], "ul-d2-hexdl": [[4, 160, 2], [5, 145, 3]], "ul-d2-lunge": [[8, 20, 2], [8, 20, 2]],
      "ul-d2-calf": [[10, 8, 1], [9, 8, 1]], "ul-d2-legcurl": [[8, 3, 2], [8, 3, 2], [8, 3, 2], [7, 3, 2]], "ul-d2-abs": [[1, 0]],
      "ul-d3-incfly": [[10, 10], [8, 16]], "ul-d3-incpress": [[12, 30], [8, 45], [7, 62.5]], "ul-d3-dips": [[8, 0], [10, 10], [9, 10]],
      "ul-d3-lat": [[10, 6], [10, 10], [9, 10]], "ul-d3-dbpress": [[10, 14], [7, 24]], "ul-d3-ohext": [[10, 12], [9, 20]], "ul-d3-pushdown": [[10, 6]],
      "ul-d4-pulldown": [[12, 5], [10, 7], [8, 10]], "ul-d4-row": [[10, 50], [6, 80]], "ul-d4-onearm": [[10, 32], [9, 32]], "ul-d4-rearfly": [[12, 3], [15, 5], [15, 5]], "ul-d4-lat": [[15, 8]], "ul-d4-backext": [[10, 10], [12, 20]], "ul-d4-curl": [[10, 25], [5, 40]], "ul-d4-hammer": [[10, 14]], "ul-d4-abs": [[1, 0]],
      "ul-d5-hack": [[12, 60], [10, 90], [10, 120]], "ul-d5-legpress": [[12, 140]], "ul-d5-bss": [[10, 16], [9, 16]], "ul-d5-rdl": [[10, 20], [9, 30]], "ul-d5-calf": [[12, 6], [12, 9]], "ul-d5-scalf": [[10, 10]],
      "ul-d5-carry": [[30, 26, 2], [30, 26, 2], [30, 26, 3]], "ul-d5-shrug": [[10, 20], [12, 34]], "ul-d5-nordic": [[4, 0], [3, 0]]})
    pg.wait_for_timeout(300)
    check("four days done (Monday not logged)", pg.evaluate("() => { const c = ctx(); return weekDaysDone(c.slot, c.sessions).done; }") == 4)
    pg.evaluate("() => { const c = ctx(); startNewWeek(c.slot, c.plan, c.sessions, c.cycle, c.today, new Date().toISOString()); storageSave(state); }")
    pg.clock.set_system_time(datetime.datetime(2026, 12, 15, 9, 0, 0)); pg.reload()
    T = lambda i: pg.evaluate(TARGET, i)
    check("squat 5 with 2 left → 125", T("ul-d2-squat")[0] == 125, T("ul-d2-squat"))
    check("hex bar 4 with 2 left → same 160", T("ul-d2-hexdl")[0] == 160, T("ul-d2-hexdl"))
    check("lunge top of range with 2 left → 22.5 (2.5 kg step from 20 kg)", T("ul-d2-lunge") == [22.5, 22.5], T("ul-d2-lunge"))
    check("incline press 7 in 6–8 → same 62.5", T("ul-d3-incpress")[2] == 62.5, T("ul-d3-incpress"))
    check("dips: set 2 got 9, so both sets stay at 10 kg", T("ul-d3-dips")[1:] == [10, 10], T("ul-d3-dips"))
    check("leg curl: right leg set 2 short of the top → whole exercise same weight", T("ul-d2-legcurl") == [3, 3, 3, 3], T("ul-d2-legcurl"))
    check("back extension 12 at the top → add 2.5", T("ul-d4-backext")[1] == 22.5, T("ul-d4-backext"))
    check("hammer curl 10 at the top → add 1 kg (under 20 kg)", T("ul-d4-hammer")[0] == 15, T("ul-d4-hammer"))
    check("pushdown 10 at the top → one plate more", T("ul-d3-pushdown")[0] == 7, T("ul-d3-pushdown"))
    check("pulldown 8 at the top → one plate more", T("ul-d4-pulldown")[2] == 11, T("ul-d4-pulldown"))
    check("curl 5, below range once → stay 40", T("ul-d4-curl")[1] == 40, T("ul-d4-curl"))
    check("hack 10 at the top → 122.5", T("ul-d5-hack")[2] == 122.5, T("ul-d5-hack"))
    check("leg press 12 at the top, no warm-up → 142.5", T("ul-d5-legpress") == [142.5], T("ul-d5-legpress"))
    check("one-arm row right arm 9 → same 32", T("ul-d4-onearm")[1] == 32, T("ul-d4-onearm"))
    check("Wednesday lateral raise: working 2 got 9, so both stay at 10 kg", T("ul-d3-lat")[1:] == [10, 10], T("ul-d3-lat"))
    check("rear-delt fly (dumbbells): both 15 at 5 kg → 6 kg on both", T("ul-d4-rearfly")[1:] == [6, 6], T("ul-d4-rearfly"))
    check("Thursday lateral raise: 15 at 8 kg → 9 kg", T("ul-d4-lat") == [9], T("ul-d4-lat"))
    check("Friday standing calf raise: 10 at the top, no warm-up → one plate more", T("ul-d5-scalf") == [11], T("ul-d5-scalf"))
    check("carry → same weight", T("ul-d5-carry")[0] == 26, T("ul-d5-carry"))
    check("Nordic bodyweight → no load target", T("ul-d5-nordic") == [None, None], T("ul-d5-nordic"))
    check("no page errors", not errs, errs)
    b.close()
print("FAILS", fails)
