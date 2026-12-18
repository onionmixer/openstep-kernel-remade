# Notices and provenance corrected (plan 1020, D358, 2026-12-18)

Plan 1019 measured the project files of the SPARC overlay against the reference trees.  Several files said "no reference text" or "consulted
for structure only" although their text follows Darwin 0.1 or NeXTMach.  Plan 1020 put the notices of those reference files into the files,
corrected the statements and replaced `dihelp.c`.  The measurement shows equal text; it does not say who copied what, and the license
judgement is the user's (D017).

| 07 files | reference | statement |
|---|---|---|
| `kern/mach_loader.c` (main, sparc) | Darwin 0.1 `kernel/kern/mach_loader.c` | follows it |
| `kern/miniMon.c` (main, sparc) | Darwin 0.1 `kernel/kern/miniMon.c` | follows it, some names changed |
| `machdep/i386/mem.c` (main, sparc) | Darwin 0.1 `kernel/bsd/dev/i386/mem.c` | follows it |
| `machdep/i386/unix_startup.c` (main), `machdep/sparc/unix_startup.c` | Darwin 0.1 `kernel/machdep/i386/unix_startup.c` | `startup` follows it |
| `bsd/net/if_vtrip.c` (main, sparc) | NeXTMach `net/if_venip.c` | parts follow it, names changed |
| `machdep/sparc/pcb.c` | Darwin 0.1 `kernel/machdep/{i386,ppc}/pcb.c` | same form in six functions, reason not decided |
| `bsd/dev/sparc/zs_async.c` | NeXTMach `nextdev/zs.c`, `nextdev/km.c`, `bsd/tty_pty.c` | same form in parts, reason not decided |
| `machdep/sparc/unix_signal.c` | NeXTMach `next/machdep.c` | same form in parts, reason not decided |
| `machdep/i386/unix_signal.c` (main) | NeXTMach `next/machdep.c` | the missing Regents notice added |
| `bsd/kern/kern_proc.c`, `bsd/kern/kern_exec.c` (main, m68k, sparc), `vm/vnode_pager.c` (main, common, sparc) | Darwin 0.1, same names | some functions follow it |

`machdep/i386/libc/dihelp.c` followed GCC 2.7.2 `libgcc2.c`.  It is replaced by `dihelp.s`, generated from the original bytes by
`10_tools/reconstruction/m4_sparc_dihs.py`, which reads the original image only.

Earlier evidence notes and records keep their dated statements.  Where they say "no reference text" or "structure only" for a file above, this
note supersedes them.  The 274 `authored` rows outside the SPARC overlay were not measured.  The published git history is unchanged.

Checks: the code tokens of the 23 files are unchanged; the recompiled objects (9 x86, 5 m68k, 11 SPARC) have the same sections, relocations and
symbols as before, only the debug entries differ; the 14 helpers and their table match the original.  Record: `09_validation/reconstruction/notices-1020-20261218.json`.
