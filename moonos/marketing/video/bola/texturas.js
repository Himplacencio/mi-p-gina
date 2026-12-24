// Dibuja las texturas de la bola: pantalla (clara y oscura), teclas del dock, panel de control y puntero.
// node texturas.js <carpeta con clara.png y oscura.png> <carpeta de salida>
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
const [fondos, sal] = process.argv.slice(2); fs.mkdirSync(sal, {recursive: true});
const dato = f => { const e = path.extname(f).slice(1); return `data:image/${{svg: 'svg+xml', png: 'png', jpg: 'jpeg'}[e]};base64,${fs.readFileSync(f).toString('base64')}`; };
const ico = n => dato(path.join(__dirname, 'iconos', n));
const S = (d, x = '') => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" ${x}>${d}</svg>`;
const I = {
  luna: S('<path d="M20 14.2A8.3 8.3 0 0 1 9.8 4a8.3 8.3 0 1 0 10.2 10.2z" fill="currentColor"/>'),
  sol: S('<circle cx="12" cy="12" r="4.2" fill="currentColor"/><path d="M12 2.6v2M12 19.4v2M2.6 12h2M19.4 12h2M5.4 5.4l1.4 1.4M17.2 17.2l1.4 1.4M5.4 18.6l1.4-1.4M17.2 6.8l1.4-1.4"/>'),
  candado: S('<rect x="5" y="10.5" width="14" height="10" rx="2.6" fill="currentColor"/><path d="M8 10.5V7.8a4 4 0 0 1 8 0v2.7"/>'),
  pantallas: S('<rect x="3" y="4.5" width="18" height="12" rx="2.2"/><path d="M12 16.5v3.4M8 20h8"/>'),
  apagar: S('<path d="M12 3.2v8.4M6.6 6.6a7.7 7.7 0 1 0 10.8 0"/>'),
  wifi: S('<path d="M3 9.4a13 13 0 0 1 18 0M6.2 13a8.4 8.4 0 0 1 11.6 0M9.3 16.4a4 4 0 0 1 5.4 0"/><circle cx="12" cy="19.4" r=".9" fill="currentColor"/>'),
  bt: S('<path d="M7 7.6l10 8.8-5 4.2V3.4l5 4.2-10 8.8"/>'),
  avion: S('<path d="M12 2.8c1 0 1.6 1.2 1.6 2.8v4l7 4.2v2l-7-2.2v4.2l2.2 1.7v1.6L12 20.2l-3.8.9v-1.6l2.2-1.7v-4.2l-7 2.2v-2l7-4.2v-4c0-1.6.6-2.8 1.6-2.8z" fill="currentColor" stroke="none"/>'),
  campana: S('<path d="M6 16.5h12l-1.6-2.2V10a4.4 4.4 0 0 0-8.8 0v4.3zM10.4 19.6a1.8 1.8 0 0 0 3.2 0M4 4l16 16"/>'),
  volB: S('<path d="M5 9.6h3.2L12.6 6v12l-4.4-3.6H5z" fill="currentColor"/>'),
  vol: S('<path d="M3 9.6h3.2L10.6 6v12l-4.4-3.6H3z" fill="currentColor"/><path d="M14 9.2a4 4 0 0 1 0 5.6M16.8 6.6a7.6 7.6 0 0 1 0 10.8"/>'),
  control: S('<rect x="3" y="4.4" width="18" height="6.4" rx="3.2"/><rect x="3" y="13.2" width="18" height="6.4" rx="3.2"/><circle cx="6.4" cy="7.6" r="1.7" fill="currentColor"/><circle cx="17.6" cy="16.4" r="1.7" fill="currentColor"/>'),
  play: S('<path d="M7 4.6v14.8L19.4 12z" fill="currentColor"/>'), pausa: S('<path d="M8.4 5v14M15.6 5v14" stroke-width="4"/>'),
  sig: S('<path d="M4 6v12l8-6zM12.4 6v12l8-6z" fill="currentColor"/>'), ant: S('<path d="M20 6v12l-8-6zM11.6 6v12l-8-6z" fill="currentColor"/>'),
};
const base = 'margin:0;font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased';
// ---------- pantalla: 16 x 9 unidades, 240 px por unidad ----------
const U = 240;
function pantalla(oscura) {
  const c = oscura ? '#f3f1ff' : '#17132e', z = .125 * U, ic = (k, x, t = .15) => `<div style="position:absolute;left:${(x - t / 2) * U}px;top:${z - t / 2 * U}px;width:${t * U}px;height:${t * U}px">${I[k]}</div>`;
  return `<body style="${base};width:${16 * U}px;height:${9 * U}px;position:relative;overflow:hidden;background:url(${dato(path.join(fondos, oscura ? 'oscura.png' : 'clara.png'))}) 0 0/100% 100%;color:${c}">
  <div style="position:absolute;inset:0 0 auto 0;height:${.25 * U}px;background:${oscura ? 'rgba(8,7,20,.72)' : 'rgba(255,255,255,.42)'}"></div>
  <img src="${ico('moonos.png')}" style="position:absolute;left:${.14 * U}px;top:${.04 * U}px;width:${.17 * U}px">
  <div style="position:absolute;left:${.42 * U}px;top:0;line-height:${.25 * U}px;font-size:${.118 * U}px;font-weight:700">Escritorio</div>
  <div style="position:absolute;left:${7.5 * U}px;top:${.04 * U}px;width:${U}px;height:${.17 * U}px;border-radius:99px;background:#000"><div style="width:${.09 * U}px;margin:${.04 * U}px auto;color:#cfc8ff">${I.luna}</div></div>
  ${ic('sol', 13.55)}${ic('bt', 13.83)}${ic('wifi', 14.11)}${ic('vol', 14.4)}${ic('control', 14.7)}
  <div style="position:absolute;right:${.14 * U}px;top:0;line-height:${.25 * U}px;font-size:${.112 * U}px;font-weight:600;font-feature-settings:'tnum'">mié 23 dic 10:08</div></body>`;
}
// ---------- teclas del dock: fondo de la tecla y dibujo por separado (el dibujo da el relieve) ----------
const T = {
  apps: ['linear-gradient(#ffffff,#e9e7f2)', `<div style="position:absolute;inset:0;display:grid;grid-template-columns:repeat(3,1fr);gap:9%;padding:20%">${['#5fd45b', '#f4c23c', '#f08c34', '#e2433a', '#a9adb8', '#ec5670', '#a45ad6', '#3fa9f5', '#5cc7a0'].map(k => `<i style="background:${k};border-radius:24%"></i>`).join('')}</div>`],
  archivos: ['linear-gradient(#59b4fb,#1f74d8)', `<svg viewBox="0 0 100 100" style="position:absolute;inset:0"><path d="M20 30a5 5 0 0 1 5-5h16l7 8h27a5 5 0 0 1 5 5v8H20z" fill="#155aa8"/><rect x="24" y="38" width="52" height="20" rx="2.5" fill="#fff"/><path d="M20 48h27l6-5h27v27a5 5 0 0 1-5 5H25a5 5 0 0 1-5-5z" fill="#bfe2ff"/></svg>`],
  cenit: ['linear-gradient(160deg,#c4b8ff,#6f5ee2)', null], steam: ['linear-gradient(#0a7fa8,#12233f)', null],
  tienda: ['linear-gradient(#ffffff,#e6e8ec)', `<svg viewBox="0 0 100 100" style="position:absolute;inset:0"><circle cx="50" cy="50" r="32" fill="none" stroke="#3fae12" stroke-width="7"/><path d="M42 31h16v17h11L50 68 31 48h11z" fill="#46bd14"/></svg>`],
  eclipse: ['#07060c', `<img src="${ico('moonos-eclipse.png')}" style="position:absolute;left:3%;top:3%;width:94%">`],
  luna: ['radial-gradient(circle at 45% 45%,#5a45b8,#221a55 75%)', `<svg viewBox="0 0 100 100" style="position:absolute;inset:0"><path d="M58 60A21 21 0 1 1 42 30a17 17 0 0 0 16 30z" fill="#f1edff"/><g fill="none" stroke="#b7a6ff" stroke-width="4.4" stroke-linecap="round"><path d="M64 45a11 11 0 0 1 3 16"/><path d="M69 38a20 20 0 0 1 5 29"/><path d="M75 31a30 30 0 0 1 7 42"/></g></svg>`],
  terminal: ['linear-gradient(#4a5558,#2b3234)', `<svg viewBox="0 0 100 100" style="position:absolute;inset:0"><path d="M34 27l24 23-24 23" fill="none" stroke="#fff" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/><path d="M58 74h16" stroke="#aeb8ba" stroke-width="7" stroke-linecap="round"/></svg>`],
  papelera: ['linear-gradient(#d9d8e0,#b4b2c0)', `<svg viewBox="0 0 100 100" style="position:absolute;inset:0"><path d="M28 34h44l-4.5 42a5 5 0 0 1-5 4.4h-25a5 5 0 0 1-5-4.4z" fill="#f7f7fb"/><rect x="23" y="24" width="54" height="8" rx="4" fill="#f7f7fb"/><path d="M42 24v-3a3 3 0 0 1 3-3h10a3 3 0 0 1 3 3v3" fill="none" stroke="#f7f7fb" stroke-width="5"/><path d="M42 44l1.6 26M58 44l-1.6 26M50 44v26" stroke="#a9a7b6" stroke-width="3.6" stroke-linecap="round"/></svg>`],
};
// cenit y steam ya son una tecla: se dibujan enteros, agrandados hasta el borde
const entero = {cenit: [ico('cenit.svg'), 113], steam: [ico('steam.svg'), 119]};
function tecla(n, solo) {
  const [f, d] = T[n]; const dib = d || `<img src="${entero[n][0]}" style="position:absolute;left:${50 - entero[n][1] / 2}%;top:${50 - entero[n][1] / 2}%;width:${entero[n][1]}%">`;
  return `<body style="${base};width:768px;height:768px;position:relative;overflow:hidden;background:${solo ? 'transparent' : f}">${dib}</body>`;
}
// ---------- panel: x 13.4..16, y .2..4.6; 460 px por unidad; solo letras e íconos ----------
const P = 460, X0 = 13.4, Y0 = .2;
const px = (x, y, w, h) => `position:absolute;left:${(x - X0) * P}px;top:${(y - Y0) * P}px;width:${w * P}px;height:${h * P}px`;
function pastilla(x, y, k, a, b, on, c = 1) {
  return `<div style="${px(x + .08, y - .19, .38, .38)};border-radius:50%;background:${on ? '#fff' : 'rgba(255,255,255,.26)'};color:${on ? '#5b48d8' : '#fff'};display:flex"><div style="width:62%;margin:auto;line-height:0">${I[k]}</div></div>
  <div style="${px(x + .53 - (1 - c) * .2, y - .16, .72, .34)};display:flex;flex-direction:column;justify-content:center;white-space:nowrap;line-height:1.18"><b style="font-size:${.115 * c * P}px;font-weight:650">${a}</b>${b ? `<span style="font-size:${.092 * c * P}px;opacity:.85">${b}</span>` : ''}</div>`;
}
function panel(e) {
  return `<body style="${base};width:${2.6 * P}px;height:${4.4 * P}px;position:relative;overflow:hidden;background:transparent;color:#fff">
  ${pastilla(13.5, .56, 'wifi', 'Wi-Fi', 'Conectado', 1)}${pastilla(13.5, 1.2, 'bt', 'Bluetooth', 'Encendido', 1)}${pastilla(14.72, 1.93, 'avion', 'Avión', 'Apagado', 0, .9)}${pastilla(14.72, 2.58, 'campana', 'No molestar', e ? 'Hasta mañana' : '', e, .9)}
  <div style="${px(14.9, .4, .34, .34)};border-radius:${.07 * P}px;background:radial-gradient(circle at 64% 34%,#fff3d6 0 17%,#ffb45e 18%,#7a4bd8 62%,#2a1c66)"></div>
  <div style="${px(14.9, .8, .95, .3)};line-height:1.2;white-space:nowrap"><b style="font-size:${.118 * P}px;font-weight:650">Claro de luna</b><br><span style="font-size:${.095 * P}px;opacity:.85">Debussy</span></div>
  <div style="${px(14.94, 1.15, .2, .2)}">${I.ant}</div><div style="${px(15.24, 1.15, .2, .2)}">${e ? I.pausa : I.play}</div><div style="${px(15.54, 1.15, .2, .2)}">${I.sig}</div>
  ${[['luna', 13.79, 1.93], ['candado', 14.41, 1.93], ['pantallas', 13.79, 2.58], ['apagar', 14.41, 2.58]].map(([k, x, y]) => `<div style="${px(x - .13, y - .13, .26, .26)}">${I[k]}</div>`).join('')}
  ${[['Pantalla', 3.2, 'sol', 'sol'], ['Sonido', 3.83, 'volB', 'vol']].map(([n, y, a, b]) => `<div style="${px(13.63, y - .22, 1, .18)};font-size:${.115 * P}px;font-weight:650;line-height:${.18 * P}px">${n}</div><div style="${px(13.62, y - .01, .17, .17)}">${I[a]}</div><div style="${px(15.6, y - .02, .19, .19)}">${I[b]}</div>`).join('')}
  <div style="${px(13.9, 4.24, 1.6, .22)};text-align:center;font-size:${.115 * P}px;font-weight:600;line-height:${.21 * P}px">Editar controles</div></body>`;
}
const puntero = `<body style="${base};background:transparent"><svg viewBox="0 0 24 24" width="256" height="256"><path d="M5 2.5v16.6l4.3-4 2.7 6.2 2.9-1.3-2.7-6h5.9z" fill="#111" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/></svg></body>`;
(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  const foto = async (html, w, h, n, transp) => { await p.setViewportSize({width: Math.round(w), height: Math.round(h)}); await p.setContent(html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(80); await p.screenshot({path: path.join(sal, n), omitBackground: !!transp}); };
  await foto(pantalla(false), 16 * U, 9 * U, 'pantalla-clara.png'); await foto(pantalla(true), 16 * U, 9 * U, 'pantalla-oscura.png');
  for (const n in T) { await foto(tecla(n), 768, 768, `tecla-${n}.png`); await foto(tecla(n, true), 768, 768, `relieve-${n}.png`, true); }
  await foto(panel(0), 2.6 * P, 4.4 * P, 'panel-0.png', true); await foto(panel(1), 2.6 * P, 4.4 * P, 'panel-1.png', true); await foto(puntero, 256, 256, 'puntero.png', true);
  await b.close();
})();
