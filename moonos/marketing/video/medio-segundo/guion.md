# Guion: medio segundo salvó a medio internet

Para YouTube (2 de enero de 2027), con la voz del dueño, unos 5 a 6 minutos. Cuenta la puerta trasera de XZ (2024) y responde «¿Linux tiene virus?». Los números son para repetir un trozo si se equivoca: no se leen.

**1.**
Hola. ¿Te ha pasado que tu computador se demora un poquito más de lo normal? Medio segundo. Nada.
Tú lo dejas pasar. Yo lo dejo pasar. Cualquiera lo deja pasar.
Bueno, en 2024 hubo una persona que no lo dejó pasar.
Y gracias a eso descubrió una trampa que llevaba más de dos años armándose, y que pudo abrirle la puerta a computadores de todo el mundo.
Esta historia es real. Y parece una película.

**2.**
Imagínate un edificio gigante. Miles de departamentos. Y abajo, en el sótano, una tuerca chiquita que sostiene una parte de todo.
Nadie sabe que existe. Nadie la mira. Y la cuida una sola persona, gratis, en su tiempo libre.
Esa tuerca existe. Se llama XZ. Es un programa para comprimir archivos, y viene en casi todos los Linux.
Y Linux está en los servidores, en los bancos, en las páginas que abres todos los días.
Ahora piensa como un ladrón. ¿Por dónde entrarías? ¿Por la puerta principal, con guardias? ¿O por la tuerca del sótano?

**3.**
Año 2021. Aparece alguien en internet. Se hace llamar Jia Tan.
Y no llega rompiendo nada. Llega… ayudando.
Arregla un detalle. Después otro. Es amable, es constante, trabaja bien.
Y así pasan los meses.

**4.**
Mientras tanto, el hombre que cuidaba XZ estaba cansado, y no estaba pasando por un buen momento.
Y justo ahí empiezan a aparecer otras cuentas a presionarlo. «Este proyecto está abandonado». «Pásaselo a otro».
Él contesta algo muy humano: que esto es un pasatiempo, y que nadie le paga.
¿Y quién estaba ahí, listo para ayudar? Jia Tan.
Hoy los investigadores creen que varias de esas cuentas eran falsas. O sea, lo apuraron… para que le entregara las llaves.
Y se las entregó.

**5.**
Febrero de 2024. Después de más de dos años portándose bien, Jia Tan hace su jugada.
Mete un código malicioso dentro de XZ. Y lo esconde donde nadie mira: en unos archivos de prueba que parecían basura.
¿Qué hacía? Dejaba una puerta secreta. Y solo una persona tenía la llave.
Con eso podía entrar a los servidores afectados, desde cualquier parte, sin contraseña.
Y la versión con la trampa ya venía en camino. Estaba en las versiones de prueba de varios Linux muy conocidos. Faltaba poco para que llegara a todos los demás.

**6.**
Y aquí entra nuestro héroe. No era policía. No era hacker. Él mismo escribió que no es investigador de seguridad.
Se llama Andres Freund, y es programador. Estaba midiendo la velocidad de otra cosa.
Y nota algo raro. Conectarse a su computador se demoraba tres décimas de segundo. Ahora se demoraba ocho.
Medio segundo.

**7.**
Tú y yo habríamos dicho: «debe ser el internet».
Él dijo: «¿por qué?».
Y empezó a tirar del hilo. Revisó un programa, después otro, después otro. Hasta que llegó al sótano. A la tuerca.
Y ahí estaba la puerta secreta.
El 29 de marzo de 2024 lo publicó para que lo viera todo el mundo. En cuestión de horas, empezaron a quitar esa versión.
Más de dos años de plan, y se cayó por medio segundo.

**8.**
¿Y quién era Jia Tan?
No se sabe. Hasta hoy.
No se sabe si era una persona o un grupo. Hay sospechas, hay teorías, pero ninguna prueba definitiva.
Dejó de escribir… y desapareció.

**9.**
Entonces, la pregunta que siempre me hacen: «¿Linux tiene virus?».
Sí, puede tener. El que te diga que es imposible, te está mintiendo.
Hay muchos menos que en Windows para el computador de tu casa. Pero cero, no.
Entonces, ¿qué lo hace distinto? Que se puede mirar.
En el video anterior te hablé de una cocina con un vidrio, ¿te acuerdas? Bueno, esto fue alguien mirando por el vidrio. Y vio algo raro en la sopa.
Si ese código hubiera estado cerrado, Andres no habría podido buscar. Solo habría tenido un computador un poquito más lento.

**10.**
Y ojo, tampoco es para quedarse tranquilo. Esto casi funciona. Y casi funciona porque medio mundo dependía de una persona sola y cansada.
Yo también hago algo gratis, y lo pienso harto. [Aquí di con tus palabras qué sentiste al conocer esta historia.]

**11.**
¿Y tú qué puedes hacer? Tres cosas simples.
Uno: actualiza. Cuando se supo esto, la solución fue una actualización.
Dos: no instales cualquier cosa de cualquier página.
Y tres: nunca pegues en la terminal algo que no entiendes, aunque te lo diga alguien muy amable.
Porque Jia Tan también era muy amable.

**12.**
Así que la próxima vez que algo se demore medio segundo más… a lo mejor no es nada.
O a lo mejor eres tú el que salva a medio internet.
Ahora cuéntame: ¿cuál es la cosa más rara que te ha hecho tu computador? Esa que nunca supiste explicar. Escríbela, y si hay una buena, la investigo en un video.
Soy Himplacencio. Nos vemos.

## De dónde sale cada dato

- Descubrimiento, tiempos (0,299 s antes y 0,807 s después) y «no soy investigador de seguridad»: [correo de Andres Freund](https://www.openwall.com/lists/oss-security/2024/03/29/4), 29 de marzo de 2024.
- Fechas de Jia Tan (primer parche el 29 de octubre de 2021; la trampa, entre el 23 de febrero y el 9 de marzo de 2024), las presiones y «un pasatiempo sin pago»: [cronología de Russ Cox](https://research.swtch.com/xz-timeline).
- Cuentas probablemente falsas, identidad sin confirmar y alcance: [Wikipedia](https://en.wikipedia.org/wiki/XZ_Utils_backdoor). Una sospecha apunta a un grupo ruso, sin pruebas: **no nombrarlo** en el video.
- Llegó a versiones de desarrollo de Debian, Fedora y Ubuntu, no a las estables. Arch distribuyó el paquete, pero el código malicioso no quedó en sus programas ([aviso](https://archlinux.org/news/the-xz-package-has-been-backdoored/)). MoonOS no existía.
- El mantenedor contó que tenía problemas de salud mental: el video dice solo «no estaba pasando por un buen momento». No dibujarlo ni burlarse.
- **Al montar:** la despedida lleva su canción de siempre. No mostrar fotos de las personas: dibujos sin rostro para Jia Tan.
