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
- The kernel image is signed with a single MoonOS distribution certificate (attached, public part only).
  Boot chain on an installed PC: Microsoft-signed shim → GRUB (signed with a per-PC key enrolled as MOK)
  → `linux-moonos-eac` (verified by shim against our certificate, enrolled as MOK or in the db).
  It has its own GRUB entry with `lockdown=integrity`, the BPF LSM and IOMMU enabled; the command line can
  still be edited in GRUB, but lockdown and module signature enforcement are built into the kernel
  configuration and cannot be turned off from it.
- Automated tests in a virtual machine with Secure Boot (only Microsoft keys, as on a normal PC) install
  MoonOS, enroll the keys in MokManager and boot this entry. They check Secure Boot, lockdown (integrity),
  the BPF LSM, the IOMMU, no kexec, that unsigned modules are rejected, that lockdown cannot be lowered from
  the command line, and that the kernel does not boot without our certificate.
- We have not tested it on many real PCs yet; we will share results as we get them.

Could you tell us:
1. What is needed for this certificate to be recognized by Easy Anti-Cheat Linux v2?
2. Whether there are requirements we are missing (TPM measured boot, a fixed command line or a Unified
   Kernel Image instead of GRUB, specific bootloader, key storage, etc.)?

Thank you for your time.

MoonOS team
https://moonoslinux.com
