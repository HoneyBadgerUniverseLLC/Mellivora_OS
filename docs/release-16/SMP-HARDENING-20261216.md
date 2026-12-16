# SMP and durability follow-up — December 16, 2026

Development candidate only. The earlier shell-first branch and original
overnight Dell guest were kept intact.

## Baseline cce5888

The Mac image SHA-256 was
8c6244299c4dff48595f902d271377102c97abbb79a8ee80c25e501fd5d19eda;
the transferred Dell image matched. Strict fsck and four single-vCPU
APIC/PIC active workload cycles passed on Dell KVM. On the Mac, all 26
disk-write fault positions passed (17 reported errors, nine completed);
strict fsck after the sweep was clean. Ten simulated power-cut iterations
also recovered cleanly. These qualify the baseline, not the new kernel.

Two-vCPU smpstress failed on the Mac and Dell independently. The AP
trampoline GDT contains only null, ring-0 code and ring-0 data descriptors.
The prior universal FLAT_DATA_SEGS macro loads USER_DS (0x23) on interrupt
entry, outside that GDT, and overwrites the kernel-only GS base. That
explains the failure when an IPI reaches a secondary CPU.

## Repair

Separate interrupt-entry normalization from explicit ring-3 launch
normalization: preserve the DPL0 flat segment context on kernel-only APs,
while still normalizing hostile/null user selectors. Also remove shared
scratch from cpu_local_init so simultaneous AP startup cannot overwrite
another processor's local-block pointer.

The soak harness now writes to a private disk, requires strict fsck before
and after, alternates allocator and user programs throughout the timed run,
checks serial for unexpected faults, and optionally retains the transcript.

Mac repaired build/lint passed. Candidate image SHA-256:
ed8084116cfb95db2887ef73779f61b4ce11c81610f0cd3357355781143639ba.

| Test | Result |
| --- | --- |
| Two vCPU, 1 minute | 27 stress rounds, 31 user programs; strict fsck clean |
| Four vCPU, 1 minute | 20 stress rounds, 24 user programs; strict fsck clean |
| APIC/PIC single-CPU active cycles | Four passed; strict fsck after each |
| Segment and standalone graphics / shell regression | PASS |

The repaired HBFS v4 recovery gate also passed all three cycles on the Mac.
Dell KVM verified the repaired image checksum and passed the two-vCPU
one-minute smoke (13 stress rounds, 17 user programs, strict fsck clean).
The separate 30-minute two-CPU Dell soak failed at the 32nd vmtest3
(stage B), after 126 allocator rounds (4032 jobs); strict fsck remained clean.
See WAITPID-ENDURANCE-20261216.md for the follow-up repair.
Full strict regression, bare-metal testing and long-duration SMP
qualification remain outstanding. Serial-only monitoring cannot establish
that every transient VGA-only fault was detected.

Logs: Mac original worktree .build/qualification-20261216 and repair
worktree .build/smp-*.log; Dell ~/Developer/Mellivora16-hardening-cce5888-qa/logs
and ~/Developer/Mellivora16-smp-repair-qa/logs.
