#!/usr/bin/env python3
"""Exercise the real F8 disk boot option with persistent startup fixtures.

Use only a disposable, freshly built image; the fixture creates service,
scheduler and account records. Normal boot before and after safe mode proves
that the choice is not persisted and records were not erased.
"""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: test_safe_mode.py DISPOSABLE_FRESH_IMAGE")
    image = Path(sys.argv[1]).resolve()

    def drive(command, *args):
        result = subprocess.run([sys.executable, str(ROOT / "tools/qemu_drive.py"),
                                 str(image), command, *args,
                                 "--require-shell-ready", "--timeout", "90",
                                 "--wait", "20"], cwd=ROOT, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                timeout=180)
        print(result.stdout, end="", flush=True)
        result.check_returncode()
        return result.stdout

    print("=== Seed startup fixtures in normal mode ===", flush=True)
    drive("sc create rboot /bin/svcrun boot",
          "--then", "sc create rsystem /bin/svcrun system",
          "--then", "sc create rauto /bin/svcrun auto",
          "--then", "tasks add rbtask /bin/svcok boot",
          "--then", "tasks add rperiod /bin/svcok every:3",
          "--then", "tasks add rlogon /bin/svcok logon",
          "--then", "account add recoveryuser recoverpw",
          "--expect", "sc: created rboot",
          "--expect", "sc: created rsystem",
          "--expect", "sc: created rauto",
          "--expect", "tasks: added rbtask",
          "--expect", "tasks: added rperiod",
          "--expect", "tasks: added rlogon",
          "--reject", "SAFE_MODE_ACTIVE")

    print("=== F8 safe mode ===", flush=True)
    log = drive("sc list", "--boot-safe",
          "--then", "logon recoveryuser recoverpw",
          "--then", "sc list",
          "--then", "tasks list",
          "--then", "hello",
          "--expect", "rboot image=/bin/svcrun STOPPED",
          "--expect", "rsystem image=/bin/svcrun STOPPED",
          "--expect", "rauto image=/bin/svcrun STOPPED",
          "--expect", "rbtask boot runs=0",
          "--expect", "rperiod every:3 runs=0",
          "--expect", "rlogon logon runs=0",
          "--expect", "session=1", "--expect", "Hello, World!",
          "--reject", "scm: a service started",
          "--reject", "tasks: ran rbtask",
          "--reject", "tasks: ran rperiod",
          "--reject", "tasks: ran rlogon")
    assert "SAFE_MODE_ACTIVE" in log, "F8 selection did not reach kernel"

    print("=== Ordinary reboot restores startup ===", flush=True)
    log = drive("sc list",
          "--then", "logon recoveryuser recoverpw",
          "--then", "sc list",
          "--then", "tasks list",
          "--expect", "rboot image=/bin/svcrun RUNNING",
          "--expect", "rsystem image=/bin/svcrun RUNNING",
          "--expect", "rauto image=/bin/svcrun RUNNING",
          "--expect", "session=1",
          "--reject", "SAFE_MODE_ACTIVE")
    assert "tasks: ran rbtask" in log, "boot task did not resume"
    assert "tasks: ran rperiod" in log, "periodic task did not resume"
    assert "tasks: ran rlogon" in log, "logon task did not resume"
    subprocess.run([sys.executable, str(ROOT / "tools/fsck_hbfs.py"),
                    str(image), "--strict"], check=True, cwd=ROOT)
    print("PASS: F8 safe mode is one-shot; startup records and HBFS intact", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
