import { chromium } from 'playwright-core';
const [,, mode, w, h, out] = process.argv;
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', args: ['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: +w, height: +h } });
p.on('console', m => console.log('[c]', m.text())); p.on('pageerror', e => console.log('[err]', e.message));
await p.goto(`http://localhost:8765/index.html?mode=${mode}&w=${w}&h=${h}`);
await p.waitForFunction('window.DONE===true', null, { timeout: 180000 });
await (await p.$('canvas')).screenshot({ path: out });
await b.close();
