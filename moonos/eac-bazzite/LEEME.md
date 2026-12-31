# «Easy Anti-Cheat» en el menú de encendido, con el kernel de Bazzite

**En pruebas: no está publicado.** La idea es del dueño del proyecto (31 de diciembre de 2026).

Estado (31 de diciembre de 2026): pasa las 14 revisiones en la máquina virtual (corrida 53009597896): arranca con Secure Boot, cumple los requisitos
que publicó Epic, y al quitarla no deja restos. El paquete se le mandó al dueño. **Falta** verlo en su PC, con el driver de NVIDIA andando y el juego abierto.

Easy Anti-Cheat para Linux solo confía en kernels firmados con una llave de su lista. La de MoonOS no está; la de
Universal Blue (Bazzite) sí, y Epic escribe que la usan también sus derivadas. Por eso esta opción arranca el kernel que
ellos publican, **sin cambiarle ni un byte**. No se imita a Bazzite ni se engaña al antitrampas: el sistema sigue diciendo
que es MoonOS, y Epic puede decidir no aceptarlo.

- `bajar.py`: baja el kernel y el driver de NVIDIA de Universal Blue, y el shim y el GRUB firmados de Fedora. Comprueba huellas.
- `hacer-paquete.sh`: comprueba las firmas y arma el paquete `moonos-anticheat`.
- `moonos-anticheat`: `poner`, `quitar` y `estado` (revisa los requisitos uno por uno).
- `11_moonos_anticheat`: la opción del menú de GRUB.
- `correos.md`: los mensajes para Epic y Universal Blue. Los manda el dueño.
- Prueba: `.github/workflows/moonos-anticheat.yml`.

## Cómo queda

Se agrega un arranque aparte (`EFI/MoonOS-EAC`): shim, firmado por Microsoft → GRUB, firmado por Fedora → kernel, firmado por
Universal Blue. El arranque de MoonOS no se toca.

- Secure Boot **encendido**: entra solo a «Easy Anti-Cheat». Es el mismo MoonOS, con las mismas apps, juegos y archivos; cambia el kernel.
- Secure Boot **apagado**: entra al MoonOS de siempre.

## Lo que hay que cuidar

- El driver de NVIDIA viene firmado con el kernel y tiene que ser de la **misma versión** que `nvidia-utils`. El 31 de diciembre las dos
  eran 620.85.02. Cuando una cambie antes que la otra, esta opción se queda sin driver hasta que coincidan (el MoonOS de siempre sigue bien).
- No se puede recompilar, firmar de nuevo ni agregar módulos propios (DKMS): dejaría de servir.
- Con esta opción no se puede hibernar: el bloqueo que pide Epic no lo permite. Suspender sí.
- Una llave propia inscrita antes en la pantalla azul (como la de MoonOS que se probó el 11 de diciembre) hay que borrarla: Epic pide que todas sean conocidas.
- Las huellas de `bajar.py` son de una versión fija: para actualizar hay que cambiarlas y volver a correr la prueba.

## Antes de publicarlo

1. Respuesta de Epic y de Universal Blue.
2. Verlo en un PC de verdad, con el juego abierto.
