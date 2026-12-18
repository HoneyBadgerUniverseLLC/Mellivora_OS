<!-- Historical desktop acceptance does not qualify the shell-first refactor. Burrows retired 2026-12-15. -->

# Mellivora 16 acceptance ledger

**Current candidate (December 17):** see [practical qualification](CODE-RED-20261217.md). The Intel MacBook Pro supersedes the decommissioned Dell. Historical gates below describe their own source and host. Physical PC testing is not claimed and no longer blocks development; maintain practical targeted checks.

Every gate starts pending. Record exact source commit, toolchain,
environment, commands, results, and evidence. Distinguish failed,
not run, unsupported and passed. No fictional completion percentages.

| Gate | Status | Evidence |
| --- | --- | --- |
| Latest 15.x fixes reconciled | Verified (A1) | v15.2.0 tag `24c8181` is an ancestor of baseline `c83c26f`; nothing outstanding from the 15.x line |
| Clean baseline, strict regressions and scorecard | Verified (A1, QEMU TCG) | `make full`/`lint`/`check-parity`/`check-boot` clean; `check-runtime` 193/193 (after A1-15 fix); `check-twovm` 56/56; remaining strict gates 419/419 exit 0 |
| HBFS v3/v4 compatibility and failure recovery | Verified (A2, QEMU TCG) | Host suites green (format-selection 3/3, journal 11/11, checksum 29/29, extents 15/15, v4-mount, v4-recovery, test_hbfs 2764/2764); guest fault/crash gates green; `check-journal-crash` 10 000 iterations exit 0 |
| HBFS v5 design approval and format safety | Pending | |
| v5 scalable journal and >2 GiB qualification, if included | Pending | |
| Burrows 1.0 and core app journeys | In progress (A3) | Baseline audited: desktop/BHive gates green at 1024x768; gaps recorded (fixed resolution, clipboard journey, theme set, window lifecycle, accessibility, editor/settings journeys). Increment `fac1949`: Classic/Heritage theme set, settings persistence, Start menu and window lifecycle automated; remaining gaps below |
| First-run installation, logon, recovery | Pending | |
| Accounts, permissions and security enforcement | Pending | |
| Package lifecycle, USB and printing | Pending | |
| Network, sharing and authenticated remote administration | Pending | |
| Multitasking, hardware, recovery and media parity | Pending | |
| SDK, ABI, app catalog and docs | Pending | |
| QEMU TCG, Debian KVM and UTM matrix | Pending | |
| Physical hardware scope and owner-approved testing | Pending | |
| 24-hour containment and crash-recovery matrix | Pending | |
| Performance on matched modest hardware | Pending | |
| Exact-source strict CI and version consistency | Pending | |
| Full/lite/live ISO and Live USB qualification | Pending | |
| Independent install, reboot, persistence, fsck, sentinel | Pending | |
| Owner acceptance, public downloads and checksums | Pending | |

## A1 — Baseline and audit (2026-12-13)

Milestone A1 is the only milestone in progress. Everything below is measured on
the A1 source commit, never inferred from the 15.2.0 record.

### Source and reconciliation

| Item | Value |
| --- | --- |
| Branch | `development/mellivora-16` |
| Source commit | `0064f6132eb9917c11180674a4e24239faa6a6b6` |
| Baseline (parent) | `c83c26f5f03cdd621a2d34fd79ed4dcac03aef34` = `main` tip, 15.2.0 post-release docs |
| v15.2.0 tag | `24c8181e060a0075cab64e0fcfd082dc877c459a` |
| 15.x fixes reconciled | v15.2.0 tag is an ancestor of the baseline; the baseline adds only the post-release doc commit `c83c26f`. Nothing from the 15.x line is outstanding. |

### Environment, toolchain and resource baseline

| Item | Value |
| --- | --- |
| Host | macOS 27.3 (Build 26C5047e), Darwin arm64 |
| CPU | Apple M5 Max, 18 cores |
| RAM | 64 GiB |
| QEMU | 10.0.3, x86 guest under TCG (arm64 host: no KVM) — this is the QEMU TCG profile, not KVM |
| NASM | 2.16.03 |
| C compiler | i686-elf-gcc 16.1.0 (cross) |
| C linker | i686-elf-ld 2.46 (GNU Binutils 2.46.0.20260210) |
| make | GNU Make 3.81 |
| Python | 3.13.6 |
| xorriso | 1.5.6.pl02 |
| clang (host) | Apple clang 17.0.0 |
| Disk image | 2 147 483 648 bytes (2 GiB), sha256 `6d3034fbdc096c71378bf5e0ba91790352ada8def89b818287374293b8739825` |

