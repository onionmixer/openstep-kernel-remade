# SPARC `src/machdep/sparc/map_alloc.c` and `fpu_sim.c` (plans 1038 to 1041; D376 to D379, 2026-12-20)

Original `03_original/sparc/binaries/mach_kernel` (SHA-256 prefix `287ababa`).

| File | Text | Functions | Data | File SHA-256 | Result |
|---|---|---|---|---|---|
| `map_alloc.c` | [0xf00aaf0c, 0xf00ab068), 348 B | 2 | none | `afcb5ae17e78395dd15bae33958a4c4ad405f339e86ac890ac25a85c98c703e7` | OBJECT_MATCH |
| `fpu_sim.c` | [0xf00ab068, 0xf00aed50), 15,592 B with ten switch tables (119 words) | 41 | `__data` [0xf011c138, 0xf011c158): the SCCS text `div.c` (28 B) and four zero bytes | `ba3acb50b86ab6146a77900f61bc485ea14a0db976d54d5b5fde9e3bfb0f711c` | OBJECT_MATCH |

No `__bss` and no COMMON symbol in either.

## map_alloc.c

- Functions: `map_alloc` 0xf00aaf0c, `map_free` 0xf00ab034.
- Source. Written to the original bytes (D024). `map_alloc` has the steps of `kmem_alloc` in NeXTMach mk-108.1 `vm/vm_kern.c` (115-205, of these 115-153: round the size, find a range, offset from `VM_MIN_KERNEL_ADDRESS`, reference `kernel_object`, lock, delete, insert, unlock), with `kernel_map` in place of the argument. It differs in this: the search starts at 0, an alignment can be asked for (a second search at the rounded address), and no page is allocated or wired. `map_free` is the statement of `kmem_free` (214-225; also in Darwin 0.1 `vm/vm_kern.c`). The notices and HISTORY of the NeXTMach file (1-64) are in the file. Repository https://github.com/johnsonjh/NeXTMach.git, commit f6bdb9c3268f0eadc545d41bcc0564453b17001e. The license judgement is the user's (D017).
- A trap in the disassembly: the branch at +100 is annulled when it is not taken, so the `sethi` after it does not run, and both `vm_map_remove` (+112) and the second `vm_map_find` (+160) get `kernel_map`, not `kernel_object`.
- Kept as the original has it: the results of `vm_map_remove`, `vm_map_delete` and `vm_map_insert` are not looked at; between giving up the first range and asking for the aligned one the map is not locked.
- The file these two functions were in is not known; they lie between the text of two other groups.

## fpu_sim.c

