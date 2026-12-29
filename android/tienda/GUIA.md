# Subir MoonOS a la Play Store, paso a paso

Google pide que quien abre la cuenta tenga 18 años o más y use sus propios datos: queda como responsable de lo que se publique.
Las contraseñas, el documento y la tarjeta se escriben solo en la página de Google: nunca en un chat ni en este repositorio.

## 1. Abrir la cuenta

1. Entra a <https://play.google.com/console/signup> con su cuenta de Google y elige **Cuenta personal**.
2. **Nombre de desarrollador:** `MoonOS`. Es el que se ve grande en la tienda. El nombre legal y el país también se muestran.
3. **Correo de contacto para el público:** uno hecho solo para MoonOS, porque queda a la vista.
4. Pagar los US$25 (una sola vez, sin tarjetas prepago).
5. Verificar la identidad cuando Google lo pida. Puede tardar unos días.
6. En la página de inicio de Play Console, hacer **Verificar que tienes acceso a un celular Android**: se escanea un código y se abre
   la app Play Console en el celular (Android 10 o más nuevo, sin root).

## 2. Crear la app

**Todas las apps → Crear app**

| Pregunta | Respuesta |
|---|---|
| Nombre | `MoonOS Launcher` |
| Idioma predeterminado | Español (Latinoamérica) |
| App o juego | App |
| Gratis o de pago | Gratis (después no se puede cambiar a de pago) |

## 3. Contenido de la app

| Sección | Respuesta |
|---|---|
| Política de privacidad | `https://moonoslinux.com/privacidad/` |
| Anuncios | No contiene anuncios |
| Acceso a la app | Todo se puede usar sin cuenta ni acceso especial |
| Clasificación del contenido | Categoría «Todos los demás tipos de app». Todo que **no** |
| Público objetivo | 13 a 15, 16 a 17, y 18 o más |
| ¿Puede atraer a niños sin querer? | No |
| Seguridad de los datos | **No** recopila ni comparte datos |
| App de gobierno, finanzas, salud, noticias | No, ninguna |
| ID de publicidad | No lo usa |

## 4. La ficha

Los textos están en `ficha.txt` (se arma con `python3 android/tienda/ficha.py`).

- **Categoría:** Personalización.
- **Ícono:** `icono-512.png`. **Gráfico de funciones:** `portada-1024x500.jpg`. **Capturas de teléfono:** `captura-1.jpg` a `captura-6.jpg`.

## 5. Subir la app a la prueba cerrada

1. **Prueba y publica → Pruebas → Prueba cerrada → Crear versión.**
2. La firma: dejar la que propone Google («clave generada por Google»). Así no se puede perder.
3. Subir `MoonOS-Play-0.1.12.aab` y pegar las notas de la versión.
4. **Países:** todos, o los que se quieran.
5. **Verificadores:** una lista con el correo de Google de cada persona, o un Grupo de Google. Conviene invitar a 15 o 20: hacen falta **12 a la
   vez, sin salirse, durante 14 días seguidos**.
6. Mandar a revisión. Cuando esté aprobada, copiar el **enlace para participar** y pasárselo a quienes van a probar.

Quien ya tenga MoonOS bajada de la página tiene que desinstalarla antes: la firma es otra. Pierde sus ajustes de MoonOS, nada más.

Mensaje para el Discord:

> Necesitamos 12 personas con Android para poder publicar MoonOS en la Play Store. Hay que entrar al enlace, aceptar la prueba, instalar la app
> y dejarla instalada 14 días. Los correos no se publican: mándamelo por mensaje directo.

Los correos de la gente no se guardan en el repositorio ni se ponen en un canal público.

## 6. Pedir la publicación

A los 14 días aparece **Solicitar acceso a producción**. Google pregunta cómo fue la prueba: hay que contestar con lo que pasó de verdad
(cuántas personas la usaron, qué fallas contaron y qué se arregló). Por eso conviene ir anotándolo. La respuesta suele tardar hasta 7 días.

## Para cada versión nueva

1. Subir `versionCode` y `versionName` en `android/AndroidManifest.xml`.
2. `export BUNDLETOOL="$(bash android/herramientas/bundletool.sh /tmp/bundletool)"`
3. `EDICION=tienda ANDROID_HOME=… LLAVE=… CLAVE=… bash android/construir.sh MoonOS-Play-<versión>.aab`

La de la tienda es la edición básica sin «Buscar actualización» (en la Play Store actualiza Google) y sin nombrar otras marcas.
La edición completa **no** va: usa accesibilidad para cambiar el panel y la barra, y Google reserva ese permiso para otras cosas.
Google sube cada año la versión de Android a la que hay que apuntar (`targetSdkVersion`): desde agosto de 2026 es Android 16 (36).
