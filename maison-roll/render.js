// Rendu de la vidéo : node render.js [échelle] [sortie.mp4]
//   échelle 1 → 1080x1920 (Full HD), 2 → 2160x3840 (4K UHD vertical)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const SCALE = +(process.argv[2] || 1), OUT = process.argv[3] || 'maison-roll.mp4', FPS = 30, DUR = 15;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.error('ERR', e.message));
  await p.goto('file://' + path.resolve(__dirname, 'animation.html') + `?render&s=${SCALE}`);
  await p.evaluate(() => window.__ready);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-i', path.resolve(__dirname, 'soundtrack.wav'),
    '-c:v', 'libx264', '-preset', 'slow', '-crf', SCALE > 1 ? '18' : '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', OUT], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = FPS * DUR;
  for (let i = 0; i < total; i++) {
    const data = await p.evaluate(t => { renderFrame(t); return document.getElementById('c').toDataURL('image/jpeg', 0.96); }, i / FPS);
    if (!ff.stdin.write(Buffer.from(data.slice(data.indexOf(',') + 1), 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 60 === 0) console.log(`frame ${i}/${total}`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close();
  console.log('OK →', OUT);
})();
