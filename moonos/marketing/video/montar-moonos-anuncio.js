// Video vertical «MoonOS, con Luna» (TikTok, 1080×1920, 68 s), con la voz de Luna que manda el dueño.
//
// Versión 2 (21 de diciembre de 2026). El dueño pidió copiar TAL CUAL el estilo del anuncio que mandó, mirando
// cuadro por cuadro: colores, ventanas de vidrio transparentes, cámara que entra y sale, barridos con
// desenfoque, textos que aparecen desenfocados palabra por palabra, una «isla» negra arriba que se agranda,
// un cursor que hace clic, palabras con una imagen en forma de pastilla al lado. Y que no se parezca a sus
// otros videos en blanco y negro. Lo que se ve es de MoonOS: Luna, el escritorio Noche (fondo Cápsulas,
// isla y dock grises) y Eclipse con sus textos reales (los de marketing/eclipse-app/).
//
// Los fondos de colores (atardecer, pradera, nubes, montaña, pieza) están pintados aquí con degradados. Si se pasa
// una carpeta con fotos (atardecer.jpg, pradera.jpg, nubes.jpg, montana.jpg, pieza.jpg), se usan esas.
// El audio: la voz + el fondo del anuncio sin su voz (armar-fondo-anuncio.py).
//
// Uso: node montar-moonos-anuncio.js <voz.wav> <fondo.wav> <salida.mp4> [carpeta-fotos]
//      node montar-moonos-anuncio.js --bocetos <carpeta> [t1,t2,…] [carpeta-fotos]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const BOCETOS = args[0] === '--bocetos';
const [VOZ, FONDO, SALIDA, FOTOS] = BOCETOS ? [null, null, args[1], args[3]] : args;
if (!SALIDA) { console.error('Uso: node montar-moonos-anuncio.js <voz> <fondo> <salida.mp4> [fotos]\n     node montar-moonos-anuncio.js --bocetos <carpeta> [t1,t2,…] [fotos]'); process.exit(2); }
const W = 1080, H = 1920, FPS = +(process.env.FPS || 30), DUR = 68;
// Segundos medidos en la voz (21 de diciembre, 65,9 s), palabra por palabra
const E = {
  pastilla: 1.3, instalando: 1.9, barrido: 3.9, pasado: 5.0, marca: 5.9, necesitas: 7.4, listo: 8.5,
  luna: 10.1, enviar: 14.8, escritorio: 15.8, noche: 17.6, isla: 20.3, musica: 22.1, volumen: 23.0, bateria: 24.0,
  dock: 24.7, pasa: 26.4, crece: 28.2, tuyo: 28.9, rapido: 30.1, ytuyo: 31.0, eclipse: 31.8, ventana: 34.9,
  pregunta: 39.2, clic1: 40.1, prepara: 43.9, hacerlo: 50.2, clic2: 50.5, listoY: 51.6, noches: 54.0, linux: 55.9,
  funcione: 57.8, parati: 59.6, gratis: 61.4, deja: 63.8, juega: 65.1, logo: 66.0
};

const AIRO = path.join(__dirname, '../../profile/airootfs');
const b64 = f => 'data:' + (f.endsWith('.png') ? 'image/png' : 'image/jpeg') + ';base64,' + fs.readFileSync(f).toString('base64');
const CAPS = b64(path.join(AIRO, 'usr/share/wallpapers/MoonOS-Capsulas/contents/images/2560x1440.jpg'));
const LUNA_ICONO = b64(path.join(AIRO, 'usr/share/pixmaps/moonos-luna.png'));
const ECLIPSE_ICONO = b64(path.join(AIRO, 'usr/share/pixmaps/moonos-eclipse.png'));
let nLuna = 0;
const LUNA = color => { const id = 'lu' + (++nLuna); return `<svg viewBox="0 0 100 100"><defs><mask id="${id}"><rect width="100" height="100" fill="#fff"/><circle cx="64" cy="38" r="36" fill="#000"/></mask></defs><circle cx="50" cy="50" r="40" fill="${color}" mask="url(#${id})"/></svg>`; };
const CURSOR = id => `<svg class="cursor" id="${id}" viewBox="0 0 24 24"><path d="M4 2l15 9-7 1.5L8.5 20z" fill="#111" stroke="#fff" stroke-width="1.4" stroke-linejoin="round"/></svg>`;
const pal = s => s.split(' ').map(w => '<span' + (w.startsWith('*') ? ' class="cur"' : '') + '>' + w.replace(/\*/g, '') + '</span>').join(' ');

// --- fondos de colores: foto si la hay, si no, pintados con degradados ---
const foto = n => FOTOS && fs.existsSync(path.join(FOTOS, n + '.jpg')) ? `<div class="fotofondo" style="background-image:url(${b64(path.join(FOTOS, n + '.jpg'))})"></div>` : '';
const nubes = (n, colores, semilla) => { let s = semilla, r = () => (s = (s * 9301 + 49297) % 233280) / 233280, h = '';
  for (let i = 0; i < n; i++) { const w = 300 + r() * 700, c = colores[Math.floor(r() * colores.length)];
    h += `<i class="nube" style="left:${-200 + r() * 1300}px;top:${r() * 1500}px;width:${w}px;height:${w * (.45 + r() * .3)}px;background:${c};filter:blur(${30 + r() * 50}px);opacity:${.5 + r() * .5}" data-v="${.3 + r()}"></i>`; } return h; };
const PINTURA = {
  atardecer: () => foto('atardecer') || `<div class="pint" style="background:linear-gradient(180deg,#24173a 0%,#6d3157 26%,#d5705d 48%,#f5a873 62%,#fbd6a2 70%,#f0a26e 76%,#5e2f3d 100%)">
    <i style="left:340px;top:1180px;width:420px;height:420px;border-radius:50%;background:radial-gradient(#fff6d8,#ffc47e 40%,transparent 70%);filter:blur(10px)"></i>
    ${nubes(9, ['#ffb48a', '#f58c86', '#ffd9b0', '#b55c7c'], 7)}
    <svg viewBox="0 0 1080 1920" style="position:absolute;inset:0;width:100%;height:100%"><defs><filter id="bA"><feGaussianBlur stdDeviation="6"/></filter></defs>
      <path d="M0 1380 C200 1290 330 1330 470 1260 S800 1300 1080 1230 V1920 H0z" fill="#8c4552" filter="url(#bA)" opacity=".8"/>
      <path d="M0 1500 C220 1420 420 1470 640 1400 S960 1440 1080 1400 V1920 H0z" fill="#5a2a3c" filter="url(#bA)"/>
      <path d="M0 1650 C300 1580 600 1640 1080 1560 V1920 H0z" fill="#3a1b2a"/></svg>
    ${Array.from({ length: 26 }, (_, i) => `<i class="petalo" style="left:${(i * 137) % 1080}px;top:${1500 + (i * 53) % 400}px;width:${10 + (i % 5) * 7}px;height:${10 + (i % 5) * 7}px;filter:blur(${(i % 4) * 2}px)"></i>`).join('')}</div>`,
  pradera: () => foto('pradera') || `<div class="pint" style="background:linear-gradient(180deg,#7fb6ef 0%,#b9dcfa 30%,#eef7ff 52%,#dff0d4 60%)">
    ${nubes(11, ['#ffffff', '#f4f8ff', '#e3eefc'], 3)}
    <svg viewBox="0 0 1080 1920" style="position:absolute;inset:0;width:100%;height:100%"><defs><filter id="bP"><feGaussianBlur stdDeviation="5"/></filter></defs>
      <path d="M0 1050 L160 930 L300 1010 L470 880 L620 990 L790 900 L1080 1020 V1300 H0z" fill="#9fb4c8" filter="url(#bP)" opacity=".8"/>
      <path d="M0 1180 C250 1080 480 1150 700 1090 S980 1120 1080 1100 V1920 H0z" fill="#7fae5c" filter="url(#bP)"/>
      <path d="M0 1330 C260 1250 560 1320 820 1260 S1000 1280 1080 1270 V1920 H0z" fill="#5f9a43"/>
      <path d="M0 1520 C300 1450 700 1520 1080 1460 V1920 H0z" fill="#3f7d2f"/>
      <ellipse cx="820" cy="1290" rx="120" ry="60" fill="#a7a59c" filter="url(#bP)"/><ellipse cx="180" cy="1420" rx="150" ry="70" fill="#9b998f" filter="url(#bP)"/></svg>
    ${Array.from({ length: 60 }, (_, i) => `<i class="flor" style="left:${(i * 173) % 1080}px;top:${1350 + (i * 71) % 560}px;width:${8 + (i % 6) * 6}px;height:${8 + (i % 6) * 6}px;background:${i % 3 ? '#fff' : '#ff8a5c'};filter:blur(${(i % 5) * 1.5}px)"></i>`).join('')}</div>`,
  nubes: () => foto('nubes') || `<div class="pint" style="background:linear-gradient(170deg,#18205a 0%,#3e3f8f 30%,#8a6cb4 58%,#e3a1bf 80%,#f8c9c0 100%)">
    ${nubes(16, ['#ffffff', '#f3d6ec', '#c9b6ee', '#ffd8d0', '#9b8bd6'], 11)}</div>`,
  montana: () => foto('montana') || `<div class="pint" style="background:linear-gradient(180deg,#6f74b6 0%,#b49ac9 35%,#efc0c4 55%,#c99ab8 62%,#6e4f86 100%)">
    ${nubes(7, ['#ffffff', '#f6d6e0', '#d9c4ee'], 5)}
    <svg viewBox="0 0 1080 1920" style="position:absolute;inset:0;width:100%;height:100%"><defs><linearGradient id="gM" x1="0" x2="1"><stop offset="0" stop-color="#ffb489"/><stop offset=".55" stop-color="#e88a7a"/><stop offset="1" stop-color="#7b5c8e"/></linearGradient><filter id="bM"><feGaussianBlur stdDeviation="4"/></filter></defs>
      <path d="M-50 1300 C120 1200 250 820 470 760 C640 720 760 1000 900 1120 C980 1190 1050 1230 1130 1260 V1920 H-50z" fill="url(#gM)" filter="url(#bM)"/>
      <path d="M0 1380 C300 1330 700 1390 1080 1340 V1920 H0z" fill="#8c6aa6" filter="url(#bM)"/>
      <path d="M0 1500 C350 1460 700 1520 1080 1470 V1920 H0z" fill="#5e4880"/></svg>
    ${Array.from({ length: 50 }, (_, i) => `<i class="flor" style="left:${(i * 191) % 1080}px;top:${1480 + (i * 67) % 440}px;width:${6 + (i % 5) * 5}px;height:${6 + (i % 5) * 5}px;background:${i % 2 ? '#c9a0e8' : '#ffd0e4'};filter:blur(${(i % 4) * 1.5}px)"></i>`).join('')}</div>`,
  pieza: () => foto('pieza') || `<div class="pint" style="background:linear-gradient(160deg,#7a3a1f 0%,#c4632f 35%,#e98c45 60%,#a24c26 100%)">
    <i class="rayo" style="left:-300px;top:200px"></i><i class="rayo" style="left:150px;top:-100px;width:260px"></i><i class="rayo" style="left:620px;top:-300px;width:180px"></i>
    <i style="left:0;right:0;top:1330px;height:600px;background:linear-gradient(#5a2c17,#2b140b)"></i>
    <i style="left:0;right:0;top:1318px;height:24px;background:linear-gradient(#b0653a,#6a341b)"></i>
    <i style="left:760px;top:900px;width:420px;height:900px;border-radius:200px 200px 40px 40px;background:#1a0e09;filter:blur(3px)"></i>
    <i style="left:120px;top:1210px;width:110px;height:110px;border-radius:0 0 40px 40px;background:linear-gradient(90deg,#2a160c,#4a2a16);box-shadow:inset 0 10px 0 #3b1d0c"></i></div>`,
};

