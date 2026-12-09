// Video vertical «Fortnite en MoonOS: 6 candados» (TikTok, 1080×1920), sin voz. Hecho desde cero (idea elegida
// por el dueño): una puerta de bóveda con seis candados. Se abren los cuatro que MoonOS ya pasó en las pruebas
// (Secure Boot, shim firmado por Microsoft, GRUB firmado, kernel arrancando) y quedan cerrados los dos que faltan
// (kernel para el antitrampas y llave reconocida por Epic). La puerta NO se abre: Fortnite todavía no funciona.
// Sin logos ni música de Fortnite o Epic; el nombre va solo en texto, con el aviso de marcas.
//
// Uso: node montar-fortnite-candados.js <audio> <salida.mp4>
//      node montar-fortnite-candados.js --bocetos <carpeta> [t1,t2,…]
// Los momentos están en MOM (segundos); se calzan con los golpes del audio.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const BOCETOS = args[0] === '--bocetos';
const [AUDIO, SALIDA] = BOCETOS ? [null, args[1]] : args;
if (!SALIDA) { console.error('Uso: node montar-fortnite-candados.js <audio> <salida.mp4>'); process.exit(2); }
const W = 1080, H = 1920, FPS = +(process.env.FPS || 30), DUR = +(process.env.DUR || 30);
const VERDE = '#5dffa2';

const MOM = JSON.parse(process.env.MOM || 'null') || {
  pregunta: 0.4, seis: 2.6, puerta: 4.6,
  abre: [7.4, 9.6, 11.8, 14.0],          // los cuatro candados que se abren
  intenta: [16.4, 17.6],                 // los dos que no ceden
  cuenta: 19.4, cerrada: 21.4, siguiente: 23.6, discord: 25.8, fin: 27.6,
};
const CANDADOS = [
  ['Secure Boot', 'encendido'], ['shim', 'firmado por Microsoft'], ['GRUB', 'firmado'],
  ['Kernel', 'arranca con Secure Boot'], ['Kernel para el antitrampas', 'siguiente paso'], ['Llave reconocida por Epic', 'pendiente'],
];

const HTML = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:${W}px;height:${H}px;overflow:hidden;background:#000;font-family:Inter,sans-serif;color:#fff}
#luz{position:absolute;inset:0;background:radial-gradient(circle at 50% 38%,#1b1e22 0%,#08090a 52%,#000 100%)}
#rayos{position:absolute;left:50%;top:-200px;width:1400px;height:1500px;margin-left:-700px;
  background:conic-gradient(from 180deg at 50% 0%,transparent 0deg,rgba(255,255,255,.05) 8deg,transparent 16deg,transparent 28deg,rgba(255,255,255,.04) 34deg,transparent 42deg,transparent 318deg,rgba(255,255,255,.04) 326deg,transparent 334deg,transparent 344deg,rgba(255,255,255,.05) 352deg,transparent 360deg)}
