# Origin rows of the x86 function table (plan 1116, 2026-12-23)

`06_reconstruction/functions.tsv`: 985 rows changed (columns source_id, source_revision, source_path, evidence). 07 is not changed.

The measurements are joined by the line of the function record in the linked kernel of run `s6p1113-ln1`, not by name. Plan 1110 joined them by name and did not find names written as `(static x)`. Thresholds are those of plan 1110; a row was read when the recorded origin scores more than .05 lower than the nearest reference, or when the row says `authored`.

## 27 rows with a nearer reference

The nearer reference comes first and the old origin stays.

| function | 07 file | old | new | nearest reference | score | old score |
|---|---|---|---|---|---|---|
| `_vm_pager_put` | `src/vm/vm_pager.c` | darwin01 | nextmach+darwin01 | `nextmach/mk-108.1/vm/vm_pager.c:421` | 1.000 | 0.878 |
| `_vm_object_deactivate_pages` | `src/vm/vm_object.c` | darwin01 | nextmach+darwin01 | `nextmach/mk-108.1/vm/vm_object.c:534` | 1.000 | 0.820 |
| `_thread_halt` | `src/kern/thread.c` | darwin01 | mach4+darwin01 | `mach4/kernel/kern/thread.c:923` | 1.000 | 0.898 |
| `_sched_init` | `src/kern/sched_prim.c` | darwin01+authored | mach4+darwin01+authored | `mach4/kernel/kern/sched_prim.c:169` | 0.944 | 0.567 |
| `_recompute_priorities` | `src/kern/sched_prim.c` | darwin01 | mach4+darwin01 | `mach4/kernel/kern/sched_prim.c:1098` | 1.000 | 0.816 |
| `_sched_thread_continue` | `src/kern/sched_prim.c` | darwin01 | mach4+darwin01 | `mach4/kernel/kern/sched_prim.c:1831` | 0.943 | 0.777 |
| `_vm_region` | `src/vm/vm_map.c` | darwin01 | nextmach+darwin01 | `nextmach/mk-108.1/vm/vm_map.c:2419` | 0.984 | 0.826 |
| `_vmp_invalidate` | `src/kern/mfs_prim.c` | nextmach | darwin01+nextmach | `darwin01/kernel/kern/mapfs.c:1669` | 0.916 | 0.753 |
| `_in_netof` | `src/bsd/netinet/in.c` | nextmach | darwin01+nextmach | `darwin01/kernel/bsd/netinet/in.c:124` | 0.967 | 0.886 |
| `_inet_ntoa` | `src/bsd/netinet/in.c` | nextmach | darwin01+nextmach | `darwin01/kernel/bsd/netinet/in.c:86` | 1.000 | 0.918 |
| `_ast_init` | `src/kern/ast.c` | nextmach | darwin01+nextmach | `darwin01/kernel/kern/ast.c:85` | 1.000 | 0.903 |
| `_printf` | `src/bsd/kern/subr_prf.c` | nextmach | darwin01+nextmach | `darwin01/kernel/bsd/kern/subr_prf.c:162` | 0.805 | 0.641 |
| `_vnode_pager_allocpage` | `src/vm/vnode_pager.c` | nextmach | darwin01+nextmach | `darwin01/kernel/vm/vnode_pager.c:176` | 1.000 | 0.914 |
| `_vnode_pager_findpage` | `src/vm/vnode_pager.c` | nextmach | darwin01+nextmach | `darwin01/kernel/vm/vnode_pager.c:225` | 0.965 | 0.906 |
| `(static pagerfile_bmap)` | `src/vm/vnode_pager.c` | nextmach | darwin01+nextmach | `darwin01/kernel/vm/vnode_pager.c:401` | 0.957 | 0.852 |
| `_vnode_dealloc` | `src/vm/vnode_pager.c` | nextmach | darwin01+nextmach | `darwin01/kernel/vm/vnode_pager.c:1348` | 0.988 | 0.893 |
| `_getargs` | `src/machdep/i386/i386_init.c` | nextmach | darwin01+nextmach | `darwin01/kernel/machdep/i386/i386_init.c:456` | 0.985 | 0.682 |
| `_argstrcpy` | `src/machdep/i386/i386_init.c` | nextmach | darwin01+nextmach | `darwin01/kernel/machdep/i386/i386_init.c:550` | 1.000 | 0.856 |
| `_sendsig` | `src/machdep/i386/unix_signal.c` | nextmach | darwin01+nextmach | `darwin01/kernel/machdep/i386/unix_signal.c:61` | 0.930 | 0.555 |
| `_sigreturn` | `src/machdep/i386/unix_signal.c` | nextmach | darwin01+nextmach | `darwin01/kernel/machdep/i386/unix_signal.c:178` | 0.904 | 0.316 |
| `_ipc_kmsg_free` | `src/ipc/ipc_kmsg.c` | mach4 | darwin01+mach4 | `darwin01/kernel/ipc/ipc_kmsg.c:670` | 0.853 | 0.758 |
| `_unix_syscall` | `src/machdep/i386/trap.c` | nextmach | darwin01+nextmach | `darwin01/kernel/machdep/i386/trap.c:651` | 0.738 | 0.487 |
| `(static zone_free_space_lookup)` | `src/kern/zalloc.c` | mach4 | darwin01+authored | `darwin01/kernel/kern/zalloc.c:510` | 1.000 | 0.000 |
| `_zcram` | `src/kern/zalloc.c` | mach4 | darwin01+mach4 | `darwin01/kernel/kern/zalloc.c:682` | 0.991 | 0.929 |
| `(static zone_free_space_select)` | `src/kern/zalloc.c` | mach4 | darwin01+authored | `darwin01/kernel/kern/zalloc.c:1316` | 1.000 | 0.354 |
| `_zone_init` | `src/kern/zalloc.c` | mach4 | darwin01+mach4 | `darwin01/kernel/kern/zalloc.c:1389` | 0.905 | 0.594 |
| `(static zalloc_canblock)` | `src/kern/zalloc.c` | mach4 | darwin01+mach4+authored | `darwin01/kernel/kern/zalloc.c:1402` | 0.991 | 0.823 |