// el escritorio Noche (1600×1000): fondo Cápsulas, barra negra con la isla y el dock gris
const ICO = d => 'data:image/svg+xml;base64,' + Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect x="2" y="2" width="60" height="60" rx="15" fill="#d9d9e0"/><g fill="none" stroke="#2a2a33" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">' + d + '</g></svg>').toString('base64');
const DOCK = [ICO('<path d="M14 22h14l4 5h18v19H14z"/>'), ICO('<path d="M18 26h28l-3 20H21z M25 26c0-9 14-9 14 0"/>'),
  ICO('<path d="M26 42V20l16-4v22"/><circle cx="22" cy="42" r="4"/><circle cx="38" cy="38" r="4"/>'), ECLIPSE_ICONO, LUNA_ICONO,
  ICO('<path d="M18 24l8 8-8 8 M30 42h14"/>'), ICO('<circle cx="32" cy="32" r="7"/><path d="M32 14v6 M32 44v6 M14 32h6 M44 32h6 M19 19l4 4 M41 41l4 4 M45 19l-4 4 M19 45l4-4"/>')];
const ESCRITORIO = `<div class="esc"><div class="barra"><span>Actividades</span><div class="islita"><div class="tapa"></div><b>Lo-fi para jugar</b><div class="ondas">${'<u></u>'.repeat(5)}</div></div><span>21:30</span></div>
  <div class="dockito">${DOCK.map(d => '<img src="' + d + '">').join('')}</div></div>`;

// Eclipse en vidrio, con los textos reales de la app
const ECLIPSE = `<div class="ecl vidrio">
  <div class="eclCab"><img src="${ECLIPSE_ICONO}"><b>Eclipse</b><span class="sinred"><i></i>Sin internet</span></div>
  <div class="eclInicio" id="eclInicio"><div class="anillo"></div><h2>Hola. ¿En qué te ayudo?</h2><p>Pregúntame lo que quieras, pídeme que haga algo en el PC o adjunta un archivo para que lo lea.</p>
    <div class="chips"><span id="chipLento">Mi juego va lento</span><span>Juegos con amigos</span><span>¿Qué es Proton?</span><span>Prepara todo para jugar</span></div></div>
  <div class="eclChat" id="eclChat"><div id="eclRollo">
    <div class="burbuja" id="b1">Mi juego va lento en MoonOS, ¿qué puedo hacer?</div>
    <div class="resp" id="r1"><p>Si tu juego va lento, prueba esto en orden:</p><ol>
      <li><b>Activa MoonOS Turbo</b> desde el menú: sube el rendimiento del procesador mientras juegas.</li>
      <li><b>Revisa los FPS con MangoHud:</b> así sabes si el problema es la tarjeta de video o el procesador.</li>
      <li><b>Baja la calidad gráfica</b> del juego, sobre todo las sombras y el antialiasing.</li>
      <li>Si es un juego de Windows en Steam, prueba <b>otra versión de Proton</b>.</li></ol></div>
    <div class="burbuja" id="b2">Prepara todo para jugar: abre Steam y Discord</div>
    <div class="resp" id="r2"><p>Listo, preparo todo para que juegues.</p>
      <div class="accion" id="accion"><b>Eclipse quiere hacer esto en tu PC:</b><p>› Abre Steam</p><p>› Abre Discord</p><p>› Activa el modo juego</p>
        <div class="botones"><span class="hacer" id="hacer">Hacerlo</span><span>No, gracias</span></div></div>
      <div id="hecho"><p>· Abro Steam.</p><p>· Abro Discord.</p><p>· Modo juego activado.</p></div></div>
  </div></div>
  <div class="eclEscribir">Escríbele a Eclipse…<i></i></div></div>`;

// teclas de la escena del logo (el original muestra un teclado; aquí, lo que MoonOS ya trae para jugar)
const TECLAS = ['Steam', 'Lutris', 'MangoHud', 'GameMode', 'Gamescope', 'Drivers', 'Proton', 'Discord'];

