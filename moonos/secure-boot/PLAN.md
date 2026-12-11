# Secure Boot y Easy Anti-Cheat Linux v2 en MoonOS

Rama: `claude/secure-boot`. **No se une a `main`** hasta que pasen las pruebas automáticas Y las pruebas
reales en PCs de verdad. Mientras tanto, el problema **no está solucionado**.

## El problema

En MoonOS 2026.12.04, al encender Secure Boot en la BIOS, MoonOS no arranca. La causa es simple: ni GRUB
ni el kernel están firmados con una llave que el firmware conozca. Un PC normal solo trae las llaves de
Microsoft, y MoonOS no tiene un cargador firmado por Microsoft (shim).

## Qué pide Easy Anti-Cheat Linux v2 (EAC v2)

Fuentes: la página de Epic «Introducing Easy Anti-Cheat Linux v2» (onlineservices.epicgames.com) y la del
beta de Fortnite en Linux (2 de diciembre de 2026). Desde la sesión donde se escribió esto no se pudo abrir
la página de Epic directamente (la red la bloquea); lo de abajo sale de buscadores y de notas que la
citan. **Hay que confirmarlo leyendo la página original antes de decidir nada.**

- Secure Boot encendido, arrancando **solo con llaves que Epic reconoce** («well-known keys»).
- Las llaves tienen que ser **de la distribución**, no llaves que cada persona genera en su PC.
  Epic lo dice así en su guía: «must use keys managed by your distribution, not self-signed keys that
  you generate on your own machine».
- El kernel y **todos sus módulos** tienen que estar compilados y firmados por la distribución
  (por eso CachyOS no puede usar DKMS en su kernel para EAC: NVIDIA va precompilado y firmado).
- Todas las llaves MOK inscritas también tienen que ser conocidas.
- TPM 2.0 y arranque medido.
- Kernel en modo *lockdown* «integrity», kexec apagado, BPF LSM activo e IOMMU encendido (salvo
  portátiles de mano).
- EAC v2 **no instala ningún módulo en el kernel**. Si algo no cumple, el juego muestra un error al
  abrirse (no es un baneo).
- Llaves reconocidas hoy (según las notas): Canonical (Ubuntu), Fedora, Universal Blue (Bazzite), Debian,
  openSUSE, SUSE Linux Enterprise, Rocky Linux, AlmaLinux y la CA de Microsoft que firma shim.
- Distribuciones probadas por Epic: Bazzite, CachyOS, Fedora, Omarchy y Ubuntu.
- Steam Deck no cumple por ahora.

### Cómo lo hicieron otras distribuciones basadas en Arch

- **CachyOS** (noviembre de 2026): kernel aparte `linux-cachyos-eac`, firmado con la llave de CachyOS;
  módulos de NVIDIA precompilados y firmados (DKMS no sirve); systemd-boot firmado como entrada aparte;
  script `eac-setup` que inscribe la «CachyOS EAC CA» en la base de datos de Secure Boot.
- **Omarchy 4.6** (diciembre de 2026): systemd-boot + kernels firmados con su propia CA. Hoy hay que
  borrar las llaves en la BIOS e inscribir la de Omarchy; dicen que mandarán su shim a Microsoft para que
  ya no haga falta.
- Arch Linux puro, sin cambios, **no** cumple (una persona lo intentó y EAC pidió kexec apagado).

### Cómo se reconoce una llave nueva (la de MoonOS)

Epic pide a quienes mantienen una distribución escribir a **linux-gaming@epicgames.com** para alinear la
configuración. Una vez alineada, agregan la llave a su lista. Dicen que quieren publicar esa lista como
código abierto y aceptar cambios de la comunidad. No se encontró un formulario ni otro proceso.

**Esto lo tiene que hacer el dueño del proyecto** desde su correo. Lo que conviene llevar listo antes de
escribir: el kernel firmado (etapa 2) funcionando, el certificado público de MoonOS y cómo se protege la
llave privada.

## Plan por etapas

### Etapa 1: que MoonOS arranque con Secure Boot encendido (esta rama)

Sirve ya, aunque Fortnite en Linux todavía no: permite dejar Secure Boot encendido, que es lo que piden
juegos con antitrampas en **Windows** (Valorant, Battlefield 6 y otros) en PCs con arranque doble.

