# Cenit · el navegador de MoonOS

Cenit es **Firefox con el diseño y los ajustes de MoonOS**, en un perfil propio. No es una copia del
código de Firefox: usa el Firefox de Arch, así que se actualiza solo con el sistema, es estable y
Netflix, Spotify o Disney+ funcionan (Firefox descarga Widevine solo).
Reemplaza al MoonBrowser viejo (Qt WebEngine), que se borró en diciembre de 2026.

## Dónde está cada cosa (en `moonos/profile/airootfs/`)

- `usr/local/bin/cenit`: el lanzador. Crea el perfil en `~/.local/share/moonos/cenit`, enlaza los
  estilos y abre Firefox con ese perfil, `CENIT=1` y el nombre de programa `cenit` (`92-moonos-cenit.hook`), que es como lo reconoce el dock.
- `usr/lib/firefox/defaults/pref/cenit.js` + `usr/lib/firefox/cenit.cfg`: los ajustes (autoconfig de
  Firefox). **Solo se aplican si `CENIT=1`**: Firefox abierto de forma normal no cambia. Son valores
  predeterminados, así que cada persona los puede cambiar en Ajustes.
- `usr/share/cenit/chrome/`: `userChrome.css` (pestañas, barra de dirección y menús con el estilo de
  MoonOS, claro y oscuro) y `userContent.css`.
- `usr/share/cenit/inicio/`: página de inicio y de pestaña nueva (hora, saludo, búsqueda con
  DuckDuckGo y accesos que se pueden agregar y quitar). No se conecta a internet hasta que buscas.
- `usr/share/applications/cenit.desktop` e ícono `cenit.png` en cada tamaño de `usr/share/icons/hicolor/` (se dibuja con `moonos/iconos/hacer-logos.py`).
- uBlock Origin viene del paquete `firefox-ublock-origin` de Arch.

## Prueba

`.github/workflows/cenit.yml` abre Cenit en Arch con una pantalla virtual, revisa que abra en la página
de inicio, que la pestaña nueva sea la de Cenit, que cargue una página y que uBlock Origin esté activo,
y deja capturas (claro y oscuro) en `moonos/test-results/cenit/`.

## Reglas

- No usar el logo de Firefox en lo de Cenit y no decir que es un navegador «propio desde cero»: es
  Firefox con el diseño de MoonOS (decirlo así en los videos y la página).
- No publicar cifras de RAM o velocidad sin medirlas en un PC real.
