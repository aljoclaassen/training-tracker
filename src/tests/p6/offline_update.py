"""Offline helper and updates (bug of 14 December 2026: on Android, after an update, the app opened to a white
screen whenever the phone had signal, opened instantly in airplane mode, and kept offering "Update" when nothing
new had been published). Since 2026-12-14.1 the helper never makes opening wait on the network, installs new
versions by itself, never reloads the page under you, and saves the copy again if the phone clears it.
Runs its own local server that waits 3 seconds before every answer, like a weak signal at the gym."""
import functools, glob, http.server, os, shutil, tempfile, threading, time
from playwright.sync_api import sync_playwright
SITE = "/tmp/claude-0/-home-claude/254544d4-b786-5ad2-a8ac-aef5d5b30988/scratchpad/site"
ROOT = tempfile.mkdtemp(); APP = os.path.join(ROOT, "app"); os.makedirs(APP); PORT = 8791; URL = "http://localhost:%d/app/" % PORT
fails = []
def check(n, ok, info=""):
    print(("PASS " if ok else "FAIL ") + n, "" if ok else info)
    if not ok: fails.append(n)
class Slow(http.server.SimpleHTTPRequestHandler):
    def end_headers(self): self.send_header("Vary", "Accept-Encoding"); self.send_header("Cache-Control", "no-cache"); super().end_headers()
    def do_GET(self): time.sleep(3); super().do_GET()
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("", PORT), functools.partial(Slow, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
def publish(version):
    for f in glob.glob(APP + "/*"): os.remove(f)
    for f in ("manifest.webmanifest", "icon-192.png", "icon-512.png"): shutil.copy(os.path.join(SITE, f), APP)
    real = open(os.path.join(SITE, "sw.js")).read().split('VERSION = "')[1].split('"')[0]
    open(os.path.join(APP, "index.html"), "w").write(open(os.path.join(SITE, "new.html")).read().replace(real, version))
    open(os.path.join(APP, "sw.js"), "w").write(open(os.path.join(SITE, "sw.js")).read().replace(real, version))
def open_app(cx, wait):
    pg = cx.new_page(); loads = []; pg.on("load", lambda: loads.append(1))
    t = time.time(); pg.goto(URL, wait_until="domcontentloaded", timeout=60000)
    pg.wait_for_selector("[data-tab=history]", state="attached", timeout=60000); s = time.time() - t
    pg.wait_for_timeout(wait); return pg, s, loads
def v(pg): return pg.evaluate("CONFIG.appVersion")
with sync_playwright() as p:
    b = p.chromium.launch(); cx = b.new_context(); errs = []
    cx.on("weberror", lambda e: errs.append(str(e.error)))
    publish("9001.1"); pg, s, _ = open_app(cx, 15000); pg.evaluate("() => { state.ui.helpSeen = true; storageSave(state); }"); pg.close()
    pg, s, _ = open_app(cx, 500); check("installed copy opens without waiting on the slow network", s < 1.5, s); pg.close()
    publish("9001.2")
    pg, s, loads = open_app(cx, 25000)
    check("opening while a new version downloads is instant", s < 1.5, s)
    check("the new version installs by itself; the bar offers Reopen", pg.is_visible("#update-bar") and "Reopen" in pg.inner_text("#update-bar"))
    check("the page is never reloaded under you", len(loads) == 1, len(loads))
    check("you stay on the open version until you choose", v(pg) == "9001.1", v(pg))
    pg.click("#button-update"); pg.wait_for_timeout(1500)
    check("Reopen shows the new version", v(pg) == "9001.2", v(pg)); pg.close()
    for i in range(2):
        pg, s, _ = open_app(cx, 12000)
        check("reopen %d: instant, no repeated update offer" % (i + 1), s < 1.5 and not pg.is_visible("#update-bar") and v(pg) == "9001.2", (round(s, 1), pg.is_visible("#update-bar"), v(pg)))
        if i == 0:
            pg.click("#button-settings"); pg.wait_for_timeout(1700); st = pg.inner_text("#settings-about-status")
            check("Settings shows the version and the saved offline copy", "Version 9001.2" in st and "version 9001.2, saved" in st, st)
            pg.keyboard.press("Escape")
        pg.close()
    pg, s, _ = open_app(cx, 500); pg.evaluate("caches.keys().then(ks => Promise.all(ks.map(k => caches.delete(k))))"); pg.close()
    pg, s, _ = open_app(cx, 3000); check("after the phone clears the copy, the app still opens (from the network)", v(pg) == "9001.2", v(pg)); pg.close()
    pg, s, _ = open_app(cx, 500); check("and the copy is saved again: the next opening is instant", s < 1.5, s); pg.close()
    cx.set_offline(True); pg, s, _ = open_app(cx, 500)
    check("offline: opens instantly with the saved copy", s < 1.5 and v(pg) == "9001.2", (s, v(pg))); pg.close(); cx.set_offline(False)
    check("no page errors", not errs, errs)
    b.close()
srv.shutdown(); shutil.rmtree(ROOT, ignore_errors=True)
print("FAILS", fails)
