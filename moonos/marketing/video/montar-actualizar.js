// Video vertical «Cómo actualizar MoonOS con Luna» (TikTok, 1080×1920, ~38,6 s), con la voz voz-actualizar.mp3.
//
// Estilo de los últimos videos (Fortnite, Tiempo de uso): fondo negro, letras blancas que entran palabra por palabra
// justo cuando la voz las dice, un solo acento naranja y las ventanas reales flotando en 3D.
// Las ventanas son capturas reales de las apps de MoonOS (Luna, Actualizaciones y Novedades) sacadas con su modo de
// prueba: Actualizaciones usa MOONOS_DRY=1 (datos de ejemplo), y así lo dice una etiqueta debajo de la ventana.
// Los tiempos de cada palabra salen de la transcripción de la voz (workflow «Transcribir una voz»).
//
// Capturas (en una carpeta): luna.png, act-buscando.png, act-hay.png, act-actualizando1.png, act-actualizando2.png,
// act-actualizando3.png, act-listo.png y novedades.png. Cómo sacarlas está en el README de esta carpeta.
//
// Uso: node montar-actualizar.js <carpeta-capturas> <voz> <salida.mp4>
//      node montar-actualizar.js --bocetos <carpeta-capturas> <carpeta> t1,t2,…
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const BOCETOS = args[0] === '--bocetos';
const [CAPT, VOZ, SALIDA] = BOCETOS ? [args[1], null, args[2]] : args;
if (!SALIDA) {
  console.error('Uso: node montar-actualizar.js <carpeta-capturas> <voz> <salida.mp4>\n' +
                '     node montar-actualizar.js --bocetos <carpeta-capturas> <carpeta> t1,t2,…');
  process.exit(2);
}
const W = 1080, H = 1920, FPS = 30, DUR = 38.6;
const NARANJA = '#ff9f1c';
const img = (n) => 'data:image/png;base64,' + fs.readFileSync(path.join(CAPT, n)).toString('base64');
const IMGS = {};
for (const n of ['luna', 'act-buscando', 'act-hay', 'act-actualizando1', 'act-actualizando2', 'act-actualizando3',
                 'act-listo', 'novedades']) IMGS[n] = img(n + '.png');

