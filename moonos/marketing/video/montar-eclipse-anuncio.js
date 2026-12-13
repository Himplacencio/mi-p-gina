// Video vertical «Hecho con Eclipse» (TikTok, 1080×1920, 16 s), sin voz.
//
// Pedido del dueño (12 de diciembre de 2026): un video «así», como el anuncio en motion design de una IA que el
// dueño mandó (fondo de fuego, botones que brillan, la frase que se escribe sola, el resultado en una tarjeta que
// cambia de color y el cierre «Built with…»), pero de Eclipse, la IA de MoonOS. Todo dibujado aquí: no se copia
// nada de ese video (ni su música ni sus imágenes).
//
// Honesto: muestra solo lo que Eclipse hace de verdad. Las herramientas que salen son las reales de moonos-eclipse
// (ver_sistema, ver_procesos, ver_espacio, ver_errores, cerrar_programa, instalar_programa), la tarjeta pide
// permiso con «Hacerlo / No, gracias» como en la app, y el modelo se llama «Más lista». Los números de la revisión
// son un ejemplo.
//
// Uso: node montar-eclipse-anuncio.js <sonido.wav> <salida.mp4>
//      node montar-eclipse-anuncio.js --bocetos <carpeta> [t1,t2,…]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const BOCETOS = args[0] === '--bocetos';
const [AUDIO, SALIDA] = BOCETOS ? [null, args[1]] : args;
if (!SALIDA) { console.error('Uso: node montar-eclipse-anuncio.js <sonido.wav> <salida.mp4>\n     node montar-eclipse-anuncio.js --bocetos <carpeta> [t1,t2,…]'); process.exit(2); }
const G = JSON.parse(fs.readFileSync(path.join(__dirname, 'eclipse-anuncio-tiempos.json'), 'utf8'));
const W = 1080, H = 1920, FPS = +(process.env.FPS || 30), DUR = G.dur;
const ORO = '#f5b65b';

const CHIPS = [['?', 'Preguntar'], ['◎', 'Revisar mi PC'], ['↓', 'Instalar'], ['⌕', 'Buscar'], ['✦', 'Aprender']];
const CODIGO = [
  ['eclipse', '.revisar(<s>"Mi PC va lenta"</s>)'],
  ['→ ', '<f>ver_sistema</f>()'],
  ['', '   memoria      <n>12,4 GB</n> de 16 GB'],
  ['', '   procesador   <n>38 %</n>'],
  ['→ ', '<f>ver_procesos</f>()'],
  ['', '   firefox          <n>3,1 GB</n>'],
  ['', '   steamwebhelper   <n>0,9 GB</n>'],
  ['', '   plasmashell      <n>0,4 GB</n>'],
  ['→ ', '<f>ver_espacio</f>()'],
  ['', '   disco /      <n>41 GB</n> libres'],
  ['→ ', '<f>ver_errores</f>()'],
  ['', '   sin errores graves <v>✓</v>'],
  ['→ ', 'propone <f>cerrar_programa</f>(<s>"firefox"</s>)'],
];
const FRASE1 = G.frase1, FRASE2 = G.frase2;
const FIN = 'Hecho con Eclipse.';

