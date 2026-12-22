# SPARC function to source table (plan 1115, 2026-12-23)

`06_reconstruction/sparc-function-sources.tsv`: 5097 rows. 07 is not changed. Columns and status words: `functions-m68k-1114.md`; `sdk` = a function of a NeXT SDK header that is not in 07, `unmeasured` = the lexer does not see the function.

## How a row is made

- Function records of the linked, unstripped SPARC kernel of run `m3p1113-cc` (`out/k.sys`); its `__text` is byte-identical to the original's.
- Many records name the source in a short form (`Object.m`). Each of the 381 linked groups with functions equals exactly one object by source name and order of functions; the compile command of that object and the stage manifest give the 07 file.
- The original has no symbols for the 1,051 Objective-C methods. Their names are those of the build.
- 312 assembly labels; 7 constant tables of `objc-globaltext.m`, which the original also has in `__text`.

| status | rows |
|---|---|
| `asm` | 312 |
| `agrees` | 2069 |
| `none` | 1205 |
| `other` | 23 |
| `other-name` | 59 |
| `mig` | 229 |
| `d030` | 1183 |
| `sdk` | 3 |
| `unmeasured` | 7 |
| `const` | 7 |

The 7 unmeasured functions return a function pointer or have their name inside the macro `__S()`: `_path_getdecodefunc`, `_path_getencodefunc`, `_path_getmatchfunc`, `_scsi_cbq_remove`, `__sel_registerName`, `__sel_unloadSelectors`, `__sel_init`.

## Correction of the m68k table

Plan 1114 joined the measurements by function name. Where a file has two functions of one name in different `#if` arms, some rows showed the arm that is not compiled. Both tables now use the function that holds the line of the function record. 17 m68k rows changed; 9 of them changed from `agrees` to `none`, because the compiled arm is a short function of this project. `m9-functions-m68k-1114-20261223.json` keeps the old counts; the record of this plan has the new ones.
