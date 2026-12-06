// Renders the combined "The Return + Walks a Thin Line" video frames.
// Usage: node render_full.cjs <frames_dir>   (then encode with ffmpeg + audio/full/soundtrack.wav)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const FPS = 30, out = process.argv[2];
const RT = 'index.html', TL = 'thin-line.html';
// [page, source start, source end, length in the final video]
const SEGMENTS = [
  [TL, 0, 7, 7],          // retro pixel intro
  [RT, 0, 5.2, 5.2],      // THE RETURN title, sunset fairway
  [RT, 5.2, 11.2, 8],     // layoff timeline
  [RT, 11.2, 16.7, 5.5],  // Albany Golf Club card
  [RT, 16.7, 23.2, 7.2],  // 361-yard drive
  [TL, 7, 12, 5],         // WALKS A THIN LINE title
  [TL, 12, 20.5, 8.5],    // comeback vs struggle
  [TL, 20.5, 28.5, 8],    // 77 / 75 / 73
  [TL, 28.5, 33.5, 5],    // putting
  [TL, 33.5, 53, 19.5],   // leaderboard
  [TL, 53, 58, 5],        // quote
  [TL, 58, 65, 7],        // finale
];
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const pages = {};
  for (const f of [RT, TL]) {
    const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
    await p.addInitScript(() => { window.__CAPTURE__ = true; });
    await p.goto('file://' + path.resolve(__dirname, f));
    pages[f] = p;
  }
  let n = 0;
  for (const [f, s0, s1, len] of SEGMENTS) {
    const frames = Math.round(len * FPS);
    for (let i = 0; i < frames; i++) {
      const t = s0 + (s1 - s0) * (i / frames);
      await pages[f].evaluate(t => render(t), t);
      fs.writeFileSync(path.join(out, `f${String(n++).padStart(5, '0')}.png`),
        await pages[f].locator('canvas').screenshot({ type: 'png' }));
    }
  }
  await b.close();
  console.log('frames', n, (n / FPS).toFixed(2) + 's');
})();