- Functions, in the original order: `fsi_addmag` 0xf00ab068, `fsi_submag` 0xf00ab218, `_fp_add` 0xf00ab5ac, `_fp_sub` 0xf00ab5ec, `_fp_compare` 0xf00ab644, `_fp_div` 0xf00ab768, `_fp_sqrt` 0xf00abd04, `fsi_fpop` 0xf00ac318, `fpu_simulator` 0xf00ac968, `fp_emulator` 0xf00ac9a4, `fsi_fbranch` 0xf00acb40, `fsi_fmem` 0xf00acd30, `_fp_iu_simulator` 0xf00acfcc, `_fp_mul` 0xf00ad034, `fsi_toinf` 0xf00ad5b0, `fsi_round` 0xf00ad5f8, `fsi_packint` 0xf00ad718, `fsi_packsingle` 0xf00ad810, `fsi_packdouble` 0xf00adabc, `fsi_packext` 0xf00add98, `_fp_pack` 0xf00adff0, `_fp_pack_word` 0xf00ae25c, `fsi_unpackint` 0xf00ae27c, `unpacksingle` 0xf00ae2e8, `unpackdouble` 0xf00ae3e8, `fsi_unpackext` 0xf00ae504, `_fp_unpack` 0xf00ae620, `_fp_unpack_word` 0xf00ae780, `_fp_read_vfreg` 0xf00ae7a0, `_fp_write_vfreg` 0xf00ae7bc, `fpu_normalize` 0xf00ae7d8, `fpu_rightshift` 0xf00ae960, `fpu_set_exception` 0xf00aeac4, `fpu_error_nan` 0xf00aeae4, `fpu_add3wc` 0xf00aeb1c, `fpu_sub3wc` 0xf00aeb54, `fpu_neg2wc` 0xf00aeb8c, `fpu_cmpli` 0xf00aebc0, `_fp_read_word` 0xf00aec1c, `_fp_write_word` 0xf00aec80, `read_iureg` 0xf00aecc8. Thirteen have no symbol in the original; they are static here and the names are ours: `fsi_addmag`, `fsi_submag`, `fsi_fpop`, `fsi_fbranch`, `fsi_fmem`, `fsi_toinf`, `fsi_round`, `fsi_packint`, `fsi_packsingle`, `fsi_packdouble`, `fsi_packext`, `fsi_unpackint`, `fsi_unpackext`.
- Source. Written to the original bytes (D024); no Sun source was looked at (D237). Compared in plans 1039 and 1040 with 6,001 reference files: no function of 100 tokens or more is near a reference and there is no run of 24 equal tokens. Some shorter ones measure up to 0.743 with unrelated short functions; these are not sources.
- Division. One file is the user choice (D379). The same text also matches when [0xf00ab068, 0xf00ad5b0) is a file alone, and [0xf00ad5b0, 0xf00aed50) matched alone in plan 1039; other divisions were not tested. The SCCS text names `div.c`, so the original may have had several files. No instruction of these functions uses the text; that it belongs here is an inference from the order of the data and the name.
- Not decided by the bytes: in `fsi_submag` whether the borrow variable takes the "or" of the three bits or the result of its test; two forms of the `switch` in `_fp_compare`; three forms of the count-down loops in `_fp_div`.
- Kept as the original has it:
  - `fp_emulator`, after the first instruction, tests bits 21-23 for 6; the op2 field is bits 22-24. A floating point branch (op2 6) gives 4 or 5 there, so it is done only as the first instruction of a call. Instructions with op2 3 or 7 and bit 21 clear pass the test.
  - `fp_emulator` writes the state register and moves pc and npc on also when a floating point operate instruction traps.
  - `_fp_div` sets the round bit only when the rest is at least the divisor; when a rest that is not 0 is smaller, the bit copied from the first operand stays.
  - `_fp_sqrt` changes the significand of a positive operand in place. `_fp_pack`, for extended precision with a very small exponent, corrects the exponent by 49 - t and shifts by 49.
  - The store of 0 as the trap code in `fsi_fpop` (+1560) is never reached.
- Interfaces that do not agree with other files of this overlay, kept because the bytes match. `fpu.c` describes the same memory with other names: `struct fsi_fpstate` (48 B) is `struct fsi_state` here, `struct fpctx` begins with `struct fsi_fpctx` (132 B), `struct fsi_regs` is `struct fsi_iregs` (76 B). The name `fs_addr` means offset 28 there (here `fs_w7`, the trap code) and offset 32 here (there `fs_pc`). `fpu.c` passes an `int` as the fourth argument of `fp_emulator` (here `int *`) and an `int *` as the third of `fpu_simulator` (here `struct fsi_fsr *`). `autoconf.c` declares `map_alloc` as `caddr_t` (here `vm_offset_t`). What happens after a link was not looked at.

## Both

- Names from outside: `map_alloc.c` `_kernel_map`, `_kernel_object`, `_lock_done`, `_lock_write`, `_page_mask`, `_vm_map_delete`, `_vm_map_find`, `_vm_map_insert`, `_vm_map_remove`, `_vm_object_reference`; `fpu_sim.c` `__fp_read_pfreg`, `__fp_write_pfreg`, `_fubyte`, `_fuword`, `_suword`. All have a definition or a COMMON symbol (`_kernel_map`, `_kernel_object`, `_page_mask`) in the objects of the SPARC build so far. Three names that had none are defined now: `_map_alloc` (for `autoconf.o`), `_fp_emulator` and `_fpu_simulator` (for `fpu.o`). Checked on the objects; nothing was linked.
- Probes (plan 1039, `10_tools/reconstruction/m4_sparc_fpum.py`, record `09_validation/reconstruction/m4-sparc-fpunpack-1039-20261220.json`; plan 1040, `10_tools/reconstruction/m4_sparc_fpar.py`, record `09_validation/reconstruction/m4-sparc-fparith-1040-20261220.json`): p02 matches in both. Text probe (plan 1041, `10_tools/reconstruction/m4_sparc_fpadopt.py`, record `09_validation/reconstruction/m4-sparc-fpsimn-1041-20261220.json`): compiled before `07_kernel` was changed; the objects equal the p02 objects outside the debug symbols.
- Earlier stages and gates are made in the tree of `10_tools/reconstruction/pre1041_tree.py`, and those before plan 1037 in the tree that `pre1037_tree.py` makes inside that one.
- Compile only. Nothing was linked.
- Adoption: plan 1041, record `09_validation/reconstruction/m4-sparc-fpsim-adopt-20261220.json` (run `m3p1041-cc`).
