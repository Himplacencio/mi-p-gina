#!/bin/bash
# Disco con la estructura de un PC con Windows, para probar el arranque dual sin una licencia de Windows.
#   preparar: crea las particiones como las deja el instalador de Windows, con archivos de prueba, y un
#             «gestor de arranque de Windows» mínimo que solo escribe WINDOWS-SIMULADO-ARRANCO por la
#             consola serie (en UEFI, en la misma ruta que el real: EFI/Microsoft/Boot/bootmgfw.efi).
#   revisar:  después de instalar MoonOS, comprueba que las particiones de Windows sigan ahí, con sus
#             archivos idénticos (huellas SHA-256), y que GRUB tenga la entrada de Windows.
# Uso (como root): moonos-windows-simulado.sh <preparar|revisar> <disco.qcow2> <uefi|bios> <carpeta-datos>
set -uo pipefail
ACCION="$1"; DISCO="$2"; MODO="$3"; DATOS="$4"
mkdir -p "$DATOS" /mnt/w
modprobe nbd max_part=8 2>/dev/null || { apt-get install -y -qq "linux-modules-extra-$(uname -r)" >/dev/null 2>&1; modprobe nbd max_part=8; }
qemu-nbd -c /dev/nbd1 "$DISCO" || exit 1
trap 'umount /mnt/w 2>/dev/null; umount -R /mnt/r 2>/dev/null; qemu-nbd -d /dev/nbd1 >/dev/null 2>&1' EXIT
sleep 2; partprobe /dev/nbd1 2>/dev/null; udevadm settle

huellas() {  # huellas <partición> <archivo>
    mount -o ro "$1" /mnt/w && (cd /mnt/w && find . -type f -print0 | sort -z | xargs -0 sha256sum) > "$2"; umount /mnt/w
}

if [[ "$ACCION" == preparar ]]; then
    if [[ "$MODO" == uefi ]]; then
        # Como Windows 10/11 en UEFI: EFI 260 MB, reservada (MSR) 16 MB, Windows (NTFS), recuperación
        sgdisk -Z /dev/nbd1 >/dev/null
        sgdisk -n1:1M:+260M -t1:ef00 -c1:"EFI system partition" \
               -n2:0:+16M -t2:0c01 -c2:"Microsoft reserved partition" \
               -n3:0:-700M -t3:0700 -c3:"Basic data partition" \
               -n4:0:0 -t4:2700 -c4:"" /dev/nbd1 >/dev/null     # Windows ocupa todo el disco, como en un PC real
        partprobe /dev/nbd1; udevadm settle; sleep 1
        mkfs.fat -F32 -n SYSTEM /dev/nbd1p1 >/dev/null
        mkntfs -Q -L Windows /dev/nbd1p3 >/dev/null
        mkntfs -Q -L Recuperacion /dev/nbd1p4 >/dev/null
        ntfslabel --new-serial /dev/nbd1p4 >/dev/null   # mkntfs en el mismo segundo repite el número de serie
        WIN=/dev/nbd1p3; ESP=/dev/nbd1p1
        # «gestor de arranque de Windows»: un GRUB mínimo que solo avisa por la consola serie
        cat > /tmp/win.cfg <<'CFG'
