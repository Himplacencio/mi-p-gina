// Escenas planas del video de felices fiestas (canvas). pintar(c, t) dibuja el momento t; mide 1080x1920.
// 6-8 cielo · 8-11,5 cuadrícula con la isla · 11,5-13,5 tarjeta · 15-16 código · 18-20 «2027» · 20-23,5 cierre
// pantalla(c, t) dibuja lo que se ve en el notebook a oscuras (13,5-15 y 16-18), 1600x1000.
const W = 1080, H = 1920, PI2 = Math.PI * 2;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sv = (a, b, t) => { const s = cl((t - a) / (b - a)); return s * s * (3 - 2 * s); }, mz = (a, b, u) => a + (b - a) * u;
const ex = (a, b, t) => { const s = cl((t - a) / (b - a)); return s >= 1 ? 1 : 1 - Math.pow(2, -10 * s); }, en = (a, b, t) => { const s = cl((t - a) / (b - a)); return s * s * s; };
const re = (s, w = 14, z = .6) => { if (s <= 0) return 0; const d = w * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w * s) * (Math.cos(d * s) + z * w / d * Math.sin(d * s)); };
const azar = n => { let x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const IMG = {};                                                             // logo, nubes: los carga dibujar.js

function rr(c, x, y, w, h, r) { r = Math.max(0, Math.min(r, w / 2, h / 2)); c.beginPath(); c.roundRect(x, y, Math.max(0, w), Math.max(0, h), r); }
function tx(c, s, x, y, tam, peso = 500, col = '#fff', al = 'left', ls = -.01, fam = 'Inter') { c.font = `${peso} ${tam}px ${fam}`; c.letterSpacing = ls * tam + 'px'; c.textAlign = al; c.textBaseline = 'alphabetic'; c.fillStyle = col; c.fillText(s, x, y); }
function an(c, s, tam, peso, ls = -.01, fam = 'Inter') { c.font = `${peso} ${tam}px ${fam}`; c.letterSpacing = ls * tam + 'px'; return c.measureText(s).width; }
function con(c, f) { c.save(); f(); c.restore(); }
function luna(c, x, y, R, col, corte = 1) {                                 // la luna del logo; corte 0 = redonda
  c.fillStyle = col; const cx = .44, cy = -.30, r = .80, k = mz(1.9, 1, corte); c.save(); c.translate(x, y); c.scale(R, R);
  const p = new Path2D(); p.arc(0, 0, 1, 0, PI2); if (corte > 0) { const q = new Path2D(); q.rect(-3, -3, 6, 6); q.arc(cx * k, cy * k, r, 0, PI2, true); c.clip(q, 'evenodd'); } c.fill(p); c.restore();
}

// ---------- 1. el cielo ----------
function copo(c, x, y, R, t) {
  // seis pétalos que entran girando; se estiran en ramas de copo y al final se juntan en la luna
  const e0 = 6.02, ram = sv(6.62, 6.92, t) * (1 - sv(7.14, 7.36, t)), jun = sv(7.16, 7.42, t), gi = mz(-2.6, 0, ex(6.0, 7.0, t)) + (t - 6) * .55 + 1.5 * en(7.1, 7.45, t), sale = 1 - sv(.90, 1, jun);
  c.save(); c.translate(x, y); c.rotate(gi); c.globalAlpha = sale;
  for (let i = 0; i < 6 && sale > 0; i++) {
    const k = re(t - e0 - .055 * i, 13, .62); if (k <= 0) continue; const d = R * .56 * k * (1 - jun), r = mz(R * .46 * k, R * .115, ram) * (1 - jun) + R * .80 * jun;
    c.save(); c.rotate(PI2 * i / 6); const g = c.createLinearGradient(-r, -d - r, r, -d + r); g.addColorStop(0, '#ffffff'); g.addColorStop(.62, '#f1efff'); g.addColorStop(1, '#c9c6fb'); c.fillStyle = g;
    c.shadowColor = 'rgba(70,60,190,.30)'; c.shadowBlur = 26 * K * (1 - ram) * (1 - jun); c.shadowOffsetX = 8 * K * (1 - ram) * (1 - jun);
    const L = mz(d, R * 1.12, ram) * (1 - jun); c.beginPath(); c.roundRect(-r, -L - r, 2 * r, mz(2 * r, L + r, ram), r); c.fill();
    if (ram > .02) { c.shadowBlur = 0; c.lineCap = 'round'; c.strokeStyle = '#eceaff'; c.lineWidth = R * .15 * ram;
      for (const [p, l] of [[.46, .30], [.78, .24]]) for (const s of [-1, 1]) { const pp = p * (1 - jun); c.beginPath(); c.moveTo(0, -R * 1.12 * pp); c.lineTo(s * R * l * ram, -R * 1.12 * pp - R * l * .72 * ram); c.stroke(); } }
    c.restore();
  }
  c.restore();
  if (jun > .6) { const a = sv(.6, .9, jun), co = sv(7.38, 7.62, t); c.globalAlpha = a; const g = c.createLinearGradient(x - R, y - R, x + R, y + R); g.addColorStop(0, '#ffffff'); g.addColorStop(1, '#dcd8ff'); luna(c, x, y, R * .82 * (1 + .06 * Math.sin(co * Math.PI)), g, co); c.globalAlpha = 1; }
}
function cielo(c, t) {
  const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#101a5e'); g.addColorStop(.45, '#2b3da6'); g.addColorStop(.8, '#6f7fe6'); g.addColorStop(1, '#a9b0ff'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 90; i++) { c.globalAlpha = (.25 + .6 * azar(i + 9)) * (.6 + .4 * Math.sin(t * 5 + i)); c.fillStyle = '#fff'; c.beginPath(); c.arc(azar(i) * W, azar(i + 300) * H * .62, 1 + 2 * azar(i + 600) ** 3, 0, PI2); c.fill(); } c.globalAlpha = 1;
  const z = 1.05 + .035 * (t - 6) + .9 * en(7.76, 8.03, t); con(c, () => { c.translate(W / 2, H * .5); c.scale(z, z); c.translate(-W / 2 - 14 * (t - 6), -H * .5 + 40 * (1 - ex(6, 7.2, t))); c.drawImage(IMG.nubes, 0, 0, W, H); });
  const h = c.createRadialGradient(W / 2, 800, 40, W / 2, 800, 620); h.addColorStop(0, 'rgba(190,185,255,.42)'); h.addColorStop(1, 'rgba(190,185,255,0)'); c.fillStyle = h; c.fillRect(0, 0, W, H);
  con(c, () => { const s = 1 + 1.1 * en(7.76, 8.04, t); c.translate(W / 2, 800); c.scale(s, s); copo(c, 0, 0, 190, t); });
  for (let i = 0; i < 150; i++) { const p = .35 + azar(i + 40) ** 2 * 1.3, v = 150 * p, x = (azar(i + 1) * 1300 + 34 * p * Math.sin(t * 1.4 + i) - 30 * (t - 6)) % 1300 - 90, y = (azar(i + 77) * 2100 + v * (t - 5)) % 2100 - 90; c.globalAlpha = .28 + .6 * azar(i + 500); c.fillStyle = '#fff'; c.beginPath(); c.arc(x, y, 3.1 * p, 0, PI2); c.fill(); } c.globalAlpha = 1;
}

// ---------- 2. la cuadrícula y la isla ----------
const TX = { terminal: c => { c.lineWidth = 15; c.lineCap = c.lineJoin = 'round'; c.beginPath(); c.moveTo(-42, -34); c.lineTo(-6, 0); c.lineTo(-42, 34); c.moveTo(10, 36); c.lineTo(48, 36); c.stroke(); },
  mando: c => { c.beginPath(); c.moveTo(-52, -44); c.bezierCurveTo(-20, -54, 20, -54, 52, -44); c.bezierCurveTo(84, -34, 98, 40, 82, 56); c.bezierCurveTo(66, 70, 48, 40, 32, 26); c.lineTo(-32, 26); c.bezierCurveTo(-48, 40, -66, 70, -82, 56); c.bezierCurveTo(-98, 40, -84, -34, -52, -44); c.fill(); c.globalCompositeOperation = 'destination-out'; c.fillRect(-54, -14, 36, 11); c.fillRect(-41.5, -26.5, 11, 36); for (const [x, y] of [[36, -26], [52, -10], [36, 6], [20, -10]]) { c.beginPath(); c.arc(x, y, 6.6, 0, PI2); c.fill(); } },
  corazon: c => { c.beginPath(); c.moveTo(0, 62); c.bezierCurveTo(-92, 2, -78, -62, -36, -62); c.bezierCurveTo(-14, -62, 0, -44, 0, -34); c.bezierCurveTo(0, -44, 14, -62, 36, -62); c.bezierCurveTo(78, -62, 92, 2, 0, 62); c.fill(); },
  nota: c => { c.lineWidth = 13; c.beginPath(); c.moveTo(-24, 36); c.lineTo(-24, -38); c.lineTo(38, -52); c.lineTo(38, 22); c.stroke(); for (const [x, y] of [[-42, 38], [20, 24]]) { c.beginPath(); c.ellipse(x, y, 23, 17, -.35, 0, PI2); c.fill(); } c.beginPath(); c.moveTo(-30, -40); c.lineTo(44, -58); c.lineTo(44, -32); c.lineTo(-30, -14); c.fill(); },
  pino: c => { for (const [y, w, h] of [[-74, 38, 50], [-42, 54, 56], [-6, 70, 60]]) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y + h); c.lineTo(-w, y + h); c.closePath(); c.lineJoin = 'round'; c.lineWidth = 10; c.stroke(); c.fill(); } c.fillRect(-11, 54, 22, 26); },
  copo: c => { c.lineWidth = 11; c.lineCap = 'round'; for (let i = 0; i < 6; i++) { c.rotate(PI2 / 6); c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -66); c.moveTo(-17, -56); c.lineTo(0, -40); c.lineTo(17, -56); c.stroke(); } },
  luna: c => luna(c, 0, 0, 62, c.fillStyle), escudo: c => { c.beginPath(); c.moveTo(0, -66); c.lineTo(54, -46); c.lineTo(54, 4); c.bezierCurveTo(54, 40, 26, 58, 0, 70); c.bezierCurveTo(-26, 58, -54, 40, -54, 4); c.lineTo(-54, -46); c.closePath(); c.lineJoin = 'round'; c.lineWidth = 8; c.stroke(); c.fill(); },
  regalo: c => { c.lineJoin = 'round'; rr(c, -58, -10, 116, 74, 12); c.fill(); rr(c, -68, -40, 136, 34, 10); c.fill(); c.lineWidth = 12; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(0, -42); c.bezierCurveTo(s * 14, -86, s * 62, -84, s * 48, -56); c.bezierCurveTo(s * 40, -42, s * 16, -42, 0, -42); c.stroke(); } c.globalCompositeOperation = 'destination-out'; c.fillRect(-7, -40, 14, 104); } };
