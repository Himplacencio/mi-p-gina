#!/bin/bash
# Arranca las imágenes de prueba del kernel EAC en QEMU con Secure Boot y revisa los resultados.
# Uso: arrancar-prueba.sh <carpeta-con-eac.efi-debil.efi-moonos-db.crt> <carpeta-de-resultados>
set -uo pipefail
P="$1"; R="$2"; mkdir -p "$R"; cd "$R"
CODESB=/usr/share/OVMF/OVMF_CODE_4M.secboot.fd
MS=/usr/share/OVMF/OVMF_VARS_4M.ms.fd
GUID=8b3a6c1e-4d2f-4e6a-9c1b-6d6f6f6e6f73
RES="$R/resumen.txt"; : > "$RES"
FALLOS=0

sudo virt-fw-vars --input "$MS" --output vars-moonos.fd --secure-boot --add-db "$GUID" "$P/moonos-db.crt" >/dev/null
sudo virt-fw-vars --input "$MS" --output vars-ms.fd --secure-boot >/dev/null
sudo chmod a+rw vars-*.fd

disco() {  # disco <efi> <img>
  rm -f "$2"; mkfs.fat -C "$2" 400000 >/dev/null
  mmd -i "$2" ::/EFI ::/EFI/BOOT; mcopy -i "$2" "$1" ::/EFI/BOOT/BOOTX64.EFI
}
arrancar() {  # arrancar <vars> <img> <log> <segundos>
  cp "$1" "$1.uso"
  sudo timeout "$4" qemu-system-x86_64 -enable-kvm -cpu host -smp 2 -m 3072 \
    -machine q35,smm=on,kernel-irqchip=split -global driver=cfi.pflash01,property=secure,value=on \
    -drive if=pflash,format=raw,readonly=on,file="$CODESB" -drive if=pflash,format=raw,file="$1.uso" \
    -device intel-iommu,intremap=on -drive file="$2",format=raw,if=virtio \
    -display none -net none -no-reboot -serial file:"$3" || true
  sudo chmod a+r "$3"; tr -d '\r' < "$3" > "$3.txt"
}
valor() { grep -a "^$1: " "$2" | tail -1 | cut -d' ' -f2-; }
ok()    { echo "✅ $*" | tee -a "$RES"; }
mal()   { echo "❌ $*" | tee -a "$RES"; FALLOS=$((FALLOS + 1)); }
info()  { echo "ℹ️ $*" | tee -a "$RES"; }

disco "$P/eac.efi" eac.img
disco "$P/debil.efi" debil.img

revisar() {  # revisar <log.txt> <nombre> <estricto:si|no>
  local L="$1" N="$2"
  grep -aq "=== FIN-MOONOS-EAC-PRUEBA ===" "$L" || { mal "$N: el kernel no arrancó o no terminó la prueba"; return; }
  ok "$N: arrancó con Secure Boot ($(valor kernel "$L"))"
  info "$N: cmdline = $(valor cmdline "$L")"
  [[ $(valor secureboot "$L") == *nabled* ]] && ok "$N: el kernel ve Secure Boot activo" || mal "$N: el kernel no ve Secure Boot ($(valor secureboot "$L"))"
  [[ $(valor lockdown "$L") == *"[integrity]"* ]] && ok "$N: lockdown = integrity" || mal "$N: lockdown = $(valor lockdown "$L")"
  [[ $(valor kexec "$L") == ausente ]] && ok "$N: kexec no existe en este kernel" || mal "$N: kexec presente"
  [[ $(valor estados-energia "$L") != *disk* ]] && ok "$N: sin hibernación" || mal "$N: hibernación disponible"
  local h; h="$(valor hola-sin-firma "$L")"
  if [[ $h != "rc=0"* && $h == *eject* ]]; then ok "$N: módulo SIN firma rechazado ($h)"; else mal "$N: módulo sin firma: $h"; fi
  local n; n="$(valor nvidia-firmado "$L")"
  if [[ $n == *eject* || $n == *"not available"* ]]; then mal "$N: NVIDIA firmado rechazado: $n"
  elif grep -aq "NVRM" "$L"; then ok "$N: módulo NVIDIA firmado aceptado (sin GPU NVIDIA: «$n»)"
  else mal "$N: NVIDIA no llegó a cargar: $n"; fi
  local lsm iom tipo; lsm="$(valor lsm "$L")"; iom="$(valor iommu "$L")"; tipo="$(valor iommu-tipo "$L")"
  if [[ $3 == si ]]; then
    [[ $lsm == *bpf* ]] && ok "$N: BPF LSM activo ($lsm)" || mal "$N: falta BPF LSM ($lsm)"
    # Lo que importa es que la DMA pase traducida por la IOMMU (tipo DMA o DMA-FQ), no en «identity» (passthrough)
    local grupos; grupos="$(valor iommu-grupos "$L")"
    if [[ ${grupos:-0} -gt 0 && ( $tipo == DMA || $tipo == DMA-FQ ) ]]; then ok "$N: IOMMU traduciendo la DMA (tipo $tipo, $grupos grupos)"
    else mal "$N: IOMMU: tipo «$tipo», grupos «$grupos»"; fi
    info "$N: IOMMU mensajes: $(valor iommu-mensajes "$L")"
  else
    info "$N: LSM = $lsm · IOMMU = «$iom» tipo «$tipo» (la línea de comandos sí puede cambiar esto: por eso va fija y firmada dentro de la UKI)"
  fi
}

echo "### 1) Kernel EAC firmado + llave de MoonOS en la base de Secure Boot" | tee -a "$RES"
arrancar vars-moonos.fd eac.img eac.log 240
revisar eac.log.txt "EAC" si

echo "### 2) Control: solo llaves de Microsoft (sin la de MoonOS) → NO debe arrancar" | tee -a "$RES"
arrancar vars-ms.fd eac.img control.log 90
if grep -aq "MOONOS-EAC-PRUEBA\|Linux version" control.log.txt; then mal "Control: ¡arrancó sin la llave de MoonOS!"
else ok "Control: el firmware no arrancó la imagen sin la llave de MoonOS"; fi

echo "### 3) Línea de comandos «debilitada» (lockdown=none module.sig_enforce=0 …)" | tee -a "$RES"
arrancar vars-moonos.fd debil.img debil.log 240
revisar debil.log.txt "Debilitado" no

echo "" | tee -a "$RES"
if (( FALLOS == 0 )); then echo "KERNEL-EAC-PRUEBA-OK" | tee -a "$RES"; else echo "KERNEL-EAC-PRUEBA-FALLO ($FALLOS)" | tee -a "$RES"; fi
[[ -n ${GITHUB_STEP_SUMMARY:-} ]] && { echo "## Kernel EAC en máquina virtual"; sed 's/$/  /' "$RES"; } >> "$GITHUB_STEP_SUMMARY"
(( FALLOS == 0 ))
