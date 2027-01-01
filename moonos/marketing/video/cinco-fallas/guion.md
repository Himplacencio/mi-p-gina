# Guion: las 5 peores fallas de mi sistema operativo

Para YouTube (31 de diciembre de 2026), con la voz del dueño, unos 6 minutos. Los números son para repetir un trozo si se equivoca: no se leen.

**1.**
Hola. Yo hice un sistema operativo. Se llama MoonOS, es un Linux gratis para jugar, y lo han descargado cientos de veces.
Y un día me empiezan a llegar mensajes: «Oye… no prende».
Hoy te cuento las cinco peores fallas que ha tenido, de la más tonta a la más grave. La número uno era un fantasma: a veces estaba… y a veces no.

**2.**
Lo hago con ayuda de inteligencia artificial, no lo voy a esconder. Y aun así, se rompe. Lo hemos armado más de doscientas veces. En 46, algo falló.
Ah, y un juego: en este video hay una luna escondida. Aparece una sola vez. Si la ves, escribe el minuto en los comentarios.
¿Listo? Vamos.

**3.**
Número cinco: las pantallas al revés.
Tengo dos monitores. Le digo al sistema: «pon esta a la izquierda». Y la pone a la derecha.
Le digo: «usa solo la otra». Y me apaga justo la que estaba mirando.
Lo mejor es que el error no era mío: venía del escritorio que usamos, uno de los más conocidos de Linux.
¿Qué hicimos? Nuestro propio menú de pantallas.

**4.**
Número cuatro. Esta duele, porque MoonOS es para jugar.
Estás jugando con el mando, tranquilo. Pasan cinco minutos… y se te bloquea la pantalla.
¿Por qué? Porque para el sistema no había nadie ahí. No tocabas el mouse, no tocabas el teclado… entonces te fuiste.
El sistema para jugar no sabía que estabas jugando.
Ahora hay un programa muy chiquito que solo hace una cosa: avisar que sigues ahí.

**5.**
Número tres: la inteligencia artificial que no entendía nada.
Estoy haciendo un juego donde vive Eclipse, nuestra IA. Y en una prueba le escribimos algo triste: «Mi papá perdió el trabajo».
¿Sabes qué hizo? Se puso a buscar trabajo.
Escuchaba una palabra y salía corriendo, sin entender la frase.
Ahora primero lee todo, y después responde. Más o menos lo que deberíamos hacer nosotros.

**6.**
Quedan dos. Y estas ya no dan risa.
Número dos: no prendía.
La gente instalaba MoonOS, todo salía bien, reiniciaba… y se quedaba pegado en una línea: «Loading Linux».
Imagínate. Confiaste en mí, instalaste mi sistema, y tu computador no arranca.
[Aquí cuenta con sus palabras qué sintió cuando le llegaron esos mensajes.]

**7.**
¿Qué pasaba? Para prender, el computador tiene que leer un archivo. Es el corazón del sistema. Ese archivo estaba completo, pero guardado de una forma que el programa de arranque no sabía leer.
Es como tener la llave correcta… y que no entre en la cerradura.
Lo arreglamos, y desde ahí cambió una regla: cada versión nueva se instala sola, en cuatro computadores virtuales, antes de publicarse. Si uno falla, no sale.
Con eso pensé que ya estaba. Que lo peor había pasado.

**8.**
Y ahí apareció la número uno. El fantasma.
Prendías el computador, y todo perfecto. Lo prendías otra vez, y el escritorio se caía. La barra estirada, los íconos en cualquier parte.
Lo reiniciabas para mirar qué era… y funcionaba.
¿Cómo arreglas algo que desaparece justo cuando lo miras?

**9.**
Hicimos algo un poco loco: prender 22 computadores virtuales y mirarlos todos.
Se cayeron nueve. Nueve de veintidós.
O sea que no era mala suerte. Era casi la mitad.

**10.**
¿Y sabes cuál era el culpable? El nombre de la ventana. Ese texto chiquito de arriba que te dice qué app estás usando.
Te lo explico así: anotas en un papel en qué silla está sentado tu amigo. Vas a buscarlo… y ya no hay silla. Tú te das cuenta y listo. Pero un programa, si va a buscar algo que ya no existe, se cae. Y se llevaba el escritorio entero.
La solución fue botar el papel. Ahora pregunta cada vez: «¿dónde estás?».
Lo probamos de nuevo, esta vez con 32 computadores. ¿Cuántos se cayeron?
Cero.

**11.**
Y todavía quedan cosas por arreglar, seguro. Pero algo me quedó claro: un sistema no se hace bueno porque nunca falla. Se hace bueno porque alguien te avisa, y tú lo arreglas.
Muchas de estas fallas las encontramos gracias a gente que escribió. Así que gracias.

**12.**
Ahora te toca a ti: ¿cuál es la peor falla que te ha hecho tu computador? Cuéntamela, que quiero leerlas. Y si viste la luna, dime el minuto.
MoonOS es gratis, está en moonoslinux punto com.
Nos vemos en la próxima falla.

## De dónde sale cada dato

- Descargas: 681 de `.iso.part1` sumando todas las versiones (31 de diciembre; son descargas, no personas).
- Armados: `moonos-iso.yml` tenía 174 corridas bien y 46 mal ese día.
- Pantallas, mando, «Loading Linux», caída del escritorio (9 de 22 antes, 0 de 32 después): `CLAUDE.md` y `../guion-arranque-arreglado.md`. Las 22 y las 32 son máquinas virtuales.
- «Mi papá perdió el trabajo»: prueba de La casa de Eclipse, 31 de diciembre.
- **Al montar:** esconder una luna una sola vez, porque el guion lo promete.
