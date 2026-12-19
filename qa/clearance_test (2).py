#!/usr/bin/env python3
"""خلوص المجرى: أضيق مسافة بين حافة أي مبنى وخط منتصف النهر لازم تفضل كافية للطيارة والمراكب.

الفحص بيشتغل على نسختين من نفس الملف:
  default        -> لازم __minInner >= THRESH
  ?noclamp=1     -> لازم __minInner <  THRESH  (ذراع التحكم: لو الضبط اتشال الفحص لازم يمسك)
لو الاتنين عدّوا، الضبط شغال والفحص ليه سنان. أي فشل = exit 1.
"""
import json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'water134.html')
LADRUN = os.path.join(ROOT, 'ladrun.sh')
THRESH = float(sys.argv[2]) if len(sys.argv) > 2 else 78.0

EXPR = """
(function(){
const A=window.__api;
window.__minInner=undefined; window.__nBuildings=0;
A.startLevel(0);
return JSON.stringify({minInner:+(window.__minInner||0).toFixed(2), n:window.__nBuildings});
})()
"""


def measure(query, tag):
    expr = os.path.join(tempfile.gettempdir(), 'clearance_expr_%s.js' % tag)
    with open(expr, 'w', encoding='utf-8') as f:
        f.write(EXPR)
    url = 'file://' + os.path.abspath(MASTER) + query
    out = subprocess.run([LADRUN, '--url', url, '--exprfile', expr],
                         capture_output=True, text=True, cwd=ROOT).stdout.strip().splitlines()
    for line in reversed(out):
        line = line.strip()
        if line.startswith('{') and line.endswith('}'):
            return json.loads(line)
    raise SystemExit('FAIL: مفيش قياس من ' + url + ' | ' + ' / '.join(out[-3:]))


def main():
    base = measure('', 'base')
    ctrl = measure('?noclamp=1', 'ctrl')
    ok = True
    if base['minInner'] >= THRESH:
        print('PASS  default clearance: %.2f m >= %.1f m (على %d مبنى)' % (base['minInner'], THRESH, base['n']))
    else:
        print('FAIL  default clearance: %.2f m < %.1f m — مبنى داخل في المجرى' % (base['minInner'], THRESH))
        ok = False
    if ctrl['minInner'] < THRESH:
        print('PASS  CONTROL ?noclamp=1: %.2f m < %.1f m — الفحص بيمسك لما الضبط يتشال' % (ctrl['minInner'], THRESH))
    else:
        print('FAIL  CONTROL ?noclamp=1: %.2f m — الفحص مالوش سنان، الضبط مش بيعمل حاجة' % ctrl['minInner'])
        ok = False
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
