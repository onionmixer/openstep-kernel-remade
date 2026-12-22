# 커널 소스 복원 작업계획 — 보관 §1043–1057

`02_plan/RECONSTRUCTION_PLAN.md` 의 §1043–1057(SPARC M4 의 끝과 M6: SPARC 콘솔·이벤트 C 파일 셋의 탐침과 반영(§1043·§1044, D381·D382), M4 뒤의 남은 일 조사(§1045, D383), 자료 파일 열하나(§1046–§1049, D384–D387), M6 조사(§1050·§1053, D388·D391), ObjC 배치 도구와 락 셋(§1051·§1052, D389·D390), 락 뒤의 다섯(§1054·§1055, D392·D393), `IOTokenRing`·`SCSIDiskThread`(§1056·§1057, D394·D395))를 절 번호·내용 그대로 옮긴 보관본입니다(2026-12-22, D026 방식, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 본문은 `---` 아래부터입니다.

---

## 1043. M4-SPARC-111 — D381: ObjC 조각 41 항목을 M6 목록으로 옮김 + C 파일 셋 [0xf00bdce4, 0xf00bf194) 5,296 B·39 항목(`BasicConsole.c`·`FBConsole.c`·`ev.c`)의 바이트 탐침(코딩 전 계획, 2026-12-21; 07 불변, 실기 컴파일만; §1040 꼴)

### 1043.1 사실(python; `scratch/p1043/facts1043.py` → `_facts.out`; 훑기는 §1024 의 `flow.py`)
- **목록 옮김**: §1042 의 열한 조각(41 항목·7,476 B; ObjC 파일 여섯의 일부)을 M4 의 남은 목록에서 빼고 M6 목록에 넣습니다. 사용자가 확정했습니다(D381). M4 에 남는 것은 110 항목·25,428 B(이번 39 항목·5,296 B 와 멈춰 둔 `scsi_control` 71 항목·20,132 B)입니다. M4 장부(865)는 받아들인 함수만 세므로 그대로입니다.
- **네 덩이**(이어져 있음)

| 덩이 | 텍스트 | B | 항목(이름 없음) | 자료 |
|---|---|---|---|---|
| S(열린 일곱) | [0xf00bdce4, 0xf00bddac) | 200 | 7(6) | 없음 |
| B(`BasicConsole.c`) | [0xf00bddac, 0xf00bdef0) | 324 | 5(4) | 없음 |
| F(`FBConsole.c`) | [0xf00bdef0, 0xf00befbc) | 4,300 | 23(22) | [0xf0120550, 0xf0120a48) 1,272 B: `_ohlfs12` 1,152, 글 셋 +1152·+1192·+1232(내용의 끝 1,269) |
| E(`ev.c`) | [0xf00befbc, 0xf00bf194) | 472 | 4(1) | [0xf0120a48, 0xf0120ae8) 160 B: 낱말 셋(글 둘을 가리키는 포인터와 0), 글 넷 +16·+40·+64·+112 |

- `__bss`·공통 기호 없음. `unimp` 없음. 갈래표는 0xf00be15c 안의 둘(45 + 10 낱말, 함수 안 +300·+924).
- **주소의 아래 부분을 넣는 명령**(덩이 첫머리부터): S 없음, B 넷, F 열넷, E 열셋. F 의 둘(0xf00bed28·0xf00bed64)은 흐름을 따라야 보이고(`sethi` 가 갈래의 지연 칸에 있음), 줄 차례로 훑으면 거짓 짝이 하나 생깁니다(0xf00bed4c). `_facts.out` 의 `LO` 줄은 상수와 거짓 짝이 섞여 있어 쓰지 않고, 자리는 `_check1043codex.out` 의 것입니다.
- F 의 0xf01203d0 은 `ohlfs12 − 32 × 12` 입니다(자료 첫머리보다 384 B 앞을 가리킴). 오브젝트 안의 재배치는 자료 절 밖을 가리키게 되므로 "행선지가 제 절 안" 관문(`targets_inside`)에 걸립니다. 이 한 곳만 미리 예외로 못박습니다.
- **구조체**: `IOConsoleInfo` 32 B 는 07 의 `bsd/dev/i386/ConsoleSupport.h` 와 같은 칸입니다. FB 의 `priv` 84 B: 화면 너비 0·높이 4, 모드 8, 창의 원점 12·16, 줄의 글자 수 20·화소 24, 열의 글자 수 28·화소 32, 커서 줄 36·칸 40, 색 다섯 44–60, 제목 있음 64, ANSI 상태 68·칸 셋 72–74·포인터 76, 저장한 네모 80. 너비와 높이는 부호 없는 나눗셈과 비교(`srl`, `bgu`)로 쓰입니다.
- **그림 호출**(가칭의 형): `_sparcfbFillRect(0, &r, 색)`, `_sparcfbInvertRect(0, &r)`, `_sparcfbDrawRect(0, &r, 1 또는 2, 자료)`, `_sparcfbMoveRect(0, &r, x, y)`, `_sparcfbSaveRect(0, &r)`, `_sparcfbRestoreRect(0, 저장)`, `_sparcfbClearDisplay(0, 색)`, `_sparcfbRestoreMode(0)`. `r` 은 16 비트 넷(x, y, 너비, 높이)입니다. `_sparcfbs[0]` 이 가리키는 구조체의 +40·+44 가 화면 너비와 높이입니다(1043.5 에서 바로잡음: `_sparcfbs` 는 68 B 구조체들을 가리키는 포인터 하나).
- **Darwin 0.1 `bsd/dev/i386/FBConsole.c` 와 다른 점**(원본에서 봄): `FBPutC` 첫머리에 그래픽 모드 검사 없음; `m` 은 한 번에 2 를 뺌; 값 4 의 글자(`eot`)에서 커서가 한 칸 감(Darwin 은 `del`); 올리기는 네모(x, y+12, 너비, 높이−12)를 (x, y)로 옮긴 뒤 칸을 0 으로, 줄을 하나 빼고 줄 끝까지 지움; `SetTitle` 은 앞뒤 색을 바꾸는 대신 다 쓴 뒤 네모를 뒤집음; `Init` 은 화소 깊이를 가리지 않고 색 다섯이 정해져 있음(0x666666·0xffffff·0·0x666666·0x999999), 경고 창은 320 × 200, 글 창은 640 × 480; `DrawRect`·`EraseRect` 는 그리며 1132 × 832 를 가운데에 놓음.
- **B 의 크기 함수**: 0xfeffe000 의 +22 가 19 일 때만 +80(열)·+81(줄)을 읽음. 이 주소는 받아들인 `fillsysinfo.c` 의 표에 `"eeprom"` 으로 있습니다. 이름은 가칭입니다.

### 1043.2 방법
1. 새 도구 `10_tools/reconstruction/m4_sparc_bcm.py`: `m4_sparc_fpar.py` 에서 단언 치환으로 만듭니다(앞 도구 불변). 자료의 재배치 검사는 `m4_sparc_acfm.py` 의 것을 유닛마다 쓰도록 합니다. 바탕 스테이지 `m3p1041-stage`(951 파일, 4e0d73dd, §1041 기록 f386f5f6 에 고정).
2. 유닛 다섯, 실기 run 하나 `m4p1043-sparc-pNN`(명령 열), 앞뒤 도구 지문, 최대 30 번. 진단 run 은 따로 세고 후보로 쓰지 않습니다.

| 유닛(가칭 파일) | 글 | 자리 |
|---|---|---|
| `BasicConsoleJ` | 머리 + S + B | [0xf00bdce4, 0xf00bdef0) 524 B·12 |
| `ConMisc` | 머리 + S | S |
| `BasicConsole` | 머리 + B | B |
| `FBConsole` | 제 글 | F |
| `ev` | 제 글 | E |

3. 꼴: J = `BasicConsoleJ`·`FBConsole`·`ev`, K = `ConMisc`·`BasicConsole`·`FBConsole`·`ev`. S 가 `kmGraphics.m` 의 끝이라는 꼴은 ObjC 파일이라 여기서 시험할 수 없습니다. S 는 밖을 부르지도 가리키지도 않으므로 두 꼴이 함께 맞을 것으로 봅니다(그러면 바이트로 가를 수 없음).
4. 관문은 §1040 의 것에서 다음만 바뀝니다: 유닛마다 갈래표·밖의 이름·LO10 자리를 정확히, 공통 기호 없음; 자료의 이름은 F 의 `_ohlfs12` 하나, 지역 자료 기호는 E 의 +0 하나; 포인터 낱말은 E 의 둘만(+0 → +40, +4 → +16; 4 바이트, 같은 절 안의 지역 재배치), F 는 0 개; 글의 자리(글꼴 1,152 B 안은 글 찾기에서 뺌: 거기서 거짓 첫머리 14 가 나옴); `targets_inside` 의 예외는 유닛 `FBConsole` 의 +508(HI22)·+512(LO10) 두 재배치이고 절은 `__DATA,__data`, 행선지는 그 첫머리 − 384 일 때만.
   - 원본 검사는 지연 칸과 무효 비트를 지키는 길 따라가기로 참조를 모으고, 제 텍스트·제 자료·글꼴 −384 를 뺀 나머지가 밖의 이름과 정확히 같은지 봅니다. EEPROM 의 고정 주소 셋은 따로 봅니다. 함수 이름은 유닛 사이에서 겹치지 않게 가칭을 둡니다.
5. 판정: `__bss` 가 없으므로 `supported`(OBJECT_MATCH)만 합격입니다. 유닛마다 따로 판정합니다.
6. 글: F 는 07 의 x86 `FBConsole.c`(Darwin 0.1 과 거의 같음, D030)의 함수 차례와 주석 없는 뼈대를 따르고 다른 곳은 바이트에서 씁니다. E 는 07 의 x86 `ev.c` 를 따르고 `_createEventShmem` 은 바이트에서 씁니다. S 와 B 는 바이트에서 씁니다(D024). 헤더는 스테이지에 있는 `bsd/dev/i386/ConsoleSupport.h`·`FBConsPriv.h`·`ohlfs12.h` 를 읽기만 합니다(SPARC 쪽 헤더를 둘지는 받아들일 때 정함).
7. 출처 재기: 지지된 글을 §1019 의 도구로 참조 파일 모두와 견줍니다.
8. 시험 `test_m4_sparc_bcm.py`, 비교 두 번, 독립 검증 `scratch/p1043/verify1043.py`, 앞 검증기는 `verify1042_archived.py` 하나(D246). **예측 BAD 둘**(22/24): "plan … D380 last", "git …".

### 1043.3 하지 않는 것
07·앞 도구·앞 기록 변경, 받아들임, 링크·부팅, 푸시는 하지 않습니다. ObjC 조각의 글은 쓰지 않습니다(M6). `scsi_control` 은 멈춘 그대로입니다(D311·D319). SunOS·gpl·linux 글은 열지 않습니다.

### 1043.4 codex 교차검토와 판정(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 9; 확인은 `scratch/p1043/check1043codex.py` → `_check1043codex.out` 과 `scratch/p1042/_piece3.out`)
| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 네 덩이·자료·목록 셈이 맞음 | 내 python: 항목 39, 크기와 자료 끝 같음 | ✅ |
| LO10 자리: B 252·264·288·300, F 열넷, E 열셋; 줄 차례로 놓치는 것은 둘 | 제 길 따라가기(지연 칸·무효 비트·부름의 레지스터 버림)로 같은 자리와 행선지 | ✅ |
| `_facts.out` 의 `LO` 줄은 예상 목록으로 쓸 수 없음 | 상수와 거짓 짝이 섞여 있음; E 의 둘은 제 스크립트가 `nop`(`sethi 0,%g0`)을 짝의 앞부분으로 본 잘못 | ✅ **제 잘못**; 쓰지 않음 |
| `FBPutC` 의 네 차이와 두 표, 부호 | 표 45·10 낱말, `ldub`/`sll`·`sra`, `bge`·`bl` | ✅ 올리기의 차례를 고쳐 적음 |
| `SetTitle`·`InitWindow` 의 네모 인자와 차례는 x86 글과 같고, 다른 것은 뒤집기·저장 | 명령을 줄마다 읽음; 컴파일로 다시 봄 | ⚖️ **제가 놓침**: `InitWindow` 안쪽 윗선의 색이 다름(1043.5) |
| `Init` 은 앞의 모드가 경고가 아닐 때만 화면을 지움, 모드 2 는 그냥 끝남 | 0xf00bec08 +112–+168 | ✅ |
| x 의 자르기는 16 비트에서(0xfffc), 너비는 32 비트에서(−4) | 낱말 0x1300003f·0x921263fc, 0x960afffc | ✅ |
| 크기 함수는 부호 있게 읽어 부호 없는 16 비트로 견줌 | 0xf00bddf8 +32–+60 | ✅ |
| `createEventShmem` 의 인자와 돌려주는 값; 실패 때 잡은 메모리를 돌려주지 않음 | 0xf00beff8 전체 | ✅(원본의 이상한 점으로 적어 둠) |
| `targets_inside` 는 글꼴 참조의 HI22·LO10 두 재배치 모두 예외가 있어야 함; L1 은 절의 이동량으로 셈해 문제없음 | `m4_sparc_fbm.py:141-173`, `l1_sparc.py:135-176` | ✅ 채택: 자리 둘을 못박음 |
| `original_ok` 는 줄 차례 훑기라 고쳐야 함; 제 자료와 글꼴 −384 는 밖의 이름에서 뺌 | `m4_sparc_fpar.py` 의 해당 함수 | ✅ 채택 |
| ACFM 의 포인터 검사는 `C_PTRS` 고정이고 밖의 기호도 받아들임 | `m4_sparc_acfm.py` 의 `data_relocs_check` 마지막 줄 | ✅ 채택: 유닛마다, 지역만 |
| 글꼴 안에서 거짓 글 첫머리 14 | python: 14(+12 부터) | ✅ 채택 |
| J 안에서 B 의 자리는 452·464·488·500 | python: +200 | ✅ |
| "색이 하나뿐" 은 모호함 | 글을 다시 읽음 | ✅ 고침 |

### 1043.5 실행(2026-12-21)
- 도구 `m4_sparc_bcm.py`(`scratch/p1043/make_bcm.py` 가 만듦)와 시험 13/13. 원본 검사 참.
- **p01**: `BasicConsole` 5/5, `FBConsole` 은 23 가운데 13 이 제자리에서 같음. `ev` 는 `sys/types.h` 가 빠져 컴파일되지 않음. 일곱 함수(S)는 2/7.
- **관문을 p01 뒤에 하나 고침**(codex 는 보지 않음): `ev` 가 읽어야 하는 커널 헤더 `kern/cpu_number.h` 가 `master_cpu` 를 공통 기호(8 B)로 정의합니다. 유닛 `ev` 에서만 이 하나를 허락하고, 원본에서 이 기호가 `__common` 에 있음을 원본 검사에 넣었습니다(D136 과 같은 생각). 다른 유닛에는 공통 기호가 없어야 합니다.
- **진단 run 다섯**(`m4p1043-diag-s1`·`s2`·`f1`–`f3`)으로 찾은 꼴:
  - `is_upper`·`is_lower`: 비교를 그대로 돌려주지 않고 `if` 와 `return` 둘. `get_number`: `for` 고리에서 `n * 10 + (*s - '0')`.
  - `Restore`: `!=` 를 먼저 봄. `Erase`: y 를 먼저 셈. `SetTitle`: 저장한 원점의 선언 자리.
  - 네모의 네 칸은 모두 부호 없는 16 비트(x 의 자르기가 0xfffc).
  - `Init`: `_sparcfbs` 를 선언에서 한 번 읽어 변수에 둠. `_sparcfbClearDisplay` 가 번호에 68 을 곱하므로 `_sparcfbs` 는 68 B 구조체들을 가리키는 포인터입니다(계획의 "포인터 배열" 꼴 적기를 바로잡음).
  - `InitWindow`: 프레임이 8 B 더 큼(쓰이지 않는 지역 변수로 맞춤). 안쪽 윗선을 앞 색으로 그림(x86 글은 바탕 색). 1043.4 에서 "인자가 x86 과 같음" 이라고 확인한 것은 이 색을 놓친 것입니다.
- **p02**: 다섯 유닛 모두 합격. 비교 두 번이 바이트째 같음.

### 1043.6 결과
| 유닛 | 텍스트 | 함수 | 자료 | 판정 |
|---|---|---|---|---|
| `BasicConsoleJ`(S + B) | 524 B 같음 | 12/12 | 없음 | `supported`(OBJECT_MATCH) |
| `ConMisc`(S) | 200 B 같음 | 7/7 | 없음 | `supported`(OBJECT_MATCH) |
| `BasicConsole`(B) | 324 B 같음 | 5/5 | 없음 | `supported`(OBJECT_MATCH) |
| `FBConsole`(F) | 4,300 B 같음(갈래표 55 낱말) | 23/23 | 1,269 B 같음 + 끝 0 셋 | `supported`(OBJECT_MATCH) |
| `ev`(E) | 472 B 같음 | 4/4 | 160 B 같음 | `supported`(OBJECT_MATCH) |

- 꼴 J(일곱 함수와 `BasicConsole` 이 한 파일)와 꼴 K(두 파일) 모두 맞습니다. **일곱 함수가 어느 파일의 것인지는 바이트로 정해지지 않습니다.** 앞의 ObjC 파일 `kmGraphics.m` 의 끝이라는 꼴은 시험하지 않았습니다.
- **바이트로 정해지지 않는 글**: `is_upper` 꼴 셋, `get_number` 의 더하는 차례, `SetTitle` 의 선언 자리, `Init` 에서 포인터를 넣는 자리, `InitWindow` 의 쓰이지 않는 8 B 가 무엇이었는지, 두 콘솔 파일이 `driverkit/generalFuncs.h` 를 읽었는지(읽으면 공통 기호 `master_cpu` 가 생김; 후보는 세 함수를 직접 선언함).
- **출처**(§1019 도구, 참조 6,001 파일): `FBConsole.c` 는 Darwin 0.1 `bsd/dev/i386/FBConsole.c` 와 가깝고(`SetTitle` 0.915, `FBPutC` 0.881, `InitWindow` 0.856; 이어 같은 곳 가장 긴 것 261 낱개), `ev.c` 는 Darwin 0.1 `bsd/dev/ev.c` 와 가깝습니다(`destroyEventShmem` 0.997, `createEventShmem` 0.766; 118 낱개). 둘 다 D030 이 말하는 파일이므로 고지 없이 "nearly the same as Darwin 0.1 …" 을 머리에 적었습니다. `BasicConsole.c` 는 100 낱개 이상인 함수 가운데 가까운 것이 없습니다.
- 기록 `09_validation/reconstruction/m4-sparc-fbconsole-1043-20261221.json`(638367af; 두 번 만들어 같음; M6 으로 옮긴 열한 조각의 목록도 들어 있음). 독립 검증 `scratch/p1043/verify1043.py` 40/40, `verify1042_archived.py` 22/24(예측한 둘).
- **원본의 이상한 점**(그대로 둠): `InitWindow` 안쪽 윗선의 색; `createEventShmem` 은 `vm_map_find` 가 실패하면 잡은 커널 메모리를 돌려주지 않음; 크기 함수는 고정 주소 0xfeffe000 을 읽음.
- 07 은 바꾸지 않았고 받아들인 것은 없습니다. M4 장부는 865 그대로이고, 남은 것은 110 항목·25,428 B(M6 으로 옮긴 41 항목·7,476 B 를 뺀 수)입니다.
- **다음 제안(사용자 결정)**: §1044 = 세 파일(39 함수, 5,296 B)을 07 에 반영. 장부는 이름 있는 여섯이 더해져 871 이 되고 `scsi_control` 71 항목·20,132 B(D311·D319 로 멈춤)만 남습니다. 정할 것: 일곱 함수를 `BasicConsole.c` 에 함께 둘지(권함: 꼴 J — 근거 없는 파일 이름을 하나 덜 만듦) 따로 둘지.

## 1044. M4-SPARC-112 — D382: §1043 p02 의 39 함수(PROM 콘솔·프레임 버퍼 콘솔·이벤트 드라이버 지원)를 SPARC 덮어쓰기 새 파일 `BasicConsole.c`·`FBConsole.c`·`ev.c` 로 07 에 반영(코딩 전 계획, 2026-12-21; 실기는 컴파일만; §1041 꼴)

### 1044.1 사실(python; `scratch/p1044/facts1044.py` → `_facts.out`)
- 새 파일 셋(D382, 꼴 J)

| 파일(`07_kernel/v183.34/sparc/` 아래) | 텍스트 | 함수(이름 있음) | 자료 |
|---|---|---|---|
| `src/bsd/dev/sparc/BasicConsole.c` | [0xf00bdce4, 0xf00bdef0) 524 B | 12(2) | 없음 |
| `src/bsd/dev/sparc/FBConsole.c` | [0xf00bdef0, 0xf00befbc) 4,300 B(갈래표 55 낱말) | 23(1) | [0xf0120550, 0xf0120a48), 내용 1,269 B |
| `src/machdep/sparc/ev.c` | [0xf00befbc, 0xf00bf194) 472 B | 4(3) | [0xf0120a48, 0xf0120ae8) 160 B |

- 세 경로는 07 의 SPARC 덮어쓰기와 바탕 스테이지에서 비어 있습니다(x86 것은 `i386/` 아래에 따로 있음). 파일 이름은 x86 의 이름을 따른 가칭입니다.
- 바탕: `m3p1041-cc`(596 RUN·299 EXPECT, 마지막 `V1041__S4_067__fpu_sim.o`, cmd 25ff4bca), `m3p1041-stage`(951·replaced 73·added 69, 4e0d73dd), 관문 97, `SPARC_C` 109, `stage_sparc.py` 737493d3, 그 시험 9d9b49dc, PROVENANCE 1,406(ddf86d73)·MODIFICATIONS 967(c1c4be38) 줄, README e7a6cabb, `__bss` 가 있는 객체 39, §1041 기록 f386f5f6, §1043 기록 638367af.
- 새 외부 정의 일곱: `_BasicAllocateConsole`·`_FPMsg`, `_FBAllocateConsole`·`_ohlfs12`(자료), `_createEventShmem`·`_defaultEventSources`·`_destroyEventShmem`. 바탕 299 객체의 정의·공통 기호와 겹치지 않고, 바탕에서 이 이름을 찾는 객체도 없습니다(풀리는 이름 0). 원본에서 부르는 곳은 아홉입니다: `_BasicAllocateConsole` 0xf00bc1e4(`_kminit`)·0xf00bd620(`_DoAlert`), `_FBAllocateConsole` 0xf00bc6c4·0xf00bcd00·0xf00bd470·0xf00bd6b8, `_createEventShmem` 0xf00d2ae4, `_destroyEventShmem` 0xf00d2c38, `_defaultEventSources` 0xf00d4308. `_FPMsg` 는 부르는 곳이 없습니다. 이 자리들이 M6 의 ObjC 파일이라는 것은 추정이고 여기서 정하지 않습니다.
- 밖에서 쓰는 이름은 5·15·17 이고, 이 가운데 **열하나는 바탕에 정의가 없습니다**(링크할 때의 일감): `FBConsole` 의 `_sparcfbs` 와 `_sparcfbClearDisplay`·`DrawRect`·`FillRect`·`InvertRect`·`MoveRect`·`RestoreMode`·`RestoreRect`·`SaveRect`(아홉), `ev` 의 `_IOGetKernPort`·`_kernel_pmap`(둘). 원본에서 `_kernel_pmap` 은 공통 기호 자리(0xf013c100)에, 나머지는 텍스트나 자료에 있습니다. `_kernel_map`·`_page_mask`·`_page_shift` 는 바탕에서 공통 기호로만 있습니다.
- `ev.o` 는 공통 기호 `_master_cpu`(8 B) 하나를 가집니다(§1043.5). 바탕의 123 객체가 같은 크기로 이미 가지고 있습니다.
- **원천과 고지**
  - `FBConsole.c`·`ev.c` 는 D030 이 말하는 Darwin 에만 있는 파일의 SPARC 쪽이고 글이 Darwin 0.1 과 거의 같습니다(§1043.6). 고지 없이 "authored" 로 두고 파일 머리·PROVENANCE·MODIFICATIONS 에 "nearly the same as Darwin 0.1 …" 과 큰 차이를 적습니다. 차례와 짜임은 07 의 x86 `FBConsole.c`·`ev.c` 를 따랐으므로(§1043.2) 그것도 적습니다. `ev.c` 의 다른 점은 `shmem_pfn`, 쪽을 넣는 고리 대신 `vm_object_special`, `IOLog` 대신 `printf` 입니다. NeXTMach `nextdev/ev.c` 는 `evmmap` 을 쓰는 옛 이벤트 드라이버로 다른 파일입니다(D030 이 `bsd/dev/ev.c` 를 이름으로 듦).
  - `BasicConsole.c` 는 "authored"(D024)입니다. **1043.6 에서 빠뜨린 것**: "100 낱개 이상인 함수 가운데 가까운 것이 없다" 만 적었으나, 짧은 `get_number`(71 낱개)는 Mach4 `i386/kernel/i386at/kd.c` `kd_atoi`(1701–1716 줄)와 0.647 로 가장 가깝습니다(§1043 기록에는 있음). 하는 일도 같습니다(숫자가 없으면 −1 을 넣고, 쓴 글자 수를 돌려줌). `is_upper`·`is_lower` 도 같은 파일의 `kd_isupper`·`kd_islower`(2155–2169 줄)와 0.706 으로 가장 가깝고 하는 일이 같습니다(`scratch/p1044/kd1044.py`: 참조 6,001 파일을 모두 맞대어 봄). §1043 의 재기는 짧은 함수의 후보를 먼저 거르기 때문에 이 둘을 놓쳤습니다. p02 머리말의 "no reference text has these functions" 는 틀린 말이라 n01 에서 고칩니다.
  - 이 세 함수의 글은 바이트와 컴파일 변형(`v1.py`·`v3.py`, 01:28–01:29)으로 썼고 참조 파일과 견준 것(`sim/scan.json`, 01:31)은 그 뒤입니다. 이름과 글이 달라 고지를 넣지 않고, 같은 일을 하는 함수가 거기 있다는 것을 머리말과 행에 적습니다. 고지를 넣을지는 사용자 판단입니다(D017).
- 일곱 함수(con_null0–con_null2)로 가는 부름·주소 낱말·`sethi` 로 만든 주소는 원본 텍스트와 자료에서 찾지 못했습니다(python 훑기). 어느 파일의 것인지는 바이트로 정해지지 않고, `BasicConsole.c` 에 두는 것은 사용자 선택입니다(D382).
- 새 파일은 x86 쪽 머리 파일 `bsd/dev/i386/ConsoleSupport.h`·`FBConsPriv.h`·`ohlfs12.h` 를 §1043 때 그대로 읽습니다. SPARC 쪽 경로를 새로 만들 근거가 없어 두고, 근거 노트에 적습니다.

### 1044.2 방법
1. **n01 글**(`scratch/p1044/make_n01.py`): `BasicConsole.c` = 제 머리말 + p02 `H.body` 의 첫 `#import` 부터 + `S.body` + `B.body`; `FBConsole.c`·`ev.c` = 제 머리말 + `F.body`·`E.body` 의 첫 `#import` 부터(모두 바이트 그대로). 고치는 데 세 번(n01–n03)까지만 씁니다.
2. **글 탐침(07 을 고치기 전)**: 스테이지 `m4p1044-nNN-stage`(m3p1041-stage + 세 파일), run `m4p1044-sparc-nNN`(p02 run 의 J·F·E 여섯 줄, 나가는 이름과 `BasicConsole` 의 원본 경로만 바꿈: p02 의 유닛 파일 이름은 `BasicConsoleJ.c`). 관문·자료 검사·`judge` 는 `m4_sparc_bcm.py` 의 것을 그대로 쓰되, §1041 도구에 없는 `pointer_fields_ok` 를 함께 봅니다. 탐침 유닛 이름 `BasicConsoleJ` 와 파일 이름 `BasicConsole` 은 표 하나로만 잇습니다(같은 모듈에 5 함수만의 유닛 `BasicConsole` 이 따로 있어 잘못 고르면 다른 것이 통과함). 셋 다 `supported`(OBJECT_MATCH)여야 하고, p02 객체와 디버그 기호 말고는 모두 같아야 합니다(기호의 차례도). 절의 집합은 유닛마다 정확히, 공통 기호는 `ev` 의 `_master_cpu` 8 B 하나뿐, `__bss` 없음.
3. **07 기록**(`scratch/p1044/write1044.py`): 파일 셋(644), PROVENANCE 세 행, MODIFICATIONS 세 행, README 46 번 항목 끝 한두 문장, 새 근거 노트 `06_reconstruction/evidence/sparc-BasicConsole-FBConsole-ev.md`. 앞 노트·앞 파일은 고치지 않습니다.
4. **되돌린 나무**: 새 도구 `pre1044_tree.py`·`pre1044.json` 이 새 파일 셋과 문서의 §1044 행·문장만 뺍니다. 그 안에서 `pre1041_tree.py` 를 그대로 돌립니다.
5. **`stage_sparc.py`**: `--plan 1044`(`SPARC_C` 셋, `PS1044`, `STAGE_1041`, `precheck_1044`). 관문은 먼저 `pre1044_tree.py` 나무로 옮겨 `sparc1041` 을 만들고 그 안에서 앞의 것을 그대로 만듭니다. 시험 `test_precheck_1044`.
6. **전체 재컴파일** `m3p1044-cc`: 바탕 596 줄(접두 `V1044__`) + 탐침 여섯 줄(나가는 이름 S4_068 `BasicConsole.o`, S4_069 `FBConsole.o`, S4_070 `ev.o`), `m3p1044-stage` 에서. 바탕 299 객체와 로그 596 개는 파일째 같아야 합니다.
7. **반영 비교**(새 도구 `m4_sparc_bcadopt.py compare`, 두 번 같음): §1041 의 조건에서 기호 검사만 바뀝니다 — 새 정의는 정확히 위 일곱, 새 공통 기호는 정확히 `ev` 의 `_master_cpu` 8 B(바탕에도 공통 기호로, 같은 크기로, 있고 정의는 없음; `ev.o` 안에 이 기호를 가리키는 재배치 없음), 풀리는 이름 없음, 정의가 없는 밖의 이름은 정확히 위 열하나.
8. **시험·회귀·검증**: 새 도구 시험, stage 시험, 회귀 123 + §1044 만 되돌린 나무에서 `fpadopt compare` = 124, 독립 검증 `scratch/p1044/verify1044.py`, 앞 검증기 `verify1043.py`.

### 1044.3 예측
- 스테이지 954·replaced 73·added 72. 관문 98. RUN 602·EXPECT 302. `SPARC_C` 112. PROVENANCE 1,409·MODIFICATIONS 970 줄. `__bss` 객체 39.
- M4 장부 865 → **871** = OBJECT_MATCH 735(+6) + CBI 136. 이름 없는 static 함수 33 과 자료 `_ohlfs12` 는 세지 않습니다. 남은 M4 71 항목·20,132 B(`scsi_control` 묶음뿐).
- `verify1043.py`: BAD 는 "plan … D381 last" 와 "git …" 둘, 38/40.

### 1044.4 하지 않는 것
링크·부팅·커밋·푸시. 앞 도구·기록·근거 노트 변경(`stage_sparc.py` 와 그 시험에 새 계획을 더하는 것은 예외). 몸의 코드 변경(원본의 이상한 점도 그대로). SPARC 쪽 머리 파일 만들기, `sparcfb` 글, ObjC 파일(M6), `scsi_control`. x86 전체 재빌드. SunOS·Linux·gpl 글을 보는 일(D237·D055).

### 1044.5 codex 교차검토(코딩 전, 2026-12-21, 읽기 전용, 물음 9)와 제 확인
확인 도구: `scratch/p1044/check1044codex.py` → `_check1044codex.out`, `kd1044.py`.

| codex 주장 | 제 확인 | 판정 |
|---|---|---|
| 1. 1044.1·1044.3 의 수가 모두 맞음 | `_facts.out` 과 계획을 만든 스크립트의 python 단언 | ✅ |
| 2. 새 정의 일곱, 겹침·풀림 없음, 정의 없는 이름 열하나, 공통 기호로만 있는 것 셋 | `facts1044.py`(객체 299 를 읽음) | ✅ |
| 3. 머리말의 주소·이상한 점은 맞음; "프레임 버퍼 콘솔이 있기 전에 쓰임" 은 확인되지 않은 추정 | `BasicInit` 세 낱말, `InitWindow` 의 프레임 120 B 에서 −24…−17 만 쓰임, 0xfeffe000 두 곳; 쓰는 때는 확인한 적이 없음 | ✅ 그 구절을 뺌 |
| 4. `ev.c` 의 "except" 는 모자람: `vm_object_special` 과 `printf`; x86 글을 바탕으로 쓴 것을 적을 것 | Darwin `bsd/dev/ev.c` 60–197 줄(`IOLog` 셋), §1043.2 의 6 | ✅ 머리말과 1044.1 을 고침 |
| 4-2. Darwin 의 `DrawRect`·`EraseRect` 는 바로 돌아감 | 1158·1283 줄의 `return -1;` | ✅ |
| 4-3. `kd_isupper`·`kd_islower` 0.706, `kd_atoi` 0.647; §1043 의 재기는 앞의 둘을 놓침 | `kd1044.py` 로 6,001 파일을 다시 잼: 같은 값 | ✅ **§1043 기록의 빈틈**; 1044.1 에 적음 |
| 4-4. `kd_atoi` 가 −1 을 돌려준다는 말은 틀림 | 계획 문장은 "−1, 쓴 글자 수를 돌려줌" 이라 모호함 | ⚖️ 문장을 고침 |
| 5. 공통 기호 예외는 옳음(헤더 61 줄, 원본의 다음 기호까지 8 B, `ev.o` 안의 쓰임 없음); 쓰임 없음을 조건으로 | 세 가지를 확인: 0xf01340c8, 다음 `_nswbuf` 0xf01340d0; 재배치 0 | ✅ 조건으로 넣음 |
| 6. `BasicConsoleJ`/`BasicConsole` 을 섞을 위험, `pointer_fields_ok` 빠짐, `ev` 자료 재배치 둘 | `m4_sparc_bcm.py` 의 `UNITS`·`compare_unit`, `m4_sparc_fpadopt.py` 의 `evaluate` | ✅(포인터 검사는 codex 답 전에 저도 찾음) |
| 7. 앞 관문은 그대로 돎; 앞 토큰·꼬리표를 다시 적지 말 것 | `stage_sparc.py` 388–420 줄; 실행은 시험·관문에서 확인 | ✅ |
| 8. `verify1043.py` 는 지금 38/40 이고 나머지 검사는 바뀌지 않는 파일만 읽음 | 돌려서 봄: BAD 는 그 둘 | ✅ |
| 9. 쓰는 쪽이 M6 이라는 말은 추정 | 원본에서 부르는 곳 아홉을 찾아 적음 | ✅ 고침 |
| 9-2. `judge` 에 실행 조건을 `True` 로 넘기고 나머지를 보지 않음 | `run_ok`·`commands_ok` 는 `global_ok` 로 들어가 거짓이면 `invalid` 가 됨 | ❌ 빈틈 아님 |
| 9-3. 의존 파일 검사가 스테이지 밖으로 나가는 경로를 가르지 않음 | `dep_ok_text`: `normpath` 뒤에 앞머리를 자르므로 `src/../x` 는 걸러지지 않고 다른 경로로 읽힘 | ⚖️ 새 도구에서 `normpath` 가 `src/` 안인지도 봄 |

### 1044.6 결과(2026-12-21) — **받아들임: M4 장부 865 → 871(OBJECT_MATCH 735 + CBI 136)**
- 07: 새 파일 셋 `sparc/src/bsd/dev/sparc/BasicConsole.c`(53973d20, 175 줄), `sparc/src/bsd/dev/sparc/FBConsole.c`(4c43f94f, 796 줄), `sparc/src/machdep/sparc/ev.c`(13ae12a1, 144 줄). 컴파일한 글은 첫 판 n01 하나입니다.
- 글 탐침(07 을 고치기 전, run `m4p1044-sparc-n01`, 기록 `09_validation/reconstruction/m4-sparc-bconn-1044-20261221.json`, ab8d940e)과 반영 run(`m3p1044-cc`, 기록 `09_validation/reconstruction/m4-sparc-bcon-adopt-20261221.json`, b511212e): 두 run 의 새 객체는 파일째 같고, 비교는 각각 두 번 같음.
  - 12·23·4 함수 모두 MATCH, 자료(1,269 B·160 B)와 포인터 낱말도 같음: 셋 다 OBJECT_MATCH.
  - §1043 p02 객체와 디버그 기호 말고 모두 같음(기호의 차례도 같음).
  - 앞의 299 객체와 로그 596 개는 파일째 같음.
- 기호 검사(객체 302): 새 정의 일곱은 한 번씩만 있고 앞 객체가 찾던 것은 없음. 정의가 없는 밖의 이름은 계획한 열하나 그대로(링크할 때의 일감). 새 공통 기호는 `ev.o` 의 `_master_cpu` 8 B 하나이며 가리키는 재배치가 없음.
- 스테이지 954·73·72, 관문 98 모두 참, RUN 602·EXPECT 302, PROVENANCE 1,409·MODIFICATIONS 970 줄, `__bss` 객체 39: 모두 예측대로.
- 되돌린 나무: 새 파일 셋만 빠지고, 커밋된 07 파일은 모두 HEAD(0d855a9fa)와 같음. 그 안의 여섯 나무는 §1041 때의 것과 07 이 파일째 같음. 회귀 124(115 + 뒤의 비교 아홉) 모두 같음(도구 해시는 `stage_sparc.py` 만 다름). 시험 모두 통과(새 도구 14).
- 독립 검증 `scratch/p1044/verify1044.py` 53/53(문서를 쓰기 전 51/53: 문서와 git 검사 둘), 앞 검증기 `verify1043.py` 38/40(예측한 둘만 BAD).
- 남은 M4: **71 항목·20,132 B**, 모두 `scsi_control` 묶음입니다(D319·D311 로 멈춤). 그 밖의 M4 텍스트는 모두 받아들였습니다(ObjC 쪽은 M6).
- **내 잘못과 고침**: (1) §1043 p02 의 머리말에 "이 함수들이 있는 참조 글은 없다" 고 적었으나 `is_upper`·`is_lower`·`get_number` 와 같은 일을 하는 함수가 Mach4 `kd.c` 에 있습니다(1044.1). §1043 의 출처 재기는 짧은 둘을 놓쳤고, `get_number` 는 기록에 있었으나 1043.6 에 적지 않았습니다. n01 의 머리말과 행에 적었습니다. (2) `verify1044.py` 첫 판은 부르는 곳이 없는 `_FPMsg` 를 조회할 때 생긴 빈 항목을 부름으로 세어 거짓 BAD 하나를 냈습니다. 검증기만 고쳤습니다.
- **정해지지 않은 것**: `kd.c` 의 고지를 넣을지(사용자, D017), 일곱 함수의 소속, x86 쪽 머리 파일 경로, 파일·구조체·칸·static 함수 이름(가칭). 링크·부팅은 하지 않았습니다.
- **다음 제안(사용자 결정)**: §1045 = SPARC 의 남은 범위를 다시 세는 읽기 전용 조사(M6 의 ObjC 파일 목록과 크기, 링크 전에 정의가 있어야 하는 이름, 멈춰 둔 `scsi_control`·`kern_prot`·`ip_output`)로 다음 차례를 정함.

## 1045. SPARC-REST-1 — D383: M4 뒤 SPARC 의 남은 일 전체 조사(텍스트 덮음, ObjC 모듈, 링크에 모자란 이름, 자료)(코딩 전 계획, 2026-12-21; 읽기 전용, 07·도구 불변, 실기 없음)

### 1045.1 사실(python 미리 셈; `scratch/p1045/facts1045.py`·`cover1045.py`·`objc1045.py`·`link1045.py` → `_place.json`·`_cover.out`·`_objc.out`·`_link.out`)
- **텍스트 덮음**: run `m3p1044-cc` 의 객체 302 개를 원본 기호로 놓으면(`l1_sparc.placements_from_image`) 300 개가 놓이고 원본 `__text` 993,944 B 가운데 **728,052 B(73.25 %)** 를 겹침 없이 덮습니다. `l1_sparc` 로 DIFF 인 함수는 없습니다. 객체 판정 253 OBJECT_MATCH·49 NOT_MATCH 이고, NOT_MATCH 의 까닭은 모두 "unverified"(`__bss`·`__const` 나 재배치 확인 못 함)뿐이며 "다름" 은 없습니다(받아들인 등급 CBI·L1_RESOLVED 는 앞 기록이 정합니다). 놓이지 않은 둘은 보류한 M5 `kern_prot`(3,920 B)·`ip_output`(5,044 B)입니다.
- **구멍 11 개, 265,892 B**:

| 구멍 | 범위 | B | 무엇 |
|---|---|---|---|
| 0 | [0xf000ed4c, 0xf000fcb4) | 3,944 | 보류 M5 `kern_prot`(D231) |
| 1 | [0xf0033480, 0xf0034850) | 5,072 | 보류 M5 `ip_output` |
| 2 | [0xf008c328, 0xf00936ac) | 29,572 | M6: `driverkit/*.m`(KernLock … KernStringList, autoconfCommon, driverServerXXX), `SCSIDiskKern.m`·`SCSIGenericKern.m` |
| 3 | [0xf00a6e5c, 0xf00a7620) | 1,988 | M6: `machdep/sparc/swapgeneric.m` |
| 4 | [0xf00b374c, 0xf00b805c) | 18,704 | 멈춘 M4 `scsi_control` ESP(D319) |
| 5 | [0xf00b8f08, 0xf00b949c) | 1,428 | 멈춘 M4 `scsi_control` S(D311) |
| 6 | [0xf00bb6fc, 0xf00bdce4) | 9,704 | M6: `km.m`·`kmDevice.m`·`kmGraphics.m` |
| 7 | [0xf00bf194, 0xf00c2e30) | 15,516 | M6: `EventSrcPCKeyboard.m`·`EventSrcPCPointer.m`·`PCPointer.m`·`TYPE5Keyboard.m`·`SUNMouse.m` |
| 8 | [0xf00c2f04, 0xf00c5f30) | 12,332 | M6: `autoconf_sparc.m`·`SPARCKernBus.m`·`SPARCKernDeviceDescription.m`·`IODevice.m`·`IOConfigTable.m` |
| 9 | [0xf00c625c, 0xf00e03f0) | 106,900 | M6: libDriver 37 모듈(IODisk … snd_server) |
| 10 | [0xf00e4e24, 0xf00f3b60) | 60,732 | M6: `sparc/IOSPARC*`·`SPARCFrameBufferDisplay.m` 와 ObjC 런타임 |

  - 보류 9,016 B 는 §931 의 `held_bytes` 와 같고, `scsi_control` 20,132 B 는 §1021 기록과 같습니다. M6 일곱 구멍 236,744 B = §931 M6 219,116 + 모호 10,152 + §1043 에서 옮긴 7,476 이고, §931 의 항목으로 1,604 개(= 1,526 + 37 + 41)입니다.
- **ObjC 모듈 73 개**(`objc_meta_sparc.py`): 메서드가 있는 모듈 56 개의 IMP 범위는 모듈 표 차례와 같은 차례로 놓이고 서로 겹치지 않으며, IMP 1,051 개가 모두 M6 구멍 안에 있습니다. 메서드가 없는 모듈 17 개(`autoconfCommon`·`driverServerXXX`·`SCSIDiskKern`·`SCSIGenericKern`·`swapgeneric`·`km`·`autoconf_sparc`·`volCheck`·`generalFuncsPrivate`·`EventIO`·`audio_kern_server`·`audio_server`·`snd_server`·`maptable`·`objc-class`·`objc-load`·`objc-runtime`)는 이웃 모듈 사이에 있다고만 말할 수 있습니다.
  - 07 의 x86 글: 같은 이름 파일이 있는 모듈 65, 비슷한 이름만 있는 것 3(`autoconf_sparc.m`~`autoconf_i386.m`, `IOSPARCDirectDevice.m`~`IOEISADirectDevice.m`, `IOSPARCDeviceDescription.m`~`IOEISADeviceDescription.m`), 없는 것 5(`TYPE5Keyboard.m`·`SUNMouse.m`·`SPARCKernBus.m`·`SPARCKernDeviceDescription.m`·`SPARCFrameBufferDisplay.m`).
  - 구멍 안에는 모듈 표에 없는 M2 키도 있습니다(예: 구멍 10 의 `objc-runtime/hashtable.m` 39 항목, `_sparcfb*`·`_cg14ConfigDisplay` 같은 C 이름). 어느 파일인지는 이 조사에서 정하지 않습니다.
- **링크에 모자란 이름**: 302 객체가 찾는 이름 2,184 개 가운데, 어느 객체도 정의하지 않고 공통 기호도 아닌 것 217 개:
  - 텍스트 103 개(구멍 2: 4, 3: 4, 5: 2, 6: 15, 7: 4, 9: 53, 10: 21) — 모두 M6 구멍과 멈춘 `scsi_control` 안.
  - **자료 112 개**: 원본 `__data` 57, `__common` 54, `__bss` 1. 이 가운데 x86 의 C 객체(run `s6ln-g1a`)에서 정의를 찾은 것은 `conf.o`(`_bdevsw`·`_cdevsw`·`_nblkdev`·`_nchrdev`), `param.o`, `init_sysent.o`, `vers.o`, `vfs_conf.o`, `ioconf.o`, `tty_conf.o`, `in_proto.o`, `uipc_proto.o`, `ufs_tables.o`, `counters.o`, `i386_init.o`·`pmap.o`(공통 기호) 등입니다. **텍스트가 없는 자료 파일은 지금까지의 텍스트 장부(M5·M4)에 들지 않아 SPARC 에서 한 번도 컴파일하지 않았습니다.** (정확히는 "찾은 기록에서 컴파일한 흔적이 없음": `08_build/runs/*/run.cmd` 가운데 `sparc` 가 든 594 개에서 위 열한 파일 이름을 찾지 못함, python.) `s6ln-g1a` 는 예전 x86 링크 run 이며 이름 대응에만 씁니다. 나머지(`_v_*` 벡터 13, `_level*_spurious` 등 공통 기호, `_sparcfbs`, `_scsi_conf` 등)는 x86 에 정의가 없습니다.
  - 절대 기호 둘(`_DVMA`·`__mh_execute_header`)은 링커나 링크 옵션이 대는 것으로 봅니다(판정은 M7).
- **자료 절**: 객체 302 개의 크기 합(놓인 것)은 `__data` 72,399(72,154), `__TEXT,__const` 2,718(2,714), `__TEXT,__cstring` 277(0), `__bss` 9,202(9,202)이고, 원본은 각각 201,204, 23,124, 12,064, 19,192, `__common` 48,912 입니다. 놓인 것끼리 겹침은 없습니다. 남은 자료의 주인은 이 조사에서 정하지 않습니다(M6·자료 파일·보류).

### 1045.2 방법(조사만; 새 조사 스크립트 `scratch/p1045/survey1045.py`, 프로젝트 도구는 고치지 않음)
1. **기록** `09_validation/reconstruction/sparc-rest-1045-20261221.json`(두 번 만들어 바이트째 같음; 시간·경로에 기대는 값 없음):
   - 객체마다: 이름, 해시, 절 크기, 기호로 정한 자리, `l1_sparc` 객체 판정과 까닭, 텍스트 함수 판정 수.
   - 텍스트 덮음: 놓인 범위(겹침 검사), 구멍(범위·바이트·원본 기호 이름·§931 항목 수·M2 키 셈), 구멍의 갈래(보류 M5 / 멈춘 M4 / M6)는 미리 고정한 규칙: 놓이지 않은 객체 `kern_prot`·`ip_output` 의 기호가 있는 구멍은 보류 M5, §1021 기록의 `scsi_control_group.interval` 안의 구멍은 멈춘 M4, 나머지는 M6. 갈래마다 합이 위 셈과 같은지.
   - ObjC 모듈마다: 차례, 이름(접두를 뗀 것), 클래스·카테고리·메서드 수, IMP 범위, 구멍 번호, 07 의 x86 후보 파일(같은 경로·같은 이름 / 비슷한 이름 / 없음; 비슷한 이름은 위 셋만 손으로 고정한 표). 구멍마다 IMP 범위 사이의 틈과 그 안의 원본 기호·M2 키.
   - 링크에 모자란 이름 217 개: 원본 절·주소·구멍, 찾는 객체 수, x86 C 객체(`s6ln-g1a` 312 개) 가운데 정의하는 것(이름 대응일 뿐 증거 아님).
   - 자료 절 셈(위 표).
   - 입력 해시(원본, run 의 `run.cmd` 와 객체 302, §931·§1021·§1043 기록, `s6ln-g1a` 객체 목록 해시, M2 TSV), 쓴 프로젝트 도구 해시(`l1_sparc.py`·`l1_compare.py`·`macho_obj.py`·`sparc_reloc.py`·`objc_meta_sparc.py`).
2. **독립 검증** `scratch/p1045/verify1045.py`(프로젝트 도구 없이; Mach-O 읽기는 `scratch/p1012/verify1012.py` 의 함수를 ast 로): 객체를 원본 기호로 스스로 놓고, 재배치 자리 밖의 텍스트 바이트가 원본과 같은지 보아 덮음·구멍·합을 다시 셉니다. `__OBJC` 의 모듈·symtab·클래스·카테고리·메서드 목록을 스스로 걸어 IMP 범위와 차례를 다시 셉니다. 기호 표를 스스로 읽어 모자란 이름 217 과 그 절을 다시 셉니다. 기록과 맞댑니다.
3. **차례 제안**(기록과 1045.6 에 적고, 사용자 결정으로 정함). 지금 생각하는 것:
   - (가) **자료 파일**: x86 07 의 `conf.c`·`param.c`·`init_sysent.c`·`vers.c`·`vfs_conf.c`·`ioconf.c`·`tty_conf.c`·`in_proto.c`·`uipc_proto.c`·`ufs_tables.c`·`counters.c` 등을 SPARC 로 컴파일해 원본 `__data` 와 견주는 탐침(M5 꼴, 실기는 컴파일만). SPARC 에만 있는 자료(`_v_*`·`_level*_spurious` 등)는 그다음.
   - (나) **M6 첫 단위**: x86 글이 모두 있는 구멍 2(`driverkit/*.m`, 29,572 B) 또는 ObjC 런타임(구멍 10 의 뒤쪽).
   - (다) 멈춘 것(`kern_prot`·`ip_output`·`scsi_control`)을 다시 엶.

### 1045.3 예측
기록과 검증기의 값이 1045.1 과 같습니다: 놓인 객체 300, 덮음 728,052 B, 구멍 11·265,892 B(보류 9,016 / 멈춘 M4 20,132 / M6 236,744), 모듈 73(메서드 있음 56, IMP 1,051), x86 후보 65·3·5, 모자란 이름 217(텍스트 103, 자료 112, 절대 2). `verify1044.py` 는 "plan 1044.1-1044.6 … D382 last" 와 "git …" 두 줄이 BAD(51/53)일 것입니다.

### 1045.4 하지 않는 것
07·도구·앞 기록 변경, 컴파일·실기·링크, 파일 경계·주인 판정, M6 글 쓰기, 커밋.

### 1045.5 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 7)와 제 확인
내 쪽 잘못: 1045.1 초안에 "메서드가 있는 모듈 57" 로 적었으나 56 입니다(메서드 없는 모듈 17; codex 전에 python 으로 고침). "한 번도 컴파일하지 않았다" 는 찾은 기록 범위를 넘는 말이라 고쳤습니다.

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| `placements_from_image` 는 남는 차이 하나만 있으면 정적 기호 하나로도 자리를 정하고, 원본 기호의 절을 따지지 않으며, 같은 주소의 중복 이름은 하나로 봄 | `l1_compare.py:467-479`(절 검사 없음), `Image.symbol` 은 값 집합이 하나일 때만 돌려줌(같은 파일 `symbol`). 원본에 두 번 나오는 이름은 0(python). 외부 텍스트 기호가 둘 미만인 객체 63 | ✅ 채택: 객체마다 자리의 근거(기호 수·`given by symbol`/추론), 원본 기호가 `__text` 에 있는지, 범위가 `__text` 안인지, 재배치 밖 비트가 모두 같은지를 기록 |
| 구분 규칙은 이 원본에서는 되지만 모호한 경우의 결과가 따로 있어야 함; §1021 봉투 23,920 B 가운데 구멍 20,132·덮인 것 3,788 | python: 0xf00b94bc − 0xf00b374c = 23,920, 23,920 − 20,132 = 3,788 | ✅ 채택: 반열린 구간, 경계를 넘는 구멍·갈래가 섞인 구멍·기호 없는 구멍을 따로 표시; M6 는 "M6 로 남긴 몫"(주인 미정)으로 적음 |
| 카테고리는 선언한 모듈의 symtab 에서 오므로 귀속이 맞음; IMP 최소·최대는 입구일 뿐 끝·사이 바이트·메서드 없는 모듈의 자리를 정하지 않음; 순수 C 는 모듈 항목이 없을 수 있음 | `objc_meta_sparc.py:149-193`(카테고리마다 그 모듈 이름); 클래스·카테고리 키 중복 0, 다른 모듈의 클래스에 붙은 카테고리 9(`kmDevice(KmGraphics)`, `IOEthernet(EthernetDebugger)` 등) | ✅ 채택: 모듈 번호와 정의 주소를 열쇠로 쓰고, "IMP 입구 범위" 로만 적음 |
| `link1045.py:12` 는 SECT·COMMON 밖의 모든 것을 요청으로 셈(ABS·INDR 포함) | 그 줄 확인. 302 객체의 외부 기호 종류는 UNDF·SECT·COMMON 뿐, private extern 0(python) | ⚖️ 결과는 그대로, 고침은 채택: UNDF(값 0)·COMMON·SECT 를 따로 고르고 다른 종류가 있으면 멈춤 |
| 원본 분류는 `n_sect` 로, 주소는 맞대기로; 열린 이름마다 미정의 항목을 가리키는 재배치가 있음 | python: 217 모두 외부 재배치가 가리킴; 원본 기호는 SECT 4,436·ABS 95 | ✅ 채택 |
| 594 run 검색은 codex 가 확인 안 함; "한 번도" 는 과함 | 제가 돌린 검색(594 개, 맞는 것 0) | ⚖️ 문구만 채택(위). 다른 기록(보관 run 등)은 이 조사 밖 |
| 검증기는 기록을 읽기 전에 스스로 셈해야 함; 302·300·728,052·265,892, 모듈 73·56·1,051 을 다시 얻음 | 1045.1 의 제 값과 같음 | ✅ 채택(검증기 차례). codex 의 수는 근거로 쓰지 않음 |
| 다음 단위는 의존 근거로 고르고, x86 이름이 같다는 것만으로는 근거가 아님 | 설계 의견 | ✅ 채택: 1045.2 의 3 을 "제안 후보" 로만 둠 |

방법 보탬(위 채택분): 1045.2 의 1 에 객체 자리 근거·`__text` 안 검사·재배치 밖 비트 검사, 구멍 표시(경계 넘음·섞임·기호 없음), 모듈 열쇠, 기호 종류 검사, 재배치로 가리키는지를 넣습니다.

### 1045.6 결과(2026-12-21)
- 기록 `09_validation/reconstruction/sparc-rest-1045-20261221.json`(b5e39722; `survey1045.py` 를 두 번 돌려 바이트째 같음), 독립 검증 `scratch/p1045/verify1045.py` 14/14(문서를 쓰기 전 12/14: 계획 절과 git 검사 둘), 앞 검증기 `verify1044.py` 51/53(예측한 둘).
- 1045.1 의 수가 모두 그대로 나왔습니다: 놓인 객체 300(원본 기호와의 차이가 하나이고, 재배치 자리 밖의 비트가 모두 같음), 덮음 728,052 B(73.25 %), 구멍 11·265,892 B = 보류 M5 9,016 + 멈춘 M4 20,132 + M6 몫 236,744(§931 항목 1,604). `scsi_control` 구간을 넘는 구멍이나 갈래가 섞인 구멍은 없습니다. ObjC 모듈 73(메서드 있음 56, 메서드 1,051, 다른 모듈의 클래스에 붙은 카테고리 9), x86 후보 65·3·5, 링크에 모자란 이름 217(텍스트 103, 자료 112, 절대 2; 모두 재배치가 가리킴).
- M6 구멍 안을 메서드 입구 범위로 나눈 틈 62 개를 기록에 적었습니다. 큰 틈은 구멍 2 끝 13,372 B(`_dev_server_init` 등, M2 키 `driverServerServer.c`·`SCSIDiskKern.m`·`SCSIGenericKern.m`), 구멍 9 끝 11,220 B(audio 서버), 구멍 10 의 7,108 B(`_sparcfbConfigDisplay`·`_cg14ConfigDisplay` 등, M2 키 없음)입니다. 메서드 없는 모듈과 모듈 항목이 없는 C 파일의 경계는 정하지 않았습니다.
- **자료 이름 112** 를 x86 C 객체의 정의로 묶으면: `param` 6, `counters` 5, `conf` 4, `ufs_tables` 3, `vfs_conf` 3, `in_proto` 2, `tty_conf` 2, `init_sysent` 2, `ioconf` 1, `uipc_proto` 1, `vers` 1(합 30, 기계에 매이지 않는 자료 파일 열하나), `i386_init` 6·`pmap` 1(x86 기계 의존부), x86 에 정의가 없는 것 75(`_v_*` 벡터, `_level*_spurious`, `_sparcfbs` 등; 주인 미정).
- **내 잘못**: 검증기 첫 판에 "보류 둘은 닻 기호가 없어 놓이지 않는다" 고 예측했으나, 실제로는 기호가 주는 차이가 셋·둘로 갈려 놓이지 않습니다(두 객체는 원본과 길이가 다름). 검증기의 예측만 고쳤습니다. 계획 초안의 "메서드 있는 모듈 57" 과 "한 번도 컴파일하지 않음" 도 고쳤습니다(1045.5).
- **다음 제안(사용자 결정)**:
  - (가, 권함) §1046: 기계에 매이지 않는 자료 파일 열하나(`conf`·`param`·`init_sysent`·`vers`·`vfs_conf`·`ioconf`·`tty_conf`·`in_proto`·`uipc_proto`·`ufs_tables`·`counters`)를 x86 07 글 그대로 SPARC 로 컴파일해 원본 `__data` 와 견주는 바이트 탐침(07 불변, 실기는 컴파일만). 먼저 이름마다 원본 자리와 크기, 자료 순서로 짐작되는 이웃을 셉니다. `conf.c`·`ioconf.c` 는 장치 표라 SPARC 꼴이 따로 있을 가능성이 큽니다.
  - (나) M6 첫 단위: 구멍 2 의 `driverkit/*.m`(x86 같은 이름 글이 모두 있음, 29,572 B) 또는 ObjC 런타임(구멍 10 뒤쪽). ObjC 컴파일과 절대 경로 모듈 이름(§790.3 의 6, 실기의 심볼릭 링크는 사용자 작업)이 먼저 필요합니다.
  - (다) 멈춘 것(`kern_prot`·`ip_output`·`scsi_control`)은 새 근거가 생길 때까지 그대로 둠.

## 1046. M5-SPARC-DATA-1 — D384: 기계에 매이지 않는 자료 파일 열하나의 첫 SPARC 컴파일과 원본 자료 견줌(코딩 전 계획, 2026-12-21; 07 불변, 실기는 컴파일만)

### 1046.1 사실(python; `scratch/p1046/facts1046.py` → `_facts.out`, §1045 기록)
- §1045 의 링크에 모자란 자료 이름 112 가운데 30 은 x86 C 객체(`s6ln-g1a`) 열하나가 정의합니다. 이 열하나의 x86 07 글은 바탕 스테이지 `08_build/runs/tools/m3p1044-stage` 에 이미 있습니다(`src/` 아래 같은 경로; 그 스테이지의 다른 파일과 함께 07 에서 옮겨진 것). 컴파일 명령만 없었습니다.
- 원본에서의 자리(이름이 원본 `__data` 에 있음; 크기는 다음 기호까지):

| 파일(07 `src/` 아래) | x86 `__data` | 원본의 외부 이름(주소, 다음 기호까지) |
|---|---|---|
| `bsd/kern/init_sysent.c` | 1,476 | `_sysent` 0xf010a808 1,472, `_nsysent` 0xf010adc8 8 |
| `bsd/kern/tty_conf.c` | 484 | `_linesw` 0xf010b8cc 480, `_nldisp` 0xf010baac 124 |
| `bsd/kern/uipc_proto.c` | 181 | `_unixsw` 0xf010bb28 144, `_unixdomain` 0xf010bbb8 200 |
| `bsd/vfs/vfs_conf.c` | 184 | `_vfssw` 0xf010bfd8 180, `_vfsNVFS` 0xf010c08c 4 |
| `bsd/netinet/in_proto.c` | 377 | `_inetsw` 0xf010c5a0 336, `_inetdomain` 0xf010c6f0 216 |
| `bsd/ufs/ufs_tables.c` | 620 | `_around` 0xf010ee20 … `_fragtbl` 0xf010f068(다섯) |
| `conf/param.c` | 236 | `_bsd_copyright` 0xf010f2b8 … `_fifoinfo` 0xf010f394(열넷) |
| `kern/counters.c` | 20 | `_c_thread_invoke_hits` 0xf010f8a8 … `_c_thread_handoff_misses` 0xf010f8b8(다섯) |
| `bsd/dev/i386/conf.c` | 2,476 | `_bdevsw` 0xf011c7ac 576, `_nblkdev`, `_cdevsw` 0xf011c9f0 1,892, `_nchrdev` |
| `conf/ioconf.c` | 24 | `_pseudo_inits` 0xf012eaec 532 |
| `conf/vers.c` | 110 | `_version_major` 0xf012f180 … `_version` 0xf012f190(`__data` 끝까지 100) |

  - 각 파일의 첫 원본 이름은 x86 L2 번호 차례(386 `init_sysent` … 397 `vers`)와 같은 차례로 놓입니다(`conf` 포함).
  - `conf.c` 의 네 이름 간격은 x86 객체와 원본에서 같습니다(0·576·580·2,472). `ioconf.c` 의 x86 표 24 B 는 원본 `_pseudo_inits` 앞 24 B(32, `_pty_init`, 1, `_venip_config`, 0, 0)와 같고, 원본의 532 B 간격 안 나머지의 주인은 모릅니다. `vers.c` 는 판 글이 다릅니다(원본 `RELEASE_SPARC`, 1997-04-27; 07 은 x86 판). 이 셋도 x86 글 그대로 컴파일해 결과를 기록합니다.
  - x86 에서 공통 기호인 이름 몇은 원본에서 `__data` 에 있습니다(`_nbuf`·`_bufpages`·`_tthiwat`·`_tthog`·`_ttlowat`·`_nmbclusters`). 원본에 초깃값이 있는 자리라는 뜻일 뿐, 어느 파일이 정의하는지는 정하지 않습니다.
- 컴파일 명령: x86 `m3p809-g1x.cmd` 의 각 파일 줄을 `m4_sparc_mdc.sparc_x_line` 으로 바꾼 SPARC 줄(`-g -O2 -fno-omit-frame-pointer`, M5 객체와 같은 꼴)과 `m3_sparc_wide.dep_line` 의 `-M` 줄.

### 1046.2 방법
1. 새 도구 `10_tools/reconstruction/m5_sparc_dfp.py`(이름은 비어 있음을 확인) 와 시험:
   - `cmd`: 열하나의 `-M`·컴파일 줄 22 와 `EXPECT` 11(나가는 이름 `D1046d01__<파일>.o`)을 `08_build/runs/tools/m5p1046-sparc-d01.cmd` 에(이미 있으면 멈춤). x86 명령 파일의 해시를 고정.
   - `compare RECORD`: 객체마다 `l1_sparc` 로 원본 기호 자리에 놓고 견줌. 판정 `supported` 는 다음을 모두 만족할 때만: 상태 0·오류 출력 없음; 텍스트·`__const` 없음; 자료가 기호로 한 자리에 놓이고 그 범위가 원본 `__DATA,__data` 안; `l1_sparc` OBJECT_MATCH; 객체 자료 범위 안의 원본 외부 기호가 정확히 객체가 정의하는 외부 이름; 밖의 이름(미정의)과 공통 기호 이름이 모두 원본에 한 번씩 있음. 범위 끝부터 다음 원본 기호까지가 0 인지는 진단으로만 적습니다(원본에서 `_nldisp` 바로 뒤에 다른 파일의 문자열 `mbinit` 이 있음). 못 미치면 까닭을 적고 `not supported`. 같은 run 을 두 번 견주어 같아야 합니다.
   - 진단(판정 아님): 자료 바이트가 다른 자리 수, 처음 다른 자리, 객체·원본 자료 크기, 범위 끝 뒤의 바이트, 공통 기호와 원본에서의 자리·간격(공통 기호의 크기·정렬·주인은 검증하지 않음).
2. 실기 run `m5p1046-sparc-d01`, 스테이지는 `m3p1044-stage` 그대로(`ST=` 로 줌). 도구 지문을 run 앞뒤로 재고 plan 1018 지문과 같아야 합니다(`scratch/p1046/run1046.sh`, §1044 의 것에서 경로만 바꿈).
3. 기록 `09_validation/reconstruction/m5-sparc-datafiles-1046-20261221.json`. 독립 검증 `scratch/p1046/verify1046.py`(프로젝트 도구 없이 객체를 원본 기호로 놓고, 재배치 자리 밖 자료 바이트를 견주며, 같은 객체 안을 가리키는 재배치와 외부 이름 재배치의 값도 스스로 셈하고, 범위 안 원본 기호를 셈), 앞 검증기 `verify1045.py`.
4. 고쳐 보는 일은 이 절에서 하지 않습니다(첫 컴파일 그대로의 결과만). 맞는 파일의 반영과 맞지 않는 파일의 진단은 다음 절에서 사용자 결정으로.

### 1046.3 예측(실행 전)
- 22 명령 상태 0. `vers` 는 `not supported`(판 글이 다름). 나머지 열은 미리 말할 근거가 약합니다(예측하지 않음). 참고: 표 크기가 같은 것은 `init_sysent`(1,472)·`vfs_conf`(180)·`conf`(이름 간격 같음)이고, `in_proto` 는 x86 377 B 에 원본 두 이름의 간격 합 552 B 입니다(간격에는 문자열이 들어 있을 수 있음).
- `verify1045.py`: "plan 1045 … D383 last" 와 "git …" 두 줄 BAD(12/14).

### 1046.4 하지 않는 것
07·앞 도구·앞 기록 변경, 링크, 글 고치기, SPARC 꼴 `conf.c`·`ioconf.c`·`vers.c` 쓰기, x86 에 정의가 없는 자료 이름 75(다음 조사), 커밋.

### 1046.5 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 6)와 제 확인
내 쪽 잘못: `conf`·`ioconf` 를 "크기부터 SPARC 꼴이 따로 있다" 고 예측했으나 근거가 없었습니다(아래). `_version` 의 크기 104 는 `__bss` 의 다음 기호까지 잰 값이었습니다(`facts1046.py` 가 절을 섞어 잼). "x86 공통 기호가 원본 `__data` 에 있으면 다른 파일이 정의한다" 도 지나친 말이었습니다.

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 스테이지의 열한 파일은 07 과 같고 직접 읽는 머리 파일이 모두 스테이지에 있음 | python: 열하나 모두 해시가 같고, `#include`·`#import` 가 모두 찾아짐(사이 단계의 머리는 `-M` 출력으로 봄) | ✅ 채택(사실) |
| `sparc_x_line` 은 `i386`→`sparc`, `-O3`→`-O2` 만 바꾸고 파일별 옵션을 잃지 않음 | 제가 열하나에 돌린 결과, 뒤쪽이 `-g -O2 -fno-omit-frame-pointer` 로 M5 줄(`mach_factor.c`)과 같음 | ✅ 채택 |
| 범위 끝부터 다음 기호까지 0 은 판정으로 쓸 수 없음: `_nldisp` 뒤에 `mbinit\0`, `_nchrdev` 뒤에 `zs\0` | python: 0xf010bab0 에 `mbinit\0\0mget`, 0xf011d158 에 `zs\0…zs` | ✅ 채택: 진단으로 내림, 범위가 `__data` 안인지는 판정에 넣음 |
| `l1_sparc` 는 재배치 밖 비트와 VANILLA 값, 같은 절 안 포인터를 봄; 공통 기호는 주소로만 풀려 크기·정렬·주인은 미검증 | `l1_sparc.py:107-146`(평가), `l1_compare.py:49-84`(기호 찾기)을 앞 절들에서 써 온 그대로 | ⚖️ 채택: 공통 기호의 크기·정렬·주인을 "검증하지 않음" 으로 기록 |
| 검증기가 재배치 값도 보아야 판정 전체를 검증함 | 설계 의견 | ✅ 채택(1046.2 의 3) |
| 도메인 이름 문자열은 원본에서 각 도메인 기호 32 B 뒤에 있음(`unix` 0xf010bbd8, `internet` 0xf010c710) | python: 두 자리의 바이트와 `dom_name` 포인터 값이 그 주소 | ✅ 사실(기록만) |
| `conf` 네 이름 간격이 x86 과 같고, `ioconf` 앞 24 B 가 x86 표와 같아 둘의 "안 맞음" 예측은 근거가 없음 | python: 간격 0·576·580·2,472 둘 다; 원본 (32, 0xf001b1c0=`_pty_init`, 1, 0xf002a900=`_venip_config`, 0, 0) | ✅ 채택: 예측을 거둠 |
| `_version` 은 `__data` 끝까지 100 B | python: `__data` 끝 0xf012f1f4 − 0xf012f190 = 100 | ✅ 채택 |
| x86 공통 기호 63 항목·32 이름; 원본 `__data` 에 있다는 것이 다른 파일의 정의를 증명하지 않음 | 수는 기록에서 다시 셀 것(⏭️, 판정에 쓰지 않음); 문장은 고침 | ⚖️ 문장만 채택 |
| 각 파일의 첫 원본 이름이 x86 L2 차례와 같음(`conf` 포함) | `_facts.out` 주소: a808 < b8cc < bb28 < bfd8 < c5a0 < ee20 < f2b8 < f8a8 < c7ac(0xf011…) < eaec(0xf012…) < f180 | ✅ 채택 |

### 1046.6 결과(2026-12-21)
- 실행 `m5p1046-sparc-d01`: 명령 22 개 모두 상태 0, 오류 출력 없음; 도구 지문은 실행 앞뒤가 같고 §1018 과 같음. 기록 `09_validation/reconstruction/m5-sparc-datafiles-1046-20261221.json`(a27614ca; `compare` 를 두 번 돌려 바이트째 같음). 독립 검증 `scratch/p1046/verify1046.py` 13/13(문서를 쓰기 전 11/13: 계획 절과 git 검사 둘), 앞 검증기 `verify1045.py` 12/14(예측한 둘). 도구 시험 `test_m5_sparc_dfp.py` 7 개 통과.
- **supported 7**: `tty_conf`·`uipc_proto`·`in_proto`·`ufs_tables`·`param`·`counters`·`ioconf`(객체 `__data` 합 1,942 B). x86 07 글 그대로 SPARC 원본 `__data` 와 같습니다(재배치 밖 바이트, 재배치 값, 범위 안 외부 이름).
- **not supported 4**(차이는 모두 SPARC 판의 내용 차이):
  - `init_sysent`: 0 번 항목만 다릅니다. 원본은 `{1, 0, _indir}`, 07 은 `{0, 0, _nosys}`(+1 의 `sy_narg` 바이트와 +4 의 재배치). 나머지 1,472 B 는 같습니다.
  - `conf`: +88 의 낱말(객체 0, 원본 `_nodev`), +1216..+1236 의 재배치 여섯, +2252..+2280 의 재배치 여덟(원본은 `_zsopen`·`_zsclose`·`_zsread`·`_zswrite`·`_zsioctl`·`_nulldev`·`_nulldev`·`_zsselect`). 이름 넷의 간격은 같습니다.
  - `vers`: 판 글이 다릅니다(원본 `RELEASE_SPARC`, 1997-04-27). 객체 117 B 는 원본 `__data` 끝(100 B 남음)을 넘습니다.
  - `vfs_conf`: 기호가 주는 자리가 둘로 갈리고, `_swapfs_vfsops` 가 원본에 없습니다(SPARC 의 `vfssw` 는 다른 꼴).
- 진단(판정 아님): 범위 뒤 바이트는 `init_sysent`·`ufs_tables`·`param` 에서 0 이고, 나머지는 다른 단위의 문자열로 시작합니다(`mbinit`·`icmp_error`·`exception` 등). 공통 기호는 모두 원본에 한 번씩 있고(크기·정렬·주인은 검증하지 않음), `_nbuf`·`_bufpages`·`_tthiwat`·`_tthog`·`_ttlowat`·`_nmbclusters` 는 원본 `__data` 에 있습니다.
- 예측과 견줌: `vers` 는 예측대로 not supported. 나머지는 예측하지 않았습니다.
- **내 잘못**: 도구 첫 판은 바이트 차이 진단을 `l1_sparc` 의 함수 목록에서 모았는데, 자료만 있는 객체에서는 그 목록이 비어 `init_sysent`·`conf` 의 바이트 차이를 0 으로 적었습니다. 검증기의 두 예측이 그 값을 따랐다가 BAD 가 났습니다. 도구를 절 항목에서 읽도록 고치고 기록을 다시 만들었으며(판정은 그대로), 검증기 예측은 원본 사실로 고쳤습니다(첫 판 `verify1046.py.first`).
- **다음 제안(사용자 결정)**:
  - (가, 권함) §1047: supported 일곱을 SPARC 빌드 목록에 넣는 반영(07 글은 바꾸지 않음; 장부와 링크 이름 수가 줄어듦).
  - (나) not supported 넷의 SPARC 꼴을 바이트로 시험(`init_sysent` 0 번 항목, `vfs_conf` 표, `vers` 판 글, `conf` 장치 표). 원본 바이트로만 정하고 SunOS 글은 쓰지 않습니다(D237).

## 1047. M5-SPARC-DATA-2 — D385: §1046 에서 supported 인 자료 파일 일곱을 SPARC 빌드에 반영(코딩 전 계획, 2026-12-21; 07·스테이지 불변, 실기는 컴파일만)

### 1047.1 사실(python; `scratch/p1047/facts1047.py` → `_facts.out`)
- 일곱 파일(`bsd/kern/tty_conf.c`·`bsd/kern/uipc_proto.c`·`bsd/netinet/in_proto.c`·`bsd/ufs/ufs_tables.c`·`conf/param.c`·`kern/counters.c`·`conf/ioconf.c`)은 07 본 트리의 x86 글 그대로이고, 스테이지 `m3p1044-stage` 에 이미 있습니다(§1046.5). 그래서 07 도 스테이지도 바꾸지 않습니다.
- 지금의 SPARC 실행 `m3p1044-cc`: EXPECT 302, RUN 602(`-M` 300 + 컴파일 302; `-M` 이 없는 둘은 `kern/kalloc.c`·`kern/ns_timer.c` 의 컴파일), 상태 602 줄 모두 0. 그 302 객체 안에서 두 번 정의된 외부 이름은 없습니다.
- 일곱 객체(§1046 실행 `m5p1046-sparc-d01`)는 `__data` 만 있습니다(484·181·377·620·236·20·24 B). 정의하는 외부 이름 31 개는 302 객체의 정의와 겹치지 않고, 일곱 사이에서도 겹치지 않습니다.
- 공통 기호의 엇갈림(링크에서 정의 쪽으로 풀림): 일곱의 공통 기호 가운데 `_bufpages`·`_nbuf`·`_tthiwat`·`_tthog`·`_ttlowat` 은 302 객체가 정의하고, 302 객체의 공통 기호 가운데 `_fifoinfo`·`_ncallout`·`_ncsize`·`_ndquot`·`_nmbclusters` 는 일곱이 정의합니다.
- "객체가 부르지만 어느 객체도 정의하지 않는 이름": 공통 기호도 정의로 치면 217 → 197(20 줄어듦, §1045 의 217 과 같은 셈), 공통 기호를 정의로 치지 않으면 370 → 351(19 줄어듦). 둘 다 새로 생기는 이름은 없습니다. 일곱이 새로 주는 공통 기호는 `_callout`·`_cfree`·`_domains`·`_file` 입니다. 두 무리에 함께 있는 공통 기호 27 개는 크기가 같습니다.
- `-M` 출력은 소스 이름에서 만든 대상(`tty_conf.o:`)을 쓰므로, 출력 이름을 바꾸어도 기록은 같아야 합니다.

### 1047.2 방법
1. 새 도구 `10_tools/reconstruction/m5_sparc_dfadopt.py`(+ `test_m5_sparc_dfadopt.py`; 이름이 비어 있음을 확인함):
   - `cmd`: 실행 `m3p1047-cc` = `m3p1044-cc` 의 줄(출력 접두 `V1044__` → `V1047__` 만) + §1046 의 일곱 단위 줄(출력 `D1046d01__<u>.o` → `V1047__L2_3NN__<u>.o`, NN 은 x86 L2 번호 387·388·390·391·392·393·396; x86 L2 차례). EXPECT 309, RUN 616. 스테이지는 `m3p1044-stage`(매니페스트 해시 고정, 바뀌지 않았음을 확인).
   - `compare RECORD`: 받아들이는 조건(모두): 실행 616 줄 상태 0, 오류 출력은 `m3p1044-cc`·§1046 과 같음; 도구 지문이 실행 앞뒤와 §1018 과 같음; 앞 302 객체와 그 기록이 `m3p1044-cc` 와 파일째 같음; 일곱 객체와 기록이 §1046 의 객체·기록과 파일째 같음; 일곱이 `m5_sparc_dfp.judge` 로 다시 supported; §1046 기록(a27614ca)의 판정이 그 일곱에 supported; 309 객체에서 두 번 정의된 외부 이름 없음; 부르지만 정의 없는 이름 217 → 197 과 370 → 351(빠지는 20·19 개 이름을 고정), 새 이름 없음; 두 무리에 같이 있는 공통 기호의 크기가 같음(링크 뒤의 자리·정렬은 검증하지 않음); `__bss` 있는 객체 39 개가 그대로이고 일곱에는 없음; 스테이지의 경로·해시가 고정 매니페스트와 같고 실행 뿌리의 `src` 가 그 목록과 같음; RUN·EXPECT 목록이 차례까지 정해진 것과 같음(앞 302 의 차례 그대로, 일곱은 L2 차례로 뒤에); 표준 출력·오류 출력을 명령마다 견줌(앞 302 에는 오류 출력이 있는 명령 58 개); 07 이 바뀌지 않음.
   - 장부: M4 장부 871(OM 735 + CBI 136)은 그대로. 새 무리 "M5 자료 파일" = 열하나 가운데 OBJECT_MATCH 7, 남음 4(`init_sysent`·`vfs_conf`·`conf`·`vers`). 221 셈(남음 2)과 이미 다 받아들인 잔여 다섯 단위 무리는 그대로.
   - §1046 기록은 SHA-256 전체를 고정합니다.
2. 실기 실행 `m3p1047-cc`(스크립트 `scratch/p1047/run1047.sh`, `ST=08_build/runs/tools/m3p1044-stage`), 결과 기록 `09_validation/reconstruction/m5-sparc-datafiles-adopt-20261221.json`(compare 두 번, 바이트째 같아야 함).
3. 독립 검증 `scratch/p1047/verify1047.py`(프로젝트 도구 없이 객체 파일·이름을 스스로 셈) + 앞 검증기 `verify1046.py`(예측한 BAD: D384 마지막, git → 11/13).
4. 회귀: 07·스테이지·기존 도구가 바뀌지 않으므로 앞 절 기록은 영향을 받지 않습니다. 다만 앞 기록은 앞 기록·게이트·실행 산출·문서 줄도 읽으므로, 확인으로 §1044 반영 비교(`m4_sparc_bcadopt.py compare`)를 지금 트리에서 다시 돌려 저장된 기록 전체와 같은지 보고(도구 해시도 같아야 함), 도구 시험(`scratch/p1044/tests.sh` 의 묶음 + 새 시험 둘)을 돌립니다.

### 1047.3 예측(실행 전)
- 616 줄 상태 0, 302 객체와 일곱 객체가 모두 파일째 같고, 받아들여짐(accepted). 부르지만 정의 없는 이름 197(공통 기호 제외 셈은 351). 받아들임은 컴파일까지의 반영이며, 링크 뒤의 이름 풀림·배치·공통 기호 자리·부팅은 검증하지 않습니다.

### 1047.4 하지 않는 것
- 07·스테이지·PROVENANCE·MODIFICATIONS·README 는 바꾸지 않습니다(일곱은 이미 07 본 트리의 x86 파일이고, SPARC 빌드는 sparc → common → 07 순으로 고름). not supported 넷의 SPARC 꼴은 다루지 않습니다. 링크·부팅은 하지 않습니다.

### 1047.5 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 6)와 제 확인
내 쪽 잘못: `-M` 이 없는 두 명령을 어셈블리라고 적었으나 `kalloc.c`·`ns_timer.c` 의 C 컴파일이었습니다. 이름 셈을 공통 기호를 뺀 것(370)만 적어 §1045 의 217 과 다른 셈이라고 했으나, 공통 기호를 정의로 치면 같은 217 입니다.

| codex 주장 | 내 확인(`scratch/p1047/check1047codex.py` → `_check1047codex.out`) | 판정 |
|---|---|---|
| 302/602, 두 번 정의 없음, 31 이름, 공통 기호 엇갈림이 맞음 | `facts1047.py` 출력과 같은 값 | ✅ 사실 |
| `-M` 없는 둘은 `kalloc.c`·`ns_timer.c` | python: `compile without -M: ['src/src/kern/kalloc.c', 'src/src/kern/ns_timer.c']` | ✅ 채택(문장 고침) |
| 공통 기호를 정의로 치면 217 → 197, 20 줄고 새 것 없음; 일곱이 `_cfree`·`_domains` 를 공통 기호로 줌 | python: 217 → 197, 빠지는 20 이름, 새 0; 일곱이 새로 주는 공통 기호는 `_callout`·`_cfree`·`_domains`·`_file`(넷; 부르던 이름은 `_cfree`·`_domains`) | ⚖️ 수는 채택, 공통 기호는 넷으로 적음 |
| 일곱 객체에는 소스 상대 경로가 STABS 에 있고 옛 출력 이름은 없음; `-M` 대상은 소스 이름 | python: 일곱 모두 `D1046d01` 없음, `src/src/` 있음; §1046 `_log/02.out` 첫 줄 `tty_conf.o:` | ✅ 사실(파일째 같음은 판정 조건으로 둠) |
| 스테이지 경로·해시, 실행 뿌리 `src`, RUN·EXPECT 차례, 명령마다 출력 견줌을 판정에 넣을 것; 앞 302 에 오류 출력이 있음 | python: 오류 출력이 있는 명령 58 개 | ✅ 채택 |
| 함께 있는 공통 기호 27 개의 크기가 같음; `__bss` 객체 39 | python: 27, 다른 것 없음; 39 | ✅ 채택(기록, 링크 뒤 자리는 미검증) |
| 회귀 주장은 앞 기록의 모든 입력으로 좁혀야 함; §1044 다시 돌림은 기록 전체로 견줄 것 | `m4_sparc_bcadopt.py` 의 `cmd_compare` 가 기록·게이트·문서 줄을 읽음(이 세션에서 읽은 본문) | ✅ 채택 |
| 장부를 따로 무리로 적고, "잔여 5" 는 이미 다 받아들인 무리임을 밝힐 것; §1046 기록 해시 전체를 고정 | 계획 1186 행: "M5 221 단위 집계는 … 남은 2(`kern_prot`·`ip_output`)이고, M5 잔여 다섯 단위(§919)는 모두 받아들였습니다"; §1046 기록 해시 `a27614ca…` | ✅ 채택 |
| 받아들임은 컴파일까지로 한정 | 설계 의견 | ✅ 채택(1047.3) |

### 1047.6 결과(2026-12-21)
- 실행 `m3p1047-cc`(스테이지 `m3p1044-stage`): 명령 616 개 모두 상태 0, 도구 지문은 실행 앞뒤가 같고 §1018 과 같음. 기록 `09_validation/reconstruction/m5-sparc-datafiles-adopt-20261221.json`(634a7729; `compare` 를 두 번 돌려 바이트째 같음), **accepted**.
- 앞 302 객체와 602 명령의 기록은 `m3p1044-cc` 와 파일째 같고, 일곱 객체와 그 기록은 §1046 과 파일째 같으며 다시 supported 입니다. 309 객체에서 두 번 정의된 이름은 없고, `__bss` 가 있는 객체는 39 개 그대로입니다.
- 부르지만 정의가 없는 이름: 217 → 197(공통 기호를 정의로 침; §1045 의 217 과 같은 셈), 370 → 351(치지 않음). 새로 생긴 이름은 없습니다.
- 장부: M4 장부 871(OM 735 + CBI 136)은 그대로입니다. 새 무리 "M5 자료 파일"은 열하나 가운데 OBJECT_MATCH 7, 남음 4(`conf`·`init_sysent`·`vers`·`vfs_conf`)입니다. 07·스테이지는 바뀌지 않았습니다.
- 검증: 독립 검증 `scratch/p1047/verify1047.py` 16/16(문서를 쓰기 전 14/16: 계획 절과 git 검사 둘), 앞 검증기 `verify1046.py` 11/13(예측한 둘: D384 마지막, git). 회귀: §1044 반영 비교를 지금 트리에서 다시 돌린 기록이 저장된 기록과 도구 칸까지 같음. 도구 시험 12 묶음(지금 트리의 `stage_sparc` 1044 검사, M4 도구 10, 새 도구 2) 모두 통과.
- **내 잘못**: 검증기 첫 판에 변수 이름을 겹쳐 쓴 것과 `struct` 를 가져오지 않은 것, 두 번 실행 오류가 났습니다. 검증기만 고쳤고 판정 조건은 바꾸지 않았습니다.
- **다음 제안(사용자 결정)**:
  - (가, 권함) §1048: not supported 넷의 SPARC 꼴을 원본 바이트로 시험(`vers` 판 글, `init_sysent` 0 번 항목, `vfs_conf` 표, `conf` 장치 표; 작은 것부터). SPARC 덮어쓰기 파일이 되며, SunOS 글은 쓰지 않습니다(D237).
  - (나) M6 첫 단위(ObjC).

## 1048. M5-SPARC-DATA-3 — D386: 남은 자료 파일 넷의 SPARC 꼴 바이트 시험(코딩 전 계획, 2026-12-21; 07 불변, 실기는 컴파일만)

### 1048.1 사실(python; `scratch/p1048/dump1048.py` → `_dump.out`, `conf1048.py` → `_conf.out`; §1046 객체와 원본)
- `vers`: 원본 `__data` [0xf012f180, 0xf012f1f4) 116 B = `_version_major` 4, `_version_minor` 2, `_version_variant` "" (+8), 0 채움, `_version` (+16) 100 B 글 `NeXT Mach 4.2: Sun Apr 27 14:33:09 PDT 1997; root(rcbuilder):Objects/mk-183.34.obj~4/RELEASE_SPARC\n`(원본에 한 번). 07 x86 글은 101 B.
- `init_sysent`: 원본 0 번 항목 = `{1, 0, _indir}`(07: `syss(nosys,0)` = `{0, 0, _nosys}`). 나머지 1,468 B(1 번부터 183 번 항목과 `_nsysent`)는 같음(§1046). `_indir` 는 이미 반영한 SPARC `machdep/sparc/trap.c` 의 `indir()` 입니다.
- `vfs_conf`: 원본 `_vfssw` 20 항목 가운데 6 번이 `{0, 0}`(07: `"swapfs", &swapfs_vfsops`). 문자열은 +160 `spec`, +168 `nfs`, +176 `4.3`, `_vfsNVFS`(+180) = `&vfssw[20]`. 원본에 `_swapfs_vfsops` 가 없습니다.
- `conf`(07 `bsd/dev/i386/conf.c`, 프로젝트 작성 D024): 다른 자리는 셋뿐입니다(§1046 진단, 바이트 4 + 재배치 14).
  - 블록 3 번: 원본 `{nodev, nodev, nodev, nodev, nodev, 0}`(07: `NO_BDEVICE`, 다섯째 칸이 0).
  - 문자 14 번: 원본 `{sdopen, sdclose, sdread, sdwrite, sdioctl, nulldev, seltrue, 0, 0, 0, 0}` — 07 의 `nodev`(여섯째) 하나가 없는 꼴로 뒤가 당겨짐.
  - 문자 38 번: 원본 `{zsopen, zsclose, zsread, zswrite, zsioctl, nulldev, nulldev, zsselect, nodev, nodev, nodev}`(07: `NO_CDEVICE`). `zs*` 는 반영한 SPARC `zs` 파일들의 함수입니다.
- 같은 이름 참고: NeXTMach `mk-108.1/bsd/init_sysent.c`·Darwin `bsd/kern/init_sysent.c` 모두 0 번이 `syss(nosys,0)`; NeXTMach `bsd/vfs_conf.c` 는 6 번이 비어 있음(07 의 swapfs 는 plan 397 x86 판). m68k 덮어쓰기 `v183.34/m68k/src/bsd/kern/init_sysent.c`(계획 774)는 `#if !m68k /* plan 774 (m68k) */ … #else … #endif` 꼴입니다.

### 1048.2 글(p01; `scratch/p1048/iter/p01/src/…`, 07 은 바꾸지 않음)
1. `conf/vers.c`(SPARC 덮어쓰기 자리 `v183.34/sparc/src/conf/vers.c`): 07 글의 꼴 그대로, 머리 주석의 범위를 SPARC 로, 판 글을 원본 글로.
2. `bsd/kern/init_sysent.c`(덮어쓰기 자리 `v183.34/sparc/src/bsd/kern/init_sysent.c`): 07 글 + m68k 꼴의 표시 줄(`plan 1048 (SPARC)`): `int indir();` 선언을 `#if sparc` 안에(파일의 다른 선언과 같은 `int` 꼴; `trap.c` 의 정의는 `void indir()` 이며 이 어긋남은 기록함), 0 번 항목을 `#if !sparc … #else syss(indir,1), … #endif`.
3. `bsd/vfs/vfs_conf.c`(덮어쓰기 자리 `v183.34/sparc/src/bsd/vfs/vfs_conf.c`): 07 글 + 같은 꼴의 표시: `swapfs_vfsops` 선언과 6 번 항목을 `#if !sparc` 안에 두고, `#else` 에 `(char *)0, (struct vfsops *)0,`.
4. `bsd/dev/sparc/conf.c`(새 SPARC 파일, D024 프로젝트 작성): 07 x86 `conf.c` 글에서 머리 주석을 SPARC 범위 [0xf011c7ac, 0xf011d158) 로, 블록 3 번·문자 14 번·문자 38 번을 원본대로, `zs` 함수 선언을 더함.
- 바이트로 정할 수 없는 것(표시 꼴, 선언을 지우느냐 남기느냐, 파일 자리·이름)은 위처럼 m68k·SPARC 앞 절의 꼴을 따르고, 결과에 "바이트로 정하지 않음"으로 적습니다.

### 1048.3 방법
1. 새 도구 `10_tools/reconstruction/m5_sparc_dfsp.py`(+ `test_m5_sparc_dfsp.py`; 이름이 비어 있음을 확인함):
   - `stage`: 시험 스테이지 `08_build/runs/tools/m5p1048-p01-stage` = `m3p1044-stage` 복사 + 글 넷(셋은 같은 자리를 바꾸고, `conf.c` 는 더함; 매니페스트에 바꾼·더한 것을 적음).
   - `cmd`: x86 G1X 줄(`m4_sparc_mdc.sparc_x_line`, `m3_sparc_wide.dep_line`)로 단위마다 `-M` 과 컴파일 둘, 모두 8 줄; `conf` 는 소스 이름만 `src/src/bsd/dev/sparc/conf.c` 로 바꿈. 출력 `P1048p01__<u>.o`, 실행 `m5p1048-sparc-p01`.
   - `compare RECORD`: 단위마다 `m5_sparc_dfp.judge`(§1046 과 같은 판정: 상태 0·오류 없음, `__data` 만, 기호로 놓이고 원본 `__data` 안, l1 OBJECT_MATCH, 범위 안 외부 이름이 정확히 자기 것, 미정의·공통 이름이 원본에 한 번씩) + 객체 `__data` 크기가 원본 범위와 같음(`vers` 116, `init_sysent` 1,476, `vfs_conf` 184, `conf` 2,476) + 글이 07 과 다른 줄 목록(표시 줄만인지) + 새 미정의 이름(`_indir`·`_zs*`)이 원본에 있음. 기호가 주는 자리가 하나라는 판정이 곧 정의 이름마다 원본과 같은 오프셋이라는 뜻입니다.
2. 실기 실행(`scratch/p1048/run1048.sh`, `ST=08_build/runs/tools/m5p1048-p01-stage`), 기록 `09_validation/reconstruction/m5-sparc-datafiles-forms-1048-20261221.json`(컴파일은 한 번, `compare` 를 두 번 돌려 바이트째 같아야 함).
3. 독립 검증 `scratch/p1048/verify1048.py` + 앞 검증기 `verify1047.py`(예측한 BAD: D385 마지막, git → 14/16).

### 1048.4 예측(실행 전)
- 8 명령 상태 0, 넷 모두 supported(§1046 에서 다른 자리가 위의 것뿐이었음). 틀릴 수 있는 곳: `vfs_conf` 의 문자열 차례, `conf` 14 번 항목의 꼴.

### 1048.5 하지 않는 것
- 07 에 넣지 않습니다(반영은 다음 절, 사용자 결정). SunOS 글은 보지도 쓰지도 않습니다(D237). 링크·부팅은 하지 않습니다.

### 1048.6 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 7)와 제 확인
내 쪽 잘못: `init_sysent` 의 같은 부분을 1,472 B 라고 적었으나, 0 번 항목(8 B)을 뺀 1,468 B 입니다(1,472 B 는 표 전체).

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 넷의 사실(`vers` 116 B·글 100 B, `sysent[0]`, `vfssw[6]`·문자열 자리·`_vfsNVFS`, `conf` 세 항목)이 맞고, `conf` 에는 다른 차이가 없음 | `_dump.out`·`_conf.out`(이 세션에서 만든 출력)과 §1046 진단(`conf` 바이트 4·재배치 14, `init_sysent` 1·1) | ✅ 사실 |
| `init_sysent` 의 같은 부분은 1,468 B | python: 1476 − 8 = 1468, 항목 184 | ✅ 채택(고침) |
| `cdevsw[14]` 는 초기값 일곱 개로 `d_stop`=`nulldev`, `d_reset`=`seltrue`; 열한 개를 다 쓴 꼴도 같은 바이트 | `conf.h` 의 `struct cdevsw` 필드 차례(이 세션에서 읽음: open, close, read, write, ioctl, stop, reset, select, mmap, getc, putc) | ✅ 사실: 꼴은 바이트로 정하지 않음(p01 은 일곱 개 꼴) |
| `NO_BDEVICE` 는 `{nodev ×4, 0, 0}`, 원본 3 번은 `d_psize` 가 `nodev` | `conf.h` 의 정의(이 세션에서 읽음) | ✅ 사실 |
| `sparc` 는 정의됨(`specs-sparc` 의 `-Dsparc`, 앞 SPARC 덮어쓰기의 `#if sparc`) | `specs-sparc` 38 행에 `-Dsparc`; `ufs_dir.c` 78 행 `#ifndef sparc`, 94 행 `#if sparc` | ✅ 사실 |
| `indir` 는 `void` 이므로 `extern void indir();` 와 명시 변환을 쓸 것 | `trap.c` 992–993 행 `void` / `indir()`. 그러나 `init_sysent.c` 의 선언은 모두 `int f();` 꼴이고, 변환을 넣으면 원본에 근거 없는 글이 늘어남; 바이트는 같음 | ⚖️ 사실만 채택: `int indir();` 로 두고 어긋남을 기록 |
| `vfs_conf` 에서 `swapfs` 를 빼면 문자열이 +160/+168/+176 에 올 것(예측, 미확인) | §1046 객체의 차례 `swapfs`·`spec`·`nfs`·`4.3`(codex 출력; 실행 결과로 확인할 것) | ⏭️ 실행으로 확인 |
| `conf.c` 를 옮겨도 `<sys/…>` 만 읽으므로 괜찮음; 두 `-M` 목록을 견줄 것 | `conf.c` 10–15 행이 모두 `#import <sys/…>`(이 세션에서 읽음) | ✅ 채택: `-M` 목록 비교를 진단에 넣음 |
| 판정에 정확한 `__data` 크기를 넣을 것; 반복 확인이 무엇인지 밝힐 것 | 설계 의견 | ✅ 채택(1048.3) |
| 반영 때 고지·출처 기록을 할 것 | 반영 절의 일 | ⏭️ 다음 절 |

### 1048.7 결과(2026-12-21)
- 글 p01(도구 `10_tools/reconstruction/m5_sparc_dfsp.py texts 01` 이 07 글에서 정해진 고침만으로 만듦), 시험 스테이지 `m5p1048-p01-stage`(955 파일: `m3p1044-stage` + 바꾼 셋 + 더한 `bsd/dev/sparc/conf.c`), 실행 `m5p1048-sparc-p01`: 명령 8 개 상태 0, 오류 출력 없음, 도구 지문은 실행 앞뒤가 같고 §1018 과 같음.
- 기록 `09_validation/reconstruction/m5-sparc-datafiles-forms-1048-20261221.json`(9b7fbd3c; `compare` 를 두 번 돌려 바이트째 같음): **넷 모두 supported**(첫 시도). `__data` 크기 `vers` 116·`init_sysent` 1,476·`vfs_conf` 184·`conf` 2,476 이 원본 범위와 같고, 바이트·재배치 차이 0, 자리는 원본 기호(0xf012f180·0xf010a808·0xf010bfd8·0xf011c7ac). `vfs_conf` 의 문자열은 예측대로 +160/+168/+176 에 옵니다.
- 글이 07 과 다른 곳: `init_sysent` 표시 줄 7 줄 더함(지운 줄 없음), `vfs_conf` 6 줄 더함(지운 줄 없음), `conf` 는 머리 주석·세 항목·`zs` 선언. `conf` 의 `-M` 목록은 §1046 과 소스 이름 하나만 다름(50 항목).
- 바이트로 정하지 않은 것: 표시 꼴(`#if !sparc … #else … #endif`), `swapfs_vfsops` 선언을 남긴 것, `conf.c` 의 자리·이름, `cdevsw[14]` 의 일곱 개 꼴, `int indir();` 선언(정의는 `void`).
- 검증: 독립 검증 `scratch/p1048/verify1048.py` 11/11(문서를 쓰기 전 9/11: 계획 절과 git 검사 둘), 앞 검증기 `verify1047.py` 14/16(예측한 둘: D385 마지막, git). 도구 시험 `test_m5_sparc_dfsp.py` 5·`test_m5_sparc_dfp.py` 7·`test_m5_sparc_dfadopt.py` 5 통과.
- **내 잘못**: 검증기 첫 판의 `conf` 글 검사가 줄 집합으로 견주면서 다른 항목에도 남는 줄(`nodev, nodev, nodev`)을 "지워진 줄"로 기대해 BAD 가 났습니다. 기대값만 고쳤습니다.
- **다음 제안(사용자 결정)**: §1049 반영 — 07 에 SPARC 덮어쓰기 셋(`v183.34/sparc/src/conf/vers.c`, `…/bsd/kern/init_sysent.c`, `…/bsd/vfs/vfs_conf.c`)과 새 파일 `…/bsd/dev/sparc/conf.c` 를 넣고(`stage_sparc.py` 에 더함, `init_sysent`·`vfs_conf` 는 07 본 파일의 NeXTMach 고지를 그대로 둠, `PROVENANCE.tsv`·`MODIFICATIONS.md` 기록), 실행 = `m3p1047-cc` 의 줄 + 넷. 그러면 M5 자료 파일 열하나가 모두 끝납니다.

## 1049. M5-SPARC-DATA-4 — D387: §1048 의 SPARC 꼴 넷을 07 에 반영(코딩 전 계획, 2026-12-21; 실기는 컴파일만)

### 1049.1 사실(python; `scratch/p1049/facts1049.py` → `_facts.out`)
- §1048 p01 글 넷(SHA-256): `conf/vers.c` 796001f9…, `bsd/kern/init_sysent.c` 48eca40a…, `bsd/vfs/vfs_conf.c` c2dcedf7…, `bsd/dev/sparc/conf.c` b4c1e69e…; 넷 모두 supported(기록 9b7fbd3c).
- 07 에 이 이름의 SPARC·common 덮어쓰기는 없습니다(07 본 파일 `src/conf/vers.c`·`src/bsd/kern/init_sysent.c`·`src/bsd/vfs/vfs_conf.c` 를 SPARC 에서 가림). `bsd/dev/sparc/conf.c` 는 새 파일입니다(x86 `bsd/dev/i386/conf.c` 는 SPARC 에서 컴파일하지 않음).
- `m3p1047-cc` 309 객체 + 넷: 두 번 정의된 이름 없음, 넷이 정의하는 외부 이름 12 개는 309 와 겹치지 않음. 부르지만 정의 없는 이름 197 → 202(공통 기호를 정의로 침; 빠짐 10 = `_sysent`·`_bdevsw` 등, 새로 15 = `conf` 가 부르는 `_km*` 5·`_sd*` 7·`_sg*` 3; 아직 정의가 없는 이름이며 어느 M6 파일 몫인지는 확인하지 않음), 공통 기호 제외 셈 351 → 357. 함께 있는 공통 기호 13 개는 크기가 같음.

### 1049.2 07 에 넣는 것(§1044 의 꼴)
1. 파일 넷(§1048 p01 글 그대로, 바이트째): `07_kernel/v183.34/sparc/src/conf/vers.c`, `…/sparc/src/bsd/kern/init_sysent.c`, `…/sparc/src/bsd/vfs/vfs_conf.c`(07 본 파일의 글과 고지를 그대로 두고 `plan 1048 (SPARC)` 표시가 붙은 SPARC 갈래와 선언을 더한 덮어쓰기), `…/sparc/src/bsd/dev/sparc/conf.c`(새 SPARC 파일). 표시 줄의 계획 번호는 꼴을 찾은 §1048 그대로 둡니다.
2. `07_kernel/PROVENANCE.tsv` 4 행(표 `plan 1049 (D387)`): `init_sysent` 는 07 본 파일 행과 같은 `nextmach+darwin01`(CMU·Apple APSL·UC 고지는 파일 안), `vfs_conf` 는 `nextmach`(이력과 출처 줄은 파일 안), `vers`·`conf` 는 authored(D024; `vers` 는 newvers 꼴의 SPARC 생성 결과를 원본 바이트로 재구성, `conf` 는 프로젝트가 쓴 x86 07 파일에서 만듦, 다른 참고 글 없음). 표시 줄의 번호를 1048 로 둔 것(계획 977 처럼 시험 글을 바이트째 둠; 계획 921 은 번호를 바꿨음)을 MODIFICATIONS 에 적음. `07_kernel/MODIFICATIONS.md` 4 행. `07_kernel/v183.34/README.md` 46 행 끝에 한 문장. 근거 노트 `06_reconstruction/evidence/sparc-datafiles.md`(§1046–§1049 요약; `int indir();` 와 `void indir()` 의 어긋남, `conf` 가 부르는 정의 없는 이름 15 를 적음). 새 행에는 `plan 1044 (D382)` 표를 쓰지 않음(§1044 검사가 그 수를 셈).

### 1049.3 도구
1. `10_tools/reconstruction/stage_sparc.py --plan 1049`: `SPARC_C` 에 넷(1049), `PS1049`(글 해시 고정), `STAGE_1044`(+ 매니페스트 해시), `precheck_1049`(스테이지 = `m3p1044-stage` 의 경로 + `conf.c`; 내용이 다른 것은 바꾼 셋뿐; 넷이 고정 해시이고 SPARC 덮어쓰기에서 옴; `init_sysent`·`vfs_conf` 는 `m5_sparc_dfsp.make(07 본 파일)` 과 같음), 관문에 `sparc1044`(되돌린 나무에서 `--plan 1044` 스테이지를 다시 만들어 `m3p1044-stage` 매니페스트와 견줌). `PLAN < 1049` 의 동작은 바꾸지 않습니다.
2. 새 `pre1049_tree.py` + `pre1049.json`(§1044 의 `pre1044_tree.py` 꼴: 넷과 그 행·문장을 빼고 세 문서의 이전 해시를 확인).
3. 새 반영 도구 `m5_sparc_dfsadopt.py`(+시험; 이름 비어 있음 확인): `cmd` = 실행 `m3p1049-cc` = `m3p1047-cc` 의 줄(접두 `V1047__` → `V1049__`) + §1048 p01 의 8 줄(출력 `P1048p01__<u>.o` → `V1049__L2_<x86 번호>__<u>.o`; `conf` 는 395). `compare` 의 받아들임 조건: 스테이지 955 파일·매니페스트·precheck; 관문 99 = §1044 관문 이름 98 + `sparc1044`, 모두 참; 도구 지문이 실행 앞뒤와 §1018 과 같음; §1047·§1048 기록의 SHA-256 전체 고정; 실행 무결성(RUN 624·EXPECT 313, 차례); 앞 309 객체와 기록이 `m3p1047-cc` 와 파일째 같음; 넷이 p01 객체·기록과 파일째 같고 `m5_sparc_dfp.judge` + 크기로 다시 supported; 두 번 정의 없음; 정의 없는 이름 197 → 202·351 → 357(목록 고정); 함께 있는 공통 기호의 크기가 같음; `__bss` 가 있는 객체 집합이 39 개 그대로(이름까지); 07 의 넷이 p01 글과 같고, 07 본 파일·다른 덮어쓰기는 그대로; 문서 행이 정해진 것과 같음.
4. 장부: M4 871 그대로, M5 자료 파일 OBJECT_MATCH 11, 남음 0.

### 1049.4 회귀와 검증
1. 되돌린 나무 `scratch/p1049/tree1049`(`pre1049_tree.py`): 그 07 이 HEAD `576c18b2f` 의 07 과 파일째 같은지(+ 로컬 `reboot.h`) 확인. 그 안에서 §1044 반영 비교(도구 해시는 `stage_sparc.py` 만 달라야 함)와 앞 회귀(§1044 의 `jobs1.sh` 묶음: 1041·1037·1035·1032·1030 비교, recheck, regress 115 + 9)를 다시 만들어 돌림. 지금 트리에서 §1047 반영 비교를 다시 돌려 기록과 같은지(§1046·§1048 시험 비교는 07 문서를 읽지 않으므로 지금 트리에서 다시 돌려 기록과 도구 칸 밖이 같은지만 봄).
2. 도구 시험: `stage_sparc` 의 1049 precheck(지금 트리)와 1044 precheck(되돌린 나무), 지금 트리에서 `--plan 1044` 스테이지 매니페스트가 `m3p1044-stage` 와 같은지, M4 도구 10, M5 자료 도구 4. 되돌린 나무 시험(`scratch/p1044/tests.sh` 의 꼴).
3. 독립 검증 `scratch/p1049/verify1049.py` + 앞 검증기 `verify1048.py`(예측한 BAD: 07 덮어쓰기 없음 검사, D386 마지막, git → 8/11).

### 1049.5 예측
- 616 + 8 = 624 명령 상태 0, 앞 309 와 넷이 파일째 같고 받아들여짐. 회귀는 모두 같음.

### 1049.6 하지 않는 것
- `init_sysent.c`·`vfs_conf.c` 의 고지와 글은 07 본 파일 그대로(표시 줄만 더함). M6 의 `km`·`sd`·`sg` 함수는 다루지 않습니다. 링크·부팅은 하지 않습니다.

### 1049.7 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 6)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| `SPARC_C` 에 `src/…` 와 첫 계획 1049 로 넣으면 `overlay_kind` 가 그 전에는 건너뛰고 `cmd_stage` 가 바꾸거나 더함; PLAN 목록·시험 스테이지·precheck 고르기·관문·머리글을 고칠 것 | `stage_sparc.py` 2546 행 `overlay_kind`(이 세션에서 본문을 읽음: `rel in SPARC_C` 이고 `plan < SPARC_C[rel]` 이면 skip), 2580 행 `cmd_stage`(있으면 replaced, 없으면 added) | ✅ 채택 |
| §1044 비교는 도구 해시가 달라짐(`stage_sparc.py`); 새 행에 1044 표를 쓰지 말 것 | `m4_sparc_bcadopt.py` 의 `provenance_ok`(표 수를 셈)·`readme_ok`(61 줄, 46 행 앞부분) 본문을 이 세션에서 읽음 | ✅ 채택 |
| §1046–§1048 비교는 지금 트리에서 돌려도 됨(07 문서를 읽지 않음) | `m5_sparc_dfadopt.py`(일곱의 덮어쓰기만 봄)·`m5_sparc_dfp.py`·`m5_sparc_dfsp.py` 는 제가 이번 세션에 쓴 도구로, 문서를 읽지 않음 | ✅ 채택 |
| 표시 번호: 계획 921 은 번호를 바꿨고(`ka_number_back`), 계획 977 은 시험 글을 바이트째 둠 | `stage_sparc.py` 의 `precheck_921`(이 세션에서 읽음: plan number set back), `MODIFICATIONS.md` 899–900 행 "the plan 976 p01 text byte for byte" | ✅ 사실: 1048 로 두고 기록 |
| `init_sysent` 출처는 `nextmach+darwin01`(APSL 포함), `vfs_conf` 는 `nextmach` | `PROVENANCE.tsv` 1029·1032 행; 07 `init_sysent.c` 3·32–38·61 행(CMU·Apple APSL·UC) | ✅ 채택(문장 고침) |
| 이름 수 197 − 10 + 15 = 202, 351 − 9 + 15 = 357; 차이는 `_rootfs` | `_facts.out`(이 세션의 출력) | ✅ 사실 |
| 15 이름의 M6 몫은 확인하지 않았음 | 사실(제가 셈하지 않음) | ✅ 채택(문장 고침) |
| 합계: 관문 99, 스테이지 955, RUN 624, EXPECT 313; 관문 이름 집합·도구 지문·기록 해시·공통 기호 크기·`__bss` 집합을 판정에 넣을 것 | python 이 아닌 셈은 하지 않음: 954 + 1, 616 + 8, 309 + 4 는 아래 도구가 다시 셈 | ✅ 채택(1049.3) |
| 근거 노트에 `indir` 어긋남을 남길 것 | §1048 기록의 limits 문장 | ✅ 채택 |

### 1049.8 결과(2026-12-21) — **받아들임: M5 자료 파일 11/11 OBJECT_MATCH(남음 0), M4 장부 871 그대로**
- 07: SPARC 덮어쓰기 셋 `sparc/src/conf/vers.c`(796001f9), `sparc/src/bsd/kern/init_sysent.c`(48eca40a), `sparc/src/bsd/vfs/vfs_conf.c`(c2dcedf7)와 새 파일 `sparc/src/bsd/dev/sparc/conf.c`(b4c1e69e) = §1048 p01 글 바이트째. PROVENANCE 1,413 줄·MODIFICATIONS 974 줄(각 4 행 더함), README 46 행에 한 문장, 근거 노트 `06_reconstruction/evidence/sparc-datafiles.md`.
- 스테이지 `m3p1049-stage` 955 파일·replaced 76·added 73·사전 검사 16/16(= §1048 p01 시험 스테이지와 파일째 같음), 관문 99 모두 참(`sparc1044`: 되돌린 나무의 `--plan 1044` 스테이지 = `m3p1044-stage`).
- 실행 `m3p1049-cc`: RUN 624·EXPECT 313, 상태 모두 0, 오류 출력 없음, 도구 지문 앞뒤 = §1018. 기록 `09_validation/reconstruction/m5-sparc-datafiles-forms-adopt-20261221.json`(80159a00; `compare` 두 번 바이트째 같음): 앞 309 객체와 로그는 `m3p1047-cc` 와, 넷은 §1048 p01 객체·로그와 파일째 같고 다시 supported(크기 116·1,476·184·2,476). 두 번 정의 없음, 정의 없는 이름 197 → 202·351 → 357(목록 그대로), 공통 기호 크기 같음, `__bss` 객체 39 그대로, 문서 검사 참.
- 회귀(되돌린 나무 `scratch/p1049/tree1049` 와 그 안의 여덟 나무; 07 이 §1044 때의 나무와 파일째 같음): 124(115 + §1030·1032·1035·1037·1041·1044 반영 비교와 recheck 넷) 모두 기록과 같음(도구 해시는 `stage_sparc.py` 만 다름), 지금 트리의 §1046·§1047·§1048 비교 셋도 도구 칸까지 기록과 같음. 시험 출력 30 개 모두 통과(새 도구 6).
- 독립 검증 `scratch/p1049/verify1049.py` 23/23(첫 실행 22/23: 아래 (3)), 앞 검증기 `verify1048.py` 8/11(예측한 셋만 BAD: "07 덮어쓰기에 넷 없음", D386 마지막, git).
- **내 잘못과 고침**: (1) 계획 1049.1 에 15 이름을 "모두 M6 ObjC 몫" 이라 적었으나 확인하지 않은 말이었습니다(codex 지적, 고침). (2) §1044 의 `stage_tests.py` 를 베끼면서 건너뛸 시험 수 6 을 7 로 고치지 않아 첫 시험 실행에서 그 파일 하나가 단정으로 멈췄습니다. 수만 고쳐 다시 돌렸고 101 시험 통과. (3) 검증기 첫 판이 "모든 stderr 가 빔" 을 기대했으나 앞 309 객체 가운데 58 개 명령은 `m3p1047-cc` 때와 같은 경고를 냅니다(바이트째 같음). 기대값을 "앞 309 는 `m3p1047-cc` 와 같고 넷은 빔" 으로 고쳤습니다.
- **정해지지 않은 것**: 표시 꼴, `int indir();` 선언, `conf.c` 의 자리·이름, `cdevsw[14]` 일곱 개 꼴(바이트로 정하지 않음, §1048). 링크·부팅은 하지 않았습니다.
- **다음 제안(사용자 결정)**: SPARC 의 남은 일은 M6(ObjC, 236,744 B)와 멈춘 `scsi_control`·`kern_prot`·`ip_output` 입니다. §1050 = M6 을 시작하기 전의 읽기 전용 조사(ObjC 파일 목록과 크기, 컴파일러 `cc1obj` 확인, 첫 단위 후보)를 제안합니다.

## 1050. SPARC-M6-0 — D388: M6(ObjC·DriverKit)을 시작하기 전의 읽기 전용 조사(코딩 전 계획, 2026-12-21; 07·도구 불변, 컴파일 없음)

### 1050.1 사실(python; `scratch/p1050/mods1050.py`·`map1050.py` → `_sparc_modules.json`·`_map.json`)
- SPARC 원본의 ObjC 모듈 73 개(`objc_meta_sparc`): 이름이 절대 경로인 것 23(접두 `/private/Net/seaport/release/.sources/Sources6/mk_proj/mk-183.34/`: `driverkit` 9, `driverkit/sparc` 3, `bsd/dev` 2, `bsd/dev/sparc` 8, `machdep/sparc` 1), 상대 이름 50(`Kernel/…` 32, 디렉터리 없는 이름 15, `sparc/…` 3).
- x86 원본 모듈 76 개(절대 19, 접두 `/BinarySourceCache_Mario1A/mk/mk-183.34.4/`)와 x86 컴파일 꼴(`06_reconstruction/l2_build_forms-s6p398.tsv` 의 `.m` 85 행: `RUNIN src/src/driverkit/libDriver` 51, `src/src/objc-runtime` 12, `…/objc-runtime/HashTable` 1, 절대 경로 `@ABS/` 19, 그 밖 2). x86 모듈 76 개는 모두 이 표의 `-c` 인자로 이름이 같습니다.
- SPARC 모듈과 x86 모듈 이름(절대 접두를 바꿔 맞댐)의 대응: **같은 이름이 있는 것 58**(상대 47 = libDriver 39 + objc-runtime 8, 절대 11 = `driverkit/*.m` 9 + `bsd/dev/SCSIDiskKern.m`·`SCSIGenericKern.m`), **x86 에 같은 이름(접두를 바꾼 이름) 모듈이 없는 것 15**(그 가운데 7 은 x86 의 `bsd/dev/i386/`·`machdep/i386/` 에 같은 파일 이름 모듈이 있음: `swapgeneric`·`km`·`kmDevice`·`kmGraphics`·`EventSrcPCKeyboard`·`EventSrcPCPointer`·`PCPointer`, 같은 글인지는 미정; 절대 12: `machdep/sparc/swapgeneric.m`, `bsd/dev/sparc/` 의 `km`·`kmDevice`·`kmGraphics`·`EventSrcPCKeyboard`·`EventSrcPCPointer`·`PCPointer`·`TYPE5Keyboard`·`SUNMouse`, `driverkit/sparc/` 의 `autoconf_sparc`·`SPARCKernBus`·`SPARCKernDeviceDescription`; 상대 3: `sparc/IOSPARCDirectDevice.m`·`sparc/IOSPARCDeviceDescription.m`·`sparc/SPARCFrameBufferDisplay.m`).
- 실기(읽기만 하는 `ls`, 2026-12-21): x86 의 링크 `/BinarySourceCache_Mario1A/mk/mk-183.34.4 -> /ndrv/openstep-kernel-remade/08_build/runs/ABSROOT` 는 있고, SPARC 접두는 `/private/Net/seaport` 부터 없습니다(`/private/Net` 은 root 소유 디렉터리). D033 은 x86 에 대해 "실기에 그 절대 경로를 링크로 만들어" 재현한다고 정했습니다(`#line` 은 쓰지 않음). `kr_run.py` 의 `@ABS/` 는 x86 접두 하나로 고정입니다(`ABS_PATH`, 계획 304). 모듈 이름은 컴파일러가 보는 파일 이름에서 옵니다: x86 계획 296 의 `s5p286-e1` 은 cc 인자를 그대로 두고 글 맨 앞에 `# 1 "Kernel/NXSpinLock.m"` 한 줄만 넣어 모듈 이름이 원본과 같아졌고, 계획 297 은 `RUNIN src/src/driverkit/libDriver` 와 상대 `-c Kernel/NXSpinLock.m` 으로 `#line` 없이 같게 했습니다(x86 의 첫 ObjC 단위도 `NXSpinLock.m`).
- 도구: `l1_sparc.py` 에는 ObjC 배치가 없습니다(x86 `l1_compare.py` 는 `--place-from-objc` 로 메서드 입구와 `objc_place.py` 를 써서 `__text`·`__OBJC` 절을 놓음; `objc_place.py`·`objc_meta.py` 는 i386 전용). SPARC ObjC 탐침(§793)은 `cc1obj` 로 컴파일되었고 절 21 개 이름이 i386 과 같습니다.

### 1050.2 방법(조사만; 새 조사 스크립트 `scratch/p1050/survey1050.py`, 프로젝트 도구는 고치지 않음)
1. **기록** `09_validation/reconstruction/sparc-m6-survey-1050-20261221.json`(두 번 만들어 바이트째 같음; x86 대응은 x86 원본 모듈이면서 x86 표의 `-c` 이름인 것만): 모듈마다 차례·이름·절대 여부·갈래(abs-x86 / abs-sparc / rel-x86 / rel-sparc)·x86 대응(모듈 이름, 07 소스 경로, x86 컴파일 꼴의 `RUNIN` 디렉터리·등급)·§1045 기록의 구멍·클래스·카테고리·메서드 수·메서드 입구 범위; x86 대응 07 소스마다 i386 에 매인 머리(`i386`·`machdep/i386` 등이 든 `#include` 줄)와 `#if`/`#ifdef` 의 `i386` 줄 수(준비 정도를 보는 셈일 뿐, 판정 아님); SPARC 실기 SDK 사본의 `driverkit/sparc` 머리 셋이 07 쪽에 있는지.
2. **도구 공백 목록**(기록과 1050.6 에 적음): (가) `l1_sparc` 의 ObjC 배치(메서드 입구·`__OBJC` 기록 짝짓기; `objc_place` 는 i386 전용이고 symtab 의 클래스·카테고리 수를 작은 엔디언 낱말의 아래·위 16 비트로 읽으므로 빅엔디언에서는 순서까지 고쳐야 함; 모듈 안에서의 클래스·카테고리 짝짓기, 다른 모듈의 클래스에 붙은 카테고리 9, 프로토콜 기록, 메서드 없는 모듈 17 의 닻(기호·재배치)), 원본의 `__OBJC` 절 차례·정렬과 선택자·문자열의 합침(`__cstring`·`__meth_var_names`)은 원본에서 셈(합침 규칙 판정은 M7), (나) 절대 모듈 23 을 위한 SPARC 접두(`kr_run` 의 `@ABS` 에 SPARC 접두를 고를 길과 실기의 링크 — 링크는 사용자 작업), (다) SPARC `.m` 컴파일 꼴(x86 꼴 + `sparc_x_line`; `-O` 수준은 탐침으로 정함).
3. **독립 검증** `scratch/p1050/verify1050.py`(프로젝트 도구 없이): SPARC·x86 원본의 `__OBJC,__module_info`·symtab 을 스스로 걸어 모듈 이름과 클래스·카테고리 수를 다시 얻고, 기록이 §1045 기록에서 옮긴 칸(구멍·메서드 입구)은 §1045 기록(해시 고정)과 같은지 보고, 메서드 없는 모듈은 경계 "미정" 으로 적혔는지 보고, i386 머리 셈은 스스로 다시 세고, 갈래와 수를 다시 셉니다; x86 표의 `-c` 인자를 스스로 읽어 대응을 다시 셉니다; 기록과 맞댑니다.
4. **차례 제안**(사용자 결정): 실기 링크 없이 할 수 있는 상대 이름 47 가운데 작은 것부터(예: `Kernel/NXSpinLock.m`·`NXConditionLock.m`·`NXLock.m`, x86 등급 A, 메서드 4·8·4, 메서드 입구 폭 228·424·200 B — 입구의 폭일 뿐 객체 크기는 아님; 배치는 메서드들이 한 차이로 모이는지와 입구 밖 도우미까지 절 전체를 봄) — 그 앞에 도구 (가)를 계획합니다.

### 1050.3 예측
기록과 검증기 값이 1050.1 과 같습니다(73 = 23 + 50; 58 + 15; x86 76·19). `verify1049.py` 는 "07: against HEAD 576c18b2f …"(HEAD 가 바뀜), "D387 last"(1049.1–1049.8 검사 줄), git 세 줄이 BAD(20/23).

### 1050.4 하지 않는 것
07·도구·앞 기록 변경, 컴파일·링크, 실기의 링크 만들기(사용자 작업), ObjC 글 쓰기, 커밋.

### 1050.5 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 5)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 73·23·50·접두별 수, 58·15 가 저장된 입력과 맞음 | `mods1050.py`·`map1050.py` 출력(이 세션) | ✅ 사실(제 셈) |
| `map1050.py` 는 x86 표 행을 x86 원본 모듈인지와 따로 찾음; 둘 다 요구할 것 | python: 행은 있으나 x86 모듈이 아닌 것 0, 반대 0 | ⚖️ 결과는 같음, 조사 스크립트는 둘 다 요구하도록(채택) |
| "SPARC 에만 있음" 은 과함; 7 개는 x86 `i386/` 에 같은 파일 이름 | python: x86 모듈 `bsd/dev/i386/{EventSrcPCKeyboard,EventSrcPCPointer,PCPointer,km,kmDevice,kmGraphics}.m`, `machdep/i386/swapgeneric.m` | ✅ 채택(문구 고침) |
| 모듈 이름의 출처는 확인 안 함 | 저장소 근거: 보관 `RECONSTRUCTION_PLAN-245-320.md` 1416 행(`s5p286-e1`, 줄 표지 한 줄로 이름이 같아짐), 1452 행(`s5p287-it1`, `RUNIN` + 상대 `-c`) | ✅ 제가 근거를 찾아 적음(1050.1) |
| `objc_place` 는 클래스·카테고리 수를 작은 엔디언 낱말로 읽음 등 끝 순서만의 일이 아님; 모듈 안 짝짓기·프로토콜·메서드 없는 모듈의 닻·절 차례·정렬·합침 | `objc_place.py` 72–73 행(`ncls_ncat & 0xffff`, `>> 16`) 열람; 카테고리 9·메서드 없는 모듈 17 은 §1045 기록 | ✅ 채택(1050.2 의 2) |
| 셋은 첫 단위로 합당; 입구 폭 NXLock 200·NXSpinLock 228·NXConditionLock 424 B, 입구 폭은 크기가 아님 | python(§1045 기록): 200·228·424 | ✅ 채택(1050.2 의 4) |
| `verify1049` 예측은 HEAD 검사까지 셋이 BAD(20/23) | `verify1049.py` 의 HEAD 검사(`git rev-parse` = 576c18b2f) 열람; 지금 HEAD 709952a2b | ✅ 채택(1050.3) |
| 검증기가 기록의 모든 칸을 다시 확인해야 함; 메서드 없는 모듈은 경계 미정으로 | 설계 의견 | ✅ 채택(1050.2 의 3) |

### 1050.6 결과(2026-12-21, 읽기 전용)
- 기록 `09_validation/reconstruction/sparc-m6-survey-1050-20261221.json`(fb138664; `survey1050.py` 를 두 번 돌려 바이트째 같음). 1050.1 의 수가 모두 그대로 나왔습니다: 모듈 73 = 절대 23 + 상대 50, 갈래 abs-x86 11·abs-none 12·rel-x86 47·rel-none 3, x86 모듈 76(절대 19)·`.m` 표 85 행, 메서드 없는 모듈 17(경계 미정).
- x86 대응 07 소스 58 개는 모두 07 에 있습니다. 직접 `i386` 머리를 부르는 것은 넷(`driverkit/driverServerXXX.m`, libDriver `IODiskPartition.m`·`Kernel/AudioStream.m`·`Kernel/IOAudio.m`)입니다(간접으로 부르는 머리는 세지 않음).
- SDK 의 `driverkit/sparc` 머리 셋(`IOSPARCDeviceDescription.h`·`directDevice.h`·`driverTypes.h`)은 SPARC 스테이지(`components/driverkit-1/driverkit/sparc/`)에 바이트째 있습니다.
- 첫 단위 후보 `Kernel/NXSpinLock.m`·`NXConditionLock.m`·`NXLock.m`: 상대 이름, x86 등급 A, `RUNIN src/src/driverkit/libDriver`, 메서드 4·8·4, 구멍 9, 07 글에 `i386` 머리·조건 없음.
- 도구 공백(기록 `tool_gaps`): (가) `l1_sparc` 의 ObjC 배치(빅엔디언 `__OBJC` 기록 짝짓기, 다른 모듈의 클래스에 붙은 카테고리, 프로토콜, 메서드 없는 모듈의 닻), (나) 원본 `__OBJC` 절 차례·정렬과 선택자·문자열 합침 셈, (다) `kr_run` 의 SPARC 접두와 실기 링크(사용자 작업, 절대 모듈 23 에만 필요), (라) SPARC `.m` 컴파일 꼴.
- 검증: 독립 검증 `scratch/p1050/verify1050.py` 12/12(문서를 쓰기 전 10/12: 계획 절과 git 검사 둘, 예측대로), 앞 검증기 `verify1049.py` 20/23(예측한 셋: HEAD 검사, D387 마지막, git).
- **내 잘못**: (1) 계획 초안에 15 개를 "SPARC 에만 있는 것" 이라 적었으나, 7 개는 x86 의 `i386/` 에 같은 파일 이름 모듈이 있습니다(codex 지적, 고침). (2) `verify1049` 예측을 21/23 으로 적었으나 HEAD 가 바뀌어 HEAD 검사도 BAD 입니다(20/23, codex 지적, 고침). (3) D388 행을 쓸 때 줄바꿈 대신 글자 `\n` 이 들어가 끝의 두 글자만 고쳤습니다.
- **다음 제안(사용자 결정)**: §1051 = 도구 (가)·(라): `l1_sparc` 의 ObjC 배치(x86 `objc_place`·`placements_from_methods` 를 SPARC 로 옮김, 새 파일로 두고 x86 도구는 그대로)와 SPARC `.m` 컴파일 꼴을 계획하고, 셋(`NXSpinLock`·`NXConditionLock`·`NXLock`)을 07 의 x86 글 그대로 SPARC 로 컴파일하는 탐침으로 시험(07 불변, 실기는 컴파일만). 절대 모듈 23 을 위한 실기 링크는 그보다 뒤에 따로 여쭙겠습니다.

## 1051. SPARC-M6-1 — D389: SPARC ObjC 배치 도구와 첫 탐침(`NXSpinLock`·`NXConditionLock`·`NXLock`)(코딩 전 계획, 2026-12-21; 07 불변, 실기는 컴파일만)

### 1051.1 사실
- x86 의 ObjC L1(`l1_compare.py --place-from-objc`)은 두 갈래로 놓습니다: `placements_from_methods`(객체의 `-[Class(Cat) sel]` 기호를 원본 메타데이터의 IMP 와 `(owner, category, kind, selector)` 로 짝지어 한 차이일 때 `__text` 를 놓음; 엔디언에 매이지 않음, `macho_obj` 만 씀)와 `objc_place.placements`(객체의 module → symtab → class/metaclass/ivars/method list, category → method list 를 원본 기록과 짝지어 `__OBJC` 절마다 한 차이일 때 놓음; i386 전용, symtab 의 클래스·카테고리 수를 작은 엔디언 낱말의 아래·위 16 비트로 읽음, `objc_place.py` 72–73 행).
- `objc_meta_sparc.Meta.read()` 의 클래스 기록에는 `isa`·`ivars`·`methods`·`meta_methods` 가, 카테고리 기록에는 메서드 목록 포인터가 없습니다(x86 `objc_meta.py` 76–87 행에는 있음). `objc_meta_sparc.py` 를 고치면 §1045·§1050 기록의 도구 해시 검사가 깨지므로 고치지 않습니다.
- `l1_sparc.compare(img, obj, placements, by_symbol)` 는 주어진 절 자리에서 재배치 추론으로 나머지 절을 놓고, 문자열·리터럴 포인터 절(`S_CSTRING`·`S_4BYTE`·`S_8BYTE`·`S_LITPTR`)은 내용으로 확인합니다. ObjC 갈래는 없습니다.
- x86 선례(보관 `RECONSTRUCTION_PLAN-245-320.md` 1452 행 `NXSpinLock` 의 `RUNIN` 결과, 1460–1461 행 나머지 둘의 진단과 방법, `l2_build_forms-s6p398.tsv` 213–215 행의 등급 A): 셋은 `RUNIN src/src/driverkit/libDriver`, libDriver 꼴(`-fwritable-strings` 없음, `-g -O3 -fno-omit-frame-pointer`), `-c Kernel/<이름>.m` 으로 07 글 그대로 OBJECT_MATCH(등급 A). 07 글은 Darwin 본문 + D030 머리 주석이고, 부르는 머리는 `machkit/NXLock.h`·`kernserv/lock.h`(`NXConditionLock` 은 `kern/sched_prim.h` 도)입니다. 셋 다 `i386` 머리·조건이 없습니다(§1050).
- SPARC 스테이지 `m3p1049-stage` 에는 이 머리들(`nextdev/machkit/NXLock.h`, `src/kernserv/lock.h`, `src/kern/sched_prim.h`, `nextdev/objc/*.h`)이 있고 libDriver 글은 `.c` 셋뿐입니다(락 셋 없음). SPARC 커널 C 꼴은 x86 꼴의 `-O3` 를 `-O2` 로 바꾼 것입니다(D183, `m4_sparc_mdc.sparc_x_line`).
- 원본의 `__OBJC` 절 형식(python): `__message_refs`·`__cls_refs` 는 리터럴 포인터(5), `__class_names`·`__meth_var_names`·`__meth_var_types` 는 문자열(2), 나머지는 보통(0). 셋의 클래스·메타클래스는 프로토콜 목록을 가리키는데 그 목록은 `__cat_cls_meth` 절에 있습니다(0xf0140100·0xf014010c·0xf0140118). 원본에는 밖의 절대 기호 `.objc_class_name_NXSpinLock` 등 셋이 값 0 으로 있습니다.
- 원본(§1045 기록): 셋은 구멍 9 에 있고 메서드 4·8·4, 입구 폭 228·424·200 B, 모듈 이름 `Kernel/NXSpinLock.m`·`Kernel/NXConditionLock.m`·`Kernel/NXLock.m`.

### 1051.2 도구(새 파일만; 앞 도구는 고치지 않음)
1. **`10_tools/reconstruction/objc_sparc_place.py`**(+시험): 
   - `image_records(img)`: `objc_meta_sparc.Meta(img).read()` 에 더해, 원본의 클래스마다 `isa`·`ivars`·인스턴스 메서드 목록·메타클래스 메서드 목록, 카테고리마다 두 메서드 목록 포인터를 빅엔디언으로 다시 읽음(모듈 이름을 열쇠에 넣음).
   - `pairs(objpath, recs)`: 객체의 `__OBJC` 기록을 빅엔디언으로 걷고(symtab 의 수는 `>2H`), 클래스·카테고리는 **같은 모듈 안에서만** 원본과 짝지음. 클래스·메타클래스의 프로토콜 목록과 그 프로토콜 기록·메서드 설명 목록도 짝지음. 짝이 없거나 둘 이상이면 이유와 함께 거절.
   - `placements(objpath, recs)`: 절마다 차이가 하나일 때만 자리를 줌(x86 과 같은 규칙).
   - `compare(img, objpath)`: 원본 기호 자리(`placements_from_image`) + 메서드 자리(`l1_compare.placements_from_methods`, 원본 메서드는 `objc_meta_sparc`; 결과가 `__TEXT,__text` 이고 객체의 메서드 집합이 그 모듈의 원본 메서드 집합과 같아야 함) + 기록 자리 → `l1_sparc.compare(…, by_symbol=…)`(이름 붙인 인자). 자리가 서로 다르면 거절. 결과에 갈래별 정보를 붙임.
   - 시험: 탐침 객체로 OBJECT_MATCH, 망가뜨린 사본(메서드 바이트, `__class` 의 한 낱말, 모듈 이름, 재배치 자리의 값, 리터럴 칸)은 DIFF/거절, 모듈이 다른 클래스로는 짝짓지 않음, 작은 엔디언 객체는 거절.
2. **`10_tools/reconstruction/m6_sparc_lkp.py`**(+시험; §1048 `m5_sparc_dfsp.py` 꼴): `stage`(= `m3p1049-stage` + 07 의 세 `.m` 을 `src/driverkit/libDriver/Kernel/` 에 바이트째), `cmd`, `compare`.
   - 명령: x86 표(`l2_build_forms-s6p398.tsv`)의 세 행 `argv` 에서 `-arch i386` → `-arch sparc`, 출력 이름만 바꿈, `RUNIN src/src/driverkit/libDriver`. 최적화는 **`-O2`(SPARC 커널 꼴, D183)와 `-O3`(x86 libDriver 꼴) 둘 다** 컴파일해 어느 쪽이 맞는지 봄(6 객체). 각 객체에 `-M` 줄도 둠(머리 출처 확인).
   - 판정(객체마다): 빅엔디언 SPARC `MH_OBJECT`; 명령 성공·오류 출력 없음; `-M` 의 머리가 모두 스테이지 매니페스트에 있음; 모듈 이름과 클래스·카테고리 집합이 원본 모듈과 같음; 메서드(선택자·형식)가 원본 모듈과 같음; 각 `__OBJC` 절의 크기가 짝지은 기록에 맞음; `__bss`·COMMON 이 있으면 따로 적음; `objc_sparc_place.compare` 가 OBJECT_MATCH(`object_reasons` 없음; `__text` 는 메서드로 한 차이, `__OBJC` 기록 절은 기록으로, 나머지는 추론·내용 확인); 객체가 절에 정의하는 밖의 이름이 원본에 한 번씩 있고 놓인 주소가 같음; `.objc_class_name_*` 절대 기호는 객체와 원본 모두 값 0 인지 따로 봄; 부르는 이름과 밖의 재배치 대상이 원본에 있음. supported = 이 모두.
3. 실행 `m6p1051-sparc-p01`(지문 앞뒤 = §1018; 한 변형이라도 실패하면 `collect` 가 전체를 거절하므로 그때는 다시 계획), 기록 `09_validation/reconstruction/m6-sparc-locks-1051-20261221.json`(같은 실행 결과로 `compare` 를 두 번 돌려 바이트째 같음).

### 1051.3 예측
- x86 과 같은 글·꼴이므로 셋 모두 어느 한 최적화 수준에서 supported 일 것이라는 가설입니다(어느 쪽인지는 예측하지 않음). 맞지 않으면 그 차이를 기록하고 07 은 그대로 둡니다.
- 도구 시험 통과, 앞 도구 해시 불변.

### 1051.4 검증
- 독립 검증 `scratch/p1051/verify1051.py`(프로젝트 도구 없이): 객체의 `__OBJC` 기록과 원본 기록을 스스로 걸어 짝짓고, 메서드 기호로 `__text` 자리를 스스로 정하고, 재배치 자리 밖의 바이트를 스스로 맞대고, 재배치 자리의 값도 스스로 다시 셈(밖 기호·지역 절, 리터럴 칸은 가리키는 내용으로), 모듈 이름을 봄. 앞 검증기 `verify1050.py`(예측한 BAD: "D388 last" 를 포함한 계획 줄, git → 10/12).

### 1051.5 하지 않는 것
07 반영(supported 이면 다음 계획에서 사용자 결정), 절대 경로 모듈, 실기 링크, 앞 도구 수정, 커밋.

### 1051.6 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 5)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| `placements_from_methods` 는 그대로 쓸 수 있으나 원본 메서드를 모듈로 좁히지 않음; 결과 절과 메서드 집합을 확인할 것 | `l1_compare.py` 437–464 행(이 세션에서 읽음: 열쇠 `(owner, category, kind, selector)`, 모듈 없음) | ✅ 채택(1051.2 의 1) |
| 원본 `__OBJC` 절 형식: 5 = `__message_refs`·`__cls_refs`, 2 = 이름 셋, 0 = 나머지 | python(`macho_obj`, 이 세션) 같은 값 | ✅ 사실(1051.1) |
| 클래스·메타클래스의 프로토콜 목록이 `__cat_cls_meth` 에 있어 그 사슬을 걸어야 함 | python: 셋의 +36 낱말 0xf0140100·0xf014010c·0xf0140118, 자리 `__cat_cls_meth` | ✅ 채택(1051.1·1051.2) |
| `compare` 의 넷째 자리 인자는 `ranges`; `by_symbol=` 로 줄 것 | `l1_sparc.py` 202 행 `def compare(img, objpath, placements, ranges=None, by_symbol=())` | ✅ 채택 |
| 원본에 `.objc_class_name_*` 밖 절대 기호가 값 0 으로 있음 | python: 셋 모두 `ABS`, 값 0, 밖 | ✅ 채택(판정에 따로 넣음) |
| 판정 보강: MH_OBJECT·빅엔디언, 정의 집합, 선택자·형식, 기록 크기, 밖 이름의 주소, 재배치 대상; 검증기는 재배치 자리 값도 다시 셈 | 설계 의견; `l1_sparc` 의 빈 `object_reasons` 가 리터럴 절의 참조되지 않은 내용을 보지 않는다는 말은 `l1_sparc.py` 231–235 행(리터럴은 참조로만 확인)과 맞음 | ✅ 채택(1051.2·1051.4) |
| `-M` 은 `RUNIN` 에서도 되고 `EXPECT` 는 기본 이름 | `kr_run.py` 108–128 행(이 세션에서 읽음: `RUNIN` 은 낱말 규칙만 같음); 명령 파일은 만든 뒤 `kr_run.parse_cmdfile` 로 확인 | ⚖️ 만든 뒤 제가 확인 |
| 인용 고침: `objc_meta.py` 76–87, 보관 1452 은 `NXSpinLock` 만, 나머지 둘은 1460–1461 과 표 213–215 | 그 줄들을 열어 봄 | ✅ 채택(고침) |
| "두 번 같음" 은 같은 실행 결과로 `compare` 를 두 번이라는 뜻을 적을 것 | 제 뜻이 그것 | ✅ 채택(문구) |

### 1051.7 결과(2026-12-21)
- 실행 `m6p1051-sparc-p01`(스테이지 `m6p1051-p01-stage` 958 = `m3p1049-stage` 955 + 07 의 세 `.m` 바이트째): 명령 12(`RUNIN`, `-M` 6 + 컴파일 6) 모두 상태 0, 오류 출력 모두 빈 것, 지문 앞 = 뒤 = §1018 기준.
- 기록 `09_validation/reconstruction/m6-sparc-locks-1051-20261221.json`(95600a84; 같은 실행 결과로 `compare` 를 두 번 돌려 바이트째 같음). **셋 × `-O2`·`-O3` 여섯 객체 모두 supported**: `objc_sparc_place.compare` OBJECT_MATCH(이유 없음), 메서드 4·8·4 모두 MATCH, 기록 짝 10, `__OBJC` 보통 절 아홉 + `__text` 를 놓음, 리터럴 절 다섯은 참조로 내용 확인; 모듈 이름 `Kernel/<이름>.m`; 머리(`-M`) 34·40·34 개 모두 스테이지 안; 클래스 이름 표지 `.objc_class_name_<이름>` 은 객체·원본 모두 값 0 의 밖 절대 기호; 부르는 이름 8·16·10 이 원본에 한 번씩, 밖 재배치 대상은 그 부분집합; zero-fill·COMMON 없음; 절에 정의한 밖 이름은 없음(그 검사는 빈 것).
- **`-O2` 와 `-O3` 의 절 바이트는 셋 모두 같습니다**(다른 것은 디버그 기호 차례뿐). 따라서 바이트는 최적화 수준을 가르지 못합니다.
- 원본 자리(python): `__text` 가 `0xf00c9ca4`(252 B)·`0xf00c9da0`(512 B)·`0xf00c9fa0`(224 B) 로 `NXSpinLock` → `NXConditionLock` → `NXLock` 차례로 이어집니다.
- 도구: 새 `objc_sparc_place.py`(+시험 10 OK)·`m6_sparc_lkp.py`(+시험 6 OK). 앞 도구(`objc_place`·`objc_meta`·`objc_meta_sparc`·`l1_sparc`·`l1_compare`·`sparc_reloc`·`macho_obj`·`kr_run`·`m5_sparc_probe`)는 HEAD 와 같습니다. 07 불변.
- 확인한 사실: §1050 이 쓴 x86 원본 `03_original/x86/binaries/mach_kernel` 은 x86 재구성 도구(`l2_*.py`)가 쓰는 원본이고(모듈 접두 `mk-183.34.4`), `03_original/x86-mk-183.34/` 는 계획 410 의 4.2J 설치 조각이라 다른 파일입니다. §1050 은 맞는 쪽을 썼습니다.
- 검증: 독립 검증 `scratch/p1051/verify1051.py`(프로젝트 도구 없이 Mach-O·재배치를 스스로 읽어 객체마다 재배치 49·76·51 개를 다시 셈) 14/14(문서 전 12/14: 계획 절과 git, 예측대로). 망가뜨린 사본 둘(메서드 바이트, 메타클래스 이름 칸)은 그 검증이 잡음(임시 폴더는 지움). 앞 검증기 `verify1050.py` 예측 10/12(“D388 last” 가 든 계획 검사와 git).
- **내 잘못**: (1) 실기 실행 스크립트를 처음 부를 때 스테이지 이름(`ST`)을 빠뜨려 "NO STAGE" 로 멈췄습니다(실행 전에 멈춰 실행 번호는 쓰이지 않음). (2) `verify1051` 의 시험 검사가 "파일 끝이 OK" 를 요구해, 표준 출력이 뒤에 붙은 `_t_lkp.out` 에서 BAD 가 났습니다(시험은 통과; 검사를 "Ran N tests 다음 줄 OK, FAILED 없음" 으로 고침). (3) `test_m6_sparc_lkp` 에 자기 자신과 견주는 뜻 없는 단언을 한 줄 썼다가 돌리기 전에 지웠습니다. (4) `m4_sparc_ntadopt.integrity` 가 `RUN` 줄만 세어 `RUNIN` 실행에 맞지 않는 것을 쓰기 전에 보고, 같은 검사를 `RUNIN` 도 세도록 새 도구 안에 두었습니다.
- **다음 제안(사용자 결정)**: §1052 = 셋을 SPARC 빌드에 넣기(07 글은 x86 것 그대로라 07 의 글은 바꾸지 않고, `stage_sparc` 와 SPARC 컴파일 줄에 `RUNIN src/src/driverkit/libDriver` 꼴을 더함). 바이트가 최적화 수준을 가르지 못하므로 `-O2`(SPARC 커널 규칙 D183)와 `-O3`(x86 libDriver 꼴) 가운데 고르는 것은 사용자 결정입니다.

## 1052. SPARC-M6-2 — D390: §1051 의 락 셋을 SPARC 빌드에 넣기(`-O2`; 코딩 전 계획, 2026-12-21; 07 불변, 실기는 컴파일만)

### 1052.1 사실(python; `scratch/p1052/facts1052.py` → `_facts.out`)
- 07 의 `src/driverkit/libDriver/Kernel/NXSpinLock.m`(2803b299…)·`NXConditionLock.m`(14c148b6…)·`NXLock.m`(cb6a86ff…)는 x86 글 그대로이고, §1051 에서 그대로 SPARC 로 컴파일해 OBJECT_MATCH 였습니다(기록 95600a84). 07 의 `common`·`sparc` 덮어쓰기에 이 경로는 없습니다.
- SPARC 스테이지는 `BASE`(x86 G1X 묶음 스테이지 `m3p809-stage`) 위에 07 의 `common`·`sparc` 덮어쓰기를 얹어 만듭니다(`stage_sparc.cmd_stage`, `overlay_kind`). 07 본 트리의 파일을 더할 길은 없고, `m3p1049-stage`(955 파일, 매니페스트 376445e3…)의 libDriver 글은 `.c` 셋뿐입니다.
- 지금의 SPARC 실행 `m3p1049-cc`(명령 파일 76040b75…): RUN 624·RUNIN 0·EXPECT 313. x86 L2 번호(`06_reconstruction/sparc-text-objects.tsv`)는 `NXSpinLock` 212·`NXConditionLock` 213·`NXLock` 214.
- 313 객체 + §1051 의 `-O2` 객체 셋: 두 번 정의된 이름 없음; 셋이 정의하는 밖 이름은 `.objc_class_name_<이름>` 셋(절대 기호)뿐이고 313 과 겹치지 않음; 정의 없는 이름 202 → 206(공통 기호를 정의로 침), 357 → 361(치지 않음), 빠지는 이름 없음, 새 이름 넷 `.objc_class_name_Object`·`.objc_class_name_Protocol`·`_objc_msgSend`·`_objc_msgSendSuper`(M6 의 ObjC 실행 환경 몫으로 보이나 확인은 하지 않음); 셋에 공통 기호·`__bss` 없음, `__bss` 객체 39 그대로; 313 가운데 셋의 이름을 부르는 객체 없음.
- §1051 객체에는 실행 경로가 들어 있지 않습니다(디버그 기호의 원천 이름은 `Kernel/<이름>.m`). 실행 번호가 들어가는 것은 `-M` 출력(`-I@R/…` 의 절대 경로)뿐입니다. **(틀림 — 1052.7 의 내 잘못 (1): `NXSpinLock` 3·`NXConditionLock` 5 개의 디버그 기호 이름에 `@R/src/src/mach/sparc/simple_lock.h` 의 절대 경로가 들어 있음)**
- 관문 묶음(§1049): 약 1.5 분, 약 1 GB(`08_build/artifacts/m3p1049/gates`). `/mnt/USERS` 여유 4.5 GB.

### 1052.2 도구
1. `10_tools/reconstruction/stage_sparc.py --plan 1052`:
   - 새 표 `MAIN_07 = {경로: 첫 계획}`: 07 본 트리 파일을 SPARC 스테이지에 더함(`07_kernel/<경로>` 를 바이트째 복사; 첫 계획으로 먼저 거르고, 그 경로가 스테이지에 없어야 하고 `common`·`sparc` 덮어쓰기 뿌리에도(건너뛸 파일이라도) 없어야 함; 디스크·매니페스트 대조 전에 넣고 added 로 셈 — added 는 x86 BASE 에 대한 누적이라 73 → 76, replaced 76 그대로). 첫 항목 셋(1052). `PLAN < 1052` 의 동작은 바꾸지 않음.
   - `PS1052`(세 글 해시 고정), `STAGE_1049`(+ 매니페스트 해시), `precheck_1052`(스테이지 = `m3p1049-stage` 의 경로 + 셋; 다른 파일 내용은 모두 같음(경로 집합과 물려받은 항목은 단언); 파일마다 더해짐·고정 해시·출처 `07_kernel/<경로>` 이고 07 본 파일과 바이트째 같음·덮어쓰기 없음의 네 항목 → 12 항목), 고르기 줄 `ts`·`pre`, PLAN 목록, 머리글.
   - 관문 `sparc1049`: 지금 트리에서 `--plan 1049` 스테이지를 다시 만들어 `m3p1049-stage` 매니페스트와 견줌(07 이 §1049 뒤로 바뀌지 않았으므로 되돌린 나무가 필요 없음). 다른 관문보다 먼저(되돌린 나무로 옮기기 전에, 작업 폴더는 처음 cwd 기준 절대 경로로, 스테이지는 하위 프로세스로) 돌림. 관문 100 = §1049 의 99 + `sparc1049`.
   - 시험 `test_precheck_1052`(`test_precheck_1049` 꼴; 한 바이트 바꿈·출처·빠짐·다른 파일·더 있는 파일·빠진 파일·고정 매니페스트를 거절).
2. 새 반영 도구 `m6_sparc_lkadopt.py`(+시험; 이름 비어 있음 확인):
   - `cmd`: 실행 `m3p1052-cc` = `m3p1049-cc` 의 RUN 624 줄(출력 접두 `V1049__` → `V1052__` 만) + §1051 `m6p1051-sparc-p01.cmd` 의 `-O2` `RUNIN` 6 줄(출력 `P1051p01__<u>_O2.o` → `V1052__L2_<212·213·214>__<u>.o` 만). EXPECT 316. 스테이지 `m3p1052-stage`.
   - `compare RECORD` 의 받아들임 조건(모두): 세 07 글이 고정 해시이고 `PS1052`·`MAIN_07` 과 맞고 덮어쓰기 없음; §1051 기록·두 명령 파일(`m3p1049-cc.cmd`·`m6p1051-sparc-p01.cmd`)·원본 SPARC 커널이 고정(SHA-256 전체)이고 여섯 모두 supported; 도구 지문이 실행 앞뒤와 §1018 과 같음; 스테이지 매니페스트(958 파일·replaced 76·added 76·precheck 12 모두 참, 시험 스테이지 `m3p1049-stage` 고정)와 그 내용이 §1051 시험 스테이지 `m6p1051-p01-stage` 와 파일째 같음; 관문 100 = §1049 관문 이름 + `sparc1049`, 모두 참; 실행 무결성(RUNIN 도 셈; 명령 630·EXPECT 316, 상태 줄이 00…629 차례 그대로); 앞 313 객체와 로그가 `m3p1049-cc` 와 파일째 같음; 셋의 객체가 §1051 `-O2` 객체와 파일째 같고(기록의 해시), 오류 출력은 비고, `-M` 출력은 실행 폴더 접두 전체를 바꾸면 §1051 과 같고 대상 이름·첫 원천 이름이 맞고 그 머리가 모두 스테이지 안에 있음; 셋이 `objc_sparc_place.compare` 로 다시 OBJECT_MATCH, 모듈 이름이 원본과 같음; 두 번 정의 없음, 정의 없는 이름 202 → 206·357 → 361(새 넷, 빠짐 없음, 목록 고정), 셋에 공통 기호 없음; `__bss` 객체 39 가 이름까지 그대로; 07 문서(PROVENANCE·MODIFICATIONS·README)가 §1049 기록의 해시와 같음.
   - 장부: M4 871·M5 그대로. 새 무리 "M6 ObjC 모듈": 73 가운데 OBJECT_MATCH 3(`Kernel/NXSpinLock.m`·`Kernel/NXConditionLock.m`·`Kernel/NXLock.m`), 남음 70.
3. 실기 실행 `m3p1052-cc`(스크립트 `scratch/p1052/run1052.sh` = §1051 꼴, `ST=08_build/runs/tools/m3p1052-stage`, 지문 `08_build/artifacts/m6p1052/full-tools-*.txt`), 기록 `09_validation/reconstruction/m6-sparc-locks-adopt-1052-20261221.json`(`compare` 두 번, 바이트째 같음).

### 1052.3 회귀와 검증
1. 07 이 바뀌지 않으므로 앞 기록의 대상(07 글·문서)은 그대로입니다. 바뀌는 것은 `stage_sparc.py` 하나이므로: (가) 관문 100(앞 계획들의 스테이지를 새 `stage_sparc.py` 로 다시 만들어 견줌)이 모두 참, (나) 지금 트리에서 §1049 반영 비교(`m5_sparc_dfsadopt.py compare`)를 다시 돌려 기록(80159a00)과 도구 칸의 `stage_sparc.py` 해시 밖이 같음, (다) `test_stage_sparc.py` 전부와 새 도구 시험·§1051 도구 시험. **(고침 — 1052.7 의 내 잘못 (2): 옛 시험은 지금 트리에서 통과할 수 없으므로 §1049 꼴의 되돌린 나무에서 돌림)**
2. 독립 검증 `scratch/p1052/verify1052.py`(프로젝트 도구 없이; 객체 파일·이름·스테이지 파일을 스스로 셈) + 앞 검증기 `verify1051.py`(예측한 BAD: 계획 검사 줄(D389 마지막이 아님), git → 12/14).

### 1052.4 예측
- 630 명령 상태 0, 앞 313 과 셋이 파일째 같고 받아들여짐. 관문 100 모두 참. §1049 비교 다시 돌림은 `stage_sparc.py` 해시만 다름.

### 1052.5 하지 않는 것
07 글·문서 변경(셋은 이미 07 본 트리의 x86 파일), 절대 경로 모듈·실기 링크, 다른 ObjC 모듈, 링크·부팅, 커밋. 최적화 수준은 바이트가 가르지 못하므로 사용자 결정(D390)으로 `-O2` 를 씁니다.

### 1052.6 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 5)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| `MAIN_07` 복사는 덮어쓰기 고리 뒤면 안전; 첫 계획으로 먼저 거르고, 덮어쓰기 뿌리에 있으면(건너뛸 것이라도) 거절; added 는 BASE 누적이라 73 → 76 | `stage_sparc.py` 2595–2625 행 `cmd_stage`(이 세션에서 읽음: 덮어쓰기 고리 뒤에 디스크·매니페스트 대조), `m5_sparc_dfsadopt.py` 41 행 `STAGE_N = (955, 76, 73, 16)` | ✅ 채택(1052.2) |
| 07 은 §1049 도구 커밋 `613164778` 뒤로 바뀌지 않음; 관문 99 + `sparc1049` = 100; 새 관문은 첫 chdir 전에 | `git diff 613164778 HEAD -- 07_kernel` 0 줄; `08_build/artifacts/m3p1049/gates/gates.json` plan 1049·99 개·모두 참; `cmd_gates` 4313–4321 행(1049 블록이 먼저 chdir) | ✅ 채택 |
| `RUN`·`RUNIN` 은 한 목록에 차례대로 들고 로그·상태 번호를 함께 씀 → 새 줄은 624–629 | `kr_run.py` 108–128 행(`runs.append(['RUNIN', d] + words[2:])`), 246–252 행(`n = '%02d' % i`, 같은 상태 파일) | ✅ 채택(상태 줄 차례 검사) |
| `NT.runs_of` 는 `RUNIN` 을 빼므로 §1051 꼴 무결성을 쓸 것; `-M` 은 실행 폴더 접두 전체를 바꿔 견줄 것 | §1051 에서 같은 것을 보고 `m6_sparc_lkp.integrity` 를 둠(이 세션); `_log/00.out` 의 접두 `/ndrv/openstep-kernel-remade/08_build/runs/m6p1051-sparc-p01/src/`(이 세션에서 봄) | ✅ 채택 |
| 회귀는 관문·§1049 비교·시험이면 충분; §1051 기록의 도구 칸에는 `stage_sparc.py` 가 없음 | §1051 `compare` 의 `tools` 목록(이 세션에서 씀: `stage_sparc.py` 없음) | ✅ 사실 |
| 수(958·76·76·630·316·70)가 맞음; `__bss` 는 이름까지, 두 명령 파일·원본 고정, 스테이지 지도를 §1051 시험 스테이지와 견줄 것 | 수는 아래 도구가 python 으로 다시 셈; 지도 견줌은 1052.2 에 이미 있고 고정 항목을 더함 | ✅ 채택 |
| `verify1051` 12/14 예측 | 계획 검사(D389 마지막)·git 둘이 BAD 가 됨(검증기 본문을 이 세션에서 씀) | ✅ 사실 |

### 1052.7 결과(2026-12-21)
- 스테이지 `m3p1052-stage`(`stage_sparc.py --plan 1052`): 958 파일·replaced 76·added 76·precheck 12/12 모두 참, 매니페스트 112116c6; 내용이 §1051 시험 스테이지 `m6p1051-p01-stage` 와 파일째 같음. `stage_sparc.py` abe5086e·`test_stage_sparc.py` e1f4ae04(HEAD 에 견주어 바뀐 줄은 `ts`·`pre` 고르기 줄과 PLAN 목록 셋뿐, 나머지는 더한 줄).
- 관문 `08_build/artifacts/m3p1052/gates`(약 51 초, 약 1 GB; gates.json 26d427ec): 100 모두 참 = §1049 의 99 + `sparc1049`(지금 트리에서 다시 만든 `--plan 1049` 스테이지 955 파일, 매니페스트가 `m3p1049-stage` 와 파일째 같음). §1049 관문과 값이 다른 것은 `g1` 의 `stage` 칸(그 관문이 만드는 스테이지 이름 `m3p1049-g1x-stage` → `m3p1052-g1x-stage`)뿐.
- 실행 `m3p1052-cc`(명령 파일 5e32a2c4 = RUN 624 + RUNIN 6, EXPECT 316; `m6_sparc_lkadopt.py cmd`): 630 명령 모두 상태 0, 지문 앞 = 뒤 = §1018 기준.
- 기록 `09_validation/reconstruction/m6-sparc-locks-adopt-1052-20261221.json`(2e6c81e3; `compare` 를 두 번(a3·a4) 돌려 바이트째 같음) **받아들임**: 앞 313 객체와 로그가 `m3p1049-cc` 와 파일째 같음; 셋이 `objc_sparc_place.compare` 로 OBJECT_MATCH(메서드 4·8·4 모두 MATCH, 모듈 이름 `Kernel/<이름>.m`), 머리 34·40·34 모두 스테이지 안, `-M` 출력은 실행 폴더 접두를 바꾸면 §1051 과 같음, 오류 출력 빈 것; 셋의 객체(a1f2f69b·71fbb746·433f595e)는 §1051 `-O2` 객체와 머리·절(바이트·재배치)·기호 칸 모두 같고, 다른 것은 디버그 기호 이름 속 실행 폴더(3·5·0 개)뿐(`NXLock` 은 파일째 같음); 두 번 정의 없음, 정의 없는 이름 202 → 206·357 → 361(새 넷 그대로, 빠짐 없음); `__bss` 객체 39 이름까지 그대로; 07 문서가 §1049 기록 해시와 같음.
- 장부: M4 871(OM 735 + CBI 136)·M5 그대로. **M6 ObjC 모듈: 73 가운데 OBJECT_MATCH 3(`Kernel/NXSpinLock.m`·`Kernel/NXConditionLock.m`·`Kernel/NXLock.m`), 남음 70.** 07 불변.
- 도구: 새 `m6_sparc_lkadopt.py`(092f579b) + `test_m6_sparc_lkadopt.py`(2c4aed5b, 시험 5 OK). 앞 도구는 HEAD 와 같음.
- 회귀: (가) 관문 100 모두 참; (나) 지금 트리에서 §1049 반영 비교 `m5_sparc_dfsadopt.py compare` 를 다시 돌려 기록(80159a00)과 견줌 → 다른 칸은 `tools` 의 `stage_sparc.py` 해시 하나뿐(예측대로); (다) 되돌린 나무 아홉(`scratch/p1052/make_trees.sh`; 07 은 §1049 의 같은 나무와 파일째 같음)에서 시험 출력 34 개 모두 OK(`scratch/p1052/tests.sh` → `_tests.out`; 나무 1020 의 `test_stage_sparc` 101(앞 계획 precheck 여덟을 뺌), 각 계획 나무의 precheck 시험 1030·1032·1035·1037·1041·1044·1049·1052, M4·M5 도구 시험, §1051 도구 시험 둘, 새 도구 시험).
- 검증: 독립 검증 `scratch/p1052/verify1052.py`(프로젝트 도구 없이; Mach-O 는 `verify1051` 의 MO 를 ast 로 가져와 날 nlist 까지 견줌, 이름은 316 객체를 스스로 셈) 문서 전 13/15(계획 절과 git, 예측대로) → 문서 뒤 15/15 예측. 앞 검증기 `verify1051.py` 예측 12/14(계획 검사(D389 마지막 아님)와 git).
- **내 잘못**: (1) 1052.1 의 "§1051 객체에는 실행 경로가 없다" 는 틀렸습니다. `src/mach/sparc/simple_lock.h` 를 `-I@R/…` 절대 경로로 찾아 그 디버그 기호 이름에 실행 폴더가 들어갑니다(`NXSpinLock` 3·`NXConditionLock` 5·`NXLock` 0 개). 그래서 첫 `compare`(a1·a2, 기록 아님)는 "§1051 객체와 파일째 같음" 조건에서 둘이 떨어져 받아들이지 않았고, 그 조건을 "머리·절·모든 기호 칸이 같고 기호 이름 속 실행 폴더만 다름(그 수도 같음)" 으로 고쳤습니다(고치기 전 도구는 `scratch/p1052/m6_sparc_lkadopt.py.v1`). 절 바이트는 처음부터 같았습니다. (2) 1052.3 (다) 에 "`test_stage_sparc.py` 전부를 지금 트리에서" 라고 썼으나, 옛 시험 15 개는 07 이 뒤에 바뀌어(§1020 주의문 등) 지금 트리에서는 통과할 수 없습니다(그 출력은 `_t_stage-livetree-wrongmethod.out` 으로 남김). §1049 꼴의 되돌린 나무에서 돌렸습니다. (3) 디스크 여유가 4.5 GB → 2.9 GB 로 줄었습니다(관문 약 1 GB, 되돌린 나무 약 230 MB).
- **다음 제안(사용자 결정)**: M6 의 다음 묶음을 고르는 읽기 전용 조사(남은 상대 이름 ObjC 모듈 47 = x86 짝 있음 44 + 없음 3; 짝 있는 것부터), 또는 절대 경로 이름 모듈 23 을 위한 실기 링크(사용자 작업). 오래된 관문 폴더 `m3p1041`·`m3p1044`(각 약 1 GB) 정리는 사용자 확인 뒤에.

## 1053. SPARC-M6-3 — D391: 다음 M6 묶음을 고르는 읽기 전용 조사(코딩 전 계획, 2026-12-21; 07·도구 불변, 실기 없음)

### 1053.1 사실(python; `scratch/p1053/facts1053.py` → `_facts.out`)
- §1045 기록의 M6 구멍 일곱(2·3·6·7·8·9·10)에 §931 항목 1,604 개가 들고, 항목의 `bytes`(다음 항목까지의 채움 포함) 합은 236,744 B 로 구멍 합과 같습니다(`gap` 칸까지 더한 첫 셈 241,210 은 두 번 센 잘못). 항목의 M2 객체 행(`owner`)은 122 개.
- §1052 로 놓인 락 셋은 행 `sparc-414`·`415`·`416` 입니다. 그 바로 뒤 다섯 행 `sparc-417`(`Kernel/generalFuncsPrivate.m`, 1,032 B)·`418`(`IOBufDevice.m`, 504 B)·`419`(`IONetwork.m`, 920 B)·`420`(`IONetbufQueue.m`, 368 B)·`421`(`devswAndVfssw.m`, 1,548 B)는 이어진 [0xf00ca080, 0xf00cb194) 4,372 B 이고, 키는 행마다 07 libDriver 파일 하나. 항목은 `sparc-417` 의 `_IOVmTaskForBuf`(0xf00ca358, unconfirmed) 하나 밖이 confirmed 입니다(**고침 — 처음에 "항목 모두 confirmed" 로 쓴 것은 제 잘못; codex 지적 1053.7**).
- 다섯의 x86 표 줄(`l2_build_forms-s6p398.tsv`)은 `NXLock.m` 줄과 출력 이름 밖이 같습니다(더한 `-D`/`-U` 없음, RUNIN `src/src/driverkit/libDriver`). x86 등급: 넷 A, `generalFuncsPrivate` P(계획 398 때의 등급이며 지금 x86 커널은 원본과 바이트째 같음). 07 글에 `i386`·`ppc`·`hppa`·`sparc`·`m68k`·`EISA`·`PCI` 가 든 전처리 줄 없음. 07 의 `common`·`sparc` 덮어쓰기에 이 경로들은 없음.
- ObjC 모듈 차례는 x86 과 SPARC 가 같습니다(`NXLock` → `generalFuncsPrivate` → `IOBufDevice` → `IONetwork` → `IONetbufQueue` → `IOEthernet`). `devswAndVfssw.m` 은 두 커널 모두 모듈 기록이 없습니다(`@implementation` 없음). `generalFuncsPrivate.m` 은 모듈 기록이 있으나 클래스·메서드가 없습니다(C 함수 19 항목, 이름 있는 것 18).
- **머리 파일(1053.7 에서 확인)**: 다섯의 직접 `#import` 을 SPARC 컴파일 줄(`m3p1052-cc.cmd` 631 행)의 `-I` 뿌리로 `m3p1052-stage` 에서 찾으면 `driverkit/kernelDriver.h`·`driverkit/IOBufDevice.h`·`driverkit/IONetwork.h`·`driverkit/IONetbufQueue.h` 넷이 없습니다(`devswAndVfssw.m` 의 직접 머리는 모두 있음). 넷은 07 의 SDK 머리(`07_kernel/nextdev/driverkit/`, `IOBufDevice.h` 는 `nextdev_private/driverkit/`; 둘 다 git 밖)에 있고, x86 L2 스테이지(`08_build/runs/s6l4-g2ba/src/components/driverkit-1/driverkit/`)에는 들어 있었습니다. SPARC 스테이지의 `components/driverkit-1/driverkit/` 은 x86 G1X 바탕이 쓴 머리만 가집니다.
- **판정 도구(1053.7 에서 확인)**: 메서드가 0 인 모듈(`generalFuncsPrivate.m`)은 `l1_compare.placements_from_methods` 가 `placed=False` 를 돌려(`l1_compare.py` 459 행) `objc_sparc_place.compare` 가 NOT_MATCH 를 냅니다. 이런 모듈과 모듈 기록이 없는 파일(`devswAndVfssw.m`)은 `l1_sparc` 기호 배치(+ 모듈 기록 따로 확인)가 필요합니다.
- 뒤의 행들은 x86 줄에 `-DMACH_USER_API`·`-UKERNEL_PRIVATE` 가 더해지거나(예: `IOEthernet`·`IOSCSIController`·오디오 무리) 07 글에 아키텍처 전처리 줄이 있습니다(예: `IODirectDevice`·`IODiskPartition`·`IOEthernetDebugger`·`AudioChannel`).

### 1053.2 조사(새 스크립트 `scratch/p1053/survey1053.py`; 프로젝트 도구는 쓰기만)
- 입력 고정(SHA-256): 원본 SPARC·x86 커널, §931·§1045·§1050·§1052 기록, x86 표, `m3p1052-stage` 매니페스트.
- M6 구멍의 M2 행마다: 구멍 번호, 첫 항목·끝(바이트 합), 항목 수·verdict 셈, 키 셈, 이름 없는 항목 수, 메서드 이름(`-[`·`+[`) 항목 수와 그 밖 항목 수; 키가 07 의 `.m`/`.c` 하나면 그 파일의 존재·줄 수·SHA, 덮어쓰기 유무, 아키텍처 전처리 줄(위 낱말, 전처리 줄만), x86 표 줄의 등급·RUNIN·`NXLock` 줄과의 깃발 차이; 원본 ObjC 모듈(이름·차례·클래스·범주·메서드, 범주가 다른 모듈의 클래스인지); 놓인 객체(§1052 실행의 316)와 겹침 없음.
- 직접 머리 찾기: 07 글의 `#import`/`#include` 를 SPARC 컴파일 줄의 `-I` 뿌리(`@R/src/` = 스테이지 뿌리; 따옴표 꼴은 파일의 폴더 먼저)로 `m3p1052-stage` 에서 찾고, 없는 것은 07 `nextdev`·`nextdev_private` 에 같은 상대 경로가 있는지 적음(전이 닫힘은 셈하지 않음 — 탐침의 `-M` 이 정함).
- 판정 갈래: 원본 모듈의 메서드가 있으면 `objc_sparc_place`, 메서드 0 의 모듈이나 모듈 없음은 `l1_sparc` 기호 배치(도구 공백으로 적음).
- 고정 규칙(돌리기 전) — 등급: **R0** = 키가 `driverkit/libDriver/` 의 07 파일 하나, 깃발 차이 없음, 아키텍처 줄 없음, 덮어쓰기 없음, 직접 머리 모두 스테이지에 있음; **R1** = R0 에서 직접 머리만 빠졌고 빠진 것이 모두 07 `nextdev`·`nextdev_private` 에 있음(스테이지에 SDK 머리를 더하는 일이 필요); **B** = 그 밖(까닭을 적음). unconfirmed 항목 수는 등급을 바꾸지 않고 따로 적음(탐침이 정함). R0·R1 행이 이어진 묶음(원본 차례, 사이에 다른 행 없음)을 바이트와 함께 셈.
- 기록 `09_validation/reconstruction/sparc-m6-survey2-1053-20261221.json`(이름 비어 있음 확인).

### 1053.3 예측
- 122 행, 1,604 항목, 236,744 B. 락 셋 바로 뒤 다섯 행(4,372 B)은 `devswAndVfssw` 가 R0, 넷이 R1 로 한 묶음(R0·R1). 그 밖의 묶음도 나올 수 있음(예: `IODisplay`·`IOEventSource`).

### 1053.4 검증
- 독립 검증 `scratch/p1053/verify1053.py`(프로젝트 도구 없이 §931 항목·x86 표·07 글을 스스로 읽어 셈; 기록의 수와 묶음을 다시 얻음) + 앞 검증기 `verify1052.py`(예측한 BAD: 계획 검사 줄(D390 마지막 아님)·HEAD 대조 줄(§1052 가 커밋됨)·git → 12/15).

### 1053.5 하지 않는 것
컴파일·실기·07 변경·도구 변경·커밋. 행의 끝은 §931 항목에서 온 것이며 객체의 길이를 증명하지 않습니다(탐침이 정함).

### 1053.6 다음 제안(조사 뒤)
§1054 = 고른 묶음(예측대로면 다섯)을 07 글 그대로 `-O2` 로 SPARC 컴파일하는 탐침(§1051 꼴; R1 은 탐침 스테이지에 07 SDK 머리를 더함; ObjC 는 `objc_sparc_place`, 메서드 0·모듈 없음은 `l1_sparc` 기호 배치).

### 1053.7 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 5)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 항목 `bytes` 는 다음 항목까지(§919 틈 끝에서 자름)의 길이라 합이 236,744; `gap` 은 §919 틈 다섯의 번호(0–4)라 더하면 뜻 없음 | `scratch/p931/scope.py` 45–70 행(`gi` = 틈 번호, `b = min(end, GAPS[g][1])`); python: `gap` 값 집합 {0,1,2,3,4}, `bytes` 합 236,744 = 구멍 합 | ✅ 채택(1053.1 에 적음) |
| `sparc-417`…`421` 은 [0xf00ca080, 0xf00cb194) 에 이어지고 사이에 다른 행 없음; `sparc-417` 에 unconfirmed 하나(`_IOVmTaskForBuf` 0xf00ca358) | python 으로 다섯 행의 항목과 verdict 를 셈(unconfirmed 는 그 하나, 나머지 넷은 없음); 범위 합 4,372 | ✅ 채택(제 잘못을 1053.1 에서 고침) |
| 다섯의 x86 줄은 `NXLock.m` 줄과 입력·출력 밖이 같음; `generalFuncsPrivate` 의 뒤 x86 명령(`s6l4-g2ba/run.cmd` 65 행)도 같음 | python: 다섯 모두 파일 이름을 바꾸면 줄이 같음(RUNIN 같음); `s6l4-g2ba/run.cmd` 65 행을 열어 출력 밖이 TSV 줄과 같음(`-O3`). §404 링크 입력과 바이트째 같다는 부분은 확인하지 않음(계획에 쓰지 않음) | ⚖️ 부분 채택 |
| 넷의 직접 머리 `driverkit/kernelDriver.h`·`IOBufDevice.h`·`IONetwork.h`·`IONetbufQueue.h` 가 SPARC 스테이지에 없음; `devswAndVfssw.m` 의 직접 머리는 있음 | `m3p1052-cc.cmd` 631 행의 `-I` 뿌리; 스테이지에서 `find` 로 넷 없음, `driverkit/devsw.h`·`machkit/NXLock.h` 있음; 넷은 `07_kernel/nextdev(_private)/driverkit/` 와 `s6l4-g2ba/src/components/driverkit-1/driverkit/` 에 있음 | ✅ 채택(규칙에 머리 찾기와 R1 등급을 더함) |
| 메서드 0 모듈은 지금의 `objc_sparc_place.compare` 로 NOT_MATCH | `objc_sparc_place.py` 243–270 행(`if not minfo['placed']` → NOT_MATCH), `l1_compare.py` 457–464 행(`if n and …` 일 때만 `placed=True`) | ✅ 채택(판정 갈래를 더함) |
| `kern/sched.h` 는 스테이지에서 찾아지고 `machine/sched_param.h` 는 `STAT_TIME=1` 로 꺼진 갈래 | 확인하지 않음(직접 머리만 셈하는 조사에 쓰지 않고, 전이 닫힘은 탐침이 정함) | ⏭️ |
| `verify1052` 는 지금 12/15(HEAD 대조·D390 마지막·git) | 검사 15 개 가운데 HEAD·D390·git 상태를 보는 셋이 BAD 가 될 것을 검증기 본문(23–123 행)에서 확인; 실행은 조사 뒤 제가 다시 함 | ⚖️(실행 결과는 1053 결과에 적음) |

### 1053.8 결과(2026-12-21)
- 기록 `09_validation/reconstruction/sparc-m6-survey2-1053-20261221.json`(4de7a03d; `survey1053.py` 를 두 번 돌려 바이트째 같음). 실기·컴파일 없음, 07·도구 불변.
- M6 구멍 일곱: 행 122·항목 1,604·236,744 B(구멍 합과 같음). 등급: placed 3(988 B, §1052 의 락 셋)·**R0 1(1,548 B)·R1 11(28,184 B)**·B 107(206,024 B). B 의 까닭(행마다 여럿일 수 있음): 키가 07 파일 하나가 아님 46, x86 줄이 `NXLock.m` 과 다름 51, `driverkit/libDriver/` 밖 35, 아키텍처 줄 32, 빠진 머리가 07 SDK 머리에도 없음 2(`IODeviceDescription.m`: `driverkit/KernBus.h`·`KernDeviceDescription.h`, `EventInput.m`: `machdep/m88k/xpr.h`·`mon/mon_service.h`).
- R0·R1 이 이어진 묶음 다섯(합 29,732 B = R0 + R1): `IODisplay`+`EventDriver` 11,560 B; `EventIO`+`IOEventSource`+`KeyMap` 5,996 B; `SCSIDiskThread` 4,388 B(unconfirmed 1); **락 셋 바로 뒤 다섯 행 [0xf00ca080, 0xf00cb194) 4,372 B**(`generalFuncsPrivate`·`IOBufDevice`·`IONetwork`·`IONetbufQueue` R1, `devswAndVfssw` R0; unconfirmed 1 = `_IOVmTaskForBuf`); `IOTokenRing` 3,416 B. 예측대로입니다.
- 주의: `EventDriver`·`EventIO` 가 찾지 못한 머리에 `bsd/dev/machine/ev_private.h` 가 있습니다. `machine/` 경로의 SDK 머리는 아키텍처를 고르는 길이라 SPARC 에서 무엇이 되는지는 이 조사로 정하지 않았습니다.
- 판정 갈래: 다섯 가운데 `IOBufDevice`·`IONetwork`·`IONetbufQueue` 는 `objc_sparc_place`, `generalFuncsPrivate`(모듈 기록 있음·메서드 0)·`devswAndVfssw`(모듈 기록 없음)는 `l1_sparc` 기호 배치 + 모듈 기록 확인이 필요합니다(도구 공백).
- 검증: 독립 검증 `scratch/p1053/verify1053.py`(프로젝트 도구 없이 §931 항목·x86 표·07 글·스테이지를 스스로 읽어 122 행의 등급을 제 규칙으로 다시 셈) 문서 전 6/8(계획 절과 git, 예측대로) → 문서 뒤 8/8 예측. 앞 검증기 `verify1052.py` 12/15(예측한 셋: HEAD 대조·D390 마지막·git).
- **내 잘못**: (1) 1053.1 에 다섯 행의 항목이 "모두 confirmed" 라고 썼으나 `sparc-417` 에 unconfirmed 하나가 있습니다(codex 지적, 고침). (2) 첫 셈 스크립트가 `bytes` 에 `gap`(틈 번호)을 더해 241,210 으로 두 번 셌습니다(계획 전에 알아채 고침). (3) 조사 스크립트의 까닭 이름 정리가 숫자를 모두 바꿔 "x86" 이 "xN" 으로 나왔습니다. 기록을 쓰기 전에 고쳤습니다(고치기 전 스크립트 `survey1053.py.v1`).
- **다음 제안(사용자 결정)**: §1054 = 락 셋 바로 뒤 다섯 행(4,372 B)을 07 글 그대로 `-O2` 로 SPARC 컴파일하는 탐침입니다. 탐침 스테이지에 07 SDK 머리 넷(`driverkit/kernelDriver.h`·`IONetwork.h`·`IONetbufQueue.h` 는 `07_kernel/nextdev/`, `IOBufDevice.h` 는 `nextdev_private/`)을 x86 L2 스테이지처럼 `components/driverkit-1/driverkit/` 에 더하고, 전이 머리는 `-M` 으로 확인합니다. 판정은 ObjC 셋 `objc_sparc_place`, 둘은 `l1_sparc` 기호 배치 + 모듈 기록 확인(새 탐침 도구 안).

## 1054. SPARC-M6-4 — D392: 락 셋 바로 뒤 다섯 행의 SPARC 탐침(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만)

### 1054.1 사실(python; `scratch/p1054/facts1054.py` → `_facts.out`)
- 대상(§1053 기록 4de7a03d): `sparc-417` `Kernel/generalFuncsPrivate.m`(0xf00ca080, 1,032 B)·`418` `IOBufDevice.m`(0xf00ca488, 504 B)·`419` `IONetwork.m`(0xf00ca680, 920 B)·`420` `IONetbufQueue.m`(0xf00caa18, 368 B)·`421` `devswAndVfssw.m`(0xf00cab88, 1,548 B). 07 글(07 본 트리, 덮어쓰기 없음)의 SHA: `d5516f77`·`8c666f49`·`ab43fab3`·`43bac88b`·`eb248702`.
- x86 실행 `s6l4-g2ba` 가 다섯을 컴파일했고(입력 목록의 다섯 `.m` 이 07 과 SHA 같음), 그 `-M` 출력(`out/_log` 62·10·40·06·60)의 머리를 `m3p1052-stage` 와 견주면 **없는 것은 열 개**뿐입니다: 다섯 `.m` 과 머리 다섯 `components/driverkit-1/driverkit/kernelDriver.h`(`generalFuncsPrivate`)·`IOBufDevice.h`·`IODirectDevice.h`(둘 다 `IOBufDevice`)·`IONetwork.h`·`IONetbufQueue.h`. 열 개 모두 x86 스테이지 파일과 07 파일(`07_kernel/nextdev/driverkit/`, `IOBufDevice.h` 는 `nextdev_private/driverkit/`, `.m` 은 `07_kernel/src/…`)의 바이트가 같습니다. 둘 다 git 밖이고 출처는 `07_kernel/PROVENANCE.tsv` 에 있습니다(SDK 사본·D030 authored).
- 스테이지에 있는 머리 가운데 x86 과 바이트가 다른 것은 SPARC 의 `machine/` 머리 등입니다(`generalFuncsPrivate` 7, `IOBufDevice` 6, 셋 0). x86 의 머리 닫힘은 i386 꼴이므로 SPARC 의 실제 닫힘은 탐침의 `-M` 이 정합니다.
- x86 표 줄(`l2_build_forms-s6p398.tsv`): 다섯 모두 `/bin/cc -arch i386 ` 으로 시작하고 ` -c Kernel/<이름>.m -o @R/stage/F__<이름>.o` 로 끝나며 `-O3` 하나, `-fwritable-strings` 없음. 등급 A 넷, `generalFuncsPrivate` P(계획 398 때).
- x86 객체: `IONetwork`·`IONetbufQueue` 는 `__text` 와 ObjC 절만, `IOBufDevice` 는 그 밖에 `__cstring` 25 B 와 COMMON `_master_cpu`(§1054.6 의 codex 지적; 처음 글은 `__cstring` 을 빠뜨렸음); `devswAndVfssw` 는 `__text` 1,093·`__data` 68 B 와 버퍼 COMMON 열; `generalFuncsPrivate` 는 `__text` 844·`__cstring` 25·`__bss` 16 B 와 COMMON 열셋(`_IOTask`·`_IOTask_kern` 과 버퍼 이름들), ObjC 절은 모듈·기호·문자열·참조뿐(클래스 없음).
- 판정 도구(§1053.7): `objc_sparc_place.compare` 는 메서드 0 의 모듈에 NOT_MATCH 를 냅니다. 앞 도구는 고치지 않습니다.

### 1054.2 도구(새 파일 `10_tools/reconstruction/m6_sparc_g2p.py` + 시험; 이름 비어 있음 확인)
- `stage NN`: `m3p1052-stage`(매니페스트 112116c6 고정) 사본 + 위 열 개(07 파일을 바이트째; 머리는 논리 경로 `components/driverkit-1/driverkit/<이름>`; 각 파일의 SHA 를 x86 `s6l4-g2ba` 입력 목록의 같은 경로 값과 견줘 고정). 968 파일. 스테이지 `08_build/runs/tools/m6p1054-pNN-stage`.
- `cmd NN`: 단위마다 `-M` 한 줄 + 컴파일 한 줄(`RUNIN src/src/driverkit/libDriver`; x86 표 줄에서 `-arch i386` → `-arch sparc`, `-O3` → `-O2`(D390), 출력 이름만 바꿈). 명령 10·EXPECT 5. 실행 `m6p1054-sparc-pNN`.
- `compare NN RECORD`: 단위마다
  - 무결성(`RUNIN` 도 셈; 상태 줄 차례), 오류 출력 빈 것, `-M` 의 머리가 모두 스테이지 안, 더한 머리 다섯 가운데 실제로 쓰인 것과 쓰이지 않은 것.
  - ObjC 셋: `objc_sparc_place.compare` → OBJECT_MATCH, 모듈 이름이 원본과 같음.
  - `generalFuncsPrivate`(원본 모듈 0xf01512f4, 클래스·범주·메서드 0): `objc_sparc_place.compare` 를 그대로 쓰고(기록 자리·기호 자리·충돌 검사·`by_symbol` 이 그 안에 있음), 그 이유 가운데 `methods: not placed` 한 줄만, 원본 모듈의 메서드가 0 이고 객체에 메서드 기호가 없을 때에 한해 빼고 봄. 기록 오류·자리 충돌·다른 이유는 그대로 실패. 모듈 이름은 `Kernel/generalFuncsPrivate.m` 이어야 함.
  - `devswAndVfssw`(원본 모듈 기록 없음): `l1_sparc.placements_from_image` + `l1_sparc.compare`(기호 배치, `by_symbol`). 비지 않은 `__OBJC` 절이 하나라도 있으면 OBJECT_MATCH 가 될 수 없음(빈 절은 진단으로만 적음).
  - 모든 단위: UNDF·COMMON 이름은 원본에 한 번씩 있어야 함(§1046 `m5_sparc_dfp` 꼴). COMMON 의 크기·정렬·주인과, 기호로만 놓인 `__bss`(`l1_sparc` 의 `placement-only`)는 확인하지 못한 것으로 따로 적음. 그래서 COMMON 이 있는 단위의 판정은 "OBJECT_MATCH(COMMON 할당은 확인 못 함)" 이고, `__bss` 가 있는 `generalFuncsPrivate` 는 "text+data supported, bss unverified" 꼴.
  - `__text` 자리가 위 행의 시작과 같음(다섯이 원본 차례대로 이어짐).
  - 판정: OBJECT_MATCH, 또는 "text+data supported, bss unverified"(§1002 꼴), 그 밖은 not supported 와 까닭.
- 실행 스크립트 `scratch/p1054/run1054.sh`(§1052 꼴, `ST=`), 지문 `08_build/artifacts/m6p1054/pNN-tools-{pre,post}.txt` = §1018 기준.
- 기록 `09_validation/reconstruction/m6-sparc-g2-1054-20261222.json`(`compare` 두 번, 바이트째 같음).

### 1054.3 예측
- 다섯 모두 컴파일되고(머리 다섯을 더하면 SPARC 닫힘도 스테이지 안), ObjC 셋 OBJECT_MATCH, `devswAndVfssw` OBJECT_MATCH, `generalFuncsPrivate` 는 text(+ObjC 기록) 맞고 `__bss` 확인 불가. 맞지 않으면 그 까닭을 다음 반복(p02…)의 근거로 씀.

### 1054.4 검증
- 독립 검증 `scratch/p1054/verify1054.py`(프로젝트 도구 없이 스테이지·명령·객체·재배치를 스스로 읽음) + 앞 검증기 `verify1053.py`(예측한 BAD: 계획 검사(D391 마지막 아님)·git → 6/8).

### 1054.6 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 1 머리 다섯의 x86 출처가 계획과 같고(`IOBufDevice.h` 만 `nextdev_private`), x86 스테이지는 `mach_set=sdk`·`prefer_07`, `public_sdk` 없음 | `08_build/runs/tools/s6l4-g2ba-stage.manifest.json` 을 python 으로 읽음: 다섯 줄의 출처 `07_kernel/nextdev/driverkit/…`(넷)·`07_kernel/nextdev_private/driverkit/IOBufDevice.h`, `mach_set sdk`·`prefer_07 True`·`public_sdk None`; `l2_rebuild.py:42`(STAGE_OPTS)·`:73-75`(public_sdk → G5); 바이트는 `_facts.out`(x86 입력 목록 SHA 와 07 같음 True ×5) | ✅ |
| 2 `IODirectDevice.h`→`IODevice.h`→`driverTypes.h`→`machine/driverTypes.h` 가 `ARCH_INCLUDE` 로 `sparc/driverTypes.h` 에 감; 전체 SPARC 닫힘은 확인 안 함 | `07_kernel/nextdev/driverkit/IODirectDevice.h:10`, 스테이지 `IODevice.h:10-17`, `machine/driverTypes.h:6-8` 을 열었고 `ls` 로 `sparc/driverTypes.h`·`directDevice.h` 있음, 머리 다섯에 `machine/`·`i386` 이 없음(grep 0 줄) | ✅ — 닫힘은 탐침의 `-M` 이 정함(계획 그대로) |
| 3 메서드 0 모듈의 예외는 타당; `pairs()` 는 클래스 전에 모듈·symtab 을 짝지움; 기록 오류·충돌은 실패로 둘 것 | `objc_sparc_place.py:157-169`(module·symtab pair, `ncls+ncat` 0 이면 빈 차례)·`:245-266`(충돌·`by_symbol`·`methods: not placed`); 원본 모듈 기록을 `image_records` 로 읽음: `Kernel/generalFuncsPrivate.m` 0xf01512f4, 0/0/0 | ✅ 채택 — 판정을 `objc_sparc_place.compare` 그대로 + 한 이유만 빼는 꼴로 고침 |
| 4 x86 `devswAndVfssw.o` 는 `__text` 1,093·`__data` 68 B 뿐; 원본에 그 모듈 기록 없음; 비지 않은 ObjC 절은 막음 | python `macho_obj.parse`: `{'__text': 1093, '__data': 68}`; `image_records`: 모듈 73 가운데 `devsw` 든 이름 0 | ✅ 채택 |
| 5 §1046 은 UNDF·COMMON 이름이 원본에 한 번씩인지만 보았고 크기·정렬·주인은 확인 안 함; `l1_sparc` 는 기호로 놓인 zero-fill 을 통과로 침 | `m5_sparc_dfp.py:123-127`·`:159`(limits 글), `l1_sparc.py:240-242`(`placement-only`)·`:333`(통과 상태) | ✅ 채택 — 이름 검사와 "COMMON 할당은 확인 못 함" 단서를 더함 |
| 6 다섯 행의 시작·크기, 958+10=968, 명령 10·EXPECT 5 는 맞음; x86 `IOBufDevice` 에 `__cstring` 25 B 가 빠짐 | `06_reconstruction/sparc-objects.tsv:420-424` 를 열어 시작·끝·크기 1032/504/920/368/1548 확인, python 으로 `m3p1052-stage.manifest.json` 파일 958; `macho_obj.parse`: `IOBufDevice` `__cstring` 25, `generalFuncsPrivate` `__cstring` 25·`__bss` 16 | ✅ — 제 1054.1 글을 고침 |

### 1054.7 p01(`-O2`) 결과와 p02 의 근거
- p01: 다섯 모두 컴파일(상태 0, 무결성 전부 참). `IONetbufQueue` OBJECT_MATCH, `IOBufDevice` OBJECT_MATCH(COMMON 할당 확인 못 함), 나머지 셋 not supported. 1054.3 의 예측은 셋에서 틀렸습니다.
- 원본 바이트의 `call` 대상(python): `_IOConvertPort` 는 `IOGetKernPort`·`IOTaskGetPort` 가 아니라 `__io_get_kern_port`(0xf00ca2d0)·`__io_task_get_port`(0xf00ca330)를 바로 부름. `_IOAddToBdevsw`(232 B)·`_IOAddToCdevsw`(256 B)는 `At` 함수를 부르지 않고 그 몸통의 `memcmp` 둘을 가짐(`-O2` 객체의 `_IOAddToBdevsw` 는 52 B). 자동 펼치기, 곧 `-O3` 의 꼴이며 x86 libDriver 의 수준과 같습니다.
- `IONetwork` 는 크기 920 B 가 같으나 `static` 함수 넷이 원본에서는 메서드 앞(0xf00ca680), 객체에서는 뒤.
- p02: 같은 글·같은 머리, 수준만 `-O3`. D390 이 락 셋에 고른 `-O2` 는 바이트로 정해지지 않은 값이었으므로(§1051: 두 수준의 절 바이트 같음) p02 가 맞으면 그 선택을 다시 물어야 합니다.

### 1054.5 하지 않는 것
07 변경·SPARC 빌드 반영(§1052 꼴은 다음 절)·다른 묶음·링크·부팅·커밋. 앞 도구(`objc_sparc_place` 등)는 고치지 않습니다.

### 1054.8 결과(2026-12-22)
- 기록 `09_validation/reconstruction/m6-sparc-g2-1054-20261222.json`(e0316502; `compare` 두 번 바이트째 같음, 실행 `m6p1054-sparc-p05`)와 x86 대조 `m6-sparc-g2-x86-1054-20261222.json`(427a57eb, 실행 `m6p1054-x86-net03`). 지문은 모든 실행에서 앞뒤가 같음.

| 반복 | 수준·글 | generalFuncsPrivate | IOBufDevice | IONetwork | IONetbufQueue | devswAndVfssw |
|---|---|---|---|---|---|---|
| p01 | `-O2`, 07 글 | 다름 | 맞음 | 다름 | 맞음 | 다름 |
| p02 | `-O3`, 07 글 | 맞음(bss 확인 못 함) | 맞음 | 콜백 넷 다름 | 맞음 | 맞음 |
| p03·p04 | `-O3`, 콜백 `if/else`·`?:` | 맞음(bss 확인 못 함) | 맞음 | 콜백 넷 다름 | 맞음 | 맞음 |
| p05 | `-O3`, 콜백 `if (!device) return -1;` 먼저 | text+data supported, bss unverified | OBJECT_MATCH(COMMON 할당 확인 못 함) | OBJECT_MATCH | OBJECT_MATCH | OBJECT_MATCH(COMMON 할당 확인 못 함) |

- **수준**: `generalFuncsPrivate`·`devswAndVfssw`·`IONetwork` 는 `-O2` 로는 맞지 않고 `-O3` 로 맞습니다. `IOBufDevice`·`IONetbufQueue` 와 §1051 의 락 셋은 두 수준에서 절 바이트가 같아 정해지지 않습니다. 그래서 D390 의 락 셋 `-O2` 는 바이트와 어긋나지는 않지만, 같은 libDriver 의 근거로는 `-O3` 가 자연스럽습니다(반영 절에서 사용자 결정).
- **`IONetwork.m` 콜백**: 원본 SPARC 는 `be` 로 갈라져 메시지 보내기를 먼저 둡니다. 진단 실행 `m6p1054-{sparc,x86}-net02` 의 다섯 꼴 가운데 부정 조건을 먼저 쓴 둘(`neg`, `else` 를 붙인 `negelse`)만 SPARC OBJECT_MATCH 이고 x86 객체도 그대로입니다. 둘은 바이트로 가를 수 없어 바꿀 것이 적은 `neg` 를 골랐습니다. x86 바이트만으로는 07 의 지금 글과 `neg` 도 갈리지 않습니다. 07 은 이 절에서 바꾸지 않았습니다.
- 확인하지 못한 것: `generalFuncsPrivate` 의 `__bss`, COMMON 의 크기·정렬·주인.
- 검증: `scratch/p1054/verify1054.py` 16/16(도구 없이 재배치까지 다시 읽음; `-O2` 와 07 꼴·`if/else`·`?:` 는 맞지 않는 음성 대조), 앞 검증기 `verify1053.py` 6/8(예측대로 D391 마지막·git). 단위 시험 6 개 OK.
- 제 잘못: (1) 1054.3 의 예측이 셋에서 틀림(수준을 `-O2` 로 둔 탓). (2) 사실 스크립트의 경로 변환을 처음에 잘못 써서 고침. (3) 스테이지 이름을 주지 않아 첫 실행이 시작 전에 멈춤(실행 ID 는 쓰이지 않음).

### 1054.9 다음 제안(§1055)
다섯을 SPARC 빌드에 `-O3` 로 반영. `IONetwork.m` 의 콜백 넷은 07 본문을 `neg` 꼴로 바꿈(x86 객체는 같음; m68k 원본 커널에는 `IONetwork` 기호도 `driverkit` 문자열도 없고 링크 `m7p787-ln1` 의 입력에도 없어 대상 아님). 락 셋도 `-O3` 로 맞출지 함께 결정.

## 1055. SPARC-M6-5 — D393: §1054 의 다섯을 `-O3` 로 SPARC 빌드에 반영, `IONetwork.m` 콜백 고침, 락 셋도 `-O3`(코딩 전 계획, 2026-12-22; 실기는 컴파일만)

### 1055.1 사실(python; `scratch/p1055/facts1055.py`·`bss1055.py` → `_facts.out`·`_bss.out`)
- 실행 `m3p1052-cc`(명령 파일 5e32a2c4…): RUN 624 + RUNIN 6, EXPECT 316. 그 객체 316 + §1054 p05 객체 다섯: 두 번 정의 없음, 다섯이 정의하는 밖 이름 31 은 앞과 겹치지 않음. 정의 없는 이름 206 → 215·361 → 370(각각 `_IOGetKernPort` 하나가 풀리고 `.objc_class_name_IODirectDevice` 와 `__io_*` 아홉이 새로 생김). 다섯의 COMMON 13 이름은 앞 객체와 크기가 모두 같고 `_IOTask`·`_IOTask_kern` 둘만 새 이름.
- `generalFuncsPrivate` 의 `__bss` 16 B: `zerofill_sparc.analyse` 로 참조 17(LO10 9·HI22 8)이 자리를 `[0xf01330b4, 0xf01330c4)` 하나로 정함. 검사 일곱 모두 참, 앞 39 자리와 겹침 없음, 음성 대조 걸림 → `reference-inferred`(CBI, §1035 꼴).
- 락 셋의 `-O3` 객체(§1051 p01)는 `-O2` 와 절(바이트·재배치)과 비디버그 기호의 모임이 같음. 비디버그 기호의 차례와 디버그 기호의 내용은 다름(처음 글 "디버그 기호의 차례만" 은 틀렸음, §1055.6).
- `IONetwork.m` 의 `neg` 글은 x86 에서 받아들인 객체와 절·재배치·비디버그 기호가 같음(기록 427a57eb). m68k 커널에는 이 파일이 없음(§1054.9).
- 07 문서가 바뀌므로 앞 계획의 나무 도구(`pre1049_tree.py`, 문서 해시 고정)는 §1055 앞 상태로 되돌린 나무에서 돌려야 함.

### 1055.2 07 의 변경
1. `07_kernel/src/driverkit/libDriver/Kernel/IONetwork.m`: 콜백 넷의 `if (device) return A; return B;` → `if (!device) return B; return A;`(§1054 p05 글과 바이트째 같음). 머리 글은 그대로(파일 자체가 authored). 덮어쓰기가 아니라 본 파일을 고침: x86 객체가 같아 한 글로 두 아키텍처를 만족하므로.
2. `PROVENANCE.tsv` 그 행의 파일 SHA 와 한 구절, `MODIFICATIONS.md` 새 행 하나, `06_reconstruction/evidence/x86-IONetwork.md` 끝에 §1055 문단(새 SHA; `.diff` 는 계획 319 의 글 그대로임을 적음). 다른 넷과 머리 다섯은 07 에 이미 있는 그대로.

### 1055.3 도구
1. `stage_sparc.py --plan 1055`: 새 표 `ADD_07 = {스테이지 경로: (07 원천, 첫 계획)}` 에 열 개(다섯 `.m`, SDK 머리 넷 `07_kernel/nextdev/driverkit/`, `IOBufDevice.h` 는 `nextdev_private/`). `MAIN_07` 은 고치지 않음(§1052 도구·시험이 그 값을 고정). `PS1055` 해시 고정, `STAGE_1052` 고정, `precheck_1055`(스테이지 = `m3p1052-stage` + 열; 파일마다 더해짐·고정 해시·출처와 바이트·덮어쓰기 없음 → 40 항목), 관문 `sparc1052`(되돌린 나무에서 `--plan 1052` 스테이지 = `m3p1052-stage`), 앞 관문들은 그 나무 안에서. 관문 101. 파일 968, replaced 76, added 86. 시험 `test_precheck_1055`.
2. `pre1055_tree.py`(+`pre1055.json`): `pre1049_tree.py` 꼴로 07·도구 사본을 만들고 `IONetwork.m`·`PROVENANCE.tsv`·`MODIFICATIONS.md` 를 §1055 앞 바이트로 되돌림(고정 해시로 확인).
3. 반영 도구 `m6_sparc_g2adopt.py`(+시험): 실행 `m3p1055-cc` = `m3p1052-cc` 의 줄(접두 `V1052__` → `V1055__`; 락 셋의 여섯 줄은 `m6p1051-sparc-p01.cmd` 의 `-O3` 줄로, 번호 624–629 그대로) + `m6p1054-sparc-p05.cmd` 의 열 줄(출력 `V1055__L2_<359·217·241·215·310>__<이름>.o`). 명령 640·EXPECT 321.
   받아들임 조건: 고정 입력(원본, 세 명령 파일, 기록 §1051·§1052·§1054 둘); 지문; 스테이지 = §1054 p05 시험 스테이지와 파일째 같음; 관문 101 모두 참; 무결성(상태 차례 포함)·명령 목록; 앞 313 객체와 로그가 `m3p1052-cc` 와 파일째 같음; 락 셋 = §1051 `-O3` 객체(`canon`)이고 절이 `m3p1052-cc` 와 같음; 다섯 = §1054 p05 객체(`canon`, 기록의 해시)이고 `-M` 도 실행 폴더를 바꾸면 같음; ObjC 여섯은 다시 `objc_sparc_place.compare` OBJECT_MATCH; `generalFuncsPrivate` 는 `__bss` 추론이 위와 같음(CBI); 이름 셈 위와 같음; COMMON 크기 충돌 없음; `__bss` 객체 39 → 40; 07 `IONetwork.m` = p05 글 = x86 대조 실행이 컴파일한 글; 문서 행.
   장부: M4·M5 그대로. M6 ObjC 모듈 73 가운데 3 → 7(OBJECT_MATCH 6 + CBI 1), 모듈 기록 없는 파일 `devswAndVfssw.m` 하나 OBJECT_MATCH. M6 바이트 988 + 4,372 = 5,360 B.
4. 실행 `m3p1055-cc`(스크립트 §1054 꼴), 기록 `09_validation/reconstruction/m6-sparc-g2-adopt-1055-20261222.json`(두 번, 바이트째 같음).

### 1055.4 회귀와 검증
- 관문 101; `pre1055` 나무 안에서 §1052 반영 비교를 다시 돌려 기록(2e6c81e3)과 `stage_sparc.py` 해시 밖이 같음; 시험: `scratch/p1052/tests.sh` 꼴(되돌린 나무는 `pre1055` 나무에서 차례로 만듦) + 새 시험 둘. 독립 검증 `verify1055.py` + 앞 검증기 `verify1054.py`(예측 BAD 넷: `IONetwork` 글 대조(07 이 이미 바뀜), 스테이지의 07 대조(`IONetwork.m` 예외가 없어짐), 계획 검사(D392 마지막), git → 12/16; `git diff 07_kernel` 검사도 커밋 전에는 BAD → 11/16).
### 1055.5 하지 않는 것
다른 묶음, 링크·부팅, 푸시, 앞 기록·앞 도구의 변경, x86 전체 재빌드(열린 항목으로 남음; `IONetwork` 객체만 확인).

### 1055.6 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 1 `ADD_07` 을 따로 두면 `MAIN_07` 단언이 지켜짐; 복사는 덮어쓰기 뒤·디스크 대조 앞, 고르기 줄은 1055 를 앞에; 968/76/86/40; p05 의 `IONetwork.m` 출처 칸은 `net_text('neg')` 라 바이트로 견줄 것 | `cmd_stage` 의 MAIN_07 블록·`precheck_1052`·`test_precheck_1052`(`MAIN_07` 값 {1052})·`m6_sparc_lkadopt.py` `texts_ok` 를 이 세션에서 읽음; `m6_sparc_g2p.manifest` 의 FORM 줄 | ✅ 채택 |
| 2 작업 폴더를 절대 경로로, 되돌린 나무의 스크립트를 상대 경로로 부름; 100 + 1 = 101 | `cmd_gates` 1049 블록의 꼴; `m3p1052/gates/gates.json` 100 개(python) | ✅ 채택 |
| 3 옛 SHA 를 고정한 곳: PROVENANCE 795·evidence md 3·x86 묶음 매니페스트; §1054 도구의 `added_sha`·`net_text` 와 그 시험은 고친 07 에서 실패; x86 관문은 옛 매니페스트와 같아야 함 | `stage_m68k.py:761-785`(07 로 다시 만들어 `m == n` 단언), `stage_sparc.py` 1020 블록 뒤 x86gate 는 되돌린 나무 안에서 돎; `l2_rebuild.py:264-278`; `m6_sparc_g2p.py` 의 `assert all(sha(ADDED[k]) == h …)` | ✅ — §1054 시험은 `pre1055` 나무에서 돌림. x86 의 옛 묶음 기록은 옛 글의 기록으로 둠(새 글의 x86 증거는 427a57eb) |
| 4 줄 번호 624–629, §1051 `-O3` 줄 2·3·6·7·10·11, 640·321; 락 셋은 비디버그 기호 차례·디버그 기호 내용도 다름 | python 으로 같은 번호를 얻음; `canon` 비교: 비디버그 차례 False·모임 True, 디버그 모임 False | ✅ — 1055.1 의 글을 고침 |
| 5 CBI 는 앞 규칙과 맞음; 장부 7/73·5,360 B; `verify1054` 11/16(커밋 전)·12/16(커밋 뒤) | `m4_sparc_pradopt.bss_judge`; `_bss.out` 결론 `reference-inferred`; `verify1054.py` 88·92·109·110·113 행 | ✅ |

### 1055.7 결과(2026-12-22)
- 07: `IONetwork.m`(88cbf154, §1054 p05 글과 바이트째 같음), PROVENANCE 한 행·MODIFICATIONS 새 행·`x86-IONetwork.md` 문단.
- 스테이지 `m3p1055-stage`: 968 파일·replaced 76·added 86·사전 검사 40/40, 매니페스트 afb19bfa. 관문 `08_build/artifacts/m3p1055/gates` 101 모두 참(gates.json 1cb62ec1; 2 분 14 초).
- 실행 `m3p1055-cc`(명령 파일 9b687f11): 640 명령 상태 0, 객체 321, 지문 앞 = 뒤 = §1018.
- 기록 `09_validation/reconstruction/m6-sparc-g2-adopt-1055-20261222.json`(aa74a7b9; 두 번 바이트째 같음) **받아들임**: 앞 313 객체·로그 그대로; 락 셋 `-O3` OBJECT_MATCH, 절은 `-O2` 때와 같음; `IOBufDevice`·`IONetwork`·`IONetbufQueue`·`devswAndVfssw` OBJECT_MATCH; `generalFuncsPrivate` CODE+BSS_INFERRED(`__bss` [0xf01330b4, 0xf01330c4), 아래 이웃은 `generalFuncs.o`); 정의 없는 이름 206 → 215·361 → 370; `__bss` 객체 39 → 40.
- 장부: **M6 ObjC 모듈 73 가운데 7(OBJECT_MATCH 6 + CBI 1), 남음 66**; 모듈 기록 없는 `devswAndVfssw.m` OBJECT_MATCH; M6 바이트 5,360. M4 871·M5 그대로.
- 회귀: §1052 비교를 `pre1055` 나무에서 다시 돌려 `stage_sparc.py` 해시만 다름; 시험 출력 37 개 모두 OK(`scratch/p1055/tests.sh`).
- 검증: `scratch/p1055/verify1055.py`(도구 없이) 19/19; 앞 검증기 `verify1054.py` 11/16(커밋 전, 예측대로).
- 제 잘못: (1) 1055.1 의 락 셋 기호 설명(§1055.6 의 4). (2) 07 문서 해시를 보는 앞 시험 둘(`test_m5_sparc_dfsadopt`·`test_m6_sparc_lkadopt`)을 처음에 지금 트리에서 돌려 실패함(출력은 `_t_*-livetree-wrongmethod.log`); 까닭을 확인하고 `pre1055` 나무에서 통과함. (3) 검증기 첫 판은 앞 624 줄에 `-O3` 가 없다고 잘못 가정해 18/19 였음(§1052 때부터 driverkit C 파일 등 20 줄이 `-O3`); 앞 줄이 §1052 와 같은지로 고침.
- 열린 것: COMMON 할당, 링크 때의 이름·절 차례, x86 전체 재빌드(`IONetwork.m` 이 바뀌어 §1020 때부터의 이 항목에 하나 더해짐).
- 다음 제안(사용자 결정): 남은 R1 묶음 `SCSIDiskThread.m` 4,388 B·`IOTokenRing.m` 3,416 B(다른 것에 기대지 않음), 또는 `EventIO`+`IOEventSource`+`KeyMap` 5,996 B·`IODisplay`+`EventDriver` 11,560 B(`ev_private.h` 를 거침).

## 1056. SPARC-M6-6 — D394: `IOTokenRing.m`·`SCSIDiskThread.m` 의 SPARC 탐침(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만)

### 1056.1 사실(python; `scratch/p1056/facts1056.py` → `_facts.out`)
- 대상(§1053 기록): `sparc-426` `Kernel/IOTokenRing.m`([0xf00cc28c, 0xf00ccfe4) 3,416 B, 항목 30 모두 확인됨, 이름 없는 첫 함수 하나; 모듈 클래스 2·범주 1·메서드 29), `sparc-431` `Kernel/SCSIDiskThread.m`([0xf00cf178, 0xf00d029c) 4,388 B, 항목 9 가운데 8 확인됨; 모듈 클래스 0·범주 1·메서드 7). 07 글 SHA `3f6f7595`·`c46e6228`, 덮어쓰기 없음, 둘 다 x86 등급 A, x86 명령 줄은 락과 같은 꼴(`-O3`).
- x86 실행 `s6l4-g2aa`·`s6l4-g5a` 의 `-M` 머리(145·146)를 `m3p1055-stage` 와 견주면 없는 것은 열다섯(`.m` 둘, 머리 13; 모두 07 파일과 x86 바이트가 같음), 바이트가 다른 것은 `machine/mach_param.h`·`machine/time_stamp.h`(SPARC 덮어쓰기)와 **`src/kernserv/queue.h`**(`SCSIDiskThread` 만).
- `kernserv/queue.h`: x86 `SCSIDiskThread` 는 `--public-sdk kernserv/queue.h` 로 SDK 글 그대로(`07_kernel/nextdev/`)를 읽어야 맞았고(계획 293·318), SPARC 스테이지에는 커널용 가지를 넣은 `nextdev_private` 글이 있음(`KERNEL_PRIVATE` 면 `kern/queue.h` 를 읽음).
- x86 객체에 `__bss` 는 없고 COMMON 은 16·13 이름(머리의 버퍼·tty·net 이름들).

### 1056.2 도구(새 `10_tools/reconstruction/m6_sparc_g3p.py` + 시험)
- `stage NN`: `m3p1055-stage`(매니페스트 afb19bfa 고정) 사본 + 열다섯 + `public_sdk/kernserv/queue.h`(= `07_kernel/nextdev/kernserv/queue.h`) → 984 파일. 스테이지의 `src/kernserv/queue.h` 는 그대로 둠.
- `cmd NN`: 셋(각 `-M`·컴파일, x86 줄에서 `-arch sparc` 와 출력 이름만 바꿈, 수준 `-O3`): `IOTokenRing`, `SCSIDiskThread` 공개 글(`pub`: 맨 앞 `-I` 로 `-I@R/src/public_sdk` 하나를 더해 x86 의 g5a 묶음과 같은 머리를 읽게 함), `SCSIDiskThread` 커널용 글(`prv`: 더하지 않음, 진단). 명령 6·EXPECT 3. 실행 `m6p1056-sparc-pNN`.
- `compare NN RECORD`: §1054 도구의 `judge`·`grade` 를 그 모듈의 따로 읽은 사본에 이 계획의 단위 표를 넣어 그대로 씀(앞 도구는 고치지 않음). `SCSIDiskThread` 는 범주만 있어 클래스 표지 검사는 하지 않음(종류 `objccat`). 모듈 이름·행 시작·원본 이름 한 번씩·재배치·COMMON 단서는 §1054 와 같음.

### 1056.3 예측
`IOTokenRing` 과 `SCSIDiskThread` `pub` 이 OBJECT_MATCH(COMMON 할당 확인 못 함). `prv` 는 `sdThreadDequeue` 쪽이 다를 것(x86 의 진단). 맞지 않으면 원본 명령어와 견줘 다음 반복의 근거로 씀; 글을 바꿀 때는 x86 객체가 그대로인지 함께 봄.

### 1056.4 검증
독립 검증 `scratch/p1056/verify1056.py` + 앞 검증기 `verify1055.py`(예측 BAD 둘: D393 마지막·git → 17/19).

### 1056.5 하지 않는 것
07 변경, SPARC 빌드 반영(다음 절; `queue.h` 를 빌드 스테이지에서 어떻게 줄지는 그때 정함), 다른 묶음, 링크·부팅, 푸시.

### 1056.6 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 1 `-I@R/src/public_sdk` 를 맨 앞에 두면 g5a 와 같은 머리; `scsireg.h:28` 이 `<kernserv/queue.h>`, `SCSIDiskPrivate.h:19` 가 `<kern/queue.h>`; 따옴표 꼴 없음 | g5a 스테이지와 `07_kernel/nextdev/kernserv/queue.h` SHA 449d846d 같음; 두 줄을 grep 으로 봄; x86 `-M`(`_log/02.out`)에 `src/kernserv/queue.h`·`src/kern/queue.h` 둘뿐 | ✅ |
| 2 SPARC 판이 빠진 머리는 보이지 않음; 배치가 `__BIG_ENDIAN__`·`__NATURAL_ALIGNMENT__` 에 달림; 정의 여부는 확인 안 함 | `scsireg.h:55·83·84`, `SCSIStructInlines.h:95-100`, `tokendefs.h:48` 을 grep 으로 봄 | ✅ — 정의 여부는 컴파일과 바이트가 가름(둘 다 없으면 구조체 칸이 없음) |
| 3 따로 읽은 사본으로 `judge` 재사용 가능; 두 SCSI 줄은 `u` 는 같고 `n`·`out` 이 달라야 함; `added_headers_used` 는 `queue.h` 를 거르므로 `deps` 로 볼 것 | `m6_sparc_g2p.py` 의 `judge`(로그 2n·2n+1, `out(nn, u)`, `HDR` 거름)를 이 세션에서 씀 | ✅ 채택 |
| 4 984·6·3, 두 행의 범위, `verify1055` 17/19 | 968+13+2+1=984(python 단언으로 다시 셈), §1053 기록의 두 행; `verify1055.py` 를 돌려 17/19(D393 마지막·git) | ✅ |

### 1056.7 첫 실행 `m6p1056-sparc-p01` 과 판정 보완(도구를 고치기 전 계획)
- 실행: 6 명령 상태 0, stderr 없음, 지문 앞 = 뒤 = §1018. 첫 판정(`scratch/p1056/c1.json`)은 셋 다 "not supported" 로, 1056.3 의 OBJECT_MATCH 예측이 틀림.
- `IOTokenRing`·`SCSIDiskThread` `pub`: 바이트 차이 0, 참조 다름 0, 절 자리·모듈·이름 검사 통과. 남은 사유는 L1 의 "literal without a joined HI22/LO10" 뿐(1 곳·9 곳). `prv` 는 `_sdThreadDequeue` 가 달라 길이부터 틀림(예측대로; 공개 글이 필요함).
- 그 열 곳(`scratch/p1056/flow1056.py` → `_flow.out`)은 모두 분기 지연 슬롯의 `sethi` 사본. 분기를 따라가면 그 레지스터를 읽는 LO10 이 있고, 재배치의 (절, 전체 값 V)가 HI22 와 같으며, 원본의 두 칸을 합친 주소의 내용이 객체 글자와 같음(열 곳 모두).
- §826 의 규칙 B 는 열 가운데 여섯을 풂. 넷(0x704·0x540·0x538·0x274)은 같은 V 의 LO10 을 L1 `join_low` 가 상위 비트만 같은 더 가까운 다른 HI22 와 짝지어 "두 재배치 모두 같은 V" 인 증인이 없음.
- **규칙 C(보완)**: 짝 없는 리터럴 HI22 x(절 T, 값 V, 원본 칸 h)는 다음이 모두 참이면 확인된 것으로 봄. (1) x 는 scattered 가 아님. (2) `__text` 에 같은 (T, V)의 LO10 이 하나 이상 있고 모두 scattered 가 아님. (3) 그 LO10 **모두**에 대해 `U = h<<10 | 원본 LO10 칸` 이 같은 한 주소. (4) `lit_check(T, V, U)` 가 `equal`. x 의 원본 칸 자체로 U 를 만들므로 h 가 틀리면 (4)가 걸림.
- 도구: `m6_sparc_g3p.py` 에 `resolve` 를 더함(앞 도구 불변). `judge` 의 사유가 L1 `__text` 의 미확인 둘과 `MATCH_UNVERIFIED` 함수뿐이고, 그 함수들의 미확인이 모두 위 사유이며 함수의 다른 절 상태가 모두 `ok`·`literal` 이고, 짝 없는 것의 수가 L1 의 미확인 수와 같고 LO10 은 없고, 하나하나가 규칙 B 또는 C 로 풀릴 때만 상태를 **`L1_RESOLVED_MATCH`**(D189 대로 OBJECT_MATCH 와 따로 셈)로 함. `__bss` 가 있거나 다른 사유가 하나라도 있으면 풀지 않음. 처음 판정과 사유는 기록에 그대로 남김. 시험: 칸을 하나 바꾸면(h+1) 규칙 C 가 거부, V 가 다른 LO10 만 있으면 거부, scattered 거부, 다른 사유가 있으면 풀지 않음.
- 독립 검증기는 규칙이 아니라 **분기를 따라간 흐름**으로 열 곳을 다시 봄.

### 1056.8 codex 검토(1056.7)의 판정과 고친 규칙
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 규칙 C 는 일반으로는 건전하지 않음: 증인 LO10 이 x 의 결과를 실제로 읽는 명령이라는 조건이 없어, 다른 곳의 같은 V LO10 으로 통과할 수 있음 | 1056.7 의 (2)가 "`__text` 에 같은 (T, V)의 LO10" 이라고만 적음; `l1_sparc.py` `join_low` 는 상위 비트·레지스터·가장 가까운 앞만 봄(이 세션에서 읽음) | ✅ — **규칙 C 를 버림**. 1056.7 의 "h 가 틀리면 (4)가 걸림" 도 틀린 말(내 잘못) |
| 열 곳은 모두 실제 소비자까지 맞음(U 일곱 값) | `flow1056.py` 의 출력과 같음 | ✅ |
| 승격 조건은 거르기 전의 L1 사유 그대로, 모든 함수의 `data_sections`·`refs_unverified`, 빈 `__bss` 를 볼 것; `queue.h` 검사 뒤에 | `m6_sparc_g2p.py` 의 `grade` 는 L1 사유 일부를 거름; `l1_sparc.py` 의 `placement-only` 줄을 봄 | ✅ 채택 |

- **규칙 F(흐름)**: 짝 없는 리터럴 HI22 x(절 T, 값 V, 레지스터 rd, 원본 칸 h; scattered 아님)는 분기(`Bicc`)의 지연 슬롯에 있어야 하고, 거기서 갈 수 있는 모든 갈래를 따라가 rd 가 다시 쓰일 때까지 **rd 를 읽는 모든 명령**이 (T, V)를 가진 scattered 아닌 LO10 이어야 함. 그런 소비자가 하나 이상 있고, 소비자마다 `h<<10 | 원본 LO10 칸` 이 같은 한 주소 U 이고 `lit_check` 가 `equal`. 해독하지 못한 명령, 소비자를 만나기 전의 `call`, 걸음 한도는 거부. 남는 한계: 같은 내용이 두 주소에 있으면 구별하지 못함(L1 의 모든 리터럴 검사와 같음).
- 규칙 B 에도 같은 이론상 약점이 있으므로 여기서는 쓰지 않고 열 곳 모두 규칙 F 로 봄. §826 의 `audio_mix`(D189)도 규칙 F 로 한 번 더 봄(진단, 앞 기록 불변).

### 1056.9 결과(2026-12-22; 07 불변, 실기는 컴파일만)
- 실행 `m6p1056-sparc-p01`(스테이지 984 파일, 명령 6, 객체 3), 기록 `09_validation/reconstruction/m6-sparc-g3-1056-20261222.json`(dc6f7224; 두 번 바이트째 같음; 첫 판정과 사유, 규칙 F 의 소비자·U 를 함께 적음).
- **`IOTokenRing`·`SCSIDiskThread`(공개 `kernserv/queue.h`) 둘 다 `L1_RESOLVED_MATCH`**(07 글 그대로, `-O3`; COMMON 할당 확인 못 함). 코드·데이터 바이트 차이 0, 참조 다름 0; L1 이 못 이은 열 곳은 규칙 F 로 확인(모두 소비자 하나씩).
- `SCSIDiskThread` 커널용 `queue.h`: 지원되지 않음(`_sdThreadDequeue` 부터 다름). SPARC 원본도 x86 처럼 이 파일은 공개 SDK 글로 컴파일되었음을 뒷받침함.
- 진단: §826 의 `audio_mix` 다섯 곳도 규칙 F 를 통과(D189 의 분류 그대로).
- 제 잘못: (1) OBJECT_MATCH 예측(1056.3)이 L1 의 한계를 넣지 않아 틀림. (2) 규칙 C(1056.7)는 건전하지 않아 버림(codex 반례).
- 규칙 F 의 한계: 같은 내용의 두 주소를 구별하지 못함; 소비자를 지난 뒤의 `call` 에서 갈래를 끝냄(그 뒤 레지스터의 쓰임은 보지 않음).
- 검증: `scratch/p1056/verify1056.py`(프로젝트 도구 없이; 리터럴은 두 객체의 모든 HI22·LO10 을 (절, V)로 묶어 원본 칸이 한 주소로 모이고 내용이 같은지로 봄 — 1056.7 의 "흐름으로" 보다 넓은 검사; 흐름은 `flow1056.py`).
- 다음 제안(사용자 결정) §1057: 둘을 SPARC 빌드에 반영(`public_sdk/kernserv/queue.h` 를 빌드 스테이지에 두고 `SCSIDiskThread` 줄에만 `-I` 를 더함; 07 글은 그대로), 장부에는 `L1_RESOLVED_MATCH` 로 따로 셈.

## 1057. SPARC-M6-7 — D395: §1056 의 `IOTokenRing.m`·`SCSIDiskThread.m` 을 `-O3` 로 SPARC 빌드에 반영(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만)

### 1057.1 사실(python; `scratch/p1057/facts1057.py` → `_facts.out`)
- `m3p1055-cc`(명령 파일 9b687f11, 640 줄·객체 321)에 §1056 p01 의 두 객체를 더하면: 두 번 정의 없음; 둘이 정의하는 밖 이름 다섯(`.objc_class_name_IOTokenRing`·`.objc_class_name_DriverCmdtr`, 범주 표지 둘, `_sdIoThread`)은 앞과 겹치지 않음; 정의 없는 이름 215 → 221·370 → 376(풀린 것 없음, 새 여섯 `.objc_class_name_SCSIDisk`·`_IOSCSIOpcodeStrings`·`_IOSCSISenseStrings`·`_IOScStatusStrings`·`_volCheckEjecting`·`_volCheckRequest`); COMMON 16 이름은 크기가 모두 같고 새 이름 없음; `__bss` 객체 40 그대로.
- 열여섯 파일(§1056 의 `ADDED`)은 `m3p1055-stage` 에 없는 경로이고 모두 07 에 있음. 07 은 §1055 뒤로 바뀌지 않았고 이 절에서도 바꾸지 않음.
- `test_precheck_1055` 와 `m6_sparc_g2adopt.py` 의 `texts_ok` 는 `ADD_07` 이 열 개뿐임을 고정함.

### 1057.2 도구
1. `stage_sparc.py --plan 1057`: `ADD_07` 은 그대로 두고 새 표 `ADD_1057`(열여섯: `.m` 둘, 머리 13, `public_sdk/kernserv/queue.h` ← `07_kernel/nextdev/kernserv/queue.h`)를 더함. 스테이지의 `src/kernserv/queue.h`(커널용 글)는 그대로. `PS1057` 해시, `STAGE_1055` 고정(afb19bfa), `precheck_1057`(스테이지 = `m3p1055-stage` + 열여섯; 파일마다 넷 → 64 항목), 관문 `sparc1055`(07 이 같으므로 이 트리에서 `--plan 1055` 스테이지 = `m3p1055-stage`; `pre1055` 나무로 가기 전). 관문 102. 파일 984, replaced 76, added 102. 시험 `test_precheck_1057`.
2. 반영 도구 `m6_sparc_g3adopt.py`(+시험): 실행 `m3p1057-cc` = `m3p1055-cc` 의 640 줄(접두 `V1055__` → `V1057__`) + `m6p1056-sparc-p01.cmd` 의 앞 네 줄(출력 `V1057__L2_224__IOTokenRing.o`·`V1057__L2_240__SCSIDiskThread.o`; 뒤 둘에 `-I@R/src/public_sdk`). 명령 644·EXPECT 323.
   받아들임 조건: 고정 입력·지문·무결성·명령 목록; 스테이지 = §1056 p01 스테이지와 파일째 같음; 관문 102 모두 참; 앞 313 객체와 로그가 `m3p1055-cc` 와 바이트째 같고, ObjC 등 여덟은 실행 폴더 이름만 바꾸면 같음(`canon`, `-M` 포함); 둘은 §1056 `IOTokenRing`·`SCSIDiskThread_pub` 객체와 같고(`canon`, 기록의 해시) 이 실행에서 다시 판정해 `L1_RESOLVED_MATCH`(규칙 F 의 1·9 곳 모두 참, 첫 판정 보존), `-M` 의 `queue.h` 는 `SCSIDiskThread` 만 공개 글이고 나머지 줄 어디에도 `public_sdk` 가 없음; 이름 셈 위와 같음; `__bss` 객체 40 그대로.
   장부: M4·M5 그대로. **M6 ObjC 모듈 73 가운데 7 → 9(OBJECT_MATCH 6 + CBI 1 + L1_RESOLVED_MATCH 2, 따로 셈), 남음 64**. M6 바이트 5,360 + 7,804 = 13,164(python 단언).
3. 실행(§1056 스크립트 꼴), 기록 `09_validation/reconstruction/m6-sparc-g3-adopt-1057-20261222.json`(두 번 바이트째 같음).

### 1057.3 회귀와 검증
관문 102; §1055 반영 비교를 이 트리에서 다시 돌려 기록(aa74a7b9)과 `stage_sparc.py` 해시 밖이 같음; `scratch/p1055/tests.sh` 의 37 + 새 시험 셋(`test_precheck_1057`, `test_m6_sparc_g3adopt`, `test_m6_sparc_g3p`), 되돌린 나무는 새로 만듦. 독립 검증 `verify1057.py` + 앞 검증기 `verify1056.py`(예측 BAD 둘: D394 마지막·git → 14/16).

### 1057.4 하지 않는 것
07 변경, 다른 묶음, 링크·부팅, 푸시, 앞 기록·앞 도구의 변경(`stage_sparc.py`·`test_stage_sparc.py` 에 더하기는 함).

### 1057.5 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 1 `ADD_1057` 을 따로 두고 복사 고리·고르기 두 줄·관문·PLAN 목록만 고치면 앞 시험·도구가 그대로 돎; `public_sdk/` 경로를 막는 곳 없음 | `cmd_stage` 의 `ADD_07` 고리와 `test_precheck_1055`(`{v[1]} == {1055}`)·`m6_sparc_g2adopt.py` `texts_ok` 를 이 세션에서 읽음; `src/` 단언은 `MAIN_07` 고리에만 있음 | ✅ |
| 2 1055 스테이지는 `pre1055_tree.make` 와 `chdir` 앞에서, 작업 폴더는 절대 경로; 관문 101 + 1 = 102 | `cmd_gates` 의 1055·1052 블록을 읽음; 실제 수는 실행 뒤 도구가 단언 | ✅ |
| 3 로그 번호는 `%02d` 라 640–643 도 읽힘; `man` 은 스테이지 경로로 된 사전; `queue.h` 는 `deps` 로 | `m6_sparc_g2p.py` `judge` 의 로그 줄·`deps` 를 읽음 | ✅ |
| 4 수는 모두 맞음; 13,164 에는 모듈이 아닌 `devswAndVfssw.m` 1,548 이 들어 있음; 기호 이름은 `.objc_class_name_DriverCmdtr` | `_facts.out`; §1055.7 의 5,360 도 같은 셈법 | ✅ — 1057.1 의 이름을 고침 |
| 5 §1055 비교는 `stage_sparc.py` 해시만 달라질 것 | 실행으로 확인할 것(회귀 항목) | ⏭️ 결과 절에 적음 |

### 1057.6 결과(2026-12-22; 07 불변)
- 스테이지 `m3p1057-stage`: 984 파일·replaced 76·added 102·사전 검사 64/64, 매니페스트 3c27e288. 관문 `08_build/artifacts/m3p1057/gates` 102 모두 참(gates.json 8b38f21b).
- 실행 `m3p1057-cc`(명령 파일 1a037af8): 644 명령 상태 0, 객체 323, 지문 앞 = 뒤 = §1018.
- 기록 `09_validation/reconstruction/m6-sparc-g3-adopt-1057-20261222.json`(bbd1920a; 두 번 바이트째 같음) **받아들임**: 앞 313 객체·로그 그대로, 여덟은 실행 폴더 이름만 다름; `IOTokenRing`·`SCSIDiskThread` 는 §1056 객체와 같고 이 실행에서 다시 판정해도 `L1_RESOLVED_MATCH`(규칙 F 1·9 곳); 정의 없는 이름 215 → 221·370 → 376; `__bss` 객체 40 그대로.
- 장부: **M6 ObjC 모듈 73 가운데 9(OBJECT_MATCH 6 + CBI 1 + L1_RESOLVED_MATCH 2), 남음 64**; M6 바이트 13,164(모듈 기록 없는 `devswAndVfssw.m` 포함). M4 871·M5 그대로.
- 회귀: §1055 비교를 다시 돌려 `stage_sparc.py` 해시만 다름; 시험 출력 40 개 모두 OK(`scratch/p1057/tests.sh`).
- 검증: `scratch/p1057/verify1057.py`(도구 없이) 22/22, 앞 검증기 `verify1056.py` 14/16(커밋 전, 예측대로).
- 제 잘못: 첫 실행에서 `ST=` 를 빠뜨려 시작 전에 멈춤(§1054 와 같은 실수; 실행 번호는 쓰이지 않음).
- 열린 것: COMMON 할당, 링크 때의 이름·절 차례, x86 전체 재빌드(§1020·§1055 의 항목).
- 다음 제안(사용자 결정) §1058: `EventIO`+`IOEventSource`+`KeyMap` 5,996 B 의 `-O3` 탐침(`ev_private.h` 를 거침), 그 뒤 `IODisplay`+`EventDriver` 11,560 B.
