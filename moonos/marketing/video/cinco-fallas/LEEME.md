# Video «Las 5 peores fallas de mi sistema operativo»

Horizontal (1920×1080, 60 cuadros por segundo), con la voz real del dueño. **La voz y el video terminado no van en el repositorio.**

1. `guion.md`: lo que se grabó y de dónde sale cada dato.
2. `cortar.py` y `voz.sh`: sacan los errores y los silencios largos y emparejan la voz. Los cortes van como datos: son de cada grabación.
3. `preparar.sh <escenas> <capturas de la casa> <material>`: junta las capturas reales y los cuadros de las escenas grabadas.
4. `video.html` y `dibujos.js`: las escenas. Los tiempos son los de la voz ya cortada: si cambia un corte, hay que correrlos.
5. `hacer.js`: fotos sueltas para revisar (`fotos`) o el video por partes (`PARTE=k/12 … video`).
6. `sonido.py`: la música y los golpes de sonido, propios. `montar.sh` lo junta todo; la canción de despedida que elija el dueño es opcional y **no va en el repositorio**.
7. `miniaturas/`: `node hacer.js 1-se-rompio 2-no-prende` (la primera usa `p.png`, que es `ventana.png` del material).
8. `subtitulos.txt`: los subtítulos con sus tiempos (se pasan a `.srt` para YouTube).

- **La luna dorada sale una sola vez**, en la escena de los 32 computadores. No dibujar otra luna dorada: el logo de MoonOS no cuenta y el video lo dice.
- La pantalla con «Loading Linux» es una captura real de esa falla (`marketing/arranque-arreglado`). El escritorio roto es un dibujo hecho con piezas de una captura, y el video lo dice.
- El juego de carreras está dibujado aquí: no es de nadie.
