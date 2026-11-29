// Video vertical «MoonOS ya tiene su página: moonoslinux.com» (voz: voz-dominio.mp3)
// Partes: navegador escribiendo el dominio → la página real (scroll) → la demo → la página
// (descarga) → cierre. Uso: node montar-dominio.js <carpeta de cuadros> <captura de la demo>
const { chromium } = require('playwright');
const path = require('path');
const FPS = 30, FIN = 27.72;
const RAIZ = path.resolve(__dirname, '../../..');
const ESCENAS = [   // [desde, hasta, tipo, scroll inicial, scroll final]
  [0.00, 4.45, 'intro'],
  [4.45, 8.10, 'pagina', 0, 260],
  [8.10, 13.60, 'pagina', 1430, 3020],
  [13.60, 18.60, 'demo'],
  [18.60, 22.60, 'pagina', 5380, 5660],
  [22.60, FIN, 'cierre'],
];
const SUBS = [
  [0.00, 2.70, 'moonos ya tiene<br>su propia página 🌐'],
  [2.70, 4.45, 'moonoslinux.com ✨'],
  [4.45, 8.10, 'descárgalo gratis 👇'],
  [8.10, 13.60, 'modo juego, luna, tienda<br>y actualizaciones 🎮'],
  [13.60, 18.60, 'o pruébalo directo<br>en el navegador 🖱️'],
  [18.60, 22.60, 'gratis y basado en<br>arch linux 🐧'],
  [26.30, FIN, '¿qué les parece? 👇'],
];
const suave = u => u * u * (3 - 2 * u);
(async () => {
  const [salida, demo] = process.argv.slice(2);
  const b = await chromium.launch();
  const tarjetas = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await tarjetas.goto('file://' + path.join(__dirname, 'dominio.html'));
  await tarjetas.evaluate(src => { document.getElementById('img-demo').src = src; }, 'file://' + demo);
  await tarjetas.evaluate(() => window.listo); await tarjetas.waitForTimeout(500);
  const web = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  await web.goto('file://' + path.join(RAIZ, 'index.html')); await web.waitForTimeout(1200);
  for (let y = 0; y < 8000; y += 500) { await web.evaluate(v => scrollTo(0, v), y); await web.waitForTimeout(40); }
  await web.addStyleTag({ content: `#sub-video{position:fixed;left:20px;right:20px;top:115px;z-index:99999;text-align:center;
    font:800 31px/1.18 Inter,"Noto Sans",sans-serif;color:#fff;-webkit-text-stroke:5.5px #000;paint-order:stroke fill;pointer-events:none}
    #velo-video{position:fixed;left:0;right:0;top:0;height:250px;z-index:99998;pointer-events:none;
      background:linear-gradient(180deg,rgba(11,9,32,.96) 0,rgba(11,9,32,.9) 62%,rgba(11,9,32,0) 100%)}
    html{scroll-behavior:auto!important}` });
  await web.evaluate(() => { const d = document.createElement('div'); d.id = 'sub-video'; document.body.appendChild(d);
    const v = document.createElement('div'); v.id = 'velo-video'; document.body.appendChild(v); });
  const total = Math.round(FIN * FPS);
  for (let k = 0; k < total; k++) {
    const t = k / FPS;
    const sub = (SUBS.find(([a, z]) => t >= a && t < z) || [0, 0, ''])[2];
    const [a, z, tipo, y0, y1] = ESCENAS.find(([a, z]) => t >= a && t < z) || ESCENAS[ESCENAS.length - 1];
    const archivo = path.join(salida, `f${String(k).padStart(5, '0')}.png`);
    if (tipo === 'pagina') {
      const y = y0 + (y1 - y0) * suave((t - a) / (z - a));
      await web.evaluate(([y, s]) => { scrollTo(0, y); document.getElementById('sub-video').innerHTML = s; }, [y, sub]);
      await web.screenshot({ path: archivo });
    } else {
      await tarjetas.evaluate(([e, tt, s]) => window.render(e, tt, s), [tipo, t - a, sub]);
      await tarjetas.screenshot({ path: archivo });
    }
  }
  await b.close();
  console.log(`${total} cuadros`);
})();
