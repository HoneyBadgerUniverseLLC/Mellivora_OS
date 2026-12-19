# Mellivora/OS documentation

Use the [stable documentation](https://github.com/HoneyBadgerUniverseLLC/Mellivora_OS/tree/v16.0.0/docs) with the published 16.0.0 media. This branch describes 16.1 development.

## Using the system

1. [Pick an image and boot a VM](FIRST_BOOT.md). Start without a disk, then decide whether to install.
2. [Learn HB Lair](USER_GUIDE.md). Look up keys, paths, redirection and file operations.
3. [Work through the tutorial](TUTORIAL.md). Create a file, run a game, edit a program and try a script.
4. [Check known issues](KNOWN_ISSUES.md) before testing new hardware. [Networking](NETWORKING_GUIDE.md) and [remote access](REMOTE_ACCESS.md) are optional lab topics.

## Creating programs

Start with [the sample catalog](SAMPLES.md) and [programming guide](PROGRAMMING_GUIDE.md). Use the [API reference](API_REFERENCE.md) for calling conventions and the [generated syscall table](syscalls.md) for numbers. See [universal applications](UNIVERSAL_APPS.md) for shared source and [the application catalog](APP_ECOSYSTEM.md) for packaging.

## Working on the kernel

| Question | Read | Inspect |
| --- | --- | --- |
| What happens between BIOS and the prompt? | [Build and boot](INSTALL.md) | [Loader](../stage2.asm), [kernel entry](../kernel.asm), [shell](../kernel/shell.inc) |
| How do tasks share a machine? | [Technical reference](TECHNICAL_REFERENCE.md) | [Scheduler](../kernel/sched.inc), [syscalls](../kernel/syscall.inc) |
| Where do disk writes go? | [Storage](spec/STORAGE.md), [v4 encryption](HBFS-16.1.md) | [HBFS](../kernel/hbfs.inc), [block cache](../kernel/blkcache.inc), [ATA](../kernel/ata.inc) |
| How do installed files get selected? | [Live installer](LIVE_INSTALL_DESIGN.md), [media lifecycle](LIVE_ISO_LIFECYCLE.md) | [Image builder](../populate.py), [live archive](../tools/build_live_archive.py) |

## Evidence and plans

[16.0 release record](release-16/RELEASE-NOTES.md) and [15.2 qualification](release-15.2.0/QUALIFICATION.md) describe their respective builds. The [roadmap](ROADMAP.md) and [specifications](spec/) include future work. Check the [changelog](../CHANGELOG.md) and [branch assessment](ASSESSMENT-16.1.md) for present scope.
