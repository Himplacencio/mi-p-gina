#!/bin/bash
# Ayudante de la prueba de Secure Boot (job «secureboot» de moonos-iso.yml). Trabaja desde fuera de la
# máquina virtual, sobre el disco donde Calamares instaló MoonOS.
#
#   contar     <disco.qcow2>                 cuántos arranques tiene el registro (journal) del disco
#   preparar   <disco.qcow2> <carpeta>       corre «moonos-secureboot preparar» dentro del disco (chroot)
#                                            y deja en <carpeta> el certificado db y el GUID de sbctl
#   firmar-win <disco.qcow2> <carpeta>       firma el Windows simulado (bootmgfw.efi) con una llave de
#                                            prueba que hace el papel de la de Microsoft
#   variables  <carpeta> <salida.fd>         arma las variables del firmware (OVMF) con Secure Boot encendido:
#                                            llaves de Microsoft + la db de MoonOS (+ la de «Windows» si existe),
#                                            como lo deja «sbctl enroll-keys --microsoft»
#   revisar    <disco.qcow2>                 el último arranque fue con Secure Boot y llegó al escritorio
#   mok-servicio <disco.qcow2> <dir> <clave> servicio de una vez que corre «moonos-secureboot mok» y apaga
#   mok-ver    <disco.qcow2>                 qué dejó ese servicio (MOK-PEDIDA-OK si quedó pedida la llave)
#   actualizar <disco.qcow2> <moonos-secureboot>   pone esa versión del script en el disco (y sbsigntools)
#   eac-servicio <disco.qcow2> <paquetes> <clave>  servicio de una vez: «moonos-secureboot eac» con los paquetes
#                                            del kernel EAC y del GRUB firmado por MoonOS (sin llaves del PC)
#   eac-ver    <disco.qcow2>                 qué dejó ese servicio (EAC-PEDIDA-OK)
#   revisar-eac <disco.qcow2>                el último arranque fue con el kernel EAC, Secure Boot y hasta SDDM
set -uo pipefail
ACCION="$1"; DISCO="$2"; DIR="${3:-}"