### Commands run and results

| Command | Result |
| --- | --- |
| `git worktree list`, ancestry checks | Correct worktree, tag ancestry confirmed |
| `sh tools/find_c_toolchain.sh` | cc `i686-elf-gcc` 16.1.0, ld `i686-elf-ld` |
| `make full` | exit 0, 62 s; 389 files, 2726 blocks used, 520453 blocks free |
| `make lint` | exit 0; 99 documents, 137 built-ins, 14/14 manifests, 9/9 doc-claim checks |
| `make check-parity` | 21 checks passed; scorecard 10 pass / 4 partial / 0 fail |
| `make check-boot CHECK_ALLOW_SKIP=0` | exit 0, 3.5 s; boot self-tests CPU/LOCK/PMM/FPU/AES/LZ/ARGON2/FONT all OK |
| `make check-strict` | exit 2, 40 m 16 s; failed at `check-runtime` with exactly 1 of ~250 runtime cases — see A1-15 |
| `make check-runtime CHECK_ALLOW_SKIP=0` (re-run) | exit 0, 193/193 runtime cases PASS — first failure confirmed a TCG timing flake (A1-15) |
| `make check-twovm CHECK_ALLOW_SKIP=0` | exit 0, `TWO_VM_OK steps=56` |
| remaining strict gates (loader, crypt, perf, heap, desktop, bhive, usb, streams, compress, volume, acl, snapshot, durability, disk-fault, sett-crash, repair, repair-cases, smp, fsck, hbfs checksum/extents/journal, hbpkg, multidev, live-iso, live, install, ehci-kbd) | exit 0, 419 PASS, 0 FAIL, 0 SKIP, 68 m 02 s |

### 14-job parity scorecard reconciliation

The scorecard (`tools/parity_scorecard.py`) computes each row from static
probes, not from a live run. A1 reconciles each probe with the workflow test
that actually exercises it. All 14 "pass" probes resolve to `run_case` entries
in `tests/test_runtime.sh` (executed by `make check-runtime`) or `"run"` steps
in `tests/test_two_vms.sh` (executed by `make check-twovm`); both gates run in
`make check-strict` and in GitHub CI. Static presence is not treated as a
runtime pass — the strict run below is the evidence.

| # | Job | Scorecard | Backing workflow test | Probe |
|---|---|---|---|---|
| 1 | Log on | Pass | `check-runtime` | 3 `run_case` (logon authenticates; two desktops; profile dirs) |
| 2 | Manage users | Pass | `check-runtime` | 2 `run_case` (control panel; property sheet) |
| 3 | Run services | Pass | `check-runtime` | 3 `run_case` (start before logon; dependency cycle; crash-loop) |
| 4 | Configure | Pass | `check-runtime` | 3 `run_case` (Sett typed/abort/commit) |
| 5 | Install software | Pass | `check-runtime` | 1 `run_case` (install/register/open/uninstall) |
| 6 | Use the desktop | Pass | `check-runtime` | 1 `run_case` (file ops + associations end to end) |
| 7 | Multitask hard | Partial | — | missing: `reliability-soak.yml SOAK_MINUTES=1440` (24 h) |
| 8 | Network | Pass | `check-twovm` | 4 steps (ifconfig; net use; net logon; net put over the wire) |
| 9 | Print | Pass | `check-runtime` | 1 `run_case` (queue cancels one, completes others) |
| 10 | Detect hardware | Partial | — | missing: kernel `pnp_` (PnP enumeration) |
| 11 | Survive failure | Partial | — | missing: kernel `crash_dump`/`kernel_dump`; `safe_mode` |
| 12 | Develop for it | Pass | `check-runtime` | `tcc` program + kernel `pe_load_program` + `lib_resolve_imports` |
| 13 | Administer remotely | Pass | `check-twovm` | 3 steps (net svc; net cfg; net console) + kernel `rpc_` |
| 14 | Play media | Partial | — | missing: kernel `audio_mix`; `video_play`/`video_decode` |

