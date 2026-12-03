# Widgets experimentales de MoonOS

Orbit y Fase lunar son paquetes nativos para Plasma 6. Todavía no se instalan ni se activan automáticamente en el escritorio público. Probar con un usuario de prueba y Plasma 6.

## Instalación de prueba (sin sudo)

Desde la raíz del repositorio:
```sh
kpackagetool6 --type Plasma/Applet --install moonos/experiments/orbit
kpackagetool6 --type Plasma/Wallpaper --install moonos/experiments/moon-phase-wallpaper
```

Si ya están instalados, usar `--upgrade` en vez de `--install`. Agregar Orbit desde el selector de widgets del panel y elegir Fase lunar desde la configuración del fondo de escritorio.

Orbit usa GameMode, Plasma5Support y el módulo MPRIS de Plasma. Se cierra y descarga controles y lectura de RAM cuando GameMode está activo; queda una consulta de estado cada cinco segundos. Si la consulta falla, se oculta en vez de asumir que no hay juego. Los juegos sin integración GameMode no se detectan automáticamente. Los atajos solo invocan comandos fijos de MoonOS y Ajustes del sistema.

El fondo calcula una fase aproximada en el equipo, actualiza cada hora y no tiene animaciones continuas. No es una efeméride astronómica exacta.

## Criterios de aceptación

- Orbit: iniciar en modo normal, abrir con clic o cursor, mantener abierto mientras se interactúa, probar cierre manual y automático, probar reproducción multimedia y RAM.
- Activar GameMode en una sesión de prueba: Orbit debe ocultarse en un máximo de un ciclo de consulta; comprobar que los controles MPRIS y el lector de RAM se descargan. Al desactivar GameMode, debe regresar compacto. Comprobar dos juegos simultáneos y fallo del servicio.
- Probar atajos Luna, Turbo y Ajustes del sistema sin ejecutar una acción administrativa automáticamente.
- Medir RAM y CPU del escritorio antes y después, tanto abierto como cerrado y en juego; no aprobar si perjudica el rendimiento.
- Fondo: verificar luna nueva, cuartos, llena y cambio de mes con fecha de prueba; comprobar pantallas de distintas resoluciones.
- Comprobar que ambos componentes se pueden quitar y que no se alteran los paneles existentes.

## Quitar

Primero retirar Orbit del panel y elegir otro fondo. Después:
```sh
kpackagetool6 --type Plasma/Applet --remove org.moonos.orbit
kpackagetool6 --type Plasma/Wallpaper --remove org.moonos.faselunar
```

No modificar la configuración global del escritorio ni activar estos paquetes por defecto hasta validar en KDE.