abrir() {  # $1 = ro|rw
    modprobe nbd max_part=8 2>/dev/null || { apt-get install -y -qq "linux-modules-extra-$(uname -r)" >/dev/null 2>&1; modprobe nbd max_part=8; }
    modprobe btrfs 2>/dev/null || true
    local ro=(); [[ "$1" == ro ]] && ro=(-r)
    qemu-nbd "${ro[@]}" -c /dev/nbd0 "$DISCO" || { echo "no se pudo abrir el disco"; exit 1; }
    trap cerrar EXIT
    sleep 2; partprobe /dev/nbd0 2>/dev/null; udevadm settle
    RAIZ="$(blkid -t TYPE=btrfs -o device /dev/nbd0p* | head -1)"
    # la partición EFI de MoonOS: la FAT que tiene EFI/MoonOS (en arranque doble hay otra de Windows)
    ESPDEV=""
    mkdir -p /mnt/sb /mnt/esp
    for p in $(blkid -t TYPE=vfat -o device /dev/nbd0p*); do
        mount -o ro "$p" /mnt/esp 2>/dev/null || continue
        [[ -d /mnt/esp/EFI/MoonOS ]] && ESPDEV="$p"
        umount /mnt/esp
        [[ -n "$ESPDEV" ]] && break
    done
}
cerrar() {
    for m in /mnt/sb/dev/pts /mnt/sb/dev /mnt/sb/proc /mnt/sb/sys /mnt/sb/run /mnt/sb/boot/efi /mnt/sb/var/log /mnt/sb /mnt/esp /mnt/l; do
        umount "$m" 2>/dev/null || true
    done
    qemu-nbd -d /dev/nbd0 >/dev/null 2>&1 || true
}
journal_dir() {
    mkdir -p /mnt/l
    mount -o ro,subvol=/@log "$RAIZ" /mnt/l 2>/dev/null || { mount -o ro,subvol=/@ "$RAIZ" /mnt/sb && mount -o ro,bind /mnt/sb/var/log /mnt/l; }
    ls -d /mnt/l/journal/*/ 2>/dev/null | head -1
}

case "$ACCION" in
contar)
    abrir ro
    J="$(journal_dir)"
    if [[ -z "$J" ]]; then echo 0; else journalctl -D "$J" --list-boots --no-pager -q 2>/dev/null | grep -c .; fi
    ;;

preparar)
    abrir rw
    [[ -n "$ESPDEV" ]] || { echo "SB-FALLO: no encontré la partición EFI con EFI/MoonOS"; exit 1; }
    mount -o subvol=/@ "$RAIZ" /mnt/sb
    mount -o subvol=/@log "$RAIZ" /mnt/sb/var/log 2>/dev/null || true
    mount "$ESPDEV" /mnt/sb/boot/efi
    mount -t proc proc /mnt/sb/proc; mount -t sysfs sys /mnt/sb/sys; mount --bind /dev /mnt/sb/dev
    mount -t devpts devpts /mnt/sb/dev/pts 2>/dev/null || true; mount -t tmpfs tmpfs /mnt/sb/run
    echo "--- Antes: archivos de la partición EFI"
    find /mnt/sb/boot/efi/EFI -type f | sed 's|/mnt/sb/boot/efi/||'
    echo "--- moonos-secureboot preparar (dentro del disco)"
    command -v chroot >/dev/null
    # Desde el chroot, os-prober ve los discos de la máquina de GitHub (encontraba «Ubuntu» en nvme0n1p1) y no
    # las entradas reales. En un PC de verdad «preparar» corre en el propio sistema y os-prober ve Windows; aquí
    # se guarda el grub.cfg que dejó el instalador (con Windows) y se vuelve a poner después.
    cp /mnt/sb/boot/grub/grub.cfg /tmp/grub.cfg.instalador 2>/dev/null || true
    if ! chroot /mnt/sb env MOONOS_SB_SIN_NVRAM=1 MOONOS_SB_ESP=/boot/efi LANG=C.UTF-8 /usr/local/bin/moonos-secureboot preparar; then
        echo "SB-FALLO: moonos-secureboot preparar terminó con error"; exit 1
    fi
    if grep -qiE "^menuentry '?\"?Windows" /tmp/grub.cfg.instalador 2>/dev/null \
       && ! grep -qiE "^menuentry '?\"?Windows" /mnt/sb/boot/grub/grub.cfg; then
        echo "(os-prober del chroot no vio Windows: se repone el grub.cfg del instalador)"
        cp /tmp/grub.cfg.instalador /mnt/sb/boot/grub/grub.cfg
    fi
    echo "--- moonos-secureboot estado"
    chroot /mnt/sb env MOONOS_SB_SIN_NVRAM=1 /usr/local/bin/moonos-secureboot estado || true
    echo "--- Gancho de pacman que vuelve a firmar al actualizar el kernel"
    ls /mnt/sb/usr/share/libalpm/hooks/ | grep -i sbctl || echo "SB-AVISO: no veo el gancho de sbctl"
    mkdir -p "$DIR"
    DB="$(find /mnt/sb/var/lib/sbctl /mnt/sb/usr/share/secureboot -path '*db/db.pem' 2>/dev/null | head -1)"
    GUID="$(cat /mnt/sb/var/lib/sbctl/GUID /mnt/sb/usr/share/secureboot/GUID 2>/dev/null | head -1)"
    [[ -n "$DB" && -n "$GUID" ]] || { echo "SB-FALLO: no encontré la llave db o el GUID de sbctl"; exit 1; }
    cp "$DB" "$DIR/moonos-db.pem"; echo "$GUID" > "$DIR/guid"
    echo "--- Firmas (sbverify con la db de MoonOS)"
    R=0
    for f in /mnt/sb/boot/efi/EFI/MoonOS/grubx64.efi /mnt/sb/boot/vmlinuz-linux-zen; do
        if sbverify --cert "$DIR/moonos-db.pem" "$f" >/dev/null 2>&1; then echo "✅ firmado: ${f#/mnt/sb}"; else echo "❌ sin firma válida: ${f#/mnt/sb}"; R=1; fi
    done
    E=/mnt/sb/boot/efi/EFI
    S=/mnt/sb/usr/share/shim-signed/shimx64.efi
    # shim (firmado por Microsoft) delante de GRUB, en la carpeta de MoonOS y en la de respaldo
    if [[ -f "$E/MoonOS/shimx64.efi" ]] && cmp -s "$E/MoonOS/shimx64.efi" "$S"; then echo "✅ shim de Microsoft en EFI/MoonOS"; else echo "❌ falta shim en EFI/MoonOS"; R=1; fi
    [[ -f "$E/MoonOS/mmx64.efi" ]] && echo "✅ MokManager en EFI/MoonOS" || { echo "❌ falta MokManager (mmx64.efi)"; R=1; }
    sbverify --list "$S" 2>/dev/null | grep -m1 -i "microsoft" | sed 's/^/   firma de shim: /'
    B="$E/BOOT/BOOTX64.EFI"
    W="$E/Microsoft/Boot/bootmgfw.efi"
    # Todo lo que no sea Windows en la ruta de respaldo tiene que arrancar con Secure Boot: es lo que usa el
    # firmware cuando no hay una entrada para MoonOS (así falló la primera prueba).
    if [[ -f "$B" ]] && ! { [[ -f "$W" ]] && cmp -s "$B" "$W"; }; then
        if cmp -s "$B" "$S"; then
            echo "✅ respaldo EFI/BOOT/BOOTX64.EFI = shim"
            sbverify --cert "$DIR/moonos-db.pem" "$E/BOOT/grubx64.efi" >/dev/null 2>&1 && echo "✅ firmado: EFI/BOOT/grubx64.efi (respaldo)" || { echo "❌ sin firma: EFI/BOOT/grubx64.efi"; R=1; }
        else
            echo "❌ el respaldo EFI/BOOT/BOOTX64.EFI no es shim"; R=1
        fi
    fi
    echo "--- SBAT de GRUB"
    objcopy -O binary --only-section .sbat "$E/MoonOS/grubx64.efi" /dev/stdout 2>/dev/null | tr -d '\0' | head -5 || true
    grep -q "^menuentry" /mnt/sb/boot/grub/grub.cfg && echo "✅ grub.cfg regenerado" || { echo "❌ grub.cfg vacío"; R=1; }
    grep -E "^menuentry" /mnt/sb/boot/grub/grub.cfg | cut -c1-90
    (( R == 0 )) && echo "SB-PREPARAR-OK" || { echo "SB-FALLO: faltan firmas"; exit 1; }
    ;;

mok-servicio)
    # Deja en el disco un servicio de una sola vez que, al arrancar MoonOS, corre «moonos-secureboot mok»
    # como lo haría una persona (con la contraseña de un solo uso escrita dos veces), guarda lo que pasó y
    # apaga. Así se prueba el comando real, con mokutil escribiendo en la NVRAM del firmware.
    CLAVE="$4"
    abrir rw
    mount -o subvol=/@ "$RAIZ" /mnt/sb
    cat > /mnt/sb/etc/systemd/system/moonos-prueba-mok.service <<UNIT
[Unit]
Description=Prueba: moonos-secureboot mok
After=multi-user.target
ConditionPathExists=!/var/lib/moonos-prueba-mok.txt

[Service]
Type=oneshot
ExecStart=/bin/sh -c '{ echo "--- moonos-secureboot mok"; printf "%%s\\n%%s\\n" "$CLAVE" "$CLAVE" | /usr/local/bin/moonos-secureboot mok; echo "salida: \$\$?"; echo "--- mokutil --list-new"; mokutil --list-new | grep -E "Subject:|Issuer:" ; echo "--- mokutil --sb-state"; mokutil --sb-state; } > /var/lib/moonos-prueba-mok.txt 2>&1; sync; systemctl poweroff'

[Install]
WantedBy=multi-user.target
UNIT
    mkdir -p /mnt/sb/etc/systemd/system/multi-user.target.wants
    ln -sf ../moonos-prueba-mok.service /mnt/sb/etc/systemd/system/multi-user.target.wants/moonos-prueba-mok.service
    echo "servicio de prueba instalado"; cat /mnt/sb/etc/systemd/system/moonos-prueba-mok.service | grep ExecStart | cut -c1-160
    ;;

mok-ver)
    # Lo que dejó el servicio de prueba; MOK-PEDIDA-OK si mokutil dejó la llave de MoonOS pendiente
    abrir ro
    mount -o ro,subvol=/@ "$RAIZ" /mnt/sb
    F=/mnt/sb/var/lib/moonos-prueba-mok.txt
    [[ -f "$F" ]] || { echo "MOK-FALLO: el servicio de prueba no corrió (no hay $F)"; exit 1; }
    cat "$F"
    echo "--- moonos-base instalado: $(ls /mnt/sb/var/lib/pacman/local | grep -E '^moonos-base-' || echo '?')"
    [[ -x /mnt/sb/usr/local/bin/moonos-secureboot ]] && echo "✅ moonos-secureboot sigue después de la actualización del primer arranque" \
        || { echo "❌ la actualización del primer arranque borró moonos-secureboot"; echo "MOK-FALLO: falta moonos-secureboot"; exit 1; }
    grep -q "^salida: 0" "$F" && grep -q "Subject:" "$F" && echo "MOK-PEDIDA-OK" || { echo "MOK-FALLO: mokutil no dejó la llave pendiente"; exit 1; }
    ;;

firmar-win)
    abrir rw
    mkdir -p "$DIR"
    openssl req -new -x509 -newkey rsa:2048 -nodes -days 30 -subj "/CN=Prueba: hace de Microsoft Windows/" \
        -keyout "$DIR/win.key" -out "$DIR/win.pem" 2>/dev/null
    # Con Secure Boot, GRUB no carga módulos desde su memdisk: el Windows simulado se rearma con todo
    # adentro y la configuración incrustada (-c), igual que hace el gestor real de Windows (un solo .efi).
    printf 'serial --unit=0 --speed=115200\nterminal_output --append serial\necho "WINDOWS-SIMULADO-ARRANCO"\nsleep 600\n' > "$DIR/win.cfg"
    grub-mkimage -O x86_64-efi -p /EFI/Microsoft/Boot --disable-shim-lock -c "$DIR/win.cfg" \
        -o "$DIR/bootmgfw.efi" serial terminal echo sleep || { echo "SB-FALLO: no se pudo rearmar el Windows simulado"; exit 1; }
    N=0
    for p in $(blkid -t TYPE=vfat -o device /dev/nbd0p*); do
        mount "$p" /mnt/esp || continue
        M=/mnt/esp/EFI/Microsoft/Boot/bootmgfw.efi
        if [[ -f "$M" ]]; then
            OBJ=("$M")
            # el respaldo EFI/Boot/bootx64.efi, solo si es el mismo Windows (en una ESP compartida puede ser MoonOS)
            for f in /mnt/esp/EFI/Boot/bootx64.efi /mnt/esp/EFI/BOOT/BOOTX64.EFI; do
                [[ -f "$f" ]] && cmp -s "$f" "$M" && OBJ+=("$f")
            done
            for f in "${OBJ[@]}"; do
                sbsign --key "$DIR/win.key" --cert "$DIR/win.pem" --output "$f.firmado" "$DIR/bootmgfw.efi" >/dev/null 2>&1 && mv "$f.firmado" "$f" && N=$((N+1))
            done
        fi
        umount /mnt/esp
    done
    echo "Windows simulado firmado ($N archivos)"
    ;;

variables)
    DIR="$2"; SAL="$3"
    pip install -q virt-firmware >/dev/null 2>&1 || pip install -q --break-system-packages virt-firmware >/dev/null
    BASE=/usr/share/OVMF/OVMF_VARS_4M.ms.fd
    [[ -f "$BASE" ]] || { echo "SB-FALLO: falta $BASE"; exit 1; }
    EXTRA=()
    [[ -f "$DIR/win.pem" ]] && EXTRA=(--add-db 77fa9abd-0359-4d32-bd60-28f4e78f784b "$DIR/win.pem")
    virt-fw-vars --input "$BASE" --output "$SAL" --secure-boot \
        --add-db "$(cat "$DIR/guid")" "$DIR/moonos-db.pem" "${EXTRA[@]}" || { echo "SB-FALLO: virt-fw-vars"; exit 1; }
    virt-fw-vars --input "$SAL" --print 2>/dev/null | grep -iE "SecureBoot|^ *(PK|KEK|db)|CN=|O=" | head -30
    ;;

revisar)
    abrir ro
    J="$(journal_dir)"
    [[ -n "$J" ]] || { echo "SB-FALLO: no hay registro de arranque"; exit 1; }
    journalctl -D "$J" --list-boots --no-pager 2>/dev/null | tail -3
    K="$(journalctl -D "$J" -b 0 -k --no-pager -o cat 2>/dev/null)"
    T="$(journalctl -D "$J" -b 0 --no-pager -o cat 2>/dev/null)"
    F=0
    echo "$K" | grep -m1 "Linux version"
    echo "$K" | grep -iE "secure ?boot" | head -5
    echo "$K" | grep -iE "lockdown" | head -3
    echo "$K" | grep -qiE "Secure boot enabled" && echo "✅ el kernel arrancó con Secure Boot encendido" || { echo "❌ el kernel no dice «Secure boot enabled»"; F=1; }
    echo "$K" | grep -q "Linux version .*zen" && echo "✅ arrancó linux-zen" || { echo "❌ no arrancó linux-zen"; F=1; }
    echo "$T" | grep -qE "Started .*(Simple Desktop Display Manager|sddm)" && echo "✅ arrancó la pantalla de inicio (SDDM)" || { echo "❌ no arrancó SDDM"; F=1; }
    echo "$T" | grep -q "Reached target .*Graphical" && echo "✅ llegó a graphical.target" || { echo "❌ no llegó a graphical.target"; F=1; }
    echo "--- Errores de este arranque"
    journalctl -D "$J" -b 0 -p err --no-pager -o short-monotonic 2>/dev/null | tail -15
    (( F == 0 )) && echo "SB-ARRANQUE-OK" || { echo "SB-FALLO: el arranque con Secure Boot no quedó bien"; exit 1; }
    ;;
actualizar)
    SCRIPT="$3"
    abrir rw
    mount -o subvol=/@ "$RAIZ" /mnt/sb
    install -m755 "$SCRIPT" /mnt/sb/usr/local/bin/moonos-secureboot
    mount -t proc proc /mnt/sb/proc; mount -t sysfs sys /mnt/sb/sys; mount --bind /dev /mnt/sb/dev
    mount -t tmpfs tmpfs /mnt/sb/run; cp -L /etc/resolv.conf /mnt/sb/etc/resolv.conf 2>/dev/null || true
    chroot /mnt/sb pacman -Sy --needed --noconfirm sbsigntools efitools >/dev/null 2>&1 \
        && echo "sbsigntools y efitools en el disco" || echo "SB-AVISO: no pude instalar sbsigntools/efitools"
    echo "moonos-secureboot actualizado: $(grep -c 'eac' /mnt/sb/usr/local/bin/moonos-secureboot) líneas con «eac»"
    ;;

eac-servicio)
    PAQ="$3"; CLAVE="$4"
    abrir rw
    mount -o subvol=/@ "$RAIZ" /mnt/sb
    K="$(ls "$PAQ"/linux-moonos-eac-[0-9]*.pkg.tar.zst | head -1)"
    [[ -f "$K" ]] || { echo "EAC-FALLO: no está el paquete del kernel EAC en $PAQ"; exit 1; }
    bsdtar -tf "$K" | grep -q 'usr/share/moonos/secure-boot/moonos-eac.crt' \
        || { echo "EAC-FALLO: $(basename "$K") no trae el certificado (es de una compilación vieja)"; exit 1; }
    cp "$K" /mnt/sb/var/tmp/linux-moonos-eac.pkg.tar.zst
    G="$(ls "$PAQ"/moonos-grub-firmado-*.pkg.tar.zst 2>/dev/null | head -1)"
    [[ -f "$G" ]] || { echo "EAC-FALLO: no está el paquete moonos-grub-firmado en $PAQ"; exit 1; }
    cp "$G" /mnt/sb/var/tmp/moonos-grub-firmado.pkg.tar.zst
    cat > /mnt/sb/usr/local/bin/moonos-prueba-eac <<GUION
#!/bin/bash
# Prueba: lo que haría una persona dentro de MoonOS (Secure Boot apagado todavía).
exec > /var/lib/moonos-prueba-eac.txt 2>&1
echo "--- moonos-secureboot eac (sin «preparar» ni «mok»: solo la llave de MoonOS)"
printf '%s\n%s\n' '$CLAVE' '$CLAVE' | MOONOS_EAC_ARCHIVO="/var/tmp/linux-moonos-eac.pkg.tar.zst /var/tmp/moonos-grub-firmado.pkg.tar.zst" /usr/local/bin/moonos-secureboot eac; echo "salida-eac: \$?"
echo "--- partición EFI"; for d in /boot/efi/EFI/MoonOS /efi/EFI/MoonOS; do [ -d "\$d" ] && ls "\$d" && sed 's/^/stub: /' "\$d/grub.cfg" && sbverify --cert /usr/share/moonos/secure-boot/moonos-eac.crt "\$d/grubx64.efi" 2>&1 | sed 's/^/grub-firma: /'; done
echo "--- llaves de sbctl"; [ -d /var/lib/sbctl/keys ] && ls /var/lib/sbctl/keys | sed "s/^/sbctl: /"
grep -n "GRUB_DEFAULT\|GRUB_TOP_LEVEL" /etc/default/grub | sed 's/^/default: /' 
echo "--- moonos-secureboot estado"; /usr/local/bin/moonos-secureboot estado
echo "--- mokutil --list-new"; mokutil --list-new | grep -E "Subject:"
echo "--- entradas de GRUB"; grep -E "^menuentry" /boot/grub/grub.cfg | cut -c1-120
ID="\$(grep "^menuentry 'MoonOS para juegos" /boot/grub/grub.cfg | grep -o "'moonos-eac-[^']*'" | tr -d "'" | head -1)"; echo "entrada-eac: \$ID"
echo "--- entrada EAC"; sed -n "/^menuentry 'MoonOS para juegos/,/^}/p" /boot/grub/grub.cfg | grep -E "^\s*(linux|initrd)\s"
echo "--- entrada principal"; sed -n "0,/^menuentry 'MoonOS Linux'/d;/^}/q;p" /boot/grub/grub.cfg | grep -E "^\s*linux\s" | sed 's/^/principal: /'
grep -n "GRUB_TOP_LEVEL" /etc/default/grub
sync; systemctl poweroff
GUION
    chmod 755 /mnt/sb/usr/local/bin/moonos-prueba-eac
    # Y otro que, cuando arranque el kernel EAC, anota cómo quedó la seguridad.
    cat > /mnt/sb/usr/local/bin/moonos-prueba-eac-estado <<'GUION'
#!/bin/bash
uname -r | grep -q moonos-eac || exit 0
mount -t securityfs securityfs /sys/kernel/security 2>/dev/null
{
echo "kernel: $(uname -r)"
echo "cmdline: $(cat /proc/cmdline)"
echo "lockdown: $(cat /sys/kernel/security/lockdown)"
echo "lsm: $(cat /sys/kernel/security/lsm)"
echo "iommu-tipo: $(cat /sys/kernel/iommu_groups/0/type 2>&1)"
echo "iommu-grupos: $(ls /sys/kernel/iommu_groups | wc -l)"
echo "secureboot: $(mokutil --sb-state 2>&1 | head -1)"
echo "mok-inscritas: $(mokutil --list-enrolled 2>/dev/null | grep -c 'Subject:')"
echo "mok-sujetos: $(mokutil --list-enrolled 2>/dev/null | sed -n 's/^ *Subject: //p' | tr '\n' '|')"
echo "kexec: $([ -e /proc/sys/kernel/kexec_load_disabled ] && echo presente || echo ausente)"
echo "modulos-cargados: $(lsmod | tail -n +2 | wc -l)"
echo "rechazados: $(dmesg | grep -ci 'Key was rejected\|module verification failed')"
echo "nvidia-override: $(cat /usr/lib/depmod.d/50-linux-moonos-eac.conf 2>/dev/null | wc -l)"
echo "sddm: $(systemctl is-active sddm)"
} > /var/lib/moonos-prueba-eac-estado.txt 2>&1
sync
GUION
    chmod 755 /mnt/sb/usr/local/bin/moonos-prueba-eac-estado
    cat > /mnt/sb/etc/systemd/system/moonos-prueba-eac.service <<'UNIT'
[Unit]
Description=Prueba: moonos-secureboot mok + eac
After=multi-user.target
ConditionPathExists=!/var/lib/moonos-prueba-eac.txt

[Service]
Type=oneshot
TimeoutStartSec=900
ExecStart=/usr/local/bin/moonos-prueba-eac

[Install]
WantedBy=multi-user.target
UNIT
    cat > /mnt/sb/etc/systemd/system/moonos-prueba-eac-estado.service <<'UNIT'
[Unit]
Description=Prueba: estado del kernel EAC
After=graphical.target sddm.service

[Service]
Type=oneshot
ExecStartPre=/bin/sleep 20
ExecStart=/usr/local/bin/moonos-prueba-eac-estado

[Install]
WantedBy=graphical.target
UNIT
    mkdir -p /mnt/sb/etc/systemd/system/multi-user.target.wants /mnt/sb/etc/systemd/system/graphical.target.wants
    ln -sf ../moonos-prueba-eac.service /mnt/sb/etc/systemd/system/multi-user.target.wants/
    ln -sf ../moonos-prueba-eac-estado.service /mnt/sb/etc/systemd/system/graphical.target.wants/
    echo "servicios de prueba EAC instalados ($(basename "$K"))"
    ;;

eac-ver)
    abrir ro
    mount -o ro,subvol=/@ "$RAIZ" /mnt/sb
    F=/mnt/sb/var/lib/moonos-prueba-eac.txt
    [[ -f "$F" ]] || { echo "EAC-FALLO: el servicio de prueba no corrió (no hay $F)"; exit 1; }
    cat "$F"
    R=0
    grep -q "^salida-eac: 0" "$F" && echo "✅ moonos-secureboot eac terminó bien" || { echo "❌ moonos-secureboot eac falló"; R=1; }
    N="$(grep -c "Subject:" "$F")"
    (( N == 1 )) && echo "✅ una sola llave pedida en shim (la de MoonOS)" || { echo "❌ llaves pedidas en shim: $N (se esperaba 1, la de MoonOS)"; R=1; }
    grep -q "^grub-firma: Signature verification OK" "$F" && echo "✅ el GRUB de la partición EFI está firmado por MoonOS" || { echo "❌ el GRUB de la partición EFI no está firmado por MoonOS"; R=1; }
    grep -q "^stub: configfile" "$F" && echo "✅ grub.cfg junto a GRUB apunta al disco de MoonOS" || { echo "❌ falta el grub.cfg junto a GRUB"; R=1; }
    grep -q "^sbctl: " "$F" && { echo "❌ quedaron llaves creadas en el PC (sbctl)"; R=1; } || echo "✅ sin llaves creadas en el PC"
    grep "^default: " "$F" | grep -q 'GRUB_DEFAULT="moonos-eac-' && echo "✅ la entrada EAC queda elegida por defecto" || { echo "❌ la entrada EAC no queda por defecto"; R=1; }
    grep -q "^entrada-eac: moonos-eac-" "$F" && echo "✅ GRUB tiene la entrada EAC" || { echo "❌ GRUB no tiene la entrada EAC"; R=1; }
    grep -E "^\s*linux\s" "$F" | grep -q "lsm=landlock,lockdown,yama,integrity,bpf" && echo "✅ la entrada EAC lleva la línea de comandos de EAC" || { echo "❌ la entrada EAC no lleva la línea de comandos de EAC"; R=1; }
    grep -E "^\s*linux\s" "$F" | grep -v "^principal:" | grep "lsm=landlock" | grep -q "vmlinuz-linux-moonos-eac" && echo "✅ la entrada EAC arranca el kernel EAC" || { echo "❌ la entrada EAC no arranca el kernel EAC"; R=1; }
    grep "^principal:" "$F" | grep -q "vmlinuz-linux-zen" && echo "✅ la entrada principal sigue con linux-zen" || { echo "❌ la entrada principal no arranca linux-zen"; R=1; }
    (( R == 0 )) && echo "EAC-PEDIDA-OK" || { echo "EAC-FALLO: la instalación del kernel EAC no quedó bien"; exit 1; }
    ;;

revisar-eac)
    abrir ro
    J="$(journal_dir)"
    [[ -n "$J" ]] || { echo "EAC-FALLO: no hay registro de arranque"; exit 1; }
    mount -o ro,subvol=/@ "$RAIZ" /mnt/sb 2>/dev/null || true
    K="$(journalctl -D "$J" -b 0 -k --no-pager -o cat 2>/dev/null)"
    T="$(journalctl -D "$J" -b 0 --no-pager -o cat 2>/dev/null)"
    E=/mnt/sb/var/lib/moonos-prueba-eac-estado.txt
    F=0
    echo "$K" | grep -m1 "Linux version"
    echo "$K" | grep -m1 "Command line"
    echo "$K" | grep -iE "secure ?boot|locked down" | head -4
    echo "--- Estado anotado por el sistema"; cat "$E" 2>/dev/null || echo "(no hay $E)"
    v() { sed -n "s/^$1: //p" "$E" 2>/dev/null | head -1; }
    echo "$K" | grep -q "Linux version .*moonos-eac" && echo "✅ arrancó el kernel linux-moonos-eac (desde GRUB, vía shim)" || { echo "❌ no arrancó el kernel EAC"; F=1; }
    echo "$K" | grep -qiE "Secure boot enabled" && echo "✅ con Secure Boot encendido" || { echo "❌ el kernel no dice «Secure boot enabled»"; F=1; }
    [[ "$(v lockdown)" == *"[integrity]"* ]] && echo "✅ lockdown = integrity" || { echo "❌ lockdown: $(v lockdown)"; F=1; }
    [[ "$(v lsm)" == *bpf* ]] && echo "✅ BPF LSM activo ($(v lsm))" || { echo "❌ falta BPF LSM: $(v lsm)"; F=1; }
    [[ "$(v iommu-tipo)" == DMA || "$(v iommu-tipo)" == DMA-FQ ]] && echo "✅ IOMMU traduciendo la DMA ($(v iommu-tipo))" || { echo "❌ IOMMU: $(v iommu-tipo)"; F=1; }
    [[ "$(v kexec)" == ausente ]] && echo "✅ sin kexec" || { echo "❌ kexec: $(v kexec)"; F=1; }
    # shim muestra también su propio certificado (el de la distribución que lo firmó, p. ej. Fedora) en la
    # lista: ese es conocido. Lo que no puede haber es otra llave, como una creada en el PC.
    echo "llaves en shim: $(v mok-sujetos)"
    SUJ="$(v mok-sujetos | tr '|' '\n' | sed '/^$/d')"
    grep -q "MoonOS Secure Boot" <<<"$SUJ" && echo "✅ la llave de MoonOS está inscrita en shim" || { echo "❌ la llave de MoonOS no está en shim"; F=1; }
    OTRAS="$(grep -viE 'MoonOS Secure Boot|Fedora|Red Hat|Microsoft|Canonical|Debian|SUSE' <<<"$SUJ" || true)"
    [[ -z "$OTRAS" ]] && echo "✅ ninguna otra llave en shim (solo MoonOS y el certificado propio de shim)" || { echo "❌ hay otras llaves en shim: $OTRAS"; F=1; }
    [[ "$(v rechazados)" == 0 ]] && echo "✅ ningún módulo rechazado al arrancar ($(v modulos-cargados) cargados)" || { echo "❌ módulos rechazados: $(v rechazados)"; F=1; }
    echo "$T" | grep -qE "Started .*(Simple Desktop Display Manager|sddm)" && echo "✅ arrancó la pantalla de inicio (SDDM)" || { echo "❌ no arrancó SDDM"; F=1; }
    echo "--- Errores de este arranque"
    journalctl -D "$J" -b 0 -p err --no-pager -o short-monotonic 2>/dev/null | tail -15
    (( F == 0 )) && echo "EAC-ARRANQUE-OK" || { echo "EAC-FALLO: el arranque con el kernel EAC no quedó bien"; exit 1; }
    ;;

*)
    echo "acción desconocida: $ACCION"; exit 2 ;;
esac
