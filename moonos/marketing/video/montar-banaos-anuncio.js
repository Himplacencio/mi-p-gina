// Video vertical de presentación de BanaOS (TikTok, 1080×1920, 17 s), sin voz.
//
// Pedido del dueño (12 de diciembre de 2026): rehacer con el estilo de nuestros videos la presentación que subió
// BanaOS (otra distro, de un desarrollador joven), para regalársela y que la suba con más calidad. Se mantienen
// sus frases y sus colores (amarillo banana sobre noche); el dibujo, la animación y el sonido son nuevos.
// No se pone la edad del desarrollador (es menor de edad): solo «un joven desarrollador de Argentina».
//
// Uso: node montar-banaos-anuncio.js <sonido.wav> <salida.mp4>
//      node montar-banaos-anuncio.js --bocetos <carpeta> [t1,t2,…]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const BOCETOS = args[0] === '--bocetos';
const [AUDIO, SALIDA] = BOCETOS ? [null, args[1]] : args;
if (!SALIDA) { console.error('Uso: node montar-banaos-anuncio.js <sonido.wav> <salida.mp4>\n     node montar-banaos-anuncio.js --bocetos <carpeta> [t1,t2,…]'); process.exit(2); }
const G = JSON.parse(fs.readFileSync(path.join(__dirname, 'banaos-anuncio-tiempos.json'), 'utf8'));
const W = 1080, H = 1920, FPS = +(process.env.FPS || 30), DUR = G.dur;

// La banana: una media luna con su tallo, dibujada aquí
const BANANA = `<svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bg1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFE680"/><stop offset=".55" stop-color="#FFC531"/><stop offset="1" stop-color="#F09A12"/></linearGradient>
    <linearGradient id="bg2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF4C2" stop-opacity=".9"/><stop offset="1" stop-color="#FFF4C2" stop-opacity="0"/></linearGradient>
  </defs>
  <path id="cuerpo" d="M40 58 C34 118 78 168 150 160 C170 158 178 150 176 142 C120 150 76 118 68 62 C66 50 44 46 40 58 Z" fill="url(#bg1)" stroke="#F7B21E" stroke-width="3" stroke-linejoin="round"/>
  <path d="M52 66 C52 110 86 144 140 150" fill="none" stroke="url(#bg2)" stroke-width="7" stroke-linecap="round"/>
  <path d="M42 56 C40 44 46 36 56 34 L60 44 C54 46 52 50 54 56 Z" fill="#6B4A12"/>
  <path d="M172 140 C180 140 184 146 180 150 L174 150 Z" fill="#6B4A12"/>
</svg>`;

