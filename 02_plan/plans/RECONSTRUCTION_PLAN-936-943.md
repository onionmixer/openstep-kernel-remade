# 커널 소스 복원 작업계획 — 보관 §936–943

`02_plan/RECONSTRUCTION_PLAN.md` 의 §936–943(SPARC M4 의 앞 구간: 64 비트 도우미 열넷의 탐침(§936–§938, D243–D250)과 프로젝트 저작 C `dihelp.c` 의 반영(§939, D251), 앞 구간 꼬리 30 기호의 생성 어셈블리 탐침(§940, D252·D253)과 `sparclib.s` 반영(§941, D254), 트랩 표·시작·창 처리의 생성 어셈블리 탐침(§942, D255)과 `locore.s` 반영(§943, D256))를 절 번호·내용 그대로 옮긴 보관본입니다(2026-11-23, D026 방식, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 본문은 `---` 아래부터입니다.

---

## 936. M4-SPARC-6 — D243·D244·D245: 64 비트 도우미 열넷의 SPARC 탐침 — NeXT GCC 2.7.2 `libgcc2.c` 묶음(깃발 둘 `g`·`n`)과 07 m68k C 다섯(`m`)을 한 run 에서(코딩 전 계획, 2026-11-22; 07 변경 없음, 실기는 컴파일만)

### 936.1 사실(python; `scratch/p936/_facts1.out`·`_facts2.out`·`_facts3.out`)
- **원본 열넷**(원본 기호표, 다음 기호까지; 원본 SHA `287ababa…`): `_strchr` 뒤 0xf000532c 부터 `_memchr` 앞 0xf0005ea4 까지 2,936 B 를 빈틈없이 이어 차지합니다(끝 주소는 `_facts2.out`; `_facts1.out` 의 `span` 끝 0xf00f4978 은 내 스크립트가 `max` 를 써서 틀린 값이며 근거로 쓰지 않음). 차례와 크기: `__negdi2` 40 · `__lshldi3` 76 · `__lshrdi3` 76 · `__ashldi3` 76 · `__ashrdi3` 76 · `__ffsdi2` 64 · `__muldi3` 212 · `__udivmoddi4` 1,824 · `__divdi3` 136 · `__moddi3` 136 · `__umoddi3` 40 · `__udivdi3` 44 · `__cmpdi2` 68 · `__ucmpdi2` 68 B(D243 의 열셋 2,872 B + `__ffsdi2` 64 B, D245).
  - 모두 `save %sp,…,%sp` 로 시작하는 프레임 있는 함수입니다.
  - 부름(원본 `otool` 목록 `08_build/artifacts/m2p797/otool/image.txt`): `__ffsdi2` → `_ffs` 둘; `__muldi3` → `.umul` 여섯; `__udivmoddi4` → `.umul` 12·`.udiv` 9·`.urem` 8(29 곳); `__divdi3`·`__moddi3` → `__negdi2` 셋·`__udivmoddi4` 하나; `__umoddi3`·`__udivdi3` → `__udivmoddi4` 하나. 나머지 일곱(`__negdi2`·이동 넷·`__cmpdi2`·`__ucmpdi2`)은 부름이 없습니다.
  - 이동 함수 넷은 이동 수를 `%i2` 하나(32 비트)로 받습니다(`cmp %i2,0x0`; 64 비트 값은 `%i0:%i1`, `%i0` 이 높은 낱말).
  - `__lshldi3` 의 19 낱말은 `__ashldi3` 와 낱말째 같습니다.
  - `__clz_tab` 꼴의 256 B 표(0, 1, 2×2, 3×4, …, 8×128; python 으로 만든 바이트)가 원본에 한 곳뿐이며, `__TEXT,__const` 의 맨 앞 0xf00f4a98 입니다(그 자리에 기호 없음). `__udivmoddi4` 가 `sethi %hi` 로 세 곳(0 부터 센 낱말 24·124·295; 각각 뒤의 `or 0x298` 과 `ldub` 까지 이어짐)에서 이 주소를 가리킵니다.
- **libcc·System 비교**(§801, `06_reconstruction/sparc-libs-compare.tsv`): `__ffsdi2` 만 libcc 구성원과 L1 OBJECT_MATCH 입니다. 나머지는 NOT_MATCH 이거나 libcc 에 구성원이 없습니다(`__lshldi3`). `System.sparc` 의 같은 이름 함수는 열넷 가운데 일곱이 4 B 짧고, 셋은 같은 크기, 넷은 크기가 더 다릅니다(python 집계).
- **실기 전처리 기록**(`08_build/runs/m0p792-abi2/out/_log/31.err` 3 행, 명령 `08_build/artifacts/m0p792/m0p792-abi2.cmd` 33 행): `cc -arch sparc` 는 `-D__sparc__`·`-D__ARCHITECTURE__="sparc"`·`-D__GNUC__=2`·`-D__STATIC__` 등을 cpp 에 넘기고, `__sparc_v8__`·`__sparclite__` 는 넘기지 않습니다.
- **후보 G**: `01_resources/upstream/next-gcc-2.7.2/libgcc2.c`(2,686 줄, SHA `a5031115…`, 실기 NeXT 판, D050; GPL + libgcc 예외)와 `longlong.h`(`ef50b9ce…`)·`defaults.h`·`machmode.h`·`machmode.def`·`config/next/nextstep.def`(`51a0ff85…`)(모두 `01_resources/manifests/next-gcc-2.7.2.json` 과 같음).
  - 이 판에는 `L_negdi2`·`L_lshrdi3`·`L_ashldi3`·`L_ashrdi3`·`L_ffsdi2`·`L_muldi3`·`L_udivmoddi4`·`L_divdi3`·`L_moddi3`·`L_umoddi3`·`L_udivdi3`·`L_cmpdi2`·`L_ucmpdi2` 열셋 묶음이 원본과 같은 차례로 있습니다. **`L_lshldi3` 는 없습니다.**
  - 이 판에서는 `L_divdi3`·`L_moddi3` 일 때 `__negdi2` 가 `static inline` 이고(155–157 행), `L_udivdi3`·`L_divdi3`·`L_umoddi3`·`L_moddi3` 이면 `L_udivmoddi4` 가 켜지고(429–432 행) `__udivmoddi4` 가 `static inline` 입니다(447–452 행). 원본은 둘을 따로 부르므로, 나누기 넷은 이 판의 꼴로는 맞지 않을 것으로 봅니다(예측).
  - `longlong.h` 는 `__GNUC__` 이고 `NO_ASM` 이 없으면(78 행) `__sparc__` 갈래(813–994 행)를 쓰고, `__sparc_v8__`·`__sparclite__` 가 없으므로 v7 꼴(`umul_ppmm`·`udiv_qrnnd` 인라인 asm)이 됩니다. 원본은 `.umul`·`.udiv`·`.urem` 을 부르므로, 원본은 C 대체 꼴(1047 행부터)을 썼을 수 있습니다.
  - **이름**: NeXT 컴파일러는 C 이름 앞에 `_` 를 붙입니다. NeXT 판 GCC 는 `config/next/nextstep.h:122` 에서 `NEXT_LIBGCC_NAMES` 를 정의하고 814–815 행에서 `next/nextstep.def` 를 넣어, `#define __negdi2 _negdi2` 꼴로 libgcc 이름의 밑줄 하나를 뺍니다(열넷 모두와 `__lshldi3` 가 이 표에 있음, 38–51 행). x86 §362 객체의 기호도 이 경로로 `__muldi3`·`__udivdi3` 였습니다(`08_build/runs/s5p362-lg1/out/F___*.o`, python).
  - `libgcc2.c` 가 머리에서 읽는 것: `tconfig.h`·`machmode.h`·`defaults.h`, `L_trampoline` 이 아니면 `<stddef.h>`. 조건에 쓰는 목표 매크로는 `LIBGCC2_WORDS_BIG_ENDIAN`(없으면 `WORDS_BIG_ENDIAN`)·`LONG_DOUBLE_TYPE_SIZE`·`SUPPORTS_WEAK`·`ASM_OUTPUT_DEF`·`PRIVATE_EXTERN`·`SHLIB` 이고, 몸에서 `BITS_PER_UNIT` 를 씁니다(python 으로 1–800 행의 `#if` 줄을 셈). `machmode.h` 는 `HOST_BITS_PER_INT`·`HOST_BITS_PER_LONG` 을 씁니다.
  - `01_resources` 에는 SPARC 설정 머리(`config/sparc/*`)가 없습니다(있는 것은 `config/i386`·`config/next` 뿐). x86 §362 은 configure 의 연결 파일 `tconfig.h` = `#include "i386/xm-next.h"`, `tm.h` = `#include "i386/next.h"` 를 썼습니다.
- **후보 M**: `07_kernel/src/machdep/m68k/{ashldi3,lshldi3,lshrdi3,udivdi3,umoddi3}.c`(38·38·38·36·36 줄)와 `dword.h`(19 줄); D145, 원본 m68k 바이트에서 쓴 글(`gnulib2` 계열 모양, 참고 글 없음). 이동 수는 `long long count`(SPARC 에서는 `%i2:%i3`, 낮은 낱말 `%i3`)이고, `udivdi3`·`umoddi3` 는 `_bdiv` 를 부릅니다. 그래서 다섯 모두 맞지 않을 것으로 봅니다(예측).
- **커널 C 줄**(`08_build/runs/tools/m3p935-cc.cmd` 의 컴파일 줄): `-arch sparc -static -fwritable-strings -traditional-cpp -nostdinc -imacros … -g -O2 -fno-omit-frame-pointer` 와 커널 `-D` 열셋(`-DKERNEL` 등). D183 의 묶음은 `-g -O2 -fno-omit-frame-pointer` 입니다.
- **SDK 머리**: `<stddef.h>` 사슬 `ansi/stddef.h → ansi/machine/stddef.h → architecture/ARCH_INCLUDE.h → ansi/sparc/stddef.h → ansi/sparc/stdtypes.h`. 앞 셋은 `01_resources/local_mirrors/headers/NextDeveloper/Headers`(실기 목록 `09_validation/reconstruction/s4c-nextdev-headers-20261002.json` 과 같은 SHA), 뒤 둘은 `08_build/artifacts/m0p792/sdk-sparc`(`sdk-sparc.target-sha.txt` 와 같은 SHA). `ARCH_INCLUDE` 는 `__ARCHITECTURE__` 문자열에 기댑니다(위 전처리 기록에 있음).
- **실기 지문 기준**: `08_build/artifacts/m3p935/tools-post.txt`(`999e6571…`).

### 936.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_libgcc.py` + 시험; 앞 도구는 고치지 않음)
1. **탐침 스테이지** `08_build/runs/tools/m4p936-stage`(도구 `stage` 명령, 없을 때만 만듦; 매니페스트 `m4p936-stage.manifest.json` 에 파일마다 출처·SHA):
   - `src/gcc/{libgcc2.c,longlong.h,defaults.h,machmode.h,machmode.def}`·`src/gcc/config/next/nextstep.def`: 01 사본 그대로(01 매니페스트 SHA 와 같음을 단정).
   - `src/gen/tconfig.h`·`src/gen/tm.h`: **탐침용 생성 머리(07 아님, 프로젝트 글)**. `tconfig.h` 는 `HOST_BITS_PER_CHAR 8`·`SHORT 16`·`INT 32`·`LONG 32`·`LONGLONG 64` 와 `#include "tm.h"`(x86 의 `xm-i386.h` 와 같은 값; SPARC 의 크기는 §792 ABI 탐침). `tm.h` 는 `BITS_PER_UNIT 8`·`WORDS_BIG_ENDIAN 1`(원본 `__negdi2` 가 `%i0` 을 높은 낱말로 씀)과 `#include "next/nextstep.def"`(NeXT `nextstep.h:814–815` 가 `NEXT_LIBGCC_NAMES` 아래에서 하는 일; `nextstep.h` 자체는 넣지 않음). NeXT SPARC 설정 머리는 들이지 않습니다(새 GCC 소스를 받지 않음). 이 두 머리는 재현 선택이며 원래 빌드의 증거가 아닙니다.
   - `src/nextdev/…`: 위 SDK 머리 다섯(각 SHA 단정).
   - `src/machdep/m68k/{ashldi3,lshldi3,lshrdi3,udivdi3,umoddi3}.c`·`dword.h`: 07 그대로(SHA 단정).
2. **명령**(도구 `cmd` 명령; **run 하나** `m4p936-sparc`(D244 의 "같은 run"); 파일마다 `-M` 줄(`m3_sparc_wide.dep_line`) 다음 컴파일 줄; 차례는 `g` 열셋 → `n` 열셋 → `m` 다섯, RUN 62·EXPECT 31):
   - 공통 머리: `/bin/cc -arch sparc -static -fwritable-strings -traditional-cpp -nostdinc -g -O2 -fno-omit-frame-pointer`(커널 C 줄의 커널 밖 깃발 + D183 묶음; `-imacros`·커널 `-D` 는 넣지 않음 — 후보 파일들의 조건·토큰이 쓰지 않음. 탐침용 줄임이며 원래 명령의 재현이 아님).
   - `g`: + `-DIN_GCC -DIN_LIBGCC2 -D__GCC_FLOAT_NOT_NEEDED -DL_<묶음> -Isrc/gen -Isrc/gcc -Isrc/gcc/config -Isrc/nextdev -Isrc/nextdev/ansi -c src/gcc/libgcc2.c -o stage/P936g__<이름>.o`(정의 셋은 x86 §362 의 libgcc Makefile 꼴).
   - `n`: `g` 에 `-DNO_ASM` 하나를 더함(`longlong.h` 의 C 대체 꼴).
   - `m`: + `-Isrc -c src/machdep/m68k/<파일>.c -o stage/P936m__<파일>.o`.
   - 도구는 줄마다 공통 머리·정의·출력 이름을 단정합니다.
3. **실기**: `scratch/p936/run936.sh`(§932 꼴): `LOCK` 없음과 호스트 gnfsd CPU·UDP 2049 Recv-Q 를 먼저 보고, 지문 앞(= §935 뒤 `999e6571…`) → run(prepare·launch·wait·collect; 컴파일 실패는 `collect-ok` 로 그 꼴만 허용, `-M` 실패는 허용 안 함; 게시되지 않으면 전체 매니페스트를 확인한 뒤 스테이지에서 객체를 읽음) → 지문 뒤(= 앞).
4. **비교**(도구 `compare RECORD.json`, 두 번 돌려 바이트째 같음; 기록 `09_validation/reconstruction/m4-sparc-libgcc-936-20261122.json`):
   - 전역: 원본 SHA, 스테이지 = 매니페스트(스스로 걸음), 지문, 원본 열넷의 주소·크기(이름 하나·다음 기호까지), `__clz_tab` 자리 0xf00f4a98(바이트 한 곳).
   - run: `FAILED` 없음, `DONE`, 입력 셋 같음, 도구 해시, prepare src = 스테이지, 정규 파일만, `run.cmd` = 도구 명령, 상태 줄, `-M` 모두 0, 출력 매니페스트(게시되면) 또는 스테이지 매니페스트(안 되면). `-M` 이 읽은 파일이 모두 스테이지 안의 파일인지(`.out` 을 읽어 단정).
   - **무결성 관문**(거짓이면 invalid): MH_OBJECT; 절은 `__TEXT,__text` 와(있으면) `__TEXT,__const` 뿐이고, `__const` 는 `L_udivmoddi4` 가 켜지는 다섯(`__udivmoddi4`·나누기 넷)의 객체에서만; 그 함수 이름의 외부 정의 기호가 `__TEXT,__text` 에 꼭 하나. 기호는 모두 비 STABS 만 봅니다(`-g` 의 STABS 제외).
   - L1(`l1_sparc.compare`): 이름 배치로 찾은 `__TEXT,__text` 자리가 원본 주소와 같아야 하고, `__const` 가 있으면 `__TEXT,__const` = 0xf00f4a98 을 손으로 더해 고정합니다(x86 §362 의 `--place` 꼴; 원본에 표 이름이 없음). 함수 판정은 `__TEXT,__text` 의 항목만 거릅니다(`__const` 의 표 기호도 L1 함수 목록에 나옴).
5. **시험** `test_m4_sparc_libgcc.py`: 줄 만들기(공통 머리·정의·`-DNO_ASM`·출력 이름·차례), 생성 머리 글, 무결성 관문과 판정(음성 사례: 절 하나 더, 외부 기호 둘, `__const` 가 허용 밖 객체에, 지역 함수 하나 더 → not supported), `-M` 목록 검사, `collect_ok`(§932 꼴).

### 936.3 판정(미리 정함)
- **supported**: 전역·run·무결성 참, 이름 배치가 고정과 같음, 정의 기호가 그 함수 하나(와 `__const` 객체의 표 지역 기호 하나)뿐, `__TEXT,__text` 함수 하나가 원본 범위와 같고 MATCH·바이트 차이 0·참조 차이 0·미검증 참조 0, `__const` 가 있으면 그 절이 원본 256 B 와 같음, L1 `OBJECT_MATCH`·사유 없음.
- **not supported**: 무결성은 참이나 위가 아닌 경우(크기 다름, 지역 함수·자료가 더 있음, 참조 다름 등). **compile failed**: 컴파일 줄이 0 이 아님. **invalid**: 전역·run·무결성 거짓.
- `__lshldi3` 는 G 에 묶음이 없으므로 G 칸은 `no candidate` 입니다(M 의 `lshldi3.c` 만 판정).
- 예측(판정 기준 아님): `g`·`n` 에서 `__negdi2`·이동 셋·`__ffsdi2`·`__cmpdi2`·`__ucmpdi2` 는 supported 일 수 있고(두 깃발의 객체가 같을 것), `__muldi3`·`__udivmoddi4` 는 `g` 에서 v7 인라인 asm 이라 not supported, `n` 에서만 supported 일 수 있으며, 나누기 넷은 `static inline` 때문에 두 깃발 모두 not supported, `m` 다섯은 모두 not supported.
- 판정은 받아들임이 아닙니다. 받아들일지, GPL 글을 07 에 넣을지(라이선스 판단은 사용자), `__lshldi3` 와 맞지 않는 묶음을 어떻게 쓸지, `__ffsdi2` 를 링크 쪽으로 둘지는 결과를 본 뒤 사용자가 정합니다.

### 936.4 하지 않는 것
- 07·`v183.34` 덮어쓰기·PROVENANCE·MODIFICATIONS·README 를 고치지 않습니다. 앞 도구·스테이지를 고치지 않습니다.
- `libgcc2.c` 글을 고치지 않고, 명령 줄의 이름 치환(`-D_ashldi3=_lshldi3` 꼴)이나 `-fno-inline` 같은 변형도 넣지 않습니다(이름 치환은 `__lshldi3` 의 바이트가 `__ashldi3` 와 같다는 사실 이상을 보태지 않고, `-fno-inline` 은 `static` 을 없애지 못해 원본의 외부 부름을 만들지 못함). 새 GCC 소스(SPARC 설정 머리 등)를 받지 않습니다.
- 링크·부팅은 하지 않습니다.

### 936.5 검증·한계·다음
- **독립 검증기** `scratch/p936/verify936.py`(프로젝트 모듈을 들이지 않음, 시간에 기대지 않음): 스테이지 파일을 스스로 출처와 맞대고 생성 머리 글을 스스로 만듦, 명령 줄을 스스로 만듦, run 무결성, 객체를 스스로 읽어 `__text` 낱말·`__const` 256 B 를 원본과 맞댐(재배치 자리는 원본 기호 주소로), 판정 재현, 기록 재현(두 번), 07·앞 도구 불변, 계획 접두. 자체 시험은 넷: 일반 명령 비트 하나, 부름 변위(`WDISP30`) 하나, `HI22`/`LO10` 자리 하나, `__const` 표 바이트 하나를 바꾼 사본이 각각 다름으로 잡힘.
- **앞 검증기**(사슬): 이번에는 커밋(2026-11-22, HEAD 가 바뀜)·계획 보관 옮김(§925–935)·DECISIONS(D243–D245)가 함께 바뀌어, `verify811` 의 git HEAD 검사 셋과 계획 접두를 보는 `verify926`–`verify935` 의 검사, 그리고 그 출력을 맞대는 위 검증기의 "앞 검증기" 검사가 연쇄로 바뀝니다(07 본 트리·공통 덮어쓰기의 `git diff --quiet HEAD` 검사는 내용이 같아 그대로). 코드를 읽어 연쇄 전체를 예측하는 것은 오류가 크므로, 다음 순서로 합니다.
  1. 이 절의 실기·비교가 끝난 뒤, 지금 사슬 출력(`scratch/p935/sweep-after` 107 + `verify935.out`)을 `scratch/p936/frozen` 에 얼리고 매니페스트 SHA 를 적습니다.
  2. `verify935` 를 한 번 시운전합니다(저장소 파일은 그동안 고치지 않음).
  3. 얼린 출력과 시운전 출력의 다른 줄을 모두 뽑아, 줄마다 원인(커밋·계획 옮김·DECISIONS·이 절의 새 파일)을 해당 검증기 코드로 설명하고 이 절에 표로 덧붙입니다. 설명되지 않는 줄이 있으면 멈추고 보고합니다.
  4. 정식 `verify936` 은 `verify935` 를 다시 돌려, 107 + 1 출력이 시운전 출력과 검사 줄·끝 줄까지 같고 얼린 출력과의 차이가 3 의 표와 같음을 봅니다.
- **회귀**: 앞 도구를 고치지 않으므로 하지 않습니다(새 도구와 그 시험만 더함).
- **한계**: SPARC 컴파일만 합니다. 생성 머리 두 개와 깃발 선택은 재현 선택입니다. 바이트가 같아도 원래 소스 판(2.7.2 인지 그 앞 판인지)과 원래 빌드 명령은 정하지 못합니다.
- **다음**: 결과를 보고하고, 받아들일 꼴·라이선스·`__lshldi3`·맞지 않는 묶음·`__ffsdi2` 의 자리를 사용자에게 여쭙니다.

### 936.6 교차검토(codex, 코딩 전, 2026-11-22; gpt-6.1-sol, 읽기 전용) 판정
내 오류(먼저): 계획 단계의 내 오류는 다섯입니다. ① 이름 바꿈(`nextstep.def`)을 빠뜨려, 그대로였다면 `___negdi2` 꼴 기호가 나와 비교가 막혔을 것입니다(codex 1). ② "`__sparc__` 를 미리 정의하는지 기록에 없다" 고 적었으나 실기 전처리 기록이 있었습니다(codex 4). ③ `facts1.py` 의 `span` 끝을 `max` 로 셌습니다(codex 8). ④ 부름 없는 함수를 "여섯" 으로 적었습니다(codex 전에 내가 고침). ⑤ `System.sparc` 쪽이 "대개 4 B 짧다" 고 넓게 적었습니다(codex 12).

| # | codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|---|
| 1 | 이름 바꿈이 없어 `___negdi2` 가 나옴; `nextstep.def` 를 넣을 것 | `nextstep.h:120–122`(`NEXT_LIBGCC_NAMES`)·`814–815` 열람, `nextstep.def` 38–51 행 열람, x86 §362 객체 기호를 python 으로 읽음(`__muldi3`, `___clz_tab`·`__udivdi3`) | ✅ 채택(내 오류 ①): `tm.h` 에 `#include "next/nextstep.def"`, 스테이지에 `config/next/nextstep.def`(`51a0ff85…` = 01 매니페스트), `-Isrc/gcc/config` |
| 2 | 생성 머리의 매크로는 고른 묶음에 충분해 보임 | 내 python `#if` 셈(936.1) | ⚖️ 사실 판단은 같음; 컴파일 성공은 실기에서 봄(실패하면 compile failed 로 드러남) |
| 3 | SDK 다섯이 `<stddef.h>` 사슬을 채움, `ARCH_INCLUDE` 는 `__ARCHITECTURE__` 에 기댐 | `ansi/machine/stddef.h`·`ARCH_INCLUDE.h:20–30` 열람; 31.err 의 `-D__ARCHITECTURE__="sparc"` | ✅ 936.1 에 적음 |
| 4 | `__sparc__` 미리 정의 기록이 있음 | `m0p792-abi2/out/_log/31.err` 3 행, cmd 33 행 열람 | ✅ 채택(내 오류 ②): 936.1·예측(`g` 는 v7 asm) 고침 |
| 5 | `-static`·`-traditional-cpp`·`-fwritable-strings` 는 타당 | 커널 줄 단어(python, `_facts3.out`) | ✅ 그대로 |
| 6 | `-imacros`·커널 `-D` 생략은 이 후보에 한해 합리적, 원래 명령의 재현이라 하지 말 것 | 초안 문구 | ✅ 936.2 에 "탐침용 줄임" 을 적음 |
| 7 | 주소·크기·부름 수 맞음, `__udivmoddi4` 는 `.udiv` 9·`.urem` 8·`.umul` 12 | python `Counter`(`_facts1.out` 의 부름 목록) | ✅ 936.1 에 셈을 적음 |
| 8 | `facts1.py` 의 `span` 끝이 틀림 | `facts1.py:33` 의 `max`, `_facts2.out` 의 끝 0xf0005ea4 | ✅ 채택(내 오류 ③): 936.1 에 적고 그 값은 쓰지 않음 |
| 9 | `%i2`·`__lshldi3` = `__ashldi3` 맞음 | `_facts2.out`·`_facts3.out` | ✅ |
| 10 | 표 자리·세 참조 맞음, 낱말 번호는 0 부터 | `_facts3.out`, `facts3.py` 의 `enumerate` | ✅ 936.1 에 "0 부터" 를 적음 |
| 11 | `static inline` 은 157·449 행, C 대체는 1047 행부터 | `libgcc2.c` 155–157·447–452 행, `longlong.h` 1043–1049 행 열람(python) | ✅ 1047 로 고침(범위 표기는 둠) |
| 12 | "대개 4 B 짧다" 대신 "열넷 중 일곱" | TSV python 집계: 4 B 짧음 7, 같음 3, 그 밖 4 | ✅ 채택(내 오류 ⑤) |
| 13 | 바깥 부름 재배치는 L1 이 다룸; 새 객체의 실제 재배치는 미확인 | 원본 기호 유일성은 `_facts2.out` 의 이름 풀이 | ⚖️ 새 객체의 재배치는 실기 뒤 L1 이 판정 |
| 14 | 이름 배치에 `__const` 손 배치를 합칠 것; 함수 판정은 `__text` 만 거를 것 | `l1_sparc.py` 285–305 행(절마다 기호로 함수 나눔) 열람 | ✅ 채택: 936.2 의 4 |
| 15 | 나누기 묶음 객체는 표와 지역 사본을 가질 수 있어 지금 관문이면 invalid; 무결성과 불일치를 가를 것 | `libgcc2.c` 429–452 행 | ✅ 채택: 무결성 관문과 not supported 를 나눔, `__const` 허용을 다섯 객체로 |
| 16 | STABS 제외를 관문에 명시 | `m5_sparc_vmkern.obj_symbols` 의 `stab` 건너뜀 | ✅ 채택 |
| 17 | `-fno-inline` 은 외부 부름을 만들지 못함; `__lshldi3` 는 이름 치환 변형으로 볼 수 있음 | `libgcc2.c` 157·449 행(`static`) | ⚖️ 부분: `-fno-inline` 은 넣지 않음(같은 판단); 이름 치환 변형은 넣지 않음(바이트 같음 사실 이상을 보태지 않음, 936.4) |
| 18 | 자체 시험에 부름 변위·HI22/LO10·표 바이트를 넣을 것 | 일반 바이트 비교에서 재배치 자리를 가리는 것은 §932 꼴 검증기와 같음 | ✅ 채택: 936.5 자체 시험 넷 |
| 19 | D244 의 "같은 run" 과 run 셋이 어긋남 | DECISIONS D244 행 열람 | ✅ 채택: run 하나 `m4p936-sparc` |
| 20 | 앞 검증기 예측이 미완성, 현재 §931–935 의 계획 접두는 거짓 | 내 조사(`scratch/p935/sweep-after` 와 `verify935.out` 의 계획 줄: `verify925`–`930`·`934`·`935` 는 OK, `verify924` 와 계획 검사를 다른 검사와 한 줄에 묶은 `931`·`932`·`933` 은 이미 FAIL; `verify925` 는 옮기기 전 보존본을 보므로 바뀌는지는 시운전으로 봄) | ✅ 채택: 936.5 의 시운전·설명 표 방식 |

### 936.7 앞 검증기 시운전과 차이 설명(936.5 의 3; python `scratch/p936/chain_explain.py` → `chain_diff.json`, SHA 7cd8149a)
- 얼림: `scratch/p936/frozen`(107 + `verify935.out`, 매니페스트 SHA d3692617). 시운전: `verify935` 를 2026-11-22 16:02:40–19:35:38 에 한 번 돌렸습니다(반환 1, `FAILURES 11 / 13`). 출력은 `scratch/p936/dry` 에 있습니다.
- 108 출력 가운데 95 는 검사 줄·끝 줄이 얼린 것과 같고, 13 은 다릅니다. 다른 검사 줄 29 를 모두 아래 넷 가운데 하나로 설명했으며, 설명되지 않는 줄은 없습니다.

| 원인 | 출력 | 다른 줄 | 코드로 본 까닭 |
|---|---|---|---|
| 커밋(bccefed77–9a433f8e4) | `v811-after.out` 넷 | 넷마다 4: PROVENANCE·README `lines added 76`·`22` → `0`(BAD 그대로), MODIFICATIONS `OK … 81` → `BAD … 0`, `07 git status` 목록 → `['?? …/sparc/bsd/sparc/reboot.h']` | `scratch/p811/verify811.py:24–26` 은 `git show HEAD:` 와 맞대고 `len(now) > len(head)` 를 요구합니다(셋 다 이제 HEAD 와 같음). `:27–29` 는 `git status --porcelain -- 07_kernel` 입니다. 끝 줄 `SOME BAD 87` 은 검사 수라 그대로입니다(`:109`) |
| 계획 보관 옮김(§925–935) | `verify925`–`930`·`934`·`935` | 계획 검사 하나씩 `OK` → `FAIL`, 글은 같음 | 모두 `02_plan/RECONSTRUCTION_PLAN.md` 를 읽어 "보존본 + 그 절 초안" 이 접두인지 봅니다(`verify935.py:341–345` 등). 옮긴 뒤 접두가 아니며, 옮기기 전 보존본 `scratch/p935/plan-before-archive-925-935.md` 에는 접두입니다(python 으로 봄). `verify925` 는 `:388` 의 `pl.count(dr) == 1` 이 0 이 됩니다. `verify934` 는 도구 검사와 한 줄로 묶여 있습니다. `verify931`·`933`·`924` 는 이미 FAIL 이라 바뀌지 않습니다 |
| 연쇄 | `verify928`·`929`·`930`·`932` | 이미 FAIL 이던 앞 검증기 검사의 정보 꼬리 목록이 늘어남 | 늘어난 이름은 모두 위 "계획" 출력입니다. 목록은 `[:5]`·`[:6]` 으로 잘려 있어, `verify929`·`932` 꼴(그대로 맞대기)은 디스크의 파일로 전체를 다시 셌습니다: 7(v811 넷 + `verify925`–`927`)·9(v811 넷 + `verify925`–`929`) |
| `verify935` 의 사슬 검사 | `verify935.out` | `earlier verifiers` `OK` → `FAIL` | `verify935.py:388–442` 의 `judge_out`: v811 넷은 `pred_811` 과 다르고, `verify925`–`929`(같음 꼴)와 `verify930`·`934`(계획 검사가 `PFAIL` 에 없음)가 다릅니다. 그래서 107 − 96 = 11 이 어긋납니다(줄의 `{'same': 92, 'v924': 1, 'latest': 3}`). `verify932` 는 `PFAIL` 접두 안이라 맞습니다 |

- 끝 줄: `verify925` 15→14/17, `926` 9→8/12, `927` 12→11/14, `928` 17→16/19, `929` 16→15/19, `930` 16→15/18, `934` 8→7/9, `935` `ALL OK 13 / 13` → `FAILURES 11 / 13`. `verify932` 는 9/11 그대로입니다.
- 정식 실행을 줄였습니다(사용자 지시 2026-11-22 "너무 시간이 걸리지 않도록 진행하세요. 지금은 실질적인 작업보다 검증하는데 너무 많은 시간이 소요되고 있습니다.").
  - 처음에는 `verify935` 를 다시 돌리는 꼴로 시작했습니다(`scratch/p936/verify936_full.py`, 19:42). 그러나 시운전 뒤로 저장소가 바뀌지 않아 같은 사슬을 되풀이할 뿐이므로, 약 1 시간 50 분 만에 멈췄습니다. 그 출력은 비어 있으며 `verify936_full-stopped.out` 으로 남겼습니다.
  - 그래서 사슬 안 `scratch/p9xx/sweep-after` 일부는 멈춘 실행이 다시 쓴 상태입니다. 시운전의 온전한 출력은 `scratch/p936/dry` 에 있습니다.
  - 정식 `scratch/p936/verify936.py`(검사 10)의 마지막 검사는 사슬을 다시 돌리지 않습니다. 다음 넷을 봅니다.
    - 얼린 사본과 시운전 출력이 바뀌지 않았는지(위 두 SHA).
    - 얼린 출력→시운전 출력의 다른 줄 쌍이 표 JSON 과 같은지.
    - 스스로 나눈 갈래 수(12·4·8·4·1)가 맞는지.
    - 시운전 `verify935` 의 끝 줄이 `FAILURES 11 / 13` 인지.
  - 이 검사는 먼저 가짜 재실행으로 시험했습니다(그대로: OK, 한 줄을 바꾼 사본·끝 줄을 바꾼 사본: FAIL).
  - 한계: 사슬은 한 번만 돌렸으므로, 두 번 돌려 같음은 보지 않았습니다.
- 순서 바꿈(제 판단): 936.5 의 3 은 이 표를 정식 실행 전에 계획에 덧붙인다고 적었습니다. 그러나 사슬 안의 앞 검증기 다수가 계획·HANDOFF·STATUS·DECISIONS 를 읽어, 계획을 고치면 사슬 출력이 시운전과 어긋날 수 있습니다. 그래서 이 표는 `scratch/p936/sec936_7.txt` 로 먼저 고정하고, 정식 검증이 끝난 뒤 덧붙였습니다.
- 제 오류: ① `chain_explain.py` 에서 `verify925` 의 줄 번호를 389 로 적었습니다(실제 388; 단정이 잡음). ② `verify935` 시각의 재계산을 "이번에 바뀐 것" 이 아니라 "§935 전 얼림 이후 바뀐 것" 으로 짰습니다. 그래서 §935 가 이미 예측한 넷(`verify924`·`931`·`932`·`933`)이 더 나와 단정이 실패했고, 셈을 14 로 바로잡고 줄의 갈래 수 단정을 보탰습니다.

### 936.8 결과(2026-11-22; 기록 `09_validation/reconstruction/m4-sparc-libgcc-936-20261122.json`, SHA a7715042; `verify936` ALL OK 10 / 10)
- 제 오류(먼저):
  - 계획 단계에서 다섯입니다(936.6 의 ①–⑤).
  - 코딩 중에는 셋이며, 모두 실행 전에 고쳤습니다.
    - 실행 스크립트를 만들 때 단정의 줄 번호가 하나 어긋났습니다.
    - 검증기의 외부 부름 처리에 꼬인 줄을 남겼습니다.
    - 도구의 이미지 바이트 접근을 `img.raw` 로 잘못 짐작했습니다(`img.d`).
  - 사슬 설명에서 둘입니다(936.7).
  - 그리고 검증을 너무 길게 잡았습니다. 시운전 3 시간 33 분에 같은 사슬을 한 번 더 돌리려 했으며, 사용자 지시로 줄였습니다.
  - 중간 보고에서 나누기 넷의 크기를 `n` 의 범위로만 적었습니다(아래 표가 바른 범위).
- 실기: run `m4p936-sparc` 하나, 62 명령 모두 0, stderr 모두 빔, 도구 지문 앞뒤 같음(§935 와도 같음). 비교 두 번이 바이트째 같습니다.

| 함수 | `g`(그대로) | `n`(`-DNO_ASM`) | `m`(07 m68k C) |
|---|---|---|---|
| `__negdi2`·`__lshrdi3`·`__ashldi3`·`__ashrdi3`·`__ffsdi2`·`__cmpdi2`·`__ucmpdi2` | supported | supported(일곱 객체가 `g` 와 파일째 같음) | `__lshrdi3`·`__ashldi3` not supported(76 B, 4 B 다름), 나머지 후보 없음 |
| `__muldi3`·`__udivmoddi4` | not supported(longlong.h v7 인라인 asm) | **supported**(`__udivmoddi4` 1824 B + `__const` 256 B 표 = 원본 0xf00f4a98) | 후보 없음 |
| `__divdi3`·`__moddi3`·`__umoddi3`·`__udivdi3` | not supported(`__udivmoddi4` 를 안에 펼침, `__text` 832–1000 B) | not supported(같은 까닭, 1432–1796 B) | `__udivdi3`·`__umoddi3` not supported(80 B, `__bdiv` 부름), 둘 후보 없음 |
| `__lshldi3` | 후보 없음(2.7.2 에 `L_lshldi3` 없음; 원본 낱말은 `__ashldi3` 와 같음) | 후보 없음 | not supported(76 B) |

- 맞은 것: `n` 에서 열넷 가운데 아홉이 원본과 바이트째 맞습니다(합 40+76+76+76+64+212+1824+68+68 = 2504 B, 열넷 2936 B 가운데). 탐침이며 받아들임이 아닙니다.
- 맞지 않는 것: 나누기 넷(원본 136·136·40·44 B 는 `__udivmoddi4` 를 따로 부름)과 `__lshldi3`.
- 한계: SPARC 컴파일만이며 링크·부팅은 하지 않았습니다. 생성 머리 둘과 깃발은 재현 선택입니다. 바이트가 같아도 원래 소스 판과 원래 빌드 명령은 정하지 못합니다. 앞 검증기 사슬은 한 번만 돌렸습니다(936.7).
- 다음(사용자 결정): 다음 다섯입니다.
  - 아홉을 받아들일 꼴(07 에 `libgcc2.c` 묶음을 두는지).
  - GPL 글을 07 에 두는 라이선스 판단.
  - 나누기 넷과 `__lshldi3` 를 쓰는 꼴.
  - `__ffsdi2` 의 자리.
  - 앞으로 앞 검증기 사슬을 어떻게 줄일지.

## 937. M4-SPARC-7 — D248: 나누기 넷과 `__lshldi3` 의 비인라인 꼴 SPARC 탐침(코딩 전 계획, 2026-11-22; 07 변경 없음, 실기는 컴파일만)

### 937.1 사실(python; `scratch/p937/_facts1.out`, §936 의 `scratch/p936/_facts1.out`)
- 원본(§936.1)에서 부르는 함수는 다음과 같습니다. 둘 다 인라인이 아니라 바깥 부름입니다.
  - `__divdi3`(136 B)·`__moddi3`(136 B): 부르는 자리가 `__negdi2`(0xf000532c) 셋, `__udivmoddi4`(0xf0005598) 하나입니다. 차례는 `negdi2, negdi2, udivmoddi4, negdi2` 이며, `__negdi2` 부름은 모두 조건부입니다(`08_build/artifacts/m2p797/otool/image.txt` 3931–4000 행).
  - `__umoddi3`(40 B)·`__udivdi3`(44 B): `__udivmoddi4` 를 하나 부릅니다.
  - 프레임은 `__moddi3`·`__umoddi3` 가 `save %sp,-112`, `__divdi3`·`__udivdi3` 가 `-104` 입니다(`&w` 를 넘기는 둘이 큼).
- 2.7.2 `libgcc2.c`(SHA a5031115, 2686 줄, 01 매니페스트와 같음)에서 이 둘을 인라인으로 만드는 줄은 다음과 같습니다.
  - 155–160: `L_divdi3`·`L_moddi3` 에서 `__negdi2` 를 `static inline` 으로 정의합니다.
  - 429–432: 나누기 네 묶음에서 `L_udivmoddi4` 를 켭니다. 그래서 `__clz_tab` 과 `__udivmoddi4` 가 같은 객체에 들어가고, 447–452 에서 `static inline` 이 됩니다.
- 나누기 네 묶음은 이미 `UDItype __udivmoddi4 ();` 를 선언합니다(674·704·732·747). `__negdi2` 의 선언은 없습니다. 155–175 의 정의가 그 자리를 합니다.
- `__lshldi3`:
  - 2.7.2 에 `L_lshldi3` 묶음이 없습니다. `nextstep.def:39` 에는 `#define __lshldi3 _lshldi3` 가 있습니다.
  - 원본 낱말은 `__ashldi3` 와 같고(§936.1), §936 `g`·`n` 의 `__ashldi3` 는 supported 였습니다.
  - `nextstep.def:41` `#define __ashldi3 _ashldi3` 다음에 `-D_ashldi3=_lshldi3` 를 주면, 213 행의 `__ashldi3` 는 `_ashldi3` 를 거쳐 `_lshldi3` 가 되고, 어셈블리 이름은 `__lshldi3` 가 됩니다.
  - 그 밖의 `_ashldi3` 는 `L_ashldi3` 낱말 안의 것뿐입니다. 매크로는 낱말 전체만 바꾸므로 닿지 않습니다.

### 937.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_libgcc2.py` + 시험; 앞 도구는 고치지 않고 §936 도구의 순수 함수만 씀)
1. **탐침 스테이지** `08_build/runs/tools/m4p937-stage`(gitignore, 07 아님):
   - §936 과 같은 GCC 여섯, 생성 머리 둘(§936 과 같은 글), SDK 다섯을 둡니다.
   - 도구가 만든 변형 `gcc/libgcc2-v937.c` 를 더합니다. 원본 `libgcc2.c` 에서 아래만 바꿉니다(줄 내용을 단정).
     - 맨 앞에 표시 주석 한 줄.
     - 155–160 의 여섯 줄 → `#if defined (L_negdi2)` + `PRIVATE_EXTERN` 두 줄(`__negdi2` 는 `L_negdi2` 묶음에만 정의).
     - 674·704 다음에 `DItype __negdi2 ();` 한 줄씩.
     - 429–432 네 줄 지움.
2. **명령**: run 하나 `m4p937-sparc`. 단위 열이며, 단위마다 `-M` 다음에 컴파일합니다(20 RUN, 10 EXPECT).
   - 나누기 넷: `src/gcc/libgcc2-v937.c` 를 `-DL_divdi3` 등으로 컴파일합니다.
   - `__lshldi3`: 원본 `src/gcc/libgcc2.c` 를 `-D_ashldi3=_lshldi3 -DL_ashldi3` 로 컴파일합니다.
   - 깃발은 §936 의 `g`(그대로)와 `n`(`-DNO_ASM`) 둘이며, 머리·`-D`·`-I` 는 §936 과 같습니다. 출력은 `stage/P937{g,n}__<이름>.o` 입니다.
3. **실기**: §936 과 같은 실행 스크립트 꼴로 돌립니다. 먼저 `LOCK` 이 없는지 보고, 도구 지문이 §936 뒤 지문과 같은지, 뒤 지문이 앞 지문과 같은지 봅니다.
4. **비교**: §936 과 같은 L1 비교로 `__text` 를 원본 자리에 고정합니다. 관문은 다음 셋입니다.
   - MH_OBJECT 이고 `__TEXT,__text` 만 있음(`__const` 는 허용하지 않음).
   - 이름은 한 번, 바깥 정의.
   - `exact_shape`: 정의된 기호가 그 함수 하나뿐이고 크기가 원본과 같음.
   - 기호 단정: STABS 를 뺀 기호가 정확히 아래와 같아야 합니다. 다른 종류(ABS·COMMON 등)는 없어야 합니다(§936 의 `exact_shape` 는 SECT 정의만 세므로 따로 봄).
     - 그 함수의 바깥 정의 하나(`__text` 0).
     - 정의되지 않은 기호: `__divdi3`·`__moddi3` 는 `{__negdi2, __udivmoddi4}`, `__umoddi3`·`__udivdi3` 는 `{__udivmoddi4}`, `__lshldi3` 는 없음.
   - 바깥 부름은 원본 기호 주소로 풉니다.
   - 두 번 비교해 바이트째 같아야 기록 `09_validation/reconstruction/m4-sparc-libgcc-937-20261122.json` 으로 둡니다.

### 937.3 판정(미리 정함)
- 단위마다 §936 과 같은 `supported` / `not supported` / `compile failed` / `invalid` 를 냅니다.
- 예측:
  - 나누기 넷은 `g`·`n` 모두 supported 이고 두 객체가 파일째 같을 것으로 봅니다. 이 묶음은 longlong.h 의 asm 을 쓰지 않습니다.
  - `__lshldi3` 는 `g`·`n` 모두 supported 일 것으로 봅니다.
  - 맞지 않으면 그대로 적고, 차이를 낱말 단위로 보입니다.

### 937.4 하지 않는 것
- 07 을 바꾸지 않습니다. 변형 글은 탐침 스테이지(로컬)에만 둡니다. D247 에 따라 받아들일 때의 글은 바이트에서 쓴 프로젝트 저작 C 이며, 이 탐침은 그 꼴의 근거로만 씁니다.
- 다른 깃발(`-fno-inline` 등)이나 다른 GCC 판은 쓰지 않습니다. 새 GCC 소스도 들이지 않습니다.

### 937.5 검증·한계·다음
- **독립 검증기** `scratch/p937/verify937.py`(프로젝트 모듈을 들이지 않음, 시간에 기대지 않음):
  - 스테이지 파일을 스스로 출처와 맞대고, 변형 글을 스스로 다시 만들어 맞댑니다.
  - 명령 줄을 스스로 만들고, run 무결성을 봅니다.
  - 객체를 스스로 읽어 `__text` 낱말을 원본과 맞댑니다(외부 부름 변위는 원본 기호 주소로).
  - 판정과 기록을 재현하고, 07·앞 도구가 바뀌지 않았는지, 계획·DECISIONS 접두를 봅니다.
  - 자체 시험 둘: 부름 변위 비트 하나, 일반 낱말 비트 하나를 바꾼 사본이 각각 다름으로 잡혀야 합니다.
- **앞 검증기**(D246): `verify936.py` 만 다시 돌립니다(0.3 초).
  - §937 시작 전 출력 `scratch/p937/verify936-pre937.out` 은 `FAILURES 8 / 10` 이었습니다. 실패한 둘은 `unchanged` 와 `documents` 이고, 원인은 커밋과 D246–D248 입니다.
  - 이 둘은 정보 꼬리 없이 같은 글로 남으므로, 다시 돌린 출력이 이 파일과 검사 줄·끝 줄까지 같아야 합니다.
  - 그 실패한 `unchanged` 검사는 불변을 보이지 못하므로, `verify937` 이 따로 SHA 로 봅니다: 07·10_tools 는 HEAD 와 같음(로컬 `reboot.h` 167a527d 와 이 절의 새 도구·시험만 더함), §936 기록(a7715042)·`verify936.py`·기준 출력 `verify936-pre937.out` 의 SHA.
- **회귀**: 앞 도구를 고치지 않으므로 하지 않습니다.
- **한계**: SPARC 컴파일만 합니다. 변형은 2.7.2 글을 손댄 재현 선택이며, 원본이 어떤 판·어떤 글이었는지는 정하지 못합니다.
- **다음**: D247 의 저작 C 탐침입니다. 열넷을 원본 바이트에서 쓰며, 이 절의 결과를 꼴의 근거로 씁니다.

### 937.6 교차검토(codex, 코딩 전, 2026-11-22; gpt-6.1-sol, 읽기 전용) 판정
- 제 오류(먼저): 초안 937.2 의 4 에서 바깥 부름 꼴을 "목록 기록" 으로만 두었습니다. 그 꼴을 단정하지 않으면 원하는 꼴(비인라인)이 판정에 들어가지 않습니다(아래 6).

| # | codex 주장 | 내 검증 | 판정 |
|---|---|---|---|
| 1 | 고칠 줄 둘(155·429)로 충분, 다른 줄은 필요 없음 | `libgcc2.c` 155–175·429–434 열람; `L_udivmoddi4` 쓰임은 138·431·434 뿐(`_facts1.out`) | ✅ 사실. 실제 객체의 기호 단정(6)으로 다시 봄 |
| 2 | 138–140 은 `longlong.h` 를 들일 뿐, `__clz_tab` 은 외부 선언뿐 | 138–142 열람; `longlong.h` 의 `__clz_tab` 은 1156(선언)·1175(매크로 안)뿐. codex 가 적은 1155 는 `#if` 줄 | ⚖️ 사실, 줄 번호 하나 틀림 |
| 3 | `DItype __negdi2 ();` 는 반환 모드를 지키고 기존 `__udivmoddi4` 선언과 같은 꼴 | 674·704 열람; `DItype` 정의는 88 행(codex 가 적은 85 는 `UQItype`) | ⚖️ 사실, 줄 번호 틀림. 같은 부름 순서인지는 실기로 봄 |
| 4 | `-D_ashldi3=_lshldi3` 로 `__lshldi3` 가 됨, 기호 글·디버그 이름도 바뀜 | `nextstep.def:41`, `nextstep.h:391–397`(`_%s` 접두) 열람; 호스트 `cpp -traditional` 으로 `_lshldi3 (u)` 확인(호스트 판이라 참고만) | ✅ 채택: "그 밖에 바뀌지 않음" 을 "명령 낱말은 실기로 봄" 으로 읽음 |
| 5 | 937.1 사실 맞음; `__negdi2` 부름은 조건부이니 "부름 자리" 라 할 것 | `image.txt` 3931–4000 열람(`__negdi2` 부름 자리 셋은 모두 분기 뒤) | ✅ 채택: 937.1 문구 고침 |
| 6 | 정의되지 않은 기호를 정확히 단정하고, SECT 밖 종류를 막을 것 | `m4_sparc_libgcc.py:119–128`(SECT 만 셈), `m5_sparc_vmkern.py:137–145` 열람 | ✅ 채택: 937.2 의 4 |
| 7 | `verify936` 다시 돌린 출력 = 기준 출력 | 직접 다시 돌려 `cmp` 같음(반환 1) | ✅ 사실 |
| 8 | 실패한 `unchanged` 와 맞대는 것으로는 불변을 못 보임, SHA 를 따로 볼 것 | `verify936.py:330–336` 열람(이미 FAIL) | ✅ 채택: 937.5 |

### 937.7 결과(2026-11-22; 기록 `09_validation/reconstruction/m4-sparc-libgcc-937-20261122.json`, SHA 3a8293aa; `verify937` ALL OK 10 / 10, 0.3 초)
- 제 오류(먼저):
  - 계획 단계: 바깥 부름 꼴을 기록만 하려 했습니다(937.6).
  - 시험 기대: difflib 가 그대로 남는 `PRIVATE_EXTERN` 줄을 같은 줄로 맞춘다는 것을 빠뜨렸습니다. 고친 것은 시험이며, 도구는 그대로입니다.
  - 실행 스크립트를 만들 때: 남겨야 하는 §936 지문 비교 줄까지 막는 단정을 걸었습니다. 그 한 줄만 허용하도록 고쳤습니다.
  - 초안에 원본 역어셈블리 줄 범위를 3932–3963 으로 적었습니다. python 으로 다시 세어 3931–4000 으로 고쳤습니다.
- 실기: run `m4p937-sparc` 하나, 20 명령 모두 0, stderr 모두 빔, 도구 지문은 §936 뒤 지문과 같고 앞뒤도 같음. 비교 두 번이 바이트째 같습니다.

| 함수 | `g` | `n` | 객체 |
|---|---|---|---|
| `__lshldi3`(L_ashldi3, `-D_ashldi3=_lshldi3`) | supported | supported | 76 B, 정의되지 않은 기호 없음 |
| `__divdi3`(변형) | supported | supported | 136 B, 정의되지 않은 `__negdi2`·`__udivmoddi4` |
| `__moddi3`(변형) | supported | supported | 136 B, 같음 |
| `__umoddi3`(변형) | supported | supported | 40 B, 정의되지 않은 `__udivmoddi4` |
| `__udivdi3`(변형) | supported | supported | 44 B, 같음 |

- 열 객체 모두 `g` 와 `n` 이 파일째 같습니다(예측대로).
- §936 의 아홉과 합치면 열넷 모두(2936 B) 원본과 바이트째 맞는 탐침 꼴이 있습니다. 차이는 다음 둘입니다.
  - 원본의 나누기 넷은 `__negdi2`·`__udivmoddi4` 를 인라인으로 두지 않고 바깥으로 부릅니다.
  - `__lshldi3` 는 `__ashldi3` 본문에 그 이름을 붙인 것입니다.
  - 받아들임은 아닙니다(D247).
- 앞 검증기(D246): `verify936` 만 다시 돌렸고, 출력이 §937 전과 바이트째 같습니다(8 / 10, 실패 둘은 커밋과 D246–D248 탓).
- 한계: SPARC 컴파일만입니다. 변형은 2.7.2 글을 손댄 재현 선택이라, 원본이 어떤 판·어떤 글이었는지는 정하지 못합니다.
- 다음: D247 의 프로젝트 저작 C 입니다. 열넷을 원본 바이트에서 쓰며, 이 절과 §936 의 꼴을 근거로 씁니다. 먼저 저작 C 의 틀을 사용자께 여쭙니다(파일 나눔·자리).

## 938. M4-SPARC-8 — D247·D249·D250: 64 비트 도우미 열넷의 프로젝트 저작 C 한 파일 탐침(코딩 전 계획, 2026-11-22; 07 변경 없음, 실기는 컴파일만)

### 938.1 사실(python; `scratch/p938/_facts1.out`, 원본 역어셈블리 `scratch/p938/_orig_dis.txt` SHA 4431e670 = `08_build/artifacts/m2p797/otool/image.txt` 의 `__negdi2:`–`_memchr:` 앞)
- 열넷은 [0xf000532c, 0xf0005ea4) 에 734 명령, 2936 B 로 이어져 있습니다. 앞은 `_strchr`, 뒤는 `_memchr` 입니다(§936.1).

| 함수 | 크기 | 명령 | `save` | 부름 자리 |
|---|---|---|---|---|
| `__negdi2` | 40 | 10 | −104 | 없음 |
| `__lshldi3`·`__lshrdi3`·`__ashldi3`·`__ashrdi3` | 76 씩 | 19 씩 | −104 | 없음 |
| `__ffsdi2` | 64 | 16 | −104 | `_ffs` 둘 |
| `__muldi3` | 212 | 53 | −104 | `.umul` 여섯 |
| `__udivmoddi4` | 1824 | 456 | −120 | `.umul` 12·`.udiv` 9·`.urem` 8 |
| `__divdi3`·`__moddi3` | 136 씩 | 34 씩 | −104·−112 | `__negdi2` 셋·`__udivmoddi4` 하나 |
| `__umoddi3`·`__udivdi3` | 40·44 | 10·11 | −112·−104 | `__udivmoddi4` 하나 |
| `__cmpdi2`·`__ucmpdi2` | 68 씩 | 17 씩 | −104 | 없음 |

- `__TEXT,__const` 는 0xf00f4a98 에서 시작하고, 그 처음 256 B 가 `__clz_tab` 꼴 표입니다(§936.1).
  - 원본에는 그 자리의 기호가 없습니다. 원본에는 지역 기호가 하나도 없으므로(`scratch/p938/_facts2.out`: SECT 기호 4436 가운데 지역 0, ABS 95), 이 사실로는 아무것도 정하지 않습니다.
- 같은 컴파일러의 §936·§937 객체는 `__text` 정렬이 2^2, `__const` 정렬이 2^3 입니다. 0xf000532c 는 8 로 나눈 나머지가 4, 0xf00f4a98 은 0 입니다(`_facts2.out`).
- 커널 빌드에서 SPARC libc 덮어쓰기는 커널 명령 줄로 컴파일됩니다. `08_build/runs/m3p935-cc/run.cmd` 458–461 행이 그 예입니다(`-imacros src/generated/meta_features.h`, 커널 `-D`·`-I`, `-g -O2 -fno-omit-frame-pointer`).
- §936·§937 에서 바이트째 맞은 꼴은 다음과 같습니다(GNU 글, 받아들이지 않음).
  - 나누기 넷: `__negdi2`·`__udivmoddi4` 를 바깥 부름으로 둔 꼴.
  - `__lshldi3`: `__ashldi3` 와 같은 본문.
  - 곱·나눗셈: longlong.h 의 C 꼴(`-DNO_ASM`).
  - 이 절의 저작 C 는 이 꼴들을 근거로 쓰되, 글은 원본 역어셈블리에서 씁니다(D247).

### 938.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_dihelp.py` + 시험; 앞 도구는 고치지 않음)
1. **저작 파일** `machdep/i386/libc/dihelp.c`(SPARC 전용, D250 자리, 이름은 이 계획에서 정함):
   - 프로젝트 저작이며 GNU·Sun 글은 쓰지 않습니다(D237·D247). 머리 주석에 "원본 SPARC 커널 바이트에서 씀" 과 판정 근거(§936–938)를 적습니다.
   - 열넷을 원본 차례로 씁니다. 표는 `static const unsigned char` 256 B 하나입니다(D249).
   - C 이름은 NeXT 컴파일러가 `_` 를 앞에 붙이므로 `_negdi2` 꼴로 씁니다.
   - 64 비트 값은 `long long` 과 높은·낮은 낱말 공용체(빅 엔디언)로 다룹니다.
   - `#include` 는 두지 않고 홀로 섭니다.
2. **탐침 스테이지**: 반복마다 `08_build/runs/tools/m4p938-pNN-stage` 하나입니다(gitignore).
   - `m3p935-stage` 의 사본에 저작 파일 하나를 더한 것입니다. 사본은 앞 스테이지와 매니페스트로 맞댑니다.
3. **명령**: 반복마다 run `m4p938-sparc-pNN` 하나, 2 RUN(`-M` 다음에 컴파일)입니다.
   - 줄은 커널 명령 줄(m3p935-cc 의 libc 줄)과 같고, 원본 파일 이름과 출력 이름만 다릅니다(`stage/P938pNN__dihelp.o`).
4. **비교**: 객체 하나를 L1 로 맞댑니다. `__text` 는 0xf000532c 에, `__const` 는 0xf00f4a98 에 고정합니다.
   - 관문:
     - MH_OBJECT, SPARC, 빅 엔디언.
     - 절은 겹치지 않고 정확히 `__TEXT,__text` 2936 B(정렬 2^2 이하) + `__TEXT,__const` 256 B(정렬 2^3 이하).
     - STABS 를 뺀 기호 목록이 정확히 다음과 같음. ABS·COMMON·별칭·다른 지역 기호는 없음.
       - 열넷의 바깥 정의: 원본과 같은 절 안 자리(0xf000532c 에서의 거리), 다음 기호까지의 크기가 원본과 같음.
       - `__const` 0 의 지역 기호 하나(표).
       - 정의되지 않은 기호 `{_ffs, .umul, .udiv, .urem}`.
     - 부름 짜임(누가 무엇을 부르는지)이 원본과 같음.
   - 함수 열넷 모두 MATCH 이고, 표 256 B 가 원본과 같아야 supported 입니다.
   - 같은 파일 안의 부름(`__divdi3` → `__negdi2` 등)은 어셈블러가 풀든 재배치로 남든 원본 낱말과 맞대어 봅니다.
5. **반복**: 맞지 않으면 다른 함수와 그 차이(낱말 단위)를 보고 저작 C 를 고쳐 다음 반복으로 갑니다.
   - 반복은 최대 8 번입니다(실기 한 번 약 15 초). 8 번 안에 다 맞지 않으면 멈추고, 맞은 것·남은 차이를 보고합니다.
   - 반복마다 다음 셋을 `scratch/p938/iter/pNN/` 에 남깁니다(덮어쓰지 않음). 기록(09_validation)은 마지막 반복만 두 번 비교해 둡니다.
     - 저작 파일 사본.
     - 비교 JSON(함수마다 다른 낱말 자리).
     - 한 줄 요약(`scratch/p938/iter.tsv`).
   - 저작 파일에는 함수마다 원본 주소와 그 꼴의 근거(역어셈블리 줄)를 주석으로 둡니다.

### 938.3 판정(미리 정함)
- 함수마다 MATCH / DIFF, 표 같음 / 다름, 객체 전체 supported / not supported 를 냅니다.
- 받아들임(07 에 넣기, 링크 차례)은 다음 절에서 따로 합니다.

### 938.4 하지 않는 것
- 07 을 바꾸지 않습니다(탐침 스테이지만).
- `libgcc2.c`·`longlong.h` 글을 저작 파일에 옮기지 않습니다.
- 깃발·컴파일러를 바꾸지 않습니다.

### 938.5 검증·한계·다음
- **독립 검증기** `scratch/p938/verify938.py`(프로젝트 모듈을 들이지 않음):
  - 스테이지(= `m3p935-stage` + 저작 파일), 명령 줄(스스로 만듦), run 무결성을 봅니다.
  - 객체를 스스로 읽어 2936 B 낱말과 256 B 표를 원본과 맞댑니다(재배치 자리는 원본 기호 주소로).
  - 저작 파일과 GNU 글(`libgcc2.c`·`longlong.h`)의 닮음을 미리 정한 방법으로 걸러 봅니다. 저작을 증명하는 것은 아니며, 걸러 보는 것입니다.
    - 정규화: 주석을 지우고 공백 줄기를 빈칸 하나로, 앞뒤 공백을 지웁니다.
    - 같은 줄 가운데 빈칸을 뺀 글자가 16 자 이상인 줄은 0 이어야 합니다.
    - 그보다 짧은 같은 줄은 목록으로 기록합니다.
  - 기록 재현, 07·앞 도구 불변(SHA), 계획 접두를 봅니다.
  - 자체 시험은 객체에 있는 종류마다 하나씩 둡니다: 일반 낱말 비트, 부름 변위 비트, 표를 가리키는 `HI22`/`LO10` 자리, 표 바이트 하나.
- **앞 검증기**(D246): `verify937` 의 본문만 다시 돌립니다.
  - 본문은 `verify937.py` 의 `# 10.` 앞까지에 끝 줄 두 줄을 붙인 것이며, `scratch/p938/verify937_body.py` 로 단정하며 만듭니다. 그래서 `verify936` 은 부르지 않습니다.
  - §938 시작 전 출력은 `scratch/p938/verify937-pre938.out` 입니다(9 / 10; D249·D250 으로 `documents` FAIL).
  - 예측: 본문 출력은 그 처음 아홉 검사 줄과 같고, 다음 하나만 바뀝니다. 끝 줄은 `FAILURES 7 / 9` 입니다.
    - `unchanged` 가 OK → FAIL(정보 꼬리 없음). 새 도구·시험 둘이 `git status` 목록에 더해지기 때문입니다(`verify937.py:312–315`).
- **회귀**: 앞 도구를 고치지 않으므로 하지 않습니다.
- **한계**: SPARC 컴파일만 합니다. 저작 C 는 바이트가 같아도 원래 글을 정하지 못합니다. 라이선스 판단(GNU 구조와의 닮음)은 사용자의 몫입니다.
- **다음**: supported 이면 받아들임(07 SPARC 덮어쓰기, 링크 차례 `strchr`–`memchr`, PROVENANCE·MODIFICATIONS)을 계획합니다.

### 938.6 교차검토(codex, 코딩 전, 2026-11-22; gpt-6.1-sol, 읽기 전용) 판정
- 제 오류(먼저):
  - 초안 938.5 의 앞 검증기 예측이 틀렸습니다. 새 도구를 더하면 `verify937` 의 `unchanged` 가 FAIL 이 되는데, 이것을 빠뜨렸습니다(아래 2).
  - `verify937` 을 통째로 돌리면 `verify936` 까지 부르므로, D246 의 "본문만" 이 아닙니다(아래 3).
  - 지역 기호 셈은 따로 돌린 것이라 사실 스크립트에 없었습니다(아래 1).

| # | codex 주장 | 내 검증 | 판정 |
|---|---|---|---|
| 1 | 938.1 사실 맞음; 지역 기호 셈의 재현 근거가 없음; "부름 자리" 로 쓸 것 | `facts2.py` 를 새로 써 셈(`_facts2.out`: SECT 4436, 지역 0) | ✅ 채택 |
| 2 | `verify937` 의 `unchanged` 는 `git status` 목록 전체를 요구하므로 새 도구가 FAIL 로 바꿈 | `verify937.py:310–316` 열람 | ✅ 채택(내 오류): 938.5 예측 고침 |
| 3 | `verify937.py` 는 `verify936` 을 다시 부름, D246 대로 본문만 돌릴 것 | `verify937.py:330` 열람 | ✅ 채택: 본문만 돌림 |
| 4 | 같은 파일 안 부름은 `inline` 없이는 부름으로 남을 것, 다만 보장은 아님 | codex 가 든 외부 URL 은 열지 않음(근거로 쓰지 않음) | ⚖️ 부분: 부름 짜임과 차례를 관문으로 봄 |
| 5 | 정렬을 관문으로 볼 것 | `_facts2.out`(같은 컴파일러 객체 정렬 2^2·2^3), `nextstep.h:402–404`(`ASM_OUTPUT_ALIGN`) 열람 | ✅ 채택: 938.2 의 4 |
| 6 | C `_negdi2` → `__negdi2`, `ffs` → `_ffs` | `nextstep.h:391–397`(`_%s`) 열람(§937.6 과 같음) | ✅ 사실 |
| 7 | `long long` 은 같은 바이트를 보장하지 않음; 부호·캐스트·널 포인터 형을 지킬 것 | 원본 `__ffsdi2` 가 두 낱말을 돌려줌(`_orig_dis.txt` 의 `__ffsdi2` 끝 `mov %l0,%i0; mov %l1,%i1`) | ✅ 채택: 쓸 때 지킴, 판정은 실기 |
| 8 | `-imacros` 는 매크로만; 문자열·표가 다른 절을 만들 수 있음 | 관문의 "정확히 두 절" 이 이를 잡음 | ✅ 채택(관문에 들어 있음) |
| 9 | 관문·자체 시험을 넓힐 것(CPU·엔디언·기호 목록·자리·`HI22`/`LO10`·표 바이트) | 초안 관문 열람 | ✅ 채택: 938.2 의 4, 938.5 |
| 10 | GNU 줄 비교는 걸러 보기일 뿐; 정규화·허용 목록을 미리 정하고, 반복마다 사본을 남길 것 | 초안 938.5 열람 | ✅ 채택: 938.5 정규화·16 자 기준, 938.2 의 5 사본 |

### 938.7 결과(2026-11-22; 기록 `09_validation/reconstruction/m4-sparc-dihelp-938-20261122.json`, SHA 21f03d30; `verify938` ALL OK 12 / 12, 0.5 초)
- 제 오류(먼저):
  - 계획: 938.6 의 셋.
  - 검증기를 만들 때 문자열 틀의 이스케이프(`\\n`)를 그대로 남겨 정규식·`split` 이 틀렸습니다. 실행 전에 단정으로 잡아 고쳤습니다.
  - 고치는 단정 하나를 너무 넓게 걸어, 맞는 두 줄까지 막았습니다.
  - 검증기 명령 줄의 경로를 `src/src/src/…` 로 잘못 만들어 첫 실행이 11 / 12 였습니다. 고친 뒤 12 / 12 입니다.
- 반복 여섯(최대 8). 저작 파일과 비교 JSON 은 모두 `scratch/p938/iter/pNN/` 에 있고, 요약은 `scratch/p938/iter.tsv` 입니다.

| 반복 | 바꾼 것(`__muldi3` 만) | `__text` | 결과 |
|---|---|---|---|
| p01 | 첫 글(원본 역어셈블리에서 씀) | 2944 | 열셋 낱말째 같음, `__muldi3` 220 B(원본 212) |
| p02 | 낮은 낱말 곱을 따로 둔 짝에 넣고 결과로 옮김 | 2944 | 같음(220) |
| p03 | 그 짝을 안쪽 블록에 둠 | 2944 | 같음(220) |
| p04 | p01 + 낮은 낱말 둘을 따로 둔 낱말로 | 2936 | 212 B, 레지스터·피연산자 차례 다름 |
| p05 | p01 + 곱 매크로의 반쪽을 `% 0x10000`·`/ 0x10000` 로 | 2936 | 212 B, 피연산자 차례 맞음, 레지스터 다름 |
| p06 | p05 + p03 의 안쪽 블록 짝 | 2936 | **supported**: 열넷 MATCH, 표 256 B 같음, OBJECT_MATCH |

- p06(`scratch/p938/iter/p06/dihelp.c`, 463 줄, SHA 776a1bcd): 관문을 모두 통과했습니다.
  - MH_OBJECT, SPARC, 두 절(`__text` 2936 B 정렬 2^2, `__const` 256 B 정렬 2^3).
  - 기호는 열넷이 원본 자리에, 표의 지역 기호 하나, 정의되지 않은 기호 넷입니다.
  - 재배치는 바깥 부름 37, 파일 안 부름 10, 표 `HI22`·`LO10` 셋씩입니다.
  - 비교 셋(반복 비교, 두 번 비교)이 바이트째 같습니다.
- GNU 글 걸러 보기(938.5):
  - 16 자 이상의 같은 줄은 0 이고, 같은 짧은 줄은 83(`{`, `return 0;`, `q0 = 0;` 따위)입니다.
  - 변수 이름 `d0`·`n1`·`q0`·`q1` 은 이 나눗셈 알고리즘의 흔한 표기와 같습니다.
  - 바이트를 맞추려면 식의 꼴(곱의 반쪽을 `%`·`/` 로, 낮은 곱을 따로 둔 짝에)이 원본 컴파일러 입력과 같아야 했습니다. 그 꼴이 GNU 구조와 닮았는지의 라이선스 판단은 사용자의 몫입니다.
- 앞 검증기(D246): `verify937` 의 본문만 다시 돌렸습니다. 예측대로 `unchanged` 만 OK → FAIL(새 도구 둘), `FAILURES 7 / 9` 입니다.
- 한계: SPARC 컴파일만입니다. 링크·부팅은 하지 않았습니다. 바이트가 같아도 원래 글을 정하지 못합니다.
- 다음: 받아들임(07 SPARC 덮어쓰기 `07_kernel/v183.34/sparc/src/machdep/i386/libc/dihelp.c`, 커널 링크 목록의 `strchr`–`memchr` 사이 자리, PROVENANCE·MODIFICATIONS, 226 객체 회귀). 그 전에 사용자께 받아들임 여부를 여쭙니다.

## 939. M4-SPARC-9 — D251 반영: 64 비트 도우미 저작 C `dihelp.c` 를 SPARC 덮어쓰기로, 226 + 6 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-11-22; 실기는 컴파일만, 07 본 트리 불변)

### 939.1 사실(python; `scratch/p939/_facts1.out`)
- **결정**: D247(저작 C), D249(한 파일, 원본 차례), D250(`machdep/i386/libc/` 의 SPARC 전용 새 파일, 링크 차례 `strchr`–`memchr`), D251(받아들임).
- **받아들일 글**: §938 p06 `scratch/p938/iter/p06/dihelp.c`(463 줄, SHA 776a1bcd).
  - 탐침 객체는 `08_build/runs/m4p938-sparc-p06/out/P938p06__dihelp.o`(SHA cef567dc, 10896 B)이고, 기록 21f03d30 에서 supported 입니다.
  - 탐침 스테이지 경로는 `src/machdep/i386/libc/dihelp.c` 로, 받아들일 경로와 같습니다. 탐침 명령 줄은 `m3p935-cc` 의 libc 줄과 원본·출력 이름만 다릅니다.
- **07 쪽**:
  - 07 본 트리에 이 파일이 없고, x86 G1X 목록에도 없습니다. 그래서 SPARC 덮어쓰기는 `replaced` 가 아니라 `added` 가 됩니다.
  - 지금 `m3p935-stage` 는 파일 891, `replaced` 67, `added` 9 이고 매니페스트 SHA 는 f90f31b1 입니다.
  - `SPARC_C` 42 항목, `stage_sparc.py` 3508 줄(d76a6446), 시험 70 입니다.
  - SPARC 덮어쓰기 파일은 `sparc/src` 에 60 입니다.
  - PROVENANCE 1340 줄, MODIFICATIONS 875 줄, `v183.34/README.md` 60 줄, DECISIONS 255 줄(마지막 D251)입니다.
- **전체 run `m3p935-cc`**:
  - RUN 462, EXPECT 232 이고, libc 여섯이 끝에 있습니다(RUN 450–461, EXPECT 226–231).
  - 차례는 `index`·`strcat`·`strrchr`·`strchr`·`memchr`·`strncat` 이며, 원본 자리 차례와 같습니다.
  - `strchr` 컴파일 줄은 RUN 457 이고, `memchr` 의 `-M` 은 458 입니다.
  - 실기 1 분 40 초, §935 회귀(90 출력)는 23 초였습니다(파일 시각, python).
- **출력 이름**: x86 목록 키(`L2_nnn`)가 없으므로 새 키를 정합니다. `S4_001`(SPARC M4 고유 단위 첫째)로, 출력은 `V939__S4_001__dihelp.o` 입니다.

### 939.2 방법(§935 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_dihadopt.py`)
1. **07 기록**(`scratch/p939/write939.py`; PROVENANCE·MODIFICATIONS·README 는 고치기 전 `scratch/p939/*.before939`):
   - 새 파일 `07_kernel/v183.34/sparc/src/machdep/i386/libc/dihelp.c` = p06 바이트 그대로입니다. 글을 바꾸면 줄 번호(STABS)가 바뀌어 객체가 탐침과 달라지므로, 표지 줄은 더하지 않습니다. 머리 주석이 이미 plan 938·D247·D249·D250 을 적고 있습니다.
   - 07 본 파일이 없으므로 차이 파일(`06_reconstruction/evidence`)은 두지 않습니다.
   - PROVENANCE 끝 한 행(일곱 칸):
     - 종류 `authored`.
     - 판 'D024 (written from the original bytes; no reference text); new SPARC-only file (no 07 main file); D237, D247, D249, D250, D251'.
     - 원 경로 '(none; written from the original bytes)'.
     - 고지 칸: 'authored for this project (D024, D027); GNU-text screen (plan 938.5): no shared line of 16 or more characters with libgcc2.c/longlong.h; the expression shapes that the bytes require resemble the GNU libgcc2.c structure; licence judgement is the user's (D251)'.
     - 바뀜 칸 '2026-11-22 plan 939 (D251): …; file SHA-256 …'.
     - 증거 칸: §936·§937·§938 기록과 이 절의 반영 기록.
   - MODIFICATIONS 끝 한 행(경로를 백틱으로 한 번).
   - `v183.34/README.md` 46 행 끝에 한 문장을 둡니다(줄 수 그대로, `--plan 939`). 디렉터리 경로 `sparc/src/machdep/i386/libc/` 는 쓰지 않고 "같은 디렉터리의 `dihelp.c`" 로 씁니다. §935 의 `readme_ok`(`m4_sparc_libcadopt.py:112–120`)가 README 전체에서 그 경로가 한 번이기를 요구하므로, 경로를 적으면 회귀가 깨집니다.
2. **`stage_sparc.py`**(더하기만):
   - `SPARC_C` 에 `src/machdep/i386/libc/dihelp.c`: 939 를 더합니다(43 항목). 머리 설명에 Plan 939 문단을 둡니다.
   - 상수: `STAGE_935`·`STAGE_935_SHA`(f90f31b1…), 탐침 스테이지 `m4p938-p06-stage` 의 파일 SHA(776a1bcd…).
   - `precheck_939`:
     - `m3p935-stage`(매니페스트 SHA 고정)의 경로에 `dihelp.c` 하나만 더해지고, 나머지 내용은 모두 같음.
     - `dihelp.c` = 탐침 스테이지 파일(바이트, SHA 고정).
     - 출처는 SPARC 덮어쓰기.
   - 사슬 셋 맨 앞에 `PLAN >= 939` 를 둡니다: 시험 스테이지 `STAGE_935`, 사전 검사 `precheck_939`, 관문 `(935, STAGE_935)`. 관문은 61 이고 새 이름은 `sparc935` 입니다. 허용 계획에 939 를 더합니다.
   - 시험(`test_stage_sparc.py`, 더하기만): `test_precheck_939` 의 양성·음성(다른 파일 바뀜, `dihelp.c` 한 바이트 바뀜, 출처 다름, 바탕 매니페스트 바뀜, 경로 하나 빠짐·더함)과, 939 앞의 허용 계획 모두에서 `dihelp.c` 가 `skip` 임을 봅니다. 70 → 71.
3. **스테이지** `m3p939-stage`(`--plan 939 stage`; `replaced` 67·`added` 10), **관문** `08_build/artifacts/m3p939/gates/gates.json`(`--plan 939 gates`; 이름 = §935 의 60 + `sparc935`, 모두 참).
4. **명령** `m3p939-cc`(새 도구 `cmd`):
   - `m3p935-cc.cmd` 의 줄에서 출력 앞머리 `V935__` 만 `V939__` 로 바꿉니다.
   - `strchr` 의 컴파일 줄(RUN 457) 바로 뒤에 `dihelp` 의 `-M`·컴파일 줄 둘을 끼우고, `strchr` 의 EXPECT 뒤에 EXPECT 하나를 끼웁니다.
   - `dihelp` 줄은 §938 p06 줄과 출력 이름(`P938p06__dihelp.o` → `V939__S4_001__dihelp.o`)만 다릅니다.
   - 결과는 RUN 464, EXPECT 233 이고, 도구가 토큰 대응을 단정합니다.
5. **실기** `scratch/p939/run939.sh`(§935 꼴):
   - gnfsd·LOCK 을 확인합니다.
   - 지문 앞 = §938 p06 뒤(`08_build/artifacts/m4p938/p06-tools-post.txt`)이고, 지문 뒤 = 앞이어야 합니다.
   - 상태 464 줄이 차례대로 모두 0 이어야 합니다.
6. **반영 비교**(새 도구 `compare`; 앞 도구는 들이되 고치지 않음):
   - 전역: 07 파일 = p06 바이트, 이미지·기록(§935 반영·§938) SHA, 지문, 스테이지 매니페스트(`plan` 939, 바탕 고정 SHA, `test_stage` `m3p935-stage`, 사전 검사 셋 참, `dihelp.c` 가 `added` 에 한 번), 관문.
   - run 무결성(§935 검사).
   - **232 객체**: `m3p935-cc` 의 같은 단위 객체와 짝마다 파일째 같아야 합니다. 명령 번호를 대응해 상태의 종료 값·`.err`·`.out` 도 같아야 합니다(0–457 은 같은 번호, 옛 458–461 은 새 460–463). 상태 줄의 번호는 run 마다 따로 차례를 봅니다.
   - `m3_sparc_wide.compare` 는 x86 목록에서 나온 고정 사전을 쓰므로 `S4_001` 을 다루지 못합니다. 그 도구의 도움 함수만 쓰고, 비교 전체는 새 도구가 합니다. 뒤의 M7 링크는 받아들인 원본 차례를 따로 지켜야 합니다(명령 차례만으로는 링크가 되지 않음).
   - **`dihelp`**: §938 p06 객체와 파일째 같아야 하고, `-M`·컴파일의 `.out`·`.err` 가 p06 run 의 것과 같아야 합니다. 판정은 `m4_sparc_dihelp` 의 `gates`·`judge` 로 supported 여야 합니다.
   - 집계: M4 장부 받아들임은 6 → 20(열넷, 모두 OBJECT_MATCH)이고, M5 는 §935 기록 그대로입니다.
   - 문서: PROVENANCE 행 하나, MODIFICATIONS 경로 한 번, README 46 행에 이 문장 한 번, D251 행.
   - 기록 `09_validation/reconstruction/m4-sparc-dihelp-adopt-20261122.json`(두 번 같음).
7. **시험** `test_m4_sparc_dihadopt.py`: 명령 대응(접두 틀림·끼운 자리 틀림·EXPECT 빠짐), 번호 대응, 받아들임 조건(파일째 같음 요구).
8. **회귀**: `stage_sparc.py` 를 고치므로 §935 회귀 스크립트(`scratch/p935/regress.py`) 꼴로 다시 돌립니다. 대상은 §935 의 86 + §935 반영 비교 = 87 입니다.
   - 도구 칸 밖이 기록과 같아야 합니다(§935 의 예외 규칙 그대로).
   - 도구 칸 차이는 `stage_sparc.py` 하나만 허용합니다.
   - §936–938 도구는 `stage_sparc.py` 를 들이지 않으므로 대상이 아닙니다(전수 grep 으로 확인).
9. **독립 검증** `scratch/p939/verify939.py`(프로젝트 도구를 들이지 않음, 시간에 기대지 않음):
   - 07 본 트리 불변. 덮어쓰기 = p06 바이트. PROVENANCE·MODIFICATIONS·README 는 보존본 접두 + 이 절의 것만입니다.
   - 스테이지 = `m3p935-stage` + `dihelp.c`. 관문 이름 집합, 지문, run 무결성, 명령 줄을 스스로 만듭니다.
   - 232 짝, `dihelp` 객체 = p06 객체 + 스스로 읽은 낱말·표 비교, 자체 시험.
   - 기록 재현, 도구(바뀐 것은 `stage_sparc.py`·그 시험뿐이고 새 도구·시험이 있음), 회귀 출력, 계획 접두, DECISIONS.
   - **앞 검증기**(D246): `verify938` 의 본문(1–11 절)만 다시 돌립니다(`scratch/p939/verify938_body.py`).
     - §939 전 출력은 `scratch/p939/verify938-body-pre939.out`(10 / 11; D251 로 `documents` FAIL)입니다.
     - 예측: `unchanged` 만 OK → FAIL(07 의 PROVENANCE·MODIFICATIONS·README·새 파일, 새 도구 둘), 끝 줄 `FAILURES 9 / 11`, 나머지 검사 줄은 같은 글입니다.
     - 그 실패한 `unchanged` 로는 불변을 보이지 못하므로, `verify939` 가 SHA 로 따로 봅니다: `verify938.py`·그 기준 출력, §936·§937·§938 기록, 탐침 객체·스테이지 파일.

### 939.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, x86·m68k 컴파일, 링크, 커밋, 다른 M4 단위.
- 앞 도구·앞 기록·앞 검증기는 고치지 않습니다. `stage_sparc.py` 와 그 시험만 고칩니다.

### 939.4 교차검토(codex, 코딩 전, 2026-11-22; gpt-6.1-sol, 읽기 전용) 판정
- 제 오류(먼저): 초안대로 README 에 `dihelp.c` 전체 경로를 적으면 §935 반영 비교의 `readme_ok` 가 거짓이 되어 회귀가 깨졌을 것입니다(아래 1).

| # | codex 주장 | 내 검증 | 판정 |
|---|---|---|---|
| 1 | §935 `readme_ok` 는 README 전체에서 `sparc/src/machdep/i386/libc/` 가 한 번이기를 요구함 | `m4_sparc_libcadopt.py:112–120` 열람(119 행 `== 1`) | ✅ 채택(내 오류): 939.2 의 1 |
| 2 | 바탕에 없는 `SPARC_C` 파일은 `added` 로 들어가고, 앞 계획에서는 `skip`; 앞 시험의 셈은 자기 계획까지만 봄 | `stage_sparc.py:2193–2197`(`plan < SPARC_C[rel]` → `skip`), `2235–2236`(`replaced if exists else added`), `test_stage_sparc.py:2894–2899`(허용 계획 가운데 935 앞 46 개만 셈) 열람 | ✅ 채택: 앞 계획 `skip`·경로 빠짐·더함 음성 시험 더함 |
| 3 | p06 바이트 그대로가 맞고, 전체 run 객체가 같을 것은 실기로 보일 일 | 탐침 명령 파일 3 행 열람(§938 에서 맞댐), 판정은 실기 | ✅ 사실(판정은 실기) |
| 4 | `m3_sparc_wide.compare` 는 고정 사전이라 `S4_001` 을 못 다룸; M7 은 차례를 따로 지켜야 | `m3_sparc_wide.py:250–257`(`by_base[base]`) 열람 | ✅ 채택: 939.2 의 6 |
| 5 | 끼움 뒤 번호 대응(458–459 새, 옛 458–461 → 460–463), 상태 줄은 run 마다 따로 | `m5_sparc_vuadopt.py:171–172`(`log(logd, k)` 가 번호를 받음) 열람; 셈은 도구에서 단정 | ✅ 채택: 939.2 의 6 |
| 6 | 회귀 87, `verify938` 본문은 기준과 같고 `unchanged` 만 뒤집힘 | 내 기준 출력(10 / 11)과 그 검사들의 입력(얼린 스테이지·run·기록)을 939.1 에서 봄 | ✅ 사실(검증기에서 다시 봄) |
| 7 | 문서 검사는 자기 행만 고정(뒤에 더함 허용); D246 의 얼린 증거 SHA 검사를 함께 둘 것 | `m4_sparc_libcadopt.py:328–336`(행을 자기 경로로 고름) 열람 | ✅ 채택: 939.2 의 9 |

### 939.5 결과(2026-11-23; D251 반영; 기록 `09_validation/reconstruction/m4-sparc-dihelp-adopt-20261123.json`, SHA 83d83238; `verify939` ALL OK 13 / 13, 0.7 초)
- 제 오류(먼저):
  - 계획 단계: README 경로 함정(939.4).
  - 시험 기대 셋:
    - `test_precheck_939` 의 "첫 다른 경로" 를 `src/…` 로 짐작했습니다(실제 `components/…`).
    - 경로가 빠진 경우 `precheck_939` 의 오류 글이 빈 목록이었습니다(새 코드의 글만 고침).
    - 검증기에서 시험 메서드 앞 줄바꿈 수를 둘로 짐작했습니다(실제 하나).
  - 도구 초안에서 `dihelp` 의 명령 상태 칸을 `status` 로 두어, 판정 결과의 `status` 와 겹쳤습니다. 실행 전에 `cmd_status` 로 고쳤습니다.
  - 사실 스크립트에서 EXPECT 거르기와 관문 파일 꼴을 잘못 짐작했습니다(다시 돌림).
  - 날짜가 바뀌어(2026-11-23) 기록·07 행의 날짜는 계획 초안의 2026-11-22 가 아니라 2026-11-23 입니다.
- 07:
  - 새 파일 `07_kernel/v183.34/sparc/src/machdep/i386/libc/dihelp.c` 는 p06 바이트 그대로입니다(776a1bcd, 463 줄).
  - PROVENANCE 1340 → 1341(`authored` 한 행), MODIFICATIONS 875 → 876, README 46 행 끝에 한 문장(61 분할 줄 그대로, libc 디렉터리 경로는 한 번 그대로)을 더했습니다.
  - 07 본 트리·공통 덮어쓰기는 HEAD 그대로입니다.
- `stage_sparc.py` 는 3508 → 3539 줄입니다. 옛 줄 다섯만 바뀌었습니다(`SPARC_C` 끝 항목, 사슬 셋, 허용 계획).
  - `SPARC_C` 43 항목, `precheck_939`, 관문 61(`sparc935`, 모두 참).
  - 시험은 71 OK 입니다(새 `test_precheck_939`: 939 앞 모든 허용 계획에서 `skip`, 음성 일곱).
- 스테이지 `m3p939-stage` 는 파일 892, `replaced` 67, `added` 10, 사전 검사 3/3 입니다.
- 실기 `m3p939-cc`: RUN 464·EXPECT 233, 상태 464 줄이 모두 0, 1 분 48 초, 지문 앞뒤 같음(§938 p06 뒤와 같음).
- 반영 비교(두 번 같음): `accepted` 참.
  - 232 객체가 `m3p935-cc` 와 파일째 같고, 대응한 462 명령의 상태·`.err`·`.out` 도 같습니다.
  - `dihelp` 객체(`V939__S4_001__dihelp.o`)는 §938 p06 객체(cef567dc)와 파일째 같고, 로그도 같습니다. 판정은 supported(열넷 MATCH, 표 같음)입니다.
  - **SPARC M4 장부 받아들임 6 → 20** 입니다(열넷 모두 OBJECT_MATCH).
- 회귀: 87(§935 의 86 + §935 반영 비교) 모두 OK, 72 초입니다. 도구 칸 차이는 `stage_sparc.py` 하나뿐입니다(§932–934 는 없음).
- 앞 검증기(D246):
  - `verify938` 본문만 다시 돌렸고, 예측대로 `unchanged` 만 OK → FAIL, `FAILURES 9 / 11` 입니다.
  - 얼린 증거(§936–938 기록, p06 객체, `verify938.py`·기준 출력)는 SHA 로 봅니다.
- 한계: SPARC 컴파일만입니다. 링크 차례(`strchr`–`memchr` 사이)는 명령 차례로만 지켰으며, M7 에서 따로 지켜야 합니다.
- 다음: M4 의 다음 단위(사용자 결정)입니다.

## 940. M4-SPARC-10 — D252·D253: 앞 구간 꼬리(기호 30, 10,516 B)를 원본 바이트에서 쓴 어셈블리 한 파일로 SPARC 탐침(코딩 전 계획, 2026-11-23; 07 변경 없음, 실기는 컴파일만)

### 940.1 사실(python; `scratch/p940/_facts1.out`–`_facts4.out`)
- **범위**: [0xf0005f48, 0xf000885c), 10,516 B, 2,629 낱말입니다(SHA 6607974d…). 앞은 `_strncat`, 뒤는 `_rpause` 입니다.
- **기호 30**(원본 차례):
  - `_abs` `_bcmp` `_memcmp` `_memset` `.mul` `.umul` `.udiv` `.div` `.urem` `.rem`
  - `.stret4`=`.stret8`(같은 자리) `.stret2`
  - `__ip_umul` `__ip_mul` `__ip_umulcc` `__ip_mulcc` `__ip_udiv` `__ip_div` `__ip_udivcc` `__ip_divcc`
  - `multiply_check` `_memcpy` `_strlen` `_strcpy` `_strncpy` `_ffs` `_memmove` `_strcmp` `_strncmp`
  - §801 표(`06_reconstruction/sparc-libs-compare.tsv`)의 분류는 다음과 같습니다.
    - `System.sparc` 와 같음 13: libc 11 의 6,268 B 와 `.udiv`·`.urem` 8 B 씩.
    - 다름 4: `.umul` 256(System 540)·`.div`·`.rem` 664(684)·`_memmove` 476(480).
    - 원본 전용 13 기호: `.mul`·`.stret*`·`__ip_*`·`multiply_check`.
- **안에서만 닫히지 않는 것**:
  - `.udiv`·`.urem` 은 `b` 로 `.div`·`.rem` 몸(0xf000662c·0xf00068cc)에 들어갑니다.
  - `multiply_check` 는 바깥 `_sys_trap`(0xf0003170)으로 분기 셋(`bne`·`bne,a`·`ba`)을 합니다.
  - `multiply_check` 는 `sethi`/`or` 로 다음 둘을 싣습니다.
    - `__DATA,__data` 0xf010a7c0(16 B, 모두 0; 다음 기호 `_dk_ndrive` 0xf010a7d0; M2 자료 차례 기록의 이름 없는 항목, 부르는 곳 `multiply_check`). `[+4]`·`[+8]` 을 씁니다.
    - 자기 코드 안 주소 0xf0007158·0xf0007220.
  - 그 밖의 `sethi` 는 상수(문자열 함수의 0x7efefeff·0x81010100 꼴 마스크 등)입니다.
  - 바깥 `call` 은 없습니다.
- **해독**:
  - capstone 4 는 2,629 낱말 가운데 2,532 를 풉니다.
  - 못 푸는 97 은 python 으로 셌습니다: `mulscc` 92(`%o4,%o1,%o4` 88·`%o4,%g0,%o4` 4), `ldd [%l7],%g2` 2, `std %g2,[%l7]` 1, `rd %wim,%l3` 1, `wr %l0,%g0,%psr` 1.
  - 마지막 것은 op3 0x31(`%psr`)입니다. `facts4.py` 의 표에 `%wim` 으로 잘못 적었습니다(내 오류, 940.6 의 1). 원본 역어셈블리 0xf0007104 는 `mov %l0,%psr` 입니다.
  - `.stret4`·`.stret8` 은 같은 자리라, 구간은 29 이고 합은 10,516 B 입니다(`_facts2.out` 의 합 10,580 은 겹쳐 센 값). 원본 전용의 구간 바이트는 2,172 입니다.
  - `multiply_check` 는 0xf0007158·0xf0007220 을 바탕으로 계산된 `jmp` 를 합니다. 바탕 둘은 `%hi/%lo` 로 쓰고, 명령 자리는 모두 그대로 둡니다. `jmp; rett`·`jmp; ba`·`jmp; retl` 같은 지연 칸도 그대로입니다.
- **명령 꼴**: x86 커널은 `.s` 를 C 와 같은 `cc` 줄(`-c x.s`)로 컴파일합니다(`m3p809-g1x.cmd` 의 `.s` 다섯). SPARC 전체 run 에는 아직 `.s` 가 없습니다.

### 940.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_fronttail.py` + 시험; 앞 도구는 고치지 않음)
1. **글 만들기**(도구 `gen`):
   - 원본 바이트를 도구 안의 SPARC v7 해독기로 풀어 어셈블리 글을 씁니다. capstone 은 대조용으로만 씁니다. 출력은 `scratch/p940/iter/pNN/sparclib.s` 입니다.
   - 명령은 별칭이 아닌 정식 꼴로 씁니다(예: `or %g0,%o1,%o0`, `subcc %o0,%o1,%g0`). 분기·부름 대상은 지역 이름 `L<주소>` 로 씁니다.
   - 원본 기호 30 은 `.globl` 과 이름표로 둡니다(`.stret4`·`.stret8` 은 같은 자리에 이름표 둘).
   - 바깥 `_sys_trap` 은 이름으로 씁니다.
   - 주소를 싣는 `sethi`/`or` 는 `%hi()`·`%lo()` 로 씁니다. 자료는 `.data` 의 지역 이름표, 코드는 지역 `L<주소>` 입니다.
   - `.data` 에 0 낱말 넷(16 B)을 둡니다.
   - 머리 주석: 프로젝트 저작, 원본 바이트에서 씀(D024·D237·D253), 원본 범위.
   - 도구가 만든 글을 반복마다 손으로 고칠 수 있게 하고, 고친 곳은 기록합니다.
2. **탐침 스테이지**: 반복마다 `08_build/runs/tools/m4p940-pNN-stage` 입니다(gitignore). `m3p939-stage` 의 사본에 `src/machdep/i386/libc/sparclib.s` 하나를 더합니다. 사본은 앞 스테이지와 맞댑니다.
3. **명령**: 반복마다 run `m4p940-sparc-pNN`, 2 RUN 입니다. 줄은 `m3p939-cc` 의 libc 컴파일 줄(`strchr`, `-g -O2 -fno-omit-frame-pointer`)과 원본·출력 이름만 다릅니다.
4. **비교**:
   - L1 로 `__TEXT,__text` 를 0xf0005f48 에, `__DATA,__data` 를 0xf010a7c0 에 고정합니다.
   - 관문은 다음 넷입니다.
     - MH_OBJECT, SPARC, 빅 엔디언.
     - 절은 정확히 `__text` 10,516 B(정렬 2^2 이하) + `__data` 16 B(파일에 든 0 바이트, 정렬 2^3 이하)입니다. 다른 절은 없습니다. 16 B 는 이 후보의 선택일 뿐이며, 원본의 원래 할당 크기를 정하지는 않습니다.
     - STABS 를 뺀 기호: 30 바깥 정의가 원본 자리에 있고, 정의되지 않은 것은 `_sys_trap` 하나입니다. 지역 기호는 없어야 합니다(남은 지역 이름은 L1 의 함수 경계를 쪼갬; §938 의 이름 하나씩 관문을 그대로 쓰지 않음).
     - 이름 30 이 든 구간 29 가 모두 MATCH(`.stret4`·`.stret8` 은 한 구간)이고, `__data` 바이트가 같고, 재배치 미검증은 0 입니다.
     - 명령을 `.word` 로 적은 곳은 0 이어야 합니다. 생기면 낱말마다 까닭을 적습니다.
   - 같은 파일 안의 분기·부름은 어셈블러가 풀든 재배치로 남든 원본 낱말과 맞댑니다.
5. **반복**: 최대 8 번입니다. 다른 낱말은 자리·해독으로 보입니다. 반복마다 글·비교 JSON 을 `scratch/p940/iter/pNN/` 에, 요약을 `iter.tsv` 에 남깁니다. 마지막 반복만 두 번 비교해 기록(`09_validation/reconstruction/m4-sparc-fronttail-940-20261123.json`)으로 둡니다.

### 940.3 판정(미리 정함)
- supported 는 관문과 L1 이 모두 맞을 때입니다. 받아들임은 다음 절에서 합니다(07 덮어쓰기, 링크 차례 `strncat` 뒤).

### 940.4 하지 않는 것
- 07 변경, 링크, 커밋은 하지 않습니다. `System.sparc` 바이트는 글로 쓰지 않습니다(원본 커널 바이트에서만 씀).
- `.word` 로 명령을 통째로 적는 꼴은 쓰지 않습니다. 쓰는 것은 해독기가 정식 꼴로 쓸 수 없는 낱말에 한하며, 그 낱말 수는 기록합니다.

### 940.5 검증·한계·다음
- **독립 검증기** `scratch/p940/verify940.py`(프로젝트 모듈을 들이지 않음):
  - 스테이지, 명령 줄, run 무결성을 봅니다.
  - 객체를 스스로 읽어 10,516 B 낱말과 `__data` 를 원본과 맞댑니다(재배치 자리는 원본 기호 주소·고정 자리로).
  - 기호 목록, 글의 `.word` 수·정식 꼴, 반복 기록, 07·앞 도구 불변, 계획 접두를 봅니다.
  - 스스로 쓴 재배치 해석기는 실제로 나오는 꼴을 모두 다룹니다: `WDISP22`(부호 있는 변위, 조건·annul 비트 보존), `WDISP30`, `HI22`·`LO10` 과 `PAIR`(scattered 포함; §791 탐침에서 `sym+off` 꼴은 scattered 로 나옴).
  - 자체 시험: 일반 낱말, `WDISP22`, `HI22`, `LO10`, `PAIR` 값, 잘못된 재배치 꼴(PAIR 빠짐)이 각각 잡혀야 합니다.
- **앞 검증기**(D246): `verify939` 본문(1–12 절)만 다시 돌립니다(`scratch/p940/verify939_body.py`).
  - §940 전 출력은 `scratch/p940/verify939-body-pre940.out`(11 / 12; D252·D253 으로 `documents` FAIL)입니다.
  - 예측: `tools` 만 OK → FAIL(10_tools 의 새 도구·시험), 끝 줄 `FAILURES 10 / 12` 입니다.
  - `verify939.py`·본문 파일·기준 출력의 SHA 를 고정하고, 본문 = `verify939.py` 의 12 절 앞 + 끝 두 줄임을 봅니다.
- **기록**: 글은 "원본 바이트에서 해독기로 만든 재구성" 으로 적습니다(되찾은 원래 소스가 아님). 이미지·범위·해독기·글 SHA, 주소 바꿈(`%hi/%lo`·지역 이름)과 손 고침을 기록합니다.
- **한계**: SPARC 컴파일만입니다. 바이트가 같아도 원래 글은 정하지 못합니다. `__data` 의 크기(12–16)는 바이트가 정하지 못합니다.
- **다음**: supported 이면 받아들임을 여쭙니다.

### 940.6 교차검토(codex, 코딩 전, 2026-11-23; gpt-6.1-sol, 읽기 전용) 판정
- 제 오류(먼저):
  - 해독 하나를 틀렸습니다: `0x818c0000` 은 `wr %l0,%g0,%psr`(op3 0x31)이며 `%wim` 이 아닙니다(아래 1).
  - `facts4.py` 의 앞보기는 레지스터 덮어쓰기를 보지 않아, 일부 접근을 덜 된 높은 주소 기준으로 적었습니다(아래 5). 결론(주소인 `sethi` 둘)은 그대로입니다.
  - 관문 초안이 지역 이름을 허용하고 "함수 30" 으로 셌습니다(아래 9).
  - 자료 크기를 12–16 으로 열어 두었습니다(아래 4).

| # | codex 주장 | 내 검증 | 판정 |
|---|---|---|---|
| 1 | `0x818c0000` 은 `wr …,%psr` | `qemu-sparcstep/disas/sparc.c:1006–1008`(op3 0x31 = `%psr`), `image.txt:5259` 근처 0xf0007104 `mov %l0,%psr` 열람 | ✅ 채택(내 오류) |
| 2 | 기호·분류 맞음, 합 10,580 은 겹쳐 셈 | `_facts2.out`(`.stret4`=`.stret8`), python 셈 10,516 | ✅ 사실 |
| 3 | `.udiv`·`.urem` 분기, `_sys_trap` 분기, 바깥 `call` 없음 맞음 | `image.txt` `.udiv`/`.urem` 줄 열람(`b 0xf000662c`·`b 0xf00068cc`) | ✅ 사실 |
| 4 | 자료 창과 원본 할당 크기는 다름; 이 후보는 정확히 16 B 로 | M2 기록 항목(이름·주인·`cap_end` 없음) 열람 | ✅ 채택 |
| 5 | 글자 낱말 표는 없고, 실행 디스패치 표(바탕 0xf0007158·0xf0007220)가 있음; 앞보기의 약점 | `image.txt` 0xf000712c `jmp %g1+%g2`, 0xf00071dc–e0 열람 | ✅ 채택 |
| 6 | NeXT SPARC `cc` 는 `.s` 에 cpp 를 돌림, `-g` 는 텍스트를 더하지 않음 | `scratch/p792/src/asm_pp_sparc.s:3`, `m0p792-abi2.cmd:32`, otool 출력(`add 0x5,%i0,%o0`) 열람 | ✅ 사실 |
| 7 | `.` 이름 전역·`L` 지역 빠짐·바깥 `ba` 의 DISP22 는 선례 있음 | `scratch/p791/src/c.s:14–27`, `c.o.rv.txt` 열람(scattered `HI22`/`LO10` 도 나옴) | ✅ 사실(scattered 는 내가 더 봄) |
| 8 | 특권 명령·`jmp; rett` 등은 실제 어셈블러로만 확인됨 | `image.txt` 0xf000710c–10 `jmp %l2; rett %l2+4` 열람 | ✅ 채택(텍스트 전체 같음으로 봄) |
| 9 | 이름 30·구간 29; 남은 지역 이름이 경계를 쪼갬 | `l1_sparc.py:295–303`(구간을 지역 기호까지 포함해 나눔) 열람 | ✅ 채택 |
| 10 | 검증기 해석기에 `WDISP22` 가 없음; 음성 시험을 넓힐 것 | `scratch/p939/verify939.py` 의 `resolve`(타입 2·3·5 만, scattered 거부) 열람, `sparc_reloc.py:17`(4 = `WDISP22`) | ✅ 채택 |
| 11 | D246 예측 맞음; 얼린 SHA·본문 추출을 볼 것; "만든 재구성" 으로 기록할 것 | 내 기준 출력(11 / 12) | ✅ 채택 |

### 940.7 결과(2026-11-23; 기록 `09_validation/reconstruction/m4-sparc-fronttail-940-20261123.json`, SHA a66295c9; `verify940` ALL OK 11 / 11, 0.6 초)
- 제 오류(먼저):
  - 사실 조사: D252 의 "13" 정의를 잘못 적었고(D253 으로 정정), `%psr` 를 `%wim` 으로 해독했습니다(940.6).
  - capstone 이 처음 못 푸는 낱말에서 멈추는 것을 놓쳐, 첫 셈이 299 낱말뿐이었습니다(낱말마다 풀도록 고침).
  - 시험 파일에 뜻 없는 줄 하나를 썼고, 지웠습니다.
  - 검증기에서 낮은 쪽 효과만 보는 PAIR 시험을 세웠습니다. PAIR 의 반쪽은 자리올림 없이는 명령 필드에 드러나지 않으므로 첫 실행의 그 시험이 거짓이었습니다. 그래서 PAIR 로 합친 전체 대상이 원본 `sethi`/`or` 짝의 주소와 같은지를 보는 검사를 해석기에 더했습니다.
  - 검증기 초안에 하는 일 없는 함수 하나를 남겼습니다(조립 때 지움).
- 반복은 **하나**(p01)로 끝났습니다.
  - 해독기가 만든 글 `scratch/p940/iter/p01/sparclib.s`(3,062 줄, SHA cb7adc15)는 다음과 같습니다.
    - 명령 줄 2,629(주석에 원본 주소·낱말), `L` 이름표 360, `.globl` 30.
    - `%hi/%lo` 짝 7(`Ldata` 5, 코드 둘), `_sys_trap` 분기 3, `.word` 0, `.data` 16 B.
  - 실기 2 명령은 모두 0 이고 stderr 는 비었습니다. 지문 앞뒤 같음(§939 뒤와 같음)입니다.
  - 객체(22a68dba)는 다음과 같습니다.
    - `__text` 10,516 B(정렬 2^2), `__data` 16 B(정렬 2^3).
    - 기호는 바깥 정의 30 이 원본 자리에, 정의되지 않은 `_sys_trap`, 지역 없음.
    - 재배치는 `HI22` 7·`LO10` 7(각 `PAIR`)·바깥 `WDISP22` 3 입니다. 파일 안 분기는 어셈블러가 풀었습니다.
  - L1 은 **OBJECT_MATCH** 이고, 구간 29 모두 MATCH, `__data` 같음입니다. 비교 셋(반복·두 번)이 바이트째 같습니다.
- 앞 검증기(D246): `verify939` 본문만 다시 돌렸습니다. 예측대로 `tools` 만 OK → FAIL, `FAILURES 10 / 12` 입니다.
- 한계:
  - SPARC 컴파일만입니다.
  - 글은 원본 바이트에서 해독기로 만든 재구성이며, 되찾은 원래 소스가 아닙니다.
  - `__data` 16 B 는 이 후보의 선택입니다.
  - 특권 명령(`rd %wim`·`wr %psr`·`rett`)과 `jmp; rett` 같은 지연 칸은 텍스트 전체 같음으로만 확인했습니다.
- 다음: 받아들임 여부를 여쭙니다. 받아들이면 07 SPARC 덮어쓰기 `sparclib.s`, 링크 차례는 `strncat` 뒤, 전체 run 입니다.

## 941. M4-SPARC-11 — D254 반영: 앞 구간 꼬리 어셈블리 `sparclib.s` 를 SPARC 덮어쓰기로, 233 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-11-23; 실기는 컴파일만, 07 본 트리 불변)

### 941.1 사실(python)
- **받아들일 글**: §940 p01 `scratch/p940/iter/p01/sparclib.s`(3,062 줄, SHA cb7adc15).
  - 탐침 객체는 `08_build/runs/m4p940-sparc-p01/out/P940p01__sparclib.o`(SHA 22a68dba)이고, 기록 a66295c9 에서 supported 입니다.
  - 탐침 스테이지 경로 `src/machdep/i386/libc/sparclib.s` 는 받아들일 경로와 같습니다. 탐침 명령 줄은 `m3p939-cc` 의 libc 줄(`strchr`)과 원본·출력 이름만 다릅니다.
- **`stage_sparc.py`**(3539 줄):
  - `overlay_kind` 는 `SPARC_C` 항목에 `.c` 만 허용합니다(2193–2197 행 단정).
  - 등록하지 않은 `.s` 는 `.c` 금지 단정을 지나 2198–2201 행의 `'header'` 로 모든 계획(811 부터)에 스테이징됩니다. 그러면 앞 계획의 관문(스테이지 재현)이 깨집니다.
  - 그래서 `.s` 를 `SPARC_C` 에 941 로 등록하고, 단정을 "939 뒤 등록된 `.s`" 만 허용하도록 넓힙니다.
- **전체 run `m3p939-cc`**: RUN 464·EXPECT 233 이고, 마지막이 `strncat`(RUN 462–463, EXPECT 232)입니다. 원본에서 `sparclib` 은 `_strncat` 바로 뒤이므로 끝에 붙이며, 명령 번호는 밀리지 않습니다.
- **앞 검증기 기준점**(D246): `verify940` 본문(1–10 절) 출력 `scratch/p941/verify940-body-pre941.out` 은 9 / 10 입니다(D254 로 `documents` FAIL).

### 941.2 방법(§939 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_ftadopt.py`)
1. **07 기록**(`scratch/p941/write941.py`; 고치기 전 보존본):
   - 새 파일 `07_kernel/v183.34/sparc/src/machdep/i386/libc/sparclib.s` = p01 바이트 그대로입니다. 표지 줄은 두지 않으며, 머리 주석이 이미 plan 940·D252·D253 을 적습니다. p01 객체에는 STABS 가 없으므로(0), 바이트 그대로 두는 까닭은 줄 번호가 아니라 탐침 객체와의 파일 같음을 그대로 지키기 위함입니다.
   - PROVENANCE 끝 한 행(`authored`, "원본 바이트에서 해독기로 만든 재구성" 과 도구·이미지 SHA, D024·D237·D252·D253·D254, 파일 SHA, 증거 §940 기록·이 절 기록).
   - MODIFICATIONS 한 행.
   - README 46 행 끝 한 문장. libc 디렉터리 경로와 `dihelp.c` 는 쓰지 않습니다(§935 `readme_ok` 와 §939 `readme_sentence_ok` 가 그 둘을 한 번씩으로 셈).
2. **`stage_sparc.py`**(더하기와 단정 하나 넓히기):
   - `SPARC_C` 에 `src/machdep/i386/libc/sparclib.s`: 941(44 항목). `overlay_kind` 의 단정을 `rel.endswith('.c') or (SPARC_C[rel] >= 941 and rel.endswith('.s'))` 로 넓힙니다.
   - 그 아래 머리 갈래의 단정도 `.s` 를 거부하도록 좁힙니다(`not rel.endswith(('.c', '.s'))`). 등록하지 않은 `.s` 가 머리로 스테이징되지 않게 하려는 것이며, 지금 덮어쓰기에 `.s` 는 없습니다(find 0).
   - 머리 설명에 Plan 941 문단.
   - 상수 `STAGE_939`·`STAGE_939_SHA`, `SPARCLIB`·`SPARCLIB_PROBE`·`SPARCLIB_SHA`.
   - `precheck_941`(m3p939-stage 경로 + `sparclib.s` 하나, 나머지 같음, = 탐침 스테이지 파일, 출처 SPARC 덮어쓰기).
   - 사슬 셋(`STAGE_939`·`precheck_941`·관문 `(939, STAGE_939)`, 관문 62, 새 `sparc939`), 허용 계획 941.
   - 시험: `test_precheck_941`(양성·음성 일곱, 941 앞 허용 계획 모두에서 `skip`, 등록되지 않은 다른 `.s` 는 여전히 거부). 71 → 72.
3. **스테이지** `m3p941-stage`(`replaced` 67·`added` 11), **관문** `08_build/artifacts/m3p941/gates/gates.json`(62, 모두 참).
4. **명령** `m3p941-cc`: `m3p939-cc` 의 줄에서 출력 앞머리 `V939__` 만 `V941__` 로 바꾸고, 끝에 §940 p01 의 `-M`·컴파일 줄(출력 `V941__S4_002__sparclib.o`)과 EXPECT 를 붙입니다. RUN 466·EXPECT 234 입니다.
5. **실기** `scratch/p941/run941.sh`: 지문 앞 = §940 p01 뒤, 상태 466 줄 모두 0.
6. **반영 비교**(새 도구, 앞 도구는 들이되 고치지 않음):
   - 233 객체가 `m3p939-cc` 와 파일째 같고, 명령 0–463 의 상태·`.err`·`.out` 이 같아야 합니다.
   - `sparclib` 객체는 §940 p01 객체와 파일째 같고, 로그도 같아야 합니다. 판정은 `m4_sparc_fronttail` 의 `gates`·`judge` 로 supported 여야 합니다.
   - M4 장부는 20 → 50(기호 30)입니다.
   - 문서 행·문장, 스테이지·관문.
   - 기록 `09_validation/reconstruction/m4-sparc-fronttail-adopt-20261123.json`(두 번 같음).
7. **시험** `test_m4_sparc_ftadopt.py`: 명령 대응, 받아들임 조건, README 문장.
8. **회귀**: §939 의 87 + §939 반영 비교 = 88. 도구 칸 차이는 `stage_sparc.py` 만입니다. §940 도구는 `stage_sparc.py` 를 들이지 않습니다(확인).
9. **독립 검증** `scratch/p941/verify941.py`(§939 꼴):
   - 07·스테이지·관문·명령·run(지문 앞 = 뒤 = §940 p01 뒤)을 봅니다.
   - 233 짝, `sparclib` 객체(스스로 해석; `WDISP22`, `HI22`/`LO10` 의 PAIR 전체 대상)를 봅니다.
   - 기록, 도구(`stage_sparc.py` 의 바뀐 옛 줄은 일곱: §939 꼴의 다섯 + 단정 두 줄), 회귀, 문서를 봅니다.
   - 앞 검증기 파일·기준 출력의 SHA 와 본문 추출이 같은지도 봅니다.
   - **앞 검증기**(D246): `verify940` 본문만 다시 돌립니다. 예측은 `unchanged` 만 OK → FAIL(07·10_tools 의 새 파일), 끝 줄 `FAILURES 8 / 10` 입니다.

### 941.3 하지 않는 것
- 07 본 트리·공통·m68k, x86·m68k 컴파일, 링크, 커밋. 앞 도구·기록·검증기는 고치지 않습니다(`stage_sparc.py` 와 그 시험만).

### 941.4 교차검토(codex, 코딩 전, 2026-11-23; gpt-6.1-sol, 읽기 전용) 판정
- 제 오류(먼저):
  - 초안은 등록하지 않은 다른 `.s` 가 여전히 머리로 스테이징되는 것을 막지 않았습니다(아래 1).
  - 바이트 그대로 둘 까닭을 STABS 로 적었으나 p01 객체에 STABS 는 0 입니다(아래 8).

| # | codex 주장 | 내 검증 | 판정 |
|---|---|---|---|
| 1 | 등록 안 된 `.s` 는 지금도 `'header'`; 머리 갈래 단정에 `.s` 거부를 더하고 옛 줄 예산을 일곱으로 | python: `overlay_kind('src/machdep/i386/libc/other.s', False, 941)` = `header`; `stage_sparc.py` 머리 갈래 단정 열람; 덮어쓰기의 `.s` 는 find 0 | ✅ 채택(내 오류) |
| 2 | 그 밖에 `.s` 를 달리 다루는 곳 없음; m68k 는 common·m68k 뿌리만 훑음 | `stage_sparc.py` `cmd_stage`(SPARC 파일은 그대로 복사, 유도 검사는 공통만), `stage_m68k.py:50` 열람 | ✅ 사실 |
| 3 | `-M` 출력은 `sparclib.o: src/src/…/sparclib.s`, 끝에 붙여 466·234 | `m4p940-sparc-p01/out/_log/00.out` 열람(§940 검증기가 이미 봄); 셈은 도구에서 단정 | ✅ 사실 |
| 4 | README·PROVENANCE·MODIFICATIONS 덧붙임은 앞 두 반영 비교를 지킴 | `m4_sparc_libcadopt.py:112–120`, `m4_sparc_dihadopt.py` 의 `readme_sentence_ok` 열람 | ✅ 사실(회귀로 다시 봄) |
| 5 | 회귀 88, 도구 칸은 `stage_sparc.py` 만, 925·929 예외 그대로 | `scratch/p939/regress.py` 열람 | ✅ 사실 |
| 6 | D246 예측(`unchanged` 만, 8 / 10) 맞음 | 내 기준 출력 9 / 10 과 그 검사 입력 | ✅ 사실(검증기에서 다시 봄) |
| 7 | 지문 앞뒤·앞 검증기 고정·본문 추출을 분명히 적을 것 | §939 꼴 | ✅ 채택 |
| 8 | p01 에 STABS 가 없음 | python: p01 객체 STABS 0, 기호 31 | ✅ 채택(내 오류) |

### 941.5 결과(2026-11-23; D254 반영; 기록 `09_validation/reconstruction/m4-sparc-fronttail-adopt-20261123.json`, SHA 67a446e8; `verify941` ALL OK 12 / 12, 0.6 초)
- 제 오류(먼저): 계획 단계 둘(941.4). 검증기에서 시험 메서드 앞 줄바꿈 수를 §939 와 같다고 짐작했습니다(실제 둘; 고친 뒤 12 / 12).
- 07:
  - 새 파일 `07_kernel/v183.34/sparc/src/machdep/i386/libc/sparclib.s` 는 p01 바이트 그대로입니다(cb7adc15).
  - PROVENANCE 1341 → 1342, MODIFICATIONS 876 → 877, README 46 행 끝에 한 문장(libc 디렉터리 경로·`dihelp.c`·`sparclib.s` 는 각 한 번)을 더했습니다.
- `stage_sparc.py` 는 3539 → 3570 줄이고, 옛 줄 일곱이 바뀌었습니다.
  - `SPARC_C` 44(유일한 `.s` 등록).
  - 등록하지 않은 `.s` 는 이제 거부합니다.
  - `precheck_941`, 관문 62(`sparc939`, 모두 참), 시험 72 OK.
- 스테이지 `m3p941-stage` 는 파일 893, `added` 11 입니다.
- 실기 `m3p941-cc`: RUN 466, 상태 모두 0, 지문 앞뒤 같음(§940 p01 뒤와 같음).
- 반영 비교(두 번 같음): `accepted` 참.
  - 233 객체가 `m3p939-cc` 와 파일째 같고, 명령 0–463 로그도 같습니다.
  - `sparclib` 객체(`V941__S4_002__sparclib.o`)는 §940 p01 객체와 파일째 같고, 로그도 같습니다. 판정은 supported 입니다.
  - **SPARC M4 장부 받아들임 20 → 50**(앞 구간 꼬리 기호 30, 모두 OBJECT_MATCH)입니다.
- 회귀: 88 모두 OK(20 초)입니다. 도구 칸 차이는 `stage_sparc.py` 하나입니다.
- 앞 검증기(D246): `verify940` 본문만 다시 돌렸고, 예측대로 `unchanged` 만 OK → FAIL, `FAILURES 8 / 10` 입니다.
- 한계: SPARC 컴파일만입니다. 글은 원본 바이트로 만든 어셈블리 재구성이며, `__data` 16 B 는 이 파일의 선택입니다. 링크 차례(`strncat` 뒤)는 명령 차례로만 지켰습니다.
- 다음: M4 의 다음 단위(사용자 결정)입니다. 앞 구간 [0xf0002000, 0xf0005248) 의 트랩 표·시작·창 처리(M4-b)가 남은 앞 구간입니다.

## 942. M4-SPARC-12 — D255: 트랩 표·시작·창 처리(앞 구간 머리, 12,872 B)를 원본 바이트에서 만든 어셈블리 한 파일로 SPARC 탐침(코딩 전 계획, 2026-11-23; 07 변경 없음, 실기는 컴파일만)

### 942.1 사실(python; `scratch/p942/_facts1.out`·`_facts2.out`)
- **범위**: [0xf0002000, 0xf0005248), 12,872 B, 3,218 낱말입니다(SHA 445d6066…). `__text` 의 맨 앞이고, 뒤는 `_index`(§935 libc)입니다.
- **기호 32**(시작 30):
  - `_scb`=`_start`(4096 B, 16 B 짜리 트랩 칸 256), `_zeros`(32), `_trapinfo`(16), `_romp`·`_dvec`·`_bootops`·`_nwindows`(4 씩).
  - `entry`(260), `_return_with_state`, `_sys_trap`=`sys_trap`(708), `st_chk_flt`, `sys_rtt`, `sr_chk_flt`, `syscall`, `machcall`, `fault`, `interrupt`(5300), `level10`.
  - `_flush_windows`, `_reset_windows`, `_flush_user_windows`, `_trash_user_windows`, `_montrap`, `_trap_ff_tcode`, `_trap_fe_tcode`, `mon_breakpoint_vec`, `_kadb_tcode`, `_set_auxioreg`, `_get_mmu_entry`, `_get_iommu_entry`.
  - 밑줄 없는 이름도 원본에서 전역입니다(원본에 지역 기호 0, §938.1).
- **글 안의 자료 낱말**: 0xf0003000–0xf000303f(`_zeros`…`_nwindows`, 16 낱말: 0 열다섯과 `_nwindows` 의 8)입니다. §940 해독기가 풀지 못하는 낱말은 이 16 과 `lda [%g0](4),%o0`(0xf0003114, op3 0x10, ASI 4) 하나뿐입니다.
- **바깥 부름·분기 48**: `_flush_writebuffers` 13, `_not_serviced` 13, `_trap` 5, `_mmu_getsyncflt` 2, 그 밖에 하나씩 열다섯입니다(`_sparc_init`·`_setup_main`·`_printf` 등). 한 자리에 이름 둘인 대상이 하나 있습니다(`_flush_poke_writebuffers`=`_flush_writebuffers_to`).
- **커널 주소를 싣는 `sethi` 452**:
  - 쓰는 곳(같은 레지스터를 rs1 로 13 비트 즉치와 함께 쓰는 다음 명령; 레지스터가 다시 쓰이거나 제어 이동의 지연 칸을 지나면 멈춤)은 한 곳 449, 두 곳 1, 없음 2 입니다. 없음 둘은 상수 0xf0000000 입니다.
  - 쓰는 꼴은 `jmpl` 259, `or` 138, 적재·저장 54 입니다.
  - 대상 주소는 범위 안 267(`sys_trap` 249, `_nwindows` 6 등)과 범위 밖 184 입니다.
  - 범위 밖 184 는 기호 85 개이고, `__data` 110·`__common` 69·`__bss` 2·`__text` 3 입니다. 모두 기호 + 0 이며, 하나만 `_kernel_stack+16216` 입니다.

### 942.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_locore.py` + 시험; §940 도구는 들이되 고치지 않음)
1. **글 만들기**(`gen`): §940 해독기에 다음 셋을 더합니다(새 도구 안에서).
   - (가) ASI 적재·저장(`lda [%rs1+%rs2]asi,%rd` 꼴).
   - (나) 0xf0003000–0xf000303f 를 `.long` 자료로 둡니다(명령이 아니라 자료 낱말이므로 `.word` 명령 폴백과 다름).
   - (다) 주소 짝을 일반화합니다.
     - 커널 주소 `sethi` 마다 쓰는 곳을 위 규칙으로 찾아, `sethi %hi(T)` 와 쓰는 곳의 `%lo(T)` 로 씁니다(T = 대상 기호 + 거리).
     - T 는 범위 안이면 그 자리의 이 파일 이름(전역 이름 또는 `L<주소>`), 밖이면 원본 기호 이름입니다.
     - 쓰는 곳이 없는 상수 둘은 `%hi(0xf0000000)` 로 둡니다.
   - 범위 밖 부름·분기·주소의 이름 고르기(고정): 대상 주소 이하의 가장 가까운 원본 기호 자리이고, 그 자리에 이름이 여럿이면 원본 기호 표 차례의 첫 이름입니다(`_eintstack`=`_kernel_stack` 이면 `_eintstack`). 거리는 `+N` 으로 씁니다. 자료는 두지 않습니다(`.data` 없음).
   - 쓰는 곳 찾기는 제어 이동의 지연 칸 뒤 명령을 보기 **전에** 멈춥니다(facts2.py 의 차례 오류를 고침). 쓰는 곳마다 원본 즉치 = `%lo(T)`, `sethi` 값 = `%hi(T)` 임을 단정합니다. 높은 반쪽을 함께 쓰는 곳(`_clk_intr` 등)도 같은 단정입니다.
   - 모든 범위 밖 기호는 정의되지 않은 바깥 기호가 됩니다.
2. **탐침 스테이지**: 반복마다 `m4p942-pNN-stage` = `m3p941-stage` + `src/machdep/sparc/locore.s` 하나입니다. 파일 이름·자리는 이 계획의 선택입니다. 받아들일 때 D 결정으로 정합니다.
3. **명령**: §940 과 같이 `m3p941-cc` 의 libc 줄(`strchr`) 꼴이고, 원본·출력 이름만 바꿉니다(2 RUN).
4. **비교**:
   - `__TEXT,__text` 를 0xf0002000 에 고정합니다.
   - 관문:
     - MH_OBJECT·SPARC·`__text` 12,872 B 하나(정렬 2^2 이하; 다른 절 없음).
     - 바깥 정의 32 가 원본 자리에 있음.
     - 정의되지 않은 기호 = 위 바깥 이름 집합(부름·분기·주소 짝의 대상).
     - 지역 기호 없음. 글의 명령 폴백 `.word` 0.
   - 구간 30 모두 MATCH, 재배치 미검증 0, 글이 생성기 출력과 같음(`generated_equal` 을 전역 조건에 넣음)이어야 합니다.
   - 정의되지 않은 이름 집합은 생성기가 정한 집합과 정확히 같아야 합니다.
5. **반복**: 최대 8 번이며, §940 과 같이 남깁니다. 기록은 `09_validation/reconstruction/m4-sparc-locore-942-20261123.json` 입니다.

### 942.3 하지 않는 것
- 07 변경, 링크, 커밋은 하지 않습니다. 범위 밖 자료(`__data`·`__common`·`__bss`)의 정의는 이 단위에 넣지 않습니다(누가 정의하는지는 M7 링크 때 봄).
- 트랩 표 정렬(4 KB)은 원본 맨 앞이라 링크 차례로 지키며, 글에 `.align 12` 를 두지 않습니다(한계에 적음).

### 942.4 검증·한계·다음
- **독립 검증기** `scratch/p942/verify942.py`(§940 꼴):
  - 스테이지, 명령, run 을 봅니다.
  - 객체를 스스로 해석해 봅니다(`WDISP22`·`WDISP30`·`HI22`/`LO10`+PAIR 전체 대상; 바깥 기호는 원본 주소로).
  - 기호, 글(자료 낱말 16 의 자리·값, 명령 줄 3,202 의 주석 낱말 = 원본), 07·도구 불변, 계획 접두를 봅니다.
  - `HI22`/`LO10` 의 전체 대상은 이웃 명령이 아니라, 원본에서 스스로 만든 "재배치 자리 → 원본 전체 대상" 표와 맞댑니다(§940 검증기의 이웃 가정은 `sethi; 분기; 지연 칸 저장` 과 높은 반쪽 공유에서 틀림).
  - 자체 시험: 일반 낱말, 바깥 `WDISP22`/`WDISP30`, 떨어진 `LO10`, `_kernel_stack+16216` 의 PAIR, ASI 비트, 글 안 자료 낱말.
- **앞 검증기**(D246): `verify941` 본문(1–11 절)만 다시 돌립니다.
  - 기준 출력은 `scratch/p942/verify941-body-pre942.out`(10 / 11; D255 로 `documents` FAIL)입니다.
  - 예측: `tools` 만 OK → FAIL(새 도구·시험), 끝 줄 `FAILURES 9 / 11` 입니다.
- **한계**: SPARC 컴파일만입니다. 글은 원본 바이트로 만든 재구성입니다. 트랩 표 정렬·파일 이름·자리와, 범위 밖 자료가 이 파일 것인지는 정하지 못합니다.
- **다음**: supported 이면 받아들임을 여쭙니다.

### 942.5 교차검토(codex, 코딩 전, 2026-11-23; gpt-6.1-sol, 읽기 전용) 판정
- 제 오류(먼저):
  - 바깥 한 번 대상 수를 열넷으로 적었습니다(실제 열다섯).
  - `facts2.py` 가 지연 칸 뒤 명령을 본 뒤에야 멈춥니다(이번 영상에서는 빠진 쓰는 곳이 없다는 것을 codex 가 보였고, 도구에서 고침).
  - 별칭 이름 고르기를 정하지 않았습니다.

| # | codex 주장 | 내 검증 | 판정 |
|---|---|---|---|
| 1 | 한 번 대상은 열다섯 | python: `_facts1.out` 40 행의 묶음 19, 한 번 15, 합 48 | ✅ 채택(내 오류) |
| 2 | 쓰는 곳 찾기는 이 영상에서 맞으나, 제어 이동 경계 검사가 늦음 | `facts2.py:35–42`(쓰는 곳을 더한 뒤에 경계 검사) 열람 | ✅ 채택: 도구에서 차례를 고치고 단정 |
| 3 | 이웃 명령으로 전체 대상을 만드는 §940 검증기 꼴은 여기서 틀림 | §940 검증기 `resolve` 의 `pair target`(k 또는 k−4 만 봄) 열람 | ✅ 채택: 942.4 |
| 4 | `_eintstack`=`_kernel_stack`; 이름 고르기를 고정할 것 | `03_original/sparc/inventory/symbols.tsv:977`·`:1930` 열람(같은 0xf0106000) | ✅ 채택: 942.2 의 1 |
| 5 | 시작 코드가 트랩 칸·`mon_breakpoint_vec` 를 실행 때 고쳐 씀; 처음 영상만 맞댐 | `image.txt` 1066·1082·1684 근처는 받아들일 때 다시 읽음; 이 탐침은 처음 영상 바이트 비교 | ⚖️ 기록(한계) |
| 6 | `lda` 의 ASI 문법은 실기로만 확인됨 | 탐침에서 낱말 `d0800080` 을 단정 | ✅ 채택 |
| 7 | 바깥 WDISP22·밑줄 없는 전역·별칭·특권 명령은 §940 선례 | §940 결과(940.7) | ✅ 사실 |
| 8 | `ba,a` 뒤의 `call` 은 따로 들어오는 길; 차례·annul 그대로 | 생성기는 낱말을 그대로 옮기므로 지켜짐; 텍스트 전체 같음으로 봄 | ✅ 사실 |
| 9 | `generated_equal` 을 전역 조건에, 참조 전부 덮기·음성 시험을 넓힐 것 | §940 도구 `cmd_compare` 의 `global_ok` 열람(`word_directives` 만 넣음) | ✅ 채택 |
| 10 | D246 예측 맞음 | 내 기준 출력 10 / 11 | ✅ 사실 |

### 942.6 결과(2026-11-23; 기록 `09_validation/reconstruction/m4-sparc-locore-942-20261123.json`, SHA 75f3bef9; `verify942` ALL OK 12 / 12, 0.7 초)
- 제 오류(먼저):
  - 계획 단계 셋(942.5).
  - 생성기에서 커널 주소가 아닌 상수 `sethi` 16 줄을 피연산자 없이 썼습니다. §940 생성기의 그 갈래를 옮기지 않은 것이며, p01 이 어셈블러에서 `Illegal operands` 16 으로 실패했습니다. 고쳐 p02 로 갔습니다.
  - 시험에서 차례 비교를 잘못 짰고, 생성기의 범위 안 대상 정렬 단정이 빠진 것을 음성 시험이 드러냈습니다(단정을 더함).
  - 검증기의 `%hi` 셈을 452 로 적었습니다(p02 에서는 모든 `sethi` 468 이 `%hi`).
- 반복 둘입니다.
  - p01: 컴파일 실패(위).
  - p02(`scratch/p942/iter/p02/locore.s`, 3,482 줄, SHA 66a7728c): supported 입니다.
    - 글: 명령 3,202 줄, 자료 `.long` 16, `.globl` 32, `%hi` 468·`%lo` 451, `.word` 0, 정의되지 않은 이름 104(`_eintstack` 등).
    - 실기 2 명령 0, stderr 빔, 지문 앞뒤 같음.
    - 객체(fb9dec35): `__text` 12,872 B 하나.
    - 재배치: 지역 `HI22`·`LO10` 267 씩, 바깥 `HI22` 183·`LO10` 184, `PAIR` 901, 바깥 `WDISP30` 45·`WDISP22` 3.
    - L1 **OBJECT_MATCH**, 구간 30 모두 MATCH. 비교 셋이 바이트째 같습니다.
- 독립 검증기는 `HI22`/`LO10` 의 전체 대상을 원본에서 스스로 만든 표(자리 901)와 맞대고, 자체 시험 일곱을 둡니다.
- 앞 검증기(D246): `verify941` 본문만 다시 돌렸습니다. 예측대로 `tools` 만 OK → FAIL, `FAILURES 9 / 11` 입니다.
- 한계:
  - SPARC 컴파일만입니다. 글은 원본 바이트로 만든 재구성입니다.
  - 처음 영상만 맞댑니다(시작 코드가 실행 때 트랩 칸·`mon_breakpoint_vec` 를 고쳐 씀).
  - 트랩 표 정렬(링크 맨 앞으로 지킴), 파일 이름·자리(`machdep/sparc/locore.s` 는 이 탐침의 선택), 범위 밖 자료의 주인은 정하지 않았습니다.
- 다음: 받아들임 여부와 파일 이름·자리를 여쭙니다.

## 943. M4-SPARC-13 — D256 반영: 앞 구간 머리 어셈블리 `locore.s` 를 SPARC 덮어쓰기로, 234 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-11-23; 실기는 컴파일만, 07 본 트리 불변)

### 943.1 사실(python; `scratch/p943/_facts.out`)
- **받아들일 글**: §942 p02 `scratch/p942/iter/p02/locore.s`(3,482 줄, 128,151 B, SHA 66a7728c)입니다.
  - 탐침 스테이지 파일 `08_build/runs/tools/m4p942-p02-stage/src/machdep/sparc/locore.s` 와 같습니다.
  - 탐침 객체는 `08_build/runs/m4p942-sparc-p02/out/P942p02__locore.o`(SHA fb9dec35)이고, 기록 75f3bef9 에서 supported 입니다.
  - 탐침 명령 줄은 `m3p941-cc` 의 libc 줄(`strchr`)과 원본·출력 이름만 다릅니다. `-M` 출력은 `locore.o: src/src/machdep/sparc/locore.s` 입니다.
- **자리**(D256): `07_kernel/v183.34/sparc/src/machdep/sparc/locore.s` 입니다. 이 자리와 07 본 트리·공통 덮어쓰기의 같은 경로에는 파일이 없습니다. 같은 디렉터리에는 SPARC 머리 일곱(07 덮어쓰기, git 추적 7)이 있습니다.
- **`stage_sparc.py`**(3570 줄):
  - `SPARC_C` 는 44 항목이고, `.s` 는 첫 계획이 941 이상인 등록 항목만 받습니다(`overlay_kind`, 계획 941). 등록하지 않은 `.s` 는 거부됩니다.
  - 그래서 `src/machdep/sparc/locore.s` 를 943 으로 등록하면 단정은 고치지 않아도 됩니다.
- **전체 run `m3p941-cc`**(명령 파일 SHA 98d9d55e): RUN 466·EXPECT 234 이고, 마지막이 `sparclib`(RUN 464–465, EXPECT 233)입니다.
  - 명령 차례는 원본 이미지 차례가 아닙니다. 이름이 같은 원본 기호가 있는 EXPECT 60 개에서, 이웃끼리 주소가 내려가는 곳이 22 곳이고 모든 짝 가운데 뒤집힌 짝이 952 입니다(맨 앞이 `mach_factor` 0xf010fc28).
  - 그래서 `locore` 는 원본에서 `__text` 맨 앞이지만 명령은 끝에 붙입니다. 명령 번호는 밀리지 않습니다. 링크 차례는 M7 링크 때 정합니다.
- **정렬**: 0xf0002000 은 4 KB 배수입니다(python 0). 트랩 표 정렬은 링크 때 시작 주소와 차례로 지킵니다(§942.3).
- **문서**: PROVENANCE 1342 줄, MODIFICATIONS 877 줄, README 61 줄(나눈 줄)입니다.
  - README 에 `locore` 는 0 번 나옵니다. libc 디렉터리 경로, `` `dihelp.c` ``, `` `sparclib.s` `` 는 한 번씩입니다.
  - PROVENANCE 에 `machdep/sparc/locore` 는 0 번입니다.
- **앞 검증기 기준점**(D246): `verify942` 본문(1–11 절) 출력 `scratch/p943/verify942-body-pre943.out`(f275ccbc)은 10 / 11 입니다(D256 으로 `documents` FAIL).
- **M4 장부**: §941 뒤 50 입니다. 이 단위의 기호는 32(구간 30)입니다.

### 943.2 방법(§941 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_lcadopt.py`)
1. **07 기록**(`scratch/p943/write943.py`; 고치기 전 보존본):
   - 새 파일 `07_kernel/v183.34/sparc/src/machdep/sparc/locore.s` = p02 바이트 그대로입니다. 표지 줄은 두지 않습니다. 머리 주석이 이미 plan 942·D024·D237·D255 를 적고, 탐침 객체와의 파일 같음을 그대로 지킵니다.
   - PROVENANCE 끝 한 행(`authored`; 도구·SHA, D024·D237·D255·D256, 파일 SHA, 증거 §942 기록·이 절 기록)입니다.
   - MODIFICATIONS 한 행입니다.
   - README 46 행 끝 한 문장입니다. libc 디렉터리 경로, `` `dihelp.c` ``, `` `sparclib.s` `` 는 쓰지 않습니다(§935·§939·§941 의 README 검사가 각각 한 번으로 셈). 문장은 `` `locore.s` `` 를 한 번 적고, 46 행 끝에 붙입니다(§941 문장 뒤).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯, §939 꼴):
   - `SPARC_C` 에 `src/machdep/sparc/locore.s`: 943(45 항목)을 넣습니다. `overlay_kind` 는 고치지 않습니다.
   - 머리 설명에 Plan 943 문단을 둡니다.
   - 상수 `STAGE_941`·`STAGE_941_SHA`(ea4401a9…), `LOCORE`·`LOCORE_PROBE`(`m4p942-p02-stage`)·`LOCORE_SHA`(66a7728c…)를 둡니다.
   - `precheck_943`: m3p941-stage 경로 + `locore.s` 하나, 나머지 같음, = 탐침 스테이지 파일, 출처 SPARC 덮어쓰기입니다.
   - Plan 943 문단은 `locore.s` 가 두 번째 등록 `.s` 라는 것과 `overlay_kind` 가 등록된 `.s` 도 `sparc_c` 로 돌려준다는 것을 적습니다. 옛 설명 줄(174 행 "only registered .s", 2205–2206 행)은 고치지 않습니다.
   - 사슬 셋(`STAGE_941`·`precheck_943`·관문 `(941, STAGE_941)`; 관문 63, 새 `sparc941`)과 허용 계획 943 을 더합니다.
   - 시험 `test_precheck_943`: 양성·음성, 943 앞 허용 계획 모두에서 `skip`, 등록되지 않은 다른 `.s` 는 여전히 거부, `sparclib.s` 는 941 그대로입니다. 72 → 73 입니다.
