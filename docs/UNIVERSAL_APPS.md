# Universal applications

HB PILOT and TesseraGrid are native console applications for the next
Mellivora build. Both are offline and need no extra runtime or network.

- **pilot**: interactive portable PILOT dialect with 24 program lines,
  63 characters per line, 26 numeric and 26 string variables,
  two-digit arithmetic, comparisons, subroutines and deterministic Q
  random numbers. Enter source, /RUN, /LIST, /DROP, /NEW or /QUIT.
  Escape or Ctrl-C cancels line input. Source is RAM-only.
- **tessera**: 64x64 cellular automata with a 32x16 scrolling viewport,
  Life, HighLife and Seeds rules, wrap/bounded edges, deterministic
  random fill, glider seed, editing and single-generation stepping.
  Use WASD or arrows, Space, N, G, R, C, B, T, Q.

Both use the existing 32-bit C runtime and console. They are not
Burrows GUI applications. A GUI frontend and persistence are future
work, and no change is made to the 15.2.0 release.

## Qualification

    python3 tests/test_universal_apps.py
    make programs/pilot.bin programs/tessera.bin

Guest smoke commands: pilot --selftest and tessera --selftest.
Both passed in a fresh 256 MiB disposable HBFS image under QEMU on
2026-12-13, returning to the shell without CPU exceptions. These cases
are in tests/test_runtime.sh. A passing host or cross-build
is not evidence of bare-metal execution.

## Source and licensing

See c/prog/universal/NOTICE.md for the pinned upstream sources.
HB PILOT is GPL-3.0-only. TesseraGrid's independent engine and adapter
remain MIT; the combined Mellivora distribution retains its own terms.

### Operation: Tessera Refined

The TesseraGrid desktop Rust edition is the reference for the 64×64 portable engine. F advances at most 64 generations or stops at a repeating board (history of four previous generations; motion ±1 per axis only on wrap). N also records repeats. Rule/boundary changes and board mutations reset tracking. Period and signed shift are displayed in native graphical or console mode. The shared independent Life, HighLife, Seeds and B0 engine tests and host interactive run validate the behavior; native framebuffer/QEMU and Apple TV acceptance remain separate.
