#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحوص ملك النهر — معيار الجودة الكامل، في أمر واحد.

بيشتغل على النسخة المنشورة افتراضيًا، أو على ملف محلي بـ --url.
كل القياس من جوه الصفحة عند ٣٦٠×٨٠٠ بمتصفح حقيقي، مش بالعين.

  python3 qa/qa_all.py                                   # النسخة المنشورة
  python3 qa/qa_all.py --url file:///downloads/king/index.html

الأقسام:
  ١) القراءة عند ٣٦٠: مفيش نص < ١١px، مفيش عنصر HUD أقرب من ٦px لزرار، مفيش تراكب.
  ٢) التعليم مرة واحدة: كل ميكانيكا بتتشرح أول مرة بس — الفحص بيفشل لو اتقالت مرتين أو ماجاتش.
  ٣) الكشافات: مسافاتها على الشاشة مش منتظمة، مع ذراع تحكم (?lampreg=1) لازم يبان فيها الانتظام.
  ٤) سلّم المحاكاة: نفس البذرة لازم تطلع نفس البصمة المحفوظة — يعني الفيزياء ماتلمستش.

بيخرج بـ1 لو أي فحص فشل.
"""
import subprocess, sys, os, json, time, shutil, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = "https://mohamedelsayed16399-bit.github.io/king-of-the-river-3d/index.html"
URL = LIVE
for i, a in enumerate(sys.argv):
    if a == "--url":
        URL = sys.argv[i + 1]
PORT = 9399
FAILS = 0


def check(name, ok, detail=""):
    global FAILS
    print(("PASS  " if ok else "FAIL  ") + name + ("  " + detail if detail else ""))
    if not ok:
        FAILS += 1


PROBE = r"""
const base='http://127.0.0.1:__PORT__';
const A=process.argv.slice(2); const opt={};
for(let i=0;i<A.length;i+=2) opt[A[i].replace(/^--/,'')]=A[i+1];
const url=opt.url, wait=+(opt.wait||4000), expr=opt.expr||'1', w=+(opt.width||360), h=+(opt.height||800), dpr=+(opt.dpr||2);
async function pageWs(){ for(let i=0;i<60;i++){ try{ const l=await (await fetch(base+'/json/list')).json();
  const t=l.find(x=>x.type==='page'); if(t) return t.webSocketDebuggerUrl; }catch(e){} await new Promise(r=>setTimeout(r,200)); }
  throw new Error('no page'); }
const ws=new WebSocket(await pageWs());
await new Promise(r=>ws.addEventListener('open',r));
let id=0; const pend=new Map();
ws.addEventListener('message',e=>{ const m=JSON.parse(e.data); if(m.id&&pend.has(m.id)){ pend.get(m.id)(m); pend.delete(m.id); } });
const send=(method,params={})=>{ const i=++id; ws.send(JSON.stringify({id:i,method,params})); return new Promise(r=>pend.set(i,r)); };
const ms=ms=>new Promise(r=>setTimeout(r,ms));
await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:dpr,mobile:true});
await send('Page.navigate',{url});
await ms(wait);
const r=await send('Runtime.evaluate',{expression:expr,returnByValue:true,awaitPromise:true,userGesture:true});
const out=r.result&&r.result.result?(r.result.result.value!==undefined?r.result.result.value:r.result):r;
console.log(typeof out==='string'?out:JSON.stringify(out));
ws.close(); process.exit(r.result&&r.result.exceptionDetails?2:0);
"""

LADDER = r"""
window.__ladder=function(seed,N){ var A=window.__api,G=A.G,PL=A.PL;
  var rnd0=Math.random, st=(seed>>>0)||1;
  Math.random=function(){ st=(Math.imul(st,1664525)+1013904223)>>>0; return st/4294967296; };
  try{ G.score=0; G.wpn=1; G.hp=G.maxHp; G.bombs=2;
    A.startLevel(0); G.bot=true;
    A.EN.length=0; A.boats.length=0; A.RESCUE.length=0; G.hazZ=[]; G.time=0; G.runT=0;
    st=(seed>>>0)||1;
    var tr=[],i=0;
    while((G.phase==='play'||G.phase==='dying')&&i<N){ A.botThink(); A.step(1/60); i++;
      if(i%20===0) tr.push(PL.x.toFixed(3)+','+PL.y.toFixed(3)+','+PL.z.toFixed(3)+','+G.hp.toFixed(2)+','+G.score+','+A.EN.length); }
    var str=tr.join('|')+'#'+i+'#'+G.phase, h=2166136261;
    for(var k=0;k<str.length;k++){ h^=str.charCodeAt(k); h=Math.imul(h,16777619)>>>0; }
    return {hash:h>>>0,steps:i,phase:G.phase};
  } finally { Math.random=rnd0; } };
