# SPARC `src/machdep/sparc/` `ipltospl.c`, `mb_machdep.c`, `module.c`, `swift.c`, `vik.c` (plans 1021-1023; D359-D361, 2026-12-18)

Original `03_original/sparc/binaries/mach_kernel` (SHA-256 prefix `287ababa`), fragment A: text [0xf009a0b0, 0xf009b9d8) 6,440 B, 29 functions (26 with a symbol), 87 jump-table words; `__DATA,__data` [0xf01171d8, 0xf0117ad8); `__DATA,__bss` [0xf013149c, 0xf013155c).

| File | Text | Data | Functions | File SHA-256 |
|---|---|---|---|---|
| `ipltospl.c` | [0xf009a0b0, 0xf009a0c4) | none | `ipltospl` | `b8924b8024ef8186c9339850f4d0d963e59a941bc8458b97a7d7ee6aa36a537b` |
| `mb_machdep.c` | [0xf009a0c4, 0xf009a684) | [0xf01171d8, 0xf01172a0) | `mb_mapalloc`, `mb_mapfree`, `mbq_store`, `mbq_retrieve`, `mbq_run`, `swab`, `mb_nbmapalloc` | `40b84e12a394fc85e2e3518f7ebadc6aed172afbc9ee8881ec5198985e5abc6d` |
| `module.c` | [0xf009a684, 0xf009a9f4) | [0xf01172a0, 0xf0117560) | `module_setup`, `srmmu_mmu_log_module_err`, `srmmu_mmu_print_sfsr`, `module_no_wkaround`, `srmmu_writepte`, `srmmu_writeptp` | `a80cd6fadb5668dc52b92a26d334feaa34c9fa90eb6ea28bfe795549955998fa` |
| `swift.c` | [0xf009a9f4, 0xf009afe4) | [0xf0117560, 0xf01176d0) | `swift_vac_init`, `swift_module_identify`, `swift_module_setup`, `swift_mmu_writepte`, `swift_mmu_print_sfsr`, `swift_mmu_writeptp` | `79f12cf8e280e6bff5b110715786777a93b5fb08fa7a42fa7efa0d69332a1f14` |
| `vik.c` | [0xf009afe4, 0xf009b9d8) | [0xf01176d0, 0xf0117ad8) | `vik_vac_init`, `vik_module_identify`, `vik_module_setup`, `vik_mmu_log_module_err`, `mxcc_mmu_log_module_err`, `vik_mmu_print_sfsr`, `vik_mmu_writepte`, `vik_module_wkaround`, `get_vik_rev_level` | `1912883c4bcf90f393c4df3f70acbed983fe20b69ee4a3b4c341e7e3f5e7c42c` |

- All functions are written from the original bytes (D024). The string `@(#)mb_machdep.c 1.37 93/08/04 SMI` names a Sun file; no Sun source was looked at (D237). Plan 1022 found no common run of text with the 6,001 reference files it measured; that is not a proof about other texts.
- Division. The five files are the user choice (D361). Plan 1022 also compiled joined pairs: ipltospl+mb_machdep and module+swift give the original bytes, mb_machdep+module and swift+vik do not (the data of the second file would start 4 B earlier). `mb_machdep.c` is named after its sccsid string; the other file names are provisional.
- Probe (plan 1022, `10_tools/reconstruction/m4_sparc_fam.py`, record `09_validation/reconstruction/m4-sparc-fam-1022-20261218.json`): four iterations; p04 all 29 functions match. Text probe (plan 1023, `10_tools/reconstruction/m4_sparc_faadopt.py`, record `09_validation/reconstruction/m4-sparc-fan-1023-20261218.json`): each file has only the declarations it uses; header values, sections, relocations and non-debug symbols equal p04, except that unused tentative definitions (COMMON) from dropped headers are absent.
- Unnamed in the original: 0xf009a388, 0xf009a4d4, 0xf009a5bc (`mbq_store`, after its panic string, and the provisional names `mbq_retrieve` and `mbq_run`).
- `mb_mapfree` keeps an address load with no use. The text has `if (vac) X; else X;`, which gives these bytes; the tested variable is not decided by them.
- Interfaces that do not agree with other files of this overlay, kept because the bytes match: the second field of `struct map` is an `int` count here and `char *m_name` in `intr_iom.c`; `vik_module_wkaround` passes two arguments to `fix_addr`, which `trap.c` defines with one.
- `__bss` of `mb_machdep.c`: 192 B, five statics at 0, 160, 180, 184 and 188; `zerofill_sparc.analyse` gives the candidate from 46 references, no overlap with the 36 earlier candidates, conclusion reference-inferred, so CODE+BSS_INFERRED. Its contents are zero-fill and cannot be compared.
- Adoption: plan 1023, record `09_validation/reconstruction/m4-sparc-fa-adopt-20261218.json` (run `m3p1023-cc`).