The four partial rows name the four partial parity jobs the roadmap still owes:
24-hour containment (7), PnP/power (10), dumps/safe mode/recovery (11) and
media mixing/playback (14).

### Unfinished subsystem, app, doc and debt inventory

- **Waves** (docs/ROADMAP.md): M0, M1, M2, M5 closed; M3 (HBFS v5), M4
  (configuration/services), M6 (shell/UX), M7 (networking), M8 (devices/media),
  M9 (reliability) and M10 (ecosystem) remain open.
- **Named open items** the roadmap records rather than hides: per-user privilege
  model over the share protocol; `packet_fuzz` at 1 000 000 frames (fails at
  12 000–21 000 mixed); `net_test` fragmentation/reassembly and `share_test`
  at 1 000 files; Den services snap-in.
- **Programs/apps**: 303 NASM programs, 52 C sources, 18 reusable `.inc`
  libraries, 46 sample sources, 14 curated Burrows launcher apps
  (`docs/app-catalog.json`, 14 manifests). The full build installs 389 files
  (programs, samples, libraries); the launcher presents 14 curated apps, so
  the "hundreds of utilities at first launch" gap is mitigated, not audited
  per-app.
- **Vendored third-party code**: `c/crypto/libsodium` (112 files, ~768 KiB) is
  vendored for the SSH/crypto work; license/provenance review belongs to B2.
- **Large modules**: `kernel/shell.inc` 12 276 lines, `kernel/burrows.inc`
  11 438 lines — the split-by-family refactor POLISH_PLAN names is still open.
- **Guest-native SSH** (`kernel/sshd.inc`, `kernel/sshhost.inc`) is in-tree while
  the root-level `REMOTE_ACCESS_PROGRESS.md` still describes the work as an
  unmerged experiment on `dev/remote-access-ssh`. The journal is stale relative
  to the tree and needs a disposition.
- **Browser edition** is blocked on the CPU floor (`cpu_require_pentium4`
  requires family ≥ 15; v86 advertises family 6 with FXSR/SSE/SSE2). Honest and
  recorded in `browser/CPU-COMPAT.md`; the floor change is a maintainer policy
  call, not made.
- **Fixed ceilings** (docs/spec/README.md) remain as contract gaps: 128 live
  tasks, ~1 MB user program window, 2 GiB volume, 455-entry directories, 16 KiB
  journal, 2-level paging, serial crash evidence, 100 Hz time.
- **POLISH_PLAN items already resolved in-tree** (so they are not re-opened):
  two-VM disposable images (`-snapshot` in `tests/test_two_vms.sh`); the
  `sanitize` target is now an explicit alias for `check-clean` with "no
  sanitizer is enabled" (Makefile).

### Blockers and limitations (A1)

- QEMU runs under TCG on this arm64 host, so guest timing is not comparable to
  KVM or the recorded CI profiles; QEMU TCG and KVM results must stay separate.
  The full strict gate set is green under QEMU TCG on this host; KVM and UTM
  evidence remain separate B1 work.
- Physical-hardware and UTM evidence cannot be produced in this session; those
  rows remain owner-authorized work (B1).

## A2 — Storage and reliability (in progress)

A2 qualifies HBFS v3/v4 mount, read/write, format selection, repair, rollback,
fail-closed recovery and installer integrity on the A1 baseline. v4 default and
v5 implementation are deliberately **not** being done without the owner gates.

### Host-side HBFS suites (A1 baseline `0064f61`)

| Suite | Result |
| --- | --- |
| `tests/test_hbfs_format_selection.py` | exit 0 (v3/v4 preserved, explicit mismatch and unknown-superblock refusal byte-identical) |
| `tests/test_hbfs_journal.py` | 11/11, exit 0 |
| `tests/test_hbfs_checksum.py` | 29/29, exit 0 |
| `tests/test_hbfs_extents.py` | 15/15, exit 0 |
| `tests/test_v4_mount.py` | exit 0 — all v4 mount checks (mount/refusal, 8/8 checksum regions, fragmented/inline files, extent create/truncate/delete, descriptor I/O, program loader, writer, reformat, read-only/corrupted refusal byte-identical) |
| `tests/test_hbfs_v4_recovery.py` | exit 0 — 397 entries, 2728 allocated, strict fsck consistent after fault/recovery cycles |
| `tests/test_hbfs.py` | 2764/2764, exit 0 |
| `make check-journal-crash` (10 000 iterations, host model) | exit 0, 8 m 18 s — 11/11 host checks, "10000 random crash/replay iterations leave a consistent volume" |

