# Video «Se arregló el arranque» (guion, para cuando salga la ISO nueva)

**No publicar todavía.** Antes tiene que pasar esto:

1. El dueño lo prueba en su PC y arranca.
2. El arreglo se une a `main`.
3. Sale la ISO nueva en GitHub Releases.

Al montar, poner en la escena 5 el nombre de esa versión.

Duración: unos 35 s, vertical 1080×1920 (TikTok).

## Texto para la voz (Google AI Studio)

En AI Studio, en «Generate speech», pegar primero esta indicación de estilo y después el texto:

> Lee en español latinoamericano, con un tono cercano y tranquilo, como quien da una buena noticia a
> su comunidad. Ritmo natural, con una pausa corta entre cada frase.

Texto:

> Varios de ustedes nos contaron que, después de instalar MoonOS, la PC se quedaba trabada en
> «Loading Linux linux-zen».
> Ya encontramos la causa: al instalar, el kernel se copiaba de una forma que el gestor de arranque
> no podía leer completa.
> Lo corregimos, y lo probamos instalando de cero en UEFI y en BIOS Legacy: en los dos casos MoonOS
> arranca sin problemas.
> La corrección ya viene en la ISO nueva.
> Y si ya lo instalaste y no te arranca, no pierdes nada: en el Discord hay una guía de cinco minutos
> para rescatarlo.
> Gracias por avisarnos. Link en el perfil.

## Escenas (se calzan con la voz usando `ffmpeg silencedetect`)

| # | Voz | Imagen |
|---|-----|--------|
| 1 | «…se quedaba trabada en Loading Linux linux-zen» | Pantalla negra con «Loading Linux linux-zen…». Es la captura de la prueba que falló, con el mensaje «fin prematuro del fichero /@/boot/vmlinuz-linux-zen» (está en el historial de `moonos/test-results/calamares-uefi`). |
| 2 | «Ya encontramos la causa…» | Tarjeta simple: «El kernel se copiaba con huecos → GRUB no lo leía entero». |
| 3 | «Lo corregimos y lo probamos…» | Instalación en Calamares: `calamares-uefi/2-calamares-instalando.png` y `4-calamares-final.png`. |
| 4 | «…en los dos casos MoonOS arranca» | Arranque desde el disco: la secuencia `calamares-uefi/5-disco-*.png` (3 s → 230 s), con las marcas «UEFI ✓» y «BIOS Legacy ✓». |
| 5 | «La corrección ya viene en la ISO nueva» | Página de descargas de moonoslinux.com con el nombre de la versión nueva. |
| 6 | «…una guía de cinco minutos…» | Tarjeta de Discord: discord.gg/aM3cs5Bpw (la guía es `moonos/web/GUIA-RESCATE-ARRANQUE.md`). |
| 7 | «Gracias por avisarnos» | Logo de MoonOS + moonoslinux.com |

## Descripción sugerida para TikTok

Ya está corregida la falla que dejaba MoonOS trabado en «Loading Linux linux-zen» después de instalar.
Se probó en UEFI y en BIOS Legacy. Si ya lo instalaste y no arranca, en el Discord está la guía para
rescatarlo sin perder nada. #linux #gaming #moonos
