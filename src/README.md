# Training tracker source

Build sources, data and tests for the live app. Working brief: `HANDOVER.md`.

## Build
    cd src/build && python3 build.py
Writes `../training-tracker.html` and `../site-pages/{index.html, sw.js, theme.css}` (git-ignored).

## Deploy
Copy `src/site-pages/{index.html, sw.js, theme.css}` to the repo root, raise `appVersion` (`build/config.json`) and `VERSION` (`build/sw.template.js`) together, rebuild, commit, push to `main`.

## Tests
Run every browser test from the repo, no setup needed:

    python3 src/tests/run.py            # builds, then runs all tests
    python3 src/tests/run.py p4/ulppl   # only tests whose path contains "p4/ulppl"

The runner builds the app, makes a work folder (`/tmp/tt-tests`, or `$TT_WORK`), points the tests at it and
reports PASS, FAIL or SKIP for each. Tests that need files or a server the repo does not hold are listed as SKIP
with the reason (see `SKIP` in `tests/run.py`).

Details on t2-t13, p3 and p4: see HANDOVER.md, "How to build, test and deploy".
