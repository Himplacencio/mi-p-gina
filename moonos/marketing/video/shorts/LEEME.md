# Shorts de Himplacencio

Verticales, con la voz de verdad del dueño sacada del video largo (`../que-distro/`) y subtítulos que marcan cada palabra. Azul noche, plata y dorado, como el logo.

- `base.js`: lo común (fondo, monitor, subtítulos). Cada Short tiene su hoja `N-….html` con `pinta(t)` y su texto corregido.
- `HOJA=1-te-sirve.html node hacer.js …` dibuja y `montar.sh` junta la voz y la música propia.
- El material (`voz.wav`, `w.json` con el momento de cada palabra y las grabaciones en `c/`) queda fuera del repositorio: **la voz del dueño no se sube**. `w.json` sale de Whisper en la misma máquina.
- Plan: 1 «¿Te sirve MoonOS?», 2 «¿Qué Linux elegir?» y 3 «¿PC antiguo?» (hechos). Falta el 4 «Esto lo hace MoonOS».
- En el 3, «Menos de 500 MB» va siempre con «Medido en una máquina virtual» debajo.
