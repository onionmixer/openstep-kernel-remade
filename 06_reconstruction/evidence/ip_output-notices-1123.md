# Plan 1123: one text of `ip_output.c`; the `kd.c` notices in the SPARC `BasicConsole.c` (2026-12-23, D424)

## ip_output.c
- `07_kernel/src/bsd/netinet/ip_output.c` (SHA-256 6e061062daccd43f -> ff6d7f240a6cc592) now has, without a condition, form q02 of plan 1089: `sumoff = 10` once before the loop and `cp = map + sumoff` for both checksum patches. The plan 383 form is replaced. The overlays `v183.34/m68k` (plan 459, D077) and `v183.34/sparc` (plan 1090) are removed. Code tokens = those of the SPARC overlay with its `#if sparc` arms.
- The bytes do not fix the form: q03 and q06 of plan 1089 give the same code. One text for three kernels is preferred to three texts; this is a choice (D424, in place of D077), not a fact about the original source. The names `sumoff` and `cp` are provisional.
- Earlier records (`x86-ip_output.md`, `m68k-ip-output.diff`, `sparc-ip_output.diff`, their MODIFICATIONS rows, the function tables at commit 7735da8aa) are unchanged as records of their time.

## BasicConsole.c
- `07_kernel/v183.34/sparc/src/bsd/dev/sparc/BasicConsole.c` (SHA-256 53973d20ab397a65 -> fbd110e9481fcefd): lines 1-75 of Mach4 `i386/kernel/i386at/kd.c` (Carnegie Mellon; Olivetti, two; Intel) stand after the head comment, byte for byte; the sentence that they are not included is corrected. Comments only. `is_upper`, `is_lower`, `get_number` do the same as `kd_isupper`, `kd_islower`, `kd_atoi`; they were written from the bytes before that comparison (plan 1044). The license judgement is the user's (D017).

## Checks
- SPARC `m3p1123-cc`, m68k `m7p1123-m68k-cc` and `-ln`, x86 `s6lv-*` and `s6p1123-ln1`: the three kernels equal the originals (SHA-256 33469393..., dff6c51c..., 287ababa...).
- Objects against plan 1120: SPARC 410 objects, 394 the same file, 16 with other debug records only; m68k 296 objects, 295 the same file, 1 with other debug records only; x86 403 objects, 387 the same file, 16 with other debug records only; no other difference.
- Gates 118, all ok; tests 73, all OK. Record `09_validation/reconstruction/m9-ipout-notices-1123-20261223.json`.
- `v183.34/README.md`: plan 1121 had edited it without running the gates, whose restored trees pin its older text; `pre1123.json` puts it back to the text before plan 1121.
