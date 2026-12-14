// Video vertical «Eclipse lee tus archivos» (TikTok, 1080×1920, 13,6 s), con la música del video de referencia.
//
// Pedido del dueño (14 de diciembre de 2026): un video de Eclipse como el de referencia que mandó (un anuncio de
// otra IA: el logo que se escribe en un fondo claro, partículas detrás del nombre, «Hola, ¿por dónde empezamos?»,
// la cajita donde se escribe, un archivo que se arrastra a «Subir documento», «Analizando…», el documento en 3D
// y el logo al final), con la misma música (TikTok la reconoce sola). Todo con la identidad de Eclipse: negro y
// dorado (su ícono es un eclipse con la corona dorada) y en español. Lo que se muestra existe: el botón 📎 de
// Eclipse lee PDF con cualquier IA, y fotos y videos con «Mi API».
//
// Uso: node montar-eclipse-adjuntar.js <icono-eclipse.png> <musica.wav|mp4> <salida.mp4>
//      node montar-eclipse-adjuntar.js <icono-eclipse.png> --bocetos <carpeta> [t1,t2,…]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const BOCETOS = args[1] === '--bocetos';
const [ICONO, AUDIO, SALIDA] = BOCETOS ? [args[0], null, args[2]] : args;
if (!SALIDA) { console.error('Uso: node montar-eclipse-adjuntar.js <icono.png> <musica> <salida.mp4> | <icono.png> --bocetos <carpeta> [t,…]'); process.exit(2); }
const W = 1080, H = 1920, FPS = +(process.env.FPS || 30), DUR = 13.6;
const ICO = 'data:image/png;base64,' + fs.readFileSync(ICONO).toString('base64');
// Momentos (s), calzados con los golpes de la música (medidos con el flujo espectral del audio)
const T = { estrella: 0.45, nombre: 0.9, oscuro: 1.95, hola: 3.95, caja: 4.9, escribe: 5.3, pastilla: 6.85, suelta: 7.92,
  analiza: 8.22, doc: 10.2, final: 11.89, letras: 12.2, lema: 12.95, fin: DUR };

