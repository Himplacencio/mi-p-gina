// Textos del video, en PNG transparentes: node textos.js <carpeta> [ancho] [paso]
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
const [sal, ancho = '1080', paso = '1'] = process.argv.slice(2), k = +ancho / 1080; fs.mkdirSync(sal, {recursive: true});
const logo = 'data:image/png;base64,' + fs.readFileSync(path.join(__dirname, 'iconos/moonos.png')).toString('base64');
const html = `<style>*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;position:relative;font-family:Inter,sans-serif;color:#fff;text-align:center;background:transparent;overflow:hidden}
.t{position:absolute;left:0;width:1080px;will-change:filter}h1{font-weight:700;font-size:132px;letter-spacing:-.035em;line-height:128px}h2{font-weight:650;font-size:92px;letter-spacing:-.03em;line-height:100px}</style>
<div class=t id=a style="top:191px"><h1>Esto es<br>Linux.</h1></div>
<div class=t id=b style="top:243px"><h2>Un clic.</h2></div>
<div class=t id=c style="top:243px"><h2>Se apagan las luces.</h2></div>
<div class=t id=d style="top:142px"><img src="${logo}" style="width:192px;height:192px;display:block;margin:0 auto 14px"><h2 style="font-weight:700;font-size:96px">MoonOS</h2></div>
<div class=t id=e style="top:1330px"><div style="font-size:42px;color:#a5a3b3;letter-spacing:-.01em">Linux gratis para jugar</div><div style="display:inline-block;margin-top:34px;background:#fff;color:#0b0a14;border-radius:99px;padding:0 44px;height:96px;line-height:95px;font-weight:650;font-size:41px;letter-spacing:-.015em">moonoslinux.com</div></div>`;
// [id, entra, dura entrando, sale, dura saliendo]
const T = [['a', -.45, .35, .84, .32], ['b', 1.36, .3, 2.16, .3], ['c', 14.72, .32, 15.62, .32], ['d', 16.08, .4, 18.32, .36], ['e', 16.18, .4, 18.32, .36], ['a', 18.75, .35, 99, 1]];
const su = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
(async () => {
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1080, height: 1920}, deviceScaleFactor: k}); await p.setContent(html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150);
  let antes = '', ult = '';
  for (let f = 0; f < 1152; f += +paso) {
    const t = f / 60, v = {a: 0, b: 0, c: 0, d: 0, e: 0};
    for (const [i, e, de, s, ds] of T) v[i] = Math.max(v[i], su((t - e) / de) * (1 - su((t - s) / ds)));
    const est = JSON.stringify(v), n = path.join(sal, String(f).padStart(4, '0') + '.png');
    if (est === antes) { fs.copyFileSync(ult, n); continue; }
    await p.evaluate(v => { for (const i in v) { const e = document.getElementById(i); e.style.opacity = v[i]; e.style.visibility = v[i] ? '' : 'hidden'; e.style.filter = v[i] < 1 ? `blur(${(1 - v[i]) * 17}px)` : 'none'; } }, v);
    await p.screenshot({path: n, omitBackground: true}); antes = est; ult = n;
  }
  await b.close();
})();
