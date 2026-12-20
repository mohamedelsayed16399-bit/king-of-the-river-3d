#!/usr/bin/env python3
"""بوابة السلّم: لازم تتأثر بتغيير الفيزياء، ومتتأثرش بتغيير الديكور.

بياخد الماستر، بيعمل نسختين مؤقتتين:
  A) ديكور: Object3D فاضي جوّه مجموعة المدينة  -> البصمة لازم تفضل زي ما هي
  B) فيزياء: سرعة الطيارة 56 -> 58              -> البصمة لازم تتغير
أي واحدة تفشل، السكربت يخرج بـexit 1.
"""
import json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'index.html')
LADDER = os.path.join(ROOT, 'qa', 'sim_ladder.js')
LADRUN = os.path.join(ROOT, 'qa', 'ladrun.sh')
SEED, STEPS = 12345, 3600


def hash_of(path, tag):
    expr = os.path.join(tempfile.gettempdir(), 'ladder_expr_%s.js' % tag)
    with open(LADDER, encoding='utf-8') as f:
        src = f.read()
    with open(expr, 'w', encoding='utf-8') as f:
        f.write(src + '\nJSON.stringify(window.__ladder(%d,%d))\n' % (SEED, STEPS))
    out = subprocess.run(['bash', LADRUN, '--url', 'file://' + os.path.abspath(path), '--exprfile', expr],
                         capture_output=True, text=True, cwd=ROOT).stdout.strip().splitlines()
    for line in reversed(out):
        line = line.strip()
        if line.startswith('{') and line.endswith('}'):
            return json.loads(line)['hash']
    raise SystemExit('FAIL: السلّم ما رجعش JSON لـ' + path + ' | ' + ' / '.join(out[-3:]))


def write_variant(src, tag, mutate):
    # جنب الماستر: الصفحة بتقرا three.min.js بمسار نسبي
    path = os.path.join(os.path.dirname(os.path.abspath(MASTER)), '_gate_%s.html' % tag)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(mutate(src))
    return path


def add_decor_mesh(src):
    """زود Object3D فاضي في آخر buildCity — تغيير ديكور بحت."""
    i = src.index('function buildCity(')
    j = src.index('\n  return g;\n', i)
    return src[:j] + '\n  g.add(new THREE.Object3D());\n' + src[j:]


def bump_speed(src):
    """تغيير فيزياء: سرعة الطيارة +٢."""
    new, n = re.subn(r'PL\.speed=(\d+);', lambda m: 'PL.speed=%d;' % (int(m.group(1)) + 2), src, count=1)
    if n != 1:
        raise SystemExit('FAIL: مش لاقي PL.speed= في الماستر — الفحص محتاج تحديث')
    return new


def twice_in_one_page(path):
    """نفس الصفحة، نداءين ورا بعض: لازم يطلعوا نفس البصمة.
    ده اللي بيمسك البوابة القديمة — كانت بتقيس أثر أول بناء للعالم."""
    expr = os.path.join(tempfile.gettempdir(), 'ladder_expr_twice.js')
    with open(LADDER, encoding='utf-8') as f:
        src = f.read()
    with open(expr, 'w', encoding='utf-8') as f:
        f.write(src + '\nJSON.stringify([window.__ladder(%d,%d).hash, window.__ladder(%d,%d).hash])\n'
                % (SEED, STEPS, SEED, STEPS))
    out = subprocess.run(['bash', LADRUN, '--url', 'file://' + os.path.abspath(path), '--exprfile', expr],
                         capture_output=True, text=True, cwd=ROOT).stdout.strip().splitlines()
    for line in reversed(out):
        line = line.strip()
        if line.startswith('[') and line.endswith(']'):
            return json.loads(line)
    raise SystemExit('FAIL: نداءين في صفحة واحدة ما رجعوش JSON | ' + ' / '.join(out[-3:]))


def main():
    with open(MASTER, encoding='utf-8') as f:
        src = f.read()
    base = hash_of(MASTER, 'base')
    decor = hash_of(write_variant(src, 'decor', add_decor_mesh), 'decor')
    phys = hash_of(write_variant(src, 'phys', bump_speed), 'phys')
    for tag in ('decor', 'phys'):
        try:
            os.remove(os.path.join(os.path.dirname(os.path.abspath(MASTER)), '_gate_%s.html' % tag))
        except OSError:
            pass
    ok = True
    if decor == base:
        print('PASS  decor: البصمة ما اتغيرتش (%s) — البوابة مش بتقيس الديكور' % base)
    else:
        print('FAIL  decor: البصمة اتغيرت %s -> %s — البوابة لسه بتقيس حاجة من المشهد' % (base, decor))
        ok = False
    # تحميلين منفصلين للصفحة (زي ما الـCI بيعمل): نفس الملف لازم يدي نفس البصمة
    again = hash_of(MASTER, 'base2')
    if again == base:
        print('PASS  determinism: تحميلين منفصلين أدّوا نفس البصمة (%s)' % base)
    else:
        print('FAIL  determinism: تحميلين منفصلين أدّوا %s و %s' % (base, again))
        ok = False
    if phys != base:
        print('PASS  physics: البصمة اتغيرت (%s -> %s) — البوابة شايفة الفيزياء' % (base, phys))
    else:
        print('FAIL  physics: البصمة ما اتغيرتش (%s) — البوابة عميا' % base)
        ok = False
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
