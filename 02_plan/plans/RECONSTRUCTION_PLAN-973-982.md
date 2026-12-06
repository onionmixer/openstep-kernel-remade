# 커널 소스 복원 작업계획 — 보관 §973–982

`02_plan/RECONSTRUCTION_PLAN.md` 의 §973–982(SPARC M4 가운데 구간 M4-c 의 이어짐: zs 묶음 ZA 의 바이트 탐침과 `zs_async.c` 반영(§973·§974, D293–D295), `scsi_control.c` 묶음의 나눔 조사(§975, D296), T·C 바이트 탐침과 `scsi_transport.c`·`scsi_control.c` 반영(§976·§977, D297–D299), SC 바이트 탐침(RTL 진단으로 뒤집은 if/else)과 S1 꼴 `scsi_config.c` 반영(§978·§979, D300–D303), R 바이트 탐침과 R1 꼴 `scsi_resource.c` 반영(§980·§981, D304·D305), S 바이트 탐침과 RTL 진단(함수 11/13 맞음, `_scsi_mname` 이 남아 D311 로 멈춤; §982, D306–D311))를 절 번호·내용 그대로 옮긴 보관본입니다(2026-12-06, D026 방식, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 본문은 `---` 아래부터입니다.

---

## 973. M4-SPARC-43 — D293: ZA(zs 묶음의 비동기 줄 쪽)의 바이트 탐침(코딩 전 계획, 2026-12-04; 07 불변, 실기는 컴파일만; §969 꼴)

### 973.1 사실(python; `scratch/p973/facts973.py` → `_facts.out`(§967 의 것을 구역만 바꿔 씀), `facts973b.py` → `_factsb.out`(더 엄격한 참조 훑기), `_calc.out`, 풀이 `_dis.out`(`scratch/p963/dis963.py`))
- **텍스트**: [0xf00b9654, 0xf00bac54) 5,632 B, 함수 21, 이어져 있고 모두 외부 이름입니다. 앞은 E 의 끝 `_espdmaintr`(0xf00b9648, 12 B; 끝 = 0xf00b9654), 뒤는 ZC 의 첫 함수 `_zsidentify`. ZC(2,172 B)의 2.59 배입니다.
  - `_zsa_attach` 84, `_zsgetspeed` 148, `_zsopen` 772, `_zsclose` 348, `_zsread` 80, `_zswrite` 80, `_zsselect` 48, `_zsioctl` 696, `_dmtozs` 60, `_zstodm` 60, `_zsparam` 836, `_zsstart` 392, `_zsstop` 84, `_zsmctl` 192, `_zsa_txint` 144, `_zsa_xsint` 184, `_zsa_rxint` 252, `_zsa_srint` 120, `_zsa_softint` 40, `_zspoll` 184, `_zsa_process` 828.
  - 밖에서 부르는 곳: `_consconfig` → `_zsgetspeed`, `_kbdopen`·`_msopen` → `_zsopen`.
- **참조**(엄격한 훑기: sethi 레지스터를 같은 레지스터 기준의 즉시값 load/store·add/or 가 쓸 때만 세고, 그 사이 레지스터가 덮이면 버림; 앞 훑기(`_facts.out`)의 `__bss`·`_a_flts+…`·`_scsi_capstrings+…` 따위는 `sll`·`and` 의 즉시값을 잘못 센 것): 공통 `_zs_tty`(544 B = 136 × 4)·`_zsaline`(1,136 B = 284 × 4)·`_zssoftCAR`·`_zssoftpend`·`_rconsdev`·`_active_u`·`_lbolt`; 자료 `_linesw`·`_kbddev`·`_kbddevopen`·`_ttlowat`; ZA 자료 `_zs_speeds`·`_zsticks`·`_zsops_async`(와 그 +24 = G11 320); 텍스트 주소 `_zspoll`·`_zsstart`·`_ttrstrt`(timeout 인수). `__bss` 참조는 없습니다.
- **자료**(G11 = 0xf011f9c8; P4 의 ZA 쪽): 0xf011facc(G11 260)부터 64 B([260, 324)) 또는 68 B([260, 328)) — 324 의 0 낱말은 ZA 의 쓰지 않는 정적 변수인지 ZC 의 8 B 맞춤 틈인지 바이트로 갈리지 않습니다(§969).
  - `_zs_speeds` 0(16 개 반낱말: 0, 0x0bfe, 0x07fe, 0x0572, 0x0478, 0x03fe, 0x02fe, 0x01fe, 0x00fe, 0x007e, 0x0053, 0x003e, 0x001e, 0x000e, 0x0006, 0x0002), `_zsticks` 32(값 3), `_zsops_async` 36(포인터 여섯 → `_zsa_attach`·`_zsa_txint`·`_zsa_xsint`·`_zsa_rxint`·`_zsa_srint`·`_zsa_softint`), 60 은 기호 없는 낱말 값 1(`_zsopen` 만 읽고 0 을 씀: "처음 한 번" 깃발), 64 는 0.
  - 문자열은 없습니다. 앞(G11 256)은 E 자료의 끝, 뒤(G11 328)는 ZC 의 국소 낱말(0)과 `_zs_ops`(1)입니다.
- **공통 배치**(§967): 줄 1 `_nzs`·`_zsaline`·`_zssoftCAR`·`_zssoftpend` 은 ZA 가 새로 두는 자리, `_zs_tty` 는 앞 객체가 둔 자리입니다(링크 차례의 일이며 이 탐침의 관문은 아닙니다).
- **바탕**: 지금의 SPARC 스테이지는 `m3p972-stage`(manifest 2b9b3191, §972 기록의 입력과 같음), 기록 `m4-sparc-zc-adopt-20261204.json`(8f2635b3), 지문 기준 `08_build/artifacts/m3p972/tools-post.txt`.

### 973.2 방법(§969 꼴)
1. **도구** `10_tools/reconstruction/m4_sparc_zam.py` 를 `m4_sparc_zcm.py`(바꾸지 않음)에서 `scratch/p973/derive_zam.py` 의 개수 단정 치환으로 만듭니다. 시험 `test_m4_sparc_zam.py`(§969 의 시험 꼴, 음성 시험 포함).
   - 바탕 `m3p972-stage`·SHA(§972 기록의 입력으로 단정), 기록 972(8f2635b3), 지문 기준 m3p972, 되풀이 한도 `MAX_ITER = 8`, 이웃 (`_espdmaintr` 0xf00b9648 12)·(`_zsidentify` 0xf00bac54), 경로 `src/bsd/dev/sparc/zs_async.c`(임시 이름), 키 `A1`, 함수 21(위 표), `LOCAL_TEXT = []`.
   - 자료: `DATA = 0xf011facc`, 원본 구간 68 B, 객체 `__data` 는 64 또는 68 B(`DATA_LEN = (64, 68)`; 68 보다 짧으면 남은 원본 바이트가 0 이어야 함 — §965 의 `data_check` 그대로), 외부 정의 셋(`_zs_speeds` 0·`_zsticks` 32·`_zsops_async` 36), 국소 정의 하나(60, 4 B, 원본 값 1), 문자열 0, `__data` 재배치 주소 정확히 [36, 40, 44, 48, 52, 56](대상 여섯), 앞 8 B(G11 252–260)·뒤 8 B(G11 328–336) 고정. ZC 의 `"zs"`·끝 낱말 0·정확한 크기 단정은 ZA 판(`data_check_a`)으로 바꿉니다.
   - 컴파일 줄: §969 와 같은 x86 G1X `machdep.c` 줄의 SPARC 판(소스만 옮김; `-M` 과 컴파일 둘, run `m4p973-sparc-pNN`). 판정은 §969 그대로(관문, 고정 자리의 L1, 재배치를 아는 자료 검사, stderr 빈 것).
2. **후보 글** `scratch/p973/iter/pNN/zs_async.c` 를 원본 바이트에서 씁니다(D024·D237; SunOS 소스는 보지 않음, 참고 텍스트 없음). 구조체·필드·매크로 이름은 임시이며 ZC 의 `struct zscom`·`struct zsops` 등은 같은 배치로 이 파일 안에 다시 둡니다(07 머리 파일은 만들지 않음). `struct tty` 는 스테이지의 머리를 씁니다(배치는 컴파일 결과로 확인).
3. **되풀이**: 한 run 에 후보 하나, 비교 두 번이 바이트로 같아야 기록. 지지(OBJECT_MATCH, 함수 21 모두 MATCH, 자료 검사 참, stderr 빈 것)되거나 8 번에 닿으면 멈추고 결과를 적습니다. 기록 `09_validation/reconstruction/m4-sparc-zam-973-20261204.json`(마지막 되풀이), 되풀이마다 `scratch/p973/cmp-pNN-{1,2}.json`.
4. **검증**: 독립 검증 `scratch/p973/verify973.py`(§969 검증기 꼴, 프로젝트 도구 없이 원본·객체를 직접 읽고 재배치를 풀어 고정 자리에서 맞댐). 앞 검증기(D246) verify972 본문 예측: 이 절은 07·문서·`stage_sparc.py` 를 바꾸지 않으므로 ALL OK 33 / 33.

### 973.3 하지 않는 것
- 07 변경·받아들임(따로 사용자 결정), 링크·부팅, 커밋, M6.
- 324 낱말의 주인(ZA 68 B 꼴 대 ZC 맞춤 틈)을 단정하는 것: 탐침은 64·68 둘 다 받습니다.
- 컴파일러 소스에 기댄 단정, SunOS 소스.

### 973.4 교차검토(codex, 973.1–973.3 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. 텍스트 사실(범위, 함수 21 의 이름·주소·크기, 이어짐, 이웃, 모두 외부) 맞음 | 내 `_calc.out`(python: 합 5,632, 이어짐 참, 끝 0xf00bac54, 모두 ext, `_espdmaintr` 끝 = ZA 시작) | ✅사실 |
| 2. 자료 사실 맞음; 앞 8 B `73746572730a0000`, 뒤 8 B `0000000000000001`; 320·324 에 기호 없음 | 내 python(`OrigImg`): G11 252–260 = `73746572730a0000`, 328–336 = `0000000000000001`, [256, 340) 의 기호는 260·292·296·332 뿐 | ✅채택: BEFORE·AFTER 를 이 값으로 둡니다 |
| 3. 참조 이름은 맞으나 훑기는 어림셈; "`__bss` 참조 없음" 은 "이 구역에서 찾은 주소 참조가 없음" 으로 좁힐 것; 공통 크기는 다음 기호까지의 거리 | `_factsb.out` 과 `facts973b.py` 를 다시 읽음(분기·호출을 가로질러 상태를 이어감) | ✅채택: 973.1 의 그 말은 이 뜻으로 읽습니다(관문은 이 목록을 단정하지 않음) |
| 4. `facts973b.py` 는 빠짐없는 목록이 아님; 직접 호출 외부(`_timeout`·`_splzs`·`_zszread`·`_zsopinit` 등)는 따로; 관문은 원본 이름의 COMMON 과 값 0 의 외부 미정의만 받음 | `_facts.out` 의 "calls out"; `m4_sparc_zcm.py` 의 `others_ok`(원본 이름의 COMMON·값 0 UNDF) | ✅사실(행동 바뀜 없음) |
| 5·6. 바꿀 상수·함수 목록(바탕·SHA 2b9b3191…·지문·기록 972·이웃·경로·키·함수·자료·문자열 0·`ZS_STRING` 없앰·국소 60 값 1·재배치·앞뒤·이름 함수·`base_check` 의 계획 972·manifest 973·`original_facts`·`data_check_a`·`previous_ok`·결정 D293·한계 글) | `m4_sparc_zcm.py` 전체를 이 세션에서 읽음; SHA 는 내 `_calc.out` | ✅채택: 파생 스크립트가 이 목록을 개수 단정으로 바꿉니다 |
| 7. `DATA_LEN = (64, 68)` 을 지금 꼴로 두면 65·66·67 도 통과; 크기는 집합 {64, 68} 로; 후보의 정확한 크기·끝 낱말 0 단정은 없앨 것(64 B 후보의 끝은 `00000001`) | `m4_sparc_zcm.py` 126 행(`DATA_LEN[0] <= size <= DATA_LEN[1]`), 182 행(`len(db) <= len(orig)`), 199 행(정확한 크기) | ✅채택: `DATA_SIZES = (64, 68)` 집합 판정, 원본 구간 68 B·남은 꼬리 0 검사·재배치 주소 정확 판정은 그대로 둡니다 |
| 8. 64 B·4 B 맞춤이 자연스러움(0xf011facc 는 4 의 배수, 8 의 배수 아님); 그러나 "국소 정의 정확히 하나" 는 64 에 둘째 정적을 둔 68 B 후보를 막음 | python: 0xf011facc % 8 = 4; `m4_sparc_zcm.py` 147 행 | ✅채택: 국소 정의는 크기 64 이면 [60], 68 이면 [60, 64](64 는 원본에서 0·기호 없음) 만 받습니다. 어느 쪽이 지지돼도 324 의 주인은 정해지지 않습니다 |
| 9. 시험은 구조째 고칠 것(맞춤 기본 2, 64/68 통과·65–67 거절, 가짜 미정의 `_zsops_async` 는 ZA 에서 정의가 되니 바꿀 것, 고정 기호 번호 대신 이름으로 찾기) | `test_m4_sparc_zcm.py` 전체를 읽음(`dalign=3`, `s[9]`, `_zsops_async` UNDF) | ✅채택: `test_m4_sparc_zam.py` 는 새로 씁니다 |
| 10. `struct tty` 136 B(`t_oproc` 36·`t_addr` 52·`t_dev` 56·`t_state` 64·`t_line` 71); ZC 의 필드 폭(`char zs_flags`) 유지; 첫 열림 깃발은 1 로 초기화; 한도 8 은 탐색 한도일 뿐 | 스테이지 `bsd/sys/tty.h` 48 행부터 읽음; `zsa_attach` 풀이(`st %i0,[%g3+52]`, `sth …,[%g3+56]`)와 맞음. 136 은 컴파일로 확인할 일 | ⚖️부분채택: 배치는 탐침 컴파일로 확인합니다(지금은 단정하지 않음) |

### 973.5 결과(2026-12-04; 07 불변, 탐침 지지)
- **내 잘못**: (a) `scratch/p973/derive_zam.py` 의 남김 검사가 새 도구 머리 설명의 이웃 주석(`plan 972 zs_common.c`)까지 막았습니다. 그 한 곳만 개수 1 로 단정하도록 고쳐 다시 돌렸습니다(첫 실행은 쓰기 전에 멈춤). (b) 실기 전에 호스트 cpp 로 머리 파일 문법만 미리 보려 했으나 NeXT 시스템 머리(`ARCH_INCLUDE`)가 없어 그만두었고, 그 과정에서 띄운 파일 찾기(`find /`)는 곧 멈췄습니다(출력 파일 `hostcpp.out` 은 지움; 판정에 쓰지 않음). (c) 계획 973.2 의 "되풀이마다 비교 두 번" 을 p01–p04 는 p05 뒤에 몰아서 했습니다(두 번째 비교 모두 첫 번째와 바이트로 같음). (d) `verify973.py` 첫 실행이 따옴표 하나로 구문 오류였고, 결과가 나오기 전에 고쳤습니다.
- **도구**: `10_tools/reconstruction/m4_sparc_zam.py`(472 줄; `m4_sparc_zcm.py` 는 바꾸지 않음, = §969 기록의 SHA), 시험 `test_m4_sparc_zam.py` 9 OK(`scratch/p973/test_zam.out`; 크기 집합 {64, 68}·국소 [60]/[60, 64]·dalign 3·재배치 주소 음성 시험 포함). 실행 `scratch/p973/run973.sh`(§969 의 것에서 개수 단정 치환).
- **되풀이 5 번**(한도 8; `scratch/p973/iter.tsv`, 비교 `cmp-pNN-{1,2}.json` 모두 쌍끼리 바이트로 같음):
  - p01(81cdc8ff): 첫 컴파일에서 stderr 없음, 텍스트 5,620 B(−12), 21 함수 가운데 18 개 크기 같음.
  - p02(42b170a6): zsopen(`t_ospeed = t_ispeed = …` 연쇄 대입), zsioctl(두 번째 switch 에서 'z' ioctl 셋을 맨 앞 case 로), zsstart(`za_ocnt0 = za_ocnt = cc`), zsstop(조건 반전), zsa_process(`c` 에 먼저 담아 `l_rint` 호출), zsparam(옛 속도·되풀이 셈·새 속도를 int 하나로) → 5,628 B, zsparam 만 −4.
  - p03(69418320): zsparam 의 wr1·wr3 를 `u_char` 에서 `int` 로(상수만 대입되어 마스크가 없고 복사만 남는 꼴) → 5,632 B, 20 함수 MATCH, zsparam 8 B(수신 FIFO 를 세 번 버리는 읽기의 대상 레지스터).
  - p04(be37f8b3): 그 읽기를 대입 없는 식 문장으로 → 같은 8 B(되돌림).
  - p05(c9b71ded): 받는 변수를 `register u_char c` 로 → **supported**: L1 OBJECT_MATCH(이유 없음), 21 함수 모두 MATCH, `__data` 64 B(외부 셋 0·32·36, 국소 `_zsfirst` 60 값 1, 재배치 VANILLA 여섯 36–56, 덮지 않은 원본 [64, 68) = 0), stderr 둘 다 빈 것.
- **324 낱말**: ZA 객체 `__data` 는 64 B·맞춤 2², §972 의 ZC 객체(`V972__S4_023__zs_common.o`) `__data` 는 맞춤 2³ 입니다. ZA 끝 0xf011fb0c 는 8 의 배수가 아니므로 ZC 가 0xf011fb10 에서 시작하려면 4 B 틈이 생깁니다(python). 원본의 0 낱말과 맞는 설명이지만 링크 차례의 증명은 아닙니다.
- **기록**: `09_validation/reconstruction/m4-sparc-zam-973-20261204.json`(ff709729, = `cmp-p05-1.json`).
- **검증**: 독립 검증 `scratch/p973/verify973.py`(§969 검증기의 Mach-O 읽기·재배치 평가를 그대로 옮김): **ALL OK 33 / 33**(`scratch/p973/verify973.out`). 앞 검증기(D246) verify972 본문: **ALL OK 33 / 33**(`scratch/p973/verify972-body.out`; 973.2 예측대로).
- **한계**: 컴파일만(링크·부팅 없음), 탐침 스테이지에서만; 07 은 바뀌지 않았습니다(`git status 07_kernel` = 로컬 reboot.h 뿐). 파일·구조체·필드·매크로·국소 이름은 임시입니다. 지지된 탐침은 받아들임이 아닙니다.
- **다음**: 07 반영(§972 꼴: `zs_async.c` SPARC 덧씌움, `stage_sparc.py` 의 고정·사전검사, 반영 비교, M4 장부 392 → 413 예정)은 사용자 결정 뒤 따로 계획합니다.

## 974. M4-SPARC-44 — D294 반영: `zs_async.c` 를 SPARC 덮어쓰기 새 파일로, 255 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-04; 실기는 컴파일만, 07 본 트리 불변; §972 꼴)

### 974.1 사실(python; `scratch/p974/_facts.out`, 스크립트 `scratch/p974/facts974.py` = §972 의 것을 ZA 이름·바탕 972·기록 973 으로 고쳐 씀; 예측 셈 `scratch/p974/_calc.out`)
- **받아들일 글**: §973 p05 `scratch/p973/iter/p05/zs_async.c`(c9b71ded, 808 줄, ASCII, 모드 664). 탐침 객체 `08_build/runs/m4p973-sparc-p05/out/P973p05__A1__zs_async.o`(642bf036; stab 836; `__text` 5632·`__data` 64; 재배치 311·6). 탐침 로그: `-M` stdout 1555 B, 컴파일 stdout 0 B, stderr 둘 0 B. 기록 `m4-sparc-zam-973-20261204.json`(ff709729 = `cmp-p05-1.json` = `cmp-p05-2.json`; plan 973, decision `['D285', 'D293']`, iteration p05, `run` 키 없음, supported). 탐침 명령 `08_build/runs/tools/m4p973-sparc-p05.cmd`(902828b9), 지문 `08_build/artifacts/m4p973/p05-tools-post.txt`(999e6571; 둘 다 기록 입력과 같음).
- **탐침 경로 = 받아들임 경로**: §973 은 글을 `m3p972-stage` 사본의 `src/bsd/dev/sparc/zs_async.c` 에 두고 컴파일했습니다(`m4_sparc_zam.REL`). 그래서 반영 run 의 `-M` 줄은 탐침과 같고, 컴파일 줄은 출력 이름만 다를 것입니다(§972 와 같은 꼴).
- **07 자리**: `07_kernel/v183.34/sparc/src/bsd/dev/sparc/zs_async.c`, common 덮어쓰기·07 본 트리의 같은 경로 모두 없음. 디렉터리에는 `EventShmemLock.s`·`espdma.c`·`zs_common.c` 가 있고 셋 모두 추적됨(§972 커밋 뒤). 그래서 새 파일은 `git status` 에 `??` 로 보일 것입니다.
- **바탕 run** `m3p972-cc`: RUN 508·EXPECT 255, 마지막 `V972__S4_023__zs_common.o`, cmd 1842e72e, 주석 줄 1, `zs_async` 0 번, S4 열쇠 23 개(끝 S4_023); DONE `m3p972-cc 508`.
- **스테이지** `m3p972-stage`: 907, `replaced` 73·`added` 25, 사전 검사 3, manifest 2b9b3191(`zs_async` 없음). **관문** 74(모두 참, plan 972).
- **`stage_sparc.py`** 3899 줄(bbe2538f), `SPARC_C` 64(마지막 `zs_common.c` 972), 허용 계획 61 개(끝 964·966·968·972). 바뀔 옛 줄 다섯: 328(`SPARC_C` 끝), 2380(`ts`), 2381(`pre`), 3694(관문 사슬 끝), 3882(허용 계획). 더할 자리: 머리 설명 216 줄 뒤, `ZC972` 1978 줄 뒤, `def cmd_cmd` 3560 줄 앞. 시험 파일 3967 줄, 시험 84(4eb3a2ca).
- **문서**: PROVENANCE 1362 행, MODIFICATIONS 897 줄, README 줄바꿈 60·항목 61(46 번째 항목 끝 `` `--plan 972` 부터 스테이징됩니다. ``); 셋 모두 `zs_async` 없음.
- **M4 장부** 392(OBJECT_MATCH 379·CODE_BSS_INFERRED 13; 기록 972 8f2635b3). `m3p974-cc`·`m3p974-stage`·`08_build/artifacts/m3p974`·`m3p974-cc.cmd`·`08_build/runs/LOCK` 은 없습니다. Git HEAD `e0c141b69`.
- **앞 검증기 기준점**(D246): `scratch/p973/verify973.out`(6ef8c006), ALL OK 33 / 33. verify973 에는 앞 검증기 절이 없으므로 본문 = 파일 전체입니다.
- **예측 셈**(python): 스테이지 908·`added` 26, 관문 75, RUN 510·EXPECT 256(새 줄 자리 508·509), 장부 413(OBJECT_MATCH 400·CBI 13), `SPARC_C` 65, 허용 계획 62, 시험 85, 회귀 101, PROVENANCE 1363·MODIFICATIONS 898, README 앞 토큰 35.

### 974.2 방법(§972 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_zaadopt.py`, `m4_sparc_zcadopt.py` 에서 `scratch/p974/derive_zaadopt.py` 로 만듦)
1. **07 기록**(`scratch/p974/write974.py`; 단정 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 = p05 글에서 머리 주석 8–11 줄(네 줄)만 아래 네 줄로 바꾼 것(줄 수 808 그대로, 다른 줄 바이트째 같음, 10 B 늘어남, 새 줄 최대 71 자; SHA efc01ded…; 모드 644):
     ` * plans 973-974 (authored, D024/D237, D293-D294): written from the` / ` * original OPENSTEP 4.2 SPARC kernel text [0xf00b9654, 0xf00bac54) and` / ` * its data [0xf011facc, 0xf011fb0c).  The structure, field, macro and` / ` * static names are provisional (the original keeps no local names).`
   - 자료 끝을 0xf011fb10 에서 0xf011fb0c 로 고치는 까닭: §973 에서 객체 `__data` 는 64 B 이고(0xf011facc + 64 = 0xf011fb0c, python), 나머지 4 B 0 낱말은 ZC 의 8 B 맞춤 틈으로 설명되었습니다(973.5). 탐침 글의 0xf011fb10 은 68 B 가정 때의 값입니다.
   - 주석 줄만 바뀌고 줄 수가 같으므로 객체의 코드는 탐침과 같을 것으로 예상합니다(반영 비교로 확인; 예상일 뿐).
   - PROVENANCE 한 행(7 칸) `authored`: D024, SPARC 전용 새 파일, D237·D285·D293·D294; 출처 칸 `(none; written from the original bytes)`; 가칭 이름들과 `__data` 60 의 가칭 국소 정적(값 1); `_zs_speeds`·`_zsticks`·`_zsops_async` 초기값은 원본 `__data` 바이트(D237); 범위(텍스트 [0xf00b9654, 0xf00bac54) 5632 B 의 이름 21, `__data` 0xf011facc 64 B); 324 낱말은 ZC 맞춤 틈으로 설명될 뿐 증명이 아님; 단위 ZA 는 단서이지 원래 파일 경계의 증명이 아님(D287 나눔 P4); 파일 SHA; 기록 둘(§973·§974).
   - MODIFICATIONS 한 행(`| 2026-12-04 | `, `plan 974 (D294)`, 근거 칸 §973 기록).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 60 그대로; 새 경로·`--plan 974` 각 한 번; 앞 토큰 35 개(§972 의 33 + `zs_common.c` 경로·`--plan 972`)는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯): 머리 설명 §974 문단, `SPARC_C` 한 항목(`'src/bsd/dev/sparc/zs_async.c': 974`), 상수 `STAGE_972`·`STAGE_972_SHA`(2b9b3191…)·`ZA974 = {경로: SHA}`, `precheck_974`(`precheck_972` 꼴, 3), 사슬 `ts`·`pre`, 관문 `(972, STAGE_972)`(75, 새 `sparc972`, 조건 `PLAN >= 974`), 허용 계획 974. 시험 `test_precheck_974`(84 → 85; 변형 고정 글은 ZA 글 안에 한 번 있는 줄을 python 으로 골라 씀). 고치기 스크립트 `scratch/p974/edit_stage974.py` 는 difflib 로 바뀐 옛 줄이 [328, 2380, 2381, 3694, 3882] 임을 단정합니다.
3. **스테이지** `m3p974-stage` 예측 908·`replaced` 73·`added` 26, 사전 검사 3. **관문** 75.
4. **명령** `m3p974-cc`: `m3p972-cc` 줄(`V972__` → `V974__`, 출력 낱말만) 다음에 §973 p05 두 줄(`-M` 그대로, 컴파일 줄 출력만 `P973p05__A1__zs_async.o` → `V974__S4_024__zs_async.o`). 탐침 두 줄은 `m4_sparc_zam.commands('05')` 로 만들고, 얼린 `m4p973-sparc-p05.cmd` 와 같음을 단정합니다. RUN 510·EXPECT 256.
5. **실기** `scratch/p974/run974.sh`(§972 꼴; 바꿀 자리 수는 python 으로 셈하고 단정). 돌리기 전 LOCK·gnfsd. 지문 기준 `08_build/artifacts/m4p973/p05-tools-post.txt`.
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-za-adopt-20261204.json`):
   - 255 객체가 `m3p972-cc` 와 파일째 같고, 명령 0–507 의 상태·로그가 같음.
   - 새 객체: 코드 뷰가 §973 p05 탐침 객체와 같음(판정 조건; 파일째 같음과 stab 은 기록만), `-M`·컴파일 로그가 탐침과 바이트째 같고 stderr 빈 것, `m4_sparc_zam` 의 `original_facts`·`gates`·`data_check_a`·L1(고정 자리)·`judge` 로 `supported`.
   - 07 파일(= p05 글 + 머리 네 줄), PROVENANCE·MODIFICATIONS·README·D293·D294 행, 스테이지·관문.
   - **M4 장부** 392 → 413(이름 21 모두 OBJECT_MATCH; OBJECT_MATCH 400·CBI 13).
7. **시험** `test_m4_sparc_zaadopt.py`(§972 의 꼴; `overlay_from_probe` 의 머리 틀림·머리 밖 바뀜 음성 시험 포함). **회귀** 100 + §972 반영 비교 = 101(`scratch/p972/regress.py` → `scratch/p974/regress.py`, 새 일 `('m4_sparc_zcadopt.py', 'compare', 972)`, 기준 `scratch/p972/re%d.json`, plan 925 기준 `scratch/p972/re925.json`, 도구 칸 차이는 `stage_sparc.py` 만 허용, `ALL True 101` 아니면 종료 1). **독립 검증** `scratch/p974/verify974.py`(§972 검증기 꼴, 프로젝트 도구 없음; 새 객체 재배치를 직접 풀어 고정 자리에서 원본과 같음: 텍스트 원시 311·자료 6).
   - **앞 검증기**(D246) verify973 본문(= 전체) 예측: "git status of 07 = only the local reboot.h …" 와 "07: no zs_async file anywhere …" 둘만 BAD, `FAILURES 31 / 33`. 기록 973 의 도구 목록에는 `stage_sparc.py` 가 없으므로 도구 SHA 검사는 참으로 남는다고 봅니다(실행으로 확인).

### 974.3 하지 않는 것
링크·부팅은 하지 않습니다. 커밋은 하지 않습니다. 다른 단위와 앞 기록·도구·검증기는 건드리지 않습니다. 탐침 글의 코드 줄은 바꾸지 않습니다(머리 주석 네 줄만).

### 974.4 교차검토(codex, 974.1–974.3 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. 974.1 의 사실·수·줄 번호(328·2380·2381·3694·3882, 216·1978·3560)·해시가 모두 맞음(3–18) | 내 `scratch/p974/_facts.out` 의 같은 줄과 대조(codex 는 같은 스크립트를 다시 돌림) | ✅사실 |
| 2. 예측 수(908·26·75·510/256·413 = 400 + 13·65·62·85·101·1363·898·토큰 35)와 07 글(8–11 줄, 808 줄, +10 B, efc01ded…)이 맞음; 자료 끝 0xf011fb0c 는 64 B `__data` 와 맞고, ZC `__data` 맞춤 2³ 이라 4 B 틈(19–22) | 내 `scratch/p974/_calc.out`(같은 수·SHA) | ✅사실. 맞춤 틈은 원본 소유의 가설로 남깁니다(974.2 와 같음) |
| 3. 반영 도구는 탐침 API 를 반복 번호로: `PROBE_NN = '05'` 와 `ZAM.cand/out/rid/commands(PROBE_NN)`(23) | `m4_sparc_zam.py` 69–74·241–243 을 엶 | ✅채택 |
| 4. 기록 술어는 새로 씀: 기록 973 에 `run` 키·unit `probe_supported` 가 없고 decision 은 목록(24) | python: `'run' in r` False, `'probe_supported' in unit` False(`_codexcheck.out`) | ✅채택: plan 973·decision `['D285', 'D293']`·iteration p05·`summary.status`·unit status/supported·global_ok·stderr_empty 로 봅니다 |
| 5. 기록 의존은 기록 972(바탕)·973(탐침) 둘로 줄이고, 결정 술어는 D293·D294(25) | 974.2 와 대조 | ✅채택 |
| 6. `overlay_from_probe` 는 `L[7:11]`, 나눔 809, 바뀐 자리 [7, 8, 9, 10](26) | python: 나눔 809 | ✅채택 |
| 7. 바탕 `m3p972-cc`/`V972__`/(508, 255)/`V972__S4_023__zs_common.o`, 새 `V974__S4_024__zs_async.o`; `BASE_LAST` 의 `zs_common` 은 정당한 쓰임이라 남김 검사에서 빼야 함(27) | `_facts.out`; §972.5 (a) 의 내 잘못과 같은 꼴 | ✅채택: 남김 검사는 `BASE_LAST` 한 줄을 셈에서 뺍니다 |
| 8. 스테이지·관문 비교 바탕을 972 로; `(73, 26)`, 새 `sparc972`, 진단 이름 `differ_from_972`(28) | 974.2·`m4_sparc_zcadopt.py` 193–209 | ✅채택 |
| 9. `ZAM.original_facts` 는 4 짝을 돌려주고 원본 자료는 68 B(자르지 말 것)(29) | python: 길이 4, ok True, 정의 셋, 문자열 [], 68 | ✅채택 |
| 10. `ZAM.gates`·`want_places`·`data_check_a` 를 씀(30–31) | `m4_sparc_zam.py` 117–215 를 엶 | ✅채택 |
| 11. `judge` 인자 열은 ZCM·ZAM 이 같음(32) | python AST: 같음, 인자 10 | ✅사실 |
| 12. 장부는 `ZAM.FUNCS` 21 이름, `unnamed == []`, 바탕 392(33) | `m4_sparc_zam.py` 35–41(`LOCAL_TEXT = []`) | ✅채택 |
| 13. 문서 술어·입력·도구 목록을 새로(34) | 974.2 | ✅채택 |
| 14. 시험 변형: ZA 에 `register short v` 0 번, `register u_char c` 3 번, `zsa_process(za)\n` 1 번(35) | python: 0·3·1 | ✅채택: 머리 밖 변형은 한 번 있는 글로, 스테이지 시험의 고정 글은 `zsa_process(za)\n` |
| 15. 머리 밖 변형 시험은 `assertNotEqual`(거부가 아님)이고 전체 SHA 고정은 전역 술어 몫(36) | `test_m4_sparc_zcadopt.py` 43–57 을 엶 | ✅사실: 그 꼴을 지킵니다 |
| 16. 새 등록은 앞 계획에서 `skip`, 974 에서 `sparc_c`(37) | `stage_sparc.py` 2325–2329 를 엶(`plan < SPARC_C[rel]` 이면 skip) | ✅사실 |
| 17. verify973 본문은 07 검사 둘(28·29 번째)만 BAD, `FAILURES 31 / 33`; 나머지 31 개는 그대로(38–71) | 내 974.2 예측과 같음; 검사 3 은 기록 973 도구·입력에 바뀔 파일이 없어서 | ⏭: 실행으로 확인 |
| 18. 회귀 101 개, `scratch/p972/re972.json` 이 없으므로 plan 972 일은 기록을 기준으로 씀(72) | python: 파일 없음; `scratch/p972/regress.py` 95–96 을 엶 | ✅사실 |
| 19. plan 925·929 예외가 그대로 성립(73–74) | 925 는 DOC4 넷이 모두 바뀌어야 함: DECISIONS(D293·D294)·PROVENANCE·MODIFICATIONS·README 모두 이 절에서 바뀜 | ⏭: 회귀 실행으로 확인 |
| 20. ZA 문장을 46 번째 항목에 이어 써도 앞 반영 비교의 README·PROVENANCE·MODIFICATIONS 술어는 참(75–77) | `m4_sparc_edadopt.py` 116–123 과 `scratch/p972/regress.out` 100 행(§972 가 같은 항목에 이어 쓴 뒤 §968 비교 통과) | ✅사실(앞 사례); 이번 것은 회귀로 확인 |
| 21. 기록 972 입력에 살아 있는 문서가 없음(`README.md.before972` 만)(78) | python: 문서 입력 [], `README.md.before972` 있음 | ✅사실 |
| 22. 독립 검증: 원본 구간 68 B 와 객체 64 B 를 따로, 텍스트 원시 311 = 평가 205 + PAIR 106, 자료 VANILLA 6(79) | python: 형 {5: 99, 3: 56, 1: 106, 2: 50}, 합 311 | ✅채택: verify974 는 원시·평가 수를 따로 단정합니다(974.2 의 "원시 311" 에 더함) |
| 23. 구현물과 받아들임 결과는 아직 검증 안 됨(80) | — | ⏭: 구현 뒤 확인 |

### 974.5 결과(2026-12-04; 07 반영, D294)
- **내 잘못**: (a) `scratch/p974/derive_zaadopt.py` 첫 세 실행이 쓰기 전 단정에서 멈췄습니다: `STAGE_968` 개수를 6 으로 잘못 셌고(앞 블록 치환 뒤 실제 5), 남김 검사가 장부 바탕 `before = json.load(open(REC968[0]))` 와 지문 `fp = [... FP972]` 의 치환 누락을 잡았습니다(둘 다 더해 고침; 남김 낱말이 든 원본 줄을 모두 뽑아 치환 목록과 맞댄 뒤 다시 돌림). (b) `run974.sh` 를 만들 때 주석 치환이 `m3p972-cc` 를 새로 넣어 `m3p972` 개수가 14 가 되었습니다(쓰기 전 멈춤; 치환 차례를 바꿔 고침). (c) `scratch/p974/derive_verify974.py` 의 남김 검사가 정당한 `m3p972/gates` 경로와 허용 계획 열 `'968, 972, 974), PLAN'` 을 두 번 막았습니다(쓰기 전 멈춤; 검사 낱말을 좁히고 그 한 문자열만 뺌). 어느 경우에도 파일은 잘못 쓰이지 않았습니다.
- **07**: 새 파일 `07_kernel/v183.34/sparc/src/bsd/dev/sparc/zs_async.c`(efc01ded, 808 줄, 644) = §973 p05 글(c9b71ded)에서 머리 주석 8–11 줄만 바꾼 것(자료 끝 0xf011fb0c). PROVENANCE 1362 → 1363, MODIFICATIONS 897 → 898, README 항목 46 에 한 문장(`--plan 974`). 쓰기 도구 `scratch/p974/write974.py`, 사본 `scratch/p974/*.before974`.
- **`stage_sparc.py`** 3899 → 3924 줄(바뀐 옛 줄 다섯 328·2380·2381·3694·3882, `scratch/p974/edit_stage974.py` 가 difflib 로 단정), `SPARC_C` 65, `STAGE_972`·`STAGE_972_SHA`·`ZA974`(07 글 SHA efc01ded 고정), `precheck_974`(항목 셋). 시험 84 → 85 OK(`test_precheck_974`, 변형 고정 글 `zsa_process(za)\n`; `scratch/p974/test_stage_sparc.out`).
- **스테이지** `m3p974-stage`: 파일 908, 바뀜 73, 더함 26, 사전검사 3/3; 관문 75 모두 참(새 `sparc972`; `08_build/artifacts/m3p974/gates/gates.json`).
- **반영 비교**(새 도구 `m4_sparc_zaadopt.py`, `m4_sparc_zcadopt.py` 에서 `scratch/p974/derive_zaadopt.py` 로 만듦; 시험 6 OK(`scratch/p974/test_zaadopt.out`, 머리 밖 변형은 `zsa_process(za)\n`; 시험 코드에서 물려받은 닫지 않은 파일 ResourceWarning 이 나오며 §972 시험도 지금 돌리면 같은 경고를 냄)): run `m3p974-cc`(RUN 510, EXPECT 256, 상태 모두 0, 지문 앞뒤 = §973 p05; `scratch/p974/run974.out`) 에서 받아들임 열쇠 열 모두 참. 앞 객체 255 개가 m3p972-cc 와 파일로 같고 명령 0–507 의 상태·기록도 같습니다. 새 객체 `V974__S4_024__zs_async.o` 는 §973 p05 탐침 객체와 파일째 같고(642bf036; 디버그 항목 836 = 836), L1 OBJECT_MATCH(이유 없음), 자료 검사 참(64 B, 재배치 36–56, 덮지 않은 원본 4 B = 0). 비교 두 번이 바이트로 같습니다(`scratch/p974/cmp1.json` = `cmp2.json`).
- **기록**: `09_validation/reconstruction/m4-sparc-za-adopt-20261204.json`(703fa135, = cmp1). **M4 장부 392 → 413**(OBJECT_MATCH 400 + CODE_BSS_INFERRED 13; ZA 이름 21).
- **회귀**: `scratch/p974/regress.py` **ALL True 101**(§972 반영 비교 하나 더함; plan 925 예외는 예측대로 문서 넷만 다름; 도구 칸 차이는 `stage_sparc.py` 만; `scratch/p974/regress.out`). 974.4 표 19·20 행을 이 실행으로 확인했습니다.
- **검증**: 독립 검증 `scratch/p974/verify974.py`(verify972 에서 `scratch/p974/derive_verify974.py` 로 만들고 원본 자료 검사는 verify973 것을 옮김): **ALL OK 33 / 33**(`scratch/p974/verify974.out`; 재배치 텍스트 원시 311 = 평가 205 + PAIR 106, 자료 6; 디버그 항목은 기록만). 앞 검증기(D246) verify973 본문: **FAILURES 31 / 33**(`scratch/p974/verify973-after974.out`) — BAD 는 "git status of 07 …" 와 "07: no zs_async file …" 둘뿐이며, 974.2 의 예측대로입니다(974.4 표 17 행).
- **다음**: §962 조사의 남은 M4-c(`scsi_control` 구간 21,124 B 등) 또는 M6 은 사용자 결정 뒤입니다. §973·§974 는 커밋하지 않았습니다.

## 975. M4-SPARC-45 — D296: `scsi_control.c` 묶음(§962 G10)의 단위·경계 조사와 첫 단위 고르기(읽기 전용, 2026-12-04; 07 불변, 실기 run 없음; §967.1 꼴)

### 975.1 사실(python; `scratch/p975/facts975.py` → `_facts.out`(§967 의 것을 구역 A 와 G10 으로만 바꿔 씀), `facts975b.py` → `_factsb.out`(§949 해독기로 함수마다 `%hi`/`%lo` 짝), `facts975c.py` → `_factsc.out`(자료 기호·문자열·0 줄), `facts975d.py` → `_factsd.out`(G10 낱말·호출자), `units975.py` → `_units.out`, 셈 `_calc.out`, `_scdata.out`, `_sccspos.out`, 풀이 `_dis_small.out`(`scratch/p949/dis.py`))
- **구역**: §962 의 G10 묶음 텍스트 [0xf00b4218, 0xf00b949c)(21,124 B)는 `_esp_commoncap` 에서 시작합니다. 그 까닭은 외부 기호 `_scsi_capstrings`(G10+516) 참조이고, 그 앞 `_esp_*`(0xf00b374c 부터)도 같은 G9 꼬리 자료를 참조합니다. 그래서 구역을 [0xf00b25d0, 0xf00b94bc)(행 sparc-356 시작 .. 받아들인 `espdma.c`; 28,396 B, 함수 기호 111)로 넓혀 보았습니다.
- **G10 자료** [0xf011f1b0, 0xf011f9c8)(2,072 B; 아래 수는 G10 안 오프셋):
  - 0–36 `@(#)scsi_control.c 1.2 89/03/24 SMI`(36 B, NUL 포함), 36–40 은 0.
  - 40 `_sense_keys`(외부; 포인터 23 개 40–132, 가리키는 글 136–484 는 표와 거꾸로 차례), 488–511 비트 이름 글(`\020\005STS\004XFER\003CMD\002SEL\001ARB`, NUL 포함 23 B), 511 은 0, 512 `_state_bits`(외부; 488 을 가리킴), 516 `_scsi_capstrings`(외부; 포인터 9 개 516–552, 552–560 은 0, 글 560–680 거꾸로). 516 은 8 의 배수가 아닙니다.
  - 680·720 `scsi_resalloc: …` 글 둘(`_scsi_resalloc`), 756 낱말 0(`_scsi_std_pktalloc`·`_scsi_std_pktfree`), 760 `No space for scsi command structures`(`_scsi_rinit`), 800 `scsi_std_pktalloc`(`_scsi_std_pktalloc`), 818–824 은 0.
  - 824 낱말 0x3c(= 60; `_scsi_poll` 만 참조), 828 이름 없는 포인터 표 10 개(장치 형식 이름; `_scsi_dname`), 1068 표 21 개(`_scsi_rname`), 1456 표 18 개(`_scsi_mname`), 1892 표 4 개(이를 읽는 텍스트 참조를 찾지 못함; `_scsi_mname` 은 1456 표·2008 `IDENTIFY`·`__bss` 버퍼만 씀), 2048 `<undecoded cmd 0x%x>`(`_scsi_cmd_decode`), 2069–2072 은 0. G10 의 포인터 낱말은 모두 86 개입니다.
  - G10 끝(= G11+0)은 `@(#)scsi_transport.c 1.2 89/03/24 SMI`(38 B, NUL 포함), 그 뒤 2 B 0, G11+40 부터는 §968 에서 받아들인 `espdma` 자료입니다.
- **G10 앞(G9 꼬리)**: G10-96(0xf011f150) `_scsi_ncmds_per_dev` = 3, -92 `_scsi_reset_delay` = 0x1e8480(= 2,000,000), -88 `_scsi_options` = 0x78(= 120), -84..-80 은 0, -80·-56·-32 에 `_scsi_config` 의 printf 글 셋(`%s%d: illegal SCSI bus\n`·`make device %s%d\n`·`%s%d at %s%d target %d lun %d\n`), 마지막 글 끝 다음 1 B 0. 그 앞 -104 은 `<BAD>`(`_esp_state_name` 쪽 글) 다음 2 B 0입니다. `_esp_*` 자료는 G9+8288(0xf011e198, `_esp_step567`)부터 G10-96 앞까지입니다(4,024 B).
- **텍스트 쪽 참조**(§949 해독기로 함수마다; 레지스터를 다시 쓰는 자리의 잡음이 있음, 예: `_zs_tty+416`·`_esp_ops+3461` 같은 이름은 기호 사이 주소):
  - `_scsi_add_device`·`_scsa_config`·`_scsi_config`(기호 크기 안에 이름 없는 정적 0xf00b8244(528 B)가 있고, 이것을 `_scsi_add_device`·`_scsi_config` 가 직접 부름): 공통(`_scsibuscookies`·`_scsibusctlrs`·`_scsi_spl`·`_scsa_Transport`·`_nscsi_devices`·`_scsi_ncmds`·`_sd_root`), G9 `_scsi_conf`, 그리고 G10-96..0.
  - `_scsi_slave`(0xf00b8454, 588 B): `__data` 참조 없음(공통 `_iopbmap` 등), `_scsi_resalloc`·`_scsi_poll`·`_makecom_g0` 등을 부름.
  - `_scsi_ifgetcap`·`_scsi_ifsetcap`·`_scsi_abort`·`_scsi_reset`(0xf00b86a0–0xf00b872c, 140 B): 자료 참조·직접 호출 없음, 모두 첫 인수의 첫 낱말이 가리키는 표의 함수 포인터(오프셋 16·20·12·8)로 간접 호출. 직접 부르는 곳도 없습니다.
  - `_scsi_resalloc` .. `_scsi_std_dmafree`(이름 없는 0xf00b8d20·0xf00b8e1c·0xf00b8e84 포함): G10 680–824 와 `__bss` 의 이름 없는 자리 여럿.
  - `_scsi_chkdma`(0xf00b8ebc, 76 B): 자료 참조 없음. `_scsi_poll`: G10 824 와 `_pkt_transport` 호출. `_scsi_dname`..`_scsi_cmd_decode`: G10 828–2072 와 같은 `__bss` 자리 하나.
  - `_pkt_transport`(0xf00b949c, 32 B): 자료 참조·직접 호출 없음. 첫 인수 +4 의 낱말이 가리키는 표의 +4 함수 포인터로 간접 호출하고, 지연 칸은 `nop` 입니다. 부르는 곳은 `_scsi_poll` 하나. `_scsi_cookie`·`_scsi_pollintr` 는 `save`·`ret`·`restore` 세 낱말 빈 함수이고, `_scsi_cookie` 는 `_esp_reconnect` 가 부릅니다.
  - 이름 없는 0xf00b8d20(168 B)은 직접 호출도 그 주소를 담은 `__data` 낱말도 없습니다(§962 항목 목록의 단서일 뿐 함수 시작인지 모름).
- **SCCS 글의 자리**(실측, `m3p974-cc` 의 객체): `__data` 에 `@(#)` 가 든 받아들인 객체 셋(`strncat`·`in_cksum`·`kern_softint`, 모두 OBJECT_MATCH)은 모두 그 글이 `__data` 0 에서 시작하고, `strncat` 은 `__data` 크기가 글 끝(31 B, 채움 없음)입니다. 맞춤은 셋 모두 3(8 B).
- **맞춤**: G10-96·G10·G10+40·G10+824·G11 은 모두 8 의 배수이고, 각 바로 앞은 0 채움입니다(G10-98..-96 2 B, G10-1..0 1 B, 36..40 4 B, 818..824 6 B, 2069..2072 3 B). `_scsi_capstrings`(포인터 배열)가 516 이므로 이 컴파일러가 포인터 배열을 8 로 맞추지는 않는 것으로 보입니다(컴파일로 확인하지 않음). 그러면 36–40 의 4 B 는 `scsi_control.c` 객체의 끝(36)과 다음 객체의 시작(40)으로 설명됩니다(단서; 같은 객체 안의 채움을 배제하지는 못함).

### 975.2 나눔(단서; 원래 파일의 증명이 아님)과 첫 단위 제안
| 단위 | 텍스트 | `__data` | 경계 단서 |
|---|---|---|---|
| ESP | [0xf00b374c, 0xf00b805c) 18,704 B, 함수 기호 58 | [0xf011e198, 0xf011f150) 4,024 B | 앞 `_obio_*` 는 G9 `_hex_unit_devices` 쪽, 자료 끝 `<BAD>` 뒤 2 B 0. 이 절에서 더 나누지 않음 |
| SC | [0xf00b805c, 0xf00b86a0) 1,604 B(`_scsi_slave` 를 빼면 [.., 0xf00b8454) 1,016 B) | [0xf011f150, 0xf011f1b0) 96 B | 자료 시작 8 맞춤·앞 채움 2 B; `_scsi_config` 의 글 셋과 `_scsi_options` 등 |
| C | [0xf00b86a0, 0xf00b872c) 140 B, 함수 넷(`_scsi_slave` 588 B 가 여기 들 수도 있음) | [G10, G10+36) 36 B(SCCS 글만) | SCCS 글이 자료 0(실측 셋과 같은 꼴); 36–40 채움; 함수 넷은 자료 참조 없음 |
| D/R | R: [0xf00b872c, 0xf00b8ebc) 1,936 B(`_scsi_chkdma` 를 넣으면 [.., 0xf00b8f08) 2,012 B), 함수 기호 11 + 이름 없는 셋 | [G10+40, G10+824) 784 B | `_sense_keys`·`_state_bits`·`_scsi_capstrings`(40–680)는 텍스트 없는 객체 D 일 수도, R 의 앞일 수도 있음; R 의 글은 680–818 |
| S | [0xf00b8ebc, 0xf00b949c) 1,504 B(`_scsi_poll` 부터면 1,428 B) | [G10+824, G11) 1,248 B | 824 낱말은 `_scsi_poll` 만, 828– 표·글은 `_scsi_dname`..`_scsi_cmd_decode` |
| T | [0xf00b949c, 0xf00b94bc) 32 B, `_pkt_transport` 하나 | [G11, G11+38) 38 B(SCCS 글만) | 앞: `_scsi_cmd_decode` 가 G10+2048(< G11) 참조; 뒤: 받아들인 `espdma` 텍스트·자료(G11+40) |
- **경계 단서가 가장 강한 단위**는 T 입니다: 텍스트 오른쪽과 자료 뒤는 받아들인 `espdma`(그 경계도 §967 기록이 밝히듯 증명이 아니라 단서), 왼쪽은 SCCS 글이 객체 자료 0 에 놓인다는 실측(셋)과 `_scsi_cmd_decode` 가 G10+2048(< G11)을 참조한다는 사실에서 나온 단서입니다. `_pkt_transport` 가 앞 함수들과 한 객체일 가능성을 바이트가 배제하지는 않습니다. C 는 오른쪽(R 의 글이 680 부터)과 자료(36–40 채움)는 단서가 있으나, 왼쪽은 `_scsi_slave` 가 SC 끝인지 C 앞인지 바이트로 갈리지 않습니다(`_scsi_slave` 는 `__data` 참조가 없음). 어느 쪽이든 이미지 바이트는 같습니다.
- **T·C 의 성질**: 두 단위 모두 직접 호출·자료 참조·`__bss`·공통이 없어 재배치가 없을 것으로 봅니다(텍스트 172 B, 자료 74 B; python). 자료는 SCCS 글 하나씩입니다.
- **제안(사용자 결정)**: 첫 바이트 탐침은 **T 와 C 를 함께**(두 객체, §956 처럼 한 run) 하는 것을 권합니다. T 만 하는 것이 가장 확실하나 32 B 하나에 탐침·반영 두 절을 쓰는 셈입니다. 그다음은 SC(`_scsi_slave` 의 자리를 탐침으로 정함), 그 뒤 R/D·S 의 나눔(자료 40–824 가 한 객체인지)을 탐침으로 가르고, ESP(18,704 B)는 마지막입니다.
- **탐침의 뼈대**(다음 절에서 계획·교차검토): 원본 바이트에서 C 글(함수 넷, 가칭 구조체·ops 표 오프셋 8·12·16·20)과 T 글(함수 하나, 오프셋 4·4)을 쓰고(D024·D237), SCCS 글은 이미지 바이트 그대로 `static char sccsid[]` 로 둡니다. `m3p974-stage` 사본의 탐침 경로에서 컴파일만 하고, 원본 구간과 텍스트·자료를 맞댑니다. 지지 조건에 바이트·크기 같음과 함께 재배치 0 개, 뜻밖의 미정의·`__bss`·공통 기호 없음을 넣습니다. 맞아도 원래 파일 나눔·SCCS 글의 주인을 증명하지는 않습니다. 경로·파일 이름은 그 절에서 정합니다.

### 975.3 하지 않는 것
- 07·`stage_sparc.py`·도구·기록은 바꾸지 않고, 실기 run 도 하지 않습니다(D296: 읽기 전용).
- SunOS 등 밖의 글은 보지 않습니다. 단위 이름·경계는 위 바이트 단서에서만 나오며 원래 파일 경계의 증명이 아닙니다.
- ESP 안쪽은 나누지 않습니다.

### 975.4 교차검토(codex, 975.1–975.3 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
codex 주장 20 개를 하나씩 원문·python 으로 다시 보았습니다. 틀린 주장은 없었고, 제 글의 틀림 하나(1892 표의 주인)와 과한 표현 둘을 고쳤습니다.
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. 1892 표 4 개를 `_scsi_mname` 이 읽는다는 것은 근거 없음 | `scratch/p975/_dis_mname.out`(0xf00b93d8–0xf00b9434 풀이): 1456 표·2008·`__bss`+8 만; `_factsb.out` 에 G10 1892–1908 참조 0 줄 | ✅ 채택(내 오류): 975.1 고침. 제 표의 1624 는 잡음 |
| 2. "T 의 양 끝이 바이트로 닫힘" 은 과함 | `m4-sparc-ed-adopt-20261204.json` 58 행 `limits`("not a proven original object boundary") 열람; SCCS 0 자리는 실측 셋뿐 | ✅ 채택: 975.2 를 "단서가 가장 강한 단위" 로 고침 |
| 3. 비트 글은 [488, 511), 23 B, 511 은 채움 | 이미지 바이트 읽기 → `\x10\x05STS…ARB\x00\x00`, python 길이 23·끝 511 | ✅ 채택: 975.1 고침 |
| 4. C 자료 [0,36) 는 그럴듯한 가설일 뿐, 같은 객체 안 채움을 배제 못함 | 975.1 원문(이미 "단서") 대조 | ⚖️ 부분: 배제 못함을 덧붙임 |
| 5. `_scsi_slave` 588 B, `__data` 참조 없음, 맞아도 원래 소속은 못 정함 | `_units.out`(SLAVE 588), `_factsb.out` 0xf00b8454 블록(공통만) | ✅ 사실(이미 975.2 에 있음); "탐침으로 정함" 은 이미지 동일성만 뜻하므로 그대로 둠 |
| 6. 스크립트 다섯이 저장 출력을 그대로 재현 | 이 절의 출력은 각 스크립트 한 번 실행 결과; 재현은 verify975 가 따로 맞댐 | ⏭️(행동 무관; 독립 검증은 975.5) |
| 7. 구역 21,124 B·28,396 B·함수 111, `_esp_commoncap` → G10+516 | `_facts.out` 1 행, `_calc.out`, `_factsb.out` G10 516 줄 | ✅ 사실 |
| 8. G10 2,072 B, SCCS 36 B + 0 4 B; G11 SCCS 38 B + 0 2 B | `_units.out` 12 행(gap), `_factsd.out` G11+36..40 `49000000` | ✅ 사실 |
| 9. `_sense_keys` 23 개·글 [136,484), `_state_bits`→488, capstrings 9 개·[552,560) 0·글 [560,680) | `_calc.out` 포인터 줄(40–128 23 개, 512–548 10 개 = 1 + 9), `_factsd.out` 552·556 0 | ✅ 사실 |
| 10. 표 828/10·1068/21·1456/18·1892/4, 포인터 86 | `_calc.out` 포인터 줄 | ✅ 사실 |
| 11. 글 680·720·760·800·2048, 756 = 0, 824 = 0x3c, 824 는 `_scsi_poll` 만 | `_factsc.out` 글 줄, `_factsd.out` 756·824, `_factsb.out` G10 824 줄 | ✅ 사실 |
| 12. G9 꼬리 3·2,000,000·120, 글 -80·-56·-32, `<BAD>` -104, ESP 자료 G9+8288·4,024 B | `_scdata.out`, `_calc.out`(python 2000000·120·8288), `_units.out` | ✅ 사실 |
| 13. 채움 2·1·4·6·3 B, 경계 모두 8 의 배수 | `_units.out` 12–13 행, `_factsc.out` 글 끝(-1·2069) | ✅ 사실 |
| 14. 975.2 표의 구간·크기 모두 맞음 | `_units.out`, `_calc.out`(1,936·2,012·1,504·1,428·784·1,248) | ✅ 사실 |
| 15. 0xf00b8244 528 B·호출자 둘, 0xf00b8d20 168 B 호출자·자료 낱말 없음 | `_factsd.out` 호출자 줄, 962 기록 between 목록 528·168 | ✅ 사실 |
| 16. SCCS 0 자리 실측 셋(31,31,3)·(76,49,3)·(83,54,3) | `_sccspos.out` | ✅ 사실; 원래 경계의 증명은 아님(975.2 에 적음) |
| 17. T·C 는 호출·분기·주소 `sethi` 없음, ops 오프셋 16/20/12/8·4/4, `nop` 지연 칸, 172/74 B; 생성 객체 재배치는 컴파일 뒤 확인 필요 | `_dis_small.out`, `_calc.out` | ✅ 채택: 탐침 지지 조건에 재배치 0 개를 넣음(975.2) |
| 18. 들어오는 직접 호출은 `_scsi_poll`→`_pkt_transport` 하나, 두 구간·SCCS 를 가리키는 낱말 없음 | `_factsd.out` 호출자 줄, `_factse.out`(함수 주소 낱말 0, 자료 낱말 0) | ✅ 사실 |
| 19. G10[0,36)·G11[0,40) 로 가는 진짜 `%hi/%lo` 없음(G11 쪽 겹침 셋은 낡은 레지스터) | `_factse.out`: 제 훑기는 `_espdmaidentify` 의 둘(G11+16)만, §967.1 이 잡음(실제 96)으로 판정·E 객체 OBJECT_MATCH | ⚖️ 부분: 결론 같음, 개수는 훑기 창 차이(codex 셋, 저 둘) |
| 20. T+C 컴파일·비교는 안전, 바이트·크기·재배치 0·뜻밖 기호 없음을 요구; 맞아도 원래 나눔은 증명 못함 | 위 1–19 | ✅ 채택(975.2 탐침 뼈대에 넣음) |

### 975.5 결과(2026-12-04; 07 불변, 실기 run 없음)
- **내 오류(먼저)**: (1) 975.1 초안에서 1892 표 4 개를 `_scsi_mname` 이 읽는다고 적었습니다. 풀이로 보니 `_scsi_mname` 은 1456 표·2008 `IDENTIFY`·`__bss` 버퍼만 쓰고, 1892 표를 읽는 텍스트는 찾지 못했습니다(codex 지적 1, 975.4). (2) 비트 이름 글 끝을 "510" 으로 적었으나 NUL 포함 [488, 511) 23 B 입니다. (3) T 를 "양 끝이 바이트로 닫힌" 단위라고 적은 것은 과했습니다(이웃 `espdma` 경계도 단서). 셋 모두 975.1·975.2 를 고쳤습니다. (4) 독립 검증기의 채움 검사를 처음에 "채움 앞 바이트가 0 이 아님" 으로 써서 BAD 가 났습니다. 채움 앞은 각 글의 NUL 이므로 조건을 "NUL 바로 뒤부터 경계까지 0, NUL 앞 바이트는 0 아님" 으로 고쳐 다시 돌렸습니다(사실은 바뀌지 않음). (5) 문서 갱신 뒤 다시 돌릴 때, 옛 표현("양 끝이 …")이 문서 어디에도 없어야 한다는 검사가 이 절의 내 오류 문장(3)에 걸려 BAD 가 났습니다. 검사를 975.2 절 안으로 좁혔습니다(문서는 그대로).
- **나눔**(975.2 표, 단서): ESP 18,704 B / 4,024 B, SC 1,604 B / 96 B, C 140 B / 36 B, R(/D) 1,936 B / 784 B, S 1,504 B / 1,248 B, T 32 B / 38 B. `_scsi_slave`(SC 끝 또는 C 앞)·`_scsi_chkdma`(R 끝 또는 S 앞)·자료 40–680(텍스트 없는 D 또는 R 앞)은 바이트로 갈리지 않습니다.
- **첫 단위 제안**: T(`_pkt_transport` + `scsi_transport.c` SCCS 글)와 C(`_scsi_ifgetcap`·`_scsi_ifsetcap`·`_scsi_abort`·`_scsi_reset` + `scsi_control.c` SCCS 글)를 한 탐침 run 에서 함께. 두 단위 모두 직접 호출·자료 참조·`__bss`·공통이 없고, 텍스트 172 B·자료 74 B 입니다. 지지 조건에 재배치 0 개와 뜻밖의 기호 없음을 넣습니다. 맞아도 원래 파일 나눔·SCCS 글의 주인은 증명하지 않습니다.
- **검증**: 독립 검증 `scratch/p975/verify975.py`(프로젝트 도구 없이 원본·객체 Mach-O 를 직접 읽음; 읽기 부분은 verify974 의 것을 그대로 옮김) **ALL OK 21 / 21**(`scratch/p975/verify975.out`). 앞 검증기 verify974 본문(D246) **ALL OK 33 / 33**(`scratch/p975/verify974-body-post975.out`, 예측대로).
- **다음**: 탐침을 할지, 한다면 T+C 함께인지 T 만인지는 사용자 결정입니다.

## 976. M4-SPARC-46 — D297: T(`scsi_transport.c`)·C(`scsi_control.c`) 바이트 탐침(코딩 전 계획, 2026-12-04; 07 불변, 실기는 컴파일만; §963 꼴)

### 976.1 사실(python; `scratch/p976/_facts.out`, §975.1 의 사실을 그대로 씀)
- **C**: 텍스트 [0xf00b86a0, 0xf00b872c) 140 B, 외부 함수 넷 `_scsi_ifgetcap`(36)·`_scsi_ifsetcap`(40)·`_scsi_abort`(32)·`_scsi_reset`(32), 이어 붙음. 앞 이웃 `_scsi_slave`(0xf00b8454 + 588 = 0xf00b86a0), 뒤 이웃 `_scsi_resalloc`(0xf00b872c). `__data` 0xf011f1b0(G10): SCCS 글 36 B(NUL 포함) + 0 4 B, 그 뒤 G10+40 은 `_sense_keys`(첫 낱말 0xf011f380). 앞 8 B 는 `_scsi_config` 의 글 끝(`756e2025640a0000`).
- **T**: 텍스트 [0xf00b949c, 0xf00b94bc) 32 B, 외부 함수 `_pkt_transport` 하나. 앞 이웃 `_scsi_cmd_decode`(0xf00b9434 + 104 = 0xf00b949c), 뒤 이웃 `_espdmaidentify`(0xf00b94bc, §968 받아들임). `__data` 0xf011f9c8(G11): SCCS 글 38 B + 0 2 B, 그 뒤 G11+40 은 `_espdma_ops`(`00000001 f00b94bc`). 앞 8 B 는 `<undecoded cmd 0x%x>` 끝과 0 3 B(`7825783e00000000`).
- 두 단위 모두 직접 호출·분기·주소 `sethi` 가 없고(§975 verify975 검사 13·14), 들어오는 직접 호출은 `_scsi_poll`→`_pkt_transport` 하나이고 두 구간의 함수 주소를 담은 낱말은 없습니다(검사 15). G10 [0, 40) 로 가는 `%hi`/`%lo` 짝은 없고(검사 16), SCCS 두 구간을 가리키는 `__data` 낱말도 없습니다(`scratch/p975/_factse.out`).
- **SCCS 의 꼴**: 받아들인 `kern_softint.c`·`strncat.c` 는 파일 범위 `static char sccsid[] = "…";` 로 쓰고, 객체에서 국소 정의 `_sccsid`(`__data` 0)가 됩니다. §963 K1 의 컴파일 stderr 는 비어 있었습니다(쓰이지 않는 정적이 경고를 내지 않음; 기록 `m4-sparc-ksm-963-20261204.json`).
- **바탕**: `m3p974-stage`(908 파일, manifest 247cad62…, 기록 974(703fa135)의 `inputs` 에 고정), 도구 지문 `08_build/artifacts/m3p974/tools-post.txt`(999e6571), G1X cmd `m3p809-g1x.cmd`(deaee386…). 두 경로 `src/bsd/dev/sparc/scsi_control.c`·`scsi_transport.c` 는 바탕 스테이지·07(sparc·common·본 트리)에 없고, `01_resources`·`03_original`·`07_kernel` 에 같은 이름 파일도 없습니다. `m4p976` run·스테이지는 없고 `08_build/runs/LOCK` 도 없습니다.

### 976.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_scm.py` + `test_m4_sparc_scm.py`, `m4_sparc_ksm.py` 를 바탕으로 새로 씀(바뀌는 곳이 함수 여러 개 전체라 단정 치환 대신, ksm 과의 차이를 `scratch/p976/scm-vs-ksm.diff` 로 남겨 검토); 앞 도구는 바꾸지 않음)
1. **후보 p01**(`scratch/p976/iter/p01/scsi_control.c`·`scsi_transport.c`, 프로젝트 글, D024·D237). 파일 이름은 각 SCCS 글이 적은 이름을 따릅니다(가칭). 머리에 "plan 976 (authored, D024/D237): 원본 텍스트·자료 구간에서 씀, 구조체·필드 이름은 가칭" 을 적습니다. 헤더는 들여오지 않습니다.
   - C: `static char sccsid[] = "@(#)scsi_control.c 1.2 89/03/24 SMI";`, 가칭 `struct scsi_ops`(함수 포인터 여섯, +8·+12·+16·+20 을 씀)와 첫 낱말이 그 포인터인 `struct scsi_address`. `scsi_ifgetcap(ap, cap, whom)` = `return (*ap->a_ops->getcap)(ap, cap, whom);`, `scsi_ifsetcap(ap, cap, value, whom)`(+20, 인수 넷), `scsi_abort(ap, pkt)`(+12), `scsi_reset(ap, level)`(+8). 모두 `int` 를 돌려줍니다(`restore %g0,%o0,%o0`).
   - T: `static char sccsid[] = "@(#)scsi_transport.c 1.2 89/03/24 SMI";`, 가칭 `struct scsi_pkt`(+4 가 표 포인터)와 그 표(+4 가 함수 포인터). `pkt_transport(pkt)` = `return (*pkt->p_ops->transport)(pkt);`.
2. **스테이지** `08_build/runs/tools/m4p976-pNN-stage` = `m3p974-stage`(manifest SHA 를 기록 974 에서 확인) + 후보 둘을 `src/bsd/dev/sparc/` 에. **명령** `m4p976-sparc-pNN`: x86 G1X `machdep.c` 줄의 SPARC 줄(§947 꼴)에서 소스만 옮긴 `-M`·컴파일 둘씩, RUN 4·EXPECT 2, 출력 `P976pNN__C1__scsi_control.o`·`P976pNN__T1__scsi_transport.o`. 실기 스크립트 `scratch/p976/run976.sh` 는 `run973.sh` 꼴(LOCK 확인, 지문 앞·뒤, `kr_run.py` prepare/launch/wait/collect).
3. **판정**(단위마다, 두 번 같음): ksm 의 관문·자료 검사·L1(`__text` 를 첫 함수 주소, `__data` 를 G10/G11 에 고정)에 다음을 더합니다(§967.3·§965.6·D297).
   - 절은 정확히 `__text`(140/32)와 보통 `__data`(36/38), `__bss` 없음. 텍스트 정의 = 원래 이름(외부)과 상대 자리, 자료 정의 = `[('_sccsid', 'SECT', '__data', False, 0)]` 하나.
   - **재배치 0 개**(모든 절), **미정의·공통 기호 0 개**, 국소 이름이 이미지 이름이 아님, 절 맞춤이 고정 주소를 나눔.
   - 자료: 객체 `__data` = 원본 구간의 앞부분, SCCS 글이 0 에, 덮이지 않은 끝(4/2 B)은 0.
   - `-M`·컴파일 stderr 가 모두 비어 있음.
   - 지지 = 위 모두 + 함수 모두 MATCH(바이트·참조 차이 0) + L1 OBJECT_MATCH(이유 없음). 전역 검사: 이미지 SHA, 스테이지, 지문 앞 = 뒤 = 바탕, 원본 사실(함수 주소·이웃·자료 앞뒤 8 B·SCCS 글·구간 안 기호 없음), 기록 974 SHA.
   - **ksm 에서 바꿀 점**(976.4): 이웃은 단위마다 한 쌍(C: `_scsi_slave` 588 / `_scsi_resalloc`, T: `_scsi_cmd_decode` 104 / `_espdmaidentify`)이고 `original_ok` 의 두 단위 이어짐·자료 이어짐 단정은 뺍니다(C·T 는 떨어져 있음). `bss` 갈래는 뺍니다. 자료 검사의 `ok` 에 덮이지 않은 끝이 0 임을 넣습니다(ksm 은 진단으로만 적음). `others_ok` 는 비-SECT 기호가 하나도 없음으로 바꿉니다(ksm 은 미정의·원래 이름 공통을 허용). 목록 진단(`undefined`·`commons`)은 `gate_ok` 에서 뺍니다. stderr 는 잘라 적되 판정은 파일 전체가 비었는지로 합니다. `BASE_SHA` 가 기록 974 의 `inputs` 고정값과 같음을 단정합니다(zam 의 `base_sha` 꼴). 맞춤 검사는 실제 절 맞춤 지수로 봅니다(T 텍스트 0xf00b949c 는 8 의 배수가 아님).
4. **되풀이**: 맞지 않은 단위만 고쳐 다음 pNN(최대 8). `scratch/p976/iter.tsv` 에 반복·단위·SHA·결과·고친 점을 적습니다. 맞은 단위는 같은 글로 다시 넣습니다.
5. **기록** `09_validation/reconstruction/m4-sparc-scm-976-20261204.json`(마지막 반복; 비교 두 번, 바이트째 같음). **독립 검증** `scratch/p976/verify976.py`(프로젝트 도구 없이 원본·객체 Mach-O 를 읽음). 앞 검증기 verify975 본문(D246) 예측: 상태 검사 하나(`07, 10_tools, 09_validation … unchanged`; 커밋하지 않은 새 도구·시험·기록 때문. 그 검사의 run 이름은 `m4p975`·`m3p975` 뿐이라 `m4p976` run 은 원인이 아님)만 BAD → `FAILURES 20 / 21`(통과 수).

### 976.3 하지 않는 것
- 07·`stage_sparc.py`·앞 도구·앞 기록은 바꾸지 않습니다. 탐침 지지는 받아들임이 아닙니다(받아들임은 사용자 결정 뒤 따로).
- SunOS 등 밖의 글을 보지 않습니다. 맞아도 원래 파일 나눔·`_scsi_slave` 의 소속·SCCS 글의 주인은 증명되지 않습니다.

### 976.4 교차검토(codex, 976.1–976.3 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
틀린 사실 주장은 없었고, 제 예측 문장 하나(verify975 BAD 의 원인)가 틀렸습니다. 도구 설계 지적은 모두 확인해 받아들였습니다.
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| verify975 의 상태 검사는 run 이름 `m4p975`·`m3p975` 만 보므로 `m4p976` run 은 BAD 의 원인이 아님 | `scratch/p975/verify975.py` 195–197 행 열람 | ✅ 채택(내 오류): 976.2 의 5 고침 |
| 976.1 의 주소·크기·이웃·앞뒤 바이트·manifest 고정·지문·G1X·경로 없음 모두 맞음 | `scratch/p976/_facts.out`(python 출력) 대조 | ✅ 사실 |
| ksm `data_check` 의 `ok` 는 덮이지 않은 끝이 0 인지 요구하지 않음 | 합성 입력 `data_check('x', b'ab\0', b'ab\0\x07')` → `ok True, uncovered_zero False` | ✅ 채택: `ok` 에 넣음 |
| ksm `others_ok` 는 미정의·원래 이름 공통을 허용 | 같은 식을 합성 기호로 평가 → True | ✅ 채택: 비-SECT 기호 0 개로 |
| `gate_ok` 가 빈 `undefined` 목록을 거짓으로 봄 | `K.gate_ok({'a': True, 'undefined': []})` → False | ✅ 채택: 목록 진단은 `gate_ok` 에서 뺌 |
| ksm 은 stderr 를 잘라 적고 판정에 쓰지 않음; 전체 파일로 비었는지 봐야 함 | `m4_sparc_ksm.py` 315–316 행(`[:3000]`), `judge` 에 stderr 인수 없음 | ✅ 채택 |
| ksm `NEIGHBOURS` 는 한 쌍, `original_ok` 가 두 단위 이어짐(+40)·자료 이어짐을 단정; C·T 는 떨어져 있음 | `m4_sparc_ksm.py` 29·291–306 행 열람, 텍스트 0xf00b86a0–0xf00b872c 와 0xf00b949c | ✅ 채택: 단위마다 이웃 한 쌍 |
| `BASE_SHA` 와 기록 974 `inputs` 의 관계 단정이 ksm 에 없음 | ksm 191–196 행(SHA 비교만), zam 246–250 행(`base_sha`) | ✅ 채택 |
| T 텍스트는 8 의 배수가 아님; 맞춤은 실제 지수로 | python `0xf00b949c % 8 = 4`, `% 4 = 0` | ✅ 사실; zam 의 `align_ok` 가 실제 지수를 씀 → 그대로 씀 |
| 재배치는 `ob['sections']` 의 `relocs`(`nreloc`)로 셀 수 있음 | `macho_obj.py` 76 행(`relocs=relocs(...)`) | ✅ 사실 |
| `_sccsid` 튜플은 절 상대 값 `('_sccsid', 'SECT', '__data', False, 0)` | `m5_sparc_vmkern.py` 137–145 행(`obj_symbols`), 기록 963 K1 `symbols` | ✅ 사실 |
| C 인수 3/4/2/2·오프셋 16/20/12/8, T +4/+4·`nop`, `int` 는 후보일 뿐 | `scratch/p975/_dis_small.out` | ✅ 사실(형은 증명 아님, 976.3 의 범위) |
| `commands_from`·`collect_ok` 사상 `{1: C, 3: T}`·`run_info` 는 그대로 맞음 | `m4_sparc_ksm.py` 74–93·239–247 행 | ✅ 사실(시험으로 다시 확인) |

### 976.5 결과(2026-12-04; 07 불변, 탐침 지지; 기록 `09_validation/reconstruction/m4-sparc-scm-976-20261204.json`, SHA 32e988eb)
- **내 오류(먼저)**: (1) 976.2 의 verify975 예측에서 BAD 의 원인에 `m4p976` run 을 넣었으나, 그 검사는 `m4p975`·`m3p975` 만 봅니다(codex 지적, 976.4 에서 고침). (2) 시험을 처음 쓸 때 두 기대가 틀렸습니다: NUL 을 뺀 SCCS 글은 그 뒤가 모두 0 이라 원본 검사가 참이 되므로 음성 사례가 아니었고(글자를 바꾼 사례로 고침), C 자료 주소 0xf011f1b0 은 16 의 배수라 맞춤 지수 4 도 통과가 맞습니다(지수 5 로 고치고, T 쪽 지수 4 음성 사례를 더함). (3) 독립 검증기에서 객체 안 `_sccsid` 의 값을 텍스트 크기(140)로 가정했으나, `__data` 는 8 맞춤으로 144 에서 시작합니다. 조건을 "`__data` 주소 = 텍스트 크기를 8 로 올린 값, `_sccsid` = 그 주소" 로 고쳐 다시 돌렸습니다. 셋 모두 도구·판정에는 영향이 없습니다.
- **도구**: `10_tools/reconstruction/m4_sparc_scm.py`(ksm 바탕으로 새로 씀, 차이 `scratch/p976/scm-vs-ksm.diff` 442 줄) + `test_m4_sparc_scm.py`(시험 7 개, OK; `scratch/p976/test_scm.out`). 976.4 의 채택 넷이 들어 있습니다(단위별 이웃, 덮이지 않은 끝 0 을 `ok` 에, 비-SECT 기호 0 개, stderr 전체 파일, `BASE_SHA` 와 기록 974 고정값).
- **후보 p01**(첫 반복): `scratch/p976/iter/p01/scsi_control.c`(48 줄, 9f81a06d)·`scsi_transport.c`(29 줄, f6dfdf12). 976.2 의 꼴 그대로(가칭 `struct scsi_ops`·`scsi_address`·`scsi_tran`·`scsi_pkt`, `int` 반환, 헤더 없음).
- **실기**: run `m4p976-sparc-p01`(입력 910 파일, 명령 4), status 모두 0, 지문 앞 = 뒤 = m3p974(`scratch/p976/run976-p01.out`).
- **판정**(`compare` 두 번, 바이트째 같음): 두 단위 모두 **supported**. C: `__text` 140·`__data` 36, 함수 넷 MATCH, L1 OBJECT_MATCH, 자료 ok(덮이지 않은 4 B 0), 재배치 0, 기호는 함수 넷 + 국소 `_sccsid` 뿐, stderr 0 B(객체 673a504b). T: `__text` 32·`__data` 38, `_pkt_transport` MATCH, OBJECT_MATCH, 자료 ok(2 B 0), 재배치 0, stderr 0 B(객체 ba952205). 반복 표 `scratch/p976/iter.tsv`.
- **한계**: C·T 의 단위(§975.2)는 텍스트 참조·SCCS 글 자리·맞춤에서 나온 단서이고 원래 파일의 증명이 아닙니다. `_scsi_slave` 의 소속은 정해지지 않았고, 구조체·필드 이름과 `int` 반환은 가칭입니다. 탐침 지지는 받아들임이 아닙니다.
- **검증**: 독립 검증 `scratch/p976/verify976.py`(프로젝트 도구 없이 원본·객체 Mach-O 를 직접 읽음; 재배치가 없으므로 텍스트·자료 바이트를 원본과 그대로 맞댐) **ALL OK 18 / 18**(`scratch/p976/verify976.out`). 앞 검증기 verify975 본문(D246) **FAILURES 20 / 21**(`scratch/p976/verify975-body-post976.out`; 상태 검사 하나만 BAD, 976.4 로 고친 예측대로).
- **다음**: C·T 를 07 에 받아들일지(§974 꼴: SPARC 덮어쓰기 새 파일 둘 `sparc/src/bsd/dev/sparc/scsi_control.c`·`scsi_transport.c`, PROVENANCE·MODIFICATIONS·README, `stage_sparc.py` 계획 977 항목, 앞 객체 전부 다시 컴파일과 동일성, 회귀)는 사용자 결정입니다. 받아들이면 M4 장부는 413 → 418(함수 다섯)으로 예상합니다.

## 977. M4-SPARC-47 — D298 반영: `scsi_control.c`·`scsi_transport.c` 를 SPARC 덮어쓰기 새 파일로, 256 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-12-04; 실기는 컴파일만, 07 본 트리 불변; §974·§964 꼴)

### 977.1 사실(python; `scratch/p977/facts977.py` → `_facts.out`(§974 의 것을 C·T 이름·바탕 974·기록 976 으로 고쳐 씀), 예측 셈 `scratch/p977/calc977.py` → `_calc.out`)
- **받아들일 글**: §976 p01 두 개입니다. 둘 다 ASCII, 줄 끝 공백 없음, 모드 664.
  - C `scratch/p976/iter/p01/scsi_control.c`(9f81a06d, 48 줄, 1,123 B), 탐침 객체 `08_build/runs/m4p976-sparc-p01/out/P976p01__C1__scsi_control.o`(673a504b; stab 49; `__text` 140·`__data` 36; 재배치 0·0). 탐침 로그 `-M` stdout 53 B, 컴파일 stdout 0 B, stderr 둘 0 B.
  - T `scratch/p976/iter/p01/scsi_transport.c`(f6dfdf12, 29 줄, 705 B), 탐침 객체 `P976p01__T1__scsi_transport.o`(ba952205; stab 28; `__text` 32·`__data` 38; 재배치 0·0). 탐침 로그 `-M` stdout 57 B, 나머지 0 B.
  - 기록 `09_validation/reconstruction/m4-sparc-scm-976-20261204.json`(32e988eb = `cmp-p01-1.json` = `cmp-p01-2.json`; plan 976, decision `['D296', 'D297']`, iteration p01, supported, global_ok·run_ok 참). 탐침 명령 `08_build/runs/tools/m4p976-sparc-p01.cmd`(c07e4d1c), 지문 `08_build/artifacts/m4p976/p01-tools-post.txt`(999e6571; 둘 다 기록 입력과 같고, 지문은 m3p974 tools-post 와 같음).
- **머리 주석**: 두 글의 4–8 줄은 "plan 976 (authored, D024/D237)" 과 텍스트·자료 범위입니다. 자료 끝 0xf011f1d4·0xf011f9ee 는 객체 `__data` 36·38 B 와 맞습니다(python: 0xf011f1b0 + 36, 0xf011f9c8 + 38). 그래서 §974 처럼 머리를 고칠 까닭이 없고, 07 글은 p01 바이트 그대로 둡니다(§964 K1 꼴).
- **탐침 경로 = 받아들임 경로**: §976 은 글을 `m3p974-stage` 사본의 `src/bsd/dev/sparc/` 에 두고 컴파일했습니다(`m4_sparc_scm.U[..]['rel']`). 그래서 반영 run 의 `-M` 줄은 탐침과 같고, 컴파일 줄은 출력 이름만 다를 것입니다.
- **07 자리**: `07_kernel/v183.34/sparc/src/bsd/dev/sparc/scsi_control.c`·`scsi_transport.c`, common 덮어쓰기·07 본 트리의 같은 경로 모두 없음. 디렉터리에는 `EventShmemLock.s`·`espdma.c`·`zs_async.c`·`zs_common.c` 가 있고 넷 모두 추적됩니다. 07 안에서 다섯 함수 이름이나 두 파일 이름이 나오는 파일은 `PROVENANCE.tsv` 하나이고, 그 자리는 `espdma.c` 행의 설명("the espdma part of the scsi_transport.c SCCS interval")입니다(행 첫 칸이 아님).
- **바탕 run** `m3p974-cc`: RUN 510·EXPECT 256, 마지막 `V974__S4_024__zs_async.o`, cmd 9f74e224, 주석 줄 1, `scsi_`·`pkt_` 0 번, S4 열쇠 24 개(끝 S4_024); DONE `m3p974-cc 510`, FAILED 없음.
- **스테이지** `m3p974-stage`: 908, `replaced` 73·`added` 26, 사전 검사 3, manifest 247cad62(`scsi` 경로 없음). **관문** 75(모두 참, plan 974, `sparc974` 없음).
- **`stage_sparc.py`** 3924 줄(18a9f752), `SPARC_C` 65(마지막 `zs_async.c` 974), 허용 계획 62 개(끝 966·968·972·974). 바뀔 옛 줄 다섯: 332(`SPARC_C` 끝), 2387(`ts`), 2388(`pre`), 3719(관문 사슬 끝), 3907(허용 계획). 더할 자리: 머리 설명 219 줄 뒤, `ZA974` 1985 줄 뒤, `def cmd_cmd` 3584 줄 앞. 시험 파일 4040 줄, 시험 85(e059f533; `test_precheck_974` 는 `for k in ks` 꼴이라 파일 둘로 넓히기 쉬움).
- **문서**: PROVENANCE 1363 행, MODIFICATIONS 898 줄, README 줄바꿈 60·항목 61(46 번째 항목 끝 `` `--plan 974` 부터 스테이징됩니다. ``); MODIFICATIONS·README 에 두 파일 이름 없음.
- **M4 장부** 413(OBJECT_MATCH 400·CODE_BSS_INFERRED 13; 기록 974 703fa135, accepted 참). `m3p977-cc`·`m3p977-stage`·`08_build/artifacts/m3p977`·`m3p977-cc.cmd`·`08_build/runs/LOCK`·새 도구와 기록 이름은 없습니다. Git HEAD `71e001f95`.
- **앞 검증기 기준점**(D246): `scratch/p976/verify976.out`(128e336a), ALL OK 18 / 18. verify976 에는 앞 검증기 절이 없으므로 본문 = 파일 전체입니다. §974 회귀는 105 개 출력 파일 기준 약 2 분이었습니다(python, 파일 시각).
- **예측 셈**(python): 스테이지 910·`added` 28·사전 검사 6, 관문 76, RUN 514·EXPECT 258(새 줄 자리 510–513), 새 열쇠 S4_025(C)·S4_026(T), 장부 418(OBJECT_MATCH 405·CBI 13), `SPARC_C` 67, 허용 계획 63, 시험 86, 회귀 102, PROVENANCE 1365·MODIFICATIONS 900, README 앞 토큰 37·새 토큰 3.

### 977.2 방법(§974 꼴, 단위 둘은 §964 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_scadopt.py`)
1. **07 기록**(`scratch/p977/write977.py`; 단정을 모두 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 둘 = p01 바이트 그대로(모드 644).
   - PROVENANCE 두 행(7 칸) `authored`: D024(참고 글 없음), SPARC 전용 새 파일, D237·D296·D297·D298; 출처 칸 `(none; written from the original bytes)`; sccsid 글은 원본 `__data` 바이트(D237, §934 꼴); 구조체·필드 이름과 `int` 반환은 가칭; 범위·기호(C: 텍스트 [0xf00b86a0, 0xf00b872c) 140 B 의 넷, `__data` 0xf011f1b0 36 B; T: [0xf00b949c, 0xf00b94bc) 32 B 의 하나, `__data` 0xf011f9c8 38 B); 단위 C·T 는 §975.2 의 단서이지 원래 파일 경계의 증명이 아니고 `_scsi_slave` 의 소속은 정해지지 않음; 파일 SHA; 기록 둘(§976·§977).
   - MODIFICATIONS 두 행(`| 2026-12-04 | `, `plan 977 (D298)`, 근거 칸 §976 기록).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 60 그대로; 새 경로 둘·`--plan 977` 각 한 번; 앞 토큰 37 개(§974 의 35 + `zs_async.c` 경로·`--plan 974`)는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯): 머리 설명 §977 문단, `SPARC_C` 두 항목(977), 상수 `STAGE_974`·`STAGE_974_SHA`(247cad62…)·`SC977 = {경로: SHA}`(둘), `precheck_977`(`precheck_974` 꼴, 항목 2 × 3 = 6), 사슬 `ts`·`pre`(맨 앞), 관문 `(974, STAGE_974)`(76, 새 `sparc974`, 조건 `PLAN >= 977`), 허용 계획 977. 시험 `test_precheck_977`(85 → 86; `test_precheck_974` 를 옮겨 이름·상수를 바꾸고, 사전 검사 6, 변형 고정 글은 두 파일에서 각각 한 번 있는 줄 `return (*ap->a_ops->getcap)(ap, cap, whom);\n`·`return (*pkt->p_tran->transport)(pkt);\n` 을 python 으로 확인해 씀). 고치기 스크립트 `scratch/p977/edit_stage977.py` 는 difflib 로 바뀐 옛 줄이 [332, 2387, 2388, 3719, 3907] 임을 단정합니다.
3. **스테이지** `m3p977-stage` 예측 910·`replaced` 73·`added` 28, 사전 검사 6. **관문** 76.
4. **명령** `m3p977-cc`: `m3p974-cc` 줄(`V974__` → `V977__`, 출력 낱말만) 다음에 §976 p01 네 줄(`-M` 그대로, 컴파일 줄 출력만 `P976p01__C1__scsi_control.o` → `V977__S4_025__scsi_control.o`, `P976p01__T1__scsi_transport.o` → `V977__S4_026__scsi_transport.o`). 탐침 네 줄은 `m4_sparc_scm.commands('01')` 로 만들고 얼린 `m4p976-sparc-p01.cmd` 와 같음을 단정합니다. RUN 514·EXPECT 258.
5. **실기** `scratch/p977/run977.sh`(`run974.sh` 꼴; 바꿀 자리 수는 python 으로 셈하고 단정). 돌리기 전 LOCK·gnfsd. 지문 기준 `08_build/artifacts/m4p976/p01-tools-post.txt`.
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-sc-adopt-20261204.json`). 새 도구는 `m4_sparc_zaadopt.py` 를 바탕으로 단위 둘 고리(`m4_sparc_ksadopt.py` 꼴)를 넣어 새로 씁니다(바뀌는 곳이 많아 단정 치환 대신, 차이를 `scratch/p977/scadopt-vs-zaadopt.diff` 로 남겨 검토; 앞 도구는 바꾸지 않음).
   - 256 객체가 `m3p974-cc` 와 파일째 같고, 명령 0–509 의 상태·로그가 같음.
   - 새 객체 둘: 각각 코드 뷰가 §976 p01 탐침 객체와 같음(판정 조건; 파일째 같음과 stab 은 기록만), `-M`·컴파일 로그가 탐침 로그(C 는 탐침 00·01, T 는 02·03)와 바이트째 같고 stderr 빈 것, `m4_sparc_scm` 의 `original_ok`·`gates`(이미지 이름)·`data_check`·L1(고정 자리)·`judge` 로 `supported`.
   - 07 파일 둘(= p01 바이트), PROVENANCE·MODIFICATIONS 각 두 행, README 문장, D296·D297·D298 행, 스테이지·관문.
   - **M4 장부** 413 → 418(이름 다섯 모두 OBJECT_MATCH; OBJECT_MATCH 405·CBI 13).
7. **시험** `test_m4_sparc_scadopt.py`(§974 시험 꼴; `adopt_lines`·`readme_sentence_ok`·`unit_ok`·`ledger` 의 음성 사례 포함). **회귀** 101 + §974 반영 비교 = 102(`scratch/p974/regress.py` → `scratch/p977/regress.py`, 새 일 `('m4_sparc_zaadopt.py', 'compare', 974)`, 기준 `scratch/p974/re%d.json`, plan 925 기준 `scratch/p974/re925.json`, 도구 칸 차이는 `stage_sparc.py` 만 허용, `ALL True 102` 아니면 종료 1). **독립 검증** `scratch/p977/verify977.py`(verify974 꼴, 프로젝트 도구 없음; 새 객체는 재배치가 없으므로 텍스트·자료 바이트를 원본과 그대로 맞댐).
   - **앞 검증기**(D246) verify976 본문(= 전체) 예측: 상태 검사 "07 unchanged … 10_tools: only the new scm tool and test; 09_validation: only the new record" 하나만 BAD, `FAILURES 17 / 18`. 기록 976 의 도구 목록에는 `stage_sparc.py` 가 없고 입력 파일도 바뀌지 않으므로 SHA 검사는 참으로 남는다고 봅니다(실행으로 확인).

### 977.3 하지 않는 것
링크·부팅은 하지 않습니다. 커밋은 하지 않습니다. 다른 단위(SC·R/D·S·ESP)와 앞 기록·도구·검증기는 건드리지 않습니다. p01 글은 한 바이트도 바꾸지 않습니다.

### 977.4 교차검토(codex, 977.1–977.3 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
codex 는 다섯 항목 모두 "문제 없음" 으로 답했습니다. 아래 표는 그 주장들을 제가 직접 열거나 python 으로 다시 확인한 것입니다(codex 의 동의는 근거로 쓰지 않음).

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 977.1 사실(SHA·줄 번호 332/2387/2388/3719/3907/219/1985/3584, 시험 85, PROVENANCE 1363, MODIFICATIONS 898, README 꼬리)이 맞음 | 같은 값은 제 `facts977.py` 실행(`_facts.out`)에서 나온 것이며, 줄 번호는 그 스크립트가 `stage_sparc.py` 를 줄마다 찾아 얻은 값 | ✅ 사실(제 출력과 같음) |
| 예측 수(910/28/6, 76, 514/258, S4_025/026, 418 = 405 + 13 등)가 도구 꼴과 맞음 | `scratch/p977/calc977.py` → `_calc.out`; `precheck_974` 가 파일마다 셋을 내는 것은 `stage_sparc.py` 3577–3580 에서, 관문 사슬 꼴은 3719–3723 에서 열어 확인 | ✅ 사실 |
| 반영 로그 자리 C 510/511 ↔ 탐침 0/1, T 512/513 ↔ 2/3(`ksadopt` 의 `k = n + 2*j` 꼴) | `m4_sparc_ksadopt.py` 305–313 을 열어 확인; 탐침 로그 00.out 53 B(C)·02.out 57 B(T)는 `_facts.out` | ✅ 사실 → 977.2 6 그대로 |
| `scm.judge` 는 `unit` 다음 `global_ok`, 끝이 `data_ok, stderr_empty`; `original_ok(O)` 는 두 단위를 함께 보는 참/거짓 하나 | `m4_sparc_scm.py` 161·297 줄을 grep 으로 확인 | ✅ 사실 → 새 도구의 전역 검사에 `original_ok` 를 한 번 넣음 |
| D296·D297·D298 행이 있음 | `DECISIONS.md` 300–302 줄을 열어 확인 | ✅ 사실 |
| verify976 본문 예측 `FAILURES 17 / 18`(상태 검사 173–176 만 BAD) | 그 줄을 열어 확인; `check(` 15 개 중 객체 절의 셋이 단위 둘로 돌아 18; 기록 976 의 입력 13·도구 10 과 이 계획이 바꿀 파일 7 개의 교집합이 빈 것을 python 으로 확인 | ✅ 사실(실행으로 다시 확인할 것) |
| 앞 회귀(§974 반영 비교 포함)가 문서 덧붙임 뒤에도 통과(`readme_sentence_ok` 는 같은 항목 뒤 덧붙임 허용, provenance 는 자기 행만) | `m4_sparc_zaadopt.py` 133–140(꼬리 시작·토큰 수)과 296–300(첫 칸 = OVL 행)을 열어 확인. 제 새 문장은 `` `zs_async.c` `` 경로와 `` `--plan 974` `` 를 쓰지 않으므로 토큰 수가 그대로 | ✅ 사실(회귀 실행으로 확인할 것). codex 의 메모리 모의 실행 결과는 근거로 쓰지 않음 |

### 977.5 결과(2026-12-04; 07 반영, D298)
- **내 오류(먼저)**: `scratch/p977/run977.sh` 를 만들 때 단정이 두 번 멈췄습니다. 새 머리 줄 자체에 바탕 run 이름 `m3p974-cc` 가 들어 있다는 것을 셈에 넣지 않아 기대 개수가 틀렸고, 그대로 전역 치환했다면 그 이름까지 `m3p977` 로 바뀔 뻔했습니다. 머리 줄과 지문 줄을 자리표로 막고 전역 치환한 뒤 되돌리는 차례로 바꾸고, 개수는 python 으로 계산해 단정했습니다. 두 번 모두 파일을 쓰기 전에 멈췄습니다.
- **07**: 새 파일 `07_kernel/v183.34/sparc/src/bsd/dev/sparc/scsi_control.c`(9f81a06d, 48 줄)·`scsi_transport.c`(f6dfdf12, 29 줄), 모드 644, = §976 p01 바이트 그대로. PROVENANCE 1363 → 1365, MODIFICATIONS 898 → 900, README 항목 46 에 한 문장(`--plan 977`). 쓰기 도구 `scratch/p977/write977.py`, 사본 `scratch/p977/*.before977`.
- **`stage_sparc.py`** 3924 → 3951 줄(바뀐 옛 줄 다섯 332·2387·2388·3719·3907, `scratch/p977/edit_stage977.py` 가 difflib 로 단정), `SPARC_C` 67, `STAGE_974`·`STAGE_974_SHA`·`SC977`(07 글 SHA 둘 고정), `precheck_977`(항목 여섯). 시험 85 → 86 OK(`test_precheck_977`; 두 파일 각각의 한 바이트 변형과 빠짐을 음성 사례로 더함; `scratch/p977/test_stage_sparc.out`).
- **스테이지** `m3p977-stage`: 파일 910, 바뀜 73, 더함 28, 사전검사 6/6; 관문 76 모두 참(새 `sparc974`; `08_build/artifacts/m3p977/gates/gates.json`).
- **반영 비교**(새 도구 `m4_sparc_scadopt.py`; zaadopt 와의 차이 `scratch/p977/scadopt-vs-zaadopt.diff` 468 줄; 시험 6 OK `scratch/p977/test_scadopt.out`): run `m3p977-cc`(RUN 514, EXPECT 258, 상태 모두 0, 지문 앞뒤 = §976 p01; `scratch/p977/run977.out`)에서 받아들임 열쇠 열 모두 참. 앞 객체 256 개가 `m3p974-cc` 와 파일째 같고 명령 0–509 의 상태·로그도 같습니다. 새 객체 `V977__S4_025__scsi_control.o`·`V977__S4_026__scsi_transport.o` 는 각각 §976 p01 탐침 객체와 파일째 같고(디버그 항목 49 = 49, 28 = 28), L1 OBJECT_MATCH(이유 없음), 자료 검사 참. 비교 두 번이 바이트로 같습니다(`scratch/p977/cmp1.json` = `cmp2.json`).
- **기록**: `09_validation/reconstruction/m4-sparc-sc-adopt-20261204.json`(f367fadb, = cmp1). **M4 장부 413 → 418**(OBJECT_MATCH 405 + CODE_BSS_INFERRED 13; 이름 다섯).
- **회귀**: `scratch/p977/regress.py` **ALL True 102**(§974 반영 비교 하나 더함; plan 925 예외는 예측대로 문서 넷만 다름; 도구 칸 차이는 `stage_sparc.py` 만; 약 1 분; `scratch/p977/regress.out`). 977.4 표의 회귀 행을 이 실행으로 확인했습니다.
- **검증**: 독립 검증 `scratch/p977/verify977.py`(verify974 의 Mach-O 읽기만 옮김, 프로젝트 도구 없음; 재배치가 없어 텍스트·자료 바이트를 원본과 그대로 맞댐) **ALL OK 28 / 28**(`scratch/p977/verify977.out`). 앞 검증기(D246) verify976 본문: **FAILURES 17 / 18**(`scratch/p977/verify976-after977.out`) — BAD 는 상태 검사 하나뿐이며 977.2 의 예측대로입니다.
- **다음**: `scsi_control.c` 묶음의 남은 단위(SC: `_scsi_slave` 자리 포함 1,604 B, R/D, S, ESP)나 §962 의 다른 M4-c, M6 은 사용자 결정 뒤입니다. §975–§977 은 커밋하지 않았습니다.

## 978. M4-SPARC-48 — D300: SC(`scsi_control.c` 묶음 맨 앞, `_scsi_slave` 포함 꼴·뺀 꼴)의 바이트 탐침(코딩 전 계획, 2026-12-05; 07 불변, 실기는 컴파일만; §976·§973 꼴)

### 978.1 사실(python; `scratch/p978/facts978.py` → `_facts.out`, `facts978b.py` → `_factsb.out`(공통 자리), `calc978.py` → `_calc.out`, 풀이 `_dis.out`(`scratch/p963/dis963.py f00b805c f00b86a0`))
- **텍스트** [0xf00b805c, 0xf00b86a0) 1,604 B, 이어져 있음(python): `_scsi_add_device` 164, `_scsa_config` 20, `_scsi_config` 304, 이름 없는 정적 0xf00b8244 528(원본에 기호 없음; `_scsi_add_device`·`_scsi_config` 가 직접 부름), `_scsi_slave` 588. `_scsi_slave` 를 빼면 [.., 0xf00b8454) 1,016 B. 앞은 ESP 끝 `_esp_state_name`(0xf00b7f88, 212 B), 뒤는 받아들인 C 의 `_scsi_ifgetcap`(0xf00b86a0). 틀 크기 −112·−104·−112·−112·−176.
- **자료** [0xf011f150, 0xf011f1b0) 96 B(§975 의 G10−96..0): 0 `_scsi_ncmds_per_dev` = 3, 4 `_scsi_reset_delay` = 0x1e8480, 8 `_scsi_options` = 0x78(모두 외부), 12–16 은 0(기호 없음), 16 `%s%d: illegal SCSI bus\n`(24 B), 40 `make device %s%d\n`(18 B), 64 `%s%d at %s%d target %d lun %d\n`(31 B, 끝 95), 95–96 은 0. 글 셋은 모두 8 의 배수 자리이고 40→58 뒤 6 B 0 이 있어, 12–16 의 0 은 첫 글의 8 B 맞춤 틈으로 설명됩니다(단서; 후보가 맞아도 원래가 맞춤 틈인지 쓰지 않는 국소 정적인지는 정해지지 않음). 이미지 구역을 가리키는 맞춘 낱말이 없어(python) 후보의 `__data` 재배치 0 개를 지지 조건으로 둡니다(원래 객체의 사실로 단정하지는 않음). 앞 8 B `3c4241443e000000`(ESP 의 `<BAD>`), 뒤 8 B `4028232973637369`(C 의 sccsid 글).
- **참조**(풀이): 공통 `_scsibuscookies`·`_scsibusctlrs`(다음 기호까지 64 B; 할당 크기의 증명은 아님)·`_scsi_spl`·`_scsa_Transport`·`_nscsi_devices`·`_scsi_ncmds`·`_sd_root`·`_iopbmap`; 외부 자료 `_scsi_conf`(G9 `__data`); 텍스트 주소 `_scsi_std_pktalloc`(비교용 `sethi`/`or`); 부르는 곳 `_splr`·`_spln`·`_strcmp`·`_printf`·`_scsi_rinit`·`_kalloc`·`_kfree`·`_blkclr`·`.umul`·`_scsi_addcmds`·`_rmalloc`·`_rmfree`·`_scsi_pktalloc`·`_scsi_resalloc`·`_scsi_dmaget`·`_scsi_poll`·`_makecom_g0`·`_scsi_resfree`, 그리고 간접 호출 둘(0xf00b8340 드라이버 표 +4, 0xf00b83c0 +8). 직접 호출 대상은 19 곳 38 자리이고, `_blkclr`=`_bzero`·`_spln`=`_splx` 는 같은 주소의 두 이름이라 바이트로 갈리지 않습니다(후보는 `bsd/dev/sparc` 의 받아들인 글처럼 `blkclr`·`spln` 을 씀).
- **공통 자리**(단서, 관문 아님): 0xf013f0a0 부터 `_nscsi_devices`·`_sd_root`(두 개가 한 줄), 0xf013f0b0 부터 `_scsa_Transport`·`_scsi_ncmds`·`_scsi_spl`·`_scsibuscookies`·`_scsibusctlrs`(ASCII 차례 한 줄)입니다. 후보는 뒤 다섯을 잠정 정의(COMMON), 나머지 셋은 `extern` 으로 두되, 관문은 §973 처럼 원본 이름의 COMMON 과 값 0 의 외부 미정의를 모두 받습니다.

### 978.2 방법
1. **도구** `10_tools/reconstruction/m4_sparc_sccm.py` 와 시험 `test_m4_sparc_sccm.py` 를 새로 씁니다. 두 단위 뼈대(명령 넷·단위별 판정)는 §976 `m4_sparc_scm.py` 에서, 재배치를 아는 자료 검사·글 위치·국소 텍스트(이름 없는 정적)는 §973 `m4_sparc_zam.py`·§965 `m4_sparc_icm.py` 에서 가져옵니다(앞 도구는 바꾸지 않음; 차이는 `scratch/p978/sccm-vs-scm.diff` 로 남겨 검토).
   - 바탕 `m3p977-stage`(manifest 76849c38…, §977 기록 f367fadb 의 입력으로 단정), 지문 기준 `08_build/artifacts/m3p977/tools-post.txt`, 되풀이 한도 `MAX_ITER = 8`, run `m4p978-sparc-pNN`, 스테이지 `08_build/runs/tools/m4p978-pNN-stage`.
   - 단위 둘(같은 run, 명령 넷): **S1** `scsi_config`(경로 `src/bsd/dev/sparc/scsi_config.c`, 함수 다섯 1,604 B, 이웃 `_esp_state_name`·`_scsi_ifgetcap`) 와 **S0** `scsi_config0`(경로 `src/bsd/dev/sparc/scsi_config0.c`, `_scsi_slave` 를 뺀 넷 1,016 B, 이웃 `_esp_state_name`·`_scsi_slave`). 파일 이름은 가칭입니다. S0 글은 S1 글에서 `scsi_slave` 정의 하나만 지운 것을 python 단정으로 만듭니다(되풀이마다).
   - 국소 텍스트 하나(0xf00b8244, 가칭 이름; 원본에 기호 없음을 단정, 이름이 이미지 이름이 아닐 것).
   - 자료: 원본 구간 96 B, 객체 `__data` 크기 95 또는 96(나머지는 0 이어야 함), 외부 정의 셋(0·4·8), 국소 자료 정의 없음, 글 셋이 16·40·64 자리에 그대로, `__data` 재배치 0 개, 앞뒤 8 B 고정.
   - 관문(978.4 로 정함): §976 의 `no_relocations` 는 **`__data` 재배치 0 개**로 바꾸고 텍스트 재배치는 L1 이 맞댑니다; `no_other_symbols` 는 §973 의 `others_ok`(값 0 의 외부 미정의·원본 이름의 외부 COMMON)로; 정의는 단위의 함수(국소 하나 포함)·외부 자료 정의 0·4·8·국소 자료 정의 없음·다른 절 없음; 절은 텍스트 정확한 크기와 정규 `__data` 95 또는 96; 맞춤(텍스트 0xf00b805c 는 8 의 배수가 아님)·국소 이름·외부→국소 재배치 검사는 그대로. `original_ok` 는 이름 없는 정적의 원본 기호 없음(§965 꼴)·외부 자료 기호 셋·글 셋·0 틈을 봅니다. 자료 검사는 §973 의 재배치를 아는 꼴에 기대 재배치 주소 `[]`, 원본 96 B 구간. S0 글은 S1 에서 `scsi_slave` 정의 한 덩이(머리 주석부터 닫는 중괄호까지)를 지운 것과 바이트로 같아야 합니다(되풀이마다 단정).
   - 컴파일 줄·판정은 §976 그대로(관문, 고정 자리의 L1, 함수 모두 MATCH, 자료 검사, `-M`·컴파일 stderr 빈 것). 텍스트 재배치는 L1 이 참조 이름으로 맞댑니다(`refs_differ`·`refs_unverified` 0).
2. **후보 글** `scratch/p978/iter/pNN/scsi_config.c` 를 원본 바이트에서 씁니다(D024·D237; 참고 텍스트·SunOS 소스는 보지 않음). 구조체·필드·정적 함수 이름은 가칭입니다. 외부 함수는 K&R 선언.
3. **되풀이**: 한 run 에 후보 하나(두 단위), 비교 두 번이 바이트로 같아야 기록. 두 단위 모두 지지(OBJECT_MATCH, 함수 모두 MATCH, 자료 검사 참, stderr 빈 것)되거나 8 번에 닿으면 멈춥니다. 기록 `09_validation/reconstruction/m4-sparc-sccm-978-20261205.json`(마지막 되풀이).
4. **검증**: 독립 검증 `scratch/p978/verify978.py`(프로젝트 도구 없이 원본·객체 Mach-O 를 직접 읽고 텍스트 재배치를 풀어 맞댐; verify973 의 읽기·재배치 평가를 옮김). 앞 검증기(D246) verify977 본문 예측: 이 절은 07·문서 밖의 추적 파일·`stage_sparc.py` 를 바꾸지 않지만, 새 도구·시험·기록이 생깁니다. verify977 은 07 두 파일·PROVENANCE·MODIFICATIONS·README 의 앞뒤, DECISIONS 의 D296–D298 행(한 줄씩; 새 D300 행은 걸리지 않음), `stage_sparc.py`, run `m3p977-cc`, 기록 f367fadb 의 도구·입력 SHA 를 봅니다(97–125·205–228 행 열람). 이 절은 그 어느 것도 바꾸지 않으므로 **ALL OK 28 / 28** 을 예측합니다.

### 978.3 하지 않는 것
- 07 변경·받아들임(따로 사용자 결정), 링크·부팅, 커밋, M6.
- `_scsi_slave` 의 원래 소속을 정하는 것: S1·S0 가 둘 다 맞아도 이미지 바이트는 같으므로 소속은 정해지지 않습니다. 공통의 주인도 정하지 않습니다.
- 컴파일러 소스에 기댄 단정, SunOS 소스.

### 978.4 교차검토(codex, 978.1–978.3 코딩 전, 2026-12-05; gpt-6.1-sol, 읽기 전용) 판정
codex 주장 44 개를 묶어 판정합니다. 제 오류 하나(간접 호출 수)를 받아들였고, 나머지 사실 주장은 모두 맞았습니다. 내 확인은 `scratch/p978/check_codex.py` → `_check_codex.out`(python 재계산)과 아래 원문 열람입니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. 간접 호출은 셋이 아니라 둘(0xf00b8340 +4, 0xf00b83c0 +8) | `_check_codex.out`: `jmpl …,%o7` 두 자리(rs1=9) | ✅ 채택(내 오류): 978.1 고침 |
| 2–10. 함수 크기·이어짐·틀 크기·이웃·도우미 기호 없음·자료 값·글 자리와 길이·0 틈·앞뒤 8 B | `_calc.out`·`_facts.out`(python), `_check_codex.out`(도우미 상대 구간 488–1016, 틈 `00000000`·`000000000000`·`00`, 글 주소 %8 = 0) | ✅ 사실 |
| 11. 12–16 의 0 은 후보가 맞아도 원래가 틈인지 정적인지 못 정함 | 978.1 원문 | ✅ 채택: 문구 고침 |
| 12–13. 직접 호출 19 곳 38 자리; `_blkclr`=`_bzero`, `_spln`=`_splx` 같은 주소 | `_check_codex.out` 목록 | ✅ 채택: 978.1 에 적음. 후보는 받아들인 `espdma.c`·`zs_common.c`·`zs_async.c` 처럼 `blkclr`·`spln`(07 sparc 글 grep) |
| 14–16. 공통 목록 완전; `_scsi_conf`·`_scsi_std_pktalloc` 은 진짜 참조; `_zs_tty`·`_esp_ops`·`_vm_object_hashtable` 은 잡음 | `_dis.out` 해당 줄(즉시값·필드 오프셋), `scratch/p963/dis963.py` 23–35 행(레지스터 추적을 지우지 않음) | ✅ 사실 |
| 17. 64 B 는 다음 기호까지의 거리, 주인 미정 | `facts978b.py` | ✅ 채택: 문구 고침 |
| 18. `__data` 재배치 0 은 후보 조건이지 원래의 사실이 아님 | `_check_codex.out`: 이미지 구역을 가리키는 낱말 `[]` | ✅ 채택: 문구 고침 |
| 19. 바탕 고정값 맞음 | `_calc.out`(manifest 76849c38… = 기록 고정, 910 파일, 새 경로 없음) | ✅ 사실 |
| 20–24, 28–32. 도구 변경점(`no_relocations`→`__data` 재배치 0, `others_ok`, 정의·크기 관문, `original_ok` 을 §965 꼴로, 자료 검사 재배치 주소 `[]`·96 B 구간, 맞춤 관문 유지, 이웃 단위별, S0 글 단정, 명령·로그 번호) | `m4_sparc_scm.py` 109–141·297–318 행, `m4_sparc_zam.py` 149–211 행, `m4_sparc_icm.py` 328–332 행 열람 | ✅ 채택: 978.2 에 관문 한 항목으로 적음 |
| 25–27. L1 은 객체 기호로 함수를 나누므로 원본 기호 없는 국소 도우미도 맞댐; 자료 검사는 재배치 0 에서도 동작(L1 자료 결과 필요) | `l1_sparc.py` 296–326 행(객체 `SECT` 기호로 나눔), `m4_sparc_zam.py` 182–200 행 | ✅ 사실 |
| 33. 독립 검증기는 verify973 의 재배치 평가(HI22/LO10 짝·외부/공통)를 옮겨야 함 | `scratch/p973/verify973.py` 205–215 행 열람 | ✅ 채택 |
| 34–35. verify977 예측(28/28) 맞음 | 97–125·205–228 행 열람(DECISIONS 는 D296–D298 행만, 기록은 열거된 파일만) | ✅ 사실. codex 가 돌린 출력은 근거로 쓰지 않고, 978.5 에서 제가 본문을 돌립니다 |
| 36–43. 후보 작성 단서(부호·MAX 꼴·`bgu`·`!= 0` 정규화·`36U - resid > 3U`·`.umul`·68 B 지역 구조체·32/56/8 B 할당) | `_dis.out` 해당 줄을 직접 읽어 같은 풀이(가설) | ⏭️ 가설(후보 되풀이에서 컴파일로 시험; 원래 선언의 증명 아님) |
| 44. 도구·시험·검증기·기록은 아직 없음 | `ls` | ✅ 사실 |

### 978.5 되풀이 p01–p03 결과와 D301 의 RTL 진단 1 단계 d01(코딩 전 계획, 2026-12-05)
- **도구** `10_tools/reconstruction/m4_sparc_sccm.py`(978.2·978.4 대로; `m4_sparc_scm.py` 와의 차이 `scratch/p978/sccm-vs-scm.diff` 376 줄), 시험 `test_m4_sparc_sccm.py` 8 OK(`scratch/p978/test_sccm.out`; 그 안의 python `ResourceWarning` 줄은 컴파일러 stderr 와 무관). 실행 `scratch/p978/run978.sh`(run976.sh 에서 개수 단정 치환; 첫 시도는 제 개수 예상이 틀려 쓰기 전에 멈췄고, 줄마다 확인해 고쳤습니다).
- **되풀이**(`scratch/p978/iter.tsv`; 비교 두 번씩 모두 같음; 모든 run 상태 0, stderr 0 B; 두 단위 모두 `__data` 95 B 자료 검사 참):
  - p01(2596006b): S1·S0 관문. 텍스트 1,596 B(함수 −4·0·+8·−8·−4).
  - p02(912c0b47): `_scsi_add_device` 의 반복 변수를 반환값으로 다시 씀, `_scsi_config` 의 버스 번호를 지역 `unsigned char` 로 한 번 읽음, 정적 함수의 실패 정리를 goto 대신 자리마다 둠, `rval = 1; if (…) rval = 0;` → 앞의 세 함수 MATCH, 정적 함수 528 B(같은 크기; `sd_root` 꼬리에서 400 의 `bne,a`/`be,a` 와 404–412 의 지연 칸·적재/저장 배치가 다름), `_scsi_slave` 584 B(−4). S1 관문(텍스트 1,600 B), S0 not supported. 원본의 실패 정리 꼴은 최종 배치만 말하며, 원래 글이 goto 였는지 자리마다였는지는 바이트로 정해지지 않습니다.
  - p03(bec374be): 꼬리를 `if ((dp = sd_root) != 0) { … } else sd_root = devp;` 로, `rval` 을 `char` 로(가설 시험) → **S0 supported**(L1 OBJECT_MATCH, 함수 넷 MATCH, 자료 검사 참, stderr 0 B). S1 은 `_scsi_slave` 만 DIFF(588 B 같음, 21 B, 참조 차이 0).
- **남은 차이**(`_scsi_slave`, `scratch/p978/odis.py`; `scratch/p978/chk978d/slave-p0{1,2,3}.out`): 재배치 밖 다른 낱말 16 개 = (가) 500·504·508 의 끝 판정 셋 — 원본 `subcc %o0,3` / `bgu,a` / 지연 칸 `or %g0,0,%l2`, 후보는 store-flag `subcc %o0,4` / `addx %g0,0,%l3`(p01·p02) 또는 `addx %g0,0,%o0` / `or %g0,%o0,%l3`(p03, 복사 하나 더); (나) 나머지 13 개는 `rval`·`rqpkt` 의 레지스터가 원본 l2·l3 에서 후보 l3·l2 로 바뀐 것. `odis.py` 의 재배치 자리 별표 셋은 미배치 변위라 차이가 아닙니다(L1 참조 차이 0).
- **D301**(사용자 선택 "RTL 덤프 진단 (Recommended)", 2026-12-05): §951·§970 꼴의 진단을 합니다.
  - **1 단계 d01**: p03 글을 그대로 `m4p978-p03-stage`(manifest 76749cc7…, 명령 `m4p978-sparc-p03.cmd` 6ecd1368…, S1 객체 63509d74…, 글 bec374be…)에서 §951 의 덤프 깃발 13 개(`m4_sparc_ckd.DFLAGS`)를 `-g` 앞에 더해 `RUNIN stage/d01` 로 한 번 더 컴파일합니다(run `m4p978-d01`). 명령 파일의 컴파일 줄은 둘(3 줄 S1, 5 줄 S0)이므로 `-o stage/P978p03__S1__scsi_config.o` 로 끝나는 줄 하나를 단정해 고릅니다. `-I` 11·`-imacros` 1·`-c`·`-o` 의 상대 경로에 `@R/` 를 붙여 `@R` 14 개를 단정하고, 소스 `@R/src/src/bsd/dev/sparc/scsi_config.c`, 출력 `@R/stage/d01/scsi_config.o`, `EXPECT d01/scsi_config.o`.
  - **같음 확인**(덤프를 읽기 전): 객체가 p03 S1 객체와 머리·코드(`m4_sparc_ckd.obj_view`: 절·바이트·재배치·비디버그 기호)가 같아야 합니다. 디버그 정보는 값까지 넣은 기호 표로 따로 맞대고, 예상 차이는 소스 경로 한 줄(`/ndrv/openstep-kernel-remade/08_build/runs/m4p978-d01/src/src/bsd/dev/sparc/scsi_config.c` 대 `src/src/bsd/dev/sparc/scsi_config.c`; §970 에서 본 꼴의 예측)뿐입니다. 어긋나면 덤프를 해석하지 않고 멈춥니다.
  - **읽을 곳**: 패스마다(`.rtl` … `.dbr`) 먼저 `;; Function scsi_slave` 구간만 자르고(uid 는 함수 사이에 되풀이됨), 그 안에서 (1) 끝 판정: `p_state`(바이트 자리 41)를 읽는 레코드 앞 세 레코드부터 함수 끝(정리 호출과 반환값 복사 포함)까지를 레코드 잘림 없이(지연 칸 `sequence` 통째) 적습니다. 호출 이름으로는 경계를 잡지 않습니다(`scsi_poll`·`scsi_resfree` 가 여러 번). 경계를 못 찾으면 그 패스는 "못 찾음" 으로 적습니다. 판정이 분기(`if_then_else`)인지 값 `set`(`ltu`/`geu`/`gtu` 등의 비교를 값으로 둔 것)인지를 패스마다 적고, 값 꼴이 처음 보이는 패스를 적습니다(`.rtl` 에 이미 있으면 "`.rtl` 에서 처음 보임" 이라고만 적음). (2) `rval`·`rqpkt` 의 의사 레지스터: 덤프는 변수 이름을 달지 않으므로 선언 차례가 아니라 정의·쓰임으로 고릅니다 — `rval` 은 상수 3 으로의 첫 설정과 반환값(`%i0`)으로 가는 복사, `rqpkt` 는 `scsi_resalloc` 호출 결과의 복사와 뒤의 `scsi_poll`·`scsi_resfree` 인수. (3) `.lreg` 의 `Register N used …` 줄(쓰임 통계)과 `.greg` 의 `;; Register dispositions` 표(의사→하드 배정)에서 그 두 의사의 줄. 해석은 덤프 글에서 읽은 사실만 적고 컴파일러 소스는 보지 않습니다.
  - **새 도구** `10_tools/reconstruction/m4_sparc_sccd.py` + `test_m4_sparc_sccd.py`: §970 `m4_sparc_zcd.py` 의 1 단계 부분(`dump_line_z`·`function_text`·`equiv_data`·`dumps_text`)을 이 단위로 고쳐 쓰고, `site` 는 새로 씁니다(그 파일과 `m4_sparc_ckd.py`·`m4_sparc_sccm.py` 는 바꾸지 않음).
  - **실기** `scratch/p978/run978d.sh`(`scratch/p970/run970d.sh` 에서 개수 단정 치환; 지문 기준 m3p977). 돌리기 전 LOCK 와 gnfsd 를 따로 확인합니다(스크립트에는 gnfsd 확인이 없음).
  - 2 단계(변형 묶음)는 덤프를 읽은 뒤 따로 계획·교차검토합니다. p04–p08 은 남은 되풀이 한도(다섯)이며 반드시 쓰는 것이 아닙니다. 07·`stage_sparc.py`·앞 도구는 바꾸지 않습니다.

### 978.6 교차검토(codex, 978.5 코딩 전, 2026-12-05; gpt-6.1-sol, 읽기 전용) 판정
확인 출력: `scratch/p978/chk978d/claims.out`, `slave-p0{1,2,3}.out`, `make-p02.out`.
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1–4·7·8. p03 S0 supported, S1 은 `_scsi_slave` 만 DIFF(21 B, 참조 차이 0); 비교 쌍 같음; 글 SHA; 상태 쌍; run 상태 0·stderr 0 B | `scratch/p978/iter.tsv`(이 세션 python 생성, 두 비교 같음), `cmp-p03-1.json` 의 함수 판정(claims.out "20 json") | ✅사실 |
| 5·6. p01 텍스트 1,596 B, 함수 −4·0·+8·−8·−4 | python: 비교 JSON 의 함수 범위 크기 − 원본 크기(claims.out "6/9") | ✅사실 |
| 9. 모든 되풀이·두 단위의 자료 검사 참 | claims.out "6/9" 의 `data_ok True` 여섯 | ✅사실 |
| 10–13. p02 의 바꾼 점과 앞 세 함수 MATCH | claims.out "6/9"(p02 크기 164·20·304·528), 978.5 의 글 바꿈은 제 후보 글 | ✅사실. 덧붙여 p02 `_scsi_slave` 584 B(−4)를 제 초안이 빠뜨렸음을 같은 출력에서 찾아 978.5 에 넣음 |
| 14. p02 정적 함수는 분기 방향만이 아니라 400–412 의 지연 칸·적재/저장 배치도 다름 | `make-p02.out` 101–104 줄(400 `bne,a`/`be,a`, 404·412 의 배치) | ✅채택: 978.5 에 그대로 적음 |
| 15. "원본은 컴파일러가 꼬리를 합친 꼴" 은 해석 | 원본 바이트는 최종 배치만 보여 줌 | ✅채택: 978.5 에서 해석 문장을 "바이트로 정해지지 않음" 으로 바꿈 |
| 16·17·19. p03 의 바꾼 점; 원본 500–508 의 셋; `rval`·`rqpkt` 의 l2/l3 바뀜 | `slave-p03.out` 126–129 줄, 다른 별표 줄들 | ✅사실 |
| 18. "모두 같음" 은 고칠 것: p03 은 `addx …,%o0` + `or …,%l3` 로 복사가 하나 더 | `slave-p01/p02.out` 127 줄 `addx %g0,0,%l3`, `slave-p03.out` 127–128 줄 | ✅채택: 978.5 에 두 꼴을 나눠 적음 |
| 20·21. 재배치 밖 다른 낱말 16 = 끝 판정 3 + 레지스터 13; 별표 붙은 재배치 자리는 차이가 아님 | python: `slave-p03.out` 의 별표 19 줄 가운데 `R` 표시 3, 나머지 16 자리 [8 … 584](claims.out "20") | ✅사실 |
| 22. 차이 파일 376 줄, 시험 8 OK, 시험 로그의 `ResourceWarning` | python: 시험 로그 2,765 줄 중 `ResourceWarning` 1,834 줄, 끝 `OK` | ✅채택: 978.5 에 무관함을 적음 |
| 23. run978.sh 의 첫 실패는 남은 파일로 확인 못 함 | 제 기록(앞 대화)만 있음 | ⏭️: 사실 문장은 제 작업 기록으로 둠 |
| 24. D301 이 DECISIONS 에 없음 | `02_plan/DECISIONS.md` 의 끝 행이 D300 | ✅채택: D301 행을 더함 |
| 25–28. d01 고정값 넷 | 이 세션의 sha256(76749cc7…, 6ecd1368…, 63509d74…, bec374be… 두 파일) | ✅사실 |
| 29·30. 컴파일 줄 둘(3·5 줄), S1 은 `-o` 로 고를 것; `-I` 11·`-imacros` 1·`-g` 1·`-d` 없음 | python: 명령 파일 RUN 줄 넷 중 `-M` 없는 3·5 줄(claims.out "29"); `m4_sparc_zcd.py:133` 의 한 줄 단정 | ✅채택 |
| 31·32. `@R` 14 개, 소스·출력 경로 | 도구를 쓴 뒤 시험으로 확인(코딩 전 미실행) | ⏭️: 시험에서 단정 |
| 33. `name=FUNC` 기본값은 정의 때 정해짐 | python 언어 규칙; 새 도구는 상수를 함수 앞에 둠 | ✅채택 |
| 34–36. `site` 는 새로 써야 함; 끝 판정부터 반환까지; 호출 이름으로 경계 잡지 말 것 | `m4_sparc_zcd.py:78–88`(두 번째 `zszread`·`and 6`), p03 글의 `scsi_poll`·`scsi_resfree` 여러 번 | ✅채택 |
| 37. 함수 구간을 먼저 자를 것 | `m4_sparc_zcd.py:69–75` 의 `function_text`; §970.2 1 행 | ✅채택(그대로 씀) |
| 38·39. `.dbr` 의 `sequence` 통째, 400 자 잘림 | python: §970 d01 `.dbr` uid 233 본문 411 자, `m4_sparc_zcd.py:190` 의 `x[:400]` | ✅채택: 잘림 없이 씀 |
| 40·41. 이름·파일 바꾸기; 같음 확인 먼저 | `m4_sparc_zcd.py:150–171` | ✅채택 |
| 42·43. stabs 예상 차이; `obj_view` 의 stabs 튜플에 값이 없음 | `m4_sparc_ckd.py:81` `(name, type, sect, desc)` | ✅채택: 값까지 넣은 디버그 기호 맞댐을 더함 |
| 44. `.lreg` 은 쓰임 통계, `.greg` 은 배정 표 | python: §970 d01 `zslevel6intr` 구간 `.lreg` `Register` 줄 24·배정 표 0, `.greg` 배정 표 1·`Register` 줄 0(claims.out "44") | ✅사실 |
| 45–47. 덤프는 변수 이름을 달지 않음; 정의·쓰임으로 고를 것 | §970 d01 `.rtl` 2781·2785 줄(`(reg:SI 89)`, `(reg/v:SI 72)`, 이름 없음) | ✅채택 |
| 48. 분기와 값 `set` 을 가를 것; `.rtl` 에 있으면 그보다 앞은 말할 수 없음 | `m4_sparc_ckd.py:27` 의 패스 목록이 `.rtl` 부터; §970 `.rtl` 2799 줄 `jump_insn … (set (pc)` | ✅채택 |
| 49·50. 2 단계는 덤프 뒤; p04–p08 은 한도 | 978.2 3 항(멈춤 조건) | ✅사실 |
| 51. 스크립트에 gnfsd 확인 없음 | `scratch/p970/run970d.sh` 전문(이 세션 열람, 6 줄 LOCK 만) | ✅채택: 따로 확인 |

### 978.7 d01 결과(덤프에서 본 사실)와 변형 묶음 v01(코딩 전 계획, 2026-12-05)
- **d01**: run `m4p978-d01` 상태 `00 0`, stderr 0 B, 지문 앞뒤 같음(m3p977 과 같음), 덤프 13 개 모두 있음, 다른 파일 없음. 객체는 p03 S1 객체와 머리·코드(절 `__text` 1,604 B 재배치 130, `__data` 95 B 재배치 0, 비디버그 기호)가 같고, 디버그 기호는 값까지 맞대어 소스 경로 한 줄(`/ndrv/…/m4p978-d01/src/src/bsd/dev/sparc/scsi_config.c` 대 `src/src/bsd/dev/sparc/scsi_config.c`, 형 100)만 다릅니다(`scratch/p978/equiv-d01.out`, `d01_ok` 참). 덤프 읽기 출력 `scratch/p978/dumps-d01.out` 879 줄. 도구 `m4_sparc_sccd.py` + 시험 5 OK(`scratch/p978/test_sccd.out`).
- **덤프에서 본 것**(`;; Function scsi_slave` 구간):
  - `.rtl`: insn 331 `rval(r73, QI) = 1`(소스 288 줄), insn 334–338 `p_state`(+41) `& 8` 시험과 `eq` 분기, insn 340–345 `36 − p_resid` 를 3 과 비교한 `leu` 분기(**분기 꼴**), insn 348 `r73 = 0`, 그다음 꼬리표 `out`.
  - `.jump`: insn 345·348 이 없어지고 insn 402 `compare r116, 4`, 403 `r125 = ltu`, 405 `r124 = subreg r125`, 407 `r73 = r124` 가 생깁니다(**값 꼴**; 쓰이지 않는 insn 344 `compare 3` 은 남음). 값 꼴은 `.jump` 덤프에서 처음 보이고 `.dbr` 까지 남습니다(`.flow` 에서 insn 344 가, `.combine` 에서 insn 405 가 지워지고 insn 407 이 `subreg r125` 를 바로 씀; `.greg` 뒤 402·403 은 `%o0`, 407 은 `%l3`).
  - 의사 레지스터(정의·쓰임으로 고름): `rval` = r73(insn 20 `r73 = 3`; `.rtl` 에서 r73 을 쓰는 insn 20·112·118·226·308·331·348·387·388, insn 388 의 `REG_EQUAL (sign_extend r73)` 인 r121 이 insn 390 에서 `%i0` 로 복사됨), `rqpkt` = r71(insn 179 `scsi_resalloc` 호출 뒤 insn 181 `r71 = %o0`, insn 183 의 0 비교), `pkt` = r70(`p_state` 적재의 바탕). `.lreg`: r71 "used 8 times across 119 insns; crosses 13 calls", r73 "used 8 times across 119 insns; crosses 14 calls; 1 bytes". `.greg`: 70→17(`%l1`), 71→18(`%l2`), 73→19(`%l3`), 72→20(`%l4`). 원본은 `rval`→`%l2`, `rqpkt`→`%l3` 입니다. 두 의사의 쓰임 수·길이가 같아 배정 차례를 무엇이 정하는지는 덤프로 말할 수 없습니다(추정 대상).
- **바이트 사실**(python `scratch/p978/storeflag978.py` → `storeflag978.out`): 원본 SPARC `__text` 전체에 `addx %g0,0,rd` 82 곳(가장 가까운 앞 기호로 묶어 65 묶음; 함수 경계를 따로 증명하지는 않음; `_scsi_slave` 1 곳 = 24 의 `canwait != 0`, 낱말 0xb2402000, 후보와 같음), `subx %g0,-1,rd` 90 곳(68 묶음). 이 낱말 꼴이 모두 컴파일러가 만든 참거짓 값이라는 증명은 아니지만, 원본 컴파일러도 값 꼴을 만든다는 단서이고, 이 자리의 차이는 글 꼴 쪽에서 찾습니다(어떤 글 꼴이 `.jump` 의 바꿈을 막는지는 바이트로 정해지지 않으며, 변형으로 시험합니다).
- **v01 묶음**(변형 8 + 대조 v00; 각 변형은 p03 글에 표지 `/* plan 978 vNN */` 하나와 `scsi_slave` 안의 바뀐 diff 줄 1–6 줄만 더함, 다른 함수·자료는 바이트로 같음; 줄 번호는 p03 글):
  - v00 = p03 그대로(탐침 경로 대조; 객체가 p03 S1 객체와 코드상 같아야 함, 한도에 세지 않음).
  - (가) 끝 판정이 분기로 남는지: v01 `register char rval = 3;`(239 줄); v02 `rval = 1;` 을 286 줄 앞으로 옮김; v03 이중 `if`(289–290 → `if (pkt->p_state & 8)` / `if ((unsigned)(36 - pkt->p_resid) > 3)` / `rval = 0;`); v04 288 줄을 지우고 뒤집은 if/else(`if (!(pkt->p_state & 8) || (unsigned)(36 - pkt->p_resid) <= 3) rval = 1; else rval = 0;`); v05 then 쪽을 `{ rval = 0; goto out; }`; v08 goto 꼴(`rval = 1;` / `if ((pkt->p_state & 8) == 0 || (unsigned)(36 - pkt->p_resid) <= 3) goto out;` / `rval = 0;`).
  - (나) 레지스터 차례: v06 `char rval = 3;` 을 236 줄 앞으로 옮김(선언 차례만), v07 236 줄을 `struct sc_pkt *pkt = 0;` 으로 하고 `struct sc_pkt *rqpkt = 0;` 을 239 줄 뒤에 둠.
  - 모두 뜻(돌려주는 값)은 p03 과 같습니다. v02 는 원본의 `or %g0,1,%l2` 가 484 `be` 의 지연 칸에 있어(호출 468 뒤) 자리가 맞지 않을 수 있다는 가설이 있지만(최종 자리는 소스 차례를 증명하지 않음), `.jump` 의 바꿈이 값의 거리와 관계있는지 보는 진단입니다.
- **경로·run**: 변형 글 `scratch/p978/iter/vNN/scsi_config.c`, 탐침 경로 `src/m4probe978/vNN/scsi_config.c`(단위 경로가 아님), 스테이지 `08_build/runs/tools/m4p978-v01-stage` = `m4p978-p03-stage` 복사 + 변형 9 개, run `m4p978-v01`(9 줄 `RUNIN stage/vNN`, 덤프 깃발 포함; S1 컴파일 줄에서 소스만 탐침 경로로), 실행 `scratch/p978/run978v.sh`(`scratch/p970/run970v.sh` 에서 치환, 지문 기준 m3p977, LOCK·gnfsd 먼저).
- **판정**(변형마다): `m4_sparc_sccm` 의 S1 관문(`gates`)·고정 자리 L1·`data_check_s`·`judge`(stderr 는 변형 줄 하나의 `.err` 0 B), 재배치 밖 차이 낱말(`_scsi_slave` 구간), v00 의 p03 같음, 그리고 덤프 읽기(같은 `site_s`·`shape`, `.greg` 배정)로 끝 판정이 어느 패스까지 분기인지와 `rval`·`rqpkt` 의 배정. 비교는 두 번(`cmp-v01-1.json`, `-2.json` 같아야 함).
- **도구**: `m4_sparc_sccd.py` 에 2 단계(`variant_ok_s`·스테이지·명령·비교·덤프 읽기·기록)를 더합니다. 1 단계 함수는 바꾸지 않고, `dump_line_s` 에만 소스 경로 인수(기본값 = 단위 경로, d01 줄과 같음을 시험)를 더합니다. 시험도 더합니다.
- **기록** `09_validation/reconstruction/m4-sparc-sccd-978-20261205.json`(d01 같음·덤프 읽기, v01 비교 두 번·덤프 읽기).
- **다음**: 지지된 변형(또는 (가)·(나)를 따로 고치는 변형)이 있으면 그 글 바꿈을 p03 에 옮긴 p04 를 단위 경로에서 되풀이합니다(D301 의 남은 한도). 지지된 변형은 글 후보일 뿐이며, 07 반영은 따로 사용자 결정입니다. 하나도 없으면 멈추고 여쭙니다.

### 978.8 교차검토(codex, 978.7 코딩 전, 2026-12-05; gpt-6.1-sol, 읽기 전용) 판정과 변형의 정확한 글
확인 출력: `scratch/p978/chk978d/claims2.out`(패스마다 insn 344·402·403·405·407), 978.7 의 덤프·바이트 출력.
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1·2. d01 같음과 덤프 읽기 879 줄 재현, 시험 5 OK | 제 실행 출력(`equiv-d01.out` `d01_ok` 참, `dumps-d01.out` 879 줄, `test_sccd.out` OK) | ✅사실 |
| 3–6. insn 331·334–338·340–345·348, `.jump` 의 402/403/405/407 | `dumps-d01.out` 의 `.rtl`·`.jump` 구간(이 세션 열람), claims2.out `rtl`·`jump` 줄 | ✅사실 |
| 7. 값 꼴은 남지만 "그대로" 는 지나침: 344 는 `.flow`, 405 는 `.combine` 에서 지워짐 | claims2.out: `flow` 의 344 `NOTE_INSN_DELETED`, `combine` 의 405 지워짐·407 `subreg r125` | ✅채택: 978.7 을 고침 |
| 8–11. r73·r71·r70 가르기, `.lreg`·`.greg` 줄 | `dumps-d01.out` 의 anchors·register 줄, r73 참조 uid 목록(이 세션 python) | ✅사실. r70 은 codex 가 든 `scsi_pktalloc` 결과(insn 69·71)로도 가려지나, 이 근거는 978.7 에 적지 않고 `p_state` 적재의 바탕이라는 사실만 둠 |
| 12. 배정 차례의 이유는 덤프로 말할 수 없음 | 978.7 이 이미 그렇게 적음 | ✅사실 |
| 13·14·16. 낱말 풀이와 개수, `_scsi_slave` 의 0xb2402000 | `storeflag978.py` 15–17 줄의 풀이(제 글), `slave-p03.out` 7 줄 `addx %g0,0,%i1` 양쪽 같음 | ✅사실(낱말 값 0xb2402000 은 python 으로 다시 셈: `0x80000000 | 25<<25 | 8<<19 | 1<<13` = 0xb2402000) |
| 15. "함수 65" 는 가장 가까운 앞 기호 묶음 | `storeflag978.py` 의 `owner()` 가 앞 기호를 고름(제 글) | ✅채택: "묶음" 으로 고침 |
| 17. 개수는 이 자리의 글 꼴을 정하지 않음 | 978.7 문장 다시 읽음 | ✅채택: 단서라는 문장에 한정을 더함 |
| 18–26. 변형마다 뜻이 같고 줄 수가 한도 안; 글 꼴(특히 v04·v05)을 못박을 것 | 아래 정확한 글을 python 으로 만들어 `variant_ok_s` 시험에서 줄 수를 단정(코딩 때) | ✅채택: 아래에 정확한 글을 적음 |
| 27. 같은 뜻은 정의된 동작의 경로에서 | p03 의 `(unsigned)(36 - p_resid)` 는 그대로 둠 | ✅채택(표현 한정) |
| 28. v05(then 에 `goto out`)는 약함; 거꾸로 된 초기화(`rval = 0; if (!… || … <= 3) rval = 1;`)로 바꿀 것 | `.jump` 에서 바뀐 것이 "1 뒤 조건부 0" 꼴(insn 331·345·348)이므로 극성을 뒤집은 꼴은 다른 시험이 됨; `goto out` 은 같은 꼬리표로 가 이미 v08 이 goto 꼴을 시험 | ✅채택: v05 를 거꾸로 된 초기화로 바꿈 |
| 29. v02 예상은 가설 | 978.7 문장 | ✅채택: 고침 |
| 30–31. 2 단계 장치와 탐침 경로 `@R/src/src/m4probe978/vNN/scsi_config.c` | `m4_sparc_zcd.py:209–269` 열람, `dump_line_s` 의 `-c` 처리(제 글) | ✅채택 |
| 32. `scsi_slave` 는 마지막 함수라 닫는 중괄호를 경계로 | p03 글 299 줄 `}` 뒤 끝(이 세션 열람) | ✅채택: 앞부분·뒷부분(닫는 `}` 뒤) 바이트 같음을 단정 |
| 33·35. 변형 하나에 줄 하나·`.err` 하나, `dep_ok=True`, `judge`·`data_check_s`·`want_places('scsi_config')`·`original_ok(O)` 의 꼴 | `m4_sparc_sccm.py:216–256·378` 열람(이 세션) | ✅채택 |
| 34. `obj_symbols` 는 `m5_sparc_vmkern` 에서; `gates(ob, syms, 'scsi_config', original_names, image_names)` | `m4_sparc_sccm.py:135` 서명, `m4_sparc_zcd.py:306` 가져오기 | ✅채택 |
| 36. p03 객체로 맞춘 판정 바탕 | 시험에서 p03 S1 객체에 같은 판정을 돌려 `not supported`·관문 참·자료 참을 단정(코딩 때) | ⏭️: 시험으로 확인 |
| 37. 차이 낱말은 `_scsi_slave` 구간 [1016, 1604)·원본 0xf00b8454 부터, 크기가 다르면 명시 | python: 164+20+304+528 = 1016, +588 = 1604, 0xf00b805c+1016 = 0xf00b8454(claims2.out "37") | ✅채택 |
| 38. 대조 같음을 지지 판정의 조건에 넣을 것(zcd 는 뒤에 셈) | `m4_sparc_zcd.py:358·363` | ✅채택: `control_ok` 가 거짓이면 모든 변형을 `invalid` 로 |
| 39. 선언을 바꾼 변형은 의사 번호가 바뀌므로 정의·쓰임으로 다시 가를 것; v02 는 `site_s` 앞 세 레코드 밖 | `site_s` 는 `(const_int 41)` 앞 세 레코드(제 글) | ✅채택: anchors 를 함께 적고, 필요하면 함수 전체를 봄 |
| 40. `dump_line_s` 의 기본 인수 시험: d01 명령의 RUNIN 줄과 같음 | 시험에 넣음(코딩 때) | ✅채택 |
| 41. 기록은 `equiv_data('d01')['d01_ok']` 를 그대로 씀 | `m4_sparc_sccd.py` 의 `d01_ok`(제 글) | ✅채택 |
| 42. 스크립트에 gnfsd 확인 없음 | `scratch/p970/run970v.sh` 6 줄은 LOCK 만 | ✅채택: 따로 확인 |

**변형의 정확한 글**(p03 줄 번호; 표지는 모두 235 줄 `{` 바로 뒤의 따로 된 줄 `\t/* plan 978 vNN */`, 줄 수에 세지 않음):
- v01(2 줄): 239 `char rval = 3;` → `register char rval = 3;`.
- v02(2 줄): 288 `rval = 1;` 을 지우고 같은 줄을 286 줄 앞에 넣음.
- v03(5 줄): 289–290 → `if (pkt->p_state & 8)` / `\tif ((unsigned)(36 - pkt->p_resid) > 3)` / `\t\trval = 0;`.
- v04(5 줄): 288–289 → `if (!(pkt->p_state & 8) || (unsigned)(36 - pkt->p_resid) <= 3)` / `\trval = 1;` / `else`; 290 `\t\trval = 0;` 은 그대로.
- v05(6 줄; 978.7 의 `goto` then 대신): 288–290 → `rval = 0;` / `if (!(pkt->p_state & 8) || (unsigned)(36 - pkt->p_resid) <= 3)` / `\trval = 1;`.
- v06(2 줄): 239 를 지우고 같은 줄을 236 줄 앞에 넣음.
- v07(3 줄): 236 → `struct sc_pkt *pkt = 0;`, 239 뒤에 `struct sc_pkt *rqpkt = 0;`.
- v08(4 줄): 289–290 → `if ((pkt->p_state & 8) == 0 || (unsigned)(36 - pkt->p_resid) <= 3) goto out;` / `rval = 0;`(288 그대로).
(들여쓰기는 p03 의 탭 꼴을 따름; 위의 `\t` 는 그 줄의 함수 본문 들여쓰기 한 칸 위에 더하는 탭)

### 978.9 결과(2026-12-05; 07 불변, 탐침 지지; 기록 `09_validation/reconstruction/m4-sparc-sccm-978-20261205.json` e05d5a86, `m4-sparc-sccd-978-20261205.json` 486bff18)
- **내 오류 먼저**: (1) 978.1 초안에 간접 호출을 "셋" 으로 적었고(실제 둘, 0xf00b8340·0xf00b83c0; 978.4 에서 고침), (2) `run978.sh`·`run978v.sh` 를 만들 때 바꿀 낱말의 개수 예상을 두 번 틀려 단정에서 멈췄고(줄마다 확인해 고침; 쓰기 전에 멈춤), (3) 978.5 초안에서 p02 정적 함수 차이를 "분기 방향만" 으로, p03 의 값 꼴을 p01·p02 와 "모두 같음" 으로 적고 p02 `_scsi_slave` −4 를 빠뜨렸으며(978.6 에서 고침), (4) 978.7 초안에서 값 꼴이 `.dbr` 까지 "그대로" 라고 적었습니다(978.8 에서 고침). (5) 검증기를 조립할 때 잘못 쓴 한 줄이 빈 `verify978.py` 를 만들어, 비었음을 확인하고 지운 뒤 다시 만들었습니다.
- **진단(D301)**: d01 에서 `.rtl` 의 분기(`rval = 1` 뒤 `leu` 점프·`rval = 0`)가 `.jump` 에서 값 꼴(`compare 4`·`ltu`)로 바뀌는 것을 보았고, v01(대조 v00 + 변형 8)에서 **v04(뒤집은 if/else, `if (!(pkt->p_state & 8) || (unsigned)(36 - pkt->p_resid) <= 3) rval = 1; else rval = 0;`) 하나만 supported** 였습니다. v04 덤프는 `.jump` 뒤에도 분기를 유지하고, `.greg` 배정이 `rval`(r73)→18 `%l2`, `rqpkt`(r71)→19 `%l3` 로 원본과 같은 차례입니다(두 차이가 한 글 바꿈으로 함께 풀림). 다른 변형: v01·v03·v08 은 p03 과 같은 21 B 차이(값 꼴 유지), v02 는 분기는 남으나 자리 차이 24 B, v05 는 텍스트 1,608 B(관문), v06·v07 은 레지스터 차례만 바뀌고 값 꼴 유지(25·23 B). 대조 v00 은 p03 S1 객체와 코드가 같고, v04 객체는 p04 S1 객체와 절 바이트·재배치가 같습니다(탐침 경로와 단위 경로가 같은 코드). 비교 두 번 같음(`cmp-v01-1/2.json`), 덤프 읽기 `scratch/p978/dumps-v01.out` 7,934 줄. 왜 이 글 꼴에서 바꿈이 일어나지 않는지는 덤프의 차례로만 적고 컴파일러 소스는 보지 않았습니다.
- **p04**(e290b60e = v04 에서 표지 줄만 뺀 글; p03 과 288–290 줄만 다름): run `m4p978-sparc-p04` 상태 넷 0, stderr 0 B, 지문 앞뒤 같음. **S1·S0 모두 supported**: L1 OBJECT_MATCH, 함수 다섯(S1)·넷(S0) MATCH(바이트·참조 차이 0), `__text` 1,604 B(재배치 130)·1,016 B(재배치 100), `__data` 95 B(재배치 0, 원본 앞 95 B 와 같음, 원본 95 바이트째 0), 관문 참. 객체 S1 fb2e32ae, S0 c86ac3a8 글에서 c37d3e14. 비교 두 번 같음, 기록 = `cmp-p04-1.json`. 되풀이 4 번(한도 8). 978.3 대로 `_scsi_slave` 의 원래 소속(S1 꼴인지 S0 꼴인지)과 공통의 주인은 정해지지 않습니다.
- **검증**: 독립 검증 `scratch/p978/verify978.py`(verify973 의 Mach-O 읽기·재배치 평가를 글자 그대로 옮김, 프로젝트 도구 없음) **ALL OK 46 / 46**(`scratch/p978/verify978.out`): 기록 둘, 되풀이·후보·스테이지·run, 원본, 두 객체의 재배치 평가와 바이트, 진단 run 과 대조·v04 같음, 07 불변·새 파일 목록·시험·계획/결정. 앞 검증기(D246) `scratch/p977/verify977.py` **ALL OK 28 / 28**(예측대로, `scratch/p978/verify977-body.out`).
- **도구**: `m4_sparc_sccm.py`(c1c02dfd, 시험 8 OK), `m4_sparc_sccd.py`(ce125a58, 시험 8 OK, `scratch/p978/test_sccd2.out`). 앞 도구·07·`stage_sparc.py` 는 바뀌지 않았습니다. 커밋 안 함.
- **다음**: 사용자 결정. 후보는 SC 를 07 SPARC 덮어쓰기 새 파일로 받아들이는 계획(§977 꼴; 파일 이름·S1/S0 꼴 선택·공통 정의를 둘 곳·가칭 이름 표시가 그 계획의 결정 거리)입니다.

## 979. M4-SPARC-49 — D302·D303 반영: SC 의 S1 꼴 `scsi_config.c` 를 SPARC 덮어쓰기 새 파일로, 258 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-05; 실기는 컴파일만, 07 본 트리 불변; §977 꼴)

### 979.1 사실(python; `scratch/p979/facts979.py` → `_facts.out`(§977 의 것을 SC 이름·바탕 977·기록 978 로 고쳐 씀), 예측 셈 `scratch/p979/calc979.py` → `_calc.out`)
- **받아들일 글**(D303): §978 p04 의 S1 `scratch/p978/iter/p04/scsi_config.c`(e290b60e, 300 줄, 7,312 B, ASCII, 줄 끝 공백 없음, 모드 664). 탐침 객체 `08_build/runs/m4p978-sparc-p04/out/P978p04__S1__scsi_config.o`(fb2e32ae; stab 219; `__text` 1,604 재배치 130·`__data` 95 재배치 0; COMMON 다섯 `_scsa_Transport`·`_scsi_ncmds`·`_scsi_spl`·`_scsibuscookies`·`_scsibusctlrs`). 탐침 로그 `-M` stdout 51 B, 컴파일 stdout 0 B, stderr 둘 0 B. 기록 `09_validation/reconstruction/m4-sparc-sccm-978-20261205.json`(e05d5a86 = `cmp-p04-1.json` = `cmp-p04-2.json`; plan 978, decision `['D300']`, iteration p04, supported, global_ok·run_ok 참). 탐침 명령 `08_build/runs/tools/m4p978-sparc-p04.cmd`(002ac7ee), 지문 `08_build/artifacts/m4p978/p04-tools-post.txt`(999e6571; 둘 다 기록 입력과 같고, 지문은 m3p977 tools-post 와 같음).
- **머리 주석**: 4–7 줄은 "plan 978 (authored, D024/D237)", 텍스트 [0xf00b805c, 0xf00b86a0), 자료 [0xf011f150, 0xf011f1b0)(원본 구간 96 B), 가칭 이름 표시입니다. 객체 `__data` 는 95 B(끝 0xf011f1af, python)이고 96 번째 0 바이트는 다음 객체(C 의 sccsid 자료 0xf011f1b0)의 맞춤으로 설명됩니다(단서). 머리의 구간은 원본 구간으로 틀리지 않으므로 §977 처럼 07 글은 p04 바이트 그대로 두고, 95 B·맞춤 설명은 PROVENANCE 에 적습니다.
- **탐침 경로 = 받아들임 경로**: §978 은 S1 을 `m3p977-stage` 사본의 `src/bsd/dev/sparc/scsi_config.c` 에 두고 컴파일했습니다(`m4_sparc_sccm.U['scsi_config']['rel']`). 반영 run 의 `-M` 줄은 탐침 S1 의 `-M` 줄과 같고, 컴파일 줄은 출력 이름만 다를 것입니다. S0(`scsi_config0.c`)은 받아들이지 않습니다(D303).
- **07 자리**: `07_kernel/v183.34/sparc/src/bsd/dev/sparc/scsi_config.c`, common 덮어쓰기·07 본 트리의 같은 경로 모두 없음. 디렉터리에는 추적되는 여섯(`EventShmemLock.s`·`espdma.c`·`scsi_control.c`·`scsi_transport.c`·`zs_async.c`·`zs_common.c`). SC 의 이름 13 개(함수 넷·가칭 도우미·자료 셋·공통 다섯)를 07 에서 찾으면(`grep -rnoE`) `scsi_slave` 만 13 곳 나옵니다: §977 의 PROVENANCE·MODIFICATIONS·README 문장("`_scsi_slave` 의 소속은 정해지지 않음"), m68k 쪽 `nextmach/nextdev/scsivar.h`(177 줄 원형 `extern int scsi_slave(struct scsi_ctrl *, struct bus_device *)`)·`src/machdep/m68k/sc.c`·`scsi.c` 와 그 문서 행. 후보 글은 머리 파일을 가져오지 않으므로 m68k 원형과 만나지 않습니다.
- **바탕 run** `m3p977-cc`: RUN 514·EXPECT 258, 마지막 `V977__S4_026__scsi_transport.o`, cmd fdd845f1, 주석 줄 1, `scsi_config` 0 번, S4 열쇠 26 개(끝 S4_026); DONE `m3p977-cc 514`, FAILED 없음.
- **스테이지** `m3p977-stage`: 910, `replaced` 73·`added` 28, 사전 검사 6, manifest 76849c38(`scsi_config` 경로 없음). **관문** 76(모두 참, plan 977, `sparc977` 없음).
- **`stage_sparc.py`** 3,951 줄(f6389c7d), `SPARC_C` 67(끝 둘 `scsi_control.c`·`scsi_transport.c` 977), 허용 계획 63 개(끝 968·972·974·977). 바뀔 옛 줄 다섯: 337(`SPARC_C` 끝), 2396(`ts`), 2397(`pre`), 3746(관문 사슬 끝), 3934(허용 계획). 더할 자리: 머리 설명 222 줄 뒤(§977 문단 끝), `SC977` 1994 줄 뒤, `def cmd_cmd` 3610 줄 앞(`precheck_977` 뒤). 시험 파일 4,117 줄, 시험 86(fff968f8; `test_precheck_977` 있음).
- **문서**: PROVENANCE 1,365 행, MODIFICATIONS 900 줄, README 줄바꿈 60·항목 61(46 번째 항목에 §977 문장이 있음); 셋 다 `scsi_config` 없음. PROVENANCE `scsi_control.c` 행은 7 칸, MODIFICATIONS 의 그 행은 899 줄.
- **M4 장부** 418(OBJECT_MATCH 405·CODE_BSS_INFERRED 13; 기록 977 f367fadb, accepted 참). `m3p979-cc`·`m3p979-stage`·`08_build/artifacts/m3p979`·`m3p979-cc.cmd`·`08_build/runs/LOCK`·새 도구 `m4_sparc_sccadopt.py`·기록 `m4-sparc-scc-adopt-20261205.json` 은 없습니다. Git HEAD `cc11962cb`.
- **앞 검증기 기준점**(D246): `scratch/p978/verify978.out`(f9f863f0), ALL OK 46 / 46.
- **예측 셈**(python): 스테이지 911·`added` 29·사전 검사 3, 관문 77, RUN 516·EXPECT 259(새 줄 자리 514–515), 새 열쇠 S4_027, 장부 422(OBJECT_MATCH 409·CBI 13; 이름 넷 `_scsi_add_device`·`_scsa_config`·`_scsi_config`·`_scsi_slave`, 이름 없는 정적 0xf00b8244 528 B 는 §964·§966 처럼 주소로 따로), `SPARC_C` 68, 허용 계획 64, 시험 87, 회귀 103, PROVENANCE 1,366·MODIFICATIONS 901, README 앞 토큰 40(§977 의 37 + 새 경로 둘·`--plan 977`)·새 토큰 2.

### 979.2 방법(§977 꼴, 단위 하나; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_sccadopt.py`)
1. **07 기록**(`scratch/p979/write979.py`; 단정을 모두 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 = p04 S1 바이트 그대로(모드 644).
   - PROVENANCE 한 행(7 칸) `authored`: D024(참고 글 없음), SPARC 전용 새 파일, D237·D300·D301·D302·D303; 출처 칸 `(none; written from the original bytes)`; 구조체·필드 이름, 정적 함수 이름 `scsi_make_device`(원본에 기호 없음, 0xf00b8244 528 B), 파일 이름은 가칭; `_scsi_slave` 의 끝 판정 글(뒤집은 if/else)은 §978 RTL 진단의 글 선택이고 바이트로는 원래 글을 가를 수 없음; 범위·기호(텍스트 [0xf00b805c, 0xf00b86a0) 1,604 B 의 이름 넷과 정적 하나, `__data` 0xf011f150 95 B: 외부 셋 `_scsi_ncmds_per_dev`·`_scsi_reset_delay`·`_scsi_options`와 글 셋; 원본 구간 96 B 의 마지막 0 바이트는 맞춤으로 설명되는 단서); 공통 다섯은 잠정 정의로 두지만 주인은 정해지지 않음; 단위 SC 는 §975.2 의 단서이지 원래 파일 경계의 증명이 아니며, S1·S0 모두 바이트가 같아 `_scsi_slave` 의 원래 소속은 정해지지 않음(D303 으로 S1 을 고름); 파일 SHA; 기록 둘(§978 두 기록)·§979 기록.
   - MODIFICATIONS 한 행(`| 2026-12-05 | `, `plan 979 (D302, D303)`, 근거 칸 §978 기록 둘).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 60 그대로; 새 경로·`--plan 979` 각 한 번; 앞 토큰 40 개는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯): 머리 설명 §979 문단, `SPARC_C` 한 항목(979), 상수 `STAGE_977`·`STAGE_977_SHA`(76849c38…)·`SCC979 = {경로: SHA}`, `precheck_979`(`precheck_977` 꼴, 항목 1 × 3 = 3), 사슬 `ts`·`pre`(맨 앞), 관문 `(977, STAGE_977)`(77, 새 `sparc977`, 조건 `PLAN >= 979`), 허용 계획 979. 시험 `test_precheck_979`(86 → 87; `test_precheck_977` 를 옮겨 이름·상수를 바꾸고 사전 검사 3, 변형 고정 글은 S1 에서 한 번 있는 줄을 python 으로 골라 씀). 고치기 스크립트 `scratch/p979/edit_stage979.py` 는 difflib 로 바뀐 옛 줄이 [337, 2396, 2397, 3746, 3934] 임을 단정합니다.
