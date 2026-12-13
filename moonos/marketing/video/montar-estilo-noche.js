// Video vertical «Estilo Noche» (TikTok, 1080×1920, 12,2 s), con la música del video de referencia.
//
// Pedido del dueño (13 de diciembre de 2026): un video del nuevo diseño de MoonOS como el de referencia que mandó
// (tipografía en movimiento: «Imagine building anything», una cajita donde se escribe, tarjetas que vuelan en 3D,
// «and boom / it's there», widgets, «Just add it to your phone», el título con letra de pincel y el logo), con la
// misma música (TikTok la reconoce sola). Lo de MoonOS está dibujado aquí o sale de capturas REALES de la máquina
// virtual de la prueba (moonos/test-results): el escritorio con el Estilo Noche y «Escribir a Luna». Los íconos del
// dock salen en gris y toman su color al subir, que es lo que hace el dock de verdad al pasar el mouse.
//
// Uso: node montar-estilo-noche.js <carpeta-de-imagenes> <musica.wav|mp4> <salida.mp4>
//      node montar-estilo-noche.js <carpeta-de-imagenes> --bocetos <carpeta> [t1,t2,…]
// En la carpeta de imágenes: noche.png (escritorio, 1280×800), luna-noche.png (Escribir a Luna), capsulas.jpg,
// luna-icono.png, KaushanScript.ttf (letra de pincel, OFL) e iconos/ (los del dock en SVG).
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const IMG = args[0];
const BOCETOS = args[1] === '--bocetos';
const [AUDIO, SALIDA] = BOCETOS ? [null, args[2]] : [args[1], args[2]];
if (!SALIDA) { console.error('Uso: node montar-estilo-noche.js <imagenes> <musica> <salida.mp4>\n     node montar-estilo-noche.js <imagenes> --bocetos <carpeta> [t1,t2,…]'); process.exit(2); }
const W = 1080, H = 1920, FPS = +(process.env.FPS || 30), DUR = 12.2;
const b64 = (f, tipo) => 'data:' + tipo + ';base64,' + fs.readFileSync(path.join(IMG, f)).toString('base64');
const I = {
  noche: b64('noche.png', 'image/png'), luna: b64('luna-noche.png', 'image/png'),
  caps: b64('capsulas.jpg', 'image/jpeg'), icono: b64('luna-icono.png', 'image/png'),
  letra: b64('KaushanScript.ttf', 'font/ttf'),
};
// los íconos del dock de MoonOS (en alta resolución, para verlos grandes): cuadrícula de apps, archivos, Cenit,
// Steam, Tienda, Luna y terminal. En la carpeta «iconos/» (WhiteSur GPL-3.0, el de Cenit y el de Luna son de MoonOS).
const ICONOS_DOCK = ['view-app-grid.svg', 'folder.svg', 'cenit.svg', 'steam.svg', 'tienda.svg', 'luna', 'terminal.svg']
  .map(f => f === 'luna' ? I.icono : b64(path.join('iconos', f), 'image/svg+xml'));
// Momentos (s), calzados con los golpes de la música (medidos con el flujo espectral del audio)
const T = { negro: 1.12, vuelan: 2.62, listo: 3.67, esta: 4.2, dock: 5.25, color: 5.78, pc: 6.83, monitor: 7.95,
  flash: 8.41, vuelve: 8.66, titulo: 9.47, logo: 10.52, marca: 11.05, fin: DUR };
const AZUL = '#0a84ff';