#mundo{position:absolute;inset:0;perspective:1800px}
#escena{position:absolute;inset:0;transform-style:preserve-3d;transform-origin:50% 52%}
/* puerta de bóveda */
#puerta{position:absolute;left:140px;top:360px;width:800px;height:1180px;border-radius:40px;
  background:linear-gradient(135deg,#3a3d42 0%,#1c1e21 45%,#2b2e33 100%);
  box-shadow:inset 0 0 0 14px #111214,inset 0 0 0 18px #4a4e55,inset 0 30px 80px rgba(255,255,255,.06),0 120px 160px rgba(0,0,0,.9)}
#puerta .remache{position:absolute;width:22px;height:22px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#8d9299,#2a2c30)}
#rueda{position:absolute;left:50%;top:50%;width:300px;height:300px;margin:-150px 0 0 -150px;border-radius:50%;
  border:18px solid #4c5057;box-shadow:0 0 0 6px #17181b,inset 0 0 0 6px #17181b}
#rueda i{position:absolute;left:50%;top:50%;width:16px;height:300px;margin:-150px 0 0 -8px;background:#4c5057;border-radius:8px}
#rueda b{position:absolute;left:50%;top:50%;width:90px;height:90px;margin:-45px 0 0 -45px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#9aa0a8,#2a2c30)}
/* cadenas */
.cadena{position:absolute;height:34px;transform-origin:0 50%;display:flex;gap:0}
.cadena span{width:58px;height:34px;border:9px solid #8c9097;border-radius:20px;margin-right:-14px;
  box-shadow:0 6px 10px rgba(0,0,0,.6),inset 0 0 0 2px rgba(255,255,255,.15)}
.cadena span:nth-child(even){height:14px;margin-top:10px;border-width:7px}
/* candados */
.cand{position:absolute;width:190px;height:250px;transform-style:preserve-3d}
.cand svg{width:190px;height:250px;overflow:visible}
.cand .nombre{position:absolute;left:50%;top:262px;transform:translateX(-50%);width:300px;text-align:center;
  font:800 34px/1.1 "Inter Display",Inter;color:#fff;text-shadow:0 4px 18px #000}
.cand .nombre small{display:block;margin-top:6px;font:600 22px Inter;color:#9ea2a8}
.cand.si .nombre small{color:${VERDE}}
/* textos */
.tx{position:absolute;left:60px;right:60px;text-align:center;font-family:"Inter Display",Inter;opacity:0}
.tx .p{display:inline-block;white-space:pre}
#t1{top:720px;font:900 92px/1.05 "Inter Display",Inter}
#t2{top:700px;font:900 120px/1 "Inter Display",Inter}
#t2 em,#t5 em,#t6 em,#t7 em{font-style:normal;color:${VERDE};text-shadow:0 0 40px rgba(93,255,162,.45)}
#t3{top:150px;font:800 54px/1.1 "Inter Display",Inter}
#cuenta{position:absolute;left:0;right:0;top:50px;text-align:center;opacity:0}
#cuenta .n{font:900 210px/1 "Inter Display",Inter;letter-spacing:-.04em}
#cuenta .n em{font-style:normal;color:${VERDE}}
#cuenta .d{font:700 34px Inter;letter-spacing:.35em;color:#a3a7ad;margin-top:6px}
#t5{top:1600px;font:800 52px/1.15 "Inter Display",Inter}
#t6{top:740px;font:900 84px/1.08 "Inter Display",Inter}
#t6 small,#t7 small{display:block;margin-top:26px;font:600 38px/1.3 Inter;color:#a3a7ad}
#t7{top:760px;font:900 84px/1.08 "Inter Display",Inter}
/* cierre */
#fin{position:absolute;inset:0;opacity:0}
#fin .logo{position:absolute;left:0;right:0;top:700px;text-align:center;font:900 150px "Inter Display",Inter;letter-spacing:-.02em}
#fin .mini{position:absolute;left:50%;top:470px;margin-left:-80px;width:160px;filter:drop-shadow(0 0 30px rgba(93,255,162,.35))}
#fin .est{position:absolute;left:0;right:0;top:900px;text-align:center;font:700 40px Inter;color:${VERDE};letter-spacing:.08em}
#fin .aviso{position:absolute;left:90px;right:90px;bottom:140px;text-align:center;font:500 24px/1.6 Inter;color:#6f7378}
#chispa{position:absolute;width:420px;height:420px;border-radius:50%;margin:-210px 0 0 -210px;pointer-events:none;
  background:radial-gradient(circle,rgba(93,255,162,.55),rgba(93,255,162,0) 65%);opacity:0;mix-blend-mode:screen}
#negro{position:absolute;inset:0;background:#000}
</style></head><body>
<div id="luz"></div><div id="rayos"></div>
<div id="mundo"><div id="escena">
  <div id="puerta"><div id="rueda"><i></i><i style="transform:rotate(60deg)"></i><i style="transform:rotate(120deg)"></i><b></b></div></div>
  <div id="cadenas"></div>
  <div id="candados"></div>
  <div id="chispa"></div>
</div></div>
<div class="tx" id="t1"></div>
<div class="tx" id="t2"></div>
<div class="tx" id="t3"></div>
<div id="cuenta"><div class="n"></div><div class="d">CANDADOS ABIERTOS</div></div>
<div class="tx" id="t5"></div>
<div class="tx" id="t6"></div>
<div class="tx" id="t7"></div>
<div id="fin"><svg class="mini" viewBox="0 0 90 110"><path d="M24 52 V22 a21 21 0 0 1 42 0 V30" fill="none" stroke="#e9ebee" stroke-width="10" stroke-linecap="round"/>
  <rect x="8" y="48" width="74" height="58" rx="14" fill="#e9ebee"/><circle cx="45" cy="74" r="8" fill="${VERDE}"/></svg>
  <div class="logo">MoonOS</div><div class="est">4 DE 6 · EN DESARROLLO</div>
  <div class="aviso">Fortnite todavía no funciona en MoonOS. Lo logrado, probado en máquina virtual (QEMU).<br>Fortnite es una marca de Epic Games. MoonOS no está afiliado a Epic Games.</div></div>
<div id="negro"></div>
<script>
const M = ${JSON.stringify(MOM)}, C = ${JSON.stringify(CANDADOS)}, DUR = ${DUR};
const lim = (x, a, b) => Math.max(a, Math.min(b, x));
const fase = (t, a, b) => lim((t - a) / (b - a), 0, 1);
const ease = x => 1 - Math.pow(1 - x, 4), ease2 = x => x < .5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2;
const salto = x => { const k = 2.2; return 1 + (k + 1) * Math.pow(x - 1, 3) + k * Math.pow(x - 1, 2); };
const q = s => document.querySelector(s);

// posición de cada candado sobre la puerta (en la escena): dos columnas, tres filas
const POS = [[230, 470], [660, 470], [230, 840], [660, 840], [230, 1210], [660, 1210]];
// candado en SVG: el arco (gancho) se levanta y gira al abrirse
function candado(i) {
  return '<div class="cand" id="c' + i + '" style="left:' + (POS[i][0] - 95) + 'px;top:' + (POS[i][1] - 125) + 'px">' +
    '<svg viewBox="0 0 190 250"><defs><linearGradient id="m' + i + '" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f1f2f4"/><stop offset=".5" stop-color="#b4b8be"/><stop offset="1" stop-color="#6d7178"/></linearGradient>' +
    '<linearGradient id="g' + i + '" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d7dade"/><stop offset="1" stop-color="#8a8e95"/></linearGradient></defs>' +
    '<g id="arco' + i + '"><path d="M48 118 V78 a47 47 0 0 1 94 0 V118" fill="none" stroke="url(#g' + i + ')" stroke-width="22" stroke-linecap="round"/></g>' +
    '<rect x="14" y="108" width="162" height="132" rx="30" fill="url(#m' + i + ')"/>' +
    '<rect x="14" y="108" width="162" height="132" rx="30" fill="none" stroke="rgba(255,255,255,.5)" stroke-width="2"/>' +
    '<circle id="ojo' + i + '" cx="95" cy="166" r="17" fill="#1a1b1e"/><rect id="ran' + i + '" x="89" y="170" width="12" height="34" rx="5" fill="#1a1b1e"/></svg>' +
    '<div class="nombre">' + C[i][0] + '<small>' + C[i][1] + '</small></div></div>';
}
q('#candados').innerHTML = C.map((_, i) => candado(i)).join('');
// cadenas en X sobre la puerta, de candado a candado
const PARES = [[0, 3], [1, 2], [2, 5], [3, 4]];
q('#cadenas').innerHTML = PARES.map(([a, b], k) => {
  const [x1, y1] = POS[a], [x2, y2] = POS[b], largo = Math.hypot(x2 - x1, y2 - y1), ang = Math.atan2(y2 - y1, x2 - x1) * 180 / Math.PI;
  return '<div class="cadena" id="k' + k + '" style="left:' + x1 + 'px;top:' + (y1 - 17) + 'px;width:' + largo + 'px;transform:rotate(' + ang + 'deg)">' + '<span></span>'.repeat(Math.ceil(largo / 44)) + '</div>';
}).join('');
// remaches
let rem = ''; for (let i = 0; i < 9; i++) for (const y of [34, 1124]) rem += '<i class="remache" style="left:' + (40 + i * 88) + 'px;top:' + y + 'px"></i>';
for (let j = 1; j < 12; j++) for (const x of [34, 744]) rem += '<i class="remache" style="left:' + x + 'px;top:' + (34 + j * 91) + 'px"></i>';
q('#puerta').insertAdjacentHTML('beforeend', rem);

// texto que entra palabra por palabra (cada palabra cae desde arriba con un leve giro)
function poner(id, html) { const el = q(id); el.innerHTML = html.replace(/(<[^>]+>)|([^<\\s]+)/g, (m, tag, w) => tag || '<span class="p">' + w + '</span>'); }
function palabras(id, t, t0, vel = .07) {
  q(id).querySelectorAll('.p').forEach((p, k) => {
    const f = ease(fase(t, t0 + k * vel, t0 + k * vel + .35));
    p.style.opacity = f; p.style.transform = 'translateY(' + (-70 * (1 - f)) + 'px) rotate(' + (-8 * (1 - f)) + 'deg)';
  });
}
poner('#t1', 'Para jugar Fortnite en Linux hay que pasar');
poner('#t2', '<em>6</em> candados.');
poner('#t3', 'MoonOS ya abrió estos:');
poner('#t5', 'Estos dos todavía no ceden.');
poner('#t6', 'La puerta sigue cerrada. <small>Fortnite todavía no funciona en MoonOS.</small>');
poner('#t7', 'Ahora: <em>pruebas en PCs reales.</em> <small>¿Te animas? Entra al Discord.</small>');

function ver(id, t, a, b, ent = .3, sal = .25) { const o = Math.min(fase(t, a, a + ent), 1 - fase(t, b - sal, b)); q(id).style.opacity = t >= a && t < b ? o : 0; return o; }

function pintar(t) {
  // intro
  ver('#t1', t, M.pregunta, M.seis); palabras('#t1', t, M.pregunta);
  const o2 = ver('#t2', t, M.seis, M.puerta); palabras('#t2', t, M.seis, .12);
  q('#t2').style.transform = 'scale(' + (1 + .25 * ease(fase(t, M.puerta - .5, M.puerta))) + ')';

  // la puerta aparece desde la oscuridad; la cámara va de candado en candado
  const vp = ease(fase(t, M.puerta - .2, M.puerta + .9));
  q('#escena').style.opacity = t >= M.puerta - .2 && t < M.fin ? vp * (1 - fase(t, M.fin - .4, M.fin)) : 0;
  // foco de la cámara: puerta completa, luego cada candado que se abre, luego los que faltan, luego todo
  const focos = [[M.puerta, 540, 950, 1], [M.abre[0] - .6, 540, 950, 1]];
  M.abre.forEach((a, i) => focos.push([a - .7, POS[i][0], POS[i][1], 1.7]));
  focos.push([M.intenta[0] - .6, 540, 1210, 1.35], [M.cuenta - .3, 540, 980, .92], [M.cerrada, 540, 950, .86]);
  let fx = 540, fy = 950, fz = 1;
  for (let i = 0; i < focos.length; i++) {
    const [ti, x, y, z] = focos[i], sig = focos[i + 1];
    if (t >= ti) { const k = sig ? ease2(fase(t, sig[0], sig[0] + .55)) : 0; fx = sig ? x + (sig[1] - x) * k : x; fy = sig ? y + (sig[2] - y) * k : y; fz = sig ? z + (sig[3] - z) * k : z; }
  }
  const temblor = M.intenta.reduce((s, a) => s + (t >= a && t < a + .5 ? Math.sin((t - a) * 90) * 6 * (1 - fase(t, a, a + .5)) : 0), 0);
  q('#escena').style.transform = 'translate(' + (540 - fx) * fz + 'px,' + (960 - fy) * fz + 'px) scale(' + fz * (.92 + .08 * vp) + ') rotateX(' + (8 - 8 * vp + 2 * Math.sin(t * .5)) + 'deg) rotateY(' + (3 * Math.sin(t * .37)) + 'deg) translateX(' + temblor + 'px)';
  q('#rayos').style.opacity = .5 + .5 * Math.sin(t * .8) ** 2;

  // candados
  C.forEach((_, i) => {
    const c = q('#c' + i), aparece = ease(fase(t, M.puerta + .2 + i * .12, M.puerta + .7 + i * .12));
    let tr = 'translateY(' + (60 * (1 - aparece)) + 'px) scale(' + (.7 + .3 * aparece) + ')';
    c.style.opacity = aparece;
    if (i < 4) {
      const a = M.abre[i], f = fase(t, a, a + .45), e = salto(f);
      q('#arco' + i).setAttribute('transform', 'translate(' + (26 * e) + ' ' + (-34 * e) + ') rotate(' + (24 * ease(f)) + ' 142 118)');
      const verde = t >= a;
      q('#ojo' + i).setAttribute('fill', verde ? '${VERDE}' : '#1a1b1e'); q('#ran' + i).setAttribute('fill', verde ? '${VERDE}' : '#1a1b1e');
      c.classList.toggle('si', verde);
      c.style.filter = verde ? 'drop-shadow(0 0 ' + (40 * (1 - f) + 18) + 'px rgba(93,255,162,.55))' : 'none';
      tr += ' translateY(' + (-14 * Math.sin(Math.PI * f)) + 'px)';
    } else {
      const a = M.intenta[i - 4], f = fase(t, a, a + .5);
      tr += ' rotate(' + (t >= a && f < 1 ? Math.sin(f * 40) * 9 * (1 - f) : 0) + 'deg)';
      c.style.filter = t >= a && f < 1 ? 'drop-shadow(0 0 30px rgba(255,80,80,' + (.6 * (1 - f)) + '))' : 'none';
    }
    c.style.transform = tr;
  });
  // las cadenas caen cuando sus dos candados están abiertos
  PARES.forEach(([a, b], k) => {
    const el = q('#k' + k), ab = Math.max(a < 4 ? M.abre[a] : 1e9, b < 4 ? M.abre[b] : 1e9), f = ease(fase(t, ab + .3, ab + 1.1));
    el.style.opacity = ease(fase(t, M.puerta + .6, M.puerta + 1.2)) * (1 - f);
    el.style.marginTop = (500 * f * f) + 'px';
  });
  // destello verde en el candado que se abre
  let ch = 0, cx = 0, cy = 0;
  M.abre.forEach((a, i) => { if (t >= a && t < a + .6) { ch = 1 - fase(t, a, a + .6); cx = POS[i][0]; cy = POS[i][1]; } });
  q('#chispa').style.opacity = ch; q('#chispa').style.left = cx + 'px'; q('#chispa').style.top = cy + 'px';
  q('#chispa').style.transform = 'scale(' + (.5 + 1.2 * (1 - ch)) + ')';

  // textos durante la puerta
  ver('#t3', t, M.abre[0] - .9, M.intenta[0] - .3); palabras('#t3', t, M.abre[0] - .9);
  ver('#t5', t, M.intenta[0] - .2, M.cuenta - .1); palabras('#t5', t, M.intenta[0] - .2);
  const oc = ver('#cuenta', t, M.cuenta, M.cerrada + 2.1);
  const n = t < M.cuenta + .2 ? 0 : Math.min(4, Math.floor(fase(t, M.cuenta + .2, M.cuenta + 1) * 4.999));
  q('#cuenta .n').innerHTML = '<em>' + n + '</em>/6';
  q('#cuenta').style.transform = 'scale(' + (.8 + .2 * salto(fase(t, M.cuenta, M.cuenta + .4))) + ')';

  // la puerta se aleja y queda en sombra; mensajes finales
  const os = fase(t, M.cerrada, M.cerrada + .8); q('#mundo').style.filter = 'brightness(' + (1 - .8 * os) + ') blur(' + (7 * os) + 'px)';
  ver('#t6', t, M.cerrada + .1, M.siguiente); palabras('#t6', t, M.cerrada + .1, .06);
  ver('#t7', t, M.siguiente, M.fin); palabras('#t7', t, M.siguiente, .06);

  // cierre
  const of = ver('#fin', t, M.fin, DUR + 1, .5, .1);
  q('#fin .logo').style.transform = 'translateY(' + (40 * (1 - ease(fase(t, M.fin, M.fin + .6)))) + 'px)';
  q('#fin .mini').style.transform = 'translateY(' + (-30 * (1 - salto(fase(t, M.fin + .2, M.fin + .7)))) + 'px)';
  q('#negro').style.opacity = 1 - fase(t, 0, .4) + fase(t, DUR - .3, DUR);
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
    const tiempos = (args[2] || '1.6,3.6,6.2,7.9,10.2,14.6,16.7,18.0,20.4,22.6,24.8,26.6,29.0').split(',').map(Number);
    for (const t of tiempos) {
      await pagina.evaluate(t => pintar(t), t);
      await pagina.screenshot({ path: path.join(SALIDA, 'boceto-' + t.toFixed(2).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 88 });
    }
    await navegador.close(); return;
  }
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-i', AUDIO,
    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', SALIDA], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0, total = Math.round(DUR * FPS); i < total; i++) {
    await pagina.evaluate(t => pintar(t), i / FPS);
    const cuadro = await pagina.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(cuadro)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise((r, j) => ff.on('close', c => (c === 0 ? r() : j(new Error('ffmpeg ' + c)))));
  await navegador.close();
  console.log('Listo:', SALIDA);
})();
