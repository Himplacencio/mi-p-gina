# Guion: «MoonOS, con Luna» (vertical, ~60 s, con voz)

Pedido del dueño (21 de diciembre de 2026): un video como el anuncio de Speechly que mandó (narradora que se presenta,
textos grandes con imágenes dentro de las palabras, ventanas de vidrio con un cursor, un panel y un cierre en un
escritorio). En MoonOS: **Luna narra**, se muestran **el escritorio Noche (isla y dock) y Eclipse**, con el fondo
«Cápsulas», y cierra con «Deja de configurar. Solo juega.». Script: `montar-moonos-anuncio.js`.

Los segundos son aproximados: cuando llegue la voz se miden con `silencedetect` (o el workflow «Transcribir una voz»)
y las escenas se calzan con ella.

| # | Segundos | Lo que dice Luna | Lo que se ve |
|---|----------|------------------|--------------|
| 1 | 0–4,5 | De prender el PC a estar jugando, lo de en medio debería ser fácil. | Texto grande que entra palabra por palabra; dentro de la frase, una pastilla con el fondo Cápsulas. «jugando» en cursiva. |
| 2 | 4,5–9 | MoonOS te deja a un clic de jugar, crear o preguntar lo que sea. | La medialuna brilla y aparece «MoonOS»; después «a un clic de *jugar*», y *jugar* cambia a *crear* y *preguntar*. |
| 3 | 9–13 | Hola, soy Luna, y te muestro cómo sacarle el jugo a MoonOS. | Fondo Cápsulas; una tarjeta de vidrio con el ícono de Luna que escribe «Hola, soy Luna…». |
| 4 | 13–24,5 | Primero, el escritorio Noche: negro, limpio y sin distracciones. Arriba, la isla te muestra la música, el volumen y la batería. Y abajo, el dock crece cuando pasas el mouse. | El escritorio Noche entra inclinado; acercamiento a la isla (canción, volumen, batería); después al dock, con el cursor que pasa y los íconos que crecen. |
| 5 | 24,5–28 | Bonito. Rápido. Tuyo. | Tres palabras, cada una con una pastilla al lado (el escritorio, el dock, la medialuna). |
| 6 | 28–45 | Ahora, veamos cómo Eclipse te ahorra todavía más tiempo. Eclipse es la inteligencia artificial de MoonOS, y funciona dentro de tu PC. Pregúntale «mi juego va lento, ¿qué hago?», y te explica paso a paso. O pídele «prepara todo para jugar»: abre Steam, Discord y el modo juego. Tú solo dices «Hacerlo». | Ventana real de Eclipse (capturas de la app). El cursor toca «Mi juego va lento» y aparece la respuesta; después «Prepara todo para jugar», el cursor toca «Hacerlo» y sale «Hecho ✓». Etiqueta «Sin internet: todo queda en tu PC». |
| 7 | 45–47 | ¡Eso es todo! | «¡Eso es todo!» con una medialuna pequeña. |
| 8 | 47–54,5 | Quizás juegas todas las noches. Quizás estás aprendiendo Linux. O quizás solo quieres que tu PC funcione. Seas quien seas, MoonOS se acomoda a ti. | Tres tarjetas, una por frase (un control, una terminal, el escritorio). Después «Seas quien seas, MoonOS se acomoda a ti». |
| 9 | 54,5–60 | Desde aquí, tu PC es tuyo. Deja de configurar. Solo juega. | Una notebook oscura sobre el fondo Cápsulas; en su pantalla «Desde aquí, tu PC es tuyo.», después «Deja de configurar.» y «Solo *juega*.». Cierra con la medialuna, «MoonOS» y «moonoslinux.com · Discord». |

## Texto para la voz (de corrido, para grabarlo)

> De prender el PC a estar jugando, lo de en medio debería ser fácil.
>
> MoonOS te deja a un clic de jugar, crear o preguntar lo que sea.
>
> Hola, soy Luna, y te muestro cómo sacarle el jugo a MoonOS.
>
> Primero, el escritorio Noche: negro, limpio y sin distracciones. Arriba, la isla te muestra la música, el volumen y la
> batería. Y abajo, el dock crece cuando pasas el mouse.
>
> Bonito. Rápido. Tuyo.
>
> Ahora, veamos cómo Eclipse te ahorra todavía más tiempo. Eclipse es la inteligencia artificial de MoonOS, y funciona
> dentro de tu PC. Pregúntale «mi juego va lento, ¿qué hago?», y te explica paso a paso. O pídele «prepara todo para
> jugar»: abre Steam, Discord y el modo juego. Tú solo dices «Hacerlo».
>
> ¡Eso es todo!
>
> Quizás juegas todas las noches. Quizás estás aprendiendo Linux. O quizás solo quieres que tu PC funcione. Seas quien
> seas, MoonOS se acomoda a ti.
>
> Desde aquí, tu PC es tuyo. Deja de configurar. Solo juega.

## Por qué cada frase es verdad

- **Eclipse funciona dentro del PC:** con la IA del PC (Qwen3 en `llama-server`) nada sale del equipo; la etiqueta
  «Sin internet» de las capturas es real. Con «Mi API» sí sale (no se muestra aquí).
- **«Prepara todo para jugar»:** las capturas `4-accion.png` y `5-hecho.png` son de la app real (abre Steam, Discord y
  el modo juego, y pide «Hacerlo» antes).
- **Isla y dock:** `org.moonos.isla` (música, volumen y batería) y `org.moonos.dock` (los íconos crecen con el mouse).
- **Escritorio Noche:** el aspecto de entrada en instalaciones nuevas, con el fondo «Cápsulas».
