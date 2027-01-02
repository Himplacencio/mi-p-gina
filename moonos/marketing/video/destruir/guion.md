# Guion: destruí mi propio sistema operativo

Para YouTube (2 de enero de 2027), con la voz del dueño, unos 5 minutos. Todo lo que se cuenta pasó de verdad en `destruir.py` (corrida 53222074028).

Le quedan cinco minutos de vida.
Este es MoonOS. Lo hice yo, y me tomó meses. Y hoy lo voy a destruir con mis propias manos.
Hola. Pero para que duela, puse algo adentro: una foto. Una sola. Sin copia en ningún otro lado.
Son tres golpes, cada uno peor que el anterior. El último borra todo.
Al final van a quedar dos respuestas: si el sistema revive… y si la foto sigue ahí.
Apuesta ahora. Escribe en los comentarios: «vive» o «muere». Sin adelantar el video, que te conozco.

Ah, y una regla: esto lo hago en un computador virtual, uno de mentira dentro de otro. No lo hagas en el tuyo. No hay papelera. No hay «¿está seguro?».

Golpe uno. Le apago la cara.
La barra, el reloj, los íconos de abajo: todo eso es un solo programa. Lo voy a cerrar a la fuerza.
Tres. Dos. Uno.
Desapareció todo. Mira, no queda nada.
Y… espera. ¿Qué?
Volvió. Solo. En un par de segundos. Ni me preguntó.
Sistema, uno. Yo, cero. Ok. Se acabaron los golpes suaves.

Golpe dos. Los cimientos.
Hay una carpeta con las piezas que usan todos los programas. Es como sacarle los cimientos a un edificio… con la gente adentro.
Son más de cuatro gigas. ¿Cuánto crees que demora en borrarse?
Enter.
Dos segundos.
Y mira. Mira la pantalla.
No pasó nada.
¿Ves? Sigue ahí, bonito, tranquilo. Pero ya está muerto. Solo que todavía no le avisan. Lo que estaba abierto sigue en la memoria, como un fantasma que no sabe que es un fantasma.
Así que lo reinicio.
Pantalla negra. Espero. Un minuto. Nada.
Ahora sí le avisaron.

Aquí termina casi cualquier historia. Sacas el pendrive, y a empezar de nuevo.
Pero MoonOS guarda un secreto. Antes de cada actualización se saca una foto a sí mismo. Al sistema entero. Y antes del golpe, le saqué una.
Está escondida en el menú de encendido. Dice: «volver atrás». Bueno, dice «volver atr, signo de pregunta, s». Sí, es un error mío. Ya lo anoté.
La elijo. Enter.
Y ahí está. Vivo. Como si no hubiera pasado nada.
Reparar el sistema completo demoró menos de un segundo.
Y la foto, intacta.
Sistema, dos. Yo, cero.

Golpe tres. Y aquí dejé de reírme.
Hay una orden en Linux que es una leyenda. Cabe en una línea. Significa: borra todo, desde la raíz, sin preguntar. No la voy a decir completa.
La escribí. ¿Y sabes qué me contestó? «Es peligroso». Se negó. El sistema se defendió solo.
Para que funcione, tienes que agregarle una frase que significa: «sí, destruye también la raíz».
La agregué.
Y me quedé con el dedo en el Enter.
[DI CON TUS PALABRAS QUÉ PENSASTE EN ESE MOMENTO]
Enter.

Mira abajo. Los íconos.
Uno por uno, se convirtieron en signos de pregunta. El sistema va a buscar el dibujo de cada programa… y ya no está. Es como alguien que empieza a olvidar los nombres.
Veinte segundos. Eso demoró en borrarse todo lo que hice en meses.
Lo reinicio.
Y ya no es una pantalla negra. Es un mensaje: «modo rescate».
Ni siquiera encuentra el programa que lo enciende. Ya no hay menú. No hay «volver atrás». No hay nada.
Ahora sí lo maté.

O eso creí.
Último intento. Enciendo con un USB, miro el disco por dentro, y busco entre las cenizas.
Carpetas vacías. Vacías. Vacías.
Y en un rincón… una carpeta completa. Entera. Más de cuatro mil setecientas piezas, todas en su lugar.
La foto que el sistema se había sacado a sí mismo.
¿Por qué no se borró? Porque está hecha de solo lectura. Ni la orden más peligrosa de Linux la pudo tocar.
La copio de vuelta. Saco el USB. Lo enciendo.
Y revivió.
Lo primero que hizo fue mostrarme las novedades. Como si despertara de una siesta.

Gané. O bueno, perdí. Ya no sé.
Pero falta una cosa. ¿Te acuerdas de la foto?
Abro la carpeta.
No está.

Y por eso hice este video.
Yo protegí el sistema. Le puse copias, un menú, un rescate. Lo que no protegí fue lo único que no se puede volver a hacer.
Un sistema se instala de nuevo en media hora. Una foto de alguien que ya no está, no.
Y que tu computador tenga copias de sí mismo no significa que tenga copias de lo tuyo.

Así que te pido un solo favor. Cuando termine el video, agarra lo que más te dolería perder, y ponlo en otro lado. Un pendrive, un disco, la nube. Hoy. No mañana. Hoy.

¿Ganaste la apuesta? Dime la verdad.
Y elige tú el próximo: ¿qué destruyo? La idea más loca, la hago.
MoonOS es gratis, en moonoslinux punto com. El tuyo viene entero. Lo prometo.
Nos vemos.

## De dónde sale cada dato

- Golpe 1: `pkill -9 plasmashell`; la barra faltó en 2 de 16 fotos (una cada 0,7 s aprox.) y volvió.
- Golpe 2: `/usr/lib`, 4,2 GB y 4.726 entradas, 2 s. Encender normal: nada en 90 s. Desde el menú arrancó la copia 1, `moonos-copias restaurar` demoró 0,1 s y la foto seguía.
- Golpe 3: `rm` se negó («it is dangerous to operate recursively on '/'»); con la otra opción, 20 s. Al encender: «grub rescue». Desde el USB, `@snapshots/1` estaba completa; copiada de vuelta, el sistema quedó «running» y abrió Novedades. `/home/prueba` quedó sin la foto.
- El rescate con USB se hizo a mano: MoonOS no lo hace solo. No prometer que siempre se puede.
- **Al montar:** repetir la prueba grabando la pantalla y con una foto de verdad (era un archivo de texto); no mostrar la orden completa. Su canción al final.
