# Mellivora/OS 16.1 development assessment

**19 December 2026 · Mac Studio · QEMU x86 emulation**
Starting point [16.0.0 merge](https://github.com/HoneyBadgerUniverseLLC/Mellivora_OS/commit/ff7c258aed6be4f6aa594d64cb9e187edb0087eb). This is a branch review with focused tests across successive builds. It is not a release certificate or a line-by-line security audit.

## What changed for users

- The BIOS loader and live menu show the HB monogram and Honey Badger Universe LLC. The welcome panel gives three useful starting commands. [Screens and walkthrough](FIRST_BOOT.md).
- Fresh full and lite disks have six top-level directories. Native installation uses `boot` in place of `samples`. The developer disk still contains regression programs. The live session retains a disk fault simulator required by the native installation tests. The installer skips it during both copying and verification.
- The installer README formerly described 8.5.0. Package information, uname, the virtual process filesystem, remote shell responses and system banners also reported different generations. The version checker now covers these runtime reports.
- The on-disk guide identifies current and historical license terms. Media carry the GPL, earlier grant, application notices and libsodium license. The old embedded grant is preserved.

## What was checked

| Area | Local evidence | Remaining work |
| --- | --- | --- |
| Build and packaging | Reproduced a parallel build reading a zero-length kernel probe. Replaced recursive lite assembly with direct dependencies. The combined full, lite and live build then used one module address. | Repeat in clean Linux CI and verify generated image hashes. |
| Boot and shell | The QEMU menu accepts Try and the documented diskless VM reaches HB Lair. Captures are from the guest display. | Check other BIOS implementations, keyboards, themes and narrow displays. |
| Installation | Read both prepared images and a freshly installed native disk directly. The installed kernel and its sector padding matched the optical source. The native target booted without the CD and ran a program. | Complete the entire capacity, cancellation, reinstall and I/O error matrix on the final commit. |
| HBFS | The host checksum, extent and journal suites passed 29, 15 and 11 checks respectively. Plain v3 and v4 remained readable. Both legacy encrypted markers were refused without disk changes. | Repeat full repair and disk-fault suites against the branch head. |
| Encrypted data | Disposable v4 format, header CRC, plaintext marker absence, missing and wrong keys, host-tool refusal, correct-key replay of a damaged directory sector, clean reboot and long label passed. | See [limits](HBFS-16.1.md). Keep this feature experimental. |
| Runtime and ABI | Command table, constants, generated syscall tables, 210 syscall numbers, permissions, sample catalog, package handling and C module checks passed. | Run active task, memory, networking, SMP, two-VM and long-duration containment tests. The C module occupied 126,480 of 131,072 bytes. Only 4,592 bytes remain in that slot. Watch the size before adding kernel features. |
| Documentation | Checked local links, version strings, feature counts, geometry, examples and image-specific file lists. Updated clone, issue and private disclosure links. | Review individual application tutorials against their own binaries. |
| Hardware | The reference is an emulated BIOS x86 machine. | No physical install, new thermal test or real-device qualification was performed. |

## Release priorities

1. **Data safety.** Key input is visible, XTS does not authenticate data, and some metadata is plain. Keep real secrets and user data off this branch. Test interrupted formatting, encrypted snapshots and concurrent writers separately. One simulated journal interruption cannot establish general power-loss safety.
2. **Installation integrity.** Freeze each ISO during tests. A local comparison failed while its source path was rebuilt. The repeat with a fixed ISO passed installation, byte comparison and standalone boot. Use separate candidate names. A scratch ISO at the published pathname correctly failed the missing-manifest check. Moving that lab artifact aside allowed the lifecycle suite to pass without bypassing verification.
3. **System reliability.** The repository scorecard has ten passing and four partial rows. The partial rows cover extended process containment, hardware detection and power management, failure recovery, and multimedia. This measures recorded capabilities, not fresh tests of every subsystem.
4. **Maintenance.** The package tool produced unused-function warnings for version checks, dependency sorting and hashing on this compiler. Review those call sites separately. EHCI hot-plug and debugger retransmission remain incomplete in source.

## Reproduce

Use an isolated checkout. Keep the candidate ISO separate from any published image. Build tools and profiles are described in [INSTALL.md](INSTALL.md).

```sh
make lint
make -j5 all live LIVE_ISO=trial.iso iso-lite iso
python3 tests/check_media_files.py mellivora-install.img mellivora-install-lite.img
python3 tests/test_iso.py --end-to-end
python3 tests/test_live.py --iso trial.iso
python3 tests/test_install.py --iso trial.iso
bash tests/test_crypt.sh mellivora-install-lite.img
make check-strict
```

For fresh CI results see [Actions](https://github.com/HoneyBadgerUniverseLLC/Mellivora_OS/actions). Match the run commit to the branch before relying on the result.

## Release automation

The 16.0.0 packaging run failed on duplicate release assets after successful image tests. The 16.1 uploader compares the SHA-256 digest of every expected existing asset, uploads only missing assets, and verifies the final complete set. A differing or unverifiable asset fails closed; it is never deleted or overwritten. Cross-toolchain images can differ even for the same source. A maintainer must investigate any mismatch separately. Release jobs for the same tag are serialized. No change to the published 16.0.0 tag or files is required.
