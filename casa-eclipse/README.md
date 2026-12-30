# La casa de Eclipse

Un juego corto donde vas a visitar a Eclipse, la IA de MoonOS, a su casa en la Luna. Está hecho en Godot 4.8 y todo se dibuja con código: no hay modelos, fotos ni sonidos de otros.

- Eclipse vive con la hora del PC: duerme, riega, cocina, arregla un robot, lee, pasea y mira la Tierra. Esa rutina son reglas fijas (`DIA` y `LUGARES` en `eclipse.gd`) y no usa IA.
- La IA se usa solo al hablarle. `hablar.py` llama a `moonos-ia`, así que contesta la que la persona ya eligió: la del PC o «Mi API». Sin IA, Eclipse contesta frases escritas a mano y dice cómo activarla.
- Lo que recuerda (nombre o apodo y una frase por visita) queda en `recuerdos.json`, en la carpeta de datos del juego. Se ve y se borra en su cuaderno, en el taller. Con «Mi API», esas frases van dentro de la pregunta al servicio elegido.

Controles: W A S D, mouse, espacio para saltar, E para usar y hablar, Esc para salir y F11 para pantalla completa. También con mando (para escribir hace falta teclado).

- Abrirla: `godot --path casa-eclipse` (con `-- --hora=21` se ve a otra hora).
- Probarla: `prueba.sh <godot> <carpeta para las fotos> fotos|vida|charla|camina`.
- Armarla: `godot --headless --path casa-eclipse --export-release Linux <archivo>`.

Lo que se aprendió:

- `OS.execute` de Godot pasa los argumentos por la terminal: lo que alguien escribe rompería la orden, o peor, se ejecutaría. Por eso la conversación va en un archivo.
- Una media esfera (`is_hemisphere`) trae tapa: para el techo se usa `Piezas.domo`.
- `Piezas.juntar` une lo que no se mueve: de 1.499 dibujos por cuadro a 222.
