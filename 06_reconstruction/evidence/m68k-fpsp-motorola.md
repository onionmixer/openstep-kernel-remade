# m68k FPSP from the Motorola .sa sources (plan 1128, D427)

Written by the author of pull request 2 (commit `48593b99d`, there numbered plan 2001) and merged by plan 1128; numbers, paths and the statement of origin are those of this repository. Origin of the files, as set by the project owner (D427): "Motorola reference material on the Internet".

Supersedes, from plan 1128 on, the hybrid `07_kernel/src/machdep/m68k/fpsp.s` + `fpsp.h` of plans 767-771 (`m68k-fpsp.md`). The hybrid files stay in the tree, unchanged, for plans 770-1127 and the gates that restage them.

## Inputs

- `07_kernel/motorola/fpsp/`: the Motorola FPSP `.sa` sources, `fpsp.sa`, the converter `conv.c` and the `Makefile`, 44 files, verbatim except `skeleton.sa` (below). Per-file SHA-256 in `07_kernel/PROVENANCE.tsv`.
- The Makefile's own rules are the build steps:
  - `.sa.o: conv < $*.sa > $*.s; cc -c ${CFLAGS} $*.s` with `CFLAGS=-g`;
  - `fpsp.o: ${TRANS}; ld -r ${TRANS} -o fpsp.o`;
  - `fpsp.h: fpsp.sa conv; conv <fpsp.sa >fpsp.h`.
- The 41 members of `SA`/`TRANS` are 6 more than the 35 NeXTMach mk-108.1 files the hybrid drew on (`bugfix`, `round`, `scale`, `sgetem`, `smovecr`, `tbldo` are not among them).

## The one 4.2 change: `skeleton.sa`

Three edits, each marked `plan 1128`:

1. `jsr copyout` → `jsr _copyout` (`mem_write`).
2. `jsr copyin` → `jsr _copyin` (`mem_read`).
3. The local `copyout:`/`copyin:` routines are wrapped in `#if 0 … #endif`.

Built unchanged, the FPSP gives `__text` 43444 B, 64 B more than the 4.2 region, because the local `copyin`/`copyout` routines are linked in. The 4.2 kernel has no local copies: `mem_write`/`mem_read` call the kernel's `_copyout` (0x400165e) and `_copyin` (0x40016d0). No other line differs.

## Generation

`10_tools/reconstruction/gen_fpsp.py` compiles `conv.c` on the host (unchanged, with `-Dstrcpy=conv_strcpy` and `conv_shim.c`: conv copies overlapping strings and needs the front-to-back copy of the NeXT libc). It writes `07_kernel/v183.34/m68k/generated/fpsp/<member>.s` and `fpsp.h`. `--check` compares the files on disk.

The host conv output equals the output of conv built with `cc` and run on OPENSTEP 4.2 m68k for all 42 files. Without the shim, the comments of `round` and `sgetem` differed.

## Build commands

`06_reconstruction/m68k-l2-compile.cmd` replaces the single `fpsp.s` line with:

- 41 lines `RUNIN stage/fpsp /bin/cc -arch m68k -c -g @R/src/generated/fpsp/<m>.s -o <m>.o`;
- `RUNIN stage/fpsp /bin/ld -arch m68k -r <TRANS> -o @R/stage/M4_fpsp.o`.

The output name `M4_fpsp.o`, the `EXPECT` line and the link command file are unchanged. Staging: `stage_m68k.py --plan 1128` (`M4FILES[1128]` without `fpsp.s`, `M4HEADERS[1128]` without the 07 `fpsp.h`, `OVLFROMDIR` stages `generated/fpsp/` from plan 1128).

## Verification

The tools were `cc-744.13` and `ld` of an OPENSTEP 4.2 m68k system, running in an emulator. The generated files were assembled in a run-directory layout with exactly the commands above.

**The object**

- `M4_fpsp.o`: 92588 B, SHA-256 `f453b249fccb2e77a9e30c9f194ec491db9f8cc94655120d5d9b08b301e1b96a`.
- It is byte-identical to the object the Makefile itself builds with the patched `skeleton.sa`.
- `__text` is 43380 B and `__data` is 36 B, the same sizes as the region [0x409ab9c, 0x40a5510) and its data at 0x40b30ec.

**Comparison with OPENSTEP 4.2 m68k kernels (relocation sites masked)**

The region was compared with two kernels:

- the unpatched 4.2 m68k kernel, at file offset 0x9ab9c;
- the 4.2 Patch 4 m68k kernel, at file offset 0x9ac34.

Each comparison masked 9576 relocation bytes and found 0 differing bytes. The repository's m68k target differs from the unpatched 4.2 kernel only in the version string.

**Relocations**

- 2357 local relocations resolve to the original bytes.
- The 7 `__data` relocations agree with the data at 0x40b30ec.
- The 30 external relocations resolve to the 4.2 kernel's addresses:
  - `fpsp_done` 0x400221e
  - `fpsp_frame_err` 0x4002220
  - `std_trap` 0x4001b3e
  - `_copyin` 0x40016d0
  - `_copyout` 0x400165e
  - `_cpu_type` 0x40b56cc

  `fpsp_done` and `fpsp_frame_err` are the `.globl` labels of `locore.s` (plan 744).

**Symbols**

- The global symbol definitions (names and values) are the same as those of the hybrid object.
- The undefined names are the hybrid's five plus `fpsp_done`. The hybrid encoded those branches as raw `.word` displacements.
- Local symbol names differ (Motorola labels instead of `ADR_<hex>`). `strip -x` removes them.

**The full kernel**

Plan 1128 ran it on the build host (OPENSTEP 4.2 i386, `cc-744.13 -arch m68k`): `stage_m68k.py --plan 1128` and the two command files (runs `m7p1128-m68k-cc`, `m7p1128-m68k-ln`) give `03_original/m68k/binaries/mach_kernel` (`dff6c51c…`) byte for byte, and `M4_fpsp.o` has the SHA-256 above. The other 295 objects are the files of plan 1127. Record `09_validation/reconstruction/m7-m68k-p1128-pr2-merge-20261223.json`.

## Notices

All 41 members and `fpsp.sa` carry the Motorola notice, kept verbatim. `conv.c` and the `Makefile` have no notice. The license judgement is the user's (D017).
