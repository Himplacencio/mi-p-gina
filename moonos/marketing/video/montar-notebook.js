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

// Golpes de la música medidos con librosa (segundos desde que empieza el video).
// [desde, hasta, escena]
const DOCK_MOUSE = t => [Math.min(1298, 620 + 6 * (t - 10.2) / .05), 1042];   // mouse del modo dock (4K)
const ESCENAS = [
  [0.00, 1.68, { tipo: 'cajas', golpes: [.05, .42, .89, 1.10] }],
  [1.68, 3.02, { tipo: 'render', carpeta: 'acercar' }],
  // cada toma copia el tipo de toma del video original en ese mismo golpe (comentario = toma original)
  [3.02, 3.72, { tipo: 'toma', video: 'dock-4k.mp4', desde: 12.6, filtro: LIMPIAR_4K, ancho: 230, de: [950, 1052], a: [985, 1052], dock: true, libre: true }], // dos íconos gigantes
  [3.72, 4.60, { tipo: 'toma', video: 'presentacion-4k.mp4', filtro: LIMPIAR_4K, desde: 41.4, ancho: 520, giro: 7, de: [300, 230], a: [340, 260] }],   // búsqueda en fotos
  [4.60, 4.97, { tipo: 'toma', video: 'presentacion-4k.mp4', filtro: LIMPIAR_4K, desde: 45.2, ancho: 420, giroZ: -3, de: [700, 500], a: [720, 500] }], // avatar
  [4.97, 5.76, { tipo: 'toma', video: 'presentacion-4k.mp4', filtro: LIMPIAR_4K, desde: 47.4, ancho: 620, giro: -6, de: [960, 560], a: [1010, 570] }], // contraseña
  [5.76, 6.34, { tipo: 'toma', video: 'presentacion-4k.mp4', filtro: LIMPIAR_4K, desde: 5.4, ancho: 520, giro: 7, de: [620, 420], a: [660, 460], clic: [900, 700, 610, 506, .45] }], // barra con pastillas
  [6.34, 7.46, { tipo: 'toma', video: 'presentacion-4k.mp4', filtro: LIMPIAR_4K, desde: 21.9, vel: 3, ancho: 340, giro: -5, de: [690, 400], a: [700, 440] }], // explorador
  [7.46, 8.41, { tipo: 'toma', video: 'presentacion-4k.mp4', filtro: LIMPIAR_4K, desde: 63.1, ancho: 520, giro: 6, de: [760, 380], a: [800, 420], clic: [1050, 700, 802, 470, .6] }], // reproductor
  [8.41, 8.87, { tipo: 'toma', video: 'presentacion-4k.mp4', filtro: LIMPIAR_4K, desde: 2.6, ancho: 400, giroZ: 3, de: [560, 330], a: [600, 360], clic: [760, 600, 684, 456, .3] }], // reloj grande
  [8.87, 9.64, { tipo: 'toma', video: 'presentacion-4k.mp4', filtro: LIMPIAR_4K, desde: 50, ancho: 700, giro: -7, de: [960, 520], a: [1010, 520] }],   // notificación
  [9.64, 10.43, { tipo: 'toma', video: 'presentacion-4k.mp4', filtro: LIMPIAR_4K, desde: 74.5, ancho: 540, giro: 6, de: [460, 290], a: [640, 300] }], // editor
  [10.43, 10.83, { tipo: 'toma', video: 'presentacion-4k.mp4', filtro: LIMPIAR_4K, desde: 39.8, ancho: 460, giroZ: -3, de: [280, 160], a: [320, 200] }], // lanzador
  [10.83, 11.22, { tipo: 'toma', video: 'presentacion-4k.mp4', filtro: LIMPIAR_4K, desde: 9.3, ancho: 400, giro: -6, de: [330, 300], a: [360, 320] }], // app de reloj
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