## 11 rows read and kept

| function | why |
|---|---|
| `_kmread` | the ioflag argument is Darwin's |
| `_kmwrite` | the ioflag argument is Darwin's |
| `_reboot_mach` | both references are equally near; the declaration is Darwin's |
| `-[IONetwork free]` | chance: three lines, another class |
| `_uthread_free` | one call of zfree; written from the bytes |
| `_pgsignal` | the walk over the process group is another one; written from the bytes |
| `(static kern_serv_interrupt_server)` | two lines; the row already says that the body is the same as Darwin's |
| `_uzone_init` | NeXTMach text; the second zone is one zinit call |
| `_pfctlinput` | NeXTMach text; one argument added as the bytes require (form as Darwin, MODIFICATIONS.md) |
| `_tcp_attach` | NeXTMach text; one condition added as the bytes require (form as Darwin, MODIFICATIONS.md) |
| `_sbrelease` | NeXTMach text; the added lines are written from the bytes (plan 187) |

18 more rows have two references within .05 of each other and were kept without reading: `_vm_pager_get`, `_swapin_thread`, `_update_priority`, `_nb_free`, `_uwritec`, `_tcp_timers`, `_in_pcbnotify`, `_task_by_unix_pid`, `_kill_tasks`, `_hardclock`, `_reset_timeout`, `_kmem_mb_alloc`, `_exception_with_continuation`, `_ipc_kmsg_rmqueue`, `_ipc_kmsg_copyout_compat`, `_writetodc`, `_load_init_program`, `_kern_serv_shutdown`.

## 958 rows of files recorded as nearly the same as Darwin (D030)

`source_id` stays `authored`. The row now also names the Darwin function whose text it is near. The counterpart is the function of the same name (same class and whole selector for Objective-C) in the file of the same name, not the one with the best score: common methods such as `init` had been matched to other classes. 9 functions have no such counterpart or too few equal lines (less than half of the 07 lines, or less than .4 of the Darwin lines); their rows are unchanged: `-[IOLogicalDisk readAsyncAt:length:buffer:pending:client:]`, `_destroyEventShmem`, `-[SCSIDisk sdCdbRead:buffer:client:]`, `+[IODevice addToBdevswFromDescription:open:close:strategy:dump:psize:isTape:]`, `-[DriverCmd send:]`, `-[kmDevice dispatchKeyboardEvent:]`, `-[IOAudio(Private) _stopDMAForChannel:]`, `-[IOSVGADisplay mapFrameBufferAtPhysicalAddress:length:]`, `-[IOFrameBufferDisplay mapFrameBufferAtPhysicalAddress:length:]`.

## Found on the way

Function rows name an origin that the row of their file in `07_kernel/PROVENANCE.tsv` does not name:

- copyright lines of that origin are not in the file: `src/bsd/netinet/in_pcb.c`, `src/machdep/i386/trap.c`, `src/vm/vm_object.c`;
- the lines are there, or the reference is not named by path, and only the origin column is incomplete: `src/ipc/ipc_hash.c`, `src/ipc/ipc_marequest.c`, `src/ipc/ipc_object.c`, `src/kern/kalloc.c`, `src/kern/sched_prim.c`, `src/kern/thread.c`, `src/vm/vm_map.c`, `src/vm/vm_pager.c`.

They need a round that changes 07. A comparison of text is not a license judgement.
