// Video vertical «Eclipse lee tus archivos» (TikTok, 1080×1920, 13,6 s), con la música del video de referencia.
//
// Pedido del dueño (14 de diciembre de 2026): un video de Eclipse como el de referencia que mandó (un anuncio de
// otra IA: el logo que se escribe en un fondo claro, partículas detrás del nombre, «Hola, ¿por dónde empezamos?»,
// la cajita donde se escribe, un archivo que se arrastra a «Subir documento», «Analizando…», el documento en 3D
// y el logo al final), con la misma música (TikTok la reconoce sola). Todo con la identidad de Eclipse: negro y
// dorado (su ícono es un eclipse con la corona dorada) y en español. Lo que se muestra existe: el botón 📎 de
// Eclipse lee PDF con cualquier IA, y fotos y videos con «Mi API».
//
// Uso: node montar-eclipse-adjuntar.js <icono-eclipse.png> <musica.wav|mp4> <salida.mp4>
//      node montar-eclipse-adjuntar.js <icono-eclipse.png> --bocetos <carpeta> [t1,t2,…]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const BOCETOS = args[1] === '--bocetos';
const [ICONO, AUDIO, SALIDA] = BOCETOS ? [args[0], null, args[2]] : args;
if (!SALIDA) { console.error('Uso: node montar-eclipse-adjuntar.js <icono.png> <musica> <salida.mp4> | <icono.png> --bocetos <carpeta> [t,…]'); process.exit(2); }
const W = 1080, H = 1920, FPS = +(process.env.FPS || 30), DUR = 13.6;
const ICO = 'data:image/png;base64,' + fs.readFileSync(ICONO).toString('base64');
// Momentos (s), calzados con los golpes de la música (medidos con el flujo espectral del audio)
const T = { estrella: 0.45, nombre: 0.9, oscuro: 1.95, hola: 3.95, caja: 4.9, escribe: 5.3, pastilla: 6.85, suelta: 7.92,
  analiza: 8.22, doc: 10.2, final: 11.89, letras: 12.2, lema: 12.95, fin: DUR };

