# MoonBrowser · beta 0.2

Navegador de MoonOS. Usa el motor Qt WebEngine del sistema (Chromium) con una interfaz propia en PyQt6.
Es una **beta**: sirve para el día a día, pero no reemplaza a Firefox, que sigue viniendo en MoonOS.
Viene en la ISO como **beta** (menú → Internet → MoonBrowser) y llega a los PCs ya instalados con el
paquete `moonos-base`. El programa está en `moonos/profile/airootfs/usr/share/moonos/browser/`
(`moonos/browser/moonbrowser.py` es un enlace a ese archivo, para las pruebas).

## Probarlo en MoonOS o Arch

```bash
sudo pacman -Syu --needed python-pyqt6 python-pyqt6-webengine
moonbrowser          # en MoonOS
python moonos/browser/moonbrowser.py   # desde el repositorio
```

Ejecutarlo como usuario normal, nunca como root. No desactivar el sandbox de Chromium.

## Qué funciona (con pruebas automáticas en CI)

- Diseño elegante inspirado en Safari: una sola barra con la dirección al centro (muestra solo el sitio), pestañas que llenan el ancho y se ocultan si hay una sola, mensajes flotantes y vidrio esmerilado real en la página de inicio. Tema oscuro y claro.
- Pestañas, atrás/adelante, recarga, búsqueda con DuckDuckGo, página de inicio propia. Fondo predeterminado «Seda lunar» de MoonOS (`fondo-seda.jpg`); cada persona puede elegir su propia imagen en Personalizar.
- Favoritos, historial, descargas con su lista, restaurar la sesión anterior y ventana privada.
- **Pantalla completa** en videos (YouTube y otros): Esc o cambiar de pestaña para salir.
- Audio y video: H.264 + AAC (MP4), VP9/VP8/AV1 (WebM), Opus, Vorbis, AAC, MP3, FLAC y WAV,
  con sonido real comprobado.
- **Modo gaming**: congela y descarta las pestañas de fondo para liberar RAM y CPU. Respeta las que
  están sonando y las descargas, y las descartadas vuelven a cargar al abrirlas.
- Al restaurar una sesión solo carga la pestaña elegida; las demás cargan al abrirlas.
- Si se cae el proceso de una página, la pestaña se recupera (Ctrl+R para reintentar).
- Seguridad: cada pestaña de otro sitio va en su propio proceso encerrado (sandbox con seccomp), las
  páginas no pueden leer archivos del equipo y se rechazan los certificados inválidos.
- MoonShield: bloquea los dominios de publicidad y rastreo de su lista. Cada persona puede sumar
  dominios propios y excepciones por sitio.

## Lo que todavía no hace (decirlo así en la beta)

- **Netflix, Spotify, Disney+, Prime Video, Max y Crunchyroll no funcionan.** Necesitan Widevine, el
  sistema anticopia de Google, que Qt WebEngine no trae y que MoonOS no puede incluir. Al entrar a
  esos sitios, MoonBrowser avisa que se usen en Firefox.
- **Micrófono, cámara y notificaciones** están bloqueados siempre por seguridad, así que Discord web
  o Meet no pueden usar el micrófono. Falta un aviso para permitirlo sitio por sitio.
- **MoonShield es una protección básica**, no un bloqueador completo: su lista trae 5 dominios. No
  promete bloquear los anuncios de YouTube.
- Un iframe de otro sitio comparte el proceso de la página que lo contiene. Falta decidir si se
  activa `--site-per-process` (más aislamiento, algo más de RAM).
- Las cifras de RAM y CPU se midieron en CI sin tarjeta gráfica: falta medir en un PC real antes de
  compararlo con Brave o Firefox. No publicar cifras sin medirlas.

## Pruebas

`.github/workflows/moonbrowser-smoke.yml` corre en cada cambio de `dev/moonbrowser` y de las ramas
`review/moonos-*`. Prueba la interfaz, los formatos multimedia, el rendimiento, MoonShield, la
estabilidad, la pantalla completa, el aviso de DRM y la grabación de la demo.
Para correr una prueba a mano:
`QT_QPA_PLATFORM=xcb xvfb-run python3 moonos/browser/fullscreen_test.py`.

Para los videos, grabar la aplicación de verdad en una VM, con páginas de prueba y sin datos personales.
