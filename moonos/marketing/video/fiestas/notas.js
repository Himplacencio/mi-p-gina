// Notitas de la pared (PNG): node notas.js <carpeta>
const {chromium} = require('playwright'), path = require('path'), fs = require('fs'); const sal = process.argv[2]; fs.mkdirSync(sal, {recursive: true});
const letra = 'data:font/woff2;base64,' + fs.readFileSync(path.join(__dirname, 'letra/caveat.woff2')).toString('base64');
const N = {rosa: ['#f7a8d4', '#4a2340', 'feliz<br>navidad'], amarilla: ['#f8dd8e', '#4d3b12', 'gracias<br>por estar'], celeste: ['#b9e6f5', '#173b4a', 'nos vemos<br>en 2027'], lila: ['#cbbcff', '#2c2057', 'MoonOS<br>+ tú']};
(async () => {
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 400, height: 400}});
  for (const [n, [f, c, t]] of Object.entries(N)) {
    await p.setContent(`<style>@font-face{font-family:Mano;src:url(${letra})}body{margin:0;width:400px;height:400px;background:linear-gradient(160deg,${f},${f} 60%,#0000000d);background-color:${f};display:flex;align-items:center;justify-content:center;font:600 92px/84px Mano;color:${c};text-align:center;transform-origin:center}div{transform:rotate(-4deg)}</style><div>${t}</div>`);
    await p.evaluate(() => document.fonts.ready); await p.screenshot({path: path.join(sal, `nota-${n}.png`)});
  }
  await b.close();
})();
