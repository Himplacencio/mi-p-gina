// Dibuja las escenas planas cuadro por cuadro.
//   node dibujar.js <escena|pantalla> <carpeta de texturas> <salida> <ancho> <pasos de estela> <t,t,t…>
// Los cuadros se llaman como el número de cuadro a 60 FPS (en «pantalla», contado desde 13,5 s).
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
const [cual, tex, sal, ancho, pasos, ts] = process.argv.slice(2); fs.mkdirSync(sal, {recursive: true});
const d = (f, m) => `data:${m};base64,` + fs.readFileSync(f).toString('base64'), dia = path.join(__dirname, '../../../profile/airootfs/usr/share/fonts/moonos/MoonOSDia.ttf');
(async () => {
  const b = await chromium.launch(), p = await b.newPage(); p.on('pageerror', e => { console.error('Error', e.message); process.exit(1); });
  await p.setContent(`<style>@font-face{font-family:Dia;src:url(${d(dia, 'font/ttf')})}@font-face{font-family:"JetBrains Mono";font-weight:100 800;src:url(${d(path.join(__dirname, 'letra/jetbrains-mono.woff2'), 'font/woff2')})}</style><canvas id=l></canvas><p style="font:400 20px Dia">2027</p><p style="font:500 20px 'JetBrains Mono'">x</p><p style="font:500 20px Inter">x</p>`);
  await p.addScriptTag({path: path.join(__dirname, 'escenas.js')});
  await p.evaluate(async o => { await document.fonts.ready; for (const n in o) { const i = new Image(); i.src = o[n]; await i.decode(); IMG[n] = i; } }, {logo: d(path.join(__dirname, '../bola/iconos/moonos.png'), 'image/png'), ...(fs.existsSync(path.join(tex, 'nubes.png')) ? {nubes: d(path.join(tex, 'nubes.png'), 'image/png')} : {})});
  for (const t of ts.split(',').map(Number)) {
    const j = await p.evaluate(([t, a, n, q]) => { cuadro(l, t, a, n, q); return l.toDataURL('image/jpeg', .96); }, [t, +ancho, +pasos, cual]);
    fs.writeFileSync(path.join(sal, cual === 'pantalla' ? String(Math.round((t - 13.5) * 60)).padStart(4, '0') + '.jpg' : String(Math.round(t * 60)).padStart(5, '0') + '.jpg'), Buffer.from(j.split(',')[1], 'base64'));
  }
  await b.close();
})();