- `moonos-secureboot` (en `/usr/local/bin`, va en la ISO y en `moonos-base`):
  - `preparar`: crea llaves propias del PC con `sbctl`, reinstala GRUB con todos los módulos adentro (con
    Secure Boot, GRUB no carga módulos sueltos), firma GRUB y `vmlinuz-linux-zen`.
  - `inscribir`: con la BIOS en «modo configuración», guarda las llaves en el firmware **junto con las de
    Microsoft** (`sbctl enroll-keys --microsoft`). Así Windows sigue arrancando y las tarjetas de video y
    de red que traen código firmado por Microsoft siguen funcionando.
  - `estado` y `bios` (reinicia directo a la BIOS).
  - El gancho de pacman de `sbctl` vuelve a firmar el kernel en cada actualización.
- **BIOS antigua (Legacy):** no cambia nada. El script lo detecta y no hace nada.
- **Arranque doble con Windows:** el GRUB firmado abre el `bootmgfw.efi` de Windows, que ya viene firmado
  por Microsoft, y las llaves de Microsoft quedan inscritas.
- **Módulos (NVIDIA con DKMS):** el kernel `linux-zen` de Arch no activa *lockdown* solo por tener Secure
  Boot, así que los módulos DKMS siguen cargando. Hay que confirmarlo en un PC real con NVIDIA.
- **La ISO** todavía no arranca con Secure Boot (no tiene shim firmado por Microsoft). Para instalar hay
  que apagarlo, instalar y después seguir los pasos de arriba.

Prueba automática (`secureboot` en `.github/workflows/moonos-iso.yml`, UEFI y arranque doble):
1. instala con Calamares;
2. control: con Secure Boot y solo las llaves de Microsoft, el sistema instalado no arranca (el problema);
3. `moonos-secureboot preparar` dentro del disco;
4. firmware con las llaves de Microsoft + la de MoonOS;
5. arranca con Secure Boot hasta SDDM y el kernel dice «Secure boot enabled»;
6. en arranque doble, GRUB abre un «Windows» firmado (una llave de prueba hace de la de Microsoft).

Pruebas reales que faltan (en PCs de verdad, antes de unir a `main`):
- [ ] PC con UEFI y Secure Boot, solo MoonOS.
- [ ] PC con arranque doble con Windows 11 real: los dos arrancan con Secure Boot.
- [ ] PC con NVIDIA (`nvidia-open-dkms`): el driver carga con Secure Boot.
- [ ] Actualizar el kernel con Secure Boot encendido y reiniciar.
- [ ] PC con BIOS antigua: nada cambia.
- [ ] Volver atrás: en la BIOS, «Restore factory keys» y apagar Secure Boot.

#### Lo que mostraron las pruebas (8 de diciembre de 2026)

1. **Primera prueba:** el firmware arrancó la copia de respaldo `EFI/BOOT/BOOTX64.EFI` (la que deja Calamares),
   que no estaba firmada: «Access Denied». Arreglado: esa copia también se firma (la de Windows nunca se toca).
2. **Segunda prueba:** GRUB ya arrancó con Secure Boot, pero GRUB 2.16 no cargó el kernel:
   «verification requested but nobody cares». Con Secure Boot, GRUB exige verificar lo que carga, y
   `--disable-shim-lock` apaga justamente esa verificación (lo confirma un desarrollador de GRUB en help-grub).
3. **Cambio:** ahora el arranque es firmware → **shim** (firmado por Microsoft, paquete `shim-signed` del AUR,
   compilado y publicado en `[moonos]`) → GRUB (firmado con la llave del PC) → kernel (verificado por shim).
   La llave del PC se inscribe en shim con `moonos-secureboot mok` (pantalla azul MokManager al reiniciar),
   sin borrar las llaves de la BIOS. `inscribir` (llaves en el firmware) queda como camino avanzado.
   Esto también acerca a MoonOS a la cadena que acepta EAC (Microsoft UEFI CA → shim), aunque falta la etapa 2.
4. **9 de diciembre (máquina virtual, todo pasó):** con shim, MoonOS arranca con Secure Boot encendido hasta
   el escritorio, solo y junto a Windows (simulado), y GRUB abre Windows con Secure Boot. El control (sin
   firmar) no arranca, como debe ser. Falta lo mismo en **PCs reales** (lista de arriba) antes de unir a main.
5. **ISO beta para voluntarios:** el primer arranque actualiza el sistema y cambia `moonos-base` por el de
   main, que no trae `moonos-secureboot`. Por eso en esta rama el comando va como archivo suelto de la ISO
   (fuera del paquete). **Al unir a main, volver a ponerlo en `hacer-paquete.sh`.** Guía: `GUIA-VOLUNTARIOS.md`.

### Etapa 2: kernel de MoonOS para EAC v2 (empezada el 9 de diciembre de 2026)

