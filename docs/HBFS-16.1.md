# HBFS v4 opt-in data encryption

**Development experiment for disposable VM disks only.** The ordinary installer and formatter create plain v4 filesystems. There is no in-place conversion. Published 16.0.0 cannot open these encrypted disks.

| Disk | 16.1 development behavior |
| --- | --- |
| Plain v3 | Keeps its layout. The experimental format command refuses it. |
| Legacy encrypted v3 | Refused before replay. Preserve the original and use the matching older software on a copy. |
| Plain v4 | Normal mount. Only an explicit, confirmed encrypted format opts in. |
| Encrypted v4 | A matching named key is required before journal replay and mounting. Host population and filesystem checking refuse the encrypted disk. |

## Reproduce safely

Run `make check-crypt CHECK_ALLOW_SKIP=0` from a development checkout. The tests construct temporary disks and use public dummy keys. The test image supplies the boot code. The normal installer does not offer an encryption choice.

For manual lab work first clone a **throwaway** VM disk. In the guest, `crypt status` reports the state. A root user can use `key add NAME HEX` with a short name and exactly 64 hexadecimal digits. This is raw test key material. Typing it can expose it on screen, serial output and recordings. Never type a real secret into this interface.

**Destructive step.** On an eligible mounted, writable plain v4 test volume, `crypt format NAME confirm` replaces the filesystem, including applications and documents. It does not preserve files or securely erase old sectors. A volume with a live snapshot is refused. Keep an independent backup.

After restarting, add the same test key under the same name and run `crypt unlock NAME`. A wrong key leaves the disk locked. To replace an incorrect store entry use `key del NAME` before adding it again. Losing the key means losing access. Deleting the store entry does not relock an already mounted volume.

## Format and recovery

The v4 feature word at byte 60 uses bit 3 for encryption. The label occupies bytes 80–111 and the snapshot pointer starts at 112. The algorithm identifier at 128, eight-byte key check at 132 and 16-byte name field at 140 are covered by the superblock CRC. The formatter prepares the fields before its first header write and checks the complete header on readback.

AES-256-XTS transforms whole 4 KiB units after the journal. Boot sectors, superblock, allocation bitmap, root directory and journal area remain outside the transform. Names and allocation details can be visible. There is no authenticated storage or guarantee of protection against tampering. Clean shutdown, separate backups and disposable media remain essential.

[Guest tests](../tests/test_crypt_v4.py) simulate a lost directory-sector write with a dirty journal, check byte-identical refusal and verify recovery with the matching key. One constructed interruption does not cover every write boundary. Encrypted snapshots, power loss during formatting, key lifecycle, concurrent I/O and physical devices need further qualification.
