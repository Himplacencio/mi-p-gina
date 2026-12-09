// Video vertical «Fortnite en MoonOS: cómo vamos» (TikTok, 1080×1920, 30 s), sin voz, con el audio que manda el
// dueño (Download7: intro con golpes cada 0,8 s, la música fuerte desde los 5,97 s y un respiro a los 18 s).
//
// Es la versión larga del tráiler (montar-fortnite-trailer.js: misma placa madre negra y dorada), con frases
// cortas que cuentan la historia, porque el dueño dijo que una sola frase quedaba «muy seca»:
//   qué pide el antitrampas → lo estamos construyendo → la cadena de arranque firmada → lo que ya está y lo
//   que falta → sin trucos → «Estamos añadiendo la compatibilidad con Fortnite» → te contamos cada avance → logo.
// Honesto: solo marca como hecho lo que pasó la prueba (GRUB arranca con Secure Boot en la máquina virtual);
// el resto va como pendiente. Sin logos, imágenes ni música de Fortnite o de Epic, con el aviso de marcas.
//
// Uso: node montar-fortnite-avance.js <audio> <salida.mp4>
//      node montar-fortnite-avance.js --bocetos <carpeta> 2.5,5.6,8.0
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const BOCETOS = args[0] === '--bocetos';
const [AUDIO, SALIDA] = BOCETOS ? [null, args[1]] : args;
if (!SALIDA) { console.error('Uso: node montar-fortnite-avance.js <audio> <salida.mp4>\n     node montar-fortnite-avance.js --bocetos <carpeta> t1,t2,…'); process.exit(2); }
const W = 1080, H = 1920, FPS = 30, DUR = 30.0;

// Golpes de la música (medidos en el audio con silencedetect y flujo espectral, segundos)
const G = {
  intro: [0.74, 1.56, 2.35, 3.16], aviso: 3.95,
  carga: 5.36, drop: 5.97,
  cadena: 7.17, eslabones: [8.15, 8.78, 9.59, 10.38],
  nucleo: 10.80, onda: 11.98,
  detalles: 12.79, cortes: [13.40, 14.40, 15.21, 16.00, 16.81, 17.23],
  pausa: 18.00, trucos: 18.44,
  vamos: 19.23, fortnite: 20.02,
  avance: 23.03, fin: 28.05,
};
// Frases (desde, hasta, texto). «grande» = letra grande en el centro.
const FRASES = [
  [0.74, 2.30, 'Fortnite usa <b>Easy Anti-Cheat</b>.'],
  [2.35, 3.90, 'En Linux, el antitrampas pide algo<br>que MoonOS todavía no tenía:'],
  [3.95, 5.90, 'SECURE BOOT', 'grande'],
  [6.36, 8.05, 'Así que lo estamos construyendo<br>en <b>MoonOS</b>.'],
  [8.15, 10.70, 'Cada pieza del arranque tiene<br>que ir <b>firmada y verificada</b>.'],
  [10.80, 12.70, 'Primer paso: <b>GRUB ya arranca<br>con Secure Boot</b> <i>(en pruebas)</i>'],
  [13.40, 14.38, '<b class="si">✓</b> Firmware con Secure Boot', 'lista'],
  [14.40, 15.19, '<b class="si">✓</b> Llaves propias de MoonOS', 'lista'],
  [15.21, 15.98, '<b class="si">✓</b> GRUB firmado y aceptado', 'lista'],
  [16.00, 16.79, '<b class="no">○</b> Kernel y módulos: en eso', 'lista'],
  [16.81, 17.21, '<b class="no">○</b> TPM 2.0', 'lista'],
  [17.23, 17.98, '<b class="no">○</b> Llave reconocida por Epic', 'lista'],
  [18.44, 19.15, 'SIN TRUCOS.<br><span>Sin saltarnos el antitrampas.</span>', 'grande'],
  [23.03, 24.80, 'Todavía falta camino:<br><b>firmar el kernel y sus módulos</b>…'],
  [24.85, 26.20, '…y que Epic reconozca<br>la <b>llave de MoonOS</b>.'],
  [26.26, 27.98, 'Te contamos cada avance.<br><span>discord en el perfil · moonoslinux.com</span>'],
];