const HTML = `<!doctype html><html><head><meta charset="utf-8"><style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: ${W}px; height: ${H}px; overflow: hidden; background: #000; font-family: 'Inter', sans-serif; color: #fff; }
.capa { position: absolute; inset: 0; visibility: hidden; overflow: hidden; }
.cam { position: absolute; inset: 0; transform-origin: 50% 50%; }
.pint, .fotofondo { position: absolute; inset: -60px; } .fotofondo { background: center / cover; }
.pint i { position: absolute; display: block; }
.nube { border-radius: 50%; } .petalo { border-radius: 60% 10%; background: #ffc2c6; opacity: .8; } .flor { border-radius: 50%; }
.rayo { width: 340px; height: 2600px; background: linear-gradient(90deg, transparent, rgba(255,214,150,.55), transparent); transform: rotate(32deg); filter: blur(18px); }
.cur { font-family: 'Noto Serif Display', serif; font-style: italic; font-weight: 500; letter-spacing: -.5px; }
.t { position: absolute; left: 60px; right: 60px; text-align: center; font-weight: 600; letter-spacing: -1.5px; line-height: 1.12; }
.t span { display: inline-block; }
.vidrio { background: linear-gradient(140deg, rgba(255,255,255,.34), rgba(255,255,255,.10) 45%, rgba(255,255,255,.18));
  backdrop-filter: blur(26px) saturate(1.5); -webkit-backdrop-filter: blur(26px) saturate(1.5);
  box-shadow: inset 0 0 0 1.5px rgba(255,255,255,.45), inset 0 2px 1px rgba(255,255,255,.7), 0 40px 100px rgba(30,10,40,.28); }
.vidrioOsc { background: linear-gradient(140deg, rgba(30,30,40,.55), rgba(20,20,28,.35)); backdrop-filter: blur(26px) saturate(1.4);
  box-shadow: inset 0 0 0 1.5px rgba(255,255,255,.22), inset 0 2px 1px rgba(255,255,255,.3), 0 40px 100px rgba(0,0,0,.35); }
.cursor { position: absolute; width: 56px; height: 56px; z-index: 20; filter: drop-shadow(0 4px 8px rgba(0,0,0,.35)); }
.barrita { display: inline-block; width: 3px; height: 1em; background: currentColor; vertical-align: -3px; margin-left: 3px; }
.grano { position: absolute; inset: 0; pointer-events: none; z-index: 50; opacity: .06; mix-blend-mode: overlay;
  background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>"); }
.isla { position: absolute; left: 50%; top: 40px; height: 74px; border-radius: 40px; background: #000; transform: translateX(-50%); z-index: 30;
  display: flex; align-items: center; gap: 16px; padding: 0 22px; overflow: hidden; white-space: nowrap; box-shadow: 0 10px 40px rgba(0,0,0,.35); }
.isla img { width: 44px; height: 44px; border-radius: 12px; } .isla b { font-size: 28px; font-weight: 600; }
.isla .ondas2 { display: flex; gap: 4px; margin-left: auto; align-items: center; } .isla .ondas2 u { width: 5px; border-radius: 3px; background: #fff; height: 14px; }
/* A */
#tA { top: 900px; font-size: 52px; font-weight: 600; }
#pastA { display: inline-block; width: 150px; height: 66px; border-radius: 40px; vertical-align: -14px; margin: 0 6px; position: relative; overflow: hidden;
  background: linear-gradient(180deg, rgba(255,255,255,.22), rgba(255,255,255,.04)); box-shadow: inset 0 0 0 2px rgba(255,255,255,.6), 0 0 30px rgba(255,255,255,.12); }
#pastA::after { content: ''; position: absolute; top: 0; bottom: 0; width: 60px; left: var(--brillo, -80px); background: linear-gradient(90deg, transparent, rgba(255,255,255,.9), transparent); transform: skewX(-20deg); }
#ventA { position: absolute; overflow: hidden; z-index: 5; }
#ventA .pint { inset: -80px; }
#instal { position: absolute; left: 60px; right: 60px; top: 420px; height: 980px; border-radius: 44px; padding: 60px 54px; }
#instal .nav { display: flex; gap: 26px; font-size: 22px; opacity: .85; margin-bottom: 70px; } #instal .nav b { margin-right: auto; }
#instal h1 { font-family: 'Noto Serif Display', serif; font-weight: 400; font-size: 92px; line-height: 1; letter-spacing: -2px; margin-bottom: 50px; }
#instal .fila { display: flex; justify-content: space-between; font-size: 34px; font-weight: 500; margin: 26px 0 10px; }
#instal .barraP { height: 10px; border-radius: 10px; background: rgba(255,255,255,.25); overflow: hidden; } #instal .barraP i { display: block; height: 100%; background: #fff; border-radius: 10px; }
#instal .tiempos { position: absolute; left: 54px; right: 54px; bottom: 50px; display: flex; justify-content: space-between; align-items: flex-end; }
#instal .tiempos div { font-size: 26px; opacity: .85; } #instal .tiempos b { display: block; font-size: 76px; font-weight: 400; letter-spacing: -2px; }
#busca { position: absolute; left: 1180px; top: 700px; width: 900px; height: 520px; border-radius: 44px; background: rgba(255,255,255,.96); color: #222; padding: 50px; font-size: 44px; }
#busca .mas { position: absolute; left: 50px; bottom: 40px; font-size: 50px; color: #333; } #busca .ir { position: absolute; right: 40px; bottom: 40px; width: 60px; height: 60px; border-radius: 16px; background: #111; }
#tituloBusca { position: absolute; left: 1180px; top: 560px; width: 900px; text-align: center; font-size: 58px; font-weight: 500; opacity: .85; }
#blancoA { position: absolute; inset: 0; background: #f4f3f1; }
#tPasado { top: 900px; font-size: 64px; color: #111; font-weight: 600; }
#teclado { position: absolute; left: 50%; top: 50%; width: 130px; height: 430px; margin: -215px 0 0 -65px; border-radius: 18px; background: linear-gradient(90deg, #3c3a37, #6b675f);
  box-shadow: 10px 16px 30px rgba(0,0,0,.35); display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; padding: 12px; }
#teclado i { display: block; border-radius: 4px; background: linear-gradient(#d9d2c4, #a9a092); box-shadow: 0 2px 0 #5b564e; }
/* B */
#icB { position: absolute; left: 50%; top: 50%; width: 210px; height: 210px; margin: -105px 0 0 -105px; border-radius: 52px; z-index: 3;
  background: linear-gradient(160deg, #26242e, #0b0b10); box-shadow: inset 0 0 0 1.5px rgba(255,255,255,.12), 0 20px 60px rgba(0,0,0,.6); }
#icB svg { position: absolute; inset: 42px; } #icB .fn { position: absolute; left: 22px; bottom: 16px; font-size: 22px; color: #8f87ff; font-weight: 700; }
#bordeB { position: absolute; inset: -3px; border-radius: 55px; z-index: -1; filter: blur(6px); }
#nomB { position: absolute; left: 50%; top: 50%; margin-top: -50px; font-size: 92px; font-weight: 700; letter-spacing: -3px; overflow: hidden; white-space: nowrap; }
#tB { position: absolute; left: 50%; top: 50%; font-size: 60px; font-weight: 600; line-height: 1.08; letter-spacing: -1.5px; white-space: nowrap; }
.tecla { position: absolute; width: 210px; height: 210px; border-radius: 48px; background: linear-gradient(160deg, #1b1a22, #0c0c10);
  box-shadow: inset 0 0 0 1.5px rgba(255,255,255,.08); font-size: 30px; color: #9d9bb0; padding: 22px; font-weight: 600; }
#brilloB { position: absolute; width: 700px; height: 700px; border-radius: 50%; background: radial-gradient(rgba(140,110,255,.55), transparent 65%); filter: blur(30px); }
#arcoiris { position: absolute; left: 50%; top: -260px; width: 900px; height: 520px; margin-left: -450px; border-radius: 50%; z-index: 40;
  background: conic-gradient(from 90deg, #ff6b6b, #ffd36b, #6bffb5, #6bc6ff, #a26bff, #ff6bd6, #ff6b6b); filter: blur(60px); }
#flash { position: absolute; inset: 0; background: #fff; z-index: 45; pointer-events: none; }
/* C */
#panelC { position: absolute; left: 50px; right: 50px; top: 330px; height: 1180px; border-radius: 50px; padding: 50px; color: #1e2a1a; }
#panelC .cab { font-size: 26px; color: rgba(20,30,20,.7); border-bottom: 1.5px solid rgba(255,255,255,.5); padding-bottom: 20px; margin-bottom: 30px; }
#panelC .titulo { font-size: 46px; font-weight: 600; border-bottom: 1.5px solid rgba(255,255,255,.5); padding-bottom: 26px; margin-bottom: 40px; min-height: 84px; }
#panelC .cuerpo { font-size: 46px; line-height: 1.35; font-weight: 500; min-height: 380px; }
#chipsC { display: flex; flex-wrap: wrap; gap: 18px; margin-top: 40px; }
#chipsC span { padding: 16px 30px; border-radius: 40px; font-size: 30px; font-weight: 600; color: #fff; background: #151515; box-shadow: 0 0 0 3px var(--c), 0 0 24px var(--c); }
#panelC .masC { position: absolute; left: 50px; bottom: 50px; width: 64px; height: 64px; border-radius: 50%; background: #1c1c1c; color: #fff; font-size: 44px; text-align: center; line-height: 60px; }
#enviar { position: absolute; right: 50px; bottom: 46px; display: flex; border-radius: 40px; background: #151515; color: #fff; font-size: 34px; font-weight: 600; overflow: hidden; }
#enviar span { padding: 18px 34px; } #enviar i { padding: 18px 20px; border-left: 1.5px solid #444; font-style: normal; }
#enviado { position: absolute; left: 50%; top: 940px; transform: translateX(-50%); font-size: 32px; font-weight: 600; color: #1d2b16; display: flex; align-items: center; gap: 12px;
  padding: 16px 30px; border-radius: 40px; background: rgba(255,255,255,.55); backdrop-filter: blur(14px); white-space: nowrap; }
#enviado b { width: 36px; height: 36px; border-radius: 50%; background: #1d2b16; color: #fff; font-size: 22px; display: flex; align-items: center; justify-content: center; }
/* D */
#lap { position: absolute; left: 50%; top: 1310px; width: 860px; margin-left: -430px; transform-origin: 50% 100%; }
#lap .pant { position: relative; height: 560px; border-radius: 26px 26px 6px 6px; background: #050505; padding: 14px; box-shadow: 0 0 0 3px #2a2a2e, 0 30px 80px rgba(0,0,0,.4); transform-origin: 50% 100%; transform: translateY(-574px); }
#lap .pant .dentro { position: absolute; inset: 14px; border-radius: 14px; overflow: hidden; background: #000; }
#lap .base { position: absolute; left: -60px; right: -60px; top: -14px; height: 22px; border-radius: 0 0 30px 30px; background: linear-gradient(#cfcfd4, #7c7c84); }
.esc { position: absolute; left: 0; top: 0; width: 1600px; height: 1000px; transform-origin: 0 0; background: url(${CAPS}) 50% 50% / cover; }
.barra { position: absolute; left: 0; right: 0; top: 0; height: 54px; background: rgba(8,8,10,.92); display: flex; align-items: center; justify-content: space-between; padding: 0 26px; font-size: 22px; color: #cfcfd8; font-weight: 600; }
.islita { position: absolute; left: 50%; top: 7px; height: 40px; width: 300px; margin-left: -150px; border-radius: 22px; background: #000; display: flex; align-items: center; gap: 10px; padding: 0 8px; font-size: 14px; }
.islita .tapa { width: 28px; height: 28px; border-radius: 8px; background: linear-gradient(135deg, #8c8c9a, #3a3a46); }
.ondas { display: flex; gap: 3px; margin-left: auto; align-items: center; } .ondas u { width: 3px; background: #d8d8e2; border-radius: 2px; height: 10px; }
.dockito { position: absolute; left: 50%; bottom: 22px; transform: translateX(-50%); display: flex; gap: 14px; padding: 12px 18px; border-radius: 30px; background: rgba(10,10,12,.88); }
.dockito img { width: 74px; height: 74px; filter: grayscale(1); }
#tNoche { position: absolute; left: 0; right: 0; top: 170px; text-align: center; font-size: 130px; font-weight: 700; letter-spacing: -4px; color: #fff; text-shadow: 0 10px 60px rgba(0,0,0,.6); }
#blancoD { position: absolute; inset: 0; background: #f6f5f3; }
#manchaD { position: absolute; left: 50%; top: 1150px; width: 900px; height: 330px; margin-left: -450px; border-radius: 50%;
  background: linear-gradient(90deg, #7d8cff, #d57bff, #ff9bd2, #ffd0a8); filter: blur(70px); opacity: .8; }
#islaGrande { position: absolute; left: 50%; top: 260px; border-radius: 60px; background: #000; transform: translateX(-50%); overflow: hidden; z-index: 5; box-shadow: 0 30px 80px rgba(0,0,0,.3); }
#islaGrande .fila { display: flex; align-items: center; gap: 24px; padding: 26px 30px; }
#islaGrande .tapa { width: 120px; height: 120px; border-radius: 26px; background: linear-gradient(135deg, #b07bff, #ff8fb1 60%, #ffcf8a); flex: none; }
#islaGrande .tema b { display: block; font-size: 40px; } #islaGrande .tema i { font-style: normal; font-size: 30px; color: #9a9aa8; }
#islaGrande .prog { margin: 0 30px; height: 10px; border-radius: 6px; background: #333; overflow: hidden; } #islaGrande .prog i { display: block; height: 100%; background: #fff; }
#islaGrande .ctrl { display: flex; justify-content: space-between; align-items: center; padding: 26px 40px 34px; font-size: 30px; color: #ddd; }
.palD { position: absolute; left: 60px; right: 60px; text-align: center; font-size: 62px; font-weight: 600; color: #141414; letter-spacing: -1.5px; }
#dockG { position: absolute; left: 50%; top: 860px; transform: translateX(-50%); display: flex; align-items: flex-end; gap: 18px; padding: 20px 26px; border-radius: 44px; background: rgba(14,14,18,.92);
  box-shadow: inset 0 0 0 1.5px rgba(255,255,255,.12), 0 40px 90px rgba(0,0,0,.35); }
#dockG img { width: 104px; height: 104px; filter: grayscale(1); transform-origin: 50% 100%; }
#tCrece { top: 1200px; font-size: 120px; color: #141414; }
/* E y G */
.blanco { position: absolute; inset: 0; background: #f6f5f3; }
.fila3 { position: absolute; left: 50%; top: 50%; display: flex; align-items: center; gap: 22px; transform: translate(-50%, -50%); color: #141414; font-size: 70px; white-space: nowrap; }
.pil { width: 220px; height: 92px; border-radius: 60px; overflow: hidden; position: relative; box-shadow: 0 12px 30px rgba(0,0,0,.18); }
.pil .pint { inset: -400px -200px; transform: scale(.3); }
/* F */
.ecl { position: absolute; left: 50px; right: 50px; top: 300px; height: 1320px; border-radius: 50px; color: #fff; overflow: hidden; }
.eclCab { display: flex; align-items: center; gap: 18px; padding: 34px 40px; border-bottom: 1.5px solid rgba(255,255,255,.25); font-size: 34px; }
.eclCab img { width: 52px; height: 52px; } .sinred { margin-left: auto; font-size: 26px; padding: 10px 22px; border-radius: 30px; background: rgba(0,0,0,.25); display: flex; align-items: center; gap: 10px; }
.sinred i { width: 14px; height: 14px; border-radius: 50%; background: #6ef0a0; box-shadow: 0 0 12px #6ef0a0; }
.eclInicio { position: absolute; left: 0; right: 0; top: 180px; text-align: center; padding: 0 50px; }
.anillo { width: 120px; height: 120px; margin: 40px auto 40px; border-radius: 50%; background: #000; box-shadow: 0 0 0 5px #ffd08a, 0 0 40px 10px rgba(255,190,110,.7); }
.eclInicio h2 { font-size: 58px; letter-spacing: -1.5px; margin-bottom: 20px; } .eclInicio p { font-size: 28px; opacity: .8; line-height: 1.35; }
.chips { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 60px; }
.chips span { padding: 30px 26px; border-radius: 26px; font-size: 32px; text-align: left; background: rgba(255,255,255,.16); box-shadow: inset 0 0 0 1.5px rgba(255,255,255,.3); }
.eclChat { position: absolute; left: 0; right: 0; top: 140px; bottom: 150px; padding: 30px 44px; overflow: hidden; }
.burbuja { margin-left: auto; max-width: 640px; padding: 22px 30px; border-radius: 30px 30px 8px 30px; background: rgba(20,16,50,.55); font-size: 32px; margin-bottom: 30px; width: fit-content; }
.resp { font-size: 31px; line-height: 1.42; margin-bottom: 40px; } .resp ol { padding-left: 44px; margin-top: 8px; } .resp li { margin: 6px 0; }
.accion { margin-top: 22px; padding: 30px; border-radius: 28px; background: rgba(10,8,30,.45); box-shadow: inset 0 0 0 1.5px rgba(255,255,255,.22); }
.accion p { margin: 6px 0; } .botones { display: flex; gap: 18px; margin-top: 22px; }
.botones span { padding: 16px 34px; border-radius: 20px; background: rgba(255,255,255,.16); font-weight: 600; } .botones .hacer { background: #ffc06a; color: #2b1b00; }
.eclEscribir { position: absolute; left: 40px; right: 40px; bottom: 40px; height: 90px; border-radius: 46px; background: rgba(255,255,255,.18); font-size: 30px; opacity: .9; padding: 26px 36px; }
.eclEscribir i { position: absolute; right: 14px; top: 13px; width: 64px; height: 64px; border-radius: 50%; background: #ffb24d; }
#pildoraF { position: absolute; left: 50%; top: 1700px; transform: translateX(-50%); white-space: nowrap; padding: 26px 50px; border-radius: 60px; font-size: 40px; font-weight: 600;
  background: linear-gradient(90deg, rgba(255,170,110,.85), rgba(170,110,255,.85)); box-shadow: inset 0 0 0 2px rgba(255,255,255,.6), 0 20px 60px rgba(80,40,140,.35); }
#tF { top: 150px; font-size: 64px; font-weight: 600; }
/* H */
#cartaH { position: absolute; left: 70px; right: 70px; top: 520px; height: 820px; border-radius: 50px; overflow: hidden; box-shadow: 0 40px 100px rgba(0,0,0,.25); }
#cartaH .lado { position: absolute; inset: 0; } #cartaH .pint { inset: -200px -300px; }
#cartaH .leyenda { position: absolute; left: 0; right: 0; bottom: 60px; text-align: center; font-size: 54px; font-weight: 600; letter-spacing: -1px; text-shadow: 0 6px 30px rgba(0,0,0,.4); padding: 0 40px; }
#cartaH .term { position: absolute; left: 60px; right: 60px; top: 120px; height: 420px; border-radius: 28px; padding: 40px; font: 500 30px/1.6 'DejaVu Sans Mono', monospace; color: #e9e6ff; }
#negroH { position: absolute; inset: 0; background: #050507; }
#tTi { top: 1000px; font-size: 96px; font-weight: 700; color: #fff; letter-spacing: -3px; }
/* I */
#tLap { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; text-align: center; font-size: 50px; font-weight: 600; letter-spacing: -1px; padding: 0 40px; }
#tLap div { position: absolute; left: 30px; right: 30px; }
#marcaI { position: absolute; left: 50%; top: 860px; display: flex; align-items: center; gap: 24px; transform: translateX(-50%); }
#marcaI .ic { width: 150px; height: 150px; border-radius: 40px; background: linear-gradient(160deg, #26242e, #0b0b10); position: relative; box-shadow: inset 0 0 0 1.5px rgba(255,255,255,.12); }
#marcaI .ic svg { position: absolute; inset: 30px; } #marcaI b { font-size: 120px; font-weight: 700; letter-spacing: -4px; }
#marcaI .tag { font-size: 32px; font-weight: 700; padding: 8px 20px; border-radius: 14px; background: linear-gradient(90deg, #ff9a5a, #c56bff); }
#webI { top: 1080px; font-size: 40px; font-weight: 500; color: #d2d1de; letter-spacing: 0; }
</style></head><body>
<div class="grano"></div>
<!-- A: «Prendes el PC, [pastilla] quieres jugar…» → la pastilla se agranda → instalando → buscar → «¿Te ha pasado?» -->
<div class="capa" id="A"><div class="cam" id="camA">
  <div class="t" id="tA">${pal('Prendes el PC,')} <span id="pastA"></span> ${pal('quieres *jugar…*')}</div>
  <div id="ventA">${PINTURA.atardecer()}
    <div id="instal" class="vidrio"><div class="nav"><b>MoonOS</b><span>Drivers</span><span>Steam</span><span>Ayuda</span></div>
      <h1>Instalando<br>cosas…</h1>
      <div class="fila"><span>Driver de video</span><span id="pc1">0%</span></div><div class="barraP"><i id="bp1"></i></div>
      <div class="fila"><span>Steam y Proton</span><span id="pc2">0%</span></div><div class="barraP"><i id="bp2"></i></div>
      <div class="fila"><span>Códecs y fuentes</span><span id="pc3">0%</span></div><div class="barraP"><i id="bp3"></i></div>
      <div class="tiempos"><div><b id="mn1">12</b>min</div><div><b id="mn2">18</b>min</div><div><b id="mn3">23</b>min</div><div><b id="mn4">30</b>min</div></div></div>
    <div id="tituloBusca">Busca en internet</div><div id="busca"><span id="txtBusca"></span><span class="mas">+</span><span class="ir"></span></div></div>
  <div id="blancoA"><div class="t" id="tPasado"><span>¿Te ha</span> <span id="huecoA" style="width:150px"></span> <span class="cur">pasado?</span></div>
    <div id="teclado">${'<i></i>'.repeat(44)}</div></div>
</div></div>
<!-- B: el ícono, «MoonOS», «lo que necesitas para jugar», y las teclas de lo que ya viene -->
<div class="capa" id="B" style="background:#000"><div class="cam" id="camB">
  <div id="brilloB"></div>
  ${TECLAS.map(k => '<div class="tecla">' + k + '</div>').join('')}
  <div id="icB"><div id="bordeB"></div>${LUNA('#f2f1f6')}<span class="fn">fn</span></div>
  <div id="nomB">MoonOS</div>
  <div id="tB"><div id="tB1">lo que necesitas</div><div id="tB2">para <span class="cur">jugar</span></div><div id="tB3">ya viene <span class="cur">listo.</span></div></div>
</div><div id="arcoiris"></div></div>
<!-- C: pradera, la isla con Luna y el panel de vidrio que escribe -->
<div class="capa" id="C"><div class="cam" id="camC">${PINTURA.pradera()}
  <div id="panelC" class="vidrio"><div class="cab">Luna</div><div class="titulo" id="tituloC"></div><div class="cuerpo" id="cuerpoC"></div>
    <div id="chipsC"><span style="--c:#ff9d5c">Escritorio Noche</span><span style="--c:#7ad7ff">Eclipse</span><span style="--c:#c38bff">Hazlo tuyo</span></div>
    <div class="masC">+</div><div id="enviar"><span>Enviar</span><i>⌄</i></div></div>
  <div id="enviado"><b>✓</b>Mensaje enviado</div>
  ${CURSOR('curC')}
</div><div class="isla" id="islaC"><img src="${LUNA_ICONO}"><b>Luna</b><div class="ondas2">${'<u></u>'.repeat(5)}</div></div></div>
<!-- D: la pieza con la notebook → el escritorio Noche → la isla grande → el dock -->
<div class="capa" id="D"><div class="cam" id="camD">${PINTURA.pieza()}
  <div id="lap"><div class="pant"><div class="dentro">${ESCRITORIO}<div id="tNoche">Noche</div></div></div><div class="base"></div></div>
</div>
  <div id="blancoD"><div id="manchaD"></div>
    <div id="islaGrande"><div class="fila"><div class="tapa"></div><div class="tema"><b>Lo-fi para jugar</b><i>Luna Beats</i></div></div>
      <div class="prog"><i id="progD"></i></div><div class="ctrl"><span>⏮ ⏯ ⏭</span><span id="volD">🔊 70%</span><span id="batD">🔋 82%</span></div></div>
    <div class="palD" id="pd1" style="top:900px">tu <span class="cur">música</span></div>
    <div class="palD" id="pd2" style="top:1010px">el <span class="cur">volumen</span></div>
    <div class="palD" id="pd3" style="top:1120px">y la <span class="cur">batería</span></div>
    <div id="dockG">${DOCK.map(d => '<img src="' + d + '">').join('')}</div>
    <div class="t" id="tCrece"><span>¿viste?</span> <span class="cur">Crece.</span></div>
    ${CURSOR('curD')}
  </div></div>
<!-- E: «Bonito, rápido… y tuyo.» -->
<div class="capa" id="Ev"><div class="blanco"></div><div class="cam" id="camE">
  <div class="fila3" id="fE1"><span>Bonito,</span><div class="pil">${PINTURA.atardecer()}</div></div>
  <div class="fila3" id="fE2"><div class="pil" style="background:linear-gradient(90deg,#1b1b22,#5a5a66,#1b1b22)"><i style="position:absolute;inset:0;background:repeating-linear-gradient(90deg,transparent 0 30px,rgba(255,255,255,.55) 30px 34px);filter:blur(2px)"></i></div><span>rápido…</span></div>
  <div class="fila3" id="fE3"><span>y</span><div class="pil" style="background:linear-gradient(135deg,#3b2e7a,#a06bd6)"><div style="position:absolute;left:70px;top:6px;width:80px;height:80px">${LUNA('#fff')}</div></div><span class="cur">tuyo.</span></div>
</div></div>
<!-- F: nubes de colores y Eclipse en vidrio -->
<div class="capa" id="F"><div class="cam" id="camF">${PINTURA.nubes()}
  <div class="t" id="tF">Mi favorita: <span class="cur">Eclipse</span></div>
  <div id="eclF">${ECLIPSE}</div>
  <div id="pildoraF">Funciona en tu PC, sin internet</div>
  ${CURSOR('curF')}
</div></div>
<!-- G: «Y [pastilla] listo.» -->
<div class="capa" id="G"><div class="blanco"></div><div class="fila3" id="fG"><span>Y</span><div class="pil">${PINTURA.montana()}</div><span class="cur">listo.</span></div></div>
<!-- H: tres tarjetas y «MoonOS es para ti» con la isla -->
<div class="capa" id="Hh"><div class="blanco"></div><div class="cam" id="camH">
  <div id="cartaH">
    <div class="lado" id="h1">${PINTURA.nubes()}<div class="leyenda">Si juegas todas las noches…</div></div>
    <div class="lado" id="h2">${PINTURA.montana()}<div class="term vidrioOsc">$ sudo pacman -Syu<br><span style="color:#8f89bd">:: Sincronizando…</span><br>$ fastfetch<br><span style="color:#6ee7a8">MoonOS · Arch Linux</span></div><div class="leyenda">si estás aprendiendo Linux…</div></div>
    <div class="lado" id="h3"><div style="position:absolute;inset:0;background:url(${CAPS}) 50% 50% / cover"></div><div class="leyenda">o si solo quieres que tu PC funcione…</div></div>
  </div></div>
  <div id="negroH"><div class="t" id="tTi">${pal('MoonOS es para *ti.*')}</div></div>
  <div class="isla" id="islaH"><img src="${LUNA_ICONO}"><b id="islaHtxt">Para jugar</b><div class="ondas2">${'<u></u>'.repeat(5)}</div></div>
</div>
<!-- I: la pieza otra vez; en la notebook «Es gratis, y es tuyo.» → «Deja de configurar.» → «Solo juega.» → la marca -->
<div class="capa" id="I"><div class="cam" id="camI">${PINTURA.pieza()}
  <div id="lap2" style="position:absolute;left:50%;top:1310px;width:860px;margin-left:-430px"><div class="pant" style="position:relative;height:560px;border-radius:26px 26px 6px 6px;background:#050505;box-shadow:0 0 0 3px #2a2a2e,0 30px 80px rgba(0,0,0,.4);transform:translateY(-574px)">
    <div id="tLap"><div id="l1">Es gratis, y es tuyo.</div><div id="l2">Deja de configurar.</div><div id="l3">Solo <span class="cur">juega.</span></div></div></div>
    <div style="position:absolute;left:-60px;right:-60px;top:-14px;height:22px;border-radius:0 0 30px 30px;background:linear-gradient(#cfcfd4,#7c7c84)"></div></div>
</div><div id="negroI" style="position:absolute;inset:0;background:#000">
  <div id="marcaI"><div class="ic">${LUNA('#f2f1f6')}</div><b>MoonOS</b><span class="tag">Gratis</span></div>
  <div class="t" id="webI">moonoslinux.com · Discord</div></div></div>
<div id="flash"></div>
<script>
const W = ${W}, H = ${H}, E = ${JSON.stringify(E)}, DUR = ${DUR}, TECLAS = ${JSON.stringify(TECLAS)};
const $ = id => document.getElementById(id);
const cl = x => Math.max(0, Math.min(1, x));
const pr = (t, a, b) => cl((t - a) / (b - a));
const suave = x => x * x * (3 - 2 * x);
const sale = x => 1 - Math.pow(1 - x, 3);
const entra = x => x * x * x;
const sale5 = x => 1 - Math.pow(1 - x, 5);
const mix = (a, b, k) => a + (b - a) * k;
const ver = (id, a, b, t) => { $(id).style.visibility = t >= a && t < b ? 'visible' : 'hidden'; return t >= a && t < b; };
const poner = (el, op, tr, blur) => { el.style.opacity = op; if (tr !== null) el.style.transform = tr; el.style.filter = blur > .3 ? 'blur(' + blur + 'px)' : ''; };
// aparece desenfocado y subiendo (así entran todos los textos del original)
const brota = (el, t, t0, d, dy) => { const p = sale(pr(t, t0, t0 + (d || .5))); poner(el, p, 'translateY(' + (dy ?? 30) * (1 - p) + 'px)', 16 * (1 - p)); return p; };
const brotaPal = (id, t, t0, paso) => [...$(id).children].forEach((s, i) => brota(s, t, t0 + i * paso, .5, 20));
const escribir = (el, txt, t, t0, vel) => { const n = Math.max(0, Math.floor((t - t0) / vel)), m = Math.min(n, txt.length), c = n < txt.length || Math.floor(t * 2.5) % 2;
  const k = m + '|' + c; if (el.dataset.k !== k) { el.dataset.k = k; el.innerHTML = txt.slice(0, m) + (c ? '<span class="barrita"></span>' : ''); } };
// la cámara: un empujón lento siempre, como en el original
const camara = (id, t, a, b, s0, s1, x0, x1, y0, y1) => { const p = suave(pr(t, a, b));
  $(id).style.transform = 'translate(' + mix(x0 || 0, x1 || 0, p) + 'px,' + mix(y0 || 0, y1 || 0, p) + 'px) scale(' + mix(s0, s1, p) + ')'; };
const nubesMueven = (capa, t) => capa.querySelectorAll('.nube').forEach(n => n.style.transform = 'translateX(' + (Math.sin(t * .2 + +n.dataset.v * 6) * 40 + t * 6 * n.dataset.v) + 'px)');
const ondas = (sel, t) => document.querySelectorAll(sel).forEach((u, i) => u.style.height = (8 + 22 * Math.abs(Math.sin(t * 7 + i * 1.3))) + 'px');
const cursorA = (id, t, desde, hasta, t0, t1, clic) => { const p = sale5(pr(t, t0, t1)); const c = $(id);
  c.style.left = mix(desde[0], hasta[0], p) + 'px'; c.style.top = mix(desde[1], hasta[1], p) + 'px';
  c.style.transform = 'scale(' + (clic && t > clic && t < clic + .18 ? .82 : 1) + ')'; };

const centro = (camId, el) => { const c = $(camId), prev = c.style.transform; c.style.transform = 'none'; const r = el.getBoundingClientRect(); c.style.transform = prev; return [r.left + r.width / 2, r.top + r.height / 2]; };
const punta = p => [p[0] - 9, p[1] - 5];
function pintar(t) {
  let flash = 0;
  // ---------- A ----------
  if (ver('A', 0, E.marca, t)) {
    // palabras chicas que aparecen desenfocadas; la pastilla de vidrio con un brillo que la cruza
    brotaPal('tA', t, .05, .16);
    $('pastA').style.setProperty('--brillo', (-80 + 260 * pr(t, .5, 1.2)) + 'px');
    // la pastilla se agranda y se vuelve la ventana (el corte del original: «spark» → la web del atardecer)
    const r = $('pastA').getBoundingClientRect(), g = entra(pr(t, E.pastilla, E.instalando)), v = $('ventA');
    v.style.left = mix(r.left, -40, g) + 'px'; v.style.top = mix(r.top, -40, g) + 'px'; v.style.width = mix(r.width, W + 80, g) + 'px'; v.style.height = mix(r.height, H + 80, g) + 'px';
    v.style.borderRadius = mix(40, 0, g) + 'px'; v.style.opacity = t < E.pastilla ? 0 : 1;
    $('tA').style.opacity = 1 - pr(t, E.pastilla + .2, E.instalando - .1);
    // adentro: la ventana «Instalando cosas…» con barras que casi no avanzan y minutos que suben
    const dentro = pr(t, E.instalando - .2, E.instalando + .6);
    poner($('instal'), sale(dentro), 'translateY(' + 120 * (1 - sale(dentro)) + 'px) scale(' + (1.04 - .04 * sale(dentro)) + ')', 12 * (1 - dentro));
    [[1, 7, 31], [2, 4, 12], [3, 9, 18]].forEach(([n, a, b]) => { const k = pr(t, E.instalando, E.barrido + .5); $('pc' + n).textContent = Math.round(mix(a, b, k)) + '%'; $('bp' + n).style.width = mix(a, b, k) + '%'; });
    [12, 18, 23, 30].forEach((m, i) => $('mn' + (i + 1)).textContent = Math.round(m + 6 * pr(t, E.instalando + i * .3, E.barrido + .5)));
    // barrido hacia la izquierda, con desenfoque de movimiento, hasta el buscador que se escribe solo
    const bar = suave(pr(t, E.barrido, E.barrido + .45));
    [$('instal'), $('busca'), $('tituloBusca')].forEach(el => el.style.marginLeft = (-1120 * bar) + 'px');
    $('ventA').querySelector('.pint').style.transform = 'translateX(' + (-260 * bar) + 'px) scale(1.06)';
    const mov = Math.sin(Math.PI * bar) * 22; $('ventA').style.filter = mov > .5 ? 'blur(' + mov + 'px)' : '';
    escribir($('txtBusca'), 'cómo instalar drivers nvidia en linux', t, E.barrido + .4, .028);
    // blanco: «¿Te ha [teclado] pasado?» y el teclado gira y se va
    const bl = pr(t, E.pasado - .05, E.pasado + .12); $('blancoA').style.opacity = bl; $('blancoA').style.visibility = bl > 0 ? 'visible' : 'hidden';
    const tp = sale(pr(t, E.pasado, E.pasado + .5));
    $('teclado').style.transform = 'translate(' + (-240 * (1 - tp) + 900 * entra(pr(t, E.marca - .45, E.marca))) + 'px,' + (40 * (1 - tp)) + 'px) rotateZ(' + (-60 + 75 * tp + 40 * pr(t, E.pasado, E.marca)) + 'deg) rotateY(' + (50 * (1 - tp)) + 'deg) scale(' + (.6 + .4 * tp) + ')';
    $('teclado').style.filter = 'blur(' + (8 * (1 - tp) + 10 * pr(t, E.marca - .4, E.marca)) + 'px)';
    [...$('tPasado').children].forEach((s, i) => brota(s, t, E.pasado + i * .12, .45, 16));
    $('tPasado').style.letterSpacing = (-1.5 - 12 * entra(pr(t, E.marca - .4, E.marca))) + 'px';
    camara('camA', t, 0, E.pastilla, 1, 1.08);
  }
  // ---------- B ----------
  if (ver('B', E.marca, E.luna, t)) {
    // el ícono sale desenfocado del negro, con un borde de luz naranja y azul que gira
    const ap = sale(pr(t, E.marca, E.marca + .8));
    poner($('icB'), ap, null, 26 * (1 - ap));
    $('bordeB').style.background = 'conic-gradient(from ' + (t * 140) + 'deg, #ff8a4c, transparent 25%, #5b8cff 50%, transparent 75%, #ff8a4c)';
    $('bordeB').style.opacity = .3 + .7 * pr(t, E.marca + .4, E.marca + 1);
    // «MoonOS» sale de detrás del ícono; después cambia por «lo que necesitas / para jugar / ya viene listo»
    const nom = sale(pr(t, E.marca + .5, E.marca + 1.1)), fuera = pr(t, E.necesitas - .3, E.necesitas);
    const mueve = sale(pr(t, E.marca + .5, E.marca + 1.1));
    const atras = suave(pr(t, E.listo, E.listo + 1.1));   // la cámara se aleja y aparecen las teclas
    $('icB').style.transform = 'translate(' + mix(mix(0, -220, mueve), 0, atras) + 'px,' + (40 * atras) + 'px) scale(' + mix(1, .62, atras) + ')';
    $('nomB').style.marginLeft = '-90px'; $('nomB').style.maxWidth = (440 * nom) + 'px';
    $('nomB').style.opacity = nom * (1 - fuera); $('nomB').style.filter = 'blur(' + (10 * (1 - nom) + 10 * fuera) + 'px)';
    $('tB').style.transform = t < E.listo + .5 ? 'translate(-40px,-70px)' : 'translate(' + (-$('tB').offsetWidth / 2) + 'px,300px)';
    brota($('tB1'), t, E.necesitas + .05, .5); brota($('tB2'), t, E.necesitas + .5, .5);
    const sal = 1 - pr(t, E.listo, E.listo + .3); ['tB1', 'tB2'].forEach(id => { $(id).style.opacity *= sal; $(id).style.filter = 'blur(' + 12 * (1 - sal) + 'px)'; });
    $('tB1').style.display = $('tB2').style.display = t < E.listo + .5 ? 'block' : 'none';
    $('tB3').style.display = t >= E.listo + .5 ? 'block' : 'none'; brota($('tB3'), t, E.listo + .5, .5);
    // las teclas: lo que MoonOS ya trae para jugar, alrededor del ícono
    const cx = W / 2, cy = H / 2 + 40;
    [[-1, -1], [0, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [0, 1], [1, 1]].forEach(([dx, dy], i) => { const k = document.querySelectorAll('.tecla')[i];
      k.style.left = (cx + dx * 150 - 105) + 'px'; k.style.top = (cy + dy * 150 - 105) + 'px';
      k.style.transform = 'scale(.62)'; k.style.opacity = atras * (.6 + .3 * Math.sin(i * 2.1)); });
    $('brilloB').style.left = (cx - 350) + 'px'; $('brilloB').style.top = (cy - 350) + 'px'; $('brilloB').style.opacity = .25 + .75 * atras;
    camara('camB', t, E.marca, E.luna, 1.12, 1.0);
    // al final, una luz de colores desde arriba y un destello blanco (el paso a la pradera)
    const arc = pr(t, E.luna - 1.0, E.luna); $('arcoiris').style.opacity = arc; $('arcoiris').style.transform = 'scale(' + (.6 + .8 * arc) + ')';
    flash = Math.max(flash, entra(pr(t, E.luna - .35, E.luna)));
  }
  // ---------- C ----------
  if (ver('C', E.luna, E.escritorio, t)) {
    flash = Math.max(flash, 1 - sale(pr(t, E.luna, E.luna + .5)));
    const foco = pr(t, E.luna, E.luna + 1.0); $('camC').querySelector('.pint').style.filter = 'blur(' + (22 * (1 - foco) + 2) + 'px) saturate(1.15)';
    nubesMueven($('C'), t);
    // la isla negra baja y se agranda con Luna
    const is = sale(pr(t, E.luna + .3, E.luna + .9)); $('islaC').style.width = mix(140, 520, is) + 'px'; $('islaC').style.top = mix(-80, 40, sale(pr(t, E.luna + .1, E.luna + .5))) + 'px';
    ondas('#islaC .ondas2 u', t);
    // el panel de vidrio entra y se escribe solo
    const pan = sale(pr(t, E.luna + .5, E.luna + 1.2));
    const se = entra(pr(t, E.enviar + .25, E.enviar + .7));
    poner($('panelC'), pan * (1 - se), 'translateY(' + (160 * (1 - pan) + 900 * se) + 'px) scale(' + (1 - .1 * se) + ')', 14 * (1 - pan));
    escribir($('tituloC'), 'Cómo usar MoonOS', t, E.luna + 1.1, .05);
    escribir($('cuerpoC'), 'Hola, soy Luna. Vivo dentro de MoonOS, y te voy a mostrar lo que más me gusta.', t, E.luna + 1.9, .033);
    [...$('chipsC').children].forEach((c, i) => { brota(c, t, 13.4 + i * .18, .45, 20);
      c.style.setProperty('--c', ['#ff9d5c', '#7ad7ff', '#c38bff'][i] + Math.round(160 + 90 * Math.sin(t * 4 + i)).toString(16).padStart(2, '0')); });
    // la cámara se acerca al botón «Enviar»; el cursor llega y hace clic
    const z = suave(pr(t, 14.0, E.enviar - .1)) * (1 - suave(pr(t, E.enviar + .25, E.enviar + .8)));
    const p0 = suave(pr(t, E.luna, E.escritorio));
    const pE = centro('camC', $('enviar'));
    $('camC').style.transformOrigin = pE[0] + 'px ' + pE[1] + 'px';
    $('camC').style.transform = 'scale(' + (mix(1.06, 1.0, p0) * (1 + .9 * z)) + ')';
    $('curC').style.opacity = t > 14.0 && t < E.enviar + .5 ? 1 : 0;
    cursorA('curC', t, [620, 1750], punta(pE), 14.0, E.enviar - .1, E.enviar);
    $('enviar').style.transform = 'scale(' + (t > E.enviar && t < E.enviar + .18 ? .94 : 1) + ')';
    brota($('enviado'), t, E.enviar + .6, .45);
  }
  // ---------- D ----------
  if (ver('D', E.escritorio, E.tuyo, t)) {
    // la pieza con sol de tarde; la notebook se prende y la cámara entra a la pantalla
    const p0 = suave(pr(t, E.escritorio, E.noche)), entrar = entra(pr(t, E.noche - .2, E.noche + .9));
    $('camD').style.transformOrigin = '50% 52.9%';
    $('camD').style.transform = 'scale(' + (mix(1.0, 1.1, p0) * mix(1, 1.3, entrar)) + ')';
    $('lap').querySelector('.dentro').style.opacity = pr(t, E.escritorio + .6, E.escritorio + 1.2);
    $('lap').querySelector('.esc').style.transform = 'scale(' + (832 / 1600) + ')';
    ondas('#lap .ondas u', t);
    brota($('tNoche'), t, E.noche + .3, .6);
    // la isla grande en blanco (como la «isla» del original que se agranda)
    const bl = pr(t, E.isla - .25, E.isla); $('blancoD').style.visibility = bl > 0 ? 'visible' : 'hidden'; $('blancoD').style.opacity = bl;
    flash = Math.max(flash, Math.sin(Math.PI * pr(t, E.isla - .35, E.isla + .2)) * .9);
    const ig = sale(pr(t, E.isla + .1, E.isla + .8)), igSal = pr(t, E.dock - .3, E.dock);
    Object.assign($('islaGrande').style, { width: mix(260, 900, ig) + 'px', height: mix(70, 420, ig) + 'px', top: mix(40, 260, ig) + 'px', opacity: 1 - igSal });
    $('islaGrande').querySelectorAll('.fila,.prog,.ctrl').forEach(e => e.style.opacity = pr(t, E.isla + .5, E.isla + .9));
    $('progD').style.width = (30 + 10 * pr(t, E.isla, E.dock)) + '%';
    $('volD').textContent = '🔊 ' + Math.round(mix(40, 70, pr(t, E.volumen, E.volumen + .8))) + '%';
    [['pd1', E.musica], ['pd2', E.volumen], ['pd3', E.bateria]].forEach(([id, a]) => { brota($(id), t, a - .1, .5); $(id).style.opacity *= 1 - igSal; });
    $('manchaD').style.transform = 'translateX(' + Math.sin(t * 1.4) * 120 + 'px) scaleY(' + (1 + .3 * Math.sin(t * 2.3)) + ')';
    // el dock grande; el cursor pasa y los íconos crecen
    const dk = sale(pr(t, E.dock, E.dock + .6));
    poner($('dockG'), dk, 'translateX(-50%) translateY(' + 100 * (1 - dk) + 'px)', 14 * (1 - dk));
    const pasa = pr(t, E.pasa - .1, E.crece + .3), cx = -.5 + 7 * suave(pasa);
    [...$('dockG').children].forEach((im, i) => { const d = Math.abs(i - cx), g = t > E.pasa - .2 ? Math.max(0, 1 - d / 1.7) : 0;
      im.style.transform = 'scale(' + (1 + .75 * g) + ') translateY(' + (-10 * g) + 'px)'; im.style.margin = '0 ' + (16 * g) + 'px'; });
    $('curD').style.opacity = t > E.pasa - .4 && t < E.tuyo - .1 ? 1 : 0;
    $('curD').style.left = (120 + 840 * suave(pasa)) + 'px'; $('curD').style.top = '930px';
    [...$('tCrece').children].forEach((s, i) => brota(s, t, E.crece - .75 + i * .55, .45));
    $('blancoD').style.transform = 'scale(' + mix(1.04, 1, pr(t, E.isla, E.tuyo)) + ')';
  }
  // ---------- E ----------
  if (ver('Ev', E.tuyo, E.eclipse, t)) {
    // cada palabra con su pastilla; se van deslizando, como «Clean / Fast / Accurate»
    [['fE1', E.tuyo + .2, E.rapido - .1], ['fE2', E.rapido - .1, E.ytuyo - .1], ['fE3', E.ytuyo - .1, E.eclipse + 1]].forEach(([id, a, b]) => {
      const en = sale(pr(t, a, a + .4)), sa = entra(pr(t, b - .25, b));
      poner($(id), t < a || t > b ? 0 : en * (1 - sa), 'translate(calc(-50% + ' + (160 * (1 - en) - 220 * sa) + 'px), -50%)', 12 * (1 - en) + 14 * sa);
      $(id).querySelector('.pil').style.width = mix(60, 220, sale(pr(t, a + .1, a + .55))) + 'px'; });
    flash = Math.max(flash, entra(pr(t, E.eclipse - .25, E.eclipse)) * .6);
  }
  // ---------- F ----------
  if (ver('F', E.eclipse, E.listoY, t)) {
    nubesMueven($('F'), t);
    brota($('tF'), t, E.eclipse + .15, .6);
    $('tF').style.opacity *= 1 - pr(t, E.ventana + 3, E.ventana + 3.4);
    // la ventana de vidrio entra desde la derecha con desenfoque
    const v = sale5(pr(t, E.eclipse + .6, E.eclipse + 1.5));
    poner($('eclF'), v, 'perspective(1500px) translateX(' + 700 * (1 - v) + 'px) rotateY(' + (-14 * (1 - v)) + 'deg)', 18 * (1 - v));
    // la píldora de colores «Funciona en tu PC, sin internet»
    const pf = sale(pr(t, E.ventana + .2, E.ventana + .8)), pfs = pr(t, E.pregunta - .3, E.pregunta);
    poner($('pildoraF'), pf * (1 - pfs), 'translateX(-50%) translateY(' + 60 * (1 - pf) + 'px) scale(' + (1 + .04 * Math.sin(t * 3)) + ')', 10 * (1 - pf));
    // la pregunta: el cursor toca la sugerencia y la conversación aparece
    $('eclInicio').style.opacity = 1 - pr(t, E.clic1 + .1, E.clic1 + .4);
    $('eclChat').style.opacity = pr(t, E.clic1 + .2, E.clic1 + .5);
    $('chipLento').style.background = t > E.clic1 && t < E.clic1 + .4 ? 'rgba(255,255,255,.4)' : '';
    brota($('b1'), t, E.clic1 + .25, .45);
    brota($('r1').firstElementChild, t, E.clic1 + .8, .5);
    [...$('r1').querySelectorAll('li')].forEach((c, i) => brota(c, t, E.clic1 + 1.3 + i * .55, .5, 16));
    // la segunda pregunta: el chat sube y aparece la tarjeta «Hacerlo»
    const sube2 = suave(pr(t, E.prepara - .1, E.prepara + .6));
    $('eclRollo').style.transform = 'translateY(' + (-560 * sube2) + 'px)';
    brota($('b2'), t, E.prepara + .2, .45); brota($('r2').firstElementChild, t, E.prepara + .9, .5); brota($('accion'), t, E.prepara + 1.5, .6);
    const hecho = t > E.clic2 + .1;
    $('hacer').textContent = hecho ? 'Hecho ✓' : 'Hacerlo'; $('hacer').style.opacity = hecho ? .75 : 1;
    $('hacer').style.transform = 'scale(' + (t > E.clic2 && t < E.clic2 + .18 ? .92 : 1) + ')';
    [...$('hecho').children].forEach((c, i) => brota(c, t, E.clic2 + .3 + i * .25, .4, 12));
    // la cámara: empuje lento, se acerca a la sugerencia y después a «Hacerlo»
    const z1 = suave(pr(t, E.pregunta, E.clic1 - .1)) * (1 - suave(pr(t, E.clic1 + .3, E.clic1 + 1.1)));
    const z2 = suave(pr(t, E.hacerlo - .9, E.hacerlo + .1)) * (1 - suave(pr(t, E.clic2 + .6, E.listoY)));
    const pF = centro('camF', t < E.prepara ? $('chipLento') : $('hacer'));
    $('camF').style.transformOrigin = pF[0] + 'px ' + pF[1] + 'px';
    $('camF').style.transform = 'scale(' + (1 + .6 * z1 + .7 * z2) + ')';
    const cv = (t > E.pregunta + .2 && t < E.clic1 + .5) || (t > E.hacerlo - .6 && t < E.clic2 + .6);
    $('curF').style.opacity = cv ? 1 : 0;
    if (t < E.prepara) cursorA('curF', t, [760, 1650], punta(pF), E.pregunta + .2, E.clic1 - .05, E.clic1);
    else cursorA('curF', t, [820, 1750], punta(pF), E.hacerlo - .6, E.clic2 - .05, E.clic2);
  }
  // ---------- G ----------
  if (ver('G', E.listoY, E.noches, t)) {
    const en = sale(pr(t, E.listoY + .1, E.listoY + .5)), sa = entra(pr(t, E.noches - .3, E.noches));
    poner($('fG'), en * (1 - sa), 'translate(calc(-50% + ' + (120 * (1 - en)) + 'px), -50%) scale(' + (1 + .4 * sa) + ')', 12 * (1 - en) + 12 * sa);
    $('fG').querySelector('.pil').style.width = mix(40, 220, sale(pr(t, E.listoY + .3, E.listoY + .8))) + 'px';
  }
  // ---------- H ----------
  if (ver('Hh', E.noches, E.gratis, t)) {
    const c = sale(pr(t, E.noches, E.noches + .6));
    $('cartaH').style.transform = 'translateY(' + 200 * (1 - c) + 'px) scale(' + (.9 + .1 * c) + ')'; $('cartaH').style.opacity = c;
    [['h1', E.noches, E.linux], ['h2', E.linux, E.funcione], ['h3', E.funcione, E.parati]].forEach(([id, a, b]) => {
      const en = suave(pr(t, a - .15, a + .25)); $(id).style.opacity = t < b ? en : 1 - pr(t, b - .1, b + .2);
      $(id).style.clipPath = 'inset(0 0 0 ' + (100 - 100 * en) + '%)';
      brota($(id).querySelector('.leyenda'), t, a + .2, .5);
      const pint = $(id).querySelector('.pint'); if (pint) pint.style.transform = 'scale(' + (1.1 - .1 * pr(t, a, b)) + ')'; });
    nubesMueven($('h1'), t);
    camara('camH', t, E.noches, E.parati, 1, 1.05);
    // negro con la isla que cambia y «MoonOS es para ti»
    const ng = pr(t, E.parati - .2, E.parati + .1); $('negroH').style.opacity = ng; $('negroH').style.visibility = ng > 0 ? 'visible' : 'hidden';
    brotaPal('tTi', t, E.parati + .1, .14);
    $('islaH').style.top = mix(-90, 40, sale(pr(t, E.noches + .2, E.noches + .7))) + 'px';
    const txt = t < E.linux ? 'Para jugar' : t < E.funcione ? 'Para aprender' : t < E.parati ? 'Para que funcione' : 'Para ti';
    if ($('islaHtxt').textContent !== txt) $('islaHtxt').textContent = txt;
    $('islaH').style.width = (t < E.parati ? mix(380, 470, pr(t, E.funcione, E.funcione + .3)) : mix(470, 340, pr(t, E.parati, E.parati + .3))) + 'px';
    ondas('#islaH .ondas2 u', t);
  }
  // ---------- I ----------
  if (ver('I', E.gratis, DUR + 1, t)) {
    const en = sale(pr(t, E.gratis, E.gratis + .8));
    $('camI').style.transformOrigin = '50% 52.9%';
    camara('camI', t, E.gratis, E.logo, 1.5, 1.15);
    $('camI').style.opacity = en;
    [['l1', E.gratis + .3, E.deja], ['l2', E.deja, E.juega], ['l3', E.juega, E.logo + .2]].forEach(([id, a, b]) => {
      const p = sale(pr(t, a, a + .4)), q = pr(t, b - .2, b); poner($(id), t < a ? 0 : p * (1 - q), 'translateY(' + 20 * (1 - p) + 'px)', 10 * (1 - p) + 10 * q); });
    const ng = pr(t, E.logo - .1, E.logo + .3); $('negroI').style.opacity = ng; $('negroI').style.visibility = ng > 0 ? 'visible' : 'hidden';
    const m = sale(pr(t, E.logo + .2, E.logo + .9)); poner($('marcaI'), m, 'translateX(-50%) scale(' + (.9 + .1 * m) + ')', 16 * (1 - m));
    $('marcaI').querySelector('.tag').style.opacity = pr(t, E.logo + .9, E.logo + 1.2);
    brota($('webI'), t, E.logo + 1.1, .5);
  }
  $('flash').style.opacity = flash;
  $('flash').style.visibility = flash > 0.01 ? 'visible' : 'hidden';
  document.querySelector('.grano').style.backgroundPosition = (Math.floor(t * 24) * 37 % 220) + 'px ' + (Math.floor(t * 24) * 53 % 220) + 'px';
  document.body.style.filter = t > DUR - .5 ? 'brightness(' + (1 - pr(t, DUR - .5, DUR)) + ')' : '';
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
    for (const t of (args[2] || '0.8,1.6,2.8,4.3,5.3,6.8,8.0,9.4,11.5,14.6,15.4,16.6,18.8,21.5,23.5,27.5,29.6,30.6,31.4,33.5,37,41.5,46.5,50.7,52.5,55,56.8,58.8,60.5,62.5,64.5,65.6,67.2').split(',').map(Number)) {
      await pag.evaluate(t => pintar(t), t);
      await pag.screenshot({ path: path.join(SALIDA, 'boceto-' + t.toFixed(2).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 85 });
    }
    await navegador.close(); return;
  }
  // la voz arriba y el fondo del anuncio un poco más bajo
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-i', VOZ, '-i', FONDO,
    '-filter_complex', '[1:a]aresample=44100,apad[v];[2:a]volume=1.35[f];[v][f]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]',
    '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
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
