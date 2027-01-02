# MoonOS: notas para la IA que ayude en este repositorio

Este archivo lo lee solo Claude Code (y Codex, a través de `AGENTS.md`) al empezar una conversación
nueva en este repositorio. Sirve para retomar el trabajo sin perder el contexto.

## Cómo trabajar con el dueño del proyecto

- **Escribir SIEMPRE en español** (de Latinoamérica), claro y sin tecnicismos innecesarios.
- No pedir ni publicar datos personales de nadie (nombre completo, dirección, fotos, correo) en el
  repositorio, la página ni los videos.
- **Nunca** pedir contraseñas, tokens ni llaves en el chat. Los secretos van directo donde se usan
  (GitHub → Settings → Secrets, Cloudflare → Variables and Secrets).
- Colaboradores (por ejemplo Quantum Linux, cuenta `QuantumLinux-arch`): siempre por **Pull Request**
  desde su fork, nunca compartiendo acceso a la cuenta.
- Al responder comentarios de TikTok: honesto (no prometer FPS ni RAM sin medirlos), amable, con
  pocos emojis, y llevar a la gente al Discord o a moonoslinux.com.

## Qué es MoonOS

Distribución de Linux gratis para jugar, **basada en Arch Linux puro** (sin paquetes ni repositorio
de CachyOS: su política no permite redistribuirlos).

- Página: **https://moonoslinux.com** (`index.html` en la raíz, GitHub Pages, dominio en Cloudflare
  con registros solo DNS).
- Discord: **https://discord.gg/aM3cs5Bpw**
- Escritorio KDE Plasma 6 con tema de vidrio, kernel `linux-zen`, drivers NVIDIA `nvidia-open-dkms`
  (Turing en adelante; las más antiguas usan nouveau), Steam, Lutris, MangoHud, Gamescope, GameMode.
- Apps propias (Python + PyQt6) en `moonos/profile/airootfs/usr/local/bin/`:
  - `moonos-bienvenida` y `moonos-tienda` (Flathub)
  - `moonos-luna`: asistente de voz (Vosk + Piper, voz «Sofía»)
  - `moonos-turbo`, `moonos-actualizar`, `moonos-novedades`, `moonos-install` y `moonos-postinstall`
- **Cenit**, el navegador de MoonOS (desde el 12 de diciembre de 2026): es Firefox con el diseño y los ajustes de MoonOS
  en un perfil propio (no una copia del código de Firefox). Reemplaza al MoonBrowser viejo de Qt WebEngine, que se borró.
  Detalles en `moonos/cenit/README.md`; prueba en `.github/workflows/cenit.yml`.
- Plasmoides propios en `moonos/profile/airootfs/usr/share/plasma/plasmoids/`. Entre ellos
  `org.moonos.dock`, el dock cuyos íconos crecen al pasar el mouse, y `org.moonos.isla`, la «isla»
  del centro de la barra de arriba (música, volumen y batería; el dibujo está en `Isla.qml`).
- Instalador: Calamares 3.4.2, compilado desde AUR al repositorio de MoonOS. Su configuración está en
  `moonos/profile/airootfs/usr/share/moonos/calamares/`.

## Cómo se construye y se actualiza

- Perfil archiso: `moonos/profile/` (`packages.x86_64`, `profiledef.sh` con los permisos 755 de cada
  ejecutable nuevo).
- `.github/workflows/moonos-iso.yml`:
  1. construye la ISO;
  2. la prueba en una máquina virtual (`.github/scripts/moonos-vm-test.py`);
  3. guarda los resultados en `moonos/test-results/`;
  4. instala con Calamares en 4 máquinas virtuales (UEFI, BIOS y junto a Windows en las dos);
  5. publica en GitHub Releases (si `main` cambió un workflow mientras tanto, GitHub responde 403 al poner la etiqueta en el commit viejo: por eso
     se reintenta en el último de `main`; en dos partes + `Unir-MoonOS.bat`), solo desde `main` y solo si pasaron
     todas las pruebas, también las del instalador (trabajo `publicar`).
- Calamares se compila con `moonos/paquete/compilar-aur.sh`, que le aplica `calamares-kpmcore.pl`: sin
  eso, con kpmcore 26.12 instala en ext4 en vez de btrfs.
- `.github/workflows/moonos-instalacion.yml`: después de cada ISO, instala en un disco virtual (UEFI
  y BIOS) y arranca el sistema instalado.
- `.github/workflows/moonos-repo.yml`: arma el paquete `moonos-base` (`moonos/paquete/hacer-paquete.sh`)
  y lo publica en el canal Beta (ver «Canales» abajo); con «Pasar a Estable» llega a `[moonos]` (release
  «repo»). Así los PCs ya instalados reciben las mejoras al actualizar. Las dependencias nuevas que deban llegar a todos van en el
  `depends=` de `hacer-paquete.sh`.
- **Canales Estable y Beta (17 de diciembre de 2026)**, primer paso hacia la versión estable de 2027 (el 1 de enero de 2027 el dueño pidió publicar la Estable; hoy es la ISO 2027.01.01-495, que ya trae «La casa de Eclipse»):
  - Las ISO nuevas salen como **Beta** (versión preliminar). La página ofrece la **Estable** («latest») y, si hay una Beta
    más nueva, un enlace aparte.
  - `moonos-repo.yml` publica `moonos-base` solo en el canal Beta (release `repo-beta`, base de datos `moonos-beta`).
    Calamares, WhiteSur, shim y Gravity siguen en `repo`, que comparten los dos canales.
  - **Pasar a Estable** (`moonos-estable.yml`, a mano): copia el `moonos-base` de Beta a `repo` y/o marca una ISO Beta
    como Estable. Sin eso, los PCs en Estable no reciben las novedades.
  - En el PC: `moonos-canal [estable|beta]` agrega o quita `[moonos-beta]` antes de `[moonos]` en `/etc/pacman.conf`.
    Se elige en Actualizaciones → «Canal de actualizaciones». El de entrada es Estable. Volver a Estable no baja de versión.
  - Las pruebas que bajan la ISO (`moonos-instalacion.yml`, `moonos-grabar-arranque.yml`) usan la más nueva, Beta o Estable.
- `.github/workflows/moonos-grabar-arranque.yml`: graba la VM para los videos. Tiene un modo por
  video: `diseno`, `novedades`, `instalador`, `dock`, `actualizar`, etc. El mouse se mueve con
  QMP + usb-tablet.
- Si una prueba falla, la ISO no se publica: revisar siempre el resultado antes de decir que algo
  «ya está».

## Luna con IA (MoonAI) y barra de juego (diciembre de 2026)

- **MoonAI** es opcional:
  - `moonos-ia` descarga Qwen3 (1.7B «Rápida» o 4B «Más lista», según la RAM) con su sha256 a
    `~/.local/share/moonos/ia`;
  - enciende `llama-server` (paquetes `llama-cpp` + `ggml-vulkan` de Arch) solo al usarla y lo apaga
    tras 10 minutos sin uso.
- **Cómo la usa Luna:**
  - Luna (`ia` en `luna.json`) le pasa a la IA lo que no entiende, las preguntas y las consultas
    («explícame…», «no me funciona…»);
  - las órdenes que pide la IA pasan por `entender()`, con filtros contra órdenes inventadas;
  - se elige en: el aviso al actualizar (`--elegir-ia`, una vez, desde `moonos-user-setup`), la
    presentación y los Ajustes de Luna.
  - Prueba: `.github/workflows/moonai-luna.yml`.
- **API opcional (13 de diciembre):** en Eclipse → Modelo → «Mi API» se puede usar un servicio de IA en internet
  con el formato de OpenAI (OpenRouter, Groq, Gemini…) en vez del motor del PC (lo pidió la gente para no gastar
  recursos). La llave la pone cada persona y queda en `~/.config/moonos/ia-api.json` (permisos 600); `moonos-ia`
  (`api()`, `peticion()`, `probar_api()`) manda ahí todo lo de Eclipse y Luna. Con la API lo escrito sale del PC (se avisa).
- **Adjuntar (📎, 14 de diciembre):** textos y PDF con cualquier IA (`pdftotext`, paquete `poppler`); fotos y videos solo con
  «Mi API» (Gemini, OpenAI…): se mandan como imágenes con `ffmpeg` (un video = 8 cuadros, sin sonido). OpenAI está en la lista
  de servicios; la suscripción de ChatGPT **no** sirve, hace falta una llave de su API (se paga por uso).
- **Fila de servicios (14 de diciembre):** en «Mi API» se ponen hasta 3 servicios en orden (`reserva` en `ia-api.json`) y la casilla
  `usar_pc`. `ia.abrir()` prueba en orden y salta por un rato el que da 429 (30 min), falla (2 min) o tiene la llave mala (15 min);
  si todos fallan y se permitió, usa la IA del PC (no con fotos). Meta AI **no** tiene API pública: Llama se usa por Groq u OpenRouter.