const CAPA = document.createElement('canvas');
function icono(c, n, x, y, k, col, alfa = 1) {                                        // en su propia capa: así los huecos no agujerean la escena
  const m = Math.ceil(240 * k * K); if (CAPA.width < m) CAPA.width = CAPA.height = m; const q = CAPA.getContext('2d'); q.setTransform(1, 0, 0, 1, 0, 0); q.globalCompositeOperation = 'source-over'; q.clearRect(0, 0, m, m); q.setTransform(k * K, 0, 0, k * K, m / 2, m / 2); q.fillStyle = q.strokeStyle = col; TX[n](q);
  c.save(); c.globalAlpha *= alfa; c.translate(x, y); c.scale(1 / K, 1 / K); c.drawImage(CAPA, 0, 0, m, m, -m / 2, -m / 2, m, m); c.restore(); q.globalCompositeOperation = 'source-over';
}
const LOZAS = [[60, 400, 320, 270, '#bcbdc3', 'terminal', 1.15], [400, 400, 620, 270, '#a7a9b0', 'mando', 1.25], [60, 690, 320, 400, '#cdced4', 'corazon', 1.2], [400, 690, 300, 400, '#a9abb2', null, 1], [720, 690, 300, 400, '#ee6f7d', 'regalo', 1.35], [60, 1110, 640, 190, '#cbccd2', 'nota', .95], [720, 1110, 300, 330, '#a3a5ac', 'pino', 1.2], [60, 1320, 310, 290, '#b2b4bb', 'copo', 1.15], [390, 1320, 310, 290, '#d3d4d9', 'luna', 1.1], [720, 1460, 300, 150, '#c3c4cb', 'escudo', .72]];
function flecha(c, x, y, k = 1, a = 0) { con(c, () => { c.translate(x, y); c.rotate(a); c.scale(k, k); c.beginPath(); c.moveTo(0, 0); c.lineTo(0, 74); c.lineTo(17, 58); c.lineTo(29, 86); c.lineTo(43, 80); c.lineTo(31, 53); c.lineTo(54, 52); c.closePath(); c.lineJoin = 'round'; c.lineWidth = 9; c.strokeStyle = '#fff'; c.stroke(); c.fillStyle = '#0b0b0d'; c.fill(); }); }
function mano(c, x, y, k = 1) { con(c, () => { c.translate(x, y); c.scale(k, k); const p = new Path2D(); p.roundRect(-34, -30, 19, 44, 9.5); p.roundRect(-15, -37, 19, 50, 9.5); p.roundRect(4, -35, 19, 48, 9.5); p.roundRect(23, -27, 18, 42, 9); p.roundRect(-44, -4, 24, 38, 12); p.roundRect(-36, -8, 77, 52, 24); c.lineJoin = 'round'; c.lineWidth = 11; c.strokeStyle = '#0b0b0d'; c.stroke(p); c.fillStyle = '#fff'; c.fill(p); c.lineWidth = 4; c.lineCap = 'round'; c.beginPath(); for (const a of [-14, 5, 24]) { c.moveTo(a, -16); c.lineTo(a, 2); } c.stroke(); }); }
function ficha(c, x, y, k, giro, alfa = 1) {                                // la ficha roja «Regalo»
  con(c, () => { c.globalAlpha *= alfa; c.translate(x, y); c.rotate(giro); c.scale(k, k); c.shadowColor = 'rgba(120,20,40,.30)'; c.shadowBlur = 26 * K; c.shadowOffsetY = 10 * K; rr(c, -112, -39, 224, 78, 39); c.fillStyle = '#e4485b'; c.fill(); c.shadowColor = 'transparent'; icono(c, 'regalo', -66, 2, .30, '#fff'); tx(c, 'Regalo', -34, 15, 43, 550, '#fff', 'left', -.02); });
}
const IY = 890;                                                             // altura de la isla en la cuadrícula
function cuadricula(c, t) {
  c.fillStyle = '#fdf9ef'; c.fillRect(0, 0, W, H); const z = 1 + .055 * ex(8, 11.2, t), fuera = en(10.95, 11.55, t), foco = ex(10.05, 10.7, t);
  c.save(); c.translate(W / 2, IY); c.scale(z * (1 + .04 * foco), z * (1 + .04 * foco)); c.translate(-W / 2, -IY);
  LOZAS.forEach(([x, y, w, h, col, ic, k], i) => {
    const s = re(t - 7.98 - .045 * [3, 5, 0, 1, 6, 2, 7, 4, 8, 9][i], 11, .70), cx = x + w / 2, cy = y + h / 2, dx = (cx - W / 2) * 2.6 * fuera, dy = ((cy - IY) * 2.4 + (Math.abs(cy - IY) < 30 ? 1300 * (cx < W / 2 ? -1 : 1) * 0 : 0)) * fuera; if (s <= 0) return;
    con(c, () => { c.globalAlpha = cl(s * 1.4) * (1 - sv(.45, 1, fuera)); c.translate(cx + dx, cy + dy + 380 * (1 - s)); const q = mz(.86, 1, s) * (1 - .1 * fuera); c.scale(q, q); let f = col; if (ic === 'regalo') { const u = ex(8.45, 8.9, t); f = `rgb(${mz(167, 238, u)},${mz(169, 111, u)},${mz(176, 125, u)})`; }
      rr(c, -w / 2, -h / 2, w, h, 64); c.fillStyle = f; c.fill(); if (ic) icono(c, ic, 0, 0, k * (ic === 'regalo' ? 1 + .06 * Math.sin(cl((t - 8.45) / .5) * Math.PI) : 1), ic === 'regalo' ? '#fff' : '#50525c', ic === 'regalo' ? 1 : .52); });
  });
  isla(c, t); c.restore();
}
// cuánto mide la isla en cada momento: [ancho, alto, radio]
function medida(t) { const a = re(t - 8.12, 13, .72), b = re(t - 10.12, 12, .66), k = re(t - 11.42, 10.5, .74); return [mz(mz(150, 540, a), 860, b) + 0 * k, 116, 58]; }
function isla(c, t) {
  const [w, h] = medida(t); if (t < 8.05) return; const x0 = W / 2 - w / 2, y0 = IY - h / 2; const s = ex(8.05, 8.3, t);
  con(c, () => { c.globalAlpha = s; c.shadowColor = 'rgba(0,0,0,.26)'; c.shadowBlur = 50 * K; c.shadowOffsetY = 18 * K; rr(c, x0, y0, w, h, 58); c.fillStyle = '#000'; c.fill(); });
  con(c, () => { rr(c, x0, y0, w, h, 58); c.clip(); const g = sv(9.86, 10.0, t) * (1 - sv(10.05, 10.55, t)); if (g > 0) { const q = c.createRadialGradient(x0 + 330, IY, 10, x0 + 330, IY, 270); q.addColorStop(0, `rgba(240,80,100,${.75 * g})`); q.addColorStop(1, 'rgba(240,80,100,0)'); c.fillStyle = q; c.fillRect(x0, y0, w, h); }
    c.drawImage(IMG.logo, x0 + 18, IY - 40, 80, 80);
    if (t > 9.84) { const u = re(t - 9.84, 17, .55); ficha(c, x0 + 230, IY, mz(.72, .96, u), 0); }
    const a = 'Felices fiestas', q = sv(10.14, 10.24, t); if (q > 0) { let x = x0 + 372; [...a].forEach((l, i) => { const u = re(t - 10.16 - .022 * i, 15, .68), wl = an(c, l, 56, 600, -.02); con(c, () => { c.globalAlpha = cl(u * 1.6); tx(c, l, x, IY + 20 + 62 * (1 - u), 56, 600, '#fff', 'left', -.02); }); x += wl; }); } });
  // el puntero: entra, toma la ficha del cuadro rojo, la lleva a la isla y se va
  const p0 = [1130, 1130], p1 = [900, 960], p2 = [842, 985], p3 = [W / 2 - 15, IY + 26], p4 = [330, 1080], p5 = [420, 1240];
  if (t < 8.95) { const u = ex(8.25, 8.9, t); flecha(c, mz(p0[0], p1[0], u), mz(p0[1], p1[1], u), 1.05 - .12 * sv(8.86, 8.94, t)); }
  else if (t < 9.84) { const u = sv(9.0, 9.3, t), v = sv(9.44, 9.82, t), x = mz(mz(p1[0], p2[0], u), p3[0], v) + 10 * Math.sin(t * 9) * u * (1 - v), y = mz(mz(p1[1], p2[1], u), p3[1], v) - 70 * Math.sin(v * Math.PI); ficha(c, x - 26, y - 6, re(t - 8.95, 16, .6) * mz(1, .82, v), -.30 * re(t - 9.0, 8, .35) * (1 - v) - .05); mano(c, x + 10, y + 14, 1); }
  else { const u = ex(9.86, 10.5, t), v = sv(10.5, 10.95, t); flecha(c, mz(mz(p3[0], p4[0], u), p5[0], v), mz(mz(p3[1], p4[1], u), p5[1], v), 1.02, -.12 * Math.sin(u * 3)); }
}

