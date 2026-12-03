// Video vertical «Un vistazo a MoonOS» (sin voz; la música se pone en TikTok).
// Mismo ritmo que los videos de presentación de distros: cajas con «Una nueva / distro / Linux»,
// laptop que se acerca al dock real, acercamientos rápidos a la Bienvenida, la Tienda, Luna...,
// la laptop se aleja y cierre «MÁS INFO EN: moonoslinux.com». Todo sale de las grabaciones
// reales de arranque-real/ (workflow «Grabar el arranque de MoonOS»).
// Uso: node montar-vistazo.js <carpeta de trabajo> <salida.mp4>
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const FPS = 30;
const REAL = path.join(__dirname, '../arranque-real');
// La grabación viene muy comprimida: se le quitan los bloques y se agranda al doble con buena
// calidad antes de acercarla, para que el dock y los textos no se vean pixeleados.
const LIMPIAR = 'deblock=filter=strong:block=8,hqdn3d=3:3:0:0,scale=3840:2160:flags=lanczos,unsharp=5:5:0.6';

// Pasa de coordenadas de la grabación (1920×1080) a coordenadas del laptop
const P = 956 / 1920, enLaptop = (x, y) => [22 + x * P, 22 + y * P];
const suave = u => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); };
const mezcla = (a, b, u) => a + (b - a) * u;

const ESCENAS = [
  { tipo: 'cajas', dur: 2.3, salida: true },
  { tipo: 'laptop', dur: 2.3, video: 'dock.mp4', desde: 10.9, camara: s => {
      // se acerca al dock y sigue el mouse que pasa por encima (los íconos crecen)
      const [dx, dy] = enLaptop(955, 1030), u = suave(s / 1.0);
      const k = { x: mezcla(500, dx, u), y: mezcla(430, dy, u), z: mezcla(1.45, 4.6, u) + s * .08,
        rx: mezcla(26, 0, u), rz: mezcla(-5, 0, u) };
      const m = Math.max(0, Math.min(1, (s - 1.25) / 1.5)), [lx, ly] = enLaptop(mezcla(850, 1053, m), 1036);
      const ent = suave((s - .7) / .35);
      k.cursor = [540 + (lx - k.x) * k.z + mezcla(260, 0, ent), 960 + (ly - k.y) * k.z + mezcla(420, 0, ent), false];
      return k; } },
  { tipo: 'toma', dur: .85, video: 'recorrido.mp4', desde: 59.5, ancho: 440, giro: 8, de: [330, 190], a: [520, 190] },
  { tipo: 'toma', dur: .85, video: 'recorrido.mp4', desde: 40.5, ancho: 470, giro: -8, de: [1000, 360], a: [1040, 400],
    clic: [1150, 700, 806, 474, .6] },
  { tipo: 'toma', dur: .85, video: 'recorrido.mp4', desde: 61, ancho: 430, giro: 6, de: [360, 640], a: [460, 650],
    clic: [640, 820, 423, 697, .6] },
  { tipo: 'toma', dur: .85, video: 'recorrido.mp4', desde: 27, ancho: 440, giro: -6, de: [820, 470], a: [900, 520],
    clic: [1060, 760, 933, 573, .6] },
  { tipo: 'toma', dur: .85, video: 'diseno.mp4', desde: 55.5, ancho: 600, giro: 6, de: [880, 520], a: [930, 525] },
  { tipo: 'toma', dur: .85, video: 'recorrido.mp4', desde: 85, ancho: 460, giro: -6, de: [280, 260], a: [330, 300] },
  { tipo: 'toma', dur: .85, video: 'diseno.mp4', desde: 31, ancho: 520, giro: 6, de: [860, 330], a: [940, 380] },
  { tipo: 'laptop', dur: 1.5, video: 'diseno.mp4', desde: 62, camara: s => {
      const u = suave(s / 1.25), z = suave((s - 1.3) / .2);
      return { x: 500, y: mezcla(291, 330, u), z: mezcla(2.3, .95, u) * (1 - z * .25), rx: mezcla(0, 14, u),
        cy: 960 - z * 120, blur: z * 10 }; } },
  { tipo: 'cierre', dur: 3.6 },
  { tipo: 'cajas', dur: 1.8 },
];

(async () => {
  const [trabajo, salida] = process.argv.slice(2);
  const cuadros = path.join(trabajo, 'cuadros'), fuentes = path.join(trabajo, 'fuentes');
  fs.rmSync(cuadros, { recursive: true, force: true }); fs.mkdirSync(cuadros, { recursive: true });
  // 1. Cuadros de las grabaciones reales para cada escena
  ESCENAS.forEach((e, i) => {
    if (!e.video) return;
    e.dir = path.join(fuentes, String(i));
    if (fs.existsSync(path.join(e.dir, '0001.jpg'))) return;
    fs.mkdirSync(e.dir, { recursive: true });
    execFileSync('ffmpeg', ['-v', 'error', '-ss', String(e.desde), '-t', String(e.dur + .2), '-i', path.join(REAL, e.video),
      '-vf', `fps=${FPS},${LIMPIAR}`, '-q:v', '2', path.join(e.dir, '%04d.jpg')]);
  });
  // 2. Dibujar cada cuadro
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(__dirname, 'vistazo.html'));
  await p.evaluate(() => window.listo); await p.waitForTimeout(300);
  let k = 0;
  for (const e of ESCENAS) {
    const n = Math.round(e.dur * FPS);
    for (let j = 0; j < n; j++, k++) {
      const s = j / FPS;
      const datos = { tipo: e.tipo, dur: e.dur, salida: e.salida, ancho: e.ancho, giro: e.giro, desde: e.de, hasta: e.a, clic: e.clic };
      if (e.dir) datos.cuadro = 'file://' + path.join(e.dir, String(Math.min(j + 1, n)).padStart(4, '0') + '.jpg');
      if (e.camara) datos.camara = e.camara(s);
      await p.evaluate(([d, s]) => { if (d.camara) { const c = d.camara; d.camara = () => c; } return window.pintar(d, s); }, [datos, s]);
      await p.screenshot({ path: path.join(cuadros, `f${String(k).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 95 });
    }
    process.stdout.write(`${e.tipo} listo (${k} cuadros)\n`);
  }
  await b.close();
  // 3. Video (con pista de audio en silencio para que TikTok lo acepte igual)
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(FPS), '-i', path.join(cuadros, 'f%05d.jpg'),
    '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-shortest', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
    '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-movflags', '+faststart', salida]);
  console.log('Video listo:', salida);
})();
