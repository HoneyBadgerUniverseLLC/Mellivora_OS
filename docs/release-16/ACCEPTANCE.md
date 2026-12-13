# Mellivora 16 acceptance ledger

Every gate starts pending. Record exact source commit, toolchain,
environment, commands, results, and evidence. Distinguish failed,
not run, unsupported and passed. No fictional completion percentages.

| Gate | Status | Evidence |
| --- | --- | --- |
| Latest 15.x fixes reconciled | Pending | c83c26f baseline only |
| Clean baseline, strict regressions and scorecard | Pending | |
| HBFS v3/v4 compatibility and failure recovery | Pending | |
| HBFS v5 design approval and format safety | Pending | |
| v5 scalable journal and >2 GiB qualification, if included | Pending | |
| Burrows 1.0 and core app journeys | Pending | |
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

## Defect register

For each defect record priority, source path, minimal reproduction,
expected/actual result, proposed smallest correction, regression test,
commit and disposition. P0 and P1 block release unless the owner explicitly
changes supported scope without hiding risk. Do not mark tests passed
until executed. Preserve logs and earlier failed evidence.