### Guest fault, crash and recovery gates (run green in A1's strict pass)

`check-durability` 8/8 power-cut iterations; `check-disk-fault` 26 positions
strict-fsck clean; `check-sett-crash` 18 crash points none mixed;
`check-repair` and `check-repair-cases` 13/13; `check-multidev` 37/37;
`check-crypt` (AES-256-XTS v3); `fsck` strict. All exit 0.

### Deliberately not done in A2 yet

- **v4 default**: owner approved development of the v4 default on December 17.
  The guest formatter already uses v4 for unencrypted volumes; the new host
  builder defaults fresh volumes to v4 on the dedicated development branch.
  Existing v3 volumes and encrypted v3 remain supported. Release approval is
  still separate.
- **v5**: design-only. [HBFS-V5-DESIGN-HANDOFF.md](../engineering-prompts/HBFS-V5-DESIGN-HANDOFF.md)
  exists; no v5 code or format change is made without owner review of the
  format/ABI and invariants.
- **Historical encryption experiment**: volume encryption was v3 (AES-256-XTS); no v4 encryption
  claim is made.

## A3 — Burrows Desktop Environment 1.0 (baseline audit)

A3 targets an integrated, polished, keyboard-and-mouse workstation. This is the
audit entry point, not the implementation; the 1.0 build is its own milestone.

### Current evidence (green on the A1 baseline)

- `make check-desktop`: desktop starts in 1024x768 graphics, F2 terminal, F1
  launcher, second app launch, fault containment (crash demo does not take the
  desktop down), Alt+Tab, workspace switch (Ctrl+Alt+1..4), Exit Desktop to text
  mode, graphical logon with account create/refusal/duplicate-refusal/cancel,
  per-user file association store/query/open/remove, no faults. All PASS.
- `make check-bhive`: the directory browser enumerates the real HBFS root and
  renders a readable window. PASS.
- 14 launcher apps with valid manifests: `bedit`, `bterm`, `bcalc`, `bhive`,
  `bforager`, `bpaint`, `blauncher`, `bnotify`, `bsettings`, `bsysmon`,
  `filepick`, `bfault`, `notify_demo`, `netgraph`.

### Gaps versus the A3 target

| Gap | Evidence | Note |
| --- | --- | --- |
| Fixed 1024x768 desktop | `kernel/burrows.inc` `GUI_SCREEN_W equ 1024` / `GUI_SCREEN_H equ 768`; the VBE path can set 640x480 but the compositor layout is fixed | 640x480 and 800x600 desktop not yet tested/supported |
| Clipboard end-to-end | `SYS_CLIPBOARD_COPY`/`SYS_CLIPBOARD_PASTE` exist (syscalls 55/56) and `notify_demo` exercises them; `test_desktop.py` has no clipboard case | No desktop clipboard journey test |
| Theme set | Resolved in `fac1949`: Classic (15.2 neutral default) and Heritage (palette values from v15.0.0 `1d2dfbe`, provenance reviewed) selectable in Settings and `bsettings`; pixel-verified | Theme preview and `burrows.cfg` persistence covered by `check-desktop` |
| Window/task full lifecycle | Start menu open/close, maximize/restore/close via keyboard and the post-close render are automated in `fac1949`; minimize/move/focus ordering remain unautomated | |
| Accessibility | Keyboard-only navigation is partial; no end-to-end keyboard-only journey test | |
| Editor/settings journeys | `bsettings` now selects a preset and persists it across desktop re-entry (`fac1949`); `bedit` still has no end-to-end operate-and-verify test | |
| Shell-only and recovery independence | Headless shell works; recovery console exists (`repair`) | No combined "desktop broken → recover via console" journey test |

## A3 progress — theme set, Settings and desktop journeys (`fac1949`)

