#!/usr/bin/env python3
"""Exercise the runtime driver's unexpected-fault classifier."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from qemu_drive import contained_fault_error, unexpected_fault


class FaultMarkers(unittest.TestCase):
    def test_unhandled_faults(self):
        for marker in ("CPU EXCEPTION", "*** PAGE FAULT ***", "double fault",
                       "triple fault", "KERNEL PANIC", "[fault] task killed, eip=0x123"):
            with self.subTest(marker=marker):
                self.assertIsNotNone(unexpected_fault("SHELL_READY\n" + marker))

    def test_precise_contained_faults(self):
        first = "[fault] task killed, eip=0x005000A0 addr=0x00100000"
        second = "[fault] task killed, eip=0x005001BB addr=0x205EC000"
        transcript = first + "\n" + second
        self.assertIsNone(unexpected_fault(transcript, expect_contained=True))
        self.assertIsNone(contained_fault_error("", transcript, 2))
        self.assertIsNone(contained_fault_error(transcript, second, 2))
        self.assertIsNotNone(contained_fault_error("", transcript, 1))
        self.assertIsNotNone(contained_fault_error("", transcript, 3))
        self.assertIsNotNone(contained_fault_error("", "[fault] task killed", 1))
        for fatal in ("CPU EXCEPTION", "PAGE FAULT", "KERNEL PANIC",
                      "double fault", "triple fault"):
            self.assertIsNotNone(unexpected_fault(
                transcript + "\n" + fatal, expect_contained=True))

    def test_expected_work(self):
        for marker in ("SHELL_READY", "FAULT_OK", "fault_inject_test", "COW_OK",
                       "FI_DISK_OK", "paging and demand regions ready"):
            with self.subTest(marker=marker):
                self.assertIsNone(unexpected_fault(marker))


if __name__ == "__main__":
    unittest.main()
