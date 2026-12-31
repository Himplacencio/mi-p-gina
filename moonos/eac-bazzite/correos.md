# Mensajes para Epic y Universal Blue (los manda el dueño)

## Epic: linux-gaming@epicgames.com

Asunto: `MoonOS: using Universal Blue's signed kernel for Easy Anti-Cheat Linux v2`

```
Hello Epic Games Linux team,

I maintain MoonOS (https://moonoslinux.com), a small gaming distribution based on Arch Linux. You told me on
December 15 that only larger distributions can be recognized for now, so I am not asking you to add our key.

Your post says the Universal Blue key is used by Bazzite and derived distros. We would like to offer an optional
boot entry in MoonOS that uses their kernel, unmodified:

- Boot chain: Microsoft-signed shim, Fedora-signed GRUB, and the Bazzite kernel signed by Universal Blue.
- NVIDIA modules are the ones Universal Blue builds and signs. No DKMS, no rebuilt or re-signed files.
- The only key we enroll is Universal Blue's.
- Secure Boot, TPM 2.0, IOMMU, lockdown=integrity, kexec disabled and BPF LSM are all enabled in that entry.

The system still identifies itself as MoonOS. There is no bypass or spoofing of any kind. So far we have only tested
this in a virtual machine, without the game, and it is not published.

Is this setup acceptable to you, or does Easy Anti-Cheat need the whole distribution to be on your list?
If it is not acceptable, we will not ship it.

Thank you,
MoonOS
```

## Universal Blue: foro https://universal-blue.discourse.group o su Discord

Título: `Can MoonOS offer your signed kernel as an optional boot entry?`

```
Hi! I maintain MoonOS (https://moonoslinux.com), a small Arch-based gaming distro.

We would like to add an optional boot entry that uses the Bazzite kernel and your signed NVIDIA modules, unmodified,
so people can play games that need Easy Anti-Cheat for Linux v2. Users would enroll your public key themselves, and we
would credit Universal Blue and link to your sources. It is only a prototype and nothing is published.

Are you OK with that? If so, would you rather have us mirror the packages on our side, so we don't use your bandwidth?
And is there anything you would like us to do differently?

Thanks for your work!
```
