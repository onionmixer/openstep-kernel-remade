# 커널 소스 복원 작업계획 — 보관 §991–1000

`02_plan/RECONSTRUCTION_PLAN.md` 의 §991–1000(SPARC M4 가운데 구간 M4-c 의 이어짐: le 조각의 탐침과 L2 꼴 `lebuffer.c`·`ledma.c` 반영(§991·§992, D326·D327), kdp 조각의 탐침과 고지를 붙인 `kdp_machdep.c` 반영(§993·§994, D329·D330), sparc-354 조각의 탐침과 C2 꼴 `consconf.c`·`dma.c` 반영(§995·§996, D332·D333), 남은 M4 다시 셈(§997, D335), 마우스 조각이 ObjC `SUNMouse.m` 의 끝부분임을 찾아 바꿈(§998, D336·D337), peek/poke 조각의 탐침과 F4 꼴 `peekpoke.c`·`memlist.c`·`devpath.c`·`obio.c` 반영(§999·§1000, D337·D338))를 절 번호·내용 그대로 옮긴 보관본입니다(2026-12-08, D026 방식, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 본문은 `---` 아래부터입니다.

---

## 991. M4-SPARC-61 — D326: le 조각(sparc-396 다섯 함수)의 바이트 탐침, 한 파일·두 파일·세 파일 꼴(코딩 전 계획, 2026-12-07; 07 불변, 실기는 컴파일만; §986·§988 꼴)

### 991.1 사실(python; `scratch/p991/facts991.py` → `_facts.out`, 셈 `scratch/p991/calc991.py` → `_calc.out`)
- **텍스트** [0xf00c2e6c, 0xf00c2f04) 152 B, 외부 함수 다섯(모두 `O.single` 로 한 주소; 해독은 `_facts.out`):
  - `_lebufidentify` 36 B: `strcmp(name, "lebuffer")` 를 부르고 그 결과가 0 인지(`cmp %g0,%o0; subx %g0,-1,%i0`)를 돌려줍니다.
  - `_lebufattach` 28 B: `_report_dev(devi)`·`_attach_devs(devi)` 를 부르고, 돌려줄 값을 두지 않습니다(`restore` 만).
  - `_ledmaidentify` 36 B: "ledma" 와 같은 꼴입니다.
  - `_ledmaattach` 28 B: 같은 두 부름 뒤 1 을 돌려줍니다(`restore %g0,1,%o0`).
  - `_debugger_le_init` 24 B: `_ResetDebug` 에 1 을 씁니다(`%g3`·`%g2` 사용).
- **이웃**:
  - 앞은 받아들인 `_ev_try_lock`(§961, 0xf00c2e50, 28 B)입니다.
  - 뒤 [0xf00c2f04, 0xf00c3118) 는 이름 없는 `window-after-sparc-396` 두 항목(520 B 숫자 읽기 함수·12 B `return 1`)입니다. 각각 M6 `_probeNativeDevices`(+1112·+1312)에서만 불리므로 그 파일의 static 함수로 보고 **이번 탐침에서 뺍니다**.
  - 부름: 다섯 가운데 직접 불리는 것은 `_debugger_le_init`(`_kdp_intr_enbl+12`) 하나입니다. identify/attach 넷은 자료의 포인터 낱말로만 가리켜집니다.
- **자료** [0xf01213c0, 0xf0121450) 144 B(SCCS 구간 12 `fbutil.c` 안; 그 앞 0xf01213b8 까지는 SUNMouse 글, 0xf0121450 은 `_static_KERNBOOTSTRUCT`):
  - `_lebuf_ops` 0xf01213c0 = 14 낱말(1, `_lebufidentify`, `_lebufattach`, 0 × 11), 이어 +56 에 "lebuffer\0"(끝 0xf0121401), 0 일곱.
  - `_ledma_ops` 0xf0121408 = 14 낱말(1, `_ledmaidentify`, `_ledmaattach`, 0 × 11), +56 에 "ledma\0"(끝 0xf0121446), 0 둘.
  - `_ResetDebug` 0xf0121448 = 1(외부 자료 기호), 그 뒤 0 넷.
  - 0 이 아닌 낱말은 열하나뿐이고, 포인터 낱말은 텍스트를 가리키는 넷(0xf01213c4·c8, 0xf012140c·10)입니다.
  - 표가 §986 `struct fbdriver`(13 낱말, 글이 +52)와 달리 14 낱말(글이 +56)입니다.
- **한 객체 단서**(python): 한 객체 안이라면 `_ledma_ops`(4 B 맞춤)는 0xf0121404 에 와야 하는데, 원본은 0xf0121408 입니다. §986 에서 한 파일 꼴 F1 이 4 B 어긋난 것과 같은 꼴의 단서입니다. 다만 증거는 아니므로 탐침으로 봅니다.
- **`_ResetDebug` 의 자리**: 0xf0121448 은 "ledma\0" 뒤 4 B 맞춤 자리이면서 8 B 맞춤 자리이기도 합니다. 그래서 ledma 와 같은 객체(두 파일 꼴)인지, 따로 시작하는 객체(세 파일 꼴)인지를 바이트 배치만으로는 가를 수 없습니다. 원본에서 `_ResetDebug` 를 참조하는 곳은 `_debugger_le_init` 뿐입니다(§990 자료 셈 0·0).
- **바탕**: `m3p989-stage`(917, manifest 3be92596; §989 기록 5813c8f5 의 입력), 지문 `08_build/artifacts/m3p989/tools-post.txt`.
- **셈**(python; `_calc.out`):
  - 단위 텍스트는 lebuf 64 B, ledma 64 B, ledbg 24 B(ledma + ledbg 88 B)입니다.
  - 단위 자료(시작·내용·구간): lebuf 0xf01213c0·65·72, ledma(두 파일 꼴) 0xf0121408·68·72, ledma(세 파일 꼴) 0xf0121408·62·64, ledbg 0xf0121448·4·8, 한 파일 0xf01213c0·140·144.
- **앞 검증기 기준점**(D246): verify990 본문 26 / 26(`scratch/p990/_verify990.out`).

### 991.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_lem.py`; §988 `m4_sparc_sgm.py` 를 바탕으로 단위 여럿과 꼴을 두고, 판정은 `m4_sparc_fbm` 의 순수 함수를 빌려 씀)
1. **후보 글**(D024·D237, 원본 바이트에서만; 참고 글 없음; 머리 파일 없음): 공통 머리 `struct p991_devops`(가칭, 14 낱말: `int`, identify·attach 함수 포인터, `int[11]`)와 `struct dev_info;`. 꼴은 셋입니다.
   - **L1** `leall.c`: 다섯 함수 한 파일.
   - **L2** `lebuffer.c`(`lebuf_ops`, 두 함수) + `ledma.c`(`ledma_ops`, 두 함수, `int ResetDebug = 1;`, `debugger_le_init`).
   - **L3** `lebuffer.c` + `ledma3.c`(`ledma_ops`, 두 함수) + `ledebug.c`(`int ResetDebug = 1;`, `debugger_le_init`).
   - 글의 차례: 표 정의는 함수 앞에 두고(자료에서 표가 글보다 앞), `ResetDebug` 정의는 identify 뒤(자료에서 "ledma" 글 뒤)에 둡니다.
   - 함수 몸: identify 는 `return (strcmp(name, "…") == 0);`, `lebufattach` 는 두 부름만(돌려줄 값 없음), `ledmaattach` 는 두 부름 뒤 `return (1);`, `debugger_le_init` 는 `ResetDebug = 1;` 입니다.
   - 파일 이름·자리(`src/bsd/dev/sparc/`)·구조체·필드 이름은 가칭입니다.
2. **단위**(열쇠·텍스트·자료 시작·dmin–dmax·외부 자료 정의·포인터 낱말):
   - `leall` A: 다섯 함수, 0xf01213c0, 140–144, `_lebuf_ops` 0·`_ledma_ops` 72·`_ResetDebug` 136, 포인터 4·8·76·80.
   - `lebuf` B: 두 함수, 0xf01213c0, 65–72, `_lebuf_ops` 0, 포인터 4·8.
   - `ledma` D: 세 함수, 0xf0121408, 68–72, `_ledma_ops` 0·`_ResetDebug` 64, 포인터 4·8.
   - `ledma3` M: 두 함수, 0xf0121408, 62–64, `_ledma_ops` 0, 포인터 4·8.
   - `ledbg` G: 한 함수, 0xf0121448, 4–8, `_ResetDebug` 0, 포인터 없음.
   - 꼴: L1 = {leall}, L2 = {lebuf, ledma}, L3 = {lebuf, ledma3, ledbg}. 꼴은 모든 단위가 'supported' 이면 지지됩니다.
3. **도구**(`m4_sparc_sgm.py` 를 옮김; 차이는 `scratch/p991/lem-vs-sgm.diff`):
   - 바탕 `m3p989-stage`(pin 3be92596…; §989 기록의 입력과 같음을 단정), 지문 기준 `m3p989/tools-post.txt`, 앞 기록 §989(5813c8f5), MAX_ITER 12.
   - 단위마다 `-M`·컴파일 두 줄(G1X 줄에서 원본 경로만 바꿈), run `m4p991-sparc-pNN` 하나, 출력 `P991pNN__<열쇠>__<단위>.o`.
   - 판정: 단위마다 `FBM.U` 에 그 단위를 잠시 빌려 주고 `gates`·`data_check`·`want_places`·`judge`·`reloc_targets` 를 부릅니다(§988 `_FbmView` 를 단위 인수로 넓힘).
   - `original_ok`: 함수 다섯의 자리·연속·외부 이름만 [T0, T1) 에, `_ev_try_lock` 이 바로 앞, [T1, 0xf00c3118) 에 기호 없음. 자료 기호가 정확히 셋, 글 둘, 0 이 아닌 낱말 열하나(위 값), 구간 안의 맞춘 낱말 가운데 이미지 구역을 가리키는 것이 정확히 텍스트 포인터 넷, `_static_KERNBOOTSTRUCT` 가 D1.
   - 시험 `test_m4_sparc_lem.py`(순수 함수와 원본 검사; 음성 사례 포함).
4. **실기** `scratch/p991/run991.sh`(§988 `run988.sh` 꼴): 돌리기 전 LOCK·gnfsd 확인, 지문 앞뒤, 단위 다섯·RUN 10·EXPECT 5.
5. **되풀이**: 비교 결과가 'supported' 가 아니면 원본 해독(`_facts.out`)과 객체 해독을 맞대어 까닭을 적고 글을 고칩니다(최대 12; 되풀이마다 결과를 이 절에 적음). L1 은 위 단서대로 gate 로 떨어지리라 예측하나, 고치지 않고 그대로 기록합니다(§986 F1 과 같음). L2·L3 가 모두 지지되면 "바이트로 가르지 못함" 으로 적고 반영 꼴은 사용자 결정으로 둡니다.
6. **기록**: 지지된 되풀이의 비교를 두 번 돌려 바이트째 같으면 `09_validation/reconstruction/m4-sparc-lem-991-20261207.json` 에 둡니다.
7. **독립 검증** `scratch/p991/verify991.py`(verify988 의 Mach-O 읽기·재배치 평가를 옮김; 프로젝트 도구 없음): 기록·run·지문·스테이지(= 바탕 + 후보), 원본 검사, 단위마다 구역·정의·자료 재배치(포인터 낱말 넷이 원본 함수 주소로 풀림)·텍스트 재배치 평가·바깥 바이트·자료 바이트와 0 꼬리, 문서·git.
8. **앞 검증기**(D246) verify990 본문 예측: "D325 last"(D326 이 더해짐)와 git(10_tools 에 새 파일 둘)이 BAD, **24 / 26**.

### 991.3 하지 않는 것
07·`stage_sparc.py`·앞 기록·도구·검증기는 바꾸지 않고, 링크·부팅·받아들임·커밋도 하지 않습니다. 뒤의 이름 없는 두 항목(M6 쪽 static 으로 보이는 것)은 다루지 않습니다. 원래 파일 이름과 나눔, `_ResetDebug` 의 주인은 이 탐침으로 정하지 않습니다(L2·L3 를 가르는 바이트 증거가 없으면 그렇게 적음).

### 991.4 codex 교차검토(gpt-6.1-sol, 읽기 전용) 판정과 계획 고침
- **내 오류(먼저)**:
  - (1) 991.1 의 "표가 §986 `struct fbdriver`(13 낱말, 글이 +52)와 달리 14 낱말(글이 +56)" 은 틀렸습니다. fb 도 cg14·sx 는 글이 +56 이고 s24 만 +52 입니다(글이 8 B 맞춤에 놓임). 13 낱말 + 채움 4 B 도 같은 바이트를 내므로, 14 낱말은 증명되지 않습니다.
  - (2) 991.2 에 꼴 사이 글의 같음(기계 단정), 반환 형·앞 선언, 멈춤 규칙, verify991 이 L1 의 예측된 불일치를 다루는 법이 빠졌습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1–4 함수 크기·identify/attach/debugger 해독 맞음 | `_facts.out`·`_calc.out`(내 python; `facts991.py`·`calc991.py` 실행 출력) | ✅ 사실 |
| 3' 꾸밈 없는 `restore` 는 돌려줄 값을 두지 않았다는 것만 보이며, 원래 반환 형은 정하지 않음 | 해독 0xf00c2ea8 `restore`(`_facts.out`) | ✅ 채택: 형은 가칭(묵시 int)으로 적음 |
| 5–6 이웃·부름(`_kdp_intr_enbl+12`, `_probeNativeDevices+1112/+1312`), "static" 은 추론 | `_facts.out` callers 행 | ✅ 사실·채택(추론으로 적음; 991.1 에 "보고" 라 적었음) |
| 7–9 자료 기호 셋·글·`_static_KERNBOOTSTRUCT`·0 꼬리·0 아닌 낱말 열하나·포인터 넷 | `_facts.out`·`_calc.out`; `check_codex1.py` → `_check_codex1.out` c9 행(구간 안 이미지 구역을 가리키는 낱말 = 정확히 넷) | ✅ 사실 |
| 10 14 낱말은 증명되지 않음(13 낱말 + 채움도 같음; fb 선례) | `_check_codex1.out` c10: fb ops→글 56·56·52, cg14_ops 낱말 1·두 포인터·0 × 11 | ✅ 채택(내 오류 1): fb 와 같은 13 낱말 꼴을 후보로 씀 |
| 11 0xf0121404 대 0xf0121408 셈 맞음, 단서일 뿐 | `_check_codex1.out` c11: 4 B 맞춤 0xf0121404, 8 B 0xf0121408 | ✅ 사실 |
| 12 `_ResetDebug` 의 맞춤으로 가를 수 없음; 참조는 0xf00c2ef0/f8 하나 | `_check_codex1.out` c12: 4·8 B 맞춤 모두 0xf0121448; `_facts.out` 0xf00c2ef8 행; §990 기록 자료 셈 | ✅ 사실 |
| 13–14 단위 정의 다섯이 원본과 맞고, 길이 dmin..dmax 모두 꼬리 0·포인터 안 자름 | `_calc.out` 셈; 도구 시험에서 단위마다 dmin..dmax 를 `data_check` 로 다시 돌림(아래 고침 4) | ⚖️ 셈은 ✅; 전 길이 시험은 도구 시험으로 내가 다시 함 |
| 15 표 → 글 → `ResetDebug` 차례가 선례 깃발(`-fwritable-strings`)로 그럴듯함 | `m4p988-sparc-p05.cmd` 의 컴파일 줄에 `-fwritable-strings`·`-O2`·`-g`·`-fno-omit-frame-pointer`, `-W` 깃발 없음(grep) | ✅ 사실(그럴듯함일 뿐, 탐침이 판정) |
| 16 돌려줄 값 없는 `lebufattach` 는 그럴듯함; 반환 형·앞 선언을 정할 것 | `-W` 깃발 없음(위); §988 p05 의 묵시 int `sendsig` 에 `return;` 두 번(grep 2), 그 단위 stderr 빈 것(§988.5) | ✅ 채택: 고침 1 |
| 17 `_callout_init` 이 같은 여섯 명령 꼴 | 07 `machdep.c:179–183` 열람(`void callout_init() { callout_ready = 1; }`); `V989__S4_020__machdep.o` 0x2d4–0x2e8 해독: save·`sethi %g3`·`mov 1,%g2`·st·ret·restore | ✅ 사실 |
| 18 L1 은 `_ResetDebug` 도 어긋남(68·132·136 대 72·136·140) | `_check_codex1.out` c18 | ✅ 사실(L1 예측에 더함) |
| 19 `gates`·`data_check`·`want_places`·`judge`·`size_of`·`want_ptrs`·`reloc_targets` 는 `U` 만 읽음; 이름 겹침 없음 | `m4_sparc_fbm.py` grep(115–310 행의 전역 사용은 `U[u]` 121·126·183·246·268·285 와 `FORMS` 134·304 뿐) | ✅ 사실 |
| 20 `_unit`(`TEXT_PTRS`)·`concat_f1`·`forms_of`(`FORMS`)·`commands_from`(`out`) 은 빌리면 안 됨 | `m4_sparc_fbm.py:55–60`·`:70`·`:134`·`:304`·`:101`·`:111` grep | ✅ 채택: 도구 안에 따로 둠 |
| 21 sgm 의 감싸개·`compare_unit`·`S['supported']` 가 한 단위 가정 | `m4_sparc_sgm.py` 68–75(`_FbmView` 의 `UNIT`)·106–125·341 열람 | ✅ 채택: 단위 인수, 꼴 모음 |
| 22 바탕 917·manifest 3be92596…·기록 핀, 더하면 922 | `_check_codex1.out` c22(917, 같은 sha, walk = manifest, 기록 입력과 같음, 기록 5813c8f5, plan 989; 지문 999e6571 = 기록 입력); 922 = 917 + 단위 다섯 | ✅ 사실 |
| 23 verify990 지금 25 / 26(D325 last), 새 도구 뒤 24 / 26 | `python3 -B scratch/p990/verify990.py` → `scratch/p991/_verify990-now.out` 25/26, BAD 32 행 하나; git 검사는 10_tools 상태를 정확히 맞대므로(`verify990.py:221–226` 열람) 새 파일 둘로 BAD | ✅ 사실 |
| 24 꼴 사이 글의 같음을 기계로 단정할 것 | §986.2 고침(1691 행대) 열람 | ✅ 채택: 고침 2 |
| 25 멈춤 규칙과 verify991 의 L1 다루기 | 991.2-5·7 다시 읽음 | ✅ 채택: 고침 3·5 |

**991.2 고침**:
1. **공통 머리**: `struct dev_info;`, `struct p991_devops`(가칭; fb 와 같은 13 낱말: `int`, identify·attach 함수 포인터, `int[10]`)를 둡니다. 표 앞에 함수의 앞 선언(`int lebufidentify(), lebufattach();` 따위)을 둡니다. identify 넷의 형은 `int`, `lebufattach`·`ledmaattach` 는 묵시 int(K&R), `debugger_le_init` 는 묵시 int 로 돌려줄 값이 없습니다. 모두 가칭입니다. 머리 파일은 없습니다.
2. **꼴의 같음**: 몸 셋 B(lebuf), M(ledma 두 함수와 표), G(`int ResetDebug = 1;` 과 `debugger_le_init`)를 둡니다. 이것으로 다음을 짓고, 도구가 python 으로 단정합니다.
   - L3 = {머리 + B, 머리 + M, 머리 + G}
   - L2 = {머리 + B, 머리 + M + G}
   - L1 = {머리 + B + M + G}
   - 따라서 L2 `ledma.c` 의 `ResetDebug` 정의는 두 ledma 함수 뒤에 옵니다(991.2-1 의 "identify 뒤" 를 이것으로 바꿈). 되풀이에서 글을 고치면 세 꼴에 함께 적용됩니다.
3. **멈춤 규칙**: L2·L3 가 모두 지지되면 멈춥니다. 하나만 지지되고 다른 하나가 텍스트 MATCH 이면서 자료 배치로만 어긋나면, 까닭을 적고 멈춥니다. 둘 다 지지되지 않으면 12 회까지 되풀이하고, 가장 가까운 되풀이를 기록합니다. L1 은 고치지 않고 결과만 적습니다.
4. **시험**: 단위마다 dmin..dmax 의 모든 길이를 원본 바이트로 `data_check` 에 넣어 통과하는지 봅니다(codex 14 를 내가 다시 함). 이름 겹침 단정을 둡니다.
5. **verify991**:
   - 지지된 단위는 991.2-7 대로 모두 봅니다.
   - 지지되지 않은 단위(예측 L1)는 일치를 단정하지 않습니다. 대신 차이가 무엇인지(정의 자리·자료 길이·재배치 값) 독립으로 읽어 기록의 판정과 맞대기만 합니다.

### 991.5 결과(2026-12-07; 07 불변, 실기는 컴파일만, 되풀이 1 / 12)
- **내 오류(먼저)**:
  - (1) 14 낱말 주장(991.4 에 적음)입니다.
  - (2) 도구 생성기 `scratch/p991/gen_lem.py` 첫 판이 `original_ok` 를 바꾸며 `main` 앞까지 잘라 `compare_unit`·`cmd_compare` 를 지웠습니다. compare 에서 NameError 로 드러났고, 다음 함수까지만 바꾸도록 단정을 넣어 다시 만들었습니다(잘못된 판 `scratch/p991/m4_sparc_lem.py.bad-1`; stage·cmd 는 같은 코드라 그대로 둠).
  - (3) 시험 첫 판의 `dict(**{정수: …})` TypeError 를 고쳤습니다.
  - (4) L1 의 자료 배치 예측(나·codex 18: `_ResetDebug` 132, 끝 136)이 틀렸습니다. 실제는 128·132 입니다. `_ledma_ops`(68) 뒤 13 낱말이 끝나는 120 이 이미 8 B 맞춤이라, "ledma" 글이 +52 에 놓입니다.
  - (5) verify991 첫 실행이 53 / 55 였습니다. 원인은 내 검증기의 기대 목록 둘이 이름 차례로 정렬되지 않은 것입니다(값은 맞음). 두 줄만 고쳤습니다(백업 `verify991.py.bak-1`, 첫 출력 `_verify991.out.bak-1`).
- **도구**:
  - `10_tools/reconstruction/m4_sparc_lem.py`(2b50f9de, 429 행; sgm 과의 차이 `scratch/p991/lem-vs-sgm.diff` 307 행, 생성기 `gen_lem.py` 의 단정된 바꿈만 있음)
  - `test_m4_sparc_lem.py`(76632ad2, 160 행, 9 / 9; 단위마다 dmin−1..dmax+1 의 `data_check` 포함)
  - 실행 스크립트 `scratch/p991/run991.sh`: run988.sh 와 경로·이름·바탕(m3p989)·도구 이름만 다름(diff 열람)
- **p01**(`scratch/p991/gen_p01.py`; 머리 하나 + 몸 B·M·G, 991.4 고침 1·2 그대로):
  - run `m4p991-sparc-p01` 의 상태는 00–09 모두 0, stderr 열 개 모두 빈 것입니다.
  - **L2·L3 지지**: lebuf·ledma·ledma3·ledbg 넷이 모두 L1 OBJECT_MATCH 입니다. 함수는 2·3·2·1 개 모두 MATCH 이고, 자료 65·68·62·4 B 가 원본과 같고, 포인터 낱말이 원본 함수 주소로 풀립니다.
  - **L1 은 관문**: 텍스트 152 B 의 칸 밖 바이트 차이는 0 입니다. 다만 `_ledma_ops` 68·`_ResetDebug` 128(원본 72·136), 자료 132 B 이고, 다른 것은 LO10 두 칸(+80 "ledma", +140 `_ResetDebug`)과 자료 쪽뿐입니다.
  - 멈춤 규칙(991.4 고침 3)대로 p01 에서 멈췄습니다.
- **기록**: `09_validation/reconstruction/m4-sparc-lem-991-20261207.json`(eb77e2da)은 p01 첫 비교이고, 둘째 비교(`cmp-p01b.json`)와 바이트째 같습니다. 지문 p01 의 pre = post = 계획 989 post 입니다.
- **해석(증거 아님)**:
  - lebuffer 부분과 ledma 부분을 한 객체로 이으면 4 B 어긋나고, 나누면 맞습니다. §986 F1 과 같은 꼴로, 원본이 두 부분을 따로 컴파일했다는 단서입니다.
  - `_ResetDebug`·`debugger_le_init` 가 ledma 와 같은 파일인지(L2), 따로인지(L3)는 바이트로 가르지 못했습니다(991.1 예측대로).
  - 파일 이름·자리·구조체 이름은 가칭입니다.
- **검증**:
  - 독립 검증 `scratch/p991/verify991.py`(ef61095c; 프로젝트 도구 없음) **55 / 55**(`_verify991.out`). 기록·run·명령·지문·스테이지(917 + 5)·글 구성, 원본 사실, 지지된 넷의 절·정의·재배치 평가·자료 바이트와 0 꼬리를 봅니다. L1 의 차이는 독립으로 읽어 기록과 맞댑니다. 문서·git 도 봅니다.
  - 앞 검증기 verify990 본문 **24 / 26**(`_verify990-after991.out`; 예측대로 "D325 last" 와 git(새 도구 둘)만 BAD).
- **다음(사용자 결정)**:
  - 반영하려면 L2(두 파일)와 L3(세 파일) 가운데 꼴을 고르고, §987·§989 꼴의 반영 계획(07 SPARC 덧씌움, `stage_sparc.py` 항목, 전체 재컴파일·회귀)을 세워야 합니다.
  - 뒤의 이름 없는 두 항목(M6 쪽)은 이번 범위 밖입니다.
  - §985–§991 은 커밋 전입니다.

## 992. M4-SPARC-62 — D327 반영: le 조각 L2 꼴(§991 p01 `lebuffer.c`·`ledma.c`)을 SPARC 덮어쓰기 새 파일 둘로, 265 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-12-07; 실기는 컴파일만, 07 본 트리 불변; §987·§989 꼴)

### 992.1 사실(python; `scratch/p992/facts992.py` → `_facts.out`, 예측 셈 `scratch/p992/calc992.py` → `_calc.out`)
- **받아들일 글**(D327): `scratch/p991/iter/p01/lebuffer.c` ca552859(34 줄, 800 B)와 `ledma.c` 31a21008(42 줄, 872 B). 둘 다 ASCII, 줄 끝 공백 없음, 모드 644이고, 기록 991 의 `source_sha256` 와 같습니다.
  - 머리 주석은 두 파일이 같습니다(§991 의 공통 머리: 조각 전체 구간, 가칭 이름 표시). §987 처럼 07 글은 p01 바이트 그대로 둡니다.
  - 탐침 객체(`08_build/runs/m4p991-sparc-p01/out/`):
    - `P991p01__B__lebuf.o` ac878ae2: `__text` 64(재배치 7)·`__data` 65(2), stab 36, COMMON 없음.
    - `P991p01__D__ledma.o` fbb24c1a: `__text` 88(11)·`__data` 68(2), stab 41, COMMON 없음.
  - 탐침 로그: lebuf 는 명령 02(`-M` stdout 45 B)·03(0 B), ledma 는 04(39 B)·05(0 B), stderr 모두 0 B.
  - 기록 `m4-sparc-lem-991-20261207.json`(eb77e2da; plan 991, `['D326']`, p01, 꼴 L2·L3 참). 탐침 명령 `m4p991-sparc-p01.cmd`(ff9b7466), 지문 `08_build/artifacts/m4p991/p01-tools-post.txt`(= m3p989 tools-post 999e6571).
- **원본 범위**: lebuffer 텍스트 [0xf00c2e6c, 0xf00c2eac) 64 B·자료 0xf01213c0 65 B, ledma 텍스트 [0xf00c2eac, 0xf00c2f04) 88 B·자료 0xf0121408 68 B. 원본의 나머지 [+65, +72)·[+68, +72) 는 0 입니다.
- **탐침 경로 = 받아들임 경로**: `src/bsd/dev/sparc/lebuffer.c`·`ledma.c`(`m4_sparc_lem.U[...]['rel']`).
  - 탐침 스테이지에는 L1·L3 파일 셋이 더 있었지만, 각 단위의 `-M` 출력(로그 02·04)이 그 파일만 의존함을 보입니다(992.2-6 에서 로그 바이트 같음으로 확인).
- **07 자리**: `07_kernel/v183.34/sparc/src/bsd/dev/sparc/`(지금 열두 파일).
  - 같은 이름은 sparc·common 덮어쓰기와 07 본 트리 어디에도 없습니다.
  - `lebuf|ledma|ResetDebug|debugger_le_init|p991_` grep 은 07 SPARC·common 덮어쓰기와 `m3p989-stage` 모두에서 0 건입니다. PROVENANCE·README 에도 0 번입니다.
- **바탕 run** `m3p989-cc`: RUN 528·EXPECT 265, 마지막 `V989__S4_033__unix_signal.o`, cmd 1139f2eb, 주석 줄 1. DONE `m3p989-cc 528`, FAILED 없음.
- **스테이지** `m3p989-stage`: 917, `replaced` 73·`added` 35, 사전 검사 3, manifest 3be92596. **관문** 80(plan 989).
- **`stage_sparc.py`** 4,054 줄(a23beb74), `SPARC_C` 74(끝 `unix_signal.c` 989), 허용 계획 67.
  - 바뀔 옛 줄 다섯: 356(`SPARC_C` 끝), 2427(`ts`), 2428(`pre`), 3849(관문 사슬 끝), 4037(허용 계획).
  - 더할 자리: 머리 설명의 §989 문단 뒤, `SG989` 2025 줄 뒤, `precheck_989` 뒤 `def cmd_cmd` 3709 줄 앞.
  - 시험 파일 4,409 줄, 시험 90(70141f10).
- **문서**: PROVENANCE 1,372 행(4d259030), MODIFICATIONS 907 줄(69c6e99e), README 줄바꿈 60·항목 61(852d15e6; 46 번째 항목 끝이 §989 문장 "`--plan 989` 부터 스테이징됩니다.").
- **M4 장부** 444(OBJECT_MATCH 419·CBI 25; 기록 989 5813c8f5).
- **아직 없는 것**: `m3p992-cc`·`m3p992-stage`·`08_build/artifacts/m3p992`·LOCK·새 도구 `m4_sparc_leadopt.py`. Git HEAD `da43718ec`.
- **앞 검증기 기준점**(D246): `scratch/p991/_verify991.out` 55 / 55.
- **예측 셈**(python; `_calc.out`):
  - 스테이지 919·`added` 37·사전 검사 6, 관문 81(새 `sparc989`).
  - RUN 532·EXPECT 267(새 줄 자리 528–531), 새 열쇠 S4_034(lebuf)·S4_035(ledma).
  - 장부 449 = OBJECT_MATCH 424 + CBI 25(함수 다섯).
  - `SPARC_C` 76, 허용 계획 68, 시험 91, 회귀 107, PROVENANCE 1,374·MODIFICATIONS 909.
  - README 앞 토큰 51(§989 의 49 + §989 새 둘)·새 토큰 셋(두 경로·`--plan 992`).

### 992.2 방법(§987 꼴, 단위 둘; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_leadopt.py`)
1. **07 기록**(`scratch/p992/write992.py`; §987 `write987.py` 꼴, 단정을 모두 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 둘 = p01 바이트 그대로(모드 644).
   - PROVENANCE 두 행(7 칸) `authored`: D024(참고 글 없음), SPARC 전용 새 파일, D237·D326·D327; 출처 칸 `(none; written from the original bytes)`; 파일 이름·자리, 구조체 `struct p991_devops`·필드·변수 이름은 가칭; 범위(위 992.1); L2 와 L3 는 바이트로 가르지 못했고 L2 는 사용자 선택(D327)이며, `_ResetDebug`·`_debugger_le_init` 의 원래 주인은 정하지 않음; 한 파일 꼴 L1 은 맞지 않음(§991); 파일 SHA; 기록 둘(§991 기록·§992 기록).
   - MODIFICATIONS 두 행(`| 2026-12-07 | `, `plan 992 (D326, D327)`, 근거 칸 §991 기록).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 60 그대로; 새 경로 둘·`--plan 992` 각 한 번; 앞 토큰 51 개는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯):
   - 머리 설명 §992 문단, `SPARC_C` 두 항목(992).
   - 상수 `STAGE_989`·`STAGE_989_SHA`(3be92596…)·`LE992 = {경로: SHA}`.
   - `precheck_992`(`precheck_989` 꼴, 항목 2 × 3 = 6).
   - 사슬 `ts`·`pre`(맨 앞), 관문 `(989, STAGE_989)`(81, 새 `sparc989`, 조건 `PLAN >= 992`), 허용 계획 992.
   - 시험 `test_precheck_992`(90 → 91; `test_precheck_989` 를 옮겨 파일 둘과 사전 검사 6 을 봄).
   - 고치기 스크립트 `scratch/p992/edit_stage992.py` 는 difflib 로 바뀐 옛 줄이 [356, 2427, 2428, 3849, 4037] 임을 단정합니다.
3. **스테이지** `m3p992-stage` 예측 919·`replaced` 73·`added` 37, 사전 검사 6. 바탕 `m3p989-stage` 와 비교해 새 경로 둘만 더해지고 나머지는 같아야 합니다. **관문** 81.
4. **명령** `m3p992-cc`:
   - `m3p989-cc` 줄(`V989__` → `V992__`, 출력 낱말만) 다음에 §991 p01 의 lebuf·ledma 네 줄(탐침 명령 2–5: `-M` 그대로, 컴파일 줄은 출력만 `P991p01__B__lebuf.o` → `V992__S4_034__lebuf.o`, `P991p01__D__ledma.o` → `V992__S4_035__ledma.o`)을 붙입니다.
   - 탐침 줄은 `m4_sparc_lem.commands('01')` 로 만들고, 얼린 `m4p991-sparc-p01.cmd` 와 같음을 단정합니다. RUN 532·EXPECT 267.
5. **실기** `scratch/p992/run992.sh`(`run989.sh` 꼴; 바꿀 자리는 diff 로 확인). 돌리기 전 LOCK·gnfsd. 지문 기준 `08_build/artifacts/m4p991/p01-tools-post.txt`.
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-le-adopt-20261207.json`):
   - 새 도구는 `m4_sparc_fbadopt.py` 를 바탕으로 단위 둘(탐침 자리 `PROBE_J` lebuf 1·ledma 2)을 둡니다. 판정은 `m4_sparc_lem` 것(`original_ok`·`gates`·`data_check`·`want_places`·`judge`, 모두 단위 인수; 재배치 대상 `m4_sparc_fbm.reloc_targets`)이고, 기록 991 의 꼴 L2 가 참인지도 봅니다. 차이는 `scratch/p992/leadopt-vs-fbadopt.diff` 로 남기고 앞 도구는 바꾸지 않습니다.
   - 265 객체가 `m3p989-cc` 와 파일째 같고, 명령 0–527 의 상태·로그가 같아야 합니다.
   - 새 객체(명령 528–531, 탐침 로그 02–05):
     - 코드 뷰가 §991 p01 탐침 객체와 같아야 합니다(판정 조건; 파일째 같음과 stab 은 기록만).
     - `-M`·컴파일 로그가 탐침 로그와 바이트째 같고 stderr 는 비어야 합니다.
     - `m4_sparc_lem` 판정으로 'supported'.
   - 07 파일(= p01 바이트), PROVENANCE·MODIFICATIONS 행, README 문장, D326·D327 행, 스테이지·관문을 봅니다.
   - **M4 장부** 444 → 449(OBJECT_MATCH 424·CBI 25).
7. **시험·회귀·검증**
   - **시험** `test_m4_sparc_leadopt.py`(§987 시험 꼴; 음성 사례: 탐침 줄 수, L1·L3 단위 줄이 섞임, 출력 이름, 바탕 끝 이름).
   - **회귀**: 106 + §989 반영 비교 = 107. `scratch/p989/regress.py` 를 `scratch/p992/regress.py` 로 옮기고, 새 일 `('m4_sparc_sgadopt.py', 'compare', 989)`, 기준 `scratch/p989/re%d.json`. plan 925 예외는 §989 처럼(문서 넷이 §989 기준과 다르고 지금 파일과 같음) 둡니다. 도구 칸 차이는 `stage_sparc.py` 만 허용하고, `ALL True 107` 이 아니면 종료 1 입니다.
   - **독립 검증** `scratch/p992/verify992.py`: verify991 의 Mach-O 읽기·재배치 평가를 옮기고 프로젝트 도구는 쓰지 않습니다. 반영 객체 둘의 텍스트·자료 재배치 값을 원본 자리에서 풀어 맞대고, 문서·스테이지·관문·명령·바탕 객체·로그·기록·장부를 봅니다.
   - **앞 검증기**(D246) verify991 본문 예측: "DECISIONS: one D326 row, last"(D327 이 더해짐)와 git(07 에 새 파일 둘·문서, 10_tools 에 새 도구 둘·`stage_sparc.py` 변경 그대로)이 BAD, **53 / 55**. 기록 991·탐침 run·`m3p989-stage` 는 바뀌지 않으므로 나머지는 참으로 남는다고 봅니다(실행으로 확인).

### 992.3 하지 않는 것
링크·부팅·커밋은 하지 않습니다. 다른 SPARC 파일, 앞 기록·도구·검증기, `m4_sparc_lem.py`·`m4_sparc_fbm.py` 는 건드리지 않습니다. p01 글은 한 바이트도 바꾸지 않습니다. `ledma3.c`·`ledebug.c`·`leall.c` 는 07 에 두지 않습니다. 뒤의 이름 없는 두 항목은 다루지 않습니다.

### 992.4 교차검토(codex, 992.1–992.3 코딩 전, 2026-12-07; gpt-6.1-sol, 읽기 전용) 판정
- **내 오류(먼저)**:
  - (1) 992.2-6 의 "판정은 `m4_sparc_lem` 것(…, 모두 단위 인수)" 은 틀렸습니다. `original_ok(O)` 는 단위 인수가 없습니다(`m4_sparc_lem.py:293`).
  - (2) 앞 검증기 기준점의 지금 값은 D327 행이 더해져 이미 54 / 55 입니다(반영 뒤 예측 53 / 55 는 그대로).

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1–13 992.1 의 SHA·크기·탐침 객체·로그·바탕 run·스테이지·관문·줄 번호·개수·장부·없음 사실 | `python3 -B scratch/p992/facts992.py` → `scratch/p992/_facts.out`(내 실행 출력) | ✅ 사실 |
| 10' 머리 설명 삽입은 234 줄 뒤 | `stage_sparc.py:228–236` 열람: §989 문단 끝이 234 줄 "the plan 987 SPARC stage manifest." | ✅ 사실 |
| 14·16·17 예측 919/37/6/81, 장부 449, SPARC_C 76·허용 68·시험 91 이 선례 꼴과 맞음 | python: 기록 981/987/989 의 파일 912·916·917, added 30·34·35, 사전 검사 3·12·3, 관문 78·79·80, 장부 434·442·444; before987/before989/지금 `stage_sparc.py` 의 SPARC_C 69·73·74, 허용 65·66·67; 시험 88·89·90 | ✅ 사실 |
| 15 RUN 532·EXPECT 267·S4_034/035 | `_calc.out`; 바탕 cmd RUN 528·EXPECT 265(`_facts.out`) | ✅ 사실 |
| 18 README 토큰 51 + 3, 26 README 검사의 `' fb 조각('` 머리를 바꿀 것 | `m4_sparc_fbadopt.py:139` 열람(`tail.startswith(' fb 조각(')`); README index 45 끝 "`--plan 989` 부터 스테이징됩니다." | ✅ 채택: le 문장 머리로 |
| 19 탐침 RUN 0 기준 2–5, cmd 파일의 물리 줄 4–7, `PROBE_J` lebuf 1·ledma 2 | `grep -n "" m4p991-sparc-p01.cmd` 열람: 4–7 줄이 lebuffer -M/컴파일·ledma -M/컴파일 | ✅ 사실(992.2-4 의 "탐침 명령 2–5" 는 RUN 0 기준) |
| 20 `-M` 로그가 그 파일만 의존 | `out/_log/02.out` = "lebuffer.o: src/src/bsd/dev/sparc/lebuffer.c", `04.out` = "ledma.o: src/src/bsd/dev/sparc/ledma.c" | ✅ 사실 |
| 21 반영 객체의 같음은 결과로만 말할 수 있음 | 992.2-6 이 판정 조건으로 둠 | ✅ 사실(이미 그렇게 계획) |
| 22 `original_ok(O)` 만 단위 인수 없음 | `grep -n "^def " m4_sparc_lem.py`: 133 gates(u, …), 138 data_check(u, …), 143 judge(u, …), 148 want_places(u), 293 original_ok(O) | ✅ 채택(내 오류 1) |
| 23–25 fbadopt 에서 바꿀 것(FBM 단위 함수 → LEM, `reloc_targets` 는 FBM; `f4_lines` 는 10/5 줄 검사 뒤 `runs[2:6]`·`exps[1:3]`, P991·L1/L3 단위 줄 거부; 이름 다섯; 기록 989/991; D326/D327; 장부 주석) | `m4_sparc_fbadopt.py` 60–364 열람(이번 세션) | ✅ 채택 |
| 27 회귀 107, 새 일 `('m4_sparc_sgadopt.py', 'compare', 989)`; `scratch/p989/re989.json` 은 없으므로 기록으로 기준 | `ls scratch/p989/re989.json` 없음; `regress.py:55–57`(106 단정), `:116`(`len(res) == 106`); `regress.out` 끝 "ALL True 106" | ✅ 사실·채택 |
| 28 plan 925 예외: `regress.py:96` 의 특별 기준(`scratch/p987/re925.json`)도 `scratch/p989/re925.json` 으로; 107 줄 일반 기준도 | `grep -n` 96·107 줄 열람 | ✅ 채택 |
| 29 verify991 지금 54 / 55, 반영 뒤 53 / 55 | `python3 -B scratch/p991/verify991.py` → BAD 는 "D326 last" 하나, 54/55 | ✅ 사실(내 오류 2) |
| 30 PROVENANCE 에서 L2 는 D327 의 재구성 묶음이며 원래 주인은 정하지 않음, L1 은 "시험한 p01 L1 후보" 가 맞지 않음으로 | 991.5 다시 읽음 | ✅ 채택(낱말) |
| 31 README "46 번째 항목" = python index 45 | `write989.py` 의 `RL[45]` 열람 | ✅ 사실 |
| 32 run 스크립트 12 줄의 지문 기준을 바꿀 것 | `run989.sh:12` 열람(`m4p988/p05-tools-post.txt`) | ✅ 채택: `m4p991/p01-tools-post.txt` |

**992.2 고침**:
- 6 의 판정 함수는 `original_ok(O)` 와 단위 인수 함수 넷입니다.
- 4 의 탐침 줄은 RUN 0 기준 2–5(파일 물리 줄 4–7)입니다.
- 7 의 회귀는 96·107 줄 기준을 p989 로 옮깁니다.
- 실행 스크립트 12 줄의 지문 기준은 `m4p991/p01-tools-post.txt` 입니다.
- README 검사 머리는 le 문장으로 바꿉니다.

### 992.5 결과(2026-12-07; 받아들임, 실기는 컴파일만; 기록 `09_validation/reconstruction/m4-sparc-le-adopt-20261207.json` b8b066dd)
- **내 오류(먼저)**:
  - (1)·(2) 는 992.4 에 적었습니다.
  - (3) `scratch/p992/edit_stage992.py` 가 넣은 `test_precheck_992` 의 기대 목록 차례가 틀렸습니다(`ledma.c` 를 `lebuffer.c` 앞에 둠; 이름 차례는 lebuffer 가 앞). 시험이 실패해 드러났고, 시험 파일의 그 한 줄만 고쳤습니다(고치기 전 파일 `scratch/p992/test_stage_sparc.after992-bad1.py`). 고치기 스크립트는 쓴 그대로 둡니다.
  - (4) 실행 스크립트를 만드는 python 이 두 번 멈췄습니다. 한 번은 `08_build/artifacts/m3p989` 자리 수를 6 으로 셈(실제 8)해서, 한 번은 새 머리 줄이 바탕 run 이름 `m3p989-cc` 를 담는데 단정이 그것까지 막아서입니다. 두 번 모두 파일을 쓰기 전에 멈췄습니다.
- **07**(`scratch/p992/write992.py`):
  - `sparc/src/bsd/dev/sparc/lebuffer.c`(ca552859)·`ledma.c`(31a21008)는 p01 바이트 그대로이고 모드 644 입니다.
  - PROVENANCE 1,374 행(4cfed063), MODIFICATIONS 909 줄(000ecd65), README 46 번째 항목에 le 문장(291621ad, 줄바꿈 60)을 더했습니다. 보존본은 `scratch/p992/*.before992` 입니다.
- **`stage_sparc.py`**(`scratch/p992/edit_stage992.py`; 바뀐 옛 줄 [356, 2427, 2428, 3849, 4037] 단정):
  - `stage_sparc.py` 4,081 줄(e1eca901), `test_stage_sparc.py` 4,482 줄(f4d530e3), 시험 91 OK(`scratch/p992/test_stage.out`).
- **스테이지·관문**: `m3p992-stage` 919·`replaced` 73·`added` 37·사전 검사 6 / 6(`scratch/p992/stage.out`). 관문 81 모두 참(새 `sparc989`).
- **run** `m3p992-cc`(`scratch/p992/run992.sh`): RUN 532 상태 모두 0, 지문 pre = post = §991 p01 post.
- **반영 비교**(새 도구 `m4_sparc_leadopt.py` bf86471b 367 줄, fbadopt 와의 차이 `scratch/p992/leadopt-vs-fbadopt.diff` 310 줄, 생성기 `gen_leadopt.py`; 시험 `test_m4_sparc_leadopt.py` d4a62da8 8 OK):
  - 두 번 바이트째 같고, 열 개 받아들임 열쇠 모두 참, **accepted**.
  - 바탕 265 객체가 파일째 같고, 명령 0–527 의 상태·로그가 같습니다.
  - lebuf·ledma 는 둘 다 'supported' 로, L1 OBJECT_MATCH, 탐침 객체와 코드·파일이 같고(stab 36·41), 로그는 탐침 02–05 와 같습니다.
  - **M4 장부 449 = OBJECT_MATCH 424 + CBI 25**.
- **회귀** `scratch/p992/regress.py`: **ALL True 107**(새 일 989 는 기록과 같고 도구 차이는 `stage_sparc.py` 만; plan 925 예외는 예측대로).
- **독립 검증** `scratch/p992/verify992.py`(92a180e4) **40 / 40**(`_verify992.out`).
- **앞 검증기** verify991 본문 **53 / 55**(`scratch/p992/_verify991-after992.out`; 예측대로 "D326 last" 와 git 만 BAD).
- **열린 것**: `_ResetDebug`·`_debugger_le_init` 의 원래 주인(L2 대 L3), 가칭 이름, 뒤의 이름 없는 두 항목(M6 쪽). §985–§992·D320–D327 은 커밋 전입니다.

## 993. M4-SPARC-63 — D329: kdp 조각(sparc-249·250, `kdp_machdep` 꼴 16 항목)의 바이트 탐침, 한 파일 꼴(코딩 전 계획, 2026-12-07; 07 불변, 실기는 컴파일만; §980 `__bss` 판정 꼴에 `__TEXT,__const` 를 더함)

### 993.1 사실(python; `scratch/p993/facts993.py` → `_facts.out`, `facts993b.py` → `_factsb.out`, `facts993d.py` → `_factsd.out`, 셈 `calc993.py` → `_calc.out`)
- **텍스트** [0xf0094288, 0xf00947cc) 1,348 B, 항목 16(이름 있는 외부 14 는 모두 `O.single` 로 한 주소, 이름 없는 둘은 0xf009444c·0xf009450c 각 192 B; 크기 합 = 1,348):
  - `_kdp_printf` 136, `_kdp_exception` 176, `_kdp_exception_ack` 140, (이름 없음) 192, (이름 없음) 192, `_kdp_machine_read_regs` 84, `_kdp_machine_write_regs` 52, `_kdp_machine_hostinfo` 132, `_kdp_panic` 48, `_kdp_reboot` 32, `_kdp_intr_disbl` 28, `_kdp_intr_enbl` 44, `_kdp_en_send_pkt` 24, `_kdp_en_recv_pkt` 28, `_kdp_us_spin` 20, `_kdp_flush_cache` 20.
  - 앞은 `_vol_check_set_poll`(0xf0094270, 끝이 바로 T0), 뒤는 받아들인 `_miniMonReboot`(0xf00947cc, §957)입니다.
  - 부름(직접 call 낱말): 이름 있는 13 개는 `_kdp_packet`·`_kdp_raise_exception` 에서만 불리고, `_kdp_printf` 는 직접 부름이 없습니다. 이름 없는 둘은 각각 `_kdp_machine_read_regs`(0xf00945f0)·`_kdp_machine_write_regs`(0xf0094644)에서만 불립니다.
- **해독 요지**(`_facts.out`; 구조 대응은 Darwin 0.1 `machdep/ppc/kdp_machdep.c` 와 07 x86 `kdp_machdep.c` 를 구조 참고로만 읽은 것):
  - `_kdp_printf`: `prf(format, ap, 8, &p)`, `*p++ = 0`, 이어 `cnputc` 되풀이. 버퍼는 `__bss` 0xf0131268(이미지 기호 없음).
  - `_kdp_exception`: 국소 `%fp-24` 에 12 B `bcopy`, 머리 필드, `len` 에 12 를 쓰고 다시 28 을 씀, `n_exc_info` 1, `exc_info[0]` 네 낱말(마지막이 [%fp+0]), `bcopy(rq, pkt, len)`, `kdp+24` 에 1, `*remote_port = kdp+20`, `*len`. 틀 크기 120(국소 16 B; 국소 없는 함수 104, 8 B 국소 112).
  - `_kdp_exception_ack`: `len <= 7`(부호 없는 비교)이면 돌아감, 8 B `bcopy`, `is_reply` 가 0 이면 돌아감, `request` 가 13(`KDP_EXCEPTION`)도 11(`KDP_SUSPEND`)도 아니면 돌아감, 이어 `seq == kdp.exception_seq` 이거나 `request == 11` 이면 `exception_ack_needed = 0`, `exception_seq + 1`.
  - 이름 없는 둘: `memcpy(state, <__const 0xf00f4e68>, 76)` 뒤 `kdp.saved_state`(kdp+12) 와 `state` 사이에 19 낱말을 하나씩 옮깁니다(첫째는 saved → state, 둘째는 state → saved; 둘째도 먼저 `state` 를 0 상수로 덮음).
  - `_kdp_machine_read_regs`: 맛 1 → 첫째 static, 크기 76; 맛 2 → `memcpy(data, <__const 0xf00f4eb8>, 272)`, 크기 272; 그 밖 3. `_kdp_machine_write_regs`: 맛 1 → 둘째 static, 0; 맛 2 → 0; 그 밖 3.
  - `_kdp_machine_hostinfo`: `machine_info.max_cpus` 까지 `machine_slot[i]`(32 B) 가운데 `is_cpu` 인 것의 비트와 첫 `cpu_type`·`cpu_subtype`(Darwin ppc 와 같은 꼴).
  - `_kdp_panic`: `safe_prf("kdp panic: %s\n", msg)` 뒤 `boot(1, 12, "")`. `_kdp_reboot`: `boot(1, 4, "")`(`RB_BOOT`·`RB_NOSYNC`·`RB_HALT` 값은 07 `bsd/sys/reboot.h`).
  - `_kdp_intr_disbl`: `splusclock()` 뒤 `vac_flushall()`, 첫 값을 돌려줌. `_kdp_intr_enbl`: `en_reset(1)`, `debugger_le_init()`, `vac_flushall()`, `splx(s)`. 나머지는 `en_send_pkt`·`en_recv_pkt`·`us_spin`·`vac_flushall` 감싸개.
- **자료** `__data` [0xf0112880, 0xf01128a0) 32 B(SCCS 구간 2 안): "kdp panic: %s\n\0"(15 B) 뒤 +16·+24 에 빈 글 둘(각 1 B), 나머지 0, 기호 없음; 다음은 `_miniMonMDCommands`(0xf01128a0). 앞 객체의 글은 0xf011287a 에서 끝납니다. 객체 `__data` 는 25 B 로 예측합니다(8 B 맞춤 글 셋).
- **`__TEXT,__const`** [0xf00f4e68, 0xf00f4fc8) 352 B 모두 0, 기호 없음, 바로 앞·뒤 바이트는 0 아님; 76 B(+0)와 272 B(+80) 두 0 상수로 봅니다(`struct regs` 19 낱말 = 76, `struct fpu` = 272, SDK `mach/sparc/thread_status.h` 의 `SPARC_THREAD_STATE_REGS` 1·`SPARC_THREAD_STATE_FPU` 2).
- **`__bss`**: 0xf0131268 에서 512 B 로 봅니다. 앞 객체의 마지막 참조는 0xf0131264(`_vol_check_*`, 4 B, 틈 0), 다음 참조는 0xf0131468(`_clock_timer_init` 등) = 0xf0131268 + 512 입니다(엄격한 `sethi` 추적; 거친 추적의 0xf0131404 `_setconf` 는 분기 지연 칸의 `sethi` 로 생긴 거짓 짝임을 해독으로 확인). 그 사이 이미지 기호는 없습니다.
- **`__common` 참조**: `_kdp`(0xf013c400; +12 `saved_state`, +20 `exception_port`, +22 `exception_seq`, +24 `exception_ack_needed` — 07 `kern/kdp_internal.h` 의 차례와 맞음), `_machine_info`, `_machine_slot`.
- **바탕**: `m3p992-stage`(919, manifest 2a292e45…, §992 기록 b8b066dd 의 입력과 같음), 지문 `08_build/artifacts/m3p992/tools-post.txt`(999e6571, 기록 입력과 같음). 탐침 경로 `src/machdep/sparc/kdp_machdep.c` 는 바탕에 없습니다(바탕에는 `src/machdep/i386/kdp_machdep.c` 만).
- **이름**: `_kdp_getstate`·`_kdp_setstate`·`_rdpPrintfBuf` 는 이미지 이름이 아닙니다(가칭으로 쓸 수 있음).
- **앞 검증기 기준점**(D246): verify992 본문 지금 38 / 40(`scratch/p993/_verify992-now.out`; D329 가 더해져 "D327 last", 커밋 뒤라 git 이 BAD).

### 993.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_kdpm.py`; §980 `m4_sparc_rdm.py` 를 바탕으로 단위 하나, `__TEXT,__const` 를 더함)
1. **후보 글** `scratch/p993/iter/pNN/kdp_machdep.c`(꼴 K1, 한 파일; 원본 바이트에서 씀, D024·D237): 07 의 머리 파일(`kern/kdp_internal.h`·`mach/sparc/thread_status.h`·`mach/machine.h`·`sys/reboot.h` 등)을 쓰고, 함수 차례는 원본 차례, 이름 없는 둘은 가칭 static `kdp_getstate`·`kdp_setstate`(형 `struct sparc_thread_state_regs *`), `_kdp_printf` 의 버퍼는 함수 안 `static char rdpPrintfBuf[512]`(가칭). 첫 가설:
   - `kdp_exception` 의 국소는 `kdp_exception_t aligned_pkt;`(12 B; 틀 120 과 맞음; Darwin ppc 의 28 B 묶음은 틀 128 을 낼 것으로 봄), `hdr.len = sizeof (*rq)` 뒤 `+= n_exc_info * sizeof (kdp_exc_info_t)`.
   - `kdp_exception_ack` 은 위 해독의 두 조건을 C 조건 두 개로 씀.
   - 두 static 의 0 상수는 `*state = (struct sparc_thread_state_regs) { 0 };`, 맛 2 는 `(struct sparc_thread_state_fpu) { 0 }` 꼴(GNU 복합 리터럴; 07 x86 파일과 Darwin 이 같은 꼴을 쓰고, GCC 2.7 이 같은 상수를 하나로 묶는지는 바이트로 봄).
   - 파일 이름·자리·static·변수 이름은 가칭입니다. 글이 Darwin 글과 가까워지더라도 이 탐침은 scratch 에만 두며, 07 반영 때 고지를 따로 결정합니다(D329).
2. **단위** `kdp`(열쇠 K): 텍스트 16 항목(외부 14, 국소 2), `__data` 0xf0112880(길이 25–32 허용, 원본 나머지 0, 재배치 없음, 글 셋 0·16·24), `__TEXT,__const` 0xf00f4e68 352 B(재배치 없음, 원본과 같은 0), `__bss` 0xf0131268 512 B(국소 기호 하나, 이름은 `_rdpPrintfBuf` 또는 GCC 가 붙인 `_rdpPrintfBuf.N`), 자료 기호 없음.
3. **도구**(`m4_sparc_rdm.py` 를 옮겨 고침; 차이를 `scratch/p993/kdpm-vs-rdm.diff` 로 남김):
   - 바탕 `m3p992-stage`(pin 2a292e45…, §992 기록과 같음을 단정), 지문 기준 `m3p992/tools-post.txt`, 앞 기록 §992(b8b066dd), MAX_ITER 12.
   - `-M`·컴파일 두 줄(G1X `machdep.c` 줄에서 원본 경로만 바꿈), run `m4p993-sparc-pNN`, 출력 `P993pNN__K__kdp.o`.
   - 관문: MH_OBJECT·SPARC; 구역은 정확히 `__TEXT,__text` 1,348·`__TEXT,__const` 352·`__DATA,__data`(25–32, 보통 구역)·`__DATA,__bss` 512(zero-fill); 정의는 위와 같음; `__data`·`__const` 재배치 없음; 그 밖의 기호는 외부 미정의(값 0) 또는 원본 이름의 외부 COMMON; 국소 이름이 이미지 이름이 아님; 외부 재배치가 국소를 가리키지 않음; 고정 자리가 맞춤의 배수; 이름 겹침 없음.
   - 판정: l1_sparc 에 네 구역을 원본 자리에 고정(텍스트만 기호로 셈, §958 꼴)하고, `OBJECT_MATCH` 이면 'supported'; 함수가 모두 MATCH 이되 `_kdp_printf` 하나만 `MATCH_UNVERIFIED`(`__bss` 만 미검증)이고 이유가 정확히 `['__DATA,__bss: unverified']` 이면 'text, data and const supported, bss unverified'(§980 꼴); 그 밖은 'not supported'. `__data`·`__const` 는 재배치를 뺀 바이트가 원본과 같고 원본 구간의 나머지가 0 인지 따로 봅니다.
   - `original_ok`: 함수 16 의 자리·연속, [T0, T1) 안 기호가 정확히 외부 이름 14, 앞 `_vol_check_set_poll` 이 T0 에서 끝남, T1 에 `_miniMonReboot`; 자료 구간 안 기호 없음·글·나머지 0·D1 에 `_miniMonMDCommands`; `__const` 구간 모두 0·기호 없음·앞뒤 바이트 0 아님; `__bss` 구간 안 기호 없음.
   - 시험 `test_m4_sparc_kdpm.py`(순수 함수와 원본 검사; 음성 사례 포함).
4. **실기** `scratch/p993/run993.sh`(`run991.sh` 꼴): 돌리기 전 LOCK·gnfsd 확인, 지문 앞뒤, RUN 2·EXPECT 1.
5. **되풀이**: 'supported'(또는 bss 만 미검증)가 아니면 원본 해독과 객체 해독을 맞대어 까닭을 적고 글을 고칩니다(최대 12; 되풀이마다 이 절에 적음). 지지되면 멈춥니다.
6. **기록**: 지지된 되풀이의 비교를 두 번 돌려 바이트째 같으면 `09_validation/reconstruction/m4-sparc-kdpm-993-20261207.json` 에 둡니다.
7. **독립 검증** `scratch/p993/verify993.py`(verify992 의 Mach-O 읽기·재배치 평가를 옮김; 프로젝트 도구 없음): 기록·run·지문·스테이지(= 바탕 + 후보), 원본 검사, 구역·정의, 텍스트 재배치 평가(네 구역을 원본 자리에 둠; `__bss` 는 자리만 가정), `__data`·`__const` 바이트, `__bss` 크기·국소 기호, 결정·계획·git.
8. **앞 검증기**(D246) verify992 본문 예측: 지금과 같이 **38 / 40**("D327 last"·git BAD; git 은 새 도구 파일로 차이가 더 늘 뿐 한 검사).

### 993.3 하지 않는 것
07·`stage_sparc.py`·앞 기록·도구·검증기는 바꾸지 않고, 링크·부팅·받아들임·커밋도 하지 않습니다. 원래 파일 이름과 나눔(`_kdp_printf` 를 같은 파일로 둘지), static·버퍼 이름, Darwin 글과의 관계에 따른 고지는 이 탐침으로 정하지 않습니다. `__bss` 의 자리는 탐침에서 미검증으로 남을 수 있습니다(07 반영 때 §825·D188 꼴의 추론 여부를 따로 결정).

### 993.4 codex 교차검토(gpt-6.1-sol, 읽기 전용) 판정과 계획 고침
- **내 오류(먼저)**:
  - (1) 993.1 `__bss` 항목의 "엄격한 `sethi` 추적; 거친 추적의 0xf0131404 `_setconf` 는 … 거짓 짝" 은 틀렸습니다. 엄격한 추적(`_factsd.out`)도 그 짝을 찍습니다(분기 처리 뒤 지연 칸의 `sethi` 를 다시 잡음). 거짓 짝은 원본 해독으로만 확인했고, 추적기는 구간 안 참조가 없다는 증명이 아닙니다.
  - (2) 993.2-1 의 "Darwin ppc 의 28 B 묶음은 틀 128" 은 근거 없는 예측이었습니다. 이 조각의 틀(104·112·120)에 맞춘 모형 104 + 8 B 올림(n)으로는 28 B 가 136 이고, 12 B 와 16 B 가 모두 120 입니다. 그러므로 120 은 12 B 국소를 하나로 정하지 못합니다.
  - (3) 993.1 의 `_kdp_machine_read_regs` 에 맛 1·2 가 0 을 돌려준다는 것을, `_kdp_machine_hostinfo` 에 "`hostinfo->cpu_type` 이 0 일 때만 옮김(`cpus_mask` 만 지움)" 을 적지 않았습니다.
  - (4) 993.2-4 는 `run991.sh` 꼴이 gnfsd 를 확인한다고 적었으나, `run991.sh` 에는 gnfsd 검사가 없습니다(LOCK 만, 7 행).
  - (5) 993.2-3 에 l1 이 `__TEXT,__const` 를 이름 없는 "함수"(`<section start>`)로 판정 목록에 넣는다는 것과, 사용자 고정 `__bss` 는 늘 미검증이라 이 꼴로는 OBJECT_MATCH 가 나올 수 없다는 것을 적지 않았습니다(`l1_sparc.py` 240–242·292–325 행).

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1 틀 모형: 0·8·12·16·28 B → 104·112·120·120·136 | `check_codex1.py` → `_check_codex1.out` c1 | ✅ 채택(내 오류 2) |
| 2–7 사실 스크립트 다시 돌림이 같음, 크기 16 개·합 1,348, 이웃, 부름, `_kdp_printf`·`_kdp_exception` 해독 | 내 `_facts.out`·`_calc.out`(내가 돌린 출력)과 같은 값; `_vol_check_set_poll` 끝 = T0 은 `_calc.out` 과 `_facts.out` 첫 행 | ✅ 사실 |
| 8 12 B 국소면 마지막 낱말이 [%fp+0] 으로 넘침(-24+28 = 4) | c8 | ✅ 사실(가설로 적음) |
| 9 120 은 12 B 국소를 정하지 못함; 다른 꼴도 가능 | c1(12·16 B 모두 120) | ✅ 채택: 되풀이 후보에 16 B 꼴을 둠 |
| 9' NeXT 2.7.2 로컬 선택에 `function.c`·백엔드 없음 | c9/24: 매니페스트 7 행(libgcc2 용 14 파일), 로컬 트리에 `varasm.c`·`function.c` 없음 | ✅ 사실 |
| 10 ack 조건(13·11), 11 두 static 모두 먼저 0 상수 복사 | `_facts.out` 80–210 행대(내 해독), `_calc.out` 열거 값 | ✅ 사실 |
| 12 read_regs 맛 1·2 는 0 을 돌려줌 | `_facts.out` 0xf0094610–0xf0094614(`st %o0,[%i3]; clr %i0`) | ✅ 채택(내 오류 3) |
| 13 write_regs 는 `*size` 를 쓰지 않음 | `_facts.out` 0xf0094620–0xf0094650 | ✅ 사실 |
| 14 hostinfo 는 `cpu_type` 이 0 일 때만 옮김 | `_facts.out` 0xf009469c–0xf00946a4(`ld [%i0+4]; cmp 0; bne`) | ✅ 채택(내 오류 3) |
| 15–16 panic·reboot·intr 부름 | `_facts.out` 0xf00946d8–0xf00947c8 | ✅ 사실 |
| 17 kdp 오프셋 맞음; `_facts.out` 의 `_kdp+2` 같은 주석은 틀림 | c17: kdp+22−2 = 0xf013c414, +2 = 0xf013c418; 주석은 `sethi` 추적의 낡은 값 | ✅ 사실(주석을 증거로 쓰지 않음) |
| 18–19 자료 25 B 는 예측, 앞 글 끝 0xf011287a, SCCS 구간 2 | `_facts.out` 자료 행, `_calc.out` | ✅ 사실(SCCS 범위 값은 codex 가 §962 기록에서 읽은 것; 계획에는 "구간 2 안" 만 씀, §990 기록 `data_sccs` [2] 로 확인) |
| 20 `__const` 352 = 76 + 4 + 272 | `_calc.out` | ✅ 사실 |
| 21 `__bss` 512 는 그럴듯하나 증명 아님 | `_factsd.out`·`_calc.out`; 원본에 기호 없음 | ✅ 채택: 가설로 적음 |
| 22 `_setconf` 짝은 거짓 | c22: 0xf00a7060 `be 0xf00a7080`, 0xf00a707c `sethi` 는 0xf00a7078 `b 0xf00a7110` 의 지연 칸 | ✅ 사실 |
| 23 엄격한 추적도 그 짝을 찍음 | c23 True | ✅ 채택(내 오류 1) |
| 24 같은 꼴 구조 상수는 GCC 2.7.2.3 `varasm.c` 에서 묶임 | 로컬에 `varasm.c` 없음(c24); 외부 URL 은 열지 않음 | ⚖️ 미확인: 가정하지 않고 바이트로 봄(계획 그대로) |
| 25 NeXT `nextstep.h` 는 구조 상수를 `.const` 로 보냄, `-fwritable-strings` 는 STRING_CST 만 | c25: `nextstep.h` 475–477·624–639·657–672 열람 | ✅ 사실 |
| 26 함수 안 static 은 `_이름.N` 국소 `__bss` | c26: `V992__L2_341__miniMon.o` `__bss` 기호 `_buf.22`·`_mm_line`, 원본 글 `static char buf[512];` | ✅ 사실 |
| 27–28 바탕 핀·경로·컴파일 깃발 | `_calc.out` 11–19 행; §992 의 `m3p992-cc.cmd` ledma 줄에 `-fwritable-strings`·`-g`·`-O2`·`-fno-omit-frame-pointer`(앞서 grep) | ✅ 사실 |
| 29–30 `gates` 에 넷째 구역, `__bss` 재배치 0, 빈 글은 명시 | `m4_sparc_rdm.py` 145–190·130–142 행 열람 | ✅ 채택: 고침 2 |
| 31 고정한 보통 `__TEXT,__const` 는 l1 이 바이트로 비교 | `l1_sparc.py` 209–212·244–289 행 열람 | ✅ 사실 |
| 32 `__const` 가 `<section start>` 함수로 나옴 | `l1_sparc.py` 292–325 행 | ✅ 채택(내 오류 5) |
| 33 사용자 고정 `__bss` 는 미검증 → OBJECT_MATCH 불가 | `l1_sparc.py` 240–242·326–337 행 | ✅ 채택(내 오류 5): 기대 판정은 bss 만 미검증 |
| 34 `want_places`·`compare_unit`·`judge`·R0 제거 등 | `m4_sparc_rdm.py` 241–279 행 열람 | ✅ 채택(도구 작업 목록) |
| 35 verify992 의 짝 재배치 형을 검사하지 않음 | c35: `verify992.py:214` `pair = rl[i + 1] if t in (2, 3)` | ✅ 채택: verify993 에서 짝 형(HI22 뒤 PAIR) 단정 |
| 36 `run991.sh` 에 gnfsd 검사 없음 | c36: LOCK 7 행만, gnfsd 0 회 | ✅ 채택(내 오류 4) |
| 37 비교 출력 경로를 따로 | `m4_sparc_lem.py:363`(같은 단정) | ✅ 사실(선례대로 `cmp-pNN.json`·`cmp-pNNb.json`) |
| 38 verify992 예측 38 / 40 | 내 실행 `_verify992-now.out` 38/40 | ✅ 사실 |
| 39 검증기 종료 상태가 BAD 를 반영하지 않음 | c39: `verify992.py` 에 `sys.exit` 없음 | ✅ 채택: verify993 은 BAD 가 있으면 1 로 끝냄 |
| 40 993.3 의 한계 적절 | 993.3 다시 읽음 | ✅ 사실 |

**993.2 고침**:
1. **후보 글**: 첫 가설은 그대로 12 B 국소(`kdp_exception_t aligned_pkt;`)입니다. 틀 120 이 16 B 꼴(예: `kdp_exception_t aligned_pkt; unsigned pad;` 따위)과 가르지 못하므로, 텍스트가 어긋나면 되풀이 후보로 둡니다. 함수 몸은 위 해독(고친 3)대로입니다.
2. **관문**: 구역 넷(`__TEXT,__text` 1,348·`__TEXT,__const` 352 보통·`__DATA,__data` 25–32 보통·`__DATA,__bss` 512 zero-fill). 정의: 텍스트 16(외부 14·국소 2), `__bss` 국소 하나(`_rdpPrintfBuf` 또는 `_rdpPrintfBuf.<수>`, 오프셋 0), `__data`·`__const` 정의 없음. `__data`·`__const`·`__bss` 재배치 0. `__data` 는 글 셋(0 "kdp panic: %s\n\0", 16 "\0", 24 "\0")을 명시해 `data_check` 로, `__const` 는 같은 검사로 352 B 가 원본과 같은지 봅니다.
3. **판정**: 기대 판정은 'text, data and const supported, bss unverified' 입니다. 조건은 다음과 같습니다.
   - l1 이유가 정확히 `['__DATA,__bss: unverified']` 입니다.
   - `__TEXT,__text` 함수 16 이 자리·범위대로이고, `_kdp_printf` 만 `MATCH_UNVERIFIED`(`__bss` 만 미검증)이며 나머지는 MATCH 입니다.
   - `__TEXT,__const` 의 `<section start>` 항목은 MATCH 입니다.
   - 자료·상수 검사와 stderr 가 깨끗합니다.
   - 'supported' 는 l1 이 OBJECT_MATCH 일 때만 쓰며, 이 꼴로는 나오지 않으리라 예측합니다.
4. **실기**: `run993.sh` 는 `run991.sh` 꼴에 `pgrep -c gnfsd` ≥ 1 검사를 더합니다.
5. **verify993**: 짝 재배치의 형을 단정하고, BAD 가 하나라도 있으면 종료 상태 1 로 끝냅니다. `__bss` 는 512 B 자리 가정으로만 평가합니다.

### 993.5 결과(2026-12-07; p01 에서 기대 판정, 실기는 컴파일만, 07 불변; 기록 `09_validation/reconstruction/m4-sparc-kdpm-993-20261207.json` 1d7684c7)
- **내 오류(먼저)**:
  - (1)–(5) 는 993.4 에 적었습니다.
  - (6) verify993 첫 판의 `__bss` 재배치 검사 이름에 "HI22/LO10 짝과 ldsb 의 LO10" 이라는 꼴을 확인 없이 적었습니다(검사는 개수와 범위만 봄). 객체를 열어 보니 HI22 0x18·LO10 0x1c·LO10 0x48 이었고, 검사 이름과 조건을 이 세 항목(주소·형)으로 고쳐 다시 돌렸습니다(고치기 전 `scratch/p993/verify993.py.bak-1`).
  - (7) 시험의 `original_ok` 음성 사례 `BSS` 첫 값 (0xf0131000, 0x300)을 그 구간에 기호가 있는지 보지 않고 골랐습니다. 돌리기 전에 (0xf012f1f0, 16)으로 바꿨고, 이 값에서 `original_ok` 가 거짓이 됨을 시험이 보입니다.
  - (8) 도구 첫 판의 `gates()` 에 쓰지 않는 줄(`nrel`) 하나가 있어 컴파일 확인 전에 지웠습니다.
- **도구** `10_tools/reconstruction/m4_sparc_kdpm.py`(10816386, 517 줄; rdm 과의 차이 `scratch/p993/kdpm-vs-rdm.diff` 565 줄), 시험 `test_m4_sparc_kdpm.py`(3c22a18a, 153 줄) **8 OK**(`scratch/p993/test_kdpm.out`).
- **후보** `scratch/p993/iter/p01/kdp_machdep.c`(386c79e5, 288 줄): 993.4 고친 1 의 첫 가설(12 B 국소) 그대로, 함수 차례는 원본대로, 정적 둘은 가칭 `kdp_getstate`·`kdp_setstate`, 함수 안 `static char rdpPrintfBuf[512]`.
- **스테이지** `m4p993-p01-stage` 920(= 919 + 1). **run** `m4p993-sparc-p01`(`scratch/p993/run993.sh` c359d30d; LOCK 없음, gnfsd 1): RUN 2 상태 `00 0 01 0`, 지문 pre = post = m3p992 post. 되풀이는 p01 한 번입니다.
- **비교**(두 번, `cmp-p01.json` = `cmp-p01b.json` 바이트째 같음, 출력도 같음):
  - 전역 검사 다섯 참, run_ok 참, stderr 비어 있음, 관문 모두 참.
  - 구역: `__text` 1,348(재배치 87)·`__bss` 512·`__const` 352·`__data` 25, 뒤 셋 재배치 0.
  - `__bss` 정의 `_rdpPrintfBuf.24`(국소, 0). COMMON 은 `_master_cpu` 하나(`kern/cpu_number.h:61` 의 잠정 정의, 원본 이름).
  - l1 NOT_MATCH, 이유 정확히 `['__DATA,__bss: unverified']`. 텍스트 16 함수 중 `_kdp_printf` 만 MATCH_UNVERIFIED(바이트 0·참조 차이 0), 나머지 15 와 `__const` 의 `<section start>` 는 MATCH. `__data`·`__const` 검사 참. `__bss` 참조 3.
  - **판정 'text, data and const supported, bss unverified'**(예측대로; 'supported' 아님).
- **독립 검증** `scratch/p993/verify993.py`(77de8f71, 238 줄; 짝 형 단정, BAD 면 종료 1) **27 / 27**(`_verify993.out`, 종료 0).
- **앞 검증기** verify992 본문 **38 / 40**(`scratch/p993/_verify992-after993.out`; 예측대로 "D327 last" 와 git 만 BAD, git 출력에 kdpm 새 파일 둘이 더해짐).
- **열린 것**: `_kdp_printf` 가 같은 파일인지, `__bss` 512 B 범위(가정), 정적·버퍼·파일 이름(가칭), 07 반영 시 머리말(Darwin ppc 와 가까운 글이면 APSL 고지, D233 선례)과 `__bss` 추론 판정의 꼴(CBI 근거). 07 반영은 사용자 결정이 있어야 합니다. 커밋 전입니다.

## 994. M4-SPARC-64 — D330 반영: kdp 조각을 SPARC 덮어쓰기 새 파일 `kdp_machdep.c` 로, 고지를 붙인 p02 탐침 뒤 267 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-07; 실기는 컴파일만, 07 본 트리 불변; §981 꼴에 m68k plans 530–531 의 `darwin01+authored` 고지 꼴)

### 994.1 사실(python; `scratch/p994/facts994.py` → `_facts.out`, 예측 셈 `scratch/p994/calc994.py` → `_calc.out`)
- **탐침 글 p01** `scratch/p993/iter/p01/kdp_machdep.c`: 386c79e5, 288 줄, 6,521 B, ASCII, 줄 끝 공백 없음, 모드 664이고, 기록 993 의 `source_sha256` 와 같습니다.
  - 머리 주석은 1–9 줄이고 10 줄은 빈 줄, 11 줄부터 `#import` 입니다.
  - 탐침 객체 `08_build/runs/m4p993-sparc-p01/out/P993p01__K__kdp.o` 5234bb4f: `__text` 1,348(재배치 87)·`__bss` 512·`__const` 352·`__data` 25(뒤 셋 재배치 0), stab 777, COMMON `_master_cpu`(8).
  - 탐침 로그: `-M` stdout 2,768 B, 컴파일 stdout 0 B, stderr 둘 0 B. 탐침 명령 `m4p993-sparc-p01.cmd` 4e869f8c, 지문 p01 post = m3p992 post 999e6571.
  - 기록 `m4-sparc-kdpm-993-20261207.json` 1d7684c7(plan 993, `['D329']`, p01, 'text, data and const supported, bss unverified', supported 거짓).
- **Darwin 글과의 거리**(difflib 비율, 공백을 접은 비지 않은 줄; `_facts.out`):
  - ppc 와: `kdp_printf` 0.941, `kdp_exception` 0.852, `kdp_exception_ack` 0.769, `kdp_machine_hostinfo` 1.0, `kdp_reboot` 1.0, `kdp_us_spin` 1.0, `kdp_panic` 0.824, `kdp_machine_write_regs` 0.75, `kdp_intr_enbl` 0.769, `kdp_flush_cache` 0.727, `kdp_machine_read_regs` 0.652, `kdp_intr_disbl` 0.615.
  - 07 i386 과: `kdp_en_send_pkt`·`kdp_en_recv_pkt` 1.0(이 프로젝트의 D016 글, i386 275·282 줄, 파일 da5772be).
  - 정적 둘(`kdp_getstate`·`kdp_setstate`)은 ppc 에 짝이 없고 i386 과 0.15 입니다(바이트에서 씀).
  - 따라서 이 글은 Darwin 0.1 글에서 왔다고 보아야 합니다. AGENTS.md 에 따라 07 에는 고지와 출처 기록이 함께 가야 하고, D030 예외(Darwin kernel/machdep 밖의 Darwin 전용 파일)는 해당하지 않습니다.
- **ppc 파일** `01_resources/upstream/darwin01/kernel/machdep/ppc/kdp_machdep.c`(4ddef70f, 592 줄):
  - 1–23 줄 APSL 고지(줄 끝 공백 5·13·21 줄), 24 줄 빈 줄, 25–42 줄 Apple 1997·NeXT 1994 고지와 이력, 43 줄은 공백 한 칸.
  - m68k 07 파일의 1–23 줄은 이 1–23 줄과 같고, 25 줄은 `/* Modified 2026-10-26: see 07_kernel/MODIFICATIONS.md */` 입니다(plans 530–531 꼴).
  - 함수 자리(유형 줄–닫는 괄호): `kdp_printf` 83–101, `kdp_exception` 104–142, `kdp_exception_ack` 144–168, `kdp_machine_read_regs` 223–250, `kdp_machine_write_regs` 303–327, `kdp_machine_hostinfo` 329–350, `kdp_panic` 352–360, `kdp_reboot` 363–367, `kdp_intr_disbl` 369–373, `kdp_intr_enbl` 375–379, `kdp_us_spin` 381–385, `kdp_flush_cache` 399–404. 차례는 `kdp_printf` 가 맨 앞입니다(원본 SPARC 차례와 같음; `_kdp_printf` 가 같은 파일이라는 단서이지 증명은 아님).
- **`__bss`**(§825 `zerofill_sparc.analyse`, 탐침 객체, 읽기만):
  - 참조 3(HI22 지역 1·LO10 지역 2), 문제 없음, scattered 없음.
  - 후보 [0xf0131268, 0xf0131468), 검사 일곱 참, 음성 검사 잡힘(`__TEXT,__text` 28 의 LO10).
  - 앞 후보 32 개(§981 의 31 + §981 R1 [0xf013179c, 0xf0131808))와 겹침 없음, 결론 `reference-inferred`.
  - 이웃: 아래 `V815__L2_373__vol.o` [0xf0131250, 0xf0131268)(정확히 맞닿음; 텍스트 왼쪽 이웃 `_vol_check_set_poll` 도 vol), 위 `V964__S4_020__machdep.o` [0xf0131498, 0xf013149c).
  - 바탕 run `m3p992-cc` 에서 `__bss` 가 비지 않은 객체 32 개 = 앞 후보 32 개(빠짐·남음 없음).
- **07 자리**: `07_kernel/v183.34/sparc/src/machdep/sparc/kdp_machdep.c` 는 없고, common 덮어쓰기·07 본 트리의 `src/machdep/sparc/kdp_machdep.c` 도 없습니다. 디렉터리에는 19 개가 있습니다. `kdp_machdep|rdpPrintfBuf` grep 은 07 SPARC·common 덮어쓰기에서 0 건, `m3p992-stage/src/machdep/sparc` 에 kdp 파일 없음, README 에 `kdp` 0 번, PROVENANCE 의 kdp_machdep 행은 i386·m68k 둘뿐입니다.
- **바탕 run** `m3p992-cc`: RUN 532·EXPECT 267, 마지막 `V992__S4_035__ledma.o`, cmd 850fc7be, 주석 줄 1, `kdp_machdep` 0 번. DONE `m3p992-cc 532`, FAILED 없음.
- **스테이지** `m3p992-stage`: 919, `replaced` 73·`added` 37, 사전 검사 6, manifest 2a292e45. **관문** 81(plan 992).
- **`stage_sparc.py`** 4,081 줄(e1eca901), `SPARC_C` 76(끝 `ledma.c` 992), 허용 계획 68.
  - 바뀔 옛 줄 다섯: 361(`SPARC_C` 끝), 2436(`ts`), 2437(`pre`), 3876(관문 사슬 끝), 4064(허용 계획).
  - 더할 자리: 머리 설명 237 줄(§992 문단 끝) 뒤, `LE992` 끝 줄 뒤, `def cmd_cmd` 3735 줄 앞(`precheck_992` 뒤).
  - 시험 파일 4,482 줄(f4d530e3), 시험 91.
- **문서**: PROVENANCE 1,374 행(4cfed063), MODIFICATIONS 909 줄(000ecd65), README 줄바꿈 60·항목 61(291621ad; 46 번째 항목 끝이 §992 문장 "`--plan 992` 부터 스테이징됩니다.").
- **M4 장부** 449(OBJECT_MATCH 424·CBI 25; 기록 992 b8b066dd).
- **아직 없는 것**: `m3p994-cc`·`m3p994-stage`·`08_build/artifacts/m3p994`·LOCK·`scratch/p993/iter/p02`·`m4p993-sparc-p02`·새 도구 `m4_sparc_kdpadopt.py`·`06_reconstruction/evidence/sparc-kdp_machdep.diff`. Git HEAD `1711ef1c6`.
- **앞 검증기 기준점**(D246): `scratch/p993/_verify993.out` 27 / 27.
- **예측 셈**(python; `_calc.out`):
  - 스테이지 920·`added` 38·사전 검사 3, 관문 82(새 `sparc992`).
  - RUN 534·EXPECT 268(새 줄 자리 532–533), 새 열쇠 S4_036.
  - 장부 463 = OBJECT_MATCH 424 + CBI 39(외부 이름 14 모두 CBI, 이름 없는 정적 둘은 주소로).
  - `SPARC_C` 77, 허용 계획 69, 시험 92, 회귀 108, PROVENANCE 1,375·MODIFICATIONS 910.
  - README 앞 토큰 54(§992 의 51 + §992 새 셋, 지금 모두 한 번씩)·새 토큰 둘(새 경로·`--plan 994`, 지금 0 번).

### 994.2 방법(§981 꼴, 단위 하나; 고지 글은 먼저 p02 로 탐침; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_kdpadopt.py`)
1. **p02 글**(`scratch/p994/make_p02.py` → `scratch/p993/iter/p02/kdp_machdep.c`; 단정 먼저, 쓰기 마지막):
   - ppc 1–23 줄(줄 끝 공백 그대로), 빈 줄, `/* Modified 2026-12-07: see 07_kernel/MODIFICATIONS.md */`, 빈 줄, ppc 25–42 줄, 빈 줄, 새 SPARC 주석 블록, 그다음 p01 의 10–288 줄을 바이트 그대로 붙입니다.
   - 새 주석 블록은 p01 머리 주석을 바로잡아 씁니다. 원본 구간, 함수 몸이 원본 바이트와 맞는 곳에서 Darwin ppc 글과 07 i386 의 D016 감싸개를 따른다는 것, 정적 둘·SPARC 흐름(상태 복사, 플레이버, spl·캐시 호출)은 바이트에서 썼다는 것, 이름이 가칭이라는 것을 적습니다.
   - 단정: p02 의 끝 279 줄 = p01 의 10–288 줄, 고지 두 덩이 = ppc 의 해당 줄, ASCII.
