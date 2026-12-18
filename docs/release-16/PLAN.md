# Mellivora/OS 16 — Release plan

The release focuses on a practical independent Honey Badger operating system.
The goal is a system people can actually use, not a longer feature list.

Baseline: c83c26f (15.2.0 post-release documentation). The v15.2.0 tag is
24c8181. At kickoff its final CI and downloadable installer qualification
are not yet verified complete. Preserve and reconcile the 15.x line.

| Milestone | Primary deliverable | Exit evidence |
| --- | --- | --- |
| A1 | Audit and baseline | Reproducible prioritized defects and measured 14-job scorecard |
| A2 | Reliable HBFS | Format safety, recovery, v4 qualification, gated v5 design and implementation |
| A3 | Shell-first scope | HB Lair, standalone graphics, no desktop |
| A4 | Workstation completion | Install-to-logon, admin, networking, package, recovery and media journeys |
| B1 | Hardware, SDK and guides | VM matrix, bounded physical scope, documented SDK and user workflows |
| B2 | Engineering freeze | Strict CI, soak, crash matrix, security and performance evidence |
| RC1 | Final package qualification | Exact-source media, install/reboot, persistence and checksums |
| Final | 16.0.0 release | Owner approval, public artifacts verified and maintenance handoff |

## Key decisions

- Native x86 NASM/freestanding C architecture remains the foundation.
- Burrows is a retired experiment. HB Lair is the primary interface; standalone graphics and recovery are retained.
- HBFS v5 is an evidence-gated track, not an automatic default or a
  reason to ship an unsafe filesystem. Preserve existing formats.
- Close the four partial parity jobs and incomplete end-to-end journeys;
  test real user outcomes instead of counting features.
- Separate physical qualification from QEMU/KVM/UTM results.
- Keep ARM64/C# exploration outside the critical path unless separately
  authorized. Preserve existing applications and syscall compatibility.
- Freeze features before final qualification. Prefer maintenance after 16.

See the [master assignment](../../.github/prompts/mellivora-16-master.prompt.md)
and [acceptance ledger](ACCEPTANCE.md). Existing roadmap and storage design
remain reference material, not independent authorization for sweeping changes.
