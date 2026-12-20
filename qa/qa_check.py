#!/usr/bin/env python3
"""فحوص ملك النهر — تشتغل على النسخة المنشورة.
الاستخدام: python3 qa/qa_check.py [--expect r102]
بيخرج بـ1 لو أي فحص فشل.
"""
import sys, urllib.request, re

LIVE = "https://mohamedelsayed16399-bit.github.io/king-of-the-river-3d/"
fail = 0

def check(name, ok, detail=""):
    global fail
    print(("PASS  " if ok else "FAIL  ") + name + ("  " + detail if detail else ""))
    if not ok:
        fail += 1

try:
    html = urllib.request.urlopen(LIVE + "index.html?qa=1", timeout=30).read().decode("utf-8", "replace")
except Exception as e:
    print("FAIL  fetch live page: %s" % e)
    sys.exit(1)

m = re.search(r"BUILD='([^']*)'", html)
check("BUILD stamp present", bool(m), m.group(1) if m else "")
check("page size under 400 KB", len(html.encode()) < 400_000, "%d bytes" % len(html.encode()))
check("three.min.js referenced", "three.min.js" in html)
check("shadow map enabled", "shadowMap.enabled" in html)
# r136: الظل بقى Basic ٥١٢ افتراضيًا (المقيس: صفر بكسل فرق)، و?sh=soft بيرجّع PCFSoft.
# البوابة بتتأكد إن الاتنين موجودين — مش إن نوع واحد بالاسم القديم.
check("shadow arms present (basic + soft)", "BasicShadowMap" in html and "PCFSoftShadowMap" in html)
check("hemisphere light", "HemisphereLight" in html)
check("brick texture embedded", "data:image/jpeg;base64," in html)
# ---- معيار الجودة (r109) ----
check("teach-once system present", "function teach(" in html and "TEACH_KEYS" in html)
check("hud audit present", "function hudAudit(" in html)
check("lamp audit + control arm present", "function lampAudit(" in html and "LAMPREG" in html)
check("sim ladder hook present", "function simHash(" in html)
check("no sub-11px build stamp in the DOM", "id='buildTag'" not in html and 'id="buildTag"' not in html)
check("build stamp in a meta tag", "mt.name='build'" in html)
check("instanced sills", "sills.length" in html)
check("no stray template tail", ",true);\n" not in html.split("</script>")[0][-4000:])

if "--expect" in sys.argv:
    want = sys.argv[sys.argv.index("--expect") + 1]
    check("BUILD matches %s" % want, bool(m) and m.group(1).split(" ")[0] == want,
          m.group(1) if m else "")

print("\n%d failure(s)" % fail)
sys.exit(1 if fail else 0)