serial --unit=0 --speed=115200
terminal_output --append serial
echo "WINDOWS-SIMULADO-ARRANCO"
sleep 600
CFG
        grub-mkstandalone -O x86_64-efi --modules="serial terminal echo sleep" -o /tmp/bootmgfw.efi "boot/grub/grub.cfg=/tmp/win.cfg"
        mount "$ESP" /mnt/w
        mkdir -p /mnt/w/EFI/Microsoft/Boot /mnt/w/EFI/Boot
        cp /tmp/bootmgfw.efi /mnt/w/EFI/Microsoft/Boot/bootmgfw.efi
        cp /tmp/bootmgfw.efi /mnt/w/EFI/Boot/bootx64.efi
        printf 'B\0C\0D\0 \0W\0i\0n\0d\0o\0w\0s\0 \0B\0o\0o\0t\0 \0M\0a\0n\0a\0g\0e\0r\0' > /mnt/w/EFI/Microsoft/Boot/BCD
        umount /mnt/w
    else
        # Como Windows en BIOS (MBR): «Reservado para el sistema» 500 MB (activa) + Windows (NTFS)
        printf 'label: dos\n1M,500M,7,*\n,,7\n' | sfdisk -q /dev/nbd1     # Windows ocupa todo el disco
        partprobe /dev/nbd1; udevadm settle; sleep 1
        # Con la geometría que pone Windows (sin ella, el código de arranque de NTFS no sabe dónde está)
        mkntfs -Q -H 255 -S 63 -p "$(cat /sys/class/block/nbd1p1/start)" -L "Reservado para el sistema" /dev/nbd1p1 >/dev/null
        mkntfs -Q -H 255 -S 63 -p "$(cat /sys/class/block/nbd1p2/start)" -L Windows /dev/nbd1p2 >/dev/null
        # mkntfs en el mismo segundo repite el número de serie, y GRUB busca la partición por ese número
        ntfslabel --new-serial /dev/nbd1p2 >/dev/null
        WIN=/dev/nbd1p2; ESP=/dev/nbd1p1
        mount "$ESP" /mnt/w
        mkdir -p /mnt/w/Boot
        head -c 400000 /dev/urandom > /mnt/w/bootmgr
        printf 'W\0i\0n\0d\0o\0w\0s\0 \0001\0000\0' > /mnt/w/Boot/BCD
        umount /mnt/w
        # Código de arranque de la partición (como el de Windows, que GRUB «encadena»): avisa por la consola
        # serie y la pantalla. Va donde NTFS guarda su código (byte 84); el sistema de archivos no cambia.
        cat > /tmp/vbr.S <<'ASM'
.code16
.globl _start
_start:
    cli; xor %ax,%ax; mov %ax,%ds; mov %ax,%ss; mov $0x7c00,%sp; sti
    xor %dx,%dx; mov $0x00e3,%ax; int $0x14
    mov $msg,%si
1:  lodsb; test %al,%al; jz 2f
    push %ax; mov $1,%ah; xor %dx,%dx; int $0x14; pop %ax
    mov $0x0e,%ah; mov $7,%bx; int $0x10
    jmp 1b
2:  hlt; jmp 2b
msg: .asciz "WINDOWS-SIMULADO-ARRANCO\r\n"
ASM
        as --32 -o /tmp/vbr.o /tmp/vbr.S && ld -m elf_i386 -Ttext=0x7c54 --oformat binary -o /tmp/vbr.bin /tmp/vbr.o
        sleep 2    # ntfs-3g termina de cerrar después de umount
        [[ "$(stat -c %s /tmp/vbr.bin)" -lt 420 ]] && dd if=/tmp/vbr.bin of=/dev/nbd1p1 bs=1 seek=84 conv=notrunc status=none
        sync; blockdev --flushbufs /dev/nbd1p1 /dev/nbd1
        cp /tmp/vbr.bin "$DATOS/vbr.bin"
        cmp -s -n "$(stat -c %s /tmp/vbr.bin)" -i "$((2048*512+84))":0 /dev/nbd1 /tmp/vbr.bin \
            && echo "código de arranque de «Windows» escrito ($(stat -c %s /tmp/vbr.bin) bytes)" \
            || echo "AVISO: el código de arranque de «Windows» no quedó escrito"
    fi
    # Archivos de «Windows» y de una persona (2 GB entre todos): no pueden cambiar
    mount "$WIN" /mnt/w
    mkdir -p /mnt/w/Windows/System32/config "/mnt/w/Users/Prueba/Documents" "/mnt/w/Program Files/Juego"
    head -c 8000000 /dev/urandom > /mnt/w/Windows/System32/ntoskrnl.exe
    head -c 4000000 /dev/urandom > /mnt/w/Windows/System32/config/SYSTEM
    for i in 1 2 3 4; do head -c 400000000 /dev/urandom > "/mnt/w/Program Files/Juego/datos$i.pak"; done
    echo "Mis notas importantes" > "/mnt/w/Users/Prueba/Documents/notas.txt"
    umount /mnt/w
    huellas "$WIN" "$DATOS/windows-antes.sha256"
    [[ "$MODO" == uefi ]] && huellas "$ESP" "$DATOS/esp-antes.sha256" || huellas "$ESP" "$DATOS/reservada-antes.sha256"
    sfdisk -d /dev/nbd1 > "$DATOS/particiones-antes.txt"
    echo "--- Disco con Windows simulado"; lsblk -o NAME,SIZE,FSTYPE,LABEL,PARTTYPENAME /dev/nbd1
    exit 0
fi

