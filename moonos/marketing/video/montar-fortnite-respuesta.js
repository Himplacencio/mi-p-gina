// Video vertical «Fortnite en MoonOS: Epic respondió» (TikTok, 1080×1920, 20,5 s), sin voz y en tono sincero.
//
// Sigue al video «la prueba en un PC real» (montar-fortnite-pc-real.js), que terminaba con «Solo falta que Epic Games
// lo apruebe». Epic respondió (correo de diciembre de 2026, traducido por Gmail): EACv2 sigue en desarrollo y por ahora
// solo revisan y aceptan distribuciones grandes; más adelante quieren permitir también las más pequeñas.
// No es un «no» para siempre, y así se cuenta. Mientras tanto, Fortnite se puede jugar en la nube desde el navegador.
//
// Fotos (no van en el repositorio): correo.jpg (la captura del correo con el logo, los nombres y el correo del dueño
// TAPADOS) y terminal.jpg (un cuadro del video anterior con los resultados reales de la Terminal).
// Sin logos ni música de Fortnite o Epic. Sin sonido: el sonido se elige al subirlo a TikTok, o se pasa con --sonido.
//
// Uso: node montar-fortnite-respuesta.js <carpeta-fotos> <salida.mp4> [--sonido archivo]
//      node montar-fortnite-respuesta.js --bocetos <carpeta-fotos> <carpeta> [t1,t2,…]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

let args = process.argv.slice(2);
let SONIDO = null;
const iS = args.indexOf('--sonido');
if (iS >= 0) { SONIDO = args[iS + 1]; args.splice(iS, 2); }
const BOCETOS = args[0] === '--bocetos';
const [FOTOS, SALIDA] = BOCETOS ? [args[1], args[2]] : args;
if (!SALIDA) { console.error('Uso: node montar-fortnite-respuesta.js <carpeta-fotos> <salida.mp4> [--sonido archivo]'); process.exit(2); }
const foto = f => 'data:image/jpeg;base64,' + fs.readFileSync(path.join(FOTOS, f)).toString('base64');
const W = 1080, H = 1920, FPS = +(process.env.FPS || 30), DUR = 20.5;
// Segundos de cada escena
const E = { logrado: 2.8, escribimos: 6.0, correo: 7.2, zoom: 9.0, marca1: 9.3, marca2: 10.7, significa: 12.0, nube: 15.4, fin: 18.0 };
const LUNA = `<svg viewBox="0 0 100 100"><defs><mask id="lu"><rect width="100" height="100" fill="#fff"/><circle cx="64" cy="38" r="36" fill="#000"/></mask></defs><circle cx="50" cy="50" r="40" fill="#fff" mask="url(#lu)"/></svg>`;

