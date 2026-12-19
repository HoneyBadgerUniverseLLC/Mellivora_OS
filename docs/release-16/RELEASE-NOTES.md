# Mellivora/OS 16.0.0

A shell-first release of the independent 32-bit x86 hobby OS, with
storage and kernel reliability corrections. It retains the HB Lair
shell, standalone graphics, native applications and development tools.
Burrows is archived in Experiment/Burrows and is not built.

## Included

- HBFS v4 for fresh unencrypted images and installations; existing v3
  plain volumes are preserved. Experimental volume encryption is retired to
  Experiment/Encryption; encrypted media is refused without mounting. No automatic
  conversion. Permission and extended-attribute changes preserve v4 metadata.
- Segment handling on interrupt entry, task-slot recycling for blocked
  waitpid and thread join/detach, and rejection of invalid wait targets.
- Aligned embedded C module and boot gate that requires complete session
  and service-manager initialization.
- Initial fail-stop diagnostics for unrecoverable supervisor faults
  (serial context, no filesystem write); not a full crash dump or
  coordinated multicore panic stop.
- Practical user guide and extensive technical reference linked from README.

## Qualification evidence and limits

The Intel MacBook Pro is the primary x86 lab. The December 17 candidate
24271c1 passed practical TCG/KVM boot, shell, graphics, live, installation,
keyboard, repeated threads and cross-process object checks. The
later 78dfc57 passed fresh v4 metadata operations and v3 compatibility
on the Pro, after the earlier metadata regression. The recovery commit
7a0b157 passed forced ring-0 exception/page fault, task-local user fault,
copy-on-write and strict filesystem checks in a single-vCPU lab. The
source freeze retains that recovery increment and excludes b859013
(F8 maintenance mode, whose initial trial failed). Earlier long-duration
or strict-suite evidence does not qualify the final image by itself.

See [practical qualification](CODE-RED-20261217.md),
[recovery evidence](RECOVERY-20261217.md), [previous endurance](WAITPID-ENDURANCE-20261216.md)
and [known issues](../KNOWN_ISSUES.md). Final package checks and exact
hashes are recorded separately when produced.

## Install and upgrade

Start with [User guide](../USER_GUIDE.md) and [Installation](../INSTALL.md).
Use a BIOS-compatible x86 VM with a blank disposable disk or Try from a
Live ISO. Verify attached package hashes, save the previous VM and
all data, and never select a physical host disk. Existing v3 systems
remain v3; there is no automatic upgrade/conversion. After live testing
or installation, eject the optical disc and boot the VM's disk.
Physical PC installation is not qualified. HBFS v5, F8 maintenance mode,
modern web browsing and a production graphical desktop are not included.

Rollback: retain the previous disk image/snapshot and matching 15.2.0
media; restore the original separate VM image, rather than overwriting
a newer volume. A source change cannot recover lost data.

[User guide](../USER_GUIDE.md) | [Technical guide](../TECHNICAL_REFERENCE.md)
