# Your first Mellivora/OS session

## Choose the right download

[Stable 16.0.0 downloads](https://github.com/HoneyBadgerUniverseLLC/Mellivora_OS/releases/tag/v16.0.0) use the earlier welcome screen. The HB graphic and optional v4 encryption are 16.1 development changes.

| File | Use it for |
| --- | --- |
| `mellivora-live.iso` | Try the OS in memory or install files onto a blank virtual disk. Start here. |
| `mellivora.iso`, `mellivora-lite.iso` | Copy a prepared filesystem image onto a virtual disk. Lite uses a smaller payload. |
| `mellivora-live-usb.img` | BIOS USB testing. Leave physical drives disconnected for a first session. |
| `SHA256SUMS` | Compare the checksum for the exact file downloaded, including its extension. |

Download the Live ISO and its matching `.sha256` file into the same folder. In that folder run `shasum -a 256 -c mellivora-live.iso.sha256` on macOS or `sha256sum -c mellivora-live.iso.sha256` on Linux. Stop if verification fails.

## Try it without a disk

With QEMU installed, run this in the host terminal. Use x86 emulation on Apple Silicon.

```sh
qemu-system-i386 -machine pc -cpu qemu32,family=15,model=2,stepping=7 -m 512 -nic none -boot d -cdrom mellivora-live.iso
```

![The 16.1 live boot menu with the HB mark and four choices](screens/live-menu.png)

Choose **1. Try**. At the `Lair:/>` prompt enter one command at a time.

```text
ver
help
dir /bin
dir /games
neofetch
```

![HB Lair after booting the 16.1 live image in QEMU](screens/hb-lair.png)

Try `write trip.txt`, enter a sentence and finish with a blank line. Read it with `cat trip.txt`. A live session uses RAM. Shutting down discards your note.

## Keep your work

Close the first VM. In an **empty host directory** containing the ISO, create a new virtual disk once. The first command refuses to reuse the example filename. Keep host disks and other VM disks disconnected.

```sh
test ! -e mellivora-lab.qcow2 && qemu-img create -f qcow2 mellivora-lab.qcow2 512M
```

Continue only if a new disk was created.

```sh
qemu-system-i386 -machine pc -cpu qemu32,family=15,model=2,stepping=7 -m 512 -nic none -boot d -cdrom mellivora-live.iso -drive file=mellivora-lab.qcow2,format=qcow2,if=ide
```

Choose **2. Install**. Check that the selected destination is the new 512 MiB disk. **Erase and Install destroys its contents.** Press Esc if anything looks wrong. Wait for verification, shut down, then boot the disk alone.

```sh
qemu-system-i386 -machine pc -cpu qemu32,family=15,model=2,stepping=7 -m 512 -nic none -boot c -drive file=mellivora-lab.qcow2,format=qcow2,if=ide
```

Create a note, shut down cleanly and boot the same disk again to check persistence. Copy the powered-off image before experimenting with storage.

## If something goes wrong

| Symptom | What to check |
| --- | --- |
| Boot menu returns | Eject the ISO or use option 4 on the optical menu. |
| No bootable device | Select legacy BIOS, an x86 CPU and the intended optical or IDE device. |
| Keys do nothing | Focus the VM and try its emulated PS/2 keyboard. |
| A file disappeared | Check whether the previous session used Try and whether this is the same VM disk. |
| HBFS refuses the disk | Stop. Preserve the image and identify its format. Never format it to unlock it. |

For an issue report, include the version, exact media filename, emulator version, selected boot option and last visible message. Remove keys and personal data from logs and screenshots.