3. **스테이지** `m3p943-stage`(`replaced` 67·`added` 12), **관문** `08_build/artifacts/m3p943/gates/gates.json`(63, 모두 참)입니다.
4. **명령** `m3p943-cc`: `m3p941-cc` 의 줄에서 출력 앞머리 `V941__` 만 `V943__` 로 바꾸고, 끝에 §942 p02 의 `-M`·컴파일 줄(출력 `V943__S4_003__locore.o`)과 EXPECT 를 붙입니다. RUN 468·EXPECT 235 입니다.
5. **실기** `scratch/p943/run943.sh`: LOCK·gnfsd 를 먼저 봅니다. 지문 앞 = §942 p02 뒤(999e6571)이고, 상태 468 줄이 모두 0 이어야 합니다. 상태 줄 셈은 python 으로 합니다(§941 스크립트의 `grep -c` 는 옮기지 않음).
6. **반영 비교**(새 도구; 앞 도구는 들이되 고치지 않음):
   - 234 객체가 `m3p941-cc` 와 파일째 같고, 명령 0–465 의 상태·`.err`·`.out` 이 같아야 합니다.
   - `locore` 객체는 §942 p02 객체와 파일째 같고, 로그도 같아야 합니다.
   - 탐침 쪽은 `m4_sparc_locore` 의 `commands('02')`·`run_info('02', …)` 를 그대로 쓰고, 그 입력을 고정값으로 맞댑니다: 기록 75f3bef9, p02 스테이지 목록 7a47e343, 명령 파일 341c58d9, 출력 목록 22031926, 지문 999e6571, 바탕 m3p941-stage 목록 ea4401a9. 받아들임 스테이지·run 검사는 `m4_sparc_locore` 의 `stage`·`base_check` 에 맡기지 않고 새 도구에서 따로 합니다(§941 꼴).
   - 판정은 `m4_sparc_locore` 의 `gates`(정의되지 않은 이름 = 생성기 집합)·`judge` 로 supported 여야 합니다. 07 파일 = 생성기 출력도 봅니다.
   - M4 장부는 50 → 82(기호 이름 32, 구간 30)입니다.
   - 문서 행·문장, 스테이지·관문도 봅니다.
   - 기록 `09_validation/reconstruction/m4-sparc-locore-adopt-20261123.json` 은 두 번 같아야 합니다.
