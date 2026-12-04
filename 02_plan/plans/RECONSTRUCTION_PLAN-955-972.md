# 커널 소스 복원 작업계획 — 보관 §955–972

`02_plan/RECONSTRUCTION_PLAN.md` 의 §955–972(SPARC M4 가운데 구간 M4-c 의 이어짐: 객체 통째 적격 다섯의 07 글 그대로 탐침(§955, D269; 지지 안 됨), 작은 넷 `next_table`·`next_exception`·`APM`·`miniMonMachdep` 의 바이트 탐침과 반영(§956·§957, D270·D271), `unix_startup` 의 탐침과 반영(§958·§959, D272·D273), 어셈블리 조각 `EventShmemLock.s`·`zsasm.s` 의 탐침과 반영(§960·§961, D274·D275), 남은 M4-c 다시 살핌(§962, D276), `kern_softint` 묶음의 탐침과 `kern_softint.c`·`machdep.c` 반영(§963·§964, D277–D279), `in_cksum` 구간(행 sparc-283)의 탐침과 `intr_iom.c` 반영(§965·§966, D280–D283), zs 묶음의 단위·경계 사실과 E `espdma` 탐침·반영(§967·§968, D284–D286), ZC 의 자료 경계·바이트 탐침(§969, D287), `_zslevel6intr` RTL 진단(§970, D288), `register short v` 단위 경로 탐침(§971, D289), `zs_common.c` 반영(§972, D290))를 절 번호·내용 그대로 옮긴 보관본입니다(2026-12-04, D026 방식, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 본문은 `---` 아래부터입니다.

---

## 955. M4-SPARC-25 — D269: §954 의 객체 통째 탐침 적격 다섯을 07 글 그대로 SPARC 로 컴파일하는 탐침(코딩 전 계획, 2026-11-27; 07 변경 없음, 실기는 컴파일만)

### 955.1 사실(python; `scratch/p955/_facts.out`)
- **대상**(§954 기록 b6efafd6 의 적격 다섯; 원본 이름·주소는 원본 기호, 크기는 원본 기호 범위 = §944 항목 크기):

  | 단위 | 07 파일 | 행 | 원본 함수(주소, B) |
  |---|---|---|---|
  | `next_table` | m68k `src/machdep/m68k/next_table.c`(926e1db8) | sparc-293 | `_machine_table_setokay` 0xf009a098 12, `_machine_table` 0xf009a0a4 12 |
  | `next_exception` | m68k `next_exception.c`(8605f15d) | sparc-346 | `_machine_exception` 0xf00aa908 56 |
  | `APM` | m68k `APM.c`(dd1f283d) | sparc-252 | `_PMConnect` 0xf00948ac 20 … `_PMUpdateClock` 0xf0094934 12(아홉, 148 B, 이어짐) |
  | `miniMonMachdep` | m68k `miniMonMachdep.c`(84084cad) | sparc-251 | `_miniMonReboot` 0xf00947cc 32 … `_miniMonPutchar` 0xf0094894 24(여섯, 224 B) |
  | `unix_startup` | x86 `src/machdep/i386/unix_startup.c`(7077a7a8) | sparc-347 | `_startup_early` 0xf00aa940 436, `_startup` 0xf00aaaf4 1048 |

- **줄**: §947 규칙(`m4_sparc_mdc.sparc_x_line`: x86 G1X 줄(`m3p809-g1x.cmd`, deaee386)에서 `-arch`, 최적화 묶음 → D183 묶음, 출력만 바꿈). m68k 파일은 행 키가 짝짓는 x86 파일의 줄에서 `-c` 소스만 바꿉니다. 짝은 `machdep.c`(L2_342), `unix_signal.c`(L2_182), `APM_i386.c`(L2_349), `miniMonMachdep.c`(L2_319)입니다. `unix_startup` 은 자기 x86 줄(L2_183)을 씁니다. 바뀐 낱말 자리(0 부터)는 python 으로 미리 봤습니다. x86 소스 그대로인 중간 줄은 다섯 모두 3·35·40 이고, m68k 넷의 최종 줄은 `-c` 소스까지 3·35·38·40 입니다. `unix_startup` 은 3·35·40 입니다. 고른 G1X 줄 다섯의 깃발 앞부분은 서로 같습니다. 이것이 원본 SPARC 빌드의 깃발과 같다는 증거는 아닙니다.
- **스테이지**: 지금 스테이지 `m3p953-stage` 에는 `src/machdep/m68k/` 가 없고, `src/machdep/i386/unix_startup.c` 는 07 본 파일로 있습니다.
- **미리 보이는 위험**:
  - `next_table.c` 는 41 줄에서 `<m68k/cpu.h>` 를 조건 없이 들여옵니다. SPARC 줄의 `-I` 로는 찾지 못하므로(스테이지에 없음) 컴파일이 실패할 것으로 봅니다. 그 밖의 머리(`<dev/busvar.h>`·`<kern/power.h>`·`<kern/miniMonPrivate.h>` 등)는 `-Isrc/src/bsd`·`-Isrc/src` 로 찾습니다(python 확인).
  - 표·자료 절이 생기면 텍스트만 허용하는 관문에 걸립니다. "객체 통째 적격" 은 텍스트 정의만 본 기준이라 관문 통과를 뜻하지 않습니다. `miniMonMachdep.c` 는 초기화한 명령 표(53 줄)를 정의하고, `unix_startup.c` 는 초기화한 전역(28·29 줄)과 문자열(91 줄)을 가집니다.
  - 미리 판단하지 않고 run 결과로 적습니다.
- **앞 검증기 기준점**(D246): `verify954` 본문 `scratch/p955/verify954-body-pre955.out`(4cf5b05a, `FAILURES 5 / 6`; `documents` 는 §954 계획 글을 보관 파일로 옮겨서 FAIL, 계획 정리 뒤 HANDOFF 에 적은 대로).

### 955.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_mde.py`, 시험 `test_m4_sparc_mde.py`; 앞 도구는 쓰기만)
1. **탐침 스테이지** `08_build/runs/tools/m4p955-stage` = `m3p953-stage`(목록 SHA 고정) + 07 m68k 파일 넷을 `src/machdep/m68k/<파일>.c` 로 더함(바이트 그대로). 단정: 옛 파일 모두 그대로, 더한 것 정확히 넷, 스테이지의 `src/machdep/i386/unix_startup.c` = 지금 07 본 파일(§947 의 같은 검사 꼴).
2. **명령** `m4p955-sparc`: 단위마다 `-M` 줄(`m3_sparc_wide.dep_line`)과 컴파일 줄. 출력은 `P955__<키>__<단위>.o` 이고 RUN 10·EXPECT 5 입니다. 줄마다 x86 줄과 다른 낱말 자리를 단정합니다. m68k 는 거기에 `-c` 소스 하나를 더 단정합니다.
3. **실기** `scratch/p955/run955.sh`(§947 꼴): LOCK·gnfsd 확인, 지문 앞 = `08_build/artifacts/m3p953/tools-post.txt`, `kr_run` prepare/launch/wait/collect.
   - 컴파일 실패는 §947 처럼 받습니다(`m4_sparc_mdc.collect_ok` 꼴: `-M` 실패는 같은 파일의 컴파일도 실패할 때만). 게시되지 않으면 스테이지 목록을 검사한 뒤 스테이지에서 읽습니다.
   - 바꿀 자리 수는 python 으로 먼저 셉니다.
4. **판정**(`mde.py compare OUT.json`, 두 번 같음): §949 의 `m4_sparc_mdb.gates`(자료 없는 단위로)와 `judge`, `l1_sparc` 비교(`__text` 를 첫 함수 주소에 고정).
   - `l1_sparc.compare` 의 넷째 인수 `{'__TEXT,__text'}` 는 절 거르개가 아니라 `by_symbol`(이름으로 함수 자리를 찾음)입니다. L1 은 모든 절을 다루므로 객체 판정은 다른 절이 배치되지 않아도 실패합니다. 그래서 진단은 셋으로 나눠 적습니다: 객체 판정, 고정 배치에서의 텍스트 함수 판정(다른 바이트·참조), 절 목록.
   - 관문에 걸려도 컴파일이 되고 `__text` 가 있으면 L1 은 돌고(`m4_sparc_mdb.py` 253 줄 꼴) `judge` 는 `gate` 를 냅니다. 이를 진단으로 적습니다. supported 는 받아들임이 아닙니다.
   - 실행 무결성은 `m4_sparc_mdb.run_info` 의 논리를 새 도구에 옮겨 씁니다(그 함수는 §949 전용 전역을 써서 그대로 부를 수 없음). `-M` 은 0·2·4·6·8, 컴파일은 1·3·5·7·9 번 명령이고, 게시되지 않으면 스테이지 목록 전체가 맞는지 본 뒤 성공한 객체만 스테이지에서 읽습니다. 지문은 뒤 = 앞.
   - 실패한 컴파일은 stderr 앞부분을 적습니다.
5. **기록** `09_validation/reconstruction/m4-sparc-mde-955-20261127.json`, **독립 검증** `scratch/p955/verify955.py`.
   - 앞 검증기는 D246 대로 verify954 본문만 돌립니다.
   - 예측: verify954 본문은 10_tools 와 새 스테이지·run 을 보지 않습니다. 지금 07 내용(`object runs`·`pieces`)은 보지만 이 절은 07 을 바꾸지 않습니다. 새 run `m4p955-sparc` 는 그 검사의 run 고르기(`s6l*-g1a` 와 `m7p787-cc1`)에 들지 않습니다. 그래서 출력이 기준점과 바이트째 같을 것입니다(`FAILURES 5 / 6`, 통과 5·실패 1, `documents` 만 FAIL).
   - `stage_sparc.py` 와 앞 도구를 바꾸지 않으므로 회귀 run 은 돌리지 않습니다(그 파일들이 그대로임은 검증기에서 SHA 로 확인).

### 955.3 하지 않는 것
- 07 변경, 받아들임, 다른 단위(거의 적격 ev.c·kdp_machdep, M4-c3 조각), 커밋.

### 955.4 교차검토(codex, 코딩 전, 2026-11-27; gpt-6.1-sol, 읽기 전용) 판정
codex 의 주장을 python 으로 다시 보거나 인용 줄을 열었습니다. 내 오류부터 적습니다.

내 오류: (1) 바뀐 낱말 자리를 m68k 최종 줄이 아닌 중간 줄 기준으로만 적었습니다(최종은 3·35·38·40). (2) 머리 위험을 넷으로 넓게 적었는데 찾지 못하는 것은 `<m68k/cpu.h>` 하나입니다(앞서 내 python 으로도 확인했음). (3) L1 의 넷째 인수를 텍스트 거르개처럼 적었습니다. (4) 앞 검증기 본문이 07 을 보지 않는다고 적었는데, 지금 07 내용을 봅니다(예측 자체는 그대로).

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 함수 이름·주소·크기가 원본 기호와 §944 항목과 맞음(크기는 기호 범위) | `_facts.out`(내 python: `OrigImg.single`·`extent` 와 §944 항목 크기 같음) | ✅ 채택 |
| 2 | 깃발 앞부분이 다섯 줄 모두 같음; m68k 최종 줄은 3·35·38·40 | 내 python 미리 보기(중간 줄 3·35·40); 최종 줄은 도구 단정으로 확인 예정 | ✅ 채택(내 오류 1): 955.1 |
| 3 | 찾지 못하는 머리는 `<m68k/cpu.h>` 뿐 | 내 python: 스테이지에서 `-I` 목록으로 머리 일곱을 찾음(`m68k/cpu.h` 만 없음); `next_table.c:41` 열람 | ✅ 채택(내 오류 2): 955.1 |
| 4 | 관문(자료 없음)은 여분 절이 있으면 실패, COMMON 은 원본 이름이면 통과 | `m4_sparc_mdb.py` 63–90 줄(앞서 열람) | ✅ 채택 |
| 5 | L1 넷째 인수는 `by_symbol`; 객체 판정은 모든 절 | `l1_sparc.py:202` `def compare(img, objpath, placements, ranges=None, by_symbol=())` 열람 | ✅ 채택(내 오류 3): 955.2 의 4 |
| 6 | `run_info` 는 §949 전역을 쓰므로 논리만 옮길 것 | `m4_sparc_mdb.py` 181–221 줄(`stage(nn)`·`rid(nn)`·`collect_path(nn)` 사용) 열람 | ✅ 채택: 955.2 의 4 |
| 7 | 앞 검증기 본문은 지금 07 내용을 봄(`object runs`·`pieces`), 예측은 그대로 | `verify954_body.py` 114–160 줄(`cur07` 로 07 파일 SHA 를 맞댐), 228 줄 열람 | ✅ 채택(내 오류 4): 955.2 의 5 |
| 8 | 적격은 관문 통과를 뜻하지 않음(`miniMonMachdep.c:53` 표, `unix_startup.c:28·29·91`) | 세 곳 열람 | ✅ 채택: 955.1 |
| 9 | 스테이지의 `unix_startup.c` = 지금 07 확인, 지문 뒤 = 앞 | §947 도구의 같은 검사 꼴(앞서 열람) | ✅ 채택: 955.2 의 1·4 |

### 955.5 결과(2026-11-27; 기록 `09_validation/reconstruction/m4-sparc-mde-955-20261127.json`, SHA e9d17bcc; `verify955` ALL OK 8 / 8)
내 오류(먼저): 계획 단계의 오류는 955.4 에 적었습니다. 코딩 중 오류는 셋이었고, 결과에 들어가기 전에 모두 바로잡았습니다.
1. 시험 기대에 35 번 낱말을 `-g` 로 짐작해 넣었습니다(실제는 `-O3` → `-O2`). 시험이 실패했고 `&&` 로 이어 두어 스테이지는 만들어지지 않았습니다. 낱말을 찍어 확인한 뒤 고쳤습니다.
2. 도구의 한 단정을 군더더기 있는 `or` 꼴로 썼습니다. 돌리기 전에 미리 본 값 하나로 좁혔습니다.
3. 검증기의 07 검사가 설명보다 좁았습니다(새 파일 없음만 봄). §953 상태 목록 전체와 맞대도록 고쳐 다시 돌렸습니다.
- **스테이지** `m4p955-stage`(899 = 895 + m68k 07 파일 넷), **run** `m4p955-sparc`(RUN 10·EXPECT 5). 게시되지 않았고(허용한 실패 꼴), 지문 앞 = 뒤 = §953 뒤.
- **결과: 다섯 모두 지지되지 않음.**
  - `next_table`: `-M`(전처리)에서 실패했습니다. `next_table.c:41: m68k/cpu.h: No such file or directory` 로, 미리 본 그대로입니다.
  - 나머지 넷은 컴파일되었지만 텍스트 크기가 원본과 다릅니다(관문 `gate`). `next_exception` 80 B(원본 56), `APM` 140 B(원본 148), `miniMonMachdep` 72 B(원본 224), `unix_startup` 1,236 B(원본 1,484)입니다.
  - `miniMonMachdep`(명령 표)·`unix_startup`(초기화 전역·문자열)은 `__data` 도 냅니다.
  - L1 진단(고정 배치)은 넷 모두 객체 `NOT_MATCH` 이고, 함수마다 다른 바이트가 남습니다.
- **판단(사실에서만)**: 07 의 m68k·x86 글을 그대로 SPARC 로 컴파일해서는 이 다섯이 원본이 되지 않습니다. 원본 SPARC 함수의 몸이 다른 글에서 왔거나, 같은 글이라도 아키텍처 갈래가 다릅니다. 다음은 §949 꼴의 바이트 탐침(원본 바이트에서 SPARC 글을 쓰거나 07 글을 원본 바이트에 맞춰 고침, D024·D237)이 될 것입니다.
- **독립 검증** `scratch/p955/verify955.py`(SHA `e25ef797`) ALL OK 8 / 8. 앞 검증기(D246)는 verify954 본문이 예측대로 기준점과 바이트째 같습니다(`FAILURES 5 / 6`; `documents` 는 §944–954 보관 정리로 FAIL).
- **한계**: SPARC 컴파일만, 탐침 스테이지만입니다. 07 은 바뀌지 않았습니다.
- **다음**: 사용자 결정 D270 으로 여쭙니다.

## 956. M4-SPARC-26 — D270: 작은 넷(`next_table`·`next_exception`·`APM`·`miniMonMachdep`)의 바이트 탐침(코딩 전 계획, 2026-11-27; 07 변경 없음, 실기는 컴파일만)

### 956.1 사실(python; 원본 풀이 `scratch/p956/_dis.out`, §949 의 `scratch/p949/dis.py` 로)
- **`next_table`**(24 B): `_machine_table_setokay` = `save; ret; restore %g0,-1,%o0`, `_machine_table` = `save; ret; restore %g0,0,%o0`. 07 x86 `machdep.c` 283–293 줄의 두 함수(`return (-1)`, `return (0)`)와 같은 꼴입니다. 07 m68k `next_table.c` 는 다른 몸이고, `<m68k/cpu.h>` 때문에 SPARC 에서 전처리되지 않습니다(§955).
- **`next_exception`**(56 B): 예외 2 이면 4, 3 이면 8 을 `%g2` 에 두고, 합친 꼬리에서 `*unix_signal`(넷째 인수)과 `*unix_code = code`(다섯째·둘째) 를 저장한 뒤 1 을 돌려줍니다. 그 밖이면 0 입니다. 07 m68k `next_exception.c`(NeXTMach mk-108.1 글)에서 `EXC_EMULATION` 갈래(45–48 줄)를 뺀 꼴입니다. 상수는 스테이지 머리 파일에서 `EXC_BAD_INSTRUCTION`=2·`EXC_ARITHMETIC`=3(`mach/exception.h` 72·75 줄), `SIGILL`=4·`SIGFPE`=8(`bsd/sys/signal.h` 41·62 줄)입니다(python·grep 확인).
- **`APM`**(148 B, 아홉): 07 m68k `APM.c` 와 같은 꼴입니다. 다른 곳은 `_PMConnect` 하나로, `sethi %hi(0x3e80000); or …,256` 은 `pm_err(0x100)` = `PM_R_UNSUPPORTED`(`kern/power.h` 37·49 줄)입니다. §955 의 크기 차이 8 B(140 대 148)가 이 한 곳(`return 0` 12 B 대 20 B)과 맞습니다. §955 객체를 함수마다 제 경계로 원본과 맞대면 `_PMConnect` 말고 여덟 몸은 바이트째 같습니다(python). `pm_err(0x100)` = 0x3e80100 도 python 으로 셈했습니다(`mach/error.h` 104·105·117 줄). `PMSetPowerState`·`PMGetPowerEvent` 는 `PM_R_BAD_STATE`·`PM_R_NO_EVENT` 로 07 과 같고, `PMGetPowerStatus` 는 255·255·0 을 저장합니다(`PM_LINE_UNKNOWN`·`PM_BATT_UNKNOWN` = 0xFF).
- **`miniMonMachdep`**(224 B, 여섯) — 07 x86 `miniMonMachdep.c` 의 몸에 가깝고, 07 m68k 는 빈 몸입니다.
  - `miniMonReboot`: `boot(1, 4, s)` 다음 `return FALSE`. 1 = `RB_BOOT`, 4 = `RB_NOSYNC`(스테이지 `bsd/sys/reboot.h` 97·89 줄)이고, x86 주석 "Reboot without sync." 와 맞습니다. `s` 는 0xf01128b0 입니다.
  - `miniMonHalt`: `reboot_mach(8)` 다음 `return FALSE`. 8 = `RB_HALT` 로 x86 과 같습니다.
  - `miniMonGdb`: `ta 8; nop` 다음 `return FALSE`. x86 은 `asm("int3")` 입니다.
  - `miniMonTryGetchar`: `return kmtrygetc()`.
  - `miniMonGetchar`: x86 과 같은 갈래(127 → 8, 13 → `kmputc(0,13)` 다음 10, 21 그대로, 끝에 `kmputc(0,c)`; `return c`).
  - `miniMonPutchar`: `kmputc(0, c)`.
  - 자료 `_miniMonMDCommands`(0xf01128a0)부터 다음 기호 `_fpu_exists`(0xf01128c8)까지 40 B 가 모두 0 입니다. 따라서 표는 m68k 처럼 끝 항목 `{0,0,0}`(12 B)만 있다고 봅니다. `s` = 표 + 16 은 내용이 빈 문자열입니다. 이것이 이 객체의 `""` 라는 것(`-fwritable-strings` 이라 `__data` 에 놓이고 8 B 맞춤이면 16 에 옴), 0 구간 전체가 이 객체 것이라는 것, gcc 2.7 SPARC 의 문자열 8 B 맞춤은 모두 추정이며 탐침이 확인합니다.
- **줄·스테이지**: §955 의 줄(`m4_sparc_mde.commands` 의 앞 넷, 짝 x86 G1X 줄 + `-c src/src/machdep/m68k/<단위>.c`)을 출력 이름만 바꿔 씁니다. 후보는 §955 와 같은 탐침 자리 `src/machdep/m68k/<단위>.c` 에 둡니다(받아들일 때의 경로는 그때 정함).
- **앞 검증기 기준점**(D246): `verify955` 본문 `scratch/p956/verify955-body-pre956.out`(bd7b3dfe, ALL OK 7 / 7).

### 956.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_mdf.py`, 시험 `test_m4_sparc_mdf.py`; §949 의 반복 꼴)
1. **후보 p01**(`scratch/p956/iter/p01/<단위>.c`, 프로젝트 글, D024·D237). 각 파일 머리에 "원본 SPARC 바이트에서 씀, 계획 956" 을 적고, 07 글에서 바꾼 줄에는 `plan 956` 표시를 답니다.
   - `next_table.c`: 07 x86 `machdep.c` 283–293 줄의 두 함수 글. `<sys/types.h>` 를 들여옵니다.
   - `next_exception.c`: 07 m68k 글(NeXTMach mk-108.1 `next/next_exception.c` 글, 07 PROVENANCE 의 출처를 따름)에서 `EXC_EMULATION` 갈래만 뺀 것. 고지는 그대로 두고, 뺀 자리에 표시합니다.
   - `APM.c`: 07 m68k 글(APSL 머리, 07 PROVENANCE 의 출처를 따름)에서 `PMConnect` 의 `return PM_R_SUCCESS;` 를 `return PM_R_UNSUPPORTED;` 로 바꾼 것. 머리는 그대로 둡니다.
   - 넷 모두 "프로젝트 글" 로 뭉뚱그리지 않습니다. 07 글을 옮긴 부분과 계획 956 의 고침을 파일 머리와 표시로 나눠 적습니다(출처·고지는 07 파일의 것을 따름).
   - `miniMonMachdep.c`: 07 x86 글의 머리와 들여오기(`<sys/reboot.h>`·`<kern/miniMonPrivate.h>`), 끝 항목만 있는 표, 여섯 함수. x86 몸을 기준으로 하되 SPARC 바이트에 맞춰 두 곳을 바꿉니다. `miniMonReboot` 은 `boot(RB_BOOT, RB_NOSYNC, "")`, `miniMonGdb` 는 `asm volatile("ta 8; nop")` 입니다. x86 전용 명령(`miniMonBacktrace`·`miniMonDump`·도우미)과 `<kern/thread.h>` 는 넣지 않습니다.
2. **스테이지** `08_build/runs/tools/m4p956-pNN-stage` = `m3p953-stage`(목록 SHA 고정) + 후보 넷을 `src/machdep/m68k/<단위>.c` 로 더함. **명령** `m4p956-sparc-pNN`(RUN 8·EXPECT 4, 출력 `P956pNN__<키>__<단위>.o`).
3. **판정**(§949 꼴, 두 번 같음): `m4_sparc_mdb.gates`·`judge` 와 `l1_sparc`(`__text` 를 첫 함수 주소에 고정)를 씁니다.
   - `miniMonMachdep` 만 자료 단위로 다룹니다. `m4_sparc_mdb.gates` 의 인수는 `data = (0xf01128a0, tuple(range(1, 41)))`(다음 기호까지), `local = [('_miniMonMDCommands', 'SECT', '__data', True, 0)]` 입니다(`obj_symbols` 의 튜플 = 이름·종류·절·외부 여부·절 안 값; 이 표는 외부이므로 `True`).
   - 그 문자열을 이 객체가 가진다고 말하려면 `__data` 가 17 B 이상이고 그 16 번 바이트가 0 이어야 합니다. 이를 따로 검사합니다(관문의 크기 범위와 재배치 비교만으로는 대상이 절 안에 드는지 확인되지 않음).
   - 관문에 걸려도 컴파일되면 L1 진단(객체 판정·고정 배치의 함수 판정·절 목록)을 적습니다.
4. **되풀이**: 맞지 않은 단위만 고쳐 다음 pNN 으로 돌립니다(최대 8). 반복마다 `scratch/p956/iter.tsv` 에 단위·SHA·결과·고친 점을 적습니다. 맞은 단위는 그 글 그대로 다음 반복에도 넣어 같음을 다시 봅니다.
5. **기록** `09_validation/reconstruction/m4-sparc-mdf-956-20261127.json`(마지막 반복), **독립 검증** `scratch/p956/verify956.py`. 앞 검증기는 D246 대로 verify955 본문만 돌립니다. 예측: 10_tools git status 를 정확한 목록으로 보는 `07, tools, documents` 만 OK → FAIL(새 도구 둘), `FAILURES 6 / 7`(통과 6·실패 1).

### 956.3 하지 않는 것
- 07 변경, 받아들임, `unix_startup`(나중), 커밋.

### 956.4 교차검토(codex, 코딩 전, 2026-11-27; gpt-6.1-sol, 읽기 전용) 판정
codex 의 주장을 python 으로 다시 보거나 인용 줄을 열었습니다. 내 오류부터 적습니다.

내 오류: (1) `next_exception` 의 상수 확인을 "탐침 컴파일이 함" 으로 미뤘는데, 머리 파일에서 바로 확인할 수 있었습니다(codex 회신 전에 내가 grep 으로 확인함). (2) 자료 관문 인수를 정하지 않았고, 문자열 소유를 검사할 조건이 없었습니다. (3) 넷을 "프로젝트 글" 로 뭉뚱그려, 07 글을 옮긴 부분의 출처·고지를 나눠 적는 것을 빠뜨렸습니다. (4) 이 절 정리 스크립트에서 초안 한 줄의 들여쓰기를 짐작해 단정이 멈췄습니다(쓴 것 없음).

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | `next_table`: x86 `machdep.c` 283–293 줄이 두 함수와 같은 꼴; `<sys/types.h>` 로 `caddr_t`·`u_int` | `machdep.c` 280–293 줄 열람(`return (-1)`·`return (0)`) | ✅ 채택 |
| 2 | `next_exception`: `EXC_EMULATION` 만 빼면 맞는 꼴; 상수 2·3·4·8 | `_dis.out` 7–20 행, m68k 글 29–53 줄 열람; `exception.h` 72·75 줄, `signal.h` 41·62 줄 grep | ✅ 채택(내 오류 1): 956.1 |
| 3 | `pm_err(0x100)` = 0x3e80100; `PMConnect` 만 다름(나머지 여덟 바이트째 같음) | 내 python 셈(0x3e80100); 내 python 으로 §955 객체를 함수 경계로 맞댐(`_PMConnect` 만 False) | ✅ 채택: 956.1 |
| 4 | `miniMonMachdep` 여섯 몸·`boot` 인수 차례·`RB_*` 값 맞음; `ta 8; nop` 의 실제 출력은 미확인 | `_dis.out` 58–113 행, x86 글 148–209 줄, `reboot.h` 89·97 줄 열람 | ✅ 채택(어셈블 결과는 탐침이 확인) |
| 5 | 문자열 `""`·0 구간 소유·8 B 맞춤은 추정 | 내 python 으로 0xf01128a0–0xf01128c8 의 40 B 가 0 임을 읽음 | ⚖️ 부분 채택: 956.1 에 추정으로 적음 |
| 6 | 자료 관문 인수 `data=(0xf01128a0, 1–40)`, `local` 의 넷째 칸 `True` | `m5_sparc_vmkern.py` 137–145 줄(튜플 차례) 열람, `m4_sparc_mdb.py:24` | ✅ 채택(내 오류 2): 956.2 의 3 |
| 7 | 문자열 소유는 `__data` ≥ 17 B 와 16 번 바이트 0 으로 따로 검사 | 관문 63–90 줄은 크기 범위만 봄(앞서 열람) | ✅ 채택(내 오류 2): 956.2 의 3 |
| 8 | 스테이지는 MDE 의 더하기 꼴, 명령은 앞 넷 단위(RUN 8·EXPECT 4) | `m4_sparc_mde.py` `stage_check`·`commands_from`(내가 쓴 글) | ✅ 채택 |
| 9 | 앞 검증기 예측 `FAILURES 6 / 7`(통과 6) | `verify955_body.py` 의 `07, tools, documents` 검사(10_tools 정확 목록, §955 에서 내가 고친 글) | ✅ 채택 |
| 10 | 07 글을 옮긴 후보는 출처·고지를 따로 적을 것 | 07 m68k `next_exception.c` 1–14 줄(NeXT 고지·plan 602 주석), `APM.c` 1–28 줄(APSL) 열람 | ✅ 채택(내 오류 3): 956.2 의 1 |

### 956.5 결과(2026-11-27; 기록 `09_validation/reconstruction/m4-sparc-mdf-956-20261127.json`, SHA dbf11958; `verify956` ALL OK 9 / 9)
내 오류(먼저): 계획 단계의 오류는 956.4 에 적었습니다. 코딩 중 오류는 셋이었고, 결과에 들어가기 전에 모두 바로잡았습니다.
1. 검증기 8 번 검사에 정수와 목록을 맞대는 엉터리 조건을 `... and True or (...)` 꼴로 넣었습니다. 돌리기 전에 다시 읽으며 지웠습니다.
2. 검증기의 "`<kern/thread.h>` 가 없음" 조건이 후보의 머리 주석 글에 걸려 거짓이 되었습니다(후보는 그 머리를 들여오지 않음). `#import` 줄로 좁혀 다시 돌렸습니다.
3. 쓸데없는 `grep -c` 를 다시 썼습니다(출력 버림).
- **p01 이 첫 시도에 넷 모두 지지**(run `m4p956-sparc-p01`, 8 명령 모두 0, 게시, 지문 앞 = 뒤 = §955 뒤): 넷 모두 §949 관문 참, `l1_sparc` OBJECT_MATCH, 함수 모두 `MATCH` 0 B 입니다.
  - `next_table`(24 B): 07 x86 `machdep.c` 283–293 줄의 두 함수 그대로.
  - `next_exception`(56 B): 07 m68k 글(NeXTMach)에서 `EXC_EMULATION` 갈래만 뺌.
  - `APM`(148 B): 07 m68k 글에서 `PMConnect` 만 `PM_R_UNSUPPORTED`.
  - `miniMonMachdep`(224 B + `__data` 17 B): 07 x86 글의 머리·몸에 끝 항목만 있는 표, `boot(RB_BOOT, RB_NOSYNC, "")`, `asm volatile("ta 8; nop")`. `__data` 는 0xf01128a0 에 고정되고 17 B 가 모두 0 이며, 16 번 바이트가 `miniMonReboot` 이 넘기는 빈 문자열입니다(8 B 맞춤 추정이 맞음).
- **독립 검증** `scratch/p956/verify956.py`(SHA `069692d9`) ALL OK 9 / 9. 앞 검증기(D246)는 verify955 본문이 예측대로 `07, tools, documents` 만 FAIL 로 바뀌어 `FAILURES 6 / 7`.
- **한계**: 탐침 자리(`src/machdep/m68k/<단위>.c`)에서만 컴파일했습니다. 받아들일 경로와 출처 기록(07 글을 옮긴 부분의 고지)은 받아들일 때 정합니다. SPARC M4 장부는 323 그대로이고 07 은 바뀌지 않았습니다.
- **다음**: 사용자 결정 D271 로 여쭙니다.

## 957. M4-SPARC-27 — D271 반영: 작은 넷을 SPARC 덮어쓰기 새 파일 `machdep/sparc/<단위>.c` 로, 243 + 4 객체 전체 재컴파일(코딩 전 계획, 2026-11-27; 실기는 컴파일만, 07 본 트리 불변)

### 957.1 사실(python; `scratch/p957/_facts.out`)
- **받아들일 글**: §956 p01 `scratch/p956/iter/p01/{next_table (726ec30d), next_exception (1c83509b), APM (b7ebc9b3), miniMonMachdep (582e2d36)}.c`. 탐침 자리 `src/machdep/m68k/<단위>.c` 에서 OBJECT_MATCH 였습니다(기록 dbf11958). 새 자리 `07_kernel/v183.34/sparc/src/machdep/sparc/<단위>.c` 에는 아직 파일이 없습니다(그 디렉터리에는 `locore.s`·`midasm.s` 가 있음).
- **출처(07 PROVENANCE 행)**:

  | 단위 | 07 출처 행 | 종류·고지 | 후보에 남은 것 |
  |---|---|---|---|
  | `next_table` | x86 `machdep.c` | `authored+nextmach+darwin01` | 283–293 줄은 "the rest authored for this project" 부분 |
  | `next_exception` | m68k 07 파일 | `nextmach`(NeXTMach `mk-108.1/next/next_exception.c`, 파일 안 고지) | 고지 |
  | `APM` | m68k 07 파일 | `darwin01`(`darwin01/kernel/machdep/ppc/APM.c`, APSL) | APSL 머리 그대로 |
  | `miniMonMachdep` | x86 07 파일 | `darwin01`(`darwin01/kernel/machdep/i386/miniMonMachdep.c`, APSL) | x86 머리(APSL·NeXT 고지) 그대로 |

- **`stage_sparc.py`** 3716 줄(`SPARC_C` 52, 마지막 계획 953), 시험 파일 3460 줄. 바뀔 옛 줄은 다섯입니다.

  | 줄 | 내용 |
  |---|---|
  | 295 | `SPARC_C` 마지막 `'src/machdep/i386/in_cksum.c': 953}` |
  | 2321 | `ts` |
  | 2322 | `pre` |
  | 3511 | 관문 사슬 끝 `(950, STAGE_950)` |
  | 3699 | 허용 계획 |

  등록한 `.c` 는 그 계획부터 `sparc_c` 로 스테이징됩니다(2266–2270 줄). 새 경로이므로 `added` 에 듭니다.
- **기준**: run `m3p953-cc`(484/243, 마지막 `V953__S4_011__in_cksum.o`, 31ac9bed), 스테이지 `m3p953-stage`(895, 73/13, 사전 검사 2), 관문 67. 문서는 PROVENANCE 1350, MODIFICATIONS 885, README 61 항목(46 행 끝 `` `--plan 953` 부터 스테이징됩니다. ``)입니다. M4 장부는 323 입니다. run ID `m3p957-cc` 는 비어 있습니다.
- **앞 검증기 기준점**(D246): `verify956` 본문 `scratch/p957/verify956-body-pre957.out`(a30197b4, ALL OK 8 / 8).

### 957.2 방법(§953 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_smadopt.py`)
1. **07 기록**(`scratch/p957/write957.py`): 단정을 모두 먼저, 보존본을 다음, 쓰기를 마지막에 합니다.
   - 새 파일 넷 = p01 바이트 그대로(주석 고침 없음; D271 "p01 글").
   - PROVENANCE 넷(7 칸)은 출처 행의 종류·저장소·경로·고지를 옮기고, "through 07 …; plan 956 의 고침" 과 파일 SHA, 기록 둘(§956 `m4-sparc-mdf-956-20261127.json`·§957 `m4-sparc-sm-adopt-20261127.json`)을 적습니다.
     - `next_table` 은 `authored`(x86 `machdep.c` 의 프로젝트 저작 부분 283–293 줄)로 둡니다.
     - `next_exception` 은 `nextmach`(EXC_EMULATION 갈래를 뺌)로 둡니다.
     - `APM` 은 `darwin01`(APSL; `PMConnect` 반환을 고침)로 둡니다.
     - `miniMonMachdep` 은 `darwin01`(APSL; x86 명령·`<kern/thread.h>` 를 빼고 `boot`·`ta 8` 로 고침)로 둡니다.
   - MODIFICATIONS 넷(새 선택자 `` `v183.34/sparc/src/machdep/sparc/<단위>.c` `` 각 한 번).
   - README 46 행 끝 한 문장(새 경로 넷과 `--plan 957` 을 한 번씩; 앞 반영 검사들이 한 번으로 세는 토큰 열여섯 = §953 도구의 `TOK14` 열넷 + `sparc/src/machdep/i386/in_cksum.c` + `--plan 953` 은 쓰지 않음, python 으로 셈).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯):
   - 머리 설명에 §957 문단을 더합니다.
   - `SPARC_C` 에 넷을 957 로 더합니다(옛 295 줄 `}` → `,`).
   - 상수 `STAGE_953`·`STAGE_953_SHA`·`SM957 = {경로: SHA}` 를 더합니다.
   - `precheck_957` 을 더합니다(`precheck_939` 의 더하기 꼴, §953 의 바꾸기 꼴이 아님). 고정한 m3p953 목록 SHA, 새 경로 넷이 바탕에 없음, 경로 = 바탕 ∪ 넷, 옛 파일 해시 그대로, 새 파일마다 실제 바이트의 SHA = 고정 SHA = 목록 SHA, 출처 = SPARC 덮어쓰기.
   - 사슬은 `ts`·`pre`(`precheck_957` 을 맨 앞에), 관문 `(953, STAGE_953)`(68, 새 `sparc953`), 허용 계획 957 을 고칩니다.
   - 시험 `test_precheck_957`(77 → 78)을 더합니다. 옛 시험의 `v <= 953` 셈(52)은 그대로 둡니다.
3. **스테이지** `m3p953` 과 같은 파일 895 + 넷 = 899, `replaced` 73·`added` 17, **관문** 68(셈은 만든 뒤 python 으로 확인).
4. **명령** `m3p957-cc`: `m3p953-cc` 줄(`V953__` → `V957__`) 다음에 넷의 §956 p01 줄입니다(명령 484–491: `next_table`/S4_012, `next_exception`/S4_013, `APM`/S4_014, `miniMonMachdep`/S4_015). 그 줄은 `-M` 과 `-c` 둘 다의 소스를 `src/src/machdep/sparc/<단위>.c` 로, 컴파일 출력을 `V957__S4_0NN__<단위>.o` 로만 바꿉니다(다른 낱말 같음 단정). RUN 492·EXPECT 247 이고 셈은 python 으로 합니다. 새 도구는 §953 도구의 고정 가정을 바꿉니다: 바탕 셈 (484, 243), 바탕 마지막 `V953__S4_011__in_cksum.o`, 접두 `V953__`·`V957__`·`P956p01__`, 넷의 짝, 묶음 길이는 바탕 길이.
5. **실기** `scratch/p957/run957.sh`(§953 꼴; 바꿀 자리 수는 줄마다 찍어 셈).
6. **반영 비교**(두 번 같음):
   - 243 객체가 `m3p953-cc` 와 파일째 같고, 명령 0–483 의 상태·로그가 같아야 합니다.
   - 넷은 §949 판정으로 supported 여야 합니다. 단위 정보·`DATA`·`LOCAL`·문자열 검사는 §956 도구(`m4_sparc_mdf.UNITS`·`DATA`·`LOCAL`·`string_ok`)의 것을 씁니다(§953 의 `MDB.UNITS`·`MDB.DATA` 를 옮기지 않음).
   - 넷의 코드가 §956 p01 탐침 객체와 같아야 합니다(`m4_sparc_ckd.obj_view(...)[0]`).
   - stab 차례 비교(`m4_sparc_ckp.stab_list`)와 파일째 같음은 따로 적습니다(소스 경로가 바뀌므로 `N_SO` 가 다를 것으로 예측).
   - `-M` 출력은 이어 쓰기(`\` 줄바꿈)를 풀어 낱말로 나눈 뒤, 소스 경로 낱말 하나(`src/src/machdep/m68k/<단위>.c` → `src/src/machdep/sparc/<단위>.c`)만 바꿔 §956 p01 과 맞댑니다. 컴파일 stdout 은 그대로 맞대고, stderr 는 모두 빈 것이어야 합니다.
   - 07 파일 = p01 이어야 합니다. PROVENANCE 검사는 단위마다 다른 종류(`authored`·`nextmach`·`darwin01`·`darwin01`)를 봅니다(§953 의 `authored` 하나 단정을 옮기지 않음).
   - M4 장부 323 → 341 입니다(이름 18).
   - 문서·스테이지·관문·D270·D271 행을 봅니다.
   - 기록 `09_validation/reconstruction/m4-sparc-sm-adopt-20261127.json`.
7. **시험** `test_m4_sparc_smadopt.py`.
   - **회귀** 93 + §953 반영 비교 = 94. 도구 칸 차이는 `stage_sparc.py` 만이어야 합니다. 바꿀 곳은 출력 `scratch/p957/re%d.json`, 기준 `scratch/p953/re%d.json`, `p930` 의 `scratch/p953/re925.json` 셋입니다.
   - **독립 검증** `scratch/p957/verify957.py`.
   - **앞 검증기**(D246): verify956 본문만 돌립니다. 예측: `07, tools, documents`(07 git status·10_tools git status·`stage_sparc.py` SHA)만 OK → FAIL, `FAILURES 7 / 8`.

### 957.3 하지 않는 것
- 07 본 트리 변경, `unix_startup`, 다른 단위, x86·m68k 컴파일, 링크, 커밋.

### 957.4 교차검토(codex, 코딩 전, 2026-11-27; gpt-6.1-sol, 읽기 전용) 판정
codex 의 주장을 python 으로 다시 보거나 인용 줄을 열었습니다. 내 오류부터 적습니다.

내 오류: (1) README 토큰 수를 처음 초안에서 머리로 열다섯이라 적었습니다. codex 에 보내기 전에 python 으로 다시 세어 열여섯으로 고쳤습니다. (2) `precheck_957` 을 §953 의 바꾸기 꼴처럼 적어, 더하기 꼴(`precheck_939`)의 조건(새 경로가 바탕에 없음, 경로 합집합)을 빠뜨렸습니다. (3) `-M` 출력을 아예 맞대지 않기로 했는데, 경로 낱말만 바꿔 맞대면 머리 파일 목록을 확인할 수 있습니다. (4) "기록 셋" 이라 적고 둘만 들었습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 옛 줄 다섯이 전부; 새 경로는 바탕에 없으면 `added` | `_facts.out`(옛 줄 295·2321·2322·3511·3699), `stage_sparc.py` 2266–2270·2302 줄(앞서 열람) | ✅ 채택 |
| 2 | 예측 899·73·17·관문 68(`sparc953`) | python 셈 895 + 4, 13 + 4; 관문 67 + 1(실제 셈은 만든 뒤) | ✅ 채택 |
| 3 | `precheck_957` 은 `precheck_939` 의 더하기 꼴 | `stage_sparc.py` 3256–3273 줄 열람 | ✅ 채택(내 오류 2): 957.2 의 2 |
| 4 | 492/247, 명령 484–491 의 짝; §953 도구의 고정 가정을 바꿀 것 | python 셈 484 + 8, 243 + 4; `m4_sparc_ckadopt.py` 의 `adopt_lines`(§953 에서 내가 쓴 글) | ✅ 채택: 957.2 의 4 |
| 5 | `obj_view(...)[0]` 은 stab 을 빼므로 `N_SO` 만 바뀌면 같음 기대 가능 | `m4_sparc_ckd.py` 71–82 줄(§952 에서 열람) | ✅ 채택 |
| 6 | `-M` 은 경로 낱말만 바꿔 맞댈 것 | `m4p956-sparc-p01/out/_log/00.out` 첫 줄 열람(`next_table.o: src/src/machdep/m68k/next_table.c …`) | ✅ 채택(내 오류 3): 957.2 의 6 |
| 7 | PROVENANCE 종류 넷이 맞음, p01 이 고지를 지님 | PROVENANCE 행 넷(`_facts.out`), p01 머리 grep(APSL·NeXT 저작권), miniMon 머리 = x86 머리 1,246 B(python) | ✅ 채택 |
| 8 | README 토큰 16 개 각 한 번; 회귀 바꿀 곳 셋 | 내 python 셈(16 × 1); `scratch/p953/regress.py` 의 세 줄(§953 에서 내가 쓴 글) | ✅ 채택 |
| 9 | 앞 검증기 `FAILURES 7 / 8` | `verify956_body.py` 의 `07, tools, documents` 검사(§956 에서 내가 쓴 글) | ✅ 채택 |
| 10 | §956 도구의 `UNITS`·`DATA`·`LOCAL`·`string_ok` 를 쓸 것 | `m4_sparc_mdf.py` 23–26 줄(내가 쓴 글) | ✅ 채택: 957.2 의 6 |
| 11 | "기록 셋" 글 오류 | 초안 32 줄 열람 | ✅ 채택(내 오류 4): 957.2 의 1 |

### 957.5 결과(2026-11-27; 기록 `09_validation/reconstruction/m4-sparc-sm-adopt-20261127.json`, SHA b5cb01b4; `verify957` ALL OK 13 / 13)
내 오류(먼저): 계획 단계의 오류는 957.4 에 적었습니다. 코딩 중에는 새 오류가 없었습니다. 셈은 줄마다 찍어 센 뒤 단정했고, 단정은 쓰기 앞에 두었습니다.
- **07**: SPARC 덮어쓰기 새 파일 넷 `07_kernel/v183.34/sparc/src/machdep/sparc/{next_table,next_exception,APM,miniMonMachdep}.c` = §956 p01 그대로. PROVENANCE 1350 → 1354(`authored`·`nextmach`·`darwin01`·`darwin01`, 07 출처 행의 저장소·경로·고지를 옮김), MODIFICATIONS 885 → 889, README 46 행 끝 한 문장.
- **`stage_sparc.py`** 3716 → 3747 줄(더함 31, 바뀐 옛 줄 다섯: 295·2321·2322·3511·3699), `SPARC_C` 56, `precheck_957`(`precheck_939` 의 더하기 꼴). 시험 78 OK.
- **스테이지** `m3p957-stage`(899, `replaced` 73·`added` 17, 사전 검사 12/12), **관문** 68(새 `sparc953`, 모두 참).
- **run** `m3p957-cc`(RUN 492·EXPECT 247): 상태 모두 0, 지문 앞 = 뒤 = §956 p01 뒤.
- **반영 비교**(새 도구 `m4_sparc_smadopt.py`, 시험 3 OK; 두 번 같음): 받아들임 열쇠 열하나 모두 참.
  - 243 객체가 `m3p953-cc` 와 파일째 같고 로그도 같습니다.
  - 넷은 §949 판정으로 supported 이고(miniMonMachdep 은 `__data` 고정·문자열 포함), 코드가 §956 p01 탐침 객체와 같습니다.
  - stab 차이는 넷 모두 `N_SO` 경로 하나(m68k → sparc)이고, 그래서 파일째로는 다릅니다. `-M` 출력은 경로 낱말만 옮기면 탐침과 같고, 컴파일 stdout 도 같으며 stderr 는 빈 것입니다.
  - **SPARC M4 장부 323 → 341**(이름 18).
- **회귀** 94 건 모두 OK(30 초; 도구 칸 차이는 `stage_sparc.py` 만). **독립 검증** `scratch/p957/verify957.py`(SHA `beee7b4f`) ALL OK 13 / 13. 앞 검증기(D246)는 verify956 본문이 예측대로 `07, tools, documents` 만 FAIL 로 바뀌어 `FAILURES 7 / 8`.
- **한계**: SPARC 컴파일만입니다. 넷 가운데 셋은 07 의 NeXTMach·Darwin 0.1(APSL) 글을 옮겨 고친 것이며 고지를 그대로 둡니다(라이선스 판단은 사용자의 것). §955 의 적격 다섯 가운데 `unix_startup` 이 남았습니다.
- **다음**: 사용자 결정 D272 로 여쭙니다.

## 958. M4-SPARC-28 — D272: `unix_startup` 의 바이트 탐침(코딩 전 계획, 2026-11-27; 07 변경 없음, 실기는 컴파일만)

### 958.1 사실(python; 원본 풀이 `scratch/p958/_dis_early.out`·`_dis_startup.out`, 자료 `scratch/p958/_data.out`, 기호 `scratch/p958/_facts.out`)
- **원본 텍스트** [0xf00aa940, 0xf00aaf0c) 1,484 B 는 두 함수입니다. `_startup_early` 436 B, `_startup` 1,048 B 입니다. 07 x86 글 그대로는 1,236 B 였습니다(§955).
- **원본 자료** [0xf011c058, 0xf011c138) 224 B 입니다.
  - 외부 변수 `_nbuf`·`_nmfsbuf`·`_bufpages`·`_debug_init_done`·`_show_space` 가 0, 4, 8, 12, 16 에 놓이고 모두 0 입니다.
  - 20 부터 4 B 가 0 입니다.
  - 문자열 넷이 8 B 맞춤으로 놓입니다. 24 `"startup_early: no memory"`, 56 `"physical memory = %d.%d%d megabytes.\n"`, 96 `"using %d buffers containing %d.%d%d megabytes of memory\n"`, 160 `"available memory = %d.%d%d megabytes. vm_page_free_count = %x\n"` 입니다(python 셈: 마지막 문자열은 223 에서 끝나고, 224 번째 바이트는 다음 객체 앞의 맞춤 0).
  - 다음은 `div.c` 의 SCCS 문자열입니다.
  - x86 07 글에는 `debug_init_done` 이 없습니다.
- **`_startup_early`**(풀이에서 읽은 차례):
  1. `size = nclist*64 + ncsize*72`.
  2. `bufpages == 0` 이면 `bufpages = (mem_size/50) >> page_shift`(부호 없는 나눗셈).
  3. `nbuf == 0` 이면 `nbuf = bufpages` 로 두고, 16 보다 작으면 16 입니다(부호 있는 비교; 07 m68k 글의 `if ((nbuf = bufpages) < 16)` 꼴). 미리 0 이 아닌 `nbuf` 는 이 하한을 건너뜁니다.
  4. `nbuf > 255` 이면 255 입니다(부호 있는 비교, 3 과 따로 적용).
  5. `bufpages > nbuf * (8192 / page_size)` 이면(부호 없는 비교) 그 값으로 둡니다.
  6. `size += nbuf*68`.
  7. `nmfsbuf == 0` 이면 `nbuf/2`(부호 있는 나눗셈).
  8. `size = round_page(size)`(`page_mask`).
  9. `kmem_alloc_wired(kernel_map, &v, size)` 가 0 이 아니면 `panic("startup_early: no memory")`.
  10. `blkclr(v, size)`.
  11. `cfree`·`ncache`·`buf` 를 `valloc` 꼴로 놓습니다(`v` 는 주소가 넘겨지는 지역, `fp-12`; 셋 사이 맞춤 없음, 마지막 증가도 `v` 에 되씀; `v` 는 `kmem_alloc_wired` 앞에서 초기화하지 않음).
  - 07 x86 글(`mem_region`·`pmap_resident_extract`)이나 07 m68k 글(`bzero`·`ns_callout`·`softint`)과는 다릅니다.
- **`_startup`**: 07 x86 글의 뼈대에 다음이 바뀌고 더해진 꼴입니다.
  - `kminit()` 뒤에 `kmpopup(mach_title, 0, 0, 0, 0)` 을 부르고, `startup_early()` 를 부릅니다.
  - `firstaddr = virtual_avail` 다음 `panic_init()` 입니다.
  - `printf(version)` 과 physical memory·`vm_map_find`·`vm_map_remove`·`buffers`·`kmem_suballoc`·`vm_map_pageable` 고리·using·available `printf` 는 07 x86 차례 그대로입니다. physical memory 는 부호 없는 셈(`srl`·`.urem`), using·available 은 부호 있는 셈(`register int nbytes`, `sra`·`.rem`)이고, `base`·`residual` 은 `.div`·`.rem`, 고리 비교는 부호 없음(`unsigned int i`)입니다. `cons.t_dev = makedev(12, 0)` 과 `buffer_max`(fp-12)도 x86 그대로입니다.
  - 들어온 `firstaddr` 인수는 처음에 자기 자리(fp+68)에 저장되고 나중에 `virtual_avail` 로 덮입니다. 그래서 인수 꼴은 그대로 둡니다.
  - 그 뒤에 `callout_init()`, `clock_timer_init()`, `mb_map = kmem_suballoc(kernel_map, &mbutl, &embutl, nmbclusters << 10, FALSE)`, `debug_init_done = 1`, `iom` 이 0 이 아니면 `iom_init()`, 이어서 `configure()`, `spl0()` 를 부릅니다.
- **기호**: `_buffer_map`·`_buffers`·`_cfree`·`_ncache`·`_buf`·`_mb_map`·`_virtual_avail` 은 원본에서 `__common`, `_iom`·`_mach_title` 은 다른 객체의 `__data` 입니다.
- **앞 검증기 기준점**(D246): `verify957` 본문 `scratch/p958/verify957-body-pre958.out`(28b72bc7, ALL OK 12 / 12). 스테이지 `m3p957-stage`(목록 77051edf). run ID `m4p958-sparc-p01` 은 비어 있습니다.

### 958.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_mdg.py`, 시험 `test_m4_sparc_mdg.py`; §956 의 반복 꼴, 단위 하나)
1. **후보 p01** `scratch/p958/iter/p01/unix_startup.c`: 07 x86 `unix_startup.c` 의 머리·들여오기·변수·`startup` 을 바탕으로 원본 바이트에 맞춰 고칩니다(D024·D237). 바꾼 곳은 `plan 958` 로 표시합니다.
   - 변수는 원본 차례 `nbuf`·`nmfsbuf`·`bufpages`·`debug_init_done`·`show_space`(모두 `= 0`)로 둡니다.
   - `startup_early` 는 위 차례대로 새로 씁니다(07 x86 몸을 바꿈).
   - `startup` 은 위의 더하기·바꾸기를 합니다.
   - 필요한 선언(`mach_title`·`virtual_avail`·`iom` 등)은 원본 쓰임에 맞는 `extern` 으로 두되, 머리 파일에 있으면 그것을 씁니다.
2. **탐침 자리** `src/machdep/sparc/unix_startup.c`(받아들일 때의 자리 후보). 스테이지는 `m3p957-stage`(목록 SHA 고정) + 이 파일 하나를 더한 것입니다.
   - 명령: x86 G1X 의 `unix_startup.c` 줄(L2_183)에 §947 규칙(`sparc_x_line`: `-arch`, `-O3` → `-O2`, 출력)을 적용합니다. 그 뒤 컴파일 줄의 `-c` 소스를 이 자리로 옮기고, `-M` 줄은 바뀐 컴파일 줄에서 만듭니다(두 줄 모두 새 경로). 출력은 `P958pNN__L2_183__unix_startup.o` 입니다.
   - 머리: `atop`·`round_page`·`page_shift`·`page_mask`·`page_size`·`mem_size` 는 공통 `mach/vm_param.h`(`vm_page.h` 경유)를 씁니다. `kmem_alloc_wired`·`kmem_suballoc`·`kernel_map`·`mb_map` 은 `vm/vm_kern.h` 에 있습니다. `kmpopup`·`mach_title`·`virtual_avail`·`iom` 은 머리에 없어 `extern` 으로 둡니다(원래 형은 확인되지 않음).
3. **판정**(§949 꼴, 두 번 같음): `m4_sparc_mdb.gates`·`judge` 와 `l1_sparc` 를 씁니다(`__text` 0xf00aa940, `__data` 0xf011c058 고정).
   - 자료는 `data = (0xf011c058, tuple(range(1, 225)))`, `local` = `(이름, 'SECT', '__data', True, 오프셋)` 다섯(0·4·8·12·16)입니다. 후보 `__data` 는 223 B 로 예측합니다(§955 객체의 `__data` 183 B 도 둥글리지 않았음).
   - 자료 내용은 따로 검사합니다. 문자열 넷이 24·56·96·160 에 있고 같아야 하며, 객체 `__data` 의 바이트가 원본 구간의 앞부분과 같아야 합니다. 원본 구간의 마지막 맞춤 바이트(223)는 이 객체가 내지 않을 수 있으므로 "덮지 않음" 으로 따로 적습니다.
   - 관문에 걸려도 컴파일되면 L1 진단을 적습니다. 객체 판정과 절 목록, 그리고 절마다의 결과(텍스트 함수별 다른 바이트, 자료 절의 다른 바이트·재배치 결과)입니다.
4. **되풀이**: 맞지 않으면 함수마다 다른 낱말을 풀어 맞대고 고쳐 다음 pNN 으로 돌립니다(최대 8). 반복마다 `scratch/p958/iter.tsv` 에 SHA·결과·고친 점을 적습니다.
5. **기록** `09_validation/reconstruction/m4-sparc-mdg-958-20261127.json`(마지막 반복), **독립 검증** `scratch/p958/verify958.py`. 앞 검증기는 D246 대로 verify957 본문만 돌립니다. 예측: 10_tools git status 를 보는 `tools` 만 OK → FAIL(새 도구 둘), `FAILURES 11 / 12`.

### 958.3 하지 않는 것
- 07 변경, 받아들임, 다른 단위, 커밋.

### 958.4 교차검토(codex, 코딩 전, 2026-11-27; gpt-6.1-sol, 읽기 전용) 판정
codex 의 주장을 python 으로 다시 셈하거나 풀이·머리 파일을 열었습니다. 내 오류부터 적습니다.

내 오류: (1) 자료 끝을 "224" 로 적었는데, 문자열은 223 에서 끝나고 224 번째는 다음 객체 앞의 맞춤 바이트입니다. 후보 객체는 223 B 를 낼 것으로 봅니다. (2) 명령을 "`-c` 소스만 바꿈" 으로 적어 `-M` 줄의 경로를 빠뜨렸습니다. (3) 부호 있는·없는 셈의 갈래와, 자료 내용을 따로 검사하는 것을 적지 않았습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | `_startup_early` 11 단계가 맞음; 하한·상한은 부호 있는 비교, `bufpages` 상한은 부호 없음, `nmfsbuf` 는 부호 있는 나눗셈, `v` 는 초기화 없음 | `_dis_early.out` 3–107 행(내가 풀이에서 읽은 차례와 맞댐: `bg`·`ble,a`·`bgu,a`·`srl 31; add; sra 1`) | ✅ 채택: 958.1 |
| 2 | `_startup`: `kmpopup` 인수 다섯, `firstaddr` 덮음, 셈의 부호 갈래, 꼬리 차례 | `_dis_startup.out` 1–262 행(`srl`·`.urem` 대 `sra`·`.rem`, `debug_init_done` 은 지연 슬롯) | ✅ 채택: 958.1 |
| 3 | 문자열 끝 223, 224 는 맞춤 바이트; §955 `__data` 183 B 는 둥글리지 않음 | 내 python 셈(24/49, 56/94, 96/153, 160/223); §955 기록의 `sections`(`__data` 183) | ✅ 채택(내 오류 1): 958.1·958.2 의 3 |
| 4 | `-M` 은 바뀐 컴파일 줄에서 만들 것 | `m3_sparc_wide.dep_line`(앞서 열람: `-c SRC -o OUT` → `-M SRC`) | ✅ 채택(내 오류 2): 958.2 의 2 |
| 5 | 머리: 공통 `mach/vm_param.h`, `vm/vm_kern.h`; `kmpopup`·`mach_title`·`virtual_avail`·`iom` 은 머리에 없음 | 내 grep(`vm_param.h` 118·119·127 줄, `vm_kern.h` 파일; 넷은 찾지 못함) | ✅ 채택: 958.2 의 2 |
| 6 | 관문 인수 꼴과 COMMON 허용(원본 이름이면) | `m4_sparc_mdb.py` 63–90 줄(앞서 열람), §956 의 `LOCAL` 꼴 | ✅ 채택 |
| 7 | 자료 내용(문자열·바이트) 검사와 절마다의 L1 결과를 따로 적을 것 | `m4_sparc_mdf.string_ok` 의 선례(내가 쓴 글), L1 은 낸 바이트만 맞댐 | ✅ 채택(내 오류 3): 958.2 의 3 |
| 8 | 앞 검증기 `FAILURES 11 / 12`(`tools` 만) | `verify957_body.py` 의 `tools` 검사(10_tools 정확 목록, §957 에서 내가 쓴 글) | ✅ 채택 |

### 958.5 결과(2026-11-27; 기록 `09_validation/reconstruction/m4-sparc-mdg-958-20261127.json`, SHA 158c6825; `verify958` ALL OK 9 / 9)
내 오류(먼저): 계획 단계의 오류는 958.4 에 적었습니다. 코딩 중에는 도구 글에 `if False` 꼴의 엉터리 식을 한 번 썼다가, 파일을 쓰기 전에 바꾸고 남지 않았음을 단정했습니다. 셈에 쓰지 않는 셸 `wc -l` 을 한 번 썼습니다(출력 버림).
- **p01 이 첫 시도에 지지**(run `m4p958-sparc-p01`, 2 명령 모두 0, 게시, 지문 앞 = 뒤 = §957 뒤): §949 관문 모두 참, `l1_sparc` OBJECT_MATCH, `_startup_early`·`_startup` 모두 `MATCH` 0 B 입니다.
- **자료**: 후보 `__data` 는 예측대로 223 B 입니다. 원본 구간 [0xf011c058, 0xf011c138) 의 앞 223 B 와 같고, 문자열 넷이 24·56·96·160 에 있습니다. 원본의 224 번째 바이트는 다음 객체 앞의 맞춤 0 으로, 이 객체가 내지 않습니다(따로 적음).
- **후보 글** `scratch/p958/iter/p01/unix_startup.c`(SHA `dfb6cea4`, 164 줄)는 다음 둘로 이루어집니다. 07 x86 `unix_startup.c` 의 머리·들여오기·`startup` 몸(그대로 둔 부분은 단정으로 확인)에 원본의 더하기·바꾸기를 `plan 958` 로 표시한 것, 그리고 원본 바이트에서 새로 쓴 `startup_early` 입니다.
- **독립 검증** `scratch/p958/verify958.py`(SHA `9a807a0b`) ALL OK 9 / 9. 앞 검증기(D246)는 verify957 본문이 예측대로 `tools` 만 FAIL 로 바뀌어 `FAILURES 11 / 12`.
- **한계**: 탐침 자리 `src/machdep/sparc/unix_startup.c`(받아들일 때의 자리 후보)에서 컴파일했습니다. 07 은 바뀌지 않았고 SPARC M4 장부는 341 그대로입니다.
- **다음**: 사용자 결정 D273 으로 여쭙니다.

## 959. M4-SPARC-29 — D273 반영: `unix_startup` 을 SPARC 덮어쓰기 새 파일 `machdep/sparc/unix_startup.c` 로, 247 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-03; 실기는 컴파일만, 07 본 트리 불변)

### 959.1 사실(python; `scratch/p959/_facts.out`)
- **받아들일 글**: §958 p01 `scratch/p958/iter/p01/unix_startup.c`(dfb6cea4, 164 줄). 탐침 자리 `src/machdep/sparc/unix_startup.c` 에서 OBJECT_MATCH 였습니다(기록 158c6825, 탐침 객체 e4ec9ea4). 받아들일 자리는 탐침과 같은 경로이며 `07_kernel/v183.34/sparc/src/machdep/sparc/unix_startup.c` 에는 아직 파일이 없습니다.
- **출처**: 07 x86 `unix_startup.c` 의 PROVENANCE 행은 `authored`(D024, x86 바이트에서 쓴 프로젝트 글)입니다. 후보는 그 글의 머리·들여오기·`startup` 몸과, 원본 SPARC 바이트에서 새로 쓴 `startup_early`·더한 줄로 이루어집니다. 고지가 붙은 외부 글은 들어 있지 않습니다.
- **Git**: HEAD `bf2959e6e`(§944–§958 커밋, push 안 함). 작업 트리는 `reboot.h` 만 추적하지 않습니다.
- **`stage_sparc.py`** 3747 줄(`SPARC_C` 56, 마지막 계획 957), 시험 파일 3530 줄(시험 78). 바뀔 옛 줄은 다섯입니다.

  | 줄 | 내용 |
  |---|---|
  | 302 | `SPARC_C` 마지막 `'src/machdep/sparc/miniMonMachdep.c': 957}` |
  | 2334 | `ts` |
  | 2335 | `pre` |
  | 3542 | 관문 사슬 끝 `(953, STAGE_953)` |
  | 3730 | 허용 계획 |

- **기준**: run `m3p957-cc`(492/247, 마지막 `V957__S4_015__miniMonMachdep.o`, 2d0af7b2), 스테이지 `m3p957-stage`(899, 73/17, 사전 검사 12, 77051edf), 관문 68. 문서는 PROVENANCE 1354, MODIFICATIONS 889, README 61 항목(46 행 끝 `` `--plan 957` 부터 스테이징됩니다. ``; 앞 반영 검사들이 한 번으로 세는 토큰 21 개가 모두 한 번)입니다. M4 장부는 341 입니다. run ID `m3p959-cc` 는 비어 있습니다.
- **앞 검증기 기준점**(D246): `verify958` 본문 `scratch/p959/verify958-body-pre959.out`(58198933). 이미 `FAILURES 7 / 8` 이며 `07, tools, documents` 한 줄이 FAIL 입니다. 앞 커밋으로 07·10_tools 의 git status 가 바뀌었기 때문입니다(그 검사는 커밋 전 상태 목록을 봄).

### 959.2 방법(§957 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_usadopt.py`)
1. **07 기록**(`scratch/p959/write959.py`; 단정을 모두 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 = p01 바이트 그대로.
   - PROVENANCE 한 행(7 칸): `authored`, D024 와 x86 07 파일 경유, D237·D272·D273, 파일 SHA, 기록 둘(§958 `m4-sparc-mdg-958-20261127.json`·§959 `m4-sparc-us-adopt-20261203.json`).
   - MODIFICATIONS 한 행(새 선택자 한 번).
   - README 46 행 끝 한 문장(새 경로·`--plan 959` 한 번; 토큰 21 개는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯):
   - 머리 설명 §959 문단을 더합니다.
   - `SPARC_C` 에 `'src/machdep/sparc/unix_startup.c': 959` 를 더합니다.
   - 상수 `STAGE_957`·`STAGE_957_SHA`·`US959 = {경로: SHA}` 를 더합니다.
   - `precheck_959` 를 더합니다(`precheck_957` 의 더하기 꼴: 새 경로가 바탕에 없음, 경로 = 바탕 ∪ 하나, 옛 해시 그대로, 바이트 SHA = 고정 = 목록, 출처 = 덮어쓰기).
   - 사슬은 `ts`·`pre`(맨 앞), 관문 `(957, STAGE_957)`(69, 새 `sparc957`), 허용 계획 959 를 고칩니다.
   - 시험 `test_precheck_959`(78 → 79)를 더합니다. 옛 시험의 `v <= 957` 셈(56)은 그대로 둡니다. 파일 하나이므로 사전 검사 항목은 셋(더함·고정 SHA·출처)입니다(§957 의 열둘을 옮기지 않음).
3. **스테이지** `m3p959-stage` 예측 900·`replaced` 73·`added` 18, **관문** 69(셈은 만든 뒤 python 으로 확인).
4. **명령** `m3p959-cc`: `m3p957-cc` 줄(`V957__` → `V959__`) 다음에 §958 p01 의 두 줄입니다. 소스 경로는 이미 `src/src/machdep/sparc/unix_startup.c` 이므로 `-M` 줄은 그대로 두고, 컴파일 줄은 출력만 `V959__S4_016__unix_startup.o` 로 바꿉니다(단정: `-M` 낱말 차이 0, 컴파일 낱말 차이는 출력 하나). RUN 494·EXPECT 248 입니다.
   - 새 도구는 §957 도구의 가정을 바꿉니다: 바탕 run 957·`BASE_N` (492, 247)·바탕 마지막 `V957__S4_015__miniMonMachdep.o`, 단위 하나, 탐침 접두 `P958p01__`, 탐침 정보는 `m4_sparc_mdg` 의 `commands('01')`·`FUNCS`·`DATA`·`LOCAL`·`data_check`, §958 기록은 `summary.supported`(참·거짓)와 `summary.p01.object`, 사전 검사 셋, 관문 `sparc957`, 종류 `authored`.
5. **실기** `scratch/p959/run959.sh`(§957 꼴; 바꿀 자리 수는 줄마다 찍어 셈).
6. **반영 비교**(두 번 같음):
   - 247 객체가 `m3p957-cc` 와 파일째 같고, 명령 0–491 의 상태·로그가 같아야 합니다.
   - `unix_startup` 은 §949 판정(§958 의 `DATA`·`LOCAL`)과 자료 내용 검사(`m4_sparc_mdg.data_check`)로 supported 여야 합니다.
   - 코드가 §958 p01 탐침 객체와 같아야 합니다(`m4_sparc_ckd.obj_view(...)[0]`). 소스 경로가 같으므로 차례대로 맞댄 stab 과 파일째 같음도 예측하지만, 판정 조건은 D273 대로 코드 같음입니다.
   - `-M`·컴파일 로그가 §958 과 바이트째 같아야 하고(경로가 같으므로 낱말 바꾸기 없음), stderr 는 빈 것이어야 합니다. `data_check` 는 문자열과 원본 앞부분 같음을 요구하고, 덮지 않은 맞춤 바이트는 따로 적습니다(223 B).
   - 07 파일 = p01 이어야 합니다.
   - M4 장부 341 → 343 입니다(이름 2).
   - 문서·스테이지·관문·D272·D273 행을 봅니다.
   - 기록 `09_validation/reconstruction/m4-sparc-us-adopt-20261203.json`.
7. **시험** `test_m4_sparc_usadopt.py`.
   - **회귀** 94 + §957 반영 비교 = 95. 도구 칸 차이는 `stage_sparc.py` 만이어야 합니다. `scratch/p957/regress.py` 에서는 일 하나와 95 단정을 94 단정 뒤에 더하고, 경로 셋(출력 `scratch/p959/re%d.json`, 기준 `scratch/p957/re%d.json`, `p930` 의 `scratch/p957/re925.json`)과 머리 설명을 바꿉니다.
   - **독립 검증** `scratch/p959/verify959.py`. git status 기대 목록은 커밋 뒤 상태(`reboot.h` 만 추적 안 함 + 이 절의 변경)로 새로 만듭니다. verify957 의 "stab 하나만 다름"·"파일째 다름" 조건은 옮기지 않습니다(이번은 경로가 같음).
   - **앞 검증기**(D246): verify958 본문만 돌립니다. 예측: 기준점과 바이트째 같음(`FAILURES 7 / 8`). `07, tools, documents` 는 이미 FAIL 이고 이 절의 07·10_tools 변경도 같은 검사에 걸릴 뿐입니다. 다른 검사는 얼린 탐침 run·객체·07 x86 파일·옛 기록·계획 접두를 봅니다.

### 959.3 하지 않는 것
- 07 본 트리 변경, 다른 단위, x86·m68k 컴파일, 링크, 커밋·push.

### 959.4 교차검토(codex, 코딩 전, 2026-12-03; gpt-6.1-sol, 읽기 전용) 판정
codex 의 주장을 열어 확인했습니다. 내 오류부터 적습니다.

내 오류: (1) 회귀 스크립트에서 바꿀 곳을 경로 셋만 적어, 일 하나와 95 단정을 더하는 것을 빠뜨렸습니다. (2) §957 도구에서 바꿔야 할 가정(탐침 기록의 구조, 사전 검사 수, 탐침 정보의 출처)을 적지 않았습니다. (3) 검증기의 git status 기대 목록을 커밋 뒤 상태로 새로 만들어야 한다는 것을 적지 않았습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 옛 줄 다섯이 전부; 900·73·18·관문 69 | `_facts.out` 의 옛 줄 다섯; python 셈 899 + 1, 17 + 1, 68 + 1(실제 셈은 만든 뒤) | ✅ 채택 |
| 2 | 파일 하나면 사전 검사 셋 | `precheck_957` 의 `pre` 꼴(파일마다 더함·고정 SHA·출처의 세 항목) | ✅ 채택: 959.2 의 2 |
| 3 | `-M` 줄 그대로, 컴파일 줄은 출력만; 494/248 | `m4p958-sparc-p01.cmd` 의 두 줄이 이미 `src/src/machdep/sparc/unix_startup.c`(§958 에서 내가 만든 줄) | ✅ 채택: 959.2 의 4 |
| 4 | 새 도구가 바꿀 가정(§958 기록의 `summary.supported` 참·거짓, `summary.p01.object`, `m4_sparc_mdg` 의 단위 값) | python: §958 기록 `supported` = True(bool), `p01.object` 있음 | ✅ 채택(내 오류 2): 959.2 의 4 |
| 5 | 로그는 바이트째 같아야 함(낱말 바꾸기 불필요); `data_check` 와 223 B | §958 의 `data`(223 B, 덮지 않은 1 B 0) | ✅ 채택: 959.2 의 6 |
| 6 | PROVENANCE `authored` 맞음 | x86 07 행(`authored`, D024/D027, 구조 참고만), 후보 머리 주석 | ✅ 채택 |
| 7 | README 토큰 21 개 각 한 번; 회귀는 일 하나와 단정도 더함 | 내 python 셈(21 × 1); `scratch/p957/regress.py`(§957 에서 내가 만든 글) | ✅ 채택(내 오류 1): 959.2 의 7 |
| 8 | 앞 검증기 출력은 기준점과 바이트째 같을 것 | verify958 본문의 검사 아홉 가운데 여덟이 얼린 run·객체·07 x86 파일·옛 기록·계획 접두를 봄(§958 에서 내가 쓴 글); `07, tools, documents` 는 이미 FAIL | ✅ 채택 |
| 9 | verify957 의 박힌 목록·"stab 하나만 다름" 을 옮기지 말 것 | python: verify957 에 커밋 전 `?? …midasm.s` 목록이 있음 | ✅ 채택(내 오류 3): 959.2 의 7 |

### 959.5 결과(2026-12-03; 기록 `09_validation/reconstruction/m4-sparc-us-adopt-20261203.json`, SHA a9923217; `verify959` ALL OK 13 / 13)
내 오류(먼저): 계획 단계의 오류는 959.4 에 적었습니다. 코딩 중에는 실행 스크립트의 바꿀 자리 수를 두 번 짐작으로 적었습니다(처음 11 을 새 머리 줄까지 든 글과 맞댐, 다음 13). 둘 다 쓰기 앞의 단정에서 걸려 파일은 쓰이지 않았고, 줄마다 python 으로 세어 본문 11 자리를 확인한 뒤 썼습니다. MODIFICATIONS 문구에서 `configure`·`spl0` 을 빠뜨린 것은 x86 글과의 차이를 다시 본 뒤 쓰기 전에 고쳤습니다.
- **07**: SPARC 덮어쓰기 새 파일 `07_kernel/v183.34/sparc/src/machdep/sparc/unix_startup.c` = §958 p01 그대로(dfb6cea4). PROVENANCE 1354 → 1355(`authored`, x86 07 파일 경유, 기록 §958·§959), MODIFICATIONS 889 → 890, README 46 행 끝 한 문장.
- **`stage_sparc.py`** 3747 → 3771 줄(더함 24, 바뀐 옛 줄 다섯: 302·2334·2335·3542·3730), `SPARC_C` 57, `precheck_959`(`precheck_957` 의 더하기 꼴, 항목 셋). 시험 79 OK.
- **스테이지** `m3p959-stage`(900, `replaced` 73·`added` 18, 사전 검사 3/3), **관문** 69(새 `sparc957`, 모두 참).
- **run** `m3p959-cc`(RUN 494·EXPECT 248): 상태 모두 0, 지문 앞 = 뒤 = §958 p01 뒤. 우리 PC 재부팅 뒤 gnfsd 가 꺼져 있어(실기 `CWD /ndrv failed`) 사용자가 띄운 뒤 돌렸습니다.
- **반영 비교**(새 도구 `m4_sparc_usadopt.py`, 시험 3 OK; 두 번 같음): 받아들임 열쇠 열하나 모두 참.
  - 247 객체가 `m3p957-cc` 와 파일째 같고 명령 0–491 의 로그와 상태도 같습니다.
  - `unix_startup` 은 §949 판정으로 supported, 자료 내용 검사도 참(223 B, 문자열 넷, 원본 앞부분, 덮지 않은 맞춤 0 1 B)이고, 코드가 §958 p01 탐침 객체와 같습니다.
  - 예측대로 stab 806 개가 차례대로 같고 객체가 탐침과 파일째 같습니다(D273 에 따라 판정 조건이 아니라 적어 둠). `-M` 출력과 컴파일 stdout 은 탐침과 바이트째 같고 stderr 는 빈 것입니다.
  - **SPARC M4 장부 341 → 343**(`_startup_early`, `_startup`).
- **회귀** 95 건 모두 OK(도구 칸 차이는 `stage_sparc.py` 만 47 건, 없음 48 건; plan 925·929 예외는 예측대로). **독립 검증** `scratch/p959/verify959.py`(SHA `30f8ed90`) ALL OK 13 / 13. 앞 검증기(D246)는 verify958 본문 출력이 기준점과 바이트째 같음(`FAILURES 7 / 8`, 이미 FAIL 이던 `07, tools, documents` 그대로).
- **한계**: SPARC 컴파일만입니다(링크·부팅 없음). §955 의 적격 다섯이 모두 받아들여졌습니다. §954 의 남은 M4-c 는 이름 없는 항목에만 막힌 `ev.c`·m68k `kdp_machdep`, M4-c3 조각(`ev_lock`·`zs`), 큰 파일(`pmap`·`FBConsole`·`trap`·`machdep`), 키 없는 행입니다.
- **다음**: 사용자 결정 D274 로 여쭙니다.

## 960. M4-SPARC-30 — D274: M4-c3 의 작은 어셈블리 조각 둘(`ev_lock` 60 B, `zs` 조각 160 B)을 원본 바이트에서 생성한 어셈블리로 바이트 탐침(코딩 전 계획, 2026-12-03; 07 변경 없음, 실기는 컴파일만)

### 960.1 사실(python; `scratch/p960/_facts.out`, 풀이 `scratch/p960/_dis.out`, 기록 대조 `_facts1.out`·`_facts2.out`)
- **조각**(§944 기록 `units` 의 `M4-c3 ev_lock`·`M4-c3 zs candidate`, §954 기록 `pieces` 와 같음):

  | 단위(탐침 파일) | 원본 범위 | B | 원본 이름(주소, 기호 범위 B) | 다음 기호 |
  |---|---|---|---|---|
  | `EventShmemLock` (`src/bsd/dev/sparc/EventShmemLock.s`) | [0xf00c2e30, 0xf00c2e6c) | 60 | `_ev_lock` 0xf00c2e30 24, `_ev_unlock` 0xf00c2e48 8, `_ev_try_lock` 0xf00c2e50 28 | `_lebufidentify` |
  | `zsasm` (`src/machdep/sparc/zsasm.s`) | [0xf00bb4d0, 0xf00bb570) | 160 | `_zsintr_hi` 0xf00bb4d0 112, `_setzssoft` 0xf00bb540 12, `_clrzssoft` 0xf00bb54c 12, `_zszread` 0xf00bb558 12, `_zszwrite` 0xf00bb564 12 | `_fbopen` |

  이름은 모두 외부(SECT, ext)입니다. 기호 범위의 합이 단위 크기와 같고, 다음 기호가 단위 끝에 있습니다.
- **바이트 풀이**: 둘 다 gcc 꼴이 아닌 손 어셈블리 꼴로 보입니다(해석이며 원래 출처의 증거는 아님). `_zsintr_hi` 만 `save` 를 쓰고, 나머지 일곱은 `save` 없는 잎 함수(`jmpl %o7+8` 로 돌아감)입니다.
  - `ev_lock` 셋은 `ldstub` 회전 잠금, 돌아가는 지연 칸의 `st %g0` 풀기, `ldstub` 한 번 시도(다투면 0, 얻으면 1)입니다. 바깥 참조가 없습니다.
  - `_zsintr_hi` 는 `save %sp,-96,%sp` 를 쓰고 `sethi`/`or` 쌍으로 `_zscurr`(0xf013f5f0)와 `_zsNcurr`(0xf013f5e0)를 부릅니다. 둘 다 원본 `__common` 의 기호입니다. 간접 호출 `jmpl %g1+%g0,%o7` 와 annul 이 붙은 `bne,a`(지연 칸 `sub` 는 분기할 때만 실행)도 있습니다. 두 `__common` 기호는 탐침 글에서 미정의 이름으로만 부르고 `.comm` 을 두지 않습니다.
  - `_setzssoft`·`_clrzssoft` 는 `sethi %hi(0x400000),%o0` 상수와 `ba _set_intreg`(0xf0096f04, §946 `midasm.s` 안)입니다.
  - `_zszread`·`_zszwrite` 는 `stb`/`ldub` 잎 함수입니다.
- **07 과 참고 글**:
  - 07 에서 `ev_lock` 을 정의하는 것은 x86 `nextdev_private/bsd/dev/i386/EventShmemLock.h` 의 `LEAF` 매크로뿐입니다(i386 글이라 SPARC 에는 맞지 않음).
  - `zs` 조각은 07 에 정의가 없습니다(§954: 키 없는 M4_C 영역).
  - 같은 이름의 파일은 07 x86 `src/bsd/dev/i386/EventShmemLock.s` 와 Darwin 0.1 `bsd/dev/{i386,ppc}/EventShmemLock.s` 입니다. 이 절은 그 글을 쓰지 않고(D237) 파일 이름 꼴만 따릅니다.
- **스테이지와 줄**:
  - `m3p959-stage`(f92f8460)에는 두 탐침 경로가 없습니다(`src/bsd/dev/sparc/` 6 파일, `src/machdep/sparc/` 14 파일).
  - 어셈블리 줄은 앞 반영(`sparclib.s`·`locore.s`·`midasm.s`)과 같은 규칙입니다. `m3p959-cc` 의 kernel libc 줄(`strchr.c`, 40 낱말, `-M` 줄 있음)에서 소스와 출력 낱말만 바꿉니다.
- **앞 검증기 기준점**(D246): `verify959` 본문 `scratch/p960/verify959-body-pre960.out`(bc2ea0e9, ALL OK 12 / 12).

### 960.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_c3.py`, 시험 `test_m4_sparc_c3.py`; 앞 도구는 쓰기만)
1. **생성**(`gen`): §945 생성기의 순수 규칙을 그대로 부릅니다(`m4_sparc_midasm.decode`·`uses_of`·`m4_sparc_locore.name_at`, `m4_sparc_fronttail` 의 `label`·`simm13`·`ALU`·`MEM`). 범위만 인자로 받는 작은 생성기를 새 도구에 둡니다(§945 의 모듈 전역 `A`·`B`·문자열·0 낱말에 묶인 `plan_refs`·`generate` 는 쓰지 않음; 두 조각에는 문자열·0 낱말이 없음을 단정).
   - 범위 밖 목표는 원본 기호 이름으로, 범위 안 분기 목표는 `L<주소>` 이름표로 씁니다.
   - 커널 주소 `sethi` 의 즉시값 사용은 `%hi`/`%lo` 쌍, 사용이 없는 `sethi` 는 상수로 씁니다.
   - 예상 재배치 자리 `{오프셋: 형}`(PAIR 를 뺀 주 항목)과 미정의 이름을 함께 냅니다. 예측: `EventShmemLock` 은 재배치·미정의 0, `zsasm` 은 HI22 0x04·0x2c·0x4c, LO10 0x08·0x30·0x50, WDISP22 0x74·0x80(주 항목 8 + PAIR 6), 미정의 `_zscurr`·`_zsNcurr`·`_set_intreg`. 범위 안 분기는 재배치가 없습니다(§945 객체: 범위 안 Bicc 159 곳 모두 없음, 바깥 9 곳은 WDISP22).
   - 생성된 글은 `scratch/p960/iter/p01/{EventShmemLock,zsasm}.s` 입니다. 머리 주석은 "원본 바이트에서 생성한 프로젝트 글, 원래 소스가 아님"을 적습니다.
   - 시험에는 부정 경우를 둡니다: 둘째 컴파일 실패, 재배치 빠짐·더함·형 다름, annul 비트·레지스터/즉시 비트가 바뀐 낱말, 범위 안에 문자열·0 낱말이 있다는 가정의 거부.
2. **탐침 스테이지** `08_build/runs/tools/m4p960-p01-stage` = `m3p959-stage`(목록 SHA 고정) + 두 파일. 단정: 옛 파일 모두 그대로, 더한 것 정확히 둘, 각 파일 = 생성 글.
3. **명령** `m4p960-sparc-p01`: 단위마다 `-M` 줄(`W.dep_line`)과 컴파일 줄입니다. 컴파일 줄은 `m3p959-cc` run.cmd 의 `strchr.c` 줄에서 `-c` 소스와 출력만 바꿉니다(단정: 낱말 차이 둘). 출력은 `P960p01__<단위>.o` 이고 RUN 4·EXPECT 2 입니다.
4. **실기** `scratch/p960/run960.sh`(§958 꼴): LOCK·gnfsd 확인, 지문 앞 = `08_build/artifacts/m3p959/tools-post.txt`, `kr_run` prepare/launch/wait/collect.
5. **판정**(`compare 01 OUT.json`, 두 번 같음): 단위마다 §945 의 관문·판정과 같은 꼴입니다.
   - 관문: MH_OBJECT·SPARC, 절은 `__text` 하나(크기 = 단위 크기, 맞춤 ≤ 2), 기호 = 원본 이름(외부, 오프셋) + 예상 미정의 이름, 재배치 자리 = 예상.
   - L1: `l1_sparc.compare` 로 `__text` 를 단위 시작 주소에 고정합니다. 함수가 원본 기호 자리와 같고(셋/다섯) 모두 MATCH(바이트 차이·참조 차이·확인 못 한 참조 0)이고 객체 판정이 OBJECT_MATCH 이면 supported 입니다.
   - 생성 글과 스테이지 파일이 같아야 하고(`generated_equal`), `.word` 지시어가 없어야 합니다.
   - 실행 무결성은 §945 `run_info` 를 그대로 옮기지 않습니다(그것은 `status[1]` 하나로만 컴파일 실패를 보고, `status_ok` 는 줄 꼴만 봄). 명령 넷의 종료 코드를 모두 보고, 단위마다 `-M`·컴파일 상태와 객체 게시를 따로 적습니다. 지문 뒤 = 앞.
   - supported 는 받아들임이 아닙니다.
6. **기록** `09_validation/reconstruction/m4-sparc-c3-960-20261203.json`, **독립 검증** `scratch/p960/verify960.py`(자체 Mach-O 읽기·자체 재배치 해석으로 두 객체를 원본에 맞댐, 생성 글의 자체 재생성 없이 원본 낱말과 객체 낱말을 맞댐).
   - 앞 검증기는 D246 대로 verify959 본문만 돌립니다. 예측: 기준점에서 `tools` 한 줄만 OK → FAIL 로 바뀌고 끝 줄이 `FAILURES 11 / 12` 입니다. 그 검사(verify959 의 16 번 절)는 10_tools git status 를 네 줄 목록과 정확히 맞대는데, 새 도구 둘이 추적되지 않은 파일로 더해지기 때문입니다. 나머지 검사는 07(바꾸지 않음), 얼린 스테이지·run·객체, 앞 기록(입력·도구 SHA 그대로), 계획 접두(덧붙이기만)와 DECISIONS 의 D272·D273 을 보므로 그대로입니다.
   - `stage_sparc.py` 를 바꾸지 않으므로 회귀는 돌리지 않습니다.

### 960.3 하지 않는 것
- 07 변경, 받아들임, 파일 이름·자리의 확정(받아들일 때 D-행으로), 다른 단위, x86·m68k 컴파일, 링크, 커밋.

### 960.4 교차검토(codex, 코딩 전, 2026-12-03; gpt-6.1-sol, 읽기 전용) 판정
codex 의 주장을 python 으로 다시 셈하거나 인용 줄을 열었습니다. 내 오류부터 적습니다.

내 오류: (1) 풀이 요약에서 두 조각 모두 `save` 없는 잎 함수라고 적었는데 `_zsintr_hi` 는 `save` 를 씁니다(`_dis.out` 의 0xf00bb4d0). (2) 실행 무결성을 §945 `run_info` 꼴이라고만 적어, 컴파일 실패를 `status[1]` 하나로만 보는 점을 빠뜨렸습니다. (3) 검증 중에 §945 객체의 범위 안 분기 재배치를 처음 셀 때 PAIR 항목의 주소 칸을 재배치 자리로 세어 "범위 안 168 가운데 10 곳" 으로 잘못 냈습니다. 원본 목표로 다시 보니 9 곳은 바깥 목표의 WDISP22, 1 곳은 PAIR 였습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 범위·이름·기호 범위·다음 기호가 원본과 맞음 | `_facts.out`(내 python: 24/8/28, 112/12×4, 합 60·160, 다음 기호 주소 = 끝) | ✅ 채택 |
| 2 | `_zsintr_hi` 는 `save` 와 간접 호출이 있어 잎이 아님; `bne,a` annul 유지 | `_dis.out` 0xf00bb4d0 `save %sp,-96,%sp`, 0xf00bb514 `jmpl %g1+%g0,%o7`, 0xf00bb4f4 `bne,a` | ✅ 채택(내 오류 1): 960.1 |
| 3 | `_zscurr`·`_zsNcurr` 는 링크된 원본의 `__common` 기호; 탐침은 미정의로만 부름 | `_facts.out`(`__common`); §945 관문은 미정의 이름을 `UNDF` 로 맞댐(`m4_sparc_midasm.py` 의 `gates`) | ✅ 채택: 960.1 |
| 4 | `decode`·`uses_of`·`writes`·`stops` 는 범위 전역이 없음; `data_words`·`plan_refs`·`generate`·`block_syms`·`ext_symbols`·`gates`·`judge`·`original_*`·`word_diffs` 는 전역에 묶임 | `m4_sparc_midasm.py` 40–372 줄 열람(이 절에서 읽음) | ✅ 채택: 960.2 의 1(새 도구에 범위 인자 생성기) |
| 5 | 재배치 예측: zsasm HI22 0x04·0x2c·0x4c, LO10 0x08·0x30·0x50, WDISP22 0x74·0x80, PAIR 6 은 따로 | python: 주소 − 0xf00bb4d0 = 0x4, 0x8, 0x2c, 0x30, 0x4c, 0x50, 0x74, 0x80 | ✅ 채택: 960.2 의 1 |
| 6 | 범위 안 분기에는 재배치가 없음(§945: 안 159·바깥 9) | python: §945 객체의 재배치 붙은 분기 자리를 원본 목표로 다시 봄 → 9 곳 OUTSIDE(WDISP22 외부), 1 곳은 PAIR 주소 칸 | ✅ 채택(내 오류 3) |
| 7 | 컴파일 줄은 `strchr.c` 줄에서 소스·출력만 다름(어셈블리 셋도 같음) | python: `m3p959-cc` 의 midasm 줄과 strchr 줄의 낱말 차이 = 37(소스)·39(출력) 둘 | ✅ 채택 |
| 8 | §945 `run_info` 는 `status[1]` 만 보고 `status_ok` 는 꼴만 봄 | `m4_sparc_midasm.py` 의 `failed = ... status[1][1] != '0'`, `m5_sparc_vmunix.py` 의 `status_ok`(줄 수·번호만) 열람 | ✅ 채택(내 오류 2): 960.2 의 5 |
| 9 | 부정 시험을 더할 것 | 행동만 바뀌는 권고(사실 주장 없음) | ✅ 채택: 960.2 의 1 |
| 10 | 앞 검증기는 `tools` 만 FAIL → `FAILURES 11 / 12` | verify959 의 16 번 절(10_tools git status 를 네 줄과 정확히 맞댐; 내가 쓴 글)과 다른 절이 보는 파일 목록 | ✅ 채택: 960.2 의 6 |
| 11 | 경로 둘에 머리 들여오기 문제 없음; i386 머리 들여오기를 옮기지 말 것 | `_facts.out`(두 경로 없음); 생성 글은 `#import` 가 없음(생성기가 쓰지 않음) | ✅ 채택 |

### 960.5 결과(2026-12-03; 기록 `09_validation/reconstruction/m4-sparc-c3-960-20261203.json`, SHA a52a449c; `verify960` ALL OK 10 / 10)
내 오류(먼저): 계획 단계의 오류는 960.4 에 적었습니다. 코딩 중에는 실행 스크립트의 `m4p958` 자리 수를 다시 짐작으로 9 로 적었습니다(실제 11). 쓰기 앞의 단정에서 걸려 파일은 쓰이지 않았고, 줄마다 python 으로 센 값으로 썼습니다. 검증기 초안의 두 군데(원본 기호 절 맞댐을 `or` 로 느슨하게 적은 것, 자기 시험의 annul 비트 자리 셈)는 돌리기 전에 고쳤습니다.
- **도구** 새 `10_tools/reconstruction/m4_sparc_c3.py`(e61c621c; §945 해독기 `decode`·`uses_of` 와 주소 짝 규칙을 범위 인자로 다시 씀, `unit_states` 로 명령 넷의 종료 코드와 객체 게시를 단위마다 맞댐)와 시험 `test_m4_sparc_c3.py`(cd96eae0) 6 OK(부정 경우: annul 비트, 레지스터 꼴 `or`, 둘째 컴파일 실패, 재배치 빠짐·더함·형 다름·겹침, 함수 수·판정).
- **생성 글** `scratch/p960/iter/p01/EventShmemLock.s`(29 줄, 122bf0d9; 재배치·미정의 0)와 `zsasm.s`(57 줄, bcbb0a18; 미정의 `_zscurr`·`_zsNcurr`·`_set_intreg`, 주소 짝 3, 재배치 자리 8). `.word` 없음.
- **스테이지** `m4p960-p01-stage`(902 = m3p959-stage 900 + 두 파일), **run** `m4p960-sparc-p01`(RUN 4·EXPECT 2): 상태 모두 0, 게시, stderr 모두 빈 것, 지문 앞 = 뒤 = §959 뒤.
- **비교**(두 번 같음): `EventShmemLock`(60 B, 함수 3)과 `zsasm`(160 B, 함수 5) 모두 **supported**. 관문 다섯 모두 참, 재배치 자리가 예측과 같음(빠짐·더함·형 다름 없음; zsasm 은 HI22 3·LO10 3·WDISP22 2 + PAIR 6), l1 OBJECT_MATCH, 함수마다 MATCH·바이트 차 0. 두 조각 220 B, 원본 기호 8.
- **독립 검증** `scratch/p960/verify960.py`(ca22d8bb) ALL OK 10 / 10: 원본 기호·생성 글 낱말 차례·스테이지와 명령(strchr 줄의 37·39 낱말만 다름)·run·객체(자체 재배치 풀이로 원본 자리에서 맞댐)·자기 시험·기록·07/도구/문서. 앞 검증기(D246)는 verify959 본문이 예측대로 `tools` 만 OK → FAIL, `FAILURES 11 / 12`.
- **한계**: SPARC 컴파일만, 탐침 자리만이며 07 은 바뀌지 않았고 받아들임이 아닙니다. 글은 원본 바이트에서 만든 재구성이며 원래 소스가 아닙니다. 두 파일 이름과 자리는 정해지지 않았고, 두 조각이 원래 객체 경계라는 증명도 아닙니다. M4 장부는 343 그대로입니다.
- **다음**: 사용자 결정 D275 로 여쭙니다.

## 961. M4-SPARC-31 — D275 반영: `EventShmemLock.s`·`zsasm.s` 를 SPARC 덮어쓰기 새 파일로, 248 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-12-03; 실기는 컴파일만, 07 본 트리 불변)

### 961.1 사실(python; `scratch/p961/_facts.out`)
- **받아들일 글**: §960 p01 생성 글 둘입니다.
  - `scratch/p960/iter/p01/EventShmemLock.s`(122bf0d9, 29 줄), 탐침 객체 `P960p01__EventShmemLock.o`(fc7e3d79, 308 B).
  - `scratch/p960/iter/p01/zsasm.s`(bcbb0a18, 57 줄), 탐침 객체 `P960p01__zsasm.o`(698e5d3a, 628 B).
  - 둘 다 탐침 자리 `src/bsd/dev/sparc/EventShmemLock.s`·`src/machdep/sparc/zsasm.s` 에서 supported(OBJECT_MATCH)였습니다(기록 a52a449c). 탐침 객체에는 stab 이 없습니다(기호는 정의 3 / 정의 5 + 미정의 3 뿐).
- **07 자리**: `07_kernel/v183.34/sparc/src/bsd/dev/sparc/EventShmemLock.s` 와 `.../src/machdep/sparc/zsasm.s` 는 없습니다. SPARC 덮어쓰기에는 `src/bsd/dev/` 디렉터리가 아직 없으므로(`src/bsd` 아래는 kern·net·netinet·nfs·rpc·sparc·ufs·vfs) `bsd/dev/sparc` 를 새로 만듭니다. `machdep/sparc/` 는 있습니다. common 덮어쓰기와 07 본 트리에 같은 경로는 없습니다.
- **출처**: 두 글은 `m4_sparc_c3.py` 가 원본 SPARC 바이트에서 만든 것이며 참고 글이 없습니다(§946 `midasm.s` 와 같은 종류). 07 x86 `src/bsd/dev/i386/EventShmemLock.s` 는 D030(Darwin 0.1 과 거의 같은 글)이지만 이 글은 그 글을 쓰지 않았고 파일 이름 꼴만 따릅니다. 따라서 D030 의 머리·고지 조건은 해당하지 않는다고 보며, PROVENANCE 에 그 사실(이름만 따름)을 적습니다.
- **Git**: HEAD `bf2959e6e`. §959·§960 은 커밋하지 않았습니다.
- **`stage_sparc.py`** 3771 줄(`SPARC_C` 57, 마지막 계획 959), 시험 파일 3602 줄(시험 79). 바뀔 옛 줄은 다섯입니다: 306(`SPARC_C` 끝 `unix_startup.c': 959}`), 2341(`ts`), 2342(`pre`), 3566(관문 사슬 끝 `(957, STAGE_957)`), 3754(허용 계획).
- **시험 파일의 옛 줄 둘(내 §959 오류)**: `test_precheck_959` 가 `allowed[-2:] == [957, 959]`(3541)와 `len(S.SPARC_C) == 57`(3545)을 단정합니다. 계획을 더하면 이 둘은 반드시 실패하므로, 뜻을 지키는 꼴(959 앞이 957, `v <= 959` 셈 57)로 고칩니다. 새 시험에는 이런 끝자리 단정을 쓰지 않습니다.
- **기준**: run `m3p959-cc`(494/248, 마지막 `V959__S4_016__unix_startup.o`), 스테이지 `m3p959-stage`(900, `replaced` 73·`added` 18, 사전 검사 3, f92f8460), 관문 69(마지막 `sparc957`). 문서는 PROVENANCE 1355, MODIFICATIONS 890, README 줄바꿈 60·`split('\n')` 61 항목(46 번째 항목 끝이 `` `--plan 959` 부터 스테이징됩니다. ``; §959 도구가 한 번으로 세는 토큰 21 + 2). M4 장부 343. run ID `m3p961-cc` 와 `08_build/artifacts/m3p961` 은 비어 있습니다.
- **앞 검증기 기준점**(D246): `verify960` 본문 `scratch/p961/verify960-body-pre961.out`(53994e3c), ALL OK 9 / 9.

### 961.2 방법(§959·§946 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_c3adopt.py`)
1. **07 기록**(`scratch/p961/write961.py`; 단정을 모두 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 둘 = p01 바이트 그대로(`bsd/dev/sparc` 디렉터리를 만듦).
   - PROVENANCE 두 행(7 칸, `authored`; §946 `midasm.s` 행 꼴: D024·참고 글 없음·SPARC 전용 새 파일, D237·D274·D275, 생성 도구와 그 SHA, 범위·기호, 파일 SHA, 기록 둘 §960·§961). `EventShmemLock.s` 행에는 이름만 07 x86·Darwin 0.1 파일 이름을 따른다는 것을 적습니다.
   - MODIFICATIONS 두 행.
   - README 46 번째 항목 끝에 한 문장(줄바꿈 없이 덧붙임, 줄바꿈 수 60 그대로; 새 경로 둘·`--plan 961` 각 한 번; 앞 토큰 23 개는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯):
   - 머리 설명 §961 문단, `SPARC_C` 두 항목(961), 상수 `STAGE_959`·`STAGE_959_SHA`(f92f8460b42f16320f5adb5ae2f32600c382c21d8274b2b5c24a7262d20535f7)·`C3961 = {경로: SHA}`.
   - `precheck_961`(`precheck_959` 꼴: 새 경로가 바탕에 없음, 경로 = 바탕 ∪ 둘, 옛 해시 그대로, 바이트 SHA = 고정 = 목록, 출처 = SPARC 덮어쓰기; 항목 2 × 3 = 6).
   - 사슬 `ts`·`pre`(맨 앞), 관문 `(959, STAGE_959)`(70, 새 `sparc959`), 허용 계획 961.
   - 시험 `test_precheck_961`(79 → 80; 한 바이트 바꿈은 파일마다 한 번만 나오는 이름 줄로). `test_precheck_959` 의 두 줄을 `[x for x in allowed if x <= 959][-2:] == [957, 959]` 와 `len([v for v in S.SPARC_C.values() if v <= 959]) == 57` 로 고칩니다.
3. **스테이지** `m3p961-stage` 예측 902·`replaced` 73·`added` 20, 사전 검사 6, **관문** 70(셈은 만든 뒤 python 으로 확인).
4. **명령** `m3p961-cc`: `m3p959-cc` 줄(`V959__` → `V961__`, 출력 낱말만) 다음에 §960 p01 네 줄(`-M` 은 그대로, 컴파일 줄은 출력만 `V961__S4_017__EventShmemLock.o`·`V961__S4_018__zsasm.o`). RUN 498·EXPECT 250.
5. **실기** `scratch/p961/run961.sh`(§959 꼴; 바꿀 자리 수는 줄마다 python 으로 셈).
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-c3-adopt-20261203.json`):
   - 248 객체가 `m3p959-cc` 와 파일째 같고 명령 0–493 의 상태·로그가 같습니다.
   - 새 객체 둘이 §960 탐침 객체와 파일째 같고(경로가 같고 stab 이 없으므로), `-M` 출력·컴파일 stdout 이 탐침과 바이트째 같고 stderr 는 빈 것이며, `m4_sparc_c3` 의 관문(생성기의 미정의 이름·재배치 자리)과 판정으로 supported 입니다.
   - 07 파일 = p01, PROVENANCE·MODIFICATIONS·README·D274/D275 행, 스테이지·관문.
   - M4 장부 343 → 351(이름 8).
   - 새 도구는 §959 도구의 가정을 바꿉니다: §960 기록은 `summary.units[단위]`·`summary.supported`(목록) 꼴이며, 탐침 기록·생성 글·탐침 객체의 SHA 를 모두 고정합니다. 바탕은 run 959·`BASE_N` (494, 248)·마지막 `V959__S4_016__unix_startup.o`, 단위 둘, 탐침 접두 `P960p01__`, 사전 검사 여섯, 관문 `sparc959`.
7. **시험** `test_m4_sparc_c3adopt.py`. **회귀** 95 + §959 반영 비교 = 96(`scratch/p959/regress.py` 에 일 하나와 96 단정을 더하고 경로를 `scratch/p961/re%d.json`·기준 `scratch/p959/re%d.json`·`p930` 은 `scratch/p959/re925.json` 으로; 새 일의 기준은 기록). 도구 칸 차이는 `stage_sparc.py` 만이어야 합니다. plan 925 예외는 그대로이며, 문서 넷(DECISIONS·MODIFICATIONS·PROVENANCE·README)이 §959 기준과 모두 달라야 예측대로입니다(07 기록을 쓴 뒤 돌림). 회귀 스크립트는 끝에서 `ALL True 96` 이 아니면 0 이 아닌 종료 코드로 끝나게 합니다.
8. **독립 검증** `scratch/p961/verify961.py`(앞 머리는 verify960 앞부분 글). **앞 검증기**(D246): verify960 본문. 예측: `07, tools, documents` 만 OK → FAIL, `FAILURES 8 / 9`.

### 961.3 하지 않는 것
- 07 본 트리 변경, 다른 단위, x86·m68k 컴파일, 링크, 커밋·push.

### 961.4 교차검토(codex, 코딩 전, 2026-12-03; gpt-6.1-sol, 읽기 전용) 판정
codex 의 주장을 파일을 열거나 python·명령으로 다시 확인했습니다. 내 오류부터 적습니다.

내 오류: (1) §959 에서 `test_precheck_959` 에 끝자리 단정(`allowed[-2:]`, `len(S.SPARC_C)`)을 써서 다음 계획을 더하면 반드시 실패하게 했습니다(961.1 에 적음, 고침). (2) 초안에서 README 를 "61 줄" 이라 적었으나 줄바꿈은 60 이고 61 은 `split('\n')` 항목 수입니다. (3) 초안의 회귀 단계에 성공 판정을 종료 코드로 묶는 것을 적지 않았습니다(§959 `regress.py` 는 `ALL` 을 찍기만 함).

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 바뀔 옛 줄 306·2341·2342·3566·3754 다섯으로 충분; `OVLFROM` 불필요; `overlay_kind` 가 941 이상 `.s` 를 받음 | `grep -n` 출력(306·2341·2342·3566·3754), `overlay_kind` 2276–2295 열람(`SPARC_C[rel] >= 941 and rel.endswith('.s')`) | ✅ 채택 |
| 2 | 새 디렉터리는 문제없음: `overlay_files` 는 재귀, `cmd_stage` 는 `os.makedirs(..., exist_ok=True)` | `stage_sparc.py` 2300–2335 열람 | ✅ 채택 |
| 3 | `STAGE_959_SHA` 전체 값 f92f8460b42f…35f7 | `sha256sum 08_build/runs/tools/m3p959-stage.manifest.json` | ✅ 채택: 961.2 의 2 |
| 4 | 시험 3541·3545 가 실패하고 다른 옛 단정은 없음; 2539 `OVLFROM` 단정은 그대로 참 | `grep -n "allowed\[\|len(S.SPARC_C)\|v <= 95"` 출력(3335·3407·3474 는 문턱 셈, 3541·3545 만 끝자리), 2539 줄 열람 | ✅ 채택(내 오류 1) |
| 5 | 앞 반영 도구의 README 검사는 46 번째 항목 앞부분 유지·자기 토큰 셈만 봄 | `m4_sparc_usadopt.py` 101–107, `m4_sparc_maadopt.py` 95–104 열람; `grep` 에서 46 행 전체 같음 단정 0 건 | ✅ 채택 |
| 6 | plan 925 예외는 문서 넷이 §959 기준과 모두 달라야 함; DECISIONS 는 이미 다름 | `regress.py` 38 줄 `DOC4`, 72–76 줄 `as_predicted`; python: `scratch/p959/re925.json` 의 입력 SHA 와 지금 파일 → PROVENANCE·MODIFICATIONS·README 같음, DECISIONS 다름 | ✅ 채택: 961.2 의 7(07 기록 뒤 회귀) |
| 7 | 명령: 새 줄 494–497, 컴파일 줄은 낱말 39 만 다름; RUN 498·EXPECT 250 | `m4p960-sparc-p01.cmd` 와 `m4_sparc_c3.compile_line`(§960 시험이 37·39 차이를 단정); 수는 python(494 + 4, 248 + 2). 도구 시험에서 다시 단정 | ✅ 채택 |
| 8 | `-M` 출력은 출력 이름과 무관(기본 이름 `EventShmemLock.o:`·`zsasm.o:`) | `m4p960-sparc-p01/out/_log/00.out`·`02.out` 내용 | ✅ 채택 |
| 9 | 탐침 객체에 stab 없음(정의 3 / 정의 5 + 미정의 3) | python `macho_obj.parse` 기호 목록(이 절에서 찍음) | ✅ 채택 |
| 10 | verify960 본문 예측 `FAILURES 8 / 9`(`07, tools, documents` 만) | `verify960_tail.py` 의 각 검사 입력을 직접 읽음: 기록 도구 목록에 `stage_sparc.py` 없음, 07·10_tools git status 를 정확히 맞댐 | ✅ 채택 |
| 11 | README 는 줄바꿈 60, 분할 61 | `wc -l` 60, python `split('\n')` 61 | ✅ 채택(내 오류 2): 961.1·961.2 의 1 |
| 12 | 회귀 성공을 종료 코드로 묶을 것 | `scratch/p959/regress.py` 끝 줄 `print('ALL', all(res), len(res))` | ✅ 채택(내 오류 3): 961.2 의 7 |
| 13 | §960 기록 꼴(`summary.units`, `supported` 목록)에 맞춰 새 도구 가정을 적을 것 | §960 기록과 `m4_sparc_c3.cmd_compare` 는 내가 쓴 것으로 이 꼴임(기록 a52a449c) | ✅ 채택: 961.2 의 6 |
| 14 | codex 의 메모리 모의 결과(옛 비교 셋 accepted, 옛 manifest 56 개 불변) | 모의 자체는 내가 돌리지 않았으므로 증거로 쓰지 않음; 실제 회귀 96 건과 관문으로 확인 | ⏭️ 증거 아님(실측으로 대체) |

### 961.5 결과(2026-12-03; 기록 `09_validation/reconstruction/m4-sparc-c3-adopt-20261203.json`, SHA 9123648b; `verify961` ALL OK 14 / 14)
내 오류(먼저): 계획 단계의 오류는 961.4 에 적었습니다. 코딩 중에는 둘입니다. (1) 반영 도구 시험의 자료 두 군데를 잘못 만들었습니다(잘못된 탐침 소스를 EventShmemLock 줄에 적용해 아무것도 바뀌지 않음, README 가짜 자료에 `--plan 959` 를 두 번 넣음). 도구가 아니라 시험 자료를 고쳤습니다. (2) 실행 스크립트의 `scratch/p959/` 자리 수를 1 로 단정했으나 2 였습니다(쓰기 앞 단정에서 걸림; 줄마다 센 값으로 씀).
- **07**: SPARC 덮어쓰기 새 파일 `07_kernel/v183.34/sparc/src/bsd/dev/sparc/EventShmemLock.s`(새 디렉터리 `bsd/dev/sparc`; 122bf0d9)와 `.../src/machdep/sparc/zsasm.s`(bcbb0a18) = §960 p01 그대로. PROVENANCE 1355 → 1357(`authored`, 생성 도구 SHA, 기록 §960·§961; EventShmemLock 은 07 x86·Darwin 0.1 의 파일 이름만 따름), MODIFICATIONS 890 → 892, README 46 번째 항목 끝 한 문장(줄바꿈 60 그대로).
- **`stage_sparc.py`** 3771 → 3797 줄(바뀐 옛 줄 다섯: 306·2341·2342·3566·3754), `SPARC_C` 59, `precheck_961`(항목 여섯). 시험 79 → 80 OK(`test_precheck_959` 의 끝자리 단정 두 줄을 문턱 꼴로 고침).
- **스테이지** `m3p961-stage`(902, `replaced` 73·`added` 20, 사전 검사 6/6, manifest c3eebf3b), **관문** 70(새 `sparc959`, 모두 참).
- **run** `m3p961-cc`(RUN 498·EXPECT 250): 상태 모두 0, 지문 앞 = 뒤 = §960 p01 뒤.
- **반영 비교**(새 도구 `m4_sparc_c3adopt.py` 50b9987c, 시험 4 OK; 두 번 같음): 받아들임 열쇠 열 모두 참.
  - 248 객체가 `m3p959-cc` 와 파일째 같고 명령 0–493 의 상태·로그도 같습니다.
  - `V961__S4_017__EventShmemLock.o`·`V961__S4_018__zsasm.o` 가 §960 탐침 객체와 파일째 같고, `-M`·컴파일 로그가 탐침과 바이트째 같으며 stderr 는 빈 것입니다. §960 관문·판정으로 supported(OBJECT_MATCH, 함수 3·5 모두 MATCH).
  - **SPARC M4 장부 343 → 351**(`_ev_lock`·`_ev_unlock`·`_ev_try_lock`·`_zsintr_hi`·`_setzssoft`·`_clrzssoft`·`_zszread`·`_zszwrite`).
- **회귀** 96 건 모두 OK(`ALL True 96`, 종료 코드 0; 도구 칸 차이 `stage_sparc.py` 48 건, 없음 48 건; plan 925·929 예외는 예측대로). **독립 검증** `scratch/p961/verify961.py`(0c8f4803) ALL OK 14 / 14. 앞 검증기(D246)는 verify960 본문이 예측대로 `07, tools, documents` 만 OK → FAIL, `FAILURES 8 / 9`.
- **한계**: SPARC 컴파일만입니다(링크·부팅 없음). 글은 원본 바이트에서 만든 재구성이며 원래 소스가 아닙니다. 두 조각이 원래 객체 경계라는 증명은 없고 파일 이름은 프로젝트가 정한 것입니다. §954 의 남은 M4-c 는 이름 없는 항목에만 막힌 `ev.c`·m68k `kdp_machdep`, 큰 파일(`pmap`·`FBConsole`·`trap`·`machdep`), 키 없는 행입니다.
- **다음**: 사용자 결정 D276 으로 여쭙니다.

## 962. M4-SPARC-32 — D276 남은 M4-c 다시 살핌(코딩 전 계획, 2026-12-04; 분석만, 07 불변, 실기 run 없음)

### 962.1 사실(python; `scratch/p962/_explore1.out`–`_explore4.out`)
- **§944 기록**(c93f15cd): 행 163 가운데 `M4_C` 114(키 있음 64·36,084 B, 키 없음 50·124,052 B), `M6` 26, `asm_block` 18, `ambiguous` 4, `asm_evlock` 1. 항목(`entries`) 1,181 개이고 항목마다 `names`, `style`, `calls`, `refs`(데이터 주소 후보), `ref_sections` 가 있습니다. `summary.sccs_intervals` 는 `__data` 를 SCCS 문자열 주소에서 나눈 구간 13 개(첫째는 "첫 SCCS 문자열 앞", 나머지 12 개는 SCCS 문자열의 시작 주소에서 시작; `scratch/p944/scope944.py` 의 `bounds`)와 그 구간을 참조하는 행(`owners`)입니다. §944 는 이것을 "단서일 뿐 객체 경계·파일 소유의 증거가 아님" 으로 적었습니다.
- **받아들인 이름**: 받아들임 기록의 `m4_ledger.added` 를 모으면 가운데 구간 269(§946 224, §948 3, §950 13, §953 1, §957 18, §959 2, §961 8)이고, 앞 구간 82 와 합쳐 장부 351 입니다.
- **남은 키 있는 행**: 64 가운데 12 행은 이름이 모두 받아들여졌고(일부만 받아들인 행 없음), 남은 52 행 31,588 B, 항목 163(이름 없음 28), 키 27 개입니다. 가장 큰 것은 `machdep/<arch>/pmap.c` 10 행 8,180 B, `FBConsole.c` 4,256 B(22 항목 중 21 이름 없음), `machdep/i386/trap.c` 4,112 B 입니다.
- **키 없는 행**: 처음 50 행 124,052 B, 항목 553(이름 없음 65). sparc-362(4,672 B, 30 항목)만 일부(§961 zs 조각 160 B·5 항목)가 받아들여져 남은 것은 50 행 123,892 B, 항목 548(이름 없음 65)입니다. 남은 `M4_C` 전체는 항목 711, 155,480 B, 이름 없음 93 입니다(python). 가장 큰 것은 sparc-356 24,196 B(86 항목), sparc-348 22,272 B(109 항목)입니다.
- **키의 뜻**: 키는 07 x86·m68k 파일과의 이름 대응일 뿐입니다. SPARC 원본은 Sun 계열이고(§931, SCCS 문자열 `SMI`·`Sun Micro`), SPARC 글은 원본 바이트에서 씁니다(D237). 따라서 키 있음·없음은 다음 단위를 고르는 기준으로 약합니다.
- **SCCS 단서 예**: `@(#)kern_softint.c 1.10 91/06/28` 뒤 `__data` 구간 [0xf0117050, 0xf01171d8)(392 B)를 참조하는 행은 sparc-285·286·288·289·290·291 이고, 이 행들과 sparc-287·`window-after-sparc-289`(48 B, 이름 없음)는 텍스트 [0xf0099a4c, 0xf009a044) 에 이어져 있습니다. 키는 섞여 있습니다(없음·`machdep/<arch>/machdep.c`·m68k `machdep.c`·i386 `machdep.c|m68k/shutdown.c`).
- **앞 검증기 기준점**(D246): `verify961` 본문 `scratch/p962/verify961-body-pre962.out`(56025bfd), ALL OK 13 / 13.

### 962.2 방법(조사 스크립트 `scratch/p962/scope962.py`; 새 도구 없음, 07·10_tools 불변)
1. **입력 고정**: §944 기록(SHA), §954 기록(SHA), 받아들임 기록 일곱(§946·§948·§950·§953·§957·§959·§961; SHA), 원본 SPARC 상(`P.IMG_SHA`), §954 가 고른 객체 run 둘(x86 `s6ln-g1a`, m68k `m7p787-cc1`; `output.manifest` SHA).
2. **남은 장부**: `M4_C` 행의 항목에서 받아들인 이름의 항목을 뺍니다. 받아들인 이름마다 원본 주소가 받아들인 항목 하나 안에 드는지 확인합니다(이름 없는 항목은 이름으로 뺄 수 없으므로 주소 구간으로; §946 덩어리는 `asm_block` 행이라 `M4_C` 에 없음). 남은 행·항목·바이트·이름 없음 수를 python 으로 셉니다. 셈이 962.1 과 다르면 그 까닭을 적습니다.
3. **항목 표**(남은 항목마다): 바이트, 이름, 꼴(`style`: `save` 유무·프레임·`retl`·특권·ASI), 부름(대상이 받아들인 곳·남은 M4-c·M5·front·gap3·M6 가운데 어디인지), 데이터 참조.
   - 데이터 참조는 §944 `refs` 를 단서로 그대로 씁니다. 다시 해독하지 않습니다(961.4 의 판정: `uses_of` 는 비교 명령 같은 즉시값 소비도 돌려주고, 분기 합류를 따르지 않아 두 번째 휴리스틱일 뿐임). §944 `refs` 는 항목마다 `sethi` 값을 레지스터에 두고 즉시값 `add`/`or`·즉시값 메모리 명령에서 더한 값을 모은, 겹침을 뺀 후보 주소이며(호출·`save`·`restore`·문자열에서 비움), 보통 상수도 섞일 수 있습니다. 대상 구역(`__data`·`__bss`·`__common`·`__const`·`__text`·구역 밖)과, `__data` 이면 어느 SCCS 구간인지 적습니다. 대상이 C 문자열 꼴이면 그 길이만 적습니다(글은 적지 않음).
   - 텍스트 안의 해독할 수 없는 낱말(예: 0xf00978b8 의 `0x00000008`, `_get_tod` 호출의 지연 칸 뒤)을 항목마다 셉니다. 이것은 구조체를 돌려주는 함수 호출 뒤의 `unimp` 낱말로 보인다는 해석만 붙이고(형식 0, op2 0), 자료로 분류하지 않습니다.
   - 그 항목을 부르는 곳을 셉니다. 찾는 범위는 원본 `__TEXT,__text` 의 모든 낱말이며, 직접 `call`(op 1)의 대상이 항목 시작과 같은 것, 항목 안쪽을 가리키는 것, 그 항목으로 가는 바깥 분기(§944 `branches_out`)를 따로 셉니다. 자료 낱말이 우연히 `call` 꼴일 수 있으므로 문자열 구간 안의 것은 따로 적습니다. 간접 호출(`jmpl` 의 rd = `%o7`)은 항목마다 수만 셉니다(대상은 정해지지 않음).
4. **행 표**: 항목 표를 행마다 모읍니다(바이트, 항목, 이름 없음, 부름 밖, 데이터 참조 구역·SCCS 구간, 07 이름 일치). 07 이름 일치는 §954 의 객체 run 둘(`run.cmd`·`input.expected`·`output.manifest` 의 SHA 를 고정하고, 객체 바이트가 목록 해시와 같은지 확인)에서 모든 객체의 텍스트 정의(stab 제외; 외부·내부를 구별)를 모아, 남은 이름이 어느 07 소스에 정의되는지(객체 이름은 컴파일 줄의 `-c`→`-o` 로 소스에 잇습니다) 아키텍처마다 따로 적습니다(같은 이름 = 같은 함수라는 증거가 아님).
5. **SCCS 묶음 후보**: "첫 SCCS 문자열 앞" 을 포함한 구간 13 개마다 그것을 참조하는 남은 항목을 모으고, (a) 첫 참조 항목의 시작부터 마지막 참조 항목의 **끝**까지 사이에 끼는 항목을 모두 적고(이름·바이트·남음/받아들임), (b) 같은 구간을 §944 항목 가운데 남은 M4-c 가 아닌 것(받아들인 곳·M6·`ambiguous`·`asm_block`)도 참조하는지 적습니다. §944 항목은 가운데 구간만이므로 M5·앞 구간의 참조는 이 방법으로 보지 않았다고 적습니다. (c) 참조된 주소의 최소·최대와 그 구간 안 위치만 적고, "참조되지 않은 바이트" 는 말하지 않습니다(객체 시작을 가리키는 하나의 주소가 뒤 바이트를 덮을 수 있음). `__common`·`__bss` 참조는 따로 적습니다. 이어지고 (b) 가 없는 묶음을 "SCCS 묶음 후보" 로 적습니다. 공유 문자열·전역 객체가 무관한 파일을 잇거나, SCCS 가 없는 파일이 한 구간에 여럿 들 수 있으므로, 이것은 탐침 단위를 고를 단서이며 원래 파일 경계의 증거가 아닙니다.
6. **작은 닫힌 행**: 이름 없는 항목이 없고, 바깥 분기(§944 `branches_out`)가 없고, 간접 호출이 없거나 그 수를 적고, 해독할 수 없는 낱말이 없거나 그 수를 적고, 부름 대상이 모두 원본에서 이름이 하나로 정해지며, `__data` 참조가 없거나 한 SCCS 구간 안인 행을 바이트 차례로 적습니다. `__common`·`__bss` 참조는 따로 적습니다(그것이 없다고 자료에서 떨어진 것은 아님).
7. **이름 없는 항목에 막힌 것**(`ev.c` 472 B·`kdp_machdep.c` 1,212 B 등): 이름 없는 항목마다 바이트, 꼴, 그것을 부르는 곳(같은 행 안인지)을 적습니다. 같은 행 안에서만 불리면 같은 파일의 static 함수일 수 있다는 단서로만 적습니다.
8. **제안**(사실에서만): 다음 탐침 후보 셋 안팎을 바이트·이름 수·데이터 크기·닫힘 여부로 보여 사용자 결정 D277 로 여쭙니다.
9. **기록** `09_validation/reconstruction/m4-sparc-m4cscope2-962-20261204.json`(두 번 같음; 계획 번호·결정·스크립트 SHA·입력 SHA·들여온 도구 SHA·한계 포함). 스크립트와 검증기는 `python3 -B` 로 돌립니다. **독립 검증** `scratch/p962/verify962.py`(프로젝트 도구를 들여오지 않음): §944 기록·받아들임 기록·원본을 따로 읽어 남은 장부를 다시 셈하고, 받아들인 이름의 이름·주소·항목 시작이 하나씩 맞는지, SCCS 묶음 후보의 이어짐(항목 끝 기준)과 끼는 항목, 부름 셈(직접 `call` 의 대상 = 항목 시작, 원본 텍스트 전체)을 다시 셉니다. 데이터 참조는 이름을 적은 표본 항목 몇 곳만 손으로 해독한 `sethi`/즉시값 낱말로 맞댑니다(표본 확인이며 표 전체의 확인이 아님). **앞 검증기**(D246): verify961 본문. 예측: 07·10_tools·계획 접두를 바꾸지 않으므로 **ALL OK 13 / 13**(바이트째 같음).

### 962.3 하지 않는 것
- 실기 run, 07·`stage_sparc.py`·10_tools 변경, 받아들임, 커밋.

### 962.4 교차검토(codex, 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
codex 의 주장을 파일을 열거나 python 으로 다시 확인했습니다. 내 오류부터 적습니다.

내 오류: (1) 962.1 에서 키 없는 행의 수치(124,052 B·항목 553)를 남은 것처럼 적었습니다. 그것은 처음 수치이고 남은 것은 123,892 B·548 항목입니다. (2) SCCS 구간을 "SCCS 문자열 뒤" 라고 적었습니다. 구간은 문자열의 시작 주소에서 나뉘고, 첫째 구간은 첫 SCCS 문자열 앞입니다. (3) 데이터 참조를 `uses_of` 로 다시 해독하겠다고 적었으나, 그것은 비교 명령 같은 즉시값 소비도 돌려주어 독립 확인이 되지 못합니다. (4) "참조되지 않은 바이트" 는 참조 주소만으로 말할 수 없는데 셈 항목으로 적었습니다. (5) "닫힘" 을 부름 대상의 이름만으로 정의했습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 114/64/50·36,084/124,052·남은 키 있는 52/31,588/163/28·완전히 받아들인 키 있는 행 12 맞음; 키 없는 수치는 처음 것, 남은 것은 123,892 B·548 | `_explore1.out`·`_explore2.out`(내 python), python: 124,052 − 160 = 123,892, 553 − 5 = 548, 합 711·155,480·93 | ✅ 채택(내 오류 1): 962.1 |
| 2 | 받아들인 이름 269 = 224+3+13+1+18+2+8, 모두 항목 이름과 하나씩 맞고 일부만 받아들인 항목 없음; §946 은 `asm_block` | `_explore5.out`(내 python: 이름 아닌 것 0, 여럿 0, 부분 0, 구역별 셈 asm_block 224·asm_evlock 3·M4_C 42) | ✅ 채택 |
| 3 | SCCS 구간 13 개, 첫째는 첫 문자열 앞, 나머지는 문자열 시작 주소에서 시작 | `scratch/p944/scope944.py` 의 `bounds = [D['addr']] + [a for a, _ in S] + ...` 열람 | ✅ 채택(내 오류 2): 962.1 |
| 4 | kern_softint 구간 392 B, 참조 행 285·286·288·289·290·291, 287 과 이름 없는 창(48 B)을 넣어 [0xf0099a4c, 0xf009a044) 1,528 B 로 이어짐 | `_explore3.out`(행 범위), python: 0xf009a044 − 0xf0099a4c = 1,528, 0xf0099ff8 − 0xf0099fc8 = 48 은 이 판정에서 다시 셀 일(스크립트가 셈) | ⚖️ 부분 채택: 범위는 확인, 바이트 수는 스크립트 결과로 확정 |
| 5 | §944 `refs` 규칙(`sethi` 기억, 즉시값 `add`/`or`·메모리 명령, 호출·`save`/`restore`·문자열에서 비움, 겹침 제거) | `scope944.py` 75–126 줄 열람 | ✅ 채택: 962.2 의 3 |
| 6 | `uses_of` 는 즉시값을 쓰는 모든 명령(예: `subcc`)을 돌려주고 분기 합류를 따르지 않음 | `m4_sparc_midasm.py` 의 `uses_of`(op 2·3, rs1 = r, 즉시값이면 넣음) 열람 | ✅ 채택(내 오류 3): 다시 해독하지 않음 |
| 7 | 0xf00978b8 의 `0x00000008` 은 해독기가 거부함(`_clock_timer_init` 안, `_get_tod` 호출 뒤) | python: 낱말 0x8, `decode` 오류 "format 2 op2 0", 앞 낱말 `call`·`nop` | ✅ 채택: 962.2 의 3(해석은 내 것: 구조체 반환 호출 뒤 `unimp`) |
| 8 | §944 `text` 칸은 마지막 참조 항목의 시작에서 끝남 → 이어짐은 항목 끝으로 볼 것 | `scope944.py` 의 `text=[hits[0]['entry'], max(x['entry'] ...)]` 열람 | ✅ 채택: 962.2 의 5 |
| 9 | "밖의 참조 없음" 은 찾는 범위 안에서만; §944 항목은 가운데 구간뿐 | §944 `entries` 범위가 [0xf0094288, 0xf00c5f30) 인 것(§944 기록 `summary.range`) | ✅ 채택: 962.2 의 5 |
| 10 | 닫힘은 바깥 분기·간접 호출·해석 못 한 대상·자료 의존을 포함해 정의할 것 | 행동만 바뀌는 권고; §944 `branches_out` 칸이 있음(`scope944.py` 의 `branches_out.append`) | ✅ 채택(내 오류 5): 962.2 의 6 |
| 11 | 객체 run 의 `run.cmd`·`input.expected`·목록 해시를 고정하고 외부·내부를 구별할 것; 도구 SHA 기록 | §954 가 같은 확인을 했음(954.2 의 1, 내가 쓴 계획) | ✅ 채택: 962.2 의 4·9 |
| 12 | 이 절은 verify961 본문 출력을 바꾸지 않음(13 / 13) | 내가 앞서 읽은 verify961 검사들의 입력(07·10_tools git status, 계획 접두, 저장된 회귀 출력, 기록); 실제로 돌려 바이트째 맞댐은 검증기에서 | ⚖️ 부분 채택: 예측으로 두고 검증기가 확인 |
| 13 | `python3 -B` 를 쓸 것 | 권고(사실 주장 없음) | ✅ 채택: 962.2 의 9 |

### 962.5 결과(2026-12-04; 분석만, 07·10_tools 불변, 실기 run 없음)
- **조사**: `scratch/p962/scope962.py`(2dbda112)를 `python3 -B` 로 두 번 돌려 기록과 출력이 바이트째 같았고, 기록을 `09_validation/reconstruction/m4-sparc-m4cscope2-962-20261204.json`(add00245)에 두었습니다. 객체 run 둘의 `run.cmd`·`input.expected`·`output.manifest` SHA 를 기록에 고정했습니다(x86 `s6ln-g1a` 객체 312, m68k `m7p787-cc1` 객체 296; 객체 바이트 = 목록 해시).
- **남은 장부**(받아들인 이름 269 를 빼고): 키 있음 52 행·항목 163·31,588 B·이름 없음 28, 키 없음 50 행·항목 548·123,892 B·이름 없음 65, 모두 102 행·항목 711·155,480 B·이름 없음 93 입니다. 받아들인 이름 269 는 모두 §944 항목 하나의 이름이고 원본 주소가 그 항목 시작과 같으며 별칭도 모두 받아들여졌습니다(`asm_block` 224·`M4_C` 42·`asm_evlock` 3).
- **SCCS 묶음 후보**(이어지고, 가운데 구간의 다른 항목이 같은 구간을 참조하지 않음) 넷입니다. 단서이며 원래 파일 경계의 증거가 아닙니다.
  1. `kern_softint.c` 구간(`__data` 392 B): 텍스트 [0xf0099a4c, 0xf009a044) 1,528 B, 항목 15(이름 14). 행 sparc-285–291 과 `window-after-sparc-289`. 이름 없는 0xf0099fc8(48 B)은 묶음 안 세 곳(`_halt_cpu`·`_md_prepare_for_shutdown`·`_system_power_down`)에서만 불려 같은 파일의 static 함수일 수 있다는 단서입니다. 간접 호출 2, 바깥 분기 0, 특권·ASI 0, 해독 못 한 낱말 0. 07 이름 일치는 `_halt_thread`·`_reboot_mach`·`_mini_mon`·`_nmi_prf`·`_addupc`·`_halt_cpu`(x86·m68k `machdep.c`), `_callout_dispatch`·`_callout_remove`(m68k `machdep.c`), `_md_prepare_for_shutdown`·`_md_shutdown_devices`(x86 `machdep.c`·m68k `shutdown.c`)이고, `_softcall`·`_softint`·`_callout_init`·`_system_power_down` 은 07 에 없습니다.
  2. `in_cksum.c` 구간(`__data` 15,208 B): 텍스트 [0xf0099020, 0xf009998c) 2,412 B, 항목 14(이름 13; 행 sparc-283 의 앞 14 항목, 행 전체는 2,564 B·15 항목). 이름 없는 0xf009921c(96 B)는 `_remintr` 한 곳에서만 불립니다. 이름(`_addintr`·`_remintr`·`_iom_*` 등)은 07 에 없습니다. 이 구간의 자료는 `in_cksum` 이 아닌 파일의 것으로 보이며(SCCS 가 없는 파일이 한 구간에 든 예), 참조 주소는 [0xf0113538, 0xf0117028] 입니다.
  3. `scsi_transport.c` 구간(`__data` 632 B): 텍스트 [0xf00b94bc, 0xf00bb480) 8,132 B, 항목 32(모두 이름; `zs` 드라이버 이름 열하나는 07 m68k `zs.c` 에도 있음), 간접 호출 11.
  4. `scsi_control.c` 구간(`__data` 2,072 B): 텍스트 21,124 B, 항목 90(이름 없음 4).
- **작은 닫힌 행**(962.2 의 6 정의): 55 행 23,168 B. 가장 작은 것은 sparc-303·sparc-377(12 B), sparc-274·275·294·351(20 B) 입니다.
- **이름 없는 항목 93**: 직접 부름이 없는 것 27, 모든 직접 부름이 같은 행 안인 것 58 입니다. `ev.c`(sparc-380 472 B)의 이름 없는 0xf00befd0(40 B)는 직접 부름이 없고, `kdp_machdep.c`(sparc-250 1,212 B)의 이름 없는 둘(0xf009444c·0xf009450c, 각 192 B)은 각각 같은 행 안 한 곳에서만 불립니다.
- **독립 검증** `scratch/p962/verify962.py`(프로젝트 도구 없이 원본 Mach-O 를 직접 읽음): **ALL OK 21 / 21**(`scratch/p962/verify962.out`). 남은 장부, 받아들인 이름의 주소 대응, 남은 항목 711 의 직접 부름 전체, SCCS 후보 넷의 이어짐, 데이터 참조 표본 넷(표본 확인), 07·10_tools 상태와 계획 접두를 다시 셈했습니다. **앞 검증기**(D246) verify961 본문 출력은 얼림본(56025bfd)과 바이트째 같아 예측대로 ALL OK 13 / 13 입니다.
- **오류**: 첫 실행 뒤 SCCS 묶음 안 이름 없는 항목의 부름 위치 칸을 더했습니다(스크립트를 고친 뒤 두 번 다시 돌려 기록을 만들었으므로 기록에는 영향이 없음). 그 밖의 계산 오류는 없었습니다.
- **다음 결정(D277)**: 다음 탐침 후보는 (1) `kern_softint` 묶음 1,528 B(가장 작고 닫힌 SCCS 묶음, static 도우미 하나), (2) `in_cksum` 구간 묶음 2,412 B, (3) 작은 닫힌 행 묶음, (4) `zs` 드라이버 묶음 8,132 B 입니다. 사용자께 여쭙니다.

## 963. M4-SPARC-33 — D277: `kern_softint` 묶음의 바이트 탐침(코딩 전 계획, 2026-12-04; 07 변경 없음, 실기는 컴파일만)

### 963.1 사실(python; 원본 풀이 `scratch/p963/_dis.out`, 자료 `scratch/p963/_data.out`, 공통 `scratch/p963/_commons.out`, `__bss` `scratch/p963/_bss.out`, 크기 `scratch/p963/_facts.out`)
- **묶음과 그 앞뒤**: D277 의 묶음은 텍스트 [0xf0099a4c, 0xf009a044) 1,528 B 입니다. 바로 앞 [0xf0099a24, 0xf0099a4c) 는 §950 에서 받아들인 `kern_machdep`(텍스트만, `__data` 없음)이고, 바로 뒤 0xf009a044 의 `_md_do_shutdown`(84 B, 행 sparc-292, 자료 참조 없음)을 지나 0xf009a098 부터는 §957 에서 받아들인 `next_table`(텍스트만)입니다. 그래서 받아들인 두 객체 사이의 텍스트는 [0xf0099a4c, 0xf009a098) 1,612 B 입니다. `_md_do_shutdown` 은 묶음 안의 `_system_power_down`·`_halt_cpu` 를 부르고, x86·m68k 07 에서는 같은 `machdep.c`·`shutdown.c` 의 함수입니다.
- **두 객체로 보는 단서**(증거가 아니라 단서):
  1. `__data` [0xf0117050, 0xf01171d8)(392 B)는 `@(#)kern_softint.c 1.10 91/06/28 Copyr 1985 Sun Micro`(53 자, 0 에서) 다음 외부 `_limes_paranoia`(56, 값 1), 기호 없는 낱말(60, 값 1), `"too many softcalls"`(64, 끝 83) 이고, 88(0xf01170a8)부터 8 B 맞춤 문자열 열하나가 이어집니다. 앞 넷은 `_softcall`·`_softint` 만, 88 부터는 `_halt_thread` 이후만 참조합니다.
  2. 공통(`__common`)은 `_softcalls`(600 B)·`_softfree`·`_softhead`·`_softtail` 다음에 `_nmi_big`·`_nmi_cont`·`_nmi_gdb`·`_nmi_halt`·`_nmi_help`·`_nmi_mon`·`_nmi_msg`·`_nmi_reboot`·`_nmi_stay`·`_prettyShutdown`·`_reboot_how` 가 각각 알파벳 차례로 놓입니다. 이 뒤 묶음은 x86 07 `machdep.c` 의 공통 변수 집합(`rebootflag` 를 뺀 것)과 같습니다.
  3. 0xf0099a4c 의 SCCS 파일 이름(`kern_softint.c`)은 `_softcall`·`_softint` 에만 맞고, 뒤 열두 함수의 이름은 x86·m68k 07 `machdep.c`(·m68k `shutdown.c`)에 있습니다.
  - 그래서 탐침을 두 단위로 나눕니다. **K1** `kern_softint`: 텍스트 [0xf0099a4c, 0xf0099c0c) 448 B(`_softcall` 316·`_softint` 132), `__data` 0xf0117050 부터 83 B(원본 구간 88 B 의 끝 5 B 는 맞춤 0). **K2** `machdep`: 텍스트 [0xf0099c0c, 0xf009a098) 1,164 B(함수 14: 이름 있는 13 + 이름 없는 0xf0099fc8 48 B), `__data` 0xf01170a8 부터 303 B(원본 구간 304 B 의 끝 1 B 는 맞춤 0), `__bss` 0xf0131498 4 B.
  - D277 의 1,528 B 에 `_md_do_shutdown` 84 B 를 더하는 것은 객체째 맞대기 위해서입니다(받아들인 두 객체 사이). 이 점을 사용자께 결과와 함께 알립니다.
- **`__bss` 0xf0131498**: 원본 텍스트 전체에서 이 낱말을 `sethi`/즉시값으로 참조하는 곳은 `_callout_init`·`_callout_dispatch`·`_callout_remove` 의 세 곳뿐이고, 기호가 없습니다(국소 static 으로 봄). 앞 0xf0131494 는 텍스트에서 앞선 `_sparc_hardclock`(sparc-272)·`_hardclock_init`(sparc-273), 뒤 0xf013149c 는 뒤의 `sparc-295` 가 참조합니다(§944 의 휴리스틱 훑기 꼴; 간접 참조는 배제하지 못함, 단서).
- **K1 풀이**(원본 낱말에서 읽은 차례):
  - `_softcall(func, arg)`: `s = spl6()`; 처음 한 번(60 의 낱말이 0 이 아니면) `softcalls[0..49]`(12 B 칸: 0 함수, 4 인수, 8 다음)를 `softfree` 목록에 넣고 그 낱말을 0 으로; `softhead` 목록에서 같은 (함수, 인수)를 찾으면 끝으로; 없으면 `softfree` 가 0 이면 `panic("too many softcalls")`, 칸을 떼어 함수·인수를 넣고 다음을 0 으로 하여 꼬리에 붙임(빈 목록이면 `softhead = softtail = sc` 뒤 `siron()`); 끝에서 `limes_paranoia` 가 0 이 아니면 `siron()`, `splx(s)`(원본 호출 대상 0xf0096d24 의 이름은 `_splx`·`_spln`).
  - `_softint()`: `softhead` 가 0 이면 0 을 돌려줌; 아니면 `s = spl6()` 뒤 목록이 빌 때까지 머리 칸을 떼어 `softfree` 에 돌리고 `splx(s)`, `(*func)(arg)`, `s = spl6()`; 끝에 `splx(s)` 뒤 1 을 돌려줌. 마지막 칸을 뗄 때 `softtail` 은 건드리지 않습니다. `_softcall` 은 같은 것을 찾은 경우에도 `limes_paranoia` 검사와 `splx` 로 가고, 빈 목록에 넣을 때는 `siron()` 을 부른 뒤 그 검사로 한 번 더 부를 수 있습니다.
- **K2 풀이**: 07 x86 `machdep.c` 의 뼈대와 같고 다음이 다릅니다.
  - `halt_thread`: `boot(RB_BOOT, reboot_how, "")`(인수 셋). `reboot_mach`: 둘째 갈래도 `""` 를 셋째 인수로.
  - `mini_mon(prompt, title, locr0)`: 안내문을 지역 배열(76 B, 원본은 `memcpy` 로 자료 0xf01170b8 에서 복사)로 둡니다. `splhigh`(원본 대상 0xf0096b88 = `_spl6`·`_splhigh` 등), `"restart"`·`"panic"` 비교, `DoAlert`, `kmdumplog`, `kmtrygetc` 고리, `miniMonLoop(prompt, panic, locr0)`, `DoRestore`, `nmi_stay = 0`, `splx(s)` 는 x86 차례 그대로입니다. x86 의 `asm("movl %%ebp…")` 는 없습니다. x86 객체 자료에는 `"restart"`·`"panic"` 뒤에 `""` 가 둘(살아 있는 것과 죽은 `else` 갈래의 것) 있는데, SPARC 원본은 `""`(0xf0117118, 살아 있는 `DoAlert` 가 참조) 다음에 아무도 참조하지 않는 `"\n"`(0xf0117120)이 있습니다. 죽은 갈래의 문자열이 `"\n"` 이라는 단서이며, 그 문장은 바이트로 정해지지 않습니다.
  - `nmi_prf`: `prf` 의 결과를 넘기지 않습니다(`restore %g0,%g0,%g0`; `void` 인지 값 없이 끝나는 `int` 인지는 바이트로 가리지 못함).
  - `addupc`: 처음에 `simple_lock(pr->pr_lock)`(SDK `mach/sparc/simple_lock.h` 의 인라인: `locked` 가 0 이 될 때까지 돌고 `simple_lock_try` 실패면 다시), 모든 출구에서 `simple_unlock(pr->pr_lock)`; 몸은 x86 그대로이고 `return` 대신 잠금 풀기로 갑니다. 스테이지에서 `DRIVERKIT 1` 이라 `kern/lock.h` 의 빈 매크로는 쓰이지 않습니다.
  - `callout_init`: 국소 `__bss` 낱말에 1 을 넣음(`%g2`·`%g3` 를 쓰는 꼴은 같은 컴파일러의 `vol.c` `vol_check_set_poll`(`manual_poll = 1;`) 객체 낱말 `9de3bf98 07000003 84102001 c420e360 81c7e008 81e80000` 과 같은 모양). `callout_dispatch(level, proc, arg)`: 그 낱말이 0 이면 돌아감; `switch (level)` 의 텍스트 안 점프 표 6 칸(0·1·4 → `calloutDispatchUnique(proc, arg)`, 5 → `(*proc)(arg)`, 2·3·그 밖 → `panic("callout_dispatch")`; 몸의 차례도 이 순서). `callout_remove(proc, arg)`: 낱말이 0 이 아니면 `calloutRemove(proc, arg)`.
  - `halt_cpu()`: `prettyPrint("It's safe to turn off the computer.\n")`, `kmDisableAnimation()`, `machine_slot[cpu_number()].running = FALSE`(0xf013476c), `prom_enter_mon()`; 언어 갈래·`led_msg`·고리 없음, 인수 없이 불림.
  - 0xf0099fc8(48 B): x86 의 `static prettyPrint` 와 같은 몸(`printf(str)`; `prettyShutdown`(`ldsh`)이 0 이 아니면 `kmGraphicPanelString(str)`).
  - `md_prepare_for_shutdown`: `howto & 0x10000`(x86 07 의 `RB_POWERDOWN`; SPARC 머리에 없음)이면 `prettyPrint("Please wait until it's safe\n to turn off the computer.\n")`(`kmLocalizeString` 없음).
  - `md_shutdown_devices`: 빈 몸. `system_power_down()`: `prettyPrint("System shutdown.\n It's safe to turn off the computer.\n")` 뒤 끝없는 고리. `md_do_shutdown(paniced, howto, command)`: `howto & 0x10000` 이면 `system_power_down()`, `howto & RB_HALT` 이면 `halt_cpu()`, `paniced == RB_PANIC`(0) 이면 `halt_cpu()`, 끝으로 `prom_boot(command)`.
- **앞 검증기 기준점**(D246): `verify962` 본문 `scratch/p963/verify962-body-pre963.out`(2f29bf83, ALL OK 20 / 20). 스테이지 `m3p961-stage`(목록 c3eebf3b). run ID `m4p963-sparc-p01` 은 비어 있습니다.

### 963.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_ksm.py`, 시험 `test_m4_sparc_ksm.py`; §958 의 반복 꼴, 단위 둘)
1. **후보 p01** `scratch/p963/iter/p01/kern_softint.c`·`machdep.c`(원본 바이트에서 쓴 프로젝트 글, D024·D237; K2 는 07 x86 `machdep.c` 의 뼈대를 원본에 맞춘 것, 바꾼 곳은 `plan 963` 으로 표시).
   - K1: `static char sccsid[]`(원본 자료의 문자열 그대로), `int limes_paranoia = 1;`, 기호 없는 낱말은 파일 범위 `static int` (이름은 임시), `struct softcall { int (*sc_func)(); caddr_t sc_arg; struct softcall *sc_next; }`(이름 임시), `#define NSOFTCALLS 50`, 공통 `softcalls[NSOFTCALLS], *softhead, *softtail, *softfree`.
   - K2: 들여오기는 07 x86 의 것에서 i386 머리(`io_inline.h`)를 빼고 `sys/callout.h` 를 더합니다. 공통 변수는 `reboot_how`·`prettyShutdown`·x86 의 `nmi_*` 아홉(`rebootflag` 없음). 파일 머리는 07 x86 `machdep.c` 의 출처 표기(`addupc` 는 NeXTMach `next/machdep.c:1545-1568`, NeXT 고지; Darwin 0.1 `nmi_*` 줄의 APSL 고지)를 그대로 잇습니다. 국소 `__bss` 낱말 `static int callout_ready;`(이름 임시), `static void prettyPrint(char *);`, `RB_POWERDOWN 0x10000` 은 파일 안 정의(x86 07 꼴). 죽은 갈래는 `DoAlert(title, "\n")` 로 둡니다(바이트로 정해지지 않음을 주석에 적음).
2. **탐침 자리** `src/machdep/sparc/kern_softint.c`·`src/machdep/sparc/machdep.c`(받아들일 때의 자리 후보; 스테이지 m3p961 에는 없음). 스테이지는 `m3p961-stage`(목록 SHA 고정)를 복사하고 이 두 파일만 더한 것이며, 더한 것이 정확히 둘이고 바탕 파일이 모두 그대로인지 단정합니다(컴파일 줄의 소스는 `src/src/machdep/sparc/<단위>.c`; 겹 `src` 는 run 자리 꼴).
   - 명령: x86 G1X(`08_build/runs/tools/m3p809-g1x.cmd`, SHA 고정)의 `machdep.c` 줄(L2_342)에 §947 규칙(`sparc_x_line`: `-arch sparc`, `-O3` → `-O2`, 출력)을 적용한 뒤 `-c` 소스를 각 자리로 옮기고, `-M` 줄은 바뀐 컴파일 줄에서 만듭니다(`m3_sparc_wide.dep_line`). x86 `unix_startup.c` 줄과 `machdep.c` 줄은 소스·출력 말고 같습니다(python 으로 확인). 출력은 `P963pNN__K1__kern_softint.o`·`P963pNN__K2__machdep.o`, 한 run `m4p963-sparc-pNN`(4 명령).
3. **판정**(두 번 같음; 단위마다). 원본 확인은 §958 의 `O.extent` 를 그대로 쓰지 않습니다: `extent(_halt_cpu)` 는 이름 없는 도우미까지 덮어 92 를, `extent(0xf0099fc8)` 은 `None` 을 돌려주므로, 함수 자리는 원본 기호 주소와 963.1 의 크기 목록(44/48 나눔 포함)으로 맞추고 이어짐을 단정합니다.
   - 관문(§949 `gates` 꼴을 넓힌 새 함수): MH_OBJECT·SPARC; 절은 K1 = `__text`·`__data`, K2 = `__text`·`__data`·`__bss`; `__text` 크기는 원본(K1 448, K2 1,164); `__data` 크기는 K1 ∈ {83, 88}, K2 ∈ {303, 304}; `__bss` 4; 텍스트 정의는 원본 이름과 상대 자리(외부) + K2 의 국소 `_prettyPrint`(0xf0099fc8 자리, 원본에 이름 없음; §949 `gates` 는 모든 텍스트 정의를 외부로 보므로 새 함수에서 국소 하나를 따로 허용); 자료 정의는 K1 `_sccsid`(0, 국소)·`_limes_paranoia`(56, 외부)·임시 이름 국소(60), K2 없음; `__bss` 정의는 K2 임시 이름 국소(0); 그 밖은 외부 미정의(값 0) 또는 원본 이름의 외부 COMMON; 이름 중복 없음. 공통 이름 집합도 기록합니다(K1 넷; K2 는 x86 객체의 16 에서 `rebootflag` 를 뺀 15 예측: 머리의 잠정 정의 `master_cpu`·`tthiwat`·`ttlowat`·`tthog` 포함; 판정에는 쓰지 않음).
   - L1: `l1_sparc.compare` 에 자리를 줍니다(K1 `__text` 0xf0099a4c·`__data` 0xf0117050; K2 `__text` 0xf0099c0c·`__data` 0xf01170a8·`__bss` 0xf0131498). K1 은 OBJECT_MATCH(함수 둘 MATCH)면 지지. K2 는 `__bss` 가 영채움이라 L1 이 "unverified" 로 두므로, §920 의 꼴로 "텍스트·자료 지지, `__bss` 만 미검증" 을 따로 판정합니다: 함수 14 가 MATCH 이거나 MATCH_UNVERIFIED 이면서 그 의존 절 가운데 `__bss` 만 미검증(절 번호를 이름으로 바꿈, §920.6), 모든 참조가 `differs` 0 이고 `unverified` 도 0, 바이트 차이 0, `__bss` 의존 상태는 정확히 `unverified` 이고 나머지 의존은 `ok`, 객체 사유가 `__DATA,__bss: unverified` 하나, 그리고 `__bss` 로 가는 재배치가 실제로 있어야 합니다(없으면 `refs_differ` 0 이 빈 말이 됨; 원본에서는 세 함수에 셋). `__bss` 를 참조하는 재배치가 0xf0131498 자리에서 원본과 같음은 `refs_differ` 0 으로 봅니다(자리 추론의 근거, 받아들일 때 D188 꼴 등급은 사용자 결정).
   - 자료 내용: K1 은 `sccsid` 문자열(0)·값 1 둘(56·60)·`"too many softcalls"`(64), K2 는 문자열 열하나의 자리(0·8·16·96·104·112·120·128·152·192·248)를 보고, 두 단위 모두 객체 `__data` 가 원본 구간의 앞부분과 같아야 합니다. 원본 구간의 끝 맞춤 바이트(K1 5 B, K2 1 B)는 "덮지 않음" 으로 따로 적습니다.
   - 관문에 걸려도 컴파일되면 L1 진단(함수별 다른 바이트, 절별 결과)을 적습니다.
4. **되풀이**: 맞지 않으면 함수마다 다른 낱말을 풀어 맞대고 고쳐 다음 pNN 으로 돌립니다(최대 8). 반복마다 `scratch/p963/iter.tsv` 에 단위·SHA·결과·고친 점을 적습니다.
5. **기록** `09_validation/reconstruction/m4-sparc-ksm-963-20261204.json`(마지막 반복), **독립 검증** `scratch/p963/verify963.py`. 앞 검증기는 D246 대로 verify962 본문만 돌립니다. 예측: 07·10_tools 의 git status 를 보는 검사 하나만 OK → BAD(새 도구 둘), `FAILURES 19 / 20`.

### 963.3 하지 않는 것
- 07 변경, 받아들임, 다른 단위, 커밋.

### 963.4 교차검토(codex, 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
codex 의 주장을 원본·객체·머리 파일을 열거나 python 으로 다시 셈해 확인했습니다(`scratch/p963/_codexcheck.out`). 내 오류부터 적습니다.

내 오류: (1) 0xf0131494 를 참조하는 곳을 `sparc-276` 이라 적었는데, 실제로는 `_sparc_hardclock`(sparc-272)·`_hardclock_init`(sparc-273) 입니다. (2) K2 공통 이름을 열하나로 예측했는데, 머리의 잠정 정의 때문에 x86 객체에는 16 개가 있고 `rebootflag` 를 빼면 15 개로 예측됩니다. (3) 원본 확인에 §958 의 `O.extent` 를 그대로 쓰면 이름 없는 도우미 때문에 `_halt_cpu` 가 92 B 로 나와 틀립니다. 이것을 적지 않았습니다. (4) `nmi_prf` 를 "값을 돌려주지 않음" 이라고 적어 `void` 선언의 증거처럼 읽히게 했습니다. (5) `__bss` 판정에 `unverified` 참조 0 과 `__bss` 재배치가 있어야 한다는 조건을 빠뜨렸습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 함수 16 자리·크기(K1 448, K2 1,164, 합 1,612, 묶음 1,528), 자료 배치(53·56·60·64·83, K2 오프셋 열하나·303), 공통 차례가 맞음 | `_facts.out`·`_data.out`·`_commons.out`(내 python) | ✅ 채택 |
| 2 | 0xf0131494 는 sparc-272·273 이 참조 | python: 0xf0097768 → sparc-272 `_sparc_hardclock`, 0xf0097848 → sparc-273 `_hardclock_init`(§944 항목) | ✅ 채택(내 오류 1): 963.1 |
| 3 | `kern_machdep`·`next_table` 은 텍스트만, 자리 0xf0099a24(40 B)·0xf009a098(24 B) | §949·§956 기록의 `sections`·`placements`(내 python 출력: `[['__TEXT','__text',40]]`, `0xf0099a24`; `[['__TEXT','__text',24]]`, `0xf009a098`) | ✅ 채택 |
| 4 | 풀이 해석이 대체로 맞음; `softint` 은 `softtail` 을 비우지 않음, `softcall` 은 `siron` 을 두 번 부를 수 있음 | `_dis.out` 의 `_softint`(0xf0099bc0–0xf0099bf8, `softtail` 저장 없음)·`_softcall`(0xf0099b54 `siron` 뒤 0xf0099b5c 로) | ✅ 채택: 963.1 |
| 5 | `nmi_prf` 는 `void` 와 값 없는 `int` 를 가리지 못함 | `_dis.out` 0xf0099dd0–0xf0099dd4(`restore %g0,%g0,%g0`) | ✅ 채택(내 오류 4): 963.1 |
| 6 | SPARC 잠금 인라인이 쓰임(`DRIVERKIT 1` → `MACH_SLOCKS`) | 스테이지 `kern/lock.h` 66 줄(`MACH_SLOCKS` 정의), `generated/driverkit.h`(`#define DRIVERKIT 1`), `mach/sparc/simple_lock.h`(인라인 몸) 열람 | ✅ 채택 |
| 7 | `%g2`·`%g3` 꼴은 `vol_check_set_poll` 에 선례 | `m3p815-cc/src/src/bsd/dev/vol.c` 970–973 줄 열람, 객체 `V815__L2_373__vol.o` 의 낱말 `9de3bf98 07000003 84102001 c420e360 81c7e008 81e80000`(내 python) | ✅ 채택: 963.1 |
| 8 | 초기값 없는 파일 범위 static 은 국소 `__bss`, `= 0` 을 붙이면 `__data`(kernel_stack 선례) | `kernel_stack.c` 97–100 줄만 열람; 객체의 절은 열지 않음 | ⏭️ 미검증: 행동이 같음(초기값 없이 씀), 사실은 문서에 넣지 않음 |
| 9 | 쓰기 가능한 문자열은 `__data` 로 감 | `01_resources/upstream/next-gcc-2.7.2/config/next/nextstep.h` 631–639 줄(`flag_writable_strings` → `data_section ()`) 열람; 죽은 갈래의 `"\n"` 자리는 탐침으로 봄 | ⚖️ 부분 채택: 기제만 |
| 10 | K2 공통 15 예측(`master_cpu`·`tthiwat`·`ttlowat`·`tthog`) | x86 객체의 COMMON 16 개(내 python), 스테이지 `bsd/sys/tty.h` 113 줄 | ✅ 채택(내 오류 2): 963.2 의 3 |
| 11 | L1 은 사용자 자리의 영채움 절 내용은 미검증, 재배치는 `equal`/`differs` 로 셈; `data_sections` 는 절 번호 | `l1_sparc.py` 의 `evaluate`(자리 있는 절이면 `exp` 계산)·`compare`(영채움 → `unverified`, `dep_state` 키는 절 번호) 열람 | ✅ 채택 |
| 12 | 판정에 `unverified` 참조 0, 의존 상태, `__bss` 재배치 있음을 요구할 것 | 행동 권고; 11 의 열람으로 근거 확인 | ✅ 채택(내 오류 5): 963.2 의 3 |
| 13 | 명령 유도(`sparc_x_line`·`dep_line`)가 맞고, x86 두 줄은 소스·출력만 다름 | 내 python(G1X 41 낱말, 다른 자리 38·40 뿐) | ✅ 채택 |
| 14 | `extent(_halt_cpu)` = 92, `extent(0xf0099fc8)` = None | python: `extent halt_cpu 92 extent helper None` | ✅ 채택(내 오류 3): 963.2 의 3 |
| 15 | 국소 `_prettyPrint` 를 관문이 받아들이게 할 것 | `m4_sparc_mdb.gates` 의 `definitions_ok`(텍스트 정의를 모두 외부 `True` 로 비교) 열람 | ✅ 채택: 963.2 의 3 |
| 16 | `addupc` 의 NeXTMach 출처를 이을 것 | 07 x86 `machdep.c` 5–13 줄(머리말) 열람 | ✅ 채택: 963.2 의 1 |
| 17 | verify962 본문은 새 도구 둘만으로 `FAILURES 19 / 20` | 내가 쓴 `verify962.py` 의 `# 7.` 검사(07·10_tools git status 를 얼림 파일과 맞댐) 열람; 실제 결과는 검증기에서 | ⚖️ 부분 채택: 예측으로 두고 실제로 확인 |

### 963.5 결과(2026-12-04; 기록 `09_validation/reconstruction/m4-sparc-ksm-963-20261204.json`, SHA 915f99d2; `verify963` ALL OK 27 / 27)
내 오류(먼저): 계획 단계의 오류는 963.4 에 적었습니다. 코딩 중에는 다음 넷이 있었습니다. (1) 도구 첫 글에서 `l1_sparc.compare` 의 `by_symbol` 에 모든 절을 넘겨, 영채움 `__bss` 가 "placement-only" 로 통과할 뻔했습니다. 실행 전에 §958 꼴(`__text` 만)로 고쳤습니다. (2) 출력 사전의 키에 예약어 `global` 을 써서 시험이 구문 오류로 멈췄고, `global_checks` 로 고쳤습니다. (3) `run963.sh` 를 만들 때 `m4p958` 개수를 9 로 어림했는데 실제는 13 이었습니다. 단정이 쓰기 전에 잡았고, 센 값으로 썼습니다. (4) 독립 검증기 첫 글이 PAIR 항목까지 절 번호로 읽어 멈췄고, PAIR 를 빼고 고쳤습니다.
- **p01**(run `m4p963-sparc-p01`, 4 명령 모두 0, 지문 앞 = 뒤 = §961 뒤): K1 `kern_softint` 은 첫 시도에 OBJECT_MATCH 였습니다(`_softcall`·`_softint` MATCH, `__data` 83 B = 원본 앞부분, 끝 맞춤 5 B 는 덮지 않음). K2 `machdep` 은 텍스트가 1,160 B 로 4 B 짧았습니다. `_callout_dispatch` 가 비교 나무로 컴파일되었기 때문인데(케이스 이름표 넷), 원본은 6 칸 점프 표입니다. 앞 다섯 함수는 MATCH 였습니다.
- **p02**(run `m4p963-sparc-p02`): `CALLOUT_PRI_RETRACE`·`CALLOUT_PRI_DSP` 이름표를 `default:` 와 함께 두었습니다(원본 표의 2·3 이 기본 갈래 자리 0xf0099f60 을 가리킴). 그 결과는 다음과 같습니다.
  - K1 은 그대로 OBJECT_MATCH 입니다.
  - K2 는 **"텍스트·자료 지지, `__bss` 만 미검증"** 입니다. 텍스트 1,164 B 의 함수 14 가 모두 바이트 차이 0·참조 차이 0·미검증 참조 0 입니다. `__data` 303 B 는 원본 앞부분과 같습니다(끝 맞춤 1 B 는 덮지 않음). 객체 사유는 `__DATA,__bss: unverified` 하나뿐입니다. `__bss` 재배치 6 개(콜아웃 세 함수)는 0xf0131498 자리에서 원본과 같습니다.
  - 맞대기를 두 번 돌려 결과가 같았습니다.
- **판정의 뜻**: K2 의 `__bss` 4 B 는 영채움이라 내용으로 맞댈 수 없습니다. 자리는 참조로만 추론됩니다(원본 텍스트 전체에서 그 낱말을 참조하는 곳은 콜아웃 세 함수뿐; 앞뒤 낱말은 앞뒤 객체가 참조). 이것은 M5 의 CODE+BSS_INFERRED(D188) 꼴입니다. 지금까지 M4 받아들임은 모두 OBJECT_MATCH 였으므로, 받아들일 때의 등급은 사용자 결정입니다.
- **후보 글**:
  - `scratch/p963/iter/p02/kern_softint.c`(d522f97d): 원본 바이트에서 씀. SCCS 문자열은 원본 자료 그대로이고, 구조체·국소 이름은 임시입니다.
  - `scratch/p963/iter/p02/machdep.c`(d9f17c3d): 07 x86 `machdep.c` 의 뼈대에 원본의 바꾸기·더하기를 `plan 963` 으로 표시한 것입니다. `addupc` 의 NeXTMach 출처와 Darwin `nmi_*` 줄의 APSL 고지를 그대로 이었습니다.
  - 공통 기호는 K1 넷, K2 열다섯으로 963.4 의 예측과 같습니다.
  - 죽은 갈래의 `DoAlert(title, "\n")` 은 원본 자료의 문자열 자리만 맞춘 것이고, 그 문장은 바이트로 정해지지 않습니다.
- **범위**: D277 의 묶음 1,528 B 에 `_md_do_shutdown` 84 B 를 더한 [0xf0099a4c, 0xf009a098) 1,612 B 를 두 단위로 맞댔습니다. 받아들인 두 객체(`kern_machdep`·`next_table`) 사이를 객체째 맞대기 위해서입니다(963.1). 두 단위로 나눈 것은 자료·공통·이웃 객체에서 얻은 단서이며, 원래 파일의 증거는 아닙니다.
- **독립 검증** `scratch/p963/verify963.py`: 프로젝트 도구 없이 원본과 두 객체의 Mach-O 를 직접 읽었습니다. 재배치 134 개(K1 47·K2 87)를 직접 풀어 고정 자리에서 원본과 같음을 확인했고, 재배치 밖 바이트, 정의·결합, `__data`, `__bss` 재배치 여섯, 공통 열다섯, run·스테이지·명령, 07 불변, 계획 접두를 확인했습니다. 결과는 **ALL OK 27 / 27** 입니다(`scratch/p963/verify963.out`). **앞 검증기**(D246) verify962 본문은 예측대로 07·10_tools git status 검사 하나만 BAD 로 바뀌어 `FAILURES 19 / 20` 입니다.
- **한계**: 탐침 자리 `src/machdep/sparc/{kern_softint,machdep}.c` 에서 컴파일만 했습니다. 07 은 바뀌지 않았고 SPARC M4 장부는 351 그대로입니다.
- **다음**: 사용자 결정 D278 로 여쭙니다.

## 964. M4-SPARC-34 — D278 반영: `kern_softint.c`·`machdep.c` 를 SPARC 덮어쓰기 새 파일로, 250 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-12-04; 실기는 컴파일만, 07 본 트리 불변)

### 964.1 사실(python; `scratch/p964/_facts.out`, `scratch/p964/_bss_probe.out`)
- **받아들일 글**: §963 p02 후보 둘입니다.
  - `scratch/p963/iter/p02/kern_softint.c`(d522f97d, 90 줄), 탐침 객체 `P963p02__K1__kern_softint.o`(a2a63a20; stab 131). 판정 supported(OBJECT_MATCH).
  - `scratch/p963/iter/p02/machdep.c`(d9f17c3d, 274 줄), 탐침 객체 `P963p02__K2__machdep.o`(aa46a5e6; stab 901). 판정 "텍스트·자료 지지, `__bss` 만 미검증".
  - 기록 `09_validation/reconstruction/m4-sparc-ksm-963-20261204.json`(915f99d2). 탐침 로그: `-M` stdout 332 B·3,469 B, 컴파일 stdout 0 B, stderr 넷 모두 0 B.
- **07 자리**: `07_kernel/v183.34/sparc/src/machdep/sparc/kern_softint.c`·`machdep.c` 는 없습니다. common 덮어쓰기와 07 본 트리(`07_kernel/src/machdep/sparc/`)에도 같은 경로는 없습니다. 탐침 경로와 받아들일 경로가 같습니다(`src/machdep/sparc/`).
- **바탕 run 에 같은 소스 없음**: `m3p961-cc` 의 컴파일 줄에 `kern_softint` 은 0 번이고, `machdep.c` 로 끝나는 소스는 `ufs_machdep.c`·`kern_machdep.c`·`vm_machdep.c`(i386 경로) 셋뿐입니다.
- **출처**:
  - K1 은 원본 바이트에서 쓴 프로젝트 글이며 참고 글이 없습니다(D024, D237). SCCS 문자열("… Copyr 1985 Sun Micro")은 원본 `__data` 바이트를 그대로 둔 것입니다(§934 꼴).
  - K2 는 07 x86 `src/machdep/i386/machdep.c`(PROVENANCE `authored+nextmach+darwin01`)의 뼈대입니다. 그 글의 `addupc` 는 NeXTMach(https://github.com/johnsonjh/NeXTMach.git f6bdb9c3…, `mk-108.1/next/machdep.c:1545-1568`, NeXT 고지, D013)에서 왔고, `nmi_*` 한 줄은 Darwin 0.1 `kernel/machdep/i386/machdep.c:110-111`(APSL 1.0, 고지가 파일 안에 있음)입니다. 두 줄 번호는 이 절에서 원문을 열어 확인했습니다. K2 는 두 고지를 그대로 잇고, SPARC 바이트에 맞춘 줄을 `plan 963` 으로 표시합니다.
- **`__bss` 판정의 선례(내 오류 정정)**: 963.5 와 D278 의 질문에서 K2 를 "D188 꼴" 이라 적었습니다. D188 은 HI22 하나와 LO10 하나뿐인 단일 참조(`reference-inferred-single`)의 확장입니다. K2 의 탐침 객체에 §825 의 `zerofill_sparc.analyse` 를 돌려 보니(읽기만) 다음과 같았습니다.
  - 참조 6(HI22 셋·LO10 셋, 모두 텍스트), 해 하나, 후보 [0xf0131498, 0xf013149c).
  - 검사 일곱 모두 참, 음성 검사 잡힘 → `reference-inferred` 입니다.
  - 따라서 선례는 D188 이 아니라 §893(D221)·§901(D224)·§921·§923 꼴입니다. 분류(CODE+BSS_INFERRED, L1 은 NOT_MATCH 그대로)는 같습니다.
  - 앞 후보 30 개(§923 기록의 `bss_others` 29 + `ns_timer` 후보)와 겹치지 않습니다. 이웃은 아래 `vol` [0xf0131250, 0xf0131268), 위 `generalFuncs` [0xf0133050, 0xf01330a0) 입니다.
- **Git**: HEAD `bf2959e6e`. §959–§963 은 커밋하지 않았습니다.
- **`stage_sparc.py`** 3797 줄(019f3029), `SPARC_C` 59(마지막 계획 961), 허용 계획 57 개(끝 953·957·959·961). 시험 파일 3675 줄, 시험 80. 바뀔 옛 줄은 다섯입니다.

  | 줄 | 내용 |
  |---|---|
  | 311 | `SPARC_C` 끝 `'src/machdep/sparc/zsasm.s': 961}` |
  | 2350 | `ts` |
  | 2351 | `pre` |
  | 3592 | 관문 사슬 끝 `(((959, STAGE_959),) if PLAN >= 961 else ())` |
  | 3780 | 허용 계획 |

  §961 의 `test_precheck_961` 은 문턱 꼴(`x <= 961`, `v <= 961`)이라 계획을 더해도 바뀌지 않습니다.
- **기준**:
  - run `m3p961-cc`: RUN 498·EXPECT 250, 마지막 `V961__S4_018__zsasm.o`, cmd SHA 92d6cb7a.
  - 스테이지 `m3p961-stage`: 902, `replaced` 73·`added` 20, 사전 검사 6, manifest c3eebf3b.
  - 관문 70.
  - 문서: PROVENANCE 1357 행, MODIFICATIONS 892 줄, README 줄바꿈 60·`split('\n')` 61 항목(46 번째 항목 끝 `` `--plan 961` 부터 스테이징됩니다. ``).
  - M4 장부 351.
  - run ID `m3p964-cc`, 스테이지 `m3p964-stage`, `08_build/artifacts/m3p964` 은 없습니다.
- **앞 검증기 기준점**(D246): `verify963` 본문 `scratch/p964/verify963-body-pre964.out`(7c616e3d), ALL OK 26 / 26.

### 964.2 방법(§961·§959 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_ksadopt.py`)
1. **07 기록**(`scratch/p964/write964.py`; 단정을 모두 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 둘 = p02 바이트 그대로.
   - PROVENANCE 두 행(7 칸):
     - K1 `authored`: D024·참고 글 없음·SPARC 전용 새 파일, D237·D277·D278, SCCS 문자열은 원본 자료 바이트, 범위·기호, 파일 SHA, 기록 둘(§963·§964).
     - K2 `authored+nextmach+darwin01`: x86 행과 같은 NeXTMach URL·커밋·`path:line`, Darwin 0.1 tar SHA·`path:line`; 07 x86 파일 경유, `plan 963` 표시 줄, 범위·기호(정적 도우미 0xf0099fc8 포함), `__bss` 4 B CODE+BSS_INFERRED, 파일 SHA, 기록 둘.
   - MODIFICATIONS 두 행(`| 2026-12-04 | `, `plan 964 (D277, D278)`). K2 행에는 이어받은 출처(NeXTMach `addupc`, Darwin 0.1 `nmi_*` 줄, 07 x86 파일)와 SPARC 에 맞춘 바꿈을 적습니다(D013).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 수 60 그대로; 새 경로 둘·`--plan 964` 각 한 번; 앞 토큰 26 개(§961 의 23 + §961 의 새 셋)는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯):
   - 머리 설명 §964 문단, `SPARC_C` 두 항목(964), 상수 `STAGE_961`·`STAGE_961_SHA`(c3eebf3b61432a8ebdc3abd5ac923b19846fcb4fc006b51ba382fb955ed127b5)·`KS964 = {경로: SHA}`.
   - `precheck_964`(`precheck_961` 꼴, 항목 2 × 3 = 6).
   - 사슬 `ts`·`pre`(맨 앞), 관문 `(961, STAGE_961)`(71, 새 `sparc961`), 허용 계획 964.
   - 시험 `test_precheck_964`(80 → 81; 문턱 꼴만, 한 바이트 바꿈은 파일마다 한 번만 나오는 줄로).
3. **스테이지** `m3p964-stage` 예측 904·`replaced` 73·`added` 22, 사전 검사 6. **관문** 71. 셈은 만든 뒤 python 으로 확인합니다.
4. **명령** `m3p964-cc`: `m3p961-cc` 줄(`V961__` → `V964__`, 출력 낱말만) 다음에 §963 p02 네 줄입니다. `-M` 은 그대로이고, 컴파일 줄은 출력만 `V964__S4_019__kern_softint.o`·`V964__S4_020__machdep.o` 로 바꿉니다. RUN 502·EXPECT 252.
5. **실기** `scratch/p964/run964.sh`(§961 꼴; 바꿀 자리 수는 줄마다 python 으로 셈). 돌리기 전에 LOCK 과 gnfsd 를 봅니다.
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-ks-adopt-20261204.json`):
   - 250 객체가 `m3p961-cc` 와 파일째 같고, 명령 0–497 의 상태·로그가 같습니다.
   - 새 객체 둘:
     - 코드 뷰(`m4_sparc_ckd.obj_view(...)[0]`)가 §963 p02 탐침 객체와 같습니다(판정 조건).
     - 파일째 같음과 stab 같음은 예측하지만 기록만 합니다(§959 꼴).
     - `-M`·컴파일 로그가 탐침과 바이트째 같고 stderr 는 빈 것입니다.
     - `m4_sparc_ksm` 의 관문·판정으로 K1 `supported`, K2 `text and data supported, bss unverified` 입니다.
     - 단위 판정(`unit_ok`)은 §959·§961 것을 옮기지 않습니다. 둘 다 `supported is True` 를 요구하는데, K2 는 일부러 `supported=False`·`bss_only_unverified=True` 이기 때문입니다. K1 은 `supported` 와 코드 같음·로그·상태를 요구하고, K2 는 `status == 'text and data supported, bss unverified'` 와 코드 같음·로그·상태와 `__bss` 추론 성공을 함께 요구합니다. 시험에 이 조합의 음성 경우를 넣습니다.
     - 탐침 객체 이름은 `P963p02__K1__kern_softint.o`·`P963p02__K2__machdep.o` 입니다(§961 의 `P960p01__<단위>.o` 꼴이 아님).
   - K2 `__bss`: `zerofill_sparc.analyse`(바꾸지 않음)로 후보·검사 일곱·음성 검사를 얻습니다. `analyse` 는 해를 찾으면 결론(`conclusion`)을 매기지 않고 돌아오므로(`zerofill_sparc.py:186-187`), 새 도구가 겹침 검사를 더한 뒤 `zerofill_sparc.conclude` 로 결론을 매깁니다. 그다음 앞 후보 30 개와의 겹침을 봅니다(§923 기록 `m5-sparc-nstimer-adopt-20261117.json` 666911f2… 의 `bss_others` 29·`summary.bss.candidate` 하나; `m3p961-cc` 의 `__bss` 가 비지 않은 객체 30 개와 같음을 함께 확인). 모두 참이고 `reference-inferred` 일 때만 CODE+BSS_INFERRED 로 적습니다.
   - 07 파일 = p02, PROVENANCE·MODIFICATIONS·README·D277/D278 행, 스테이지·관문을 봅니다.
   - **M4 장부** 351 → 366(python 셈). 이름 15 개 = K1 2(OBJECT_MATCH) + K2 13(CODE+BSS_INFERRED). 정적 도우미 0xf0099fc8 은 원본에 기호가 없어 이름 장부에 들지 않으며, 주소로 따로 적습니다. 등급별 셈(OBJECT_MATCH 353·CODE+BSS_INFERRED 13)을 함께 적습니다. M4 에서 CODE+BSS_INFERRED 는 처음입니다.
7. **시험** `test_m4_sparc_ksadopt.py`.
   - **회귀**: 96 + §961 반영 비교 = 97. `scratch/p961/regress.py` 를 `scratch/p964/regress.py` 로 옮기고 다음을 바꿉니다.
     - 일 하나와 97 단정을 더합니다.
     - 출력 `scratch/p964/re%d.json`, 기준 `scratch/p961/re%d.json`, plan 925 의 `p930` 은 `scratch/p961/re925.json`.
     - 종료 코드는 `ALL True 97` 이 아니면 1 입니다.
     - 도구 칸 차이는 `stage_sparc.py` 만 허용합니다.
     - plan 925 예외는 문서 넷이 §961 기준과 모두 달라야 예측대로입니다(07 기록을 쓴 뒤 돌림).
   - **독립 검증** `scratch/p964/verify964.py`: 프로젝트 도구를 들여오지 않습니다. 다음을 확인합니다.
     - 새 객체 둘의 재배치를 직접 풀어 고정 자리에서 원본과 같음.
     - `__bss` 자리를 HI22/LO10 에서 따로 풀어 0xf0131498 하나.
     - 앞 후보 30 과 겹치지 않음.
     - 250 객체 파일째 같음.
     - 07 파일·문서 행·스테이지·관문·장부 366.
   - **앞 검증기**(D246): verify963 본문만 돌립니다. 예측: "07 git status unchanged; 10_tools = before + the two new files" 검사 하나만 OK → BAD, `FAILURES 25 / 26`. 07 에 새 파일 둘, 10_tools 에 새 도구 둘이 생기기 때문입니다. 계획 접두 검사는 §963 절 뒤에 §964 가 붙어도 참입니다.

### 964.3 하지 않는 것
- 07 본 트리 변경, 다른 단위, x86·m68k 컴파일, 링크, 커밋·push. `zerofill_sparc.py`·`m4_sparc_ksm.py` 와 앞 기록은 바꾸지 않습니다.

### 964.4 교차검토(codex, 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
codex 의 주장을 파일을 열거나 python·명령으로 다시 확인했습니다(`scratch/p964/_selfcheck.out`, `scratch/p964/_codexcheck.out`). 내 오류부터 적습니다.

내 오류:
1. 963.5 와 D278 의 질문에서 K2 의 등급 선례를 "D188 꼴" 이라 적었습니다. K2 는 참조 6 에 음성 검사가 잡히는 `reference-inferred` 이고, D188 은 단일 참조(`reference-inferred-single`)의 확장입니다. 선례는 D221·D224 꼴이며, 분류(CODE+BSS_INFERRED)는 같습니다(964.1 에 적음).
2. 초안에 K2 의 단위 판정을 적지 않았습니다. 앞 도구의 `unit_ok` 는 `supported is True` 를 요구하므로 그대로 옮기면 K2 는 반드시 거부됩니다.
3. `zerofill_sparc.analyse` 가 성공하면 결론을 매기지 않는다는 것을 적지 않았습니다.
4. MODIFICATIONS 행에 이어받은 출처를 적는다는 것을 빠뜨렸습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 바뀔 옛 줄은 311·2350·2351·3592·3780 다섯; `overlay_kind`·`OVLFROM` 은 바꿀 필요 없음 | `_facts.out` 의 다섯 줄 내용; `stage_sparc.py:2286-2303` 열람(`SPARC_C` 의 `.c` 는 첫 계획 번호로만 갈림) | ✅ 채택 |
| 2 | 904·73·22·사전 검사 6·관문 71 | `precheck_961`(`stage_sparc.py:3445-3459`)이 파일마다 셋을 만듦; 관문 사슬 3586-3592; python 셈은 만든 뒤 다시 확인 | ✅ 채택 |
| 3 | 옛 시험 가운데 계획을 더해 깨지는 끝자리 단정 없음 | `test_stage_sparc.py:3613`·`3617` 이 문턱 꼴임을 열람; §961 에서 3541·3545 를 문턱 꼴로 고친 기록(961.5) | ✅ 채택 |
| 4 | RUN 502·EXPECT 252; 탐침 출력 이름은 `P963p02__K1__kern_softint.o`·`P963p02__K2__machdep.o`; `-M` stdout 은 `kern_softint.o:`·`machdep.o:` 로 시작 | `_facts.out` 의 p02 EXPECT 두 줄; `m4p963-sparc-p02/out/_log/00.out` 첫 줄 `kern_softint.o:`; 셈은 도구 시험에서 단정 | ✅ 채택: 964.2 의 6 |
| 5 | 코드 뷰 같음을 조건으로, 파일·stab 같음은 기록만 하는 것이 §959 꼴; stab 131·901 | `m4_sparc_usadopt.py:244-248` 열람; python `macho_obj.parse` 의 stab 수 131·901 | ✅ 채택 |
| 6 | 앞 `__bss` 후보 목록은 완전함(925–961 반영 run 마다 `__bss` 가 비지 않은 객체 30) | 내가 `m3p961-cc` 의 250 객체를 읽어 `__bss` 가 비지 않은 것 30 = §923 `bss_others` 29 + `L2_338__ns_timer.o` 임을 셈(`_codexcheck.out`); §923 뒤 기록 가운데 CODE+BSS_INFERRED 분류는 없음(`_selfcheck.out`). 다른 run 들은 내가 따로 읽지 않음 | ⚖️ 부분 채택: 마지막 run(`m3p961-cc`) 기준으로 확인했고, 그것을 반영 비교의 조건으로 넣음 |
| 7 | D188 이 아니라 D221·D224 꼴; `analyse` 는 성공 시 결론을 매기지 않음; §923 기록 SHA 666911f2… | `_bss_probe.out`(참조 6, 검사 일곱 참, 음성 검사 잡힘); `zerofill_sparc.py:183-187` 열람(성공 경로는 `checks` 만 넣고 돌아옴); `DECISIONS.md` D188·D224 행 열람; `sha256` 출력 | ✅ 채택(내 오류 1·3) |
| 8 | M4 장부 351 → 366, 이름 단위(§946 은 "이름 224 개, 자리 210") | 반영 기록 아홉의 `m4_ledger` 를 python 으로 읽음(§946 note 의 "224 symbol names at 210 places", §961 의 이름 8) | ✅ 채택 |
| 9 | verify963 본문은 이 절 뒤 `FAILURES 25 / 26`(git status 검사 하나만) | 본문 검사들을 열람: 얼린 탐침 run·객체·후보·원본·시험 출력·`m4_sparc_ksm.py` SHA·계획 접두(덧붙임 허용)를 봄. codex 의 메모리 모의는 증거로 쓰지 않음; 실제 실행으로 확인 | ✅ 채택(예측; 실측은 964.5) |
| 10 | 회귀 96 + 961 = 97; `scratch/p961/re961.json` 없음 → 기록으로 대신; plan 925 예외는 문서 넷이 모두 달라야 함 | `scratch/p961/regress.py:38·72-79·87` 열람; `re961.json` 없음; python: re925 와 지금 파일 비교 → DECISIONS 만 다름 | ✅ 채택 |
| 11 | README 앞 토큰 26 개 모두 한 번, 줄바꿈 60·분할 61 | python: `TOK23 + NEW3` 26 개 모두 한 번, 새 토큰 셋 0 번(`_selfcheck.out`) | ✅ 채택 |
| 12 | K2 종류 `authored+nextmach+darwin01`; 고지 둘 유지; NeXTMach HEAD f6bdb9c3…; D030 예외 해당 없음; MODIFICATIONS 에 출처를 적을 것 | `PROVENANCE.tsv:601` 열람; 후보 14·23·66 줄 열람; `git -C 01_resources/upstream/nextmach rev-parse HEAD` 출력 f6bdb9c3268f…; Darwin `machdep.c:110-111`·NeXTMach `machdep.c:1545-1568` 원문 열람 | ✅ 채택(내 오류 4) |
| 13 | 앞 도구의 `unit_ok` 를 그대로 옮기면 K2 가 거부됨; 조합 조건과 음성 시험이 필요 | `m4_sparc_c3adopt.py:104-105`·`m4_sparc_usadopt.py:110` 열람(`supported is True`); `m4_sparc_ksm.py` 의 `judge` 는 K2 를 `supported=False` 로 돌려줌 | ✅ 채택(내 오류 2): 964.2 의 6 |

### 964.4b 고지 공백(D279, 2026-12-04)
- **발견**: 07 기록 스크립트를 쓰려고 07 x86 `machdep.c` 와 K2 후보를 맞대다가, 후보의 고지 블록에서 줄 끝 공백 넷이 빠진 것을 찾았습니다(NeXT 고지 첫 줄 `/* ` → `/*`, APSL 고지 ` * ` 세 줄 → ` *`). 07 x86 파일 10·23·31·39 줄과 NeXTMach `mk-108.1/next/machdep.c:1`·Darwin 0.1 `kernel/machdep/i386/machdep.c:5·13·21` 에는 공백이 있습니다(python 으로 확인). 내 §963 후보 작성 때 생긴 것으로 보며, 내 오류입니다.
- **결정 D279**: "공백 넷 되살려 넣음". K2 의 07 글은 `scratch/p964/machdep.c`(a94475ce, 274 줄)입니다. p02 와는 14·27·35·43 줄 끝 공백만 다르고, 고지 블록 14–45 줄은 07 x86 파일 10–41 줄과 바이트째 같습니다(python 단정).
- **방법에 미치는 것**:
  - 964.2 의 1: K2 의 07 파일 = `scratch/p964/machdep.c`(p02 가 아님). K1 은 p02 그대로입니다.
  - 964.2 의 2: `KS964` 의 K2 SHA 는 a94475ce… 입니다.
  - 964.2 의 6: K2 객체는 p02 탐침 객체와 코드 같음이 조건이고, 파일째 같음·stab 같음은 기록입니다(주석 안 공백이라 같을 것으로 예측). 07 K2 = p02 + 공백 넷임을 단정합니다.
  - PROVENANCE·MODIFICATIONS 의 K2 행에 이 차이를 적습니다.

### 964.5 결과(2026-12-04; 기록 `09_validation/reconstruction/m4-sparc-ks-adopt-20261204.json`, SHA 455a47aa; `verify964` ALL OK 38 / 38)
내 오류(먼저): 계획 단계의 오류는 964.4 에, 고지 공백은 964.4b 에 적었습니다. 코딩 중에는 둘입니다. (1) 반영 도구 첫 글의 `neighbours` 식이 꼬여 있어(아래 이웃을 고르는 조건에 위 이웃까지 섞임) 실행 전에 따로 함수로 고쳤습니다. (2) 독립 검증기 첫 글의 `__bss` 검사 하나가 늘 참인 식(`all(V == Z[2] for V in [Z[2]])`)이었습니다. 실행 전에 재배치 여섯의 목표값이 객체 `__bss` 시작인지를 실제로 보도록 고쳤습니다.
- **07**:
  - SPARC 덮어쓰기 새 파일 `07_kernel/v183.34/sparc/src/machdep/sparc/kern_softint.c` = §963 p02 그대로(d522f97d).
  - `.../machdep.c` = p02 에서 고지 네 줄의 줄 끝 공백만 되살린 글(a94475ce; D279; 고지 블록 14–45 줄 = 07 x86 10–41 줄).
  - PROVENANCE 1357 → 1359(`authored`, `authored+nextmach+darwin01`; NeXTMach URL·커밋·`path:line`, Darwin 0.1 tar SHA·`path:line`), MODIFICATIONS 892 → 894, README 46 번째 항목 끝 한 문장(줄바꿈 60 그대로).
- **`stage_sparc.py`** 3797 → 3824 줄(바뀐 옛 줄 다섯: 311·2350·2351·3592·3780), `SPARC_C` 61, `precheck_964`(항목 여섯). 시험 80 → 81 OK.
- **스테이지** `m3p964-stage`(904, `replaced` 73·`added` 22, 사전 검사 6/6), **관문** 71(새 `sparc961`, 모두 참).
- **run** `m3p964-cc`(RUN 502·EXPECT 252): 상태 모두 0, 지문 앞 = 뒤 = §963 p02 뒤.
- **반영 비교**(새 도구 `m4_sparc_ksadopt.py`, 시험 7 OK; 두 번 같음): 받아들임 열쇠 열하나 모두 참.
  - 250 객체가 `m3p961-cc` 와 파일째 같고 명령 0–497 의 상태·로그도 같습니다.
  - 새 객체 둘이 p02 탐침 객체와 코드 뷰가 같고, 기록으로 적은 파일째 같음도 참입니다(stab 131·901 같음; K2 의 고지 공백은 객체에 영향 없음). `-M`·컴파일 로그가 탐침과 바이트째 같고 stderr 는 빈 것입니다.
  - K1 `kern_softint`: supported(OBJECT_MATCH).
  - K2 `machdep`: 텍스트·자료 지지(L1 NOT_MATCH, 사유 `__DATA,__bss: unverified` 하나). `__bss` 는 §825 방법으로 참조 6(HI22 셋·LO10 셋)에서 [0xf0131498, 0xf013149c) 하나로 정해지고, 검사 일곱 참, 음성 검사 잡힘, 앞 후보 30 과 겹침 없음(이웃 `vol` 아래·`generalFuncs` 위)으로 `reference-inferred` → **CODE+BSS_INFERRED** 입니다.
  - `m3p961-cc` 에서 `__bss` 가 비지 않은 객체 30 이 §923 기록의 후보 30 과 같습니다.
  - **SPARC M4 장부 351 → 366**(이름 15: K1 2 OBJECT_MATCH, K2 13 CODE+BSS_INFERRED; 등급별 OBJECT_MATCH 353·CODE+BSS_INFERRED 13; 이름 없는 정적 도우미 0xf0099fc8 은 주소로 따로 적음). M4 에서 CODE+BSS_INFERRED 는 처음입니다.
- **회귀** 97 건 모두 OK(`ALL True 97`, 종료 코드 0; 도구 칸 차이 `stage_sparc.py` 49 건, 없음 48 건; plan 925·929 예외는 예측대로).
- **독립 검증** `scratch/p964/verify964.py`(9ec9d4dd): 프로젝트 도구 없이 다음을 확인했습니다. 결과는 ALL OK 38 / 38 입니다.
  - 명령 줄을 따로 다시 만들어 맞댐.
  - 250 객체 파일째 같음, 로그 0–497 같음.
  - 새 객체 재배치 134 개를 직접 풀어 원본과 같음.
  - 원본 `sethi`/`or` 낱말에서 `__bss` 자리 0xf0131498 하나, 원본 zero-fill 안·기호 없음·앞 후보 30 과 겹침 없음.
  - 07 파일·문서·스테이지·관문·`stage_sparc.py` 바뀐 줄·장부·시험·회귀·git status·계획 접두.
- **앞 검증기**(D246): verify963 본문이 예측대로 git status 검사 하나만 OK → BAD, `FAILURES 25 / 26`.
- **한계**: SPARC 컴파일만입니다(링크·부팅 없음). `kern_softint.c` 는 원본 바이트에서 쓴 재구성이고, `machdep.c` 는 07 x86 글을 SPARC 바이트에 맞춘 것입니다. 두 파일로 나눈 것은 단서이며 원래 객체 경계의 증거가 아닙니다. K2 의 `__bss` 4 B 는 내용으로 맞댈 수 없고 자리는 참조로 추론한 것입니다.
- **다음**: 사용자 결정 D280 으로 여쭙니다. 남은 SCCS 묶음 후보(§962)는 `in_cksum` 구간 2,412 B, `zs` 8,132 B, `scsi_control` 21,124 B 입니다. §959–§964 는 커밋하지 않았습니다.

## 965. SPARC M4: `in_cksum` 구간(행 sparc-283) 바이트 탐침(D280, 2026-12-04)
목표: §962 의 SCCS 묶음 후보 `in_cksum` 구간을 원본 바이트에서 쓴 C 한 파일로 탐침 자리에서만 바이트 맞댑니다. 07 은 바꾸지 않고, 받아들임은 따로 사용자 결정으로 합니다. 앞 검증기 기준점은 verify964 본문(`scratch/p965/verify964_body.py`, 출력 `scratch/p965/verify964-body-pre965.out`, a21c676e, ALL OK 37 / 37)입니다.

### 965.1 사실(python; 묶음 `scratch/p965/_group.out`, 항목 `_entries.out`, 참조·문자열 `_facts2.out`, 자료 배치 `_facts3.out`·`_facts4.out`, 행 `_facts5.out`, 기호 `_facts6.out`·`_facts7.out`, 수 `_nums.out`, 원본 풀이 `_dis1.out`·`_dis2.out`)
- §962 묶음 4(`@(#)in_cksum.c 5.9 …` 뒤 자료 구간 [0xf01134e8, 0xf0117050))의 텍스트 [0xf0099020, 0xf009998c) 2,412 B 는 그 자료를 참조하는 항목 여덟(1,580 B)을 감싸는 구간이며, 그 안의 항목은 열넷입니다. 같은 M2 행 sparc-283 은 [0xf0099020, 0xf0099a24) 2,564 B(641 명령)이고, 끝의 `_map_addr_to_map`(152 B)은 공통 기호와 상수만 쓰고 묶음 자료는 참조하지 않습니다. 이 절의 단위는 행 sparc-283 전체로 합니다.
- **텍스트**: 이름 14(`_not_serviced` 60, `_addintr` 216, `_remintr` 232, 이름 없는 정적 도우미 0xf009921c 96, `_buscheck` 280, `_bp_alloc` 304, `_bp_iom_map` 304, `_iom_init` 404, `_iom_dvma_pteload` 116, `_iom_pteload` 124, `_iom_dvma_unload` 48, `_iom_pteunload` 48, `_iom_ptefind` 36, `_map_addr_to_dvma_pfn` 144, `_map_addr_to_map` 152). 도우미는 원본에 기호가 없고 `_addintr` 에서만 부릅니다(`strcmp`·`printf`·`panic`, 가칭 `addioname`).
  - 아래 이웃 `in_cksum`(§953 받아들임, 0xf0098e88 + 408 = 0xf0099020), 위 이웃 `_check_cpu_subtype`(§950 `kern_machdep`, 0xf0099a24).
- **자료** [0xf0113538, 0xf0117050) 15,128 B.
  - `in_cksum` 자료(0xf01134e8, 76 B) 끝 0xf0113534 뒤 4 B 는 0 입니다(8 B 맞춤 자리). 마지막 문자열 끝은 0xf011704a 이고 그 뒤 6 B 는 0, 다음은 `kern_softint` 자료 0xf0117050(§964).
  - 외부 자료 기호 65: `_busname_ovec`·`_svec`·`_vvec`·`_vec`(문자열 "onboard "·"SBus "·"VME "·빈), 표 59(`_olvl1`–15, `_slvl1`–7, `_vlvl1`–7, `_xlvl1`–15, `_level1`–15; 각 240 B = 24 B × 10), `_vectorlist`, `_dvma_incoherent`(값 0). 표 낱말 가운데 0 이 아닌 것은 `_xlvl1[0]` = `_softint`, `_xlvl12[0]` = `_process_aflt` 둘뿐입니다.
  - 자료 안의 포인터 낱말은 61(표·`_vectorlist` 의 자료 포인터 59, 함수 포인터 2)이므로 객체 `__data` 에는 재배치가 있고, 객체 바이트를 원본과 그대로 맞댈 수 없습니다(965.2 의 자료 판정).
  - `_vectorlist` 는 324 B(81 낱말: 0, `level1`–15, 0, `xlvl1`–15, 0, `olvl1`–15, 0, 0, `slvl1`, `slvl2`, 0 과 `slvl3`–7 이 번갈아, 0 넷, `vlvl1`, `vlvl2`, 0 과 `vlvl3`–7 이 번갈아, 0 셋). `addintr`·`remintr` 는 벡터 번호가 79 보다 크면(부호 없는 비교) `panic` 하므로, 80 낱말 배열 + 맞춤 0 인지 81 낱말인지는 바이트로 갈리지 않습니다(처리기 인자가 0 이면 두 함수 모두 이 검사 전에 돌아감).
  - 인쇄 가능 문자열 21 가운데 셋은 `_busname_ovec`·`_svec`·`_vvec` 이고(`_busname_vec` 는 0 낱말 하나; 빈 문자열 배열인지 0 포인터인지는 바이트로 갈리지 않음), 이름 없는 문자열은 18 입니다(이 구간의 처음 0xf0113538 "Level %d %sinterrupt not serviced\n", 그리고 `addintr`·`remintr`·도우미·`bp_iom_map`·`iom_init`·`iom_pteload`·`map_addr_to_dvma_pfn` 의 것). 문자열 차례가 함수 차례와 같습니다(한 파일 가설의 단서; 증명 아님).
- **`__bss`**: §944 꼴 레지스터 훑기(어림 방법)로는 이 행에서 `__bss` 로 가는 참조가 없습니다(참조 절은 `__data`·`__common` 과 상수뿐). 탐침 관문이 `__bss` 절을 막으므로 컴파일 결과로 다시 확인됩니다.
- **바깥 참조**: 공통 `_ioptes`·`_iopbmap`·`_sbusmap`·`_bigsbusmap`·`_mbutlmap`·`_phys_iopte`·`_dvmamap`·`_kernel_pmap`·`_first_page`, 다른 객체의 자료 `_vac`·`_cache`·`_shm_alignment`·`_mod_info`(+52), 그리고 `_DVMA`(원본의 ABS 기호 0xfff00000; 스테이지의 SPARC 소스에는 정의가 없음 → 링크 의무로 적음). 자료 초기값의 바깥 이름 `_softint`·`_process_aflt`. 파일 안 호출은 도우미·`iom_ptefind`·`iom_dvma_pteload`·`map_addr_to_dvma_pfn`. 호출 바깥 이름: `.rem`·`printf`·`panic`·`blkclr`·`strcmp`·`pmap_getpte`·`bustype`·`spl6`·`splx`(= `_spln` 같은 주소)·`rmalloc`·`rmget`·`pmap_vacflush`·`pmap_enter_dev`·`kalloc`·`rminit`·`iommu_set_base`·`iommu_set_ctl`·`iommu_flush_all`·`iommu_addr_flush`.
- 스테이지 `m3p964-stage` 에는 `sys/map.h` 가 없습니다(`struct map`·`struct mapent` 는 파일 안 가칭 정의). `struct buf` 의 `b_flags` 0·`b_bcount` 20·`b_un` 32·`b_proc` 44 는 스테이지 `bsd/sys/buf.h` 와 원본 오프셋이 같습니다.
- 받아들인다면 M4 장부 366 → 380(이름 14; 도우미는 주소로 따로 적음).

### 965.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_icm.py`, 시험 `test_m4_sparc_icm.py`; §963 반복 꼴, 단위 하나)
1. **후보 p01** `scratch/p965/iter/p01/intr_iom.c`(원본 바이트에서 쓴 프로젝트 글, D024·D237; 파일 이름·구조체·필드·도우미 이름은 가칭). 정의 차례는 자료 차례를 따릅니다: `not_serviced`, `busname_*`, 표 59, `vectorlist`, `addintr`, `remintr`, `addioname`(static), `buscheck`, `bp_alloc`, `dvma_incoherent`, `bp_iom_map`, `iom_init`, `iom_dvma_pteload`, `iom_pteload`, `iom_dvma_unload`, `iom_pteunload`, `iom_ptefind`, `map_addr_to_dvma_pfn`, `map_addr_to_map`. 표와 `vectorlist` 의 초기값 글은 원본 바이트에서 python 으로 만듭니다(손으로 옮기지 않음). 공통 변수는 IOMMU 쪽 일곱을 이 파일의 잠정 정의로, 나머지는 `extern` 으로 둡니다(어느 쪽이든 관문은 원본 이름의 COMMON 이면 받음).
2. **탐침 자리** `src/machdep/sparc/intr_iom.c`(스테이지 m3p964 에 없음). 스테이지는 `m3p964-stage`(목록 SHA 고정)를 복사하고 이 파일 하나만 더합니다(더한 것이 정확히 하나, 바탕 파일 모두 그대로 단정).
   - 명령: §963 과 같이 x86 G1X(`08_build/runs/tools/m3p809-g1x.cmd`, SHA 고정)의 `machdep.c` 줄(L2_342)에 `sparc_x_line` 을 적용하고 `-c` 소스만 옮기며, `-M` 줄은 그 줄에서 만듭니다. 출력 `P965pNN__I1__intr_iom.o`, 한 run `m4p965-sparc-pNN`(2 명령). 지문 기준은 `08_build/artifacts/m3p964/tools-post.txt`.
3. **판정**(두 번 같음).
   - 원본 확인: `O.extent` 는 쓰지 않습니다(도우미를 덮어 `_remintr` 를 328 로 냄). 함수 자리는 원본 기호 주소와 965.1 의 크기 목록으로 맞추고(도우미 자리에 원본 기호 없음 포함) 이어짐과 두 이웃을 단정합니다. 자료 구간 앞 4 B·뒤 6 B 가 0 이고, 문자열 21 과 `busname_*` 내용이 제자리이며, 자료 기호 65 가 모두 외부인지 봅니다.
   - 관문: MH_OBJECT·SPARC; 절은 `__text`·`__data` 둘뿐(`__bss` 없음); `__text` 2,564; `__data` 는 15,122 이상 15,128 이하(양끝 포함, 범위로 검사); 텍스트 정의 = 원본 이름 14 의 상대 자리(외부) + 국소 `_addioname`(0xf009921c 자리); 자료 정의 = 원본 기호 65 의 상대 자리(외부, 원본에서 python 으로 만든 목록); 그 밖은 외부 미정의(값 0) 또는 원본 이름의 외부 COMMON; 이름 중복 없음. 공통 이름 집합은 기록만 합니다.
   - 자료: §963 의 `data_check`(객체 바이트 = 원본 앞부분)는 재배치가 있는 자료에서 틀리므로 쓰지 않습니다. 새 검사는 `__data` 재배치 필드 밖의 바이트가 원본 앞부분과 같고, 재배치 필드는 L1 의 `__DATA,__data` 절 결과(바이트 차이 0, 참조 `differs` 0, `unverified` 0)로 보며, 덮지 않은 끝 바이트는 0 인지 따로 적습니다. 문자열 18·`busname_*` 셋의 자리도 봅니다.
   - L1: 자리 `__text` 0xf0099020·`__data` 0xf0113538, 텍스트는 기호로(§958 꼴). L1 은 자료 절 전체(재배치 필드 포함)를 맞대고, 바깥 기호가 원본에서 ABS 이면 `abs_symbol` 로 풉니다(`_DVMA`). OBJECT_MATCH(객체 사유 없음, 함수 15 MATCH, 함수 자리 정확, 텍스트·자료 모두 바이트·참조 차이 0)이고 위 자료 검사가 참이면 지지입니다.
   - 한 파일 가설: 문자열과 초기값 있는 전역의 내보내기 차례가 원본과 같을지는 컴파일러가 정합니다. 맞지 않으면 실제 기호·문자열 자리, 맞춤, 재배치, 다른 곳을 기록하고 "가설 실패" 로 둡니다(원본 파일 경계의 증거로 쓰지 않음).
   - 관문에 걸려도 컴파일되면 L1 진단을 적습니다.
4. **되풀이**: 맞지 않으면 함수마다 다른 낱말을 풀어 고쳐 다음 pNN 으로 돌립니다(최대 8; `scratch/p965/iter.tsv`). 8 번 안에 맞지 않으면 멈추고 여쭙니다.
5. **기록** `09_validation/reconstruction/m4-sparc-icm-965-20261204.json`(마지막 반복), **독립 검증** `scratch/p965/verify965.py`(자료 재배치를 직접 풀고, 바깥 기호는 원본의 SECT 와 ABS 둘 다에서 찾음). 앞 검증기는 D246 대로 verify964 본문만 돌립니다. 예측: 07·10_tools 의 git status 를 보는 검사 하나만 OK → BAD(새 도구 둘), `FAILURES 36 / 37`. 07 과 앞 도구가 그대로이므로 회귀는 돌리지 않습니다(§963 과 같음).

### 965.3 하지 않는 것
07·PROVENANCE·MODIFICATIONS·README·`stage_sparc.py` 는 바꾸지 않습니다. 원본 파일 경계·파일 이름은 정하지 않습니다(문자열 차례와 행은 단서). 링크·부팅은 하지 않습니다.

### 965.4 교차검토(codex, 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. §963 `data_check` 는 재배치 없는 원본 바이트와 그대로 맞대므로 포인터 61 이 있는 이 자료에서 틀림 | `m4_sparc_ksm.py:132-139`(앞부분 `==`), `verify964_body.py:150` "no data relocations" 를 열어 봄; `_facts2.out` 의 포인터 61; `l1_sparc.py:244-289` 가 자료 절도 재배치 필드 밖 바이트와 필드를 맞댐을 읽음 | ✅채택: 자료 판정을 965.2 처럼 바꿈(내 초안 오류 1) |
| 2. 수치는 맞고 이름 없는 문자열은 21 이 아니라 18 | python(`_codexcheck.out`): 인쇄 가능 21, `busname` 셋, 이름 없는 18 | ✅채택(내 초안 오류 2) |
| 3. 행 전체는 일관된 단위; 2,412 B 는 참조 항목 여덟(1,580 B)을 감싸는 구간 | python(`_codexcheck.out`): 행 항목 15, 묶음 4 참조 8, 1,580 B, 구간 안 항목 14, 2,412 B | ✅채택(내 초안 오류 3: "참조 함수만 센 것" 은 틀림) |
| 4. `vectorlist` 배치는 맞고 80/81 은 미정; `__bss` 없음은 어림 훑기 범위 안에서만 | `_facts4.out`, `_dis1.out` 의 `subcc %i1,0`·`be` 가 79 검사보다 앞섬을 읽음; `facts965.py` 는 어림 훑기 | ✅채택(문구 보강) |
| 5. 바깥 참조에 `_softint`·`_process_aflt` 더하고 파일 안 호출 목록 정정 | `_facts7.out`(두 표 낱말의 기호), `_dis1.out`·`_dis2.out` 의 call 대상 | ✅채택 |
| 6. `O.extent` 를 그대로 쓰면 안 되고 `__data` 범위는 양끝 포함으로; COMMON 기록은 소유를 증명하지 않음 | `m4_sparc_ksm.py:96-139`(크기는 튜플 멤버십); 초안이 이미 크기 목록을 씀 | ✅채택: 범위 검사·`O.extent` 불사용을 명시. `O.extent(0xf0099134)` = 328(= 232 + 96, 도우미까지 덮음), `O.extent(0xf009921c)` = `None` 을 직접 돌려 확인(`scratch/p965/_extent.out`) |
| 7. `_DVMA` 는 ABS; L1 은 `abs_symbol` 로 풀지만 verify964 의 해석기는 SECT 만 봄; L1 은 자료 절 전체를 봄 | `l1_sparc.py:108-119`(`extern-abs`), `verify964_body.py` 의 기호 수집이 SECT 만임을 읽음; `_facts6.out` 의 `_DVMA ABS` | ✅채택: verify965 가 ABS 도 풂 |
| 8. 한 파일 자료 차례는 가설일 뿐; 실패하면 기록하고 경계 증거로 쓰지 말 것 | 초안 965.1 이 이미 "단서; 증명 아님"; 컴파일러 동작은 내가 확인하지 않음 | ✅채택(기록 방법을 965.2 에 적음) |
| 9. verify964 본문 예측 36/37 이 그럴듯함(codex 가 git status 를 가로채 흉내냄) | 흉내는 증거가 아님; 기준점 출력 `verify964-body-pre965.out` ALL OK 37/37 만 내가 돌린 것 | ⏭️미검증: 실제 실행으로 확인함(965.5) |

계획 단계의 내 오류: 위 1·2·3. 963.2 를 베끼면서 자료 재배치가 있는 경우를 따지지 않았습니다.

### 965.5 되풀이 결과와 관문 고침(D281; 고침은 코딩 전 계획, 2026-12-04)
- **되풀이 p01–p08**(`scratch/p965/iter.tsv`, 비교 `scratch/p965/cmp-pNN-1.json`, 나란히 풀이 `scratch/p965/side-pNN_*.out`): 마지막 p08(`scratch/p965/iter/p08/intr_iom.c`, SHA 앞 8 자리 65791766)은 텍스트 L1 OBJECT_MATCH(함수 15 모두 MATCH, 바이트·참조 차이 0), 자료 판정 통과(재배치 필드 밖 앞부분 같음, L1 자료 절 같음, 재배치 61)이고, 두 번 비교가 같습니다(`cmp-p08-1.json`·`cmp-p08-2.json`). 관문에서 걸린 것은 자료 정의 하나뿐입니다: p02 에서 넣은 가칭 `static int iom_unused = 0;` 이 `__data` 14908 자리에 국소 기호 `_iom_unused` 를 만듭니다(`scratch/p965/_p08_defs.out`: 외부 정의 65 같음, 더한 것 그 하나, 빠진 것 없음, 텍스트 정의 15 같음).
- 바이트가 정한 글꼴(가칭 이름): `buscheck`·`bp_iom_map` 의 `pte` 포인터와 `for` 안의 `addr` 첫값, `buscheck` 의 `bt != -1` 먼저, `bp_alloc` 의 색·결과 한 변수, `iom_init` 의 블록 안 `size`(`ALLOCMAP`)와 `0xfff00000 + i * MMU_PAGESIZE`, IOMMU 항목을 구조체 `struct iopte` 로(원본이 전역 낱말 읽기를 항목 쓰기 앞에 둠), `bp_iom_map` 의 `v` 를 쓴 뒤 `cache == 0` 이면 `v & ~0x80` 을 다시 씀, `mod_info` 를 구조체 배열로 두고 `->` 로 읽음(원본이 `mod_info` 의 온 주소를 레지스터에 두고 `[reg+52]` 로 읽음), 두 pteload 의 `pfn <<= 8; pfn |= 2;`, `iom_dvma_pteload`·`iom_dvma_unload` 의 `iopte = &ioptes[…]`.
- **내 오류**: p01 진단에서 이 4 B 를 "숨은 0 낱말" 로만 적었습니다. 같은 바이트는 `_dvma_incoherent` 를 8 B 에 맞춘 것으로도 설명됩니다(앞 문자열 "addioname" 끝 14906, `_dvma_incoherent` 14912 = 8 의 배수). 바이트로는 둘이 갈리지 않습니다.
- **사실**(`scratch/p965/_gap.out`, python): 원본 이미지의 국소 SECT 기호 0(비 stab 기호 4,531); [0xf0116f74, 0xf0116f78) 의 바이트 0, 그 자리 기호 없음; `_facts2.out`(이미지 전체 텍스트의 sethi+simm13 훑기와 파일 자료 절 모든 포인터 낱말, §944 꼴 어림)에 그 4 B 로 가는 참조 0.
- **사용자 결정 D281**(되풀이 8 번째 뒤 여쭘): "관문 고쳐 p08 판정 (Recommended)".
- **고침**(`m4_sparc_icm.py`, 시험 `test_m4_sparc_icm.py`):
  1. 상수 `LOCAL_DATA = 14908`(`__data` 안 상대 자리, 4 B).
  2. `gates` 의 정의 조건: 텍스트 정의는 그대로; 자료 정의 가운데 외부인 것 = 원본 65 목록 그대로; 외부 아닌 자료 정의는 정확히 하나이고 `__data` 의 `LOCAL_DATA` 자리(이름은 가칭이므로 보지 않음); `__bss` 정의와 그 밖 절의 정의는 없음.
  3. `original_facts`: 원본 [`LOCAL_DATA`, +4) 가 0 이고 그 자리에 기호가 없으며, 앞 문자열이 그 앞에서 끝나고 `_dvma_incoherent` 가 `LOCAL_DATA + 4` 에 있음을 단정.
  4. 시험: 국소 자료 정의 없음·둘·다른 자리·외부로 바뀜·`__bss` 에 있음은 모두 실패, 바른 하나는 통과.
  5. 그 밖의 판정(L1, 자료 판정, 절·크기, 이웃)은 그대로입니다. 고친 뒤 이미 있는 p08 객체로 `compare 08` 만 다시 돌립니다(새 컴파일 없음).
- **기록** `09_validation/reconstruction/m4-sparc-icm-965-20261204.json`(p08, 고친 도구, decision `D280`·`D281`). **독립 검증** `scratch/p965/verify965.py`: 기록·후보·스테이지·run·객체 SHA, 객체를 따로 풀어 텍스트 15 함수 자리·크기, 자료 정의(외부 65 + 국소 하나 14908), 자료 바이트를 자기 재배치 평가로 맞대기(SECT 와 ABS 기호 모두 풂), 원본 [14908, +4) 0, 07·앞 기록 그대로. 앞 검증기는 D246 대로 verify964 본문만 돌립니다(예측 `FAILURES 36 / 37`, git status 검사 하나).
- 07 은 바꾸지 않습니다. `_iom_unused` 의 꼴(국소 정적 변수인지 8 B 맞춤인지)은 정하지 않은 채 기록하고, 받아들임은 따로 사용자 결정입니다.

### 965.6 교차검토(codex, 관문 고침 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. "이름 무관" 이면 구멍: L1 은 외부 재배치를 원본 이미지의 같은 이름 기호로 풀 뿐 객체 기호가 정의인지 보지 않으므로, 국소 정의에 원본 이름(예 `_softint`)을 붙이고 외부 재배치를 그리로 돌리면 모두 통과 | `l1_sparc.py:108-113`(이름으로 `img.symbol`·`abs_symbol`)을 열어 봄; p08 객체를 python 으로 풀어 국소 `_iom_unused`(기호 번호 855)를 가리키는 외부 재배치가 `__text` 293·`__data` 61 가운데 0 임을 확인. 반례 실행은 codex 의 것만 있어 내가 돌리지 않음 | ⚖️부분채택: 구멍은 코드로 사실. 관문에 더함: 국소 정의(텍스트 도우미 포함)의 이름은 원본 이미지 기호 이름이 아니어야 하고, 어느 절의 외부 재배치도 국소 정의를 가리키면 안 됨. 반례 통과 주장 자체는 ⏭️(시험으로 대신 확인) |
| 2. 절 맞춤은 보지 않음(맞춤 16 으로 바꿔도 통과) | p08 객체 `__text` align 2, `__data` align 3; python: 0xf0113538 % 8 = 0, % 16 = 8; 0xf0099020 % 8 = 0 | ✅채택: 관문에 "고정 자리가 각 절의 맞춤의 배수" 를 더함(더 엄격해질 뿐) |
| 3. 14908 의 4 B 는 `data_check`(재배치 가림 0)와 L1 자료 절 비교 둘 다 원본 0 과 맞댐 | `m4_sparc_icm.py:147-165`(가림 밖 모든 바이트 `==`)를 읽음; `cmp-p08-1.json` 의 `masked_prefix` true, L1 `__DATA,__data` byte_differences 0·references 61 | ✅사실(설계 변경 없음) |
| 4. "참조 없음" 은 이 훑기가 찾지 못했다는 뜻일 뿐(12 낱말 안 sethi+simm13 짝, 레지스터 복사·색인 주소·정렬 안 된 포인터는 놓침) | `facts965.py:2-4` 머리말이 이미 어림(§944 꼴)이라고 적음; 훑기 줄 33-40·49-55 를 읽음 | ✅채택: 965.5 의 "참조 0" 은 "이 어림 훑기로 0" 으로 읽고 기록에도 그렇게 적음 |
| 5. 965.5 의 수(SHA 65791766, 외부 65, 14908·14912·14906)는 맞음; p08 에서 걸린 관문 항목은 `definitions_ok` 하나 | `sha256sum`(65791766), `_p08_defs.out`, `_gap.out` 을 내가 만든 것; `cmp-p08-1.json` 관문(그 밖 모두 true) | ✅사실 |
| 6. 시험 8 통과 | `scratch/p965/test_icm.out`(고치기 전) | ⏭️ 고친 뒤 다시 돌림 |

이 교차검토로 고침에 더하는 것: (a) 국소 정의 이름이 원본 기호 이름과 겹치지 않음, (b) 국소 정의를 가리키는 외부 재배치 없음, (c) 고정 자리가 절 맞춤의 배수. 시험에 이 셋의 실패 경우를 더합니다.

### 965.7 결과(2026-12-04; 07 불변)
- **기록** `09_validation/reconstruction/m4-sparc-icm-965-20261204.json`(SHA 앞 8 자리 3a395065; 965.5·965.6 대로 고친 도구로 p08 객체를 다시 판정, 새 컴파일 없음): 지지(`supported`). 전역 검사 다섯 참, run `m4p965-sparc-p08` 2 명령 상태 0, 관문 모두 참(`definitions_ok`·`local_names_ok`·`no_extern_to_local`·`align_ok` 포함), L1 OBJECT_MATCH(함수 15 MATCH; `__text` 참조 172·`__data` 참조 61, 차이 0), 자료 판정 통과(15,122 B, 원본 뒤 6 B 는 0). 고친 뒤 두 번째 비교 `scratch/p965/cmp-p08-3.json` 의 요약이 기록과 같고, 고치기 전 `cmp-p08-1.json` 과 L1·자료·함수 결과가 같습니다(그때 걸린 항목은 `definitions_ok` 하나).
- **시험** 9 OK(`scratch/p965/test_icm-965.5.out`). **독립 검증** `scratch/p965/verify965.py` ALL OK 31 / 31(`scratch/p965/verify965.out`; 자기 Mach-O 읽기와 재배치 평가로 텍스트 172·자료 61 을 원본과 맞대고 ABS `_DVMA` 를 풂). **앞 검증기**(D246) verify964 본문 `FAILURES 36 / 37`(`scratch/p965/verify964-body-post965.out`): 예측대로 07·10_tools 의 git status 검사 하나만 BAD 입니다(새 도구 `m4_sparc_icm.py`·`test_m4_sparc_icm.py`).
- 후보 p08 은 489 줄입니다. 가칭으로 남는 것: 파일 이름 `intr_iom.c`, 도우미 `addioname`, 구조체 `struct map`·`struct mapent`·`struct autovec`·`struct iopte`·`struct modinfo`(앞 13 낱말은 자리 채움)와 필드 이름, `ALLOCMAP`, 정적 `iom_unused`(965.5: 국소 정적인지 8 B 맞춤 `_dvma_incoherent` 인지 바이트로 갈리지 않음). 미정의 `_DVMA` 는 원본의 ABS 기호(0xfff00000)라 링크 의무입니다.
- 받아들인다면 SPARC M4 장부 366 → 380(원본 이름 14, 모두 OBJECT_MATCH 이면 OBJECT_MATCH 367·CODE+BSS_INFERRED 13; 도우미 0xf009921c 는 주소로 따로 적음). 받아들임은 사용자 결정 D282 로 정합니다.

### 965.8 p09: 경고 원인 둘 고침(D283; 코딩 전 계획, 2026-12-04; 07 불변)
- **내 오류**(§966 준비 중 찾음): p08 컴파일의 stderr(`08_build/runs/m4p965-sparc-p08/out/_log/01.err`, 955 B, 11 줄)가 비지 않았습니다. 두 원인 모두 내 글입니다.
  - `ALLOCMAP(map, n)`(p08 57–61 줄): 매크로 인수 이름 `map` 이 몸의 `struct map` 태그까지 바꿔, 379–382 줄의 캐스트가 `(struct iopbmap *)` 같은 꼴이 됩니다(경고 "assignment from incompatible pointer type" 4 줄).
  - `iom_init` 이 `iom_dvma_pteload` 를 정의(396 줄) 전 392 줄에서 부릅니다(암시 `int`; 경고 5 줄과 "In function"·"At top level" 2 줄).
  - 바이트는 바뀌지 않습니다(캐스트·선언은 코드를 만들지 않음). p08 판정을 바꾸지 않지만, 받아들일 글로는 고칩니다(사용자 결정 D283).
- **p09**(`scratch/p965/iter/p09/intr_iom.c`): p08 에서 두 곳만 바꿉니다(python 으로 단정: 다른 줄 그대로).
  1. 매크로 인수 이름 `map` → `m`(57·59·60 줄; `struct map` 은 그대로).
  2. 85 줄 `struct iopte	*iom_ptefind();` 다음에 `void		iom_dvma_pteload();` 한 줄.
- **도구**: `m4_sparc_icm.py` 의 `MAX_ITER` 8 → 9 만 바꿉니다(시험의 범위 밖 예 `'09'` → `'10'`). run `m4p965-sparc-p09`(같은 스테이지 바탕·명령 꼴), 비교 두 번 `scratch/p965/cmp-p09-1.json`·`-2.json`, 기록 `09_validation/reconstruction/m4-sparc-icm-965p09-20261204.json`(§965 기록 `m4-sparc-icm-965-20261204.json` 은 그대로 둠).
- **조건**(모두 참이어야 §966 에서 p09 를 받아들임): §965 판정 `supported`; `-M`·컴파일 stderr 모두 0 B; p09 객체의 코드 뷰(`m4_sparc_ckd.obj_view(...)[0]`: 절 이름·크기·맞춤·바이트·재배치, 디버그 아닌 기호)가 p08 객체와 같음. 파일째 같음과 stab 차이는 기록만 합니다(줄 번호가 한 줄 밀림).
- **검증**: `scratch/p965/verify965b.py`(프로젝트 도구를 들여오지 않음): p08·p09 글의 차이가 위 두 곳뿐, p09 객체의 절 바이트·재배치·디버그 아닌 기호가 p08 객체와 같음, run 상태 0·stderr 0 B, 기록 지지. 앞 검증기(D246)는 verify965 본문만 돌립니다. 예측: `MAX_ITER` 를 바꿔 도구 SHA 가 달라지므로 "record tool SHAs and input SHAs = current files" 하나만 BAD, `FAILURES 30 / 31`.

### 965.9 교차검토(codex, 965.8 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. "바이트는 바뀌지 않습니다" 는 확인 전 단정; 예측으로 두고 같음 조건을 유지할 것 | 965.8 문장을 다시 읽음: 근거 없이 단정함 | ✅채택: 그 문장은 예측으로 읽고, 판정은 코드 뷰 같음 조건으로만 합니다(내 오류) |
| 2. 원인 둘·줄 번호(57–61, 379–382, 85, 392, 396) 맞음; stderr 955 B·11 줄 = 경고 9 + 문맥 2 | python 으로 p08 의 해당 줄과 `01.err` 줄 수·바이트를 직접 찍음 | ✅사실 |
| 3. 고침 둘로 경고가 모두 없어질 것; `void iom_dvma_pteload();`(원형 없음)는 기본 인수 승격을 바꾸지 않음; 매크로는 이것 하나 | 매크로 정의를 python 정규식으로 모두 뽑아 하나임을 확인; 컴파일 결과는 p09 run 으로 확인 | ⚖️: 매크로 하나는 사실, 경고 없음은 run 으로 확인 |
| 4. `obj_view(...)[0]` 은 절 이름·주소·크기·맞춤·깃발·바이트 해시·재배치(외부는 이름, 국소는 절 이름)와 디버그 아닌 기호(값 포함)를 비교; stab 은 [1] 에 값 없이 | `m4_sparc_ckd.py:64-82` 를 읽음 | ✅사실(조건으로 알맞음) |
| 5. verify965 본문 예측 `FAILURES 30 / 31` 맞음(도구 SHA 검사 하나) | 검사마다 읽는 파일을 내가 따져 봄(965.8); 실제 실행은 run 뒤 | ⏭️: 실행으로 확인 |
| 6. 기록의 decision 이 `D280`·`D281` 로 박혀 있어 p09 기록에 D283 이 들어가지 않음 | `m4_sparc_icm.py:412` 를 읽음 | ✅채택: 반복이 `p09` 이면 decision 에 `D283` 을 더함(도구 SHA 는 어차피 바뀜) |

### 965.10 p09 결과(2026-12-04; 07 불변)
- **내 오류**: 실기 스크립트 `scratch/p965/run965.sh` 가 `NN` 을 01–08 로만 받는 것을 965.8 에 적지 않아, 첫 시도가 실기에 닿기 전에 `BAD NN` 으로 멈췄습니다(비교 셋도 지문 파일이 없어 JSON 을 쓰지 않고 멈춤; 출력은 `scratch/p965/failed-p09-try1/` 에 둠). 스크립트의 범위만 01–09 로 넓혀(보존본 `run965.before-965.8.sh`) 다시 돌렸습니다.
- run `m4p965-sparc-p09`: 두 명령 상태 0, `-M`·컴파일 stderr 모두 0 B(경고 없어짐), 지문 앞뒤 같음.
- 기록 `09_validation/reconstruction/m4-sparc-icm-965p09-20261204.json`(SHA 앞 8 자리 6976358f; decision `D280`·`D281`·`D283`): `supported`, 관문 모두 참, L1 OBJECT_MATCH, 자료 판정 통과. 비교 두 번(`cmp-p09-1.json`·`-2.json`)과 기록의 요약이 같습니다.
- p09 객체의 코드 뷰가 p08 객체와 같습니다(`scratch/p965/_p09_check.out`; 파일째는 다르고 stab 1,051 가운데 367 항목이 줄 번호로 다름 — 기록만).
- 시험 9 OK(`scratch/p965/test_icm-965.8.out`). 독립 검증 `scratch/p965/verify965b.py` ALL OK 14 / 14. 앞 검증기 verify965 본문 `FAILURES 30 / 31`(`scratch/p965/verify965-body-post965.8.out`): 예측대로 도구 SHA 검사 하나만 BAD 입니다.
- §966 은 p09(`scratch/p965/iter/p09/intr_iom.c`, 5dee57b4, 490 줄)를 받아들입니다(D282·D283).

## 966. M4-SPARC-36 — D282·D283 반영: `intr_iom.c` 를 SPARC 덮어쓰기 새 파일로, 252 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-04; 실기는 컴파일만, 07 본 트리 불변)

### 966.1 사실(python; `scratch/p966/_facts.out`)
- **받아들일 글**: §965 p09 `scratch/p965/iter/p09/intr_iom.c`(5dee57b4, 490 줄). 탐침 객체 `08_build/runs/m4p965-sparc-p09/out/P965p09__I1__intr_iom.o`(5fa75eda; stab 1,051; `__text` 2,564·`__data` 15,122). 탐침 로그: `-M` stdout 3,180 B, 컴파일 stdout 0 B, stderr 둘 0 B. 기록 `m4-sparc-icm-965p09-20261204.json`(6976358f, supported; decision D280·D281·D283), §965 기록 `m4-sparc-icm-965-20261204.json`(3a395065, p08).
- **07 자리**: `07_kernel/v183.34/sparc/src/machdep/sparc/intr_iom.c`, common 덮어쓰기와 07 본 트리의 같은 경로 모두 없습니다. 탐침 경로와 받아들일 경로가 같습니다(`src/machdep/sparc/`).
- **바탕 run** `m3p964-cc`: RUN 502·EXPECT 252, 마지막 `V964__S4_020__machdep.o`, cmd SHA 0b3cbbce, 주석 줄 1; `intr_iom` 0 번.
- **스테이지** `m3p964-stage`: 904, `replaced` 73·`added` 22, 사전 검사 6, manifest 36381fed(`intr_iom` 없음). **관문** 71(모두 참).
- **`stage_sparc.py`** 3824 줄(0f3a95b2), `SPARC_C` 61(마지막 964), 허용 계획 58 개(끝 957·959·961·964). 바뀔 옛 줄 다섯: 316(`SPARC_C` 끝), 2359(`ts`), 2360(`pre`), 3619(관문 사슬 끝), 3807(허용 계획). 시험 파일 3748 줄, 시험 81.
- **문서**: PROVENANCE 1359 행, MODIFICATIONS 894 줄, README 줄바꿈 60·`split('\n')` 61 항목(46 번째 항목 끝 `` `--plan 964` 부터 스테이징됩니다. ``).
- **M4 장부** 366(OBJECT_MATCH 353·CODE+BSS_INFERRED 13). run ID `m3p966-cc`, 스테이지 `m3p966-stage`, `08_build/artifacts/m3p966`, `m3p966-cc.cmd` 는 없습니다.
- **앞 검증기 기준점**(D246): `verify965b` 본문 `scratch/p965/verify965b.out`(695ee138), ALL OK 14 / 14. Git HEAD `bf2959e6e`(§959–§965 커밋 안 함).

### 966.2 방법(§964 꼴; 단위 하나·OBJECT_MATCH 라 판정은 §959 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_icadopt.py`)
1. **07 기록**(`scratch/p966/write966.py`; 단정을 모두 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 = p09 바이트 그대로.
   - PROVENANCE 한 행(7 칸) `authored`: D024(원본 바이트에서 씀, 참고 글 없음), SPARC 전용 새 파일, D237·D280–D283; 출처 칸 `(none; written from the original bytes)`; 파일·구조체·필드·매크로·정적 이름은 가칭, `__data` 14908 의 0 4 B 는 가칭 국소 정적(D281, 8 B 맞춤 `_dvma_incoherent` 와 바이트로 갈리지 않음); 범위(텍스트 [0xf0099020, 0xf0099a24) 2,564 B 의 이름 14 와 도우미 0xf009921c, `__data` 0xf0113538 15,122 B), 한 파일 단위는 문자열 차례·M2 행에서 온 단서이지 원래 파일 경계의 증명이 아님, `_DVMA` 는 ABS 링크 의무; 파일 SHA; 기록 셋(§965·§965 p09·§966).
   - MODIFICATIONS 한 행(`| 2026-12-04 | `, `plan 966 (D282, D283)`).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 수 60 그대로; 새 경로·`--plan 966` 각 한 번; 앞 토큰 29 개(§964 의 26 + §964 의 새 셋)는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯):
   - 머리 설명 §966 문단, `SPARC_C` 한 항목(`'src/machdep/sparc/intr_iom.c': 966`), 상수 `STAGE_964`·`STAGE_964_SHA`(36381fed11117d16369620646df3f7ed73db3d78051843aa6c88013381a50410)·`IC966 = {경로: SHA}`.
   - `precheck_966`(`precheck_964` 꼴, 항목 1 × 3 = 3).
   - 사슬 `ts`·`pre`(맨 앞), 관문 `(964, STAGE_964)`(72, 새 `sparc964`), 허용 계획 966.
   - 시험 `test_precheck_966`(81 → 82; 문턱 꼴).
3. **스테이지** `m3p966-stage` 예측 905·`replaced` 73·`added` 23, 사전 검사 3. **관문** 72. 셈은 만든 뒤 python 으로 확인합니다.
4. **명령** `m3p966-cc`: `m3p964-cc` 줄(`V964__` → `V966__`, 출력 낱말만) 다음에 §965 p09 두 줄. `-M` 은 그대로, 컴파일 줄은 출력만 `P965p09__I1__intr_iom.o` → `V966__S4_021__intr_iom.o`. RUN 504·EXPECT 253.
5. **실기** `scratch/p966/run966.sh`(§964 꼴; 바꿀 자리 수는 줄마다 python 으로 셈). 돌리기 전에 LOCK 과 gnfsd 를 봅니다. 지문 기준은 `08_build/artifacts/m4p965/p09-tools-post.txt`.
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-ic-adopt-20261204.json`):
   - 252 객체가 `m3p964-cc` 와 파일째 같고, 명령 0–501 의 상태·로그가 같습니다.
   - 새 객체: 코드 뷰(`m4_sparc_ckd.obj_view(...)[0]`)가 p09 탐침 객체와 같음(판정 조건; 파일째 같음과 stab 은 기록만). `-M`·컴파일 로그가 탐침과 바이트째 같고 stderr 는 빈 것. `m4_sparc_icm` 의 관문(965.5·965.6 고침 포함)·자료 판정·L1·판정으로 `supported`.
   - 07 파일 = p09, PROVENANCE·MODIFICATIONS·README·D280–D283 행, 스테이지·관문을 봅니다.
   - **M4 장부** 366 → 380(python 셈): 원본 이름 14, 모두 OBJECT_MATCH; 등급별 OBJECT_MATCH 367·CODE+BSS_INFERRED 13; 도우미 0xf009921c 는 이름 장부에 들지 않고 주소로 따로 적습니다.
7. **시험** `test_m4_sparc_icadopt.py`.
   - **회귀**: 97 + §964 반영 비교 = 98. `scratch/p964/regress.py` 를 `scratch/p966/regress.py` 로 옮기고 일 하나(`m4_sparc_ksadopt.py compare 964`)와 98 단정을 더하며, 출력 `scratch/p966/re%d.json`, 기준 `scratch/p964/re%d.json`(새 일은 기록), plan 925 의 `p930` 은 `scratch/p964/re925.json` 으로 바꿉니다. 도구 칸 차이는 `stage_sparc.py` 만 허용합니다. plan 925 예외는 문서 넷이 §964 기준과 모두 달라야 예측대로입니다(07 기록을 쓴 뒤 돌림). 종료 코드는 `ALL True 98` 이 아니면 1.
   - **독립 검증** `scratch/p966/verify966.py`(프로젝트 도구를 들여오지 않음): 새 객체 재배치를 직접 풀어 고정 자리에서 원본과 같음(텍스트 172·자료 61, ABS `_DVMA`), 252 객체 파일째 같음, 07 파일·문서 행·스테이지·관문·장부 380.
   - **앞 검증기**(D246): verify965b 본문만 돌립니다. 예측: "07: no intr_iom file yet" 하나만 BAD, `FAILURES 13 / 14`(다른 검사는 얼린 p08·p09 run·객체·기록·결정 행을 봄; `stage_sparc.py` 는 그 기록의 도구 목록에 없음).

### 966.3 하지 않는 것
링크·부팅은 하지 않습니다. 커밋은 하지 않습니다(D282 의 "나중에"). 다른 단위는 건드리지 않습니다.

### 966.4 교차검토(codex, 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. ksadopt 의 장부 셈을 옮기면 틀림(OBJECT_MATCH 를 앞 총계에서 시작) — 앞 등급별 셈을 이어 380 = 367 + 13 이어야 함 | `m4_sparc_ksadopt.py:357-370` 을 읽음; §964 기록 `m4_ledger` 를 python 으로 찍음(366, 353/13) | ✅채택: 새 도구는 앞 기록의 `by_grade` 에 새 이름 14 를 OBJECT_MATCH 로 더함 |
| 2. `__bss` 관련(`bss_set_ok` 30 개, zerofill, K1/K2 `unit_ok`)은 버릴 것; `m3p964-cc` 의 `__bss` 가 비지 않은 객체는 31(`machdep` 포함) | python 으로 252 객체를 풀어 31, 그 가운데 `V964__S4_020__machdep.o` 확인; ksadopt `unit_ok`·`bss_classify` 를 읽음 | ✅채택: 받아들임 키에서 `bss_set_ok` 를 빼고, 단위 판정은 ICM `supported` + 코드 뷰·로그·상태·stderr 빈 것 |
| 3. ICM 연결: `original_facts` 는 넷을 풀어 쓰고, `gates` 에 이미지의 모든 비 stab 이름(`image_names`)을 주며, `data_check` 에 재배치와 L1 `__DATA,__data` 를 주고, 출력 이름·명령 번호(새 run 의 502·503)를 맞추고, 기록 검사는 단수 `summary.unit`·`supported`·`p09`·`decision` 으로; 지문 기준 `p09-tools-post.txt` 는 p09 기록 inputs 의 SHA 로 고정 | `m4_sparc_icm.py:321-361`(compare_unit), 395(fp), 412(decision) 를 읽음 | ✅채택(새 도구에 그대로 적용) |
| 4. 회귀에 더할 것은 튜플 `('m4_sparc_ksadopt.py', 'compare', 964)`; 기록 대체가 동작; `stage_sparc.py` 만 바뀌면 그 도구가 든 일 50·없는 일 48(예측); plan 925 는 문서 넷 모두가 `scratch/p964/re925.json` 과 달라야 함(지금은 DECISIONS 만 다름) | `scratch/p964/regress.py:40-139` 를 읽음(일 꼴·`recs`·예외); 50/48 은 실행으로 확인 | ✅채택(튜플 꼴); 50/48 은 ⏭️ 실행으로 |
| 5. 966.1 의 수와 예측(905·73·23·3, 관문 72, RUN 504·EXPECT 253, `V966__S4_021__intr_iom.o`) 맞음; 관문 `sparc964` 는 `PLAN >= 966` 조건 | `_facts.out` 은 내가 만든 것; 관문 조건은 §964 꼴(3619 줄) | ✅사실 |
| 6. verify965b 본문 예측 `FAILURES 13 / 14` 맞음 | verify965b 검사를 내가 따져 봄(966.2 7) | ⏭️ 실행으로 |
| 7. README 앞 토큰 29 = `KSADOPT.TOK26 + KSADOPT.NEW3` | `m4_sparc_ksadopt.py:61-62` 를 읽음 | ✅사실 |

### 966.5 결과(2026-12-04; 기록 `09_validation/reconstruction/m4-sparc-ic-adopt-20261204.json`; `verify966` ALL OK 29 / 29)
내 오류(먼저): 실기 스크립트 `run966.sh` 를 §964 스크립트에서 바꿔 만들 때, `scratch/p964/` 가 두 번 나오는 것을 한 번으로 잘못 셌습니다(단정이 쓰기 전에 잡음). 바꾸는 차례 때문에 머리 주석의 "252 m3p964-cc objects" 가 "m3p966-cc" 로 잘못 바뀐 것은 실행 전에 고쳤습니다(주석만).
- **07**:
  - SPARC 덮어쓰기 새 파일 `07_kernel/v183.34/sparc/src/machdep/sparc/intr_iom.c` = §965 p09 그대로(5dee57b4, 490 줄).
  - PROVENANCE 1359 → 1360(`authored`; 기록 셋), MODIFICATIONS 894 → 895, README 46 번째 항목 끝 한 문장(줄바꿈 60 그대로). 쓰기 도구 `scratch/p966/write966.py`, 보존본 `scratch/p966/*.before966`.
- **`stage_sparc.py`** 3824 → 3849 줄(바뀐 옛 줄 다섯), `SPARC_C` 62, `precheck_966`(항목 셋). 시험 81 → 82 OK.
- **스테이지** `m3p966-stage`(905, `replaced` 73·`added` 23, 사전 검사 3/3), **관문** 72(새 `sparc964`, 모두 참). 예측과 같습니다.
- **run** `m3p966-cc`(RUN 504·EXPECT 253): 상태 모두 0, 지문 앞 = 뒤 = §965 p09 뒤.
- **반영 비교**(새 도구 `m4_sparc_icadopt.py`, 시험 5 OK; 두 번 같음): 받아들임 열쇠 열 모두 참.
  - 252 객체가 `m3p964-cc` 와 파일째 같고 명령 0–501 의 상태·로그도 같습니다.
  - 새 객체가 p09 탐침 객체와 코드 뷰가 같고, 기록으로 적은 파일째 같음도 참입니다(stab 1,051 같음). `-M`·컴파일 로그가 탐침과 바이트째 같고 stderr 는 빈 것입니다.
  - `intr_iom`: supported(L1 OBJECT_MATCH, 자료 판정 통과: 길이 15,122, 포인터 61, 뒤 6 B 0).
  - **SPARC M4 장부 366 → 380**(이름 14 모두 OBJECT_MATCH; 등급별 OBJECT_MATCH 367·CODE+BSS_INFERRED 13; 이름 없는 정적 도우미 0xf009921c 는 주소로 따로 적음).
- **회귀** 98 건 모두 OK(`ALL True 98`, 종료 코드 0, 2 분 12 초; 도구 칸 차이 `stage_sparc.py` 50 건, 없음 48 건; plan 925·929 예외는 예측대로; 새 일 964 는 기록과 같음).
- **독립 검증** `scratch/p966/verify966.py`: 프로젝트 도구 없이 07 파일·문서 행·스테이지 나무·관문, 명령 줄을 따로 다시 만들어 맞댐, 252 객체·로그, 새 객체 재배치(텍스트 172·자료 61, ABS `_DVMA`)를 직접 풀어 원본과 같음, 기록·장부를 확인했습니다. ALL OK 29 / 29.
- **앞 검증기**(D246) verify965b 본문: `FAILURES 13 / 14`(`scratch/p966/verify965b-body-post966.out`). 예측대로 "07: no intr_iom file yet" 하나만 BAD 입니다.
- 다음 검증기 기준점은 `scratch/p966/verify966.py` 본문입니다. §959–§966 은 커밋하지 않았습니다(D282 의 "나중에").

## 967. M4-SPARC-37 — D284: zs 묶음(`scsi_transport.c` 구간)의 단위·경계 사실(코딩 전, 2026-12-04; 07 불변, 실기 run 없음)

### 967.1 사실(python; `scratch/p967/_facts.out`·`_factsb.out`·`_factsc.out`·`_align.out`·`_units.out`, 풀이 `_dis.out`)
- **내 오류(먼저)**: D284 질문에서 이 묶음을 "zs 묶음 8,132 B" 로 불렀습니다. §962 기록의 SCCS 이름은 `@(#)scsi_transport.c 1.2 89/03/24 SMI` 이고, 그 `__data` 구간 [0xf011f9c8, 0xf011fc40)(632 B)을 참조하는 텍스트 [0xf00b94bc, 0xf00bb480)(8,132 B)는 `espdma` 함수 셋과 `zs` 함수 스물아홉입니다.
- **텍스트**: [0xf00b94bc, 0xf00bb4d0) 8,212 B, 함수 33(모두 외부 이름, 이름 없는 항목 없음). 뒤 0xf00bb4d0 부터는 §961 에서 받아들인 `zsasm.s` 입니다. 끝의 `_zsstealkey`(0xf00bb480, 80 B)는 SCCS 구간을 참조하지 않아 §962 묶음 밖이었지만, 공통 `_zscom` 만 참조하고 `_us_spin` 만 부르며, 받아들인 `zsasm.s` 와 묶음 사이에 끼어 있어 여기에 넣습니다(단서). 앞 0xf00b949c `_pkt_transport`(32 B, 자료 참조 없음)까지는 받아들이지 않은 `scsi_*` 함수들입니다. §962 의 G10(`scsi_control.c`) 구간 텍스트는 `_pkt_transport` 에서 끝납니다.
- **자료 구간 안의 셋**(G11 안 오프셋; 원본 주소 = 0xf011f9c8 + 오프셋):
  1. 0–38: `scsi_transport.c` SCCS 문자열(38 B), 38–40 은 0. 어느 텍스트도 참조하지 않습니다. 이름이 `espdma`·`zs` 와 맞지 않아(§963 의 단서와 같은 꼴), 이 문자열은 앞 텍스트(`_pkt_transport` 까지의 어느 파일)의 것으로 봅니다(단서; 이 절의 단위가 아님).
  2. 40–259: `espdma` 자료(`_espdma_ops` 40: 1·`_espdmaidentify`·`_espdmaattach` 포인터, 그 뒤 0; 문자열 `"espdma"` 96 과 오류 문자열 넷 104·152·184·224), 259 는 0.
  3. 260–628: `zs` 자료(`_zs_speeds` 260, `_zsticks` 292, `_zsops_async` 296(`_zsa_*` 포인터 여섯), `_zs_ops` 332(`_zsidentify`·`_zsattach`), `"zs"` 384, `_debug_flag` 388, 문자열 넷 392–496, `_zsops_null` 516(포인터 여섯), 문자열 셋 544–592, `_zs_proto` 620(`_zsops_null`·`_zsops_async`)), 628–632 는 0. 다음은 `@(#)fbutil.c` 입니다.
- **텍스트 쪽 참조로 본 경계**(sethi+simm13 추정 방식, §944/§965 와 같음; 잡음은 풀이로 걸러 냄):
  - E `espdma` [0xf00b94bc, 0xf00b9654) 408 B·함수 3: G11 오프셋 96·103·104·152·184·224 만, 공통 `_dma_map`, 외부 자료 `_ndma_map`·`_cdevsw`·`_dma_ops`.
  - ZA [0xf00b9654, 0xf00bac54) 5,632 B·함수 21(`_zsa_attach`..`_zsa_process`): G11 오프셋 260·292·296·320 만, 공통 `_zs_tty`·`_zsaline`·`_zssoftCAR`·`_zssoftpend`·`_rconsdev`·`_active_u`·`_lbolt`, 외부 `_linesw`·`_kbddev`·`_kbddevopen`.
  - ZC [0xf00bac54, 0xf00bb4d0) 2,172 B·함수 9(`_zsidentify`..`_zsstealkey`): G11 오프셋 328·384·392·424·472·496·516·544·568·592·620, 공통 `_nzs`·`_zsNcurr`·`_zscom`·`_zscurr`·`_zsinfo`·`_zslast`·`_zssoftCAR`·`_zssoftpend`.
  - 풀이 주석의 `_scsi_capstrings+…`·`_clk_intr+…[__bss]`·`_wserver_on+…` 는 레지스터 추적 잡음입니다(예: `_zsopen` 0xf00b98f8 은 `_active_u` 포인터를 따라간 읽기, `_espdmaidentify` 의 오프셋 16 은 실제로 96).
- **공통 배치**(§963 의 단서와 같은 꼴): zs 공통은 알파벳 차례 두 줄입니다. 줄 1 `_nzs`·`_zsaline`·`_zssoftCAR`·`_zssoftpend`(0xf013f150–), 줄 2 `_zsNcurr`·`_zscom`·`_zscurr`·`_zsinfo`·`_zslast`(0xf013f5e0–). 한 객체라면 ASCII 차례상 `_zsNcurr` 가 `_zsaline` 앞에 와야 하므로, zs 는 두 객체(ZA 가 줄 1, ZC 가 줄 2 를 새로 둠)라는 단서입니다. `_zs_tty`(0xf013ee60)·`_dma_map`(0xf013f080)은 앞 객체가 먼저 둔 자리입니다.
- **`__data` 맞춤**(실측, `m3p966-cc` 의 253 객체): 문자열이 든 `__data` 125 객체는 모두 맞춤 3(8 B)이고, 문자열은 대부분 절 안 8 의 배수 자리입니다. 맞춤 2(4 B)인 26 객체에는 문자열이 없습니다. 그래서 문자열이 든 객체의 자료는 8 의 배수 주소에서 시작합니다. G11 오프셋 0·40·296·384 는 8 의 배수, 260·332 는 아닙니다.
  - E 자료 40 시작(8 의 배수, 문자열 있음): 맞음.
  - zs 자료를 한 객체로 260 에서 시작하면 문자열이 있으니 맞지 않습니다. ZA 를 [260, 332), ZC 를 332 부터로 나누어도 ZC 시작이 맞지 않습니다.
  - 맞는 나눔은 둘입니다(바이트로 갈리지 않음): **P2** ZA [260, 296)(`_zs_speeds`·`_zsticks`, 문자열 없음 → 맞춤 2) + ZC [296, 628)(`_zsops_async` 부터); **P3** ZA [260, 384)(`_zsops_async`·`_zs_ops` 까지, 문자열 없음) + ZC [384, 628)(`"zs"` 부터).
  - P2 는 `_zsa_*` 를 가리키는 `_zsops_async` 를 ZC 에, P3 는 `_zsidentify`·`_zsattach` 를 가리키는 `_zs_ops` 를 ZA 에 둡니다. 두 꼴의 이미지 바이트는 같습니다.
- **07**: m68k `zs.c`(NeXT 하드웨어 드라이버)에 같은 이름 열하나가 있으나 기계가 달라 글을 옮길 근거가 아닙니다. SPARC 는 원본 바이트에서 씁니다(D237). `espdma` 이름은 07 에 없습니다.
- **크기**: 이 묶음은 §965(텍스트 2,564 B, 8 번 되풀이)의 세 배가 넘습니다(E 408·ZA 5,632·ZC 2,172 B).

### 967.2 E(`espdma`) 탐침 방법(D285; 코딩 전 계획; 07 불변, 실기는 컴파일만)
- **단위 E**: 텍스트 [0xf00b94bc, 0xf00b9654) 408 B(`_espdmaidentify` 60·`_espdmaattach` 336·`_espdmaintr` 12; 앞 이웃 `_pkt_transport` 0xf00b949c 32 B, 뒤 이웃 `_zsa_attach` 0xf00b9654). `__data` 0xf011f9f0(G11 오프셋 40) 부터 219 B(구간 220 B 의 끝 1 B 는 0, 다음 0xf011facc 는 `_zs_speeds`). 원본 자료 기호는 외부 `_espdma_ops` 하나(E 안 0), 문자열 다섯(E 안 56 `"espdma"`·64·112·144·184), 포인터 낱말 둘(4·8 → `_espdmaidentify`·`_espdmaattach`). 앞 2 B(G11 38–40)는 0, 그 앞은 `scsi_transport.c` SCCS 문자열.
- **국소 자료 하나**: E 안 63(0xf011fa2f, `"espdma"` 의 NUL 바로 뒤) 1 B 는 기호가 없고 `_espdmaattach` 가 `ldub`·`stb [%o2+559]`(sethi 0xf011f800)로 읽고 쓰며 `sll 24`·`sra 24` 로 부호 확장합니다. 그래서 초기값 0 인 `char` 정적 변수(가칭 이름)가 바이트에서 필요합니다. 관문은 비외부 `__data` 정의를 E 안 63 에 정확히 하나만 허용합니다(965.5·965.6 꼴: 그 이름은 이미지 이름이 아니어야 하고, 외부 재배치가 그것을 가리키지 않아야 함). §965 의 D281 과 달리 바이트가 직접 요구하는 정의입니다.
- **구조**: 07·스테이지 어디에도 `dev_info`·`dev_ops` 머리글이 없어 §965 처럼 파일 안에 가칭 구조체를 둡니다. `dev_ops` 52 B(낱말 13; `_zs_ops` 332 → `"zs"` 384 와 같은 크기; E 의 `"espdma"` 가 96 인 것은 92 다음 8 B 맞춤), `dev_info` 의 쓰는 칸 +12 이름·+16 레지스터 수·+20 레지스터·+24 인터럽트 수·+28 인터럽트·+44 단위, `dma_map` 16 B(+0 사상 주소, +4·+8, +12 바이트).
- **후보** `scratch/p967/iter/pNN/espdma.c`(NN 01–08): 원본 바이트에서 씁니다(D024·D237; 참고 글 없음). 머리 설명은 §965 꼴(가칭 파일 이름, 범위). 외부 함수는 K&R 선언을 두어 경고가 없게 합니다.
- **새 도구** `10_tools/reconstruction/m4_sparc_edm.py` + `test_m4_sparc_edm.py`(`m4_sparc_icm.py` 꼴; 앞 도구는 바꾸지 않음):
  - 바탕 `m3p966-stage`(manifest 887b7ec7…, §966 기록 fa34189b 의 고정값과 단정), 지문 기준 `08_build/artifacts/m3p966/tools-post.txt`(999e6571…).
  - 경로 `src/bsd/dev/sparc/espdma.c`(가칭; §961 의 `bsd/dev/sparc` 앞례), 열쇠 `E1`, 명령은 §965 와 같은 x86 G1X `machdep.c` 줄의 SPARC 꼴에 소스만 옮김(`-M` + 컴파일), run `m4p967-sparc-pNN`, 스테이지 `08_build/runs/tools/m4p967-pNN-stage`, 출력 `P967pNN__E1__espdma.o`.
  - 원본 사실 단정(`original_facts`): 함수 셋이 이어지고 두 이웃 사이, 자료 기호 하나(외부), 문자열 다섯, 앞 2 B 0 과 SCCS 문자열 끝, 끝 1 B 0 과 다음 `_zs_speeds`, 63 의 1 B 0·기호 없음.
  - 관문: 절은 `__text` 408·`__data` 219–220(정규), `__bss` 없음; 텍스트 정의 = 외부 이름 셋의 자리; 외부 자료 정의 = `_espdma_ops` 0; 비외부 자료 정의 = 63 하나; 그 밖은 외부 미정의(값 0) 또는 원본 이름의 COMMON; 이름 겹침 없음; 965.6 의 셋(국소 이름, 외부→국소 재배치, 맞춤).
  - 판정: §965 꼴(L1 OBJECT_MATCH, 함수 셋 MATCH·자리, 자료 판정 = 재배치 칸 밖 바이트·문자열 자리·L1 자료 절) **그리고 `-M`·컴파일 stderr 모두 0 B**(D283 의 교훈을 판정 조건으로).
  - 기록 `09_validation/reconstruction/m4-sparc-edm-967-20261204.json`(지지된 반복 하나; 비교 두 번 같음).
- **실기** `scratch/p967/run967.sh`(`run965.sh` 꼴, NN 01–08, 지문 기준 m3p966 뒤). 돌리기 전 LOCK·gnfsd 확인.
- **되풀이**: §965 와 같이 바이트 차이를 보고 글을 고쳐 다음 반복으로 갑니다(반복마다 `scratch/p967/iter.tsv` 한 줄). 8 번 안에 지지되지 않으면 멈추고 여쭙니다.
- **검증**: 독립 검증 `scratch/p967/verify967.py`(프로젝트 도구 없이 원본·객체 Mach-O 를 직접 읽고 재배치를 풀어 원본과 맞댐, 국소 1 B, stderr). 앞 검증기(D246) verify966 본문 예측: 그 검사들이 보는 파일(§966 기록·도구 SHA 목록의 도구·07·문서·스테이지·run)은 이 절에서 바뀌지 않으므로 ALL OK 29 / 29.
- **하지 않는 것**: 07 변경·받아들임(따로 사용자 결정), ZA·ZC, 커밋.

### 967.3 교차검토(codex, 967.1·967.2 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정과 고침
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. "맞는 나눔은 P2·P3 둘" 은 틀림: ZA [260, 328) + ZC [328, 628) 도 맞음(0xf011fb10 은 8 의 배수); ZC 의 `_zsattach` 가 328 을 읽고 1 더해 씀 | python: 0xf011f9c8+328 = 0xf011fb10, 나머지 0; `_dis.out` 1760–1768(0xf00bb038 `ld [%l0+784]` 를 `addintr` 넷째 인수로, 0xf00bb050–5c `ld`·`add 1`·`st [%o1+784]`; 0xf011f800+784 = 328) | ✅채택(내 오류): 나눔은 셋 이상입니다. **P4** ZA [260, 328)(320 의 낱말 값 1 은 ZA `_zsopen` 이 0 으로 씀, 324–328 은 0) + ZC [328, 628)(328 에 기호 없는 `int` 정적 변수, 그 뒤 `_zs_ops`)도 맞고, E 의 1 B 정적 변수와 같은 꼴이라 단서가 가장 많습니다. P2/P3/P4 선택은 D285 대로 ZC 차례에 다시 여쭙니다 |
| 2. 맞춤 조사는 재구성 객체 253 의 관찰이고, 문자열 스캐너가 4 자 이상만 셈(`"zs"` 같은 짧은 것은 못 셈) — 보편 규칙의 증명이 아님 | `align967.py:9-17`(4 자 이상) 를 읽음; 숫자 125·26 은 python 으로 다시 셈 | ✅채택: "문자열이 든 객체는 8 의 배수에서 시작" 은 같은 컴파일러로 만든 객체 253 에서의 관찰(단서)로 고쳐 읽습니다 |
| 3. E 의 외부 자료 참조 `_cdevsw`·`_dma_ops` 는 추정 방식의 잡음(0xf00b951c 는 읽은 `_ndma_map` 값의 `sll`, 0xf00b9538 은 E 문자열 주소) | `_dis.out` 20–27·0xf00b9530/38 줄을 읽음 | ✅채택(내 오류): E 의 외부 자료는 `_ndma_map` 하나와 COMMON `_dma_map` 입니다 |
| 4. E 63 의 1 B 부호 있는 `char` 정적 변수 추정은 맞음(선언 꼴은 추정) | 내가 967.2 에서 같은 줄(`_dis.out` 35–40)을 읽었음 | ✅사실 |
| 5. `dev_ops` 52 B 는 바이트와 맞지만 `sizeof` 의 증명은 아님; E 자료 219 B(구간 220) 맞음 | python 계산(967.1) | ⚖️: 52 는 가칭 구조체 크기로 쓰고 컴파일 결과로 확인 |
| 6. 설계는 대체로 맞음; 국소 검사를 4 B → 1 B, 앞 틈 4 → 2 B, 바탕 manifest 계획 단정 964 → 966 으로 고칠 것; 옛 `judge` 는 stderr 를 보지 않으므로 새 판정과 음성 시험에 넣을 것; 자료 재배치 자리 [4, 8] 을 고정하면 더 단단함 | `m4_sparc_icm.py:153-210`(reloc_mask·data_check·judge), `:321-346`(original_facts) 를 읽음 | ✅채택: 셋 모두 새 도구에 넣고, 자료 재배치 주소가 정확히 [4, 8](VANILLA 4 B)인지 관문에 더함 |
| 7. L1 은 준 절 자리로 읽으므로 앞 SCCS 문자열 뒤 2 B 틈은 문제 없음 | `l1_sparc.py` 의 자리 처리(`placements`)는 §965 에서도 같았음 | ⏭️: run 결과로 확인 |
| 8. verify966 본문 예측 ALL OK 29/29 맞음(실행해 봄) | 이 절 끝에서 내가 돌림 | ⏭️: 실행으로 확인 |

### 967.4 결과(2026-12-04; 07 불변)
- **내 오류(먼저)**: `run967.sh` 를 `run965.sh` 에서 만들 때 `m4p965` 의 개수를 12 로 적었으나, 머리 줄을 먼저 바꾼 뒤 남는 개수는 11 입니다(전체 13, 머리 줄에 2). 쓰기 전 단정에서 멈췄고, 고친 뒤 썼습니다(아무 파일도 덜 쓰이지 않음).
- **도구**: `10_tools/reconstruction/m4_sparc_edm.py`(`m4_sparc_icm.py` 에서 개수 단정 치환으로 만듦, `scratch/p967/derive_edm.py`; 앞 도구는 바뀌지 않음) + `test_m4_sparc_edm.py`(시험 8 개, OK; `scratch/p967/test_edm.out`). 967.3 의 채택 셋이 들어 있습니다: 국소 1 B·앞 틈 2 B, 바탕 manifest 의 계획 966 단정, stderr 가 비지 않으면 지지하지 않음(음성 시험 포함), 자료 재배치 주소 [4, 8] 고정.
- **후보 p01** `scratch/p967/iter/p01/espdma.c`(133 줄, SHA 0d9a92fc…): 원본 바이트에서 씀(D024·D237). 가칭 구조체 `regspec`·`intrspec`·`dev_info`·`dev_ops`(52 B)·`dma_map`(16 B), 공통 `dma_map`, 외부 `ndma_map`, 함수 셋, `espdmaattach` 안의 `static char espdma_unit = 0;`(원본 `__data` 63 의 1 B).
- **실기**: run `m4p967-sparc-p01`(입력 906 파일, 명령 2), status `00 0 01 0`, 지문 앞 = 뒤 = m3p966.
- **판정**(`compare` 두 번, 결과 같음; 기록 `09_validation/reconstruction/m4-sparc-edm-967-20261204.json` = 첫 비교 바이트째): **supported**(첫 반복). L1 OBJECT_MATCH, 함수 셋 모두 MATCH(바이트·참조 차이 0), 절 `__text` 408·`__data` 219, 자료 검사 ok(재배치 2 개 [4, 8], 끝 1 B 0), 관문 모두 참, `-M`·컴파일 stderr 0 B. 국소 정의는 `_espdma_unit.10`(GCC 의 국소 정적 이름) 하나, 63 자리. 공통 `_dma_map` 크기 8 = 원본 칸 0xf013f080–0xf013f088(8 B, 다음 `_esp_nhardints`).
- **한계**: 단위 E(텍스트 + G11 오프셋 40 부터의 자료)는 텍스트 참조·문자열 맞춤 관찰(재구성 객체 253)·이름에서 나온 가설이고 원래 파일의 증명이 아닙니다. 63 의 1 B 는 가칭 국소 정적이 만든 것이고, 그 꼴(부호 있는 `char`, 초기값 0)은 바이트(`ldub`·`stb`·`sll`·`sra 24`)에서 나온 추정입니다. `blkclr` 크기 16(`sizeof (struct dma_map)`)은 원본 바이트 그대로입니다. 받아들임이 아닙니다.
- **검증**: 독립 검증 `scratch/p967/verify967.py`(프로젝트 도구 없이 원본·객체 Mach-O 를 직접 읽고 재배치를 풀어 맞댐; 읽기·평가 부분은 verify965 의 것을 그대로 옮김) **ALL OK 35 / 35**(`scratch/p967/verify967.out`). 앞 검증기 verify966 본문(D246) **ALL OK 29 / 29**(`scratch/p967/verify966-body-post967.out`, 967.2 예측대로).
- **다음**: E 를 07 에 받아들일지(§966 꼴: `sparc/src/bsd/dev/sparc/espdma.c` 덮어쓰기 새 파일, PROVENANCE·MODIFICATIONS·README 한 줄씩, `stage_sparc.py` 계획 968 항목, 앞 객체 전부 다시 컴파일과 동일성)는 사용자 결정입니다. 그 뒤 D285 대로 ZC(P2/P3/P4 다시 여쭘) → ZA 입니다.

## 968. M4-SPARC-38 — D286 반영: `espdma.c` 를 SPARC 덮어쓰기 새 파일로, 253 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-04; 실기는 컴파일만, 07 본 트리 불변)

### 968.1 사실(python; `scratch/p968/_facts.out`, 스크립트 `scratch/p968/facts968.py` = §966 의 것을 개수 단정 치환으로 옮김)
- **받아들일 글**: §967 p01 `scratch/p967/iter/p01/espdma.c`(0d9a92fc, 133 줄). 탐침 객체 `08_build/runs/m4p967-sparc-p01/out/P967p01__E1__espdma.o`(c2a482e1; stab 135; `__text` 408·`__data` 219). 탐침 로그: `-M` stdout 818 B, 컴파일 stdout 0 B, stderr 둘 0 B. 기록 `m4-sparc-edm-967-20261204.json`(0a2ae5ad, supported; decision D284·D285).
- **07 자리**: `07_kernel/v183.34/sparc/src/bsd/dev/sparc/espdma.c`, common 덮어쓰기와 07 본 트리의 같은 경로 모두 없습니다. 디렉터리 `sparc/src/bsd/dev/sparc` 는 있습니다(§961 `EventShmemLock.s`). 탐침 경로와 받아들일 경로가 같습니다(`src/bsd/dev/sparc/`).
- **바탕 run** `m3p966-cc`: RUN 504·EXPECT 253, 마지막 `V966__S4_021__intr_iom.o`, cmd SHA 6ef20f8f, 주석 줄 1; `espdma` 0 번. DONE `m3p966-cc 504`.
- **스테이지** `m3p966-stage`: 905, `replaced` 73·`added` 23, 사전 검사 3, manifest 887b7ec7(`espdma` 없음). **관문** 72(모두 참, plan 966).
- **`stage_sparc.py`** 3849 줄(c952fd8c), `SPARC_C` 62(마지막 966), 허용 계획 59 개(끝 959·961·964·966). 바뀔 옛 줄 다섯: 320(`SPARC_C` 끝), 2366(`ts`), 2367(`pre`), 3644(관문 사슬 끝), 3832(허용 계획). 시험 파일 3821 줄, 시험 82(9b365932).
- **문서**: PROVENANCE 1360 행, MODIFICATIONS 895 줄, README 줄바꿈 60·`split('\n')` 61 항목(46 번째 항목 끝 `` `--plan 966` 부터 스테이징됩니다. ``).
- **M4 장부** 380(OBJECT_MATCH 367·CODE+BSS_INFERRED 13). run ID `m3p968-cc`, 스테이지 `m3p968-stage`, `08_build/artifacts/m3p968`, `m3p968-cc.cmd` 는 없습니다.
- **앞 검증기 기준점**(D246): `verify967` 본문 `scratch/p967/verify967.out`(d72cbc9d), ALL OK 35 / 35. Git HEAD `bf2959e6e`(§959–§967 커밋 안 함).

### 968.2 방법(§966 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_edadopt.py`, `m4_sparc_icadopt.py` 에서 개수 단정 치환으로 만듦)
1. **07 기록**(`scratch/p968/write968.py`; 단정을 모두 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 = p01 바이트 그대로(모드 644).
   - PROVENANCE 한 행(7 칸) `authored`: D024(원본 바이트에서 씀, 참고 글 없음), SPARC 전용 새 파일, D237·D284–D286; 출처 칸 `(none; written from the original bytes)`; 파일·구조체·필드·정적 이름은 가칭, `__data` 63 의 1 B 는 가칭 국소 정적(바이트의 `ldub`·`stb`·부호 확장에서 나온 꼴); 범위(텍스트 [0xf00b94bc, 0xf00b9654) 408 B 의 이름 셋, `__data` 0xf011f9f0 219 B), 단위 E 는 텍스트 참조·문자열 맞춤 관찰·이름에서 온 단서이지 원래 파일 경계의 증명이 아님; 파일 SHA; 기록 둘(§967·§968).
   - MODIFICATIONS 한 행(`| 2026-12-04 | `, `plan 968 (D286)`).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 수 60 그대로; 새 경로·`--plan 968` 각 한 번; 앞 토큰 31 개(§966 의 29 + §966 의 새 둘)는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯):
   - 머리 설명 §968 문단, `SPARC_C` 한 항목(`'src/bsd/dev/sparc/espdma.c': 968`), 상수 `STAGE_966`·`STAGE_966_SHA`(887b7ec7e4860467ca54cac53945c555304a18961567da6fa9d59b3af978c82b)·`ED968 = {경로: SHA}`.
   - `precheck_968`(`precheck_966` 꼴, 항목 1 × 3 = 3).
   - 사슬 `ts`·`pre`(맨 앞), 관문 `(966, STAGE_966)`(73, 새 `sparc966`, 조건 `PLAN >= 968`), 허용 계획 968.
   - 시험 `test_precheck_968`(82 → 83; `test_precheck_966` 꼴).
3. **스테이지** `m3p968-stage` 예측 906·`replaced` 73·`added` 24, 사전 검사 3. **관문** 73. 셈은 만든 뒤 python 으로 확인합니다.
4. **명령** `m3p968-cc`: `m3p966-cc` 줄(`V966__` → `V968__`, 출력 낱말만) 다음에 §967 p01 두 줄. `-M` 은 그대로, 컴파일 줄은 출력만 `P967p01__E1__espdma.o` → `V968__S4_022__espdma.o`. RUN 506·EXPECT 254.
5. **실기** `scratch/p968/run968.sh`(§966 꼴; 바꿀 자리 수는 python 으로 셈하고 단정). 돌리기 전에 LOCK 과 gnfsd 를 봅니다. 지문 기준은 `08_build/artifacts/m4p967/p01-tools-post.txt`.
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-ed-adopt-20261204.json`):
   - 253 객체가 `m3p966-cc` 와 파일째 같고, 명령 0–503 의 상태·로그가 같습니다.
   - 새 객체: 코드 뷰(`m4_sparc_ckd.obj_view(...)[0]`)가 p01 탐침 객체와 같음(판정 조건; 파일째 같음과 stab 은 기록만). `-M`·컴파일 로그가 탐침과 바이트째 같고 stderr 는 빈 것. `m4_sparc_edm` 의 관문·자료 판정(`data_check_e`, 재배치 [4, 8])·L1·판정(stderr 빈 것 포함)으로 `supported`.
   - 07 파일 = p01, PROVENANCE·MODIFICATIONS·README·D284–D286 행, 스테이지·관문을 봅니다.
   - **M4 장부** 380 → 383(python 셈): 원본 이름 셋, 모두 OBJECT_MATCH; 등급별 OBJECT_MATCH 370·CODE+BSS_INFERRED 13.
7. **시험** `test_m4_sparc_edadopt.py`(§966 의 다섯 꼴).
   - **회귀**: 98 + §966 반영 비교 = 99. `scratch/p966/regress.py` 를 `scratch/p968/regress.py` 로 옮기고 일 하나(`('m4_sparc_icadopt.py', 'compare', 966)`)와 99 단정을 더하며, 출력 `scratch/p968/re%d.json`, 기준 `scratch/p966/re%d.json`(새 일은 기록), plan 925 의 비교 기준은 `scratch/p966/re925.json` 으로 바꿉니다. 도구 칸 차이는 `stage_sparc.py` 만 허용합니다. plan 925 예외는 문서 넷이 §966 기준과 모두 달라야 예측대로입니다(07 기록을 쓴 뒤 돌림; DECISIONS 는 D284–D286 으로 이미 다름). 종료 코드는 `ALL True 99` 가 아니면 1.
   - **독립 검증** `scratch/p968/verify968.py`(프로젝트 도구를 들여오지 않음; §966 검증기 꼴): 새 객체 재배치를 직접 풀어 고정 자리에서 원본과 같음, 253 객체 파일째 같음, 07 파일·문서 행·스테이지·관문·장부 383.
   - **앞 검증기**(D246): verify967 본문만 돌립니다. 예측: "07: no espdma file anywhere; PROVENANCE (1360 lines) and MODIFICATIONS (895 lines) unchanged …" 하나만 BAD, `FAILURES 34 / 35`. 다른 검사는 얼린 p01 run·객체·기록·결정 행을 보며, `git status` 검사는 `07_kernel/v183.34/sparc/src/bsd/dev/` 가 통째로 추적되지 않아 새 파일이 줄을 늘리지 않으므로 참으로 남는다고 봅니다(실행으로 확인).

### 968.3 하지 않는 것
링크·부팅은 하지 않습니다. 커밋은 하지 않습니다(D286 의 "나중에"). ZA·ZC 와 다른 단위는 건드리지 않습니다.

### 968.4 교차검토(codex, 968.1–968.3 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. `_facts.out` 14 줄의 `has intr_iom False` 는 꼬리표가 옛것이고, 실제 검사(`facts968.py:23`)는 `espdma` 를 봄 | `facts968.py:23` 과 `_facts.out:14` 를 읽음 | ✅채택(내 오류): 꼬리표만 옛 글(`'intr_iom'` 치환이 따옴표 없는 꼬리표를 바꾸지 못함). 968.1 의 "`espdma` 없음" 은 맞습니다. 스크립트는 고치지 않고 여기에 적습니다 |
| 2. 968.1 의 수와 예측(906·73·24·3, 관문 73, RUN 506·EXPECT 254, S4_022, 장부 383 = 370 + 13, 시험 83, 1361·896, README 앞 토큰 31) 맞음 | 내가 python 으로 계산(`print(367+3, 370+13, …)` 출력 370 383 383 506 254 906 24 73 83 99 1361 896 60) | ✅사실 |
| 3. 반영 도구에서 바꿀 것: 탐침 NN 01·키 S4_022·SHA·바탕 966·지문 기준 `m4p967/p01-tools-post.txt`; `P965` 남김 단정(`icadopt:89`)을 `P967` 로; `EDM.data_check_e`; `EDM.judge` 에 잰 `stderr_empty`; 기록 검사 REC966 + REC967(`decision == ['D284','D285']`, `p01`), p08 갈래 삭제; 장부 380/367/13·이름 셋; PROVENANCE 기록 둘; 결정 D284–D286; README 머리 `` `espdma` 구간은`` | `icadopt:89`(`sum(l.count('P965') …)`)을 읽음; `m4_sparc_edm.py` 의 `judge`·`data_check_e` 는 내가 씀 | ✅채택: 모두 새 도구에 넣고, `P967` 남김 단정은 시험으로도 확인 |
| 4. `stage_sparc.py` 는 옛 줄 다섯만 바뀌고 `src/bsd/dev/sparc/` 경로에 따로 할 것 없음(§961 `EventShmemLock.s` 와 같은 등록) | `stage_sparc.py:316` 의 `EventShmemLock.s` 항목을 읽음 | ✅사실 |
| 5. 시험 `test_precheck_966` 의 변형 고정 글 `iom_init()\n` 을 옮기면 안 되고, `espdmaintr()\n` 이 p01 에 한 번 | `test_stage_sparc.py:3792` 를 읽음; python 으로 p01 안 `espdmaintr()\n` 개수 = 1 | ✅채택 |
| 6. 독립 검증은 §966 의 재배치 172/61·`_DVMA`·뒤 SCCS 검사를 E 의 것(텍스트 36·자료 2, 자료 주소 [4, 8], 뒤 1 B 0 다음 `_zs_speeds`)으로 바꿀 것 | `verify966.py:254-257` 을 읽음; python 으로 p01 객체 재배치: `__text` 64 항목 = 36 + PAIR 28, `__data` 2 | ✅채택 |
| 7. 회귀의 새 일·기준·925 예외(문서 넷만 다름)·929 예외는 맞음(메모리 안 모의) | `scratch/p966/regress.py` 를 읽음(925 는 `scratch/p964/re925.json` 기준 줄) | ⏭️: 실행으로 확인 |
| 8. verify967 본문 예측 `FAILURES 34 / 35` 맞음; `git ls-files …/bsd/dev` 는 비어 있음 | `git ls-files 07_kernel/v183.34/sparc/src/bsd/dev \| wc -l` = 0 | ✅사실(개수는 실행으로 확인) |

### 968.5 결과(2026-12-04; 기록 `09_validation/reconstruction/m4-sparc-ed-adopt-20261204.json`(807c43b2); `verify968` ALL OK 29 / 29)
- **내 오류(먼저)**: 모두 쓰기 전 단정에서 멈췄고, 고친 뒤 썼습니다.
  - `run968.sh` 를 만들 때, 새 머리 줄에 넣은 바탕 run 이름(`m3p966-cc objects`)까지 `m3p966` 개수에 섞여 12 가 됐습니다(바꿀 자리는 11). `m3p966` 13 개를 먼저 바꾸고 머리 줄을 그 뒤에 통째로 갈아 끼우는 차례로 고쳤습니다.
  - `test_m4_sparc_edadopt.py` 를 만들 때 `A.TOK29` 개수를 5 로 적었으나 3 입니다(python 으로 다시 셈).
  - `m4_sparc_edadopt.py` 를 만들 때 옛 토큰 검사가 정당한 `ICA.TOK29` 까지 잡았습니다. 그 자리만 빼고 검사하도록 고쳤습니다.
  - 968.4 의 facts 꼬리표(`has intr_iom`)도 내 오류입니다.
- **07**: SPARC 덮어쓰기 새 파일 `07_kernel/v183.34/sparc/src/bsd/dev/sparc/espdma.c` = §967 p01 그대로(0d9a92fc, 133 줄). PROVENANCE 1360 → 1361(`authored`; 기록 둘 967·968), MODIFICATIONS 895 → 896, README 46 번째 항목 끝 한 문장(줄바꿈 60 그대로). 쓰기 도구 `scratch/p968/write968.py`, 보존본 `scratch/p968/*.before968`.
- **`stage_sparc.py`** 3849 → 3874 줄(바뀐 옛 줄 다섯, `scratch/p968/edit_stage968.py` 가 difflib 로 단정), `SPARC_C` 63, `precheck_968`(항목 셋). 시험 82 → 83 OK(`test_precheck_968`, 변형 고정 글 `espdmaintr()\n`).
- **스테이지** `m3p968-stage`(906, `replaced` 73·`added` 24, 사전 검사 3/3), **관문** 73(새 `sparc966`, 모두 참, 36 초). 예측과 같습니다.
- **run** `m3p968-cc`(RUN 506·EXPECT 254): 상태 모두 0, 지문 앞 = 뒤 = §967 p01 뒤.
- **반영 비교**(새 도구 `m4_sparc_edadopt.py`, `m4_sparc_icadopt.py` 에서 `scratch/p968/derive_edadopt.py` 로 만듦; 시험 5 OK, 그 가운데 `P967` 남김 음성 시험 하나 더함; 두 번 같음): 받아들임 열쇠 열 모두 참.
  - 253 객체가 `m3p966-cc` 와 파일째 같고 명령 0–503 의 상태·로그도 같습니다.
  - 새 객체가 p01 탐침 객체와 코드 뷰가 같고, 기록으로 적은 파일째 같음도 참입니다(stab 135 같음). `-M`·컴파일 로그가 탐침과 바이트째 같고 stderr 는 빈 것입니다.
  - `espdma`: supported(L1 OBJECT_MATCH, 자료 판정 통과: 길이 219, 재배치 [4, 8], 끝 1 B 0).
  - **SPARC M4 장부 380 → 383**(이름 셋 모두 OBJECT_MATCH; 등급별 OBJECT_MATCH 370·CODE+BSS_INFERRED 13).
- **회귀** 99 건 모두 OK(`ALL True 99`, 종료 코드 0, 1 분 57 초; 도구 칸 차이 `stage_sparc.py` 51 건, 없음 48 건; plan 925·929 예외는 예측대로; 새 일 966 은 기록과 같음).
- **독립 검증** `scratch/p968/verify968.py`(§966 검증기에서 `scratch/p968/derive_verify968.py` 로 만듦; 프로젝트 도구 없음): 07 파일·문서 행·스테이지 나무·관문, 명령 줄을 따로 다시 만들어 맞댐, 253 객체·로그, 새 객체 재배치(텍스트 36·자료 2 [4, 8])를 직접 풀어 원본과 같음, 뒤 1 B 0 다음 `_zs_speeds`, 기록·장부를 확인했습니다. ALL OK 29 / 29(`scratch/p968/verify968.out`).
- **앞 검증기**(D246) verify967 본문: `FAILURES 34 / 35`(`scratch/p968/verify967-body-post968.out`). 예측대로 "07: no espdma file anywhere …" 하나만 BAD 입니다.
- 다음 검증기 기준점은 `scratch/p968/verify968.py` 본문입니다. §959–§968 은 커밋하지 않았습니다(D286 의 "나중에"). 다음은 D285 대로 ZC(자료 경계 P2/P3/P4 다시 여쭘) → ZA 입니다.

## 969. M4-SPARC-39 — D285: ZC(`zs` 공통 쪽)의 자료 경계 사실(코딩 전, 2026-12-04; 07 불변, 실기 run 없음)

### 969.1 사실(python; `scratch/p969/facts969.py` → `_facts.out`, `_calc.out`; 풀이는 `scratch/p963/dis963.py`)
- **ZC 텍스트**: [0xf00bac54, 0xf00bb4d0) 2,172 B, 함수 9(`_zsidentify` 60, `_zsattach` 984, `_zslevel6intr` 288, `_zsopinit` 52, `_zsintr` 144, `_zsnull_attach` 464, `_zsnull_intr` 72, `_zsnull_softint` 28, `_zsstealkey` 80; 모두 외부 이름). 뒤는 §961 의 `zsasm.s`, 앞은 ZA 의 끝 `_zsa_process`.
- **원본 이미지에는 국소 기호가 하나도 없습니다**(SECT 기호 4,436 개 모두 외부). 그래서 "기호 없는 낱말" 은 국소 정적이거나 외부 객체의 안쪽입니다.
- **G11 [260, 632) 의 자료 기호**(모두 외부): `_zs_speeds` 260, `_zsticks` 292, `_zsops_async` 296(포인터 여섯 → `_zsa_attach`·`_zsa_txint`·`_zsa_xsint`·`_zsa_rxint`·`_zsa_srint`·`_zsa_softint`, 모두 ZA 함수), `_zs_ops` 332(1, `_zsidentify`, `_zsattach`, 그 뒤 0; ZC 함수), `_debug_flag` 388, `_zsops_null` 516(포인터 여섯 → `_zsnull_attach`·`_zsnull_intr` ×4·`_zsnull_softint`, ZC 함수; 540 은 0), `_zs_proto` 620(→ `_zsops_null`, `_zsops_async`). 문자열 `"zs"` 384, 392·424·472(`port-b-ignore-cd`)·496(`port-a-ignore-cd`)·544(`port-a-rts-dtr-off`)·568(`port-b-rts-dtr-off`)·592.
- **기호 없는 낱말 둘**(경계의 열쇠):
  - **320**(값 1): ZA `_zsopen` 만 씁니다. 0xf00b97d8–0xf00b9800: 읽어서 0 이 아니면 0 을 쓰고 `timeout(_zspoll, 0, zsticks)` 를 부릅니다("처음 한 번" 깃발의 꼴).
  - **328**(값 0): ZC `_zsattach` 만 씁니다(0xf00bac9c 등 여섯 곳; 0xf00bb050–5c 에서 읽고 1 더해 씀, 0xf00bb038 에서 `addintr` 넷째 인수).
  - 324 는 0 이고 어느 텍스트도 참조하지 않습니다.
- **나눔 판정**(문자열 맞춤 관찰: 문자열이 든 객체는 8 의 배수에서 시작 — 967.3 대로 재구성 객체 253 의 관찰):
  - **P3**(ZA [260, 384), ZC [384, 628)): 328 이 ZA 객체에 들어가는데, ZC 만 쓰고 국소입니다. 외부 객체 `_zsops_async` 의 안쪽이려면 그 꼴이 36 B 이상이어야 하는데, 같은 꼴로 보이는 `_zsops_null` 은 516 에서 문자열 544 까지 28 B 밖에 없습니다. 그래서 **P3 는 맞지 않습니다**(두 표가 같은 꼴이라는 가정 아래).
  - **P2**(ZA [260, 296) 36 B, ZC [296, 628)): 320 이 ZC 객체에 들어가므로, ZA 가 쓰려면 320 은 `_zsops_async` 의 일곱째 칸(꼴 28 B)이어야 합니다(`_zsops_null` 의 540 = 0 과 짝). 그러면 324 의 0 4 B 는 아무도 쓰지 않는 ZC 의 것이 되어 설명이 하나 더 필요합니다(정적 `int` 은 4 B 맞춤이라 328 이 아니라 324 에 놓였을 것).
  - **P4**(ZA [260, 324) 64 B, ZC [328, 628) 300 B): ZA 자료에는 문자열이 없어 4 B 맞춤으로 260(8 로 나눈 나머지 4)에서 시작해도 맞고, 320 은 ZA 의 국소 깃발, 324–328 은 ZC(문자열 있음)의 8 B 맞춤 틈, 328 은 ZC 의 국소 카운터입니다. `_zsa_*` 를 가리키는 `_zsops_async` 는 ZA 에, ZC 함수를 가리키는 `_zs_ops` 는 ZC 에 놓여, E 의 `_espdma_ops` 와 같은 꼴입니다. **바이트와 관찰이 남김없이 설명되는 것은 P4 하나**입니다. 단, 324 를 ZA 의 쓰지 않는 0 정적으로 보는 꼴(ZA 68 B)과는 바이트로 갈리지 않으며, 이것은 ZA 차례의 일입니다.
- **ZC 자료(P4)**: 0xf011fb10 부터 300 B(구간 304 B, 끝 628–632 은 0, 다음은 `@(#)fbutil.c`). 외부 정의 넷(`_zs_ops` 4, `_debug_flag` 60, `_zsops_null` 188, `_zs_proto` 292 — ZC 안 오프셋), 국소 하나(0, `int`), 포인터 낱말 열(ZC 안 8·12·188–208·292·296). `"zs"` 는 두 글자라 문자열 스캐너(네 글자 이상)가 잡지 못하므로 따로 단정해야 합니다.
- **ZC 텍스트 쪽 참조**(추정 방식, 잡음 포함): 공통 `_nzs`·`_zscom`·`_zscurr`·`_zsinfo`·`_zslast`·`_zsNcurr`·`_zssoftCAR`·`_zssoftpend`, 외부 함수 `_strcmp`·`_addintr`·`_blkclr`·`_getprop`·`_kalloc`·`_map_regs`·`_printf`·`_report_dev`·`_start_mon_clock`·`_stop_mon_clock`·`_us_spin`·`_zszread`·`_zszwrite`·`_clrzssoft`, 함수 포인터 `_zsintr`·`_zsintr_hi`(§961 `zsasm.s`)·`_zslevel6intr`. `_zsaline+672…`·`_scsi_capstrings+…`·`_fbgetpage+36`·`_s24_ops+212`·`_cg14_identify`/`_kmDisableAnimation` 의 568 참조는 레지스터 추적 잡음으로 보고, 탐침 때 풀이로 하나씩 가립니다.

### 969.2 교차검토(codex, 969.1, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. 628 의 0 은 뒤 틈이 아니라 `_zs_proto` 의 끝 항목: `_zsattach` 0xf00baf7c–98 이 표를 0 이 나올 때까지 돎 | `dis963.py f00bae38 f00bafa4`: 0xf00bae40 `or %l7,52,%i1`(= `_zs_proto`), 0xf00baf7c `ld [%l0]`, 0xf00baf8c `add %l0,4`, 0xf00baf90–98 `ld`·`subcc 0`·`bne` | ✅채택(내 오류): `_zs_proto` = {`&zsops_null`, `&zsops_async`, 0}, ZC 자료(P4)는 300 B 가 아니라 **304 B**(628–632 포함, 끝 = 다음 `@(#)fbutil.c`; python 632−328 = 304) |
| 2. "P4 하나만 바이트를 남김없이 설명" 은 지나침: P2 는 320 을 `_zsops_async` 의 칸, 324 를 쓰지 않는 칸으로 보면 바이트로 배제되지 않음; 맞춤 관찰을 풀면 ZC 가 324 부터도 됨; ZA 끝 324/328 은 갈리지 않음 | 969.1 의 P2 항목과 맞춤 관찰의 근거(967.3)를 다시 읽음 | ✅채택: P4 는 "설명이 가장 적게 드는 나눔"(단서)으로 고쳐 씁니다. P2 를 배제하는 바이트 사실은 없습니다 |
| 3. P3 는 조건부로만 배제됨: 두 표는 콜백 여섯의 같은 앞부분을 쓰지만(칸 0·4·8·12·16·20 읽기) 전체 꼴·`sizeof` 는 증명되지 않음; ops 포인터 +24 읽기는 없음 | `dis963.py f00bb188 f00bb1bc`(`_zsopinit` 이 [%i1+4]·[+8]·[+12] 를 읽음), 0xf00bb224 `ld [%o1+20]`, 0xf00baf84 `ld [%o2]` | ✅채택: "같은 꼴" 은 가정으로 적고 P3 는 그 가정 아래에서만 배제됩니다 |
| 4. 320·324·328 의 참조를 텍스트 전체(248,486 낱말)에서 다시 찾아도 969.1 과 같음(324 없음) | codex 의 전수 결과는 내 `facts969.py` 결과(`_facts.out` 107–108)와 같음; 내 스캔도 텍스트 전체를 돎 | ⚖️: 내 스캔 결과와 맞으나, 실행 시 별칭까지의 증명은 아님(codex 도 그렇게 적음) |
| 5. "기호 없는 낱말 = 국소 정적이거나 외부 객체 안쪽" 에서 틈(채움)이 빠짐; P4 의 "국소 `int`" 은 구현 가설 | 969.1 문장을 다시 읽음 | ✅채택: 셋째 가능성(채움)을 더하고, 꼴은 가설로 적습니다 |

### 969.3 ZC 탐침 방법(D287; 코딩 전 계획; 07 불변, 실기는 컴파일만; §967 꼴)
- **단위 ZC**: 텍스트 [0xf00bac54, 0xf00bb4d0) 2,172 B(969.1 의 함수 9; 앞 이웃 `_zsa_process` 0xf00ba918 828 B, 뒤 이웃 `_zsintr_hi` 0xf00bb4d0 = §961 `zsasm.s`). `__data` 0xf011fb10 부터 304 B(끝이 곧 다음 `@(#)fbutil.c`). 앞 8 B(G11 320–328)는 `00000001 00000000`.
- **자료 고정값**(ZC 안 오프셋): 외부 정의 넷 `_zs_ops` 4·`_debug_flag` 60·`_zsops_null` 188·`_zs_proto` 292, 국소 하나 0(4 B, 값 0), 재배치 낱말 열 [8, 12, 188, 192, 196, 200, 204, 208, 292, 296](VANILLA), 네 글자 이상 문자열 일곱(64·96·144·168·216·240·264), 두 글자 `"zs"` 56(스캐너가 못 잡으므로 따로 단정하고 자료 판정의 문자열 목록에 더함).
- **후보** `scratch/p969/iter/pNN/zs_common.c`(가칭 파일 이름, NN 01–08): 원본 바이트에서 씀(D024·D237). 가칭 구조체 `dev_info`·`dev_ops`(§967 과 같은 꼴)·`zsops`(콜백 여섯; 콜백 칸 0–20 만 바이트로 확인, 전체 꼴은 가설)·채널 구조체(오프셋은 풀이에서). 외부 함수는 K&R 선언.
- **새 도구** `10_tools/reconstruction/m4_sparc_zcm.py` + `test_m4_sparc_zcm.py`(`m4_sparc_edm.py` 에서 개수 단정 치환으로 만듦; 앞 도구는 바꾸지 않음):
  - 바탕 `m3p968-stage`(manifest a86ec0ab…, §968 기록 807c43b2 와 단정, 계획 968), 지문 기준 `08_build/artifacts/m3p968/tools-post.txt`(999e6571…).
  - 경로 `src/bsd/dev/sparc/zs_common.c`, 열쇠 `Z1`, run `m4p969-sparc-pNN`, 스테이지 `08_build/runs/tools/m4p969-pNN-stage`, 출력 `P969pNN__Z1__zs_common.o`, 명령은 §967 과 같은 x86 G1X `machdep.c` 줄의 SPARC 꼴.
  - `original_facts`: 함수 아홉이 이어지고 두 이웃 사이, 앞 8 B, 끝 다음 `@(#)fbutil.c `, 자료 기호 넷(외부, 위 오프셋), 문자열 일곱 + `"zs"`, 재배치 낱말이 가리키는 곳(`_zsidentify`·`_zsattach`·`_zsnull_attach`·`_zsnull_intr` ×4·`_zsnull_softint`·`_zsops_null`·`_zsops_async`), 0 의 국소 4 B 는 0·기호 없음, 끝 628–632 는 0.
  - 관문·자료 판정·판정은 §967 과 같음(LOCAL_DATA 0·크기 4, RELOC_ADDRS 위 열, `__data` 304 정확히, stderr 0 B).
  - 기록 `09_validation/reconstruction/m4-sparc-zcm-969-20261204.json`(지지된 반복 하나; 비교 두 번 같음).
- **실기** `scratch/p969/run969.sh`(`run967.sh` 꼴, 지문 기준 m3p968). 돌리기 전 LOCK·gnfsd 확인.
- **되풀이**: 바이트 차이를 보고 글을 고쳐 다음 반복(`scratch/p969/iter.tsv`). 8 번 안에 지지되지 않으면 멈추고 여쭙니다.
- **검증**: 독립 검증 `scratch/p969/verify969.py`(verify967 꼴: 프로젝트 도구 없이 원본·객체를 직접 읽고 재배치를 풀어 맞댐). 앞 검증기(D246) verify968 본문 예측: 이 절은 07·문서·스테이지·`stage_sparc.py` 를 바꾸지 않으므로 ALL OK 29 / 29.
- **하지 않는 것**: 07 변경·받아들임(따로 사용자 결정), ZA, 커밋.

### 969.4 교차검토(codex, 969.3 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. EDM 의 `original_facts` 는 상수만 바꾸면 깨짐: `prev[-1] == LOCAL_DATA` 는 LOCAL_DATA 0 에서 늘 거짓; 마지막 스캔 문자열 끝은 304 가 아니라 291; `SCCS_BEFORE`·`_zs_speeds` 검사는 앞 8 B·뒤 `@(#)fbutil.c ` 로; 자료 정의·포인터 대상 기대값도 바꿀 것 | `m4_sparc_edm.py:330` 근처(`prev` 조건)는 내가 쓴 글; python 으로 원본 304 B 를 스캔: 문자열 (64,29)…(264,27), 끝 291, `[56:59] == b'zs\0'`, `[300:304]` 0 | ✅채택: `original_facts` 를 ZC 에 맞게 다시 쓰고(국소 0 은 값 0·기호 없음만), 문자열은 스캔 오프셋 일곱을 정확히 단정하고 `"zs"` 를 더해 돌려줌 |
| 2. `data_check_e` 는 길이가 짧아도(300) 뒤가 0 이면 통과(관문의 정확한 크기가 막지만 도우미가 약함); 정확한 크기 검사를 더할 것 | `m4_sparc_edm.py` 의 `data_check`: `fits = len(db) <= len(orig)`, `tail` 이 0 이면 ok | ✅채택: `data_check_z` 에 `exact_size_ok`(길이 = 304)와 끝 0 항목 검사를 더하고, 시험에 짧은 자료·끝 항목 없음·`"zs"` 깨짐의 음성 경우를 넣음 |
| 3. 고정값(함수 아홉·이웃·DATA·304·앞뒤 바이트·자료 기호 넷·재배치 낱말 열과 대상·문자열) 모두 맞음 | 969.1 의 `_facts.out`·`_calc.out` 과 위 python 출력 | ✅사실 |
| 4. 맞춤: 0xf011fb10 은 8·16 의 배수, 32 의 배수 아님 | 969.1 `_calc.out`(328 → 나머지 0) | ✅사실(음성 시험은 맞춤 5) |
| 5. verify968 본문 예측 29/29 맞음(기록된 도구·입력 SHA 도 바뀌지 않아야 함) | verify968 의 검사는 내가 만듦(기록 도구 목록에 새 도구는 없음) | ⏭️: 실행으로 확인 |
| 6. verify967 의 "변하지 않음" 단정은 §968 뒤 상태로 바꿔야 함 | verify967 은 이 절의 앞 검증기가 아님(D246: 바로 앞 = verify968) | ⚖️부분채택: verify967 자체는 고치지 않습니다(이 절의 앞 검증기는 verify968). verify969 를 verify967 에서 옮길 때 07 단정을 §968 뒤 상태로 새로 씁니다 |

### 969.5 결과(2026-12-04; 07 불변; 지지되지 않음 — 반복 8 번을 다 써서 멈추고 여쭙니다)
- **도구**: `10_tools/reconstruction/m4_sparc_zcm.py`(139ec2b0, `scratch/p969/derive_zcm.py` 로 `m4_sparc_edm.py` 에서 개수 단정 치환; 969.4 대로 `original_facts` 를 다시 쓰고 `data_check_z` 에 정확한 크기·끝 0 항목·`"zs"` 검사를 더함), 시험 `test_m4_sparc_zcm.py`(de8f6ac0) 8 개 OK(짧은 자료·끝 항목 없음·`"zs"` 깨짐의 음성 경우 포함). `m4_sparc_edm.py` 와 그 시험은 바뀌지 않았습니다(시험 8 OK). 실행 `scratch/p969/run969.sh`, 함수별 비교 `scratch/p969/fdiff969.py`(읽기만).
- **반복**(`scratch/p969/iter.tsv`, 후보 `scratch/p969/iter/pNN/zs_common.c`; run `m4p969-sparc-p01`…`p08`, 모두 `00 0 01 0`, 지문 앞뒤 = 계획 968):
  - p01 텍스트 2,156 B(−16): 함수 넷이 재배치 밖에서 같음. p02: `char zs_flags`, do-while 대기 고리, 첨자로 도는 `zs_proto` 고리, `for (;;)` + `if (++n > 1) return` → `_zsintr` 같아짐. p03: `ZWRITE(n, v)` 를 `zszwrite(zs->zs_addr, n, zs->zs_wreg[n] = (v))`(대입 값을 인수로)로 → `_zsnull_attach` 같아짐. p04: 효과 없음. p05: `u_char zszread()` 는 영 확장을 더해 버림(+20 B), 대신 `ZWRITE(2, vec)` 가 원본의 vec 블록(복사 + `stb`, 셋째 인수 0)과 같음을 보임. **p06**: `zszread` 를 `int` 로 되돌림 → 텍스트 2,172 B·자료 304 B·관문 모두 통과, `__data` 판정 통과, 함수 여덟 MATCH.
  - 남은 차이(p06–p08 같음): `_zslevel6intr` 의 낱말 셋(함수 안 136·140·144, 10 B, 참조 차이 0). 원본은 `andcc %o0,8` / `be +5` / 지연 칸 `or %o0 → %o1`(호출 값 `%o0` 을 먼저 시험하고 복사는 지연 칸), 후보는 `or %o0 → %o1` / `andcc %o1,8` / `be +4`. p07(`v` 를 K&R 매개변수로), p08(임시 `t` 를 시험하고 `v = t`)은 바뀌지 않았습니다. 왜 원본이 `%o0` 을 시험하는지는 **모릅니다**(GCC 2.7 `expand_assignment`·cse 에 대한 내 설명은 원본 컴파일러 소스로 확인하지 않은 가설).
  - 맞은 바이트: 텍스트 2,160 / 2,172 B(재배치 밖, python), 자료 304 / 304 B.
- **기록**: `09_validation/reconstruction/m4-sparc-zcm-969-20261204.json`(a379e399) = 가장 가까운 반복 p06 의 비교, 두 번째 비교(`scratch/p969/cmp-p06b.json`)와 JSON 으로 같음. 상태 `not supported`.
- **독립 검증** `scratch/p969/verify969.py`(56158f00 에서 읽기 함수만 verify967 의 것으로 바꿈; 아래 내 오류): ALL OK **35 / 35**(`scratch/p969/verify969.out`). 기록·반복 여덟·스테이지(= m3p968 906 + 1)·run·지문·원본 사실(SECT 4,436 모두 외부, 함수 아홉, 자료 304 B·앞뒤·문자열 여덟·포인터 열)·객체(정의·국소 0 하나)·자체 재배치 평가(텍스트 차이는 `_zslevel6intr` 136/140/144 의 10 B 뿐, 자료는 모두 같음)·07 불변(PROVENANCE 1,361 줄·MODIFICATIONS 896 줄)·계획 앞부분·D287.
- **앞 검증기 본문**(D246) verify968: ALL OK **29 / 29**(`scratch/p969/verify968-body-post969.out`; 969.3 의 예측대로).
- **내 오류**: (1) verify969 의 머리말에 "읽기 함수는 verify967 에서 그대로 옮김" 이라 적고 실제로는 새로 썼습니다. 결과를 적기 전에 python 으로 두 글을 맞대어 찾았고, verify967 의 읽기 함수를 그대로 옮겨 다시 돌렸습니다(35 / 35). (2) `run969.sh` 파생 단정의 개수(`m4p967` 13 → 머리말을 먼저 바꾼 뒤 11, `p967` 2 → `scratch/p967/` 2)를 두 번 틀렸고, 단정이 쓰기 전에 잡았습니다.
- **하지 않은 것**: 07 변경·받아들임, ZA, 커밋. p09 이상은 돌리지 않았습니다(969.3 의 한도).

## 970. M4-SPARC-40 — D288: ZC `_zslevel6intr` 세 낱말의 RTL 진단과 변형 탐침(코딩 전 계획, 2026-12-04; 07 불변, 실기는 컴파일만; §951 꼴)

### 970.1 사실과 방법
- **출발점**(969.5): 후보 p06(`scratch/p969/iter/p06/zs_common.c` 15c366ac, 스테이지 `08_build/runs/tools/m4p969-p06-stage` manifest c393ccf8, 명령 `m4p969-sparc-p06.cmd` 5d501a29, 객체 `P969p06__Z1__zs_common.o` cf04dcb9). 다른 것은 모두 같고 `_zslevel6intr` 안 136·140·144 의 낱말 셋(10 B)만 다릅니다: 원본 `andcc %o0,8,%g0` / `be +5` / 지연 칸 `or %g0,%o0,%o1`, p06 `or %g0,%o0,%o1` / `andcc %o1,8,%g0` / `be +4`(지연 칸은 then 쪽의 `ld zscurr`). 원본은 호출 값이 든 `%o0` 을 시험하고, `v`(`%o1`)로의 복사는 분기 앞에 있어 지연 칸으로 옮겨졌습니다. p06 은 시험이 `v` 를 읽어 복사가 시험보다 앞서야 합니다. p06–p08 의 세 변형(대입 식 안 시험, 매개변수 `v`, 따로 둔 임시 `t`)은 같은 결과였습니다.
- **1 단계 d01(진단 run 하나)**: p06 글을 그대로 `m4p969-p06-stage` 에서 RTL 덤프 깃발(§951 의 13 개 `-dr -dj -ds -dL -dt -df -dc -dS -dl -dg -dR -dJ -dd`)을 더해 `RUNIN stage/d01` 로 한 번 더 컴파일합니다(run `m4p970-d01`). 먼저 객체가 p06 객체와 코드상 같은지(절·바이트·재배치·정의 기호; 디버그 정보는 따로 보고) 확인하고, 그다음 덤프 13 개에서 `zszread(zs->zs_addr, 2)` 호출부터 `switch` 의 `and v,6` 까지의 insn 을 패스마다 뽑아 시험 피연산자가 어느 패스에서 어느 레지스터/의사 레지스터가 되는지 봅니다(`.lreg`/`.greg` 의 레지스터 배정 줄 포함).
- **2 단계 v01(변형 run 하나, 최대 8 변형 = D288 의 한도)**: 덤프에서 본 것을 근거로, 각 변형은 p06 글에 표지 `/* plan 970 vNN */` 하나와 `_zslevel6intr` 안의 바뀐 diff 줄 6 줄 이하만 더한 것(다른 함수·자료는 그대로)입니다. 탐침 경로 `src/m4probe970/vNN/zs_common.c`(단위 경로가 아님)에 두고 변형마다 `RUNIN stage/vNN` 한 줄(덤프 깃발 포함)로 컴파일합니다. 판정은 `m4_sparc_zcm` 의 관문·`data_check_z`·`judge`(원본 자리에 고정한 L1, stderr 0 B)와 같고, 재배치 밖 차이 낱말 목록도 적습니다. 지지된 변형은 글 후보일 뿐이며, 단위 경로 탐침과 받아들임은 따로 사용자 결정입니다.
- **새 도구** `10_tools/reconstruction/m4_sparc_zcd.py` + `test_m4_sparc_zcd.py`: `m4_sparc_ckd.py` 의 일반 부분(`parse_dump`·`body`·`window`·`obj_view`·`reloc_key`)은 가져다 쓰고(그 파일은 바꾸지 않음), p06 고정값 확인·덤프 줄 만들기·d01 같음 확인·덤프 읽기·변형 스테이지/명령/비교·기록을 새로 씁니다. 판정은 `m4_sparc_zcm` 의 함수를 가져다 씁니다(그 파일도 바꾸지 않음).
- **실기**: `scratch/p970/run970d.sh`(d01), `scratch/p970/run970v.sh`(v01); `run951d.sh` 꼴, 지문 기준 m3p968. 돌리기 전 LOCK·gnfsd 확인.
- **기록** `09_validation/reconstruction/m4-sparc-zcd-970-20261204.json`(d01 같음·덤프 읽기 출력·v01 비교와 그 두 번째 비교).
- **검증**: 독립 검증 `scratch/p970/verify970.py`(verify969 꼴, 프로젝트 도구 없이), 앞 검증기(D246) verify969 본문 예측: 이 절은 07·p969 의 파일을 바꾸지 않고 계획 뒤에 덧붙이기만 하므로 ALL OK 35 / 35.
- **하지 않는 것**: 07 변경·받아들임, ZA, 커밋, 컴파일러 소스(cc1 의 `cse.c`·`combine.c` 등)에 기댄 단정(덤프에서 본 사실만 적습니다).

### 970.2 교차검토(codex, 970.1 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. `parse_dump` 는 함수 경계를 버리고 `window` 는 파일 전체에서 uid 를 고름; §951 덤프에서도 uid 가 함수 사이에 되풀이됨 → 패스마다 `;; Function zslevel6intr` 구간만 잘라 읽을 것 | python: `m4p951-d01/out/d01/in_cksum.c.rtl` 에 `;; Function` 넷, `parse_dump` 레코드 329 가운데 되풀이 uid 42 | ✅채택: 덤프는 `;; Function zslevel6intr` 부터 다음 `;; Function` 앞까지만 읽고, 지연 칸 `sequence` 와 새로 생긴 insn 도 그대로 적습니다(uid 범위로 거르지 않고 호출부터 `and v,6` 까지의 연속 구간을 내용으로 찾음) |
| 2. `body` 는 머리만 떼고 뒤 노트를 지우지 않음(머리말 설명과 다름) | python: `body()` 결과 끝이 `-1 (nil) (nil))` | ✅사실: 노트까지 그대로 보이는 것으로 씁니다(덤프 읽기에는 오히려 필요). `m4_sparc_ckd.py` 는 고치지 않습니다 |
| 3. `dump_line` 은 그대로 못 씀(옛 소스·출력 고정); p06 컴파일 줄의 `-I` 는 11 개라 `@R` 14 개 단정은 그대로 맞음; `-M` 없는 줄을 고를 것 | python: p06 cmd 의 `-M` 없는 RUN 줄에서 `-I` 11, `-imacros` 1 | ✅채택: `dump_line_z` 를 새로 쓰고(소스 `@R/src/src/bsd/dev/sparc/zs_common.c` 또는 `@R/src/src/m4probe970/vNN/zs_common.c`, 출력 `@R/stage/<d>/zs_common.o`, `EXPECT <d>/zs_common.o`), `@R` 14 개를 단정 |
| 4. 고정값 넷(c393ccf8·5d501a29·cf04dcb9·15c366ac)과 세 낱말 맞음; p06–p08 객체 코드 같음 | 969.5 의 verify969(35/35)·위 sha256sum 출력 | ✅사실 |
| 5. "원본의 복사가 지연 칸으로 옮겨졌다" 는 컴파일 과정에 대한 추론이고, 바이트는 최종 자리만 말함 | 970.1 문장을 다시 읽음 | ✅채택: 970.1 의 그 문장은 추론으로 읽습니다(이 표로 고침) |
| 6. 탐침 경로로 옮겨도 코드는 같을 것(소스는 `<sys/param.h>`·`<sys/types.h>` 만 가져옴), 다만 실제로 확인하지 않음 | 후보 12–13 줄 `#import` 둘만 있음(내 글) | ✅채택: v01 묶음에 **p06 글 그대로를 탐침 경로에 둔 대조 변형 v00** 을 넣어 p06 객체와 코드 같음(`obj_view`)을 확인하고, 이것은 한도 8 에 세지 않습니다 |
| 7. 변형 run 은 변형마다 컴파일 한 줄뿐이라 zcm 의 `-M`+컴파일 두 줄 전제(로그 00/01)를 그대로 못 씀 | `m4_sparc_zcm.py` 의 `compare_unit` 은 `00.err`·`01.err` 를 읽음(내 글) | ✅채택: 변형 j 의 stderr 는 `_log/%02d.err` 하나로 보고 0 B 를 요구합니다 |
| 8. `variant_ok`(§951)는 범위를 강제하지 않고 표지만 바꾼 변형도 받음; 6 줄 한도의 셈법을 정할 것 | python: 표지 한 줄만 더한 글을 `ckd.variant_ok` 가 True 로 받음 | ✅채택: `variant_ok_z` = 표지 줄 정확히 하나, 표지를 뺀 바뀐 diff 줄(+ 와 − 를 합해) 1–6 줄, `_zslevel6intr` 함수 밖 글은 p06 과 바이트로 같음 |
| 9. verify969 본문 예측 35/35 맞음(그 파일이 확인하는 도구·입력·p969 파일·07 이 그대로면) | codex 실행 출력 35/35; 이 절은 그 파일들을 바꾸지 않음 | ⏭️: 실행으로 확인 |

### 970.3 d01 결과(덤프에서 본 사실)와 변형 묶음 v01(코딩 전 계획)
- **d01**: run `m4p970-d01` 상태 `00 0`, stderr 0 B, 덤프 13 개 모두 있음, 다른 파일 없음, 지문 앞뒤 같음. 객체는 p06 객체와 머리(MH_OBJECT, cputype 14)·코드(절·바이트·재배치·정의 기호)가 같고, 다른 것은 디버그 정보의 소스 경로 한 줄(`/ndrv/…/m4p970-d01/src/src/bsd/dev/sparc/zs_common.c` 대 `src/src/bsd/dev/sparc/zs_common.c`)뿐입니다(`scratch/p970/equiv-d01.out`). 덤프 읽기 출력 `scratch/p970/dumps-d01.out` 293 줄(함수 `zslevel6intr` 구간만).
- **덤프에서 본 것**(`zszread(…, 2)` 호출 insn 89 부터 `switch` 의 `and v,6` insn 169 까지):
  - `.rtl`·`.jump`: insn 91 `r89 = %o0`, insn 93 `v(r72) = r89`, insn 94 `r90 = r89 & 8` — **시험은 호출 값 임시 r89 를 읽고** `v` 로의 복사는 따로 있습니다.
  - `.cse`(그 뒤 `.loop`·`.cse2`·`.flow` 같음): insn 93 이 없어지고 insn 91 이 `v(r72) = %o0`, insn 94 가 `r90 = v & 8` — **이 패스에서 시험 피연산자가 `v` 로 바뀝니다**.
  - `.combine`: insn 94 가 지워지고 insn 95 가 `compare (zero_extract v 1 28) 0`(= `andcc v,8`).
  - `.greg`: `v`(72) → `%o1`(9); insn 91 `%o1 = %o0`, insn 95 는 `%o1` 을 시험. `.dbr`: 복사 insn 91 은 시험이 읽으므로 지연 칸에 못 가고, 분기 지연 칸에는 insn 101(`ld zscurr`)이 들어갑니다(sequence 233).
  - 원본(`andcc %o0,8` / `be` / 지연 칸 `or %g0,%o0,%o1`)과 맞으려면 시험 피연산자가 `.cse` 뒤에도 `v` 가 아닌 호출 값 쪽(최종 `%o0`)으로 남아야 합니다. 그러면 복사는 시험과 무관해 지연 칸으로 갈 수 있습니다(이것은 덤프에서 끌어낸 조건이고, 원본이 그렇게 컴파일되었다는 사실은 아닙니다).
- **가설 H1**(검증 전): `v` 의 형이 `int` 가 아니면(예 `short`/`char`) `v = r89` 는 HImode/QImode 로의 복사가 되어 `.cse` 가 SImode 시험의 r89 를 `v` 로 바꾸지 못하고, `switch (v & 6)` 은 낮은 비트만 쓰므로 `and %o1,6` 그대로일 수 있습니다. 이 함수의 다른 지역 변수 `n` 이 이미 `register short` 입니다. `int` 와 같은 SImode 인 `u_int` 는 대조로 p06 과 같은 코드를 예상합니다.
- **v01 묶음**(변형 8 + 대조 v00; 각 변형은 p06 의 `\tint v;` 한 줄만 바꾸고 그 줄 끝에 표지): v01 `short v;`, v02 `u_short v;`, v03 `char v;`, v04 `u_char v;`, v05 `register short v;`, v06 `register char v;`, v07 `register u_char v;`, v08 `u_int v;`(대조, p06 과 같은 코드 예상). v00 = p06 글 그대로(탐침 경로 대조, 970.2 6 행).
- **판정**: 변형마다 `m4_sparc_zcm` 의 관문·`data_check_z`·`judge`(원본 자리 L1, stderr 0 B)와 재배치 밖 차이 낱말 목록, 그리고 v00 객체가 p06 객체와 코드상 같은지. 지지된 변형이 있으면 그 덤프에서 시험 피연산자를 다시 읽어(같은 `dumps` 읽기) H1 이 맞는지 적습니다. 지지된 변형은 글 후보일 뿐이고, 단위 경로 탐침·받아들임은 사용자 결정입니다.
- **run**: `m4p970-v01`(9 줄, `RUNIN stage/vNN`), 스테이지 `08_build/runs/tools/m4p970-v01-stage` = `m4p969-p06-stage` 복사 + `src/m4probe970/vNN/zs_common.c` 9 개; 비교는 두 번(`cmp-v01-1.json`, `-2.json` 같아야 함).

### 970.4 교차검토(codex, 970.3 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. 970.3 의 덤프 사실(insn 89/91/93/94/95/101/169/233, `.cse` 에서 r89→v, greg 72→%o1, dbr sequence 233)과 `site()` 가 두 번째 `zszread` 호출을 고름이 맞음 | 내 `dumps-d01.out` 1–293 줄과 `.dbr` sequence 233 을 열어 읽음(위 970.3 을 쓸 때) | ✅사실 |
| 2. d01 같음 요약은 뜻으로 맞음; 바이트로는 문자열 표 크기·색인도 다름 | `equiv-d01.out`: `file_equal` false, `code_equal` true, stab 차이 한 줄 | ⚖️: "코드 같음, 디버그 정보의 소스 경로(와 그에 딸린 문자열 표)만 다름" 으로 읽습니다 |
| 3. H1 은 "바꾸지 못한다" 가 지나침; 좁은 형은 확장(`sll/sra`, `and 255`)을 더할 수 있음 — 이 파일의 `register short n` 은 `.rtl` 2684–2696 줄에서 `subreg:HI` 복사 뒤 `ashift 16`/`ashiftrt 16` 부호 확장, 그 `sll/sra` 가 최종 코드에도 있음 | `.rtl` 2684–2700 줄을 엶(insn 59 `(set (reg/v:HI 71) (subreg:HI (reg:SI 83) 0))`, insn 60–61 shift 16); `fdiff-p06.out` 의 오프셋 92/96 `sll %o0,16`/`sra %o0,16` | ✅채택: H1 은 "탐침할 가설" 로만 두고, 확장이 생기면 그 변형은 지지되지 않는 것으로 적습니다 |
| 4. 이 빌드에서 `char` 는 부호 있음(`zs_flags` 시험이 `sign_extend:SI (subreg:QI …)`) | `.rtl` 3320–3340 줄: `;; Function zsintr` 안 insn 52–54 `and … 1` 뒤 `ashift 24`/`ashiftrt 24` 와 REG_EQUAL `sign_extend:SI (subreg:QI (reg:SI 81) 0)` | ✅사실(이 컴파일의 `char` 는 부호 있는 것으로 다룸); `signed char` 변형은 `char` 와 같을 것으로 예상되어 넣지 않습니다(한도 절약) |
| 5. 변형 묶음을 바꿀 것: `register int`·`signed char`·"넓은 시험+좁은 저장" 을 넣고 `register` 변형을 줄일 것; 넓은 시험 꼴은 6 줄 | `register int v` 는 이미 p01·p02·p03·p05·p07 에서 썼음(grep: `scratch/p969/iter/p0{1,2,3,5,7}/zs_common.c`), p08 은 `register int t, v`; codex 의 `t = …; v = t;` 한 줄 꼴은 한 줄에 문장 둘이라 쓰지 않고, 내가 만든 세 줄 꼴은 python 으로 7 줄(한도 초과) | ⚖️부분채택: `register int` 는 이미 해 본 것이라 ❌기각. "넓은 시험+좁은 저장" 은 채택하되 꼴은 `short v;` / `int t;` / `v = t = zszread(zs->zs_addr, 2);` / `if (t & 8)` (바뀐 diff 줄 6, `variant_ok_z` 로 확인 예정). `register char`·`register u_char` 는 빼고 `register short` 하나만 남깁니다 |
| 6. `site()` 는 뒤의 아무 `const_int 6` 에서 끝나고, 못 찾으면 소리 없이 25 레코드 창으로 끝남 | `m4_sparc_zcd.py` 의 `site()` 를 다시 읽음: `'(const_int 6)' in` 과 `a + 25` | ✅채택: 끝은 `(and:SI` 와 `(const_int 6)` 이 함께 있는 첫 레코드로만 하고, 없으면 "site end not found" 로 적습니다. 고친 뒤 d01 덤프 읽기를 새 파일로 다시 만들어 `dumps-d01.out` 과 바이트로 같은지 확인 |
| 7. 발췌는 레코드를 400 자에서 자르므로 결론은 원 덤프로 확인할 것 | 내 `dumps_text` 의 `x[:400]` | ✅채택: 결론에 쓰는 insn 은 원 덤프의 줄 번호로 적습니다 |
| 8. `obj_view` 는 stab 값과 중복 수를 빼고 비교함 | `m4_sparc_ckd.py` 의 `obj_view`: stabs 튜플이 `(name, type, sect, desc)` | ✅사실: d01 에는 영향 없음(코드 비교는 stab 을 빼고 함); v00 대조의 판정은 코드 같음만 씁니다 |
| 9. 실패한 변형도 덤프를 읽을 것 | — | ✅채택: 컴파일된 모든 변형의 덤프를 같은 `dumps` 읽기로 적습니다 |

**고친 v01 묶음**(대조 v00 + 8): v01 `short v;`, v02 `u_short v;`, v03 `char v;`, v04 `u_char v;`, v05 `register short v;`, v06 `u_int v;`(대조, p06 과 같은 코드 예상 — 예상일 뿐), v07 `short v;`+`int t;`+`v = t = zszread(zs->zs_addr, 2);`+`if (t & 8)`, v08 `u_char v;`+`int t;`+같은 두 줄(v07 의 u_char 판).

### 970.5 결과(2026-12-04; 07 불변)
- **내 잘못**: (1) `run970d.sh`·`run970v.sh` 를 만들 때 바꿀 문자열의 개수를 두 번 잘못 셌습니다(`m4p951` 10, `scratch/p951/` 2, `d01-tools-` 7). 셋 다 쓰기 전 단정에서 걸려 파일은 잘못 쓰이지 않았습니다. 다만 한 번은 실패한 단정 뒤의 `rm` 이 초안 파일을 지워 원본(`run970d.sh`)에서 다시 만들었습니다. (2) `variant_ok_z` 의 첫 판은 바뀌지 않은 줄 끝에 표지만 붙인 글도 "바뀐 줄" 로 셌습니다. 테스트가 잡았고, 표지를 떼고 diff 하도록 고쳤습니다. (3) `record` 분기 줄을 한 번 엉터리로 썼다가 실행 전에 고쳤습니다. (4) verify970 의 첫 판은 재배치를 원시 기호 색인으로 비교해 "일곱 객체가 같음" 을 BAD 로 냈습니다. v07/v08 은 `int t` 의 디버그 기호가 3 개 더 있어 색인만 3 씩 밀립니다(본문·자료 바이트는 같음). 대상 이름으로 비교하도록 고쳤습니다(고치기 전 판 `scratch/p970/verify970.before-fix.py`).
- **d01**(`m4p970-d01`): 970.3 대로입니다. 객체는 p06 과 코드가 같고, 덤프 13 개가 있습니다. 덤프 읽기 `dumps-d01.out`(293 줄, a3763ec0)은 970.4 6 행대로 `site()` 를 고친 뒤 다시 만들어도 바이트로 같았습니다.
- **v01**(`m4p970-v01`, 9 줄, 상태 모두 0, stderr 모두 0 B, 지문 앞뒤 = m3p968): 비교 두 번이 바이트로 같습니다(`cmp-v01-1.json` = `-2.json`).
  | 변형 | `zslevel6intr` 의 바뀐 부분 | 판정 | 재배치 밖 차이 낱말(본문 오프셋) |
  |---|---|---|---|
  | v00 | 없음(대조, p06 그대로) | not supported, 코드 = p06 | 1180, 1184, 1188(= 함수 안 136/140/144) |
  | v01 | `short v;` | **supported**(OBJECT_MATCH) | 없음 |
  | v02 | `u_short v;` | **supported** | 없음 |
  | v03 | `char v;` | **supported** | 없음 |
  | v04 | `u_char v;` | **supported** | 없음 |
  | v05 | `register short v;` | **supported** | 없음 |
  | v06 | `u_int v;` | not supported(`_zslevel6intr` 31 B, 낱말 9 개) | 1180–1188, 1224–1248 |
  | v07 | `short v;` `int t;` `v = t = zszread(…);` `if (t & 8)` | **supported** | 없음 |
  | v08 | v07 의 `u_char` 판 | **supported** | 없음 |
  - 지지된 일곱 객체는 본문·자료 바이트와 재배치(대상 이름)가 서로 같습니다(도구의 `obj_view` 비교와 verify970 의 독립 비교).
- **덤프에서 본 원인**(원 덤프로 확인, verify970 5 절): `int v` 에서는 `.rtl` 의 시험이 호출 값 임시 r89 를 읽지만, `.cse` 뒤 `v`(SImode)를 읽고, `v` 는 `%o1` 이라 복사가 시험 앞에 있어야 합니다. `short v` 에서는 `.cse` 뒤에도 시험이 SImode r89 를 읽고, `v` 는 따로 된 HImode 복사 `(set (reg/v:HI 72) (subreg:HI (reg:SI 89) 0))` 입니다. `.greg` 에서 시험은 `%o0` 을 읽고 복사 `(set (reg/v:HI 9 %o1) (subreg:HI (reg:SI 8 %o0) 0))` 는 시험 뒤에 놓여 지연 칸으로 갑니다. 이것은 덤프에서 본 순서이고 컴파일러 소스로 확인한 까닭은 아닙니다. `u_int` 는 같은 SImode 라 시험이 바뀌지 않고, `switch` 비교가 부호 없는 꼴로 바뀌어 더 멀어졌습니다(낱말 9 개).
- **뜻**: 바이트는 "v 가 int 보다 좁은 형" 이라는 것만 말합니다. `short`·`u_short`·`char`·`u_char`, `register` 있음·없음, 따로 둔 넓은 임시 `t` 는 바이트로 가를 수 없습니다. 고르는 것은 글의 선택이고 사용자 결정입니다. 지지된 변형은 탐침 경로(`src/m4probe970/vNN`)의 글 후보이고, 단위 경로 탐침과 받아들임은 아직입니다.
- **기록·도구**: `09_validation/reconstruction/m4-sparc-zcd-970-20261204.json`(99904ac7; d01_ok, control_ok, supported 7), `10_tools/reconstruction/m4_sparc_zcd.py`(305f4522), `test_m4_sparc_zcd.py`(891d79e1; 6 개 OK, `scratch/p970/test_zcd.out`). 변형 글 `scratch/p970/iter/v00..v08/zs_common.c`(v01 f260145d, v05 6e558513).
- **검증**: 독립 검증 `scratch/p970/verify970.py`(c4a187e1; 프로젝트 도구 없이, verify969 의 Mach-O 읽기·원본 사실·재배치 평가를 그대로 복사): **ALL OK 35 / 35**(`scratch/p970/verify970.out`). 앞 검증기(D246) verify969 본문: **ALL OK 35 / 35**(`scratch/p970/verify969-body-post970.out`; 970.1 의 예측대로).
- **다음**(사용자 결정): ZC 글 꼴을 고른 뒤(예 `short v` 또는 `register short v`), 그 꼴을 단위 경로 `src/bsd/dev/sparc/zs_common.c` 에서 한 번 탐침(§952 꼴)하고, 그다음 받아들임(07 반영)을 하는 순서입니다.

## 971. M4-SPARC-41 — D289: ZC `register short v` 꼴의 단위 경로 탐침(코딩 전 계획, 2026-12-04; 07 불변, 실기는 컴파일만; §952 꼴)

### 971.1 사실과 방법
- **글**: `scratch/p971/zs_common.c` = p06(`scratch/p969/iter/p06/zs_common.c`, 15c366ac)의 `\tint v;` 한 줄을 `\tregister short v;` 로 바꾼 것뿐입니다. 이것은 970 의 v05 글에서 표지 `\t/* plan 970 v05 */` 를 뗀 것과 바이트로 같아야 합니다(도구가 단정). 머리 주석(plan 969 문구)은 받아들일 때 고치며, 여기서는 바꾸지 않습니다.
- **스테이지** `08_build/runs/tools/m4p971-stage` = `m3p968-stage`(a86ec0ab, 906 파일) 복사 + `src/bsd/dev/sparc/zs_common.c` 하나(p06 스테이지와 같은 꼴, 그 파일만 다름).
- **run** `m4p971-sparc`: 명령은 p06 의 `-M` 줄과 컴파일 줄(`m4_sparc_zcm.commands_from(G1X, '06')`, 소스 경로 같음)에서 출력 이름만 `P971__Z1__zs_common.o` 로 바꾼 두 줄입니다. 실행 스크립트 `scratch/p971/run971.sh` 는 `run969.sh` 꼴이고, 지문 기준은 m3p968 입니다.
- **판정**(새 도구 `10_tools/reconstruction/m4_sparc_zcp.py` + 테스트; `m4_sparc_zcm` 의 `gates`·`original_facts`·`data_check_z`·`judge` 를 가져다 씀, 그 파일은 바꾸지 않음): run 무결성 → 관문 → L1(원본 자리 고정) → 자료 검사 → stderr 둘 다 0 B, 그리고 더해서
  - (a) 코드(절·바이트·재배치·정의 기호)가 970 v05 탐침 객체(`m4p970-v01/out/v05/zs_common.o`)와 같음(디버그 정보는 따로 보고),
  - (b) `-M` 출력이 p06 의 `-M` 출력(`m4p969-sparc-p06/out/_log/00.out`)과 바이트로 같음.
  - 지지 = 모두 참. 지지되어도 받아들임은 아니며, 받아들임(07 반영)은 사용자 결정입니다.
- **기록** `09_validation/reconstruction/m4-sparc-zcp-971-20261204.json`; 비교는 두 번 하고 같아야 합니다.
- **검증**: 독립 검증 `scratch/p971/verify971.py`(verify970 꼴, 프로젝트 도구 없이). 앞 검증기(D246) verify970 본문 예측: 이 절은 970 의 파일을 바꾸지 않고 계획 뒤에 덧붙이기만 하고 DECISIONS 에 D289 한 줄만 더했으므로 ALL OK 35 / 35.
- **하지 않는 것**: 07 변경·받아들임, ZA, 커밋.

### 971.2 교차검토(codex, 971.1 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. 사실 맞음: v05 − 표지 = p06 의 `\tint v;` → `\tregister short v;` 한 줄(후보 345bdd72); m3p968-stage 906 파일에 zs_common 없음; p06 스테이지 = 그 + 한 파일; `commands_from(G1X,'06')` = p06 cmd; 출력 이름만 바뀜(EXPECT 도) | python: `cand == v05 - marker True 345bdd72`, `base 906 stage 907 ['src/bsd/dev/sparc/zs_common.c'] []`, `commands_from == p06 cmd True` | ✅사실: EXPECT 도 `P971__Z1__zs_common.o` 로 바꿉니다 |
| 2. (b) `-M` 같음은 건전함: 출력은 `zs_common.o:` 대상과 상대 경로뿐, 824 B, 출력 이름·run 경로 없음 | python: 길이 824, 머리 `zs_common.o: src/src/bsd/dev/sparc/zs_co…`, `P969`·`m4p969`·`/ndrv` 없음 | ✅사실 |
| 3. (a) v05 탐침 객체와 코드 같음은 건전함(p06 = d01 = v00 의 코드 같음이 덤프 깃발·작업 디렉터리·소스 경로를 대조함). 다만 "덤프 깃발이 코드를 절대 바꾸지 않는다" 고는 하지 말 것 | verify970 4 절 첫 행(p06·d01·v00 같은 본문·자료·재배치) OK | ⚖️: (a) 는 실제 비교로만 씁니다. 디버그 정보는 ckp 의 `debug_only_nso` 꼴(순서대로 같고, 다른 것은 N_SO(형 100) 경로뿐)로 따로 판정합니다 |
| 4. verify970 본문 예측 35/35 지금 맞음 | codex 실행 출력(내가 결과 절에서 다시 돌림) | ⏭️: 실행으로 확인 |
| 5. 스테이지 검사는 새로(plan 971, `added`); 고정값은 전체 SHA-256(p06·v05 글, 후보, v05 객체, 970 기록과 그 v05 항목, p06 cmd·`-M` 출력, G1X, 기반 manifest, 지문 기준); 지문은 pre = post = m3p968 과 tools.actual = expected = TOOLS_REF; 비교 둘을 바이트로 같게 하고 기록에 고정 | `m4_sparc_zcm.py` 253 줄(`stage_check` 가 plan 969 manifest 를 단정), `m4_sparc_ckp.py` 의 `debug_only_nso` 를 읽음 | ✅채택: 새 도구 `m4_sparc_zcp.py` 가 모두 이 꼴로 합니다 |

### 971.3 결과(2026-12-04; 07 불변)
- **내 잘못**: `run971.sh` 를 만들 때 `p$NN-tools-` 의 개수를 6 으로 잘못 셌습니다(실제 7). 쓰기 전 단정에서 걸려 다시 만들었습니다.
- **run** `m4p971-sparc`: 상태 `00 0`/`01 0`, stderr 둘 다 0 B, 지문 앞뒤 = m3p968, 비교 두 번이 바이트로 같습니다(`scratch/p971/cmp-1.json` = `-2.json`).
- **판정: 지지됨**(`probe_supported` 참). L1 OBJECT_MATCH(이유 없음), 함수 아홉 모두 MATCH, 자료 검사 참, 관문 모두 참. 더해서 (a) 코드가 970 v05 탐침 객체와 같고 디버그 정보는 N_SO 소스 경로 한 쌍만 다르며, (b) `-M` 출력이 p06 과 바이트로 같습니다.
- **기록·도구**: `09_validation/reconstruction/m4-sparc-zcp-971-20261204.json`(99459fb9), `10_tools/reconstruction/m4_sparc_zcp.py` + `test_m4_sparc_zcp.py`(4 개 OK, `scratch/p971/test_zcp.out`), 글 `scratch/p971/zs_common.c`(345bdd72), 객체 `P971__Z1__zs_common.o`.
- **검증**: 독립 검증 `scratch/p971/verify971.py`: **ALL OK 27 / 27**(`scratch/p971/verify971.out`). 앞 검증기(D246) verify970 본문: **ALL OK 35 / 35**(`scratch/p971/verify970-body-post971.out`; 971.1 의 예측대로).
- **뜻**: D289 의 글(`register short v`)은 단위 경로에서 ZC 의 텍스트 2,172 B 와 자료 304 B 를 원본과 같게 만듭니다. 받아들임(07 반영: SPARC 덮어쓰기 `sparc/src/bsd/dev/sparc/zs_common.c` 새 파일, 머리 주석의 plan 969 문구 정리, PROVENANCE·MODIFICATIONS·회귀·M4 장부)은 사용자 결정입니다.

## 972. M4-SPARC-42 — D290 반영: `zs_common.c` 를 SPARC 덮어쓰기 새 파일로, 254 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-04; 실기는 컴파일만, 07 본 트리 불변; §968 꼴)

### 972.1 사실(python; `scratch/p972/_facts.out`, 스크립트 `scratch/p972/facts972.py` = §968 의 것을 ZC 이름·바탕 968·기록 971 로 고쳐 씀)
- **받아들일 글**: §971 글 `scratch/p971/zs_common.c`(345bdd72, 373 줄) — 머리 주석 6–9 줄만 고친 것(아래 972.2). 탐침 객체 `08_build/runs/m4p971-sparc/out/P971__Z1__zs_common.o`(63de6aa4; stab 331; `__text` 2172·`__data` 304; 재배치 241·10). 탐침 로그: `-M` stdout 824 B, 컴파일 stdout 0 B, stderr 둘 0 B. 기록 `m4-sparc-zcp-971-20261204.json`(99459fb9, supported; decision D289).
- **07 자리**: `07_kernel/v183.34/sparc/src/bsd/dev/sparc/zs_common.c`, common 덮어쓰기·07 본 트리의 같은 경로 모두 없음. 디렉터리에는 `EventShmemLock.s`·`espdma.c` 가 있고, `git ls-files 07_kernel/v183.34/sparc/src/bsd/dev` 는 0 줄(디렉터리 통째로 추적 안 됨).
- **바탕 run** `m3p968-cc`: RUN 506·EXPECT 254, 마지막 `V968__S4_022__espdma.o`, cmd 1e7debc9, 주석 줄 1, `zs_common` 0 번; DONE `m3p968-cc 506`.
- **스테이지** `m3p968-stage`: 906, `replaced` 73·`added` 24, 사전 검사 3, manifest a86ec0ab(`zs_common` 없음). **관문** 73(모두 참, plan 968).
- **`stage_sparc.py`** 3874 줄(398e1ae1), `SPARC_C` 63(마지막 `espdma.c` 968), 허용 계획 60 개(끝 961·964·966·968). 바뀔 옛 줄 다섯: 324(`SPARC_C` 끝), 2373(`ts`), 2374(`pre`), 3669(관문 사슬 끝), 3857(허용 계획). 시험 파일 3894 줄, 시험 83(0251d756).
- **문서**: PROVENANCE 1361 행, MODIFICATIONS 896 줄, README 줄바꿈 60·항목 61(46 번째 항목 끝 `` `--plan 968` 부터 스테이징됩니다. ``).
- **M4 장부** 383(OBJECT_MATCH 370·CODE+BSS_INFERRED 13). `m3p972-cc`·`m3p972-stage`·`08_build/artifacts/m3p972`·`m3p972-cc.cmd` 는 없습니다.
- **앞 검증기 기준점**(D246): verify971 본문 `scratch/p971/verify971.out`(8943e4df), ALL OK 27 / 27. Git HEAD `bf2959e6e`(§959–§971 커밋 안 함).
- **예측 셈**(python: `907 25 74 508 255 392 379 84 100 1362 897 33`): 스테이지 907·`added` 25, 관문 74, RUN 508·EXPECT 255, 장부 392(OBJECT_MATCH 379·CBI 13), 시험 84, 회귀 100, PROVENANCE 1362·MODIFICATIONS 897, README 앞 토큰 33.

### 972.2 방법(§968 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_zcadopt.py`, `m4_sparc_edadopt.py` 에서 개수 단정 치환으로 만듦)
1. **07 기록**(`scratch/p972/write972.py`; 단정 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 = §971 글에서 머리 주석의 6–9 줄(네 줄)만 아래 네 줄로 바꾼 것(줄 수 373 그대로, 다른 줄 바이트째 같음; 모드 644):
     ` * plans 969-971 (authored, D024/D237, D287-D290): written from the` / ` * original OPENSTEP 4.2 SPARC kernel text [0xf00bac54, 0xf00bb4d0) and` / ` * its data [0xf011fb10, 0xf011fc40).  The structure, field, macro and` / ` * static names are provisional (the original keeps no local names).`
     주석 줄만 바뀌고 줄 수가 같으므로 객체의 코드는 §971 과 같을 것으로 예상합니다(반영 비교로 확인; 예상일 뿐).
   - PROVENANCE 한 행(7 칸) `authored`: D024, SPARC 전용 새 파일, D237·D287–D290; 출처 칸 `(none; written from the original bytes)`; 가칭 이름들과 `__data` 0 의 가칭 국소 정적(§969.1), `zslevel6intr` 의 `register short v`(§970 RTL 진단, D289 의 글 선택, 바이트로는 다른 좁은 형과 가를 수 없음); 범위(텍스트 [0xf00bac54, 0xf00bb4d0) 2172 B 의 이름 아홉, `__data` 0xf011fb10 304 B), 단위 ZC 는 단서이지 원래 파일 경계의 증명이 아님(D287 나눔 P4); 파일 SHA; 기록 넷(§969·§970·§971·§972).
   - MODIFICATIONS 한 행(`| 2026-12-04 | `, `plan 972 (D290)`).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 60 그대로; 새 경로·`--plan 972` 각 한 번; 앞 토큰 33 개는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯): 머리 설명 §972 문단, `SPARC_C` 한 항목(`'src/bsd/dev/sparc/zs_common.c': 972`), 상수 `STAGE_968`·`STAGE_968_SHA`(a86ec0ab…)·`ZC972 = {경로: SHA}`, `precheck_972`(`precheck_968` 꼴, 3), 사슬 `ts`·`pre`, 관문 `(968, STAGE_968)`(74, 새 `sparc968`, 조건 `PLAN >= 972`), 허용 계획 972. 시험 `test_precheck_972`(83 → 84; 변형 고정 글은 ZC 글 안에 한 번 있는 줄을 python 으로 골라 씀).
3. **스테이지** `m3p972-stage` 예측 907·`replaced` 73·`added` 25, 사전 검사 3. **관문** 74.
4. **명령** `m3p972-cc`: `m3p968-cc` 줄(`V968__` → `V972__`, 출력 낱말만) 다음에 §971 두 줄(`-M` 그대로, 컴파일 줄 출력만 `P971__Z1__zs_common.o` → `V972__S4_023__zs_common.o`). RUN 508·EXPECT 255.
5. **실기** `scratch/p972/run972.sh`(§968 꼴; 바꿀 자리 수는 python 으로 셈하고 단정). 돌리기 전 LOCK·gnfsd. 지문 기준 `08_build/artifacts/m4p971/tools-post.txt`.
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-zc-adopt-20261204.json`):
   - 254 객체가 `m3p968-cc` 와 파일째 같고, 명령 0–505 의 상태·로그가 같음.
   - 새 객체: 코드 뷰가 §971 탐침 객체와 같음(판정 조건; 파일째 같음과 stab 은 기록만), `-M`·컴파일 로그가 탐침과 바이트째 같고 stderr 빈 것, `m4_sparc_zcm` 의 관문·`data_check_z`·L1·`judge` 로 `supported`.
   - 07 파일(= §971 글 + 머리 네 줄), PROVENANCE·MODIFICATIONS·README·D287–D290 행, 스테이지·관문.
   - **M4 장부** 383 → 392(이름 아홉 모두 OBJECT_MATCH; OBJECT_MATCH 379·CBI 13).
7. **시험** `test_m4_sparc_zcadopt.py`(§968 의 꼴). **회귀** 99 + §968 반영 비교 = 100(`scratch/p968/regress.py` → `scratch/p972/regress.py`, 새 일 `('m4_sparc_edadopt.py', 'compare', 968)`, 기준 `scratch/p968/re%d.json`, plan 925 기준 `scratch/p968/re925.json`, 도구 칸 차이는 `stage_sparc.py` 만 허용, `ALL True 100` 아니면 종료 1). **독립 검증** `scratch/p972/verify972.py`(§968 검증기 꼴, 프로젝트 도구 없음; 새 객체 재배치를 직접 풀어 고정 자리에서 원본과 같음: 텍스트 241·자료 10).
   - **앞 검증기**(D246) verify971 본문 예측: "07: no zs_common file; PROVENANCE (1361 lines) and MODIFICATIONS (896 lines) unchanged …" 하나만 BAD, `FAILURES 26 / 27`. `git status` 검사는 `bsd/dev/` 가 통째로 추적되지 않아 참으로 남는다고 봅니다(실행으로 확인).

### 972.3 하지 않는 것
링크·부팅은 하지 않습니다. 커밋은 하지 않습니다. ZA 와 다른 단위는 건드리지 않습니다.

### 972.4 교차검토(codex, 972.1–972.3 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. 머리 네 줄을 바꾼 07 글은 373 줄 그대로, 바뀐 줄 6–9, 16 B 늘고 SHA 6a646d0a…; 972.1 의 345bdd72 는 탐침 글이지 07 글이 아님 | python: 줄 수 373, 바뀐 줄 [6, 7, 8, 9], 길이 차 16, SHA 앞 6a646d0a, 새 줄 최대 71 자 | ✅채택: PROVENANCE·`ZC972` 는 07 글 SHA 를 고정하고, 반영 도구는 "07 글 = 탐침 글에서 머리 네 줄만 정해진 줄로 바꾼 것" 을 바이트로 단정합니다 |
| 2. `edadopt.py` 158–161 은 `OVL_SHA == 탐침 SHA == 기록 source SHA` 와 `ovl == p09` 를 요구하므로 그대로 못 씀 | `m4_sparc_edadopt.py` 158–161 줄을 엶 | ✅채택: 탐침 고정값(345bdd72…)과 07 고정값을 따로 두고 위 단정으로 바꿉니다 |
| 3. `stage_sparc.py` 3520–3533 의 `precheck_968` 은 스테이지 바이트와 고정값·manifest 만 보고 탐침과 같음을 요구하지 않음 | 같은 줄을 엶 | ✅사실: `precheck_972` 는 `ZC972`(07 글 SHA)로 그 꼴을 따릅니다 |
| 4. 독립 검증의 재배치 수: `__text` 원시 241 = 평가 147 + PAIR 94, `__data` 10 | python: 형 1(PAIR) 94·5 53·3 52·2 42, 합 241 | ✅채택: verify972 는 원시 수와 평가 수를 따로 단정합니다 |
| 5. EDM → ZCM 은 구조 변경: `ZCM.original_facts`·`gates`·`want_places`·`data_check_z`·`judge`(인자 열, `stderr_empty` 포함), §971 run 은 pNN 꼴이 아니므로 `ZCP.commands()`·`RID`·`CAND`·`OUT` 과 얼린 `m4p971-sparc.cmd`; 기록 971 에는 `iteration` 이 없고 decision 은 문자열 `'D289'`; 남김 단정 `P971`; 키 S4_023; 지문 기준 `m4p971/tools-post.txt`; 장부 이름 아홉·이름 없는 것 없음; `TOK33`; 치환 개수는 새로 셈; 머리 틀림·머리 밖 바뀜의 음성 시험 | `m4_sparc_zcm.py` 193–229·343–364, `m4_sparc_zcp.py` 의 `commands()`·`RID`, 기록 971 의 키(`plan`·`decision`·`run`)를 내가 쓴 대로 읽음 | ✅채택: 모두 새 도구·시험에 넣습니다 |
| 6. 972.1 의 수와 옛 줄 번호(324·2373·2374·3669·3857) 맞음 | 내 `_facts.out` 과 python 셈 출력 | ✅사실 |
| 7. verify971 본문 예측 `FAILURES 26 / 27`(07 검사 하나만 BAD) 맞음 | codex 의 메모리 모의 출력; 실행으로 확인 예정 | ⏭️: 실행으로 확인 |
| 8. 회귀 확장(99 → 100) 은 §966 → §968 의 꼴과 맞음 | — | ⏭️: 실행으로 확인 |
| 9. verify971 의 Mach-O 읽기는 `n_desc`(stab 줄 번호)를 버림; verify972 가 stab 줄을 말하려면 그 칸을 읽을 것 | verify969/970/971 의 `macho()` 는 `sx, ty, sc, de, va` 를 풀지만 `de` 를 사전에 넣지 않음(내 글) | ✅채택: verify972 는 stab 에 대해서는 기록만 하고 판정에 쓰지 않습니다(판정은 코드 뷰); 쓰려면 `de` 를 넣은 읽기를 따로 둡니다 |

### 972.5 결과(2026-12-04; 07 반영, D290)
- **내 잘못**: (a) `scratch/p972/derive_zcadopt.py` 의 남김 검사(`espdma` 가 새 도구에 없어야 함)가 기반 run 의 마지막 객체 이름 `BASE_LAST = 'V968__S4_022__espdma.o'` 까지 막았습니다. 이 줄은 정당한 쓰임이므로 그 한 줄만 검사에서 빼고 다시 돌렸습니다(첫 실행은 쓰기 전에 멈춰 파일을 쓰지 않았습니다). (b) `run972.sh` 를 만들 때 바꿀 글의 개수를 두 번 잘못 셌습니다(`m3p968` 7 → 실제 11, `scratch/p968/` 1 → 실제 2). 둘 다 쓰기 전 단정에서 걸렸고 파일은 쓰이지 않았습니다.
- **07**: 새 파일 `07_kernel/v183.34/sparc/src/bsd/dev/sparc/zs_common.c`(6a646d0a, 373 줄, 644) = §971 글(345bdd72)에서 머리 주석 6–9 줄만 바꾼 것. PROVENANCE 1361 → 1362, MODIFICATIONS 896 → 897, README 항목 46 에 한 문장(`--plan 972`). 쓰기 도구 `scratch/p972/write972.py`, 사본 `scratch/p972/*.before972`.
- **`stage_sparc.py`** 3874 → 3899 줄(bbe2538f; 바뀐 옛 줄 다섯 324·2373·2374·3669·3857, `scratch/p972/edit_stage972.py` 가 difflib 로 단정), `SPARC_C` 64, `STAGE_968`·`STAGE_968_SHA`·`ZC972`(07 글 SHA 6a646d0a 고정), `precheck_972`(항목 셋). 시험 83 → 84 OK(`test_precheck_972`, 변형 고정 글 `zsstealkey()\n`; `scratch/p972/test_stage_sparc.out`).
- **스테이지** `m3p972-stage`: 파일 907, 바뀜 73, 더함 25, 사전검사 3/3; 관문 74 모두 참(새 `sparc968`; `scratch/p972/gates.out`).
- **반영 비교**(새 도구 `m4_sparc_zcadopt.py` b293800c, `m4_sparc_edadopt.py` 에서 `scratch/p972/derive_zcadopt.py` 로 만듦; 시험 6 OK(`overlay_from_probe` 의 머리 넷 줄 음성 시험 포함), `scratch/p972/test_zcadopt.out`): run `m3p972-cc`(RUN 508, EXPECT 255, 상태 모두 0, 지문 앞뒤 = §971) 에서 받아들임 열쇠 열 모두 참. 앞 객체 254 개가 m3p968-cc 와 파일로 같고 명령 0–505 의 상태·기록도 같습니다. 새 객체 `V972__S4_023__zs_common.o` 는 §971 탐침 객체와 파일째 같고(63de6aa4; 디버그 항목 331 = 331), L1 OBJECT_MATCH(이유 없음), 자료 검사 참. 비교 두 번이 바이트로 같습니다(`scratch/p972/cmp1.json` = `cmp2.json`).
- **기록**: `09_validation/reconstruction/m4-sparc-zc-adopt-20261204.json`(8f2635b3, = cmp1). **M4 장부 383 → 392**(OBJECT_MATCH 379 + CODE_BSS_INFERRED 13; ZC 이름 아홉).
- **회귀**: `scratch/p972/regress.py` **ALL True 100**(§968 반영 비교 하나 더함; plan 925 예외는 예측대로 문서 넷만 다름; 도구 칸 차이는 `stage_sparc.py` 만; `scratch/p972/regress.out`).
- **검증**: 독립 검증 `scratch/p972/verify972.py`: **ALL OK 33 / 33**(`scratch/p972/verify972.out`; 재배치 텍스트 원시 241 = 평가 147 + PAIR 94, 자료 10; 디버그 항목은 기록만). 앞 검증기(D246) verify971 본문: **FAILURES 26 / 27**(`scratch/p972/verify971-after972.out`) — BAD 는 "07: no zs_common file …" 하나뿐이며, 이 절이 07 에 파일과 행을 더했으므로 972.2 의 예측대로입니다(972.4 표 7 행도 이 실행으로 확인).
- **다음**: D285 의 차례대로 ZA 입니다(조사·탐침 계획은 사용자 결정 뒤). §959–§972 는 커밋하지 않았습니다.
