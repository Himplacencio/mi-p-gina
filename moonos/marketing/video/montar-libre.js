// Video «MoonOS ahora es software libre» (16:9, 1920×1080, o 9:16 con --vertical; 19,8 s), sin voz: solo textos y el sonido que mande el dueño.
//
// Pedido del dueño (20 de diciembre de 2026): el mismo ritmo que un anuncio en motion design que mandó (logo sobre
// blanco, aspas 3D sobre negro con palabras que se juntan, código de cerca, una terminal, tarjetas que flotan, una
// red de etiquetas y el logo con el nombre al final). Los cortes caen en los mismos segundos que ese video
// (ESCENAS). Todo lo que se ve está dibujado aquí, con cosas reales de MoonOS: el código es de moonos-canal, la
// captura es la app Actualizaciones con el selector de canal y las tarjetas dicen solo lo que MoonOS ya hace.
//
// Uso: node montar-libre.js <sonido> <salida.mp4>
//      node montar-libre.js --bocetos <carpeta> [t1,t2,…]
//      Con --vertical (en cualquier lugar) sale en 9:16, 1080×1920, para TikTok.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const VERTICAL = process.argv.includes('--vertical');
const args = process.argv.slice(2).filter(a => a !== '--vertical');
const BOCETOS = args[0] === '--bocetos';
const [AUDIO, SALIDA] = BOCETOS ? [null, args[1]] : args;
if (!SALIDA) { console.error('Uso: node montar-libre.js <sonido> <salida.mp4>\n     node montar-libre.js --bocetos <carpeta> [t1,t2,…]'); process.exit(2); }
const [W, H] = VERTICAL ? [1080, 1920] : [1920, 1080];
const FPS = +(process.env.FPS || 30), DUR = 19.8;
// El sonido de referencia trae el final de TikTok (logo y «ding») desde el segundo 18,8: se corta antes.
const FIN_SONIDO = 18.75;
// Segundos de cada corte (los mismos que el video de referencia)
const E = { aspas: 1.23, codigo: 4.33, term: 6.43, clon: 7.47, salida: 8.43, frase: 9.6, tarjetas: 11.67, estable: 13.73,
            app: 14.77, zoom: 15.8, red: 16.87, logo: 17.9 };
