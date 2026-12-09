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

### Etapa 2: kernel de MoonOS para EAC v2 (no empezada)

Para que EAC v2 acepte MoonOS hace falta, como mínimo:
- Una **CA de Secure Boot de MoonOS**: una sola llave de la distribución, con la llave privada guardada
  fuera del repositorio (secreto de GitHub o, mejor, una llave de hardware). Las llaves por PC de la
  etapa 1 **no sirven** para EAC.
- Un kernel `linux-zen` recompilado por MoonOS (CI) con su llave de firma de módulos, *lockdown*
  «integrity», kexec apagado, BPF LSM e IOMMU, como entrada aparte del menú (como hace CachyOS).
- Módulos de NVIDIA **precompilados y firmados** para ese kernel (DKMS no sirve).
- Cargador firmado con la CA de MoonOS. Probablemente systemd-boot con imagen unificada del kernel
  (UKI), porque así la línea de comandos del kernel queda firmada y no se puede apagar el *lockdown*
  editándola; GRUB seguiría para BIOS antigua y como menú normal.
- Que Epic reconozca la CA de MoonOS (correo a linux-gaming@epicgames.com).
- A largo plazo: shim de MoonOS firmado por Microsoft (proceso «shim-review»), para no tener que borrar
  llaves en la BIOS.

No se usará ningún método para engañar o evadir el antitrampas.
