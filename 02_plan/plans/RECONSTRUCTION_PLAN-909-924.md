# 커널 소스 복원 작업계획 — 보관 §909–924

`02_plan/RECONSTRUCTION_PLAN.md` 의 §909–924(SPARC M5 다섯째 묶음: `disk_label`·`if_vtrip`·`tty` 의 탐침과 반영(D228–D230), `kern_prot` 넷째–여섯째 탐침(D231 보류), 남은 범위 조사(§919), M5 잔여 `kalloc`·`ns_timer` 의 탐침과 반영(D232·D233), `kern_xxx` 탐침(D234))를 절 번호·내용 그대로 옮긴 보관본입니다(2026-11-17, D026 방식, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 본문은 `---` 아래부터입니다.

---

## 909. M5-SPARC-92 — `disk_label` 의 SPARC 꼴: 바이트 교환 도우미 대신 Darwin 0.1 ppc 꼴의 바이트 복사(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만)

### 909.1 사실(python; `scratch/p909/_facts.out`, `scratch/p902/_survey.out`)
- **07 본 파일** `07_kernel/src/driverkit/disk_label.c`:
  - 230 줄, SHA `09ec0f0e9a1d…`. PROVENANCE 653 행 `authored`(D024·D027·D030): "nearly the same as Darwin 0.1 driverkit-1/libDriver/i386/disk_label.c".
  - `v183.34/*` 에 덮어쓰기가 없고, `m3p908-stage` 의 파일이 07 본 파일입니다.
  - m68k 는 이 파일을 컴파일하지 않습니다(`m7p787-cc1.cmd` 에 줄 없음). 컴파일하는 것은 SPARC 와 x86 입니다.
- **SPARC 대조** `m3p832-cc` `V832__L2_203__disk_label.o`(SHA `0717273727a4…`; 컴파일 줄 `m3p815-cc.cmd:98`, RUN 순번 96, stderr 0 B):
  - `__text` 2,160 B 하나뿐입니다. L1 은 `NOT_MATCH`(`__TEXT,__text: unverified` — 크기가 달라 배치되지 않음)입니다.
- **원본**: 외부 기호 여덟이 0xf00e03f0 부터 차례로 있습니다. 크기(다음 기호까지, python)는 `_get_partition` 204, `_get_disktab` 672, `_get_dl_un` 76, `_get_disk_label` 984, `_put_*` 같은 넷, 합 3,872 B(끝 0xf00e1310)입니다. 객체는 124·384·48·524 꼴로, 모든 함수가 원본보다 작습니다(§902 조사).
- **참조**: Darwin 0.1 에 같은 파일이 둘 있습니다.
  - `driverkit-1/libDriver/i386/disk_label.c`(251 줄): 07 이 거의 같은 꼴입니다.
  - `driverkit-1/libDriver/ppc/disk_label.c`(255 줄): 큰 끝 기계용으로, 차이는 도우미 넷뿐입니다(`diff` 의 i386 쪽 46–47·52–53·63–64·69–70 행, ppc 쪽 46–47·52–55·65–66·71–74 행).
  - i386 의 `get_short`·`get_word`·`put_short`·`put_word` 는 `*((unsigned short *)dest) = NXSwapBigShortToHost(*((unsigned short *)src));` 꼴입니다. ppc 는 `dest[0] = src[0]; dest[1] = src[1];`(·`[2]`·`[3]`) 바이트 복사입니다.
  - 07 의 도우미는 18–50 행(`static __inline__`)이고, 넷이 23–33·40–50 행에 있습니다. 이름이 나오는 줄은 56 줄로, 정의 4 줄(23·29·40·46)과 부름 52 줄입니다. 07 23–50 행(28 줄)은 ppc 44–75 행(32 줄)에 대응합니다.
- **원본 바이트**(`scratch/p909/_orig_dis.out`): `_get_partition` 은 +0x004 부터 `ldub [%i0+k]`·`stb [%i1+k]` 를 낱낱이 잇고, `_get_dl_un` 의 고리도 `ldub`·`stb` 넷씩입니다. 더 넓은 읽기·쓰기는 보이지 않습니다.
- **대조 기호**(python): STABS 밖 기호는 아홉입니다. 외부 `__text` 정의 여덟과 외부 미정의 `_bcopy` 이고, COMMON·자료·지역·ABS 는 없습니다. 재배치는 모두 외부 `WDISP30`(`_bcopy` 부름)입니다.
- **가설**(확인 안 됨): SPARC 원본은 ppc 꼴의 바이트 복사(정렬 가정 없음, 바꿈 없음)로 컴파일되었습니다. 이것은 Darwin 소스의 계보를 증명하지 않습니다. 바이트마다 `ldub`/`stb` 가 생겨 함수가 커지는 것과 맞습니다. x86 원본은 i386 꼴과 같으므로 SPARC 만의 꼴입니다.

### 909.2 변형(실행 전 고정; SPARC 만)
- `b01`: 07 23–50 행(도우미 다섯 줄 덩어리: `get_short`·`get_word`·`put_char`·`put_short`·`put_word`) 위에 `#if sparc` 팔을 둡니다.
  - 팔에는 ppc 꼴 넷과 `put_char` 를 둡니다(`static __inline__` 은 07 그대로).
  - `#else` 쪽은 07 23–50 행 그대로이고, 표지는 `plan 909 (SPARC)` 입니다.
  - ppc 글과 다른 것은 `inline` → `__inline__`(07 꼴)뿐입니다.
- 결과가 지지 안 됨이면 대상 함수의 원본과 다른 낱말을 기록하고, 다음 절에서 꼴을 좁힙니다(이번에는 변형 하나).

### 909.3 방법(새 도구 `10_tools/reconstruction/m5_sparc_dlabel.py`; §902 `m5_sparc_kprot2.py` 꼴, 앞 도구는 고치지 않음)
1. **스테이지** `08_build/runs/tools/m5p909-b01-stage`: `m3p908-stage` 사본에 `disk_label.c` 하나만 바꿉니다.
   - 07 SHA·줄 수·앵커를 단정합니다. 팔을 지우면 07 본 파일과 같아야 합니다.
   - SPARC 쪽 글은 시험 안에서 ppc 파일 44–75 행과 따로 맞댑니다(`inline` 낱말만 다름).
2. **run** `m5p909-sparc-b01`: `m3p815-cc.cmd:98` 에서 `-o` 만 바꿉니다. 실행 스크립트는 §902 꼴(`collect-fail-ok`, 지문 앞뒤를 `08_build/artifacts/m3p908/tools-post-m3p908-cc.txt` 와 맞댐, 출력·지문이 있으면 멈춤)입니다.
3. **판정**(§902 꼴): 관문(전역·run 무결성·stderr = 대조 0 B·기호 관문)이 하나라도 거짓이면 `invalid`, 컴파일 실패는 `compile failed` 입니다.
   - 기호 관문은 이 객체에 맞춥니다. 외부 `__text` 정의 여덟(이름·결합)과 외부 미정의 `_bcopy` 가 대조와 같아야 합니다. 더함·빠짐·중복·결합·종류가 바뀌거나 COMMON·자료·지역 기호가 생기면 거짓입니다(STABS 는 셈하지 않음). 텍스트 자리는 관문이 아니라 지지 조건입니다.
   - 지지 = L1 사유 없는 OBJECT_MATCH, `__TEXT,__text` 0xf00e03f0, 절이 `__text` 3,872 B 하나, 함수 여덟의 크기·자리가 원본과 같음, 함수 결과 모두 MATCH(`refs_unverified` 0).
   - 그 밖은 `not supported` 입니다.
4. **기록** `09_validation/reconstruction/m5-sparc-dlabel-909-20261116.json`, 두 번 돌려 바이트째 같음.
5. **합성 시험** `test_m5_sparc_dlabel.py`:
   - 편집 글을 시험 안에서 따로 만든 글과 맞댐, ppc 글과의 대응, 앵커·SHA 거부, 팔 지우기.
   - 기호 관문 거부 사례, 판정 갈래(`refs_unverified` 포함), 덮어쓰기 검사.
6. **독립 검증** `scratch/p909/verify909.py`(§903 검증기의 읽기·엄격한 재배치 풀이; 텍스트만, 지역 참조는 `__text` 뿐인지 단정):
   - 크기가 다른 객체는 외부 기호에서 기준 하나가 나오지 않습니다. 이때 멈추지 않고 '배치 안 됨' 으로 지지하지 않으며, 진단 비교에는 알려진 행 기준 0xf00e03f0 을 씁니다.
   - 이 객체에는 HI22/LO10 짝이 없으므로, PAIR·더할 값 자체 시험은 합성한 재배치(짝을 넣고 빼기)로 합니다.
   - 07 불변, 스테이지 글 스스로 구성, 참조 줄, run 무결성, 지문·이미지.
   - 원본 경계(외부 기호 여덟 = `save` 여덟).
   - 객체가 컴파일되면 `__text` 전체를 원본 행과 낱말·재배치째 맞대어 지지를 스스로 정하고 기록과 맞댑니다. 자체 시험은 결과와 상관없이 돌립니다.

### 909.4 하지 않는 것
- 07 변경, 덮어쓰기, 링크, x86·m68k 컴파일, 다른 남은 객체, 커밋. 지지되면 반영 꼴은 사용자에게 묻습니다(Darwin 글과 거의 같은 SPARC 덮어쓰기는 D030 의 적는 꼴을 따름).

### 909.5 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. 도우미 이름이 나오는 56 줄을 '쓰임' 으로 적었습니다. 정의 4 줄을 뺀 부름은 52 줄입니다.
2. ppc 와 맞댈 줄을 46–74 행으로 적었습니다. 선언과 끝 괄호까지 포함하면 44–75 행입니다. `diff` 줄 번호도 i386 쪽인 것을 밝히지 않았습니다.
3. 대조 객체의 기호·재배치를 사실에 적지 않아, §902 의 기호 관문(`_cractive`·COMMON)을 그대로 옮길 뻔했습니다.
4. 독립 검증에서, 크기가 다른 객체는 기준 하나가 나오지 않는다는 점과 HI22/LO10 짝이 없는 객체의 자체 시험 문제를 적지 않았습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| SHA·줄 수·크기·컴파일 줄·RUN 순번 96·m68k 없음·`__text` 하나 | `_facts.out`(python) | ✅ 사실 |
| 56 줄은 정의 4 + 부름 52 | python 셈(정의 23·29·40·46) | ✅ 내 오류 1 |
| get 도우미 범위의 끝은 34 행 | python: 33 행 `}`, 34 행 빈 줄 | ❌ 기각(23–33 이 맞음) |
| ppc 대응은 44–75, `diff` 좌표는 i386 쪽 | python 줄 비교(28 줄 대 32 줄) | ✅ 내 오류 2 |
| 원본은 `ldub`/`stb` 바이트 복사(양방향) | 내 해독 `_orig_dis.out`(`_get_partition`·`_get_dl_un`) | ✅ 사실(Darwin 계보는 증명 아님) |
| 변형 하나로 먼저, `__inline__` 그대로 | 원본이 get·put 모두 바이트 꼴 | ✅ 채택 |
| 기호 아홉(외부 정의 8 + `_bcopy`), 재배치는 외부 `WDISP30` 뿐 | python 기호·재배치 셈 | ✅ 내 오류 3 |
| 반영 때 D030 꼴의 글('nearly the same as Darwin 0.1 …/ppc/disk_label.c') | `AGENTS.md` D030 문장 | ✅ 반영 때 따름 |
| 크기 다른 객체의 기준·합성 자체 시험 | §903 검증기의 기준 추론·자체 시험 식 | ✅ 내 오류 4 |

### 909.6 결과(2026-11-16; 실기는 컴파일만, 07 변경 없음)
내 오류(먼저):
1. 새 도구의 대조 객체 SHA 를 앞 12 자리만 적고 앞머리 비교(`startswith`)로 썼습니다. 실행 전에 전체 SHA 를 재어 고정하고 같음 비교로 고쳤습니다. 앞 절에서도 지은 SHA 를 쓴 일이 있어 같은 꼴의 실수입니다. 이번에는 바꾸기 단정이 처음에 맞지 않아 줄 글을 직접 확인한 뒤 고쳤습니다.
2. 독립 검증기의 조각 끝에 쓰지 않는 두 줄(`img_`, `EOF_MARK`)을 남겼다가 지웠습니다.
3. 독립 검증기의 '스스로 낸 판정' 항목은 상태가 알려진 넷 가운데 하나인지만 보므로 관문 구실을 하지 않습니다(분류 기록). 실제 판정은 그 위의 객체 비교(나쁜 낱말 0)와 마지막 기록 대조가 맡습니다.
4. 코딩 전 오류 넷은 909.5 에 적었습니다.

- **run** `m5p909-sparc-b01`: 지문은 앞뒤가 같고 §908 과 같습니다. 상태 `00 0` 이고, stderr 는 대조와 같은 0 B 입니다.
- **판정**: **지지**입니다.
  - L1 은 사유 없는 OBJECT_MATCH 이고, 자리는 `__TEXT,__text` 0xf00e03f0, 절은 `__text` 3,872 B 하나입니다.
  - 함수 여덟의 크기(204·672·76·984 두 번)와 자리가 원본과 같고, 모두 MATCH 입니다(바이트·참조 차이 0, `refs_unverified` 0).
  - 대조(2,160 B)와 견주면, 도우미 넷을 Darwin 0.1 ppc 꼴 바이트 복사로 바꾼 것만으로 원본과 같아졌습니다. m68k 는 이 파일을 컴파일하지 않고, x86 원본은 i386 꼴이므로 SPARC 만의 꼴입니다.
  - 바이트가 맞아도 Darwin 소스 계보는 증명되지 않습니다.
- **기록** `09_validation/reconstruction/m5-sparc-dlabel-909-20261116.json`(비교기 두 번 바이트째 같음). 도구 `m5_sparc_dlabel.py`, 합성 시험 `test_m5_sparc_dlabel.py` 5/5.
- **독립 검증** `scratch/p909/verify909.py`(출력 `verify909.out`) 11/11:
  - 07 불변, 스테이지 글 스스로 구성(ppc 44–75 행을 `__inline__` 로), 참조 줄, 전역, run 무결성.
  - 원본 경계(기호 여덟 = `save` 여덟, 다음 낱말도 `save`), 원본 `_get_partition` 의 `ldub`/`stb` 를 낱말 칸으로 직접 풀어 확인.
  - 대조 기호(정의 여덟 + `_bcopy`).
  - 객체 전체를 원본 행과 낱말·재배치째 맞대어 나쁜 낱말 0. 자체 시험 11 개를 돌렸습니다. 대조는 기준 하나가 나오지 않음을 확인하고, 행 기준으로 보면 다름을 확인했습니다. PAIR 시험은 합성 재배치로 했습니다.
  - 기록과 맞댔습니다.
- **집계는 그대로**입니다(반영 전). 반영 꼴과 글은 사용자 결정입니다. 반영 글은 D030 에 따라 'nearly the same as Darwin 0.1 driverkit-1/libDriver/ppc/disk_label.c' 를 파일 머리·PROVENANCE·MODIFICATIONS 에 적어야 합니다.
- **한계**: 링크·x86 컴파일은 하지 않았습니다.

## 910. M5-SPARC-93 — D228 반영: `disk_label.c` SPARC 덮어쓰기(§909 `b01`, D030 꼴), 한 번 컴파일(코딩 전 계획, 2026-11-16; 실기는 컴파일만, 07 본 트리 불변)

### 910.1 사실(python; `scratch/p910/_facts.out`)
- **07 본 파일** `07_kernel/src/driverkit/disk_label.c`:
  - 230 줄, SHA `09ec0f0e9a1d…`. 머리 주석 1–10 행은 'nearly the same as Darwin 0.1 driverkit-1/libDriver/i386/disk_label.c' 입니다.
  - PROVENANCE 653 행은 `authored`, D024·D027·D030 입니다.
  - 덮어쓰기는 없습니다. `m3p908-stage` 에서 이 파일은 07 본 파일이고, 바뀐 횟수는 0 입니다.
- **§909 탐침 파일** `08_build/runs/tools/m5p909-b01-stage/src/driverkit/disk_label.c`(265 줄, SHA `355bff08…`): 07 23–50 행 위에 `plan 909 (SPARC)` 팔(ppc 꼴 도우미)이 있습니다.
- **D030** 은 이런 파일의 머리·PROVENANCE·MODIFICATIONS 에 'nearly the same as Darwin 0.1 <파일>' 을 적으라고 합니다. 07 머리는 i386 판만 말하므로, SPARC 덮어쓰기의 머리에도 ppc 판을 적어야 합니다.
- **덮어쓰기 꼴**(시제품 `scratch/p910/_proto_ovl.c`, 272 줄, SHA `67fd4d1b…`, 표지 `plan 910 (SPARC)` 5 줄이 11·17·30·63·92 행):
  - 머리 팔(07 10 행 뒤): `#if\tsparc\t/* plan 910 (SPARC): the file head note for the SPARC arm below (D030) */` 와 주석 덩어리 다섯 줄(`/*`, 글 세 줄 — ppc 판과 거의 같다는 말과 계획 909 의 바이트 확인 —, ` */`), `#endif\t/* plan 910 (SPARC) */`. 주석만 든 팔로, 모두 일곱 줄입니다. 글 줄 하나(15 행)에 'plan 909' 낱말이 들어 있습니다.
  - 도우미 팔: §909 팔에서 표지 번호만 909 → 910 입니다.
  - `vk_strip` 으로 팔을 지우면 07 본 파일과 같습니다. 머리 팔 일곱 줄을 지우고 표지 번호를 909 로 되돌리면 §909 탐침 파일과 바이트째 같습니다. 차이는 +42/−0 입니다.
- **stderr**: 대조 `96.err` 0 B. 줄이 늘어도 경고가 없으므로 0 B 를 기대합니다. 반영 객체는 STABS 줄 번호만 `b01` 객체와 다를 것으로 봅니다(`canon`·`obj_sig` 같음 요구).
- **기준 스테이지** `m3p908-stage`. 지금 `SPARC_C` 30, 허용 계획 38, 관문 51. 집계(§908 뒤)는 OBJECT_MATCH 187 + CODE+BSS_INFERRED 27 + L1_RESOLVED_MATCH 2, 남은 5 입니다.
- `verify811` 의 '프로젝트 글만' 검사 낱말(`Apple`·`Carnegie`·`Darwin) */`)은 시제품에 없습니다. 그래서 새 파일은 OK 로 셀 것으로 예상합니다(검사 75, BAD 25 그대로).

### 910.2 방법(§899·§901 꼴의 표지 번호 되돌림 + 머리 팔)
1. **07 기록**(D228 범위):
   - 새 파일 `07_kernel/v183.34/sparc/src/driverkit/disk_label.c` = `dl_build(07 본 파일, 910)`.
   - 차이 `06_reconstruction/evidence/sparc-disk_label.diff`(+42/−0).
   - PROVENANCE 끝 한 행: 종류 `authored`, 근거 칸 D024·D027·D030·D228 과 07 SHA. 원 경로 칸은 07 행과 같은 '(none; written from the original bytes)' 입니다. 고지 칸은 07 행 글에 이어 '; the SPARC arm (plan 910) is nearly the same as Darwin 0.1 driverkit-1/libDriver/ppc/disk_label.c (every instruction checked against the SPARC original bytes, plan 909)' 입니다. `changes` 칸에 계획·덮어쓰기 SHA·차이, `evidence` 칸에 두 기록을 둡니다.
   - MODIFICATIONS 끝 한 행에도 'nearly the same as Darwin 0.1 driverkit-1/libDriver/ppc/disk_label.c' 를 적습니다.
   - `v183.34/README.md` 46 행 끝에 한 문장('x86 은 07 본 파일, m68k 는 이 파일을 컴파일하지 않음')을 붙입니다. D228 행은 그대로 둡니다.
2. **`stage_sparc.py`**:
   - `SPARC_C['src/driverkit/disk_label.c'] = 910`, 허용 계획에 910, 머리 설명에 Plan 910 문단.
   - `STAGE_908`, `DL`, `DL_PROBE`, `DL_MAIN_SHA`, `DL_POS = [11, 17, 30, 63, 92]`.
   - `dl_build(main_text, n)`·`dl_restore(overlay, main)`(바이트째 `dl_build(main, 910)` 일 때만)·`dl_number_back(overlay)`.
   - `dl_number_back` 의 차례: ① 표지 다섯이 `DL_POS` 에 있고 머리 팔 일곱 줄이 정해 둔 글과 정확히 같은지 봅니다. ② 그 일곱 줄을 지웁니다. ③ 남은 글에 `plan 909` 가 있으면 `None` 입니다. ④ 표지 글 `plan 910 (SPARC)` 을 `plan 909 (SPARC)` 로 바꿉니다. 머리 팔의 글 줄에 'plan 909' 가 들어 있으므로, 앞선 절처럼 입력 전체에서 `plan 909` 를 막으면 맞는 글도 거부됩니다. 되돌림만으로는 도우미 본문을 검사하지 않으므로, 엄격함은 `dl_build` 바이트 비교와 탐침 파일 비교를 함께 둔 것에서 옵니다.
   - `precheck_910`: `m3p908-stage` 와 경로 같음, 다른 파일은 하나, 다시 만든 글·복원·표지, 되돌림 = §909 탐침 파일, 출처 SPARC 덮어쓰기(세 항목).
   - 선택 사슬 둘 맨 앞에 `PLAN >= 910`, 관문 사슬에 `(908, STAGE_908) if PLAN >= 910`(관문 52).
   - 시험 `test_dlabel_restore`·`test_precheck_910`(§901 시험 꼴: 음성 시험 전부, 앞 계획 38 개 `skip`, `SPARC_C` ≤910 = 31). 더해서 머리 글 바꿈, 머리 밖의 `plan 909` 글, 팔 지우기로는 안 보이는 도우미 바꿈을 거부하는 경우를 둡니다.
3. **스테이지** `m3p910-stage`(바뀐 횟수 1: SPARC 덮어쓰기가 07 본 파일을 바꿈), **관문** 52.
4. **run** `m3p910-cc`(`-o stage/V910__L2_203__disk_label.o`), 실행 `scratch/p910/run910.sh`(§908 꼴; 지문 기준 `m5p909/tools-post.txt`).
5. **비교** `m5_sparc_dlabel.py adopt-compare`(§908 꼴):
   - run 관문 아홉, stderr = §909 run = 대조(0 B).
   - `b01` 객체와 `canon`·`obj_sig` 같음(파일이 STABS 줄 번호 때문에 다를 것은 예상일 뿐 따로 보지 않음), L1 사유 없는 OBJECT_MATCH, `__TEXT,__text` 0xf00e03f0, 함수 여덟 모두 MATCH.
   - 스테이지(계획 910·사전 검사 셋·출처·바뀐 횟수 1), 덮어쓰기 SHA, 관문 52, `provenance_ok910`, MODIFICATIONS 1 행.
   - 집계 `changes_910 = changes_908(…) + [§908 기록의 changed 통째]`(그 사전이 `{V815__L2_154__kern_exit.o: ['NOT_MATCH', 'OBJECT_MATCH']}` 임을 단정; 바뀜 사전 21), CBI 27. 앞 187/27/2/5, 뒤 188/27/2/4. 검증기의 변경 기록 파일은 31 개입니다.
   - 기록 `m5-sparc-dlabel-adopt-20261116.json` 을 두 번 만들어 바이트째 같아야 합니다.
6. **합성 시험** `test_m5_sparc_dlabel.py` 에 `changes_910`·`provenance_ok910`·기록 경로 검사를 더합니다.
7. **회귀** 63 개(61 + §908 반영 + §909). 정규화는 `tools`·`plan903/905/907.tools` 입니다. 앞 검증기 예상:
   - 893 16/16, 899 18/18, 901 20/20, 904 15/15, 906 15/15, 908 15/15.
   - 903 11/12, 905 10/11, 907 10/11.
   - 909 10/11: 첫 항목 '덮어쓰기 없음' 만 이 절 때문에 실패합니다.
   - `verify811`: 검사 75, BAD 25.
8. **독립 검증** `scratch/p910/verify910.py`(§904·§909 검증기 꼴):
   - 덮어쓰기를 스스로 구성하고, 팔 지우기 = 07, 머리 팔 지우기 + 번호 되돌림 = 탐침, 차이 재생성.
   - 기록 넷(D030 문구 포함)을 시간 무관 꼴로 봅니다.
   - 스테이지(바뀐 횟수 1)·관문 52, run 아홉, 지문, `b01` 과 서명 같음, 객체 전체를 원본과 맞댐, 자체 시험(합성 PAIR).
   - 최신 객체 목록 221/32(`disk_label` = `m3p910-cc`), 변경 기록 31 개·CBI 27 로 셈한 집계.
   - 앞 검증기를 돌리고, 결과 기록과 맞댑니다.

### 910.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, 링크, x86 컴파일, 다른 남은 객체, 커밋.

### 910.4 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. `dl_number_back` 에 앞선 절의 '입력에 `plan 909` 가 있으면 거부' 를 그대로 적었습니다. 그런데 머리 팔의 글 줄(15 행)에 'plan 909' 가 들어 있어, 맞는 덮어쓰기도 거부됩니다. 머리 팔을 지운 뒤에 검사하도록 차례를 정했습니다.
2. 머리 팔의 주석을 '넉 줄' 로 적었습니다. `/*`·글 세 줄·` */` 의 다섯 줄입니다(팔 전체 일곱 줄은 맞음).
3. 반영 객체가 'STABS 줄 번호만 다를 것' 을 사실처럼 적었습니다. 예상일 뿐이며, 받아들임은 `canon`·`obj_sig` 같음으로 합니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 910.1 수치(SHA·줄·표지·+42/−0·0→1·30/38/51·187/27/2/5) | `_facts.out`(python) | ✅ 사실 |
| 주석만 든 팔은 두 팔 지우개와 전처리에 문제없음, D030 머리 요구를 지키는 방법으로 알맞음 | `stage_sparc.py:724–745` 의 `#endif` 처리, python `vk_strip(시제품) == 07` | ✅ 사실 |
| 머리에 'plan 909' 가 있어 되돌림 검사 차례가 필요 | python: 시제품 15 행만 'plan 909' | ✅ 내 오류 1 |
| 주석 덩어리는 다섯 줄 | python: 12–16 행 | ✅ 내 오류 2 |
| 바뀜 사전 21, CBI 27, 187/27/2/5 → 188/27/2/4, 기록 파일 31 | python(`changes_908(...)+[908 changed]` 길이 21, §908 기록) | ✅ 사실 |
| 회귀 63, 정규화 넷 | `scratch/p908/regress.py:14`, §909 기록에 안쪽 도구 칸 없음 | ✅ 사실 |
| `verify909` 는 10/11(덮어쓰기 없음 항목), `verify811` 75/25 | `scratch/p909/verify909.py:86`, `verify811.py:55` 낱말 검사(시제품에 없음) | ✅ 사실 |
| PROVENANCE·MODIFICATIONS·README 글 꼴 | `PROVENANCE.tsv:653`, `DECISIONS.md:232` | ✅ 채택 |
| 'STABS 만 다름' 은 예상으로, 명령 줄은 `-o` 만 다른지 확인 | 초안 글, `verify909.py:118` | ✅ 내 오류 3 |

### 910.5 결과(2026-11-16; 실기는 컴파일만, 07 본 트리 불변)
내 오류(먼저):
1. 처음 쓴 `dl_number_back` 은 도우미 팔 표지(30·63·92 행)의 자리와 수만 보고 글은 보지 않았습니다. 새 시험(표지 줄에 빈칸을 더한 글은 거부해야 함)이 실패해 찾았고, 표지 셋의 글도 `dl_marks(910)` 과 정확히 같아야 하도록 고쳤습니다. 사전 검사는 `dl_restore` 의 바이트 비교로 이미 거부하고 있었습니다.
2. 독립 검증기를 조립할 때 '남은 글 검사' 를 `p908/` 로 넓게 써서, 정당한 `08_build/artifacts/m3p908/gates` 참조에 걸렸습니다. §908 과 같은 꼴의 실수로, 검사를 `scratch/p908/` 로 좁혔습니다.
3. 독립 검증기 PROVENANCE 항목의 설명 글을 'plan 908 -> 910' 으로 잘못 적었다가 고쳤습니다(검사 식은 `plan 910 (D228)` 을 봄).
4. 코딩 전 오류 셋은 910.4 에 적었습니다.

- **07 기록**:
  - 새 파일 `07_kernel/v183.34/sparc/src/driverkit/disk_label.c`(272 줄, SHA `67fd4d1b…`, 표지 5 줄).
    - 주석만 든 머리 팔이 'nearly the same as Darwin 0.1 driverkit-1/libDriver/ppc/disk_label.c' 를 적습니다(D030).
    - 도우미 팔은 §909 `b01` 그대로이고, Darwin 고지는 넣지 않았습니다.
  - 차이 `06_reconstruction/evidence/sparc-disk_label.diff`(+42/−0).
  - PROVENANCE 1,328 줄(`authored`, D024·D027·D030·D228, ppc 문장), MODIFICATIONS 863 줄(ppc 경로), `v183.34/README.md` 46 행(60 줄 그대로). 07 본 트리는 변경 0 입니다.
- **도구**:
  - `stage_sparc.py --plan 910`: `SPARC_C` 31, 허용 계획 39, 관문 52. `dl_head`·`dl_marks`·`dl_build`·`dl_restore`·`dl_number_back`·`precheck_910` 을 더했습니다. 시험 54/54.
  - `m5_sparc_dlabel.py` `adopt-cmd`·`adopt-compare`. 시험 8/8.
- **스테이지·관문**: `m3p910-stage`(891 파일, 사전 검사 3/3, 이 파일 바뀐 횟수 1), 관문 52 개 모두 참.
- **run** `m3p910-cc`: 지문은 앞뒤가 같고 §909 와 같습니다. 상태 `00 0`, stderr 0 B(대조·§909 run 과 같음).
- **판정**:
  - L1 사유 없는 OBJECT_MATCH, `__TEXT,__text` 0xf00e03f0, 함수 여덟 모두 MATCH.
  - 반영 객체는 §909 `b01` 객체와 `canon`·`obj_sig` 가 같습니다. 파일은 다르며, 그 까닭이 STABS 줄 번호라는 것은 따로 보지 않았습니다.
- **집계**: OBJECT_MATCH 187 → **188**, CODE+BSS_INFERRED 27, L1_RESOLVED_MATCH 2, 남은 5 → **4**(총 221).
- **기록** `09_validation/reconstruction/m5-sparc-dlabel-adopt-20261116.json`(비교기 두 번 바이트째 같음).
- **회귀**:
  - `scratch/p910/regress.py`: 앞 비교 기록 63 개가 모두 정한 칸 밖에서 같습니다(`ALL True 63`).
  - 앞 검증기: 893·899·901·904·906·908 은 모두 통과했습니다. 903 11/12, 905 10/11, 907 10/11, 909 10/11 은 예상대로 '덮어쓰기 없음' 한 항목만 실패합니다.
  - `verify811`(낡은 전제, 판정하지 않음): 예상대로 검사 75, BAD 25 이고, 새 파일은 OK 입니다.
- **독립 검증** `scratch/p910/verify910.py`(출력 `verify910.out`) 15/15:
  - 덮어쓰기 글 스스로 구성, 팔 지우기 = 07, 머리 팔 지우기 + 번호 되돌림 = §909 탐침 파일, 차이 재생성.
  - 스테이지(직접 해시, 바뀐 횟수 1)·관문 52, run 아홉 항목, 지문·이미지.
  - `b01` 객체와 서명 같음. 객체 전체를 원본 행과 낱말·재배치째 맞댐(기호 아홉). 자체 시험 11 개.
  - 최신 객체 목록 221/32, 변경 기록 31 개와 CBI 27 로 스스로 셈한 집계 187/27/2/5 → 188/27/2/4.
  - 기록 넷(D030 문구 포함, Darwin 고지 없음)을 시간 무관 꼴로 확인하고, 앞 검증기 열을 돌리고, 결과 기록과 맞댔습니다.
- **한계**: x86 은 컴파일하지 않았습니다(관문이 스테이지 불변을 보임). 링크는 하지 않았습니다. 바이트가 맞아도 원본 소스나 Darwin 계보는 증명되지 않습니다.

## 911. M5-SPARC-94 — `if_vtrip` 의 SPARC 꼴: 함수 정의 차례와 `vtrip_attach` 두 곳(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만)

### 911.1 사실(python; `scratch/p911/_facts.out`, `_attach_diff.out`, `_attach_side.out`, `_attach_tail.out`)
- **07 본 파일** `07_kernel/src/bsd/net/if_vtrip.c`:
  - 419 줄, SHA `a860dd46c9c1…`. PROVENANCE 1024 행 `authored`(D024·D027·D054)이며, 참조 나무에는 이 파일이 없습니다.
  - 덮어쓰기는 없고, `m3p910-stage` 의 파일이 07 본 파일입니다.
  - m68k 는 이 파일을 컴파일하지 않고, x86 은 07 본 파일을 컴파일합니다.
- **SPARC 대조** `m3p832-cc` `V832__L2_313__if_vtrip.o`(SHA `e7461673ac1d…`; 컴파일 줄 `m3p815-cc.cmd:138`):
  - 절은 `__text` 4,312 B, `__data` 229 B, `__const` 55 B 입니다.
  - L1 은 `NOT_MATCH`(텍스트 fail·참조 145 다름·24 미검증·`__data` 미검증)입니다.
  - 객체 함수 차례는 `_SRHash` 44 · `_SRIsEqual` 52 · `_vtrip_output` 616 · `_vtrip_input` 1896 · `_vtrip_attach` 532 · `_vtrip_config` 36 · `_vtrip_control` 324 · `_vtrip_getbuf` 112 · `_nullsap_input` 512 · `_llc_reply` 28 · `_llc_send` 160 입니다.
- **원본 행**: 0xf002a91c 부터 4,316 B 이고, `save` 열한 개로 나뉩니다(행 뒤 낱말도 `save`). 크기 차례는 44·52·616·**324·112·1896·536**·36·512·28·160 입니다.
  - 외부 기호 `_SRHash`·`_SRIsEqual`·`_vtrip_config`(0xf002b718 = +3580)·`_nullsap_input`(+3616)이 그 자리와 맞습니다.
  - 크기 모음은 객체와 한 곳(532 → 536, +4)만 다릅니다.
- **대응**(명령 대조, `_attach_diff.out`):
  - 원본 +712 의 324 B 는 `vtrip_control`, +1036 의 112 B 는 `vtrip_getbuf`, +1148 의 1896 B 는 `vtrip_input` 과 재배치 칸 밖에서 같습니다.
  - +3044 의 536 B 가 `vtrip_attach` 입니다. 곧 원본은 `vtrip_control`·`vtrip_getbuf` 가 `vtrip_input` 앞에 있습니다(07 에서는 `vtrip_config` 뒤 288–339 행).
- **`vtrip_attach` 의 차이**(`_attach_side.out`·`_attach_tail.out`): 소스 꼴로 다른 곳은 두 곳입니다. 다만 +0x1c·+0x38 의 갈래 변위는 돌아가는 자리가 밀려 함께 달라집니다. +0x80 뒤는 4 B 밀린 채 재배치 밖 낱말이 모두 같습니다.
  - 244 행 `if (vp->vunit != unit)`: 원본은 `cmp %l2,%o1`(unit, vunit), 객체는 `cmp %o1,%l2`.
  - 249 행 `vmtu = vp->vmtu ? vp->vmtu : vtrip_mtu;`
    - 원본은 `cmp %o1,0; be L; (지연) …; b J; mov %o1,%o0; L: sethi; ld [vtrip_mtu],%o0; J:` 꼴입니다. 0 인 경우의 읽기가 갈래 대상에 있고, 다른 쪽은 뒤따른 뒤 `b` 로 건너뜁니다.
    - 객체는 `bne` 로 읽기를 건너뛰는 꼴이고, 이 `b` 하나가 +4 B 입니다.
- **가설**(확인 안 됨): SPARC 원본 소스는 두 함수를 `vtrip_input` 앞에 정의했고, 244·249 행의 꼴이 다릅니다. x86(`-O3`)은 07 차례·꼴과 같습니다.
  - x86 에서 같은 출력이 나온 까닭(예: `-finline-functions` 에 따른 정적 함수 출력 미룸)은 이 절에서 시험하지 않습니다.
  - 반영은 SPARC 덮어쓰기만 가능합니다(07 본 트리는 x86 이 씀).

### 911.2 변형(실행 전 고정; SPARC 만, 모두 `#if sparc` 팔, 표지 `plan 911 (SPARC)`)
- **공통 O+C**:
  - 07 162 행(`static int` / `vtrip_input(` 앞) 바로 앞에 `#if sparc` 팔(`#else` 없음)로 07 288–339 행(`vtrip_control`·`vtrip_getbuf` 정의, 사이 빈 줄 포함)과 빈 줄을 둡니다.
  - 07 287–339 행 자리(앞 빈 줄 포함)에는 `#if sparc` 빈 팔 + `#else` 07 줄 + `#endif` 를 둡니다.
  - 244 행 위에 `#if sparc` 팔 `\tif (unit != vp->vunit) {` + `#else` 07 줄 + `#endif` 를 둡니다.
- 249 행의 꼴:
  - `t01`: 팔 `\tif (vp->vmtu)` / `\t\tvmtu = vp->vmtu;` / `\telse` / `\t\tvmtu = vtrip_mtu;`
  - `t02`: 팔 `\tvmtu = vp->vmtu;` / `\tif (vmtu == 0)` / `\t\tvmtu = vtrip_mtu;`
  - `t03`: 팔 `\tif (vp->vmtu == 0)` / `\t\tvmtu = vtrip_mtu;` / `\telse` / `\t\tvmtu = vp->vmtu;`
  - `t04`: 249 행은 07 그대로(진단: O+C 만의 효과).
  - `t05`: 팔 `\tvmtu = vp->vmtu;` / `\tif (!vmtu)` / `\t\tvmtu = vtrip_mtu;`(`t02` 의 다른 표기; 진단)
  - `t06`: 팔 `\tif (!vp->vmtu)` / `\t\tvmtu = vtrip_mtu;` / `\telse` / `\t\tvmtu = vp->vmtu;`(`t03` 의 다른 표기; 진단)
- 이 꼴들은 탐침이지, 그 명령을 낳는다는 보장이 아닙니다. 바이트가 맞아도 원본 표기가 하나로 정해지지는 않습니다.
- 고르는 차례는 `t01`·`t02`·`t03`·`t05`·`t06`·`t04` 입니다(지지된 것 가운데 앞의 것; 둘 이상이면 사용자에게 물음).

### 911.3 방법(새 도구 `10_tools/reconstruction/m5_sparc_vtrip.py`; §902 `m5_sparc_kprot2.py`·§909 `m5_sparc_dlabel.py` 꼴, 앞 도구는 고치지 않음)
1. **스테이지** 여섯 `08_build/runs/tools/m5p911-<vid>-stage`(지시문은 `#if\tsparc` 처럼 탭으로 쓰고 모든 지시문에 표지): `m3p910-stage` 사본에서 `if_vtrip.c` 하나만 바꿉니다. 07 SHA·줄 수·앵커를 단정하고, 팔을 지우면 07 본 파일이어야 합니다.
2. **run** 여섯 `m5p911-sparc-<vid>`: `m3p815-cc.cmd:138` 에서 `-o` 만 바꿉니다. 스크립트는 §909 꼴(`collect-fail-ok`, 지문 기준 `08_build/artifacts/m3p910/tools-post-m3p910-cc.txt`, 출력·지문이 있으면 멈춤)입니다.
3. **판정**:
   - 관문은 전역·run 무결성·stderr·기호 관문입니다.
     - stderr: 대조 `136.err` 의 경고 줄 254 행(`vtrip_attach`)을, 변형마다 줄 지도로 옮긴 줄 번호로 바꾼 글과 같아야 합니다(§902 꼴; python 셈으로 `t01`·`t03` 320, `t02` 319, `t04` 313; 도구가 지도로 다시 셈).
     - 기호 관문: 대조의 STABS 밖 기호 73 개와 이름·종류·절·결합이 같고 중복이 없어야 합니다.
     - 자료·`__const` 의 지역·외부 기호 자리(`_llc_snap` 38, `_arphrd_ether` 48, `_arphrd_ieee802` 56, `_vtrip_mtu` 60, `_SRTablePrototype` 0, `_IFTYPE_IP` 16, `_IFTYPE_NULLSAP` 40)와 COMMON 크기(`_etherbroadcastaddr` 8, `_ifnet` 8, `_rawintrq` 24)도 대조와 같아야 합니다.
     - 텍스트 기호의 자리는 관문이 아니라 지지 조건입니다(원본 차례: 외부 `_SRHash` 0·`_SRIsEqual` 44·`_vtrip_config` 3580·`_nullsap_input` 3616, 지역 `_vtrip_output` 96·`_vtrip_control` 712·`_vtrip_getbuf` 1036·`_vtrip_input` 1148·`_vtrip_attach` 3044·`_llc_reply` 4128·`_llc_send` 4156).
   - 지지 = L1 사유 없는 OBJECT_MATCH, 절 크기가 `__text` 4,316 · `__data` 229 · `__const` 55, 텍스트 기호 자리가 위 차례와 같음, L1 함수 결과 열넷(텍스트 열하나와 `__const` 셋)이 모두 MATCH(`refs_unverified` 0)입니다. 열하나의 이름·차례·크기 단정은 `__TEXT,__text` 항목에만 둡니다.
   - 그 밖은 `not supported` 입니다.
4. **기록** `09_validation/reconstruction/m5-sparc-vtrip-911-20261116.json`, 두 번 돌려 바이트째 같음.
5. **합성 시험** `test_m5_sparc_vtrip.py`:
   - 넷의 편집 글을 시험 안에서 따로 만든 글과 맞댑니다(팔 지우기 = 07, SPARC 쪽 보기의 함수 정의 차례).
   - 앵커 거부, 기호 관문·판정 갈래·고르기·덮어쓰기 검사를 둡니다.
6. **독립 검증** `scratch/p911/verify911.py`(§901 의 `__text`/`__data` 풀이에 `__const` 를 더함):
   - `__data` 자리는 §901 꼴로 원본 낱말에서 기준 하나를 추론합니다(대조에서는 0xf010c240).
   - `__const` 는 외부 기호 `_SRTablePrototype` 의 원본 주소(0xf00f4c98)를 기준으로 둡니다. 재배치 셋(0·4 → `_SRHash`·`_SRIsEqual`, 8 → `_NXNoEffectFree`)을 풀고 나머지 바이트(끝 3 B 포함)를 맞댑니다. 원본 절 안에 드는지도 봅니다.
   - 쓰이지 않은·어긋난·밖의 재배치는 거부합니다. `__const` 포인터·바이트·끝·배치 없음의 음성 시험을 둡니다.
   - 07 불변, 스테이지 글 스스로 구성, 참조 줄, run 무결성, 지문·이미지, 원본 경계(`save` 열하나).
   - 컴파일된 객체마다 `__text`·`__data`·`__const` 전체를 원본과 맞대어 지지를 스스로 정하고 기록과 맞댑니다.
   - 자체 시험은 결과와 상관없이 돌립니다.

### 911.4 하지 않는 것
- 07 변경, 덮어쓰기, 링크, x86·m68k 컴파일, 다른 남은 객체, 커밋. 지지되면 반영 꼴은 사용자에게 묻습니다.

### 911.5 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. 기호 관문에서 '지역 기호의 자리는 보지 않음' 으로 적어, 자료·`__const` 기호 자리와 COMMON 크기까지 빼 버릴 뻔했습니다. 텍스트 자리만 지지 조건으로 돌리고 나머지는 관문에 둡니다.
2. stderr 를 '대조와 같음' 으로 적었습니다. 경고 줄(254 행)이 팔 때문에 옮겨 가므로, 줄 지도로 옮긴 기대 stderr 가 맞습니다.
3. 절 크기를 '대조와 같음' 으로 적었습니다. `__text` 는 4,316 B 로 달라집니다. L1 함수 결과에는 `__const` 셋도 들어 있어(모두 열넷), 열하나의 차례 단정은 텍스트 항목에만 둬야 합니다.
4. `vtrip_attach` 의 '다른 곳은 두 곳뿐' 을 낱말 차이처럼 적었습니다. 소스 꼴로 두 곳이고, 갈래 변위 둘이 함께 달라집니다.
5. 독립 검증의 `__const` 배치와 확인 방법을 적지 않았습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 원본 크기·차례, 셋의 대응(재배치 밖 0 차이), 절 크기, 컴파일 줄, m68k 없음 | `_facts.out`·`_attach_diff.out`(python) | ✅ 사실 |
| '두 곳' 은 소스 꼴 기준, 갈래 변위 둘이 함께 바뀜 | `_attach_side.out` +0x1c·+0x38 | ✅ 내 오류 4 |
| 정의 옮김은 C·두 지우개에 문제없음, 탭 지시문, 옮긴 몸에 문자열 상수 없음 | `stage_sparc.py:744` 의 `'#if\t' + arch`, 07 288–339 행 열람 | ✅ 사실 |
| 249 행 진단 표기 둘(`!vmtu`, `!vp->vmtu`) | 설계 | ✅ `t05`·`t06` 더함 |
| 기호 73 개와 자료·`__const`·COMMON 값 | 내 python 셈(`_ctrl_syms.out`) | ✅ 내 오류 1 |
| stderr 경고 줄 254, 옮김이 필요 | `m3p832-cc/out/_log/136.err`(RUN 순번 136) | ✅ 내 오류 2(줄 번호는 도구가 줄 지도로 셈) |
| L1 함수 결과 열넷, 텍스트만 열하나 단정 | python `compare` 결과(텍스트 11 + `__const` 3) | ✅ 내 오류 3 |
| `__const` 기준·재배치 셋·끝 바이트 | `_ctrl_syms.out`(`__const` 재배치 지역 2 + 외부 1) | ✅ 내 오류 5(주소는 검증기가 원본 기호로 정함) |

### 911.6 결과(2026-11-16; 실기는 컴파일만, 07 변경 없음)
내 오류(먼저):
1. 합성 시험 하나의 기대값(표지 줄 수)을 손으로 12/9 로 적었습니다. 도구 글은 따로 만든 글과 같았고, python 으로 다시 세어 11/8 로 고쳤습니다(이동 팔 2 + 옛 자리 3 + 244 행 3 + 249 행 3).
2. 처음 쓴 도구는 대조 객체 SHA 를 앞 12 자만 봤습니다. 앞 도구들처럼 전체 SHA 로 고정하고, 대조 stderr(`136.err`)의 SHA 도 더했습니다.
3. 독립 검증기의 대조 항목에서 '`__data` 기준 하나가 추론됨' 을 기대했습니다. 대조는 텍스트 차례가 원본과 달라 원본 낱말에서 후보가 열셋 나옵니다. `__data` 를 0xf010c240 으로 주고(후보 안에 있음) `__data`·`__const` 가 모두 같고 `__text` 만 다름을 보도록 고쳤습니다.
4. 독립 검증기의 자체 시험 '외부 덧셈값을 버리면 달라짐' 은 이 객체에서 쓸 수 없었습니다. 외부 재배치 덧셈값이 모두 0 입니다(python 셈 0 개). '외부 대상 이름 바꿈(`_strcmp` → `_printf`)이면 달라짐' 으로 바꿨습니다.
5. 앞 검증기 결과를 'FAIL 로 시작하는 줄 수' 로 셌습니다. 그러다 verify909 의 맺음 줄 `FAILURES 10 / 11` 까지 세어 2 로 잘못 봤습니다. 맺음 줄과 실패 항목 글로 보도록 고쳤습니다.

- **도구**: `10_tools/reconstruction/m5_sparc_vtrip.py`(271 줄)와 `test_m5_sparc_vtrip.py` 8/8. 앞 도구는 고치지 않았고, `test_m5_sparc_dlabel`·`test_stage_sparc` 는 그대로 OK 입니다.
- **스테이지·run**:
  - `m5p911-t01`…`t06-stage`: `m3p910-stage` 에서 `if_vtrip.c` 하나만 바뀝니다.
  - run `m5p911-sparc-t01`…`t06`: 모두 상태 `00 0` 입니다. 지문은 앞뒤가 같고 §910 post 와도 같습니다.
  - stderr 는 대조의 경고 한 줄을 줄 지도로 옮긴 것과 같습니다(`t01`·`t03`·`t06` 320, `t02`·`t05` 319, `t04` 313).
- **판정**: 기록은 `09_validation/reconstruction/m5-sparc-vtrip-911-20261116.json` 이고, 비교기를 두 번 돌려 바이트째 같았습니다.

| 변형 | 249 행 꼴 | `__text` | L1 | 판정 |
|---|---|---|---|---|
| `t01` | `if (vp->vmtu) vmtu = vp->vmtu; else vmtu = vtrip_mtu;` | 4,316 | 사유 없는 OBJECT_MATCH | **supported** |
| `t02` | `vmtu = vp->vmtu; if (vmtu == 0) …` | 4,312 | NOT_MATCH | not supported |
| `t03` | `if (vp->vmtu == 0) … else …` | 4,316 | NOT_MATCH(참조는 같고 바이트 다름) | not supported |
| `t04` | 07 그대로(정의 차례·244 행만) | 4,312 | NOT_MATCH | not supported |
| `t05` | `t02` 의 `!vmtu` 표기 | 4,312 | NOT_MATCH | not supported |
| `t06` | `t03` 의 `!vp->vmtu` 표기 | 4,316 | NOT_MATCH | not supported |

- **`t01` 객체**:
  - 기호 관문은 참입니다(73 개, 자료·`__const` 자리와 COMMON 크기가 대조와 같음).
  - 텍스트 기호 자리는 원본 차례와 같습니다(`_vtrip_control` 712, `_vtrip_getbuf` 1036, `_vtrip_input` 1148, `_vtrip_attach` 3044 등).
  - 배치는 `__text` 0xf002a91c, `__data` 0xf010c240, `__const` 0xf00f4c98 이고, L1 함수 결과 열넷이 모두 MATCH 입니다.
- **고르기**: 지지된 것은 `t01` 하나입니다. `t04` 가 4,312 B 이므로 정의 차례만으로는 맞지 않고, 249 행의 꼴이 필요합니다.
- **독립 검증** `scratch/p911/verify911.py`(출력 `verify911.out`) 14/14:
  - 07 불변, 스테이지 글 스스로 구성(팔 지우기 = 07, SPARC 쪽 정의 차례), 스테이지·명령·지문·run 무결성, 줄 지도로 옮긴 stderr.
  - 원본 행(`save` 열하나), 기호 집합, 스스로 쓴 `__text`·`__data`·`__const` 풀이:
    - `t01` 은 바이트가 모두 같습니다(`__data` 후보 하나 0xf010c240, `__const` 는 `_SRTablePrototype` 에서 0xf00f4c98).
    - 나머지 다섯은 다릅니다.
  - 대조로 `__data`·`__const` 배치를 확인했습니다.
  - 기록 = 스스로 정한 결론, 계획 파일이 시간 무관 꼴임을 확인했습니다.
  - 자체 시험 18/18 을 `t01` 객체로 돌렸습니다.
  - 앞 검증기도 예상대로입니다: verify910 ALL OK 15/15, verify909 는 덮어쓰기 없음 항목만 실패.
- **한계**: 바이트가 맞아도 원본 소스의 표기가 하나로 정해지지는 않습니다(예: 244 행 비교 차례와 `if/else` 꼴만 지지됨). x86·m68k 는 컴파일하지 않았고, 링크는 하지 않았습니다. 집계는 바뀌지 않습니다(반영 전).
- **다음**: 반영 꼴은 사용자에게 묻습니다. 추천은 SPARC 덮어쓰기 `07_kernel/v183.34/sparc/src/bsd/net/if_vtrip.c` 에 `t01` 팔 넷(표지 `plan 912 (SPARC)`)을 두는 것입니다. 07 본 파일은 x86 이 쓰므로 바꾸지 않습니다. 반영은 §912 에서 합니다.

### 911.7 사용자 결정(2026-11-16)
- D229: "SPARC 덮어쓰기 (Recommended)". `07_kernel/v183.34/sparc/src/bsd/net/if_vtrip.c` 에 `t01` 팔 넷을 둡니다. 07 본 파일·공통·m68k 는 바꾸지 않습니다. 반영은 §912 에서 합니다.

## 912. M5-SPARC-95 — D229 반영: `if_vtrip.c` SPARC 덮어쓰기(§911 `t01`), 한 번 컴파일(코딩 전 계획, 2026-11-16; 실기는 컴파일만, 07 본 트리 불변)

### 912.1 사실(python; `scratch/p912/_facts.out`)
- **07 본 파일** `07_kernel/src/bsd/net/if_vtrip.c`:
  - 419 줄, SHA `a860dd46c9c1…`, PROVENANCE 1024 행(`authored`, D024·D027·D054).
  - 덮어쓰기는 없습니다. `m3p910-stage` 에서 이 파일은 07 본 파일입니다.
- **§911 `t01` 탐침 파일** `08_build/runs/tools/m5p911-t01-stage/src/bsd/net/if_vtrip.c`: 488 줄, SHA `f849cd21…`, 표지 `plan 911 (SPARC)` 11 줄(162·216·299·301·303·308·313·315·353·354·408 행). 'plan 91x' 글은 그 밖에 없습니다.
- **덮어쓰기 꼴**(시제품 `scratch/p912/_ovl.c`):
  - 탐침 파일에서 `plan 911 (SPARC)` 만 `plan 912 (SPARC)` 로 바꾼 것입니다. 488 줄, SHA `55393b9c…`, 표지 자리는 같습니다.
  - 07 과의 차이는 +69/−0 입니다. 머리 팔은 없습니다(프로젝트 작성 글, D030 해당 없음).
  - `verify811` 의 '프로젝트 글만' 검사 낱말은 없습니다.
- **stderr**: §911 `t01` run 의 stderr 는 경고 한 줄(`if_vtrip.c:320:`)이고, 대조 `136.err`(254 행)를 줄 지도로 옮긴 것과 같습니다. 반영 run 도 이 글(함수 맥락 줄 포함 두 줄)과 같아야 합니다(표지 글은 숫자 한 자만 다르고 길이·줄 차례는 같음).
- **집계 열쇠** `V815__L2_313__if_vtrip.o`(지금 NOT_MATCH). §910 기록의 changed 는 `{V815__L2_203__disk_label.o: ['NOT_MATCH', 'OBJECT_MATCH']}` 이고, 그 뒤 집계는 188/27/2/4 입니다.
- **기준 스테이지** `m3p910-stage`. 지금 `SPARC_C` 31, 허용 계획 39, 관문 52 입니다.

### 912.2 방법(§904·§908 꼴의 표지 번호 되돌림)
1. **07 기록**(D229 범위; PROVENANCE·MODIFICATIONS·README·DECISIONS 는 고치기 전에 `scratch/p912/*.before912` 로 보존):
   - 새 파일 `07_kernel/v183.34/sparc/src/bsd/net/if_vtrip.c` = `vt_build(07 본 파일, 912)`.
   - 차이 `06_reconstruction/evidence/sparc-if_vtrip.diff`(+69/−0).
   - PROVENANCE 끝 한 행:
     - 종류는 07 행과 같은 `authored` 입니다.
     - 근거 칸은 07 행 글 + ', through 07_kernel/src/bsd/net/if_vtrip.c (SHA-256 …); D024, D027, D054, D229' 입니다.
     - 원 경로 칸은 07 행과 같습니다.
     - 고지 칸은 07 행 글에 '; the SPARC arms (plan 912) are authored from the SPARC original bytes (D024, plan 911 t01)' 를 붙입니다.
     - `changes` 칸에 계획 912 (D229)·덮어쓰기 SHA·차이, `evidence` 칸에 두 기록을 둡니다.
   - MODIFICATIONS 끝 한 행을 둡니다.
   - `v183.34/README.md` 46 행 끝에 한 문장(x86 은 07 본 파일을 쓰고, m68k 는 이 파일을 컴파일하지 않음)을 붙입니다.
2. **`stage_sparc.py`**:
   - `SPARC_C['src/bsd/net/if_vtrip.c'] = 912`, 허용 계획에 912, 머리 설명에 Plan 912 문단을 둡니다.
   - 상수 `STAGE_910`, `VT`, `VT_PROBE = '08_build/runs/tools/m5p911-t01-stage'`, `VT_MAIN_SHA`, `VT_POS` 를 둡니다.
   - `vt_build(main_text, n)`: 07 본 글에서 스스로 만듭니다(`m5_sparc_vtrip.py` 를 들이지 않음). 앵커를 단정하고, 팔 넷을 넣고, `vk_strip` 결과가 07 이어야 합니다.
   - `vt_restore(overlay, main)`: 바이트째 `vt_build(main, 912)` 일 때만 07 본 파일을 돌려줍니다.
   - `vt_number_back(overlay)`: ① 표지 11 줄이 `VT_POS` 에 있고 `plan 912 (` 가 정확히 11 번이며, 표지 글이 `vt_marks(912)` 와 정확히 같은지 봅니다. ② 입력에 `plan 911` 이 있으면 `None` 입니다(머리 팔이 없으므로 앞에서 막아도 맞는 글은 거부되지 않음). ③ `plan 912 (SPARC)` 를 `plan 911 (SPARC)` 로 바꿉니다.
   - `precheck_912`(세 항목): `m3p910-stage` 와 경로가 같고 다른 파일은 하나. 다시 만든 글·복원·표지. 되돌림 = §911 `t01` 탐침 파일. 출처가 SPARC 덮어쓰기.
   - 선택 사슬 둘 맨 앞에 `PLAN >= 912`, 관문 사슬에 `(910, STAGE_910) if PLAN >= 912`(관문 53)를 둡니다.
   - 시험 `test_vtrip_restore`·`test_precheck_912`(§910 시험 꼴, `test_precheck_910` 뒤)를 둡니다. 음성 시험은 표지 빈칸·지시문 바꿈, 표지 더함·뺌, `plan 911` 글 끼움, 팔 본문 바꿈입니다. 앞 계획 39 개 `skip`, `SPARC_C` ≤912 = 32 입니다. 앞 시험의 범위 단정(≤N)은 고치지 않습니다.
3. **스테이지** `m3p912-stage`(바뀐 횟수 1)와 **관문** 53 을 만듭니다(`stage_sparc.py --plan 912 stage …` / `gates 08_build/artifacts/m3p912/gates`).
4. **명령** `m5_sparc_vtrip.py adopt-cmd` 로 `08_build/runs/tools/m3p912-cc.cmd` 를 만든 뒤, **run** `m3p912-cc`(`-o stage/V912__L2_313__if_vtrip.o`)를 `scratch/p912/run912.sh`(§910 꼴; 지문 기준 `m5p911/tools-post.txt`)로 돌립니다.
5. **비교** `m5_sparc_vtrip.py adopt-compare`(§910 꼴):
   - run 관문 아홉, stderr = §911 `t01` run 의 stderr(320 행)입니다.
   - `t01` 객체와 `canon`·`obj_sig` 가 같아야 합니다.
   - L1 사유 없는 OBJECT_MATCH, 배치 `__text` 0xf002a91c · `__data` 0xf010c240 · `__const` 0xf00f4c98, 함수 결과 열넷 모두 MATCH 여야 합니다.
   - 스테이지(계획 912·사전 검사 셋·출처·바뀐 횟수 1), 덮어쓰기 SHA, 관문 53, `provenance_ok912`, MODIFICATIONS 1 행을 봅니다.
   - 집계는 `changes_912 = DL.changes_910(…) + [§910 기록의 changed 통째]` 입니다(그 사전을 단정; 바뀜 사전 22). CBI 27, 앞 188/27/2/4, 뒤 189/27/2/3 입니다.
   - 기록 `m5-sparc-vtrip-adopt-20261116.json` 을 두 번 만들어 바이트째 같아야 합니다.
   - `Q`(`m5_sparc_probe2`)와 `m5_sparc_dlabel` 은 반영 함수 안에서만 들입니다. `DL` 의 전역(`KEY`·`SRC`·`TEXT0`·경로·출처 상수)은 쓰지 않고, `changes_910` 만 부릅니다.
   - 기록의 `inputs` 에 §910 반영 기록과 §911 탐침 기록을 더하고, `tools` 에 `m5_sparc_vtrip.py`·`m5_sparc_dlabel.py`·`macho_obj.py` 를 더합니다.
6. **합성 시험** `test_m5_sparc_vtrip.py` 에 `changes_912`·`provenance_ok912` 를 더합니다.
7. **회귀** 65 개(63 + §910 반영 + §911 탐침)를 돌립니다.
   - §911 기록은 이 절에서 `m5_sparc_vtrip.py` 가 바뀌므로 `tools` 칸만 다를 것입니다(정규화 `tools` 만).
   - 앞 검증기 예상:
     - 통과: 893 16/16, 899 18/18, 901 20/20, 904 15/15, 906 15/15, 908 15/15, 910 15/15.
     - 실패(덮어쓰기 없음 항목 하나): 903 11/12, 905 10/11, 907 10/11, 909 10/11.
     - 911: 12/14. '덮어쓰기 없음' 항목과, 기록의 도구 SHA 를 지금 `m5_sparc_vtrip.py` 와 맞대는 기록 항목이 실패합니다(도구가 바뀜). 자체 시험·앞 검증기 항목은 그대로입니다.
     - `verify811`: 마지막 수는 검사 수입니다. 새 덮어쓰기마다 '프로젝트 글만' 검사가 하나 늘어 76, BAD 25 를 예상합니다.
8. **독립 검증** `scratch/p912/verify912.py`(§908·§910 검증기 꼴, §911 의 `__const` 풀이):
   - 덮어쓰기를 스스로 구성하고, 팔 지우기 = 07, 번호 되돌림 = 탐침, 차이 재생성을 봅니다.
   - 기록 넷을 시간 무관 꼴로 봅니다.
   - 스테이지(바뀐 횟수 1)·관문 53, run 아홉, 지문, `t01` 객체와 서명 같음을 봅니다.
   - `__text`·`__data`·`__const` 전체를 원본과 맞대고, 자체 시험을 돌립니다.
   - 최신 객체 목록 221/33(`if_vtrip` = `m3p912-cc`), 변경 기록 32 개·CBI 27 로 집계를 셉니다.
   - 앞 검증기를 돌리고, 결과 기록과 맞댑니다.

### 912.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, 링크, x86 컴파일, 다른 남은 객체, 커밋.

### 912.4 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. `verify911` 반영 뒤 예상을 13/14 로 적었습니다. 제 검증기는 기록의 도구 SHA 를 지금 도구와 맞대므로, 기록 항목도 실패해 12/14 입니다.
2. `verify811` 의 마지막 수를 BAD 수처럼 읽어 75 를 그대로 예상했습니다. 그 수는 검사 수이고, 새 덮어쓰기마다 검사가 하나 늘어 76 입니다(BAD 25). §910 결과의 '검사 75, BAD 25' 는 §910 뒤 값으로 맞습니다.
3. `vt_number_back` 이 표지 글을 보지 않았습니다(§910 에서 시험이 잡은 것과 같은 꼴). 
4. 반영 명령을 만드는 `adopt-cmd` 단계를 적지 않았습니다.
5. `m5_sparc_vtrip.py` 에 `Q` 들임이 없는데 §910 비교 코드를 그대로 옮기려 했습니다.
6. 'stderr 의 표지 글 길이가 다름' 은 틀렸습니다(숫자 한 자만 다르고 길이 같음).

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| verify911 은 12/14(덮어쓰기 없음 + 기록 도구 SHA) | `scratch/p911/verify911.py:416`(`rec['tools']['m5_sparc_vtrip.py'] == H(…)`) | ✅ 내 오류 1 |
| verify811 은 76/BAD 25, 마지막 수는 검사 수 | `scratch/p811/verify811.py:55`(덮어쓰기 파일마다 check), `scratch/p910/verify811_after.out` 끝 `SOME BAD 75` | ✅ 내 오류 2 |
| 912.1 사실(줄 수·SHA·표지·차이·열쇠·31/39/52) | `scratch/p912/_facts.out`(내 python) | ✅ 사실 |
| 번호 되돌림 차례는 맞음, 표지 글 검사 더할 것 | `stage_sparc.py:1317`(`dl_marks(910)` 비교) | ✅ 내 오류 3 |
| 고칠 자리(130·211·1322 부근·1660·1661·2419 뒤·2534·2722), 시험은 2006 앞 | `stage_sparc.py` grep 출력, `test_stage_sparc.py:1899–2005` 열람 | ✅ 사실(줄 번호는 편집 때 다시 찾음) |
| `Q` 들임 없음 | `m5_sparc_vtrip.py:7–12` grep | ✅ 내 오류 5 |
| adopt-cmd 단계 빠짐 | `scratch/p910/run910.sh:13`(명령 파일을 씀) | ✅ 내 오류 4 |
| 앞 검증기의 최신 객체 목록은 명시 목록이라 새 run 에 흔들리지 않음 | `scratch/p910/verify910.py:369`(계획 번호 목록) | ✅ 사실(내가 먼저 열어 봄) |
| README 46 행에 붙여야 줄 수 60 유지 | `verify910.py:445`(`rm.count('\n') == … == 60`) | ✅ 사실(계획대로) |
| 회귀 65, 정규화는 앞 꼴 + 최상위 `tools` | `scratch/p910/regress.py:14–22` | ✅ 사실 |
| 표지 글 길이 같음 | 'plan 911' 과 'plan 912' | ✅ 내 오류 6 |

### 912.5 결과(2026-11-16; 실기는 컴파일만, 07 본 트리 불변)
내 오류(먼저):
1. 독립 검증기를 verify911 조각으로 조립하면서 끝 표지를 두 번 잘못 골랐습니다. 처음은 `okc = `, 다음은 `okerr = ` 로, 둘 다 파일에 두 번씩 있습니다. 조립 스크립트의 '한 번만 있어야 함' 단정이 잡았고, `okc = ' -c src`·`okerr = H(CERR)` 로 고쳤습니다. 모든 표지의 횟수를 python 으로 다시 셌습니다.
2. 코딩 전 오류 여섯은 912.4 에 적었습니다.

- **07 기록**:
  - 새 파일 `07_kernel/v183.34/sparc/src/bsd/net/if_vtrip.c`(488 줄, SHA `55393b9c…`, 표지 11 줄)와 차이 `06_reconstruction/evidence/sparc-if_vtrip.diff`(+69/−0).
  - PROVENANCE 1,329 줄(`authored`, D024·D027·D054·D229), MODIFICATIONS 864 줄, `v183.34/README.md` 46 행(60 줄 그대로).
  - 07 본 트리는 변경 0 입니다.
- **도구**:
  - `stage_sparc.py --plan 912`: `SPARC_C` 32, 허용 계획 40, 관문 53. `vt_marks`·`vt_build`·`vt_restore`·`vt_number_back`(표지 글까지 확인)·`precheck_912` 를 더했습니다. 시험 56/56.
  - `m5_sparc_vtrip.py` `adopt-cmd`·`adopt-compare`(`Q`·`m5_sparc_dlabel` 은 함수 안에서 들임). 시험 10/10.
  - 앞 도구 시험(`dlabel`·`kexit`·`kmsg`·`mloader`)은 그대로 OK 입니다.
- **스테이지·관문**: `m3p912-stage`(891 파일, 사전 검사 3/3, 이 파일 바뀐 횟수 1), 관문 53 개 모두 참(`sparc910` 포함).
- **run** `m3p912-cc`: 지문은 앞뒤가 같고 §911 post 와도 같습니다. 상태 `00 0`, stderr 는 §911 `t01` run 과 같습니다(경고 한 줄, 320 행).
- **판정**:
  - L1 사유 없는 OBJECT_MATCH. 배치는 `__text` 0xf002a91c, `__data` 0xf010c240, `__const` 0xf00f4c98 이고, 함수 결과 열넷이 모두 MATCH 입니다.
  - 반영 객체는 §911 `t01` 객체와 바이트째 같습니다(관찰). 요구한 것은 `canon`·`obj_sig` 같음입니다.
- **집계**: OBJECT_MATCH 188 → **189**, CODE+BSS_INFERRED 27, L1_RESOLVED_MATCH 2, 남은 4 → **3**(총 221; 바뀜 사전 22).
- **기록** `09_validation/reconstruction/m5-sparc-vtrip-adopt-20261116.json`(비교기 두 번 바이트째 같음).
- **회귀**:
  - `scratch/p912/regress.py`: 앞 비교 기록 65 개가 모두 `tools` 밖에서 같습니다(`ALL True 65`).
  - 앞 검증기:
    - 통과: 893·899·901·904·906·908·910.
    - 903 11/12, 905 10/11, 907 10/11, 909 10/11 은 '덮어쓰기 없음' 항목만 실패합니다.
    - 911 은 12/14 입니다('덮어쓰기 없음'과 기록의 도구 SHA 항목).
  - `verify811`: 검사 76, BAD 25 입니다. BAD 항목은 §910 뒤와 같고, 수가 늘어나는 두 항목만 49→50·64→65 로 바뀌었습니다. 새 파일은 OK 입니다.
- **독립 검증** `scratch/p912/verify912.py`(출력 `verify912.out`) 18/18:
  - 덮어쓰기 글 스스로 구성(팔 지우기 = 07, 번호 되돌림 = 탐침), 차이 재생성, 스테이지·관문 53, 지문, run 아홉 항목과 줄 지도로 옮긴 stderr.
  - `t01` 과 같은 객체, 원본 행, 기호 집합, `__text`·`__data`·`__const` 전체를 스스로 풀어 원본과 맞댐. 자체 시험 18 개.
  - 최신 객체 목록 221/33, 변경 기록 32 개·CBI 27 로 스스로 셈한 집계 188/27/2/4 → 189/27/2/3.
  - 기록 넷을 시간 무관 꼴로 확인하고, 앞 검증기 열둘의 결과와 결과 기록을 맞댔습니다.
- **한계**: x86 은 컴파일하지 않았습니다(관문이 스테이지 불변을 보임). 링크는 하지 않았습니다. 바이트가 맞아도 원본 소스의 표기가 정해지지는 않습니다.
- **다음**: 남은 3 은 `kern_prot`·`ip_output`(보류)·`tty` 입니다.

## 913. M5-SPARC-96 — `tty` 의 SPARC 꼴: 특수 문자 비교를 부호 없는 바이트로(`CCEQ`·1068·1121 행; SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만)

### 913.1 사실(python; `scratch/p913/_facts.out`, `_side_small.out`, `_ttyinput_win.out`, `_side_big.out`)
- **입력 파일**: SPARC 가 컴파일하는 `tty.c` 는 공통 덮어쓰기 `07_kernel/v183.34/common/src/bsd/kern/tty.c` 입니다(2,762 줄, SHA `e4c9199d…`, 표지 `plan 824 (183.34)` 8 줄, D187).
  - `m3p832-stage`·`m3p912-stage` 의 파일이 이것입니다. 07 본 파일(`9edf3751…`)은 x86 이 씁니다. m68k 도 공통 파일을 씁니다.
  - SPARC 덮어쓰기는 없습니다.
- **대조** `m3p832-cc` `V832__L2_345__tty.o`(SHA `19917f2d…`; 컴파일 줄 `m3p815-cc.cmd:497`, stderr 0 B):
  - 절은 `__text` 19,632 B(재배치 701) · `__data` 810 B · `__bss` 4 B 입니다.
  - STABS 밖 기호 102 개(외부 텍스트 40, 미정의 42, COMMON 13, 자료 6, `__bss` 지역 `_ntys` 1)입니다.
  - L1 은 `NOT_MATCH`(`__TEXT,__text: unverified`·`__DATA,__bss: unverified`)입니다. 배치는 `__data` 0xf010b5a0(810 B 모두 같음), `__text`·`__bss` 없음이고, 함수 결과는 0 건입니다(텍스트를 놓지 못함).
- **원본 행** 0xf0016578–0xf001b1c0(19,528 B)은 `save` 마흔 개로 나뉩니다. 함수 차례와 외부 기호 40 개의 자리는 객체와 같습니다.
  - 크기가 다른 함수는 넷입니다(객체 − 원본): `_ttyinput` +4, `_ttyblkin` +4, `_ttcooked` +76, `_ttread` +20. 합은 +104 B 입니다.
- **차이의 꼴**(명령 대조; 재배치 낱말 밖):
  - 원본의 특수 문자 비교는 `and 0xff,%i0,%oN; cmp %oN,0xff; …; ldub [v],%o0; cmp %oN,%o0` 꼴입니다. 곧 `(u_char)c` 를 한 번 셈해 0377 과 맞대고, 같은 값을 **부호 없이** 읽은 특수 문자와 맞댑니다.
  - 객체는 `sll …,0x18; ldsb [v]; sra …,0x18; cmp` 꼴로 두 값의 부호를 확장합니다.
  - 이 꼴은 `CCEQ` 매크로(975 행 `#define\tCCEQ(v, c)\t((u_char)(c) != 0377 && (char)(c) == (char)(v))`, 계획 245·488 의 프로젝트 글)에서 옵니다. 쓰임은 18 줄 20 곳입니다.
  - `_ttyinput`(1068 행)·`_ttyblkin`(1121 행): `((u_char)tp->t_stopc != 0377 && tp->t_startc == tp->t_stopc)` 입니다.
    - 원본은 `ldub t_stopc → %o1; cmp %o1,0xff; …; ldub t_startc → %o0; cmp %o1,%o0` 입니다. `t_stopc` 가 왼쪽이고 둘 다 부호 없습니다.
    - 이것은 `CCEQ(tp->t_startc, tp->t_stopc)`(1436 행에 같은 꼴이 있음)를 부호 없는 `CCEQ` 로 펼친 차례와 같습니다.
  - `t_startc` 들은 `char` 입니다(`07_kernel/nextdev/bsd/sys/ttychars.h:31`).
  - 이 밖의 차이(`_ttcooked` 1192–1193·1283 둘레의 갈래 구조, `_ttread` 의 비교 차례(STABS 는 1704 행이지만 소스로는 1707 행 `lastcc < tp->t_rawq.c_cc`), 레지스터 `%l3`/`%l4`·`%l4`/`%l5` 바뀜)는 `CCEQ` 를 바꾼 뒤 남는지를 이 탐침에서 봅니다(가설: 레지스터 배정과 갈래 꼴은 크기 변화의 뒤따름).
- **참조**: Darwin 0.1 `bsd/sys/termios.h:110` `CCEQ(val, c)` 는 `((c) == (val) ? (val) != _POSIX_VDISABLE : 0)` 로 다른 꼴입니다. NeXTMach mk-108.1 `bsd/tty.c` 에는 `CCEQ` 가 없습니다. 이 절은 참조 글을 들이지 않습니다.
- **가설**(확인 안 됨): SPARC 원본 소스의 `CCEQ` 는 부호 없는 비교 `(u_char)(c) == (u_char)(v)` 이고, 1068·1121 행은 `CCEQ(tp->t_startc, tp->t_stopc)` 꼴입니다. m68k 는 바이트 비교(`cmpb`)라 이 차이가 드러나지 않을 수 있습니다. 이 절에서는 m68k·x86 을 시험하지 않으며, 반영은 SPARC 덮어쓰기(공통 파일을 가림)만 생각합니다.

### 913.2 변형(실행 전 고정; SPARC 만, 모두 `#if\tsparc` 팔·`#else` 에 공통 줄·`#endif`, 표지 `plan 913 (SPARC)`)
- `c01`:
  - 975 행 팔 `#define\tCCEQ(v, c)\t((u_char)(c) != 0377 && (u_char)(c) == (u_char)(v))`.
  - 1068·1121 행 팔 `\t\t     CCEQ(tp->t_startc, tp->t_stopc)))`.
- `c02`: 975 행 팔만 둡니다(진단: 1068·1121 행의 몫을 가름).
- `c03`: 975 행 팔과 1068·1121 행 팔 `\t\t     ((u_char)tp->t_stopc != 0377 && (u_char)tp->t_startc == (u_char)tp->t_stopc)))` 입니다(진단: 비교 차례의 몫).
- `c04`: `c01` 에서 975 행 팔만 `((u_char)(c) == (u_char)(v) && (u_char)(c) != 0377)` 로 둡니다(진단: `&&` 두 항의 차례).
- `v` 만 바꾸는 꼴은 두지 않습니다. `c` 에 `TTY_QUOTE` 가 실릴 수 있는데, 원본의 같음 비교는 가린 바이트를 쓰기 때문입니다(1180·1774 행).
- 이 꼴들은 탐침이며, 바이트가 맞아도 원본 매크로의 표기가 하나로 정해지지는 않습니다.
- 고르는 차례는 `c01`·`c04`·`c03`·`c02` 입니다. 텍스트·데이터가 지지된 것 가운데 앞의 것을 고르고, 둘 이상이면 사용자에게 묻습니다.

### 913.3 방법(새 도구 `10_tools/reconstruction/m5_sparc_tty.py`; §911 `m5_sparc_vtrip.py` 꼴과 §900 `m5_sparc_vfs.py` 의 `__bss` 판정 꼴, 앞 도구는 고치지 않음)
1. **스테이지** 넷 `08_build/runs/tools/m5p913-<vid>-stage`(지시문은 `#if\tsparc` 처럼 탭):
   - `m3p912-stage` 사본에서 `tty.c` 하나만 바꿉니다.
   - 공통 파일 SHA·줄 수·앵커를 단정합니다. 1068·1121 행의 글은 서로 같아(두 번 나옴) 줄 번호와 둘레 줄로 앵커를 정합니다. '공통 파일에 `sparc`·`m68k` 가 없음' 같은 앞 도구의 단정은 옮기지 않습니다(`plan 824` 팔이 있음).
   - 내 팔을 지우면 공통 파일이어야 합니다(`plan 824` 팔은 건드리지 않음).
2. **run** 넷 `m5p913-sparc-<vid>`: `m3p815-cc.cmd:497` 에서 `-o` 만 바꿉니다. 스크립트는 §911 꼴(지문 기준 `08_build/artifacts/m3p912/tools-post-m3p912-cc.txt`)입니다.
3. **판정**:
   - 관문:
     - 전역·run 무결성.
     - stderr: 대조가 0 B 이므로 0 B.
     - 기호: STABS 밖 102 개가 이름·종류·절·결합째 대조와 같습니다. 자료·`__bss` 자리와 COMMON 크기도 같고, 중복이 없습니다.
   - **텍스트·데이터 지지**: 조건을 모두 만족해야 합니다.
     - L1 사유가 없거나 `['__DATA,__bss: unverified']` 하나뿐입니다.
     - 배치는 `__text` 0xf0016578, `__data` 있음입니다.
     - 절 크기는 19,528 · 810 · 4 입니다.
     - 함수 마흔의 이름·차례·크기가 원본과 같고, 텍스트 기호 자리가 원본 `save` 자리와 같습니다.
     - 모든 함수에 바이트·참조 차이가 없습니다(`__bss` 참조 미검증은 허용, §900 꼴). 그래서 `__bss` 를 참조하는 함수는 `MATCH_UNVERIFIED` 일 수 있습니다. 풀지 못한 재배치 참조가 있으면 사유가 `BSS_ONLY` 밖으로 늘어 지지되지 않습니다.
   - OBJECT_MATCH(사유 없음)이면 `supported`, `__bss` 만 남으면 `text and data supported, bss unverified`(반영 때 CBI 판정), 그 밖은 `not supported` 입니다.
   - 지지되지 않은 변형마다 `m5_sparc_probe.func_report`(함수마다 원본 주소에 놓는 L1)로 남은 함수별 차이(크기·바이트·참조 수)를 적어, 다음 탐침의 근거로 둡니다. 객체 전체 L1 은 텍스트를 놓지 못하면 함수 결과가 비기 때문입니다. `scratch/p913/side.py` 는 탐색용이며 근거로 쓰지 않습니다.
4. **기록** `09_validation/reconstruction/m5-sparc-tty-913-20261116.json` 을 두 번 돌려 바이트째 같아야 합니다.
5. **합성 시험** `test_m5_sparc_tty.py`:
   - 편집 글을 시험 안에서 따로 만든 글과 맞댑니다(팔 지우기 = 공통 파일, SPARC 쪽 보기의 `CCEQ`·두 줄).
   - 앵커 거부, 기호 관문, 판정 갈래, 고르기를 시험합니다.
6. **독립 검증** `scratch/p913/verify913.py`:
   - §911·§912 의 자체 판독기에 `__bss` 참조 수집을 더합니다(§901 `strict_bss` 꼴: 명령 비트 확인, 모든 `__bss` 참조를 모아 기준 하나, 모든 낱말을 그 기준으로 다시 셈, 쓰이지 않은 재배치 거부).
   - `__data` 기준은 이름 있는 자료 기호 여섯에서 따로 얻고, 원본 절 안에 드는지와 810 B 전체를 봅니다. 대조는 텍스트 차례가 다르므로 §911 꼴로 `__data` 기준을 주어 확인합니다(대조의 `__bss` 참조 여섯은 기준 0xf012f200 후보와 맞음 — 참조 추론일 뿐 `__bss` 내용의 증명은 아님).
   - 공통 파일 불변, 스테이지 글 스스로 구성, 참조 줄, run 무결성, 지문·이미지, 원본 경계(`save` 마흔)를 봅니다.
   - 컴파일된 객체마다 `__text`·`__data` 를 원본과 맞대고, `__bss` 참조가 기준 하나에 맞는지 보아 결론을 스스로 정한 뒤 기록과 맞댑니다.
   - 자체 시험을 돌립니다.

### 913.4 하지 않는 것
- 07·공통 덮어쓰기 변경, 새 덮어쓰기, 링크, x86·m68k 컴파일, 다른 남은 객체, 커밋. 지지되면 반영 꼴은 사용자에게 묻습니다.

### 913.5 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. `_ttread` 비교 차이를 '1704 행' 으로 적었습니다. STABS 가 그렇게 붙였을 뿐, 소스로는 1707 행 `lastcc < tp->t_rawq.c_cc` 입니다(1704 행은 `if (!timing) {`).
2. 1068·1121 행의 글이 서로 같아 글만으로는 앵커가 하나로 정해지지 않는다는 점을 적지 않았습니다.
3. 지지되지 않은 변형의 함수별 차이를 객체 L1 에서 얻는다고 적었습니다. 대조처럼 텍스트를 놓지 못하면 함수 결과가 0 건이므로, `func_report` 로 얻어야 합니다.
4. `&&` 두 항의 차례를 바꾼 진단 변형이 없었습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 913.1 수치(SHA·줄 수·절·기호 102·줄 497·stderr 0 B·`save` 40·+104 B·`CCEQ` 18 줄 20 곳) | `scratch/p913/_facts.out`(내 python) | ✅ 사실 |
| 대응하는 `CCEQ` 자리 20 곳 모두 원본 `ldub`, 반례 없음 | `scratch/p913/_ldsb_count.out`(차이 덩어리 안 객체 `ldsb` 22 = 20 + 2, 원본 `ldsb` 0; 합은 python) | ✅ 사실 |
| `cmp` 자체에는 부호가 없고, 부호 없음은 적재·가림에서 옴 | `_ttyinput_win.out` +0x100–+0x114 | ✅ 사실(표현 고침) |
| 갈래 구조 차이(+0x18c)는 `notspecial` 의 갈래로, 컴파일러 배치일 수 있음 | 소스 1282–1286 열람 | ⚖️ 남은 차이로 탐침 뒤에 봄 |
| `_ttread` 비교는 소스 1707 행 | `tty.c` 1704–1707 행 열람 | ✅ 내 오류 1 |
| `&&` 차례 변형 더할 것, `v` 만 바꾸는 꼴은 다른 가설 | 설계, 1180·1774 행 | ✅ `c04` 더함 |
| 매크로 팔은 두 지우개에서 동작, `plan 824` 팔 보존, 1068·1121 글 두 번 | `m5_sparc_vmkern.py:51–75` 열람, python(`L.count(L[1067]) == 2`) | ✅ 내 오류 2 |
| `__bss` 만 미검증일 때 함수가 `MATCH_UNVERIFIED` 일 수 있음 | `l1_sparc.py:316` | ✅ 사실 |
| 대조 L1 배치 `__data` 0xf010b5a0, `__text`·`__bss` 없음, 함수 0 건 | python `compare` 결과 | ✅ 내 오류 3 |
| 대조의 `__bss` 참조 여섯, 후보 0xf012f200 | 검증기에서 스스로 셈 | ⏭️ 검증기 출력으로 확인(계획 글에는 후보라고만 씀) |
| 함수별 진단은 `func_report` | `m5_sparc_probe.py:311` 열람 | ✅ 사실 |

### 913.6 결과(2026-11-16; 실기는 컴파일만, 07·공통 덮어쓰기 변경 없음)
내 오류(먼저):
1. 처음 쓴 도구는 §911 과 같은 실수로 대조 SHA 를 앞 12 자만 봤습니다. 시험 전에 전체 SHA 로 고쳤습니다.
2. 코딩 전 오류 넷은 913.5 에 적었습니다.

- **도구**: `10_tools/reconstruction/m5_sparc_tty.py`(274 줄)와 `test_m5_sparc_tty.py` 6/6. 앞 도구는 고치지 않았습니다.
- **스테이지·run**:
  - `m5p913-c01`…`c04-stage` 는 `m3p912-stage` 에서 `tty.c` 하나만 바뀝니다.
  - run `m5p913-sparc-c01`…`c04` 는 모두 상태 `00 0`, stderr 0 B 입니다.
  - 지문은 앞뒤가 같고 §912 post 와도 같습니다.
- **판정**: 기록 `09_validation/reconstruction/m5-sparc-tty-913-20261116.json`(비교기 두 번 바이트째 같음). 넷 모두 not supported 이고 고른 것은 없습니다. 기호 관문은 넷 모두 참입니다.

| 변형 | `__text`(원본 19,528) | 크기가 다른 함수 |
|---|---|---|
| 대조 | 19,632 | `_ttyinput` 476 · `_ttyblkin` 532 · `_ttcooked` 2,888 · `_ttread` 1,548 |
| `c01` | 19,512 | `_ttcooked` 2,796 하나 |
| `c02` | 19,520 | `_ttyinput` 476 · `_ttyblkin` 532 · `_ttcooked` 2,796 |
| `c03` | 19,512 | `_ttcooked` 2,796 하나(`_ttyinput`·`_ttyblkin` 은 2 바이트 다름) |
| `c04` | 19,504 | `_ttcooked` 2,784 · `_ttread` 1,532 |

- **`c01` 이 가장 가깝습니다**:
  - 함수를 원본 주소에 하나씩 놓는 보고(`func_report`)에서, `_ttyinput`·`_ttyblkin` 은 바이트 차이 0 입니다. 참조 차이는 객체 안 다른 함수의 자리가 밀린 데서 옵니다.
  - `_ttread` 는 크기가 같아졌습니다(바이트 22 다름).
  - 남은 크기 차이는 `_ttcooked` −16 B 하나입니다.
  - 곧 `CCEQ` 를 부호 없는 비교로 바꾸고 1068·1121 행을 `CCEQ(tp->t_startc, tp->t_stopc)` 로 쓴 꼴이 원본의 그 부분과 맞습니다. `c03`(비교 차례만 다름)·`c04`(`&&` 차례 바꿈)·`c02`(매크로만)는 더 멉니다.
- **남은 차이**(`c01` 기준, `scratch/p913/_c01_side.out`; 탐색 출력이며 다음 절 계획의 근거로만 씀):
  1. `_ttcooked`: 원본은 1192–1194 행의 `goto notspecial` 자리에 `notspecial:` 뒤 두 줄(1283–1285 행 `if (t_flags&(RAW|CBREAK)) goto cbreak; goto putit;`)과 같은 다섯 명령을 한 벌 더 둡니다(+0x18c). `notspecial:` 둘레의 갈래 꼴도 다릅니다. 이 둘이 −16 B 입니다.
  2. `_ttread`: 1707 행 비교가 원본은 `cmp c_cc,lastcc; ble` 꼴입니다(`tp->t_rawq.c_cc > lastcc` 표기로 보임). 레지스터 `%l0`/`%l1` 배정도 다릅니다.
  3. `_ttwrite`: 1963–1964 행 둘레에서 `clrb [%i0+0x4b]`(`t_rocount = 0`)와 `call ttyoutput` 의 차례가 다릅니다. 주소 기준 레지스터도 `%l7`+`or` 대 `%i2` 로 다릅니다. 대조에도 같은 22 바이트 차이가 있어, 이번 바꿈과는 상관없는 앞선 차이입니다.
- **독립 검증** `scratch/p913/verify913.py`(출력 `verify913.out`) 11/11:
  - 07·공통 파일 불변, 스테이지 글 스스로 구성(`plan 824` 줄 유지), 스테이지·명령·지문·run 무결성.
  - 원본 행(`save` 마흔 = 외부 기호 마흔).
  - 스스로 정한 판정(지지 없음, 변형별 크기)과 기록이 같습니다.
  - `c01` 의 `_ttyinput`·`_ttyblkin` 은 재배치 밖 낱말이 원본 주소의 낱말과 모두 같습니다(100/100, 112/112). 대조의 `_ttyinput` 은 그렇지 않습니다.
- **한계**: x86·m68k 는 컴파일하지 않았습니다(m68k 는 같은 공통 글을 쓰므로, 반영 때는 SPARC 덮어쓰기만 생각함). `__bss` 는 판정하지 않았습니다. 집계는 바뀌지 않습니다.
- **다음**: §914 에서 `c01` 위에 남은 세 차이(`_ttcooked` 의 `notspecial` 꼴, `_ttread` 1707 행, `_ttwrite`)의 소스 가설을 탐침합니다.

## 914. M5-SPARC-97 — `tty` 남은 세 차이(`ttcooked` 의 `notspecial`, `ttread` 의 남은 시간 변수, `ttwrite` 의 `ttyoutput` 고리; SPARC 탐침, §913 `c01` 위; 코딩 전 계획, 2026-11-16; 07·공통 변경 없음, 실기는 컴파일만)

### 914.1 사실(python; `scratch/p914/_cooked_a.out`·`_cooked_b.out`·`_read.out`·`_read2.out`·`_write.out`·`_lines.out`·`_ttread_arm.out`; 원시 목록 `scratch/p914/win.py`)
- 기준은 §913 `c01` 객체(`m5p913-sparc-c01`)이고, 줄 번호는 공통 파일 `07_kernel/v183.34/common/src/bsd/kern/tty.c` 의 것입니다. `c01` 의 크기 차이는 `_ttcooked` −16 B 하나입니다.
- **`_ttcooked`**:
  - 원본 +0x184 는 `ttyspec` 결과가 참이면 `bne +0x1a0` 으로 특수 처리로 가고, 거짓이면 +0x18c 의 다섯 명령(`btst 0x22,%l3; bne cbreak; ld; b putit; ld`)으로 떨어집니다.
  - 그 다섯 명령은 1283–1285 행(`if (t_flags&(RAW|CBREAK)) goto cbreak; goto putit;`)과 같은 꼴입니다. 앞의 두 갈래(`TTY_QUOTE`·`TS_EXTPROC`, +0x14c·+0x160)도 지연 슬롯에서 `btst` 를 한 뒤 +0x190 으로 갑니다.
  - 우리 객체는 세 갈래 모두 1282 행 `notspecial:` 로 갑니다.
  - 원본의 LCASE 덩어리(1280–1285 행 자리, +0x4d4 둘레)에서는 `btst 0x22,%l3` 이 `tp->t_state &= …` 앞으로 당겨져 있고, `st` 가 `bne cbreak` 의 지연 슬롯에 있습니다.
  - 원본 `_ttcooked` 의 갈래 150 개 가운데 +0x4d8–+0x4f4 로 곧장 가는 것은 없습니다(`scratch/p914/_branches.out`). 덩어리 안의 +0x4cc→+0x4d4(`maptab` 갈래)는 그 바로 앞을 가리킵니다.
  - 바이트만으로 원본에 레이블이 없었다고 정할 수는 없습니다.
  - 가설: 원본 소스는 1194 행 `goto notspecial;` 자리에 그 두 줄을 직접 두고, `notspecial:` 레이블이 없습니다.
- **`_ttread`**(+0x1f0–+0x370, 1689–1735 행):
  - 원본은 `time`(`np->t_time`, ×100000)을 `%l0` 에 두고, 남은 시간을 다른 레지스터 `%l1` 에 둡니다. 셈 결과는 `sub %l0,%o0,%l1`, 타이머를 다시 시작하는 두 갈래는 `mov %l0,%l1`(지연 슬롯) 입니다.
  - 그 뒤 `cmp %l1,0`(1731 행)·`%l1*hz`(1733 행)·`timeout(…, %l1)`(1735 행)이 `%l1` 을 씁니다.
  - 우리 객체는 `time` 하나(`%l1`)를 `time -= …` 로 고칩니다.
  - 1707 행은 원본이 `cmp c_cc,lastcc; ble`, 우리가 `cmp lastcc,c_cc; bge` 입니다.
  - 가설: 원본은 `time` 을 고치지 않고 남은 시간 변수(여기서는 이름 `slp`)에 `time` 또는 `time - (경과)` 를 넣으며, 1707 행은 `tp->t_rawq.c_cc > lastcc` 입니다.
  - 이름은 바이트에 드러나지 않습니다(STABS 는 판정하지 않음).
- **`_ttwrite`**(크기 같음, 바이트 22 다름, 대조에도 같음):
  - 1960–1962 행 `c = *cp++; tp->t_rocount = 0; if (ttyoutput(c, tp) >= 0) {` 둘레의 명령 차례가 다릅니다. 원본은 `ldsb; inc; clrb; call; mov %i0,%o1`, 우리는 `ldsb; mov; inc; call; clrb` 입니다.
  - 재배치 밖 낱말 차이는 대조와 `c01` 모두 같은 세 자리(+0x2f0·+0x2f4·+0x2fc, 명령 차례)입니다. 그 밖은 재배치 낱말의 레지스터 차이입니다. `_lbolt` 의 위쪽 반을 원본은 `%l7`, 우리는 `%i2` 에 둡니다. 우리 +0x314 의 `mov %i2,%o0` 은 하위 10 비트가 0 인 `_lbolt` LO10 재배치 낱말입니다. `_lbolt`·`_tk_nout` 의 기준 레지스터가 서로 바뀌어 있습니다.
  - 1962 행은 계획 245 에서 NeXTMach mk-108.1 `bsd/tty.c` 의 `while ((c = ttyoutput(c, tp)) >= 0) {` 를 바꾼 줄입니다(`06_reconstruction/evidence/x86-tty.diff:1679`; 바꾼 까닭은 기록에 없음).
  - 가설(약함): SPARC 원본은 NeXTMach 꼴입니다.

### 914.2 변형(실행 전 고정; SPARC 만, 모두 `#if\tsparc` 팔, 표지 `plan 914 (SPARC)`; §913 `c01` 의 팔 셋을 같은 표지로 포함)
- 조각:
  - `C`: §913 `c01`(975·1068·1121 행).
  - `N`: 1194 행 `\t\tgoto notspecial;` 를 팔 `\t{` / `\t\tif (t_flags&(RAW|CBREAK))` / `\t\t\tgoto cbreak;` / `\t\tgoto putit;` / `\t}` 로 둡니다(`#else` 에 07 줄). 1282 행 `notspecial:` 는 빈 팔 + `#else` 07 줄입니다.
  - `R`: 1689–1735 행(47 줄)을 한 팔로 둡니다. SPARC 글은 `scratch/p914/_ttread_arm.out` 의 51 줄입니다.
    - `int slp;`(1690 행 뒤)를 둡니다.
    - 타이머를 다시 시작하는 세 자리에 `slp = time;` 을 둡니다. 1707–1709 행은 `} else if (tp->t_rawq.c_cc > lastcc) {` / `getthetime(&start);` / `slp = time;` / `} else {` 입니다.
    - 1713–1714·1727–1728 행은 `slp = time - ((now.tv_sec - start.tv_sec) * 1000000 +` / `(now.tv_usec - start.tv_usec));` 입니다.
    - 1731·1733·1735 행은 `slp` 를 씁니다.
  - `R2`: `R` 에서 1707 행만 `} else if (lastcc < tp->t_rawq.c_cc) {` 로 둡니다(진단: 비교 차례).
  - `W`: 1962 행을 NeXTMach 줄 `\t\t\t\twhile ((c = ttyoutput(c, tp)) >= 0) {` 로 둡니다(NeXTMach mk-108.1 `bsd/tty.c` 의 그 줄; 반영되면 출처 기록).
- 변형:
  - `e01` = C+N+R+W.
  - `e02` = C+N.
  - `e03` = C+R.
  - `e04` = C+W.
  - `e05` = C+N+R2+W.
  - `e06` = `e01` 에서 `int slp;` 를 `register int slp;` 로(같은 자리).
  - `e07` = `e01` 에서 W 를 `\t\t\t\tif ((c = ttyoutput(c, tp)) >= 0) {\t/* plan 245 */` 로 둡니다(대입만 NeXTMach 꼴, 고리 꼴은 07; W 의 두 몫을 가름).
- 고르는 차례는 `e01`·`e06`·`e07`·`e05` 입니다(`e02`–`e04` 는 조각별 몫을 가르는 진단이며 고르지 않음). 둘 다 지지되면 사용자에게 묻습니다.

### 914.3 방법(새 도구 `10_tools/reconstruction/m5_sparc_tty2.py`; §913 `m5_sparc_tty.py` 의 판정·기호 관문·상수를 고치지 않고 들여 씀)
1. **편집** `edit(common_text, vid)`(`choose`·`sparc_view`·경로·표지는 새 모듈에서 따로 둠; 들여 쓰는 것은 `judge`·`symbol_gate`·판정 상수뿐이고, 기록에 `m5_sparc_tty.py` 의 SHA 도 둠): 표지 `plan 914 (SPARC)` 로 C·N·R·R2·W 의 팔을 스스로 만듭니다.
   - 앵커는 줄 번호와 글로 단정합니다(1068·1121 은 둘레 줄로 가름).
   - `strip_arms` 결과가 공통 파일이어야 하고, `plan 824` 팔은 그대로입니다.
   - 줄 지도를 돌려줍니다.
2. **스테이지** 일곱 `08_build/runs/tools/m5p914-<vid>-stage`(`m3p912-stage` 사본에서 `tty.c` 만), **run** 일곱 `m5p914-sparc-<vid>`(`m3p815-cc.cmd:497` 에서 `-o` 만)를 둡니다. 스크립트는 §913 꼴입니다(지문 기준 `08_build/artifacts/m5p913/tools-post.txt`).
3. **판정**: §913 과 같습니다(관문: run·stderr 0 B·기호 102 / 텍스트·데이터 지지: L1 사유 없음 또는 `__bss` 만, 배치, 절 19,528·810·4, 함수 마흔 이름·차례·크기, 텍스트 자리, 바이트·참조 차이 0).
   - stderr 가 0 B 가 아니면 그 변형은 `invalid` 이고, stderr 를 기록합니다. 컴파일 줄(`m3p815-cc.cmd:497`)에는 `-W` 옵션이 없어 쓰이지 않은 레이블·초기화 경고는 예상하지 않지만, 시험하지 않은 것이므로 관문은 둡니다.
   - 지지되지 않은 변형은 `func_report` 로 남은 함수 차이를 적습니다.
4. **기록** `09_validation/reconstruction/m5-sparc-tty-914-20261116.json` 을 두 번 돌려 바이트째 같아야 합니다.
5. **합성 시험** `test_m5_sparc_tty2.py`:
   - 편집 글을 시험 안에서 따로 만든 글과 맞댑니다(팔 지우기 = 공통 파일, SPARC 쪽 보기의 조각별 글, `R` 의 51 줄 = `_ttread_arm.out` 의 둘째 줄부터 52 째 줄까지 — 첫 줄 `47 51` 은 머리 정보).
   - 앵커 거부와 고르기를 시험합니다.
6. **독립 검증** `scratch/p914/verify914.py`(§913 검증기 꼴):
   - 지지된 변형이 있으면 §911·§912 꼴의 풀이에 §901 `strict_bss` 를 더해, `__text`·`__data` 전체와 `__bss` 참조를 원본과 맞댑니다.
   - 지지된 것이 없으면 변형별 크기와 조각별 함수 낱말을 스스로 맞대어 결론을 정합니다. 지지되지 않은 변형마다 크기 차이 또는 재배치 밖 낱말 차이를 구체적으로 하나 이상 보여야 합니다(크기가 같다는 것만으로 지지라 하지 않음).
   - 어느 쪽이든 결론을 기록과 맞댑니다.

### 914.4 하지 않는 것
- 07·공통 덮어쓰기 변경, 새 덮어쓰기, 링크, x86·m68k 컴파일, 다른 남은 객체, 커밋. 지지되면 반영 꼴은 사용자에게 묻습니다(NeXTMach 줄을 쓰는 `W` 가 들어가면 출처·고지를 그때 정함).

### 914.5 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. `ttwrite` 에서 우리 객체가 `%i2` 에 '전체 주소' 를 둔다고 적었습니다. `%i2` 는 `_lbolt` 의 위쪽 반이고, 바뀐 것은 기준 레지스터뿐입니다.
2. 'LCASE 덩어리는 갈래 목표가 아님' 을 너무 넓게 적었습니다. 덩어리 안의 +0x4cc→+0x4d4 갈래가 있습니다. 또 바이트만으로 레이블이 없었다고 정할 수 없습니다.
3. `R` 글을 만들며 둔 단정의 `slp` 줄 수를 손으로 10 으로 적었습니다(python 으로 9). 글은 의도대로였습니다.
4. `register int slp` 와 W 의 대입만 바꾼 진단 변형이 없었습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| `ttcooked` 의 덩어리 복사 읽기가 맞고, +0x4d8–+0x4f4 로 곧장 오는 갈래 없음, +0x4cc→+0x4d4 있음 | `scratch/p914/_branches.out`(원본 `Bicc` 150 개의 목표를 python 으로 셈) | ✅ 내 오류 2 |
| `ttread` 의 `%l0`/`%l1` 읽기·1707 행 비교·1731/1733/1735 의 `%l1` | `_read.out`·`_read2.out` 열람 | ✅ 사실 |
| `R` 은 07 과 뜻이 같음(`time` 은 고리마다 다시 정해짐) | 1689–1735 행 열람 | ✅ 사실 |
| 컴파일 줄에 `-W` 옵션 없음 | `m3p815-cc.cmd:497` 를 낱말로 나눠 `-W`·`-O`·`-f` 를 봄(`-fwritable-strings`·`-O2`·`-fno-omit-frame-pointer` 만) | ✅ 사실(관문은 그대로 둠) |
| `%i2` 는 위쪽 반, +0x314 는 `_lbolt` LO10 | python: `c01` 객체 재배치 +0x314·+0x410 = 종류 3 `_lbolt` | ✅ 내 오류 1 |
| `ttwrite` 차이가 대조와 `c01` 에서 같은 자리 | `_branches.out`(재배치 밖 낱말 +0x2f0·+0x2f4·+0x2fc, 둘이 같음) | ✅ 사실 |
| NeXTMach 줄과 x86 차이 1679 행 | NeXTMach `bsd/tty.c` 열람(`while ((c = ttyoutput(c, tp)) >= 0) {`), `x86-tty.diff:1679` grep | ✅ 사실 |
| `register int slp`·대입만 바꾼 W 진단 더할 것 | 설계 | ✅ `e06`·`e07` 더함 |
| 팔 없는 `#else` 지원, `plan 824` 와 겹치지 않음 | `m5_sparc_vmkern.py:51–75` 열람(§913 에서 봄), 1689–1735 행에 지시문 없음 | ✅ 사실 |
| `choose`·`sparc_view` 는 새 모듈에서, 지지 안 된 변형은 구체적 차이로 | `m5_sparc_tty.py` 의 전역 사용 열람 | ✅ 반영 |

### 914.6 결과(2026-11-16; 실기는 컴파일만, 07·공통 덮어쓰기 변경 없음)
내 오류(먼저):
1. 독립 검증기의 자체 시험 둘을 잘못 세웠습니다(처음 실행에서 11/12).
   - `__bss` LO10 낱말 하나를 바꾸면 `strict_bss` 는 기준을 정하지 못해(후보 둘) 틀린 낱말 목록이 빕니다. 그런데 '틀린 낱말이 있음' 을 기대했습니다. '기준 없음 또는 틀린 낱말 있음' 으로 고쳤습니다.
   - '외부 대상 이름 바꿈' 에 이 객체 안에서 정의된 `_ttyoutput` 을 골랐습니다. 그 호출은 절 기준 재배치라 이름이 쓰이지 않습니다. 미정의 외부 기호 `_untimeout` 을 `_timeout` 으로 바꾸는 시험으로 고쳤습니다(재배치 1 개씩 있음).
2. 코딩 전 오류 넷은 914.5 에 적었습니다.

- **도구**: `10_tools/reconstruction/m5_sparc_tty2.py` 와 `test_m5_sparc_tty2.py` 4/4. `m5_sparc_tty.py` 는 고치지 않았습니다.
- **스테이지·run**:
  - `m5p914-e01`…`e07-stage` 는 `m3p912-stage` 에서 `tty.c` 하나만 바뀝니다.
  - run 일곱은 모두 상태 `00 0`, stderr 0 B 입니다.
  - 지문은 앞뒤가 같고 §913 post 와도 같습니다.
- **판정**: 기록 `09_validation/reconstruction/m5-sparc-tty-914-20261116.json`(비교기 두 번 바이트째 같음).

| 변형 | 조각 | `__text` | 판정 | 남은 차이 |
|---|---|---|---|---|
| `e01` | C+N+R+W | 19,528 | **텍스트·데이터 지지, `__bss` 미검증** | 없음(L1 사유 `__DATA,__bss: unverified` 하나) |
| `e06` | C+N+R(`register int slp`)+W | 19,528 | **텍스트·데이터 지지, `__bss` 미검증** | 없음(객체가 `e01` 과 파일째 같음) |
| `e05` | C+N+R2+W | 19,528 | not supported | `_ttread` 4 B(1707 행 비교 차례) |
| `e07` | C+N+R+W2 | 19,528 | not supported | `_ttwrite` 22 B(대입만으로는 안 됨) |
| `e02` | C+N | 19,528 | not supported | `_ttread`·`_ttwrite` 22 B 씩 |
| `e03` | C+R | 19,512 | not supported | `_ttcooked` −16 B |
| `e04` | C+W | 19,512 | not supported | `_ttcooked` −16 B |

- **조각별 몫**:
  - N 은 `_ttcooked` 를, R 은 `_ttread` 를 맞춥니다. R 에서는 1707 행이 `c_cc > lastcc` 여야 합니다.
  - W 는 `_ttwrite` 를 맞춥니다. 이것은 NeXTMach 의 `while ((c = ttyoutput(c, tp)) >= 0)` 이고, 대입만 바꾼 `if` 꼴로는 맞지 않습니다.
  - `e01` 의 배치는 `__text` 0xf0016578, `__data` 0xf010b5a0, `__bss` 0xf012f200 입니다. 함수 마흔은 `MATCH`·`MATCH_UNVERIFIED`(`__bss` 참조) 뿐입니다.
- **고르기**: 차례상 `e01`·`e06` 둘이 지지되고, 객체는 바이트째 같습니다. 어느 표기(`int slp` / `register int slp`)를 쓸지는 사용자에게 묻습니다.
- **독립 검증** `scratch/p914/verify914.py`(출력 `verify914.out`) 12/12:
  - 07·공통 불변, 스테이지 글 스스로 구성(조각별), 스테이지·명령·지문·run 무결성, 원본 행.
  - §901 의 풀이로 `e01` 의 `__text` 전체(0xf0016578)와 `__data` 전체(원본 HI22/LO10 에서 기준 하나 0xf010b5a0)를 원본과 맞댐.
  - `__bss` 참조 여섯이 기준 하나 0xf012f200 에 맞고, 그 범위가 원본 영 채움 절 안에 있음.
  - 기호 102 개가 대조와 같고, 텍스트 자리는 `save` 자리입니다.
  - `e02`·`e05`·`e07` 은 함수 낱말 차이로, `e03`·`e04` 는 크기로 스스로 거부합니다.
  - `e06` 과 `e01` 의 객체가 같습니다. 자체 시험 9 개. 기록 = 스스로 정한 결론.
- **한계**:
  - `__bss` 내용은 판정하지 않았습니다. 반영 때 §825 꼴의 CODE+BSS_INFERRED 판정이 필요하고, 그러면 집계는 CBI 27 → 28, 남은 3 → 2 가 됩니다.
  - x86·m68k 는 컴파일하지 않았습니다. m68k 는 같은 공통 글을 쓰므로, 반영은 SPARC 덮어쓰기(공통 파일을 가림)만 생각합니다.
  - 바이트가 맞아도 원본의 이름(`slp`)·레이블 유무·`register` 표기는 정해지지 않습니다.
  - W 줄은 NeXTMach mk-108.1 `bsd/tty.c` 의 글이므로, 반영 때 출처를 적습니다(D013).

### 914.7 사용자 결정(2026-11-16)
- D230: "SPARC 덮어쓰기 (Recommended)", "int slp; (Recommended)". `07_kernel/v183.34/sparc/src/bsd/kern/tty.c` 에 `e01` 팔을 두어 공통 파일을 가립니다. 07 본 파일·공통은 바꾸지 않습니다. 반영과 CODE+BSS_INFERRED 판정은 §915 에서 합니다.

## 915. M5-SPARC-98 — D230 반영: `tty.c` SPARC 덮어쓰기(§914 `e01`, 공통 파일을 가림), 한 번 컴파일, `__bss` 는 §825 방법(코딩 전 계획, 2026-11-16; 실기는 컴파일만, 07 본 트리 불변)

### 915.1 사실(python; `scratch/p915/_facts.out`, `_bss_explore.out`)
- **공통 파일** `07_kernel/v183.34/common/src/bsd/kern/tty.c`: 2,762 줄, SHA `e4c9199d…`, PROVENANCE 1290 행 `nextmach+derived`(NeXTMach `f6bdb9c3…`, 07 본 SHA `9edf3751…` 경유, D013·D024·D187).
  - `m3p912-stage` 에서 이 파일의 출처는 공통 파일이고, 바뀐 횟수는 1 입니다. SPARC 덮어쓰기는 없습니다(`SPARC_C` 에 없음).
- **§914 `e01` 탐침 파일** `08_build/runs/tools/m5p914-e01-stage/src/bsd/kern/tty.c`: 2,843 줄, SHA `d59e6a3a…`, 표지 `plan 914 (SPARC)` 21 줄. 다른 'plan 91x' 글은 없습니다.
- **덮어쓰기 꼴**(시제품 `scratch/p915/_ovl.c`):
  - 탐침 파일에서 `plan 914 (SPARC)` 만 `plan 915 (SPARC)` 로 바꾼 것입니다. 2,843 줄, SHA `cad2c9e1…`.
  - 표지 21 줄의 자리는 975·977·979·1072·1074·1076·1129·1131·1133·1206·1212·1214·1302·1303·1305·1712·1764·1812·2039·2041·2043 행입니다.
  - 공통 파일과의 차이 +81/−0, 07 본 파일과의 차이 +89/−0 입니다.
- **W 줄**은 NeXTMach mk-108.1 `bsd/tty.c:1630` `\t\t\t\twhile ((c = ttyoutput(c, tp)) >= 0) {` 와 같은 글입니다. 나머지 팔 줄은 SPARC 원본 바이트에서 쓴 글입니다(D024).
- **앞선 예** §908(`kern_exit`, 공통을 가리는 SPARC 덮어쓰기, 바뀐 횟수 2, `nextmach+derived`)·§901(`vfs`, CBI).
- **`__bss` 탐색**(`e01` 객체에 `zerofill_sparc.analyse`; 근거 아님, 예측):
  - 참조 6(HI22 지역 2·LO10 지역 4), 풀이 하나, 후보 [0xf012f200, 0xf012f204) 입니다.
  - 일곱 항목과 `no_candidate_overlap` 이 모두 참이고, 음성 시험은 잡힙니다.
  - 앞선 후보 27 개(§901 의 26 + `vfs`)와 겹치지 않습니다. 이웃은 `kern_proc` [..,0xf012f200)·`tty_pty` [0xf012f204,..) 입니다.
  - 결론은 `reference-inferred` → CODE+BSS_INFERRED 입니다.
- **집계**(§912 뒤): OBJECT_MATCH 189 + CBI 27 + L1R 2, 남은 3 입니다. 열쇠 `V815__L2_345__tty.o` 는 NOT_MATCH 이고 CBI 집합에 없습니다.
- **기준 스테이지** `m3p912-stage`. 지금 `SPARC_C` 32, 허용 계획 40, 관문 53 입니다.
- **앞 검증기의 내 오류**: `scratch/p912/verify912.py:554` 는 MODIFICATIONS 백업 뒤 줄이 꼭 1 개이기를 요구합니다(시간에 따라 바뀌는 검사). 이 절이 행을 더하면 그 항목이 실패합니다.

### 915.2 방법(§908 꼴의 표지 번호 되돌림 + §901 꼴의 `__bss` 판정)
1. **07 기록**(D230 범위; PROVENANCE·MODIFICATIONS·README 는 고치기 전에 `scratch/p915/*.before915` 로 보존, DECISIONS 는 `scratch/p914/DECISIONS.md.before914`):
   - 새 파일 `07_kernel/v183.34/sparc/src/bsd/kern/tty.c` = `tt_build(공통 글, 915)`. 차이 `06_reconstruction/evidence/sparc-tty.diff`(공통 대비 +81/−0)를 둡니다.
   - PROVENANCE 끝 한 행:
     - 종류는 공통 행과 같은 `nextmach+derived` 입니다.
     - 근거 칸은 NeXTMach URL·커밋, 공통·07 본 SHA, D013·D024·D187·D230 입니다.
     - 원 경로 칸은 `mk-108.1/bsd/tty.c (ttyopen :691, ttyclose :734; ttwrite :1630)` 입니다.
     - 고지 칸은 공통 행 글 + '; the SPARC arm lines are written from the SPARC original bytes (D024), except the ttwrite line, which is mk-108.1/bsd/tty.c:1630' 입니다.
     - `changes` 칸에 계획 915 (D230)·차이·덮어쓰기 SHA, `evidence` 칸에 §913·§914·반영 기록을 둡니다.
   - MODIFICATIONS 끝 한 행과 `v183.34/README.md` 46 행 끝 한 문장(줄 수 60 그대로)을 둡니다.
2. **`stage_sparc.py`**:
   - `SPARC_C['src/bsd/kern/tty.c'] = 915`, 허용 계획에 915, 머리 설명 Plan 915 문단을 둡니다.
   - 상수 `STAGE_912`, `TT`, `TT_PROBE`, `TT_COMMON`, `TT_COMMON_SHA`, `TT_POS`(21)를 둡니다.
   - `tt_marks(n)`(21 줄 글)과 `tt_build(common_text, n)`(공통 글에서 스스로 만듦; `m5_sparc_tty2.py` 를 들이지 않음)를 둡니다.
   - `tt_restore`, `tt_number_back`(표지 자리·수·글 정확히, `plan 914` 가 있으면 `None`, 그 뒤 915 → 914)을 둡니다.
   - `precheck_915`(세 항목: `m3p912-stage` 와 경로 같고 다른 파일 하나; 다시 만든 글·복원·표지; 되돌림 = §914 `e01` 탐침 파일; 출처 SPARC 덮어쓰기)를 둡니다.
   - 선택 사슬 둘 앞에 `PLAN >= 915`, 관문 사슬에 `(912, STAGE_912) if PLAN >= 915`(관문 54)를 둡니다.
   - 시험 `test_tty_restore`·`test_precheck_915`(§912 꼴; 앞 계획 40 개 `skip`, `SPARC_C` ≤915 = 33)를 둡니다.
3. **스테이지** `m3p915-stage`(이 파일 바뀐 횟수 2: 공통, 그 위 SPARC)와 **관문** 54 를 만듭니다.
4. **명령** `m5_sparc_tty2.py adopt-cmd` → `08_build/runs/tools/m3p915-cc.cmd`(`-o stage/V915__L2_345__tty.o`)를 만듭니다. **run** `m3p915-cc` 는 `scratch/p915/run915.sh`(§912 꼴; 지문 기준 `m5p914/tools-post.txt`)로 돌립니다.
5. **비교** `m5_sparc_tty2.py adopt-compare`(§901·§912 꼴):
   - run 관문 아홉, stderr 0 B = §914 `e01` run = 대조.
   - `e01` 객체와 `canon`·`obj_sig` 같음(파일 같음은 기록만).
   - L1 은 NOT_MATCH 이고, 사유가 `__DATA,__bss: unverified` 하나이며 DIFF 함수가 없어야 합니다.
   - 배치는 `__text` 0xf0016578 · `__data` 0xf010b5a0 · `__bss` 0xf012f200, 텍스트 자리는 원본 `save` 자리입니다.
   - 스테이지(계획 915·사전 검사 셋·출처·바뀐 횟수 2), 덮어쓰기 SHA, 관문 54, `provenance_ok915`, MODIFICATIONS 1 행을 봅니다.
   - `__bss` 는 `zerofill_sparc.analyse` 에 앞선 후보 27 개(`bss_candidates915` = §901 의 26 + `vfs` 기록 후보; 27·중복 없음·열쇠 = CBI 집합 단정)와의 겹침을 더해 `VN.bss_classify` 로 판정합니다.
     - 기대는 후보 [0xf012f200, 0xf012f204), `reference-inferred`, 음성 시험 잡힘, 겹침 없음, CODE+BSS_INFERRED 입니다.
   - 집계(L1 은 NOT_MATCH 그대로이고 `object_match.changed` 는 `{}`, §901 꼴):
     - `changes_915 = VT.changes_912(…) + [§912 기록의 changed 통째]` 입니다(그 사전이 `{V815__L2_313__if_vtrip.o: ['NOT_MATCH', 'OBJECT_MATCH']}` 임을 단정; 바뀜 사전 23).
     - CBI 는 `cbi_915 = VF.cbi_901(…)`(27)에 `tty` 를 더합니다(분류가 CODE+BSS_INFERRED 이고 L1 이 NOT_MATCH 일 때만).
     - 앞 189/27/2/3, 뒤 189/28/2/2 입니다.
   - 기록 `m5-sparc-tty-adopt-20261116.json` 을 두 번 만들어 바이트째 같아야 합니다.
6. **합성 시험** `test_m5_sparc_tty2.py` 에 `changes_915`·`cbi_915`·`bss_candidates915`·`provenance_ok915` 를 더합니다. `provenance_ok915` 는 결정·차이 글과 `evidence` 칸의 경로까지 정확히 봅니다(`provenance_ok908` 만으로는 모든 칸을 보지 않음). `stage_sparc` 시험에는 표지 망가뜨림과 팔 본문만 바꾼 경우를 함께 둡니다.
7. **회귀** 68 개(65 + §912 반영 + §913 + §914)를 돌립니다.
   - 정규화는 앞 꼴(`tools`·`plan903/905/907.tools`)입니다. §914 기록은 `m5_sparc_tty2.py` 가 바뀌므로 `tools` 만 다를 것입니다.
   - 앞 검증기 예상:
     - 통과: 893·899·901·904·906·908·910.
     - 903 11/12, 905 10/11, 907 10/11, 909 10/11, 911 12/14 는 그대로입니다.
     - 912 17/18: MODIFICATIONS 항목, 내 시간 의존 검사.
     - 913 10/11: '덮어쓰기 없음' 항목(기록 항목은 바뀌지 않는 `m5_sparc_tty.py` 만 맞댐).
     - 914 10/12: '덮어쓰기 없음' 항목과, 기록의 `m5_sparc_tty2.py` SHA 를 지금 도구와 맞대는 기록 항목(도구가 바뀜).
     - `verify811`: 검사 77, BAD 26 입니다. 새 파일은 NeXTMach·CMU 고지를 지녀 `kern_exit`·`vfs`·`ipc_kmsg` 처럼 '프로젝트 글만' 항목이 BAD 입니다(낡은 전제).
8. **독립 검증** `scratch/p915/verify915.py`(§908·§912 검증기 꼴 + §914 의 §901 풀이와 `strict_bss`):
   - 덮어쓰기 스스로 구성, 팔 지우기 = 공통, 되돌림 = 탐침, 차이 재생성.
   - 스테이지(바뀐 횟수 2)·관문 54, run 아홉, 지문, `e01` 과 서명 같음.
   - `__text`·`__data` 전체와 `__bss` 참조 기준 하나를 원본과 맞대고, 영 채움 절 안에 드는지, 앞선 후보 27 개와 겹치지 않는지를 스스로 봅니다(후보는 기록에서 읽되 수와 범위는 스스로 셈).
   - 최신 객체 목록 221/34, 변경 기록 33 개·CBI 28 로 집계를 스스로 셉니다.
   - 기록 넷을 시간 무관 꼴로 보고, 앞 검증기를 돌리고, 결과 기록과 맞댑니다. 자체 시험을 둡니다.

### 915.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, 링크, x86·m68k 컴파일, 다른 남은 객체, 커밋. verify912 의 시간 의존 검사는 고치지 않고(앞 기록 불변) 결과에 적습니다.

### 915.4 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. verify914 의 반영 뒤 예상을 11/12 로 적었습니다. 제 검증기는 기록의 `m5_sparc_tty2.py` SHA 를 지금 도구와 맞대므로(`scratch/p914/verify914.py:474`), 반영으로 도구가 바뀌면 그 항목도 실패해 10/12 입니다. §912 에서 verify911 에 대해 같은 실수를 했습니다.
2. `provenance_ok915` 가 결정·차이 글과 `evidence` 칸까지 봐야 한다는 점을 적지 않았습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 915.1 사실(SHA·줄 수 2754/2762/2843/2843·표지 21·차이 +81/−0, +89/−0·PROVENANCE 605/1290·스테이지 출처·바뀐 횟수) | `scratch/p915/_facts.out`(내 python) | ✅ 사실 |
| 공통을 가리는 데 새 장치가 필요 없고 바뀐 횟수는 2 | `common_18334.py:50`(`tty.c` 가 계획 824 부터 공통), `stage_sparc.py` `overlay_kind`(1659–1676 행) 열람, `m3p908-stage` 의 `kern_exit` 바뀐 횟수 2(python) | ✅ 사실 |
| 고칠 자리와 수(앞 계획 40, `SPARC_C` 33, 관문 54) | 구현 때 줄을 다시 찾음; 수는 §912 결과(32·40·53)에 하나씩 더한 것 | ✅ 사실(줄 번호는 편집 때 확인) |
| CBI 후보 27 = §901 의 26 + `vfs`, 정수 튜플 꼴, 그 뒤 CBI 없음 | `scratch/p915/_bss_explore.out`(내 python: 27, 열쇠 = `cbi_901` 집합) | ✅ 사실 |
| `__bss` 탐색 결과·집계 189/27/2/3 → 189/28/2/2, 바뀜 사전 23 | `_bss_explore.out`; 집계는 구현 뒤 도구가 셈 | ✅ 탐색 사실 / ⏭️ 집계는 결과로 |
| W 인용 `mk-108.1/bsd/tty.c:1630` | `_facts.out`(python: 그 글이 1630 행에만 있음) | ✅ 사실 |
| verify914 10/12 | `verify914.py:91`·`:474` grep | ✅ 내 오류 1 |
| verify913 10/11 | `verify913.py:228`(`m5_sparc_tty.py` 만 맞댐) | ✅ 사실 |
| verify912 17/18, README 46 행에 붙이면 60 줄·앞 조건 유지 | `verify912.py:554` 열람(§915.1 에 적음), §912 에서 같은 꼴 확인 | ✅ 사실 |
| verify811 은 지금 76/BAD 25, 반영 뒤 77/26 | `scratch/p912/verify811_after.out` 끝 `SOME BAD 76`; 덮어쓰기마다 검사 하나(`verify811.py:55`) | ✅ 사실 |
| 회귀 68, 정규화는 앞 꼴 그대로 | `scratch/p912/regress.py` 열람(§912) | ✅ 사실 |
| `provenance_ok915` 는 모든 칸을 정확히, 시험은 팔 본문 망가뜨림도 | 설계 | ✅ 내 오류 2, 반영 |

### 915.5 결과(2026-11-16; 실기는 컴파일만, 07 본 트리 불변)
내 오류(먼저):
1. §912 의 `scratch/p912/verify912.py:554` 는 MODIFICATIONS 백업 뒤 줄이 꼭 하나이기를 요구하는, 시간에 따라 바뀌는 검사였습니다. 이 절에서 행을 더해 예상대로 verify912 가 17/18 이 되었습니다. 앞 기록을 지키려고 그 검증기는 고치지 않았습니다.
2. 코딩 전 오류 둘은 915.4 에 적었습니다.

- **07 기록**:
  - 새 파일 `07_kernel/v183.34/sparc/src/bsd/kern/tty.c`(2,843 줄, SHA `cad2c9e1…`, 표지 21 줄)는 공통 파일을 가립니다. 고지는 그대로입니다.
  - 차이 `06_reconstruction/evidence/sparc-tty.diff`(공통 대비 +81/−0).
  - PROVENANCE 1,330 줄(`nextmach+derived`, D013·D024·D187·D230, `ttwrite :1630`), MODIFICATIONS 865 줄, `v183.34/README.md` 46 행(60 줄 그대로).
  - 07 본 트리는 변경 0 입니다.
- **도구**:
  - `stage_sparc.py --plan 915`: `SPARC_C` 33, 허용 계획 41, 관문 54. `tt_marks`·`tt_read_arm`·`tt_build`·`tt_restore`·`tt_number_back`·`precheck_915` 를 더했습니다. 시험 58/58.
  - `m5_sparc_tty2.py` `adopt-cmd`·`adopt-compare`(`changes_915`·`cbi_915`·`bss_candidates915`·`provenance_ok915`). 시험 7/7.
  - `m5_sparc_tty.py` 는 고치지 않았습니다.
- **스테이지·관문**: `m3p915-stage`(891 파일, 사전 검사 3/3, 이 파일 바뀐 횟수 2), 관문 54 개 모두 참(`sparc912` 포함).
- **run** `m3p915-cc`: 지문은 앞뒤가 같고 §914 post 와도 같습니다. 상태 `00 0`, stderr 0 B 입니다. 객체는 §914 `e01` 객체와 바이트째 같습니다.
- **판정**:
  - L1 은 NOT_MATCH 이고, 사유는 `__DATA,__bss: unverified` 하나뿐입니다(DIFF 함수 없음). 배치는 `__text` 0xf0016578 · `__data` 0xf010b5a0 · `__bss` 0xf012f200 입니다.
  - `__bss`(§825 방법): 참조 6, 후보 [0xf012f200, 0xf012f204), `reference-inferred` 입니다. 음성 시험은 잡히고, 앞선 후보 27 개와 겹치지 않습니다(이웃 `kern_proc`·`tty_pty`).
  - 분류는 **CODE+BSS_INFERRED** 입니다.
- **집계**: OBJECT_MATCH 189, CODE+BSS_INFERRED 27 → **28**, L1_RESOLVED_MATCH 2, 남은 3 → **2**(총 221; 바뀜 사전 23). 기록 `09_validation/reconstruction/m5-sparc-tty-adopt-20261116.json`(비교기 두 번 바이트째 같음).
- **회귀**:
  - `scratch/p915/regress.py`: 앞 비교 기록 68 개가 모두 `tools` 밖에서 같습니다(`ALL True 68`).
  - 앞 검증기:
    - 통과: 893·899·901·904·906·908·910.
    - 903 11/12, 905·907·909 10/11, 911 12/14 는 그대로입니다.
    - 912 17/18(내 시간 의존 검사), 913 10/11(덮어쓰기 없음), 914 10/12(덮어쓰기 없음과 기록의 도구 SHA)는 모두 예상대로입니다.
  - `verify811`(낡은 전제): 검사 77, BAD 26 입니다. 새 BAD 는 새 파일의 '프로젝트 글만' 하나(NeXTMach·CMU 고지)이고, 나머지 BAD 는 수가 늘어나는 두 항목만 바뀌었습니다.
- **독립 검증** `scratch/p915/verify915.py`(출력 `verify915.out`) 19/19:
  - 덮어쓰기 글 스스로 구성, 팔 지우기 = 공통, 번호 되돌림 = 탐침, NeXTMach 1630 행과 같은 W 줄, 차이 재생성.
  - 스테이지(바뀐 횟수 2)·관문 54·지문·run 아홉 항목.
  - `e01` 과 같은 객체. §901 풀이로 `__text`·`__data` 전체와 `__bss` 참조 기준 하나를 원본과 맞대고, 그 범위가 영 채움 절 안에 있음을 확인.
  - 앞선 후보 27 개의 객체가 스스로 읽은 CBI 27 과 같고, 겹침이 없습니다.
  - 최신 객체 목록 221/34, 변경 기록 33 개로 스스로 셈한 집계 189/27/2/3 → 189/28/2/2.
  - 기록 넷을 시간 무관 꼴로 확인하고, 앞 검증기 열다섯을 돌려 예측과 맞추고, 결과 기록과 맞댔습니다. 자체 시험 9 개.
- **한계**: x86·m68k 는 컴파일하지 않았습니다(관문이 스테이지 불변을 보임). 링크는 하지 않았습니다. `__bss` 자리는 참조에서 추론한 것입니다. 바이트가 맞아도 원본의 이름·레이블·`register` 표기는 정해지지 않습니다.
- **다음**: 남은 2 는 `kern_prot`·`ip_output`(보류)입니다.

## 916. M5-SPARC-99 — `kern_prot` 의 SPARC 꼴 넷째: 저장값의 수명(검사 뒤에 생기는 저장값) 가설을 §877 `r01` 위에서 탐침(코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만)

### 916.1 사실(열람; `scratch/p902/_setuid_orig.out`·`_setgid_orig.out`·`_r01_setuid.out`, `scratch/p877/_side_r01_setgid.out`; §877·§878·§902 결과)
- **07 본 파일** `07_kernel/src/bsd/kern/kern_prot.c`: 613 줄, SHA `2218dd46…`, 덮어쓰기 없음. `_setuid`·`_setgid`(262–325 행)는 계획 212 에서 x86 바이트로 쓴 글입니다(D024).
  - 참조 나무 둘(NeXTMach mk-108.1 `bsd/kern_prot.c`, Darwin 0.1 `bsd/kern/kern_prot.c`)에는 이 POSIX `_setuid`·`_setgid` 가 없습니다(이름 grep).
  - x86·m68k 원본은 07 글과 맞습니다(x86 G1·m68k M7 바이트 동일).
- **남은 차이**: SPARC 객체의 `__setuid` 는 276 B 로 원본 284 B 보다 8 B 짧고, `__setgid` 는 264 B 로 원본 272 B 보다 8 B 짧습니다(§877 `r01`; §902 `k01`–`k03` 도 같음). 다른 함수 스물다섯은 원본 크기입니다.
- **원본 `__setuid`**(0xf000f330):
  - `%l0` = `uap->uid` 원값(+0x2c `ld`), `%l1` = 16 비트 부호 확장(+0x30–+0x34)입니다. `uid < 0`·두 비교는 `%l1` 을 씁니다.
  - `suser()` 참 갈래(+0x68–+0x74)는 `mov %l0,%l2`(svuid = 원값) · `mov %l0,%l1` · `b 합류` · `mov %l2,%l3`(ruid = svuid) 입니다.
  - 검사 쪽 성공 길 둘도 지연 슬롯에 `mov %l0,%l1` 을 둡니다(+0x80 `be,a` 의 슬롯 +0x84, +0x9c `b` 의 슬롯 +0xa0; python 셈).
  - 합류(+0xb0)에서 `%l0` 은 `_active_u` 바탕으로 다시 쓰이고, 저장 `sth %l1`(u_uid·p_uid), `sth %l3`, `sth %l2` 입니다.
- **§877 `r01` `__setuid`**:
  - +0x3c 에서 `mov %l0,%l4` 로 저장용 원값을 일찍 따로 둡니다. 그래서 `px` 는 `%l5`, `_active_u` 바탕은 `%l6` 입니다.
  - 성공 길에 복사가 없고, 저장은 `sth %l4` 입니다. 둘째 비교는 `be 합류` 꼴입니다(원본은 `bne 오류` + `b 합류`, 지연 `mov %l0,%l1`).
  - `__setgid` 도 같은 꼴입니다(원본 복사 0xf000f4b8·0xf000f4d0·0xf000f4ec, 저장 0xf000f540). `r01` 은 +0x3c `mov %l0,%l5`, `px` `%l6` 이고, `_active_u` 바탕은 원본과 같은 `%l4` 입니다(밀림은 `_setuid` 와 꼭 같지 않음).
- **읽기**(가설):
  - 원본의 성공 길마다 있는 `mov %l0,%l1` 은 합류 블록 첫 명령 '저장값 = 원값' 을 지연 슬롯 채우기가 앞 블록마다 옮긴 모습으로 보입니다.
  - 곧 원본에서는 저장할 원값의 표현이 성공해 들어오는 길에서 정해지고(원값 자체는 이미 `%l0` 에 있음), 그 레지스터는 비교 때 쓴 확장값의 레지스터(`%l1`)를 다시 씁니다.
  - `r01`/07 은 저장값(`uid`)이 처음부터 살아 있어, 배정이 하나씩 밀립니다.
  - 저장은 `sth` 뿐이라 확장 없는 원값을 쓰는 것은 둘 다 같습니다.
- **기준**: 바탕 스테이지 `m3p915-stage`(파일 = 07), 컴파일 줄 `m3p815-cc.cmd:385`, 대조 `m3p832-cc` `V832__L2_153__kern_prot.o`(`9e76c64e…`), 대조 stderr `310.err`(511 행 경고 하나). 지문 기준 `08_build/artifacts/m3p915/tools-post-m3p915-cc.txt`.
- **집계**(§915 뒤): 189/28/2, 남은 2.

### 916.2 변형(실행 전 고정; SPARC 만; 두 함수 본문(07 267–291·300–324 행)을 팔 하나씩으로 바꿈(`#else` 에 07 줄, 겹친 팔 없음); 표지 `plan 916 (SPARC)`; 모두 §877 `r01` 의 갈래 차례(`if (suser()) … else if (…) { EPERM }`)를 품고, 뜻은 07 과 같음; 글은 `scratch/p916/_arms.out`)
- `s01`: 요청 원값을 `register int nuid = uap->uid` 로 한 번 받습니다.
  - 검사는 `(uid_t)nuid` 로 하고, `suser()` 참 갈래는 `ruid = svuid = nuid;` 입니다.
  - 검사 뒤 `uid = nuid;` 로 저장값을 정하고, 저장 줄은 07 그대로(`uid`) 둡니다.
- `s02`: `s01` 에서 `uid` 를 없애고, 저장 줄이 `nuid` 를 바로 씁니다(좁힘은 저장에서).
- `s03`: `s01` 에서 검사용 `cuid = (uid_t)nuid` 를 따로 두고, 검사 뒤 `uid = (uid_t)nuid;` 를 둡니다.
- `s04`(진단): 07 의 `uid` 꼴에 검사 뒤 `uid = (uid_t)uap->uid;` 를 한 번 더 둡니다(메모리를 다시 읽을 것이므로 원본과는 다를 것으로 봄).
- `_setgid` 도 같은 꼴입니다. 선언 차례는 07 그대로(`uid, svuid, ruid` / `gid, rgid, svgid`)이고, 새 변수는 그 뒤에 둡니다. `u.u_rgid = rgid;` 는 그대로입니다.
- 이 꼴들은 탐침이며, 바이트가 맞아도 원본의 표기·변수 이름은 정해지지 않습니다.
- **고른 탐침**: 지지된 것 가운데 `s01`·`s03`·`s02` 차례의 첫 것입니다(`s04` 는 고르지 않음). 둘 이상이 지지되면 모두 기록하고, 반영 꼴은 사용자가 정합니다.
- 지지되면 x86·m68k 에서 같은 글이 대조와 STABS 밖에서 같은지(공유 후보인지)를 다음 절에서 봅니다.

### 916.3 방법(새 도구 `10_tools/reconstruction/m5_sparc_kprot3.py`; §902 `m5_sparc_kprot2.py` 의 판정·기호 관문·상수를 고치지 않고 들여 씀)
1. **편집** `edit(main_text, vid)`:
   - 07 SHA·앵커(267–291·300–324 행의 07 글 전체)를 단정합니다.
   - 두 본문 팔을 둡니다. 팔 지우기 = 07 이고, 줄 지도와 `kfree` 경고 줄(511 행)의 새 줄을 냅니다.
   - 들여 쓰는 것은 `m5_sparc_kprot2.py` 의 `judge`·`symbol_gate`·`sha` 와 고정값(대조·원본 상수)뿐입니다. `edit`·`expected_stderr`·`choose`·실행 부분은 새 모듈에 둡니다(들인 함수는 제 모듈의 전역을 씀). 기록에 `m5_sparc_kprot2.py` 의 SHA 도 둡니다.
2. **스테이지** 넷 `08_build/runs/tools/m5p916-<vid>-stage`(`m3p915-stage` 사본에서 `kern_prot.c` 만)와 **run** 넷 `m5p916-sparc-<vid>`(`m3p815-cc.cmd:385` 에서 `-o` 만)를 둡니다. 스크립트는 §914 꼴입니다.
3. **판정**: §902 와 같습니다(대조 stderr 는 `310.err` — `311.err` 는 `-M` 줄의 빈 출력; 새 run 은 `00.err`).
   - 관문: 전역, run 아홉, stderr = 대조 `310.err` 에서 511 행만 옮긴 글, 기호(외부 텍스트 스물일곱, `_cractive` 자료 0, COMMON 12·미정의 17, 지역 없음).
   - 지지: 절 3,944·4, L1 사유 없는 `OBJECT_MATCH`, `__text` 0xf000ed4c, 함수 스물일곱 크기·자리 = 원본, 모두 `MATCH`.
   - 지지되지 않은 변형은 `func_report` 로 `__setuid`·`__setgid` 의 크기·바이트 차이를 적습니다.
4. **기록** `09_validation/reconstruction/m5-sparc-kprot-916-20261116.json` 을 두 번 돌려 바이트째 같아야 합니다.
5. **합성 시험** `test_m5_sparc_kprot3.py`: 편집 글을 시험 안에서 따로 만든 글과 맞댑니다. 앵커 거부, 줄 지도, 고르기를 시험합니다.
6. **독립 검증** `scratch/p916/verify916.py`(§902·§913 검증기 꼴):
   - 07 불변, 스테이지 글 스스로 구성, 명령·지문·run 무결성, 원본 경계(`save` 스물일곱).
   - 변형마다 크기와 `__setuid`·`__setgid` 의 재배치 밖 낱말 차이를 스스로 셉니다. 지지된 것이 있으면 §901 풀이로 `__text`·`__data` 전체를 맞댑니다.
   - 결론을 기록과 맞댑니다. §902 검증기의 실패 꼴 분류, 엄격한 재배치 판독, 조건부 음성 시험을 그대로 둡니다. 지지되지 않은 변형은 크기 차이 또는 재배치 밖 낱말 차이를 구체적으로 하나 이상 보입니다.

### 916.4 하지 않는 것
- 07·덮어쓰기 변경, x86·m68k 컴파일, 링크, `ip_output`, 커밋. 지지되면 반영 꼴은 사용자에게 묻습니다.

### 916.5 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. 첫 변형 묶음(b01–b05)이 가설을 깨끗이 겨누지 못했습니다. b01·b02·b05 는 호출 뒤 메모리를 다시 읽게 해 원본(원값을 한 번만 읽음)과 다른 길을 더하고, b04 는 대입이 이미 하는 캐스트를 적을 뿐이었습니다. codex 가 제안한 '원값을 `int` 지역에 한 번, 저장값은 검사 뒤' 꼴로 다시 짰습니다(`s01`–`s03`, `s04` 는 진단으로 남김).
2. 원본 지연 슬롯 자리를 `+0x84 be,a`·`+0xa0 b` 로 적었습니다. 갈래는 +0x80·+0x9c 이고 복사가 든 슬롯이 +0x84·+0xa0 입니다.
3. `_setgid` 도 레지스터가 `_setuid` 와 같이 밀린다고 적었습니다. `_active_u` 바탕은 원본과 같은 `%l4` 입니다.
4. 변형 글을 만드는 첫 식에서 `_setgid` 의 선언 차례를 `gid, svgid, rgid` 로 바꿔 냈습니다(07 은 `gid, rgid, svgid`). 도구는 07 차례를 씁니다.
5. '고르기' 와 '둘 이상이면 묻기' 를 한 줄에 섞었습니다. 고른 탐침과 반영 결정을 나눴습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 원본 성공 길 복사 자리(`_setuid` 0xf000f39c·0xf000f3b4·0xf000f3d0, `_setgid` 0xf000f4b8·0xf000f4d0·0xf000f4ec)와 `%l1` 저장 | `scratch/p902/_setuid_orig.out`·`_setgid_orig.out` 열람 | ✅ 사실 |
| 오프셋은 `be,a` +0x80·슬롯 +0x84, `b` +0x9c·슬롯 +0xa0 | python(주소 − 0xf000f330) | ✅ 내 오류 2 |
| `_setgid` 의 `r01` 은 `_active_u` 바탕이 원본과 같은 `%l4` | `scratch/p877/_side_r01_setgid.out` +0x004–+0x01c 열람 | ✅ 내 오류 3 |
| 지연 슬롯 채우기는 배정 뒤라 '`%l1` 을 다시 쓴 까닭' 은 따로 설명해야 함 | 설계 판단(GCC `reorg.c` 의 단계 차례는 codex 인용; 이 판정에 쓰지 않음) | ⚖️ 가설의 표현만 고침 |
| b01–b05 우선순위·다른 꼴 제안 | 설계 판단 | ✅ 내 오류 1, 변형을 다시 짬 |
| 앵커 줄(271·272·285·289·304·305·318·321·322)과 `R01`·`STMT_OLD` | `kern_prot.c` 해당 줄 python 출력, `m5_sparc_kprot2.py:25–33` 열람 | ✅ 사실 |
| 대조 stderr 는 `310.err`(511 행), `311.err` 는 `-M` | `08_build/runs/m3p832-cc/run.sh:330–331` 열람 | ✅ 사실 |
| 들여 쓸 것과 새로 둘 것, 겹친 팔 금지 | `m5_sparc_kprot2.py` 열람, `strip_arms` 의 `nested` 단정(§913 에서 봄) | ✅ 반영(본문 팔 하나씩) |
| 컴파일 줄에 `-traditional-cpp` | `run.sh:330` 열람 | ✅ 사실(전처리만; 이 절의 글에는 영향 없음으로 봄) |

### 916.6 결과(2026-11-16; 실기는 컴파일만, 07 변경 없음)
내 오류(먼저):
1. 합성 시험의 `s02` 기대 글을 만들 때 `'uid, '` 를 횟수 제한 없이 지워, `svuid, ` 안의 것까지 지웠습니다(첫 실행 실패). 첫 하나만 지우도록 고쳤습니다. 도구는 처음부터 첫 하나만 지웠습니다.
2. 코딩 전 오류 다섯은 916.5 에 적었습니다.

- **도구**: `10_tools/reconstruction/m5_sparc_kprot3.py` 와 `test_m5_sparc_kprot3.py` 5/5. `m5_sparc_kprot2.py` 는 고치지 않았습니다.
- **스테이지·run**:
  - `m5p916-s01`…`s04-stage` 는 `m3p915-stage` 에서 `kern_prot.c` 하나만 바뀝니다.
  - run 넷은 모두 상태 `00 0` 입니다. stderr 는 대조 `310.err` 에서 경고 줄만 옮긴 글입니다(569·567·571·567 행).
  - 지문은 앞뒤가 같고 §915 post 와도 같습니다.
- **판정**: 넷 모두 not supported 이고, 고른 것은 없습니다. 기호 관문은 참입니다. 기록 `09_validation/reconstruction/m5-sparc-kprot-916-20261116.json`(비교기 두 번 바이트째 같음).

| 변형 | `__text`(원본 3,944) | `__setuid`(284) | `__setgid`(272) |
|---|---|---|---|
| `s01`(int 요청, 검사는 캐스트, 검사 뒤 `uid = nuid`) | 3,928 | 276 | 264 |
| `s02`(`uid` 없음, 저장이 `nuid`) | 3,924 | 276 | 260 |
| `s03`(검사용 `cuid`, 검사 뒤 `uid = (uid_t)nuid`) | 3,936 | **280** | **268** |
| `s04`(진단: 검사 뒤 `uap->uid` 다시 읽음) | 3,936 | 280 | 268 |

- **`s03` 이 지금까지 가장 가깝습니다**(두 함수 각 −4 B; §877 `r01` 은 −8 B; `scratch/p916/_s03_setuid.out`):
  - 저장값이 합류 뒤에서 원값으로 정해졌습니다(+0xf4 `mov %l4,%o0`).
  - 그러나 검사용 `cuid` 와 저장용 `uid` 를 따로 두어 레지스터가 하나 더 쓰였습니다. +0x3c `mov %l4,%l1` 은 `suser()` 갈래의 svuid 원천입니다. 원본은 검사값과 저장값이 같은 `%l1` 입니다.
  - 둘째 비교는 여전히 `be 합류` 꼴입니다(원본 `bne 오류` + `b 합류`).
- **다음 가설**(이번에는 돌리지 않음): 원본은 같은 변수 `uid` 에 먼저 확장값을 넣어 검사하고, 검사 뒤 원값을 다시 넣습니다(`s03` 의 `cuid` 를 `uid` 로 합친 꼴).
  - 즉 `nuid = uap->uid; uid = (uid_t)nuid;` → 검사 → `suser()` 갈래 `ruid = svuid = nuid;` → 검사 뒤 `uid = nuid;` 입니다.
  - 합류 첫 명령이 '`%l1` = 원값' 이 되어 지연 슬롯 채우기가 갈래마다 옮기는 원본 꼴과 맞을 것으로 봅니다.
  - 대입의 차례(`px` 앞·뒤)는 두 변형으로 가릅니다.
- **독립 검증** `scratch/p916/verify916.py`(출력 `verify916.out`) 10/10:
  - 07 불변, 스테이지 글 스스로 구성, 스테이지·명령·지문·run 무결성(경고 줄 옮김을 스스로 셈).
  - 원본 행(`save` 스물일곱), 변형별 크기를 스스로 재어 '지지 없음' 을 정하고, 기록과 맞댔습니다.
- **한계**: 07·집계는 바뀌지 않습니다(189/28/2, 남은 2). x86·m68k 는 컴파일하지 않았습니다.

## 917. M5-SPARC-100 — `kern_prot` 의 SPARC 꼴 다섯째: 검사값과 저장값을 한 변수 `uid` 에(검사 앞 확장값, 검사 뒤 원값; SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만)

### 917.1 사실(§916.6; `scratch/p916/_s03_setuid.out`, `scratch/p902/_setuid_orig.out`·`_setgid_orig.out`)
- **§916 `s03`**(검사용 `cuid`, 검사 뒤 `uid = (uid_t)nuid`)에서 `__setuid` 는 280 B(원본 284), `__setgid` 는 268 B(원본 272)입니다. 아래 레지스터는 `_setuid` 의 것입니다(`_setgid` 는 원값 `%l3`, 검사값 `%l0`, 앞당긴 복사 `%l2`).
  - 저장값은 합류 뒤 원값으로 정해집니다(+0xf4 `mov %l4,%o0`).
  - 그러나 레지스터가 하나 더 쓰입니다. +0x3c `mov %l4,%l1` 이 `suser()` 갈래 svuid 의 원천이고, 원값은 `%l4`, 검사값은 `%l0` 입니다.
  - 둘째 비교는 `be 합류` 꼴입니다.
- **원본**: 원값 `%l0`, 검사값 `%l1` 입니다. 성공 길마다 `%l1` ← `%l0` 이고, `suser()` 갈래는 `mov %l0,%l2`(svuid = 원값) · `mov %l0,%l1` · `b` · `mov %l2,%l3` 입니다. 둘째 비교는 `bne 오류` + `b 합류`(지연 `mov %l0,%l1`)입니다.
  - 곧 원본에서는 검사값을 담은 레지스터가 그대로 저장값이 됩니다. 그래서 검사와 저장이 한 변수라는 가설이 섭니다. 다만 `uid_t`·`gid_t` 는 부호 있는 `short` 이고(`sys/types.h:122–123`) 저장은 반 낱말이라, '원값을 넣는다' 는 레지스터 표현이지 다른 C 값이 아닙니다. `r01` 도 한 변수로 검사·저장했으나 레지스터가 달랐으므로, '한 변수' 만으로는 모자랄 수 있습니다.
- **기준**: 07 본 파일 `07_kernel/src/bsd/kern/kern_prot.c`(613 줄, SHA `2218dd46…`, 덮어쓰기 없음), 바탕 스테이지 `m3p915-stage`, 컴파일 줄 `m3p815-cc.cmd:385`, 대조 `9e76c64e…`·`310.err`(511 행 경고), 지문 기준 `08_build/artifacts/m5p916/tools-post.txt`.
- 집계는 189/28/2, 남은 2 입니다.

### 917.2 변형(실행 전 고정; SPARC 만; §916 과 같이 두 함수 본문(07 267–291·300–324 행)을 팔 하나씩으로; 표지 `plan 917 (SPARC)`; 모두 §877 `r01` 갈래 차례; 뜻은 07 과 같음; 글 `scratch/p917/_arms.out`)
- `u01`: `nuid = uap->uid;` 다음 `uid = (uid_t)nuid;`(`px` 앞)를 두고, 검사는 `uid` 로 합니다. `suser()` 참 갈래는 `ruid = svuid = nuid;` 입니다. 검사 뒤 `uid = nuid;` 를 두고, 저장 줄은 07 그대로 둡니다.
- `u02`: `u01` 에서 `uid = (uid_t)nuid;` 를 `px = get_posix_proc(...)` 뒤로 옮깁니다(문장 차례).
- `u03`: `u01` 에서 검사 뒤 대입을 `uid = (uid_t)nuid;` 로 둡니다(캐스트 표기 진단; 같은 코드를 예상).
- `u04`: `u01` 에서 `suser()` 참 갈래를 `ruid = svuid = uid;` 로 둡니다(진단: 원본은 이 갈래에서 원값을 쓰므로 다를 것으로 봄).
- `u05`: `u01` 의 변수 꼴에 07 의 겹친 갈래(`if (!suser()) { if (uid != ruid && uid != svuid) { EPERM; return; } } else ruid = svuid = nuid;`)를 둡니다. 원본의 둘째 비교 꼴(`bne 오류` + `b 합류`)이 갈래 짜임에서 오는지 가르는 진단입니다.
- `_setgid` 도 같은 꼴입니다(`ngid`, 07 선언 차례 `gid, rgid, svgid` 그대로; `u.u_rgid = rgid;` 그대로).
- **고른 탐침**: 지지된 것을 `u01`·`u02`·`u05`·`u03` 차례로 늘어놓은 목록과, 그 첫 것입니다(`u04` 는 고르지 않음). 둘 이상이 지지되면 모두 기록하고, 반영 꼴은 사용자가 정합니다.
- 이 꼴들은 탐침이며, 바이트가 맞아도 원본 표기·이름은 정해지지 않습니다. 지지되면 x86·m68k 에서 같은 글이 대조와 같은지(공유 후보)를 다음 절에서 봅니다.

### 917.3 방법(새 도구 `10_tools/reconstruction/m5_sparc_kprot4.py`; §916 `m5_sparc_kprot3.py` 의 실행 부분 꼴, `m5_sparc_kprot2.py` 의 판정·기호 관문·상수를 고치지 않고 들여 씀)
1. **편집** `edit(main_text, vid)`:
   - 07 SHA·앵커(두 본문 전체)를 단정하고, 두 본문 팔을 둡니다.
   - 팔 지우기 = 07 이고, 줄 지도로 511 행 경고의 새 줄을 냅니다.
   - 들여 쓰는 것은 `K2.judge`·`K2.symbol_gate`·상수와 `K3.expected_stderr`·`K3.sha` 입니다(511 행이 그대로라 전역 문제가 없음). `edit`·`sparc_view`·`choose`·실행 부분은 새 모듈에 둡니다. 경고 줄은 줄 지도로 셉니다(손으로 적지 않음). 기록에 들인 두 도구의 SHA 를 둡니다.
2. **스테이지** 다섯 `m5p917-<vid>-stage`(`m3p915-stage` 사본, `kern_prot.c` 만)와 **run** 다섯 `m5p917-sparc-<vid>` 를 둡니다. 스크립트는 §916 꼴입니다(지문 기준 `m5p916/tools-post.txt`).
3. **판정**: §916 과 같습니다(`K2.judge`·`K2.symbol_gate`). 지지되지 않은 변형은 `func_report` 로 두 함수의 크기·바이트 차이를 적습니다.
4. **기록** `09_validation/reconstruction/m5-sparc-kprot-917-20261116.json` 을 두 번 돌려 바이트째 같아야 합니다.
5. **합성 시험** `test_m5_sparc_kprot4.py`: `u01` 본문을 시험 안에 글 그대로 적고, 나머지는 줄 단위로 바꿔 맞댑니다. 팔 지우기·줄 지도·앵커 거부·고르기를 시험합니다.
6. **독립 검증** `scratch/p917/verify917.py`(§916 검증기 꼴):
   - 지지된 변형이 있으면 §901 풀이로 `__text`·`__data` 전체를 원본과 맞대고 자체 시험을 둡니다.
   - 없으면 변형별로 스스로 거부 근거를 보입니다. 크기가 다르면 크기로, 크기가 같으면 §901 풀이로 재배치 밖 낱말 차이를 보입니다. 무효 run·컴파일 실패는 따로 분류합니다.
   - 결론을 기록과 맞댑니다.

### 917.4 하지 않는 것
- 07·덮어쓰기 변경, x86·m68k 컴파일, 링크, `ip_output`, 커밋. 지지되면 반영 꼴은 사용자에게 묻습니다.

### 917.5 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. `s03` 의 레지스터 설명을 두 함수 공통처럼 적었습니다. `_setgid` 는 원값 `%l3`, 검사값 `%l0`, 앞당긴 복사 `%l2` 입니다.
2. '한 변수면 원본 레지스터가 나온다' 를 너무 쉽게 기대했습니다. `r01` 도 한 변수였으나 달랐습니다. 갈래 짜임 진단(`u05`)이 없었습니다.
3. 독립 검증의 거부 근거를 '크기' 로만 적었습니다. 크기가 같은 변형이면 재배치를 아는 낱말 비교가 있어야 합니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| `s03` `_setuid` 사실(+0x3c·+0xf4·+0x94) | `scratch/p916/_s03_setuid.out` 열람 | ✅ 사실 |
| `s03` `_setgid` 는 원값 `%l3`·검사값 `%l0`·복사 `%l2` | `win.py` 로 `s03` `__setgid` +0x28–+0x7c 출력 | ✅ 내 오류 1 |
| 원본 둘째 비교 `bne` +0x94·`b` +0x9c·복사 +0xa0 | `_setuid_orig.out` 열람(0xf000f3c4·0xf000f3cc·0xf000f3d0) | ✅ 사실 |
| `uid_t`·`gid_t` 는 부호 있는 `short` | `m3p915-stage/src/bsd/sys/types.h:122–123` 열람 | ✅ 사실 |
| `u03` 은 `u01` 과 같은 코드일 것, `r01` 도 한 변수 | 설계 판단, `_r01_setuid.out` 열람 | ✅ 반영(진단으로 둠) |
| `u05`(07 겹친 갈래 + 합친 변수) 더할 것 | 07 278–284 행 열람 | ✅ 내 오류 2 |
| 들여 쓸 것(`K3.expected_stderr`·`K3.sha` 포함)과 새로 둘 것 | `m5_sparc_kprot3.py` 열람(`expected_stderr` 는 `WARN_LINE` 만 씀) | ✅ 반영 |
| 경고 줄은 줄 지도로 | 설계 | ✅ 반영(도구가 셈) |
| 크기가 같은 거부는 재배치를 아는 비교로, 목록과 첫 것을 나눔 | 설계 | ✅ 내 오류 3, 반영 |

### 917.6 결과(2026-11-16; 실기는 컴파일만, 07 변경 없음)
내 오류(먼저):
1. 코딩 전 오류 셋은 917.5 에 적었습니다. 구현 중 새 오류는 없었습니다(시험 5/5 첫 실행 통과).
2. 지난 넷 절(§877·§878·§902·§916)과 이 절에서, 후보 꼴이 x86·m68k 원본(07 글로 이미 바이트째 맞음)을 바꾸지 않는지를 한 번도 보지 않았습니다. 원 소스가 세 아키텍처에 같다면 그것은 강한 제약인데, 탐침 설계에 쓰지 않았습니다.

- **도구**: `10_tools/reconstruction/m5_sparc_kprot4.py` 와 `test_m5_sparc_kprot4.py` 5/5. `m5_sparc_kprot2.py`·`m5_sparc_kprot3.py` 는 고치지 않았습니다.
- **스테이지·run**:
  - `m5p917-u01`…`u05-stage`, run 다섯 모두 상태 `00 0` 입니다.
  - stderr 는 `310.err` 에서 경고 줄만 옮긴 글입니다(571·571·571·571·573 행).
  - 지문은 앞뒤가 같고 §916 post 와도 같습니다.
- **판정**: 다섯 모두 not supported 이고, 고른 것은 없습니다. 기록 `09_validation/reconstruction/m5-sparc-kprot-917-20261116.json`(비교기 두 번 바이트째 같음).
  - `u01`–`u04` 는 `__text` 3,936 B 이고, `__setuid` 280·`__setgid` 268(각 −4 B, `s03` 과 같은 크기)입니다.
  - `u03`·`u04` 객체는 `u01` 과 파일째 같습니다. `u02` 는 크기는 같고 바이트가 다릅니다.
  - `u05`(07 겹친 갈래)는 276·264(각 −8 B)입니다. 겹친 갈래는 원본과 더 멉니다.
- **읽기**(`scratch/p917/_u01_setuid.out`):
  - `u01` 에서 GCC 는 `(uid_t)nuid` 를 한 번 셈한 값(+0x30 `mov %l5,%l1`)을 `suser()` 갈래 svuid 와 검사 뒤 `uid` 양쪽에 썼습니다. 합류점의 복사가 생기지 않았습니다.
  - 원본은 `suser()` 갈래에서 원값(`%l0`)을 바로 쓰고, 합류점마다 `%l0` → `%l1` 입니다.
  - 둘째 비교도 여전히 `be 합류` 꼴입니다.
- **독립 검증** `scratch/p917/verify917.py`(출력 `verify917.out`) 10/10:
  - 07 불변, 스테이지 글 스스로 구성, 스테이지·명령·지문·run 무결성(경고 줄을 스스로 셈), 원본 행.
  - 변형별 크기와 객체 같음(`u03`·`u04` = `u01`, `u02` ≠ `u01`)을 스스로 보아 '지지 없음' 을 정하고, 기록과 맞댔습니다.
- **뜻과 다음**:
  - 레지스터 배정만 겨누는 소스 꼴 탐침은 다섯 번째에도 원본에 닿지 않았습니다.
  - 다음은 방법을 바꾸는 것이 안전하다고 봅니다. 후보 꼴(§877 `r01`, §916 `s03`, 이 절 `u01`·`u02`)을 x86·m68k 로도 컴파일해, 07 대조와 같은지(공유 후보인지)를 세 아키텍처 탐침(§903 꼴)으로 봅니다.
  - x86·m68k 를 바꾸는 꼴은 원 소스일 수 없으므로(같은 소스 가정), 그 방향을 버리고 탐색 범위를 좁힙니다.
- **한계**: 집계는 바뀌지 않습니다(189/28/2, 남은 2). '세 아키텍처에 같은 소스' 는 가정입니다(07 에도 아키텍처 팔이 있음).

## 918. M5-SPARC-101 — `kern_prot` 후보 꼴의 x86·m68k 영향: 세 아키텍처 탐침(같은 소스 가정으로 탐색 범위 좁힘; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만)

### 918.1 사실(python; `scratch/p918/_facts.out`)
- 07 `kern_prot.c`(SHA `2218dd46…`)는 x86 원본(G1)·m68k 원본(M7)과 이미 바이트째 맞습니다.
  - 세 바탕 스테이지(SPARC `m3p915-stage`, m68k `m4p848-stage`, x86 `08_build/runs/s6ln-g1a/src`)의 `kern_prot.c` 가 모두 07 과 같습니다.
- 컴파일 줄: SPARC `m3p815-cc.cmd:385`(`V815__L2_153__kern_prot.o`), m68k `m7p787-cc1.cmd:150`(`M5_kern_prot.o`), x86 `s6ln-g1a/run.cmd:307`(`L2_153__kern_prot.o`).
- 대조 객체(`m5_sparc_probe.REFRUN`): SPARC `m3p815-cc/out`, m68k `m7p787-cc1/out`, x86 `s6ln-g1a/out`.
- 지금까지의 SPARC 후보 꼴(모두 지지 안 됨):
  - §877 `r01`(`suser()` 참 갈래 먼저): 각 −8 B.
  - §916 `s03`(int 요청·검사용 `cuid`·검사 뒤 `uid`): 각 −4 B.
  - §917 `u01`(한 변수, 검사 뒤 `uid = nuid`): 각 −4 B.
  - §917 `u02`(`u01` 에서 첫 대입을 `px` 뒤로): 각 −4 B, 바이트는 `u01` 과 다름.
  - 어느 것도 x86·m68k 로 컴파일해 본 적이 없습니다(§917.6 내 오류 2).
- **가정**: 원 소스가 세 아키텍처에 같다면, 참 후보는 x86·m68k 객체를 07 대조와 같게 두어야 합니다.
  - 07 `kern_prot.c` 의 조건은 `NeXT`·`POSIX_KERN` 뿐이고 아키텍처 조건은 없습니다(grep).
  - 세 원본 모두 판 이름이 `mk-183.34` 입니다.
  - 그래도 다른 파일에는 아키텍처 팔이 있으므로(예: §824 의 `#if !m68k && !sparc`) 이것은 가정이며, 깨질 수 있습니다.

### 918.2 변형(실행 전 고정; 팔 없이 세 아키텍처에 같은 글; `m5_sparc_probe3` 의 `block` 편집)
- `k00`: 대조(07 그대로).
- `k01`: §877 `r01` — 07 278–284·311–317 행 블록을 `m5_sparc_kprot2.R01` 글로 바꿉니다.
- `k02`: §916 `s03` — 07 267–291·300–324 행 본문을 `m5_sparc_kprot3.body(…, 's03', …)` 글로 바꿉니다.
- `k03`: §917 `u01` — 같은 본문을 `m5_sparc_kprot4.body(…, 'u01', …)` 글로 바꿉니다.
- `k04`: §917 `u02` — 같은 본문을 `m5_sparc_kprot4.body(…, 'u02', …)` 글로 바꿉니다.
- 각 변형의 SPARC 객체는 앞선 탐침 객체와 `canon`·`obj_sig` 가 같아야 합니다(`r01`·`s03`·`u01`·`u02`; 같은 글을 팔 없이 놓을 뿐이라 STABS 줄 번호만 다를 것으로 봄). 이것은 일관성 확인입니다.

### 918.3 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_kprot5.py`; §903 `m5_sparc_mloader.py` 꼴; probe3·probe2·probe·kprot2–4 는 고치지 않음)
1. `CONF[918]` 을 실행 때 probe3 에 더하고 `set_plan(918)` 을 부릅니다(`base` 는 세 아키텍처 모두 줌; m68k 블록은 `old68=None` 으로 같은 자리 단정; `src` `kern_prot.c`, `run` `m5p918`, `out` `p918`, `ctrl` `k00`, `base` 위 셋, `ref` SPARC `m3p832-cc` 대조 `9e76c64e…`).
2. **스테이지·명령**: probe3 의 `cmd_stage`·`cmd_cmd` 를 씁니다. 세 아키텍처 × 다섯 = run 15 입니다. 스테이지 글은 도구가 `P.apply_edits` 와 따로 만든 기대 글로 다시 확인합니다.
3. **run**: `scratch/p918/run918.sh`(§903 꼴; 지문 앞뒤, 기준 `08_build/artifacts/m5p917/tools-post.txt`)로 돌립니다.
4. **판정**: probe3 의 `cmd_compare` 기록에 이 절의 `finalize` 를 둡니다.
   - **stderr**: 세 대조 모두 `crfree` 의 511 행 경고 하나입니다(x86 `s6ln-g1a/out/_log/305.err`, m68k `m7p787-cc1/out/_log/148.err`, SPARC `310.err`). 편집 뒤 경고 줄은 세 아키텍처 모두 `k01` 509·`k02`–`k04` 515 입니다(python). probe3 의 '대조와 같음' 칸은 그대로 두고, 줄 지도로 옮긴 기대 글과 맞댄 `stderr_as_expected` 를 더합니다.
   - **아키텍처별 판정**은 probe3 의 것을 그대로 씁니다.
     - x86: `preserved`(대조와 같음), `kept`(대조와 다르나 x86 mk-183.34 원본과 사유 없는 OBJECT_MATCH), `conflict`, `inconclusive`.
     - m68k: `preserved`/`changed`(대조와의 `canon`·`obj_sig`).
   - **같은 소스 가정과의 맞음**(SPARC 지지와 따로; run 관문·`stderr_as_expected`·지문이 모두 참일 때만):
     - `compatible`: x86 `preserved`/`kept` 이고 m68k `preserved`.
     - `incompatible`: x86 `conflict` 이거나 m68k `changed`.
     - 그 밖은 `inconclusive` 입니다. 관문이 거짓이면 `invalid` 입니다.
   - SPARC 는 `OBJECT_MATCH` 가 아닐 것으로 예상하며, 앞선 탐침 객체(`r01`·`s03`·`u01`·`u02`)와 `canon`·`obj_sig` 가 같은지를 적습니다.
   - **뜻 매김**(미리 정함): `incompatible` 인 꼴은 '같은 소스 가정에서는 원 소스가 아닌 구체적 꼴' 로 적습니다. 방향 전체를 버리지는 않습니다(같은 판 이름이 같은 소스·머리·빌드 환경을 증명하지 않음).
5. **기록** `09_validation/reconstruction/m5-sparc-kprot-918-20261116.json`(+ `.probe3.json`)을 두 번 만들어 바이트째 같아야 합니다.
6. **합성 시험** `test_m5_sparc_kprot5.py`: 변형 글(세 아키텍처 같음, 팔 없음), 앵커, 기대 stderr 줄 옮김, `finalize` 의 갈래를 시험합니다.
7. **독립 검증** `scratch/p918/verify918.py`:
   - 07 불변, 열다섯 스테이지 글 스스로 구성, run 무결성.
   - x86·m68k 객체를 대조와 스스로 맞대어 같은지 셉니다. 비교는 모든 절의 바이트·재배치 항목과 STABS 밖 기호(`canon`·`obj_sig` 가 보는 범위)입니다.
   - SPARC 객체와 앞선 탐침 객체의 같음(STABS 밖)을 봅니다.
   - 기록과 맞댑니다.

### 918.4 하지 않는 것
- 07·덮어쓰기 변경, 반영, 링크, `ip_output`, 커밋.

### 918.5 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. x86 판정을 `preserved`/`changed` 로 적었습니다. probe3 의 x86 판정은 `preserved`·`kept`·`conflict`·`inconclusive` 이고, `kept`(대조와 다르나 x86 원본과 맞음)는 같은 소스 가정과 맞는 결과입니다.
2. §903 의 `finalize` 를 그대로 옮기면 SPARC 가 지지되지 않는 이 절에서는 모든 결론이 'not supported' 가 됩니다. SPARC 지지와 따로 '같은 소스 가정과의 맞음' 결론이 필요했습니다.
3. 독립 검증의 비교 범위를 `__text`·`__data` 로만 적었습니다. `canon`·`obj_sig` 가 보는 모든 절과 기호 정보를 봐야 합니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| probe3 의 스테이지·이름·판정 짜임, x86 대조는 사유 없는 OBJECT_MATCH 여야 함 | `m5_sparc_probe3.py:303` 열람(§918 앞 grep 출력) | ✅ 사실 |
| x86 판정 넷 | `m5_sparc_probe2.py:61–68` 열람 | ✅ 내 오류 1 |
| 세 대조 stderr 가 같은 511 행 경고 | 세 run 의 로그를 python 으로 찾음(`305.err`·`148.err`·`310.err`) | ✅ 사실 |
| 경고 줄 `k01` 509, `k02`–`k04` 515(세 아키텍처) | python(`P.apply_edits` 로 만든 글에서 `kfree` 줄) | ✅ 사실 |
| 블록 넷이 세 바탕에서 하나뿐이고 자리가 맞음, 내림차순 적용 | 위 python(`apply_edits` 가 단정을 통과), `m5_sparc_probe.py:102–131` 열람 | ✅ 사실 |
| 07 `kern_prot.c` 에 아키텍처 조건 없음 | `grep '^#if'`(`POSIX_KERN`·`NeXT` 뿐) | ✅ 사실 |
| 세 원본 모두 `mk-183.34` | codex 인용(`strings.tsv`); 이 절의 판정에 쓰지 않음 | ⏭️ 가정의 근거로만 적음 |
| run 15·디스크 여유 충분 | python(3 × 5), `df`(7.1 GB) | ✅ 사실 |
| `finalize` 를 따로, 무효는 보류, 독립 검증 범위 | 설계 | ✅ 내 오류 2·3, 반영 |

### 918.6 결과(2026-11-16; 실기는 컴파일만, 07 변경 없음)
내 오류(먼저):
1. 독립 검증기를 §903 검증기 조각으로 조립할 때 두 번 틀렸습니다.
   - 머리 설명문을 바꾸는 식이 둘째 `"""` 가 아닌 첫째를 다시 찾아, `mach_loader` 설명이 남았습니다. 조립 단정이 잡았습니다.
   - 새 본문이 쓰는 `re` 를 들이지 않았습니다.
   - 둘 다 고쳐 다시 조립했습니다.
2. 코딩 전 오류 셋은 918.5 에 적었습니다.

- **도구**: `10_tools/reconstruction/m5_sparc_kprot5.py` 와 `test_m5_sparc_kprot5.py` 6/6. probe3·probe2·probe·kprot2–4 는 고치지 않았습니다.
- **run**: 세 아키텍처 × 다섯 = 15 개 모두 상태 `00 0` 입니다. 지문은 앞뒤가 같고 §917 post 와도 같습니다.
  - 세 대조(`k00`)는 각 아키텍처의 참조 객체와 같습니다(`controls_ok` 모두 참).
  - stderr 는 세 아키텍처 모두 대조 로그에서 경고 줄만 옮긴 글입니다(509·515 행).
- **기록** `09_validation/reconstruction/m5-sparc-kprot-918-20261116.json`(+ `.probe3.json`)은 비교기 두 번 바이트째 같습니다.

| 변형 | SPARC | x86 | m68k | 같은 소스 가정과 | m68k `__setuid`/`__setgid`(대조 232/222) | x86 `__setuid`/`__setgid`(대조 232/220) |
|---|---|---|---|---|---|---|
| `k01` §877 `r01` | NOT_MATCH(앞 탐침과 같음) | inconclusive | changed | **incompatible** | 234/224 | 236/224 |
| `k02` §916 `s03` | NOT_MATCH(같음) | inconclusive | changed | **incompatible** | 236/226 | 244/232 |
| `k03` §917 `u01` | NOT_MATCH(같음) | inconclusive | changed | **incompatible** | 236/226 | 244/232 |
| `k04` §917 `u02` | NOT_MATCH(같음) | inconclusive | changed | **incompatible** | 234/224 | 244/232 |

- **뜻**:
  - 지금까지 SPARC 에서 가장 가까웠던 네 꼴은 모두 m68k·x86 에서 `__setuid`·`__setgid` 자체를 바꿉니다(크기가 늘어남).
  - 두 아키텍처의 대조는 원본과 바이트째 맞는 객체이므로, 같은 소스 가정 아래에서는 네 꼴 어느 것도 원 소스가 아닙니다. 갈래 차례만 바꾼 `r01` 조차 그렇습니다.
  - 곧 SPARC 원본과 07 의 차이는 같은 소스를 다르게 쓴 것으로는 설명되지 않을 가능성이 큽니다. SPARC 만의 소스 차이(아키텍처 팔, 다른 머리·형) 또는 컴파일러 쪽 차이 가운데 하나일 것으로 봅니다.
  - 이 프로젝트의 다른 SPARC 덮어쓰기 대부분도 x86·m68k 와 같은 소스를 요구하지 않았습니다(§904 `mach_loader` 만 '공유 후보').
  - 그러므로 SPARC 만의 팔로 계속 찾는 것은 앞선 반영들과 같은 꼴입니다. 다만 레지스터 배정만 겨누는 탐침이 다섯 번 닿지 않았으므로, 같은 방식으로 더 찾는 것의 가치는 낮습니다.
- **독립 검증** `scratch/p918/verify918.py`(출력 `verify918.out`) 11/11:
  - 07 불변, 15 스테이지 글 스스로 구성(세 아키텍처 같은 글, 팔 없음), 스테이지·명령·지문·run 무결성(경고 줄을 스스로 셈).
  - 대조 서명 = 참조 객체, 스스로 셈한 m68k·x86 함수 크기 차이(위 표), SPARC 객체 = 앞 탐침 객체(서명).
  - 기록 = 스스로 정한 결론(넷 모두 incompatible), 계획 파일 시간 무관 꼴.
- **한계**: '같은 소스' 는 가정입니다. 판 이름이 같아도 머리·빌드 환경이 같다는 증명은 아닙니다. 07 과 집계는 바뀌지 않습니다(189/28/2, 남은 2).
- **다음**: `kern_prot` 을 SPARC 만의 꼴로 더 찾을지, 미뤄 두고(`ip_output` 처럼) 다음 단계(M4 등)로 갈지는 사용자에게 묻습니다.

### 918.7 사용자 결정(2026-11-16)
- D231: "보류하고 다음 단계로 (Recommended)". `kern_prot` 은 `ip_output` 처럼 보류합니다. SPARC M5 는 189/28/2, 보류 2 로 두고, 다음 절부터 M4(머신 의존부)를 계획합니다.

## 919. M5-SPARC-102 — SPARC 남은 범위 확정: 공통부 221 이 덮지 않는 `__text` 434,084 B 를 M5 잔여·M4·M6 으로 나눔(조사 절; 코딩 전 계획, 2026-11-16; 07 변경 없음, 로컬만, 실기 안 씀)

### 919.1 사실(python; `scratch/p919/_cover.out`·`_cover.json`·`_six.out`·`_owners.out`·`_owners.json`)
- **덮음**: 공통부 최신 객체 221 개(`m3p832-cc` + 뒤 반영 run 34 개)를 원본에 놓았습니다.
  - L1 배치 함수로 놓인 것은 219 개입니다. 보류한 `kern_prot`·`ip_output` 둘은 배치가 없어 첫 함수 기호를 기준으로 놓았습니다(예비 배치). 두 객체는 원본보다 짧습니다.
  - 엄격 배치 219 개는 550,896 B 를 덮고, 예비 배치까지 넣으면 559,860 B(56.3%)입니다. 서로 겹치지 않습니다.
  - 예비 배치까지 넣어 덮이지 않은 구간은 11 개, 434,084 B 입니다.
- **구간별 주인**: 구간 안 SPARC 외부 텍스트 기호를 x86 G1 객체의 정의된 텍스트 기호(지역 포함)와 이름으로 맞대고, 주인 객체와 소스를 `s6ln-g1a/run.cmd` 에서 셌습니다. 이름이 같다는 것은 주인 후보일 뿐입니다.

| 구간 | B | 기호 | x86 G1 에 같은 이름 없음 | x86 주인(요약) | 나눔(제안) |
|---|---|---|---|---|---|
| 0xf0002000–0xf000885c | 26,716 | 82 | 63 | `machdep/i386/{start.s, locore.s, libc/*}` | M4 |
| 0xf000fc9c–0xf000fcb4 | 24 | 0 | — | — | 보류한 `kern_prot` 행의 꼬리(`_setpgid` 끝, 원본 바이트·IDA 내보내기 `F000FB48.asm`) |
| 0xf0013884–0xf0013d2c | 1,192 | 8 | 0 | `bsd/kern/kern_xxx.c` 7, `bsd/kern/mach_process.c` 1 | **M5 잔여** |
| 0xf0034834–0xf0034850 | 28 | 0 | — | — | 보류한 `ip_output` 행의 꼬리(`_ip_mloopback` 끝, `F00347E0.asm`) |
| 0xf0067f30–0xf0068330 | 1,024 | 10 | 0 | `kern/kalloc.c` 10 | **M5 잔여** |
| 0xf006e0e4–0xf006e714 | 1,584 | 17 | 0 | `kern/ns_timer.c` 17 | **M5 잔여** |
| 0xf0089dc8–0xf008a708 | 2,368 | 24 | 2 | `vm/vm_unix.c` 16, `machdep/i386/fault_copy.c` 6 | **M5 잔여**(`vm_unix`, 가운데 SPARC 의 `fu*`/`su*`) |
| 0xf008c328–0xf00936ac | 29,572 | 66 | 61 | `driverkit/objc_support.m` 3, `driverkit/driverServerServer.c` 2 | M6 |
| 0xf0094288–0xf00c5f30 | 203,944 | 922 | 731 | `machdep/i386/{pmap, pcb, intr, kdp_machdep, machdep, machine_clock, …}` | M4 와 M6 이 섞임(`bsd/dev/sparc/kmDevice.m`·`EventSrcPCKeyboard.m`·`driverkit/sparc/SPARCKernBus.m` 등 ObjC 모듈; `sparc-text-map.tsv` 367·381·399 행) |
| 0xf00c625c–0xf00e03f0 | 106,900 | 94 | 93 | `driverkit/memcpy.c` 1 | M6 |
| 0xf00e4e24–0xf00f3b60 | 60,732 | 169 | 169 | 없음 | M6: `sparc/IOSPARCDirectDevice.m`·`IOSPARCDeviceDescription.m`·`SPARCFrameBufferDisplay.m` 모듈과 ObjC 런타임(`HashTable.m` 부터, 463 행). 그 앞의 `sparcfb`·`cg14`·`cg6` 도우미는 `.c` 인지 `.m` 안의 C 함수인지 정해지지 않음 |

- **M5 잔여 단위**(§810 의 컴파일 실패 6 가운데 넷과 `vm_unix`):
  - `kern_xxx`(`RB_COMMAND` 미선언; SDK `bsd/sparc/reboot.h` 는 빈 파일)
  - `mach_process`(`PSL_T` 미선언; m68k 덮어쓰기 있음)
  - `kalloc`(`caddr_t` 미선언; SDK `mach/sparc/vm_param.h` 가 `sys/types.h` 를 가져오지 않음)
  - `ns_timer`(i386 `divl` 인라인 asm; m68k 덮어쓰기 있음)
  - `vm_unix`:
    - M2 목록에서 세 행(`sparc-226` 348 B, `sparc-227` 252 B `fault_copy|vm_unix` conflict, `sparc-228` 1,768 B)입니다.
    - 07 `vm_unix.c` 는 237 행부터 `subyte`·`suiword` 류를 이미 품고 있습니다.
    - 221 에 들지 않은 까닭은 컴파일 실패가 아니라 대상 고르기입니다. §809 의 `m3_sparc_wide.targets`(82 행)는 x86 에서 `contiguous` 인 비 i386 C 객체만 골랐고, `vm_unix` 은 `split`(`fault_copy` 가 사이에 낌, `sparc-text-objects.tsv` 162 행)입니다.
  - 나머지 둘(`memcpy` driverkit, `driverServerServer`)은 DriverKit(M6) 구간에 속합니다. `driverServerServer` 는 x86 함수 21 가운데 2 개만 SPARC 에 이름이 있습니다.
- **집계의 분모**: 지금 집계 221 에는 이 5 단위가 없습니다. 이들을 M5 에 더할지(분모 226) 따로 셀지는 이 절에서 정하지 않고 적기만 합니다.

### 919.2 방법(로컬만; 새 조사 스크립트 `scratch/p919/scope.py`, 프로젝트 도구는 고치지 않음)
1. 위 셈을 한 스크립트로 다시 돌려 기록 `09_validation/reconstruction/m5-sparc-scope-919-20261116.json` 을 만듭니다(두 번 돌려 바이트째 같아야 함). 기록에는 다음을 둡니다.
   - 221 객체의 배치와 크기(SHA 포함).
   - 빈 구간과 구간별 외부 기호(이름·주소).
   - x86 주인 객체·소스, 제안 나눔.
   - M5 잔여 5 단위의 원본 범위와 M2 행 번호.
   - 채움 구간 둘(24·28 B)의 바이트(0 인지).
2. M5 잔여 5 단위마다 다음을 기록에 둡니다(조사만, 원인 판정은 그 단위의 절에서).
   - §810 의 첫 컴파일 오류 줄(기록에서 읽음).
   - m68k 덮어쓰기 유무와 그 계획 번호.
   - x86·m68k 원본의 크기.
   - `vm_unix` 가 '이름 대응 227' 에 들지 않은 까닭(§796–§810 기록 grep).
3. **독립 검증** `scratch/p919/verify919.py`(프로젝트 도구를 들이지 않음):
   - 221 객체를 스스로 원본에 놓습니다. 외부 텍스트 기호의 원본 주소와 객체 안 자리에서 기준을 셈하고, 모든 외부 텍스트 기호가 한 기준에 맞는 것(엄격 219)과 기준이 여럿인 것(`kern_prot` 셋, `ip_output` 둘)을 나눕니다.
   - 덮음·겹침·빈 구간과 구간별 기호·주인을 스스로 다시 세어 기록과 맞댑니다.
   - 기록에는 엄격 배치와 예비 배치를 나눠 둡니다. 기준·차이, 없는 이름·여럿인 이름, 예비 배치 까닭을 둡니다. 입력 해시(원본, x86 객체·`run.cmd`, M2 목록, 스크립트)와 ObjC 모듈 행도 둡니다.
   - 이 기록은 주인 조사이지, 경계나 바이트 같음의 검증이 아닙니다.
4. **다음 순서**(제안, 이 절에서 정하지 않음): M5 잔여를 한 단위씩 탐침합니다(`kalloc` → `ns_timer` → `kern_xxx`·`mach_process` → `vm_unix`). 그 뒤 M4 의 시작·`locore` 구간입니다.
   - `ns_timer` 는 작은 asm 바꿈이 아닐 수 있습니다. m68k 는 콜아웃 큐를 다시 써야 했습니다(§448·§468).
   - m68k 의 `mach_process` 덮어쓰기는 `PCH`/`PCL` 문제였고, SPARC 의 실패는 `PSL_T` 입니다.
   - 보류 `kern_prot`·`ip_output` 도 기록에 함께 둡니다.

### 919.3 하지 않는 것
- 07·도구 변경, 컴파일, 반영, 집계 분모 변경, 커밋.

### 919.4 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. '221 개 모두 L1 배치로 놓임' 으로 적었습니다. L1 배치는 219 개이고, 보류한 `kern_prot`·`ip_output` 은 첫 함수 기호로 놓은 예비 배치였습니다. 엄격 배치의 덮음은 550,896 B 입니다.
2. 작은 구간 둘(24·28 B)을 '채움 조사' 로 적었습니다. 둘 다 보류 객체 행의 꼬리 코드입니다.
3. 큰 구간 203,944 B 를 M4 로만 적었습니다. `bsd/dev/sparc`·`driverkit/sparc` 의 ObjC 모듈이 섞여 있습니다.
4. 'x86 에 이름 없음' 은 'x86 G1 의 정의된 텍스트 기호(지역 포함)에 같은 이름 없음' 이 정확합니다.
5. `vm_unix` 이 빠진 까닭을 모른다고 적었습니다. §809 의 대상 고르기(x86 `contiguous` 만)에서 빠졌습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 셈 재현, 엄격 배치 219·550,896 B, 둘은 예비 배치 | python(`_cover.json` 에서 둘을 빼고 합; L1 배치 없음 셈은 앞 출력 `fallback-placed 2`) | ✅ 내 오류 1 |
| 작은 구간 둘은 `_setpgid`·`_ip_mloopback` 꼬리 | python 으로 원본 낱말 해독(`ret`/`restore` 로 끝나는 호출 꼬리) | ✅ 내 오류 2(IDA 파일 이름은 codex 인용, 판정은 바이트로) |
| 큰 구간에 ObjC 모듈 섞임 | `sparc-text-map.tsv` 367·381·399 행 열람(`kmDevice.m`·`EventSrcPCKeyboard.m`·`SPARCKernBus.m`) | ✅ 내 오류 3 |
| 마지막 구간 = SPARC ObjC 모듈 + ObjC 런타임, `sparcfb` 도우미는 미정 | 같은 파일 459·463 행 열람 | ✅ 사실 |
| 주인 맞대기는 지역 포함 정의 기호 | `_owners` 스크립트(`P.functions` 의 이름 묶음 전부) | ✅ 내 오류 4 |
| `vm_unix` 은 고르기에서 빠짐 | `m3_sparc_wide.py:82–85` 열람(`contiguous` 만), `sparc-text-objects.tsv:162`(`split`) | ✅ 내 오류 5 |
| `ns_timer` 는 큐 재작성이 필요했음, `mach_process` 의 m68k 선례는 다른 문제 | §448·§444 기록 이름(계획 색인 594·590 행 열람) | ✅ 사실(세부는 그 단위의 절에서 다시 읽음) |
| 기록·검증 범위(엄격/예비 분리, 해시, ObjC 행) | 설계 | ✅ 반영 |

### 919.5 결과(2026-11-16; 로컬만, 07 변경 없음)
내 오류(먼저):
1. §790.2 에 적힌 m68k 교훈을 쓰지 않았습니다. 레지스터 배정 문제는 대상 컴파일러의 RTL 덤프 진단이 실마리를 주었고, 소스 꼴 시도만 되풀이하지 말라는 것입니다(§785). 그런데 `kern_prot` 에서 소스 꼴 탐침만 다섯 번 되풀이했습니다(§877–§917). 보류한 `kern_prot` 을 다시 볼 때는 RTL 진단을 먼저 둡니다.
2. 여섯 단위를 x86 객체와 맞대는 첫 식이 이름을 `__` 로 자른 뒤 다시 `__` 를 붙여 찾아 하나도 맞추지 못했습니다. 바로 고쳐 다시 셌습니다.
3. 코딩 전 오류 다섯은 919.4 에 적었습니다.

- **조사 스크립트** `scratch/p919/scope.py`: 두 번 돌린 기록이 바이트째 같습니다. 기록 `09_validation/reconstruction/m5-sparc-scope-919-20261116.json` 입니다.
- **덮음**: 엄격 배치 219 개가 550,896 B, 예비 배치 둘(`kern_prot`·`ip_output`)을 넣으면 559,860 B(56.3%)입니다. 빈 구간은 11 개, 434,084 B 입니다.
- **나눔**(919.1 의 표, codex 검토 반영):
  - **M5 잔여 5 단위**(합 약 6.2 KB 의 원본 구간):
    - `kern_xxx`·`mach_process`(1,192 B, M2 행 48·49)
    - `kalloc`(1,024 B, 행 175)
    - `ns_timer`(1,584 B, 행 188)
    - `vm_unix`(2,368 B, 행 226–228; 가운데 SPARC `fu*`/`su*`)
  - **보류 객체의 꼬리 둘**(24·28 B).
  - **M4·M6**: 시작·`locore` 26,716 B(M4), `autoconf`·`_io_vm_*` 29,572 B(M6), 큰 구간 203,944 B(M4 와 SPARC ObjC 모듈이 섞임), DriverKit 106,900 B(M6), SPARC 장치 ObjC·ObjC 런타임 60,732 B(M6).
- **독립 검증** `scratch/p919/verify919.py`(출력 `verify919.out`) 8/8:
  - 입력 해시와 외부 기호 기준으로 스스로 놓기(엄격 219, 기준이 여럿인 둘).
  - 덮음·빈 구간 재현, 구간별 기호·주인 다시 세기(스스로 쓴 리틀엔디언 판독기로 x86 객체 394 개).
  - 꼬리 둘, M5 잔여 5 단위의 구간, 기록 재현.
- **한계**: 이름은 주인 후보일 뿐 경계·바이트 같음의 증명이 아닙니다. 집계 분모(221)는 바꾸지 않았습니다.
- **다음**: §920 부터 M5 잔여를 한 단위씩 탐침합니다. 첫 대상은 `kalloc` 입니다(`caddr_t` 미선언; 원본 1,024 B, x86 1,311 B).

## 920. M5-SPARC-103 — M5 잔여 첫째 `kalloc`: `caddr_t` 미선언을 푸는 세 꼴의 SPARC 탐침(코딩 전 계획, 2026-11-17; 07 변경 없음, 실기는 컴파일만)

### 920.1 사실(python·열람; `scratch/p920/_facts.out`)
- **07** `07_kernel/src/kern/kalloc.c`: 334 줄, SHA `086899b8…`, PROVENANCE 210 행(Darwin 0.1 바탕, malloc 무리는 NeXTMach). 덮어쓰기는 없습니다.
  - x86(G1)·m68k(M7) 원본과는 이 글로 맞습니다.
  - `realloc`(300–319 행)·`free`(321–332 행)는 계획 초기(2026-10-02)에 원본 바이트로 쓴 글입니다.
- **SPARC 컴파일 실패**(§811 진단 run `m3p811-d1` `04.err`): 317·331 행의 `kfree((caddr_t)sizep, *sizep)` 에서 `caddr_t` 미선언입니다.
  - 원인은 SPARC SDK 머리 `mach/sparc/vm_param.h`(실기 `/NextDeveloper/Headers` 사본, 71 줄)가 아무것도 들이지 않는 데 있습니다. x86 판은 `<sys/types.h>`, m68k 판은 `<bsd/sys/types.h>` 를 들입니다.
- **참조**: NeXTMach mk-108.1 `kern/kalloc.c` 는 31 행에서 `#import <sys/types.h>` 를 하고, `realloc`·`free` 에서 같은 `(caddr_t)` 캐스트를 씁니다(366·373 행). Darwin 0.1 판(07 의 바탕)은 그 `import` 가 없습니다.
  - `kfree` 의 선언은 `kalloc.h:62` `kfree(vm_offset_t data, …)` 입니다. x86·m68k 컴파일은 두 줄에서 'makes integer from pointer without a cast' 경고를 냅니다(x86 `s6ln-g1a/out/_log/519.err`, m68k `m7p787-cc1/out/_log/135.err`).
- **SPARC 컴파일 줄**: `m3p815-cc.cmd` 에는 없습니다(컴파일된 적 없음).
  - `m3_sparc_wide.sparc_line` 이 `m3p815-cc.cmd` 의 221 줄을 G1X 줄(`m3p809-g1x.cmd`)에서 모두 그대로 다시 냅니다(python).
  - 같은 함수로 G1X `kalloc` 줄에서 만든 줄(커널 파일, `-O2 -fno-omit-frame-pointer`)은 §811 진단 줄과 출력 이름만 다릅니다.
- **원본**: `kalloc` 행은 0xf0067f30–0xf0068330(1,024 B), M2 행 175 입니다. x86 함수 10 개의 이름이 모두 SPARC 에 있습니다(§919). x86 객체 텍스트는 1,311 B 입니다.
- 바탕 스테이지는 `m3p915-stage`(파일 = 07)입니다.

### 920.2 변형(실행 전 고정; SPARC 만, `#if\tsparc` 팔, 표지 `plan 920 (SPARC)`)
- `a01`: 07 61 행(첫 `#include`) 앞에 팔 `#import <sys/types.h>`(`#else` 없음)를 둡니다. NeXTMach mk-108.1 `kern/kalloc.c:31` 의 글입니다.
- `a02`: 317·331 행의 `(caddr_t)` 를 `(vm_offset_t)` 로(팔·`#else` 07 줄) 둡니다. `kfree` 인자 형이며, 경고가 사라질 것으로 봅니다.
- `a03`: 317·331 행의 `(caddr_t)` 를 `(char *)` 로 둡니다(경고는 x86 과 같을 것으로 봄).
- 세 꼴은 같은 코드를 낼 것으로 예상합니다. 머리 하나를 더 들이는 것(`a01`)과 캐스트만 바꾸는 것(`a02`·`a03`)의 차이를 가립니다.
- 고르는 차례는 `a01`·`a03`·`a02` 입니다. 지지된 것 가운데 앞의 것을 고르고, 둘 이상이면 반영 꼴은 사용자가 정합니다.

### 920.3 방법(새 도구 `10_tools/reconstruction/m5_sparc_kalloc.py`; §911 `m5_sparc_vtrip.py` 꼴; 앞 도구는 고치지 않음)
1. **편집**: 07 SHA·앵커(61 행 `#include <mach/machine/vm_types.h>`, 317·331 행 글)를 단정합니다. 팔 지우기 = 07, 줄 지도를 냅니다.
2. **명령**: `m3_sparc_wide.sparc_line(G1X kalloc 줄, False, 'stage/P920<vid>__L2_324__kalloc.o')` 입니다.
   - 같은 함수가 `m3p815-cc.cmd` 의 221 줄을 다시 내는지, 출력 이름만 바꾸면 §811 진단 줄(`m3p811-d1/run.cmd:6`)과 같은지를 도구가 먼저 단정합니다.
   - 기록에 `m3_sparc_wide.py`·G1X·815·d1 명령 파일의 SHA 를 둡니다.
3. **스테이지** 셋(`m3p915-stage` 사본에서 `kalloc.c` 만)과 **run** 셋 `m5p920-sparc-<vid>` 를 둡니다. 스크립트는 §911 꼴입니다(지문 기준 `m5p918/tools-post.txt`).
4. **판정**:
   - 관문:
     - 전역(07·이미지 SHA·지문).
     - run 무결성 아홉.
     - stderr: 오류가 없고, 경고는 x86 대조(`519.err`)의 두 줄을 옮긴 것과 같아야 합니다(`a02` 는 0 B 를 기대).
       - 줄 번호는 경고가 실제로 나는 줄로 셉니다. `a01` 은 07 줄이 그대로 컴파일되므로 되돌림 지도, `a03` 은 팔 안의 바뀐 줄이므로 팔 줄입니다.
       - 도구는 되돌림 지도와 실제 컴파일 줄 지도를 따로 둡니다.
     - 기호:
       - 외부 텍스트 기호 10 개 = x86 객체의 외부 텍스트 이름 = 원본 행의 외부 기호입니다.
       - x86 객체의 비텍스트 기호(자료 `_k_zone_elemsize`, 지역 `__bss` `_k_zone_name`, COMMON 셋과 크기, 미정의 14)가 모두 같은 종류·결합·크기로 있어야 합니다.
       - 아키텍처 머리에서 더해진 COMMON(m68k 에는 `_pv_head_table`·`_pv_list_zone` 이 더 있음)은 허용하고 적습니다.
       - 중복이 없어야 합니다.
   - 지지:
     - L1 사유 없는 `OBJECT_MATCH` 이면 `supported` 입니다.
     - 사유가 `__DATA,__bss: unverified` 하나뿐이면 '텍스트·데이터 지지, `__bss` 미검증' 입니다. 이때 모든 함수에 바이트·참조 차이가 없고, `MATCH_UNVERIFIED` 는 `__bss` 에 기대는 함수(x86 에서는 `_kalloc_init`)에만 허용합니다(`k_zone_name` 은 원본에 이름 없는 정적 `__bss`).
     - `__text` 는 0xf0067f30·1,024 B 입니다.
     - 함수 열의 이름·차례·크기가 원본 행의 `save` 경계와 같아야 합니다.
     - 모든 함수에 바이트·참조 차이가 없어야 합니다.
   - 지지되지 않으면 `func_report` 로 함수별 차이를 적습니다.
5. **기록** `09_validation/reconstruction/m5-sparc-kalloc-920-20261117.json` 을 두 번 만들어 바이트째 같아야 합니다.
6. **합성 시험** `test_m5_sparc_kalloc.py`(COMMON 크기 틀림, 자리 틀림, 지나치게 넓은 `__bss` 예외의 음성 시험 포함):
   - 편집 글을 시험 안에서 따로 만든 글과 맞댑니다.
   - 줄 지도·기대 stderr·명령(221 줄 재현 단정 포함)을 시험합니다.
   - 판정 갈래와 고르기를 시험합니다.
7. **독립 검증** `scratch/p920/verify920.py`:
   - 스테이지 글을 스스로 구성하고, 명령 줄을 G1X 줄에서 스스로 바꿔 만듭니다.
   - run 무결성과 원본 행(`save` 경계·외부 기호)을 봅니다.
   - 지지된 것이 있으면 §901 풀이로 `__text`·`__data` 전체를 맞대고, 없으면 구체적 차이를 보입니다.
   - 결론을 기록과 맞댑니다.

### 920.4 하지 않는 것
- 07·SDK 머리 변경(SPARC `vm_param.h` 에 `import` 를 더하는 것은 다른 객체에 영향이 있어 이 절에서 하지 않음), 반영, x86·m68k 컴파일, 링크, 커밋.

### 920.5 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. `a03` 의 경고 줄을 되돌림 지도로 셀 생각이었습니다. 경고는 팔 안의 바뀐 줄에서 나므로 실제 컴파일 줄 지도가 필요합니다.
2. '`__bss` 만 미검증' 을 지지로 넓게 적었습니다. 사유 하나뿐, 바이트·참조 차이 없음, `MATCH_UNVERIFIED` 는 `__bss` 에 기대는 함수에만 허용으로 좁혔습니다.
3. 기호 관문을 외부 텍스트 이름만으로 적었습니다. 비텍스트 기호·COMMON 크기도 봐야 합니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| `a03` 경고 줄은 팔 줄(되돌림 지도와 다름) | 설계 판단(경고는 컴파일된 줄에서 남); 줄 수는 도구가 셈 | ✅ 내 오류 1 |
| `k_zone_name` 은 정적 `__bss`, x86 도 `_kalloc_init` 만 `MATCH_UNVERIFIED` | `kalloc.c:85` 열람, `x86-kalloc.md:20–26` 열람, x86 객체 기호(python) | ✅ 내 오류 2 |
| 세 꼴은 같은 코드일 수 있으나 탐침으로만 정해짐 | 설계 | ✅ 사실 |
| 앞쪽 `#import <sys/types.h>` 는 가드로 안전 | codex 인용(`types.h:53·94`); 컴파일 결과로 확인 | ⏭️ 탐침이 판정 |
| 920.1 사실(오류 줄, 경고, 221 줄 재현, d1 줄과 같음) | `_facts.out`(내 python) | ✅ 사실 |
| 원본 1,024 B·`save` 열·크기 열 | 내 python(`_facts.out` 끝) | ✅ 사실 |
| 기호 관문을 넓힐 것(비텍스트·COMMON) | x86·m68k 객체 기호(python: m68k 에 COMMON 둘 더) | ✅ 내 오류 3, 아키텍처 COMMON 은 허용·기록 |
| 도우미 재사용 범위, 해시 기록, 음성 시험 | 설계 | ✅ 반영 |

### 920.6 관문 수정(실행 뒤, 코딩 전 계획; 2026-11-17)
내 오류(먼저): 920.5 에서 넓힌 기호 관문이 x86 의 COMMON 크기와 미정의 기호를 SPARC 에 그대로 요구했습니다. SPARC 컴파일러의 사실을 먼저 세지 않았습니다. 그래서 첫 비교(`scratch/p920/cmp1.json`, 두 번 같음)에서 세 꼴 모두 'invalid' 가 되었습니다.
- **막힌 까닭**(기록의 `symbols`):
  - COMMON `_k_zone_maxsize`·`_kalloc_map` 이 x86 4 B, SPARC 8 B 입니다.
  - 미정의 `.umul` 이 SPARC 에만 있습니다.
- 관문을 빼면 세 꼴 모두 다음과 같았습니다.
  - `__text` 1,024 B 가 0xf0067f30 에 놓이고, 10 함수 모두 바이트·참조 차이가 0 입니다.
  - L1 사유는 `__DATA,__bss: unverified` 하나이고, `_kalloc_init` 만 `MATCH_UNVERIFIED` 입니다.
  - stderr 는 기대와 같습니다.
- **사실**(python, `scratch/p920/common_survey.out`; 221 객체의 최신 SPARC 객체와 x86 G1 짝):
  - 양쪽 모두 COMMON 인 1,469 쌍 가운데 1,467 쌍은 'SPARC 크기 = x86 크기를 8 의 배수로 올린 값' 입니다. 4→8 이 910 쌍입니다.
  - 다른 둘(48→56, 396→416)은 구조체 크기가 아키텍처마다 다른 경우입니다.
  - SPARC 에만 있는 미정의 기호 가운데 점으로 시작하는 것은 `.div`·`.rem`·`.udiv`·`.umul`·`.urem` 다섯뿐입니다(SPARC 정수 곱셈·나눗셈 보조 루틴).
- **수정**(이 둘만 바꾸고, 판정·고르기는 그대로):
  - COMMON 은 x86 크기를 8 의 배수로 올린 값과 같아야 합니다.
  - SPARC 에만 있는 미정의 기호는 그 다섯 이름만 허용하고 적습니다.
  - 나머지(자료·`__bss` 지역 기호·미정의 14 의 존재, 외부 텍스트 10, 지역 텍스트 없음, 중복 없음)는 그대로입니다.
  - 음성 시험을 더합니다: 올림이 아닌 크기(4→12), 다섯 밖의 점 기호.
- **둘째 결함**(내 오류, 시험도 같은 가정): 판정이 함수의 `data_sections` 를 `'__DATA,__bss'` 같은 이름 열쇠로 읽었습니다.
  - L1 은 객체 구역 번호(`s['index']`, `l1_sparc.py:228`·`311`)를 열쇠로 둡니다. 기록에서는 `'2'`·`'3'` 입니다.
  - 고치지 않으면 관문을 고쳐도 `_kalloc_init` 은 '지지 안 됨' 이 됩니다.
  - 수정: `run_row` 가 객체 구역 목록으로 번호를 `세그먼트,구역` 이름으로 바꾼 뒤 판정에 넘깁니다. 합성 시험에 번호→이름 변환 시험을 더합니다.
- **`__data`**: SPARC 85 B(정렬 3)는 원본 0xf010faa8 의 85 B 와 바이트째 같습니다(python). x86 79 B 와의 차이는 큰 쪽 끝 정렬과 문자열 앞 채움입니다.
- run·스테이지·명령은 다시 만들지 않습니다. 같은 run 으로 새 비교를 두 번 돌려 정식 기록을 냅니다. 첫 비교 기록은 scratch 에 남깁니다.
- 첫 비교 기록은 `08_build/artifacts/m5p920/compare-before-920.6.json`(SHA `674cdc200b60c7e7ab63d425f4a4142aa818a8b9d4b903d5f4a0b962867754a8`)으로 둡니다. 고치기 전 도구 SHA 는 `44363dfc8b544804432bb178f41a7f2e067954de31a6fc9b0f4d59ddf4d7e35c` 입니다. 정식 기록에 둘을 적습니다.

| codex 주장(수정안 검토) | 내 검증 방법 | 결과 |
|---|---|---|
| COMMON `n_value` 는 크기, 올림 규칙은 이 셋에 맞음; x86 쪽만 올려 맞댈 것 | 내 survey(1,467/1,469); x86 COMMON 64·4·4(앞 python 출력), SPARC 64·8·8(`cmp1.json` `symbols`) | ✅ 사실; 한계: 같은 올림 칸 안의 C 크기 차(60·64 → 64, python)는 못 가림 |
| SPARC 에만 있는 점 기호는 다섯; `.umul` 은 `_calloc` 의 `num*size` | `kalloc.c:295–298` 열람; python: `.umul` 재배치 0x33c = `_calloc`(0x334)+8, 원본 0xf006826c `call` → 0xf0006500 = 원본 `.umul` (`scratch/p920/codex2_check.out`) | ✅ 사실(내 수정안의 '정수 곱셈·나눗셈 보조' 설명과 맞음) |
| 판정의 `data_sections` 열쇠가 번호라 관문만 고치면 모두 '지지 안 됨' | `l1_sparc.py:228`·`311` 열람, `cmp1.json` 의 `'2'`·`'3'` | ✅ 사실(내가 먼저 찾은 둘째 결함과 같음) |
| 비교만 다시 돌려도 무결성 유지; 첫 기록·도구 해시를 남길 것 | 설계 | ✅ 반영 |
| `__data` 85 B = 64 + 10 + 6  채움 + 5, 원본과 같음, 의존 함수 다섯 `ok` | python(`codex2_check.out`, 85 B 원본 대조) | ✅ 사실 |

### 920.7 결과(2026-11-17; 07 변경 없음, 실기는 컴파일만)
내 오류(먼저):
1. 기호 관문(920.5)이 x86 의 COMMON 크기와 미정의 기호를 그대로 요구했습니다. 첫 비교에서 세 꼴 모두 'invalid' 가 되었습니다. 920.6 에서 221 객체 전수 사실로 고쳤습니다.
2. 판정이 L1 의 `data_sections` 를 이름 열쇠로 읽었습니다. 실제 열쇠는 구역 번호입니다. 합성 시험도 같은 가정이라 잡지 못했습니다.
3. 독립 검증 자기시험의 설명에 `__data` +70 을 '채움' 이라 적었습니다. 실제로는 문자열 `kalloc.%d` 의 '.' 이라 고쳤습니다.

- **도구**: `10_tools/reconstruction/m5_sparc_kalloc.py` 와 `test_m5_sparc_kalloc.py`(9 시험 통과)입니다. 앞 도구는 고치지 않아 회귀는 돌리지 않았습니다.
- **실기**: run `m5p920-sparc-a01`–`a03`(스크립트 `scratch/p920/run920.sh`) 셋 모두 상태 0 입니다. 지문은 앞과 뒤가 같고, §918 뒤와 같습니다.
- **판정**(기록 `09_validation/reconstruction/m5-sparc-kalloc-920-20261117.json`, 두 번 같음; 첫 비교는 `08_build/artifacts/m5p920/compare-before-920.6.json`):
  - 세 꼴 모두 **텍스트·데이터 지지, `__bss` 미검증** 입니다.
    - `__text` 1,024 B 가 0xf0067f30 에 놓이고, 10 함수의 이름·차례·크기가 원본 `save` 경계와 같습니다. 바이트·참조 차이는 0 입니다.
    - `__data` 85 B 는 0xf010faa8 에 놓입니다.
    - L1 사유는 `__DATA,__bss: unverified` 하나이고, `_kalloc_init` 만 `MATCH_UNVERIFIED` 입니다.
  - 세 객체의 `__text`·`__data` 바이트는 서로 같습니다. 고르는 차례(920.2)로는 `a01` 입니다.
  - stderr: `a01`·`a03` 은 x86 과 같은 두 경고(줄만 옮김), `a02` 는 0 B 입니다.
- **독립 검증** `scratch/p920/verify920.py`(출력 `verify920.out`) 12/12:
  - 스테이지 글을 스스로 구성했습니다. 명령 줄은 §811 진단 줄과 출력 이름만 다릅니다.
  - run 무결성, stderr, 원본 행(`save` 열 개, 외부 기호)을 확인했습니다.
  - 기호는 스스로 쓴 리틀엔디언 판독기로 x86 과 대조했습니다(COMMON 은 8 올림, 미정의는 x86 + `.umul`).
  - 재배치를 엄격히 풀어 `__text`·`__data` 전 바이트가 원본과 같음을 보았습니다.
  - `__bss` 참조는 한 기준 0xf012f570 에 맞습니다. [B, B+256) 은 S_ZEROFILL 한 구역 안에 있고, 그 안에 이미지 기호가 없습니다.
  - 자기시험(바이트 하나를 바꾼 사본을 잡음)과 기록 재현도 확인했습니다.
- **한계**: 세 꼴이 같은 바이트를 내므로 원래 철자는 바이트로 가려지지 않습니다. `__bss` 는 반영 때 §893 꼴로 따로 판단합니다(다른 CBI 후보와의 겹침 포함).
- **다음**: 반영 꼴은 사용자가 정합니다(D232). 정한 뒤 §921 에서 반영합니다(SPARC 덮어쓰기 `07_kernel/v183.34/sparc/src/kern/kalloc.c` 를 생각함, 07 은 그대로).
- **D232**(사용자 확정, 2026-11-17): `a01`(`#import <sys/types.h>` 팔), SPARC 덮어쓰기. §921 에서 반영합니다.

## 921. M5-SPARC-104 — D232 반영: `kalloc.c` SPARC 덮어쓰기(§920 `a01`), 한 번 컴파일, `__bss` 는 §825 방법(D188 단일 참조)(코딩 전 계획, 2026-11-17; 실기는 컴파일만, 07 본 트리 불변)

### 921.1 사실(python; `scratch/p921/_facts.out`, `_bss_explore.out`)
- **07 본 파일** `07_kernel/src/kern/kalloc.c`: 334 줄, SHA `086899b8…`, PROVENANCE 210 행 `darwin01`(APSL·CMU 고지, malloc 무리는 NeXTMach `mk-108.1/kern/kalloc.c:332-376`, D013·D016·D089). 덮어쓰기는 없습니다.
  - `m3p915-stage` 에서 이 파일은 07 본 파일입니다.
- **§920 `a01` 탐침 파일** `08_build/runs/tools/m5p920-a01-stage/src/kern/kalloc.c`: 337 줄, SHA `e2b05a09…`, 표지 `plan 920 (SPARC)` 2 줄(61·63 행). 다른 'plan 92x' 글은 없습니다.
- **덮어쓰기 꼴**(시제품 `scratch/p921/_ovl.c`):
  - 탐침 파일에서 `plan 920 (SPARC)` 만 `plan 921 (SPARC)` 로 바꾼 것입니다. 337 줄, SHA `fcafd6b5…`, 표지 61·63 행.
  - 07 과의 차이는 +3/−0 입니다. 고지(Copyright·CMU·Apple)는 07 그대로입니다.
  - 팔의 `#import <sys/types.h>` 는 NeXTMach mk-108.1 `kern/kalloc.c:31` 의 글입니다(D013).
- **앞선 예**:
  - §876 `vm_resident`: 07 행이 `darwin01` 이고 SPARC 덮어쓰기도 `darwin01` 입니다. 상속한 NeXTMach 부분은 근거 칸에 D013 으로 적었습니다.
  - §912 `if_vtrip`: 07 본 파일에서 만든 SPARC 덮어쓰기, 바뀐 횟수 1 입니다.
- **`__bss` 탐색**(`a01` 객체에 `zerofill_sparc.analyse`; 근거 아님, 예측):
  - 참조는 2(HI22 지역 1·LO10 지역 1)입니다. 후보는 [0xf012f570, 0xf012f670) 이고, 일곱 항목과 `no_candidate_overlap` 이 모두 참입니다.
  - 음성 시험은 잡히지 않습니다('unique'). `split_single` 은 참이고, 결론은 **`reference-inferred-single`**(D188: SPARC 의 나뉜 단일 참조) → CODE+BSS_INFERRED 입니다.
  - §825 기록에도 같은 결론이 2 개 있습니다.
  - 앞선 후보 28 개(§915 반영 기록의 `bss_others` 27 + `tty` 후보)와 겹치지 않습니다. 이웃은 `spec_vfsops` [..,0xf012f570)·`kernel_stack` [0xf012f670,..) 이고, x86 링크 차례(L2_324 `kalloc`, L2_325 `kernel_stack`)와 맞습니다.
- **집계**:
  - `kalloc` 은 §815 의 221 단위에 없습니다(§919 의 M5 잔여 5 단위 가운데 하나). 221 집계(189/28/2/2)는 이 절로 바뀌지 않습니다.
  - 잔여 5 단위의 집계를 따로 둡니다. 이 절 뒤에는 `kalloc` = CODE+BSS_INFERRED, 나머지 넷 = 컴파일 안 됨입니다.
- **기준 스테이지** `m3p915-stage`. 지금 `SPARC_C` 33, 허용 계획 41, 관문 54 입니다.

### 921.2 방법(§912 꼴의 표지 번호 되돌림 + §915 꼴의 `__bss` 판정)
1. **07 기록**(D232 범위; PROVENANCE·MODIFICATIONS·README 는 고치기 전에 `scratch/p921/*.before921` 로 보존, DECISIONS 는 `scratch/p920/DECISIONS.md.before920`):
   - 새 파일 `07_kernel/v183.34/sparc/src/kern/kalloc.c` = `ka_build(07 본 글, 921)` 입니다. 차이 `06_reconstruction/evidence/sparc-kalloc.diff`(+3/−0)를 둡니다.
   - PROVENANCE 끝 한 행:
     - 종류는 07 행과 같은 `darwin01` 입니다.
     - 근거 칸은 07 행 글 + ', through 07_kernel/src/kern/kalloc.c (SHA-256 …); inherited malloc family from NeXTMach https://github.com/johnsonjh/NeXTMach.git f6bdb9c… mk-108.1/kern/kalloc.c:332-376 (D013); the SPARC arm line #import <sys/types.h> from mk-108.1/kern/kalloc.c:31 (D013); D016, D089, D232' 입니다(07 행은 상속 부분을 `changes` 칸에 적었으므로, 새 줄만 NeXTMach 출처로 보이지 않게 상속 부분도 적음).
     - 원 경로 칸은 07 행 글 + '; mk-108.1/kern/kalloc.c:31 (#import <sys/types.h>)' 입니다.
     - 고지 칸은 07 행 글 + '; the SPARC arm (plan 921) adds only that NeXTMach line' 입니다.
     - `changes` 칸에 계획 921 (D232)·차이·덮어쓰기 SHA, `evidence` 칸에 §920 기록과 반영 기록을 둡니다.
   - MODIFICATIONS 끝 한 행과 `v183.34/README.md` 46 행 끝 한 문장(줄 수 60 그대로)을 둡니다.
2. **`stage_sparc.py`**:
   - `SPARC_C['src/kern/kalloc.c'] = 921`, 허용 계획에 921, 머리 설명에 Plan 921 문단을 둡니다.
   - 상수 `STAGE_915`, `KA`, `KA_PROBE = '08_build/runs/tools/m5p920-a01-stage'`, `KA_MAIN_SHA`, `KA_POS = [61, 63]` 를 둡니다.
   - `ka_marks(n)`(두 줄 글)과 `ka_build(main_text, n)`(07 본 글에서 스스로 만듦; `m5_sparc_kalloc.py` 를 들이지 않음; 앵커·SHA 단정, `vk_strip` = 07)을 둡니다.
   - `ka_restore`, `ka_number_back`(표지 자리·수·글 정확히, `plan 920` 이 있으면 `None`, 그 뒤 921 → 920)을 둡니다.
   - `precheck_921`(세 항목: `m3p915-stage` 와 경로 같고 다른 파일 하나; 다시 만든 글·복원·표지; 되돌림 = §920 `a01` 탐침 파일; 출처 SPARC 덮어쓰기)를 둡니다.
   - 선택 사슬 둘 맨 앞에 `PLAN >= 921`, 관문 사슬에 `(915, STAGE_915) if PLAN >= 921`(관문 55)를 둡니다.
   - 시험 `test_kalloc_restore`·`test_precheck_921`(§912 꼴; 앞 계획 41 개 `skip`, `SPARC_C` ≤921 = 34)을 둡니다. 음성 시험은 표지 빈칸, 지시문 바꿈, 표지 더함·뺌, `plan 920` 글 끼움, 팔 본문(`#import` 줄) 바꿈입니다.
3. **스테이지** `m3p921-stage`(바뀐 횟수 1)와 **관문** 55 를 만듭니다.
4. **명령** `m5_sparc_kalloc.py adopt-cmd` → `08_build/runs/tools/m3p921-cc.cmd` 를 만듭니다. 줄은 `sparc_command('stage/V921__L2_324__kalloc.o')` 이고, 221 줄 재현과 §811 줄 단정을 거칩니다.
   - **run** `m3p921-cc` 는 `scratch/p921/run921.sh`(§920 꼴; 지문 기준 `m5p920/tools-post.txt`)로 돌립니다.
5. **비교** `m5_sparc_kalloc.py adopt-compare`(§915 꼴):
   - run 관문 아홉과 run 줄 = 만든 줄을 봅니다. stderr 는 §920 `a01` run 의 stderr(320·334 행 경고)와 같고, 기대 stderr 와도 같아야 합니다.
   - `a01` 객체와 `canon`·`obj_sig` 가 같아야 합니다(파일 같음은 기록만).
   - L1 은 NOT_MATCH 이고, 사유가 `__DATA,__bss: unverified` 하나이며 DIFF 함수가 없어야 합니다.
   - 배치는 `__text` 0xf0067f30 · `__data` 0xf010faa8 · `__bss` 0xf012f570, 텍스트 자리는 원본 `save` 자리, 함수 10, 기호 관문(920.6)입니다.
   - 스테이지(계획 921·사전 검사 셋·출처·바뀐 횟수 1), 덮어쓰기 SHA, 관문 55, `provenance_ok921`, MODIFICATIONS 1 행을 봅니다.
   - **`__bss`**:
     - `zerofill_sparc.analyse` 에 앞선 후보 28 개와의 겹침을 더해 `VF.bss_classify901` 로 판정합니다.
     - 28 개(`bss_candidates921`)는 §915 꼴로 다시 셈한 27 개(`T2.bss_candidates915`)에 `tty` 기록 후보를 더한 것입니다. 28·중복 없음을 단정하고, §915 기록의 `bss_others`+후보와 같아야 합니다.
     - 기대는 후보 [0xf012f570, 0xf012f670), `reference-inferred-single`(D188), `split_single` 참, 음성 미검출, 겹침 없음, CODE+BSS_INFERRED 입니다.
   - **집계**:
     - 221 집계는 §915 와 같은 식으로 다시 셉니다(`T2.changes_915` 꼴 + §915 기록의 changed `{}`, CBI 는 `T2.cbi_915`). 앞뒤 모두 189/28/2/2 이고, `kalloc` 열쇠가 221 열쇠에 없음을 단정합니다.
     - 잔여 집계 `residue_921` 은 다섯 단위 가운데 `kalloc` 만 CODE+BSS_INFERRED 입니다(분류가 그렇고 L1 이 NOT_MATCH 일 때만).
   - 기록 `m5-sparc-kalloc-adopt-20261117.json` 을 두 번 만들어 바이트째 같아야 합니다.
6. **합성 시험** `test_m5_sparc_kalloc.py` 에 `bss_candidates921`·`residue_921`·`provenance_ok921` 를 더합니다. `provenance_ok921` 은 일곱 칸을 정확히 봅니다.
7. **회귀** 73 개(§915 의 68 + §915 반영·§916·§917·§918·§920)를 돌립니다.
   - 정규화는 앞 꼴(`tools`·`plan903/905/907.tools`)입니다. §920 기록은 `m5_sparc_kalloc.py` 가 바뀌므로 `tools` 만 다를 것입니다.
   - 앞 검증기 예상(반영 전 기준 `scratch/p921/verifiers-before.txt`):
     - 바뀜: 811 은 검사 77·BAD 26 → 78·27('프로젝트 글만' 하나 더), 920 은 12/12 → 11/12('SPARC 덮어쓰기 없음' 항목).
     - 그대로: 그 밖의 검증기(지금 값 그대로).
8. **독립 검증** `scratch/p921/verify921.py`(§912·§915 검증기 꼴 + §920 의 풀이):
   - 덮어쓰기 스스로 구성, 팔 지우기 = 07, 되돌림 = 탐침, 차이 재생성.
   - 스테이지(바뀐 횟수 1)·관문 55, run 아홉, 지문, `a01` 과 서명 같음.
   - `__text`·`__data` 전체와 `__bss` 참조 기준 하나를 원본과 맞대고, 영 채움 절 안에 드는지, 앞선 후보 28 개와 겹치지 않는지를 스스로 봅니다.
   - D188 의 조건을 스스로 봅니다: `__bss` 참조가 HI22 하나·LO10 하나(scattered·pc 상대 아님, 길이 2), 첫 LO10 아래 10 비트를 +4 한 음성 풀이가 불일치가 아님(후보만 4 B 밀림), 다른 배치 검사 모두 참.
   - 221 집계 189/28/2/2 불변과 잔여 1/5 를 스스로 셉니다.
   - 기록 넷을 시간 무관 꼴로 보고, 앞 검증기를 돌리고, 결과 기록과 맞댑니다. 자체 시험을 둡니다.

### 921.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, SDK 머리 변경, 링크, x86·m68k 컴파일, 다른 잔여 단위, 커밋. 앞 검증기의 시간 의존 검사는 고치지 않고(앞 기록 불변) 결과에 적습니다.

### 921.4 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. PROVENANCE 근거 칸에 새 `#import` 줄만 NeXTMach 출처로 적으려 했습니다. 07 행은 상속한 malloc 무리(`:332-376`)를 `changes` 칸에만 적었습니다. 그래서 새 행에서는 상속 부분도 근거 칸에 적습니다.
2. 독립 검증이 `__bss` 기준·영 채움 절·겹침만 보고, D188 의 조건(참조 종류·표지, 음성 풀이 미검출)을 스스로 보지 않게 적었습니다.
3. 앞 검증기 예상을 '921.4 에 적음' 으로 비워 두었습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 921.1 사실(SHA·줄 수·표지·+3/−0·28 후보·이웃) | `_facts.out`(내 python) | ✅ 사실 |
| D188 로 CBI; 단일 참조 앞선 예는 §825 의 `xdr`·`generalFuncs`(개별 반영 기록에는 없음) | `m5_sparc_vnpager.py:237–247` 열람; python 으로 `m5-sparc-zerofill-20261114.json` 을 훑어 objects[0] `xdr`·[19] `generalFuncs`; 반영 기록 일곱은 모두 `reference-inferred`(내 python) | ✅ 사실(921.1 의 '앞선 예' 를 이렇게 좁힘) |
| 음성 시험은 제약 풀이의 불일치로만 정함 | `RECONSTRUCTION_PLAN-818-841.md:984` 열람 | ✅ 사실 |
| 221 집계 그대로, 잔여 집계 따로; 최신 객체 목록은 명시 목록이라 새 run 에 흔들리지 않음 | `m5_sparc_minimon.py:44–50`(CBI ⊆ 221)·`:67–75` 열람; `scratch/p919/scope.py:15`·`verify919_body.py:19` 의 명시 목록 | ✅ 사실 |
| `darwin01` 이 맞고, 상속 malloc 무리 출처도 새 행에 | PROVENANCE 210 행(내 awk 출력: 6 칸에 `:332-376`), `kalloc.c:262–266` 열람 | ✅ 내 오류 1 |
| `stage_sparc.py` 고칠 자리(머리 설명·`SPARC_C`·KA·1824–1825·2739·2927), 33→34·41→42·54→55, 관문 이름 `sparc915`, 시험 58→60 | 위 grep 출력과 `sed -n 2700,2760p`; 시험 수 grep(58·9) | ✅ 사실(줄은 편집 때 다시 찾음) |
| 앞 검증기 예상(811 78/27, 920 11/12, 나머지 그대로) | 반영 전 기준 실행 `verifiers-before.txt`, verify811 BAD 26·OK 51(grep) | ✅ 지금 값 사실; 반영 뒤 값은 결과로 |
| 회귀 73 의 다섯 명령과 §918 의 probe3 곁 기록 | `m5_sparc_kprot5.py:146–150` 열람 | ✅ 사실(codex 가 돌렸다는 73/73 은 근거로 쓰지 않음, 내가 돌림) |
| 독립 검증이 D188 조건을 스스로 볼 것 | `zerofill_sparc.py:92–106` 열람 | ✅ 내 오류 2 |

### 921.5 결과(2026-11-17; 실기는 컴파일만, 07 본 트리 불변)
내 오류(먼저):
1. 앞 검증기의 '반영 전' 기준 실행(`scratch/p921/run_verifiers.sh before`)이 배경에서 도는 사이에 `stage_sparc.py`·07 기록을 고쳤습니다. 911 까지의 결과는 고치기 전이라 쓸 수 있지만, 912 이후는 깨끗한 기준이 아닙니다. 그 실행은 멈췄고(`verifiers-before.txt` 는 911 까지), 반영 전 값은 각 절 결과 절에 적힌 값으로 대신했습니다.
2. 독립 검증의 첫 실행(`verify921.out.run1`, 16/18)에서 제 검사 두 개가 틀렸습니다(대상은 맞음).
   - 고지 낱말 수를 07 과 같다고 요구했는데, 새 표지 줄에 'NeXTMach' 이 있어 하나 많은 것이 맞습니다.
   - verify920 의 실패 줄을 `FAIL` 로 시작하는 줄로 세어 끝의 요약 줄까지 셌습니다.
   - 둘을 고쳐 다시 돌렸습니다.
3. 코딩 전 오류 셋은 921.4 에 적었습니다.

- **07 기록**:
  - 새 파일 `07_kernel/v183.34/sparc/src/kern/kalloc.c`(337 줄, SHA `fcafd6b5…`, 표지 2 줄)와 차이 `06_reconstruction/evidence/sparc-kalloc.diff`(+3/−0).
  - PROVENANCE 1,331 줄(`darwin01`; 상속 malloc 무리 `:332-376` 과 팔 줄 `:31` 의 NeXTMach 출처, D013·D016·D089·D232), MODIFICATIONS 866 줄, `v183.34/README.md` 46 행(60 줄 그대로).
  - 07 본 트리는 변경 0 입니다.
- **도구**:
  - `stage_sparc.py --plan 921`: `SPARC_C` 34, 허용 계획 42, 관문 55. `ka_marks`·`ka_build`·`ka_restore`·`ka_number_back`·`precheck_921` 을 더했습니다. 시험 60/60.
  - `m5_sparc_kalloc.py` `adopt-cmd`·`adopt-compare`(`bss_candidates921`·`residue_921`·`provenance_row921`/`provenance_ok921`). 시험 12/12. §920 탐침 부분은 그대로입니다.
- **스테이지·관문**: `m3p921-stage`(891 파일, 사전 검사 3/3, 이 파일 바뀐 횟수 1), 관문 55 개 모두 참(`sparc915` 포함).
- **run** `m3p921-cc`: 지문은 앞뒤가 같고 §920 post 와도 같습니다. 상태 `00 0` 입니다. stderr 는 §920 `a01` run 과 같습니다(320·334 행 경고 둘). 객체는 `a01` 객체와 바이트째 같습니다.
- **판정**:
  - L1 은 NOT_MATCH 이고, 사유는 `__DATA,__bss: unverified` 하나뿐입니다(`_kalloc_init` 만 `MATCH_UNVERIFIED`, DIFF 없음). 배치는 `__text` 0xf0067f30 · `__data` 0xf010faa8 · `__bss` 0xf012f570 입니다.
  - `__bss`(§825 방법):
    - 참조는 HI22·LO10 한 쌍이고, 후보는 [0xf012f570, 0xf012f670) 입니다.
    - 음성 시험은 잡히지 않습니다(단일 참조). 결론은 `reference-inferred-single`(D188)입니다.
    - 앞선 후보 28 개와 겹치지 않습니다(이웃 `spec_vfsops`·`kernel_stack`).
  - 분류는 **CODE+BSS_INFERRED** 입니다.
- **집계**: 221 집계는 그대로 189/28/2/2 입니다. M5 잔여 5 단위 장부를 새로 두었고, `kalloc` = CODE+BSS_INFERRED, 나머지 넷은 컴파일 안 됨(1/5)입니다. 기록 `09_validation/reconstruction/m5-sparc-kalloc-adopt-20261117.json`(비교기 두 번 바이트째 같음).
- **회귀**: `scratch/p921/regress.py` 로 앞 비교 기록 73 개를 돌렸고, 모두 `tools` 밖에서 같습니다(`ALL True 73`).
- **앞 검증기**(반영 뒤, verify921 안에서 돌림):
  - 바뀜: 811 은 검사 78·BAD 27(새 파일의 '프로젝트 글만' 하나), 920 은 11/12('덮어쓰기 없음' 항목) 로 예측과 같습니다.
  - 그대로: 893·899·901·904·906·908·910·915–919 통과. 903 11/12, 905·907·909 10/11, 911 12/14, 912 17/18, 913 10/11, 914 10/12 는 앞 결과 그대로입니다.
- **독립 검증** `scratch/p921/verify921.py`(출력 `verify921.out`) **18/18**(첫 실행 16/18 은 내 오류 2):
  - 덮어쓰기 글을 스스로 구성했습니다(팔 줄 = NeXTMach 31 행을 직접 읽음, 팔 지우기 = 07, 번호 되돌림 = 탐침). 고지 낱말 수는 07 과 같고 'NeXTMach' 만 새 표지 줄 때문에 하나 많습니다. 차이를 다시 만들어 맞댔습니다.
  - 스테이지·관문 55·지문·run 항목, stderr 를 확인했습니다. 객체는 `a01` 과 바이트·기호가 같습니다.
  - §901 풀이로 `__text`·`__data` 전체를 원본과 맞댔습니다.
  - D188 조건(참조 종류·표지·범위, 정렬, 영 채움 절, 기호 없음, 음성 풀이가 B+4 로 풀림)을 스스로 보았습니다. 앞선 후보 28 개와 겹치지 않고, 221 집계 불변·잔여 장부도 확인했습니다.
  - PROVENANCE·MODIFICATIONS·README·DECISIONS 를 시간 무관 꼴로 보고, 기록 재현과 자체 시험을 거쳐 앞 검증기 22 개를 돌려 예측과 맞댔습니다.
- **한계**:
  - x86·m68k 는 컴파일하지 않았습니다(관문이 스테이지 불변을 보임). 링크도 하지 않았습니다.
  - `__bss` 자리는 단일 참조에서 추론한 것입니다.
  - `#import` 철자는 NeXTMach 글이 근거이고, 바이트로 정해진 것은 아닙니다.
- **다음**: M5 잔여 둘째 `ns_timer`(i386 `divl` 인라인 asm; m68k 덮어쓰기가 있음)를 탐침합니다.

## 922. M5-SPARC-104 — M5 잔여 둘째 `ns_timer`: i386 `divl` 인라인 asm 을 C 64비트 나눗셈으로 바꾸는 세 꼴의 SPARC 탐침(코딩 전 계획, 2026-11-17; 07 변경 없음, 실기는 컴파일만)

### 922.1 사실(python·열람; `scratch/p922/_facts.out`, `_orig_listing.out`)
- **07** `07_kernel/src/kern/ns_timer.c`: 245 줄, SHA `b91a4133…`, 프로젝트 작성(D024, x86 원본 바이트에서 씀).
  - `ns_div`(31–51 행)·`ns_div_val`(136–154 행)은 i386 `divl` 인라인 asm 입니다.
  - m68k 덮어쓰기(`v183.34/m68k/src/kern/ns_timer.c`, 497 줄)는 68020 나눗셈과 콜아웃 큐(§468·§469)를 더합니다.
  - SPARC·공통 덮어쓰기는 없습니다. 스테이지 `m3p921-stage` 의 파일은 07 과 같습니다.
- **SPARC 컴파일 실패**(§811 진단 run `m3p811-d1`, `stage/_log/05.err`): 45·49·149·152 행에서 'inconsistent operand constraints in an `asm`' 가 납니다. 이것이 오류의 전부입니다.
- **SPARC 컴파일 줄**: G1X `ns_timer` 줄에서 `m3_sparc_wide.sparc_line` 으로 만든 줄은 §811 진단 줄(`m3p811-d1/run.cmd`, 출력 `S811__L2_338__ns_timer.o`)과 같습니다(python). 옵션은 `-g -O2 -fno-omit-frame-pointer -fwritable-strings` 입니다.
- **x86 대조**: `s6ln-g1a/out/L2_338__ns_timer.o`(입력의 `ns_timer.c` = 07 SHA), stderr `547.err` 는 0 B 입니다.
  - 절은 `__text` 1,633 · `__bss` 8 · `__data` 8 입니다.
  - 지역 기호 `_last.118`(`__bss`), `_last_time.125`(`__data`)가 있습니다.
  - COMMON 은 `_ns_per_tick` 8 · `_master_cpu` 4 입니다.
  - 미정의 11 개: `_calloutDispatchDelayed`·`_calloutRemove`·`_clock_value`·`_hardclock_init`·`_hz`·`_set_clock`·`_sleep`·`_splnet`·`_splusclock`·`_splx`·`_wakeup`.
- **원본** 0xf006e0e4–0xf006e714(1,584 B):
  - 함수 17 개가 x86 객체와 같은 이름·차례입니다. 크기는 64·48·32·24·72·104·200·88·44·100·120·364·184·28·44·44·24 입니다(합 1,584).
  - 앞 기호는 0xf006dff8, 뒤 기호는 0xf006e82c 입니다. 0xf006e714 부터는 다른 객체의 글입니다(§919 표의 구간 끝).
- **원본의 나눗셈**: `__udivdi3`(0xf0005df0)·`__umoddi3`(0xf0005dc8)를 부릅니다.
  - `ns_time_to_timeval`·`ns_time_to_tsval`·`get_calendar_time_value` 는 `__udivdi3`(몫을 스택의 값에 저장) 다음에 `__umoddi3` 를 부릅니다. 둘째 부름도 처음 값(레지스터)을 씁니다.
  - `sched_usec_elapsed` 는 `__udivdi3` 하나이고, 몫의 아래 낱말을 돌려줍니다.
  - `tv_usec /= 1000`·`NSEC_PER_SEC / hz` 는 `.div` 입니다. `ticks_to_ns_time` 은 `__muldi3` 입니다.
- **원본의 `ns_sleep`**: `ns_timeout` 에 pri 1(`mov 0x1,%o4`)을 넘깁니다. 07(x86)은 0 이고, m68k 덮어쓰기는 `CALLOUT_PRI_SOFTINT1` 입니다(Darwin 0.1 `kern/ns_timer.c:110` 표지, D061 선례).
  - `CALLOUT_PRI_SOFTINT1` 은 `bsd/sys/callout.h:56`(= 1)에 있습니다. `kernserv/clock_timer.h:14` 가 그 머리를 들이므로, SPARC 에서도 보입니다.
- **원본의 다른 부름**: 별칭으로 x86 과 같습니다. `_spl6` = `_splusclock`(0xf0096b88), `_spln` = `_splx`(0xf0096d24)이고, 그 밖의 부름은 x86 이름과 같습니다.
- **자료**:
  - `microtime` 의 `last_time` 은 `__data` 0xf0110058 입니다.
  - `sched_usec_elapsed` 의 `last` 는 `__bss` 0xf012f920 입니다(원본에 이름 없음).
  - `_ns_per_tick` 은 `__common` 0xf013c288 입니다.
- **221 객체의 기호 조사**(python, `m3p815-cc` 와 x86 대조 221 쌍):
  - `_splx`(59)·`_splnet`(18)은 두 쪽 객체에 같은 수로 있습니다. `_splusclock` 은 두 쪽 모두 0 이고, SPARC 머리 `kernserv/sparc/spl.h:26` 이 선언합니다(`scratch/p922/_codex_check.out`).
  - 지역 정적 기호의 끝 수(`.<수>`)는 221 쌍 가운데 41 쌍에서 다릅니다(예: `sys_generic` `_flags.40`/`_flags.112`).
  - `__udivdi3`·`__umoddi3`·`__muldi3` 는 221 에 나오지 않습니다(SPARC 에만 있는 이름은 `.div` 무리·`_simple_lock_try`·`_memcpy` 들).
- **참조 글**: Darwin 0.1 `machdep/ppc/longlong.h:42–59` 의 `llp_div_l`·`ll_div_l` 은 C 나눗셈입니다.
  - `copy = *ll; *ll = copy / divisor; *remain = (unsigned int) (copy % divisor);`
  - `return (unsigned int) (ll / divisor);`
  - 그 머리 HISTORY 는 NeXT 의 68K·hppa 판을 적습니다. NeXTMach mk-108.1 에는 이 머리가 없습니다(`01_resources`·`07_kernel` 전수 grep `llp_div`: Darwin 0.1 의 `kern/ns_timer.c`·`machdep/{i386,ppc}/longlong.h` 셋뿐).

### 922.2 변형(실행 전 고정; SPARC 만, `#if\tsparc` 팔, 표지 `plan 922 (SPARC)`)
세 꼴 모두 같은 세 무리를 둡니다. 각 무리는 팔(SPARC 글), `#else`(07 줄 그대로), `#endif` 로 이루어집니다.
1. `ns_div`(07 31–51 행 전체).
2. `ns_div_val`(07 136–154 행 전체).
3. `ns_sleep` 의 `ns_timeout(...)` 한 줄(07 93 행). 팔은 m68k 덮어쓰기와 같은 줄 `CALLOUT_PRI_SOFTINT1` 입니다.

표지: `#if`·`#else`·`#endif` 줄은 모두 `plan 922 (SPARC)` 입니다. 팔 안의 pri 줄 끝 주석만 `plan 922 (Darwin): Darwin 0.1 kern/ns_timer.c:110` 입니다(m68k `ns_timer.c:318–322` 꼴, Darwin 주석은 319 행). 팔 안의 Darwin 글(`a01` 의 세 줄)에도 같은 Darwin 표지를 줄 끝에 둡니다.

`ns_div` 머리(K&R 인자 선언)는 07 과 같고, 몸만 다릅니다. `ns_div_val` 몸은 세 꼴 모두 `return (unsigned int) (ll / divisor);` 입니다.
- `a01`(Darwin ppc `llp_div_l` 꼴): `unsigned long long copy = *ll;` 다음 `*ll = copy / divisor;`, 그다음 `*remain = (unsigned int) (copy % divisor);` 입니다.
- `a02`(프로젝트 작성, 나머지 먼저): `*remain = *ll % divisor;` 다음 `*ll /= divisor;` 입니다. 원본 부름 차례(`__udivdi3` 먼저)와 다를 것으로 예상하며, 차례를 가르는 대조입니다.
- `a03`(프로젝트 작성, 몫 임시): `ns_time_t quo = *ll / divisor;` 다음 `*remain = *ll % divisor;`, 그다음 `*ll = quo;` 입니다.

고르는 차례는 `a01`·`a03`·`a02` 입니다. 지지된 것 가운데 앞의 것을 고르고, 둘 이상이면 반영 꼴은 사용자가 정합니다. 탐침 파일에는 Darwin 고지를 넣지 않습니다(§871 선례; 반영 때 넣습니다).

### 922.3 방법(새 도구 `10_tools/reconstruction/m5_sparc_nstimer.py`; §920 `m5_sparc_kalloc.py` 꼴; 앞 도구는 고치지 않음)
1. **편집**:
   - 07 SHA·줄 수·앵커(31·51·136·154·93 행 글, `sparc`·`plan 92` 없음)를 단정합니다.
   - 팔을 지우면 07 이 되어야 합니다(`m5_sparc_vmkern.strip_arms`).
   - 되돌림 지도와 실제 컴파일 줄 지도를 냅니다.
2. **명령**:
   - 줄은 `m3_sparc_wide.sparc_line(G1X ns_timer 줄, False, 'stage/P922<vid>__L2_338__ns_timer.o')` 로 만듭니다.
   - 도구는 먼저 두 가지를 단정합니다. 같은 함수가 `m3p815-cc.cmd` 의 221 줄을 다시 내야 하고, 출력 이름만 바꾸면 §811 진단 줄과 같아야 합니다.
3. **스테이지와 run**:
   - 스테이지 셋은 `m3p921-stage` 사본에서 `ns_timer.c` 만 바꿉니다.
   - run 셋은 `m5p922-sparc-<vid>` 입니다.
   - 스크립트는 §920 꼴이고, 지문 기준은 `m3p921/tools-post.txt` 입니다.
4. **판정**(§920.6 의 관문 규칙에 더하는 것만 적습니다):
   - stderr: 0 B 를 기대합니다(x86 `547.err` 0 B).
   - 기호:
     - 외부 텍스트 17 개는 x86 객체의 이름 = 원본 이름입니다.
     - 비텍스트 기호 집합은 x86 의 것과 다음 셋만 빼고 같아야 합니다(종류·결합·절·값을 맞댐). 그 밖에 더해지거나 빠진 기호는 없어야 합니다. 더해진 COMMON 도 허용하지 않습니다(§920 의 넓은 허용을 물려받지 않음).
       - COMMON 크기는 8 의 배수로 올려 맞댑니다(§920.6; C 형 크기의 증명은 아님).
       - 끝 수를 떼는 것은 지역 `_last.<수>`(`__bss`, 값 0)·`_last_time.<수>`(`__data`, 값 0) 둘에만 합니다. 뗀 앞뒤 모두 이름이 겹치지 않아야 하고, 실제 이름은 적습니다.
       - 더해진 기호는 정확히 `.div`·`__udivdi3`·`__umoddi3`·`__muldi3` 넷이고, 넷 모두 외부·값 0 의 `UNDF` 여야 합니다. 넷 모두 원본 구간이 부르는 이름이어야 합니다(이미지에서 셈).
     - 중복은 없어야 합니다.
     - 절 크기는 `__text` 1,584 · `__data` 8 · `__bss` 8 이어야 합니다.
   - 지지:
     - L1 사유 없는 `OBJECT_MATCH` 이면 `supported` 입니다.
     - 사유가 `__DATA,__bss: unverified` 하나뿐이면 '텍스트·데이터 지지, `__bss` 미검증' 입니다. 이때 모든 함수에 바이트·참조 차이가 없어야 하고, `MATCH_UNVERIFIED` 는 `__bss` 에 기대는 함수에만 허용합니다(예상: `_sched_usec_elapsed`).
     - 배치는 `__text` 0xf006e0e4 · `__data` 0xf0110058 · `__bss` 0xf012f920 이어야 합니다. 함수 이름·차례·크기는 922.1 의 열입니다.
     - `_microtime`(`__data` 의 `last_time`)은 예외 없이 `MATCH` 여야 합니다.
   - 지지되지 않으면 `func_report` 로 함수별 차이를 적습니다.
5. **기록**: `09_validation/reconstruction/m5-sparc-nstimer-922-20261117.json` 을 두 번 만들어 바이트째 같아야 합니다.
6. **합성 시험** `test_m5_sparc_nstimer.py`:
   - 편집 글을 시험 안에서 따로 만든 글과 맞댑니다.
   - 지도·기대 stderr·명령을 시험합니다.
   - 기호 관문의 음성 시험을 둡니다. 더해진 미정의가 하나 많거나 적을 때, 더해진 것이 외부가 아니거나 값이 0 이 아닐 때, 더해진 COMMON 이 있을 때, COMMON 크기가 틀릴 때, 지역 기호의 절·값이 틀릴 때, 끝 수를 뗀 뒤 이름이 겹칠 때입니다.
   - 판정의 음성 시험: 절 크기 틀림, 배치 틀림, `__bss` 예외를 다른 함수(`_microtime`)에 줄 때입니다. 절 번호→이름 변환(§920.6)도 시험합니다.
   - 판정 갈래와 고르기를 시험합니다.
7. **독립 검증** `scratch/p922/verify922.py`(프로젝트 도구를 들이지 않음):
   - 스테이지 글을 스스로 구성하고, 명령 줄을 G1X 줄에서 스스로 바꿔 만듭니다.
   - run 무결성과 원본 행(이름·크기·부름 대상)을 봅니다.
   - 지지된 것이 있으면 §901 풀이로 `__text`·`__data` 전체를 맞대고, 없으면 구체적 차이를 보입니다.
   - 결론을 기록과 맞댑니다.
   - 자체 시험: 객체 사본의 `__text`·`__data` 에서 한 비트를 뒤집으면 그 낱말만 다르게 나와야 합니다(§920 꼴).
8. **run 스크립트**는 컴파일 실패(`collect-fail-ok`)와 수집·기반 실패를 가릅니다(§920 꼴). 기록에는 명령·도구·이미지·x86 대조 객체·스테이지 매니페스트·지문의 SHA 를 둡니다.

### 922.4 하지 않는 것
- 07·m68k 덮어쓰기·SDK 머리 변경, 반영, x86·m68k 컴파일, 링크, 커밋.
- 콜아웃 큐(m68k §468)는 SPARC 원본에 없습니다. 원본은 `_calloutDispatchDelayed`·`_calloutRemove` 를 부르고 `ns_callout` 무리 이름이 없습니다(python). 그래서 다루지 않습니다.

### 922.5 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. 922.1 에 '`_splusclock` 은 SPARC 객체에도 그대로 있다' 고 적었습니다. 제 조사는 두 쪽의 차집합만 셌으므로 그렇게 말할 수 없습니다. 다시 세니 두 쪽 모두 0 이었습니다. 문장을 실제 수로 고쳤습니다.
2. pri 줄의 표지를 `plan 922 (Darwin)` 하나로 적어, `#if` 줄까지 Darwin 표지인 것처럼 읽혔습니다. 그러면 `strip_arms` 가 그 팔을 지우지 못합니다. `#if`·`#else`·`#endif` 는 SPARC 표지로, 줄 끝 주석만 Darwin 표지로 나눠 적었습니다.
3. 기호 관문을 넓게 적었습니다.
   - 끝 수 떼기를 모든 지역 기호에 했고, 뗀 뒤 겹침을 보지 않았습니다.
   - 더해진 기호의 결합·값을 보지 않았습니다.
   - 더해진 COMMON 을 막지 않았습니다.
   - 셋을 좁혔습니다.
4. 판정에서 `__data`·`__bss` 의 크기와 배치를 고정하지 않았습니다. 두 절 모두 8 B 이고, 배치는 0xf0110058·0xf012f920 으로 고정했습니다. `_microtime` 에는 예외를 주지 않습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| `_splusclock` 이 SPARC 조사에 있다는 922.1 문장은 틀림, 차집합은 출현을 보이지 못함 | `scratch/p922/codex_check.py`(221 쌍 전수): `_splusclock` sparc {} x86 {}, `_splx` 59/59, `_splnet` 18/18; `survey_undef.py:20–21` 이 차집합만 셈을 열람 | ✅ 내 오류 1 |
| `_splusclock` 은 SPARC `spl.h:26` 이 선언 | `m3p921-stage/src/kernserv/sparc/spl.h:26` 열람(`extern int splusclock(void);`); 원본 0xf0096b88 별칭에 `_splusclock`(`_aliases.out`) | ✅ 사실 |
| 그 밖의 크기·경계·pri·별칭·자료 주소는 맞음 | 내 python(`_funcs.out`·`_aliases.out`·`_orig_listing.out` 58 행 `mov 0x1,%o4`) | ✅ 사실(내 출력으로 확인) |
| `a01` 이 원본 차례를 가장 곧게 나타냄(listing:75) | `_orig_listing.out:73–77` 열람: `__udivdi3` 부름, 지연 칸 `std %i0`, 다음 `std %o0`(몫 저장) | ✅ 사실 |
| 세 꼴은 다 덮지 못하며, 모두 지지되지 않아도 C 나눗셈이 부정되는 것은 아님 | 설계 판단 | ✅ 받음(결과 절에서 그렇게 적음) |
| 다른 함수에 더 바꿀 것은 없어 보임(자리 이동·더하기 사슬 재구성) | codex 의 계산은 검증하지 않음 | ⏭️ 컴파일이 판정(문서에 옮기지 않음) |
| 끝 수 떼기는 `_last`·`_last_time` 에만, 앞뒤 겹침 금지, 종류·결합·절·값 맞대기, 더해진 넷은 외부·값 0 `UNDF` | 221 쌍 조사: 지역 끝 수가 41 쌍에서 다름(`_codex_check.out`), 그래서 떼기는 필요하되 좁혀야 함; x86 기호 열(`_facts2.out`) | ✅ 내 오류 3 |
| §920 관문은 더해진 COMMON 을 넓게 허용함 | `m5_sparc_kalloc.py:113` 열람(`all(k == 'COMMON' or ...)`) | ✅ 사실, 이 절은 물려받지 않음 |
| `last` 는 참조 추론, `last_time` 은 맞댐 가능, 크기·배치를 고정할 것 | `l1_sparc.py:236–243` 열람(영 채움은 비교 불가·`placement-only`/`unverified`); §920 기록의 `placements` 에 `__bss` 가 나옴(python) | ✅ 내 오류 4 |
| 표지를 SPARC(감쌈)·Darwin(안 줄)으로 나눌 것 | m68k `ns_timer.c:318–322` 열람; `m5_sparc_vmkern.py:56–68` 열람(표지 있는 줄만 팔로 셈) | ✅ 내 오류 2 |
| 음성 시험·절 번호 변환 시험, 독립 검증의 비트 뒤집기 자체 시험, 스크립트의 실패 갈래, SHA 기록 | `verify920.py:372–376` 열람(비트 뒤집기); `run920.sh:22–27` 열람(`collect-fail-ok`); `m5_sparc_kalloc.py:289–298` 열람(SHA 기록) | ✅ 반영(922.3 6–8) |

### 922.6 고침(첫 비교 뒤, 2026-11-17; 판정 코드의 내 오류)
- **사실**:
  - 첫 비교(`08_build/artifacts/m5p922/compare-before-922.6.json`, SHA `722b4c24…`; 두 번 바이트째 같음)에서 세 꼴 모두 '지지 안 됨' 이었습니다.
  - `a01` 은 다른 조건을 모두 채웠습니다. 함수 17 개가 바이트·참조 차이 0 이고, `_sched_usec_elapsed` 만 `MATCH_UNVERIFIED`(`__bss` 만)입니다. L1 사유는 `__DATA,__bss: unverified` 하나이고, 배치는 922.3 의 셋과 같으며, 기호 관문도 참입니다.
  - '지지 안 됨' 이 된 원인은 절 목록 비교입니다. 도구의 `SECTIONS` 를 `__text`·`__data`·`__bss` 차례로 적었는데, 객체의 절 차례는 `__text`·`__bss`·`__data` 입니다.
  - x86 대조 객체 `L2_338__ns_timer.o` 도 같은 차례(`__text` 1,633 · `__bss` 8 · `__data` 8)입니다(python, `macho_obj`). 절 차례는 객체마다 다릅니다. §921 `kalloc` 객체는 `__text`·`__data`·`__bss` 입니다.
  - 계획 922.3 은 절 크기만 적었고 차례는 정하지 않았습니다. 차례를 만든 것은 제 코드입니다.
  - `a02`(`__text` 1,532 B)·`a03`(1,592 B)는 크기부터 원본(1,584 B)과 다릅니다. 고침 뒤에도 '지지 안 됨' 일 것입니다.
- **고침**:
  - `SECTIONS` 를 x86 대조 객체의 차례(`__text` 1,584 · `__bss` 8 · `__data` 8)로 둡니다.
  - 차례와 크기는 그대로 목록째 맞댑니다.
  - 시험에 단정을 하나 더합니다. `SECTIONS` 의 절 이름 차례가 x86 대조 객체의 차례와 같아야 합니다.
  - 판정을 네 곳 조입니다(codex 지적, 아래 표). 지금 결과는 바뀌지 않습니다.
    - `__bss` 예외는 값이 정확히 `'unverified'` 일 때만 줍니다(`'fail'` 은 받지 않음).
    - `MATCH` 함수의 자료 의존 값은 모두 `'ok'` 여야 합니다.
    - 함수 범위는 길이만이 아니라 끝점까지 922.1 의 누적 자리와 같아야 합니다.
    - L1 판정과 사유가 맞물려야 합니다. 사유가 없으면 `OBJECT_MATCH`, `__bss` 사유 하나면 `NOT_MATCH` 입니다.
  - 각 조임에 음성 시험을 하나씩 더합니다.
  - 그 밖의 판정·관문은 바꾸지 않습니다.
- **기록**:
  - 새 기록에 첫 비교의 경로·SHA 와 고치기 전 도구 SHA(`4602522b…`, `scratch/p922/m5_sparc_nstimer.py.before9226`)를 둡니다.
  - 고친 비교기를 두 번 돌려 바이트째 같아야 합니다.

#### 922.6 교차검토(codex, 고치기 전) 판정
내 오류(먼저):
1. 절 차례를 객체에서 읽지 않고 적었고, 시험도 그 상수를 그대로 써서 잡지 못했습니다.
2. §920 의 판정 꼴을 그대로 옮기면서 넓은 곳 넷을 남겼습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| `a01` 이 진 조건은 절 차례 하나뿐 | 첫 기록으로 `judge` 를 다시 셈(python, `scratch/p922/_amend_check.out`): 기록 그대로는 '지지 안 됨', 차례만 고치면 '텍스트·데이터 지지, `__bss` 미검증'; `text_places`·`placements` 참 | ✅ 사실 |
| x86 대조 객체와 탐침 객체는 모두 `__text`·`__bss`·`__data` | `macho_obj` 로 직접 읽음(x86 1,633/8/8, `a01` 1,584/8/8; `kalloc` 객체는 `__text`·`__data`·`__bss`) | ✅ 사실 |
| 시험이 `V.SECTIONS` 를 베껴서 못 잡음(시험 64 행; 실제 정의는 63–64 행) | `test_m5_sparc_nstimer.py:63–64` 열람 | ✅ 내 오류 1 |
| `unv_ok` 가 `__bss` 값 `'fail'` 도 받음 | `m5_sparc_nstimer.py:170–173` 열람(`not in (None, 'ok')`) | ✅ 조임 |
| `MATCH` 함수의 자료 의존 값을 보지 않음 | 같은 줄 열람(`f['verdict'] == 'MATCH' or ...`) | ✅ 조임 |
| 범위는 길이만 맞댐 | `m5_sparc_nstimer.py:175` 열람 | ✅ 조임 |
| `td` 에 L1 판정 맞물림 검사 없음 | `m5_sparc_nstimer.py:174` 열람(사유만 봄) | ✅ 조임 |
| L1 은 의존 `'fail'` 을 `DIFF` 로 만듦(그래서 지금 결과와 무관) | `l1_sparc.py:313–318` 열람 | ✅ 사실 |
| `a02`·`a03` 은 고침과 무관하게 '지지 안 됨'(크기 1,532·1,592, 배치 없음) | 첫 기록(python, `_amend_check.out`) | ✅ 사실 |
| 시험 10 개가 고치기 앞뒤로 통과 | 고친 뒤 제가 다시 돌림(아래 결과) | ⏭️ 제 실행으로 대신함 |

### 922.7 결과(2026-11-17; 실기는 컴파일만, 07 변경 없음)
내 오류(먼저):
1. 판정 코드의 절 차례를 객체에서 읽지 않고 적어, 첫 비교에서 `a01` 까지 '지지 안 됨' 이 되었습니다. 922.6 에서 고쳤고, 첫 비교는 보존했습니다(`compare-before-922.6.json`, SHA `722b4c24…`).
2. 독립 검증의 첫 실행(`verify922.out.run1`, 13/14)에서 `a02`·`a03` 의 첫 차이를 재배치를 풀지 않은 날 낱말로 셌습니다. 그래서 +4(`sethi`, 재배치 자리)를 차이로 잡았습니다. 재배치를 푼 맞댐으로 고쳐 다시 돌렸습니다(대상은 맞음).
3. 코딩 전 오류 넷은 922.5, 고칠 때의 오류 둘은 922.6 에 적었습니다.

- **run** `m5p922-sparc-a01..a03`:
  - 셋 모두 상태 `00 0`, stderr 0 B 입니다.
  - 지문은 앞뒤가 같고 §921 post 와도 같습니다.
  - 스테이지는 `m3p921-stage` 에서 `ns_timer.c` 만 다릅니다.
- **판정**(기록 `09_validation/reconstruction/m5-sparc-nstimer-922-20261117.json`, 고친 비교기를 두 번 돌려 바이트째 같음):
  - `a01`(Darwin ppc `llp_div_l`·`ll_div_l` 꼴): **텍스트·데이터 지지, `__bss` 미검증**.
    - L1 사유는 `__DATA,__bss: unverified` 하나입니다.
    - 함수 17 개의 바이트·참조 차이는 0 입니다. `_sched_usec_elapsed` 만 `MATCH_UNVERIFIED`(`__bss` 만)입니다.
    - 배치는 `__text` 0xf006e0e4 · `__data` 0xf0110058 · `__bss` 0xf012f920 입니다.
    - 기호 관문은 참입니다. 더해진 기호는 `.div`·`__muldi3`·`__udivdi3`·`__umoddi3` 넷이고, 지역 기호는 `_last.46`·`_last_time.53` 입니다.
  - `a02`(나머지 먼저): `__text` 1,532 B 로 지지 안 됨입니다.
  - `a03`(몫 임시): `__text` 1,592 B 로 지지 안 됨입니다.
  - 두 꼴 모두 `ns_div` 를 쓰는 세 함수(`ns_time_to_timeval`·`ns_time_to_tsval`·`get_calendar_time_value`)의 크기·바이트가 다르고, 뒤 함수들의 부름 대상이 밀립니다.
  - 그러므로 원본 차례(`__udivdi3` 다음 `__umoddi3`, 둘째 부름도 처음 값)는 세 꼴 가운데 `copy` 꼴만 냅니다.
  - `ns_div_val` 의 몸과 `ns_sleep` 의 pri 1 줄은 세 꼴이 같습니다. `a01` 에서 함께 맞습니다.
- **도구**:
  - 새 도구 `m5_sparc_nstimer.py`(`stage`·`cmd`·`collect-fail-ok`·`compare`)와 `test_m5_sparc_nstimer.py` 를 두었습니다. 시험은 11/11 입니다.
  - 앞 도구는 바뀌지 않았습니다(§921 반영 기록의 SHA 와 같음, 독립 검증에서 확인). 그래서 앞 비교 기록의 회귀는 돌리지 않았습니다.
- **독립 검증** `scratch/p922/verify922.py`(출력 `verify922.out`) **14/14**:
  - 세 스테이지 글을 스스로 구성했고, Darwin 인용 줄을 직접 읽었습니다.
  - run 줄은 §811 진단 줄에서 출력 이름만 바꾼 것입니다. stderr 0 B 입니다.
  - 원본 행(`save` 열·크기·부름 대상·`mov 0x1,%o4`)을 보았습니다.
  - 기호(제 리틀엔디언 읽개로 x86 대조)를 맞댔습니다.
  - `a01` 의 `__text`·`__data` 전체를 §901 풀이로 원본과 맞댔고, `__bss` 참조는 기준 하나 0xf012f920 으로 풀립니다.
  - `a02`·`a03` 의 첫 차이는 `ns_time_to_timeval` 안(+244)입니다.
  - 비트 뒤집기 자체 시험을 했습니다.
  - 기록·첫 비교·앞 도구 SHA·계획을 확인했습니다.
- **한계**:
  - SPARC 만 컴파일했습니다. x86·m68k 컴파일과 링크는 하지 않았습니다.
  - `__bss` 는 참조로만 보았습니다. 반영 때 §825 방법(D188)으로 판정합니다.
  - 바이트가 맞는다고 원본 철자가 정해지지는 않습니다. `copy` 꼴의 출처는 Darwin 0.1 글이며, 반영하면 APSL 고지가 필요합니다(D061 선례, §872 `kern_clock` 꼴). `ns_sleep` 의 `CALLOUT_PRI_SOFTINT1` 줄도 Darwin 표지입니다(m68k 덮어쓰기와 같음).
- **다음**: 사용자 결정(반영 꼴과 둘 곳)을 받은 뒤 §923 에서 반영합니다.

## 923. M5-SPARC-105 — D233 반영: `ns_timer.c` SPARC 덮어쓰기(§922 `a01` + APSL 고지 묶음), 한 번 컴파일, `__bss` 는 §825 방법(코딩 전 계획, 2026-11-17; 실기는 컴파일만, 07 본 트리 불변)

### 923.1 사실(python; `scratch/p923/_proto.out`, `_bss_explore.out`)
- **§922 정정(내 오기)**: 922.2 끝에 '탐침 파일에는 Darwin 고지를 넣지 않습니다(§871 선례; 반영 때 넣습니다)' 라고 적었습니다. 그러나 §871 탐침 파일(`m5p871-stage/src/bsd/kern/kern_clock.c` 7 행)에는 이미 `plan 871 (SPARC) begin: notice` 묶음이 있습니다(열람). §922 탐침에 고지가 없었던 것은 선례와 다릅니다.
  - 고지는 주석이라 코드·자료 바이트에는 영향이 없습니다. 그래서 탐침 판정은 그대로입니다. 다만 줄이 늘어 STABS 줄 번호와 객체 파일 전체 바이트는 달라질 수 있습니다.
  - 이 절에서는 반영 파일에 고지를 넣습니다. 되돌림에서는 고지 묶음을 뗀 뒤 탐침과 맞댑니다(923.2).
- **07 본 파일** `07_kernel/src/kern/ns_timer.c`: 245 줄, SHA `b91a4133…`, PROVENANCE 행 `authored`(D024)입니다. SPARC·공통 덮어쓰기는 없고, m68k 덮어쓰기(SHA `41b2a4b2…`)가 있습니다.
- **§922 `a01` 탐침 파일** `08_build/runs/tools/m5p922-a01-stage/src/kern/ns_timer.c`: 273 줄, SHA `e6a371f5…`입니다. 표지 줄은 14 개이고(31·38·40·41·43·65·107·108·109·111·154·160·162·182 행, SPARC 9·Darwin 5), 다른 'plan 92x' 글은 없습니다.
- **덮어쓰기 꼴**(시제품 `scratch/p923/_ovl.c`):
  - 탐침 파일에서 `plan 922 (` 를 `plan 923 (` 로 바꾸고, 7 행(머리 주석 끝) 뒤에 고지 묶음 39 줄을 넣습니다.
  - 고지 묶음의 차례는 다음과 같습니다.
    - 첫 줄 `/* plan 923 (SPARC) begin: notice for the lines marked "plan 923 (Darwin)" (D061 precedent) */`.
    - 설명 다섯 줄(인용 자리: Darwin 0.1 `kernel/machdep/ppc/longlong.h:46,48,49,57`·`kernel/kern/ns_timer.c:110`).
    - APSL 묶음 23 줄.
    - `longlong.h:28` 의 NeXT 저작권 줄(`/*`·자리 줄·그 줄·` */` 네 줄).
    - `kern/ns_timer.c:25,27–29` 의 NeXT 고지(자리 줄 하나 + 원문 네 줄; 끝 공백 그대로).
    - 끝 줄 `/* plan 923 (SPARC) end */`.
  - APSL 묶음은 Darwin 0.1 `machdep/ppc/longlong.h:1–23` 그대로입니다. `kern/ns_timer.c:1–23`·SPARC `kern_clock.c:12–34`·m68k `ns_timer.c:25–47` 과 같습니다(python).
  - 결과는 312 줄, SHA `b148d9d1…` 입니다. 표지 줄은 17 개(8·10·46·70·77·79·80·82·104·146·147·148·150·193·199·201·221 행), 'plan 923 (' 는 18 번이며(8 행에 둘), 'plan 922' 글은 없습니다.
  - 07 과의 차이는 +67/−0 입니다. 고지 낱말은 07 에 없고, 덮어쓰기에는 'Copyright' 4·'Apple' 3·'NeXT' 3 이 있습니다.
- **D233 범위의 Darwin 글**:
  - `ns_div` 팔의 세 줄(`copy`·몫·나머지)과 `ns_div_val` 팔의 `return` 한 줄은 `longlong.h:46·48·49·57` 입니다.
  - `ns_sleep` 팔 한 줄은 `kern/ns_timer.c:110` 입니다.
  - 나머지 팔 줄(함수 머리·`{`·`}`·지시문)은 07 본 파일 글이거나 표지입니다.
- **앞선 예**:
  - §872 `kern_clock`: SPARC 덮어쓰기에 같은 꼴의 고지 묶음이 있습니다. PROVENANCE 종류는 `nextmach+darwin01` 이고, 고지 칸에 'line marked plan 872 (Darwin): Apple APSL 1.0 (notice block in the file …)' 이 있습니다.
  - m68k `ns_timer.c`: 종류 `authored+nextmach+darwin01` 입니다.
  - §921 `kalloc`: 07 본 파일에서 만든 SPARC 덮어쓰기, 바뀐 횟수 1 입니다.
- **`__bss` 탐색**(§922 `a01` 객체에 `zerofill_sparc.analyse`; 근거 아님, 예측):
  - 참조는 7(HI22 지역 2·LO10 지역 5)입니다. 후보는 [0xf012f920, 0xf012f928) 이고, 일곱 항목과 `no_candidate_overlap` 이 모두 참입니다.
  - 음성 시험은 잡힙니다('LO10 residues differ'). `split_single` 은 거짓이고, 결론은 **`reference-inferred`** → CODE+BSS_INFERRED 입니다(§915 `tty` 등 일곱 반영 기록과 같은 결론).
  - 앞선 후보 29 개(§921 반영 기록의 `bss_others` 28 + `kalloc` 후보)와 겹치지 않습니다.
  - 위 이웃은 `power` [0xf012f928, …) 입니다. 아래로 가장 가까운 것은 `miniMon` […, 0xf012f91c) 이고, 그 사이에 4 B 가 빕니다(8 정렬).
- **집계**:
  - `ns_timer` 는 221 단위에 없습니다. 221 집계(189/28/2/2)는 바뀌지 않습니다.
  - 잔여 장부는 이 절 뒤 `kalloc`·`ns_timer` = CODE+BSS_INFERRED, 나머지 셋 = 컴파일 안 됨(2/5)입니다.
- **기준 스테이지**: `m3p921-stage` 입니다. 지금 `SPARC_C` 34, 허용 계획 42, 관문 55 입니다.

### 923.2 방법(§921 꼴 + 고지 묶음)
1. **07 기록**(D233 범위; PROVENANCE·MODIFICATIONS·README 는 고치기 전에 `scratch/p923/*.before923` 로 보존):
   - 새 파일 `07_kernel/v183.34/sparc/src/kern/ns_timer.c` = `nt_build(07 본 글, 923)` 입니다. 차이 `06_reconstruction/evidence/sparc-ns_timer.diff`(+67/−0)를 둡니다.
   - PROVENANCE 끝 한 행(일곱 칸):
     - 종류: `authored+darwin01`.
     - 근거 칸: 'D024, through 07_kernel/src/kern/ns_timer.c (SHA-256 …); kernel-1.tar.gz sha256 0c19349b…; D061, D233'.
     - 원 경로 칸: '07 main file (authored, D024); darwin01/kernel/machdep/ppc/longlong.h:46,48,49,57 (llp_div_l, ll_div_l); darwin01/kernel/kern/ns_timer.c:110 (one line)'.
     - 고지 칸: 'authored lines (D024); lines marked plan 923 (Darwin): Apple APSL 1.0 and the NeXT notices of the two Darwin files (longlong.h:28, ns_timer.c:25,27-29) (notice block in the file, as the SPARC kern_clock.c overlay of plan 872; 07_kernel/LICENSES/APSL-1.0.txt); license judgement is the user's'.
     - `changes` 칸: '2026-11-17 plan 923 (D233): …' 로 시작하고, 차이와 파일 SHA 로 끝납니다. 세 무리(`ns_div`·`ns_div_val`·`ns_sleep` pri)와 고지 묶음을 모두 적습니다.
     - `evidence` 칸: §922 기록과 반영 기록입니다.
   - MODIFICATIONS 끝 한 행과 `v183.34/README.md` 46 행 끝 한 문장(줄 수 60 그대로)을 둡니다.
2. **`stage_sparc.py`**(`m5_sparc_nstimer.py` 를 들이지 않음):
   - 등록: `SPARC_C['src/kern/ns_timer.c'] = 923`, 허용 계획에 923, 머리 설명에 Plan 923 문단을 둡니다.
   - 상수: `STAGE_921`, `NT`, `NT_PROBE = '08_build/runs/tools/m5p922-a01-stage'`, `NT_MAIN_SHA`, `NT_POS`(17 줄), 두 Darwin 파일의 SHA 를 둡니다.
   - `nt_build(main_text, n)`:
     - 07 본 글에서 스스로 만듭니다. 세 무리는 922.2 `a01` 글 그대로입니다.
     - 앵커·SHA 를 단정합니다.
     - 고지 묶음을 뗀 글에 `vk_strip` 을 하면 07 이어야 합니다.
     - 고지 줄은 Darwin 0.1 `machdep/ppc/longlong.h`(1–23·28 행)와 `kern/ns_timer.c`(25·27–29 행)에서 읽습니다. 두 파일의 SHA 를 단정합니다.
   - `nt_restore`(= `nt_build(main, 923)` 일 때 07 본 글).
   - `nt_number_back`:
     - 고지 묶음(8–46 행) 전체가 다시 만든 고지 묶음과 정확히 같아야 합니다. 표지 줄은 자리·수(18)·글(표지 줄 전부)이 정확해야 하고, `plan 922` 글이 있으면 `None` 입니다.
     - 그 뒤 고지 묶음을 떼고 923 → 922 로 바꿉니다.
   - `precheck_923`, 세 항목:
     - `m3p921-stage` 와 경로가 같고 다른 파일은 하나입니다.
     - 다시 만든 글과 같고, 복원·표지가 맞습니다.
     - 되돌린 글 = §922 `a01` 탐침 파일이고, 출처는 SPARC 덮어쓰기입니다.
   - 사슬: 선택 사슬 둘 맨 앞에 `PLAN >= 923`, 관문 사슬에 `(921, STAGE_921) if PLAN >= 923`(관문 56, 새 이름 `sparc921`)를 둡니다.
   - 시험 `test_nstimer_restore`·`test_precheck_923`(§921 꼴; 60 → 62):
     - 음성 시험은 표지 빈칸, 지시문 바꿈, 표지 더함·뺌, `plan 922` 글 끼움, 팔 본문(`copy` 줄) 바꿈입니다.
     - 고지 묶음에 대한 음성 시험도 둡니다. APSL 줄 하나 바꿈(예: 1999 → 1998)이 `nt_number_back` 단독으로도 잡혀야 하고, 고지 묶음 빠짐·NeXT 고지 줄 빠짐도 잡혀야 합니다.
     - §921 꼴의 시험도 둡니다. 앞 계획 42 개에서 `skip`, `SPARC_C` ≤923 = 35, 출처 틀림, 경로 더함, 다른 파일 바뀜, 얼린 탐침 파일 바뀜입니다.
3. **스테이지** `m3p923-stage`(바뀐 횟수 1)와 **관문** 56 을 만듭니다.
4. **명령과 run**:
   - `m5_sparc_nstimer.py adopt-cmd` 가 `08_build/runs/tools/m3p923-cc.cmd` 를 만듭니다. 줄은 `sparc_command('stage/V923__L2_338__ns_timer.o')` 입니다(221 줄 재현과 §811 줄 단정).
   - run `m3p923-cc` 는 `scratch/p923/run923.sh`(§921 꼴; 지문 기준 `m5p922/tools-post.txt`)로 돌립니다.
5. **비교** `m5_sparc_nstimer.py adopt-compare`(§921 꼴):
   - run 관문 아홉과 run 줄 = 만든 줄을 봅니다. stderr 0 B 이고, §922 `a01` run 과 같아야 합니다.
   - `a01` 객체와 `canon`·`obj_sig` 가 같아야 합니다. 고지 39 줄로 줄 번호가 밀리므로 STABS 는 다를 수 있고, 파일 같음은 기록만 합니다.
   - 판정: §922 `judge`(922.6 고침 포함)가 '텍스트·데이터 지지, `__bss` 미검증' 이고, 기호 관문이 참이어야 합니다.
   - 스테이지(계획 923·사전 검사 셋·출처·바뀐 횟수 1), 덮어쓰기 SHA, 관문 56, `provenance_ok923`, MODIFICATIONS 1 행을 봅니다.
   - **`__bss`**:
     - `zerofill_sparc.analyse` 에 앞선 후보 29 개와의 겹침을 더해 `VF.bss_classify901` 로 판정합니다.
     - 29 개(`bss_candidates923`)는 §921 꼴로 다시 셉니다. `bss_candidates921`(§915 사슬 27 + `tty`, 열쇠 = CBI 28 집합) 결과에 §921 기록의 `kalloc` 후보를 더합니다.
     - 그 결과는 §921 기록의 `bss_others` + `kalloc` 후보와 같아야 합니다. 29·열쇠 중복 없음·`ns_timer` 없음도 단정합니다.
     - 기대는 후보 [0xf012f920, 0xf012f928), `reference-inferred`, `split_single` 거짓, 음성 검출, 겹침 없음, CODE+BSS_INFERRED 입니다.
   - **집계**:
     - §921 반영 기록은 SHA `33bf0f45…` 로 고정하고(다르면 실패), `expected` 참·분류 CODE+BSS_INFERRED·L1 NOT_MATCH(`__bss` 사유 하나)·`tally221` 189/28/2/2·잔여 1/5 를 단정합니다.
     - 221 집계는 그 기록의 `tally221` 과 같아야 합니다(앞뒤 189/28/2/2). 이 스테이지가 §921 스테이지와 `ns_timer.c` 하나만 다르다는 것(사전 검사)이 그 근거입니다.
     - `residue_923` 은 `kalloc`(§921 기록의 분류)과 `ns_timer`(이 기록의 분류, L1 NOT_MATCH 일 때만)가 CODE+BSS_INFERRED, 나머지 셋은 컴파일 안 됨입니다.
     - `residue_923` 은 정확히 CODE+BSS_INFERRED 2·컴파일 안 됨 3 이어야 하고, 분류가 틀리면 기대가 거짓이 됩니다.
   - 기록 `m5-sparc-nstimer-adopt-20261117.json` 을 두 번 만들어 바이트째 같아야 합니다. 의존 SHA(§921 기록·Darwin 두 파일·이미지·객체·명령·도구)를 둡니다.
   - 한계에 SPARC 링크 의무(`__udivdi3`·`__umoddi3`·`__muldi3`·`.div`; 원본에 있음)를 적습니다. 컴파일 결과는 이 객체의 근거일 뿐 링크·실행의 근거가 아닙니다.
6. **합성 시험** `test_m5_sparc_nstimer.py` 에 `bss_candidates923`·`residue_923`·`provenance_ok923`(일곱 칸 정확히)을 더합니다.
7. **회귀** 75 개(§921 의 73 + §921 반영 + §922)를 돌립니다.
   - 정규화는 앞 꼴(`tools` 등)입니다.
   - `stage_sparc.py`·`m5_sparc_nstimer.py` 가 바뀌므로, 그 도구를 `tools` 에 적은 기록은 `tools` 만 다를 것입니다.
8. **앞 검증기 예상**(반영 전 기준은 이번에 반영 전에 먼저 돌려 `scratch/p923/verifiers-before.txt` 에 두고, 그 실행이 끝난 뒤에 고칩니다):
   - verify811: 검사 79·BAD 28 을 예상합니다(새 파일이 '프로젝트 글만' 이 아님).
   - verify921: 16/18 을 예상합니다. README 46 행이 `kalloc` 문장으로 끝나지 않게 되고, 안에서 돌리는 verify811 값이 그 EXPECT 와 달라집니다.
   - verify922: 12/14 를 예상합니다('SPARC 덮어쓰기 없음' 과 '`stage_sparc.py` 가 §921 SHA 와 같음' 두 항목).
   - 그 밖의 검증기는 반영 전 값 그대로입니다.
9. **독립 검증** `scratch/p923/verify923.py`(§921·§922 검증기 꼴):
   - 덮어쓰기를 스스로 구성합니다. APSL 줄은 Darwin 파일에서 직접 읽습니다.
   - 고지와 팔을 지우면 07, 되돌림은 탐침, 차이는 다시 만들어 맞댑니다.
   - 스테이지·관문 56, run 아홉, 지문, `a01` 과 서명 같음을 봅니다.
   - `__text`·`__data` 전체와 `__bss` 참조 기준 하나를 원본과 맞댑니다(모든 참조 마당을 기준에서 다시 셈). 영 채움 절 안인지, 정렬, 이미지 기호가 안에 없는지, 앞선 후보 29 개와 겹치는지를 스스로 봅니다. `__text`·`__data` 비트 뒤집기 자체 시험도 둡니다.
   - 음성 풀이를 스스로 합니다. LO10 하나의 아래 10 비트를 +4 하면 풀이가 맞지 않게 되어야 합니다.
   - 221 집계 불변과 잔여 2/5 를 셉니다.
   - 07 기록과 D233 행을 시간 무관 꼴로 보고, 앞 검증기를 돌려 예상과 맞대고, 자체 시험을 둡니다.

### 923.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, SDK 머리 변경, 링크, x86·m68k 컴파일, 다른 잔여 단위, 커밋.
- 앞 검증기의 시간 의존 검사는 고치지 않고 결과에 적습니다(앞 기록 불변).
- §922 계획 글은 고치지 않습니다(정정은 923.1 에 둠).

### 923.4 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. 고지 묶음에 APSL 만 넣으려 했습니다. 인용한 두 Darwin 파일에는 NeXT 고지(`longlong.h:28`, `ns_timer.c:25,27–29`)도 있습니다. AGENTS.md 의 '원래 고지를 지킴' 과 §811 의 둘째 고지 묶음 선례를 따라 넣습니다. 이것은 D233 의 '선례대로'(APSL 묶음)보다 넓으며, 결과 보고에서 사용자께 알립니다.
2. `nt_number_back` 이 고지 묶음의 첫 줄과 끝 줄만 보게 적어, 묶음 안이 바뀌어도 잡지 못했습니다. 묶음 전체를 맞대도록 고쳤습니다.
3. §921 기록을 들이면서 SHA 를 고정하지 않았고, 29 후보의 열쇠가 CBI 집합 전체인지를 보지 않았습니다.
4. '고지는 바이트에 영향이 없다' 를 넓게 적었습니다. 코드·자료 바이트에 한정하고, STABS 는 달라질 수 있다고 고쳤습니다.
5. (codex 뒤 내 재검사) 923.2 5 항에 고지 묶음을 '30 줄' 로 적었습니다. python 으로 312 − 273 = 39 줄이라 고쳤습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 923.1 의 수(줄·SHA·표지·+58/−0·34/42/55)는 지금 시제품과 맞음 | 내 python(`_proto.out.v1`) | ✅ 사실(고지를 늘려 다시 셈: 312 줄·+67/−0, `_proto.out`) |
| §871 탐침 파일 7 행에 이미 고지 묶음이 있음 | `m5p871-stage/src/bsd/kern/kern_clock.c:7` 열람 | ✅ 사실(923.1 정정) |
| APSL 네 자리 글이 같음 | 내 python(`_proto.out.v1` 끝 'apsl same True True True') | ✅ 사실 |
| '바이트 영향 없음' 은 코드·자료에 한정해야 함 | `m5_sparc_probe.py:264–268` 열람(`obj_sig` 가 STABS 를 뺌) | ✅ 내 오류 4 |
| Darwin `longlong.h:28`·`ns_timer.c:25,27–29` 의 NeXT 고지가 빠짐 | 두 파일 열람(`sed -n 24,30p`, `25,29p`) | ✅ 내 오류 1 |
| §811 이 Darwin 원본의 둘째 고지 묶음을 요구한 선례 | `scratch/p811/verify811.py:47–49` 열람 | ✅ 사실 |
| m68k 덮어쓰기는 Darwin 의 APSL 만 옮김 | m68k `ns_timer.c:21–47` 열람(앞서 읽음) | ✅ 사실(그래서 내 오류 1 을 '선례보다 넓음' 으로 적음) |
| 고지 묶음을 먼저 떼야 `vk_strip` 이 07 을 냄 | `stage_sparc.py:760–763` 열람 | ✅ 사실 |
| `nt_number_back` 이 묶음 안 변조(1999→1998)를 못 잡음 | 설계 판단(내 초안 55 행이 경계 줄만 봄); 시험으로 확인할 것 | ✅ 내 오류 2 |
| `authored+darwin01` 과 일곱 칸 꼴이 선례와 맞음 | PROVENANCE 1095·1313·1331 행(앞서 python 으로 출력) | ✅ 사실; `changes` 에 세 무리 모두 |
| `__bss` 탐색 수·이웃이 맞음 | `_bss_explore.out`(내 python) | ✅ 사실 |
| §921 기록 SHA `33bf0f45…` 를 고정하고 열쇠 완전성을 볼 것 | `sha256sum`(같은 값); `m5_sparc_kalloc.py:323–331` 열람(열쇠 = CBI 집합 단정) | ✅ 내 오류 3 |
| 앞 검증기 예상 811 79/28, 921 16/18, 922 12/14 | `verify921.py:378–385` 열람(README 끝 문장); `verify922.py` 검사 목록(133·427 행) | ✅ 그럴듯함(결과로 확인) |
| §921 꼴 시험(앞 계획 `skip`, 출처·경로·다른 파일·얼린 탐침 바뀜) | `test_stage_sparc.py:2255–2290` 열람 | ✅ 반영 |
| 회귀 75 = 73 + 2 | `scratch/p921/regress.py` 의 73(§921 결과) | ✅ 사실 |
| 링크 의무를 한계에 적을 것 | 922.1(`__udivdi3` 들은 221 에 없음, 계획 2708 행) 열람 | ✅ 반영 |

### 923.5 결과(2026-11-17; 실기는 컴파일만, 07 본 트리 불변)
내 오류(먼저):
1. 독립 검증의 첫 실행(`verify923.out.run1`, 16/18)에서 제가 짐작해 적은 값 둘이 틀렸습니다.
   - `APPLE_LICENSE_HEADER_START` 를 Darwin 파일의 둘째 줄(첨자 1)로 적었습니다. python 으로 찾으니 첨자 3 이고, `END` 는 21 입니다.
   - `__bss` 바로 아래 이웃의 열쇠를 `V815__L2_327__miniMon.o` 로 적었습니다. §921 기록에서 읽은 값은 `V815__L2_341__miniMon.o` 입니다(끝 0xf012f91c 는 맞음).
   - 두 값을 고쳐 다시 돌렸습니다(대상은 맞음). 첫 실행의 검증기와 출력은 `verify923.py.run1`·`verify923.out.run1` 로 두었습니다.
2. 코딩 전 오류 다섯은 923.4 에 적었습니다. 고지 묶음 PROVENANCE 행을 적는 python 이 `%` 꼴 문자열(`copy % divisor`)에서 한 번 멈췄습니다. 파일은 바뀌지 않았고(`cmp`), 문자열 잇기로 다시 적었습니다.

- **덮어쓰기** `07_kernel/v183.34/sparc/src/kern/ns_timer.c`(312 줄, SHA `b148d9d1…`):
  - 07 본 파일(245 줄, SHA `b91a4133…`, 불변)에 67 줄을 더했습니다(−0). 차이는 `06_reconstruction/evidence/sparc-ns_timer.diff` 입니다.
  - 8–46 행이 고지 묶음(39 줄)입니다. Darwin 0.1 `longlong.h:1–23`(APSL)·`:28`(NeXT)과 `ns_timer.c:25,27–29`(NeXT)를 그대로 옮겼습니다.
  - 표지는 17 줄에 18 번입니다. 고지 묶음을 떼고 923 을 922 로 돌리면 §922 `a01` 탐침 파일과 같습니다.
  - PROVENANCE 1 행(`authored+darwin01`, 일곱 칸), MODIFICATIONS 1 행, README 46 행 한 문장을 더했습니다.
- **스테이지** `m3p923-stage`: `m3p921-stage` 에서 `ns_timer.c` 만 다르고, 그 파일은 덮어쓰기와 같습니다. 사전 검사 셋이 참입니다. 관문 `m3p923/gates/gates.json` 56 개가 모두 참입니다.
- **run** `m3p923-cc`: 상태 `00 0`, stderr 0 B 입니다. 도구 지문은 앞뒤가 같고 §922 post 와도 같습니다.
- **판정**(기록 `09_validation/reconstruction/m5-sparc-nstimer-adopt-20261117.json`, SHA `666911f2…`, 두 번 돌려 바이트째 같음):
  - `expected` 가 참입니다. 분류는 **CODE+BSS_INFERRED** 입니다.
  - `__text`(0xf006e0e4, 1,584 B)·`__data`(0xf0110058, 8 B)가 원본과 같습니다. 함수 17 개의 바이트·참조 차이는 0 입니다.
  - `__bss` 는 §825 방법(D188)으로 `reference-inferred` 입니다. 기준 [0xf012f920, 0xf012f928), 참조 7(HI22 2, LO10 5)이고, 음성 검사는 옮긴 참조를 잡습니다. §921 기록의 앞 후보 29 개와 겹치지 않습니다.
  - 반영 객체 파일은 §922 탐침 객체와 같지 않습니다. 고지 39 줄이 STABS 줄 번호를 옮기기 때문입니다. STABS 를 뺀 canon·sig 는 같습니다.
  - 221 집계는 189/28/2/2 그대로입니다(`ns_timer` 는 M5 잔여 단위, §919). 잔여 장부는 5 개 가운데 CODE+BSS_INFERRED 2(`kalloc`·`ns_timer`), 미컴파일 3(`kern_xxx`·`mach_process`·`vm_unix`)입니다.
- **도구**:
  - `stage_sparc.py` 에 `nt_build`·`nt_restore`·`nt_number_back`·`precheck_923` 와 `--plan 923` 을 더했습니다. 시험 62/62 입니다.
  - `m5_sparc_nstimer.py` 에 `adopt-cmd`·`adopt-compare` 를 더했습니다. 시험 14/14 입니다.
- **회귀** `scratch/p923/regress.py` 75 개: 모두 도구 칸 밖에서 같습니다. 도구 칸의 새 차이는 이번에 고친 두 도구에서만 나옵니다.
- **독립 검증** `scratch/p923/verify923.py`(출력 `verify923.out`) **18/18**:
  - 덮어쓰기를 Darwin 두 파일에서 스스로 구성했고, 차이 파일을 다시 만들었습니다.
  - 스테이지·관문·지문·run 줄·stderr 를 보았습니다.
  - 객체를 §922 탐침과 STABS 밖에서 맞댔습니다. `__text`·`__data` 를 원본과 엄격히 풀어 맞댔습니다.
  - `__bss` 참조를 직접 읽었고, 앞 후보 29 개를 §921 기록(SHA 고정)에서 보았습니다.
  - 집계·잔여 장부·PROVENANCE·MODIFICATIONS·README·D233·기록·자체 시험·도구 SHA 를 확인했습니다.
  - 앞 검증기 24 개는 예상대로입니다. 811 은 79 검사 중 BAD 28(새 파일이 프로젝트 글만이 아님), 921 은 16/18(README·앞 검증기 항목), 922 는 12/14(덮어쓰기 없음·앞 도구 항목)입니다. 나머지는 이번 계획 전과 같습니다.
- **한계**:
  - SPARC 만 컴파일했습니다. x86·m68k 컴파일과 링크는 하지 않았습니다.
  - 링크 의무가 남습니다. `.div`·`__muldi3`·`__udivdi3`·`__umoddi3` 는 221 단위에 없습니다(922.1).
  - 고지 묶음은 D233 의 '선례대로'(APSL)보다 넓게 NeXT 고지도 담습니다(923.4 내 오류 1).
  - `__bss` 는 참조로만 판정했습니다(바이트가 없는 영역).
- **다음**: M5 잔여의 남은 셋 `kern_xxx`·`mach_process`·`vm_unix`(미컴파일)를 차례로 봅니다.

## 924. M5-SPARC-106 — M5 잔여 셋째 `kern_xxx`: `RB_COMMAND` 미선언을 푸는 두 꼴의 SPARC 탐침과 머리 꼴의 영향 측정(코딩 전 계획, 2026-11-17; 07 변경 없음, 실기는 컴파일만)

### 924.1 사실(python·열람; `scratch/p924/_facts.out`, `_orig_gap.out`, `_rb_survey.out`)
- **07** `07_kernel/src/bsd/kern/kern_xxx.c`: 461 줄, SHA `023f4070…`, PROVENANCE 532 행(NeXTMach `mk-108.1/bsd/kern_xxx.c`; 174 행 `command[0]` 은 plan 195 작성). 공통·SPARC·m68k 덮어쓰기는 없습니다. 184 행 `#ifdef COMPAT` 묶음은 이 컴파일 줄에서 꺼져 있습니다(줄에 `-DCOMPAT` 없음; x86 객체도 함수 일곱뿐).
- **SPARC 컴파일 실패**(§811 진단 run `m3p811-d1` `stage/_log/00.err` 전문): 176 행 `RB_COMMAND` 미선언 하나뿐입니다.
  - SPARC SDK 사본 `bsd/sparc/reboot.h`(23 줄, 416 B, SHA `8bb7e436…`)는 "Empty file (publicly)" 입니다. x86 은 plan 132·195 에서 `07_kernel/nextdev_private/bsd/i386/reboot.h` 를 작성했습니다. 그 글은 SDK 1–21 행 + `KERNEL_PRIVATE` 묶음 11 줄 + SDK 22–23 행이고, 묶음을 떼면 PROVENANCE 250 행의 SDK SHA `a78b6fd5…` 가 됩니다.
  - m68k 는 SDK `bsd/m68k/reboot.h:23`(공개, `0x00100000`)에서 얻습니다. NeXTMach `mk-108.1/next/reboot.h:23`·Darwin 0.1 `bsd/ppc/reboot.h:54` 도 같은 값입니다.
  - 머리 스테이징(`stage_headers.py`)은 포함 닫힘을 따라 파일을 고르고, 같은 이름이면 `nextdev_private` 판을 먼저 씁니다(`:229`). x86 G1X·m68k 스테이지에는 `bsd/sparc/reboot.h` 가 없습니다(매니페스트). SPARC 전용 `bsd/sparc` 머리는 §811 이 D068 SPARC 덮어쓰기(`reg.h`·`spl.h`)에 두었습니다. 반영 때 둘 곳은 그때 정합니다.
- **값**: 원본 `_reboot` 0xf0013a78 `sethi 0x100000,%o0` / `btst %o1,%o0` 입니다. SPARC 에서도 `RB_COMMAND` = 0x00100000 입니다.
- **포함 경로**: `sys/reboot.h:118` → `bsd/machine/reboot.h` → `ARCH_INCLUDE(bsd/, reboot.h)`. 스테이지에 `bsd/sparc/reboot.h` 는 하나뿐이고, `m3p815-cc` 의 `-M` 출력(`143.out:22–23`)이 이 길을 보입니다. `-DKERNEL_PRIVATE` 는 `m3p815-cc.cmd` 의 RUN 442 줄 모두에 있습니다.
- **영향 범위**(`_rb_survey.py`: `m3p923-stage` 파일 891 개를 바이트로 읽고 주석을 뺌): `RB_COMMAND` 가 주석 밖에 나오는 곳은 `bsd/i386/reboot.h:29`(정의)와 `kern_xxx.c:176` 뿐이고, `RB_` 이름을 시험하는 전처리 조건은 없습니다.
- **원본 행**: 0xf0013884–0xf0013acc(584 B), M2 행 48. 함수 일곱 `_gethostid` 32 · `_sethostid` 48 · `_gethostname` 76 · `_sethostname` 116 · `_getdomainname` 76 · `_setdomainname` 116 · `_reboot` 120 B, `save` 경계와 같습니다. 0xf0013acc 는 `_ptrace`(`mach_process`) 입니다.
- **x86 객체** `s6ln-g1a/out/L2_138__kern_xxx.o`(SHA `5716d5ef…`): 절은 `__text` 460 B 하나, 외부 텍스트 일곱, 외부 미정의 열하나(`_active_u`·`_boot`·`_copyin`·`_copyinstr`·`_copyout`·`_domainname`·`_domainnamelen`·`_hostid`·`_hostname`·`_hostnamelen`·`_suser`), stderr `275.err` 0 B 입니다. m68k `M5_kern_xxx.o` 도 `__text` 하나(512 B)입니다.
- **SPARC 컴파일 줄**: `m3p815-cc.cmd` 에 없습니다. `m3_sparc_wide.sparc_line(G1X kern_xxx 줄, False, 출력)` 은 §811 진단 줄과 출력 이름만 다르고, 같은 함수가 221 줄을 다시 냅니다(python).
- **재컴파일의 재현성**(python): §831 `m5p831-sparc-1` 과 §832 `m3p832-cc` 의 221 객체 가운데 소스가 바뀐 둘(`vm_pager`·`vnode_pager`) 말고 219 개가 파일째 같고, 로그 885 개 가운데 그 둘에 딸린 `420.err` 말고 모두 같습니다. run 이름·출력 이름은 객체에 들어가지 않습니다.
- 바탕 스테이지 `m3p923-stage`(매니페스트 SHA `58b50f2e…`, 파일 891 개 모두 매니페스트와 같음, `kern_xxx.c` = 07, `bsd/sparc/reboot.h` = SDK 사본). 지문 기준 `m3p923/tools-post.txt`(SHA `999e6571…`). §831 의 RUN 442 줄 run 은 약 12 분이었습니다.

### 924.2 변형(실행 전 고정; SPARC 만, 표지 `plan 924 (SPARC)`)
- `k01`(머리 꼴): 스테이지의 `src/bsd/sparc/reboot.h` = SDK 1–21 행 + 묶음 10 줄 + SDK 22–23 행(33 줄). 묶음은 `#ifdef\tKERNEL_PRIVATE` / 빈 줄 / `/*` / ` * Authored for the reconstruction (plan 924 (SPARC); the plan 132 form of bsd/i386/reboot.h): the OPENSTEP 4.2` / ` * SDK copy above is the public form of this header.  Only flags whose value is proven by the original kernel` / ` * bytes are restored here.` / ` */` / `#define RB_COMMAND\t0x00100000\t/* new boot command specified (name: SDK m68k reboot.h:23; SPARC original 0xf0013a78) */` / 빈 줄 / `#endif\t/* KERNEL_PRIVATE */` 입니다(정확한 글은 도구 상수가 정본). x86 묶음 11 줄에서 `RB_NOFP` 한 줄이 빠진 꼴입니다. `RB_NOFP` 는 SPARC 에서 증명되지 않아 넣지 않습니다. `kern_xxx.c` 는 07 그대로입니다.
- `k02`(소스 꼴): `kern_xxx.c` 83 행(`#import <sys/reboot.h>`) 뒤에 `#if\tsparc\t/* plan 924 (SPARC): RB_COMMAND is not in the SPARC SDK header; value from the SPARC original 0xf0013a78 */` / `#define RB_COMMAND\t0x00100000\t/* name: SDK m68k reboot.h:23 */` / `#endif\t/* plan 924 (SPARC) */`(`#else` 없음). 머리는 SDK 그대로입니다.
- 두 꼴은 같은 코드를 낼 것으로 봅니다. `k02` 는 STABS 줄이 3 줄 밀릴 수 있습니다(예측, 시험함).
- 고르는 차례는 `k01`·`k02` 입니다(x86 선례가 머리 꼴; 원래 철자의 증거는 아님). `k01` 은 영향이 없을 때만 고를 수 있습니다. 둘 다 고를 수 있으면 반영 꼴(머리인지 소스인지, 머리라면 둘 곳)은 사용자가 정합니다.

### 924.3 방법(새 도구 `10_tools/reconstruction/m5_sparc_kxxx.py`; §920 `m5_sparc_kalloc.py` 꼴, §831 `rename_cmd` 재사용; 앞 도구는 고치지 않음)
1. **스테이지**: `m3p923-stage` 의 파일 891 개를 매니페스트와 맞댄 뒤 사본 둘(`08_build/runs/tools/m5p924-k01-stage`·`-k02-stage`)에서 한 파일씩만 바꿉니다. 바뀐 파일이 그 하나뿐임을 단정하고 매니페스트를 둡니다. 대조 run 은 `m3p923-stage` 를 그대로 씁니다.
   - `k01`: SDK 사본 SHA·23 줄·앵커(19 행 ` * Empty file (publicly)`, 23 행 `#endif`)를 단정하고, 묶음을 떼면 SDK 사본과 같음을 단정합니다.
   - `k02`: 07 SHA·83 행 앵커를 단정하고, `strip_arms(…, 'sparc', TAG)` 가 07 을 냄을 단정합니다(여는·닫는 줄 모두 표지).
2. **명령**(`08_build/runs/tools/m5p924-sparc-<id>.cmd`):
   - **집단**: `m3p815-cc.cmd` 의 RUN 442 줄(컴파일 221 + `-M` 221)·EXPECT 221, 그리고 지금 컴파일되는 M5 잔여 둘 `m3p921-cc.cmd`(`kalloc`)·`m3p923-cc.cmd`(`ns_timer`)의 RUN·EXPECT 각 하나. 모두 223 객체입니다.
   - `c00`(대조, `m3p923-stage`): 집단의 출력 이름 앞머리 `V815__`·`V921__`·`V923__` 를 `P924c00__` 로만 바꿉니다. RUN 444 줄.
   - `k01`(`k01` 스테이지): 같은 집단을 `P924k01__` 로 바꾸고, 끝에 `kern_xxx` 의 `-M` 줄(`m3_sparc_wide.dep_line`)과 컴파일 줄(`stage/P924k01__L2_138__kern_xxx.o`)·EXPECT 를 더합니다. RUN 446 줄.
   - `k02`(`k02` 스테이지): `kern_xxx` 의 `-M` 줄과 컴파일 줄(`P924k02__…`) 둘. RUN 2 줄.
   - `kern_xxx` 줄은 `sparc_line(G1X 줄, False, 출력)` 입니다. 도구가 221 줄 재현과 d1 줄을 먼저 단정합니다. 집단 줄은 출력 이름 말고 토큰이 같음을 단정합니다.
3. **실기**: `scratch/p924/run924.sh`(§923 꼴): LOCK 없음 확인, 지문 앞(= `m3p923/tools-post.txt`), run `c00` → `k01` → `k02`, 지문 뒤(= 앞). `kr_run` 이 LOCK 을 잡습니다. `k01`·`k02` 의 `kern_xxx` 컴파일이 실패하면 collect 는 실패하므로, 그 실패가 마지막 색인 하나뿐인 꼴일 때만 계속합니다(`collect-fail-ok`). `c00` 은 반드시 collect 성공이어야 합니다.
4. **판정**:
   - 전역: 07·이미지·SDK 사본 SHA, 지문 앞 = 뒤 = 기준.
   - run 무결성: §920 의 검사(입력·도구·준비 원본·정규 파일만·DONE·FAILED 없음)에 더해, 실제 run 줄 = 도구가 만든 줄, 상태 줄 수 = RUN 수, 색인 중복·빠짐 없음.
   - **영향**(`k01` 머리; 223 짝, 짝은 같은 소스·같은 색인):
     - 공유 색인 0–443 의 상태가 c00·k01 모두 `0` 이고 같아야 합니다(앞부분 비교; k01 의 444·445 는 `kern_xxx` 로 따로 봄). 공유 줄이 하나라도 실패하면 영향 비교는 '무효' 입니다.
     - 짝마다 `file_equal`·`canon_equal`·`sig_equal`, 그리고 `NN.err`·`NN.out`(컴파일·`-M`) 바이트 같음을 적습니다.
     - '실행 영향 없음' = 223 짝 모두 canon·sig 같고 로그가 같음. '파일째 같음' 은 따로 셉니다(예상은 223 모두). 다르면 그 객체를 적습니다.
   - `kern_xxx` 행(`k01`·`k02`, 같은 판정):
     - `-M` 출력에 `src/src/bsd/sparc/reboot.h` 가 있음, stderr 0 B(x86 0 B).
     - 절 목록이 정확히 `__TEXT,__text` 584 B 하나(빈 절도 안 됨; L1 은 크기 0 절을 사유에서 건너뜀).
     - 기호: 외부 텍스트 일곱 = x86 = 원본 이름, 자리 = 원본 오프셋; x86 미정의 열하나가 모두 외부·값 0 으로 있음; 더해진 것은 외부 미정의 점 이름 다섯(`.div`·`.rem`·`.udiv`·`.umul`·`.urem`)만; COMMON·ABS·자료·지역 텍스트·지역 미정의 없음; 중복 없음. (§920 관문의 COMMON 허용은 들이지 않음.)
     - 지지: 배치 0xf0013884, 함수 열 일곱의 이름·차례·범위 = 원본 `save` 경계, L1 사유 없는 `OBJECT_MATCH`, 일곱 모두 `MATCH`, 바이트·참조 차이 0, 미검증 참조 0. `__bss` 예외 없음.
     - 지지되지 않으면 `func_report` 로 함수별 차이를 적습니다.
   - 두 `kern_xxx` 객체의 file·canon·sig 같음을 적습니다.
   - 고르기: '지지' 와 '고를 수 있음' 을 나눕니다. `k01` 은 지지 + 실행 영향 없음일 때만 고를 수 있습니다. 차례는 `k01`·`k02` 입니다.
5. **기록** `09_validation/reconstruction/m5-sparc-kxxx-924-20261117.json`(두 번 만들어 바이트째 같음). 해시: 바탕·변형 매니페스트, 스테이지의 바뀐 파일, 도구가 만든 명령 파일과 run 의 `run.cmd`, G1X·815·921·923·d1 명령 파일, SDK 사본, x86 객체·로그, 이미지, 지문, 새 도구와 들인 모듈(`m3_sparc_wide`·`m5_sparc_vmimpact`·`m5_sparc_vmkern`·`m5_sparc_kfork`·`m5_sparc_probe`·`l1_sparc`·`l1_compare`·`sparc_reloc`·`macho_obj`).
6. **합성 시험** `test_m5_sparc_kxxx.py`:
   - 두 편집 글을 시험 안에서 따로 만든 글과 맞댐; 음성: 앵커 바뀜, SDK 사본 바뀜, 묶음 안 바뀜.
   - 명령: 이름 바꾸기(토큰 수, 앞머리 틀림 거부), 집단 223, `-M` 줄.
   - 영향: 한 객체(디버그만 다른 것 포함)·한 로그만 다른 사본, 상태 색인 중복·빠짐, 공유 줄 실패.
   - 기호·절: 점 이름 밖 미정의, COMMON 추가, 지역 텍스트, 빈 절 추가, 배치 틀림, 함수 빠짐·차례 바뀜, 미검증 참조.
   - 판정 갈래와 고르기(`k01` 지지 + 영향 있음 → `k02`).
7. **독립 검증** `scratch/p924/verify924.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음):
   - 두 스테이지 글과 명령 줄을 스스로 만듭니다.
   - run 무결성, 상태 앞부분, 223 짝 비교(파일·로그), `-M` 출력을 봅니다.
   - 만들어진 `kern_xxx` 객체 모두의 절·기호 종류·결합을 스스로 읽어 관문을 다시 정하고, 원본 행(`save` 열·외부 기호·0xf0013a78)을 봅니다.
   - 지지된 것이 있으면 §901 풀이로 `__text` 전체를 엄격히 원본과 맞대고, 없으면 구체적 차이를 보입니다. 고를 수 있음도 스스로 정합니다.
   - 바이트 하나·재배치 하나를 바꾼 사본을 잡는 자체 시험, 결론 = 기록, 07·앞 도구 불변, 앞 검증기 결과가 이 절 전과 같음.

### 924.4 하지 않는 것
- 07·SDK 사본·`stage_sparc.py`·`nextdev_private/`·덮어쓰기 트리 변경, 반영, x86·m68k 컴파일, 링크·부팅, 커밋, `mach_process`(`PSL_T`; 단일 걸음 비트가 없는 SPARC 의 기계 의존 코드라 따로 함)·`vm_unix`.
- 결론은 이 223 객체 집단과 컴파일 단계에 한정합니다.

### 924.5 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. 924.1 에 "`nextdev_private/` 는 x86·m68k 스테이지에 통째로 들어간다" 고 적었습니다. `stage_headers.py:229`·`361`·`565` 를 열어 보니 포함 닫힘을 따라 고른 파일만 들어가고, x86·m68k 스테이지 매니페스트에는 `bsd/sparc/reboot.h` 가 없습니다. 틀린 인과를 지우고 §811 선례(SPARC 덮어쓰기)만 남겼습니다.
2. 상태 줄을 '두 상태 줄이 같음' 으로 적었습니다. 상태는 명령마다 한 줄이라 c00(444)·k01(446)은 같을 수 없습니다. 앞부분 비교로 고쳤습니다.
3. 영향 집단을 221 로 적었습니다. 지금 컴파일되는 `kalloc`·`ns_timer` 가 빠져 있었습니다. 223 으로 넓혔습니다.
4. `_rb_survey` 를 대화 안에서만 돌리고 남기지 않았습니다. `scratch/p924/_rb_survey.py`·`.out` 으로 남겼습니다(주석을 빼고 다시 셈, 결과 같음).
5. §920 의 기호 관문(COMMON 허용)과 단일 명령 run 검사를 그대로 쓸 생각이었습니다. 이 단위에 맞게 좁히고, 여러 명령 run 의 색인 검사를 더했습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| `nextdev_private` 는 통째로 복사되지 않음 | `stage_headers.py:220–240`(`bsd_pick`), `:355–368`(닫힘 걷기), `:558–572`(고른 파일만 복사) 열람; 세 매니페스트의 `reboot.h` 행(python) | ✅ 내 오류 1 |
| i386 `reboot.h` 는 x86 G1X·m68k 스테이지에 있음 | `m3p809-g1x-stage`·`m4p832-stage` 매니페스트(python) | ✅ 사실 |
| 상태는 명령마다 한 줄, 앞부분 비교 필요 | `m3p832-cc/out/_log/status`(442 줄, `00 0`·`01 0`…); `kr_run.py:326–329` | ✅ 내 오류 2 |
| collect 는 0 이 아닌 rc 하나에도 실패 | `kr_run.py:326–329`·`346–349` 열람 | ✅ 사실; 3 항에 반영 |
| L1 은 크기 0 절을 사유에서 건너뜀 → 절 목록을 따로 단정 | `l1_sparc.py:327–329` 열람(328 행 `if not s['size']:` 다음 `continue`) | ✅ 반영 |
| §920 기호 관문은 COMMON 을 허용함 | `m5_sparc_kalloc.py:113` 열람 | ✅ 내 오류 5, 좁힘 |
| §831 은 file·canon·sig 를 따로 적음 | `m5_sparc_vmimpact.py:206–221` 열람 | ✅ 반영(실행 영향 = canon·sig, 파일째는 따로) |
| run 경로·시각이 객체를 바꾼다고 단정하지 말 것 | 내 python: §831·§832 객체 219 파일째 같음, 로그 884/885 같음 | ✅ 사실(924.1 에 적음) |
| `-M` 출력은 이름 바꾸기와 무관 | `m3_sparc_wide.py:61–66`(`dep_line`), `143.out:22–23` 열람 | ✅ 사실 |
| `-DKERNEL_PRIVATE` 는 모든 줄에 있음 | python: 442/442 | ✅ 사실 |
| 포함 길을 `kern_xxx` 에서 직접 보일 것 | `143.out:22–23` 열람(다른 객체의 길) | ✅ 반영(`kern_xxx` `-M` 줄 추가) |
| `strip_arms` 는 표지 달린 지시문만 앎 | `m5_sparc_vmkern.py:51–70` 열람 | ✅ 반영(`k02` 글을 정확히 적음) |
| `COMPAT` 서술을 이 줄로 한정 | `kern_xxx.c:184`, d1 줄(`-DCOMPAT` 없음) 열람 | ✅ 반영 |
| `kalloc`·`ns_timer` 는 221 밖 | `m3p921-cc.cmd`·`m3p923-cc.cmd` 열람(각 RUN 하나) | ✅ 내 오류 3 |
| 924.1 의 수·SHA·크기·값·x86 기호 | 내 python(`_facts.out`), `_orig_gap.out` | ✅ 사실(codex 도 같은 값) |
| 바탕 스테이지 891 파일 전부를 매니페스트와 맞댈 것 | 설계 | ✅ 반영 |
| 음성 시험·독립 검증·기록 해시 목록을 넓힐 것 | 설계 | ✅ 반영(6·7·5 항) |
| `k01` 은 지지여도 영향이 있으면 고르지 않음 | 설계 | ✅ 반영 |
| 포함 길 `sys/reboot.h:117` | 스테이지·07 `sys/reboot.h` 를 python 으로 읽음: `#import <bsd/machine/reboot.h>` 는 118 행 | ❌ 줄 번호 틀림(924.1 은 118) |
| `LOCK.owner` 파일만으로는 점유 아님 | `ls 08_build/runs/LOCK`(없음) | ⏭️ 행동 불변(스크립트는 `LOCK` 만 봄) |

### 924.6 결과(2026-11-17; 07 변경 없음, 실기는 컴파일만)
내 오류(먼저): 코딩 전 오류 다섯은 924.5 에 적었습니다(`nextdev_private` 통째 복사라는 틀린 인과, 상태 줄 비교, 집단 221, 남기지 않은 조사, §920 관문의 COMMON 허용). 코딩 중에는 도구 첫 글의 다섯 곳(`valid` 의 k01 검사, `-M` 출력 줄 비교, 함수 범위의 형, EXPECT 비교, 호출 인자)을 실행 전에 고쳤습니다. 독립 검증은 첫 실행에서 모두 통과했습니다.

- **도구**: `10_tools/reconstruction/m5_sparc_kxxx.py` 와 `test_m5_sparc_kxxx.py`(7 시험 통과)를 두었습니다. 앞 도구는 고치지 않았습니다(§923 기록의 도구 SHA 와 같음, 독립 검증에서 확인). 그래서 회귀는 돌리지 않았습니다.
- **실기**(`scratch/p924/run924.sh`, 출력 `run924.out`):
  - run 셋 `m5p924-sparc-c00`(444 명령)·`-k01`(446)·`-k02`(2) 모두 모든 명령이 0 으로 끝났고 게시되었습니다.
  - 지문은 앞과 뒤가 같고, §923 뒤와 같습니다.
- **판정**(기록 `09_validation/reconstruction/m5-sparc-kxxx-924-20261117.json`, SHA `74f3f195…`, 두 번 돌려 바이트째 같음):
  - `k01`(머리 꼴)·`k02`(소스 꼴) 모두 **지지**입니다. L1 사유 없는 `OBJECT_MATCH` 입니다.
    - 절은 `__text` 584 B 하나이고, 0xf0013884 에 놓입니다.
    - 함수 일곱의 이름·차례·범위가 원본 `save` 경계와 같고, 모두 `MATCH`(바이트·참조 차이 0, 미검증 0)입니다.
    - 기호는 외부 텍스트 일곱(원본 자리)과 x86 과 같은 외부 미정의 열하나입니다. 더해진 점 이름은 없습니다.
    - `kern_xxx` 의 `-M` 출력이 `src/src/bsd/sparc/reboot.h` 를 거치고, stderr 는 0 B 입니다(x86 과 같음).
  - 두 객체는 STABS 밖(canon·sig)에서 같고, 파일은 다릅니다(`k02` 는 소스 줄이 3 줄 밀림, 예측대로).
  - **영향**(`k01` 머리): 223 객체(221 + `kalloc` + `ns_timer`)가 대조 `c00` 과 짝마다 파일째 같습니다. 공유 명령 0–443 의 상태와 `.err`·`.out` 로그도 모두 같습니다.
  - 고를 수 있는 것은 `k01`·`k02` 이고, 차례로 `k01` 입니다.
- **독립 검증** `scratch/p924/verify924.py`(출력 `verify924.out`) **15/15**:
  - 07·SDK 사본·덮어쓰기 트리가 그대로임을 보았습니다.
  - 두 스테이지 글을 스스로 구성했습니다. 명령 줄도 §815·§921·§923 줄과 §811 진단 줄에서 스스로 만들었습니다.
  - run 무결성과 지문을 확인했습니다. 223 짝과 로그는 파일로 맞댔습니다.
  - 원본 행(`save` 일곱, 이름 자리, 0xf0013a78 `sethi 0x100000`)을 직접 풀었습니다.
  - 두 객체의 절·기호(x86 은 스스로 쓴 리틀엔디언 판독기로 대조)를 보고, `__text` 전 낱말을 재배치를 엄격히 풀어 원본과 맞댔습니다.
  - 자체 시험(비트 하나, 재배치 대상 하나)으로 판정이 차이를 잡음을 확인했습니다. 기록·결론, 앞 도구 불변, 앞 검증기 25 개(§923 뒤와 같음)도 확인했습니다.
- **한계**:
  - SPARC 컴파일만 했습니다. 링크·부팅과 x86·m68k 컴파일은 하지 않았습니다.
  - 두 꼴이 같은 코드를 내므로, 원래 철자와 머리의 자리는 바이트로 가려지지 않습니다.
  - 영향 측정은 223 객체 집단의 컴파일 단계에 한정됩니다.
- **다음**: 반영 꼴은 사용자가 정합니다(D234). 정한 뒤 §925 에서 반영합니다. 머리 꼴이면 SPARC 덮어쓰기 `07_kernel/v183.34/sparc/src/bsd/sparc/reboot.h`(§811 `reg.h`·`spl.h` 꼴, `OVLFROM` 등록)를, 소스 꼴이면 `07_kernel/v183.34/sparc/src/bsd/kern/kern_xxx.c` 를 생각합니다. 07 은 그대로 둡니다.
- **D234**(사용자 확정, 2026-11-17): 머리 꼴(`k01`), SPARC 덮어쓰기 `07_kernel/v183.34/sparc/src/bsd/sparc/reboot.h`(`OVLFROM` 등록). §925 에서 반영합니다.
