/* qa/ladrun.mjs — runs one expression against a page in headless chrome and prints the JSON it returns.
   Vendored because the ladder gate used to call a `ladrun.sh` that was never committed, so
   ladder_gate_test.py could not start from a clean clone.
   Usage: node qa/ladrun.mjs --url file:///path/index.html --exprfile /tmp/expr.js */
import fs from 'fs';
import { spawn } from 'child_process';
import path from 'path';

const A = process.argv.slice(2);
const arg = (k) => { const i = A.indexOf(k); return i >= 0 ? A[i + 1] : null; };
const URL_ = arg('--url');
const EXPRFILE = arg('--exprfile');
if (!URL_ || !EXPRFILE) { console.error('usage: node qa/ladrun.mjs --url <url> --exprfile <path>'); process.exit(2); }

function chromePath() {
  if (process.env.CHROME_BIN) return process.env.CHROME_BIN;
  const names = ['google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome'];
  for (const d of (process.env.PATH || '').split(path.delimiter).filter(Boolean))
    for (const n of names) { const p = path.join(d, n); try { fs.accessSync(p, fs.constants.X_OK); return p; } catch (e) { } }
  throw new Error('no chrome found: set CHROME_BIN or put google-chrome on PATH');
}

const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const PORT = 9500 + Math.floor(Math.random() * 300);
const proc = spawn(chromePath(), ['--headless=new', `--remote-debugging-port=${PORT}`, '--no-sandbox',
  '--disable-dev-shm-usage', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
  '--allow-file-access-from-files', '--mute-audio', '--hide-scrollbars', '--no-first-run',
  '--window-size=360,800', `--user-data-dir=/tmp/ladrun-${Date.now()}`, 'about:blank'], { stdio: 'ignore' });

let target = null;
for (let i = 0; i < 150; i++) {
  try { const l = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json(); target = l.find(t => t.type === 'page'); if (target) break; } catch (e) { }
  await sleep(100);
}
if (!target) { console.log('FAIL ladrun: chrome did not start'); process.exit(1); }

const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let id = 0; const pend = new Map(); const events = [];
ws.onmessage = (ev) => {
  const m = JSON.parse(ev.data);
  if (m.id && pend.has(m.id)) { const { res, rej } = pend.get(m.id); pend.delete(m.id); if (m.error) rej(new Error(m.error.message)); else res(m.result); }
  else if (m.method) events.push(m.method);
};
const send = (method, params = {}) => { const i = ++id; ws.send(JSON.stringify({ id: i, method, params })); return new Promise((res, rej) => pend.set(i, { res, rej })); };

try {
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 360, height: 800, deviceScaleFactor: 2, mobile: true });
  await send('Page.navigate', { url: URL_ });
  for (let i = 0; i < 600 && !events.includes('Page.loadEventFired'); i++) await sleep(100);
  // the page builds its world after load; wait until its API is actually there instead of guessing
  const ready = `!!(window.__api && window.__api.G)`;
  let ok = false;
  for (let i = 0; i < 200; i++) {
    try {
      const r = await send('Runtime.evaluate', { expression: ready, returnByValue: true });
      if (r.result && r.result.value) { ok = true; break; }
    } catch (e) { }
    await sleep(100);
  }
  if (!ok) { console.log('FAIL ladrun: the page never exposed window.__api'); process.exit(1); }
  await sleep(500);
  const expr = fs.readFileSync(EXPRFILE, 'utf8');
  const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true, userGesture: true });
  if (r.exceptionDetails) {
    const d = r.exceptionDetails.exception && r.exceptionDetails.exception.description;
    console.log('FAIL ladrun: ' + String(d || r.exceptionDetails.text).split('\n')[0]);
    process.exit(1);
  }
  const v = r.result ? r.result.value : null;
  // the gates' expressions return a JSON *string*; printing it through JSON.stringify would double-encode
  console.log(typeof v === 'string' ? v : JSON.stringify(v));
} finally {
  try { ws.close(); } catch (e) { }
  try { proc.kill('SIGKILL'); } catch (e) { }
}
