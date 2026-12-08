# Video de TikTok de MoonOS (generado con código)

1. `node record.js` graba las 6 escenas (página web y demo) a 1080×1920 en cámara lenta x4.
   Con `ONLY=2-pagina node record.js` se repite una sola escena.
2. `python3 assemble.py` monta el video final con ffmpeg: acelera x4, añade transiciones y una pista de audio en silencio.

Requisitos: Node con Playwright (Chromium) y ffmpeg. En TikTok, añade un sonido en tendencia desde el editor de la app.

## Video 2: RAM en vivo (`moonos-ram-tiktok.mp4`)

1. Workflow «Grabar el arranque de MoonOS» con `modo=terminal` → `moonos/marketing/arranque-real/terminal.mp4`.
2. `python3 montar-terminal.py salida.mp4` → video vertical con zoom y textos.
3. La voz (`voz-ram.mp3`, ElevenLabs) se corta en sus pausas y cada frase se coloca donde
   ocurre en pantalla (p. ej. «y escribo fast fetch» en el segundo 8, mientras se escribe).

## Video 4: estilo cinematográfico (`moonos-cine.mp4`, 16:9)

Intro con una línea de neón que dibuja la órbita de la luna, títulos de sección sobre las
grabaciones reales y cierre «BETA · LLEGA EN 2027». Todo se dibuja en `cine.html` (canvas).

1. Sacar los cuadros de cada sección (30 fps, 4,6 s) de `arranque-real/*.mp4` a `cuadros/s1 … s9`
   (s3 es `web-capturas/bienvenida-inicio.png` como `still.png`); los segundos de inicio están
   en la lista `SECCIONES` de `cine.html`.
2. `node montar-cine.js cuadros ../moonos-cine.mp4` dibuja los 1515 cuadros y arma el video (sin audio:
   en TikTok se le pone un sonido).

## Video 5: la historia (`moonos-historia.mp4`, 16:9, con voz)

Mismo `cine.html`, con la parte «TENGO 13 AÑOS…» al inicio y la voz `voz-historia.mp3`.
Cuadros de 9 s por sección (CINE_MAXF=270) y tiempos cuadrados con las pausas de la voz:

    CINE_MAXF=270 CINE_TIEMPOS='{"hist":[1.7,6.9,1.4],"intro":3.6,"secs":[2.3,4.8,3.5,4.2,4.3,4.8,3.4,5.6,5.7],"outro":6.9}' \
      node montar-cine.js cuadros ../moonos-historia.mp4 voz-historia.mp3

## Video: un vistazo a MoonOS (`moonos-vistazo-tiktok.mp4`, vertical, sin voz)

Estilo «presentación de distro»: cajas con «Una nueva / distro / Linux», laptop que se acerca al
dock real (los íconos crecen con el mouse), acercamientos rápidos a la Bienvenida, la Tienda, Luna,
el menú, etc., la laptop se aleja y cierre «MÁS INFO EN: moonoslinux.com». Todo sale de
`arranque-real/` (dock, recorrido y diseno). Las escenas y sus tiempos están en `ESCENAS`.

    node montar-vistazo.js /tmp/vistazo ../moonos-vistazo-tiktok.mp4

Sin música: en TikTok se le pone el sonido desde la app.

## Video: «Fases» (`moonos-fases-tiktok.mp4`, vertical, al ritmo de «SOBER – SIPHO»)

Versión propia de la presentación: cielo de noche, «Linux / para / jugar.» en los golpes, tarjeta
de vidrio con grabaciones reales (el dock sale de `arranque-real/dock-4k.mp4`, grabado en 4K),
4 secciones marcadas con fases de la luna, la cámara entra en la luna del fondo de pantalla y esa
luz se vuelve el logo. Los cortes (`CORTES` en `montar-fases.js`) son los golpes de la canción
medidos en el video de referencia (~155 BPM): en TikTok se usa ese mismo sonido desde su inicio.

    node montar-fases.js /tmp/fases ../moonos-fases-tiktok.mp4

Grabar en 4K: workflow «Grabar el arranque de MoonOS» con `resolucion=3840x2160` (la VM usa escala
200 %, así que todo se ve del mismo tamaño pero con el doble de detalle; sale `<modo>-4k.mp4`).

## Video: MoonOS en una notebook (`moonos-notebook-tiktok.mp4`, vertical, al ritmo de «SOBER – SIPHO»)

Notebook 3D realista hecha en Blender (`notebook-3d.py`, Cycles) con la grabación real en la
pantalla, cajas «Tu nuevo / Linux / para jugar», 13 acercamientos rápidos a MoonOS y cierre
«Descárgalo gratis en moonoslinux.com». Los cortes están en los golpes de la canción (medidos con
librosa). Los pasos están al inicio de `montar-notebook.js`. El archivo del repositorio va sin
sonido: en TikTok se elige el sonido original para que quede sincronizado.

## Video: MoonOS por dentro, el código (`moonos-codigo-tiktok.mp4`, vertical, sin voz ni música)

Estilo «centro de control», cada escena con su color (cian, rosado, dorado, verde, rojo…) y resplandor: 26 escenas cortas (redes de puntos, anillos de
código, líneas, paneles con números) sobre cómo se construye MoonOS y su código real. Todo sale
del repositorio: paquetes de `packages.x86_64`, `depends=` de `hacer-paquete.sh` (y qué apps usan
cada una), líneas de cada app y plasmoide, pasos de `moonos-iso.yml`, los pasos y comprobaciones
reales de Calamares en `moonos/test-results/`, la fórmula del dock, el resorte de la Isla, etc.
Tres escenas son de Eclipse (la IA opcional de Luna), en dorado: su red neuronal (Qwen3 4B: 36 capas,
32 cabezas de atención en 8 grupos), el camino de una pregunta (Vosk → `entender()` → `usar_ia()` →
llama-server → herramientas → filtro → Piper) y sus mediciones de `moonos/moonai/resultados-2026-12-06.md`.
Las medidas de la red no están en el repositorio: son las de las fichas oficiales de Qwen3 (ver
`montar-codigo.js`).
Los cortes calzan con la canción que eligió el dueño (16,7 s, ~101 BPM: un golpe cada 0,596 s): intro
suave con el estallido creciendo, una escena por golpe desde que entra el bajo (2,48 s), cortes
fuertes al inicio de cada compás y la luna que se apaga a negro con el final de la canción. El video
se guarda sin audio (la canción no es nuestra); en TikTok se le pone con «Usar este sonido».

    FPS=60 node montar-codigo.js /tmp/codigo ../moonos-codigo-tiktok.mp4 16.733

Las escenas y los tiempos de los cortes están en `codigo.html`.
