# Waitpid endurance follow-up — 2026-12-16

## Reproduction

The 9d2d472 SMP repair candidate on Dell KVM passed 126 smpstress rounds
(4032 jobs, no allocation errors), then vmtest3 failed at stage B on its
32nd invocation. Strict HBFS fsck remained clean. Stage B requires unmapping
a region and confirming an expected fault in the child. This is not evidence
of a new unexpected kernel page fault.

The Mac two-vCPU control used the preserved, identical pre-waitpid image
and repeated vmtest3 and vmtest5 in the same boot with the corrected harness.
It reproduced the exact 32nd vmtest3 failure (stage B); strict fsck was clean.

## Repair and regression

sched_publish_death delivered the exit status to a blocked waitpid caller,
but did not reclaim the zombie's TCB. The caller had already completed its
wait, so no later wait was required to collect the zombie. Reclaim the slot
after SIGCHLD processing when the blocked wait consumes its status; retain
the existing zombie path when the caller has not yet waited.
The harness now recognizes VMTEST3_FAIL and VMTEST5_FAIL immediately.
SOAK_VM_REPEATS=40 adds forty vmtest3/vmtest5 pairs to the existing SMP gate,
exercising more fork/wait cycles than the 128-entry task table.

| Test | Result |
| --- | --- |
| Mac full incremental build, diff check, bash syntax | PASS |
| Mac two-vCPU preserved control, repeated VM workloads | FAIL as expected at vmtest3 32, stage B |
| Mac two-vCPU repaired, same test | PASS: 41 vmtest3 + 41 vmtest5, 164 child operations, 84 programs total; shell responded, strict fsck clean |
| Mac HBFS power-cut recovery on pre-waitpid SMP image | PASS: 10 iterations |
| Mac four-vCPU mixed load and repeated VM tests | PASS: 16 stress rounds, 100 user programs; strict fsck clean |
| Mac thread join, detach, priority, cancel | PASS: threadtest and threadmore, strict fsck clean |
| Disk-write fault sweep on pre-waitpid SMP image | FAIL: unfaulted control did not return a verdict; all 26 injection positions valid (17 E, 9 O), strict fsck clean |

The disk sweep runner was sending commands after the boot marker but before
the shell-ready marker, and lacked an expected output to poll for. It now
requires SHELL_READY, polls for the exact position's verdict prefix and
checks the final recovery boot result. The unfaulted control passed on the
retest; the full retest is in progress.

The fixed image SHA-256 is
f78d1ec85ec0120ae17d8d21c90d5978641f56015740e4f9b19f752fb54f92de.
Dell received and independently matched it. A new two-vCPU 30-minute KVM
soak plus forty extra VM pairs is underway in
~/Developer/Mellivora16-vm-endurance-ae68b4c-qa/logs.

The fixed image remains development-only. Dell 30-minute retest, full
strict regression and completed disk-write fault qualification are still
required. No release or version bump.

Logs: .build/qualification-followup in the Mac SMP repair worktree.
Rollback image: pre-waitpid.img in that directory; Git parent 9d2d472.