7. **시험** `test_m4_sparc_lcadopt.py`: 명령 대응, 받아들임 조건, README 문장입니다.
8. **회귀**: §941 의 88 + §941 반영 비교 = 89 입니다.
   - 도구 칸 차이는 `stage_sparc.py` 만입니다. §942 도구는 `stage_sparc.py` 를 들이지 않습니다(python 확인).
   - 925 예외의 기준은 `scratch/p941/re925.json` 입니다(문서 넷의 입력만 다르고, 각각 지금 파일). 929 예외는 그대로 둡니다.
9. **독립 검증** `scratch/p943/verify943.py`(§941 꼴):
   - 07·스테이지·관문·명령·run(지문 앞 = 뒤 = §942 p02 뒤)을 봅니다.
   - 234 짝과 `locore` 객체(스스로 해석; §942 검증기의 자리 → 전체 대상 표)를 봅니다.
   - 기록, 도구(`stage_sparc.py` 의 바뀐 옛 줄 다섯), 회귀, 문서를 봅니다. 앞 검증기 파일·기준 출력의 SHA 와 본문 추출이 같은지도 봅니다.
   - **앞 검증기**(D246): `verify942` 본문만 다시 돌립니다. 예측은 `unchanged` 만 OK → FAIL(07·10_tools 의 새 파일)이고, 끝 줄은 `FAILURES 9 / 11` 입니다.