const HTML = `<!doctype html><html><head><meta charset="utf-8"><style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html { background: #000; }
body { width: ${W}px; height: ${H}px; overflow: hidden; background: #0d0c12; font-family: 'Inter', sans-serif; color: #ece9f3; }
.esc { position: absolute; inset: 0; display: none; }
#claro { background: radial-gradient(ellipse at 50% 50%, #fff8ec 0%, #f4efe7 45%, #e9e6ef 100%); }
#brillo { position: absolute; left: 50%; top: 50%; width: 900px; height: 900px; margin: -450px 0 0 -450px; border-radius: 50%;
  background: radial-gradient(circle, rgba(245,182,91,.55) 0%, rgba(245,182,91,.18) 35%, rgba(245,182,91,0) 70%); }
.marca { position: absolute; left: 0; right: 0; top: 50%; display: flex; align-items: center; justify-content: center; gap: 30px;
  transform: translateY(-50%); white-space: nowrap; }
.marca img { width: 130px; height: 130px; }
.marca b { font-size: 118px; font-weight: 500; letter-spacing: -3px; }
#claro .marca b { color: #1b1722; }
#oscuro, #chat, #doc, #fin { background: radial-gradient(ellipse at 50% 55%, #1c1710 0%, #0d0c12 55%, #08070b 100%); }
canvas { position: absolute; inset: 0; }
/* chat */
#saludo { position: absolute; left: 90px; right: 90px; transform-origin: 0 0; }
#saludo .chico { display: flex; align-items: center; gap: 16px; font-size: 46px; color: #c9c3d6; }
#saludo .chico img { width: 56px; height: 56px; }
#saludo .grande { font-size: 92px; font-weight: 600; letter-spacing: -2.5px; margin-top: 14px; line-height: 1.05; }
#caja { position: absolute; left: 90px; right: 90px; height: 230px; border-radius: 46px; background: #1a1722; border: 2px solid #2c2738;
  box-shadow: 0 30px 80px rgba(0,0,0,.5); overflow: hidden; }
#caja .txt { position: absolute; left: 44px; top: 40px; font-size: 44px; color: #8f899e; white-space: nowrap; }
#caja .txt.lleno { color: #ece9f3; }
#caja .cursor { display: inline-block; width: 3px; height: 48px; background: #f5b65b; vertical-align: -8px; margin-left: 4px; }
#caja .abajo { position: absolute; left: 34px; bottom: 30px; right: 34px; display: flex; align-items: center; gap: 22px; }
.clip { width: 70px; height: 70px; border-radius: 35px; border: 2px solid #3a3448; display: flex; align-items: center; justify-content: center; }
.clip svg { width: 40px; height: 40px; }
#caja .abajo .pista { font-size: 34px; color: #8f899e; }
#caja .enviar { margin-left: auto; width: 76px; height: 76px; border-radius: 38px; background: #f5b65b; display: flex; align-items: center; justify-content: center; }
#chips { position: absolute; left: 90px; right: 0; display: flex; gap: 18px; white-space: nowrap; }
#chips span { padding: 20px 32px; border-radius: 40px; background: #15131c; border: 2px solid #2a2535; font-size: 34px; color: #c9c3d6; }
#pastilla { position: absolute; left: 50%; top: 50%; display: flex; align-items: center; justify-content: center; gap: 20px; white-space: nowrap;
  border-radius: 999px; background: linear-gradient(180deg, #ffd08a, #f5b65b 55%, #e59a35); color: #1a1205; font-size: 50px; font-weight: 600;
  box-shadow: 0 0 60px rgba(245,182,91,.55), 0 0 160px rgba(245,182,91,.25); transform: translate(-50%, -50%); }
#pastilla svg { width: 50px; height: 50px; }
#gira { width: 50px; height: 50px; border-radius: 50%; border: 6px solid rgba(26,18,5,.25); border-top-color: #1a1205; display: none; }
#archivo { position: absolute; width: 150px; height: 190px; }
#flecha { position: absolute; width: 60px; height: 60px; }
/* documento */
#hoja { position: absolute; left: 50%; top: 50%; width: 820px; height: 1120px; margin: -560px 0 0 -410px; border-radius: 34px;
  background: linear-gradient(180deg, #1d1a26, #141219); border: 2px solid #332d40; padding: 64px 60px; box-shadow: 0 60px 160px rgba(0,0,0,.7), 0 0 90px rgba(245,182,91,.12); }
#hoja .tit { display: flex; align-items: center; gap: 18px; font-size: 30px; color: #f5b65b; font-weight: 600; letter-spacing: .5px; }
#hoja .tit img { width: 44px; height: 44px; }
#hoja h1 { font-size: 54px; font-weight: 700; letter-spacing: -1px; margin: 26px 0 8px; line-height: 1.1; }
#hoja .de { font-size: 28px; color: #8f899e; margin-bottom: 34px; }
#hoja h2 { font-size: 34px; font-weight: 650; color: #f5b65b; margin: 30px 0 14px; }
#hoja p, #hoja li { font-size: 31px; line-height: 1.45; color: #d6d1e0; }
#hoja ul { list-style: none; } #hoja li::before { content: '›  '; color: #f5b65b; font-weight: 700; }
#lema { position: absolute; left: 0; right: 0; text-align: center; font-size: 44px; color: #c9c3d6; letter-spacing: -.3px; }
#lema b { color: #f5b65b; font-weight: 600; }
#web { position: absolute; left: 0; right: 0; bottom: 230px; text-align: center; font-size: 34px; color: #8f899e; }
</style></head><body>
<div id="claro" class="esc"><div id="brillo"></div><div class="marca"><img src="${ICO}" id="icoClaro"><b id="nomClaro"></b></div></div>
<div id="oscuro" class="esc"><canvas id="lienzo" width="${W}" height="${H}"></canvas><div class="marca" id="marcaOscura"><img src="${ICO}"><b>Eclipse</b></div></div>
<div id="chat" class="esc">
  <div id="saludo"><div class="chico"><img src="${ICO}">Hola 👋</div><div class="grande">¿En qué te<br>ayudo hoy?</div></div>
  <div id="caja"><div class="txt" id="cajaTxt">Escríbele a Eclipse…</div>
    <div class="abajo"><div class="clip"><svg viewBox="0 0 24 24" fill="none" stroke="#c9c3d6" stroke-width="2" stroke-linecap="round"><path d="M21 11.5l-8.6 8.6a5.5 5.5 0 01-7.8-7.8l8.6-8.6a3.7 3.7 0 015.2 5.2l-8.6 8.6a1.8 1.8 0 01-2.6-2.6l7.9-7.9"/></svg></div>
      <span class="pista">PDF · fotos · videos</span>
      <div class="enviar"><svg width="38" height="38" viewBox="0 0 24 24" fill="none" stroke="#1a1205" stroke-width="3" stroke-linecap="round"><path d="M12 19V5M5 12l7-7 7 7"/></svg></div></div></div>
  <div id="chips"><span>Resume este PDF</span><span>¿Qué hay en esta foto?</span><span>Explícame este video</span></div>
  <div id="pastilla"><svg id="pClip" viewBox="0 0 24 24" fill="none" stroke="#1a1205" stroke-width="2.4" stroke-linecap="round"><path d="M21 11.5l-8.6 8.6a5.5 5.5 0 01-7.8-7.8l8.6-8.6a3.7 3.7 0 015.2 5.2l-8.6 8.6a1.8 1.8 0 01-2.6-2.6l7.9-7.9"/></svg><div id="gira"></div><span id="pTxt">Adjuntar archivo</span></div>
  <svg id="archivo" viewBox="0 0 150 190"><path d="M10 6h92l42 42v132a6 6 0 01-6 6H10a6 6 0 01-6-6V12a6 6 0 016-6z" fill="#f2eee8"/><path d="M102 6v36a6 6 0 006 6h36" fill="#d9d2c6"/>
    <rect x="22" y="128" width="106" height="44" rx="10" fill="#e5484d"/><text x="75" y="160" text-anchor="middle" font-family="Inter" font-weight="800" font-size="30" fill="#fff">PDF</text>
    <rect x="22" y="62" width="70" height="8" rx="4" fill="#c9c1b4"/><rect x="22" y="82" width="104" height="8" rx="4" fill="#c9c1b4"/><rect x="22" y="102" width="88" height="8" rx="4" fill="#c9c1b4"/></svg>
  <svg id="flecha" viewBox="0 0 24 24"><path d="M4 2l15 11-7 1.2L9 21z" fill="#fff" stroke="#000" stroke-width="1.3" stroke-linejoin="round"/></svg>
</div>
<div id="doc" class="esc"><div id="hoja">
  <div class="tit"><img src="${ICO}">ECLIPSE · RESUMEN</div>
  <h1>El Sistema Solar en 1 minuto</h1><div class="de">de «Trabajo de Ciencias.pdf» · 12 páginas</div>
  <h2>La idea principal</h2><p>El Sistema Solar se formó hace 4.600 millones de años a partir de una nube de gas y polvo que giraba alrededor del Sol.</p>
  <h2>Puntos clave</h2><ul><li>8 planetas: 4 rocosos y 4 gigantes</li><li>Júpiter es el más grande</li><li>La Tierra es el único con agua líquida conocida</li></ul>
  <h2>Para estudiar</h2><ul><li>¿Por qué Plutón ya no es planeta?</li><li>¿Qué separa a los planetas rocosos de los gigantes?</li></ul>
</div></div>
<div id="fin" class="esc"><div class="marca"><img src="${ICO}" id="icoFin"><b id="nomFin"></b></div>
  <div id="lema">Lee tus <b>PDF</b>, <b>fotos</b> y <b>videos</b></div><div id="web">MoonOS · moonoslinux.com</div></div>
<script>
const T = ${JSON.stringify(T)}, W = ${W}, H = ${H};
const $ = id => document.getElementById(id);
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ent = (t, a, d) => cl((t - a) / d);                     // 0→1 entre a y a+d
const suave = x => x * x * (3 - 2 * x);
const sale = x => 1 - Math.pow(1 - x, 3);
const resorte = x => x >= 1 ? 1 : 1 - Math.exp(-6 * x) * Math.cos(9 * x);
function ver(id) { for (const e of document.querySelectorAll('.esc')) e.style.display = e.id === id ? 'block' : 'none'; }
function escribir(texto, t, a, porLetra) { return texto.slice(0, Math.max(0, Math.floor((t - a) / porLetra))); }

// partículas: la corona del eclipse hecha de puntitos dorados que se forman y se van desarmando
let semilla = 7; const azar = () => (semilla = (semilla * 16807) % 2147483647) / 2147483647;
const PUNTOS = Array.from({ length: 2600 }, () => {
  const ang = azar() * Math.PI * 2, capa = Math.pow(azar(), 2.2);
  const rayo = azar() < 0.12 ? azar() * 260 : 0;              // algunos salen lejos, como rayos de la corona
  return { ang, r: 330 + capa * 120 + rayo, tam: 1.2 + azar() * 3.2, fase: azar() * 6.28, vel: 0.4 + azar(),
           ox: (azar() - .5) * 1400, oy: (azar() - .5) * 1800, deriva: (azar() - .5) * 0.6 };
});
function particulas(t) {
  const c = $('lienzo').getContext('2d'); c.clearRect(0, 0, W, H);
  const forma = sale(ent(t, T.oscuro, 0.9)), desarma = suave(ent(t, T.hola - 0.9, 0.9));
  const cx = W / 2, cy = H / 2, giro = (t - T.oscuro) * 0.12;
  for (const p of PUNTOS) {
    const a = p.ang + giro * p.vel * 0.5 + p.deriva * desarma;
    const r = p.r * (1 + desarma * 0.5);
    const x = cx + Math.cos(a) * r, y = cy + Math.sin(a) * r * 1.0;
    const px = p.ox + (x - p.ox) * forma, py = p.oy + (y - p.oy) * forma;
    const brillo = 0.45 + 0.55 * Math.abs(Math.sin(t * 3 * p.vel + p.fase));
    c.globalAlpha = brillo * (1 - desarma) * (0.3 + forma * 0.7);
    c.fillStyle = p.r > 420 ? '#ffd9a0' : '#f5b65b';
    c.beginPath(); c.arc(px, py, p.tam, 0, 6.283); c.fill();
  }
  c.globalAlpha = 1;
  // el disco negro del eclipse en el centro
  c.fillStyle = 'rgba(0,0,0,' + (0.85 * forma * (1 - desarma)) + ')'; c.beginPath(); c.arc(cx, cy, 318, 0, 6.283); c.fill();
}

function pintar(t) {
  if (t < T.oscuro) {                                         // A-B: brillo, el ícono y el nombre que se escribe
    ver('claro');
    const b = suave(ent(t, 0, 0.6));
    $('brillo').style.transform = 'scale(' + (0.4 + b * 0.9) + ')'; $('brillo').style.opacity = 1 - 0.6 * ent(t, T.nombre, 0.6);
    const ic = resorte(ent(t, T.estrella, 0.5));
    $('icoClaro').style.transform = 'scale(' + ic + ') rotate(' + (1 - ic) * -90 + 'deg)';
    $('nomClaro').textContent = escribir('Eclipse', t, T.nombre, 0.07);
    $('claro').style.opacity = 1 - ent(t, T.oscuro - 0.12, 0.12);
  } else if (t < T.hola) {                                    // C: la corona de partículas detrás del nombre
    ver('oscuro'); particulas(t);
    const m = $('marcaOscura'); const e = sale(ent(t, T.oscuro, 0.5));
    m.style.opacity = e * (1 - ent(t, T.hola - 0.35, 0.35));
    m.style.transform = 'translateY(-50%) scale(' + (1.25 - 0.25 * e + (t - T.oscuro) * 0.03) + ')';
    m.style.filter = 'drop-shadow(0 0 30px rgba(0,0,0,.9))';
  } else if (t < T.doc) {                                     // D-G: el saludo, la cajita, el archivo y «Analizando…»
    ver('chat');
    const z = sale(ent(t, T.hola, 0.95));                     // el saludo grande se achica y sube
    const s = 1.35 - 0.35 * z, sy = 820 - 120 * z;
    const sal = $('saludo'); sal.style.top = sy + 'px'; sal.style.transform = 'scale(' + s + ')';
    sal.style.opacity = ent(t, T.hola, 0.15);
    const c = $('caja'), ch = $('chips');
    const cE = sale(ent(t, T.caja, 0.5));
    c.style.top = (1180 + (1 - cE) * 120) + 'px'; c.style.opacity = cE;
    ch.style.top = '1450px';
    [...ch.children].forEach((x, i) => { const k = sale(ent(t, T.caja + 0.45 + i * 0.12, 0.4)); x.style.opacity = k; x.style.transform = 'translateY(' + (1 - k) * 40 + 'px)'; });
    const frase = 'Resume este PDF y dame lo importante';
    const escrito = escribir(frase, t, T.escribe, 0.034);
    $('cajaTxt').innerHTML = escrito ? escrito + '<span class="cursor"></span>' : 'Escríbele a Eclipse…';
    $('cajaTxt').className = escrito ? 'txt lleno' : 'txt';
    // la cajita se transforma en la pastilla dorada «Adjuntar archivo»
    const p = $('pastilla'), m = suave(ent(t, T.pastilla, 0.35));
    const ana = suave(ent(t, T.analiza, 0.3));
    if (t < T.pastilla) { p.style.display = 'none'; }
    else {
      p.style.display = 'flex';
      const ancho = 900 - 20 * ana - 380 * ana, alto = 230 - 100 * m;
      const cy = 1295 + (960 - 1295) * ana;
      p.style.width = (900 * (1 - m) + ancho * m) + 'px'; p.style.height = alto + 'px';
      p.style.top = cy + 'px'; p.style.opacity = m;
      c.style.opacity = cE * (1 - m); ch.style.opacity = 1 - suave(ent(t, T.pastilla, 0.25));
      sal.style.opacity = 1 - ana;
      $('pTxt').textContent = t < T.analiza + 0.12 ? 'Adjuntar archivo' : 'Analizando…';
      $('pClip').style.display = t < T.analiza + 0.12 ? 'block' : 'none';
      $('gira').style.display = t < T.analiza + 0.12 ? 'none' : 'block';
      $('gira').style.transform = 'rotate(' + (t * 520) + 'deg)';
      const late = t > T.analiza ? 0.5 + 0.5 * Math.abs(Math.sin((t - T.analiza) * Math.PI / 0.6)) : 0.6;
      p.style.boxShadow = '0 0 ' + (40 + 60 * late) + 'px rgba(245,182,91,' + (0.35 + 0.4 * late) + '), 0 0 ' + (120 + 120 * late) + 'px rgba(245,182,91,.22)';
      p.style.opacity = m * (1 - ent(t, T.doc - 0.3, 0.3));
    }
    // el PDF que se arrastra hasta la pastilla y se suelta
    const a = $('archivo'), f = $('flecha');
    const arr = suave(ent(t, T.pastilla + 0.15, T.suelta - T.pastilla - 0.15));
    if (t < T.pastilla + 0.1 || t > T.suelta + 0.35) { a.style.display = 'none'; f.style.display = 'none'; }
    else {
      a.style.display = f.style.display = 'block';
      const x0 = 760, y0 = 1640, x1 = 470, y1 = 1220;
      const x = x0 + (x1 - x0) * arr, y = y0 + (y1 - y0) * arr - Math.sin(arr * Math.PI) * 120;
      const cae = suave(ent(t, T.suelta, 0.35));
      a.style.left = x + 'px'; a.style.top = y + 'px';
      a.style.transform = 'rotate(' + ((1 - arr) * 14) + 'deg) scale(' + (1 - cae * 0.8) + ')'; a.style.opacity = 1 - cae;
      f.style.left = (x + 95) + 'px'; f.style.top = (y + 120) + 'px'; f.style.opacity = 1 - cae;
    }
  } else if (t < T.final) {                                   // H: la respuesta, una hoja que gira en 3D y queda de frente
    ver('doc');
    const g = sale(ent(t, T.doc, 1.25));
    const h = $('hoja');
    h.style.transform = 'perspective(1400px) rotateX(' + (52 * (1 - g)) + 'deg) rotateZ(' + (-14 * (1 - g)) + 'deg) translateY(' + (260 * (1 - g)) + 'px) scale(' + (0.86 + 0.14 * g) + ')';
    h.style.opacity = ent(t, T.doc, 0.25) * (1 - ent(t, T.final - 0.25, 0.25));
  } else {                                                    // I: el ícono, el nombre y lo que hace
    ver('fin');
    const ic = resorte(ent(t, T.final, 0.5));
    $('icoFin').style.transform = 'scale(' + ic + ') rotate(' + (1 - ic) * -90 + 'deg)';
    $('nomFin').textContent = escribir('Eclipse', t, T.letras, 0.07);
    const l = sale(ent(t, T.lema, 0.45));
    $('lema').style.top = (1100 + 30 * (1 - l)) + 'px'; $('lema').style.opacity = l;
    $('web').style.opacity = sale(ent(t, T.lema + 0.2, 0.45));
    document.body.style.opacity = 1 - ent(t, T.fin - 0.35, 0.35);
  }
}
</script></body></html>`;

