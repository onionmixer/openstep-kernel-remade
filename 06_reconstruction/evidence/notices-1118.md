# Notices of seven files and the origin column of 16 rows (plan 1118, D419, 2026-12-23)

The function tables of plans 1114-1116 showed seven files whose text follows NeXTMach, Mach4 or Net/2 in part while the file did not carry that
reference's notices, and rows whose origin column named only Darwin 0.1.  Plan 1117 drafted the comments (`06_reconstruction/evidence/notices-draft-1117.diff`);
plan 1118 put them into 07 with the date line filled in and one citation widened (`kern/thread.c`: `:1822-1825`).  Only comments changed: the code
tokens are the same.  Equal text does not say who copied what, and the license judgement is the user's (D017).

| 07 file | what follows the reference | notices put in (reference tree, lines) |
|---|---|---|
| `src/vm/vm_object.c` | body of vm_object_deactivate_pages, form of vm_object_hash, panic string of vm_object_cache_trim (NeXTMach) | `nextmach/mk-108.1/vm/vm_object.c:1-6`, `nextmach/mk-108.1/vm/vm_object.c:11` |
| `src/kern/thread.c` | tmp_address/tmp_object lines and the POLICY_INTERACTIVE test (NeXTMach); sleep_time lines (NeXTMach and Mach4) | `nextmach/mk-108.1/kern/thread.c:1-8`, `nextmach/mk-108.1/kern/thread.c:364` |
| `src/kern/task.c` | allocation of u_address, utask_zero and utask_free (NeXTMach) | `nextmach/mk-108.1/kern/task.c:1-7` |
| `src/kern/thread.h` | fields tmp_address and tmp_object (NeXTMach) | `nextmach/mk-108.1/kern/thread.h:1-8` |
| `src/machdep/i386/trap.c` | u area lines marked plan 273, parts of unix_syscall, unix_syscall_return and check_for_ast (NeXTMach next/trap.c) | `nextmach/mk-108.1/next/trap.c:2`, `nextmach/mk-108.1/next/trap.c:108-114` |
| `src/bsd/netinet/in_pcb.c` | parts of in_pcbnotify (Net/2), written from the original bytes | `net2/sys/netinet/in_pcb.c:1-34` |
| `v183.34/m68k/src/bsd/netinet/in_pcb.c` | the same (m68k copy; the block lies outside the marker blocks) | `net2/sys/netinet/in_pcb.c:1-34` |
| `v183.34/sparc/src/driverkit/sparc/SPARCKernDeviceDescription.m` | two methods have the shape of methods of the superclass in KernDeviceDescription.m, nearly the same as Darwin 0.1 (D030: statement, no notice) | none (statement only) |
| `src/ipc/ipc_marequest.c` | the call of ipc_notify_msg_accepted in ipc_marequest_destroy (Mach4) | `mach4/kernel/ipc/ipc_marequest.c:1-28` |

Rows of `07_kernel/PROVENANCE.tsv` only (files unchanged; the copyright lines of the reference are already in each file): `src/ipc/ipc_hash.c`, `src/ipc/ipc_object.c`, `src/kern/kalloc.c`, `src/kern/sched_prim.c`, `src/vm/vm_map.c`, `src/vm/vm_pager.c`, `v183.34/m68k/src/vm/vm_pager.c`, `v183.34/sparc/src/kern/kalloc.c`.
The two copies in `v183.34/` were found in plan 1118 by looking for overlay copies of the 14 files of plan 1117.  Every changed row now names the
tree in the origin column, its repository and commit (Net/2: the TUHS file `in_pcb.c 7.14`, SHA-256 `532faf33...`) and the reference lines.

Result: the three kernels built from today's 07 are byte-identical to the originals (x86 `s6p1118-ln1`, m68k `m7p1118-m68k-ln`, SPARC `m3p1118-cc`).
Against the objects of plan 1113 only debug records differ (SPARC 20, m68k 5, x86 21 objects); no other difference.  Gates 116, tests 71, all fine.

Not changed: the line numbers in the "edited file :N" notes of `06_reconstruction/functions.tsv` are those of the time they were written (379 of 2,040 no
longer point at their function before this plan); the m68k and SPARC function tables name the 07 commit their lines belong to (`7735da8aa`).