### 943.3 하지 않는 것
- 07 본 트리·공통·m68k, x86·m68k 컴파일, 링크, 커밋은 하지 않습니다.
- 앞 도구·기록·검증기는 고치지 않습니다(`stage_sparc.py` 와 그 시험만).
- 범위 밖 자료의 정의와 링크 차례(트랩 표 맨 앞, 4 KB 정렬)는 M7 링크 몫입니다.

### 943.4 교차검토(codex, 코딩 전, 2026-11-23; gpt-6.1-sol, 읽기 전용) 판정
- 제 오류(먼저):
  - 첫 초안에서 같은 디렉터리의 SPARC 머리를 넷으로 적었습니다. 잘린 출력에서 센 것이었고, 끝까지 세니 일곱입니다(codex 회신 전에 고침).
  - 뒤집힌 곳 22 는 이웃끼리 내려가는 곳의 수입니다. 모든 짝으로는 952 입니다(아래 7).
  - 실기 스크립트의 상태 줄 셈을 §941 의 `grep -c` 그대로 옮기려 했습니다(아래 19).

| # | codex 주장 | 내 검증 | 판정 |
|---|---|---|---|
| 1 | `locore.s`: 943 등록만으로 `overlay_kind` 충분 | python: 메모리 안 등록 뒤 허용 앞 계획 모두 `skip`, 943 `sparc_c`, `other.s` 는 811·941·943 거부, `sparclib.s` 939 `skip`·941 `sparc_c` | ✅ 사실 |
| 2 | SPARC 디렉터리에 `.s` 특별 처리 없음 | `stage_sparc.py` `cmd_stage`(`overlay_kind` 뒤 복사, 공통만 `check_derived`) 열람; 2286–2291 행은 계획 811 사전검사(머리)이고 `locore` 는 811 에서 `skip` | ✅ 사실 |
| 3 | m68k·x86 스테이징은 SPARC 덮어쓰기를 훑지 않음 | `stage_m68k.py:50`(OVL 공통·m68k), `:667`; `stage_headers.py` 에 `v183.34/sparc` 0 건(grep) | ✅ 사실 |
| 4 | 바뀌는 옛 줄 다섯(268·2268·2269·3365·3553) | python 으로 다섯 행 열람 | ✅ 사실 |
| 5 | `test_precheck_941` 의 44 는 그대로; 174·2205–2206 행 설명 | python: 941 이하 44; 두 줄 열람 | ✅ 채택: 새 문단에 적고 옛 줄은 고치지 않음 |
| 6 | 끝에 붙이는 것이 증거와 맞음 | 943.1 사실 | ✅ 사실 |
| 7 | 22 는 이웃 내림, 모든 짝 역전은 952 | python: n 60, 이웃 22, 모든 짝 952 | ✅ 채택(내 오류) |
| 8 | §941 도구는 마지막이 `sparclib` 이라고 가정하나 941 run 에만 묶임 | `m4_sparc_ftadopt.py:190` 열람(`names[-1] == OUTNAME`, `RUN`·`BASE_CMD` 고정) | ✅ 사실: 새 도구는 `locore` 를 마지막 단위로 봄 |
| 9 | README 덧붙임은 935·939·941 검사를 지킴 | `m4_sparc_libcadopt.py:112–120`, `m4_sparc_dihadopt.py:101–108`, `m4_sparc_ftadopt.py:92–99` 열람 | ✅ 사실(회귀로 다시 봄) |
| 10 | §941 반영 비교는 도구 칸 밖에서 같게 남음 | `m4_sparc_ftadopt.py` 문서 검사가 제 행·문장만 고름을 열람; 실제 확인은 회귀 | ⚖️ 열람은 맞음, 실제는 회귀로 판정 |
| 11 | 다른 앞 비교도 공유 문서를 읽으나 행·문장으로 골라 새 예외 없음 | `m5_sparc_dsort.py:280–282`, `m5_sparc_vuadopt.py:119–121` 열람; 07 SPARC 트리를 훑는 도구 grep(`os.walk` 는 제 스테이지·run 만) | ⚖️ 열람 범위에서 맞음, 실제는 회귀로 판정 |
| 12 | 929 예외도 그대로 둘 것 | `scratch/p941/regress.py` 열람 | ✅ 채택(문구) |
| 13 | D246 예측 9 / 11 맞음 | `verify942.py` 396–421 열람(07·10_tools 상태를 정확히 맞댐); 기준 출력 10 / 11 | ✅ 사실(검증기에서 다시 봄) |
| 14 | `generated(O)` 의 미정의 집합으로 `gates`, 그리고 `judge` | `m4_sparc_locore.py` `gates`·`judge` 열람 | ✅ 사실 |
| 15 | 탐침 도우미는 p02 에 묶임; 받아들임 스테이지 검사는 따로 | `stage`·`base_check`·`stage_check` 열람(942 목록 꼴 단정) | ✅ 채택 |
| 16 | 탐침 의존 파일을 고정할 것 | python: p02 스테이지 목록 7a47e343, 지문 999e6571(앞 = 뒤 = m3p941 뒤), 명령 341c58d9, 출력 목록 22031926, 바탕 목록 ea4401a9 | ✅ 채택 |
| 17 | RUN 468·EXPECT 235·replaced 67·added 12·관문 63 | python 재계산 같음; 941 관문에 `sparc941` 없음 | ✅ 사실 |
| 18 | 장부 50 → 82(이름 32, 구간 30), 시험 72 → 73 | python: 이름 32·구간 30; §941 시험 출력 `Ran 72 tests` | ✅ 채택(문구) |
| 19 | 실기 스크립트 셈을 python 으로 | `scratch/p941/run941.sh` 20 행 `grep -c` 열람 | ✅ 채택(내 오류) |
| 20 | 구현 뒤 검증은 남음 | — | ⏭️ 기록 |

