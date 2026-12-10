# ---------------------------------------------------------------------------------------------
# MoonOS EAC: este bloque lo agrega moonos/kernel-eac/hacer-kernel.sh al PKGBUILD de linux-zen.
# No es un truco para engañar al antitrampas: solo endurece el kernel como pide Easy Anti-Cheat
# Linux v2 (como hace CachyOS con linux-cachyos-eac).
# ---------------------------------------------------------------------------------------------

# Después de «make olddefconfig» en prepare().
_moonos_eac_config() {
  echo "MoonOS: ajustes del kernel para Easy Anti-Cheat..."
  # SBAT: identifica la imagen para el sistema de revocación de shim.
  printf '%s\n' \
    'sbat,1,SBAT Version,sbat,1,https://github.com/rhboot/shim/blob/main/SBAT.md' \
    "linux.moonos,1,MoonOS,$pkgbase,$pkgver,https://moonoslinux.com" > "$srcdir/sbat.csv"
  scripts/config \
    -e SECURITY_LOCKDOWN_LSM -e SECURITY_LOCKDOWN_LSM_EARLY \
    -d LOCK_DOWN_KERNEL_FORCE_NONE -e LOCK_DOWN_KERNEL_FORCE_INTEGRITY \
    -d LOCK_DOWN_KERNEL_FORCE_CONFIDENTIALITY \
    -e BPF_LSM --set-str LSM "landlock,lockdown,yama,integrity,bpf" \
    -e MODULE_SIG -e MODULE_SIG_ALL -e MODULE_SIG_FORCE \
    -d INTEGRITY_MACHINE_KEYRING \
    -e SECONDARY_TRUSTED_KEYRING -e SECONDARY_TRUSTED_KEYRING_SIGNED_BY_BUILTIN \
    -d KEXEC -d KEXEC_FILE -d KEXEC_SIG -d KEXEC_SIG_FORCE -d KEXEC_BZIMAGE_VERIFY_SIG \
    -d KEXEC_JUMP -d KEXEC_HANDOVER -d IMA_KEXEC -d CRASH_DUMP -d CRASH_HOTPLUG -d VMCORE_INFO \
    -d HIBERNATION -d ACPI_TABLE_UPGRADE \
    -e IOMMU_SUPPORT -e INTEL_IOMMU -e INTEL_IOMMU_DEFAULT_ON -e AMD_IOMMU \
    -d IOMMU_DEFAULT_PASSTHROUGH -d PCI_ACS_OVERRIDE \
    --set-str EFI_SBAT_FILE "$srcdir/sbat.csv"
  make olddefconfig
  local o ok=1
  for o in LOCK_DOWN_KERNEL_FORCE_INTEGRITY SECURITY_LOCKDOWN_LSM_EARLY BPF_LSM MODULE_SIG \
           MODULE_SIG_ALL MODULE_SIG_FORCE INTEL_IOMMU_DEFAULT_ON; do
    grep -qx "CONFIG_$o=y" .config || { echo "MoonOS: FALTA CONFIG_$o=y"; ok=0; }
  done
  for o in KEXEC KEXEC_FILE HIBERNATION IOMMU_DEFAULT_PASSTHROUGH INTEGRITY_MACHINE_KEYRING \
           ACPI_TABLE_UPGRADE; do
    grep -q "^CONFIG_$o=" .config && { echo "MoonOS: SOBRA CONFIG_$o"; ok=0; }
  done
  grep -q '^CONFIG_LSM=.*bpf' .config || { echo "MoonOS: falta bpf en CONFIG_LSM"; ok=0; }
  grep -q '^CONFIG_EFI_SBAT_FILE=' .config || echo "MoonOS: aviso, este kernel no tiene EFI_SBAT_FILE"
  (( ok )) || { echo "MoonOS: la configuración no quedó como se pidió"; grep -E 'KEXEC|KHO|CRASH|LIVEUPDATE' .config; return 1; }
  echo "MoonOS: configuración EAC verificada"
}

