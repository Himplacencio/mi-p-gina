// Dibuja el anuncio de PlanckOS (1080×1920, 60 cuadros por segundo) con las escenas de anuncio.html.
//   node anuncio.js boceto <equipos> <carpeta> t1,t2,…      unas fotos sueltas, para revisar
//   node anuncio.js video <equipos> <salida.mp4>             PARTE=k/n dibuja solo un pedazo, para repartir el trabajo. BORRADOR=1: 30 cuadros y menos estela
// <equipos> es la carpeta con lo que dibujó equipos.py, las capturas del escritorio y el logo (ver README.md).
const { chromium } = require('playwright'), { spawn } = require('child_process'), fs = require('fs'), path = require('path');
const [modo, equipos, a1, a2] = process.argv.slice(2), W = 1080, H = 1920, BOR = !!process.env.BORRADOR, FPS = BOR ? 30 : 60, SUB = 24, DUR = 15.6, OBTURA = BOR ? .8 : 1.25;
// Cada cuadro junta varios momentos: así lo rápido deja estela y no se ve doble. En lo más rápido son 24 distintos; en lo normal, 12; casi quieto, 3.
const VUELA = [[0, .2], [1.46, 1.67], [1.94, 2.06], [2.29, 2.44], [4.29, 4.62], [6.0, 6.34], [6.88, 7.02], [7.69, 7.93], [8.48, 8.74], [10.81, 11.04], [11.58, 11.78], [13.7, 13.98]];
const RAPIDO = [[0, 1.3], [1.42, 2.62], [3.0, 3.35], [3.4, 3.75], [3.76, 5.5], [5.5, 6.75], [6.86, 8.02], [8.12, 9.05], [9.22, 9.46], [10.0, 10.36], [10.7, 11.3], [11.55, 12.05], [12.26, 13.1], [13.1, 14.25]];
const cuantos = t => { const en = L => L.some(([a, z]) => t >= a - .03 && t <= z); return (en(VUELA) ? 24 : en(RAPIDO) ? 12 : 3) / (BOR ? 3 : 1); };
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const g = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 }); g.on('pageerror', e => { console.error('ERROR', e.message); process.exit(1); });
  await g.goto('file://' + path.join(__dirname, 'anuncio.html') + '?a=' + encodeURIComponent(path.resolve(equipos))); await g.evaluate(async () => { await Promise.all(['500', '600', '700'].map(p => document.fonts.load(p + ' 80px "Inter Display"'))); await arma(); });
  const c = await g.context().newCDPSession(g), foto = async (t, q) => { await g.evaluate(t => { pinta(t); return new Promise(r => requestAnimationFrame(() => r())); }, t); return Buffer.from((await c.send('Page.captureScreenshot', { format: 'jpeg', quality: q, optimizeForSpeed: true })).data, 'base64'); };
  if (modo === 'boceto') { fs.mkdirSync(a1, { recursive: true }); for (const t of a2.split(',').map(Number)) fs.writeFileSync(path.join(a1, t.toFixed(3).padStart(6, '0') + '.jpg'), await foto(t, 88)); await b.close(); return; }
  const [k, n] = (process.env.PARTE || '0/1').split('/').map(Number), tot = Math.round(DUR * FPS), i0 = Math.floor(tot * k / n), i1 = Math.floor(tot * (k + 1) / n);
  // de a 4 y después de a 6 (= 24), que es mucho más rápido que todos de una vez. tmix corta los decimales (de ahí el empujón de medio nivel)
  // y scale redondea mal si no se le pide exactitud: sin las dos cosas, el gris del fondo sale verdoso
  const junta = n => `tmix=frames=${n}:scale=${1.00207 / n},select='not(mod(n-${n - 1}\\,${n}))'`;
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', '' + FPS * SUB, '-i', '-', '-vf', `${junta(4)},${junta(6)},setpts=N/${FPS}/TB,scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp+lanczos,format=yuv420p`, '-r', '' + FPS, '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', a1], { stdio: ['pipe', 'inherit', 'inherit'] });
  const fin = new Promise(r => ff.on('close', r)), manda = f => ff.stdin.write(f) || new Promise(r => ff.stdin.once('drain', r));
  for (let i = i0; i < i1; i++) {
    const t = i / FPS, m = cuantos(t); let f;
    for (let s = 0; s < SUB; s++) { if (s % (SUB / m) === 0) f = await foto(t + s / SUB * OBTURA / FPS, 95); await manda(f); }
    if (!(i % 30)) console.log(i - i0, 'de', i1 - i0);
  }
  ff.stdin.end(); await fin; await b.close();
})();
