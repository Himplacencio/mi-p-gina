# Guion: «MoonOS, con Luna» (vertical, ~60 s, con voz)

Pedido del dueño (21 de diciembre de 2026): un video como el anuncio de Speechly que mandó (narradora que se presenta,
textos grandes con imágenes dentro de las palabras, ventanas de vidrio con un cursor, un panel y un cierre en un
escritorio). En MoonOS: **Luna narra**, se muestran **el escritorio Noche (isla y dock) y Eclipse**, con el fondo
«Cápsulas», y cierra con «Deja de configurar. Solo juega.». Script: `montar-moonos-anuncio.js`.

Los segundos son aproximados: cuando llegue la voz se miden con `silencedetect` (o el workflow «Transcribir una voz»)
y las escenas se calzan con ella.

| # | Segundos | Lo que dice Luna | Lo que se ve |
|---|----------|------------------|--------------|
| 1 | 0–4,5 | Prendes el PC, quieres jugar… y terminas media hora instalando cosas. ¿Te ha pasado? | «Prendes el PC, [pastilla] quieres *jugar…* y terminas instalando cosas.» palabra por palabra. |
| 2 | 4,5–9 | Con MoonOS, lo que necesitas para jugar ya viene listo. | La medialuna brilla, «MoonOS» y «Lo que necesitas para *jugar* ya viene listo.» |
| 3 | 9–13 | Hola, soy Luna. Vivo dentro de MoonOS, y te voy a mostrar lo que más me gusta. | Tarjeta de vidrio con el ícono de Luna que escribe lo que dice. |
| 4 | 13–24,5 | Primero, el escritorio. Se llama Noche, y sí, es oscurito… como a mí me gusta. Arriba tienes la isla: tu música, el volumen y la batería. Y abajo, el dock. Pasa el mouse… ¿viste? Crece. | El escritorio Noche entra inclinado; acercamiento a la isla y después al dock, con el cursor que pasa y los íconos que crecen. |
| 5 | 24,5–28 | Bonito, rápido… y tuyo. | Las tres palabras con pastillas al lado. |
| 6 | 28–45 | Ahora, mi favorita: Eclipse. Es la IA de MoonOS, y funciona en tu PC, sin internet. Le dices «mi juego va lento», y te explica qué hacer, paso a paso. O le pides «prepara todo para jugar», y te abre Steam, Discord y el modo juego. Tú solo le das a «Hacerlo». | Capturas reales de Eclipse: el cursor toca «Mi juego va lento» y aparece la respuesta; después «Prepara todo para jugar», el cursor toca «Hacerlo» y sale «Hecho». Etiqueta «Sin internet: todo queda en tu PC». |
| 7 | 45–47 | Y listo. Así de simple. | «Y *listo.*» con una medialuna. |
| 8 | 47–54,5 | Si juegas todas las noches, si estás aprendiendo Linux, o si solo quieres que tu PC funcione… MoonOS es para ti. | Tres tarjetas, una por frase, y «MoonOS es para *ti.*» |
| 9 | 54,5–60 | Es gratis, y es tuyo. Deja de configurar. Solo juega. | Notebook con «Es gratis, y es tuyo.», «Deja de configurar.» y «Solo *juega*.»; logo, moonoslinux.com y Discord. |

## Texto para la voz (de corrido, para grabarlo)

Versión 2 (21 de diciembre): el dueño pidió un diálogo que no suene a IA. Frases cortas, como alguien que habla,
con preguntas y un poco de humor de Luna (le gusta lo oscuro: es la luna).

> Prendes el PC, quieres jugar… y terminas media hora instalando cosas. ¿Te ha pasado?
>
> Con MoonOS, lo que necesitas para jugar ya viene listo.
>
> Hola, soy Luna. Vivo dentro de MoonOS, y te voy a mostrar lo que más me gusta.
>
> Primero, el escritorio. Se llama Noche, y sí, es oscurito… como a mí me gusta. Arriba tienes la isla: tu música, el
> volumen y la batería. Y abajo, el dock. Pasa el mouse… ¿viste? Crece.
>
> Bonito, rápido… y tuyo.
>
> Ahora, mi favorita: Eclipse. Es la IA de MoonOS, y funciona en tu PC, sin internet. Le dices «mi juego va lento», y
> te explica qué hacer, paso a paso. O le pides «prepara todo para jugar», y te abre Steam, Discord y el modo juego. Tú
> solo le das a «Hacerlo».
>
> Y listo. Así de simple.
>
> Si juegas todas las noches, si estás aprendiendo Linux, o si solo quieres que tu PC funcione… MoonOS es para ti.
>
> Es gratis, y es tuyo. Deja de configurar. Solo juega.

## Por qué cada frase es verdad

- **Eclipse funciona dentro del PC:** con la IA del PC (Qwen3 en `llama-server`) nada sale del equipo; la etiqueta
  «Sin internet» de las capturas es real. Con «Mi API» sí sale (no se muestra aquí).
- **«Prepara todo para jugar»:** las capturas `4-accion.png` y `5-hecho.png` son de la app real (abre Steam, Discord y
  el modo juego, y pide «Hacerlo» antes).
- **Isla y dock:** `org.moonos.isla` (música, volumen y batería) y `org.moonos.dock` (los íconos crecen con el mouse).
- **Escritorio Noche:** el aspecto de entrada en instalaciones nuevas, con el fondo «Cápsulas».

## La voz (21 de diciembre de 2026)

La grabó el dueño con Google AI Studio (65,9 s; no se guarda en el repositorio). Los segundos de `E` en
`montar-moonos-anuncio.js` salen de transcribirla palabra por palabra (faster-whisper, modelo small). En la
transcripción no aparece «como a mí me gusta» después de «oscurito»; ninguna escena depende de esa frase.

    node montar-moonos-anuncio.js <voz.wav> salida.mp4
