// Video vertical «Fortnite en MoonOS: la prueba en un PC real» (TikTok, 1080×1920, 26 s), sin voz, con el audio
// Download5.
//
// Estilo nuevo (no el de tipografía en blanco y negro de los videos anteriores): grabación casera de una prueba, con
// marco de cámara («REC»), las fotos REALES que sacó el dueño con el celular a su notebook HP (menú de arranque,
// pantalla azul de shim, el error del primer intento) y los resultados reales de la Terminal (11 de diciembre de 2026):
//   SecureBoot enabled / 7.3.8-zen1-1-moonos-eac / [integrity] / 7 módulos NVIDIA.
// Honesto: Fortnite todavía no funciona; solo falta que Epic Games apruebe el certificado de MoonOS.
// Sin logos ni música de Fortnite o Epic. Sin datos personales (la Terminal se dibuja sin usuario ni equipo).
//
// Uso: node montar-fortnite-pc-real.js <audio> <carpeta-fotos> <salida.mp4>   (hp.jpg, mok.jpg, error.jpg)
//      node montar-fortnite-pc-real.js --bocetos <carpeta-fotos> <carpeta> [t1,t2,…]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const BOCETOS = args[0] === '--bocetos';
const [AUDIO, FOTOS, SALIDA] = BOCETOS ? [null, args[1], args[2]] : args;
if (!SALIDA) { console.error('Uso: node montar-fortnite-pc-real.js <audio> <carpeta-fotos> <salida.mp4>'); process.exit(2); }
const foto = f => 'data:image/jpeg;base64,' + fs.readFileSync(path.join(FOTOS, f)).toString('base64');
const W = 1080, H = 1920, FPS = +(process.env.FPS || 30), DUR = 22.4;
const AZUL = '#2f8cff', VERDE = '#3ddc84';

// Golpes de la música (Download10): pulsos cada 0.8 s, entra fuerte en 5.77, cambia en 12.17 y baja desde 19.4
const G = {
  titulo: 0.97, drop: 5.77, hp: 5.77, mok: 6.97, error: 8.17, arreglo: 9.77,
  term: 10.57, lineas: [10.57, 11.37, 12.17, 12.97], funciona: 13.77, instalado: 15.37, lista: 16.97, fin: 19.37,
};
const LINEAS = [
  ['$ mokutil --sb-state', 'SecureBoot enabled', 'Secure Boot encendido'],
  ['$ uname -r', '7.3.8-zen1-1-moonos-eac', 'el kernel para el antitrampas'],
  ['$ cat /sys/kernel/security/lockdown', 'none [integrity] confidentiality', 'la protección que pide el antitrampas'],
  ['$ lsmod | grep -c nvidia', '7', 'driver NVIDIA firmado, cargado'],
];
const LISTA = [['Secure Boot', true], ['Kernel para el antitrampas', true], ['Probado en un PC real', true],
               ['Fortnite instalado, esperando', true], ['Que Epic Games lo apruebe', false]];

