# SPARC data files: the eleven x86 data-only files of 07 in the SPARC build (plans 1046 to 1049; D384 to D387, 2026-12-21)

Original `03_original/sparc/binaries/mach_kernel` (SHA-256 prefix `287ababa`). Compile only (no link, no boot).

## The seven compiled unchanged (plans 1046, 1047)

`tty_conf`, `uipc_proto`, `in_proto`, `ufs_tables`, `param`, `counters` and `ioconf` are the 07 x86 texts, compiled for SPARC without change; each object is OBJECT_MATCH at its place in the original `__data` (plan 1046, `09_validation/reconstruction/m5-sparc-datafiles-1046-20261221.json`). Plan 1047 added them to the SPARC compile run (`m3p1047-cc`, `09_validation/reconstruction/m5-sparc-datafiles-adopt-20261221.json`). Nothing in 07 was changed for them.

## The four SPARC forms (plans 1048, 1049)

The other four differ from the x86 texts in the original (plan 1046). Plan 1048 wrote their SPARC forms to the original bytes (D024) and found all four OBJECT_MATCH (`09_validation/reconstruction/m5-sparc-datafiles-forms-1048-20261221.json`); plan 1049 put those texts byte for byte into 07 as SPARC overlay files and added them to the SPARC compile run (`m3p1049-cc`, `09_validation/reconstruction/m5-sparc-datafiles-forms-adopt-20261221.json`).

| File (under `07_kernel/v183.34/sparc/`) | Original range | Defines | File SHA-256 |
|---|---|---|---|
| `src/conf/vers.c` | __data [0xf012f180, 0xf012f1f4), 116 B | `_version`, `_version_major`, `_version_minor`, `_version_variant` | `796001f91e41d4e066e548c05bedc59fab450fd0bda88a16f55c9be7fe273bcb` |
| `src/bsd/kern/init_sysent.c` | __data [0xf010a808, 0xf010adcc), 1,476 B | `_sysent`, `_nsysent` | `48eca40a9eacd32198e2a0443c17e1a070a5f1615b13c516db80f2205097229b` |
| `src/bsd/vfs/vfs_conf.c` | __data [0xf010bfd8, 0xf010c090), 184 B | `_vfssw`, `_vfsNVFS` | `c2dcedf7f50c1080fcf5acc2e6b10d45d8dbab983bee0b2f184d55acb04b4445` |
| `src/bsd/dev/sparc/conf.c` | __data [0xf011c7ac, 0xf011d158), 2,476 B | `_bdevsw`, `_cdevsw`, `_nblkdev`, `_nchrdev` | `b4c1e69e515f088fc4e75d9bbf2bc02c52c058dba41cb7e84c0934259102534e` |

- `src/conf/vers.c`: the SPARC version text of the original; the form is that of the x86 07 file (authored, D024).
- `src/bsd/kern/init_sysent.c`: the 07 main file (NeXTMach / Darwin 0.1, notices kept) with entry 0 `syss(indir,1)` for SPARC (the original has `sy_narg` 1 and a pointer to `_indir`) and the declaration `int indir();`. The definition in `machdep/sparc/trap.c` is `void indir()`; the declaration keeps the file's `int` form, and the bytes do not decide it.
- `src/bsd/vfs/vfs_conf.c`: the 07 main file (NeXTMach, notices kept) without `swapfs` for SPARC: entry 6 is empty in the SPARC original.
- `src/bsd/dev/sparc/conf.c`: new SPARC-only file made from the project-authored `07_kernel/src/bsd/dev/i386/conf.c` (D024): the x86 tables with bdevsw 3 (`d_psize` nodev), cdevsw 14 (seven initializers) and cdevsw 38 (`zs`) as in the original. The file place and the seven-item initializer are not decided by the bytes.
- The added lines of the overlays carry the marker `plan 1048 (SPARC)`, the plan that found the forms; plan 1049 kept the probe texts byte for byte (as plan 977 did; plan 921 renumbered its markers).
- `conf.c` refers to 15 names that no object of the SPARC run defines yet: `_kmclose`, `_kmopen`, `_kmread`, `_kmselect`, `_kmwrite`, `_sdclose`, `_sdioctl`, `_sdopen`, `_sdread`, `_sdsize`, `_sdstrategy`, `_sdwrite`, `_sgclose`, `_sgioctl`, `_sgopen`. Which files of the original define them was not checked here.
- Not verified: link-time name resolution, COMMON sizes and placement, the bytes after each range.
