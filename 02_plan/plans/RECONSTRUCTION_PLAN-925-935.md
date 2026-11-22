# 커널 소스 복원 작업계획 — 보관 §925–935

`02_plan/RECONSTRUCTION_PLAN.md` 의 §925–935(SPARC M5 잔여의 반영과 탐침: `kern_xxx` 반영(D234), `vm_unix` 의 첫 컴파일·`_procdup` 탐침·반영(D235), `mach_process` 탐침·반영(D236); M4 범위 조사(§931, D237·D238), 첫 M4 단위 libc 문자열 함수 여섯의 탐침(§932–§934, D239–D242)과 반영(§935))를 절 번호·내용 그대로 옮긴 보관본입니다(2026-11-22, D026 방식, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 본문은 `---` 아래부터입니다.

---

## 925. M5-SPARC-107 — D234 반영: `bsd/sparc/reboot.h` SPARC 머리 덮어쓰기(§924 `k01`), 223 + `kern_xxx` 전체 재컴파일(코딩 전 계획, 2026-11-17; 실기는 컴파일만, 07 본 트리 불변)

### 925.1 사실(python; `scratch/p925/_facts.out`, `_latest.out`)
- **D234**: 머리 꼴(`k01`)을 SPARC 덮어쓰기 `07_kernel/v183.34/sparc/src/bsd/sparc/reboot.h` 에 두고, `stage_sparc.py` `OVLFROM` 에 등록합니다. `kern_xxx.c` 는 07 그대로입니다.
- **덮어쓰기 글**: §924 `k01` 스테이지 파일(33 줄, SHA `cb95f420…`)에서 표지 `plan 924 (SPARC)` 하나(25 행, 묶음의 설명 주석)를 `plan 925 (SPARC)` 로 바꾼 글입니다. 33 줄, SHA `167a527d…` 이고, SDK 사본(23 줄, `8bb7e436…`)과의 차이는 +10/−0(22–31 행 묶음)입니다. 번호를 924 로 되돌리면 `k01` 파일과 같습니다. 바뀐 줄은 주석 하나이고 줄 수·줄 위치는 그대로입니다.
- **스테이징**: 머리 파일은 `SPARC_C` 가 아니라 `overlay_kind` 의 'header' 갈래로 들어갑니다(`stage_sparc.py:1940–1943`). 첫 계획을 `OVLFROM` 에 적지 않으면 기본값 811 이 되어 앞 계획 스테이지마다 들어갑니다. 바탕 `m3p809-stage` 에 SDK 사본이 있으므로 `replaced` 에 들어갑니다(반영 뒤 891 경로, `replaced` 60·`added` 9 예상).
- 덮어쓰기 트리를 걷는 도구는 `stage_sparc.py` 뿐이고(전수 검색), 트리를 걷는 옛 검증기는 `verify811` 입니다.
- **바탕 스테이지** `m3p923-stage`: 매니페스트 SHA `58b50f2e…`, 파일 891, `replaced` 59·`added` 9. 관문 기록 `m3p923/gates/gates.json` 은 56 개이고 `sparc923` 은 없습니다.
- **지금 상태의 재현**(`_latest.py`): `m3p815-cc`…`m3p923-cc` 반영 run 42 개를 계획 차례로 겹친 단위별 가장 새 객체 223 개가 §924 대조 `c00`(지금 스테이지에서 새로 컴파일) 객체와 모두 파일째 같습니다. §924 `k01` 의 223 객체도 `c00` 과 파일째 같았습니다.
- §924 기록 SHA `74f3f195…`, `k01` `kern_xxx` 객체 SHA `b59966b8…`. §923 반영 기록의 221 집계 189/28/2/2, 잔여 장부(미컴파일 3, CBI 2). 지문 기준 `m5p924/tools-post.txt`(`999e6571…`).
- **앞 검증기**: 앞 결과 파일을 덮어쓰는 것은 `verify921`·`verify923`·`verify924` 셋입니다(`after.out` 전수 검색). 셋의 지금 출력(22·24·26 개)을 `scratch/p925/p921-sweep`·`p923-sweep`·`p924-sweep` 에 바이트째 보존했습니다. `verify924` 의 앞 검증기 묶음은 25 개(811, 893–923)입니다. 계획 811–924 의 검증기 파일 전부가 아니라, §923·§924 가 써 온 그 묶음입니다.
- **반영 뒤 예상**(술어를 읽어 예측; 실행으로 확인함): `verify811` 79 → 80 검사, BAD 28 그대로(새 파일은 '프로젝트 글만' 통과). `verify923` 18/18 → 15/18(PROVENANCE `:407` 의 '뒤 한 행', MODIFICATIONS·README `:421`·`:424`, 앞 검증기 `:474` 의 811 기대). `verify924` 15/15 → 12/15(덮어쓰기 없음 `:108`, 도구 `:406`, 앞 검증기 `:420`). 그 밖은 결과 줄이 그대로입니다.

### 925.2 방법(§921·§923 꼴 + 전체 재컴파일)
1. **덮어쓰기 파일**: `stage_sparc.rb_build(SDK 사본, 925)` 로 만듭니다. 차이 `06_reconstruction/evidence/sparc-reboot_h.diff`(SDK 사본 → 덮어쓰기, difflib, +10/−0).
2. **`stage_sparc.py`**:
   - `OVLFROM['src/bsd/sparc/reboot.h'] = 925`; 상수 `STAGE_923`·`STAGE_923_SHA`(`58b50f2e…`)·`RB`·`RB_SDK_SHA`·`RB_PROBE`(`m5p924-k01-stage`)·`RB_PROBE_SHA`(`cb95f420…`).
   - `rb_build(sdk_text, n)`: SDK SHA·23 줄·앵커(19 행 `Empty file (publicly)`, 21–23 행)를 단정하고 1–21 행 + 묶음 10 줄(표지 `plan n (SPARC)` 하나, `RB_COMMAND 0x00100000` 만, `RB_NOFP` 없음) + 22–23 행.
   - `rb_restore(text, sdk)`: `text == rb_build(sdk, 925)` 일 때만 SDK 사본을 돌려줍니다(묶음의 자리·글·표지 하나를 모두 요구).
   - `rb_number_back(text)`: `text == rb_build(SDK, 925)` 를 요구하고 `plan 925 (` → `plan 924 (`.
   - `precheck_925`: `m3p923-stage` 매니페스트 SHA 고정, 같은 경로, 내용은 `RB` 만 다름; 그 파일 = `rb_build(바탕 파일, 925)`, 되돌리면 바탕 파일(= SDK SHA); 번호 되돌림 = `k01` 파일(SHA 고정); 출처는 SPARC 덮어쓰기.
   - `ts`·`pre` 사슬 맨 앞에 `PLAN >= 925`; 관문에 `(923, STAGE_923)`(계획 828–925); 허용 계획에 925; 문서 문단.
3. **시험** `test_stage_sparc.py`: 묶음 안 한 글자·표지 빠짐·'plan 924' 남음·`RB_NOFP` 더함·SDK 사본 바뀜 음성; 앞 계획(811–923)은 이 파일을 'skip', 925 는 'header'; `precheck_925` 양성·음성(다른 파일 바뀜, 출처 다름, 얼린 탐침 바뀜, 바탕 매니페스트 바뀜).
4. **스테이지** `m3p925-stage`, **관문** `08_build/artifacts/m3p925/gates/gates.json`: 이름 집합 = §923 의 56 개 + `sparc923`, 모두 참.
5. **명령** `m3p925-cc`: §924 `k01` 명령의 출력 앞머리 `P924k01__` 를 `V925__` 로만 바꿉니다. RUN 446(컴파일 224 = 223 + `kern_xxx`, `-M` 222 = §815 의 221 + `kern_xxx`; `kalloc`·`ns_timer` 는 `-M` 없음), EXPECT 224. 도구가 토큰 같음을 단정합니다.
6. **실기** `scratch/p925/run925.sh`(§924 꼴): LOCK 확인, 지문 앞 = `m5p924/tools-post.txt`, run, 지문 뒤 = 앞.
7. **반영 비교** `m5_sparc_kxxx.py adopt-cmd`·`adopt-compare`(§924 상수·동작은 그대로):
   - 전역(07·SDK·이미지 SHA, 덮어쓰기 SHA = `rb_build` 글, 지문), run 무결성(§924 의 검사 + 상태 색인·rc·출력 매니페스트), 스테이지 매니페스트(`plan` 925, 사전 검사 셋 참, `replaced` 에 `RB` 한 번, 출처), 관문 이름 집합·모두 참.
   - **기준 둘**(열쇠 집합 223 이 같아야 함): (a) §924 `c00`; (b) 단위별 가장 새 반영 객체 — 반영 run 42 개의 이름 목록을 도구 상수로 고정하고(DONE·FAILED 없음·게시 확인, 한 run 안 열쇠 중복 거부), 단위마다 run·경로·SHA 를 기록합니다.
   - 223 객체가 두 기준과 짝마다 파일째 같고, 공유 명령 0–443 의 상태·`.err`·`.out` 이 `c00` 과 같아야 합니다.
   - `kern_xxx`: §924 판정 함수(`judge`·`symbol_gate`)로 '지지'; `-M` 출력에 `src/src/bsd/sparc/reboot.h`; §924 `k01` 객체와 **파일째 같음을 요구**합니다(다르면 멈추고 차이를 밝힘; canon·sig 같음은 따로 적음).
   - 221 집계: 221 객체가 가장 새 반영 객체와 파일째 같으므로 §923 기록의 집계가 그대로입니다(189/28/2/2, 분모 221 그대로). 잔여 장부(따로): `kern_xxx` OBJECT_MATCH, `kalloc`·`ns_timer` CBI, `mach_process`·`vm_unix` 미컴파일.
   - 문서: PROVENANCE 1 행(7 칸; 종류 `nextdev-os42+authored`; 출처 SPARC SDK `/NextDeveloper/Headers/bsd/sparc/reboot.h` SHA `8bb7e436…`(`s4c-nextdev-headers-20261002.json`); 고지 'license TBD (D017); no notice present in the SDK file'; 바뀜 칸에 D234·묶음·값의 원본 근거(0xf0013a78)·이름 근거(SDK m68k `reboot.h:23`)·차이 파일·파일 SHA; 증거 칸에 §924·§925 기록), MODIFICATIONS 1 행, README 46 행 끝에 한 문장. 도구가 행 내용을 단정합니다.
   - 기록 `09_validation/reconstruction/m5-sparc-kxxx-adopt-20261117.json`(두 번 같음): 입력 해시(명령·run 매니페스트·지문·관문·기준 목록과 단위별 대응·§924 기록), 두 비교, `kern_xxx` 판정, 문서 검사, 도구 해시.
8. **시험** `test_m5_sparc_kxxx.py` 에 더함: 기준 목록(빠진 run, 목록 밖 run, 열쇠 중복·빠짐), 명령 대응(접두 틀림), 상태 rc·색인 중복, 로그 다름, 출력 매니페스트 항목 틀림, 관문 이름 빠짐·거짓, PROVENANCE 칸 틀림, 파일째 같음과 canon·sig 같음의 구별.
9. **회귀** `scratch/p925/regress.py`: §923 의 75 개 + `m5_sparc_nstimer.py adopt-compare`(923) + `m5_sparc_kxxx.py compare`(924) = 77 개. 출력은 새 자리(`scratch/p925/re*.json`, 미리 있으면 거부), rc 0 필수, 도구 칸 밖이 기록과 같아야 합니다. 도구 칸은 §923 회귀 출력(`scratch/p923/re*.json`; 새 두 개는 기록)과 비교해 달라진 이름이 `stage_sparc.py`·`m5_sparc_kxxx.py` 안이어야 합니다.
10. **독립 검증** `scratch/p925/verify925.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음):
    - 07 본 트리·`nextdev_private`·SDK 사본 불변, 덮어쓰기를 SDK 사본에서 스스로 구성(= `k01` 파일, 번호만), 차이 파일 재생성.
    - 스테이지(= `m3p923-stage` 에서 그 파일만, 매니페스트 숫자), 관문 이름 집합, 지문, run 무결성, 명령 줄을 스스로 만듦(§924 `k01` 줄에서 이름만).
    - 223 짝(§924 `c00` 과 스스로 고른 가장 새 반영 객체)과 로그. `kern_xxx` 객체는 절 집합·기호·원본 자리·재배치 모두 소비·`__text` 전 낱말을 스스로 풀어 지지를 스스로 정하고, `k01` 객체와 파일째 같음을 봅니다. 자체 시험을 둡니다.
    - 집계·잔여, PROVENANCE·MODIFICATIONS·README·D234 행, 기록 재현, 도구(바뀐 것은 `stage_sparc.py`·`m5_sparc_kxxx.py`·그 시험 둘만).
    - 앞 검증기: `verify924` 하나를 돌립니다(그 안에서 앞 25 개가 돎). 돈 뒤 `scratch/p921`·`p923`·`p924` 의 새 출력을 `scratch/p925/sweep-after/` 로 옮겨 두고, 보존한 925 전 출력과 검사 줄마다(상태와 검사 이름) 맞댑니다. 바뀌어도 되는 것은 925.1 의 예상 목록뿐입니다(811 의 새 OK 한 줄과 수, 923 의 셋, 924 의 셋). 정보 줄의 차이는 적습니다.

### 925.3 하지 않는 것
- 07 본 트리·`nextdev_private/`·SDK 사본·공통·m68k 덮어쓰기 변경, `kern_xxx.c` 덮어쓰기, x86·m68k 컴파일, 링크, 커밋, `mach_process`·`vm_unix`.
- 앞 검증기·앞 기록은 고치지 않고, 시간 의존 검사의 결과를 적습니다.

### 925.4 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. 명령 수 설명을 "223 객체의 컴파일·`-M` 444" 로 적었습니다. python 으로 세니 컴파일 224·`-M` 222(`kalloc`·`ns_timer` 는 `-M` 없음)입니다. 고쳤습니다.
2. "`verify924` 하나로 앞 검증기를 모두 대신한다" 고 적었습니다. 그것은 그 25 개 묶음일 뿐입니다. 또 `verify921`·`923`·`924` 가 앞 출력을 덮어쓰므로 기준이 움직입니다. 925 전 출력을 셋 모두 보존하고, 맞대는 기준을 그 보존본으로 고정했습니다.
3. `kern_xxx` 를 `k01` 과 "파일째 또는 canon·sig 같음" 으로 받을 생각이었습니다. canon·sig 는 STABS 를 빼므로, 파일째 같음을 요구로 바꿨습니다.
4. `_latest.py` 를 기준으로 그대로 쓰려 했습니다. run 상한·목록·DONE 확인·중복 거부가 없어, 반영 run 자신이 기준이 될 수 있습니다. 도구 상수로 고정합니다.
5. 관문을 '57 개 모두 참' 으로 적었습니다. 이름 집합(§923 56 + `sparc923`)으로 바꿨습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 925.1 의 SHA·줄 수·+10/−0·25 행·번호 되돌림 | 내 python(`_facts.out`) | ✅ 사실(같은 값) |
| 명령은 컴파일 224·`-M` 222 | python: `m5p924-sparc-k01.cmd` RUN 446, ` -c ` 224, ` -M ` 222 | ✅ 내 오류 1 |
| `verify923` 은 407·421·424·474 행으로 15/18 | `verify923.py` 의 네 줄 열람(뒤 한 행 `count('\n') == 1`, README `endswith`, EXPECT 811 `SOME BAD 79`) | ✅ 사실(예상에 적음, 실행으로 확인) |
| `verify924` 는 108·406·420 행으로 12/15 | `verify924.py` 세 줄 열람 | ✅ 사실 |
| `verify811` 은 80 검사·BAD 28 | `verify811.py:14–55` 열람(새 파일은 '프로젝트 글만' 검사로 감; 머리에 Apple·Carnegie·Darwin 글 없음) | ✅ 사실(내 예상과 같음) |
| 앞 출력을 덮어쓰는 검증기 셋, 기준이 움직임 | `after.out` 전수 grep(921·923·924 만) | ✅ 내 오류 2, 셋 보존 |
| `verify924` 의 앞 비교는 약함(끝 줄·90 자) | `verify924.py:411–420` 열람 | ✅ 반영(검사 줄마다 비교) |
| `_latest.py` 는 상한·목록·검사 없음 | `_latest.py:4–19` 열람 | ✅ 내 오류 4 |
| canon·sig 는 STABS 를 뺌 | `m5_sparc_probe.py:264–273` 열람(앞 절에서) | ✅ 내 오류 3 |
| 관문은 이름 집합으로 | python: §923 관문 56, `sparc921` 있음·`sparc923` 없음 | ✅ 내 오류 5 |
| `OVLFROM` 등록이 앞 스테이지를 지킴, 'replaced' | `stage_sparc.py:1940–1943`·`1977–1984` 열람 | ✅ 사실; 관문(앞 스테이지 재현)으로 실행 확인 |
| 트리를 걷는 다른 도구 없음 | 내 전수 grep(`v183.34/sparc` 또는 `stage_sparc` 를 쓰는 도구 47 개 가운데 덮어쓰기 트리를 걷는 것은 `stage_sparc` 뿐, 나머지는 파일 경로만) | ✅ 사실 |
| 사전 검사에 바이트 계약·SHA 고정 | 설계 | ✅ 반영 |
| 비교기 음성 시험·기록 꼴·PROVENANCE 칸을 구체로 | 설계; PROVENANCE 250·1265 행 열람 | ✅ 반영 |
| 회귀: 새 자리, rc 필수, 도구 차이 허용 목록 | `scratch/p923/regress.py:14–22` 열람(있는 출력을 읽고 `tools` 를 통째로 뺌) | ✅ 반영 |
| 바뀐 줄은 주석 하나라 객체 차이의 이유 없음; 같음은 측정할 것 | 내 python(줄 수·자리 같음) | ✅ 사실; 파일째 같음을 요구 |
| 실행 시간 '약 3 시간'·'반' 은 기록 없음 | 실행 중 `ps` 경과(2:26 에 마지막 하나 남음)로 본 값, 기록은 없음 | ⚖️ 추정으로만 적음 |

### 925.5 결과(2026-11-18; 실기는 컴파일만, 07 본 트리 불변)
내 오류(먼저):
1. 코딩 전 오류 다섯은 925.4 에 적었습니다(명령 수 설명, `verify924` 하나로 모두 대신한다는 말과 움직이는 기준, canon·sig 로 받으려던 것, 고정하지 않은 가장 새 객체 목록, 관문 수만 센 것).
2. 코딩 중: 새 시험 `test_reboot_restore` 가 `re` 를 들이지 않아 첫 실행이 오류 하나로 끝났습니다(`test_stage_sparc.out.run1`, 63/64). 시험 글만 고쳤습니다.
3. 실기 스크립트를 §924 스크립트에서 바꿔 만들려다, 내 단정(`'p924/'` 없음)이 지문 기준 경로 `m5p924/tools-post.txt` 와 부딪혀 멈췄습니다. 파일은 쓰지 않았고, 스크립트를 따로 썼습니다.
4. 독립 검증 첫 실행은 사용자 요청(PC 재부팅)으로 중단했습니다(출력 0 B, `verify925.out.run1`).
5. 그 뒤 §909–924 를 보관 파일로 옮기자(2026-11-17, 사용자 지시) 계획 앞머리 검사가 맞지 않게 되어, 제 계획 검사와 앞 검증기 기대를 그에 맞게 고쳤습니다(`verify925.py.run1` → 현재).
   - 그래서 925.1 의 예상(923 15/18, 924 12/15)은 각각 계획 검사 하나가 더 거짓이 되어 923 14/18, 924 11/15 가 됩니다.
6. 둘째 실행(`verify925.out.run2`, 16/17)에서 제 허용 규칙이 너무 좁았습니다. `plan:` 이름의 검사만 허용했는데, 보관 옮김의 연쇄가 네 곳 더 있었습니다.
   - 919: 기록과 계획을 한 줄에 묶은 검사. 기록 부분은 python 으로 따로 셈해 참이었습니다.
   - 912·915·921: 안에서 돌린 앞 검증기의 결과 수를 고정한 검사. 바뀐 결과는 911(12/14→11/14)·912(17/18→15/18)·913(10/11→9/11)·914(10/12→9/12) 이고, 이들의 뒤집힘은 모두 계획 검사이거나 그 연쇄입니다.
   - 이 두 경우를 근거와 함께 명시적으로 허용하도록 고쳤습니다. 둘째 실행의 출력으로 미리 돌려 보았고, 음성 시험 둘(916 의 계획 밖 검사 뒤집기, 921 의 인용 결과 바꾸기)도 잡았습니다. 그 뒤 셋째 실행이 17/17 입니다.

- **덮어쓰기** `07_kernel/v183.34/sparc/src/bsd/sparc/reboot.h`(33 줄, SHA `167a527d…`): SDK 사본 1–21·22–23 행 + `KERNEL_PRIVATE` 묶음 10 줄(표지 `plan 925 (SPARC)` 하나, `RB_COMMAND 0x00100000`). 차이 `06_reconstruction/evidence/sparc-reboot_h.diff`(+10/−0). PROVENANCE 1 행(`nextdev-os42+authored`), MODIFICATIONS 1 행, README 46 행 한 문장.
- **도구**:
  - `stage_sparc.py` 에 `OVLFROM` 등록(925), `rb_build`·`rb_restore`·`rb_number_back`·`precheck_925`, `--plan 925` 를 더했습니다. 시험 64/64 입니다.
  - `m5_sparc_kxxx.py` 에 `adopt-cmd`·`adopt-compare`(고정한 반영 run 42 개, `accept925`)를 더했습니다. 시험 11/11 입니다.
- **스테이지** `m3p925-stage`: 891 경로, `replaced` 60(새 머리 한 번)·`added` 9, 사전 검사 3/3. **관문** 57 개(§923 의 56 + `sparc923`) 모두 참.
- **run** `m3p925-cc`: 446 명령 모두 0, 게시. 지문은 앞뒤가 같고 §924 뒤와 같습니다.
- **판정**(기록 `09_validation/reconstruction/m5-sparc-kxxx-adopt-20261117.json`, SHA `8976bf8d…`, 두 번 돌려 바이트째 같음): `expected` 참.
  - `kern_xxx`: 사유 없는 `OBJECT_MATCH`(584 B, 0xf0013884, 함수 일곱 `MATCH`), §924 `k01` 객체와 파일째 같음. 분류 OBJECT_MATCH.
  - 223 객체(221 + `kalloc`·`ns_timer`): §924 `c00` 과, 그리고 고정한 반영 run 42 개의 가장 새 객체와 모두 파일째 같습니다. 공유 명령 0–443 의 상태·로그도 `c00` 과 같습니다.
  - 221 집계 189/28/2/2 그대로(분모 221). M5 잔여 장부: OBJECT_MATCH 1(`kern_xxx`), CBI 2(`kalloc`·`ns_timer`), 미컴파일 2(`mach_process`·`vm_unix`).
- **회귀** `scratch/p925/regress.py` 77 개 모두 도구 칸 밖에서 기록과 같습니다. 도구 칸의 차이는 `stage_sparc.py`(35)·`m5_sparc_kxxx.py`(1) 뿐입니다.
- **독립 검증** `scratch/p925/verify925.py`(출력 `verify925.out`) **17/17**(셋째 실행):
  - 07·`nextdev_private`·SDK 사본 불변, 덮어쓰기와 차이 파일을 스스로 다시 만들었습니다.
  - 스테이지·관문 이름 집합·지문·명령 줄·run 무결성을 보았고, 223 짝과 가장 새 반영 객체를 스스로 골라 맞댔습니다.
  - `kern_xxx` 를 엄격히 풀어 지지를 스스로 정했고, 자체 시험을 했습니다.
  - 기록·문서·도구·계획을 확인했습니다.
  - 앞 검증기: `verify924` 를 돌리고, 그 25 개의 출력을 925 전 보존본과 검사 줄마다 맞댔습니다. `verify924` 는 FAILURES 11/15(덮어쓰기 없음·도구·앞 검증기·계획), 811 은 SOME BAD 80(BAD 28, 새 머리는 '프로젝트 글만' 통과), 923 은 FAILURES 14/18(PROVENANCE·MODIFICATIONS/README·앞 검증기·계획)입니다. 나머지는 보관 옮김으로 생긴 계획 검사와 그 연쇄만 바뀌었습니다(911–922). 새 출력은 `scratch/p925/sweep-after/` 에 두었습니다.
- **한계**:
  - SPARC 컴파일만 했습니다. 링크·부팅과 x86·m68k 컴파일은 하지 않았습니다.
  - 머리의 원래 자리와 철자는 바이트로 가려지지 않습니다.
  - 앞 검증기의 시간 의존 검사(811 의 수, 923·924, 보관 옮김으로 거짓이 된 계획 검사)는 고치지 않았습니다.
- **다음**: M5 잔여의 남은 둘 `mach_process`(`PSL_T`, 기계 의존)·`vm_unix`(첫 컴파일), 그 뒤 M4.

## 926. M5-SPARC-108 — M5 잔여 넷째 `vm_unix`: 07 글 그대로의 첫 SPARC 컴파일과 판정, 전처리 매크로 진단(코딩 전 계획, 2026-11-18; 07 변경 없음, 실기는 컴파일만)

### 926.1 사실(python·열람; `scratch/p926/_facts.out`, `_facts1.out`, `_facts2.out`)
- **차례**: M5 잔여의 남은 둘 가운데 `vm_unix` 를 먼저 합니다. 07 글을 고치지 않고 맞을 수 있는 단위이고, `mach_process` 는 SPARC 에 없는 `PSL_T`(단일 걸음 비트) 때문에 기계 의존 코드를 원본 바이트로 써야 할 수 있어 위험이 더 큽니다.
- **07** `07_kernel/src/vm/vm_unix.c`: 724 줄, SHA `69ee5717…`, PROVENANCE 575 행(NeXTMach `mk-108.1/vm/vm_unix.c`, plan 221 작성 줄). 공통·SPARC·m68k 덮어쓰기는 없습니다. 지금 스테이지 `m3p925-stage`(매니페스트 SHA `10d7eee0…`)의 파일은 07 과 같습니다.
- **SPARC 에서 컴파일된 적이 없습니다**. §809 의 대상 고르기 `m3_sparc_wide.targets()`(`m3_sparc_wide.py:82–85`)는 `sparc-text-objects.tsv` 에서 x86 분류가 `contiguous` 인 행만 받는데, `vm_unix` 는 `split` 입니다(162 행). 그 바탕에는 M2 행 227 의 x86 `machdep/i386/fault_copy.c` 와의 충돌이 있습니다. `m3p815-cc.cmd`·§811 진단 줄에도 없습니다. G1X 에는 `-M`·`-c` 줄이 하나씩 있습니다.
- **원본 행**: 0xf0089dc8–0xf008a708(2,368 B), 함수 24 개(`save` 경계 = 기호): `_useracc` 80 · `_vslock` 64 · `_vsunlock` 204 · `_subyte` 40 · `_suibyte` 40 · `_fubyte` 44 · `_fuibyte` 44 · `_suword` 40 · `_fuword` 44 · `_suiword` 40 · `_fuiword` 44 · `_swapon` 12 · `_procdup` 364 · `_chgprot` 76 · `_unix_pid` 64 · `_task_by_unix_pid` 200 · `_task_by_pid` 96 · `_vm_object_special` 236 · `_device_pagein` 24 · `_device_pageout` 24 · `_device_dealloc` 56 · `_fake_u` 244 · `_gc_init` 28 · `_gc_control` 260. 바로 뒤 0xf008a708 은 `_vm_user_init` 입니다.
- **함수 열은 m68k 와 같고 x86 과 다릅니다**: m68k `M4_vm_unix.o`(`__text` 2,078 B, `__cstring` 137 B)는 같은 24 이름·같은 차례입니다. x86 `L2_160__vm_unix.o`(`__text` 1,976 B, `__data` 137 B)는 `_subyte`…`_fuiword` 여덟이 없는 16 개입니다.
  - 07 의 그 여덟은 235 행 `#if defined(sun) || BALANCE || defined(i386)` 의 `#else` 쪽(237–305 행)에 있습니다. `sun`·`i386` 이 정의되지 않고 `BALANCE` 가 거짓이면 07 글 그대로 여덟이 들어갑니다(예측; 객체와 전처리 진단으로 확인).
  - 그 밖에 값이 객체를 바꾸는 조건: `NeXT`(212·336·348·388 행), `MACH_XP`(463–629 행; 스테이지 `generated/mach_xp.h` 는 0), 그 안의 `sun`(552 행), `lint`(228 행), `MACH_SLOCKS`(= `NCPUS > 1 || MACH_LDEBUG || DRIVERKIT`, `kern/lock.h:66`; 스테이지 `DRIVERKIT 1`).
- **기호**(`_facts2.py`): 미정의는 x86·m68k 각 42, 공통 40. m68k 에만 `_copyin`·`_copyout`(여덟 함수가 부름), x86 에만 `_splsched`·`_splx`(`fake_u` 670·674 행이 부름; SPARC SDK `kernserv/sparc/spl.h:27·50` 도 함수로 선언, SPARC `machspl.h` 는 형만 줌). COMMON 은 x86 14·m68k 15, 공통 13(같은 크기). x86 에만 `_gc_lock`(688 행 `decl_simple_lock_data`; `MACH_SLOCKS` 참이면 생김), m68k 에만 `_pv_head_table`·`_pv_list_zone`(m68k 덮어쓰기 `machdep/m68k/pmap.h:59–60` 에만 정의, SPARC `pmap.h` 에는 없음). 자료·지역 텍스트 기호는 없습니다.
- **stderr**: x86(`s6ln-g1a` `319.err`)·m68k(`m7p787-cc1` `86.err`) 모두 154 B 로 바이트째 같습니다(함수 문맥 줄 + 627 행 `kfree` 경고 줄).
- **`-E -dM` 선례**: `s5p2-pre-2` 의 i386 `-traditional-cpp -E -dM src/probe/empty.c` 가 상태 0 으로 매크로를 냈습니다. 이번에는 `vm_unix.c` 전체를 전처리하므로 출력은 컴파일러 미리 정의가 아니라 파일 끝의 매크로 상태입니다(파일 안 `#undef u_comm`…`u_cru` 649–679 행의 아홉 포함).
- 바탕은 `m3p925-stage` 그대로이고(새 스테이지 없음), 지문 기준은 `m3p925/tools-post.txt` 입니다.

### 926.2 방법(새 도구 `10_tools/reconstruction/m5_sparc_vmunix.py`; §924 `m5_sparc_kxxx.py` 꼴; 앞 도구는 고치지 않음)
1. **명령**(도구가 221 줄 재현과 G1X 줄을 단정):
   - `m5p926-sparc-a00`: `vm_unix` 의 `-M` 줄(`dep_line`)과 컴파일 줄(`sparc_line(G1X 줄, False, 'stage/P926a00__L2_160__vm_unix.o')`), EXPECT 하나.
   - `m5p926-sparc-dm`(진단, 따로 run, EXPECT 없음): 같은 깃발의 `-E -dM src/src/vm/vm_unix.c`(출력 `00.out`).
2. **실기** `scratch/p926/run926.sh`(§925 꼴): LOCK 확인, 지문 앞 = `m3p925/tools-post.txt`, run `a00` → `dm`, 지문 뒤 = 앞.
   - `a00` 의 collect 가 실패하면, 그 실패가 컴파일 줄(색인 01) 하나의 종료 값과 빠진 EXPECT 뿐일 때만 계속합니다(컴파일 실패로 적음). 그 밖의 collect 실패는 멈춥니다.
   - `dm` 의 collect 실패도 명령 00 의 종료 값 하나뿐일 때만 계속합니다(진단 실패로 적음). 어느 경우에도 뒤 지문은 받습니다.
3. **판정**(`compare`):
   - 전역: 07·이미지 SHA, 바탕 스테이지 매니페스트 SHA·파일 = 07, 지문.
   - run 무결성(§924 의 검사: 입력·도구·준비 원본·정규 파일·DONE·FAILED·run 줄·상태 색인·출력 매니페스트), 게시 여부와 로그 자리.
   - 진단 기대(실행 비교와 따로 적음): 컴파일 stderr = x86 `319.err` 바이트째(예측), `-M` 의 stderr 0 B·출력에 `src/src/vm/vm_unix.c`.
   - 기호(정확한 기대): 외부 텍스트 24 = 원본 이름, 자리 = 원본 오프셋. 외부 미정의(값 0)는 정확히 44(공통 40 + `_copyin`·`_copyout`·`_splsched`·`_splx`)이고, 그 밖에는 외부 미정의 점 이름 다섯(§920.6)만 허용합니다. COMMON(외부)은 정확히 14(공통 13 + `_gc_lock`), 크기는 x86 크기의 8 올림(§920.6; 4→8, 272·192·8 그대로). `_pv_head_table`·`_pv_list_zone`, 자료·ABS·지역 텍스트·지역 미정의는 없어야 하고, 중복도 없어야 합니다. 어긋나면 그 이름을 적고 '무효'(관문)로 둡니다.
   - 절: 판정에 앞서 절 목록을 읽습니다.
     - `__TEXT,__text` 2,368 B 와 `__DATA,__data` 만이면(빈 절 없음) 지지 판정으로 갑니다.
     - `__DATA,__bss` 가 더 있으면 '`__bss` 갈래' 입니다. 이 갈래도 같은 기호·자리·바이트·참조 검사를 다 하고, L1 사유가 `__DATA,__bss: unverified` 하나뿐이면 '텍스트·데이터 지지, `__bss` 미검증' 으로 적고 멈춥니다(§825 방법은 다음 절).
   - 지지: L1 사유 없는 `OBJECT_MATCH`, 배치 `__text` 0xf0089dc8, 함수 열 24 의 이름·차례·범위 = 원본 `save` 경계, 모두 `MATCH`·바이트·참조 차이 0·미검증 0.
   - 지지되지 않으면 `func_report` 로 함수별 차이를 적습니다.
   - `dm` 진단: 출력 전체의 SHA 를 두고, `sun`·`sparc`·`__sparc__`·`i386`·`BALANCE`·`NeXT`·`__ARCHITECTURE__`·`MACH_XP`·`lint`·`MACH_SLOCKS`·`NCPUS`·`MACH_LDEBUG`·`DRIVERKIT` 의 정의 줄을 뽑고, 없는 이름도 적습니다.
   - 지지되면 M5 잔여 장부에서 `vm_unix` 를 OBJECT_MATCH 로 셉니다. 07 글 그대로라 덮어쓰기가 필요 없고(D064 는 원본이 요구하는 소스 차이에만 덮어쓰기를 둠), 기존 출처 기록을 그대로 씁니다. 221 집계는 그대로입니다.
4. **기록** `09_validation/reconstruction/m5-sparc-vmunix-926-20261118.json`(두 번 만들어 바이트째 같음): 입력·도구 해시, 두 run 의 상태·게시 자리·매니페스트·로그 해시, 원본 행, 참조 객체와 stderr 해시, 기호 대조, 판정, `dm` 출력 해시와 뽑은 정의, 잔여 장부.
5. **합성 시험** `test_m5_sparc_vmunix.py`: 명령(221 줄 재현, `-M`·`-dM` 줄 꼴), 기호 관문(필수 미정의·COMMON 빠짐, `pv_*` 있음, 점 이름 밖 미정의, COMMON 크기 틀림, 종류·결합 틀림, 지역 텍스트, 자료 기호, 중복), 절 목록(빈 절, `__bss` 갈래에 닿음과 그 갈래에서도 다른 검사가 걸림), 판정(자리·범위·차례 틀림, 미검증 참조, 지지·bss 만 미검증·지지 안 됨·무효), collect 실패 분류(컴파일 실패만 허용, 기반 실패 거부), `-dM` 뽑기(없는 이름 포함).
6. **독립 검증** `scratch/p926/verify926.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음):
   - 명령 줄을 G1X 줄과 §925 줄에서 스스로 만들고, run 무결성·지문·stderr 를 봅니다.
   - 원본 행(`save` 24, 이름 자리)과 객체의 절·기호(x86·m68k 는 스스로 읽음)를 보고, 기호 기대를 스스로 정합니다.
   - 지지되면 `__text`·`__data` 전부를 재배치를 엄격히 풀어 원본과 맞댑니다. 절 사이 참조도 풀고, `__data` 의 채움과 끝 조각 바이트까지 봅니다. 자료 기준은 원본의 HI22/LO10 짝에서 하나로 추론합니다.
   - 자체 시험(`__text`·`__data` 의 비트 하나, 재배치 하나), 기록·결론, 07·앞 도구 불변, 계획.
   - 앞 검증기: `verify925` 하나를 돌립니다(그 안에서 `verify924` → 앞 25). 돌리기 전에 `scratch/p921`·`p923`·`p924`·`p925` 의 지금 묶음 출력과 `verify925.out` 을 `scratch/p926/p925-sweep/` 에 해시와 함께 얼려 둡니다. 이 절은 앞 도구·07·문서를 바꾸지 않으므로 `verify925` 는 17/17 이고, 새 묶음 출력이 얼린 출력과 검사 줄마다(상태와 검사 줄) 같아야 합니다. 걸린 시간은 기록하지 않고 결과만 둡니다.

### 926.3 하지 않는 것
- 07·SDK 사본·덮어쓰기 트리·`stage_sparc.py`·앞 도구 변경, x86·m68k 컴파일, 링크, 커밋, `mach_process`.
- `__bss` 가 나오면 이 절에서 추론하지 않습니다.

### 926.4 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. 기호 관문에서 한쪽 참조에만 있는 이름을 '있어도 없어도 됨' 으로 두었습니다. `_copyin`·`_copyout` 은 여덟 함수가, `_splsched`·`_splx` 는 `fake_u` 가 부르고, `_gc_lock` 은 `DRIVERKIT 1` 로 생기며, `pv_*` 는 m68k 머리에서만 옵니다. 정확한 기대(미정의 44, COMMON 14, `pv_*` 없음)로 바꿨습니다.
2. `__bss` 를 절 목록에서 막아 놓고 '`__bss` 만 미검증' 갈래를 따로 두어, 그 갈래에 닿을 수 없었습니다. 절 목록을 먼저 읽고 갈래를 나누도록 고쳤습니다.
3. 컴파일되지 않은 까닭을 M2 행 227 의 충돌로 적었습니다. 실제 고르기는 `sparc-text-objects.tsv` 의 x86 분류 `split` 을 봅니다(`m3_sparc_wide.py:82–85`, 162 행).
4. 여덟 함수가 들어가는 조건을 `sun` 하나로 적었습니다. `i386` 이 정의되지 않고 `BALANCE` 가 거짓이어야 합니다. 또 그 밖의 조건(`NeXT`·`MACH_XP`·`lint`·`MACH_SLOCKS`)을 적지 않았습니다.
5. `_facts.out` 뒷부분(기호 대조)을 대화 안의 python 으로만 만들었습니다. `_facts2.py` 로 남겼습니다.
6. 실기 스크립트에 컴파일 실패 갈래가 없어, 실패하면 뒤 지문을 받지 못했습니다. 실패 분류를 좁게 정했습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 926.1 의 크기·`save` 24·함수 열·기호 수(42/40, 14/15/13) | 내 python(`_facts1.out`, `_facts2.out`) | ✅ 사실(같은 값) |
| 고르기는 `split` 분류를 봄 | `m3_sparc_wide.py:82–85`, `sparc-text-objects.tsv:162`(`split`) 열람 | ✅ 내 오류 3 |
| 여덟 함수 조건에 `i386`·`BALANCE` 도 필요 | `vm_unix.c:235` 열람 | ✅ 내 오류 4 |
| 다른 조건(`NeXT`·`MACH_XP`·`sun` 552·`lint`)도 객체를 바꿈 | `vm_unix.c` 의 `#if` 목록(grep), 스테이지 `mach_xp.h`(`MACH_XP 0`) | ✅ 반영(뽑을 이름에 더함) |
| `_copyin`·`_copyout` 은 필수 | `vm_unix.c:237–305` 열람 | ✅ 내 오류 1 |
| `_splsched`·`_splx` 는 SPARC 에서도 함수 | SDK `kernserv/sparc/spl.h:27·50`, SPARC `machspl.h` 열람, `vm_unix.c:670·674` | ✅ 사실 |
| `_gc_lock` 은 필수(`DRIVERKIT 1` → `MACH_SLOCKS`) | `kern/lock.h:66·81–96` 열람, 스테이지 `generated/driverkit.h`(`DRIVERKIT 1`) | ✅ 내 오류 1 |
| `pv_*` 는 m68k 머리에만 | grep: m68k `pmap.h:59–60` 만, SPARC 덮어쓰기·스테이지에 없음 | ✅ 내 오류 1 |
| `__bss` 갈래에 닿을 수 없음 | 내 초안 3 항 열람 | ✅ 내 오류 2 |
| `-dM` 은 파일 끝 매크로 상태; 선례 있음 | `s5p2-pre-2/run.cmd:6` 열람(`-E -dM src/probe/empty.c`), `vm_unix.c:649–679` `#undef` 아홉(grep -n) | ✅ 반영(뜻을 적음) |
| collect 는 0 아닌 명령 하나에도 실패, 진단은 따로 run | `kr_run.py:326–329·346–349`(§924 에서 열람) | ✅ 사실; 2 항에 실패 분류 |
| stderr 같음은 예측, 실행 비교와 따로 적을 것 | 설계 | ✅ 반영 |
| COMMON 8 올림·공통 40 은 규칙일 뿐 법칙 아님 | §920.6(보관본) 의 예외 둘 | ✅ 반영(어긋나면 이름을 적고 무효) |
| 덮어쓰기·결정 없이 잔여 장부에 셈 | `DECISIONS.md` D064(원본이 요구하는 차이만 덮어쓰기) | ⚖️ 받아들임(07 글 그대로이므로); 보고에 적음 |
| 독립 검증은 `__data` 와 절 사이 참조를 풀어야 함 | `verify924.py:257–305`(`__text` 만) 열람 | ✅ 반영 |
| 앞 묶음 출력을 얼려 둘 것 | `scratch/p926/p925-sweep` 없음(ls) | ✅ 반영 |
| `_facts.out` 12–17 행을 낸 스크립트가 없음 | `_facts.py` 열람(끝이 m68k 로그) | ✅ 내 오류 5 |
| 걸린 시간을 약속하지 말 것 | 설계 | ✅ 반영 |

### 926.5 실행 전 고침(코딩 중, 2026-11-18)
내 오류(먼저): 진단 run `dm` 을 EXPECT 없이, 출력은 `00.out` 으로 계획했습니다. `kr_run` 은 명령 파일마다 RUN 과 EXPECT 를 하나 이상 요구하므로(`kr_run.py:147–148`), 그대로는 준비 단계에서 거부됩니다.
- 고침: `-E -dM src/src/vm/vm_unix.c -o stage/P926dm__vm_unix.dm` 로 파일에 쓰고, 그 파일을 EXPECT 로 둡니다(`.o` 가 아니라 Mach-O 검사는 없음, 비어 있으면 안 됨).
- collect 실패는 명령 00 의 종료 값과 그 EXPECT 의 빠짐 두 줄뿐일 때만 진단 실패로 적습니다. 판정과 무관한 진단이라는 점은 그대로입니다.

### 926.6 첫 실기 실행의 중단과 재개 준비(2026-11-18–19)
- 2026-11-18 의 첫 `run926.sh` 는 앞 지문 단계에서 `gcds: next: CWD /ndrv failed` 로 멈췄습니다. 컴파일 run 은 준비도 하지 않았습니다.
  - 증거: `08_build/artifacts/m5p926/tools-pre.txt.failed-ndrv`(이름을 바꿔 보존), `scratch/p926/run926.out.run1`.
- 원인은 실기가 아니라 호스트의 gnfsd 였습니다. 호스트 재부팅 뒤 다시 뜬 gnfsd 가, 실기의 옛 핸들 요청 때문에 내보낸 트리 전체(약 580 만 항목)를 제곱 비용으로 훑느라 몇 시간 요청을 받지 못했습니다(CPU 100 %, UDP 2049 대기열이 쌓임).
  - 고치기 계획을 `GrandCrossDevServer/nfsd/PLAN_handle_rebuild_fix.md` 로 따로 썼고(사용자 요청), 2026-11-19 그쪽에서 단계 1·2 가 들어갔습니다.
  - 그쪽 기록(§12–13): 훑기 약 20–25 초, 훑는 중에도 새 핸들에 답함, 실기는 재마운트 없이 되살아남.
- 2026-11-19 확인(읽기만 함): gnfsd 는 대기 상태(대기열 0), 실기 gcdsd 응답, 실기에서 `/ndrv/openstep-kernel-remade` 가 보임, LOCK 없음. 호스트 디스크 남은 공간 3.3 GB.
- 이 절의 명령·도구·시험·기준(`scratch/p926/p925-sweep/`)은 그대로이고, 같은 `run926.sh` 를 처음부터 다시 돌립니다.

### 926.7 진단 run 의 고침(실행 뒤, 비교 전; 2026-11-19)
내 오류(먼저): 926.5 에서 `-E -dM … -o stage/P926dm__vm_unix.dm` 가 파일에 쓴다고 보았습니다. 실기의 NeXT `cc` 는 `-E` 일 때 `-o` 를 따르지 않고 표준 출력으로 냈습니다.
- 사실(run `m5p926-sparc-dm`):
  - 상태는 `00 0` 이고, `stage/_log/00.out` 이 61,935 B(`#define` 1,576 줄), `00.err` 는 0 B 입니다. stage 에 `.dm` 파일은 없습니다.
  - collect 는 'EXPECT … missing' 한 줄로 실패했습니다(종료 값 줄은 없음). 그래서 게시되지 않았고, 스크립트는 뒤 지문 앞에서 멈췄습니다.
  - 실기가 낸 `output.manifest` 의 세 줄(`00.err`·`00.out`·`status`)이 호스트 파일의 SHA·크기와 같습니다(python).
- 뒤 지문은 같은 명령으로 따로 받았습니다(`m5p926/tools-post.txt`). 앞 = 뒤 = `m3p925/tools-post.txt` 입니다.
- 컴파일 run `m5p926-sparc-a00` 은 두 명령 모두 0 이고 게시되었습니다. 판정 부분은 바꾸지 않습니다.
- 고침(진단 부분만; 판정·기호·절 규칙은 그대로):
  - `dm` 의 출력은 `stage/_log/00.out`(게시되지 않은 자리)에서 읽습니다. 실기 `output.manifest` 의 SHA·크기와 맞을 때만 씁니다.
  - `dm` run 의 실패 꼴은 '상태 `00 0` 이고, collect 의 실패가 그 EXPECT 의 빠짐 한 줄뿐' 으로 정하고 적습니다. 그 밖의 무결성 검사(입력·도구·run 줄·상태 색인)는 그대로입니다.
  - 기록에는 이 사실과 실기 `output.manifest` 해시를 둡니다.
  - 명령 파일·run 은 다시 만들지 않습니다.
- codex 검토(고치기 전)에서 받아들인 것:
  - 내 오류(둘째): 실패 분류의 정규식이 `EXPECT stage/…` 을 찾는데, `kr_run` 은 `EXPECT <이름> missing…` 으로 냅니다(`kr_run.py:340–345`; EXPECT 는 stage 안의 상대 이름). 그래서 `a00` 의 컴파일 실패도 잡지 못했을 것이고, 시험도 같은 틀린 꼴을 썼습니다. 이 도구의 정규식을 실제 꼴로 고칩니다.
    같은 잠재 결함이 §924 `m5_sparc_kxxx.py:68` 과 `m5_sparc_kfork.py:56` 에도 있습니다. 실제로 쓰인 적이 없고(scratch 의 run 출력에 컴파일 실패를 넘긴 기록 없음), 앞 도구는 고치지 않는 규칙대로 그대로 두고 여기 적습니다.
  - 게시되지 않은 run 에는 지금 해시 검사가 없습니다(`run_info` 의 `if pub:`). `dm` 에는 stage 파일 집합 = 실기 `output.manifest`, 줄마다 SHA·크기 같음, 중복 없음을 검사합니다.
  - 실기 `output.manifest` 자체는 따로 인증되지 않습니다(보통의 collect 와 같은 한계). 그 SHA(`00d87ce6…`)와 collect 출력 `scratch/p926/collect-dm.out` 의 SHA 를 기록합니다.
  - `nohup.log` 는 stage 밖이라 해시 목록에 없고, 두 run 모두 0 B 입니다(적음).
  - 뒤 지문은 `run926.sh` 와 같은 `gcds` 명령을 손으로 한 번 더 보내 받았습니다(이 절이 그 기록).
  - `-o` 를 따르지 않은 것은 이 호출에서 본 사실로 적습니다.
  - `a00` 의 판정 경로(컴파일 갈래, 기호·절·바이트·참조 관문, `judge`, 전역 검사, 잔여 장부)는 바꾸지 않습니다.

### 926.8 결과(2026-11-19; 07 변경 없음, 실기는 컴파일만)
내 오류(먼저):
1. 미리 정한 기호 기대(미정의 44)를 x86·m68k 객체만으로 세웠습니다. SPARC 원본도 `_memcpy`(`_fake_u`)·`_simple_lock_try`(`_fake_u`·`_gc_control`)를 부르는데, 이 둘을 빠뜨렸습니다(`scratch/p926/_orig_calls.out`). 그래서 이 탐침의 상태가 '무효' 로 찍혔습니다. 규칙은 실행 뒤에 바꾸지 않고, 고친 기대는 다음 절의 계획에 미리 넣습니다.
2. 진단 run 의 `-o` 와 실패 분류 정규식은 926.7 에 적었습니다(코딩 전 오류 여섯은 926.4, 실행 전 고침은 926.5).

- **실기**(`scratch/p926/run926.sh`, 출력 `run926.out`; 첫 실행은 926.6):
  - `m5p926-sparc-a00` 은 `-M`·컴파일 두 명령 모두 0 이고 게시되었습니다.
  - `m5p926-sparc-dm` 은 0 으로 끝났으나 `-dM` 이 표준 출력으로 나가 collect 가 거부했습니다(926.7). 로그는 실기 해시 목록과 같습니다.
  - 지문은 앞 = 뒤 = §925 뒤입니다(뒤 지문은 926.7 대로 따로 받음).
- **판정**(기록 `09_validation/reconstruction/m5-sparc-vmunix-926-20261118.json`, SHA `0a6b29ad…`, 두 번 돌려 바이트째 같음): **무효**(미리 정한 기호 관문), 그리고 그와 별개로 **지지 안 됨**.
  - 절은 `__text` 2,360 B·`__data` 142 B 입니다. 원본은 `__text` 2,368 B 이고, L1 은 배치를 찾지 못했습니다(`__text`·`__data` 미검증).
  - 함수 24 개의 이름·차례는 원본과 같고, **23 개가 `MATCH`** 입니다(`func_report`).
  - 다른 것은 `_procdup` 하나로, 356 B(원본 364 B, −8 B)입니다. 그 뒤 함수는 모두 8 B 앞당겨졌을 뿐입니다.
  - 원본 `_procdup` 은 맨 먼저 `_flush_user_windows_to_stack` 을 부릅니다. 07 글(그리고 새 객체)에는 그 호출이 없습니다. 원본 호출 열의 나머지는 별칭(`_bzero`=`_blkclr`)을 빼면 같은 차례입니다. `call`+지연 슬롯 8 B 가 크기 차이와 맞으나, 이것이 유일한 원인인지는 다음 탐침에서 정합니다(가설).
  - 기호: 미정의는 새 객체 46. 기대 밖으로 `_memcpy`·`_simple_lock_try` 가 더 있고(둘 다 원본도 부름), 빠진 것은 없습니다. COMMON 14 는 기대와 같습니다.
  - stderr 는 x86 과 바이트째 같고(627 행 `kfree` 경고), `-M` 출력은 비어 있지 않고 stderr 0 B 입니다.
  - 전처리(`-dM`, 파일 끝 상태): `sparc`·`__sparc__`·`NeXT` 1, `__ARCHITECTURE__ "sparc"`, `MACH_XP 0`, `NCPUS 1`, `DRIVERKIT 1`. `sun`·`i386`·`BALANCE`·`lint`·`MACH_LDEBUG` 는 정의되지 않습니다. 그래서 여덟 함수가 예측대로 들어갔습니다.
  - M5 잔여 장부: `vm_unix` 는 아직 받아들이지 않았습니다(OBJECT_MATCH 1·CBI 2·미컴파일 1·이 탐침 1). 221 집계는 그대로입니다.
- **도구**: `10_tools/reconstruction/m5_sparc_vmunix.py` 와 `test_m5_sparc_vmunix.py`(6 시험 통과, 926.7 의 검사 포함)를 두었습니다. 앞 도구는 고치지 않았습니다(§925 기록의 도구 SHA 와 같음). 그래서 회귀는 돌리지 않았습니다.
- **독립 검증** `scratch/p926/verify926.py`(출력 `verify926.out`) **ALL OK 12 / 12**(첫 실행, 출력 SHA `db850a20…`):
  - 07·스테이지 불변, 명령 줄을 §815 `vm_object.c` 줄의 깃발에서 스스로 만듦, 두 run 의 무결성(게시되지 않은 `dm` 은 실기 해시 목록과 대조), 지문.
  - 원본 행(`save` 24)과 원본의 부름 대상을 스스로 풀었고, 객체에서 `_procdup` 만 −8 B 이며 나머지 23 함수가 재배치 칸 밖에서 원본과 낱말째 같음을 보았습니다.
  - `-dM` 정의를 스스로 뽑았고, 기록·자체 시험·도구·계획을 확인했습니다.
  - 앞 검증기: `verify925` 를 돌려 17/17 이고, 검사 상태가 얼려 둔 §926 이전 출력과 같습니다. 얼려 둔 사본 98 개는 그 목록(`MANIFEST.json`)과 같습니다. 그 아래 앞 검증기 출력 97 개도 검사 상태와 마지막 줄이 얼려 둔 사본과 같습니다.
- **한계**: SPARC 컴파일만 했습니다. `_procdup` 차이의 원인은 가설입니다. 기호 관문은 x86·m68k 바탕이라 SPARC 에만 있는 부름을 빠뜨릴 수 있습니다(이번에 그렇게 됨).
- **다음**: §927 에서 `_procdup` 의 SPARC 꼴을 탐침합니다. 07 의 `procdup` 맨 앞에 `#if sparc` 팔로 `flush_user_windows_to_stack()` 를 두는 꼴입니다(원본 바이트에서 작성, D024). 기호 기대에는 원본이 부르는 `_memcpy`·`_simple_lock_try` 와 `_flush_user_windows_to_stack` 을 미리 넣습니다.

## 927. M5-SPARC-109 — `vm_unix` 의 `_procdup` SPARC 꼴 탐침: `#if sparc` 팔로 `flush_user_windows_to_stack()`(코딩 전 계획, 2026-11-20; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만)

### 927.1 사실(python; `scratch/p927/_facts.out`, `_facts1.out`, `_facts2.out`, `_scan.out`, `_callers.out`)
- **§926 결과**: 07 글 그대로의 `vm_unix` 객체(run `m5p926-sparc-a00`, 객체 SHA `28a82851…`)는 함수 24 개 가운데 23 이 `MATCH` 이고 `_procdup` 만 356 B(원본 364 B)였습니다. 판정은 미리 정한 기호 관문 탓에 '무효' 이고, 그와 별개로 '지지 안 됨' 입니다.
- **`_procdup` 대조**(`_facts1.py`):
  - 원본 `_procdup` 은 0xf008a080 에서 시작하고(행 안 오프셋 696), 91 낱말입니다. 새 객체는 89 낱말입니다.
  - 원본 둘째 낱말 `0x40006eed` 는 `call 0xf00a5c38`(`_flush_user_windows_to_stack`)이고, 셋째 낱말 `0x01000000` 은 `nop` 입니다.
  - 원본에서 이 두 낱말을 뺀 89 낱말은 새 객체와 같습니다. 재배치 없는 낱말은 낱말째 같고, 재배치 20 낱말은 고정 비트(WDISP30 위 2 비트, HI22 위 10 비트, LO10 위 22 비트)가 같습니다. 분기 변위는 상대값이라 두 낱말이 앞에 들어가도 그대로입니다.
  - 원본 호출 열(§926 `_orig_calls.out`)은 맨 앞 `_flush_user_windows_to_stack` 을 빼면 새 객체 열과 같고, 다른 것은 별칭(`_bzero`=`_blkclr`, 같은 주소 0xf0094e58)뿐입니다.
- **`__data`**(`_facts2.py`): 새 객체 `__data` 142 B(재배치 0)는 원본 0xf0111df8 부터의 142 B 와 바이트째 같습니다(차이 0). 0xf0111df8 은 원본 `_procdup` 이 첫 문자열에 쓰는 주소이고, 객체의 첫 문자열은 `__data` 시작(0x938 = 텍스트 끝)에 있습니다. 두 쪽 모두 둘째 문자열과의 간격은 0x30 입니다.
- **글의 근거**(`_scan.py`, 바이트 검색, 파일 11,850 개): `01_resources`·`07_kernel`·SDK 사본 `08_build/artifacts/m0p792/sdk-sparc`·`06_reconstruction`·`12_archive` 에서 `flush_user_windows` 는 06 의 함수 표 넷(`sparc-functions*.tsv`, 원본 기호 목록에서 온 것)에만 있습니다. 참조 소스·SDK 머리 어디에도 선언·호출이 없습니다. 읽지 못한 넷은 끊긴 링크 셋과 링크 고리 하나입니다(`_scan.out` 의 `ERR`).
  - 그래서 호출 줄은 원본 바이트에서 작성합니다(D024). 이름은 원본 기호표의 `_flush_user_windows_to_stack` 입니다.
- **원본에서 이 함수를 부르는 곳**(`_callers.py`, `__text` 의 모든 `call`): 일곱입니다. `_procdup`(+4), `_fp_is_disabled`(+132), `_pcb_synch`(+24), `_do_unaligned`(+352), `_simulate_unimp`(+32), `_fix_addr`(+72), `_sendsig`(+28). `_procdup` 밖은 모두 기계 의존부(M4)이고, 그 SPARC 글은 07 에 없습니다(i386 에는 `sendsig`·`pcb_synch` 가 있음: `07_kernel/src/machdep/i386/unix_signal.c:37`, `pcb.c:1258`). 이 목록은 직접 `call` 만 셉니다(간접 부름은 세지 않음).
- **07 `vm_unix.c`**: 724 줄, SHA `69ee5717…`. `procdup` 은 312 행이고, 선언은 315–318 행(318 행 `boolean_t inherit = TRUE;`), 319 행이 빈 줄, 320 행부터 문장입니다. 파일에 `sparc` 글자는 없습니다.
- **경고**: SPARC 컴파일 줄의 깃발에 `-W` 가 없습니다(`m5p926-sparc-a00/run.cmd`). 그래서 선언 없이 불러도 경고가 늘지 않을 것으로 봅니다(예측; stderr 로 확인). 다만 세 줄을 넣으면 기존 `kfree` 경고의 줄이 627 → 630 으로 옮겨집니다(`_codex_chk.py`, `strip_arms` 줄 대응).
- **다른 파일 영향**: 바탕 스테이지에서 `vm_unix.c` 를 글로 들이는 `.c`·`.h`·`.s` 는 없습니다(`_facts2.py`). 그래서 이 탐침은 `vm_unix` 객체 하나만 바꿉니다.
- **앞 검증기 기준**: `verify926` 의 출력 하나와 그 sweep 출력 98 개, 모두 99 개를 `scratch/p927/p926-sweep/` 에 얼렸습니다(`MANIFEST.json` 은 따로, SHA `44e70170…`).
- **지문 기준**: `08_build/artifacts/m5p926/tools-post.txt`(SHA `999e6571…`; §926 앞·뒤와 §925 뒤가 같은 SHA).

### 927.2 방법(새 도구 `10_tools/reconstruction/m5_sparc_procdup.py`; §926 도구를 들여 쓰되 고치지 않음)
1. **탐침 스테이지** `08_build/runs/tools/m5p927-p01-stage`: `m3p925-stage` 를 복사하고 `src/vm/vm_unix.c` 하나만 바꿉니다.
   - 318 행 뒤(선언 끝, 빈 줄 앞)에 세 줄을 넣습니다.
     ```
     #if	sparc	/* plan 927 (SPARC): the SPARC original _procdup calls _flush_user_windows_to_stack first (0xf008a084); authored from the bytes (D024) */
     	flush_user_windows_to_stack();
     #endif	/* plan 927 (SPARC) */
     ```
   - 도구가 단정합니다: 07 SHA·줄 수, 앵커(312 행, 318 행, 319 행 빈 줄), `strip_arms` 로 팔을 걷으면 07 글과 바이트째 같음, 스테이지에서 바뀐 파일은 이것 하나, 스테이지 매니페스트(`.manifest.json`).
   - 선언은 넣지 않습니다(바이트가 요구하지 않음; 반환값을 쓰지 않으므로 암묵 선언과 같은 부름).
2. **명령** `m5p927-sparc-p01`: §926 `a00` 과 같은 `-M` 줄과 컴파일 줄이고, 출력 이름만 `P927p01__L2_160__vm_unix.o` 입니다. 도구는 §926 `commands()` 의 줄에서 출력 이름만 바꾼 것과 같음을 단정합니다. EXPECT 하나.
3. **실기** `scratch/p927/run927.sh`(§926 꼴; 바탕은 탐침 스테이지): LOCK 확인, 지문 앞 = `08_build/artifacts/m5p926/tools-post.txt`(SHA `999e6571…`), run `p01`, 지문 뒤 = 앞. collect 출력은 `scratch/p927/collect-p01.out` 에 둡니다. collect 실패는 컴파일 줄(색인 01)의 종료 값과 빠진 EXPECT 뿐일 때만 계속합니다(컴파일 실패로 적음).
4. **판정**(`compare`):
   - 전역: 07·이미지 SHA, 바탕 스테이지 매니페스트·파일 = 07, 탐침 스테이지 = 바탕 + 바뀐 파일 하나(그 SHA), 참조 객체·stderr SHA, 지문.
   - run 무결성: §926 `run_info` 와 같은 검사를 새 도구 안에 run 이름·준비 원본(= 탐침 스테이지)을 명시해 둡니다(§926 의 것은 모듈의 `RID`·`BASE` 에 묶여 있어 그대로 쓸 수 없음). 바탕 검사는 §926 `base_check()` 를 그대로 씁니다.
   - 컴파일 실패 갈래: 게시되지 않은 스테이지 파일을 실기 `output.manifest` 와 맞대고(§926 `manifest_ok`), 저장한 collect 출력이 컴파일 줄 실패 꼴인지 봅니다.
   - 기호(정확한 기대, 실행 전에 고정): 외부 텍스트 24 = 원본 이름·오프셋. 외부 미정의의 필수 이름은 47 입니다: §926 기대 44 + `_memcpy`·`_simple_lock_try`(원본 `_fake_u`·`_gc_control` 이 부름, §926.8) + `_flush_user_windows_to_stack`(`_facts3.out`). 그 밖에는 점 이름 다섯만 허용합니다(그래서 총수는 47 보다 클 수 있음). COMMON 은 §926 기대 14 그대로입니다. `pv_*`·자료 기호·지역 텍스트·중복 없음.
   - 절·지지·`__bss` 갈래·`func_report`: §926 `section_kind`·`judge` 를 그대로 씁니다(지지 = 사유 없는 `OBJECT_MATCH`, `__text` 0xf0089dc8, 함수 24 의 이름·범위 = 원본 `save` 경계, 모두 `MATCH`).
   - 그 위에 이 절의 관문을 더합니다: `__DATA,__data` 는 142 B 이고 배치는 0xf0111df8 이어야 합니다(`judge` 는 크기와 배치 값을 묻지 않음). 어긋나면 지지로 적지 않습니다.
   - 진단 기대(판정과 따로): 컴파일 stderr = x86 `319.err` 의 줄 번호를 `strip_arms` 줄 대응으로 옮긴 것(627 → 630)과 바이트째 같음, `-M` stderr 0 B.
   - 대조: §926 객체와 새 객체의 `__text` 차이가 `_procdup` 의 두 낱말 삽입뿐인지도 적습니다. 재배치 낱말은 자리가 옮겨지면 값이 바뀌므로(예: 724 의 외부 `call` `0x7fffff4b` → 732 에서 `0x7fffff49`, `__data` 를 가리키는 LO10 `0x90122138` → `…140` 예상), 고정 비트와 풀어 낸 대상(기호·절·덧셈값, PAIR 포함)으로 맞댑니다.
   - 잔여 장부: 지지되어도 `vm_unix` 는 '탐침 지지' 로만 적고 받아들이지 않습니다(§926 도구의 `supported` → `OBJECT_MATCH` 식은 쓰지 않음). 받아들임(SPARC 덮어쓰기)은 사용자 결정 뒤 다음 절입니다.
5. **기록** `09_validation/reconstruction/m5-sparc-procdup-927-20261120.json`(두 번 만들어 바이트째 같음).
6. **합성 시험** `test_m5_sparc_procdup.py`: 스테이지 글(앵커 틀림·두 번 넣음·팔 밖 표시 줄은 실패, 걷으면 07), 명령(출력 이름만 다름), 기호 관문(47 가운데 하나 빠짐, `_flush_user_windows_to_stack` 없음, 점 이름 밖 미정의, COMMON 틀림), `__data` 크기·배치 관문, stderr 줄 옮김, collect 실패 꼴.
7. **독립 검증** `scratch/p927/verify927.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음):
   - 07·스테이지(바뀐 파일 하나, 팔을 걷으면 07)·명령 줄(스스로 만듦)·run 무결성·지문.
   - 지지되면 `__text` 2,368 B 와 `__data` 142 B 전부를 재배치를 풀어 원본(0xf0089dc8, 0xf0111df8)과 맞댑니다. 재배치 낱말은 가리지 않고, 외부 기호는 원본 기호표의 주소로, 절 안 대상은 배치 주소로 값을 셈해 원본 낱말과 같아야 합니다(§926 검증기는 재배치 칸을 가렸음).
   - 자체 시험: 재배치 없는 낱말의 비트 하나, 그리고 재배치 대상 하나를 바꾸면(예: 외부 기호 주소 +4, LO10 덧셈값 +4) 잡히는지.
   - 기록·자체 시험·도구 불변(§926 기록의 도구 SHA)·계획.
   - 앞 검증기: `verify926` 을 돌려 12/12 와 검사 상태가 얼린 출력과 같음, 그 sweep 출력 98 개가 얼린 사본과 검사 상태·마지막 줄이 같음.

### 927.3 하지 않는 것
- 07 본 트리와 덮어쓰기를 바꾸지 않습니다(탐침 스테이지만). 지지되어도 받아들이는 것은 사용자 결정(D 번호) 뒤입니다.
- 앞 도구를 고치지 않습니다. 둘째 꼴(선언을 둔 꼴 등)은 바이트가 가르지 못하므로 만들지 않습니다.
- `mach_process`·M4 는 이 절에서 하지 않습니다.
- 다음 받아들임 절에서 `vm_unix.c` SPARC 덮어쓰기를 두면 `verify926` 의 '`vm_unix.c` 덮어쓰기 없음' 검사는 실패합니다(`scratch/p926/verify926.py:104–108`). 그 절은 이 실패를 미리 이름 붙인 허용으로 적고, 얼린 검증기는 고치지 않습니다(§925 의 연쇄 허용 꼴).

### 927.4 교차검토(codex, 코딩 전) 판정
codex(gpt-6.1-sol, 읽기 전용)의 지적 12 건을 하나씩 열거나 다시 셈해 판정했습니다(`scratch/p927/_codex_chk.py`·`.out`, `_facts3.out`). 내 초안의 오류부터 적습니다.

내 오류:
1. 초안은 stderr 를 x86 과 "바이트째 같음" 으로 예측했습니다. 세 줄을 넣으면 `kfree` 경고가 630 행이 되므로 틀렸습니다.
2. 초안은 §926/§927 객체 대조를 "앞 696 B 같음, 뒤 8 B 밀림" 으로만 적었습니다. 재배치 낱말은 자리에 따라 값이 바뀌므로, 날 바이트로 맞대면 맞는 결과도 틀리게 나옵니다.
3. 초안은 `judge` 를 그대로 쓰면 된다고 보았습니다. 그러나 `judge` 는 `__data` 크기와 배치 값을 묻지 않습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | §926 `run_info` 는 `RID`·`BASE` 에 묶여 그대로 못 씀 | `m5_sparc_vmunix.py:236–250` 열람: `DONE_id` 는 `RID % i`, `prepare_src == BASE`, `cmd_file` 은 `RID` | ✅ 채택: 새 도구에 run 이름·준비 원본을 명시한 같은 검사 |
| 2 | stderr 의 `kfree` 줄이 627 → 630 | `_codex_chk.py`: 팔을 넣은 글에서 07 627 행이 630 행, `strip_arms` 줄 대응 630; `319.err:2` 열람 | ✅ 채택(내 오류 1) |
| 3 | 재배치 낱말은 자리가 옮겨지면 값이 바뀜 | `_codex_chk.py`: 724 의 `0x7fffff4b`(WDISP30, −724 B), 732 예상 `0x7fffff49`; LO10 `0x90122138`(748) | ✅ 채택(내 오류 2). 바뀐 값은 예측이며 실행 뒤 확인 |
| 4 | 두 낱말·89 낱말·마스크 사실이 맞음 | `_facts1.out` 를 다시 봄(재배치 20, 나머지 69 같음) | ✅ 사실 확인(행동 변화 없음) |
| 5 | `__data` 142 B·문자열 간격·호출 열이 맞음 | `_facts2.out`, §926 `_orig_calls.out` 를 다시 봄 | ✅ 사실 확인 |
| 6 | 팔 글을 `strip_arms` 가 07 로 돌려줌, 727 줄, C89 에 맞음 | `_codex_chk.py`: strip == 07 `True`, 727 줄; 07 315–318 행이 선언, 320 행부터 문장 | ✅ 사실 확인 |
| 7 | 직접 `call` 만 셈; i386 에는 `sendsig`·`pcb_synch` 글이 있음 | `unix_signal.c:37` `sendsig(p, sig, mask)`, `pcb.c:1258` `pcb_synch(` 열람 | ⚖️ 부분채택: 문구를 "SPARC 글은 07 에 없음, 직접 `call` 만" 으로 고침 |
| 8 | 47 은 필수 이름이고, 점 이름이 더 있으면 총수는 다름 | `_facts3.out`: §926 객체 미정의 46 = 기대 44 + `_memcpy`·`_simple_lock_try`, COMMON 14 같음, 다른 종류 없음 | ⚖️ 부분채택: 문구만 고침(초안도 점 이름을 허용했음) |
| 9 | `judge` 는 `__data` 크기·배치를 묻지 않음; §926 검증기는 재배치 칸을 가림 | `m5_sparc_vmunix.py:95–128`(`is not None` 만), `test_m5_sparc_vmunix.py:33`(배치 `0xf0112000` 로 지지), `verify926.py:199–211` 의 `mask` 열람 | ✅ 채택(내 오류 3): `__data` 142 B·0xf0111df8 관문, 검증기는 재배치 값을 셈하고 재배치 쪽 음성 시험을 둠 |
| 10 | 컴파일 실패 갈래에서 스테이지 매니페스트를 보지 않음 | `m5_sparc_vmunix.py:255–265`·`295–299` 열람. 다만 `kr_run.py:330–349` 의 collect 는 실패 전에 스테이지와 매니페스트를 맞대어 어긋나면 줄을 더하고, `collect_fail_ok` 는 그런 줄이 있으면 거부함 | ⚖️ 부분채택: 간접으로는 이미 막혀 있으나, 기록에서 직접 보이도록 `manifest_ok` 와 저장한 collect 출력 검사를 더함 |
| 11 | 얼린 기준 99 개 + `MANIFEST.json`; 지문 경로와 SHA 를 고정 | `sha256sum`: `m5p926/tools-pre.txt`·`tools-post.txt`·`m3p925/tools-post.txt` 모두 `999e6571…`; 목록 99 개 가운데 sweep 98, 목록 SHA `44e70170…` | ✅ 채택: 지문 경로·SHA 를 적고, 셈 문구를 고침 |
| 12 | 다음 덮어쓰기는 `verify926` 의 "덮어쓰기 없음" 검사를 깸; §926 장부 식을 쓰지 말 것 | `verify926.py:104–108`(`v183.34/{common,sparc,m68k}/src/vm/vm_unix.c` 없음 검사), `m5_sparc_vmunix.py:354–357` 열람 | ✅ 채택: 927.3 에 적고, 장부는 '탐침 지지' 로만 |

### 927.5 결과(2026-11-20; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만)
내 오류(먼저): 코딩 전 초안의 오류 셋(stderr 줄 옮김, 재배치 낱말의 날 대조, `judge` 가 `__data` 크기·배치를 묻지 않음)은 927.4 에 적고 고친 뒤 코딩했습니다. 코딩·실행 중 새 오류는 없었습니다. 독립 검증에서도 새 오류는 나오지 않았습니다.
- **도구**: `10_tools/reconstruction/m5_sparc_procdup.py` 와 `test_m5_sparc_procdup.py`(7 시험 통과, `scratch/p927/test_procdup.out`)를 두었습니다. §926 도구는 가져다 쓰기만 하고 고치지 않았습니다(§926 기록의 도구 SHA 와 같음). 그래서 회귀는 돌리지 않았습니다.
- **탐침 스테이지** `08_build/runs/tools/m5p927-p01-stage`(+ `.manifest.json`): `m3p925-stage` 에서 `src/vm/vm_unix.c` 하나만 다릅니다. 318 행 뒤에 927.2 의 세 줄이 들어갔고(727 줄), 팔을 걷으면 07 과 바이트째 같습니다.
- **실기**(`scratch/p927/run927.sh`, 출력 `run927.out`): `m5p927-sparc-p01` 은 `-M`·컴파일 두 명령 모두 0 이고 게시되었습니다. 지문은 앞 = 뒤 = §926 뒤(`999e6571…`)입니다.
- **판정**(기록 `09_validation/reconstruction/m5-sparc-procdup-927-20261120.json`, SHA `7eb704fd…`, 두 번 돌려 바이트째 같음): **지지**.
  - L1 은 사유 없는 `OBJECT_MATCH` 이고, 배치는 `__text` 0xf0089dc8·`__data` 0xf0111df8 입니다.
  - 절은 `__text` 2,368 B·`__data` 142 B 로 원본 크기와 같습니다. 함수 24 개는 이름·차례·범위가 원본 `save` 경계와 같고, 모두 `MATCH` 입니다(바이트·참조 차이 0, 미검증 0).
  - 기호 관문 통과: 필수 미정의 47 이 모두 있고, 그 밖의 미정의는 없습니다. COMMON 14 는 기대와 같고, 다른 종류의 기호는 없습니다.
  - `__data` 관문(142 B, 0xf0111df8) 통과.
  - §926 객체와의 대조(재배치 정규화): 차이는 `_procdup` 의 `save` 뒤 두 낱말(`call _flush_user_windows_to_stack`·`nop`) 삽입뿐입니다. 나머지 낱말과 재배치 대상은 삽입만큼 옮긴 것과 같고, `__data` 는 바이트째 같습니다.
  - stderr 는 x86 `319.err` 의 627 행을 630 행으로 옮긴 것과 바이트째 같습니다. 선언 없는 부름으로 늘어난 경고는 없습니다. `-M` stderr 는 0 B 입니다.
  - M5 잔여 장부: `vm_unix` 는 '탐침 지지, 받아들이지 않음' 입니다(OBJECT_MATCH 1·CBI 2·미컴파일 1·탐침 지지 1). 221 집계는 그대로입니다.
- **독립 검증** `scratch/p927/verify927.py`(출력 `verify927.out`) **ALL OK 14 / 14**(출력 SHA `678f9f8b…`):
  - 07·두 스테이지(바뀐 파일 하나, 팔 세 줄, 걷으면 07)를 보았습니다. 명령 줄은 §815 `vm_object.c` 줄의 깃발에서 스스로 만들었고, run 무결성·지문·stderr 줄 옮김을 확인했습니다.
  - 객체의 절·기호를 스스로 읽었습니다. 필수 미정의 47 은 x86·m68k 에서 스스로 셈했습니다.
  - **재배치를 가리지 않고 모두 풀었습니다.** 외부 기호는 원본 기호표의 주소로, 지역 참조는 배치로 셈해 `__text` 592 낱말 전부가 원본 낱말과 같습니다. `__data` 142 B 는 원본 0xf0111df8 과 같습니다.
  - `_procdup` +4 는 링크 뒤 `0x40006eed`(대상 0xf00a5c38)이고, 그다음이 `nop` 입니다.
  - 자체 시험: 재배치 없는 낱말의 비트 하나, 외부 부름 대상 +4, 지역 LO10 덧셈값 +4 가 모두 잡혔습니다.
  - 기록·도구·시험 출력·계획도 확인했습니다.
  - 앞 검증기: `verify926` 이 ALL OK 12 / 12 이고 검사 상태가 얼려 둔 §927 전 출력과 같습니다. 얼린 사본 99 개가 매니페스트와 맞고, 다시 돌린 앞 검증기 출력 98 개가 얼린 사본과 검사 상태·마지막 줄이 같습니다.
- **한계**: SPARC 컴파일만 했습니다(링크·부팅 없음). 호출 줄의 글(선언 여부, `#if sparc` 꼴)은 바이트가 정하지 못하며, 원본 바이트에서 작성한 것입니다(D024). 아직 07 에 반영하지 않았습니다.
- **사용자 결정 D235**(2026-11-20): "p01, SPARC 덮어쓰기 (Recommended)" — `07_kernel/v183.34/sparc/src/vm/vm_unix.c`(= 07 + p01 팔).
- **다음**: 받아들임 §928 에서 다음을 합니다.
  - `stage_sparc.py` 의 `SPARC_C` 등록과 스테이지 관문을 둡니다.
  - 출처(PROVENANCE·MODIFICATIONS)를 적습니다.
  - 전체 재컴파일로 다른 객체가 그대로인지 확인합니다.
  - `verify926` 의 '덮어쓰기 없음' 검사 실패는 이름 붙인 허용으로 적습니다(927.3).
  - 그 뒤 `mach_process`, 그다음 M4 입니다.

## 928. M5-SPARC-110 — D235 반영: `vm_unix.c` SPARC 덮어쓰기(§927 `p01`), 225 객체 전체 재컴파일(코딩 전 계획, 2026-11-20; 실기는 컴파일만, 07 본 트리 불변)

### 928.1 사실(python; `scratch/p928/_facts.out`, `_vsurvey.out`, `_pred.out`, `_sweep_pred.out`)
- **D235**: `p01` 꼴을 SPARC 덮어쓰기 `07_kernel/v183.34/sparc/src/vm/vm_unix.c` 에 둡니다. 07 본 파일·x86·m68k 는 그대로입니다.
- **덮어쓰기 글**: §927 탐침 파일(`m5p927-p01-stage/src/vm/vm_unix.c`, 727 줄, SHA `d8af9f6e…`)에서 표지 `plan 927 (SPARC)` 둘(319·321 행)을 `plan 928 (SPARC)` 로 바꾼 글입니다. 727 줄, SHA `405daeae…` 이고, 07(724 줄, `69ee5717…`)과의 차이는 +3/−0 입니다. 번호를 927 로 되돌리면 탐침 파일과 같습니다. 바뀐 것은 주석 안 글자뿐이고 줄 수·줄 자리는 그대로입니다.
- **고지**: 07 `vm_unix.c` 에는 CMU 고지(`Carnegie` 30 번)가 있고, `Apple`·Darwin 표지는 없습니다. 팔 세 줄은 작성 줄(D024)이고, 참조 글이 없습니다(§927.1).
- **지금 상태**: SPARC 덮어쓰기 파일 54, `SPARC_C` 35(마지막 923), `OVLFROM` 3(마지막 925). 스테이지 `m3p925-stage`(매니페스트 `10d7eee0…`, 파일 891, `replaced` 60·`added` 9, 사전 검사 3), 관문 57(`m3p925/gates/gates.json`). 덮어쓰기 `vm_unix.c` 와 차이 파일 `sparc-vm_unix.diff` 는 아직 없습니다.
- **§925 전체 run** `m3p925-cc`: RUN 446(컴파일 224, `-M` 222), EXPECT 224, 게시 객체 224. 이 224 가 223 단위 + `kern_xxx` 의 가장 새 반영 객체입니다(§925 결과). `vm_unix` 줄은 없습니다.
- **§927 탐침 객체** `m5p927-sparc-p01/out/P927p01__L2_160__vm_unix.o`: 사유 없는 OBJECT_MATCH(기록 `m5-sparc-procdup-927-20261120.json`, `7eb704fd…`).
- **기록 꼴의 선례**: §921 `kalloc`(07 + 팔 3 줄, PROVENANCE 종류는 07 행과 같음, MODIFICATIONS 끝 한 행, README 46 행 끝 한 문장), §925(전체 재컴파일 비교).
- **얼린 기준** `scratch/p928/p927-sweep/`(§927.5 기록 뒤, 2026-11-20): `verify927.out`(ALL OK 14 / 14) + `scratch/p927/sweep-after/` 99 개 = 100 파일, `MANIFEST.json` SHA `6fd384ab…`. 예측은 이 기준에서 `_sweep_pred.py` 가 만든 `sweep_pred.json`(`0e73b4ca…`)입니다: 그대로 93, 811 꼴 4, 뒤집힘 3.
- **앞 검증기**(술어를 읽어 예측; `_vsurvey.out`, `_v811refs.out`, `_pred.out`; 지금 상태는 얼린 기준에서 확인):
  - `verify811`: 덮어쓰기 파일마다 PROVENANCE·MODIFICATIONS 행 하나와 SHA 를 요구하고, Darwin 표지가 없는 파일에는 "project text only"(`Apple`·`Carnegie` 없음)를 요구합니다(`verify811.py:13–21`·`:54–55`). 끝 줄의 수는 검사 수입니다(`:109`). 새 파일은 CMU 고지가 있으므로 검사 하나(BAD)가 늘어 `SOME BAD 80` → `SOME BAD 81`, BAD 28 → 29 로 예측합니다(§921 `kalloc` 과 같은 꼴). 이 출력은 사슬 안에서 네 번 다시 만들어집니다(`verify921`·`923`·`924`·`925` 의 sweep; `verify926.py:285–292` 가 살아 있는 파일을 읽음). 넷 모두 같은 꼴로 바뀝니다. 더해지는 줄은 `BAD 07_kernel/v183.34/sparc/src/vm/vm_unix.c: project text only` 이고, 그 줄을 빼면 상태 열은 그대로입니다. `verify811.py:26` 의 'lines added' 숫자는 글만 바뀝니다.
  - `verify925`: 도구 검사(`:375–379`; `:379` 의 기록 도구에 `stage_sparc.py`)와 앞 검증기 검사(`:453–458`; `:436–440` 의 811 특례가 `SOME BAD 80`·BAD 28 을 못 박음)가 거짓이 되어 17/17 → 15/17 로 예측합니다. README 검사(`:344–350`)는 46 행이 보존본 46 행으로 **시작함**(`startswith`)과 그 뒤 글을 묻고 줄 수 61(분할)을 묻으므로, 46 행 끝에 문장을 더해도 참으로 남습니다. MODIFICATIONS·DECISIONS 부분도 '보존본 접두 + 그 뒤 첫 행' 꼴이라 그대로입니다.
  - `verify926`: '덮어쓰기 없음'(`:104–108`), 도구(`:259–262`, §925 기록 도구의 `stage_sparc.py`), 앞 검증기(`verify925` 상태가 얼린 것과 다름)가 거짓이 되어 12/12 → 9/12 로 예측합니다.
  - `verify927`: '덮어쓰기 없음'(`verify927.py:106–110`)과 앞 검증기(`verify926` 이 바뀜)가 거짓이 되어 14/14 → 12/14 로 예측합니다. 도구 검사(`verify927.py:304–308`)는 §926·§927 기록 도구에 `stage_sparc.py` 가 없어 그대로입니다.
  - `verify924`: 도구 검사(`:404–406`)와 앞 검증기 검사(`:419–420`)는 §925 뒤로 이미 거짓이라, 상태 열은 그대로로 예측합니다(`FAILURES 11 / 15`). 그 밖의 검증기(893–923)는 문서 검사가 '보존본 접두 + 그 뒤 첫 행' 꼴이거나 이미 거짓이고, `git status 07_kernel/src` 는 그대로라 상태 열이 그대로로 예측합니다. 다만 `verify811` 을 숫자로 맞대는 `verify921`(`:407`·`:419`)·`verify923`(`:459`·`:472`)은 이미 거짓입니다(얼린 기준에서 확인). 지금 OK 인 README 검사(901·904·906·908·910·915 와 899)는 "60 줄, 바뀐 줄은 그 diff 이름을 지닌 한 줄" 꼴이라(예 `verify901.py:517–521`), 46 행만 고치고 줄 수를 지키면 그대로입니다. `verify923` 의 도구 검사(`:454–457`)는 `stage_sparc.py` 가 §921 기록과 **다름**을 묻으므로 그대로입니다. `verify925` 의 무리 검사는 run 을 `815 <= n <= 923` 으로 고르므로(`:187`) `m3p928-cc` 의 영향을 받지 않습니다. 앞 검증기 가운데 덮어쓰기 디렉터리를 훑는 것은 `verify811`(`:14`) 하나이고, 나머지 `walk` 는 저마다의 스테이지만 훑습니다. 앞 도구 가운데 `stage_sparc` 를 들이는 것은 `m5_sparc_kxxx.py:600` 하나이고 `rb_build`·`rb_number_back` 만 부릅니다(고치지 않음).
- **회귀의 시간 의존 기록**: §925 반영 비교(`m5_sparc_kxxx.py adopt-compare`)는 PROVENANCE·MODIFICATIONS·README·DECISIONS 의 해시를 입력에 적고(`:716–719` 의 `files`), `readme_ok` 는 46 행이 `reboot.h` 문장으로 **끝나야**(`endswith`) 참입니다(`:708`). `readme_ok` 는 `ACCEPT_KEYS`(`:563–564`)에 있으므로 `expected` 도 거짓이 됩니다. DECISIONS 는 §927.5 에서 D235 를 이미 붙였으므로 그때부터 다릅니다. 그래서 이 일은 기록과 그 네 입력 해시·`readme_ok`·`expected` 만 다를 것으로 예측합니다. §921·§923 반영 비교는 §925 의 문서 변경 뒤에도 기록과 같았고(`scratch/p925/regress.out`), §926·§927 비교는 고정된 입력(07 본 파일·스테이지·run)만 적습니다(`m5_sparc_vmunix.py:360–362`, `m5_sparc_procdup.py:332–334`).

### 928.2 방법(§921 꼴의 덮어쓰기 + §925 꼴의 전체 재컴파일; 반영 비교는 새 도구)
1. **07 기록**(D235 범위; PROVENANCE·MODIFICATIONS·README·DECISIONS 는 고치기 전에 `scratch/p928/*.before928` 로 보존):
   - 새 파일 `07_kernel/v183.34/sparc/src/vm/vm_unix.c` = `vu_build(07 본 글, 928)`. 차이 `06_reconstruction/evidence/sparc-vm_unix.diff`(07 → 덮어쓰기, difflib, +3/−0).
   - PROVENANCE 끝 한 행(일곱 칸):
     - 종류 `nextmach`(07 행과 같음).
     - 판: NeXTMach URL·커밋, 'through 07_kernel/src/vm/vm_unix.c (SHA-256 …)'.
     - 원 경로 `mk-108.1/vm/vm_unix.c`.
     - 고지 칸: 07 행 글 + 'the SPARC arm (plan 928) is authored (D024)'.
     - 바뀜 칸은 '2026-11-20 plan 928 (D235): …' 로 시작합니다. 팔의 자리, 원본 근거 0xf008a084, 참조 글 없음, §927 `p01`, 차이 파일을 적고, 'file SHA-256 …' 으로 끝납니다.
     - 증거 칸: 계획 927·928, §927 기록, 반영 기록.
   - MODIFICATIONS 끝 한 행, `v183.34/README.md` 46 행 끝 한 문장(줄 수 그대로, 다른 줄은 바꾸지 않음). DECISIONS 의 D235 행은 §927.5 에서 이미 붙였으므로 이 절은 DECISIONS 를 고치지 않습니다.
2. **`stage_sparc.py`**:
   - 등록: `SPARC_C['src/vm/vm_unix.c'] = 928`, 허용 계획에 928, 머리 설명에 Plan 928 문단.
   - 상수: `STAGE_925`·`STAGE_925_SHA`(`10d7eee0…`), `VU`, `VU_PROBE`(`m5p927-p01-stage`), `VU_PROBE_SHA`, `VU_MAIN_SHA`, `VU_POS = [319, 321]`.
   - `vu_marks(n)`·`vu_build(main_text, n)`: 07 SHA·724 줄·앵커(312·318·319 행)를 단정하고 318 행 뒤에 팔 세 줄을 넣습니다. `vk_strip` 으로 걷으면 07 이어야 합니다.
   - `vu_restore`(= `vu_build(main, 928)` 일 때만 07 본 글)와 `vu_number_back`(표지 둘의 자리·글이 정확하고 `plan 927` 글이 없을 때만 928 → 927).
   - `precheck_928`, 세 항목:
     - `m3p925-stage`(매니페스트 SHA 고정)와 경로가 같고, 내용은 `vm_unix.c` 만 다릅니다.
     - 그 파일은 다시 만든 글과 같고, 복원과 표지가 맞습니다.
     - 되돌린 글은 §927 탐침 파일(SHA 고정)과 바이트째 같고, 출처는 SPARC 덮어쓰기입니다.
   - 사슬: 선택 사슬 둘 맨 앞에 `PLAN >= 928`, 관문 사슬에 `(925, STAGE_925) if PLAN >= 928`(관문 58, 새 이름 `sparc925`).
   - 시험(`test_stage_sparc.py`, §921 꼴): 표지 빈칸·지시문 바꿈·표지 더함·`plan 927` 글 끼움·팔 본문 바꿈 음성; 앞 계획에서 `skip`, 928 에서 `sparc_c`(`overlay_kind`, `stage_sparc.py:1991–1995`); `precheck_928` 양성·음성(다른 파일 바뀜, 출처 다름, 얼린 탐침 파일 바뀜, 바탕 매니페스트 바뀜).
3. **스테이지** `m3p928-stage`, **관문** `08_build/artifacts/m3p928/gates/gates.json`: 이름 집합 = §925 의 57 + `sparc925`, 모두 참.
4. **명령** `m3p928-cc`(새 도구가 만듦): `m3p925-cc.cmd` 의 RUN·EXPECT 446·224 줄에서 출력 앞머리 `V925__` 만 `V928__` 로 바꾸고, 그 뒤에 §927 `p01` 의 `vm_unix` `-M`·컴파일 줄(출력 `P927p01__` → `V928__`)을 붙입니다. RUN 448(컴파일 225, `-M` 223), EXPECT 225. 도구가 토큰 같음을 단정합니다. `m3p925-cc.cmd` 의 `V925__` 는 449 번(컴파일 224 + EXPECT 224 + 머리 주석 1)이며, 주석 줄은 새로 씁니다. `vm_unix` 의 `-M` 줄은 그대로, 컴파일 출력과 EXPECT 만 `V928__` 이고, 새 명령 번호는 446·447 입니다. 상태는 448 줄이 차례대로 모두 0 이어야 합니다.
5. **실기** `scratch/p928/run928.sh`(§925 꼴): LOCK 확인, 지문 앞 = `08_build/artifacts/m5p927/tools-post.txt`(SHA `999e6571…`), run, 지문 뒤 = 앞.
6. **반영 비교** 새 도구 `10_tools/reconstruction/m5_sparc_vuadopt.py` `cmd`·`compare`(§926·§927 도구를 들이되 고치지 않음):
   - 전역: 07·이미지 SHA, 덮어쓰기 SHA = `vu_build` 글, 지문, 스테이지 매니페스트(`plan` 928, `base` = `m3p809-stage` 와 그 매니페스트 SHA, `overlays` 둘, `test_stage` = `m3p925-stage` 와 그 매니페스트 SHA `10d7eee0…`, 사전 검사 셋 참, `replaced` 61·`added` 9 — `vm_unix.c` 는 바탕 `m3p809-stage` 에 있으므로 `replaced`(`stage_sparc.py:2034`), `replaced` 안에 한 번, 출처 SPARC 덮어쓰기), 관문 이름 집합·모두 참.
   - run 무결성(§925 의 검사 + 상태 색인·rc·출력 매니페스트).
   - **224 객체**: `m3p925-cc` 의 같은 단위 객체와 짝마다 파일째 같아야 합니다. 공유 명령 0–445 의 상태·`.err`·`.out` 도 `m3p925-cc` 와 같아야 합니다.
   - **`vm_unix`**: §927 판정 함수(`symbol_gate`·`data_gate`·§926 `judge`)로 '지지'; §927 `p01` 객체와 **파일째 같음**을 요구합니다(다르면 멈추고 차이를 밝힘); stderr·`-M` 출력이 §927 run 과 같음.
   - 221 집계: §925 반영 기록의 집계 그대로(189/28/2/2). 잔여 장부: `kern_xxx`·`vm_unix` OBJECT_MATCH, `kalloc`·`ns_timer` CBI, `mach_process` 미컴파일.
   - 문서 검사(시간 무관 꼴): PROVENANCE·MODIFICATIONS 는 보존본이 접두이고 그 뒤 첫 행이 이 절의 행(한 번). README 는 줄 수 61(분할)이 보존본과 같고, 바뀐 줄은 46 행 하나이며, 그 행은 보존본 46 행으로 시작하고 그 뒤 글에 덮어쓰기 경로·차이 파일·`--plan 928` 이 있음(`verify925.py:344–350` 꼴). DECISIONS 는 이 절에서 고치지 않으므로, §927.5 보존본(`scratch/p927/DECISIONS-before-d235.md`)이 접두이고 그 뒤가 정확히 D235 행 하나임을 봅니다.
   - 기록 `09_validation/reconstruction/m5-sparc-vmunix-adopt-20261120.json`(두 번 같음).
7. **시험** `test_m5_sparc_vuadopt.py`: 명령 대응(접두 틀림·`vm_unix` 줄 틀림), 상태 rc·색인, 로그 다름, 출력 매니페스트, 관문 이름 빠짐·거짓, PROVENANCE 칸 틀림, 파일째 같음 요구.
8. **회귀** `scratch/p928/regress.py`(`scratch/p925/regress.py` 꼴): §925 의 77 + §925 반영 비교 + §926 비교 + §927 비교 = 80. 출력은 새 자리(`scratch/p928/re*.json`), rc 0 필수, 도구 칸 밖(중첩 `plan903`·`plan905`·`plan907` 의 도구 칸도 뺌)이 기록과 같아야 합니다. 도구 칸 차이는 `scratch/p925/re<plan>.json`(77 개; 없으면 기록)을 바탕으로 셈하고 `stage_sparc.py` 하나만 허용합니다(기록과 바로 맞대면 예컨대 §924 기록의 `m5_sparc_kxxx.py` 처럼 이미 다른 것이 있음). 예외는 §925 반영 비교 하나입니다. 이 일은 기록과의 차이가 정확히 928.1 의 예측(네 문서 입력 해시·`readme_ok`·`expected`)이어야 합니다(잎 경로 집합을 python 으로 셈).
9. **독립 검증** `scratch/p928/verify928.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음):
   - 07 본 트리 불변, 덮어쓰기를 07 에서 스스로 구성(= 탐침 파일, 번호만), 차이 파일 재생성.
   - 스테이지(= `m3p925-stage` 에서 그 파일만), 관문 이름 집합, 지문, run 무결성, 명령 줄을 스스로 만듦.
   - 224 짝과 공유 로그. `vm_unix` 객체는 §927 검증기 꼴로 재배치를 모두 풀어 `__text`·`__data` 전부를 원본과 맞대고, `p01` 객체와 파일째 같음을 봅니다. 자체 시험을 둡니다.
   - 집계·잔여, 07 기록·D235 행, 기록 재현, 도구(바뀐 것은 `stage_sparc.py`·그 시험 둘뿐, 새 도구·시험 있음).
   - 앞 검증기: `verify927` 하나를 돌립니다(그 안에서 926 → 925 → 924 → 25 개가 돎, 약 3 시간 반). 돈 뒤 `verify927` 의 출력과 `scratch/p927/sweep-after/` 의 출력 99 개를, 얼린 기준 `scratch/p928/p927-sweep/`(MANIFEST SHA 고정)에서 **검증기 안에서 스스로 다시 만든** 예측과 맞댑니다(`sweep_pred.json` 은 대조용으로만 읽음): 93 개는 상태 열·끝 줄이 같음; v811 넷은 정확히 그 BAD 한 줄이 더해지고 그 줄을 빼면 상태 열이 같으며 끝 줄 `SOME BAD 81`; `verify925` 는 도구·앞 검증기 둘만 FAIL(`FAILURES 15 / 17`); `verify926` 은 '07…'·도구·앞 검증기 셋만 FAIL(`FAILURES 9 / 12`); `verify927` 은 '07…'·앞 검증기 둘만 FAIL(`FAILURES 12 / 14`). 그 밖의 뒤집힘이나 줄 수 차이는 실패로 둡니다.

### 928.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, x86·m68k 컴파일, 링크, 커밋, `mach_process`.
- 앞 도구(§926·§927 도구 포함)·앞 기록·앞 검증기는 고치지 않습니다. `stage_sparc.py` 와 그 시험만 고칩니다.

### 928.4 codex 교차검토(코딩 전, 2026-11-20; gpt-6.1-sol, 읽기 전용) 판정
내 오류(먼저, 회신 전 자체 확인): 초안의 `verify925` 예측 14/17 은 틀렸습니다(README 검사 `:344–350` 은 46 행의 `startswith` 라 참으로 남음; 15/17). 인용 줄을 고치다 맞던 줄(`m5_sparc_kxxx.py:708`, `verify925.py:436–439`)을 틀리게 바꿨다가 python 대조로 되돌렸습니다. 회신 뒤 내 오류: 시험 계획의 `c`(실제 이름 `sparc_c`), 문서 검사를 네 문서에 같은 꼴로 적은 것, 회귀 도구 차이의 바탕을 적지 않은 것.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1 예측 뒤집힘이 완전·정확(93/4/3), 다만 정적 감사 | 얼린 기준의 OK 검사 가운데 문서·도구·덮어쓰기 관련 153 줄을 뽑아(`_pred.out`) 술어를 열어 봄; 덮어쓰기 디렉터리 `walk` 는 `verify811.py:14` 하나 | ⚖️ 사실관계 맞음. 완전성의 증명은 실행뿐이므로 `verify928` 이 예측 밖 뒤집힘을 실패로 둠(928.2 의 9) |
| 2 811 은 BAD 한 줄 더함, `SOME BAD 81`; 글은 `(54)`→`(55)`, lines added 69→70·74→75 | 얼린 v811 넷에 `BAD 16 overlay files (54)` 4 번(grep), `verify811.py:15`·`:26`·`:55`·`:109` 열람 | ✅ 채택: 글만 바뀌는 줄을 비교에서 상태·첫 낱말로만 봄(928.1) |
| 2 다른 중첩 실행(`verify893.py:389` 등)도 811 을 돌림 | `verify888.py:503–505`·`893:389–391`·`896:500–502`·`899:517–519`·`901:535–537` 열람: 모두 `INFO … not judged` | ✅ 사실. 판정에 안 쓰이므로 상태 열 불변 |
| 3 `verify925` 는 도구·앞 검증기 둘만 잃어 15/17 | `verify925.py:375–379`·`:436–440`·`:344–350` 열람 | ✅ (내 자체 수정과 같음) |
| 4 `verify926` 9/12, `verify927` 12/14 | `verify926.py:104–108`·`:259–262`, `verify927.py:106–110`·`:304–308`; 926·927 기록 도구 목록에 `stage_sparc.py` 없음(python) | ✅ |
| 5 나머지 문서·도구 술어는 그대로(923 은 '다름'을 물음) | `verify901.py:517–521`, `verify923.py:454–457` 열람; 얼린 기준에서 921·923 README·922 도구·924 도구/앞 검증기 FAIL 확인 | ✅ |
| 6 새 run·스테이지·관문·기록·차이·도구를 훑는 검증기 없음(925 는 815–923) | `verify925.py:187`; 893–927 의 `walk` 는 저마다의 스테이지(grep) | ✅ 다만 893 아래 중첩 출력(888·886 등)은 얼린 100 개에 없음 — 부모 검사 상태로만 드러남(한계로 적음) |
| 7 다른 79 일은 도구 칸 밖이 같음 | §925 회귀 77 통과(`scratch/p925/regress.out`), 926·927 은 고정 입력(`m5_sparc_vmunix.py:360–362`, `m5_sparc_procdup.py:332–334`) | ⚖️ 근거는 맞음; 확정은 회귀 실행으로 |
| 8 925 반영 비교의 차이는 네 입력 해시·`readme_ok`·`expected`; `provenance_ok`·`modifications_ok`·`decision_ok` 은 참 | `m5_sparc_kxxx.py:701–712` 열람(자기 행만 고름, D234 셈), `:716–719`, `:563–564` | ✅ |
| 9 도구 차이는 최신 회귀 출력과 맞대야 함 | `scratch/p925/regress.py:26–35`(바탕 `p923/re*.json` 또는 기록), `scratch/p925/re*.json` 81 개, `re924.json` 있음 | ✅ 채택: 928.2 의 8 고침 |
| 10 `replaced` 61·`added` 9 맞음; 매니페스트 칸 전부 검사 | `m3p925-stage.manifest.json` python(60·9, 칸 이름), `stage_sparc.py:186`·`:2023–2034`·`:2049–2051` | ✅ 채택: 928.2 의 6 전역 검사에 칸 더함 |
| 11 시험의 `c` 는 `sparc_c`; 복원·탐침 같음을 필수로 | `stage_sparc.py:1991–1995`, `test_stage_sparc.py:2255–2271` 열람 | ✅ 채택(내 오기) |
| 12 448 RUN(225/223), EXPECT 225, 새 번호 446·447 | `m3p925-cc.cmd`·`m5p927-sparc-p01.cmd` python: 446/224/222/224, `V925__` 449, p01 줄 둘·EXPECT 하나 | ✅ 채택: 주석 줄 1 을 적음 |
| 13 문서 검사를 네 문서에 같은 꼴로 쓸 수 없음 | README 46 행 수정이면 파일 접두가 깨짐, DECISIONS 는 이 절에서 안 바뀜(§927.5 에서 D235) | ✅ 채택: 928.2 의 6 고침 |
| 14 실행하지 않음(읽기 전용) | — | ⏭️ 행동 바뀌지 않음 |

### 928.5 결과(2026-11-20; D235 반영: SPARC 덮어쓰기 `vm_unix.c`, 225 객체 전체 재컴파일; 실기는 컴파일만, 07 본 트리 불변)
내 오류(먼저): 계획 단계의 오류(초안의 `verify925` 예측 14/17, 인용 줄을 고치다 맞던 줄까지 바꿈, codex 가 잡은 `c`·문서 검사 꼴·회귀 바탕)는 928.4 에 적고 코딩 전에 고쳤습니다. 코딩·실행 중 오류는 넷이고, 모두 기록 전에 고쳤습니다.
1. `test_m5_sparc_vuadopt.py` 첫 글에, `adopt_lines` 가 묻지 않는 깃발 바꿈(`-O3`)을 음성 경우로 넣었습니다. 실행 전에 `p01_lines`(얼린 §927 명령 파일과 같음) 시험으로 바꿨습니다.
2. `regress.py` 가 §925 의 `jobs` 를 `literal_eval` 로 읽으려 했으나, 목록 둘을 더한 식이라 읽히지 않았습니다. 그 식 하나만 빈 이름공간에서 계산하도록 고쳤습니다.
3. 새 시험 둘을 저장소 뿌리에서 모듈 이름으로 불러 `ModuleNotFoundError` 가 났습니다. 도구 디렉터리에서 다시 돌렸습니다(통과).
4. `verify928` 시운전에서 도구 검사가 FAIL 이었습니다. 지운 줄을 `strip()[:28]` 로 잘라 맞댔는데, 첫 줄의 28번째 글자가 공백이었습니다. 검증기의 오류이므로 접두 비교로 고쳤고, 시운전은 18/18 이 되었습니다.
- **07 기록**(D235; 고치기 전 보존본 `scratch/p928/*.before928`, 쓴 스크립트 `scratch/p928/write928.py`):
  - 새 파일 `07_kernel/v183.34/sparc/src/vm/vm_unix.c`(727 줄, SHA `405daeae…`): 07 본 파일의 318 행 뒤에 927.2 의 세 줄을 표지 `plan 928 (SPARC)` 로 둔 것입니다. 번호를 927 로 되돌리면 §927 탐침 파일(`d8af9f6e…`)과 바이트째 같습니다.
  - 차이 `06_reconstruction/evidence/sparc-vm_unix.diff`(+3/−0).
  - PROVENANCE 끝 한 행(1333 → 1334 줄; 종류 `nextmach`, 07 행과 같음), MODIFICATIONS 끝 한 행(868 → 869 줄), `v183.34/README.md` 46 행 끝 한 문장(60 줄 그대로). DECISIONS 는 고치지 않았습니다(D235 는 §927.5).
- **도구**:
  - `stage_sparc.py`(3230 → 3313 줄): `SPARC_C['src/vm/vm_unix.c'] = 928`(36 항목), 상수 `STAGE_925`·`STAGE_925_SHA`·`VU*`, `vu_marks`·`vu_build`·`vu_restore`·`vu_number_back`·`precheck_928`, 사슬 둘의 `PLAN >= 928`, 관문 사슬 `(925, STAGE_925)`, 허용 계획 928, 머리 설명 한 문단을 더했습니다. 번호 927 로 만든 글은 §927 `edit_p01` 과 같습니다.
  - `test_stage_sparc.py`: `test_vmunix_restore`·`test_precheck_928` 을 더했습니다. 66 시험 모두 통과입니다(`scratch/p928/test_stage_sparc.out`).
  - 새 도구 `m5_sparc_vuadopt.py`(`cmd`·`compare`)와 `test_m5_sparc_vuadopt.py`(6 시험 통과, `scratch/p928/test_vuadopt.out`). §926·§927 도구는 가져다 쓰기만 했습니다. 문서 검사는 이 절의 행만 읽으므로, 뒤에 행이나 문장이 더해져도 참으로 남습니다(§925 도구의 `endswith` 꼴을 따르지 않음).
- **스테이지** `08_build/runs/tools/m3p928-stage`(매니페스트 `e5c6bbb8…`): 파일 891, `replaced` 61·`added` 9, 사전 검사 3/3. `m3p925-stage` 와는 `vm_unix.c` 하나만 다르고, 그 출처는 SPARC 덮어쓰기입니다.
- **관문** `08_build/artifacts/m3p928/gates/gates.json`(`f6fb0744…`): 58 개 모두 참입니다. 새 이름은 `sparc925` 하나이고, `m3p925-stage` 매니페스트를 재현합니다. 그 밖의 항목은 §925 와 같습니다(`g1` 은 계획 번호가 든 스테이지 이름만 다름).
- **실기**(`scratch/p928/run928.sh`, 출력 `run928.out`): `m3p928-cc` 448 명령이 모두 0 이고 게시되었습니다(1122 파일). 지문은 앞 = 뒤 = §927 뒤(`999e6571…`)입니다. 실행 전 호스트 gnfsd 는 CPU 0.0 %, UDP 2049 Recv-Q 0 이었습니다.
- **판정**(기록 `09_validation/reconstruction/m5-sparc-vmunix-adopt-20261120.json`, SHA `0a7db6d9…`, 두 번 돌려 바이트째 같음): **받아들임**.
  - `vm_unix`: 사유 없는 `OBJECT_MATCH`(`__text` 0xf0089dc8·`__data` 0xf0111df8), 함수 24 모두 `MATCH`, 기호 관문(필수 미정의 47)·`__data` 관문 통과. §927 `p01` 객체와 파일째 같고, `-M` 출력과 컴파일 stderr 도 §927 run 과 같습니다.
  - 224 객체(221 + `kalloc`·`ns_timer`·`kern_xxx`)는 `m3p925-cc` 와 짝마다 파일째 같습니다. 공유 명령 0–445 의 상태와 `.err`·`.out` 도 같습니다.
  - 221 집계는 그대로 189/28/2/2 입니다. M5 잔여 장부는 OBJECT_MATCH 2(`kern_xxx`·`vm_unix`)·CODE+BSS_INFERRED 2(`kalloc`·`ns_timer`)·미컴파일 1(`mach_process`)입니다.
- **회귀**(`scratch/p928/regress.py`, 출력 `regress.out`): 80 일 모두 OK 입니다. 도구 칸 차이는 `stage_sparc.py` 하나뿐입니다. §925 반영 비교는 예측대로 여섯 잎(PROVENANCE·MODIFICATIONS·README·DECISIONS 의 입력 해시, `readme_ok`, `expected`)만 기록과 다릅니다.
- **독립 검증** `scratch/p928/verify928.py`(출력 `verify928.out`): **ALL OK 19/19**(출력 SHA `58ed4dbe…`, 약 3 시간 반):
  - 덮어쓰기를 07 에서 스스로 만들고, 차이 파일을 다시 만들었습니다. 스테이지·관문·명령 줄도 스스로 맞댔습니다.
  - run 무결성과 지문, 224 짝과 공유 로그를 확인했습니다. `vm_unix` 객체는 재배치를 모두 풀어 `__text` 592 낱말과 `__data` 142 B 가 원본과 같음을 다시 보았습니다(자체 시험 포함).
  - 기록·07 기록 넷·도구(지운 줄은 다섯 사슬·목록 줄뿐, 시험 파일은 더하기만)·계획·회귀를 확인했습니다.
  - 앞 검증기: `verify927` 하나를 돌렸습니다(사슬 전체). 얼린 §928 전 사본 100 개(매니페스트 `6fd384ab…`)가 맞았고, 그에서 세운 예측대로였습니다. 93 출력은 검사 상태·이름·끝 줄이 같습니다. 811 출력 넷은 `vm_unix` 의 "project text only" BAD 한 줄만 더해 `SOME BAD 81`·`BAD 29` 입니다. 뒤집힘은 셋뿐입니다: `verify925` FAILURES 15/17(도구·앞 검증기), `verify926` 9/12(덮어쓰기 없음·도구·앞 검증기), `verify927` 12/14(덮어쓰기 없음·앞 검증기). 모두 이 절이 바꾼 것을 물은 검사이며, 계획 때의 예측 파일(`0e73b4ca…`)과 같은 세 갈래입니다. 실행 뒤 사본은 `scratch/p928/sweep-after/`(100 개)에 있습니다.
- **한계**: SPARC 컴파일만 했습니다(링크·부팅 없음). 호출 줄의 글(선언 여부, `#if sparc` 꼴)은 바이트가 정하지 못하며, 원본 바이트에서 작성한 것입니다(D024).
- **다음**: M5 잔여의 마지막 미컴파일 단위 `mach_process`(`PSL_T`, 기계 의존), 그 뒤 M4 입니다. 보류 둘(`kern_prot`·`ip_output`)은 그대로입니다.

## 929. M5-SPARC-111 — `mach_process` 의 SPARC 꼴 탐침: `#if sparc` 빈 팔로 PC·`PSL_T` 쓰기를 뺀 두 꼴(코딩 전 계획, 2026-11-20; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만)

### 929.1 사실(python·열람; `scratch/p929/_facts.out`, `_facts1.out`–`_facts4.out`, `_scan.out`, `_globscan.out`, `_cand.out`)
- **차례**: M5 잔여 다섯 가운데 넷이 끝났고(§921·§923·§925·§928), 남은 미컴파일 단위가 `mach_process` 하나입니다.
- **첫 컴파일 오류**(§811 진단 run `m3p811-d1`, `stage/_log/01.err`): `mach_process.c:189: 'PSL_T' undeclared` 하나뿐입니다(상태 1). `PC`·`PS` 는 SDK `architecture/sparc/reg.h` 에 있어(`PC (1)`, `PS PSR (0)`) 오류가 나지 않았습니다.
- **`PSL_T`**(`_scan.py`, 바이트 검색): SPARC SDK 사본(`08_build/artifacts/m0p792/sdk-sparc`, 45 파일)과 스테이지 `m3p928-stage` 의 SPARC 머리 어디에도 없습니다. 스테이지에서 이 이름을 가진 것은 `mach_process.c` 와 i386 `bsd/i386/psl.h` 뿐입니다. SPARC `psl.h` 는 PSR 비트만 정의합니다(단일 걸음 비트 없음).
- **07** `07_kernel/src/bsd/kern/mach_process.c`: 202 줄, SHA `a176c5d4…`, PROVENANCE 535 행(NeXTMach `mk-108.1/bsd/mach_process.c`, plan 197 작성 줄). 공통·SPARC 덮어쓰기는 없습니다. m68k 덮어쓰기(209 줄, `08f1cdcb…`, §444 `PCH`/`PCL`)는 `strip_arms(…, 'm68k', 'plan 444 (m68k)')` 로 07 과 같습니다. 스테이지 `m3p928-stage`(매니페스트 `e5c6bbb8…`)의 파일은 07 과 같습니다. 스테이지에서 이 파일을 글로 들이는 것은 없습니다.
  - PT_STEP/PT_CONTINUE 갈래: 163 행 `thread = …`, 164–168 행 `#if NeXT` `locr0 = thread->_uthread->uu_ar0;`, 169–170 행 `if ((int)uap->addr != 1) locr0[PC] = (int)uap->addr;`, 171 행 NSIG 검사, 174–186 행 `uu_cursig`, 188–189 행 `if (uap->req == PT_STEP) locr0[PS] |= PSL_T;`, 190 행 `resume:`.
- **원본 행**(`_facts.py`·`_facts1.py`): `_ptrace` 0xf0013acc–0xf0013d2c, 608 B(152 낱말), 함수 하나(`save` 하나, 끝 `ret`·`restore`). 앞 기호 0xf0013a54(`_reboot`, `kern_xxx`), 뒤 기호 0xf0013d2c(`_thread_psignal`). 부름 넷 `_pfind`·`_psignal`·`_clear_wait`·`_task_resume`. 자료 참조는 `_active_u`(0xf0133dd8, 원본 `__common`)와 상수 `0x1ef8`(`threadmask`)뿐입니다.
- **원본 PT_STEP/PT_CONTINUE 갈래**(`_facts4.py`, 모든 메모리 명령):
  - `uap`(`%l0`)는 +0·+4·+12 만 읽습니다. **`uap->addr`(+8) 읽기가 함수 어디에도 없습니다.** 그래서 PC 쓰기(169–170 행)는 SPARC 원본에 없습니다.
  - 0xf0013c7c 부터 `resume` 까지 `thread->_uthread`(thread+0x84)를 두 번 읽고, 그 포인터는 +0x48 바이트 쓰기 둘(`uu_cursig = 0`, `= uap->data`)에만 씁니다. 그 포인터로 낱말을 읽지 않습니다(`uu_ar0` 읽기 없음). PT_STEP(9) 재검사와 PS 쓰기도 없습니다.
  - 첫 `_uthread` 읽기(0xf0013c8c)는 NSIG 검사 `bgu`(0x18800023, 지움 비트 0)의 지연 칸에 있습니다. 비교 뒤, 분기가 어느 쪽으로 가든 실행됩니다. 곧 `if` 몸 안의 읽기가 아니라 조건 없는 읽기입니다.
- **참조 객체**: x86 `s6ln-g1a/out/L2_140__mach_process.o`(`ba60c6e6…`, `__text` 539 B 하나, 색인 278·279 의 stderr 0 B), m68k `m7p787-cc1/out/R_mach_process.o`(`ab83789a…`, `__text` 498 B 하나, 색인 294 의 stderr 0 B).
  - 외부 텍스트는 둘 다 `_ptrace` 0 하나입니다. 외부 미정의는 둘 다 `_active_u`·`_clear_wait`·`_pfind`·`_psignal`·`_task_resume` 다섯입니다.
  - COMMON: x86 `____xxx_state` 4·`_master_cpu` 4, m68k `_master_cpu` 4·`_pv_head_table`·`_pv_list_zone`(m68k `pmap.h` 덮어쓰기, §926.1). `m3p928-cc` SPARC 객체 225 개에 `____xxx_state` 는 없고, `_master_cpu` 는 107 개에서 모두 8 B 입니다(`_facts2.out`).
- **명령 줄**: G1X(`m3p809-g1x.cmd`)에 `mach_process.c` 줄이 있고, `m3_sparc_wide.sparc_line(…, False, 출력)` 은 §811 d1 줄과 출력 이름 말고 같습니다(깃발 `-g -O2 -fno-omit-frame-pointer`, D183). `m3p928-cc.cmd` 에는 없습니다.
- **후보 글**(`_cand.py`, scratch 에서만 만듦): 두 후보 모두 208 줄이고, 표지 줄 여섯, `strip_arms(…, 'sparc', 'plan 929 (SPARC)')` 로 07 과 바이트째 같습니다. 07 171 행은 174 행, 190 행은 196 행으로 옮겨집니다.
- **빈 `#if sparc` 팔 + `#else` 꼴의 선례**: SPARC 덮어쓰기 `bsd/kern/tty.c` 1302 행(§915)과 `bsd/net/if_vtrip.c` 353 행(§912).
- **지문 기준**: `08_build/artifacts/m3p928/tools-post.txt`(SHA `999e6571…`; §928 앞·뒤와 §927 뒤가 같음). `m3p928-cc` 의 `tools.actual` 은 `m3p832-cc/tools.actual` 과 같습니다.
- **앞 검증기 기준**: `verify928.out`(ALL OK 19/19, `58ed4dbe…`)과 그 sweep 출력 100 개(`scratch/p928/sweep-after/`)입니다. 156 개 검증기 스크립트에서 공용 디렉터리를 훑는 곳 12 군데(`_globscan.out`)는 `m5-sparc-*-adopt-2026111[45].json`·`m3p(815–923)-cc` 꼴만 고르므로, 이 절의 새 이름(`m5p929-*`, `m5-sparc-ptrace-929-20261120.json`)에 걸리지 않습니다.

### 929.2 방법(새 도구 `10_tools/reconstruction/m5_sparc_ptrace.py`; §926·§927 도구를 들여 쓰되 고치지 않음)
1. **후보 둘**(표지 `plan 929 (SPARC)`, D024; 실행 전 고정):
   - `q01`: 169–170 행을 빈 `#if\tsparc` 팔의 `#else` 쪽에 두고, 188–189 행도 같게 둡니다. `locr0` 대입(164–168 행)은 그대로입니다.
     ```
     #if	sparc	/* plan 929 (SPARC): the SPARC original _ptrace never reads uap->addr (no PC write; 0xf0013acc-0xf0013d2c); authored from the bytes (D024) */
     #else	/* plan 929 (SPARC) */
     		if ((int)uap->addr != 1)
     			locr0[PC] = (int)uap->addr;
     #endif	/* plan 929 (SPARC) */
     …
     #if	sparc	/* plan 929 (SPARC): no PSL_T on SPARC (the SDK sparc psl.h has none); the original has no PT_STEP test here; authored from the bytes (D024) */
     #else	/* plan 929 (SPARC) */
     		if (uap->req == PT_STEP)
     			locr0[PS] |= PSL_T;
     #endif	/* plan 929 (SPARC) */
     ```
   - `q02`: 첫 팔이 164–170 행(`locr0` 대입까지)을 감쌉니다. 둘째 팔은 `q01` 과 같습니다.
   - 예측(판정 기준 아님): `q01` 은 `locr0` 대입이 죽은 읽기라 지워지고, `_uthread` 읽기는 NSIG 검사 앞에 남아 원본과 같을 것으로 봅니다. `q02` 는 첫 `_uthread` 읽기가 `if` 안으로 들어가 자리가 달라질 수 있습니다. 둘 다 지지되면 바이트가 가르지 못하는 것이고, 반영 꼴은 사용자가 정합니다.
2. **탐침 스테이지** `08_build/runs/tools/m5p929-q01-stage`·`-q02-stage`: `m3p928-stage` 를 매니페스트와 맞댄 뒤 복사하고 `src/bsd/kern/mach_process.c` 하나만 바꿉니다. 도구가 단정합니다: 07 SHA·줄 수, 앵커(163·164·168·169·170·171·187·188·189·190 행), 팔을 걷으면 07, 바뀐 파일이 이것 하나, 매니페스트(`.manifest.json`).
3. **도구의 순수 부분**: §926 의 `section_kind`·`judge`·`expected_symbols`·`symbol_gate` 는 `vm_unix` 의 크기·`__data`·함수 열·기준 셈에 묶여 있어 쓰지 않고(`V.section_kind([('__TEXT','__text',608)])` = `'other'`, `V.expected_symbols` 는 셈 단정에 걸림), 이 단위의 것을 새로 둡니다. `dep_line`·`sparc_line`·`manifest_ok`·`collect_fail_ok`·`status_ok`·`section_names`·`obj_symbols`·`strip_arms` 는 그대로 씁니다.
4. **명령** `m5p929-sparc-q01`·`-q02`(run 둘, 각 RUN 둘): `-M` 줄(`m3_sparc_wide.dep_line`)과 컴파일 줄(`sparc_line(G1X 줄, False, 'stage/P929qNN__L2_140__mach_process.o')`), EXPECT 하나. 도구는 §926 `commands()` 를 불러 221 줄 재현 단정만 거치고(돌려받은 `vm_unix` 줄은 버림), 컴파일 줄이 §811 d1 줄과 출력 이름 말고 같음을 단정합니다.
5. **실기** `scratch/p929/run929.sh`(§927 꼴): gnfsd CPU·Recv-Q 확인, LOCK 없음, 지문 앞 = `m3p928/tools-post.txt`, run `q01` → `q02`, 지문 뒤 = 앞. collect 출력은 `scratch/p929/collect-qNN.out`. collect 실패는 컴파일 줄(색인 01)의 종료 값과 빠진 EXPECT 뿐일 때만 계속합니다(컴파일 실패로 적음).
6. **판정**(`compare`, 후보마다):
   - 전역: 07(202 줄·SHA)·이미지 SHA, 바탕 스테이지 = 매니페스트, 탐침 스테이지 = 바탕 + 바뀐 파일 하나, 참조 객체 SHA, 지문 앞 = 뒤 = 기준.
   - run 무결성: §927 `run_info` 와 같은 검사(run 이름·준비 원본 = 그 후보 스테이지 명시). 컴파일 실패 갈래는 §927 처럼 스테이지 매니페스트와 저장한 collect 출력을 봅니다.
   - 절: 정확히 `__TEXT,__text` 608 B 하나(빈 절도 안 됨).
   - 기호(정확한 기대, 실행 전 고정; STABS 는 `obj_symbols` 가 뺌): 외부 텍스트 = `_ptrace` 0 하나. 외부 미정의 = x86 ∩ m68k 다섯(`_active_u`·`_clear_wait`·`_pfind`·`_psignal`·`_task_resume`), 더해진 것은 점 이름 다섯(`.div`·`.rem`·`.udiv`·`.umul`·`.urem`)만 허용. COMMON = x86 ∩ m68k 를 8 로 올린 것(`_master_cpu` 8) 정확히. `____xxx_state`·`_pv_*`·자료·ABS·지역 텍스트·지역 미정의 없음, 중복 없음.
   - 지지: 배치 `__text` 0xf0013acc, 함수 하나 `_ptrace`, 범위 [0, 608], L1 사유 없는 `OBJECT_MATCH`, `MATCH`, 바이트·참조 차이 0, 미검증 0.
   - 지지되지 않으면 `func_report` 를 적습니다. 컴파일 실패 후보는 객체·기호·L1·`func_report` 를 건너뛰고 '컴파일 실패' 로만 적습니다.
   - 진단 기대(판정과 따로): 컴파일 stderr 0 B(x86·m68k 0 B), `-M` stderr 0 B, `-M` 출력에 소스가 있음.
   - 두 후보 객체의 파일째 같음을 적습니다.
   - 잔여 장부: 지지되어도 `mach_process` 는 '탐침 지지, 받아들이지 않음' 입니다. 받아들임(SPARC 덮어쓰기)은 사용자 결정(D236) 뒤 다음 절입니다.
7. **기록** `09_validation/reconstruction/m5-sparc-ptrace-929-20261120.json`(두 번 만들어 바이트째 같음). 입력 해시(바탕·후보 매니페스트, 후보 파일, 07, m68k 덮어쓰기, 참조 객체·stderr, G1X·815·d1 명령 파일, 도구 명령 파일·`run.cmd`·`output.manifest`, 지문), 컴파일 실패 후보의 저장한 collect 출력)와 도구 SHA(새 도구와 들인 모듈)를 둡니다.
8. **합성 시험** `test_m5_sparc_ptrace.py`:
   - 후보 글: 시험 안에서 따로 만든 글과 같음, 걷으면 07; 음성: 앵커 틀림, 07 SHA 틀림, 팔 밖 표지 줄.
   - 명령: 출력 이름만 다름, d1 줄과 같음.
   - 기호 관문: 다섯 가운데 하나 빠짐, 점 이름 밖 미정의, `____xxx_state`·`_pv_head_table` COMMON, `_master_cpu` 4 B, 지역 텍스트, 중복.
   - 절 관문: `__data` 더함, 빈 절, 크기 틀림. 판정 갈래(배치 틀림, 함수 이름·범위 틀림, 미검증 참조). collect 실패 꼴.
9. **독립 검증** `scratch/p929/verify929.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음):
   - 07·m68k 덮어쓰기·덮어쓰기 없음, 두 스테이지(바뀐 파일 하나, 글을 스스로 만들고 걷으면 07), 명령 줄(d1 줄에서 스스로), run 무결성·지문.
   - 객체의 절·기호를 스스로 읽고, 다섯·COMMON 기대를 x86·m68k 객체에서 스스로 셈합니다.
   - 지지된 후보는 `__text` 608 B 전부를 재배치를 풀어 원본과 맞댑니다(§927 검증기 꼴: 외부 기호는 원본 기호표 주소, 지역은 배치). 자체 시험: 재배치 없는 낱말의 비트 하나, 외부 부름 대상 +4, `_active_u` LO10 덧셈값 +4(0x1dc → 0x1e0, HI22 그대로), HI22 는 올림이 생기는 +0x224(0x3c04cf → 0x3c04d0). §927 의 지역 LO10 시험은 이 객체에 지역 재배치가 없을 수 있어 쓰지 않습니다(있으면 더함).
   - 컴파일 실패 후보는 객체를 열지 않고, 실패 꼴(상태·스테이지 매니페스트·collect 출력)만 봅니다. §927 검증기는 게시를 전제하므로 그대로 옮기지 않습니다.
   - 기록·자체 시험·도구 불변(§926·§927·§928 기록의 도구 SHA)·새 도구와 시험 출력·계획 접두.
   - 앞 검증기: `verify928` 을 돌려(사슬 전체, 약 3 시간 반) 출력이 얼린 `verify928.out` 과 검사 상태·이름·끝 줄이 같고, sweep 출력 100 개도 얼린 사본(`scratch/p929/p928-sweep/`, `MANIFEST.json`)과 같아야 합니다. 얼린 사본은 사슬을 돌리기 전에 만듭니다(사슬이 sweep 디렉터리를 다시 씀). 이 절은 07·앞 도구·덮어쓰기를 바꾸지 않으므로 뒤집힘 0 을 예측합니다(정적 근거: 계획 검사는 모두 접두 꼴, HANDOFF·STATUS·`10_tools` 목록 검사 없음, 공용 디렉터리 훑기 12 곳은 새 이름에 안 걸림). 지금 FAIL 인 검사는 FAIL 로 남아야 하고, 하나라도 상태가 다르면 실패로 둡니다.

### 929.3 하지 않는 것
- 07 본 트리·덮어쓰기·`stage_sparc.py`·앞 도구를 바꾸지 않습니다(탐침 스테이지만). 지지되어도 받아들이는 것은 사용자 결정 뒤입니다.
- 셋째 꼴(예: `#ifdef`·`#if !sparc` 철자, 주석 위치)은 바이트가 가르지 못하므로 만들지 않습니다. 원본에 PC 쓰기가 없다는 것은 바이트(+8 읽기 없음)가 정하므로, PC 쓰기를 남긴 꼴도 만들지 않습니다.
- x86·m68k 컴파일, 링크, 커밋, M4 는 하지 않습니다. 회귀는 앞 도구를 고치지 않으므로 돌리지 않습니다(§927 꼴).

### 929.4 교차검토(codex, 코딩 전, 2026-11-20; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 8 건을 하나씩 열거나 다시 셈해 판정했습니다(`scratch/p929/_codex_chk.py`·`.out`, `_selfchk.out`). 내 초안의 오류부터 적습니다.

내 오류:
1. 초안은 첫 `_uthread` 읽기를 "검사보다 앞서" 읽는다고 적었습니다. 지연 칸의 명령은 비교 뒤에 실행되므로 틀린 서술입니다. "조건 없이 읽는다" 는 결론은 그대로이고, 문구를 고쳤습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | §926 `section_kind`·`judge`·`expected_symbols` 는 `vm_unix` 에 묶여 못 씀 | `_codex_chk.py`: `V.section_kind([('__TEXT','__text',608)])` = `other`, `V.expected_symbols([], [])` 는 `reference counts` 단정 실패; `m5_sparc_vmunix.py:61–128` 열람 | ✅ 채택: 929.2 의 3 을 더해 새로 둠 |
| 2 | 컴파일 실패 갈래를 끝까지 나눠야 함; §927 검증기는 게시를 전제; collect 출력을 기록 입력에 | `verify927.py:156–160`(상태 `00 0`·`01 0` 을 바로 단정), `m5_sparc_procdup.py:335–336`(실패 때 `COLLECT` 를 입력에 더함) 열람 | ✅ 채택: 판정·기록·검증기에 실패 갈래를 적음 |
| 3 | §927 자체 시험의 지역 LO10 이 없을 수 있음; `_active_u+4` 에 +4 는 LO10 만 바꿈 | `verify927.py:276–287` 열람(`not r['ext']` LO10 을 고름); python: 0xf0133ddc → HI22 0x3c04cf·LO10 0x1dc, +4 → 0x1e0(HI22 같음), +0x224 → HI22 0x3c04d0 | ✅ 채택: 자체 시험을 외부 LO10 +4 와 올림 생기는 HI22 +0x224 로 |
| 4 | 바이트 주장은 맞음, 다만 지연 칸은 비교 뒤 실행 | `_facts4.out`(`%l0` 은 +0·+4·+12, `_uthread` 포인터는 +72 바이트 쓰기만); python: 0x18800023 지움 비트 0·조건 12(`gu`) | ✅ 채택(내 오류 1) |
| 5 | 두 후보는 전처리 구조에 문제 없음, 걷으면 07; 컴파일은 안 해 봄 | `_cand.out`(둘 다 strip == 07, 208 줄, 171 → 174·190 → 196); `strip_arms` 는 표지 없는 줄을 남김(`m5_sparc_vmkern.py:51–74`) | ✅ 사실 확인(실제 컴파일은 실기에서) |
| 6 | 기호 관문은 STABS 를 뺀다고 적을 것; 한 절 관문은 지지를 거부할 뿐 | `m5_sparc_vmkern.py:137–145`(`if y['stab']: continue`) 열람 | ✅ 채택: 문구에 적음 |
| 7 | `V.commands()` 를 단정용으로만 쓰는 것과 `dep_line` 은 맞음 | `_codex_chk.py`: `V.commands()` 성공, `dep_line` 은 `-c`·`-o 출력` 을 빼고 `-M` 을 더한 것만 다름, 소스 있음 | ✅ 사실 확인: 돌려받은 줄은 버린다고 적음 |
| 8 | 뒤집힘 0 은 정적 근거일 뿐; 얼리기는 사슬 전에; 지금 FAIL 은 FAIL 로 | `_selfchk.out`: 사슬 검증기의 계획 검사는 모두 `startswith` 꼴(`verify911.py:424–427`·`verify923.py:478–480`·`verify924.py:421–423`·`verify927.py:309–312`·`verify928.py:442–447`), HANDOFF·STATUS 검사 없음; `_globscan.out` 12 곳 | ⚖️ 부분채택: 이미 계획한 꼴이지만 근거와 FAIL 유지를 문구에 적음 |

### 929.5 결과(2026-11-20; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만)
내 오류(먼저): 계획 단계의 오류(지연 칸 서술)는 929.4 에 적고 코딩 전에 고쳤습니다. 코딩·실행 중 오류는 넷이고, 모두 기록 전에 고쳤습니다.
1. 시험 첫 글의 검사 하나가 뜻과 달랐습니다. "표지 없는 `#if sparc` 줄이 없다" 를 물으려 했는데, 표지 글자만 지운 글에서 `#if sparc` 를 찾게 썼습니다. 모든 `sparc` 줄이 표지 줄인지 묻는 꼴로 고쳤습니다.
2. 같은 시험에서 비교할 글을 22 자로 잘랐는데 21 자가 맞았습니다(§928 오류 4 와 같은 종류). 접두 비교로 고쳤습니다.
3. **도구의 판정 이름**: 첫 비교에서 `q02` 가 '`invalid`' 로 적혔습니다. §926 `judge` 꼴을 따라 "텍스트 크기만 다름" 을 '절 꼴이 이상함' 과 같은 무효로 묶었기 때문입니다. run 은 온전하고 객체가 다를 뿐이므로, `section_kind` 에 `'text size'`(`__text` 하나, 크기만 다름)를 두고 그 경우를 '지지 안 됨' 으로 적게 고쳤습니다. 시험을 더했고, 첫 비교 출력은 `scratch/p929/cmp-v1/` 에, 고치기 전 도구·시험은 `scratch/p929/*.v1` 에 남겼습니다. 다시 돌린 기록이 첫 출력과 다른 곳은 `q02` 의 `gates_ok`·`section_kind`·`status` 와 도구 SHA 넷뿐입니다.
4. 검증기를 짜 맞출 때 `verify927.py` 줄 색인 단정을 하나 틀리게 적어(84 행을 0 기준 84 로) 첫 실행이 단정에서 멈췄습니다. 단정을 고쳤고, 옮긴 줄(5–85 행)은 그대로입니다.
- **도구**: `10_tools/reconstruction/m5_sparc_ptrace.py`(`stage`·`cmd`·`collect-fail-ok`·`compare`)와 `test_m5_sparc_ptrace.py`(5 시험 통과, `scratch/p929/test_ptrace.out`). §926 도구의 순수 부분(`up8`·`status_ok`·`manifest_ok`·`collect_fail_ok`·`section_names`·`commands` 의 재현 단정)만 가져다 쓰고, 앞 도구는 고치지 않았습니다. 그래서 회귀는 돌리지 않았습니다.
- **탐침 스테이지** `08_build/runs/tools/m5p929-q01-stage`·`-q02-stage`(+ `.manifest.json`): `m3p928-stage` 에서 `src/bsd/kern/mach_process.c` 하나만 다릅니다(208 줄, q01 `218c9e4f…`, q02 `a0618510…`). 팔을 걷으면 07 과 바이트째 같습니다.
- **실기**(`scratch/p929/run929.sh`, 출력 `run929.out`): `m5p929-sparc-q01`·`-q02` 모두 `-M`·컴파일 두 명령이 0 이고 게시되었습니다. 지문은 앞 = 뒤 = §928 뒤(`999e6571…`)입니다. 실행 전 호스트 gnfsd 는 CPU 0.0 %, UDP 2049 Recv-Q 0 이었습니다.
- **판정**(기록 `09_validation/reconstruction/m5-sparc-ptrace-929-20261120.json`, SHA `2720e543…`, 두 번 돌려 바이트째 같음):
  - **`q01` 지지**: L1 은 사유 없는 `OBJECT_MATCH` 이고, `__text` 608 B 하나가 0xf0013acc 에 놓입니다. `_ptrace` [0, 608] 은 `MATCH`(바이트·참조 차이 0, 미검증 0)입니다. 기호 관문 통과(외부 텍스트 `_ptrace` 하나, 미정의 다섯, COMMON `_master_cpu` 8, 그 밖 없음). 컴파일·`-M` stderr 는 0 B 입니다.
  - **`q02` 지지 안 됨**: `__text` 612 B(4 B 큼), L1 `NOT_MATCH`(참조 차이 4), `func_report` 는 `size-differs`. 기호 관문은 통과했습니다.
  - 진단(`scratch/p929/_q02diff.py`·`.out`, 판정과 따로): 두 객체는 앞 20 낱말과 뒤 8 낱말이 같습니다. `q02` 에서는 NSIG 검사 `bgu` 의 지연 칸에 `_uthread` 읽기 대신 `thread` 읽기가 들어가고, `uu_cursig = 0` 의 `_uthread` 읽기와 `clrb` 가 `if` 안의 두 명령이 되어 한 낱말이 늡니다. 곧 바이트는 `locr0` 대입 줄(조건 없는 `_uthread` 읽기, `uu_ar0` 읽기는 죽은 읽기로 지워짐)을 요구합니다. 929.2 의 예측과 같습니다.
  - M5 잔여 장부: `mach_process` 는 '탐침 지지(q01), 받아들이지 않음' 입니다(OBJECT_MATCH 2·CBI 2·탐침 지지 1). 221 집계는 그대로입니다.
- **독립 검증** `scratch/p929/verify929.py`(출력 `verify929.out`): **ALL OK 19/19**(출력 SHA `e6e1f8b8…`, 앞 검증기 사슬 포함):
  - 07·m68k 덮어쓰기·덮어쓰기 없음을 보았습니다. 두 스테이지의 글은 내용으로 줄을 찾아 스스로 만들었고, 걷으면 07 입니다. 명령 줄은 §811 d1 줄에서 스스로 만들었습니다. run 무결성·지문·stderr 0 B 도 확인했습니다.
  - 원본 행: `_ptrace` 가 [0xf0013acc, +608) 의 유일한 외부 텍스트 이름이고, `save` 는 시작에 하나, `uap->addr`(`[%l0+8]`) 읽기는 없습니다.
  - 두 객체의 절·기호를 스스로 읽었고, 미정의 다섯·COMMON 은 x86·m68k 객체에서 스스로 셈했습니다.
  - **재배치를 가리지 않고 모두 풀었습니다.** `q01` 의 `__text` 152 낱말 전부가 원본 낱말과 같습니다(재배치 20, 모두 외부: HI22 11·LO10 5·WDISP30 4). `q02` 는 612 B 라 맞을 수 없고, 기록의 지지 여부가 이 판단과 같습니다.
  - 자체 시험: 재배치 없는 낱말의 비트 하나, 외부 부름 대상 +4, `_active_u+4` LO10 덧셈값 +4(0x1dc → 0x1e0), HI22 덧셈값 +0x224(0x3c04cf → 0x3c04d0)가 모두 잡혔습니다.
  - 기록·도구 불변(§926·§927·§928 기록의 도구 SHA)·시험 출력·계획 접두도 확인했습니다.
  - 앞 검증기: `verify928` 하나를 돌렸습니다(사슬 전체). 돌리기 전에 얼린 사본 101 개(매니페스트 `d338da75…`)가 맞았고, `verify928` 은 ALL OK 19/19 로 검사 상태가 얼린 출력과 같습니다. sweep 출력 100 개도 FAIL 인 검사까지 검사 상태·끝 줄이 얼린 사본과 같습니다(예측한 뒤집힘 0 과 같음). 실행 뒤 사본은 `scratch/p929/sweep-after/`(101 개)에 있습니다.
- **한계**: SPARC 컴파일만 했습니다(링크·부팅 없음). 팔의 꼴(`#if sparc` 빈 팔 + `#else`, 주석)은 바이트가 정하지 못하며, 원본 바이트에서 작성한 것입니다(D024). 아직 07 에 반영하지 않았습니다.
- **사용자 결정 D236**(2026-11-21): "q01, SPARC 덮어쓰기 (Recommended)" — `07_kernel/v183.34/sparc/src/bsd/kern/mach_process.c`(= 07 + q01 팔, 208 줄).
- **다음**: 받아들임 §930 에서 다음을 합니다.
  - `stage_sparc.py` 의 `SPARC_C` 등록과 스테이지 관문을 둡니다(§928 꼴).
  - 출처(PROVENANCE·MODIFICATIONS·README)를 적습니다.
  - 전체 재컴파일(225 + `mach_process` = 226 객체)로 다른 225 객체가 파일째 그대로인지 확인합니다.
  - `verify929` 의 '공통·SPARC 덮어쓰기 없음' 검사는 덮어쓰기를 두면 실패하므로, 그 절에서 이름 붙인 허용으로 적습니다(얼린 검증기는 고치지 않음).
  - 그 뒤 M5 는 보류 둘(`kern_prot`·`ip_output`)만 남고, 다음은 M4 입니다.

## 930. M5-SPARC-112 — D236 반영: `mach_process.c` SPARC 덮어쓰기(§929 `q01`), 226 객체 전체 재컴파일(코딩 전 계획, 2026-11-21; 실기는 컴파일만, 07 본 트리 불변)

### 930.1 사실(python; `scratch/p930/_facts.out`, `_pred.out`)
- **D236**: `q01` 꼴을 SPARC 덮어쓰기 `07_kernel/v183.34/sparc/src/bsd/kern/mach_process.c` 에 둡니다. 07 본 파일·x86·m68k(§444 m68k 덮어쓰기)는 그대로입니다.
- **덮어쓰기 글**: §929 탐침 파일(`m5p929-q01-stage/src/bsd/kern/mach_process.c`, 208 줄, `218c9e4f…`)의 표지 `plan 929 (SPARC)` 여섯(169·170·173·191·192·195 행)을 `plan 930 (SPARC)` 로 바꾼 글입니다. 208 줄, SHA `124683f2…`, 07(202 줄, `a176c5d4…`)과의 차이는 +6/−0 입니다. 번호를 929 로 되돌리면 탐침 파일과 같습니다. 탐침 파일에는 다른 `plan 929` 글과 `plan 930` 글이 없습니다.
- **고지**: 07 `mach_process.c` 에는 CMU 고지(`Carnegie` 8 번)와 Berkeley 고지(`Regents` 1 번)가 있고, `Apple`·`APPLE` 은 없습니다. 팔 여섯 줄은 작성 줄(D024)입니다.
- **지금 상태**:
  - SPARC 덮어쓰기 파일 55, `SPARC_C` 36(마지막 928), `OVLFROM` 3.
  - 스테이지 `m3p928-stage`(매니페스트 `e5c6bbb8…`, 파일 891, `replaced` 61·`added` 9, 사전 검사 3, `test_stage` = `m3p925-stage`)에서 `mach_process.c` 는 07 본 파일이고, 바탕 `m3p809-stage` 에 있습니다. 그래서 덮어쓰기는 `replaced` 에 들어가 62·9 가 될 것입니다.
  - 관문 58(`m3p928/gates/gates.json`, 모두 참, `sparc928` 없음).
  - 덮어쓰기 파일과 차이 파일 `sparc-mach_process.diff` 는 아직 없습니다. DECISIONS 에는 D236 행이 이미 있습니다(§929.5, 240 줄).
- **§928 전체 run** `m3p928-cc`: RUN 448(컴파일 225, `-M` 223), EXPECT 225, 상태 448 모두 0. `V928__` 는 452 번(컴파일 225 + EXPECT 225 + 머리 주석 2)이고, `mach_process` 줄은 없습니다.
- **§929 탐침**: `m5p929-sparc-q01.cmd` 는 RUN 2·EXPECT 1(`P929q01__L2_140__mach_process.o`)이고, 객체는 사유 없는 OBJECT_MATCH 입니다(기록 `m5-sparc-ptrace-929-20261120.json`, `2720e543…`).
- **PROVENANCE**: 1334 줄. 07 행은 일곱 칸이고, 종류 `nextmach`, 판 NeXTMach URL·커밋 `f6bdb9c3…`, 원 경로 `mk-108.1/bsd/mach_process.c`, 고지 칸 "notices in the file (D013; license judgement is the user's); authored lines (D024)" 입니다. MODIFICATIONS 869 줄, README 60 줄(46 행 15,700 자, `mach_process` 글자 없음).
- **얼린 기준** `scratch/p930/p929-sweep/`(§929 검증기 출력 뒤, §929.5 문서 변경 전): `verify929.out`(ALL OK 19/19) + `scratch/p929/sweep-after/` 101 개 = 102 파일, 매니페스트 `scratch/p930/p929-sweep.MANIFEST.json`(`03f71fe8…`). 그 뒤 §929.5 에서 계획·DECISIONS(D236)·HANDOFF·STATUS 가 바뀌었고, 예측은 이 변경까지 포함합니다.
- **앞 검증기 예측**(술어를 읽어 세움; 지금 OK 인 관련 검사 190 종류는 `_pred.out`):
  - `verify811`(출력 넷): 덮어쓰기 파일마다 PROVENANCE 일곱 칸 한 행·파일 SHA·MODIFICATIONS 한 행을 요구하고, Darwin 표지가 없는 파일에는 "project text only"(`Apple`·`Carnegie` 없음)를 요구합니다(`verify811.py:14–21`·`:54–55`). 새 파일은 CMU 고지가 있으므로 `BAD 07_kernel/v183.34/sparc/src/bsd/kern/mach_process.c: project text only` 한 줄이 파일 차례대로 더해지고, 끝 줄은 `SOME BAD 81` → `SOME BAD 82` 입니다. 개수 글(`16 overlay files (56)`·'lines added')은 글만 바뀝니다.
  - `verify928`: 앞 검증기 검사(`verify928.py:494` 줄의 검사)가 811 출력을 `SOME BAD 81` 로 못 박으므로 거짓이 됩니다. 도구 검사(`:428–440`)는 §925 판 `stage_sparc.py` 에서 지워진 줄이 정확히 다섯(차례와 머리 글 고정)인지 묻습니다. 이 절은 §928 이 더한 줄만 고치므로 참으로 남을 것으로 봅니다. 다만 difflib 정렬에 기대므로, 고친 뒤 같은 셈을 scratch 에서 돌려 확인합니다(사본 모의: 지운 줄 다섯·머리 글 그대로, `_sim.out`). 기록 검사(`:372–385`)는 '기록의 도구 SHA = 지금 파일' 을 묻고 §928 기록 도구에 `stage_sparc.py` 가 있으므로 거짓이 됩니다. 그래서 19/19 → 17/19(기록·앞 검증기)로 예측합니다.
  - `verify929`: '07 … 공통·SPARC 덮어쓰기 없음'(`verify929.py:102`), 도구(`:370`; §928 기록 도구에 `stage_sparc.py`), 앞 검증기(`verify928` 이 바뀜)가 거짓이 되어 19/19 → 16/19 로 예측합니다.
  - 그 밖의 96 출력은 상태 열·끝 줄이 그대로로 예측합니다. `verify925` 의 도구·앞 검증기, `verify926` 의 '07…'·도구·앞 검증기, `verify927` 의 '07…'·앞 검증기 검사는 §928 뒤로 이미 거짓입니다(얼린 출력에서 확인). `verify927` 의 도구 검사는 참이고, §926·§927 기록 도구에 `stage_sparc.py` 가 없으므로 참으로 남습니다(`verify927.py:304–308`). §928 의 `stage_sparc.py` SHA 나 §928 기록을 참조하는 검증기는 `verify928`·`verify929` 둘뿐입니다(전수 grep). 문서 검사는 '보존본 접두 + 그 뒤 첫 행' 꼴이거나, README 는 "61 분할 줄, 46 행만 바뀜" 꼴입니다. 둘 다 §928 의 같은 종류 덧붙임에서 뒤집히지 않았습니다. 공용 디렉터리 훑기 12 곳(§929.1)은 새 이름(`m3p930-*`, `m5-sparc-ptrace-adopt-20261121.json`)에 걸리지 않습니다.
- **회귀의 시간 의존 기록**:
  - §928 반영 비교(`m5_sparc_vuadopt.py compare`)의 문서 검사는 이 절의 행만 읽습니다. 다만 `readme_ok` 는 README 전체에서 `sparc/src/vm/vm_unix.c` 가 한 번이기를 요구하므로(`m5_sparc_vuadopt.py:121`), 새 README 문장에는 그 글자를 넣지 않습니다. MODIFICATIONS 도 `vm_unix` 경로 수를 셉니다(`:293`). 입력 해시에는 문서가 없습니다(`:304–307`). 그래서 기록과 같을 것으로 예측합니다.
  - §929 비교(`m5_sparc_ptrace.py compare`)는 전역 조건에 '공통·SPARC 덮어쓰기 없음'(`no_sparc_overlay`)을 둡니다. 그래서 덮어쓰기를 두면 `global_ok` 가 거짓이 되고, 판정이 '무효' 로 바뀝니다. 실제 도구를 메모리 안에서 돌린 모의(`scratch/p930/_sim929.py`·`.out`; 덮어쓰기 경로에서만 `os.path.exists` 를 참으로)에서 바뀌는 잎은 19 개입니다: `summary` 의 `no_sparc_overlay`·`global_ok`·`expected`; `q01` 의 `status`·`gates_ok`·`supported` 와 새 `func_report._ptrace` 일곱 잎(크기·범위 608, `same`, `MATCH`, 차이 0); `q02` 의 `status`·`gates_ok`(`q02.supported` 는 원래 거짓이라 그대로); 잔여 장부의 `units.mach_process`·`supported_candidates` 와 `counts` 의 열쇠 둘. 이것은 이름 붙인 허용이며, 회귀 스크립트가 이 19 경로와 값을 맞댑니다.
  - §925 반영 비교의 여섯 잎 예외(§928.1)는 그대로입니다.

### 930.2 방법(§928 꼴; 반영 비교는 새 도구)
1. **07 기록**(D236 범위; PROVENANCE·MODIFICATIONS·README 는 고치기 전에 `scratch/p930/*.before930` 로 보존; DECISIONS 는 이 절에서 고치지 않음):
   - 새 파일 `07_kernel/v183.34/sparc/src/bsd/kern/mach_process.c` = `mp_build(07 본 글, 930)`. 차이 `06_reconstruction/evidence/sparc-mach_process.diff`(07 → 덮어쓰기, difflib, +6/−0).
   - PROVENANCE 끝 한 행(일곱 칸):
     - 종류 `nextmach`, 판 'NeXTMach URL 커밋, through 07_kernel/src/bsd/kern/mach_process.c (SHA-256 …); D013, D024, D236', 원 경로 `mk-108.1/bsd/mach_process.c`.
     - 고지 칸: 07 행 글 + 'the SPARC arms (plan 930) are authored from the original bytes (D024), no reference text'.
     - 바뀜 칸은 '2026-11-21 plan 930 (D236): …' 로 시작합니다. 팔 둘의 자리, 원본 근거(0xf0013acc–0xf0013d2c 는 `uap->addr` 를 읽지 않고 PT_STEP 재검사가 없음, SDK `psl.h` 에 `PSL_T` 없음), 참조 글 없음, §929 `q01`(`q02` 는 612 B 로 지지 안 됨), 차이 파일을 적고, 'file SHA-256 …' 으로 끝납니다.
     - 증거 칸: §929 기록, 반영 기록.
   - MODIFICATIONS 끝 한 행(덮어쓰기 경로를 백틱으로 한 번), `v183.34/README.md` 46 행 끝 한 문장(줄 수 그대로; `sparc/src/vm/vm_unix.c` 글자 없음; x86 은 07 본 파일, m68k 는 §444 덮어쓰기를 쓴다고 적음).
2. **`stage_sparc.py`**(§928 이 더한 줄만 고치고, §925 판에 있던 줄은 더 고치지 않음):
   - 등록: `SPARC_C['src/bsd/kern/mach_process.c'] = 930`(37 항목), 허용 계획에 930, 머리 설명에 Plan 930 문단.
   - 상수: `STAGE_928`·`STAGE_928_SHA`(`e5c6bbb8…`), `MP`, `MP_PROBE`(`m5p929-q01-stage`), `MP_PROBE_SHA`(`218c9e4f…`), `MP_MAIN_SHA`(`a176c5d4…`), `MP_POS = [169, 170, 173, 191, 192, 195]`.
   - `mp_marks(n)`·`mp_build(main_text, n)`: 07 SHA·202 줄·앵커(163·164·168·169·170·171·187·188·189·190 행)를 단정하고, 169–170 행과 188–189 행을 빈 팔의 `#else` 쪽에 둡니다. `vk_strip` 으로 걷으면 07 이어야 합니다.
   - `mp_restore`(= `mp_build(main, 930)` 일 때만 07 본 글)와 `mp_number_back`(표지 여섯의 자리·글이 정확하고 `plan 929` 글이 없을 때만 930 → 929).
   - `precheck_930`, 세 항목: `m3p928-stage`(매니페스트 SHA 고정)와 경로가 같고 내용은 `mach_process.c` 만 다름; 그 파일 = 다시 만든 글, 복원·표지 맞음; 되돌린 글 = §929 `q01` 탐침 파일(SHA 고정), 출처는 SPARC 덮어쓰기.
   - 사슬: 선택 사슬 둘 맨 앞에 `PLAN >= 930`, 관문 사슬에 `(928, STAGE_928) if PLAN >= 930`(관문 59, 새 이름 `sparc928`).
   - 시험(`test_stage_sparc.py`, §928 꼴): `test_mach_process_restore`·`test_precheck_930`. 표지 빈칸·지시문 바꿈·표지 더함·`plan 929` 글 끼움·`#else` 쪽 글 바꿈 음성; 앞 계획에서 `skip`, 930 에서 `sparc_c`; `precheck_930` 양성·음성(다른 파일 바뀜, 출처 다름, 얼린 탐침 파일 바뀜, 바탕 매니페스트 바뀜).
   - 고친 뒤 scratch 에서 `verify928` 도구 검사와 같은 셈(§925 판과의 difflib 지운 줄 다섯·머리 글, 시험 파일은 더하기만)을 돌려 그대로인지 확인합니다.
3. **스테이지** `m3p930-stage`, **관문** `08_build/artifacts/m3p930/gates/gates.json`: 이름 집합 = §928 의 58 + `sparc928`, 모두 참.
4. **명령** `m3p930-cc`(새 도구가 만듦): `m3p928-cc.cmd` 의 RUN·EXPECT 448·225 줄에서 출력 앞머리 `V928__` 만 `V930__` 로 바꾸고, 그 뒤에 §929 `q01` 의 `-M`·컴파일 줄(출력 `P929q01__` → `V930__`)을 붙입니다. RUN 450(컴파일 226, `-M` 224), EXPECT 226, 새 명령 번호 448·449. 도구가 토큰 같음을 단정하고, 주석 줄은 새로 씁니다(바탕의 `V928__` 452 번은 몸 450 + 주석 2). 상태는 450 줄이 차례대로 모두 0 이어야 합니다.
5. **실기** `scratch/p930/run930.sh`(§928 꼴): gnfsd 확인, LOCK 확인, 지문 앞 = `08_build/artifacts/m5p929/tools-post.txt`(`999e6571…`), run, 지문 뒤 = 앞.
6. **반영 비교** 새 도구 `10_tools/reconstruction/m5_sparc_mpadopt.py` `cmd`·`compare`(§928·§929 도구를 들이되 고치지 않음):
   - 전역: 07·이미지 SHA, 덮어쓰기 SHA = `mp_build` 글(복원·번호 되돌림 포함), 지문, 기록(§929·§928 반영·`q01` 객체) SHA.
   - 스테이지 매니페스트: `plan` 930, `base` = `m3p809-stage` 와 그 SHA, `overlays` 둘, `test_stage` = `m3p928-stage` 와 `e5c6bbb8…`, 사전 검사 셋 참, `replaced` 62·`added` 9, `replaced` 안에 한 번, 출처 SPARC 덮어쓰기, `m3p928-stage` 와 `mach_process.c` 만 다름.
   - 관문 이름 집합·모두 참. run 무결성(§928 의 검사).
   - **225 객체**: `m3p928-cc` 의 같은 단위 객체와 짝마다 파일째 같고, 공유 명령 0–447 의 상태·`.err`·`.out` 도 같아야 합니다.
   - **`mach_process`**: §929 판정 함수(`section_kind`·`symbol_gate`·`judge`)로 '지지'; §929 `q01` 객체와 **파일째 같음**(다르면 멈추고 차이를 밝힘); `-M` 출력·stderr 가 §929 `q01` run 과 같음.
   - 221 집계: §928 반영 기록의 집계 그대로(189/28/2/2). 잔여 장부: `kern_xxx`·`vm_unix`·`mach_process` OBJECT_MATCH, `kalloc`·`ns_timer` CBI(다섯 모두 받아들임).
   - 문서 검사(시간 무관, 이 절의 행만): PROVENANCE 의 덮어쓰기 행 = 이 행 하나; MODIFICATIONS 의 덮어쓰기 경로 한 번 + 이 행; README 61 분할 줄, 46 행에 이 문장 한 번, 덮어쓰기 경로 한 번; DECISIONS 의 D236 행 하나(사용자 확정, 덮어쓰기 경로, 선택 글); 차이 파일 재생성·+6/−0.
   - 기록 `09_validation/reconstruction/m5-sparc-ptrace-adopt-20261121.json`(두 번 같음).
7. **시험** `test_m5_sparc_mpadopt.py`(§928 꼴): 명령 대응(접두 틀림·`q01` 줄 틀림·차례 바뀜·EXPECT 빠짐), 상태 rc·색인, 출력 매니페스트, 관문 이름 빠짐·더함·거짓, README 문장 자리, 받아들임 조건(파일째 같음 요구).
8. **회귀** `scratch/p930/regress.py`(§928 꼴): §928 의 80 + §928 반영 비교 + §929 비교 = 82. 출력은 새 자리(`scratch/p930/re*.json`), rc 0 필수, 도구 칸 밖이 기록과 같아야 합니다. 도구 칸 차이는 `scratch/p928/re<plan>.json`(80 개; 없으면 기록)을 바탕으로 셈하고 `stage_sparc.py` 하나만 허용합니다. 예외 둘:
   - §925 반영 비교: §928 과 같은 여섯 잎.
   - §929 비교: 바뀌는 잎이 930.1 의 19 경로와 같고, 새 값이 모의 출력(`_sim929.out`)과 같아야 합니다(`no_sparc_overlay`·`global_ok`·`expected` 거짓, 두 `status` '`invalid`', `q01.func_report._ptrace` 는 `MATCH`).
9. **독립 검증** `scratch/p930/verify930.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음):
   - 07 본 트리 불변, 덮어쓰기를 07 에서 스스로 구성(= 탐침 파일, 번호만), 차이 파일 재생성.
   - 스테이지(= `m3p928-stage` 에서 그 파일만), 관문 이름 집합, 지문, run 무결성, 명령 줄을 스스로 만듦.
   - 225 짝과 공유 로그. `mach_process` 객체는 §929 검증기 꼴로 재배치를 모두 풀어 `__text` 152 낱말을 원본과 맞대고, `q01` 객체와 파일째 같음을 봅니다. 자체 시험을 둡니다.
   - 집계·잔여, 07 기록·D236 행, 기록 재현, 도구(바뀐 것은 `stage_sparc.py`·그 시험 둘뿐, 새 도구·시험 있음), 회귀 출력, 계획 접두.
   - 앞 검증기: `verify929` 하나를 돌립니다(사슬 전체). 돈 뒤 그 출력과 sweep 출력 101 개를, 얼린 기준(매니페스트 SHA 고정)에서 **검증기 안에서 스스로 다시 만든** 예측과 맞댑니다: 96 개는 상태 열·끝 줄이 같음; 811 넷은 정확히 그 BAD 한 줄이 더해지고 끝 줄 `SOME BAD 82`; `verify928` 은 기록·앞 검증기 둘만 FAIL(`FAILURES 17 / 19`); `verify929` 는 '07…'·도구·앞 검증기 셋만 FAIL(`FAILURES 16 / 19`). 그 밖의 뒤집힘이나 줄 수 차이는 실패로 둡니다.

### 930.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, DECISIONS 변경, x86·m68k 컴파일, 링크, 커밋, 보류 둘(`kern_prot`·`ip_output`), M4.
- 앞 도구(§928·§929 도구 포함)·앞 기록·앞 검증기는 고치지 않습니다. `stage_sparc.py` 와 그 시험만 고칩니다.

### 930.4 교차검토(codex, 코딩 전, 2026-11-21; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 6 건을 하나씩 열거나 다시 셈해 판정했습니다(`scratch/p930/_sim.py`·`.out`, `_sim929.py`·`.out`; 인용 줄은 열어 봄). 내 초안의 오류부터 적습니다.

내 오류:
1. `verify928` 을 18/19 로 예측했습니다. 기록 검사도 기록의 도구 SHA(`stage_sparc.py` 포함)를 묻으므로 17/19 가 맞습니다.
2. "`verify925`·`926`·`927` 의 도구 검사는 이미 거짓" 이라고 적었습니다. `verify927` 의 도구 검사는 참이고 참으로 남습니다.
3. §929 비교의 바뀌는 잎에 "두 후보의 `supported`" 를 넣었습니다. `q02.supported` 는 원래 거짓이라 바뀌지 않습니다. 모의로 19 잎을 셈해 고쳤습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | `verify928` 은 기록 검사도 거짓, 17/19; `verify929` 16/19, 811 넷 `SOME BAD 82`; `verify927` 도구 검사는 지금 참 | `verify928.py:372–385` 열람(`rec['tools']` 를 모두 지금 파일과 맞댐); 얼린 `verify927` 출력의 도구 줄 OK, `verify927.py:304–308` 열람; 전수 grep: `ca02c750`·§928 기록을 쓰는 검증기는 `verify928`·`verify929` 뿐 | ✅ 채택(내 오류 1·2) |
| 2 | 지운 줄 다섯은 그대로일 수 있으나 일반 보장은 아님; 구현 뒤 다시 셈하고, 시험은 더하기만 | 사본 모의(`_sim.out`): §925 판 대비 지운 줄 5·머리 글 일치, §928 판 대비 지운 줄은 고치려던 다섯뿐; `verify928.py:436` 열람(`not [l for l in tdiff if l[0] == '-']`) | ✅ 채택: 930.2 의 2 에 구현 뒤 셈과 시험 더하기만을 적음 |
| 3 | §929 비교의 바뀌는 잎 19, `q02.supported` 는 그대로 | `_sim929.py`(실제 도구, 덮어쓰기 경로에서만 `os.path.exists` 참) → 19 잎, `q02.supported` 없음 | ✅ 채택(내 오류 3) |
| 4 | 명령 450/226/224, EXPECT 226, 새 번호 448–449, 주석 따로 | `_facts.out`: `V928__` 452 = 몸 450 + 주석 2; §928 `adopt_lines` 꼴(`m5_sparc_vuadopt.py:88–100`) 열람 | ✅ 사실 확인(실제 셈은 도구 단정으로) |
| 5 | `replaced` 62·`added` 9 | `stage_sparc.py:2094` 열람(`(replaced if os.path.exists(q) else added)`), `_facts.out`: 바탕 `m3p809-stage` 에 `mach_process.c` 있음, §928 61·9 | ✅ 사실 확인 |
| 6 | 그 밖의 누락 없음; 초안 네 곳 고칠 것 | 초안 19·24·60·66 행 근처를 고침(위 오류 셋) | ✅ 채택 |

### 930.5 결과(2026-11-21; D236 반영: SPARC 덮어쓰기 `mach_process.c`, 226 객체 전체 재컴파일; 실기는 컴파일만, 07 본 트리 불변)
내 오류(먼저): 계획 단계의 오류 셋(`verify928` 예측 18/19, `verify927` 도구 검사 서술, §929 비교의 바뀌는 잎에 `q02.supported` 를 넣음)은 930.4 에 적고 코딩 전에 고쳤습니다. 코딩·실행 중 오류는 넷이고, 모두 실행·기록 전에 고쳤습니다.
1. `stage_sparc.py` 편집 스크립트(`scratch/p930/edit_stage.py`) 첫 글의 SHA 단정이 파일의 SHA 를 자기 자신과 맞대어 아무것도 묻지 않았습니다. 적용 전에 §928 기록의 SHA(`ca02c750…`) 전체 값으로 고쳤습니다.
2. 실기 스크립트를 §928 것에서 일괄 바꾸기로 만들 때 머리 주석의 "225 `m3p928-cc` objects" 가 `m3p930-cc` 로 바뀌었습니다. 실행 전에 주석을 바로잡았습니다(명령에는 영향 없음).
3. 회귀 스크립트에서 (가) 마지막 단정을 너무 넓게 써 작업 목록 파일 이름(`scratch/p925/regress.py`)에도 걸렸고, (나) §929 비교의 예측 잎 경로를 `_sim929.out` 글에서 공백·`/` 로 잘라 읽게 썼습니다. 열쇠 `probe invalid/invalid` 에 둘 다 들어 있어 잘못 읽힙니다. 실행 전에 (가) 단정을 바탕 출력 경로로 좁히고, (나) 기록과 모의 JSON 의 잎 차이를 스크립트 안에서 셈하도록(19 단정) 고쳤습니다.
4. 그 확인 중에 빠른 점검 한 줄을 잘못 짜 이름 오류로 멈췄습니다. 파일은 쓰지 않았고, 바로 뒤 직접 셈으로 19 잎을 확인했습니다.
- **07 기록**(D236; 고치기 전 보존본 `scratch/p930/*.before930`, 쓴 스크립트 `scratch/p930/write930.py`):
  - 새 파일 `07_kernel/v183.34/sparc/src/bsd/kern/mach_process.c`(208 줄, SHA `124683f2…`): 07 본 파일의 PC 쓰기(169–170 행)와 `PSL_T` 쓰기(188–189 행)를 빈 `#if sparc` 팔의 `#else` 쪽에 둔 것으로, 표지 `plan 930 (SPARC)` 여섯 줄입니다. 번호를 929 로 되돌리면 §929 `q01` 탐침 파일(`218c9e4f…`)과 바이트째 같습니다.
  - 차이 `06_reconstruction/evidence/sparc-mach_process.diff`(+6/−0, `bd3f1651…`).
  - PROVENANCE 끝 한 행(1334 → 1335 줄; 종류 `nextmach`, 07 행과 같음), MODIFICATIONS 끝 한 행(869 → 870 줄), `v183.34/README.md` 46 행 끝 한 문장(60 줄 그대로; `vm_unix` 경로는 여전히 한 번). DECISIONS 는 고치지 않았습니다(D236 은 §929.5).
- **도구**:
  - `stage_sparc.py`(3313 → 3400 줄): `SPARC_C['src/bsd/kern/mach_process.c'] = 930`(37 항목), 상수 `STAGE_928`·`STAGE_928_SHA`·`MP*`, `mp_marks`·`mp_build`·`mp_restore`·`mp_number_back`·`precheck_930`, 선택 사슬 둘의 `PLAN >= 930`, 관문 사슬 `(928, STAGE_928)`, 허용 계획 930, 머리 설명 한 문단. 편집은 먼저 scratch 사본에 적용해 모의했고(`_sim.out`), 실제 파일은 그 사본과 바이트째 같습니다. §928 판 대비 지운 줄은 §928 줄 다섯뿐이고, §925 판 대비 지운 줄도 `verify928` 이 묻는 다섯 그대로입니다(`_v928tools.out`).
  - `test_stage_sparc.py`: `test_mach_process_restore`·`test_precheck_930` 을 더했습니다(지운 줄 0). 68 시험 모두 통과입니다(`scratch/p930/test_stage_sparc.out`).
  - 새 도구 `m5_sparc_mpadopt.py`(`cmd`·`compare`)와 `test_m5_sparc_mpadopt.py`(6 시험 통과, `scratch/p930/test_mpadopt.out`). §926·§928·§929 도구는 가져다 쓰기만 했습니다.
- **스테이지** `08_build/runs/tools/m3p930-stage`(매니페스트 `d8dbc661…`): 파일 891, `replaced` 62·`added` 9, 사전 검사 3/3. `m3p928-stage` 와는 `mach_process.c` 하나만 다르고, 그 출처는 SPARC 덮어쓰기입니다.
- **관문** `08_build/artifacts/m3p930/gates/gates.json`(`99605de7…`): 59 개 모두 참입니다. 새 이름은 `sparc928` 하나이고 `m3p928-stage` 매니페스트를 재현합니다. 그 밖의 항목은 §928 과 같습니다(`g1` 은 스테이지 이름만 다름).
- **실기**(`scratch/p930/run930.sh`, 출력 `run930.out`): `m3p930-cc` 450 명령이 모두 0 이고 게시되었습니다(1127 파일). 지문은 앞 = 뒤 = §929 뒤(`999e6571…`)입니다. 실행 전 호스트 gnfsd 는 CPU 0.0 %, UDP 2049 Recv-Q 0 이었습니다.
- **판정**(기록 `09_validation/reconstruction/m5-sparc-ptrace-adopt-20261121.json`, SHA `925be63c…`, 두 번 돌려 바이트째 같음): **받아들임**.
  - `mach_process`: 사유 없는 `OBJECT_MATCH`(`__text` 608 B, 0xf0013acc), `_ptrace` `MATCH`, 기호 관문 통과. §929 `q01` 객체(`4feb6de6…`)와 파일째 같고, `-M` 출력과 stderr(0 B)도 `q01` run 과 같습니다.
  - 225 객체(221 + `kalloc`·`ns_timer`·`kern_xxx`·`vm_unix`)는 `m3p928-cc` 와 짝마다 파일째 같습니다. 공유 명령 0–447 의 상태와 `.err`·`.out` 도 같습니다.
  - 221 집계는 그대로 189/28/2/2 입니다. **M5 잔여 다섯을 모두 받아들였습니다**: OBJECT_MATCH 3(`kern_xxx`·`vm_unix`·`mach_process`), CODE+BSS_INFERRED 2(`kalloc`·`ns_timer`).
- **회귀**(`scratch/p930/regress.py`, 출력 `regress.out`): 82 일 모두 OK 입니다. 도구 칸 차이는 `stage_sparc.py` 하나뿐입니다. §928 반영 비교는 도구 칸 밖이 기록과 같습니다. 이름 붙인 예외 둘도 예측대로입니다. §925 반영 비교는 여섯 잎만 다르고, §929 비교는 덮어쓰기가 생겨 '무효' 가 된 19 잎만 다르며 그 값은 메모리 모의(`_sim929.json`)와 같습니다.
- **독립 검증** `scratch/p930/verify930.py`(출력 `verify930.out`): **ALL OK 18/18**(출력 SHA `30d61615…`, 앞 검증기 사슬 포함, 약 3 시간 반):
  - 덮어쓰기를 07 에서 내용으로 스스로 만들고(번호 929 로 만든 글 = 탐침 파일), 차이 파일을 다시 만들었습니다. 스테이지·관문·명령 줄도 스스로 맞댔습니다.
  - run 무결성과 지문, 225 짝과 공유 로그를 확인했습니다. `mach_process` 객체는 재배치 20 개(모두 외부)를 모두 풀어 `__text` 152 낱말이 원본과 같음을 다시 보았습니다(자체 시험 포함).
  - 기록·07 기록 넷·도구(§928 판 대비 지운 줄은 다섯, §925 판 대비도 다섯; 시험 파일은 더하기만)·계획·회귀를 확인했습니다.
  - 앞 검증기: `verify929` 하나를 돌렸습니다(사슬 전체). 돌리기 전에 얼린 사본 102 개(매니페스트 `03f71fe8…`)가 맞았고, 그에서 검증기 안에서 세운 예측과 정확히 같았습니다. 96 출력은 검사 상태·이름·끝 줄이 같습니다. 811 출력 넷은 `mach_process` 의 "project text only" BAD 한 줄만 더해 `SOME BAD 82`·`BAD 30` 입니다. 뒤집힘은 둘뿐입니다: `verify928` FAILURES 17/19(기록·앞 검증기), `verify929` FAILURES 16/19(덮어쓰기 없음·도구·앞 검증기). 모두 이 절이 바꾼 것(덮어쓰기, `stage_sparc.py`)을 묻는 검사이고, 930.4 에서 고친 예측과 같습니다. 실행 뒤 사본은 `scratch/p930/sweep-after/`(102 개)에 있습니다.
- **한계**: SPARC 컴파일만 했습니다(링크·부팅 없음). 팔의 꼴(`#if sparc` 빈 팔 + `#else`, 주석)은 바이트가 정하지 못하며, 원본 바이트에서 작성한 것입니다(D024).
- **다음**: M5 는 보류 둘(`kern_prot` D231·`ip_output`)만 남습니다. 다음은 M4(기계 의존부: 시작·`locore` 구간부터)이고, 그 첫 절은 범위 조사와 차례 계획입니다.

## 931. M4-SPARC-1 — SPARC 기계 의존부(M4)·DriverKit/ObjC(M6) 범위 조사와 차례 계획(코딩 전 계획, 2026-11-21; 조사만, 07·도구 불변, 실기 없음)

### 931.1 사실(python; `scratch/p931/_gaps.out`, `_gap1.out`, `_strings.out`, `_strings2.out`, `_sccs.out`, `_sccs_owner.out`, `_prelim.out`)
- **M5 끝 뒤의 남은 텍스트**: 원본 `__text` 993,944 B 가운데 받아들인 바이트가 557,064 B(56.0 %), 보류 둘(`kern_prot`·`ip_output`)과 그 꼬리가 9,016 B, §919 의 M4·M6 빈 구간 다섯이 427,864 B 입니다(§929 진척 셈, `scratch/p929/_progress.out`).
  - 앞 구간 0xf0002000–0xf000885c(26,716 B): 트랩 표·시작(`_scb`·`_start`), 트랩·창 처리(`sys_trap`·`sys_rtt`·`_flush_windows` 등), libc 문자열 함수, 64 비트 도우미(`__lshldi3` 등), millicode(`.mul`·`.udiv`·`.div` 등). M2 행 30(후보 25·미배정 5), 입구 83(함수 76·자료 이름 6·트랩 표 1).
  - 0xf008c328–0xf00936ac(29,572 B): DriverKit(`driverkit/*.m`, `driverServerServer.c`). M2 행 17.
  - 0xf0094288–0xf00c5f30(203,944 B): 기계 의존 C(`pmap`·`pcb`·`intr`·`machine_clock`·`machdep`·`trap` 등의 x86/m68k 대응 키)와 SPARC ObjC 장치 모듈(`bsd/dev/sparc/kmDevice.m` 등 ObjC 행 17)이 섞임. M2 행 157(후보 106·미배정 51), 함수 입구 1,181.
  - 0xf00c625c–0xf00e03f0(106,900 B): `driverkit/libDriver/*`. M2 행 42.
  - 0xf00e4e24–0xf00f3b60(60,732 B): SPARC DriverKit ObjC(`sparc/IOSPARCDirectDevice.m` 등)와 ObjC 런타임. M2 행 19.
- **어림 분류**(`_prelim.py`, 행 단위라 경계가 겹침; 정확한 셈은 931.2 의 기록): M4 행 157(약 194,460–206,392 B, 함수 1,040), M6 행 108(약 224,192–235,292 B, 함수 1,542).
- **참조 글**: `01_resources` 에 SPARC 커널 기계 의존부 소스는 없습니다(디렉터리·파일 이름 검색). 있는 것은 SPARC SDK 머리 사본(`08_build/artifacts/m0p792/sdk-sparc`, 45 파일)과 Darwin `objc/objc-msg-sparc.s`(M6 런타임 후보)뿐입니다. 4.4BSD-Lite 사본은 `sys/vm` 다섯 파일뿐입니다.
- **원본의 출처 흔적**:
  - ObjC 모듈 표의 절대 경로(`__OBJC,__class_names`): `machdep/sparc/swapgeneric.m`, `bsd/dev/sparc/{km,kmDevice,kmGraphics,EventSrcPCKeyboard,EventSrcPCPointer,PCPointer,SUNMouse,TYPE5Keyboard}.m`, `driverkit/sparc/{SPARCKernBus,SPARCKernDeviceDescription,autoconf_sparc}.m` 등 23 개(접두 `/private/Net/seaport/release/.sources/Sources6/mk_proj/mk-183.34/`). 상대 이름 50 개는 libDriver·ObjC 런타임 모듈입니다(파일 이름꼴 문자열 84 = 절대 23 + `__OBJC` 상대 50 + `__data` 의 SCCS C 이름 11).
  - SCCS 문자열 14 개(`_sccs.out`; `__DATA,__data` 12·`__TEXT,__const` 2): **Sun Microsystems 출처 10 개** — `strncat.c 1.5 88/02/08 SMI`, `fillsysinfo.c 1.60 94/01/03 SMI`, `in_cksum.c 5.9 89/08/31 Copyr 1983 Sun Micro`, `kern_softint.c 1.10 91/06/28 Copyr 1985 Sun Micro`, `mb_machdep.c 1.37 93/08/04 SMI`, `clock.c 2.19 93/06/25 SMI`, `div.c 1.11 92/07/21 SMI`, `scsi_control.c 1.2 89/03/24 SMI`, `scsi_transport.c 1.2 89/03/24 SMI`, `fbutil.c 1.1 88/09/20 SMI`. 그 밖에 `trap.c 2.69 93/06/30`(표지 없음), 버클리 고지 1(이상 `__data`), libDriver·objc 빌드 표지 2(`__TEXT,__const`).
  - Sun 출처 열과 `trap.c` 는 `__data` 의 기계 의존부 자리(M2 자료 지도의 `locore`·`pmap`·`trap`·`conf`·`kmDevice` 이웃, `_sccs_owner.out`)에 있습니다. 자료 지도의 주인은 토큰 근거이지 바이트 소유가 아니므로, 파일→텍스트 범위는 이 절에서 정하지 않습니다.
  - 곧 SPARC M4 의 상당 부분은 Sun(SunOS/Solaris) 소스 계보로 보입니다. SCCS 문자열은 귀속의 단서일 뿐, 파일→텍스트 범위나 적용 라이선스를 정하지 않습니다. 그 글은 우리에게 없고, 받을 수 있는 공개 사본도 확인하지 않았습니다. D013 의 허용은 NeXTMach 글에 대한 것이며 Sun 글에 대한 것이 아닙니다.
- **라이브러리와 같은 코드**(M2 `sparc-libs-compare.tsv`, §801): 399 항목 가운데 `System.sparc` 와 바이트째 같은 것(EQUAL) 40(합 7,652 B), 앞 구간에서 13(`_memcmp`·`_memset`·`_memcpy`·`_strlen`·`_strcpy`·`_strncpy`·`_strcmp`·`_strncmp`·`_bcmp`·`_ffs`·`_abs`·`.udiv`·`.urem`). 원본에만 있는 것(IMAGE_ONLY) 13(`.mul`·`.stret*`·`__ip_*`·`multiply_check` 등).
- **기대는 관계**(원본 바이트의 직접 `call`, `_codex_chk.out`): `__ffsdi2` → `_ffs`; `.udiv`·`.urem` 은 몸을 함께 쓰는 입구 조각입니다(§801). 콘솔 출력은 `_cnputc` → `_kmputc` → `_objc_msgSend` 로, M6(ObjC `km`) 없이는 부팅 시험에 이르지 못합니다(정적 부름; 모든 부팅 경로의 실행을 뜻하지는 않음).
- **libcc 구성원**(§801, `sparc-libs-compare.tsv` 의 `libcc_l1_a`·`_b`, `_libcc.out`): 앞 구간의 64 비트 도우미 가운데 `__ffsdi2` 만 실기 `libcc.a` SPARC 구성원과 L1 OBJECT_MATCH 이고, 나머지 열셋은 NOT_MATCH(또는 같은 이름 구성원 없음)입니다. 곧 `__ffsdi2` 는 x86 D051 처럼 링크가 대는 쪽 후보이고, 나머지는 커널 글이 필요합니다(m68k D145 와 같은 처지).
- **millicode**(M0, §790.1 표): `.div`·`.udiv`·`.mul`·`.rem`·`.stret*` 는 원본 `__text` 에 있고, 실기 `/lib/libcc.a` 의 SPARC 구성원은 `.udiv`·`.umul` 을 미정의로 참조할 뿐 정의하지 않습니다. 그래서 커널 글로 만들어야 할 대상입니다(출처는 판정하지 않음).
- **선례**: m68k M4 는 첫 절(§495) 뒤에 머리가 단순한 C(`checksum_16`·`dkbad`·`ufs_machdep`, §497)부터 했고, 어셈블리는 그 뒤(`libc.s`, §511)였습니다. 다만 m68k 는 NeXTMach 의 m68k 글이 있었습니다. m68k 64 비트 도우미는 참고 글 없이 원본 바이트만으로 썼습니다(D145).
- **07 의 후보 글**: 앞 구간 후보 키의 x86 `machdep/i386/libc/*.c` 와 m68k `machdep/m68k/*di3.c`·`libc.s` 는 07 에 있습니다(`_gap1.out`). 이들은 SPARC 꼴이 아닐 수 있으며, M5 처럼 후보로만 씁니다.

### 931.2 방법(조사만; 새 조사 스크립트 `scratch/p931/scope.py`, 프로젝트 도구는 고치지 않음)
1. **기록** `09_validation/reconstruction/m4-sparc-scope-931-20261121.json`(두 번 만들어 바이트째 같음):
   - 다섯 빈 구간의 M2 행마다: id·종류·경계(아래·위)·바이트(최소·최대)·키·함수 이름, 라이브러리 비교 갈래(EQUAL/DIFFERS/CALL_NAMES/IMAGE_ONLY), ObjC 모듈 행이면 그 경로.
   - **세는 단위**: M2 함수표(`sparc-functions.tsv`)의 입구 가운데 주소가 다섯 빈 구간(명시한 [시작, 끝) 다섯) 안에 있는 것. 구간 [입구, 끝) 은 표를 만든 도구가 끝을 '다음 입구' 로 정하므로(`m2_sparc_functions.py:228`) 빈틈없이 이어집니다. 그래서 바이트 셈은 범위 장부일 뿐 코드 덮음의 증거가 아닙니다. 구간은 빈 구간 끝에서 자르고, 같은 바이트를 두 번 세지 않습니다(입구 주소는 하나씩, 별칭은 이름으로만 둠).
   - **분류 규칙(실행 전 고정)**: 입구의 주인 행 키를 `|` 갈래마다 나눠, 갈래가 `objc:`·`driverkit/`·`objc-runtime/` 으로 시작하거나 `.m` 으로 끝나면 M6, 그 밖의 소스 경로면 M4 로 봅니다. 갈래가 한 갈래로 모이면 그 분류, 둘로 갈리면 '모호' 로 따로 셉니다(차례로 고르지 않음). 키가 `unmapped` 이거나 주인이 `window-after-*`(33 입구)이면 자리 기본값(구간 1·3 은 M4, 2·4·5 는 M6)을 주고 '자리 기본' 으로 표시합니다. 경계 없는 자료 주인 행 20 은 자리를 정하지 않고 텍스트 셈에서 뺍니다. 보류 둘과 그 꼬리, 받아들인 객체는 다섯 구간 밖이라 셈에 들지 않습니다.
   - 입구 종류(함수·자료 이름·트랩 표)와 `confirmed`/`unconfirmed` 를 따로 셉니다(`confirmed` 도 §804 의 고정 입구·흐름 모형 아래의 판정임).
   - 앞 구간의 잎 함수마다 직접 `call` 대상(원본 바이트)을 적어, 단위의 기대는 닫힘을 셉니다.
   - 출처 흔적: SCCS 14(주소·절·글·자료 지도 앞뒤 주인), ObjC 모듈 경로(절대 23·상대), 그 모듈 행의 텍스트 범위(§919 기록).
   - 07 후보: 행 키의 x86·m68k·덮어쓰기 파일이 07 에 있는지.
   - 입력 해시(원본, §919 기록, M2 TSV 넷, 스크립트).
2. **독립 검증** `scratch/p931/verify931.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음): 원본 Mach-O 를 스스로 읽어 절·문자열·SCCS·ObjC 경로를 다시 셈하고, TSV 를 스스로 읽어 분류·바이트·함수 수를 다시 셉니다. 기록과 맞대고, 빈 구간 다섯의 합 427,864 B 와 §919 기록을 맞댑니다.
3. **차례 제안**(기록에 적고, 사용자 결정으로 정함):
   - **M4-a(먼저, 권장)**: 앞 구간의 잎 코드 — libc 문자열 함수·64 비트 도우미·millicode. 작고 기대는 닫힘이 짧아(기록에 적음) L1 로 하나씩 맞출 수 있습니다. `System.sparc` 와 같은 13 은 어셈블리 글을 원본 바이트에서 작성(D024)하고, 다른 것은 x86 C·m68k C 를 후보로 탐침합니다.
   - **M4-b**: 트랩 표·시작·트랩/창 처리(`sparc-000`·`sparc-001`, 0xf0002000–0xf0005248, 12,872 B). 어셈블리를 원본 바이트에서 작성합니다.
   - **M4-c**: 가운데 구간의 기계 의존 C. x86/m68k 대응 키가 있는 것(`pmap`·`pcb`·`machdep`·`intr`·`machine_clock` 등)부터, 그다음 Sun 계보 파일(`trap.c`·`clock.c`·`mb_machdep.c`·`fillsysinfo.c`·`kern_softint.c`·`in_cksum.c`·`div.c`·`fbutil.c`·`scsi_*` 등).
   - M6 은 M4 뒤(§790.3 의 6, x86 ObjC 응용). 다만 콘솔(`km`, ObjC)은 부팅 시험 전에 있어야 하므로, M7·M8 앞의 이정표로 둡니다.
4. **사용자 결정 요청**(이 절 끝):
   - D237 — Sun 계보로 보이는 SPARC 기계 의존부의 글 근거(기본 방침; 단위마다 다르게 할 일이 생기면 그때 따로 결정):
     - (가) 원본 바이트에서 작성(D024; m68k D145 선례). 파일 이름은 원본 흔적(SCCS·ObjC 경로)을 따르고, 출처 칸에 '계보 단서: 원본 SCCS …(Sun), 참조 글 없음, 원본 바이트에서 작성' 을 적음 — 권장.
     - (나) 공개 사본(예: 4.4BSD-Lite `sys/sparc`, OpenSolaris)의 수집을 검토함(새 자료 수집과 라이선스 판단은 사용자, 채택은 원본 바이트로만).
     - (다) Sun 계보로 보이는 파일은 보류하고 나머지 M4 부터.
   - D238 — M4 의 첫 단위(구체 함수와 기대는 닫힘은 기록에서 셈):
     - (가) 64 비트 도우미 묶음(`__negdi2`·`__lshldi3`·`__lshrdi3`·`__ashldi3`·`__ashrdi3`·`__muldi3`·`__udivmoddi4`·`__divdi3`·`__moddi3`·`__umoddi3`·`__udivdi3`·`__cmpdi2`·`__ucmpdi2` 열셋; m68k D145 꼴, 07 의 m68k C 다섯이 후보; `__ffsdi2` 는 libcc 구성원 후보라 뺌) — 권장.
     - (나) x86 libc C 후보가 있는 문자열 함수(`_index`·`_strcat`·`_strrchr`·`_strchr`·`_memchr`·`_strncat`).
     - (다) `System.sparc` 와 같은 어셈블리 13(millicode 조각 포함).
     - (라) 트랩 표·시작(`sparc-000`·`sparc-001`).

### 931.3 하지 않는 것
- 07·덮어쓰기·도구 변경, 컴파일·실기, 새 자료 수집, 커밋. 파일→텍스트 범위 판정(자료 지도 주인은 근거로만 적음). 라이선스 판단(사용자).

### 931.4 교차검토(codex, 코딩 전, 2026-11-21; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 5 건을 하나씩 열거나 다시 셈해 판정했습니다(`scratch/p931/_codex_chk.py`·`.out`, `_libcc.out`). 내 초안의 오류부터 적습니다.

내 오류:
1. 라이브러리 비교표를 400 항목으로 적었습니다. 자료 행은 399 입니다.
2. 앞 구간 '함수 입구 83' 은 함수 76·자료 이름 6·트랩 표 1 입니다.
3. SCCS 14 를 모두 `__data` 에 있는 듯 적었습니다. 둘(libDriver·objc 빌드 표지)은 `__TEXT,__const` 입니다.
4. 예비 분류(`_prelim.py`)는 행 경계로 골라, 주인이 `window-after-*` 인 입구 33 을 빠뜨렸고, 경계가 구간에 걸친 `sparc-029`(첫 함수는 구간 끝 0xf000885c)의 세 함수를 넣었습니다. 기록은 입구 주소로 고르도록 931.2 를 고쳤습니다.
5. 첫 단위 후보 (가)에 `__ffsdi2` 를 넣었습니다. libcc 구성원과 OBJECT_MATCH 이므로 링크 쪽 후보로 뺐습니다(codex 가 아니라 이 판정 중 내 확인에서 나옴).

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 수치 대부분 재현; 비교표 399 행, 입구 83 = 함수 76·자료 6·트랩 표 1, SCCS 둘은 `__const` | `_codex_chk.out`(399; `cls` 셈 76/6/1), `_sccs.out` 열람(`__DATA,__data` 12·`__TEXT,__const` 2) | ✅ 채택(내 오류 1–3) |
| 2 | 행 경계가 아니라 입구 주소로 고르고, `window-after-*` 33 을 다루고, `|` 갈래를 나누고, 경계 없는 자료 행 20 은 뺄 것 | `_codex_chk.out`: 빈 구간 안 입구 2,612 가운데 `window-after` 주인 33; `_gap1.out` 의 `sparc-029` 경계와 `sparc-functions.tsv` 의 `_rpause` 입구 0xf000885c; `_prelim.out` 의 빈 경계 칸 20 | ✅ 채택(내 오류 4): 931.2 의 세는 단위·분류 규칙을 다시 씀 |
| 3 | 함수 구간 끝 = 다음 입구라 빈틈 0 은 만듦새의 결과; 범위 장부일 뿐 | `m2_sparc_functions.py:228` 열람(`ends = {e: (E[k + 1] …)}`), `_codex_chk.out`: 5,077 입구 모두 끝 = 다음 입구, 빈 끝 0 | ✅ 채택: 931.2 에 적음 |
| 4 | 차례 비교에 기대는 관계가 빠짐(`__ffsdi2`→`_ffs`, `.udiv`·`.urem` 조각, 콘솔 → ObjC), m68k 는 단순 C 부터, M0 millicode 사실을 옮길 것 | `_codex_chk.out`(`__ffsdi2` → `_ffs` ×2, `_cnputc` → `_kmputc` → `_objc_msgSend`); §495–§511 색인(계획 641–657 행), §790.1 millicode 행(계획 1105 행 근처) 열람 | ✅ 채택: 931.1 에 기대는 관계·millicode·선례, 931.2 에 콘솔 이정표 |
| 5 | D237 은 방침과 차례가 섞임; D238 은 구체 단위로; SCCS 는 단서일 뿐; D013 은 Sun 글에 미치지 않음; D145 선례 | `DECISIONS.md:28`(D024)·`:149`(D145) 열람 | ✅ 채택: D237 을 기본 방침으로, D238 을 구체 함수 묶음으로 다시 씀; 사실 문장 둘을 931.1 에 넣음 |

### 931.5 결과(2026-11-21; 조사만, 07·도구 불변, 실기 없음)
내 오류(먼저): 계획 단계의 오류 다섯(비교표 행 수, 입구 종류, SCCS 절, 예비 분류의 고르기, `__ffsdi2` 를 첫 단위 후보에 넣음)은 931.4 에 적고 코딩 전에 고쳤습니다. 코딩·실행 중 오류는 하나였습니다. 독립 검증기 초안의 자체 시험 식에 늘 참인 군더더기 식 둘을 넣었고, 실행 전에 지워 실제 비교만 남겼습니다.
- **기록** `09_validation/reconstruction/m4-sparc-scope-931-20261121.json`(SHA `2f64660b…`, 조사 스크립트 `scratch/p931/scope.py`, 두 번 돌려 바이트째 같음):
  - 원본 `__text` 993,944 B = 받아들임 557,064 + 보류 9,016 + 빈 구간 다섯 427,864 B.
  - 빈 구간 안의 입구 2,612(구간을 빈틈없이 덮음; 표의 끝이 '다음 입구' 라 만듦새의 결과): **M4 198,596 B(입구 1,049)**, **M6 219,116 B(입구 1,526)**, **모호 10,152 B(입구 37)**. 자리 기본값을 받은 입구 847(그 가운데 주인이 `window-after-*` 인 것 33).
  - 구간별: 앞 구간 26,716 B 는 모두 M4, 가운데 구간 203,944 B 는 M4 171,880·M6 27,476·모호 4,588, 나머지 셋은 M6(둘째 구간에 모호 5,564).
  - 모호 행 여섯(`sparc-246`·`247`·`333`·`363`·`365`·`374`)은 x86 키가 ObjC(`.m`), m68k 키가 C 인 것들입니다(`SCSIDiskKern|sd`·`SCSIGenericKern|sg`·`swapgeneric`·`km`·`kmDevice|km`). 원본 ObjC 모듈 표에 `machdep/sparc/swapgeneric.m`·`bsd/dev/sparc/km.m`·`kmDevice.m` 이 있으므로 SPARC 에서는 ObjC(M6)로 보입니다. 다만 규칙을 실행 전에 고정했으므로 기록에는 '모호' 로 두고, 그 단위의 절에서 정합니다.
  - 출처 흔적: SCCS 14(Sun 10), ObjC 모듈 이름(절대 23·상대 50), 앞 구간 함수마다의 직접 부름, 07 후보 파일, 라이브러리 비교(399 행, EQUAL 40·7,652 B, 앞 구간 13; libcc 구성원 OBJECT_MATCH 는 `__ffsdi2` 하나).
- **독립 검증** `scratch/p931/verify931.py`(출력 `verify931.out`): **ALL OK 9/9**. 원본 Mach-O·TSV 를 스스로 읽고 분류 규칙을 따로 짜서 바이트·입구·모호 행을 다시 셈했고, SCCS·ObjC 이름·부름(`__ffsdi2`→`_ffs`, `_cnputc`→`_kmputc`→`_objc_msgSend`)·라이브러리 셈을 다시 보았습니다. 자체 시험(자리 기본값을 뒤집으면 셈이 달라짐), 07·§930 도구·덮어쓰기 불변, 계획 접두도 확인했습니다. 07·도구를 바꾸지 않았으므로 앞 검증기 사슬은 돌리지 않았습니다(§919 조사 절의 선례).
- **사용자 결정 D237**(2026-11-21): "원본 바이트에서 작성 (Recommended)" — Sun 계보로 보이는 SPARC 기계 의존부는 원본 바이트에서 작성합니다(D024; D145 선례). 파일 이름은 원본 흔적(SCCS·ObjC 경로)을 따르고, 출처 칸에 '계보 단서: 원본 SCCS …(Sun), 참조 글 없음, 원본 바이트에서 작성' 을 적습니다. 라이선스 판단은 사용자 몫입니다. 단위마다 다른 근거가 필요하면 그때 따로 결정합니다.
- **사용자 결정 D238**(2026-11-21): "libc 문자열 함수 6" — M4 의 첫 단위는 `_index`·`_strcat`·`_strrchr`·`_strchr`·`_memchr`·`_strncat`(앞 구간 0xf0005248–0xf0005f48 안의 여섯 행, x86 07 `machdep/i386/libc/*.c` 가 후보; `System.sparc` 와는 바이트가 다름).
- **한계**: 범위 장부일 뿐 경계·바이트 같음의 판정이 아닙니다. 분류는 M2 키나 자리에서 온 것이고, SCCS 는 귀속의 단서입니다. 공개 사본의 유무·라이선스는 확인하지 않았습니다.
- **다음**: §932 에서 D238 의 여섯을 탐침합니다. x86 07 C 를 SPARC 로 그대로 컴파일해 L1 판정을 먼저 보고(M5 꼴), 맞지 않는 것은 원본 바이트에서 차이를 진단합니다.

## 932. M4-SPARC-2 — D238 첫 단위 libc 문자열 함수 여섯의 탐침: x86 07 C 를 SPARC 로 두 깃발 묶음에서 컴파일(코딩 전 계획, 2026-11-21; 07 변경 없음, 스테이지 그대로, 실기는 컴파일만)

### 932.1 사실(python; `scratch/p932/_facts.out`, `_facts2.out`)
- **원본 여섯**(원본 기호표, 다음 기호까지; 모두 `save %sp,-0x68,%sp`(`0x9de3bf98`)로 시작하는 프레임 있는 잎 함수, `call`·`sethi` 없음):
  - `_index` 0xf0005248 48 B → `_strcat` 0xf0005278 80 B → `_strrchr` 0xf00052c8 52 B → `_strchr` 0xf00052fc 48 B(다음 `__negdi2`).
  - `_memchr` 0xf0005ea4 68 B → `_strncat` 0xf0005ee8 96 B(다음 `_abs`).
  - 원본에는 STABS 가 없습니다(디버그 기호 0). 그래서 소스 경로는 바이트로 알 수 없습니다.
- **`strncat` 의 자료**: 원본 `__data` 0xf010a7a0 에 Sun SCCS 문자열 `@(#)strncat.c 1.5 88/02/08 SMI`(30 자, NUL 은 0xf010a7be)가 있고, 그 뒤는 0xf010a7d2 까지 0, 0xf010a7d3 은 `0x04` 입니다(`init_main` 자료 지도 첫 표지 0xf010a7d0). 문자열의 이름은 출처 단서일 뿐 원본 객체의 자료 경계를 정하지 않습니다. x86 `strncat.c` 에는 이 문자열이 없습니다. 그래서 텍스트가 맞더라도 원본 `strncat` 객체의 `__data` 는 이 탐침으로 덮이지 않습니다(바이트 근거만 적고, 객체 범위는 정하지 않음).
- **07 후보**: `07_kernel/src/machdep/i386/libc/{index,strcat,strrchr,strchr,memchr,strncat}.c`(46·50·49·46·54·55 줄; 모두 Darwin 0.1 원문 그대로, APSL, PROVENANCE 71–82 행 근처, NeXT 1991–92 Bruce Martin, "tuned for the i486"). 예측(판정 기준 아님): `index.c`·`strchr.c`·`strrchr.c` 는 `int ch` 를 그대로 맞대는데, 원본 셋은 `%i1` 을 `sll 24`·`sra 24` 로 char 로 자릅니다(`_codex_chk.out`; `_index`·`_strchr` 는 첫·둘째 낱말, `_strrchr` 는 둘째·셋째). 그래서 셋은 맞지 않을 것으로 봅니다. 원본 `_index` 와 `_strchr` 은 48 B 가 바이트째 같습니다. `memchr.c` 는 i386 인라인 어셈블리(`repne; scasb`, 45 행)라 SPARC 컴파일이 실패할 것으로 봅니다. `strcat`·`strncat` 은 명령 열이 C 와 어긋나지 않아 맞을 수 있습니다. 여섯 모두 반환 지연 칸에서 끝나 다음 기호까지 채움이 없습니다.
- **스테이지**: `m3p930-stage`(매니페스트 `d8dbc661…`)에 여섯 파일이 07 그대로 있습니다. `m3p930-cc.cmd` 에는 이 줄이 없습니다(221 대상 고르기 밖).
- **깃발**: G1X(`m3p809-g1x.cmd`)의 x86 줄은 커널 C 와 머리·정의가 같고 최적화 묶음만 `-g -O4 -fno-omit-frame-pointer -funroll-all-loops` 입니다(`memchr` 만 `-funroll-all-loops` 없음). `m3_sparc_wide.sparc_line` 은 커널 묶음(`-g -O3 -fno-omit-frame-pointer`)이 있는 줄만 받으므로 이 줄에는 쓸 수 없습니다(단정 실패 확인). SPARC 커널 C 의 깃발은 D183 `-g -O2 -fno-omit-frame-pointer` 이고, 그 범위는 C 파일이지만 libc 는 측정한 적이 없습니다.

### 932.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_libc.py`; 앞 도구는 고치지 않음)
1. **명령**(run 둘, 스테이지 `m3p930-stage` 그대로):
   - `k`(커널 깃발): x86 G1X 줄에서 `-arch i386` → `-arch sparc`, 최적화 묶음 → `-g -O2 -fno-omit-frame-pointer`.
   - `x`(x86 libc 깃발): `-arch` 만 바꾸고 최적화 묶음은 x86 그대로.
   - 각 run 은 여섯 파일의 `-M` 줄(`m3_sparc_wide.dep_line`)과 컴파일 줄, 모두 RUN 12·EXPECT 6. 출력 이름 `P932k__L2_019__index.o` 꼴(x86 열쇠). 도구는 x86 줄과 토큰이 arch·최적화 묶음·출력 이름 말고 같음을 단정합니다.
2. **실기** `scratch/p932/run932.sh`(§929 꼴): gnfsd·LOCK 확인, 지문 앞 = `08_build/artifacts/m3p930/tools-post.txt`(`999e6571…`), run `k` → `x`, 지문 뒤 = 앞.
   - `kr_run` collect 는 한 명령이라도 실패하면 run 전체를 게시하지 않습니다(`kr_run.py:328–349`). `memchr` 실패가 예측되므로, 도구는 게시되지 않은 run 도 다룹니다: 스테이지 파일 전체를 실기 `output.manifest` 와 맞대고(§926 `manifest_ok`), 객체는 `stage/` 에서 읽고, 실패는 컴파일 줄(홀수 색인)의 종료 값과 그 출력의 빠진 EXPECT 만 허용합니다(`-M` 줄 실패는 거부). collect 출력은 `scratch/p932/collect-{k,x}.out` 에 둡니다.
3. **판정**(`compare`, 객체마다; 실행 전 고정):
   - 절: 정확히 `__TEXT,__text` 하나, 크기 = 원본 크기.
   - 기호: 외부 텍스트 = 그 이름 하나가 0 에; 미정의·COMMON·자료·지역 텍스트 없음(점 이름도 허용하지 않음; 원본에 `call` 이 없음).
   - 지지: L1 배치는 이름으로 정해지지만(`l1_compare.py:467–479`, 바이트 찾기 아님) 도구가 원본 주소를 따로 고정해 넘기고, 돌려받은 배치와 함수 `image_range` 가 그 주소·크기와 같음을 단정합니다. 사유 없는 `OBJECT_MATCH`, 함수 하나 `MATCH`(바이트·참조 차이 0, 미검증 0).
   - 관문은 빠짐없이: `MH_OBJECT`, 절은 `__TEXT,__text` 하나뿐(빈 절·`__cstring` 도 거부; L1 은 리터럴 절 내용을 묻지 않음, `l1_sparc.py:232`), 비 STABS 기호는 그 이름 하나뿐(ABS·간접·중복·지역 거부).
   - 크기만 다름은 '지지 안 됨', 절·기호 관문 실패는 '무효', 컴파일 실패는 따로 셉니다(§929 의 고친 꼴). 지지되지 않으면 `func_report` 를 적습니다.
   - `strncat` 은 텍스트가 지지되어도 '텍스트 지지, `__data` SCCS 미포함' 으로 적습니다.
   - 진단: 두 깃발 묶음의 객체가 파일째 같은지, stderr·`-M` 출력.
   - 07·스테이지·이미지·지문·참조 객체(x86 G1 객체 여섯) SHA, run 무결성(§929 의 검사).
4. **기록** `09_validation/reconstruction/m4-sparc-libc-932-20261121.json`(두 번 같음). 지지·받아들임은 따로입니다. 받아들임(어디에 둘지, SCCS 자료)은 다음 절과 사용자 결정입니다.
5. **합성 시험** `test_m4_sparc_libc.py`: 줄 만들기(토큰 차이·`memchr` 의 묶음), 절·기호 관문(빈 절·`__cstring`·지역·ABS·중복), 판정 갈래(크기만 다름·무효·컴파일 실패·지지), 섞인 성공(일부 컴파일 실패)의 collect 꼴과 `-M` 실패 거부, 배치·이름·범위 틀림, 낱말 하나 바뀜, `strncat` 표시.
6. **독립 검증** `scratch/p932/verify932.py`(프로젝트 도구를 들이지 않음): 07·스테이지·명령 줄(스스로 만듦)·run 무결성·지문, 객체 절·기호, 지지된 객체는 낱말 하나하나 원본과 맞댐(재배치가 있으면 모두 풀어 맞댐), 자체 시험, 기록·도구 불변(§928–§930 기록 도구)·계획 접두. 앞 검증기: 돌리기 전에 `verify931.out`, `verify930.out` 과 `scratch/p930/sweep-after/` 102 개를 얼립니다(`verify930` 이 sweep 사본을 다시 씀, `verify930.py:459` 근처). 그 뒤 `verify931`(빠름)과 `verify930`(사슬 전체)을 돌려, 검사 이름·상태·끝 줄·종료 값이 얼린 것과 같아야 합니다(지금 FAIL 은 FAIL 로). 이 절은 07·앞 도구를 바꾸지 않고, 새 이름(`m4p932-*`, `m4-sparc-libc-932-20261121.json`)은 앞 검증기의 훑기(`m3p…-cc`, `*-adopt-2026111[45].json`)에 걸리지 않으므로 뒤집힘 0 을 예측합니다.

### 932.3 하지 않는 것
- 07·덮어쓰기·`stage_sparc.py`·앞 도구 변경, 받아들임, 소스 작성(차이 진단은 다음 절), 커밋.

### 932.4 교차검토(codex, 코딩 전, 2026-11-21; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 5 건을 하나씩 열거나 다시 셈해 판정했습니다(python 셈 출력 `scratch/p932/_codex_chk.out`; 인용 줄은 열어 봄). 내 초안의 오류부터 적습니다.

내 오류:
1. SCCS 문자열 뒤의 0 이 "0xf010a7d3 까지" 라고 적었습니다. 0xf010a7d3 은 `0x04` 이고, 0 은 0xf010a7d2 까지입니다.
2. char 자르기를 `index` 하나로만 적었습니다. `strchr`·`strrchr` 도 같습니다.
3. 컴파일 실패를 §929 처럼 "그 명령의 종료 값과 빠진 EXPECT 뿐" 으로 적었습니다. 한 run 에 여섯 객체가 있으면 하나만 실패해도 run 전체가 게시되지 않으므로, 게시되지 않은 run 의 섞인 성공을 다룰 꼴이 필요했습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 사실은 대체로 맞음; 0xf010a7d3 = `0x04`; `index`·`strchr`·`strrchr` 셋 모두 char 로 자름; `memchr.c` 는 i386 인라인 asm; `strcat`·`strncat` 은 맞을 수 있음 | `_codex_chk.out`(0xf010a7be·0xf010a7d2 = 0, 0xf010a7d3 = 4; 세 함수의 `0xb32e6018`·`0xb33e6018`; `_index` = `_strchr` 바이트), `memchr.c:45` 열람(`asm("	repne; scasb`), `F00052C8.asm` 열람 | ✅ 채택(내 오류 1·2): 예측으로 적음 |
| 2 | 줄 바꿈은 맞음; 배치는 이름 차이로 정해지므로 바이트 찾기 문제 아님; 주소를 따로 고정해 넘기고 돌려받은 배치·범위를 단정할 것 | `l1_compare.py:467–479` 열람(`img.symbol(y['name'])` − 객체 기호 값); `_facts2.out` 의 G1X 줄 토큰 차이(소스·출력, `memchr` 의 `-funroll-all-loops`) | ✅ 채택 |
| 3 | 절·기호 관문을 빠짐없이(빈 절·`__cstring`·ABS·간접·중복·지역 거부, `MH_OBJECT`); 다음 기호까지 거리에 채움이 들 수 있으나 여섯은 채움 없음 | `l1_sparc.py:228–236` 열람(리터럴 절은 내용 확인 없이 받음), `m5_sparc_probe.py:289` 의 `extent`, `F00052C8.asm`·`F00052FC.asm` 끝(`ret`/`restore`) 열람 | ✅ 채택 |
| 4 | 앞 검증기 방침은 맞음; 돌리기 전에 얼릴 것(`verify930` 이 sweep 을 다시 씀); 새 이름은 훑기에 안 걸림 | `verify930.py:455–460` 열람(`scratch/p930/sweep-after` 에 다시 씀), `verify925.py:187` 의 `m3p(\d+)-cc$` | ✅ 채택: 얼림을 932.2 의 6 에 적음 |
| 5 | §929 와 달리 한 run 에 여러 객체라, 한 컴파일 실패로 run 전체가 게시되지 않음; 섞인 성공·`-M` 실패 거부·배치/바이트 틀림 시험을 둘 것 | `kr_run.py:328–349` 열람(`need(rc == '0', …)` 뒤 실패면 게시 안 함) | ✅ 채택(내 오류 3): 932.2 의 2·5 를 고침 |

### 932.5 결과(2026-11-21; 07 변경 없음, 스테이지 그대로, 실기는 컴파일만)
내 오류(먼저): 계획 단계의 오류 셋(0 바이트 끝 주소, char 자르기를 `index` 하나로만 적음, 한 run 의 섞인 성공을 다룰 꼴이 없었음)은 932.4 에 적고 코딩 전에 고쳤습니다. 코딩·실행 중 오류는 둘이고, 모두 기록 전에 고쳤습니다.
1. 합성 시험 한 줄이 파이썬 오류였습니다(`dict(**{정수: …})` 는 문자열 열쇠만 받음). 시험의 사전을 바로 썼습니다.
2. 독립 검증기의 도구 검사가 §928 기록의 도구 SHA 와 맞대어 시운전에서 FAIL 이었습니다. 그 기록의 `stage_sparc.py` 는 §930 에서 바뀐 것이 맞으므로 검증기의 오류이고, 가장 새 기록(§929·§930)의 도구로 묻도록 고쳤습니다(시운전 10/10).
- **도구**: `10_tools/reconstruction/m4_sparc_libc.py`(`cmd`·`collect-ok`·`compare`)와 `test_m4_sparc_libc.py`(5 시험 통과, `scratch/p932/test_libc.out`). 앞 도구는 고치지 않았으므로 회귀는 돌리지 않았습니다.
- **실기**(`scratch/p932/run932.sh`, 출력 `run932.out`): run `m4p932-sparc-k`·`-x` 각 12 명령. 두 run 모두 09 번(`memchr` 컴파일)만 1 이고 나머지는 0 이라 게시되지 않았습니다. collect 출력은 그 실패 하나뿐이고(`collect-{k,x}.out`), 스테이지 파일은 실기 `output.manifest` 와 같습니다. `memchr.c` 의 stderr 는 i386 레지스터(`eax`·`edi`·`ecx`)를 모른다는 것입니다. 지문은 앞 = 뒤 = §930 뒤(`999e6571…`)입니다.
- **판정**(기록 `09_validation/reconstruction/m4-sparc-libc-932-20261121.json`, SHA `8f7085ac…`, 두 번 돌려 바이트째 같음):
  - **커널 깃발 `k`(D183 `-g -O2 -fno-omit-frame-pointer`)**: `strcat` **지지**(사유 없는 OBJECT_MATCH, 80 B), `strncat` **텍스트 지지**(96 B; 원본 `__data` 의 Sun SCCS 문자열은 이 객체에 없음), `index`·`strchr`·`strrchr` 지지 안 됨(40·40·44 B, 원본 48·48·52 B), `memchr` 컴파일 실패.
  - **x86 libc 깃발 `x`(`-O4 -funroll-all-loops`)**: 지지 없음(`strcat` 320 B·`strncat` 312 B 등 펼친 꼴). 곧 SPARC 의 이 libc 객체들은 커널 C 깃발로 컴파일된 것으로 보입니다.
  - 진단(`scratch/p932/_diag.py`·`.out`, 판정과 따로): `index`·`strchr`·`strrchr` 의 `k` 객체는 원본에서 `sll %i1,24,%i1`·`sra %i1,24,%i1` 두 낱말을 빼면 낱말째 같습니다. 곧 차이는 `ch` 를 char 로 자르는 것 하나뿐입니다.
- **독립 검증** `scratch/p932/verify932.py`(출력 `verify932.out`): **ALL OK 11/11**(출력 SHA `85e0f22b…`, 앞 검증기 사슬 포함, 약 3 시간 반):
  - 스테이지·07, 명령 줄(G1X 줄에서 스스로), run 둘의 무결성(게시 안 됨·09 만 실패·스테이지 = 매니페스트·collect 꼴·stderr), 지문.
  - 원본 여섯의 자리·크기, 객체를 스스로 읽어 낱말째 맞댐(재배치 없음): `k` 의 `strcat`·`strncat` 은 원본과 같고, `index`·`strchr`·`strrchr` 는 두 자르기 낱말만 빠졌으며, `x` 객체는 하나도 원본과 같지 않습니다. 자체 시험(비트 하나 뒤집기).
  - 기록·도구 불변(§929·§930 기록)·시험 출력·계획 접두.
  - 앞 검증기: 돌리기 전에 얼린 사본 104 개(`verify931.out`·`verify930.out`·sweep 102, 매니페스트 `ac9198cb…`)가 맞았고, `verify931`(ALL OK 9/9)과 `verify930`(ALL OK 18/18, 그 안에서 사슬 전체)이 종료 값 0, 얼린 것과 같은 검사 상태·이름(첫 토큰)·끝 줄이었습니다. `verify930` 이 다시 쓴 sweep 출력 102 개도 FAIL 인 검사까지 같습니다(예측한 뒤집힘 0). 실행 뒤 사본은 `scratch/p932/sweep-after/`(104 개)에 있습니다.
- **한계**: SPARC 컴파일만 했습니다(링크·부팅 없음). 후보는 x86 07 의 Darwin 글이며, SPARC 원본의 소스 경로·파일 이름은 바이트로 알 수 없습니다(STABS 없음). 받아들이지 않았습니다.
- **다음**(제안, 사용자 결정): §933 에서 남은 넷을 탐침합니다. `index`·`strchr`·`strrchr` 는 `ch` 를 char 로 받는 꼴(예: 매개변수를 `char` 로, 또는 비교 앞 변환)을 후보로 하고(D024), `memchr` 은 원본 바이트에서 C 를 작성합니다. 그 뒤 받아들임에서 SPARC 쪽 파일 자리(경로는 바이트가 정하지 못함)와 `strncat` 의 SCCS 자료를 정합니다.

## 933. M4-SPARC-3 — libc 남은 넷(`index`·`strchr`·`strrchr`·`memchr`)의 SPARC 꼴 탐침: char 자르기 두 꼴과 원본 바이트에서 쓴 `memchr`(코딩 전 계획, 2026-11-21; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만)

### 933.1 사실(python·열람; §932 기록 `m4-sparc-libc-932-20261121.json`, `scratch/p932/_diag.out`, `scratch/p933/_cand.out`)
- **§932 결과**(커널 깃발 D183): `strcat` 지지, `strncat` 텍스트 지지(SCCS `__data` 미포함), `index`·`strchr`·`strrchr` 는 원본에서 `sll %i1,24,%i1`·`sra %i1,24,%i1` 두 낱말을 빼면 객체와 낱말째 같음(`_diag.out`), `memchr` 은 i386 인라인 asm 이라 컴파일 실패. x86 libc 깃발로는 지지 없음.
- **원본 `_memchr`**(0xf0005ea4, 68 B, `F0005EA4.asm`): `save` 뒤 `inccc -1,%i2` 와 `bneg`(지움 비트 0; 0 이면 끝), 그 지연 칸의 `sll %i1,24,%g2` 와 이어지는 `sra %g2,24,%g3`(char 로 자름), 고리는 `ldsb [%i0]` 를 맞대고 같으면 `inc %i0`(지연 칸) 뒤 `inc -1,%i0` 로 되돌려 반환, 다르면 `inccc -1,%i2`·`bpos,a`(지움 비트 1: 분기할 때만 지연 칸의 `ldsb` 실행)로 되돌아감, 끝은 `mov 0,%i0`. 곧 `int i = n; while (--i >= 0) if (*p++ == c) return p - 1;` 꼴(부호 있는 char)로 읽힙니다. x86 `memchr.c` 의 몸(asm)은 쓸 수 없으므로 몸을 원본 바이트에서 작성합니다(D024, D237).
- **원본 `_index`·`_strchr`**(각 48 B)은 바이트째 같고, `_strrchr`(52 B)는 `mov 0,%g3` 다음에 같은 자르기 두 낱말이 있습니다.
- **후보 글**(scratch 에서만 만든 초안: v1·v2 는 `scratch/p933/_cand.py`, v3 는 교차검토 뒤 같은 디렉터리에 따로 만듦; 탐침에 쓰는 글은 새 도구가 07 에서 다시 만듦; 07 고지 머리 그대로, 표지 `plan 933 (SPARC)`):
  - `v1`(char 매개변수): `index`·`strchr`·`strrchr` 의 `int ch` 를 `char ch` 로(+1/−1 줄); `memchr` 은 `char c` 매개변수와 위 몸(+7/−14).
  - `v2`(int 매개변수 + 지역 char): `char c = ch;` 를 더하고 비교를 `c` 로(+2–3/−1); `memchr` 은 `int sm` 그대로에 `char c = sm;`(+8/−14).
  - `v3`(int 매개변수 + 대입 자르기): `ch = (char) ch;`(`memchr` 은 `sm = (char) sm;`)을 첫 문장으로 더하고 비교는 그대로.
  - 꼴들이 같은 명령을 내면 바이트가 가르지 못하는 것이고, 반영 꼴은 사용자가 정합니다(같으면 `int` 꼴 서명을 지키는 v2·v3 가 libc 서명과 맞음). `-g` 의 디버그 자료 때문에 객체 파일이 달라도 `__text` 는 같을 수 있으므로, 꼴 비교는 `__text` 낱말로 따로 합니다.
  - `memchr` 의 몸은 `n` 을 부호 있는 `int` 로 줄여 세므로, 모든 `n` 에 대한 이식 가능한 같음을 주장하지 않습니다(바이트 맞춤만 주장).
- **경로**: 원본에 STABS 가 없어 SPARC 의 소스 경로는 알 수 없습니다. 이 탐침은 07 의 i386 경로 파일을 탐침 스테이지에서만 바꿉니다. 받아들일 때의 자리(같은 경로의 SPARC 덮어쓰기 또는 다른 경로)는 다음 절의 사용자 결정입니다. 07 본 파일은 x86 바이트 같음을 위해 바꾸지 않습니다.

### 933.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_libc2.py`; §932 도구의 순수 부분 `sparc_libc_line`·`gates`·`judge`·`collect_ok` 를 들여 쓰되 고치지 않음)
1. **탐침 스테이지** `08_build/runs/tools/m4p933-v1-stage`·`-v2-stage`·`-v3-stage`(셋은 따로 복사, 쓰기 파일 공유 없음, 있으면 덮어쓰지 않음): `m3p930-stage`(매니페스트 `d8dbc661…`)를 매니페스트와 맞댄 뒤 복사하고 네 파일만 바꿉니다. 도구가 단정합니다: 07 SHA·줄 수·앵커(서명 줄·비교 줄·`memchr` 의 서명 줄부터 끝까지), 바뀐 파일이 그 넷뿐, 표지 줄 수, 매니페스트.
2. **명령** `m4p933-sparc-v1`·`-v2`·`-v3`(run 셋, 각 run 의 준비 원본은 그 꼴의 스테이지): 네 파일 차례로 `-M` 줄과 컴파일 줄(커널 깃발 `k`; §932 `sparc_libc_line(x86 줄, 'k', 출력)`), RUN 8·EXPECT 4, 출력 `P933v1__L2_019__index.o` 꼴. 도구가 §932 `k` 줄과 출력 이름 말고 같음을 단정합니다.
3. **실기** `scratch/p933/run933.sh`(§932 꼴): gnfsd·LOCK, 지문 앞 = `08_build/artifacts/m4p932/tools-post.txt`(`999e6571…`), run `v1` → `v2` → `v3`, 지문 뒤 = 앞. 컴파일 실패가 섞이면 §932 의 `collect_ok` 꼴만 허용합니다.
4. **판정**(객체마다, §932 의 `gates`·`judge` 그대로; 배치는 원본 주소로 고정해 넘기고 돌려받은 배치·범위를 단정): 절은 `__TEXT,__text` 하나·원본 크기, 기호는 그 이름 하나, 사유 없는 `OBJECT_MATCH`, 함수 `MATCH`. §932 의 run·매니페스트·`-M` 검사를 모두 물려받습니다. 진단: 꼴 사이의 `__text` 낱말 같음(파일째 같음은 따로), stderr·`-M` 출력.
5. **기록** `09_validation/reconstruction/m4-sparc-libc-933-20261121.json`(두 번 같음; 후보 글·스테이지 매니페스트·들인 도구의 해시 포함). 받아들이지 않습니다.
6. **합성 시험** `test_m4_sparc_libc2.py`: 후보 글(시험 안에서 따로 만든 글과 같음; 앵커 틀림·07 SHA 틀림 거부), 스테이지 바뀐 파일 넷, 명령(§932 줄과 출력 이름만 다름).
7. **독립 검증** `scratch/p933/verify933.py`(프로젝트 도구를 들이지 않음): 스테이지 둘(글을 스스로 만듦, 바뀐 파일 넷), 명령 줄(스스로), run 무결성·지문, 객체를 낱말째 원본과 맞댐(재배치가 있으면 모두 풀어), 자체 시험, 기록·도구 불변(§930·§932 기록)·계획 접두. 앞 검증기: `verify932` 가 끝난 뒤(그 출력·종료 값 확인) 그 출력과 sweep 사본을 얼리고(`verify932` 가 sweep 을 다시 씀, `verify932.py:230` 근처), `verify932`(그 안에서 `verify931`·`verify930` 사슬)를 다시 돌려 검사 줄 전체·끝 줄·종료 값이 얼린 것과 같아야 합니다(§932 까지는 상태와 이름 첫 토큰만 맞댔음). 07·앞 도구 불변이라 뒤집힘 0 을 예측합니다.

### 933.3 하지 않는 것
- 07 본 트리·덮어쓰기·앞 도구 변경, 받아들임과 파일 자리 결정, `strncat` 의 SCCS 자료, 커밋.

### 933.4 교차검토(codex, 코딩 전, 2026-11-21; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 4 건을 하나씩 열거나 다시 셈해 판정했습니다(인용 줄은 열어 봄; 분기 낱말의 비트는 python 으로 셈). 내 초안의 오류부터 적습니다.

내 오류:
1. 원본 `_memchr` 의 `bneg` 지연 칸에 `sll`·`sra` 둘이 있다고 적었습니다. 지연 칸은 `sll` 하나이고 `sra` 는 그다음 명령입니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 두 꼴 모두 그럴듯하나 컴파일만이 정함; 지연 칸은 `sll` 하나, `bpos,a` 는 분기할 때만 `ldsb`; `ch = (char)ch` 꼴도 볼 만함; 부호 있는 셈 고리가 맞을 듯 | `F0005EA4.asm:2–5·12–14` 열람; python: `0x0c80000c` 지움 0·조건 6(`neg`), `0x3cbffffa` 지움 1·조건 14(`pos`) | ✅ 채택(내 오류 1): 사실 문구를 고치고 v3 를 더함 |
| 2 | 후보 글은 구조상 바름, 고지 보존; `memchr.c` 는 `return res; }` 로 끝나 잃는 줄 없음; v2 는 `int` 서명을 지킴 | `memchr.c` 끝 세 줄 열람; `_cand.out`(+/− 줄 수) | ✅ 사실 확인: 꼴이 같으면 `int` 서명 꼴이 libc 서명과 맞는다는 점을 적음 |
| 3 | 스테이지는 따로 복사·덮어쓰기 거부·꼴마다 준비 원본; §932 검사 물려받기; 후보·스테이지·도구 해시 기록; `__text` 를 객체 해시와 따로 비교; `verify932` 가 끝난 뒤 얼리고 검사 이름 전체를 맞댈 것 | `verify932.out` 이 아직 0 B(17:17 시작, 실행 중), `verify932.py:228`(상태와 이름 첫 토큰만), `:230–232`(sweep 다시 씀) 열람 | ✅ 채택: 933.2 의 1·2·4·5·7 을 고침 |
| 4 | 받아들임의 자리를 다음 절로 미룬 것은 맞음; 그때 자리·스테이지 대응·출처·회귀를 정할 것 | 933.1 의 경로 항목, §932 결과(STABS 없음) | ✅ 사실 확인(행동 변화 없음) |

### 933.5 결과(2026-11-21; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만)
내 오류(먼저): 계획 단계의 오류(지연 칸 서술)는 933.4 에 적고 코딩 전에 고쳤습니다. 코딩 중 오류는 둘이었고, 모두 실행 전에 고쳤습니다.
1. 도구의 `edit()` 에 늘 참인 단정 한 줄(`… or True`)을 남겼습니다. 지웠습니다.
2. `strrchr` 의 v3 는 `ch = (char) ch;` 를 `{` 바로 뒤, 곧 선언 `char *save = …;` 앞에 넣게 썼습니다. C89(GCC 2.7)는 문장 뒤의 선언을 받지 않으므로 선언 뒤로 옮겼습니다(scratch 초안의 v3 에도 같은 잘못이 있었음). 합성 시험에 선언 차례 검사를 넣었습니다.
- **도구**: `10_tools/reconstruction/m4_sparc_libc2.py`(`stage`·`cmd`·`collect-ok`·`compare`)와 `test_m4_sparc_libc2.py`(3 시험 통과, `scratch/p933/test_libc2.out`). §932 도구의 순수 부분은 들여 쓰기만 했습니다.
- **탐침 스테이지** `08_build/runs/tools/m4p933-v1-stage`·`-v2-stage`·`-v3-stage`(+ 매니페스트): `m3p930-stage` 에서 네 파일만 다릅니다. 각 파일에 표지 `plan 933 (SPARC)` 하나.
- **실기**(`scratch/p933/run933.sh`, 출력 `run933.out`): run `m4p933-sparc-v1`·`-v2`·`-v3` 각 8 명령 모두 0, 게시. stderr 는 모두 0 B. 지문은 앞 = 뒤 = §932 뒤(`999e6571…`).
- **판정**(기록 `09_validation/reconstruction/m4-sparc-libc-933-20261121.json`, SHA `b91c0fd3…`, 두 번 돌려 바이트째 같음):
  - `index`·`strchr`·`strrchr`: **세 꼴 모두 지지**(사유 없는 OBJECT_MATCH; 48·48·52 B). 세 꼴의 `__text` 가 같아 바이트로는 꼴을 가를 수 없습니다.
  - `memchr`: **v1·v2 지지**(68 B, 둘의 `__text` 같음), v3(`sm = (char) sm;`)은 같은 크기에 12 B 가 달라 지지 안 됨. 원본 바이트에서 쓴 몸(`int i = n; while (--i >= 0) if (*p++ == c) return (void *) (p - 1);`)이 원본과 맞았습니다.
  - §932 와 합치면 D238 의 여섯 모두 텍스트가 원본과 맞는 글이 있습니다: `strcat`(07 그대로), `strncat`(07 그대로; SCCS `__data` 는 남음), `index`·`strchr`·`strrchr`(char 자르기), `memchr`(원본 바이트에서 쓴 몸).
- **독립 검증** `scratch/p933/verify933.py`(출력 `verify933.out`) **ALL OK 9/9**(출력 SHA `ce0a88ae…`, 앞 검증기 사슬 포함, 약 3 시간 40 분):
  - 07·바탕 스테이지, 세 탐침 스테이지(후보 글을 줄 단위로 스스로 만듦), 명령 줄(§932 `k` 줄에서 스스로), run 무결성·지문.
  - 객체를 스스로 읽어 낱말째 원본과 맞댐(재배치 없음)과 꼴 사이의 `__text` 같음, 자체 시험(비트 하나).
  - 기록·도구 불변(§930·§932 기록)·시험 출력·계획 접두.
  - 앞 검증기: 돌리기 전에 얼린 사본 105 개(`verify932.out`·`p932-sweep-after` 104, 매니페스트 `68e7f12b…`)가 맞았고, `verify932` 가 종료 값 0, ALL OK 11/11, 검사 줄 전체가 얼린 것과 같았습니다. `verify932` 가 다시 쓴 sweep 출력 104 개(`verify931`·`verify930`·그 아래 102)도 FAIL 인 검사까지 검사 줄 전체와 끝 줄이 같습니다(예측한 뒤집힘 0). 실행 뒤 사본은 `scratch/p933/sweep-after/`(105 개)에 있습니다.
- **한계**: SPARC 컴파일만 했습니다(링크·부팅 없음). 꼴의 철자(매개변수 꼴인지 지역 변수 꼴인지, 주석)는 바이트가 정하지 못합니다. `memchr` 의 몸은 `n` 을 부호 있는 `int` 로 셉니다(바이트 맞춤만 주장). SPARC 원본의 소스 경로는 알 수 없습니다(STABS 없음). 받아들이지 않았습니다.
- **다음**(제안, 사용자 결정): §934 받아들임. 그 전에 세 가지를 정합니다. (1) `index`·`strchr`·`strrchr`·`memchr` 의 꼴(v1·v2; `memchr` 은 v3 제외), (2) SPARC 쪽 파일 자리(바이트가 경로를 정하지 못함), (3) `strncat` 의 Sun SCCS `__data` 문자열을 다룰지와 그 방법.

## 934. M4-SPARC-4 — `strncat` 의 Sun SCCS `__data` 탐침(D241)(코딩 전 계획, 2026-11-22; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만)

### 934.1 사실(python; `scratch/p934/_facts.out`·`_facts2.out`·`_facts3.out`·`_facts4.out`·`_facts5.out`)
- **원본 문자열**: `@(#)strncat.c 1.5 88/02/08 SMI`(30 자, NUL 포함 31 B)는 이미지 전체에서 한 번만 나오며, `__DATA,__data` 0xf010a7a0(16 의 배수)에 있습니다. NUL 은 0xf010a7be, 0xf010a7bf 도 0 입니다.
- **뒤 경계**(후보 제약; 원본에서 증명된 객체 경계는 아님): 0xf010a7c0 은 코드가 가리키는 자료 항목의 시작입니다(기호 없음; M2 기록에서 주인 `null`·사유 `neighbour absent or pending`). M2 자료 차례 기록(`m2-sparc-data-order-20261113.json`)에서 이 주소를 가리키는 코드가 0xf0006fb4·0xf00070dc·0xf00070f4·0xf0007144·0xf000720c 에 있고, 앞의 넷은 `strncat`(텍스트 15 번 객체, 0xf0005ee8–0xf0005f48) 뒤의 20 번 객체 안(0xf00063e4 이상, 20/21 경계의 아래 끝 0xf00071dc 미만)에 있고, 0xf000720c 는 20/21 경계 미결 구간 [0xf00071dc, 0xf00072a0) 안이라 20 번 또는 21 번(`memcpy.c`) 객체입니다. 어느 쪽이든 `strncat` 뒤입니다. [0xf010a300, 0xf010a7c0) 를 가리키는 코드 참조는 기록에 없습니다. `strncat` 텍스트는 아무 자료도 가리키지 않으므로, 이 항목을 `strncat` 객체의 것으로 볼 근거는 없습니다. 그래서 탐침의 `__data` 가 [0xf010a7a0, 0xf010a7c0) 32 B 안에 드는 것을 판정 제약으로 둡니다(강한 정황이며 증명은 아님). 자료 차례는 텍스트 차례와 어긋나지 않습니다.
- **앞쪽**: 0xf010a784(`_eintrnames`)부터 `level zero interrupt!` 가 0xf010a799 의 NUL 까지 있고, 0xf010a79a–0xf010a79f 는 0 입니다. 이 구간을 가리키는 코드 참조는 기록에 없어 앞 자료의 주인은 정하지 않습니다(이 탐침과 무관).
- **꼴**: `__data` 를 낱말 단위로 훑어 0xf010a7a0 을 담은 낱말이 없습니다. 이는 문자 배열 꼴을 지지하지만 모든 포인터 꼴을 배제하는 증명은 아닙니다. 원본의 `@(#)` 문자열 14 개(`__data` 12: Sun 표지 10·표지 없는 `trap.c`·Regents 저작권; `__const` 2: 판 문자열) 모두 `__data` 에 가리키는 맞춘 낱말이 없습니다(`_facts5.out`).
- **기호**: 원본에는 비 STABS 기호 4,531 개가 모두 외부 기호이고, 지역 기호와 STABS 는 0 입니다. 그래서 기호가 없다는 사실로는 `static` 인지 가릴 수 없습니다. 다만 외부 기호에 `sccsid` 가 든 이름이 없으므로 같은 이름의 전역 변수는 아닙니다. 이름과 `static` 은 바이트가 정하지 못합니다.
- **§932 `k` 객체**(`P932k__L2_016__strncat.o`): 절은 `__TEXT,__text` 96 B 하나, 기호는 `_strncat` 하나, OBJECT_MATCH 였습니다. 컴파일 줄에는 `-fwritable-strings` 가 있습니다(후보의 초기값은 문자열 리터럴이지만 배열을 초기화할 뿐 따로 된 문자열 상수를 만들지 않을 것으로 보나, 남는지·어느 절로 가는지·덧채움·기호 철자와 함께 탐침이 정합니다).
- **07 `strncat.c`**: SHA `fca3c8b0…`(55 줄), 탐침 바탕 `m3p930-stage` 의 같은 파일과 같습니다. NeXT 머리 주석 `*/` 뒤에 빈 줄 둘, 그다음 `char *` 와 `strncat(` 입니다(이 꼴이 한 번).

### 934.2 후보와 방법(새 도구 `10_tools/reconstruction/m4_sparc_sccs.py`; §932·§933 도구는 들여 쓰기만 하고 고치지 않음)
- **후보 s01**(하나): 07 `strncat.c` 의 머리 주석 뒤 빈 줄 둘 사이에 한 줄을 넣습니다.
  `static char sccsid[] = "@(#)strncat.c 1.5 88/02/08 SMI";\t/* plan 934 (SPARC): the SPARC original's __data string at 0xf010a7a0 (bytes, D024/D241) */`
  곧 `*/\n\n\nchar *\nstrncat(` 를 `*/\n\n` + 그 줄 + `\n\nchar *\nstrncat(` 로 바꿉니다(+1 줄, 56 줄). 문자열 내용만 원본 바이트이고, 이름 `sccsid`·`static`·자리·꾸밈(`#ifndef lint` 같은 가드)은 바이트가 정하지 못하는 선택입니다. 포인터 꼴(`char *`)은 934.1 에서 가리키는 낱말이 없으므로 후보에서 뺍니다(배제의 증명은 아님). `const` 꼴은 `__const` 로 갈 것이므로 원본의 `__data` 와 맞지 않을 것으로 보아 뺍니다(탐침하지 않음).
- **탐침 스테이지**: `08_build/runs/tools/m4p934-s01-stage` = `m3p930-stage`(매니페스트 SHA `d8dbc661…`) 사본에서 `src/machdep/i386/libc/strncat.c` 하나만 후보 글로 바꿉니다(+ 매니페스트 `plan=934`, 바뀐 파일 하나와 앞뒤 SHA).
- **명령**: §932 `k` 의 `strncat` 두 줄(-M, 컴파일)에서 출력 접두 `P932k__` 를 `P934s01__` 로만 바꾼 것(2 RUN, 1 EXPECT). run `m4p934-sparc-s01`, 명령 파일 `08_build/runs/tools/m4p934-sparc-s01.cmd`.
- **실기**: `scratch/p934/run934.sh`(§933 꼴): LOCK 없음 확인, 지문 앞(`08_build/artifacts/m4p934/tools-pre.txt`) = §933 뒤(`999e6571…`), prepare·launch·wait·collect, 지문 뒤 = 앞. 돌리기 전에 호스트 gnfsd CPU·Recv-Q 를 봅니다.
- **비교**: `compare` 를 두 번 돌려 바이트째 같은 기록 `09_validation/reconstruction/m4-sparc-sccs-934-20261122.json` 을 씁니다. 기록에는 후보·스테이지·입력·들여 쓴 도구의 SHA 를 담고, 도구는 있는 산출물(스테이지·명령 파일·기록)을 덮어쓰지 않습니다.

### 934.3 판정(미리 정함)
- **전역**(모두 참이어야 판정 유효): 이미지 SHA; 바탕 스테이지 = 매니페스트; 탐침 스테이지 = 바탕에서 `strncat.c` 하나만 다르고 그 파일 = 도구가 07 에서 다시 만든 후보; 지문 앞 = 뒤 = §933 뒤; 원본 `_strncat` 은 0xf0005ee8 하나에 크기 96; 문자열이 이미지에 한 번, 0xf010a7a0 에 있고 0xf010a7bf 는 0; M2 자료 차례 기록 SHA 고정과 그 기록에서 0xf010a7c0 의 참조 다섯; §932 `k` 객체 SHA 가 §932 기록과 같음.
- **run**: §933 과 같은 run 검사(FAILED 없음, DONE, 입력, 도구, prepare 원천 = 탐침 스테이지, 일반 파일만, run.cmd = 명령 파일, 상태 줄, -M 줄 0). 게시되었으면 output.manifest 검사, 게시되지 않았으면 §933 의 예외(컴파일 줄만 실패, 스테이지 = output.manifest, collect 꼴 `collect_ok`)를 그대로 둡니다. 이 예외에 들면 `compile failed`, 들지 않으면 `invalid` 입니다. 더해서 run 이 복사한 소스 트리가 탐침 스테이지와 같아야 합니다(`input.expected` 의 `src/` 줄 전체의 SHA·크기 = 탐침 스테이지를 지금 훑은 것; 기존 검사는 `prepare.json` 의 경로 이름만 봄). stderr 는 기록만 합니다(관문 아님).
- **관문**(§932 의 `gates`·`judge` 는 텍스트 하나뿐인 객체를 요구하므로 쓰지 않고 새로 둠): MH_OBJECT; 절의 모임(차례는 기록만, 관문 아님) = {`__TEXT,__text` 96, `__DATA,__data` N}, N 은 31 또는 32; 비 STABS 기호(`obj_symbols` 꼴, 값은 절 기준) = {(`_strncat`, SECT, `__text`, 외부, 0), (`_sccsid`, SECT, `__data`, 지역, 0)}. 관문이 어긋나면 `invalid` 로 적고(실제 절·기호·크기는 그대로 기록; 배열이 빠진 객체도 뜻있는 음성 결과) 다시 계획합니다(판정을 고치지 않음).
- **L1**(자리 {`__TEXT,__text`: 0xf0005ee8 (기호로), `__DATA,__data`: 0xf010a7a0 (주어짐)}): OBJECT_MATCH·사유 없음; 자리 = 준 자리; 함수는 `_strncat` 하나, [0, 96), 이미지 [0xf0005ee8, 0xf0005f48), MATCH, 다른 바이트 0, 참조 다름·미확인 0; `__data` 절은 `placement` = `given by user`, `byte_differences` 0, `references` 0(함수 쪽 필드는 `refs`·`refs_unverified` 목록).
- **구멍**: 0xf010a7a0 + N ≤ 0xf010a7c0.
- **텍스트**: 탐침 객체의 `__text` 바이트 = §932 `k` 객체의 `__text` 바이트(텍스트가 바뀌지 않음).
- **이름 자리**: 이름으로 얻은 자리 = {`__TEXT,__text`: 0xf0005ee8} 뿐(`_sccsid` 는 원본에 없음).
- 위가 모두 참이면 `supported (text and __data)`, 관문은 맞는데 L1·구멍·텍스트 가운데 하나라도 어긋나면 `not supported`, run·전역·관문 실패는 `invalid`, 컴파일 실패는 `compile failed` 입니다.

### 934.4 검증·한계·다음
- **시험**(`test_m4_sparc_sccs.py`, 합성): 후보 글을 줄 단위로 스스로 만들어 도구와 맞댐(07 SHA 어긋남·표지 둘은 단정 실패), 명령 줄 = §932 `k` 줄의 접두만 바꾼 것, 판정 함수의 음성 경우(크기 33, 기호 외부, 텍스트 다름, `__data` 바이트 다름).
- **독립 검증기** `scratch/p934/verify934.py`(프로젝트 import 없음, 시각 무관): 07·스테이지, 명령 줄, run 무결성·지문, 원본 사실(문자열 자리·구멍·참조), 객체를 스스로 읽어 `__text` 낱말(재배치 없음)과 `__data` 바이트를 원본과 맞댐, 자체 시험(비트 하나), 기록 = 두 비교·도구 불변·시험 출력·계획 접두. 앞 검증기: `verify933` 이 쓴 출력과 sweep 사본을 돌리기 전에 얼리고 `verify933` 을 다시 돌려, 검사 줄 전체·끝 줄·종료 값이 얼린 것과 같아야 합니다.
- **한계**: SPARC 컴파일만(링크·부팅 없음). `__data` 자리는 문자열이 있는 곳을 준 것이라, 이 판정은 그 자리에서의 내용·크기·구멍의 맞음이지 자리나 원본 문자열이 `strncat` 번역 단위의 것임을 따로 증명한 것이 아닙니다(차례가 어긋나지 않음과 파일 이름이 든 문자열은 934.1 의 정황). 이름·`static`·가드·주석은 바이트가 정하지 못합니다. Sun 문자열을 소스에 넣는 라이선스 판단은 사용자 몫입니다(D241). 받아들이지 않습니다.
- **다음**: §935 받아들임(D239 꼴 v2·D240 같은 경로 SPARC 덮어쓰기 넷, 그리고 이 탐침 결과에 따른 `strncat` 의 사용자 결정).

### 934.5 codex 교차검토(코딩 전, gpt-6.1-sol, 읽기 전용) 판정
내 오류(먼저): codex 에 보내기 전 python 으로 다시 세어 초안의 둘을 고쳤습니다(`@(#)` 문자열 13 → 14; 0xf010a7c0 참조 다섯이 모두 20 번 객체라 쓴 것 → 넷은 20 번, 0xf000720c 는 20/21 경계 미결 구간). 첫 초안은 `scratch/p934/sec934_draft.v0.txt`. codex 지적으로 드러난 내 오류는 아래 2·5·6·7·8 입니다(뒤 경계를 사실로 씀, 포인터 꼴 배제를 단정함, `compile failed` 에 닿을 수 없는 판정 차례, run 복사 트리의 결속 누락, "문자열 상수가 아님" 서술).

| # | codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|---|
| 1 | 934.1 의 산술·사실 오류 없음 | 내 python(`_facts.out`·`_facts2.out`·`_facts5.out`: 길이 30·31 B, 0xf010a7bf, 0x20, 96 B, 07 SHA `fca3c8b0`·55 줄·삽입 자리 한 번) | ✅ 사실(행동 변화 없음) |
| 2 | 0xf010a7c0 은 객체 경계의 증명이 아님(기록 주인 `null`) | `m2-sparc-data-order-20261113.json` 의 0xf010a7c0 항목 열람: `owner: null`, `reason: neighbour absent or pending`, `names: []` | ⚖️ 부분 채택: 사실. 단 `strncat` 텍스트에 자료 참조가 없어 강한 정황임을 적고, 구멍을 후보 제약으로 둠 |
| 3 | 절 차례는 근거 없는 예측 | 차례를 정하는 원본 바이트가 없음(객체 절 차례는 원본 이미지에 남지 않음) | ✅ 채택: 절은 모임으로 맞대고 차례는 기록만 |
| 4 | 필드 이름(절 `references`, 함수 `refs`·`refs_unverified` 목록), §932 `gates`·`judge` 는 텍스트만 요구 | `l1_sparc.py` 의 `compare` 열람(절 `ent.update(… references=len(refs) …)`, 함수 dict `refs=len(rr)`, `refs_unverified=[…]`, 끝의 `result['placements']` 는 모든 절 열쇠), `m4_sparc_libc.py` `gates` 의 `sections_ok == [('__TEXT','__text',size)]` | ✅ 채택: 필드 이름을 바로 적고 새 관문을 둠 |
| 5 | 포인터 없음은 배열 꼴을 지지할 뿐 배제의 증명은 아님 | `_facts.py`(낱말 맞춤 없이 모든 오프셋)와 `_facts2.py`(맞춘 낱말) 의 검색 범위가 `__data` 뿐임을 열람 | ⚖️ 부분 채택: 서술을 낮춤(후보는 그대로 하나) |
| 6 | run 실패가 먼저라 `compile failed` 에 닿을 수 없음 | `m4_sparc_libc2.py` `run_info` 열람: 게시 안 된 run 은 `stage_manifest`·`failure_shape` 로 다룸 | ✅ 채택: §933 예외를 그대로 둠 |
| 7 | run 이 복사한 소스 트리가 탐침 스테이지와 맞대지지 않음 | `kr_run.py` 열람: `copytree(src, rdir/src)` 뒤 `input.expected` 는 복사본에서 만듦; `run_info` 의 `prepare_src` 는 경로 이름만 봄 | ✅ 채택: `input.expected` 의 `src/` 줄 = 탐침 스테이지를 지금 훑은 것 |
| 8 | 초기값은 문자열 리터럴임; 빠짐·다른 절은 탐침이 정할 위험; 관문 실패여도 실제 꼴을 기록 | C 문법상 `char a[] = "…"` 의 초기값은 문자열 리터럴(내 서술이 틀림) | ✅ 채택: 서술을 고치고 실제 절·기호·크기를 늘 기록 |

### 934.6 결과(2026-11-22; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만)
내 오류(먼저): 계획 단계의 오류(초안의 사실 둘, codex 지적으로 드러난 다섯)는 934.5 에 적고 코딩 전에 고쳤습니다. 코딩 중 오류는 셋이었고, 모두 실행이나 기록 전에 고쳤습니다.
1. 실기 스크립트를 §933 것에서 만들며 `m4p933` 을 한꺼번에 `m4p934` 로 바꿔, 앞 지문 비교의 대상(§933 뒤 `m4p933/tools-post.txt`)까지 바뀌었습니다. 실행 전에 그 줄만 되돌렸습니다(§933 스크립트와의 diff 로 확인).
2. 독립 검증기의 명령 검사에서 `SRC` 가 이미 `src/` 로 시작하는데 `src/src/` 를 붙여, 시운전에서 그 검사가 FAIL 이었습니다. 명령 줄은 맞았고(다른 세 조건 참) 검증기의 오류라 고쳤습니다(시운전 8/8).
3. 검증기를 짤 때 `verify927` 의 5–85 행 끝을 `return out` 으로 단정했으나 85 행은 빈 줄이었습니다(짜기가 멈춤). 단정을 고쳤습니다.
- **도구**: `10_tools/reconstruction/m4_sparc_sccs.py`(`stage`·`cmd`·`collect-ok`·`compare`)와 `test_m4_sparc_sccs.py`(5 시험 통과, `scratch/p934/test_sccs.out`). §932·§933 도구는 들여 쓰기만 했습니다.
- **탐침 스테이지** `08_build/runs/tools/m4p934-s01-stage`(+ 매니페스트 `56a7a569…`): `m3p930-stage` 에서 `strncat.c` 하나만 다르고(`d101f443…`, 56 줄), 표지 `plan 934 (SPARC)` 하나.
- **실기**(`scratch/p934/run934.sh`, 출력 `run934.out`): run `m4p934-sparc-s01` 2 명령 모두 0, 게시. stderr 는 둘 다 0 B. 지문은 앞 = 뒤 = §933 뒤(`999e6571…`).
- **판정**(기록 `09_validation/reconstruction/m4-sparc-sccs-934-20261122.json`, SHA `b3322cdc…`, 두 번 돌려 바이트째 같음): **`supported (text and __data)`**.
  - 객체 절은 `__TEXT,__text` 96 B 와 `__DATA,__data` 31 B(차례도 이대로), 기호는 `_strncat`(외부)와 `_sccsid`(지역) 둘, 재배치 없음.
  - L1(`__text` 는 기호로 0xf0005ee8, `__data` 는 0xf010a7a0 에 줌): OBJECT_MATCH·사유 없음, `_strncat` MATCH, `__data` 다른 바이트 0. 이름으로 얻은 자리는 `__text` 뿐.
  - `__text` 는 §932 `k` 객체와 바이트째 같고(문자열 배열이 텍스트를 바꾸지 않음), `__data` 31 B 는 원본 0xf010a7a0 의 문자열과 NUL 그대로이며 구멍 [0xf010a7a0, 0xf010a7c0) 안입니다.
  - 곧 GCC 2.7(커널 깃발 `-O2`)은 쓰지 않는 `static char` 배열을 버리지 않고 `__data` 에 덧채움 없이 31 B 로 냈습니다.
- **독립 검증** `scratch/p934/verify934.py`(출력 `verify934.out`) **ALL OK 9/9**(출력 SHA `cf713ec8…`, 앞 검증기 사슬 포함, 약 3 시간 50 분):
  - 07·바탕 스테이지·탐침 스테이지(후보 글을 줄 단위로 스스로 만듦), 명령 줄(§932 `k` 줄에서 스스로), run 무결성(복사된 소스 트리 = 탐침 스테이지)·지문.
  - 원본 사실(문자열 한 번·자리·NUL 뒤 0·가리키는 낱말 없음·지역 기호와 STABS 없음·M2 기록의 참조), 객체를 스스로 읽어 `__text` 낱말과 `__data` 바이트를 원본과 맞댐, `__text` = §932 객체, 자체 시험(비트 하나).
  - 기록·도구 불변(§932·§933 기록)·시험 출력·계획 접두.
  - 앞 검증기: 돌리기 전에 얼린 사본 106 개(`verify933.out`·`p933-sweep-after` 105, 매니페스트 `daec5f01…`)가 맞았고, `verify933` 이 종료 값 0, ALL OK 9/9, 검사 줄 전체가 얼린 것과 같았습니다. `verify933` 이 다시 쓴 sweep 출력 105 개(`verify932`·그 아래 104)도 FAIL 인 검사까지 검사 줄 전체와 끝 줄이 같습니다(예측한 뒤집힘 0). 실행 뒤 사본은 `scratch/p934/sweep-after/`(106 개)에 있습니다.
- **한계**: SPARC 컴파일만 했습니다(링크·부팅 없음). `__data` 자리는 문자열이 있는 곳을 준 것이라, 이 판정은 그 자리에서의 내용·크기·구멍의 맞음이지 자리나 문자열이 `strncat` 번역 단위의 것임을 따로 증명한 것이 아닙니다(차례가 어긋나지 않음과 파일 이름은 정황). 이름 `sccsid`·`static`·자리·가드·주석은 바이트가 정하지 못합니다. Sun 문자열을 소스에 넣는 라이선스 판단은 사용자 몫입니다(D241). 받아들이지 않았습니다.
- **다음**(제안, 사용자 결정): §935 받아들임. D239(꼴 v2)·D240(같은 경로 SPARC 덮어쓰기 넷)에 더해, `strncat` 을 이 꼴로 SPARC 덮어쓰기할지(Sun SCCS 문자열을 소스에 넣음), 아니면 07 그대로 두고 `__data` 31 B 를 남은 항목으로 둘지를 정합니다.

## 935. M4-SPARC-5 — D239·D240·D242 반영: libc SPARC 덮어쓰기 다섯, 226 + 6 객체 전체 재컴파일(코딩 전 계획, 2026-11-22; 실기는 컴파일만, 07 본 트리 불변)

### 935.1 사실(python; `scratch/p935/_facts1.out`·`_facts2.out`·`_pred.out`·`_pred_by.out`·`_grep65.out`·`_exec2.out`·`_readme_pred.out`)
- **결정**: D239(꼴 v2: `int` 서명 + 지역 `char`), D240(같은 경로 SPARC 덮어쓰기 넷), D242(`strncat` s01 꼴 SPARC 덮어쓰기). `strcat` 은 07 본 파일 그대로 맞으므로 덮어쓰지 않습니다(§932). 07 본 파일·x86 은 그대로입니다.
- **덮어쓰기 글**(`_facts2.out`): §933 `v2`(넷)·§934 `s01`(`strncat`) 탐침 파일의 표지 `plan 933 (SPARC)`·`plan 934 (SPARC)`(파일마다 하나)를 `plan 935 (SPARC)` 로 바꾼 글입니다. 번호를 되돌리면 탐침 스테이지 파일과 바이트째 같습니다(도구가 07 에서 다시 만든 탐침 글 = 탐침 스테이지 파일, 확인함).

  | 파일 | 07(줄, SHA) | 덮어쓰기(줄, SHA) | 차이 |
  |---|---|---|---|
  | `index.c` | 46, `edcc1e23` | 48, `d3e6f2c3` | +3/−1 |
  | `strchr.c` | 46, `f3b7ee0f` | 48, `e3f8d154` | +3/−1 |
  | `strrchr.c` | 49, `285b129f` | 50, `462fbcba` | +2/−1 |
  | `memchr.c` | 54, `c4b34403` | 48, `4d8a89bb` | +8/−14 |
  | `strncat.c` | 55, `fca3c8b0` | 56, `b775a000` | +1/−0 |

  다섯 모두 Darwin APSL 고지(`@APPLE_LICENSE_HEADER_END@`)를 지니고 Darwin 표지 줄(`\t/* (Darwin) */`)은 없습니다.
- **지금 상태**(`_facts1.out`): SPARC 덮어쓰기 파일 55(`sparc/src`; `v811` 은 `07_kernel/v183.34/sparc` 전체 56 을 셈), libc 덮어쓰기 없음. 스테이지 `m3p930-stage`(매니페스트 `d8dbc661…`, 파일 891, `replaced` 62·`added` 9)의 libc 파일 17 은 바탕 `m3p809-stage` 의 것이라, 덮어쓰기 다섯은 `replaced` 에 들어가 67·9 가 될 것입니다. 관문 59(`sparc928` 까지). `SPARC_C` 37(마지막 930).
- **전체 run**: `m3p930-cc` 는 RUN 450·EXPECT 226 이고 libc 줄은 0 입니다. 곧 SPARC M4 객체를 컴파일하는 전체 run 은 아직 없습니다. 이 절에서 처음으로 `m3p930-cc` 뒤에 libc 여섯의 줄(§932 `k` 줄)을 붙여, 이후 M7 의 한 번 재빌드로 이어지게 합니다.
- **탐침 객체**(SHA 는 각 기록과 같음, `_facts2.out`): `index` `b441f3ab`·`strrchr` `d2123efd`·`strchr` `7418314f`·`memchr` `defdd9f4`(§933 `v2`, 게시됨), `strncat` `592316f2`(§934 `s01`, 게시됨), `strcat` `00b4ee96`(§932 `k`, 게시 안 된 run 의 스테이지; 매니페스트로 검사).
- **PROVENANCE**: 1335 줄. 07 libc 행은 일곱 칸, 종류 `darwin01`, 판 `kernel-1.tar.gz sha256 0c19349b…`, 원 경로 `darwin01/kernel/machdep/i386/libc/<파일>`, 고지 칸 `07_kernel/LICENSES/APSL-1.0.txt`, 바뀜 칸 'none (verbatim; …)'. MODIFICATIONS 870 줄, README 61 분할 줄(46 행 16,186 자).
- **앞 검증기 예측**(`_pred.py`: 가장 새 사슬 출력 107 개의 OK 검사 가운데 바뀌는 것에 닿을 만한 225 종류; `_grep65.out`: 사슬에서 실행되는 스크립트 65 개의 술어):
  - 지금 `stage_sparc.py` SHA(`82182127…`)를 지닌 기록은 §930 반영 기록 하나이고, 그것을 읽는 검증기는 `verify930`(기록 검사)·`verify931`('바뀌지 않음')·`verify932`(도구)·`verify933`(도구) 넷뿐입니다(전수). 이 넷이 거짓이 됩니다.
  - `verify928`·`verify930` 의 도구 검사는 §925·§928 판과 견주어 difflib 으로 지운 줄이 정확히 그 다섯인지를 묻습니다(`verify928.py:418–437`, `verify930.py:410–432`). 이 절이 고치는 줄은 모두 §930 이 더하거나 바꾼 줄이라 참으로 남을 것으로 봅니다. 다만 정렬에 기대므로 고친 뒤 scratch 에서 같은 셈을 돌려 확인합니다. 시험 파일은 더하기만 합니다.
  - `v811`(출력 넷, 같은 글): 'BAD 16 overlay files (56)' → '(61)', 'BAD … PROVENANCE.tsv: … lines added 71' → 76, 'OK … MODIFICATIONS.md: … lines added 76' → 81, 'BAD <덮어쓰기>: project text only' 다섯이 파일 차례대로 더해짐(50 → 55; APSL 고지의 `Apple`), 끝 줄 'SOME BAD 82' → 'SOME BAD 87'. git status 줄은 `?? 07_kernel/v183.34/sparc/` 가 통째로 추적되지 않아 그대로이고(`git ls-files` 0), 새 경로는 무시되지 않습니다(`git check-ignore` 0).
  - 사슬 검사: `verify930`(§929 아래 출력의 자기 예측, `v811` 넷이 다름)·`verify932`·`verify933`·`verify934` 의 '앞 검증기' 검사가 거짓이 됩니다.
  - 그래서 끝 줄은 `verify930` 16/18, `verify931` 8/9, `verify932` 9/11, `verify933` 7/9, `verify934` 8/9, `v811` 넷 `SOME BAD 87` 로 예측합니다.
  - `verify924`(`verify924.py:408–419`)는 새 `v811` 출력을 `scratch/p923/v811-after.out`(사슬에서 그 뒤에 도는 `verify923` 이 다시 씀)과 맞대므로, §935 뒤 **첫 실행에서만** 이미 FAIL 인 '앞 검증기' 줄의 꼬리가 `[]` → `['811']` 이 됩니다(끝 줄 `FAILURES 11 / 15` 그대로; 다음 실행부터는 다시 `[]`).
  - 그 밖의 97 출력(107 − `v811` 4 − 새 검증기 5 − `verify924` 1, python)은 검사 줄(OK/FAIL/BAD 로 시작) 전체와 끝 줄이 그대로입니다. 검사 줄이 아닌 INFO·사전 출력 줄(예: `verify893.py:390` 의 `v811` 셈, `verify924`·`925` 의 끝 줄 사전)은 바뀔 수 있으며 맞대지 않습니다.
  - 근거: README 검사는 46 행만 바뀌고 줄 수가 같기를 묻는 꼴입니다(`verify899.py:496`·`verify901.py:520`: 바뀐 줄 = 그 diff 이름이 든 줄, 모든 문장이 46 행에 있음). 또는 46 행의 꼬리에서 자기 문장·경로를 찾는 꼴입니다(`verify925`·`928`·`930`; `verify930` 은 `vm_unix` 경로 1 번, `m5_sparc_mpadopt` 는 `mach_process` 경로 1 번). `verify921`·`923`(46 행이 자기 문장으로 끝남)·`verify896`·`912`·`923`(보존본 뒤 정확히 한 줄)은 이미 거짓입니다. PROVENANCE·MODIFICATIONS 검사는 '보존본 접두 + 그 뒤 첫 행' 꼴입니다. 공용 디렉터리 훑기는 `verify925` 의 `m3p(\d+)-cc` 하나이고 815–923 으로 묶여 있어 `m3p935-cc` 에 걸리지 않습니다.

### 935.2 방법(§930 꼴; 반영 비교는 새 도구)
1. **07 기록**(`scratch/p935/write935.py`; PROVENANCE·MODIFICATIONS·README 는 고치기 전 `scratch/p935/*.before935`; DECISIONS 는 고치지 않음, D239·D240·D242 는 있음):
   - 새 파일 다섯 `07_kernel/v183.34/sparc/src/machdep/i386/libc/{index,strchr,strrchr,memchr,strncat}.c` = `libc_build(stem, 07 본 글, 935)`. 차이 `06_reconstruction/evidence/sparc-<stem>.diff` 다섯(07 → 덮어쓰기, difflib).
   - PROVENANCE 끝 다섯 행(일곱 칸): 종류 `darwin01`, 판 '07 행 판, through 07_kernel/src/machdep/i386/libc/<파일> (SHA-256 …); D024, D237, D239, D240'(`strncat` 은 'D024, D237, D241, D242'), 원 경로·고지 칸은 07 행 그대로, 바뀜 칸은 '2026-11-22 plan 935 (…): …' 로 시작해 자르기 꼴·`memchr` 몸·SCCS 문자열의 근거와 탐침(§933 `v2`·§934 `s01`)을 적고 'diff …; file SHA-256 …' 로 끝남, 증거 칸은 탐침 기록과 반영 기록. `strncat` 행에는 Sun SCCS 문자열의 출처(원본 `__data` 0xf010a7a0)와 'licence judgement is the user's (D242)' 를 적습니다.
   - MODIFICATIONS 끝 다섯 행(덮어쓰기 경로를 백틱으로 한 번씩), `v183.34/README.md` 46 행 끝 한 문장(61 분할 줄 그대로; 기존 덮어쓰기 경로 글자 없음; 차이 다섯 이름과 `--plan 935`).
2. **`stage_sparc.py`**(§930 이 더한 줄만 고침):
   - 등록: `SPARC_C` 에 다섯(`src/machdep/i386/libc/<파일>`: 935; 42 항목), 허용 계획 935, 머리 설명 Plan 935 문단.
   - 상수: `STAGE_930`·`STAGE_930_SHA`(`d8dbc661…`), `LIBC`(파일마다 07 SHA·줄 수, 탐침 스테이지 `m4p933-v2-stage`·`m4p934-s01-stage`, 탐침 파일 SHA, 옛 표지).
   - `libc_build(stem, main_text, n)`: 07 SHA 를 단정하고 v2·s01 꼴을 줄 단위로 만듦(앵커 한 번씩 단정), 표지는 `plan n (SPARC)` 하나. `libc_restore(stem, overlay, main)`(= `libc_build(stem, main, 935)` 일 때만 07 본 글), `libc_number_back(stem, overlay)`(표지 하나의 자리·글이 정확하고 `plan 933`·`plan 934` 글이 없을 때만 935 → 933 또는 934).
   - `precheck_935`, 세 항목: `m3p930-stage`(매니페스트 SHA 고정)와 경로가 같고 내용은 다섯만 다름; 다섯 파일 = 다시 만든 글·복원 맞음; 되돌린 글 = 탐침 스테이지 파일(SHA 고정), 출처는 SPARC 덮어쓰기.
   - 사슬: 선택 사슬 둘 맨 앞에 `PLAN >= 935`, 관문 사슬에 `(930, STAGE_930) if PLAN >= 935`(관문 60, 새 이름 `sparc930`).
   - 시험(`test_stage_sparc.py`, 더하기만): `test_libc_restore`(표지 빈칸·표지 더함·옛 번호 글 끼움·몸 바꿈 음성; 앞 계획 `skip`, 935 `sparc_c`)·`test_precheck_935`(양성·음성: 다른 파일 바뀜, 출처 다름, 탐침 파일 바뀜, 바탕 매니페스트 바뀜). 68 → 70 시험.
   - 고친 뒤 scratch 에서 `verify928`·`verify930` 의 도구 셈(지운 줄 다섯·머리 글, 시험은 더하기만)을 돌려 그대로인지 확인합니다(`_vtools.out`).
3. **스테이지** `m3p935-stage`(`stage_sparc.py --plan 935 stage`), **관문** `08_build/artifacts/m3p935/gates/gates.json`(`--plan 935 gates`): 이름 집합 = §930 의 59 + `sparc930`, 모두 참.
4. **명령** `m3p935-cc`(새 도구): `m3p930-cc.cmd` 의 RUN 450·EXPECT 226 에서 출력 앞머리 `V930__` 만 `V935__` 로 바꾸고, 그 뒤에 §932 `k` 의 libc 여섯 `-M`·컴파일 줄(출력 `P932k__` → `V935__`, 차례 `index`·`strcat`·`strrchr`·`strchr`·`memchr`·`strncat`)과 EXPECT 여섯을 붙입니다. RUN 462(컴파일 232, `-M` 230), EXPECT 232, 새 명령 번호 450–461. 도구가 토큰 같음을 단정하고 주석 줄은 새로 씁니다.
5. **실기** `scratch/p935/run935.sh`(§930 꼴): gnfsd·LOCK 확인, 지문 앞 = §934 뒤(`08_build/artifacts/m4p934/tools-post.txt`, `999e6571…`), run, 지문 뒤 = 앞. 상태 462 줄이 차례대로 모두 0 이어야 합니다.
6. **반영 비교** 새 도구 `10_tools/reconstruction/m4_sparc_libcadopt.py` `cmd`·`compare`(§930·§932–§934 도구를 들이되 고치지 않음):
   - 전역: 07·이미지 SHA, 덮어쓰기 다섯 = `libc_build` 글(복원·번호 되돌림 = 탐침 파일), 지문, 기록(§930 반영·§932·§933·§934) SHA, 탐침 객체 여섯 SHA = 기록.
   - 스테이지 매니페스트: `plan` 935, `base` `m3p809-stage` 와 `base_manifest_sha256` = 고정 SHA = 바탕 매니페스트의 실제 SHA, `overlays` 둘, `test_stage` `m3p930-stage`·`d8dbc661…`, 사전 검사 셋 참, `replaced` 67·`added` 9, 다섯이 `replaced` 에 한 번씩·출처 SPARC 덮어쓰기, `m3p930-stage` 와 다섯만 다름.
   - 관문 이름 집합·모두 참. run 무결성(§930 검사).
   - **226 객체**: `m3p930-cc` 의 같은 단위 객체와 짝마다 파일째 같고, 공유 명령 0–449 의 상태·`.err`·`.out` 도 같아야 합니다.
   - **libc 여섯**: 각 탐침 객체와 **파일째 같음**(다르면 멈추고 차이를 밝힘)과 `-M`·컴파일 줄의 `.out`·`.err` 가 탐침 run 의 것과 같음. 판정은 §932 의 `gates`·`judge`(다섯, 텍스트만)와 §934 의 `gates`·`judge`(`strncat`, `__data` 0xf010a7a0 을 줌)로 '지지'.
   - 집계: M5 는 §930 기록 그대로(221 의 189/28/2/2, 잔여 다섯 받아들임). M4 장부를 처음 둠: 받아들임 여섯(`index`·`strcat`·`strrchr`·`strchr`·`memchr`·`strncat`, 모두 OBJECT_MATCH; `strncat` 은 `__data` 포함).
   - 문서 검사(시간 무관, 이 절의 행만): PROVENANCE 덮어쓰기 행 = 다섯 행 각 하나; MODIFICATIONS 경로 한 번씩 + 이 행; README 61 분할 줄, 46 행에 이 문장 한 번, 새 경로 각 한 번; D239·D240·D242 행 각 하나; 차이 파일 재생성·줄 수.
   - 기록 `09_validation/reconstruction/m4-sparc-libc-adopt-20261122.json`(두 번 같음).
7. **시험** `test_m4_sparc_libcadopt.py`: 명령 대응(접두 틀림·libc 줄 틀림·차례 바뀜·EXPECT 빠짐), 상태 rc·색인, 출력 매니페스트, 관문 이름 빠짐·더함·거짓, README 문장 자리, 받아들임 조건(파일째 같음 요구).
8. **회귀** `scratch/p935/regress.py`: §930 의 82 + §930 반영 비교(930) + §932·§933·§934 비교 = 86. 출력은 `scratch/p935/re*.json`, rc 0 필수, 도구 칸 밖이 기록과 같아야 합니다. 도구 칸 차이는 §930 회귀 출력(`scratch/p930/re<plan>.json`; 새 넷은 기록)을 바탕으로 셈하고 `stage_sparc.py` 하나만 허용합니다(§932–§934 는 도구 칸까지 같아야 함). 예외 둘은 §930 과 같습니다(기록과 견준 잎: §925 반영 비교 여섯, §929 비교 19). §929 출력은 §930 회귀 출력(`scratch/p930/re929.json`)과 도구 칸 밖이 같아야 합니다. §925 출력은 §930 회귀 출력과 견주어 문서 해시 네 잎(`inputs` 의 DECISIONS·MODIFICATIONS·PROVENANCE·README; DECISIONS 는 이미 다름)만 다르고 그 값은 지금 파일의 해시이며, `readme_ok`·`expected` 는 거짓 그대로여야 합니다.
9. **독립 검증** `scratch/p935/verify935.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음):
   - 07 본 트리 불변, 덮어쓰기 다섯을 07 에서 스스로 구성(번호만 다른 탐침 파일), 차이 파일 재생성.
   - 스테이지(= `m3p930-stage` 에서 다섯만), 관문 이름 집합, 지문, run 무결성(복사된 소스 트리 = 스테이지), 명령 줄을 스스로 만듦.
   - 226 짝과 공유 로그. libc 여섯 객체는 스스로 읽어 `__text` 낱말(재배치 없음)과 `strncat` 의 `__data` 31 B 를 원본과 맞대고, 탐침 객체와 파일째 같음을 봅니다. 자체 시험을 둡니다.
   - 07 기록·D 행, 기록 재현, 도구(바뀐 것은 `stage_sparc.py`·그 시험뿐, 새 도구·시험 있음), 회귀 출력, 계획 접두.
   - 앞 검증기: `verify934.out` 과 `scratch/p934/sweep-after/` 106 개를 돌리기 전에 얼리고 `verify934` 를 다시 돌립니다(사슬 전체). 그 출력과 sweep 출력을 얼린 것에서 **검증기 안에서 스스로 만든** 예측과 맞댑니다: 97 개는 검사 줄 전체와 끝 줄이 같음; `verify924` 는 '앞 검증기' 줄의 꼬리만 `[]` 또는 `['811']`(첫 실행) 이고 나머지 검사 줄·끝 줄은 같음; `v811` 넷은 935.1 의 세 줄 글 바뀜 + BAD 다섯이 파일 차례대로 더해지고 끝 줄 `SOME BAD 87`; `verify930`·`931`·`932`·`933`·`934` 는 935.1 의 검사만 FAIL(그 줄의 이름 글은 같고 꼬리 정보만 다를 수 있음)이고 끝 줄이 예측대로. 그 밖의 뒤집힘이나 줄 수 차이는 실패로 둡니다.

### 935.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, DECISIONS 변경, x86·m68k 컴파일, 링크, 커밋, 보류 둘(`kern_prot`·`ip_output`), 다른 M4 단위.
- 앞 도구(§930·§932–§934 도구 포함)·앞 기록·앞 검증기는 고치지 않습니다. `stage_sparc.py` 와 그 시험만 고칩니다.

### 935.4 교차검토(codex, 코딩 전, 2026-11-22; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 7 건을 하나씩 열거나 다시 셈해 판정했습니다. 내 초안의 오류부터 적습니다.

내 오류:
1. "그 밖의 101 출력" 은 python 으로 세지 않은 수였습니다. 107 − 4 − 5 = 98 이고, `verify924` 를 빼면 97 입니다(python).
2. `verify924` 의 이미 FAIL 인 '앞 검증기' 줄 꼬리가 첫 실행에서 바뀌는 것을 빠뜨렸습니다.
3. 회귀에서 §925 예외 출력이 §930 회귀 출력과 도구 칸 밖이 같아야 한다고 썼습니다. 그 출력은 문서 전체의 해시를 담으므로 같을 수 없습니다(DECISIONS 는 이미 다름).
4. 스테이지 매니페스트 검사에 `base_manifest_sha256` 을 빠뜨렸습니다(`m5_sparc_mpadopt.py:203` 꼴).

| # | codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|---|
| 1 | `verify924` 의 '앞 검증기' 줄 꼬리가 첫 실행에서 `[]` → `['811']`, 끝 줄 그대로 | `verify924.py:408–419` 열람: `v811` 새 출력을 `scratch/p923/v811-after.out` 과 FAIL/BAD 줄·끝 줄로 맞대고, `v923` 은 목록 끝에서 돌아 그 파일들을 다시 씀; 지금 출력 16 행 `FAIL earlier verifiers: … []`, 끝 줄 `FAILURES 11 / 15` | ✅ 채택(내 오류 2): 935.1·935.2 의 9 에 상태 의존 예측을 적음 |
| 2 | 101 이 아니라 97(+`verify924` 1); 맞대는 것은 검사 줄과 끝 줄, INFO·사전 줄은 바뀜 | python: 출력 107, `v811` 4, 새 검증기 5, `verify924` 1 → 97; `verify893.py:386–391`(INFO 줄), `verify924` 15 행(사전 출력) 열람 | ✅ 채택(내 오류 1) |
| 3 | 상태 뒤집힘·`v811` 수는 맞음 | 935.1 의 술어 열람(앞의 `_grep65.out`·`verify811.py:14–55`); codex 의 메모리 모의는 근거로 쓰지 않음, 검증기가 실제 출력으로 맞댐 | ✅ 사실 확인(행동 변화 없음) |
| 4 | `verify928`·`930` 도구 검사는 편집이 지운 줄 다섯의 차례·머리 글을 지키면 참; 옛 줄을 재배치·삭제하지 말 것 | `verify928.py:418–437`·`verify930.py:410–432` 열람(차례대로 `zip`, `len(rem) == 5`, 시험은 `-` 줄 없음) | ✅ 채택: 935.2 의 2 에 고친 뒤 scratch 셈(차례 포함)을 이미 둠, 옛 줄을 옮기지 않음을 지킴 |
| 5 | 명령 462/232/230/232, 번호 450–461; 객체 안 경로는 상대 경로라 파일째 같음에 장애 없음 | `strings` 로 탐침 객체 셋을 봄: `src/src/machdep/i386/libc/<파일>.c` 뿐, run·출력 이름 없음 | ✅ 사실 확인(실제 셈은 도구 단정으로; 다르면 멈춤 규칙 유지) |
| 6 | §925 예외 출력은 §930 회귀 출력과 문서 해시 네 잎이 다름 | python: `scratch/p930/re925.json` 의 `inputs` 에서 DECISIONS 는 지금 해시와 다르고(`ce41023a` ≠ `cfbc3ffa`), 나머지 셋은 지금 같음(이 절에서 바뀜); `readme_ok`·`expected` 거짓 | ✅ 채택(내 오류 3): 935.2 의 8 을 고침 |
| 7 | `base_manifest_sha256` 검사를 명시할 것 | `m5_sparc_mpadopt.py:196–205` 열람(203 행: `m['base_manifest_sha256'] == STAGE_809_SHA == sha(STAGE_809 + '.manifest.json')`) | ✅ 채택(내 오류 4) |

### 935.5 결과(2026-11-22; D239·D240·D242 반영: libc SPARC 덮어쓰기 다섯, 226 + 6 객체 전체 재컴파일; 실기는 컴파일만, 07 본 트리 불변)
내 오류(먼저): 계획 단계의 오류 넷은 935.4 에 적고 코딩 전에 고쳤습니다. 코딩·실행 중 오류는 넷이었고, 모두 기록 전에 고쳤습니다.
1. 순서: 계획 935.2 는 07 기록(1)이 스테이지(3)보다 먼저인데, 덮어쓰기를 쓰기 전에 스테이지를 만들었습니다. `precheck_935` 가 '다른 파일 0' 으로 막았고, 남은 부분 스테이지는 지우지 않고 `scratch/p935/failed-stage-order`(+ `.out`)로 옮겼습니다. 그 뒤 계획 순서대로 다시 했습니다.
2. 반영 도구 `m4_sparc_libcadopt.py` 의 스테이지 검사에서 매니페스트 경로의 `src/` 를 잘라, 검사가 늘 거짓이 되게 썼습니다. 실행 전에 고쳤습니다.
3. 같은 도구의 README 검사가 46 행 꼬리 **전체**의 SHA 를 요구해, 뒤 계획이 문장을 덧붙이면 깨지게(시간 의존) 썼습니다. 이 절 문장의 길이(820 자)와 SHA 로 꼬리 앞부분만 맞대게 고쳤습니다(§930 도구의 '뒤 문장 허용' 꼴).
4. 같은 도구의 명령 대응이 libc 줄의 차례 바뀜을 잡지 못했습니다(합성 시험이 잡음). 짝마다 컴파일 줄의 출력 = 같은 차례의 EXPECT 이름, `-M` 줄 = 그 컴파일 줄의 `-M` 꼴임을 단정하게 고쳤습니다.
- **07 기록**(D239·D240·D242; 고치기 전 보존본 `scratch/p935/*.before935`, 쓴 스크립트 `scratch/p935/write935.py`):
  - 새 파일 다섯 `07_kernel/v183.34/sparc/src/machdep/i386/libc/{index,strchr,strrchr,memchr,strncat}.c`(SHA `d3e6f2c3`·`e3f8d154`·`462fbcba`·`4d8a89bb`·`b775a000`): §933 `v2`·§934 `s01` 탐침 파일의 표지 번호만 935 로 바꾼 글이고, 번호를 되돌리면 탐침 스테이지 파일과 바이트째 같습니다. APSL 고지를 지닙니다.
  - 차이 다섯 `06_reconstruction/evidence/sparc-{index,strchr,strrchr,memchr,strncat}.diff`(+3/−1, +3/−1, +2/−1, +8/−14, +1/−0).
  - PROVENANCE 끝 다섯 행(1335 → 1340 줄; 종류 `darwin01`, `strncat` 행에 Sun SCCS 문자열의 출처와 라이선스 판단은 사용자 몫(D242)), MODIFICATIONS 끝 다섯 행(870 → 875 줄), `v183.34/README.md` 46 행 끝 한 문장(61 분할 줄 그대로; 앞 덮어쓰기 경로 글자 없음). DECISIONS 는 고치지 않았습니다.
- **도구**:
  - `stage_sparc.py`(3400 → 3508 줄): `SPARC_C` 다섯(935; 42 항목), `STAGE_930`·`STAGE_930_SHA`·`LIBC*`, `libc_build`·`libc_restore`·`libc_number_back`·`precheck_935`, 선택 사슬 둘의 `PLAN >= 935`, 관문 사슬 `(930, STAGE_930)`, 허용 계획 935, 머리 설명 한 문단. 편집은 먼저 scratch 사본에 적용해 `verify928`·`verify930` 의 도구 셈을 모의했고(`_vtools_sim.out`: 두 셈 참, §930 판 대비 지운 줄은 예정한 다섯), 실제 파일은 그 사본과 바이트째 같습니다(편집 스크립트 `scratch/p935/edit_stage.py`).
  - `test_stage_sparc.py`: `test_libc_restore`·`test_precheck_935` 를 더했습니다(지운 줄 0). 70 시험 모두 통과(`scratch/p935/test_stage_sparc.out`).
  - 새 도구 `m4_sparc_libcadopt.py`(`cmd`·`compare`)와 `test_m4_sparc_libcadopt.py`(6 시험 통과, `scratch/p935/test_libcadopt.out`). §930·§932–§934 도구는 가져다 쓰기만 했습니다.
- **스테이지** `08_build/runs/tools/m3p935-stage`(매니페스트 `f90f31b1…`): 파일 891, `replaced` 67·`added` 9, 사전 검사 3/3. `m3p930-stage` 와는 libc 다섯만 다르고 출처는 SPARC 덮어쓰기입니다.
- **관문** `08_build/artifacts/m3p935/gates/gates.json`(`07f6b684…`): 60 개 모두 참. 새 이름은 `sparc930` 하나(`m3p930-stage` 매니페스트 재현), 그 밖은 §930 과 같습니다(`g1` 은 스테이지 이름만 다름).
- **실기**(`scratch/p935/run935.sh`, 출력 `run935.out`): `m3p935-cc` 462 명령 모두 0, 게시(1157 파일). 지문 앞 = 뒤 = §934 뒤(`999e6571…`). 실행 전 호스트 gnfsd CPU 0.0 %, UDP 2049 Recv-Q 0.
- **판정**(기록 `09_validation/reconstruction/m4-sparc-libc-adopt-20261122.json`, SHA `9f8aec40…`, 두 번 돌려 바이트째 같음): **받아들임**.
  - 226 객체는 `m3p930-cc` 와 짝마다 파일째 같고, 공유 명령 0–449 의 상태·`.err`·`.out` 도 같습니다.
  - libc 여섯(`index`·`strcat`·`strrchr`·`strchr`·`memchr`·`strncat`): 각 탐침 객체와 파일째 같고(§933 `v2`·§932 `k`·§934 `s01`), `-M`·컴파일 로그도 탐침 run 과 같습니다(stderr 0 B). 판정은 다섯이 사유 없는 OBJECT_MATCH, `strncat` 은 `supported (text and __data)`(`__data` 31 B 포함). **SPARC M4 장부를 처음 둠: 받아들임 6(모두 OBJECT_MATCH)**.
  - M5 는 그대로: 221 집계 189/28/2/2, 잔여 다섯 받아들임(§930 기록에서; 객체가 파일째 같음).
- **회귀**(`scratch/p935/regress.py`, 출력 `regress.out`): 86 일 모두 OK. 도구 칸 차이는 `stage_sparc.py` 하나뿐(§932–§934 는 도구 칸까지 같음). 예외 둘도 예측대로: §925 반영 비교는 기록 대비 여섯 잎, §930 출력 대비 문서 해시 네 잎(지금 파일의 해시)만 다르고, §929 비교는 §930 출력과 도구 칸 밖이 같습니다.
- **독립 검증** `scratch/p935/verify935.py`(출력 `verify935.out`) **ALL OK 13 / 13**(07:12–10:50, 3 시간 38 분; 출력 SHA `49d88290…`, 검증기 SHA `79c34ee9…`):
  - 07·덮어쓰기 다섯(스스로 구성, 번호 되돌림 = 탐침 파일)·차이 재생성, 스테이지·관문, 명령 줄(스스로 만듦), run 무결성(복사된 소스 트리 = 스테이지)·지문.
  - 226 짝과 공유 로그, libc 여섯 객체를 스스로 읽어 `__text` 낱말·`strncat` `__data` 31 B 를 원본과 맞댐, 탐침 객체와 파일째 같음·로그 같음, 자체 시험(비트 하나).
  - 기록 재현, 07 문서·D 행, 도구(바뀐 것은 `stage_sparc.py`·그 시험뿐)·시험 출력·회귀 출력, 계획 접두.
  - 앞 검증기: 돌리기 전에 얼린 사본 107(매니페스트 `35326d60…`)이 맞고, `verify934` 를 다시 돌렸습니다(사슬 전체; 반환 1, `FAILURES 8 / 9`). 107 출력 가운데 97 은 검사 줄과 끝 줄이 얼린 것과 같고, `v811` 넷은 스스로 만든 예측(덮어쓰기 61·PROVENANCE 76·MODIFICATIONS 81 줄 더함, 'project text only' BAD 다섯이 파일 차례대로, `SOME BAD 87`)과 같으며, `verify930`–`verify934` 다섯은 예측한 검사만 FAIL(16/18·8/9·9/11·7/9·8/9), `verify924` 는 앞 검증기 줄의 꼬리만 `['811']` 로 다릅니다(예측 `[]` 또는 `['811']`). 새 출력은 `scratch/p935/sweep-after`(107)에 두었습니다.
- **한계**: SPARC 컴파일만 했습니다(링크·부팅 없음). 꼴의 철자(지역 변수 꼴·`sccsid` 이름·`static`·주석)는 바이트가 정하지 못하며, 고른 꼴은 사용자 결정(D239·D242)입니다. `strncat` 의 `__data` 자리는 문자열 자리를 준 것입니다(§934). SPARC 원본의 소스 경로는 알 수 없습니다(STABS 없음; 같은 경로 덮어쓰기는 D240).
- **다음**(제안, 사용자 결정): M4 의 다음 단위를 정합니다(§931 의 후보: 64 비트 도우미 13 등). M5 에는 보류 둘(`kern_prot`·`ip_output`)이 남습니다.