2. **p02 탐침**(§993 도구를 바꾸지 않고 되풀이 02 로): `m4_sparc_kdpm.py stage 02`·`cmd 02`, `scratch/p993/run993.sh 02`(LOCK·gnfsd 검사), `compare 02` 두 번(`scratch/p994/cmp-p02.json`·`cmp-p02b.json`, 바이트째 같아야 함).
   - 기대: 판정 'text, data and const supported, bss unverified'(p01 과 같음). 코드 뷰(`m4_sparc_ckd.obj_view`)가 p01 탐침 객체와 같고, `-M` 로그 00 이 p01 것과 바이트째 같음(머리 주석만 바뀌므로 줄 번호가 담긴 stab 만 다를 것으로 예측).
   - 같으면 기록 `09_validation/reconstruction/m4-sparc-kdpm-993p02-20261207.json`(도구가 쓰는 plan 993·`['D329']`·p02 칸은 그대로 두고, D330 아래 돌렸음을 이 계획에 적음).
   - 다르면 멈추고 보고합니다(고지 글을 되풀이로 고치지 않음).
3. **07 기록**(`scratch/p994/write994.py`; 단정 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 = p02 바이트 그대로(모드 644).
   - PROVENANCE 한 행(7 칸) `darwin01+authored`:
     - 판: `kernel-1.tar.gz` sha256 0c19…; 감싸개 둘은 `07_kernel/src/machdep/i386/kdp_machdep.c`(이 프로젝트, D016, da5772be…, 275·282 줄); D024·D237·D329·D330.
     - 원래 경로: ppc 1–23(APSL 고지)·25–42(Apple/NeXT 고지)와 위 함수 자리(원본 바이트와 맞는 곳).
     - 고지 칸: `07_kernel/LICENSES/APSL-1.0.txt`; 파일에 APSL 고지와 Apple/NeXT 고지를 둠; 고지 판단은 사용자의 것.
     - 바뀐 것: 함수마다 출처(ppc·i386 D016·바이트), SPARC 쪽 차이(예외 국소 12 B, ack 의 `KDP_SUSPEND`, SPARC 플레이버, spl·`vac_flushall`·`en_reset`·`debugger_le_init`), 원본 범위, `__bss` CODE+BSS_INFERRED(참조 3, `reference-inferred`), COMMON `_master_cpu`, 이름·자리 가칭, `_kdp_printf` 소속 미정(ppc 단서), 파일 SHA.
     - 근거 칸: 기록 셋(§993 p01·§993 p02·§994).
   - MODIFICATIONS 한 행(`| 2026-12-07 | `, `plan 994 (D329, D330)`, 근거 칸 기록과 `06_reconstruction/evidence/sparc-kdp_machdep.diff`).
   - 근거 차이 `06_reconstruction/evidence/sparc-kdp_machdep.diff`: `diff -u` 로 ppc 파일 → 07 SPARC 파일(이름표는 두 경로, 시각 없음; x86-kdp_machdep.diff 처럼 Darwin 파일과 맞댐).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 60 그대로; 새 경로·`--plan 994` 각 한 번; 앞 토큰 54 개는 쓰지 않음).
4. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯):
   - 머리 설명 §994 문단, `SPARC_C` 한 항목(994).
   - 상수 `STAGE_992`·`STAGE_992_SHA`(2a292e45…)·`KDP994 = {경로: SHA}`.
   - `precheck_994`(`precheck_992` 꼴, 항목 1 × 3 = 3).
   - 사슬 `ts`·`pre`(맨 앞), 관문 `(992, STAGE_992)`(82, 새 `sparc992`, 조건 `PLAN >= 994`), 허용 계획 994.
   - 시험 `test_precheck_994`(91 → 92; `test_precheck_992` 를 옮겨 파일 하나와 사전 검사 3 을 봄, 변형 글은 07 글에서 한 번만 나오는 줄을 python 으로 골라 씀).
   - 고치기 스크립트 `scratch/p994/edit_stage994.py` 는 difflib 로 바뀐 옛 줄이 [361, 2436, 2437, 3876, 4064] 임을 단정합니다.
5. **스테이지** `m3p994-stage` 예측 920·`replaced` 73·`added` 38, 사전 검사 3. 바탕 `m3p992-stage` 와 비교해 새 경로 하나만 더해지고 나머지는 같아야 합니다. **관문** 82.
6. **명령** `m3p994-cc`:
   - `m3p992-cc` 줄(`V992__` → `V994__`, 출력 낱말만) 다음에 p02 탐침의 두 줄을 붙입니다. `-M` 은 그대로이고, 컴파일 줄은 출력만 `P993p02__K__kdp.o` → `V994__S4_036__kdp.o` 로 바꿉니다.
   - 탐침 줄은 `m4_sparc_kdpm.commands('02')` 로 만들고, 얼린 `m4p993-sparc-p02.cmd` 와 같음을 단정합니다. RUN 534·EXPECT 268.
