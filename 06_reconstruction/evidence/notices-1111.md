# Missing notices put in (plan 1111, D419, 2026-12-23)

Plan 1110 measured the 555 files with a single recorded origin (`09_validation/reconstruction/m9-notices-scan-1110-20261223.json`) and listed
40 files in which functions follow a reference file whose notice was missing.  Plan 1111 put those notices into 39 of them and into three
overlay copies that must equal their main file outside the marked blocks; in `SPARCKernBus.m` only the statement was corrected (D030).  Only
comments changed: the code tokens are the same.  The measurement shows equal text; it does not say who copied what, and the license judgement
is the user's (D017).

In three copies the notice now stands twice, because it was already inside a marked block: m68k `in_pcb.c` and `ip_icmp.c`, common
`tcp_output.c`.

| 07 file | functions measured (name in the reference) | notices put in (reference tree, lines) |
|---|---|---|
| `src/bsd/kern/kern_shutdown.c` | `boot`, `unmount_all` | `nextmach/mk-108.1/next/machdep.c:92-98` |
| `src/bsd/kern/kern_sig.c` | `gsignal`, `pgsignal` | `darwin01/kernel/bsd/kern/kern_sig.c:1-23`, `darwin01/kernel/bsd/kern/kern_sig.c:25`, `darwin01/kernel/bsd/kern/kern_sig.c:26-64` |
| `src/bsd/kern/kern_time.c` | `inittodr` | `darwin01/kernel/bsd/kern/kern_time.c:1-23`, `darwin01/kernel/bsd/kern/kern_time.c:25`, `darwin01/kernel/bsd/kern/kern_time.c:26-59` |
| `src/bsd/kern/subr_prf.c` | `printf`, `sprintf`, `log` (`addlog`), `_printf` | `darwin01/kernel/bsd/kern/subr_prf.c:1-23`, `darwin01/kernel/bsd/kern/subr_prf.c:25`, `darwin01/kernel/bsd/kern/subr_prf.c:26-64` |
| `src/bsd/net/if.c` | `if_qflush`, `if_down_all` | `darwin01/kernel/bsd/net/if.c:1-23`, `darwin01/kernel/bsd/net/if.c:25`, `darwin01/kernel/bsd/net/if.c:26-61` |
| `src/bsd/netinet/in.c` | `in_netof`, `inet_ntoa`, `in_addmulti`, `in_delmulti` | `darwin01/kernel/bsd/netinet/in.c:1-23`, `darwin01/kernel/bsd/netinet/in.c:25`, `darwin01/kernel/bsd/netinet/in.c:26-59` |
| `src/bsd/netinet/in_pcb.c` | `in_pcbnotify` | `darwin01/kernel/bsd/netinet/in_pcb.c:1-23`, `darwin01/kernel/bsd/netinet/in_pcb.c:25`, `darwin01/kernel/bsd/netinet/in_pcb.c:26-59` |
| `src/bsd/netinet/ip_icmp.c` | `icmp_sendMaskPacket` | `darwin01/kernel/bsd/netinet/ip_icmp.c:1-23`, `darwin01/kernel/bsd/netinet/ip_icmp.c:25`, `darwin01/kernel/bsd/netinet/ip_icmp.c:26-59` |
| `src/bsd/netinet/ip_output.c` | `ip_setmoptions`, `ip_getmoptions`, `ip_freemoptions`, `ip_mloopback` | `darwin01/kernel/bsd/netinet/ip_output.c:1-23`, `darwin01/kernel/bsd/netinet/ip_output.c:25`, `darwin01/kernel/bsd/netinet/ip_output.c:26-59` |
| `src/bsd/netinet/tcp_output.c` | `tcp_output` | `net2/sys/netinet/tcp_output.c:1-34` |
| `src/bsd/netinet/tcp_subr.c` | `tcp_drop`, `tcp_ctlinput` | `net2/sys/netinet/tcp_subr.c:1-34` |
| `src/bsd/netinet/tcp_timer.c` | `tcp_timers` | `net2/sys/netinet/tcp_timer.c:1-34` |
| `src/bsd/netinet/udp_usrreq.c` | `udp_ctlinput` | `darwin01/kernel/bsd/netinet/udp_usrreq.c:1-23`, `darwin01/kernel/bsd/netinet/udp_usrreq.c:25`, `darwin01/kernel/bsd/netinet/udp_usrreq.c:26-59` |
| `src/ipc/ipc_init.c` | `ipc_bootstrap`, `ipc_init` | `darwin01/kernel/ipc/ipc_init.c:1-23`, `darwin01/kernel/ipc/ipc_init.c:25-44`, `darwin01/kernel/ipc/ipc_init.c:48-72` |
| `src/ipc/ipc_kmsg.c` | `ipc_kmsg_rmqueue`, `ipc_kmsg_clean_body` (`ipc_kmsg_clean_body_compat`), `ipc_kmsg_clean_partial` (`ipc_kmsg_clean_partial_compat`), `ipc_kmsg_free`, `ipc_kmsg_put_to_kernel`, `ipc_kmsg_copyin_compat_from_kernel`, `ipc_kmsg_copyout_compat` | `darwin01/kernel/ipc/ipc_kmsg.c:1-23`, `darwin01/kernel/ipc/ipc_kmsg.c:25-44`, `darwin01/kernel/ipc/ipc_kmsg.c:48-72` |
| `src/ipc/ipc_mqueue.c` | `ipc_mqueue_send_interrupt` | `darwin01/kernel/ipc/ipc_mqueue.c:1-23`, `darwin01/kernel/ipc/ipc_mqueue.c:25-44`, `darwin01/kernel/ipc/ipc_mqueue.c:48-72` |
| `src/ipc/ipc_port.c` | `ipc_port_dngrow`, `ipc_port_lock_mqueue`, `ipc_port_set_seqno` | `mach4/kernel/ipc/ipc_port.c:1-28` |
| `src/ipc/mach_msg.c` | `msg_send_trap`, `msg_rpc_trap` | `darwin01/kernel/ipc/mach_msg.c:1-23`, `darwin01/kernel/ipc/mach_msg.c:25-44`, `darwin01/kernel/ipc/mach_msg.c:48-72` |
| `src/kern/ast.c` | `ast_init`, `ast_check` | `darwin01/kernel/kern/ast.c:1-23`, `darwin01/kernel/kern/ast.c:25-49`, `mach4/kernel/kern/ast.c:1-28` |
| `src/kern/exception.c` | `exception_with_continuation`, `exception`, `exception_from_kernel`, `exception_raise_continue_slow`, `exception_raise_continue_fast` | `darwin01/kernel/kern/exception.c:1-23`, `darwin01/kernel/kern/exception.c:25-49` |
| `src/kern/mach_clock.c` | `service_timer`, `init_timeout_element`, `set_timeout`, `reset_timeout` | `darwin01/kernel/kern/mach_clock.c:1-23`, `darwin01/kernel/kern/mach_clock.c:25-49` |
| `src/kern/zalloc.c` | `zone_free_space_hash`, `zone_free_space_hint`, `zone_free_space_hint_insert`, `zone_free_space_hint_delete`, `zone_free_space_hint_prepend`, `zone_free_space_hint_append`, `zone_free_space_lookup`, `zinit`, `zcram`, `zone_free_space_add`, `zone_collect`, `zone_free_space_reclaim`, `zget_space`, `zone_free_space_alloc`, `zone_free_space_select`, `zone_bootstrap`, `zone_init`, `zalloc_canblock`, `zalloc`, `zalloc_noblock`, `zchange`, `host_zone_info`, `host_zone_free_space_info` | `darwin01/kernel/kern/zalloc.c:1-23`, `darwin01/kernel/kern/zalloc.c:25-49`, `darwin01/kernel/kern/zalloc.c:50-51` |
| `src/kernserv/kern_server.c` | `kern_serv_load_objc`, `kern_serv_shutdown`, `kern_serv_interrupt_server`, `kern_serv_kernel_task_port` | `darwin01/kernel/kernserv/kern_server.c:1-23` |
| `src/machdep/i386/rtc.c` | `writetodc` | `darwin01/kernel/bsd/dev/i386/rtc.c:1-23`, `darwin01/kernel/bsd/dev/i386/rtc.c:25-31` |
| `src/uxkern/ux_exception.c` | `ux_handler`, `ux_handler_init` | `darwin01/kernel/uxkern/ux_exception.c:1-23` |
| `src/vm/vm_kern.c` | `kmem_alloc`, `kmem_alloc_pageable`, `kmem_alloc_pages`, `kmem_suballoc`, `kmem_alloc_zone`, `kmem_mb_alloc` | `darwin01/kernel/vm/vm_kern.c:1-23`, `darwin01/kernel/vm/vm_kern.c:25-49` |
| `src/vm/vm_resident.c` | `vm_page_deactivate` | `nextmach/mk-108.1/vm/vm_resident.c:1-6`, `nextmach/mk-108.1/vm/vm_resident.c:7-13` |
| `v183.34/common/src/bsd/kern/subr_prf.c` | `printf`, `sprintf`, `log` (`addlog`) | `darwin01/kernel/bsd/kern/subr_prf.c:1-23`, `darwin01/kernel/bsd/kern/subr_prf.c:25`, `darwin01/kernel/bsd/kern/subr_prf.c:26-64` |
| `v183.34/m68k/src/bsd/kern/kern_shutdown.c` | `boot`, `unmount_all` | `nextmach/mk-108.1/next/machdep.c:92-98` |
| `v183.34/m68k/src/bsd/kern/subr_prf.c` | `printf`, `sprintf`, `log` (`addlog`) | `darwin01/kernel/bsd/kern/subr_prf.c:1-23`, `darwin01/kernel/bsd/kern/subr_prf.c:25`, `darwin01/kernel/bsd/kern/subr_prf.c:26-64` |
| `v183.34/m68k/src/bsd/netinet/ip_output.c` | `ip_setmoptions`, `ip_getmoptions`, `ip_freemoptions`, `ip_mloopback` | `darwin01/kernel/bsd/netinet/ip_output.c:1-23`, `darwin01/kernel/bsd/netinet/ip_output.c:25`, `darwin01/kernel/bsd/netinet/ip_output.c:26-59` |
| `v183.34/m68k/src/kern/ast.c` | `ast_check` | `darwin01/kernel/kern/ast.c:1-23`, `darwin01/kernel/kern/ast.c:25-49`, `mach4/kernel/kern/ast.c:1-28` |
| `v183.34/m68k/src/kern/mach_clock.c` | `service_timer`, `init_timeout_element`, `set_timeout`, `reset_timeout` | `darwin01/kernel/kern/mach_clock.c:1-23`, `darwin01/kernel/kern/mach_clock.c:25-49` |
| `v183.34/m68k/src/vm/vm_kern.c` | `kmem_alloc_pageable`, `kmem_alloc_pages`, `kmem_suballoc`, `kmem_mb_alloc` | `darwin01/kernel/vm/vm_kern.c:1-23`, `darwin01/kernel/vm/vm_kern.c:25-49` |
| `v183.34/sparc/src/bsd/netinet/ip_output.c` | `ip_setmoptions`, `ip_getmoptions`, `ip_freemoptions`, `ip_mloopback` | `darwin01/kernel/bsd/netinet/ip_output.c:1-23`, `darwin01/kernel/bsd/netinet/ip_output.c:25`, `darwin01/kernel/bsd/netinet/ip_output.c:26-59` |
| `v183.34/sparc/src/ipc/ipc_kmsg.c` | `ipc_kmsg_rmqueue`, `ipc_kmsg_clean_body` (`ipc_kmsg_clean_body_compat`), `ipc_kmsg_clean_partial` (`ipc_kmsg_clean_partial_compat`), `ipc_kmsg_free`, `ipc_kmsg_put_to_kernel`, `ipc_kmsg_copyin_compat_from_kernel`, `ipc_kmsg_copyout_compat` | `darwin01/kernel/ipc/ipc_kmsg.c:1-23`, `darwin01/kernel/ipc/ipc_kmsg.c:25-44`, `darwin01/kernel/ipc/ipc_kmsg.c:48-72` |
| `v183.34/sparc/src/kern/mach_clock.c` | `service_timer`, `init_timeout_element`, `set_timeout`, `reset_timeout` | `darwin01/kernel/kern/mach_clock.c:1-23`, `darwin01/kernel/kern/mach_clock.c:25-49` |
| `v183.34/sparc/src/vm/vm_kern.c` | `kmem_alloc_pageable`, `kmem_alloc_pages`, `kmem_suballoc`, `kmem_mb_alloc` | `darwin01/kernel/vm/vm_kern.c:1-23`, `darwin01/kernel/vm/vm_kern.c:25-49` |
| `v183.34/sparc/src/vm/vm_resident.c` | `vm_page_deactivate` | `nextmach/mk-108.1/vm/vm_resident.c:1-6`, `nextmach/mk-108.1/vm/vm_resident.c:7-13` |
| `v183.34/m68k/src/bsd/netinet/in_pcb.c` | `in_pcbnotify` | `darwin01/kernel/bsd/netinet/in_pcb.c:1-23`, `darwin01/kernel/bsd/netinet/in_pcb.c:25`, `darwin01/kernel/bsd/netinet/in_pcb.c:26-59` |
| `v183.34/m68k/src/bsd/netinet/ip_icmp.c` | `icmp_sendMaskPacket` | `darwin01/kernel/bsd/netinet/ip_icmp.c:1-23`, `darwin01/kernel/bsd/netinet/ip_icmp.c:25`, `darwin01/kernel/bsd/netinet/ip_icmp.c:26-59` |
| `v183.34/common/src/bsd/netinet/tcp_output.c` | `tcp_output` | `net2/sys/netinet/tcp_output.c:1-34` |
| `v183.34/sparc/src/driverkit/sparc/SPARCKernBus.m` | `ObjC:-initForResource:resourceitem:(unsignedint)itemshareable`, `ObjC:-free`, `ObjC:-detachDeviceInterrupt:interrupt`, `ObjC:-init`, `SPARCKernBusInterruptDispatch` (`KernBusInterruptDispatch`) | none (statement only) |
