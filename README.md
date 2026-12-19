![Mellivora/OS](hb-classic-banner.svg)

# Mellivora/OS 16.1.0 · development

Mellivora/OS is an independent 32-bit x86 hobby OS written in assembly and freestanding C. Boot into HB Lair to explore a filesystem, write programs, play games or trace a system call from the shell to the kernel.

**[Download stable 16.0.0](https://github.com/HoneyBadgerUniverseLLC/Mellivora_OS/releases/tag/v16.0.0)** · [Try it in QEMU](docs/FIRST_BOOT.md) · [16.1 changes](CHANGELOG.md) · [Known issues](docs/KNOWN_ISSUES.md)

For a first visit, boot the Live ISO in a BIOS x86 VM and choose **1. Try**. No hard disk is needed. At the prompt, enter `help`, `dir /games` or `neofetch`. Live changes disappear at shutdown. Physical installation remains unqualified.

![Mellivora/OS 16.1 live menu in QEMU](docs/screens/live-menu.png)

| I want to… | Start here |
| --- | --- |
| Learn the shell | [First session](docs/USER_GUIDE.md) · [Tutorial](docs/TUTORIAL.md) |
| Keep my work | [Install on a blank virtual disk](docs/FIRST_BOOT.md#keep-your-work) |
| Build applications | [Samples](docs/SAMPLES.md) · [Programming](docs/PROGRAMMING_GUIDE.md) · [API](docs/API_REFERENCE.md) |
| Work on the OS | [Build](docs/INSTALL.md) · [Technical reference](docs/TECHNICAL_REFERENCE.md) · [Contribute](CONTRIBUTING.md) |
| Understand storage | [HBFS 16.1 experiment](docs/HBFS-16.1.md) · [Storage design](docs/spec/STORAGE.md) |

Normal installations use plain HBFS v4. Plain v3 disks keep their format. This branch adds experimental, destructive opt-in encryption for disposable v4 disks. It does not upgrade existing media.

[Documentation index](docs/README.md) · Source history v1.0 → v16.1.0 · 210 syscalls · 133 built-in shell commands · 16 reusable `.inc` libraries · 44 source files in the sample collection.

Original Mellivora/OS code is [GPL-3.0-only](LICENSE). Earlier MIT grants and third-party licenses remain in effect; see [legacy license](LICENSE-MIT-LEGACY). The independent TesseraGrid code and HB PILOT core retain the terms recorded in [universal app notices](c/prog/universal/NOTICE.md); bundled libsodium retains its [ISC license](c/crypto/libsodium/LICENSE).