const HTML = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}
html,body{width:${W}px;height:${H}px;background:#04060a;overflow:hidden;font-family:Inter,sans-serif;color:#eef3ff}
.capa{position:absolute;inset:0;opacity:0}
/* marco de cámara */
#rec{position:absolute;inset:0;pointer-events:none;z-index:20}
#rec .esq{position:absolute;width:90px;height:90px;border:5px solid rgba(255,255,255,.85)}
#rec .a{left:50px;top:50px;border-right:0;border-bottom:0}#rec .b{right:50px;top:50px;border-left:0;border-bottom:0}
#rec .c{left:50px;bottom:50px;border-right:0;border-top:0}#rec .d{right:50px;bottom:50px;border-left:0;border-top:0}
#rec .txt{position:absolute;left:84px;top:82px;font:700 34px "JetBrains Mono",monospace;letter-spacing:.06em;display:flex;align-items:center;gap:16px;text-shadow:0 2px 8px #000}
#rec .pto{width:24px;height:24px;border-radius:50%;background:#ff3b3b;box-shadow:0 0 18px #ff3b3b}
#rec .hora{position:absolute;right:84px;top:86px;font:600 30px "JetBrains Mono",monospace;text-shadow:0 2px 8px #000}
#rec .pie{position:absolute;left:84px;bottom:84px;font:600 26px "JetBrains Mono",monospace;color:rgba(255,255,255,.8);text-shadow:0 2px 8px #000}
/* fotos reales */
.foto{position:absolute;inset:0;overflow:hidden}
.foto img{position:absolute;left:50%;top:50%;height:100%;transform-origin:50% 50%}
.foto .tinte{position:absolute;inset:0}
.cart{position:absolute;left:70px;right:70px;bottom:250px;text-align:left}
.cart b{display:inline-block;font:900 78px/1.05 "Inter Display",Inter;padding:14px 26px;background:#fff;color:#05070c;border-radius:10px;box-shadow:0 30px 60px rgba(0,0,0,.6)}
.cart small{display:block;margin-top:20px;font:700 36px Inter;color:#fff;text-shadow:0 2px 12px #000}
.cart.mal b{background:#ff3b3b;color:#fff}
/* títulos */
.gran{position:absolute;left:60px;right:60px;text-align:center;font:900 120px/1 "Inter Display",Inter;letter-spacing:-.01em}
.med{position:absolute;left:80px;right:80px;text-align:center;font:800 62px/1.15 "Inter Display",Inter}
.med .az{color:${AZUL}}.med .ve{color:${VERDE}}
/* terminal */
#term{position:absolute;left:70px;right:70px;top:430px;border-radius:28px;background:rgba(10,14,22,.92);border:2px solid rgba(47,140,255,.45);
  box-shadow:0 0 80px rgba(47,140,255,.25),0 60px 100px rgba(0,0,0,.7);padding:40px 44px 20px}
#term .barra{display:flex;gap:14px;margin-bottom:30px}#term .barra i{width:20px;height:20px;border-radius:50%;background:#2a3140}
.ln{margin-bottom:34px;opacity:0}
.ln .cmd{font:500 30px "JetBrains Mono",monospace;color:#7f8aa3}
.ln .res{font:700 40px "JetBrains Mono",monospace;color:#fff;margin-top:6px;display:flex;align-items:center;gap:18px}
.ln .res .ok{color:${VERDE};font-size:44px}
.ln .exp{font:600 28px Inter;color:${AZUL};margin-top:6px}
/* lista */
#lista{position:absolute;left:110px;right:110px;top:620px}
.it{display:flex;align-items:center;gap:30px;margin-bottom:46px;opacity:0;font:800 50px/1.1 "Inter Display",Inter}
.it .c{flex:none;width:70px;height:70px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:900 40px Inter}
.it.si .c{background:${VERDE};color:#03140a}.it.no .c{border:5px dashed #ffb020;color:#ffb020}
.it.no{color:#ffcf70}
#fin .marca{position:absolute;left:0;right:0;top:700px;text-align:center;font:900 160px "Inter Display",Inter;letter-spacing:-.02em}
#fin .marca span{color:${AZUL}}
#fin .sig{position:absolute;left:80px;right:80px;top:930px;text-align:center;font:700 48px/1.25 Inter;color:#cfd8ea}
#fin .disc{position:absolute;bottom:170px;left:90px;right:90px;text-align:center;font:500 24px/1.6 Inter;color:#8791a6}
#flash{position:absolute;inset:0;background:#fff;opacity:0;z-index:30}
#ruido{position:absolute;inset:0;z-index:25;opacity:.35;pointer-events:none}
</style></head><body>
<div id="sTitulo" class="capa">
  <div class="med" style="top:760px;font-size:56px;color:#9fb0cf">Fortnite en MoonOS</div>
  <div class="gran" id="tt" style="top:850px">PRUEBA<br>EN UN PC<br><span style="color:${AZUL}">REAL</span></div>
</div>
<div id="sHp" class="capa foto"><img src="${foto('hp.jpg')}"><div class="tinte" style="background:linear-gradient(180deg,rgba(0,0,0,.35),transparent 30%,transparent 55%,rgba(0,0,0,.75))"></div>
  <div class="cart"><b>Una notebook de verdad.</b><small>Secure Boot encendido en la BIOS.</small></div></div>
<div id="sMok" class="capa foto"><img src="${foto('mok.jpg')}"><div class="tinte" style="background:linear-gradient(180deg,rgba(0,0,0,.3),transparent 30%,transparent 55%,rgba(0,0,0,.75))"></div>
  <div class="cart"><b>La llave de MoonOS.</b><small>Se registra una sola vez, en esta pantalla azul.</small></div></div>
<div id="sError" class="capa foto"><img src="${foto('error.jpg')}"><div class="tinte" style="background:linear-gradient(180deg,rgba(80,0,0,.35),transparent 30%,transparent 55%,rgba(40,0,0,.8))"></div>
  <div class="cart mal"><b>Primer intento: error.</b><small>La llave no había quedado registrada.</small></div></div>
<div id="sArreglo" class="capa"><div class="med" style="top:820px">Lo repetimos<br><span class="az">paso a paso.</span></div></div>
<div id="sTerm" class="capa"><div class="med" style="top:250px;font-size:54px">Arranca y en la Terminal:</div>
  <div id="term"><div class="barra"><i></i><i></i><i></i></div>
  ${LINEAS.map((l, i) => `<div class="ln" id="l${i}"><div class="cmd">${l[0]}</div><div class="res"><span class="r"></span><span class="ok">✓</span></div><div class="exp">${l[2]}</div></div>`).join('')}
  </div><div class="med" style="top:1350px;font-size:28px;font-weight:600;color:#7f8aa3">Resultados reales de la prueba, copiados de la Terminal</div></div>
<div id="sFunc" class="capa"><div class="gran" id="func" style="top:840px;font-size:170px;color:${VERDE}">FUNCIONA.</div>
  <div class="med" style="top:1060px;font-size:44px;color:#9fb0cf">en un PC real, con Secure Boot</div></div>
<div id="sLista" class="capa"><div class="med" style="top:400px">¿Cómo vamos?</div>
  <div id="lista">${LISTA.map((x, i) => `<div class="it ${x[1] ? 'si' : 'no'}" id="i${i}"><div class="c">${x[1] ? '✓' : '…'}</div><div>${x[0]}</div></div>`).join('')}</div></div>
<div id="fin" class="capa"><div class="marca">Moon<span>OS</span></div>
  <div class="sig">Solo falta que <b style="color:#fff">Epic Games</b> lo apruebe.<br>Síguenos para saber qué responde.</div>
  <div class="disc">Fortnite todavía no funciona en MoonOS: falta la aprobación de Epic Games.<br>Fortnite es una marca de Epic Games. MoonOS no está afiliado a Epic Games.</div></div>
<div id="rec"><div class="esq a"></div><div class="esq b"></div><div class="esq c"></div><div class="esq d"></div>
  <div class="txt"><div class="pto"></div>REC</div><div class="hora" id="hora"></div><div class="pie">PRUEBA · PC REAL · 11/12/2026</div></div>
<canvas id="ruido" width="${W / 3}" height="${H / 3}" style="width:${W}px;height:${H}px"></canvas>
<div id="flash"></div>
<script>
const G = ${JSON.stringify(G)}, LINEAS = ${JSON.stringify(LINEAS)}, DUR = ${DUR}, FPS = ${FPS};
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), pr = (t, a, b) => cl((t - a) / (b - a));
const sale = x => 1 - Math.pow(1 - x, 3), rebote = x => { const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const $ = id => document.getElementById(id);
function azar(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let x = Math.imul(s ^ s >>> 15, 1 | s); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; }; }
const rx = $('ruido').getContext('2d');
function ruido(f) { const r = azar(f * 13 + 5); rx.clearRect(0, 0, ${W / 3}, ${H / 3}); rx.fillStyle = 'rgba(255,255,255,.06)';
  for (let i = 0; i < 900; i++) rx.fillRect(r() * ${W / 3}, r() * ${H / 3}, 1, 1); }
// una escena visible entre [a, b): entra con un empujón, sale con un corte rápido
function escena(id, t, a, b, empuje = .06) {
  const el = $(id), vis = t >= a && t < b; el.style.opacity = vis ? 1 : 0; if (!vis) return 0;
  const p = pr(t, a, a + .35); el.style.transform = 'scale(' + (1 + empuje * (1 - sale(p))) + ')'; return p;
}
function fotoMov(id, t, a, b, z0, z1, dx) {   // la foto se acerca despacio (como cámara en mano)
  const img = $(id).querySelector('img'), p = pr(t, a, b), r = azar(Math.floor(t * 12))();
  img.style.transform = 'translate(calc(-50% + ' + (dx * p + (r - .5) * 3) + 'px), calc(-50% + ' + ((r - .5) * 3) + 'px)) scale(' + (z0 + (z1 - z0) * p) + ')';
}
function pintar(t) {
  ruido(Math.round(t * FPS));
  const s = Math.floor(t), fr = Math.floor((t - s) * 30);
  $('hora').textContent = '00:00:' + String(s).padStart(2, '0') + ':' + String(fr).padStart(2, '0');
  document.querySelector('#rec .pto').style.opacity = Math.floor(t * 1.6) % 2 ? .25 : 1;
  $('rec').style.opacity = t < G.fin ? 1 : 1 - pr(t, G.fin, G.fin + .3);

  // título
  const pt = escena('sTitulo', t, G.titulo, G.drop, 0);
  $('sTitulo').style.opacity = t >= G.titulo && t < G.drop ? cl(pr(t, G.titulo, G.titulo + .8)) : 0;
  $('tt').style.transform = 'scale(' + (1 + .05 * pr(t, G.titulo, G.drop)) + ')';
  $('tt').style.letterSpacing = (.08 - .09 * sale(pr(t, G.titulo, G.titulo + 2))) + 'em';

  // fotos reales
  escena('sHp', t, G.hp, G.mok); fotoMov('sHp', t, G.hp, G.mok, 1.05, 1.18, -20);
  escena('sMok', t, G.mok, G.error); fotoMov('sMok', t, G.mok, G.error, 1.08, 1.2, 20);
  escena('sError', t, G.error, G.arreglo, .1); fotoMov('sError', t, G.error, G.arreglo, 1.1, 1.22, -10);
  if (t >= G.error && t < G.error + .5) $('sError').style.filter = 'hue-rotate(' + (Math.sin(t * 90) * 20) + 'deg) contrast(1.2)'; else $('sError').style.filter = '';
  document.querySelectorAll('.cart').forEach(c => {
    const sc = c.parentElement, a = sc.id === 'sHp' ? G.hp : sc.id === 'sMok' ? G.mok : G.error, p = pr(t, a + .15, a + .55);
    c.style.transform = 'translateX(' + (-80 * (1 - sale(p))) + 'px)'; c.style.opacity = p;
  });

  // lo repetimos
  escena('sArreglo', t, G.arreglo, G.term, .1);

  // terminal: una línea por golpe
  const pT = escena('sTerm', t, G.term, G.funciona, .04);
  LINEAS.forEach((l, i) => {
    const t0 = G.lineas[i], el = $('l' + i), p = pr(t, t0, t0 + .3);
    el.style.opacity = t >= t0 ? 1 : .0;
    el.style.transform = 'translateY(' + (30 * (1 - sale(p))) + 'px)';
    const n = Math.floor(cl((t - t0 - .08) / .02, 0, l[1].length));
    el.querySelector('.r').textContent = l[1].slice(0, n);
    const ok = el.querySelector('.ok'), po = pr(t, t0 + .3, t0 + .55);
    ok.style.opacity = po; ok.style.transform = 'scale(' + (.3 + .7 * rebote(po)) + ')';
    el.querySelector('.exp').style.opacity = pr(t, t0 + .35, t0 + .6);
  });

  // FUNCIONA
  escena('sFunc', t, G.funciona, G.instalado, .25);
  $('func').style.transform = 'scale(' + (.6 + .4 * rebote(pr(t, G.funciona, G.funciona + .45))) + ')';

  // lista
  escena('sLista', t, G.instalado, G.fin, .03);
  const tiempos = [G.instalado + .3, G.instalado + .9, G.instalado + 1.5, G.lista, G.lista + 1.4];
  tiempos.forEach((t0, i) => { const el = $('i' + i), p = pr(t, t0, t0 + .35);
    el.style.opacity = p; el.style.transform = 'translateX(' + (-60 * (1 - sale(p))) + 'px)';
    if (i === 4 && t > t0 + .4) el.style.opacity = .7 + .3 * Math.abs(Math.sin((t - t0) * 3)); });

  // cierre
  $('fin').style.opacity = t >= G.fin ? Math.min(cl(pr(t, G.fin, G.fin + .4)), 1 - pr(t, DUR - .3, DUR)) : 0;
  document.querySelector('#fin .sig').style.opacity = pr(t, G.fin + .5, G.fin + 1);
  document.querySelector('#fin .disc').style.opacity = pr(t, G.fin + .8, G.fin + 1.3);

  // destellos en los golpes fuertes
  let fl = 0;
  for (const [g, k] of [[G.drop, .8], [G.error, .5], [G.funciona, .6], [G.fin, .3]]) if (t >= g) fl = Math.max(fl, k * (1 - pr(t, g, g + .25)));
  $('flash').style.opacity = fl;
  document.body.style.opacity = pr(t, 0, .4);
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
    for (const t of (args[3] || '2.5,5.2,6.9,8.3,10.5,13.0,16.0,15.6,16.5,18.5,21.5,24.5').split(',').map(Number)) {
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
