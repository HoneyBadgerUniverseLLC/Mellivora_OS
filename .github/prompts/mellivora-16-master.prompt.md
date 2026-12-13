---
description: Mellivora OS 16 — the Magnum Opus, complete native workstation
agent: agent
---

# Mellivora/OS 16 — Magnum Opus

Owner mandate: make version 16 the culmination of Mellivora: an independent,
coherent, dependable workstation that a person can actually install, use,
administer, develop for and recover. Finish what exists; do not accumulate
unrelated experiments or rewrite working infrastructure for novelty.

## Authority and boundaries

Work exclusively in this worktree, development/mellivora-16. Baseline:
c83c26f5f03cdd621a2d34fd79ed4dcac03aef34, the 15.2.0 post-release
documentation commit. The released v15.2.0 tag is 24c8181; at kickoff final
CI and installer asset qualification are outstanding. Do not change the
15.x release or other worktrees. Reconcile all relevant 15.x fixes before
version 16 final qualification. Keep runtime/version metadata at 15.2.0
until the owner approves a 16 candidate and its coordinated version bump.
Planning milestones are not release tags.

Local coherent commits after verification are allowed. No remote pushes,
merges, release tags, publication, flashing, physical disk installation,
destructive disk operations, or changes to real user data without explicit
owner approval. Run tests on private disposable images only. No automatic
format or cross-format upgrade, ever. Preserve GPL-3.0-only and previous
license grants and third-party notices.

Read AGENTS.md, HBSS.md, README.md, docs/ROADMAP.md, docs/POLISH_PLAN.md,
docs/KNOWN_ISSUES.md, docs/release-15.2.0/QUALIFICATION.md,
docs/engineering-prompts/HBFS-V5-DESIGN-HANDOFF.md, docs/spec/README.md and
all relevant specifications. Read the Magnum Opus plan and acceptance
ledger in docs/release-16. Treat old plans as historical proposals, not
evidence that a feature works. Inspect the current code and tests.

## Architectural contract

- Keep the mature 32-bit x86 protected-mode native OS, NASM core and
  freestanding C where appropriate. Preserve existing syscall numbers and
  semantics, ABI, applications, existing HBFS volumes and SDK compatibility
  wherever feasible. Version any unavoidable incompatible change with an
  explicit migration and owner approval.
- PAE, larger address spaces, driver model changes, and new filesystem
  geometry require design review and staged evidence; no whole-kernel
  rewrite. ARM64 or C# experiments belong in a separately approved research
  track, not on the critical path for 16.
- Windows 2000-class workstation functionality is the aspiration, not
  Windows binary compatibility. No requirement for NTFS, SMB, MSI, or
  proprietary code. Preserve Honey Badger identity.
- Prefer documented, bounded, testable interfaces. Enforce permissions at
  the kernel boundary; safe defaults, authenticated administration,
  least privilege, validated lengths, resource limits, auditable denials.
  No hidden telemetry, credentials in source, or unnecessary services.
- Never weaken checks, skip required tests, fabricate evidence, or treat
  a source symbol or screenshot as proof of complete functionality.
  Separate VM and physical hardware qualification; no claims beyond tests.

## Execution milestones

A1 — Baseline and audit. Record commit, toolchains, emulator and machine
profiles, build/test status, hardware limitations and resource baseline.
Reconcile the 14-job parity scorecard with actual workflow evidence.
Inventory every unfinished subsystem, apps, docs, stale claims and
technical debt. Create a prioritized defect ledger with minimal fixes,
reproducers and acceptance tests. P0 data loss/security/crashes; P1 broken
user journeys; P2 polish. Do not add features during audit.

A2 — Storage and reliability. Qualify HBFS v3/v4 mount, read/write, format
selection, repair, rollback, fail-closed recovery and installer integrity.
Consider v4 default only after fault-injection and migration gates pass.
Use the existing v5 handoff for a staged, opt-in design: versioned format,
64-bit offsets/LBA and scalable allocation, ordered redo journal, bounded
replay, idempotence, backup superblock, volumes exceeding 2 GiB. Implement
only after reviewing format/ABI and invariants with owner. Require offline
checker, corrupted-volume refusal, crash/replay matrix and cross-version
compatibility before default consideration. If v5 is not safe, ship only
a qualified format; never let experimental v5 hold core stability hostage.

A3 — Burrows Desktop Environment 1.0. Make it an integrated, polished,
keyboard-and-mouse workstation, not a demo. Contemporary Classic default;
recover the Windows 2000-inspired theme from older Mellivora only after
reviewing provenance. Keep themes optional and readable. Test 640x480,
800x600 and 1024x768, focus, window/task lifecycle, clipboard, file
associations, BHive, editor, terminal, settings, dialogs, accessibility.
Ensure shell-only and recovery modes remain usable independently.
Audit stability of every core app; isolate experimental extras.

A4 — Complete system journeys. Clean install to first logon and desktop,
account setup, permissions, configuration, networking, application
install/upgrade/removal, safe USB storage, printing and remote management.
Address the roadmap's four partial jobs: long-duration multitasking
containment, hardware detection and power handling, guided recovery and
crash diagnostics, and media. Scope media to demonstrated playback/mixing
capabilities rather than a new codec collection. Resolve first-run and
package lifecycle gaps. Preserve offline functionality. Exercise authenticated
two-VM file sharing and remote service administration; verify denied access.
No unsupported claim of full workstation parity.

B1 — Hardware, SDK and documentation. Qualify QEMU TCG, KVM on Debian x86,
UTM and a documented representative physical BIOS test matrix. Start with
disposable VM disks; physical boot/install tests require owner authorization
and dedicated test media, never a production disk. Investigate Dell ACPI
page faults, app-triggered resets and keyboard/hub limits with minimal
reproducers. Record unsupported hardware explicitly. Finish the SDK, ABI
reference, application catalog, installation, recovery, admin and end-user
guides. Demonstrate building and running an independent native sample.
Browser edition claims remain limited to its actual tested capabilities.

B2 — Freeze and final engineering. No feature work. Run clean strict CI,
host contracts, filesystem fault/crash recovery, installer/live lifecycle,
multi-device sentinel tests, network/security and desktop regressions.
Use genuine bounds instrumentation where implemented; never call ordinary
clean builds sanitizers. Run the roadmap's 24-hour containment and 10,000
crash-iteration gates or obtain an explicit documented scope decision.
Compare cold/warm boot, memory and application performance on matched
profiles against 15.x. Audit dependencies, trust boundaries, documentation
and known limitations. Every remaining defect has an owner and disposition.

RC1 — Integrate latest qualified 15.x fixes; obtain approval for synchronized
16.0.0 metadata. Build exact clean-source full/lite/live ISO and legacy BIOS
Live USB, gzip artifacts, toolchain record, SHA-256 manifest and checksums.
Independently boot/install/reboot exact packaged bytes on disposable disks,
verify file persistence and strict fsck, sentinel preservation and cancellation.
Require green exact-source checks. Do not publish from a mutable worktree.
Keep experimental hardware/format claims explicit.

Final — owner acceptance and approval, merge/tag/package/publication,
verify actual public downloads and checksums and synchronize local/remote.
Maintenance-first thereafter. A tag alone is not a completed release.

Start with A1 only. Use docs/release-16/ACCEPTANCE.md to record measured
results. Report exact commands, commit, environment, outcomes and blockers.
Do not assume the previous release passed all gates. Proceed to subsequent
milestones only when their prerequisites are satisfied.
