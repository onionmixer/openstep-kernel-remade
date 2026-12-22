# 커널 소스 복원 작업계획 — 보관 §1068–1076

`02_plan/RECONSTRUCTION_PLAN.md` 의 §1068–1076(SPARC M6 의 끝과 그 뒤: 마지막 다섯 모듈의 탐침(§1068, D397), 상대 경로 모듈 셋의 반영(§1069, D398), `sparcfb` 의 탐침과 C 단위 셋의 반영(§1070·§1071, D399·D400), 절대 경로 ObjC 모듈 23 의 탐침과 반영으로 M6 73/73(§1072·§1073, D401·D402), 남은 것의 전체 조사와 `parsenum` 고지(§1074, D403), 자료 파일 다섯의 탐침(§1075, D404), `__IOCopyMemory`·`_objc_msgSend` 묶음의 탐침(§1076, D405))를 절 번호·내용 그대로 옮긴 보관본입니다(2026-12-22, D026 방식, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 본문은 `---` 아래부터입니다.

---

## 1068. SPARC-M6-18 — D397: 탐침 전인 다섯 모듈(`km`·`kmDevice`·`TYPE5Keyboard`·`SUNMouse`·`SPARCFrameBufferDisplay`)의 SPARC 탐침(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만)

### 1068.1 사실(원본 바이트; `scratch/p1068/*.dis`, `objc-*.txt`)
- 범위: `km` 0xf00bb6fc 3,008 B, `kmDevice` 0xf00bc2bc 5,572 B, `TYPE5Keyboard` 0xf00c0bdc 5,132 B, `SUNMouse` 0xf00c1fe8 3,656 B, `SPARCFrameBufferDisplay` 0xf00e6a34 14,248 B. 행 461 의 `_sparcfb…` C 함수 7,096 B(0xf00e4e7c)가 마지막 모듈과 한 파일인지는 자료로 정함.
- `km`·`kmDevice`: 07 의 i386 글(APSL + NeXT 고지)과 짜임이 같음. `km` 의 차이: `cons_tp` 를 씀, 콘솔 장치 2 번에서 `kbdopen`, 창 크기를 0xfeffe016·50·51 의 바이트에서 얻음, `KMIOCRESTORE` 가 콘솔을 글자 모드로 다시 엶, `KMIOCDRAWRECT` 의 복사가 여기 있음, `kmoutput` 이 2,048 B 정적 버퍼를 `spl1` 에서 채움, `kmgetc` 가 `prom_getchar` 를 씀. `kmDevice` 의 차이: `FBAllocateConsole`·`sparcfb…` 사용, `prettyp` 콘솔, 키 코드 0x4c·0x63·0x6e·0x78·0x7a, `TYPE5Keyboard0`, `boot(1, 0x90000)` 은 같음.
- `TYPE5Keyboard`·`SUNMouse`: ObjC 부분은 Darwin 의 `PCKeyboard`·`PCMouse` 계열, C 부분(`kbd…`·`ms…`)은 어느 참조 나무에도 없음 → 바이트에서 씀(D024). 지역 함수 이름은 원본에 없으므로 잠정.
- `SPARCFrameBufferDisplay`: 클래스 이름 `IOFrameBufferDisplay`. 07 의 `IOFrameBufferDisplay.m` 과 짜임이 같고 메서드 수가 적음.

### 1068.2 방법
- 차례: `km`+`kmDevice` → `TYPE5Keyboard`+`SUNMouse` → `SPARCFrameBufferDisplay`. 글은 `scratch/p1068/texts/pNN/`, 바탕 스테이지 `m6p1067-p02-stage`. 앞 넷은 `-O2` 와 끝줄 방식, 마지막은 상대 경로·`-O3`.
- 풀리지 않는 단위는 다른 함수와 함께 결과(바이트 차이)를 그대로 적고 "not supported" 로 둠.
- SunOS·Linux 글은 보지 않음(D237, D055). 검증 `verify1068.py` + `verify1067.py`.

### 1068.3 codex 교차검토(컴파일 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| `kmopen` 의 `EBUSY` 는 상태 비트 0x84 와 uid 로 정함 | `scratch/p1068/km.dis` 의 `kmopen` 을 직접 읽음; 글의 조건과 같음 | ✅(글과 같음) |
| `kmPutc` 의 고리는 버퍼 첫 주소 0xf0131848 에서 시작; `ndqb` 의 인자와 -1 판정; 낮은 수위에서 깨움 | 같은 역어셈블; 컴파일한 워드가 원본과 같음 | ✅(글과 같음) |
| `drawRect:` 가 값을 `self->0x284` 에 넣음 | 0xf00bc994 의 `sethi` 가 `%i0` 을 덮으므로 주소는 전역 `_first_prettyboot` 0xf011fe84 | ❌ |

### 1068.4 결과(2026-12-22; 07 불변)
- p17 에서 다섯 모두 지지됨. 기록 `09_validation/reconstruction/m6-sparc-g13-1068-20261222.json`(699d2a81):
  - `km` 3,008 B(bss 2,052 B 미확인), `kmDevice` 5,572 B(규칙 F 8 곳; bss 44 B 미확인), `TYPE5Keyboard` 5,132 B(bss 128 B 미확인), `SUNMouse` 3,656 B(bss 36 B 미확인), `SPARCFrameBufferDisplay` 14,248 B OBJECT_MATCH(`-O3`).
- `SPARCFrameBufferDisplay` 의 07 i386 글과 다른 점: 16 비트 커서 없음(12·15 비트는 하는 일 없음); 8 비트 커서의 변수는 `int` 이고 높이를 분기 전에 구하며 색 변환 표 둘을 RGB 분기 안에서 읽음; 화면 모드 메서드 없음; `validMode:` 가 `ColorSpace:` 를 8·256·888·0 으로 바꿈; `IODisplayDoBlit` 은 `IO_R_RESOURCE`, `SPARCFBConfigure` 는 성공만 돌려줌.
- `TYPE5Keyboard` 의 `detachMouse` 는 `mouseObject` 를 보고 돌아가는 형태(Darwin `PS2Keyboard.m` 과 같음)라야 프레임이 0x70. 빈 본문은 0x68.
- 바이트로 정해지지 않아 잠정인 것: C 부분의 지역 함수·필드 이름, 쓰지 않는 지역 변수(창 크기 구조)의 모양, 공개 SDK `IOFrameBufferDisplay.h` 를 그대로 쓴 것(그 때문에 메서드 일곱이 없다는 경고가 나며 명세에 줄 그대로 적음).
- 반영 때 고칠 것: `kmDevice.m` 의 머리말이 i386 원본의 모듈 이름과 주소를 적고 있음(SPARC 것으로 바꿈).
- **행 461 의 C 함수 7,096 B(`_sparcfbConfigDisplay` … `_Sparc_Framebuffer_Map`)는 다섯 모듈에 들지 않음**: 모듈은 이 함수들 없이 혼자서 원본과 일치함. 한 파일이었는지는 바이트로 정해지지 않으며 탐침 전임.
- 도구: `open_rows`(시작이 범위로만 알려진 안쪽 행을 파일이 통째로 덮을 때 그 행의 이름을 적음). 시험 19. 앞의 열 명세를 다시 판정해 상태가 같음.
- **M6 의 남은 모듈 26 모두 탐침이 지지됨**(반영 전). 절대 경로 모듈의 반영에는 실기의 SPARC 접두 링크(사용자 일)가 필요함.

### 1068.5 검증
- `scratch/p1068/verify1068.py` 32/32(첫 실행 31/32 는 0xf00ea1dc 에 기호가 있다고 본 검사의 잘못; 그 구간에는 기호가 없고 다음 함수가 바로 시작함). 앞 검증기 `verify1067.py` 19/22: 바뀐 도구의 해시, 마지막 결정 행, git 상태.

## 1069. SPARC-M6-19 — D398: 상대 경로 모듈 셋(`IOSPARCDirectDevice`·`IOSPARCDeviceDescription`·`SPARCFrameBufferDisplay`)을 SPARC 빌드에 반영(코딩 전 계획, 2026-12-22; 실기는 컴파일만)

### 1069.1 사실(python; `scratch/p1069/facts1069.py` → `_facts.out`)
- 탐침 상태: 셋 다 OBJECT_MATCH(§1064 p01, §1068 p17), `__bss` 없음. 모듈 이름이 상대 경로라 실기의 SPARC 접두 링크가 필요 없음.
- 스테이지에 새로 필요한 것은 다섯: 글 셋과, 이미 07 에 있는 `nextdev/driverkit/IOFrameBufferDisplay.h`·`nextdev_private/driverkit/IOFrameBufferShared.h`(뒤의 것은 git 밖). `m3p1062-stage` 1107 + 5 = 1112.
- §1064 의 두 모듈은 탐침 스테이지에서 고친 `machdep/sparc/pmap.h` 를 읽었고 `m3p1062-stage` 는 07 의 것을 가짐 → 새 바탕에서 셋을 다시 탐침해야 함.
- `m3p1062-cc` 의 객체 367 에 셋을 더해도 두 번 정의 없음, 겹치는 정의 없음, COMMON 크기 충돌과 새 COMMON 없음; 정의 없는 이름 172·327 그대로; `__bss` 객체 47 그대로.
- 참조와의 비슷함(주석을 뺀 낱말): `IOSPARCDirectDevice` 0.604(Darwin 0.1 `ppc/IOPPCDirectDevice.m`), `IOSPARCDeviceDescription` 0.357 이하(작은 글), `SPARCFrameBufferDisplay` 0.648(`Kernel/IOFrameBufferDisplay.m`). 첫째와 셋째의 머리말은 D030 대로 "nearly the same as Darwin 0.1 …" 를 이미 적고 있음.

### 1069.2 07 의 변경
1. 새 파일 셋 `07_kernel/src/driverkit/libDriver/sparc/{IOSPARCDirectDevice,IOSPARCDeviceDescription,SPARCFrameBufferDisplay}.m` = 탐침 글과 바이트째 같게(`i386/`·`pci/` 와 같은 자리). 기존 소스는 고치지 않으므로 x86·m68k 객체에 영향 없음.
2. PROVENANCE·MODIFICATIONS 에 행 셋씩.

### 1069.3 도구
1. 탐침 `1069-p01`: 바탕 `m3p1062-stage`, 글 다섯의 원천은 07, 단위 셋(명령 줄·경고는 앞 명세 그대로) → 기록 `m6-sparc-g3-1069-20261222.json`.
2. `stage_sparc.py --plan 1069`: 표 `stage_sparc_add/1069.json`(5 행), 고정 매니페스트 `m3p1062-stage`, `precheck_1069`(5×4 = 20 항목), 관문 `sparc1062`(되돌린 나무에서 `--plan 1062` 스테이지) → 104.
3. `pre1069_tree.py` + `pre1069.json`: 문서 둘을 앞 바이트로 되돌리고 새 글 셋을 뺌. 그 나무 안에서 `pre1062_tree.py` 가 돌아감.
4. `m6_sparc_adopt.py`: 검사 `bss_set_ok` 의 `set(was) < set(now)` 를 `<=` 로(이번에는 `__bss` 가 새로 생기지 않음; 개수의 검사는 그대로라 느슨해지지 않음). 설정 `m6_sparc_specs/1069-adopt.json`(`bss_known` 에 §1062 기록). 실행 `m3p1069-cc` = 앞의 732 줄 + 6 줄, 객체 370.
5. 받아들임 조건은 §1062.4 와 같음. 예측: 앞 367 객체는 그대로(실행 폴더 이름이 든 것만 `canon`), 셋 다 OBJECT_MATCH, M6 ObjC 모듈 47 → 50/73, 남음 23, 바이트 +14,336.

### 1069.4 회귀와 검증
관문 104; §1062 반영 비교를 고친 도구로 되돌린 나무에서 다시 돌려 도구 해시 밖이 같음; 시험은 §1062 의 묶음 + 새 것. 검증 `scratch/p1069/verify1069.py` + `verify1068.py`. 푸시·링크·부팅 없음.

### 1069.5 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| `<=` 로 바꿔도 이름이 빠지거나 바뀌면 걸리고 두 개수는 그대로 고정됨 | `cmd_compare` 의 `bss_set_ok` 를 읽음; `now` 가 `was` 를 품고 개수가 `expect` 와 같아야 함 | ✅ |
| `known_bss` 의 47 은 개수만 견주므로 이름은 확인되지 않음 | 직접 셈: 47 곳, 이름 47 이 앞 실행의 `__bss` 객체와 하나씩 맞고 서로 겹치지 않음 → 조건에 이름 집합이 같은지를 더함 | ✅ 채택 |
| 되돌린 나무에서 살아 있는 `07_kernel` 을 읽는 길은 보이지 않으나 완전한 격리는 확인 못 함 | 관문 `sparc1062` 가 나무에서 만든 스테이지의 매니페스트가 고정 매니페스트와 같음; `verify1069.py` 가 나무에 새 글 셋이 없고 두 문서가 커밋 7daef5ba2 와 같음을 봄 | ✅ |
| 글 자리의 겹침은 새 단위끼리만 봄; `canon` 의 셈은 앞 객체가 모두 바이트째 같으면 뜻이 없음; 등급은 예측이지 조건이 아님 | 코드에서 확인. 새 자리와 앞에서 받아들인 M6 단위의 자리를 `verify1069.py` 가 견줌; 바이트째 다른 12 는 `canon` 으로 견주어짐; 등급 셋도 검증기가 확인 | ✅ 채택 |

### 1069.6 결과(2026-12-22)
- 탐침 `1069-p01`(기록 `09_validation/reconstruction/m6-sparc-g3-1069-20261222.json`, 3ce87ada): 07 의 글과 `m3p1062-stage` 바탕에서 셋 다 OBJECT_MATCH.
- 07: 새 파일 셋, PROVENANCE·MODIFICATIONS 행 셋씩. 기존 소스는 고치지 않음.
- 스테이지 `m3p1069-stage` 1112 파일·사전 검사 20/20·매니페스트 7a2913ee; 관문 104 모두 참. 실행 `m3p1069-cc`: 738 명령 상태 0, 객체 370, 지문 앞 = 뒤 = §1018.
- 기록 `09_validation/reconstruction/m6-sparc-g3-adopt-1069-20261222.json`(fb48e93e; 두 번 바이트째 같음) **받아들임**: 앞 367 객체는 355 가 바이트째, 12 가 실행 폴더 이름 밖에서 같음; 셋 다 OBJECT_MATCH; 정의 없는 이름 172·327 그대로.
- 장부: **M6 ObjC 모듈 73 가운데 50(OBJECT_MATCH 27, L1_RESOLVED_MATCH 15, CBI 2, L1_RESOLVED+BSS_INFERRED 6), 남음 23**; M6 바이트 151,648 + 14,336 = 165,984. M4·M5 그대로.
- 남은 23 모듈은 모두 절대 경로 이름이라 실기의 SPARC 접두 링크(사용자 일) 뒤에 반영함. 모듈 기록 없는 `driverServerServer`·`objc_support` 는 링크 없이 가능하나 이번 범위(D398)에 넣지 않음.
- 회귀: §1062 비교를 되돌린 나무에서 다시 돌려 도구 셋(`stage_sparc.py`·`m6_sparc_set.py`·`m6_sparc_adopt.py`)의 해시만 다름; 시험 출력 44 개 OK.
- 검증: `scratch/p1069/verify1069.py`(도구 없이) 28/28. 앞 검증기 `verify1068.py` 29/32: 07 의 새 글, 마지막 결정 행, git 상태.
- 열린 것: COMMON 할당, 링크 때의 이름·절 차례.

## 1070. SPARC-M6-20 — D399: 행 461 의 `sparcfb` C 함수 탐침

### 1070.1 원본에서 읽은 사실
- 행 `sparc-461` = [0xf00e4e7c, 0xf00e6a34) 7,096 B, 전역 함수 16 개(`_sparcfbConfigDisplay` … `_Sparc_Framebuffer_Map`), 앞뒤 행은 상대 경로 모듈 `sparc/IOSPARCDeviceDescription.m` 과 `sparc/SPARCFrameBufferDisplay.m`. 16 이름은 모두 바깥 이름이고 ObjC 기록이 없음 → 한 C 파일로 봄(파일 이름은 모름; `src/driverkit/libDriver/sparc/sparcfb.c` 는 임시 이름).
- `__data` [0xf012ef64, 0xf012ef7c) 여섯 낱말: `_sparcfbs`(0)와 이름 없는 다섯(0xf012ef68 쓰는 목록, ef6c 빈 목록, ef70 번호, ef74 빈 목록의 수, ef78 = 0xc04 정적 버퍼의 크기). `__bss` 0xf01330e4: 정적 버퍼(코딩 전에는 머리 0x1c + 0xc04 로 보았으나 틀림; 1070.4 에서 0xc04 로 고침). COMMON `_fakeshmem` 0x448 = 8 + 16 × 68. `__const` [0xf00fa060, 0xf00fa084): 색 표 넷(int 2, char 2, int 4, char 4). 문자열 0xf00fca90 부터 아홉 가지.
- 화면 구조체(68 B): +0 종류(1 cg6, 2 cg14, 3 tcx), +4, +8, +0xc 장치 레지스터, +0x14 8 비트 화면, +0x18 32 비트 화면, +0x1c 폭 × 높이, +0x20 폭, +0x24 높이, +0x30 깊이, +0x34 화소 바이트, +0x38 줄 바이트, +0x40 함수. 방금 쓴 상수를 다시 읽으므로(0xf00e5144 → 0xf00e514c) `volatile`.
- 원본의 잘못으로 보이는 곳은 그대로 둠: `len = prom_getproplen(…) > 0`(0/1 을 8 과 견줌), `if (id = s->id)`(번호를 견주지 않음), `kmem_free` 에 크기를 주지 않음, `_cg6ConfigDisplay` 가 값을 넣지 않은 지역 변수를 레지스터 칸에 씀, `sparcfbClearDisplay` 가 색을 24 비트만 밀어 합침.
- 참고 나무에는 같은 이름의 글이 없음(`01_resources` 의 .c/.h/.m 에 `sparcfb`·`cgfourteen`·`cgsix` 0 곳) → 바이트로만 쓴 프로젝트 글(D024/D237).

### 1070.2 방법
1. 탐침 글은 `scratch/p1070/texts/` 에만 두고 07 은 바꾸지 않음. 바탕 스테이지는 `m3p1069-stage`. 명령은 libDriver 의 C 파일(`EventServer`) x86 줄에서 `-arch sparc`(-O3)로 바꾼 것.
2. 도구 `m6_sparc_set.py` 의 `like` 는 `.m` 만 받으므로 `.c` 도 받게 넓힘(정규식 한 곳). 앞 사양 전체의 명령 줄이 앞과 같은지 견주어 회귀를 봄.
3. 판정: 글·데이터·상수·참조가 원본과 같아야 지지. `__bss` 와 COMMON 의 자리는 확인하지 않음으로 적음. 이름 없는 데이터·지역 이름은 임시 이름.
4. 경고가 나면 사양에 그대로 적음. 새 검증기 `scratch/p1070/verify1070.py` 와 앞 검증기 `verify1069.py` 를 돌리고 로컬 커밋.

### 1070.3 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 저장 기록의 자리(+0 번호 … +0x18 크기, +0x1c 자료)와 이름 없는 다섯 낱말의 구실이 맞음 | 역어셈블 0xf00e5dcc–0xf00e5f00·0xf00e61d4–0xf00e6250 을 읽음; 그 배치로 쓴 글이 바이트째 같음 | ✅ |
| `_sparcfbRestoreRect` 는 둘째 인자를 쓰지 않고 번호가 0 이 아닌 첫 기록에서 멈춤 | `raw.py` 로 0xf00e6064–0xf00e609c 의 레지스터를 봄(0xf00e6078 = `cmp %o0,0`) | ✅ |
| `kmem_free` 는 셋째 인자를 쓰는 함수인데 부르는 쪽은 넣지 않음(`%o2` 는 남은 값) | 0xf0083890 = `add %i1,%i2`, 0xf00e6200–0xf00e6230 에 `%o2` 를 인자로 넣는 명령 없음 | ✅ |
| `_cg6ConfigDisplay` 의 0xf00e550c 가 쓰는 `%l1` 에 앞서 값을 넣는 명령이 없음 | 그 함수의 명령에서 목적지가 `%l1` 인 것을 셈: 0 | ✅ |
| 점프 표: 0·1 은 그리기, 7·11·23 은 0xf00e5d6c, 나머지는 0xf00e5d70 | 표의 24 낱말을 읽음 | ✅ |
| 정규식을 넓혀도 사양 43 개의 줄이 같음 | 두 도구를 나란히 불러 견줌: 43 개 같고 실제 실행 명령 파일과도 같음 | ✅ |
| `1061-p01.json` 은 `load()` 의 확인에서 멈춤 | 내 비교는 `load()` 를 거치지 않아 걸리지 않음. 이번 일과 무관해 더 보지 않음 | ⏭️ |

### 1070.4 결과(2026-12-22)
- **탐침 `1070-p06`: `text+data supported (rule F), bss unverified`.** 글 7,096 B, `__data` 24 B, `__const` 36 B, 문자열 127 B, 바깥 참조가 모두 원본과 같음. 규칙 F 는 `_sparcfbConfigDisplay` 의 글자 상수 셋. 기록 `09_validation/reconstruction/m6-sparc-g1-1070-20261222.json`(5cbfbe5f; 두 번 바이트째 같음), 글 `scratch/p1070/texts/p06/src/driverkit/libDriver/sparc/sparcfb.c`(8541f71d).
- 판정기가 p05 를 물리침: 정적 버퍼를 3,104 B 로 잡아 원본 `__bss` 의 끝을 넘음. 앞(`audio_kern_server`, 0xf01330e4 에서 끝)과 뒤(`objc_runtime`, 0xf0133ce8 에서 시작)의 자리로 0xc04 B 가 정해짐. 원본은 기록의 머리 28 B 를 셈하지 않음.
- 길(실행 p01–p06, 진단 va–ve, 덤프 da): `getproperty` 는 -1 을 가진 `switch`; cg14 색표 포인터는 `volatile` 이 아님; cg6 의 `address` 는 배열; `_sparcfbInvertRect` 는 쓰지 않는 네 값을 `(short)` 로 읽음; `_sparcfbDrawRect` 의 `skip` 은 case 마다 따로; `_s24ConfigDisplay` 는 물리 주소 변수를 둘째 매핑에도 다시 씀(뒤 둘은 배정 우선순위). 이 글 형태가 유일하다는 뜻은 아님.
- 도구: `m6_sparc_set.py` 의 `like` 가 `.c` 도 받음, 시험 하나 더함. 앞 사양 12 개를 다시 판정해 바로 앞 도구와 같은 결과.
- 엔디언: 원본과 객체는 모두 빅 엔디언으로 읽음(`cputype` 14·`big` 확인은 판정기에 있음). x86 에서 가져온 것은 컴파일 옵션 줄뿐.
- 이로써 행 461 도 맞는 글이 있음. **07 은 바꾸지 않음.** COMMON `_fakeshmem`(0x448) 의 할당은 확인하지 않음. 파일 이름이 상대 경로 폴더의 임시 이름이라 반영에 실기의 링크가 필요하지 않음.
- 검증: `scratch/p1070/verify1070.py` 21/21; 앞 검증기 `verify1069.py` 24/28: 도구 해시 둘, 마지막 결정 행, git 상태.

## 1071. SPARC-M6-21 — D400: 모듈 기록 없는 C 단위 셋(`sparcfb`·`driverServerServer`·`objc_support`)을 SPARC 빌드에 반영(코딩 전 계획, 2026-12-22; 실기는 컴파일만)

### 1071.1 사실(python; `scratch/p1071/facts1071.py`·`hdr.py`)
- 탐침 상태: `sparcfb` text+data 지지(규칙 F, `__bss` 미확인; §1070), `driverServerServer`(§1064)와 `objc_support`(§1063) OBJECT_MATCH. 셋 다 ObjC 모듈 기록이 없어 실기의 접두 링크가 필요 없음.
- `objc_support.m` 은 07 의 글이 이미 스테이지에 있음 → 컴파일 줄만 더함. 단, 탐침은 고친 `pmap.h` 가 든 스테이지에서 했으므로(읽는 글 25 개는 지금과 같음) 새 바탕에서 다시 탐침함.
- `driverServerServer.c`: 07 의 것은 `-arch i386` MIG 산출물. SPARC 산출물은 실행 `m3p812-mig4` 의 `driverServerServer.c`(8c876587). 그 글은 `IOSPARCInterruptList`·`IOSPARCMemoryMap` 이 필요해 §1064 의 `sparc/driverTypesPrivate.h`(175b2ed4)도 있어야 함.
- 그 머리글을 읽는 기존 객체는 370 가운데 `IODisplay` 하나 → 그 객체의 디버그 기록(stab)이 달라질 수 있음.
- 370 객체에 셋을 더하면: 두 번 정의·겹침·COMMON 크기 충돌 없음; 새 COMMON `_NXArgv`·`_fakeshmem`(`_master_cpu` 8 은 앞과 같음); 정의 없는 이름 172 → 173(14 해소, 15 새로), 327 → 329(13, 15). 새 이름 15 는 `driverServerXXX`·`KernDevice` 등 링크를 기다리는 모듈의 것.
- `__bss` 객체 47 → 48.

### 1071.2 07 의 변경
1. 새 파일 `07_kernel/src/driverkit/libDriver/sparc/sparcfb.c` = §1070 p06 글.
2. 새 SPARC 오버레이 `07_kernel/v183.34/sparc/src/driverkit/driverServerServer.c` = MIG 산출물 그대로(공통 파일은 x86·m68k 용으로 둠).
3. `07_kernel/nextdev_private/driverkit/sparc/driverTypesPrivate.h`(git 밖)를 §1064 글로 바꿈. x86·m68k 는 읽지 않음.
4. PROVENANCE: 새 행 둘, 머리글 행의 해시와 설명 고침. MODIFICATIONS: 행 셋을 끝에 더함. `objc_support.m` 은 바뀌지 않으므로 행 없음.

### 1071.3 도구
1. 탐침 `1071-p01`: 바탕 `m3p1069-stage`, 단위 셋 + 머리글의 영향을 보는 `IODisplay`(반영 때 `skip`). 기록 `m6-sparc-g4-1071-20261222.json`.
2. `stage_sparc.py --plan 1071`: 오버레이 표 `SPARC_C` 에 `src/driverkit/driverServerServer.c: 1071`, 표 `stage_sparc_add/1071.json`(새 `sparcfb.c`, 바뀐 머리글: 같은 스테이지 경로의 §1062 항목을 덮음). `precheck_1071`: `m3p1069-stage` 의 항목이 바뀐 둘을 빼고 그대로, 새 경로는 하나. 1113 파일. 관문 `sparc1069`(되돌린 나무에서 `--plan 1069`) → 105.
3. `pre1071_tree.py` + `pre1071.json`: 문서 둘·머리글을 앞 바이트로 되돌리고 새 파일 둘을 뺌. 그 안에서 `pre1069_tree.py` 가 돌아감.
4. `m6_sparc_adopt.py` 에 설정 두 칸: `stage_changed`(바탕 스테이지에서 바뀌어도 되는 경로; 실제 바뀐 집합과 **같아야** 함), `debug_only`(stab 밖만 같으면 되는 바탕 객체; 그 객체는 실제로 달라야 하고, 머리·절의 정보와 내용·디버그 아닌 기호의 모든 칸과 순서·재배치 전부가 같아야 하며, 외부 재배치는 디버그 아닌 기호 목록에서의 자리로 견줌; 원본에 판정한 탐침의 객체와도 같아야 함; 기록에 따로 셈). 두 칸이 없으면 앞과 같은 검사.
5. 실행 `m3p1071-cc` = 738 줄 + 6 줄, 객체 373. 예측: `sparcfb` 는 L1_RESOLVED+BSS_INFERRED([0xf01330e4, 0xf0133ce8)), 나머지 둘 OBJECT_MATCH; M6 ObjC 모듈 50/73 그대로, 바이트 +10,812.

### 1071.4 회귀와 검증
관문 105; §1069 비교를 고친 도구로 되돌린 나무에서 다시 돌려 도구 해시 밖이 같음; `IODisplay` 는 새 객체를 원본에 다시 판정; 시험은 §1069 묶음 + 새 것. `scratch/p1071/verify1071.py` + 앞 검증기 `verify1070.py`. 푸시·링크·부팅 없음.

### 1071.5 codex 교차검토(코딩 전)와 내 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| `ADD_1071` 을 합침 순서의 끝에 두면 `PLAN >= 1071` 에서만 같은 경로의 앞 항목을 덮음 | `stage_sparc.py` `cmd_stage` 의 `more` 줄을 엶(거르기가 사전 넣기보다 먼저) | ✅ |
| `driverServerServer.c` 는 BASE 스테이지에 있어 오버레이가 덮음 | `m3p809-stage.manifest.json` 을 python 으로 읽음: 항목 있음(dc81c4cb) | ✅ |
| `stage_ok` 의 "바탕 항목 전부 같음" 과 `cohort_ok` 의 `differ` 가 걸림 | `m6_sparc_adopt.py` `cmd_compare` 를 엶 | ✅ 설정 두 칸으로 |
| 머리글을 읽는 것은 `IODisplay` 뿐(로그 644·645) | `hdr.py`(368 개의 `-M` 출력) + 실행 줄 번호를 python 으로 | ✅ |
| 이름만 견주면 같은 이름의 다른 기호를 놓침 → 재배치를 전부, 외부 기호는 모호하지 않게 | `macho_obj.py` 의 `relocs`·기호 기록을 엶 | ✅ 1071.3 의 4 를 강하게 |
| `precheck_table` 은 더하기만 다룸 → 새 `precheck_1071`, 허용 목록과 `test_stage` 도 | 함수를 엶(`not set(new) & set(tb)`) | ✅ |
| 스테이지 수 [1113, 77, 231] | `--plan 1071 stage` 의 출력: 1113, 77, 231(사전 점검 12/12) | ✅ |
| 되돌린 나무의 도구는 되돌린 글을 읽음 | `pre1062_tree.py`·`pre1069_tree.py` 를 엶; 관문 실행으로 다시 확인(1071.6) | ✅ |

### 1071.6 결과(2026-12-22)
- 탐침 `1071-p01`(기록 `09_validation/reconstruction/m6-sparc-g4-1071-20261222.json`, e6f6d7dd): 07 의 글과 `m3p1069-stage` 바탕에서 `sparcfb` 는 text+data 지지(규칙 F), `driverServerServer`·`objc_support`·`IODisplay` 는 OBJECT_MATCH.
- 07: 새 파일 둘(`libDriver/sparc/sparcfb.c`, SPARC 오버레이 `driverServerServer.c`), 로컬 머리글 하나 고침, PROVENANCE 새 행 둘·고친 행 하나, MODIFICATIONS 행 셋. 공통 `driverServerServer.c` 는 그대로.
- 스테이지 `m3p1071-stage` 1113 파일·사전 검사 12/12·매니페스트 01b88c74; 관문 105 모두 참. 실행 `m3p1071-cc`: 744 명령 상태 0, 객체 373, 지문 앞 = 뒤 = §1018.
- 기록 `09_validation/reconstruction/m6-sparc-g3-adopt-1071-20261222.json`(9649f60c; 두 번 바이트째 같음) **받아들임**: `sparcfb` L1_RESOLVED+BSS_INFERRED(`__bss` [0xf01330e4, 0xf0133ce8) 추정), 나머지 둘 OBJECT_MATCH.
- 앞 370 객체: 357 이 바이트째, 12 가 실행 폴더 이름 밖에서 같음. `IODisplay` 하나는 디버그 기록만 다름(머리글이 더한 타입 이름 셋과 번호 이동; 절·재배치·디버그 아닌 기호는 같음, 원본에 판정한 탐침 객체와 바이트째 같음).
- 정의 없는 이름 172 → 173, 327 → 329: 해소 14(13), 새로 15. 새 15 는 `_kern_IO…` 14 와 `_convert_port_to_dev` 로, 정의할 모듈이 아직 반영되지 않음.
- 장부: M6 ObjC 모듈 50/73 그대로(남음 23, 모두 실기의 SPARC 접두 링크 뒤); M6 바이트 165,984 + 10,812 = 176,796.
- 진행 중 고친 것: `m6_sparc_adopt.py` 의 `lines_now` 는 출력 경로에 `@R/` 가 있는 단위만 받았음 → C 단위의 꼴도 받게 함(§1069 의 줄은 그대로임을 확인). 첫 실행 시도는 명령 파일이 없어 준비 단계에서 끝났고 실기에 실행이 남지 않음.
- 회귀: §1069 비교를 되돌린 나무에서 다시 돌려 도구 셋(`stage_sparc.py`·`m6_sparc_set.py`·`m6_sparc_adopt.py`)의 해시만 다름; 시험 출력 46 개 OK.
- 검증: `scratch/p1071/verify1071.py`(도구 없이) 35/35. 앞 검증기 `verify1070.py` 18/21(예측한 셋: 07 변경 없음, 마지막 결정 행, git 줄).
- 열린 것: `__bss` 의 임자, COMMON 할당, 링크 때의 이름·절 차례.

## 1072. SPARC-M6-22 — D401: 절대 경로 ObjC 모듈 23 을 실기의 접두 링크로 컴파일하는 탐침(코딩 전 계획, 2026-12-22; 07 불변, 컴파일만)

### 1072.1 사실(python; `scratch/p1072/facts.py`)
- 남은 23 모듈은 모두 §1063–§1068 에서 지지됨. 그때는 링크가 없어 글 **맨 끝**에 `# N "/private/Net/…/mk-183.34/<경로>"` 줄 하나를 붙여 모듈 이름을 냈음. 이 줄은 07 에 넣을 것이 아님(D033: 실기의 링크로 재현, `#line` 은 쓰지 않음).
- 그 줄을 빼면 07 에 있는 11 가운데 9 는 07 의 글과 같고, `driverServerXXX.m`(2 줄)과 `SCSIDiskKern.m`(12 줄)은 SPARC 갈래가 있음. 나머지 12 는 07 에 없음.
- 23 모듈의 글은 마지막 탐침 스테이지 `m6p1068-p17-stage` 의 글과 모두 같음. 그 스테이지는 `m3p1071-stage` 와 52 파일이 다름(새 51, 바뀐 것 `src/machdep/sparc/pmap.h`).
- 실기의 링크: 2026-12-22 `gcds` 로 만듦(D401). 대상은 x86 접두와 같은 `08_build/runs/ABSROOT`(실행마다 LOCK 안에서 만들고 지움).
- `kr_run.py` 의 `@ABS/` 는 x86 접두 하나로 고정.

### 1072.2 도구
1. `kr_run.py`: 명령 파일의 `ABSROOT` 줄에 이름을 받음(`ABSROOT sparc`; 이름 없는 `ABSROOT` 는 앞과 같이 x86). 접두 표는 도구 안에 고정하고 표에 없는 이름은 거부. `@ABS/` 는 그 접두로 바뀌고 표지 `.krabs` 도 그 접두로 읽어 확인. `ABSROOT` 줄이 없거나 이름이 없는 명령 파일의 `run.sh` 는 바이트째 앞과 같아야 함.
2. `m6_sparc_set.py`: 단위의 선택 칸 `abs`(참): 소스를 `@ABS/<경로>` 로 주고 명령 파일에 `ABSROOT sparc` 줄을 둠. 단위의 `module` 이 접두 + 그 경로와 같아야 함. `-M` 출력의 그 접두는 스테이지의 `src/` 로 읽음(그 칸이 있는 단위만). 실행의 입력 점검은 표지 `src/src/.krabs`(내용 = 실행 이름)를 빼고 스테이지와 같아야 함.
3. 칸이 없는 앞 명세의 명령 줄과 판정은 그대로여야 함(앞 명세 전부의 줄, 표본의 재판정으로 확인).

### 1072.3 탐침 `1072-p01`
- 바탕 `m3p1071-stage`. 파일 52: 07 과 같은 것은 07 에서, 나머지는 `scratch/p1072/texts/p01/`(앞 탐침 글에서 끝의 지시 줄 하나만 뺀 것)와 앞 탐침의 머리글에서.
- 단위 23(선택지·행·종류는 앞 명세 그대로, 경고는 같은 줄에서 경로만 `src/src/` → 접두).
- 예측: 모듈 이름이 원본과 같고, 상태는 앞 탐침과 같음(OBJECT_MATCH 5, L1_RESOLVED_MATCH 6, 나머지 12 는 text+data 지지·`__bss` 미확인). 앞 탐침의 객체와 디버그 기록 밖에서 같음.
- 하나라도 어긋나면 그 단위는 원인을 적고 상태를 낮춤(글을 이번 절에서 고치지 않음).

### 1072.4 회귀와 검증
`test_kr_run_absroot.py`·`_runin`·`_tools`, `test_m6_sparc_set.py`(새 시험 더함). 앞 명세 전부의 명령 줄이 HEAD 의 도구와 같음. 앞 실행들의 `run.cmd` 로 만든 `run.sh` 를 HEAD 의 `kr_run.py` 와 견줌(임시 폴더, 실기 없음). `scratch/p1072/verify1072.py` + 앞 검증기 `verify1071.py`. 반영은 다음 절.

### 1072.5 codex 교차검토(코딩 전)와 내 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| `ABS_PATH` 는 `.krabs` 읽기와 `RUN`·`RUNIN` 두 곳의 `@ABS/` 바꿈에 쓰임; 이름 없는 꼴은 그대로여야 함 | `kr_run.py` `prepare` 를 엶(`absroot` 갈래, `ab`) | ✅ 접두를 변수로 |
| `collect` 는 고칠 것 없음 | `collect`·`wait` 를 엶(`ABSROOT` 를 읽는 곳 없음; 상태 수는 표지를 뺀 명령 수) | ✅ |
| `derived_commands`·`commands` 는 `RUN` 줄만 견주어 `ABSROOT` 줄을 놓침 | `run_lines`(`RUN `·`RUNIN ` 만) 를 엶 | ✅ 두 명령 파일의 `ABSROOT` 줄을 따로 확인 |
| `inputs_are_stage` 는 `src/src/.krabs` 때문에 실패 | `integrity` 를 엶 | ✅ 내용과 해시를 확인하고 그 하나만 뺌 |
| 같은 머리글이 두 이름으로 읽힐 수 있고, `deps` 는 그것을 드러내지 않음 | `deps`·`judge` 를 엶(구성원 여부와 첫 항목만 봄) | ✅ 겹친 항목을 기록에 적음(`deps_twice`) |
| 앞 탐침 객체와의 비교를 명시할 것(디버그 밖) | 1072.3 의 예측에는 있으나 점검 항목이 아니었음 | ✅ `m6_sparc_adopt.no_debug` 로 검증기에서 견줌 |
| 시험: 이름 있는 `RUN`·`RUNIN`, 섞인 중복, 모르는 이름, 표지 불일치 | `test_kr_run_absroot.py` 를 엶(이름 없는 꼴뿐) | ✅ 더함 |

### 1072.6 결과(2026-12-22)
- 실행 `m6p1072-sparc-p01`(실기, 컴파일만): 46 명령 상태 0, 지문 앞 = 뒤 = §1018. 실행 뒤 `ABSROOT` 는 지워짐. 스테이지 `m6p1072-p01-stage` 1164 파일(바탕 1113 + 새 51, 바뀐 것 `pmap.h`).
- 기록 `09_validation/reconstruction/m6-sparc-g14-1072-20261222.json`(267ae98e; 두 번 바이트째 같음): **23 모듈 모두 지지**, 모듈 이름은 링크만으로 원본과 같음. 예측대로 OBJECT_MATCH 5, L1_RESOLVED_MATCH 6, text+data 지지·`__bss` 미확인 12(그 가운데 규칙 F 4). 글 58,980 B.
- 23 객체는 앞 탐침(§1063–§1068, 끝의 지시 줄을 쓴 것)의 객체와 디버그 기록 밖에서 같음. 두 이름으로 읽힌 머리글 없음.
- 도구: `kr_run.py` `ABSROOT sparc`(시험 7 더함, 모두 19), `m6_sparc_set.py` `abs`(시험 21). 앞 명세 50 의 명령 줄이 그대로, 앞 명세 8 의 재판정이 기록과 같음, 앞 명령 파일 164(이름 없는 `ABSROOT` 28)의 `run.sh` 가 HEAD 의 도구와 바이트째 같음.
- 검증: `scratch/p1072/verify1072.py`(도구 없이) 86/86. 앞 검증기 `verify1071.py` 31/35(예측한 종류 넷: 고친 도구의 해시 둘, 마지막 결정 행, git 줄).
- 반영 전에 할 것(다음 절): `m6_sparc_adopt.py`·`stage_sparc.py` 에 이 꼴을 더함; `driverServerXXX.m`·`SCSIDiskKern.m` 의 SPARC 갈래가 x86·m68k 객체를 바꾸지 않는지 확인; `pmap.h` 를 읽는 앞 객체의 변화 확인; `kmDevice.m` 머리말의 모듈 이름과 주소(i386 것)를 고침; `autoconf_sparc.m` 의 `parsenum` 고지(D017).
- 열린 것: `__bss` 12 의 자리와 임자, COMMON 할당. 07 은 바뀌지 않음.

## 1073. SPARC M6: 절대 경로 ObjC 모듈 23 의 반영(D402, 코딩 전 2026-12-22)

### 1073.1 사실(`scratch/p1073/facts.py`·`sim.py`)
- §1072 의 23 모듈은 `m3p1071-stage` 에 파일 52 를 더하거나 바꿔 컴파일함: 07 에 이미 있는 것 23, 07 의 두 `.m`(`SCSIDiskKern.m`·`driverServerXXX.m`)을 고친 것, 오버레이 `pmap.h` 를 고친 것, 새 파일 26(`.m` 12, `.h` 13, `PCKeymap.c`).
- 07 에서 바뀌는 셋: `driverServerXXX.m` 은 `#ifdef i386` 한 줄이 `#if defined(i386) || defined(sparc)`; `SCSIDiskKern.m` 은 조건 없는 여섯 곳(`SCSIDisk_Data_t *` 대신 머리글의 `SCSIDisk_dev_t`); `pmap.h` 는 `cache_spec_t` 여섯 줄이 더해짐. ObjC 는 m68k 빌드에 없으므로 두 `.m` 은 x86 만 확인하면 됨.
- `pmap.h` 를 읽는 앞 객체 155: 새 타입이 디버그 기록에 들어가므로 디버그 기록만 다를 것으로 예측. §1071 의 `debug_only` 는 객체마다 탐침을 요구해 이 수에는 맞지 않음.
- 이름: 정의 두 번 0, 겹침 0, COMMON 크기 다름 0; 정의 없는 이름 173 → 99(해소 75, 새로 `_keytables` 하나; 원본 `__data` 0xf011da3c 의 표, 주인 모름), COMMON 을 빼면 329 → 264(해소 74, 새로 9).
- `__bss` 12: `zerofill_sparc.analyse` 로 열은 하나로 정해지고 서로와 앞 자리 48 에 겹치지 않음. 나머지 둘:
  - `kmGraphics`(3,781 B): `__data`+0x10 의 포인터 낱말 하나가 `__bss` 를 가리켜 도구가 거절함(§1028 의 `sparc_init` 과 같은 꼴). 원본의 그 낱말은 0xf0132078 이고 `kmDevice` 의 끝과 같음.
  - `SCSIGenericKern`(4 B, `static int sg_major`): 이 `__bss` 를 가리키는 재배치가 없음(x86 도 같음, §329 에서 등급 P). 모듈 차례의 앞 이웃 `SCSIDiskKern` 의 끝 0xf013124c 와 뒤 이웃 `vol` 의 앞 0xf0131250 사이가 꼭 4 B.
- 글의 닮음: 새 파일의 머리말이 닮은 정도와 맞지 않는 것이 넷(`PCKeymap.c`·`SPARCKernBus.h`·`SUNMouse.h`·`kernBootStruct.h`). `kernBootStruct.h` 는 Darwin `machdep/ppc` 의 글과 거의 같아 D030 의 예외 밖이므로 APSL 고지가 있어야 함. `parsenum` 은 Darwin `KernDeviceDescription.m` 의 것과 낱말째 같고, BSD `strtoul` 과 0.85 닮음.

### 1073.2 x86 확인(07 을 고치기 전)
`s6ln-g3a-stage` 의 사본에서 두 `.m` 만 바꿔 `s6ln-g3a.cmd` 의 두 줄(`ABSROOT`)로 컴파일(실행 `m6p1073-x86-a`). 받아들인 x86 객체(`s6ln-g3a`)와 절 머리·바이트·재배치·디버그 아닌 기호가 같으면 07 의 공통 파일을 고침. 다르면 그 파일은 `#if sparc` 로 나누거나 SPARC 오버레이로 둠.

### 1073.3 07 의 변경
1. SPARC 에만 있는 `.m` 12 와 `SPARCKernBus.h`·`SPARCKernDeviceDescription.h`·`kernBootStruct.h` 는 SPARC 오버레이 `07_kernel/v183.34/sparc/src/` 아래(`bsd/dev/sparc`, `driverkit/sparc`, `machdep/sparc`).
2. 나머지 비공개 머리 10 과 `PCKeymap.c` 는 D032 대로 `07_kernel/nextdev_private/bsd/dev/sparc/`(git 밖).
3. 머리말만 고침: 위 넷, `kmDevice.m`(i386 모듈 이름·주소 → SPARC), `autoconf_sparc.m`(BSD 고지, D402), `kernBootStruct.h`(APSL 고지). 코드 줄은 탐침 글과 같아야 함(주석을 뺀 낱말 비교).
4. PROVENANCE 새 행 26·고친 행 3, MODIFICATIONS 행 29, x86 근거 문서 둘에 문단.

### 1073.4 탐침·도구·실행
1. 07 의 글로 탐침을 다시 함(`1073-p01`, 바탕 `m3p1071-stage`, 단위 23 모두 `abs`): 상태가 §1072 와 같고, 객체가 디버그 기록 밖에서 §1072 의 것과 같아야 함.
2. `stage_sparc.py --plan 1073`: 표 `stage_sparc_add/1073.json`, 오버레이의 `.m`(등록한 것만), `precheck_1073`, 관문 `sparc1071`(되돌린 나무 `pre1073_tree.py`).
3. `m6_sparc_adopt.py`: (가) `abs` 단위가 있으면 명령 파일 첫 줄 `ABSROOT sparc` 와 표지 파일 검사. (나) `debug_only_header`: 머리글 하나와 객체 수를 설정에 고정; 디버그 기록만 다른 앞 객체는 모두 그 머리글을 읽어야 하고(`-M` 기록), 디버그 기록의 차이는 형 번호를 하나씩 맞바꿔 견줄 때 그 머리글이 더한 타입의 기록뿐이어야 함. (다) `bss_pointer`: 자료 포인터 하나를 §1028 의 규칙으로 봄(명령 참조로 자리를 정한 뒤 포인터 낱말이 그 자리와 맞는지). (라) `bss_unreferenced`: 참조가 없는 `__bss` 는 재배치 0 과 빈칸의 크기를 확인하고 등급을 따로 적음(`L1_RESOLVED+BSS_UNREFERENCED`; 자리는 이웃에서 추정한 것이며 원본에 이 변수가 있었다는 증거는 아님).
4. 실행 `m3p1073-cc` = `m3p1071-cc` 의 744 줄 + 새 46 줄, 객체 396.

### 1073.5 받아들임 조건
§1071 과 같음: 고정 입력·기록·지문·무결성; 스테이지가 탐침의 것과 파일째 같음; 앞 객체 373 은 같거나 (나)의 꼴; 새 23 은 탐침 객체와 같고 다시 판정해 같은 상태; `__bss` 12 는 위와 같고 겹침 없음; 이름 셈 위와 같음; `__bss` 객체 48 → 60. 장부 M6 ObjC 50 + 23 = 73/73. 앞 반영 비교(§1071)를 되돌린 나무에서 다시 돌려 도구 해시 밖이 같음. 검증 `verify1073.py` 와 `verify1072.py`. SPARC 만, 컴파일만.

### 1073.6 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 1 `ABSROOT` 줄은 `cmd_cmd` 에서 한 번, 표지 검사는 `run_ok` 앞에서; `abs_integrity` 는 명세의 이름을 쓰므로 실행·스테이지를 받게 해야 함; 로그와 `canon` 은 고칠 것 없음 | `m6_sparc_adopt.py` 의 `cmd_cmd`·`cmd_compare`, `m6_sparc_set.py` 의 `abs_integrity` 를 읽음(`rid(s)`·`stage_dir(s)` 를 씀). `kr_run.parse_cmdfile` 은 표지를 첫 항목으로 돌려줌(codex 가 말하지 않은 것; 첫 실행에서 개수 검사가 걸려 앎) | ✅ 채택 |
| 2 디버그 기록만 다른 객체는 받아도 되나, 형 번호를 그냥 지우면 다른 타입을 가리키게 된 것을 놓침; 번호를 하나씩 맞바꿔 견주고 더한 타입의 기록만 허용할 것 | 옳음. 형 번호와 크기·자리 수를 가르는 stabs 읽개를 씀(`stab_type`; 앞 객체 373 과 새 23 의 기록 232,771 개를 모두 읽음). 시험에 가짜 여섯(다른 타입·크기·값·줄 번호·빠진 기록) | ✅ 채택(계획의 "번호를 지우고" 를 고침) |
| 3 `kmGraphics` 는 `bss_infer` 의 검사를 모두 쓸 것(재배치 꼴, 포인터 낱말, 정렬, 절 안, 기호 없음, 음성 대조, L1 의 자리) | `m4_sparc_srmadopt.py` 150–183 과 견줌. 처음 글에서 L1 의 자리와 같은지를 빠뜨려 시험에서 걸림 → 넣음 | ✅ 채택 |
| 4 4 B 빈칸은 `sg_major` 와 채움을 가르지 못함; 이웃 둘의 자리가 따로 확인된 것인지, 절 안의 기호를 거친 재배치까지 없는지 볼 것 | `to_bss` 가 지역·흩어진 꼴·기호 꼴을 모두 봄(0); `SCSIDiskKern` 은 이번에, `vol` 은 앞에서 추정된 자리. 등급을 따로 두고 한계를 적음 | ✅ 채택 |
| 5 등록한 `.m` 은 접미사 검사에 걸리고, 등록하지 않은 `.m` 은 머리글로 지나감; 앞 관문은 `pre1073_tree` 를 맨 앞에 두면 됨; 살아 있는 나무의 규칙과 x86 확인은 따로 | `overlay_kind` 를 읽음 → 등록 안 한 `.m` 을 거부하도록 고치고 시험 둘 | ✅ 채택 |

### 1073.7 결과(2026-12-22)
- **x86 확인**(실행 `m6p1073-x86-a`, 기록 `09_validation/reconstruction/m6-sparc-x86-1073-20261222.json`): `driverServerXXX` 객체는 바이트째 같고, `SCSIDiskKern` 은 절·재배치·디버그 아닌 기호가 같음 → 두 공통 파일을 탐침 글 그대로 고침.
- **07**: 새 파일 26(SPARC 오버레이 15, 로컬 `nextdev_private` 11), 고친 파일 3, PROVENANCE 새 행 26·고친 행 3, MODIFICATIONS 행 29. 머리말을 고친 여섯은 주석을 뺀 낱말이 탐침 글과 같음. 고지: `autoconf_sparc.m` 의 `parsenum` 앞에 BSD(1990, 1993), `kernBootStruct.h` 머리에 APSL.
- **탐침** `1073-p01`(07 의 글, 기록 `m6-sparc-g15-1073-20261222.json`, d4de718b): 상태가 §1072 와 같고 객체도 디버그 기록 밖에서 같음.
- **스테이지** `m3p1073-stage` 1164 파일(더한 것 51, 바뀐 것 `pmap.h`), 사전 검사 208/208, 매니페스트 fc2e5a12; 관문 106 모두 참.
- **실행** `m3p1073-cc`: 790 명령 상태 0, 객체 396, 지문 앞 = 뒤 = §1018.
- 기록 `09_validation/reconstruction/m6-sparc-g16-adopt-1073-20261222.json`(eebcb401; 두 번 바이트째 같음) **받아들임**. 등급: OBJECT_MATCH 5, L1_RESOLVED_MATCH 6, CODE+BSS_INFERRED 8, L1_RESOLVED+BSS_INFERRED 3, L1_RESOLVED+BSS_UNREFERENCED 1(`SCSIGenericKern`).
- `__bss` 12: 열하나는 명령 참조로 하나로 정해짐(`kmGraphics` 는 [0xf0132078, 0xf0132f3d), 자료의 포인터 낱말도 맞음). `SCSIGenericKern` 의 4 B 는 참조가 없어 이웃 사이의 빈칸 [0xf013124c, 0xf0131250)으로 추정함(원본에 이 변수가 있었다는 증거는 아님).
- 앞 373 객체: 206 이 바이트째, 10 이 실행 폴더 이름 밖에서 같고, **157 은 디버그 기록에 `cache_spec_t` 기록 둘이 늘고 형 번호가 밀린 것뿐**. 예측 155 는 `-M` 기록이 있는 것만 센 것이라 틀렸음: `-M` 줄이 없는 `kalloc`·`ns_timer` 둘이 더 있고, 앞 객체의 `struct pmap` 기록으로 그 머리글을 읽었음을 확인함.
- 이름: 정의 없는 이름 173 → 99(새로 `_keytables`), COMMON 을 빼면 329 → 264. `__bss` 객체 48 → 60.
- 장부: **M6 ObjC 모듈 73/73**(OBJECT_MATCH 32, L1_RESOLVED_MATCH 21, CODE+BSS_INFERRED 10, L1_RESOLVED+BSS_INFERRED 9, L1_RESOLVED+BSS_UNREFERENCED 1); M6 바이트 176,796 + 58,980 = 235,776.
- 진행 중 고친 것: `-M` 줄이 컴파일 줄 앞에 온다고 가정한 것(앞쪽 222 쌍은 반대); `kmGraphics` 검사에서 L1 의 자리 비교를 빠뜨린 것; §925 시험이 `OVLFROM` 전체를 고정한 것(그때까지의 항목만 보게 함).
- 회귀: §1071 비교를 되돌린 나무에서 다시 돌려 도구 셋의 해시만 다름; §1072 의 재판정은 `m6_sparc_set.py` 의 해시만 다름; 시험 출력 48 개 OK.
- 검증: `scratch/p1073/verify1073.py`(도구 없이) 95/95(검증기 쪽 고친 것 둘: `-M` 이 없는 줄의 셈, COMMON 을 뺀 이름 셈의 정의). 앞 검증기 `verify1072.py` 81/86(예측한 종류 다섯: 고친 도구의 해시 둘, 07 의 변화, 마지막 결정 행, git 줄).
- 열린 것: 07 의 `KernDeviceDescription.m` 에도 같은 `parsenum` 이 있으나 BSD 고지가 없음(D017, 사용자); `_keytables` 의 주인; `__bss` 의 임자, COMMON 할당, 링크 때의 이름·절 차례; x86 전체 재빌드.

## 1074. SPARC-REST-2 — D403: ObjC 모듈 73/73 뒤에 SPARC 에 남은 것의 전체 조사 + `KernDeviceDescription.m` 의 BSD 고지(코딩 전 계획, 2026-12-22; 조사는 읽기 전용, 고지는 주석만)

### 1074.1 사실(python 미리 셈; `scratch/p1074/f1.py`…`f6.py`)
- 바탕: 실행 `m3p1073-cc` 의 객체 396. 자리는 원본 기호(`l1_sparc`), ObjC 모듈 기록(`objc_sparc_place`), `__bss` 는 받아들인 기록의 자리 60.
- `__text` 993,944: 놓인 객체 383 이 963,828 을 덮고 겹침 0. 빈 구간 여섯 30,116: 보류 `kern_prot` 3,944·`ip_output` 5,072, 멈춘 `scsi_control` 묶음 18,704 + 1,428, **새로 드러난 둘** `__IOCopyMemory` 84 와 `_objc_msgSend`…`_objc_msgSendv` 884. 이 둘은 §1045 에서 M6 구멍 안에 묻혀 따로 적지 않았음.
- `__const` 23,124: 빈 구간 가운데 큰 것 868(0xf00f9214)·56(`_IODMAStatusStrings`)·1,028(0xf00f9c5c)·164(`LIBRARY:libDriver`)·176(`_objc_VERS_STRING`).
- `__data` 201,204: 빈 구간 가운데 큰 것 51,136(맨 앞, `_intstack`…`_eintrnames`)·95(`_fpu_exists`·`_v_*`)·2,680(`_av_opstab`·`_scsi_conf`·`_keytables`)·4,024(`_esp_*`)·1,294·424(`_IOScStatusStrings` 등)·44(`__poseAs` 등). 기호가 없어 놓이지 않은 작은 `__data` 일곱은 내용이 빈 구간에 있음(여섯은 한 곳, `ip_output` 의 13 B 는 여러 곳).
- `__bss` 19,192: 빈 곳은 `_clk_intr` 4, 64, 63 과 작은 것 셋. 절이 다 놓이는 `__OBJC` 절 14 는 빈 곳 0; 나머지 문자열·참조 풀의 `__class_names`·`__meth_var_*` 는 원본과 같은 문자열 모음.
- 이름: 원본 이름 4,531 가운데 어느 객체도 갖지 않은 것 232(텍스트 76, 자료 62, `__const` 3, `__bss` 1, `__common` 88, 절대 2). 부르지만 정의 없는 이름 99 는 그 부분. 객체에만 있는 이름은 0. 객체의 COMMON 464 이름은 모두 원본의 `__common` 에 있음; 크기가 객체마다 다른 이름 다섯(`_dk_*`: 16 과 128).
- 임자 후보(이름·내용 대응일 뿐): x86 객체 `memcpy.o`·`objc_msg.o`·`libDriver_dma.o`·`SCSIGlobals.o`·`objc_globaldata.o`·`objc_vers.o`·`libDriver_vers.o` 가 같은 이름을, `PCinit.o` 의 `__const` 가 868 B 구간의 글을 가짐. 이 여덟은 SPARC 실행에 없음.
- `KernDeviceDescription.m`: `parsenum` 의 글은 `autoconf_sparc.m` 의 것과 같고, 그 앞에 BSD 고지가 없음. 07 에서 `cutlim` 이 있는 파일은 이 둘과 고지의 출처 `src/bsd/libkern/strtol.c` 뿐. 파일에 `__LINE__`·assert 없음.

### 1074.2 고지(07 을 고치는 것은 이것뿐)
1. `parsenum` 의 주석 앞에 `autoconf_sparc.m` 과 같은 고지 블록을 넣고, 머리말에 한 문장을 더함. 주석을 뺀 글이 전과 같음을 확인. PROVENANCE 행 하나 고침, MODIFICATIONS 행 하나 더함, `06_reconstruction/evidence/x86-KernDeviceDescription.md` 에 문단.
2. 실기 컴파일(탐침 이름 `m6p1074-x86-a`, `m6p1074-sparc-a`): 각각 `s6ln-g3a`·`m3p1073-cc` 의 그 한 줄, 스테이지는 사본에서 이 파일만 바꿈. 받아들인 객체와 절 머리·바이트·재배치·디버그 아닌 기호가 같아야 하고, 디버그 기록은 줄 번호(`N_SLINE` 등의 desc)만 달라야 함.
3. 되돌린 나무 `pre1074.json`·`pre1074_tree.py`(다음 반영의 회귀에서 앞 관문을 돌리는 데 씀; 되돌린 결과가 커밋 `32d2eeff1` 의 07 과 같음을 확인).

### 1074.3 조사
- 새 스크립트 `scratch/p1074/survey1074.py` → 기록 `09_validation/reconstruction/sparc-rest-1074-20261222.json`(두 번, 바이트째 같음). 프로젝트 도구는 고치지 않음.
- 담는 것: 객체마다 자리·크기·자리의 근거; 절마다 덮음과 빈 구간(범위, 앞뒤 객체, 원본 기호, 0 아닌 바이트 수, 갈래, 임자 후보와 그 근거); 놓이지 않은 작은 절과 내용이 맞는 곳; 이름 232 와 부르는 객체 수; COMMON 의 크기와 원본의 다음 이름까지의 거리; 문자열 풀 견줌.
- 갈래: 보류 M5 / 멈춘 M4 / x86 대응 파일 있음 / SPARC 에만 있음 / 맞춤 채움(기호 없는 8 B 미만의 0) / 미정.
- 임자 후보는 이름과 내용의 대응이며 증거로 쓰지 않음. 객체의 등급은 앞 기록의 것 그대로.

### 1074.4 검증과 예측
- `scratch/p1074/verify1074.py`(프로젝트 도구 없이): 기록의 자리에서 재배치 밖 바이트가 원본과 같은지, 덮음·빈 구간·이름·COMMON·문자열을 스스로 다시 셈. 예측 = 1074.1 의 수.
- 앞 검증기 `verify1073.py` 의 예측 BAD: 마지막 결정 행, git 줄, `KernDeviceDescription.m` 의 해시를 보는 것(PROVENANCE·스테이지와 07 의 같음).

### 1074.5 하지 않는 것
고지 밖의 07 변경, 스테이지·SPARC 빌드 반영, 빠진 파일의 컴파일, 링크, 임자 판정, 푸시, 관문 폴더 정리.

### 1074.6 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 5)와 제 확인
내 쪽 잘못: 1074.1 이 `libDriver_vers.o` 도 "같은 이름" 을 가진 것처럼 적었으나 그 객체에는 밖으로 나가는 이름이 없고 내용(판 문자열)만 닮음. `PCinit.o` 의 `__const` 도 같은 16 B 창이 많다는 것까지만 봄.

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 자리가 정해졌다고 바이트가 맞는 것은 아님; `placements_from_image` 는 기호 하나로도 놓고 `IODevice` 는 참조 넷이 다름 | `l1_compare.py:467-479`; `f1.py` 출력의 `IODevice` "4 refs differ" | ✅ 채택: 재배치 밖 비트를 절마다 견줌(결과: 다른 것 0). 참조가 L1 에서 다른 여섯은 이름을 적음(등급은 반영 기록의 `L1_RESOLVED`) |
| 8 B 미만의 0 이라는 규칙은 어림; 다음 절의 정렬로 판정해야 함; `__bss` 는 바이트가 없음 | `cx.py`: 작은 구간 가운데 176 이 정렬과 맞고, 0 네 바이트 하나(0xf012eb04)는 맞지 않음 | ✅ 채택(규칙을 바꿈) |
| 여덟 파일은 SPARC 실행에 없음; 이름 대응과 창 대응은 임자의 증거가 아님 | `cx.py` 의 EXPECT 검색 0 | ✅ 채택(위 잘못 고침) |
| `_dk_*` 는 `init_main.c` 가 `DK_NDRIVE` 4, `autoconf.c` 가 `DK_MAX` 32 로 선언; 원본의 거리는 128 | `init_main.c:152-162`, `dk.h:47`, `autoconf.c:140,166`, 거리 128(python) | ✅ 채택: COMMON 은 큰 쪽을 따르므로 원본과 맞음 |
| 주석만 넣어도 디버그의 여러 칸에 줄 번호가 있음(`N_FUN` 포함); 두 아키텍처의 앞뒤 객체를 모든 칸으로 견줄 것 | `parsenum:f4` 의 desc 466 등(`cx.py`; codex 의 463 이 아님) | ⚖️ 채택: 모든 칸을 견줌; 수는 제 것 |

### 1074.7 결과(2026-12-22)
**고지**: 기록 `09_validation/reconstruction/notice-1074-20261222.json`(79af8eab). 주석을 뺀 글은 전과 같고, x86(`m6p1074-x86-a`)과 SPARC(`m6p1074-sparc-a`) 객체는 절·재배치·기호가 받아들인 객체와 같으며 디버그 기록의 줄 번호만 +2(머리말)·+35(고지 뒤) 밀림. `pre1074_tree.py` 로 되돌린 07 은 커밋 `32d2eeff1` 과 같음.

**조사**: 기록 `09_validation/reconstruction/sparc-rest-1074-20261222.json`(b2e279b3; 두 번 바이트째 같음).
- 놓인 절은 모두 재배치 밖 비트가 원본과 같음. `__text` 는 96.97 % 가 놓임. `__text`·`__const`·`__data` 를 합쳐 열린 것은 92,313 B 이고, 그 가운데 51,136 은 맨 앞의 스택·벡터 구간임.
- 자리가 있는 `__OBJC` 절은 빈 곳이 없고, 이름·타입 문자열 모음도 원본과 같음.
- 정렬 채움(판정됨): `__data` 167 곳 630 B, `__const` 6 곳 22 B, `__bss` 3 곳 10 B.
- 열린 구간 28:

| 절 | 시작 | 바이트 | 내용과 임자 후보(증거 아님) |
|---|---|---|---|
| __text | 0xf000ed4c | 3,944 | 보류 `kern_prot`(D231) |
| __text | 0xf0033480 | 5,072 | 보류 `ip_output` |
| __text | 0xf00b374c | 18,704 | 멈춘 `esp` 묶음(D319) |
| __text | 0xf00b8f08 | 1,428 | 멈춘 `scsi_control`·`scsi_transport` 일부(D311) |
| __text | 0xf00c625c | 84 | `__IOCopyMemory`; x86 은 `driverkit/memcpy.c` |
| __text | 0xf00f1870 | 884 | `_objc_msgSend` 등 넷; x86 은 `objc-msg-i386-lock.s` |
| __const | 0xf00f4d55 | 7 | 이름 없음; 정렬 채움과 `ufs_alloc` 의 4 B 꼴(00000004) |
| __const | 0xf00f9214 | 868 | 이름 없음; `EventSrcPCKeyboard` 의 `__const` 858 B 가 한 번 더 있음(앞 4, 뒤 6 은 0) |
| __const | 0xf00f978c | 56 | `_IODMAStatusStrings`; x86 `libDriver/dma.c` 의 56 B 와 크기 같음 |
| __const | 0xf00f9c5c | 1,028 | 이름 없음; 끝이 00RRGGBB 회색 단계인 표. SPARC 에만 |
| __const | 0xf00fa084 | 164 | `LIBRARY:libDriver` 판 문자열; x86 `libDriver` 의 `vers.c` 160 B |
| __const | 0xf00fa38c | 176 | `_objc_VERS_STRING`·`_objc_VERS_NUM`; x86 `objc_vers.c` 170 B |
| __data | 0xf00fe000 | 51,136 | 맨 앞: 인터럽트·커널 스택, 시계 벡터, `_kernel_pcb`, `_int_vector`, `_intrnames`, 부트 장치 이름 표. 0 아닌 것은 1,015 B. 끝에 `strncat` 의 SCCS 31 B |
| __data | 0xf010c86d | 19 | 이름 없음; `ip_output` 의 `mget` 문자열(보류) |
| __data | 0xf010f7f0 | 72 | `mach_msg` 의 문자열 69 B(내용 맞음) |
| __data | 0xf01128b1 | 95 | `_fpu_exists`·`_fpu_version`·`_v_*` 벡터 14 |
| __data | 0xf011c137 | 33 | `fpu_sim` 의 SCCS 28 B(내용 맞음) |
| __data | 0xf011d2a0 | 2,680 | `_av_opstab`·`_scsi_conf`·`_keytables` 와 자판 표 |
| __data | 0xf011e198 | 4,024 | 멈춘 `esp` 묶음의 자료 |
| __data | 0xf011f1af | 41 | `scsi_control` 의 SCCS 36 B(내용 맞음) |
| __data | 0xf011f4e2 | 1,294 | 이름 없음; SCSI 장치 종류 문자열. `scsi_transport` 의 SCCS 38 B 포함 |
| __data | 0xf011fc40 | 32 | `fbutil` 의 SCCS 30 B(내용 맞음) |
| __data | 0xf012eb04 | 4 | 이름 없는 0 네 바이트(정렬로 설명 안 됨) |
| __data | 0xf012ed00 | 424 | `_IOScStatusStrings` 등 셋; x86 `SCSIGlobals.m` 의 424 B 와 크기 같음 |
| __data | 0xf012f0e4 | 44 | `__poseAs` 등 열하나; x86 `objc-globaldata.m` 의 44 B 와 크기 같음 |
| __bss | 0xf012f1f8 | 4 | `_clk_intr` |
| __bss | 0xf0131808 | 64 | 이름 없음; `scsi_resource` 와 `km` 사이 |
| __bss | 0xf0132f3d | 63 | 이름 없음; `kmGraphics` 와 `PCPointer` 사이 |

- 이름: 원본 4,531 가운데 어느 객체도 갖지 않은 것 232. 그 가운데 부르는 객체가 있는 것이 정의 없는 이름 99 임: COMMON 51, 자료 38(x86 대응 파일 13), 텍스트 7(x86 대응 5, 멈춘 묶음 2), `__bss` 1, 절대 이름 2(`_DVMA`·`__mh_execute_header`).
- COMMON 552: 객체에 있는 464 는 모두 다음 이름 앞에 들어맞음(남는 곳은 많아야 8 B). 어느 객체에도 없는 88 은 2,640 B 로, 59 은 `_*_spurious` 인터럽트 셈이고 나머지는 `_kernel_pmap`·`_mem_region`·`_boot_file`·`_nzs` 등임.
- 원본에만 있는 C 문자열 52: 51 은 구간 8·23 의 표가 가리킴. 나머지 하나 `Does not recognize selector %s` 는 자료 구간이 가리키지 않음(x86 에서는 `objc_msg.o` 에 있음).

**다음 제안(사용자 결정)**
1. (권함) x86 07 에 이미 있는 자료 파일 다섯(`libDriver` 의 `dma.c`·`SCSIGlobals.m`·`vers.c`, `objc-runtime` 의 `objc-globaldata.m`·`objc_vers.c`)을 SPARC 로 컴파일해 구간 8·10·11·23·24 와 견주는 탐침.
2. SPARC 에만 있는 작은 글: `__IOCopyMemory` 84, `_objc_msgSend` 묶음 884.
3. SPARC 자료: 구간 12·15·17, COMMON 88, `_clk_intr`.
4. 이름 없는 구간 7·9·20·22·26·27 의 임자. 7 은 자판 표가 한 번 더 들어간 객체를 뜻하므로, 받아들인 객체 하나가 `__const` 를 빠뜨렸을 가능성이 있음(후보는 기록의 `objects_between_by_text_order`).
5. 보류·멈춘 단위(구간 0–3·13·18).

- 검증: `scratch/p1074/verify1074.py`(프로젝트 도구 없이) 19/19. 앞 검증기 `verify1073.py` 88/95(일곱: 07·PROVENANCE 가 바뀐 것을 보는 다섯, 계획 절, git; 예측한 종류). 시험 출력 49 개 OK.
- 진행 중 고친 것: `__bss` 기록의 이름 꼴이 달라 `kalloc` 을 못 찾은 것(단위 이름으로 맞춤); 검증기의 M6 `__bss` 단위 수 21 → 20.

## 1075. SPARC-M6-DATA-1 — D404: 자료 파일 다섯(`libDriver` 의 `dma.c`·`SCSIGlobals.m`·`vers.c`, `objc-runtime` 의 `objc-globaldata.m`·`objc_vers.c`)의 SPARC 탐침(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만)

### 1075.1 사실(python; `scratch/p1075/facts.py`, 기록 `sparc-rest-1074-20261222.json`)
- 자리(§1074 의 열린 구간):

| 단위 | 절 | 구간 | 객체의 자리 | 바이트 |
|---|---|---|---|---|
| `libDriver_dma` | `__const` | [0xf00f978c, 0xf00f97c4) | 0xf00f978c(`_IODMAStatusStrings`) | 56 |
| `libDriver_vers` | `__const` | [0xf00fa084, 0xf00fa128) | 0xf00fa088(기호 없음; 앞 4 B 는 0) | 160 |
| `objc_vers` | `__const` | [0xf00fa38c, 0xf00fa43c) | 0xf00fa390(`_objc_VERS_STRING`), 0xf00fa430(`_objc_VERS_NUM`); 앞 4 B·뒤 2 B 는 0 | 170 |
| `SCSIGlobals` | `__data` | [0xf012ed00, 0xf012eea8) | 0xf012ed00 | 424 |
| `objc_globaldata` | `__data` | [0xf012f0e4, 0xf012f110) | 0xf012f0e4 | 44 |

- 다섯 모두 x86 컴파일 줄이 표에 있음. 코드가 없는 객체이므로 `sparc-objects.tsv` 에 행이 없고, 지금의 판정 함수(글의 행을 봄)로는 판정할 수 없음.
- `vers.c`·`objc_vers.c` 의 x86 글은 1999-01-22(`driverkit-94.16.2`)와 1997-03-27 의 문자열. SPARC 원본은 1997-04-22 22:28:16(`driverkit-94.16`)과 1997-04-22 05:25:32 이므로 SPARC 글이 따로 필요함. 나머지 셋은 07 의 글 그대로 탐침.

### 1075.2 글과 도구
- 새 글 둘 `scratch/p1075/texts/p01/`: x86 글과 같은 꼴에 문자열만 원본 SPARC 바이트에서 읽은 것(§1048 의 `conf/vers.c` 와 같은 방식). 이 둘이 맞는 것은 원본에서 읽었으므로 당연하고, 확인되는 것은 배열 크기·정렬·절·기호뿐임.
- 옵션: x86 줄에서 `-arch sparc` 로만 바꾸고, `objc-runtime` 의 둘은 이미 반영한 이웃 단위들처럼 `-fno-omit-frame-pointer` 를 뺌. 자료뿐이라 바이트로는 `-O` 수준과 이 옵션을 가릴 수 없음.
- `m6_sparc_set.py` 에 단위 종류 `data` 를 더함(명세 칸 `section`, `hole` [처음, 끝], `place_by` `symbol`/`content`). 판정(모두 맞아야 함):
  1. 객체 머리·오류 출력·`-M` 의존은 앞 판정과 같게.
  2. 크기가 있는 절은 `section` 하나와 문자열 절 `__cstring` 뿐.
  3. 자리: `symbol` 이면 기호가 주는 한 자리. `content` 이면 밖으로 나가는 정의 이름과 재배치가 없고, 그 바이트가 원본의 같은 절에 꼭 한 번 나오는 자리.
  4. 자리 = 구간의 처음을 절의 정렬로 올린 값이고, 그 사이와 객체 끝에서 구간 끝까지는 0 이며 각각 8 B 미만.
  5. 그 범위의 원본 이름 = 객체가 정의하는 이름, 그 주소가 같음. 다른 외부 이름은 원본에 꼭 한 번.
  6. `l1_sparc` 가 OBJECT_MATCH(바이트, 재배치, 문자열은 가리키는 내용으로).
- 상태는 `OBJECT_MATCH`(`content` 이면 "place by content" 를 붙이고, COMMON 이 있으면 "COMMON allocation unverified" 를 붙임).

### 1075.3 실행과 예측
- 명세 `1075-p01.json`, 바탕 스테이지 `m3p1073-stage`(+ 파일 다섯 = 1169), 실행 `m6p1075-sparc-p01`(명령 10). 기록 `09_validation/reconstruction/m6-sparc-data-1075-20261222.json`(두 번, 바이트째 같음).
- 예측: 다섯 모두 맞음. `SCSIGlobals`·`libDriver_dma` 가 원본에만 있던 C 문자열 51 을 다 가짐. 다섯을 396 객체에 더하면 어느 객체도 갖지 않은 이름 232 → 215(17 = 1+2+3+11), 부르는데 정의 없는 이름 99 → 86.
- 회귀: `m6_sparc_set.py` 의 옛 종류 판정은 그대로여야 함(§1073 탐침을 다시 판정해 도구 해시만 다름).
- 앞 검증기 `verify1074.py` 의 예측 BAD: 마지막 결정 행, git 줄(17/19).

### 1075.4 하지 않는 것
07·스테이지 반영, 앞 기록 변경, 링크, 푸시. 이름 없는 구간의 임자.

### 1075.5 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 5)와 제 확인
| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 여섯 조건을 통과해도 재배치의 종류, 쓰이지 않는 문자열, 구간 밖의 정의 이름은 안 봄; 문자열은 내용으로만 견줌 | `l1_sparc.py` 의 `lit_check`·`compare`(문자열은 가리키는 내용만) | ✅ 채택: 재배치는 4 B 보통 것만, 비어 있지 않은 문자열은 모두 자료가 가리킴, 정의 이름은 모두 그 절 안이라는 조건을 더함. 같은 내용의 다른 주소는 가리지 못함(한계로 적음) |
| `judge()` 안의 갈래만으로는 모자람: `load()` 의 종류, `row_range()`·`grade()` 를 거치지 않을 것; 반영 도구는 `row` 와 `__text` 자리를 읽음 | `m6_sparc_set.py` 의 `load`·`judge`, `m6_sparc_adopt.py:404-420` | ✅ 채택: `judge_data` 로 따로 판정. 반영 도구는 반영하는 계획에서 고침 |
| `vers.c` 의 160 B 는 0xf00fa088 에 한 번; `objc_VERS_*` 의 자리와 앞뒤 0 | `facts.py` 출력, `verify1075.py` | ✅ 사실 |
| 232 → 215, 99 → 86 | `verify1075.py` 가 객체 396 + 5 에서 다시 셈 | ✅ 사실 |
| 표의 정수 값에 어긋남 없음 | 탐침 결과(바이트 차이 0) | ✅ 사실 |

### 1075.6 결과(2026-12-22) — 다섯 모두 맞음
- 실행 `m6p1075-sparc-p01`: 명령 10 상태 0, 경고 없음, 지문 앞 = 뒤 = §1018. 기록 `09_validation/reconstruction/m6-sparc-data-1075-20261222.json`(b801d77c; 두 번 바이트째 같음).

| 단위 | 상태 | 비고 |
|---|---|---|
| `SCSIGlobals` | OBJECT_MATCH | 07 글 그대로, 424 B, 문자열 포인터 50 |
| `libDriver_dma` | OBJECT_MATCH | 07 글 그대로, 56 B, 문자열 포인터 6; COMMON `_master_cpu` 의 할당은 확인 안 함 |
| `objc_globaldata` | OBJECT_MATCH | 07 글 그대로, 44 B, 함수 포인터 11 |
| `objc_vers` | OBJECT_MATCH | SPARC 글, 170 B |
| `libDriver_vers` | OBJECT_MATCH(자리는 내용으로) | SPARC 글, 160 B, 기호 없음 |

- 뒤 둘의 문자열은 원본에서 읽은 것이므로, 확인된 것은 배열 크기·정렬·절·이름뿐임. 자료뿐인 객체이므로 `-O` 수준과 `-fno-omit-frame-pointer` 는 바이트로 확인되지 않음.
- 객체 396 에 다섯을 더하면: 어느 객체도 갖지 않은 원본 이름 232 → 215, 부르는데 정의 없는 이름 99 → 86, 원본에만 있는 C 문자열 52 → 1(`Does not recognize selector %s`). 두 번 정의되는 이름과 새 이름은 없음. 열린 구간 28 가운데 다섯이 메워짐.
- 진행 중 고친 것: "쓰이지 않는 문자열" 검사가 SPARC 컴파일러의 8 B 정렬 채움을 빈 문자열로 세어 둘을 잘못 떨어뜨림 → 비어 있지 않은 문자열만 봄(시험 `test_data`; 바꾼 객체 다섯은 거절됨).
- 회귀: §1072·§1073 탐침과 §1073 반영을 지금 도구로 다시 판정해 `m6_sparc_set.py` 의 해시만 다름. 시험 출력 49 개 OK.
- 검증: `scratch/p1075/verify1075.py`(프로젝트 도구 없이) 12/12. 앞 검증기 `verify1074.py` 17/19(예측한 둘).
- **반영할 때**: `libDriver_vers`·`objc_vers` 는 SPARC 오버레이 `v183.34/sparc/src/{driverkit/libDriver/vers.c,objc-runtime/objc_vers.c}` 로 넣고, 나머지 셋은 07 의 글을 스테이지에 더함. `m6_sparc_adopt.py` 가 `data` 종류(행과 `__text` 가 없음)를 받도록 고쳐야 함. §1074 의 고지로 바뀐 `KernDeviceDescription.m` 도 같은 반영에서 스테이지에 들어감.
- **다음 제안(사용자 결정)**: `__IOCopyMemory`(84 B)와 `_objc_msgSend` 묶음(884 B)의 탐침을 먼저 하고, 맞은 것을 다섯과 함께 한 번에 반영(관문 한 벌이 약 1.2 GB 를 쓰므로 반영을 묶음).

## 1076. SPARC-M6-ASM-1 — D405: `__IOCopyMemory` 와 `_objc_msgSend` 묶음의 SPARC 탐침(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만)

### 1076.1 사실(python·capstone; `scratch/p1076/sdis.py`)
- `__IOCopyMemory` [0xf00c625c, 0xf00c62b0) 84 B(행 sparc-407, 처음과 끝이 정해짐). 인자 넷 가운데 셋을 0 과 견주고 `src == dst` 를 본 뒤 바이트마다 복사. 네 번째 인자(`copyUnitSize`)는 읽지 않음. x86 글(`rep movs`)과 다르고, Darwin 0.1 `driverkit-1/libDriver/ppc/memcpy.c` 의 동작과 같음.
- `_objc_msgSend`·`_objc_msgSendSuper`·`__objc_msgForward`·`_objc_msgSendv` [0xf00f1870, 0xf00f1be4) 884 B(행 sparc-475). Darwin 0.1 `objc/objc-msg-sparc.s` 의 명령 221 개(의사 명령을 풀어 셈)가 이름과 차례에서 모두 원본과 같음(피연산자는 컴파일해 봄).
- 이 어셈블리는 글 말고 `__OBJC,__meth_var_names`("forward::"), `__OBJC,__message_refs`(4 B), `__TEXT,__cstring`("Does not recognize selector %s")을 가짐. 원본: 참조 자리 0xf01419f8 → 0xf014f7b8 "forward::", 문자열 0xf00fd250(원본에 한 번; §1075 뒤 남는 원본에만 있는 C 문자열 하나가 이것임).

### 1076.2 글(D030·D047 의 꼴: 이 프로젝트 작성, 머리에 "nearly the same as Darwin 0.1 …")
- `scratch/p1076/texts/p01/src/driverkit/memcpy.c`: 새로 씀. 스테이지의 같은 경로(지금은 x86 글)를 바꿈(`disk_label.c` 의 SPARC 오버레이와 같은 방식).
- `scratch/p1076/texts/p01/src/objc-runtime/objc-msg-sparc.s`: Darwin 본문 그대로, 머리 주석만 바꿈(x86 `objc-msg-i386-lock.s` 와 같은 방식).
- `src/objc-runtime/objc-msg.s`: 07 의 글 그대로(`#elif defined (sparc)` 가 위 파일을 넣음).
- 옵션: x86 줄에서 `-arch sparc` 로만 바꾸고, `objc_msg` 는 이웃 단위들처럼 `-fno-omit-frame-pointer` 를 뺌(어셈블리라 바이트로는 가릴 수 없음).

### 1076.3 도구
- `m6_sparc_set.py` 에 단위 종류 `asm`(모듈 없음). `plain` 과 같은 길로 판정하되:
  1. 크기가 있는 `__OBJC` 절은 `__message_refs`(리터럴 포인터)와 `__meth_var_names`(C 문자열)만 허용. 그 밖의 `__OBJC` 절과 크기가 있는 `__DATA` 절은 거절.
  2. 세 리터럴 절의 비어 있지 않은 문자열과 포인터는 모두 다른 곳에서 가리켜져야 함(`l1_sparc` 는 가리키는 것의 내용만 봄).
  3. 규칙 F·J·K 로 올리지 않음(등급은 `OBJECT_MATCH` 아니면 거절).
- `memcpy` 는 `plain`.

### 1076.4 실행과 예측
- 명세 `1076-p01.json`, 바탕 `m3p1073-stage`(1164 + 새 파일 둘 = 1166, 하나 바꿈), 실행 `m6p1076-sparc-p01`(명령 4). 기록 `09_validation/reconstruction/m6-sparc-asm-1076-20261222.json`(두 번 같음).
- 예측: `objc_msg` OBJECT_MATCH(재배치까지). `memcpy` 는 `-O3` 의 루프 모양이 맞으면 OBJECT_MATCH, 아니면 본문 꼴을 바꾼 다음 반복을 함(까닭을 적음). §1075 의 다섯과 이 둘을 396 객체에 더하면 정의 없는 이름 86 에서 5(`__IOCopyMemory`, `_objc_msgSend`, `_objc_msgSendSuper`, `__objc_msgForward`, `_objc_msgSendv` 가운데 부르는 것)가 줄고, 원본에만 있는 C 문자열은 0.
- 회귀: §1075·§1073 탐침을 다시 판정해 도구 해시만 다름. 앞 검증기 `verify1075.py` 의 예측 BAD: 도구 해시(첫 줄), 마지막 결정 행, git 줄, 다시 판정 줄은 저장된 출력을 읽으므로 그대로(9/12 에서 11/12 사이가 아니라 정확히 9/12).

### 1076.5 하지 않는 것
07·스테이지 반영, 앞 기록 변경, 링크, 푸시.

### 1076.6 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 5)와 제 확인
| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 객체가 행보다 일찍 끝나도, 리터럴 절이 아예 없어도 통과할 수 있음; 포인터 칸의 재배치 종류는 안 봄 | `m6_sparc_set.py` 의 `judge()` 는 `글의 끝 > 행의 끝` 만 거절; `l1_sparc.compare` 는 리터럴 절을 건너뜀 | ✅ 채택: 글이 행을 꼭 채움, 행 안의 원본 이름 = 객체의 정의 이름, 포인터 칸마다 보통 32 비트 재배치 하나라는 조건을 더함(`asm_checks`). 리터럴 절이 없으면 글의 재배치가 맞을 수 없으므로 따로 요구하지 않음 |
| `load()` 의 종류와 등급을 고칠 것; 규칙 J 의 길은 따로 막을 것 | `load`·`judge` 의 `k is None` 갈래 | ✅ 채택: `asm` 은 규칙 F·J·K 에 들어가기 전에 돌려줌 |
| `lines()` 는 `x86-objc_msg` 행(`objc-msg.s`)을 받음 | 만든 명령 파일 | ✅ 사실 |
| 명령 221 개의 피연산자가 모두 같음 | 컴파일한 객체를 직접 링크해 884 B 비교(`verify1076.py`) | ✅ 사실 |
| `memcpy.c` 는 `-O3` 에서 다른 루프가 될 수 있음 | 컴파일 결과 84 B 모두 같음 | ❌ 일어나지 않음 |
| 1076.1–1076.4 의 수와 주소에 잘못 없음; 86 → 81 | python 으로 다시 셈(계획의 두 수 모두) | ✅ 사실 |

### 1076.7 결과(2026-12-22) — 둘 다 첫 반복에서 맞음
- 실행 `m6p1076-sparc-p01`: 명령 4 상태 0, 경고 없음, 지문 앞 = 뒤 = §1018. 기록 `09_validation/reconstruction/m6-sparc-asm-1076-20261222.json`(db79eeb9; 두 번 바이트째 같음).

| 단위 | 상태 | 비고 |
|---|---|---|
| `memcpy` | OBJECT_MATCH | 84 B, 재배치 없음, 모든 바이트가 같음 |
| `objc_msg` | OBJECT_MATCH | 884 B, 참조 20; 심볼과 리터럴의 원본 주소로 직접 링크하면 가림 없이 884 B 모두 같음 |

- 리터럴은 원본에 하나씩: "forward::" 0xf014f7b8, 그 포인터 0xf01419f8, "Does not recognize selector %s" 0xf00fd250.
- 어셈블리에는 최적화 옵션의 흔적이 없으므로 `objc_msg` 의 `-O` 와 `-fno-omit-frame-pointer` 유무는 바이트로 확인되지 않음. Darwin 의 SPARC 용 어셈블리가 이 원본과 같은 본문임이 확인됨.
- 객체 396 에 §1075 의 다섯과 이 둘을 더하면: 어느 객체도 갖지 않은 원본 이름 215 → 210, 부르는데 정의 없는 이름 86 → 81, 원본에만 있는 C 문자열 1 → 0.
- 회귀: §1072·§1073·§1075 탐침과 §1073 반영을 지금 도구로 다시 판정해 `m6_sparc_set.py` 의 해시만 다름. 시험 출력 49 개 OK(새 시험 `test_asm`: 바꾼 객체 여섯과 바꾼 명세 넷을 거절).
- 검증: `scratch/p1076/verify1076.py`(프로젝트 도구 없이) 14/14. 앞 검증기 `verify1075.py` 9/12(예측한 셋).
- **반영할 때(다음 제안, 사용자 결정)**: §1075 의 다섯과 함께 한 번에. SPARC 오버레이 넷 `v183.34/sparc/src/{driverkit/memcpy.c, driverkit/libDriver/vers.c, objc-runtime/objc_vers.c, objc-runtime/objc-msg-sparc.s}`, 07 의 글을 스테이지에 더하는 것 넷(`dma.c`, `SCSIGlobals.m`, `objc-globaldata.m`, `objc-msg.s`), §1074 의 `KernDeviceDescription.m`. `m6_sparc_adopt.py` 가 `data`·`asm` 종류를 받도록 고침. PROVENANCE·MODIFICATIONS 에 "nearly the same as Darwin 0.1 …"(D030·D047).
