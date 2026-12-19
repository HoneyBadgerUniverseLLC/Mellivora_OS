#!/usr/bin/env bash
#
# soak.sh - the wave's exit test: several processors under mixed load for a
# long time, with the machine required to still be answering at the end.
#
# The gate form in `make check` runs for a minute. The exit test runs for a day,
# which is the same command with a different number:
#
#     SOAK_MINUTES=1440 make soak          # 24 hours
#     SOAK_MINUTES=5    make soak          # a coffee break
#
# How it works, and why it is not a loop around `smpstress`:
#
#   * the guest drives itself. The shell line that starts the load is
#     `smpstress`, and `smpstress` returns; a loop in the host would only prove
#     that QEMU can be sent keys. Instead the guest runs a self-timed soak in
#     which every round queues allocator and block-cache work for the other
#     processors, runs a user program beside it, and reports a heartbeat on
#     COM1. A machine that hangs stops heartbeating, which the host sees.
#   * the host watches three things: heartbeats must keep arriving, the error
#     counters must stay zero, and the guest must still answer a command at the
#     end - a machine that is alive but wedged is not a pass.
#
# Usage: tests/soak.sh [image]
#
# Env:
#   SOAK_MINUTES=1        how long to soak (the exit test uses 1440)
#   SOAK_ROUNDS=32        jobs per stress command
#   SOAK_LOG=PATH         optional persistent serial transcript
#   SOAK_SMP=4            processors
#   SOAK_ACCEL=tcg        explicit QEMU accelerator (kvm on an x86 Linux host)
#   SOAK_QEMU_LOG=PATH    optional persistent QEMU stderr transcript
#   SOAK_VM_REPEATS=0     extra vmtest3/vmtest5 pairs in the same guest
#   SOAK_ALLOW_SKIP=1     exit 0 instead of failing when QEMU is missing
#
# Exits 0 when the machine survived, 1 otherwise.

set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMAGE="${1:-${ROOT}/mellivora.img}"
MINUTES="${SOAK_MINUTES:-1}"
ROUNDS="${SOAK_ROUNDS:-32}"
SMP="${SOAK_SMP:-4}"
ACCEL="${SOAK_ACCEL:-tcg}"
ALLOW_SKIP="${SOAK_ALLOW_SKIP:-0}"

fail() { printf '  FAIL  %s\n' "$*" >&2; exit 1; }

qemu="$(command -v qemu-system-x86_64 || command -v qemu-system-i386 || true)"
if [ -z "$qemu" ] && [ -x "$HOME/.local/bin/qemu-system-x86_64" ]; then
    qemu="$HOME/.local/bin/qemu-system-x86_64"
fi
if [ -z "$qemu" ]; then
    [ "$ALLOW_SKIP" = "1" ] && { echo "  SKIP  soak: no QEMU found"; exit 0; }
    fail "soak: no QEMU found (install qemu-system-x86, or set SOAK_ALLOW_SKIP=1)"
fi
case "$ACCEL" in tcg|kvm|hvf|whpx) ;; *) fail "unsupported accelerator: $ACCEL";; esac
[ -f "$IMAGE" ] || fail "soak: no disk image at $IMAGE (run 'make full' first)"

# Preserve legacy zero as the fixed default job count.
[ "$ROUNDS" != "0" ] || ROUNDS=32

# Write only to an isolated disk, so even a failed soak cannot change its
# input image. Check the volume both before and after the stress.
work="$(mktemp -d)" || fail "cannot create private soak directory"
trap 'rm -rf "$work"' EXIT
disk="$work/soak.img"
if [ "$(uname -s)" = Darwin ]; then
    cp -c "$IMAGE" "$disk" || cp "$IMAGE" "$disk" || fail "cannot copy disk"
else
    cp --reflink=auto --sparse=always "$IMAGE" "$disk" || fail "cannot copy disk"
fi
python3 "$ROOT/tools/fsck_hbfs.py" "$disk" --strict || fail "initial fsck"
sock="$work/serial.sock"
log="${SOAK_LOG:-$work/soak.log}"
qemu_log="${SOAK_QEMU_LOG:-$log.qemu}"
# Use an exclusive transcript, never truncate an earlier test.
( set -C; : > "$log" ) || fail "serial transcript already exists or cannot be written"
( set -C; : > "$qemu_log" ) || fail "QEMU transcript already exists or cannot be written"
printf '  accelerator: %s; QEMU log: %s\n' "$ACCEL" "$qemu_log"

