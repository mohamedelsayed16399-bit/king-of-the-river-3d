#!/usr/bin/env python3
"""Fresh-page ladder gate (qa/sim_ladder.js) for a given index.html path."""
import os, sys, json
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
target = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "index.html")
errors = []
with sync_playwright() as pw:
    b = pw.chromium.launch(
        executable_path=os.path.expanduser(
            "~/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome"),
        args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 360, "height": 800},
                    is_mobile=True, has_touch=True)
    pg.set_default_timeout(90000)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.goto("file://" + target + "?pr=0.55&ir=0.5", wait_until="commit")
    pg.wait_for_timeout(3000)
    ladder_js = open(os.path.join(HERE, "qa", "sim_ladder.js"), encoding="utf-8").read()
    ladder = pg.evaluate(ladder_js + "\nwindow.__ladder(12345,3600)")
    print(json.dumps({"target": target, "ladder": ladder, "errors": errors}))
    b.close()
