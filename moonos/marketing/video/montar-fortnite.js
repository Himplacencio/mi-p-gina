// Video vertical «Fortnite en MoonOS: cómo vamos» (TikTok, 1080×1920), sin voz: textos en pantalla
// cortados al ritmo de la música. Estilo propio de MoonOS (negro de cine, luna que aparece desde la
// oscuridad, pantallas que flotan en 3D y rótulos técnicos chicos).
//
// Imágenes: capturas REALES de la prueba de Secure Boot en máquina virtual
// (moonos/test-results/secureboot-uefi): el firmware rechazando el arranque sin firmar y MoonOS
// arrancando con Secure Boot después de «moonos-secureboot». Si todavía no están, usa capturas del
// arranque normal (calamares-uefi) SOLO como borrador: ese video no se publica.
//
// Sin logos, imágenes ni música de Fortnite o de Epic Games: el nombre va solo en texto y al final la
// línea de marcas. No dice que Fortnite ya funcione en MoonOS (no funciona todavía).
//
// Uso: node montar-fortnite.js <audio> <salida.mp4>
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const [AUDIO, SALIDA] = process.argv.slice(2);
if (!AUDIO || !SALIDA) { console.error('Uso: node montar-fortnite.js <audio> <salida.mp4>'); process.exit(2); }
const W = 1080, H = 1920, FPS = 30, DUR = 13.8;
const RES = path.join(__dirname, '../../test-results');
const SB = path.join(RES, 'secureboot-uefi');

// Golpes de la música (medidos en el audio): aquí cambian las escenas y las tomas
const G = { logo: 0, titulo: 2.2, control: 4.4, denegado: 5.38, arranque: 7.2, tomas: [7.2, 7.62, 8.32, 9.16],
            falta: 9.44, items: [9.86, 10.28, 10.98], trucos: 11.66, cierre: 12.52 };

function img(ruta) {
  return 'data:image/' + (ruta.endsWith('.png') ? 'png' : 'jpeg') + ';base64,' + fs.readFileSync(ruta).toString('base64');
}
function primero(...rutas) { return rutas.find(r => r && fs.existsSync(r)); }
function lista(dir, re) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir).filter(f => re.test(f))
    .sort((a, b) => parseInt(a.match(/(\d+)s/)[1]) - parseInt(b.match(/(\d+)s/)[1])).map(f => path.join(dir, f));
}

const sbArranque = lista(SB, /^sb-disco-\d+s\.png$/);
const sbControl = lista(SB, /^sb-control-\d+s\.png$/);
const BORRADOR = sbArranque.length === 0 || sbControl.length === 0;
const respaldo = lista(path.join(RES, 'calamares-uefi'), /^5-disco-\d+s\.png$/);
// tomas del arranque: el menú de GRUB, el kernel cargando y la pantalla de inicio (la última)
const arr = sbArranque.length ? sbArranque : respaldo;
const TOMAS = [arr[1], arr[Math.floor(arr.length * 0.35)], arr[Math.floor(arr.length * 0.6)], arr[arr.length - 1]].map(img);
const CONTROL = img(primero(sbControl[sbControl.length - 1], respaldo[0]));
// el ✓ de «arranque doble» solo si la prueba con Windows (secureboot-dual-uefi) pasó
const leeDual = path.join(RES, 'secureboot-dual-uefi', 'LEEME.txt');
const DUAL_OK = fs.existsSync(leeDual) && /windows:ok/.test(fs.readFileSync(leeDual, 'utf8'));
if (!DUAL_OK) console.warn('Sin el ✓ de arranque doble: la prueba secureboot-dual-uefi no pasó (o no está).');
if (BORRADOR) console.warn('BORRADOR: faltan las capturas de secureboot-uefi; no publicar este video.');

