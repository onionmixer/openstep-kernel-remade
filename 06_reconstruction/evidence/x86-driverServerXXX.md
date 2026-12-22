# x86 `src/driverkit/driverServerXXX.m` (plan 333 (S5-P323), 2026-10-06)

Original SHA-256 `33469393c0843fc741942c3ae9d91d838467d72abd647dcf2e5bf499a3f14890`. ObjC module "/BinarySourceCache_Mario1A/mk/mk-183.34.4/driverkit/driverServerXXX.m" (objc.json module 0x208f9c). Final run `s5p333-it1`; 07 file SHA-256 `6e7e17cccdaa6dffd3cfbc17ad7f6a89f95a8fa9c63e56292c0a4384101e544c`; diff `x86-driverServerXXX.diff`.

- `__text` [0x181c98, 0x1827ed) 2901 B, 21 functions (0 methods) (_dev_server_init, _convert_port_to_dev, _create_dev_port, _destroy_dev_port, _kern_IOLookupByObjectNumber, _kern_IOLookupByDeviceName, _kern_IOGetIntValues, _kern_IOGetCharValues, _kern_IOSetIntValues, _kern_IOSetCharValues, _kern_IOGetEISADeviceConfig, _kern_IOMapEISADevicePorts, _kern_IOUnMapEISADevicePorts, _kern_IOMapEISADeviceMemory, _kern_dev_map_port_com, _kern_dev_map_phys, _kern_IOProbeDriver, _kern_IOGetDriverConfig, _kern_IOGetSystemConfig, _kern_IOUnloadDriver, _kern_IOMapDeviceMemory). Front `89 ec 5d c3`, back `00 00 00 55`, next function 0x1827f0.
- Sections: __TEXT,__text 2901 B given by symbol; __DATA,__data 126 B inferred, verified by L1d; __OBJC,__message_refs 76 B literal (references checked by content); __OBJC,__cls_refs 12 B literal (references checked by content); __OBJC,__class_names 109 B literal (references checked by content); __OBJC,__meth_var_names 421 B literal (references checked by content); __OBJC,__module_info 16 B given by objc metadata; __OBJC,__symbols 12 B given by objc metadata.
- Final OBJECT_MATCH (`09_validation/reconstruction/s5p333-it1-l1-driverServerXXX-F-20261002.json`). Grade **A**.

Module "/BinarySourceCache_Mario1A/mk/mk-183.34.4/driverkit/driverServerXXX.m" (objc.json 0x208f9c, no class): __text [0x181c98, 0x1827ed) 2901 B, 21 functions; no fill before (0x181c97 ret), 00 x 3 after, then the MIG server stubs (_driverServer_server 0x182a0c); __data 0x1e109d 126 B verified; no __bss section (10 unreferenced COMMON declarations from sys/buf.h are not verified by this comparison). Diagnostics s5p334-a1 .. d1. Codex review of plan 333 (gpt-6.1-sol) verified. s5p333-it1 from 07 via ABSROOT: OBJECT_MATCH (21 MATCH), relcheck 0.

## Plan 1073 (D402), 2026-12-22

One `#if` line also takes `sparc` for the SPARC original (07 file SHA-256 `68651b3f3134fdf31e73d7b88530c83ea7e168f7ace275160472ce744add6f0c`; the sections above and the `.diff` describe the earlier text). The x86 object of the new text (run `m6p1073-x86-a`) is the accepted one (run `s6ln-g3a`) byte for byte (`09_validation/reconstruction/m6-sparc-x86-1073-20261222.json`).