3. **스테이지** `m3p979-stage` 예측 911·`replaced` 73·`added` 29, 사전 검사 3. **관문** 77.
4. **명령** `m3p979-cc`: `m3p977-cc` 줄(`V977__` → `V979__`, 출력 낱말만) 다음에 §978 p04 의 S1 두 줄(`-M` 그대로, 컴파일 줄 출력만 `P978p04__S1__scsi_config.o` → `V979__S4_027__scsi_config.o`). 탐침 줄은 `m4_sparc_sccm.commands('04')` 의 S1 두 줄로 만들고 얼린 `m4p978-sparc-p04.cmd` 와 같음을 단정합니다. RUN 516·EXPECT 259.
5. **실기** `scratch/p979/run979.sh`(`run977.sh` 꼴; 바꿀 자리 수는 줄마다 확인하고 단정). 돌리기 전 LOCK·gnfsd. 지문 기준 `08_build/artifacts/m4p978/p04-tools-post.txt`.
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-scc-adopt-20261205.json`). 새 도구는 `m4_sparc_scadopt.py` 를 바탕으로 단위 하나·`m4_sparc_sccm` 의 판정으로 새로 씁니다(차이를 `scratch/p979/sccadopt-vs-scadopt.diff` 로 남겨 검토; 앞 도구는 바꾸지 않음).
   - 258 객체가 `m3p977-cc` 와 파일째 같고, 명령 0–513 의 상태·로그가 같음.
   - 새 객체: 코드 뷰가 §978 p04 S1 탐침 객체와 같음(판정 조건; 파일째 같음과 stab 은 기록만), `-M`·컴파일 로그가 탐침 로그 00·01 과 바이트째 같고 stderr 빈 것, `m4_sparc_sccm` 의 `original_ok`·`gates`·`data_check_s`·L1(고정 자리)·`judge` 로 `supported`.
   - 07 파일(= p04 S1 바이트), PROVENANCE·MODIFICATIONS 각 한 행, README 문장, D300–D303 행, 스테이지·관문.
   - **M4 장부** 418 → 422(이름 넷 모두 OBJECT_MATCH; OBJECT_MATCH 409·CBI 13; 이름 없는 정적은 주소로 따로).
7. **시험** `test_m4_sparc_sccadopt.py`(§977 시험 꼴; 음성 사례 포함). **회귀** 102 + §977 반영 비교 = 103(`scratch/p977/regress.py` → `scratch/p979/regress.py`, 새 일 `('m4_sparc_scadopt.py', 'compare', 977)`, 도구 칸 차이는 `stage_sparc.py` 만 허용, `ALL True 103` 아니면 종료 1). **독립 검증** `scratch/p979/verify979.py`(verify978 의 Mach-O 읽기·재배치 평가를 옮김, 프로젝트 도구 없음).
   - **앞 검증기**(D246) verify978 본문(= 전체) 예측: 07·새 파일 상태를 보는 셋("git status of 07 = only the local reboot.h", "10_tools: only the four new files …; 09_validation: only the two new records", "07: no scsi_config file …")만 BAD, `FAILURES 43 / 46`. 기록 978 둘의 도구 목록에는 `stage_sparc.py` 가 없고 입력 파일도 바뀌지 않으므로 SHA 검사는 참으로 남는다고 봅니다(실행으로 확인).

### 979.3 하지 않는 것
링크·부팅은 하지 않습니다. 커밋은 하지 않습니다. S0 꼴·다른 단위(R/D·S·ESP)와 앞 기록·도구·검증기는 건드리지 않습니다. p04 S1 글은 한 바이트도 바꾸지 않습니다.

### 979.4 교차검토(codex, 979.1–979.3 코딩 전, 2026-12-05; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1–16. 사실·예측 셈이 재현됨(SHA·줄 수·바뀔 줄 다섯·더할 자리 셋·시험 86·문서 수·예측 값) | 제 `_facts.out`·`_calc.out`(이 세션 python 실행), `stage_sparc.py` 의 해당 줄(이 세션 `sed` 로 337·2396·2397·3594–3610·3746 열람) | ✅사실 |
| 17. 사전 검사 셋, 관문 `(977, STAGE_977)` 조건 `PLAN >= 979` | `stage_sparc.py:3594–3607`(`precheck_977` 은 파일마다 셋), 3746 줄 사슬 | ✅사실 |
| 18–19. 장부 418 → 422, 이름 없는 정적은 주소로 따로 | `m4_sparc_ksadopt.py:351–352`(`names` 에서 `local_text` 제외, `unnamed` 따로) | ✅사실 |
| 20. README 앞 토큰 40 = `TOK37` 37 + §977 새 셋 | `m4_sparc_scadopt.py` 의 `TOK37`·`NEW3`(§977 도구) | ✅사실 |
| 21–22. `commands('04')` 의 앞 두 RUN·첫 EXPECT 가 S1; RUN 516·EXPECT 259·S4_027, 탐침 로그 00·01 | `m4_sparc_sccm.cmd_cmd` 가 단위 차례 S1, S0 로 씀(`m4p978-sparc-p04.cmd` RUN 넷 중 앞 둘이 `scsi_config.c`, 이 세션 verify978 의 run.cmd 검사) | ✅사실 |
| 23. 머리 그대로는 "§977 처럼" 이 아니라 §974 관례(머리 자료 끝을 객체 끝으로 고침)에서 벗어남 | 계획 1295 줄(§974: 0xf011fb10 → 0xf011fb0c, 객체 64 B 에 맞춤) | ✅채택: 979.1 의 그 문장은 "§974 와 달리 머리를 고치지 않음 — 머리의 구간은 원본 구간 96 B 로 틀리지 않고, 07 글을 p04 바이트와 같게 두는 쪽을 택함; 95 B 와 맞춤 설명은 PROVENANCE 에" 로 읽습니다 |
| 24. 마지막 0 바이트는 다음 객체 자료의 8 B 맞춤으로 설명되나 증명은 아님 | 978.1 의 자료 사실, verify978 원본 자료 검사(95 바이트째 0) | ✅사실(단서로 적음) |
| 25–26. 잠정 정의 다섯; 아홉 이름 가운데 `iopbmap` 만 다른 곳에 있음(`intr_iom.c:82` 잠정 정의) | `07_kernel/v183.34/sparc/src/machdep/sparc/intr_iom.c:82` `struct map *iopbmap, …;`, 후보 99 줄 `extern struct map *iopbmap;` | ✅채택: PROVENANCE 에 `iopbmap` 은 `intr_iom.c` 의 정의를 extern 으로 씀을 적음 |
| 27. 관문은 COMMON 을 허용만 하고 주인·크기는 정하지 않음; `stage_sparc.py` 에 COMMON 전용 검사 없음 | `m4_sparc_sccm.gates` 의 `others_ok`(이 세션 열람) | ✅사실 |
| 28. 새 반영 도구는 `sccm.gates`(이름 집합 둘)·`data_check_s`(재배치·L1 자료) 서명에 맞춰야 함 | `m4_sparc_sccm.py:135·216`(이 세션 열람) | ✅채택 |
| 29. p04 S1 객체가 판정 부품을 지금 통과 | verify978 46/46 과 기록 978 | ✅사실(탐침 객체에 대해서만) |
| 30–31. verify978 예측 43/46, BAD 는 309·310·315 줄의 셋 | `scratch/p978/verify978.py:309·310·315` 이 07 상태·새 파일 목록·`scsi_config` 없음 검사(이 세션 열람) | ✅사실 |
| 32–33. 회귀 103; 기준 파일 이름을 적을 것 | `scratch/p977/regress.py:80`(`scratch/p977/re%d.json`)·88(`scratch/p974/re925.json`)·93–96(929 예외) | ✅채택: 새 출력 `scratch/p979/re%d.json`, 비교 기준 `scratch/p977/re%d.json`, plan 925 기준 `scratch/p977/re925.json`, 929 예외와 932–934 제한 그대로 |
| 34. `run977.sh` 의 치환 수(977 16 번 등)와 `krsha256` 의 256 은 그대로 | 스크립트를 만들 때 줄마다 세어 단정(코딩 때) | ⏭️: 그때 단정 |
| 35. 시험을 옮길 때 `ks[1]` 분기를 뺄 것; 한 번 있는 줄 `scsa_Transport = tran;` | `test_stage_sparc.py:4084–4091`(이 세션 열람), python: S1 글에 그 줄 1 번 | ✅채택 |
| 36. verify979 는 verify977 의 반영 검사(스테이지·관문·명령·객체 묶음·로그·문서·장부)도 가질 것 | `scratch/p977/verify977.py` 구조(§977) | ✅채택 |
| 37. 이름 겹침 없음 | `_facts.out` 의 `exists … False` | ✅사실 |
| 38. 반영 뒤 결과는 아직 확인 못 함 | — | ⏭️ |

### 979.5 결과(2026-12-05; 07 반영, D302·D303; 기록 `09_validation/reconstruction/m4-sparc-scc-adopt-20261205.json` 6c983c5e)
- **내 오류 먼저**: 979.1 에서 머리 주석을 그대로 두는 것을 "§977 처럼" 이라고 적었으나, 머리의 자료 끝을 객체 끝으로 고친 선례(§974)와 다른 선택이었습니다(979.4 의 codex 지적, 계획 1295 줄로 확인). 07 글은 p04 바이트 그대로 두었고, 95 B 와 맞춤 설명은 PROVENANCE 에 적었습니다.
- **07**: 새 파일 `07_kernel/v183.34/sparc/src/bsd/dev/sparc/scsi_config.c`(e290b60e, 300 줄, 모드 644) = §978 p04 S1 바이트 그대로. PROVENANCE 1365 → 1366(가칭 이름 `scsi_make_device`·0xf00b8244, `_scsi_slave` 소속 미정, 공통 다섯 주인 미정, `iopbmap` 은 `intr_iom.c` 정의의 extern), MODIFICATIONS 900 → 901, README 항목 46 에 한 문장(`--plan 979`). 쓰기 도구 `scratch/p979/write979.py`, 사본 `scratch/p979/*.before979`.
- **`stage_sparc.py`** 3951 → 3976 줄(바뀐 옛 줄 다섯 337·2396·2397·3746·3934, `scratch/p979/edit_stage979.py` 가 difflib 로 단정), `SPARC_C` 68, `STAGE_977`·`STAGE_977_SHA`·`SCC979`(07 글 SHA 고정), `precheck_979`(항목 셋). 시험 86 → 87 OK(`test_precheck_979`; 한 파일 꼴로 옮기며 `ks[1]` 분기를 뺌; `scratch/p979/test_stage_sparc.out`).
- **스테이지** `m3p979-stage`: 파일 911, 바뀜 73, 더함 29, 사전검사 3/3(manifest d9bfa8f0); m3p977-stage 와 다른 것은 새 경로 하나뿐. 관문 77 모두 참(새 `sparc977`; `08_build/artifacts/m3p979/gates/gates.json`).
- **반영 비교**(새 도구 `10_tools/reconstruction/m4_sparc_sccadopt.py`; scadopt 와의 차이 `scratch/p979/sccadopt-vs-scadopt.diff` 332 줄; 시험 7 OK `scratch/p979/test_sccadopt.out`): run `m3p979-cc`(cmd a94938ca, RUN 516, EXPECT 259, 상태 모두 0, 지문 앞뒤 = §978 p04; `scratch/p979/run979.out`)에서 받아들임 열쇠 열 모두 참. 앞 객체 258 개가 `m3p977-cc` 와 파일째 같고 명령 0–513 의 상태·로그도 같습니다. 새 객체 `V979__S4_027__scsi_config.o`(fb2e32ae)는 §978 p04 S1 탐침 객체와 파일째 같고(디버그 항목 219 = 219), 로그 514·515 = 탐침 로그 00·01, L1 OBJECT_MATCH(이유 없음), 자료 검사 참(95 B, 재배치 0, 남은 1 B 0). 비교 두 번이 바이트로 같습니다(`scratch/p979/cmp1.json` = `cmp2.json` = 기록).
- **M4 장부 418 → 422**(OBJECT_MATCH 409 + CODE_BSS_INFERRED 13; 이름 넷 `_scsi_add_device`·`_scsa_config`·`_scsi_config`·`_scsi_slave`; 이름 없는 정적 0xf00b8244 528 B 는 주소로 따로 적음).
- **회귀**: `scratch/p979/regress.py` **ALL True 103**(§977 반영 비교 하나 더함; plan 925 예외는 예측대로 문서 넷만 다름; 도구 칸 차이는 `stage_sparc.py` 만; 약 2.6 분; `scratch/p979/regress.out`).
- **검증**: 독립 검증 `scratch/p979/verify979.py`(verify978 의 Mach-O 읽기·재배치 평가를 글자 그대로 옮기고 verify977 의 반영 검사 꼴을 따름, 프로젝트 도구 없음) **ALL OK 32 / 32**(`scratch/p979/verify979.out`): 07·문서, 스테이지·관문, 명령·run, 258 객체 묶음, 새 객체의 재배치 평가(130 개)와 바이트, 기록·장부, 시험, 회귀, 07 git 상태. 앞 검증기(D246) verify978 본문: **FAILURES 43 / 46**(`scratch/p979/verify978-after979.out`) — BAD 는 979.2 에서 예측한 상태 검사 셋(309·310·315 줄)뿐입니다.
- **다음**: `scsi_control.c` 묶음의 남은 단위(R/D, S, ESP)나 §962 의 다른 M4-c, M6 은 사용자 결정 뒤입니다. §978–§979 는 커밋하지 않았습니다.

## 980. M4-SPARC-50 — D304: R(/D)(`scsi_control.c` 묶음의 셋째 단위, `_scsi_chkdma` 를 넣은 꼴·뺀 꼴)의 바이트 탐침(코딩 전 계획, 2026-12-05; 07 불변, 실기는 컴파일만; §978 꼴에 §963 의 `__bss` 판정)

### 980.1 사실(python; `scratch/p980/facts980.py` → `_facts.out`, `_factsb.out`(bss), `xref980.py` → `_xref.out`(sethi/lo 참조, 다른 명령이 쓴 레지스터는 잊음), 풀이 `_dis.out`(`scratch/p963/dis963.py f00b872c f00b8f08`; 이 풀이의 주석은 sethi 값만 따라가 틀린 이름을 붙이는 일이 많아, 아래 참조는 `_xref.out`·명령을 직접 읽은 것만 적음), 셈 `calc980.py` → `_calc.out`)
- **텍스트** [0xf00b872c, 0xf00b8f08) 2,012 B(R1), `_scsi_chkdma` 를 빼면 [.., 0xf00b8ebc) 1,936 B(R0). 함수 15(이름 12, 이름 없는 정적 셋; 모두 `save %sp,-104`): `_scsi_resalloc` 148, `_scsi_pktalloc` 40, `_scsi_dmaget` 52, `_scsi_dmafree` 32, `_scsi_resfree` 40, `_scsi_rinit` 108, `_scsi_addcmds` 176, `_scsi_std_pktalloc` 384, `_scsi_std_pktfree` 144, `_scsi_std_dmaget` 400, 정적 0xf00b8d20 168(DMA 되부름 처리; `_scsi_std_dmaget` 이 그 주소를 `_mb_mapalloc` 의 인수로 넘김), `_scsi_std_dmafree` 84, 정적 0xf00b8e1c 104(되부름 줄에 넣기), 정적 0xf00b8e84 56(줄에서 꺼내기), `_scsi_chkdma` 76. 앞은 받아들인 C 의 `_scsi_reset`, 뒤는 S 의 `_scsi_poll`(0xf00b8f08).
- **부르는 곳**: `_blkclr`·`_kalloc`·`_mb_mapalloc`·`_mb_mapfree`·`_panic`·`_scsi_addcmds`·`_servicing_interrupt`·`_sleep`·`_spln`·`_splr`·`_wakeup` 과 정적 둘, 간접 호출(전송 표 +24·+28·+32·+36, 줄에서 꺼낸 되부름). 외부 자료 `_scsi_spl`·`_scsi_ncmds`·`_dvmamap`(공통), `_scsi_ncmds_per_dev`(SC 자료), `_dvmasize`(0xf0119324).
- **자료** [G10+40, G10+824) = [0xf011f1d8, 0xf011f4e8) 784 B(G10 = 0xf011f1b0, C 의 자료): 40 `_sense_keys`(포인터 23 + 0), 136–484 그 글 23 개(뒤 원소의 글이 앞에, 8 맞춤), 488 `\020\005STS\004XFER\003CMD\002SEL\001ARB`(23 B), 512 `_state_bits`(488 을 가리킴), 516 `_scsi_capstrings`(포인터 9 + 0), 560–680 그 글 9 개(역순), 680·720 `_scsi_resalloc` 의 panic 글 둘, **756 기호 없는 낱말 0**(`_scsi_std_pktalloc`·`_scsi_std_pktfree` 만 읽고 씀: 기다리는 수), 760 `_scsi_rinit` 의 panic 글, 800 `scsi_std_pktalloc`(끝 818), 818–824 0. 기호 셋은 외부. 이미지 구역을 가리키는 맞춘 낱말 33 개(모두 이 구간 안의 글; python). 40–680 은 R 함수가 참조하지 않으므로(풀이) 텍스트 없는 D 객체일 수도, R 의 앞일 수도 있습니다(§975.2; 바이트로 갈리지 않음).
- **`__bss`** [0xf013179c, 0xf0131808) 108 B, 이미지 기호 없음: 0 자유 목록 머리(4 B), 4 패킷 되부름 줄(52 B), 56 DMA 되부름 줄(52 B; 줄 = 수·넣을 자리·꺼낼 자리·누적 수·바쁨 + 되부름 8 칸). R 밖에서 이 구간·자료 낱말 756·정적 셋을 참조하는 곳은 없고(`_xref.out`), 바로 뒤 0xf0131808 은 S 가 씁니다.
- **풀이 요약**(가칭 이름): 패킷 112 B(0 다음, 4–11 주소, 28 상태 블록 포인터, 32 명령 블록 포인터, 52·60·64 DMA 주소·쿠키·크기, 92 `u_short` 플래그, 95 상태 길이, 96 안쪽 상태 3 B, 99 명령 길이, 100 안쪽 명령 12 B). `_scsi_std_pktalloc` 은 자유 목록이 비면 되부름이 1 일 때 잠들고(가로챔 안이면 panic), 아니면 되부름을 줄에 넣고 0; 명령 > 12·상태 > 3 이면 `kalloc`(실패하면 목록 빈 경우로 돌아감). `_scsi_std_dmaget` 은 플래그 아래 셋을 지우고, 버퍼가 DVMA 창 [0xfff00000, +ctob(`_dvmasize`)) 안이면 직접, 되부름 1 이면 `_mb_mapalloc(.., 64, 0, 0)`, 아니면 DMA 줄이 바쁘지 않고 비지 않았을 때 줄에 넣고 0, 그 밖은 `_mb_mapalloc(.., 65, 정적 되부름 또는 0, 0)`.
- **바탕**: `m3p979-stage`(911, manifest d9bfa8f0; §979 기록 6c983c5e 의 입력), 지문 기준 `08_build/artifacts/m3p979/tools-post.txt`. 새 이름(`m4_sparc_rdm.py`, run `m4p980-*`, `scratch/p980/iter`)은 없습니다.

### 980.2 방법(§978 꼴)
1. **후보**: R1 `scratch/p980/iter/pNN/scsi_resource.c`(가칭 파일 이름; 원본 바이트에서 씀, D024·D237): 머리 주석, 가칭 구조체(패킷·주소·전송 표·버퍼·되부름 줄), 표 셋(`sense_keys[]`·`state_bits`·`scsi_capstrings[]`, 글은 원본 바이트), 함수 15 를 주소 차례로(정적 셋은 앞에 선언, 정의는 제자리), `static int` 기다리는 수 `= 0` 은 `scsi_resfree` 와 `scsi_rinit` 사이(자료 756 자리), `__bss` 정적 셋(`static` 정의, 차례 자유 목록·패킷 줄·DMA 줄). 외부는 `extern` 으로(공통 정의 없음). R0 는 R1 에서 `scsi_chkdma` 정의만 뺀 글(도구가 만들고 단정).
2. **도구** `10_tools/reconstruction/m4_sparc_rdm.py`(sccm 바탕, `__bss` 는 ksm 꼴): 두 단위를 `m3p979-stage` 사본의 `src/bsd/dev/sparc/` 에 두고 G1X machdep.c 줄의 SPARC 꼴(`-M`·컴파일)로 한 run `m4p980-sparc-pNN`. 관문: 구역 정확히 `__text`(2,012/1,936)·보통 `__data`(크기 {778, 780, 784})·`__bss` 108; 텍스트 정의 = 이름 12(R0 11) 외부 + 정적 셋 국소(가칭 `_scsi_dma_callback`·`_scsi_cbq_add`·`_scsi_cbq_remove`); 자료 정의 = 외부 셋(0·472·476) + 국소 기다리는 수(716); bss 정의 = 국소 셋(0·4·56); `__data` 재배치 = 정확히 VANILLA 33 개(0–88, 472, 476–508); 나머지는 외부 미정의(값 0) 또는 원본 이름의 COMMON; 국소 이름은 이미지 이름이 아님; 맞춤. 자료 검사는 §973 꼴(재배치 밖 바이트 = 원본, 글 32 개 제자리, 재배치는 L1, 덮지 않은 꼬리 0). L1 은 텍스트·자료·bss 를 고정. 판정: L1 OBJECT_MATCH 면 supported, bss 만 unverified(bss 를 쓰는 함수 여섯 `_scsi_rinit`·`_scsi_addcmds`·`_scsi_std_pktalloc`·`_scsi_std_pktfree`·`_scsi_std_dmaget`·정적 되부름만 MATCH_UNVERIFIED)면 'text and data supported, bss unverified'(§963 K2 꼴). stderr 빈 것 필수. 원본 검사: 함수 자리·이어짐·이름 없는 셋에 기호 없음, 자료 기호·글·0 틈·포인터 33, bss 구간에 기호 없음.
3. **되풀이**: 한도 8(`iter.tsv`). 실패하면 객체와 원본을 함수별로 맞대어 글을 고치고, 같은 바이트 문제가 두 번 남으면 §978 처럼 RTL 진단을 사용자에게 묻습니다.
4. **시험** `test_m4_sparc_rdm.py`(순수 부분, 음성 사례), 비교 두 번 같음, 기록 `09_validation/reconstruction/m4-sparc-rdm-980-20261205.json`, 독립 검증 `scratch/p980/verify980.py`(verify978 의 Mach-O 읽기·재배치 평가를 옮기고 bss 는 텍스트 재배치가 bss 자리를 가리키는지 따로 셈), 앞 검증기 verify979 본문(D246; 예측: 07·문서 상태가 그대로면 32/32).

### 980.3 하지 않는 것·정해지지 않는 것
07·`stage_sparc.py`·앞 도구·기록은 바꾸지 않습니다. 링크·부팅·커밋은 하지 않습니다. 맞아도 원래 파일 경계(D 가 따로인지, `_scsi_chkdma` 의 소속)와 공통·`_dvmasize` 의 주인, 가칭 이름은 정해지지 않습니다. bss 108 B 의 내용(0)은 바이트로 비교할 수 없습니다.

### 980.4 교차검토(codex, 980.1–980.3 코딩 전, 2026-12-05; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1–12. 함수 15 의 자리·크기, 이름 없는 셋에 기호 없음, 자료 기호·포인터 33(0–88·472·476–508)·0 낱말 92·512·글 자리와 역순·756 낱말·끝 818 | 제 `_facts.out`·`_calc.out`(이 세션 python), `_dis.out` 전체를 직접 읽음 | ✅사실 |
| 13. "글 32 개" 는 두 표의 글만; 전체는 37(`state_bits` 글 + 함수 글 넷) | `_facts.out` 의 글 목록(이 세션) | ✅채택: 자료 검사의 글 목록은 37 개 모두 |
| 14–19. bss 세 칸·줄 52 B(수 0·넣을 자리 4·꺼낼 자리 8·누적 12·바쁨 16·칸 20–52); bss 를 직접 쓰는 함수 여섯; 756 낱말은 두 함수만 | `_dis.out` 0xf00b8864–0xf00b8eb8 줄을 직접 읽음 | ✅사실 |
| 20–22. `xref980.py` 는 레지스터 복사(0xf00b89ac `or %g0,%o0,%l2`)·완성된 주소의 −16 변위(0xf00b8c58)·`add` 로 만든 %lo·지연 슬롯·간접 표를 따라가지 못함 → "R 밖 참조 없음" 은 훑기 결과일 뿐 | `_dis.out` 0xf00b89ac·0xf00b8c58 줄(이 세션 grep) | ✅채택: 980.1 의 그 문장은 "이 훑기로 R 밖 참조를 찾지 못함(복사·간접 흐름은 보지 못하는 훑기)" 로 읽습니다 |
| 23. 0xf0131808 은 S(`_scsi_dname`·`_scsi_rname`·`_scsi_cmd_decode`)가 씀 | `_xref.out`(0xf00b936c·93bc·947c) | ✅사실 |
| 24. 오프셋 52 를 "DMA 주소" 라 부르는 것은 해석 | 이름은 가칭 | ✅사실(가칭으로 둠) |
| 25. 목록이 빌 때 되부름 0 이면 줄에 넣지 않고 0 | `_dis.out` 0xf00b89c0–0xf00b8a1c(`be 0xf00b8a7c`) | ✅채택(요약 정정) |
| 26. `kalloc` 실패는 머리를 다시 읽지 않고 빈 목록 검사로 돌아감; 문턱 비교는 부호 있음 | 0xf00b8a64 `ba 0xf00b89b4` + 지연 `or 0,%i0`; 0xf00b8a20·0xf00b8a48 은 cond 2 = `ble`(python 으로 디코드) | ✅사실 → 후보는 `int` 길이 |
| 27–30. 앞선 보조 할당을 풀지 않음; DVMA 검사 넷(부호 없음, `a+n >= base`·`a+n-1 < limit`); 플래그 64/65; 직접 경로 60 = `a-base`·비트 4; 성공 꼬리(64 = 길이, 읽기 아니면 비트 2, 비트 1); 되부름 1 경로는 결과를 검사하지 않음 | `_dis.out` 0xf00b8b90–0xf00b8d1c 직접 읽음; 0xf00b8bb8 cond 5 `bcs`·0xf00b8bd0 cond 13 `bcc`(python) | ✅사실 → 후보에 반영 |
| 31. 정적 되부름은 0 또는 −1, 비교는 **부호 없음**(`bgu`) | 0xf00b8d80 `18800008` cond 12 = `bgu`(python) | ✅채택: 앞 수를 `unsigned` 로 |
| 32–34. `_scsi_rinit` 은 꺼낼 자리·바쁨만 초기화; `_scsi_std_dmafree` 는 비트 1 만 지움; `_scsi_chkdma` 는 부호 없는 비교와 감기는 덧셈 | `_dis.out` 해당 줄 | ✅사실 → `u_long` |
| 35. 자료 크기 778·{778, 780, 784} | `_calc.out` | ✅사실(컴파일 전) |
| 36–41. sccm 자료 검사를 쓰되 재배치 0 관문을 VANILLA 33 으로; ksm bss 판정(여섯 사용자·이유 하나)을 쓰되 stderr 조건을 두 판정 길 모두에; 국소 기호 보호(이미지 이름 아님, 외부 재배치가 국소를 가리키지 않음); 정적 되부름 포인터의 HI22/LO10 은 L1 으로, 같은 구역 호출 재배치는 요구하지 않음; 예상 결과는 bss unverified | `m4_sparc_sccm.py`·`m4_sparc_ksm.py` 의 해당 함수(이 세션 열람: `gates`·`data_check_s`·`judge`) | ✅채택 |
| 42–44. `.lcomm` 차례·맞춤, 756 의 소스 자리·`= 0`, 표가 함수 앞, 정적이 주소 차례 — 모두 가설 | — | ✅채택: 가설로 적고 되풀이로 시험 |
| 45. 바탕 manifest d9bfa8f0·기록 6c983c5e | 제 `_facts`·§979 결과 | ✅사실 |

### 980.5 결과(2026-12-05; 07 불변, 실기는 컴파일만)
- **제 오류**:
  - p03 후보를 만드는 python 이 단정에서 세 번 멈췄습니다. 원인은 `PF_DVMA` 까지 센 `DVMA` 개수, `scsi_chkdma` 의 같은 이름 변수 `base`, `(u_long)DVMA` 개수를 6 으로 잘못 센 것입니다. 단정이 쓰기보다 앞에 있어 파일은 쓰이지 않았고, 마지막에는 기대값을 python 으로 세게 했습니다.
  - verify980 첫 판에는 세 가지 오류가 있었습니다. p01·p02 의 실제 상태 'gate' 를 'not supported' 로 기대했고, p01→p03 차이를 낱말로 거르는 좁은 검사를 썼고, scattered 재배치를 읽지 못했습니다(verify978 에서 옮긴 읽기 함수).
  - 그래서 검사를 "p01 에 다섯 바꿈을 적용하면 p03" 꼴로 바꾸고, scattered 항목은 값이 든 객체 구역으로 푸는 처리를 더했습니다(이 수정은 docstring 에 표시). 둘째 판의 bss 재배치 수(38)는 scattered 5 개를 빠뜨린 것이었습니다.
- **반복**(`scratch/p980/iter.tsv`, 한도 8 중 3):

  | 반복 | 후보 R1·R0 SHA | 결과 |
  |---|---|---|
  | p01 | 64fac5fe·70008434 | 'gate'. 자료는 OK(778 B·재배치 33·글 37), 앞 함수 일곱 MATCH, 텍스트 2,016 B(차이는 아래) |
  | p02 | 3be45fd0·7d4561d9 | 'gate'. 텍스트 2,008 B, `_scsi_std_dmaget` 이 한 낱말 짧음(`sethi` 를 %o3 에 바로 넣고 `or %lo` 없음) |
  | p03 | 9fd5b4b0·495ae9b9 | 둘 다 **'text and data supported, bss unverified'** |

  - p01 텍스트 차이: `_scsi_std_dmaget` +8(DVMA 를 `C-1`·`bleu` 로 비교, 줄 넣기 블록이 매핑보다 앞)과 `_scsi_std_dmafree` −4(`%l0` 복사 없음). 그 뒤 함수는 자리가 밀렸습니다.
  - p02 에서 원본 이미지를 다시 보니 절대 외부 기호 `_DVMA` = 0xfff00000 이 있었습니다. p03 은 받아들인 `intr_iom.c` 와 같은 꼴인 `extern char DVMA[]` 를 씁니다.
- **p01 → p03 바뀐 곳**: p01 에 아래 다섯 바꿈을 적용하면 p03 와 같습니다(verify980 이 확인).
  1. DVMA 매크로를 지움
  2. `extern char DVMA[];` 를 더함
  3. DVMA 비교 넷과 쿠키 계산을 `(u_long)DVMA` 로 씀
  4. 바쁨·수 검사를 if/else 로 씀(매핑이 먼저, 줄 넣기는 else; 두 줄 넣기 꼬리는 컴파일러가 합침)
  5. `scsi_std_dmafree` 가 국소 포인터를 거치게 함
- **p03 판정**(R1·R0 같음):
  - 관문이 모두 참입니다. 구역은 `__text` 2,012/1,936 B, `__data` 778 B(재배치 33 개, 자리 0–88·472·476–508), 0 채움 `__bss` 108 B입니다.
  - 정의는 다음과 같습니다. 이름 12/11 개는 외부, 정적 셋(`_scsi_dma_callback` 1524, `_scsi_cbq_add` 1692, `_scsi_cbq_remove` 1880)은 국소, 자료 외부 셋과 국소 `_scsi_pkt_wanted` 716, bss 국소 셋(0·4·56)입니다.
  - 자료 검사 OK(덮지 않은 꼬리 6 B 는 0), stderr 는 비었습니다.
  - L1 은 NOT_MATCH 이며 이유는 `__DATA,__bss: unverified` 하나뿐입니다.
  - 함수 15/14 개 가운데 bss 사용자 여섯은 MATCH_UNVERIFIED(bss 만 unverified), 나머지는 MATCH 입니다. bss 를 가리키는 텍스트 재배치는 43 개(구역 번호 38 + scattered 5)입니다.
- **같은 바이트**: 두 꼴의 객체는 18526bfb·70440f36 입니다. 비교를 두 번 돌린 결과가 바이트로 같습니다(3699641b).
- **기록**: `09_validation/reconstruction/m4-sparc-rdm-980-20261205.json`(3699641b)
- **도구**: `m4_sparc_rdm.py`(564 줄, a20d818e)와 시험 `test_m4_sparc_rdm.py`(245 줄, a492f19a, 9 OK)
- **실행**: run 셋 `m4p980-sparc-p01`–`p03`, 지문은 반복마다 앞뒤 같고 §979 와 같습니다.
- **검증**:
  - 독립 검증 `scratch/p980/verify980.py`: **44/44**. 원본·객체를 직접 읽고 재배치를 스스로 평가합니다(텍스트 전부, `_DVMA` 는 ABS 로; 자료 33 개). bss 재배치가 여섯 함수 안에만 있는지, 07·문서가 §979 회귀 고정값(`scratch/p979/re925.json`)과 같은지도 봅니다.
  - D246 에 따라 앞 검증기 verify979 본문을 다시 돌렸습니다: **32/32**(예측대로).
- **정해지지 않은 것**:
  - R1·R0 는 같은 이미지 바이트를 내므로 `_scsi_chkdma` 의 주인은 정해지지 않습니다.
  - 표(D)와 R 의 함수 글이 한 객체 안에서 원본 차례대로 맞았습니다. 이것은 D 가 같은 파일이라는 후보를 지지할 뿐, 따로인 D 객체를 배제하지는 않습니다.
  - 소스 차례(표 먼저, 국소 낱말이 `scsi_resfree` 와 `scsi_rinit` 사이, 정적이 주소 차례)는 바이트로 지지된 가설입니다.
  - bss 108 B 는 내용으로 비교할 수 없습니다. 받아들일 때 등급은 CBI(§963 K2 꼴)가 될 것으로 보이며, 받아들이는 계획에서 정합니다.
  - 가칭 이름, 공통 기호와 `_dvmasize` 의 주인도 정해지지 않습니다.

## 981. M4-SPARC-51 — D305 반영: R 의 R1 꼴 `scsi_resource.c` 를 SPARC 덮어쓰기 새 파일로, 259 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-05; 실기는 컴파일만, 07 본 트리 불변; §979 꼴에 §964 의 `__bss` 추론)

### 981.1 사실(python; `scratch/p981/facts981.py` → `_facts.out`, 예측 셈 `scratch/p981/calc981.py` → `_calc.out`)
- **받아들일 글**(D305): §980 p03 의 R1 `scratch/p980/iter/p03/scsi_resource.c`(9fd5b4b0, 447 줄, 9,159 B, ASCII, 줄 끝 공백 없음, 모드 664).
  - 탐침 객체 `08_build/runs/m4p980-sparc-p03/out/P980p03__R1__scsi_resource.o`(18526bfb; stab 349).
    - 구역: `__text` 2,012 B(재배치 202), `__data` 778 B(재배치 33), `__bss` 108 B(재배치 0).
    - COMMON 은 없습니다.
  - 탐침 로그: `-M` stdout 55 B, 컴파일 stdout 0 B, stderr 둘 0 B.
  - 기록 `09_validation/reconstruction/m4-sparc-rdm-980-20261205.json`(3699641b = `cmp-p03.json` = `cmp-p03b.json`; plan 980, decision `['D304']`, iteration p03; 두 단위 모두 'text and data supported, bss unverified'; global_ok·run_ok 참).
  - 탐침 명령 `08_build/runs/tools/m4p980-sparc-p03.cmd`, 지문 `08_build/artifacts/m4p980/p03-tools-post.txt`(= m3p979 tools-post).
- **머리 주석**: "plan 980 (authored, D024/D237)" 이며 다음 원본 구간과 가칭 이름 표시가 있습니다.
  - 텍스트 [0xf00b872c, 0xf00b8f08)
  - 자료 [0xf011f1d8, 0xf011f4e8)(원본 구간 784 B)
  - bss [0xf013179c, 0xf0131808)

  객체 `__data` 는 778 B(끝 0xf011f4e2)이고 남는 6 B 는 0 입니다. 다음 자료(S, 0xf011f4e8)가 8 바이트 맞춤이라 생긴 틈으로 설명되지만, 이것은 단서일 뿐입니다. 머리의 구간은 원본 구간이라 틀리지 않습니다. 그래서 §979 와 같이 07 글은 p03 바이트 그대로 두고, 778 B 와 맞춤 설명은 PROVENANCE 에 적습니다.
- **탐침 경로 = 받아들임 경로**: §980 은 R1 을 `m3p979-stage` 사본의 `src/bsd/dev/sparc/scsi_resource.c` 에 두고 컴파일했습니다(`m4_sparc_rdm.U['scsi_resource']['rel']`). R0(`scsi_resource0.c`)는 받아들이지 않습니다(D305).
- **`__bss` 추론**: §825 의 `zerofill_sparc.analyse` 를 탐침 객체에 돌렸습니다(읽기만).
  - 참조 43 개: HI22 지역 12·scattered 2, LO10 지역 26·scattered 3. 문제는 없고 해는 하나(`unique`)입니다.
  - 후보 [0xf013179c, 0xf0131808), 검사 일곱 모두 참, 음성 검사 잡힘, L1 이유는 bss 하나입니다.
  - 앞 후보 31 개와 겹치지 않습니다. 31 개 = §923 기록(666911f2)의 `bss_others` 29 + `ns_timer` 후보 + §964 기록(455a47aa)의 `machdep` [0xf0131498, 0xf013149c).
  - `zerofill_sparc.conclude` 의 결론은 `reference-inferred` 입니다(D221·D224·§964 꼴, D188 아님).
  - 이웃은 아래 `machdep` [0xf0131498, 0xf013149c), 위 `generalFuncs` [0xf0133050, 0xf01330a0) 입니다.
  - 바탕 run `m3p979-cc` 에서 `__bss` 가 비지 않은 객체 31 개는 위 31 후보와 같습니다(빠진 것·남는 것 없음).
- **07 자리**: `07_kernel/v183.34/sparc/src/bsd/dev/sparc/scsi_resource.c`, common 덮어쓰기, 07 본 트리의 같은 경로는 모두 없습니다. 디렉터리에는 일곱 개가 있습니다(`EventShmemLock.s`·`espdma.c`·`scsi_config.c`·`scsi_control.c`·`scsi_transport.c`·`zs_async.c`·`zs_common.c`). 문서 셋에 `scsi_resource` 는 없습니다.
- **바탕 run** `m3p979-cc`: RUN 516·EXPECT 259, 마지막 `V979__S4_027__scsi_config.o`, cmd a94938ca, 주석 줄 1, `scsi_resource` 0 번. DONE `m3p979-cc 516`, FAILED 없음.
- **스테이지** `m3p979-stage`: 911, `replaced` 73·`added` 29, 사전 검사 3, manifest d9bfa8f0. **관문** 77(plan 979).
- **`stage_sparc.py`** 3,976 줄(1e154f4f): `SPARC_C` 68(끝 `scsi_config.c` 979), 허용 계획 64 개(끝 972·974·977·979).
  - 바뀔 옛 줄 다섯: 341(`SPARC_C` 끝), 2403(`ts`), 2404(`pre`), 3771(관문 사슬 끝), 3959(허용 계획).
  - 더할 자리: 머리 설명 225 줄 뒤(§979 문단 끝), `SCC979` 2001 줄 뒤, `def cmd_cmd` 3634 줄 앞(`precheck_979` 뒤).
  - 시험 파일 4,190 줄, 시험 87.
- **문서**: PROVENANCE 1,366 행, MODIFICATIONS 901 줄, README 줄바꿈 60·항목 61(46 번째 항목 끝에 §979 문장).
- **M4 장부** 422(OBJECT_MATCH 409·CODE_BSS_INFERRED 13; 기록 979 6c983c5e).
- **아직 없는 것**: `m3p981-cc`·`m3p981-stage`·`08_build/artifacts/m3p981`·`08_build/runs/LOCK`·새 도구 `m4_sparc_rsadopt.py`. Git HEAD `cc11962cb`.
- **앞 검증기 기준점**(D246): `scratch/p980/verify980.out`, ALL OK 44 / 44.
- **예측 셈**(python):
  - 스테이지 912·`added` 30·사전 검사 3, 관문 78.
  - RUN 518·EXPECT 260(새 줄 자리 516–517), 새 열쇠 S4_028.
  - 장부 434 = OBJECT_MATCH 409 + CBI 25. R1 의 이름 12 개(`_scsi_resalloc`·`_scsi_pktalloc`·`_scsi_dmaget`·`_scsi_dmafree`·`_scsi_resfree`·`_scsi_rinit`·`_scsi_addcmds`·`_scsi_std_pktalloc`·`_scsi_std_pktfree`·`_scsi_std_dmaget`·`_scsi_std_dmafree`·`_scsi_chkdma`)는 객체 등급을 따라 모두 CBI 입니다(§964 K2 꼴). 이름 없는 정적 셋은 주소로 따로 적습니다.
  - `SPARC_C` 69, 허용 계획 65, 시험 88, 회귀 104, PROVENANCE 1,367·MODIFICATIONS 902.
  - README 앞 토큰 42(§979 의 40 + §979 새 둘)·새 토큰 2.

### 981.2 방법(§979 꼴, 단위 하나; `__bss` 는 §964 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_rsadopt.py`)
1. **07 기록**(`scratch/p981/write981.py`; 단정을 모두 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 = p03 R1 바이트 그대로(모드 644).
   - PROVENANCE 한 행(7 칸) `authored`:
     - D024(참고 글 없음), SPARC 전용 새 파일, D237·D304·D305; 출처 칸 `(none; written from the original bytes)`.
     - 구조체·필드 이름, 정적 함수 이름 셋(`scsi_dma_callback` 0xf00b8d20 168 B, `scsi_cbq_add` 0xf00b8e1c 104 B, `scsi_cbq_remove` 0xf00b8e84 56 B; 원본에 기호 없음), 정적 변수 이름 넷(`scsi_pkt_wanted`, `scsi_pkt_freelist`·`scsi_pkt_cbq`·`scsi_dma_cbq`), 파일 이름은 가칭입니다.
     - 범위·기호: 텍스트 [0xf00b872c, 0xf00b8f08) 2,012 B 의 이름 12 와 정적 셋. `__data` 0xf011f1d8 778 B 는 외부 셋 `_sense_keys`·`_state_bits`·`_scsi_capstrings` 와 글 37·국소 낱말 하나(원본 구간 784 B 의 남는 6 B 는 맞춤으로 설명되는 단서). `__bss` 0xf013179c 108 B 는 CODE+BSS_INFERRED(참조 43, `reference-inferred`).
     - DVMA 는 원본의 ABS 기호 `_DVMA` 를 `extern char DVMA[]` 로 씁니다(`intr_iom.c` 와 같은 꼴).
     - 단위 R 은 §975.2 의 단서이지 원래 파일 경계의 증명이 아닙니다. R1·R0 모두 바이트가 같아 `_scsi_chkdma` 의 원래 소속은 정해지지 않았고(D305 로 R1 을 고름), 표(D)가 같은 파일인지도 정해지지 않았습니다.
     - 파일 SHA, 기록 둘(§980 기록·§981 기록).
   - MODIFICATIONS 한 행(`| 2026-12-05 | `, `plan 981 (D304, D305)`, 근거 칸 §980 기록).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 60 그대로; 새 경로·`--plan 981` 각 한 번; 앞 토큰 42 개는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯):
   - 머리 설명 §981 문단, `SPARC_C` 한 항목(981).
   - 상수 `STAGE_979`·`STAGE_979_SHA`(d9bfa8f0…)·`SRS981 = {경로: SHA}`.
   - `precheck_981`(`precheck_979` 꼴, 항목 1 × 3 = 3).
   - 사슬 `ts`·`pre`(맨 앞), 관문 `(979, STAGE_979)`(78, 새 `sparc979`, 조건 `PLAN >= 981`), 허용 계획 981.
   - 시험 `test_precheck_981`(87 → 88; `test_precheck_979` 를 옮겨 이름·상수를 바꾸고, 변형 고정 글은 R1 에서 한 번만 나오는 줄을 python 으로 골라 씀).
   - 고치기 스크립트 `scratch/p981/edit_stage981.py` 는 difflib 로 바뀐 옛 줄이 [341, 2403, 2404, 3771, 3959] 임을 단정합니다.
3. **스테이지** `m3p981-stage` 예측 912·`replaced` 73·`added` 30, 사전 검사 3. **관문** 78.
4. **명령** `m3p981-cc`:
   - `m3p979-cc` 줄(`V979__` → `V981__`, 출력 낱말만) 다음에 §980 p03 의 R1 두 줄을 붙입니다. `-M` 은 그대로이고, 컴파일 줄은 출력만 `P980p03__R1__scsi_resource.o` → `V981__S4_028__scsi_resource.o` 로 바꿉니다.
   - 탐침 줄은 `m4_sparc_rdm.commands('03')` 의 R1 두 줄로 만들고, 얼린 `m4p980-sparc-p03.cmd` 와 같음을 단정합니다. RUN 518·EXPECT 260.
5. **실기** `scratch/p981/run981.sh`(`run979.sh` 꼴; 바꿀 자리 수는 줄마다 확인하고 단정). 돌리기 전 LOCK·gnfsd. 지문 기준 `08_build/artifacts/m4p980/p03-tools-post.txt`.
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-rs-adopt-20261205.json`). 새 도구는 `m4_sparc_sccadopt.py` 를 바탕으로 판정을 `m4_sparc_rdm` 것으로, `__bss` 는 `m4_sparc_ksadopt.py` 의 꼴로 씁니다. 차이는 `scratch/p981/rsadopt-vs-sccadopt.diff` 로 남기고, 앞 도구는 바꾸지 않습니다.
   - 259 객체가 `m3p979-cc` 와 파일째 같고, 명령 0–515 의 상태·로그가 같아야 합니다.
   - 새 객체:
     - 코드 뷰가 §980 p03 R1 탐침 객체와 같아야 합니다(판정 조건; 파일째 같음과 stab 은 기록만).
     - `-M`·컴파일 로그가 탐침 로그 00·01 과 바이트째 같고 stderr 는 비어야 합니다.
     - `m4_sparc_rdm` 의 `original_ok`·`gates`·`data_check_s`·L1(고정 자리)·`judge` 로 'text and data supported, bss unverified'(`supported` False·`bss_only_unverified` True·`text_data_supported` True) 여야 합니다.
     - `__bss` 는 `zerofill_sparc.analyse`(바꾸지 않음) → 앞 후보 31 과의 겹침(`m5_sparc_minimon.overlaps`) → `zerofill_sparc.conclude` 로 매깁니다. 후보 = [0xf013179c, 0xf0131808), 검사 일곱 참, 음성 검사 잡힘, 겹침 없음, `reference-inferred` 가 모두 성립할 때만 CODE+BSS_INFERRED 입니다.
     - 바탕 run 에서 `__bss` 가 비지 않은 객체 31 개가 앞 후보 31 개와 같아야 합니다.
     - 단위 판정(`unit_ok`)은 §979 것을 옮기지 않습니다(그것은 `supported is True` 를 요구하므로). §964 K2 꼴로 위 상태·bss 분류·코드·로그·상태를 함께 요구합니다.
   - 07 파일(= p03 R1 바이트), PROVENANCE·MODIFICATIONS 각 한 행, README 문장, D304·D305 행, 스테이지·관문을 봅니다.
   - **M4 장부** 422 → 434(이름 12 개 모두 CODE+BSS_INFERRED; OBJECT_MATCH 409·CBI 25; 이름 없는 정적 셋은 주소로 따로).
7. **시험·회귀·검증**
   - **시험** `test_m4_sparc_rsadopt.py`(§979·§964 시험 꼴; 음성 사례 포함, 특히 K2 꼴 단위 판정의 조합).
   - **회귀**: 103 + §979 반영 비교 = 104. `scratch/p979/regress.py` 를 `scratch/p981/regress.py` 로 옮기고 다음을 바꿉니다.
     - 새 일 `('m4_sparc_sccadopt.py', 'compare', 979)` 를 더합니다.
     - 출력 `scratch/p981/re%d.json`, 기준 `scratch/p979/re%d.json`.
     - plan 925 예외는 문서 넷이 §979 기준과 모두 다르고 지금 파일과 같아야 예측대로입니다(07 기록을 쓴 뒤 돌림).
     - 도구 칸 차이는 `stage_sparc.py` 만 허용합니다.
     - `ALL True 104` 가 아니면 종료 1 입니다.
   - **독립 검증** `scratch/p981/verify981.py`: verify980 의 Mach-O 읽기·재배치 평가(scattered 포함)를 옮기고 프로젝트 도구는 쓰지 않습니다. `__bss` 자리는 HI22/LO10 에서 따로 풀어 하나인지 봅니다.
   - **앞 검증기**(D246) verify980 본문 예측: 07·문서 상태를 보는 셋만 BAD, `FAILURES 41 / 44`. 셋은 "git status of 07 = the plan 979 state", "07 documents = the plan 979 regression pins", "07: no scsi_resource file" 입니다. 기록 980 의 도구 목록에는 `stage_sparc.py` 가 없고 입력 파일도 바뀌지 않으므로 SHA 검사는 참으로 남는다고 봅니다(실행으로 확인).

### 981.3 하지 않는 것
링크·부팅·커밋은 하지 않습니다. R0 꼴, 다른 단위(S·ESP), 앞 기록·도구·검증기, `zerofill_sparc.py`·`m4_sparc_rdm.py` 는 건드리지 않습니다. p03 R1 글은 한 바이트도 바꾸지 않습니다.

### 981.4 교차검토(codex, 981.1–981.3 코딩 전, 2026-12-05; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1–7, 10–14, 19–25. 981.1 의 수·경로·SHA·로그 크기, bss 분석(참조 43, 후보, 검사 일곱, 음성 잡힘, `reference-inferred`), 07 자리, 바탕 run·스테이지·관문, `stage_sparc.py` 줄 341·2403·2404·3771·3959 와 넣을 자리 | 이 세션의 `scratch/p981/_facts.out`·`_calc.out`(python 실행 출력), `diff stage_sparc.before979.py stage_sparc.py`·grep 출력 | ✅사실 |
| 8–9. 784/778 차이는 받아들임을 막지 않고, 머리 주석을 두는 것이 §979 의 실제 선택 | 980.1 의 python 셈(끝 0xf011f4e2, 0 6 B), 계획 979.5 | ✅사실(PROVENANCE 에 적음) |
| 15–18. 겹침 목록은 정확히 31(§923 29 + `ns_timer` + §964 `machdep`); §966–§979 객체는 bss 가 비어 더할 후보 없음 | python: `m3p979-cc` 의 S4_015–S4_027 객체 bss 크기(모두 없음), `_facts.out` 의 31 = 31 | ✅사실 |
| 26–30. 예측(912·30·3, 관문 78, RUN 518·EXPECT 260, S4_028, 장부 434 = 409 + 25, 이름 12 모두 CBI) | `_calc.out`, `m4_sparc_ksadopt.py` 의 장부 줄 | ✅사실; 분류 값은 `CODE+BSS_INFERRED`, 합계 열쇠는 `CODE_BSS_INFERRED` 로 둠 |
| 31–32. 단위 판정은 K2 꼴이어야 하고, `m4_sparc_rdm.judge` 는 `stderr_empty` 다음에 `bss_relocs` 를 받음 | `m4_sparc_rdm.py:245` 서명(grep), `m4_sparc_ksadopt.py` `unit_ok` | ✅채택 |
| 33. 함수 기록에 `data_sections`(구역 이름 열쇠)가 있어야 함; §979 도구의 함수 기록에는 없음 | `m4_sparc_sccadopt.py:275-276`(sed) | ✅채택 |
| 34. §979 도구의 탐침 기록 조건(`supported` 참)은 그대로 쓰면 안 됨 | `m4_sparc_sccadopt.py:177-181`(sed) | ✅채택: §980 기록은 두 단위 'text and data supported, bss unverified'·`supported` 거짓을 요구 |
| 35. `bss_set_ok` 를 받아들임 열쇠에 넣고 §923·§964 기록을 고정·해시 | `m4_sparc_ksadopt.py:59-60`(sed) | ✅채택 |
| 36. `V981__` 이름은 `analyse` 계산에 영향 없음 | `zerofill_sparc.py` `analyse`(이 세션 열람: 이름은 `object` 칸에만 들어감) | ⚖️부분: 근거는 맞으나 반영 객체는 아직 없어 실행으로 확인 |
| 37–38. 회귀 104; 새 일은 `scratch/p979/re979.json` 이 없어 기록과 비교; plan 925 예외는 DECISIONS 가 이미 다르고 나머지 셋은 지금 §979 고정값과 같음 | python: `re979.json` 없음, `re925.json` 대조(셋 True, DECISIONS False) | ✅사실 |
| 39. verify980 본문 예측 41/44(345·349·353 줄의 셋) | `scratch/p980/verify980.py` 의 그 검사 셋(내가 쓴 글) | ✅사실 |
| 40–41. README 토큰 42 + 2, PROVENANCE 7 칸 꼴 | `calc981.py` 출력, PROVENANCE 1366 행 | ✅사실 |
| 42. 기록 이름 `rs-adopt` 와 도구 이름 `rdadopt` 가 어긋남 | 계획 1882·1891·1915·1927 줄(grep) | ✅채택: 도구 `m4_sparc_rsadopt.py`·시험 `test_m4_sparc_rsadopt.py`·차이 `scratch/p981/rsadopt-vs-sccadopt.diff` 로 통일(981.1–981.2 의 해당 낱말을 고침) |
| 43. 독립 검증 범위를 §979·§964 처럼 문서·스테이지·관문·명령·바탕 객체·로그·기록·장부까지 | `scratch/p979/verify979.py` 절 구성(이 세션 실행 출력의 절 1–6) | ✅채택 |
| 44. 독립 bss 해는 참조마다 다른 객체 값과 scattered 더함(16)을 넣어야 함; §964 의 단순 꼴은 못 씀 | `scratch/p964/verify964.py:198-207`(sed), `_facts.out` scattered_addends [16] | ✅채택: HI22/LO10 마다 d = 원본 값 − 객체 값으로 풀어 하나인지 봄 |
| 45. 바이트 문제는 없으나 받아들임 성공은 아직 미확인 | — | ✅사실(실행으로 확인) |

### 981.5 결과(2026-12-05)
- **07 기록**(`scratch/p981/write981.py`):
  - 새 파일 `07_kernel/v183.34/sparc/src/bsd/dev/sparc/scsi_resource.c` = p03 R1 바이트 그대로(9fd5b4b0, 447 줄, 모드 644).
  - PROVENANCE 1,366 → 1,367, MODIFICATIONS 901 → 902, README 46 번째 항목에 한 문장(줄바꿈 60 그대로).
  - 보존본은 `scratch/p981/*.before981` 입니다.
- **`stage_sparc.py`** 3,976 → 4,001 줄(c832e32f):
  - 바뀐 옛 줄은 다섯(341·2403·2404·3771·3959)이며, `scratch/p981/edit_stage981.py` 가 difflib 로 단정했습니다.
  - `SPARC_C` 69, `STAGE_979`·`STAGE_979_SHA`·`SRS981`, `precheck_981`(항목 셋).
  - 시험 87 → 88 OK(`test_precheck_981`; `scratch/p981/test_stage.out`).
- **스테이지·관문**: `m3p981-stage` 912·`replaced` 73·`added` 30·사전 검사 3/3(manifest db0a5174). 관문 78 모두 참(새 `sparc979`).
- **도구** `10_tools/reconstruction/m4_sparc_rsadopt.py`(435 줄, 567f04c9; §979 도구와의 차이 `scratch/p981/rsadopt-vs-sccadopt.diff`).
  - 981.4 의 채택 셋을 반영했습니다: `RDM.judge` 의 `bss_relocs`, 함수 기록의 `data_sections`, §980 기록 조건, `bss_set_ok`.
  - 시험 `test_m4_sparc_rsadopt.py` 9 OK(`scratch/p981/test_rsadopt.out`). 처음 쓴 `test_others` 의 음성 사례 하나는 무엇이 와도 통과하는 꼴이어서, 첫 실행 뒤 지우고 다시 돌렸습니다.
- **실기** `m3p981-cc`(`scratch/p981/run981.sh`, cmd 6c98be5b): RUN 518 모두 0, DONE 518, FAILED 없음. 지문 앞 = 뒤 = §980 p03 뒤.
- **반영 비교**: `compare` 두 번의 출력(`scratch/p981/cmp1.json` = `cmp2.json`, 출력 글도 같음)을 기록 `09_validation/reconstruction/m4-sparc-rs-adopt-20261205.json`(85cfb324)로 옮겼습니다.
  - 받아들임 열쇠 11 개 모두 참, `accepted` 참.
  - 259 객체가 `m3p979-cc` 와 파일째 같고, 명령 0–515 의 상태·로그가 같습니다.
  - `bss_set` 31 = 31(빠짐·남음 없음).
  - 새 객체 `V981__S4_028__scsi_resource.o`:
    - 탐침 객체와 파일째 같고(18526bfb, stab 349 = 349), 로그도 탐침과 같으며 stderr 는 비었습니다.
    - 상태 'text and data supported, bss unverified', L1 은 NOT_MATCH 이고 이유는 `__DATA,__bss: unverified` 하나입니다. 자료 검사는 참, `__bss` 재배치 43 입니다.
  - `__bss`:
    - 후보 [0xf013179c, 0xf0131808), 참조 43(HI22 지역 12·scattered 2, LO10 지역 26·scattered 3).
    - 겹침 없음, 음성 검사 잡힘, `reference-inferred` → **CODE+BSS_INFERRED**.
    - 이웃은 아래 `machdep`·위 `generalFuncs` 입니다.
  - **M4 장부 422 → 434**(OBJECT_MATCH 409·CODE_BSS_INFERRED 25; 이름 12 개 모두 CBI). 이름 없는 정적 셋 0xf00b8d20(168 B)·0xf00b8e1c(104 B)·0xf00b8e84(56 B)은 주소로 따로 적었습니다.
- **회귀** `scratch/p981/regress.py` **ALL True 104**(약 4 분; `scratch/p981/regress.out`).
  - 새 일 979 는 기록과 같고, 도구 칸 차이는 `stage_sparc.py` 하나입니다.
  - plan 925 예외는 예측대로 문서 넷만 다릅니다.
- **독립 검증** `scratch/p981/verify981.py` **ALL OK 36 / 36**(`verify981.out`).
  - 프로젝트 도구는 쓰지 않았습니다.
  - `__bss` 자리는 HI22 구간 교차와 LO10 나머지로 직접 풀어 하나(0xf013179c)를 얻었습니다. LO10 원본 칸을 1 바꾸면 해가 없습니다(셋 모두).
- **앞 검증기**(D246) verify980 본문: `FAILURES 41 / 44`(`scratch/p981/verify980-after981.out`). BAD 는 981.2 에서 예측한 셋(07 git 상태, §979 고정 문서·`stage_sparc.py` SHA, `scsi_resource` 없음)뿐입니다.
- **남은 것**:
  - 링크·부팅·커밋은 하지 않았습니다. §978–§981 은 커밋하지 않았습니다.
  - `_scsi_chkdma` 의 원래 소속, 표(D)가 같은 파일인지, 공통 기호·`_dvmasize` 의 주인은 정해지지 않았습니다.
  - 다음 단위는 사용자 결정입니다(§975.2 의 남은 묶음: S·ESP 등).

## 982. M4-SPARC-52 — D306: S(`scsi_control.c` 묶음의 넷째 단위)의 바이트 탐침(코딩 전 계획, 2026-12-05; 07 불변, 실기는 컴파일만; §980 꼴)

### 982.1 사실(python; `scratch/p982/facts982.py` → `_facts.out`, `facts982b.py` → `_factsb.out`(이미지 전체 텍스트의 sethi/lo 참조), `facts982c.py` → `_factsc.out`(자료 배치·부르는 곳), 풀이 `_dis.out`(`scratch/p949/dis.py f00b8f08:f00b949c`; 풀이의 이름 주석은 sethi 값만 따라가 틀린 것이 많아, 아래 참조는 `_factsb.out`·명령을 직접 읽은 것만 적음), 셈 `calc982.py` → `_calc.out`)
- **텍스트** [0xf00b8f08, 0xf00b949c) 1,428 B, 함수 13 개(모두 이름 있음, 이름 없는 정적 없음). 크기 합은 1,428 B 입니다.
  - 함수: `_scsi_poll` 240, `_scsi_pollintr` 12(빈 함수), `_makecom_g0` 136, `_makecom_g0_s` 140, `_makecom_g1` 140, `_makecom_g5` 140, `_get_pktiopb` 196(`save %sp,-176`), `_free_pktiopb` 56, `_scsi_cookie` 12(빈 함수), `_scsi_dname` 92, `_scsi_rname` 68, `_scsi_mname` 92, `_scsi_cmd_decode` 104.
  - 앞은 §981 에서 받아들인 R 의 `_scsi_chkdma`(0xf00b8ebc, 76 B), 뒤는 §977 에서 받아들인 T 의 `_pkt_transport`(0xf00b949c)입니다.
- **부르는 곳**: `_pkt_transport`·`_us_spin`·`_blkclr`(= `_bzero` 같은 주소)·`_rmalloc`·`_rmfree`(둘)·`_scsi_resalloc`·`_scsi_resfree`·`_sprintf`(넷). 외부 자료는 `_iopbmap`(`__common` 0xf013db00)입니다. `_scsi_poll` 은 `_scsi_pollintr` 의 주소를 패킷 +16 에 넣습니다.
- **자료** [G10+824, G11) = [0xf011f4e8, 0xf011f9c8) 1,248 B. 이미지 기호는 하나도 없습니다(모두 정적).
  - +0: 낱말 60(0x3c). `_scsi_poll` 만 읽습니다(바쁨 되풀이 수).
  - +4: 포인터 10 개(장치 형식 이름, `_scsi_dname`). +48–197 은 그 글 10 개이며, 뒤 원소의 글이 앞에 옵니다.
  - +200 `Not Present`, +216 `<unknown device type 0x%x>`(`_scsi_dname` 의 글).
  - +244: 포인터 21 개(`_scsi_rname`). +328–605 는 그 글이고, +608 `<unkown reason 0x%x>`(원본 바이트의 철자 그대로)입니다.
  - +632: 포인터 18 개(`_scsi_mname`). +704–1064 는 그 글입니다.
  - **+1068: 포인터 4 개**(글 +1088–1176). 이미지 텍스트에도 이미지의 어떤 낱말에도 이를 가리키는 참조가 없습니다(`_factsb.out`, 이 절의 python 훑기).
  - +1184 `IDENTIFY`, +1200 `<unknown msg 0x%x>`(`_scsi_mname`), +1224 `<undecoded cmd 0x%x>`(`_scsi_cmd_decode`).
  - 마지막 글은 1,245 에서 끝나고 1,245–1,248 의 3 B 는 0 입니다.
  - 이미지 구역을 가리키는 맞춘 낱말은 53 개(10 + 21 + 18 + 4)이고, 모두 이 구간 안 글의 시작을 가리킵니다. 포인터 낱말 밖의 0 아닌 덩어리는 글 59 개(+3 의 `<` 는 낱말 60 의 낮은 바이트)입니다.
  - 앞 8 B 는 `6300000000000000`(R 자료의 끝), 뒤는 G11 의 `@(#)scsi`(T 의 SCCS 글)입니다. D0·G11 은 8 의 배수입니다.
- **`__bss`**: `_scsi_dname`·`_scsi_rname`·`_scsi_mname`·`_scsi_cmd_decode` 넷이 0xf0131808 의 버퍼 하나(`sprintf` 출력, 이미지 기호 없음)를 `%hi`/`%lo` 짝 넷으로 씁니다. 이 자리는 §981 의 R `__bss` 끝과 같습니다.
  - 이미지 전체 텍스트에서 그 뒤로 처음 참조되는 주소는 0xf0131848(`_kmgetc_silent`)이므로, 버퍼 크기의 위 한계는 64 B 입니다(python).
  - `facts982b.py` 의 훑기(sethi 와 그 뒤 즉시값 짝, 곧은 줄만)로는 그 사이에 참조되는 주소가 없습니다. 이 훑기는 가지 길·레지스터 복사·포인터를 따라가지 않으므로(실제로 `_scsi_mname` 의 짝을 놓침, 982.4) 없음의 증명이 아닙니다. 64 B 는 S 버퍼가 0xf0131848 의 다른 변수와 겹치지 않는다는 가정 아래의 위 한계입니다. km 객체는 SPARC 에서 받아들인 적이 없어 그 `__bss` 시작은 알 수 없습니다.
  - **버퍼 크기는 바이트로 정해지지 않습니다**(텍스트·자료 바이트는 크기와 무관).
- **풀이 요약**(가칭 이름, 패킷 구조는 §981 의 `struct sc_pkt` 와 같은 자리):
  - `_scsi_poll(pkt)`: 패킷 +20(플래그)·+16(완료 함수)를 저장하고, +20 |= 1, +16 = `scsi_pollintr` 로 둡니다. 바쁨 되풀이 수만큼 `pkt_transport` 를 부릅니다(1 이 아니면 그만).
    - +40 낱말의 위 16 비트가 0x0100 이면 `us_spin(10000)` 하고 다시 합니다.
    - +40 바이트가 0 이 아니면 그만, 상태 블록(+28 포인터)의 바이트 & 0x3e == 8(바쁨)이면 `us_spin(1000000)`, 아니면 결과 0.
    - 수는 기다림 길에서만 늘고, 한계(자료 +0)는 기다림마다·끝에서 다시 읽습니다. 끝에 +20·+16 을 되돌리고, 수 ≥ 한계이고 결과가 0 이면 수를, 아니면 결과를 돌려줍니다(한계까지 되풀이만 하면 결과 -1; 명령 그대로 읽음, 원래 글은 바이트로 정해지지 않음).
  - `_makecom_g0/_g0_s/_g1/_g5(pkt, devp, flag, cmd, addr, cnt)`: 장치의 +4·+8 낱말을 패킷 +4·+8 로 옮기고, +20 = flag, 명령 블록(+32 포인터) 0 = cmd, 낱말 0 에 LUN(패킷 +10 & 7)을 21 비트 자리에 넣고, 나머지 바이트를 그룹별로 씁니다.
  - `_get_pktiopb(ap, datap, cdblen, statuslen, datalen, readflag, func)`: func 가 0·1 이 아니면 0, datap 가 0 이면 0, 아니면 *datap = 0. `struct buf` 크기 68 B 의 지역 변수를 `blkclr` 하고 `rmalloc(iopbmap, (datalen + 3) & ~3)` 합니다. readflag 면 b_flags = 1, b_bcount = datalen 으로 두고 `scsi_resalloc(ap, cdblen, statuslen, &buf, func)` 을 부릅니다. 성공하면 *datap = b_addr, 실패하면 `rmfree`.
  - `_free_pktiopb(pkt, datap, datalen)`: 둘이 0 이 아니면 `rmfree(iopbmap, (datalen + 3) & ~3, datap)` 하고, `scsi_resfree(pkt)` 합니다.
  - `_scsi_dname(dtype)`: (dtype & 31) <= 9 면 표[dtype & 31], dtype == 63 이면 `Not Present`, 아니면 `sprintf(buf, ...)` 하고 buf 를 돌려줍니다.
  - `_scsi_rname(reason)`: (reason & 255) <= 20 이면 표, 아니면 sprintf.
  - `_scsi_mname(msg)`: (msg & 255) <= 17 이면 표, (msg & 0x98) == 0x80 이면 `IDENTIFY`, 아니면 sprintf.
  - `_scsi_cmd_decode(cmd, tab)`: 표의 글마다(0 원소에서 멈춤) 첫 바이트(부호 없음)가 cmd & 255 이면 글+1 을 돌려주고, 없으면 cmd & 255 로 sprintf 합니다.
- **바탕**: `m3p981-stage`(912, manifest db0a5174; §981 기록 85cfb324 의 입력), 지문 기준 `08_build/artifacts/m3p981/tools-post.txt`. 새 이름(`m4_sparc_spm.py`, run `m4p982-*`, `scratch/p982/iter`, 07·스테이지의 `scsi_subr*`)은 없습니다.

### 982.2 방법(§980 꼴, 단위 하나)
1. **후보** `scratch/p982/iter/pNN/scsi_subr.c`(가칭 파일 이름; 원본 바이트에서 씀, D024·D237).
   - 머리 주석, 가칭 구조체(§981 의 패킷·주소 자리, 68 B 버퍼), 외부는 `extern` 으로(공통 정의 없음).
   - 자료는 정적 다섯을 둡니다: `static int` 바쁨 수 `= 60`(맨 앞), `static char *` 표 넷(10·21·18·4 원소, 글은 원본 바이트 그대로, `<unkown reason 0x%x>` 의 철자 포함).
   - `__bss` 는 `static char` 버퍼 하나(크기 64 = 위 한계; 바이트로 정해지지 않는 선택).
   - 함수 13 개는 주소 차례로 둡니다. 표와 함수의 차례는 자료 배치에서 나온 가설입니다(바쁨 수, `scsi_poll`..`scsi_cookie`, 장치 형식 표, `scsi_dname`, 이유 표, `scsi_rname`, 메시지 표 둘, `scsi_mname`, `scsi_cmd_decode`).
   - 쓰지 않는 표(+1068)가 이 컴파일러에서 나오는지는 탐침으로 봅니다.
2. **도구** `10_tools/reconstruction/m4_sparc_spm.py`: `m4_sparc_rdm.py` 를 `scratch/p982/derive_spm.py` 로 옮겨 단위 하나로 바꾸고, 차이를 남깁니다.
   - 단위를 `m3p981-stage` 사본의 `src/bsd/dev/sparc/scsi_subr.c` 에 두고, G1X machdep.c 줄의 SPARC 꼴(`-M`·컴파일)로 한 run `m4p982-sparc-pNN` 을 돌립니다.
   - 관문:
     - 구역은 정확히 `__text` 1,428, 보통 `__data`(크기 {1245, 1248}), `__bss` 64 입니다.
     - 텍스트 정의는 이름 13 개(모두 외부), 자료 정의는 국소 다섯(0·4·244·632·1068), bss 정의는 국소 하나(0)입니다.
     - `__data` 재배치는 정확히 VANILLA 53 개입니다.
     - 나머지는 외부 미정의(값 0) 또는 원본 이름의 COMMON 이고, 국소 이름은 이미지 이름이 아니며, 맞춤을 봅니다.
   - 자료 검사는 §973 꼴입니다(재배치 밖 바이트 = 원본, 글 59 개 제자리, 재배치는 L1, 덮지 않은 꼬리 0). 글 목록 `STRINGS` 는 포인터 낱말을 뺀 0 아닌 덩어리에서 python 으로 만들어 상수로 둡니다(`strings_from` 은 +327 을 잘못 잡고 +504 `ovr` 를 놓치므로 쓰지 않음, 982.4).
   - R 꼴에서 바꿀 것: `r0_from_r1`·`cand_texts_ok`·R0 만들기를 빼고, 스테이지 추가 수 2 → 1, `cmd_collect_ok`·`run_info` 의 수집 지도 `{1: .., 3: ..}` → `{1: ..}`, 기준 스테이지·해시·기록·지문, 단위·후보·run·출력 이름, manifest·기록의 plan·decision, 도구 이름과 limits 글.
   - 원본 검사(`original_ok`): 함수 13 개의 자리·연속, 이웃 `_scsi_chkdma`·`_pkt_transport`, 자료 구간 앞뒤 8 B·기호 없음·글·포인터 53·+0 낱말 `0000003c`(덮음 목록에 넣음, 982.4), bss 64 B 구간 안에 기호 없음.
   - L1 은 텍스트·자료·bss 를 고정합니다.
   - 판정:
     - L1 OBJECT_MATCH 면 supported 입니다.
     - bss 만 unverified 이고 bss 를 쓰는 함수 넷만 MATCH_UNVERIFIED 이면 'text and data supported, bss unverified' 입니다(stderr 빔, bss 재배치 ≥ 4).
     - 그 밖은 not supported 입니다.
     - 관문의 `__bss` 64 는 고른 후보를 시험할 뿐, 다른 크기가 원본과 맞지 않는다는 뜻이 아닙니다. 기록에는 자리(참조로 추론)와 크기(고른 값)를 나누어 적습니다.
3. **되풀이**: 한도 8(`iter.tsv`). 실패하면 객체와 원본을 함수별로 맞대어 글을 고칩니다. 같은 바이트 문제가 두 번 남으면 §978 처럼 RTL 진단을 사용자에게 묻습니다.
4. **시험** `test_m4_sparc_spm.py`(순수 부분, 음성 사례).
   - 비교는 두 번 같아야 하고, 기록은 `09_validation/reconstruction/m4-sparc-spm-982-20261205.json` 입니다.
   - 독립 검증 `scratch/p982/verify982.py` 는 verify981 의 Mach-O 읽기·재배치 평가·bss 풀이를 옮깁니다.
   - 앞 검증기(D246) verify981 본문 예측: 07·문서·기록을 바꾸지 않으므로 36/36 입니다.

### 982.3 하지 않는 것·정해지지 않는 것
07·`stage_sparc.py`·앞 도구·기록은 바꾸지 않습니다. 링크·부팅·커밋은 하지 않습니다.

맞더라도 다음은 정해지지 않습니다.
- 원래 파일 경계(S 가 한 객체인지).
- 쓰지 않는 표의 원래 쓰임.
- 버퍼 크기(64 는 위 한계일 뿐)와, 그 등급을 받아들일 때 어떻게 매길지(반영 계획에서 정함).
- `_scsi_poll` 끝 판정의 원래 글.
- 가칭 이름.

### 982.4 교차검토(codex, 982.1–982.3 코딩 전, 2026-12-05; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 2–15. 사실 출력 재현, 이미지 SHA, 함수 13 개·크기·이웃, 부르는 곳, `_iopbmap` `__common`, 자료 구간·표 넷·글 59·끝 1245·꼬리 3·앞뒤 8 B, 버퍼 사용자 넷 | 이 세션의 `_facts.out`·`_factsc.out`·`_calc.out`(python 실행 출력), `_dis.out` 0xf00b9408·0xf00b9418(`_scsi_mname` 의 bss 짝) | ✅사실 |
| 16. `facts982b.py` 훑기가 `_scsi_mname` 을 놓침 | `_factsb.out` 0xf0131808 줄(셋만), `_dis.out` 321·325 줄 | ✅채택: 982.1 에 훑기의 한계를 적음(사용자 넷은 풀이에서 나온 것) |
| 17–18. 0xf0131808–0xf0131848 에 다른 참조가 없다는 것은 증명되지 않음; 64 는 겹치지 않는다는 가정 아래의 위 한계 | `facts982b.py` 24–36 줄(곧은 줄·즉시값만) | ✅채택: 982.1 을 그렇게 고침 |
| 19–21·23–28·31–34. 풀이 요약(+40 낱말 마스크, 기다림 값, 빈 함수, makecom 바이트, 지역 버퍼 68 B, 이름 함수) | `_dis.out` 해당 줄(이 세션 열람) | ✅사실 |
| 22. `_scsi_poll` 의 수·한계 다시 읽기·끝 식을 더 정확히 | `_dis.out` 43–58 줄 | ✅채택: 982.1 을 고침 |
| 29. 일곱째 인수 [%fp+92] 는 ABI 와 맞음, 직접 부르는 곳은 없음 | `_dis.out` 205 줄; 부르는 곳은 `_factsc.out` 의 부름 목록이 S 안만이라 확인 못 함 | ⚖️부분: 인수 자리는 사실, 원형은 정해지지 않음 |
| 30. `get_pktiopb` 가 datap 0 을 거절하고 *datap = 0 | `_dis.out` 212–215 줄(0xf00b9254·0xf00b9260) | ✅채택: 982.1 을 고침 |
| 35. `scsi_cmd_decode` 는 cmd & 255 와 견줌 | `_dis.out` 337 줄(0xf00b9448 `and %o2,255`), 0xf00b9490 | ✅채택: 982.1 을 고침 |
| 36–38. 단위 하나로 바꿀 때 R 전용 부분(`r0_from_r1`, 추가 수 2, 수집 지도 두 곳, 상수들) | `m4_sparc_rdm.py` 359·401 줄(grep), 300–330 줄 열람 | ✅채택: 982.2 에 목록을 적음 |
| 39. `strings_from` 은 S 에서 틀림(+327 `0unexpected_bus_free`, +504 `ovr` 놓침) | python: `strings_from` 58 개, (327, ..) 있음, 504 없음 | ✅채택: 글 목록을 포인터 낱말을 뺀 덩어리로 만든 상수로 |
| 40. `original_ok` 가 +0 낱말을 덮지 않으면 실패 | `m4_sparc_rdm.py` 428–436 줄(덮음 = 글 + 재배치 낱말뿐) | ✅채택: +0 낱말 검사와 덮음 |
| 41–42·44–45. 자료 검사 꼴 유지, 판정 꼴 적절(자리와 크기를 나눠 적음), L1 은 겹침을 보지 않음, 앞 후보와 겹침 없음 | `m4_sparc_rdm.py` 197–239 줄 열람; 겹침은 이 세션 python(앞 31 + R 목록 출력) | ✅사실(L1 내부 동작은 ⚖️: codex 의 메모리 실험만, 탐침에서 확인) |
| 43. 64 관문은 고른 후보만 시험함 | 계획 982.2 | ✅채택: 982.2 에 적음 |
| 46. 쓰지 않는 정적 배열이 남은 앞 사례: `scsi_transport.c` 의 `sccsid` | `scsi_transport.c` 11 줄 열람(`static char sccsid[]`), §977 OBJECT_MATCH | ✅사실; 이 표가 나오는지는 탐침으로 봄 |
| 47–48. 글 역순의 R 앞 사례, 남은 위험(식 꼴·부분 낱말·자료 차례) | `scsi_resource.c` 82–111 줄(이 세션 열람), §980 되풀이 | ✅사실 |
| 49–50. 바탕·이름 비어 있음, verify981 36/36 | 이 세션 `ls`·`verify981.out` | ✅사실 |

### 982.5 되풀이 p01–p05 결과와 D307 의 RTL 진단 1 단계 d01·d02(코딩 전 계획, 2026-12-06)
- **도구** `10_tools/reconstruction/m4_sparc_spm.py`(537 줄, ac5c6267). `scratch/p982/derive_spm.py` 가 `m4_sparc_rdm.py` 에서 개수를 단정하며 치환해 만들었고, 차이는 `scratch/p982/spm-vs-rdm.diff`(239 줄)입니다. 글 59 개는 포인터 낱말과 +0 낱말을 뺀 0 아닌 덩어리에서 python 으로 뽑았습니다(982.4). 시험 `test_m4_sparc_spm.py` 8 OK(`scratch/p982/test_spm.out`). 실행은 `scratch/p982/run982.sh`(run980.sh 에서 개수 단정 치환; 첫 시도는 제 개수 예상 12 가 실제 11 이라 쓰기 전에 멈췄음)입니다.
- **되풀이**(`scratch/p982/iter.tsv`). 비교는 두 번씩 모두 같고, 모든 run 상태는 0, stderr 는 0 B 입니다. 자료 검사는 다섯 번 모두 참입니다(`__data` 1,245 B, 재배치 53, 글 59; 쓰지 않는 +1068 표도 나옴).
  - p01(글 154d9e50): 관문(텍스트 1,420 B). 앞 여섯 함수 MATCH. `_get_pktiopb` 가 −8 B 입니다. 원본은 들어올 때 `ap` 를 `%l3` 로 옮기고 `%i0` 를 0 으로 두는데, 후보는 `ap` 를 `%i0` 에 둡니다(func·rlen 레지스터도 바뀜). `_free_pktiopb`·`_scsi_cookie`·`_scsi_dname`·`_scsi_cmd_decode` 는 명령이 같고 재배치 낱말만 다르며, `_scsi_rname`·`_scsi_mname` 은 p02 와 같은 차이(분기·블록 차례)가 이미 있습니다(982.6).
  - p02(edeefb2a): `pkt = 0` 으로 시작하고 앞 두 `return` 을 `return (pkt)` 로 → 텍스트 1,428 B, 11 함수 MATCH/MATCH_UNVERIFIED. `_scsi_rname`·`_scsi_mname` 은 블록 차례가 다르고, 그에 따라 분기(rname `bleu`/원본 `bgu`, `ba,a`/`ba`; mname `be`/원본 `bne,a`)와 지연 칸 배치도 다릅니다. 원본은 표 길(·IDENTIFY 길)을 먼저 두고 sprintf 길이 끝으로 흘러드는데, 후보는 앞 `if` 의 then(return) 블록을 끝으로 옮깁니다.
  - p03(128a1654): p02 에 sprintf 길을 `else { }` 로 감쌈 → 텍스트가 p02 와 바이트로 같음(sha 1f8fa537…).
  - p04(ab831081): rname/mname 을 변수 `s` 하나로 끝에서 돌려줌(sprintf 뒤 `s = 버퍼`) → 블록 차례는 원본과 같아졌지만 `s` 가 `%l0` 에 놓임(원본 `%i0`; 끝 `restore %g0,%l0,%o0`).
  - p05(776b8a14): `s = 버퍼;` 를 sprintf 앞에 두고 `sprintf(s, …)` → `s` 는 `%i0`. 남은 것은 rname 2 B·mname 5 B 로, 버퍼/`IDENTIFY` 주소 상위부(`sethi`)의 임시 레지스터가 후보 `%o0`, 원본 `%i0` 입니다. mname 은 그 밖에 0xf00b9404 의 `bne`(원본 `bne,a`)가 다릅니다. 이것이 `__text` 전체에서 재배치 자리 밖의 유일한 다른 낱말입니다. 재배치 자리의 레지스터 칸은 rname +36·+40, mname +48·+52·+60·+64 에서 다르고(python, 호출 변위 제외), 즉시값 차이는 L1 참조 차이 0 입니다. 레지스터 선택과 `,a` 선택의 인과는 바이트로 정해지지 않습니다(982.6).
  - **제 잘못**: 982.2 의 "같은 바이트 문제가 두 번 남으면 RTL 진단을 묻는다" 를 p02·p03 뒤에 지키지 않고 p04·p05 를 돌렸습니다. 또 iter.tsv 의 p03 줄("p02 와 같은 텍스트")을 확인하기 전에 적었고, 곧바로 sha 로 확인했습니다(위 값).
- **D307**(사용자 선택 "RTL 진단 (Recommended)", 2026-12-06): §978 꼴의 진단을 합니다.
  - **1 단계**: run 두 개.
    - **d01**: p05 글을 그대로 `m4p982-p05-stage`(manifest dad5e75f…, 명령 `m4p982-sparc-p05.cmd` 2b1a79d5…, 객체 dd7b536c…, 글 776b8a14…)에서 컴파일합니다. §951 의 덤프 깃발 13 개(`m4_sparc_ckd.DFLAGS`)를 `-g` 앞에 더하고 `RUNIN stage/d01` 로 한 번 더 돌립니다(run `m4p982-d01`).
    - **d02**: p02 글(`m4p982-p02-stage` manifest 004a33bc…, 명령 ff176ae8…, 객체 a8365ef8…, 글 edeefb2a…)을 같은 꼴로 돌립니다(run `m4p982-d02`).
    - 명령 파일의 컴파일 줄은 하나이고, `-o stage/P982pNN__S__scsi_subr.o` 로 끝나는 줄을 단정해 고릅니다. `-I` 11·`-imacros` 1·`-c`·`-o` 의 상대 경로에 `@R/` 를 붙여 `@R` 14 개를 단정합니다. 소스는 `@R/src/src/bsd/dev/sparc/scsi_subr.c`, 출력은 `@R/stage/dNN/scsi_subr.o`, `EXPECT dNN/scsi_subr.o` 입니다.
  - **같음 확인**(run 마다, 덤프를 읽기 전; 같지 않으면 그 run 의 덤프 읽기는 단정으로 멈춤): 객체가 해당 pNN 객체와 머리(파일 형·CPU 형·부형·플래그)·코드(`m4_sparc_ckd.obj_view`: 절·바이트·재배치·비디버그 기호)가 같아야 합니다. 디버그 기호는 값까지 맞대며, 예상 차이는 소스 경로 한 줄(`/ndrv/openstep-kernel-remade/08_build/runs/m4p982-dNN/src/src/bsd/dev/sparc/scsi_subr.c` 대 `src/src/bsd/dev/sparc/scsi_subr.c`)뿐입니다. 어긋나면 덤프를 해석하지 않고 멈춥니다.
  - **읽을 곳**: 패스마다(`.rtl` … `.dbr`) `;; Function scsi_dname`(대조: 두 run 모두 MATCH_UNVERIFIED, 텍스트 바이트·참조는 같고 bss 만 미검증)·`scsi_rname`·`scsi_mname` 구간을 자릅니다. 세 함수는 작으므로 구간의 레코드를 모두, 잘림 없이 적습니다.
    - (1) **차례**: 패스마다 `code_label`·`jump_insn`·`call_insn`·`barrier`·`note`(블록 경계) 의 uid 차례를 적습니다. `.dbr` 등에서 `sequence` 안에 중첩된 레코드도 그 자리에서 함께 세고(분기와 지연 칸의 짝, 지연 칸의 `annul` 여부를 함께 적음), 원본 차례(표 → [IDENTIFY →] sprintf → 끝)와 처음 달라지는 패스를 적습니다(d02 에서 rname/mname; d01 은 대조).
    - (2) **상위부 임시**: `(high:` 을 담는 레코드와 그 목적 의사, 그 의사를 쓰는 `lo_sum` 레코드, `.lreg` 의 `Register N used …` 줄, `.greg` 의 `;; N conflicts:`·`;; N preferences:` 줄과 `;; Register dispositions` 줄(의사 → 하드)을 적습니다. 배정 줄만으로 최종 레지스터를 말하지 않고, `.greg` 뒤 `.sched2`·`.jump2`·`.dbr` 의 레코드를 따라가 객체 낱말과 맞춥니다. dname(d02, `%i0` 에 놓여 맞음)과 rname/mname(d01, `%o0`)을 맞댑니다.
    - 해석은 덤프 글에서 읽은 사실만 적고, 컴파일러 소스는 보지 않습니다. uid·의사 번호는 함수·run 안에서만 뜻이 있으므로, run 사이 비교는 내용(표 적재, `IDENTIFY`, `sprintf` 호출)과 흐름으로 짝짓습니다. 덤프는 차례가 처음 달라 보이는 스냅숏을 말할 뿐 바꾼 변환 자체를 증명하지 않으며, `.rtl` 에서 이미 다르면 그보다 앞은 말할 수 없습니다.
  - **새 도구** `10_tools/reconstruction/m4_sparc_spmd.py` + `test_m4_sparc_spmd.py`: `m4_sparc_sccd.py` 의 1 단계 부분(`dump_line_s`·`function_text`·`stab_tuples`·`stabs_compare`·`equiv_data`·`dumps_text` 의 틀)을 S 와 run 둘(d01 ← p05, d02 ← p02)로 고쳐 씁니다. `site_s`·`shape`·`anchors`·`P_STATE`·변형 묶음(`BATCH`)·`cmd_record` 는 옮기지 않고, `order`(중첩 포함 경계 레코드 차례)·`highs`(상위부 레코드)를 새로 씁니다. 기준(스테이지·manifest·명령·글·객체와 그 해시)은 d01 → p05, d02 → p02 로 run 마다 둡니다. `ABS_PREFIX` + run + `src/src/bsd/dev/sparc/scsi_subr.c` 의 정확한 경로 하나만 바꿔 맞댑니다. 1 단계 기록은 두 기준·두 같음 결과·덤프 해시·읽기 출력을 담습니다. `m4_sparc_sccd.py`·`m4_sparc_ckd.py`·`m4_sparc_spm.py` 는 바꾸지 않습니다.
  - **실기** `scratch/p982/run982d.sh dNN`(`scratch/p978/run978d.sh` 에서 개수 단정 치환; d01 → `m4p982-p05-stage`, d02 → `m4p982-p02-stage` 를 인수로 고르며, d01 전용 이름 모두와 지문 기준 m3p977 → m3p981 을 바꿈). 돌리기 전에 LOCK 와 gnfsd 를 따로 확인합니다.
  - **2 단계**(변형 묶음)는 덤프를 읽은 뒤 따로 계획하고 교차검토합니다. p06–p08 은 남은 되풀이 한도(셋)이며, 반드시 쓰는 것은 아닙니다. 07·`stage_sparc.py`·앞 도구는 바꾸지 않습니다.

### 982.6 교차검토(codex, 982.5 코딩 전, 2026-12-06; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. p01 의 "뒤 함수는 재배치 낱말만 다름" 은 rname/mname 에 틀림 | `odis.py … p01 … _scsi_rname f00b9394 68`: +12 `bleu`/`bgu`, +20 이하 배치 다름 | ✅채택: 982.5 를 고침(제 오기) |
| 2. p02 의 "명령은 같고 차례만 다름" 은 지나침(분기·지연 칸 다름) | 이 세션 p02 `odis.py` 출력(rname +12 `bleu`/`bgu`, +40 `ba,a`; mname +44 `be`/`bne,a`) | ✅채택: 982.5 를 고침 |
| 3. 대조 dname 은 MATCH 가 아니라 MATCH_UNVERIFIED | `summ.py cmp-p02.json`·`cmp-p05.json` 출력 | ✅채택 |
| 4. 임시 레지스터와 `,a` 의 인과는 정해지지 않음 | 바이트만으로는 원인 변환을 말할 수 없음(982.5 문구 "그 때문에") | ✅채택: 문구를 고침 |
| 5–20·22–26·31. 도구 줄 수·해시, diff 239, 유도 재현, 글 59, 시험 8, 해시(p01–p05), 텍스트 크기, 상태, 비교 두 번 같음, 상태 0·stderr 0, 자료 검사, 원본 기준 | 이 세션 `wc`·`sha256sum`·hash python 출력, `cmp` 다섯 쌍 "same", `summ.py` 출력, `test_spm.out` | ✅사실(유도 재현·입력 해시 현재성은 codex 실행만 ⚖️, 행동 무관) |
| 21. p01 `_get_pktiopb` 진단 | 이 세션 `odis.py` 출력 | ✅사실 |
| 23. p02·p03 `__text` 같음 | 이 세션 python sha 1f8fa537… 둘 | ✅사실 |
| 27–30. p05: 재배치 밖 다른 낱말은 0xf00b9404 하나; 재배치 자리 레지스터 칸 rname +36·+40, mname +44 이하 | 이 세션 python 낱말 비교(`nonreloc` 1 개, regfield 줄 1200·1204·1280·1284·1292·1296; 호출 낱말은 변위라 제외) | ✅채택: 982.5 에 적음 |
| 32. `odis.py` 는 `sethi` 레지스터를 보이지 않음 | `odis.py` 출력의 `sethi` 줄 | ✅사실: 위 python 낱말 비교로 대신함 |
| 33–36. 두 명령 줄의 `-Isrc/` 11·`-imacros`·`-g`·`-c`·`-o` 각 1, 컴파일 줄 고르기, 경로 바꿈, 깃발 13 | 이 세션 python 셈(39/41 낱말, 11, 1, 1), `m4_sparc_ckd.py` 26 줄 | ✅사실(경로 바꿈 재현은 codex 실행만, 도구 시험에서 확인) |
| 37·39·40. obj_view 범위, 경로 한 줄 차이 예상, 값까지 맞대기 | `m4_sparc_sccd.py` 119–126 줄, 978.7 의 d01 결과 | ✅사실 |
| 38. `header_equal` 은 파일 형·CPU 형만 봄 | `m4_sparc_sccd.py` 172 줄 열람 | ✅채택: 부형·플래그까지 보게 하고 982.5 에 적음 |
| 41–45. run 마다 같음 단정, 기준을 run 별로, 978 전용 부분 빼기, 정확한 경로 정규화, 기록 꼴 | `m4_sparc_sccd.py` 20–30·216–220·451–479 줄 열람 | ✅채택: 982.5 에 적음 |
| 46–48. `parse_dump` 은 주석 줄을 버림; `.greg` conflicts/preferences 줄; `.dbr` 의 `sequence` 중첩 | `m4_sparc_ckd.py` 85–100 줄; `scsi_config.c.greg` 5–9 줄(`;; 68 conflicts:` …); `scsi_config.c.dbr` 88–91 줄 | ✅채택: 읽기에 넣음 |
| 49–52. 처음 달라 보이는 스냅숏일 뿐; uid·의사 번호는 run 안에서만; 배정만으로 최종 레지스터를 말하지 않음; 지연 칸은 길별로 | 판단형(위 열람으로 근거 확인) | ✅채택: 982.5 의 해석 한계로 적음 |
| 53–54. 두 스테이지에서 run 둘은 `kr_run.py prepare` 와 맞음; 스크립트의 d01 전용 이름·m3p977 기준을 바꿔야 함 | `scratch/p978/run978d.sh` 열람(이 세션) | ✅채택 |
| 55–58. 새 도구 없음, 이력은 확인 못 함, 남은 한도 3, 읽기 전용 | `ls` 없음 확인; 8 − 5 = 3(iter.tsv 5 줄) | ✅사실 |

### 982.7 d01·d02 결과(덤프에서 본 사실)와 변형 묶음 v01(코딩 전 계획, 2026-12-06)
- **도구** `10_tools/reconstruction/m4_sparc_spmd.py`(278 줄, e5e5abd2) + 시험 `test_m4_sparc_spmd.py` 7 OK(`scratch/p982/test_spmd.out`). 실행 `scratch/p982/run982d.sh`(run978d.sh 에서 개수 단정 치환; 첫 시도는 제 개수 예상 6 이 실제 7 이라 쓰기 전에 멈췄음).
- **d01·d02**: 두 run 모두 상태 `00 0`, stderr 0 B, 지문 앞뒤 같음(m3p981 과 같음), 덤프 13 개 모두 있음, 다른 파일 없음. 객체는 각각 p05·p02 객체와 머리(파일 형·CPU 형·부형·플래그·끝)·코드가 같습니다. 디버그 기호는 값까지 맞대어 소스 경로 한 줄만 다릅니다(`scratch/p982/equiv-d01.out`·`equiv-d02.out`, `ok` 참). 덤프 읽기 출력은 `scratch/p982/dumps-d01.out`(3,944 줄)·`dumps-d02.out`(3,702 줄)입니다.
- **차례(d02, return 꼴)**:
  - `.rtl` 의 rname 은 소스 차례입니다: insn 12–13 비교·`gtu` 분기 → 26, 표 블록(insn 15–22, 22 = `%i0` 에 적재), insn 23 `(use %i0)`, `jump 24 → 50`, 꼬리표 26, sprintf 블록(28–43, 43 = `%i0` 에 `lo_sum`), insn 44 `(use %i0)`, `jump 45 → 50`, `NOTE_INSN_FUNCTION_END`, 꼬리표 50.
  - `.jump` 에서 처음 달라집니다. 분기 13 이 `leu → 26` 으로 뒤집히고, sprintf 블록이 바로 이어지며 `jump 45 → 52` 가 됩니다. insn 44·23 과 `jump 24` 는 없어집니다. 표 블록(꼬리표 26, insn 15–22)이 그 뒤로 가고, 새 꼬리표 52 와 새 insn 51 `(use %i0)` 이 이어집니다. 이 차례가 `.dbr` 까지 남습니다.
  - dname·mname 도 `.jump` 에서 두 번째 `if` 의 then 블록(Not Present·IDENTIFY)이 끝(새 꼬리표 62·67 앞)으로 갑니다. dname 은 원본도 그 차례이고(MATCH_UNVERIFIED), mname 원본은 옮겨지지 않은 차례(표 → IDENTIFY → sprintf)입니다.
- **상위부 임시(d01, 변수 꼴)**:
  - rname 의 `s` 는 r70 이고, `.lreg` "used 4 times across 9 insns; crosses 1 call", `.greg` "70 preferences: 24", 배정 "70 in 24"(`%i0`)입니다.
  - 버퍼 상위부 r77 은 `.lreg` "used 2 times across 4 insns in block 2"(한 블록 안)이고, 배정 "77 in 8"(`%o0`)입니다. `.greg` 에 r77 의 conflicts/preferences 줄은 없습니다. insn 29 `%o0 = high(scsi_name_buf)`, insn 30 `%i0 = lo_sum(%o0, …)` 입니다.
  - 대조로 d02 의 return 꼴 rname 은 `.rtl` insn 42–43 이 `r81 = high`, 하드 `%i0 = lo_sum(r81, …)` 이고, `.cse` 에서 insn 43 이 `%i0 ← r76`(호출 앞에서 만든 버퍼 주소의 복사)이 됩니다. r76 은 `.lreg` "used 3 times across 14 insns in block 1; crosses 1 call"(한 블록 안의 의사)입니다(982.8).
  - mname 도 같은 꼴입니다(`dumps-d01.out` 의 `scsi_mname` 부분).
- **블록 노트**: 세 함수 가운데 `NOTE_INSN_BLOCK_BEG/END` 는 d01 의 rname·mname 에 하나씩 있습니다(지역 `char *s` 선언). d02 의 세 함수와 d01 의 dname 에는 없습니다(python 셈; 두 run 모두 `scsi_poll`·`get_pktiopb` 에도 있음). d01 의 dname(return 꼴)은 d02 처럼 `.jump` 에서 옮겨집니다.
- **해석의 한계**: 덤프는 차례가 `.jump` 스냅숏에서 처음 달라진다는 것만 말합니다. 바꾼 규칙과 그 조건은 덤프로 증명되지 않습니다. 다만 두 사실이 맞물립니다. (가) 원본 rname/mname 의 상위부 임시가 `%i0` 인 것은, 한 블록 안의 버퍼 주소 의사가 하드 `%i0` 로 복사되는 return 꼴(d02, 객체도 `%i0`)과 맞습니다. 변수 꼴에서는 그 값이 여러 블록의 `s`(r70)로 가고 상위부 의사(r77)는 `%o0` 가 됩니다. (나) 변수 꼴의 rname·mname 에서는 블록이 옮겨지지 않았습니다. 다만 d01 에는 블록 노트와 함께 다른 흐름(갈래가 공유 꼬리 insn 47 `%i0 ← r70` 로 감)도 있어, 옮겨지지 않은 까닭이 노트인지 그 흐름인지는 d01 만으로 갈리지 않습니다(982.8). 그래서 **가설**: return 꼴에 지역 선언을 더해 블록 노트가 생기면 `.jump` 의 옮김이 막혀, 원본처럼 return 꼴의 레지스터와 소스 차례가 함께 나올 수 있습니다. dname(지역 선언 없음)은 원본도 옮겨진 차례이므로 이 가설과 어긋나지 않습니다.
- **v01 묶음**(변형 2 + 대조 v00). 각 변형 글은 도구가 p02 글(edeefb2a)에서 정해진 삽입만으로 만든 글(`vtext`)과 바이트로 같아야 합니다: rname 의 `\tu_char reason;\n{\n` 뒤에 표지 줄 `\t/* plan 982 vNN */` 과 변형 줄·빈 줄, mname 의 `\tu_char msg;\n{\n` 뒤에 같은 변형 줄·빈 줄(표지 없음). 그 밖(표 둘 포함)은 바이트로 같습니다(982.8).
  - v00 = p02 그대로(탐침 경로 대조; 객체가 p02 객체와 코드상 같아야 함).
  - v01: rname 과 mname 의 `{` 다음에 쓰지 않는 지역 `\tchar *s;` 와 빈 줄을 둡니다(가설 시험: 블록 노트).
  - v02: rname 과 mname 의 `{` 다음에 블록 범위 선언 `\textern int sprintf();` 와 빈 줄을 둡니다(같은 가설, 함수 안 외부 선언 꼴).
  - v03(위약): v01 과 같은 자리에 선언 대신 주석 줄 `\t/* no declaration */` 와 빈 줄을 둡니다(줄 수를 맞춘 대조; 줄 번호 노트만 바뀌는 효과를 가름).
  - 갈래 판단: v01·v02 의 `.rtl` 에 블록 노트가 생기고, 실행 RTL·return 흐름이 p02(v00)와 같으며(uid 번호 차이는 허용), `.jump` 의 옮김이 없어지면 노트 설명을 지지합니다. 옮김이 남으면 그 꼴에서는 노트만으로 충분하지 않다는 반증입니다. v03 은 옮김이 남아야 대조로 성립합니다.
  - 두 변형 모두 돌려주는 값은 p02 와 같습니다. 원래 글에 그런 선언이 있었는지는 바이트로 정해지지 않으며, 맞아도 글 후보일 뿐입니다.
- **경로·run**: 변형 글 `scratch/p982/iter/vNN/scsi_subr.c`, 탐침 경로 `src/m4probe982/vNN/scsi_subr.c`(단위 경로가 아님), 스테이지 `08_build/runs/tools/m4p982-v01-stage` = `m4p982-p02-stage` 복사 + 변형 넷(913 → 917 파일), run `m4p982-v01`(4 줄 `RUNIN stage/vNN`, 덤프 깃발 포함; p02 컴파일 줄에서 소스만 탐침 경로로). 실행은 `scratch/p982/run982v.sh`(`scratch/p978/run978v.sh` 에서 개수 단정 치환, 지문 기준 m3p981, LOCK·gnfsd 먼저)입니다.
- **판정**(변형마다): `m4_sparc_spm` 의 관문(`gates`)·고정 자리 L1·`data_check_s`·`judge`(stderr 는 변형 줄 하나의 `.err` 0 B, `-M` 줄은 없으므로 dep 는 "돌리지 않음" 으로 적고 판정에는 참으로 넘김, `bss_relocs` 는 spm 의 §963 꼴 셈을 PAIR 묶음·scattered 처리째 옮김, 함수마다 `data_sections` 를 구역 이름 열쇠로). 함께 보는 것: 재배치 밖 차이 낱말과 재배치 자리 레지스터 칸 차이(rname/mname 구간), v00 의 p02 같음(`obj_view` 코드 + 머리; 원본 경로가 달라 디버그 기호는 보지 않음), 덤프 읽기(같은 `order`·`highs`·레지스터 줄; `NOTE_INSN_BLOCK_BEG` 수). 비교는 두 번(`cmp-v01-1.json`·`-2.json` 같아야 함)입니다.
- **도구**: `m4_sparc_spmd.py` 에 2 단계(`variant_ok`·스테이지·명령·비교·덤프 읽기·기록)를 더합니다. `m4_sparc_sccd.py` 2 단계의 틀을 옮기되, 판정은 `m4_sparc_spm` 의 것을 씁니다. 1 단계 함수는 바꾸지 않고, `dump_line_s` 에만 기준 run 인수(기본값 = 목적 run)·소스 경로 인수(기본값 = 단위 경로)를 더해, 변형 줄은 d02 의 컴파일 줄을 바탕으로 `stage/vNN` 으로 내보내고, d01·d02 줄은 지금 만든 명령 파일의 줄과 같음을 시험합니다. 시험도 더합니다.
- **기록** `09_validation/reconstruction/m4-sparc-spmd-982-20261206.json`(d01·d02 같음·덤프 읽기, v01 비교 두 번·덤프 읽기).
- **후보 고르기**: `supported` 뿐 아니라 `text_data_supported`(bss 만 미검증)인 변형도 후보로 적고 그 꼴을 함께 적습니다. 차이 낱말은 rname(+1164, 68 B)·mname(+1232, 92 B) 구간에서, 텍스트가 1,428 B 일 때만 셉니다. run 확인은 spm `run_info` 의 강한 확인(입력 파일 현재값, 정규 파일만, 출력 manifest)을 `RUNIN`·변형당 줄 하나로 옮깁니다.
- **다음**: 지지된 변형이 있으면 그 글 바꿈을 p02 에 옮긴 p06 을 단위 경로에서 되풀이합니다(남은 한도 셋). 07 반영은 따로 사용자 결정입니다. 하나도 없으면 멈추고 여쭙니다.

### 982.8 교차검토(codex, 982.7 코딩 전, 2026-12-06; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1·2. 후보 고르기는 `text_data_supported` 로; 함수마다 `data_sections`(구역 이름 열쇠)가 있어야 spm `judge` 가 돎 | `m4_sparc_spm.py` 226–261 줄(`judge` 의 `f['data_sections']`), 443–446 줄(이름 바꿈) 열람 | ✅채택 |
| 3·26. d01 은 노트와 흐름(공유 꼬리)이 함께 달라 원인이 갈리지 않음 | `scsi_subr.c.rtl`(d01) 2300–2312 줄: insn 47 `%i0 ← r70`, 48 `use`, `jump 49 → 55` | ✅채택: 982.7 해석을 좁히고 갈래 판단을 적음 |
| 4–20·22·24. 도구 줄 수·해시, 시험 7, 같음 재현, 지문, 덤프 읽기 재현, d02 `.rtl`/`.jump` 차례, dname/mname 옮김, 원본 차례, d01 레지스터, 노트 수 | 이 세션 `dumps-d0N.out` 해당 부분, `equiv-d0N.out`(ok 참), `run-d0N.out`("fingerprints same as plan 981", "post == pre"), d01 mname `.greg` 줄(69/70 in 24, 79/80 in 8) | ✅사실(재현은 codex 실행만 ⚖️, 행동 무관) |
| 21. `.rtl` 의 하드 `%i0` 목적은 배정 경로를 증명하지 않음; `.cse` 에서 `%i0 ← r76`, r76 은 호출을 건넘 | `scsi_subr.c.cse`(d02) 2157–2160 줄, `.lreg` 2949 줄 "Register 76 used 3 times across 14 insns in block 1; crosses 1 call" | ✅채택: 982.7 을 고침 |
| 23·25. 노트는 `scsi_poll`·`get_pktiopb` 에도 있음; d01 의 dname 도 옮겨짐 | python 셈(이 세션, 함수별 BLOCK_BEG); d01 dname 은 return 꼴 그대로 | ✅채택: 범위를 적음 |
| 27·28. v01/v02 는 `.rtl` 에서 노트가 생기고 흐름이 같을 때만 가름; 줄 수를 맞춘 위약 대조가 쓸모 있음 | 판단형(위 d01 흐름 차이로 근거) | ✅채택: v03(위약)과 갈래 판단을 더함 |
| 29. 블록 안 typedef 변형 | 판단형; 이 묶음의 질문(노트가 옮김을 막는가)에는 v01–v03 으로 충분 | ⏭️미채택(결과에 따라 다음 묶음에서 검토) |
| 30·31. `order()` 는 빠뜨린 레코드 없음; 구조 요약일 뿐 annul 을 풀지 않음 | 이 세션 `order()` 시험(`test_order`)과 978 `.dbr` 실행(중첩 `jump_insn 36 -> 159`·`insn/s 53`) | ⚖️부분: 빠뜨림 없음은 codex 실행만; 한계는 사실(전체 레코드도 함께 적음) |
| 32–34. 표지·선언은 diff 4 줄; 구간 규칙은 mname 을 찾고 끝을 잡아야 함; 넓은 구간은 사이의 표 바꿈도 허용 | p02 글 286–337 줄 열람(296 줄 rname 끝, 298·319 표, 336 mname 끝) | ✅채택: 도구가 정해진 삽입으로 만든 `vtext` 와 바이트로 같음을 요구 |
| 35. `dump_line_s` 에 기준 run 과 목적 run 인수를 나눠야 함 | `m4_sparc_spmd.py` 38–42 줄(`BASES[d]`) 열람 | ✅채택 |
| 36·38. `-M` 없음은 dep "돌리지 않음"; `bss_relocs` 는 PAIR 묶음·scattered 째 옮김 | `m4_sparc_spm.py` 424–430·456–464 줄 열람 | ✅채택 |
| 37·39–41. 고정 자리 L1·자료 검사, 대조는 `obj_view`+머리, manifest(913 → 917), 비교 두 번 | `m4_sparc_spm.py` 440–455 줄; `m4_sparc_ckd.py` 71–83 줄; 파일 수는 변형 넷으로 917(python 셈은 도구 단정) | ✅채택(codex 의 916 은 변형 셋 기준, v03 을 더해 917) |
| 42. 차이 낱말 구간 rname +1164/68, mname +1232/92, 텍스트 1,428 일 때만 | python: 0xf00b9394 − 0xf00b8f08 = 1164, 0xf00b93d8 − 0xf00b8f08 = 1232(아래 셈 출력) | ✅채택 |
| 43. 재배치 자리 레지스터 비교는 칸 단위로, 호출 변위는 레지스터가 아님 | 이 세션 python regfield 출력(호출 낱말 제외) | ✅채택 |
| 44·45. 978 run 확인보다 spm `run_info` 가 강함; 978 전용 상수 바꾸기 | `m4_sparc_spm.py` 336–376 줄 열람(input_files_now·regular_only·output_manifest) | ✅채택 |
| 46·47. 선언이 데이터를 만들지 않음; stabs 만의 차이는 관문·`obj_view` 가 무시 | 판단형 + `m4_sparc_ckd.py` 71–83 줄(`obj_view` 는 비디버그 기호만) | ⚖️부분: 실행 RTL·프레임 변화 여부는 컴파일로 봄 |
| 48–50. 2 단계 미구현, 이력은 확인 못 함, 읽기 전용 | `ls`(없음) | ✅사실 |

### 982.9 v01 묶음 결과(2026-12-06): 블록 노트 가설 반증
- **도구** `m4_sparc_spmd.py` 581 줄(19bb9a67; 1 단계본은 `scratch/p982/m4_sparc_spmd.step1.py`), 시험 `test_m4_sparc_spmd.py` 165 줄(2f46e5f0) 11 OK(`scratch/p982/test_spmd2.out`). 제 실수 둘: (가) 2 단계 덧붙임을 raw 문자열로 쓰면서 `R_SITE`·`M_SITE` 의 `\n`·`\t` 를 두 번 이스케이프해, 첫 시험이 `vtext` 단정에서 멈췄습니다(쓰기 전 영향 없음, 두 줄 고침). (나) 판정 경로 건식 시험에서 함수 칸 `section` 을 빠뜨려 KeyError 가 났습니다. 도구에는 그 칸이 있고, 칸을 맞춰 다시 돌리자 p02·p05 의 저장된 판정(not supported, p05 rname 2 B·mname 5 B)과 같았습니다. `word_diffs` 는 p05 객체에서 982.5 의 값(rname 레지스터 칸 +36·+40, mname 낱말 +44·레지스터 칸 +48·+52·+60·+64)을 그대로 냅니다.
- **run** `m4p982-v01`(`scratch/p982/run982v.sh` = run978v.sh 에서 개수 단정 치환; LOCK 없음·gnfsd 확인 뒤): 917 입력 파일, 명령 4, 상태 모두 0, 게시 65 파일, 지문 m3p981 과 같고 앞뒤 같음(`scratch/p982/run-v01.out`). 변형 글 v00 edeefb2a(= p02), v01 6624eb36, v02 0ae98452, v03 fe0a1ece(각 355 줄, v00 350 줄).
- **비교** 두 번(`scratch/p982/cmp-v01-1.json`·`-2.json` 바이트 같음): global·control·run 모두 참. 네 변형 모두 `code_equal_p02` 참, stderr 0 B, 자료 ok, `bss_relocs` 8, 판정 not supported(rname 31 B·mname 22 B 다름 = p02 와 같음). supported·text_data_supported 없음.
- **덤프**(`scratch/p982/dumps-v01.out`, python 셈): `NOTE_INSN_BLOCK_BEG/END` 는 v01·v02 의 rname·mname 에 하나씩 생겼고(`.rtl`·`.jump`), v00·v03 과 모든 dname 에는 없습니다. 그런데 v01 rname 의 `.jump` 도 `call_insn 41` 이 `code_label 27`(표 블록)보다 앞입니다. v00 과 같이 옮겨졌습니다.
- **판단**: 지역 선언의 블록 노트는 생겼지만 `.jump` 의 옮김을 막지 못했습니다. 그러므로 982.7 가설(노트가 옮김을 막음)은 이 꼴에서 반증입니다. d01 에서 옮겨지지 않은 까닭은 노트가 아니라 다른 흐름(갈래가 공유 꼬리 `%i0 ← s` 로 감, 982.8 행 3·26)일 가능성이 남습니다. 이것도 증명은 아닙니다.
- **원본 관찰**(`scratch/p982/_dis.out` 292–331 줄, 다시 읽음): rname 원본은 sprintf 쪽에서 버퍼 주소를 호출 전에 `%i0` 에 만들고(`sethi %hi,%i0; or %i0,8,%i0`), `%o0 ← %i0` 로 넘깁니다. 호출 뒤에는 바로 에필로그입니다. 표 쪽은 `ba` 로 에필로그에 갑니다. mname 도 같은 꼴이고, IDENTIFY 블록이 가운데에 있으며 sprintf 블록이 맨 끝입니다.
- **다음 후보(아직 계획·교차검토 전)**: d02 에서는 마지막 `if` 의 then 블록이 끝으로 옮겨졌습니다. 그러니 조건을 뒤집어 then 블록이 sprintf 쪽이 되게 하면(`if (reason > 20) { sprintf(...); return (buf); } return (table[reason]);`, mname 은 두 번째 조건을 `(msg & 0x98) != 0x80` 로), 옮겨진 결과가 원본 차례(표 → [IDENTIFY →] sprintf)가 될 수 있습니다. 이것은 덤프에서 본 한 꼴로부터의 추측입니다. 07 은 바꾸지 않았고, 단위 경로 한도는 셋(p06–p08)이 남았습니다.
- **기록** `09_validation/reconstruction/m4-sparc-spmd-982-20261206.json`(7f94fd78; d01·d02 ok, v01 control 참, supported 없음).

### 982.10 조건 뒤집기 묶음 v02(D308, 코딩 전 계획, 2026-12-06)
- **근거(사실)**: d02(return 꼴)의 `.jump` 에서 마지막 `if` 의 then 블록이 끝(새 꼬리표 앞)으로 옮겨졌습니다. rname 에서는 표 블록이, dname·mname 에서는 두 번째 then 블록(Not Present·IDENTIFY)이 그랬습니다(982.7). 원본 rname·mname 은 sprintf 블록이 맨 끝입니다. 비교 분기는 rname `bgu → +36`(sprintf 쪽, 0xf00b93b8)이고, mname 은 `bgu → +36`(IDENTIFY 시험, 0xf00b93fc)과 `bne,a → +64`(sprintf 쪽, 0xf00b9418)입니다(`scratch/p982/_dis.out` 292–331 줄; 982.11 에서 고침).
- **추측(시험할 것)**: 조건을 뒤집어 then 블록을 sprintf 쪽으로 두면, 같은 옮김이 일어나도 결과 차례가 원본(표 → [IDENTIFY →] sprintf)이 될 수 있습니다. 그리고 sprintf 쪽 버퍼 주소는 return 꼴처럼 하드 `%i0` 로 가는 한 블록 안의 값이 됩니다. 맞아도 글 후보일 뿐이고, 바이트가 원래 글을 정하지 않습니다.
- **변형**(p02 글 edeefb2a 바탕; 도구가 정해진 본문 바꿈으로 만든 `vtext` 와 바이트로 같아야 함). 바뀌는 곳은 rname 정의의 `{` 줄부터 `}` 줄까지와 mname 정의의 같은 구간 둘뿐입니다. 표 둘을 포함한 나머지는 바이트로 같습니다. 표지 `\t/* plan 982 vNN */` 은 rname 의 `{` 다음 줄에 둡니다.
  - v10 = p02 그대로(대조).
  - v11:
    - rname `if (reason > 20) { sprintf(scsi_name_buf, "<unkown reason 0x%x>", reason); return (scsi_name_buf); } return (scsi_reason_names[reason]);`
    - mname `if (msg <= 17) return (scsi_msg_names[msg]); else if ((msg & 0x98) != 0x80) { sprintf(scsi_name_buf, "<unknown msg 0x%x>", msg); return (scsi_name_buf); } return ("IDENTIFY");`
    - 들여쓰기는 p02 와 같은 탭 꼴입니다.
  - v12: v11 과 같되, 마지막 return 을 `} else\n\t\treturn (…);` 꼴로 둡니다(else 유무가 RTL 을 바꾸는지 가름; p03 에서 else 는 효과가 없었으므로 같은 코드일 수 있음).
  - v13: rname 은 p02 그대로(표지만), mname 은 첫 조건만 뒤집음: `if (msg > 17) { if ((msg & 0x98) == 0x80) return ("IDENTIFY"); sprintf(…); return (scsi_name_buf); } return (scsi_msg_names[msg]);`.
  - v14: rname 은 p02 그대로(표지만), mname 은 두 조건을 모두 뒤집음: `if (msg > 17) { if ((msg & 0x98) != 0x80) { sprintf(…); return (scsi_name_buf); } return ("IDENTIFY"); } return (scsi_msg_names[msg]);`.
- **run·경로**: run `m4p982-v02`(5 줄 `RUNIN stage/vNN`, 덤프 깃발 포함, d02 컴파일 줄 바탕). 스테이지 `08_build/runs/tools/m4p982-v02-stage` = `m4p982-p02-stage` 복사 + 변형 다섯(913 → 918 파일). 변형 글은 `scratch/p982/iter/v1N/scsi_subr.c`, 탐침 경로는 `src/m4probe982/v1N/scsi_subr.c` 입니다. 실행은 `scratch/p982/run982w.sh` 입니다. run982v.sh 에서 머리 주석 줄은 통째로 새로 쓰고(v10 대조 + v11–v14, 5 줄, D308), 나머지 `v01` 12 번은 `v02` 로 바꾸며 개수를 단정합니다(머리 줄에 셋이 있어 15 − 3; 첫 시도는 제 예상 14 가 틀려 쓰기 전에 멈췄음). 지문 기준은 m3p981 이고, LOCK·gnfsd 를 먼저 봅니다(gnfsd 는 스크립트 밖에서 `pgrep` 으로).
- **판정**: 982.7/982.8 과 같습니다. 대조는 묶음의 첫 변형(v10)의 객체가 p02 객체와 `obj_view` 코드·머리가 같은지로 봅니다(v01 묶음은 v00 그대로). 그 밖에 gates, 고정 자리 L1, `data_check_s`, `judge`, `word_diffs`, `bss_relocs`, 비교 두 번(`cmp-v02-1.json`·`-2.json` 같아야 함), 덤프 읽기(`.rtl`/`.jump` 차례, 노트 수)를 봅니다. 후보는 `supported` 와 `text_data_supported` 둘 다로 고릅니다. 바라는 블록 차례가 나와도 그것만으로는 모자랍니다. `>` 꼴의 비교·부호 없는 분기(`.rtl`)와 객체의 비교 낱말(원본 `80a2a014`)·분기 인코딩·annul 비트를 함께 봅니다(982.11 행 30·46–48).
- **도구**: `m4_sparc_spmd.py` 에 다음을 더합니다.
  - `BATCH['v02']`, 변형 본문 표 `VBODY`.
  - `vtext` 의 v1N 갈래(본문 구간을 찾을 때 `\nscsi_rname(reason)\n\tu_char reason;\n{\n` 뒤부터 첫 `\n}\n` 까지, mname 도 같은 꼴, 각 1 회 단정).
  - 대조 이름 일반화(`BATCH[r][0]`; `vtext` 는 대조 이름에 p02 글을 그대로 돌려줌), 묶음별 결정 칸(`v01` D307, `v02` D308)과 명령 파일 머리 글.
  - 변형 글 검사는 바이트로 합니다(`rb`; 줄끝 바꿈을 숨기지 않도록).
  - 묶음 기록 명령 `record2 OUT.json DUMPS CMP-1.json`.
  - v01 동작은 바꾸지 않습니다. 기존 v01 비교를 다시 돌려 `cmp-v01-1.json` 과 바이트 같음을 확인합니다. 예외는 도구 해시 칸(`tools` 의 `m4_sparc_spmd.py`)뿐이며, 그 값은 지금 파일의 해시와 같아야 합니다. 나머지 JSON 은 정확히 같아야 합니다.
  - 시험을 더합니다. 변형 글은 시험 안에서 줄 단위로 다시 세워 대조합니다. 음성 경우는 머리 중복·없음, 끝 없음, 표 바꿈, 틀린 표지입니다.
  - `record2` 는 기존 기록의 안전장치를 그대로 둡니다: 비교 둘이 서로 다른 경로이고, 비어 있지 않고, 바이트로 같아야 하며, run 이 v02 여야 합니다. 비교 둘과 덤프 읽기의 해시를 적습니다.
- **기록** `09_validation/reconstruction/m4-sparc-spmd-982-v02-20261206.json`.
- **다음**: 지지된 변형이 있으면 그 글을 단위 경로 p06 으로 되풀이합니다(한도 셋 중 하나). 하나도 없으면 멈추고 여쭙니다. 07 은 바꾸지 않습니다.

### 982.11 교차검토(codex, 982.10 코딩 전, 2026-12-06; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 26. 982.10 의 "갈래가 sprintf 쪽으로" 는 mname 첫 `bgu → +36` 에 틀림(+36 은 IDENTIFY 시험) | python: 0xf00b93d8+36 = 0xf00b93fc, +64 = 0xf00b9418, 0xf00b9394+36 = 0xf00b93b8; `_dis.out` 318 줄(`and %i0,152,%o0`)·325 줄·301 줄 | ✅채택: 제 오류, 982.10 고침 |
| 34·35. mname 첫 조건만 뒤집은 꼴, 둘 다 뒤집은 꼴을 더하면 바깥·안쪽 결정을 가름; 918 파일 | 판단형; 파일 수는 도구의 스테이지 단정(913 + 5)이 확인 | ✅채택: v13·v14 추가 |
| 32. v11/v12 는 else 표기만 다르고 같은 코드일 수 있음(p03 선례) | `scratch/p982/iter.tsv` 4 줄 "the same text as p02 (else has no effect)" | ✅채택: 문구에 적음(v12 는 남김) |
| 30·46–48. 뒤집기만으로 annul 비트는 예측 안 됨; `>` 꼴 비교는 컴파일 전 확인 불가; d01·d02 객체 모두 `80a2a014` | 판단형 + `_dis.out` 294 줄(`80a2a014`)·320 줄(`32800005` bne,a) | ✅채택: 판정에 비교 낱말·분기·annul 확인을 더함 |
| 38. 텍스트 모드 읽기는 줄끝 차이를 숨김 | 판단형(파이썬 기본 `newline=None` 동작) | ✅채택: 변형 글 검사를 바이트로 |
| 39·41. 대조 `v00`·결정 `D307`·명령 머리 글이 고정되어 있음 | `grep -n "D307\|v00" m4_sparc_spmd.py`: 264·363·449·503 줄 | ✅채택: 묶음별로 |
| 40. v01 회귀는 도구 해시 칸만 예외, 나머지는 정확히 같게 | 판단형 | ✅채택 |
| 42. `record2` 는 비교 둘 안전장치 유지 | `m4_sparc_spmd.py` 532–541 줄(현 `cmd_record`) | ✅채택 |
| 43. run982v.sh 의 `v01` 15 번, 머리 주석은 치환하면 틀림 | `grep -o v01 … \| wc -l` = 15, 2 줄 "variants v01-v03" | ✅채택: 머리 줄(셋 포함)은 새로 쓰고 12 번 치환 |
| 11. LOCK 은 스크립트가 보나 gnfsd 는 스크립트에 없음 | 이 세션 앞 명령의 `pgrep -a gnfsd` 출력(62799)과 LOCK `ls` 출력 | ⚖️부분: 스크립트 밖에서 확인했음, 문구에 적음 |
| 9. 입력 manifest 919 줄(run.cmd·run.sh 포함), out 66 파일(run.json 포함) | `run-v01.out` 2·6 줄은 도구 출력의 "917 input files"·"65 files" | ⚖️부분: 982.9 의 수는 도구 출력 그대로이며 뜻(스테이지 파일·게시 manifest)은 맞음 |
| 36·37. 본문 끝 규칙은 이 고정 글에만 맞음(296·336 줄), 일반 C 해석기 아님 | p02 글 열람(296·336 줄 `}`) | ✅사실 |
| 21·22·20·17. d02 mname 은 두 번째 if(IDENTIFY)가 옮겨짐, v01 rname `call 41` 이 꼬리표 27 앞 | 이 세션 `order()` 출력(d02 mname `.jump`: `jump 33 -> 41`, `call 55`, `code_label 41`; v01 rname) | ✅사실 |
| 3–8·10·12–16·19·24·25·27·49. 해시·시험·재현·비교·노트 수·원본 낱말 | 이 세션 각 명령 출력(sha256sum, 시험 11 OK, cmp SAME, 노트 셈, `_dis.out`) | ✅사실(재현 자체는 codex 실행만 ⚖️) |
| 1·23·28·29·31·33·44·45·50. 추측 지위, v11 은 두 번째만 뒤집음, FP 매개변수, 미실행 | 판단형 / `m4_sparc_spmd.py` 253–254 줄 | ✅사실 |
| 5·18. 이력 확인 불가, 가설 반증 | — | ⏭️(행동 무관) |

### 982.12 v02 묶음 결과(2026-12-06): rname 은 텍스트가 맞고, mname 은 코드는 맞으나 글 차례가 다름
- **도구** `m4_sparc_spmd.py` 642 줄(6cfe3fdc; v01 판 `scratch/p982/m4_sparc_spmd.v01.py`), 시험 200 줄(47165653) 12 OK(`scratch/p982/test_spmd3.out`). v01 비교를 지금 도구로 다시 돌렸습니다(`scratch/p982/cmp-v01-regress.json`). `tools` 의 `m4_sparc_spmd.py` 해시(19bb9a67 → 6cfe3fdc, 지금 파일과 같음)만 다르고 나머지 JSON 은 같습니다. 제 실수: run982w.sh 를 만들 때 남는 `v01` 수를 14 로 예상했으나 실제 12 였습니다(머리 줄에 셋). 단정이 쓰기 전에 멈췄습니다.
- **run** `m4p982-v02`: 918 입력 파일, 명령 5, 상태 모두 0, 게시 81 파일, 지문 m3p981 과 같고 앞뒤 같음(`scratch/p982/run-v02.out`). 변형 글 v10 edeefb2a(= p02), v11 1cb77c6d, v12 d1e786cf, v13 832f58d5, v14 5084e2c7.
- **비교** 두 번(`cmp-v02-1.json`·`-2.json` 바이트 같음): global·control·run 모두 참, supported·text_data_supported 없음. 판정은 모두 not supported, stderr 0 B, `bss_relocs` 8 입니다.
  - v10 = p02 와 같음(rname 31 B·mname 22 B).
  - **v11**: 고정 자리 L1 의 텍스트 바이트 차이 0(rname·mname 모두 재배치 밖 낱말·레지스터 칸 차이 없음). 다만 mname 참조 2 개(+60 IDENTIFY 하위부, +80 형식 글 하위부)가 다르고 자료 검사가 실패합니다. 자료 차이는 글 둘의 차례뿐입니다. 원본은 +1184 `IDENTIFY`, +1200 `<unknown msg 0x%x>` 이고, 원본의 [1184,1200)·[1200,1224) 를 맞바꾸면 v11 의 재배치 밖 자료와 같습니다(python). 그래서 자료를 참조하는 함수 다섯이 L1 에서 DIFF 가 됩니다.
  - v12 객체 코드 = v11(`obj_view` 같음; else 표기는 효과 없음).
  - v13: 자료 ok, rname 31 B(p02 꼴)·mname 51 B.
  - v14: 자료 실패, mname 49 B.
- **덤프**(`scratch/p982/dumps-v02.out`): v11 의 `.jump` 에서 rname·mname 의 sprintf then 블록이 끝으로 옮겨졌습니다(rname `code_label 36` 뒤 `call_insn 28`, mname `code_label 57` 뒤 `call_insn 48`). 982.10 의 추측대로입니다.
- **판단**: rname 은 v11 꼴(조건 뒤집기)로 텍스트가 원본과 같습니다. mname 은 v11 꼴로 코드가 같지만, 원본 자료에서는 `"IDENTIFY"` 가 형식 글보다 앞 주소입니다(원래 소스 철자나 차례를 바이트가 정하지는 않음). 원본의 블록 차례(표 → IDENTIFY → sprintf)와 자료의 글 차례(IDENTIFY 먼저)가 함께 맞는 mname 꼴이 남은 과제입니다. 이것도 글 후보일 뿐입니다.
- **기록** `09_validation/reconstruction/m4-sparc-spmd-982-v02-20261206.json`(d1eaba88). 07 불변이고, 단위 경로 한도 셋은 그대로입니다.

### 982.13 mname 글 차례 묶음 v03(D309, 코딩 전 계획, 2026-12-06)
- **근거(사실)**:
  - v11 은 텍스트가 원본과 같고, 자료만 mname 의 글 둘 차례가 반대입니다(982.12).
  - 글은 `-fwritable-strings` 로 `__data` 에 들어갑니다. 함수 본문의 글은 이 run 들에서 소스 차례대로 놓였습니다(dname `Not Present` +200 → `<unknown device…>` +216; mname 은 p02·v13 이 `IDENTIFY` 먼저, v11·v14 가 형식 글 먼저). 표 초기화 글은 표마다 거꾸로 놓이고, `COMMAND COMPLETE` 는 `LINKED COMMAND COMPLETE` 의 꼬리를 함께 씁니다(872 + 7 = 879). 그러니 "소스 차례" 는 함수 본문 글에만 해당합니다(982.14). 새 goto·삼항 철자가 같은 규칙을 따를지는 컴파일해야 압니다.
  - 원본 mname 의 블록 차례는 표 → IDENTIFY(`ba` 로 에필로그) → sprintf(끝, 에필로그로 흘러감)이고, 분기는 `bne,a → +64` 입니다(`_dis.out` 309–331 줄).
- **추측(시험할 것)**: 소스에서 `"IDENTIFY"` 가 형식 글보다 먼저 나오면서, `.jump` 뒤 블록 차례와 레지스터가 v11 과 같은 mname 꼴이 있을 수 있습니다. 맞아도 글 후보일 뿐입니다.
- **변형**(p02 글 바탕; `vtext` 와 바이트로 같아야 함). 대조 v20 을 뺀 변형에서 rname 본문은 v11 의 `RB_INV` 이고, 표지는 rname 의 `{` 다음 줄입니다(v20 은 p02 그대로, 표지 없음).
  - v20 = p02 그대로(대조).
  - v21(goto): `if (msg <= 17) return (scsi_msg_names[msg]); if ((msg & 0x98) != 0x80) goto unknown; return ("IDENTIFY");` 다음 줄에 꼬리표 `unknown:`(0 열), 이어서 `sprintf(scsi_name_buf, "<unknown msg 0x%x>", msg); return (scsi_name_buf);`.
  - v22(삼항, 두 번째 결정만): `if (msg <= 17) return (scsi_msg_names[msg]); return ((msg & 0x98) == 0x80 ? "IDENTIFY" : (sprintf(scsi_name_buf, "<unknown msg 0x%x>", msg), scsi_name_buf));`.
  - v23(삼항, 전부): `return (msg <= 17 ? scsi_msg_names[msg] : (msg & 0x98) == 0x80 ? "IDENTIFY" : (sprintf(scsi_name_buf, "<unknown msg 0x%x>", msg), scsi_name_buf));`.
  - 들여쓰기는 탭이고, 긴 줄은 이어지는 줄을 탭 + 공백 넷으로 둡니다. 정확한 글은 도구의 `VBODY` 와 시험이 정합니다.
- **run·경로**:
  - run `m4p982-v03`: 4 줄 `RUNIN stage/vNN`, 덤프 깃발 포함, d02 컴파일 줄 바탕.
  - 스테이지 `08_build/runs/tools/m4p982-v03-stage` = `m4p982-p02-stage` 복사 + 변형 넷(913 → 917 파일).
  - 변형 글은 `scratch/p982/iter/v2N/scsi_subr.c`, 탐침 경로는 `src/m4probe982/v2N/scsi_subr.c` 입니다.
  - 실행은 `scratch/p982/run982x.sh` 입니다. run982w.sh 에서 머리 주석 줄(`v02` 둘)은 새로 쓰고, 나머지 `v02` 12 번(python 셈: 전체 14 − 머리 2)은 `v03` 으로 바꾸며 개수를 단정합니다. LOCK·gnfsd 를 먼저 봅니다.
- **판정**: 982.10/982.11 과 같습니다.
  - gates, 고정 자리 L1, `data_check_s`, `judge`, `word_diffs`, `bss_relocs`, 대조 v20 의 p02 같음.
  - 비교 두 번(`cmp-v03-1.json`·`-2.json` 같아야 함), 덤프 읽기.
  - 후보는 `supported` 이거나 `text_data_supported`(bss 만 미검증)인 변형입니다.
  - 자료 쪽은 글 차례(`IDENTIFY` 먼저)를 따로 적습니다.
- **도구**: `m4_sparc_spmd.py` 에 다음을 더합니다.
  - `BATCH['v03']`, `DEC['v03'] = 'D309'`, `CONTROL` 에 v20, `VBODY` 의 v21–v23.
  - 그 밖의 함수는 바꾸지 않습니다.
  - v01·v02 비교를 다시 돌려, `tools` 의 `m4_sparc_spmd.py` 값 하나만 다르고 그 값이 지금 파일 해시와 같음을 확인합니다.
  - 시험을 더합니다. 변형 본문은 줄 단위로 다시 세웁니다(탭, 이어지는 줄 들여쓰기, 표지 자리, 0 열 `unknown:` 포함). v20 이 p02 와 바이트로 같은지, 묶음 차례 v20–v23·D309, `RUNIN`/`EXPECT` 네 쌍도 시험합니다.
- **기록** `09_validation/reconstruction/m4-sparc-spmd-982-v03-20261206.json`(`record2 v03`).
- **다음**: 지지된 변형이 있으면 그 글(rname v11 + mname 변형)을 단위 경로 p06 으로 되풀이합니다. 하나도 없으면 멈추고 여쭙니다. 07 은 바꾸지 않습니다.

### 982.14 교차검토(codex, 982.12·982.13 코딩 전, 2026-12-06; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1·26. "글은 소스 차례대로" 는 틀림(표 초기화 글은 거꾸로) | python: p02 객체 `__data` 에서 소스 글 59 개 자리(`Communications` +48 … `Direct Access` +98, 표마다 거꾸로; 본문 글은 차례대로) | ✅채택: 제 오류, 982.13 고침 |
| 28. "원래 글에서 IDENTIFY 가 먼저 펼쳐져야" 는 과함(바이트는 자료 주소만 정함) | 판단형(위 python 출력: 자리만 보임) | ✅채택: 982.12 고침 |
| 35. "모든 변형 rname = RB_INV" 는 대조 v20 과 모순 | 982.13 글 열람 | ✅채택: v20 제외를 적음 |
| 14. v11 mname 참조 차이 +60·+80 | python: `O.mod.compare` 의 `ref_diff_offsets` [1312, 1292] − 1232 = [80, 60] | ✅사실: 982.12 에 적음 |
| 15·16. 자료 차이는 [1184,1200)·[1200,1224) 맞바꿈뿐 | python: 원본을 맞바꾼 바이트와 v11 자료가 재배치 밖에서 같음(True, 1245/1248) | ✅사실 |
| 13·23. "차이 0" 은 고정 자리 L1·재배치 밖 기준; ".jump 에서 옮겨짐" 은 스냅숏 차이일 뿐 | 판단형 + `m4_sparc_spmd.py` `word_diffs` 정의 | ✅채택: 문구 좁힘 |
| 29–32. v21 은 그럴듯하나 미검증(p02 도 `.rtl` 에선 IDENTIFY 먼저였음); 삼항은 합류 의사 → `%i0` 복사(p05 의 `%o0` 상위부 선례) 위험 | 이 세션 d02 mname `order()` 출력(`.rtl` IDENTIFY 먼저, `.jump` 옮김), d01 mname `.greg`(79/80 in 8) | ✅채택: 위험으로 판정에서 볼 것 |
| 33. p02 + `return (sprintf(...), buf);` 진단 변형 | 판단형: IDENTIFY 블록 옮김(p02 꼴)을 그대로 두므로 이 묶음의 질문(IDENTIFY 먼저 + 원본 차례)에 답하지 않음 | ⏭️미채택 |
| 36·37. run982w.sh `v02` 14(머리 2) → 12 치환, 스테이지 917 | 이 세션 `grep -o v02 … \| wc -l` = 14, 머리 줄 2 | ✅사실 |
| 39·40·41. 회귀는 도구 해시 하나만 예외; 시험에 줄 단위·v20·D309·RUNIN 쌍 | 판단형 | ✅채택 |
| 42. 후보는 둘 중 하나면 됨 | `m4_sparc_spm.py` `judge`(text_data_supported 와 supported 따로) | ✅채택: 문구 고침 |
| 3–12·17–22·24·25·27·43. 해시·시험·비교·수·차례·원본 | 이 세션 각 명령 출력(sha256sum, 12 OK, cmp SAME, 요약 출력, `order()` 출력, `_dis.out`) | ✅사실 |
| 6·38·44·45. 이력·gnfsd·07 불변은 codex 가 확인 못 함, v03 미실행 | 이 세션 `pgrep`·`ls LOCK` 출력 | ⏭️(행동 무관) |

### 982.15 v03 묶음 결과(2026-12-06): 지지 없음, 안쪽 삼항은 거짓 갈래를 먼저 펼침
- **도구** `m4_sparc_spmd.py` 650 줄(3dde5f78; v02 판 `scratch/p982/m4_sparc_spmd.v02.py`), 시험 226 줄(2c3e1e6a) 13 OK(`scratch/p982/test_spmd4.out`). v01·v02 비교를 다시 돌렸습니다(`cmp-v0N-regress3.json`). `tools` 의 `m4_sparc_spmd.py` 값 하나만 다르고, 그 값은 지금 파일 해시와 같습니다.
- **run** `m4p982-v03`: 917 입력 파일, 명령 4, 상태 모두 0, 게시 65 파일, 지문 앞뒤 같음(`scratch/p982/run-v03.out`). 변형 글 v20 edeefb2a(= p02), v21 145e80ae, v22 bb22e5f2, v23 26ecc4d6.
- **비교** 두 번(`cmp-v03-1.json`·`-2.json` 바이트 같음): global·control·run 참, supported·text_data_supported 없음.
  - v20 = p02 와 소스 바이트·코드 보기가 같음(객체 파일 전체는 소스 경로 때문에 다름).
  - **v21(goto)**: 자료 ok, rname MATCH_UNVERIFIED(v11 꼴 rname 이 자료까지 맞을 때의 판정), mname 22 B·참조 6 = p02 와 같은 차이. `.rtl` 에서는 IDENTIFY 블록(꼬리표 35)이 sprintf 블록(꼬리표 42) 앞이었으나, `.jump` 스냅숏에서 IDENTIFY 가 sprintf 뒤로 갔습니다.
  - **v22(삼항, 두 번째 결정)**: 관문 실패(텍스트 1,436 B; mname 100 B, +8). mname 의 다른 바이트는 37 B 이지만, L1 창이 원본 함수 끝을 넘으므로 같은 경계의 비교가 아닙니다. +8 은 합류 의사 r76(`%l0`)에서 `%i0` 로 가는 `mov %l0,%i0` 두 개입니다(+76·+88; `.rtl` insn 54, `.greg` "76 in 16"; 이 세션 디스어셈블). 자료에서 형식 글 +1184, `IDENTIFY` +1208 입니다(v11 과 같은 차례).
  - **v23(삼항, 전부)**: mname 다른 바이트 25 B(함수 92 B, 텍스트 1,428 B), 자료 실패(같은 글 차례). 합류 의사 r70 은 `%l0` 이지만 복사 없이 `restore %g0,%l0,%o0` 로 끝납니다(이 세션 디스어셈블).
- **덤프**(`scratch/p982/dumps-v03.out`): v22·v23 의 안쪽 삼항에서는 조건 분기(`jump_insn 31 -> 49`, `28 -> 46`, 같음이면 건넘)의 떨어지는 갈래가 sprintf 를 부르고(주소·인수 준비 뒤), 꼬리표 49·46 뒤에 `"IDENTIFY"` 쪽이 옵니다. 곧 이 안쪽 삼항은 거짓 갈래를 먼저 펼쳤고, 그 글이 먼저 놓였습니다. 그러나 v23 의 바깥 삼항(`msg <= 17 ? 표 : …`)은 참 갈래(표)가 먼저입니다(`jump_insn 13 -> 24` 뒤에 표). 그러니 "삼항은 거짓 갈래를 먼저" 는 일반 규칙이 아닙니다(982.17). `.jump` 에서 두 꼴 모두 안쪽 두 갈래의 차례는 그대로입니다.
- **판단**: IDENTIFY 를 소스 앞에 두는 꼴 가운데 return/goto 꼴(p02, v21)은 `.jump` 에서 IDENTIFY 블록이 끝으로 갔습니다. 안쪽 삼항 꼴은 거짓 갈래를 먼저 펼쳐 글 차례와 블록 차례가 거꾸로 됐습니다. 이 결과로부터의 추측입니다: 안쪽 갈래를 바꾼 삼항(`(msg & 0x98) != 0x80 ? (sprintf(…), scsi_name_buf) : "IDENTIFY"`)이면 거짓 갈래인 `"IDENTIFY"` 가 먼저 펼쳐집니다. 그러면 글 차례와 블록 차례(IDENTIFY → sprintf)가 원본과 같아질 수 있습니다. 다만 값이 합류 의사를 거쳐 `%i0` 로 가는 위험(v22 의 +8 B; v23 은 복사 없이 92 B)은 남습니다. 이것은 시험 전 추측입니다.
- **기록** `09_validation/reconstruction/m4-sparc-spmd-982-v03-20261206.json`(83c7c68f). 07 불변이고, 단위 경로 한도 셋은 그대로입니다.

### 982.16 갈래 바꾼 삼항 묶음 v04(D310, 코딩 전 계획, 2026-12-06)
- **근거(사실, 982.15)**:
  - v22·v23 의 안쪽 삼항 `.rtl` 에서는 조건 분기의 떨어지는 갈래가 거짓 갈래(sprintf)이고, 참 갈래(`"IDENTIFY"`)는 꼬리표 뒤에 옵니다. v23 의 바깥 삼항은 참 갈래(표)가 먼저입니다.
  - 자료의 글 차례도 그 펼친 차례(형식 글 먼저)입니다.
  - `.jump` 는 두 갈래의 차례를 바꾸지 않았습니다.
  - 원본은 자료에서 `IDENTIFY` 가 먼저이고, 블록 차례는 표 → IDENTIFY → sprintf, 분기는 `bne,a → +64` 입니다.
- **추측(시험할 것)**: 갈래를 바꾸면 거짓 갈래인 `"IDENTIFY"` 가 먼저 펼쳐집니다. 그러면 글 차례와 블록 차례가 원본과 같아질 수 있습니다. 위험: v22 처럼 합류 의사·`%i0` 복사 때문에 텍스트 크기나 레지스터가 다를 수 있습니다(v22 는 +8 B).
- **변형**(p02 글 바탕; `vtext` 와 바이트로 같아야 함). 대조 v30 을 뺀 변형에서 rname 본문은 v11 의 `RB_INV` 이고, 표지는 rname 의 `{` 다음 줄입니다. v30 = p02 그대로입니다.
  - v31(두 번째 결정만): `if (msg <= 17) return (scsi_msg_names[msg]); return ((msg & 0x98) != 0x80 ? (sprintf(scsi_name_buf, "<unknown msg 0x%x>", msg), scsi_name_buf) : "IDENTIFY");`
  - v32(전부, 안쪽만 바꿈): `return (msg <= 17 ? scsi_msg_names[msg] : ((msg & 0x98) != 0x80 ? (sprintf(scsi_name_buf, "<unknown msg 0x%x>", msg), scsi_name_buf) : "IDENTIFY"));`
    - 바깥은 v23 과 같은 철자(표가 먼저 펼쳐진 꼴)로 두고 안쪽만 바꿉니다. v23 대비 한 가지만 다릅니다(982.17; 처음 계획의 바깥까지 바꾼 꼴은 두 결정을 함께 바꿔 버림).
  - 줄 나눔은 탭 + 공백 넷 이음입니다. 정확한 글은 도구의 `VBODY` 와 시험이 정합니다.
- **run·경로**: run `m4p982-v04`(3 줄), 스테이지 `m4p982-v04-stage` = p02 스테이지 + 변형 셋(913 → 916), 변형 글 `scratch/p982/iter/v3N/`, 탐침 경로 `src/m4probe982/v3N/`.
  - 실행은 `scratch/p982/run982y.sh` 입니다. run982x.sh 에서 머리 줄은 새로 쓰고, 나머지 `v03` 12 번(python 셈: 전체 14 − 머리 2)은 `v04` 로 바꾸며 개수를 단정합니다.
  - LOCK·gnfsd 를 먼저 봅니다.
- **판정·도구·기록**: 982.13/982.14 와 같습니다.
  - 도구에는 `BATCH['v04']`, `DEC['v04'] = 'D310'`, `CONTROL` 의 v30, `VBODY` 의 v31·v32 만 더합니다.
  - v01–v03 비교를 다시 돌려, `tools` 의 도구 해시 하나만 다름을 확인합니다.
  - 시험은 줄 단위로 다시 세운 글, v30 바이트, 묶음·결정, 온전한 `RUNIN` 줄(d02 줄에서 다시 세움)과 `EXPECT` 쌍을 봅니다.
  - 기록은 `09_validation/reconstruction/m4-sparc-spmd-982-v04-20261206.json` 입니다.
  - 덤프에서는 `.rtl` 의 갈래 펼친 차례, 합류 의사와 `%i0` 복사, `.jump` 차례를 함께 적습니다.
- **다음**: 지지된 변형이 있으면 단위 경로 p06 으로 되풀이합니다. 없으면 멈추고 여쭙니다. 07 은 바꾸지 않습니다.

### 982.17 교차검토(codex, 982.15·982.16 코딩 전, 2026-12-06; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 5. "삼항은 거짓 갈래를 먼저" 는 일반 규칙 아님: v23 바깥은 참 갈래(표)가 먼저 | 이 세션 v23 `.rtl` `order()` 출력(`jump_insn 13 -> 24`, `jump_insn 22 -> 50`, `code_label 24`) | ✅채택: 제 오류, 982.15·982.16 을 안쪽 삼항으로 좁힘 |
| 21·22·23. v32(바깥까지 바꿈)는 두 결정을 함께 바꿈; v23 바깥은 이미 표가 먼저이므로 바깥은 두고 안쪽만 바꿀 것 | 위 v23 출력 + 982.16 글 | ✅채택: v32 를 안쪽만 바꾼 꼴로 |
| 14–17. v22 +8 B 는 mname 안, 합류 의사 r76 → `%l0`, `mov %l0,%i0` 두 개(+76·+88) | 이 세션 v11·v22 mname 디스어셈블(`mov %l0,%i0` 두 곳, 100 B) | ✅사실: 982.15 에 적음 |
| 18. v23 은 합류 의사 `%l0` 이어도 92 B, `restore %g0,%l0,%o0` | 이 세션 v23 디스어셈블(텍스트 1428, 꼬리 `restore %g0,%l0,%o0`) | ✅사실: 982.15 에 적음 |
| 19. 갈래를 바꿔도 복사가 없어진다고 예측할 수 없음 | 판단형 | ✅채택(위험으로 둠) |
| 26·27. 37 B·25 B 는 다른 바이트 수, v22 는 창이 원본 경계를 넘음 | v22 텍스트 1436(이 세션 출력), `word_diffs` None | ✅채택: 문구 고침 |
| 4. "바로 뒤에 호출" 은 부정확(인수 준비가 사이에 있음) | 판단형(v22 `.rtl` 은 codex 인용; 도구 출력은 호출만 보임) | ⚖️부분: 문구를 "떨어지는 갈래가 sprintf 를 부름" 으로 |
| 32. v20 은 객체 파일 전체로는 p02 와 다름(코드 보기는 같음) | 도구의 `control_ok`(= `obj_view` + 머리) 정의 | ✅채택: 문구 고침 |
| 12. v11 도 같은 글 차례이므로 자리만으로 삼항 특유 진단은 안 됨 | 이 세션 v11 자료 출력(+1184 형식 글) | ✅채택: "(v11 과 같은 차례)" 적음 |
| 7. v21 `.jump` 의 꼬리표 42 는 이름만 남고 가리키는 갈래가 바뀜 | 판단형 | ⏭️(행동 무관, 차례는 명령으로 읽음) |
| 36·37·39·40. 치환 12, 스테이지 916, 회귀는 한 칸만, 시험은 온전한 RUNIN 줄 | 이 세션 `grep -o v03` 14·머리 2 | ✅채택 |
| 1–3·6·8–11·13·24·25·28–31·33–35·41. 차례·자리·해시·시험·비교·기록 | 이 세션 각 명령 출력 | ✅사실(codex 재현은 ⚖️) |
| 42. 07 불변 이력 확인 불가 | — | ⏭️ |

### 982.18 v04 묶음 결과(2026-12-06): 갈래를 바꿔도 같은 코드, 삼항 길은 막힘
- **도구** `m4_sparc_spmd.py` 656 줄(4dfe9daf; v03 판 `scratch/p982/m4_sparc_spmd.v03.py`), 시험 250 줄(2e8b82ca) 14 OK(`scratch/p982/test_spmd5.out`). v01–v03 비교를 다시 돌렸습니다(`cmp-v0N-regress4.json`). `tools` 의 `m4_sparc_spmd.py` 값 하나만 다르고, 그 값은 지금 파일 해시와 같습니다.
- **run** `m4p982-v04`: 916 입력 파일, 명령 3, 상태 모두 0, 게시 49 파일, 지문 앞뒤 같음(`scratch/p982/run-v04.out`). 변형 글 v30 edeefb2a(= p02), v31 070adc8f, v32 69d79e0d.
- **비교** 두 번(`cmp-v04-1.json`·`-2.json` 바이트 같음): global·control·run 참, supported·text_data_supported 없음.
  - v31: 관문 실패. 객체 코드 보기가 v22 와 같습니다(`obj_view`, python).
  - v32: not supported, mname 다른 바이트 25 B, 자료 실패. 객체 코드 보기가 v23 과 같습니다.
- **덤프**(`scratch/p982/dumps-v04.out`): v31·v32 의 `.rtl` 은 v22·v23 과 같은 차례이고, 안쪽 분기 조건이 `eq` 입니다. 소스에서 `!=` 와 갈래 차례를 바꿔도 같은 RTL 이 나왔고, sprintf 갈래가 떨어지는 쪽, `"IDENTIFY"` 가 꼬리표 쪽입니다.
- **판단**: 이 컴파일에서 안쪽 삼항은 소스의 조건 꼴·갈래 차례와 상관없이 sprintf 갈래를 먼저 펼쳤습니다. 그래서 삼항으로 `"IDENTIFY"` 를 먼저 놓는 길은 v22·v23·v31·v32 의 꼴에서는 막혔습니다. 982.15 의 "거짓 갈래를 먼저" 도 v31 로 보면 정확한 설명이 아닙니다.
- **지금까지의 상태**: rname 은 v11 꼴(조건 뒤집기)로 맞고, 자료가 맞을 때 MATCH_UNVERIFIED 입니다(v21). mname 은 아직 열린 문제입니다. 가장 가까운 꼴은 둘입니다.
  - v11 꼴: 코드는 같고, 자료의 글 둘 차례만 반대입니다.
  - p05 꼴: 자료 ok, 5 B 다름.
  - 07 은 바꾸지 않았고, 단위 경로 한도 셋은 그대로입니다.
- **기록** `09_validation/reconstruction/m4-sparc-spmd-982-v04-20261206.json`(4568f0f5).

### 982.19 멈춤(D311, 2026-12-06)
- 사용자 결정 D311 로 S 탐침을 멈춥니다. 07 은 바뀌지 않았고, M4 장부는 434 그대로입니다. 단위 경로 되풀이는 p01–p05 다섯이고, 한도 셋은 쓰지 않았습니다.
- 남는 사실:
  - 13 함수 중 11 이 맞고(p02/p05 기준), 자료 1,245 B·재배치 53·글 59 가 맞습니다.
  - rname 은 조건 뒤집기 꼴(`m4_sparc_spmd.py` 의 `RB_INV`)로 텍스트가 맞습니다. 자료까지 맞은 run 에서 판정은 MATCH_UNVERIFIED 입니다(v21, bss 미검증).
  - mname 은 열린 문제입니다. v11 꼴은 코드가 같고 자료의 `IDENTIFY`/형식 글 차례만 반대이며, p05 꼴은 자료 ok 에 5 B 가 다릅니다.
  - 반증되었거나 효과가 없었던 꼴: 블록 노트(v01·v02), goto(v21), 삼항(v22·v23, 갈래를 바꾼 v31·v32 는 같은 코드).
- 기록: `09_validation/reconstruction/m4-sparc-spmd-982-20261206.json`, `-v02-`, `-v03-`, `-v04-20261206.json`. 되풀이 기록(`m4-sparc-spm-982-…`)과 verify982 는 지지 꼴이 없어 만들지 않았습니다.
- 커밋 안 함(§978–§981 과 함께 나중).
