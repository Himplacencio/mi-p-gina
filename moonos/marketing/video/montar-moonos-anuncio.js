// Video vertical «MoonOS, con Luna» (TikTok, 1080×1920, ~60 s), con la voz de Luna que manda el dueño.
//
// Pedido del dueño (21 de diciembre de 2026): el estilo de un anuncio de producto que mandó (narradora que se presenta,
// textos grandes con imágenes dentro de las palabras, ventanas de vidrio con un cursor, cierre en un escritorio), con
// cosas reales de MoonOS: el escritorio Noche (fondo «Cápsulas», isla y dock en gris) y Eclipse (capturas reales de la
// app en marketing/eclipse-app/). Guion y segundos: guion-moonos-anuncio.md.
//
// Uso: node montar-moonos-anuncio.js <voz.wav|mp3> <salida.mp4>
//      node montar-moonos-anuncio.js --bocetos <carpeta> [t1,t2,…]
// Los segundos de cada escena están en E: se calzan con la voz cuando llega (silencedetect o «Transcribir una voz»).
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const BOCETOS = args[0] === '--bocetos';
const [VOZ, SALIDA] = BOCETOS ? [null, args[1]] : args;
if (!SALIDA) { console.error('Uso: node montar-moonos-anuncio.js <voz> <salida.mp4>\n     node montar-moonos-anuncio.js --bocetos <carpeta> [t1,t2,…]'); process.exit(2); }
const W = 1080, H = 1920, FPS = +(process.env.FPS || 30), DUR = +(process.env.DUR || 68);
// Segundos de cada escena, medidos en la voz del 21 de diciembre (65,9 s) palabra por palabra
const E = { marca: 6.0, luna: 10.2, escritorio: 15.9, isla: 20.4, dock: 24.8, tuyo: 29.0, eclipse: 31.9, pregunta: 39.2, prepara: 43.9,
            hacerlo: 50.2, todo: 51.7, personas: 54.1, seas: 59.5, cierre: 61.5, deja: 63.8, juega: 65.1, logo: 65.9 };

const AIRO = path.join(__dirname, '../../profile/airootfs');
const MK = path.join(__dirname, '..');
const b64 = f => 'data:' + (f.endsWith('.png') ? 'image/png' : f.endsWith('.svg') ? 'image/svg+xml' : 'image/jpeg') + ';base64,' + fs.readFileSync(f).toString('base64');
const CAPS = b64(path.join(AIRO, 'usr/share/wallpapers/MoonOS-Capsulas/contents/images/2560x1440.jpg'));
const LUNA_ICONO = b64(path.join(AIRO, 'usr/share/pixmaps/moonos-luna.png'));
const ECLIPSE_ICONO = b64(path.join(AIRO, 'usr/share/pixmaps/moonos-eclipse.png'));
const ECL = [1, 2, 4, 5].map(n => b64(path.join(MK, 'eclipse-app', ['', '1-inicio', '2-respuesta', '', '4-accion', '5-hecho'][n] + '.png')));
// íconos del dock dibujados en gris, como en el estilo Noche (monocromo); Eclipse y Luna son los reales
const ICO = dibujo => 'data:image/svg+xml;base64,' + Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect x="2" y="2" width="60" height="60" rx="15" fill="#d9d9e0"/><g fill="none" stroke="#2a2a33" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">' + dibujo + '</g></svg>').toString('base64');
const DOCK = [ICO('<path d="M14 22h14l4 5h18v19H14z"/>'), ICO('<path d="M18 26h28l-3 20H21z M25 26c0-9 14-9 14 0"/>'),
  ICO('<path d="M26 42V20l16-4v22"/><circle cx="22" cy="42" r="4"/><circle cx="38" cy="38" r="4"/>'), ECLIPSE_ICONO, LUNA_ICONO,
  ICO('<path d="M18 24l8 8-8 8 M30 42h14"/>'), ICO('<circle cx="32" cy="32" r="7"/><path d="M32 14v6 M32 44v6 M14 32h6 M44 32h6 M19 19l4 4 M41 41l4 4 M45 19l-4 4 M19 45l4-4"/>')];
