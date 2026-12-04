// Video vertical «Fases»: presentación de MoonOS con diseño propio, cortado al ritmo de la música.
// Los cortes (CORTES) caen en los golpes de la canción «SOBER – SIPHO» tal como suena en el sonido
// de TikTok desde su inicio (~155 BPM): en TikTok se elige ese sonido y queda sincronizado.
// Uso: node montar-fases.js <carpeta de trabajo> <salida.mp4>
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const FPS = 30;
const REAL = path.join(__dirname, '../arranque-real');
// Quita los bloques de compresión y lleva todo a 3840×2160 (las grabaciones 4K quedan igual)
const LIMPIAR = 'deblock=filter=strong:block=8,hqdn3d=3:3:0:0,scale=3840:2160:flags=lanczos,unsharp=5:5:0.6';
const LIMPIAR_4K = 'scale=3840:2160:flags=lanczos';

// Golpes de la música (segundos desde el inicio del video)
const CORTES = [0, 1.43, 2.97, 3.83, 4.54, 5.01, 5.77, 6.47, 7.61, 8.34, 8.84, 9.67, 10.47, 10.80, 11.27, 11.70, 13.65, 16.96];
const GOLPES_INTRO = [0.30, 0.55, 1.07];
const GOLPES_CIERRE = [0.39, 0.97, 1.55];

// Dock: la grabación en 4K si está, si no la normal. En la 4K el mouse recorre el dock de
// x=620 a x=1298 (6 px cada 0,05 s) desde el segundo 10,2 de la grabación.
const DOCK_4K = fs.existsSync(path.join(REAL, 'dock-4k.mp4'));
const DOCK = DOCK_4K
  ? { video: 'dock-4k.mp4', desde: 11.7, filtro: LIMPIAR_4K, mouse: s => [Math.min(1298, 620 + 6 * (11.7 + s - 10.2) / .05), 1042] }
  : { video: 'dock.mp4', desde: 11.9, filtro: LIMPIAR, mouse: s => [Math.min(1053, 850 + (s - .1) / 1.5 * 203), 1036] };

const SECCIONES = ['Diseño propio', 'Todo a un clic', 'Luna te ayuda', 'Listo para jugar'];
// Tomas entre cortes: sección, video, segundo, encuadre (centro inicial/final y ancho en px de 1920×1080)
const TOMAS = [
  { sec: 0, ...DOCK, ancho: 440, de: [945, 1005], a: [970, 1005], alto: 560, libre: true },
  { sec: 0, video: 'recorrido.mp4', desde: 59.6, ancho: 600, de: [430, 300], a: [470, 330] },
  { sec: 1, video: 'recorrido.mp4', desde: 40.6, ancho: 640, de: [980, 470], a: [1010, 500] },
  { sec: 1, video: 'recorrido.mp4', desde: 27, ancho: 560, de: [880, 480], a: [910, 500] },
  { sec: 1, video: 'novedades.mp4', desde: 92, ancho: 680, de: [990, 680], a: [1010, 690] },
  { sec: 1, video: 'recorrido.mp4', desde: 61, ancho: 600, de: [420, 640], a: [450, 650] },
  { sec: 2, video: 'luna.mp4', desde: 49.5, ancho: 780, de: [940, 520], a: [970, 520] },
  { sec: 2, video: 'diseno.mp4', desde: 55.4, ancho: 780, de: [940, 520], a: [960, 520] },
  { sec: 3, video: 'novedades.mp4', desde: 57, ancho: 800, de: [960, 440], a: [960, 460] },
  { sec: 3, video: 'terminal.mp4', desde: 16, ancho: 780, de: [500, 420], a: [560, 430] },
  { sec: 3, video: 'actualizar.mp4', desde: 52, ancho: 780, de: [960, 480], a: [960, 500] },
  { sec: 3, video: 'instalador.mp4', desde: 15, ancho: 800, de: [1000, 470], a: [1000, 480] },
  { sec: 3, video: 'instalador.mp4', desde: 82, ancho: 800, de: [1055, 480], a: [1055, 480] },
  { sec: 3, video: 'diseno.mp4', desde: 31, ancho: 800, de: [940, 420], a: [960, 430] },
];
const VIAJE = { video: 'recorrido.mp4', desde: 57.5, de: [1290, 420], luna: [1340, 350] };

