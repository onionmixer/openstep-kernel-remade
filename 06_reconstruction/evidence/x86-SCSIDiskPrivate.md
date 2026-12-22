# x86 `src/driverkit/libDriver/Kernel/SCSIDiskPrivate.m` (plan 312 (S5-P302), 2026-10-05)

Original SHA-256 `33469393c0843fc741942c3ae9d91d838467d72abd647dcf2e5bf499a3f14890`. ObjC module "Kernel/SCSIDiskPrivate.m" (objc.json module 0x20919c). Final run `s5p312-it1`; 07 file SHA-256 `0190a99b2160be1d5fee7fcedf8ede81a6f4dcbd76fe5cd74fc2dce2d4ecb4f5`; diff `x86-SCSIDiskPrivate.diff`.

- `__text` [0x1acbc8, 0x1ad8af) 3303 B, 13 functions (12 methods) (-[SCSIDisk(Private) SCSIDiskInit:targetId:lun:controller:], (static moveString), -[SCSIDisk(Private) initResources], -[SCSIDisk(Private) free], -[SCSIDisk(Private) sdInquiry:], -[SCSIDisk(Private) sdReadCapacity:], -[SCSIDisk(Private) sdModeSense:], -[SCSIDisk(Private) sdRawRead:blockCnt:buffer:], -[SCSIDisk(Private) scsiStartStop:inhibitRetry:], -[SCSIDisk(Private) deviceRwCommon:block:length:buffer:client:pending:actualLength:], -[SCSIDisk(Private) enqueueSdBuf:], -[SCSIDisk(Private) allocSdBuf:], -[SCSIDisk(Private) freeSdBuf:]). Front `89 ec 5d c3`, back `00 55 89 e5`, next function 0x1ad8b0.
- Sections: __TEXT,__text 3303 B given by objc metadata; __TEXT,__cstring 142 B literal (references checked by content); __OBJC,__cat_inst_meth 152 B given by objc metadata; __OBJC,__message_refs 120 B literal (references checked by content); __OBJC,__cls_refs 4 B literal (references checked by content); __OBJC,__class_names 58 B literal (references checked by content); __OBJC,__meth_var_types 495 B literal (references checked by content); __OBJC,__meth_var_names 604 B literal (references checked by content); __OBJC,__category 20 B given by objc metadata; __OBJC,__module_info 16 B given by objc metadata; __OBJC,__symbols 16 B given by objc metadata.
- Final OBJECT_MATCH (`09_validation/reconstruction/s5p312-it1-l1-SCSIDiskPrivate-F-20261002.json`). Grade **A**.

Module "Kernel/SCSIDiskPrivate.m" (objc.json 0x20919c, category SCSIDisk(Private)): __text [0x1acbc8, 0x1ad8af) 3303 B, 13 functions (12 methods + static moveString); previous SCSIDisk controller (no fill), next SCSIDisk(Thread) doSdBuf: 0x1ad8b0 after 00 x 1; __cstring 142 B by content. Scratch triage s5p291-17-5 (Darwin body): 6 methods missing. Diagnostic s5p312-a1 (plan 312 edits + diagnostic # 1 line) OBJECT_MATCH. Codex review of plan 312 (gpt-6-luna) verified. s5p312-it1 from 07 with kr_run RUNIN (no extra defines): OBJECT_MATCH, relcheck 0.

## Re-verification after the SCSIDisk.h edit (plan 314, 2026-10-05)

- plan 314 removed `_allowLoans:1` from 07_kernel/nextdev_private/driverkit/SCSIDisk.h (not in the original SCSIDisk ivar list). Rebuilt from 07 as `s5p314-rs1`: OBJECT_MATCH again; compared with `s5p312-it1`, every section's bytes and every relocation (by symbol name) are the same; only the -g stab text of the SCSIDisk struct type differs (`_allowLoans` field).

## Plan 1062 (D396), 2026-12-22

A SPARC branch was added (07 file SHA-256 `4a56eb96a920f3407f699db759a1d73cdc793a840cf4e31373a1f0baf2036d4e`; the sections above and the `.diff` describe the earlier text): the thread loop runs to NUM_SD_THREADS_MIN for SPARC (`#if sparc`), as the SPARC original 0xf00ce3bc. The x86 object of the new text has the same sections, relocations and non-debug symbols as the accepted one (`09_validation/reconstruction/m6-sparc-x86-1062-20261222.json`).