const AIRO = path.join(__dirname, '../../profile/airootfs');
const b64 = (f, tipo) => 'data:' + tipo + ';base64,' + fs.readFileSync(f).toString('base64');
const LOGO = b64(path.join(AIRO, 'usr/share/pixmaps/moonos.png'), 'image/png');
const CAPTURA = b64(path.join(__dirname, 'canal-beta.png'), 'image/png');
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
// código real de MoonOS para la escena de cerca, con colores sencillos
const CODIGO = fs.readFileSync(path.join(AIRO, 'usr/local/bin/moonos-canal'), 'utf8').split('\n').slice(17, 75).map(l => {
  if (/^\s*#/.test(l)) return '<i class="c">' + esc(l) + '</i>';
  return esc(l).replace(/("[^"]*")/g, '<i class="s">$1</i>').replace(/\b(if|then|fi|case|esac|local|exit|echo|function)\b/g, '<i class="k">$1</i>');
}).join('\n');

// medialuna en un color (el logo «plano» de las escenas blancas)
let nLuna = 0;   // cada medialuna con su propia máscara (con el mismo id, la de una capa escondida no se dibuja)
const LUNA = color => { const id = 'luna' + (++nLuna); return `<svg viewBox="0 0 100 100"><defs><mask id="${id}"><rect width="100" height="100" fill="#fff"/><circle cx="64" cy="38" r="36" fill="#000"/></mask></defs><circle cx="50" cy="50" r="40" fill="${color}" mask="url(#${id})"/></svg>`; };

const TARJETAS = [
  ['Canal Beta', 'En prueba', 'Las novedades llegan primero a quien quiere probarlas.', -560, -230, -200],
  ['Licencia GPL-3.0', 'Lista', 'Todo el código de MoonOS es libre: míralo, mejóralo y compártelo.', -90, -300, 0],
  ['Volver atrás', 'En prueba', 'Una copia del sistema antes de cada actualización.', 400, -170, -350],
  ['Luna', 'Lista', 'Asistente de voz en español que funciona sin internet.', -450, 170, -80],
  ['Drivers automáticos', 'Lista', 'Detecta NVIDIA, AMD o Intel y deja lo que hace falta.', 60, 200, -260],
  ['Barra de juego', 'En prueba', 'Super + G: clips sin salir del juego.', 560, 240, 40],
];
if (VERTICAL) [[-240, -560], [230, -600], [-230, -10], [240, 30], [-240, 540], [230, 580]].forEach(([x, y], i) => { TARJETAS[i][3] = x; TARJETAS[i][4] = y; });
const ETIQUETAS = [['NVIDIA', -330, -150], ['AMD', 120, -210], ['Intel', -110, 10], ['Notebooks', 300, 60], ['PCs antiguos', -380, 190], ['Dual boot', 160, 230]];
if (VERTICAL) ETIQUETAS.forEach(e => { e[1] = Math.round(e[1] * .62); e[2] = Math.round(e[2] * 2.2); });
const LINEAS = [[0, 2], [1, 2], [2, 3], [2, 4], [3, 5], [1, 3], [4, 5]];

const HTML = `<!doctype html><html><head><meta charset="utf-8"><style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: ${W}px; height: ${H}px; overflow: hidden; background: #F4F4F2; font-family: 'Inter', sans-serif; color: #1B1A22; }
.capa { position: absolute; inset: 0; visibility: hidden; overflow: hidden; }
.centro { position: absolute; left: 50%; top: 50%; }
.lila { background: linear-gradient(90deg, #8E7BFF, #6A4FE8); -webkit-background-clip: text; background-clip: text; color: transparent; }
.negro { background: #050507; }
.blanco { background: #F4F4F2; }
/* palabras que se juntan */
.frase { position: absolute; left: 0; right: 0; top: 50%; display: flex; justify-content: center; gap: 22px; transform: translateY(-50%);
  font-weight: 600; letter-spacing: -1.5px; white-space: nowrap; }
.frase span { display: inline-block; }
/* A y J: logo */
#lunaA, #lunaJ { width: 150px; height: 150px; margin: -75px 0 0 -75px; }
#marca { position: absolute; left: 50%; top: 50%; display: flex; align-items: center; gap: 28px; transform: translate(-50%, -50%); }
#marca .m { width: 150px; height: 150px; }
#marca .n { font-size: 150px; font-weight: 800; letter-spacing: -6px; overflow: hidden; white-space: nowrap; }
#web { position: absolute; left: 0; right: 0; top: calc(50% + 150px); text-align: center; font-size: 38px; font-weight: 500; color: #5A5870; }
/* B: aspas */
#aspas { position: absolute; inset: 0; perspective: 1600px; }
.aspa { position: absolute; left: 50%; top: 50%; width: 760px; height: 300px; margin: -150px 0 0 0; transform-origin: 0 50%;
  border-radius: 26px 120px 26px 26px; background: linear-gradient(115deg, #15131f 0%, #3b2f8a 35%, #8b74ff 62%, #f2a27a 88%, #ffd6a8 100%);
  box-shadow: inset 0 0 60px rgba(0,0,0,.6); }
#fraseB { font-size: 92px; color: #fff; text-shadow: 0 6px 40px rgba(0,0,0,.6); }
/* C: código de cerca */
#codigo { position: absolute; left: 50%; top: 50%; width: 1700px; margin-left: -850px; margin-top: -700px; font: 500 31px/1.55 'DejaVu Sans Mono', monospace;
  color: #cfc8ff; white-space: pre; transform-origin: 50% 50%; }
#codigo .c { color: #7d78a8; font-style: normal; } #codigo .s { color: #ffc7a0; font-style: normal; } #codigo .k { color: #a996ff; font-style: normal; }
#brillo { position: absolute; inset: 0; background: radial-gradient(60% 70% at 78% 60%, rgba(242,162,122,.55), transparent 70%),
  radial-gradient(55% 60% at 30% 70%, rgba(120,90,255,.45), transparent 70%); mix-blend-mode: screen; }
#sombraC { position: absolute; inset: 0; background: radial-gradient(80% 80% at 50% 50%, transparent 30%, rgba(5,5,7,.85)); }
#fraseC { font-size: 96px; color: #fff; text-shadow: 0 6px 40px rgba(0,0,0,.7); }
/* D: terminal */
.term { position: absolute; left: 50%; top: 50%; border-radius: 22px; background: #16151d; color: #e9e6ff;
  font: 500 30px/1.6 'DejaVu Sans Mono', monospace; padding: 64px 40px 30px; white-space: pre; overflow: hidden; }
.term::before { content: ''; position: absolute; left: 26px; top: 24px; width: 16px; height: 16px; border-radius: 50%; background: #ff5f57;
  box-shadow: 26px 0 #febc2e, 52px 0 #28c840; }
#termD { width: 820px; height: 480px; margin: -240px 0 0 -410px; box-shadow: 0 0 0 2px rgba(169,150,255,.6), 0 0 90px rgba(140,110,255,.55), 0 0 160px rgba(242,162,122,.35); }
#termE { width: 1080px; height: 400px; margin: -200px 0 0 -540px; box-shadow: 0 40px 90px rgba(20,15,50,.25); }
.ok { color: #6ee7a8; } .gris { color: #8f89bd; }
.barrita { display: inline-block; width: 16px; height: 34px; vertical-align: -6px; background: #a996ff; }
/* E: frase en blanco */
#fraseE { font-size: 104px; }
.punto { position: absolute; width: 14px; height: 14px; border-radius: 50%; }
/* F: tarjetas */
#tarjetas { position: absolute; inset: 0; perspective: 1800px; }
.tar { position: absolute; left: 50%; top: 50%; width: 400px; padding: 30px 32px; margin: -150px 0 0 -200px; border-radius: 26px; background: #1a1922;
  color: #fff; box-shadow: 0 30px 70px rgba(20,15,50,.28); }
.tar h3 { font-size: 40px; line-height: 1.05; letter-spacing: -1px; margin-bottom: 16px; }
.tar .tag { display: inline-block; font-size: 22px; font-weight: 700; padding: 5px 16px; border-radius: 20px; margin-bottom: 16px; }
.tar .tag.v { background: #1f8f4e; } .tar .tag.m { background: #6a4fe8; }
.tar p { font-size: 24px; line-height: 1.35; color: #b9b5d0; }
#mano { position: absolute; width: 70px; height: 70px; margin: -10px 0 0 -18px; }
/* G */
#fraseG { font-size: 104px; }
/* H: la app */
#fondoH { position: absolute; inset: -10%; background: radial-gradient(45% 55% at 25% 40%, #7b66f0, transparent 70%),
  radial-gradient(45% 55% at 80% 65%, #f2a27a, transparent 70%), #2a2350; filter: blur(30px); }
#app { position: absolute; left: 50%; top: 50%; width: 760px; height: 600px; margin: -300px 0 0 -380px; border-radius: 24px;
  background: url(${CAPTURA}) center / cover; box-shadow: 0 50px 120px rgba(10,5,40,.55); }
#appH { perspective: 1600px; }
#cerca { position: absolute; left: 50%; top: 50%; width: 1500px; height: 620px; margin: -270px 0 0 -750px; border-radius: 40px;
  background: url(${CAPTURA}) 0 100% / 2280px auto no-repeat; box-shadow: 0 40px 100px rgba(20,15,50,.3); }
#tituloH { position: absolute; left: 0; right: 0; top: 90px; text-align: center; font-size: 64px; font-weight: 700; letter-spacing: -1.5px; }
/* I: red de etiquetas */
#red svg { position: absolute; left: 0; top: 0; width: ${W}px; height: ${H}px; }
.eti { position: absolute; left: 50%; top: 50%; padding: 14px 34px; border-radius: 40px; font-size: 40px; font-weight: 700; color: #fff; white-space: nowrap;
  background: linear-gradient(180deg, #9a86ff, #6a4fe8); box-shadow: 0 14px 34px rgba(106,79,232,.35); transform: translate(-50%, -50%); }
#tituloI { position: absolute; left: 0; right: 0; top: 120px; text-align: center; font-size: 78px; font-weight: 700; letter-spacing: -2px; }
${VERTICAL ? `
.frase { flex-wrap: wrap; row-gap: 6px; padding: 0 70px; line-height: 1.08; }
#fraseB { font-size: 104px; } #fraseC { font-size: 100px; } #fraseE, #fraseG { font-size: 110px; }
#marca .m { width: 130px; height: 130px; } #marca .n { font-size: 130px; letter-spacing: -5px; }
#codigo { font-size: 36px; margin-top: -1100px; }
#termD { width: 900px; height: 560px; margin: -280px 0 0 -450px; }
#termE { width: 1000px; height: 440px; margin: -220px 0 0 -500px; font-size: 29px; padding-left: 32px; padding-right: 24px; }
.tar { width: 470px; padding: 34px 34px; } .tar h3 { font-size: 46px; } .tar p { font-size: 28px; } .tar .tag { font-size: 25px; }
#app { transform-origin: 50% 50%; }
#cerca { width: 1000px; height: 300px; margin: -80px 0 0 -500px; background-size: 1520px auto; }
#tituloH { top: 420px; padding: 0 60px; font-size: 76px; line-height: 1.1; }
#tituloH .lila { display: block; text-wrap: balance; }
#tituloI { top: 260px; font-size: 100px; }
.eti { font-size: 46px; }` : ''}
</style></head><body>
<div class="capa blanco" id="A"><div class="centro" id="lunaA">${LUNA('#1B1A22')}</div></div>
<div class="capa negro" id="B"><div id="aspas">${Array.from({ length: 9 }, () => '<div class="aspa"></div>').join('')}</div>
  <div class="frase" id="fraseB">${'MoonOS ahora es software libre'.split(' ').map(w => '<span>' + w + '</span>').join('')}</div></div>
<div class="capa negro" id="C"><div id="codigo">${CODIGO}</div><div id="brillo"></div><div id="sombraC"></div>
  <div class="frase" id="fraseC"><span>Código</span><span>abierto</span><span>·</span><span>GPL-3.0</span></div></div>
<div class="capa negro" id="D"><div class="term" id="termD"></div></div>
<div class="capa blanco" id="Ec"><div class="term" id="termE"></div></div>
<div class="capa blanco" id="F"><div class="punto" id="p1" style="background:#28c840"></div><div class="punto" id="p2" style="background:#8E7BFF"></div>
  <div class="frase" id="fraseE"><span>Hecho</span><span>en</span><span>español,</span><span class="lila">para</span><span class="lila">jugar</span></div></div>
<div class="capa blanco" id="T"><div id="tarjetas">${TARJETAS.map(([t, tag, p]) =>
  '<div class="tar"><h3>' + t + '</h3><span class="tag ' + (tag === 'Lista' ? 'm' : 'v') + '">● ' + tag + '</span><p>' + p + '</p></div>').join('')}</div>
  <svg id="mano" viewBox="0 0 24 24"><path d="M8 13V5.5a1.5 1.5 0 0 1 3 0V12m0-1.5v-2a1.5 1.5 0 0 1 3 0V12m0-1a1.5 1.5 0 0 1 3 0v1.5m0-.5a1.5 1.5 0 0 1 3 0V16a6 6 0 0 1-6 6h-2a6 6 0 0 1-5-2.7l-3.3-5a1.6 1.6 0 0 1 2.6-1.9L8 15" fill="#fff" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg></div>
<div class="capa blanco" id="G"><div class="frase" id="fraseG"><span>Camino</span><span>a</span><span>la</span><span>versión</span><span class="lila">estable</span><span class="lila">2027</span></div></div>
<div class="capa" id="appH"><div id="fondoH"></div><div id="app"></div></div>
<div class="capa blanco" id="Z"><div id="tituloH">Prueba lo nuevo: <span class="lila">Actualizaciones → Canal Beta</span></div><div id="cerca"></div></div>
<div class="capa blanco" id="red"><div id="tituloI">Busco <span class="lila">testers</span></div><svg>${LINEAS.map(() => '<line stroke="#8E7BFF" stroke-width="4" stroke-linecap="round"/>').join('')}</svg>
  ${ETIQUETAS.map(([n]) => '<div class="eti">' + n + '</div>').join('')}</div>
<div class="capa blanco" id="J"><div id="marca"><div class="m">${LUNA('#1B1A22')}</div><div class="n">MoonOS</div></div>
  <div id="web">moonoslinux.com · Discord</div></div>
<script>
const W = ${W}, H = ${H}, E = ${JSON.stringify(E)}, DUR = ${DUR};
const TARJETAS = ${JSON.stringify(TARJETAS)}, ETIQUETAS = ${JSON.stringify(ETIQUETAS)}, LINEAS = ${JSON.stringify(LINEAS)};
const DERIVA = ${VERTICAL ? 50 : 160};
const $ = id => document.getElementById(id);
const cl = x => Math.max(0, Math.min(1, x));
const pr = (t, a, b) => cl((t - a) / (b - a));
const suave = x => x * x * (3 - 2 * x);
const sale = x => 1 - Math.pow(1 - x, 3);
const rebote = x => { const c = 1.7; return x <= 0 ? 0 : 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const ver = (id, a, b, t) => { $(id).style.visibility = t >= a && t < b ? 'visible' : 'hidden'; return t >= a && t < b; };
const poner = (el, op, tr, blur) => { el.style.opacity = op; if (tr !== null) el.style.transform = tr; el.style.filter = blur ? 'blur(' + blur + 'px)' : ''; };
// palabras dispersas que se juntan: cada una entra desde un lugar distinto
const DISP = [[-420, -260], [380, -190], [-300, 230], [460, 210], [60, -320], [-80, 300]];
function juntar(id, t, t0, dur, separar) {
  [...$(id).children].forEach((s, i) => {
    const p = sale(pr(t, t0 + i * .1, t0 + i * .1 + dur)), [dx, dy] = DISP[i % DISP.length], f = separar || 0;
    const x = dx * (1 - p) + dx * .5 * f, y = dy * (1 - p) + dy * .4 * f;
    poner(s, p * (1 - .6 * f), 'translate(' + x + 'px,' + y + 'px) scale(' + (.7 + .3 * p) + ')', 10 * (1 - p));
  });
}
function aparecer(id, t, t0, paso) {   // palabra por palabra, subiendo un poco
  [...$(id).children].forEach((s, i) => {
    const p = sale(pr(t, t0 + i * paso, t0 + i * paso + .35));
    poner(s, p, 'translateY(' + 40 * (1 - p) + 'px)', 8 * (1 - p));
  });
}
function escribir(el, lineas, t, t0, vel) {   // lineas: [texto, segundo en que empieza, ¿se escribe letra a letra?]
  let html = '', ultima = false;
  for (const [txt, ti, tipea] of lineas) {
    if (t < t0 + ti) break;
    const n = tipea ? Math.floor((t - t0 - ti) / vel) : txt.length;
    html += txt.slice(0, n).replace(/✓/g, '<span class="ok">✓</span>') + (n >= txt.length ? '\\n' : '');
    ultima = n < txt.length;
  }
  el.innerHTML = html + (ultima || Math.floor(t * 2.5) % 2 ? '<span class="barrita"></span>' : '');
}

function pintar(t) {
  // A: medialuna sobre blanco
  if (ver('A', 0, E.aspas, t)) {
    const p = rebote(pr(t, .12, .62)), sal = pr(t, E.aspas - .25, E.aspas);
    poner($('lunaA'), cl(pr(t, .12, .3)), 'scale(' + Math.max(0, p) * (1 + 3 * sal * sal) + ') rotate(' + (-30 * (1 - p)) + 'deg)', 0);
  }
  // B: aspas que giran y la frase que se junta
  if (ver('B', E.aspas, E.codigo, t)) {
    const ent = sale(pr(t, E.aspas, E.aspas + .9)), zoom = pr(t, E.codigo - .45, E.codigo);
    [...document.querySelectorAll('.aspa')].forEach((a, i) => {
      const ang = i * 40 + (t - E.aspas) * 24;
      a.style.transform = 'rotateZ(' + ang + 'deg) translateX(' + (150 + 190 * (1 - ent) + 400 * zoom) + 'px) rotateX(' + (58 - 20 * ent) + 'deg) rotateY(-18deg) scale(' + (.55 + .45 * ent + .6 * zoom) + ')';
      a.style.opacity = cl(ent * 1.3);
    });
    juntar('fraseB', t, E.aspas + .45, .9, pr(t, E.codigo - .5, E.codigo));
  }
  // C: código de MoonOS de cerca, con la frase
  if (ver('C', E.codigo, E.term, t)) {
    const p = pr(t, E.codigo, E.term);
    $('codigo').style.transform = 'perspective(1400px) rotateX(' + (26 - 8 * p) + 'deg) rotateZ(' + (-7 + 3 * p) + 'deg) scale(' + (1.35 - .25 * sale(p)) + ') translateY(' + (-120 * p) + 'px)';
    poner($('codigo'), cl(pr(t, E.codigo, E.codigo + .3)), null, 3 * (1 - pr(t, E.codigo, E.codigo + .5)));
    juntar('fraseC', t, E.codigo + .25, .7, pr(t, E.term - .7, E.term));
  }
  // D: terminal que brilla en lo oscuro
  if (ver('D', E.term, E.clon, t)) {
    const p = sale(pr(t, E.term, E.term + .6));
    poner($('termD'), p, 'perspective(1400px) rotateX(' + 14 * (1 - p) + 'deg) scale(' + (.7 + .3 * p) + ')', 6 * (1 - p));
    escribir($('termD'), [], t, E.term, .05);
  }
  // D2 y D3: se descarga el código de MoonOS
  if (ver('Ec', E.clon, E.frase, t)) {
    const p = sale(pr(t, E.clon, E.clon + .35)), sale2 = pr(t, E.salida - .12, E.salida + .1);
    poner($('termE'), p, 'scale(' + (.9 + .1 * p) * (1 - .05 * Math.sin(Math.PI * sale2)) + ')', 0);
    if (t < E.salida) escribir($('termE'), [['git clone github.com/Himplacencio/mi-p-gina', .15, true]], t, E.clon, .016);
    else escribir($('termE'), [["Clonando en 'mi-p-gina'...", 0, false], ['Recibiendo objetos: 100%, listo.', .15, false],
      ['<span class="gris">Licencia:</span> GPL-3.0', .4, false], ['✓ El código de MoonOS es de todos', .65, false]], t, E.salida, .02);
  }
  // E: «Hecho en español, para jugar»
  if (ver('F', E.frase, E.tarjetas, t)) {
    aparecer('fraseE', t, E.frase + .05, .13);
    const p = pr(t, E.frase, E.tarjetas);
    $('p1').style.cssText += ';left:' + (W * .19 + 90 * Math.sin(p * 5)) + 'px;top:' + (H * .435 - (H - 1080) * .1 + 40 * Math.cos(p * 4)) + 'px;opacity:' + cl(pr(t, E.frase + .4, E.frase + .7));
    $('p2').style.cssText += ';left:' + (W * .8 - 80 * Math.sin(p * 4)) + 'px;top:' + (H * .546 + (H - 1080) * .1 - 50 * Math.cos(p * 5)) + 'px;opacity:' + cl(pr(t, E.frase + .6, E.frase + .9));
    const z = pr(t, E.tarjetas - .3, E.tarjetas);
    $('fraseE').style.transform = 'translateY(-50%) scale(' + (1 - .4 * z) + ')'; $('fraseE').style.opacity = 1 - z;
  }
  // F: tarjetas que flotan y una mano que agarra una
  if (ver('T', E.tarjetas, E.estable, t)) {
    const p = pr(t, E.tarjetas, E.estable);
    const agarra = suave(pr(t, E.tarjetas + 1.0, E.tarjetas + 1.35)), suelta = suave(pr(t, E.estable - .45, E.estable - .1));
    [...document.querySelectorAll('.tar')].forEach((c, i) => {
      const [, , , x, y, z] = TARJETAS[i];
      const ent = sale(pr(t, E.tarjetas + i * .06, E.tarjetas + .5 + i * .06));
      const elegida = i === 1 ? agarra * (1 - suelta) : 0;
      const dx = x - DERIVA * p + 30 * Math.sin(t * 1.3 + i), dy = y + 18 * Math.cos(t * 1.7 + i) + 300 * (1 - ent) - 40 * elegida;
      c.style.transform = 'translate3d(' + dx + 'px,' + dy + 'px,' + (z - 500 * (1 - ent) + 180 * elegida) + 'px) rotateY(' + (12 * Math.sin(i + p * 2)) + 'deg) rotateZ(' + ((i % 2 ? 4 : -4) * (1 - elegida)) + 'deg)';
      c.style.opacity = ent * (1 - suelta * .9);
    });
    // la mano llega a la tarjeta de la licencia
    const llega = sale(pr(t, E.tarjetas + .3, E.tarjetas + 1.0));
    const [, , , x1, y1] = TARJETAS[1];
    const mx = W / 2 + x1 - DERIVA * p + 40 + 600 * (1 - llega), my = H / 2 + y1 + 60 - 40 * agarra + 400 * (1 - llega);
    $('mano').style.left = mx + 'px'; $('mano').style.top = my + 'px';
    $('mano').style.opacity = llega * (1 - suelta); $('mano').style.transform = 'scale(' + (1 - .12 * agarra) + ')';
  }
  // G: «Camino a la versión estable 2027»
  if (ver('G', E.estable, E.app, t)) aparecer('fraseG', t, E.estable + .02, .08);
  // H: la app Actualizaciones inclinada sobre colores
  if (ver('appH', E.app, E.zoom, t)) {
    const p = sale(pr(t, E.app, E.zoom));
    $('app').style.transform = 'rotateY(' + (-28 * (1 - p)) + 'deg) rotateX(' + (12 * (1 - p)) + 'deg) rotateZ(' + (6 * (1 - p)) + 'deg) scale(' + (.85 + .2 * p) * ${VERTICAL ? 1.25 : 1} + ')';
    $('fondoH').style.transform = 'rotate(' + (t - E.app) * 25 + 'deg) scale(1.2)';
  }
  // H2: de cerca, el selector de canal
  if (ver('Z', E.zoom, E.red, t)) {
    const p = sale(pr(t, E.zoom, E.zoom + .6));
    poner($('cerca'), cl(pr(t, E.zoom, E.zoom + .2)), 'translateY(' + 60 * (1 - p) + 'px) scale(' + (1.06 - .06 * p) + ')', 0);
    poner($('tituloH'), sale(pr(t, E.zoom + .15, E.zoom + .5)), 'translateY(' + 20 * (1 - sale(pr(t, E.zoom + .15, E.zoom + .5))) + 'px)', 0);
  }
  // I: red de etiquetas que se junta y se derrite en el logo
  if (ver('red', E.red, E.logo, t)) {
    const fin = suave(pr(t, E.logo - .65, E.logo - .05));
    const pos = ETIQUETAS.map(([, x, y], i) => {
      const e = rebote(pr(t, E.red + .1 + i * .13, E.red + .5 + i * .13));
      return [W / 2 + x * (1 - fin) + 10 * Math.sin(t * 2 + i), H / 2 + 60 + y * (1 - fin) + 8 * Math.cos(t * 2.3 + i), e];
    });
    [...document.querySelectorAll('.eti')].forEach((el, i) => {
      const [x, y, e] = pos[i];
      el.style.left = x + 'px'; el.style.top = y + 'px';
      poner(el, cl(e) * (1 - fin * .7), 'translate(-50%,-50%) scale(' + Math.max(0, e) * (1 - .5 * fin) + ') skewX(' + (-14 * fin) + 'deg)', 14 * fin);
    });
    [...document.querySelectorAll('#red line')].forEach((l, i) => {
      const [a, b] = LINEAS[i], k = pr(t, E.red + .4 + i * .09, E.red + .7 + i * .09);
      l.setAttribute('x1', pos[a][0]); l.setAttribute('y1', pos[a][1]);
      l.setAttribute('x2', pos[a][0] + (pos[b][0] - pos[a][0]) * k); l.setAttribute('y2', pos[a][1] + (pos[b][1] - pos[a][1]) * k);
      l.style.opacity = k * (1 - fin);
    });
    poner($('tituloI'), sale(pr(t, E.red, E.red + .4)) * (1 - fin), 'translateY(' + 30 * (1 - sale(pr(t, E.red, E.red + .4))) + 'px)', 0);
  }
  // J: medialuna, después «MoonOS» y la página
  if (ver('J', E.logo, DUR + 1, t)) {
    const p = rebote(pr(t, E.logo, E.logo + .4)), nombre = sale(pr(t, E.logo + .45, E.logo + 1.0));
    $('marca').querySelector('.m').style.transform = 'scale(' + Math.max(0, p) + ') rotate(' + (-25 * (1 - cl(p))) + 'deg)';
    const n = $('marca').querySelector('.n');
    n.style.maxWidth = (640 * nombre) + 'px'; n.style.opacity = nombre;
    $('marca').querySelector('.m').style.marginRight = (-28 * (1 - nombre)) + 'px';
    const w = sale(pr(t, E.logo + .9, E.logo + 1.4));
    poner($('web'), w, 'translateY(' + 20 * (1 - w) + 'px)', 0);
  }
  document.body.style.filter = t > DUR - .45 ? 'brightness(' + (1 - .9 * pr(t, DUR - .45, DUR)) + ')' : '';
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
    for (const t of (args[2] || '0.5,2.0,3.2,5.0,6.9,7.9,9.0,10.6,12.6,14.3,15.3,16.3,17.6,18.6,19.5').split(',').map(Number)) {
      await pag.evaluate(t => pintar(t), t);
      await pag.screenshot({ path: path.join(SALIDA, 'boceto-' + t.toFixed(2) + '.jpg'), type: 'jpeg', quality: 85 });
    }
    await navegador.close(); return;
  }
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-i', AUDIO,
    '-map', '0:v', '-map', '1:a', '-af', 'atrim=0:' + FIN_SONIDO + ',afade=t=out:st=' + (FIN_SONIDO - .45) + ':d=0.45,apad', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-t', String(DUR), '-movflags', '+faststart', SALIDA], { stdio: ['pipe', 'inherit', 'inherit'] });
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