const HTML = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}
html,body{width:${W}px;height:${H}px;background:#000;overflow:hidden;font-family:Inter,"DejaVu Sans",sans-serif}
#escena{position:absolute;inset:0;perspective:1300px;perspective-origin:50% 40%;overflow:hidden}
#placa{position:absolute;left:${(W - 2200) / 2}px;top:${(H - 4400) / 2}px;transform-origin:50% 50%}
#encima{position:absolute;inset:0;pointer-events:none}
#flash{position:absolute;inset:0;background:#fff6e4;opacity:0}
#vineta{position:absolute;inset:0;background:radial-gradient(ellipse 75% 60% at 50% 45%,transparent 40%,rgba(0,0,0,.85) 100%)}
.oro{background:linear-gradient(180deg,#fff7e6 0%,#ffd48a 38%,#b8862f 52%,#ffe2a8 62%,#c9963f 100%);
  -webkit-background-clip:text;background-clip:text;color:transparent}
#vamos{position:absolute;left:0;right:0;top:720px;text-align:center;opacity:0}
#vamos .a{font:800 48px/1.35 Inter;letter-spacing:.2em;margin-left:.2em;color:#e9dcc4;white-space:nowrap}
#vamos .b{margin-top:18px;font:900 178px/1 "Inter Display",Inter;letter-spacing:.02em;filter:drop-shadow(0 0 40px rgba(255,190,90,.45))}
#frase{position:absolute;left:60px;right:60px;top:1330px;text-align:center;font:600 54px/1.3 Inter;color:#f1e8d8;
  text-shadow:0 0 24px #000,0 0 48px #000,0 3px 0 #000;opacity:0}
#frase b{color:#ffcf7d;font-weight:800}#frase i{font-style:normal;font-size:.6em;color:#b9a888;letter-spacing:.05em}
#frase.grande{top:820px;font:900 120px/1.05 "Inter Display",Inter;letter-spacing:.04em;color:#ffe2b0}
#frase.grande span{display:block;margin-top:24px;font:600 44px Inter;letter-spacing:0;color:#e9dcc4}
#frase.lista{top:1420px;font:700 58px/1.2 Inter;text-align:left;left:110px}
#frase .si{color:#ffcf7d}#frase .no{color:#8d8370}
#frase span{font:500 30px "DejaVu Sans Mono",monospace;color:#c9b48c;letter-spacing:.06em}
#fin{position:absolute;inset:0;opacity:0}
#fin .marca{position:absolute;left:0;right:0;top:1090px;text-align:center;font:900 132px/1 "Inter Display",Inter;letter-spacing:.14em;margin-left:.14em}
#fin .dev{position:absolute;left:0;right:0;top:1270px;text-align:center;font:600 34px "DejaVu Sans Mono",monospace;letter-spacing:.5em;margin-left:.5em;color:#d9b878}
#fin .disc{position:absolute;bottom:120px;left:80px;right:80px;text-align:center;font-size:21px;line-height:1.6;color:#7c7366}
</style></head><body>
<div id="escena"><canvas id="placa" width="2200" height="4400"></canvas></div>
<canvas id="encima" width="${W}" height="${H}"></canvas>
<div id="vineta"></div>
<div id="frase"></div>
<div id="vamos"><div class="a">ESTAMOS AÑADIENDO LA<br>COMPATIBILIDAD CON</div><div class="b oro">FORTNITE</div></div>
<div id="fin">
  <svg id="luna" viewBox="-100 -100 200 200" style="position:absolute;left:340px;top:560px;width:400px;height:400px;overflow:visible">
    <defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff7e6"/><stop offset=".45" stop-color="#ffcf7d"/>
      <stop offset=".6" stop-color="#a87a2c"/><stop offset="1" stop-color="#ffdca0"/></linearGradient>
      <radialGradient id="rg"><stop offset="0" stop-color="#ffc46e" stop-opacity=".45"/><stop offset="1" stop-color="#ffc46e" stop-opacity="0"/></radialGradient>
      <mask id="mk"><rect x="-100" y="-100" width="200" height="200" fill="#fff"/><circle cx="30" cy="-26" r="60" fill="#000"/></mask></defs>
    <circle id="halo" r="98" fill="url(#rg)"/><circle r="66" fill="url(#lg)" mask="url(#mk)"/></svg>
  <div class="marca oro">MOONOS</div>
  <div class="dev">EN DESARROLLO</div>
  <div class="disc">Fortnite todavía no funciona en MoonOS.<br>Fortnite es una marca de Epic Games. MoonOS no está afiliado a Epic Games.</div>
</div>
<div id="flash"></div>

<script>
const G = ${JSON.stringify(G)}, FRASES = ${JSON.stringify(FRASES)}, DUR = ${DUR}, FPS = ${FPS};
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const pr = (t, a, b) => cl((t - a) / (b - a));
const suave = x => x * x * (3 - 2 * x), sale = x => 1 - Math.pow(1 - x, 3), entra = x => x * x * x;
const sale5 = x => 1 - Math.pow(1 - x, 5);
const mezcla = (a, b, m) => a + (b - a) * m;
const $ = id => document.getElementById(id);
function azar(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let x = Math.imul(s ^ s >>> 15, 1 | s); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; }; }

// ---------------- La placa (coordenadas del mundo: 4000 × 4000) ----------------
const rnd = azar(161208);
const CHIP = {
  uefi:   { x: 900,  y: 2950, w: 380, h: 380, txt: 'UEFI',      sub: 'SECURE BOOT' },
  grub:   { x: 1750, y: 2350, w: 320, h: 320, txt: 'GRUB',      sub: 'FIRMADO' },
  kernel: { x: 2600, y: 1750, w: 400, h: 400, txt: 'LINUX-ZEN', sub: 'FIRMADO' },
  nucleo: { x: 2000, y: 950,  w: 560, h: 560, txt: '',          sub: '' },
  tpm:    { x: 3200, y: 2900, w: 230, h: 230, txt: 'TPM 2.0',   sub: '' },
  llaves: { x: 1000, y: 1500, w: 300, h: 220, txt: 'PK·KEK·DB', sub: '' },
  sbat:   { x: 3150, y: 900,  w: 240, h: 180, txt: 'SBAT',      sub: '' },
  ca:     { x: 1650, y: 3400, w: 260, h: 200, txt: 'MOONOS CA', sub: 'PENDIENTE' },
};
const CANDADO = ['uefi', 'grub', 'kernel'];
const chips = Object.values(CHIP);
for (let i = 0; i < 46; i++) {   // chips chicos de relleno
  const w = 70 + rnd() * 170, h = 50 + rnd() * 150, x = 200 + rnd() * 3600, y = 200 + rnd() * 3600;
  if (chips.some(c => Math.abs(c.x - x) < (c.w + w) / 2 + 60 && Math.abs(c.y - y) < (c.h + h) / 2 + 60)) continue;
  chips.push({ x, y, w, h, txt: '', sub: '', chico: true });
}
function ruta(a, b) {   // como en una placa: recto y una curva de 45°
  const dx = b.x - a.x, dy = b.y - a.y, sx = Math.sign(dx) || 1, sy = Math.sign(dy) || 1;
  if (Math.abs(dx) > Math.abs(dy)) return [a, { x: b.x - sx * Math.abs(dy), y: a.y }, b];
  return [a, { x: a.x, y: b.y - sy * Math.abs(dx) }, b];
}
function paralela(pts, d) {   // la misma ruta corrida «d» hacia el costado (bus de varias pistas)
  return pts.map((p, i) => {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)];
    let nx = -(b.y - a.y), ny = b.x - a.x; const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
    let k = 1;
    if (i > 0 && i < pts.length - 1) {
      const u1 = Math.atan2(p.y - a.y, p.x - a.x), u2 = Math.atan2(b.y - p.y, b.x - p.x);
      k = 1 / Math.max(.5, Math.cos((u2 - u1) / 2));
    }
    return { x: p.x + nx * d * k, y: p.y + ny * d * k };
  });
}
function medir(pts) { const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y)); return L; }
function pista(pts) { return { pts, L: medir(pts), largo: medir(pts).at(-1) }; }
const BUSES = [];
function bus(a, b, n, sep = 16) {
  const base = ruta(a, b), pistas = [];
  for (let i = 0; i < n; i++) pistas.push(pista(paralela(base, (i - (n - 1) / 2) * sep)));
  const B = { pistas, a, b, d0: Math.hypot(a.x - CHIP.uefi.x, a.y - CHIP.uefi.y) };
  BUSES.push(B); return B;
}
const borde = (c, lado, f) => lado === 0 ? { x: c.x + c.w / 2, y: c.y + (f - .5) * c.h * .8 } : lado === 1 ? { x: c.x - c.w / 2, y: c.y + (f - .5) * c.h * .8 }
  : lado === 2 ? { x: c.x + (f - .5) * c.w * .8, y: c.y - c.h / 2 } : { x: c.x + (f - .5) * c.w * .8, y: c.y + c.h / 2 };
