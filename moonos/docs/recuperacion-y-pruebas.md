# Recuperación y validación de MoonOS

## Si el escritorio no inicia

Estas instrucciones son para un sistema instalado. No borran ni reinstalan nada.

1. En GRUB, abre las opciones avanzadas y prueba el kernel LTS, si está disponible. Si falla, prueba la entrada fallback del kernel correspondiente.
2. Para intentar iniciar sin escritorio, selecciona temporalmente una entrada en GRUB, pulsa E y añade `systemd.unit=multi-user.target` al final de la línea que empieza por `linux`. Arranca con Ctrl+X o F10. La edición solo afecta este arranque.
3. Si aparece la consola, inicia sesión con tu usuario. Si el escritorio quedó negro pero el sistema responde, también puedes probar Ctrl+Alt+F3.
4. Ejecuta estas consultas de solo lectura:
   ```sh
   uname -r
   lspci -Dnnk | grep -EA3 'VGA compatible controller|3D controller|Display controller'
   systemctl --failed
   systemctl status sddm --no-pager
   journalctl -b -p err --no-pager | tail -60
   pacman -Q linux-zen linux-lts
   ls -lh /boot/vmlinuz-* /boot/initramfs-*
   ```
5. Comparte los resultados relevantes, ocultando nombres de usuario, números de serie, direcciones, credenciales y otros datos privados. No cambies controladores ni uses comandos de borrado a ciegas.
6. Si ningún kernel arranca, inicia desde el USB en modo Live y solicita ayuda antes de cambiar particiones o reinstalar.

No se fuerza Xorg, Wayland ni una GPU específica. La GPU usada depende del firmware, controlador y escritorio. La detección de varias GPU no prueba que PRIME funcione.

## Matriz de validación antes de publicar

| Caso | Evidencia requerida |
|---|---|
| Intel / AMD / NVIDIA | GPU detectada y controlador cargado; escritorio funcional |
| Intel+AMD / Intel+NVIDIA / AMD+NVIDIA | Escritorio sin pantalla negra, suspensión y reanudación, selección de GPU por aplicación |
| Kernel Zen y LTS | Arranque de cada kernel instalado por GRUB; verificar `uname -r` y escritorio |
| Calamares UEFI / BIOS | Instalación gráfica en VM, reinicio desde disco, sin USB |
| Dual boot Windows | Copia de seguridad y entorno desechable; confirmar particiones Windows intactas y arranque de ambos sistemas |
| RAM y tamaño | Medir con misma VM y escritorio que la prueba previa; ISO <= 4 GiB, RAM <= 1536 MiB; 1024 MiB es objetivo adicional |
| HP Smart Tank 750 | Impresión por USB y red, descubrimiento, escaneo; verificar en equipo real |
| Gaming | Comparar misma versión del juego, hardware, resolución, ajustes, escenas y temperatura; FPS promedio, 1% lows y frametimes, sin inventar resultados |

En el equipo de pruebas dual boot, documentar el estado de las particiones antes y después. No seleccionar borrar disco ni formatear particiones Windows/EFI existentes. Guardar la clave de recuperación BitLocker cuando corresponda y realizar copia de seguridad antes de cualquier cambio.

## Impresión y escaneo

MoonOS incluye CUPS, HPLIP y sane-airscan. En un equipo con la impresora real, revisar `lpstat -t`, `lpinfo -v` y `scanimage -L`, comprobar una página de prueba y escanear un documento. No asumir compatibilidad por la presencia de paquetes. Las salidas pueden incluir nombres e IP de impresoras; ocultarlos antes de compartir.

## Seguridad de paquetes

No convertir la configuración de confianza del repositorio MoonOS a firmas obligatorias sin tener una clave pública verificada, paquetes y metadatos correctamente firmados, distribución segura del keyring y una ruta de migración para instalaciones existentes. La configuración actual requiere una migración de seguridad; las sumas SHA-256 no sustituyen una firma autenticada.

## Pruebas locales de detección

Desde la raíz del repositorio:

```sh
bash -n moonos/profile/airootfs/usr/local/lib/moonos-gpu-policy.sh
bash .github/scripts/test-gpu-policy.sh moonos/profile/airootfs/usr/local/lib/moonos-gpu-policy.sh
```

Los registros PCI son simulados; las pruebas no demuestran compatibilidad física ni el funcionamiento de PRIME.
