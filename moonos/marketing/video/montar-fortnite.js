// Video vertical «Fortnite en MoonOS: cómo vamos» (TikTok, 1080×1920), sin voz: diseño en movimiento
// cortado al ritmo de la música (audio que manda el dueño, ~17 s: intro suave con golpes sueltos y la
// música fuerte desde los 4,98 s).
//
// Escenas: preguntas tipo máquina de escribir con fallas de pantalla → MoonOS de golpe → la cadena de
// arranque (firmware → GRUB → kernel → MoonOS) verificándose eslabón por eslabón → pruebas reales (el
// firmware rechaza el arranque sin firmar / arranca con Secure Boot) → lista de lo que pide el antitrampas
// (hecho y pendiente) → «sin trucos» → la llave de MoonOS como siguiente paso → cierre.
//
// Imágenes: capturas REALES de la prueba de Secure Boot (moonos/test-results/secureboot-uefi). Si no
// están, usa capturas del arranque normal SOLO como borrador (con aviso en pantalla: no publicar).
// Sin logos, imágenes ni música de Fortnite o de Epic: el nombre va solo en texto, con la línea de marcas.
// No dice que Fortnite ya funcione en MoonOS (todavía no funciona).
//
// Uso: node montar-fortnite.js <audio> <salida.mp4>
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const [AUDIO, SALIDA] = process.argv.slice(2);
if (!AUDIO || !SALIDA) { console.error('Uso: node montar-fortnite.js <audio> <salida.mp4>'); process.exit(2); }
const W = 1080, H = 1920, FPS = 30, DUR = 17.0;
const RES = path.join(__dirname, '../../test-results');
const SB = path.join(RES, 'secureboot-uefi');

// Golpes de la música (medidos en el audio, segundos)
const G = {
  preguntas: [0.76, 2.16, 3.40, 4.28],        // intro: una frase por golpe
  blanco: 4.50,                                 // falla de pantalla hasta el silencio
  drop: 4.98,                                   // entra la música: MoonOS de golpe
  cadena: 6.22, eslabones: [7.10, 7.84, 8.52, 9.04],
  control: 9.04 + 0.30, arranca: 10.28,
  lista: 11.16, casillas: [11.34, 11.86, 12.04, 12.40, 12.74, 13.02],
  trucos: 13.10, llave: 14.16, fin: 15.92,
};

function img(ruta) {
  return 'data:image/' + (ruta.endsWith('.png') ? 'png' : 'jpeg') + ';base64,' + fs.readFileSync(ruta).toString('base64');
}
function lista(dir, re) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir).filter(f => re.test(f))
    .sort((a, b) => parseInt(a.match(/(\d+)s/)[1]) - parseInt(b.match(/(\d+)s/)[1])).map(f => path.join(dir, f));
}
const sbArranque = lista(SB, /^sb-disco-\d+s\.png$/);
const sbControl = lista(SB, /^sb-control-\d+s\.png$/);
const BORRADOR = sbArranque.length === 0 || sbControl.length === 0;
const respaldo = lista(path.join(RES, 'calamares-uefi'), /^5-disco-\d+s\.png$/);
const arr = sbArranque.length ? sbArranque : respaldo;
const ARRANQUE = img(arr[arr.length - 1]);                         // la pantalla de inicio (SDDM)
const CONTROL = img((sbControl.length ? sbControl : respaldo)[sbControl.length ? sbControl.length - 1 : 0]);
const leeDual = path.join(RES, 'secureboot-dual-uefi', 'LEEME.txt');
const DUAL_OK = fs.existsSync(leeDual) && /windows:ok/.test(fs.readFileSync(leeDual, 'utf8'));
if (BORRADOR) console.warn('BORRADOR: faltan las capturas de secureboot-uefi; no publicar este video.');
if (!DUAL_OK) console.warn('El arranque doble con Windows va como «pendiente»: la prueba secureboot-dual-uefi no pasó (o no está).');

