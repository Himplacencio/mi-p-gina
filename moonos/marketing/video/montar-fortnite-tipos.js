// Video vertical «Fortnite en MoonOS: cómo vamos» (TikTok, 1080×1920, 30 s), sin voz, con el audio Download7.
//
// Estilo pedido por el dueño (entrevista + video de ejemplo Download8): tipografía en movimiento, blanco y negro
// con un solo color de acento. Fondo casi negro con un foco de luz suave, letras gruesas que aparecen una por
// una (con desenfoque y brillo), y objetos que flotan en 3D: una terminal, un piso de baldosas con un camino que
// se enciende (la cadena de arranque) y tarjetas con lo que ya está y lo que falta.
//
// Honesto: solo marca como hecho lo que pasó una prueba (GRUB arranca con Secure Boot en la máquina virtual);
// el kernel y lo demás va como pendiente. No dice que «casi ningún Linux» tenga Secure Boot (muchos lo tienen).
// Sin logos, imágenes ni música de Fortnite o de Epic: el nombre va solo en texto, con el aviso de marcas.
//
// Uso: node montar-fortnite-tipos.js <audio> <salida.mp4>
//      node montar-fortnite-tipos.js --bocetos <carpeta> 2.5,5.6,8.0
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const BOCETOS = args[0] === '--bocetos';
const [AUDIO, SALIDA] = BOCETOS ? [null, args[1]] : args;
if (!SALIDA) { console.error('Uso: node montar-fortnite-tipos.js <audio> <salida.mp4>\n     node montar-fortnite-tipos.js --bocetos <carpeta> t1,t2,…'); process.exit(2); }
const W = 1080, H = 1920, FPS = +(process.env.FPS || 30), DUR = 30.0;   // FPS=60 para la versión final
const ACENTO = '#ff9f1c';

// Golpes de la música (Download7, medidos con flujo espectral; un golpe cada ~0,8 s)
const G = {
  intro: [0.74, 1.56, 2.35, 3.16], secure: 3.95, carga: 5.36, drop: 5.97,
  terminal: 6.36, cadena: 8.15, pasos: [8.15, 8.78, 9.59, 10.38], paso1: 10.80,
  tarjetas: 13.40, cortes: [13.40, 14.40, 15.21, 16.00, 16.81, 17.23],
  pausa: 18.00, trucos: 18.44, compat: 19.23, fortnite: 20.02,
  falta: 23.03, epic: 24.85, avances: 26.26, fin: 28.05,
};
// Frases: [desde, hasta, texto, tipo]. En el texto, *así* = color de acento.
const FRASES = [
  [0.74, 2.30, 'Fortnite usa *Easy Anti‑Cheat.*', 'centro'],
  [2.35, 3.90, 'En Linux, el antitrampas pide algo que MoonOS todavía no tenía:', 'centro'],
  [3.95, 6.30, 'SECURE BOOT', 'enorme'],
  [6.36, 8.10, 'Así que lo estamos construyendo en *MoonOS.*', 'arriba'],
  [8.15, 10.75, 'Cada pieza del arranque tiene que ir *firmada y verificada.*', 'arriba'],
  [10.80, 13.30, 'Primer paso: *GRUB ya arranca con Secure Boot* (en pruebas)', 'arriba'],
  [13.40, 17.98, 'Cómo vamos', 'arriba'],
  [18.44, 19.15, 'SIN TRUCOS.', 'enorme'],
  [19.23, 22.95, 'Estamos añadiendo la compatibilidad con', 'chico'],
  [23.03, 24.80, 'Todavía falta camino: *firmar el kernel y sus módulos…*', 'centro'],
  [24.85, 26.20, '…y que Epic reconozca la *llave de MoonOS.*', 'centro'],
  [26.26, 27.98, 'Te contamos cada avance.', 'centro'],
];
const TARJETAS = [
  ['Firmware con Secure Boot', true], ['Llaves propias de MoonOS', true], ['GRUB firmado y aceptado', true],
  ['Kernel y módulos', false, 'en eso'], ['TPM 2.0', false, 'pendiente'], ['Llave reconocida por Epic', false, 'pendiente'],
];
const TERMINAL = ['$ sudo moonos-secureboot preparar', '1) Creando las llaves de este PC…  ✓', '2) shim + GRUB…  ✓', '3) Firmando GRUB y el kernel…  ✓'];