7. **실기** `scratch/p994/run994.sh`(`run992.sh` 꼴에 `pgrep -c gnfsd` ≥ 1 검사를 더함; 바꿀 자리는 diff 로 확인). 지문 기준 `08_build/artifacts/m4p993/p02-tools-post.txt`.
8. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-kdp-adopt-20261207.json`):
   - 새 도구는 `m4_sparc_rsadopt.py`(단위 하나 + `__bss`)를 바탕으로 바탕 run·스테이지는 §992 것으로, 판정은 `m4_sparc_kdpm` 것(`original_ok`·`gates`·`data_check_k`·`const_check`·`want_places`·`judge`)으로 씁니다. 차이는 `scratch/p994/kdpadopt-vs-rsadopt.diff` 로 남기고 앞 도구는 바꾸지 않습니다.
   - 267 객체가 `m3p992-cc` 와 파일째 같고, 명령 0–531 의 상태·로그가 같아야 합니다.
   - 새 객체:
     - 코드 뷰가 p02 탐침 객체와 같고 p01 탐침 객체와도 같아야 합니다(판정 조건; 파일째 같음과 stab 은 기록만).
     - `-M`·컴파일 로그가 p02 탐침 로그 00·01 과 바이트째 같고 stderr 는 비어야 합니다.
     - kdpm 판정으로 'text, data and const supported, bss unverified'(`supported` 거짓·`bss_only_unverified` 참·`text_data_supported` 참).
     - `__bss` 는 `zerofill_sparc.analyse`(바꾸지 않음) → 앞 후보 32 와의 겹침(`m5_sparc_minimon.overlaps`) → `zerofill_sparc.conclude`. 후보 [0xf0131268, 0xf0131468), 검사 일곱 참, 음성 검사 잡힘, 겹침 없음, `reference-inferred` 가 모두 성립할 때만 CODE+BSS_INFERRED 입니다.
     - 바탕 run 에서 `__bss` 가 비지 않은 객체 32 개가 앞 후보 32 개와 같아야 합니다(`bss_set_ok`).
     - 단위 판정은 §981 의 K2 꼴(위 상태·bss 분류·코드·로그·상태 0)에 `const` 검사 참을 더합니다.
   - 07 파일(= p02 바이트), PROVENANCE·MODIFICATIONS 각 한 행, README 문장, D329·D330 행, 근거 차이 파일(지금 다시 만든 것과 같음), 스테이지·관문을 봅니다.
   - **M4 장부** 449 → 463(OBJECT_MATCH 424·CBI 39; 이름 없는 정적 둘 0xf009444c·0xf009450c 는 주소로 따로).
9. **시험·회귀·검증**
   - **시험** `test_m4_sparc_kdpadopt.py`(§981 시험 꼴; 음성 사례 포함, 특히 단위 판정의 조합과 `bss_classify`).
   - **회귀**: 107 + §992 반영 비교 = 108. `scratch/p992/regress.py` 를 `scratch/p994/regress.py` 로 옮기고, 새 일 `('m4_sparc_leadopt.py', 'compare', 992)`, 기준 `scratch/p992/re%d.json`(992 는 기록과 비교). plan 925 예외는 §992 처럼(문서 넷이 §992 기준과 다르고 지금 파일과 같음) 둡니다. 도구 칸 차이는 `stage_sparc.py` 만 허용하고, `ALL True 108` 이 아니면 종료 1 입니다.
   - **독립 검증** `scratch/p994/verify994.py`: verify993 의 Mach-O 읽기·재배치 평가를 옮기고 프로젝트 도구는 쓰지 않습니다. 반영 객체의 텍스트를 원본 자리에서 풀고, `__bss` 자리는 HI22/LO10 마다 d = 원본 값 − 객체 값으로 풀어 하나인지 봅니다. 문서·고지 줄(ppc 와 바이트 비교)·스테이지·관문·명령·바탕 객체·로그·기록·장부를 보고, BAD 가 있으면 종료 1 입니다.
   - **앞 검증기**(D246) verify993 본문 예측: "DECISIONS: one D329 row, last"(D330 이 더해짐)와 git(07 에 새 파일·문서, 10_tools 에 새 도구 둘·`stage_sparc.py` 변경)이 BAD, **25 / 27**. 기록 993·탐침 run p01·`m3p992-stage` 는 바뀌지 않으므로 나머지는 참으로 남는다고 봅니다(실행으로 확인).

### 994.3 하지 않는 것
링크·부팅·커밋은 하지 않습니다. p01·p02 의 함수 몸은 한 바이트도 바꾸지 않습니다. 앞 기록·도구·검증기(`m4_sparc_kdpm.py`·`m4_sparc_rsadopt.py`·`m4_sparc_leadopt.py`·`zerofill_sparc.py` 포함)는 바꾸지 않습니다. p02 가 p01 과 코드가 다르면 반영하지 않고 멈춥니다.

### 994.4 codex 교차검토(gpt-6.1-sol, 읽기 전용, 994.1–994.3 코딩 전) 판정과 계획 고침
**내 오류(먼저)**: (1) 994.1 에서 정적 둘이 "ppc 에 짝이 없다" 고 적었습니다. 이름이 같은 짝이 없을 뿐이고, ppc 에는 같은 꼴(0 복합 리터럴로 지운 뒤 필드 복사)의 `kdp_getintegerstate`(170–221)·`kdp_setintegerstate`(252–301)가 있습니다. ppc 의 set 쪽은 `*state` 를 지우지 않으며, SPARC 원본은 지웁니다(바이트). (2) 994.2-9 의 회귀 예외를 plan 925 만 적었는데, `scratch/p992/regress.py` 에는 plan 929 예외(103–108 줄)도 있습니다. (3) D330 을 이미 적었으므로 verify993 본문은 지금 26/27 입니다(아래 32).

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1–4, 6, 10–14 사실·SHA·수·줄 번호 | `facts994.py`·`calc994.py` 다시 돌려 `_facts.out`·`_calc.out` 과 `cmp` 같음(`_facts2.out`) | ✅사실 |
| 5 정적 둘의 ppc 짝 | ppc 170–200·252–264 줄 열람 | ✅채택(내 오류 1; PROVENANCE 에 두 함수의 자리를 꼴의 출처로 적음) |
| 7 독립 bss 풀이 [0xf0131268, 0xf0131468) | 내 `zerofill_sparc` 출력과 같은 범위이나 codex 의 독립 풀이 자체는 돌리지 않음 | ⚖️ verify994 에서 HI22/LO10 독립 풀이로 확인 |
| 8–9 검사 일곱·음성·겹침 없음·앞 후보 32 | `_facts.out`(내 실행) | ✅사실 |
| 15–17 RUN 534·EXPECT 268·532–533·장부 463·`V994__S4_036__kdp.o` | `_calc.out`, `m4_sparc_kdpm.py` `out()`(내가 쓴 줄) | ✅사실 |
| 18 스테이지 꼴은 선례와 같음 | `edit_stage992.py`(이 세션 열람) | ✅사실 |
| 19 새 도구의 고정값을 명시 | `m4_sparc_rsadopt.py:219-238` 열람 | ✅채택(아래 고침 2) |
| 20 kdpm 서명(단위 인수 없음, `const_ok`) | grep: `m4_sparc_kdpm.py:108,211,215`, `m4_sparc_rdm.py:145,241,245` | ✅채택 |
| 21 D329 상태 글은 `사용자 확정(권장안 위임)` | `m4_sparc_rsadopt.py:386-389`, DECISIONS 마지막 두 행 | ✅채택 |
| 22 p01 코드 같음을 따로 받아들임 조건으로, 음성 시험 | `m4_sparc_rsadopt.py:128-135` | ✅채택 |
| 23 PROVENANCE 검사를 새 꼴(`darwin01+authored`, 기록 셋)로, 고지 바이트·차이 파일 검사를 받아들임 열쇠로 | `m4_sparc_rsadopt.py:378-381` | ✅채택 |
| 24 회귀 출력 `scratch/p994/re%d.json`, 기준 둘을 `scratch/p992`, 929 예외 유지 | `scratch/p992/regress.py:90,98,103-109`(grep) | ✅채택(내 오류 2) |
| 25–26 고지 꼴과 ppc 1–23·25–42 | ppc 1–44 줄(`_facts.out` 의 24·43 줄 값), m68k 07 1–23 = ppc 1–23(`_facts.out`) | ✅사실 |
| 27–29 kdpm 되풀이 02 경로와 `-M` 명령 같음 | `m4_sparc_kdpm.py:72-101`(내가 쓴 줄), p01 `-M` 로그 내용(객체 이름·원본 경로만) | ✅사실(로그 같음은 실행으로 확인) |
| 30 줄 번호 의존 없음(`MACH_ASSERT` 0) | grep: p01 에 `__LINE__`·`assert` 없음, `generated/mach_assert.h:1` `#define MACH_ASSERT 0` | ✅사실 |
| 31 p02 기록의 물려받은 "structure only" 글 | `m4_sparc_kdpm.py:7,488` grep | ✅채택(반영 기록 `limits` 에 바로잡는 글) |
| 32 verify993 지금 26/27, 반영 뒤 25/27 | 내 실행 `scratch/p994/_verify993-now.out`(종료 1, D329 last 만 BAD) | ✅사실(내 오류 3) |
| 33 기존 파일 위험은 있는 경로 거부로 막힘 | `m4_sparc_kdpm.py` `assert not os.path.exists`(내가 쓴 줄), `run993.sh:10` | ✅사실 |

**994.2 고침**:
1. **PROVENANCE**: 원래 경로 칸에 ppc 170–221·252–301(정적 둘의 꼴)을 더하고, SPARC 필드와 set 쪽의 지우기는 바이트에서 왔다고 적습니다.
2. **새 도구 고정값**: 기록 993(p01)·p02 기록·p01/p02 탐침 객체·두 탐침 명령·지문 기준·기록 923·964·981(앞 후보)·기록 992(장부·바탕)를 SHA 로 고정합니다. p02 값은 p02 탐침이 성공한 뒤 넣습니다.
3. **판정 호출**은 kdpm 서명대로(`gates(ob, syms, original_names, image_names)`, `want_places()`, `judge(..., global_ok, data_ok, const_ok, stderr_empty, bss_relocs)`) 씁니다.
4. **`decision_ok`**: D329 `| D329 | 사용자 확정(권장안 위임) |` 와 D330 `| D330 | 사용자 확정 |` 이 각 한 번, D330 에 "kdp 07 반영 계획 (Recommended)" 이 있어야 합니다.
5. **`unit_ok`**: p02 코드 같음과 p01 코드 같음을 따로, 그리고 `const` 검사 참을 요구합니다. 시험에 각 음성 사례를 둡니다.
6. **받아들임 열쇠**에 `notice_ok`(07 1–23 줄 = ppc 1–23, 27–44 줄 = ppc 25–42, 25 줄 = Modified 줄)와 `evidence_diff_ok`(근거 차이 파일 = 지금 다시 만든 것)를 더합니다. `provenance_ok` 는 `darwin01+authored`·7 칸·파일 SHA·근거 기록 셋을 봅니다.
7. **회귀**: 출력 `scratch/p994/re%d.json`, 기준 `scratch/p992/re925.json`·`scratch/p992/re%d.json`, plan 929 예외는 그대로 둡니다.
8. **반영 기록 `limits`**: p02 기록이 물려받은 "read for structure only" 글은 §993 도구의 고정 글이고, D330 판단으로는 함수 몸이 Darwin ppc 글을 따른다고 적습니다.
9. **verify993 예측**은 그대로 25/27 입니다(지금 26/27).

### 994.5 결과(2026-12-07; 받아들임, 실기는 컴파일만; 기록 `09_validation/reconstruction/m4-sparc-kdp-adopt-20261207.json` 559d3c9a)
- **내 오류(먼저)**:
  - (1)–(3) 은 994.4 에 적었습니다.
  - (4) D330 행을 처음에 칸 넷(끝에 `| §994 |`)으로 적었습니다. 앞 행들은 칸 셋이라 바로 그 칸을 지웠습니다(보존본 `scratch/p994/DECISIONS.md.bak-d330`).
  - (5) `write994.py` 첫 실행이 PROVENANCE 글 안의 `"kdp panic: %s\n"` 와 `%` 서식이 부딪혀 멈췄습니다. 단정 단계라 아무것도 쓰지 않았고, `%%` 로 고쳐 다시 돌렸습니다.
  - (6) `run994.sh` 를 만드는 python 이 `scratch/p992` 를 한 번으로 셈(실제 두 번)해 쓰기 전에 멈췄습니다. 다시 만들 때 `m3p992` → `m3p994` 바꾸기가 머리 줄의 "267 m3p992-cc objects" 까지 바꿨고, 그 한 줄을 바로 되돌렸습니다(실행 전).
- **p02**(`scratch/p994/make_p02.py`): `scratch/p993/iter/p02/kdp_machdep.c` a4ca40f7(336 줄, 8,518 B, ASCII, 줄 끝 공백은 ppc 고지의 5·13·21 줄). 끝 279 줄 + 빈 줄 = p01 10–288 줄.
- **p02 탐침**(§993 도구 그대로; run `m4p993-sparc-p02`, 상태 `00 0 01 0`, 지문 pre = post = m3p992 post): 비교 두 번 바이트째 같음(`scratch/p994/cmp-p02.json` = `cmp-p02b.json`).
  - 판정 'text, data and const supported, bss unverified'(p01 과 같음).
  - 객체 b3d287e3, 코드 뷰 = p01 객체, 파일은 다름(stab 777 = 777 가운데 209 개 다름, 줄 번호). 로그 00·01 의 stdout·stderr 가 p01 과 바이트째 같습니다.
  - 기록 `09_validation/reconstruction/m4-sparc-kdpm-993p02-20261207.json` 4b6fe1a9.
- **07 기록**(`scratch/p994/write994.py`; 보존본 `scratch/p994/*.before994`):
  - 새 파일 `07_kernel/v183.34/sparc/src/machdep/sparc/kdp_machdep.c` = p02 바이트 그대로(a4ca40f7, 모드 644).
  - PROVENANCE 1,374 → 1,375(f8d61b7d; `darwin01+authored`), MODIFICATIONS 909 → 910(561216dc), README 46 번째 항목에 한 문장(a675033c, 줄바꿈 60).
  - 근거 차이 `06_reconstruction/evidence/sparc-kdp_machdep.diff`(b74d8ac7, 669 줄).
- **`stage_sparc.py`**(`scratch/p994/edit_stage994.py`; 바뀐 옛 줄 [361, 2436, 2437, 3876, 4064] 단정): 4,081 → 4,106 줄(bea3cb45), 시험 4,555 줄(4f7e0677) 92 OK(`scratch/p994/test_stage.out`).
- **스테이지·관문**: `m3p994-stage` 920·`replaced` 73·`added` 38·사전 검사 3/3(manifest beb1a839). 관문 82 모두 참(새 `sparc992`).
- **run** `m3p994-cc`(`scratch/p994/run994.sh` cde3f146, cmd 59a4b583): RUN 534 상태 모두 0, DONE 534, FAILED 없음, 지문 pre = post = p02 post.
- **반영 비교**(새 도구 `m4_sparc_kdpadopt.py` e8b773dc 458 줄, rsadopt 와의 차이 `scratch/p994/kdpadopt-vs-rsadopt.diff` 478 줄; 시험 `test_m4_sparc_kdpadopt.py` e6229a25 8 OK): 두 번 바이트째 같음(`scratch/p994/cmp1.json` = `cmp2.json`).
  - 받아들임 열쇠 13 개 모두 참, **accepted**.
  - 267 객체가 `m3p992-cc` 와 파일째 같고, 명령 0–531 의 상태·로그가 같습니다. `bss_set` 32 = 32.
  - 새 객체 `V994__S4_036__kdp.o` b3d287e3 = p02 탐침 객체(파일째), 코드 뷰 = p01, 로그 = p02 탐침, stderr 없음. 판정 'text, data and const supported, bss unverified', L1 이유 `__DATA,__bss: unverified` 하나, 자료·상수 검사 참.
  - `__bss` [0xf0131268, 0xf0131468), 참조 3(HI22 1·LO10 2), 검사 일곱 참, 음성 잡힘, 겹침 없음, `reference-inferred` → **CODE+BSS_INFERRED**.
  - **M4 장부 463 = OBJECT_MATCH 424 + CBI 39**(이름 14 개 CBI; 이름 없는 정적 0xf009444c·0xf009450c 는 주소로).
- **회귀** `scratch/p994/regress.py`(90aa7421): **ALL True 108**(새 일 992 는 기록과 같고 도구 차이는 `stage_sparc.py` 만; plan 925·929 예외는 예측대로).
- **독립 검증** `scratch/p994/verify994.py`(ee6f8ef8, 320 줄): **36 / 36**(`_verify994.out`). `__bss` 시작을 HI22/LO10 필드에서 따로 풀어 하나이고 B0 와 같음을 확인했습니다.
- **앞 검증기** verify993 본문 **25 / 27**(`scratch/p994/_verify993-after994.out`; 예측대로 "D329 last" 와 git 만 BAD).
- **열린 것**: `_kdp_printf` 소속(ppc 단서), `__bss` 범위(참조 추론), 정적·버퍼·파일 이름(가칭), COMMON `_master_cpu` 의 주인. §993–§994·D329–D330 은 커밋 전입니다(STATUS 는 커밋 때 고침).

## 995. M4-SPARC-65 — D332: sparc-354 조각(`_cninit`…`_dmaintr` 9 항목)의 바이트 탐침, 한 파일·두 파일·`cons.c` 덧붙임 꼴(코딩 전 계획, 2026-12-08; 07 불변, 실기는 컴파일만; §991 꼴)

### 995.1 사실(python; `scratch/p995/facts995.py` → `_facts.out`, `facts995b.py` → `_factsb.out`, `facts995c.py`, 셈 `calc995.py` → `_calc.out`)
- **텍스트** [0xf00b1c0c, 0xf00b2388) 1,916 B, 이름 있는 외부 항목 9 개, 이름 없는 항목 없음(크기 합 = 1,916):
  - 콘솔 쪽 [0xf00b1c0c, 0xf00b20d4) 1,224 B: `_cninit` 132, `_consconfig` 692, `_findcons` 260, `_set_keyclick` 140.
  - dma 쪽 [0xf00b20d4, 0xf00b2388) 692 B: `_dmaidentify` 60, `_dmaattach` 336, `_dma_alloc` 176, `_dma_free` 108, `_dmaintr` 12.
  - 앞은 받아들인 `cons.c`(§950, sparc-353; `_cnopen` 0xf00b1870 … `_cnputc` 0xf00b1bf0 28 B, 끝이 바로 0xf00b1c0c), 뒤는 받아들인 `mem.c` 의 `_mmread`(0xf00b2388).
  - 부름: `_cninit` ← `_configure+28`, `_consconfig` ← `_cninit`, `_set_keyclick` ← `_consconfig` 두 곳, `_findcons` 는 `_consconfig` 안의 `sethi/or` 주소(두 곳, `_walk_devs` 의 인자)로만, `_dma_alloc`·`_dma_free` ← `_esp_attach`, `_dmaidentify`·`_dmaattach` 는 `_dma_ops` 의 포인터 낱말로만, `_dmaintr` 는 `_dmaattach` 안의 주소(`_addintr` 인자)로만 가리켜집니다.
- **해독 요지**(`_facts.out`; 원본 바이트에서 읽음, 참조 글 없음):
  - `_cninit`: `cons_tp = &cons`; `kbddev`·`mousedev`·`fbdev` 에 −1(반낱말); `consconfig()`; `(rconsdev & 0x7f) != 2` 이면 `cons_tp = &zs_tty[rconsdev & 0x7f]`(136 B 원소) 뒤 `memcpy(&cons, cons_tp, 136)`; 끝에 `cons_tp->t_dev = rconsdev`(+0x38).
  - `_consconfig`: 국소 `char[256]`(%fp−0x118)과 12 B 묶음(%fp−0x18: int −1, 반낱말 −1, 포인터 0). prom 함수(`_prom_stdin_stdout_equivalence`·`_prom_get_stdin_dev_name`·`_prom_get_stdin_unit`·`_prom_get_stdin_subunit`·`_prom_stdin_is_keyboard`)와 `strcmp("zs", buf)` 로 `rconsdev` 또는 `kbddev` 에 `0x2600 | (unit*2 + ((*sub − 'a') & 1))` 를 둠; `rconsdev != 0` 이면 `kbddev = consdev = rconsdev`, `walk_devs(top_devinfo, findcons, &묶음)`, `options_devinfo = 묶음.options`, `set_keyclick(…)` 뒤 돌아감. 아니면 `kbddev != -1` 일 때 `zsgetspeed(kbddev)`, 같은 `walk_devs`·`set_keyclick`, 묶음의 keyboard 값으로 `mousedev`·`kbddev` 채움, `kbddev == -1` 이면 `panic("no keyboard found")`, `kbddevopen = 0`, `fbdev == -1` 이면 `fbdev = 묶음.fb`, 끝에 `rconsdev = consdev = (kbddev & 0xff) | 0xc00`.
  - `_findcons(devi, 묶음)`: 이름 "options" → `묶음.options = devi`; `devi+32 == 0` 이면 돌아감; `strncmp(name, "zs", 2) == 0` 이면 `getprop(devi+40, "keyboard", 0)` 이 0 이 아니거나 `getprop(devi+40, "flags", 0) & 0x100` 이면 `묶음.kbd = devi+44`; 아니면 정적 반낱말(0xf011d17a, 처음 −1)이 −1 이고 `prom_stdout_is_framebuffer()` 이면 `path_to_devi(prom_stdoutpath())` 가 0 이 아닐 때 `finddev(0x63, 그것)` 을 그 정적에 두고, 정적이 −1 이 아니면 `묶음.fb` 에 둠.
  - `_set_keyclick(devi)`: `devi == 0` 이면 돌아감; `len = getproplen(devi+40, s)` 가 0 이하이면 `printf("No \"%s\" property\n", s)`; 아니면 `p = getlongprop(devi+40, s)`, `p` 가 0 이 아니면 `strcmp(p, "true") == 0` 일 때 `keyclick = 1`, `kfree(p, len)`. 세 부름의 `s` 가 같은 주소(0xf011d1a8 "keyboard-click?" 하나)이므로 글에서는 변수 하나(`-fwritable-strings` 는 같은 글을 묶지 않음: "zs" 가 세 번 따로 있음).
  - dma 쪽: 받아들인 `espdma.c`(§968, 프로젝트 저작) 와 같은 꼴입니다. `_dmaidentify`(이름 "dma", `ndma_map++`), `_dmaattach`(정적 `char` 단위 0xf011d214, 글 넷 "dma%d: …"), `_dmaintr` `return 0`. 더해 `_dma_alloc(bustype, addr)`: `dma_map[0..ndma_map)` 가운데 `dm_alive` 이고 `dm_bustype == bustype` 이며 `dm_addr / 0x2000000 == addr / 0x2000000`(부호 있는 나눗셈) 인 첫 것의 `dm_alive = 0` 뒤 `dm_regs` 를 돌려줌(없으면 0). `_dma_free(regs)`: `dm_alive == 0` 이고 `dm_regs == regs` 인 첫 것의 `dm_alive = 1`.
- **자료** `__data` [0xf011d158, 0xf011d2a0) 328 B(SCCS 구간 9 안; 앞 `_nchrdev` 0xf011d154 4 B, 뒤 `_av_opstab` 0xf011d2a0):
  - 콘솔 쪽 [0xf011d158, 0xf011d1d5) 125 B(8 B 맞춤 자리까지 0 셋): "zs"·"zs"·"no keyboard found"·(정적 반낱말 0xf011d17a = −1)·"options"·"zs"·"keyboard"·"flags"·"keyboard-click?"·"No \"%s\" property\n"·"true". 기호 없음.
  - dma 쪽 [0xf011d1d8, 0xf011d2a0) 200 B: `_ndma_map` 0xf011d1d8 = 0, `_dma_ops` 0xf011d1dc = 13 낱말(1, `_dmaidentify`, `_dmaattach`, 0 × 10), +52 = 0xf011d210 "dma", (정적 `char` 0xf011d214 = 0), 글 넷(0xf011d218·240·258·280).
  - 0 아닌 낱말 61, 텍스트 포인터 낱말 둘(0xf011d1e0·e4). `_av_opstab`+0x3c(0xf011d2dc) 가 `_dma_ops` 를 가리킴(밖 참조).
  - 남의 자료: `_kbddev` 0xf0120e24·`_kbddevopen` 0xf0120e28(SCCS 구간 12, `_kbd_overflow_msg` 옆; 이 조각 밖 자료)는 외부 참조입니다.
- **`__common` 참조**: `_cons`·`_cons_tp`(받아들인 `cons.c` 의 정의), `_zs_tty`, `_mousedev`, `_fbdev`, `_rconsdev`, `_consdev`, `_top_devinfo`, `_options_devinfo`, `_keyclick`, `_dma_map`. `__bss`·`__const` 참조 없음.
- **파일 나눔 단서**: 콘솔 쪽 자료 끝(0xf011d1d5) 뒤 4 B 맞춤도 8 B 맞춤도 0xf011d1d8 이라 한 객체·두 객체를 바이트 배치로 가를 수 없습니다. 받아들인 `cons.o` 는 `__data` 가 없어(`__text` 924 B 만) 콘솔 쪽이 `cons.c` 끝에 붙은 꼴도 같은 배치입니다. 텍스트 절 맞춤은 4 B(0xf00b1c0c·0xf00b20d4 는 8 로 나눠 4). 참고로 받아들인 `mem.o` 의 `__data`("mmrw")는 0xf011dd18 에 있어, 자료 차례가 텍스트 차례와 같지 않습니다(자리 고정으로 봄).
- **이웃 글**: 받아들인 `espdma.c`·`zs_common.c`·`zs_async.c`(07 SPARC 덮어쓰기)가 `struct dev_info`(+12 이름, +32 driver, +40 `devi_nodeid`, +44 unit)·`struct dev_ops`(13 낱말)·`struct dma_map`(16 B)·`kbddev`/`rconsdev`(`dev_t`)·`kbddevopen`(int)·`zs_tty` 를 가칭으로 둡니다. 참조 트리(`01_resources`)에 `consconfig`·`set_keyclick`·`dmaidentify`·`ndma_map` 글은 없습니다(같은 이름 파일 `dma.c` 는 NeXT m68k·i386 것으로 다른 장치).
- **바탕**: `m3p994-stage`(920, manifest beb1a839…; §994 기록 559d3c9a 의 입력), 지문 `08_build/artifacts/m3p994/tools-post.txt`(999e6571).
- **앞 검증기 기준점**(D246): verify994 본문 지금 34 / 36(`scratch/p995/_verify994-now.out`; D331·D332 가 더해져 "D330 last", 커밋 뒤라 git 이 BAD).

### 995.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_cdm.py`; §991 `m4_sparc_lem.py` 를 바탕으로 단위·꼴을 바꿈, 판정은 `m4_sparc_fbm` 의 순수 함수를 빌려 씀)
1. **후보 글**(`scratch/p995/iter/pNN/`; 원본 바이트에서 씀, D024·D237): 머리 하나(가칭 구조 `struct dev_info`·`struct dev_ops`·`struct dma_map`, 외부 선언; 끝에 MARK)와 몸 둘(콘솔 C, dma D)로 만듭니다.
   - 단위: `consdma.c`(머리 + C + D; 꼴 C1), `consconf.c`(머리 + C; C2), `dma.c`(머리 + D; C2·C3), `consplus.c`(07 SPARC `machdep/i386/cons.c` 바이트 + 머리 + C; C3, 텍스트는 `_cnopen` 부터).
   - 경로(가칭): `src/bsd/dev/sparc/consdma.c`·`consconf.c`·`dma.c`, `src/machdep/i386/consplus.c`. 모두 바탕에 없는 새 경로입니다.
   - 첫 가설: dma 몸은 `espdma.c` 의 꼴(이름만 dma)에 `int ndma_map = 0;`, `dma_alloc`·`dma_free` 를 더함. 콘솔 몸은 위 해독대로, 묶음은 가칭 `struct consinfo { int ci_kbd; dev_t ci_fb; struct dev_info *ci_options; }`, `findcons` 의 정적은 함수 안 `static dev_t fbunit = -1;`(가칭), `set_keyclick` 은 `char *prop = "keyboard-click?";`.
2. **단위 판정**(§986 검사, `m4_sparc_fbm` 의 순수 함수에 단위를 빌려줌): 절은 정확히 `__text` 와 보통 `__data`; 텍스트 정의 = 단위 함수가 상대 자리에, 모두 외부; 외부 자료 정의 = 단위의 것 정확히(`_ndma_map` 0xf011d1d8·`_dma_ops` 0xf011d1dc, 콘솔 쪽은 없음); 국소 자료 기호는 기록하고 이미지 이름이 아님; `__data` 재배치 = 포인터 낱말 둘 정확히; 그 밖 기호는 원본 이름의 외부 미정의 또는 외부 COMMON; 고정 자리 맞춤; `__data` 길이 범위(콘솔 125–128, dma 200, 한 파일 328)와 원본 나머지 0, 재배치 밖 바이트가 원본과 같음; L1(`__TEXT,__text`·`__DATA,__data` 원본 자리) OBJECT_MATCH·함수 모두 MATCH; `-M`·컴파일 stderr 빈 것. 꼴은 단위가 모두 지지될 때 지지됩니다.
3. **도구**(`m4_sparc_lem.py` 를 옮겨 고침; 차이 `scratch/p995/cdm-vs-lem.diff`): 바탕 `m3p994-stage`(pin beb1a839…, §994 기록 입력과 같음을 단정), 지문 기준 `m3p994/tools-post.txt`, 앞 기록 §994(559d3c9a), MAX_ITER 12. 단위마다 `-M`·컴파일 두 줄(G1X `machdep.c` 줄에서 원본 경로만 바꿈), run `m4p995-sparc-pNN`, 출력 `P995pNN__<열쇠>__<단위>.o`. `compose` 는 C1 = 머리 + C + D, C2 = 머리 + C·머리 + D, C3 = 07 `cons.c` 바이트 + 머리 + C 를 단정합니다. `original_ok`: 함수 9(C3 는 `cons.c` 7 더함)의 자리·연속, [T0, T1) 안 기호가 정확히 외부 이름 9, `_cnputc` 끝 = T0, T1 에 `_mmread`; 자료 [D0, D1) 안 기호가 정확히 `_ndma_map`·`_dma_ops`, D0 앞 `_nchrdev`(4 B), D1 에 `_av_opstab`, 글 15 의 자리, 포인터 낱말 정확히 둘, 0 아닌 낱말 61 정확히. 시험 `test_m4_sparc_cdm.py`(순수 함수와 원본 검사, 음성 사례).
4. **실기** `scratch/p995/run995.sh`(`run993.sh` 꼴): 돌리기 전 LOCK·gnfsd 확인, 지문 앞뒤, RUN 8·EXPECT 4.
5. **되풀이**: 꼴 C2 가 지지되지 않으면 원본 해독과 객체 해독을 맞대어 까닭을 적고 몸을 고칩니다(최대 12; 되풀이마다 이 절에 적음). C2 가 지지되면 멈추고 C1·C3 의 결과를 그대로 적습니다.
6. **기록**: 마지막 되풀이의 비교를 두 번 돌려 바이트째 같으면 `09_validation/reconstruction/m4-sparc-cdm-995-20261208.json` 에 둡니다.
7. **독립 검증** `scratch/p995/verify995.py`(verify993 의 Mach-O 읽기·재배치 평가를 옮김; 프로젝트 도구 없음): 기록·run·지문·스테이지(= 바탕 + 후보 넷), 원본 검사, 단위마다 구역·정의, 텍스트 재배치 평가(텍스트·자료를 원본 자리에 둠), `__data` 바이트, 꼴 셋의 글 짜임, 결정·계획·git.
8. **앞 검증기**(D246) verify994 본문 예측: 지금과 같이 **34 / 36**("D330 last"·git BAD; git 은 새 파일로 차이가 늘 뿐 한 검사).