const HTML = `<!doctype html><html><head><meta charset="utf-8"><style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: ${W}px; height: ${H}px; background: #000; overflow: hidden; font-family: 'Inter', sans-serif; color: #f4f1ea; }
#fuego { position: absolute; inset: 0; }
#escena { position: absolute; inset: 0; perspective: 1500px; perspective-origin: 50% 45%; }
.capa { position: absolute; left: 0; top: 0; width: ${W}px; height: ${H}px; transform-style: preserve-3d; }
.centro { position: absolute; left: 50%; top: 50%; transform-origin: 50% 50%; }
/* marca */
#marca { display: flex; align-items: center; gap: 34px; white-space: nowrap; }
#marca .palabra { font-family: 'Inter Display', 'Inter'; font-weight: 600; font-size: 132px; letter-spacing: -3px; }
#marca .palabra span { display: inline-block; }
.logo { width: 150px; height: 150px; border-radius: 50%; position: relative;
  background: radial-gradient(circle closest-side, #000 0 72%, #fff6df 75%, ${ORO} 84%, #d9822b 96%, transparent 100%); }
.logo::after { content: ''; position: absolute; inset: -34px; border-radius: 50%; z-index: -1;
  background: radial-gradient(circle closest-side, rgba(255,220,160,.0) 50%, rgba(255,200,120,.75) 62%, rgba(245,140,40,.25) 78%, transparent 100%); filter: blur(5px); }
/* botones */
#chips { display: flex; flex-direction: column; align-items: center; gap: 28px; }
#chips .fila { display: flex; gap: 22px; }
.chip { display: flex; align-items: center; gap: 14px; white-space: nowrap; font-size: 42px; font-weight: 500; padding: 20px 32px; border-radius: 26px;
  background: rgba(20,16,12,.55); border: 2px solid rgba(255,236,200,.9);
  box-shadow: 0 0 18px rgba(255,200,120,.75), inset 0 0 14px rgba(255,200,120,.35); text-shadow: 0 0 10px rgba(255,210,150,.6); }
.chip i { font-style: normal; color: #ffe6bd; font-size: 36px; width: 36px; text-align: center; }
/* cursor */
#cursor { position: absolute; left: 0; top: 0; width: 62px; height: 80px; z-index: 50; }
#onda { position: absolute; left: 0; top: 0; width: 120px; height: 120px; margin: -60px 0 0 -60px; border-radius: 50%; border: 4px solid rgba(255,236,200,.9); z-index: 49; }
/* caja de la pregunta */
#caja { width: 960px; height: 330px; margin: -165px 0 0 -480px; border-radius: 46px; }
#caja .fondo { position: absolute; inset: 0; border-radius: 46px; background: linear-gradient(180deg, rgba(24,20,30,.94), rgba(14,12,18,.96));
  border: 2px solid rgba(245,182,91,.30); box-shadow: 0 30px 90px rgba(0,0,0,.6), 0 0 60px rgba(245,160,70,.16); }
#texto { position: absolute; left: 56px; top: 54px; right: 56px; font-size: 50px; font-weight: 500; letter-spacing: -.4px; white-space: nowrap; }
#texto span { display: inline-block; white-space: pre; }
#barrita { position: absolute; display: inline-block; width: 4px; height: 58px; background: ${ORO}; vertical-align: -10px; margin-left: 3px; }
#mas { position: absolute; left: 50px; bottom: 40px; font-size: 64px; font-weight: 300; line-height: 1; }
#controles { position: absolute; right: 40px; bottom: 36px; display: flex; align-items: center; gap: 26px; font-size: 34px; color: #d9d4ca; }
#controles .modelo { display: flex; align-items: center; gap: 10px; }
#controles .modelo b { font-weight: 500; color: #f4f1ea; }
#enviar { width: 74px; height: 74px; border-radius: 22px; background: ${ORO}; color: #1a1205; display: grid; place-items: center; font-size: 44px; font-weight: 800; }
/* código */
#codigo { width: 1000px; margin-left: -500px; font-family: 'JetBrains Mono', monospace; font-size: 40px; line-height: 1.55; white-space: pre; }
#codigo div { will-change: transform, filter; }
#codigo f { color: ${ORO}; } #codigo s { text-decoration: none; color: #9fe29a; } #codigo n { color: #fff; font-weight: 600; } #codigo v { color: #7ee07a; }
#codigo .p { color: #b9a990; }
/* tarjeta */
#tarjeta { width: 900px; height: 640px; margin: -320px 0 0 -450px; border-radius: 52px; overflow: hidden;
  border: 2px solid rgba(255,230,190,.55); box-shadow: 0 40px 120px rgba(0,0,0,.65), 0 0 70px var(--brillo); }
#tarjeta .g1, #tarjeta .g2 { position: absolute; inset: 0; }
#tarjeta .g1 { background: radial-gradient(120% 90% at 100% 100%, #ffb347 0%, #e07a1c 30%, #6b3410 62%, #1c120c 100%); }
#tarjeta .g2 { background: radial-gradient(120% 90% at 100% 100%, #8fa2ff 0%, #4a5cf0 30%, #2a2f9e 60%, #0d0f2c 100%); opacity: 0; }
#tarjeta .vidrio { position: absolute; inset: 0; background: linear-gradient(160deg, rgba(255,255,255,.16), rgba(255,255,255,0) 40%); }
#tarjeta .barra { position: absolute; left: 50px; top: 44px; right: 50px; display: flex; align-items: center; gap: 22px; font-size: 30px; }
#tarjeta .barra .logo { width: 56px; height: 56px; }
#tarjeta .barra .logo::after { inset: -12px; }
#tarjeta .barra b { font-weight: 600; font-size: 34px; }
#tarjeta .pill { margin-left: auto; padding: 8px 20px; border-radius: 99px; background: rgba(255,255,255,.14); border: 1px solid rgba(255,255,255,.28); font-size: 26px; }
.contenido { position: absolute; left: 60px; right: 60px; top: 170px; }
.contenido h1 { font-size: 78px; font-weight: 600; line-height: 1.06; letter-spacing: -2px; }
.contenido p { margin-top: 26px; font-size: 34px; color: rgba(255,255,255,.82); line-height: 1.35; }
.botones { position: absolute; left: 60px; bottom: 54px; display: flex; gap: 20px; }
.boton { padding: 18px 34px; border-radius: 20px; font-size: 34px; font-weight: 600; background: #fff; color: #18130c; box-shadow: 0 6px 20px rgba(0,0,0,.25); }
.boton.vacio { background: transparent; color: #fff; border: 2px solid rgba(255,255,255,.6); box-shadow: none; }
#c2 .boton { color: #141a4a; }
/* final */
#fin .logo { width: 190px; height: 190px; margin: -330px 0 0 -95px; }
#fin .logo::after { inset: -50px; }
#frase { margin-left: -500px; width: 1000px; text-align: center; font-family: 'Inter Display', 'Inter'; font-weight: 600; font-size: 104px; letter-spacing: -2.5px; white-space: nowrap; }
#frase span { display: inline-block; white-space: pre; }
#lema { margin-left: -500px; width: 1000px; text-align: center; font-size: 40px; color: #cfc8ba; }
#web { margin-left: -500px; width: 1000px; text-align: center; font-size: 38px; font-weight: 600; color: ${ORO}; letter-spacing: .5px; }
</style></head><body>
<canvas id="fuego" width="${W}" height="${H}"></canvas>
<div id="escena">
  <div class="capa" id="cMarca"><div class="centro" id="marca"><div class="logo"></div><div class="palabra">${[...'Eclipse'].map(c => '<span>' + c + '</span>').join('')}</div></div></div>
  <div class="capa" id="cChips"><div class="centro" id="chips">
    <div class="fila">${CHIPS.slice(0, 3).map((c, i) => '<div class="chip" id="ch' + i + '"><i>' + c[0] + '</i>' + c[1] + '</div>').join('')}</div>
    <div class="fila">${CHIPS.slice(3).map((c, i) => '<div class="chip" id="ch' + (i + 3) + '"><i>' + c[0] + '</i>' + c[1] + '</div>').join('')}</div>
  </div></div>
  <div class="capa" id="cCodigo"><div class="centro" id="codigo">${CODIGO.map(l => '<div><span class="p">' + l[0] + '</span>' + l[1] + '</div>').join('')}</div></div>
  <div class="capa" id="cTarjeta"><div class="centro" id="tarjeta">
    <div class="g1"></div><div class="g2"></div><div class="vidrio"></div>
    <div class="barra"><div class="logo"></div><b>Eclipse</b><div class="pill" id="pill">Revisión del PC</div></div>
    <div class="contenido" id="c1"><h1>Firefox usa<br>3,1 GB de memoria</h1><p>Es lo que más gasta ahora. Si lo cierras,<br>tu juego tiene más memoria libre.</p></div>
    <div class="contenido" id="c2" style="opacity:0"><h1 id="c2t">Instalar<br>Discord</h1><p id="c2p">Desde Flathub, la tienda de MoonOS.<br>¿Lo instalo?</p></div>
    <div class="botones" id="b1"><div class="boton">Cerrar Firefox</div><div class="boton vacio">No, gracias</div></div>
    <div class="botones" id="b2" style="opacity:0"><div class="boton" id="hacerlo">Hacerlo</div><div class="boton vacio">No, gracias</div></div>
  </div></div>
  <div class="capa" id="cCaja"><div class="centro" id="caja"><div class="fondo"></div>
    <div id="texto"></div><div id="mas">+</div>
    <div id="controles"><div class="modelo"><b>Más lista</b><span style="font-size:24px">⌄</span></div>
      <svg width="34" height="40" viewBox="0 0 24 28" fill="none" stroke="#d9d4ca" stroke-width="2.2" stroke-linecap="round"><rect x="8" y="2" width="8" height="15" rx="4"/><path d="M4 13a8 8 0 0 0 16 0M12 21v5"/></svg>
      <svg width="44" height="40" viewBox="0 0 30 26" stroke="#d9d4ca" stroke-width="2.4" stroke-linecap="round"><path d="M3 10v6M8 6v14M13 3v20M18 8v10M23 5v16M28 11v4"/></svg>
      <div id="enviar">↑</div></div>
  </div></div>
  <div class="capa" id="fin"><div class="centro logo" id="finLogo"></div>
    <div class="centro" id="frase">${[...FIN].map(c => '<span>' + c + '</span>').join('')}</div>
    <div class="centro" id="lema">La IA de MoonOS. Gratis y en tu PC.</div>
    <div class="centro" id="web">moonoslinux.com</div></div>
</div>
<div id="onda"></div>
<svg id="cursor" viewBox="0 0 31 40"><path d="M2 2 L2 33 L10 25.5 L15.5 38 L21 35.6 L15.6 23.4 L27 23.4 Z" fill="#fff" stroke="#111" stroke-width="2.2" stroke-linejoin="round"/></svg>
<script>
const G = ${JSON.stringify(G)}, W = ${W}, H = ${H};
const FRASE1 = ${JSON.stringify(FRASE1)}, FRASE2 = ${JSON.stringify(FRASE2)};
const $ = id => document.getElementById(id);
const cl = x => Math.max(0, Math.min(1, x));
const pr = (t, a, b) => cl((t - a) / (b - a));
const sale = p => 1 - Math.pow(1 - p, 3);
const suave = p => p * p * (3 - 2 * p);
const rebote = p => { const c = 1.7; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };
const mezcla = (a, b, p) => a + (b - a) * p;
const ventana = (t, a, b, ent, sal) => Math.min(pr(t, a, a + ent), 1 - pr(t, b - sal, b));
function poner(el, op, tr, blur) { el.style.opacity = op; el.style.transform = tr || ''; el.style.filter = blur > .3 ? 'blur(' + blur.toFixed(1) + 'px)' : 'none'; el.style.visibility = op > .002 ? 'visible' : 'hidden'; }

// ---------- fuego: una corona de eclipse con cintas de luz (dorada; azul-violeta al final de la tarjeta 2)
const lienzo = $('fuego'), cx = lienzo.getContext('2d');
function fuego(t, fuerza, azul, sol, solY) {
  cx.globalCompositeOperation = 'source-over'; cx.filter = 'none';
  cx.fillStyle = '#000'; cx.fillRect(0, 0, W, H);
  if (fuerza <= .003 && sol <= .003) return;
  const col = (a, k) => { const r = mezcla(255, 110, azul), g = mezcla(150 + 60 * k, 120 + 40 * k, azul), b = mezcla(40 + 60 * k, 255, azul); return 'rgba(' + r.toFixed(0) + ',' + g.toFixed(0) + ',' + b.toFixed(0) + ',' + a.toFixed(3) + ')'; };
  cx.globalCompositeOperation = 'lighter';
  const cinta = (k, fase) => {
    cx.beginPath();
    for (let i = 0; i <= 48; i++) {
      const u = i / 48, y = -300 + u * (H + 600);
      const x = W * (.78 - .58 * u) + Math.sin(u * 3.1 + fase) * (210 + 40 * k) + Math.sin(u * 7.3 + fase * 1.4) * 55;
      i ? cx.lineTo(x, y) : cx.moveTo(x, y);
    }
  };
  [[420, 90, .30, 0], [260, 60, .36, .35], [150, 40, .40, .7]].forEach(([ancho, des, a, k], j) => {
    cinta(j, t * (.5 + .1 * j) + j * 1.9);
    cx.filter = 'blur(' + des + 'px)'; cx.lineWidth = ancho; cx.strokeStyle = col(a * fuerza, k); cx.stroke();
  });
  for (let j = 0; j < 2; j++) {
    cinta(j, t * (.5 + .1 * j) + j * 1.9);
    cx.filter = 'blur(14px)'; cx.lineWidth = 34; cx.strokeStyle = col(.5 * fuerza, 1); cx.stroke();
  }
  if (sol > .003) {   // el sol detrás de la luna: un aro de luz
    const X = W / 2, Y = solY, R = 190;
    cx.filter = 'blur(28px)';
    const g = cx.createRadialGradient(X, Y, R * .7, X, Y, R * 2.1);
    g.addColorStop(0, col(.95 * sol, 1)); g.addColorStop(.35, col(.55 * sol, .5)); g.addColorStop(1, col(0, 0));
    cx.fillStyle = g; cx.beginPath(); cx.arc(X, Y, R * 2.1, 0, 7); cx.fill();
  }
  cx.globalCompositeOperation = 'source-over'; cx.filter = 'none';
}

function escribir(caja, frase, t, t0, vel) {
  const n = Math.max(0, Math.min(frase.length, Math.floor((t - t0) / vel)));
  let h = '';
  for (let i = 0; i < n; i++) {
    const edad = t - (t0 + i * vel), p = cl(edad / .45);
    const r = mezcla(245, 244, p).toFixed(0), g = mezcla(170, 241, p).toFixed(0), b = mezcla(70, 234, p).toFixed(0);
    h += '<span style="color:rgb(' + r + ',' + g + ',' + b + ');opacity:' + cl(edad / .08).toFixed(2) + '">' + frase[i] + '</span>';
  }
  caja.innerHTML = h + '<span id="barrita" style="position:relative;opacity:' + (n < frase.length || Math.floor(t * 2.4) % 2 ? 1 : 0) + '"></span>';
  return n;
}

function cursor(t, puntos) {   // puntos: [t, x, y]; entre ellos se mueve suave
  const c = $('cursor');
  if (t < puntos[0][0] || t > puntos[puntos.length - 1][0] + .01) return false;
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
  // fondo: fuerza del fuego por escena
  let fuerza = .9 * pr(t, 0, .6);
  if (t > G.escribe1 - .2) fuerza = mezcla(.9, .38, pr(t, G.escribe1 - .2, G.escribe1 + .3));
  if (t > G.codigo) fuerza = mezcla(.38, .7, pr(t, G.codigo, G.codigo + .4));
  if (t > G.tarjeta1) fuerza = mezcla(.7, .32, pr(t, G.tarjeta1, G.tarjeta1 + .5));
  if (t > G.fin - .35) fuerza = .32 * (1 - pr(t, G.fin - .35, G.fin));
  const azul = sale(pr(t, G.tarjeta2, G.tarjeta2 + .6)) * (1 - pr(t, G.fin - .3, G.fin));
  const sol = ventana(t, G.eclipse, G.chips + .1, .6, .35) + .45 * ventana(t, G.fin, 99, .8, .01);
  fuego(t, fuerza, azul, sol, t < G.fin ? H / 2 - 115 : H / 2 - 235);

  // 1) la marca: logo + «Eclipse», letra por letra
  const vm = ventana(t, G.eclipse, G.chips + .05, .5, .3);
  const salidaM = pr(t, G.chips - .25, G.chips + .05);
  poner($('cMarca'), vm, 'translateZ(' + (-260 * (1 - sale(pr(t, G.eclipse, G.marca + .4))) + 420 * salidaM) + 'px)', 22 * salidaM);
  const mx = mezcla(-75, -300, sale(pr(t, G.marca - .15, G.marca + .45)));
  $('marca').style.transform = 'translate(' + mx + 'px, -115px)';
  [...$('marca').querySelectorAll('.palabra span')].forEach((s, i) => {
    const p = pr(t, G.marca + i * .06, G.marca + i * .06 + .32);
    s.style.opacity = p; s.style.filter = p < 1 ? 'blur(' + (14 * (1 - p)).toFixed(1) + 'px)' : 'none';
    s.style.transform = 'translateX(' + (30 * (1 - sale(p))) + 'px)';
  });

  // 2) los botones con brillo; el cursor aprieta «Revisar mi PC»
  const vc = ventana(t, G.chips, G.escribe1 - .05, .35, .25);
  poner($('cChips'), vc, 'translateZ(' + (-200 * (1 - sale(pr(t, G.chips, G.chips + .45))) + 380 * pr(t, G.escribe1 - .3, G.escribe1)) + 'px)', 18 * (1 - pr(t, G.chips, G.chips + .35)) + 16 * pr(t, G.escribe1 - .3, G.escribe1));
  $('chips').style.transform = 'translate(-50%, -50%)';
  for (let i = 0; i < 5; i++) {
    const p = pr(t, G.chips + i * .05, G.chips + i * .05 + .4), ch = $('ch' + i);
    const apretado = i === 1 ? 1 - .07 * Math.sin(Math.PI * pr(t, G.clic1, G.clic1 + .22)) : 1;
    const elegido = i === 1 ? pr(t, G.clic1, G.clic1 + .1) : 0;
    ch.style.transform = 'translateY(' + (40 * (1 - sale(p))) + 'px) scale(' + apretado + ')';
    ch.style.opacity = cl(p * 2) * (i === 1 ? 1 : 1 - .55 * pr(t, G.clic1, G.clic1 + .25));
    ch.style.background = elegido ? 'rgba(245,182,91,' + (.12 + .25 * elegido) + ')' : 'rgba(20,16,12,.55)';
  }
  let hayCursor = false;
  if (t < G.escribe1) {
    const chip = $('ch1').getBoundingClientRect();
    const X = chip.left + chip.width * .62, Y = chip.top + chip.height * .55;
    hayCursor = cursor(t, [[G.cursor, W * .78, H * .78], [G.clic1 - .05, X, Y], [G.escribe1 - .1, X + 6, Y + 4]]);
    onda(t, G.clic1, X, Y);
  }

  // 3) la caja de la pregunta: primero solo la frase, después la caja entera; dos preguntas
  const enSegunda = t >= G.sube + .2;
  const vq = t < G.sube ? ventana(t, G.escribe1 - .1, G.codigo + .1, .2, .25) : ventana(t, G.sube + .1, G.tarjeta2 + .05, .25, .2);
  const marco = enSegunda ? 1 : sale(pr(t, G.caja, G.caja + .45));
  const y1 = enSegunda ? 470 : mezcla(-30, 0, marco);
  const esc = mezcla(1.18, 1, marco) * (1 - .06 * Math.sin(Math.PI * pr(t, enSegunda ? G.envia2 : G.envia1, (enSegunda ? G.envia2 : G.envia1) + .2)));
  const fuga = enSegunda ? pr(t, G.envia2, G.tarjeta2 + .05) : pr(t, G.envia1, G.codigo + .1);
  poner($('cCaja'), vq, 'translateY(' + (y1 + 260 * sale(pr(t, G.sube - .1, G.sube + .3)) * 0) + 'px) translateZ(' + (-420 * fuga) + 'px) scale(' + esc + ')', 14 * fuga);
  $('caja').querySelector('.fondo').style.opacity = marco;
  $('mas').style.opacity = 1; $('controles').style.opacity = marco;
  $('enviar').style.boxShadow = '0 0 ' + (40 * Math.sin(Math.PI * pr(t, enSegunda ? G.envia2 : G.envia1, (enSegunda ? G.envia2 : G.envia1) + .3))).toFixed(0) + 'px rgba(245,182,91,.9)';
  if (enSegunda) escribir($('texto'), FRASE2, t, G.escribe2, G.vel2);
  else escribir($('texto'), FRASE1, t, G.escribe1, G.vel1);

  // 4) las herramientas pasan volando (como el código del video), con desenfoque de movimiento
  const vcod = ventana(t, G.codigo, G.tarjeta1 + .25, .15, .35);
  poner($('cCodigo'), vcod, 'rotateX(16deg) rotateY(-14deg)', 0);
  $('codigo').style.transform = 'translateY(-50%)';
  [...$('codigo').children].forEach((d, i) => {
    const p = pr(t, G.codigo + i * .07, G.codigo + i * .07 + .55), e = sale(p);
    const z = mezcla(-1600, 0, e) + 260 * pr(t, G.tarjeta1 - .2, G.tarjeta1 + .25);
    d.style.opacity = cl(p * 3);
    d.style.transform = 'translateZ(' + z + 'px) translateX(' + (Math.sin(i * 2.1) * 140 * (1 - e)) + 'px)';
    d.style.filter = 'blur(' + (Math.min(26, 30 * (1 - e) + 22 * pr(t, G.tarjeta1 - .2, G.tarjeta1 + .25))).toFixed(1) + 'px)';
  });

  // 5) la tarjeta con el resultado; sube, cambia a la instalación (y de color) y se aprieta «Hacerlo»
  const vt = ventana(t, G.tarjeta1 - .1, G.fin, .3, .35);
  const ent = sale(pr(t, G.tarjeta1 - .1, G.tarjeta1 + .7));
  const subir = suave(pr(t, G.sube - .1, G.sube + .45)), bajar = suave(pr(t, G.tarjeta2 - .1, G.tarjeta2 + .5));
  const ty = mezcla(0, -440, subir * (1 - bajar)) + mezcla(-110, 0, 1) * 0;
  const ry = mezcla(-38, -8, ent) + 8 * subir * (1 - bajar) + 6 * Math.sin(t * .8);
  const rx = mezcla(22, 6, ent) + 3 * Math.sin(t * .6);
  const cambio = pr(t, G.tarjeta2, G.tarjeta2 + .5);
  const golpe = Math.sin(Math.PI * cambio);
  poner($('cTarjeta'), vt, 'translateY(' + ty + 'px) translateZ(' + (mezcla(-900, 0, ent) - 120 * golpe + 300 * pr(t, G.fin - .35, G.fin)) + 'px) rotateY(' + ry + 'deg) rotateX(' + rx + 'deg) scale(' + (1 - .1 * subir * (1 - bajar)) + ')',
    18 * (1 - ent) + 10 * golpe + 18 * pr(t, G.fin - .35, G.fin));
  $('tarjeta').querySelector('.g2').style.opacity = cambio;
  $('tarjeta').style.setProperty('--brillo', 'rgba(' + mezcla(245, 110, cambio).toFixed(0) + ',' + mezcla(150, 130, cambio).toFixed(0) + ',' + mezcla(60, 255, cambio).toFixed(0) + ',.38)');
  $('c1').style.opacity = 1 - pr(t, G.tarjeta2, G.tarjeta2 + .25); $('b1').style.opacity = $('c1').style.opacity;
  const hecho = pr(t, G.instalado, G.instalado + .3);
  $('c2').style.opacity = pr(t, G.tarjeta2 + .2, G.tarjeta2 + .45);
  $('b2').style.opacity = pr(t, G.tarjeta2 + .25, G.tarjeta2 + .5) * (1 - hecho);
  $('c2t').innerHTML = t >= G.instalado ? '✓ Discord<br>instalado' : 'Instalar<br>Discord';
  $('c2p').innerHTML = t >= G.instalado ? 'Ya está en tu menú.<br>Eclipse pidió permiso antes de hacerlo.' : 'Desde Flathub, la tienda de MoonOS.<br>¿Lo instalo?';
  $('c2').style.filter = t >= G.instalado && hecho < 1 ? 'blur(' + (10 * (1 - hecho)).toFixed(1) + 'px)' : 'none';
  $('pill').textContent = t >= G.tarjeta2 + .2 ? 'Instalar programa' : 'Revisión del PC';
  $('hacerlo').style.transform = 'scale(' + (1 - .08 * Math.sin(Math.PI * pr(t, G.clic2, G.clic2 + .22))) + ')';
  if (t >= G.tarjeta2 + .3 && t < G.instalado + .3) {
    const b = $('hacerlo').getBoundingClientRect(), X = b.left + b.width * .6, Y = b.top + b.height * .6;
    hayCursor = cursor(t, [[G.tarjeta2 + .3, W * .82, H * .86], [G.clic2 - .05, X, Y], [G.instalado + .3, X + 4, Y + 6]]);
    onda(t, G.clic2, X, Y);
  }
  if (t >= G.escribe1 && t < G.tarjeta2 + .3) $('onda').style.opacity = 0;
  $('cursor').style.opacity = hayCursor ? 1 : 0;

  // 6) cierre: el eclipse y «Hecho con Eclipse.» con las letras que caen a su lugar
  const vf = t >= G.fin ? 1 - pr(t, G.dur - .35, G.dur) : 0;
  poner($('fin'), vf, '', 0);
  const pl = sale(pr(t, G.fin, G.fin + .6));
  $('finLogo').style.opacity = pl;
  $('finLogo').style.transform = 'scale(' + (.6 + .4 * rebote(pr(t, G.fin, G.fin + .6))) + ') translateY(' + (-20 * pr(t, G.lema, G.dur)) + 'px)';
  $('frase').style.transform = 'translateY(-40px)';
  [...$('frase').children].forEach((s, i) => {
    const p = pr(t, G.letras + i * .035, G.letras + i * .035 + .5), e = rebote(p);
    s.style.opacity = cl(p * 4);
    s.style.transform = 'translateY(' + (-220 * (1 - e) + (i % 3 - 1) * 30 * (1 - e)) + 'px) rotate(' + ((i % 2 ? 1 : -1) * 40 * (1 - e)) + 'deg)';
    s.style.filter = p < 1 ? 'blur(' + (8 * (1 - p)).toFixed(1) + 'px)' : 'none';
  });
  $('lema').style.opacity = sale(pr(t, G.lema, G.lema + .5));
  $('lema').style.transform = 'translateY(' + (80 + 20 * (1 - sale(pr(t, G.lema, G.lema + .5)))) + 'px)';
  $('web').style.opacity = sale(pr(t, G.lema + .4, G.lema + .9));
  $('web').style.transform = 'translateY(' + (160 + 20 * (1 - sale(pr(t, G.lema + .4, G.lema + .9)))) + 'px)';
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
    for (const t of (args[2] || '0.8,1.6,2.6,3.1,4.2,5.2,6.2,7.6,9.6,10.8,11.9,13.5,15.0').split(',').map(Number)) {
      await pagina.evaluate(t => pintar(t), t);
      await pagina.screenshot({ path: path.join(SALIDA, 'boceto-' + t.toFixed(2) + '.jpg'), type: 'jpeg', quality: 85 });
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
