const { chromium } = require('playwright');
(async () => {
  const views = process.argv.slice(2); const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--enable-webgl'] });
  for (const spec of views) {
    const [view, w, h, dpr] = spec.split(':'); const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +dpr });
    p.on('console', m => { if (m.type() === 'error') console.log('console error:', m.text()); }); p.on('pageerror', e => console.log('page error:', e.message));
    await p.goto(`http://127.0.0.1:8766/index.html?view=${view}`);
    await p.waitForFunction('window.__done === true', null, { timeout: 180000 });
    await p.screenshot({ path: `revC_${view}.png` }); await p.close(); console.log('rendered', view);
  }
  await b.close();
})();
