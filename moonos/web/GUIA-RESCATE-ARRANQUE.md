# Rescatar un MoonOS que se queda en «Loading Linux linux-zen…»

Esta guía sirve para los PCs que instalaron MoonOS **antes** de la corrección del arranque y que ahora
no pasan de la pantalla negra con el mensaje «Loading Linux linux-zen…».

## Por qué pasa

Al instalar, el kernel se copiaba del USB al disco como un archivo «con huecos» (partes que no se
escriben porque son solo ceros). El lector de GRUB para discos btrfs no entiende bien esos huecos y se
queda trabado leyendo el kernel. Si en la pantalla aparece algo como
«fin prematuro del fichero /@/boot/vmlinuz-linux-zen», es este problema.

No se pierde nada: los archivos de la persona están bien. Solo hay que volver a escribir el kernel
completo.

## Qué se necesita

- El USB de MoonOS (cualquier versión).
- Unos 5 minutos.

## Pasos

1. Arranca el PC desde el USB de MoonOS y entra a la sesión en vivo.
2. Abre la terminal (Konsole).
3. Busca la partición donde está MoonOS instalado (la de tipo `btrfs`):

   ```bash
   lsblk -f
   ```

   Por ejemplo `/dev/nvme0n1p2` o `/dev/sda2`. En los comandos de abajo, cambia `/dev/XXX` por esa.

4. Monta el sistema instalado y reescribe el kernel sin huecos:

   ```bash
   sudo mount -o subvol=@ /dev/XXX /mnt
   cd /mnt/boot
   for f in vmlinuz-* initramfs-*.img *-ucode.img; do
       [ -f "$f" ] && sudo cp -p --sparse=never "$f" "$f.nuevo" && sudo mv -f "$f.nuevo" "$f"
   done
   sync
   ```

5. Comprueba que quedaron bien (cada línea debe decir «OK»):

   ```bash
   for f in vmlinuz-* initramfs-*.img; do
       [ $(( $(stat -c %b "$f") * $(stat -c %B "$f") )) -ge $(stat -c %s "$f") ] && echo "OK $f" || echo "MAL $f"
   done
   ```

6. Desmonta y reinicia sin el USB:

   ```bash
   cd /; sudo umount /mnt; reboot
   ```

## Si sigue sin arrancar

Entra al Discord de MoonOS (https://discord.gg/aM3cs5Bpw) y manda una foto de la pantalla y lo que
mostró el paso 5. No compartas contraseñas ni datos personales.