- **Barra de juego:** copia de `barra-de-juego` en `/usr/share/moonos/barra-de-juego/` (ver ORIGEN.md):
  - `moonos-barra-juego`, Super + G, en segundo plano al iniciar sesión;
  - `gpu-screen-recorder` para los clips.

## Otros repositorios

- `Himplacencio/barra-de-juego`: barra de juego (Super + G) hecha con Quantum Linux, GPL-3.0,
  `barra.py`.
  - El diseño v3 es de Quantum.
  - Falta: layer-shell en Wayfire (la parte la iba a hacer Quantum), FPS con MangoHud, últimos 30 s
    con gpu-screen-recorder y animaciones (rodillo de FPS, líquido en pestañas, desenfoque).

## Videos

Los videos están en `moonos/marketing/` y sus scripts en `moonos/marketing/video/`
(`montar-*.py`, tarjetas HTML que se renderizan con Playwright).

- La voz la manda el dueño. Desde diciembre de 2026 la hace con **Google AI Studio** (voz generada
  por Gemini; antes usaba ElevenLabs). Suele llegar en WAV, y ffmpeg la usa igual que un MP3.
- Los videos llevan **voz (diálogo)**: así lo pidió el dueño el 10 de diciembre de 2026 (antes había pedido videos sin voz).
- Los momentos de la voz se miden con `ffmpeg silencedetect`, o palabra por palabra con el workflow «Transcribir una voz», y las escenas se calzan con ellos.

## Pendiente (al 3 de diciembre de 2026)

- **Donaciones (28 de diciembre de 2026):** el botón de la página («Apoya el proyecto») lleva a https://ko-fi.com/moonos (`DONATE_URL` en `index.html`). El video que lo cuenta está en `moonos/marketing/video/donaciones/`;
  falta la voz del dueño. No prometer montos, fechas ni premios a cambio.

- **Video «cómo actualizar con Luna»:**
  - la voz está en `moonos/marketing/video/voz-actualizar.mp3` (37 s);
  - la grabación de la VM se hizo con el modo `actualizar`;
  - también se pueden usar las capturas de `moonos-actualizar` con `MOONOS_DRY=1 MOONOS_SHOT=…`;
  - falta montarlo.
- **Apps sueltas al lado del dock (26 de diciembre, lo reportó el dueño):** el menú de KDE solo conoce sus propios docks y ofrece «Añadir al panel», que deja un widget
  `org.kde.plasma.icon` que no crece. `recogerSueltos()` en `org.moonos.dock` lo fija en el dock y quita el suelto (solo apps: las carpetas y páginas se quedan).
- **La pantalla se bloqueaba jugando con mando (26 de diciembre, lo reportó el dueño):** en la máquina virtual pasa siempre: KWin 6.8 trae un detector de mandos (`gamecontroller`), pero viene
  sin cargar (no sale en `LoadedPlugins`). `moonos-vigia mando` (autostart) pide que no se bloquee mientras se usa y lo retira al minuto de soltarlo. Prueba: `moonos-mando.yml`.
- **Dock pegado (28 de diciembre, lo contaron dos personas en el Discord):** con una ventana maximizada la barra se escondía con el mouse encima y los íconos grandes quedaban flotando (al abrir una app
  con un atajo, o al subir desde el borde). La lupa vuelve a ser ventana hija de la barra (`transientParent`). Prueba: `moonos-dock.yml` (dock de la ISO, 23 de 34; con el arreglo, 34 de 34). Mira la papelera en
  las capturas, porque Plasma dice que la barra se ve aunque esté escondida. El 29 de diciembre
  el dueño dijo que le seguía pasando. En la copia de la ISO (dos monitores, animación encendida, mouse al azar) el dock anterior falla 8 veces y el nuevo ninguna: puede que su Plasma siguiera con el dock viejo en memoria,
  porque Actualizaciones no pedía reiniciar (arreglado ese mismo día). **Falta que lo confirme.**
- **El dock se iba de golpe (28 de diciembre, lo pidió el dueño):** el Estilo fluido apaga `slidingpopups` de KDE, y ese efecto también deslizaba las barras que se esconden. Ahora lo hace `barraMoonOS`, dentro de
  `moonos-menu`: escucha `windowHiddenChanged` y, si la barra cambia de idea a mitad de camino, vuelve desde donde está. Sin el Estilo fluido sigue la animación de KDE. **Falta verlo en un PC real.**
- **Isla que se abre sola (28 de diciembre, la pidió el dueño «como en el launcher»):** al pasar el puntero crece desde la píldora; un clic (o el alfiler) la deja fija, y la rueda cambia el volumen. Trae hora, RAM y temperatura,
  música, copias en marcha, los 2 últimos avisos, temporizador y accesos. Se elige en Bienvenida (`alPasar`, con `var PASAR` en `isla.js`).
  - La isla abierta es `Grande.qml`, una ventana *layer shell* propia: a las de Plasma (`PlasmaCore.Dialog`, de cualquier tipo) KWin las empuja debajo de la barra y no podían nacer de la píldora. Nunca pide el teclado, y un juego a
    pantalla completa la tapa (`PantallaCompleta.qml` además la cierra, para que el disco no siga girando detrás).
  - Se vio en la copia de la ISO: escribiendo a la vez, con dos monitores y en una pantalla de 1371×771. Cerrada no gasta procesador; abierta y con música sí se nota sin tarjeta de video. **Falta verla en un PC real.**
  - `moonos/probar.sh` pone la isla, el dock, «Hazlo tuyo» y el ajuste del micrófono de la rama en la carpeta de la persona, sin contraseña (`quitar` los saca). Lo que está ahí le tapa a Plasma lo del sistema: por eso `moonos-user-setup` borra esa copia cuando la isla
    nueva ya llegó con el paquete. No poner archivos nuevos a mano en `/usr/share`: después pacman no puede actualizar porque ya existen.
  - El texto de una casilla (`QCheckBox`) no baja de línea: uno largo ensanchaba la página «Hazlo tuyo» de Bienvenida y la cortaba a la derecha. La explicación va aparte, con `detalle()`.
- **«Hazlo tuyo» quedaba a medias (28 de diciembre, lo contó Layla en el Discord):** cada casilla lanzaba su script sin esperar al anterior. Ahora todos pasan por `comun.sh` (`usr/share/moonos/estilos/`), que los pone en
  fila y, si se tocó dos veces lo mismo, hace solo lo último. Los cambios sueltos los hace `moonos-estilo`. Lo que se aprendió:
  - `reconfigure` de KWin **no** enciende ni apaga efectos: además de escribirlo hay que llamar a `loadEffect`/`unloadEffect` (por eso «Ventanas gelatina» nunca funcionó, ni el Modo PC antiguo hasta reiniciar).
  - Los íconos de Plasma no cambian todos al cambiar el tema: el dock los pide de nuevo (`iconos` en su configuración). `view-app-grid` no existe en Breeze: el Launchpad usa `moonos-launchpad`, propio.
  - Al crear una barra por script, `launchers` va como lista y no como texto: con texto, la barra Clásica salía sin las apps fijadas.
  - No usar `plasma-apply-lookandfeel` para claro u oscuro: cambia también íconos, cursor y botones.
- **Cenit salía como Firefox en el dock (28 de diciembre):** Plasma 6.8 reconoce la ventana por el nombre del programa, no por `--name`. `92-moonos-cenit.hook` deja `/usr/lib/firefox/cenit`, el mismo archivo de Firefox con otro
  nombre, y el lanzador lo usa si está al día.
- **Micrófono saturado (28 de diciembre, lo reportó el dueño en su PC):** PipeWire pone los micrófonos al 100 %, y en muchas placas eso incluye todo el refuerzo (hasta 60 dB). `moonos-microfono` lo baja una vez por micrófono al
  iniciar sesión (solo si sigue justo al 100 %) y tiene una ventana que mide la voz y lo ajusta. `50-moonos-microfono.conf` impide que Discord y los navegadores lo suban solos. Se probó con un micrófono virtual:
  en el PC del dueño **seguía al 100 % (60 dB)** el 29. Dos fallas arregladas ese día: se anotaba como hecho sin mirar si el cambio quedó, y no distinguía las entradas de la placa (WirePlumber guarda un volumen por
  cada una y empieza al 100 %). Falta que lo confirme. No cubre una entrada que se enchufa después de iniciar sesión: esa se revisa en el inicio siguiente.