let nLuna = 0;
const LUNA = color => { const id = 'lu' + (++nLuna); return `<svg viewBox="0 0 100 100"><defs><mask id="${id}"><rect width="100" height="100" fill="#fff"/><circle cx="64" cy="38" r="36" fill="#000"/></mask></defs><circle cx="50" cy="50" r="40" fill="${color}" mask="url(#${id})"/></svg>`; };
const palabras = s => s.split(' ').map(w => w.startsWith('*') ? '<span class="cur">' + w.replace(/\*/g, '') + '</span>' : '<span>' + w + '</span>').join(' ');

// el escritorio Noche dibujado (1600×1000): fondo Cápsulas, barra negra con la isla al centro y el dock gris abajo
const ESCRITORIO = `<div class="esc"><div class="barra"><span>Actividades</span><div class="isla"><div class="tapa"></div><div class="tema"><b>Lo-fi para jugar</b><i>Luna Beats</i></div><div class="ondas">${'<u></u>'.repeat(5)}</div><div class="bat">🔊 70%&nbsp;&nbsp;🔋 82%</div></div><span>21:30</span></div>
  <div class="dock">${DOCK.map(d => '<img src="' + d + '">').join('')}</div></div>`;

const HTML = `<!doctype html><html><head><meta charset="utf-8"><style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: ${W}px; height: ${H}px; overflow: hidden; background: #111116; font-family: 'Inter', sans-serif; color: #f2f1f6; }
.capa { position: absolute; inset: 0; visibility: hidden; overflow: hidden; }
.fondo { position: absolute; inset: 0; background: url(${CAPS}) 50% 50% / 160% auto no-repeat #121217; }
.oscuro::after { content: ''; position: absolute; inset: 0; background: rgba(10,10,14,.55); }
.t { position: absolute; left: 70px; right: 70px; text-align: center; font-weight: 700; letter-spacing: -2.5px; line-height: 1.08; }
.t span { display: inline-block; }
.cur { font-family: 'Noto Serif Display', serif; font-style: italic; font-weight: 400; letter-spacing: -1px; }
.pastilla { display: inline-block; width: 230px; height: 104px; border-radius: 60px; vertical-align: -18px; margin: 0 8px;
  background: url(${CAPS}) 50% 50% / auto 140%; box-shadow: 0 0 0 2px rgba(255,255,255,.25), 0 10px 40px rgba(0,0,0,.5); }
.vidrio { position: absolute; border-radius: 40px; background: rgba(28,28,36,.62); backdrop-filter: blur(30px);
  box-shadow: 0 0 0 1.5px rgba(255,255,255,.14), 0 40px 120px rgba(0,0,0,.55); }
/* 1 */
#t1 { top: 760px; font-size: 104px; }
/* 2 */
#orbe { position: absolute; left: 50%; top: 700px; width: 230px; height: 230px; margin-left: -115px; border-radius: 60px;
  background: radial-gradient(circle at 50% 40%, #2a2a36, #0d0d12); box-shadow: 0 0 0 1.5px rgba(255,255,255,.15), 0 0 120px rgba(190,190,255,.25); }
#orbe svg { position: absolute; inset: 40px; }
#nombre2 { top: 990px; font-size: 120px; letter-spacing: -5px; font-weight: 800; }
#clic { top: 1160px; font-size: 64px; font-weight: 600; letter-spacing: -1px; color: #c9c8d6; line-height: 1.25; }
#clic .cambia { display: inline-block; position: relative; min-width: 300px; height: 90px; vertical-align: top; text-align: left; }
#clic .cambia i { position: absolute; left: 0; top: 0; line-height: 90px; }
/* 3 */
#tar3 { left: 80px; right: 80px; top: 660px; height: 560px; padding: 60px; }
#tar3 img { width: 120px; height: 120px; border-radius: 30px; }
#tar3 .quien { font-size: 34px; color: #a6a5b5; font-weight: 600; margin: 34px 0 14px; }
#tar3 .dice { font-size: 62px; font-weight: 700; letter-spacing: -1.5px; line-height: 1.15; min-height: 220px; }
.barrita { display: inline-block; width: 5px; height: 60px; background: #fff; vertical-align: -8px; margin-left: 4px; }
/* 4: escritorio */
#marco4 { position: absolute; left: 50%; top: 50%; width: 1600px; height: 1000px; margin: -500px 0 0 -800px; transform-origin: 50% 50%; }
.esc { position: absolute; inset: 0; border-radius: 34px; overflow: hidden; background: url(${CAPS}) 50% 50% / cover;
  box-shadow: 0 0 0 3px rgba(255,255,255,.12), 0 60px 160px rgba(0,0,0,.7); }
.barra { position: absolute; left: 0; right: 0; top: 0; height: 54px; background: rgba(8,8,10,.92); display: flex; align-items: center;
  justify-content: space-between; padding: 0 26px; font-size: 22px; color: #cfcfd8; font-weight: 600; }
.isla { position: absolute; left: 50%; top: 7px; height: 40px; width: 420px; margin-left: -210px; border-radius: 22px; background: #000;
  display: flex; align-items: center; gap: 10px; padding: 0 8px; box-shadow: 0 0 0 1px rgba(255,255,255,.1); }
.isla .tapa { width: 28px; height: 28px; border-radius: 8px; background: linear-gradient(135deg, #8c8c9a, #3a3a46); flex: none; }
.isla .tema { display: flex; flex-direction: column; line-height: 1.05; flex: 1; } .isla b { font-size: 13px; color: #fff; } .isla i { font-size: 11px; color: #9a9aa8; font-style: normal; }
.isla .ondas { display: flex; gap: 3px; align-items: center; height: 20px; } .isla .ondas u { width: 3px; background: #d8d8e2; border-radius: 2px; height: 10px; }
.isla .bat { font-size: 12px; color: #cfcfd8; white-space: nowrap; }
.dock { position: absolute; left: 50%; bottom: 22px; transform: translateX(-50%); display: flex; align-items: flex-end; gap: 14px; padding: 12px 18px;
  border-radius: 30px; background: rgba(10,10,12,.88); box-shadow: 0 0 0 1px rgba(255,255,255,.1); }
.dock img { width: 74px; height: 74px; filter: grayscale(1) brightness(.95); transform-origin: 50% 100%; }
#t4 { top: 230px; font-size: 76px; }
#flecha4 { position: absolute; width: 46px; height: 46px; }
/* 5 */
#t5 { top: 640px; font-size: 140px; line-height: 1.28; }
#t5 .pastilla { width: 260px; height: 120px; }
/* 6: Eclipse */
#t6 { top: 220px; font-size: 76px; }
#ven6 { position: absolute; left: 40px; top: 560px; width: 1000px; height: 661px; border-radius: 28px; overflow: hidden;
  box-shadow: 0 0 0 2px rgba(255,255,255,.12), 0 50px 140px rgba(0,0,0,.6); background: #111; }
#ven6 img { position: absolute; left: 0; top: 0; width: 1000px; transform-origin: 0 0; }
#etiqueta6 { position: absolute; left: 0; right: 0; margin: 0 auto; width: max-content; top: 1310px; padding: 18px 34px; border-radius: 40px; font-size: 36px; font-weight: 600;
  background: rgba(30,30,38,.85); box-shadow: 0 0 0 1.5px rgba(255,255,255,.15); white-space: nowrap; }
#etiqueta6 b { color: #7ee2a0; }
#sub6 { top: 1440px; font-size: 46px; font-weight: 600; letter-spacing: -.5px; color: #c9c8d6; }
#mano6 { position: absolute; width: 60px; height: 60px; }
/* 7 */
#t7 { top: 820px; font-size: 130px; }
#t7 svg { width: 110px; height: 110px; vertical-align: -12px; }
/* 8 */
.tar8 { position: absolute; left: 90px; right: 90px; height: 300px; display: flex; align-items: center; gap: 40px; padding: 40px 50px; }
.tar8 .ic { width: 160px; height: 160px; border-radius: 40px; flex: none; display: flex; align-items: center; justify-content: center; font-size: 90px;
  background: linear-gradient(160deg, #3a3a48, #15151c); box-shadow: inset 0 0 0 1.5px rgba(255,255,255,.12); }
.tar8 p { font-size: 50px; font-weight: 700; letter-spacing: -1px; line-height: 1.15; }
#seas { top: 760px; font-size: 100px; }
/* 9 */
#note9 { position: absolute; left: 50%; top: 640px; width: 900px; margin-left: -450px; transform-origin: 50% 100%; }
#note9 .pant { height: 560px; border-radius: 30px 30px 8px 8px; background: #0a0a0d; box-shadow: 0 0 0 10px #1d1d24, 0 0 0 12px #34343f;
  display: flex; align-items: center; justify-content: center; text-align: center; font-size: 64px; font-weight: 700; letter-spacing: -1.5px; padding: 0 60px; position: relative; }
#note9 .pant div { position: absolute; left: 40px; right: 40px; }
#note9 .base { height: 34px; margin: 12px -60px 0; border-radius: 0 0 40px 40px; background: linear-gradient(#3a3a46, #1a1a20); }
#logo9 { position: absolute; left: 50%; top: 800px; display: flex; align-items: center; gap: 26px; transform: translateX(-50%); }
#logo9 svg { width: 130px; height: 130px; } #logo9 b { font-size: 130px; font-weight: 800; letter-spacing: -5px; }
#web9 { top: 990px; font-size: 40px; font-weight: 600; color: #a6a5b5; letter-spacing: 0; }
</style></head><body>
<div class="capa" id="S1"><div class="t" id="t1">${palabras('Prendes el PC,')} <span class="pastilla"></span> ${palabras('quieres *jugar…* y terminas instalando cosas.')}</div></div>
<div class="capa" id="S2"><div id="orbe">${LUNA('#f2f1f6')}</div><div class="t" id="nombre2">MoonOS</div>
  <div class="t" id="clic">Lo que necesitas para <span class="cur">jugar</span><br>ya viene listo.</div></div>
<div class="capa" id="S3"><div class="fondo"></div><div class="vidrio" id="tar3"><img src="${LUNA_ICONO}"><div class="quien">Luna · asistente de MoonOS</div><div class="dice" id="dice3"></div></div></div>
<div class="capa" id="S4"><div class="fondo oscuro"></div><div id="marco4">${ESCRITORIO}</div><div class="t" id="t4"></div>
  <svg id="flecha4" viewBox="0 0 24 24"><path d="M4 2l15 9-7 1.5L8.5 20z" fill="#fff" stroke="#000" stroke-width="1.3" stroke-linejoin="round"/></svg></div>
<div class="capa" id="S5"><div class="t" id="t5"><span>Bonito,</span> <span class="pastilla" style="background-position:50% 10%"></span><br><span class="pastilla" style="background-position:20% 60%"></span> <span>rápido…</span><br><span class="cur">y tuyo.</span> <span class="pastilla" style="background-size:auto 260%;background-position:40% 50%"></span></div></div>
<div class="capa" id="S6"><div class="fondo oscuro"></div><div class="t" id="t6"></div>
  <div id="ven6">${ECL.map(s => '<img src="' + s + '">').join('')}</div>
  <div id="etiqueta6"><b>●</b> Sin internet: todo queda en tu PC</div><div class="t" id="sub6"></div>
  <svg id="mano6" viewBox="0 0 24 24"><path d="M4 2l15 9-7 1.5L8.5 20z" fill="#fff" stroke="#000" stroke-width="1.3" stroke-linejoin="round"/></svg></div>
<div class="capa" id="S7"><div class="t" id="t7"><span>Y</span> <span class="cur">listo.</span> <span>${LUNA('#f2f1f6')}</span></div></div>
<div class="capa" id="S8"><div class="fondo oscuro"></div>
  <div class="vidrio tar8" id="p1" style="top:420px"><div class="ic">🎮</div><p>Si juegas todas las noches…</p></div>
  <div class="vidrio tar8" id="p2" style="top:780px"><div class="ic">⌨️</div><p>Si estás aprendiendo Linux…</p></div>
  <div class="vidrio tar8" id="p3" style="top:1140px"><div class="ic">🖥️</div><p>O si solo quieres que tu PC funcione…</p></div>
  <div class="t" id="seas">${palabras('MoonOS es para *ti.*')}</div></div>
<div class="capa" id="S9"><div class="fondo oscuro"></div>
  <div id="note9"><div class="pant"><div id="d1">Es gratis, y es tuyo.</div><div id="d2">Deja de configurar.</div><div id="d3">Solo <span class="cur">juega.</span></div></div><div class="base"></div></div>
  <div id="logo9">${LUNA('#f2f1f6')}<b>MoonOS</b></div><div class="t" id="web9">moonoslinux.com · Discord</div></div>
<script>
const W = ${W}, H = ${H}, E = ${JSON.stringify(E)}, DUR = ${DUR};
const $ = id => document.getElementById(id);
const cl = x => Math.max(0, Math.min(1, x));
const pr = (t, a, b) => cl((t - a) / (b - a));
const suave = x => x * x * (3 - 2 * x);
const sale = x => 1 - Math.pow(1 - x, 3);
const rebote = x => { const c = 1.7; return x <= 0 ? 0 : 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const ver = (id, a, b, t) => { $(id).style.visibility = t >= a && t < b ? 'visible' : 'hidden'; return t >= a && t < b; };
const poner = (el, op, tr, blur) => { el.style.opacity = op; if (tr !== null) el.style.transform = tr; el.style.filter = blur ? 'blur(' + blur + 'px)' : ''; };
const sube = (el, t, t0, d) => { const p = sale(pr(t, t0, t0 + (d || .45))); poner(el, p, 'translateY(' + 40 * (1 - p) + 'px)', 10 * (1 - p)); };
const apagar = (id, t, fin) => { $(id).style.opacity = 1 - pr(t, fin - .3, fin); };
// palabra por palabra, desenfocadas al entrar (como el anuncio)
const entrar = (id, t, t0, paso) => [...$(id).children].forEach((s, i) => sube(s, t, t0 + i * paso, .4));
// texto escrito (la mitad de las tarjetas)
const escribir = (el, txt, t, t0, vel, cursor) => { const n = Math.max(0, Math.floor((t - t0) / vel));
  el.innerHTML = txt.slice(0, n) + (cursor && (n < txt.length || Math.floor(t * 2.5) % 2) ? '<span class="barrita"></span>' : ''); };
const cambiaTexto = (el, txt) => { if (el.dataset.t !== txt) { el.dataset.t = txt; el.innerHTML = txt; } };

function pintar(t) {
  // 1: «Prendes el PC, [pastilla] quieres jugar… y terminas instalando cosas.»
  if (ver('S1', 0, E.marca, t)) { entrar('t1', t, .1, .17); apagar('S1', t, E.marca); }
  // 2: la medialuna, «MoonOS» y «Lo que necesitas para jugar ya viene listo»
  if (ver('S2', E.marca, E.luna, t)) {
    const p = rebote(pr(t, E.marca, E.marca + .5));
    poner($('orbe'), cl(p * 2), 'scale(' + Math.max(0, p) + ')', 0);
    $('orbe').style.boxShadow = '0 0 0 1.5px rgba(255,255,255,.15), 0 0 ' + (80 + 60 * Math.sin(t * 3)) + 'px rgba(190,190,255,.3)';
    sube($('nombre2'), t, E.marca + .4); sube($('clic'), t, E.marca + 1.0);
    [...document.querySelectorAll('#clic .cambia i')].forEach((el, i) => {
      const a = E.marca + 1.6 + i * .75, b = a + .75, ent = sale(pr(t, a, a + .25)), sal = i < 2 ? pr(t, b - .1, b + .15) : 0;
      poner(el, t < a ? 0 : ent * (1 - sal), 'translateY(' + (30 * (1 - ent) - 30 * sal) + 'px)', 8 * (1 - ent + sal));
    });
    apagar('S2', t, E.luna);
  }
  // 3: Luna se presenta en una tarjeta de vidrio
  if (ver('S3', E.luna, E.escritorio, t)) {
    const p = sale(pr(t, E.luna, E.luna + .5));
    poner($('tar3'), p, 'translateY(' + 120 * (1 - p) + 'px) scale(' + (.94 + .06 * p) + ')', 12 * (1 - p));
    escribir($('dice3'), 'Hola, soy Luna. Vivo dentro de MoonOS, y te muestro lo que más me gusta.', t, E.luna + .5, .045, true);
    apagar('S3', t, E.escritorio);
  }
  // 4: el escritorio Noche; acercamiento a la isla y después al dock
  if (ver('S4', E.escritorio, E.tuyo, t)) {
    const ent = sale(pr(t, E.escritorio, E.escritorio + .8));
    const zi = suave(pr(t, E.isla, E.isla + .7)) * (1 - suave(pr(t, E.dock, E.dock + .5))), zd = suave(pr(t, E.dock, E.dock + .7));
    // la isla está 473 px sobre el centro del escritorio y el dock 429 px bajo él: cada acercamiento la deja en su lugar
    const s0 = .62 + .04 * ent, T0 = 60 + 260 * (1 - ent), resto = 1 - zi - zd;
    const s = s0 * resto + 2.4 * zi + 1.55 * zd, T = T0 * resto + (-200 + 473 * 2.4) * zi + (40 - 429 * 1.55) * zd;
    $('marco4').style.transform = 'translateY(' + T + 'px) perspective(2200px) rotateX(' + (24 * (1 - ent)) + 'deg) scale(' + s + ')';
    $('marco4').style.opacity = ent;
    cambiaTexto($('t4'), t < E.isla ? 'El escritorio <span class="cur">Noche</span>' : t < E.dock ? 'Arriba, <span class="cur">la isla</span>' : 'Abajo, <span class="cur">el dock</span>');
    const k = t < E.isla ? E.escritorio : t < E.dock ? E.isla : E.dock; sube($('t4'), t, k + .1);
    [...document.querySelectorAll('.isla .ondas u')].forEach((u, i) => u.style.height = (6 + 12 * Math.abs(Math.sin(t * 6 + i * 1.3))) + 'px');
    // el cursor pasa por el dock y los íconos crecen
    const iconos = [...document.querySelectorAll('.dock img')];
    const pasa = pr(t, E.dock + .8, E.tuyo - .5), cx = -1 + 7.5 * suave(pasa);
    iconos.forEach((im, i) => { const d = Math.abs(i - cx), g = t > E.dock + .6 ? Math.max(0, 1 - d / 1.6) : 0;
      im.style.transform = 'scale(' + (1 + .7 * g) + ') translateY(' + (-8 * g) + 'px)'; im.style.margin = '0 ' + (14 * g) + 'px'; });
    const vis = t > E.dock + .6 && t < E.tuyo - .3;
    $('flecha4').style.opacity = vis ? 1 : 0;
    $('flecha4').style.left = (90 + 900 * suave(pasa)) + 'px'; $('flecha4').style.top = '1040px';
    apagar('S4', t, E.tuyo);
  }
  // 5: «Bonito, rápido… y tuyo.»
  if (ver('S5', E.tuyo, E.eclipse, t)) {
    [...$('t5').children].filter(c => c.tagName !== 'BR').forEach((s, i) => { const p = rebote(pr(t, E.tuyo + .1 + i * .45, E.tuyo + .55 + i * .45));
      poner(s, cl(p * 2), 'scale(' + Math.max(0, p) + ')', 0); });
    apagar('S5', t, E.eclipse);
  }
  // 6: Eclipse, con las capturas reales y un cursor
  if (ver('S6', E.eclipse, E.todo, t)) {
    cambiaTexto($('t6'), t < E.pregunta ? 'Mi favorita: <span class="cur">Eclipse</span>' : t < E.prepara ? '«Mi juego va lento»' : '«Prepara todo para jugar»');
    sube($('t6'), t, (t < E.pregunta ? E.eclipse : t < E.prepara ? E.pregunta : E.prepara) + .05);
    const ent = sale(pr(t, E.eclipse + .2, E.eclipse + .9));
    poner($('ven6'), ent, 'translateY(' + 160 * (1 - ent) + 'px) perspective(2000px) rotateX(' + (16 * (1 - ent)) + 'deg)', 0);
    // qué captura se ve: inicio → respuesta → acción → hecho
    const cual = t < E.pregunta + 1.2 ? 0 : t < E.prepara + .6 ? 1 : t < E.hacerlo + .5 ? 2 : 3;
    [...$('ven6').children].forEach((im, i) => im.style.opacity = i === cual ? 1 : 0);
    // acercamiento a la parte que importa
    const zoom = t > E.pregunta + 1.2 && t < E.prepara ? suave(pr(t, E.pregunta + 1.3, E.pregunta + 2.2)) : t > E.prepara + .6 ? suave(pr(t, E.prepara + .7, E.prepara + 1.5)) : 0;
    const [zs, zx, zy] = t < E.prepara ? [1.85, -673, -150] : [2.0, -720, -180];
    // mientras Luna presenta Eclipse, un acercamiento lento a «¿En qué te ayudo?» y a las sugerencias (para que no quede quieta)
    const lento = t < E.pregunta + 1.2 ? suave(pr(t, E.eclipse + .8, E.pregunta)) : 0;
    [...$('ven6').children].forEach(im => im.style.transform = 'translate(' + (zx * zoom - 380 * lento) + 'px,' + (zy * zoom - 230 * lento) + 'px) scale(' + (1 + (zs - 1) * zoom + .7 * lento) + ')');
    // el cursor toca el botón (en la pantalla, sobre la ventana)
    const objetivo = t < E.prepara ? [40 + 400 * 1.7 - 380, 560 + 318 * 1.7 - 230] : [200, 920];
    const clic = t < E.prepara ? E.pregunta + .9 : E.hacerlo + .3, llega = sale(pr(t, clic - .8, clic - .1));
    const m = $('mano6'), vis = (t > E.pregunta && t < E.pregunta + 1.4) || (t > E.hacerlo - .6 && t < E.hacerlo + .8);
    m.style.opacity = vis ? 1 : 0; m.style.left = (objetivo[0] + 260 * (1 - llega)) + 'px'; m.style.top = (objetivo[1] + 300 * (1 - llega)) + 'px';
    m.style.transform = 'scale(' + (1 - .15 * Math.sin(Math.PI * pr(t, clic - .1, clic + .15))) + ')';
    sube($('etiqueta6'), t, E.eclipse + 1.0);
    cambiaTexto($('sub6'), t < E.pregunta ? 'La IA de MoonOS, en tu PC' : t < E.prepara ? 'Te explica qué hacer, paso a paso' : t < E.hacerlo ? 'Te abre Steam, Discord y el modo juego' : 'Tú solo le das a <span class="cur">«Hacerlo»</span>');
    sube($('sub6'), t, (t < E.pregunta ? E.eclipse + 1.3 : t < E.prepara ? E.pregunta + 1.6 : t < E.hacerlo ? E.prepara + 1.2 : E.hacerlo) + .05);
    apagar('S6', t, E.todo);
  }
  // 7: «Y listo.»
  if (ver('S7', E.todo, E.personas, t)) { [...$('t7').children].forEach((s, i) => { const p = rebote(pr(t, E.todo + i * .12, E.todo + .4 + i * .12));
    poner(s, cl(p * 2), 'scale(' + Math.max(0, p) + ')', 0); }); apagar('S7', t, E.personas); }
  // 8: tres tipos de personas y «MoonOS es para ti»
  if (ver('S8', E.personas, E.cierre, t)) {
    const paso = (E.seas - E.personas) / 3, fuera = pr(t, E.seas - .3, E.seas);
    ['p1', 'p2', 'p3'].forEach((id, i) => { const p = sale(pr(t, E.personas + i * paso, E.personas + i * paso + .5));
      poner($(id), p * (1 - fuera), 'translateX(' + (i % 2 ? -1 : 1) * 160 * (1 - p) + 'px)', 10 * (1 - p) + 10 * fuera); });
    if (t >= E.seas) entrar('seas', t, E.seas + .05, .12); else [...$('seas').children].forEach(s => s.style.opacity = 0);
    apagar('S8', t, E.cierre);
  }
  // 9: la notebook y el cierre
  if (ver('S9', E.cierre, DUR + 1, t)) {
    const ent = sale(pr(t, E.cierre, E.cierre + .7)), sal = suave(pr(t, E.logo - .3, E.logo + .3));
    poner($('note9'), ent * (1 - sal), 'translateY(' + 120 * (1 - ent) + 'px) scale(' + (1 - .3 * sal) + ')', 10 * sal);
    [['d1', E.cierre + .4, E.deja], ['d2', E.deja, E.juega], ['d3', E.juega, E.logo + 1]].forEach(([id, a, b]) => {
      const p = sale(pr(t, a, a + .35)), q = pr(t, b - .15, b); poner($(id), t < a ? 0 : p * (1 - q), 'translateY(' + 20 * (1 - p) + 'px)', 8 * (1 - p) + 8 * q); });
    const l = rebote(pr(t, E.logo + .1, E.logo + .6)); poner($('logo9'), cl(l * 2), 'translateX(-50%) scale(' + Math.max(0, l) + ')', 0);
    sube($('web9'), t, E.logo + .6);
  }
  document.body.style.filter = t > DUR - .4 ? 'brightness(' + (1 - pr(t, DUR - .4, DUR)) + ')' : '';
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
    for (const t of (args[2] || '3,8,13,18,22.5,27.5,30.5,35,41.5,47,50.8,52.5,58,60.5,62.5,64.5,67.5').split(',').map(Number)) {
      await pag.evaluate(t => pintar(t), t);
      await pag.screenshot({ path: path.join(SALIDA, 'boceto-' + t.toFixed(2).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 85 });
    }
    await navegador.close(); return;
  }
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-i', VOZ,
    '-map', '0:v', '-map', '1:a', '-af', 'apad', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-t', String(DUR), '-movflags', '+faststart', SALIDA], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = Math.round(DUR * FPS);
  for (let i = 0; i < total; i++) {
    await pag.evaluate(t => pintar(t), i / FPS);
    const cuadro = await pag.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(cuadro)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await navegador.close();
  console.log('Listo:', SALIDA);
})();
