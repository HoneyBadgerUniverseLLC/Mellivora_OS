# Dell shell-first qualification — December 15, 2026

Test host: Debian 13 x86_64, Intel Core 2 6600 at 2.40 GHz, 8 GB RAM,
QEMU 10.0.13. Tests used a single-vCPU VM and temporary QEMU disk writes.
These are virtualization results, not a bare-metal acceptance or endurance pass.

## Initial refactor (3770518)

The transferred image hash matched. Offline HBFS verification was clean, and
the directory inventory contained none of the 20 retired desktop names or the
/Burrows directory. Under KVM the kernel booted, but both shell_scope_test and
hello timed out after launching a ring-3 program. Disabling APIC did not fix
hello. The register dump showed EIP=1, CPL=0, null data selectors and the task
page directory. Under Dell TCG the three graphics modes, return to the shell,
syscall validation, copy-on-write, HBFS metadata and background-job cleanup
passed.

## Corrected candidate (e60c1ef)

The x86 entry paths now normalize flat data selectors and clear DF while
preserving the interrupt frame. The IDT gate installer preserves EAX so
repeated gate registrations retain their full offset. These are necessary
kernel corrections, not new feature scope.

The Mac lint, boot and segment/graphics test passed before transfer. SHA-256
was checked on both machines.

| Dell KVM test | Result |
|---|---|
| Offline HBFS scan and desktop-free inventory | PASS; 374 files, six directories, no old desktop names |
| Boot, selector regression, retired desktop ABI, 640x480/800x600/1024x768 and hello after restore | PASS |
| Syscall validation, COW, HBFS metadata, background-job cleanup | PASS |
| Install, register, execute, remove and unregister package; repair | PASS; REPAIR_CLEAN |

Evidence: on the Dell, `~/Developer/Mellivora16-shell-e60c1ef-qa/logs/`.
Initial failing KVM and passing TCG traces are in
`~/Developer/Mellivora16-shell-3770518-qa/logs/`. The older standalone
Mellivora instance was stopped with owner authorization; three other
libvirt guests were left running.

No physical installation, reboot, full runtime matrix, 24-hour endurance
test or GitHub publication is claimed by this focused check.

Verified image SHA-256: `ae5a95e4fe212a9ba44b17235c0dfef5cb01a42f9f5093c731e2d6aefbff2a7a`.