const HTML = `<!doctype html><html><head><meta charset="utf-8"><style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: ${W}px; height: ${H}px; overflow: hidden; background: #050608; font-family: 'Inter', sans-serif; color: #fff; }
.capa { position: absolute; inset: 0; visibility: hidden; overflow: hidden; }
.azul { color: #2f8cff; } .verde { color: #3ddc84; } .gris { color: #8a90a0; }
.t { position: absolute; left: 70px; right: 70px; text-align: center; font-weight: 800; letter-spacing: -2px; line-height: 1.02; }
.t span { display: inline-block; margin: 0 6px; }
.nota { position: absolute; left: 80px; right: 80px; text-align: center; font-size: 30px; font-weight: 500; color: #8a90a0; line-height: 1.35; }
/* A */
#sobreA { top: 720px; font-size: 44px; font-weight: 700; letter-spacing: 0; color: #8a90a0; }
#tituloA { top: 790px; font-size: 150px; }
/* B */
#tituloB { top: 210px; font-size: 84px; }
#term { position: absolute; left: 0; top: 360px; width: 1080px; height: 960px; background: url(${foto('terminal.jpg')}) 0 -330px / 1080px auto no-repeat; }
#notaB { top: 1460px; }
/* C */
#tituloC { top: 800px; font-size: 104px; }
#marco { position: absolute; left: 60px; top: 300px; width: 960px; height: 1300px; border-radius: 40px; overflow: hidden;
  box-shadow: 0 0 0 2px rgba(47,140,255,.5), 0 40px 120px rgba(47,140,255,.25); background: #121318; }
#correo { position: absolute; left: 0; top: 0; width: 960px; transform-origin: 0 0; }
#correo img { width: 960px; display: block; }
.marca { position: absolute; border-radius: 10px; background: rgba(47,140,255,.28); box-shadow: inset 0 -6px 0 #2f8cff; transform-origin: 0 50%; }
#tituloCorreo { top: 150px; font-size: 64px; }
#notaC { top: 1650px; }
/* D */
#tituloD { top: 470px; font-size: 104px; }
.linea { position: absolute; left: 80px; right: 80px; text-align: center; font-size: 66px; font-weight: 700; letter-spacing: -1px; line-height: 1.12; }
/* E */
#tituloE { top: 500px; font-size: 104px; }
#textoE { top: 680px; }
.pastilla { position: absolute; left: 50%; padding: 26px 54px; border-radius: 60px; font-size: 56px; font-weight: 800; white-space: nowrap;
  background: #111521; box-shadow: 0 0 0 2px rgba(47,140,255,.7), 0 0 60px rgba(47,140,255,.35); transform: translateX(-50%); }
#notaE { top: 1300px; }
/* F */
#seguimos { top: 640px; font-size: 130px; }
#marca { position: absolute; left: 50%; top: 940px; display: flex; align-items: center; gap: 26px; transform: translateX(-50%); }
#marca svg { width: 130px; height: 130px; } #marca b { font-size: 130px; font-weight: 800; letter-spacing: -5px; }
#web { top: 1120px; font-size: 40px; font-weight: 600; color: #9aa3b8; }
</style></head><body>
<div class="capa" id="A"><div class="t" id="sobreA">Fortnite en MoonOS</div>
  <div class="t" id="tituloA"><span>EPIC</span> <span class="azul">RESPONDIÓ.</span></div></div>
<div class="capa" id="B"><div class="t" id="tituloB">Lo que <span class="verde">ya logramos</span></div><div id="term"></div>
  <div class="nota" id="notaB">Probado en un PC real con Secure Boot, el 11 de diciembre</div></div>
<div class="capa" id="C1"><div class="t" id="tituloC"><span>Le</span> <span>escribimos</span> <span>a</span> <span class="azul">Epic</span> <span class="azul">Games.</span></div></div>
<div class="capa" id="C2"><div class="t" id="tituloCorreo">Su respuesta:</div>
  <div id="marco"><div id="correo"><img src="${foto('correo.jpg')}"><div class="marca" id="m1a"></div><div class="marca" id="m1b"></div><div class="marca" id="m2"></div></div></div>
  <div class="nota" id="notaC">Correo real, traducido por Gmail.<br>Tapamos los nombres y el correo.</div></div>
<div class="capa" id="D"><div class="t" id="tituloD">¿Qué significa?</div>
  <div class="linea" id="l1" style="top:700px">Por ahora, Epic solo acepta<br>distros grandes.</div>
  <div class="linea" id="l2" style="top:920px">MoonOS todavía es chica.</div>
  <div class="linea azul" id="l3" style="top:1080px">No es un «no» para siempre.</div></div>
<div class="capa" id="Ev"><div class="t" id="tituloE">Mientras tanto</div>
  <div class="linea" id="textoE">Fortnite se puede jugar<br>en la nube, desde el navegador:</div>
  <div class="pastilla" id="p1" style="top:950px">Xbox Cloud Gaming</div>
  <div class="pastilla" id="p2" style="top:1110px">GeForce NOW</div>
  <div class="nota" id="notaE">Necesitas buena conexión a internet.</div></div>
<div class="capa" id="F"><div class="t" id="seguimos">Seguimos.</div>
  <div id="marca">${LUNA}<b>MoonOS</b></div><div class="t" id="web">moonoslinux.com · Discord</div></div>
<script>
const W = ${W}, H = ${H}, E = ${JSON.stringify(E)}, DUR = ${DUR};
const $ = id => document.getElementById(id);
const cl = x => Math.max(0, Math.min(1, x));
const pr = (t, a, b) => cl((t - a) / (b - a));
const suave = x => x * x * (3 - 2 * x);
const sale = x => 1 - Math.pow(1 - x, 3);
const rebote = x => { const c = 1.7; return x <= 0 ? 0 : 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const ver = (id, a, b, t) => { $(id).style.visibility = t >= a && t < b ? 'visible' : 'hidden'; return t >= a && t < b; };
const poner = (el, op, tr, blur) => { el.style.opacity = op; if (tr !== null) el.style.transform = tr; el.style.filter = blur ? 'blur(' + blur + 'px)' : ''; };
const sube = (el, t, t0, d) => { const p = sale(pr(t, t0, t0 + (d || .4))); poner(el, p, 'translateY(' + 50 * (1 - p) + 'px)', 8 * (1 - p)); };
const palabras = (id, t, t0, paso) => [...$(id).children].forEach((s, i) => {
  const p = rebote(pr(t, t0 + i * paso, t0 + i * paso + .45)); poner(s, cl(p * 2), 'scale(' + Math.max(0, p) + ')', 0); });
// la «marca» que resalta una frase del correo (en píxeles de la imagen a 960 de ancho)
const k = 960 / 1080;
const MARCAS = { m1a: [556, 875, 392, 52], m1b: [62, 920, 530, 52], m2: [62, 1052, 860, 52] };
for (const [id, [x, y, w, h]] of Object.entries(MARCAS))
  Object.assign($(id).style, { left: x * k + 'px', top: y * k + 'px', width: w * k + 'px', height: h * k + 'px' });

function pintar(t) {
  if (ver('A', 0, E.logrado, t)) {
    sube($('sobreA'), t, .1);
    palabras('tituloA', t, .35, .35);
    const s = pr(t, E.logrado - .3, E.logrado); $('A').style.opacity = 1 - s;
  }
  if (ver('B', E.logrado, E.escribimos, t)) {
    sube($('tituloB'), t, E.logrado + .05);
    const p = pr(t, E.logrado, E.escribimos);
    poner($('term'), sale(pr(t, E.logrado + .15, E.logrado + .6)), 'scale(' + (.96 + .06 * p) + ')', 0);
    sube($('notaB'), t, E.logrado + .8);
    $('B').style.opacity = 1 - pr(t, E.escribimos - .3, E.escribimos);
  }
  if (ver('C1', E.escribimos, E.correo, t)) {
    palabras('tituloC', t, E.escribimos + .05, .13);
    $('C1').style.opacity = 1 - pr(t, E.correo - .25, E.correo);
  }
  if (ver('C2', E.correo, E.significa, t)) {
    sube($('tituloCorreo'), t, E.correo + .05);
    const ent = sale(pr(t, E.correo, E.correo + .6));
    poner($('marco'), ent, 'translateY(' + 300 * (1 - ent) + 'px) perspective(1600px) rotateX(' + 14 * (1 - ent) + 'deg)', 0);
    // acercamiento al texto del correo
    const z = suave(pr(t, E.zoom, E.zoom + .7)), lento = pr(t, E.zoom, E.significa);
    const esc = 1 + .08 * z + .03 * lento;
    $('correo').style.transform = 'translate(' + (-40 * z) + 'px,' + (-(720 * k) * esc * z + 60 * z) + 'px) scale(' + esc + ')';
    [['m1a', E.marca1], ['m1b', E.marca1 + .35], ['m2', E.marca2]].forEach(([id, t0]) => {
      const p = sale(pr(t, t0, t0 + .4)); $(id).style.transform = 'scaleX(' + p + ')'; $(id).style.opacity = p ? 1 : 0;
    });
    sube($('notaC'), t, E.correo + .7);
    $('C2').style.opacity = 1 - pr(t, E.significa - .3, E.significa);
  }
  if (ver('D', E.significa, E.nube, t)) {
    sube($('tituloD'), t, E.significa + .05);
    sube($('l1'), t, E.significa + .6); sube($('l2'), t, E.significa + 1.4); sube($('l3'), t, E.significa + 2.1);
    $('D').style.opacity = 1 - pr(t, E.nube - .3, E.nube);
  }
  if (ver('Ev', E.nube, E.fin, t)) {
    sube($('tituloE'), t, E.nube + .05); sube($('textoE'), t, E.nube + .4);
    [['p1', E.nube + .9], ['p2', E.nube + 1.15]].forEach(([id, t0]) => {
      const p = rebote(pr(t, t0, t0 + .45)); poner($(id), cl(p * 2), 'translateX(-50%) scale(' + Math.max(0, p) + ')', 0); });
    sube($('notaE'), t, E.nube + 1.5);
    $('Ev').style.opacity = 1 - pr(t, E.fin - .3, E.fin);
  }
  if (ver('F', E.fin, DUR + 1, t)) {
    sube($('seguimos'), t, E.fin + .05);
    const p = rebote(pr(t, E.fin + .5, E.fin + .95)); poner($('marca'), cl(p * 2), 'translateX(-50%) scale(' + Math.max(0, p) + ')', 0);
    sube($('web'), t, E.fin + 1.0);
  }
  document.body.style.filter = t > DUR - .4 ? 'brightness(' + (1 - pr(t, DUR - .4, DUR)) + ')' : '';
}
</script></body></html>`;

(async () => {
  const navegador = await chromium.launch();
  const pag = await navegador.newPage({ viewport: { width: W, height: H } });
  pag.on('pageerror', e => console.error('Error en la página:', e.message));
  await pag.setContent(HTML, { waitUntil: 'load' });
  await pag.evaluate(() => document.fonts.ready);
  if (BOCETOS) {
    fs.mkdirSync(SALIDA, { recursive: true });
    for (const t of (args[3] || '1.5,4.5,6.6,8.2,10.0,11.6,14.5,17.4,19.6').split(',').map(Number)) {
      await pag.evaluate(t => pintar(t), t);
      await pag.screenshot({ path: path.join(SALIDA, 'boceto-' + t.toFixed(2).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 85 });
    }
    await navegador.close(); return;
  }
  const sonido = SONIDO ? ['-i', SONIDO] : ['-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo'];
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', ...sonido,
    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-t', String(DUR), '-movflags', '+faststart', SALIDA], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = Math.round(DUR * FPS);
  for (let i = 0; i < total; i++) {
    await pag.evaluate(t => pintar(t), i / FPS);
    const cuadro = await pag.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(cuadro)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await navegador.close();
  console.log('Listo:', SALIDA);
})();