Source commit `fac1949` on `development/mellivora-16`; environment and
toolchain as recorded for A1 (Apple arm64 host, QEMU 10.0.3 x86 under TCG,
NASM 2.16.03, GNU Make 3.81, Python 3.13.6).

| Command | Result |
| --- | --- |
| `make full` | exit 0 |
| `make lint` | exit 0; 101 documents, 14/14 manifests, 9/9 doc-claim checks |
| `make check-desktop CHECK_ALLOW_SKIP=0` | exit 0; 50/50 cases PASS — Classic default and Heritage pixels, Settings selection and persistence across re-entry, Ctrl+Esc Start menu open/close, Alt+Up/Down/F4 window lifecycle, existing desktop/logon/association journeys |
| `make check-bhive CHECK_ALLOW_SKIP=0` | exit 0; PASS, 54 root entries listed and rendered |
| `tools/qemu_drive.py` desktop `Ctrl+Esc` → Shut Down dialog | PASS; `[burrows] shutdown dialog` after six Down keys and Enter |
| `tools/qemu_drive.py` targeted runtime cases (`pgrp_test`, `sigterm_test`, `hello &` + `ps`, `syscall_test arg`) | all exit 0 |
| Full `make check-runtime` and the rest of `check-strict` | Not re-run in this increment; the full strict gate result above remains the A1 baseline measurement |

## Defect register

For each defect record priority, source path, minimal reproduction,
expected/actual result, proposed smallest correction, regression test,
commit and disposition. P0 and P1 block release unless the owner explicitly
changes supported scope without hiding risk. Do not mark tests passed
until executed. Preserve logs and earlier failed evidence.

A1 audit result: no confirmed open **P0** (data loss / security / crash)
defect remains in the baseline — the HBFS commit-propagation and
fail-closed classes were fixed in the 15.2.0 line. The ledger below is the
P1 broken journeys and P2 polish/debt found in A1.