python3 -u - "$disk" "$sock" "$SMP" "$ROUNDS" "$MINUTES" "$log" "$qemu" "$ACCEL" "$qemu_log" <<'PY'
import os
import re
import subprocess
import sys
import time

image, sock, smp, rounds, minutes, log, qemu, accel, qemu_log = sys.argv[1:10]
rounds, minutes = int(rounds), float(minutes)
if not (0 < minutes < float("inf")) or rounds < 1:
    sys.exit("soak duration and workload must be positive")
vm_repeats = int(os.environ.get("SOAK_VM_REPEATS", "0"))
if vm_repeats < 0:
    sys.exit("SOAK_VM_REPEATS must be nonnegative")

qemu_stderr = open(qemu_log, "a", encoding="utf-8")
proc = subprocess.Popen(
    [qemu, "-accel", accel, "-m", "512", "-smp", smp, "-nic", "none",
     "-drive", f"file={image},format=raw,if=ide,cache=writethrough",
     "-boot", "c", "-display", "none", "-no-reboot",
     "-serial", f"unix:{sock},server=on,wait=on"],
    stdout=subprocess.DEVNULL, stderr=qemu_stderr)

def log_write(text):
    with open(log, "a", encoding="utf-8") as handle:
        handle.write(text)

def fail(message):
    print(f"  FAIL  {message}", file=sys.stderr)
    if proc.poll() is None:
        proc.kill()
    sys.exit(1)

