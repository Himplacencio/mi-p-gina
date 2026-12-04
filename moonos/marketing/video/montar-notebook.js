// Video vertical «MoonOS en una notebook» (17 s), cortado en los golpes de «SOBER – SIPHO».
// Partes: cajas «Tu nuevo / Linux / para jugar» → notebook 3D que se acerca al dock (Blender) →
// el dock en 4K → 13 acercamientos rápidos a MoonOS → la notebook se aleja (Blender) → logo y
// «Descárgalo gratis en moonoslinux.com» (esa parte va sin música, como en el sonido original).
//
// 1. Notebook 3D (Cycles, ~30 s por cuadro con 4 núcleos):
//      cuadros de pantalla: dock-4k.mp4 desde 10,3 s (40) y presentacion-4k.mp4 desde 15,2 s (70): el escritorio
//      actual (fondo Seda, sin widgets). Las grabaciones «recorrido», «luna» y «musica» usan el modo
//      demo con la luna animada y widgets: no van en este video.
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
// Capturas de ventanas puestas sobre el fondo actual (Seda), sin widgets
const FONDO = path.join(__dirname, '../../profile/airootfs/usr/share/wallpapers/MoonOS-Seda/contents/images/2560x1440.jpg');
const VENTANAS = { tienda: ['../tienda.png', 430, 190], hazlo: ['../bienvenida-hazlo-tuyo.png', 460, 210] };

// Grabación hecha para este video (modo «notebook» de grabar-arranque.py, 4K): cada toma tiene su
// propia acción. El mouse no sale en las capturas de QEMU: se dibuja con las acciones guardadas.
const GRAB = 'notebook-4k.mp4';
const ACCIONES = JSON.parse(fs.readFileSync(path.join(REAL, 'tiempos-notebook-4k.json'))).acciones
  .filter(a => /^c?@/.test(a.accion))
  .map(a => ({ t: a.t, clic: a.accion.startsWith('c'), p: a.accion.replace(/^c?@/, '').split(',').map(Number) }));
function mouseEn(t) {                 // posición (con un deslizamiento corto entre puntos) y si hace clic
  let i = -1;
  while (i + 1 < ACCIONES.length && ACCIONES[i + 1].t <= t) i++;
  if (i < 0) return null;
  const a = ACCIONES[i], b = ACCIONES[i - 1];
  const u = Math.min(1, (t - a.t) / .22), e = u * u * (3 - 2 * u);
  const p = b && t - a.t < .22 && a.t - b.t > .06 ? [b.p[0] + (a.p[0] - b.p[0]) * e, b.p[1] + (a.p[1] - b.p[1]) * e] : a.p;
  return [p[0], p[1], ACCIONES.some(c => c.clic && t >= c.t && t - c.t < .14)];
}

// [desde, hasta, escena]: los cortes son los mismos del video de referencia (van en los golpes de la
// canción). Tomas planas y muy cerca, como en el original (comentario = toma del original).
const T = (desde, ancho, de, a, extra = {}) => ({ tipo: 'toma', video: GRAB, filtro: LIMPIAR_4K, desde, ancho, de, a, ...extra });
const ESCENAS = [
  [0.00, 1.36, { tipo: 'cajas', golpes: [.05, .42, .89, 1.10] }],
  [1.36, 2.90, { tipo: 'render', carpeta: 'acercar' }],                                         // la notebook se abre y se acerca
  [2.90, 3.78, T(21.0, 280, [1580, 110], [1780, 110], { libre: true })],                       // la barra de arriba
  [3.78, 4.46, T(26.0, 210, [915, 1030], [940, 1030], { libre: true })],                       // íconos gigantes con el mouse
  [4.46, 4.93, T(42.6, 520, [300, 120], [320, 135])],                                          // buscador
  [4.93, 5.69, T(48.9, 560, [880, 560], [960, 560])],                                          // escribir (contraseña)
  [5.69, 6.39, T(34.8, 620, [1620, 200], [1640, 240])],                                        // pastillas de la barra
  [6.39, 7.53, T(64.6, 360, [650, 360], [660, 440], { vel: 3 })],                              // explorador
  [7.53, 8.27, T(83.95, 1150, [960, 520], [960, 520])],                                         // ventana que aparece
  [8.27, 8.77, T(9.45, 460, [600, 440], [620, 456])],                                          // pantalla grande (color)
  [8.77, 9.60, T(52.2, 760, [930, 520], [990, 520])],                                          // aviso
  [9.60, 10.40, T(98.5, 680, [560, 551], [720, 551], { vel: 1.6, sinMouse: true })],                             // editor de texto
  [10.40, 10.74, T(40.25, 700, [330, 270], [340, 280])],                                        // lanzador
  [10.74, 11.20, T(5.0, 560, [660, 400], [700, 430])],                                         // buscador oscuro
  [11.20, 11.63, T(14.9, 560, [470, 260], [500, 280])],                                        // barra lateral
  [11.63, 13.55, { tipo: 'render', carpeta: 'alejar' }],                                       // la notebook se aleja y se cierra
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
  const total = Math.round(FIN * FPS);
  for (let k = 0; k < total; k++) {
    const t = k / FPS;
    const e = (ESCENAS.find(([a, z]) => t >= a - 1e-6 && t < z - 1e-6) || ESCENAS[ESCENAS.length - 1])[2];
    const s = t - e.ini, j = Math.round(s * FPS);
    const d = { tipo: e.tipo, s, dur: e.dur, golpes: e.golpes, ancho: e.ancho, de: e.de, a: e.a, giro: e.giro, giroZ: e.giroZ, clic: e.clic, libre: e.libre };
    if (e.video === GRAB && !e.sinMouse) d.mouse = mouseEn(e.desde + s * (e.vel || 1));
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