"""

# البصمة اللي اتسجلت على r108 — الفيزياء ماتلمستش في r109
GOLDEN = {"hash": 3027108298, "steps": 3600, "phase": "play", "seed": 12345, "recorded_on": "r110 / c73a382+r110"}

TMP = tempfile.mkdtemp(prefix="qa_river")
PF = os.path.join(TMP, "probe.mjs")
open(PF, "w", encoding="utf-8").write(PROBE.replace("__PORT__", str(PORT)))
chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
if not chrome:
    print("FAIL  no chrome found")
    sys.exit(1)
proc = subprocess.Popen([chrome, "--headless=new", "--remote-debugging-port=%d" % PORT,
                         "--user-data-dir=" + os.path.join(TMP, "prof"), "--no-sandbox", "--disable-dev-shm-usage",
                         "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                         "--hide-scrollbars", "--window-size=360,800", "--allow-file-access-from-files",
                         "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for _ in range(80):
    try:
        urllib.request.urlopen("http://127.0.0.1:%d/json/list" % PORT, timeout=1).read()
        break
    except Exception:
        time.sleep(0.25)


def probe(url, expr, wait=4500):
    o = subprocess.run(["node", PF, "--url", url, "--wait", str(wait), "--expr", expr],
                       capture_output=True, text=True, timeout=240)
    if o.returncode != 0:
        raise SystemExit("probe failed: " + (o.stderr[-300:] or o.stdout[-300:]))
    v = o.stdout.strip()
    return json.loads(v)


def sep(url, expr):
    return probe(url, "(async()=>{window.__api.demo(0); await new Promise(r=>setTimeout(r,1500)); return %s;})()" % expr)


try:
    print("== ١) القراءة عند ٣٦٠ px")
    d = sep(URL, "JSON.stringify(window.__api.hudAudit())")
    check("stage is exactly 360 wide", d["stage"]["w"] == 360, "%sx%s" % (d["stage"]["w"], d["stage"]["h"]))
    check("every HUD text >= 11 px", d["minTextPx"] >= 11, "min %.2f px over %d texts" % (d["minTextPx"], len(d["texts"])))
    small = [t for t in d["texts"] if t["fs"] < 11]
    check("no text element under 11 px", not small, ", ".join("%s=%.1f" % (t["id"], t["fs"]) for t in small))
    check("no HUD element within 6 px of a control", d["minGapPx"] >= 6, "min gap %.1f px" % d["minGapPx"])
    check("nothing overlaps a button", not d["overlaps"], ", ".join(d["overlaps"]))
    check("nothing clipped outside the stage", not d["outside"], ", ".join(d["outside"]))

    print("== ٢) التعليم مرة واحدة")
    t = probe(URL, "JSON.stringify(window.__api.teachTest())")
    KEYS = ["steer", "alt", "rescue", "bomb", "shield", "boss"]
    for k in KEYS:
        check("taught exactly once: %s" % k, t["counts"].get(k, 0) == 1, "fired %d time(s)" % t["counts"].get(k, 0))
    check("no line repeats", t["counts"] == {k: 1 for k in KEYS}, str(t["counts"]))

    print("== ٣) الكشافات مش نقط منتظمة (مع ذراع تحكم)")
    f = sep(URL, "JSON.stringify(window.__api.lampAudit())")
    c = sep(URL + ("&" if "?" in URL else "?") + "lampreg=1", "JSON.stringify(window.__api.lampAudit())")

    def mono(d):
        v = [s["mono"] for s in (d["right"], d["left"]) if s]
        return sum(v) / len(v) if v else 1.0
    check("lamps exist in both arms", f["total"] > 40 and c["total"] > 40, "fixed %d, control %d" % (f["total"], c["total"]))
    check("CONTROL reads as a regular row (test has teeth)", mono(c) >= 0.95, "control mono %.2f" % mono(c))
    check("control is one uniform colour", c["darkRatio"] <= 0.02, "control dark %.3f" % c["darkRatio"])
    check("fixed spacing is irregular", mono(f) <= 0.88, "fixed mono %.2f" % mono(f))
    check("fixed lamps vary in brightness", f["darkRatio"] >= 0.08, "fixed dark %.3f" % f["darkRatio"])

    print("== ٤) سلّم المحاكاة")
    l = probe(URL, LADDER + " JSON.stringify(window.__ladder(%d,%d))" % (GOLDEN["seed"], GOLDEN["steps"]))
    check("ladder hash matches golden", l["hash"] == GOLDEN["hash"], "%s vs %s (%s)" % (l["hash"], GOLDEN["hash"], GOLDEN["recorded_on"]))
    check("ladder ran the full window", l["steps"] == GOLDEN["steps"], "%s steps" % l["steps"])
    check("ladder ended in play", l["phase"] == GOLDEN["phase"], l["phase"])
finally:
    proc.terminate()

print("\n%d failure(s)" % FAILS)
sys.exit(1 if FAILS else 0)