// ---------- 3. la tarjeta ----------
function tarjeta(c, t) {
  if (t < 11.55) { cuadricula(c, t); if (t < 11.40) return; } else { c.fillStyle = '#fdf9ef'; c.fillRect(0, 0, W, H); }
  const k = re(t - 11.40, 10.5, .74), z = 1.04 * 1.055 * mz(1, 1 / 1.08, cl(k)) * (1 + .02 * (t - 11.5)) * (1 + .5 * en(13.22, 13.52, t)), w = mz(860, 900, k), h = mz(116, 470, k), y = mz(IY, 910, k);
  c.save(); c.translate(W / 2, y); c.scale(z, z); con(c, () => { c.shadowColor = 'rgba(0,0,0,.30)'; c.shadowBlur = 70 * K; c.shadowOffsetY = 26 * K; rr(c, -w / 2, -h / 2, w, h, mz(58, 62, k)); c.fillStyle = '#000'; c.fill(); });
  rr(c, -w / 2, -h / 2, w, h, mz(58, 62, k)); c.clip(); const L = -w / 2 + 46, T = -h / 2, q = i => { const u = ex(11.52 + .09 * i, 12.05 + .09 * i, t); c.globalAlpha = u; return 26 * (1 - u); }; let d = q(0);
  c.save(); c.drawImage(IMG.logo, L, T + 38 + d, 84, 84); tx(c, 'MoonOS', L + 106, T + 95 + d, 46, 650, '#fff', 'left', -.02); tx(c, '2026', w / 2 - 46, T + 94 + d, 38, 450, '#8d8d95', 'right'); d = q(1);
  tx(c, '1 comunidad', L, T + 188 + d, 38, 500, '#fff'); let x = L + an(c, '1 comunidad', 38, 500) + 30; const n = Math.round(43 * ex(11.7, 12.5, t)); tx(c, '+' + n, x, T + 188 + d, 38, 500, '#63d98b'); x += an(c, '+43', 38, 500) + 12; tx(c, 'novedades', x, T + 188 + d, 38, 500, '#63d98b');
  c.globalAlpha = 1; const f = 'Gracias por probarlo y por cada idea.', m = Math.floor(f.length * sv(11.95, 12.75, t)); tx(c, f.slice(0, m), L, T + 270, 43, 450, '#f2f2f5', 'left', -.015); if (m > 0 && m < f.length) { c.fillStyle = '#b7a4ff'; c.fillRect(L + an(c, f.slice(0, m), 43, 450, -.015) + 5, T + 234, 4, 46); }
  d = q(4); rr(c, L, T + 326 + d, w - 92, 92, 46); c.fillStyle = '#26262b'; c.fill(); tx(c, 'Felices fiestas para ti y los tuyos', L + 36, T + 386 + d, 38, 450, '#a9a9b3'); con(c, () => { c.translate(w / 2 - 46 - 46, T + 372 + d); c.beginPath(); c.arc(0, 0, 32, 0, PI2); c.fillStyle = '#e4485b'; c.fill(); icono(c, 'corazon', 0, 2, .26 * (1 + .18 * Math.max(0, Math.sin((t - 12.2) * 9)) * sv(12.1, 12.3, t)), '#fff'); });
  c.restore(); c.restore();
}

