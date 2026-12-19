"""Exercise the opt-in v4 format on disposable QEMU media."""
from test_crypt_retirement import (KEY, SB, ROOT, digest, fixture, guest, populate)
from pathlib import Path
import sys
import tempfile
import struct
import subprocess

PROBE = "HELLOMARKER1234"
ADD = f"key add volkey {KEY}"
OPEN = "crypt unlock volkey"


def main():
    with Path(sys.argv[1]).open("rb") as stream:
        boot = stream.read(SB)
    with tempfile.TemporaryDirectory() as d:
        work = Path(d)
        disk = work / "v4.img"
        fixture(disk, boot, 4)
        original_size = disk.read_bytes()[SB+8:SB+12]
        guest(disk, work, "create", ADD, "--then", "crypt format volkey confirm",
              "--then", "crypt status", "--then", "write probe.txt", "--then", PROBE,
              "--then", "", "--then", "cat probe.txt", "--expect", "Saved.",
              "--expect", "crypt: volume formatted with AES-256-XTS",
              "--expect", PROBE, "--reject", "Write error!", "--wait", "20")
        data = disk.read_bytes()
        sb = data[SB:SB+512]
        assert PROBE.encode() not in data
        assert struct.unpack_from("<II", sb) == (populate.HBFS4_MAGIC, 4)
        assert sb[60] & 8 and sb[128:132] == bytes([1, 0, 0, 0])
        assert sb[140:156] == b"volkey".ljust(16, bytes(1))
        assert int.from_bytes(sb[76:80], "little") == populate.superblock_checksum(sb)
        print("PASS encrypted v4 format, header CRC and raw marker check", flush=True)
        assert sb[8:12] == original_size
        # Simulate loss of power after overwriting one directory sector
        # but before committing. Only a successful unlock may undo it.
        root = populate.HBFS_ROOT_DIR_START * 512
        journal = populate.HBFS_DATA_START * 512
        saved = data[root:root+512]
        dirty = bytearray(sb)
        epoch = 12345
        struct.pack_into("<II", dirty, 40, 1, 2)
        struct.pack_into("<I", dirty, 56, epoch)
        struct.pack_into("<I", dirty, 76, populate.superblock_checksum(dirty))
        header = struct.pack("<5I", 0x4A524E4C, 1, root//512, epoch, populate.crc32c(saved))
        with disk.open("r+b") as stream:
            stream.seek(SB)
            stream.write(dirty)
            stream.seek(journal)
            stream.write(header.ljust(512, bytes(1)) + saved + bytes(512))
            stream.seek(root)
            stream.write(bytes(512))
        before = digest(disk)
        for flags in ([], ["--complain"]):
            r = subprocess.run([sys.executable, str(ROOT / "tools/fsck_hbfs.py"),
                                str(disk), *flags], capture_output=True, text=True)
            assert r.returncode and "encrypted HBFS volume refused" in r.stdout, r
        try:
            populate.FSImage(str(disk))
        except SystemExit as exc:
            assert "encrypted HBFS volume refused" in str(exc)
        else:
            raise AssertionError("encrypted image accepted")
        assert digest(disk) == before
        guest(disk, work, "locked", "crypt status", "--then", "cat probe.txt",
              "--expect", "key 'volkey' - locked", "--reject", PROBE)
        assert digest(disk) == before
        guest(disk, work, "wrong", "key add volkey " + "AB"*32, "--then", OPEN,
              "--expect", "crypt: the volume did not open with that key", "--reject", PROBE)
        assert digest(disk) == before
        print("PASS host, missing and wrong key refusals byte-identical", flush=True)
        guest(disk, work, "unlock", ADD, "--then", OPEN, "--then", "cat probe.txt",
              "--expect", "crypt: volume unlocked", "--expect", PROBE)
        restored = disk.read_bytes()
        assert restored[root:root+512] == saved
        assert restored[SB+40:SB+48] == bytes(8)
        assert restored[SB+128:SB+156] == sb[128:156]
        print("PASS keyed journal recovery, restored directory and file read", flush=True)
        guest(disk, work, "again", ADD, "--then", OPEN, "--then",
              "label SAFE-V4-LONG-LABEL-123456", "--then", "cat probe.txt",
              "--expect", "Label set: SAFE-V4-LONG-LABEL-123456", "--expect", PROBE)
        assert disk.read_bytes()[SB+128:SB+156] == sb[128:156]
        print("PASS clean reboot, long label and cipher metadata", flush=True)


if __name__ == "__main__":
    main()
