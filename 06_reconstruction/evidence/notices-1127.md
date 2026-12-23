# Plan 1127: Darwin 0.1 notices in four SPARC "nearly the same" files (2026-12-23, D426)

- Files in `07_kernel/v183.34/sparc/src/bsd/dev/sparc/`: `EventSrcPCKeyboard.m`, `EventSrcPCPointer.m`, `kmDevice.m` (reference: the file of the same name in Darwin 0.1 `kernel/bsd/dev/i386/`) and `TYPE5Keyboard.m` (reference `PS2Keyboard.m`, for the ObjC part; the C functions are written from the bytes).
- Why: more than half of the eight-word pieces of their comments stand in the reference (0.701, 0.654, 0.635, 0.503; SDK header comments not subtracted). They meet the measure of D425 but were left out of its count of 46, because plan 1100 did not measure the SPARC overlays. With plan 1126, 50 D030 files carry such notices.
- In each file, as in plan 1126: the head sentence "without Darwin's notices" is replaced; lines 1-23 of the reference (Apple, APSL 1.0) byte for byte; its NeXT copyright line, closed with ` */`; the Modified line. Code tokens are unchanged.
- `AGENTS.md`: the D030 exception now names the files designated by D425 and D426 (approved by the user).
- Build: SPARC `m3p1127-cc`, m68k `m7p1127-m68k-cc` and `-ln`, x86 `s6lx-*` and `s6p1127-ln1` (the x86 and m68k inputs are those of plan 1126); the three kernels equal the originals (33469393..., dff6c51c..., 287ababa...). Against plan 1126: SPARC 410 objects, 392 the same file, 18 with other debug records only; m68k 296 objects, 296 the same file, 0 with other debug records only; x86 403 objects, 388 the same file, 15 with other debug records only; no other difference.
- Gates 120, all ok; tests 75, all OK. Record `09_validation/reconstruction/m9-notices-1127-20261223.json`.
- The notices do not settle the licence of the whole tree (D017).