const CASILLAS = [
  ['Secure Boot encendido', true],
  ['GRUB y kernel firmados', true],
  ['Arranque doble con Windows', DUAL_OK],
  ['Llave reconocida por Epic', false],
  ['Módulos del kernel firmados', false],
  ['TPM 2.0 y arranque medido', false],
];
const HECHAS = CASILLAS.filter(c => c[1]).length;

const LUNA = (id, tam) => `<svg viewBox="-100 -100 200 200" style="width:${tam}px;height:${tam}px;overflow:visible"><defs>
  <radialGradient id="br${id}"><stop offset="0" stop-color="#b9a9ff" stop-opacity=".5"/><stop offset="1" stop-color="#b9a9ff" stop-opacity="0"/></radialGradient>
  <mask id="m${id}"><rect x="-100" y="-100" width="200" height="200" fill="#fff"/><circle cx="34" cy="-22" r="62" fill="#000"/></mask></defs>
  <circle class="halo" r="96" fill="url(#br${id})"/><circle r="64" fill="#f1edff" mask="url(#m${id})"/></svg>`;

const HTML = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}
html,body{width:${W}px;height:${H}px;background:#000;overflow:hidden;font-family:Inter,"DejaVu Sans",sans-serif;color:#f3f1ff}
.capa{position:absolute;inset:0;opacity:0}
.centro{display:flex;flex-direction:column;align-items:center;justify-content:center}
.mono{font-family:"DejaVu Sans Mono",monospace;letter-spacing:.12em;text-transform:uppercase}
.d{font-family:"Inter Display",Inter;font-weight:800}
#ruido{position:absolute;inset:0;z-index:7;pointer-events:none}
#flash{position:absolute;inset:0;background:#fff;opacity:0;z-index:8}
#hud{position:absolute;inset:0;z-index:6;pointer-events:none;font-size:18px;color:#6d6896}
#hud div{position:absolute}
#borrador{position:absolute;top:40px;left:0;right:0;text-align:center;z-index:10;color:#ff5d6c;font:700 28px Inter}
.lila{color:#b9a9ff}.verde{color:#7be3b0}.rojo{color:#ff5d6c}
/* intro */
#pregunta{position:absolute;left:0;right:0;top:880px;text-align:center;font:600 64px "DejaVu Sans Mono",monospace;letter-spacing:-.01em}
#cursor{display:inline-block;width:.55em;height:.9em;background:#f3f1ff;vertical-align:-.1em;margin-left:.08em}
/* drop */
#drop .titulo{margin-top:40px;font-size:150px;letter-spacing:.06em;line-height:1}
#drop .sub{margin-top:30px;font-size:24px;color:#a19cc8}
/* cadena */
#cadena .enc{position:absolute;left:80px;top:250px}
.nodo{position:absolute;left:110px;width:860px;height:170px;border-radius:22px;border:2px solid #2a2744;background:#0b0a16;
  display:flex;align-items:center;padding:0 40px;gap:34px}
.nodo .ic{width:84px;height:84px;border-radius:20px;background:#15132a;display:flex;align-items:center;justify-content:center;font-size:44px}
.nodo .tx b{display:block;font:700 44px Inter}
.nodo .tx span{font-size:20px;color:#8d88b5}
.nodo .ok{margin-left:auto;font-size:22px;color:#7be3b0;opacity:0}
#linea{position:absolute;left:150px;width:6px;top:600px;background:linear-gradient(#b9a9ff,#7be3b0);border-radius:3px;transform-origin:top}
/* pantallas */
.escena3d{perspective:1700px}
.pantalla{position:absolute;left:50%;top:760px;width:980px;height:551px;margin-left:-490px;border-radius:16px;overflow:hidden;
  box-shadow:0 60px 140px rgba(0,0,0,.9),0 0 0 2px rgba(255,255,255,.07);background:#000}
.pantalla img{width:100%;height:100%;object-fit:cover}
.sello{position:absolute;left:50%;top:1020px;transform:translateX(-50%) rotate(-8deg);border:6px solid;border-radius:14px;padding:14px 34px;
  font:900 74px "Inter Display",Inter;letter-spacing:.04em;white-space:nowrap;opacity:0}
.enc .rot{font-size:22px;color:#8d88b5;margin-bottom:16px}
.enc h2{font:800 84px/1.04 "Inter Display",Inter}
/* lista */
#lista .enc{position:absolute;left:80px;top:300px}
.casilla{position:absolute;width:445px;height:230px;border-radius:22px;padding:30px;opacity:0;display:flex;flex-direction:column;justify-content:space-between}
.casilla.si{background:#0f1d18;border:2px solid #2e6b52}
.casilla.no{background:#0b0a14;border:2px dashed #3a3560}
.casilla .marca{font-size:22px}
.casilla.si .marca{color:#7be3b0}.casilla.no .marca{color:#8d88b5}
.casilla b{font:700 38px/1.15 Inter}
#barra{position:absolute;left:80px;right:80px;top:1500px;height:14px;border-radius:7px;background:#1a1830;overflow:hidden}
#barra i{display:block;height:100%;width:0;background:linear-gradient(90deg,#7be3b0,#b9a9ff)}
#cuenta{position:absolute;left:80px;top:1535px;font-size:24px;color:#a19cc8}
/* trucos, llave, fin */
#trucos p{font:900 122px/1 "Inter Display",Inter;text-align:center}
#llave .enc{position:absolute;left:80px;right:80px;top:1180px}
#fin .disc{position:absolute;bottom:110px;left:70px;right:70px;text-align:center;font-size:20px;color:#6f6a96;line-height:1.6}
</style></head><body>
<canvas id="ruido" width="${W}" height="${H}"></canvas><div id="flash"></div>
<div id="hud" class="mono">
  <div style="top:120px;left:70px" id="rec">● REC · DIARIO 001</div>
  <div style="top:120px;right:70px" id="tc">00:00:00</div>
  <div style="bottom:150px;left:70px" id="estadoSB">SECURE BOOT · ——</div>
  <div style="bottom:150px;right:70px">MOONOS · DIC 2026</div>
</div>
${BORRADOR ? '<div id="borrador">BORRADOR · imágenes provisorias · no publicar</div>' : ''}

<div id="intro" class="capa"><div id="pregunta"><span id="ptexto"></span><span id="cursor"></span></div></div>

<div id="drop" class="capa centro">${LUNA('a', 360)}
  <div class="titulo d">MOONOS</div>
  <div class="sub mono">diario de desarrollo · fortnite en linux</div>
</div>

<div id="cadena" class="capa">
  <div class="enc"><div class="rot mono">secure boot · cómo arranca ahora</div><h2>La cadena<br>de arranque</h2></div>
  <div id="linea"></div>
  ${[['⚡', 'Firmware UEFI', 'llaves de Microsoft + llaves de MoonOS'], ['◆', 'GRUB', 'firmado · revisado por el firmware'],
     ['◉', 'Kernel linux-zen', 'firmado · se vuelve a firmar al actualizar'], ['☾', 'MoonOS', 'arranca con Secure Boot encendido']]
    .map((n, i) => `<div class="nodo" id="n${i}" style="top:${600 + i * 250}px"><div class="ic">${n[0]}</div>
      <div class="tx"><b>${n[1]}</b><span>${n[2]}</span></div><div class="ok mono">✓ verificado</div></div>`).join('')}
</div>

<div id="pruebas" class="capa escena3d">
  <div class="enc" style="position:absolute;left:80px;top:300px"><div class="rot mono" id="rotP">prueba · máquina virtual · uefi</div>
    <h2 id="h2P">Antes</h2></div>
  <div class="pantalla" id="pant"><img id="imgControl" src="${CONTROL}"><img id="imgArranca" src="${ARRANQUE}" style="position:absolute;inset:0;opacity:0"></div>
  <div class="sello rojo" id="selloNo">SIN FIRMA: RECHAZADO</div>
  <div class="sello verde" id="selloSi">ARRANCA ✓</div>
  <div class="mono" id="pieP" style="position:absolute;left:80px;right:80px;top:1440px;font-size:22px;color:#8d88b5;text-align:center"></div>
</div>

<div id="lista" class="capa">
  <div class="enc"><div class="rot mono">lo que pide easy anti-cheat linux v2</div><h2>¿Cuánto<br>falta?</h2></div>
  ${CASILLAS.map((c, i) => `<div class="casilla ${c[1] ? 'si' : 'no'}" style="left:${i % 2 ? 555 : 80}px;top:${690 + Math.floor(i / 2) * 260}px">
    <div class="marca mono">${c[1] ? '✓ listo' : '○ pendiente'}</div><b>${c[0]}</b></div>`).join('')}
  <div id="barra"><i></i></div><div id="cuenta" class="mono">${HECHAS} de ${CASILLAS.length} · en pruebas</div>
</div>

<div id="trucos" class="capa centro"><p>SIN<br>TRUCOS<br><span class="lila">CONTRA EL<br>ANTITRAMPAS</span></p></div>

<div id="llave" class="capa">
  <svg viewBox="0 0 600 300" style="position:absolute;left:140px;top:640px;width:800px;overflow:visible">
    <g fill="none" stroke="#b9a9ff" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" id="trazo">
      <circle cx="140" cy="150" r="90"/><circle cx="140" cy="150" r="34"/>
      <path d="M230 150 H540 M470 150 v56 M520 150 v40 M400 150 v36"/></g></svg>
  <div class="enc"><div class="rot mono">siguiente paso</div><h2>La llave oficial<br>de <span class="lila">MoonOS</span></h2>
    <div style="margin-top:26px;font-size:30px;color:#a19cc8;line-height:1.4">reconocida por Epic, con el kernel<br>y sus módulos firmados</div></div>
</div>

<div id="fin" class="capa centro">${LUNA('b', 230)}
  <div class="d" style="margin-top:34px;font-size:84px;letter-spacing:.12em">MOONOS</div>
  <div style="margin-top:26px;font-size:34px;color:#cfc9ff">Te contamos cómo avanza</div>
  <div class="mono" style="margin-top:14px;font-size:22px;color:#8d88b5">discord en el perfil · moonoslinux.com</div>
  <div class="disc">Fortnite todavía no funciona en MoonOS.<br>Fortnite es una marca de Epic Games. MoonOS no está afiliado a Epic Games.</div>
</div>

<script>
const G = ${JSON.stringify(G)}, DUR = ${DUR}, FPS = ${FPS};
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const pr = (t, a, b) => cl((t - a) / (b - a));
const suave = x => x * x * (3 - 2 * x), sale = x => 1 - Math.pow(1 - x, 3);
const rebote = x => { const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const $ = id => document.getElementById(id);
const vis = (t, a, b, fin = .12, fout = .12) => Math.min(pr(t, a, a + fin), 1 - pr(t, b - fout, b));
function azar(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let x = Math.imul(s ^ s >>> 15, 1 | s); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; }; }
const cortes = [G.drop, G.cadena, G.control, G.arranca, G.lista, G.trucos, G.llave, G.fin];
const PREG = ['¿Fortnite en Linux?', '¿Con Secure Boot?', '¿En MoonOS?', 'Estamos en eso.'];
const ctx = $('ruido').getContext('2d');

function fallas(t, f) {   // barras horizontales de «señal rota» (siempre las mismas para el mismo cuadro)
  let g = 0;
  for (const c of cortes) if (t >= c) g = Math.max(g, 1 - pr(t, c, c + .16));
  G.preguntas.forEach(p => { g = Math.max(g, .55 * (1 - pr(t, p, p + .12)) * (t >= p ? 1 : 0)); });
  if (t >= G.blanco && t < G.drop) g = Math.max(g, .4 + .6 * pr(t, G.blanco, G.drop));
  ctx.clearRect(0, 0, ${W}, ${H});
  // grano fino siempre
  const r = azar(f * 7919 + 1);
  ctx.fillStyle = 'rgba(255,255,255,.035)';
  for (let i = 0; i < 900; i++) ctx.fillRect(r() * ${W}, r() * ${H}, 2, 2);
  if (g <= .02) return;
  const n = Math.floor(4 + 26 * g);
  for (let i = 0; i < n; i++) {
    const y = r() * ${H}, h = 2 + r() * (8 + 60 * g), x = r() * ${W} * .6, w = ${W} * (.2 + r() * .8);
    ctx.fillStyle = r() < .5 ? 'rgba(255,255,255,' + (.25 + .6 * g * r()) + ')' : 'rgba(185,169,255,' + (.2 + .5 * g * r()) + ')';
    ctx.fillRect(x, y, w, h);
  }
}

function pintar(t) {
  const f = Math.round(t * FPS);
  fallas(t, f);
  const s = Math.floor(t), fr = f % FPS;
  $('tc').textContent = '00:' + String(s).padStart(2, '0') + ':' + String(fr).padStart(2, '0');
  $('rec').style.opacity = (Math.floor(t * 2) % 2) ? .45 : 1;
  $('estadoSB').innerHTML = t < G.cadena ? 'SECURE BOOT · ——' : t < G.control ? 'SECURE BOOT · VERIFICANDO' : t < G.arranca ? 'SECURE BOOT · <span class="rojo">SIN FIRMA</span>' : 'SECURE BOOT · <span class="verde">ON</span>';
  $('hud').style.opacity = t < G.fin ? 1 : 1 - pr(t, G.fin, G.fin + .3);

  // intro: preguntas que se escriben
  $('intro').style.opacity = t < G.drop ? 1 : 0;
  let k = -1; G.preguntas.forEach((p, i) => { if (t >= p) k = i; });
  if (k >= 0) {
    const txt = PREG[k], letras = Math.floor(cl((t - G.preguntas[k]) / .025, 0, txt.length));
    $('ptexto').textContent = txt.slice(0, letras);
    $('ptexto').className = k === 3 ? 'lila' : '';
  } else $('ptexto').textContent = '';
  $('cursor').style.opacity = (Math.floor(t * 3) % 2) ? 0 : 1;
  $('pregunta').style.transform = 'translateX(' + ((t >= G.blanco && t < G.drop) ? (azar(f)() - .5) * 60 : 0) + 'px)';
  $('flash').style.opacity = t >= G.blanco && t < G.drop ? .15 + .85 * Math.pow(pr(t, G.blanco + .25, G.drop), 2) : 0;

  // drop: MoonOS de golpe (sale del blanco)
  if (t >= G.drop) $('flash').style.opacity = .95 * (1 - pr(t, G.drop, G.drop + .22));
  $('drop').style.opacity = vis(t, G.drop, G.cadena, .01, .1);
  const pd = pr(t, G.drop, G.drop + .5);
  $('drop').style.transform = 'scale(' + (1.25 - .25 * sale(pd) - .03 * pr(t, G.drop + .5, G.cadena)) + ')';
  document.querySelectorAll('.halo').forEach(h => h.setAttribute('r', 80 + 16 * Math.sin(t * 9)));

  // cadena de arranque
  $('cadena').style.opacity = vis(t, G.cadena, G.control, .08, .1);
  const ultima = G.eslabones[G.eslabones.length - 1];
  $('linea').style.height = (750 * sale(pr(t, G.cadena + .2, ultima))) + 'px';
  G.eslabones.forEach((e, i) => {
    const n = $('n' + i), p = pr(t, e, e + .2), entra = sale(pr(t, G.cadena + .08 * i, G.cadena + .08 * i + .4));
    n.style.opacity = .25 + .75 * Math.max(entra * .45, p);
    n.style.transform = 'translateX(' + (60 * (1 - entra)) + 'px) scale(' + (1 + .04 * (1 - pr(t, e, e + .25)) * (t >= e ? 1 : 0)) + ')';
    n.style.borderColor = p > 0 ? 'rgba(123,227,176,' + (.35 + .5 * p) + ')' : '#2a2744';
    n.querySelector('.ok').style.opacity = p;
  });

  // pruebas: antes (rechazado) → después (arranca)
  $('pruebas').style.opacity = vis(t, G.control, G.lista, .05, .1);
  const antes = t < G.arranca;
  $('h2P').innerHTML = antes ? 'Sin firmar,<br><span class="rojo">no arranca</span>' : 'Firmado,<br><span class="verde">arranca</span>';
  $('rotP').textContent = antes ? 'prueba · secure boot encendido' : 'después de moonos-secureboot';
  $('pieP').textContent = antes ? 'el firmware bloquea un gestor de arranque sin firmar' : 'hasta la pantalla de inicio · en pruebas, todavía no publicado';
  $('imgArranca').style.opacity = antes ? 0 : 1;
  const pp = antes ? pr(t, G.control, G.arranca) : pr(t, G.arranca, G.lista);
  $('pant').style.transform = 'rotateY(' + (antes ? -18 + 10 * sale(pp) : 16 - 12 * sale(pp)) + 'deg) rotateX(5deg) translateZ(' + (-120 + 90 * sale(pp)) + 'px)';
  const sello = (el, a) => { const p = pr(t, a, a + .18); el.style.opacity = p * (antes === (el.id === 'selloNo') ? 1 : 0);
    el.style.transform = 'translateX(-50%) rotate(-8deg) scale(' + (1.8 - .8 * sale(p)) + ')'; };
  sello($('selloNo'), G.control + .45); sello($('selloSi'), G.arranca + .3);

  // lista de lo que pide el antitrampas
  $('lista').style.opacity = vis(t, G.lista, G.trucos, .06, .08);
  document.querySelectorAll('.casilla').forEach((c, i) => {
    const p = pr(t, G.casillas[i], G.casillas[i] + .22); c.style.opacity = p;
    c.style.transform = 'scale(' + (0.7 + .3 * rebote(p)) + ')';
  });
  const hechas = [...document.querySelectorAll('.casilla')].filter((c, i) => c.classList.contains('si') && t >= G.casillas[i]).length;
  document.querySelector('#barra i').style.width = (100 * hechas / ${CASILLAS.length}) + '%';

  // sin trucos (cada línea con un golpe)
  $('trucos').style.opacity = vis(t, G.trucos, G.llave, .02, .08);
  $('trucos').style.transform = 'scale(' + (1.12 - .12 * sale(pr(t, G.trucos, G.trucos + .4))) + ')';

  // la llave se dibuja
  $('llave').style.opacity = vis(t, G.llave, G.fin, .08, .1);
  document.querySelectorAll('#trazo > *').forEach((e, i) => {
    const largo = e.getTotalLength ? e.getTotalLength() : 1000;
    e.style.strokeDasharray = largo; e.style.strokeDashoffset = largo * (1 - sale(pr(t, G.llave + .1 * i, G.llave + .1 * i + .9)));
  });

  // cierre
  $('fin').style.opacity = Math.min(sale(pr(t, G.fin, G.fin + .3)), 1 - pr(t, DUR - .3, DUR));
}
</script></body></html>`;

(async () => {
  const navegador = await chromium.launch();
  const pagina = await navegador.newPage({ viewport: { width: W, height: H } });
  await pagina.setContent(HTML, { waitUntil: 'load' });
  await pagina.evaluate(() => document.fonts.ready);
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
  console.log('Listo:', SALIDA, BORRADOR ? '(BORRADOR)' : '');
})();
