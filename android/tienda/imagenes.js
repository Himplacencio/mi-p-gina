// Arma las imágenes de la ficha de la Play Store a partir de las capturas (moonos-android-ficha.yml):
//   node imagenes.js <carpeta de capturas> <carpeta de salida>
// Salen: portada 1024×500 y seis capturas de 1080×1920 con su título. Las pantallas son las de la app, sin retocar.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const [cap, sal] = process.argv.slice(2).map(p => path.resolve(p)), A = path.join(__dirname, '..', 'assets'), RES = path.join(__dirname, '..', 'res', 'drawable');
const d64 = (f, m) => `data:${m};base64,${fs.readFileSync(f).toString('base64')}`;
const fondo = n => d64(path.join(A, 'fondos', n + '.jpg'), 'image/jpeg'), foto = n => d64(path.join(cap, n + '.png'), 'image/png'), letra = n => d64(path.join(A, 'letra', n), 'font/otf');
const estilo = `<style>@font-face{font-family:I;src:url(${letra('inter-semibold.otf')})}@font-face{font-family:D;src:url(${letra('dia.ttf')})}
*{box-sizing:border-box;margin:0}body{font-family:I;color:#fff;overflow:hidden;background:#07080d}
.f{position:absolute;inset:-60px;background-size:cover;background-position:center 30%;filter:blur(34px) brightness(.5) saturate(1.1)}
.tel{position:absolute;border-radius:var(--r);background:#05060a;padding:var(--b);box-shadow:0 0 0 2px #ffffff2e,0 40px 90px #000b}.tel img{display:block;width:100%;border-radius:calc(var(--r) - var(--b))}</style>`;
const pasos = [['1-inicio', 'El día, en grande', 'dunas'], ['6-dock', 'Un dock que crece\nbajo tu dedo', 'dunas'], ['2-apps', 'Todas tus apps,\ncon buscador', 'dunas'], ['3-fondos', 'Nueve fondos propios,\no una foto tuya', 'aurora'], ['4-controles', 'Los controles,\na un toque', 'cumbre'], ['9-aligerar', 'Mira qué apps\nocupan más espacio', 'abismo']];
(async () => {
  fs.mkdirSync(sal, { recursive: true }); const b = await chromium.launch();
  const una = async (html, w, h, n) => { const p = await b.newPage({ viewport: { width: w, height: h } }); await p.setContent(estilo + html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200); await p.screenshot({ path: path.join(sal, n), type: 'jpeg', quality: 95 }); await p.close(); };
  for (const [i, [f, t, g]] of pasos.entries()) { if (!fs.existsSync(path.join(cap, f + '.png'))) { console.log('falta', f); continue; }
    const dos = t.includes('\n');
    await una(`<div class="f" style="background-image:url(${fondo(g)})"></div><h1 style="position:absolute;left:60px;right:60px;top:${dos ? 92 : 128}px;text-align:center;font-size:76px;line-height:1.14;letter-spacing:-.025em;white-space:pre-line">${t}</h1>
      <div class="tel" style="--r:74px;--b:14px;width:716px;left:182px;top:340px"><img src="${foto(f)}"></div>`, 1080, 1920, `captura-${i + 1}.jpg`); }
  await una(`<div class="f" style="background-image:url(${fondo('aurora')});inset:0;filter:brightness(1.15) saturate(1.1);background-position:center 26%"></div><div style="position:absolute;inset:0;background:linear-gradient(90deg,#0b1233d9,#14205566 60%,#14205500)"></div>
    <img src="${d64(path.join(RES, 'luna_icono.png'), 'image/png')}" style="position:absolute;left:8px;top:72px;width:250px"><div style="position:absolute;left:66px;top:270px;font-size:72px;letter-spacing:-.03em">MoonOS</div><div style="position:absolute;left:70px;top:364px;font-size:27px;color:#ffffffd0">Otra pantalla de inicio para tu celular</div>
    ${fs.existsSync(path.join(cap, '1-inicio.png')) ? `<div class="tel" style="--r:34px;--b:7px;width:262px;left:690px;top:44px;transform:rotate(6deg)"><img src="${foto('1-inicio')}"></div>` : ''}`, 1024, 500, 'portada-1024x500.jpg');
  await b.close();
})();