// la cadena de arranque (el bus principal, más ancho)
const CADENA = [bus(borde(CHIP.uefi, 0, .5), borde(CHIP.grub, 3, .5), 7, 18),
  bus(borde(CHIP.grub, 0, .5), borde(CHIP.kernel, 3, .5), 7, 18),
  bus(borde(CHIP.kernel, 2, .5), borde(CHIP.nucleo, 0, .5), 7, 18)];
// pistas que llegan al chip UEFI en la intro (una por golpe)
const INTRO = [bus({ x: 120, y: 2700 }, borde(CHIP.uefi, 1, .3), 4), bus({ x: 300, y: 3800 }, borde(CHIP.uefi, 3, .3), 5),
  bus({ x: 1500, y: 3900 }, borde(CHIP.uefi, 3, .75), 3), bus({ x: 200, y: 2200 }, borde(CHIP.uefi, 2, .5), 6)];
// el resto de la placa
for (let i = 0; i < 40; i++) {
  const c1 = chips[Math.floor(rnd() * chips.length)], c2 = chips[Math.floor(rnd() * chips.length)];
  if (c1 === c2) continue;
  bus(borde(c1, Math.floor(rnd() * 4), rnd()), borde(c2, Math.floor(rnd() * 4), rnd()), 1 + Math.floor(rnd() * 5), 14);
}
const VIAS = Array.from({ length: 260 }, () => ({ x: rnd() * 4000, y: rnd() * 4000, r: 6 + rnd() * 8 }));

