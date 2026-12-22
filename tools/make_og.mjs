// 홈 공유 그림 assets/og/series.png(1200×630) = 홈 첫 화면 캡처. 게임이 늘거나 문 그림이 바뀌면 다시.
//   python3 -m http.server 8791   (사이트 폴더에서)  →  node tools/make_og.mjs   (Node 22+, Chrome. 경로는 CHROME 환경 변수로 바꿈)
import {spawn} from 'node:child_process';
import {mkdtempSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';

const chrome = spawn(process.env.CHROME || 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--remote-debugging-port=0', '--user-data-dir=' + mkdtempSync(join(tmpdir(), 'og-')), 'about:blank'],
  {stdio: ['ignore', 'ignore', 'pipe']});
setTimeout(() => { console.error('시간 초과'); chrome.kill(); process.exit(1); }, 40000);
const url = await new Promise(r => { let b = ''; chrome.stderr.on('data', d => { b += d; const m = b.match(/ws:\/\/\S+/); if (m) r(m[0]); }); });
const ws = new WebSocket(url);
await new Promise(r => { ws.onopen = r; });
let id = 0, session, loaded;
const wait = new Map(), load = new Promise(r => { loaded = r; });
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) wait.get(d.id)(d.result); else if (d.method === 'Page.loadEventFired') loaded(); };
const send = (method, params = {}) => new Promise(r => { wait.set(++id, r); ws.send(JSON.stringify({id, method, params, sessionId: session})); });
const {targetId} = await send('Target.createTarget', {url: 'about:blank'});
session = (await send('Target.attachToTarget', {targetId, flatten: true})).sessionId;
await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', {width: 1200, height: 630, deviceScaleFactor: 1, mobile: false});
await send('Emulation.setEmulatedMedia', {features: [{name: 'prefers-reduced-motion', value: 'reduce'}]});
await send('Page.navigate', {url: 'http://127.0.0.1:8791/'});
await load;
const css = '.top,.hero~*,.foot,.hero-text p,.skip{display:none!important}.hero{padding-top:44px!important}.hero-text{display:block!important;text-align:center}'
  + '.hero h1{font-size:68px!important;white-space:nowrap}.doors{height:410px!important;margin-top:34px!important}';
await send('Runtime.evaluate', {awaitPromise: true, expression: `(async()=>{const s=document.createElement('style');s.textContent=${JSON.stringify(css)};document.head.append(s);`
  + `await document.fonts.ready;await new Promise(r=>setTimeout(r,300))})()`});
writeFileSync('assets/og/series.png', Buffer.from((await send('Page.captureScreenshot', {format: 'png'})).data, 'base64'));
await send('Browser.close');
process.exit(0);
