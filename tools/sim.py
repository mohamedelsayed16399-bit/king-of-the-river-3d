#!/usr/bin/env python3
"""Headless play simulation + screenshots for king-of-the-river-3d at 390x844.
Usage: sim.py <prefix>   (before / after)
Low internal render res (?pr/?ir) only to keep swiftshader fast; layout is 390x844."""
import sys, os, json
from playwright.sync_api import sync_playwright

PREFIX = sys.argv[1] if len(sys.argv) > 1 else "sim"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "screenshots")
os.makedirs(OUT, exist_ok=True)
errors = []

with sync_playwright() as pw:
    b = pw.chromium.launch(
        executable_path=os.path.expanduser(
            "~/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome"),
        args=["--autoplay-policy=no-user-gesture-required", "--no-sandbox"])
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1,
                    is_mobile=True, has_touch=True)
    pg.set_default_timeout(60000)
    pg.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    pg.goto("file://" + os.path.join(HERE, "index.html") + "?pr=0.55&ir=0.5", wait_until="domcontentloaded")
    pg.wait_for_timeout(1800)
    pg.screenshot(path=f"{OUT}/{PREFIX}-1-menu.png")
    info0 = pg.evaluate("({build:window.BUILD,mismatch:window.BUILD_MISMATCH,packs:window.__packs,crew:window.__crew||null})")
    pg.evaluate("document.getElementById('startBtn').click()")
    pg.wait_for_timeout(400)
    pg.evaluate("document.getElementById('goBtn').click()")
    pg.wait_for_timeout(2500)
    pg.screenshot(path=f"{OUT}/{PREFIX}-2-play.png")
    # human-pace steering: imperfect sine steer through real step(), 6s of play
    pg.evaluate("""()=>{const A=__api;for(let i=0;i<360;i++){
      A.INPUT.steer.x=Math.sin(i/55)*0.85; A.INPUT.steer.y=Math.cos(i/70)*0.6-0.25;
      A.step(1/60);} A.INPUT.steer.x=0.4;A.INPUT.steer.y=-0.5;}""")
    pg.wait_for_timeout(400)
    state = pg.evaluate("({phase:__api.G.phase,hp:Math.round(__api.G.hp),score:Math.round(__api.G.score),z:Math.round(__api.PL.z),en:__api.EN.length})")
    # close-up staging: low pass near boats / enemy boat / balloon / rescue
    pg.evaluate("""()=>{const A=__api;A.G.phase='play';A.G.hp=100;A.PL.x=-16;A.PL.y=13;A.PL.z=170;A.PL.vx=0;A.PL.vy=0;
      A.INPUT.steer.x=0;A.INPUT.steer.y=0;
      A.spawnEnemy&&A.spawnEnemy('boat',{dz:52,x:4});A.spawnEnemy&&A.spawnEnemy('plane',{dz:78,x:16,y:19});
      A.spawnEnemy&&A.spawnEnemy('balloon',{dz:105,x:-30,y:31});
      if(A.RESCUE[0]){A.RESCUE[0].g.position.set(-27,0.55,228);}
      for(let i=0;i<30;i++)A.step(1/60);}""")
    pg.wait_for_timeout(700)
    pg.screenshot(path=f"{OUT}/{PREFIX}-4-closeup.png")
    # bomb + pause/resume sanity
    pg.evaluate("__api.useBomb()")
    pg.wait_for_timeout(300)
    ladder_js = open(os.path.join(HERE, "qa", "sim_ladder.js"), encoding="utf-8").read()
    ladder = pg.evaluate(ladder_js + "\nwindow.__ladder(12345,3600)")
    perf = pg.evaluate("""()=>{const r=__api.renderer;return r?{calls:r.info.render.calls,tris:r.info.render.triangles}:null}""")
    saved = pg.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('kotr_'))")
    b.close()

print(json.dumps({"info": info0, "state": state, "ladder": ladder,
                  "perf": perf, "saveKeys": saved, "errors": errors},
                 ensure_ascii=False, indent=1))