function subRuta(ctx, P, s0, s1) {   // dibuja la parte de la pista entre las distancias s0 y s1
  if (s1 <= s0) return;
  const { pts, L } = P; let empezo = false;
  for (let i = 1; i < pts.length; i++) {
    const a = L[i - 1], b = L[i]; if (b < s0) continue; if (a > s1) break;
    const f0 = cl((s0 - a) / (b - a)), f1 = cl((s1 - a) / (b - a));
    const x0 = mezcla(pts[i - 1].x, pts[i].x, f0), y0 = mezcla(pts[i - 1].y, pts[i].y, f0);
    if (!empezo) { ctx.moveTo(x0, y0); empezo = true; }
    ctx.lineTo(mezcla(pts[i - 1].x, pts[i].x, f1), mezcla(pts[i - 1].y, pts[i].y, f1));
  }
}
function puntoEn(P, s) { const { pts, L } = P; for (let i = 1; i < pts.length; i++) if (s <= L[i]) { const f = (s - L[i - 1]) / (L[i] - L[i - 1] || 1); return { x: mezcla(pts[i - 1].x, pts[i].x, f), y: mezcla(pts[i - 1].y, pts[i].y, f) }; } return pts.at(-1); }

function candado(ctx, x, y, s, luz) {
  ctx.save(); ctx.translate(x, y);
  ctx.lineWidth = s * .14; ctx.strokeStyle = luz > .05 ? 'rgba(255,214,150,' + (.35 + .65 * luz) + ')' : 'rgba(201,169,106,.35)';
  ctx.beginPath(); ctx.arc(0, -s * .28, s * .3, Math.PI, 0); ctx.lineTo(s * .3, -s * .05 - (1 - luz) * s * .0); ctx.moveTo(-s * .3, -s * .28); ctx.lineTo(-s * .3, -s * .05); ctx.stroke();
  ctx.fillStyle = luz > .05 ? 'rgba(255,214,150,' + (.3 + .7 * luz) + ')' : 'rgba(201,169,106,.25)';
  ctx.fillRect(-s * .45, -s * .05, s * .9, s * .65);
  ctx.restore();
}

// ---------------- La cámara (dónde mira, cuánto se acerca, inclinación y giro) ----------------
const CAM = [
  { t: 0, d: 0, f: t => ({ x: CHIP.uefi.x - 60, y: CHIP.uefi.y + 120, z: 1.35 + .35 * pr(t, 0, G.drop), r: -18 + 10 * pr(t, 0, G.drop), i: 58 }) },
  { t: G.drop, d: 0, f: t => { const p = sale5(pr(t, G.drop, G.drop + 1.1)); return { x: mezcla(CHIP.uefi.x, 2000, p), y: mezcla(CHIP.uefi.y, 2150, p), z: mezcla(1.7, .36, p), r: mezcla(-8, 6, p), i: mezcla(58, 38, p) }; } },
  { t: G.cadena, d: .45, f: t => { const h = cabeza(t); return { x: h.x, y: h.y + 150, z: .78, r: 10 - 18 * pr(t, G.cadena, G.eslabones[3]), i: 46 }; } },
  { t: G.nucleo, d: .35, f: t => ({ x: CHIP.nucleo.x, y: CHIP.nucleo.y + 60, z: 1.05 + .15 * pr(t, G.nucleo, G.detalles), r: -6 + 8 * pr(t, G.nucleo, G.detalles), i: mezcla(30, 12, pr(t, G.nucleo, G.detalles)) }) },
  { t: G.detalles, d: 0, f: t => detalle(t) },
  { t: G.pausa, d: 0, f: t => ({ x: CHIP.uefi.x, y: CHIP.uefi.y, z: 1.2, r: 0, i: 50 }) },
  { t: G.vamos, d: 0, f: t => ({ x: 2000, y: 2000, z: .42 + .05 * pr(t, G.vamos, G.avance), r: 4 * pr(t, G.vamos, G.avance), i: 52 }) },
  { t: G.avance, d: .6, f: t => ({ x: mezcla(CHIP.kernel.x, CHIP.ca.x, suave(pr(t, G.avance + 1.6, G.avance + 2.6))), y: mezcla(CHIP.kernel.y, CHIP.ca.y, suave(pr(t, G.avance + 1.6, G.avance + 2.6))) + 80, z: .95, r: -10 + 14 * pr(t, G.avance, G.fin), i: 48 }) },
  { t: G.fin, d: .5, f: t => ({ x: CHIP.nucleo.x, y: CHIP.nucleo.y, z: .3, r: 0, i: 62 }) },
];
const DETALLES = [
  { c: CHIP.uefi, z: 2.6, r: 22, i: 40 }, { c: CHIP.llaves, z: 2.4, r: -15, i: 50 }, { c: CHIP.grub, z: 2.7, r: 8, i: 35 },
  { c: CHIP.sbat, z: 2.6, r: -25, i: 55 }, { c: CHIP.tpm, z: 2.8, r: 14, i: 45 }, { c: CHIP.ca, z: 2.5, r: -6, i: 50 },
];
function detalle(t) {
  let k = 0; G.cortes.forEach((c, i) => { if (t >= c) k = i; });
  const D = DETALLES[k], p = pr(t, G.cortes[k], G.cortes[k] + .5);
  return { x: D.c.x - 40 + 80 * p, y: D.c.y + 40, z: D.z * (1.06 - .06 * sale(p)), r: D.r + 6 * p, i: D.i };
}
function camara(t) {
  let k = 0; CAM.forEach((c, i) => { if (t >= c.t) k = i; });
  const c = CAM[k], a = c.f(t);
  if (!c.d) return a;
  const b = CAM[k - 1].f(c.t), m = suave(pr(t, c.t, c.t + c.d)), o = {};
  for (const q in a) o[q] = mezcla(b[q], a[q], m);
  return o;
}

