// Video vertical «MoonOS por dentro: el código» (sin voz ni música; la música se pone en TikTok
// con «Usar este sonido»). Estilo de los videos de «centro de control»: cortes cada 2 golpes
// (~0,55 s), pantallas negras con redes de puntos, líneas, código y paneles con números.
// Cada escena con su color, como el video de referencia. Los números, nombres y el código salen DEL REPOSITORIO (nada inventado):
// paquetes de packages.x86_64, dependencias de hacer-paquete.sh, líneas de cada app y plasmoide,
// pasos del workflow de la ISO, pasos reales de Calamares de moonos/test-results, etc.
// Los cortes calzan con los del video de referencia (medidos con ffmpeg: el golpe es cada 0,2757 s).
// Uso: [FPS=60] node montar-codigo.js <carpeta de trabajo> <salida.mp4> [segundos]
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const RAIZ = path.join(__dirname, '../../..');
const PERFIL = path.join(RAIZ, 'moonos/profile');
const AIR = path.join(PERFIL, 'airootfs');
const PRUEBAS = path.join(RAIZ, 'moonos/test-results');
const FPS = +(process.env.FPS || 30);  // FPS=60 node montar-codigo.js … para la versión más fluida
const leer = f => fs.readFileSync(f, 'utf8');
const sinColor = s => s.replace(/\x1b\[[0-9;?]*[a-zA-Z]/g, '').replace(/\x1b\][^\x1b\x07]*(\x07|\x1b\\)/g, '');
const lineas = f => leer(f).split('\n');
const desde = (ls, re, n) => { const i = Math.max(0, ls.findIndex(l => re.test(l))); return { n0: i + 1, ls: ls.slice(i, i + n) }; };

