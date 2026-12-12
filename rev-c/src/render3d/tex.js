const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const S = JSON.parse(fs.readFileSync('scene.json')); const [x0, y0, w, h] = S.vb; const k = 20;
  const svg = fs.readFileSync('board_top.svg', 'utf8');
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: Math.round(w * k), height: Math.round(h * k) }, deviceScaleFactor: 1 });
  await p.setContent(`<html><body style="margin:0;background:#000">${svg.replace('<svg', `<svg style="width:${Math.round(w * k)}px;height:${Math.round(h * k)}px;display:block" preserveAspectRatio="none"`)}</body></html>`);
  await p.screenshot({ path: 'board_top.png' }); await b.close(); console.log('texture', Math.round(w * k), Math.round(h * k));
})();