# Después de «make all» en build(): módulos NVIDIA open compilados contra este mismo kernel.
_moonos_eac_build() {
  [[ -d ${MOONOS_NVIDIA_SRC:-} ]] || { echo "MoonOS: falta MOONOS_NVIDIA_SRC"; return 1; }
  echo "MoonOS: compilando los módulos NVIDIA open..."
  # makepkg exporta LDFLAGS="-Wl,-O1 ..." y NVIDIA se los pasa directo a ld (como Arch, se limpian)
  env -u CFLAGS -u CXXFLAGS -u LDFLAGS -u CPPFLAGS \
    make -C "$MOONOS_NVIDIA_SRC" -j"$(nproc)" SYSSRC="$PWD" SYSOUT="$PWD" modules
}

# Al final de _package(): firma los módulos NVIDIA con la llave de este build y firma vmlinuz
# con la llave de Secure Boot de MoonOS.
_moonos_eac_package() {
  local kernver modulesdir m n=0
  kernver="$(<version)"
  modulesdir="$pkgdir/usr/lib/modules/$kernver"
  install -d "$modulesdir/moonos"
  for m in "$MOONOS_NVIDIA_SRC"/kernel-open/*.ko; do
    install -m644 "$m" "$modulesdir/moonos/"
    strip --strip-debug "$modulesdir/moonos/${m##*/}"
    scripts/sign-file sha512 certs/signing_key.pem certs/signing_key.x509 "$modulesdir/moonos/${m##*/}"
    n=$((n + 1))
  done
  (( n > 0 )) || { echo "MoonOS: no se encontraron módulos NVIDIA"; return 1; }
  # Los módulos firmados de MoonOS van antes que los de DKMS (que no cargarían: no están firmados).
  install -d "$pkgdir/usr/lib/depmod.d"
  for m in "$modulesdir"/moonos/*.ko; do
    m="${m##*/}"; m="${m%.ko}"
    echo "override ${m//-/_} $kernver moonos"
  done > "$pkgdir/usr/lib/depmod.d/50-$pkgbase.conf"

  [[ -s ${MOONOS_EAC_LLAVE:-} && -s ${MOONOS_EAC_CERT:-} ]] || { echo "MoonOS: falta la llave de firma"; return 1; }
  sbsign --key "$MOONOS_EAC_LLAVE" --cert "$MOONOS_EAC_CERT" \
    --output "$modulesdir/vmlinuz.firmado" "$modulesdir/vmlinuz"
  mv "$modulesdir/vmlinuz.firmado" "$modulesdir/vmlinuz"
  sbverify --cert "$MOONOS_EAC_CERT" "$modulesdir/vmlinuz"

  # Entrada de GRUB con la línea de comandos de EAC y el certificado PÚBLICO de MoonOS (el que el PC
  # tiene que conocer: «moonos-secureboot eac» lo inscribe en shim o en el firmware).
  [[ -s ${MOONOS_EAC_GRUB:-} ]] || { echo "MoonOS: falta MOONOS_EAC_GRUB"; return 1; }
  install -Dm755 "$MOONOS_EAC_GRUB" "$pkgdir/etc/grub.d/11_moonos_eac"
  install -Dm644 "$MOONOS_EAC_CERT" "$pkgdir/usr/share/moonos/secure-boot/moonos-eac.crt"

  if find "$pkgdir" -name 'signing_key.pem' | grep -q .; then
    echo "MoonOS: ¡la llave privada de módulos quedó en el paquete!"; return 1
  fi
}

# Agrega la llamada a _moonos_eac_package al final de _package() (el bucle de abajo copia su texto).
eval "$(declare -f _package | sed '$d'; echo '  _moonos_eac_package'; echo '}')"
# --------------------------------------- fin MoonOS EAC ---------------------------------------
