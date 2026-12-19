#!/usr/bin/env python3
"""Inject a ring-0 fault with QEMU's debugger, never with a guest command.

Run against the matching freshly built flat kernel/listing and bootable image.
The VM uses a disposable overlay and no NIC. A normal user program cannot
trigger the test hook: it is the host debugger that replaces an instruction.
"""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
KERNEL_BASE = 0x100000
RECORD = re.compile(
    r"KERNEL PANIC RECOVERY_V1 kind=(\S+) eip=([0-9A-F]{8}) "
    r"cs=([0-9A-F]{8}) error=([0-9A-F]{8}) address=([0-9A-F]{8})\n"
)


def shell_address():
    listing = (ROOT / "kernel.lst").read_text(errors="replace").splitlines()
    for i, line in enumerate(listing):
        if re.search(r"\s+shell_main:\s*$", line):
            for instruction in listing[i + 1:i + 12]:
                match = re.match(r"\s*\d+\s+([0-9A-F]{8})\s", instruction)
                if match:
                    return KERNEL_BASE + int(match[1], 16)
    raise RuntimeError("shell_main not found in matching kernel.lst")


def run_fault(image, address, kind, data, expected_address):
    with tempfile.TemporaryDirectory(prefix="mv-recovery-") as directory:
        work = Path(directory)
        serial = work / "serial.log"
        gdb_sock = work / "gdb.sock"
        qemu = os.environ.get("QEMU") or shutil.which("qemu-system-i386")
        if not qemu:
            raise RuntimeError("QEMU is required")
        qemu_args = subprocess.check_output(
            [sys.executable, str(ROOT / "tools/machine_profiles.py"),
             "--qemu-args", "--audio", "none"], text=True).splitlines()
        # Avoid external connectivity in the forced-fault VM.
        for option in ("-netdev", "-device"):
            for i in reversed(range(len(qemu_args) - 1)):
                if (qemu_args[i] == option and
                    ("net0" in qemu_args[i + 1])):
                    del qemu_args[i:i + 2]
        with (work / "qemu.log").open("w") as qlog:
            proc = subprocess.Popen(
                [qemu, *qemu_args, "-nic", "none", "-smp", "1",
                 "-drive", f"file={image},format=raw,if=ide,cache=writethrough",
                 "-snapshot", "-display", "none", "-serial", f"file:{serial}",
                 "-monitor", "none", "-no-reboot", "-S",
                 "-gdb", f"unix:{gdb_sock},server=on,wait=off"],
                stdout=qlog, stderr=subprocess.STDOUT)
            try:
                deadline = time.monotonic() + 10
                while not gdb_sock.exists() and proc.poll() is None:
                    if time.monotonic() >= deadline:
                        raise RuntimeError("QEMU debugger socket did not appear")
                    time.sleep(.1)
                cmds = ["set pagination off", "set architecture i386",
                        f"target remote {gdb_sock}", f"hbreak *{address:#x}",
                        "continue", 'printf "TEST_CS=%x EIP=%x\\n", $cs, $eip',
                        "delete breakpoints"]
                for i, byte in enumerate(data):
                    cmds.append(f"set {{unsigned char}}{address+i:#x} = {byte:#x}")
                cmds += ["detach"]
                args = ["gdb", "-nx", "-q", "-batch"]
                for cmd in cmds:
                    args += ["-ex", cmd]
                result = subprocess.run(args, capture_output=True, text=True, timeout=90)
                print(result.stdout, result.stderr, sep="", end="", flush=True)
                if result.returncode or f"TEST_CS=8 EIP={address:x}" not in result.stdout:
                    raise RuntimeError("did not reach the intended ring-0 instruction")
                deadline = time.monotonic() + 10
                while time.monotonic() < deadline:
                    log = serial.read_text(errors="replace") if serial.exists() else ""
                    match = RECORD.search(log)
                    if match:
                        break
                    if proc.poll() is not None:
                        break
                    time.sleep(.1)
                else:
                    match = None
                print(log[-2500:], flush=True)
                assert match, "missing complete fatal recovery record"
                actual_kind, eip, cs, error, fault_address = match.groups()
                assert (actual_kind, int(eip, 16), int(cs, 16), int(fault_address, 16)) == (
                    kind, address, 8, expected_address), match.group()
                if kind == "page":
                    assert int(error, 16) & 4 == 0, match.group()
                # A halted BSP must not resume the shell after the record.
                time.sleep(.5)
                assert proc.poll() is None, "guest reset instead of holding fault context"
                tail = serial.read_text(errors="replace")[match.end():]
                assert "SHELL_READY" not in tail and "Lair:" not in tail, tail
                print(f"PASS: {kind} diagnostic and no shell restart", flush=True)
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait()


def main():
    image = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "mellivora.img"
    address = shell_address()
    run_fault(image, address, "exception-noerr", b"\x0f\x0b", 0)
    # MOV EAX,[0xf000ff5f] – unowned supervisor virtual address, known unmapped
    # on the standard p4 profile. This instruction runs in the disposable VM.
    run_fault(image, address, "page", b"\xa1\x5f\xff\x00\xf0", 0xf000ff5f)
    return 0


if __name__ == "__main__":
    sys.exit(main())
