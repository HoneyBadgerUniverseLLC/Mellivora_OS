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
| Disk-write fault sweep on pre-waitpid SMP image | Not qualified: unfaulted control did not return a verdict; sweep still running |

The fixed image remains development-only. Four-vCPU mixed load, Dell
30-minute retest, full strict regression and disk-write fault qualification
are still required. No release or version bump.

Logs: .build/qualification-followup in the Mac SMP repair worktree.
Rollback image: pre-waitpid.img in that directory; Git parent 9d2d472.
