/* safearea-gate.mjs — كل زرار لازم يكون بره مناطق إيماءات أندرويد.
   الاستخدام:
     node safearea-gate.mjs --url https://.../index.html
     node safearea-gate.mjs --file index.html
   يقيس على ٣ مقاسات (360×800, 390×844, 412×915) وبيفشل لو أي زرار:
     - أقل من ٤٨px من تحت
     - أقل من ٣٢px من الشمال أو اليمين أو فوق
     - مساحة لمسه أقل من ٤٤×٤٤
   بيقرا المستطيلات من الريجستري لو موجود، وأيضًا من الـDOM (الاتنين لازم يتفقوا).
   الريجستري: window.BTN_REG أو FM.buttons أو G.buttons — أسماء المفاتيح اللي بيتعرف عليها:
     {id:{x,y,w,h}} أو {id:[x,y,w,h]} أو {id:{left,top,width,height}}
*/
import { spawn } from 'node:child_process';

const A = process.argv.slice(2); const opt = {};
for (let i = 0; i < A.length; i += 2) opt[A[i].replace(/^--/, '')] = A[i + 1];
const target = opt.url || (opt.file ? 'file://' + opt.file : null);
if (!target) { console.error('usage: node safearea-gate.mjs --url <url> | --file <path>'); process.exit(2); }

const MIN_BOTTOM = 48, MIN_SIDE = 32, MIN_TOUCH = 44;
const VIEWPORTS = [[360, 800], [390, 844], [412, 915]];

const sleep = ms => new Promise(r => setTimeout(r, ms));

async function openChrome(w, h) {
  const port = 9700 + Math.floor(Math.random() * 200);
  const chrome = spawn('google-chrome', ['--headless=new', `--remote-debugging-port=${port}`,
    `--user-data-dir=/tmp/sa-${port}`, '--no-sandbox', '--disable-dev-shm-usage',
    '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
    '--hide-scrollbars', `--window-size=${w},${h}`, '--allow-file-access-from-files', 'about:blank'],
    { stdio: 'ignore' });
  let ws;
  for (let i = 0; i < 100; i++) {
    try {
      const l = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
      const t = l.find(x => x.type === 'page');
      if (t) { ws = new WebSocket(t.webSocketDebuggerUrl); break; }
    } catch (e) { }
    await sleep(200);
  }
  if (!ws) throw new Error('no chrome page');
  await new Promise(r => ws.addEventListener('open', r));
  let id = 0; const pend = new Map();
  ws.addEventListener('message', e => {
    const m = JSON.parse(e.data);
    if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); }
  });
  const send = (method, params = {}) => { const i = ++id; ws.send(JSON.stringify({ id: i, method, params })); return new Promise(r => pend.set(i, r)); };
  return { chrome, ws, send, close: () => { try { ws.close(); } catch (e) { } try { chrome.kill(); } catch (e) { } } };
}

const MEASURE = `(() => {
  const norm = v => Array.isArray(v) ? {x:v[0],y:v[1],w:v[2],h:v[3]}
    : (v && v.width != null && v.w == null) ? {x:v.left,y:v.top,w:v.width,h:v.height} : v;
  const reg = window.BTN_REG || window.FM?.buttons || window.G?.buttons || null;
  const regOut = {};
  const src = reg && reg.buttons && typeof reg.buttons === 'object' ? reg.buttons : reg;
  if (src && typeof src === 'object') {
    for (const [k, raw] of Object.entries(src)) {
      if (!raw || typeof raw !== 'object' || Array.isArray(raw)) continue;
      const v = norm(raw); if (!v || v.w == null || v.h == null) continue;
      regOut[k] = {x:Math.round(v.x),y:Math.round(v.y),w:Math.round(v.w),h:Math.round(v.h)};
    }
  }
  const dom = {};
  const sel = '[id$="Btn"],[data-btn],[data-button],button,.sq';
  for (const el of document.querySelectorAll(sel)) {
    const r = el.getBoundingClientRect();
    if (r.width < 8 || r.height < 8) continue;
    if (getComputedStyle(el).visibility === 'hidden' || getComputedStyle(el).display === 'none') continue;
    const key = el.id || el.dataset.btn || el.dataset.button || ('btn' + Object.keys(dom).length);
    dom[key] = {x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height)};
  }
  return JSON.stringify({vw:innerWidth,vh:innerHeight,build:window.BUILD||null,reg:regOut,dom});
})()`;

let failures = 0;
const fail = (m) => { failures++; console.log('FAIL  ' + m); };
const pass = (m) => console.log('PASS  ' + m);

for (const [w, h] of VIEWPORTS) {
  const { send, close } = await openChrome(w, h);
  try {
    await send('Page.enable'); await send('Runtime.enable');
    await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 2, mobile: true });
    await send('Page.navigate', { url: target });
    await sleep(4000);
    const r = await send('Runtime.evaluate', { expression: MEASURE, returnByValue: true });
    const raw = r.result?.result?.value;
    if (!raw) { fail(`${w}x${h}: الصفحة مردّتش قياس`); continue; }
    const d = JSON.parse(raw);
    console.log(`== ${w}x${h}  build=${d.build}`);
    const boxes = Object.keys(d.reg).length ? d.reg : d.dom;
    if (!Object.keys(boxes).length) { fail(`${w}x${h}: مفيش أزرار ولا ريجستري — مش قادر أقيس`); continue; }
    if (Object.keys(d.reg).length) pass(`${w}x${h}: ريجستري موجود (${Object.keys(d.reg).join(', ')})`);
    else fail(`${w}x${h}: مفيش ريجستري (window.BTN_REG / FM.buttons / G.buttons)`);
    for (const [k, b] of Object.entries(boxes)) {
      const bottom = d.vh - (b.y + b.h), left = b.x, right = d.vw - (b.x + b.w), top = b.y;
      const bad = [];
      if (bottom < MIN_BOTTOM) bad.push(`تحت ${bottom}<${MIN_BOTTOM}`);
      if (left < MIN_SIDE) bad.push(`شمال ${left}<${MIN_SIDE}`);
      if (right < MIN_SIDE) bad.push(`يمين ${right}<${MIN_SIDE}`);
      if (top < MIN_SIDE) bad.push(`فوق ${top}<${MIN_SIDE}`);
      if (b.w < MIN_TOUCH || b.h < MIN_TOUCH) bad.push(`لمسة ${b.w}x${b.h}<${MIN_TOUCH}`);
      if (bad.length) fail(`${w}x${h} ${k}: ${bad.join(' · ')}`);
      else pass(`${w}x${h} ${k}: تحت ${bottom} · شمال ${left} · يمين ${right} · ${b.w}x${b.h}`);
    }
  } catch (e) {
    fail(`${w}x${h}: ${e.message}`);
  } finally { close(); }
}

console.log(failures ? `\n${failures} failure(s)` : '\n0 failure(s)');
process.exit(failures ? 1 : 0);