// Frases: [desde, hasta, y, tamaño, palabras]. Cada palabra es [texto, segundo en que la voz la dice];
// «*» marca las palabras en naranja y «/» parte la línea.
const FRASES = [
  [0.00, 2.30, 760, 104, [['¿No', 0.00], ['sabes', 0.28], ['cómo', 0.56], ['/'], ['actualizar', 0.84], ['*MoonOS?', 1.44]]],
  [2.38, 5.50, 330, 112, [['Es', 2.38], ['*súper', 2.80], ['*fácil.', 3.22]]],
  [3.68, 5.50, 1420, 72, [['y', 3.68], ['Luna', 4.08], ['lo', 4.36], ['hace', 4.56], ['/'], ['*por', 4.80], ['*ti.', 5.02]]],
  [5.66, 8.00, 300, 88, [['Aprieta', 5.66]]],
  [6.98, 8.00, 1040, 64, [['para', 6.98], ['llamarla', 7.26]]],
  [7.82, 10.10, 300, 80, [['y', 7.82], ['dile:', 8.08]]],
  [10.28, 15.30, 230, 78, [['Se', 10.28], ['abre', 10.42], ['/'], ['*Actualizaciones', 10.58]]],
  [11.72, 15.30, 1430, 58, [['busca', 11.84], ['lo', 12.08], ['nuevo', 12.30], ['del', 12.54], ['*sistema', 12.74], ['/'],
                           ['y', 13.18], ['de', 13.40], ['*tus', 13.58], ['*apps', 13.74], ['/'], ['al', 13.98], ['mismo', 14.34], ['tiempo.', 14.66]]],
  [15.46, 18.95, 260, 80, [['Aprieta', 15.46], ['/'], ['*«Actualizar', 15.92], ['*ahora»', 16.58]]],
  [17.16, 18.95, 1330, 70, [['pon', 17.16], ['tu', 17.28], ['contraseña', 17.52]]],
  [18.10, 18.95, 1620, 96, [['y', 18.10], ['*listo.', 18.38]]],
  [18.98, 20.95, 250, 86, [['Se', 18.98], ['actualiza', 19.22], ['/'], ['*todo', 19.82], ['*junto.', 20.20]]],
  [21.06, 25.45, 230, 92, [['MoonOS', 21.06], ['/'], ['*NUNCA', 21.58], ['/'], ['se', 22.02], ['reinicia', 22.32], ['solo.', 22.70]]],
  [23.34, 25.45, 1500, 66, [['Si', 23.34], ['hace', 23.50], ['falta,', 23.70], ['/'], ['*tú', 24.40], ['*eliges', 24.50], ['*cuándo.', 24.88]]],
  [25.54, 28.95, 300, 76, [['Y', 25.54], ['cuando', 25.70], ['hay', 25.92], ['algo', 26.10], ['nuevo,', 26.36], ['/'],
                           ['te', 26.84], ['llega', 26.98], ['un', 27.14], ['*aviso.', 27.36]]],
  [27.90, 28.95, 1340, 70, [['Así', 27.90], ['no', 28.26], ['se', 28.46], ['te', 28.58], ['pasa.', 28.78]]],
  [28.98, 32.25, 230, 72, [['Al', 28.98], ['terminar,', 29.48], ['te', 30.12], ['muestra', 30.26], ['/'],
                           ['las', 30.54], ['*novedades', 30.80], ['/'], ['de', 31.28], ['la', 31.44], ['versión.', 31.58]]],
  [32.36, 33.40, 800, 130, [['¿Viste', 32.36], ['/'], ['qué', 32.60], ['*fácil?', 32.80]]],
  [33.46, DUR, 600, 84, [['Si', 33.46], ['tienes', 33.64], ['dudas,', 33.92], ['/'], ['únete', 34.64], ['al', 34.80], ['*Discord.', 34.96]]],
  [35.62, DUR, 860, 56, [['El', 35.62], ['link', 35.76], ['está', 36.06], ['en', 36.34], ['mi', 36.46], ['perfil.', 36.66]]],
];

const HTML = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:${W}px;height:${H}px;overflow:hidden;background:#040405;font-family:Inter,sans-serif;color:#f4f3ef}
#cielo{position:absolute;inset:0;background:radial-gradient(ellipse 90% 60% at 50% 42%,#15151b 0%,#09090c 55%,#020203 100%)}
#orbita{position:absolute;left:50%;top:48%;width:1500px;height:1500px;margin:-750px 0 0 -750px;border-radius:50%;
  border:2px solid rgba(255,255,255,.05);box-shadow:inset 0 0 120px rgba(255,159,28,.03)}
#orbita i{position:absolute;left:50%;top:-7px;width:14px;height:14px;margin-left:-7px;border-radius:50%;background:${NARANJA};
  box-shadow:0 0 18px ${NARANJA},0 0 50px rgba(255,159,28,.5)}
#escena{position:absolute;inset:0;perspective:1600px}
.frase{position:absolute;left:60px;right:60px;text-align:center;font-weight:900;line-height:1.06;letter-spacing:-.015em;
  text-shadow:0 3px 0 rgba(0,0,0,.6),0 8px 30px rgba(0,0,0,.7)}
.frase .p{display:inline-block;white-space:pre;will-change:transform,opacity,filter}
.frase .n{color:${NARANJA};text-shadow:0 0 28px rgba(255,159,28,.45),0 3px 0 rgba(0,0,0,.6)}
.ven{position:absolute;left:50%;transform-style:preserve-3d;opacity:0}
.ven img{display:block;width:100%;border-radius:30px;border:1px solid rgba(255,255,255,.14);
  box-shadow:0 40px 90px rgba(0,0,0,.75),0 0 0 10px rgba(255,255,255,.025)}
