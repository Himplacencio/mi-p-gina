// Video vertical «MoonOS en una notebook» con el DISEÑO NUEVO (estilo macOS: isla, panel, dock con
// íconos MoonOS-Sur y botones de ventana a la izquierda). Mismo esquema y mismos cortes que
// montar-notebook.js (en los golpes de «SOBER – SIPHO»): cajas → la notebook se abre y se acerca →
// tomas rápidas → la notebook se aleja y se cierra → logo.
//
// Grabaciones (workflow «Grabar el arranque», con la ISO de prueba): rediseno-4k.mp4 (isla, panel,
// explorador) y notebook-4k.mp4 (dock, menú, Luna, Tienda, terminal…).
// 1. Pantalla de la notebook: cuadros de rediseno-4k.mp4 (dock desde 10,4 s; escritorio desde 6,9 s)
//      python notebook-3d.py -- acercar <pa> 42 <fa>/ --hasta 40 --muestras 32 --porcentaje 80
//      python notebook-3d.py -- alejar  <pb> 72 <fb>/ --hasta 70 --muestras 32 --porcentaje 80
// 2. node montar-notebook-mac.js <trabajo> <fa> <fb> <salida.mp4> [música.wav]
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const FPS = 30;
const REAL = path.join(__dirname, '../arranque-real');
const LIMPIAR = 'scale=3840:2160:flags=lanczos';
const LIMPIAR_4K = LIMPIAR;
const PALABRAS = ['MoonOS', 'nuevo', 'diseño'];

// El mouse no sale en las capturas de QEMU: se dibuja con las acciones guardadas de cada grabación
const ACC = {};
function acciones(video) {
  if (!ACC[video]) {
    const j = JSON.parse(fs.readFileSync(path.join(REAL, 'tiempos-' + video.replace(/\.mp4$/, '') + '.json')));
    ACC[video] = j.acciones;
  }
  return ACC[video];
}
const cuando = (video, accion) => acciones(video).find(a => a.accion === accion).t;
function mouseEn(video, t) {
  const L = acciones(video).filter(a => /^c?@/.test(a.accion))
    .map(a => ({ t: a.t, clic: a.accion.startsWith('c'), p: a.accion.replace(/^c?@/, '').split(',').map(Number) }));
  let i = -1;
  while (i + 1 < L.length && L[i + 1].t <= t) i++;
  if (i < 0) return null;
  const a = L[i], b = L[i - 1];
  const u = Math.min(1, (t - a.t) / .22), e = u * u * (3 - 2 * u);
  const p = b && t - a.t < .22 && a.t - b.t > .06 ? [b.p[0] + (a.p[0] - b.p[0]) * e, b.p[1] + (a.p[1] - b.p[1]) * e] : a.p;
  return [p[0], p[1], L.some(c => c.clic && t >= c.t && t - c.t < .14)];
}

const NB = 'notebook-4k.mp4', RD = 'rediseno-4k.mp4';
const T = (video, desde, ancho, de, a, extra = {}) => ({ tipo: 'toma', video, filtro: LIMPIAR_4K, desde, ancho, de, a, ...extra });
const ESCENAS = [
  [0.00, 1.36, { tipo: 'cajas', golpes: [.05, .42, .89, 1.10] }],
  [1.36, 2.90, { tipo: 'render', carpeta: 'acercar' }],                                              // la notebook se abre y se acerca
  [2.90, 3.78, T(RD, cuando(RD, 'audionext') - .2, 240, [930, 70], [960, 70], { libre: true })],       // la isla cambia de canción
  [3.78, 4.46, T(NB, 26.0, 210, [915, 1030], [940, 1030], { libre: true })],                            // íconos gigantes con el mouse
  [4.46, 5.25, T(RD, cuando(RD, 'c@960,18') + 1.0, 520, [960, 200], [960, 215])],                       // el panel de la isla se abre
  [5.25, 5.69, T(RD, cuando(RD, 'c@1110,104') - .3, 300, [1060, 110], [1080, 110])],                   // siguiente canción
  [5.69, 6.39, T(RD, cuando(RD, 'meta_l-e') + 2.2, 320, [620, 250], [660, 270])],                       // botones a la izquierda
  [6.39, 7.53, T(RD, cuando(RD, 'meta_l-e') + 3.0, 620, [900, 480], [960, 500])],                       // explorador con íconos nuevos
  [7.53, 8.27, T(NB, 83.95, 1150, [960, 520], [960, 520])],                                             // ventana que aparece
  [8.27, 8.77, T(NB, 9.45, 460, [600, 440], [620, 456])],                                               // color
  [8.77, 9.60, T(NB, 52.2, 760, [930, 520], [990, 520])],                                               // Luna
  [9.60, 10.40, T(NB, 98.5, 680, [560, 551], [720, 551], { vel: 1.6, sinMouse: true })],                // terminal
  [10.40, 10.74, T(RD, cuando(RD, 'volumeup') + .4, 300, [960, 30], [960, 30], { libre: true })],       // la isla muestra el volumen
  [10.74, 11.20, T(NB, 40.25, 700, [330, 270], [340, 280])],                                            // menú
  [11.20, 11.63, T(RD, cuando(RD, 'c@300,248') + 2.5, 700, [700, 400], [700, 420])],                    // «Hazlo tuyo»: Estilo macOS
  [11.63, 13.55, { tipo: 'render', carpeta: 'alejar' }],                                            // la notebook se aleja y se cierra
  [13.55, 16.88, { tipo: 'cierre' }],
];