// ---------------- La energía ----------------
// el pulso de la cadena llega a cada chip justo en su golpe
function cabeza(t) {
  const [e0, e1, e2, e3] = G.eslabones;
  const tramo = (B, a, b) => puntoEn(B.pistas[3], B.pistas[3].largo * suave(pr(t, a, b)));
  if (t < e0) return { x: CHIP.uefi.x, y: CHIP.uefi.y };
  if (t < e1) return tramo(CADENA[0], e0, e1);
  if (t < e2) return tramo(CADENA[1], e1, e2);
  return tramo(CADENA[2], e2, e3);
}
function encendidoCadena(t, i) {   // cuánto de cada tramo de la cadena está encendido (0 a 1)
  const e = G.eslabones; return suave(pr(t, e[i], e[i + 1]));
}

const ctx = $('placa').getContext('2d'), fx = $('encima').getContext('2d');

function dibujarPlaca(t, f) {
  const cam = camara(t);
  // sacudón en los golpes fuertes
  let sac = 0; for (const g of [G.drop, ...G.eslabones, G.onda, ...G.cortes, G.trucos, G.vamos, G.fortnite]) if (t >= g) sac = Math.max(sac, 1 - pr(t, g, g + .25));
  const az = azar(f + 3), sx = (az() - .5) * 26 * sac, sy = (az() - .5) * 26 * sac;
  $('placa').style.transform = 'translate(' + sx + 'px,' + sy + 'px) rotateX(' + cam.i + 'deg)';
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = '#040404'; ctx.fillRect(0, 0, 2200, 4400);
  ctx.setTransform(1, 0, 0, 1, 1100, 2200); ctx.rotate(cam.r * Math.PI / 180); ctx.scale(cam.z, cam.z); ctx.translate(-cam.x, -cam.y);
  const Z = cam.z;
  // fondo de la placa: cuadrícula muy tenue
  ctx.strokeStyle = 'rgba(201,169,106,.045)'; ctx.lineWidth = 1 / Z; ctx.beginPath();
  for (let g = 0; g <= 4000; g += 100) { ctx.moveTo(g, 0); ctx.lineTo(g, 4000); ctx.moveTo(0, g); ctx.lineTo(4000, g); }
  ctx.stroke();
  // pistas apagadas
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.strokeStyle = 'rgba(201,169,106,.16)'; ctx.lineWidth = 5; ctx.beginPath();
  for (const B of BUSES) for (const P of B.pistas) subRuta(ctx, P, 0, P.largo);
  ctx.stroke();
  // vías y pads
  ctx.fillStyle = 'rgba(201,169,106,.22)'; ctx.beginPath();
  for (const v of VIAS) { ctx.moveTo(v.x + v.r, v.y); ctx.arc(v.x, v.y, v.r, 0, 6.2832); }
  for (const B of BUSES) for (const P of B.pistas) { const p = P.pts[0], q = P.pts.at(-1); ctx.moveTo(p.x + 9, p.y); ctx.arc(p.x, p.y, 9, 0, 6.2832); ctx.moveTo(q.x + 9, q.y); ctx.arc(q.x, q.y, 9, 0, 6.2832); }
  ctx.fill();

  // energía: lista de [pista, desde, hasta, brillo]
  const luz = [];
  G.intro.forEach((g, i) => { if (t >= g) for (const P of INTRO[i].pistas) {
    const p = sale(pr(t, g, g + .55)), resto = t < G.carga ? .55 : .55 * (1 - pr(t, G.carga, G.carga + .3));
    luz.push([P, Math.max(0, P.largo * p - 260), P.largo * p, 1 - pr(t, g + .5, g + .8)]); if (p >= 1) luz.push([P, 0, P.largo, resto * (t < G.drop ? 1 : 0)]);
  } });
  if (t >= G.drop) {   // inundación desde el chip UEFI
    const R = 5200 * sale(pr(t, G.drop, G.drop + 1.3)), queda = mezcla(1, .2, pr(t, G.drop + .8, G.cadena + .3)) * (t < G.vamos ? 1 : .55);
    for (const B of BUSES) for (const P of B.pistas) { const s = cl(R - B.d0, 0, P.largo); if (s > 0) { luz.push([P, 0, s, queda]); luz.push([P, Math.max(0, s - 220), s, s < P.largo ? 1 : 0]); } }
  }
  if (t >= G.eslabones[0]) CADENA.forEach((B, i) => { const e = encendidoCadena(t, i); for (const P of B.pistas) {
    luz.push([P, 0, P.largo * e, 1]); if (e > 0 && e < 1) luz.push([P, Math.max(0, P.largo * e - 300), P.largo * e, 1.6]); } });
  // brillo ancho y luego el centro blanco
  ctx.globalCompositeOperation = 'lighter';
  for (const [ancho, color] of [[34, 'rgba(255,170,70,A)'], [14, 'rgba(255,200,120,A)'], [4.5, 'rgba(255,246,228,A)']]) {
    for (const nivel of [.25, .5, 1]) {
      ctx.strokeStyle = color.replace('A', (ancho > 20 ? .07 : ancho > 10 ? .22 : .9) * nivel); ctx.lineWidth = ancho; ctx.beginPath();
      for (const [P, a, b, br] of luz) if (br > nivel - (nivel === .25 ? .25 : nivel === .5 ? .25 : .5) && br <= (nivel === 1 ? 9 : nivel)) subRuta(ctx, P, a, b);
      ctx.stroke();
    }
  }
  ctx.globalCompositeOperation = 'source-over';

  // chips
  for (const c of chips) {
    const x0 = c.x - c.w / 2, y0 = c.y - c.h / 2;
    ctx.fillStyle = 'rgba(201,169,106,.3)';   // patas
    const np = Math.max(3, Math.floor(c.w / 34));
    for (let i = 0; i < np; i++) { const px = x0 + (i + .5) * c.w / np - 5; ctx.fillRect(px, y0 - 16, 10, 16); ctx.fillRect(px, y0 + c.h, 10, 16); }
    const nq = Math.max(3, Math.floor(c.h / 34));
    for (let i = 0; i < nq; i++) { const py = y0 + (i + .5) * c.h / nq - 5; ctx.fillRect(x0 - 16, py, 16, 10); ctx.fillRect(x0 + c.w, py, 16, 10); }
    const g = ctx.createLinearGradient(x0, y0, x0 + c.w, y0 + c.h);
    g.addColorStop(0, '#191714'); g.addColorStop(.5, '#0c0b0a'); g.addColorStop(1, '#141210');
    ctx.fillStyle = g; ctx.fillRect(x0, y0, c.w, c.h);
    ctx.strokeStyle = 'rgba(201,169,106,' + (c.chico ? .18 : .4) + ')'; ctx.lineWidth = 3; ctx.strokeRect(x0, y0, c.w, c.h);
    ctx.beginPath(); ctx.arc(x0 + 26, y0 + 26, 8, 0, 6.2832); ctx.stroke();   // marca de la pata 1
    if (c.txt) {
      ctx.fillStyle = 'rgba(232,212,170,.85)'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.font = '700 ' + Math.round(Math.min(56, c.w * .16)) + 'px "DejaVu Sans Mono",monospace'; ctx.fillText(c.txt, c.x, c.y + (c.sub ? c.h * .2 : 0));
      if (c.sub) { ctx.font = '600 ' + Math.round(c.w * .065) + 'px "DejaVu Sans Mono",monospace'; ctx.fillStyle = 'rgba(201,169,106,.55)'; ctx.fillText(c.sub, c.x, c.y + c.h * .34); }
    }
  }
  // candados de la cadena: se cierran y brillan cuando el pulso llega
  CANDADO.forEach((k, i) => { const c = CHIP[k]; const l = t >= G.eslabones[i] ? Math.max(.55, 1 - pr(t, G.eslabones[i], G.eslabones[i] + .6) * .45) : (k === 'uefi' && t >= G.intro[3] && t < G.drop ? .5 + .5 * Math.sin(t * 30) ** 2 : 0);
    candado(ctx, c.x, c.y - c.h * .14, c.w * .32, l);
    if (t >= G.eslabones[i] && t < G.eslabones[i] + .5) {   // destello del chip verificado
      ctx.globalCompositeOperation = 'lighter'; const p = pr(t, G.eslabones[i], G.eslabones[i] + .5);
      ctx.strokeStyle = 'rgba(255,214,150,' + (1 - p) + ')'; ctx.lineWidth = 10; ctx.strokeRect(c.x - c.w / 2 - 30 * p, c.y - c.h / 2 - 30 * p, c.w + 60 * p, c.h + 60 * p);
      ctx.globalCompositeOperation = 'source-over';
    }
  });
  // el núcleo de MoonOS: luna grabada que se enciende
  const N = CHIP.nucleo, ln = t >= G.eslabones[3] ? 1 : 0;
  const R = N.w * .3;
  ctx.save(); ctx.translate(N.x, N.y);
  if (ln) { ctx.globalCompositeOperation = 'lighter'; const gl = ctx.createRadialGradient(0, 0, 0, 0, 0, R * 2.4);
    gl.addColorStop(0, 'rgba(255,196,110,' + (.35 + .1 * Math.sin(t * 6)) + ')'); gl.addColorStop(1, 'rgba(255,170,70,0)'); ctx.fillStyle = gl;
    ctx.beginPath(); ctx.arc(0, 0, R * 2.4, 0, 6.2832); ctx.fill(); ctx.globalCompositeOperation = 'source-over'; }
  ctx.beginPath(); ctx.arc(0, 0, R, 0, 6.2832); ctx.clip();   // la luna: el círculo menos otro corrido
  ctx.beginPath(); ctx.arc(0, 0, R, 0, 6.2832); ctx.moveTo(R * .45 + R * .91, -R * .39); ctx.arc(R * .45, -R * .39, R * .91, 0, 6.2832);
  const gm = ctx.createLinearGradient(-R, -R, R, R); gm.addColorStop(0, ln ? '#fff7e6' : '#3a3122'); gm.addColorStop(.5, ln ? '#ffc46e' : '#2a241a'); gm.addColorStop(1, ln ? '#a87a2c' : '#1c1812');
  ctx.fillStyle = gm; ctx.fill('evenodd');
  ctx.restore();
  // ondas que salen del núcleo
  for (const g of [G.eslabones[3], G.nucleo, G.onda]) if (t >= g && t < g + 1.2) {
    const p = pr(t, g, g + 1.2); ctx.globalCompositeOperation = 'lighter';
    ctx.strokeStyle = 'rgba(255,214,150,' + .8 * (1 - p) + ')'; ctx.lineWidth = 6 + 20 * (1 - p);
    ctx.beginPath(); ctx.arc(N.x, N.y, N.w * (.5 + 2.6 * sale(p)), 0, 6.2832); ctx.stroke(); ctx.globalCompositeOperation = 'source-over';
  }
  // el chip UEFI junta carga antes del drop
  if (t >= G.carga && t < G.drop + .2) {
    const U = CHIP.uefi, p = pr(t, G.carga, G.drop); ctx.globalCompositeOperation = 'lighter';
    const gl = ctx.createRadialGradient(U.x, U.y, 0, U.x, U.y, 500 * (1 - .7 * p));
    gl.addColorStop(0, 'rgba(255,240,210,' + (.3 + .7 * p) + ')'); gl.addColorStop(1, 'rgba(255,170,70,0)');
    ctx.fillStyle = gl; ctx.beginPath(); ctx.arc(U.x, U.y, 500, 0, 6.2832); ctx.fill(); ctx.globalCompositeOperation = 'source-over';
  }
}

