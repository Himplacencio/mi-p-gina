// Video vertical de Cenit, el navegador de MoonOS (TikTok, 1080×1920, 22,5 s), sin voz.
//
// Pedido del dueño (12 de diciembre de 2026): un video como el anuncio en motion design de Codex que mandó (fondo
// blanco, frases que aparecen palabra por palabra, una barra que se escribe sola, un cielo con el buscador, tarjetas
// que vuelan, un orbe que late y el logo al final), pero de Cenit. Todo está dibujado aquí: no se copia nada de ese
// video (ni su música, ni sus imágenes, ni sus frases).
//
// Honesto: solo dice lo que Cenit hace de verdad (sin telemetría, uBlock Origin activado y que es Firefox por
// dentro). La página de inicio, la barra de dirección y el fondo son los de Cenit.
//
// Uso: node montar-cenit-anuncio.js <sonido.wav> <salida.mp4>
//      node montar-cenit-anuncio.js --bocetos <carpeta> [t1,t2,…]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const BOCETOS = args[0] === '--bocetos';
const [AUDIO, SALIDA] = BOCETOS ? [null, args[1]] : args;
if (!SALIDA) { console.error('Uso: node montar-cenit-anuncio.js <sonido.wav> <salida.mp4>\n     node montar-cenit-anuncio.js --bocetos <carpeta> [t1,t2,…]'); process.exit(2); }
const G = JSON.parse(fs.readFileSync(path.join(__dirname, 'cenit-anuncio-tiempos.json'), 'utf8'));
const W = 1080, H = 1920, FPS = +(process.env.FPS || 30), DUR = G.dur;
const AIRO = path.join(__dirname, '../../profile/airootfs');
const FONDO = 'data:image/jpeg;base64,' + fs.readFileSync(path.join(AIRO, 'usr/share/cenit/inicio/fondo.jpg')).toString('base64');
const ICONO = 'data:image/svg+xml;base64,' + fs.readFileSync(path.join(AIRO, 'usr/share/icons/hicolor/scalable/apps/cenit.svg')).toString('base64');

const ACCESOS = [['Y', 'YouTube', '#FF8A8A', '#E0475E'], ['T', 'Twitch', '#B48CFF', '#7F55EE'], ['S', 'Steam', '#6FB8FF', '#2F6FE0'],
                 ['P', 'ProtonDB', '#5FD6B0', '#1F9C7C'], ['D', 'Discord', '#8C9DFF', '#5161E0'], ['M', 'MoonOS', '#FF9BD2', '#D4489A']];

// Páginas de ejemplo para la escena de las tarjetas: bloques de colores, sin marcas ni capturas de sitios reales.
function pagina(tipo) {
  const barra = '<div class="pbar"><i></i><i></i><i></i><b></b></div>';
  if (tipo === 'video') return barra + '<div class="pvid"><span>▶</span></div><div class="plin" style="width:70%"></div><div class="plin" style="width:45%"></div>';
  if (tipo === 'tienda') return barra + '<div class="pgrid">' + ['#7F55EE', '#2F6FE0', '#E0475E', '#1F9C7C', '#E08A1F', '#5161E0'].map(c => '<div style="background:linear-gradient(160deg,' + c + '99,' + c + ')"></div>').join('') + '</div>';
  if (tipo === 'texto') return barra + '<div class="ptit"></div>' + [92, 88, 95, 60, 90, 84, 70].map(w => '<div class="plin" style="width:' + w + '%"></div>').join('');
  return barra + '<div class="pgraf">' + [40, 65, 52, 80, 72, 95, 60].map(h => '<div style="height:' + h + '%"></div>').join('') + '</div><div class="plin" style="width:60%"></div>';
}