(async () => {
  const [trabajo, rAcercar, rAlejar, salida, musica] = process.argv.slice(2);
  const RENDERS = { acercar: rAcercar, alejar: rAlejar };
  const cuadros = path.join(trabajo, 'cuadros'), fuentes = path.join(trabajo, 'fuentes');
  fs.rmSync(cuadros, { recursive: true, force: true }); fs.mkdirSync(cuadros, { recursive: true });
  for (const [a, z, e] of ESCENAS) {
    e.ini = a; e.dur = z - a;
    if (e.tipo === 'render') {
      const lista = fs.readdirSync(RENDERS[e.carpeta]).filter(f => f.endsWith('.jpg')).sort();
      e.cuadro = j => 'file://' + path.join(RENDERS[e.carpeta], lista[Math.min(j, lista.length - 1)]);
    } else if (e.imagen) {
      const archivo = path.join(fuentes, e.imagen + '.png');
      if (!fs.existsSync(archivo)) {
        fs.mkdirSync(fuentes, { recursive: true });
        const [ventana, x, y] = VENTANAS[e.imagen];
        execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', FONDO, '-i', path.join(__dirname, ventana), '-filter_complex',
          `[0]scale=1920:1080[f];[1]format=rgba,colorchannelmixer=rr=0:gg=0:bb=0:aa=.6,boxblur=24[s];[f][s]overlay=${x}:${y + 10}[fs];[fs][1]overlay=${x}:${y},scale=3840:2160:flags=lanczos`, archivo]);
      }
      e.cuadro = () => 'file://' + archivo;
    } else if (e.video) {
      const dir = path.join(fuentes, `${e.video}-${e.desde}-${e.vel || 1}`);
      if (!fs.existsSync(path.join(dir, '0001.jpg'))) {
        fs.mkdirSync(dir, { recursive: true });
        const vel = e.vel || 1;
        execFileSync('ffmpeg', ['-v', 'error', '-ss', String(e.desde), '-t', String((e.dur + .3) * vel), '-i', path.join(REAL, e.video),
          '-vf', `setpts=PTS/${vel},fps=${FPS},${e.filtro || LIMPIAR}`, '-q:v', '2', path.join(dir, '%04d.jpg')]);
      }
      const n = fs.readdirSync(dir).length;
      e.cuadro = j => 'file://' + path.join(dir, String(Math.min(j + 1, n)).padStart(4, '0') + '.jpg');
    }
  }
  const FIN = ESCENAS[ESCENAS.length - 1][1];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(__dirname, 'notebook.html'));
  await p.evaluate(() => window.listo); await p.waitForTimeout(300);
  await p.evaluate(w => { ['p1', 'p2', 'p3'].forEach((id, i) => { document.getElementById(id).textContent = w[i]; }); }, PALABRAS);
  const total = Math.round(FIN * FPS);
  for (let k = 0; k < total; k++) {
    const t = k / FPS;
    const e = (ESCENAS.find(([a, z]) => t >= a - 1e-6 && t < z - 1e-6) || ESCENAS[ESCENAS.length - 1])[2];
    const s = t - e.ini, j = Math.round(s * FPS);
    const d = { tipo: e.tipo, s, dur: e.dur, golpes: e.golpes, ancho: e.ancho, de: e.de, a: e.a, giro: e.giro, giroZ: e.giroZ, clic: e.clic, libre: e.libre };
    if (e.video && !e.sinMouse) d.mouse = mouseEn(e.video, e.desde + s * (e.vel || 1));
    if (e.cuadro) d.cuadro = e.cuadro(j);
    if (e.tipo === 'render' && e.carpeta === 'alejar') d.salidaBlur = 0;
    await p.evaluate(d => window.pintar(d), d);
    await p.screenshot({ path: path.join(cuadros, `f${String(k).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 95 });
    if (k % 90 === 0) process.stdout.write(`${t.toFixed(1)} s\n`);
  }
  await b.close();
  const audio = musica ? ['-i', musica] : ['-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo'];
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(FPS), '-i', path.join(cuadros, 'f%05d.jpg'), ...audio,
    '-t', String(FIN), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k',
    '-movflags', '+faststart', salida]);
  console.log('Video listo:', salida);
})();
