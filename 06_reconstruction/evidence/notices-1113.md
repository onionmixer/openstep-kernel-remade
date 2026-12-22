# Notices and statements of files without a measured function (plan 1113, D419, 2026-12-23)

Plan 1112 compared the files without a function body line by line (`06_reconstruction/evidence/lines-1112.md`).  Plan 1113 put the missing
notices into four files and corrected the statement of two.  Only comments changed: the code tokens are the same.  Equal text does not say who
copied what, and the license judgement is the user's (D017).

| 07 file | what follows the reference | notices put in (reference tree, lines) |
|---|---|---|
| `src/mach_debug/zone_info.h` | lines marked plan 349: zone_free_space_info_t, zone_free_space_chunk_t and their array types | `darwin01/kernel/mach_debug/zone_info.h:1-23` |
| `src/mach_debug/mach_debug_types.defs` | lines marked plan 349: the four free-space MIG types | `darwin01/kernel/mach_debug/mach_debug_types.defs:1-23` |
| `src/mach_debug/mach_debug.defs` | routine host_zone_free_space_info | `darwin01/kernel/mach_debug/mach_debug.defs:1-23`, `darwin01/kernel/mach_debug/mach_debug.defs:25-44`, `darwin01/kernel/mach_debug/mach_debug.defs:45-47` |
| `src/kern/task.h` | field `u_address` of struct task | `nextmach/mk-108.1/kern/task.h:1-7` |
| `src/driverkit/diskstruct.h` | the whole file is nearly the same as Darwin 0.1 driverkit-1/driverkit/diskstruct.h (D030: statement, no notice) | none (statement only) |
| `src/kern/ipc_mig.c` | the old-IPC entry points `msg_send_from_kernel`, `msg_send`, `msg_receive`, `msg_rpc` are adapted from Darwin 0.1 (notices already in the file) | none (statement only) |

Rows of `07_kernel/PROVENANCE.tsv` only (files unchanged): `src/mach_debug/mach_debug_server.c` (the Darwin part of the MIG input),
`src/machdep/m68k/ev_vars.h`, `src/bsd/dev/i386/conf.c` and `v183.34/sparc/src/bsd/dev/sparc/conf.c` (the NeXTMach file with equal lines is
named).  New rows: the 22 headers of `generated/` that had none.

Before this, every head comment and provenance row that plays a reference down ("structure only", "consulted", "may resemble", "no reference
text", "structure as") was compared with the measurements of plans 1019, 1100, 1108 and 1110.  `src/kern/ipc_mig.c` was the only file whose
statement contradicted them.