### 995.3 하지 않는 것
07·`stage_sparc.py`·앞 기록·도구·검증기는 바꾸지 않고, 링크·부팅·받아들임·커밋도 하지 않습니다. 원래 파일 이름과 나눔(꼴 C1·C2·C3 가운데 어느 것인지), 구조·필드·정적 이름은 이 탐침으로 정하지 않습니다(바이트로 가를 수 없으면 07 반영 때 사용자 결정). 참조 글(SunOS 등)은 쓰지 않으며 Linux 글은 보지 않습니다(D055).

### 995.4 codex 교차검토(gpt-6.1-sol, 읽기 전용, 995.1–995.3 코딩 전) 판정과 계획 고침
- **내 오류(먼저)**:
  - (1) 995.1 의 `_consconfig` 부단위 식에서 `prom_get_stdin_subunit()` 이 0 이거나 첫 바이트가 0 이면 더하는 값이 0 인 가드를 빠뜨렸습니다(`_facts.out` 0xf00b1d10 `be,a`, 0xf00b1d20 `be`).
  - (2) "묶음의 keyboard 값으로 `mousedev`·`kbddev` 채움" 은 각각 −1 일 때만이고 mouse 는 홀수(`*2 + 1`)·keyboard 는 짝수 minor 입니다(0xf00b1e9c `bne`, 0xf00b1ec4 `bne,a`).
  - (3) `facts995c.py` 의 객체 절 부분이 `hasattr(P, 'macho')` 로 `None` 만 찍어, 995.1 의 "`cons.o` 는 `__text` 만" 의 근거가 되지 못했습니다(제가 따로 읽은 출력은 남기지 않음). `facts995d.py` → `_factsd.out` 로 바로잡았습니다: `cons.o` `__text` 924 B(맞춤 2^2)만, `mem.o` `__text` 584·`__data` 5 B.
  - (4) 이웃 글의 +40 필드 이름은 `espdma.c:38` `devi_spare`, `zs_common.c:39` `devi_nodeid` 로 서로 다릅니다(995.1 은 같은 것처럼 적음).

| # | codex 주장 | 내 검증 | 판정 |
|---|---|---|---|
| 1 | dma 의 `/ 0x2000000` 은 부호 있는 나눗셈, `espdma.c` 의 `u_int dm_addr` 를 그대로 쓰면 다름 | `_facts.out` 0xf00b22bc `bl,a`·0xf00b22c8 `bge` 뒤 `sra 25`(음수 보정); `espdma.c:51`–55 `u_int dm_addr` | ✅ 채택: dma 몸의 구조는 int 꼴(또는 캐스트) |
| 2 | 부단위 가드 빠짐 | 위 내 오류 1 | ✅ 채택 |
| 3 | mouse/kbd 는 −1 일 때만 | 위 내 오류 2 | ✅ 채택 |
| 4 | `findcons`: "options" 는 저장 뒤 바로 돌아감, "zs" 인데 두 속성 검사가 모두 실패하면 돌아감(fb 쪽으로 가지 않음) | 0xf00b1f64 `b 0xf00b2040`(지연 칸 `st %i0,[%i1+8]`), 0xf00b1fcc `be 0xf00b2040` | ✅ 채택(995.1 의 "아니면" 은 "zs" 가 아닐 때를 뜻함을 글에서 분명히) |
| 5 | 0x7f·0x2600·0xc00·저장 차례 맞음; 형제 `ZSUNIT` 은 0x1f 라 다시 쓰지 말 것 | `zs_async.c:77` `((dev) & 0x1f)`; `_facts.out` 0xf00b1c48 `and 0x7f`, 0xf00b1f28–38 | ✅ 채택: 콘솔 몸은 0x7f 를 따로 둠 |
| 6 | 크기·자료 합·글 15·0 아닌 낱말 61 맞음 | `_calc.out` 1–35 그대로 | ✅ 사실 |
| 7 | 정적 둘은 바이트와 맞지만 범위·이름은 가설 | `_calc.out` 30–31 | ✅ 사실(995.3 이미 가칭) |
| 8 | `facts995c.py` 가 `None` 을 찍음 | 다시 돌려 "V994__S4_009__mem.o None" 확인 | ✅ 채택(내 오류 3) |
| 9 | "만 가리켜집니다" 는 직접 call·자료 낱말 훑기 범위를 넘음 | `facts995.py:49`–68 은 call 낱말과 `__data`/`__const` 낱말만 셈 | ✅ 채택: 995.1 의 부름 문장은 "직접 call 과 `__data`·`__const` 낱말에서 찾은 것" 으로 읽음 |
| 10 | 해독 주석 열의 `sethi` 추적은 레지스터 덮어쓰기를 따르지 않음 | `_facts.out` 0xf00b1c48–54 의 `and`·`cmp`·`sll` 에 COMMON 주석 | ✅ 사실: 주석 열은 증거로 쓰지 않음(995.1 의 COMMON 목록은 명령을 읽어 정함) |
| 11 | fbm 은 자료 정의 없는 단위·국소 정적·COMMON 을 받음; 포인터 낱말은 콘솔/C3 0, dma/C1 2 | `m4_sparc_fbm.py` 120–128(`size_of`·`want_ptrs`), 186–225, 242–268 열람; §967 기록의 국소 정적 단위도 함수 3 만 | ✅ 사실 |
| 12 | C3 는 함수 목록이 `_cnopen` 부터 11 개 | `fbm.py:267`–289 `want_places`·`judge` 가 `funcs[0]` 으로 정함 | ✅ 채택 |
| 13 | `lem.compose` 는 C3 에 맞지 않음 | `lem.py:158`–165 "every file starts with the head" | ✅ 채택(995.2 에 이미 적음; 07 `cons.c` 바이트를 pin) |
| 14 | "바이트로 가를 수 없음" 은 이름 | 자리 셈은 셋 모두를 허용할 뿐 | ✅ 채택: 995.1 문장은 "배치로 가를 수 없음" 으로 한정하고 결론은 탐침 뒤 |
| 15 | COMMON 크기는 fbm 이 보지 않음 | `fbm.py:221` 이름·종류만; `_factsd.out` 원본 간격(`_cons` 136, `_zs_tty` 544 = 4 × 136, 반낱말 넷 8, `_dma_map` 8) | ✅ 채택: 도구가 COMMON 크기를 기록하고 `0 < 크기 ≤ 원본 간격` 을 따로 검사(판정 관문은 그대로, 기록 열쇠 `commons_ok`) |
| 16 | `tty` 136·`t_dev` +0x38·`dev_t` short 는 머리와 맞음, 새 컴파일 확인은 없음 | manifest 2775–2776 `src/bsd/sys/tty.h` ← `07_kernel/nextdev/bsd/sys/tty.h`; `types.h:121` `typedef short dev_t` | ✅ 사실(바이트는 탐침으로) |
| 17 | `char *prop` 자동 변수가 맞고 정적 포인터는 자료를 더함 | `_facts.out` 0xf00b205c `or … %l0` 를 세 부름에 씀 | ✅ 사실 |
| 18 | verify995 는 `__data` 재배치를 따로 풀어야 함 | `verify993.py:210`–226 은 재배치 없는 자료만 | ✅ 채택: VANILLA 둘을 원본 자리로 풀어 값(`_dmaidentify`·`_dmaattach`) 비교, 나머지 바이트·꼬리 0 |
| 19 | 0 아닌 낱말은 수가 아니라 값으로 | `lem.py:307`–315 `NONZERO` 정확 비교 | ✅ 채택: `NONZERO` 61 낱말 값 지도, 정적 처음 값, C3 앞 `cons.c` 경계; 시험 음성 사례(포인터 바꿈, 정적 값, 꼬리 0 아님, C3 원점) |
| 20 | D246 예측 34/36 맞음 | 제 `_verify994-now.out` 도 34/36 | ✅ 사실 |
| 21 | +40 이름 다름; SCCS 구간 번호는 확인 못 함 | 위 내 오류 4; SCCS 번호는 §990 기록 `data_sccs` [9, 12] | ✅ 채택(이름은 `zs_common.c` 의 `devi_nodeid` 를 따름, 가칭) |

- **계획 고침**: 995.2 의 1(dma 는 int 꼴, 콘솔은 0x7f 를 따로)·3(`NONZERO` 값 지도, COMMON 크기 기록·검사, C3 함수 목록 11·07 `cons.c` pin)·7(자료 재배치 풀기) 을 위 판정대로 합니다. 앞 검증기 예측 34 / 36 은 그대로입니다.

### 995.5 결과(2026-12-08; p03 에서 네 단위·세 꼴 모두 지지, 07 불변, 실기는 컴파일만; 기록 `09_validation/reconstruction/m4-sparc-cdm-995-20261208.json` 35c14f99)
- **내 오류(먼저)**(995.4 의 넷에 이어):
  - (5) 새 도구의 COMMON 크기 검사(`commons_check`)를 995.1 의 이름 11 개로만 짰습니다. 그래서 p01 에서 `sys/tty.h:113` 의 잠정 정의(`_tthiwat`·`_ttlowat`·`_tthog`)가 COMMON 으로 남자 네 단위 모두 `commons_ok` 가 거짓이었습니다. 원본에서 이 셋은 `__data` 정의입니다(D136 꼴).
    - p01 뒤 도구와 시험을 고쳤습니다(보존본 `scratch/p995/*.bak-p01`). 이제 객체의 COMMON 이름마다 원본 기호가 있는 구역 안 다음 기호까지의 간격을 구하고, `0 < 크기 ≤ 간격` 을 봅니다.
    - 판정 관문은 바뀌지 않았고, p02·p03 비교는 고친 도구로 돌렸습니다.
  - (6) verify995 첫 실행 41/43 의 BAD 둘은 검증기의 잘못된 기대였습니다(보존본 `verify995.py.bak-1`).
    - p02→p03 의 두 줄 자리 바꿈을 difflib 은 `node` 줄의 이동으로 나타냅니다. 그래서 "p02 글에서 두 줄을 맞바꾼 것 = p03" 으로 고쳤습니다.
    - `-M` 명령의 stdout 은 의존 목록이라 비지 않습니다. 그래서 "stderr 8 개 빈 것, 컴파일 stdout 빈 것, `-M` stdout 은 `<객체>.o: src/src/<파일>` 로 시작" 으로 고쳤습니다.
- **도구**: `10_tools/reconstruction/m4_sparc_cdm.py`(6f024afd, 489 줄; `m4_sparc_lem.py` 와의 차이 `scratch/p995/cdm-vs-lem.diff` 377 줄).
  - 시험 `test_m4_sparc_cdm.py`(29ccb55e) 10 OK(`scratch/p995/test_cdm.out`).
  - 원본 검사는 `__data` [D0, D1) 를 글 15·정적 둘·낱말 둘·포인터 둘로 짠 기대 바이트 전체와 바이트째 비교합니다(995.4 의 19).
  - 후보 짜기 `scratch/p995/make_cand.py`(804429c2), 실기 `scratch/p995/run995.sh`(f3d99839).
- **되풀이** 3 / 12(run `m4p995-sparc-pNN` 모두 상태 0 여덟, 지문 pre = post = m3p994 post; 머리는 셋 모두 같음):
  - **p01**: 데이터는 네 단위 모두 원본과 같고, `_cninit`·`_findcons`·`_dmaidentify`·`_dmaattach`·`_dmaintr` 가 MATCH 였습니다. 다른 넷은 다음과 같습니다.
    - `_consconfig`: 원본은 `unit*2` 를 부단위 변수에 더해 두고(`add %l0,%o0,%l0`) 그 값에 0x2600 을 OR 합니다.
    - `_set_keyclick`: 글 주소 `sethi` 가 `devi == 0` 분기의 지연 칸에 있습니다(대입이 검사 뒤).
    - `_dma_alloc`·`_dma_free`: 고리 끝에서 포인터 증가가 `i` 증가보다 먼저입니다.
  - **p02**(`sub += unit * 2;` 두 곳, `prop` 대입을 검사 뒤로, `dp++, i++` 두 곳): dma 지지, `_consconfig` MATCH. `_set_keyclick` 은 `ld [%i0+0x28]`(node)과 `or …,%l0`(prop)의 차례 하나만 다릅니다.
  - **p03**(`node = …;` 를 `prop = …;` 앞으로): **네 단위 모두 'supported'**(L1 OBJECT_MATCH·이유 없음, 함수 모두 MATCH, 자료 검사 참, stderr 없음, `commons_ok` 참). **꼴 C1·C2·C3 모두 지지**됩니다.
  - 객체: `cdall` 11755b97(`__data` 328), `ccf` 5497135a(125), `dma` 28465a74(200), `cplus` de387352(125).
  - 국소 정적: `_fbunit.N` +0x22, `_dma_unit.N` +0x3c(한 파일 꼴에서는 +0xbc).
  - COMMON: `_dma_map` 8·`_cons` 136·`_cons_tp` 8·머리의 셋 64, 모두 원본 간격 안.
  - 비교 두 번 바이트째 같음(`scratch/p995/cmp-p03.json` = `cmp-p03b.json`, 출력도 같음).
- **후보 글**(`scratch/p995/iter/p03/`): `consconf.c` 5854af41, `dma.c` 0d3c06a6, `consdma.c` b8a5ce59, `consplus.c` e9e0da48(07 `cons.c` 040a57cb + 빈 줄 + 머리 + C).
- **독립 검증** `scratch/p995/verify995.py`(01cdf898, 319 줄; 프로젝트 도구 없음): **43 / 43**(`_verify995.out`).
  - 단위마다 텍스트 재배치 필드를 원본 자리에서 풀었습니다: `cdall` 176 = `ccf` 130 + `dma` 46, `cplus` 173.
  - `__data` 의 포인터 재배치 둘도 원본 자리에서 풀어 함수 주소와 같음을 확인했습니다.
  - 원본 자료 328 B 는 손으로 적은 기대 바이트와 같습니다.
- **앞 검증기**(D246) verify994 본문 **34 / 36**(`scratch/p995/_verify994-after995.out`; 예측대로 "D330 last" 와 git 만 BAD).
- **열린 것**:
  - 세 꼴 C1(한 파일)·C2(두 파일)·C3(콘솔 쪽을 `cons.c` 끝에) 은 바이트로 가를 수 없습니다. 07 반영 꼴은 사용자 결정입니다.
  - 파일·구조·필드·매크로·정적 이름, 경로는 가칭입니다. 머리의 가칭 구조는 `espdma.c`·`zs_common.c` 와 같은 꼴입니다(+40 은 `devi_nodeid`).
  - 07 은 바뀌지 않았고, §995·D332 는 커밋 전입니다.

## 996. M4-SPARC-66 — D333 반영: sparc-354 꼴 C2(§995 p03 `consconf.c`·`dma.c`)를 SPARC 덮어쓰기 새 파일 둘로, 268 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-12-08; 실기는 컴파일만, 07 본 트리 불변; §992 꼴)

### 996.1 사실(python; `scratch/p996/facts996.py` → `_facts.out`, 예측 셈 `scratch/p996/calc996.py` → `_calc.out`)
- **받아들일 글**(D333): `scratch/p995/iter/p03/consconf.c` 5854af41(206 줄, 5,344 B)와 `dma.c` 0d3c06a6(174 줄, 4,016 B).
  - 둘 다 ASCII, 줄 끝 공백 없음, 모드 664 이고, 기록 995 의 `source_sha256` 와 같습니다.
  - 공통 머리(§995 의 `head.txt`, `/* end of the shared head */` 줄까지)는 두 파일이 같습니다. 머리 주석은 "plan 995 byte probe of the sparc-354 fragment" 로 시작하고 가칭 이름을 밝힙니다. §992 처럼 07 글은 p03 바이트 그대로 둡니다.
  - 탐침 객체(`08_build/runs/m4p995-sparc-p03/out/`):
    - `P995p03__C__ccf.o` 5497135a: `__text` 1,224(재배치 229)·`__data` 125(0), stab 334, COMMON `_tthiwat`·`_ttlowat`·`_tthog`(각 64; `sys/tty.h:113` 의 잠정 정의, 원본에서는 `__data` 정의).
    - `P995p03__D__dma.o` 28465a74: `__text` 692(84)·`__data` 200(2), stab 305, COMMON `_dma_map`(8)과 위 셋.
  - 탐침 로그: ccf 는 명령 02(`-M` stdout 1,376 B)·03(0 B), dma 는 04(1,366 B)·05(0 B), stderr 모두 0 B. 명령 02–05 의 `-M`·`-c` 경로는 `src/src/bsd/dev/sparc/consconf.c`·`dma.c` 입니다.
  - 기록 `m4-sparc-cdm-995-20261208.json`(35c14f99; plan 995, `['D332']`, p03, 꼴 C1·C2·C3 참, 네 단위 supported). 탐침 명령 `m4p995-sparc-p03.cmd`(ccd5d415), 지문 `08_build/artifacts/m4p995/p03-tools-post.txt`(999e6571 = m3p994 tools-post).
- **원본 범위**: consconf 텍스트 [0xf00b1c0c, 0xf00b20d4) 1,224 B·자료 0xf011d158 125 B(원본 [+125, +128) 은 0), dma 텍스트 [0xf00b20d4, 0xf00b2388) 692 B·자료 0xf011d1d8 200 B.
- **탐침 경로 = 받아들임 경로**: `src/bsd/dev/sparc/consconf.c`·`dma.c`(`m4_sparc_cdm.U[...]['rel']`).
  - 탐침 스테이지에는 `consdma.c`·`consplus.c` 가 더 있었습니다. 그래도 각 단위의 `-M` 출력(로그 02·04)이 그 파일만 의존함을 보입니다(996.2-6 에서 로그 바이트 같음으로 확인).
- **07 자리**: `07_kernel/v183.34/sparc/src/bsd/dev/sparc/`(지금 열네 파일).
  - `consconf.c`·`dma.c` 는 sparc·common 덮어쓰기, 07 본 트리, `m3p994-stage` 어디에도 없습니다.
  - 이름 grep(`consconf|cninit|consconfig|findcons|set_keyclick|dmaidentify|dmaattach|dma_alloc|dma_free|dmaintr|ndma_map|dma_ops|keyboard-click`)은 07 SPARC 에서 `espdma.c`·`ledma.c` 둘, common 덮어쓰기에서 0 건입니다. 둘의 맞음은 `espdmaidentify`·`ledmaattach` 같은 부분 문자열입니다(아래 객체 검사로 확인).
  - PROVENANCE·MODIFICATIONS·README 에 `consconf` 0 번, `sparc/src/bsd/dev/sparc/dma` 0 번입니다.
- **바탕 객체의 이름**(`m3p994-cc` 268 객체의 기호표):
  - 아홉 함수 이름과 `_ndma_map`·`_dma_ops` 를 정의하는 객체는 없습니다.
  - `_dma_map` 은 `V994__S4_022__espdma.o` 의 COMMON(8)뿐이고, `_ndma_map` 은 그 객체가 참조만 합니다. 새 `dma.o` 가 `_ndma_map` 을 정의하고 `_dma_map` 을 같은 크기 COMMON 으로 두므로 링크 때 맞물리는 꼴입니다(링크는 하지 않음).
- **참고 글**(이 세션에서 다시 찾음, `gpl/linux` 제외):
  - `01_resources` 에서 `consconfig|set_keyclick|dmaidentify|ndma_map|keyboard-click|findcons` 는 0 건입니다. `dma_alloc(` 의 세 건(Darwin ppc `if_en.c`·`dbdma.c`·`dbdma.h`)은 모두 `dbdma_alloc` 의 부분 문자열입니다.
  - 같은 이름 파일 `dma.c`(Darwin i386 `machdep/i386/dma.c`, NeXTMach `nextdev/dma.c`·`stand/dma.c`, Darwin `libDriver/dma.c`)는 함수 이름부터 다른 장치(ISA DMA, NeXT 채널)입니다.
  - 같은 이름 함수는 Mach4 `kernel/device/cons.c:68` 의 `cninit()` 하나입니다. 그 몸은 `constab` 을 훑어 콘솔을 고르는 글로, 우리 `cninit`(`cons_tp`·`kbddev`·`consconfig()`·`zs_tty`)과는 이름만 같습니다.
  - 따라서 두 파일은 D024 의 `authored`(참고 글 없음)입니다. dma 쪽은 받아들인 `espdma.c`(§968, `authored`)와 같은 꼴입니다.
- **바탕 run** `m3p994-cc`: RUN 534·EXPECT 268, 마지막 `V994__S4_036__kdp.o`, cmd 59a4b583, 주석 줄 1. DONE `m3p994-cc 534`, FAILED 없음.
- **스테이지** `m3p994-stage`: 920, `replaced` 73·`added` 38, 사전 검사 3, manifest beb1a839, `test_stage` = `m3p992-stage`. **관문** 82(plan 994, `sparc992` 있음).
- **`stage_sparc.py`** 4,106 줄(bea3cb45), `SPARC_C` 77(끝 `kdp_machdep.c` 994), 허용 계획 69(끝 989·992·994).
  - 바뀔 옛 줄 다섯: 365(`SPARC_C` 끝), 2443(`ts`), 2444(`pre`), 3901(관문 사슬 끝), 4089(허용 계획).
  - 더할 자리: 머리 설명 240 줄(§994 문단 끝) 뒤, `KDP994` 2041 줄 뒤, `def cmd_cmd` 3759 줄 앞(`precheck_994` 뒤).
  - 시험 파일 4,555 줄(4f7e0677), 시험 92.
- **문서**: PROVENANCE 1,375 행(f8d61b7d), MODIFICATIONS 910 줄(561216dc), README 줄바꿈 60·항목 61(a675033c; 46 번째 항목 끝이 §994 문장 "`--plan 994` 부터 스테이징됩니다.").
- **M4 장부** 463(OBJECT_MATCH 424·CBI 39; 기록 994 559d3c9a).
- **아직 없는 것**: `m3p996-cc`·`m3p996-stage`·`08_build/artifacts/m3p996`·LOCK·새 도구 `m4_sparc_cdadopt.py`. Git HEAD `4f48e6443`.
- **앞 검증기 기준점**(D246): `scratch/p995/_verify995.out` 43 / 43(D333 행을 더하기 전).
- **예측 셈**(python; `_calc.out`):
  - 스테이지 922·`added` 40·사전 검사 6, 관문 83(새 `sparc994`).
  - RUN 538·EXPECT 270(새 줄 자리 534–537), 새 열쇠 S4_037(ccf)·S4_038(dma).
  - 장부 472 = OBJECT_MATCH 433 + CBI 39(함수 아홉).
  - `SPARC_C` 79, 허용 계획 70, 시험 93, 회귀 109, PROVENANCE 1,377·MODIFICATIONS 912.
  - README 앞 토큰 56(§994 의 54 + §994 새 둘, 지금 모두 한 번씩)·새 토큰 셋(두 경로·`--plan 996`, 지금 0 번).

### 996.2 방법(§992 꼴, 단위 둘; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_cdadopt.py`)
1. **07 기록**(`scratch/p996/write996.py`; §992 `write992.py` 꼴, 단정을 모두 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 둘 = p03 바이트 그대로(모드 644).
   - PROVENANCE 두 행(7 칸) `authored`:
     - 근거 칸: D024(참고 글 없음; 996.1 의 찾기), SPARC 전용 새 파일(07 본 파일 없음), D237·D332·D333. 출처 칸 `(none; written from the original bytes)`.
     - 고지 칸: 이 프로젝트 저작(D024, D027). 파일·구조·필드·매크로·정적 이름과 자리는 가칭입니다.
     - 바뀐 것 칸: 원본 범위(위 996.1), 함수 이름, §995 p03 OBJECT_MATCH, 공통 머리와 그 주석은 바이트 그대로 둠, C1·C2·C3 은 바이트로 가르지 못했고 C2 는 사용자 선택(D333), 원래 파일 경계는 증명되지 않음, dma 는 `espdma.c` 꼴, `cninit` 은 Mach4 `cons.c` 와 이름만 같음, 파일 SHA.
     - 기록 칸: 기록 둘(§995 기록·§996 기록).
   - MODIFICATIONS 두 행(`| 2026-12-08 | `, `plan 996 (D332, D333)`, 근거 칸 §995 기록).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 60 그대로; 새 경로 둘·`--plan 996` 각 한 번; 앞 토큰 56 개는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯):
   - 머리 설명 §996 문단, `SPARC_C` 두 항목(996).
   - 상수 `STAGE_994`·`STAGE_994_SHA`(beb1a839…)·`CD996 = {경로: SHA}`.
   - `precheck_996`(`precheck_994` 꼴, 항목 2 × 3 = 6).
   - 사슬 `ts`·`pre`(맨 앞), 관문 `(994, STAGE_994)`(83, 새 `sparc994`, 조건 `PLAN >= 996`), 허용 계획 996.
   - 시험 `test_precheck_996`(92 → 93; `test_precheck_994` 를 옮겨 파일 둘과 사전 검사 6 을 봄; 변형 글은 07 글에서 한 번만 나오는 줄을 python 으로 골라 씀).
   - 고치기 스크립트 `scratch/p996/edit_stage996.py` 는 difflib 로 바뀐 옛 줄이 [365, 2443, 2444, 3901, 4089] 임을 단정합니다.
3. **스테이지** `m3p996-stage` 예측 922·`replaced` 73·`added` 40, 사전 검사 6. 바탕 `m3p994-stage` 와 비교해 새 경로 둘만 더해지고 나머지는 같아야 합니다. **관문** 83.
4. **명령** `m3p996-cc`:
   - `m3p994-cc` 줄(`V994__` → `V996__`, 출력 낱말만) 다음에 §995 p03 의 ccf·dma 네 줄(탐침 명령 2–5: `-M` 그대로, 컴파일 줄은 출력만 `P995p03__C__ccf.o` → `V996__S4_037__ccf.o`, `P995p03__D__dma.o` → `V996__S4_038__dma.o`)을 붙입니다.
   - 탐침 줄은 `m4_sparc_cdm.commands('03')` 로 만들고, 얼린 `m4p995-sparc-p03.cmd` 와 같음을 단정합니다. RUN 538·EXPECT 270.
