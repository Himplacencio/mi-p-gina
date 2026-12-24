# MoonOS para Android

Una pantalla de inicio (launcher) que deja el celular con el aspecto y los movimientos de MoonOS: el día gigante, la isla,
el dock que crece bajo el dedo, el carrusel de fondos, el centro de control y la cuenta regresiva a 2027.

- **Android 8 o más nuevo.** Pesa unos 2,6 MB.
- **Sin permiso de internet, sin anuncios y sin cuenta:** nada de lo que haces en el celular sale de él.
- No reemplaza a Android ni borra nada: es una app. Se quita como cualquier otra y vuelve la pantalla de antes.

## Lo que una app no puede cambiar

Las animaciones de adentro de cada app, la pantalla de apps recientes y la barra de notificaciones son de Android. En algunas
marcas, el celular también impone su propia animación al abrir y cerrar apps: ahí se ve la de MoonOS y encima la del celular.

## Compilar

`ANDROID_HOME=… bash android/construir.sh salida.apk`. No usa Gradle ni librerías: solo el SDK de Android y Java 17.
Sin `LLAVE` y `CLAVE` se firma con una llave de prueba. La llave de verdad nunca va en el repositorio.

`.github/workflows/moonos-android.yml` la compila y la prueba en Android 8, 11 y 14 (`probar.sh`): toca todo, graba un video y
falla si la app se cae.

## Partes

- `Inicio.java`: la actividad que une todo. `Capa.java`: base de lo que se abre encima, el menú y la burbuja.
- `Escritorio`, `Barra` (con la isla), `Dock`, `Cajon` (todas las apps), `Fondos`, `Centro`, `Fiesta`, `Ajustes`: lo que dice su nombre.
- `U.java`: los resortes (`Resorte`) con los que se mueve todo. Se pueden interrumpir a mitad de camino sin saltos.
- Los fondos se dibujan con `herramientas/fondos-verticales.py`. La letra Inter es OFL (`assets/letra/LICENCIA-inter.txt`); «MoonOS Dia» es propia.
