import { chromium } from 'playwright-core';
const [, , out, ...views] = process.argv;
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: 900, height: 1100 } });
p.on('console', m => console.log('console:', m.text())); p.on('pageerror', e => console.log('err:', e.message));
for (const v of views) {
  const [view, extra] = v.split('?');
  await p.goto(`http://127.0.0.1:8765/suit.html?view=${view}&${extra || ''}`); await p.waitForFunction('window.DONE === true', null, { timeout: 120000 });
  await p.locator('canvas').screenshot({ path: `${out}/r3d_${view}${extra ? '_' + extra.replace(/[^a-z0-9]/gi, '') : ''}.png`, omitBackground: true });
  console.log('ok', v);
}
await b.close();
