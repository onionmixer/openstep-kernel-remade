# SPARC `src/bsd/dev/sparc/BasicConsole.c`, `src/bsd/dev/sparc/FBConsole.c` and `src/machdep/sparc/ev.c` (plans 1042 to 1044; D380 to D382, 2026-12-21)

Original `03_original/sparc/binaries/mach_kernel` (SHA-256 prefix `287ababa`).

| File | Text | Functions | Data | File SHA-256 | Result |
|---|---|---|---|---|---|
| `BasicConsole.c` | [0xf00bdce4, 0xf00bdef0), 524 B | 12 | none | `53973d20ab397a6507ccfb699598d4595a5ddcf842742b328edcb9615f77b10d` | OBJECT_MATCH |
| `FBConsole.c` | [0xf00bdef0, 0xf00befbc), 4,300 B with two switch tables (55 words) | 23 | `__data` [0xf0120550, 0xf0120a48): the font `ohlfs12` (1,152 B) and three strings | `4c43f94f95cd39b8a5d31dd31c356db90243b52754c68055c552c129ab9005cb` | OBJECT_MATCH |
| `ev.c` | [0xf00befbc, 0xf00bf194), 472 B | 4 | `__data` [0xf0120a48, 0xf0120ae8): a table of two pointers and 0, four strings | `13ae12a17f66ee9433d02dd01c8b46e14546e10d83180a56a381f99479a841bf` | OBJECT_MATCH |

No `__bss`. `ev.o` has one COMMON symbol, `_master_cpu` (8 B), because the staged header `kern/cpu_number.h` defines it; nothing in the object refers to it, 123 other objects of the SPARC build have it with the same size, and in the original it lies in `__common` (0xf01340c8; the next symbol is 8 B later).

## BasicConsole.c

- Functions: `con_null0` 0xf00bdce4, `FPMsg` 0xf00bdcf0, `is_upper` 0xf00bdcfc, `is_lower` 0xf00bdd18, `get_number` 0xf00bdd34, `con_null1` 0xf00bdd94, `con_null2` 0xf00bdda0, `BasicFree` 0xf00bddac, `BasicInit` 0xf00bddc4, `BasicPutC` 0xf00bddd0, `BasicGetSize` 0xf00bddf8, `BasicAllocateConsole` 0xf00bde90. Two have a symbol in the original (`BasicAllocateConsole`, `FPMsg`); the other names are ours.
- Source. Written to the original bytes (D024). No function of 100 tokens or more is near a reference. Three short ones are nearest to Mach4 `i386/kernel/i386at/kd.c` (commit 69fa77870f20d854c875135e116ebc80b118e7ff): `is_upper` to `kd_isupper` (0.706), `is_lower` to `kd_islower` (0.706), `get_number` to `kd_atoi` (0.647), and they do the same, down to the value -1 when there is no digit. The scan of plan 1043 missed the first two, because it picks candidates by rare token groups that such short functions do not have; plan 1044 compared them with all 6,001 reference files. The text was found from the bytes by compiling variants before any comparison with that file. The notices of `kd.c` (CMU, Olivetti, Intel) are not in the file. The license judgement is the user's (D017).
- The owner of the first seven functions ([0xf00bdce4, 0xf00bddac), 200 B) is not known. No call, address word or `sethi` pair in the original was found to lead to them. The bytes match both when they are here and when they are a file alone (plan 1043); that they end the ObjC file before them was not tested. To have them here is the user choice (D382).
- Kept as the original has it: `BasicInit` does nothing; `BasicGetSize` reads the bytes +22, +80 and +81 at the fixed address 0xfeffe000 (an address that `fillsysinfo.c` names "eeprom").
- Not decided by the bytes: three forms of `is_upper` and `is_lower`; the order of the sum in `get_number`.

## FBConsole.c

- Functions: `Fill` 0xf00bdef0, `FlipCursor` 0xf00bdf1c, `SwapForegroundAndBackground` 0xf00bdf74, `Rect` 0xf00bdf90, `HorizLine` 0xf00bdfb4, `VertLine` 0xf00bdfd8, `ClearWindow` 0xf00bdffc, `WipeScreen` 0xf00be020, `ClearToEOL` 0xf00be038, `Erase` 0xf00be080, `BltChar` 0xf00be0c4, `FBPutC` 0xf00be15c, `SetTitle` 0xf00be688, `UpdateWindowChars` 0xf00be93c, `InitWindow` 0xf00be970, `Free` 0xf00bebe4, `Init` 0xf00bec08, `Restore` 0xf00bed34, `DrawRect` 0xf00bed74, `EraseRect` 0xf00bedfc, `PutC` 0xf00beecc, `GetSize` 0xf00beee8, `FBAllocateConsole` 0xf00bef18. Only `FBAllocateConsole` has a symbol.
- Source. Written to the original bytes; the order and the structure follow the x86 file of this project (`07_kernel/src/bsd/dev/i386/FBConsole.c`). The text is nearly the same as Darwin 0.1 `bsd/dev/i386/FBConsole.c` (`SetTitle` 0.915, `FBPutC` 0.881, `InitWindow` 0.856; the longest equal run is 261 tokens). It is kept as project-authored without Darwin's notices (D027, D030; D017).
- Main differences from Darwin: no check of the graphics mode at the start of `FBPutC`; the count of `m` goes down by 2; the cursor moves on at the character 4 and not at 127; scrolling moves a rectangle; `SetTitle` inverts the title at the end; one color table; `DrawRect` and `EraseRect` draw, centered for a screen of 1132 x 832, where Darwin's return at once; all drawing goes through the `sparcfb` functions.
- Kept as the original has it: the inner line at the top of the border is drawn in the foreground color (background in the x86 file). `InitWindow` has 8 B of frame that nothing uses; an unused variable stands for them.
- The text has one reference to the font less 384 B (32 glyphs of 12 B), 384 B before the data of the object.
- Not decided by the bytes: the place of a declaration in `SetTitle`; the place where `Init` reads `sparcfbs`; whether the original read `driverkit/generalFuncs.h`.

