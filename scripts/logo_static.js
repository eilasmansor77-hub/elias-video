// Exports static logo PNGs (1080x1080) to out/logo2/
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  fs.mkdirSync('out/logo2', { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.resolve(__dirname, '../src/logo.html')); await p.evaluate(() => window.ready);
  for (const m of ['dark', 'light', 'transparent-dark', 'transparent-light', 'icon-dark', 'icon-light']) {
    await p.evaluate(m => window.renderStatic(m), m);
    await p.screenshot({ path: `out/logo2/rashfa_${m}.png`, omitBackground: m.includes('transparent'), clip: { x: 0, y: Math.round(1920 * .46) - 540 + (m.startsWith('icon') ? 0 : 60), width: 1080, height: 1080 } });
  }
  await b.close();
})();
