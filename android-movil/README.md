# MoonOS Móvil

MoonOS completo **dentro de una app de Android**: arranque, bloqueo, escritorio, ventanas y apps propias (Archivos, Navegador, Notas, Calculadora y Ajustes).
No cambia la pantalla de inicio, no necesita root ni permisos especiales, y se sale con «Salir a Android». No es un sistema que reemplace a Android: funciona encima de él.

- El escritorio, el dock, la isla, los fondos y el centro de control son **los mismos archivos del launcher** (`android/src`, la lista está en `compartidos.txt`).
  Lo que cambia entre las dos apps está en `Inicio.java` (cada una tiene el suyo) y en la marca `Inicio.MOVIL`.
- Lo propio está en `src/`: `Mesa` y `Ventana` (abrir, volver, apps abiertas), `Cerrojo` (arranque y bloqueo), `Interna` (la base de las apps) y las cinco apps.
- El internet se usa solo en el navegador. Los archivos y las notas se quedan en el celular; al desinstalar la app se borran con ella.

## Compilar y probar

```bash
ANDROID_HOME=… bash android-movil/construir.sh salida.apk
bash android-movil/probar.sh salida.apk capturas          # en un celular virtual (con «gestos» al final, sin los botones de Android)
```

`prueba/Pruebas.java` revisa la calculadora y `prueba/mira.sh` dibuja la app en el computador, sin celular.
Todo eso corre solo en `.github/workflows/moonos-movil.yml` (Android 8, 11 y 14).
