// Renders src/index.html frame-by-frame and pipes JPEG frames into ffmpeg.
// Usage: node scripts/render.js [out.mp4] [--frames 0,90,300 for stills]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const FPS = 30, DURATION = +(process.env.DURATION || 30), PAGE = process.env.PAGE || 'index.html';
const out = process.argv[2] || 'out/video_silent.mp4';
const stillsArg = process.argv.indexOf('--stills');
(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.resolve(__dirname, '../src/' + PAGE));
  await page.evaluate(() => window.ready);
  if (stillsArg > 0) {
    for (const s of process.argv[stillsArg + 1].split(',')) {
      const f = Math.round(parseFloat(s) * FPS);
      await page.evaluate(([f, fps]) => window.renderFrame(f, fps), [f, FPS]);
      await page.screenshot({ path: `out/still_${s}.jpg`, type: 'jpeg', quality: 80 });
    }
    return browser.close();
  }
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = FPS * DURATION;
  for (let f = 0; f < total; f++) {
    await page.evaluate(([f, fps]) => window.renderFrame(f, fps), [f, FPS]);
    const buf = await page.screenshot({ type: 'jpeg', quality: 95 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 150 === 0) console.log(`frame ${f}/${total}`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  await browser.close();
})();
