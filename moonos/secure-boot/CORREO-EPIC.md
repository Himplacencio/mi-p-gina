# Borrador del correo a Epic (lo envía el dueño, desde su correo)

Para: linux-gaming@epicgames.com
Asunto: MoonOS – request to recognize our Secure Boot signing certificate for Easy Anti-Cheat Linux v2

> Antes de enviarlo: crear la llave real (ver GUIA-LLAVE-EAC.md), adjuntar **solo** `moonos-eac.crt`
> (la parte pública) y confirmar que la prueba del flujo «Kernel EAC de MoonOS» pasó con esa llave.
> No adjuntar nunca `moonos-eac.key`. No agregar datos personales que no quieras compartir.

---

Hello Epic Games Linux team,

I maintain MoonOS (https://moonoslinux.com), a free gaming-focused Linux distribution based on Arch Linux,
with KDE Plasma, Steam, Proton and Lutris. Many of our users ask about Fortnite, so we would like to
follow the Easy Anti-Cheat Linux v2 requirements properly, without any workaround or bypass.

What we have built so far (source code is public on GitHub: Himplacencio/mi-p-gina, branch claude/secure-boot):

- `linux-moonos-eac`: the Arch Linux `linux-zen` kernel rebuilt by our CI with:
  - forced lockdown (integrity), early lockdown LSM;
  - module signature enforcement, with all modules signed by a per-build key that is discarded after
    the build (MOK keys cannot sign modules: `INTEGRITY_MACHINE_KEYRING` is disabled);
  - kexec and hibernation disabled in the kernel configuration, `ACPI_TABLE_UPGRADE` disabled;
  - BPF LSM enabled, IOMMU enabled by default (no passthrough);
  - NVIDIA open kernel modules prebuilt and signed in the same build (no DKMS).
- The kernel image is signed with a single MoonOS distribution certificate (attached, public part only),
  booted as a signed Unified Kernel Image so the command line is fixed.
- Automated tests in a virtual machine with Secure Boot check that unsigned modules are rejected,
  lockdown cannot be lowered from the command line, and the image does not boot without our certificate
  in the db.

Could you tell us:
1. What is needed for this certificate to be recognized by Easy Anti-Cheat Linux v2?
2. Whether there are requirements we are missing (TPM measured boot, specific command line, bootloader,
   key storage, etc.)?

Thank you for your time.

MoonOS team
https://moonoslinux.com
