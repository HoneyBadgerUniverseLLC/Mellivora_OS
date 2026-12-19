# Mellivora/OS 16 — Magnum Opus

Open [Mellivora-16.code-workspace](../../Mellivora-16.code-workspace) on
`development/mellivora-16`. The current target is 32-bit x86. The version
label stays at 15.2.0 while 16 is in development.

## Build, boot and test

| In VS Code | What happens |
| --- | --- |
| **⇧⌘B** on Mac or **Ctrl+Shift+B** elsewhere | Runs `make full` to build and populate the bootable image. |
| **Tasks: Run Task** → **16: build and boot QEMU (discard guest writes)** | Builds, then starts QEMU with a temporary disk overlay. Quit QEMU to discard guest changes. |
| **Tasks: Run Test Task** | Builds, then runs boot and shell-scope checks. |
| **Tasks: Run Task** → **16: documentation and status** | Checks docs and version consistency, then displays Git status and the acceptance ledger. |

The build can regenerate `mellivora.img`. Keep any guest data you want to
retain in a separate image. Close the running VM before rebuilding.
The original **Run Mellivora OS (QEMU)** task writes to the working image.

## Shell-first qualification

Burrows was retired by owner decision on December 15, 2026. The source
is preserved in [Experiment/Burrows](../../Experiment/Burrows/README.md).
Qualify HB Lair, sessions, filesystem, command-line programs and standalone
graphics. The old desktop acceptance results are historical only.

## Current lab

The Mac Studio is the development host; the Intel MacBook Pro running
Debian is the primary x86_64 QEMU/KVM qualification host. The Dell was
decommissioned on December 17, 2026. Its earlier test records are
historical evidence, not an active physical-boot requirement.
