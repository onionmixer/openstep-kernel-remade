# Missing notices put in (plan 1109, D419, 2026-12-23)

Plan 1108 measured the 130 files of mixed origin (`09_validation/reconstruction/m9-notices-scan-1108-20261223.json`) and listed the files in
which a notice of a reference file is missing.  Plan 1109 put those notices into the files.  Only comments changed: the code tokens are the
same and the three kernels rebuilt from this tree are byte-identical to the originals.  The measurement shows equal text; it does not say who
copied what, and the license judgement is the user's (D017).

## The text follows the reference, the head said "structure only" or named no reference; statement and notices corrected

| 07 file | notices put in (reference tree, lines) |
|---|---|
| `src/kern/kdp.c` | `darwin01/kernel/kern/kdp.c:25-28` |
| `src/machdep/i386/i386_init.c` | `darwin01/kernel/machdep/i386/i386_init.c:25-28` |
| `src/machdep/i386/machdep.c` | `darwin01/kernel/machdep/i386/machdep.c:25-28`, `nextmach/mk-108.1/next/machdep.c:92-98` |
| `v183.34/sparc/src/machdep/sparc/machdep.c` | `darwin01/kernel/machdep/i386/machdep.c:25-28`, `darwin01/kernel/machdep/ppc/machdep.c:25-38`, `nextmach/mk-108.1/next/machdep.c:92-98` |
| `src/kern/mach_net.c` | `darwin01/kernel/kern/mach_net.c:1-23`, `darwin01/kernel/kern/mach_net.c:25-32` |
| `src/machdep/i386/unix_signal.c` | `darwin01/kernel/machdep/i386/unix_signal.c:1-23`, `darwin01/kernel/machdep/i386/unix_signal.c:25-26` |
| `src/machdep/m68k/machine_clock.c` | `darwin01/kernel/machdep/i386/longlong.h:1-23`, `darwin01/kernel/machdep/i386/longlong.h:25-28` |

## The origin was right, one notice of the reference file was missing

| 07 file | notices put in (reference tree, lines) |
|---|---|
| `src/machdep/m68k/trap.c` | `nextmach/mk-108.1/next/trap.c:108-114` |
| `v183.34/sparc/src/machdep/sparc/trap.c` | `nextmach/mk-108.1/next/trap.c:108-114` |
| `src/machdep/m68k/shutdown.c` | `nextmach/mk-108.1/next/machdep.c:92-98` |
| `src/kern/sched.h` | `nextmach/mk-108.1/kern/sched.h:1-8`, `nextmach/mk-108.1/kern/sched.h:79-86` |
| `src/bsd/netinet/tcp_input.c` | `nextmach/mk-108.1/netinet/tcp_input.c:8-20` |
| `v183.34/m68k/src/bsd/netinet/tcp_input.c` | `nextmach/mk-108.1/netinet/tcp_input.c:8-20` |
| `v183.34/sparc/src/bsd/netinet/tcp_input.c` | `nextmach/mk-108.1/netinet/tcp_input.c:8-20` |

## Only the marked lines follow the reference; the other notices of that reference file were missing

| 07 file | notices put in (reference tree, lines) |
|---|---|
| `src/ipc/ipc_right.c` | `darwin01/kernel/ipc/ipc_right.c:25-44` |
| `src/bsd/netinet/if_ether.c` | `darwin01/kernel/bsd/netinet/if_ether.c:25`, `darwin01/kernel/bsd/netinet/if_ether.c:26-59` |
| `src/bsd/kern/kern_fork.c` | `darwin01/kernel/bsd/kern/kern_fork.c:25`, `darwin01/kernel/bsd/kern/kern_fork.c:26-64` |
| `v183.34/sparc/src/bsd/kern/kern_fork.c` | `darwin01/kernel/bsd/kern/kern_fork.c:25`, `darwin01/kernel/bsd/kern/kern_fork.c:26-64` |
| `src/bsd/kern/init_sysent.c` | `darwin01/kernel/bsd/kern/init_sysent.c:25` |
| `v183.34/sparc/src/bsd/kern/init_sysent.c` | `darwin01/kernel/bsd/kern/init_sysent.c:25` |
| `v183.34/m68k/src/bsd/kern/init_sysent.c` | `darwin01/kernel/bsd/kern/init_sysent.c:25` |
| `src/bsd/netinet/in_proto.c` | `darwin01/kernel/bsd/netinet/in_proto.c:25`, `darwin01/kernel/bsd/netinet/in_proto.c:26-59` |
| `v183.34/m68k/src/bsd/kern/kern_clock.c` | `darwin01/kernel/bsd/kern/kern_clock.c:25`, `darwin01/kernel/bsd/kern/kern_clock.c:26-64` |
| `v183.34/sparc/src/bsd/kern/kern_clock.c` | `darwin01/kernel/bsd/kern/kern_clock.c:25`, `darwin01/kernel/bsd/kern/kern_clock.c:26-64` |
| `v183.34/m68k/src/bsd/netinet/in_pcb.c` | `darwin01/kernel/bsd/netinet/in_pcb.c:25`, `darwin01/kernel/bsd/netinet/in_pcb.c:26-59` |
| `v183.34/m68k/src/bsd/netinet/ip_icmp.c` | `darwin01/kernel/bsd/netinet/ip_icmp.c:25`, `darwin01/kernel/bsd/netinet/ip_icmp.c:26-59` |
| `v183.34/m68k/src/machdep/m68k/machspl.h` | `darwin01/kernel/machdep/i386/machspl.h:25-49` |
| `v183.34/m68k/src/machdep/m68k/pmap.h` | `darwin01/kernel/machdep/i386/pmap.h:25-28` |
| `v183.34/m68k/src/machdep/m68k/thread.h` | `darwin01/kernel/machdep/i386/thread.h:25-28`, `darwin01/kernel/machdep/ppc/thread.h:25-32`, `darwin01/kernel/machdep/ppc/thread.h:33-41` |
| `src/bsd/kern/kern_subr.c` | `darwin01/kernel/bsd/kern/kern_subr.c:1-23`, `darwin01/kernel/bsd/kern/kern_subr.c:25`, `darwin01/kernel/bsd/kern/kern_subr.c:26-64` |
| `v183.34/m68k/src/kern/ns_timer.c` | `nextmach/mk-108.1/next/machdep.c:92-98`, `nextmach/mk-108.1/sys/callout.h:1-6` |

## No notice added; the provenance statement corrected

| 07 file | notices put in (reference tree, lines) |
|---|---|
| `src/machdep/m68k/video.c` | (statement only) |
| `src/machdep/m68k/udivdi3.c` | (statement only) |
| `src/machdep/m68k/umoddi3.c` | (statement only) |
| `src/machdep/m68k/bdiv.c` | (statement only) |
| `src/machdep/m68k/dword.h` | (statement only) |

## Not changed

`kern/mfs_prim.c` (main and m68k): the notice that the measurement listed is in the files already with the same copyright sentence.

The union member names in `machdep/m68k/dword.h` (`ll`, `s.high`, `s.low`) are those of GCC 2.7.2 `libgcc2.c`; the head says so.  Whether to
rename them is left to the user.
