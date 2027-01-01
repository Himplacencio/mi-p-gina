# Video «Si Linux es gratis, ¿dónde está la trampa?»

Horizontal (1920×1080, 60 cuadros por segundo), con la voz real del dueño. **La voz y el video terminado no van en el repositorio.**

- `guion.md`: lo que se escribió y de dónde sale cada dato. La parte «por qué lo hago» la improvisó el dueño.
- La voz se corta con `../cinco-fallas/cortar.py`, se empareja frase por frase con `parejo.py` (el dueño notó que bajaba al inicio) y se termina con `../cinco-fallas/voz.sh`.
- `video.html` (escenas), `cosas.js` (auto, personas, ratonera) y los dibujos de `../cinco-fallas/dibujos.js`. El material es el mismo de ese video (`preparar.sh`).
- Dibujar: `HTML=video.html PARTE=k/16 node ../cinco-fallas/hacer.js video <material> <salida.mp4>`. Miniaturas: `HTML=miniatura.html node ../cinco-fallas/hacer.js fotos <material> <carpeta> 1,2`.
- `sonido.py`: música y golpes propios. Montaje: `VOZ=329 ../cinco-fallas/montar.sh …`.
- `subtitulos.txt`: se pasan a `.srt` para YouTube.
- El helicóptero y la consola son dibujos, y el video lo dice. No se usan logos de otras empresas.
- La despedida lleva los primeros 30 segundos de la canción que eligió el dueño (de otra persona: **no va en el repositorio**). Es lo que quiere en todos sus videos largos: no olvidarla.