const HTML = `<!doctype html><html><head><meta charset="utf-8"><style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: ${W}px; height: ${H}px; overflow: hidden; background: #07070C; font-family: 'Inter', sans-serif; color: #FFF8E6; }
#cielo { position: absolute; inset: 0; }
.centro { position: absolute; left: 50%; top: 50%; transform-origin: 50% 50%; }
.oro { background: linear-gradient(180deg, #FFE680, #FFB21E); -webkit-background-clip: text; background-clip: text; color: transparent; }
#banana { width: 460px; height: 460px; margin: -230px 0 0 -230px; filter: drop-shadow(0 30px 80px rgba(255,190,40,.45)); }
#banana svg { width: 100%; height: 100%; }
#marca { font-size: 190px; font-weight: 800; letter-spacing: -6px; white-space: nowrap; }
#marca span { display: inline-block; }
.sub { font-family: 'JetBrains Mono', monospace; font-size: 34px; letter-spacing: 8px; text-transform: uppercase; color: #E9D9A8; white-space: nowrap; }
/* escritorio */
#escritorio { width: 960px; height: 650px; margin: -325px 0 0 -480px; border-radius: 34px; overflow: hidden;
  background: linear-gradient(160deg, #1B1A2A, #0E0D16); border: 2px solid rgba(255,214,90,.25); box-shadow: 0 50px 140px rgba(0,0,0,.6), 0 0 80px rgba(255,190,40,.12); }
#escritorio .fondo { position: absolute; inset: 0; background: radial-gradient(circle at 70% 30%, var(--acento, #FFC531) 0%, transparent 55%); opacity: .35; }
#ventana { position: absolute; left: 80px; top: 70px; width: 520px; height: 330px; border-radius: 22px; background: rgba(255,255,255,.08);
  border: 1px solid rgba(255,255,255,.14); backdrop-filter: blur(20px); }
#ventana .titulo { height: 54px; display: flex; align-items: center; gap: 12px; padding: 0 20px; border-bottom: 1px solid rgba(255,255,255,.08); }
#ventana .titulo i { width: 16px; height: 16px; border-radius: 50%; background: rgba(255,255,255,.3); }
#ventana .titulo b { margin-left: 14px; font-size: 22px; font-weight: 600; color: #F5EBCB; }
#ventana .linea { height: 20px; border-radius: 10px; background: rgba(255,255,255,.12); margin: 26px 24px 0; }
#dock { position: absolute; left: 50%; bottom: 34px; transform: translateX(-50%); display: flex; gap: 22px; padding: 18px 26px; border-radius: 30px;
  background: rgba(255,255,255,.10); border: 1px solid rgba(255,255,255,.16); backdrop-filter: blur(20px); }
#dock div { width: 72px; height: 72px; border-radius: 20px; }
.palabra { position: absolute; left: 0; right: 0; text-align: center; font-size: 120px; font-weight: 800; letter-spacing: -3px; white-space: nowrap; }
#titArch { font-size: 62px; font-weight: 600; color: #E9D9A8; white-space: nowrap; }
#arch { font-size: 156px; font-weight: 800; letter-spacing: -4px; white-space: nowrap; }
#archSub { font-size: 44px; color: #CFC3A0; white-space: nowrap; }
#joven1 { font-size: 60px; font-weight: 600; color: #E9D9A8; white-space: nowrap; }
#joven2 { font-size: 136px; font-weight: 800; letter-spacing: -3px; white-space: nowrap; text-align: center; line-height: 1.02; }
#joven3 { font-size: 52px; color: #CFC3A0; white-space: nowrap; }
#prox { font-size: 112px; font-weight: 800; letter-spacing: 2px; white-space: nowrap; }
#lema { font-family: 'JetBrains Mono', monospace; font-size: 32px; letter-spacing: 6px; color: #E9D9A8; text-transform: uppercase; white-space: nowrap; }
</style></head><body>
<canvas id="cielo" width="${W}" height="${H}"></canvas>
<div class="centro" id="banana">${BANANA}</div>
<div class="centro" id="marca">${'BanaOS'.split('').map((c, i) => '<span' + (i >= 4 ? ' class="oro"' : '') + '>' + c + '</span>').join('')}</div>
<div class="centro sub" id="sub">Una nueva experiencia de escritorio</div>

<div class="centro" id="escritorio"><div class="fondo"></div>
  <div id="ventana"><div class="titulo"><i></i><i></i><i></i><b>BanaOS</b></div><div class="linea" style="width:70%"></div><div class="linea" style="width:52%"></div><div class="linea" style="width:62%"></div></div>
  <div id="dock">${['#FFC531', '#4C8DFF', '#C7C9D6', '#3DCB7A', '#FF6B5E'].map(c => '<div style="background:linear-gradient(160deg,' + c + 'cc,' + c + ')"></div>').join('')}</div>
</div>
<div class="palabra oro" id="p1">Rápido.</div><div class="palabra" id="p2">Ligero.</div><div class="palabra oro" id="p3">Personalizable.</div>

<div class="centro" id="titArch">Basado en</div><div class="centro" id="arch">Arch <span class="oro">Linux</span></div>
<div class="centro" id="archSub">Una base flexible para una distro propia</div>

<div class="centro" id="joven1">Creado por</div><div class="centro" id="joven2">un joven<br><span class="oro">desarrollador</span></div>
<div class="centro" id="joven3">desde Argentina</div>

<div class="centro oro" id="prox">PRÓXIMAMENTE</div>
<div class="centro" id="lema">El comienzo de algo nuevo</div>
<script>
const G = ${JSON.stringify(G)}, W = ${W}, H = ${H};
const $ = id => document.getElementById(id);
const cl = x => Math.max(0, Math.min(1, x));
const pr = (t, a, b) => cl((t - a) / (b - a));
const sale = p => 1 - Math.pow(1 - p, 3);
const suave = p => p * p * (3 - 2 * p);
const rebote = p => { const c = 1.7; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };
const mezcla = (a, b, p) => a + (b - a) * p;
const ventana = (t, a, b, ent, sal) => Math.min(pr(t, a, a + ent), 1 - pr(t, b - sal, b));
const C = 'translate(-50%,-50%) ';
function poner(el, op, tr, blur) { el.style.opacity = op; el.style.transform = tr || ''; el.style.filter = blur > .3 ? 'blur(' + blur.toFixed(1) + 'px)' : ''; el.style.visibility = op > .002 ? 'visible' : 'hidden'; }
function entra(el, t, a, b, dy, centro) {   // entra desde abajo con desenfoque y sale hacia arriba
  const e = sale(pr(t, a, a + .55)), s = suave(pr(t, b - .4, b));
  poner(el, e * (1 - s), (centro ? C : '') + 'translateY(' + ((dy || 0) + 50 * (1 - e) - 40 * s) + 'px)', 16 * (1 - e) + 14 * s);
}

// cielo: noche con estrellas y un brillo dorado que respira
const cx = $('cielo').getContext('2d');
const estrellas = Array.from({ length: 260 }, (_, i) => { const r = Math.sin(i * 12.9898) * 43758.5453; const f = r - Math.floor(r);
  const r2 = Math.sin(i * 78.233) * 12345.678; const g = r2 - Math.floor(r2); return [f * W, g * H, .6 + 2.2 * ((f * 7) % 1), (f * 13) % 1]; });
function cielo(t, brillo, y) {
  cx.fillStyle = '#07070C'; cx.fillRect(0, 0, W, H);
  const g = cx.createRadialGradient(W / 2, y, 0, W / 2, y, 900);
  g.addColorStop(0, 'rgba(255,190,40,' + (.30 * brillo) + ')'); g.addColorStop(.45, 'rgba(160,100,10,' + (.12 * brillo) + ')'); g.addColorStop(1, 'rgba(0,0,0,0)');
  cx.fillStyle = g; cx.fillRect(0, 0, W, H);
  for (const [x, yy, r, k] of estrellas) {
    const a = .25 + .55 * (.5 + .5 * Math.sin(t * (1 + k * 2) + k * 20));
    cx.fillStyle = 'rgba(255,240,200,' + a.toFixed(2) + ')';
    cx.beginPath(); cx.arc(x, (yy - t * 14 * (0.3 + k)) % H + (yy - t * 14 * (0.3 + k) < 0 ? H : 0), r * .6, 0, 7); cx.fill();
  }
}

function pintar(t) {
  cielo(t, .7 + .3 * Math.sin(t * 1.4) + .4 * pr(t, G.final, G.final + 1), H * .45);
  // 1) la banana aparece girando y rebotando; 2) sube y aparece «BanaOS»
  const b = rebote(pr(t, G.logo, G.logo + .9)), arriba = suave(pr(t, G.marca - .3, G.marca + .4)), fuera = suave(pr(t, G.escritorio - .5, G.escritorio));
  const bFin = rebote(pr(t, G.final, G.final + .8)), enFinal = t > G.final;
  if (!enFinal) poner($('banana'), cl(b) * (1 - fuera), C.replace('translate(-50%,-50%) ', '') + 'translateY(' + (-260 * arriba - 200 * fuera) + 'px) rotate(' + (-40 * (1 - cl(b)) + 6 * Math.sin(t * 2)) + 'deg) scale(' + Math.max(0, b) * (1 - .3 * arriba) + ')', 0);
  else poner($('banana'), cl(bFin), 'translateY(-330px) rotate(' + (-30 * (1 - cl(bFin)) + 5 * Math.sin(t * 2)) + 'deg) scale(' + Math.max(0, bFin) * .7 + ')', 0);
  [...$('marca').querySelectorAll('span')].forEach((s, i) => {
    const a = (enFinal ? G.final + .3 : G.marca) + i * .07, p = sale(pr(t, a, a + .5));
    poner(s, p, 'translateY(' + (-110 * (1 - p)) + 'px) rotate(' + (-12 * (1 - p)) + 'deg)', 12 * (1 - p));
  });
  const mOut = enFinal ? 0 : suave(pr(t, G.escritorio - .5, G.escritorio));
  $('marca').style.opacity = 1 - mOut; $('marca').style.transform = C + 'translateY(' + (enFinal ? -40 : 30) + 'px) scale(' + (1 - .1 * mOut) + ')';
  $('marca').style.visibility = (t > G.marca && t < G.escritorio) || t > G.final + .3 ? 'visible' : 'hidden';
  entra($('sub'), t, G.sub, G.escritorio, 170, true);
  // 3) escritorio de BanaOS en 3D; el dock salta; al decir «Personalizable» cambia el color
  const e = sale(pr(t, G.escritorio, G.escritorio + .8)), eOut = suave(pr(t, G.arch - .5, G.arch));
  poner($('escritorio'), e * (1 - eOut), 'translateY(' + (180 + 400 * (1 - e) - 200 * eOut) + 'px) perspective(1600px) rotateX(' + (28 * (1 - e) + 8) + 'deg) scale(' + (.92 + .08 * e) + ')', 10 * eOut);
  [...$('dock').children].forEach((d, i) => { const p = rebote(pr(t, G.escritorio + .5 + i * .08, G.escritorio + .9 + i * .08)); d.style.transform = 'scale(' + Math.max(0, p) + ') translateY(' + (-10 * Math.max(0, Math.sin((t - G.rapido) * 9 - i * .6)) * pr(t, G.rapido, G.rapido + .1) * (1 - pr(t, G.rapido + .6, G.rapido + .8))) + 'px)'; });
  const colores = ['#FFC531', '#4C8DFF', '#3DCB7A', '#FF6B5E', '#FFC531'];
  const k = pr(t, G.personal, G.personal + 1.2) * (colores.length - 1), i0 = Math.floor(Math.min(k, colores.length - 2));
  $('escritorio').style.setProperty('--acento', colores[t < G.personal ? 0 : Math.min(colores.length - 1, Math.round(k))]);
  const v = sale(pr(t, G.escritorio + .3, G.escritorio + .9));
  $('ventana').style.transform = 'translateY(' + (40 * (1 - v)) + 'px)'; $('ventana').style.opacity = v;
  [['p1', G.rapido], ['p2', G.ligero], ['p3', G.personal]].forEach(([id, a], j) => {
    const fin = j < 2 ? [G.ligero, G.personal][j] : G.arch - .3;
    const el = $(id); el.style.top = '420px';
    entra(el, t, a, fin, 0, false);
  });
  // 4) Basado en Arch Linux
  entra($('titArch'), t, G.arch, G.joven, -150, true);
  entra($('arch'), t, G.arch + .2, G.joven, -30, true);
  entra($('archSub'), t, G.arch + .5, G.joven, 90, true);
  // 5) Creado por un joven desarrollador desde Argentina
  entra($('joven1'), t, G.joven, G.final, -190, true);
  entra($('joven2'), t, G.joven + .2, G.final, -20, true);
  entra($('joven3'), t, G.joven + .6, G.final, 150, true);
  // 6) cierre: banana, BanaOS, PRÓXIMAMENTE con brillo y el lema
  const p = sale(pr(t, G.prox, G.prox + .6));
  poner($('prox'), p, C + 'translateY(' + (140 + 30 * (1 - p)) + 'px) scale(' + (1 + .03 * Math.sin(t * 3) * p) + ')', 12 * (1 - p));
  $('prox').style.textShadow = 'none';
  $('prox').style.filter = (p < 1 ? 'blur(' + (12 * (1 - p)).toFixed(1) + 'px) ' : '') + 'drop-shadow(0 0 ' + (20 + 14 * Math.sin(t * 3)).toFixed(0) + 'px rgba(255,190,40,.55))';
  const l = sale(pr(t, G.prox + .5, G.prox + 1.0));
  poner($('lema'), l, C + 'translateY(' + (240 + 20 * (1 - l)) + 'px)', 0);
  document.body.style.filter = t > G.dur - .5 ? 'brightness(' + (1 - pr(t, G.dur - .5, G.dur)) + ')' : '';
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
    for (const t of (args[2] || '0.8,1.6,3.0,4.0,5.3,6.0,6.9,8.0,9.8,11.9,13.6,15.5').split(',').map(Number)) {
      await pag.evaluate(t => pintar(t), t);
      await pag.screenshot({ path: path.join(SALIDA, 'boceto-' + String(t.toFixed(2)).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 85 });
    }
    await navegador.close(); return;
  }
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-i', AUDIO,
    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', SALIDA], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = Math.round(DUR * FPS);
  for (let i = 0; i < total; i++) {
    await pag.evaluate(t => pintar(t), i / FPS);
    const cuadro = await pag.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(cuadro)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise((r, j) => ff.on('close', c => (c === 0 ? r() : j(new Error('ffmpeg ' + c)))));
  await navegador.close();
  console.log('Listo:', SALIDA);
})();
