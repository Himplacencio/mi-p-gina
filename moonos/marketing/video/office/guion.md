# Guion: metí Word en Linux

Para YouTube (enero de 2027), con la voz del dueño, unos 5 minutos. Cuenta la app «Oficina» (`oficina/`).

Mira bien esta pantalla.
Esto es Word. El de verdad, el de Microsoft. Y esto de atrás… es Linux.
Microsoft nunca ha hecho un Word para Linux. No existe. No se puede descargar.
Entonces, ¿qué está haciendo ahí?
Hola. Hoy te cuento cómo lo metí. Y te aviso: hay algo escondido en esta pantalla. Está ahí desde el primer segundo. A ver si lo descubres antes de que te lo diga.

Todo partió con una pregunta que me hacen siempre: «Me quiero cambiar a Linux, pero ¿y el Word?».
Y la respuesta de siempre es: «usa otro programa que se parece».
Y sí, hay buenos, y gratis. Pero si en el colegio o en el trabajo te piden Word… quieres Word.
Así que dije: ya. Lo voy a hacer.

Primer camino: engañar a Word.
En Linux hay una herramienta que se llama Wine. Hace de traductor: el programa habla en Windows, y ella se lo traduce a Linux. Con muchos juegos funciona increíble.
¿Con el Office de ahora? Suele fallar. O no se instala, o se cae.
Word no quería un traductor. Quería un Windows de verdad.
Y ahí se me ocurrió.
¿Y si se lo doy?

¿Ya lo descubriste? Lo que está escondido en la pantalla es… un Windows. Completo.
Está encendido ahora mismo, dentro de Linux. Como un computador adentro de otro computador.
Pero no lo ves, porque le pedí una sola cosa: que no me muestre su escritorio. Que me mande solo la ventana de Word.
Es como un restaurante. Tú estás en tu mesa, en Linux. La cocina es Windows. Nunca entras a la cocina. Solo te llega el plato.

Suena fácil. No lo fue.
Probé Word. Abrió. Yo feliz.
Abrí Excel… y Excel le robó las ventanas a Word.
Había que enseñarles a compartir. Así que ahora hay un programa chiquitito viviendo dentro de ese Windows. Su único trabajo es recibir pedidos: «abre Word», «abre este archivo», y avisar cuando ya no queda nadie.

Y después vino lo más raro de todo.
Una de las pruebas fallaba, y no entendía por qué. Me puse a leer los mensajes de error, y encontré esto.
Antes de abrir Word, mi computador le estaba preguntando a un servidor de una universidad de Estados Unidos, el MIT, si conocía a un usuario llamado «moonos».
¿Por qué? Porque una pieza de Linux trae esa dirección puesta de fábrica, como ejemplo. Y nadie la había cambiado.
El MIT contestó, muy educado, que no me conocía.
Le saqué esa pregunta. Y funcionó.

Resultado: Word, Excel y PowerPoint, los tres abiertos al mismo tiempo, cada uno en su ventana.
Con el Windows escondido ya encendido, Word demoró entre seis y diecinueve segundos en mis pruebas. Los otros dos, unos tres.
Excel abrió un archivo que estaba guardado en mi carpeta de Linux.
Y cuando cierro la última ventana, todo se apaga solo.
[CUENTA CÓMO TE FUE EN TU PC: SI PUDISTE INICIAR SESIÓN Y ESCRIBIR]

Ahora la parte que otros videos no te dicen.
Uno: no es gratis. Necesitas tu propia cuenta de Microsoft 365 y una licencia de Windows. Aquí no hay nada pirata.
Dos: es pesado. Pide ocho gigas de memoria, mejor dieciséis, y unos cuarenta y cinco gigas de disco. Llevas un Windows entero en la mochila.
Y tres: no lo inventé de cero. Hay gente que lleva años haciendo las piezas, y las regala. Y otros proyectos ya hacen algo parecido. Yo las junté, con ayuda de inteligencia artificial, para que sea apretar un botón.

Entonces, ¿te conviene? Si haces un trabajo de vez en cuando, no. Usa Word en el navegador, que es gratis, o un programa libre.
Pero si Word era lo único que te tenía amarrado a Windows… ya no tienes excusa.

Todavía no está en MoonOS. Lo estoy probando, porque no quiero entregarte algo que se rompa a la mitad de tu tarea.
Si quieres que lo saque, escribe «Office» en los comentarios. Si son muchos, me apuro.
Y dime: ¿qué otro programa no te deja irte de Windows? Uno solo. El más pedido, lo intento en el próximo video.
MoonOS es gratis, en moonoslinux punto com.
Nos vemos.

## De dónde sale cada dato

- Word en 19, 6 y 17 s según la corrida, Excel y PowerPoint en 2 a 4 s, los tres a la vez, archivo de la carpeta personal y cierre solo: `moonos-oficina.yml`, corridas 53209429816, 53213249517 y 53217545925 (máquinas virtuales en la nube). Solo se vio hasta la pantalla de inicio de sesión: **no decir que se puede escribir un documento hasta que el dueño lo pruebe**.
- El servidor del MIT: FreeRDP con Kerberos usaba `ATHENA.MIT.EDU`, que viene en la configuración de ejemplo (registro: «Client 'moonos@ATHENA.MIT.EDU' not found»).
- No hay Office para Linux y el actual suele fallar con Wine: [Office Watch](https://office-watch.com/2026/microsoft-office-linux/). Proyectos parecidos: WinApps y WinBoat ([The Register](https://www.theregister.com/2026/02/14/winapps_and_winboat/)). Piezas: FreeRDP, Podman y dockur/windows.
- **Al montar:** que se vea que es una prueba y que no es una app oficial de Microsoft; no mostrar correos, claves ni la cuenta. Su canción al final.