const CLIP = '<path d="M21 11.5l-8.6 8.6a5.5 5.5 0 01-7.8-7.8l8.6-8.6a3.7 3.7 0 015.2 5.2l-8.6 8.6a1.8 1.8 0 01-2.6-2.6l7.9-7.9"/>';
const HTML = `<!doctype html><html><head><meta charset="utf-8"><style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html { background: #000; }
body { width: ${W}px; height: ${H}px; overflow: hidden; background: #08070b; font-family: 'Inter', sans-serif; color: #ece9f3; }
.esc { position: absolute; inset: 0; display: none; overflow: hidden; }
canvas { position: absolute; inset: 0; }
.cam { position: absolute; inset: 0; transform-origin: 50% 50%; }
.marca { position: absolute; left: 0; right: 0; top: 50%; display: flex; align-items: center; justify-content: center; gap: 30px;
  transform: translateY(-50%); white-space: nowrap; }
.marca .ico { position: relative; width: 130px; height: 130px; }
.marca .ico img { position: absolute; inset: 0; width: 100%; height: 100%; }
.rayos { position: absolute; left: 50%; top: 50%; width: 520px; height: 520px; margin: -260px 0 0 -260px; border-radius: 50%;
  background: repeating-conic-gradient(from 0deg, rgba(255,214,150,.0) 0deg, rgba(255,214,150,.55) 2deg, rgba(255,214,150,0) 7deg, rgba(255,214,150,0) 30deg);
  -webkit-mask: radial-gradient(circle, transparent 18%, #000 24%, rgba(0,0,0,.5) 45%, transparent 70%); mix-blend-mode: screen; }
.nom { font-size: 118px; font-weight: 500; letter-spacing: -3px; display: flex; }
.nom span { display: inline-block; }
#claro { background: radial-gradient(ellipse at 50% 50%, #fffaf2 0%, #f4efe7 50%, #e6e2ec 100%); }
#claro .nom { color: #1b1722; }
#oscuro, #chat, #doc, #fin { background: radial-gradient(ellipse at 50% 55%, #1e1810 0%, #0d0c12 55%, #060509 100%); }
.halo { position: absolute; border-radius: 50%; pointer-events: none; }
/* chat */
#mundo { position: absolute; inset: 0; transform-style: preserve-3d; }
#saludo { position: absolute; left: 90px; right: 90px; transform-origin: 0 0; }
#saludo .chico { display: flex; align-items: center; gap: 16px; font-size: 46px; color: #c9c3d6; }
#saludo .chico img { width: 56px; height: 56px; }
#saludo .grande { font-size: 92px; font-weight: 600; letter-spacing: -2.5px; margin-top: 14px; line-height: 1.08; }
#saludo .grande span { display: inline-block; margin-right: 22px; }
#cajaMarco { position: absolute; left: 86px; right: 86px; height: 238px; border-radius: 50px; padding: 4px; overflow: hidden; }
#cajaMarco::before { content: ''; position: absolute; left: 50%; top: 50%; width: 1400px; height: 1400px; margin: -700px 0 0 -700px;
  background: conic-gradient(from var(--g, 0deg), transparent 0deg, transparent 250deg, #f5b65b 300deg, #fff1d6 330deg, #f5b65b 345deg, transparent 360deg); }
#caja { position: relative; height: 100%; border-radius: 46px; background: #17141f; overflow: hidden; }
#cajaGlow { position: absolute; left: 60px; right: 60px; height: 240px; border-radius: 60px; filter: blur(60px); background: rgba(245,182,91,.28); }
#caja .txt { position: absolute; left: 44px; top: 40px; font-size: 44px; color: #8f899e; white-space: nowrap; }
#caja .txt.lleno { color: #ece9f3; }
#caja .cursor { display: inline-block; width: 3px; height: 48px; background: #f5b65b; vertical-align: -8px; margin-left: 4px; }
#caja .abajo { position: absolute; left: 34px; bottom: 30px; right: 34px; display: flex; align-items: center; gap: 22px; }
.clip { width: 70px; height: 70px; border-radius: 35px; border: 2px solid #3a3448; display: flex; align-items: center; justify-content: center; }
.clip svg { width: 40px; height: 40px; }
#caja .abajo .pista { font-size: 34px; color: #8f899e; }
#caja .enviar { margin-left: auto; width: 76px; height: 76px; border-radius: 38px; background: #f5b65b; display: flex; align-items: center; justify-content: center; }
#chips { position: absolute; left: 90px; right: 0; display: flex; gap: 18px; white-space: nowrap; }
#chips span { padding: 20px 32px; border-radius: 40px; background: #15131c; border: 2px solid #2a2535; font-size: 34px; color: #c9c3d6; }
#pastilla { position: absolute; left: 50%; top: 50%; display: flex; align-items: center; justify-content: center; gap: 20px; white-space: nowrap; overflow: hidden;
  border-radius: 999px; background: linear-gradient(180deg, #ffd08a, #f5b65b 55%, #e59a35); color: #1a1205; font-size: 50px; font-weight: 600;
  transform: translate(-50%, -50%); }
#pastilla svg { width: 50px; height: 50px; position: relative; }
#pastilla span { position: relative; }
#brilloP { position: absolute; top: 0; bottom: 0; width: 260px; background: linear-gradient(100deg, transparent, rgba(255,255,255,.75), transparent); }
#gira { position: relative; width: 50px; height: 50px; border-radius: 50%; border: 6px solid rgba(26,18,5,.25); border-top-color: #1a1205; display: none; }
#onda { position: absolute; border-radius: 999px; border: 4px solid #ffd08a; transform: translate(-50%, -50%); }
#archivo { position: absolute; width: 150px; height: 190px; filter: drop-shadow(0 20px 30px rgba(0,0,0,.6)); }
#flecha { position: absolute; width: 60px; height: 60px; }
/* documento */
#hoja { position: absolute; left: 50%; top: 50%; width: 820px; height: 1120px; margin: -560px 0 0 -410px; border-radius: 34px; overflow: hidden;
  background: linear-gradient(180deg, #1d1a26, #141219); border: 2px solid #3a3346; padding: 64px 60px; box-shadow: 0 60px 160px rgba(0,0,0,.7), 0 0 120px rgba(245,182,91,.16); }
#hoja .bl { transition: none; }
#hoja .tit { display: flex; align-items: center; gap: 18px; font-size: 30px; color: #f5b65b; font-weight: 600; letter-spacing: .5px; }
#hoja .tit img { width: 44px; height: 44px; }
#hoja h1 { font-size: 54px; font-weight: 700; letter-spacing: -1px; margin: 26px 0 8px; line-height: 1.1; }
#hoja .de { font-size: 28px; color: #8f899e; margin-bottom: 34px; }
#hoja h2 { font-size: 34px; font-weight: 650; color: #f5b65b; margin: 30px 0 14px; }
#hoja p, #hoja li { font-size: 31px; line-height: 1.45; color: #d6d1e0; }
#hoja ul { list-style: none; } #hoja li::before { content: '›  '; color: #f5b65b; font-weight: 700; }
#scan { position: absolute; left: 0; right: 0; height: 140px; background: linear-gradient(180deg, transparent, rgba(245,182,91,.18) 70%, rgba(255,214,150,.9) 98%, transparent);
  mix-blend-mode: screen; }
#lema { position: absolute; left: 0; right: 0; text-align: center; font-size: 46px; color: #c9c3d6; letter-spacing: -.3px; }
#lema span { display: inline-block; margin: 0 7px; } #lema b { color: #f5b65b; font-weight: 600; }
#web { position: absolute; left: 0; right: 0; bottom: 230px; text-align: center; font-size: 34px; color: #8f899e; }
#velo { position: absolute; inset: 0; background: #fff; opacity: 0; pointer-events: none; }
#grano { position: absolute; inset: 0; width: 100%; height: 100%; opacity: .05; pointer-events: none; mix-blend-mode: overlay; }
</style></head><body>
<div id="claro" class="esc"><canvas id="trama" width="${W}" height="${H}"></canvas><div class="cam" id="camClaro">
  <div class="marca"><div class="ico"><div class="rayos" id="rayosClaro"></div><img src="${ICO}" id="icoClaro"></div><div class="nom" id="nomClaro"></div></div></div></div>
<div id="oscuro" class="esc"><div class="cam" id="camOsc"><canvas id="lienzo" width="${W}" height="${H}"></canvas>
  <div class="marca" id="marcaOscura"><div class="ico"><img src="${ICO}"></div><div class="nom" id="nomOsc"></div></div></div></div>
<div id="chat" class="esc"><canvas id="polvo" width="${W}" height="${H}"></canvas><div id="mundo">
  <div id="saludo"><div class="chico"><img src="${ICO}">Hola 👋</div><div class="grande" id="grande"></div></div>
  <div id="cajaGlow"></div>
  <div id="cajaMarco"><div id="caja"><div class="txt" id="cajaTxt">Escríbele a Eclipse…</div>
    <div class="abajo"><div class="clip"><svg viewBox="0 0 24 24" fill="none" stroke="#c9c3d6" stroke-width="2" stroke-linecap="round">${CLIP}</svg></div>
      <span class="pista">PDF · fotos · videos</span>
      <div class="enviar"><svg width="38" height="38" viewBox="0 0 24 24" fill="none" stroke="#1a1205" stroke-width="3" stroke-linecap="round"><path d="M12 19V5M5 12l7-7 7 7"/></svg></div></div></div></div>
  <div id="chips"><span>Resume este PDF</span><span>¿Qué hay en esta foto?</span><span>Explícame este video</span></div>
  <div id="onda"></div>
  <div id="pastilla"><div id="brilloP"></div><svg id="pClip" viewBox="0 0 24 24" fill="none" stroke="#1a1205" stroke-width="2.4" stroke-linecap="round">${CLIP}</svg><div id="gira"></div><span id="pTxt">Adjuntar archivo</span></div>
  <svg id="archivo" viewBox="0 0 150 190"><path d="M10 6h92l42 42v132a6 6 0 01-6 6H10a6 6 0 01-6-6V12a6 6 0 016-6z" fill="#f2eee8"/><path d="M102 6v36a6 6 0 006 6h36" fill="#d9d2c6"/>
    <rect x="22" y="128" width="106" height="44" rx="10" fill="#e5484d"/><text x="75" y="160" text-anchor="middle" font-family="Inter" font-weight="800" font-size="30" fill="#fff">PDF</text>
    <rect x="22" y="62" width="70" height="8" rx="4" fill="#c9c1b4"/><rect x="22" y="82" width="104" height="8" rx="4" fill="#c9c1b4"/><rect x="22" y="102" width="88" height="8" rx="4" fill="#c9c1b4"/></svg>
  <svg id="flecha" viewBox="0 0 24 24"><path d="M4 2l15 11-7 1.2L9 21z" fill="#fff" stroke="#000" stroke-width="1.3" stroke-linejoin="round"/></svg>
</div></div>
<div id="doc" class="esc"><canvas id="polvo2" width="${W}" height="${H}"></canvas><div id="hoja">
  <div class="tit bl"><img src="${ICO}">ECLIPSE · RESUMEN</div>
  <h1 class="bl">El Sistema Solar en 1 minuto</h1><div class="de bl">de «Trabajo de Ciencias.pdf» · 12 páginas</div>
  <h2 class="bl">La idea principal</h2><p class="bl">El Sistema Solar se formó hace 4.600 millones de años a partir de una nube de gas y polvo que giraba alrededor del Sol.</p>
  <h2 class="bl">Puntos clave</h2><ul><li class="bl">8 planetas: 4 rocosos y 4 gigantes</li><li class="bl">Júpiter es el más grande</li><li class="bl">La Tierra es el único con agua líquida conocida</li></ul>
  <h2 class="bl">Para estudiar</h2><ul><li class="bl">¿Por qué Plutón ya no es planeta?</li><li class="bl">¿Qué separa a los planetas rocosos de los gigantes?</li></ul>
  <div id="scan"></div>
</div></div>
<div id="fin" class="esc"><canvas id="lienzo2" width="${W}" height="${H}"></canvas>
  <div class="marca"><div class="ico"><div class="rayos" id="rayosFin"></div><img src="${ICO}" id="icoFin"></div><div class="nom" id="nomFin"></div></div>
  <div id="lema"><span>Lee</span><span>tus</span><span><b>PDF,</b></span><span><b>fotos</b></span><span>y</span><span><b>videos</b></span></div><div id="web">MoonOS · moonoslinux.com</div></div>
<canvas id="grano" width="540" height="960"></canvas>
<div id="velo"></div>
<script>
const T = ${JSON.stringify(T)}, W = ${W}, H = ${H};
const $ = id => document.getElementById(id);
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ent = (t, a, d) => cl((t - a) / d);
const suave = x => x * x * (3 - 2 * x);
const sale = x => 1 - Math.pow(1 - x, 3);
const resorte = x => x >= 1 ? 1 : 1 - Math.exp(-6 * x) * Math.cos(9 * x);
const lerp = (a, b, k) => a + (b - a) * k;
function ver(id) { for (const e of document.querySelectorAll('.esc')) e.style.display = e.id === id ? 'block' : 'none'; }
function escribir(texto, t, a, porLetra) { return texto.slice(0, Math.max(0, Math.floor((t - a) / porLetra))); }
// letras (o palabras) que aparecen una tras otra: desenfocadas, subiendo y aclarándose
function aparecer(el, partes, t, a, paso, dur, sep) {
  if (el.dataset.hecho !== partes.join('|')) { el.innerHTML = partes.map(p => '<span>' + p + '</span>').join(sep || ''); el.dataset.hecho = partes.join('|'); }
  [...el.children].forEach((s, i) => {
    const k = sale(ent(t, a + i * paso, dur));
    s.style.opacity = k; s.style.filter = 'blur(' + (1 - k) * 16 + 'px)'; s.style.transform = 'translateY(' + (1 - k) * 46 + 'px) scale(' + (0.9 + 0.1 * k) + ')';
  });
}
let semilla = 7; const azar = () => (semilla = (semilla * 16807) % 2147483647) / 2147483647;

// grano de película (fijo por cuadro, cambia cada cuadro)
const grano = $('grano').getContext('2d'), gImg = grano.createImageData(540, 960);
function pintarGrano(t) {
  let s = Math.floor(t * 60) * 9301 + 49297;
  for (let i = 0; i < gImg.data.length; i += 4) { s = (s * 1103515245 + 12345) & 0x7fffffff; const v = s % 255; gImg.data[i] = gImg.data[i + 1] = gImg.data[i + 2] = v; gImg.data[i + 3] = 255; }
  grano.putImageData(gImg, 0, 0);
}
// A: trama de puntitos (como la de la referencia) que laten con el brillo dorado
function trama(t) {
  const c = $('trama').getContext('2d'); c.clearRect(0, 0, W, H);
  const b = suave(ent(t, 0, 0.7)), r0 = 160 + 520 * b, pulso = 1 + 0.06 * Math.sin(t * 7);
  for (let y = 18; y < H; y += 30) for (let x = 18; x < W; x += 30) {
    const d = Math.hypot(x - W / 2, y - H / 2) / (r0 * pulso);
    const ola = 0.5 + 0.5 * Math.sin(d * 9 - t * 8);
    const tam = Math.max(0, (1 - d) * (2.4 + 2.6 * ola)) * (1 - 0.65 * ent(t, T.nombre, 0.8));
    if (tam < 0.25) continue;
    c.fillStyle = 'rgba(232,160,70,' + (0.25 + 0.5 * (1 - d)) + ')'; c.beginPath(); c.arc(x, y, tam, 0, 6.283); c.fill();
  }
  const g = c.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, 420 * (0.4 + b));
  g.addColorStop(0, 'rgba(255,190,100,' + (0.65 * (1 - 0.5 * ent(t, T.nombre, 0.6))) + ')'); g.addColorStop(1, 'rgba(255,190,100,0)');
  c.fillStyle = g; c.fillRect(0, 0, W, H);
}
// C: la corona del eclipse hecha de puntitos dorados; al final se lanza hacia la cámara
const PUNTOS = Array.from({ length: 3200 }, () => {
  const ang = azar() * Math.PI * 2, capa = Math.pow(azar(), 2.2);
  const rayo = azar() < 0.14 ? azar() * 300 : 0;
  return { ang, r: 330 + capa * 120 + rayo, tam: 1.1 + azar() * 3.4, fase: azar() * 6.28, vel: 0.4 + azar(),
           ox: (azar() - .5) * 1800, oy: (azar() - .5) * 2400, z: azar() };
});
function corona(lienzo, t, t0, t1, escala, centro, sinDisco) {
  const c = $(lienzo).getContext('2d'); c.clearRect(0, 0, W, H);
  const forma = sale(ent(t, t0, 0.9)), lanza = Math.pow(ent(t, t1 - 0.7, 0.7), 2);
  const cx = centro ? centro[0] : W / 2, cy = centro ? centro[1] : H / 2, giro = (t - t0) * 0.16;
  c.globalCompositeOperation = 'lighter';
  for (const p of PUNTOS) {
    const a = p.ang + giro * p.vel * 0.5;
    const r = p.r * escala * (1 + lanza * (1.5 + p.z * 4));
    const x = cx + Math.cos(a) * r, y = cy + Math.sin(a) * r;
    const px = lerp(p.ox, x, forma), py = lerp(p.oy, y, forma);
    const brillo = 0.4 + 0.6 * Math.abs(Math.sin(t * 3 * p.vel + p.fase));
    c.globalAlpha = brillo * (1 - lanza) * (0.25 + forma * 0.75);
    c.fillStyle = p.r > 430 ? '#ffd9a0' : '#f5b65b';
    c.beginPath(); c.arc(px, py, p.tam * escala * (1 + lanza * p.z * 3), 0, 6.283); c.fill();
  }
  c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1;
  if (!sinDisco) { c.fillStyle = 'rgba(0,0,0,' + (0.85 * forma * (1 - lanza)) + ')'; c.beginPath(); c.arc(cx, cy, 318 * escala, 0, 6.283); c.fill(); }
}
// polvo dorado que flota despacio (fondo del chat y del documento)
const POLVO = Array.from({ length: 140 }, () => ({ x: azar() * W, y: azar() * H, r: 0.8 + azar() * 2.6, v: 8 + azar() * 30, f: azar() * 6.28 }));
function polvo(lienzo, t, fuerza) {
  const c = $(lienzo).getContext('2d'); c.clearRect(0, 0, W, H);
  for (const p of POLVO) {
    const y = ((p.y - t * p.v) % H + H) % H, x = p.x + Math.sin(t * 0.8 + p.f) * 20;
    c.globalAlpha = fuerza * (0.25 + 0.5 * Math.abs(Math.sin(t * 2 + p.f)));
    c.fillStyle = '#f5b65b'; c.beginPath(); c.arc(x, y, p.r, 0, 6.283); c.fill();
  }
  c.globalAlpha = 1;
}
function velo(t) {     // destellos entre escenas
  let v = 0;
  for (const [a, f] of [[T.oscuro, 0.85], [T.hola, 0.25], [T.doc, 0.35], [T.final, 0.6]]) v = Math.max(v, f * (1 - ent(t, a, 0.22)) * (t >= a ? 1 : 0));
  $('velo').style.opacity = v;
}

function pintar(t) {
  pintarGrano(t); velo(t);
  document.body.style.opacity = 1;
  if (t < T.oscuro) {                                         // A-B: trama, el ícono con destellos y el nombre
    ver('claro'); trama(t);
    const ic = resorte(ent(t, T.estrella, 0.55));
    $('icoClaro').style.transform = 'scale(' + ic + ') rotate(' + (1 - ic) * -120 + 'deg)';
    $('rayosClaro').style.opacity = 0.9 * ent(t, T.estrella, 0.3);
    $('rayosClaro').style.transform = 'rotate(' + t * 40 + 'deg) scale(' + (0.6 + 0.5 * ic) + ')';
    aparecer($('nomClaro'), [...'Eclipse'], t, T.nombre, 0.07, 0.35);
    // la cámara se acerca y, justo antes del corte, se lanza hacia adelante con desenfoque
    const z = ent(t, T.oscuro - 0.25, 0.25);
    $('camClaro').style.transform = 'scale(' + (1 + (t - T.nombre) * 0.04 * (t > T.nombre) + z * z * 0.8) + ')';
    $('camClaro').style.filter = 'blur(' + z * z * 14 + 'px)';
  } else if (t < T.hola) {                                    // C: la corona de partículas y el nombre con brillo
    ver('oscuro'); corona('lienzo', t, T.oscuro, T.hola, 1);
    const cam = sale(ent(t, T.oscuro, T.hola - T.oscuro));
    $('camOsc').style.transform = 'scale(' + (1.3 - 0.18 * cam + 0.25 * Math.pow(ent(t, T.hola - 0.6, 0.6), 2)) + ') rotate(' + (-4 + 4 * cam) + 'deg)';
    aparecer($('nomOsc'), [...'Eclipse'], t, T.oscuro + 0.15, 0.05, 0.4);
    const m = $('marcaOscura');
    m.style.opacity = 1 - ent(t, T.hola - 0.3, 0.3);
    m.style.filter = 'drop-shadow(0 0 ' + (18 + 14 * Math.sin(t * 5)) + 'px rgba(245,182,91,.55))';
  } else if (t < T.doc) {                                     // D-G: saludo, cajita, archivo y «Analizando…»
    ver('chat'); polvo('polvo', t, 0.8);
    // toda la escena flota en 3D: entra inclinada y se endereza, con un vaivén lento
    const e3 = sale(ent(t, T.hola, 1.2));
    $('mundo').style.transform = 'perspective(1800px) rotateX(' + (14 * (1 - e3) + Math.sin(t * 0.9) * 2) + 'deg) rotateY(' + (-10 * (1 - e3) + Math.sin(t * 0.7 + 1) * 3) + 'deg) scale(' + (1.12 - 0.12 * e3) + ')';
    const z = sale(ent(t, T.hola, 0.95));
    const s = 1.35 - 0.35 * z, sy = 820 - 120 * z;
    const sal = $('saludo'); sal.style.top = sy + 'px'; sal.style.transform = 'scale(' + s + ')';
    sal.style.opacity = 1;
    sal.firstElementChild.style.opacity = sale(ent(t, T.hola, 0.3));
    aparecer($('grande'), ['¿En', 'qué', 'te', 'ayudo', 'hoy?'], t, T.hola + 0.05, 0.09, 0.4);
    const c = $('cajaMarco'), ch = $('chips'), gl = $('cajaGlow');
    const cE = sale(ent(t, T.caja, 0.5));
    const cTop = 1180 + (1 - cE) * 140;
    c.style.top = cTop + 'px'; c.style.opacity = cE; c.style.transform = 'scale(' + (0.94 + 0.06 * cE) + ')';
    gl.style.top = cTop + 'px'; gl.style.opacity = cE * (0.6 + 0.4 * Math.sin(t * 4));
    c.style.setProperty('--g', ((t - T.caja) * 260) + 'deg');
    ch.style.top = '1450px';
    [...ch.children].forEach((x, i) => { const k = sale(ent(t, T.caja + 0.4 + i * 0.1, 0.45)); x.style.opacity = k; x.style.transform = 'translateX(' + (1 - k) * 260 + 'px)'; });
    const frase = 'Resume este PDF y dame lo importante';
    const escrito = escribir(frase, t, T.escribe, 0.034);
    const parpadea = escrito.length === frase.length && Math.floor(t * 3) % 2 === 0;
    $('cajaTxt').innerHTML = escrito ? escrito + (parpadea ? '' : '<span class="cursor"></span>') : 'Escríbele a Eclipse…';
    $('cajaTxt').className = escrito ? 'txt lleno' : 'txt';
    const p = $('pastilla'), m = suave(ent(t, T.pastilla, 0.35)), ana = suave(ent(t, T.analiza, 0.3));
    if (t < T.pastilla) p.style.display = 'none';
    else {
      p.style.display = 'flex';
      const anchoFin = 900 - 400 * ana;
      p.style.width = lerp(908, anchoFin, m) + 'px'; p.style.height = lerp(238, 130, m) + 'px';
      p.style.top = lerp(1299, 960, ana) + 'px';
      p.style.transform = 'translate(-50%, -50%) scale(' + (1 + 0.05 * Math.sin((t - T.analiza) * 10) * (t > T.analiza) * (1 - ent(t, T.analiza + 1.2, 0.5))) + ')';
      c.style.opacity = cE * (1 - m); gl.style.opacity = 0; ch.style.opacity = 1 - suave(ent(t, T.pastilla, 0.25));
      sal.style.opacity = 1 - ana;
      const analizando = t >= T.analiza + 0.12;
      $('pTxt').textContent = analizando ? 'Analizando…' : 'Adjuntar archivo';
      $('pClip').style.display = analizando ? 'none' : 'block';
      $('gira').style.display = analizando ? 'block' : 'none';
      $('gira').style.transform = 'rotate(' + (t * 520) + 'deg)';
      $('brilloP').style.left = (((t - T.pastilla) * 900) % 1400 - 300) + 'px';
      const late = t > T.analiza ? 0.5 + 0.5 * Math.abs(Math.sin((t - T.analiza) * Math.PI / 0.6)) : 0.6;
      p.style.boxShadow = '0 0 ' + (40 + 70 * late) + 'px rgba(245,182,91,' + (0.35 + 0.45 * late) + '), 0 0 ' + (140 + 160 * late) + 'px rgba(245,182,91,.25)';
      p.style.opacity = m * (1 - ent(t, T.doc - 0.3, 0.3));
    }
    // la onda que sale al soltar el archivo
    const o = $('onda'), ko = ent(t, T.suelta, 0.6);
    o.style.display = t > T.suelta && ko < 1 ? 'block' : 'none';
    o.style.left = '540px'; o.style.top = '1299px'; o.style.width = (500 + 900 * sale(ko)) + 'px'; o.style.height = (130 + 500 * sale(ko)) + 'px';
    o.style.opacity = 1 - ko;
    const a = $('archivo'), f = $('flecha');
    const arr = suave(ent(t, T.pastilla + 0.15, T.suelta - T.pastilla - 0.15));
    if (t < T.pastilla + 0.1 || t > T.suelta + 0.35) { a.style.display = 'none'; f.style.display = 'none'; }
    else {
      a.style.display = f.style.display = 'block';
      const x0 = 820, y0 = 1700, x1 = 470, y1 = 1220;
      const x = lerp(x0, x1, arr), y = lerp(y0, y1, arr) - Math.sin(arr * Math.PI) * 160;
      const cae = suave(ent(t, T.suelta, 0.35));
      a.style.left = x + 'px'; a.style.top = y + 'px';
      a.style.transform = 'rotate(' + ((1 - arr) * 18 + Math.sin(t * 12) * 2 * (1 - arr)) + 'deg) scale(' + ((1 + 0.15 * Math.sin(arr * Math.PI)) * (1 - cae * 0.8)) + ')'; a.style.opacity = 1 - cae;
      f.style.left = (x + 95) + 'px'; f.style.top = (y + 120) + 'px'; f.style.opacity = 1 - cae;
    }
  } else if (t < T.final) {                                   // H: la hoja gira en 3D y una línea dorada la va leyendo
    ver('doc'); polvo('polvo2', t, 0.6);
    const g = sale(ent(t, T.doc, 1.1));
    const h = $('hoja');
    h.style.transform = 'perspective(1400px) rotateX(' + (55 * (1 - g) + Math.sin(t * 1.3) * 2) + 'deg) rotateY(' + (Math.sin(t * 1.1) * 4) + 'deg) rotateZ(' + (-16 * (1 - g)) + 'deg) translateY(' + (320 * (1 - g) + Math.sin(t * 2) * 8) + 'px) scale(' + (0.84 + 0.16 * g + 0.04 * ent(t, T.doc + 1, 0.7)) + ')';
    h.style.opacity = ent(t, T.doc, 0.25) * (1 - ent(t, T.final - 0.2, 0.2));
    const lee = ent(t, T.doc + 0.15, 1.35), y = lee * 1120;
    $('scan').style.top = (y - 130) + 'px'; $('scan').style.opacity = lee < 1 ? 1 : 0;
    for (const b of h.querySelectorAll('.bl')) { const k = cl((y - b.offsetTop + 40) / 80); b.style.opacity = 0.12 + 0.88 * k; b.style.filter = 'blur(' + (1 - k) * 3 + 'px)'; }
  } else {                                                    // I: la corona estalla, el nombre y lo que hace
    ver('fin');
    const ic = resorte(ent(t, T.final, 0.55));
    $('icoFin').style.transform = 'scale(' + ic + ') rotate(' + (1 - ic) * -120 + 'deg)';
    $('rayosFin').style.opacity = 0.8 * ent(t, T.final, 0.3);
    $('rayosFin').style.transform = 'rotate(' + t * 40 + 'deg) scale(' + (0.6 + 0.6 * ic) + ')';
    aparecer($('nomFin'), [...'Eclipse'], t, T.letras, 0.06, 0.35);
    const ri = $('icoFin').parentElement.getBoundingClientRect();     // (después de armar las letras: así el ícono ya está en su lugar)
    corona('lienzo2', t, T.final - 0.3, T.fin + 0.7, 0.24, [ri.left + ri.width / 2, ri.top + ri.height / 2], true);
    const lema = $('lema'); lema.style.top = '1110px';
    aparecer(lema, ['Lee', 'tus', '<b>PDF,</b>', '<b>fotos</b>', 'y', '<b>videos</b>'], t, T.lema, 0.07, 0.4, '');
    $('web').style.opacity = sale(ent(t, T.lema + 0.4, 0.45));
    document.body.style.opacity = 1 - ent(t, T.fin - 0.35, 0.35);
  }
}
</script></body></html>`;