### 943.5 결과(2026-11-23; 기록 `09_validation/reconstruction/m4-sparc-locore-adopt-20261123.json`, SHA e9c12972; `verify943` ALL OK 16 / 16, 0.8 초)
- 제 오류(먼저):
  - 계획 단계 셋(943.4).
  - 실기 스크립트를 만드는 제 단정이 너무 엄격해 두 번 멈췄습니다(머리 주석 줄이 `m3p941-cc` 를 일부러 적는 것과, 그 줄의 차례를 잘못 잡은 것). 단정을 고쳐 만들었습니다.
- 07: `07_kernel/v183.34/sparc/src/machdep/sparc/locore.s`(p02 바이트 그대로, 66a7728c), PROVENANCE 1343 줄, MODIFICATIONS 878 줄, README 46 행 끝 한 문장입니다.
- `stage_sparc.py`: 3570 → 3600 줄이고 바뀐 옛 줄은 다섯입니다. 시험은 73 개 OK, 새 도구 시험은 3 개 OK 입니다.
- 스테이지 `m3p943-stage`: 894 파일(`replaced` 67·`added` 12), 사전검사 3 / 3 입니다. 관문은 63 개 모두 참입니다(새 `sparc941`).
- 실기 run `m3p943-cc`: 468 명령 모두 0, 지문 앞 = 뒤 = §942 p02 뒤입니다.
- 반영 비교(두 번 바이트째 같음): 받아들임 조건 10 이 모두 참입니다.
  - 234 객체가 `m3p941-cc` 와 파일째 같고, 명령 0–465 의 로그와 상태도 같습니다.
  - `locore` 객체는 p02 탐침 객체(fb9dec35)와 파일째 같고 로그도 같습니다. §942 판정으로 supported 입니다(관문 넷 참, 정의되지 않은 이름 104).
- **M4 장부 50 → 82** 입니다. 앞 구간 [0xf0002000, 0xf000885c) 의 원본 기호 82 가 모두 받아들여졌습니다(python, `scratch/p943/_front.out`). M4-a·M4-b(§931.2 차례)가 끝났습니다.
- 회귀: 89 건 모두 OK(44 초)입니다. 도구 칸 차이는 `stage_sparc.py` 만이고, 925·929 예외는 예측대로입니다.
- 독립 검증기는 §942 검증기의 자체 표(자리 → 전체 대상)·해석기·자체 시험을 그대로 옮겨 받아들인 객체에 씁니다.
- 앞 검증기(D246): `verify942` 본문만 다시 돌렸습니다. 예측대로 `unchanged` 만 OK → FAIL, `FAILURES 9 / 11` 입니다.
- 한계:
  - SPARC 컴파일만입니다. 글은 원본 바이트로 만든 재구성입니다.
  - 처음 영상만 맞댑니다. `__text` 맨 앞 자리와 트랩 표 4 KB 정렬, 범위 밖 자료의 주인은 M7 링크 몫입니다.
- 다음: M4 의 다음 단위(§931.2 의 M4-c, 가운데 구간의 기계 의존 C)를 여쭙니다.