**Fuentes.** La documentación de Epic (dev.epicgames.com) no se pudo leer desde el entorno de trabajo
(dominio bloqueado): sus requisitos exactos **siguen sin confirmar**. Lo que sí se leyó es el PKGBUILD
público de CachyOS `linux-cachyos-eac` (github.com/CachyOS/linux-cachyos, carpeta `linux-cachyos-eac`),
que es la referencia que se sigue aquí.

**Lo que ya está hecho (rama `claude/secure-boot`, sin probar en PCs reales):**
- `moonos/kernel-eac/hacer-kernel.sh` + `moonos-eac.inc.sh`: toman el PKGBUILD oficial de `linux-zen`
  de Arch y lo recompilan como `linux-moonos-eac` con:
  - lockdown «integrity» forzado y temprano, BPF LSM;
  - solo módulos firmados (`MODULE_SIG_FORCE`), firmados con una llave que se crea en cada compilación
    y se tira; las llaves MOK no sirven para firmar módulos (`INTEGRITY_MACHINE_KEYRING` apagado);
  - sin kexec (más estricto que CachyOS, que solo lo apaga por la línea de comandos), sin hibernación,
    sin `ACPI_TABLE_UPGRADE`; IOMMU encendida por defecto y sin *passthrough*;
  - módulos NVIDIA open de la misma versión que `nvidia-utils` de Arch, compilados y firmados en la
    misma compilación (con `depmod.d` para que tengan prioridad sobre los de DKMS, que no cargarían);
  - `vmlinuz` firmado con la llave de Secure Boot de MoonOS (secretos `MOONOS_EAC_LLAVE` y
    `MOONOS_EAC_CERT`; ver `GUIA-LLAVE-EAC.md`). Sin esos secretos usa una llave de prueba desechable.
- `.github/workflows/moonos-kernel-eac.yml`: compila y prueba en una máquina virtual con Secure Boot
  (`probar-kernel.sh` arma imágenes UKI firmadas; `arrancar-prueba.sh` las arranca):
  1. con la llave de MoonOS en la base `db`: debe arrancar, con lockdown integrity, sin kexec ni
     hibernación, BPF LSM, IOMMU, un módulo sin firma **rechazado** y el de NVIDIA firmado **aceptado**;
  2. solo con las llaves de Microsoft: **no** debe arrancar;
  3. con una línea de comandos «debilitada» (`lockdown=none module.sig_enforce=0 …`): el lockdown y la
     firma de módulos deben seguir igual. El LSM y la IOMMU **sí** se pueden cambiar por la línea de
     comandos: por eso el plan es arrancar con una UKI, que lleva la línea de comandos fija y firmada.
- **Resultado (10 de diciembre de 2026, solo máquina virtual, llave de prueba):** la prueba pasó entera
  (kernel 7.3.8-zen1 + NVIDIA open firmados). Prueba 1: todo ✅, IOMMU traduciendo la DMA (tipo DMA-FQ).
  Prueba 2: no arranca, como debe ser. Prueba 3: lockdown y firma de módulos siguen igual; el LSM BPF y
  la IOMMU se apagaron con la línea de comandos debilitada, como se esperaba. **No es prueba de que EAC
  lo acepte:** eso solo se sabe con Epic y en un PC real.
- `CORREO-EPIC.md`: borrador del correo a Epic, para cuando exista la llave real y la prueba pase.

**Lo que falta:**
- Que el dueño cree la llave real (`GUIA-LLAVE-EAC.md`).
- ~~Instalación en los PCs~~ (hecho y probado en máquina virtual el 10 de diciembre): `sudo moonos-secureboot eac`
  instala `linux-moonos-eac`, inscribe el certificado público de MoonOS (`/usr/share/moonos/secure-boot/
  moonos-eac.crt`, viene en el paquete) en shim como MOK (o en `db` del firmware con `eac firmware`,
  firmado con la KEK del PC usando efitools) y regenera GRUB. El paquete trae `/etc/grub.d/11_moonos_eac`:
  una entrada aparte «MoonOS para juegos con Easy Anti-Cheat» con la línea de comandos de EAC (quita
  `lsm=`, `iommu=`, `lockdown=`… del PC). El kernel de siempre sigue en el menú. `eac quitar` lo deshace.
  Cadena: firmware → shim (Microsoft) → GRUB (llave del PC) → kernel (certificado de MoonOS, verificado
  por shim). Sin `-headers` a propósito (DKMS haría módulos sin firma).
  Prueba en máquina virtual (workflow «moonos-kernel-eac-instalar», 10 de diciembre, con la llave de PRUEBA):
  instalar con Calamares → `preparar` → `mok` + `eac` → pantalla azul (2 llaves) → arrancar la entrada EAC con
  Secure Boot encendido y solo las llaves de Microsoft. Resultado: arrancó linux-moonos-eac vía shim, lockdown
  integrity, BPF LSM, IOMMU (DMA-FQ), sin kexec, 0 módulos rechazados y SDDM. Se arreglaron en el camino: la
  entrada principal de GRUB podía quedar con el kernel EAC (ahora GRUB_TOP_LEVEL fija linux-zen) y el texto de
  MokManager con varias llaves («baja hasta Continue»).
  Falta: probarlo en un PC de verdad y la llave real de MoonOS (GUIA-LLAVE-EAC.md).