- **Pantallas al revés (28 de diciembre, lo reportó el dueño):** el menú de KDE (Meta + P, y el de la bandeja) toma como «principal» la primera pantalla de su lista cuando no hay una de notebook, no la que la persona eligió: por eso
  «izquierda» dejaba la otra a la derecha y «solo la externa» apagaba la que no era (`osdaction.cpp` de KScreen; se comprobó en 6.8.4 y sigue así en su versión de desarrollo). Lo reemplaza `moonos-pantallas` (`usr/share/moonos/pantallas/`), que ocupa el mismo
  lugar en D-Bus con `plasma-kscreen-osd.service.d/50-moonos.conf` y, si no puede abrirse, llama al de KDE. También elige la principal (la que lleva la barra y el dock) sin mover los monitores. El de la bandeja se quita con `sin-pantallas-kde.js`. Lo que se aprendió:
  - Un menú que se abre debajo del puntero quieto recibe un aviso de movimiento igual: comparar la posición antes de elegir algo (elegía solo la tarjeta de abajo).
  - `setScreen()` en una ventana *layer shell* no basta: Qt deduce la pantalla por su posición, así que hay que mover también la ventana.
  - **Falta verlo en el PC del dueño con sus dos monitores.**
- **«Se suspende igual» (28 de diciembre, lo reportó el dueño):** KDE reparte esto en cuatro lugares (enchufado, con batería, batería baja y el bloqueo, en otra página). Con solo «no suspender», igual se bloquea a los 5 minutos y un minuto después apaga
  la pantalla. `moonos-despierto [siempre|normal|estado]` cambia todo junto, lo aplica al momento y guarda lo que había para devolverlo. Casilla en Bienvenida → «Hazlo tuyo» → «Energía y bloqueo», y frase de Luna. Se probó con el bloqueo de verdad y un logind de
  mentira que anota quién pide suspender; **falta que el dueño lo confirme en su PC**.
- **Logos (28 de diciembre, los eligió el dueño):** «Creciente» para MoonOS y «Cometa» para Cenit. Se dibujan con `moonos/iconos/hacer-logos.py` (los originales en `moonos/iconos/logos/`) y van en PNG por tamaño: el SVG de Qt no sabe recortar ni hacer
  sombras, y a 32 px o menos usan una versión más simple. El botón del menú usa `moonos-barra-symbolic`, de una tinta, que toma el color de la barra. Las apps de Android lo llevan desde la 0.1.12 (`android/herramientas/logo.py`); la que está en la página todavía tiene la luna anterior.
- **Sonido de encendido (28 de diciembre):** el dueño pidió quitar la animación del «hello» (`moonos-hola`, borrada) y el saludo de Luna, y dejar solo un sonido. `moonos-sonido-inicio` lo toca una vez por
  encendido; se dibuja desde cero con `moonos/sonidos/hacer-sonido.py` (el dueño eligió «eclipse»; el primero le sonó muy agudo) y se apaga en Bienvenida → «Hazlo tuyo». Quien ya tenía apagado el saludo de Luna sigue sin sonido.
- **Micrófono de Luna y Eclipse (28 de diciembre):** `pw-record` de PipeWire 1.6, sin `--raw`, entrega un archivo AU con los bytes al revés y Vosk solo oye ruido. Falta probarlo con un micrófono de verdad.
- **Dock nuevo:** activar el cambio automático para los PCs ya instalados (`moonos-dock-nuevo`,
  apagado con `MOONOS_DOCK_NUEVO`) después de que el dueño lo pruebe en su PC.
- **Estilo macOS (diciembre de 2026):** íconos «MoonOS-Sur» (WhiteSur **sin el logo ni los íconos de Apple**:
  `moonos/iconos/hacer-moonos-sur.py` los cambia por el logo de MoonOS o por Breeze), cursor y botones de ventana WhiteSur (AUR, GPL-3.0,
  compilados con `moonos-paquetes-aur.yml`), script `moonos-estilo-mac` (con `quitar` vuelve a Breeze; casilla en Bienvenida → «Hazlo tuyo») e
  inicio de sesión de SDDM al estilo macOS. Desde el 6 de diciembre `moonos-estilo-mac` también pone la letra
  Inter, minimizar «como genio» (efecto magiclamp de KWin) y KRunner al centro con Meta + Espacio (como
  Spotlight); `dock.js` agrega el nombre de la app activa en negrita (`org.moonos.appnombre`), el
  «Launchpad» (`org.kde.plasma.kickerdash`) y la papelera en el dock. Ya va en la ISO para instalaciones nuevas. Para los PCs ya
  instalados está **apagado** (`MOONOS_ESTILO_MAC` en `moonos-user-setup`) y falta agregar los tres
  paquetes WhiteSur al `depends=` de `hacer-paquete.sh`: el dueño pidió hacer **primero un video** que
  lo muestre. La pantalla de bloqueo de Plasma 6.8 no se puede rediseñar sin romper el escritorio: solo
  tiene el fondo y el reloj.
- **Estilo Noche (13 de diciembre):** el aspecto de entrada en instalaciones nuevas y en la ISO (lo pidió el dueño,
  copiando un video de TikTok): barra y dock casi negros, íconos del dock en gris (`monocromo` en `org.moonos.dock`),
  esquema `MoonOSNoche` y fondo «Cápsulas». Script `moonos-estilo-noche [quitar]`, casilla en Bienvenida → «Hazlo tuyo»
  y frase de Luna. A los PCs ya instalados **no** se les cambia solo (se activa con la casilla).
- **Reportes de fallas sin cuenta:** el dueño tiene que crear el Worker de Cloudflare y el token
  siguiendo `moonos/web/GUIA-REPORTES.md`.
- **Ideas pedidas por la gente:**
  - MoonOS Lite (XFCE, para PCs antiguos de 64 bits);
  - tema y página de inicio de MoonOS para Firefox;
  - video comparando FPS en Forza Horizon 5 (Windows vs MoonOS, con el benchmark del juego).
- **Contador de uso de apps** (pedido por la gente, 9 de diciembre): hecho como `moonos-tiempo` («Tiempo de uso»; cuenta `moonos-vigia tiempo`).
  Se eligen las apps (del menú, Flatpak, juegos de Steam por su AppId, AppImage o programas sueltos) y muestra horas de
  hoy, la semana y en total; cuenta en segundo plano (`--vigilar`, autostart) solo con la app abierta y sin pantalla
  bloqueada. Datos en `~/.local/share/moonos/tiempo`. Falta probarlo en el PC del dueño.
  «Contar todas» (29 de diciembre, idea de Layla en el Discord): cuenta sola cada app del menú y cada juego de Steam. La lista la hace `moonos-tiempo --catalogo` y el contador la pide de nuevo
  cuando cambian las carpetas de donde salió. De su proyecto (Desert Time) se tomó la idea y no el código, porque no tiene licencia. **Falta verlo en un PC real.**