function datos() {
  // --- paquetes, con su sección (los comentarios «# --- Sección ---» de packages.x86_64)
  const CAT = [[/base/i, 'BASE SYSTEM'], [/arranque/i, 'BOOT · DISKS · INSTALLER'], [/llaves|espejos/i, 'KEYS · MIRRORS · TUNING'],
    [/red|sonido/i, 'NETWORK · AUDIO'], [/plasma/i, 'KDE PLASMA 6'], [/drivers/i, 'GPU DRIVERS'], [/juegos/i, 'GAMING'],
    [/impresoras/i, 'PRINT · SCAN'], [/virtuales/i, 'VIRTUAL MACHINES']];
  const cats = [], pk = [];
  for (const l of lineas(path.join(PERFIL, 'packages.x86_64'))) {
    const m = l.match(/^#\s*---\s*(.+?)\s*-+\s*$/);
    if (m) { const c = CAT.find(([re]) => re.test(m[1])); cats.push(c ? c[1] : m[1].toUpperCase()); continue; }
    const p = l.trim();
    if (p && !p.startsWith('#')) pk.push({ n: p, c: Math.max(0, cats.length - 1) });
  }
  // --- apps propias y plasmoides, con sus líneas reales
  const bin = path.join(AIR, 'usr/local/bin');
  const apps = fs.readdirSync(bin).sort().map(n => { const t = leer(path.join(bin, n)); return { n, l: t.split('\n').length - 1, t }; });
  const plDir = path.join(AIR, 'usr/share/plasma/plasmoids');
  const pl = fs.readdirSync(plDir).sort().map(n => {
    const ui = path.join(plDir, n, 'contents/ui');
    const fs2 = fs.existsSync(ui) ? fs.readdirSync(ui).filter(f => /\.(qml|js)$/.test(f)) : [];
    return { n, l: fs2.reduce((a, f) => a + leer(path.join(ui, f)).split('\n').length - 1, 0) };
  });
  // --- depends= de moonos-base y qué apps usan cada una (búsqueda real en el código)
  const pkgsh = leer(path.join(RAIZ, 'moonos/paquete/hacer-paquete.sh'));
  const deps = pkgsh.match(/depends=\(([\s\S]*?)\)/)[1].split(/\s+/).filter(Boolean);
  const BUSCA = { python: /python3/, 'python-pyqt6': /PyQt6/, 'python-pyqt6-webengine': /QtWebEngine/, 'qt6-multimedia': /QtMultimedia/,
    'qt6-multimedia-ffmpeg': /QtMultimedia/, 'python-mutagen': /mutagen/, 'pacman-contrib': /checkupdates|paccache/,
    libnotify: /notify-send/, 'llama-cpp': /llama-server/, 'ggml-vulkan': /vulkan/i, 'layer-shell-qt': /layer.?shell/i,
    cups: /\bcups\b|lpstat/, avahi: /avahi/, 'nss-mdns': /mdns/, hplip: /hplip|hp-setup/ };
  const usa = apps.map(a => deps.map(d => (BUSCA[d] || new RegExp(d.replace(/[-+.]/g, '\\$&'))).test(a.t)));
  // --- workflow de la ISO: nombres reales de los pasos (traducidos al inglés técnico)
  const TRAD = [[/liberar/i, 'FREE DISK SPACE'], [/construir/i, 'BUILD ISO · ARCH LINUX'], [/tamaño/i, 'SIZE CHECK ≤ 4 GB'],
    [/subir/i, 'UPLOAD ISO'], [/probar/i, 'VM TEST · QEMU + KVM'], [/guardar los resultados de la prueba/i, 'SAVE TEST RESULTS'],
    [/publicar/i, 'PUBLISH · GITHUB RELEASES'], [/candidata/i, 'ISO CANDIDATE'], [/instalar/i, 'INSTALL · CALAMARES'],
    [/guardar/i, 'SAVE TO BRANCH']];
  const pasos = [...leer(path.join(RAIZ, '.github/workflows/moonos-iso.yml')).matchAll(/^\s*- name:\s*(.+)$/gm)]
    .map(m => { const t = TRAD.find(([re]) => re.test(m[1])); return t ? t[1] : m[1]; });
  // --- Calamares: secuencia del instalador y pasos reales con su hora (prueba en VM, UEFI)
  const conf = leer(path.join(AIR, 'usr/share/moonos/calamares/settings.conf'));
  const bloque = k => (conf.match(new RegExp(`- ${k}:\\n((?:\\s+- .+\\n)+)`)) || ['', ''])[1].split('\n').map(l => l.replace(/^\s*-\s*/, '').trim()).filter(Boolean);
  const log = sinColor(leer(path.join(PRUEBAS, 'calamares-uefi/instalacion.log')));
  const jobs = [];
  let hora = null;
  for (const l of log.split('\n')) {
    const h = l.match(/^(\d\d):(\d\d):(\d\d) \[/); if (h) hora = +h[1] * 3600 + +h[2] * 60 + +h[3];
    const j = l.match(/Starting job "(.+?)" \( (\d+) \/ (\d+) \)/);
    if (j && hora !== null) jobs.push({ n: j[1].replace(/<\/?pre>/g, ''), i: +j[2], de: +j[3], h: hora });
  }
  const res = leer(path.join(PRUEBAS, 'resumen.txt'));
  const resCal = leer(path.join(PRUEBAS, 'calamares-uefi/resumen.txt'));
  const CHK = [[/partición EFI/, 'EFI PARTITION · FAT32'], [/GRUB carga \/boot\/vmlinuz/, 'GRUB → vmlinuz-linux-zen · root=UUID'],
    [/GRUB carga initramfs/, 'GRUB → initramfs-linux-zen.img'], [/idéntico/, 'KERNEL ON DISK == PACKAGE'],
    [/fallback.img existe/, 'initramfs fallback EXISTS'], [/initramfs-linux-zen.img existe/, 'initramfs-linux-zen.img EXISTS'],
    [/vmlinuz-linux-zen no tiene huecos/, 'vmlinuz · NO HOLES'], [/zen.img no tiene huecos/, 'initramfs · NO HOLES'],
    [/fallback.img no tiene huecos/, 'fallback · NO HOLES'], [/vmlinuz-linux-zen está guardado/, 'vmlinuz · STORED UNCOMPRESSED'],
    [/zen.img está guardado/, 'initramfs · STORED UNCOMPRESSED'], [/fallback.img está guardado/, 'fallback · STORED UNCOMPRESSED'],
    [/arrancó el kernel/, 'KERNEL linux-zen BOOTED'], [/graphical.target/, 'graphical.target REACHED'], [/SDDM/, 'SDDM LOGIN SCREEN UP']];
  const checks = resCal.split('\n').filter(l => l.includes('✅')).map(l => {
    const c = CHK.find(([re]) => re.test(l)); const tam = l.match(/\((\d+M)\)/);
    return (c ? c[1] : l.replace('✅', '').trim()) + (tam ? ` · ${tam[1]}` : '');
  });
  const lsblk = (log.match(/NAME FSTYPE[\s\S]*?btrfs[^\n]*/) || [''])[0].split('\n').map(l => l.replace(/\s+$/, ''));
  const arr = sinColor(leer(path.join(PRUEBAS, 'instalacion-uefi/arranque.log')));
  const ia = lineas(path.join(AIR, 'usr/local/bin/moonos-ia'));
  const modelos = [...ia.join('\n').matchAll(/"(Qwen3-[^"]+\.gguf)", (\d+)/g)].map(m => ({ n: m[1], b: +m[2] }));
  const dockXml = leer(path.join(AIR, 'usr/share/plasma/plasmoids/org.moonos.dock/contents/config/main.xml'));
  const prof = lineas(path.join(PERFIL, 'profiledef.sh'));
  const luna = lineas(path.join(bin, 'moonos-luna'));
  const dock = lineas(path.join(plDir, 'org.moonos.dock/contents/ui/main.qml'));
  const isla = lineas(path.join(plDir, 'org.moonos.isla/contents/ui/Isla.qml'));
  const yml = lineas(path.join(RAIZ, '.github/workflows/moonos-iso.yml'));
  // Eclipse (la IA de Luna): cómo la enciende moonos-ia, sus herramientas y las mediciones guardadas
  const iaTxt = ia.join('\n'), num = (re, d) => +((iaTxt.match(re) || [0, d])[1]);
  const md = leer(path.join(RAIZ, 'moonos/moonai/resultados-2026-12-06.md'));
  const eclipse = {
    puerto: num(/MOONOS_IA_PUERTO", "(\d+)"/, 8095), ctx: num(/"-c", "(\d+)"/, 0), ngl: num(/"-ngl", "(\d+)"/, 0),
    maxTok: num(/"max_tokens": (\d+)/, 0), temp: num(/"temperature": ([\d.]+)/, 0), topP: num(/"top_p": ([\d.]+)/, 0),
    hist: num(/historial\[-(\d+):\]/, 0),
    herramientas: [...(iaTxt.match(/HERRAMIENTAS = \[[\s\S]*?\n\]/) || [''])[0].matchAll(/"name": "(\w+)"/g)].map(m => m[1]),
    cpu: ((md.match(/Procesador: ([^·\n]+)/) || ['', ''])[1]).replace(/\(R\)|CPU|@.*$/g, '').replace(/\s+/g, ' ').trim(),
    hilos: +((md.match(/(\d+) hilos/) || [0, 0])[1]),
    medido: [...md.matchAll(/^\| (Qwen3 [\d.]+B) \| (\S+) \| (\d+) MiB \| ([\d.]+) s \| (\d+) MiB \| (\d+) MiB \| ([\d.]+) \|/gm)]
      .map(m => ({ n: m[1], f: m[2], mib: +m[3], carga: +m[4], ram: +m[5], pico: +m[6], tps: +m[7] })),
    // Medidas de la red de Qwen3: no están en el repositorio; son las de las fichas oficiales de Qwen en Hugging Face
    // (Qwen/Qwen3-1.7B y Qwen/Qwen3-4B: capas, cabezas de atención GQA y config.json del 4B).
    red: { 'Qwen3 1.7B': { capas: 28, q: 16, kv: 8, ctx: 32768 }, 'Qwen3 4B': { capas: 36, q: 32, kv: 8, ancho: 2560, ffn: 9728, ctx: 32768 } },
  };
  const git = a => execFileSync('git', ['-C', RAIZ, ...a]).toString().trim();
  return {
    eclipse, cats, pk, deps, usa, pasos, jobs, checks, lsblk, modelos,
    apps: apps.map(a => ({ n: a.n, l: a.l })), pl,
    show: bloque('show'), exec: bloque('exec'),
    iso: +(res.match(/ISO: ([\d.]+) GB/) || [0, 0])[1], ram: +(res.match(/RAM usada: (\d+)/) || [0, 0])[1],
    ramMax: +(res.match(/≤ (\d+) MiB/) || [0, 0])[1],
    kernel: (resCal.match(/\((\d[\w.-]+-zen)\)/) || ['', ''])[1],
    grub: (arr.match(/GNU GRUB\s+version [^\s]+/) || ['GNU GRUB'])[0].replace(/\s+/g, ' '),
    entradas: [...new Set([...arr.matchAll(/\*?(MoonOS Linux, with Linux linux-zen(?: \(fallback initramfs\))?)/g)].map(m => m[1]))],
    zoom: +(dockXml.match(/name="zoom"[\s\S]*?<default>([\d.]+)</) || [0, 1.3])[1],
    apagar: +(ia.join('\n').match(/MOONOS_IA_APAGAR", "(\d+)"/) || [0, 600])[1],
    commits: +git(['rev-list', '--count', 'HEAD']), fecha: git(['log', '-1', '--format=%cs']),
    bootmodes: (prof.join('\n').match(/bootmodes=\(([^)]*)\)/) || ['', ''])[1].replace(/'/g, '').split(/\s+/).filter(Boolean),
    comp: (prof.join('\n').match(/airootfs_image_tool_options=\(([^)]*)\)/) || ['', ''])[1].replace(/'/g, ''),
    lunaLen: luna.map(l => l.length),
    code: {
      luna: desde(luna, /^def entender\(/, 26), dock: desde(dock, /cuánto crece/, 24), isla: desde(isla, /^Item \{/, 24),
      pkgbuild: desde(pkgsh.split('\n'), /^pkgname=moonos-base/, 22), vm: desde(yml, /Probar la ISO/, 22),
      prof: desde(prof, /^iso_name=/, 22), ia: desde(ia, /^MODELOS = \{/, 22),
      ia2: desde(ia, /^def vigilar\(/, 22), conversar: desde(ia, /^def conversar\(/, 26),
      usarIa: desde(luna, /^def usar_ia\(/, 22), luna2: desde(luna, /lo que Luna nunca hace/, 22),
    },
    iaFn: ia.map(l => (l.match(/^def (\w+)\(/) || [])[1]).filter(Boolean),
    pkgsh: pkgsh.split('\n'),
  };
}

(async () => {
  const [trabajo, salida, segArg] = process.argv.slice(2);
  const SEG = +(segArg || 15);
  const cuadros = path.join(trabajo, 'cuadros');
  fs.rmSync(cuadros, { recursive: true, force: true }); fs.mkdirSync(cuadros, { recursive: true });
  const D = datos();
  fs.writeFileSync(path.join(trabajo, 'datos.json'), JSON.stringify(D, null, 1));
  const navegador = await chromium.launch();
  const pagina = await navegador.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await pagina.goto('file://' + path.join(__dirname, 'codigo.html'));
  await pagina.evaluate(d => window.preparar(d), D);
  await pagina.evaluate(() => document.fonts.ready);
  const N = Math.round(SEG * FPS);
  for (let f = 0; f < N; f++) {
    await pagina.evaluate(t => window.dibujar(t), f / FPS);
    await pagina.screenshot({ path: path.join(cuadros, String(f).padStart(4, '0') + '.png') });
    if (f % 60 === 0) process.stdout.write(`cuadro ${f}/${N}\n`);
  }
  await navegador.close();
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-framerate', String(FPS), '-i', path.join(cuadros, '%04d.png'),
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', salida], { stdio: 'inherit' });
  console.log('listo:', salida);
})();