| ID | P | Defect | Source | Minimal reproduction | Smallest correction | Regression test | Disposition |
|---|---|---|---|---|---|---|---|
| A1-01 | P1 | `repair` under-reports double block ownership and can call a doubly-owned volume `REPAIR_FIXED` | `kernel/repair.inc` | Free a live file's block in the bitmap, `repair fix`, then strict `fsck_hbfs.py` | Count entries that claim an already-claimed block directly in `shared`; refuse when non-zero | A `check-repair` case injecting a doubly-claimed block, requiring refusal or accurate `shared` | Open |
| A1-02 | P1 | `repair` cannot fix a directory whose own block is marked free; refuses safely but overstates leaks | `kernel/repair.inc` | Free a directory's own block in the bitmap, run `repair` | Repair the directory's own allocation after the walk, or fail with a message naming the offline checker | A repair case with a freed directory block reaching `REPAIR_CLEAN` or a named refusal | Open |
| A1-03 | P1 | Intermittent live root setup failure; archive validation fails on some boots, root cause unestablished | live/install path | Warm optical reboot / repeated live boot | Continue fault-isolation of the archive validation and BIOS read path | Repeated live-boot loop that fails on any archive-validate abort | Open (investigation) |
| A1-04 | P1 | Network stack loses the receive ring under mixed malformed frames at 12 000–21 000 frames | `kernel/net.inc`, `e1000.inc`, `rtl8139.inc` | `make check-fuzz` | Fix ring-reclaim/interrupt path for mixed frame traffic | `check-fuzz` at 1 000 000 mixed frames | Open (gate not in `check`) |
| A1-05 | P1 | `/admin` share grants SYSTEM instead of the client's own rights; impersonation carries no authority | `kernel/share.inc`, `kernel/rpc.inc` | Two-VM `net logon` as a non-admin, then an admin-denied action | Authenticate a user, not just a secret, and apply per-user rights | Two-VM step: non-admin denied an admin-only operation over the wire | Open (M7) |
| A1-06 | P2 | Persistent I/O failure latches the volume read-only until reboot | `kernel/hbfs.inc` journal rollback path | Fail a write, then fail the rollback write | Clear the latch on a successful later write, or document a retry | Disk-fault gate asserting writes resume without reboot | Open (documented contract) |
| A1-07 | P2 | Optical boot order after install: must eject ISO or pick option 4 | boot/installer menu | Install, reboot with the ISO still present | Default to the installed disk when it is bootable | Installer gate covering boot-with-ISO-present | Open |
| A1-08 | P2 | USB coverage limited to one active device on single-level full-speed hubs | `kernel/usb.inc`, `kernel/ehci.inc` | Attach two hubs or an xHCI device | Extend enumeration to nested hubs / xHCI | USB gate with a nested hub | Open (M8) |
| A1-09 | P2 | PS/2 keyboard repeat slow | `kernel/` PS/2 path | Hold a key in the shell | Tune repeat rate/delay | Interactive-only; record in QA | Open |
| A1-10 | P2 | Physical PC support experimental: Dell ACPI DSDT page fault, reset on launching Tetris | ACPI/`acpi.inc`, physical boot | Dell Core 2 Live USB boot | Minimal reproducer, then bounded fix or explicit unsupported list | Owner-authorized physical gate (B1) | Open (owner-authorized) |
| A1-11 | P2 | `REMOTE_ACCESS_PROGRESS.md` describes guest SSH as an unmerged experiment while `kernel/sshd.inc` is in-tree | root-level doc vs. tree | Read the journal against `git log -- kernel/sshd.inc` | Update or retire the journal; record the SSH feature's actual state | `make check-docs` covers the doc set | Open |
| A1-12 | P2 | Browser edition blocked on CPU family ≥ 15 proxy; v86 is family 6 with FXSR/SSE/SSE2 | `kernel/cpu.inc`, `browser/` | Boot the browser payload; observe `CPU_UNSUPPORTED` | Maintainer policy call: floor on feature set vs. family | Browser boot gate after the decision | Open (policy) |
| A1-13 | P2 | Durable commit marker with a failed clean-superblock write shows a dirty-journal warning until reboot (safe) | `kernel/hbfs.inc` commit path | Kill the machine after commit marker, before clean write | Re-clean on mount when the replayed log was a no-op | Disk-fault gate asserting no stale warning | Open |
| A1-14 | P2 | `make live` refuses to overwrite a published disc | `Makefile` / `tools/live_iso.py` | `make live` beside a published manifest | None — safety rule; documented in KNOWN_ISSUES | — | By design |
| A1-15 | P2 | `check-runtime` "the volume is clean before the profile gate" flaked under TCG: the double-`repair` walk's default 6 s expect-wait expired before `repair` printed | `tests/test_runtime.sh` (case at line 886) | `make check-runtime CHECK_ALLOW_SKIP=0` on the A1 baseline | Give the case an explicit `WAIT_S` budget (test-only change) | The case itself, run in isolation and in the full re-run | Fixed: `WAIT_S` added; full re-run 193/193 exit 0; pristine probe 5/5 and accumulated-state probe `leaks 0 shared 0 lost 0` confirm no kernel leak |
| A3-01 | P1 | An app launched from the launcher lost keyboard input: the launcher's exit cleared the console foreground group that `gui_spawn_program` had assigned to the new app, so the app's sleep fell through to the shell's input loop | `kernel/syscall.inc`, `kernel/burrows.inc` | Open `burrows`, F1 → `bsettings`, press `2`/Enter; no theme change and no key events reach Settings | In `sys_exit`, clear `tty_fg_pgid` only when the exiting task owns that group | `check-desktop` "Heritage palette applies" and the settings journeys | Fixed: `fac1949` |
| A3-02 | P2 | Ctrl+Esc and Alt+Up shared keyboard code `0x95`: with an app focused Ctrl+Esc maximized instead of opening the Start menu, and Alt+Up delivered no maximize shortcut | `kernel/isr.inc`, `kernel/burrows.inc` | Focus a window, press Ctrl+Esc and Alt+Up | Use `0x98` for Alt+Up and handle `0x95` as the Start menu toggle in `sys_gui` | `check-desktop` Ctrl+Esc and Alt+Up/Down/F4 cases | Fixed: `fac1949` |

### Standard 16.0.0 scope correction (December 18)

Experimental volume encryption is retired under Experiment/Encryption. Earlier encryption round-trip evidence is historical, not evidence for the standard release. The replacement check-crypt gate verifies refusal without writes and normal v3/v4 compatibility; qualification remains pending until this gate and the full suite pass.
