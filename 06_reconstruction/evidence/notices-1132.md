# Plan 1132: the Darwin 0.1 notices in SUNMouse.h (2026-12-24, D431)

- File: `07_kernel/nextdev_private/bsd/dev/sparc/SUNMouse.h`. Its head says "near Darwin 0.1 kernel/bsd/dev/ppc/PPCMouse.h" (token ratio 0.61), not "nearly the same", so plan 1131 had left it out. `bsd/dev/sparc/PCPointer.h` (0.675 to the i386 file it names) had got its notices there.
- Lines 1-23 of `PPCMouse.h` (Apple, APSL 1.0) and its line 25 (NeXT, a `//` comment) byte for byte, then the Modified line; the text after the old head comment is unchanged.
- No other 07 file says that it is near a Darwin file without either carrying notices or being a "nearly the same" file under D030, except `NSPanel.h`, `TimesItalic14.h` (layout only) and four `vers.c` (the output form of a tool).
- Stages: one SPARC entry changed; the m68k and x86 stages are those of plan 1131, file for file.
- Build: SPARC `m3p1132-cc`, m68k `m7p1132-m68k-cc` and `-ln`, x86 `s6ma-*` and `s6p1132-ln1`; the three kernels equal the originals (33469393..., dff6c51c..., 287ababa...). Objects against plan 1131: SPARC 410 objects, 396 the same file, 14 with other debug records only; m68k 296 objects, 296 the same file, 0 with other debug records only; x86 403 objects, 388 the same file, 15 with other debug records only; no other difference.
- Gates 123, all ok; tests 78, all OK. Record `09_validation/reconstruction/m9-notices-1132-20261224.json`.
- The notices do not settle the licence of the whole tree (D017).