function efectos(t, f) {   // chispas, grano, raya de luz anamórfica
  fx.clearRect(0, 0, ${W}, ${H});
  const r = azar(f * 7919 + 1);
  fx.fillStyle = 'rgba(255,240,220,.04)'; for (let i = 0; i < 1100; i++) fx.fillRect(r() * ${W}, r() * ${H}, 2, 2);
  // chispas que vuelan en los golpes fuertes
  fx.globalCompositeOperation = 'lighter';
  for (const g of [G.drop, G.eslabones[3], G.fortnite]) if (t >= g && t < g + 1.4) {
    const rr = azar(Math.round(g * 100)), p = pr(t, g, g + 1.4), cx = ${W} / 2, cy = g === G.fortnite ? 920 : 840;
    for (let i = 0; i < 90; i++) {
      const an = rr() * 6.2832, v = 300 + rr() * 1300, d = v * sale(p), x = cx + Math.cos(an) * d, y = cy + Math.sin(an) * d + 400 * p * p;
      fx.strokeStyle = 'rgba(255,' + (190 + Math.floor(rr() * 60)) + ',120,' + (1 - p) + ')'; fx.lineWidth = 2 + rr() * 3;
      fx.beginPath(); fx.moveTo(x, y); fx.lineTo(x - Math.cos(an) * 30 * (1 - p), y - Math.sin(an) * 30 * (1 - p)); fx.stroke();
    }
  }
  // raya de luz horizontal en el drop y en «FORTNITE»
  for (const [g, y] of [[G.drop, 860], [G.fortnite, 980]]) if (t >= g && t < g + .7) {
    const p = pr(t, g, g + .7), gl = fx.createLinearGradient(0, 0, ${W}, 0);
    gl.addColorStop(0, 'rgba(255,190,100,0)'); gl.addColorStop(.5, 'rgba(255,246,228,' + (1 - p) + ')'); gl.addColorStop(1, 'rgba(255,190,100,0)');
    fx.fillStyle = gl; fx.fillRect(0, y - 3 - 6 * (1 - p), ${W}, 6 + 12 * (1 - p));
  }
  fx.globalCompositeOperation = 'source-over';
}

