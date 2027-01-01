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

## Video: cómo actualizar MoonOS con Luna (`moonos-actualizar-luna-tiktok.mp4`, vertical, con voz)

Voz `voz-actualizar.mp3` (37 s). Las palabras entran justo cuando la voz las dice: los segundos salen del
workflow «Transcribir una voz» (`.github/workflows/transcribir-voz.yml`, faster-whisper; se lee en el registro).
Las ventanas son capturas reales de las apps (en modo Live, Actualizaciones no actualiza, por eso no sirve la VM):

    export QT_QPA_PLATFORM=offscreen QT_SCALE_FACTOR=2 MOONOS_DRY=1 PATH=../../profile/airootfs/usr/local/bin:$PATH
    B=../../profile/airootfs/usr/local/bin
    MOONOS_SHOT=/tmp/c/luna.png MOONOS_SHOT_TEXTO="actualiza el sistema" MOONOS_SHOT_MS=2500 python3 $B/moonos-luna
    MOONOS_NOVEDADES=../../profile/airootfs/usr/share/moonos/novedades.json MOONOS_SHOT=/tmp/c/novedades.png python3 $B/moonos-novedades
    python3 capturas-actualizar.py $B/moonos-actualizar /tmp/c/act
    node montar-actualizar.js /tmp/c voz-actualizar.mp3 ../moonos-actualizar-luna-tiktok.mp4

Actualizaciones usa datos de ejemplo (`MOONOS_DRY=1`) y el video lo dice debajo de la ventana.

## Video: MoonOS es software libre (`montar-libre.js`, 16:9, sin voz)

Mismo ritmo que un anuncio en motion design que mandó el dueño (20 de diciembre de 2026): medialuna sobre blanco,
aspas 3D con «MoonOS ahora es software libre», el código real de `moonos-canal`, `git clone`, tarjetas con lo que
MoonOS ya hace, la app Actualizaciones con el canal Beta (`canal-beta.png`), «Busco testers» y el logo con el nombre.
Los cortes están en `E`, en los mismos segundos que ese video.

    node montar-libre.js <sonido> salida.mp4
    node montar-libre.js --vertical <sonido> salida.mp4   # 9:16 para TikTok

El sonido no se guarda en el repositorio (es el de otro video): se pasa al armarlo.

## Video: Fortnite en MoonOS, Epic respondió (`montar-fortnite-respuesta.js`, 9:16, sin voz)

Sigue al video de la prueba en un PC real. Muestra lo que ya funciona (Secure Boot, kernel para el antitrampas,
NVIDIA firmado), la respuesta real de Epic (por ahora solo aceptan distros grandes; más adelante quieren abrirse a
las más pequeñas), qué significa y que mientras tanto Fortnite se juega en la nube. Sin logos de Fortnite ni de Epic.
Las fotos no van en el repositorio: `correo.jpg` (con el logo, los nombres y el correo tapados) y `terminal.jpg`.

    node montar-fortnite-respuesta.js <carpeta-fotos> salida.mp4 [--sonido archivo]

## Video: ya puedes apoyar MoonOS (`donaciones/`, 9:16, unos 35 s)

Lo pidió el dueño el 28 de diciembre de 2026, al encender el botón de Ko-fi de la página. La luna va creciendo mientras se
cuenta, y la página que sale en el celular es la de verdad (`index.html`). La música es propia (`sonido.py`), con el carácter del
video de referencia que mandó el dueño: 136 golpes por minuto, grave y cálida. Las escenas caen en el compás.

    cd donaciones
    python3 sonido.py musica.wav [voz.wav]      # con voz, la música baja sola mientras se habla
    node montar.js video musica.wav salida.mp4

Los segundos de cada frase están en `tiempos.json`: cuando llegue la voz, se miden con `silencedetect` y se cambian ahí.
Texto para la voz:

> MoonOS es gratis. Y lo va a seguir siendo. Pero hacerlo lleva tiempo, y hacen falta herramientas. Por eso, ya puedes
> apoyar el proyecto. Entra a moonoslinux punto com, busca «Apoya el proyecto», y toca Donar. Con eso vamos a comprar
> mejores herramientas, probar MoonOS en más equipos y sacar más mejoras. ¿No puedes donar? No pasa nada. Úsalo,
> cuéntanos qué falla, y compártelo. Gracias.

