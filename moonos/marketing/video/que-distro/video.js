// Arma la imagen del video (1920×1080, 30 cuadros por segundo) con las escenas de video.html.
//   node video.js fotos <escenas> <carpeta> t1,t2,…      unas fotos sueltas, para revisar
//   node video.js video <escenas> <salida.mp4>            PARTE=k/n dibuja solo un pedazo, para repartir el trabajo
// <escenas>: una carpeta por escena grabada, con sus cuadros en JPG (c00001.jpg…) y mouse.json (lo prepara preparar.sh)
const { chromium } = require('playwright'), { spawn } = require('child_process'), fs = require('fs'), path = require('path');
const [modo, esc, a1, a2] = process.argv.slice(2), FPS = 30, DUR = +(process.env.DUR || 414.4);
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }), g = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  g.on('pageerror', e => { console.error('ERROR', e.message); process.exit(1); });
  await g.goto('file://' + path.join(__dirname, 'video.html'));
  const clips = {}; for (const n of fs.readdirSync(esc)) { const d = path.join(esc, n); if (fs.statSync(d).isDirectory()) clips[n] = { n: fs.readdirSync(d).filter(f => f.endsWith('.jpg')).length, ...JSON.parse(fs.readFileSync(path.join(d, 'mouse.json'))), dir: 'file://' + path.resolve(d) }; }
  await g.evaluate(async c => { await Promise.all(['400', '500', '600', '700', '800'].map(p => document.fonts.load(p + ' 80px "Inter Display"'))); await arma(c); }, clips);
  const c = await g.context().newCDPSession(g), foto = async t => { await g.evaluate(t => pinta(t), t); return Buffer.from((await c.send('Page.captureScreenshot', { format: 'jpeg', quality: 94, optimizeForSpeed: true })).data, 'base64'); };
  if (modo === 'fotos') { fs.mkdirSync(a1, { recursive: true }); for (const t of a2.split(',').map(Number)) fs.writeFileSync(path.join(a1, t.toFixed(1).padStart(5, '0') + '.jpg'), await foto(t)); await b.close(); return; }
  const [k, n] = (process.env.PARTE || '0/1').split('/').map(Number), tot = Math.round(DUR * FPS), i0 = Math.floor(tot * k / n), i1 = Math.floor(tot * (k + 1) / n);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', '' + FPS, '-i', '-', '-vf', 'scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+lanczos,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-g', '60', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', a1], { stdio: ['pipe', 'inherit', 'inherit'] });
  const fin = new Promise(r => ff.on('close', r));
  for (let i = i0; i < i1; i++) { ff.stdin.write(await foto(i / FPS)) || await new Promise(r => ff.stdin.once('drain', r)); if (!((i - i0) % 150)) console.log(i - i0, 'de', i1 - i0); }
  ff.stdin.end(); await fin; await b.close(); console.log('listo');
})();