const HTML = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}
html,body{width:${W}px;height:${H}px;background:#050608;overflow:hidden;font-family:Inter,sans-serif;color:#f2f2ef}
#fondo{position:absolute;inset:0;background:radial-gradient(ellipse 80% 55% at 50% 46%,#16181d 0%,#0a0b0e 55%,#030304 100%)}
#foco{position:absolute;left:50%;top:1240px;width:1300px;height:520px;margin-left:-650px;border-radius:50%;
  background:radial-gradient(ellipse at 50% 50%,rgba(255,236,210,.16),rgba(255,200,150,.05) 45%,transparent 70%);filter:blur(10px)}
#cam{position:absolute;inset:0;perspective:1500px;transform-origin:50% 48%}
.capa{position:absolute;inset:0;opacity:0;transform-style:preserve-3d}
/* letras */
.fr{position:absolute;left:70px;right:70px;text-align:center;font-family:"Inter Display",Inter;font-weight:900;letter-spacing:-.01em;
  color:#f3f2ee;text-shadow:0 2px 0 #8d8d8a,0 4px 14px rgba(0,0,0,.8),0 0 36px rgba(255,255,255,.16)}
.fr.centro{top:780px;font-size:84px;line-height:1.08}
.fr.arriba{top:250px;font-size:66px;line-height:1.1}
.fr.chico{top:700px;font-size:46px;font-weight:700;letter-spacing:.02em;color:#cfcfcb;text-shadow:0 0 20px rgba(0,0,0,.9)}
.fr.enorme{top:800px;font-size:150px;line-height:1;letter-spacing:.01em}
.fr .l{display:inline-block;white-space:pre}
.fr .w{display:inline-block;white-space:nowrap}
.fr .a{color:${ACENTO};text-shadow:0 2px 0 #8a4c00,0 0 30px rgba(255,159,28,.45)}
.fr .p{font-size:.55em;font-weight:600;color:#9a9a96;text-shadow:none}
/* terminal */
#term{position:absolute;left:110px;top:700px;width:860px;height:500px;border-radius:26px;background:linear-gradient(160deg,#1d1f24,#0d0e11);
  border:1px solid rgba(255,255,255,.12);box-shadow:0 80px 120px rgba(0,0,0,.8),0 0 0 1px rgba(0,0,0,.6),inset 0 1px 0 rgba(255,255,255,.12);
  padding:30px 38px;font:500 30px/1.9 "JetBrains Mono",monospace;color:#d6d6d2;transform-style:preserve-3d}
#term .b{display:flex;gap:12px;margin-bottom:26px}#term .b i{width:18px;height:18px;border-radius:50%;background:#3a3c42}
#term .ok{color:${ACENTO}}
/* piso */
#piso{position:absolute;left:50%;top:300px;width:1500px;height:1700px;margin-left:-750px;transform-origin:50% 0;transform-style:preserve-3d}
.bal{position:absolute;width:150px;height:150px;border-radius:18px;background:linear-gradient(145deg,#1f2126,#111216);
  box-shadow:inset 0 2px 0 rgba(255,255,255,.07),0 10px 18px rgba(0,0,0,.6)}
.bal.k{background:linear-gradient(145deg,#2a2c32,#16171b)}
.etq{position:absolute;transform-origin:50% 100%;font:800 46px "Inter Display",Inter;color:#f3f2ee;white-space:nowrap;
  text-shadow:0 0 20px rgba(0,0,0,.9)}
.etq small{display:block;font:600 24px Inter;color:#8e8e8a;text-align:center}
/* tarjetas */
.tar{position:absolute;width:470px;height:230px;border-radius:26px;padding:28px 30px;display:flex;flex-direction:column;justify-content:space-between;opacity:0}
.tar.si{background:linear-gradient(160deg,#f6f5f1,#d9d8d2);color:#121214;box-shadow:0 50px 80px rgba(0,0,0,.75)}
.tar.no{background:linear-gradient(160deg,rgba(40,42,48,.85),rgba(18,19,22,.9));color:#9c9c98;border:1px solid rgba(255,255,255,.1);box-shadow:0 50px 80px rgba(0,0,0,.7)}
.tar .ic{width:54px;height:54px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:900 30px Inter}
.tar.si .ic{background:${ACENTO};color:#1a0f00}.tar.no .ic{border:3px dashed #5a5a58}
.tar b{font:800 42px/1.12 "Inter Display",Inter}.tar span{font:600 22px Inter;color:#77776f;margin-left:12px}
/* fin */
#fin .marca{position:absolute;left:0;right:0;top:760px;text-align:center}
#fin .dev{position:absolute;left:0;right:0;top:1090px;text-align:center;font:700 30px Inter;letter-spacing:.6em;margin-left:.6em;color:#bdbdb8}
#fin .disc{position:absolute;bottom:120px;left:80px;right:80px;text-align:center;font-size:21px;line-height:1.6;color:#6c6c68}
#flash{position:absolute;inset:0;background:#fff;opacity:0}
</style></head><body>
<div id="fondo"></div><div id="foco"></div>
<div id="cam">
  <div id="sTerm" class="capa"><div id="term"><div class="b"><i></i><i></i><i></i></div>
    ${TERMINAL.map((l, i) => `<div class="tl" data-i="${i}"></div>`).join('')}</div></div>
  <div id="sPiso" class="capa"><div id="piso"></div></div>
  <div id="sTar" class="capa">${TARJETAS.map((c, i) => `<div class="tar ${c[1] ? 'si' : 'no'}" id="t${i}"><div class="ic">${c[1] ? '✓' : ''}</div>
    <div><b>${c[0]}</b>${c[2] ? `<span>${c[2]}</span>` : ''}</div></div>`).join('')}</div>
  <div id="sFort" class="capa"><div class="fr enorme" id="fort" style="top:830px;font-size:178px"></div></div>
  <div id="fin" class="capa"><div class="marca"><div class="fr enorme" id="marca" style="position:static;font-size:170px"></div>
    <svg viewBox="0 0 600 120" style="width:620px;height:124px;margin-top:-6px;overflow:visible">
      <defs><linearGradient id="sw" x1="0" x2="1"><stop offset="0" stop-color="${ACENTO}" stop-opacity="0"/><stop offset=".25" stop-color="${ACENTO}"/><stop offset="1" stop-color="#ffd08a"/></linearGradient></defs>
      <path id="arco" d="M40 30 Q300 140 560 30" fill="none" stroke="url(#sw)" stroke-width="16" stroke-linecap="round" style="filter:drop-shadow(0 0 14px rgba(255,159,28,.6))"/>
      <circle id="punta" r="9" fill="#fff3dc" cx="560" cy="30"/></svg></div>
    <div class="dev">EN DESARROLLO</div>
    <div class="disc">Fortnite todavía no funciona en MoonOS.<br>Fortnite es una marca de Epic Games. MoonOS no está afiliado a Epic Games.</div></div>
  <div id="frases"></div>
</div>
<canvas id="grano" width="${W / 2}" height="${H / 2}" style="position:absolute;inset:0;width:${W}px;height:${H}px;opacity:.5"></canvas>
<div id="flash"></div>

<script>
const G = ${JSON.stringify(G)}, FRASES = ${JSON.stringify(FRASES)}, TERMINAL = ${JSON.stringify(TERMINAL)}, DUR = ${DUR}, FPS = ${FPS};
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const pr = (t, a, b) => cl((t - a) / (b - a));
const suave = x => x * x * (3 - 2 * x), sale = x => 1 - Math.pow(1 - x, 3), sale5 = x => 1 - Math.pow(1 - x, 5);
const rebote = x => { const c = 1.6; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const $ = id => document.getElementById(id);
function azar(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let x = Math.imul(s ^ s >>> 15, 1 | s); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; }; }

// Arma el texto letra por letra (cada letra es un <span class="l">). *así* = acento, (así) = chico y gris.
function letras(txt) {
  let html = '', acento = false, n = 0;
  const partes = txt.replace(/\\(([^)]*)\\)/g, '\\u0001$1\\u0002').split(' ');
  for (const w of partes) {
    let p = '';
    for (const ch of w) {
      if (ch === '*') { acento = !acento; continue; }
      if (ch === '\\u0001') { p += '<span class="p">'; continue; }
      if (ch === '\\u0002') { p += '</span>'; continue; }
      p += '<span class="l' + (acento ? ' a' : '') + '" data-n="' + (n++) + '">' + ch + '</span>';
    }
    html += '<span class="w">' + p + '</span> ';
  }
  return { html, n };
}
function escribir(el, t, t0, n, vel = .028, sube = 26) {   // anima las letras: aparecen una por una
  el.querySelectorAll('.l').forEach(s => {
    const k = +s.dataset.n, p = pr(t, t0 + k * vel, t0 + k * vel + .32), e = sale(p);
    s.style.opacity = p > 0 ? cl(p * 2.2) : 0;
    s.style.transform = 'translateY(' + (sube * (1 - e)) + 'px) scale(' + (.55 + .45 * rebote(p)) + ')';
    s.style.filter = 'blur(' + (10 * (1 - e)).toFixed(2) + 'px)';
  });
}
// frases: un div por frase (se crean una vez)
FRASES.forEach((F, i) => { const d = document.createElement('div'); d.className = 'fr ' + F[3]; d.id = 'f' + i; const L = letras(F[2]); d.innerHTML = L.html; d.dataset.n = L.n; $('frases').appendChild(d); });
$('fort').innerHTML = letras('FORTNITE').html;
$('marca').innerHTML = letras('MoonOS').html;

// piso de baldosas con el camino: Firmware → shim → GRUB → Kernel
const PASOS = [[3, 7, 'Firmware', 'UEFI'], [4, 5, 'shim', 'firmado por Microsoft'], [5, 3, 'GRUB', 'firmado'], [5, 1, 'Kernel', 'en eso']];
(function () {
  const p = $('piso'); let h = '';
  for (let x = 0; x < 9; x++) for (let y = 0; y < 11; y++) {
    const k = PASOS.some(s => s[0] === x && s[1] === y);
    h += '<div class="bal' + (k ? ' k' : '') + '" style="left:' + (x * 168) + 'px;top:' + (y * 168) + 'px" id="b' + x + '_' + y + '"></div>';
  }
  const pts = PASOS.map(s => [(s[0] * 168 + 75), (s[1] * 168 + 75)]);
  let d = 'M' + pts[0][0] + ' ' + (pts[0][1] + 260);
  for (const q of pts) d += ' L' + q[0] + ' ' + q[1];
  h += '<svg width="1500" height="1900" style="position:absolute;left:0;top:0;overflow:visible"><path id="camino" d="' + d + '" fill="none" stroke="${ACENTO}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" style="filter:drop-shadow(0 0 16px rgba(255,159,28,.9))"/>' +
       '<path id="caminoK" d="M' + pts[2][0] + ' ' + pts[2][1] + ' L' + pts[3][0] + ' ' + pts[3][1] + '" fill="none" stroke="#6b6b67" stroke-width="10" stroke-dasharray="18 22" stroke-linecap="round"/></svg>';
  PASOS.forEach((s, i) => { h += '<div class="etq" id="e' + i + '" style="left:' + (s[0] * 168 + 75) + 'px;top:' + (s[1] * 168 + 20) + 'px">' + s[2] + '<small>' + s[3] + '</small></div>'; });
  p.innerHTML = h;
})();
const camino = $('camino'), largo = camino.getTotalLength();
// largo del camino hasta cada paso (para que la luz llegue justo en el golpe)
const hasta = (() => { const r = [], pts = PASOS.map(s => [(s[0] * 168 + 75), (s[1] * 168 + 75)]); let acc = 260; r.push(acc);
  for (let i = 1; i < pts.length - 1; i++) { acc += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); r.push(acc); } return r; })();

const gx = $('grano').getContext('2d');
function grano(f) { const r = azar(f * 31 + 7); gx.clearRect(0, 0, ${W / 2}, ${H / 2}); gx.fillStyle = 'rgba(255,255,255,.05)';
  for (let i = 0; i < 1500; i++) gx.fillRect(r() * ${W / 2}, r() * ${H / 2}, 1, 1); }

function pintar(t) {
  const f = Math.round(t * FPS); grano(f);
  // cámara: se acerca despacio y da un empujón en los golpes fuertes
  let emp = 0; for (const g of [G.drop, G.trucos, G.fortnite]) if (t >= g) emp = Math.max(emp, 1 - pr(t, g, g + .5));
  $('cam').style.transform = 'scale(' + (1 + .02 * Math.sin(t * .4) + .06 * sale(emp) * emp) + ')';
  $('foco').style.opacity = .7 + .3 * Math.sin(t * 1.3) ** 2 + (t >= G.carga && t < G.drop ? 1.5 * pr(t, G.carga, G.drop) : 0);

  // frases
  FRASES.forEach((F, i) => {
    const el = $('f' + i), vis = t >= F[0] && t < F[1];
    if (!vis) { el.style.opacity = 0; return; }
    const sal = pr(t, F[1] - .16, F[1]);
    el.style.opacity = 1 - sal; el.style.filter = 'blur(' + (12 * sal) + 'px)';
    let esc = 1 + .03 * pr(t, F[0], F[1]);
    if (F[2] === 'SECURE BOOT') esc += t >= G.carga ? .08 * pr(t, G.carga, G.drop) + (t >= G.drop ? .6 * sale(pr(t, G.drop, G.drop + .3)) : 0) : 0;
    el.style.transform = 'scale(' + esc + ')' + (F[2] === 'SECURE BOOT' && t >= G.drop ? ' translateY(-40px)' : '');
    if (F[2] === 'SECURE BOOT' && t >= G.drop) el.style.opacity = 1 - pr(t, G.drop, G.drop + .3);
    escribir(el, t, F[0], +el.dataset.n, F[3] === 'enorme' ? .07 : .022);
  });

  // terminal flotante
  const vt = Math.min(sale(pr(t, G.drop + .05, G.terminal + .3)), 1 - pr(t, G.cadena - .15, G.cadena));
  $('sTerm').style.opacity = t >= G.drop && t < G.cadena ? vt : 0;
  $('term').style.transform = 'translateY(' + (120 * (1 - vt)) + 'px) rotateX(' + (14 - 6 * pr(t, G.drop, G.cadena)) + 'deg) rotateY(' + (-16 + 10 * pr(t, G.drop, G.cadena)) + 'deg) translateZ(' + (-200 + 160 * sale(pr(t, G.drop, G.cadena))) + 'px)';
  document.querySelectorAll('#term .tl').forEach((d, i) => {
    const t0 = G.terminal + .1 + i * .38, txt = TERMINAL[i], n = Math.floor(cl((t - t0) / .018, 0, txt.length));
    const s = txt.slice(0, n); d.innerHTML = s.replace('✓', '<span class="ok">✓</span>') + (n < txt.length && n > 0 ? '▌' : '');
  });

  // piso con el camino que se enciende
  const vp = t >= G.cadena && t < G.tarjetas ? Math.min(sale(pr(t, G.cadena, G.cadena + .5)), 1 - pr(t, G.tarjetas - .2, G.tarjetas)) : 0;
  $('sPiso').style.opacity = vp;
  $('piso').style.transform = 'translateY(' + (60 - 60 * vp) + 'px) rotateX(55deg) rotateZ(' + (-6 + 5 * pr(t, G.cadena, G.tarjetas)) + 'deg) translateZ(' + (-760 + 90 * pr(t, G.cadena, G.tarjetas)) + 'px)';
  const P = G.pasos; let s = 0;
  if (t >= P[0]) s = hasta[0];
  for (let i = 1; i < 3; i++) if (t >= P[i - 1]) s = Math.max(s, hasta[i - 1] + (hasta[i] - hasta[i - 1]) * suave(pr(t, P[i - 1], P[i])));
  camino.style.strokeDasharray = largo; camino.style.strokeDashoffset = largo - Math.min(s, hasta[2]) * (t >= P[0] ? 1 : sale(pr(t, G.cadena, P[0])));
  PASOS.forEach((q, i) => {
    const e = $('e' + i), llega = t >= P[i], pi = pr(t, P[i], P[i] + .3);
    e.style.transform = 'translate(-50%,-100%) rotateX(-58deg) translateY(' + (-20 * sale(pi)) + 'px)';
    e.style.opacity = .35 + .65 * (i < 3 ? sale(pi) : pr(t, P[3], P[3] + .3) * .6);
    e.style.color = i < 3 && llega ? '${ACENTO}' : '#f3f2ee';
    const b = $('b' + q[0] + '_' + q[1]);
    b.style.boxShadow = i < 3 && llega ? '0 0 ' + (30 + 50 * (1 - pi)) + 'px rgba(255,159,28,.7), inset 0 0 0 3px ${ACENTO}' : (i === 3 && llega ? 'inset 0 0 0 3px #5a5a58' : '');
  });

  // tarjetas: aparecen una por golpe, flotando en 3D
  $('sTar').style.opacity = t >= G.tarjetas && t < G.pausa ? Math.min(1, 1 - pr(t, G.pausa - .15, G.pausa)) : 0;
  const POS = [[50, 520, 40, 6], [560, 490, -30, -5], [50, 800, 60, 4], [560, 770, 0, -6], [50, 1080, 30, 5], [560, 1050, 70, -4]];
  POS.forEach((q, i) => {
    const c = $('t' + i), p = pr(t, G.cortes[i], G.cortes[i] + .45), e = sale5(p), flota = Math.sin(t * 1.4 + i) * 8;
    c.style.opacity = cl(p * 3);
    c.style.left = q[0] + 'px'; c.style.top = q[1] + 'px';
    c.style.transform = 'translateY(' + (flota + 140 * (1 - e)) + 'px) translateZ(' + (q[2] - 500 * (1 - e)) + 'px) rotateY(' + (q[3] + (i % 2 ? -10 : 10) * (1 - e)) + 'deg) rotateX(6deg)';
  });

  // FORTNITE
  $('sFort').style.opacity = t >= G.fortnite && t < G.falta ? 1 - pr(t, G.falta - .2, G.falta) : 0;
  escribir($('fort'), t, G.fortnite, 8, .06, 60);
  $('fort').style.letterSpacing = (.1 - .1 * sale(pr(t, G.fortnite, G.fortnite + 1.2))) + 'em';

  // cierre
  $('fin').style.opacity = t >= G.fin ? Math.min(1, 1 - pr(t, DUR - .25, DUR)) : 0;
  escribir($('marca'), t, G.fin + .05, 6, .07, 40);
  const pa = sale(pr(t, G.fin + .6, G.fin + 1.3)), arco = $('arco'), la = arco.getTotalLength();
  arco.style.strokeDasharray = la; arco.style.strokeDashoffset = la * (1 - pa);
  const pt = arco.getPointAtLength(la * Math.max(.001, pa)); $('punta').setAttribute('cx', pt.x); $('punta').setAttribute('cy', pt.y); $('punta').style.opacity = pa > 0 ? 1 : 0;
  document.querySelector('#fin .dev').style.opacity = sale(pr(t, G.fin + 1.1, G.fin + 1.6));
  document.querySelector('#fin .disc').style.opacity = pr(t, G.fin + 1.2, G.fin + 1.7);

  // destellos
  let fl = 0;
  if (t >= G.drop) fl = Math.max(fl, .85 * (1 - pr(t, G.drop, G.drop + .3)));
  if (t >= G.trucos) fl = Math.max(fl, .5 * (1 - pr(t, G.trucos, G.trucos + .2)));
  if (t >= G.fortnite) fl = Math.max(fl, .35 * (1 - pr(t, G.fortnite, G.fortnite + .25)));
  $('flash').style.opacity = fl;
  document.body.style.opacity = pr(t, 0, .3);
}
</script></body></html>`;

(async () => {
  const navegador = await chromium.launch();
  const pagina = await navegador.newPage({ viewport: { width: W, height: H } });
  pagina.on('pageerror', e => console.error('Error en la página:', e.message));
  await pagina.setContent(HTML, { waitUntil: 'load' });
  await pagina.evaluate(() => document.fonts.ready);
  if (BOCETOS) {
    fs.mkdirSync(SALIDA, { recursive: true });
    for (const t of (args[2] || '1.6,3.2,5.0,7.6,9.9,12.0,17.5,18.9,21.5,25.5,29.5').split(',').map(Number)) {
      await pagina.evaluate(t => pintar(t), t);
      await pagina.screenshot({ path: path.join(SALIDA, 'boceto-' + t.toFixed(2) + '.jpg'), type: 'jpeg', quality: 88 });
    }
    await navegador.close(); return;
  }
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-i', AUDIO,
    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', SALIDA], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = Math.round(DUR * FPS);
  for (let i = 0; i < total; i++) {
    await pagina.evaluate(t => pintar(t), i / FPS);
    const cuadro = await pagina.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(cuadro)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise((r, j) => ff.on('close', c => (c === 0 ? r() : j(new Error('ffmpeg ' + c)))));
  await navegador.close();
  console.log('Listo:', SALIDA);
})();