## ev.c

- Functions: `defaultEventSources` 0xf00befbc, `shmem_pfn` 0xf00befd0, `createEventShmem` 0xf00beff8, `destroyEventShmem` 0xf00bf0e4. `shmem_pfn` has no symbol in the original.
- Source. Written to the original bytes; the order and the structure follow the x86 file of this project (`07_kernel/src/machdep/i386/ev.c`). The text is nearly the same as Darwin 0.1 `bsd/dev/ev.c` (`destroyEventShmem` 0.997, `createEventShmem` 0.766). Main differences: `shmem_pfn` and `vm_object_special` in the place of the loop that enters the pages; `printf` in the place of `IOLog`. No notices (D027, D030; D017). NeXTMach `nextdev/ev.c` is another, older driver (`evmmap`).
- Kept as the original has it: when `vm_map_find` fails, `createEventShmem` does not give back the wired kernel memory.

## All

- Names from outside: `BasicConsole.c` `_IOFree`, `_IOMalloc`, `_prom_putchar`, `_spl7`, `_splx`; `FBConsole.c` `.div`, `_IOFree`, `_IOLog`, `_IOMalloc`, `_panic`, `_sparcfbClearDisplay`, `_sparcfbDrawRect`, `_sparcfbFillRect`, `_sparcfbInvertRect`, `_sparcfbMoveRect`, `_sparcfbRestoreMode`, `_sparcfbRestoreRect`, `_sparcfbSaveRect`, `_sparcfbs`, `_strlen`; `ev.c` `_IOGetKernPort`, `_convert_port_to_map`, `_kernel_map`, `_kernel_pmap`, `_kmem_alloc_wired`, `_kmem_free`, `_page_mask`, `_page_shift`, `_page_size`, `_pmap_extract`, `_pmap_remove`, `_port_release`, `_printf`, `_vm_map_deallocate`, `_vm_map_find`, `_vm_map_remove`, `_vm_object_special`. Eleven have no definition in the objects of the SPARC build so far: `_IOGetKernPort`, `_kernel_pmap`, `_sparcfbClearDisplay`, `_sparcfbDrawRect`, `_sparcfbFillRect`, `_sparcfbInvertRect`, `_sparcfbMoveRect`, `_sparcfbRestoreMode`, `_sparcfbRestoreRect`, `_sparcfbSaveRect`, `_sparcfbs`. They must get one before a link. `_kernel_map`, `_page_mask` and `_page_shift` are COMMON symbols only.
- New names: `_BasicAllocateConsole`, `_FPMsg`, `_FBAllocateConsole`, `_ohlfs12`, `_createEventShmem`, `_defaultEventSources`, `_destroyEventShmem`. No object so far asks for one. In the original the calls are at 0xf00bc1e4 and 0xf00bd620 (`BasicAllocateConsole`), 0xf00bc6c4, 0xf00bcd00, 0xf00bd470 and 0xf00bd6b8 (`FBAllocateConsole`), 0xf00d2ae4, 0xf00d2c38 and 0xf00d4308 (the three of `ev.c`), in text that is taken to be of ObjC files (M6; not settled here).
- The files read headers under `bsd/dev/i386/` (`ConsoleSupport.h`, `FBConsPriv.h`, `ohlfs12.h`). Nothing shows the path the SPARC sources used; this is provisional.
- Interfaces: `prom.c` defines `prom_putchar`. `sparcfbs` is a pointer to structures of 68 B (`sparcfbClearDisplay` multiplies the number of the screen by 68); the fields at +40 and +44 are the width and the height. The types of the `sparcfb` functions are read from the calls.
- Probe (plan 1043, `10_tools/reconstruction/m4_sparc_bcm.py`, record `09_validation/reconstruction/m4-sparc-fbconsole-1043-20261221.json`): p02 matches. Text probe (plan 1044, `10_tools/reconstruction/m4_sparc_bcadopt.py`, record `09_validation/reconstruction/m4-sparc-bconn-1044-20261221.json`): compiled before `07_kernel` was changed; the objects equal the p02 objects outside the debug symbols.
- Earlier stages and gates are made in the tree of `10_tools/reconstruction/pre1044_tree.py`, and those before plan 1041 in the tree that `pre1041_tree.py` makes inside that one.
- Compile only. Nothing was linked.
- Adoption: plan 1044, record `09_validation/reconstruction/m4-sparc-bcon-adopt-20261221.json` (run `m3p1044-cc`).
