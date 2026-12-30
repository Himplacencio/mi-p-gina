#!/bin/bash
# hacer-iso.sh <raíz> <archivo.iso>: arranca en BIOS y en UEFI, y con Secure Boot (usa el arranque firmado por Debian)
set -euo pipefail
raiz="$1"; iso="$2"; aqui="$(cd "$(dirname "$0")" && pwd)"; t="$(mktemp -d)"; I="$t/iso"; mkdir -p "$I"/{live,boot/grub/fonts,EFI/BOOT,.disk} "$t/efi"
apt-get install -y -qq --no-install-recommends squashfs-tools xorriso mtools dosfstools grub-pc-bin grub-common >/dev/null
cp "$raiz"/boot/vmlinuz-* "$I/live/vmlinuz"; cp "$raiz"/boot/initrd.img-* "$I/live/initrd.img"
mksquashfs "$raiz" "$I/live/filesystem.squashfs" -comp zstd -Xcompression-level 19 -b 1M -noappend -no-progress -quiet -wildcards -e 'proc/*' 'sys/*' 'dev/*' 'run/*' 'tmp/*' 'var/cache/apt/*.bin' 'var/lib/apt/lists/*'
echo "PlanckOS (prueba) $(date -u +%Y.%m.%d)" > "$I/.disk/info"
cp "$aqui/grub.cfg" "$I/boot/grub/"; cp "$raiz/usr/share/planck/arranque.png" "$I/boot/grub/"; cp "$raiz/usr/share/grub/unicode.pf2" "$I/boot/grub/fonts/"
mkdir -p "$I/boot/grub/x86_64-efi"; cp "$raiz"/usr/lib/grub/x86_64-efi/*.{mod,lst} "$I/boot/grub/x86_64-efi/"
cp "$raiz/usr/lib/shim/shimx64.efi.signed" "$I/EFI/BOOT/BOOTX64.EFI"; cp "$raiz/usr/lib/shim/mmx64.efi.signed" "$I/EFI/BOOT/mmx64.efi"; cp "$raiz/usr/lib/grub/x86_64-efi-signed/gcdx64.efi.signed" "$I/EFI/BOOT/grubx64.efi"
truncate -s 12M "$t/efi.img"; mkfs.vfat -F 12 -n PLANCK_EFI "$t/efi.img" >/dev/null; mcopy -s -i "$t/efi.img" "$I/EFI" ::/
printf 'search --no-floppy --set=root --file /.disk/info\nset prefix=($root)/boot/grub\nconfigfile $prefix/grub.cfg\n' > "$t/bios.cfg"
grub-mkstandalone --format=i386-pc --output="$t/core.img" --install-modules="linux normal iso9660 biosdisk memdisk search search_fs_file tar ls all_video gfxterm png font configfile halt reboot echo test" --modules="linux normal iso9660 biosdisk search search_fs_file" --locales="" --fonts="" "boot/grub/grub.cfg=$t/bios.cfg"
cat /usr/lib/grub/i386-pc/cdboot.img "$t/core.img" > "$I/boot/grub/bios.img"
xorriso -as mkisofs -iso-level 3 -r -J -joliet-long -volid PLANCKOS -o "$iso" -eltorito-boot boot/grub/bios.img -no-emul-boot -boot-load-size 4 -boot-info-table --eltorito-catalog boot/grub/boot.cat --grub2-boot-info \
  --grub2-mbr /usr/lib/grub/i386-pc/boot_hybrid.img -partition_offset 16 -append_partition 2 0xef "$t/efi.img" -appended_part_as_gpt -eltorito-alt-boot -e --interval:appended_partition_2:all:: -no-emul-boot "$I" 2>&1 | tail -3
(cd "$(dirname "$iso")" && sha256sum "$(basename "$iso")" > "$(basename "$iso").sha256"); ls -lh "$iso"; rm -rf "${t:?}"
