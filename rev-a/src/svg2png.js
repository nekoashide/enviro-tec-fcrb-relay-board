const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const b = await chromium.launch();
  for (const side of ['top', 'bottom']) {
    const svg = fs.readFileSync(`out/gerber_${side}.svg`, 'utf8');
    const p = await b.newPage({ viewport: { width: 1180, height: 1180 }, deviceScaleFactor: 1 });
    await p.setContent(`<html><body style="margin:0;background:#fff"><div style="width:1180px;height:1180px;display:flex;align-items:center;justify-content:center">${svg.replace('<svg', '<svg style="width:1160px;height:1160px"')}</div></body></html>`);
    await p.screenshot({ path: `out/render_${side}_from_gerbers.png` });
    await p.close();
  }
  await b.close();
})();
