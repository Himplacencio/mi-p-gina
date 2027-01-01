# Guion: el día que los computadores van a creer que es 1901

Para YouTube (enero de 2027), con la voz del dueño, unos 5 a 6 minutos. El problema del año 2038. Los números son para repetir un trozo si se equivoca: no se leen.

**1.**
19 de enero de 2038. Las cero horas, catorce minutos y siete segundos, hora de Chile.
Un segundo después, hay computadores que van a creer que es 1901.
No es una teoría. No es una profecía. Es matemática. Sabemos el día, la hora y el segundo exacto.
Hola. Hoy te voy a mostrar la bomba de tiempo que los programadores escondieron, sin querer, dentro de millones de aparatos. Y por qué un error igualito ya hizo explotar un cohete.

**2.**
Primero, una pregunta. ¿Cómo sabe tu computador qué hora es?
Uno piensa que guarda un calendario. Año, mes, día. Pero en Linux, no. Guarda un solo número.
Cuenta segundos. Uno, dos, tres, cuatro… desde el primero de enero de 1970.
Ahora mismo, mientras escuchas esto, ese número va por los mil setecientos noventa y ocho millones. Y no para nunca.
Cuando ves «son las tres de la tarde», tu computador hizo una división.

**3.**
¿Y cuál es el problema? Que ese número hay que guardarlo en una caja.
Y las cajas tienen tamaño.
Piensa en el cuentakilómetros de un auto antiguo. Tiene seis ruedas con números. Cuando llega a 999.999… ¿qué pasa con el siguiente kilómetro?
Vuelve a cero. El auto no es nuevo. Pero él cree que sí.

**4.**
En los años setenta, usaron una caja de 32 espacios. Ceros y unos. 32 bits.
El número más grande que cabe ahí es dos mil ciento cuarenta y siete millones, y algo.
En esa época parecía infinito. Alcanzaba para casi setenta años.
¿Quién iba a estar usando el mismo programa setenta años después?
Spoiler: nosotros.

**5.**
Entonces, llega el segundo fatal. La caja está llena. Todos los espacios en uno. Y el reloj dice: súmale uno más.
No cabe.
Pero aquí viene lo más loco. No vuelve a cero, como el auto.
El primer espacio de la caja no es para contar: es para el signo. Más o menos. Y al llenarse, se da vuelta.
El número más grande de todos se convierte, en un segundo, en el más negativo de todos.
Y un computador que lee segundos negativos, cuenta hacia atrás desde 1970.
Resultado: 13 de diciembre de 1901.

**6.**
«Ya, pero ¿y qué? Se equivoca de fecha, lo arreglo y listo.»
Piensa en todo lo que depende de la hora. Una página segura revisa la fecha para saber si confiar. Una alarma. Un respaldo. Un semáforo. Un pago.
Si para ese aparato es 1901, tu tarjeta todavía no existe. Y tú tampoco.

**7.**
Y si crees que un número que no cabe no puede hacer tanto daño… vamos a 1996.
Despega un cohete nuevo, el Ariane 5. Años de trabajo. Cientos de millones de dólares.
Adentro, un programa toma un número grande y trata de meterlo en una caja chica. De 16 bits.
No cupo.
El computador de guía se cayó, el cohete se desvió, y unos cuarenta segundos después del despegue, explotó.
¿Y lo peor? Ese pedazo de código venía del cohete anterior. Ahí siempre había funcionado.

**8.**
Otra. En 2015 descubrieron que un avión moderno, el Boeing 787, tenía un contador igual. Si lo dejabas prendido 248 días seguidos, podía quedarse sin electricidad.
¿La solución, mientras lo arreglaban? La más antigua de la informática.
Apagarlo y volverlo a prender.

**9.**
Entonces, ¿estamos perdidos? No. Y esta es la parte que más me gusta.
La solución es una caja más grande. De 64 espacios.
Uno diría: «ah, el doble. Entonces alcanza para el doble de años». No.
Cada espacio que agregas, duplica. Con 64 bits, el reloj aguanta 292 mil millones de años.
Eso es unas veinte veces la edad del universo. Digamos que estamos cubiertos.
Tu computador, si es más o menos nuevo, ya es de 64 bits. Y Linux lleva años cambiando sus relojes, pieza por pieza. MoonOS también es de 64.

**10.**
¿Y quién no está cubierto? Los que nadie mira.
Una máquina en una fábrica. Un aparato en un hospital. El router viejo, lleno de polvo. Cosas que se instalaron una vez, y nadie volvió a tocar.
Quedan unos once años. Suena a mucho. En los setenta también sonaba a mucho.

**11.**
En el año 2000 pasó algo parecido, ¿te acuerdas? Todo el mundo decía que se iba a acabar el mundo. Y no pasó casi nada.
Mucha gente cree que era mentira. Y no. No pasó nada, porque miles de programadores trabajaron años para que no pasara nada.
Es el trabajo más ingrato que existe: si lo haces bien, nadie se entera.
[Aquí di con tus palabras si te ha pasado algo así con MoonOS.]

**12.**
Así que anótalo: 19 de enero de 2038.
Si ese día todo funciona, acuérdate de este video. Hubo alguien, en algún lugar, que agrandó una caja.
Ahora dime: ¿cuál es el aparato más viejo que todavía funciona en tu casa? Escríbelo. Porque a lo mejor… tiene fecha de vencimiento.
Soy Himplacencio. Nos vemos en 1901.

## De dónde sale cada dato

- Calculado: 2^31 − 1 = 2.147.483.647 s desde 1970 → 19 de enero de 2038, 03:14:07 UTC (00:14:07 en Chile); un segundo después, con signo, 13 de diciembre de 1901, 20:45:52 UTC. El 2 de enero de 2027 van 1.798.848.000 s. Con 64 bits, 292 mil millones de años (el universo tiene unos 13,8).
- Aparatos de 32 bits que seguirán en uso: [LWN](https://lwn.net/Articles/643234/). El cambio en Linux: [opensource.com](https://opensource.com/article/19/1/year2038-problem-linux-kernel); en Debian: [The Register](https://www.theregister.com/2025/07/25/y2k38_bug_debian/).
- Ariane 5, 4 de junio de 1996: [informe de la comisión](https://www-users.cse.umn.edu/~arnold/disasters/ariane5rep.html) (un número de 64 bits con decimales que no cabía en uno de 16 con signo; el programa venía del Ariane 4).
- Boeing 787: directiva de la FAA de 2015 (248 días; es lo que demora 2^31 en centésimas de segundo). **Revisarla antes de montar.**
- «El primer espacio es para el signo» es una simplificación, por eso dice «más o menos».
- Semáforo, hospital y fábrica son ejemplos: no decir que un aparato concreto va a fallar.
- **Al montar:** contador de segundos de verdad en pantalla desde el segundo cero. La despedida lleva su canción.
