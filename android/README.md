# MoonOS para Android

Una pantalla de inicio (launcher) que deja el celular con el aspecto y los movimientos de MoonOS: el día gigante, la isla,
el dock que crece bajo el dedo, el carrusel de fondos, el centro de control y la cuenta regresiva a 2027.

- **Android 8 o más nuevo.** Pesa unos 2,6 MB.
- **Sin permiso de internet, sin anuncios y sin cuenta:** nada de lo que haces en el celular sale de él.
- No reemplaza a Android ni borra nada: es una app. Se quita como cualquier otra y vuelve la pantalla de antes.

## Las ediciones

- **Básica** (`ediciones/basica`): la de la página. No pide ningún permiso especial. Dentro de las demás apps siguen la barra y el
  panel de Android.
- **Completa** (`ediciones/completa`): además pone el panel propio (controles, música y avisos) y la barra de MoonOS en todas las apps.
  - Usa un servicio de accesibilidad (`Sistema`), que es la única forma que da Android de poner algo encima de la barra. Está hecho
    para no poder leer la pantalla (`canRetrieveWindowContent` en falso): solo sabe qué ventana se abrió.
  - `Avisos` lee las notificaciones para mostrarlas; quedan en la memoria y no se guardan. La app no tiene internet.
  - Apunta a Android 9 (`targetSdkVersion` 28): desde Android 10, solo así una app puede prender y apagar el Wi-Fi y el Bluetooth.
  - **Va aparte porque Google Play Protect no deja instalar desde el navegador las apps que piden esos permisos.** Si fuera la única,
    casi nadie podría instalarla. Es la misma app y la misma firma: una se instala encima de la otra.

- **Tienda** (`EDICION=tienda`): la básica para la Play Store, sin «Buscar actualización». Cómo se sube está en `tienda/GUIA.md`.

## Lo que una app no puede cambiar

Lo de adentro de cada app, la pantalla de apps recientes, la de bloqueo, el arranque y los ajustes son de Android. En algunas marcas,
el celular también impone su propia animación al abrir y cerrar apps.

## Compilar

`ANDROID_HOME=… bash android/construir.sh salida.apk`. No usa Gradle ni librerías: solo el SDK de Android y Java 17.
Con `EDICION=completa` arma la completa. Sin `LLAVE` y `CLAVE` se firma con una llave de prueba. La llave de verdad nunca va en el repositorio.

`.github/workflows/moonos-android.yml` la compila y la prueba en Android 8, 11, 14 y 16 (`probar.sh` y `probar-completa.sh`): toca
todo, graba un video y falla si la app se cae o si algo no se abre, no se cierra o no hace lo suyo.

## Partes

- `Inicio.java`: la actividad que une todo. `Capa.java`: base de lo que se abre encima, el menú y el ícono que se levanta al abrir una app.
- `Escritorio`, `Barra` (con la isla), `Dock`, `Cajon` (todas las apps), `Fondos`, `Centro`, `Fiesta`, `Ajustes`: lo que dice su nombre.
- `Casa.java`: lo que la barra necesita saber de donde está (la pantalla de inicio o, en la completa, la `Tira` encima de las apps).
- `U.java`: los resortes (`Resorte`) con los que se mueve todo. Se pueden interrumpir a mitad de camino sin saltos.
- Los fondos se dibujan con `herramientas/fondos-verticales.py`. La letra Inter es OFL (`assets/letra/LICENCIA-inter.txt`); «MoonOS Dia» es propia.