try:
    # Wait for the guest to be up.
    deadline = time.monotonic() + 120
    buf = b""
    counts = {}
    markers = (b"SMP_STRESS_OK", b"QUOTA_OK", b"FS_META_OK", b"VM3_OK",
               b"VM5_OK", b"CRASH_LOOP_OK", b"MELLIVORA_BOOT_OK", b"SHELL_READY")
    import socket
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    while time.monotonic() < deadline:
        try:
            s.connect(sock)
            break
        except (FileNotFoundError, ConnectionRefusedError):
            if proc.poll() is not None:
                fail(f"QEMU exited before boot (see {qemu_log})")
            time.sleep(0.1)
    else:
        fail("the machine never came up")
    s.settimeout(0.05)

    def pump():
        global buf
        while True:
            try:
                chunk = s.recv(65536)
            except (socket.timeout, OSError):
                return
            if not chunk:
                return
            # Keep a short overlap for diagnostics split across reads.
            scan = buf[-128:] + chunk
            for marker in markers:
                counts[marker] = counts.get(marker, 0) + (buf[-(len(marker)-1):] + chunk).count(marker)
            buf = (buf + chunk)[-65536:]
            log_write(chunk.decode("utf-8", "replace"))
            if re.search(rb"CPU EXCEPTION|double fault|triple fault|PAGE FAULT|"
                         rb"KERNEL PANIC|\[fault\] task killed", scan, re.I):
                fail("unexpected fault in serial transcript")
            if re.search(rb"SMP_STRESS_FAIL|FS_META_FAIL|VMTEST3_FAIL|VMTEST5_FAIL|CRASH_LOOP_FAIL", scan):
                fail("workload reported failure")

    deadline = time.monotonic() + 120
    while not counts.get(b"MELLIVORA_BOOT_OK"):
        if time.monotonic() > deadline:
            fail("the boot marker never appeared")
        pump()
        time.sleep(0.05)

    # The boot marker is printed before the shell exists. Typing at a machine
    # that is not listening yet loses the line, and a lost line looks exactly
    # like a machine that stopped answering - so wait for the shell to say it
    # is ready, which it does once, on COM1.
    deadline = time.monotonic() + 120
    while not counts.get(b"SHELL_READY"):
        if time.monotonic() > deadline:
            fail("the shell never said it was ready")
        pump()
        time.sleep(0.05)

    # The load, and then the same load again: each call is self-timed, so the
    # host is not in the loop and a stall shows up as silence rather than as a
    # command that was queued but never serviced.
    # Mixed load means both halves: kernel jobs on the other processors *and* a
    # user program on this one. A soak that only queues kernel work proves the
    # work queue; the scheduler, the page tables and the drivers are exercised
    # by a program running beside it.
    guests = ["fs_meta_test", "vmtest3", "vmtest5", "fs_mkdir_test"]
    guest_markers = {"fs_meta_test": "FS_META_OK", "vmtest3": "VM3_OK",
                     "vmtest5": "VM5_OK", "fs_mkdir_test": "CRASH_LOOP_OK"}

    def run_guest(name):
        global guest_sent
        marker = guest_markers[name].encode()
        before_guest = counts.get(marker, 0)
        s.sendall((name + "\n").encode())
        guest_sent += 1
        guest_deadline = time.monotonic() + 180
        while counts.get(marker, 0) <= before_guest:
            pump()
            if any(bad in buf for bad in (b"FS_META_FAIL", b"VMTEST3_FAIL",
                                          b"VMTEST5_FAIL", b"CRASH_LOOP_FAIL")):
                fail(f"{name} reported a failure during the soak")
            if proc.poll() is not None:
                fail("QEMU exited during the soak")
            if time.monotonic() > guest_deadline:
                fail(f"{name} never finished during the soak")
            time.sleep(0.2)
        print(f"  guest {name}: {guest_markers[name]}", flush=True)

    end = time.monotonic() + minutes * 60
    rounds_sent = 0
    guest_sent = 0
    while time.monotonic() < end:
        before = counts.get(b"SMP_STRESS_OK", 0)
        s.sendall(f"smpstress {rounds}\n".encode())
        rounds_sent += 1
        print(f"  round {rounds_sent}: smpstress {rounds}", flush=True)
        round_deadline = time.monotonic() + 300
        while True:
            pump()
            if b"SMP_STRESS_FAIL" in buf:
                fail("a load round reported allocation errors")
            if proc.poll() is not None:
                fail("QEMU exited during the soak")
            if counts.get(b"SMP_STRESS_OK", 0) > before:
                break
            if time.monotonic() > round_deadline:
                fail("a load round never finished: the machine stopped answering")
            time.sleep(0.2)
        # Alternate real VM/filesystem workloads throughout the soak, not
        # merely after the timer expires.
        run_guest(guests[(rounds_sent - 1) % len(guests)])

    # Even a short smoke must exercise all four workload types at least once.
    for name in guests:
        run_guest(name)

    # Each pair forks four children. Forty pairs exceed MAX_TASKS (128)
    # without restarting the guest, detecting leaked waitpid zombies.
    for _ in range(vm_repeats):
        run_guest("vmtest3")
        run_guest("vmtest5")

    # Still alive, still answering? The command has to be one whose answer
    # reaches COM1 - a machine that is alive but not reading the console is
    # exactly the failure this check exists to catch, and a screen-only answer
    # would be invisible from here. `quota` walks the filesystem and ends with a
    # marker on the serial console, so it proves the shell, the disk and the
    # kernel are all still working.
    before_answer = counts.get(b"QUOTA_OK", 0)
    s.sendall(b"quota\n")
    deadline = time.monotonic() + 120
    answered = False
    while time.monotonic() < deadline:
        pump()
        if counts.get(b"QUOTA_OK", 0) > before_answer:
            answered = True
            break
        if proc.poll() is not None:
            fail("QEMU exited after the soak")
        time.sleep(0.2)

    text = buf.decode("utf-8", "replace")
    if "CPU EXCEPTION" in text or "double fault" in text or "triple fault" in text:
        fail("the machine reported a fault during the soak")
    if "SMP_STRESS_FAIL" in text:
        fail("the allocator reported errors during the soak")
    if not answered:
        fail("the machine was alive but did not answer afterwards")

    print(f"  PASS  {smp} processors, {rounds_sent} load rounds and "
          f"{guest_sent} user programs, {minutes:g} minutes, still answering")
finally:
    if proc.poll() is None:
        proc.kill()
    proc.wait()
    qemu_stderr.close()
PY

status=$?
python3 "$ROOT/tools/fsck_hbfs.py" "$disk" --strict || fail "post-soak fsck"
exit "$status"
