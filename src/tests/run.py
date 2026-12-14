"""Runs the browser tests from the repo, with no manual path editing.

Usage (from anywhere):
    python3 src/tests/run.py            # build, then run every test
    python3 src/tests/run.py p4/ulppl   # build, then run only tests whose path contains "p4/ulppl"

What it does:
1. Builds the app (src/build/build.py).
2. Makes a work folder (/tmp/tt-tests by default, or $TT_WORK) holding site/new.html, sheetfix.py and shots/.
3. Copies each test into the work folder, replacing the old session folder paths written into the tests
   with the work folder, and runs it.
4. A test fails if it exits with an error or prints a line starting "FAIL ".
"""
import os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
WORK = os.environ.get("TT_WORK", "/tmp/tt-tests")
# Tests that cannot run from the repo as it stands, and why. Listed, not hidden: each prints as SKIP.
SKIP = {
    "t1.py": "needs site/old.html, a copy of version 1 that is not kept in the repo",
    "t2.py": "needs v1state.json, a version 1 save that is not kept in the repo",
    "t3.py": "needs v1state.json, a version 1 save that is not kept in the repo",
    "t5.py": "needs a local web server on port 8765",
    "p4/cal.py": "written for 22 October 2026; fails on later dates (known since 28 October)",
}
OLD = re.compile(r"/tmp/claude-0/-home-claude/[0-9a-f-]+/scratchpad(?:/work|/w2)?")


def build():
    r = subprocess.run([sys.executable, "build.py"], cwd=os.path.join(SRC, "build"), capture_output=True, text=True)
    if r.returncode:
        print(r.stdout, r.stderr)
        sys.exit("Build failed")
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(os.path.join(WORK, "site"))
    os.makedirs(os.path.join(WORK, "shots"))
    shutil.copy(os.path.join(SRC, "training-tracker.html"), os.path.join(WORK, "site", "new.html"))
    # The offline-helper test serves the app over http, so it needs the helper, manifest and icons too
    shutil.copy(os.path.join(SRC, "site-pages", "sw.js"), os.path.join(WORK, "site", "sw.js"))
    for f in ("manifest.webmanifest", "icon-192.png", "icon-512.png"):
        shutil.copy(os.path.join(os.path.dirname(SRC), f), os.path.join(WORK, "site", f))
    shutil.copy(os.path.join(HERE, "sheetfix.py"), WORK)


def tests(filter_text):
    out = []
    for root, _, files in os.walk(HERE):
        for f in sorted(files):
            if not f.endswith(".py") or f in ("run.py", "sheetfix.py"):
                continue
            rel = os.path.relpath(os.path.join(root, f), HERE)
            if filter_text and filter_text not in rel:
                continue
            out.append(rel)
    return sorted(out)


def run(rel):
    text = open(os.path.join(HERE, rel)).read()
    text = OLD.sub(WORK, text)
    dest = os.path.join(WORK, "t_" + rel.replace("/", "_"))
    open(dest, "w").write(text)
    r = subprocess.run([sys.executable, dest], cwd=WORK, capture_output=True, text=True, timeout=900)
    lines = (r.stdout + r.stderr).splitlines()
    fails = [l for l in lines if l.startswith("FAIL ")]
    ok = r.returncode == 0 and not fails
    return ok, fails or lines[-5:]


if __name__ == "__main__":
    flt = sys.argv[1] if len(sys.argv) > 1 else ""
    build()
    bad = []
    for rel in tests(flt):
        if rel in SKIP:
            print("SKIP  " + rel + " (" + SKIP[rel] + ")")
            continue
        try:
            ok, info = run(rel)
        except subprocess.TimeoutExpired:
            ok, info = False, ["timed out"]
        print(("PASS  " if ok else "FAIL  ") + rel)
        if not ok:
            bad.append(rel)
            for l in info[:6]:
                print("      " + l)
    print("\n%d failed: %s" % (len(bad), ", ".join(bad) if bad else "none"))
    sys.exit(1 if bad else 0)
