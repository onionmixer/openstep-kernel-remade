# Notices and provenance corrected (plan 1106, D419, 2026-12-23)

Plan 1100 measured the 288 `authored` files outside the SPARC overlay against the reference trees.  Several said "no reference text" or
"consulted for structure only" although their text follows Darwin 0.1.  Plan 1106 put the notices of those reference files into the files and
corrected the statements, as plan 1020 did for the SPARC overlay.  The measurement shows equal text; it does not say who copied what, and the
license judgement is the user's (D017).

| 07 files | reference (Darwin 0.1 `kernel/`) | statement |
|---|---|---|
| `kern/kdp_udp.c` | `kern/kdp_udp.c` | follows it |
| `bsd/netinet/igmp.c` | `bsd/netinet/igmp.c` | four functions follow it |
| `machdep/i386/in_cksum.c`, `machdep/m68k/in_cksum.c` | `machdep/i386/in_cksum.c` | follows it; the m68k `oc_cksum` does not |
| `machdep/i386/APM_i386.c` | `machdep/i386/APM_i386.c`, `APM_BIOS.h` | follows them |
| `machdep/i386/pc_support/PCexception.c`, `PCtimers.c` | the same names | follow them, some names changed |
| `kern/mach_fat.c` | `kern/mach_fat.c` | the selection loop follows it |
| `kern/power.c` | `kern/power.c` | follows it, local names changed |
| `machdep/i386/io_prim.c`, `machdep/i386/bios_asm.s` | the same names | follow them |
| `kern/ns_timer.c` (main, m68k, sparc) | `kern/ns_timer.c`, `machdep/i386/longlong.h` | some functions follow them |
| `kern/callout.c` (main, common) | `kern/thread_call.c` | follows it in part, names and types changed |
| `machdep/i386/machine_clock.c` | `machdep/i386/machine_clock.c` | one function follows it |
| `bsd/dev/i386/conf.c`, `bsd/dev/sparc/conf.c` | `bsd/dev/i386/conf.c` | the table layout and number comments follow it |
| `bsd/ufs/ufs_byte_order.c` | `bsd/ufs/ufs/ufs_byte_order.c` | three functions follow it |

`machdep/m68k/{ashldi3,lshldi3,lshrdi3}.c` followed GCC 2.7.2 `libgcc2.c` in names and order.  They are replaced by `.s` files decoded from
the original bytes (76 bytes each) without reading the GCC text or the `.c` files.

Earlier evidence notes and records keep their dated statements.  Where they say "no reference text" or "structure only" for a file above, this
note supersedes them.  The published git history is unchanged.

Checks: the code tokens of the 20 files are unchanged, and the x86, m68k and SPARC kernels rebuilt from this tree equal the originals.
Record: `09_validation/reconstruction/m9-notices-1106-20261223.json`.