const HTML = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}
html,body{width:${W}px;height:${H}px;background:#000;overflow:hidden;font-family:Inter,"DejaVu Sans",sans-serif;color:#f3f1ff}
.capa{position:absolute;inset:0;opacity:0}
.centro{display:flex;flex-direction:column;align-items:center;justify-content:center}
.mono{font-family:"DejaVu Sans Mono",monospace;letter-spacing:.14em;text-transform:uppercase}
#vineta{position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse 80% 60% at 50% 50%,transparent 70%,rgba(0,0,0,.6));z-index:9}
#flash{position:absolute;inset:0;background:#fff;opacity:0;z-index:8}
#borrador{position:absolute;top:40px;left:40px;z-index:10;color:#ff5d6c;font:700 30px Inter}
/* 1: luna */
#luna svg{width:420px;height:420px;overflow:visible}
#marca{margin-top:46px;font:600 64px "Inter Display",Inter;letter-spacing:.32em;padding-left:.32em}
#bajada{margin-top:22px;font-size:22px;color:#8d88b5}
/* 2: título */
#t1,#t2{font:800 150px/0.95 "Inter Display",Inter;text-align:center}
#t2{color:#b9a9ff}
#t3{margin-top:60px;font-size:24px;color:#9f9ac4;text-align:center;line-height:1.9}
/* 3 y 4: pantallas flotando */
.escena3d{perspective:1600px}
.pantalla{position:absolute;left:50%;top:50%;width:960px;height:540px;margin:-270px 0 0 -480px;border-radius:14px;overflow:hidden;
  box-shadow:0 60px 140px rgba(0,0,0,.9),0 0 0 1px rgba(255,255,255,.08);background:#000}
.pantalla img{width:100%;height:100%;object-fit:cover;position:absolute;inset:0}
.reflejo{position:absolute;inset:0;background:linear-gradient(115deg,rgba(255,255,255,.10),transparent 40%)}
.rotulo{position:absolute;left:80px;font-size:22px;color:#a6a1cc}
.grande{position:absolute;left:80px;font:800 76px/1.05 "Inter Display",Inter}
.rojo{color:#ff5d6c}.verde{color:#7be3b0}
#lineaRoja{position:absolute;left:80px;right:80px;height:3px;background:#ff5d6c;transform-origin:left}
.check{position:absolute;left:80px;font:600 40px Inter;opacity:0}
/* 5: lo que falta */
#falta h2{position:absolute;left:80px;top:560px;font:800 84px/1.05 "Inter Display",Inter}
.item{position:absolute;left:80px;right:80px;font:500 40px/1.3 Inter;opacity:0;padding-left:64px}
.item:before{content:"";position:absolute;left:0;top:10px;width:30px;height:30px;border:3px solid #b9a9ff;border-radius:50%}
/* 6: trucos y cierre */
#trucos p{font:800 92px/1.08 "Inter Display",Inter;text-align:center}
#fin .disc{position:absolute;bottom:120px;left:80px;right:80px;text-align:center;font-size:20px;color:#6f6a96;line-height:1.6}
#fin .dc{margin-top:28px;font-size:30px;color:#cfc9ff}
</style></head><body>
<div id="vineta"></div><div id="flash"></div>
${BORRADOR ? '<div id="borrador">BORRADOR · imágenes provisorias</div>' : ''}

<div id="luna" class="capa centro">
  <svg viewBox="-100 -100 200 200"><defs>
    <radialGradient id="brillo"><stop offset="0" stop-color="#b9a9ff" stop-opacity=".55"/><stop offset="1" stop-color="#b9a9ff" stop-opacity="0"/></radialGradient>
    <mask id="creciente"><rect x="-100" y="-100" width="200" height="200" fill="#fff"/><circle cx="34" cy="-22" r="62" fill="#000"/></mask></defs>
    <circle id="halo" r="98" fill="url(#brillo)"/>
    <circle r="64" fill="#efeaff" mask="url(#creciente)"/>
  </svg>
  <div id="marca">MOONOS</div>
  <div id="bajada" class="mono">diario de desarrollo</div>
</div>

<div id="titulo" class="capa centro">
  <div id="t1">FORTNITE</div><div id="t2">EN LINUX</div>
  <div id="t3" class="mono">beta · diciembre de 2026<br>requiere secure boot</div>
</div>

<div id="control" class="capa escena3d">
  <div class="rotulo mono" style="top:300px">prueba · máquina virtual · uefi</div>
  <div class="grande" style="top:350px">Con Secure Boot,<br><span class="rojo">MoonOS no arrancaba</span></div>
  <div class="pantalla" id="pc"><img src="${CONTROL}"><div class="reflejo"></div></div>
  <div id="lineaRoja" style="top:1390px"></div>
  <div class="rotulo mono rojo" id="denegado" style="top:1420px;opacity:0">el firmware rechaza el arranque sin firmar</div>
</div>

<div id="arranque" class="capa escena3d">
  <div class="rotulo mono" style="top:270px">después de moonos-secureboot</div>
  <div class="grande" style="top:320px">Ahora <span class="verde">arranca</span><br>con Secure Boot</div>
  <div class="pantalla" id="pa">${TOMAS.map((t, i) => `<img id="toma${i}" src="${t}" style="opacity:0">`).join('')}<div class="reflejo"></div></div>
  <div class="check" style="top:1330px"><span class="verde">✓</span> Secure Boot encendido</div>
  <div class="check" style="top:1395px"><span class="verde">✓</span> GRUB y linux-zen firmados</div>
  ${DUAL_OK || BORRADOR ? '<div class="check" style="top:1460px"><span class="verde">✓</span> Arranque doble con Windows</div>' : ''}
  <div class="rotulo mono" style="top:1560px">en pruebas · todavía no publicado</div>
</div>

<div id="falta" class="capa">
  <div class="rotulo mono" style="top:500px">siguiente paso</div>
  <h2>Lo que falta<br>para Fortnite</h2>
  <div class="item" style="top:860px">Llave de MoonOS reconocida por Epic</div>
  <div class="item" style="top:960px">Kernel con todos sus módulos firmados</div>
  <div class="item" style="top:1060px">TPM 2.0 y arranque medido</div>
</div>

<div id="trucos" class="capa centro"><p>Sin trucos<br>contra el<br><span style="color:#b9a9ff">antitrampas.</span></p></div>

<div id="fin" class="capa centro">
  <svg viewBox="-100 -100 200 200" style="width:220px;height:220px"><defs><mask id="c2"><rect x="-100" y="-100" width="200" height="200" fill="#fff"/><circle cx="34" cy="-22" r="62" fill="#000"/></mask></defs>
    <circle r="64" fill="#efeaff" mask="url(#c2)"/></svg>
  <div style="margin-top:34px;font:600 54px Inter;letter-spacing:.3em;padding-left:.3em">MOONOS</div>
  <div class="dc">Te contamos cómo avanza · Discord en el perfil</div>
  <div class="disc">Fortnite es una marca de Epic Games. MoonOS no está afiliado a Epic Games.<br>Fortnite todavía no funciona en MoonOS.</div>
</div>

<script>
const G = ${JSON.stringify(G)};
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const pr = (t, a, b) => cl((t - a) / (b - a));                    // progreso 0→1 entre a y b
const suave = x => x * x * (3 - 2 * x);
const sale = x => 1 - Math.pow(1 - x, 3);
const $ = id => document.getElementById(id);
// visible entre a y b, con fundidos de entrada y salida
const vis = (t, a, b, fin = .18, fout = .18) => Math.min(pr(t, a, a + fin), 1 - pr(t, b - fout, b));
function pintar(t) {
  // 1) la luna aparece desde la oscuridad
  const l = $('luna'); l.style.opacity = vis(t, G.logo, G.titulo, .05, .25);
  const pl = suave(pr(t, .1, 1.7));
  l.querySelector('svg').style.cssText += ';opacity:' + pl + ';filter:blur(' + (14 * (1 - pl)) + 'px);transform:scale(' + (0.9 + .1 * pl) + ')';
  $('halo').setAttribute('r', 70 + 30 * pl + 6 * Math.sin(t * 3));
  $('marca').style.opacity = suave(pr(t, .9, 1.6)); $('marca').style.letterSpacing = (0.5 - .18 * pr(t, .9, 2.2)) + 'em';
  $('bajada').style.opacity = suave(pr(t, 1.5, 1.9));
  // 2) título
  const ti = $('titulo'); ti.style.opacity = vis(t, G.titulo, G.control, .12, .1);
  const pt = pr(t, G.titulo, G.control);
  $('t1').style.transform = 'scale(' + (1.08 - .08 * sale(pt)) + ')'; $('t1').style.letterSpacing = (0.12 - .14 * sale(pt)) + 'em';
  $('t2').style.opacity = suave(pr(t, G.titulo + .55, G.titulo + .8)); $('t2').style.transform = 'translateY(' + (30 * (1 - sale(pr(t, G.titulo + .55, G.titulo + 1)))) + 'px)';
  $('t3').style.opacity = suave(pr(t, G.titulo + 1.2, G.titulo + 1.5));
  // 3) control: la pantalla gira despacio; en el golpe aparece el rechazo
  $('control').style.opacity = vis(t, G.control, G.arranque, .1, .06);
  const pc = pr(t, G.control, G.arranque);
  $('pc').style.transform = 'rotateY(' + (-24 + 14 * sale(pc)) + 'deg) rotateX(6deg) translateZ(' + (-160 + 120 * sale(pc)) + 'px)';
  $('lineaRoja').style.transform = 'scaleX(' + sale(pr(t, G.denegado, G.denegado + .35)) + ')';
  $('denegado').style.opacity = pr(t, G.denegado + .1, G.denegado + .3);
  // golpe fuerte: destello blanco
  $('flash').style.opacity = .9 * (1 - pr(t, G.arranque, G.arranque + .16)) * (t >= G.arranque ? 1 : 0) + .35 * (1 - pr(t, G.denegado, G.denegado + .1)) * (t >= G.denegado ? 1 : 0);
  // 4) arranque con Secure Boot: una toma por golpe
  $('arranque').style.opacity = vis(t, G.arranque, G.falta, .02, .12);
  const pa = pr(t, G.arranque, G.falta);
  $('pa').style.transform = 'rotateY(' + (20 - 16 * sale(pa)) + 'deg) rotateX(4deg) translateZ(' + (-120 + 140 * sale(pa)) + 'px)';
  G.tomas.forEach((g, i) => { $('toma' + i).style.opacity = t >= g && (i === G.tomas.length - 1 || t < G.tomas[i + 1]) ? 1 : 0; });
  document.querySelectorAll('#arranque .check').forEach((c, i) => {
    const a = G.tomas[i + 1] || G.tomas[3]; const p = sale(pr(t, a, a + .25));
    c.style.opacity = p; c.style.transform = 'translateX(' + (-40 * (1 - p)) + 'px)';
  });
  // 5) lo que falta
  $('falta').style.opacity = vis(t, G.falta, G.trucos, .12, .1);
  document.querySelectorAll('#falta .item').forEach((c, i) => {
    const p = sale(pr(t, G.items[i], G.items[i] + .25)); c.style.opacity = p; c.style.transform = 'translateY(' + (24 * (1 - p)) + 'px)';
  });
  // 6) sin trucos → cierre
  $('trucos').style.opacity = vis(t, G.trucos, G.cierre, .08, .15);
  $('trucos').style.transform = 'scale(' + (1.04 - .04 * sale(pr(t, G.trucos, G.cierre))) + ')';
  $('fin').style.opacity = Math.min(suave(pr(t, G.cierre, G.cierre + .35)), 1 - pr(t, ${DUR} - .35, ${DUR}));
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
    if (i % 60 === 0) process.stdout.write(`cuadro ${i}/${total}\r`);
  }
  ff.stdin.end();
  await new Promise((r, j) => ff.on('close', c => (c === 0 ? r() : j(new Error('ffmpeg ' + c)))));
  await navegador.close();
  console.log('\nListo:', SALIDA, BORRADOR ? '(BORRADOR)' : '');
})();
