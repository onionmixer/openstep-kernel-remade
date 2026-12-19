# SPARC overlay headers (plans 810, 811)

Files: `07_kernel/v183.34/sparc/` (D068). They are used only by the SPARC build
(`10_tools/reconstruction/stage_sparc.py`); the x86 and m68k builds never read them.
Addresses are of the original SPARC `mach_kernel` (`03_original/sparc/binaries/mach_kernel`).

| file | value or content | original-byte evidence | status |
|---|---|---|---|
| `src/machdep/sparc/machspl.h` | `typedef int spl_t` | `_spl0`…`_spl8`, `_splx` (= `_spln`, 0xf0096d24), `_curipl` are functions | byte-determined (function spl); spelling i386 |
| `src/machdep/sparc/mach_param.h` | `HZ (100)` | `_hz` = 100, `_tick` = 10000 (`__data` 0xf010fbe0, 0xf010fbe4) | byte-determined value |
| `src/machdep/sparc/time_stamp.h` | `TS_FORMAT TS_FORMAT_NeXT` | no `_ts_tick_count`, `_event_get` present; no shared code branches on the value | candidate |
| `src/machdep/sparc/ast.h` | guard only | `ast_context` masks `and 0xfffffffc` (0xf00669e0, 0xf00714c4, 0xf00716bc) → `AST_PER_THREAD` 0x3 | value byte-determined; spelling (undefined vs 0) not |
| `src/machdep/sparc/pmap.h` | `stats` at +0x20; `PMAP_ACTIVATE`/`DEACTIVATE` call `pmap_activate`/`pmap_deactivate` | `_task_info` `[map+0x24]` → `[pmap+0x20]` (0xf0073c08–0xf0073c0c); `_setup_main` `_splvm` → `_pmap_activate([_kernel_pmap], [_first_thread], 0)` → `_splx` (0xf006a618) | offset and calls byte-determined; first 0x20 B and size unknown in plan 811; completed by plan 1030 (40 B), see `sparc-pmap_srmmu_simple_lock.md` |
| `src/machdep/sparc/thread.h` | user registers at pcb+0x234; empty `pcb_common_init`/`terminate`; no `pcb_synch` macro | `_init_task` `[[_active_threads]+0x28]+0x234` (0xf0009684–0xf000969c); no `pcb_common_*` call in `_task_create`/`_task_deallocate`; `_pcb_synch` function 0xf009be0c | offset byte-determined; first 0x234 B and array length unknown |
| `src/machdep/sparc/xpr.h` | Darwin 0.1 `machdep/i386/xpr.h:45-98` | `_kern_serv_log` calls `_event_get` (`XPR_TIMESTAMP`) | compatibility candidate |
| `src/bsd/sparc/spl.h` | `#import <kernserv/sparc/spl.h>` | SDK has no `bsd/sparc/spl.h` | form of `bsd/i386/spl.h` |
| `src/bsd/sparc/reg.h` | `#import <architecture/sparc/reg.h>` | `_sigreturn` writes pcb+0x238/+0x23c/+0x244/+0x260/+0x278 = indexes 1/2/4/11/17 from u_ar0 = pcb+0x234 | indexes byte-checked |
| `src/machdep/machine/*.h` (7) | one `#include "machdep/sparc/<name>.h"` | dispatch only | — |

Measurement: plan 810 (`09_validation/reconstruction/m3-sparc-machdep-20261113.json`); reproduction from 07: plan 811
(`09_validation/reconstruction/m3-sparc-overlay-20261113.json`).

Plan 815 additions:

| file | value or content | original-byte evidence | status |
|---|---|---|---|
| `generated/simple_clock.h` | `SIMPLE_CLOCK 1` (generated, `config_options-sparc.tsv`) | `_sched_usec` in `__common`; `_recompute_priorities` calls `_sched_usec_elapsed` and averages; `_sched_init` clears `_sched_usec`; `_thread_info` divides by it; the three functions equal the original (plans 813-814) | confirmed (branch enabled; spelling and literal value not decided) |
| `src/kern/thread_call_private.h` | line 54 `unsigned long long deadline` | `std`/`ldd` at +0x18, `addcc/addx`, `subcc/subx`; `_thread_call` 0x28, `timer_elt` 0x38, `depress_timer` 0x150, `ast` 0x18c, `sizeof(struct thread)` 0x1a0 (plan 814) | layout byte-determined; 64-bit integer supported by the arithmetic; C spelling not decided |
