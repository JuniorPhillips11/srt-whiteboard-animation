const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [svg, png] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.setContent(`<html><body style="margin:0">${fs.readFileSync(svg,'utf8')}</body></html>`);
  await p.screenshot({ path: png, clip: { x: 0, y: 0, width: 1920, height: 1080 } }); await b.close();
})();
