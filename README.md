![Mellivora/OS](hb-classic-banner.svg)

# Mellivora/OS

A hobby operating system for 32-bit x86 PCs, written in assembly and C. It has its own kernel, filesystem, command-line shell, standalone graphics, programming tools and user applications.

Developed primarily under QEMU, with interactive testing in UTM and KVM on an x86 host. Version 15.2.0 adds multi-device ATA selection, HBFS recovery and installer safety improvements, a RAM-backed Live CD and legacy BIOS Live USB, and keyboard and remote-console fixes. Fresh unencrypted system images and live installations use HBFS v4. Existing HBFS v3 volumes retain their format; encrypted volumes use v3. No automatic in-place conversion is performed. Mellivora 16 is command-line only; the Burrows desktop experiment is archived in `Experiment/Burrows/`. Standalone graphics modes remain supported. Physical PC support is experimental: page faults and unexpected resets have been observed, and physical installation is not qualified. Use virtual machines for normal operation.

Source history: v1.0 → v15.2.0. Latest published release: [v15.2.0](https://github.com/HoneyBadgerUniverseLLC/Mellivora_OS/releases/tag/v15.2.0) (December 13, 2026). Installer images and checksums are attached by the release packaging workflow after validation; consult the release page for available assets and the [qualification record](docs/release-15.2.0/QUALIFICATION.md) for test evidence and limitations.

The current tree provides 210 syscalls, 133 built-in shell commands, 16 reusable `.inc` libraries and 44 source files in the sample collection.

[Downloads](https://github.com/HoneyBadgerUniverseLLC/Mellivora_OS/releases/tag/v15.2.0) | [Start here: User guide](docs/USER_GUIDE.md) | [Installation](docs/INSTALL.md) | [Tutorial](docs/TUTORIAL.md) | [Technical guide](docs/TECHNICAL_REFERENCE.md) | [Known issues](docs/KNOWN_ISSUES.md)

Development tree: [HB PILOT and TesseraGrid native console applications](docs/UNIVERSAL_APPS.md).

[GPL-3.0-only](LICENSE). Earlier MIT grants and third-party licenses remain in effect; see [legacy license](LICENSE-MIT-LEGACY).
