/* فحص المدخلات: أي قيمة بتتحط على ضغطة لازم تترجع صفر لما الزرار يتسيب.
   بيشتغل على النسخة الحالية وعلى ذراع تحكم (السلوك القديم) — الذراع لازم يفشل،
   وإلا يبقى الفحص مش بيمسك حاجة. exit 1 لو فيه FAIL. */
import { readFileSync, writeFileSync } from 'node:fs';
import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const PORT = 9333;
const files = process.argv.slice(2);
const cur = files[0] || fileURLToPath(new URL('../index.html', import.meta.url));
let src = readFileSync(cur, 'utf8');
const NEWKS = `  s.x=lerp(s.x,x,.25); s.y=lerp(s.y,y,.25);\n  if(Math.abs(s.x)<0.002)s.x=0; if(Math.abs(s.y)<0.002)s.y=0;`;
const OLDKS = `  if(x||y){ s.x=lerp(s.x,x,.25); s.y=lerp(s.y,y,.25); }`;
if (!src.includes(NEWKS)) { console.log('FAIL  keySteer decay line not found in build'); process.exit(1); }
const ctrlPath = cur.replace(/[^\/]*$/, '') + '.ctrl_latch.html';  /* جنب الأصل عشان three.min.js يتحمّل */
writeFileSync(ctrlPath, src.replace(NEWKS, OLDKS));
const chrome = spawn('google-chrome', ['--headless=new', `--remote-debugging-port=${PORT}`, '--user-data-dir=/tmp/chromelatch', '--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--window-size=360,800', '--allow-file-access-from-files', 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function wsUrl() { for (let i = 0; i < 80; i++) { try { const l = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json(); const t = l.find(x => x.type === 'page'); if (t) return t.webSocketDebuggerUrl; } catch (e) { } await sleep(200); } throw new Error('no page'); }
const url = await wsUrl();
const ws = new WebSocket(url); await new Promise(r => ws.addEventListener('open', r));
let id = 0; const pend = new Map();
ws.addEventListener('message', e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } });
const send = (m, p = {}) => { const i = ++id; ws.send(JSON.stringify({ id: i, method: m, params: p })); return new Promise(r => pend.set(i, r)); };
const ev = async x => { const r = await send('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true }); if (r.result?.exceptionDetails) console.error('JS ERR', x.slice(0,40), r.result.exceptionDetails.text, r.result.exceptionDetails.exception?.description?.split('\n')[0]); return r.result?.result?.value; };
await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 360, height: 800, deviceScaleFactor: 2, mobile: true });
async function arm(file, label) {
  await send('Page.navigate', { url: 'file://' + file });
  /* ممنوع تخمين مدة. الصفحة بتعرّف window.__api.G بعد ما تبني عالمها، والانتظار الثابت
     (6500ms) كان بيكسب السباق على جهاز سريع ويخسره على جهاز بطيء — نفس فحص بيفشل
     أو ينجح حسب الآلة. بنستنى الحالة نفسها، وبعد ٣٠ ثانية بنقول إن الفحص ماتشغّلش. */
  let ready = false;
  for (let i = 0; i < 300; i++) {
    if (await ev("!!(window.__api && window.__api.G)")) { ready = true; break; }
    await sleep(100);
  }
  if (!ready) {
    console.log('GATES-DID-NOT-RUN input_test.mjs: the page never exposed window.__api.G in 30 s');
    process.exit(2);
  }
  await sleep(300);
  /* الفحص مابيعتمدش على معدل الإطارات: بننده keySteer بنفسه عدد ثابت من المرات،
     فالنتيجة واحدة على أي جهاز. */
  await ev("window.__api.demo(0), window.__api.free(), 1"); await sleep(400);
  await ev("window.__api.clearInput(), window.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowLeft'})), 1");
  await ev("for(let i=0;i<8;i++)window.__api.keySteer(); 1");
  const held = await ev("+window.__api.INPUT.steer.x.toFixed(3)");
  await ev("window.dispatchEvent(new KeyboardEvent('keyup',{key:'ArrowLeft'})), 1");
  await ev("for(let i=0;i<16;i++)window.__api.keySteer(); 1");
  const rel = await ev("+window.__api.INPUT.steer.x.toFixed(3)");
  const keys = await ev("JSON.stringify(window.__api.INPUT.keys)");
  console.log(`${label}  held=${held}  afterRelease=${rel}  keys=${keys}`);
  return { held, rel, keys };
}
const a = await arm(cur, 'FIXED  ');
const b = await arm(ctrlPath, 'CONTROL');
ws.close(); chrome.kill('SIGKILL');
let fails = 0;
const chk = (ok, msg) => { console.log((ok ? 'PASS  ' : 'FAIL  ') + msg); if (!ok) fails++; };
chk(a.held > 0.15, `key hold steers left  (${a.held})`);
chk(a.rel < 0.02, `steer returns to 0 after release  (${a.rel})`);
chk(!JSON.parse(a.keys).arrowleft, `key state cleared on release  (${a.keys})`);
chk(b.rel > 0.8, `CONTROL stays latched after release — test has teeth  (${b.rel})`);
console.log(fails ? `${fails} failure(s)` : '0 failures');
process.exit(fails ? 1 : 0);
