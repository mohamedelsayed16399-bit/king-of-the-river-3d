#!/usr/bin/env python3
"""Close-up anatomy/boat staging shot at 390x844 (full internal res)."""
import os, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "screenshots")
prefix = sys.argv[1] if len(sys.argv) > 1 else "after"
errors = []
with sync_playwright() as pw:
    b = pw.chromium.launch(
        executable_path=os.path.expanduser(
            "~/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome"),
        args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 390, "height": 844},
                    is_mobile=True, has_touch=True)
    pg.set_default_timeout(60000)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.goto("file://" + os.path.join(HERE, "index.html"), wait_until="commit")
    pg.wait_for_timeout(3500)
    pg.evaluate("document.getElementById('startBtn').click()")
    pg.wait_for_timeout(400)
    pg.evaluate("document.getElementById('goBtn').click()")
    pg.wait_for_timeout(1200)
    # lineup of articulated persons facing camera + felucca row boat nearby
    pg.evaluate("""()=>{const A=__api;A.G.phase='play';A.G.hp=100;
      A.PL.x=0;A.PL.y=16;A.PL.z=300;A.PL.vx=0;A.PL.vy=0;A.INPUT.steer.x=0;A.INPUT.steer.y=0;
      const modes=['row','steer','wave','stand','sit'];
      const cols=[0x3a5a7a,0xe6ddc8,0xb83a2a,0x2e6b7a,0xd98a3a];
      modes.forEach((m,i)=>{const p=A.makePerson(cols[i],0xf2ead6,2.6);
        p.root.position.set(-16+i*8,4.5,352);p.root.rotation.y=Math.PI;
        A.scene.add(p.root);A.posePerson(p,m,1.2,i*1.3);});
      A.spawnEnemy('boat',{dz:64,x:13});
      A.spawnEnemy('balloon',{dz:88,x:-19,y:34});
      if(A.RESCUE[0])A.RESCUE[0].g.position.set(-13,0.55,348);
      for(let i=0;i<24;i++)A.step(1/60);
      A.PL.z=300;A.PL.y=16;A.PL.x=0;
      for(let i=0;i<3;i++)A.step(1/60);}""")
    pg.wait_for_timeout(900)
    pg.screenshot(path=f"{OUT}/{prefix}-6-lineup.png")
    # proper ladder gate (qa/sim_ladder.js: warmup + measure, decor stripped)
    ladder_js = open(os.path.join(HERE, "qa", "sim_ladder.js"), encoding="utf-8").read()
    ladder = pg.evaluate(ladder_js + "\nwindow.__ladder(12345,3600)")
    perf = pg.evaluate("({calls:__api.renderer.info.render.calls,tris:__api.renderer.info.render.triangles})")
    print({"ladder": ladder, "perf": perf, "errors": errors})
    b.close()
