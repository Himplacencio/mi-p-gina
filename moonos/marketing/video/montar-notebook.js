// Video vertical «MoonOS en una notebook» (17 s), cortado en los golpes de «SOBER – SIPHO».
// Partes: cajas «Tu nuevo / Linux / para jugar» → notebook 3D que se acerca al dock (Blender) →
// el dock en 4K → 13 acercamientos rápidos a MoonOS → la notebook se aleja (Blender) → logo y
// «Descárgalo gratis en moonoslinux.com» (esa parte va sin música, como en el sonido original).
//
// 1. Notebook 3D (Cycles, ~30 s por cuadro con 4 núcleos):
//      cuadros de pantalla: dock-4k.mp4 desde 10,3 s (40) y recorrido.mp4 desde 59,4 s (70)
//      python notebook-3d.py -- acercar <pantalla> 40 <render-acercar>/ --muestras 32 --porcentaje 80
//      python notebook-3d.py -- alejar  <pantalla> 70 <render-alejar>/  --muestras 32 --porcentaje 80
// 2. node montar-notebook.js <trabajo> <render-acercar> <render-alejar> <salida.mp4> [música.wav]
//    Con música (por ejemplo, sacada de un video de TikTok que la tenga) sale una copia de prueba
//    con sonido; para publicar se sube sin sonido y en TikTok se elige el sonido original.
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const FPS = 30;
const REAL = path.join(__dirname, '../arranque-real');
const LIMPIAR = 'deblock=filter=strong:block=8,hqdn3d=3:3:0:0,scale=3840:2160:flags=lanczos,unsharp=5:5:0.6';
const LIMPIAR_4K = 'scale=3840:2160:flags=lanczos';
const INICIO = path.join(__dirname, '../pantalla-de-inicio-real.png');

// Golpes de la música medidos con librosa (segundos desde que empieza el video).
// [desde, hasta, escena]
const DOCK_MOUSE = t => [Math.min(1298, 620 + 6 * (t - 10.2) / .05), 1042];   // mouse del modo dock (4K)
const ESCENAS = [
  [0.00, 1.68, { tipo: 'cajas', golpes: [.05, .42, .89, 1.10] }],
  [1.68, 3.02, { tipo: 'render', carpeta: 'acercar' }],
  [3.02, 3.72, { tipo: 'toma', video: 'dock-4k.mp4', desde: 11.64, filtro: LIMPIAR_4K, ancho: 330, de: [935, 1040], a: [975, 1040], dock: true }],
  [3.72, 4.60, { tipo: 'toma', video: 'recorrido.mp4', desde: 59.5, ancho: 440, giro: 8, de: [330, 190], a: [520, 190] }],
  [4.60, 4.97, { tipo: 'toma', imagen: 'inicio', ancho: 520, giroZ: -3, de: [960, 560], a: [960, 640] }],
  [4.97, 5.76, { tipo: 'toma', video: 'recorrido.mp4', desde: 40.5, ancho: 470, giro: -8, de: [1000, 360], a: [1040, 400], clic: [1150, 700, 806, 474, .5] }],
  [5.76, 6.34, { tipo: 'toma', video: 'novedades.mp4', desde: 92, ancho: 520, giro: 7, de: [960, 690], a: [1010, 700] }],
  [6.34, 7.13, { tipo: 'toma', video: 'recorrido.mp4', desde: 61, ancho: 430, giro: -6, de: [360, 640], a: [460, 650], clic: [640, 820, 423, 697, .45] }],
  [7.13, 7.46, { tipo: 'toma', video: 'recorrido.mp4', desde: 60.5, ancho: 340, giroZ: 3, de: [255, 165], a: [285, 170] }],
  [7.46, 7.90, { tipo: 'toma', video: 'luna.mp4', desde: 49.5, ancho: 600, giro: 7, de: [900, 520], a: [960, 520] }],
  [7.90, 8.41, { tipo: 'toma', video: 'recorrido.mp4', desde: 27, ancho: 440, giro: -6, de: [820, 470], a: [900, 520], clic: [1060, 760, 933, 573, .35] }],
  [8.41, 8.87, { tipo: 'toma', video: 'terminal.mp4', desde: 16, ancho: 560, giroZ: -2, de: [400, 330], a: [470, 330] }],
  [8.87, 9.64, { tipo: 'toma', video: 'actualizar.mp4', desde: 52, ancho: 560, giro: 6, de: [900, 400], a: [980, 440] }],
  [9.64, 10.43, { tipo: 'toma', video: 'novedades.mp4', desde: 57, ancho: 560, giro: -7, de: [960, 380], a: [1000, 390], clic: [1150, 620, 1180, 352, .5] }],
  [10.43, 10.83, { tipo: 'toma', video: 'recorrido.mp4', desde: 85, ancho: 460, giro: 6, de: [280, 260], a: [330, 300] }],
  [10.83, 11.22, { tipo: 'toma', video: 'diseno.mp4', desde: 31, ancho: 520, giro: -6, de: [860, 330], a: [940, 380] }],
  [11.22, 13.55, { tipo: 'render', carpeta: 'alejar' }],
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
      const archivo = path.join(fuentes, 'inicio.png');
      if (!fs.existsSync(archivo)) {
        fs.mkdirSync(fuentes, { recursive: true });
        execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', INICIO, '-vf', 'scale=1920:1200:flags=lanczos,crop=1920:1080:0:60,scale=3840:2160:flags=lanczos', archivo]);
      }
      e.cuadro = () => 'file://' + archivo;
    } else if (e.video) {
      const dir = path.join(fuentes, `${e.video}-${e.desde}`);
      if (!fs.existsSync(path.join(dir, '0001.jpg'))) {
        fs.mkdirSync(dir, { recursive: true });
        execFileSync('ffmpeg', ['-v', 'error', '-ss', String(e.desde), '-t', String(e.dur + .3), '-i', path.join(REAL, e.video),
          '-vf', `fps=${FPS},${e.filtro || LIMPIAR}`, '-q:v', '2', path.join(dir, '%04d.jpg')]);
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
  const total = Math.round(FIN * FPS);
  for (let k = 0; k < total; k++) {
    const t = k / FPS;
    const e = (ESCENAS.find(([a, z]) => t >= a - 1e-6 && t < z - 1e-6) || ESCENAS[ESCENAS.length - 1])[2];
    const s = t - e.ini, j = Math.round(s * FPS);
    const d = { tipo: e.tipo, s, dur: e.dur, golpes: e.golpes, ancho: e.ancho, de: e.de, a: e.a, giro: e.giro, giroZ: e.giroZ, clic: e.clic };
    if (e.cuadro) d.cuadro = e.cuadro(j);
    if (e.dock) d.mouse = DOCK_MOUSE(e.desde + s);
    if (e.tipo === 'render' && e.carpeta === 'alejar') d.salidaBlur = 10 * Math.max(0, (s - (e.dur - .15)) / .15);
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
