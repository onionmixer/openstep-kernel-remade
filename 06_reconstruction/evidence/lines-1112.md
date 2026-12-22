# Files without a function body, measured line by line (plan 1112, D419, 2026-12-23)

The earlier measures (plans 1019, 1100, 1108, 1110) compare functions, so headers, tables, assembly and MIG definitions were not measured.
Plan 1112 compared 380 files (296 `.h`, 55 `.c`, 21 `.s`, 6 `.defs`, 2 `.m`) with 4821 reference files, line by line, comments left out.  07_kernel was not
changed.  Equal lines do not show who copied what, and the license judgement is the user's (D017).  All files and numbers:
`09_validation/reconstruction/m9-lines-1112-20261223.json`.

## A notice of the reference is missing

| 07 file | reference | lines that only this reference explains |
|---|---|---|
| `src/mach_debug/zone_info.h` | `darwin01/kernel/mach_debug/zone_info.h` | 11 |
| `src/mach_debug/mach_debug_types.defs` | `darwin01/kernel/mach_debug/mach_debug_types.defs` | 4 |
| `src/mach_debug/mach_debug.defs` | `darwin01/kernel/mach_debug/mach_debug.defs` | 3 |
| `src/kern/task.h` | `nextmach/mk-108.1/kern/task.h` | 1 |

The three `mach_debug` files say "structure as Darwin 0.1"; the type, field and argument names are those of Darwin too.

## Only the statement is incomplete

| 07 file | finding |
|---|---|
| `src/driverkit/diskstruct.h` | 43 of 45 lines are those of darwin01/driverkit-1/driverkit/diskstruct.h; the head says "same names and values", D030 asks for "nearly the same as Darwin 0.1" |
| `src/machdep/m68k/ev_vars.h` | 45 declarations are also in nextmach/mk-108.1/nextdev/ev_vars.h, which is not named; the 50 names are in the symbol table of the original |
| `src/bsd/dev/i386/conf.c` | 18 distinct lines are also in nextmach/mk-108.1/next/conf.c, which is not named; the entries are fixed by the original table |
| `v183.34/sparc/src/bsd/dev/sparc/conf.c` | 19 distinct lines are also in nextmach/mk-108.1/next/conf.c, which is not named; the entries are fixed by the original table |

## No row in PROVENANCE.tsv

`generated/cputypes.h`, `generated/dli.h`, `generated/en.h`, `generated/ether.h`, `generated/gdb.h`, `generated/hy.h`, `generated/imp.h`, `generated/loop.h`, `generated/mach_ipc_test.h`, `generated/mach_machine_routines.h`, `generated/mach_pcsample.h`, `generated/nfs_client.h`, `generated/nfs_server.h`, `generated/nfsmeas.h`, `generated/norma_ipc.h`, `generated/od.h`, `generated/pty.h`, `generated/quota.h`, `generated/secure_nfs.h`, `generated/sun_lock.h`, `generated/sun_nfs.h`, `generated/sun_rpc.h` (written by `gen_config_headers.py`).

## Looked at, nothing due

- MIG output (`*_server.c`, `src/mach/*.c`, `kern_server_*.c`): equal to the MIG output in NeXTMach because the same generator wrote both.
- One-line `generated/*.h`: a macro and a value.
- `driverkit/KernStringList.h`: the header of the real machine, verbatim.
- `ipc/ipc_machdep.h`, `kern/parallel.h`: every line is explained by the reference whose notice is in the file.
- `sparc/reg.h`, `sparc/ast.h`: three lines and one line.
- `m68k/mon/global.h`: not staged since plan 583; its reference and notice are named in the file.
- 46 files say "nearly the same" as Darwin 0.1 (D030); their equal lines are explained by that sentence.

## Not measured

Text that a generator holds inside `fprintf` (`conf/ioconf.c` follows `mkioconf.c`), converted assembly (`fpsp.s`, named in its head), and comments.
