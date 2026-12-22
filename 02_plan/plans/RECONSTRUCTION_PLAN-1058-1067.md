# 커널 소스 복원 작업계획 — 보관 §1058–1067

`02_plan/RECONSTRUCTION_PLAN.md` 의 §1058–1067(SPARC M4 의 끝과 M6: 연속 10회, 모두 D396: libDriver·objc-runtime 마흔넷의 탐침(§1058–§1061)과 SPARC 빌드 반영(§1062), 커널 `driverkit/`·`bsd/dev/`·`machdep/sparc/` 모듈 스물하나의 탐침(§1063–§1067))를 절 번호·내용 그대로 옮긴 보관본입니다(2026-12-22, D026 방식, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 본문은 `---` 아래부터입니다.

---

## 1058. SPARC-M6-8 — D396: `IODisplay`·`EventDriver`·`EventIO`·`IOEventSource`·`KeyMap` 의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 1회; 07 불변, 실기는 컴파일만)

### 1058.1 사실(python; `scratch/p1058/facts1058.py` → `_facts.out`)
- 대상(§1053 기록, 항목 모두 확인됨): `sparc-433` `IODisplay.m` 492 B(메서드 11), `sparc-434` `EventDriver.m` 11,068 B(메서드 37, 이름 없는 함수 1), `sparc-436` `EventIO.m` 800 B(모듈 기록 있음·메서드 0, C 함수 10), `sparc-437` `IOEventSource.m` 716 B(메서드 8), `sparc-438` `KeyMap.m` 4,480 B(메서드 12); 합 17,556 B. x86 실행 `s6l4-g2ba`, 명령 줄은 모두 `-O3`. x86 객체에 `__bss` 없음.
- `m3p1057-stage` 에 없는 것(x86 `-M` 기준) 14: `.m` 다섯, 07 머리 `driverkit/IODisplay.h`·`IODisplayPrivate.h`·`EventDriver.h`·`EventInput.h`·`KeyMap.h`, `bsd/dev/machine/ev_private.h`·`machine/event.h`, i386 의 `ev_private.h`·`event.h`. 다른 바이트의 머리 일곱은 모두 SPARC(또는 common) 덮어쓰기.
- SPARC 에서 달라지는 곳: `machine/ev_private.h`(07 authored, Darwin 0.1 과 거의 같음)는 `__ppc__`·`__i386__` 만 알고 나머지는 `#error`; `IODisplayPrivate.h` 는 `sparc` 이면 `<bsd/dev/sparc/ConsoleSupport.h>` 를 읽는데 그런 파일이 없음(§1043 의 SPARC `FBConsole.c`·`BasicConsole.c` 는 `<bsd/dev/i386/ConsoleSupport.h>` 를 직접 읽음); `machine/event.h`(SDK)는 `ARCH_INCLUDE` 로 고르고 `src/bsd/dev/sparc/event.h`(SDK)는 스테이지에 있음. 참조 나무에 SPARC 용 `ev_private.h` 는 없음(Darwin 은 i386·ppc 둘이고 둘은 가드 이름만 다름).

### 1058.2 시험 글(07 밖, `scratch/p1058/texts/pNN/`)
p01: `machine/ev_private.h` = 07 글 + `#elif defined (__sparc__)` 갈래; `sparc/ev_private.h` = 07 i386 글에서 가드 이름만 `_SPARC_DEV_EV_PRIVATE_`; `sparc/ConsoleSupport.h` = 07 i386 글. 머리 주석은 새로 씀(D030/D032 의 형제 파일과 같은 처지). 상수(대기 커서 시간·밝기 등)가 SPARC 에서 다르면 원본 바이트로만 고침.

### 1058.3 도구(새 `10_tools/reconstruction/m6_sparc_set.py` + 시험; 앞 도구 불변)
연속 진행을 위해 명세(JSON, `10_tools/reconstruction/m6_sparc_specs/<계획>-<반복>.json`)를 읽는 공용 탐침 도구.
- 명세: 바탕 스테이지와 매니페스트 해시, 더할 파일 {스테이지 경로: [원천, SHA]}(바탕에 있는 경로는 `replace` 로 밝힌 것만 바꿈), 단위(이름, 행, 종류, 모듈 이름, 줄의 변형: 맨 앞 `-I` 추가).
- `stage`·`cmd`: §1056 도구와 같은 규칙(명령 줄은 x86 표의 줄에서 `-arch` 와 출력 이름만 바꿈; `-M` 과 컴파일 둘씩).
- `compare`: §1054 `judge` 의 검사(머리·stderr·`-M` 의 목표와 스테이지 안 경로·모듈 이름·행 시작과 끝·절이 원본 절 안·밖 이름 한 번씩·클래스 표지·COMMON·메서드 배치)를 단위의 폴더와 모듈 이름을 받도록 옮겨 적고, `m6_sparc_g2p.grade` 와 §1056 의 규칙 F(`flow`·`rule_f`·`open_items`)를 그대로 불러 씀. 규칙 F 의 조건은 §1056.8 과 같고, `objc0`(메서드 없는 모듈)의 "methods: not placed" 만 `grade` 와 같이 뺌. `__bss` 가 있는 단위는 자리만 적고 bss 미확인으로 둠.
- 회귀: 이 도구로 §1056 의 두 단위와 §1054 의 다섯 단위를 다시 판정해 기록과 같은 상태가 나오는지 봄(시험).

### 1058.4 예측
`IODisplay`·`IOEventSource`·`KeyMap` 은 OBJECT_MATCH 나 L1_RESOLVED_MATCH. `EventDriver`·`EventIO` 는 `ev_private.h` 의 SPARC 상수나 `EventDriver.m` 의 아키텍처 차이로 첫 반복에서 다를 수 있음. 그러면 원본 명령어를 근거로 글을 고쳐 다시 돌리고, 글을 바꿀 때는 x86 객체가 그대로인지 봄.

### 1058.5 검증
독립 검증 `scratch/p1058/verify1058.py` + 앞 검증기 `verify1057.py`(예측 BAD 둘: D395 마지막·git → 20/22).

### 1058.6 하지 않는 것
07 변경, SPARC 빌드 반영(다음 회), 링크·부팅, 푸시.

### 1058.7 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 1 `__sparc__`·`sparc` 모두 정의됨; `machine/event.h` 는 `sparc/event.h` 를 고름; **`IODisplay.m` 이 읽는 `driverTypesPrivate.h` 가 `driverkit/sparc/driverTypesPrivate.h` 를 고르는데 스테이지에 없음** | `m0p792-abi2/out/_log/31.err` 의 `-Dsparc … -D__sparc__`(같은 줄에 `__BIG_ENDIAN__`·`__NATURAL_ALIGNMENT__` 도 있음); `machine/driverTypesPrivate.h` 의 `ARCH_INCLUDE` 줄과 스테이지 `sparc/` 폴더의 세 파일을 봄; `IODisplay.m:15` | ✅ — 시험 글에 최소 꼴(`driverTypes.h` 를 읽기만 함)을 더함. 1058.1 의 목록이 x86 `-M` 만 봐서 놓친 것은 제 잘못 |
| 2 원본 `EventDriver` 의 커서 100·클릭 30/3·밝기 16·대기 커서 상수·메시지 버퍼 512/5,120 은 i386 글과 맞음 | 직접 해독하지 않음; 컴파일한 객체와 원본의 바이트 비교가 정함 | ⏭️ |
| 3 `objc0` 는 규칙 F 의 조건에서도 `grade` 와 같이 거른 사유를 써야 함; `__data` 는 한 자리로 놓이고 바이트가 맞아야 함 | `m6_sparc_g3p.eligible` 이 거르기 전 사유와 견주는 것을 내가 씀 | ✅ 채택 |
| 4 행·합·14 | `_facts.out`·§1053 기록 | ✅ |

### 1058.8 첫 실행 `m6p1058-sparc-p01` 과 규칙 F 의 보완(고치기 전 계획)
- 실행 10 명령 상태 0, 지문 앞 = 뒤 = §1018. 다섯 모두 바이트·참조 차이 0. `IODisplay`·`EventIO`·`IOEventSource` OBJECT_MATCH, `KeyMap` L1_RESOLVED_MATCH. `EventDriver`(11,068 B)는 경고 두 개가 x86 때(`s6l4-g2ba` 의 `_log/19.err`)와 바이트째 같아 명세의 `warnings` 로 정확히 같은 글만 허용함. 남은 것은 짝 없는 HI22 다섯 가운데 셋을 규칙 F 가 못 풂.
- 셋(`scratch/show_sparc.py` 로 봄): 0x26d4·0x22b4 는 한 갈래가 `ret; restore`(81c7e008 81e80000)로 끝나 "해독하지 못한 명령"; 0x1524 는 소비자가 분기 쪽(0x157c)에 있고 떨어지는 쪽은 `call _objc_getClass` 가 먼저.
- **보완(규칙 F2, `m6_sparc_set.py` 안의 새 `flow`; §1056 도구는 그대로)**:
  1. 떨어진 갈래가 `ret`(0x81c7e008)와 그 지연 슬롯의 `restore`(op 2, op3 0x3d)로 끝나면: `restore` 가 rd 를 읽으면 그것도 "읽는 명령"(LO10 이 아니므로 뒤에서 거부됨); 아니면 rd 가 `%o0–%o7`·`%l0–%l7`(8–23)일 때만 죽은 것으로 보고 갈래를 끝냄(창이 버려짐). `%i`·`%g` 는 거부.
  2. `call` 과 그 지연 슬롯을 지난 뒤: rd 가 부르는 쪽이 지키지 않는 레지스터(`%g1–%g4`·`%o0–%o5`·`%o7`)면 갈래를 끝냄(소비자를 만났는지와 무관); `%l`·`%i`(16–31)면 `call` 다음 다음 명령에서 **계속 따라감**(앞 규칙은 소비자를 지나면 여기서 멈춰 뒤의 소비자를 놓칠 수 있었음 — 내 규칙의 허점); 그 밖(`%g5–%g7`·`%sp`)은 거부.
  3. 소비자가 하나 이상이어야 하는 조건, 모든 소비자가 같은 (절, V)·같은 U·같은 내용이라는 조건은 그대로.
- 건전함: x 는 명령 하나이고 원본과 객체에서 재배치 칸 밖이 같음. 소비자 하나가 확인되면 원본의 h 는 hi22(U) 이고, 다른 갈래에서 값이 `call` 의 쓰이지 않는 인수로 넘어가더라도 두 쪽의 값이 같음. 따라간 모든 갈래의 소비자가 V 를 확인하므로 다른 V 의 소비자는 남지 않음.
- 회귀: 앞에서 규칙 F 로 푼 곳(§1056 의 열 곳, `audio_mix` 다섯, `KeyMap` 넷)이 같은 소비자로 풀리는지 시험에 넣음.

### 1058.9 규칙 F2 의 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 1 호출된 잎 함수가 `%o1` 을 그대로 두면 `call` 뒤의 다른 LO10 독자를 놓침 → 일반 규칙으로는 불건전 | 이론상 맞음. `call` 에서 갈래를 끝내지 않고 뒤까지 따라가도록 바꿈: 다시 쓰이기 전의 LO10 독자는 거부, `%o0`·`%o1` 의 다른 독자(돌려받는 값)만 허용 | ✅ 채택(1058.8 의 2 를 고침) |
| 1 독자가 레지스터를 LO10 의 주소로 쓰는지(저장할 값이 아닌지) 봐야 함 | §1056 `flow`·`rule_f` 는 "그 자리에 LO10 이 있음" 만 봄 — 코드를 읽어 확인 | ✅ `address_reader` 추가 |
| 1 분기 앞의 다른 제어 이동(fbcc·cbcc·jmpl 등)도 거부 | §1056 코드는 Bicc·call 만 봄 | ✅ `leaves` |
| 1 `call; restore` 꼬리 부름, 지연 슬롯 안의 제어 이동 거부 | `regs` 가 해독하지 않으므로 거부됨; 제어 이동은 따로 거부 | ✅ |
| 2 `ret; restore` 뒤 `%o`·`%l` 은 죽음; `%l`·`%i` 는 `call` 을 넘어 살고 `%g1–4`·`%o0–5`·`%o7` 은 아님 | `next-gcc-2.7.2/config/sparc/sparc.h` 의 `CALL_USED_REGISTERS` 첫 두 줄(1)과 16–29(0) | ✅ |
| 3 세 자리의 독자 0x2700·0x2300·0x157c | `scratch/show_sparc.py` 출력, 규칙 F2 의 결과와 같음 | ✅ |
| 4 구조체를 돌려주는 `call` 은 `call+8` 이 `unimp`; 거부 | `m0p792-abi2/out/sparc_O_c_call.s` 의 `unimp 8` | ✅ |

### 1058.10 결과(2026-12-22; 07 불변)
- 스테이지 `m6p1058-p01-stage`(999 파일 = 984 + 15), 실행 `m6p1058-sparc-p01`(10 명령 상태 0, 지문 앞 = 뒤 = §1018), 기록 `09_validation/reconstruction/m6-sparc-g4-1058-20261222.json`(82d02af1). **다섯 모두 첫 반복에서 지지됨**: `IODisplay`·`EventIO`·`IOEventSource` OBJECT_MATCH, `EventDriver`(다섯 자리)·`KeyMap`(네 자리) L1_RESOLVED_MATCH(규칙 F2). `KeyMap` 밖의 넷은 COMMON 할당 미확인. 합 17,556 B.
- 새 SPARC 글 셋(`sparc/ev_private.h`·`sparc/ConsoleSupport.h`·`machine/ev_private.h` 의 갈래)은 i386 글 그대로로 맞음. `sparc/driverTypesPrivate.h` 는 선언이 없는 최소 꼴; 원본의 선언은 바이트로 알 수 없음.
- 도구 `m6_sparc_set.py`(명세 방식)와 시험 8: §1054 의 다섯·§1056 의 셋을 다시 판정해 기록과 같고, 규칙 F2 가 §1056 의 자리들과 §826 `audio_mix` 다섯에서 앞 규칙과 같은 결과.
- 검증: `scratch/p1058/verify1058.py`(도구 없이; 공용 `scratch/m6v.py`) 21/21, `verify1057.py` 20/22(예측대로).
- 제 잘못: 1058.1 이 x86 `-M` 만 보아 `sparc/driverTypesPrivate.h` 를 빠뜨림(codex 가 찾음); 규칙 F2 의 첫 초안이 `call` 뒤 독자를 놓칠 수 있었음.
- 반영은 디스크(회당 약 1.4 GB)를 아끼려고 몇 묶음을 모아 한 번에 합니다.

## 1059. SPARC-M6-9 — D396: libDriver 의 남은 파일 가운데 오디오를 뺀 열다섯의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 2회; 07 불변, 실기는 컴파일만)

### 1059.1 사실(python; `scratch/closure.py` → `scratch/p1059/cl.json`, `scratch/mkspec.py`)
- 대상(행의 범위 합 43,840 B): `kernelDiskMethods`(428)·`IOConfigTable`(405)·`IODisk`(408)·`IOLogicalDisk`(409)·`IODiskPartition`(410)·`volCheck`(411, 메서드 없는 모듈)·`IODevice`(404)·`IODeviceDescription`(412)·`IODirectDevice`(413)·`IOEthernet`(422)·`IOSCSIController`(427)·`SCSIDisk`(429)·`SCSIDiskPrivate`(430)·`SCSIGeneric`(432)·`EventInput`(435).
- 의존 파일은 호스트 전처리기를 SPARC 정의(`m0p792-abi2` 의 cc 기록)로 돌려 끝까지 좇음(분석용, 판정에 쓰지 않음; §1058 에서 x86 `-M` 만 보아 놓친 것의 대책). 바탕 `m6p1058-p01-stage` 에 더할 것 40(소스 15, 머리 25), 모두 07 글. 풀리지 않는 이름 0.
- 명령 줄은 x86 표의 줄 그대로에서 `-arch`·출력 이름만 바꿈(`-DMACH_USER_API`·`-UKERNEL_PRIVATE` 도 x86 대로).
- SPARC 갈래가 있는 곳: `IODirectDevice.m` 의 `#elif sparc`. `IODiskPartition.m`·`IOConfigTable.m`·`volCheck.m`·`SCSIDiskPrivate.m` 은 `i386` 조건만 있어 SPARC 에서는 그 밖의 갈래.

### 1059.2 방법
명세 `10_tools/reconstruction/m6_sparc_specs/1059-pNN.json`, 도구는 §1058 의 `m6_sparc_set.py` 그대로. p01 은 07 글을 바꾸지 않음. 다른 단위만 원본 명령어를 근거로 글을 고쳐(07 밖 `scratch/p1059/texts/`) 다음 반복에서 그 단위만 다시 컴파일함. 고친 글이 조건(`#if sparc`) 밖에 있으면 x86 객체가 그대로인지 반영 전에 봄. x86 과 같은 경고만 명세에 적음.

### 1059.3 예측
i386 조건이 없는 `kernelDiskMethods`·`IODisk`·`IOLogicalDisk`·`IODeviceDescription`·`IOEthernet`·`IOSCSIController`·`SCSIGeneric`·`EventInput`·`IODevice` 는 대부분 첫 반복에 맞고, `IOConfigTable`·`IODirectDevice`·`IODiskPartition`·`volCheck`·`SCSIDisk`·`SCSIDiskPrivate` 에서 다른 곳이 나올 수 있음.

### 1059.4 검증과 하지 않는 것
`scratch/p1059/verify1059.py`(공용 `scratch/m6v.py`) + `verify1058.py`. 07 변경, 빌드 반영, 푸시는 하지 않음.

### 1059.5 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 1 여섯 파일의 SPARC 갈래(`nil` 반환, `initSPARC`, 첫 라벨 0, 꺼내기 5 등)가 원본과 맞음 | 따로 해독하지 않음; p01 의 바이트 비교에서 `IOConfigTable`·`IODiskPartition`·`IODirectDevice`·`volCheck`·`SCSIDisk` 는 맞음. `SCSIDiskPrivate` 는 codex 가 보지 않은 `initResources` 에서 다름 | ⚖️ |
| 2 SPARC 판 머리가 따로 필요한 증거 없음 | p01 이 모두 컴파일됨; 다만 1059.6 의 스레드 수 | ⚖️ |
| 3 **`sparc-412`·`413` 의 시작은 표에 범위로만 있는데 도구가 하한과 정확히 같아야 한다고 봄** | `sparc-objects.tsv` 의 두 행(0xf00c8aa8–0xf00c8c58, 0xf00c911c–0xf00c9318), 원본 0xf00c8c58·0xf00c9318 이 `save` 로 시작 | ✅ 도구가 하한–상한 안인지를 보도록 고침(정확히 알려진 행은 그대로) |
| 3 `volCheck` 는 `objc0`, `__bss` 는 미확인으로 남음 | p01 결과 "text+data supported (rule F), bss unverified" | ✅ |

### 1059.6 p01 의 결과와 다른 곳
- 실행 `m6p1059-sparc-p01`: 30 명령 상태 0. 경고는 네 단위가 x86(`s6ln-g2ba`)과 줄째 같음. `SCSIDisk` 는 여섯 줄이 더 있음: SPARC 에서 `SCSIStructInlines.h:168`·`209` 의 자연 정렬 갈래가 `prototypes.h` 보다 먼저 `bcopy` 를 부르기 때문(글은 07 그대로) → 그 줄들을 명세에 적어 허용.
- 바이트가 다른 함수 셋:
  1. `-[IODisk setLogicalDisk:]`(0xf00c6744): 원본은 `_nextLogicalDisk` 가 0 일 때만 저장. Darwin 0.1 `IODisk.m` 의 `#else GROK_APPLE` 글과 같음; `|| (diskId == nil)` 은 x86 에만 있음(§313).
  2. `-[SCSIDisk(Private) initResources]`: 원본은 `cmp %l4, 0; ble` 로 스레드 하나(x86 은 여섯). Darwin 의 `initResources` 가 `#if defined(i386) || defined(hppa)` MAX, 아니면 `NUM_SD_THREADS_MIN`(1). 원본의 `_thread` 는 `[6^v]` 라 배열 크기는 그대로.
  3. `-[IOEthernet performLoopback:]`(0xf00cb8ec): 길이에 14 를 더하는 명령이 `if (nb)` 뒤에 있음.
- `IODevice`(둘)·`IOSCSIController`·`EventInput` 의 "refs differ" 여섯 쌍은 바이트가 같고, L1 의 짝짓기가 원인: `join_low` 는 LO10 을 바로 앞의 같은 레지스터 HI22 가운데 위 22 비트가 같은 것과 짝짓는데, 재배치 항목이 가진 전체 값 V 가 다름(예: 0x98c 의 LO10 V=0x1dfc 를 0x960 의 HI22 V=0x1df8 과 짝지음; 진짜 짝은 분기 지연 슬롯의 V=0x1dfc). 객체에서는 두 값의 위 비트가 같아 드러나지 않고, 원본에서는 두 글자가 1 KB 경계의 양쪽에 있어 다르게 보임.

### 1059.7 규칙 J(짝짓기 잘못; 코딩 전 계획)
L1 이 "differs" 로 적은 리터럴 HI22/LO10 이 모두 다음을 만족할 때만 그 "differs" 를 없는 것으로 봄:
1. 그 자리들이 정확히 `join_low` 의 쌍 가운데 내용이 다른 쌍의 lo·hi 자리들이고, 그런 쌍은 모두 lo 의 전체 (절, V) 와 hi 의 전체 (절, V) 가 다름(흩어진 재배치 없음).
2. 그런 쌍의 lo 는 규칙 F2 로 풀린(ok) 짝 없는 HI22 의 소비자에 들어 있음(F2 가 같은 V·같은 U·같은 내용·레지스터 흐름을 확인).
3. 그런 쌍의 hi 는 (절, V) 가 같은 lo 와의 다른 쌍이 하나 이상 있고 그 내용이 같음.
그 밖의 참조(밖 이름·절 참조)의 "differs" 가 하나라도 있으면 적용하지 않음. 뒤는 규칙 F2 와 같은 길로 등급을 매기며 이름은 `L1_RESOLVED_MATCH`(OBJECT_MATCH 로 세지 않음).

### 1059.8 규칙 J 의 codex 교차검토 판정과 규칙 K(코딩 전 계획)
- codex: 규칙 J 의 조건 3("같은 V 의 다른 쌍이 하나 있음")만으로는, 잘못 짝지어진 HI22 가 먹이는 **다른** LO10 의 진짜 차이를 가릴 수 있음(글자 셋·블록 다섯의 반례). 내 검증: `join_low` 가 글자 차례로만 짝짓는 것을 코드에서 확인, 반례는 이론상 성립(그런 객체는 HI22 와 LO10 의 V 가 다른 쌍을 실제로 이루어야 하므로 GCC 가 만들지는 않음) → ✅ 채택: 조건 3 을 "그 HI22 자신도 다음 명령부터 규칙 F2 의 흐름 추적으로 모든 소비자가 확인될 것, 그리고 문제의 lo 가 그 소비자에 없을 것" 으로 바꿈.
- p02 에서 `EventInput` 만 남음: `-detachEventSources` 의 LO10(0xb28)이 `mov %l0, %l2` 로 복사된 HI22 값(0xa90)을 `%l2` 로 읽어 L1 이 짝을 못 찾음.
- **규칙 K(짝 없는 LO10)**: 짝 없는 리터럴 LO10 L 마다, 전체 (절, V) 가 같고 흩어지지 않은 HI22 h 가 있어 다음이 성립하면 확인된 것으로 봄. h 는 제어 이동의 지연 슬롯 밖에 있고, h 의 값을 담은 레지스터 **집합**을 모든 갈래로 좇음: `or %g0, r, r2`(mov) 이면 r2 를 더하고, 다시 쓰이면 뺌. 집합의 레지스터는 `%l`·`%i`(16–29)만 허용(그 밖으로 복사되면 거부; 그래서 `call` 을 넘어 살아 있음). `ret; restore` 에서는 `%l` 만 버려지고, 집합에 `%i` 가 있거나 `restore` 가 읽으면 거부. `mov` 가 아닌 모든 독자는 그 레지스터를 LO10 의 주소로 쓰는 명령이어야 하고, 규칙 F 와 같이 모두 같은 (절, V)·같은 U·같은 내용이어야 하며, L 이 그 가운데 있어야 함.
- codex 판정(규칙 K): L 에 닿는 **모든** 길에서 그 레지스터가 h 의 값이어야 함(다른 갈래가 `%l2` 에 다른 값을 넣을 수 있음) → ✅ 채택: h 에서 앞으로만 좇지 않고, L 을 담은 함수의 입구(`save`)에서 모든 갈래를 걸으며 집합을 지니고, L 에 닿았을 때 주소 레지스터가 집합에 없는 길이 하나라도 있으면 거부.
- 규칙 F2·J·K 를 지난 단위의 등급 이름은 모두 `L1_RESOLVED_MATCH`(D189 대로 따로 셈).

### 1059.9 결과(2026-12-22; 07 불변)
- p02(`m6p1059-p02-stage` 1,039 파일, 실행 `m6p1059-sparc-p02` 30 명령 상태 0, 지문 앞 = 뒤 = §1018)에서 **열다섯 모두 지지됨**. 기록 `09_validation/reconstruction/m6-sparc-g5-1059-20261222.json`(ca3b60f5).
  - OBJECT_MATCH 여덟: `kernelDiskMethods`·`IOConfigTable`·`IODisk`·`IOLogicalDisk`·`IODeviceDescription`·`SCSIDisk`·`SCSIDiskPrivate`·`SCSIGeneric`.
  - L1_RESOLVED_MATCH 넷: `IODiskPartition`·`IODirectDevice`·`IOSCSIController`·`EventInput`(`EventInput` 은 규칙 F2·J·K 모두 씀).
  - 텍스트·자료 지지, `__bss` 미확인 셋: `volCheck`·`IODevice`·`IOEthernet`(반영 때 CBI 로 판정).
- 고친 글 셋(07 밖 `scratch/p1059/texts/p02/`): 1059.6 의 셋. `IOEthernet.m` 의 것은 조건 없이 고쳐 x86 객체가 그대로인지 반영 전에 보아야 함(다르면 `#if sparc`).
- 행 경계: 세 파일이 빈틈없이 이어짐: `volCheck` 끝 = `IODeviceDescription` 시작 0xf00c8c58, 그 끝 = `IODirectDevice` 시작 0xf00c91b4(codex 가 말한 0xf00c9318 은 첫 함수가 아님).
- 도구: `m6_sparc_set.py` 에 행 범위, 경고 줄의 실행 폴더 이름(`@R`), 규칙 J·K; 시험 11. 바뀐 도구로 §1058 을 다시 판정해 다섯 상태가 같음.
- 검증: `scratch/p1059/verify1059.py` 52/52, `verify1058.py` 19/21(커밋 전; 도구 해시와 git, 도구를 고친 까닭).
- 제 잘못: §1058 의 판정 도구가 행 시작을 하한으로만 보았고, 규칙 J·K 의 초안이 각각 불건전했음(codex 가 찾음).

## 1060. SPARC-M6-10 — D396: 오디오 파일 아홉의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 3회; 07 불변, 실기는 컴파일만)

### 1060.1 사실
- 대상: `IOAudio`(440)·`AudioChannel`(441)·`AudioStream`(442)·`InputStream`(443)·`OutputStream`(444)·`AudioCommand`(445)·`audio_kern_server`(446)·`audio_server`(447)·`snd_server`(448). 명령 줄은 x86 표대로(`-DMACH_USER_API`), 의존 파일은 `scratch/closure.py` 로 좇음(풀리지 않는 이름 0), 바탕은 `m6p1059-p02-stage`.
- SPARC 에서 갈라지는 곳: `IOAudio.m:14-21` 은 ppc·i386 밖이면 `#error` → 시험 글에 `#elif defined (sparc)` / `#import "kernserv/sparc/spl.h"`(SDK 머리, 스테이지에 있음) 갈래만 더함. `AudioStream.m` 이 직접 읽는 `kernserv/i386/us_timer.h` 는 `sparc/` 판과 바이트째 같음(`diff`). `AudioChannel.m` 은 `sparc` 갈래(밖 변수 여섯 `AudioIn_*`·`AudioOut_*`, `vac_flush`)를 이미 가짐. `AudioStream.m:414` 의 짝수 맞춤은 `sparc || hppa`.

### 1060.2 방법과 예측
도구·규칙은 §1059 와 같음(명세 `1060-pNN.json`). 첫 반복에 `InputStream`·`OutputStream`·`AudioCommand`·`audio_kern_server`·`audio_server`·`snd_server` 는 맞을 것으로, `AudioChannel`·`AudioStream`·`IOAudio` 는 갈래 때문에 다를 수 있다고 봄. 다른 곳은 원본 명령어로만 고침.

### 1060.3 검증과 하지 않는 것
`scratch/p1060/verify1060.py` + `verify1059.py`. 07 변경·반영·푸시 없음.

### 1060.4 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| `AudioChannel` 의 DMA 변수·`vac_flush`, `AudioStream` 의 짝수 맞춤이 원본과 맞음 | p04 의 바이트 비교: 두 파일 텍스트 차이 0 | ✅ |
| **`AudioStream` 의 `clearForMix:` 조건이 원본과 반대** | 07 글 그대로 컴파일한 객체가 4,604 B 모두 원본과 같음 | ❌ 틀림 |
| `IOAudio` 의 `getHandler:` 는 SPARC 갈래와 맞음, 앞쪽 `#error` 말고는 다른 곳을 말하지 않음 | `getHandler:` 는 맞음. 그러나 `_setParameter:toInt:forObject:` 에 다른 곳이 있었음(1060.5) | ⚖️ |

### 1060.5 결과(2026-12-22; 07 불변)
- 반복 넷(p01–p04), 실행마다 명령 상태 0, 지문 앞 = 뒤 = §1018. 기록 `09_validation/reconstruction/m6-sparc-g6-1060-20261222.json`(046b5cdf; p04, 단위 10).
- 앞 회에서 남겨 둔 `IOEthernetDebugger.m`(행 423–425; 424 는 `_en_reset`)을 p04 에 더함: 07 글의 `sparc` 갈래 그대로 맞음.
- OBJECT_MATCH 넷: `InputStream`·`AudioCommand`·`audio_server`·`snd_server`. L1_RESOLVED_MATCH 셋: `AudioChannel`·`AudioStream`·`OutputStream`. 텍스트·자료 지지, `__bss` 미확인 셋: `IOAudio`·`audio_kern_server`·`IOEthernetDebugger`.
- 다른 곳과 고침:
  1. `IOAudio`·`AudioChannel`·`AudioStream`·`InputStream`·`OutputStream` 은 큐 매크로가 공개 SDK 의 `kernserv/queue.h` 꼴(§1056 의 `SCSIDiskThread` 와 같음) → 맨 앞 `-I@R/src/public_sdk`.
  2. `IOAudio.m`: `kernserv/sparc/spl.h` 갈래, 그리고 `_setParameter:toInt:forObject:` 의 입력 쪽 `case NX_SoundDeviceInputGainRight` 이 SPARC 원본에는 없음(점프 표의 그 칸 0xf00d8c40 이 기본 갈래 0xf00d9048) → `#if !sparc`. 시험 글 `scratch/p1060/texts/p04/`.
  3. `IOAudio` 의 첫 정적 함수(112 B)가 주인 없던 행 `sparc-439` 이므로 시작은 0xf00d6a84(`KeyMap` 의 끝).
- `IOAudio` 의 경고 넷: 앞 둘은 x86 과 같고(줄 번호만 다름) 뒤 둘은 `sparc` 갈래의 `getHandler:` 대입.
- 도구: `row_from`(이어진 앞 행부터 시작하는 파일). 바뀐 도구로 §1058·§1059 를 다시 판정해 상태가 같음.
- 검증: `scratch/p1060/verify1060.py` 37/37, 앞 `verify1059.py` 는 1059 의 커밋 전 상태를 보므로 도구 해시와 git 두 줄만 BAD.
- 제 잘못: p03 의 주석에 점프 표 주소를 눈대중으로 잘못 적음(python 으로 다시 구해 고침).

## 1061. SPARC-M6-11 — D396: objc-runtime 열넷의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 4회; 07 불변, 실기는 컴파일만)

### 1061.1 사실
- 대상: 행 463–474·476·477 = `HashTable`·`List`·`Object`·`Protocol`·`except`·`hashtable`·`maptable`·`objc-class`·`objc-errors`·`objc-globaltext`·`objc-zone`·`objc-load`·`objc-runtime`·`objc-sel`. 어셈블리 `objc-msg.s`(475)와 자료만 있는 `objc-globaldata`·`objc_vers` 는 뺌. 원본 모듈 기록이 있는 것 여덟(그 가운데 넷은 메서드 0 → `objc0`), 없는 것 여섯(`plain`).
- 명령 줄은 x86 표대로 `-O`(libDriver 와 달리 `-O3` 가 아님). SPARC 에서 수준이 다른지는 바이트로 봄.
- 의존 파일은 `scratch/closure.py` 로 좇음(풀리지 않는 이름 0), 바탕 `m6p1060-p04-stage`.
- SPARC 에서 갈라질 수 있는 곳: `objc-config.h:19`(hppa·i386·m68k 만), `objc-class.m:1465-` 의 스레드 상태(hppa·i386·m68k 만), `objc-private.h:130`, `except.c`(hppa), `objc-runtime.m:914`(m68k).

### 1061.2 방법, 예측, 검증
도구·규칙은 앞 회와 같음(명세 `1061-pNN.json`). 예측: 작은 것은 첫 반복에 맞고, `objc-class`·`objc-runtime`·`except` 는 갈래 때문에 다를 수 있음. 검증 `scratch/p1061/verify1061.py` + `verify1060.py`. 07 변경·반영·푸시 없음.

### 1061.3 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| SPARC 커널은 스레드 상태 갈래가 필요 없음(`OBJC_COLLECTING_CACHE` 꺼짐), `except.c` 는 잠금 초기값 0·아래로 자라는 스택 갈래, `objc-runtime.m:914` 의 C 글은 꺼 둠 | p03 에서 세 파일이 07 글 그대로 원본과 같음 | ✅ |
| (말하지 않음) 컴파일 선택지의 차이 | p02 에서 드러남(1061.4) | 놓침 |

### 1061.4 결과(2026-12-22; 07 불변)
- p01 은 컴파일은 되었으나 `HashTable.o` 와 `hashtable.o` 가 대소문자만 달라 수집되지 않음(실행 `m6p1061-sparc-p01` 은 쓰지 않음; 도구가 이런 명세를 거부하도록 함). p02(x86 줄 그대로)는 둘만 맞음: 원본의 잎 함수가 `save` 없이 `retl` 로 끝남.
- **SPARC 의 objc-runtime 은 `-O` 이고 `-fno-omit-frame-pointer` 가 없음**: 그 선택지만 뺀 p03 에서 열넷 모두 지지됨. libDriver(`-O3 -fno-omit-frame-pointer`)·커널 C(D183)와 다른 선택지이며, 근거는 열네 파일의 바이트.
- 기록 `09_validation/reconstruction/m6-sparc-g7-1061-20261222.json`(c3d92cff): OBJECT_MATCH 아홉(`Object`·`Protocol`·`except`·`hashtable`·`objc-errors`·`objc-globaltext`·`objc-zone`·`objc-load`·`objc-sel`), L1_RESOLVED_MATCH 넷(`HashTable`·`List`·`maptable`·`objc-class`), bss 미확인 하나(`objc-runtime`). 글은 모두 07 그대로.
- 행 경계: 열네 파일이 0xf00ea1dc 부터 행 477 의 끝까지 이어지고 빈 곳은 `objc-msg.s`(행 475)뿐.
- 경고: `except`·`objc-class` 는 x86 과 같음; `hashtable` 은 x86 의 한 줄(544)이 SPARC 에서 없음.
- 검증: `scratch/p1061/verify1061.py` 50/50. 바뀐 도구(`out`·`drop`)로 §1058–§1060 을 다시 판정해 상태가 같음; 시험 13.

## 1062. SPARC-M6-12 — D396: §1058–§1061 의 마흔넷을 SPARC 빌드에 반영(코딩 전 계획, 2026-12-22; 연속 10회의 5회; 실기는 컴파일만)

### 1062.1 사실(python; `scratch/p1062/facts1062.py` → `_facts.out`)
- 단위: §1058 다섯 + §1059 열다섯 + §1060 열 + §1061 열넷 = 44. 앞 탐침의 상태: OBJECT_MATCH 24, L1_RESOLVED_MATCH 13, `__bss` 미확인 7.
- `m3p1057-cc` 의 객체 323 + 44: 두 번 정의 없음, 겹치는 정의 없음; 정의 없는 이름 221 → 172·376 → 327(풀린 것 70, 새로 생긴 것 21); COMMON 크기 충돌 없음, 새 이름 `__NXUncaughtExceptionHandler` 하나.
- 스테이지: `m3p1057-stage` 984 + 새 파일 123 = 1107, 앞 파일은 그대로. 123 의 원천: 07 에 이미 있는 것 115, 시험 글 여덟(고친 `.m` 넷, SPARC 전용 머리 넷).
- `__bss` 추론(`zerofill_sparc.analyse`): `volCheck` [0xf01330a0,0xf01330b4), `IODevice` [0xf0133030,0xf0133050), `IOEthernetDebugger` [0xf01330c8,0xf01330d8), `IOAudio` [0xf01330d8,0xf01330e0), `audio_kern_server` [0xf01330e0,0xf01330e4), `objc_runtime` [0xf0133ce8,0xf0133cf0) 여섯은 하나로 정해짐(검사 모두 참, 음성 대조 걸림). `IOEthernet`(4 B)은 도구가 `__text` 자리를 이름으로 얻지 못해 멈춤 → 탐침 판정의 자리(ObjC 기록에서 얻은 것)를 주어 같은 분석을 함. 예측: `generalFuncsPrivate` 의 끝 0xf01330c4 와 `IOEthernetDebugger` 의 앞 0xf01330c8 사이의 4 B.

### 1062.2 x86 확인(07 을 고치기 전)
고칠 `.m` 넷을 x86 줄(`s6ln-g2ba` 의 셋, `s6ln-g5a` 의 `IOAudio`)로 컴파일해, 받아들인 x86 객체와 절 머리·바이트·재배치·비디버그 기호가 같은지 봄(§1054 의 `IONetwork` 와 같은 견줌). 실행 `m6p1062-x86-a`·`-b`, 스테이지는 그 두 스테이지의 사본에서 글만 바꾼 것. 다르면 그 글을 `#if sparc` 로 감쌈.

### 1062.3 07 의 변경
1. `IODisk.m`·`Kernel/SCSIDiskPrivate.m`·`Kernel/IOEthernet.m`·`Kernel/IOAudio.m` = 탐침 글과 바이트째 같게. PROVENANCE 네 행(해시와 한 구절), MODIFICATIONS 네 행, `06_reconstruction/evidence/x86-*.md` 넷에 문단.
2. SPARC 전용 머리 넷은 `07_kernel/nextdev_private/`(git 밖)의 새 경로: `bsd/dev/sparc/ev_private.h`, `bsd/dev/sparc/ConsoleSupport.h`, `bsd/dev/sparc/machine/ev_private.h`(x86 스테이지가 읽는 `bsd/dev/machine/ev_private.h` 는 고치지 않음), `driverkit/sparc/driverTypesPrivate.h`. PROVENANCE·MODIFICATIONS 행 넷씩. 앞 셋은 Darwin 0.1 의 i386 글과 거의 같음을 적음(D030).

### 1062.4 도구
1. `stage_sparc.py --plan 1062`: 더할 파일은 표 파일 `stage_sparc_add/1062.json`({스테이지 경로: [07 원천, SHA]} 123 행)로 읽음. 고정 매니페스트 `m3p1057-stage`(3c27e288), `precheck_1062`(앞 파일 그대로 + 123, 파일마다 넷 → 492 항목). 관문 `sparc1057`(되돌린 나무에서 `--plan 1057` 스테이지) → 103.
2. `pre1062_tree.py` + `pre1062.json`: 07 의 여섯 글(`.m` 넷, 문서 둘)을 앞 바이트로 되돌리고 새 머리 넷을 뺌.
3. 반영 도구 `m6_sparc_adopt.py`(설정 파일 `m6_sparc_specs/1062-adopt.json`; 다음 반영에도 씀): 실행 `m3p1062-cc` = `m3p1057-cc` 의 644 줄(접두만 바꿈) + 명세 넷의 88 줄(출력 `V1062__M6__<이름>.o`). 명령 732·EXPECT 367.
   받아들임 조건: 고정 입력·기록·지문·무결성·명령 목록; 스테이지 = `m6p1061-p02-stage` 와 파일째 같음; 관문; 앞 323 객체가 `m3p1057-cc` 와 같음(폴더 이름이 든 ObjC 객체는 `canon`)과 로그; 44 는 탐침 객체와 `canon` 이 같고 이 실행에서 `m6_sparc_set.judge` 로 다시 판정해 앞 기록과 같음; bss 일곱은 `reference-inferred` 이고 알려진 자리와 서로 겹치지 않음 → CBI; 이름 셈 위와 같음; `__bss` 객체 40 → 47.
   장부: M6 ObjC 모듈 9/73 + 이번 모듈(모듈 기록 있는 파일만), 등급 따로 셈.

### 1062.5 회귀와 검증
관문 103; 앞 반영 비교(§1057)를 되돌린 나무에서 다시 돌려 도구 해시 밖이 같음; 시험(앞 40 + 새 둘). 검증 `scratch/p1062/verify1062.py` + `verify1061.py`. 푸시·링크·부팅 없음.

### 1062.6 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 1 07 의 글이 바뀌면 x86 관문과 `pre1055_tree` 의 문서 해시가 깨지고, 여섯 글을 되돌리고 새 머리 넷을 뺀 나무 안에서 돌리면 충분 | 관문 103 이 그 나무에서 모두 참; `verify1062.py` 가 나무의 여섯 글을 커밋 58f289be4 의 글과 견줌 | ✅ |
| 2 `sparc1057` 블록은 1057 블록 앞, 나무로 들어간 뒤 | `cmd_gates` 의 1055·1057 블록을 읽음; 실행 결과 참 | ✅ |
| 3 §1061 p02 와 p03 은 스테이지가 같아 선택지 차이를 스테이지로 못 잡음; 단위마다 실행·출력 이름·객체 해시를 견주고, 대소문자만 다른 출력 이름을 막고, bss 는 새 객체에서 음성 대조까지 다시, `IOEthernet` 의 자리는 ObjC 판정에서 | 명세·기록의 해시를 설정에 고정하고 `same_as`·`probe_ok`·`units` 의 소문자 검사·`infer` 로 넣음 | ✅ 채택 |

### 1062.7 결과(2026-12-22)
- **x86 확인에서 `IOEthernet.m` 의 탐침 글이 x86 바이트를 바꿈**(`__text` 크기는 같고 차례가 다름). 두 아키텍처를 함께 만족하는 한 글을 셋(`arg`·`argrev`·`inarg`) 시험했으나 없음 → `#if sparc` 로 나눔. 그 글로 SPARC 탐침을 다시 하고(`1062-p01`, 기록 `m6-sparc-g5b-1062-20261222.json` 75358958, 상태는 §1059 와 같음) x86 객체 넷이 모두 그대로임을 기록(`m6-sparc-x86-1062-20261222.json` 885735d9).
- 07: `.m` 넷, PROVENANCE 여덟 행·MODIFICATIONS 여덟 행·근거 문서 넷의 문단; SPARC 머리 넷은 `nextdev_private/`(로컬).
- 스테이지 `m3p1062-stage` 1107 파일·사전 검사 492/492·매니페스트 fe90aa7c; 관문 103 모두 참. 실행 `m3p1062-cc`: 732 명령 상태 0, 객체 367, 지문 앞 = 뒤 = §1018.
- 기록 `09_validation/reconstruction/m6-sparc-g47-adopt-1062-20261222.json`(b5d8b21a; 두 번 바이트째 같음) **받아들임**: 앞 323 객체는 319 가 바이트째, 4 가 실행 폴더 이름 밖에서 같음; 마흔넷 = OBJECT_MATCH 24, L1_RESOLVED_MATCH 13, CODE+BSS_INFERRED 1(`IOEthernetDebugger`), L1_RESOLVED+BSS_INFERRED 6(`volCheck`·`IODevice`·`IOEthernet`·`IOAudio`·`audio_kern_server`·`objc-runtime`).
- `IOEthernet` 의 `__bss` 는 예측대로 [0xf01330c4,0xf01330c8). `generalFuncsPrivate` 의 끝부터 `audio_kern_server` 까지 자리 넷이 텍스트 차례대로 빈틈없이 이어짐.
- 장부: **M6 ObjC 모듈 73 가운데 47(OBJECT_MATCH 24, L1_RESOLVED_MATCH 15, CBI 2, L1_RESOLVED+BSS_INFERRED 6), 남음 26**; 모듈 기록 없는 파일 여섯 OBJECT_MATCH; M6 바이트 13,164 + 138,484 = 151,648. M4·M5 그대로.
- 회귀: §1057 비교를 되돌린 나무에서 다시 돌려 `stage_sparc.py` 해시만 다름; 시험 출력 43 개 OK.
- 검증: `scratch/p1062/verify1062.py`(도구 없이) 23/23.
- 제 잘못: (1) 실행을 118 초 제한 안에서 기다리다 끊어, 남은 단계(기다림·수집·지문)를 `finish.sh` 로 이어 함(실기 실행은 영향 없음). (2) 첫 SPARC 꼴 시험은 입력 파일이 많아 실기 인수 한도에 걸림(`m6p1062-sparc-eth`, 쓰지 않음).
- 열린 것: COMMON 할당, 링크 때의 이름·절 차례, x86 전체 재빌드(글 넷이 더해짐; 객체 넷만 확인).

## 1063. SPARC-M6-13 — D396: 커널 `driverkit/`·`bsd/dev/` 의 절대 경로 모듈 열둘의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 6회; 07 불변, 실기는 컴파일만)

### 1063.1 사실
- 대상 행 231–243·245–247: `objc_support`·`autoconfCommon`·`KernLock`·`KernBus`·`KernBusMemory`·`KernBusInterrupt`·`KernDevice`·`KernDeviceDescription`·`KernStringList`·`driverServerXXX`·`SCSIDiskKern`·`SCSIGenericKern`. 행 241·243(주인 없음)의 기호(`_kern_IOMapLockShmem`·`_kern_IOUnMapLockShmem`·`_kern_IOMapSparcDeviceMemory`·`_kern_IOGetDeviceConfig`)는 07 `driverServerXXX.m` 의 `sparc` 갈래에 있음 → 이 파일은 행 240–243.
- `driverServerServer.c`(행 244)는 MIG 산출물이고 07 의 것은 `-arch i386` 으로 만든 것 → SPARC 는 `-arch sparc` 로 다시 만들어야 함. 이 절의 뒤 반복 또는 다음 회.
- 원본 모듈 이름은 절대 경로(`/private/Net/seaport/release/.sources/Sources6/mk_proj/mk-183.34/driverkit/…`). x86 은 실기의 심볼릭 링크로 재현했고(D033; `#line` 은 쓰지 않음) SPARC 접두의 링크는 사용자 작업(§1050).

### 1063.2 방법
- 스테이지 파일은 07 글 **끝에** `# <줄> "<원본 모듈 이름>"` 한 줄만 더한 탐침 글: 모듈 이름은 파일을 다 읽은 때의 이름에서 오므로(계획 296 의 진단) 앞쪽의 따옴표 include·경고·디버그 줄은 그대로. **탐침에만 쓰고 07 에는 넣지 않음**; 반영은 링크가 생긴 뒤 그 줄 없이 다시 컴파일해 판정함.
- `m6_sparc_set.py`: x86 표의 `@ABS/` 는 스테이지의 `src/src/` 로 바꿈. 선택지는 x86 표대로 `-O3 -fwritable-strings`(다르면 바이트로 정함).
- 바탕 `m3p1062-stage`, 의존 파일은 `closure.py`(풀리지 않는 이름 0). 글이 다르면 원본 바이트가 요구하는 만큼만 `scratch/p1063/texts/pNN/` 에서 고침.
- 검증 `verify1063.py` + `verify1062.py`.

### 1063.3 codex 교차검토(읽기 전용) 판정
순서를 어김(내 잘못): 첫 질문이 넓어 시간 초과가 났고, 좁힌 질문의 회신을 받기 전에 p01 을 컴파일함. p02 부터는 회신 뒤임.

| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| `kern_IOMapLockShmem`·`kern_IOUnMapLockShmem`·`kern_IOMapDeviceMemory`·`kern_IOMapSparcDeviceMemory` 는 07 의 sparc 갈래와 실행상 차이 없음 | p05 의 객체가 네 함수에서 원본 바이트와 같음 | ✅ |
| space ID 비트에 관한 주석이 식과 다름 | `driverServerXXX.m` 의 식 `phys & 0x0f`, 원본 0xf0090f94 `and %i2, 0xf`; 주석만 다르고 바이트에 영향 없음 | ✅(고치지 않음) |
| `kern_IOGetDeviceConfig` 는 비교하지 않음 | sparc 갈래에 있고(파일의 820 행 뒤) p05 에서 원본과 같음 | ⏭️ |

### 1063.4 결과(2026-12-22; 07 불변)
- p01 은 `cache_spec_t` 가, p02 는 `IOSPARCInterruptList` 등이 SPARC 에 선언되지 않아 일부가 컴파일되지 않음(두 실행은 수집되지 않아 쓰지 않음). p03 부터 모두 컴파일됨.
- **수준은 `-O2`**: x86 표의 `-O3` 로는(p03) 아홉이 다름(정적 함수·앞선 함수가 인라인됨). `-O2` 로(p04) 열이 지지됨. libDriver 의 `-O3`, objc-runtime 의 `-O` 와 다름. `-O` 는 해 보지 않음.
- 원본 바이트가 요구한 글의 차이 넷(p05; 07 에는 아직 넣지 않음):
  1. `machdep/sparc/pmap.h` 에 `cache_spec_t`(0·1·2; 원본 0xf0090958–0xf0090964 이 넘기는 값, 이름은 i386 과 같은 Darwin 의 것).
  2. `driverkit/sparc/driverTypesPrivate.h` 에 `IO_NUM_SPARC_INTERRUPTS` 128·`IO_NUM_SPARC_MEMORY_RANGES` 16(원본 0xf0091014·0xf009109c 의 비교값)과 두 배열형. 이름은 07 글이 쓰는 것.
  3. `driverServerXXX.m`: EISA 함수 다섯(`_kern_IOGetEISADeviceConfig` … `_kern_dev_map_port_com`)이 SPARC 원본에도 있음(0xf009053c–0xf009093c, 1,024 B) → `#ifdef i386` 를 `#if defined(i386) || defined(sparc)` 로.
  4. `SCSIDiskKern.m`: `sdread`·`sdwrite` 의 `sll` 자리가 `SCSIDisk_dev` 의 요소가 구조체일 때만 원본과 같음(꼴 여섯을 따로 비교, 실행 `m6p1063-sparc-sd`). 머리글에 이미 있는 `SCSIDisk_dev_t`(`struct buf *physbuf`)를 씀. x86 객체가 그대로인지는 반영할 때 확인해야 함.
- 기록 `09_validation/reconstruction/m6-sparc-g8-1063-20261222.json`(0e45279f): OBJECT_MATCH 다섯(`objc_support`·`KernLock`·`KernBusInterrupt`·`KernStringList`·`driverServerXXX`), L1_RESOLVED_MATCH 셋(`KernBusMemory`·`KernDevice`·`KernDeviceDescription`), bss 미확인 넷(`autoconfCommon`; 규칙 F `KernBus`·`SCSIDiskKern`·`SCSIGenericKern`). 25,952 B.
- 행 경계: 열이 0xf008c328 부터 0xf0091118 까지 이어짐 → `driverServerServer` 는 [0xf0091118, 0xf0091f3c); 뒤의 둘은 0xf00936ac 까지.
- 경고: 네 파일의 줄이 x86 과 접두만 다르고 같음.
- 도구 `m6_sparc_set.py`: `@ABS/`, `swap`(선택지 바꿈), `class`(파일 이름과 다른 클래스의 표지; `KernBusMemory` 의 첫 판정은 이 가정이 틀려 거부된 것). 시험 14. §1058–§1062 의 다섯 명세를 다시 판정해 상태가 같음.
- 한계: 탐침 글은 모듈 이름을 끝줄로 맞춤. 반영은 SPARC 접두의 링크(사용자 작업)가 생긴 뒤이며 원장은 그대로 47/73.
- 검증: `scratch/p1063/verify1063.py` 47/47. 앞 검증기 `verify1062.py` 20/23: 두 기록의 도구 해시(바뀐 `m6_sparc_set.py` 하나)와 커밋 뒤의 git 상태.

## 1064. SPARC-M6-14 — D396: `driverServerServer`(SPARC MIG 판)와 `sparc/` 상대 경로 모듈 둘의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 7회; 07 불변, 실기는 컴파일만)

### 1064.1 사실
- 행 244 `driverServerServer`: §1063 의 경계로 [0xf0091118, 0xf0091f3c). 원본의 루틴 표 0xf0112304 는 39칸, 채워진 것은 2718–2727·2730–2738 로 `driverServer.defs` 의 `sparc` 갈래와 같음. SPARC MIG 산출물은 §812 의 실행 `m3p812-mig4` 에 이미 있음(`-arch sparc`, 선택지는 x86 산출물과 같음) → 실기에서 다시 만들지 않음. 이 글은 `IOSPARCMemoryRange` 형이 필요함.
- 행 459 `sparc/IOSPARCDirectDevice.m`(56 B): 범주 둘. `SPARCPrivate` = `initSPARC`(`IOMalloc(4)`, 첫 낱말에 3)·`freeSPARC`(`IOFree(…, 4)`), 둘 다 self 를 돌려줌; `IOSPARCDirectDevice` 는 메서드 없음. 3 은 07 `IODirectDevicePrivate.h` 의 열거 `SPARC`.
- 행 460 `sparc/IOSPARCDeviceDescription.m`(32 B): 클래스 `IOSPARCDeviceDescription : IODeviceDescription`, `getDeviceInfo`(+0x24 를 읽음)·`setDeviceInfo:`(+0x24 에 씀, self). 선언은 SDK `driverkit/sparc/IOSPARCDeviceDescription.h` 와 같음(+0x20 `_sparc_private`, +0x24 `_device_info`).
- 참조: 같은 모양의 Darwin 0.1 `libDriver/ppc/IOPPCDirectDevice.m`. SPARC 판은 참조 나무에 없음.

### 1064.2 방법
- 글: MIG 산출물은 그대로. 두 `.m` 은 원본 바이트와 SDK 선언에서 새로 적음(D024/D030; 첫째는 Darwin 의 PPC 판과 거의 같다고 머리에 적음). `scratch/p1064/texts/p01/` 에만 둠. `driverTypesPrivate.h` 에 `IOSPARCMemoryRange` 를 더함.
- 명령 줄: `driverServerServer` 는 x86 줄의 `-O3` 을 `-O2` 로(§1063). 두 모듈은 x86 행이 없으므로 같은 폴더 계열의 `IODirectDevice` 줄(`-O3`)에서 이름만 바꿈(도구에 `like` 칸).
- 예측: 셋 다 첫 반복에 지지됨. 검증 `verify1064.py` + `verify1063.py`.

### 1064.3 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| MIG 산출물의 `_X_IOGetDeviceConfig`·`_X_IOMapSparcDeviceMemory`·`driverServer_server` 는 원본과 구조 차이 없음 | p01 의 객체가 원본 바이트와 같음 | ✅ |
| 형 셋(`IOSPARCMemoryRange`·`IOSPARCInterruptList`·`IOSPARCMemoryMap`)이 07 의 머리글에 없고, 계획은 하나만 더하므로 부족함 | 07 의 머리글에는 셋 다 없음(맞음). 배열형 둘은 §1063 의 탐침 글과 바탕 스테이지 `m6p1063-p05-stage` 에 이미 있음(`scratch/p1063/texts/p03/…/driverTypesPrivate.h`) → 더할 것은 하나 | ⚖️ |

### 1064.4 결과(2026-12-22; 07 불변)
- 예측대로 첫 반복 p01 에서 셋 다 OBJECT_MATCH: `driverServerServer`(글 3,620 B·자료 344 B, 0xf0091118), `IOSPARCDirectDevice`(56 B), `IOSPARCDeviceDescription`(32 B). 기록 `09_validation/reconstruction/m6-sparc-g9-1064-20261222.json`(d152a485).
- 행 231–247 은 §1063 과 합해 0xf008c328 부터 0xf00936ac 까지 빈 곳 없이 이어짐.
- 경고: `driverServerServer` 의 `convert_port_to_dev` 넷(x86 산출물과 같은 종류), `IOSPARCDeviceDescription` 의 "method definition … not found" 아홉과 "incomplete implementation"(SDK 머리글이 선언한 메서드를 원본도 구현하지 않음: 원본 메서드 목록은 둘뿐). 명세에 줄 그대로 적음.
- 수준: `driverServerServer` 는 `-O2`, 두 모듈은 libDriver 와 같은 `-O3`. 두 모듈은 부를 곳이 없는 작은 함수라 수준을 가르는 증거는 아님.
- 도구: `like`(x86 행이 없는 단위가 다른 단위의 줄을 빌림). 시험 15. §1058–§1063 의 여섯 명세를 다시 판정해 상태가 같음.
- `driverServerServer` 와 §1063 의 `objc_support` 는 모듈 기록이 없어 링크 없이도 반영할 수 있음. 반영은 `SPARCFrameBufferDisplay` 와 함께 다음 반영 회에서.
- 검증: `scratch/p1064/verify1064.py` 20/20(처음 18/20: 독립 검증기가 `표 - 2700×4` 꼴 참조의 자리를 32비트로 접지 않은 것과, 외부 참조가 없는 파일을 거부한 것; 검증기 쪽을 고침). 앞 검증기 `verify1063.py` 45/47: 바뀐 도구의 해시와 커밋 뒤의 git 상태.

## 1065. SPARC-M6-15 — D396: `bsd/dev/sparc/` 의 이벤트 원천 셋의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 8회; 07 불변, 실기는 컴파일만)

### 1065.1 사실
- 대상: 행 381 `EventSrcPCKeyboard`(4,060 B), 382 `EventSrcPCPointer`(2,136 B), 383–385 `PCPointer`(532 B, 0xf00c09c8–0xf00c0bdc). 07 에 같은 이름의 i386 글이 있음(D030/D032). 원본 모듈 이름은 절대 경로 `…/bsd/dev/sparc/<이름>.m` → §1063 의 끝줄 방식.
- 원본 ObjC 기록(`scratch/objcdump.py`)의 차이:
  - `EventSrcPCKeyboard`: 메서드 27 과 필드가 i386 과 같은 차례.
  - `EventSrcPCPointer`(396 B): 필드 `deviceLock`·`pointerDevice`·`lastPointerEvent`(unsigned)·`resolution`·`buttonMode`·`pointerScaling`. i386 의 `lastTimestamp`·`resScaling`·`dxRemainder`·`dyRemainder`·`inverted` 와 `setResolution:`·`setInverted:` 이 없음.
  - `PCPointer`(300 B): 필드 `target` 하나, `getIntValues`·`setIntValues`·`getInverted` 없음. `probe:` 가 `sprintf`·`setName:` 을 부름(i386 글에는 주석으로 남아 있음).
  - 이벤트 구조의 비트는 `b6 b1 b1 b8 b8`(i386 글은 `b1 b1 b6 b8 b8`).
- 바이트에서 읽은 `EventSrcPCPointer` 의 다른 본문:
  - `dispatchPointerEvent:`: 0x1000000 비트 → `EV_LB`(4), 0x2000000 비트 → `EV_RB`(1). `time = timeStamp >> 24`; `dt` 는 `lastPointerEvent` 가 0 이면 2, 아니면 `time - lastPointerEvent`. `dt <= 1` 이고 정적 정수(0xf0120cc8)가 0 이 아니면 그것을 0 으로 하고 잠금을 풀고 돌아감; 아니면 1 을 더함. 그 뒤 `scalePointerInX:…`, `lastPointerEvent = time`, 단추 처리는 i386 과 같음.
  - `scalePointerInX:…`: `dt == 0` 이면 2. `velocity = delta * 62 / (res * dt)`. 첫 문턱을 넘을 때만 표를 찾아 `*dxp = dx * scale`, `*dyp = dy * scale`.

### 1065.2 방법
- 글: i386 글에서 원본이 요구하는 차이만 고친 SPARC 판(`scratch/p1065/texts/pNN/src/bsd/dev/sparc/`)과 SPARC 머리글(`nextdev_private/bsd/dev/sparc/` 에 놓일 것). 명령 줄은 x86 행의 줄에서 폴더 이름만 바꿈(`like` 의 확장), 수준은 §1063 처럼 `-O2` 에서 시작.
- 예측: `PCPointer` 는 첫 반복에 맞음, `EventSrcPCPointer`·`EventSrcPCKeyboard` 는 몇 번 고쳐야 함.
- 검증 `verify1065.py` + `verify1064.py`.

### 1065.3 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| `over:` 는 `dt`, `lastPointerEvent` 가 0 이면 2; `time` 은 첫 이벤트에서도 `timeStamp >> 24` 의 아래 낱말 | 1065.1 의 해석과 같고, 그 해석으로 적은 p02 의 객체가 원본 바이트와 같음 | ✅ |
| 배율은 부호 없는 나눗셈이고 첫 문턱과 같으면 배율을 하지 않음 | 같은 까닭 | ✅ |

### 1065.4 결과(2026-12-22; 07 불변)
- p01: `PCPointer` 지지. `EventSrcPCPointer` 는 메서드 하나(배율을 변수에 담지 않고 표를 두 번 읽음), `EventSrcPCKeyboard` 는 키 코드·기본 키맵·`_wserver_on` 만 다름.
- p02: 셋 다 지지. 기록 `09_validation/reconstruction/m6-sparc-g10-1065-20261222.json`(9a691271): L1_RESOLVED_MATCH 둘(`EventSrcPCKeyboard` 4,060 B·`EventSrcPCPointer` 2,136 B), `PCPointer`(532 B) 는 bss 미확인.
- `EventSrcPCKeyboard` 의 SPARC 차이: 키 코드 0x63·0x6e shift, 0x4c control, 0x13 alt, 0x78·0x7a command; 이름 `TYPE5Keyboard0`; 전역 `_wserver_on`(0xf0120aec, `__data`)을 `becomeOwner:` 에서 1, `relinquishOwnership:` 에서 0 으로 함.
- 기본 키맵: 원본 0xf00f8e90 의 858 B 를 i386 키맵 파일의 형식대로 푼 것(키 128, 특수 키 9; 풀어서 858 B 가 정확히 끝남)을 C 로 씀(`scratch/p1065/mk2.py`). 원본 파일 이름은 모름.
- 새로 적은 글: `bsd/dev/sparc/` 의 `.m` 셋·`PCKeymap.c`·머리글 셋(`PCPointer.h`·`PCPointerDefs.h`·`EventSrcPCPointer.h`). `EventSrcPCKeyboard.h`·`PCKeyboardDefs.h`·`kbd_entries.h` 는 i386 것을 그대로 씀(필드가 같음).
- 수준은 `-O2`(§1063 과 같음; 다른 수준은 해 보지 않음). 경고는 `EventSrcPCKeyboard` 의 열 줄로 x86 과 접두만 다름.
- 도구: `source`(같은 이름의 SPARC 파일). 시험 16. §1058–§1064 의 일곱 명세를 다시 판정해 상태가 같음.
- 반영은 SPARC 접두의 링크 뒤.
- 검증: `scratch/p1065/verify1065.py` 20/20. 앞 검증기 `verify1064.py` 18/20: 바뀐 도구의 해시와 커밋 뒤의 git 상태.

## 1066. SPARC-M6-16 — D396: `driverkit/sparc/` 의 세 모듈의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 9회; 07 불변, 실기는 컴파일만)

### 1066.1 사실
- 대상: 0xf00c2f04–0xf00c4620 의 연속 5,916 B. `autoconf_sparc`(행 397–398, 3,460 B), `SPARCKernBus`(행 399–402, 1,792 B), `SPARCKernDeviceDescription`(행 403, 664 B). 바로 앞 0xf00c2eec–0xf00c2f04 는 이미 반영한 `ledma.c` 의 `_debugger_le_init`.
- 대응 글: `autoconf_i386.m`(07, D030), Darwin 의 `autoconf_ppc.m`(`Dynamic` 키·`autoConfigTables`·내장 버스), `PPCKernBus.m`. `SPARCKernDeviceDescription` 에 대응하는 글은 없음.
- `autoconf_sparc` 가 i386 과 다른 점(바이트): 수를 읽는 함수(`KernDeviceDescription.m` 의 `parsenum` 과 같은 모양), 언제나 1 을 돌려주는 판 검사, 버스 이름은 `Bus Type` + `KernBus`, `Dynamic`·`Prom Name`·`Instance` 키, `findDeviceinfoForDevice(이름, 번호)` 와 `addDeviceInfo:`·`setDeviceInfo:`, `my_audio_config`.
- `__data` 0xf0121450–0xf012e578 의 53,544 B 는 `_static_KERNBOOTSTRUCT`: Darwin 의 `machdep/ppc/kernBootStruct.h` 와 필드 자리가 거의 같고(0xa4 에 낱말 하나가 더 있음), 0x1128 에 기본 설정표 11 개(2,228 B). 어느 파일의 것인지는 바이트로 정할 수 없음; Darwin 의 `autoconf_ppc.m` 이 내장 설정표를 같은 파일에 두므로 `autoconf_sparc.m` 에 둠.

### 1066.2 방법
- 글과 머리글은 `scratch/p1066/texts/pNN/`, 수준은 §1063·§1065 와 같은 `-O2`, 모듈 이름은 끝줄 방식. `SPARCKernBus`·`SPARCKernDeviceDescription` 은 x86 행이 없으므로 `KernBus` 의 줄을 `like` 로 씀.
- 예측: `SPARCKernDeviceDescription` 이 먼저 맞고, `autoconf_sparc` 는 몇 번 고쳐야 함.
- 검증 `verify1066.py` + `verify1065.py`.

### 1066.3 codex 교차검토(컴파일 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| `checkSharedIrqLevels` 의 증가는 바이트 단위 | 0xf00c3f98 의 `ldub`·`stb`; 글의 형이 `unsigned char *` | ✅(글과 같음) |
| `_deviceHandler` 는 첫 잠금 호출의 지연 슬롯에서 읽고, 목록 포인터는 개수가 0 이어도 읽음 | 0xf00c4310 의 명령 차례; 글이 그렇게 적힘 | ✅(글과 같음) |
| `isIRQ` 는 이른 반환 뒤에 다시 불림 | 0xf00c43ac 의 두 번째 `call local` | ✅(글과 같음) |

세 해석이 틀렸다는 지적은 없었고, 두 모듈은 첫 반복에 원본과 같음.

### 1066.4 결과(2026-12-22; 07 불변)
- p01: `SPARCKernBus`·`SPARCKernDeviceDescription` 지지, `autoconf_sparc` 는 `_configureDriver` 만 다름. p02: 선언 차례. p03: 내 오독을 고침(`Prom Name` 이 없으면 pseudo 로 봄; 분기의 목적지가 `mov 1`). 남은 차이는 레지스터 둘의 맞바꿈.
- 진단 실행 `m6p1066-sparc-d01`·`d02`(`-dl`): 두 변수의 우선순위가 1904 대 1898. 조건문을 `if … else if …` 로 나눈 두 형식(w1·w2)이 모두 같은 바이트; w1 을 고름. 어느 형식이 원래 글인지는 정할 수 없음.
- p04: 셋 다 지지. 기록 `09_validation/reconstruction/m6-sparc-g11-1066-20261222.json`(4b1a65a5): `autoconf_sparc` L1_RESOLVED_MATCH(3,460 B, `__data` 54,565 B), `SPARCKernBus` 는 bss 4 B 미확인(1,792 B), `SPARCKernDeviceDescription` OBJECT_MATCH(664 B).
- 새 머리글: `driverkit/sparc/SPARCKernBus.h`·`SPARCKernDeviceDescription.h`·`machdep/sparc/kernBootStruct.h`(필드 이름 일부는 잠정). 이미 반영한 `sparc_init.c` 는 같은 자료를 `struct kernboot` 로 봄(그대로 둠).
- `static_KERNBOOTSTRUCT` 의 53,544 B 는 원본 바이트와 같으나, 이 파일이 그것을 정의한다는 것은 확인되지 않음(1066.1).
- `parsenum` 은 `KernDeviceDescription.m` 의 글 그대로이고 BSD 의 `strtoul` 에서 온 것; 반영할 때 고지를 판단해야 함(D017, 사용자).
- 수준은 `-O2`(다른 수준은 해 보지 않음). 경고는 `autoconf_sparc` 의 두 줄(`parsenum` 의 `const`).
- 도구: `like` 가 폴더 이름이 있는 줄도 받음. 시험 17. 앞의 여덟 명세를 다시 판정해 상태가 같음.
- 반영은 SPARC 접두의 링크 뒤.
- 검증: `scratch/p1066/verify1066.py` 20/20. 앞 검증기 `verify1065.py` 18/20: 바뀐 도구의 해시와 커밋 뒤의 git 상태.

## 1067. SPARC-M6-17 — D396: `swapgeneric`·`kmGraphics` 의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 10회; 07 불변, 실기는 컴파일만)

### 1067.1 사실
- `swapgeneric`: 행 333 은 `_setconf`(0xf00a6f40)부터지만 파일은 앞 행의 `_getDefaultRoot`(0xf00a6e5c)부터임: 그 문자열 `getDefaultRoot: invalid boot struct`(0xf011b130)가 이 파일의 `__data` 안(표 `genericconf` 0xf011b108 의 바로 뒤, `setconf` 의 문자열 앞)에 있음. 0xf00a6e5c–0xf00a7620, 1,988 B.
- i386 글(07, Darwin 의 글과 고지)과 다른 점: 부팅 구조의 검사와 SCSI 디스크 찾기가 `getDefaultRoot()` 에 있음; 표는 `sd`·`en` 둘; `name[3]` 이 `*` 이면 `name[4]` 를 씀; 찾지 못했을 때의 문구; 마지막 `printf` 없음; `initrootnet` 이 `gc` 가 네트워크가 아니면 표를 훑어 `path_findnodebyname` 을 부르고 그 값을 쓰지 않음.
- `kmGraphics`: 0xf00bd880–0xf00bdce4, 1,124 B. i386 글과 다른 점: `kmLocalizeString` 없음; 패널 자리 410·328(1120×832 화면의 가운데는 404·328).
- **§1066 의 내 잘못**: `getDefaultRoot` 는 0xa4 를 `KERNBOOTMAGIC` 과 견주고 0xaf(0xac 의 아래 바이트)를 씀 → `magicCookie` 는 0xa4, `rootdev` 는 0xac(i386 과 같음)이고, `kernBootStruct.h` 의 0xa4·0xa8 필드 이름이 바뀌어 있음. 바이트에는 영향 없음. 초기값은 0xa4 가 3, 0xa8 이 `KERNBOOTMAGIC`.

### 1067.2 방법
- 글은 `scratch/p1067/texts/pNN/`, 수준 `-O2`, 끝줄 방식. 고친 머리글로 `autoconf_sparc` 도 다시 컴파일해 상태가 그대로인지 봄.
- 회차 뒤의 정리: 끝난 계획 §1043–§1067 의 보관, HANDOFF·메모리 갱신.
- 검증 `verify1067.py` + `verify1066.py`.

### 1067.3 codex 교차검토(컴파일 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 두 메서드의 값을 8 비트로 줄여 견주고, 바깥 조건도 줄인 값을 씀; 첫 찾기가 실패하면 `%l2` 를 초기화 없이 읽음 | 0xf00a6e5c 의 `and …, 0xff` 와 되돌이 조건; 글이 `unsigned char` 변수이고 초기화가 없음 | ✅(글과 같음) |
| 표를 훑은 뒤 `cp` 는 끝 항목이고 그 빈 이름의 첫 바이트를 읽음 | 0xf00a7470 의 고리 뒤 `ldub [%o0]`; 글이 같은 동작 | ✅(원본의 결함을 그대로 둠) |

### 1067.4 결과(2026-12-22; 07 불변)
- p01: 다른 것은 `setconf` 의 `root on` 문구 자리(물어본 이름에도 찍음)와 `kmGraphics` 의 곱셈 순서뿐. p02: 둘 다 지지.
- 기록 `09_validation/reconstruction/m6-sparc-g12-1067-20261222.json`(ad123104): `swapgeneric` 1,988 B(bss 4 B 미확인), `kmGraphics` 1,124 B 와 `__const` 16,020 B(패널 그림과 글꼴은 i386 머리글 그대로; bss 3,781 B 미확인), `autoconf_sparc` 는 고친 머리글로도 L1_RESOLVED_MATCH.
- `swapgeneric` 의 글은 i386 글에서 고친 것이라 그 고지(APSL·NeXT)를 그대로 둠. `kmGraphics` 의 가로 자리 410 은 1120 화면의 가운데에 6 을 더한 것으로 적음(잠정).
- 원본의 결함 셋을 그대로 옮김: `getDefaultRoot` 가 지역 배열의 주소를 돌려줌(경고 한 줄), 초기화하지 않은 값을 문구에 찍음, `initrootnet` 이 찾은 결과를 쓰지 않음.
- 도구: `start`(첫 행의 안에서 파일이 시작하는 정확한 자리). 시험 18. 앞의 아홉 명세를 다시 판정해 상태가 같음.
- **M6 의 남은 모듈 26 가운데 21 은 탐침이 지지됨(반영은 링크 뒤; 상대 경로 둘은 링크 없이 가능), 5 는 탐침 전**: `km`·`kmDevice`·`TYPE5Keyboard`·`SUNMouse`·`SPARCFrameBufferDisplay`.
- 검증: `scratch/p1067/verify1067.py` 22/22(첫 실행 21/22 는 검증 도우미가 행 안에서 시작하는 파일을 몰랐던 것). 앞 검증기 `verify1066.py` 18/20: 바뀐 도구의 해시와 커밋 뒤의 git 상태.
