// Exports the logo as PNGs (1080x1080 crops) into out/logo/
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  fs.mkdirSync('out/logo', { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.resolve(__dirname, '../src/index.html')); await p.evaluate(() => window.ready);
  for (const m of ['light', 'dark', 'transparent-light', 'transparent-dark']) {
    await p.evaluate(m => window.renderLogo(m), m);
    await p.screenshot({ path: `out/logo/rashfa_logo_${m}.png`, omitBackground: m.startsWith('transparent'), clip: { x: 0, y: 420, width: 1080, height: 1080 } });
  }
  await b.close();
})();
