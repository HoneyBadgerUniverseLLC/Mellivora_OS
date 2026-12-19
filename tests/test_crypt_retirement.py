"""Legacy encrypted v3 formats must refuse mount and remain untouched.

Fixtures are independently constructed v3 headers with opaque payload sectors;
they exercise refusal before interpreting the payload, not AES correctness.
The opt-in v4 round trip runs separately in test_crypt_v4.py.
"""
import hashlib
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import populate

MARK = "RETIREMENT_PLAINTEXT_PROBE"
REFUSAL = "HBFS: encrypted volume refused; not mounted"
REFUSED = "crypt: the format failed"
KEY = "000102030405060708090A0B0C0D0E0F101112131415161718191A1B1C1D1E1F"
SB = populate.HBFS_SUPERBLOCK_LBA * 512


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def fixture(path, boot, version):
    with path.open("wb") as stream:
        stream.truncate(24 * 1024 * 1024)
        stream.write(boot)
    fs = populate.FSImage(str(path), version=version)
    fs.add_file("keep.txt", MARK.encode())
    fs.finalize()
    if version == 3:
        # Plain v3 labels may occupy the legacy cipher offset with ASCII.
        with path.open("r+b") as stream:
            stream.seek(SB + 80)
            stream.write(b"ordinary long volume label".ljust(32, b"\0"))


def guest(image, work, name, *args):
    log = work / (name + ".log")
    cmd = [sys.executable, str(ROOT / "tools/qemu_drive.py"), str(image),
           *args, "--require-shell-ready", "--timeout",
           os.environ.get("CRYPT_TIMEOUT", "180"), "--out", str(log)]
    result = subprocess.run(cmd, capture_output=True, text=True,
                            timeout=int(os.environ.get("CRYPT_TIMEOUT", "180")) + 240)
    if result.returncode:
        raise AssertionError(result.stdout + result.stderr +
                             (log.read_text(errors="replace") if log.exists() else ""))
    return log.read_text(errors="replace")


def main():
    image = Path(sys.argv[1]).resolve()
    if not image.is_file():
        raise SystemExit(f"Missing boot image: {image}")
    if not (os.environ.get("QEMU") or shutil.which("qemu-system-x86_64") or
            shutil.which("qemu-system-i386") or
            (Path.home() / ".local/bin/qemu-system-x86_64").exists()):
        if os.environ.get("CRYPT_ALLOW_SKIP") == "1":
            print("SKIP: QEMU unavailable")
            return
        raise SystemExit("QEMU unavailable")
    with image.open("rb") as stream:
        boot = stream.read(SB)
    assert len(boot) == SB
    with tempfile.TemporaryDirectory(prefix=".crypt-retirement-", dir=image.parent) as d:
        work = Path(d)
        for version in (3, 4):
            plain = work / f"plain-v{version}.img"
            fixture(plain, boot, version)
            subprocess.run([sys.executable, str(ROOT / "tools/fsck_hbfs.py"),
                            str(plain), "--strict"], check=True)
            log = guest(plain, work, f"plain-{version}", f"key add volkey {KEY}",
                        "--then", "crypt format volkey cancel",
                        "--then", "cat keep.txt", "--expect", MARK)
            expected = REFUSED if version == 3 else "this destroys the volume"
            assert "key: stored" in log and expected in log, log
            print(f"PASS normal v{version}: mounted, file readable, unconfirmed format harmless", flush=True)

        for kind in ("feature", "legacy"):
            disk = work / f"encrypted-{kind}.img"
            fixture(disk, boot, 3)
            with disk.open("r+b") as stream:
                stream.seek(SB + 48)
                stream.write(struct.pack("<I", 4 if kind == "feature" else 0))
                stream.seek(SB + 96)
                stream.write(struct.pack("<I", 0 if kind == "feature" else 1))
                # Dirty journal: mounting/replay is forbidden before examining
                # the payload or journal. A digest detects any attempted writes.
                stream.seek(SB + 40)
                stream.write(struct.pack("<I", 1))
                stream.seek((populate.HBFS_DATA_START + 40) * 512)
                stream.write(bytes(range(256)) * 16)
            before = digest(disk)
            for flags in ([], ["--complain"]):
                result = subprocess.run(
                    [sys.executable, str(ROOT / "tools/fsck_hbfs.py"), str(disk), *flags],
                    capture_output=True, text=True)
                assert result.returncode and "encrypted HBFS volume refused" in result.stdout
                assert digest(disk) == before
            try:
                populate.FSImage(str(disk))
            except SystemExit as exc:
                assert "encrypted HBFS volume refused" in str(exc)
            else:
                raise AssertionError("host populator accepted encrypted volume")
            assert digest(disk) == before

            log = guest(disk, work, kind, "cat keep.txt", "--then",
                        f"key add volkey {KEY}", "--then", "crypt status",
                        "--then", "crypt format volkey confirm", "--then",
                        "crypt unlock volkey", "--expect", REFUSED, "--reject", MARK)
            assert REFUSAL in log, log
            assert "key: stored" in log, log
            assert digest(disk) == before, "refused image was modified"
            print(f"PASS {kind}: kernel, fsck and populator refused; byte-identical", flush=True)
    print("PASS legacy encrypted-volume refusal and normal v3/v4 compatibility")


if __name__ == "__main__":
    main()
