# References named in the x86 function table (plan 1110, D419, 2026-12-23)

Plan 1110 measured the 555 files that the earlier measurements did not cover and compared the result with `functions.tsv`.
108 rows changed: `source_id`, `source_revision`, the first item of `source_path` and `evidence`; the old source text is kept behind the new item.
Rule: the threshold of plan 1100 and at least one third of the code lines equal (`09_validation/reconstruction/m9-notices-scan-1110-20261223.json`).
The measure shows equal text; it does not say who copied what.

| function | 07 file | before | now | reference |
|---|---|---|---|---|
| `_netisr_thread_continue` | `src/bsd/net/netisr.c` | authored | nextmach+authored | `nextmach/mk-108.1/net/netisr.c:36` |
| `_tcp_ctlinput` | `src/bsd/netinet/tcp_subr.c` | authored | net2+authored | `net2/sys/netinet/tcp_subr.c:382` |
| `_in_pcbnotify` | `src/bsd/netinet/in_pcb.c` | authored | net2+authored | `net2/sys/netinet/in_pcb.c:303` |
| `_udp_ctlinput` | `src/bsd/netinet/udp_usrreq.c` | authored | darwin01+authored | `darwin01/kernel/bsd/netinet/udp_usrreq.c:513` |
| `_icmp_sendMaskPacket` | `src/bsd/netinet/ip_icmp.c` | authored | darwin01+authored | `darwin01/kernel/bsd/netinet/ip_icmp.c:699` |
| `_in_addmulti` | `src/bsd/netinet/in.c` | authored | darwin01+authored | `darwin01/kernel/bsd/netinet/in.c:644` |
| `_in_delmulti` | `src/bsd/netinet/in.c` | authored | darwin01+authored | `darwin01/kernel/bsd/netinet/in.c:711` |
| `_if_qflush` | `src/bsd/net/if.c` | authored | darwin01+authored | `darwin01/kernel/bsd/net/if.c:405` |
| `_if_down_all` | `src/bsd/net/if.c` | authored | darwin01+authored | `darwin01/kernel/bsd/net/if.c:750` |
| `_tcp_output` | `src/bsd/netinet/tcp_output.c` | authored | net2+authored | `net2/sys/netinet/tcp_output.c:73` |
| `_pgfind` | `src/bsd/kern/kern_proc.c` | authored | darwin01+authored | `darwin01/kernel/bsd/kern/kern_proc.c:187` |
| `_enterpgrp` | `src/bsd/kern/kern_proc.c` | authored | darwin01+authored | `darwin01/kernel/bsd/kern/kern_proc.c:203` |
| `_fixjobc` | `src/bsd/kern/kern_proc.c` | authored | darwin01+authored | `darwin01/kernel/bsd/kern/kern_proc.c:330` |
| `(static orphanpg)` | `src/bsd/kern/kern_proc.c` | authored | darwin01+authored | `darwin01/kernel/bsd/kern/kern_proc.c:370` |
| `_wait4` | `src/bsd/kern/kern_exit.c` | authored | nextmach+authored | `nextmach/mk-108.1/bsd/kern_exit.c:368` |
| `_wait3` | `src/bsd/kern/kern_exit.c` | authored | nextmach+authored | `nextmach/mk-108.1/bsd/kern_exit.c:405` |
| `(static ux_handler)` | `src/uxkern/ux_exception.c` | authored | darwin01+authored | `darwin01/kernel/uxkern/ux_exception.c:71` |
| `_ux_handler_init` | `src/uxkern/ux_exception.c` | authored | darwin01+authored | `darwin01/kernel/uxkern/ux_exception.c:145` |
| `_catch_exception_raise` | `src/uxkern/ux_exception.c` | authored | nextmach+authored | `nextmach/mk-108.1/uxkern/ux_exception.c:188` |
| `(static ux_exception)` | `src/uxkern/ux_exception.c` | authored | nextmach+authored | `nextmach/mk-108.1/uxkern/ux_exception.c:269` |
| `__printf` | `src/bsd/kern/subr_prf.c` | authored | darwin01+authored | `darwin01/kernel/bsd/kern/subr_prf.c:336` |
| `_add_profil` | `src/bsd/kern/kern_clock.c` | authored | nextmach+authored | `nextmach/mk-108.1/bsd/kern_clock.c:648` |
| `_init_timeout_element` | `src/kern/mach_clock.c` | authored | darwin01+authored | `darwin01/kernel/kern/mach_clock.c:233` |
| `(static service_timer)` | `src/kern/mach_clock.c` | authored | darwin01+authored | `darwin01/kernel/kern/mach_clock.c:211` |
| `_reboot_mach` | `src/machdep/i386/machdep.c` | authored | darwin01+authored | `darwin01/kernel/machdep/i386/machdep.c:87` |
| `_led_msg` | `src/machdep/i386/machdep.c` | authored | darwin01+authored | `darwin01/kernel/machdep/i386/machdep.c:98` |
| `_mini_mon` | `src/machdep/i386/machdep.c` | authored | darwin01+authored | `darwin01/kernel/machdep/i386/machdep.c:117` |
| `_nmi_prf` | `src/machdep/i386/machdep.c` | authored | darwin01+authored | `darwin01/kernel/machdep/i386/machdep.c:172` |
| `_halt_cpu` | `src/machdep/i386/machdep.c` | authored | darwin01+authored | `darwin01/kernel/machdep/i386/machdep.c:179` |
| `(static prettyPrint)` | `src/machdep/i386/machdep.c` | authored | darwin01+authored | `darwin01/kernel/machdep/i386/machdep.c:227` |
| `_md_prepare_for_shutdown` | `src/machdep/i386/machdep.c` | authored | darwin01+authored | `darwin01/kernel/machdep/i386/machdep.c:235` |
| `_md_do_shutdown` | `src/machdep/i386/machdep.c` | authored | darwin01+authored | `darwin01/kernel/machdep/i386/machdep.c:274` |
| `_vnode_pager_truncate` | `src/vm/vnode_pager.c` | authored | darwin01+authored | `darwin01/kernel/vm/vnode_pager.c:1271` |
| `_kmem_realloc` | `src/vm/vm_kern.c` | authored | mach4+authored | `mach4/kernel/vm/vm_kern.c:425` |
| `(static kmem_alloc_pages)` | `src/vm/vm_kern.c` | authored | darwin01+authored | `darwin01/kernel/vm/vm_kern.c:297` |
| `_kmem_alloc_zone` | `src/vm/vm_kern.c` | authored | darwin01+authored | `darwin01/kernel/vm/vm_kern.c:537` |
| `_i386_init` | `src/machdep/i386/i386_init.c` | authored | darwin01+authored | `darwin01/kernel/machdep/i386/i386_init.c:110` |
| `(static zero_fill_data)` | `src/machdep/i386/i386_init.c` | authored | darwin01+authored | `darwin01/kernel/machdep/i386/i386_init.c:208` |
| `(static size_memory)` | `src/machdep/i386/i386_init.c` | authored | darwin01+authored | `darwin01/kernel/machdep/i386/i386_init.c:366` |
| `_alloc_cnvmem` | `src/machdep/i386/i386_init.c` | authored | darwin01+authored | `darwin01/kernel/machdep/i386/i386_init.c:408` |
| `_alloc_pages` | `src/machdep/i386/i386_init.c` | authored | darwin01+authored | `darwin01/kernel/machdep/i386/i386_init.c:431` |
| `_kdp_packet` | `src/kern/kdp.c` | authored | darwin01+authored | `darwin01/kernel/kern/kdp.c:91` |
| `(static kdp_unknown)` | `src/kern/kdp.c` | authored | darwin01+authored | `darwin01/kernel/kern/kdp.c:137` |
| `(static kdp_connect)` | `src/kern/kdp.c` | authored | darwin01+authored | `darwin01/kernel/kern/kdp.c:152` |
| `(static kdp_disconnect)` | `src/kern/kdp.c` | authored | darwin01+authored | `darwin01/kernel/kern/kdp.c:192` |
| `(static kdp_hostinfo)` | `src/kern/kdp.c` | authored | darwin01+authored | `darwin01/kernel/kern/kdp.c:225` |
| `(static kdp_suspend)` | `src/kern/kdp.c` | authored | darwin01+authored | `darwin01/kernel/kern/kdp.c:252` |
| `(static kdp_resumecpus)` | `src/kern/kdp.c` | authored | darwin01+authored | `darwin01/kernel/kern/kdp.c:279` |
| `(static kdp_writemem)` | `src/kern/kdp.c` | authored | darwin01+authored | `darwin01/kernel/kern/kdp.c:306` |
| `(static kdp_readmem)` | `src/kern/kdp.c` | authored | darwin01+authored | `darwin01/kernel/kern/kdp.c:345` |
| `(static kdp_maxbytes)` | `src/kern/kdp.c` | authored | darwin01+authored | `darwin01/kernel/kern/kdp.c:388` |
| `(static kdp_regions)` | `src/kern/kdp.c` | authored | darwin01+authored | `darwin01/kernel/kern/kdp.c:415` |
| `(static kdp_writeregs)` | `src/kern/kdp.c` | authored | darwin01+authored | `darwin01/kernel/kern/kdp.c:455` |
| `(static kdp_readregs)` | `src/kern/kdp.c` | authored | darwin01+authored | `darwin01/kernel/kern/kdp.c:484` |
| `_machine_exception` | `src/machdep/i386/unix_signal.c` | authored | darwin01+authored | `darwin01/kernel/machdep/i386/unix_signal.c:255` |
| `(static mach_net_output)` | `src/kern/mach_net.c` | authored | darwin01+authored | `darwin01/kernel/kern/mach_net.c:146` |
| `_netipc_msg_send` | `src/kern/mach_net.c` | authored | darwin01+authored | `darwin01/kernel/kern/mach_net.c:250` |
| `_netipc_listen` | `src/kern/mach_net.c` | authored | darwin01+authored | `darwin01/kernel/kern/mach_net.c:327` |
| `_netipc_ignore` | `src/kern/mach_net.c` | authored | nextmach+authored | `nextmach/mk-108.1/kern/mach_net.c:343` |
| `_find_listener` | `src/kern/mach_net.c` | authored | darwin01+authored | `darwin01/kernel/kern/mach_net.c:427` |
| `_mach_net_init` | `src/kern/mach_net.c` | authored | darwin01+authored | `darwin01/kernel/kern/mach_net.c:482` |
| `_receive_ip_datagram` | `src/kern/mach_net.c` | authored | darwin01+authored | `darwin01/kernel/kern/mach_net.c:535` |
| `_exception_from_kernel` | `src/kern/exception.c` | authored | darwin01+authored | `darwin01/kernel/kern/exception.c:190` |
| `_msg_send_from_kernel` | `src/kern/ipc_mig.c` | authored | darwin01+authored | `darwin01/kernel/kern/ipc_mig.c:139` |
| `_msg_send` | `src/kern/ipc_mig.c` | authored | darwin01+authored | `darwin01/kernel/kern/ipc_mig.c:179` |
| `_msg_receive` | `src/kern/ipc_mig.c` | authored | darwin01+authored | `darwin01/kernel/kern/ipc_mig.c:246` |
| `_msg_rpc` | `src/kern/ipc_mig.c` | authored | darwin01+authored | `darwin01/kernel/kern/ipc_mig.c:322` |
| `_ipc_mqueue_send_interrupt` | `src/ipc/ipc_mqueue.c` | authored | darwin01+authored | `darwin01/kernel/ipc/ipc_mqueue.c:626` |
| `_ipc_kmsg_copyin_compat_from_kernel` | `src/ipc/ipc_kmsg.c` | authored | darwin01+authored | `darwin01/kernel/ipc/ipc_kmsg.c:3936` |
| `(static load_return_to_errno)` | `src/bsd/kern/kern_exec.c` | authored | darwin01+authored | `darwin01/kernel/bsd/kern/kern_exec.c:848` |
| `_ip_setmoptions` | `src/bsd/netinet/ip_output.c` | authored | darwin01+authored | `darwin01/kernel/bsd/netinet/ip_output.c:792` |
| `_ip_getmoptions` | `src/bsd/netinet/ip_output.c` | authored | darwin01+authored | `darwin01/kernel/bsd/netinet/ip_output.c:1031` |
| `_ip_freemoptions` | `src/bsd/netinet/ip_output.c` | authored | darwin01+authored | `darwin01/kernel/bsd/netinet/ip_output.c:1080` |
| `_ip_mloopback` | `src/bsd/netinet/ip_output.c` | authored | darwin01+authored | `darwin01/kernel/bsd/netinet/ip_output.c:1099` |
| `_selcont` | `src/bsd/kern/sys_generic.c` | authored | nextmach+authored | `nextmach/mk-108.1/bsd/sys_generic.c:313` |
| `_nextc3` | `src/bsd/kern/tty_subr.c` | authored | nextmach+authored | `nextmach/mk-108.1/bsd/tty_subr.c:328` |
| `_btrash` | `src/bsd/vfs/vfs_bio.c` | authored | nextmach+authored | `nextmach/mk-108.1/bsd/vfs_bio.c:836` |
| `_waitpgrp` | `src/bsd/kern/kern_exit.c` | authored | nextmach+authored | `nextmach/mk-108.1/bsd/kern_exit.c:438` |
| `_ttyoutstr` | `src/bsd/kern/tty.c` | authored | nextmach+authored | `nextmach/mk-108.1/bsd/tty.c:1924` |
| `_gsignal` | `src/bsd/kern/kern_sig.c` | nextmach | darwin01+nextmach | `darwin01/kernel/bsd/kern/kern_sig.c:688` |
| `_sprintf` | `src/bsd/kern/subr_prf.c` | nextmach | darwin01+nextmach | `darwin01/kernel/bsd/kern/subr_prf.c:174` |
| `_tcp_drop` | `src/bsd/netinet/tcp_subr.c` | nextmach | net2+nextmach | `net2/sys/netinet/tcp_subr.c:238` |
| `_ipc_bootstrap` | `src/ipc/ipc_init.c` | mach4 | darwin01+mach4 | `darwin01/kernel/ipc/ipc_init.c:127` |
| `_ipc_init` | `src/ipc/ipc_init.c` | mach4 | darwin01+mach4 | `darwin01/kernel/ipc/ipc_init.c:192` |
| `_ipc_kmsg_put_to_kernel` | `src/ipc/ipc_kmsg.c` | mach4 | darwin01+mach4 | `darwin01/kernel/ipc/ipc_kmsg.c:992` |
| `_msg_send_trap` | `src/ipc/mach_msg.c` | mach4 | darwin01+mach4 | `darwin01/kernel/ipc/mach_msg.c:865` |
| `_msg_rpc_trap` | `src/ipc/mach_msg.c` | mach4 | darwin01+mach4 | `darwin01/kernel/ipc/mach_msg.c:1058` |
| `_ast_check` | `src/kern/ast.c` | nextmach | darwin01+nextmach | `darwin01/kernel/kern/ast.c:143` |
| `_exception` | `src/kern/exception.c` | mach4 | darwin01+mach4 | `darwin01/kernel/kern/exception.c:181` |
| `_exception_raise_continue_slow` | `src/kern/exception.c` | mach4 | darwin01+mach4 | `darwin01/kernel/kern/exception.c:931` |
| `_exception_raise_continue_fast` | `src/kern/exception.c` | mach4 | darwin01+mach4 | `darwin01/kernel/kern/exception.c:1040` |
| `_set_timeout` | `src/kern/mach_clock.c` | mach4 | darwin01+mach4 | `darwin01/kernel/kern/mach_clock.c:248` |
| `_zinit` | `src/kern/zalloc.c` | mach4 | darwin01+mach4 | `darwin01/kernel/kern/zalloc.c:616` |
| `_zone_free_space_add` | `src/kern/zalloc.c` | mach4 | darwin01+authored | `darwin01/kernel/kern/zalloc.c:713` |
| `_zone_collect` | `src/kern/zalloc.c` | mach4 | darwin01+authored | `darwin01/kernel/kern/zalloc.c:886` |
| `_zone_free_space_reclaim` | `src/kern/zalloc.c` | mach4 | darwin01+authored | `darwin01/kernel/kern/zalloc.c:999` |
| `_zget_space` | `src/kern/zalloc.c` | mach4 | darwin01+mach4 | `darwin01/kernel/kern/zalloc.c:1129` |
| `_zone_bootstrap` | `src/kern/zalloc.c` | mach4 | darwin01+mach4 | `darwin01/kernel/kern/zalloc.c:1344` |
| `_zalloc` | `src/kern/zalloc.c` | mach4 | darwin01+mach4 | `darwin01/kernel/kern/zalloc.c:1501` |
| `_zalloc_noblock` | `src/kern/zalloc.c` | mach4 | darwin01+authored | `darwin01/kernel/kern/zalloc.c:1507` |
| `_zchange` | `src/kern/zalloc.c` | mach4 | darwin01+authored | `darwin01/kernel/kern/zalloc.c:1565` |
| `_host_zone_info` | `src/kern/zalloc.c` | mach4 | darwin01+mach4 | `darwin01/kernel/kern/zalloc.c:1583` |
| `_host_zone_free_space_info` | `src/kern/zalloc.c` | mach4 | darwin01+authored | `darwin01/kernel/kern/zalloc.c:1738` |
| `_kern_serv_load_objc` | `src/kernserv/kern_server.c` | nextmach | darwin01+authored | `darwin01/kernel/kernserv/kern_server.c:616` |
| `_kern_serv_kernel_task_port` | `src/kernserv/kern_server.c` | nextmach | darwin01+authored | `darwin01/kernel/kernserv/kern_server.c:1176` |
| `_kmem_alloc_pageable` | `src/vm/vm_kern.c` | nextmach | darwin01+nextmach | `darwin01/kernel/vm/vm_kern.c:256` |
| `_kmem_suballoc` | `src/vm/vm_kern.c` | nextmach | darwin01+nextmach | `darwin01/kernel/vm/vm_kern.c:414` |
| `_vm_page_deactivate` | `src/vm/vm_resident.c` | darwin01 | nextmach+darwin01 | `nextmach/mk-108.1/vm/vm_resident.c:1014` |
