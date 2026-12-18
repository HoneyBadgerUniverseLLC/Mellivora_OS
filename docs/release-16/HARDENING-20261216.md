# Shell-first hardening — December 16, 2026

Development only; no release or main-branch changes. Baseline: shell-first
commit 6d4ea5b, built from corrected kernel e60c1ef. The original worktree
and Dell snapshot-backed overnight VM remain untouched.

## Dell baseline

At 06:50 CST, the monitoring log contained 123 samples spanning 20:38 CST
December 15 to 06:50 December 16. All reported running, one boot marker and
zero monitored fault markers. CPU usage ranged from 2.88 to 3.04 percent
of one host core. This is idle endurance, not a full active workload
or bare-metal qualification. The run was scheduled through 08:00 CST.

Earlier Dell KVM gates passed segment, syscall, COW, metadata, package
and shell-scope checks. Initial KVM failure and the correction are
documented in DELL_SHELL_QUALIFICATION.md. No new physical-PC page-fault
reproduction was available.

## Mac Studio development candidate

- Clean full build and lint passed.
- HBFS deep check: 2629/2629 assertions; strict fsck clean.
- Fresh image inventory: 372 files, six directories, no retired desktop
  names in root or system subdirectories.
- Desktop-only examples moved into the existing research archive.
  Pong2p uses standalone framebuffer rendering; its launch, Q exit and
  subsequent hello command passed. Full interactive gameplay not tested.
- Segment test, retired desktop ABI check, three standalone graphics
  modes and shell return passed.
- Active kernel regression: two cycles on APIC and two on PIC; segment,
  COW, metadata writes and subsequent shell execution passed. Strict
  fsck passed on private disks before and after each cycle.
- HBFS v4: fresh baseline, boot control and three disk-fault/recovery
  cycles passed with strict offline consistency after each.
- Intentional stack overflow: task was killed; hello ran afterwards;
  no supervisor fault or kernel panic was observed.
- Fault classifier unit tests, documentation checks and sample validation
  passed (host C89 warnings on existing TCC samples are not guest failures).

Logs on the Mac Studio: /tmp/mellivora-hardening-{build,lint,inventory,
active,v4,pong,guard}.log. Dell evidence remains in the prior QA directory.

## Remaining gates

Repeat the development image on Dell KVM without disrupting the running
baseline; then run full strict regression, exhaustive disk-write position
sweep, prolonged active workload, and reproducible physical-PC diagnostics.
HBFS v3 remains default. V4 is optional. Fault detection scans serial and
final VGA text; it cannot prove that all transient VGA-only faults were
captured. Do not interpret the VM results as proof of physical PC stability.
