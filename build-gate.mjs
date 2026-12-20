/* build-gate.mjs — الستامب لازم يتحرك مع كل رفع، وثلاثي min لازم ياخد نفس الرقم.
   الاستخدام:
     node build-gate.mjs --file index.html                       # يفحص الملف بس
     node build-gate.mjs --file index.html --live https://...    # ويمنع الرفع لو الرقم مش اتحرك
   بيفشل لو:
     1) مفيش const BUILD في الملف
     2) سكربت three.min.js من غير ?v= أو ?v= مش مطابق لرقم البناء
     3) الستامب الحالي = الستامب الحيّ (يعني الرفع مش هيغيّر حاجة)
*/
import { readFileSync } from 'node:fs';

const A = process.argv.slice(2); const opt = {};
for (let i = 0; i < A.length; i += 2) opt[A[i].replace(/^--/, '')] = A[i + 1];
if (!opt.file) { console.error('usage: node build-gate.mjs --file index.html [--live <url>]'); process.exit(2); }

const html = readFileSync(opt.file, 'utf8');
let failures = 0;
const fail = m => { failures++; console.log('FAIL  ' + m); };
const pass = m => console.log('PASS  ' + m);

const m = html.match(/const BUILD='([^']+)'/);
if (!m) { fail('مفيش const BUILD في الصفحة'); console.log('\n1 failure(s)'); process.exit(1); }
const build = m[1];
const slug = build.replace(/[^A-Za-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
pass(`الستامب في الملف: ${build}  (slug ${slug})`);

const tag = html.match(/<script[^>]+src="three\.min\.js(\?[^"]*)?"/);
if (!tag) fail('مفيش <script src="three.min.js"> في الصفحة');
else {
  const v = tag[1] ? new URLSearchParams(tag[1]).get('v') : null;
  if (!v) fail('three.min.js من غير ?v= — جيت هاب بيدي max-age=600 فالمتصفح ممكن يخلط نسختين');
  else if (v !== slug) fail(`three.min.js?v=${v} مش مطابق لرقم البناء ${slug}`);
  else pass(`three.min.js?v=${v} مطابق للستامب`);
}

if (opt.live) {
  try {
    const res = await fetch(opt.live + (opt.live.includes('?') ? '&' : '?') + 'cb=' + Date.now(), { cache: 'no-store' });
    const live = await res.text();
    const lm = live.match(/const BUILD='([^']+)'/);
    if (!lm) fail('مش قادر أقرا الستامب من الصفحة الحيّة');
    else if (lm[1] === build) fail(`الستامب الحيّ هو نفسه اللي في الملف (${build}) — الرفع مش هيغيّر حاجة`);
    else pass(`الحيّ ${lm[1]} ← الجديد ${build}`);
  } catch (e) { fail('تعذّر قراءة الصفحة الحيّة: ' + e.message); }
}

console.log(failures ? `\n${failures} failure(s)` : '\n0 failure(s)');
process.exit(failures ? 1 : 0);