- **Fortnite / Secure Boot:** a la gente le encantó el video; piden **pruebas reales** cuando esté listo
  (grabación en un PC de verdad: arranque con Secure Boot y, si algún día funciona, el juego). No mostrar nada
  como logrado sin esa prueba. **Epic respondió (15 de diciembre de 2026):** por ahora EAC v2 solo acepta
  distribuciones grandes en su lista; más adelante buscarán una forma segura para las pequeñas. Hoy MoonOS no está aceptada.
  Video que lo cuenta: `montar-fortnite-respuesta.js` (20 de diciembre).
  Fortnite **ya salió en Linux** el 2 de diciembre de 2026, en beta y con Proton. Pide Secure Boot con una llave que Epic reconozca, TPM 2.0 e IOMMU; lo probaron en Ubuntu, Fedora, Bazzite, CachyOS y Omarchy (prensa, 27 de diciembre).
  - **Idea del dueño (31 de diciembre): usar el kernel de Bazzite.** Podría servir, sin trucos: Epic pide que el kernel esté firmado con una llave de su lista, y ahí está la de Universal Blue («Bazzite, Bluefin, Aurora y derivadas»), también Fedora, Debian y
    Canonical ([lista y requisitos](https://onlineservices.epicgames.com/news/introducing-easy-anti-cheat-linux-v2)). Epic acepta una entrada de arranque aparte solo para jugar. Condiciones: el kernel y sus módulos sin tocar ni recompilar; el gestor de arranque firmado
    por una llave de la lista (nuestro GRUB no sirve); ninguna llave propia puesta como MOK; el driver de NVIDIA firmado por ellos y con la misma versión en el sistema (un DKMS no pasa); TPM 2.0, IOMMU, `lockdown=integrity`, kexec apagado y BPF. CachyOS lo hace así con su propia llave
    (`wiki.cachyos.org/configuration/easy_anti_cheat`). **Sin probar.** Antes de publicarlo, preguntarle a Epic y a Universal Blue, y verlo en un PC de verdad.
    Ya está armado como opción «Easy Anti-Cheat» del menú de encendido (`moonos/eac-bazzite/LEEME.md`, prueba `moonos-anticheat.yml`). Pasa las 14 revisiones en la máquina virtual; en el PC del dueño (HP, GTX 1650) cumple todo y el 31 de diciembre contó que **Fortnite abrió y pudo jugar un rato**, hasta que se congeló todo el PC (causa sin revisar). Sin publicar.
    Lo que se aprendió: la pantalla azul de la llave sale una sola vez (si se pasa, otra vez `poner`); sin la llave tampoco carga NVIDIA; y con Heroic en Flatpak hay que instalar a mano el servicio de Epic (`sudo ./easyanticheat_eos_setup install standalone`),
    si no, sale «Easy Anti-Cheat service required».
  - **«Application Hang Detected» (1 de enero de 2027, lo mandó el dueño):** en el modo Rendimiento, con NVIDIA, Fortnite se congela a los minutos. Otros lo arreglan con la variable `VKD3D_DISABLE_EXTENSIONS=VK_NV_raw_access_chains` ([foro de Universal Blue](https://universal-blue.discourse.group/t/fixing-fortnite-performance-mode-crashes/12839));
    en su GTX 1650 DirectX 12 le da tirones. **Falta que cuente si con la variable ya no pasa**; si sirve, ponerla de fábrica en la opción «Easy Anti-Cheat».
  - **Sin puntero y sin poder cerrarlo:** así le fue al dueño con Fortnite en CachyOS, con el lanzador de Epic para Linux (después del 4 de diciembre). La gente lo resuelve con `PROTON_ENABLE_WAYLAND=0` y «Ventana a pantalla completa»; **sin comprobar en MoonOS**.
    Para lo segundo está `moonos-cerrar-juego` (Super + Alt + Q): cierra a la fuerza el juego abierto sin usar el puntero. Probado con programas de mentira; falta verlo con un juego.
- **«Volver atrás» (10 de diciembre):** copias del sistema antes de cada actualización (snapper + snap-pac +
  grub-btrfs, `moonos-copias` y la app `moonos-volver`), arrancables desde GRUB. Prueba: `moonos-volver-prueba.yml`.
  Falta probar en un PC real arrancar una copia desde el menú de GRUB.
  En la máquina virtual sí arranca, se restaura y revive (2 de enero de 2027, `moonos/marketing/video/destruir/destruir.py`). Ni `rm` sobre la raíz borra las copias (son de solo lectura), pero **los documentos no están en ellas**.
  **Guardado antes de root (14 de diciembre, idea de la gente):** lo que Eclipse hace como administrador pasa por
  `moonos-copias antes "<qué>" -- <orden>` (una sola contraseña): guarda una copia «Antes de <qué>» y, si la orden falla,
  llega un aviso con «Restaurar» que abre `moonos-volver`.
- **Caída del escritorio al iniciar (arreglada el 23 de diciembre de 2026):** `org.moonos.appnombre` guardaba `tareas.activeTask` y lo
  leía después con `tareas.data()`; si la lista de ventanas cambiaba, plasmashell se caía (SEGV en `TasksModel::data`) y la barra y
  el dock quedaban estirados y sin el estilo Noche. En las pruebas: 9 de 22 máquinas antes, 0 de 32 después. **No guardar nunca una
  referencia a una tarea (`activeTask`, `makeModelIndex`): pedirla en el momento.** Prueba: `moonos-caidas.yml` (varias máquinas a la
  vez, porque la falla no sale siempre). El cambio del dock del 15 de diciembre (31a7223, la lupa como hija de la barra) se deshizo
  por sospecha, pero no era la causa: volvió el 28 de diciembre (ver «Dock pegado»).
- **Apps lentas el primer día (24 de diciembre de 2026):** si MoonOS se instala sin internet, el primer arranque con internet hace un
  `pacman -Syu` y arma los drivers (`moonos-drivers.service`), y mientras tanto todo abre lento. Ahora corre en `moonosfondo.slice` (un
  slice propio de primer nivel: dentro de `system.slice` el peso no compite con las apps), y `moonos-user-setup` avisa al empezar y al
  terminar. En la VM con SSD, Firefox recién encendido: 3,5 s antes, 2,5 s ahora; en disco duro, 19 s y 14 s. **Falta probarlo en un PC real.**
  - Se mide con `moonos-medir-apps.yml` (general, primerdia, reposo y steam; `[reposo]` o `[steam]` en el commit corre solo eso).
    En un día normal: Firefox 2 s recién encendido y 1,2 s después (SSD); en disco duro, unos 7,5 s recién encendido.
  - La compresión de btrfs, el desenfoque, uBlock y Cenit casi no influyen. La máquina virtual no tiene tarjeta de video: un notebook con
    NVIDIA (la gráfica se despierta al abrir cada app) hay que medirlo en un PC real.
  - Una animación sin fin en una ventana tapada hace que KWin redibuje todo sin parar (pasaba con la luna de «Conoce a Luna»: 70 % de un
    núcleo en la VM). Las animaciones «quietas» solo se dibujan si su ventana se está usando.
- **Steam en español desde el inicio (24 de diciembre):** Steam no mira el idioma del sistema y la primera vez abre en inglés.
  `poner_idioma_steam` (en `moonos-user-setup`) anota el idioma en `~/.steam/registry.vdf` antes del primer uso; si ya se usó, no lo toca.
  Comprobado en la máquina virtual: la ventana dice «Iniciar sesión en Steam».
- **MangoHud:** la configuración con temperaturas se copia a la carpeta de cada persona (`poner_mangohud` en `moonos-user-setup`).
  `/etc/MangoHud.conf` **no** sirve para esto: MangoHud lo lee antes que el de la persona y le taparía lo que elija.
- **Mouse invertido con RustDesk** (lo reportó un tester): en local ya funciona (se arregló desactivando el panel
  táctil), pero a través de RustDesk sigue invertido. Falta revisar.
- **Rust (26 de diciembre de 2026, el dueño: «lo que conviene en rust hazlo en rust»):** `moonos/vigia/` es un solo programa con lo que queda siempre encendido (contar el tiempo de uso y el mando). Medido
  igual que el de Python que reemplaza: el contador bajó de 18 MB a 0,6 MB de memoria y usa un tercio del procesador. No se guarda compilado: lo hace `construir.sh` antes de la ISO y del paquete (que por eso es `x86_64`).
  Las reglas para reconocer una app están dos veces (`coincide` en `moonos-tiempo` y en `tiempo.rs`): se cambian juntas, y `prueba.py` compara las dos en 60.000 casos. Las ventanas, las pantallas y lo que solo
  corre un momento se quedan como están: ahí Rust no se nota.
- **Licencia:** el dueño confirmó la **GPL-3.0** el 20 de diciembre de 2026 (`LICENSE` en la raíz, «o posterior», como ya decía
  `hacer-paquete.sh`). Guía para colaboradores en `CONTRIBUTING.md`; las partes de terceros están en `README.md`.
- **Escritorio fluido (24 de diciembre de 2026):** el dueño mandó 4 videos de escritorios (estilo Mac, driftwm y GNOME) y pidió traer
  a MoonOS lo que se ve ahí. Todo es propio: no se copió código, fondos ni logos de esos videos.
  - `moonos-estilo-fluido [quitar]`: día gigante (`org.moonos.dia`, con la letra propia «MoonOS Dia»), ventanas como burbuja (efecto de KWin
    `moonos-burbuja`), menús que crecen (`moonos-menu`), RAM y temperatura en la barra (`pildoras` en `org.moonos.control`) y bloqueo con música
    (`org.moonos.bloqueo`, un «fondo» para el bloqueo de Plasma: la contraseña sigue siendo la de Plasma). Puesto en instalaciones nuevas; en los
    PCs ya instalados **no** se pone solo (casilla en Bienvenida → «Hazlo tuyo»). Sobre «Cápsulas» el día no se lee: pasa a «Dunas de plata».
  - `moonos-fondos` (Meta + F): carrusel de fondos con filtro por color y «Colores según el fondo». Los 8 fondos nuevos y la letra se dibujan con
    `moonos/fondos/hacer-fondos.py` y `hacer-letra.py`.
  - Isla: disco que gira y letra sincronizada (`moonos-letra`, busca en lrclib.net; **viene apagada**: manda afuera el nombre de la canción).
  - Quitar la isla (25 de diciembre, lo pidió la gente): Bienvenida → «Hazlo tuyo» → «Mostrar la isla» (`estilos/isla.js`). Se esconde (`mostrar` en su configuración) y no se borra:
    los widgets nuevos quedan al final de la barra y ya no volvía al centro.
  - Centro de control: pestañas Controles, Monitor y Juegos (Modo juego = servicio de usuario `moonos-modo-juego` con `gamemoded -r`).
  - `moonos-menu` nunca se había visto porque `fadingpopups` de KDE le ganaba el turno: hay que usar `effect.grab(w, rol, true)`.
  - En un efecto de KWin con dibujo propio (`addFragmentShader`), la barra de título no se vuelve a pintar mientras dura: si la app cambia de tamaño
    al abrir, sale rota. Por eso la burbuja espera 70 ms invisible antes de empezar. No usar `set()` para esconder ventanas: si algo falla, quedan invisibles.
  - Un ícono propio llamado `clip.svg` salía como un cuadro blanco porque el tema de íconos tiene otro con ese nombre: usar nombres únicos.
  - KDE avisa a las apps antes de guardar el color de detalles (se quedaban con el anterior): por eso se avisa dos veces.
  - Día gigante: tamaño y lugar en proporción a la pantalla (`moonos-fondos --dia`), color de letras medido justo donde cae cada parte (`contraste()`),
    y al iniciar sesión se vuelve a centrar si cambió la resolución (`--acomodar-dia`), salvo que la persona lo haya movido.
  - `gamemoded -r` solo suelta el Modo juego al instante con SIGINT (con SIGTERM tarda unos 5 s): por eso va `-p KillSignal=SIGINT`.
  - Sin tarjeta de video KWin no carga los efectos `moonos-burbuja` y `moonos-menu`: en la prueba de la ISO salen en «false» y es normal.
  - No se puede en KWin: el escritorio infinito con zoom del segundo video (es otro compositor, driftwm).
  - Se vio en una copia de la ISO sin tarjeta de video. **Falta probarlo en un PC real** (temperaturas, gráfica, Modo juego, bloqueo de verdad).
- **MoonOS para Android (24 de diciembre de 2026):** el dueño pidió regalar una app que deje el celular como MoonOS. Es una pantalla de
  inicio (launcher) propia en `android/`, en Java sin librerías ni Gradle (`construir.sh`), sin permiso de internet. Trae el día gigante, el
  dock, la isla, los fondos en carrusel, el centro de control, la cuenta regresiva a 2027 y la barra de arriba «estilo iPhone» (la pidió él:
  íconos dibujados por nosotros, no los de Apple). Prueba: `moonos-android.yml` (Android 8, 11 y 14).
  - **Dos ediciones** (`android/ediciones/`, misma firma, una se instala encima de la otra). La **básica** es la de la página. La **completa**
    (`EDICION=completa`, la pidió el dueño: «que no parezca Android») cambia el panel de notificaciones y la barra de arriba por los de MoonOS en
    todas las apps, con un servicio de accesibilidad que no puede leer la pantalla y un lector de avisos. No ponerla en la página: Play Protect
    no deja instalar desde el navegador las apps que piden esos permisos, y **no hay que buscarle la vuelta** ni pedirle a la gente que lo apague.
  - Con el celular bloqueado, la completa no deja ni la barra ni el panel encima. Lo prueba `probar-completa.sh` con un PIN de verdad.
  - Lo que se aprendió: las capas cerradas van en `INVISIBLE` y no en `GONE` (si no, quedan sin medida); no pedir otra medida dentro del aviso de los
    bordes (`post`); Android 12 en adelante no les dice a las ventanas que van encima de su barra si esa barra se ve (`Tira.oculta()` lo pregunta).
  - Android 12 en adelante se lleva el gesto rápido desde arriba y abre también su panel, salvo que la ventana con el foco use `setSystemBarsBehavior(2)`: por
    eso la tira toma el foco mientras la tocan (`Tira.foco`). Si igual se lo lleva, `enVezDelDeAndroid()` guarda el de Android (insiste, porque no hace caso
    mientras el dedo lo mueve) y abre el nuestro: en el primer gesto puede asomarse un instante.
  - `android/prueba/` es una app de mentira (juego a pantalla completa con música) que solo usa `probar-completa.sh`; no se publica.
  - La edición completa se le mandó al dueño el 24 de diciembre (0.1.3). **Falta que la pruebe en su celular** (vivo, con su propia versión de Android).
  - **Liviana (0.1.4, 25 de diciembre):** el dueño pidió que MoonOS sea liviano también en el celular. Cada ícono se guarda una sola vez (el gris es un filtro al
    dibujar), el fondo va en la memoria de video y se suelta si falta memoria, y en reposo no se dibuja nada. `medir.sh` compara con la versión anterior y la
    prueba falla si la app se redibuja sola. Un `postInvalidateDelayed` dentro de `onDraw` deja una vuelta más por cada redibujo ajeno: usar un solo `Runnable`.
  - «Aligerar el celular» (`Ligero.java`) muestra qué apps pesan más y abre la pregunta de Android para quitarlas. No «libera memoria» cerrando apps, a propósito.
  - «Buscar actualización» abre la página con `?app=versión`; la página lo compara con `data-version` de `#app-version`: **subirlo junto con el enlace del APK**.
  - Android 14 a veces no ofrece la orden de guardar su panel aunque esté abierto (responde que no): por eso también se usa el aviso de antes
    (`ACTION_CLOSE_SYSTEM_DIALOGS`), que sigue permitido con un servicio de accesibilidad y destino Android 11 o menor.
  - **Isla (0.1.8):** se puede quitar en Ajustes de MoonOS → «Isla» (lo pidió la gente); viene encendida. Sin ella tampoco están los controles de música ni la cuenta regresiva de arriba.
    En una corrida la barra encima de otra app se redibujó 12 veces en 8 segundos (Android 14) y no se repitió: no se encontró la causa.
  - **Barras mezcladas (0.1.7):** al llegar un aviso o al volver al inicio se veían juntas la barra de Android y la nuestra. `Techo.tapa()` pone la copia encima y la tira negra se queda hasta que
    esa copia está dibujada. Con los avisos solo se hace en marcas con Android casi puro (`ASOMA` en `Sistema.java`): en las demás podría esconder un pedazo del aviso, y en Android 8 lo tapa el aviso mismo.
    Dos reglas la quitaban unas décimas antes de tiempo (arreglado después de la 0.1.8): el inicio también cuenta como pantalla completa, y al abrir una app Android sigue
    diciendo «barra escondida» hasta que termina de abrir. `apuros` (en `Tira.estado()`) cuenta si vuelve a pasar: las capturas se lo pierden, mirar el video cuadro por cuadro.
  - **Batería (25 de diciembre):** el dueño avisó que la 0.1.5 completa le gastaba batería en su vivo. En el celular virtual, quieta casi no gasta, así que se quitó lo que
    solo se nota con el uso real (0.1.6): la isla se redibujaba 4 veces por segundo mientras sonaba algo (un video también cuenta), se leían todos los avisos cada vez que
    cambiaba uno y la pantalla de bloqueo seguía atenta con la pantalla apagada. «Copiar diagnóstico» ahora dice cuánto procesador usó. **La causa en su celular no está confirmada.**
  - **El panel se abría solo con cada notificación (0.1.5, lo reportó el dueño):** cuando un aviso se asoma arriba, Android manda el mismo evento que al abrir su panel (van en
    la misma ventana), y otro al irse. Desde la 0.1.6 solo cuenta si tocaron el borde de arriba hace poco o si no acaba de llegar un aviso. La prueba usa `Juego --ez asoma true`.
  - **Avisos que no se asoman arriba (0.1.9, lo reportó el dueño, edición completa):** Android solo asoma los que cada app marcó como urgentes (importancia alta), y muchas marcas lo
    traen apagado. `Asoma.java` espera 0,65 s a ver si Android lo muestra (el evento de su ventana) y, si no, lo asoma MoonOS; no en silencio, bloqueado, con el panel abierto ni con los
    avisos sin sonido. Además, un aviso recién llegado ya no se toma por el panel de Android aunque hayan tocado arriba (`suPanel`, `quita`). Se apaga en «Panel de MoonOS» → «Avisos arriba».
    Android 8 no manda ese evento: ahí se confía en que asoma los urgentes. Prueba: `probar-avisos.sh`. «Copiar diagnóstico» dice cuántos asomó cada uno.
    Si la app que manda el aviso ya está a la vista, o hay un juego o video a pantalla completa, solo se asoman los urgentes. Pasa en Android 8, 11 y 14 (25 de diciembre); **falta que el dueño la pruebe en su vivo**.
    En una corrida el inicio de la básica se redibujó 10 veces en 8 segundos (Android 14) y no se repitió: ahora la prueba mide de nuevo y anota el momento de cada dibujo.
  - **Pantalla de bloqueo (0.1.5, edición completa, la pidió el dueño):** `Bloqueo.java` es una pantalla que va *encima* del bloqueo de Android (`showWhenLocked`), se
    pone al apagar la pantalla y al deslizar le pide a Android que abra. El PIN, el patrón y la huella son siempre los de Android: no se pueden ni se deben
    cambiar. Si algo falla, se quita y queda la de Android. Los avisos muestran solo la app y cuántos son, salvo que la persona active «Leer avisos bloqueado».
    `getLockscreenVisibilityOverride()` existe recién desde Android 12: antes, la app se cae al pedirlo.
  - El toque justo sobre la cámara (la muesca) lo absorbe Android: la isla se abre tocando a los lados.
  - **Franja blanca arriba al escribir (vivo del dueño, 25 de diciembre):** la pinta el teclado, no MoonOS. Si la app esconde la barra de Android y el celular tiene
    muesca, la ventana del teclado llega hasta arriba y pinta ahí su propio color. `Techo.java` pone una tira nuestra encima del teclado mientras se escribe. La prueba
    usa un teclado de mentira (`android/prueba/…/Teclado.java`); al detener su app, Android vuelve al otro teclado y hay que elegirlo de nuevo.
  - El dueño probó la 0.1.5 completa en su vivo (24 de diciembre en su hora): la barra y el panel ya son los de MoonOS. Reportó que al bajar el panel **se asoma la barra
    de Android** un instante: la muestra el sistema al deslizar desde el borde y no se puede pedir que no. Desde la 0.1.6 `Techo` la tapa en el inicio, y la tira en los juegos.
  - Desde Claude en el celular **no se puede instalar un APK**: hay que darle un enlace que se abra en el navegador.
  - En la edición **básica** no se puede evitar que el borde de arriba abra el panel de Android: solo la completa, con su permiso puesto, lo cambia por el nuestro.
  - El panel se cierra solo cuando se abre *otra* app: el aviso de la app que ya estaba debajo y el cartel «pantalla completa» de Android no cuentan.
  - Sin el permiso de Accesibilidad no cambia nada fuera del inicio, y no se notaba (el dueño creyó que ya estaba todo puesto, porque los interruptores salían
    encendidos): desde la 0.1.5 la guía dice «Apagado» y los interruptores se ven apagados hasta que «Panel y barra» esté en «Listo».
  - **Xiaomi y los gestos (0.1.11, 26 de diciembre):** un Xiaomi 14 Pro se quedó sin gestos al poner MoonOS de inicio. Es de Xiaomi: bloquea sus gestos con cualquier pantalla de inicio que no sea la
    suya (Smart Launcher lo explica en su ayuda) y vuelve a los tres botones; ninguna app puede encenderlos. Por eso la completa trae los suyos, **apagados** de entrada (Ajustes → «Gestos de MoonOS»,
    `Gestos.java`): lados para volver, línea de abajo para ir al inicio y, con el dedo quieto, recientes. Una franja tapa los tres botones (el dueño no quería verlos), pero ese espacio no se recupera.
    Se quitan a pantalla completa, de lado y bloqueado. Prueba: `probar-gestos.sh`. **Falta probarlos en un Xiaomi de verdad.** En un vivo V50 la 0.1.9 funcionó bien (lo contó el dueño).
  - **«No me salen las opciones» (0.1.10, 26 de diciembre):** en la completa los ajustes tienen 13 filas y en una pantalla corta caben 11 o 12: al deslizar, «Panel de MoonOS» (la primera) quedaba
    escondida justo bajo el título, sin ninguna señal. Ahora «Activar» va en el título mientras falta el permiso y unas flechas avisan que hay más filas. Los celulares de la prueba son altos y ahí
    cabía todo: `probar-completa.sh` revisa también una pantalla corta. Los textos se achican o se cortan con «…» si no caben (`U.cabe`).
  - **Listas que se quedaban cortas (26 de diciembre, para la próxima versión):** en un celular lento el primer aviso de movimiento llega con el dedo ya lejos. Al empezar a deslizar hay que
    descontar solo el margen (`y0 += margen`), no saltar a donde está el dedo (`y0 = y`), y contar también el lugar donde se suelta. Lo encontró la prueba de la pantalla corta en Android 14.
  - **Íconos pequeños y barras mezcladas (27 de diciembre, para la próxima versión):** lo contó alguien con un realme. «Íconos pequeños» (Ajustes, viene apagado) pone 5 columnas y el dock más bajo; también está en
    MoonOS Móvil. En «Todas las apps», la página de al lado se asomaba por la derecha (las columnas quedaban corridas aun quietas). Y al llegar un aviso, Android muestra su barra encima de la nuestra sin decirle a la app
    que se ve: lo único que avisa es que cambió quién la maneja, y `Manda.java` pregunta ahí. Sirve desde Android 12; en Android 11 siempre dice que la presta y **se siguen mezclando**. Preguntar tiene dos trampas: desde
    Android 14 deja pedida su barra (hay que esconderla de nuevo), y si otra orden interrumpe la pregunta, pedirle algo ahí mismo cierra la app. **Falta verlo en un celular de verdad.**
  - «Copiar diagnóstico» (Ajustes de MoonOS, última fila) copia el modelo, la versión y lo que hizo la barra, para arreglar fallas en celulares que no tenemos.
  - Está en la página (sección «MoonOS para Android», lo pidió el dueño el 24 de diciembre) como **versión de prueba**. El archivo va en `descargas/` con la versión en
    el nombre; al cambiarlo hay que actualizar en `index.html` el enlace, la versión y la huella SHA-256, y subir `versionCode` en el manifiesto.
  - **No anunciarla** en videos hasta que el dueño la pruebe en su celular. La llave con que se firma nunca va en el repositorio; si se pierde, quien ya
    tenga la app debe desinstalarla para poner una versión nueva.
  - `probar.sh` compara la pantalla antes y después de cada toque: falla si algo no se abre o no se cierra, no solo si la app se cae.
  - Si se abre desde su ícono y después se pone de inicio, Android crea **dos** pantallas de MoonOS: `solaUna()` deja solo la de inicio.
  - **Play Store (29 de diciembre de 2026):** el dueño pidió dejar lista la básica (0.1.12) para subirla más adelante. `EDICION=tienda` arma el `.aab`: es la básica sin «Buscar actualización» ni «estilo iPhone» (`Sistema.TIENDA`). Textos,
    imágenes y guía en `android/tienda/`; la política de privacidad está en `privacidad/index.html`. La firma de la tienda la pone Google. Las capturas salen de `moonos-android-ficha.yml`, con el Android libre, para no mostrar íconos de otras marcas.
  - Apunta a Android 16 (`targetSdkVersion` 36) con `enableOnBackInvokedCallback="false"`: sin eso, Android 16 deja de avisar cuando se vuelve atrás.
  - La cuenta regresiva es al año que viene y la isla la muestra solo en diciembre; el resto del año, la fecha y la batería. Los tres primeros días de enero saluda.
- **Eclipse para Android (26 de diciembre de 2026, en desarrollo):** lo pidió la gente y el dueño dijo que sí. App aparte en `android-eclipse/` (`com.moonoslinux.eclipse`), para que el launcher siga sin
  permiso de internet. Tres partes: órdenes con reglas fijas y sin IA (`Ordenes.java`), la IA del celular y «Mi API» (llave de cada persona).
  - La IA es Qwen3.5 2B comprimida (`UD-Q2_K_XL`, 1 GB, Apache 2.0), descarga opcional con su huella. En la prueba del 26 de diciembre fue la mejor de tres de 1 GB o menos, pero igual inventa datos (dijo
    que Argentina ganó el Mundial 2010, y que la capital de Australia es Sídney) y falla con las órdenes: por eso van con reglas. Pide casi 2 GB de memoria: recomendada para celulares de 8 GB o más.
  - El motor es llama.cpp (`motor/`, versión fija) en un proceso aparte: se apaga solo sin uso, y si Android lo mata por memoria, el chat sigue.
  - Lo que llega de otra app queda escrito pero no se manda solo, y lo que contesta la IA nunca se toma como orden. **Falta probarla en un celular de verdad** (velocidad y batería sin medir).
  - «Mi API» es la opción recomendada (lo dijo el dueño: no exige al equipo). Los servicios retiran modelos seguido: revisar los de `Api.java` y los de `SERVICIOS` en `moonos-ia`; en el PC, los que se retiren se agregan a `RETIRADOS`,
    que también cambia lo que cada persona guardó.
- **MoonOS Móvil (26 de diciembre de 2026, en desarrollo):** el dueño pidió «un sistema operativo, pero en vez de root, una app». Es MoonOS completo dentro de una app (`android-movil/`, `com.moonoslinux.movil`): arranque,
  bloqueo, escritorio, ventanas con gestos, apps abiertas y cinco apps propias (Archivos, Navegador, Notas, Calculadora y Ajustes). No cambia la pantalla de inicio ni pide permisos especiales. Presentarlo como «una experiencia completa
  dentro de tu Android», nunca como un sistema que reemplaza a Android. WhatsApp, TikTok y los juegos se abren en Android, fuera de sus ventanas; no modificar apps de otros (a la gente le bloquean la cuenta).
  - Comparte con el launcher los archivos de `compartidos.txt` (escritorio, dock, isla, fondos, centro de control): un cambio en `android/src` hay que probarlo en las dos apps. Las diferencias van en `Inicio.java` (cada app tiene el suyo).
  - Los bordes: Android se queda con los 24 dp de abajo y, al deslizar desde ahí o desde los lados, asoma sus botones unos segundos; el gesto siguiente caía encima de ellos y sacaba de MoonOS. Por eso los lados van en
    `setSystemGestureExclusionRects`, la línea de inicio va a 26 dp y `guardaBarras()` los esconde enseguida. Desde el borde de arriba siempre se pueden ver: es la salida.
  - Notas y Archivos se borran al desinstalar la app, y se avisa. Google no deja iniciar sesión dentro del Navegador (así es con cualquier app que muestre páginas).
  - Prueba: `moonos-movil.yml` (Android 8, 11 y 14, con botones y con gestos) y `prueba/mira.sh`, que la dibuja y la toca en el computador en un minuto, también en tamaño de tablet.
  - Páginas como apps (0.1.1, las pidió el dueño): `Pagina.java`. Cada una tiene su ícono (el que ofrece la misma página) y su ventana sin barra de dirección. Si se va a otro sitio, la barra aparece y dice dónde está:
    no quitarla, es lo que evita que otra página se haga pasar por ella. No se cambia el nombre con que el navegador se presenta para saltarse el bloqueo de Google al iniciar sesión.
  - Las apps del celular van aparte (0.1.1): el dueño probó la 0.1.0 y dijo «se ve como mi interfaz no cambió nada», porque salían las mismas apps que en su celular y al abrirlas volvía la barra de Android. Ahora «Todas las apps»
    muestra solo lo de MoonOS; las del celular están en «Celular» (y al buscar), y la primera vez se avisa que se abren en Android. En «Tienda» se agregan páginas conocidas con un toque: ahí van solo nombres y direcciones, nunca logos.
  - Gestos en un celular lento (0.1.1): a veces Android avisa solo cuando el dedo se apoya y cuando se suelta, sin nada en el medio: hay que mirar también dónde se soltó. Y si asoma sus botones (por el teclado o por un gesto
    desde el lado), se guardan enseguida, porque el gesto siguiente cae encima de ellos y saca de MoonOS.
  - Reddit y Mapas (openstreetmap) no están en la Tienda: el primero no se pudo comprobar y el segundo apagaba el celular virtual. Con miles de toques al azar sobre la demo de la página, una vez Android avisó que MoonOS no
    respondía; no se repitió. Si vuelve a pasar, la prueba guarda en qué estaba (`pegada.txt`) o por qué lo cerró Android.
  - La 0.1.0 y la 0.1.1 se le mandaron al dueño el 26 de diciembre. **Falta que la pruebe en su celular**; no anunciarla antes.
- **PlanckOS (30 de diciembre de 2026, prototipo):** el dueño quiere un segundo sistema, tipo Mint: lo más parecido a Windows, muy fácil y con 500 MB de memoria o menos recién encendido. Va en **la misma página y el mismo
  repositorio** que MoonOS («ninguno va a estar aparte»), en `planck/`. `planck/prototipo/` arma Debian 13 con LXQt y con XFCE y mide la memoria (`planck-prototipo.yml`). Lo que se sabe del nombre:
  - AtomOS (su primera idea) es el sistema de los monitores Atomos. PlanckOS también lo usan otros: planck-os.org es un Linux técnico, planckos.com tiene dueño y «PLANCK» es marca registrada en computación en Estados Unidos.
    **Revisarlo antes de anunciarlo**; la alternativa propuesta es «MoonOS Planck».
  - Memoria recién encendido en la VM (30 de diciembre, sin tienda ni actualizaciones): LXQt 360, 386 y 483 MB con 1, 2 y 4 GB; XFCE 446, 461 y 579. Con Firefox y 2 GB, unos 800 a 950 MB los dos (varía entre corridas). **Falta medirlo
    en un PC real** y que el dueño elija escritorio y logo. QEMU guarda torcidas las fotos con 1366 de ancho: usar 1600×900.
  - Elegido el 30 de diciembre: logo **«Espectro»** (`planck/logo/`, la curva de Planck) y aspecto de vidrio («que sea liviano pero que no pierda su belleza de liquid glass»). El vidrio no se desenfoca en vivo: `planck-vidrio` desenfoca el
    fondo una vez al iniciar sesión y la barra y el menú usan ese pedazo como imagen (`gtk.css`). El escritorio que se está armando es XFCE, el recomendado.
  - `planck-prototipo.yml` arma la ISO (`construir.sh`, `iso/hacer-iso.sh`), mide la memoria (`medir.py`) y la instala con Calamares en UEFI con Secure Boot y en BIOS (`probar-iso.py`). La ISO queda como archivo de la corrida: no se publica.
    La prueba mira adentro de la ISO sin cambiarla: le pasa a systemd una consola de más por SMBIOS. El arranque es el firmado de Debian: su carpeta en EFI tiene que llamarse `debian`.
  - «Centro de PlanckOS» (`planck-centro`): tienda, actualizaciones, fondos y ajustes en una ventana que al cerrarse termina. De MoonOS solo se traen cosas que no quedan encendidas.
  - Lo que se aprendió: con «páginas enormes» apagadas (`planck-memoria.service`, equipos de menos de 6 GB) se ahorran unos 150 MB. uBlock de fábrica gasta hasta 1,3 GB al abrir Firefox y dejaba pegado un PC de 1 GB: por eso no viene.
    Con Secure Boot, GRUB solo acepta la letra que trae adentro (`(memdisk)/unicode.pf2`). El instalador no achica las láminas: las corta.
  - **Estado (30 de diciembre de 2026):** la ISO de la corrida 52793817955 pasó todo en máquinas virtuales (USB, instalador, clave, actualizar, aviso, driver de NVIDIA e instalar una app). Memoria recién encendido: unos 330 a 400 MB según el PC tenga 1, 2 o 4 GB. **Falta** probarla en un PC
    real (Wi-Fi, sonido, tarjeta de video), instalar junto a Windows, un repositorio para que lleguen las mejoras propias de PlanckOS (hoy «Actualizar» trae solo lo de Debian y las apps) y revisar el nombre. **Publicada como Beta el 1 de enero de 2027** (`planck-2027.01.01-22`).
  - **Primer PC real (31 de diciembre):** el dueño la encendió desde un USB y funciona. Faltaba la tecla Windows (las pruebas abrían el menú solo con el mouse): ahora la pone `construir.sh` con otros atajos de Windows, y `medir.py` la prueba.
  - **Aviso y driver de NVIDIA (30 de diciembre):** los dos relojes de systemd (`planck-revisar`, `planck-avisar`) no dejan nada encendido y avisan una vez al día; actualizar sigue siendo a mano. `planck-nvidia` pone el driver de Debian (550: de la
    GTX 900 a la RTX 40; **las RTX 50 no**), y el botón del Centro sale solo si la tarjeta está en `nvidia.ids`. Con Secure Boot hay que aceptar una llave en la pantalla azul de MOK, con un número que muestra el Centro. En la máquina virtual se probó con una tarjeta de
    mentira que se arma, se firma y Secure Boot lo acepta. **Falta verlo andando en un PC con NVIDIA**, sobre todo en notebooks con dos tarjetas.
  - `lxpolkit` trae `NotShowIn=XFCE`: lo enciende `planck-permisos.desktop`. Sin él no se abre la ventana de la contraseña.
  - **Bordes redondeados (30 de diciembre, los pidió el dueño):** los hace picom (`etc/xdg/picom.conf`, lo enciende `planck-ventanas.desktop`), porque xfwm4 solo redondea arriba. picom gasta 3 MB, pero guarda copias de la pantalla en Xorg: en total
    son unos 20 MB más recién encendido (a 1600×900 y sin tarjeta de video). Se apaga en el Centro. Las «ventanas de gelatina» necesitan Compiz: unos 70 MB más, y se pierden estas esquinas y las barras de título. No se pusieron.
  - GTK: una etiqueta que puede partirse en la barra del costado hacía que el Centro pidiera 790 de alto; «Abrir un archivo» solo respeta el tamaño si la persona ya tiene guardados tamaño **y** lugar (por eso va un dconf en `/etc/skel`).
  - Nada de órbitas ni átomos en el logo ni en el fondo: tres órbitas cruzadas es el de React, y el dueño avisó que las órbitas se parecen al de Quantum. Parecido a Windows, pero sin su logo, sus íconos ni sus fondos.
  - **Publicación (1 de enero de 2027, la pidió el dueño):** `planck-prototipo.yml` en main publica la ISO como `planck-AAAA.MM.DD-N` (preliminar, nunca «latest»: esa es de MoonOS) solo si pasaron todas las pruebas. La sección de la página sale sola cuando hay una ISO
    publicada. Lo propio de PlanckOS va en el paquete `planck-base` (`hacer-paquete.sh`), en el repositorio `planck-repo`: llega con el botón «Actualizar». Los archivos que ya son de un paquete de Debian no van ahí, y lo de `/etc/skel` solo sirve para personas nuevas: un cambio
    de barra para quien ya instaló necesita su propio paso. El dueño dijo que la interfaz se ve «media fea, y confusa»: hay tres propuestas en `planck/arte/propuestas/` y **falta que elija**.
    El repositorio vacío va sin el archivo `Packages` (GitHub no acepta archivos vacíos y apt no acepta uno con una línea en blanco). `planck-lista` sigue solo con Debian si ese repositorio no responde.
- **Video de anuncio de PlanckOS (30 de diciembre de 2026):** `moonos/marketing/video/planck/`, vertical y sin voz, con el estilo y el audio de un video que mandó el dueño (el audio es de otra persona: no va en el repositorio). Dice que ya estamos en
  eso, sin fecha. El dueño sabía que otros usan el nombre y que «PLANCK» es marca registrada en Estados Unidos, y eligió mostrar «PlanckOS» igual. La memoria va como «Menos de 500 MB» con «medido en una máquina virtual» debajo: no quitar esa aclaración.
- **Video de YouTube «¿Te sirve MoonOS o necesitas otra distro?» (31 de diciembre de 2026):** `moonos/marketing/video/que-distro/` (ver `LEEME.md`), de 7 minutos y con la voz de verdad del dueño. Su voz y la canción de despedida que eligió (de otra persona)
  **no van en el repositorio**, y nada de eso pasa por GitHub: allá solo se graban las escenas (`moonos-video-que-distro.yml`, `ESCENAS=` elige cuáles). Steam no abre en la ISO en vivo por falta de espacio: por eso se muestra en el dock.
- **Canal de YouTube «Himplacencio» (31 de diciembre de 2026):** el dueño eligió ese nombre como nombre de empresa (no solo MoonOS). El video vertical que lo anuncia está en `moonos/marketing/video/canal/`, con el audio de su video de referencia (de otra
  persona: no va en el repositorio). Logo, perfil y banner: `moonos/marketing/himplacencio/`. Los pidió profesionales, con colores elegantes y **sin una H**; eligió «Horizonte» (la luna de MoonOS sobre las curvas de PlanckOS).
  El banner dice «Creadores de sistemas y software»: no nombrar ahí MoonOS ni PlanckOS, porque todavía no saben qué más van a hacer.
- **Shorts (31 de diciembre de 2026):** `moonos/marketing/video/shorts/` (ver `LEEME.md`), con la voz de verdad del dueño sacada del video largo. Hechos: «¿Te sirve MoonOS?», «¿Qué Linux elegir?» y «¿PC antiguo?»; falta «Esto lo hace MoonOS».
- **Video de YouTube «Las 5 peores fallas de mi sistema operativo» (31 de diciembre de 2026):** `moonos/marketing/video/cinco-fallas/` (ver `LEEME.md`), de 5 minutos, con la voz de verdad del dueño (no va en el repositorio) y música propia. La luna escondida que promete
  sale una sola vez, en el minuto 4:25: no dibujar otra luna dorada. Los números (200 armados, 46 fallidos, 22 y 32 computadores) están en `guion.md` con su origen.
- **Video de YouTube «Si Linux es gratis, ¿dónde está la trampa?» (1 de enero de 2027):** `moonos/marketing/video/la-trampa/` (ver `LEEME.md`), de 5 minutos y medio, con la voz de verdad del dueño. En sus videos largos la despedida lleva su canción de The Last of Us
  (de otra persona: no va en el repositorio): ponerla sin que tenga que recordarlo. Hay otro guion listo, «Le hice una casa a una IA», en `casa-eclipse/`: falta su voz y que grabe la pantalla.
- **Video de felices fiestas (24 de diciembre de 2026):** `moonos/marketing/video/fiestas/`, sin voz y con música propia («Jingle Bells» es de
  dominio público). Se dibuja en GitHub con `moonos-video-fiestas.yml` al cambiar `render.json`. Dice «2027, el año de MoonOS completo»: no
  prometer un día exacto.
- **Video de la app para Android, el regalo de Navidad (25 de diciembre de 2026):** `moonos/marketing/video/app/`, sin voz y con música propia, al ritmo del video que mandó el
  dueño (tomas de un comercial con celulares 3D). El celular, la música y los textos son nuestros: no se copió nada de ese video.
  - `grabar/` corre la app de verdad con Robolectric y su propio reloj, y guarda cada cuadro (60 por segundo exactos); `escena.py` y `celular.py` dibujan los celulares con
    Blender; `montar.py` pone letras, acercamientos y nieve; `sonido.py` hace la música. Los tiempos de todo salen de `ritmo.py` (124 golpes por minuto).
  - Se dibuja en GitHub con `moonos-video-app.yml` al cambiar `render.json`. `fps` puede ser 60 (TikTok no acepta más), 90 o 120: la app se graba de nuevo a esos cuadros. Con `pantallas_de` y `tomas_de` (número de otra corrida) reutiliza lo ya hecho, y con `solo` redibuja
    únicamente esas tomas. Los íconos de las otras apps salen del celular virtual en cada corrida: no se guardan en el repositorio.
  - Muestra solo lo que tiene la edición de la página y dice «Versión de prueba»: no agregar promesas de batería ni de velocidad.
  - El dueño lo pidió con el **mismo audio** de su video de referencia: `mismo-audio.py video.mp4 referencia.mp4 salida.mp4` lo calza con nuestros cortes, lo corta donde empieza el
    sonido del logo de TikTok (segundo 31,5) y sigue con la misma canción hasta el final. Ese audio es de otra persona: **no va en el repositorio**, y TikTok puede silenciarlo. La versión
    con música propia es la que arma GitHub.
  - Si un objeto gira con cuaterniones, `q` y `-q` son el mismo giro: si cambia el signo entre dos cuadros, la estela de movimiento da una vuelta entera.
- **La casa de Eclipse (30 y 31 de diciembre de 2026, segunda versión):** idea del dueño: un juego donde la IA tiene su casa y su vida, y uno la visita para conversar. Está en `casa-eclipse/` (Godot 4.8, todo dibujado con código; ver su `README.md`).
  La rutina son reglas fijas con la hora del PC y no gasta IA: se usa solo al hablarle a alguien. En la segunda versión pidió más interacción, casa propia, que acepte ayuda, que sea más humano y conteste rápido, y después un juego de rol: ver tu cuerpo, supermercado
  con otros robots, trabajos y dinero. Lo que se pide con reglas fijas (ayudar, invitar, abrazar) contesta al instante; la IA liviana del juego es Qwen3.5 4B (15 de 16 bien en la prueba; la «Más lista» de MoonOS, 12).
  - Las monedas son solo del juego: no venderlas por dinero de verdad.
  - Prueba: `casa-eclipse/prueba.sh` (12 modos). Va en MoonOS desde el 1 de enero de 2027 (lo pidió el dueño); en PlanckOS no. **Falta probarla en un PC con tarjeta de video**, con la IA de verdad dentro del juego, la voz y el micrófono.
  - **Voz propia (0.3, 31 de diciembre):** clonada con BlueTTS de 9 segundos del audio que el dueño sacó de Google AI Studio; dice cualquier frase y cada vecino tiene la suya. Va en la carpeta `voz` junto al juego (`hacer-voz.sh`, unos 300 MB, sin instalar nada). Las condiciones de Google prohíben copiar partes de su servicio:
    **la voz de Eclipse y el audio no van en el repositorio ni se publican**; para publicar el juego hay que hacer una voz nueva.
    El dueño la oyó «rara, con errores en la coma»: el motor viene con español de España (va `BLUE_ES_VARIANT=es-419`) y se quedaba callado hasta 1,6 s; `voz-motor.py` dice frase por frase y recorta las pausas. Eligió la muestra «A» (trozo del segundo 5,2 al 14,3 de su audio).
  - **Siente y entiende (0.4, 31 de diciembre):** el dueño contó que «es media tonta, le digo algo y la malinterpreta». La causa eran las reglas fijas: se activaban con cualquier palabra parecida («mi papá perdió el trabajo» buscaba trabajo) y le daban a la IA un contexto falso.
    Ahora una regla exige la frase entera (`Frases.pedido`) y lo demás lo entiende la IA, que empieza cada respuesta con `<emoción | acción>`. Se nota en la cara, la cabeza, la corona y la voz, y se le pasa. Para la visita siguiente se guarda solo la emoción, no lo que se dijo. No debe hacer sentir culpable a nadie.
    Que escriba además qué entendió (`CASA_LEE=1`) salió peor. `prueba-ia.py` mide 26 frases fáciles de malinterpretar: no poner esas mismas frases como ejemplo en `hablar.py`.
  - **Se quedaba pegado (0.5, 1 de enero de 2027, lo mostró el dueño):** le dijo «tonto», Eclipse contestó alegre y después repitió la misma pregunta a todo. Una IA chica copia sus propias respuestas si las ve en la charla. Ahora `hablar.py` no deja salir una frase que ya dijo
    (`sin_repetir`); si no queda nada, pregunta de nuevo sin mostrarle lo anterior, y lo repetido nunca queda guardado en la charla. Prueba: `prueba-repite.py`.
  - **Se actualiza sola (0.3, la pidió el dueño):** `actualiza.gd` baja `casa-<n>.pck` (unos 250 KB) del release `casa-eclipse`, comprueba su huella y lo cambia al salir. No toca la voz, la IA ni los recuerdos. En MoonOS, `moonos-casa-eclipse` descarga el juego la primera vez (22 MB) y cambia el motor si hace falta.
    Para sacar una versión: subir `VERSION` en `actualiza.gd` y llevarlo a main; `casa-eclipse.yml` la arma, la prueba y la publica sola. La versión pública usa la voz de Luna. Pruebas: `prueba-actualiza.sh` y `prueba-lanzador.sh`.
