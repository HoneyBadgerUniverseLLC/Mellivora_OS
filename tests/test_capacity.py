#!/usr/bin/env python3
"""Variable-capacity installation matrix (Phase 03/06 gate).

Installs onto sparse disks of representative sizes and asserts the outcome the
payload actually requires - never a hard-coded 2 GiB assumption. Each successful
size is installed, verified, booted with the media removed, and made to run a
native program. The insufficient size is refused before any write; the
over-ceiling size installs at the disclosed 2 GiB ceiling.

Usage:
    tests/test_capacity.py [--iso FILE] [--only SIZE_MIB] [--keep]

Env:
    CAPACITY_ALLOW_SKIP=1  exit 0 instead of failing when QEMU is missing.
"""

from __future__ import annotations

import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_install as ti  # noqa: E402

# Use the image builder's independently maintained geometry constants, not
# the installer verdict, to calculate the payload boundary. Every file uses
# at least one whole allocation block; directories use fixed-size runs.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from populate import (BLOCK_SIZE, HBFS_DATA_START, HBFS_JOURNAL_BLOCKS,
                      HBFS_SUBDIR_BLOCKS, SECTORS_PER_BLOCK, SECTOR_SIZE)

MIB = 1024 * 1024
FIXED_SIZES = (17, 18, 23, 64, 128, 256, 512, 768, 1024, 2048, 2050)


