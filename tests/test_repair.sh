#!/usr/bin/env bash
#
# test_repair.sh - a deliberately corrupted volume, repaired from the shell.
#
# The wave's exit criterion is "a deliberately corrupted volume repaired from
# the recovery console". This corrupts a *copy* of the image in the three ways
# a volume really goes wrong, and proves the three things that must then hold:
#
#   1. `repair` finds every fault and does not call the volume clean;
#   2. `repair fix` repairs the allocation and says so;
#   3. the offline checker (tools/fsck_hbfs.py) agrees afterwards, and the
#      files that were there before still read back.
#
# The faults, applied straight to the bitmap the way a lost write would:
#   * a block a file needs is marked free  -> the next allocation would hand it
#     to someone else (the dangerous one);
#   * a block nothing references is marked used -> a leak;
#   * the superblock's free count no longer matches the bitmap.
#
# Usage: tests/test_repair.sh [image]
#
# Exits 0 when the volume is found, fixed and verified, 1 otherwise.

set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMAGE="${1:-${ROOT}/mellivora.img}"
DRIVE="$ROOT/tools/qemu_drive.py"
FSCK="$ROOT/tools/fsck_hbfs.py"

fail() { printf '  FAIL  %s\n' "$*" >&2; exit 1; }

[ -f "$IMAGE" ] || fail "repair: no disk image at $IMAGE (run 'make full' first)"
[ -f "$DRIVE" ] || fail "repair: $DRIVE is missing"
[ -f "$FSCK" ] || fail "repair: $FSCK is missing"

if [ -n "${REPAIR_EVIDENCE_DIR:-}" ]; then
    work="$(mktemp -d "${REPAIR_EVIDENCE_DIR%/}/repair.XXXXXX")"
    echo "repair evidence: $work"
else
    work="$(mktemp -d)"
    trap 'rm -rf "$work"' EXIT
fi
drive() {
    if ! python3 "$DRIVE" "$@" >"$work/driver.log" 2>&1; then
        tail -30 "$work/driver.log" >&2
        return 1
    fi
}
# One image copy at a time: the image is 2 GB, /tmp is a tmpfs, and two copies
# side by side is how this gate ran out of space.
copy="$work/img"
cp "$IMAGE" "$copy"

# The three faults. Block numbers are data-area relative, which is what the
# bitmap indexes.
#
# Select an actual file-owned block near the end of the allocation set,
# not arbitrary set bits (including v4 checksum bytes). Check and fix run
# on independent copies of the same injected state, because boot-time
# settings writes can otherwise consume the deliberately freed block.
inject() {
python3 - "$copy" "$ROOT" <<'PYREPAIR'
import struct, sys
from pathlib import Path
path, root = sys.argv[1:]
sys.path.insert(0, root)
sys.path.insert(0, str(Path(root) / "tools"))
import populate
from fsck_hbfs import Fsck, v4_checksum_report

# Only the valid data-area allocation domain is meaningful. HBFS v4
# stores a checksum in the bitmap trailer; neither that trailer nor
# bits beyond total_blocks are live file allocations.
check = Fsck(path)
if check.run():
    raise SystemExit("repair fixture: invalid starting volume: " +
                     "; ".join(check.errors[:5]))
total = check.total_blocks
journal = populate.HBFS_JOURNAL_BLOCKS
live = max((b for b, owner in check.claims.items()
            if journal <= b < total and check.bitmap_bit(b)
            and owner.startswith("/") and not owner.endswith("/")), default=-1)
if live < journal:
    raise SystemExit("repair fixture: no allocated file data")
leak = next((b for b in range(total - 1, journal - 1, -1)
             if not check.bitmap_bit(b) and b not in check.claims), -1)
if leak < journal:
    raise SystemExit("repair fixture: no free unowned data block")

def set_bit(buf, block, value):
    byte, bit = block >> 3, block & 7
    if value:
        buf[byte] |= 1 << bit
    else:
        buf[byte] &= ~(1 << bit)

SEC = populate.SECTOR_SIZE
with open(path, "r+b") as img:
    img.seek(populate.HBFS_SUPERBLOCK_LBA * SEC)
    superblock = bytearray(img.read(SEC))
    img.seek(populate.HBFS_BITMAP_START * SEC)
    bitmap = bytearray(img.read(populate.HBFS_BITMAP_SIZE))
    set_bit(bitmap, live, 0)
    set_bit(bitmap, leak, 1)
    allocated = sum((bitmap[b >> 3] >> (b & 7)) & 1
                    for b in range(total))
    bad_free = total - allocated + 7
    if bad_free > total:
        raise SystemExit("repair fixture: insufficient allocated blocks")
    struct.pack_into("<I", superblock, 12, bad_free)
    if check.v4:
        populate.stamp_run_checksum(bitmap)
        struct.pack_into("<I", superblock, populate.HBFS4_OFF_CHECKSUM,
                         populate.superblock_checksum(superblock))
    img.seek(populate.HBFS_BITMAP_START * SEC)
    img.write(bitmap)
    img.seek(populate.HBFS_SUPERBLOCK_LBA * SEC)
    img.write(superblock)

# Prove exactly the intended semantic damage is present before booting.
damaged = Fsck(path)
if not damaged.run() or not any(f"block {live} (" in e and
                                "not marked allocated" in e
                                for e in damaged.errors):
    raise SystemExit("repair fixture: missing allocation not detected")
if len(damaged.errors) != 1:
    raise SystemExit("repair fixture: unexpected errors: " +
                     "; ".join(damaged.errors[:5]))
if not any(f"block {leak} is marked allocated but unreferenced" in w
           for w in damaged.warnings):
    raise SystemExit("repair fixture: leak not detected")
if not any("superblock free count" in w for w in damaged.warnings):
    raise SystemExit("repair fixture: free-count mismatch not detected")
if check.v4:
    with open(path, "rb") as img:
        if any(stored != computed for _, stored, computed
               in v4_checksum_report(img)):
            raise SystemExit("repair fixture: metadata checksum mismatch")
print(f"repair fixture: freed block {live} ({check.claims[live]}), leaked block {leak}; checksums valid")
PYREPAIR
}
inject || fail "could not create repair fixture"

