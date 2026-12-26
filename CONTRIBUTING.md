# Cómo colaborar con MoonOS

¡Gracias por querer ayudar! MoonOS es una distribución de Linux gratis para jugar, basada en Arch Linux,
hecha en español. Toda ayuda suma: arreglar una falla, probar en tu PC, traducir, mejorar un texto o
diseñar.

## Formas de ayudar sin programar

- **Probar en tu PC y contar qué pasó.** Lo más valioso es saber cómo anda MoonOS en equipos reales:
  qué tarjeta gráfica tienes, qué funcionó y qué no. Usa el canal **Beta** (app Actualizaciones →
  «Canal de actualizaciones») si quieres probar lo nuevo antes que nadie.
- **Reportar una falla** en [moonoslinux.com](https://moonoslinux.com) (botón «Fallas y reportes»),
  en el [Discord](https://discord.gg/aM3cs5Bpw) o como *issue* aquí en GitHub. Cuenta:
  1. qué hiciste;
  2. qué esperabas y qué pasó;
  3. tu equipo (procesador, tarjeta gráfica, RAM) y si usas dual boot con Windows.
- **Medir antes de afirmar.** Si comparas FPS o RAM con otro sistema, di cómo lo mediste (juego,
  benchmark, ajustes). MoonOS no promete números que no se midieron.

## Cómo enviar un cambio

1. Haz un **fork** de este repositorio y trabaja en una rama tuya.
2. Haz el cambio y pruébalo (más abajo, cómo).
3. Abre un **Pull Request** contra `main` explicando qué cambia y cómo lo probaste.

Nunca se comparte el acceso a la cuenta de nadie: todo entra por Pull Request.

## Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Lista de paquetes de la ISO | `moonos/profile/packages.x86_64` |
| Permisos de los programas nuevos (755) | `moonos/profile/profiledef.sh` |
| Apps propias (Python + PyQt6): Bienvenida, Tienda, Luna, Actualizaciones… | `moonos/profile/airootfs/usr/local/bin/` |
| Lo que queda siempre encendido, en Rust | `moonos/vigia/` (se compila con su `construir.sh`) |
| Dock, isla y demás widgets de Plasma | `moonos/profile/airootfs/usr/share/plasma/plasmoids/` |
| Configuración del instalador (Calamares) | `moonos/profile/airootfs/usr/share/moonos/calamares/` |
| Paquete `moonos-base` (lo que reciben los PCs ya instalados) | `moonos/paquete/hacer-paquete.sh` |
| Construcción y pruebas automáticas | `.github/workflows/` |
| Página moonoslinux.com | `index.html` |

Si agregas un programa nuevo en `usr/local/bin/`, súmalo también a `profiledef.sh` (permisos 755) y a
la lista `incluir=` de `hacer-paquete.sh`, para que llegue a los PCs ya instalados.

## Cómo probar

- **Apps de Python sin instalar MoonOS:** casi todas tienen un modo de prueba con datos de ejemplo:
  `MOONOS_DRY=1 python3 moonos/profile/airootfs/usr/local/bin/moonos-actualizar`.
  Con `MOONOS_SHOT=captura` guardan una captura y se cierran.
- **La ISO completa:** cada Pull Request construye la ISO en GitHub Actions y la prueba en máquinas
  virtuales (arranque e instalación con Calamares en UEFI, BIOS y junto a Windows). Revisa que esas
  pruebas pasen. Si una falla, la ISO no se publica.
- **En tu PC:** usa una máquina virtual o un PC sin datos importantes. Antes de cada actualización
  MoonOS guarda una copia del sistema («Volver atrás»).

## Estilo

- **Textos para la gente en español** (de Latinoamérica), claros y sin tecnicismos innecesarios.
  Los nombres de variables y funciones también van en español, como en el resto del código.
- Cambios pequeños y fáciles de revisar: mejor varios Pull Requests cortos que uno gigante.
- No subas datos personales de nadie (nombres completos, correos, fotos) ni contraseñas o llaves.
- Nada de código, logos ni paquetes que no se puedan redistribuir (por ejemplo, los paquetes de
  CachyOS: su política no lo permite).

## Licencia

MoonOS es software libre bajo la **GPL-3.0 o posterior** (archivo [`LICENSE`](LICENSE)). Al enviar un
Pull Request aceptas que tu aporte se publique bajo esa misma licencia. Las partes de terceros
conservan su propia licencia (lista en el [`README.md`](README.md)).
