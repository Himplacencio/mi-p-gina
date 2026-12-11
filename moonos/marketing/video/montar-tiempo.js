// Video vertical «Tiempo de uso: la app nueva de MoonOS» (TikTok, 1080×1920, 30 s), sin voz, con el audio Download7.
//
// Mismo estilo que el de Fortnite (pedido del dueño: todos los videos así): tipografía en movimiento, blanco y
// negro con un solo acento naranja, letras que aparecen una por una y objetos que flotan en 3D: la ventana real de
// la app (captura con datos de ejemplo), las etiquetas de lo que se puede contar y un gráfico de la semana.
// Sin logos de marcas (Steam va solo en texto). Honesto: cuenta el tiempo con la app abierta.
//
// Uso: node montar-tiempo.js <audio> <captura-app.png> <salida.mp4>
//      node montar-tiempo.js --bocetos <captura-app.png> <carpeta> [t1,t2,…]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const BOCETOS = args[0] === '--bocetos';
const [AUDIO, CAPTURA, SALIDA] = BOCETOS ? [null, args[1], args[2]] : args;
if (!SALIDA) { console.error('Uso: node montar-tiempo.js <audio> <captura-app.png> <salida.mp4>\n     node montar-tiempo.js --bocetos <captura-app.png> <carpeta> [t1,t2,…]'); process.exit(2); }
const W = 1080, H = 1920, FPS = +(process.env.FPS || 30), DUR = 30.0;
const ACENTO = '#ff9f1c';
const APP = 'data:image/png;base64,' + fs.readFileSync(CAPTURA).toString('base64');

// Golpes de la música (Download7, los mismos del video de Fortnite)
const G = {
  intro: [0.74, 1.56, 2.35, 3.16], titulo: 3.95, carga: 5.36, drop: 5.97,
  app: 6.36, eliges: 8.15, chips: [8.15, 8.78, 9.59, 10.38], horas: 10.80,
  grafico: 13.40, cortes: [13.40, 14.00, 14.60, 15.21, 15.80, 16.40, 17.00],
  pausa: 18.00, nube: 18.44, pc: 19.23, pidieron: 23.03, ya: 24.85, menu: 26.26, fin: 28.05,
};
const FRASES = [
  [0.74, 2.30, '¿Cuántas horas *jugaste* esta semana?', 'centro'],
  [2.35, 3.90, 'MoonOS ahora te lo dice.', 'centro'],
  [3.95, 6.30, 'TIEMPO DE USO', 'enorme'],
  [6.36, 8.10, 'Una app nueva de *MoonOS.*', 'arriba'],
  [8.15, 10.75, 'Tú eliges *qué contar.*', 'arriba'],
  [10.80, 13.30, 'Hoy, esta semana *y en total.*', 'arriba'],
  [13.40, 17.98, 'Tu semana, *de un vistazo.*', 'arriba'],
  [18.44, 19.15, 'SIN NUBE.', 'enorme'],
  [19.23, 22.95, 'Todo se guarda *solo en tu PC.* (Nada sale a internet)', 'centro'],
  [23.03, 24.80, 'Nos la pidieron *ustedes…*', 'centro'],
  [24.85, 26.20, '…y ya está en *MoonOS.*', 'centro'],
  [26.26, 27.98, 'Actualiza y búscala en el menú.', 'centro'],
];
const CHIPS = [['Juegos de Steam', 90, 560, -8], ['Apps del menú', 600, 620, 7], ['AppImage', 120, 1410, 6], ['Programas de GitHub', 520, 1470, -6]];
const SEMANA = [[ 'Lu', 3.2], ['Ma', 4.0], ['Mi', 2.1], ['Ju', 5.3], ['Vi', 3.6], ['Sá', 6.4], ['Do', 4.4]];

const HTML = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}
html,body{width:${W}px;height:${H}px;background:#050608;overflow:hidden;font-family:Inter,sans-serif;color:#f2f2ef}
#fondo{position:absolute;inset:0;background:radial-gradient(ellipse 80% 55% at 50% 46%,#16181d 0%,#0a0b0e 55%,#030304 100%)}
#foco{position:absolute;left:50%;top:1240px;width:1300px;height:520px;margin-left:-650px;border-radius:50%;
  background:radial-gradient(ellipse at 50% 50%,rgba(255,236,210,.16),rgba(255,200,150,.05) 45%,transparent 70%);filter:blur(10px)}