(async () => {
  const navegador = await chromium.launch();
  const pagina = await navegador.newPage({ viewport: { width: W, height: H } });
  await pagina.setContent(HTML, { waitUntil: 'load' });
  await pagina.evaluate(() => document.fonts.ready);
  if (BOCETOS) {
    fs.mkdirSync(SALIDA, { recursive: true });
    const tiempos = (args[3] || '0.3,1.4,2.8,4.4,5.6,6.6,7.4,8.0,9.0,10.6,11.6,12.4,13.2').split(',').map(Number);
    for (const t of tiempos) {
      await pagina.evaluate(t => pintar(t), t);
      await pagina.screenshot({ path: path.join(SALIDA, 'boceto-' + t.toFixed(2) + '.jpg'), type: 'jpeg', quality: 85 });
    }
    await navegador.close(); return;
  }
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-t', String(DUR), '-i', AUDIO,
    '-map', '0:v', '-map', '1:a', '-af', 'afade=t=out:st=' + (DUR - 0.5) + ':d=0.5', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', SALIDA], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = Math.round(DUR * FPS);
  for (let i = 0; i < total; i++) {
    await pagina.evaluate(t => pintar(t), i / FPS);
    const cuadro = await pagina.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(cuadro)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise((r, j) => ff.on('close', c => (c === 0 ? r() : j(new Error('ffmpeg ' + c)))));
  await navegador.close();
})();