5. **실기** `scratch/p996/run996.sh`(`run994.sh` 꼴; 바꿀 자리는 diff 로 확인). 돌리기 전 LOCK·gnfsd. 지문 기준 `08_build/artifacts/m4p995/p03-tools-post.txt`.
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-cd-adopt-20261208.json`):
   - 새 도구는 `m4_sparc_leadopt.py` 를 바탕으로 단위 둘(탐침 자리 `PROBE_J` ccf 1·dma 2)을 둡니다. 판정은 `m4_sparc_cdm` 것(`original_ok`·`gates`·`data_check`·`want_places`·`judge`, 모두 단위 인수; 재배치 대상 `m4_sparc_fbm.reloc_targets`)이고, 기록 995 의 꼴 C2 가 참인지도 봅니다. COMMON 크기는 `m4_sparc_cdm.common_gaps`·`commons_check` 로 보고 단위 판정 조건에 넣습니다. 차이는 `scratch/p996/cdadopt-vs-leadopt.diff` 로 남기고 앞 도구는 바꾸지 않습니다.
   - 268 객체가 `m3p994-cc` 와 파일째 같고, 명령 0–533 의 상태·로그가 같아야 합니다.
   - 새 객체(명령 534–537, 탐침 로그 02–05):
     - 코드 뷰가 §995 p03 탐침 객체와 같아야 합니다(판정 조건; 파일째 같음과 stab 은 기록만).
     - `-M`·컴파일 로그가 탐침 로그와 바이트째 같고 stderr 는 비어야 합니다.
     - `m4_sparc_cdm` 판정으로 'supported'.
   - 07 파일(= p03 바이트), PROVENANCE·MODIFICATIONS 행, README 문장, D332·D333 행, 스테이지·관문을 봅니다.
   - **M4 장부** 463 → 472(OBJECT_MATCH 433·CBI 39).
7. **시험·회귀·검증**
   - **시험** `test_m4_sparc_cdadopt.py`(§992 시험 꼴; 음성 사례: 탐침 줄 수, cdall·cplus 단위 줄이 섞임, 출력 이름, 바탕 끝 이름, COMMON 조건).
   - **회귀**: 108 + §994 반영 비교 = 109. `scratch/p994/regress.py` 를 `scratch/p996/regress.py` 로 옮기고, 새 일 `('m4_sparc_kdpadopt.py', 'compare', 994)`, 기준 `scratch/p994/re%d.json`(994 는 기록과 비교). plan 925 예외는 §994 처럼(문서 넷이 §994 기준과 다르고 지금 파일과 같음) 둡니다. 도구 칸 차이는 `stage_sparc.py` 만 허용하고, `ALL True 109` 가 아니면 종료 1 입니다.
   - **독립 검증** `scratch/p996/verify996.py`: verify995 의 Mach-O 읽기·재배치 평가를 옮기고 프로젝트 도구는 쓰지 않습니다. 반영 객체 둘의 텍스트·자료 재배치 값을 원본 자리에서 풀어 맞대고, 문서·스테이지·관문·명령·바탕 객체·로그·기록·장부를 봅니다.
   - **앞 검증기**(D246) verify995 본문 예측: "DECISIONS: one D332 row, last"(D333 이 더해짐)와 git(07 에 새 파일 둘·문서, 10_tools 에 새 도구 둘·`stage_sparc.py` 변경)이 BAD, **41 / 43**. 기록 995·탐침 run p03·`m3p994-stage` 는 바뀌지 않으므로 나머지는 참으로 남는다고 봅니다(실행으로 확인).

### 996.3 하지 않는 것
링크·부팅·커밋은 하지 않습니다. 다른 SPARC 파일(받아들인 `cons.c`·`espdma.c` 포함), 앞 기록·도구·검증기, `m4_sparc_cdm.py`·`m4_sparc_fbm.py`·`m4_sparc_leadopt.py` 는 건드리지 않습니다. p03 글은 한 바이트도 바꾸지 않습니다. `consdma.c`·`consplus.c` 는 07 에 두지 않습니다.

### 996.4 codex 교차검토(gpt-6.1-sol, 읽기 전용, 996.1–996.3 코딩 전, 2026-12-08) 판정과 계획 고침
- **내 오류(먼저)**:
  - (1) 996.2-6 에 "판정은 `m4_sparc_cdm` 것(`original_ok`·… 모두 단위 인수)" 이라고 썼습니다. `original_ok` 는 원본 하나만 받습니다(`m4_sparc_cdm.py:350` `def original_ok(O):`). 같은 잘못을 §992.4 (1) 에서 이미 바로잡았는데 되풀이했습니다.
  - (2) 996.1 에서 `-M` 출력이 "그 파일만 의존" 한다고 썼습니다. 실제로는 제 C 파일 하나와 머리 파일 46 개입니다.
  - (3) 996.1 에서 `dma_alloc(` 를 "세 건" 이라 썼습니다. 실제로는 세 파일의 네 줄입니다.
- **판정표**(codex 주장마다 이 세션에서 연 것):

| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| `original_ok` 는 단위 인수를 받지 않음 | `m4_sparc_cdm.py:350` 을 열어 `def original_ok(O):` 확인 | ✅ 채택: `CDM.original_ok(O)` 를 한 번 부르고, 단위 인수 함수는 `gates`·`data_check`·`judge`·`want_places` 넷이라고 고침 |
| 의존 목록에는 머리 파일이 들어 있음 | 로그 02·04 를 python 으로 쪼갬. 02 `consconf.o:` 는 C 파일 `src/src/bsd/dev/sparc/consconf.c` 하나에 `.h` 46 개, 04 `dma.o:` 는 `dma.c` 하나에 `.h` 46 개이고, `consdma`·`consplus` 는 둘 다 0 | ✅ 채택: "제 C 파일 하나와 공유 머리 파일만(다른 탐침 C 파일 없음)" 으로 고침 |
| `dma_alloc(` 는 세 파일의 네 줄 | `if_en.c:324`·`325`(둘 다 `dbdma_alloc(` 부름), `dbdma.c:174`(정의 `dbdma_alloc(int count)`), `dbdma.h:247`(선언)을 엶. 앞 글자가 `b` 가 아닌 `dma_alloc(` 는 0 줄(grep rc 1) | ✅ 채택: "세 파일 네 줄, 모두 `dbdma_alloc`" 으로 고침. 결론(참고 글 없음)은 그대로 |

- codex 가 지적하지 않은 질문도 직접 확인했습니다. 지적이 없다는 것은 근거가 아닙니다.
  - 줄 번호 365·2443·2444·3901·4089·240·2041·3759: `facts996.py` 출력과 `sed -n 3740,3760p` 로 확인했습니다.
  - `m4_sparc_cdm` 의 단위 인수 함수 넷은 탐침 스테이지·되풀이에 기대지 않습니다. 함수 몸은 `_FbmView` 로 `U[u]` 만 빌려 `FBM` 함수를 부르고(`m4_sparc_cdm.py:163–181`), `common_gaps(O, names)`·`commons_check` 도 원본과 인수만 씁니다(`:328–348`).
  - 반면 `base_check`·`stage_check`·`cand_texts_ok`·`run_info` 는 탐침 stage·`m3p994` 기준에 묶여 있으므로 새 도구에서 부르지 않습니다.
- **계획 고침**:
  - 996.1 의 두 문장을 위처럼 읽습니다.
  - 996.2-6 의 판정은 `CDM.original_ok(O)`(한 번)와 단위 인수 넷 `gates`·`data_check`·`want_places`·`judge`, 그리고 `common_gaps`·`commons_check` 입니다.
  - 기록 995 의 꼴 C2 는 `forms['C2']` 가 참인지로 봅니다.

### 996.5 결과(2026-12-08; 받아들임 참, M4 장부 472, 회귀 109, verify996 35/35; 기록 `09_validation/reconstruction/m4-sparc-cd-adopt-20261208.json` 4d632301)
- **내 오류(먼저)**(996.4 의 셋에 이어):
  - (4) 새 도구 시험의 음성 사례 하나가 consconf 컴파일 줄 자리를 `pr[3]`(dma 컴파일 줄)으로 잘못 짚었습니다. 그래서 바꾸기가 일어나지 않아 첫 실행에서 실패했습니다. `pr[1]` 로 고치고, 바뀌었는지 단정하는 줄을 더했습니다(8 OK).
  - (5) `run996.sh` 를 sed 로 만들 때 `m3p994` 를 모두 바꿔, 2 줄 주석의 "268 m3p994-cc objects" 까지 m3p996 이 되었습니다. 돌리기 전에 그 주석만 바로잡았습니다(명령 줄에는 영향 없음).
  - (6) verify996 첫 실행 34/35 의 BAD 하나는 검증기의 잘못된 기대였습니다(보존본 `verify996.py.bak-1`). verify995 의 단위 경로(`bsd/dev/…`)에 붙이던 `src/src/` 를, 이미 `src/` 로 시작하는 `REL` 에 그대로 붙였습니다. `src/` 하나로 고쳤습니다.
- **07 기록**(`scratch/p996/write996.py` 73c9fd7d; 보존본 `scratch/p996/*.before996`):
  - 새 파일 `sparc/src/bsd/dev/sparc/consconf.c` 5854af41·`dma.c` 0d3c06a6(= p03 바이트, 모드 644).
  - PROVENANCE 1,377 행(aca8cf65; `authored` 두 행), MODIFICATIONS 912 줄(456cf67b), README 줄바꿈 60(1f4572c2; 46 번째 항목 끝 한 문장).
- **`stage_sparc.py`**(`scratch/p996/edit_stage996.py` 110c0f47): 4,133 줄(052a775c), 바뀐 옛 줄 [365, 2443, 2444, 3901, 4089].
  - 시험 4,628 줄(e87a31b3), 93 OK(`scratch/p996/test_stage.out`).
- **스테이지** `m3p996-stage`: 922·`replaced` 73·`added` 40·사전 검사 6/6, manifest 66d52a87. **관문** 83 모두 참(새 `sparc994`; gates.json 522c9cc6).
- **도구** `10_tools/reconstruction/m4_sparc_cdadopt.py`(99862c07, 372 줄; `scratch/p996/gen_cdadopt.py` 로 만듦, `m4_sparc_leadopt.py` 와의 차이 `cdadopt-vs-leadopt.diff` 381 줄). 시험 `test_m4_sparc_cdadopt.py`(315798c3) 8 OK.
- **실기** `m3p996-cc`(cmd b47b842f, RUN 538·EXPECT 270; `scratch/p996/run996.sh`): 상태 538 모두 0, 지문 pre = post = m4p995 p03 post(999e6571).
- **반영 비교** 두 번 바이트째 같음(`scratch/p996/cmp1.json` = `cmp2.json` = 기록). 받아들임 열쇠 열 모두 참, `accepted` 참.
  - 268 객체가 `m3p994-cc` 와 파일째 같고, 명령 0–533 의 상태·로그가 같습니다.
  - 새 객체 `V996__S4_037__ccf.o` 5497135a·`V996__S4_038__dma.o` 28465a74 는 §995 p03 탐침 객체와 **파일째 같습니다**(stab 334·305 도 같음). 로그 534–537 = 탐침 로그 02–05, stderr 없음.
  - 두 단위 모두 'supported'(L1 OBJECT_MATCH, 자료 검사 참), `commons_ok` 참(COMMON `_dma_map` 8 과 머리의 셋 64).
  - **M4 장부** 463 → **472**(OBJECT_MATCH 433·CBI 39).
- **회귀** `scratch/p996/regress.py`(f4c72b91): **ALL True 109**(`regress.out`; §994 반영 비교는 기록과 같고, 도구 칸 차이는 `stage_sparc.py` 뿐).
- **독립 검증** `scratch/p996/verify996.py`(c442a0ab, 337 줄; 프로젝트 도구 없음): **35 / 35**(`_verify996.out`).
  - 텍스트 재배치 필드를 원본 자리에서 풀었습니다(ccf 130, dma 46). dma 의 `__data` 포인터 둘도 풀어 원본 낱말과 같음을 확인했습니다.
  - 그 밖에 문서 접두·행, 스테이지·관문, 명령 짜임, 268 객체·로그, 새 객체 = 탐침 객체, 회귀, git 을 보았습니다.
- **앞 검증기**(D246) verify995 본문 **41 / 43**(`scratch/p996/_verify995-after996.out`; 예측대로 "D332 last" 와 git 만 BAD).
- **열린 것**:
  - 파일 나눔 C2 는 사용자 선택입니다(C1·C3 도 바이트로는 맞음). 원래 파일 경계와 이름은 가칭입니다.
  - 링크·부팅은 하지 않았습니다. §995–§996·D332–D333 은 커밋 전입니다.

## 997. M4-SPARC-67 — D335: 남은 M4 다시 셈(§992·§994·§996 받아들임까지; `scsi_control` 묶음 제외; 코딩 전 계획, 2026-12-08; 읽기 전용, 07·10_tools 불변, 실기 run 없음; §990 꼴)

### 997.1 사실(python; `scratch/p997/explore997.py` → `_explore.out`)
- **§990 기록**(`m4-sparc-m4cscope4-990-20261207.json` d31cb786): 남은 612 항목·137,752 B·이름 없음 87·86 행; 구간 밖 541·117,620 B·87·85 행; 조각 18, 작은 닫힌 행 49, 이름 없는 항목 87.
- **§990 뒤 받아들임 기록 셋**(모두 `accepted` 참):
  - §992 `m4-sparc-le-adopt-20261207.json`(b8b066dd): 이름 다섯, 이름 없는 항목 없음.
  - §994 `m4-sparc-kdp-adopt-20261207.json`(559d3c9a): 이름 열넷, 이름 없는 둘(0xf009444c·0xf009450c, 각 192 B; §962 장부에서 이름 없는 192 B 항목과 같음).
  - §996 `m4-sparc-cd-adopt-20261208.json`(4d632301): 이름 아홉, 이름 없는 항목 없음.
- 이름 28 개는 §962 남은 항목 28 개에 하나씩 있고, 그 항목들의 이름은 모두 받아들여졌습니다. 이름 없는 둘을 더해 **빠질 항목 30 개·3,416 B** 입니다.
  - 행은 sparc-249(1)·sparc-250(15)·sparc-354(9)·sparc-396(5)이고, 네 행 모두 남은 항목이 다 빠집니다. `scsi_control` 묶음 안의 것은 없습니다.
  - §990 조각 셋에 닿습니다. 조각 0 [0xf0094288, 0xf00947cc)(16 항목, kdp)과 조각 5 [0xf00b1c0c, 0xf00b2388)(9 항목, sparc-354)은 통째로 빠집니다. 조각 14 [0xf00c2e6c, 0xf00c3118)(7 항목)은 le 다섯이 빠져 [0xf00c2f04, 0xf00c3118) 532 B 가 남습니다. 남는 것은 이름 없는 `window-after-sparc-396` 두 항목(520 B·12 B)입니다.
- **예측**(python):
  - 남은 **582 항목·134,336 B·이름 없음 85·82 행**.
  - 구간 밖 **511·114,204 B·85·81 행**, 조각 **16**.
  - `scsi_control` 묶음 안은 §990 과 같음(71·20,132 B).
  - 작은 닫힌 행 **47**: §990 의 49 에서 sparc-249·sparc-396 이 빠집니다. sparc-250·sparc-354 는 §990 에도 목록에 없었습니다. 새로 닫히는 행은 없으리라 봅니다(빠진 항목이 다른 행의 조건 칸에 들어가지 않으므로; 실행으로 확인).
  - 남는 조각의 이웃 표지: 빠진 항목에 닿은 이웃은 없습니다(§990 기록의 `before`·`after` 항목 주소가 빠질 30 개에 없음). 바뀌는 것은 줄어든 le 조각의 앞 이웃 하나뿐입니다(`_debugger_le_init`, 받아들임 992).
  - 부름 분류(§990.4 내 오류 (1) 의 교훈으로 미리 셈): 부름 자리가 빠질 항목 안에 있으면 `other_remaining` → `elsewhere` 로 옮깁니다.
    - 조각 1 [0xf0097744, …): 1 개 옮김(26→25).
    - 조각 4 [0xf00aaf0c, …): 24 개 옮김(88→64).
    - 조각 6 [0xf00b25d0, …): 1 개 옮김(9→8).
    - `total`·`inside` 는 그대로입니다.
    - 줄어든 le 조각은 total 2·inside 0·other_remaining 0·elsewhere 2 가 됩니다(부름 0xf00c3570·0xf00c3638 은 §962 남은 항목 밖).
  - le 조각의 자료 칸(`data`)은 남은 두 항목의 `refs` 로 다시 셉니다(값은 실행으로 얻음).
- **앞 검증기 기준점**(D246): verify996 본문(`scratch/p996/_verify996.out` 35 / 35).
  - D335 를 더했고(D333 last 가 깨짐), §995–§996 을 커밋해 git 기대 목록도 깨졌습니다. 그래서 **33 / 35** 를 예측합니다. 07·10_tools·기록·run 은 바뀌지 않습니다.

### 997.2 방법(조사 스크립트 `scratch/p997/scope997.py`; 새 도구 없음, 07·10_tools 불변)
1. `scratch/p990/scope990.py` 를 옮겨 바꿉니다.
   - 받아들임 기록 `NEW` 에 992·994·996 을 더합니다.
   - 계획 997·결정 D335·스크립트 이름을 바꾸고, §990 기록을 입력 해시와 대조(`small_closed_change_990`)에 더합니다.
   - 셈 방법·정의는 바꾸지 않습니다. 차이는 `scratch/p997/scope997-vs-990.diff` 로 남깁니다.
2. 두 번 돌려 바이트째 같으면 기록 `09_validation/reconstruction/m4-sparc-m4cscope5-997-20261208.json` 에 둡니다.
3. **독립 검증** `scratch/p997/verify997.py`: `scratch/p990/verify990.py` 를 옮기고 셈·기록 이름·결정(D335)·계획 절(997)·예측 수를 바꿉니다(프로젝트 도구 없음).
   - 받아들인 이름 121(93 + 28)·이름 없는 8(6 + 2), 남은 장부, 구간 나눔, 조각 덮음·이어짐·최대성, 이웃 표지, 자료 셈, 닫힌 행 집합과 세 변화 객체(§962·§985·§990 대비)를 봅니다.
   - 이름 없는 항목, 원본 텍스트를 다시 훑은 부름 네 분류, 조각 양 끝, 표본 손 해독, 계획·결정·git 도 봅니다.
   - §990 기록과의 대조: 남은 장부 = §990 남은 장부 − 30 항목, 조각 = §990 조각 − 둘(조각 0·5) + 줄어든 le 조각, 나머지 조각의 경계·항목·자료는 같고 부름은 위 예측대로 바뀝니다.
   - 표본 손 해독: 빠지는 표본(`_debugger_le_init` 등)은 남은 조각에서 다시 고릅니다(990.2 와 같은 규칙: `__data` 후보가 있고 이름이 있는 남은 항목 가운데 주소가 가장 낮은 것과 가장 높은 것).
4. **제안**: 사실에서만 다음 탐침 후보 셋 안팎을 보여 사용자 결정으로 여쭙니다.
5. **앞 검증기**(D246) verify996 본문 33 / 35 예측.

### 997.3 하지 않는 것
실기 run, 07·10_tools 변경, 받아들임, 커밋은 하지 않습니다. `scsi_control` 묶음을 다시 열지 않고, §944 항목 경계·`refs` 도 다시 해독하지 않습니다(표본 둘의 원본 명령만 따로 해독해 맞댐). 앞 기록·스크립트·검증기는 바꾸지 않습니다.

### 997.4 codex 교차검토(gpt-6.1-sol, 읽기 전용, 997.1–997.3 코딩 전, 2026-12-08) 판정
- 회신은 "구체적인 문제 없음" 과 사실 주장 다섯이었습니다. 지적이 없다는 것은 근거가 아니므로, 주장마다 제가 연 파일·돌린 명령으로 확인했습니다. 셈 주장은 코딩 뒤 `scope997.py` 실행 결과(`s1.json` = `s2.json`)를 §990 기록과 맞대어 확인했습니다.
- 내 오류는 이번 단계에서 찾지 못했습니다.

| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 997.1 의 셈(582/134,336/85/82, 밖 511/114,204/85/81, 조각 16, 닫힌 행 47, 부름 1·24·1, le 조각)이 조사 술어로 다시 셈과 같음; 근거 줄 `scope990.py:69` | 실행 결과: 남은·밖·조각 수, `small_closed_change_990` = 49→47(새로 닫힘 없음, 빠짐 sparc-249·396), 조각 셋의 `callers` 가 26→25·88→64·9→8, 새 조각 [0xf00c2f04, 0xf00c3118) total 2·inside 0·other_remaining 0·elsewhere 2. `scope990.py:69` 를 여니 `rem = …` 줄이고, 닫힌 행 술어는 172–174 줄 근처 | ⚖️ 셈은 사실, 인용 줄은 어긋남 |
| NEW 에 셋을 더해도 단정이 깨지지 않음(kdp 이름 없는 항목의 꼴; `scope990.py:52`) | `scope990.py:52–54` 를 엶(`assert u['address'] not in accaddr`, `(plan, u['size'])`). 실제 실행 rc 0 두 번, `added_unnamed` 에 0xf009444c·0xf009450c(994, 192) | ✅ 사실 |
| 새 이름으로 이웃 표지가 더 바뀌는 조각은 없고, 줄어든 le 조각의 `before` 만 바뀜(`label()` `:108`) | `scope990.py:108` 이 `def label(e):` 임을 엶. 실행 결과를 §990 기록과 맞대니, 남은 15 조각은 `callers` 말고 바뀐 칸이 없고, 새 조각의 `before` 는 `['accepted', '0xf00c2eec', ['_debugger_le_init'], [992]]` | ✅ 사실 |
| verify996 은 33/35(DECISIONS·git 둘만 BAD; `verify996.py:323`) | `verify996.py:323–324` 를 엶. 직접 실행 `scratch/p997/_verify996-now.out` 33/35, BAD 는 "D333 last" 와 git | ✅ 사실 |
| verify990 대비 빠진 검사 없음; 묶음 전체 같음 검사(`verify990.py:93`)를 유지할 것 | `verify990.py:93–94` 를 엶(`g == R85['scsi_control_group']`). 실행 결과의 묶음 객체 = §990 기록 것(True) | ✅ 채택: verify997 은 §985·§990 기록 모두와 묶음 같음을 봄 |

### 997.5 결과(2026-12-08; 읽기 전용, 07·10_tools 불변, 실기 run 없음; 기록 `09_validation/reconstruction/m4-sparc-m4cscope5-997-20261208.json` 90cf7a8e)
- **내 오류**: 이번 절에서는 찾지 못했습니다. 예측(997.1)은 모두 실행 결과와 같았습니다.
- **조사**: `scratch/p997/scope997.py`(233c9519; §990 스크립트와의 차이 `scope997-vs-990.diff` 77 줄)를 `python3 -B` 로 두 번 돌렸고, 결과가 바이트째 같았습니다(`s1.json` = `s2.json`).
- **남은 장부**: §962 의 711 항목에서 이름 121·이름 없는 8 의 129 항목(21,144 B)을 빼 **582 항목·134,336 B·이름 없음 85·82 행**입니다.
  - `scsi_control` 묶음 안은 §985·§990 과 같습니다(71·20,132 B; 묶음 객체 전체가 같음).
  - 밖은 **511 항목·114,204 B·85·81 행**, 장부 조각 **16** 개입니다.
  - §990 대비: 조각 0(kdp)·5(sparc-354)가 통째로 빠지고, le 조각은 [0xf00c2f04, 0xf00c3118) 532 B(이름 없는 두 항목, 앞 이웃 `_debugger_le_init` 992, 뒤 이웃 M6 `_probeNativeDevices`, 자료 후보 없음)로 줄었습니다. 나머지 조각은 경계·항목·자료·이웃이 같습니다.
  - 부름은 조각 셋에서 `other_remaining` → `elsewhere` 로 1·24·1 개 옮겨졌습니다(예측대로).
- **작은 닫힌 행**: 47 개(구간 밖 46). §990 대비 새로 닫힌 행은 없고, sparc-249·sparc-396 이 빠졌습니다.
- **독립 검증** `scratch/p997/verify997.py`(프로젝트 도구 없음) **26 / 26**(`_verify997.out`). 표본은 990.2 규칙(`__data` 후보가 있고 이름이 있는 남은 항목 222 개의 처음과 끝)으로 `_sparc_hardclock`·`_msinput` 이 골라졌고, 손 해독한 `__data` 주소가 §944 `refs` 와 같았습니다.
- **앞 검증기**(D246) verify996 본문 **33 / 35**(`_verify996-after997.out`; 예측대로 "D333 last" 와 git 만 BAD).
- **다음 탐침 후보**(`scratch/p997/_candidates.out`; 장부 단서이며 원래 파일 경계의 증거가 아님):
  1. **sparc-394 마우스 조각** [0xf00c2400, 0xf00c2e30) 2,608 B:
     - 행 하나, 항목 10(이름 다섯 `_sunmouse_init`·`_msopen`·`_msclose`·`_msinput`·`_mstrynextbaudrate`, 이름 없는 다섯).
     - 뒤 이웃은 받아들인 `_ev_lock`, 앞 이웃은 M6 `-[SUNMouse getResolution]` 입니다.
     - `__data` 후보 26(범위를 밖의 458 항목이 참조, 같은 주소 11), 이름 없는 대상 부름 9, 간접 부름 4.
  2. **sparc-386 키보드 조각** [0xf00c0bdc, 0xf00c17b8) 3,036 B:
     - 행 하나, 항목 21(이름 없는 여섯), 양옆 M6(TYPE5Keyboard·PCPointer) 입니다.
     - `__data` 후보 12(같은 주소 25), 이름 없는 대상 부름 18, 부름 42 가운데 36 이 조각 안입니다.
  3. **sparc-356 peek/poke 조각** [0xf00b25d0, 0xf00b374c) 4,476 B:
     - 행 하나, 항목 24(이름 없는 다섯), 앞 이웃은 받아들인 `_mmrw`, 뒤 이웃은 `scsi_control` 묶음의 `_esp_identify` 입니다.
     - `__data` 후보 43(같은 주소 5), SCCS 구간 7·9.
  - 그 밖:
    - 이름 없는 작은 창 둘(le 뒤 532 B, sparc-369 뒤 252 B)은 M6 쪽에서 불려 ObjC 파일의 일부일 수 있습니다.
    - M6 사이 한 함수짜리 조각 여섯은 §990 과 같습니다.
    - 큰 조각 넷(52,880·26,980·11,368·5,956 B)은 여러 SCCS 구간을 참조합니다.
- **다음**: 탐침 단위는 사용자 결정입니다. §997·D335 는 커밋하지 않았습니다.

## 998. M4-SPARC-68 — D336: sparc-394 마우스 조각(`_sunmouse_init`…`_mstrynextbaudrate` 10 항목)의 바이트 탐침(코딩 전 계획, 2026-12-08; 07 불변, 실기는 컴파일만) — 계획 전 사실에서 단위 문제 발견, 사용자 결정 대기

### 998.1 사실(python; `scratch/p998/facts998.py` → `_facts.out`, `facts998b.py` → `_factsb.out`, `facts998c.py` → `_factsc.out`)
- **내 오류(먼저)**:
  - §997.5 에서 마우스 조각을 "가장 작고 한쪽 이웃이 받아들인 것" 이라며 권했습니다. 그런데 이 조각이 M6 ObjC 파일과 한 컴파일 단위인지는 보지 않았습니다. 아래 사실로 보면 한 단위입니다.
  - §996·§997 절 제목의 일련번호를 M4-SPARC-64·65 로 잘못 적었습니다(§994·§995 와 겹침). 66·67 로 고쳤습니다. 제목 문자열에 기대는 검증기·도구는 없습니다(`10_tools/reconstruction/*.py`·`scratch/p9*/*.py` grep: docstring 넷뿐이고 모두 다른 절).
  - 이름 검색 한 번(`grep -r … 01_resources`)이 `gpl/linux` 디렉터리도 훑었습니다. 맞는 줄은 없었고 아무 내용도 보지 않았습니다. 앞으로는 그 디렉터리를 검색에서 뺍니다(D055).
- **텍스트** [0xf00c2400, 0xf00c2e30) 2,608 B, 항목 10:
  - 이름 있는 외부 다섯: `_sunmouse_init` 88, `_msopen` 488, `_msclose` 88, `_msinput` 684, `_mstrynextbaudrate` 60.
  - 이름 없는 다섯: 0xf00c2698 80(ttyflush 부르는 버퍼 비움), 0xf00c2994 560(timeout 처리기; 속도 제한·jitter), 0xf00c2bc4 72(tp → `msdata` 찾기, 없으면 "mstptomsd called with unknown tp %X"), 0xf00c2c0c 40(9 ↔ 12 바꿈), 0xf00c2c34 448(보율 바꿈·`log`).
  - 부름: `_sunmouse_init` ← `_kbdopen+312`, `_msinput` ← `_zsa_process+564`, `_mstrynextbaudrate` ← `_zsa_process+364`, `_msclose` 는 직접 부름 없음.
  - 원본 글은 참조 트리에 없습니다(`01_resources`·`07_kernel` 이름 검색; 07 `zs_async.c:135` 의 extern 선언과 791 줄 부름만 있음).
- **한 컴파일 단위 `bsd/dev/sparc/SUNMouse.m` 의 끝부분임**:
  - `__OBJC,__module_info` 19 번 모듈은 `…/mk-183.34/bsd/dev/sparc/SUNMouse.m`(클래스 `SUNMouse`, 상위 `PCPointer`)입니다(§795 기록 `m0-objc-sparc-p795-20261112.json`). 차례는 `PCPointer.m`(17)·`TYPE5Keyboard.m`(18)·`SUNMouse.m`(19)·`driverkit/sparc/autoconf_sparc.m`(20) 입니다.
  - 텍스트 [0xf00c1fe8, 0xf00c2e30) 3,656 B 는 다음 차례입니다(§944 항목).
    - M4 `_MouseIntHandler`(312 B, sparc-390).
    - M6 `-[SUNMouse interruptHandler]`, 이름 없는 M6 하나, `-[SUNMouse mouseInit:]`, `-[SUNMouse free]`.
    - M4 `_zsintr_ms`(52 B, sparc-392).
    - M6 `-[SUNMouse getHandler:level:argument:forInterrupt:]`, `-[SUNMouse getResolution]`.
    - 이 조각 10 항목.
    - 앞은 `TYPE5Keyboard` 메서드, 뒤는 받아들인 `_ev_lock`(§961, `EventShmemLock.s`) 입니다.
  - **`__data` [0xf0121118, 0xf01213c0) 680 B 의 배치**(앞 객체의 글은 0xf0121115 에서 끝남, 뒤는 받아들인 `_lebuf_ops`):
    - 외부 변수 일곱: `_ms_jitter_thresh` 0, `_ms_speedlimit` 8, `_ms_speedlaw` 1, `_ms_maxspeed` 32, `_msjitterrate` 12, `_MS_BUF_BYTES` 4096, `_MS_DEBUG` 0. 이 조각이 씁니다.
    - 기호 없는 0xf0121134(4 B, 0): `_MouseIntHandler`·`_zsintr_ms` 가 씁니다.
    - 글 [0xf0121138, 0xf0121268): "mouseThread: …"·"SUNMouse"·"mouseInit: …" 따위입니다. `-[SUNMouse mouseInit:]` 가 0xf0121188·198·1c8·1d8·210 을 씁니다.
    - 글 [0xf0121268, 0xf01213c0): "no mouse device present."·"Mouse buffer flushed when overrun."·"mstptomsd called …"·보율 글 들입니다. 이 조각이 씁니다.
  - `-fwritable-strings` 에서 GCC 2.7 은 초기값 있는 변수를 정의 자리에서, 글을 그 함수를 컴파일할 때 `__data` 에 냅니다. 이 꼴(변수 → ObjC 메서드 글 → 조각 글)은 한 파일에서 변수를 맨 위에 두고 메서드 뒤에 C 함수를 둔 배치와 맞습니다. **C 함수만 담은 파일로는 이 배치를 낼 수 없습니다.** ObjC 메서드 글 304 B 가 그 사이에 있기 때문입니다.
- **`__common` 참조**: `_msdata`(0xf013f750, 원소 0x34 B 하나), `_msjittertimeout`, `_ms_overrun_cnt`, `_ms_overrun_msg`, `_ms_speed_count`, `_mousedev`, `_zs_tty`, `_active_u`, 그리고 `_cdevsw`·`_hz`(`__data`, 남의 것).
- **다른 후보 둘**:
  - sparc-386 키보드 조각도 `+[PCPointer probe:]` 와 `-[TYPE5Keyboard interruptHandler]` 사이에 있어, ObjC 파일(`TYPE5Keyboard.m` 또는 `PCPointer.m`)과 한 단위일 수 있습니다(따로 보지 않음).
  - sparc-356 peek/poke 조각은 앞이 받아들인 C(`_mmrw`, `mem.c`), 뒤가 `scsi_control` 묶음의 `_esp_identify` 로, 이웃에 ObjC 항목이 없습니다(§997 기록).
- **뜻**: 이 조각을 07 에 받아들이려면 단위가 `SUNMouse.m` 전체여야 합니다. 그 안에는 M4 C 셋(조각·`_MouseIntHandler`·`_zsintr_ms`)과 M6 ObjC 메서드 여섯, `__OBJC` 절들이 있습니다. 이는 M6 범위입니다(§790 총괄 6, 사용자 지시 "ObjC 객체는 intel 버전을 응용해서 사용해도 될겁니다").
- **다음**: 탐침 범위를 사용자께 여쭙니다. 998.2 이하는 결정 뒤에 씁니다.

### 998.2 결정
- D337(사용자 "peek/poke 로 바꿈 (Recommended)"): 마우스 탐침은 하지 않고 §999 에서 sparc-356 peek/poke 조각을 탐침합니다. `SUNMouse.m` 전체(M6 포함)는 뒤의 M6 작업에서 다룹니다.

## 999. M4-SPARC-69 — D337: sparc-356 peek/poke 조각(`_peek`…`_obio_match` 24 항목)의 바이트 탐침, 네 단위와 합친 꼴 셋(코딩 전 계획, 2026-12-08; 07 불변, 실기는 컴파일만; §980 `__bss` 판정에 §995 꼴 단위·꼴을 더함)

### 999.1 사실(python; `scratch/p999/facts999.py` → `_facts.out`, `facts999b.py` → `_factsb.out`, 셈 `calc999.py` → `_calc.out`, 고정 값 `_pins.out`)
- **텍스트** [0xf00b25d0, 0xf00b374c) 4,476 B, 항목 24(이름 있는 외부 19, 이름 없는 다섯).
  - 앞은 받아들인 `mem.c` 의 `_mmrw`(끝이 바로 T0), 뒤는 `scsi_control` 묶음의 `_esp_identify` 입니다. ObjC 모듈 항목은 이웃에 없습니다(§944 항목). 같은 행 sparc-356 이 `_esp_identify` 부터 묶음으로 이어지지만 그 쪽은 §985 대로 따로 둡니다.
  - 자료·bss·간격으로 네 덩이로 나눕니다(단위 경계 가설):
    - **P** [0xf00b25d0, 0xf00b28b0) 736 B: `_peek` 112, `_peekc` 104, `_peekl` 112, `_pokel` 136, `_poke` 136, `_pokec` 136.
    - **M** [0xf00b28b0, 0xf00b2c3c) 908 B: `_getmemlist` 764, `_searchpromtree` 144.
    - **D1** [0xf00b2c3c, 0xf00b3520) 2,276 B, 14 항목:
      - `_path_getdecodefunc` 84, `_path_getencodefunc` 116, `_path_getmatchfunc` 84.
      - 이름 없음 0xf00b2d58 96(이름 조각 복사: '\0'·':'·'/'·'@' 에서 멈춤).
      - 이름 없음 0xf00b2db8 220(`walk_layer` 되부름: 이름 맞춤, "sd"·"sr" 특례, match 함수 또는 `_obio_match`).
      - 이름 없음 0xf00b2e94 92(`walk_layer(dip->devi_slaves, 위 함수, &묶음)`).
      - `_path_to_devi` 316, `_path_to_nodeid` 36, `_path_to_subdev` 60, `_get_part_from_path` 152.
      - 이름 없음 0xf00b3124 140(`walk_devs` 되부름: 이름·단위 맞춤).
      - `_path_findnodebyname` 92, `_devi_to_path` 636.
      - 이름 없음 0xf00b3488 152(`_hex_unit_devices` 목록에서 앞 두 글자 `strncmp`).
    - **D2** [0xf00b3520, 0xf00b374c) 556 B: `_obio_encode_reg` 304, `_obio_match` 252.
  - 부름: P 여섯·`_getmemlist`·`_path_getdecodefunc`·`_path_to_nodeid`·`_path_to_subdev`·`_devi_to_path`·`_obio_*` 는 직접 부름이 없습니다. `_path_to_devi` 는 prom 함수 일곱, 받아들인 `_findcons`, `_path_to_nodeid` 에서, `_get_part_from_path` 는 `_prom_get_boot_dev_part` 에서, `_path_findnodebyname` 은 `_initrootnet`·`_devi_to_path` 에서 불립니다. `_obio_*` 는 `_dev_path_opstab` 의 포인터 낱말(12 개)과, D1 안의 대체 간접 부름 주소(`_obio_match` 0xf00b2e64, `_obio_encode_reg` 0xf00b3348 의 `sethi/or`)로 가리켜집니다.
- **해독 요지**(`_facts.out`; 원본 바이트에서 읽음, 참조 글 없음):
  - **P**: 함수마다 `saved = nofault; nofault = &jb; if (setjmp(&jb)) …`(`_nofault` 0xf0119944·`_pokefault` 0xf0119948 은 남의 외부 `__data`; `saved` 0xf013178c·`jb` 0xf0131790 은 기호 없는 `__bss`).
    - `peek`·`peekc`: 실패 −1, 아니면 `val = *a`(낱말 국소 %fp−12) 뒤 `& 0xffff`·`& 0xff`.
    - `peekl(a, v)`: `*v = *a`, 0.
    - `poke*`: `pokefault = -1; *a = v; flush_writebuffers_to(a); r = (pokefault == 1)`, setjmp 쪽 r = 1, 끝에 `pokefault = 0; nofault = saved`.
    - 인자는 setjmp 때문에 틀에 둡니다(`poke` 의 short 인자는 %fp−10 반낱말, `pokec` 는 %fp−9 바이트).
  - **M**:
    - `getmemlist(name, prop)`: 정적 버퍼 포인터(0xf011dd24, 처음 0)가 0 이면 `prom_alloc(0, 0x1000)`, 남은 크기 정적(`__bss` 0xf0131798) = 0x1000; `searchpromtree(prom_nextnode(0), name, buf)`; debug(0xf011dd20) 이면 "Found %s:%s at node %x\n".
    - `n = getproplen(node, prop) / 12`(.udiv); n 이 0 이면 0 을 돌려줍니다. `n*24` 가 남은 크기보다 크면 `panic("memlists too big")`, 목록 영역을 0 으로 채운 뒤 남은 크기가 속성 길이보다 작으면 두 번째 `panic("memlists too big")`; 바이트 0 채움 고리 둘(인라인 bzero 꼴); 두 번째 영역에 `prom_getprop`.
    - bustype 이 0 이 아닌 regspec 은 건너뛰고, 12 B regspec 을 24 B 목록 원소(`ldd`/`std` 2 낱말 짝 셋)로 정렬 삽입하고, 이어 `next` 포인터를 엮습니다. debug 일 때 "Chunk %d: …".
    - `searchpromtree(node, name, buf)`: `*buf = 0; prom_getprop(node, "name", buf); strcmp` 같으면 node; 형제·자식을 되부름.
  - **D1**: debug 낱말 0xf011dda0(0, 기호 없음)이 켜지면 printf. `_dev_path_opstab`(16 B 원소: 이름, decode, encode, match)을 이름 `strcmp` 로 찾는 세 함수, 경로 문자열 해석(`path_to_devi`: 국소 128 B 둘, '/' 건너뜀, '@' 뒤 주소), `devi_to_path`(국소 256 B 둘, 부모 사슬, `sprintf` "/%s%s"·"/%s@%s%s"·"/%s%s", 끝에 ":%c"), `path_to_nodeid`(devi+0x28), `path_to_subdev`(':' 찾기), `get_part_from_path`(끝에서 ':' 뒤 한 글자 'a'..'z' → 0..25, '0'..'9' → 0..9), `walk_devs`·`walk_layer`(받아들인 `_walk_devs` 0xf00b0cc0·`_walk_layer` 0xf00b0d14) 부름.
  - **D2**: debug 낱말 0xf011dfb8(0)이 켜지면 printf. `obio_encode_reg(dip, buf)`: `*buf = 0`, 부모 없음 −1, `nodeid + 1 <= 1`(부호 없음) 이면 0, `getproplen`/`getlongprop(nodeid, "reg")`, 없으면 1, 있으면 `reg[0]`·`reg[1]` 을 읽어 둔 뒤 `kfree` 를 먼저 부르고 `sprintf(buf, "%x,%x", …)`, debug 출력(해제한 버퍼의 `reg[1]` 을 다시 읽음), 1. `obio_match(dip, addr)`: `atou` 둘(',' 건너뜀), `getlongprop(nodeid, "reg")`, 없으면 0, debug 출력, `bustype == reg[0] && addr == reg[1]`, `kfree`.
- **`__data`**(SCCS 구간 9 안):
  - **M** [0xf011dd20, 0xf011dda0) 128 B: 0 낱말 둘(debug·버퍼 포인터, 기호 없음), 글 다섯("Found %s:%s at node %x\n"·"memlists too big" 두 번·"Chunk %d: addr %x bustype %x size %x\n"·"name"), 쓴 길이 125. 앞은 받아들인 `mem.o` 의 "mmrw"(0xf011dd18, 0xf011dd1d 에서 끝남).
  - **D1** [0xf011dda0, 0xf011dfb8) 536 B: 0 낱말 하나 뒤 글 20, 쓴 길이 530, 재배치 없음.
  - **D2** [0xf011dfb8, 0xf011e198) 480 B, 쓴 길이 480(마지막 NUL 이 0xf011e197):
    - debug 0 낱말(기호 없음).
    - `_dev_path_opstab`(외부, 0xf011dfbc): 원소 여섯 + 0 원소. 이름 포인터 여섯이 뒤의 글 "espdma"…"obio"(0xf011e030–e060, 거꾸로 차례)를 가리키고, encode·match 포인터 열둘이 D2 텍스트를 가리킵니다.
    - `_hex_unit_devices`(외부, 0xf011e068, 0 낱말), 이어 글 11.
    - 뒤는 `scsi_control` 묶음의 `_esp_step567`(0xf011e198) 입니다.
  - **경계 단서**:
    - D1 의 마지막 글은 0xf011dfb2 에서 끝납니다. 같은 파일이면 다음 `int` 는 4 B 맞춤 자리 0xf011dfb4 에 올 것인데, 실제는 0xf011dfb8 입니다(8 B 맞춤 = 새 객체의 시작으로 봄). §995 consconf 의 정적 반낱말이 글 바로 뒤 0xf011d17a 에 놓인 것과 같은 규칙으로 봅니다. 꼴 D12 의 탐침으로 이 가설을 확인합니다.
    - M/D1 경계(0xf011dda0)와 P/M 은 4 B·8 B 맞춤이 같아 바이트 배치로 가를 수 없을 것입니다.
- **`__bss`**: P [0xf013178c, 0xf0131798) 12 B(`saved` 4 + `label_t jb` 8, 기호 없음), M [0xf0131798, 0xf013179c) 4 B(기호 없음), 다음은 받아들인 `scsi_resource.o` 의 `__bss` 0xf013179c(§981). `label_t` 는 바탕의 `bsd/sparc/label_t.h`(실기 `/NextDeveloper/Headers`, `int val[2]` = 8 B).
- **`__common` 참조**: `_top_devinfo` 만(D1). 그 밖의 외부는 함수와 남의 `__data`(`_nofault`·`_pokefault`)입니다.
- **이웃 글**: 받아들인 `consconf.c` 가 `struct dev_info`(+0 parent, +4 next, +8 slaves, +12 name, +20 reg, +40 nodeid, +44 unit)·`struct regspec`(12 B)를 가칭으로 둡니다. 참조 트리에 이 함수 이름의 글은 없습니다(`grep -r --exclude-dir=linux`; `consconf.c` 의 `path_to_devi` extern 만).
- **바탕**: `m3p996-stage`(922 파일, manifest 66d52a87…; §996 기록 4d632301 의 입력과 같음), 지문 `08_build/artifacts/m3p996/tools-post.txt`(999e6571). 탐침 경로 넷과 같은 이름의 파일은 바탕에 없습니다(`_pins.out`).
- **이름**: 가칭 static·변수 이름 17 개는 이미지 이름이 아닙니다(`_calc.out`).
- **앞 검증기 기준점**(D246): verify997 본문 지금 25 / 26(`scratch/p998/_verify997-now.out`; D336 이 더해져 "D335 last" 만 BAD; D337 뒤에도 같은 하나).

### 999.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_ppm.py`; §980 `m4_sparc_rdm.py` 의 단위 판정(텍스트·자료·`__bss`)을 단위 사양으로 일반화하고 §995 꼴의 꼴 묶음을 더함)
1. **후보 글**(`scratch/p999/iter/pNN/`; 원본 바이트에서 씀, D024·D237): 몸 넷 `peekpoke.c`(P)·`memlist.c`(M)·`devpath.c`(D1)·`obio.c`(D2) 과, 그것을 이어 붙인 합친 단위 셋 `peekmem.c`(P+M)·`memdev.c`(M+D1)·`devobio.c`(D1+D2)을 둡니다. 글은 §995 꼴로 머리 하나(#import·가칭 구조·extern; 끝에 MARK)와 몸 넷으로 만들고, 도구의 `compose` 가 단위마다 머리 + 몸(합친 단위는 머리 + 몸 둘)을 바이트 그대로 잇습니다. 구조 정의가 되풀이되지 않습니다(999.4 지적 5).
   - 경로(가칭): `src/bsd/dev/sparc/<이름>.c`, 모두 바탕에 없는 새 경로입니다.
   - 첫 가설:
     - P: `static label_t *saved_jb; static label_t jb;` 같은 파일 static(차례는 바이트로 봄), 인자는 원본 형(`short *`·`char *`·`long *`).
     - M: `static int memlist_debug = 0; static char *memlistbuf = 0;`(`__data`), `static u_int memlistsize;`(`__bss`).
     - D1: `static int path_debug = 0;`, `extern struct dev_path_ops dev_path_opstab[]; extern char *hex_unit_devices[];`.
     - D2: `static int obio_debug = 0;`, `struct dev_path_ops dev_path_opstab[] = { {"obio", 0, obio_encode_reg, obio_match}, … {0} }; char *hex_unit_devices[] = { 0 };`.
     - 구조·필드·static 이름은 가칭이고, `struct dev_info` 는 `consconf.c` 의 가칭 꼴을 옮깁니다.
2. **꼴**: F4 = P | M | D1 | D2(주 꼴), PM = P+M | D1 | D2, MD1 = P | M+D1 | D2, D12 = P | M | D1+D2. 꼴은 그 단위가 모두 지지될 때 지지됩니다. D12 는 위 경계 단서대로 자료가 맞지 않을 것으로 예측합니다(예측이 틀리면 그대로 적음).
3. **단위 판정**(rdm 꼴 일반화):
   - 절은 단위에 있어야 할 것 정확히(P: `__text`+`__bss`; M: `__text`+`__data`+`__bss`; D1·D2: `__text`+`__data`; 합친 단위는 합집합).
   - 텍스트 정의는 단위 함수가 상대 자리에 있어야 합니다(이름 없는 다섯은 국소 가칭, 나머지는 외부).
   - 자료·bss 정의:
     - 외부는 원본 것 정확히(`_dev_path_opstab`·`_hex_unit_devices`).
     - 국소는 단위 사양의 자리에 있어야 하고 이미지 이름이면 안 됩니다. bss 국소의 자리는 기록만 하고 판정하지 않습니다. 원본에 기호가 없어 바이트로 가를 수 없기 때문입니다.
   - `__data` 재배치는 D2 의 18 자리 정확히(VANILLA 4 B; 텍스트 열둘·자료 여섯)이고, 다른 단위는 없어야 합니다.
   - 그 밖 기호: 원본 이름의 외부 미정의(값 0) 또는 외부 COMMON(`_top_devinfo`).
   - 외부 재배치가 국소를 가리키지 않아야 하고, 국소 재배치의 대상이 제 구역 안이어야 하며(`targets_inside`, `m4_sparc_fbm` 꼴), 고정 자리가 맞춤의 배수여야 합니다.
   - `__data`:
     - 길이가 단위 범위 안이어야 합니다(M 125–128, D1 530–536, D2 480, MD1 658–664, D12 1012–1016(원본 구간 1,016 B; 같은 객체면 1,012 로 봄)).
     - 재배치 밖 바이트 = 원본, 글 모두 제자리, 재배치는 L1 이 셈, 원본 나머지 0 이어야 합니다.
   - L1(`l1_sparc`; 텍스트·자료·bss 를 원본 자리에 고정): OBJECT_MATCH 이면 'supported'. 함수가 모두 MATCH 이되 bss 를 쓰는 함수만 `MATCH_UNVERIFIED` 이고 이유가 정확히 `['__DATA,__bss: unverified']` 이면 'text and data supported, bss unverified' 입니다(P 는 여섯, M 은 `_getmemlist`). 그 밖은 'not supported' 입니다.
   - `-M`·컴파일 stderr 빈 것.
4. **도구**(`m4_sparc_rdm.py` 를 옮겨 고침; 차이 `scratch/p999/ppm-vs-rdm.diff`):
   - 바탕 `m3p996-stage`(pin 66d52a87…, §996 기록 입력과 같음을 단정), 지문 기준 `m3p996/tools-post.txt`, 앞 기록 §996(4d632301), MAX_ITER 12.
   - 단위마다 `-M`·컴파일 두 줄(G1X `machdep.c` 줄에서 원본 경로만 바꿈), run `m4p999-sparc-pNN`, 출력 `P999pNN__<열쇠>__<단위>.o`.
   - `original_ok`: 함수 24 의 자리·연속, [T0, T1) 안 기호가 정확히 외부 이름 19, `_mmrw` 끝 = T0, T1 에 `_esp_identify`; 자료 세 구간 안 기호가 정확히 `_dev_path_opstab`·`_hex_unit_devices`, 글 42 의 자리(M 5·D1 20·D2 17), D2 포인터 낱말 18 의 값, 그 밖 0 아닌 낱말 없음; `__bss` [0xf013178c, 0xf013179c) 안 기호 없음, 0xf013179c 에 다음 객체가 쓰는 자리.
   - 시험 `test_m4_sparc_ppm.py`(순수 함수와 원본 검사, 음성 사례).
5. **실기** `scratch/p999/run999.sh`(`run995.sh` 꼴): 돌리기 전 LOCK·gnfsd 확인, 지문 앞뒤, RUN 14·EXPECT 7.
6. **되풀이**: 꼴 F4 가 지지(또는 bss 만 미검증)되지 않으면 원본 해독과 객체 해독을 맞대어 까닭을 적고 몸을 고칩니다(최대 12; 되풀이마다 이 절에 적음). 네 단위가 모두 같은 되풀이에서 지지되면 멈추고, 합친 꼴 셋의 결과를 그대로 적습니다.
7. **기록**: 마지막 되풀이의 비교를 두 번 돌려 바이트째 같으면 `09_validation/reconstruction/m4-sparc-ppm-999-20261208.json` 에 둡니다.
8. **독립 검증** `scratch/p999/verify999.py`(verify995 의 Mach-O 읽기·재배치 평가를 옮김; 프로젝트 도구 없음): 기록·run·지문·스테이지(= 바탕 + 후보 일곱), 원본 검사, 단위마다 구역·정의, 텍스트·자료 재배치 평가(텍스트·자료를 원본 자리에, bss 는 자리만 가정), `__data` 바이트, 합친 글 짜임, 결정·계획·git.
9. **앞 검증기**(D246) verify997 본문 예측: **24 / 26** 입니다. "D335 last" 가 BAD 이고, 새 도구 파일 둘(`m4_sparc_ppm.py`·`test_m4_sparc_ppm.py`)이 `git status` 에 `??` 로 나타나 07·10_tools git 검사도 BAD 가 됩니다.

### 999.3 하지 않는 것
07·`stage_sparc.py`·앞 기록·도구·검증기는 바꾸지 않고, 링크·부팅·받아들임·커밋도 하지 않습니다. 원래 파일 이름과 나눔(꼴 넷 가운데 어느 것인지), 구조·필드·static 이름, bss 국소의 차례는 이 탐침으로 정하지 않습니다(바이트로 가를 수 없으면 07 반영 때 사용자 결정). `__bss` 자리는 미검증으로 남을 수 있습니다(07 반영 때 §825·D188 또는 reference-inferred 꼴을 따로 결정). SunOS 등 참조 글은 쓰지 않으며 Linux 글은 보지 않습니다(D055).

### 999.4 codex 교차검토(gpt-6.1-sol, 읽기 전용, 999.1–999.3 코딩 전, 2026-12-08) 판정과 계획 고침
- **내 오류(먼저)**:
  1. 글 수를 43(D1 25·D2 뒤쪽 13)으로 적었으나 42(M 5·D1 20·D2 17, D2 뒤쪽 11)입니다.
  2. D2 쓴 길이를 479 로 적었는데, `calc999.py` 가 마지막 0 아닌 바이트까지만 셌기 때문입니다. 마지막 NUL 까지 480 입니다.
  3. `_path_to_devi` 의 부르는 쪽에서 `_path_to_nodeid` 를 빠뜨렸습니다(제 `_facts.out` 에는 있었음).
  4. `_obio_*` 가 표 포인터로만 가리켜진다고 적었으나, D1 안의 대체 간접 부름 주소도 있습니다.
  5. M 의 두 번째 panic 과 bustype ≠ 0 건너뜀을 빠뜨렸습니다.
  6. D2 `obio_encode_reg` 의 `kfree` → `sprintf` 차례를 거꾸로 적었습니다.
  7. 머리를 몸마다 두면 합친 글에서 구조 정의가 되풀이되어 C 로 틀립니다.
  - 모두 999.1–999.2 에서 고쳤습니다.
- 회신의 주장 여섯은 제가 연 줄·돌린 python(`scratch/p999/check999.py` → `_check.out`)으로 확인했습니다. 질문 2(D1/D2 경계)·3(ObjC·이웃 단위)·4(verify997 예측)에는 회신이 없었습니다. 침묵은 근거가 아니므로, 2 는 탐침의 꼴 D12 로, 3 은 999.1 의 §944 이웃 항목으로, 4 는 실행으로 봅니다.

| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 글 M 5·D1 20·D2 17 = 42, D2 뒤쪽 11, D2 쓴 길이 480(NUL 0xf011e197), D12 1,016 | `_check.out`: M 5(끝 0xf011dd9d, 125)·D1 20(끝 0xf011dfb2, 530)·D2 끝 0xf011e198 = 480, `_hex_unit_devices` 뒤 11. D2 의 스캔 24 가운데 7 은 포인터 바이트 조각이고, 이름 글 6 + 11 = 17. python: 5+20+6+11 = 42. D12 원본 구간 1,016, 같은 객체면 1,012 | ✅ 채택(D12 범위 1012–1016) |
| `_path_to_devi` ← `_path_to_nodeid`(`_facts.out:1132`); `_obio_*` 주소가 대체 간접 부름에 쓰임(`:550`·`:863`) | `_facts.out` 의 부름 줄에 `('0xf00b3030', '_path_to_nodeid+4')`; `_check.out`: `0xf00b3650` 이 0xf00b2e64, `0xf00b3520` 이 0xf00b3348 에서 만들어짐 | ✅ 채택. 인용 줄 번호는 열어 맞대지 않았고, 근거는 제 출력입니다 |
| M: `n*24` 예약 뒤 남은 크기 < 속성 길이이면 panic, bustype ≠ 0 건너뜀(`:246`·`:299`) | 해독 0xf00b29c8 `cmp %o2,%l2; bcc` → 0xf00b29d8 `panic`(0xf011dd58); 0xf00b2a74 `ld [%l0]`·`bne,a` → `inc %i1` | ✅ 채택 |
| D2 `obio_encode_reg`: 필드 저장 → `kfree` → `sprintf`, debug 가 해제한 버퍼를 다시 읽음(`:1036`) | 0xf00b35cc 지연 칸 `ld [%l1],%l0`, 0xf00b35fc `ld [%l1+4],%i0`, 0xf00b3600 `call _kfree`, 0xf00b3618 `call _sprintf`, 0xf00b3638 `ld [%l1+4]` | ✅ 채택 |
| 합친 글에서 구조 정의 되풀이는 틀림(계획 줄 3127) | C89 에서 같은 범위의 `struct` 태그 재정의는 오류(사실); 제 문장이 "겹치는 선언 그대로" 였음 | ✅ 채택: §995 꼴 머리 하나 + 몸 |
| 판정에 국소 재배치 대상의 구역 안 검사(`targets_inside`)가 빠짐(`m4_sparc_fbm.py:141`·`:219`) | `m4_sparc_fbm.py:141` `def reloc_targets`, `:219` `targets_inside=all(t[5] for t in targets)` 를 엶. `l1_sparc.py:129–133` 은 절 배치만 봄 | ✅ 채택(관문에 더함) |

### 999.5 결과(2026-12-08; p03 에서 꼴 F4·PM·MD1 지지, D12 는 예측대로 지지 안 됨, 07 불변, 실기는 컴파일만; 기록 `09_validation/reconstruction/m4-sparc-ppm-999-20261208.json` 87c699f8)
- **내 오류(먼저)**(999.4 의 일곱에 이어):
  - (8) 시험 `test_m4_sparc_ppm.py` 의 맞춤 기대값을 처음에 머리로 셈해 `[5, 2, 4, 2]` 로 적었습니다. python 으로 다시 셈한 값은 `[5, 3, 4, 3]` 입니다. 시험이 실패해 드러났고, 기대값은 python 출력으로 고쳤습니다.
  - (9) 같은 시험의 D12 자료 검사에서 유효 길이를 1,016 하나로 보았으나, 원본 끝 바이트(1,015)가 NUL 이라 1,015 도 "원본 앞부분 + 나머지 0" 을 만족합니다. 기대를 `[1015, 1016]` 으로 고쳤습니다(도구는 그대로).
  - (10) 999.2 에서 D12 객체 `__data` 길이를 1,012–1,016 으로 예측했으나 실제는 1,008 입니다. `_obio_debug` 가 530 B 글 뒤 4 맞춤 자리 532 에 오고(원본은 536), 그 뒤 글들의 8 맞춤 채움이 바뀌어 4 B 더 줄었습니다. "지지 안 됨" 이라는 예측의 결론은 맞았습니다.
- **도구**: `10_tools/reconstruction/m4_sparc_ppm.py`(35f294da, 627 줄; `m4_sparc_rdm.py` 와의 차이 `scratch/p999/ppm-vs-rdm.diff` 690 줄).
  - 시험 `test_m4_sparc_ppm.py`(2b861da2) 10 OK(`scratch/p999/test_ppm.out`).
  - 그 밖 기호 관문은 rdm 과 같게 "외부 미정의(값 0) 또는 원본 이름의 외부 COMMON" 으로 두었습니다(첫 글에서 미정의에도 원본 이름을 요구한 것을 시험 전에 rdm 꼴로 되돌림).
  - 실기 `scratch/p999/run999.sh`(9aa85ca7; `run995.sh` 에서 경로·도구 이름만 바꿈), 대조 해독 `scratch/p999/odis999.py`, 요약 `scratch/p999/summ999.py`, 되풀이 표 `scratch/p999/iter.tsv`.
- **되풀이** 3 / 12(run `m4p999-sparc-pNN` 모두 상태 0 열넷, 지문 pre = post = m3p996 post; 머리와 `obio.body` 는 셋 모두 같음):
  - **p01**(해독에서 쓴 첫 가설): D2 `obio` 는 첫 회에 'supported'(OBJECT_MATCH) 였습니다. 다른 단위는 텍스트 크기가 달라 'gate' 였고, 원본과 객체 해독을 맞대어 다음을 찾았습니다.
    - P: `setjmp` 를 부르는 함수에서 선언한 지역 변수는 스택에 놓입니다(`val` 은 원본도 `[%fp-12]`). 그런데 `poke*` 의 결과는 원본에서 `%i0` 에 있습니다.
    - M: 0 채움 고리의 꼴, `rp` 포인터가 둘로 갈림, 레지스터 배정.
    - D1: `_path_to_subdev`(`ldub`·`sll`·`sra` 로 `char` 한 번 읽기), `_get_part_from_path`(옛 값을 복사해 비교한 뒤 증가), `_path_matchdevi`(공통 `return 0`), `_devi_to_path`(`tmp`·`enc` 배열 차례, 숫자 고리의 범위 검사).
  - **p02**: `poke*` 를 `register int err` 로 바꾸어 `_pokel`·`_poke`·`_pokec` 가 맞았습니다. M 은 크기가 맞고 레지스터만 달랐습니다. D1 은 `_devi_to_path` 22 B 만 남았습니다.
    - 남은 것: `peek*` 는 원본에서 두 갈래가 저마다 `saved_jb` 를 읽고 `nofault` 저장만 공유합니다. M 의 두 0 채움 고리는 원본에서 서로 다른 레지스터를 씁니다. `_devi_to_path` 는 `.umul` 부름이 `*p++ = 0` 보다 앞이고, `-'0'` 을 곱 쪽에 더합니다.
  - **p03**(`peek*` 를 `if (!setjmp(&jb)) { …; nofault = saved_jb; return (…); } nofault = saved_jb; return (-1);` 로; M 의 두 고리를 블록 안 지역 변수로; `unit = unit * base + (c - '0');` 를 `*p++ = 0;` 앞으로):
    - P·M·PM·MD 'text and data supported, bss unverified': L1 NOT_MATCH 이고 이유는 `__DATA,__bss: unverified` 하나입니다. bss 쓰는 함수(P 여섯, M `_getmemlist`)만 MATCH_UNVERIFIED, 나머지는 MATCH 이고, 바이트·참조 차이는 없습니다.
    - D1·D2 'supported'(OBJECT_MATCH).
    - D12 'gate': `_obio_debug` 가 532(원본 536)에 있습니다.
    - **꼴 F4·PM·MD1 지지, D12 지지 안 됨.** 그래서 D1 과 D2 는 다른 객체였다는 것이 바이트로 정해집니다. P·M·D1 의 나눔(F4·PM·MD1)은 바이트로 가를 수 없습니다.
  - 객체:

    | 단위 | 객체 | 구역 |
    |---|---|---|
    | P | 20f88049 | `__text` 736, `__bss` 12, bss 재배치 42 |
    | M | 747c7ee5 | `__text` 908, `__data` 125, `__bss` 4, bss 재배치 10 |
    | D1 | 5a4e1198 | `__text` 2,276, `__data` 530 |
    | D2 | 5344e2c6 | `__text` 556, `__data` 480(재배치 18) |
    | PM | bb0f7883 | `__text` 1,644, `__data` 125, `__bss` 16 |
    | MD | a2ca14a8 | `__text` 3,184, `__data` 658, `__bss` 4 |
    | DO | 7655da7a | `__text` 2,832, `__data` 1,008 |

  - bss 국소 차례는 판정하지 않았습니다. 다만 P 의 `saved_jb` +0·`jb` +4 는 원본 텍스트가 가리키는 주소(+908·+912)와 같아, verify999 가 bss 를 원본 자리에 둔 재배치 평가에서 맞음을 봅니다.
  - 비교 두 번 바이트째 같음(`scratch/p999/cmp/p03.json` = `p03b.json`, 출력도 같음).
- **후보 글**(`scratch/p999/iter/p03/`, 머리 + 몸):

  | 글 | SHA | 줄 |
  |---|---|---|
  | `peekpoke.c` | 0b551304 | 194 |
  | `memlist.c` | b03bb0f1 | 168 |
  | `devpath.c` | 7d8c0258 | 377 |
  | `obio.c` | 78f283ee | 161 |
  | `peekmem.c` | 01e13e3e | 283 |
  | `memdev.c` | 8bcc282b | 466 |
  | `devobio.c` | dda136d6 | 459 |

- **독립 검증** `scratch/p999/verify999.py`(80379735, 423 줄; 프로젝트 도구 없음, `macho`·`relocs`·`evaluate` 는 verify980 그대로): **79 / 79**(`scratch/p999/_verify999.out`).
  - 단위마다 텍스트 재배치를 원본 자리에서 풀었습니다(bss 자리는 가정): P 96, M 52, D1 126, D2 45, PM 148, MD 178. 재배치 밖 바이트 차이는 없습니다.
  - D2 `__data` 포인터 18 은 원본 낱말과 같습니다.
  - 원본 `__data` 는 포인터 18 과, 그 밖의 NUL 로 끝나는 글 42 로 이루어집니다.
- **앞 검증기**(D246) verify997 본문 **24 / 26**(`scratch/p999/_verify997-after999.out`): 예측대로 "D335 last" 와 git(새 도구 파일 둘)만 BAD 입니다.
- **열린 것**:
  - 꼴 F4·PM·MD1 은 바이트로 가를 수 없습니다. 07 반영 꼴과 파일·구조·필드·static 이름, 경로는 사용자 결정입니다.
  - `__bss` 16 B(P 12·M 4)는 내용이 0 채움이라 미검증으로 남습니다. 07 반영 때 §825·D188 또는 reference-inferred 꼴로 따로 정합니다.
  - 07 은 바뀌지 않았고, §997–999·D336·D337 은 커밋 전입니다.

## 1000. M4-SPARC-70 — D338 반영: peek/poke 조각 꼴 F4(§999 p03 `peekpoke.c`·`memlist.c`·`devpath.c`·`obio.c`)를 SPARC 덮어쓰기 새 파일 넷으로, 270 + 4 객체 전체 재컴파일(코딩 전 계획, 2026-12-08; 실기는 컴파일만, 07 본 트리 불변; §996 꼴에 §994 의 `__bss` 분류)

### 1000.1 사실(python; `scratch/p1000/facts1000.py` → `_facts.out`, 예측 셈 `scratch/p1000/calc1000.py` → `_calc.out`)
- **받아들일 글**(D338): `scratch/p999/iter/p03/` 의 넷. 모두 ASCII, 줄 끝 공백 없음, 모드 664 이고, 기록 999 의 `source_sha256` 와 같습니다.

  | 글 | SHA | 줄 | 바이트 |
  |---|---|---|---|
  | `peekpoke.c` | 0b551304 | 194 | 3,247 |
  | `memlist.c` | b03bb0f1 | 168 | 3,857 |
  | `devpath.c` | 7d8c0258 | 377 | 7,481 |
  | `obio.c` | 78f283ee | 161 | 3,851 |

  - 머리(79 줄, MARK 까지)는 넷이 같습니다. 머리 주석 첫 줄은 "Plan 999 probe (scratch only): the sparc-356 fragment written from the original kernel bytes; file, structure, field, static and variable names are provisional." 입니다. §992·§996 처럼 07 글은 p03 바이트 그대로 둡니다(아래 1000.3 의 열린 점).
  - 탐침 객체(`08_build/runs/m4p999-sparc-p03/out/`):

    | 단위 | 객체 | 구역(재배치) | stab | 미정의 |
    |---|---|---|---|---|
    | P | `P999p03__P__peekpoke.o` 20f88049 | `__text` 736(183)·`__bss` 12 | 215 | 4 |
    | M | `P999p03__M__memlist.o` 747c7ee5 | `__text` 908(88)·`__data` 125·`__bss` 4 | 193 | 9 |
    | D1 | `P999p03__D__devpath.o` 5a4e1198 | `__text` 2,276(214)·`__data` 530 | 352 | 14 |
    | D2 | `P999p03__O__obio.o` 5344e2c6 | `__text` 556(75)·`__data` 480(18) | 157 | 6 |

    - COMMON 은 넷 모두 없습니다. `_top_devinfo`·`_dev_path_opstab`·`_hex_unit_devices` 는 머리의 `extern` 이라 D1 에서 미정의입니다.
  - 탐침 로그: 명령 00/01(P)·02/03(M)·04/05(D1)·06/07(D2). `-M` stdout 은 846·844·844·838 B, 컴파일 stdout 은 0 B, stderr 는 모두 0 B 입니다. `-M`·`-c` 경로는 `src/src/bsd/dev/sparc/<단위>.c` 입니다.
  - 기록 `m4-sparc-ppm-999-20261208.json`(87c699f8; plan 999, `['D337']`, p03, 꼴 F4 참). 지문 `08_build/artifacts/m4p999/p03-tools-post.txt`(= m3p996 tools-post).
- **탐침 경로 = 받아들임 경로**: `src/bsd/dev/sparc/<단위>.c`. 탐침 스테이지에는 합친 단위 셋도 있었습니다. 각 단위의 `-M` 출력(탐침 로그 00·02·04·06)은 제 C 파일과 헤더 26 개만 담고, 합친 단위 파일은 담지 않습니다(python, §1000.4). 반영 run 에서는 로그 바이트 같음으로 다시 확인합니다(1000.2-6).
- **07 자리**: `07_kernel/v183.34/sparc/src/bsd/dev/sparc/`(지금 열여섯 파일). 네 경로는 sparc·common 덮어쓰기, 07 본 트리, `m3p996-stage` 어디에도 없습니다.
  - 이름 찾기(함수 19·자료 둘·`pokefault`·"memlists too big"; 낱말 경계)는 07 SPARC 에서 둘뿐입니다.
    - `consconf.c` 의 `path_to_devi` 2 번: 받아들인 §996 글이 부르는 쪽입니다.
    - `src/vm/vm_resident.c` 의 `poke` 1 번: 낱말이 같은 다른 뜻입니다.
  - common 덮어쓰기에서는 0 번입니다.
  - PROVENANCE·MODIFICATIONS·README 에 네 파일 이름은 0 번입니다.
- **바탕 객체의 이름**(`m3p996-cc` 270 객체의 기호표):
  - 함수 24·자료 둘을 정의하는 객체는 없습니다.
  - `_setjmp`·`_flush_writebuffers_to` 는 `V996__S4_004__midasm.o` 가 정의합니다.
  - `_path_to_devi`·`_top_devinfo`·`_walk_devs`·`_getproplen`·`_getlongprop` 는 `V996__S4_037__ccf.o` 가 참조만 합니다. 새 `devpath.o` 가 `_path_to_devi` 를 정의하므로 링크 때 맞물리는 꼴입니다(링크는 하지 않음).
  - `_nofault`·`_pokefault`·`_top_devinfo` 를 정의하는 객체는 아직 없습니다. 원본에서 `_nofault` 는 0xf0119944, `_pokefault` 는 0xf0119948 입니다(999.1). 이들의 정의는 이 계획 밖입니다.
- **`__bss`**(§825 `zerofill_sparc.analyse`, 탐침 객체, 읽기만):
  - P: 후보 [0xf013178c, 0xf0131798), 참조 42(HI22 21·LO10 21), 검사 일곱 참, 음성 검사 잡힘, 결론 `reference-inferred`.
  - M: 후보 [0xf0131798, 0xf013179c), 참조 10(HI22 4·LO10 6), 검사 일곱 참, 음성 검사 잡힘, 결론 `reference-inferred`.
  - 둘 다 앞 후보 33 개(§994 `others32` 의 32 + §994 kdp [0xf0131268, 0xf0131468))와 겹침이 없습니다. 이웃은 아래 `V964__S4_020__machdep.o`, 위 `V981__S4_028__scsi_resource.o` 입니다.
  - 바탕 run `m3p996-cc` 에서 `__bss` 가 비지 않은 객체 33 개 = 앞 후보 33 개(빠짐·남음 없음).
- **참고 글**(이 세션에서 다시 찾음, `gpl/linux` 제외, `grep -rIlw`):
  - 찾은 이름은 22 개입니다(함수 19·자료 둘·`pokefault`). 이 가운데 20 개와 "memlists too big" 은 0 건입니다.
  - `peek` 30 건·`poke` 8 건은 다른 뜻의 낱말입니다(ddb 어휘, tags, 주석 "peek memory"·"poke memory", `vm_resident.c` 등). 정의 꼴(`^peek(`·`^poke(` 등)는 0 건입니다.
  - 따라서 네 파일은 D024 의 `authored`(참고 글 없음)입니다.
- **바탕 run** `m3p996-cc`: RUN 538·EXPECT 270, 마지막 `V996__S4_038__dma.o`, cmd b47b842f, 주석 줄 1. DONE `m3p996-cc 538`, FAILED 없음.
- **스테이지** `m3p996-stage`: 922, `replaced` 73·`added` 40, 사전 검사 6, manifest 66d52a87, `test_stage` = `m3p994-stage`. **관문** 83(plan 996).
- **`stage_sparc.py`** 4,133 줄(052a775c), 허용 계획 70(끝 996).
  - 바뀔 옛 줄 다섯: 370(`SPARC_C` 끝 `'src/bsd/dev/sparc/dma.c': 996}`), 2452(`ts`), 2453(`pre`), 3928(관문 사슬 끝), 4116(허용 계획).
  - 더할 자리: 머리 설명 §996 문단(241 줄부터) 끝 뒤, `CD996` 2050 줄 뒤, `def cmd_cmd` 3785 줄 앞(`precheck_996` 뒤).
  - 시험 파일 `test_stage_sparc.py` 4,628 줄(e87a31b3), 시험 93.
- **문서**: PROVENANCE 1,377 행(aca8cf65), MODIFICATIONS 912 줄(456cf67b), README 줄바꿈 60(1f4572c2).
- **M4 장부** 472(OBJECT_MATCH 433·CBI 39; 기록 996 4d632301).
- **아직 없는 것**: `m3p1000-cc`·`m3p1000-stage`·`08_build/artifacts/m3p1000`·LOCK·새 도구.
- **예측 셈**(python; `_calc.out`):
  - 스테이지 926·`added` 44·사전 검사 12, 관문 84(새 `sparc996`).
  - RUN 546·EXPECT 274(새 줄 자리 538–545), 새 열쇠 S4_039(peekpoke)·S4_040(memlist)·S4_041(devpath)·S4_042(obio).
  - 장부 491 = OBJECT_MATCH 444 + CBI 47.
    - 이름 있는 함수 19: P 여섯·M 둘은 CBI, D1 아홉·D2 둘은 OBJECT_MATCH.
    - 이름 없는 정적 다섯(0xf00b2d58·0xf00b2db8·0xf00b2e94·0xf00b3124·0xf00b3488)은 §994 처럼 주소로 따로 적습니다.
  - 허용 계획 71, 시험 94, 회귀 110, PROVENANCE 1,381·MODIFICATIONS 916.

### 1000.2 방법(§996 꼴, 단위 넷; bss 단위 둘은 §994 꼴 분류; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_ppadopt.py`)
1. **07 기록**(`scratch/p1000/write1000.py`; §996 `write996.py` 꼴, 단정을 모두 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 넷 = p03 바이트 그대로(모드 644).
   - PROVENANCE 네 행(7 칸) `authored`:
     - 근거 칸: D024(참고 글 없음; 1000.1 의 찾기), SPARC 전용 새 파일(07 본 파일 없음), D237·D337·D338.
     - 출처 칸: `(none; written from the original bytes)`.
     - 고지 칸: 이 프로젝트 저작(D024, D027). 파일·구조·필드·static·변수 이름과 자리는 가칭입니다.
     - 바뀐 것 칸: 원본 범위, 함수 이름(이름 없는 것은 가칭과 주소), §999 p03 판정, 공통 머리와 그 주석은 바이트 그대로 둠, F4·PM·MD1 은 바이트로 가르지 못했고 F4 는 사용자 선택(D338), D12 는 지지 안 됨, P·M 의 `__bss` CODE+BSS_INFERRED(§825 `reference-inferred`), 파일 SHA.
     - 기록 칸: 기록 둘(§999 기록·§1000 기록).
   - MODIFICATIONS 네 행(`| 2026-12-08 | `, `plan 1000 (D337, D338)`, 근거 칸 §999 기록).
   - README 마지막 SPARC 항목 끝에 한 문장(줄바꿈 60 그대로; 새 경로 넷·`--plan 1000` 각 한 번; 앞 토큰은 쓰지 않음). 붙일 자리와 앞 토큰 수는 §996 문장 위치를 python 으로 찾아 단정합니다.
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯):
   - 머리 설명 §1000 문단, `SPARC_C` 네 항목(1000).
   - 상수 `STAGE_996`·`STAGE_996_SHA`(66d52a87…)·`PP1000 = {경로: SHA}`.
   - `precheck_1000`(`precheck_996` 꼴, 항목 4 × 3 = 12).
   - 사슬 `ts`·`pre`(맨 앞), 관문 `(996, STAGE_996)`(84, 새 `sparc996`, 조건 `PLAN >= 1000`), 허용 계획 1000.
   - 시험 `test_precheck_1000`(93 → 94; `test_precheck_996` 꼴).
   - 고치기 스크립트 `scratch/p1000/edit_stage1000.py` 는 difflib 로 바뀐 옛 줄이 [370, 2452, 2453, 3928, 4116] 임을 단정합니다.
3. **스테이지** `m3p1000-stage` 예측 926·`replaced` 73·`added` 44, 사전 검사 12. 바탕 `m3p996-stage` 와 비교해 새 경로 넷만 더해져야 합니다. **관문** 84.
4. **명령** `m3p1000-cc`:
   - `m3p996-cc` 줄(`V996__` → `V1000__`, 출력 낱말만) 다음에 §999 p03 의 네 단위 여덟 줄(탐침 명령 0–7)을 붙입니다. `-M` 줄은 그대로 두고, 컴파일 줄은 출력만 `P999p03__<열쇠>__<단위>.o` → `V1000__S4_039__peekpoke.o`…`V1000__S4_042__obio.o` 로 바꿉니다.
   - 탐침 줄은 `m4_sparc_ppm.commands('03')` 전체(RUN 14)가 얼린 `08_build/runs/tools/m4p999-sparc-p03.cmd` 와 같음을 먼저 단정한 뒤, 그 앞 RUN 여덟·EXPECT 넷을 고릅니다. `-M` 줄의 대상 이름(`peekpoke.o` 등)은 그대로 둡니다. RUN 546·EXPECT 274.
5. **실기** `scratch/p1000/run1000.sh`(`run996.sh` 꼴; 바꿀 자리는 diff 로 확인). 돌리기 전 LOCK·gnfsd. 지문 기준 `08_build/artifacts/m4p999/p03-tools-post.txt`.
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-pp-adopt-20261208.json`):
   - 새 도구는 `m4_sparc_cdadopt.py` 를 바탕으로 단위 넷(탐침 자리 `PROBE_J` 0–3)을 둡니다.
     - 판정은 `m4_sparc_ppm` 것입니다. 부르는 꼴이 `m4_sparc_cdadopt` 와 다르므로 하나씩 맞춥니다(§1000.4).
       - `original_ok(O)` 는 한 번만 부릅니다.
       - `gates(ob, syms, unit, original_names, image_names, targets)` 는 단위가 셋째 인수이고, 재배치 대상은 `m4_sparc_fbm.reloc_targets` 입니다.
       - `data_check(unit, db, relocs, orig, l1_data)`, `want_places`.
       - `judge(unit, …, stderr_empty, bss_relocs)` 는 `bss_relocs` 를 더 받습니다.
     - 기록 999 의 꼴 F4 가 참인지도 봅니다.
     - P·M 의 `__bss` 는 `m4_sparc_kdpadopt` 꼴입니다: `zerofill_sparc.analyse` → 앞 후보 33 과의 겹침 → `conclude`. 후보가 위 1000.1 의 값이고 결론이 `reference-inferred` 일 때만 CODE+BSS_INFERRED 입니다.
       - 겹침 집합: P 는 앞 후보 33, M 은 앞 후보 33 + P 의 후보입니다(반쯤 열린 구간, 맞닿음은 겹침 아님; `m5_sparc_minimon.overlaps`). 이 결과가 받아들임 조건에 들어갑니다.
     - 바탕 run 에서 `__bss` 가 비지 않은 객체 33 개 = 앞 후보 33 개여야 합니다(`bss_set_ok`).
     - 차이는 `scratch/p1000/ppadopt-vs-cdadopt.diff` 로 남기고, 앞 도구는 바꾸지 않습니다.
   - **받아들임 조건**(§994 `ACCEPT_KEYS` 꼴에 단위 넷):
     - D1·D2 는 `supported` 참(§996 `unit_ok` 꼴).
     - P·M 은 상태 'text and data supported, bss unverified', `supported` 거짓, `text_data_supported` 참, `bss_only_unverified` 참, bss 분류 CODE+BSS_INFERRED(§994 `unit_ok` 꼴).
     - `bss_set_ok` 를 받아들임 열쇠에 넣습니다.
     - 기록·객체·지문 고정값(기록 999·996·923·964·981·994, 탐침 객체 넷, 지문)을 그대로 옮깁니다.
     - 장부는 D1·D2 이름을 OBJECT_MATCH, P·M 이름을 CODE+BSS_INFERRED 로 더합니다.
   - 270 객체가 `m3p996-cc` 와 파일째 같고, 명령 0–537 의 상태·로그가 같아야 합니다.
   - 새 객체(명령 538–545, 탐침 로그 00–07):
     - 코드 뷰가 §999 p03 탐침 객체와 같아야 합니다(판정 조건; 파일째 같음과 stab 은 기록만).
     - `-M`·컴파일 로그가 탐침 로그와 바이트째 같고 stderr 는 비어야 합니다.
     - `m4_sparc_ppm` 판정으로 D1·D2 'supported', P·M 'text and data supported, bss unverified' 이고, P·M 의 bss 분류는 CODE+BSS_INFERRED 여야 합니다.
   - 07 파일(= p03 바이트), PROVENANCE·MODIFICATIONS 행, README 문장, D337·D338 행, 스테이지·관문을 봅니다.
   - **M4 장부** 472 → 491(OBJECT_MATCH 444·CBI 47; 이름 없는 다섯은 주소로).
7. **시험·회귀·검증**
   - **시험** `test_m4_sparc_ppadopt.py`(§996·§994 시험 꼴; 음성 사례: 탐침 줄 수, 합친 단위 줄이 섞임, 출력 이름, 바탕 끝 이름, bss 분류 조합).
   - **회귀**: 109 + §996 반영 비교 = 110. `scratch/p996/regress.py` 를 `scratch/p1000/regress.py` 로 옮기고, 새 일 `('m4_sparc_cdadopt.py', 'compare', 996)`, 출력은 `scratch/p1000/re%d.json` 입니다. 기준은 `scratch/p996/re%d.json` 이고, plan 925 의 특례가 읽는 `scratch/p994/re925.json` 도 `scratch/p996/re925.json` 으로 바꿉니다(두 곳 모두). plan 929 의 예외는 그대로 둡니다. 도구 칸 차이는 `stage_sparc.py` 만 허용하고, `ALL True 110` 가 아니면 종료 1 입니다.
   - **독립 검증** `scratch/p1000/verify1000.py`: verify999 의 Mach-O 읽기·재배치 평가를 옮기고 프로젝트 도구는 쓰지 않습니다.
     - 반영 객체 넷의 텍스트·자료 재배치를 원본 자리에서 풉니다(bss 자리는 verify994 의 셈을 옮깁니다. HI22 는 더할 값의 구간을, LO10 은 1024 나머지를 정하므로 이 둘을 겹쳐 해가 하나인지 봅니다. verify999 는 bss 자리를 가정하므로 그 셈만으로는 부족합니다).
     - 문서·스테이지·관문·명령·바탕 객체·로그·기록·장부를 봅니다.
   - **앞 검증기**(D246) verify999 본문 예측: **76 / 79**. BAD 셋은 다음과 같습니다(`scratch/p999/verify999.py` 408·414·418 줄).
     - "DECISIONS: one D337 row, the last": D338 이 더해짐.
     - "07: no peek/poke file; stage_sparc.py = the plan 996 record tool SHA": 07 새 파일 넷과 `stage_sparc.py` 변경.
     - git: 07 새 파일 넷·문서, 10_tools 의 새 도구·`stage_sparc.py` 변경, 새 기록. 기록 999·탐침 run p03·`m3p996-stage` 는 바뀌지 않으므로 나머지는 참으로 남는다고 봅니다(실행으로 확인).

### 1000.3 하지 않는 것
- 링크·부팅·커밋은 하지 않습니다.
- 다른 SPARC 파일(받아들인 `consconf.c` 포함), 앞 기록·도구·검증기, `m4_sparc_ppm.py`·`m4_sparc_cdadopt.py`·`m4_sparc_kdpadopt.py` 는 건드리지 않습니다.
- p03 글은 한 바이트도 바꾸지 않습니다. 합친 단위 셋은 07 에 두지 않습니다.
- `_nofault`·`_pokefault`·`_top_devinfo` 의 정의는 이 계획 밖입니다.
- **열린 점**: 머리 주석의 "(scratch only)" 는 07 에서는 맞지 않는 말입니다.
  - §996 은 탐침 머리 주석을 그대로 두었습니다.
  - 이 계획도 객체 같음을 지키려 바이트 그대로 두고, PROVENANCE 바뀐 것 칸에 "머리 주석은 탐침 때 문장 그대로" 를 적습니다.
  - 주석만 고치면 줄 수가 같아 객체도 같을 것으로 보지만, 실행으로 확인하지 않았으므로 하지 않습니다.

### 1000.4 codex 교차검토(gpt-6.1-sol, 읽기 전용, 코딩 전) 판정
- **먼저 제 잘못 넷**:
  - verify999 예측을 77/79 로 적었으나 76/79 가 맞습니다. 이것은 codex 보다 먼저 제가 원문을 열어 고쳤습니다.
  - `stage_sparc.py` 줄 수를 4,134 로 적었으나 4,133 이 맞습니다. 원인은 `facts1000.py` 가 `split('\n')` 의 끝 빈 항목까지 센 것입니다.
  - 참고 글 찾기 문장의 "이름 21 이 0 건" 이 틀렸습니다. 찾은 이름은 22 개이고, 그중 0 건은 20 개입니다(`peek`·`poke` 는 따로).
  - `-M` 출력을 "제 파일만 의존" 이라 적었으나, 실제로는 제 파일과 헤더 26 개입니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. ppm 판정 함수는 "모두 단위 인수"가 아님: `original_ok(O)`, `gates` 는 단위가 셋째, `judge` 는 `bss_relocs` 를 더 받음 | `m4_sparc_ppm.py` 461·185·289 줄을 읽음. `inspect.signature` 출력 `(ob, syms, unit, original_names, image_names, targets)`, `(unit, …, stderr_empty, bss_relocs)` | ✅ 채택, 1000.2-6 을 고침 |
| 2. cdadopt 의 `unit_ok`·장부는 모두 `supported`·OBJECT_MATCH 라 P·M 에 맞지 않음. 섞인 받아들임 조건과 `bss_set_ok`, 고정값을 명시해야 함 | `m4_sparc_cdadopt.py` 117–132 줄(`status == 'supported'`, "named functions as OBJECT_MATCH"), `m4_sparc_kdpadopt.py` 67·119–130 줄을 읽음 | ✅ 채택, 받아들임 조건 항목을 더함 |
| 3. "d = 원본 − 객체"만으로는 부족함: HI22 는 구간, LO10 은 1024 나머지. verify999 는 bss 자리를 가정함 | `scratch/p999/verify999.py` 5 줄("the __bss place is assumed"), `scratch/p994/verify994.py` 272–289 줄(구간 ∩ 나머지, 해가 하나)을 읽음 | ✅ 채택, 1000.2-7 을 고침 |
| 4. 탐침 명령은 재현됨. 다만 `-M` 은 제 파일 + 헤더 26, 합친 단위 없음. 전체 명령을 먼저 대조해야 함 | python 으로 로그 00·02·04·06 을 갈라 봄: 넷 모두 의존 27(C 1 + 헤더 26), 합친 단위 0. 얼린 cmd 의 RUN 은 14 | ✅ 채택, 1000.1·1000.2-4 를 고침. 헤더가 바탕 스테이지와 같다는 codex 말은 반영 run 의 로그 같음 검사로 대신하고, 따로 확인하지 않음(⏭️) |
| 5. bss 두 단위는 계획대로 분류됨. M 의 겹침 집합에 P 를 넣어야 함, 맞닿음은 겹침 아님 | `_facts.out` E 절(두 후보·검사 일곱·`reference-inferred`), `m5_sparc_minimon.py` 39–41 줄(반쯤 열린 구간 `max(lo) < min(hi)`) | ✅ 채택, 겹침 집합을 1000.2-6 에 적음. codex 의 "독립 재계산" 은 근거로 쓰지 않음 |
| 6. `stage_sparc.py` 는 4,133 줄, 참고 글 문장 고칠 것, 고정 줄 370/2452/2453/3928/4116 은 맞음 | python `count('\n')` = 4133, 이름 목록 22 개. 고정 줄은 `_facts.out` F 절 | ✅ 채택(제 잘못) |
| 7. 922/83/538/270/472, 6/2/14(5)/2, 491 = 444 + 47, 926/546/274/84 맞음 | `_facts.out`, `_calc.out`, `m4_sparc_ppm.BODY` 출력(devpath 이름 없는 다섯과 주소) | ✅ 사실, 바꿀 것 없음 |
| 8. verify999 76/79 맞음, 지금 78/79, `stage_sparc.py` 는 기록 999 의 tools 에 없음 | `verify999.py` 를 지금 돌림 → `scratch/p1000/_verify999-now.out` 78/79(BAD 는 DECISIONS 하나). 기록 999 의 tools 열한 개에 `stage_sparc.py` 없음 | ✅ 사실 |
| 9. 덮어쓰기 위험 없음. regress 복사 때 기준 두 곳(925 특례 포함)을 p996 으로, 929 예외 유지, 출력 p1000 | `scratch/p996/regress.py` 94 줄(출력)·102 줄(`scratch/p994/re925.json`)·113 줄(기준)·107–112 줄(929)을 읽음 | ✅ 채택, 1000.2-7 을 고침 |

### 1000.5 결과(2026-12-08; 실기는 컴파일만, 커밋 안 함)
- **제 잘못 둘**:
  - 처음 쓴 verify1000 이 탐침 명령의 경로를 `src/src/` + `REL` 로 만들었습니다. `REL` 이 이미 `src/` 로 시작하므로 `src/src/src/...` 를 찾게 되어 56/57 이 나왔습니다. 명령 줄 자체는 기대와 차이가 0 임을 python 으로 확인한 뒤 경로만 고쳤고(보존본 `verify1000.py.bak-1`), 57/57 이 되었습니다.
  - 새 도구의 시험 파일에 뜻 없는 단정 한 줄을 넣었다가 시험을 돌리기 전에 지웠습니다.
- **07**(`scratch/p1000/write1000.py`, 단정 먼저·보존본 다음·쓰기 마지막):
  - 새 파일 넷 = p03 바이트 그대로, 모드 644.
  - PROVENANCE 1,377 → 1,381(f873858e), MODIFICATIONS 912 → 916(a17ac304), README 줄바꿈 60 그대로(91ff7c66; 46 번째 항목 끝에 한 문장).
- **`stage_sparc.py`** 4,133 → 4,164 줄(53cd99e7). 바뀐 옛 줄은 [370, 2452, 2453, 3928, 4116] 입니다. `test_stage_sparc.py` 는 4,628 → 4,701 줄(0c386015)이고, 시험 94 OK 입니다.
- **스테이지** `m3p1000-stage`: 926·`replaced` 73·`added` 44, 사전 검사 12/12, manifest fe592d41. **관문** 84 모두 참(새 `sparc996`).
- **새 도구** `m4_sparc_ppadopt.py`(e160e0d7; 앞 도구와의 차이 `scratch/p1000/ppadopt-vs-cdadopt.diff` 463 줄)와 시험 `test_m4_sparc_ppadopt.py`(1ed4229c, 10 OK).
- **명령** `m3p1000-cc.cmd`(942df928): RUN 546·EXPECT 274.
- **실기** `run1000.sh`: 지문은 앞뒤 같고 = m4p999 p03. DONE 546, 상태 546 개 모두 0.
- **반영 비교**(두 번 바이트째 같음; 기록 `m4-sparc-pp-adopt-20261208.json` 70b9a810 = `cmp1.json`):
  - 받아들임 열쇠 열하나와 `accepted` 가 참입니다.
  - 270 객체는 `m3p996-cc` 와 파일째 같고, 명령 0–537 의 로그·상태가 같습니다.
  - 새 객체 넷은 탐침 객체와 파일째 같고, 로그도 탐침 로그 0–7 과 같습니다.
  - devpath·obio: 'supported'(L1 OBJECT_MATCH).
  - peekpoke·memlist: 'text and data supported, bss unverified'.
    - `__bss` 는 [0xf013178c, 0xf0131798)·[0xf0131798, 0xf013179c) 에 놓였고, 결론 `reference-inferred` 로 CODE+BSS_INFERRED 입니다.
    - memlist 는 앞 후보 33 + peekpoke 후보와 대어 보았고, 겹침이 없습니다.
  - `bss_set` 은 33 = 33 입니다.
  - **M4 장부** 472 → 491(OBJECT_MATCH 444·CBI 47). 이름 없는 정적 다섯은 주소로 따로 적었습니다.
- **회귀** `scratch/p1000/regress.py`: ALL True 110(도구 칸 차이는 `stage_sparc.py` 뿐, 925·929 특례 예측대로).
- **독립 검증** `scratch/p1000/verify1000.py`(afbc92f7): 57/57.
  - bss 를 따로 풀어 낸 결과: peekpoke 는 HI22 21·LO10 21 에서 0xf013178c, memlist 는 HI22 4·LO10 6 에서 0xf0131798. 둘 다 해가 하나입니다.
- **앞 검증기**(D246) verify999 본문: **76/79**, 예측과 같습니다. BAD 는 408·414·418 줄의 셋(D338 행, 07 새 파일과 `stage_sparc.py`, git)입니다.
- **아직 하지 않은 것**: 커밋. `_nofault`·`_pokefault`·`_top_devinfo` 의 정의. 머리 주석의 "(scratch only)" 문구(1000.3 의 열린 점).
