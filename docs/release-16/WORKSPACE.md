# Mellivora/OS 16 — Magnum Opus

Open [Mellivora-16.code-workspace](../../Mellivora-16.code-workspace) on
`development/mellivora-16`. The current target is 32-bit x86. The version
label stays at 15.2.0 while 16 is in development.

## Build, boot and test

| In VS Code | What happens |
| --- | --- |
| **⇧⌘B** on Mac or **Ctrl+Shift+B** elsewhere | Runs `make full` to build and populate the bootable image. |
| **Tasks: Run Task** → **16: build and boot QEMU (discard guest writes)** | Builds, then starts QEMU with a temporary disk overlay. Quit QEMU to discard guest changes. |
| **Tasks: Run Test Task** | Builds, then runs the Burrows desktop and BHive tests with skips disabled. |
| **Tasks: Run Task** → **16: documentation and status** | Checks docs and version consistency, then displays Git status and the acceptance ledger. |

The build can regenerate `mellivora.img`. Keep any guest data you want to
retain in a separate image. Close the running VM before rebuilding.
The original **Run Mellivora OS (QEMU)** task writes to the working image.

## Continue Burrows 1.0

Read the [plan](PLAN.md) and [acceptance ledger](ACCEPTANCE.md) first.
A3 covers the graphical desktop. Start with the existing changes in
[Burrows](../../kernel/burrows.inc), [Settings](../../programs/bsettings.asm)
and [desktop tests](../../tests/test_desktop.py). Use `git status --short`
to include new files in your review.

For Copilot, open the [version 16 master prompt](../../.github/prompts/mellivora-16-master.prompt.md).
Check the current branch and outstanding changes before continuing.
Record new test results against the actual source you ran.