const HTML = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face { font-family: 'Pincel'; src: url(${I.letra}); }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: ${W}px; height: ${H}px; overflow: hidden; background: #fff; font-family: 'Inter', sans-serif; }
.esc { position: absolute; inset: 0; display: none; align-items: center; justify-content: center; }
.blanco { background: #fff; color: #1d1d1f; } .negro { background: #000; color: #f5f5f7; }
.frase { font-size: 80px; font-weight: 500; letter-spacing: -1.5px; white-space: nowrap; display: flex; gap: 22px; align-items: center; }
.frase span { display: inline-block; }
.azul { color: ${AZUL}; }
/* B: la cajita de Luna */
#fila { font-size: 92px; font-weight: 500; letter-spacing: -2px; display: flex; flex-direction: column; align-items: center; gap: 46px; white-space: nowrap; }
#pill { position: relative; height: 124px; min-width: 300px; border-radius: 62px; display: flex; align-items: center; gap: 22px; padding: 0 44px 0 30px; overflow: hidden;
  background: rgba(245,243,252,.96); color: #2a2540; font-size: 52px; font-weight: 450; letter-spacing: -.5px; }
#pill::before { content: ''; position: absolute; inset: -3px; border-radius: 46px; z-index: -1;
  background: conic-gradient(from var(--g, 0deg), #5ee7ff, #6b8cff, #b06bff, #ff6bb5, #ffb38a, #7cf0c0, #5ee7ff); filter: blur(6px); }
#pillMarco { position: relative; padding: 5px; border-radius: 67px; }
#pillMarco::before { content: ''; position: absolute; inset: 0; border-radius: 67px;
  background: conic-gradient(from var(--g, 0deg), #5ee7ff, #6b8cff, #b06bff, #ff6bb5, #ffb38a, #7cf0c0, #5ee7ff); }
#pillMarco::after { content: ''; position: absolute; inset: -18px; border-radius: 80px; z-index: -1; opacity: .55;
  background: conic-gradient(from var(--g, 0deg), #5ee7ff, #6b8cff, #b06bff, #ff6bb5, #ffb38a, #7cf0c0, #5ee7ff); filter: blur(22px); }
#pill img { width: 66px; height: 66px; }
#escrito { white-space: pre; }
#barra { display: inline-block; width: 4px; height: 60px; background: #6b5cff; margin-left: 2px; vertical-align: middle; }
/* C: tarjetas que vuelan */
#vuelo { perspective: 1400px; }
.carta { position: absolute; left: 50%; top: 50%; border-radius: 28px; overflow: hidden; box-shadow: 0 30px 80px rgba(0,0,0,.6);
  background-size: cover; background-repeat: no-repeat; }
#soloEscribe { position: absolute; font-size: 104px; text-shadow: 0 0 40px #000; font-weight: 500; letter-spacing: -1px; color: #f5f5f7; }
.mancha { position: absolute; border-radius: 50%; filter: blur(70px); opacity: .55; }
/* F: los íconos del dock: uno en gris, toma color y se abren en abanico, saltando */
#abanico { position: absolute; left: 50%; top: 50%; width: 0; height: 0; }
.ico { position: absolute; width: 200px; height: 200px; margin: -100px 0 0 -100px; transform-origin: 50% 100%; }
#puntero { position: absolute; left: 0; top: 0; width: 56px; height: 73px; z-index: 50; }
.ico img { width: 100%; height: 100%; filter: drop-shadow(0 26px 30px rgba(0,0,0,.28)); }
#barraDock { position: absolute; left: 50%; top: 50%; width: 1040px; height: 190px; margin: -67px 0 0 -520px; border-radius: 48px;
  background: rgba(14,14,18,.92); box-shadow: 0 30px 70px rgba(0,0,0,.3), inset 0 0 0 2px rgba(255,255,255,.08); }
/* H: el monitor */
.monitor { position: absolute; left: 50%; top: 50%; width: 980px; padding: 18px; border-radius: 34px; background: #0d0d10;
  box-shadow: 0 50px 120px rgba(0,0,0,.35), inset 0 0 0 2px #2a2a30; }
.monitor img { display: block; width: 100%; border-radius: 16px; }
.monitor .pie { position: absolute; left: 50%; bottom: -150px; width: 260px; height: 150px; margin-left: -130px;
  background: linear-gradient(180deg, #2b2b31, #18181c); clip-path: polygon(30% 0, 70% 0, 82% 100%, 18% 100%); }
#flashImg { position: absolute; width: 1700px; left: 50%; top: 50%; border-radius: 30px; }
/* I-K: letra de pincel */
.pincel { font-family: 'Pincel'; font-size: 170px; white-space: nowrap; line-height: 1.3; padding: 0 30px; }
#marcaLogo { width: 120px; height: 120px; margin-right: 26px; }
#web { position: absolute; font-size: 42px; color: #9a9aa2; letter-spacing: .5px; }
</style></head><body>

<div class="esc blanco" id="A">
  <div class="frase" id="fA" style="font-size:110px;flex-wrap:wrap;justify-content:center;width:900px;row-gap:6px;white-space:normal"><span>Imagina</span><span>un</span><span>escritorio</span><span>nuevo</span></div>
</div>

<div class="esc negro" id="B">
  <div id="fila"><span id="b1">Escríbele</span>
    <div id="pillMarco"><div id="pill"><img src="${I.icono}"><span id="escrito"></span><span id="barra"></span></div></div>
    <span id="b2">a Luna</span></div>
</div>

<div class="esc negro" id="C">
  <div id="vuelo" style="position:absolute;inset:0">
    <div class="mancha" style="left:80px;top:500px;width:420px;height:420px;background:#6b5cff"></div>
    <div class="mancha" style="right:60px;top:1100px;width:460px;height:460px;background:#ff6bb5"></div>
    <div class="mancha" style="left:300px;top:1450px;width:380px;height:380px;background:#5ee7ff"></div>
    <div class="carta" id="k0"></div><div class="carta" id="k1"></div><div class="carta" id="k2"></div>
    <div class="carta" id="k3"></div><div class="carta" id="k4"></div>
  </div>
  <div id="soloEscribe">solo escribe</div>
</div>

<div class="esc blanco" id="D"><div class="frase" id="fD" style="font-size:140px">y listo</div></div>

<div class="esc blanco" id="E"><div class="frase" id="fE" style="font-size:140px;gap:34px"><span id="e1">ya</span><span id="e2" class="azul">está</span></div></div>

<div class="esc blanco" id="F"><div id="barraDock"></div><div id="abanico"></div>
  <svg id="puntero" viewBox="0 0 46 60"><path d="M4 3 L4 48 L15 37 L23 56 L31 52 L23 34 L39 34 Z" fill="#111" stroke="#fff" stroke-width="3" stroke-linejoin="round"/></svg></div>

<div class="esc blanco" id="G"><div class="frase" id="fG" style="font-size:118px;gap:30px"><span>Ahora</span><span>en</span><span class="azul" id="gTu">tu</span><span>PC</span></div></div>

<div class="esc blanco" id="H">
  <div class="monitor" id="mon"><img id="monImg" src="${I.noche}"><div class="pie"></div></div>
  <img id="flashImg" src="${I.luna}">
</div>

<div class="esc blanco" id="I"><div class="pincel" id="tit">Estilo Noche</div></div>

<div class="esc negro" id="J"><div style="display:flex;align-items:center"><img id="marcaLogo" src="${I.icono}"><div class="pincel" id="tit2" style="font-size:120px;padding:0">Estilo Noche</div></div></div>

<div class="esc negro" id="K"><div class="pincel" id="mos">MoonOS</div><div id="web">moonoslinux.com</div></div>

<script>
const $ = id => document.getElementById(id);
const cl = v => Math.max(0, Math.min(1, v));
const pr = (t, a, b) => cl((t - a) / (b - a));
const sale = p => 1 - Math.pow(1 - p, 3);
const suave = p => p * p * (3 - 2 * p);
const mezcla = (a, b, p) => a + (b - a) * p;
const rebote = p => { const c = 1.9; return p >= 1 ? 1 : 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };
const T = ${JSON.stringify(T)};
const W = ${W}, H = ${H};
const CARTAS = [
  // imagen, recorte (x, y, ancho, alto en la captura de 1280×800), ancho en el video, posición final, giro
  ['${I.luna}', [860, 60, 410, 150], 720, [-120, -560], [12, -22]],
  ['${I.noche}', [415, 718, 452, 78], 820, [110, 520], [-14, 18]],
  ['${I.noche}', [910, 4, 370, 38], 640, [170, -230], [8, 26]],
  ['${I.caps}', [700, 300, 900, 900], 330, [-290, 160], [-10, -30]],
  ['${I.luna}', [0, 0, 1280, 800], 620, [210, 120], [16, 30]],
];
CARTAS.forEach((c, i) => {
  const k = $('k' + i), [x, y, w, h] = c[1], esc = c[2] / w, ancho = c[0].indexOf('image/jpeg') > 0 ? 2560 : 1280;
  const alto = c[0].indexOf('image/jpeg') > 0 ? 1440 : 800;
  k.style.width = c[2] + 'px'; k.style.height = (h * esc) + 'px';
  k.style.backgroundImage = 'url(' + c[0] + ')';
  k.style.backgroundSize = (ancho * esc) + 'px ' + (alto * esc) + 'px';
  k.style.backgroundPosition = (-x * esc) + 'px ' + (-y * esc) + 'px';
  k.style.marginLeft = (-c[2] / 2) + 'px'; k.style.marginTop = (-h * esc / 2) + 'px';
});
const ICONOS = ${JSON.stringify(ICONOS_DOCK)};
ICONOS.forEach((src, i) => {
  const d = document.createElement('div'); d.className = 'ico'; d.id = 'ic' + i;
  d.innerHTML = '<img src="' + src + '">'; $('abanico').appendChild(d);
});
const LUNA = 5;   // el que aparece primero
const FRASE = 'pon el estilo noche';

function mostrar(t) {
  const orden = [['A', 0, T.negro], ['B', T.negro, T.vuelan], ['C', T.vuelan, T.listo], ['D', T.listo, T.esta], ['E', T.esta, T.dock],
    ['F', T.dock, T.pc], ['G', T.pc, T.monitor], ['H', T.monitor, T.titulo], ['I', T.titulo, T.logo], ['J', T.logo, T.marca], ['K', T.marca, 99]];
  orden.forEach(([id, a, b]) => $(id).style.display = t >= a && t < b ? 'flex' : 'none');
}
function letras(cont, t, t0, paso, dur) {
  [...cont.children].forEach((s, i) => {
    const p = pr(t, t0 + i * paso, t0 + i * paso + dur), e = sale(p);
    s.style.opacity = cl(p * 2.5);
    s.style.transform = 'translateY(' + (26 * (1 - e)) + 'px)';
    s.style.filter = p < 1 ? 'blur(' + (10 * (1 - e)).toFixed(1) + 'px)' : 'none';
  });
}

function pintar(t) {
  mostrar(t);
  // A) «Imagina un escritorio nuevo»: las palabras aparecen
  if (t < T.negro) {
    letras($('fA'), t, .12, .09, .35);
    [...$('fA').children].forEach((s, i) => { s.style.color = t < .2 + i * .09 + .2 ? '${AZUL}' : '#1d1d1f'; });
    $('fA').style.transform = 'scale(' + (1 + .04 * pr(t, .3, T.negro)) + ')';
  }
  // B) la cajita de Luna: se escribe «pon el estilo noche» y la cajita crece
  if (t >= T.negro && t < T.vuelan) {
    const p0 = T.negro + .15, n = Math.floor(cl((t - p0) / 1.0) * FRASE.length);
    $('escrito').textContent = FRASE.slice(0, n);
    $('barra').style.opacity = (Math.floor(t * 4) % 2 || n < FRASE.length) ? 1 : 0;
    document.documentElement.style.setProperty('--g', (t * 220).toFixed(0) + 'deg');
    const e = sale(pr(t, T.negro, T.negro + .35));
    $('fila').style.transform = 'scale(' + mezcla(.9, 1, e) * (1 + .06 * pr(t, T.vuelan - .45, T.vuelan)) + ')';
    $('fila').style.opacity = e;
    $('fila').style.filter = 'blur(' + (12 * pr(t, T.vuelan - .2, T.vuelan)).toFixed(1) + 'px)';
  }
  // C) capturas reales que vuelan en 3D y «solo escribe»
  if (t >= T.vuelan && t < T.listo) {
    CARTAS.forEach((c, i) => {
      const p = pr(t, T.vuelan + i * .06, T.vuelan + i * .06 + .75), e = sale(p), d = pr(t, T.listo - .3, T.listo);
      const [fx, fy] = c[3], [rx, ry] = c[4];
      const z = mezcla(-2200, 0, e) + 900 * d;
      $('k' + i).style.transform = 'translate(' + (fx * mezcla(1.6, 1, e)) + 'px,' + (fy * mezcla(1.4, 1, e)) + 'px) translateZ(' + z + 'px) rotateX(' + (rx * (1 - .4 * e)) + 'deg) rotateY(' + (ry * (1 - .4 * e) + 6 * Math.sin(t * 2 + i)) + 'deg)';
      $('k' + i).style.opacity = cl(p * 3) * (1 - d);
      $('k' + i).style.filter = 'blur(' + (Math.max(0, 14 * (1 - e)) + 18 * d).toFixed(1) + 'px)';
    });
    const ps = pr(t, T.vuelan + .3, T.vuelan + .6);
    $('soloEscribe').style.opacity = ps * (1 - pr(t, T.listo - .2, T.listo));
    $('soloEscribe').style.filter = 'blur(' + (12 * (1 - ps)).toFixed(1) + 'px)';
    $('soloEscribe').style.transform = 'scale(' + (1 + .08 * pr(t, T.vuelan, T.listo)) + ')';
  }
  // D) «y listo»
  if (t >= T.listo && t < T.esta) {
    const p = pr(t, T.listo, T.listo + .2);
    $('fD').style.transform = 'scale(' + mezcla(1.25, 1, sale(p)) + ')';
    $('fD').style.filter = 'blur(' + (14 * (1 - p)).toFixed(1) + 'px)'; $('fD').style.opacity = p;
  }
  // E) «ya está» («está» llega en azul y se vuelve negro)
  if (t >= T.esta && t < T.dock) {
    const p1 = pr(t, T.esta, T.esta + .2), p2 = pr(t, T.esta + .26, T.esta + .5);
    $('e1').style.opacity = p1; $('e1').style.filter = 'blur(' + (10 * (1 - p1)).toFixed(1) + 'px)';
    $('e2').style.opacity = p2; $('e2').style.transform = 'translateX(' + (40 * (1 - sale(p2))) + 'px)';
    $('e2').style.color = t < T.esta + .7 ? '${AZUL}' : '#1d1d1f';
  }
  // F) el ícono de Luna en gris; toma su color; se abren todos en abanico saltando; y suben uno por uno
  //    (como cuando pasa el mouse por el dock: crecen y toman su color)
  if (t >= T.dock && t < T.pc) {
    const abre = sale(pr(t, T.color, T.color + .45));
    const barra = sale(pr(t, T.color + .35, T.color + .7));
    $('barraDock').style.opacity = barra;
    // el puntero entra por la izquierda, recorre el dock y sale
    const pp = pr(t, T.color + .45, T.pc - .05), hayPuntero = pp > 0 && pp < 1;
    const px = mezcla(W / 2 - 520, W / 2 + 520, suave(pp));
    $('puntero').style.opacity = cl(pp * 8) * cl((1 - pp) * 8);
    $('puntero').style.transform = 'translate(' + (px - 6) + 'px,' + (H / 2 + 40) + 'px)';
    $('barraDock').style.transform = 'translateY(' + (60 * (1 - barra)) + 'px) scaleX(' + mezcla(.6, 1, barra) + ')';
    ICONOS.forEach((src, i) => {
      const el = $('ic' + i), k = i - (ICONOS.length - 1) / 2;
      let x, y, esc, gris, op, giro;
      if (i === LUNA) {
        const p = pr(t, T.dock, T.dock + .35);
        // primero grande y solo, al centro; después va a su lugar en la fila
        x = mezcla(0, k * 148, abre); esc = mezcla(mezcla(.3, 1.45, rebote(p)), .72, abre);
        y = mezcla(-40, 0, abre); op = cl(p * 3); giro = 0;
        gris = 1 - pr(t, T.dock + .3, T.dock + .5);
      } else {
        const p = pr(t, T.color + .05 * Math.abs(k), T.color + .05 * Math.abs(k) + .5), e = rebote(p);
        x = mezcla(0, k * 148, sale(p)); y = mezcla(420, 0, e) - 160 * Math.sin(Math.PI * Math.min(1, p * 1.25)) * (1 - p * .6);
        esc = mezcla(.4, .72, e); op = cl(p * 4); giro = (1 - e) * k * -14;
        gris = 1 - pr(t, T.color + .25 + .05 * Math.abs(k), T.color + .5 + .05 * Math.abs(k));
      }
      // el puntero pasa por el dock: el ícono de abajo crece desde su base y los vecinos un poco (como el dock de
      // MoonOS: zoom 1,3 con una curva suave de dos íconos de ancho)
      const cx = W / 2 + k * 148, dd = Math.abs(px - cx) / (148 * 2.2);
      const sube = hayPuntero ? (dd >= 1 ? 0 : (Math.cos(dd * Math.PI) + 1) / 2) : 0;
      el.style.opacity = op;
      el.style.transform = 'translate(' + x + 'px,' + y + 'px) rotate(' + giro + 'deg) scale(' + (esc * (1 + .3 * sube)) + ')';
      el.style.zIndex = i === LUNA && abre < .5 ? 20 : 10 + Math.round(10 * sube);
      el.firstChild.style.filter = 'grayscale(' + gris.toFixed(2) + ') brightness(' + (1 - .08 * gris).toFixed(2) + ') drop-shadow(0 26px 30px rgba(0,0,0,.28))';
    });
  }
  // G) «Ahora en tu PC»
  if (t >= T.pc && t < T.monitor) {
    letras($('fG'), t, T.pc, .08, .3);
    $('gTu').style.color = '${AZUL}';
  }
  // H) el escritorio en un monitor; un golpe en negro con «Escribir a Luna»; vuelve el monitor con Luna
  if (t >= T.monitor && t < T.titulo) {
    const negro = t >= T.flash && t < T.vuelve;
    $('H').style.background = negro ? '#000' : '#fff';
    $('mon').style.display = negro ? 'none' : 'block';
    $('flashImg').style.display = negro ? 'block' : 'none';
    if (negro) {
      const p = pr(t, T.flash, T.vuelve);
      $('flashImg').style.transform = 'translate(-50%,-50%) scale(' + mezcla(1.15, 1.05, sale(p)) + ')';
    } else if (t < T.flash) {
      const e = sale(pr(t, T.monitor, T.monitor + .4));
      $('monImg').src = '${I.noche}';
      $('mon').style.transform = 'translate(-50%,-50%) translateY(' + (500 * (1 - e)) + 'px) scale(' + mezcla(.85, 1, e) + ')';
    } else {
      const p = pr(t, T.vuelve, T.titulo);
      $('monImg').src = '${I.luna}';
      $('mon').style.transform = 'translate(-50%,-50%) perspective(1600px) rotateY(' + mezcla(-14, 6, p) + 'deg) rotateX(' + mezcla(8, 2, p) + 'deg) scale(' + mezcla(1.02, 1.12, p) + ')';
    }
  }
  // I) «Estilo Noche» con letra de pincel, se escribe de izquierda a derecha
  if (t >= T.titulo && t < T.logo) {
    const p = sale(pr(t, T.titulo, T.titulo + .45));
    $('tit').style.clipPath = 'inset(-20% ' + (100 * (1 - p)) + '% -20% 0)';
    $('tit').style.transform = 'scale(' + (1 + .05 * pr(t, T.titulo, T.logo)) + ')';
  }
  // J) en negro, con la luna
  if (t >= T.logo && t < T.marca) {
    const p = pr(t, T.logo, T.logo + .2);
    $('J').firstElementChild.style.opacity = p;
    $('J').firstElementChild.style.transform = 'scale(' + mezcla(1.1, 1, sale(p)) + ')';
  }
  // K) MoonOS y la página; se desenfoca al final
  if (t >= T.marca) {
    const p = pr(t, T.marca, T.marca + .25), f = pr(t, T.fin - .3, T.fin);
    $('mos').style.opacity = p * (1 - f);
    $('mos').style.filter = 'blur(' + (10 * (1 - p) + 16 * f).toFixed(1) + 'px)';
    $('mos').style.transform = 'translateY(-40px) scale(' + (1 + .04 * pr(t, T.marca, T.fin)) + ')';
    const w = pr(t, T.marca + .3, T.marca + .6);
    $('web').style.opacity = w * (1 - f); $('web').style.transform = 'translateY(' + (130 + 16 * (1 - w)) + 'px)';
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
    for (const t of (args[3] || '0.5,1.9,3.1,3.9,4.9,5.5,6.2,7.4,8.2,8.5,9.1,9.9,10.8,11.6').split(',').map(Number)) {
      await pagina.evaluate(t => pintar(t), t);
      await pagina.screenshot({ path: path.join(SALIDA, 'boceto-' + t.toFixed(2) + '.jpg'), type: 'jpeg', quality: 85 });
    }
    await navegador.close(); return;
  }
  // la música: los primeros 12,2 s (después viene el cierre de TikTok), con una salida suave
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-t', String(DUR), '-i', AUDIO,
    '-map', '0:v', '-map', '1:a', '-af', 'afade=t=out:st=' + (DUR - 0.3) + ':d=0.3',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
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