// ---------- 4. el código ----------
const M = '#c792ea', A = '#82aaff', V = '#a5e3b8', B = '#e6e6f0', O = '#ffcb6b', G = '#5d6177', N = '#ff9d6c';
const COD = [[['import', M], ['moonos', B]], [['from', M], ['comunidad', B], ['import', M], ['ustedes', B]], [], [['class', M], ['Navidad(Familia):', O]], [['  ', B], ['"""Un año entero,', G], ['juntos."""', G]], [], [['def', M], ['gracias(ustedes):', A]], [['  ', B], ['for', M], ['idea', B], ['in', M], ['ustedes:', B]], [['    ', B], ['moonos', B], ['.mejorar(', A], ['idea)', B]], [], [['while', M], ['hoy', B], ['<', V], ['año_2027:', N]], [['  ', B], ['gracias(', A], ['ustedes)', B]], [['  ', B], ['moonos', B], ['.crecer()', A]]];
function codigo(c, t) {
  const z = 1.0 + .07 * (t - 15) + .5 * en(15.8, 16.03, t); c.fillStyle = '#12131c'; c.fillRect(0, 0, W, H); c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2);
  c.fillStyle = '#0d0e15'; c.fillRect(-200, -200, 1500, 520); c.fillStyle = '#171925'; c.fillRect(-200, 232, 1500, 88); c.fillStyle = '#12131c'; c.fillRect(64, 232, 380, 88); c.fillStyle = '#a996ff'; c.fillRect(64, 232, 380, 5); tx(c, 'fiestas.py', 150, 290, 38, 500, '#e6e6f0'); c.beginPath(); c.arc(116, 277, 11, 0, PI2); c.fillStyle = '#e4485b'; c.fill(); tx(c, 'moonos.py', 500, 290, 38, 450, '#6b6f86'); tx(c, 'moonos  ›  fiestas.py  ›  gracias', 92, 384, 30, 450, '#5d6177');
  COD.forEach((ln, i) => {
    const y = 500 + i * 92; tx(c, String(i + 1), 104, y, 38, 450, '#3e4258', 'right', 0, '"JetBrains Mono"'); let x = 146;
    ln.forEach(([s, col], j) => {
      const w = an(c, s, 45, 500, 0, '"JetBrains Mono"'), pas = an(c, ' ', 45, 500, 0, '"JetBrains Mono"'); if (!s.trim()) { x += w; return; } const s0 = 14.98 + .30 * azar(i * 13 + j * 7 + 2) + .018 * i, a = ex(s0, s0 + .13, t), b = ex(s0 + .19, s0 + .42, t);
      if (a > 0) { const pega = /^[.(]/.test(s); if (a - b > .02) con(c, () => { rr(c, x - 8 + (w + 16) * b, y - 50, (w + 16) * (a - b), 68, 8); c.globalAlpha = .42; c.fillStyle = col; c.fill(); }); con(c, () => { c.beginPath(); c.rect(x - 8, y - 60, (w + 16) * b, 90); c.clip(); tx(c, s, x, y, 45, 500, col, 'left', 0, '"JetBrains Mono"'); }); }
      const sig = ln[j + 1]; x += w + (sig && /^[.]/.test(sig[0]) || /\($/.test(s) ? 0 : pas);
    });
  }); c.restore();
}

// ---------- 5. la pantalla del notebook a oscuras (1600x1000) ----------
function pantalla(c, t) {
  c.fillStyle = '#07070c'; c.fillRect(0, 0, 1600, 1000);
  if (t < 15.2) {
    const L = [['~', '#a996ff', ' moonos --felices-fiestas', '#ffffff'], ['', '', '', ''], ['  encendiendo las luces', '#8b8fa8', '      listo', '#7dffa8'], ['  envolviendo 43 novedades', '#8b8fa8', '   listo', '#7dffa8'], ['  colgando la luna', '#8b8fa8', '           listo', '#7dffa8'], ['', '', '', ''], ['  próxima parada', '#8b8fa8', '             2027', '#ffd98a']], n = Math.floor(170 * cl((t - 13.52) / 1.22)); let q = n;
    c.fillStyle = '#12121b'; c.fillRect(0, 0, 1600, 74); ['#ff5f57', '#febc2e', '#28c840'].forEach((k, i) => { c.fillStyle = k; c.beginPath(); c.arc(44 + 40 * i, 37, 11, 0, PI2); c.fill(); }); tx(c, 'terminal', 800, 48, 28, 500, '#7d8094', 'center'); let cx = 70, cy = 200;
    for (let i = 0; i < L.length && q > 0; i++) { const y = 200 + i * 98; let x = 70; for (const [s, k] of [[L[i][0], L[i][1]], [L[i][2], L[i][3]]]) { const m = s.slice(0, q); q -= s.length; if (m) { tx(c, m, x, y, 54, 550, k, 'left', 0, '"JetBrains Mono"'); x += an(c, m, 54, 550, 0, '"JetBrains Mono"'); } if (q <= 0) break; } q -= 2; cx = x; cy = y; }
    c.fillStyle = '#a996ff'; c.fillRect(cx + 8, cy - 46, 28, 58); return;
  }
  // la cuenta regresiva: los números bajan rápido, frenan en 3, 2, 1 y llegan a cero justo al cambiar de escena
  const g = c.createRadialGradient(800, 560, 30, 800, 560, 950); g.addColorStop(0, '#2a2468'); g.addColorStop(.55, '#120f33'); g.addColorStop(1, '#06060d'); c.fillStyle = g; c.fillRect(0, 0, 1600, 1000);
  for (let i = 0; i < 70; i++) { const y = (azar(i + 5) * 1100 + (60 + 90 * azar(i)) * (t - 15)) % 1100 - 50; c.globalAlpha = .2 + .5 * azar(i + 90); c.fillStyle = '#fff'; c.beginPath(); c.arc(azar(i + 33) * 1600, y, 1.5 + 3 * azar(i + 70), 0, PI2); c.fill(); } c.globalAlpha = 1;
  tx(c, 'FALTAN', 800, 290, 74, 400, '#cfc8ff', 'center', .16, 'Dia'); const seg = t < 16.9 ? mz(7 * 86400 - 1, 4, 1 - Math.pow(1 - cl((t - 15.95) / .95), 2.6)) : Math.max(0, 4 - (t - 16.9) / .35), late = (t - 16.9) % .35;
  const e = [Math.floor(seg / 86400), Math.floor(seg / 3600) % 24, Math.floor(seg / 60) % 60, Math.floor(seg) % 60];
  e.forEach((n, i) => { const x = 230 + 380 * i, fin = t >= 16.9 && i === 3, k = fin ? 1 + .30 * (1 - ex(0, .26, late)) : 1; con(c, () => { c.translate(x, 590); c.scale(k, k); if (fin) { c.shadowColor = '#a996ff'; c.shadowBlur = 60; } tx(c, String(n).padStart(2, '0'), 0, 0, 196, 400, fin ? '#ffffff' : '#f4f1ff', 'center', .02, 'Dia'); }); tx(c, ['DIAS', 'HORAS', 'MIN', 'SEG'][i], x, 710, 46, 400, '#8f86d8', 'center', .14, 'Dia'); if (i < 3) { c.fillStyle = '#6a5fd0'; for (const y of [490, 566]) { c.beginPath(); c.arc(x + 190, y, 11, 0, PI2); c.fill(); } } });
}

// ---------- 6. «2027» con fuegos artificiales ----------
const COL = ['#ffd98a', '#ff8f9f', '#b9a6ff', '#8fd0ff', '#ffffff'], FUE = [[18.0, 540, 620, 1.25, 2], [18.18, 250, 420, .9, 0], [18.42, 830, 360, 1.0, 1], [18.72, 210, 860, .85, 3], [18.95, 880, 800, .95, 0], [19.25, 540, 330, 1.05, 2], [19.5, 300, 560, .8, 1]];
function fuegos(c, t, hasta = 99) {
  c.save(); c.globalCompositeOperation = 'lighter'; c.lineCap = 'round';
  for (const [t0, x, y, k, q] of FUE) { const s = t - t0; if (s < 0 || s > 1.7 || t0 > hasta) continue; const f = Math.exp(-s * 26), h = c.createRadialGradient(x, y, 0, x, y, 520 * k); h.addColorStop(0, `rgba(200,190,255,${.5 * Math.exp(-s * 5)})`); h.addColorStop(1, 'rgba(200,190,255,0)'); c.fillStyle = h; c.fillRect(0, 0, W, H);
    for (let i = 0; i < 110; i++) { const a = PI2 * azar(i + t0 * 31), v = (.30 + .70 * Math.sqrt(azar(i * 3 + t0 * 7))) * 470 * k, pos = u => { const d = v * (1 - Math.exp(-u * 3.3)); return [x + Math.cos(a) * d, y + Math.sin(a) * d + 150 * u * u]; }; const [x1, y1] = pos(s), [x0, y0] = pos(Math.max(0, s - .085)), vida = cl(1 - s / (1.0 + .7 * azar(i + 9))); if (vida <= 0) continue; c.globalAlpha = Math.pow(vida, 1.3) * (s > .7 ? .55 + .45 * Math.sin(t * 60 + i * 5) : 1); c.strokeStyle = i % 5 ? COL[q] : '#fff'; c.lineWidth = 5.2 * k * (.45 + .55 * vida); c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke(); } }
  c.restore();
}
function anio(c, t) {
  const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#05050d'); g.addColorStop(.55, '#120f38'); g.addColorStop(1, '#2a2270'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 110; i++) { c.globalAlpha = .15 + .5 * azar(i + 3); c.fillStyle = '#fff'; c.beginPath(); c.arc(azar(i + 8) * W, azar(i + 44) * H * .8, 1 + 1.6 * azar(i + 5), 0, PI2); c.fill(); } c.globalAlpha = 1;
  // la ciudad de abajo: siluetas con ventanas encendidas
  for (let q = 0; q < 2; q++) { let x = -40, i = 0; while (x < W + 40) { const w = 74 + 70 * azar(i + q * 50), h = (q ? 150 : 250) + 170 * azar(i + 21 + q * 50); c.fillStyle = q ? '#07060f' : '#141136'; c.fillRect(x, H - h, w + 2, h); if (q) for (let a = 0; a < 5; a++) for (let b = 0; b < 3; b++) if (azar(i * 31 + a * 7 + b) > .62) { c.fillStyle = '#ffd98a'; c.globalAlpha = .75; c.fillRect(x + 14 + b * w / 3.4, H - h + 26 + a * 46, 11, 17); c.globalAlpha = 1; } x += w; i++; } }
  fuegos(c, t); const z = 1 + .035 * (t - 18) + .5 * en(19.8, 20.03, t); c.save(); c.translate(W / 2, 1010); c.scale(z, z); let x = 0; const ls = [...'2027'], T = 330, an_ = ls.map(l => an(c, l, T, 400, 0, 'Dia') + 16), tot = an_.reduce((a, b) => a + b) - 16; x = -tot / 2;
  ls.forEach((l, i) => { const u = re(t - 18.0 - .05 * i, 12, .58); con(c, () => { c.globalAlpha = cl(u * 2); c.translate(x + an_[i] / 2 - 8, -T * .36); c.scale(mz(1.7, 1, u), mz(1.7, 1, u)); c.shadowColor = 'rgba(170,150,255,.85)'; c.shadowBlur = 70 * K; tx(c, l, 0, T * .36, T, 400, '#fff', 'center', 0, 'Dia'); }); x += an_[i]; });
  ['EL AÑO DE MOONOS', 'COMPLETO'].forEach((s, i) => { const u = ex(18.5 + .14 * i, 19.1 + .14 * i, t); con(c, () => { c.globalAlpha = u; tx(c, s, 6, 150 + 86 * i + 40 * (1 - u), 60, 400, '#e9e4ff', 'center', .10, 'Dia'); }); }); c.restore();
}

// ---------- 7. el cierre: letras que se vuelven cuadritos ----------
function frase(c, s, y, tam, t, ini, fin, semilla) {
  const x0 = W / 2 - an(c, s, tam, 480, -.025) / 2; let x = x0; const pr = []; for (const l of s) { const w = an(c, l, tam, 480, -.025); pr.push([l, x, w]); x += w; }
  pr.forEach(([l, x, w], i) => { if (l === ' ') return; const o = azar(i * 5 + semilla), a = ini + .26 * o, b = fin + .16 * azar(i * 9 + semilla + 4), lado = 15 + 5 * azar(i + semilla), tinte = azar(i * 3 + semilla) > .74 ? ['#e4485b', '#a996ff', '#ffd98a'][i % 3] : '#fff', cx = x + w / 2;
    if (ini > 0 && t < a) { const u = ex(ini - .24, ini + .05, t); if (u <= 0) return; const d = (azar(i + semilla * 2) - .5) * 150; c.globalAlpha = u; c.fillStyle = tinte; c.fillRect(cx - lado / 2, y - tam * .27 + d * mz(1, .75, Math.sin((t - ini) * 9 + i)) - lado / 2, lado, lado); c.globalAlpha = 1; }
    else if (t < b) { const u = ini > 0 ? re(t - a, 20, .6) : 1; con(c, () => { c.translate(cx, y - tam * .3); c.scale(mz(.25, 1, u), mz(.25, 1, u)); tx(c, l, 0, tam * .3, tam, 480, '#fff', 'center', 0); }); }
    else { const u = ex(b, b + .2, t), q = sv(fin + .28, fin + .42, t); if (q >= 1) return; const d = (azar(i + semilla) - .5) * 150 * u; c.globalAlpha = 1 - q; c.fillStyle = tinte; c.fillRect(cx - lado / 2, y - tam * .27 + d - lado / 2, lado, lado); c.globalAlpha = 1; } });
}
function cierre(c, t) {
  c.fillStyle = '#0e0e10'; c.fillRect(0, 0, W, H); const y = 960, z = 1.05 - .02 * (t - 20); c.save(); c.translate(W / 2, y); c.scale(z, z); c.translate(-W / 2, -y);
  const s = 'felices fiestas', n = Math.floor(s.length * cl((t - 20.02) / .38));
  if (t < 20.5) { const w = an(c, s, 122, 480, -.025), x = W / 2 - w / 2, m = s.slice(0, n), wm = an(c, m, 122, 480, -.025), a = s.lastIndexOf(' ', n - 1) + 1, wa = a ? an(c, s.slice(0, a), 122, 480, -.025) : 0; const q = 1 - sv(20.42, 20.5, t); c.globalAlpha = .9 * q; c.fillStyle = '#6c5ce0'; rr(c, x + wa - 6, y - 112, wm - wa + 12, 150, 8); if (wm - wa > 2) c.fill(); c.globalAlpha = 1; tx(c, m, x, y, 122, 480, '#fff', 'left', -.025); c.fillStyle = '#fff'; c.fillRect(x + wm + 6, y - 108, 6, 142); }
  else if (t < 21.2) frase(c, s, y, 122, t, 0, 20.72, 3);
  if (t >= 20.76 && t < 22.05) frase(c, 'nos vemos en 2027', y, 108, t, 21.0, 21.6, 11);
  c.restore();
  if (t > 21.95) { const u = re(t - 22.0, 11, .66), v = ex(22.0, 22.45, t), k = mz(1.35, 1, u) * (1.02 - .01 * (t - 22)); con(c, () => { c.globalAlpha = v; c.translate(W / 2, 900); c.scale(k, k); const w = an(c, 'MoonOS', 150, 700, -.035), L = 158, tot = w + L + 34; c.drawImage(IMG.logo, -tot / 2, -L / 2 - 4, L, L); tx(c, 'MoonOS', -tot / 2 + L + 34, 52, 150, 700, '#fff', 'left', -.035); });
    const q = ex(22.28, 22.8, t); con(c, () => { c.globalAlpha = q; tx(c, 'moonoslinux.com', W / 2, 1080 + 24 * (1 - q), 50, 450, '#a5a3b3', 'center', -.01); }); }
}

let K = 1;
function escena(c, t) { if (t < 8) cielo(c, t); else if (t < 11.4) cuadricula(c, t); else if (t < 13.5) tarjeta(c, t); else if (t < 16) codigo(c, t); else if (t < 20) anio(c, t); else cierre(c, t); }
// Dibuja un cuadro con estela: junta varios instantes cercanos, como una cámara
const TRA = document.createElement('canvas');
function cuadro(lienzo, t, ancho, pasos, cual = 'escena') {
  const [w0, h0] = cual === 'pantalla' ? [1600, 1000] : [W, H]; K = ancho / w0; const w = ancho, h = Math.round(h0 * K); for (const q of [lienzo, TRA]) if (q.width !== w || q.height !== h) { q.width = w; q.height = h; } const d = lienzo.getContext('2d', {alpha: false}), c = TRA.getContext('2d', {alpha: false});
  for (let i = 0; i < pasos; i++) { c.setTransform(K, 0, 0, K, 0, 0); c.globalAlpha = 1; c.filter = 'none'; c.save(); (cual === 'pantalla' ? pantalla : escena)(c, t + (i / pasos - .25) * (pasos > 1 ? .010 : 0)); c.restore(); d.globalAlpha = 1 / (i + 1); d.drawImage(TRA, 0, 0); } d.globalAlpha = 1;
}
