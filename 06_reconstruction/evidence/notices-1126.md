# Plan 1126: Darwin 0.1 notices in 46 "nearly the same" files (2026-12-23, D425)

- The user chose the recommendation of plan 1124: the public D030 files whose comments share more than half of their eight-word pieces with a Darwin 0.1 file (SDK header comments left out) get the notices of that file. For these 46 files this takes the place of the "no Apple/NeXT notices" of D030; every other D030 file is unchanged.
- In each file: the head sentence "without Darwin's notices" is replaced by one that says the notices follow; then lines 1-23 of the reference (Apple, APSL 1.0 in 20 files, 1.1 in 26) byte for byte; then its NeXT copyright comment from its first line to its last copyright line (closed with ` */` where the reference goes on with a description or history); then the Modified line. Code tokens are unchanged. The file list with references, lines and hashes is in the record.
- `07_kernel/LICENSES/APSL-1.1.txt` is Darwin 0.1 `driverkit-1/APPLE_LICENSE` byte for byte.
- Not changed: four SPARC overlay files that meet the same measure but were not in the count given to the user (plan 1100 did not measure the SPARC overlays; SDK comments not subtracted): `EventSrcPCKeyboard.m` (0.701), `EventSrcPCPointer.m` (0.654), `kmDevice.m` (0.635), `TYPE5Keyboard.m` (0.503).
- Evidence notes `x86-*.md` of these files name the older hashes; they stay as records of their time.
- Build: SPARC `m3p1126-cc`, m68k `m7p1126-m68k-cc` and `-ln`, x86 `s6lw-*` and `s6p1126-ln1`; the three kernels equal the originals (33469393..., dff6c51c..., 287ababa...). Against plan 1123: SPARC 410 objects, 357 the same file, 53 with other debug records only; m68k 296 objects, 296 the same file, 0 with other debug records only; x86 403 objects, 341 the same file, 62 with other debug records only; no other difference.
- Gates 119, all ok; tests 74, all OK. Record `09_validation/reconstruction/m9-notices-1126-20261223.json`.
- The notices do not settle the licence of the whole tree (D017).
