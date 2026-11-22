# 커널 소스 복원 작업계획 — 보관 §791–795

`02_plan/RECONSTRUCTION_PLAN.md` 의 §791–795(SPARC M0: 재배치 형식과 L1 비교 도구, SDK 사본·도구 지문·ABI 탐침, 컴파일 옵션 측정과 남은 차이 가르기, ObjC 메타데이터)를 절 번호·내용 그대로 옮긴 보관본입니다(2026-11-16, D026 방식, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 본문은 `---` 아래부터입니다.

---

## 791. M0-SPARC-1 — SPARC 재배치 형식과 L1 비교 도구 (코딩 전 계획, 2026-11-09; 07 불변)
사용자 결정 D182("권장안으로 계획을 수립합니다.": S1 SPARC 전용 도구, S2 원본 바이트에서 작성, S3 M3 뒤 M5 먼저, S4 L3 기준 SS-20)에 따릅니다. 이 절은 도구만 다룹니다.

### 791.1 사실
- `macho_obj.relocs` 는 빅엔디언 일반·scattered 항목을 이미 필드로 분해합니다(§411). `reloc_types` 는 cputype 14 에 None 을 돌려주고, `l1_compare.types_of` 가 그것을 거부합니다(`l1_compare.py:40–46`).
- SPARC 형식(`mach-o/sparc/reloc.h`): VANILLA 0, PAIR 1, HI22 2, LO10 3, WDISP22 4, WDISP30 5, SECTDIFF 6, HI22_SECTDIFF 7, LO10_SECTDIFF 8, PB_LA_PTR 9. 머리 주석: 비 VANILLA 는 32 비트 명령에 적용되고 `r_length` 는 long, `r_pcrel` 은 WDISP 둘에만 켜집니다.
- `mach-o/reloc.h` 주석: 나뉜 참조는 항목 뒤에 PAIR 가 따라오고, 명령에 없는 나머지 부분이 PAIR 의 `r_address` 에 있습니다.
- 저장된 탐침 `m0p411-pr1/out/b-sparc.o`: 실기 `otool -arch sparc -rv` 가 `HI22`·`LO10`·`DISP30` 과 `PAIR … other_part = 00007c` 로 출력하고, 우리 파서의 값과 같습니다(이 한 객체의 앞부분을 대조). python 해독: `b-sparc.o` 의 HI22(0x58) 명령 `0x13000000`·PAIR 0x7c 와 LO10(0x5c) 명령 `0xf002607c`·PAIR 0 은 둘 다 V = 0x7c 를 줍니다. `a-sparc.o` 에는 scattered HI22/LO10(0x6c·0x70, `r_value` 0x174)이 있고 PAIR 는 **일반 항목**이며 V = 0x178 입니다(`r_value` 는 더한 값이 없는 기준 주소). 한 HI22 를 여러 LO10 이 함께 쓰는 곳도 있습니다(`a-sparc.o` 0x0·0x4·0xc).
- `l1_compare.evaluate` 는 VANILLA 와 scattered SECTDIFF 식을 가지며, 일반 외부 항목은 형식을 보지 않고 일반 식을 씁니다(`:188` 부근). `compare` 는 바이트 단위로 필드 전체를 가리고, scattered PAIR 만 건너뜁니다. `infer` 는 낱말 전체 차이로 위치를 추정하고 `lit_check` 는 완전한 포인터를 받습니다. SPARC 판은 이 넷을 모두 형식별로 다시 짜야 합니다.
- `b-sparc.o` 는 `.umul` 을 미정의로 참조합니다. §411 의 탐침은 SPARC 를 링크하지 않았으므로(`m0p411-pr1/run.cmd`) 이 run 으로는 **링크 결과와 대조한 적이 없습니다**.

### 791.2 설계(S1: 공유 파일 불변)
- 새 파일만 만듭니다: `10_tools/reconstruction/sparc_reloc.py`(형식 표·필드 추출·기대값 계산), `l1_sparc.py`(비교; `l1_compare` 의 `Image`·문자열 도우미를 가져와 쓰고 `compare` 흐름은 SPARC 판으로 따로 둠), `test_l1_sparc.py`. `macho_obj.py`·`l1_compare.py` 는 고치지 않습니다.
- 값 모형(가설, 탐침으로만 채택):
  - HI22: 참조값 V = (imm22 << 10) | (PAIR.r_address & 0x3ff). LO10: V = ((PAIR.r_address & 0x3fffff) << 10) | (명령 하위 10 비트). 링크 뒤 V′ = V + S(외부) 또는 V + Δ(대상 절). HI22 는 V′ >> 10, LO10 은 V′ & 0x3ff 를 원본 명령의 해당 비트와 비교합니다. HI22 와 LO10 은 각각 따로 판정합니다.
  - scattered HI22/LO10: `r_value` 를 포함하는 절의 Δ 로 V′ = V + Δ 를 계산합니다(`r_value` 를 다시 더하지 않음). PAIR 는 일반·scattered 어느 쪽이든 받되 해독을 맞춥니다.
  - WDISP30/22: D = 부호 확장(field) << 2(바이트). 외부는 D′ = D + S − Δ(P), 지역은 D′ = D + Δ(T) − Δ(P) 이고, 필드에는 (D′ >> 2) & mask 를 기대합니다. Δ(P) 는 명령이 든 절의 이동량입니다. 필드 D 는 이미 원래 위치를 뺀 값입니다(`b-sparc.o` 0x50 에서 D = −0x50). 4 B 정렬과 WDISP22 범위를 확인합니다.
  - 문자열·리터럴 대상: 명령 하나로는 포인터 전체를 알 수 없으므로, 같은 V·같은 대상 절의 HI22 와 LO10 을 짝지어 원본의 두 명령에서 전체 주소를 만들어 내용을 비교합니다. 짝이 없으면 `unverified` 입니다. `infer` 는 VANILLA 항목에서만 위치를 추정합니다.
  - 마스크: HI22 0x3fffff, LO10 0x3ff, WDISP30 0x3fffffff, WDISP22 0x3fffff. 마스크 밖 비트(LO10 의 12..10 포함)는 원본과 그대로 비교합니다. PAIR 항목은 일반·scattered 모두 소비하고, 그 `r_address` 를 절 오프셋으로 쓰지 않습니다.
  - VANILLA 는 일반 식 그대로입니다. `SECTDIFF`·`HI22_SECTDIFF`·`LO10_SECTDIFF`·`PB_LA_PTR` 은 탐침에서 나와 식이 확인되기 전에는 계산하지 않고 `unverified` 로 냅니다. 항목은 형식을 먼저 판별합니다(외부 항목에도). PAIR 가 없거나 잘못되었거나 떨어져 있으면 오류입니다.
- 결과 JSON 은 `l1_compare` 와 같은 꼴(`object_verdict`, `sections`)로 합니다. 재배치 없는 PC 상대 분기는 바이트 비교로 같아야 합니다.

### 791.3 탐침 run(새 ID `m0p791-pr1`, 수집; 소스 `scratch/p791/src/`)
- `a.c`·`b.c`(§411 과 같음), 새 `d.c`(큰 오프셋의 전역 배열·구조체 필드 `&x[n]`, 함수 포인터 표, `switch` 점프 표, 부동소수 리터럴, 같은 문자열의 중복, 낮은 10 비트에서 올림이 생기는 오프셋), 새 `c.s`(지연 슬롯 포함 `call`, `ba` 로 외부 기호 분기(WDISP22)와 뒤로 가는 분기, `sethi`·`or` 의 기호+오프셋, 지역 기호+오프셋으로 scattered 유도, 절대 기호 참조, 링크용 `.umul` 정의), 새 `e.m`(ObjC: `__OBJC` 절의 재배치).
- 명령: 각 파일 `-arch sparc -static -O2 -c`, 같은 C 를 `-static -g -O2` 로 한 벌 더, `ld -arch sparc -static -e _kr_a -o stage/probe-sparc.out …`. 나온 재배치의 형식·폭·pcrel·extern·scattered 조합을 python 으로 세어 기록하고, 나오지 않은 조합은 "미검증" 으로 남깁니다. 모든 미정의 기호를 탐침 안에서 정의합니다.

### 791.4 관문(미리 정함; 어긋나면 멈추고 원인을 찾음)
1. 해독: 탐침 객체 전부와 실기 `/lib/libcc.a` 의 SPARC 구성원에 대해 우리 해독이 실기 `otool -arch sparc -r`·`-rv`(gcds 로 읽기만; 기호 번호는 `-r`)와 항목별로 같음.
2. 의미: 각 탐침 객체를 링크 결과와 비교해 `OBJECT_MATCH`, 미검증 0(`SECTDIFF` 계열이 나오지 않으면 그 사실을 기록).
3. 음성 시험(모두 미리 정한 결과가 나와야 함; 조작 결과는 DIFF/NOT_MATCH): 명령의 마스크 밖 비트와 재배치 없는 낱말, HI22 필드, LO10 필드(0x3ff 안), LO10 의 12..10 비트, WDISP30 필드, WDISP22 필드, `__data` VANILLA 필드, 대상 절을 옮긴 링크 결과, 외부 기호 값 변경. 같은 참조의 HI22 와 LO10 을 각각 따로 조작합니다. 객체의 PAIR 는 결과가 달라지는 경우(HI22 의 하위 비트로 올림이 바뀜, LO10 의 PAIR 는 명령의 비트를 정하지 않으므로 해당 없음)만 조작합니다. 구조 오류(PAIR 없음·잘못됨·떨어져 있음), 다른 cputype·바이트 순서, 지원하지 않는 형식은 명시 거부 또는 `unverified` 여야 합니다.
4. 회귀: `macho_obj.py`·`l1_compare.py` SHA-256 불변, `test_l1_m68k.py` 통과(기존 출력과 같음).
5. 원본: `l1_sparc.Image` 로 `03_original/sparc/binaries/mach_kernel` 을 읽어 cputype 14·빅엔디언·절 26·절 정의 외부 기호 4,436 을 얻음.
6. x86 영향: `07`·`stage_*`·공유 도구를 바꾸지 않으므로 x86 재빌드는 하지 않습니다.

### 791.5 기록·하지 않는 것
- 기록 `09_validation/reconstruction/m0-tools-sparc-p791-20261109.json`, 결과 절. 표준 문서 12 절에 한 줄.
- 이번에 하지 않음: `objc_meta`·L2 도구의 SPARC 확장(§790 의 M0 에 있음), ABI 탐침(M0-3), 컴파일러 동일성(M0-2), SDK 사본. 각각 다음 계획으로 둡니다. 커밋하지 않습니다.

#### 791.6 codex 검토 판정표(작업 `kq0th06o3`)
내가 틀렸던 것(먼저): ① scattered HI22/LO10 의 식을 적지 않았습니다. ② "PAIR 를 바꾼 객체" 는 일반적인 음성 시험이 될 수 없습니다. LO10 의 PAIR 는 링크 뒤 하위 10 비트를 정하지 않습니다. ③ 복사할 `compare` 의 한계(`infer`·`lit_check`·PAIR 건너뛰기)를 적지 않았습니다. ④ 문자열 참조는 명령 하나로 포인터를 알 수 없습니다. ⑤ "링크한 적 없음" 은 §411 의 run 으로 범위를 좁혀야 합니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 형식 번호·주석 | `sparc/reloc.h` 열람 | ✅ |
| `evaluate` 의 일반 외부 경로가 형식을 안 봄, SECTDIFF 있음 | `l1_compare.py:173–232` 열람 | ✅ 정정 |
| `b-sparc.o` 값(0x5c `0xf002607c`, 0x58 PAIR 0x7c, V 0x7c) | 내 python 해독 | ✅ |
| scattered 0x6c·0x70, 일반 PAIR, `r_value` 0x174, V 0x178 | 내 python 해독 | ✅ 식 추가(값은 탐침으로 판정) |
| WDISP 필드는 원래 PC 를 뺀 값 | 내 python: 0x50 에서 D = −80, 0x164 에서 D = −356 | ✅ 식 명시(탐침으로 판정) |
| LO10 PAIR 는 상위 22 비트, 마스크 0x3fffff | PAIR 뜻은 `mach-o/reloc.h:54` 와 해독 값; 상위 비트가 0 아닌 경우는 재현 안 함 | ⚖️ 탐침으로 판정(올림 사례 추가) |
| cctools `sparc_reloc.c` 등 외부 URL 인용 | 열람 안 함; 저장소에 cctools 없음(`find`) | ⏭️ 문서에 옮기지 않음 |
| `infer`·`lit_check`·`compare` 의 가정 | `l1_compare.py:104–107`, `:133–140`, `:235–262`, `:345–352` 열람 | ✅ 설계 반영 |
| `Image` 는 그대로 쓸 수 있음(cputype 14) | 코드 열람; 실제 읽기는 관문 5 | ⚖️ 관문으로 |
| `libcc.a` 형식 분포(PAIR 113 등) | 재현 안 함; 수치는 문서에 옮기지 않음 | ⏭️ |
| 부동소수·중복 문자열·ObjC 탐침 추가 | 탐침 범위 보강 | ✅ 반영 |
| `-rv` 는 PAIR 의 기호 번호를 가림, `-r` 도 볼 것 | `otool -rv` 출력 열람(이번 세션) | ✅ 반영 |
| PAIR 조작은 항상 DIFF 가 아님 | 논리 확인(V′ 하위 10 비트는 PAIR 상위 비트와 무관) | ✅ 관문 고침 |
| 실기가 응답 없음 | 내 `gcds next 'echo up'` 은 응답함(codex 쪽 샌드박스 제약) | ❌ 사실 아님 |

### 791.7 결과 (2026-11-09; 07 불변, 커밋 안 함)
- 새 파일: `10_tools/reconstruction/sparc_reloc.py`, `l1_sparc.py`, `test_l1_sparc.py`. `macho_obj.py`·`l1_compare.py` 는 바뀌지 않았고(`git diff` 없음), `test_l1_m68k.py` 는 10/10 입니다.
- 탐침: 첫 run `m0p791-pr1` 은 어셈블리 첫 줄의 주석 문자 `|` 때문에 실패했습니다(SPARC 어셈블러의 주석은 `!`). 새 ID `m0p791-pr2`(수집)에서 명령 11 개가 모두 종료 0 입니다.
- **791.2 의 값 모형은 고칠 것 없이 링크 결과와 맞았습니다.** 탐침 객체 10 쌍 모두 `OBJECT_MATCH` 이고 미검증 0 입니다(ObjC `e.o` 는 `__OBJC` 절을 이미지의 같은 이름 절 주소로 놓은 경우). `d.o` 의 문자열·리터럴 참조 8 개는 내용으로 확인했습니다.
- 해독: 탐침 객체 전부와 `libcc.a` SPARC 구성원 46 개(항목 285)가 실기 `otool -arch sparc -r`·`-rv` 와 항목별로 같습니다. 로컬 `libcc.a` 는 실기 `/lib/libcc.a` 와 SHA-256 이 같습니다.
- 음성 시험 13 가지와 거부 시험 4 가지가 모두 기대대로이고, 원본 SPARC 커널을 읽어 cputype 14·빅엔디언·절 26·절 정의 외부 기호 4,436 을 얻었습니다. 전체 48/48, 기록 `09_validation/reconstruction/m0-tools-sparc-p791-20261109.json`.
- 탐침에서 나오지 않아 **미검증**인 형식: `SECTDIFF`·`HI22_SECTDIFF`·`LO10_SECTDIFF`·`PB_LA_PTR`, pc 상대 VANILLA, 지역 `R_ABS`. 도구는 이들을 `unverified` 로 내므로 `OBJECT_MATCH` 가 되지 않습니다. 실제 커널 객체에서 나오면 그때 식을 확인합니다.
- `__OBJC` 절 배치는 아직 도구가 스스로 정하지 못합니다(`objc_meta` 확장은 다음 계획).

## 792. M0-SPARC-2 — SDK 사본, 도구 지문, ABI 탐침 (코딩 전 계획, 2026-11-12; 07 불변)
사용자 지시: "컴파일러는 맞습니다." / "컴파일러는 같으나 컴파일러의 option 체크는 해봐야 합니다. 이전의 m68k 도 intel 과 compile 옵션이 달랐기 때문이죠." / "시작하세요."

### 792.0 §790 고침
§790.3 의 M0 에 있던 "1997 컴파일러 동일성 측정(M0-2)" 은 사용자 전제로 하지 않습니다. 실기 `cc-744.13 -arch sparc` 를 원본 빌드의 컴파일러로 전제하고, 대신 **컴파일 옵션 측정**을 반드시 합니다(§793 에서 계획). 객체가 맞지 않을 때 컴파일러 탓으로 돌리지 않습니다.

### 792.1 사실(실기 `ls`·python, 읽기 전용)
- 실기 SDK 의 SPARC 디렉터리: `architecture/sparc` 5, `ansi/sparc` 7, `bsd/sparc` 12, `bsd/rpc/sparc` 1, `kernserv/sparc` 2, `mach/sparc` 9 — m68k 와 같은 여섯 디렉터리 36 파일, 여기에 `driverkit/sparc` 3(ObjC·DriverKit 단계용)을 더해 39 파일. 이 밖에 `bsd/dev/sparc` 6 파일이 미러에 있으며(`event.h` 등, `bsd/dev/machine/event.h:11` 의 `ARCH_INCLUDE` 대상) 그것을 쓰는 단계에서 더합니다. `mach-o/sparc` 1 은 재배치 머리이고 이미 미러에 있습니다(`01_resources/local_mirrors`). `objc/sparc` 은 없습니다.
- m68k 선례: §413 이 SDK m68k 머리 42 개를 실기에서 `cat` 으로 `08_build/artifacts/m0p413/sdk-m68k/` 에 복사하고 실기 `krsha256` 과 호스트 SHA 를 대조했습니다(D017: SDK 사본은 로컬 전용). `cp -p` 는 빈 파일을 만들 수 있어 쓰지 않습니다.
- §412(m68k ABI 탐침): 옵션 묶음 D(기본 `-c`, `-dynamic -fPIC`), O(`-static -fwritable-strings -traditional-cpp -nostdinc -O3 -fno-omit-frame-pointer`), G(O + `-g`), H(G − `-nostdinc`, 머리가 필요한 탐침), W(O − `-fwritable-strings`, 문자열 탐침) 와 탐침 소스(`probes/c_layout.c`·`c_codegen.c`·`c_abi.c`·`c_call.c`·`c_vararg.c`·`c_iasm.c`·`c_str.c`·`objc_probe.m`·`mig_probe.defs`·`asm_pp_m68k.s`), 검사 도구 `m0_abi_probe.py`(m68k 고정; `m68k` 가 든 줄 59).
- `kr_run` 은 `/lib/sparc/*` 를 해시하지 않습니다. 기준 해시는 `09_validation/reconstruction/m0-toolchain-cross-20261009.json` 이며 `/lib/sparc/*`·`/bin/cc`·`/bin/as`·`/bin/ld`·`/usr/bin/mig`·`/usr/lib/migcom`·`/lib/i386/*` 가 있고 `/bin/otool` 은 없습니다(python). capstone 4.0.2 는 SPARC 를 풉니다(python 확인).

### 792.2 SDK 사본과 도구 지문(실기 읽기, 저장소 무시 대상에 씀)
1. 39 개 파일(+ `bsd/dev/sparc` 6 개는 이번에 함께 복사해 두되 탐침에는 쓰지 않음)을 실기에서 `cat` 으로 `08_build/artifacts/m0p792/sdk-sparc/<dir>/sparc/<file>` 에 복사하고, 실기 `krsha256` 목록 `sdk-sparc.target-sha.txt` 와 호스트 SHA 가 모두 같아야 합니다.
2. 도구 지문: `/lib/sparc/{as,cc1obj,cc1objplus,cc1plus,cpp,cpp-precomp,specs}`, `/lib/i386/{as,cc1obj,cpp,cpp-precomp,specs}`(i386 대조용), `/bin/cc`·`/bin/as`·`/bin/ld`·`/usr/bin/mig`·`/usr/lib/migcom`·`/bin/otool` 을 run 전후에 `krsha256` 으로 읽어 §409 기록과 같고(`/bin/otool` 은 기록이 없어 전후만) 전후가 같아야 합니다.

### 792.3 ABI 탐침(새 ID `m0p792-abi1`·`m0p792-abi2`, 같은 입력; 수집)
- 탐침 소스: 기존 C·ObjC·MIG 탐침은 그대로 다시 씁니다. 새로 쓰는 것(프로젝트 작성): `probes/asm_pp_sparc.s`(`!` 주석, `#define` 값이 명령·자료에 반영되는지, 함수 주소 자료, 지연 슬롯이 있는 외부 `call`, `%hi`/`%lo` 참조, 비잎 함수의 `save` 와 `ret; restore`, 합성 명령 몇 개 — `set` 처럼 여러 명령으로 펼쳐질 수 있는 것은 지연 슬롯에 두지 않고, 소스 줄 수를 기계 명령 수와 비교하지 않음), `probes/c_iasm_sparc.c`(일반 산술·적재·저장으로 레지스터 입출력, 메모리 피연산자, 일치 제약 `"0"`, 즉시값, `volatile`, `"cc"`·`"memory"`; NeXT SPARC 커널이 실제로 쓴 제약자라는 근거는 없음). `c_iasm.c`(m68k)·`asm_probe.s`(i386)는 쓰지 않습니다.
- 명령: §412 와 같은 옵션 묶음 D·O·G·H·W 를 `-arch sparc` 로(측정용 대조군이며 SPARC 커널의 최종 옵션이라는 뜻이 아님; 최종 옵션은 §793 에서 정하고, 그것이 ABI 관찰을 바꾸면 해당 탐침을 다시 확인); O 묶음 C 탐침의 `-S`; MIG 는 `mig -arch sparc` 로 생성해 H 로 컴파일. i386 대조는 `c_layout`(O) 하나(§11.2 기록과 같아야 함).
- 검사 도구: 새 `10_tools/reconstruction/m0_abi_sparc.py`(D182: `m0_abi_probe.py` 를 고치지 않고 SPARC 판을 따로 둠). 기록 `09_validation/reconstruction/m0-abi-sparc-20261112.json`.

### 792.4 검사(미리 정함)
- a 결정성: 두 run 의 입력·명령·산출물 집합이 같고, `run.json`·`_log` 를 뺀 산출물 해시가 같음. `_log` 의 컴파일러 진단은 따로 검사합니다(`-v` 줄 말고 비어 있어야 함).
- b 해독: 모든 객체의 재배치를 실기 `otool -arch sparc -r`·`-rv` 와 대조합니다(§791 의 방식). `check_macho_obj`(llvm)는 SPARC 의 PAIR 표기 차이 때문에 관문으로 쓰지 않습니다(§411 기록, 이번 codex 재현 22 건). 절 이름·크기·주소는 `macho_obj` 로 기록.
- c 배치: `_kr_layout`·`_kr_abi` 표와 값 인스턴스를 `macho_obj` 와 `llvm-objdump --full-contents` 의 16 진 출력에서 따로 읽어 같고, 표 범위에 재배치 0, D·O·G 세 벌이 같음, i386 대조가 §11.2 와 같음. 비트필드 위치·구조체 안 `double` 오프셋·`long double` 해석은 m68k 판을 복사하지 않고 SPARC 값으로 새로 풉니다.
- d 역어셈블: 컴파일러 `-S` 를 기준으로 실기 `otool -tv` 와 capstone 의 명령 수·주소를 대조하고 불일치를 기록. 관찰(모두 `-S` 줄 인용, 예상값과 실제를 따로 적음): `char` 부호, 비트필드, 구조체 안 `double` 정렬, `long double` 표현, 인자 `%o0`–`%o5` 와 스택 슬롯, `long long` 인자·반환의 낱말 순서와 레지스터/스택 경계, `float` 인자 승격(원형 있음/없음·가변 인자 구분), 반환 `%o0`·`%f0`, 구조체 반환(숨은 포인터와 `call` 의 지연 슬롯 다음 `unimp` 낱말 유무), 보존 레지스터, 잎 함수(프레임 없음), 최소 프레임(SDK `asm_linkage.h` 로 계산한 예상 64·68·92·96 B 와 비교), 가변 인자(`__builtin_saveregs`). `.mul`·`.div`·`.stret*` 는 나오는지만 기록하고 요구하지 않습니다.
- e ObjC: SPARC `objc_probe.o` 의 절 이름 집합과 크기(관찰).
- f `.s` 전처리 값과 재배치.
- g MIG: `-arch sparc` 와 `-arch i386` 생성물의 줄 차이(관찰), SPARC 생성물이 H 로 컴파일됨.
- h 정해 둔 기호·관찰이 모두 있음. i 도구 지문 전후 같음.
- 모든 RUN 종료 0·게시. 중단 조건은 a·b·c·f·h·i 와 RUN 실패입니다. d 의 역어셈블러 사이 차이, e·g 의 차이는 기록만 합니다.

### 792.5 하지 않는 것
- 컴파일 옵션 측정(§793: §413·§414 처럼 머리 의존이 적은 공통부 표본을 SPARC SDK 머리로 스테이징해 옵션 변형별로 `l1_sparc` 비교. 07 의 `machdep/machine/*.h` 는 SPARC 에서 `#error` 이고(`mach_param.h:34` 등) `stage_headers.py` 는 i386 경로 고정이므로, 거른 머리·제외 목록을 표본 선정 근거로 남김), `objc_meta`·L2 도구(§794)는 다음 절입니다. 07·공유 도구·기존 탐침 파일은 바꾸지 않습니다. 커밋하지 않습니다.

#### 792.6 codex 검토 판정표(작업 `kfycwxfpr`)
내가 틀렸던 것(먼저): ① 지문 대상에서 i386 대조에 쓰는 `/lib/i386/*` 를 뺐습니다. ② 배치 표를 `macho_obj` 하나로만 읽도록 적어 §412 보다 약했습니다. ③ ABI 관찰 목록에서 비트필드·`char` 부호·`long long` 경계·`float` 승격 구분 등이 빠졌습니다. ④ 중단 조건과 기록만 하는 관찰을 나누지 않았습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| §412 옵션·탐침 목록, SDK 42 개 | §412 와 `m0p412-abi1/run.cmd` 열람(옵션 줄 수 python) | ✅ |
| `m68k` 59 는 줄 수 | `grep -c` 는 줄 수 | ✅ 문구 정정 |
| 기준 기록에 `/bin/ld` 있음, `/bin/otool` 없음 | python 키 확인 | ✅ |
| `/lib/i386/*` 지문 보충 | §412 선례 | ✅ |
| 여섯 디렉터리 36 + DriverKit 3, `bsd/dev/sparc` 6 | 실기 `ls` 수(5·7·12·1·2·9·3), 미러 `ls bsd/dev/sparc` 6 개, `event.h:11` 열람 | ✅ |
| 내부 머리 `features.h:29` 가 SPARC 에서 `#error` | 그 경로 없음; 실제로는 `07_kernel/src/machdep/machine/mach_param.h:34` 등이 `#error` | ⚖️ 사실은 맞고 인용은 틀림 |
| 기존 C·ObjC·MIG 탐침 재사용 가능, `c_iasm.c`·`asm_probe.s` 는 아키텍처 전용 | `c_iasm.c:10` 등 열람 | ✅ |
| `asm_pp_sparc.s`·`c_iasm_sparc.c` 내용 | 설계 보강 | ✅ |
| O/G 는 측정용 대조군 | 논리 | ✅ 문구 추가 |
| D 는 기본 `-O2 -dynamic -fPIC` | `m0p409-xc1/run.cmd:3` 에 `-O2` 를 명시했음; 로그의 `-O2` 는 그 명시 값 | ❌ 기본 최적화라는 근거 아님 |
| SDK 프레임 값 64·68·92·96 | 재현은 탐침에서; 문서에는 "예상값" 으로만 | ⚖️ |
| `unimp` 는 지연 슬롯 다음 | 관찰 항목으로 둠(탐침이 판정) | ⚖️ |
| 배치 표를 독립 출력으로 대조 | `llvm-objdump --full-contents` 가 SPARC Mach-O 절을 16 진으로 출력함(이번 세션 `a.o` 로 확인) | ✅ 반영 |
| `check_macho_obj` 는 SPARC 관문 불가 | §411 기록(SPARC 28/46) | ✅ |
| 결정성은 입력·명령 집합도, `_log` 진단은 따로 | 설계 보강 | ✅ |

### 792.7 결과 (2026-11-12; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m0-abi-sparc-20261112.json`)
- SDK 사본: 실기 SPARC 머리 45 개(여섯 디렉터리 36, `driverkit/sparc` 3, `bsd/dev/sparc` 6)를 `cat` 으로 `08_build/artifacts/m0p792/sdk-sparc/` 에 복사했고, 실기 `krsha256` 과 호스트 SHA 가 45/45 같습니다(로컬 미러와도 같음). 한 줄이 너무 길어 gcds 가 거부해(`command line too long`) 해시는 8 개씩 나눠 읽었습니다.
- 도구 지문 18 경로: run 전후가 같고, `/bin/otool` 말고는 §409 기록과 같습니다(`/bin/otool` 은 기록 없음).
- run `m0p792-abi1`·`m0p792-abi2`(수집): 명령 39 개 모두 종료 0, 진단은 `-v` 실행 한 줄뿐. 새 탐침 `probes/asm_pp_sparc.s`·`probes/c_iasm_sparc.c`, 검사 도구 `10_tools/reconstruction/m0_abi_sparc.py`.
- 관문 a·b·c·f·h·i 와 관찰이 모두 통과입니다.
  - a: 산출물 43 개가 두 run 에서 같고 명령·소스 입력이 같습니다. **처음 정의한 검사가 틀렸습니다**: 입력 목록의 `run.cmd`·`run.sh` 해시까지 비교했는데 이 둘은 첫 줄에 run ID 가 있어 반드시 다릅니다. 소스 입력과 머리줄을 뺀 명령의 비교로 고쳤습니다.
  - b: SPARC 객체 26 개의 재배치가 실기 `otool -r`·`-rv` 와 같습니다. 기본 옵션(D, `-dynamic -fPIC`) 객체에는 `SECTDIFF`·`HI22_SECTDIFF`·`LO10_SECTDIFF` 가 나왔고(`__text`·`__picsymbol_stub`), `otool -rv` 는 이를 `SECTDIFF`·`HI22DIFF`·`LO10DIFF` 로 출력합니다. `-static` 객체(O·G·H·W)에는 나오지 않았습니다.
  - c: 표 두 개와 값 인스턴스를 `macho_obj` 와 `llvm-objdump` 로 따로 읽어 같고, 표 범위 재배치 0, D·O·G 세 벌이 같고, i386 대조가 §11.2 와 같습니다. **실행 전에 고정한 예측(`scratch/p792/predictions.json`)이 모두 맞았습니다.**
  - f: `.s` 에 C 전처리가 적용됩니다(`add %i0,5,%o0`, 자료 첫 낱말 5). h: 정해 둔 기호가 모두 있습니다. 관찰 57 건이 인용한 줄에 있고, 인용한 수 8 개를 python 으로 확인했습니다.
- `cc-744.13 -arch sparc` ABI 측정값(m68k 와 다른 것 위주):
  - 자료: 빅엔디언, 자연 정렬(`int` 4·`double`·`long long` 8), `char` 부호 있음, `long double` = 8 B(IEEE double, 정렬 8), `enum` 4 B. 비트필드는 최상위 비트부터이고 선언 단위를 넘지 않습니다(12 비트 셋 → 셋째가 비트 32, m68k 는 24). `int :0` 은 다음 `int` 경계(비트 32, m68k 는 16). `{char;double}` 의 `double` 은 바이트 8(m68k 2).
  - 인자: `%o0`–`%o5`, 일곱째부터 `[%sp+92]`. `double` 은 정수 레지스터 쌍(8 B 정렬 없이 `%o1:%o2` 도 씀), 원형 있는 `float` 은 단정밀 비트, 원형 없는·가변 인자 `float` 은 `double` 로 승격. `long long` 은 상위 낱말 먼저. **구조체 인자는 크기와 상관없이 호출자가 만든 복사본의 주소**입니다.
  - 반환: 정수 `%o0`(`%i0`), `float`·`double` 은 `%f0`, `long long` 은 `%o0:%o1`. `struct{char}`·`struct{int}` 는 `%o0`. 8 B 이상 구조체는 호출자가 `[%sp+64]` 에 버퍼 주소를 두고 지연 슬롯 다음에 `unimp 크기` 낱말을 두며, 피호출자는 `[%fp+64]` 에서 읽고 `jmp %i7+12` 로 돌아갑니다.
  - 프레임: `-fno-omit-frame-pointer` 에서 지역 변수가 없어도 `save %sp,-104,%sp`(SDK 로 계산한 최소 96 과 다름; 원인은 이번에 가르지 않음). 호출을 건너는 값은 `%l` 레지스터, 부동소수 값은 프레임에 저장(피호출자 보존 FP 레지스터 없음).
  - 보조 루틴: 정수 곱셈 `.umul`, 나눗셈·나머지 `.div`·`.rem`·`.udiv`·`.urem`, 64 비트는 `__muldi3`·`__divdi3`·`__umoddi3`·`__ashldi3`·`__floatdidf`·`__fixdfdi` 를 부릅니다. 원본 커널 `__text` 의 `.div` 계열은 이 호출 대상입니다.
  - `-fwritable-strings` 이면 문자열이 `.data` 에 8 B 정렬로 놓이고 같은 문자열도 합쳐지지 않습니다. `switch` 의 점프 표는 `__text` 안에 절대 주소 낱말로 놓입니다(`_kr_switch` 7 칸).
- e ObjC: SPARC H `objc_probe.o` 의 절 21 개 이름 집합이 §412 의 i386 H 와 같습니다. 크기·정렬이 다른 절은 `__text`(96·91 B)와 이름 문자열 절 셋(SPARC 정렬 2^3, i386 2^0)입니다. g MIG: `-arch sparc` 와 `-arch i386` 생성물이 줄 단위로 같습니다.
- 역어셈블: 함수 54 개 가운데 `-S` 와 `otool` 의 명령 수가 다른 것은 `_kr_switch` 하나이고 차이 7 은 점프 표입니다. capstone 4.0.2 는 `std`(예 `f03fbff0`)에서 멈추므로(10 함수) SPARC 판정에는 쓰지 않고 `otool` 을 기준으로 합니다.
- 이 측정은 탐침과 옵션 D·O·G·H·W 에 대한 것이며, SPARC 커널의 최종 옵션은 §793 에서 정합니다.

## 793. M0-SPARC-3 — 컴파일 옵션 측정 (코딩 전 계획, 2026-11-12; 07·공유 도구 불변)
사용자 지시: "컴파일러는 같으나 컴파일러의 option 체크는 해봐야 합니다. 이전의 m68k 도 intel 과 compile 옵션이 달랐기 때문이죠." 방법은 m68k 의 §413(거르기·전처리·컴파일)과 §414(옵션 격자)를 SPARC 에 옮긴 것입니다.

### 793.1 사실(python·열람)
- §413·§414 의 입력이 남아 있습니다: §409 기록 `09_validation/reconstruction/m0-i386-18334-l1-20261009.json`(x86 402 객체의 1997 i386 조각 비교), 스테이지 `08_build/runs/tools/s6l4-g1a-stage`(+manifest), 그 run `08_build/runs/s6l4-g1a`(컴파일 줄과 `-M` 의존 목록).
- m68k 결과: 46 객체에서 `-O2` 와 `-fwritable-strings` 없음이 후보(§414.3). x86 G1 의 컴파일 줄 312 개 가운데 `-fwritable-strings` 가 있는 것 300, `-g -O3 -fno-omit-frame-pointer` 가 있는 것 295 이고, `-O2`·`-O4`·`-funroll-all-loops` 를 쓰는 줄도 있습니다(python). 01_resources 에 SPARC 용 `Makefile`·`MASTER` 는 없습니다(Darwin 은 i386·ppc 뿐).
- SPARC SDK 사본(§792)은 m68k 와 같은 여섯 디렉터리 36 파일 + `driverkit/sparc` 3 + `bsd/dev/sparc` 6 입니다.
- `m0_m68k_l1.py`·`m0_m68k_cause.py` 는 m68k(경로·이미지·`l1_compare`·m68k 마스크)에 고정되어 있습니다.

### 793.2 방법(새 도구 `10_tools/reconstruction/m0_sparc_opt.py`; D182 대로 m68k 도구는 고치지 않고 필요한 함수만 SPARC 판으로 옮김)
1. stage: `s6l4-g1a-stage`(manifest 대조)를 `08_build/runs/tools/m0p793-stage` 로 복사하고, SDK SPARC 머리 가운데 m68k 와 같은 여섯 영역(`architecture`·`ansi`·`bsd`·`bsd/rpc`·`kernserv`·`mach`) 36 개를 i386 짝 자리(`…/sparc/`)에 더합니다. 이미 있는 파일은 바꾸지 않습니다(같은 이름이면 SHA 가 같을 때만). `driverkit`·`bsd/dev` 는 이번에 넣지 않고 그 사실을 기록합니다.
2. select: §413 과 같은 거르기에 **빌드 묶음 G1(`s6l4-g1a`) 한정**을 더합니다(다른 묶음의 `RUNIN` 객체 `except`·`objc_zone` 은 G1 의 명령·스테이지에 없음) — 등급 A·비 ObjC·x86 자체 시험과 1997 i386 조각 모두 OBJECT_MATCH, `__TEXT,__text` 외부 기호가 모두 SPARC 원본 기호표에 있음, `.c`, 소스가 `i386/` 밖, `-M` 목록의 i386 머리가 모두 SDK 사본이고 SDK SPARC 짝이 있음. 단계별 수를 기록합니다. 대상마다 `-g -O3 -fno-omit-frame-pointer` 가 정확히 한 번 있어야 합니다.
3. 전처리 run(새 ID `m0p793-pp1`): 대상마다 `-arch i386 -E` 와 `-arch sparc -E`(x86 줄에서 `-arch`·`-c`·`-o` 만 바꿈). ppcheck(§413 의 분류)와 §414 의 조건부 구조 차이 분류(`.i` 줄 표시 기준)를 기록합니다. 판정 근거는 아니고 해석용입니다. 실패하면 로그로 원인을 적고 그 객체를 빼서 새 ID 로 다시 합니다.
4. 옵션 격자 run(새 ID `m0p793-fg1`): 대상마다 x86 줄의 `-g -O3 -fno-omit-frame-pointer` 만 바꾼 변형 12 개(§414 와 같음): V0 그대로, V1 `-g -O2`, V2 `-g -O2 -fno-omit-frame-pointer`, V3 `-g -O3`, V4 `-g -O`, V5 `-O3`, V6 `-O2`, V7 V0 + `-fno-builtin`, V8 `-O3 -fno-omit-frame-pointer`, V9 `-O2 -fno-omit-frame-pointer`, V10 = V1 − `-fwritable-strings`, V11 = V0 − `-fwritable-strings`. 처음부터 `-fwritable-strings` 가 없는 줄(G1 의 4 개)은 빼지 않고, 그 객체의 V10 = V1, V11 = V0 이 같은 명령임을 표시합니다. 결정성 run `m0p793-fg2`: V0·V10 을 다시 돌리고, 결과에서 고를 변형이 그 밖이면 그것도 같은 방법으로 다시 돌립니다. 이 격자는 상속된 질문(최적화·디버그·프레임·문자열)을 보는 것이며 SPARC 옵션 전체를 다 본다는 뜻은 아닙니다.
5. 비교(호스트 python): 변형·객체마다 `l1_sparc` 를 SPARC 원본(`03_original/sparc/binaries/mach_kernel`)과 `--place-from-image` 로 돌리고, 외부 기호 구간마다 재배치 필드를 **비트 단위**로 가린 대조(구간 길이 같음 포함)를 합니다: VANILLA 는 필드 전체, 명령 재배치는 `sparc_reloc.MASK`(연산 부호·레지스터 비트는 비교), PAIR 는 `R.entries()` 로 소비하고 자리로 쓰지 않음, 지원하지 않는 형식이 있는 구간은 같음으로 세지 않고 따로 셈. 구간 대조는 점프 표 대상·리터럴 내용을 확인하지 않는 진단입니다. 집계: 변형별 OBJECT_MATCH 수, 함수 MATCH·MATCH_UNVERIFIED·DIFF 수와 바이트, `__text` 미배치 객체(기호 델타가 하나가 아님), 구간 같음 수; 함수마다 같음이 되는 변형 집합. 컴파일러 진단은 변형 사이와 x86 컴파일과 비교합니다.
6. 도구 지문: `/lib/sparc/*`·`/lib/i386/*`·`/bin/cc` 등을 run 전후(§792 와 같은 18 경로).

### 793.3 해석 규칙(미리 정함)
- 엄격 집합(함수 MATCH)과 구간 집합(가림 같음 + 길이 같음)에 **따로** 적용합니다: V0 에서 같던 것을 그 집합에서 하나도 잃지 않고 더 얻는 변형을 그 집합의 "SPARC 옵션 후보" 로 적습니다(원래 빌드 옵션의 증명이 아님). 두 집합의 결론이 갈리면 둘 다 적고 결론을 내리지 않습니다. V10 대 V1, V11 대 V0 도 같은 규칙으로 봅니다.
- `-g`·`-fno-omit-frame-pointer` 가 SPARC `__TEXT` 를 바꾸는지는 측정으로 정합니다(m68k 결과를 옮기지 않음).
- 남은 차이는 원인(머리·구성 값, 원 소스 판 183.34 ↔ 183.34.4, 미분리)을 가르지 않습니다. 원인 분류는 결과를 본 뒤 다음 계획으로 하며, m68k 의 명령 정규화는 지연 슬롯·취소 분기 때문에 그대로 옮기지 않습니다. ABI 에 영향을 주는 옵션이 후보가 되면 §792 탐침을 그 옵션으로 다시 확인합니다.
- 대상은 강하게 고른 일부이므로 커널 전체로 일반화하지 않습니다.

### 793.4 관문(어긋나면 멈추고 원인을 찾음)
stage 의 manifest·디스크·SDK 해시 일치, 모든 RUN 종료 0·게시, 결정성(fg2 = fg1 의 V0·V10), 도구 지문 전후 같음. 비교 단계의 미검증 재배치 형식(`SECTDIFF` 계열 등)이 나오면 따로 셉니다.

### 793.5 하지 않는 것
07·x86 표·공유 도구·m68k 도구를 바꾸지 않습니다. 커밋하지 않습니다.

#### 793.6 codex 검토 판정표(작업 `kal2nc73b`)
내가 틀렸던 것(먼저): ① 다른 빌드 묶음(G4 의 `RUNIN`)을 거르지 않아 m68k 의 거르기를 그대로 옮기면 도구가 멈춥니다. ② x86 줄이 모두 `-fwritable-strings` 를 쓴다고 적었으나 G1 에서 12 줄은 없고, 대상 가운데 4 개는 처음부터 없습니다. ③ 구간 대조의 가림을 바이트 단위로 두면 SPARC 명령의 연산 부호·레지스터까지 가립니다. ④ `-g`·`-fno-omit-frame-pointer` 가 코드를 안 바꾼다고 미리 적었습니다(측정할 일).

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| s6l4 재사용은 타당, s6ln 과 대상 G1 객체가 같음 | 재현 안 함; 계획은 s6l4 그대로 | ⏭️ |
| 거르기 수 402 → … → 54, G1 한정 53 | 재현은 도구의 `select` 출력으로(구현 때) | ⚖️ 실행으로 판정 |
| `except`·`objc_zone` 은 G4 `RUNIN` | `s6l4-g4a/run.cmd:8–9`·`:23`·`:37` 열람 | ✅ G1 한정 추가 |
| SPARC `architecture` 에 `fpu.h`·`frame.h`·`sel.h`·`desc.h`·`tss.h` 없음 | 실기 `ls` 결과(§792: 5 파일)와 맞음 | ✅ |
| 여섯 영역 맵 가능, 이름 충돌 없음 | 구현의 `stage` 단정으로 확인 | ⚖️ 실행으로 |
| 4 개 줄에 `-fwritable-strings` 없음 | `s6l4-g1a/run.cmd:405·407·411·413` 열람(python 으로 G1 컴파일 줄 312 중 300) | ✅ 조건부 제거로 |
| 비트 마스크, PAIR 소비, 지원 안 되는 형식 따로 | 설계 | ✅ 반영 |
| 미배치·MATCH_UNVERIFIED·진단을 따로 셀 것 | 설계 | ✅ 반영 |
| 엄격·구간 집합을 따로 판정(m68k 도 구간에서 4 개 잃음) | §414.2 열람 | ✅ 규칙 고침 |
| SPARC `Makefile`·`MASTER` 없음, Darwin ppc 는 `-fno-builtin` 등 | `ls 01_resources/upstream/darwin01/kernel/conf`, `Makefile.ppc:49–56` 열람 | ✅ 사실로만 적음 |

### 793.7 결과 (2026-11-12; 07·공유 도구 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m0-sparc-opt-20261112.json`)
- 새 도구 `10_tools/reconstruction/m0_sparc_opt.py`. 스테이지 `m0p793-stage` 873 파일(x86 G1 837 + SDK SPARC 36, 바뀐 파일 없음; `driverkit`·`bsd/dev` 9 개는 넣지 않음).
- 거르기: 402 → 대상 **53 객체**(i386 `__text` 60,219 B). 빠진 이유: 등급 A·비 ObjC·두 비교 OBJECT_MATCH 아님 143, i386 머리 141(첫 걸림 `machspl.h` 41·`architecture/i386/frame.h` 34·`bsd/i386/spl.h` 25·`pmap.h` 22·`reg.h` 10 등), SPARC 원본에 없는 외부 기호 24, 소스가 `i386/` 24, 외부 `__text` 기호 없음 12, G1 밖 3, `.c` 아님 2. 4 개(`label_subr`·`disk_label`·`audio_peak`·`audio_mix`)는 x86 줄에 `-fwritable-strings` 가 없습니다.
- 전처리 run `m0p793-pp1`(106 명령 종료 0): 같음 1·아키텍처 디렉터리만 다름 2·머리 펼침 차이 49·소스 구조 차이 1(`audio_mix` 의 `#if defined(hppa) || defined(sparc)`). 공유 머리의 조건부 구조 차이는 m68k 와 같은 종류입니다(`byte_order.h` 49, `user.h` 15, `ip.h` 6, `ip_var.h` 5, `tcp.h` 3 등).
- 격자 run `m0p793-fg1`(636 명령)·결정성 run `m0p793-fg2`(V0·V10, 106 명령) 모두 종료 0. 결정성 53/53·53/53 같음, 도구 지문 전후 같음, 진단은 객체마다 변형 사이에 한 가지이고 x86 컴파일과 같습니다.

| 변형 | OBJECT_MATCH | `__text` 미배치 | 함수 MATCH(B) | 구간 같음 / 258 | V0 대비 엄격 +/− | 구간 +/− |
|---|---|---|---|---|---|---|
| V0 `-g -O3 -fno-omit-frame-pointer` | 21 | 12 | 128 (21,320) | 214 | — | — |
| V2 `-g -O2 -fno-omit-frame-pointer` | 26 | 4 | 231 (39,944) | 228 | +104 −1 | +20 −6 |
| V1 `-g -O2` | 15 | 20 | 63 (15,556) | 169 | +30 −95 | +18 −63 |
| V3 `-g -O3` | 12 | 24 | 33 (10,544) | 155 | +0 −95 | +0 −59 |
| V4 `-g -O` | 2 | 28 | 14 (852) | 40 | +10 −124 | +6 −180 |
| V11 V0 − `-fwritable-strings` | 18 | 12 | 123 (17,868) | 214 | +0 −5 | +0 −0 |
| V10 V1 − `-fwritable-strings` | 12 | 20 | 58 (12,104) | 169 | V1 대비 +0 −5 | V1 대비 +0 −0 |

- 낱말별 `__TEXT` 영향(재배치 기호를 이름으로 비교, python): `-g` 는 바꾸지 않음(53/53; V5·V6·V8·V9 는 각각 V3·V1·V0·V2 와 같은 수), `-fno-builtin` 은 `nfs_server` 하나, **`-fno-omit-frame-pointer` 는 28 객체를 바꿈**, `-fwritable-strings` 는 21 객체를 바꿈. 처음 셀 때 재배치의 기호 번호까지 비교해 `-g` 가 바꾼다고 잘못 나왔고(STABS 가 번호를 밀어냄), 이름 비교로 바로잡았습니다.
- **미리 정한 규칙의 결과: 후보 없음.** 엄격·구간 집합 어느 쪽에서도 V0 의 같음을 하나도 잃지 않고 더 얻는 변형이 없습니다. V2(= V9)는 엄격 104 개를 얻고 1 개(`label_subr` `_check_label`)를 잃으며, 구간 20 개를 얻고 6 개(`vfs_dnlc` 4 — m68k 에서도 `-O3` 에서만 같던 객체, `audio_mix`, `label_subr`)를 잃습니다.
- 규칙과 별개로 표가 보이는 사실(결론 아님):
  - SPARC 는 m68k 와 달리 `-fno-omit-frame-pointer` 가 코드를 바꾸며, 빼면 크게 나빠집니다(V1·V3).
  - `-fwritable-strings` 를 빼면 엄격 MATCH 를 5 개 잃고 얻는 것이 없습니다(`kern_acct` `_acct`, `subr_kudp` 둘, `vfs_lookup` 둘). m68k 와 반대 방향입니다.
  - 최적화는 `-O2` 쪽이 크게 우세하지만 예외 셋(`label_subr`·`audio_mix`·`vfs_dnlc`)이 남습니다. `label_subr`·`audio_mix` 는 x86 줄에 `-fwritable-strings` 가 없는 넷 가운데 둘입니다.
- V2 에서도 NOT_MATCH 인 27 객체 가운데 12 개는 사유가 `__DATA,__data: fail` 하나뿐입니다(원인 미분리).

### 793.8 도구 결함과 고침 (코딩 전 계획, 2026-11-12)
- 결함(내 오류): `l1_sparc.compare` 의 위치 추정이 `delta = v − 2³²(v ≥ 2³¹ 이면)` 을 씁니다(`l1_compare` 에서 옮긴 식). x86 은 이미지 주소가 작아 맞지만, SPARC 는 객체 주소(0 부근)와 이미지 주소(0xf0000000 부근)의 차가 2³¹ 을 넘으므로 추정 주소가 음수가 되어 `not file-backed in image` 로 실패합니다. §791 의 시험은 모든 절이 기호로 놓여 이 길을 지나지 않았습니다.
- 영향: §793 격자의 `inferred` 절(주로 `__DATA,__data`)과 그 절을 참조하는 함수의 판정. V2 의 `__DATA,__data: fail` 12 객체가 모두 이 경우입니다.
- 고침: 이미지 주소 = (객체 절 주소 + v) mod 2³², 델타 = 이미지 주소 − 객체 절 주소(`placed_delta`). 이미지가 객체보다 아래면 음수 델타도 그대로 둡니다. WDISP 변위는 32 비트 부호 있는 값으로 정규화합니다(`signed32`; 지금까지의 결과에는 영향 없던 잠재 결함). 그 밖의 식은 바꾸지 않습니다.
- 시험(`test_l1_sparc.py` 에 더함): 실제 SPARC 커널 주소에서의 추정(§793 의 `host` 객체), 음수 델타, WDISP 변위의 32 비트 정규화. 기존 48 항목 그대로 통과. 고친 뒤 `test_l1_sparc.py` 를 다시 돌려 기록을 새로 남깁니다(§791 기록은 역사로 둠).
- 다시 계산: §793 격자를 새 run 없이 같은 객체로 다시 비교해 기록 `m0-sparc-opt-20261112.json` 을 고친 판으로 바꾸고(이전 판은 scratch 에 보관), 793.7 표와 판정을 다시 적습니다. 미리 정한 해석 규칙은 그대로입니다.

#### 793.9 codex 검토 판정표(작업 `k8fx01mpe`)
내가 틀렸던 것(먼저): ① 처음 적은 시험(§791 탐침에서 자료 절 기호 배치를 빼기)은 탐침의 링크 주소가 0x2000 부근이라 이 결함을 잡지 못합니다. ② 영향 범위를 `__DATA,__data` 12 객체로만 적었으나, 실패한 자료 절을 참조하는 함수도 DIFF 로 떨어지고 `__TEXT,__const`·`__TEXT,__text` 추정도 걸립니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 진단 맞음(0x378 → 0xf010f8f8) | 고치기 전 도구로 `host` 를 돌려 −267323144·NOT_MATCH, 고친 뒤 0xf010f8f8·OBJECT_MATCH(python `hex`) | ✅ |
| 이미지 주소를 바로 계산하는 꼴이 낫고 음수 델타도 정당 | 설계 | ✅ 반영(`placed_delta`) |
| 다른 계산(`infer` 후보, `join_low`, `split_field`)은 맞음 | `l1_sparc.py` 해당 줄 열람 | ✅ |
| WDISP22 는 32 비트 정규화가 없음 | `evaluate` 열람; 시험 I3 | ✅ 함께 고침 |
| 탐침 링크 주소 0x2000 부근이라 시험이 못 잡음 | `probe.out` 절 주소 python(`__text` 0x3c20) | ✅ 실제 커널 객체 시험(I4)으로 |
| 영향: V2 OBJECT_MATCH 26 → 39, MATCH 231 → 251 | 다시 계산한 결과와 같음 | ✅ |

### 793.10 결과 (2026-11-12; 793.7 의 표를 대체합니다)
- `l1_sparc.py` 고침, `test_l1_sparc.py` 52/52(새 4 항목 포함; 기록 `09_validation/reconstruction/m0-tools-sparc-p793-20261112.json`). 새 I4 는 고치기 전 도구에서 실패함을 확인했습니다. §791 기록은 역사로 둡니다.
- 같은 객체로 격자를 다시 비교했습니다(새 실기 run 없음; 이전 결과는 `scratch/p793/` 와 `08_build/artifacts/m0p793/l1.before793_8`).

| 변형 | OBJECT_MATCH | `__text` 미배치 | 함수 MATCH(B) | 구간 같음 / 258 | V0 대비 엄격 +/− | 구간 +/− |
|---|---|---|---|---|---|---|
| V0 `-g -O3 -fno-omit-frame-pointer` | 29 | 12 | 142 (25,908) | 214 | — | — |
| V2 `-g -O2 -fno-omit-frame-pointer` | **39** | 4 | **251 (46,948)** | 228 | +110 −1 | +20 −6 |
| V1 `-g -O2` | 22 | 20 | 76 (18,896) | 169 | +35 −101 | +18 −63 |
| V3 `-g -O3` | 16 | 24 | 41 (12,316) | 155 | +0 −101 | +0 −59 |
| V4 `-g -O` | 3 | 28 | 15 (1,148) | 40 | +10 −137 | +6 −180 |
| V11 V0 − `-fwritable-strings` | 19 | 12 | 127 (18,160) | 214 | +0 −15 | +0 −0 |
| V10 V1 − `-fwritable-strings` | 14 | 20 | 63 (13,324) | 169 | V1 대비 +0 −13 | V1 대비 +0 −0 |

- 미리 정한 규칙의 결과는 그대로 **후보 없음**입니다. V2(= V9)가 잃는 것도 같습니다: 엄격 `label_subr` `_check_label`, 구간 6(`vfs_dnlc` 4, `audio_mix`, `label_subr`).
- 바뀐 사실: `-fwritable-strings` 를 빼면 엄격 MATCH 를 15 개(V1 대비 13 개) 잃고 얻는 것이 없습니다. V2 에서 NOT_MATCH 인 14 객체의 사유는 모두 `__TEXT,__text` 입니다(`__DATA,__data` 실패 12 는 결함 때문이었고 사라짐).

## 794. M0-SPARC-4 — 옵션과 관계된 남은 차이 가르기 (코딩 전 계획, 2026-11-12; 07·공유 도구 불변)
§793.10 에 이어, 남은 차이 가운데 옵션으로 설명될 수 있는 것만 가려 SPARC 옵션 후보를 정리합니다. 진단만 하며 07 은 바꾸지 않습니다.

### 794.0 §793.10 정정
"V2 에서 NOT_MATCH 인 14 객체의 사유는 모두 `__TEXT,__text`" 는 틀렸습니다. `xdr_mem` 은 `__DATA,__data` 참조 6 개도 다릅니다.

### 794.1 사실(§793 기록, python)
- V2 에서 같지 않은 외부 구간 30 개 가운데 **24 개는 12 변형 어느 것에서도 같지 않습니다**(옵션 밖: 머리·구성·소스 요인, M5 의 일). **6 개만 `-O3` 무리(V0·V3·V5·V7·V8·V11)에서만 같습니다**: `vfs_dnlc` 넷(`_dnlc_init`·`_dnlc_enter`·`_dnlc_lookup`·`_dnlc_purge1`), DriverKit 의 `label_subr` `_check_label`·`audio_mix` `_audio_mix`. `vfs_dnlc` `_dnlc_enterSymLink` 는 어느 변형에서도 같지 않습니다.
- 엄격 판정만 다른 것: `netbuf`(구간은 모두 같고 재배치 하나만 다름). 엄격으로 OBJECT_MATCH 인데 구간이 다른 것: `mountxdr` `_xdr_fhstatus`, `nfs_server` `_nfs_svc`(구간 경계 문제로 보임, 원인 미분리).
- DriverKit 넷(`label_subr`·`audio_mix`·`audio_peak`·`disk_label`)은 x86 에서 `-fwritable-strings` 없는 `-g -O3 -fno-omit-frame-pointer` 묶음입니다. SPARC 에서 `audio_peak` 는 `-O2`·`-O3` 모두, `label_subr` 는 `-O3` 무리에서만 OBJECT_MATCH, `audio_mix`·`disk_label` 은 어느 변형에서도 아님. `-O2` 에서만 맞는 DriverKit 함수는 없습니다.
- x86 에서 `-O4` 를 쓴 16 객체(libc 문자열·메모리 함수)는 대상 53 과 겹치지 않으므로 `-O4` 변형은 이번에 하지 않습니다.
- 대상 가운데 m68k 덮어쓰기가 있는 것은 여섯(`subr_kudp`·`ip_icmp`·`if_venip`·`vfs_dnlc`·`kern_uname`·`tcp_input`)이고, 성격이 다릅니다: `vfs_dnlc` 는 아키텍처와 무관한 `static inline` 넷(§462), `kern_uname` 은 m68k 하드웨어 전용, `if_venip` 는 m68k `spl` 머리, `tcp_input` 은 바이트 순서 매크로에 걸린 꼴. 앞의 하나만 옵션 판단에 관계됩니다.

### 794.2 진단 run(새 ID `m0p794-d1`·`m0p794-d2`, 같은 입력; 수집)
- 스테이지 `08_build/runs/tools/m0p794-stage` = `m0p793-stage` + 진단 소스 하나 `src/bsd/kern/vfs_dnlc_p794.c`. 이 소스는 m68k 덮어쓰기에서 표지 줄의 참 쪽(`static inline`)만 고르고 `#if/#else/#endif` 표지와 거짓 쪽을 지운 것입니다(`-Dm68k` 를 쓰지 않음). 표지 밖 줄은 07 본 파일과 같아야 합니다(python 단정). 07 은 바꾸지 않습니다.
- 명령(각 run 3 개, `vfs_dnlc` 의 x86 줄에서 `-arch`·변형·소스·출력만 바꿈): ① 대조 = 원래 소스 V2(§793 `m0p793-fg1` 의 V2 객체와 SHA 같아야 함), ② 1997 꼴 V2, ③ 1997 꼴 V0.
- 비교: §793 과 같은 비교(`l1_sparc` 와 구간 대조; `m0_sparc_opt.py` 의 함수를 가져다 쓰는 scratch 스크립트, 해시를 기록에 남김).

### 794.3 해석 규칙(미리 정함)
- 1997 꼴 V2 가 `vfs_dnlc` 의 `-O3` 무리 구간 넷을 같게 만들고 V2 에서 같던 것을 잃지 않으면, 그 넷은 옵션이 아니라 소스 요인(m68k 와 같음)으로 적습니다.
- DriverKit 은 "x86 과 같은 묶음 옵션(`-g -O3 -fno-omit-frame-pointer`, 쓰기 문자열 없음)" 을 묶음별 후보로 적습니다(반례 없음, 증명 아님).
- 위 둘이 성립하면 옵션과 관계된 남은 차이는 없고, 제안은 "커널 C 기본 `-g -O2 -fno-omit-frame-pointer -fwritable-strings`, DriverKit 묶음은 x86 꼴" 입니다. 채택은 사용자 결정(D 번호)으로 받습니다.
- 명령 수준 분류(§414 방식)는 옵션 결정에 필요하지 않으므로 M5(소스 고침) 단계로 넘깁니다.

### 794.4 관문·하지 않는 것
모든 RUN 종료 0·게시, d1·d2 산출물 같음, 대조 객체가 §793 V2 와 같음, 도구 지문 전후 같음. 07·공유 도구·m68k 도구를 바꾸지 않습니다. 커밋하지 않습니다.

#### 794.5 codex 검토 판정표(작업 `k1oor3x2b`)
내가 틀렸던 것(먼저): ① §793.10 의 "사유는 모두 `__text`"(위 794.0). ② 덮어쓰기가 있는 대상을 넷으로 적었으나 여섯이고, 넷의 차이를 모두 "1997 판 소스 차이" 로 묶은 것은 부정확합니다. ③ 명령 수준 분류 대상에 `netbuf`(재배치 하나)를 빠뜨렸고, `mountxdr`·`nfs_server`(엄격 일치) 구간을 원인 분류 대상으로 넣었습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 14 객체·`label_subr` 의 `-O3` 무리·x86 꼴 수 | 내 python(§793 기록, TSV 집계 302·66·17·11·5·1) | ✅ |
| 덮어쓰기 대상 여섯 | python 교집합 | ✅ 정정 |
| `-O4` 객체가 대상과 겹치지 않음 | python: `-O4` 16 객체, 교집합 0 | ✅ `-O4` 변형 뺌 |
| `-O4` = `-O3` 은 확인 못 함 | 결정에 쓰지 않음 | ⏭️ |
| `vfs_dnlc` 덮어쓰기는 표지 넷뿐, 참 쪽만 고르고 `-Dm68k` 쓰지 말 것 | 덮어쓰기 `:55·75·90·104` 열람; 구현에서 python 단정 | ✅ 반영 |
| `kern_uname`·`if_venip`·`tcp_input` 은 성격이 다름 | 덮어쓰기 표지 줄 열람(`kern_uname` 하드웨어, `if_venip` `spl` 머리) | ✅ 반영(옵션 판단에서 뺌) |
| `netbuf` 포함, `mountxdr`·`nfs_server` 는 경계부터 | python 으로 V2 사유·구간 확인 | ✅ 사실 반영 |
| SPARC `otool` 정규화는 m68k 와 다름 | 명령 수준 분류를 M5 로 미룸 | ⏭️ |
| V12·V13 결정성, `m0_sparc_opt.py` 가 V0–V11 만 받음 | V12·V13 을 뺐으므로 해당 없음; 진단은 scratch 스크립트 | ✅ |
| 실기 응답 없음 | 내 쪽 gcds 는 정상 | ❌ 사실 아님(codex 쪽 제약) |

### 794.6 결과 (2026-11-12; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m0-sparc-vfsdnlc-p794-20261112.json`)
- 스테이지 `m0p794-stage` = `m0p793-stage` + 진단 소스 하나. 진단 소스는 07 본 파일과 네 줄(`static` → `static inline`)만 다르고, 덮어쓰기의 거짓 쪽을 고르면 07 본 파일과 같습니다(python).
- run `m0p794-d1`·`m0p794-d2`(각 3 명령 종료 0, 게시): 세 객체 모두 두 run 에서 같고, 대조(원래 소스 V2)는 §793 `m0p793-fg1` 의 V2 객체와 SHA 가 같습니다. 도구 지문 전후 같음.
- **1997 꼴(`static inline`) + V2(`-g -O2 -fno-omit-frame-pointer`)는 `vfs_dnlc` OBJECT_MATCH 입니다.** 외부 구간 9 개가 모두 같고, 어느 옵션 변형으로도 같지 않던 `_dnlc_enterSymLink` 까지 같습니다(`__text` 2304 B). 같은 소스로 V0(`-O3`)이면 `_dnlc_enterSymLink` 가 다시 다르고 `__text` 가 2368 B 입니다.
- 해석(794.3 규칙): `vfs_dnlc` 의 `-O3` 무리 구간 넷은 옵션이 아니라 **소스 요인**이며 m68k(§462)와 같습니다. `-O2` 와 맞습니다. 이 진단 소스는 바이트와 맞는 후보이고 원 소스 원문의 증명이 아닙니다. 07 반영은 M5 에서 합니다.
- 남은 옵션 관계 차이는 DriverKit 의 둘(`label_subr` `_check_label`, `audio_mix` `_audio_mix`)뿐이고, 둘 다 `-O3` 무리에서만 같습니다. DriverKit 넷 가운데 `-O2` 에서만 맞는 함수는 없습니다. 794.3 규칙대로 "DriverKit 묶음은 x86 꼴(`-g -O3 -fno-omit-frame-pointer`, 쓰기 문자열 없음)" 을 묶음별 후보로 적습니다(반례 없음, 증명 아님).
- **SPARC 옵션 제안(채택은 사용자 결정)**: 커널 C 기본 `-g -O2 -fno-omit-frame-pointer -fwritable-strings`, DriverKit 묶음(`driverkit/` 의 C)은 x86 과 같은 꼴. 그 밖에 남은 차이(구간 24 등)는 옵션과 관계없고 M5(머리·구성·소스)에서 다룹니다.
- 2026-11-12 사용자 채택(D183, "채택합니다."). 범위는 C 파일이며 `.m`·어셈블러 파일 옵션은 해당 단계에서 측정합니다.

## 795. M0-SPARC-5 — SPARC ObjC 메타데이터 읽기 (코딩 전 계획, 2026-11-12; 07·공유 도구 불변)
옵션 제안(§794.6)은 사용자 결정 대기입니다. 그와 무관한 남은 M0 일로, M2 의 객체 경계(ObjC 모듈 표)에 필요한 메타데이터 읽기를 SPARC 로 넓힙니다.

### 795.1 사실
- `objc_meta.py`(112 줄)는 i386 전용(`require_i386`, 27 행)입니다. 모듈 → symtab → 클래스·카테고리 → 메서드 목록을 따라 메서드마다 (소유자, 카테고리, 종류, 셀렉터, 형, IMP, 주소)를 냅니다. 가져다 쓰는 곳은 `l1_compare`·`s2a_objects`·`s2b_candidates`·`test_objc_compare`·`test_objc_nomethod` 이고 이름을 적는 곳은 `objc_place`·`m1_version_diff` 입니다(grep). 바꾸지 않습니다(D182).
- 구조 배치의 출처: OPENSTEP 4.2 SDK 머리(`07_kernel/nextdev/objc/objc-class.h:14-31` 클래스 10 낱말, `:48-54` 카테고리 5 낱말, `:60-73` ivar 목록, `:83-99` 메서드 목록(첫 낱말 `obsolete`/`method_next`), `:105-109` 프로토콜 목록; `objc-runtime.h:16-34` symtab(`unsigned short` 둘)·모듈 4 낱말).
- SPARC 원본: `__OBJC,__module_info` 1168 B = 모듈 73 개(python). 절대 외부 기호 95 개 가운데 93 개가 `.objc_class_name_*`·`.objc_category_name_*` 입니다. §792(1179 행)에서 SPARC 와 i386 `objc_probe.o` 의 `__OBJC` 절 이름 집합이 같았습니다.
- 양성 대조: §791 탐침 `08_build/runs/m0p791-pr2/out/probe.out`(클래스 `KrProbe`, 기호 `-[KrProbe v]` 0x3f9c, `+[KrProbe c]` 0x3fac).

### 795.2 방법(새 파일만)
- `10_tools/reconstruction/objc_meta_sparc.py`: `objc_meta.Meta` 와 같은 걸음을 빅엔디언(`'>'` 낱말, symtab 개수는 `'>2H'`)으로 하고, SPARC·빅엔디언이 아니면 거부(`sparc_reloc.require_sparc`)합니다. 구조 배치가 i386 과 같다는 가정은 시험으로만 받아들입니다.
- 더 엄격한 확인: 모든 포인터가 알맞은 절 안(모듈 이름·symtab·클래스·메타클래스와 그 이름·메서드 목록·셀렉터·형·ivar 이름과 형), IMP 는 `__TEXT,__text` 안의 4 B 정렬 주소, 메서드·ivar 목록이 자기 절을 넘지 않음, 메서드 목록이 되풀이되지 않음, 모듈 `size` = 16, 프로토콜 목록의 `next` 는 0(아니면 거부, 검증되지 않은 꼴).
- 읽은 레코드마다 (절, 주소, 길이)를 적어 `extents()` 로 돌려줍니다. 메타클래스 ivar(`__class_vars`)와 프로토콜 레코드(`__protocol`, 20 B; 기록만)도 읽습니다.
- `10_tools/reconstruction/test_objc_meta_sparc.py`:
  - P1 탐침: 클래스 `KrProbe` 하나, 메서드 둘의 IMP 가 기호 주소와 같음.
  - P2·P3 원본: 해독한 클래스·카테고리(`클래스_카테고리`) 이름 집합이 절대 기호 `.objc_class_name_X`·`.objc_category_name_C_N` 과 같고 둘의 합이 표지 수와 같음.
  - P4 모듈 이름 집합 = `__class_names` 의 `.m` 문자열 집합, 중복 없음.
  - P5 모든 모듈의 (`version`, `size`) = (5, 16).
  - P6 메서드 목록 첫 낱말이 모두 0(관찰; 0 아닌 사슬은 이 자료로 시험되지 않음).
  - P7 프로토콜 레코드 × 20 B = `__protocol` 크기, `isa` 는 모두 2(관찰).
  - P8 읽은 레코드가 `__OBJC` 의 레코드 절 12 개(문자열 절 셋·`__message_refs`·`__cls_refs`·크기 0 절 제외)를 빈틈·겹침 없이 정확히 덮음.
  - N1 i386 이미지(x86 원본) 거부. N2 첫 모듈 `size` 필드를 20 으로 바꾼 사본 거부. N3 첫 메서드 IMP 를 +2 한 사본 거부. N4 첫 ivar 목록 개수를 절을 넘게 바꾼 사본 거부. 사본은 `scratch/p795/` 에 만들고 지웁니다.
- 기록 `09_validation/reconstruction/m0-objc-sparc-p795-20261112.json`.

### 795.3 하지 않는 것
`objc_place`(객체 배치)와 L2 도구의 SPARC 확장은 M6·M7 에서 합니다. 실기 run 은 없습니다. 07·공유 도구를 바꾸지 않습니다. 커밋하지 않습니다.

### 795.4 codex 검토와 재검증(2026-11-12)
내 오류(먼저):
- 첫 구현이 메타클래스 ivar 를 읽지 않아 ivar 를 421 개로 셌습니다. 직접 센 값은 클래스 421 + 메타클래스 10(`__class_vars` 124 B = 4 + 12 × 10, python) = 431 로 codex 와 같습니다. 고쳤습니다.
- 초안 N2 의 "모듈 수 필드" 는 없는 필드입니다. 첫 모듈의 `size` 필드 변경으로 바로잡았습니다.
- 첫 시험 P5 가 `size` 를 판정하지 않았습니다(`and True`). 두 필드를 모두 판정하도록 고쳤습니다.
- 초안의 사용처 목록(`objc_place` 를 사용처로 적음, `s2b_candidates`·시험 둘 빠짐)이 부정확해 grep 결과로 바꿨습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 배치가 SDK 와 같음(모듈 16, symtab 머리 12, 클래스 40, 카테고리 20, 메서드 머리 8·항목 12, 개수 `>2H`) | 위 SDK 머리 행을 열어 봄; P5·P8(레코드 크기로 12 절이 정확히 덮임) | ✅ |
| 원본 모듈 73·클래스 59·카테고리 34·메서드 1,051(인스턴스 948, 클래스 103) | 도구 출력, 도구와 별도의 python(클래스 59·카테고리 34), P8 이 메서드 절 덮음 확인 | ✅ |
| 표지 93 개와 정확히 같음, 카테고리 표지는 `클래스_카테고리` 꼴 | P2·P3 | ✅ |
| 모듈 이름 = `.m` 경로 73 | P4 | ✅ |
| `probe.out` 이 쓸 만함, `__class` 0xc000·`__module_info` 0xc234 | P1; 절 표(python): `__class` 0xc000 40 B, `__module_info` 0xc234 16 B | ✅ |
| 메서드 목록 첫 낱말이 모두 0 → 사슬 따라가기는 검증 안 됨 | P6(1,051 모두) | ✅ 한계로 적음 |
| 프로토콜 31 개·서술 155 개(IMP 없음), `isa`=2, 관련 목록이 `__cat_cls_meth`·`__category`·`__cat_inst_meth` 에 있음 | 별도 python: 레코드 31, `isa` {2}, 서술 155, 서술 목록 31 개 모두 `__cat_inst_meth`, 프로토콜 목록 19 개(`__cat_cls_meth` 18, `__category` 1); P7·P8 | ✅ |
| 모듈 version 5·size 16 | P5 | ✅ |
| ivar 431 | 위 "내 오류" | ✅ (내가 틀림) |
| `__message_refs` 671·`__cls_refs` 36 낱말, symtab `sel_ref_cnt` 0 | 별도 python: 2684/4 = 671, 144/4 = 36(나머지 0), `sel_ref_cnt` 값 집합 {0} | ✅ 기록만 |
| N2 는 이름 붙은 변경이어야 함 | 초안의 모호함 확인 | ✅ 채택 |

### 795.5 결과(2026-11-12; run 없음, 로컬 python)
- `test_objc_meta_sparc.py`: **12/12 통과**(P1–P8, N1–N4). 원본 수: 모듈 73, 클래스 59, 카테고리 34, 메서드 1,051(인스턴스 948, 클래스 103), ivar 431(인스턴스 421, 클래스 10), 프로토콜 31(서술 155), 표지 93.
- 탐침 IMP: `-[KrProbe v]` 0x3f9c, `+[KrProbe c]` 0x3fac(기호와 같음).
- `objc_meta.py`(i386)는 바뀌지 않았습니다(`git diff --quiet HEAD`).
- 한계: 메서드 목록 사슬(첫 낱말 ≠ 0)과 프로토콜 목록 `next` ≠ 0 은 원본·탐침 어느 쪽에도 없어 시험되지 않았습니다(도구는 앞의 것은 따라가고 뒤의 것은 거부). 프로토콜은 기록만 하고 배치 판정에는 쓰지 않습니다.
- 기록 `09_validation/reconstruction/m0-objc-sparc-p795-20261112.json`(입력·도구 SHA-256 포함).
