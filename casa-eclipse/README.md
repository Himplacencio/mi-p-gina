# La casa de Eclipse

Un juego corto donde vas a visitar a Eclipse, la IA de MoonOS, a su casa en la Luna. Está hecho en Godot 4.8 y todo se dibuja con código: no hay modelos, fotos ni sonidos de otros.

- Eclipse vive con la hora del PC: duerme, riega, cocina, arregla un robot, lee, pasea y mira la Tierra. Esa rutina son reglas fijas (`DIA` y `LUGARES` en `eclipse.gd`) y no usa IA.
- La IA se usa solo al hablarle a alguien. `hablar.py` queda abierto mientras corre el juego y muestra la respuesta a medida que sale. Puede usar la IA liviana del juego (Qwen3.5 4B, 2,7 GB, se descarga con permiso en Esc → «La IA y la voz») o la que la persona ya eligió en la app Eclipse (la del PC o «Mi API», con `moonos-ia`). Sin IA, contestan frases escritas a mano.
- Lo que se le pide a Eclipse (ayudar, invitarlo, abrazarlo, bailar…) va con reglas fijas en `frases.gd`: contesta al instante y la IA solo se entera de lo que pasó.
- Hay tres cúpulas unidas por túneles: la de Eclipse, la casa de la persona (`mi_casa.gd`: muebles y colores para elegir) y la plaza (`plaza.gd`: el Súper Cráter, el correo y el tablero de trabajos).
- Los vecinos (`vecino.gd`) tienen su personalidad y su propia charla con la IA. No pueden dar ni quitar monedas: eso lo hacen solo las reglas de `trabajos.gd` y `casa.gd`.
- Las monedas son del juego. No se compran con dinero de verdad ni se deben vender.
- Lo que Eclipse recuerda (nombre o apodo, lo que hicieron juntos y una frase por visita) queda en `recuerdos.json`, en la carpeta de datos del juego. Se ve y se borra en su cuaderno, en el taller. Con «Mi API», esas frases van dentro de la pregunta al servicio elegido.

Eclipse siente lo que le dices (alegre, orgulloso, preocupado, dolido…): se le nota en la cara, en el cuerpo, en el color de su corona y en la voz, y se le va pasando. Los pedidos claros («abrázame», «¿te ayudo?») los hace al instante con reglas fijas; el resto lo entiende la IA.

Controles: W A S D, mouse, espacio para saltar, E para usar y hablar, C para cambiar un mueble, Q para la mochila, Tab para hablarle con la voz, Esc para salir y F11 para pantalla completa. También con mando (para escribir hace falta teclado).

- Abrirla: `godot --path casa-eclipse` (con `-- --hora=21` se ve a otra hora).
- Probarla: `prueba.sh <godot> <carpeta para las fotos> <modo>`; los modos están al principio de `prueba.sh`. Usa un motor de mentira (`prueba-motor.py`). La de «charla» mide tiempos: correrla sola.
- `prueba-ia.py` compara modelos de IA de verdad en GitHub (`casa-eclipse-ia.yml`).
- Armarla: `godot --headless --path casa-eclipse --export-release Linux <archivo>`.
- La voz: `hacer-voz.sh` arma la carpeta `voz`, que va junto al juego. Es un programa suelto con BlueTTS (`voz-motor.py`) y una voz por personaje. Sin esa carpeta se usa la voz de Luna, si está. De dónde sale cada parte: `VOZ-LICENCIAS.md`. La voz de Eclipse es una prueba personal y no está aquí.
- Las actualizaciones: `actualiza.gd` busca `casa.json` y `casa-<version>.pck` en el release `casa-eclipse` y cambia el `.pck` al cerrar el juego. Para sacar una versión basta subir `VERSION`, `NOMBRE` y `NOVEDADES` y llevarlo a main: `casa-eclipse.yml` la arma (`armar.sh`), la prueba y la publica. Prueba: `prueba-actualiza.sh <godot>`.
- En MoonOS: `moonos-casa-eclipse` está en el menú. Descarga el juego la primera vez, comprueba su huella y, si cambia el motor de Godot, lo cambia al cerrar. Prueba: `prueba-lanzador.sh <carpeta de armar.sh>`.

Lo que se aprendió:

- `OS.execute` de Godot pasa los argumentos por la terminal: lo que alguien escribe rompería la orden, o peor, se ejecutaría. Por eso la conversación va por la entrada del programa (`OS.execute_with_pipe`).
- La orden «ciérrate si muere quien te abrió» de Linux vale para el hilo que lo abrió, no para el programa: si ese hilo termina, el motor de IA se apaga. Por eso lo abre siempre un hilo que no termina.
- Comparación de modelos (30 de diciembre de 2026, 4 núcleos sin tarjeta de video, 16 preguntas): Qwen3.5 4B, 15 bien, primera palabra a los 1,7 s y respuesta en 5,9 s; Qwen3 4B, 12 bien y 6,7 s; Gemma 4 E2B, 12 bien y 2,6 s. Los de menos de 2 GB fallan demasiado.
- Una media esfera (`is_hemisphere`) trae tapa: para el techo se usa `Piezas.domo`.
- `Piezas.juntar` une lo que no se mueve: de 1.499 dibujos por cuadro a 222.
- La voz tarda 1,3 s en abrir y medio segundo por frase con 2 núcleos, y usa unos 380 MB de memoria. Se enciende al entrar, para que no la espere nadie.