No prometer montos, fechas ni premios a cambio: donar es voluntario y la descarga es la misma para todos.

### La versión corta (`corto.js`, 16 s)

La pidió el dueño el 29 de diciembre de 2026, con el estilo de un anuncio de referencia: fondo de colores que fluye, letras que entran una
por una desenfocadas, tarjetas inclinadas, un muro que gira y acercamientos rápidos. Todo lo que se ve es de MoonOS (ideas dibujadas
aquí, fondos, capturas y la tarjeta de «Apoya el proyecto»). No lleva voz. Las cuatro ideas (`IDEAS`: servidor para Eclipse, MoonOS Lite,
widgets en la isla y tablets) van como pregunta, «¿Qué más funciones podemos agregar?»: ninguna está prometida ni tiene fecha.

    cd donaciones
    TIEMPOS=corto.json python3 sonido.py musica.wav
    FPS=60 node corto.js video musica.wav salida.mp4      # PARTE=0/4, 1/4… reparte el trabajo (sale sin audio y se une después)

El audio del video de referencia es de otra persona: **no va en el repositorio**, y TikTok puede silenciarlo.

## Video: el anuncio de PlanckOS (`planck/`, 9:16, 60 cuadros por segundo, 15,6 s, sin voz)

Lo pidió el dueño el 30 de diciembre de 2026, con el estilo de un anuncio de referencia: letras negras sobre gris muy claro, golpes de cámara
y un objeto que se convierte en el siguiente. Dice que ya estamos haciendo un sistema operativo para PCs modestos. Lo que se decidió con él:
el nombre se muestra (**PlanckOS**), la memoria va como «Menos de 500 MB» y con la aclaración de que se midió en una máquina virtual, no
hay fecha («Ya estamos en eso»), firma «De los creadores de MoonOS» y termina con «Cuéntanos qué PC tienes». En el comienzo solo se usan
frases de «¿Anda lento con todo?»: no agregar las otras ideas (PC antiguo, 2 GB de memoria, Windows 11), que descartó.

| Segundo | Qué pasa |
| --- | --- |
| 0,0 – 4,5 | «¿tu PC anda lento al encender? / al navegar? / al trabajar? / con todo?» y la cámara entra por la «o» de «todo» |
| 4,5 – 6,2 | Esa «o» es el centro de un círculo de PCs y piezas modestas: «Un sistema operativo para PCs modestos» |
| 6,2 – 8,5 | Un buscador donde se escribe «revivir mi PC» y una mano aprieta la flecha (8,20) |
| 8,5 – 10,9 | La flecha crece y es la tarjeta de PlanckOS: menú, tienda (9,34) y otro fondo (10,13); «Lo quiero» (10,81) |
| 10,9 – 11,6 | El visto verde: «Ya estamos en eso» |
| 11,6 – 15,6 | El logo, el nombre (12,43), la firma y la pregunta (14,01, el golpe más fuerte) |

Los equipos son modelos propios (`equipos.py`, con Blender como módulo de Python: `pip install bpy`) y la pantalla de la tarjeta es una captura de
verdad. Hace falta una carpeta con:

- lo que dibuja `python equipos.py <carpeta> todos 56 80` (los 13 equipos, el notebook de frente y `frente.json`, que dice dónde va su pantalla);
- `menu-espectro.png`, `tienda.png` y `menu-aurora.png`: capturas de PlanckOS a 1366×768 (menú abierto, la Tienda, y el menú con el fondo Aurora);
- `planck.svg`, el logo (`planck/logo/planck.svg`).

      cd planck
      node anuncio.js boceto <carpeta> fotos 5.3,9.1,14.6      # unas fotos sueltas
      PARTE=0/4 node anuncio.js video <carpeta> 0.mp4          # 1/4, 2/4 y 3/4 a la vez; después se unen y se les pone el audio

Las escenas están en `anuncio.html` (`pinta(t)` deja la página como se ve en el segundo `t`). El audio es el del video de referencia, porque así lo
pidió el dueño: es de otra persona, **no va en el repositorio**, y TikTok puede silenciarlo. No usar logos, productos ni imágenes de otras marcas.
