# Video «Fortnite en MoonOS: cómo vamos» (guion)

Diario de desarrollo: qué pide Fortnite en Linux, qué ya hicimos y qué falta. **Fortnite todavía no
funciona en MoonOS**, y el video lo dice claro.

**Antes de publicar:**
1. La prueba de Secure Boot (`secureboot` en `moonos-iso.yml`, rama `claude/secure-boot`) tiene que
   haber pasado. Si no pasó, se cambia la frase 4 por «Lo estamos probando en máquinas virtuales».
2. Sin logos, imágenes ni música de Fortnite o de Epic Games: solo el nombre, en texto. Al final va la
   línea «Fortnite es una marca de Epic Games. MoonOS no está afiliado a Epic Games».
3. No prometer fechas ni decir que Epic ya aprobó algo.

Duración: unos 40 s, vertical 1080×1920 (TikTok).

## Texto para la voz (Google AI Studio)

En «Generate speech», pegar primero esta indicación de estilo y después el texto:

> Lee en español latinoamericano, con tono cercano y entusiasta pero tranquilo, como quien le cuenta a
> su comunidad en qué está trabajando. Ritmo natural, con una pausa corta entre cada frase.

Texto (cada línea es una frase; entre frases va una pausa, que sirve para cambiar de escena):

> Fortnite ya se puede jugar en Linux, en beta.
> Pero tiene una condición: el PC tiene que arrancar con Secure Boot encendido.
> Y hasta ahora, MoonOS no arrancaba con Secure Boot.
> Así que nos pusimos a trabajar: ahora MoonOS firma su arranque y su kernel, y en nuestras pruebas ya arranca con Secure Boot, sin romper el arranque doble con Windows.
> Eso todavía no basta para Fortnite.
> Epic solo acepta sistemas firmados con llaves que ellos reconocen, y ese es nuestro siguiente paso.
> No vamos a usar trucos para saltarnos el antitrampas: lo vamos a hacer bien.
> Te iremos contando cómo avanza. Únete al Discord, link en el perfil.

## Escenas (se calzan con la voz usando `ffmpeg silencedetect`)

| # | Voz | Imagen |
|---|-----|--------|
| 1 | «Fortnite ya se puede jugar en Linux, en beta» | Tarjeta: «Fortnite en Linux · beta» (solo texto, sin logo), fondo de MoonOS. |
| 2 | «…Secure Boot encendido» | Tarjeta: candado + «Secure Boot: ON». |
| 3 | «…MoonOS no arrancaba con Secure Boot» | Captura real de la prueba de control: el firmware rechaza el arranque (`moonos/test-results/secureboot-uefi/sb-control-*.png`). |
| 4 | «…en nuestras pruebas ya arranca…» | Secuencia real del arranque con Secure Boot hasta la pantalla de inicio (`secureboot-uefi/sb-disco-*.png`) con las marcas «Secure Boot ✓» y «Arranque doble con Windows ✓». |
| 5 | «Eso todavía no basta para Fortnite» | Tarjeta: checklist (✓ Secure Boot · ✓ GRUB y kernel firmados · ○ llave reconocida por Epic · ○ kernel con módulos firmados). |
| 6 | «Epic solo acepta…» | Tarjeta: «Siguiente paso: llave oficial de MoonOS». |
| 7 | «No vamos a usar trucos…» | Tarjeta: «Sin trucos contra el antitrampas». |
| 8 | «Únete al Discord» | Logo de MoonOS + discord.gg/aM3cs5Bpw + moonoslinux.com y, abajo, la línea de marcas. |

## Descripción sugerida para TikTok

Fortnite ya está en beta para Linux, pero pide Secure Boot y llaves reconocidas por Epic. Esto es lo que
ya hicimos en MoonOS y lo que falta. Todavía no funciona en MoonOS: te contamos cuando avance.
Fortnite es una marca de Epic Games; MoonOS no está afiliado a Epic Games. #linux #gaming #moonos