.ven .nota{position:absolute;left:0;right:0;top:100%;margin-top:22px;text-align:center;font:500 26px Inter;color:#8b8a86;letter-spacing:.02em}
.ven .marca{position:absolute;border:5px solid ${NARANJA};border-radius:18px;opacity:0;
  box-shadow:0 0 30px rgba(255,159,28,.55),inset 0 0 20px rgba(255,159,28,.2)}
#luna{position:absolute;left:50%;top:880px;width:420px;height:420px;margin-left:-210px;border-radius:50%;opacity:0;
  background:radial-gradient(circle,rgba(150,130,255,.30) 0%,rgba(120,100,240,.12) 45%,transparent 70%)}
#luna:before,#luna:after{content:"";position:absolute;inset:40px;border-radius:50%;border:3px solid rgba(190,175,255,.35)}
#luna:after{inset:8px;border-color:rgba(190,175,255,.14)}
#luna i{position:absolute;left:105px;top:105px;width:210px;height:210px;border-radius:50%;
  box-shadow:inset -58px 30px 0 0 #f1edff;transform:rotate(-12deg);filter:drop-shadow(0 0 30px rgba(220,210,255,.6))}
.tecla{position:absolute;top:640px;height:300px;border-radius:44px;background:linear-gradient(#26262c,#141418);
  border:3px solid #3a3a42;box-shadow:0 22px 0 #0b0b0e,0 40px 70px rgba(0,0,0,.7);display:flex;align-items:center;justify-content:center;
  font-weight:900;color:#f4f3ef;opacity:0}
#mas{position:absolute;top:720px;left:0;right:0;text-align:center;font:900 120px Inter;color:#76757a;opacity:0}
#escrito{position:absolute;top:560px;left:60px;right:60px;text-align:center;font:italic 800 70px Inter;color:#f4f3ef;opacity:0}
#escrito b{display:inline-block;width:6px;height:70px;margin-left:6px;vertical-align:-12px;background:${NARANJA}}
#clave{position:absolute;top:1480px;left:50%;width:640px;height:118px;margin-left:-320px;border-radius:60px;opacity:0;
  background:#141418;border:3px solid #3a3a42;display:flex;align-items:center;justify-content:center;gap:22px}
#clave i{width:30px;height:30px;border-radius:50%;background:#f4f3ef;opacity:0}
#clic{position:absolute;width:200px;height:200px;margin:-100px 0 0 -100px;border-radius:50%;border:6px solid ${NARANJA};opacity:0}
#aviso{position:absolute;left:70px;right:70px;top:760px;border-radius:34px;padding:40px 44px 36px;opacity:0;
  background:linear-gradient(160deg,#23214a,#141230);border:1px solid rgba(190,170,255,.28);
  box-shadow:0 40px 90px rgba(0,0,0,.75)}
#aviso .app{font:700 28px Inter;color:#b9a8ff;letter-spacing:.14em;text-transform:uppercase;display:flex;align-items:center;gap:16px}
#aviso .app span{width:40px;height:40px;border-radius:12px;background:#3a3470;display:flex;align-items:center;justify-content:center;font-size:24px;color:#efeaff}
#aviso h3{font:800 46px Inter;margin:26px 0 12px;color:#f3f0ff}
#aviso p{font:400 34px/1.35 Inter;color:#cfc8ee}
#aviso .bot{display:flex;gap:20px;margin-top:32px}
#aviso .bot div{flex:1;text-align:center;padding:22px 0;border-radius:20px;font:700 32px Inter;background:#2b2858;color:#e6e0ff}
#aviso .bot div:first-child{background:#a493ff;color:#120f2a}
#fin{position:absolute;left:0;right:0;top:1150px;text-align:center;opacity:0}
#fin .web{font:900 78px Inter;letter-spacing:-.01em}
#fin .web em{font-style:normal;color:${NARANJA}}
#fin .beta{margin-top:18px;font:600 30px Inter;color:#8b8a86;letter-spacing:.2em}
</style></head><body>
<div id="cielo"></div><div id="orbita"><i></i></div>
<div id="escena">
  <div id="luna"><i></i></div>
  <div class="tecla" id="super" style="left:60px;width:440px;font-size:92px;letter-spacing:.06em">SUPER</div>
  <div id="mas">+</div>
  <div class="tecla" id="jota" style="left:620px;width:300px;font-size:150px">J</div>
  <div id="escrito"><span></span><b></b></div>
  <div class="ven" id="v-luna" style="width:1000px;top:820px;margin-left:-500px"><img src="${IMGS['luna']}"></div>
  <div class="ven" id="v-act" style="width:960px;top:470px;margin-left:-480px">
    <img id="act-img" src="${IMGS['act-buscando']}">
    <div class="marca" id="m-sis" style="left:4.2%;top:48.6%;width:91.6%;height:26.4%"></div>
    <div class="marca" id="m-apps" style="left:4.2%;top:74.6%;width:91.6%;height:11.6%"></div>
    <div class="marca" id="m-boton" style="left:70.2%;top:25.3%;width:24.8%;height:9.8%"></div>
    <div class="marca" id="m-reini" style="left:71.6%;top:24.8%;width:23.4%;height:9.8%"></div>
    <div class="nota">Captura real de la app · datos de ejemplo</div>
  </div>
  <div id="clic"></div>
  <div id="clave">${'<i></i>'.repeat(8)}</div>
  <div id="aviso"><div class="app"><span>☾</span>MoonOS</div><h3>Actualizaciones de MoonOS</h3>
    <p>Hay 8 actualizaciones para tu PC. Puedes seguir usando el PC mientras se instalan.</p>
    <div class="bot"><div>Actualizar ahora</div><div>Más tarde</div></div></div>
  <div class="ven" id="v-nov" style="width:900px;top:640px;margin-left:-450px"><img src="${IMGS['novedades']}"></div>
  <div id="frases"></div>
  <div id="fin"><div class="web">moonoslinux<em>.com</em></div><div class="beta">GRATIS · EN BETA</div></div>
</div>
<script>
const FRASES = ${JSON.stringify(FRASES)};
const IMGS = ${JSON.stringify({ hay: IMGS['act-hay'], buscando: IMGS['act-buscando'], a1: IMGS['act-actualizando1'],
                                a2: IMGS['act-actualizando2'], a3: IMGS['act-actualizando3'], listo: IMGS['act-listo'] })};
const $ = (s) => document.querySelector(s);
const cl = (x) => Math.max(0, Math.min(1, x));
const suave = (x) => { x = cl(x); return x * x * (3 - 2 * x); };
const salida = (x) => { x = cl(x); return 1 - Math.pow(1 - x, 3); };
const resorte = (x) => { x = cl(x); return 1 - Math.cos(x * 9) * Math.exp(-x * 6); };
// visible entre a y b, con entrada y salida suaves
const tramo = (t, a, b, e = 0.25, s = 0.22) => Math.min(suave((t - a) / e), suave((b - t) / s));

// frases: se arman una vez
const cont = $('#frases');
const NODOS = FRASES.map(([a, b, y, tam, palabras]) => {
  const d = document.createElement('div'); d.className = 'frase'; d.style.top = y + 'px'; d.style.fontSize = tam + 'px';
  const ps = [];
  for (const [txt, tt] of palabras) {
    if (txt === '/') { d.appendChild(document.createElement('br')); continue; }
    const s = document.createElement('span'); s.className = 'p' + (txt.startsWith('*') ? ' n' : '');
    s.textContent = txt.replace('*', '');
    d.appendChild(s); d.appendChild(document.createTextNode(' ')); ps.push([s, tt]);
  }
  cont.appendChild(d); return { d, a, b, ps };
});


function ventana(el, t, a, b, opc = {}) {
  const v = tramo(t, a, b, 0.45, 0.3);
  const ent = salida((t - a) / 0.7);
  const flot = Math.sin(t * 1.3) * 6;
  const ry = (opc.ry || -9) * (1 - ent) + Math.sin(t * 0.8) * 3;
  const rx = 10 * (1 - ent) + Math.cos(t * 0.9) * 2;
  const z = opc.z || 0;
  el.style.opacity = v;
  el.style.transform = 'translateY(' + ((1 - ent) * 160 + flot) + 'px) translateZ(' + z + 'px) rotateX(' + rx + 'deg) rotateY(' + ry + 'deg)';
}

function pintar(t) {
  // órbita que gira despacio (la luna da la vuelta durante el video)
  $('#orbita').style.transform = 'rotate(' + (t * 9.3) + 'deg)';

  for (const { d, a, b, ps } of NODOS) {
    const v = tramo(t, a - 0.05, b, 0.12, 0.2);
    d.style.opacity = v;
    if (v <= 0) continue;
    for (const [s, tt] of ps) {
      const x = (t - tt + 0.06) / 0.32;
      s.style.opacity = suave(x * 1.6);
      s.style.transform = 'translateY(' + ((1 - salida(x)) * 46) + 'px) scale(' + (0.86 + 0.14 * resorte(x)) + ')';
      s.style.filter = 'blur(' + ((1 - suave(x)) * 10) + 'px)';
    }
  }

  // la luna de Luna (sale de la captura real)
  const lv = tramo(t, 3.9, 5.55, 0.4, 0.25);
  $('#luna').style.opacity = lv;
  const lz = 0.7 + 0.3 * resorte((t - 3.95) / 0.9);
  $('#luna').style.transform = 'scale(' + (lz * 1.4) + ') rotate(' + (Math.sin(t * 2) * 4) + 'deg)';
  
  // teclas Super + J
  const pulsa = (el, tt) => {
    el.style.opacity = tramo(t, tt - 0.25, 8.0, 0.2, 0.25);
    const ab = t >= tt && t < tt + 0.35 ? 1 - Math.abs((t - tt) / 0.175 - 1) : 0;
    el.style.transform = 'translateY(' + (ab * 18 + (1 - salida((t - tt + 0.25) / 0.4)) * 80) + 'px)';
    el.style.boxShadow = '0 ' + (22 - ab * 18) + 'px 0 #0b0b0e,0 40px 70px rgba(0,0,0,.7)' + (t > tt ? ',0 0 60px rgba(255,159,28,' + (0.45 * tramo(t, tt, 8.0, 0.1, 0.25)) + ')' : '');
    el.style.borderColor = t > tt ? '${NARANJA}' : '#3a3a42';
  };
  pulsa($('#super'), 6.12); pulsa($('#jota'), 6.78);
  $('#mas').style.opacity = tramo(t, 6.45, 8.0, 0.15, 0.25);

  // «actualiza el sistema» escrito letra por letra mientras lo dice
  const frase = '«actualiza el sistema»';
  const n = Math.round(frase.length * cl((t - 8.3) / 1.55));
  $('#escrito span').textContent = frase.slice(0, n);
  $('#escrito').style.opacity = tramo(t, 8.25, 10.15, 0.12, 0.2);
  $('#escrito b').style.opacity = (Math.floor(t * 3) % 2 === 0 || n < frase.length) ? 1 : 0;

  // Luna responde (captura real)
  ventana($('#v-luna'), t, 9.35, 10.2, { ry: 10 });

  // Actualizaciones: buscando → hay → (botón) → actualizando → listo
  const img = $('#act-img');
  let src = IMGS.buscando;
  if (t >= 11.6) src = IMGS.hay;
  if (t >= 19.0) src = IMGS.a1;
  if (t >= 19.6) src = IMGS.a2;
  if (t >= 20.15) src = IMGS.a3;
  if (t >= 20.65) src = IMGS.listo;
  if (img.getAttribute('src') !== src) img.setAttribute('src', src);
  const va = $('#v-act');
  ventana(va, t, 10.35, 25.45);
  // acercamiento al botón «Actualizar ahora» y vuelta
  const zoom = suave((t - 15.4) / 0.6) * (1 - suave((t - 18.55) / 0.5));
  const base = va.style.transform;
  va.style.transformOrigin = '82% 30%';
  va.style.transform = base + ' translate(' + (zoom * -120) + 'px,' + (zoom * 250) + 'px) scale(' + (1 + zoom * 0.95) + ')';
  va.querySelector('.nota').style.opacity = 1 - zoom;
  const osc = suave((t - 17.05) / 0.3) * (1 - suave((t - 18.6) / 0.3));
  va.style.filter = 'brightness(' + (1 - osc * 0.72) + ')';
  // en «nunca se reinicia» la ventana se aleja un poco para dejar lugar al texto
  const lejos = suave((t - 20.9) / 0.5);
  if (lejos > 0) va.style.transform += ' translateY(' + (lejos * 160) + 'px) scale(' + (1 - lejos * 0.12) + ')';
  $('#m-sis').style.opacity = tramo(t, 12.70, 13.70, 0.15, 0.2);
  $('#m-apps').style.opacity = tramo(t, 13.70, 15.30, 0.15, 0.25);
  $('#m-boton').style.opacity = tramo(t, 15.85, 18.55, 0.15, 0.3);
  $('#m-reini').style.opacity = tramo(t, 23.40, 25.45, 0.2, 0.25);
  // clic en el botón
  const c = (t - 16.2) / 0.55;
  const clic = $('#clic');
  clic.style.opacity = c > 0 && c < 1 ? 1 - c : 0;
  const r = va.getBoundingClientRect();
  clic.style.left = (r.left + r.width * 0.826) + 'px'; clic.style.top = (r.top + r.height * 0.302) + 'px';
  clic.style.transform = 'scale(' + (0.3 + c * 1.2) + ')';

  // contraseña: puntos que aparecen uno por uno
  $('#clave').style.opacity = tramo(t, 17.35, 18.95, 0.2, 0.2);
  document.querySelectorAll('#clave i').forEach((p, i) => { p.style.opacity = t > 17.55 + i * 0.08 ? 1 : 0; });

  // aviso que llega
  const av = $('#aviso');
  const e = resorte((t - 26.25) / 0.9);
  av.style.opacity = tramo(t, 26.25, 28.95, 0.2, 0.25);
  av.style.transform = 'translateY(' + ((1 - e) * -420) + 'px) rotateX(' + (Math.sin(t * 1.1) * 3) + 'deg)';

  // novedades
  ventana($('#v-nov'), t, 29.4, 32.25, { ry: -12 });

  // cierre
  const f = $('#fin');
  f.style.opacity = tramo(t, 36.0, DUR + 1, 0.5, 0.1);
  f.style.transform = 'translateY(' + ((1 - salida((t - 36.0) / 0.8)) * 60) + 'px)';
  $('#luna').style.opacity = Math.max(lv, tramo(t, 35.9, DUR + 1, 0.6, 0.1));
  if (t > 33.0) {
    const k = salida((t - 35.9) / 1.2);
    $('#luna').style.top = '110px';
    $('#luna').style.transform = 'translateY(' + ((1 - k) * 50) + 'px) scale(' + (0.7 + 0.08 * k) + ')';
  } else {
    $('#luna').style.top = '880px';
  }
}
const DUR = ${DUR};
window.pintar = pintar;
</script></body></html>`;

(async () => {
  const navegador = await chromium.launch();
  const pagina = await navegador.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await pagina.setContent(HTML);
  await pagina.evaluate(() => document.fonts.ready);

  if (BOCETOS) {
    fs.mkdirSync(SALIDA, { recursive: true });
    for (const t of (args[3] || '1,4,7,9.8,12,13.9,16.4,17.8,19.7,22,24.5,27,30,32.8,37').split(',').map(Number)) {
      await pagina.evaluate((x) => window.pintar(x), t);
      await pagina.screenshot({ path: path.join(SALIDA, `t${t.toFixed(1)}.png`) });
    }
    await navegador.close();
    return;
  }

  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-i', VOZ, '-filter_complex', '[1:a]apad,atrim=0:' + DUR + ',afade=t=out:st=' + (DUR - 0.6) + ':d=0.6[a]',
    '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', String(DUR), SALIDA], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = Math.round(DUR * FPS);
  for (let i = 0; i < total; i++) {
    await pagina.evaluate((x) => window.pintar(x), i / FPS);
    const foto = await pagina.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(foto)) await new Promise((r) => ff.stdin.once('drain', r));
    if (i % 150 === 0) console.log(`cuadro ${i}/${total}`);
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  await navegador.close();
  console.log('listo:', SALIDA);
})();
