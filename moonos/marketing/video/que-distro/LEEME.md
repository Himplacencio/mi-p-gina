# Video «¿Te sirve MoonOS, o necesitas otra distro?»

Horizontal (1920×1080), con la voz real del dueño. **La voz no va en el repositorio**, ni el video terminado.

1. `guion.md`: lo que se grabó.
2. `grabar.py` (workflow `moonos-video-que-distro.yml`): graba escenas de MoonOS y PlanckOS en máquinas virtuales y las deja como archivo de la corrida.
3. `preparar.sh <escenas> <cuadros>`: saca los cuadros de cada escena.
4. `video.js` y `video.html`: dibujan el video. Los tiempos son los de la voz ya cortada: si cambia un corte, hay que correrlos.
5. `montar.sh <imagen> <voz> <salida>`: junta la imagen, la voz y la música (`musica.py`, propia).

Los nombres de las otras distros van solo como texto, sin sus logos. Lo de ProtonDB es un dibujo y el video lo dice. La memoria de PlanckOS va siempre con «medido en una máquina virtual».