const HTML = `<!doctype html><html><head><meta charset="utf-8"><style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: ${W}px; height: ${H}px; overflow: hidden; background: #FBFAFF; font-family: 'Inter', sans-serif; color: #1D1B2C; }
.capa { position: absolute; inset: 0; }
.centro { position: absolute; left: 50%; top: 50%; transform-origin: 50% 50%; }
.lila { background: linear-gradient(90deg, #A996FF, #7B66F0); -webkit-background-clip: text; background-clip: text; color: transparent; }
#cielo { background: linear-gradient(180deg, rgba(30,20,70,.30), rgba(30,20,70,.55)), url(${FONDO}) center / cover; }
/* frases */
.frase { position: absolute; left: 0; right: 0; text-align: center; white-space: nowrap; font-weight: 600; letter-spacing: -2px; }
.frase span { display: inline-block; margin: 0 14px; }
#fraseA { top: 700px; font-size: 118px; }
#fraseC { top: 820px; font-size: 92px; }
/* barra de dirección */
#barra { width: 820px; height: 140px; margin: -70px 0 0 -410px; border-radius: 70px; background: #fff;
  border: 2px solid rgba(169,150,255,.55); box-shadow: 0 30px 80px rgba(80,50,200,.16), 0 0 0 10px rgba(169,150,255,.08);
  display: flex; align-items: center; padding: 0 30px; gap: 22px; overflow: hidden; }
#barra .candado { width: 56px; height: 56px; flex: none; opacity: .55; }
#url { flex: 1; text-align: center; font-size: 50px; font-weight: 500; letter-spacing: -.5px; white-space: nowrap; }
#barra .ir { width: 84px; height: 84px; border-radius: 50%; flex: none; display: grid; place-items: center; color: #fff; font-size: 44px;
  background: linear-gradient(180deg, #A996FF, #7B66F0); }
#carga { position: absolute; left: 0; bottom: 0; height: 6px; background: linear-gradient(90deg, #A996FF, #7B66F0); }
.barrita { display: inline-block; width: 4px; height: 1em; margin-left: 4px; vertical-align: -.12em; background: #7B66F0; }
/* inicio de Cenit sobre el cielo */
#inicio { color: #fff; text-align: center; }
#hora { font-size: 230px; font-weight: 800; letter-spacing: -9px; line-height: 1; text-shadow: 0 8px 50px rgba(20,10,60,.35); }
#saludo { font-size: 44px; opacity: .85; margin-top: 18px; }
#busca { margin: 70px auto 0; width: 900px; height: 132px; border-radius: 40px; display: flex; align-items: center; gap: 24px; padding: 0 16px 0 40px;
  background: rgba(255,255,255,.16); border: 2px solid rgba(255,255,255,.32); backdrop-filter: blur(30px); box-shadow: 0 24px 80px rgba(40,20,120,.25); }
#busca svg { width: 50px; height: 50px; flex: none; opacity: .75; }
#consulta { flex: 1; text-align: left; font-size: 46px; white-space: nowrap; overflow: hidden; }
#consulta.vacia { opacity: .7; }
#buscar { flex: none; height: 100px; padding: 0 40px; border-radius: 30px; display: grid; place-items: center; font-size: 40px; font-weight: 600;
  background: linear-gradient(180deg, #A996FF, #7B66F0); }
#accesos { display: grid; grid-template-columns: repeat(3, 250px); gap: 28px; justify-content: center; margin-top: 60px; }
.acceso { height: 220px; border-radius: 40px; background: rgba(255,255,255,.16); border: 2px solid rgba(255,255,255,.30);
  backdrop-filter: blur(24px); display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 18px; font-size: 34px; }
.acceso .l { width: 104px; height: 104px; border-radius: 30px; display: grid; place-items: center; font-size: 50px; font-weight: 800; }
/* páginas que vuelan */
#paginas { perspective: 1800px; }
.pag { position: absolute; left: 50%; top: 50%; width: 520px; height: 680px; margin: -340px 0 0 -260px; border-radius: 34px; background: #fff;
  box-shadow: 0 40px 100px rgba(60,40,160,.20); padding: 26px; overflow: hidden; border: 1px solid rgba(60,40,160,.08); }
.pbar { display: flex; gap: 10px; align-items: center; margin-bottom: 26px; }
.pbar i { width: 18px; height: 18px; border-radius: 50%; background: #E3DFF5; }
.pbar b { flex: 1; height: 34px; border-radius: 17px; background: #F1EEFB; margin-left: 12px; }
.pvid { height: 300px; border-radius: 22px; background: linear-gradient(135deg, #2B2450, #7B66F0); display: grid; place-items: center; margin-bottom: 26px; }
.pvid span { color: #fff; font-size: 80px; }
.plin { height: 24px; border-radius: 12px; background: #ECE8F8; margin-bottom: 18px; }
.ptit { height: 46px; width: 75%; border-radius: 14px; background: linear-gradient(90deg, #A996FF, #7B66F0); margin-bottom: 30px; }
.pgrid { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
.pgrid div { height: 170px; border-radius: 22px; }
.pgraf { height: 380px; display: flex; align-items: flex-end; gap: 18px; padding: 10px; border-radius: 22px; background: #F6F4FD; margin-bottom: 26px; }
.pgraf div { flex: 1; border-radius: 12px 12px 4px 4px; background: linear-gradient(180deg, #A996FF, #7B66F0); }
/* orbe */
#orbe { width: 260px; height: 260px; margin: -130px 0 0 -130px; border-radius: 50%;
  background: radial-gradient(circle at 36% 32%, #E6DEFF 0%, #A996FF 38%, #6B5BE0 78%, #5340C8 100%); box-shadow: 0 30px 90px rgba(107,91,224,.45); }
.aro { width: 300px; height: 300px; margin: -150px 0 0 -150px; border-radius: 50%; border: 3px solid rgba(169,150,255,.55); }
#fraseG { position: absolute; left: 0; right: 0; top: 905px; text-align: center; font-size: 84px; font-weight: 600; letter-spacing: -2px; white-space: nowrap; }
#bolita { display: inline-block; width: 64px; height: 64px; border-radius: 50%; vertical-align: -6px; margin-left: 10px;
  background: radial-gradient(circle at 36% 32%, #E6DEFF 0%, #A996FF 38%, #6B5BE0 78%); box-shadow: 0 8px 30px rgba(107,91,224,.45); }
#icono { width: 300px; height: 300px; margin: -150px 0 0 -150px; filter: drop-shadow(0 30px 60px rgba(40,20,120,.35)); }
#marca { color: #fff; font-size: 200px; font-weight: 700; letter-spacing: -7px; white-space: nowrap; }
#marca span { display: inline-block; }
#lema, #web { color: #fff; white-space: nowrap; text-align: center; }
#lema { font-size: 52px; opacity: .92; }
#web { font-size: 40px; font-family: 'JetBrains Mono', monospace; opacity: .8; }
#cursor { position: absolute; left: 0; top: 0; width: 70px; height: 70px; z-index: 50; }
#onda { position: absolute; left: -60px; top: -60px; width: 120px; height: 120px; border-radius: 50%; border: 5px solid #A996FF; z-index: 49; }
</style></head><body>
<div class="capa" id="cielo"></div>

<div class="frase" id="fraseA"><span>Tú</span><span>solo</span><span class="lila">navegas.</span></div>
<div class="centro" id="barra">
  <svg class="candado" viewBox="0 0 24 24"><rect x="5" y="10.5" width="14" height="10" rx="2.5" fill="#1D1B2C"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5" fill="none" stroke="#1D1B2C" stroke-width="2.2"/></svg>
  <div id="url"></div><div class="ir">→</div><div id="carga"></div>
</div>
<div class="frase" id="fraseC"><span class="lila">Cenit</span><span>se</span><span>encarga</span><br><span>del</span><span>resto.</span></div>

<div class="centro" id="inicio">
  <div id="hora">21:30</div><div id="saludo">Buenas noches · sábado, 12 de diciembre</div>
  <div id="busca"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7" fill="none" stroke="#fff" stroke-width="2.2"/><path d="M16.5 16.5 21 21" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/></svg>
    <div id="consulta"></div><div id="buscar">Buscar</div></div>
  <div id="accesos">${ACCESOS.map(([l, n, a, b]) => '<div class="acceso"><div class="l" style="background:linear-gradient(180deg,' + a + ',' + b + ')">' + l + '</div>' + n + '</div>').join('')}</div>
</div>

<div class="capa" id="paginas">${['video', 'tienda', 'texto', 'grafico', 'video'].map(t => '<div class="pag">' + pagina(t) + '</div>').join('')}</div>

<div class="centro aro"></div><div class="centro aro"></div><div class="centro aro"></div>
<div class="centro" id="orbe"></div>
<div id="fraseG"><span id="textoG"></span><span id="bolita"></span></div>
<img class="centro" id="icono" src="${ICONO}">
<div class="centro" id="marca">${'Cenit.'.split('').map(c => '<span>' + c + '</span>').join('')}</div>
<div class="centro" id="lema">El navegador de MoonOS</div>
<div class="centro" id="web">moonoslinux.com · basado en Firefox</div>

<svg id="cursor" viewBox="0 0 24 24"><path d="M5 3l14 8-6.2 1.6L10 19z" fill="#1D1B2C" stroke="#fff" stroke-width="1.4" stroke-linejoin="round"/></svg>
<div id="onda"></div>
<script>
const G = ${JSON.stringify(G)}, W = ${W}, H = ${H};
const $ = id => document.getElementById(id);
const cl = x => Math.max(0, Math.min(1, x));
const pr = (t, a, b) => cl((t - a) / (b - a));
const sale = p => 1 - Math.pow(1 - p, 3);
const suave = p => p * p * (3 - 2 * p);
const rebote = p => { const c = 1.7; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };
const mezcla = (a, b, p) => a + (b - a) * p;
function poner(el, op, tr, blur) { el.style.opacity = op; el.style.transform = tr || ''; el.style.filter = blur > .3 ? 'blur(' + blur.toFixed(1) + 'px)' : ''; el.style.visibility = op > .002 ? 'visible' : 'hidden'; }
const C = 'translate(-50%,-50%) ';   // para los elementos .centro sin margen negativo

function palabras(el, t, inicios, fuera) {   // cada palabra entra desde abajo con desenfoque
  [...el.querySelectorAll('span')].forEach((s, i) => {
    const p = sale(pr(t, inicios[i], inicios[i] + .5));
    poner(s, p, 'translateY(' + (40 * (1 - p)) + 'px)', 18 * (1 - p));
  });
  el.style.visibility = t >= inicios[0] && t < fuera ? 'visible' : 'hidden';
}
function escribir(el, frase, t, t0, vel, borrar) {   // borrar: momento en que se borra hacia atrás
  let n = Math.max(0, Math.min(frase.length, Math.floor((t - t0) / vel)));
  if (borrar && t > borrar) n = Math.max(0, frase.length - Math.floor((t - borrar) / .018));
  el.textContent = frase.slice(0, n);
  return n;
}
function cursor(t, puntos) {
  const c = $('cursor');
  if (t < puntos[0][0] || t > puntos[puntos.length - 1][0]) return false;
  let i = 0; while (i < puntos.length - 2 && t > puntos[i + 1][0]) i++;
  const a = puntos[i], b = puntos[i + 1], p = suave(pr(t, a[0], b[0]));
  c.style.transform = 'translate(' + mezcla(a[1], b[1], p) + 'px,' + mezcla(a[2], b[2], p) + 'px)';
  return true;
}
function onda(t, tc, x, y) {
  const p = pr(t, tc, tc + .45), o = $('onda');
  o.style.opacity = t >= tc && p < 1 ? (1 - p) : 0;
  o.style.transform = 'translate(' + x + 'px,' + y + 'px) scale(' + (.3 + .9 * sale(p)) + ')';
}

function pintar(t) {
  // --- A: «Tú solo navegas.» y la barra de dirección debajo; luego la cámara entra en la barra
  const zoom = suave(pr(t, G.zoom, G.zoom + .6));
  palabras($('fraseA'), t, G.palabras, G.zoom + .6);
  $('fraseA').style.transform = 'translateY(' + (-260 * zoom) + 'px) scale(' + (1 + .25 * zoom) + ')';
  $('fraseA').style.opacity = 1 - zoom; $('fraseA').style.filter = zoom > .01 ? 'blur(' + 20 * zoom + 'px)' : '';
  const b = sale(pr(t, G.barra, G.barra + .6)), salida = suave(pr(t, G.clic1 + .4, G.resto));
  const y = mezcla(260, 0, zoom) + 60 * (1 - b);
  poner($('barra'), b * (1 - salida), 'translateY(' + y + 'px) scale(' + (mezcla(.82, 1.08, zoom) * (1 + .5 * salida)) + ')', 24 * salida);
  const n = escribir($('url'), G.frase1, t, G.escribe1, G.vel1);
  if (t < G.escribe1) $('url').innerHTML = '<span style="opacity:.4">Busca o escribe una dirección</span>';
  else $('url').innerHTML = $('url').textContent + (n < G.frase1.length || Math.floor(t * 2.4) % 2 ? '<span class="barrita"></span>' : '');
  $('carga').style.width = (100 * sale(pr(t, G.clic1, G.clic1 + .45))) + '%';
  const bx = W / 2 + 410 - 72, by = H / 2 + 0;
  const vis = cursor(t, [[G.escribe1 + .6, W + 60, H * .72], [G.clic1 - .05, bx, by + 18], [G.clic1 + .35, bx, by + 18]]);
  // --- C: «Cenit se encarga del resto.»
  palabras($('fraseC'), t, [G.resto, G.resto + .28, G.resto + .5, G.resto + .78, G.resto + 1.0], G.cielo + .2);
  const cOut = pr(t, G.cielo - .3, G.cielo + .1);
  $('fraseC').style.opacity = 1 - cOut; $('fraseC').style.transform = 'scale(' + (1 + .15 * cOut) + ')';
  // --- D: el cielo con la página de inicio de Cenit
  const cielo = suave(pr(t, G.cielo, G.cielo + .5)) * (1 - suave(pr(t, G.clic2 + .2, G.paginas + .15)))
              + suave(pr(t, G.fin, G.fin + .6));
  $('cielo').style.opacity = cielo;
  $('cielo').style.transform = 'scale(' + (1.08 - .08 * pr(t, G.cielo, G.paginas) + (t > G.fin ? .06 * (1 - pr(t, G.fin, G.dur)) : 0)) + ')';
  const ini = sale(pr(t, G.cielo + .2, G.cielo + .8)), iniOut = suave(pr(t, G.clic2 + .15, G.paginas + .1));
  poner($('inicio'), ini * (1 - iniOut), C + 'translateY(' + (60 * (1 - ini)) + 'px) scale(' + (1 + .35 * iniOut) + ')', 20 * iniOut);
  const acc = [...document.querySelectorAll('.acceso')];
  acc.forEach((a, i) => { const p = rebote(pr(t, G.cielo + .5 + i * .07, G.cielo + 1.0 + i * .07)); a.style.transform = 'scale(' + Math.max(0, p) + ')'; a.style.opacity = cl(p); });
  let q = '', vacia = true;
  G.busca.forEach(([t0, f], i) => {
    const sig = i + 1 < G.busca.length ? G.busca[i + 1][0] : G.clic2 + 1;
    if (t >= t0 && t < sig) { const borrar = i + 1 < G.busca.length ? sig - .3 : 0; escribir($('consulta'), f, t, t0, G.vel2, borrar); q = $('consulta').textContent; vacia = false; }
  });
  $('consulta').className = vacia ? 'vacia' : '';
  $('consulta').innerHTML = vacia ? 'Busca en la web o escribe una dirección' : q + (Math.floor(t * 2.4) % 2 || t < G.clic2 - .6 ? '<span class="barrita" style="background:#fff"></span>' : '');
  const bx2 = W / 2 + 330, by2 = H / 2 - 105;
  const vis2 = cursor(t, [[G.busca[2][0] + .1, W + 60, H * .78], [G.clic2 - .05, bx2, by2], [G.clic2 + .3, bx2, by2]]);
  $('cursor').style.opacity = (vis && t < G.clic1 + .35) || (vis2 && t < G.clic2 + .3) ? 1 : 0;
  onda(t, t < G.clic2 - 1 ? G.clic1 : G.clic2, t < G.clic2 - 1 ? bx + 14 : bx2 + 14, t < G.clic2 - 1 ? by + 30 : by2 + 12);
  // --- E: páginas que vuelan y se juntan en el orbe
  const pags = [...document.querySelectorAll('.pag')];
  const destinos = [[-250, -430, -14], [260, -330, 12], [-230, 330, 10], [250, 430, -10], [0, 0, 0]];
  pags.forEach((p, i) => {
    const a = G.paginas + i * .12, ent = sale(pr(t, a, a + .6)), junta = suave(pr(t, G.orbe - .35, G.orbe + .05));
    const [dx, dy, r] = destinos[i];
    const x = dx * (1 - junta), yy = dy * (1 - junta) + 500 * (1 - ent);
    const z = -900 * (1 - ent), esc = (i === 4 ? 1 : .78) * (1 - .85 * junta);
    poner(p, ent * (1 - pr(t, G.orbe - .05, G.orbe + .1)), 'translate3d(' + x + 'px,' + yy + 'px,' + z + 'px) rotateY(' + (r * (1 - junta) + 25 * (1 - ent)) + 'deg) rotateZ(' + r * .4 * (1 - junta) + 'deg) scale(' + esc + ')', 0);
  });
  $('paginas').style.visibility = t > G.paginas - .1 && t < G.orbe + .2 ? 'visible' : 'hidden';
  // --- F: el orbe late con aros; G: frases con la bolita al final; H: el orbe se vuelve el ícono
  const orbeIn = rebote(pr(t, G.orbe - .05, G.orbe + .45)), orbeChico = suave(pr(t, G.frases[0][0] - .45, G.frases[0][0] - .05));
  const orbeVuelve = suave(pr(t, G.icono - .35, G.icono + .05)), orbeIcono = pr(t, G.icono + .05, G.icono + .35);
  const latido = 1 + .05 * Math.sin((t - G.orbe) * 9) * (1 - orbeChico);
  const vivo = t > G.orbe - .05 && (t < G.frases[0][0] || t > G.icono - .35);
  poner($('orbe'), vivo ? 1 - orbeIcono : 0, 'scale(' + Math.max(0, orbeIn * latido * mezcla(1, .25, orbeChico * (1 - orbeVuelve)) * (1 + .15 * orbeVuelve)) + ')', 0);
  [...document.querySelectorAll('.aro')].forEach((a, i) => {
    const per = ((t - G.orbe - i * .4) % 1.2 + 1.2) % 1.2 / 1.2;
    const on = t > G.orbe + i * .4 && t < G.frases[0][0] - .3;
    poner(a, on ? (1 - per) * .9 : 0, 'scale(' + (1 + 2.6 * sale(per)) + ')', 0);
  });
  let idx = -1; G.frases.forEach(([t0], i) => { if (t >= t0 - .05) idx = i; });
  const enFrases = t >= G.frases[0][0] - .05 && t < G.icono - .35;
  if (enFrases && idx >= 0) {
    const [t0, f] = G.frases[idx], sig = idx + 1 < G.frases.length ? G.frases[idx + 1][0] : G.icono - .35;
    escribir($('textoG'), f, t, t0, .045, idx + 1 < G.frases.length ? sig - .35 : 0);
  } else $('textoG').textContent = '';
  poner($('fraseG'), enFrases ? 1 : 0, '', 0);
  // el ícono aparece donde estaba el orbe
  const ico = rebote(pr(t, G.icono + .05, G.icono + .55)), sube = suave(pr(t, G.fin, G.fin + .7));
  poner($('icono'), cl(pr(t, G.icono + .05, G.icono + .25)), 'translateY(' + (-330 * sube) + 'px) scale(' + Math.max(0, ico) * (1 - .1 * sube) + ')', 0);
  // --- I: «Cenit.» con las letras que caen, lema y la página
  [...$('marca').querySelectorAll('span')].forEach((s, i) => {
    const p = sale(pr(t, G.letras + i * .08, G.letras + i * .08 + .5));
    poner(s, p, 'translateY(' + (-120 * (1 - p)) + 'px) rotate(' + (-10 * (1 - p)) + 'deg)', 14 * (1 - p));
  });
  $('marca').style.visibility = t > G.letras ? 'visible' : 'hidden';
  $('marca').style.transform = C + 'translateY(30px)';
  const l = sale(pr(t, G.lema, G.lema + .5)), wv = sale(pr(t, G.lema + .4, G.lema + .9));
  poner($('lema'), l, C + 'translateY(' + (190 + 20 * (1 - l)) + 'px)', 0);
  poner($('web'), wv, C + 'translateY(' + (290 + 20 * (1 - wv)) + 'px)', 0);
  // fundido final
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
    for (const t of (args[2] || '0.9,1.9,3.2,4.3,4.95,6.4,8.2,9.2,10.4,11.3,12.8,14.2,15.6,17.0,18.3,19.8,21.5').split(',').map(Number)) {
      await pag.evaluate(t => pintar(t), t);
      await pag.screenshot({ path: path.join(SALIDA, 'boceto-' + t.toFixed(2) + '.jpg'), type: 'jpeg', quality: 85 });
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
