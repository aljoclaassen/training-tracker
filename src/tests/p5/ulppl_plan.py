"""Upper, Lower, Push, Pull, Legs (ticket 1): the plan file loads and every day matches the programme (change 1, 8 December 2026; change 3, 10 December 2026)."""
from playwright.sync_api import sync_playwright
URL = "file:///tmp/claude-0/-home-claude/254544d4-b786-5ad2-a8ac-aef5d5b30988/scratchpad/site/new.html"
fails = []
def check(n, ok, info=""):
    print(("PASS " if ok else "FAIL ") + n, "" if ok else info)
    if not ok: fails.append(n)
EXPECT = {
 1: ["Bench Press, then Close-Grip Back-off", "Weighted Close-Grip Palm-Up Chin-up", "Standing Overhead Press", "DB Chest Press: Flat or Low Incline", "Pendlay Row", "Flat DB Fly or Pec Deck", "DB Lateral Raise"],
 2: ["Back or Zercher Squat", "Hex-Bar Deadlift", "DB Reverse Lunge", "Single-Leg Standing Leg Curl", "Standing Calf Raise", "Abs: your choice, to failure"],
 3: ["Weighted Dips", "DB Incline Fly", "Incline Press: Dumbbells or Barbell", "Seated DB Shoulder Press", "DB Lateral Raise", "Overhead Tricep Extension", "Tricep Pushdown"],
 4: ["Close-Grip Palms-Up Pulldown", "Barbell Bent-over Row, Underhand", "One-Arm DB Row", "Rear-Delt Fly: Dumbbells or Machine", "DB Shrug", "Weighted Back Extension", "Standing Barbell Curl", "DB Hammer Curl", "DB Lateral Raise", "Abs: your choice, to failure"],
 5: ["Hack Squat", "Leg Press", "DB Bulgarian Split Squat", "DB Romanian Deadlift", "Seated Calf Raise", "Standing Calf Raise", "Suitcase Carry", "Nordic Hamstring Curl"]}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL)
    ul = pg.evaluate("PROGRAMME.plans.ul")
    check("plan exists", bool(ul) and ul["id"] == "ul")
    days = {d["n"]: d for d in ul["days"]}
    check("five days, Monday to Friday", sorted(days) == [1, 2, 3, 4, 5], sorted(days))
    check("titles", [days[n]["title"] for n in range(1, 6)] == ["Upper", "Lower", "Push", "Pull", "Legs"])
    for n, names in EXPECT.items():
        check("day %d exercises" % n, [i["name"] for i in days[n]["items"]] == names, [i["name"] for i in days[n]["items"]])
    items = [i for d in ul["days"] for i in d["items"]]
    ids = [i["id"] for i in items]
    check("ids unique and prefixed ul-", len(set(ids)) == len(ids) and all(x.startswith("ul-d") for x in ids))
    check("every exercise has a swap (untracked abs excepted)", all(i.get("swap") or i.get("kind") == "check" for i in items), [i["id"] for i in items if not i.get("swap")])
    check("strength days are top sets or sets with reps left", all(i["style"] == "strength" for n in (1, 2) for i in days[n]["items"] if i["id"] not in ("ul-d1-pec", "ul-d1-lat")))
    tops = [i["id"] for i in items if i.get("kind") == "top"]
    check("top sets: bench, chin-up, squat, hex bar", tops == ["ul-d1-bench", "ul-d1-chin", "ul-d2-squat", "ul-d2-hexdl"], tops)
    check("bench back-off is close grip, 10% lighter", days[1]["items"][0]["backoff"] == {"sets": 1, "reps": "5–6", "pct": 10, "label": "Close-grip back-off"})
    check("dips first on Wednesday, no superset", days[3]["items"][0]["id"] == "ul-d3-dips" and not days[3]["items"][0].get("pair"))
    pairs = [(i["id"], i.get("pair")) for i in days[3]["items"] if i.get("pair")]
    check("Wednesday pairs: A (fly into incline press) and B (extension into pushdown)", pairs == [("ul-d3-incfly", "A1"), ("ul-d3-incpress", "A2"), ("ul-d3-ohext", "B1"), ("ul-d3-pushdown", "B2")], pairs)
    w = [i["id"] for i in days[3]["items"]]
    check("shoulder press on its own before the lateral raise (15 December 2026)", w.index("ul-d3-dbpress") + 1 == w.index("ul-d3-lat"), w)
    check("variations exist for every variants key", all(i["variants"] in ul["variants"] for i in items if i.get("variants")))
    idx = pg.evaluate("Object.keys(EXERCISES).filter(k => EXERCISES[k].plan === 'ul').length")
    check("all 38 exercises indexed under plan ul", idx == 38, idx)
    check("Heavy Duty and Powerbuilding untouched in the index", pg.evaluate("Object.keys(EXERCISES).filter(k => /^ul-/.test(k) && EXERCISES[k].plan !== 'ul').length") == 0)
    check("no page errors", not errs, errs)
    b.close()
print("FAILS", fails)