def required_bytes(archive: bytes) -> int:
    """Determine the minimum disk bytes from the actual on-disc MVAR."""
    if len(archive) < 12 or archive[:4] != b"MVAR":
        raise AssertionError("invalid live archive header")
    count = struct.unpack_from("<I", archive, 4)[0]
    if not 0 < count <= 4096:
        raise AssertionError("invalid live archive entry count")
    pos = 12
    blocks = HBFS_JOURNAL_BLOCKS
    files = []
    for _ in range(count):
        if pos + 16 > len(archive):
            raise AssertionError("truncated live archive entry")
        parent, name, kind, reserved, size, unused, offset = struct.unpack_from(
            "<BBBBIII", archive, pos)
        pos += 16
        end = pos + parent + name + 2
        if (end > len(archive) or not parent or not name
                or archive[pos + parent] != 0 or archive[end - 1] != 0):
            raise AssertionError("invalid live archive entry strings")
        if reserved or unused:
            raise AssertionError("nonzero live archive reserved field")
        pos = end
        if kind == 0:
            if size or offset:
                raise AssertionError("directory has file data")
            blocks += HBFS_SUBDIR_BLOCKS
        elif kind == 1:
            if offset > len(archive) or size > len(archive) - offset:
                raise AssertionError("live archive file data outside archive")
            files.append((offset, size))
            blocks += max(1, (size + BLOCK_SIZE - 1) // BLOCK_SIZE)
        else:
            raise AssertionError("unknown live archive entry type")
    if not files or any(offset < pos for offset, _ in files):
        raise AssertionError("live archive payload overlaps manifest or is empty")
    # The installer also enforces a small minimum data area, including journal.
    minimum = HBFS_DATA_START + HBFS_JOURNAL_BLOCKS * SECTORS_PER_BLOCK + 256
    required = HBFS_DATA_START + blocks * SECTORS_PER_BLOCK
    return max(minimum, required) * SECTOR_SIZE


def capacity_matrix(iso: Path, workdir: Path):
    archive = workdir / "LIVE.ARC"
    subprocess.run(["xorriso", "-osirrox", "on", "-indev", str(iso),
                    "-extract", "/LIVE.ARC", str(archive)],
                   check=True, capture_output=True)
    required = required_bytes(archive.read_bytes())
    smallest = (required + MIB - 1) // MIB
    if not 1 < smallest <= 2048:
        raise AssertionError(f"payload cannot be qualified at the 2 GiB ceiling: {required}")
    print(f"  actual archive requires {required} bytes; "
          f"smallest whole-MiB disk is {smallest} MiB")
    sizes = sorted(set(FIXED_SIZES) | {smallest - 1, smallest})
    matrix = []
    for size in sizes:
        if size < smallest:
            expectation = "refuse"
        elif size == 2050:
            expectation = "install-oversize"
        else:
            expectation = "install"
        if size == smallest - 1:
            label = f"insufficient-{size}MiB"
        elif size == smallest:
            label = f"smallest-{size}MiB"
        else:
            label = f"{size}MiB"
        matrix.append((label, size, expectation))
    return matrix


def _install_and_boot(iso: Path, tmp: str, target: Path, expect_oversize: bool) -> None:
    """Install onto target, verify, then boot the installed disk alone."""
    proc, ser_path, mon_path = ti._boot(iso, tmp, target)
    try:
        ser = ti.SerialConsole(ser_path)
        mon = ti.Monitor(mon_path)
        ti._wait_boot(ser, proc, mon)
        ti._run_install(ser, mon, "2")
        if expect_oversize:
            if not ti._wait_serial(ser, "INSTALL_NOTE", 60):
                raise AssertionError("over-ceiling install did not disclose the surplus")
        if not ti._wait_serial(ser, "INSTALL_VERIFIED", 180):
            raise AssertionError("install did not verify: " + ser.text()[-4000:])
    finally:
        proc.terminate()
        proc.wait(timeout=10)

    if not ti._boot_magic(target):
        raise AssertionError("installed disk has no boot signature")

    proc, ser, mon = ti._boot_installed_alone(target, tmp, "cap")
    try:
        out = ti._drive(ser, mon, "banner LIVE", "Mellivora don't care", wait=10)
        if "Mellivora don't care" not in out:
            raise AssertionError("installed program did not run")
    finally:
        proc.terminate()
        proc.wait(timeout=10)


def run_one(iso: Path, tmp: str, label: str, size_mib: int, expectation: str) -> None:
    print(f"  capacity: {label} ...", end=" ", flush=True)
    target = ti._blank(tmp, f"{label}.img", size_mib)
    if expectation == "refuse":
        before = ti._sha256(target)
        proc, ser_path, mon_path = ti._boot(iso, tmp, target)
        try:
            ser = ti.SerialConsole(ser_path)
            mon = ti.Monitor(mon_path)
            ti._wait_boot(ser, proc, mon)
            ti._run_install(ser, mon, "2")
            if not ti._wait_serial(ser, "INSTALL_FAIL: disk too small", 60):
                raise AssertionError("insufficient disk was not refused: " + ser.text()[-2000:])
        finally:
            proc.terminate()
            proc.wait(timeout=10)
        if ti._sha256(target) != before:
            raise AssertionError("refused install modified the disk")
        if ti._boot_magic(target):
            raise AssertionError("refused install left a boot signature")
        print("PASS  (refused, disk untouched)")
        return

    _install_and_boot(iso, tmp, target, expectation == "install-oversize")
    print("PASS")


def main() -> int:
    args = sys.argv[1:]
    iso = Path(args[args.index("--iso") + 1] if "--iso" in args else ti.ISO)
    only = None
    if "--only" in args:
        only = int(args[args.index("--only") + 1])

    if not iso.is_file():
        print(f"FAIL  {iso} not found (run make live first)")
        return 1

    try:
        ti.find_qemu()
    except SystemExit:
        if os.environ.get("CAPACITY_ALLOW_SKIP") == "1":
            print("SKIP  capacity matrix: no QEMU found")
            return 0
        print("FAIL  capacity matrix: no QEMU found")
        return 1

    workdir = Path(tempfile.mkdtemp(prefix="mellivora-capacity-"))
    try:
        matrix = capacity_matrix(iso, workdir)
        if only is not None and only not in {size for _, size, _ in matrix}:
            raise AssertionError(f"--only {only} does not select a capacity case")
        for label, size_mib, expectation in matrix:
            if only is not None and size_mib != only:
                continue
            run_one(iso, str(workdir), label, size_mib, expectation)
    finally:
        if "--keep" in args:
            print(f"  kept {workdir}")
        else:
            shutil.rmtree(workdir, ignore_errors=True)

    print()
    print("capacity: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