- **NVIDIA:** los módulos van dentro del kernel EAC y deben ser de la misma versión que `nvidia-utils`.
  Cada vez que Arch actualice NVIDIA hay que recompilar y publicar el kernel EAC (`moonos-secureboot
  estado` avisa si no coinciden). Publicarlo en `[moonos]` solo cuando exista la llave real.
- TPM 2.0 y arranque medido (EAC mediría la línea de comandos): probar con `swtpm` en la máquina virtual.
- Confirmar los requisitos con Epic (correo a linux-gaming@epicgames.com).
- Pruebas en PCs reales.
- A largo plazo: shim de MoonOS firmado por Microsoft (proceso «shim-review»), para no tener que tocar
  las llaves de la BIOS.

No se usará ningún método para engañar o evadir el antitrampas.

## Primera prueba en un PC real (11 de diciembre de 2026)

Notebook HP del dueño, sin Windows, con NVIDIA, llave real de MoonOS (run 48636934399):

- `preparar` + `mok` + `eac` (con `MOONOS_EAC_ARCHIVO`), Enroll MOK de las dos llaves («MoonOS Secure Boot 2027» y
  la «Database Key» del PC), y luego Secure Boot encendido en la BIOS.
- Con el kernel normal: `SecureBoot enabled`, `7.3.8-zen1-1-zen`, lockdown `[none]`.
- Con la entrada EAC: `SecureBoot enabled`, `7.3.8-zen1-1-moonos-eac`, lockdown `[integrity]` y el driver NVIDIA
  firmado cargado (7 módulos en `lsmod`).

Lo que se aprendió (falta arreglarlo en `moonos-secureboot`):

- La primera vez no salió «Enroll MOK»: el pedido se perdió (el HP tenía varias entradas de arranque viejas y
  arrancaba por otra, o pasaron los 10 segundos). Al encender Secure Boot salió «Verification failed: (0x1A)
  Security Violation». Se arregló repitiendo `mok` y `eac` con Secure Boot apagado y arrancando «MoonOS» desde
  el menú de arranque del HP (Esc → F9).
- `mokutil --list-new` sin sudo no muestra nada aunque haya pedido (MokNew): el script debería revisarlo con sudo
  y decirlo.
- Idea: dejar una copia de los certificados (.der) en la partición EFI para poder usar «Enroll key from disk»
  si se pasa el tiempo de la pantalla azul.

## Página de instrucciones (borrador, 11 de diciembre de 2026)

`antitrampas/index.html` (moonoslinux.com/antitrampas cuando se publique): requisitos (UEFI con Secure Boot, TPM 2.0,
IOMMU), pasos con `moonos-secureboot`, cómo revisar el resultado, problemas frecuentes y un resumen en inglés para
Epic. Lleva `noindex` y solo vive en esta rama: se publica cuando Epic apruebe MoonOS.

Arreglado el 11 de diciembre (prueba en VM ✅, run 48865995950; falta el PC real): `moonos-secureboot eac` ya no usa llaves
del PC. Instala `moonos-grub-firmado` (GRUB igual para todos, firmado con la llave de MoonOS, workflow
`moonos-grub-firmado.yml`), pone shim + ese GRUB + un `grub.cfg` que busca el disco de MoonOS, pide inscribir solo
la llave de MoonOS y, si el PC ya tenía su propia llave en shim, pide borrarla. La entrada EAC queda por defecto
(GRUB_DEFAULT): con Secure Boot encendido el kernel de siempre ya no arranca (se usa con Secure Boot apagado).
`preparar` + `mok` siguen para quien quiera Secure Boot con el kernel de siempre (no sirve para EAC).
En shim quedan dos certificados: el de MoonOS y el propio de shim («Fedora Secure Boot CA», porque el shim-signed
es el de Fedora firmado por Microsoft). Ese segundo es conocido por Epic; no es una llave creada en el PC.