# ------------------------------------------------------------------ revisar
FALLOS=()
fallo() { echo "❌ $*"; FALLOS+=("$*"); }
ok() { echo "✅ $*"; }
echo "--- Particiones antes"; grep -E "^/dev" "$DATOS/particiones-antes.txt"
echo "--- Particiones después"; sfdisk -d /dev/nbd1 | tee "$DATOS/particiones-despues.txt" | grep -E "^/dev"
lsblk -o NAME,SIZE,FSTYPE,LABEL,PARTTYPENAME /dev/nbd1
if [[ "$MODO" == uefi ]]; then
    WIN=/dev/nbd1p3; ESP=/dev/nbd1p1; NOMBRES=(1 2 3 4)
else
    WIN=/dev/nbd1p2; ESP=/dev/nbd1p1; NOMBRES=(1 2)
fi
for n in "${NOMBRES[@]}"; do
    antes="$(grep -E "^/dev/nbd1p$n " "$DATOS/particiones-antes.txt" | grep -oE 'start= *[0-9]+|type=[^,]*' | tr -d ' ' | tr '\n' ' ')"
    despues="$(sfdisk -d /dev/nbd1 | grep -E "^/dev/nbd1p$n " | grep -oE 'start= *[0-9]+|type=[^,]*' | tr -d ' ' | tr '\n' ' ')"
    [[ -n "$antes" && "$antes" == "$despues" ]] && ok "partición $n de Windows en su lugar ($despues)" || fallo "la partición $n de Windows cambió ($antes → $despues)"
done
huellas "$WIN" "$DATOS/windows-despues.sha256" \
    && cmp -s "$DATOS/windows-antes.sha256" "$DATOS/windows-despues.sha256" \
    && ok "los $(wc -l < "$DATOS/windows-antes.sha256") archivos de Windows están idénticos" || fallo "los archivos de Windows cambiaron o no se pudieron leer"
ntfsresize -i -f "$WIN" 2>/dev/null | grep -E "Current volume size|You might resize" | head -2
if [[ "$MODO" == uefi ]]; then
    huellas "$ESP" "$DATOS/esp-despues.sha256"
    grep -q "EFI/Microsoft/Boot/bootmgfw.efi" "$DATOS/esp-despues.sha256" && diff <(grep Microsoft "$DATOS/esp-antes.sha256") <(grep Microsoft "$DATOS/esp-despues.sha256") >/dev/null \
        && ok "el gestor de arranque de Windows sigue intacto en la partición EFI" || fallo "cambió el gestor de arranque de Windows en la partición EFI"
else
    huellas "$ESP" "$DATOS/reservada-despues.sha256" && cmp -s "$DATOS/reservada-antes.sha256" "$DATOS/reservada-despues.sha256" \
        && ok "«Reservado para el sistema» intacta (bootmgr y BCD)" || fallo "cambió «Reservado para el sistema»"
    # El código de arranque de la partición (lo que GRUB encadena) tiene que seguir siendo el de «Windows»
    N="$(stat -c %s "$DATOS/vbr.bin" 2>/dev/null || echo 0)"
    if (( N > 0 )) && cmp -s -n "$N" -i 84:0 "$ESP" "$DATOS/vbr.bin"; then
        ok "el código de arranque de Windows sigue intacto"
    else
        fallo "el código de arranque de Windows cambió"; echo "  sector 1 de $ESP:"; head -c 128 "$ESP" | od -An -tx1 | head -8
    fi
fi
RAIZ="$(blkid -t TYPE=btrfs -o device /dev/nbd1p* 2>/dev/null | head -1)"
mkdir -p /mnt/r
if [[ -n "$RAIZ" ]] && mount -o ro,subvol=/@ "$RAIZ" /mnt/r; then
    ok "MoonOS quedó en $RAIZ ($(lsblk -no SIZE "$RAIZ"))"
    echo "--- Entradas de GRUB"
    grep -E "^menuentry|^submenu" /mnt/r/boot/grub/grub.cfg | sed -E "s/ --class [^ ]+//g; s/\{$//"
    grep -qiE "^menuentry '?\"?Windows" /mnt/r/boot/grub/grub.cfg && ok "GRUB tiene la entrada de Windows (os-prober la encontró)" \
        || fallo "GRUB no tiene la entrada de Windows"
    umount /mnt/r
else
    fallo "no se encontró la partición de MoonOS"
fi
echo
(( ${#FALLOS[@]} )) && { echo "WINDOWS-FALLO: ${FALLOS[*]}"; exit 1; }
echo "WINDOWS-OK"