#cam{position:absolute;inset:0;perspective:1500px;transform-origin:50% 48%}
.capa{position:absolute;inset:0;opacity:0;transform-style:preserve-3d}
.fr{position:absolute;left:70px;right:70px;text-align:center;font-family:"Inter Display",Inter;font-weight:900;letter-spacing:-.01em;
  color:#f3f2ee;text-shadow:0 2px 0 #8d8d8a,0 4px 14px rgba(0,0,0,.8),0 0 36px rgba(255,255,255,.16)}
.fr.centro{top:780px;font-size:84px;line-height:1.08}
.fr.arriba{top:230px;font-size:72px;line-height:1.1}
.fr.enorme{top:800px;font-size:150px;line-height:1;letter-spacing:.01em}
.fr .l{display:inline-block;white-space:pre}
.fr .w{display:inline-block;white-space:nowrap}
.fr .a{color:${ACENTO};text-shadow:0 2px 0 #8a4c00,0 0 30px rgba(255,159,28,.45)}
.fr .p{display:block;margin-top:26px;font-size:.5em;font-weight:600;color:#9a9a96;text-shadow:none}
/* ventana de la app */
#app{position:absolute;left:115px;top:520px;width:850px;transform-style:preserve-3d;filter:drop-shadow(0 90px 90px rgba(0,0,0,.8))}
#app img{width:100%;display:block}
#app .brillo{position:absolute;inset:3%;border-radius:40px;background:linear-gradient(115deg,transparent 35%,rgba(255,255,255,.18) 50%,transparent 65%);background-size:300% 100%;mix-blend-mode:screen}
/* etiquetas */
.chip{position:absolute;padding:22px 34px;border-radius:999px;background:linear-gradient(160deg,#f6f5f1,#d9d8d2);color:#121214;
  font:800 40px "Inter Display",Inter;white-space:nowrap;box-shadow:0 40px 70px rgba(0,0,0,.7);opacity:0;display:flex;align-items:center;gap:16px}
.chip i{width:20px;height:20px;border-radius:50%;background:${ACENTO};display:inline-block;box-shadow:0 0 14px rgba(255,159,28,.8)}
/* gráfico */
#graf{position:absolute;left:90px;right:90px;top:620px;height:900px;transform-style:preserve-3d}
.bar{position:absolute;bottom:120px;width:96px;border-radius:22px 22px 10px 10px;background:linear-gradient(180deg,#f4f3ef,#a9a9a4);
  box-shadow:0 30px 60px rgba(0,0,0,.6);transform-origin:50% 100%}
.bar.hoy{background:linear-gradient(180deg,#ffc070,${ACENTO});box-shadow:0 0 60px rgba(255,159,28,.55),0 30px 60px rgba(0,0,0,.6)}
.dia{position:absolute;bottom:50px;width:96px;text-align:center;font:800 36px Inter;color:#8e8e8a}
.dia.hoy{color:${ACENTO}}
.val{position:absolute;width:140px;text-align:center;font:800 34px "Inter Display",Inter;color:#f3f2ee;text-shadow:0 0 16px rgba(0,0,0,.9)}
.base{position:absolute;left:0;right:0;bottom:110px;height:3px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.25),transparent)}
/* candado */
#candado{position:absolute;left:50%;top:430px;width:200px;margin-left:-100px}
/* fin */
#fin .marca{position:absolute;left:0;right:0;top:760px;text-align:center}
#fin .dev{position:absolute;left:0;right:0;top:1090px;text-align:center;font:700 30px Inter;letter-spacing:.6em;margin-left:.6em;color:#bdbdb8}
#fin .disc{position:absolute;bottom:120px;left:80px;right:80px;text-align:center;font-size:23px;line-height:1.6;color:#6c6c68}
#flash{position:absolute;inset:0;background:#fff;opacity:0}
</style></head><body>
<div id="fondo"></div><div id="foco"></div>
<div id="cam">
  <div id="sApp" class="capa"><div id="app"><img src="${APP}"><div class="brillo"></div></div>
    ${CHIPS.map((c, i) => `<div class="chip" id="c${i}" style="left:${c[1]}px;top:${c[2]}px"><i></i>${c[0]}</div>`).join('')}</div>
  <div id="sGraf" class="capa"><div id="graf"><div class="base"></div>
    ${SEMANA.map((d, i) => `<div class="bar${i === 5 ? ' hoy' : ''}" id="b${i}" style="left:${i * 130 + 17}px"></div><div class="dia${i === 5 ? ' hoy' : ''}" style="left:${i * 130 + 17}px">${d[0]}</div><div class="val" id="v${i}" style="left:${i * 130 - 5}px"></div>`).join('')}</div></div>
  <div id="sPc" class="capa"><svg id="candado" viewBox="0 0 200 240"><path d="M50 100 V70 a50 50 0 0 1 100 0 V100" fill="none" stroke="#e8e7e2" stroke-width="22" stroke-linecap="round"/>
    <rect x="20" y="100" width="160" height="130" rx="28" fill="url(#cg)"/><circle cx="100" cy="158" r="16" fill="${ACENTO}" style="filter:drop-shadow(0 0 12px rgba(255,159,28,.9))"/>
    <defs><linearGradient id="cg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6f5f1"/><stop offset="1" stop-color="#a9a9a4"/></linearGradient></defs></svg></div>
  <div id="fin" class="capa"><div class="marca"><div class="fr enorme" id="marca" style="position:static;font-size:170px"></div>
    <svg viewBox="0 0 600 120" style="width:620px;height:124px;margin-top:-6px;overflow:visible">
      <defs><linearGradient id="sw" x1="0" x2="1"><stop offset="0" stop-color="${ACENTO}" stop-opacity="0"/><stop offset=".25" stop-color="${ACENTO}"/><stop offset="1" stop-color="#ffd08a"/></linearGradient></defs>
      <path id="arco" d="M40 30 Q300 140 560 30" fill="none" stroke="url(#sw)" stroke-width="16" stroke-linecap="round" style="filter:drop-shadow(0 0 14px rgba(255,159,28,.6))"/>
      <circle id="punta" r="9" fill="#fff3dc" cx="560" cy="30"/></svg></div>
    <div class="dev">TIEMPO DE USO</div>
    <div class="disc">Cuenta el tiempo que cada app está abierta (no con la pantalla bloqueada).<br>Gratis · moonoslinux.com</div></div>
  <div id="frases"></div>
</div>
<canvas id="grano" width="${W / 2}" height="${H / 2}" style="position:absolute;inset:0;width:${W}px;height:${H}px;opacity:.5"></canvas>
<div id="flash"></div>

<script>
const G = ${JSON.stringify(G)}, FRASES = ${JSON.stringify(FRASES)}, SEMANA = ${JSON.stringify(SEMANA)}, DUR = ${DUR}, FPS = ${FPS};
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
FRASES.forEach((F, i) => { const d = document.createElement('div'); d.className = 'fr ' + F[3]; d.id = 'f' + i; const L = letras(F[2]); d.innerHTML = L.html; d.dataset.n = L.n; $('frases').appendChild(d); });
$('marca').innerHTML = letras('MoonOS').html;
const gx = $('grano').getContext('2d');
function grano(f) { const r = azar(f * 31 + 7); gx.clearRect(0, 0, ${W / 2}, ${H / 2}); gx.fillStyle = 'rgba(255,255,255,.05)';
  for (let i = 0; i < 1500; i++) gx.fillRect(r() * ${W / 2}, r() * ${H / 2}, 1, 1); }
const MAX = Math.max(...SEMANA.map(d => d[1]));

function pintar(t) {
  const f = Math.round(t * FPS); grano(f);
  let emp = 0; for (const g of [G.drop, G.nube, G.grafico]) if (t >= g) emp = Math.max(emp, 1 - pr(t, g, g + .5));
  $('cam').style.transform = 'scale(' + (1 + .02 * Math.sin(t * .4) + .06 * sale(emp) * emp) + ')';
  $('foco').style.opacity = .7 + .3 * Math.sin(t * 1.3) ** 2 + (t >= G.carga && t < G.drop ? 1.5 * pr(t, G.carga, G.drop) : 0);

  FRASES.forEach((F, i) => {
    const el = $('f' + i), vis = t >= F[0] && t < F[1];
    if (!vis) { el.style.opacity = 0; return; }
    const sal = pr(t, F[1] - .16, F[1]);
    el.style.opacity = 1 - sal; el.style.filter = 'blur(' + (12 * sal) + 'px)';
    let esc = 1 + .03 * pr(t, F[0], F[1]);
    if (F[2] === 'TIEMPO DE USO') esc += t >= G.carga ? .08 * pr(t, G.carga, G.drop) + (t >= G.drop ? .6 * sale(pr(t, G.drop, G.drop + .3)) : 0) : 0;
    el.style.transform = 'scale(' + esc + ')' + (F[2] === 'TIEMPO DE USO' && t >= G.drop ? ' translateY(-40px)' : '');
    if (F[2] === 'TIEMPO DE USO' && t >= G.drop) el.style.opacity = 1 - pr(t, G.drop, G.drop + .3);
    if (F[2] === 'Todo se guarda *solo en tu PC.* (Nada sale a internet)') el.style.top = '900px';
    escribir(el, t, F[0], +el.dataset.n, F[3] === 'enorme' ? .07 : .022);
  });

  // la ventana de la app: entra girando en 3D, flota, y se acerca a los números («Hoy, esta semana y en total»)
  const va = t >= G.drop && t < G.grafico ? Math.min(sale(pr(t, G.drop + .05, G.app + .5)), 1 - pr(t, G.grafico - .2, G.grafico)) : 0;
  $('sApp').style.opacity = va;
  const zoom = sale(pr(t, G.horas, G.horas + .8));
  $('app').style.transform = 'translateY(' + (160 * (1 - va) - 380 * zoom + 14 * Math.sin(t * 1.2)) + 'px) rotateX(' + (16 - 10 * pr(t, G.drop, G.grafico)) + 'deg) rotateY(' + (-22 + 18 * sale(pr(t, G.drop, G.eliges)) + 4 * Math.sin(t * .7)) + 'deg) translateZ(' + (-260 + 200 * sale(pr(t, G.drop, G.app + 1)) + 260 * zoom) + 'px)';
  document.querySelector('#app .brillo').style.backgroundPosition = (100 - 200 * pr(t, G.app, G.app + 1.4)) + '% 0';
  CHIPS_ANIM(t, zoom);

  // gráfico de la semana: una barra por golpe; el sábado (hoy, en el ejemplo) en naranja
  const vg = t >= G.grafico && t < G.pausa ? Math.min(1, 1 - pr(t, G.pausa - .15, G.pausa)) : 0;
  $('sGraf').style.opacity = vg;
  $('graf').style.transform = 'rotateX(' + (14 - 8 * pr(t, G.grafico, G.pausa)) + 'deg) rotateY(' + (-10 + 16 * pr(t, G.grafico, G.pausa)) + 'deg) translateZ(' + (-120 + 80 * pr(t, G.grafico, G.pausa)) + 'px)';
  SEMANA.forEach((d, i) => {
    const p = pr(t, G.cortes[i], G.cortes[i] + .45), e = rebote(p), h = 640 * d[1] / MAX * Math.max(0, e);
    const b = $('b' + i); b.style.height = h + 'px'; b.style.opacity = p > 0 ? 1 : 0;
    const v = $('v' + i), horas = d[1] * sale(p), hh = Math.floor(horas), mm = Math.floor((horas - hh) * 60);
    v.textContent = p > 0 ? hh + 'h' + String(mm).padStart(2, '0') : '';
    v.style.bottom = (120 + h + 14) + 'px'; v.style.color = i === 5 ? '${ACENTO}' : '#f3f2ee';
  });

  // SIN NUBE → candado
  const vc = t >= G.pc && t < G.pidieron ? Math.min(sale(pr(t, G.pc, G.pc + .5)), 1 - pr(t, G.pidieron - .2, G.pidieron)) : 0;
  $('sPc').style.opacity = vc;
  $('candado').style.transform = 'translateY(' + (80 * (1 - vc) + 10 * Math.sin(t * 1.5)) + 'px) rotateY(' + (20 * Math.sin(t * .9)) + 'deg) scale(' + (.7 + .3 * rebote(pr(t, G.pc, G.pc + .5))) + ')';

  // cierre
  $('fin').style.opacity = t >= G.fin ? Math.min(1, 1 - pr(t, DUR - .25, DUR)) : 0;
  escribir($('marca'), t, G.fin + .05, 6, .07, 40);
  const pa = sale(pr(t, G.fin + .6, G.fin + 1.3)), arco = $('arco'), la = arco.getTotalLength();
  arco.style.strokeDasharray = la; arco.style.strokeDashoffset = la * (1 - pa);
  const pt = arco.getPointAtLength(la * Math.max(.001, pa)); $('punta').setAttribute('cx', pt.x); $('punta').setAttribute('cy', pt.y); $('punta').style.opacity = pa > 0 ? 1 : 0;
  document.querySelector('#fin .dev').style.opacity = sale(pr(t, G.fin + 1.1, G.fin + 1.6));
  document.querySelector('#fin .disc').style.opacity = pr(t, G.fin + 1.2, G.fin + 1.7);

  let fl = 0;
  if (t >= G.drop) fl = Math.max(fl, .85 * (1 - pr(t, G.drop, G.drop + .3)));
  if (t >= G.nube) fl = Math.max(fl, .5 * (1 - pr(t, G.nube, G.nube + .2)));
  $('flash').style.opacity = fl;
  document.body.style.opacity = pr(t, 0, .3);
}
function CHIPS_ANIM(t, zoom) {
  for (let i = 0; i < 4; i++) {
    const c = $('c' + i), p = pr(t, G.chips[i], G.chips[i] + .4), e = sale5(p), sal = pr(t, G.horas - .2, G.horas + .2);
    c.style.opacity = cl(p * 3) * (1 - sal);
    c.style.transform = 'translateY(' + (Math.sin(t * 1.4 + i) * 10 + 120 * (1 - e)) + 'px) translateZ(' + (160 - 500 * (1 - e)) + 'px) rotate(' + ${JSON.stringify(CHIPS.map(c => c[3]))}[i] * e + 'deg) scale(' + (.6 + .4 * rebote(p)) + ')';
  }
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
    for (const t of (args[3] || '1.6,3.2,5.0,7.2,10.0,12.4,17.5,18.8,21.0,24.0,25.5,27.0,29.5').split(',').map(Number)) {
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