(async () => {
  const navegador = await chromium.launch();
  const pagina = await navegador.newPage({ viewport: { width: W, height: H } });
  await pagina.setContent(HTML, { waitUntil: 'load' });
  await pagina.evaluate(() => document.fonts.ready);
  if (BOCETOS) {
    fs.mkdirSync(SALIDA, { recursive: true });
    const tiempos = (args[3] || '0.3,1.4,2.8,4.4,5.6,6.6,7.4,8.0,9.0,10.6,11.6,12.4,13.2').split(',').map(Number);
    for (const t of tiempos) {
      await pagina.evaluate(t => pintar(t), t);
      await pagina.screenshot({ path: path.join(SALIDA, 'boceto-' + t.toFixed(2) + '.jpg'), type: 'jpeg', quality: 85 });
    }
    await navegador.close(); return;
  }
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-t', String(DUR), '-i', AUDIO,
    '-map', '0:v', '-map', '1:a', '-af', 'afade=t=out:st=' + (DUR - 0.5) + ':d=0.5', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', SALIDA], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = Math.round(DUR * FPS);
  for (let i = 0; i < total; i++) {
    await pagina.evaluate(t => pintar(t), i / FPS);
    const cuadro = await pagina.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(cuadro)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise((r, j) => ff.on('close', c => (c === 0 ? r() : j(new Error('ffmpeg ' + c)))));
  await navegador.close();
})();