expect() {   # expect <text> <file>
    grep -q -- "$1" "$2" || fail "expected '$1' in: $(tail -3 "$2" | tr '\n' ' ')"
}

out="$work/check.txt"
printf '  %-34s ' "the check finds the damage"
drive "$copy" "repair" --wait 40 --expect REPAIR_ --out "$out" \
    || fail "repair did not run"
expect "REPAIR_ISSUES" "$out"
# The block we freed under a live file is unambiguous, so it is asserted
# exactly. Leaks are not: the runtime suite can leave one or two behind, and
# this gate is about what `repair` does with them, not about their absence.
expect "lost 1" "$out"
echo PASS

# The first boot writes settings and may occupy the deliberately freed
# allocation before a second boot. Recreate the identical injected state on
# a fresh copy, just as test_hbfs_repair.py does for its missing-block case.
# Retain one image at a time to avoid filling tmpfs. The fix and subsequent
# reboot/FSCK still use the same repaired image.
rm -f "$copy"
cp "$IMAGE" "$copy" || fail "could not restore fixture base"
inject || fail "could not recreate repair fixture"
out="$work/fix.txt"
printf '  %-34s ' "the fix repairs it"
drive "$copy" "repair fix" --wait 40 --expect REPAIR_ --out "$out" \
    || fail "repair fix did not run"
expect "REPAIR_FIXED" "$out"
echo PASS

# The report above is what the check found, not what it left behind: the fix
# has to persist, so a second boot's check is the assertion.
out="$work/again.txt"
printf '  %-34s ' "the repair survives a reboot"
drive "$copy" "repair" --wait 40 --expect REPAIR_ --out "$out" \
    || fail "the volume does not boot after the repair"
expect "REPAIR_CLEAN" "$out"
expect "leaks 0" "$out"
expect "lost 0" "$out"
echo PASS

printf '  %-34s ' "the offline checker agrees"
if python3 "$FSCK" "$copy" >"$work/fsck.txt" 2>&1; then
    echo PASS
else
    sed -n '1,20p' "$work/fsck.txt"
    fail "fsck is not satisfied after the repair"
fi

# The listing is the cheap proof that the volume still mounts and its
# directories still parse; the byte-for-byte content check is fsck's job and
# ran above. The screen keeps only the last 25 lines, so this looks at the tail
# of a 208-entry listing rather than at the first name in it.
printf '  %-34s ' "the files are still listed"
out="$work/files.txt"
drive "$copy" "ls /bin" --wait 20 --out "$out" \
    || fail "the volume does not boot after the repair"
expect "yes" "$out"
echo PASS

# A check is a read, even though it borrows the resident bitmap as scratch:
# leaving the cleared copy behind hands the next sync a bitmap with live blocks
# marked free, which is how one pass of this tool damaged the image it looked at.
rm -f "$copy"
cp "$IMAGE" "$copy"
out="$work/untouched.txt"
printf '  %-34s ' "a check leaves the volume untouched"
drive "$copy" "repair" --wait 40 --expect REPAIR_ --out "$out" \
    || fail "repair did not run"
drive "$copy" "sync" --wait 20 \
    || fail "sync did not run"
if python3 "$FSCK" "$copy" >"$work/fsck2.txt" 2>&1; then
    echo PASS
else
    sed -n '1,20p' "$work/fsck2.txt"
    fail "a check-only repair changed the volume it checked"
fi

# `repair` twice in one boot is a supported thing to type, and `repair fix` runs
# the walk twice by itself. The counts are accumulated by the walk, so a run
# that does not clear them reports the second pass added to the first: twice the
# entries and twice the blocks, which then reads as every block claimed twice.
# --expect can only ask for text to be present, so waiting on REPAIR_ would stop
# the machine after the first report - and an `echo` marker is no better, because
# the typed command is echoed to the same console the driver watches, so the
# marker matches before either repair has printed anything. The driver is told to
# leave the machine alone long enough for the second walk to finish instead, and
# the transcript it saves is cumulative: both reports are in it by then. A check
# leaves the resident bitmap invalid, so the second walk re-reads it and costs a
# few seconds more than the first.
out="$work/twice.txt"
printf '  %-34s ' "a second check counts the same"
drive "$copy" $'repair\nrepair' --wait 40 --settle 15 \
    --expect REPAIR_ --out "$out" \
    || fail "repair did not run twice"
# Each report is one line, so the number of count lines is the number of runs
# that reported, and they all have to name the same volume.
reports="$(grep -o 'entries [0-9]*  blocks [0-9]*' "$out" | sort)"
if [ "$(printf '%s\n' "$reports" | grep -c . || true)" -lt 2 ]; then
    fail "repair did not report twice in one boot"
fi
if [ "$(printf '%s\n' "$reports" | sort -u | grep -c . || true)" -ne 1 ]; then
    printf '%s\n' "$reports" >&2
    fail "two checks of one volume disagreed about its size"
fi
echo PASS

printf '  PASS  a corrupted volume was found, repaired and verified\n'
exit 0
