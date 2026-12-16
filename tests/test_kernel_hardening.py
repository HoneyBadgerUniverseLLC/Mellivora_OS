#!/usr/bin/env python3
"""Repeat active kernel and HBFS workloads on fresh disposable disk copies."""
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True, timeout=300)


def main():
    source = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "mellivora.img"
    for profile in ("p4", "p4-noapic"):
        with tempfile.TemporaryDirectory(prefix="kernel-hardening-") as temp:
            disk = Path(temp) / "test.img"
            if sys.platform == "darwin":
                if subprocess.run(["cp", "-c", str(source), str(disk)]).returncode:
                    run("cp", str(source), str(disk))
            else:
                run("cp", "--reflink=auto", "--sparse=always", str(source), str(disk))
            def fsck():
                run(sys.executable, str(ROOT / "tools/fsck_hbfs.py"), str(disk), "--strict")
            fsck()
            for cycle in range(2):
                print(f"=== {profile}: active cycle {cycle + 1} ===", flush=True)
                run(sys.executable, str(ROOT / "tools/qemu_drive.py"), str(disk),
                    "segment_test", "--then", "cow_test", "--then", "fs_meta_test",
                    "--then", "hello", "--expect", "SEGMENT_OK", "--expect", "COW_OK",
                    "--expect", "FS_META_OK", "--expect", "Hello, World!",
                    "--reject", "SEGMENT_FAIL", "--reject", "COW_FAIL", "--reject",
                    "FS_META_FAIL", "--timeout", "90", "--wait", "30", "--profile", profile)
                fsck()
    print("PASS: active kernel workload and HBFS integrity across APIC and PIC")
    return 0


if __name__ == "__main__":
    sys.exit(main())