function pintar(t) {
  const f = Math.round(t * FPS);
  dibujarPlaca(t, f);
  efectos(t, f);
  // destellos blancos
  let fl = 0;
  if (t >= G.drop) fl = Math.max(fl, 1 - pr(t, G.drop, G.drop + .35));
  if (t >= G.fortnite) fl = Math.max(fl, .7 * (1 - pr(t, G.fortnite, G.fortnite + .3)));
  if (t >= G.fin) fl = Math.max(fl, .22 * (1 - pr(t, G.fin, G.fin + .2)));
  G.cortes.forEach(c => { if (t >= c) fl = Math.max(fl, .35 * (1 - pr(t, c, c + .12))); });
  if (t >= G.carga && t < G.drop) fl = Math.max(fl, .5 * Math.pow(pr(t, G.carga + .2, G.drop), 3));
  $('flash').style.opacity = fl;
  // la placa se apaga un instante antes del drop y al final
  const apagar = (t >= G.carga && t < G.drop ? .75 * pr(t, G.carga, G.carga + .15) : 0) + (t >= G.aviso && t < G.carga ? .35 : 0)
    + (t >= G.pausa && t < G.vamos ? .92 : 0) + (t >= G.vamos && t < G.avance ? .45 : 0) + (t >= G.avance && t < G.fin ? .25 : 0) + (t >= G.fin ? .85 * pr(t, G.fin, G.fin + .5) : 0);
  $('escena').style.opacity = cl(1 - apagar) * pr(t, 0, .4) * (1 - pr(t, DUR - .3, DUR));
  // frases
  const fr = $('frase'); let F = null; for (const x of FRASES) if (t >= x[0] && t < x[1]) F = x;
  if (F) { if (fr.dataset.k !== String(F[0])) { fr.innerHTML = F[2]; fr.className = F[3] || ''; fr.dataset.k = F[0]; }
    const e = pr(t, F[0], F[0] + .18), s2 = 1 - pr(t, F[1] - .14, F[1]);
    fr.style.opacity = Math.min(e, s2);
    fr.style.transform = F[3] === 'grande' ? 'scale(' + (1.25 - .25 * sale5(e)) + ')' : 'translateY(' + (24 * (1 - sale(e))) + 'px)';
  } else fr.style.opacity = 0;
  // ESTAMOS AÑADIENDO… / FORTNITE
  const v = $('vamos'); v.style.opacity = t >= G.vamos && t < G.avance ? 1 - pr(t, G.avance - .2, G.avance) : 0;
  const pa = sale(pr(t, G.vamos, G.vamos + .5)), pb = pr(t, G.fortnite, G.fortnite + .25);
  v.querySelector('.a').style.opacity = pa; v.querySelector('.a').style.letterSpacing = (.34 - .14 * pa) + 'em';
  const b = v.querySelector('.b'); b.style.opacity = pb > 0 ? 1 : 0;
  b.style.transform = 'scale(' + (1.6 - .6 * sale5(pb) + .03 * pr(t, G.fortnite + .25, G.avance)) + ')';
  b.style.clipPath = 'inset(0 ' + (100 - 100 * sale(pr(t, G.fortnite, G.fortnite + .18))) + '% 0 0)';
  // cierre
  const fi = $('fin'); fi.style.opacity = Math.min(sale(pr(t, G.fin, G.fin + .4)), 1 - pr(t, DUR - .25, DUR));
  $('luna').style.transform = 'scale(' + (.85 + .15 * sale(pr(t, G.fin, G.fin + .8))) + ')';
  $('halo').setAttribute('r', 90 + 8 * Math.sin(t * 5));
}
</script></body></html>`;

(async () => {
  const navegador = await chromium.launch();
  const pagina = await navegador.newPage({ viewport: { width: W, height: H } });
  await pagina.setContent(HTML, { waitUntil: 'load' });
  await pagina.evaluate(() => document.fonts.ready);
  if (BOCETOS) {
    fs.mkdirSync(SALIDA, { recursive: true });
    for (const t of (args[2] || '2.5,4.8,5.6,8.0,10.0,11.9,14.6,16.4').split(',').map(Number)) {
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