(async () => {
  const [trabajo, salida] = process.argv.slice(2);
  const cuadros = path.join(trabajo, 'cuadros'), fuentes = path.join(trabajo, 'fuentes');
  fs.rmSync(cuadros, { recursive: true, force: true }); fs.mkdirSync(cuadros, { recursive: true });
  const extraer = (nombre, video, desde, dur, filtro = LIMPIAR) => {
    const dir = path.join(fuentes, nombre);
    if (!fs.existsSync(path.join(dir, '0001.jpg'))) {
      fs.mkdirSync(dir, { recursive: true });
      execFileSync('ffmpeg', ['-v', 'error', '-ss', String(desde), '-t', String(dur + .3), '-i', path.join(REAL, video),
        '-vf', `fps=${FPS},${filtro}`, '-q:v', '2', path.join(dir, '%04d.jpg')]);
    }
    const n = fs.readdirSync(dir).length;
    return j => 'file://' + path.join(dir, String(Math.min(j + 1, n)).padStart(4, '0') + '.jpg');
  };
  TOMAS.forEach((m, i) => {
    m.ini = CORTES[i + 1]; m.fin = CORTES[i + 2];
    m.cuadro = extraer(`t${i}-${m.video}-${m.desde}`, m.video, m.desde, m.fin - m.ini, m.filtro);
  });
  const nV = TOMAS.length + 1;
  VIAJE.ini = CORTES[nV]; VIAJE.fin = CORTES[nV + 1];
  VIAJE.cuadro = extraer(`viaje-${VIAJE.desde}`, VIAJE.video, VIAJE.desde, VIAJE.fin - VIAJE.ini);
  const FIN = CORTES[CORTES.length - 1];

  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(__dirname, 'fases.html'));
  await p.waitForTimeout(300);
  const total = Math.round(FIN * FPS);
  for (let k = 0; k < total; k++) {
    const t = k / FPS;
    let d;
    if (t < CORTES[1]) d = { tipo: 'intro', t, s: t, dur: CORTES[1], golpes: GOLPES_INTRO };
    else if (t < VIAJE.ini) {
      const i = TOMAS.findIndex(m => t >= m.ini && t < m.fin), m = TOMAS[i], s = t - m.ini;
      const ini = TOMAS.find(x => x.sec === m.sec).ini;
      d = { tipo: 'toma', t, s, dur: m.fin - m.ini, cuadro: m.cuadro(Math.round(s * FPS)), ancho: m.ancho, de: m.de, a: m.a,
        alto: m.alto || 1100, chip: `FASE ${m.sec + 1} / ${SECCIONES.length}`, titulo: SECCIONES[m.sec],
        tituloAnterior: m.sec > 0 ? SECCIONES[m.sec - 1] : undefined, nSeccion: m.sec, sSeccion: t - ini,
        mouse: m.mouse ? m.mouse(s) : null, libre: !!m.libre };
      if (i > 0 && s < .2) d.anterior = await p.evaluate(() => window.ultimoFijo);
    } else if (t < VIAJE.fin) {
      const s = t - VIAJE.ini;
      d = { tipo: 'viaje', t, s, dur: VIAJE.fin - VIAJE.ini, cuadro: VIAJE.cuadro(Math.round(s * FPS)), de: VIAJE.de, luna: VIAJE.luna };
    } else d = { tipo: 'cierre', t, s: t - VIAJE.fin, golpes: GOLPES_CIERRE };
    await p.evaluate(d => window.pintar(d), d);
    // el último cuadro de cada toma queda guardado para la transición de la siguiente
    const sig = (k + 1) / FPS;
    if (d.tipo === 'toma' && TOMAS.some(m => sig >= m.fin && t < m.fin)) await p.evaluate(() => { window.ultimoFijo = window.ultimo; });
    await p.screenshot({ path: path.join(cuadros, `f${String(k).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 95 });
    if (k % 60 === 0) process.stdout.write(`${t.toFixed(1)} s\n`);
  }
  await b.close();
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(FPS), '-i', path.join(cuadros, 'f%05d.jpg'),
    '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-shortest', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
    '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-movflags', '+faststart', salida]);
  console.log('Video listo:', salida);
})();
