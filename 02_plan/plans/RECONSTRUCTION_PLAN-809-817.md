# 커널 소스 복원 작업계획 — 보관 §809–817

`02_plan/RECONSTRUCTION_PLAN.md` 의 §809–817(SPARC M3: 공통부 C 컴파일·대조, `machdep` 시험 머리와 D068 덮어쓰기 트리, MIG 생성물·구성 머리, `SIMPLE_CLOCK`·64 비트 `deadline`, 구성 값 목록, M3 끝 조건)를 절 번호·내용 그대로 옮긴 보관본입니다(2026-11-16, D026 방식, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 본문은 `---` 아래부터입니다.

---

## 809. M3-SPARC-1 — 지금의 07 과 SPARC 구성으로 이름 대응 공통부 C 227 객체를 컴파일·대조 (코딩 전 계획, 2026-11-13; 07·기존 표 변경 없음, 측정만)
M2 를 마쳤습니다(§808). §790.3 의 M3(머리·타입·구성, M5 의 선행 관문)를 시작합니다. m68k 의 M3 는 "지금 구성으로 이름 대응 공통부를 넓게 컴파일·대조" 하는 측정(§429)으로 시작해, 막는 머리를 드러낸 뒤 시험용 머리를 넣었습니다(§430). 이번 절은 그 첫 측정만 SPARC 에 옮깁니다. 머리를 쓰지 않고, 07 을 바꾸지 않습니다. 아래 809.2 는 codex 검토(809.5)를 반영한 최종 방법입니다.

### 809.1 사실(python, 읽기 전용; `scratch/p809/explore809.py`, 검토 재검증)
- §796 `sparc-text-objects.tsv` 의 x86 벌 contiguous 333 가운데 `.c` 이고 `i386/` 디렉터리 밖인 것 229. 그 가운데 x86 빌드 묶음 G1(`s6l4-g1a`)에 컴파일 줄이 있는 것 227, 없는 것 2(`objc-runtime/except.c`·`objc-zone.c`, G4 묶음).
- 227 의 x86 줄: 최적화 셋 `-g -O3 -fno-omit-frame-pointer` 가 모두 정확히 한 번 있습니다. 커널 C 215 는 모두 `-fwritable-strings` 가 있고, DriverKit(`07_kernel/src/driverkit/` 의 C) 12 가운데 11 은 없고 1(`driverServerServer.c`)은 있습니다.
- D183: 커널 C 는 `-g -O2 -fno-omit-frame-pointer -fwritable-strings`, DriverKit 묶음은 x86 꼴 `-g -O3 -fno-omit-frame-pointer`(쓰기 문자열 없음).
- §793 의 스테이지 `m0p793-stage`(873 파일 = x86 G1 837 + SDK SPARC 36)는 `s6l4` 당시의 07 입니다. 이번 227 의 소스 가운데 17 은 지금 07 과 바이트가 다릅니다(`kern_fork.c`·`cmu_syscalls.c`·`ufs_subr.c`·`kdp.c`·`ipc_mig.c`·`kalloc.c`·`netif.c`·`ns_timer.c`·`mach_clock.c`·`miniMon.c`·`tty.c`·`igmp.c`·`callout.c`·`kdp_udp.c`·`mach_net.c`·`nfs_subr.c`·`nfs_vfsops.c`).
- SDK SPARC 머리 45 가운데 §793 이 넣지 않은 9: `driverkit/sparc/` 3, `bsd/dev/sparc/` 6. 스테이지의 i386 짝 디렉터리는 `components/driverkit-1/driverkit/i386`·`src/bsd/dev/i386` 입니다.
- 07 의 배정 머리 `src/machdep/machine/*.h` 는 `__ppc__`·`__i386__` 분기뿐이고 그 밖이면 `#error architecture not supported` 입니다. `bsd/machine/spl.h`·`bsd/machine/reg.h` 는 `ARCH_INCLUDE` 로 `bsd/sparc/spl.h`·`bsd/sparc/reg.h` 를 가져오는데, SDK 의 `bsd/sparc/` 에는 그 둘이 없습니다. `driverkit/memcpy.c` 에는 가려지지 않은 i386 어셈블리(`rep; movsb` 등, 21·30·39 행)가 있습니다.
- x86 `-M` 의존 목록으로 센 "x86 기준 의심 객체" 169(첫 의심 머리: `architecture/i386/frame.h` 47·`machine/machspl.h` 45·07 `bsd/i386/spl.h` 33 등). SPARC 에서는 아키텍처별 include 의 길이 달라지므로 컴파일 예측이 아닙니다.
- §793 의 53 객체는 모두 227 안에 있습니다(커널 V2 49 + DriverKit V0 4: `label_subr`·`disk_label`·`audio_peak`·`audio_mix`).

### 809.2 방법(새 도구 `10_tools/reconstruction/m3_sparc_wide.py`; `m0_sparc_opt.py` 의 함수(`compare_object` 등)를 고치지 않고 가져다 씀)
1. **스테이지(지금의 07).**
   - `l2_rebuild.py prepare G1 m3p809-g1x`(HOWTOCOMPILE 5 절의 `L2_FORMS`·`L2_EXPECT`)로 지금 07 의 G1 스테이지와 x86 명령을 로컬에서 만듭니다. 실기 run 은 하지 않습니다(RID 는 등록하지 않는 스테이지 이름).
   - `m3p809-stage` = 그 스테이지 복사 + SDK SPARC 머리 45 를 i386 짝 디렉터리 옆(`…/sparc/`)에 더함. 이미 있는 파일은 바꾸지 않습니다. 매니페스트에 정확한 파일 목록·물려받은 해시·SDK 해시·크기를 적고 단정합니다.
   - `s6l4-g1a-stage` 와의 차이(파일·해시)를 기록합니다.
2. **명령.** 227 객체마다 `m3p809-g1x.cmd` 의 x86 줄에서 `-arch i386` → `sparc`.
   - 커널 C: 최적화 셋을 `-g -O2 -fno-omit-frame-pointer` 로(쓰기 문자열이 있음을 단정). 출력 `stage/W809__<base>.o`.
   - DriverKit: D183 대로 `-g -O3 -fno-omit-frame-pointer`, 쓰기 문자열 없음(있으면 뺌). 출력 `stage/W809__<base>.o`.
   - 진단 판 하나: `driverServerServer.c` 를 쓰기 문자열이 있는 채로(x86 줄 그대로) 출력 `stage/W809ws__<base>.o`. 분모(227)에 넣지 않습니다.
3. **실기 run 1 `m3p809-cc1`**(진단): `kr_run prepare → launch → wait`. 실패가 있으면 `collect` 가 거부하므로 게시되지 않습니다.
   - 로그는 그 run 의 `output.manifest` 에 해시·크기가 있는 것만 읽습니다. 명령마다 상태가 있는지, 입력 검증이 끝났는지 단정합니다.
   - 명령 실패와 기반 실패(`kr_run`·NFS 등)를 가릅니다.
   - 실패 객체마다 오류 줄을 모두 분류합니다: 없는 머리 파일(이름), `#error architecture not supported`(어느 머리), 어셈블리 등 i386 전용 구문, 그 밖. 첫 오류와 뒤따른 오류를 나눕니다. "드러난 오류의 분류" 이지 "모든 막힘의 발견" 이 아닙니다.
4. **실기 run 2 `m3p809-cc2`**: 컴파일된 객체 + 그 `-M`(SPARC 의존 목록). `prepare → launch → wait → collect` 가 성공해야 게시로 칩니다. 예상 밖 실패는 진단하고 새 RID 로 다시 돌립니다.
5. **대조.** 컴파일된 객체마다:
   - 엄격 L1(`l1_sparc --place-from-image`)과 가린 외부 구간 비교(`compare_object`)를 따로 적습니다.
   - 미정의 외부 기호(STABS·COMMON 제외) 가운데 SPARC 원본 기호표에 없는 것, 정의된 외부 `__text` 기호 가운데 SPARC 원본에 없는 것(예 `_verify_and_swap_cg`)을 정확한 이름으로 적습니다.
   - 재현 대조군: §793 의 53(커널 V2 49 + DriverKit V0 4). SPARC 의존 목록의 파일이 §793 스테이지와 같은 대조군은 §793 출력과 파일 SHA 가 같아야 합니다. 의존 파일이 달라진 대조군은 따로 적습니다.
6. **산출.** 기록 `09_validation/reconstruction/m3-sparc-wide-20261113.json`(스테이지 차이, 실패 객체·사유, 컴파일 객체의 판정, 디렉터리별 집계, SPARC 의존 목록의 머리 집계, 대조군 결과), 상세는 무시 대상 `08_build/artifacts/m3p809/`.

### 809.3 해석 규칙(미리 정함)
- 실패는 "SPARC 에 없는 머리·구성"(M3) 또는 "i386 전용 소스"(M4/M5) 의 작업 목록이지 결함 판정이 아닙니다.
- 일치는 이 구성(D183 옵션, x86 G1 의 `-D`/`-I`, x86 의 생성 구성 머리, 지금의 07)에서의 측정입니다. 일치하지 않는 객체의 원인은 이번에 가르지 않습니다. 컴파일된다는 것이 배치·구성 값이 맞다는 뜻은 아닙니다.
- 이 측정은 M3 의 정찰입니다. M3 끝 조건(아키텍처별 머리 선택, 구성·생성 코드의 재생성 명령과 해시, 원본과 맞는 구조체 변위 근거, GCC 2.7 규칙; 표준 문서 137–139 행)을 닫지 않습니다.
- 07, 기존 도구, 기존 표는 바꾸지 않습니다. 실기는 컴파일만 합니다(재부팅·커널 교체 없음).

### 809.4 하지 않는 것
- SPARC `machdep` 머리의 작성(다음 절), 구성 값 가설 시험
- `.m`·어셈블러 파일
- 07 변경, 커밋

### 809.5 codex 검토와 재검증(작업 `kgkmy7d6g`, 2026-11-13)
내 오류(먼저):
- ① x86 `-M` 목록으로 센 169·58 을 "예측" 이라고 적었습니다. SPARC 에서는 include 길이 달라지므로 "x86 기준 의심" 일 뿐입니다.
- ② §793 스테이지가 `s6l4` 당시의 07 이라는 점을 적지 않았습니다. 대상 소스 17 이 지금 07 과 다릅니다. 처음 제 대조는 스테이지 경로를 잘못 잡아 "0" 으로 나왔고, 고쳐 다시 세어 17 을 얻었습니다. 그래서 지금 07 로 스테이지를 새로 만들도록 바꿨습니다(codex 는 "고정된 G1 기준" 으로 밝히라고 권했으나, M3 의 목적에는 지금 07 이 맞다고 판단).
- ③ D183 의 DriverKit "쓰기 문자열 없음" 을 해석이 갈리는 것처럼 적었습니다. D183 은 명시적이므로 없는 판이 기준이고, 있는 판은 진단입니다.
- ④ 두 판의 출력 이름이 같아 덮어쓸 수 있었습니다.
- ⑤ 미정의 기호만 보면 i386 전용 도우미의 **정의**(`_verify_and_swap_cg` 등)를 놓칩니다.
- ⑥ `kr_run` 의 실패·게시 절차와 로그 해시 대조를 자세히 정하지 않았습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 333 → 229 → 227, 빠진 2 는 G4, 플래그 215/11/1, 예외는 `driverServerServer.c` | 내 python 같음(`m0_sparc_opt.run_lines`) | ✅ |
| 스테이지 873 = 837 + 36, SDK 45, 넣지 않은 9 와 i386 짝 디렉터리 | `explore809.py`·`find` 출력 같음 | ✅ |
| 169/58 은 x86 기준 휴리스틱, `mach/machine/thread_status.h` 는 SPARC 에서 `architecture/sparc/reg.h` 길 | 스테이지의 `bsd/machine/spl.h` 열람(`ARCH_INCLUDE`), `bsd/sparc/` 목록 | ✅ 내 오류 ① |
| `bsd/sparc/spl.h`·`reg.h` 없음 | `ls …/src/bsd/sparc/` | ✅ |
| `driverkit/memcpy.c` 의 가려지지 않은 i386 어셈블리 | `grep -n asm` 21·30·39 행 | ✅ 809.1 |
| 대상 소스 17 이 지금 07 과 다름(`miniMon.c` 15 행 등) | 내 python(경로 고친 뒤) 17, 같은 목록 | ✅ 내 오류 ②; 지금 07 스테이지로 |
| D183 은 DriverKit 쓰기 문자열 없음이 명시적, 출력 이름 겹침 | `DECISIONS.md:187` 열람, 초안 2 | ✅ 내 오류 ③④ |
| 53/53 = V2 49 + DriverKit V0 4, 출력 이름은 객체에 안 들어가 SHA 재현 가능 | 내 python: 53 이 227 안, DriverKit 넷의 이름 | ✅(SHA 재현은 실행에서 확인; 의존 파일이 바뀐 대조군은 따로) |
| `kr_run` 은 실패해도 `DONE` 을 쓰고 `collect` 가 거부; `.nfs*` 파일 주의 | HOWTOCOMPILE 4 절, 메모리의 실기 기록 | ✅ 3·4 에 명시 |
| m68k 진단 읽기는 목록에 없는 로그를 건너뜀 → 모든 소비 로그의 해시 단정 | 설계 | ✅ 3 |
| 미정의만으로는 i386 도우미 정의를 놓침 | 설계(m68k §429 의 `ufs_alloc`·`ufs_dir` 선례) | ✅ 내 오류 ⑤, 5 |
| 엄격 L1 과 가린 구간 비교를 따로 | `m0_sparc_opt.compare_object` 열람(재배치 가림) | ✅ 5 |
| 이 측정은 M3 정찰이지 M3 수용이 아님 | 표준 문서 137–139 행 | ✅ 809.3 |

### 809.6 결과(2026-11-13; 실기는 컴파일만; 07·기존 도구·표 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m3-sparc-wide-20261113.json`)
- 도구 `10_tools/reconstruction/m3_sparc_wide.py`, 합성 시험 `test_m3_sparc_wide.py`(5 개 통과).
- **스테이지**:
  - `l2_rebuild.py prepare G1 m3p809-g1x` 로 지금 07 의 G1 스테이지(837 파일, x86 명령 624 줄)를 로컬에서 만들었습니다. 명령 624 줄은 `s6l4-g1a` 와 같습니다. 파일은 19 가 다릅니다(`.c` 18·`driverkit/snd_msgs.h` 1).
  - `m3p809-stage` = 그 스테이지 + SDK SPARC 머리 45 = 882 파일(바꾼 파일 0, 매니페스트 단정 통과).
- **run 1 `m3p809-cc1`**(228 명령 = 대상 227 + 진단 1; 게시 안 함): 정상 종료(`DONE`, 입력·도구 해시 일치). 로그는 모두 `output.manifest` 와 해시가 맞는 것만 읽었습니다.
  - 대상 227 가운데 컴파일 73, 실패 154. 진단 판(`driverServerServer.c` 쓰기 문자열 있음)도 실패했습니다.
  - 실패의 첫 오류(진단 판 포함 155):

    | 첫 오류 | 수 | 머리·파일 |
    |---|---:|---|
    | `#error architecture not supported` | 107 | `machdep/machine/machspl.h` 46, `pmap.h` 41, `ast.h` 17, `xpr.h` 2, `time_stamp.h` 1 |
    | 없는 파일 | 46 | `bsd/machine/spl.h` 34·`bsd/machine/reg.h` 12 가 가져오는 `bsd/sparc/spl.h`·`bsd/sparc/reg.h`(SDK 에 없음) |
    | 선언 안 된 이름 | 1 | `bsd/kern/kern_xxx.c:176` `RB_COMMAND`(SDK `bsd/sparc/reboot.h` 에 없음) |
    | i386 어셈블리 | 1 | `driverkit/memcpy.c:24` 등(`edi`·`esi`·`ecx`) |

- **run 2 `m3p809-cc2`**(컴파일된 73 + `-M` 73 = 146 명령): 종료 0, 게시(366 파일).
- **대조(73)**:
  - OBJECT_MATCH 54. 함수 MATCH 318·MATCH_UNVERIFIED 10·DIFF 40. 가린 외부 구간 같음 302/346.
  - 대조군(§793 의 53 = 커널 V2 49 + DriverKit V0 4): SPARC 의존 파일이 모두 §793 스테이지와 같았고, **53 모두 §793 출력과 파일 SHA 가 같습니다**(재현). 그 가운데 OBJECT_MATCH 40.
  - 새 20: OBJECT_MATCH 14(모두 `mach/` 의 MIG 사용자 쪽 `port_*`·`task_set_special_port`·`thread_*_special_port`·`vm_*`). 일치하지 않는 6: `ufs_alloc`·`ufs_dir`, `xdr`·`netif`·`spec_vfsops`(`__bss` 검증 안 됨), `miniMon`.
  - 원본 기호표에 없는 이름: `ufs_alloc` 의 정의 `_verify_and_swap_cg`·미정의 `_byte_swap_cylgroup`, `ufs_dir` 의 정의 `_brelse_and_swap`·미정의 `_byte_swap_dir_block_in`·`_out`(i386 바이트 교환 도우미; m68k §429 와 같은 꼴, M5 항목).
  - 디렉터리별(OBJECT_MATCH/컴파일): mach 14/14, bsd/rpc 14/17, bsd/kern 9/12, bsd/netinet 4/6, kern 3/4, bsd/net 3/7, bsd/nfs 3/3, driverkit 2/4, bsd/ufs 1/4, bsd/libkern 1/1, bsd/specfs 0/1.
  - SPARC 의존 목록에 나온 SDK SPARC 머리: `mach/sparc/boolean.h` 69 등 21 종.
  - 대조를 두 번 돌린 기록의 SHA 가 같습니다.
- 판단:
  - 지금 07 과 D183 구성으로 이름 대응 공통부 C 227 가운데 73 이 컴파일되고, 그 54 가 원본과 객체 전체가 같습니다.
  - 컴파일되지 않는 154 의 첫 원인은 거의 모두(152; §810.5 에서 고침 — 153 은 진단 판을 넣은 155 기준) **SPARC 커널 내부 머리 부재**입니다. 하나는 `machdep/machine/*.h` 배정 머리의 SPARC 분기와 그 SPARC 판(`machspl`·`pmap`·`ast`·`xpr`·`time_stamp`, 그리고 뒤따르는 `thread` 등), 다른 하나는 SDK 에 없는 `bsd/sparc/spl.h`·`reg.h` 입니다. 나머지 1 은 i386 어셈블리 소스(`driverkit/memcpy.c`, M4/M5)입니다.
  - 다음 M3 항목은 **SPARC `machdep` 머리와 `bsd/sparc/spl.h`·`reg.h` 의 근거 있는 시험판**입니다(m68k §430 과 같은 꼴, 원본 바이트로 확인). 이 측정은 M3 의 정찰이며 M3 끝 조건을 닫지 않습니다.

## 810. M3-SPARC-2 — SPARC `machdep` 시험 머리를 시험 스테이지에만 두고 §809 의 실패 154 객체를 다시 컴파일·대조 (코딩 전 계획, 2026-11-13; 07 변경 없음, 측정만)
§809 에서 컴파일되지 않은 154 의 첫 원인 가운데 152 는 SPARC 에 없는 비공개 머리 파일·배정 분기입니다. 나머지 둘은 `kern_xxx.c` 의 `RB_COMMAND` 미선언과 `driverkit/memcpy.c` 의 i386 어셈블리입니다. m68k §430 처럼 07 을 고치기 전에 **시험 스테이지에서만** SPARC 머리를 둡니다. 그 내용이 원본과 맞는지 잽니다. SPARC 커널 참고 소스가 없으므로 머리 내용은 원본 바이트를 근거로 작성합니다(D024 와 같은 원칙). 07 반영은 별도 계획입니다.

### 810.1 사실(python·목록 열람, 읽기 전용; 검토 재검증)
- **오류 줄의 머리.** §809 실패 154(진단 판 `W809ws__` 제외)의 오류 줄에 나온 머리는 다음과 같습니다(객체 수, 겹침 있음).
  - `machdep/machine/machspl.h` 124, `pmap.h` 122, `ast.h` 101, `thread.h` 101.
  - `bsd/machine/spl.h` 49: 없는 `bsd/sparc/spl.h` 로 갑니다.
  - `bsd/machine/reg.h` 13: 없는 `bsd/sparc/reg.h` 로 갑니다.
  - `xpr.h` 12, `time_stamp.h` 8, `mach_param.h` 7.
  - `driverkit/machine/driverTypesPrivate.h` 1: 없는 `driverkit/sparc/` 판으로 갑니다.
  - 첫 원인의 갈래는 `#error` 106, 없는 파일 46, 그 밖 2 입니다.
  - §809 진단 판에서 객체마다 남긴 오류 줄은 최대 13 이었습니다. 도구가 40 에서 자르지만, 이번에는 잘린 것이 없습니다.
- **`reg.h` 를 쓰는 13 객체:** `kern_time`·`mach_process`·`kern_mman`·`kern_fork`·`kern_prot`·`kern_exit`·`kern_core`·`kern_sig`·`init_main`·`kern_clock`·`kern_exec`·`kern_proc`·`tty`.
- **공유 소스의 맨 `sparc` 분기.** 공유 소스에서 맨 `sparc` 으로 켜지는 분기는 `driverkit/audio_mix.c:115` 하나입니다. 이 객체는 §809 에서 이미 컴파일된 73 안에 있으므로 이번에 새로 켜지는 것이 아닙니다.
- **배정 머리.** 07 의 배정 머리(`machdep/machine/*.h` 10 개)는 `__ppc__`·`__i386__` 분기와 `#error` 로 되어 있습니다. 이번에 걸린 것은 그 가운데 일곱입니다. `ast_types.h`·`features.h`·`timer.h` 는 154 의 오류 줄에 나오지 않았습니다.
- **원본 바이트의 근거**(목록 `m2p797/otool/image.txt`, 기호표 `symbols.tsv`):
  - spl 은 함수입니다(`_spl0`…`_spl8`·`_splvm`·`_splsched`·`_curipl` 등). `_splx` 와 `_spln` 은 같은 주소 0xf0096d24 입니다.
  - `_hz` = 100, `_tick` = 10000 입니다(`__data` 0xf010fbe0·0xf010fbe4).
  - **AST.** `_thread_handoff`·`_thread_invoke` 의 `ast_context` 마스크는 `and 0xfffffffc`(0xf00669e0·0xf00714c4·0xf00716bc)입니다. 따라서 `AST_PER_THREAD` 는 0x3 이고, `MACHINE_AST_PER_THREAD` 는 0 이거나 정의되지 않은 것과 같은 값입니다(철자는 정하지 못함).
  - **`_task_info`.** `[map+0x24]`(pmap) 다음 `[pmap+0x20]`(`resident_count`)을 읽습니다(0xf0073c08–0xf0073c0c).
  - **`_setup_main`.** `call _splvm` 뒤에 `call _pmap_activate` 가 옵니다(0xf006a618). 인자는 `[_kernel_pmap]`·`[_first_thread]` 이고, 셋째 인자 0 은 지연 슬롯의 `clr %o2` 입니다. 이어서 `call _splx` 가 옵니다.
    - 공유 `.c` 에서 컴파일되는 `PMAP_(DE)ACTIVATE*` 자리는 `mach_init.c:136` 하나뿐입니다.
    - `kern/machine.c:708` 은 `#if NCPUS > 1` 안에 있습니다(원본에 `_processor_doshutdown` 없음). `kern_synch.c:496`·`:501` 은 `#if !NeXT` 안에 있습니다.
    - 원본에서 `_pmap_(de)activate` 를 부르는 곳은 `_setup_main`·`_stack_handoff`·`_switch_context`·`_start_initial_context` 뿐입니다.
  - **`_init_task`.** `[[_active_threads]+0x28] + 0x234` 를 `[_active_u+4]` 가 가리키는 곳에 저장합니다(0xf0009684–0xf000969c). save_area 검사는 없습니다.
  - **사용자 레지스터 자리.** `_sigreturn` 은 pcb 에서 +0x234·+0x238·+0x23c·+0x244·+0x260·+0x278 을 씁니다. +0x234 를 0 번으로 한 색인 0·1·2·4·11·17 은 SDK `architecture/sparc/reg.h` 의 `PSR`·`PC`·`nPC`·`G1`·`O0`·`O6(=SP)` 값과 같습니다(python).
  - **`pcb_common`.** `_task_create`·`_task_deallocate` 에는 `pcb_common_init`·`pcb_common_terminate` 에 해당하는 호출이 없습니다. `_task_deallocate` 의 `_ipc_space_release` 와 `_utask_free` 사이에도 다른 호출이 없습니다. 해당 기호도 없습니다.
    - Darwin 0.1 `machdep/ppc/thread.h:93-98` 은 두 이름을 빈 매크로로 두고 "Currently null for sparc" 라고 적습니다. m68k 07 의 `thread.h:90-91` 이 같은 출처를 씁니다.
  - **`_pcb_synch`** 는 함수입니다(0xf009be0c; 호출처 `kern_core.c:163`·`kern_sig.c:884`). 그러므로 m68k 처럼 빈 매크로로 두면 안 됩니다.
  - **`_event_get`** 이 있고, `_kern_serv_log` 가 부릅니다(`XPR_TIMESTAMP`, `kern_server.c:989`).
  - **없는 기호:** `_ts_tick_count`·`_pmap_phys_address`.
- **`time_stamp.h`.** `kern/time_stamp.c` 의 분기는 `m68k` 를 봅니다(68 행). 공유 코드에 `TS_FORMAT` 의 값을 보는 곳은 없습니다. 그래서 `TS_FORMAT_NeXT` 는 이 대조로 가려지지 않습니다. i386 을 따른 후보일 뿐입니다.
- **`mach_process.c:189`.** `PSL_T` 가 필요하지만 SDK `bsd/sparc/psl.h` 에는 없습니다. 머리로 풀 문제가 아닙니다(M5 소스 차이).
- **73 객체의 의존 목록.** §809 에서 컴파일된 73 의 의존 목록(`m3p809-cc2` 의 `-M`, 73 파일)에 `machdep/machine/`·`machdep/sparc/`·`bsd/{machine,sparc}/{spl,reg}.h`·`driverTypesPrivate` 가 없습니다(0 건).

### 810.2 방법(새 도구 `10_tools/reconstruction/m3_sparc_machdep.py`; §809 도구는 고치지 않음)
1. **시험 스테이지** `m3p810-stage-N`(N = 반복 번호)은 `m3p809-stage` 를 복사하고 아래 파일을 더한 것입니다. 07 과 `m3p809-stage` 는 바꾸지 않습니다. 매니페스트에는 더하거나 바꾼 파일마다 출처·SHA 를 적습니다.
   - `src/machdep/machine/` 의 배정 머리 일곱(`machspl`·`pmap`·`ast`·`thread`·`xpr`·`time_stamp`·`mach_param`)에는 `#elif defined (__sparc__)` 분기를 i386 분기 **뒤**에 더합니다. 그래서 앞 줄의 번호는 바뀌지 않습니다.
   - `src/machdep/sparc/` 의 시험 머리. 새로 쓰는 본문은 도구에 두고, 참고 원문은 도구에 넣지 않습니다.
     - `machspl.h`: `typedef int spl_t`.
     - `mach_param.h`: `HZ 100`.
     - `time_stamp.h`: `TS_FORMAT TS_FORMAT_NeXT`(i386 을 따른 후보).
     - `ast.h`: 가드만 둡니다(`MACHINE_AST_PER_THREAD`·`MACHINE_AST` 는 정의하지 않음).
     - `xpr.h`: 07 의 i386 판(Darwin 0.1 원문 그대로, PROVENANCE 215 행)을 실행 때 복사하고 가드 이름만 바꿉니다. 고지는 그대로 두고, 매니페스트에 원본 SHA·바꾼 줄을 적습니다.
     - `pmap.h`:
       - i386 판과 같은 가져오기(`mach/vm_param.h`·`vm_prot.h`·`vm_statistics.h`·`kern/lock.h`).
       - 시험용 `struct pmap { char 자리[0x20]; struct pmap_statistics stats; }`. `pmap_t`·`PMAP_NULL` 도 둡니다.
       - `PMAP_ACTIVATE(p,t,c)` → `pmap_activate(p,t,c)`, `PMAP_DEACTIVATE(p,t,c)` → `pmap_deactivate(p,t,c)`.
       - `pmap_resident_count(p)` → `((p)->stats.resident_count)`.
     - `thread.h`:
       - 시험용 `struct pcb { char 자리[0x234]; struct regs 사용자_레지스터; }`(`struct regs` 는 SDK `architecture/sparc/reg.h`). `pcb_t` 도 둡니다.
       - `USER_REGS(th)` → `(&(th)->pcb->사용자_레지스터)`.
       - `pcb_common_init(task)`·`pcb_common_terminate(task)` 는 빈 매크로입니다(근거 810.1).
       - `pcb_synch` 는 정의하지 않습니다(원본에서 함수).
   - `src/bsd/sparc/spl.h`: `#import <kernserv/sparc/spl.h>`(07 의 `bsd/i386/spl.h` 와 같은 꼴).
   - `src/bsd/sparc/reg.h`: `#import <architecture/sparc/reg.h>`(근거는 810.1 의 `_sigreturn` 색인).
   - 이번에 두지 않는 것: `driverkit/sparc/driverTypesPrivate.h`, `PSL_T`.
   - 미리 정한 남는 실패: `kern_xxx`·`memcpy`·`mach_process`·`driverTypesPrivate` 를 쓰는 1 객체.
2. **진단 반복**(최대 3 회, 미리 정함).
   - 반복마다 154 객체를 새 run ID `m3p810-dN` 으로 컴파일합니다. 진단 run 이며 게시하지 않습니다.
   - 로그와 객체는 그 run 의 `output.manifest` 해시와 대조한 뒤 진단으로만 읽습니다.
   - 오류 줄은 자르지 않고 모두 남겨 분류합니다.
   - **첫 반복부터** 컴파일된 객체마다, 원본 기호표에 없는 미정의 외부 기호(COMMON 제외)와 원본에 없는 정의 기호를 적습니다. GCC 2.7 의 암묵 선언 호출과 같은 조용한 불일치를 잡기 위함입니다.
   - 시험 머리를 고치면 그 내용과 바이트 근거를 기록에 적고 다음 반복으로 갑니다. 근거 없이 오류를 지우려고 이름을 더하지 않습니다.
   - 3 회가 끝나도 남은 것은 남은 그대로 적습니다.
3. **마지막 run** `m3p810-cc`. 마지막 반복의 스테이지를 고정하고, 컴파일된 객체와 그 `-M` 만으로 게시 run 을 만듭니다. 남은 실패는 기록에만 둡니다.
   - 대조는 새 도구가 직접 합니다. §809 의 `compare` 는 스테이지·접두어·기록 형식이 §809 에 묶여 있어 쓰지 않습니다.
     - `m3_sparc_wide.sparc_line`·`classify_error`·`dep_line` 과 `m0_sparc_opt.compare_object`·`l1_sparc` 함수는 고치지 않고 가져다 씁니다.
     - 엄격 L1 과 가린 외부 구간은 따로 적습니다. 원본에 없는 미정의·정의 기호, 디렉터리별 집계도 적습니다.
   - **근거 자리 확인.** 함수 판정과 따로, 생성 코드의 해당 명령을 직접 찾아 적습니다.
     - `_task_info` 의 +0x24·+0x20 읽기.
     - `_setup_main` 의 `_pmap_activate` 호출과 인자.
     - `_init_task` 의 +0x28·+0x234.
     - `_thread_handoff`·`_thread_invoke` 의 마스크.
     - `_task_create`·`_task_deallocate` 에 `pcb_common_*` 호출이 없음.
     - `_kern_serv_log` 의 `_event_get` 호출.
     - `ast_on`·`ast_off` 를 쓰는 함수에서 `need_ast` 갱신만 있는지.
   - **73 객체.** 마지막 스테이지의 실제 변경분과 73 의 의존 목록이 겹치지 않음을 도구에서 단정하고, 73 은 다시 돌리지 않습니다.
4. **산출.**
   - 기록 `09_validation/reconstruction/m3-sparc-machdep-20261113.json`: 반복별 스테이지 매니페스트 SHA, 머리 본문 SHA, 실패와 그 사유, 판정, 근거 자리.
   - 상세는 무시 대상 `08_build/artifacts/m3p810/` 에 둡니다.

### 810.3 해석 규칙(미리 정함)
- 시험 머리는 측정용 후보입니다.
  - 07 에 넣는 것은 별도 계획이며, 출처 기록과 x86·m68k 회귀 관문을 포함합니다.
  - `struct pmap`·`struct pcb` 의 앞 바이트는 크기만 맞춘 자리이며 실제 필드가 아닙니다. 전체 크기와 다음 필드는 모릅니다.
- 컴파일·함수 일치·가린 구간 일치는 이 시험 머리와 D183 구성에서 쓰인 동작만 뒷받침합니다. 원본 머리 전체, 링크, 실행을 뜻하지 않습니다.
- 생성 구성 머리(`kernel_stack.h` 등, x86 생성물)에 따른 차이는 결과로만 적습니다(구성 값 가설 시험은 범위 밖).
- 실기는 컴파일만 합니다.

### 810.4 하지 않는 것
- 07 변경
- `driverTypesPrivate.h`·`PSL_T`
- 구성 값 가설 시험
- `.m`·어셈블러
- 커밋

### 810.5 codex 검토와 재검증(작업 `ksvqt6uy6`, 2026-11-13)
내 오류(먼저):
- ① 첫 원인을 "153 은 머리 부재" 라고 적었습니다. 맞는 수는 152 입니다(`#error` 106 + 없는 파일 46). 나머지 2 는 `RB_COMMAND` 미선언과 i386 어셈블리입니다.
- ② `task.c:179`·`:260` 의 `pcb_common_init`·`pcb_common_terminate` 를 놓쳤습니다. 이대로면 GCC 2.7 이 암묵 선언 호출로 조용히 컴파일합니다.
- ③ `reg.h` 를 미루면서도 `_init_task` 를 근거 자리로 적었습니다. `init_main.c` 가 `machine/reg.h` 를 가져오므로 둘이 모순입니다.
- ④ "참고 원문을 옮기지 않음" 이라고 했지만, `xpr.h` 는 Darwin 원문을 실행 때 복사합니다.
- ⑤ `ast` 와 `time_stamp` 의 결론을 바이트가 정하는 것보다 세게 적었습니다.
- ⑥ §809 함수의 재사용 방법(스테이지 결합)을 정하지 않았습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 810.1 의 바이트 관찰(hz·tick, 마스크, `_task_info`, `_setup_main`, `_init_task`, 기호 있음·없음)이 맞음 | 목록 0xf00669d8·0xf00714bc·0xf00716b4·0xf0073bf8·0xf000967c·0xf006a600 열람, 기호표 python | ✅ |
| AST 0x3 은 "정의 안 함" 과 "같은 값 정의" 를 가르지 못함, 기호 부재는 인라인 부재가 아님 | `kern/ast.h:90-96` 열람(기본값 0) | ✅ 내 오류 ⑤ |
| 머리 수 목록이 정확, 첫 원인은 152 + 2 | 진단 파일 python: 정규 154, `#error` 106·없는 파일 46·그 밖 2 | ✅ 내 오류 ① |
| `bsd/sparc/reboot.h:19` 는 "Empty file (publicly)" | 열람 | ✅(이번 판단에는 영향 없음) |
| `task.c:179`·`:260` 이 원본에 없는 함수를 부름 | 열람, `_task_create`·`_task_deallocate` 의 호출 목록(python) | ✅ 내 오류 ②; Darwin ppc `thread.h:93-98`·m68k 07 선례로 빈 매크로 |
| 원본 `_pcb_synch` 가 있어 빈 매크로는 틀림, 호출처 `kern_core.c:163`·`kern_sig.c:884` | 기호표 0xf009be0c, 두 줄 열람 | ✅ |
| `reg.h` 를 쓰는 13 객체 목록, `init_main.c:124` | 진단 파일 python(같은 13), 열람 | ✅ 내 오류 ③ |
| `_sigreturn` 의 +0x238·+0x23c·+0x278 → PC 1·nPC 2·SP 17 | 목록 python(+0x244·+0x260 도 G1·O0), SDK `reg.h:16-38` 열람 | ✅ `reg.h` 를 이번에 둠 |
| `mach_process.c:189` 의 `PSL_T` 는 SPARC SDK 에 없음 | 열람, `bsd/sparc/psl.h` grep(없음) | ✅ 남는 실패로 미리 적음 |
| `kern/thread.h:110` 은 포인터, `pcb_t` 는 `thread.c:376` 이 씀 | 열람 | ✅ |
| `thread.pcb` 가 필드 계산으로 +0x28 | 내가 필드 계산을 다시 하지 않음 | ⏭️ 문서에는 바이트의 +0x28 읽기만 적음 |
| `machine.c:708` 의 `PMAP_DEACTIVATE_KERNEL` 도 확인해야 함 | `machine.c:203` `#if NCPUS > 1` 블록(720 `#else`) 안, 원본에 `_processor_doshutdown` 없음, `_pmap_deactivate` 호출처 목록 | ❌ 이 구성에서 컴파일되지 않음; 대신 자리 목록을 810.1 에 적음 |
| `current_stack_pointer`·`PMAP_CONTEXT`·`pmap_phys_address` 는 154 에 호출처 없음, 정의 더하지 말 것 | grep(호출처는 `vm_unix.c` 뿐) | ✅ |
| 빈 `ast.h` 는 `aston`/`astoff` 도 비게 함 → `ast_on` 경로 확인 | `kern/ast.h:104-113` 열람 | ✅ 3 의 근거 자리 |
| `TS_FORMAT_NeXT` 는 가려지지 않음, `time_stamp.c:68` 은 `m68k` 분기 | 열람, `TS_FORMAT` grep | ✅ 내 오류 ⑤ |
| `XPR_TIMESTAMP` 는 `kern_server.c:989` 에서 쓰임 | 열람, `_event_get` 호출처는 `_kern_serv_log` | ✅ 근거 자리에 더함 |
| `xpr.h` 복사는 Darwin 원문, PROVENANCE 215 | `PROVENANCE.tsv` 215 행 열람 | ✅ 내 오류 ④ |
| 73 의 의존 목록에 바뀔 머리가 없음 | `m3p809-cc2` `-M` 73 파일 python, 0 건 | ✅ 도구 단정으로도 둠 |
| `m3_sparc_wide.py` 의 `compare` 가 스테이지·접두어·기록에 묶임(248·265·311 행), 오류 줄 40 자름(203 행) | 열람(203 행 맞음; 이번 최대 13 이라 잘린 것 없음) | ✅ 내 오류 ⑥; 새 대조, 오류 줄 전부 |
| 근거 자리는 함수 판정과 따로 명령을 적어야 함 | 설계 | ✅ 3 |

### 810.6 결과(2026-11-13; 실기는 컴파일만; 07·§809 스테이지·기존 도구 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m3-sparc-machdep-20261113.json`)
- **도구.** `10_tools/reconstruction/m3_sparc_machdep.py` 와 합성 시험 `test_m3_sparc_machdep.py` 를 썼습니다(시험 5 개 통과).
- **구현 중 내 오류(고친 뒤 결과를 냄):**
  - ① 시험의 작성 머리 수를 9 로 잡았습니다. 맞는 수는 8 이고, `xpr.h` 는 복사본입니다.
  - ② 처음 대조는 L1 이 `__text` 를 배치한 함수만 봐서 근거 자리 둘(`_thread_invoke`·`_init_task`)을 빠뜨렸습니다. 함수 범위를 객체 기호로 잡도록 고쳤습니다.
  - ③ 호출 순서를 원본의 "다음 기호까지" 범위로 비교했습니다. 원본은 정적 함수 이름이 지워져 있어 범위가 뒤따르는 정적 함수까지 덮었고, 정적 호출은 이름으로 맞출 수 없었습니다. 그래서 비교 범위를 객체 함수 길이까지로 줄이고, 같은 객체 안의 호출은 이름 또는 함수 시작에서 잰 상대 위치로 맞추게 고쳤습니다.
  - ④ 독립 검증 스크립트도 처음에는 외부 재배치 호출만 이름으로 풀었습니다. 위 ③ 의 규칙을 다른 코드로 다시 세게 고쳤습니다.
  - 고치는 동안 실기 run 은 다시 돌리지 않았습니다. 바뀐 것은 대조 단계뿐입니다.
- **계획과 다른 점.** 07 의 i386 `xpr.h` 에는 포함 가드가 없습니다. 그래서 가드 이름을 바꾸지 않고 바이트 그대로 복사했습니다(SHA 같음 단정).
- **스테이지 `m3p810-stage-1`.** `m3p809-stage` 882 파일에 머리 9 를 더해 891 파일입니다.
  - 더한 머리 9: `machdep/sparc/` 7(작성 6 + `xpr.h` 복사), `bsd/sparc/spl.h`·`reg.h`.
  - 바꾼 파일 7: 배정 머리마다 i386 include 뒤에 두 줄을 더했습니다.
  - 매니페스트 단정을 통과했습니다.
- **진단 run `m3p810-d1`**(154 명령, 게시 안 함). 정상 종료했고, 로그와 객체는 `output.manifest` 해시가 맞는 것만 읽었습니다.
  - 컴파일 148, 실패 6 입니다.
  - 실패 6 가운데 어느 것도 원본 바이트로 정할 머리 내용이 아니어서, 반복은 1 회에서 멈췄습니다(상한 3).

  | 실패 | 원인 | 갈래 |
  |---|---|---|
  | `kern_xxx` | `RB_COMMAND` 미선언(SDK `bsd/sparc/reboot.h` 는 빈 파일) | 미리 정한 남는 실패 |
  | `mach_process` | `PSL_T` 미선언(SDK `bsd/sparc/psl.h` 에 없음) | 미리 정한 남는 실패 |
  | `memcpy` | i386 인라인 asm(`edi`·`esi`·`ecx`) | 미리 정한 남는 실패 |
  | `driverServerServer` | `driverkit/sparc/driverTypesPrivate.h` 없음 | 미리 정한 남는 실패 |
  | `kalloc` | `caddr_t` 미선언. x86 에서는 SDK `mach/i386/vm_param.h` 가 `sys/types.h` 를 가져오지만, SDK `mach/sparc/vm_param.h` 는 아무것도 가져오지 않음 | 새로 드러남; 근거 없이 머리에 더하지 않음 |
  | `ns_timer` | 소스의 i386 `divl` 인라인 asm(45·49 행) | 새로 드러남; M5 소스 차이 |

- **원본 기호표에 없는 이름**(컴파일된 객체; 진단 run 과 대조가 같음):
  - `ufs_inode`·`ufs_vfsops`·`ufs_vnodeops`: i386 바이트 교환 도우미(`_byte_swap_*`).
  - `vfs_bio`: 정의 `_breadDirect`·`_vnReadAhead`. 이것을 `ufs_vnodeops`·`nfs_vnodeops` 가 부릅니다.
  - `ufs_dsort`: 정의 `_disksort`.
  - `vm_kern`·`vnode_pager`: `_swapfs_*`.
  - 모두 머리가 아니라 소스·구성의 차이입니다(M5 항목).
- **게시 run `m3p810-cc`**(컴파일된 148 + `-M` 148 = 296 명령): 정상 종료했고, 게시했습니다(741 파일).
- **대조(148).**
  - OBJECT_MATCH 86(58.11 %).
  - L1 함수: MATCH 1,440·MATCH_UNVERIFIED 92·DIFF 73(합 1,605, MATCH 89.72 %).
  - 가린 외부 구간 같음 1,417/1,535(92.31 %).
  - `__text` 를 한 배치값으로 놓지 못한 객체가 19 입니다(함수 크기가 달라짐).
  - 원본에 이름이 있는 함수 1,532 의 호출 순서: 같음 1,513, 다름 19.
    - 다름 19 가운데 원본 쪽에 07 에 없는 호출이 있는 예: `_hardclock` 의 `_clock_value`·`__udivdi3`, `_recompute_priorities` 의 `_sched_usec_elapsed`, `_clock_interrupt` 의 `spl`·잠금 묶음, `_thread_info` 의 `.div`.
    - 시험 머리가 만든 호출(`pcb_common_*` 등)은 없습니다. 원인은 이번에 가르지 않습니다(M5).
- **근거 자리 8 곳**이 모두 원본과 같습니다.

  | 함수 | 확인한 것 | 객체 / 원본 | 함수 판정 |
  |---|---|---|---|
  | `_task_info` | `ld [x+0x24]` → `ld [그것+0x20]` | 1 / 1 | MATCH |
  | `_setup_main` | `_splvm` → `_pmap_activate` → `_splx`, 지연 슬롯 | `94102000` / `94102000` | MATCH |
  | `_init_task` | `ld [x+0x28]` → `add 0x234` | 1 / 1 | L1 배치 없음 |
  | `_thread_handoff` | `and -4` | 1 / 1 | DIFF |
  | `_thread_invoke` | `and -4` | 2 / 2 | L1 배치 없음 |
  | `_task_create` | `pcb_common` 호출 수 | 0 / 0 | MATCH |
  | `_task_deallocate` | `pcb_common` 호출 수 | 0 / 0 | MATCH |
  | `_kern_serv_log` | `_event_get` 호출 수 | 1 / 1 | MATCH |

  - `ast_on`/`ast_off` 를 쓰는 객체(`task`·`thread`·`sched_prim`·`ast`·`kern_sig`·`kern_clock`)에서 호출 순서가 다른 함수는 위의 `_thread_info`·`_recompute_priorities`·`_hardclock` 셋입니다. 이 셋에 `aston` 류의 호출은 없습니다.
- **§809 의 73 객체.** 의존 목록에 이번에 바꾸거나 더한 파일 16 이 하나도 없습니다(0 건, 도구 단정).
- **디렉터리별(OBJECT_MATCH/컴파일):** ipc 16/18, bsd/kern 18/34, kern 16/33, vm 8/13, bsd/netinet 5/11, bsd/net 4/4, mach 4/4, kernserv 3/4, driverkit/libDriver 3/3, bsd/specfs 2/3, driverkit 2/3, bsd/nfs 2/5, bsd/rpc 1/4, bsd/ufs 1/5, mach_debug 1/1, bsd/dev 0/1, bsd/vfs 0/1, uxkern 0/1.
- **§809 와 합친 수.** 이름 대응 공통부 C 227 가운데 컴파일 221, OBJECT_MATCH 140(61.67 %).
- **재현과 검증.**
  - 대조를 두 번 돌린 기록의 SHA 가 같습니다(`fb7871f6…`; 도구 SHA `9bd1d60e…`).
  - 독립 검증 `scratch/p810/verify810.py` 24 항목이 모두 통과했습니다. 이 스크립트는 도구를 가져오지 않습니다. 확인한 것은 다음과 같습니다.
    - 게시 파일 해시, 스테이지 내용, 배정 머리의 두 줄 추가.
    - `xpr.h` 동일성, L1 판정 수.
    - 근거 자리 8 곳(Mach-O 를 따로 읽어 새로 해석).
    - 73 의존, 호출 순서 수.
- **판단.**
  - 원본 바이트로 꼴을 정한 SPARC `machdep` 시험 머리 아홉으로, §809 에서 막혔던 154 가운데 148 이 컴파일됩니다. 그 86 이 원본과 객체 전체가 같습니다.
  - 근거로 삼은 자리(pmap 통계 +0x20, `pmap_activate` 호출, 사용자 레지스터 +0x234, AST 마스크, 빈 `pcb_common_*`, `event_get`)는 생성 코드에서 원본과 같습니다.
  - 남은 실패 6 과 기호 차이는 머리가 아니라 소스·구성(M5) 또는 SDK 차이입니다.
  - 시험 머리는 측정용 후보이며, 07 반영은 별도 계획입니다(출처 기록, x86·m68k 회귀 관문).

## 811. M3-SPARC-3 — §810 의 SPARC 시험 머리를 D068 덮어쓰기 트리 `07_kernel/v183.34/sparc/` 에 넣고 같은 결과를 재현 (코딩 전 계획, 2026-11-13; x86·m68k 트리 변경 없음)
m68k §433 과 같은 일을 SPARC 에 합니다. D068(사용자 확정, 2026-10-09)이 `07_kernel/v183.34/sparc/` 에 아키텍처별 차이를 두도록 이미 정했습니다. 이번 절은 §810 의 시험 결과를 07 로 옮기는 것뿐이며, 새 판정을 하지 않습니다.

### 811.1 사실(읽기 전용; 검토 재검증)
- D068(`02_plan/DECISIONS.md:72`): `v183.34/m68k/`·`v183.34/sparc/`, 공통은 `common/`. x86 트리는 바뀌지 않습니다.
- D182(같은 문서 186 행): SPARC 머신 의존부는 원본 바이트에서 작성합니다(D024).
- D029 는 i386 machdep 파일에 대한 결정입니다. D030 은 Darwin kernel/machdep 밖의 파일에 대한 결정입니다. 둘 다 SPARC `machdep` 머리에는 맞지 않습니다.
- m68k 선례 §433(`02_plan/plans/RECONSTRUCTION_PLAN-409-436.md:1524-1574`):
  - 덮어쓰기 경로는 스테이지 경로입니다(`stage_m68k.py:692` `assert rel.startswith(('generated/', 'src/'))`).
  - 배정 머리는 작성 파일(자체 가드 + `#include "machdep/m68k/<이름>.h"`)입니다.
  - Darwin 과 같은 줄은 `(Darwin)` 표시 + 그 출처 파일의 고지입니다(D061 선례). PROVENANCE·MODIFICATIONS 는 파일마다 덧붙입니다.
  - 근거 표는 `06_reconstruction/evidence/m68k-overlay.md` 입니다.
  - m68k `xpr.h` 는 필요한 줄만 둔 작성 파일입니다. 다만 m68k 는 `DRIVERKIT 0` 이고, SPARC 는 x86 생성 머리의 `DRIVERKIT 1` 입니다.
- i386 짝의 위치: `bsd/i386/{spl,reg}.h` 의 07 원본은 `07_kernel/nextdev_private/bsd/i386/` 에 있고, 스테이지에는 `src/bsd/i386/` 로 들어갑니다. 덮어쓰기는 스테이지 경로를 쓰므로 `src/bsd/sparc/` 가 맞습니다.
- `v183.34` 를 글자로 담은 도구 파일은 다섯입니다(grep).
  - `gen_config_headers.py`·`stage_m68k.py`·`m3_m68k_generated.py`·`m4_m68k_status.py` 는 `m68k`(또는 `common`) 경로를 직접 씁니다.
  - `m5_m68k_srcvar.py` 의 것은 설명 예시이며, 소스는 명세가 고릅니다(`m5_m68k_srcvar.py:54-56`).
  - 기본 경로로 `sparc/` 를 훑는 도구는 없습니다.
- m68k 의 마지막 스테이지는 `m4p786-base-stage` 입니다(`stage_m68k.py --plan 786`, 1047 파일; `m7p787-cc1` 의 `prepare.json` 이 씀). x86 관문의 접두는 `s6ln` 입니다.
- §810 시험 스테이지 `m3p810-stage-1` 과 `m3p809-stage` 의 차이는 배정 머리 7(분기 두 줄) + 더한 머리 9 입니다.
- Darwin 고지:
  - `machdep/i386/mach_param.h` 에는 APSL 다음에 CMU 고지가 있고, `time_stamp.h` 에는 NeXT 저작권 줄이 있습니다.
  - Darwin `machdep/i386/xpr.h` 는 07 i386 판·§810 SPARC 판과 바이트까지 같고(`cmp`), 99 행입니다.
- `m3_m68k_diag.canon`(34 행)은 절 이름별 바이트 + 재배치(외부 기호는 이름)만 비교합니다. Mach-O 머리, 절의 정렬·플래그·순서, 기호 정의는 보지 않습니다. `l2_prefix_diff.obj_sig`(48 행)가 머리·절·비 STABS 기호를 봅니다.

### 811.2 넣을 07 파일(모두 새 파일, `07_kernel/v183.34/sparc/` 아래 스테이지 경로)
- **배정 머리 7.** `src/machdep/machine/{machspl,pmap,ast,thread,xpr,time_stamp,mach_param}.h` 는 작성 파일입니다. 자체 가드 + `#include "machdep/sparc/<이름>.h"` 한 줄로, m68k §433 꼴입니다.
- **`src/machdep/sparc/` 6.** `{machspl,mach_param,time_stamp,ast,pmap,thread}.h` 는 §810 시험 머리의 확정판입니다.
  - 가드 이름과 주석을 뺀 토큰은 §810 과 같게 합니다.
  - 근거는 원본 주소로 적습니다(810.1).
  - Darwin 0.1 과 줄이 같은 것에는 `(Darwin)` 를 붙이고, 그 출처 파일의 고지를 그대로 둡니다(APSL, 그리고 해당하면 CMU·NeXT). 같은 줄인지와 출처 줄 번호는 작성 때 python 으로 Darwin 원문과 대조해 정하고, PROVENANCE 에 적습니다.
  - 바이트가 정한 것(값·변위·호출)과 철자를 따른 것(이름·괄호·가드)을 파일 주석에서 구별합니다.
- **`src/machdep/sparc/xpr.h`.** 작성 파일 안에 Darwin 0.1 `machdep/i386/xpr.h` 의 본문을 `(Darwin) begin`…`(Darwin) end` 묶음으로 두고, 고지(APSL·NeXT)를 둡니다.
  - 지시문 경계와 줄 이음(`\`)은 바꾸지 않습니다.
  - 파일 머리에 "호환 후보" 임을 적습니다. 바이트 근거는 `XPR_TIMESTAMP`(`_kern_serv_log` → `_event_get`)와, `DRIVERKIT 1` 에서 컴파일됨뿐입니다. XPR 비트·`XPR_DMABUF`(EISA)는 i386 값을 그대로 둔 후보입니다.
  - 원문 전체를 SPARC 원본의 재구성이라고 하지 않습니다.
- **`src/bsd/sparc/spl.h`·`reg.h`.** 작성(프로젝트 글)이며 Darwin 글이 없습니다. `bsd/i386/spl.h`(plan 132 작성)와 같은 꼴입니다.
- **문서·기록.**
  - `v183.34/README.md` 에 SPARC 문단을 덧붙입니다(기존 줄은 지우지 않음).
  - `07_kernel/PROVENANCE.tsv`(1264 행)·`MODIFICATIONS.md`(794 행)에 파일마다 덧붙입니다(16 + 16). 앞부분이 바이트까지 그대로인지 확인합니다.
  - 근거 표 `06_reconstruction/evidence/sparc-overlay.md` 를 둡니다.

### 811.3 방법(새 도구 `10_tools/reconstruction/stage_sparc.py`)
1. **stage.** `m3p809-stage`(매니페스트 단정) 위에 `v183.34/common`(지금 비어 있음)과 `v183.34/sparc` 를 이 순서로 덮어씁니다.
   - 경로는 `generated/`·`src/` 로 시작해야 하고, `.c` 는 없어야 합니다.
   - 덮어쓴 결과 스테이지는 §810 의 `m3p810-stage-1` 과 같은 경로 집합이어야 합니다. 내용이 다른 파일은 그 16 개뿐이어야 합니다.
   - 사전 검사(python): `machdep/sparc` 6·`bsd/sparc` 2 의 주석·가드 이름을 뺀 토큰이 §810 판과 같아야 합니다. `xpr.h` 는 `(Darwin)` 묶음을 뺀 본문이 Darwin 원문 44–99 행(실행 때 정확히 정함)과 같아야 합니다. 배정 머리 7 은 고르는 파일이 §810 의 `__sparc__` 분기와 같아야 합니다.
2. **명령.**
   - (a) 게시 run `m3p811-cc`: `m3p810-cc` 의 `run.cmd` 와 줄마다 같고, 출력 접두만 `W810__` → `S811__` 입니다(단정).
   - (b) 진단 run `m3p811-d1`: §810 의 실패 6 의 명령(게시 안 함).
3. **재현 기준(미리 정함), 객체마다:**
   - 148 모두 `m3p810-cc` 의 객체와 `canon` 이 같고, `obj_sig`(STABS 수 제외)도 같습니다.
   - L1 판정과 함수 판정 수, 원본에 없는 기호 목록, 근거 자리 8 의 값이 §810 기록의 그 객체와 같습니다.
   - 새 `-M` 의존이 모두 새 매니페스트 안에 있고, 덮어쓰기 파일의 출처가 `07_kernel/v183.34/sparc/` 입니다.
   - 진단 run 의 실패 6 은 첫 오류 줄이 §810 과 같습니다.
   - 파일째 SHA 같음은 기준이 아니며, 수만 적습니다. STABS 의 차이는 허용 관찰입니다.
4. **관문**(모두 로컬; `PYTHONDONTWRITEBYTECODE=1`; 새 출력 디렉터리):
   - x86: `stage_m68k.py --plan 786 x86gate` 로 `s6ln-g*` 7 묶음의 매니페스트가 같고 `v183.34` 경로가 0 이어야 합니다.
   - m68k: `stage_m68k.py --plan 786 stage` 새 디렉터리의 매니페스트가 `m4p786-base-stage` 매니페스트와 같아야 합니다.
   - 07 본 트리: `L2_FORMS=06_reconstruction/l2_build_forms-s6p398.tsv L2_EXPECT=06_reconstruction/l2_expect-s6p398.json l2_rebuild.py prepare G1` 로 새 G1 스테이지를 만듭니다. 그 매니페스트 전체(출처·해시)와 명령 파일(run ID 를 바꾼 뒤)이 `m3p809-g1x` 와 같아야 합니다.
   - §809 의 73: 실제 스테이지 변경분과 73 의 의존 목록이 겹치지 않아야 합니다.
   - `git status`: 07 의 변경이 `v183.34/sparc/` 의 새 파일과 덧붙이기(README·PROVENANCE·MODIFICATIONS)뿐이어야 합니다. `git check-ignore` 로 새 경로가 공개 대상인지 확인합니다(NeXTMach 글 없음, Darwin 글은 고지 포함).
5. **산출:** 위 07 파일, 기록 `09_validation/reconstruction/m3-sparc-overlay-20261113.json`.

### 811.4 해석
- 재현이 기준대로면, SPARC 빌드의 `machdep` 머리는 07 덮어쓰기 트리가 근거입니다.
- 머리 내용의 한계는 파일 주석과 근거 표에 남깁니다: 앞 바이트 자리, `TS_FORMAT` 후보, `MACHINE_AST_PER_THREAD` 철자 미정, `xpr.h` 호환 후보.
- 재현은 측정한 구성과 그 소비자에 대한 것입니다. 원본 머리 전체, 링크, 실행을 뜻하지 않습니다.

### 811.5 하지 않는 것
- M5 소스 차이(`kalloc` `caddr_t`, 바이트 교환 도우미, `swapfs` 등)
- SPARC 구성 머리(`generated/` 값) 시험
- `driverTypesPrivate.h`·`PSL_T`
- 커밋

### 811.6 codex 검토와 재검증(작업 `k6k6f5k04`, 2026-11-13)
내 오류(먼저):
- ① `xpr.h` 를 "Darwin 원문 그대로" 두려 했습니다. 고지로 귀속은 되지만, SPARC 원본의 재구성이라는 근거는 아닙니다(D182·D029 범위).
- ② 고지를 "APSL" 로만 적었습니다. `mach_param.h` 에는 CMU, `time_stamp.h` 에는 NeXT 고지가 있습니다.
- ③ 재현 기준을 `canon` 만으로 잡았습니다. 머리·절 속성·기호를 놓칩니다.
- ④ "도구 다섯이 모두 m68k·common 을 이름으로 씀" 은 과합니다. `m5_m68k_srcvar.py` 는 명세가 고릅니다.
- ⑤ §433 범위를 1580 행까지로 적었습니다(실제 1524–1574).

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| D029 는 i386, D030 은 kernel/machdep 밖, D182 는 SPARC 머신 의존부를 바이트에서 작성 | `DECISIONS.md:33·34·186` 열람 | ✅ 내 오류 ①; `xpr.h` 는 "호환 후보" 묶음으로 |
| m68k `xpr.h` 는 필요한 줄만 둔 작성 파일 | `v183.34/m68k/src/machdep/m68k/xpr.h` 열람 | ⚖️ 사실. 다만 SPARC 는 `DRIVERKIT 1` 이라 줄을 줄이면 재현 입력이 바뀜 → 이번에는 전체를 묶음으로 두고 후보로 표시 |
| Darwin `mach_param.h` 의 CMU, `time_stamp.h` 의 NeXT 고지 | 원문 20–60 행·20–45 행 열람 | ✅ 내 오류 ② |
| `canon` 은 머리·정렬·플래그·기호를 보지 않음, `obj_sig` 로 보완 | `m3_m68k_diag.py:34-43`, `l2_prefix_diff.py:48-53`, `macho_obj.py:66-76`(align·flags 필드) 열람 | ✅ 내 오류 ③ |
| SPARC 객체 148 이 `canon` 을 통과, 재배치 30,282·PAIR 10,495 | 다시 세지 않음 | ⏭️ 문서에 옮기지 않음(실행에서 `canon` 을 직접 씀) |
| 배정 머리 꼴과 `src/bsd/sparc/` 가 맞음, i386 짝은 `nextdev_private` 에서 `src/bsd/i386` 로 | m68k 배정 머리, `stage_headers.py:215-221`, `m3p809-stage.manifest.json` 의 `src/bsd/i386/spl.h` 출처 | ✅ |
| 바뀌는 머리에 `__LINE__`·`assert`·`panic` 없음, `assert.h:50` 은 줄 번호를 박음 | `assert.h:48-52` 열람, 시험 머리 본문(도구 `H1`) | ✅ 실행 기준은 바이트 같음 |
| `--plan 786` 의 `stage`·`x86gate` 는 로컬 스테이징 관문 | `stage_m68k.py:637-717·739-767` 열람 | ✅ 새 출력 디렉터리 + `PYTHONDONTWRITEBYTECODE=1` |
| G1 매니페스트 비교가 뜻이 있음, `prepare` 는 로컬 | `m3p809-g1x-stage.manifest.json` 의 키·첫 항목(출처·SHA), `l2_rebuild.py:149` 열람 | ✅ 전체 매니페스트 + 명령 파일 비교 |
| `m5_m68k_srcvar.py` 는 명세가 소스를 고름 | `m5_m68k_srcvar.py:54-56` 열람 | ✅ 내 오류 ④ |
| §810 대조는 스테이지·접두가 묶여 있어 새 대조기가 필요; 객체마다 비교 | `m3_sparc_machdep.py:387-390` 열람 | ✅ 811.3-3 |
| 한계 표시를 유지 | 설계 | ✅ 811.4 |

### 811.7 결과(2026-11-13; 실기는 컴파일만; 07 은 `v183.34/sparc/` 새 파일과 기록 덧붙이기뿐, 커밋 안 함; 기록 `09_validation/reconstruction/m3-sparc-overlay-20261113.json`)
- **구현 중 내 오류(고친 뒤 결과를 냄):**
  - ① 작성 스크립트가 Darwin `xpr.h` 본문을 45–99 행으로 잡았습니다. 99 행은 빈 줄이라 45–98 로 고쳤습니다(계획의 "44–99" 도 실제는 45–98).
  - ② 스테이지 사전 검사의 배정 머리 비교 문자열에서 닫는 따옴표가 빠져 7 개가 실패했습니다. 고친 뒤, 실패 전에 복사된 미완성 스테이지(매니페스트 없음)를 지우고 다시 만들었습니다.
- **07 에 넣은 파일**(모두 새 파일, `07_kernel/v183.34/sparc/`):
  - 배정 머리 7(작성).
  - `src/machdep/sparc/` 7. 이 가운데 `ast.h` 는 작성만이고, 나머지 6 은 `authored+darwin01` 입니다.
    - Darwin 과 같은 줄: `machspl` i386 60, `mach_param` i386 55, `time_stamp` i386 41, `pmap` i386 42–44·46·86·91·92·94·96·118, `thread` ppc 97–98. 모두 15 줄에 `(Darwin)` 를 달았습니다.
    - `xpr.h`: i386 45–98 을 묶음으로 두고 "호환 후보" 라고 적었습니다.
    - 각 파일에 출처 파일의 APSL 블록과 둘째 고지를 넣었습니다(CMU: `machspl`·`mach_param`; NeXT: `time_stamp`·`pmap`·`xpr`; CMU·Tevanian: ppc `thread`).
  - `src/bsd/sparc/spl.h`·`reg.h`(작성).
- **기록:**
  - `PROVENANCE.tsv` 1264 → 1280 행, `MODIFICATIONS.md` 794 → 810 행, `v183.34/README.md` 38 → 42 행. 모두 덧붙이기만이며, HEAD 내용이 앞부분에 그대로 있습니다.
  - 근거 표 `06_reconstruction/evidence/sparc-overlay.md`.
  - 새 07 경로는 무시 대상이 아닙니다(공개 대상).
- **도구.** `10_tools/reconstruction/stage_sparc.py`(stage·cmd·diag·gates·compare)와 합성 시험 `test_stage_sparc.py`(5 개 통과)를 썼습니다. 일회용 작성 스크립트는 `scratch/p811/author811.py` 입니다.
- **스테이지 `m3p811-stage`.** 891 파일(바꿈 7, 더함 9)입니다.
  - §810 시험 스테이지와 경로 집합이 같고, 내용이 다른 파일은 덮어쓰기 16 뿐입니다.
  - 사전 검사 16/16 통과: 토큰 같음, `xpr.h` 묶음 = Darwin 45–98, 배정 머리가 고르는 파일 같음.
- **run.**
  - `m3p811-cc`(296 명령 = §810 의 `m3p810-cc` 와 줄마다 같고, 접두만 `S811__`): 게시했습니다(741 파일).
  - `m3p811-d1`(실패 6 의 명령, 게시 안 함).
- **재현(객체마다).**
  - 148/148 이 §810 객체와 같습니다. `canon` 148, `obj_sig`(STABS 수 제외) 148 이고, L1 판정·함수 판정 수·원본에 없는 기호·근거 자리 값·덮어쓰기 의존이 모두 같습니다.
  - OBJECT_MATCH 86, 근거 자리 8/8 같음.
  - 파일째 같은 것은 27 이고, 나머지는 STABS 차이입니다(허용 관찰).
  - 진단 run 의 실패 6 은 오류 줄 전체가 §810 과 같습니다.
- **관문**(로컬):
  - x86: `s6ln-g*` 7 묶음의 매니페스트가 같고, `v183.34` 경로가 0 입니다.
  - m68k: `--plan 786` 으로 다시 만든 스테이지의 매니페스트가 `m4p786-base-stage` 와 같습니다(1047 파일, `sparc` 경로 0).
  - 07 본 트리: 지금 07 의 G1 스테이지(`m3p811-g1x`, 837 파일)가 매니페스트·명령 파일 모두 `m3p809-g1x` 와 같습니다.
  - §809 의 73: 실제 스테이지 변경 16 파일과 겹침 0 입니다.
- **재현과 검증.**
  - 대조를 두 번 돌린 기록의 SHA 가 같습니다(`f488d806…`; 도구 SHA `db2a2328…`).
  - 독립 검증 `scratch/p811/verify811.py` 42 항목이 모두 통과했습니다. 이 스크립트는 프로젝트 도구를 가져오지 않습니다. 확인한 것은 다음과 같습니다.
    - PROVENANCE SHA, HEAD 보존, `git status`·`check-ignore`.
    - `(Darwin)` 줄 = 원문 줄, 고지 블록.
    - 스테이지.
    - 객체(자체 Mach-O 해석: 머리·절·바이트·이름 재배치·비 STABS 기호) 148/148, 게시 파일 해시, G1 매니페스트.
- **판단.**
  - SPARC 빌드의 `machdep` 머리는 이제 07 덮어쓰기 트리 `v183.34/sparc/` 가 근거입니다. §810 의 결과(154 가운데 148 컴파일, 86 OBJECT_MATCH)가 07 에서 그대로 재현됩니다.
  - x86·m68k 빌드는 바뀌지 않습니다.
  - 머리 내용의 한계(앞 바이트 자리, `TS_FORMAT`·`xpr.h` 후보)는 파일 주석과 근거 표에 남아 있습니다.

## 812. M3-SPARC-4 — SPARC 생성물: 07 MIG 출력의 `-arch sparc` 재생성 대조와 구성 머리 목록(코딩 전 계획, 2026-11-13; 07 변경 없음, 측정만)
M3 의 남은 항목인 "생성 코드(MIG·설정 머리)의 재생성 명령과 해시" 를 SPARC 에 대해 합니다(MULTIARCH 표준 M3; m68k §434 꼴). 07 은 바꾸지 않습니다.

### 812.1 사실(읽기 전용; 검토 재검증)
- **07 의 MIG 생성 파일.** PROVENANCE 의 source_id `generated-mig` 가 29 개입니다(C 25, 머리 4).
  - §434 의 run 5 개에서 온 것이 24 개입니다: `s5p348-mig2` 4·`s5p349-mig1` 1·`s5p351-mig1` 3·`s5p361-mig3` 14·`s5p61-mig-1` 2.
  - DriverKit run 4 개에서 온 것이 5 개입니다: `s5p342-mig1` 의 `generated/audioReply.h`, `s5p343-mig2` 의 `EventServer.c`·`audioServer.c`, `s5p343-mig3` 의 `audioReplyUser.c`, `s5p344-mig1` 의 `driverServerServer.c`.
  - 28 개는 그 run 의 출력과 바이트까지 같습니다. `audioReplyUser.c` 는 MIG 출력에 Darwin Makefile 의 sed 두 줄을 적용한 것입니다(`08_build/runs/tools/s5p343-sed-audioReplyUser.py`, PROVENANCE 기록).
- **SPARC 에서의 판정.** i386 MIG 출력을 SPARC 로 컴파일한 MIG `.c` 24 개는 §809·§810 에서 모두 OBJECT_MATCH 입니다. `driverServerServer.c` 는 `driverkit/sparc/driverTypesPrivate.h` 부재로 컴파일되지 않았습니다.
- **입력.**
  - `s5p351-mig1`·`s5p361-mig3` 의 입력 스테이지와 §434 의 `m0p434-*` 스테이지는 지워졌습니다.
  - 9 run 모두 스테이지 매니페스트와 run 의 입력 사본 `src/` 가 남아 있고, 매니페스트 파일이 SHA 로 모두 맞습니다.
  - `s5p351-mig1/src/` 에는 `RUNIN` 이 쓴 출력 `nextdev/kernserv/kern_server_handler.h` 가 하나 더 있습니다.
  - 원래 run 의 출력은 모두 300 개입니다(`_log`·`run.json` 제외, 하위 디렉터리 포함): 9·27·3·12·36·9·24·168·12.
- **MIG 전처리에서 갈리는 조건**(9 run 입력의 `.defs` 와 `ARCH_INCLUDE.h` 의 `#if` 계열 전수, python):
  - 아키텍처 이름이 걸리는 것은 `driverServer.defs`(`ppc`·`i386`·`hppa`·`sparc`)와 `ARCH_INCLUDE.h`(`__TARGET_ARCHITECTURE__` → `__ARCHITECTURE__`)뿐입니다.
  - 그 밖의 조건은 `KERNEL_SERVER`·`KERNEL_USER`·`NEW_MACH_IPC`·`MACH_IPC_FLAVOR`·`NORMA_VM`·`SEQNOS`·`MACH_KERNEL`·`MACH_IPC_DEBUG`·`NeXT`(`mach_host.defs`) 등입니다. `__BIG_ENDIAN__`·`BYTE_ORDER` 검사는 없습니다.
  - SDK `mach/sparc/machine_types.defs` 의 SHA 는 `b8fcc484…` 로, 스테이지의 i386 판·m68k 판과 같습니다.
- **`driverServer.defs` 의 SPARC 분기와 원본 바이트.**
  - 258 행 `#elif defined(sparc)` 는 `_IOGetDeviceConfig`·`_IOMapLockShmem`·`_IOUnMapLockShmem`·`_IOMapSparcDeviceMemory` 를 둡니다.
  - 원본 `_driverServer_server_routine`(0xf0091f08)은 `id - 2700` 이 0x26 이하인지 보고 `__data` 0xf0112304(파일 0x112304)의 39 칸 표에서 고릅니다(목록·바이트, python).
  - 활성 19 칸은 2718–2727·2730–2738 입니다. 2724–2727 이 `_kern_IOGetDeviceConfig`·`_kern_IOMapLockShmem`·`_kern_IOUnMapLockShmem`·`_kern_IOMapSparcDeviceMemory` 를 부릅니다. 2700–2717·2728–2729 는 비어 있습니다.
  - 즉 원본은 SPARC 분기의 루틴 선택을 씁니다. EISA 구현 기호(`_kern_IOGetEISADeviceConfig` 등)는 있지만 분배 표에 없습니다.
  - `s5p344-mig1` 의 4 명령(`-typed`/`r_`/`u_` 판/`n_` 판)은 모두 이 `.defs` 이고, 출력 12 개입니다.
- **실기 도구.**
  - `mig` 스크립트는 `-arch` 로 `CPP=/lib/${arch}/cpp` 를 고릅니다(`mig:25,39`). 한 글자 선택지 밖의 `-typed` 등은 cpp 로 넘깁니다(30 행).
  - 파이프 `$CPP … | $migcom` 의 종료 상태는 `migcom` 의 것입니다(40 행). 그래서 cpp 의 실패가 숨을 수 있습니다.
  - `/lib/sparc/cpp` 의 기준 SHA 는 `cdd7f58e…` 이고, `kr_run` 은 이 파일을 해시하지 않습니다.
  - SPARC `specs` 의 미리 정의는 `-Dsparc -DNATURAL_ALIGNMENT -DNeXT … -D__BIG_ENDIAN__ -D__ARCHITECTURE__="sparc"`(`specs-sparc:37`)입니다. 다만 이것은 `cc` 드라이버의 값이고, `mig` 가 직접 부르는 cpp 의 값은 아닙니다.
- **m68k 도구의 함정**(`m3_m68k_generated.py`):
  - 명령 수 단정이 주석 줄의 `-arch i386` 까지 셉니다(`s5p344-mig1` 은 5 대 4).
  - `K07`(25 행)에 DriverKit 경로가 없습니다.
- **구성 머리.**
  - SPARC 빌드는 x86 생성 머리를 그대로 씁니다(`meta_features.h` 가 50 개를 가져옴).
  - x86 표 53 행(confirmed 8, hypothesis 42, undetermined 3), m68k 표 26 행입니다.
  - SPARC 원본 기호 사실: `_sched_usec`·`_sched_usec_elapsed`·`_clock_value` 있음, `_simple_lock`·`_simple_unlock`·`_simple_lock_init` 은 서로 다른 주소, `_objc_registerModule` 있음, `_IFCONTROL_SETIPADDRESS` 없음.

### 812.2 방법(새 도구 `10_tools/reconstruction/m3_sparc_generated.py`; D182 S1 에 따라 m68k 도구를 고치지 않고 SPARC 용으로 새로 둠)
1. **stage.** 9 run 마다 `08_build/runs/tools/m3p812-<run>-stage` 를 만듭니다.
   - 입력은 스테이지 매니페스트 파일만이고, run 의 `src/` 에서 가져와 매니페스트·`input.expected` 의 SHA 를 단정합니다.
   - SDK `mach/sparc/machine_types.defs`(§792 사본, 대상 SHA 목록과 대조)를 `nextdev/mach/sparc/` 에 더합니다. 매니페스트를 둡니다.
2. **cmd.** `run.cmd` 의 `RUN`/`RUNIN` 줄을 낱말로 나눠, 실행 줄마다 정확히 하나인 `-arch i386` 을 `-arch sparc` 로 바꿉니다(단정). 주석 줄은 새 머리말로 바꿉니다. 그 밖은 그대로 둡니다(`RUNIN` 디렉터리, `@R` 인자, `r_`/`u_`/`n_` 판, `EXPECT`).
3. **실기 run** `m3p812-mig1`…`mig9`.
   - 실행 전후에 gcds 로 `/lib/sparc/cpp`·`/lib/i386/cpp`·`/usr/bin/mig`·`/usr/lib/migcom`·`/usr/lib/migcom3` 의 `krsha256` 을 떠서 기준과 같아야 합니다. 결과는 기록 JSON 에 넣습니다.
   - 실패한 run 은 게시하지 않고, 해시를 대조한 로그로 진단 기록에 남깁니다.
   - 모든 명령의 stderr 를 읽어 원래 run 의 stderr 와 비교합니다(cpp 진단이 숨지 않게).
4. **compare.**
   - 원래 run 과 새 run 의 출력 이름 집합이 같아야 하고, 출력마다 바이트를 비교합니다(300 개).
   - 미리 정한 차이 집합: `s5p344-mig1` 의 출력 12 개 전부(`driverServer.defs` 의 SPARC 분기). 나머지 288 은 같아야 합니다.
   - 차이가 나면 diff 를 남기고, `driverServerServer.c` 의 루틴 번호·이름이 원본 분배 표(2718–2727·2730–2738 활성)와 맞는지 대조합니다.
   - 07 의 29 파일: 도구에 "07 파일 → (run, 출력 경로, 후처리)" 표를 명시하고(29 행 단정), 새 출력에 후처리를 거친 것과 비교합니다(`audioReplyUser.c` 는 같은 sed 스크립트). 예측: 28 같음, `driverServerServer.c` 다름.
5. **구성 머리 목록.** 값은 바꾸지 않습니다. 다음을 기록에 표로 둡니다.
   - x86 53 행과 m68k 26 행.
   - 그 근거 아키텍처(x86·m68k 의 상태는 SPARC 확인이 아님).
   - 위 SPARC 기호 사실.
   - 다음에 잴 첫 후보는 `SIMPLE_CLOCK` 입니다.
6. **산출.** 기록 `09_validation/reconstruction/m3-sparc-generated-20261113.json`, 상세는 무시 대상 `08_build/artifacts/m3p812/`.

### 812.3 해석
- 성공은 "이 재구성 명령들을 SPARC 전처리로 다시 돌린 결과" 이며, 원본 빌드의 명령이 꼭 같았다는 뜻은 아닙니다.
- 예측대로면, SPARC 빌드는 07 MIG 출력 28 개를 그대로 쓸 근거를 얻습니다. `driverServerServer.c` 는 SPARC 판이 필요하고, 원본 분배 표가 그 루틴 선택을 뒷받침합니다(요청·응답 배치 전체는 아님).
- 그 판을 07 에 넣는 일은 별도 계획입니다(`driverTypesPrivate.h` 도 필요).
- cpp 의 미리 정의는 효과로만 봅니다: `driverServer` 분기, `mach_host` 의 `NeXT`, `ARCH_INCLUDE` 경로(SPARC·i386 `machine_types.defs` 가 같으므로 경로 자체는 가려지지 않음). 따로 잰 것이 아닙니다.

### 812.4 하지 않는 것
- 07 변경
- 구성 값 시험(`SIMPLE_CLOCK` 등은 다음 절)
- `driverTypesPrivate.h`
- 커밋

### 812.5 codex 검토와 재검증(작업 `kqkndsonp`, 2026-11-13)
내 오류(먼저):
- ① 초안은 07 파일을 새 출력과 그대로 비교하려 했습니다. `audioReplyUser.c` 는 후처리된 파일입니다(codex 회신 전에 제 확인으로도 찾음).
- ② 아키텍처 단어 검색만으로 전처리 조건을 다 봤다고 할 수 없었습니다.
- ③ 차이 집합을 `driverServerServer.c` 와 그 머리로 좁게 적었습니다. `s5p344` 의 12 출력 전부가 맞습니다.
- ④ cpp 미리 정의를 `specs` 로 가정할 뻔했습니다.
- ⑤ SPARC 분기의 근거를 기호 이름으로만 댔습니다. 분배 표가 더 강한 근거입니다.
- ⑥ 실패·stderr 처리를 정하지 않았습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| `audioReplyUser.c` 는 run 출력 + sed 두 줄 | 29 파일 해시 대조(python, 28 같음), PROVENANCE 행·후처리 스크립트·diff 열람 | ✅ 내 오류 ① |
| m68k 도구의 명령 수 단정이 주석 줄까지 셈, `K07` 에 DriverKit 없음 | `m3_m68k_generated.py:25·77-80` 열람, `s5p344-mig1/run.cmd` 열람(실행 4 줄) | ✅ 812.2-2·4 |
| `.defs`·`ARCH_INCLUDE.h` 의 조건 전수 | 9 run `src/` 의 `#if` 계열 python 전수(위 812.1) | ✅ 내 오류 ②(`NEW_IPC_IPC` 철자도 확인) |
| `machine_types.defs` 셋이 같음 | SHA python | ✅ |
| `specs-sparc` 미리 정의는 직접 부르는 cpp 의 측정이 아님 | `specs-sparc:35-37` 열람 | ✅ 내 오류 ④; 효과로만 해석 |
| 원본 분배 표: 기준 2700, 39 칸, 활성 19, 2724–2727 = SPARC 분기 | 목록 0xf0091f08–0xf0091f38 열람, 표 0xf0112304 를 바이트로 풀어 각 칸이 부르는 `_kern_*` 확인(python) | ✅ 내 오류 ⑤ |
| run `src/` 복원이 맞음, 출력 300 | 매니페스트·SHA python, 출력 재귀 집계 300(처음 제 집계는 하위 디렉터리를 빼 132 — 고침) | ✅ |
| 성공은 재현이지 원본 명령 동일성이 아님; `-typed` 는 cpp 로 감 | `mig:17-30` 열람 | ✅ 812.3 |
| cpp 실패가 파이프에서 숨을 수 있음, 실패 run 은 진단으로 | `mig:40`, `kr_run.py:326-330` 열람 | ✅ 내 오류 ⑥ |
| MIG 파일 29 = C 25 + 머리 4, 24 객체 OBJECT_MATCH | PROVENANCE 목록, §809·§810 기록 python | ✅ |
| 구성 표 수와 기호 사실, `GDB` 는 부재로 정해지지 않음 | 표 python, 기호표 python | ✅ 812.2-5 |
| cpp 의 미리 정의를 직접 재라(탐침) | `kr_run` 허용 도구에 `/lib/sparc/cpp` 없음(`kr_run.py:39-41`) | ⚖️ 이번에는 효과로만 보고 한계를 812.3 에 적음 |

### 812.6 결과(2026-11-13; 실기는 MIG 실행만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m3-sparc-generated-20261113.json`)
- **도구.** `10_tools/reconstruction/m3_sparc_generated.py`(stage·cmd·compare)와 합성 시험 `test_m3_sparc_generated.py`(3 개 통과)를 썼습니다.
- **구현·준비 중 내 오류:**
  - ① 사실 수집 때 셸 반복에서, 지워진 스테이지 경로에 `find`/`grep` 을 빈 인자로 돌려 명령이 멈췄습니다. 멈추고 run 의 `src/` 사본으로 다시 확인했습니다.
  - ② 출력 수를 처음에 하위 디렉터리를 빼고 세어 132 로 잘못 얻었습니다(맞는 수 300).
  - 결과에는 영향이 없습니다.
- **스테이지 9 개** `08_build/runs/tools/m3p812-<run>-stage`.
  - 원래 매니페스트 파일을 run 의 `src/` 에서 SHA 단정하며 되살렸고, SDK `mach/sparc/machine_types.defs` 를 더했습니다.
  - 파일 수는 6·9·9·58·61·59·59·61·29 입니다.
- **명령.** 원래 `RUN`/`RUNIN` 46 줄에서 `-arch i386` → `-arch sparc` 만 바꿨습니다(줄마다 하나, 단정).
- **실기 run** `m3p812-mig1`…`mig9`: 모두 종료 0, 게시했습니다.
  - 실행 전후 도구 해시가 같고 기준과도 같습니다: `/lib/sparc/cpp` `cdd7f58e…`(§792 기준), `/lib/i386/cpp`·`mig`·`migcom`·`migcom3`(§434 기록). 해시 파일은 `08_build/artifacts/m3p812/tools-{pre,post}.txt` 입니다.
- **대조:**
  - 출력 이름 집합이 9 run 모두 같습니다. 출력 300 가운데 같음 288, 다름 12 입니다. 다른 12 는 모두 미리 정한 `s5p344-mig1` 의 출력(`driverServer.defs` 의 `-typed`/`r_`/`u_`/`n_` 판 각 서버·사용자·머리)이고, 예측 밖의 차이는 0 입니다.
  - stderr 46/46 이 원래 run 과 같습니다.
  - `RUNIN` 이 `src/` 안에 쓴 `kern_server_handler.h` 도 같습니다.
  - 07 MIG 파일 29 가운데 28 이 `-arch sparc` 출력과 같습니다. `audioReplyUser.c` 는 기록된 sed 후처리를 거친 뒤 같습니다. 다른 것은 `driverServerServer.c` 하나입니다.
- **`driverServerServer.c` 의 SPARC 판.**
  - 분배 표는 39 칸(2700–2738)이고 활성 19 칸입니다. 빈 칸(2700–2717·2728–2729)이 원본 `_driverServer_server_routine` 의 표(0xf0112304)와 같습니다.
  - 활성 칸마다 `_X_<이름>` 이 원본 칸이 부르는 `_kern_<이름>` 과 맞습니다. 2724–2727 은 `IOGetDeviceConfig`·`IOMapLockShmem`·`IOUnMapLockShmem`·`IOMapSparcDeviceMemory` 입니다.
  - i386 판은 이 네 칸이 EISA 루틴이라 원본과 다릅니다.
- **구성 머리 목록**(값 변경 없음): x86 53 행·m68k 26 행과 근거 아키텍처, SPARC 기호 사실을 기록에 두었습니다. 다음 후보는 `SIMPLE_CLOCK` 입니다.
- **재현과 검증.**
  - 대조를 두 번 돌린 기록은 출력 디렉터리 이름(`cmp-a`/`cmp-b`)만 다르고, 그것을 맞추면 같습니다. diff 파일 12 개도 같습니다(도구 SHA `41090282…`, 기록 SHA `cab0b0a0…`).
  - 독립 검증 `scratch/p812/verify812.py` 37 항목이 모두 통과했습니다. 이 스크립트는 프로젝트 도구를 가져오지 않습니다. 확인한 것은 다음과 같습니다.
    - 도구 해시, 스테이지 복원, 명령 치환.
    - 출력 이름·바이트, 07 의 29 파일(후처리 포함).
    - 분배 표를 칸마다 원본과 대조.
- **판단.**
  - SPARC 빌드는 07 MIG 출력 28 개를 그대로 쓸 근거를 얻었습니다(이 재구성 명령들을 SPARC 전처리로 다시 돌린 결과가 바이트까지 같음).
  - `driverServerServer.c` 는 SPARC 판이 필요하며, 그 루틴 선택은 원본 분배 표와 칸마다 맞습니다(요청·응답 배치 전체는 컴파일 뒤 대조할 일).
  - SPARC 판을 07 에 넣는 일과 `driverTypesPrivate.h` 는 별도 계획입니다.
  - cpp 미리 정의는 효과로만 확인했습니다: `sparc` 분기, `NeXT`(`mach_host` 같음).

## 813. M3-SPARC-5 — `SIMPLE_CLOCK 1` 을 SPARC 시험 스테이지에서 재컴파일로 시험(코딩 전 계획, 2026-11-13; 07 변경 없음, 측정만)
§812 의 구성 머리 목록에서 첫 후보로 둔 `SIMPLE_CLOCK` 을 잽니다. m68k §432 와 같은 꼴입니다. 지금 SPARC 빌드는 x86 생성 머리의 `SIMPLE_CLOCK 0` 을 씁니다.

### 813.1 사실(읽기 전용; 검토 재검증)
- **x86 표**(`config_options.tsv`, `simple_clock`): 값 0, hypothesis(plans 117–119: x86 원본에 `_sched_usec` 없음; 반대 근거로 `_sched_usec_elapsed` 를 남김).
- **m68k 표**: 값 1, confirmed(§432).
- **SPARC 원본:**
  - `_sched_usec` 0xf013c480·`_sched_tick` 0xf013c298 은 `__DATA,__common`, `_sched_usec_elapsed` 0xf006e388·`_clock_value` 0xf0097908 은 `__text` 에 있습니다.
  - 원본 함수의 꼴(목록 열람, 주소 계산 python):
    - `_sched_init`(120 B): `_ast_init` 호출(0xf0070c04)의 지연 슬롯이 `clr [0xf013c480]`(`sched_usec = 0`)입니다.
    - `_recompute_priorities`(128 B): `_set_timeout`(0xf00719e8) → `_sched_usec_elapsed`(0xf00719f0) → `[_sched_usec]` 읽기(0xf00719fc), `(5*old+3*new)/8`(0xf0071a00–0xf0071a1c, 부호 보정 포함) → 저장(0xf0071a30) → `_clear_wait`(0xf0071a38).
    - `_thread_info`(648 B): `[_sched_usec]` 읽기(0xf0075808), 자리 이동·더하기로 `*1000000`, `.div`(0xf0075820)로 나누어 `[%i2+0x10]`(`cpu_usage`)에 저장합니다.
  - 이 꼴은 `SIMPLE_CLOCK` 블록(`sched_prim.c:229-231·1154-1168`, `thread.c:1640-1646`)의 모양입니다. 매크로 철자의 증명은 아닙니다.
- **소스의 쓰임.** 스테이지 전체(SDK·생성 머리 포함)에서 주석을 뺀 `SIMPLE_CLOCK` 토큰은 다음뿐입니다: `kern/sched.h:244-251`(`extern int sched_usec`), `kern/sched_prim.c:111-113·229-231·1154-1168`, `kern/thread.c:1640-1646`, `generated/simple_clock.h`.
- **지금 객체**(m3p811-cc): `_thread_info` 600 B, `_sched_init` 112 B, `_recompute_priorities` 76 B. 원본보다 각 48·8·52 B 짧습니다.
  - 두 객체(`thread.o`·`sched_prim.o`)는 `__DATA,__data` 는 배치되지만 `__TEXT,__text` 는 하나의 배치값이 없습니다.
  - §810 의 호출 순서 비교는 객체 길이로 자른 창이었습니다. 원본 `_recompute_priorities` 의 전체 호출은 셋입니다.
- **의존 목록.** 221 객체 가운데 `kern/sched.h` 를 읽는 것이 106 입니다(두 대상 + 대조군 104).
  - `simple_clock.h` 는 어느 `-M` 목록에도 없습니다. 모든 컴파일이 `-imacros src/generated/meta_features.h` 로 가져오기 때문입니다.
  - 그래서 `-M` 만으로는 의존 증명이 되지 않습니다.
- **기타:**
  - `_hardclock`(`bsd/kern/kern_clock.c`)의 원본 호출 `_clock_value`(0xf0009d98)·`__udivdi3`(0xf0009dc8)는 `SIMPLE_CLOCK` 과 무관합니다(그 소스에 토큰 없음).
  - `sched_usec_elapsed` 의 07 정의는 `kern/ns_timer.c:160` 입니다(SPARC 에서 i386 asm 으로 미컴파일).

### 813.2 방법(새 도구 `10_tools/reconstruction/m3_sparc_config.py`)
1. **시험 스테이지** `m3p813-stage` = `m3p811-stage` + `generated/simple_clock.h` 의 값 줄만 `1` 로 바꾼 것.
   - 매니페스트로 바뀐 파일이 그 하나뿐임을 단정합니다. 07 은 바꾸지 않습니다.
   - `-imacros` 감사:
     - 221 명령 모두 `-imacros src/generated/meta_features.h` 를 가집니다.
     - `meta_features.h` 가 가져오는 생성 머리 50 개는 다른 파일을 가져오지 않습니다.
     - 그 가운데 내용이 바뀐 것은 `simple_clock.h` 하나입니다.
2. **입력 동등성.**
   - §809 의 73 은 `m3p809-stage` 에서 컴파일되었습니다. 그 기록된 의존 파일이 모두 새 스테이지에 같은 SHA 로 있음을 단정합니다.
   - §811 의 148 도 같은 방식으로 단정합니다.
   - 변경 파일은 `simple_clock.h` 와 §811 의 16 입니다.
3. **명령.** 221 객체 + `-M`(442 명령)입니다. 73 은 `m3p809-cc2`, 148 은 `m3p811-cc` 의 `run.cmd` 와 줄마다 같고, 접두만 `T813__` 로 바꿉니다(단정). 게시 run `m3p813-cc` 입니다. 컴파일이 새로 실패할 수 있으므로 전체를 재고, 실패는 진단으로 남깁니다.
4. **미리 정한 기준.**
   - 대조군 219(두 대상 제외)는 기준 객체와 `canon`·`obj_sig` 가 같아야 합니다. `obj_sig` 는 STABS 기호의 내용과 수를 빼고, 비 STABS 기호(COMMON 포함)는 봅니다.
     - `sched.h` 를 거치는 104 는 `extern` 선언이 하나 늘 뿐이므로 객체 불변을 예측합니다(전처리 불변은 아님). 디버그 정보 차이는 허용합니다.
     - 예상 밖의 COMMON 생성은 실패입니다.
   - 대상 둘은 세 함수마다 다음을 적습니다(이전 = m3p811-cc, 이후 = m3p813-cc):
     - 크기(원본과 같은지).
     - 함수 단위 L1: 대상 함수의 시작이 원본 주소에 오도록 `__text` 배치를 주어 돌립니다. 재배치 대상·가산값까지 봅니다.
     - 가린 외부 구간: 모든 외부 `__text` 기호를 넘겨 경계를 잡습니다.
     - 원본 전체 범위와의 호출 순서.
     - `_sched_usec` 참조.
     - "같음" 은 크기 같음 + 함수 단위 L1 MATCH 일 때만입니다.
   - `sched_prim.o` 에 `_sched_usec` 이 COMMON 으로 생기는지(원본은 `__common`)도 봅니다.
5. **산출.** 기록 `09_validation/reconstruction/m3-sparc-config-simple_clock-20261113.json`, 상세는 무시 대상 `08_build/artifacts/m3p813/`.

### 813.3 해석(미리 정함)
- 대조군 219 가 같고 세 함수가 "같음" 이면, `SIMPLE_CLOCK 1` 을 바이트가 뒷받침하는 SPARC 구성 후보로 기록합니다.
- 일부만 같으면, 같아진 것과 남은 차이를 그대로 적습니다. 원본 명령 꼴(813.1)은 따로 확인된 근거로 남습니다.
- 07 반영(SPARC 구성 표와 `gen_config_headers.py` 의 SPARC 확장, `v183.34/sparc/generated/`)은 별도 계획입니다.
- 링크·실행에 대해서는 말하지 않습니다(`ns_timer` 미컴파일).

### 813.4 하지 않는 것
- 07·공유 도구 변경
- 다른 구성 값
- `_hardclock`·`ns_timer`
- 커밋

### 813.5 codex 검토와 재검증(작업 `k0vrw47no`, 2026-11-13)
내 오류(먼저):
- ① 초안에 "객체는 `_clear_wait`" 라고, 잘린 창의 비교를 그대로 적었습니다. 원본도 `_clear_wait` 를 부르며, 셋째 호출입니다.
- ② "L1 배치 없음" 은 `__text` 만의 일입니다(`__data` 는 배치됨).
- ③ 의존 증명을 명령 같음으로만 잡았습니다. `-imacros` 로 들어오는 `simple_clock.h` 는 `-M` 에 나오지 않습니다.
- ④ 대조군을 "전처리가 바뀌지 않는 객체" 처럼 적었습니다. `sched.h` 를 거치는 104 는 전처리가 바뀝니다.
- ⑤ `compare_object` 의 같음을 재배치 검증으로 쓸 뻔했습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 813.1 의 표·소스 줄·기호 절이 맞음, 다른 토큰 없음 | 표 행·소스 줄 열람, 기호 절 python(macho_obj) | ✅ |
| 원본 세 함수의 꼴과 주소 | 목록 0xf00719c8–0xf0071a3c, 0xf0070b9c–0xf0070c08, 0xf0075800–0xf0075828 열람, 0xf013c400+0x80 = 0xf013c480(python) | ✅(나도 먼저 읽음) |
| 크기 600/648·112/120·76/128, 원본 `_recompute_priorities` 는 `_clear_wait` 까지 셋 호출 | python(원본 기호 범위·객체 기호) | ✅ 내 오류 ①② |
| 73 의 입력이 같음, 그러나 `-M` 에 `simple_clock.h` 없음 | 221 의존 목록 python: `simple_clock.h` 0 | ✅ 내 오류 ③; `-imacros` 감사를 더함 |
| `sched.h` 를 거치는 객체 106(대조군 104) | 221 의존 목록 python | ✅ 내 오류 ④ |
| `compare_object` 는 가린 같음이고, 대상 이름만 넘기면 구간이 늘어남 | `m0_sparc_opt.py:335-356`, `m0_m68k_cause.py:87-98`(`ext_spans`) 열람 | ✅ 내 오류 ⑤; 모든 외부 기호를 넘기고 함수 단위 L1 을 더함 |
| 전체 221 run 은 필요하지 않음(대상 + 대표 대조군이면 됨) | 설계 | ⚖️ 비용이 작고 회귀 증거가 완전하므로 전체를 돌림 |
| `_hardclock` 차이는 이 스위치로 회복되지 않음 | 원본 호출 python(0xf0009d98 `_clock_value`, 0xf0009dc8 `__udivdi3`), `kern_clock.c` 에 토큰 없음 | ✅ 범위 밖 |
| "후보" 로만 기록 | 설계 | ✅ 813.3 |

### 813.6 결과(2026-11-13; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m3-sparc-config-simple_clock-20261113.json`)
- **도구.** `10_tools/reconstruction/m3_sparc_config.py`(stage·cmd·compare)와 합성 시험 `test_m3_sparc_config.py`(3 개 통과)를 썼습니다.
- **스테이지 `m3p813-stage`.** 891 파일이고, `m3p811-stage` 와 다른 파일은 `generated/simple_clock.h`(`#define SIMPLE_CLOCK 1`) 하나입니다.
  - `-imacros` 감사: 명령 442/442 가 `meta_features.h` 를 가져오고, 그 가져오기 50 에 중첩 0, 바뀐 것은 `simple_clock.h` 뿐입니다.
  - 입력 동등성: 기준 run 의 의존 항목 2,849(m3p809-cc2)·12,921(m3p811-cc)이 모두 새 스테이지와 SHA 가 같습니다.
- **run `m3p813-cc`**(221 컴파일 + `-M` = 442 명령; 기준 run 의 줄과 같고 접두만 `T813__`): 모두 종료 0, 게시했습니다(1106 파일).
- **대조군 219:** 기준 객체와 `canon`·`obj_sig` 가 같고, 파일째도 219 모두 같습니다. 의존 목록도 같고, COMMON 변화는 0 입니다.
- **대상 둘**(함수 단위 L1 = 그 함수가 원본 주소에 오도록 `__text` 배치):

  | 함수 | 이전(SIMPLE_CLOCK 0) | 이후(SIMPLE_CLOCK 1) |
  |---|---|---|
  | `_thread_info` | 600 B(원본 648) | 648 B, L1 MATCH, 가린 구간 같음, 호출 순서 같음 |
  | `_recompute_priorities` | 76 B(원본 128) | 128 B, L1 MATCH, 가린 구간 같음, 호출 순서 같음(`_set_timeout` → `_sched_usec_elapsed` → `_clear_wait`) |
  | `_sched_init` | 112 B(원본 120) | 120 B, `clr [_sched_usec]` 를 포함해 같고, L1 DIFF 는 낱말 2 개 |

  - `_sched_init` 의 남은 2 낱말은 `recompute_priorities_timer` 의 `fcn`·`param` 쓰기 변위입니다(객체 +0x20/+0x24, 원본 +0x28/+0x2c). 재배치는 모두 맞습니다.
    - 이것은 `SIMPLE_CLOCK` 과 무관한 구조체 배치 차이입니다. `struct timer_elt` 앞의 `struct _thread_call` 이 원본에서 8 B 큽니다.
    - python 계산: 지금 필드로는 0x20 이고, `deadline` 이 8 바이트 정렬의 64 비트 형이면 0x28 입니다. m68k(2 바이트 정렬)와 x86 에서는 둘 다 0x20 이므로 거기서는 드러나지 않습니다. 이것은 후보입니다.
  - `sched_prim.o` 에 `_sched_usec` 이 COMMON 으로 생겼습니다(원본은 `__common`).
- **재현과 검증.**
  - 대조를 두 번 돌린 기록이 바이트까지 같습니다(`098e1ef1…`; 도구 SHA `6d118f79…`).
  - 독립 검증 `scratch/p813/verify813.py` 15 항목이 모두 통과했습니다. 이 스크립트는 프로젝트 도구를 가져오지 않습니다. 확인한 것은 다음과 같습니다.
    - 스테이지 차이, 219 파일째 같음.
    - 세 함수를 자체 Mach-O 해석으로 원본과 대조: `_thread_info` 일반 낱말 141·외부 재배치 21, `_recompute_priorities` 17·14(+같은 객체 안 참조 1, 명령 꼴만). 외부 재배치는 원본 기호 주소의 `hi22`/`lo10`/호출 대상으로 따로 계산했습니다.
    - `_sched_init` 의 2 낱말, 구조체 크기 계산, COMMON.
- **판단.**
  - `SIMPLE_CLOCK 1` 은 바이트가 뒷받침하는 SPARC 구성 후보입니다. 대조군 219 는 그대로이고, `_thread_info`·`_recompute_priorities` 는 원본과 같아집니다. `_sched_init` 의 `SIMPLE_CLOCK` 부분(`sched_usec = 0`)도 같습니다.
  - x86 표의 값(0)은 x86 원본의 근거이고, SPARC 와 m68k 에서는 1 입니다.
  - 07 반영(SPARC 구성 표 + `gen_config_headers.py` 의 SPARC 확장 → `v183.34/sparc/generated/simple_clock.h`)은 별도 계획입니다.
  - `struct _thread_call` 의 SPARC 크기(0x28)는 다음 M3 항목(구조체 변위 근거)의 후보입니다.

## 814. M3-SPARC-6 — `struct _thread_call` 의 64 비트 `deadline`(SPARC 에서 8 바이트 정렬)을 시험 스테이지에서 재컴파일로 시험(코딩 전 계획, 2026-11-13; 07 변경 없음, 측정만)
§813 에서 `_sched_init` 의 남은 2 낱말은 `struct timer_elt` 앞의 `struct _thread_call` 크기 차이(원본 0x28, 07 0x20)로 보였습니다. 이번 절은 이 구조체 배치를 원본 바이트로 확인하고, 시험 스테이지에서 재컴파일로 잽니다. M3 끝 조건의 "구조체 오프셋 근거" 에 해당합니다.

### 814.1 사실(읽기 전용; 검토 재검증)
- **07 의 구조체.**
  - `kern/time_out.h:70-77`: `struct timer_elt { struct _thread_call call; int (*fcn)(); char *param; unsigned long ticks; int set; }`.
  - `kern/thread_call_private.h:49-57` 은 Darwin 0.1 원문입니다(PROVENANCE 37 행, 원문과 바이트 같음). `deadline` 은 `tvalspec_t`(`struct { unsigned int tv_sec; clock_res_t tv_nsec; }`)입니다.
  - 지금 SPARC 컴파일(T813 `thread.o` STABS)은 `_thread_call` 0x20(`deadline` +0x14, `status` +0x1c), `timer_elt` 0x30, `struct thread` 0x18c 입니다. `timer` 는 0x118, `depress_timer` 는 0x148, `active` 는 0x178, `ast` 는 0x17c 입니다.
- **07 `kern/callout.c`**(D024)는 같은 꼴의 자기 구조체 `callout_entry` 를 두고, 그 `deadline` 은 `unsigned long long` 입니다. T813 `callout.o` 에서 이 구조체는 0x28(`deadline` +0x18, `status` +0x20)입니다.
- **원본 변위**(목록 열람, 일부 바이트 대조; 표의 차이는 python):

  | 구성원 | T813 | 원본 | 원본 근거 |
  |---|---:|---:|---|
  | `call.func` / `spec_proto` / `status` | +0x8/+0x10/+0x1c | +0x8/+0x10/+0x20 | `_init_timeout_element` 0xf00699bc–0xf00699c4 |
  | `call.deadline` | +0x14 | +0x18(8 B) | `_calloutEntryDispatchDelayed` `std %l2,[%i0+0x18]` 0xf00770a0 |
  | `timer_elt.fcn` / `param` | +0x20/+0x24 | +0x28/+0x2c | `_thread_timeout_setup` 0xf0070ca4/0xf0070ca8; `service_timer` 0xf0069988/0xf006998c |
  | `timer_elt.set` | +0x2c | +0x34 | `_set_timeout` 0xf0069a38; `service_timer` 0xf0069984 |
  | `thread.timer` | 0x118 | 0x118 | `_thread_timeout_setup` 0xf0070cb0; `_thread_set_timeout` 0xf0070c78 |
  | `thread.depress_timer` | 0x148 | 0x150 | 0xf0070cc8; `_thread_depress_priority` 0xf0072aa8 (`set` +0x184 = 0x150+0x34, 0xf0072a94) |
  | `thread.active` | 0x178 | 0x188 | `_thread_terminate` 0xf00748f4·0xf0074908 |
  | `thread.ast` | 0x17c | 0x18c | 0xf00669dc(앞 줄 0xf00669d8 은 `_need_ast` 0xf0133d60) |
  | `thread.processor_set` | 0x180 | 0x190 | `_thread_get_assignment` 0xf0075bc4 |
  | `thread.bound_processor` | 0x184 | 0x194 | `_thread_bind` 0xf0071214 |
  | `thread.allocInProgress` | 0x188 | 0x198 | 0xf00740d0 |
  | `sizeof(struct thread)` | 0x18c | 0x1a0 | `_thread_init` `mov 0x1a0,%o0`(0xf0073ff4, 뒤에 `_zinit`), `_thread_create` `_memcpy` 크기 `0x1a0`(0xf0074144) |

- **계산**(python):
  - `deadline` 이 8 바이트 정렬 64 비트 형이면 `_thread_call` 0x28, `timer_elt` 0x38 입니다. 두 타이머 뒤 필드는 +16 B 밀리고, `struct thread` 는 끝 0x19c 를 8 정렬해 0x1a0 이 됩니다. 이 값들은 표의 원본 값과 모두 같습니다.
  - x86(정렬 4)·m68k(정렬 2)에서는 두 꼴의 배치가 같습니다.
- **64 비트 산술.** 원본은 `deadline` 을 정수 64 비트로 다룹니다: `_calloutDeadlineFromInterval` 의 `addcc`/`addx`(0xf0076974/0xf0076978), 타이머 도우미의 `ldd [%i0+0x18]` 와 `subcc`/`subx`(0xf007678c–0xf0076798). 값은 `%o0:%o1` 로 돌려줍니다.
  - 배치만 보면 8 바이트 정렬 `tvalspec` 도 같은 배치를 냅니다. 다만 위 산술은 정수 스칼라(나노초)를 뒷받침합니다.
- **소스의 쓰임.**
  - 컴파일 대상 221 과 그 포함 파일에서 `deadline` 구성원을 쓰는 곳은 `callout.c` 의 자기 구조체뿐입니다(`thread_call.c` 는 대상 아님).
  - `thread_call_private.h` 를 거치는 객체는 104, 거치지 않는 객체는 117 입니다. 104 가운데 14 는 지금 `__text` 하나의 배치가 없습니다(`thread`·`mach_clock`·`kern_clock`·`vm_kern`·`init_main` 등).

### 814.2 방법(새 도구 `10_tools/reconstruction/m3_sparc_struct.py`; `m3_sparc_config.py` 의 함수를 고치지 않고 가져다 씀)
1. **시험 스테이지** `m3p814-stage` = `m3p813-stage` + `src/kern/thread_call_private.h` 의 `tvalspec_t deadline;` 를 `unsigned long long deadline;` 로 바꾼 것. 바뀐 파일은 그 하나여야 합니다(매니페스트 단정).
   - 기준은 §813 의 누적 후보(`SIMPLE_CLOCK 1`)입니다. 비교 기준이 `m3p813-cc` 이므로 이번 변경만 갈라집니다.
2. **명령.** `m3p813-cc` 의 `run.cmd` 와 줄마다 같고, 접두만 `U814__` 입니다(442 명령). 게시 run `m3p814-cc` 입니다.
3. **미리 정한 기준.**
   - 대조군: 거치지 않는 117 은 `canon`·`obj_sig`(STABS 제외)가 기준과 같아야 합니다. 거치는 104 는 바뀌어도 되고, 바뀌지 않아도 됩니다.
   - 바뀐 객체의 함수마다(원본 기호가 있는 외부·정적 이름) 이전/이후의 상태를 매깁니다:
     - "같음": 원본 크기와 같고, 원본 주소에 배치한 함수 단위 L1 이 MATCH(재배치 대상까지).
     - "크기 같음·DIFF".
     - "크기 다름".
     - "모름": 원본 기호 없음이거나 배치 불가.
   - "나빠짐" 은 이전이 "같음" 이고 이후가 아닌 것입니다. 나빠짐이 0 이어야 합니다.
   - 근거 자리(함수 단위): `_sched_init`, `_init_timeout_element`, `_set_timeout`, `_reset_timeout`, `_thread_set_timeout`, `_thread_timeout_setup`, `_thread_depress_priority`, `_thread_depress_abort`, `_swtch_pri`, `_thread_bind`, `_thread_get_assignment`, `_thread_init`, `_thread_create`, `_thread_terminate`, `_thread_handoff`, `_thread_invoke`. 각 자리의 이전/이후 상태를 적습니다.
   - 정적 `service_timer` 는 이름이 없어 객체의 가린 구간·바이트로만 적습니다.
   - 객체 판정(OBJECT_MATCH 수)과 배치 가능 여부의 변화를 따로 적습니다(배치가 생기면 셈의 모집단이 바뀌므로 함수 상태와 섞지 않음).
4. **산출.** 기록 `09_validation/reconstruction/m3-sparc-config-thread_call-20261113.json`, 상세는 무시 대상 `08_build/artifacts/m3p814/`.

### 814.3 해석(미리 정함)
- 대조군 117 이 같고 나빠짐이 0 이며 근거 자리가 "같음" 쪽으로 가면, 다음을 기록합니다.
  - "SPARC 의 `_thread_call.deadline` 은 8 바이트 정렬이고, 원본 산술로 보아 64 비트 정수" 를 바이트가 뒷받침하는 구조체 후보로 둡니다.
  - 배치는 확인된 사실이고, 정수 스칼라 해석은 따로 뒷받침됩니다. C 철자(`unsigned long long`·`ns_time_t` 등)는 정하지 않습니다.
- 나빠짐이 있으면 결론 없이 목록으로 적습니다.
- 07 반영은 별도 계획입니다.
  - Darwin 원문 파일을 고치거나 SPARC 덮어쓰기에 둡니다.
  - 고지를 유지하고, PROVENANCE 의 "verbatim" 을 수정 출처로 바꾸며, MODIFICATIONS 와 x86·m68k 회귀 관문을 함께 둡니다.
- 이 측정은 SPARC 커널의 완성이나 링크를 뜻하지 않습니다.

### 814.4 하지 않는 것
- 07 변경, `callout.c` 의 소스 차이(M5), 커밋

### 814.5 codex 검토와 재검증(작업 `kd935yrks`, 2026-11-13)
내 오류(먼저):
- ① `sizeof(struct thread)` 의 예측(0x1a0, +20 B)과 그 원본 근거(`_thread_init`·`_thread_create`)를 빠뜨렸습니다.
- ② `kern_synch.c` 를 `timer_elt` 의 직접 사용자로 적었습니다. 실제로는 `_thread_set_timeout` 을 부릅니다.
- ③ "`struct thread` 를 쓰는 모든 소스가 영향" 은 과합니다. 옮겨진 구성원·크기를 쓰는 곳만 바뀝니다.
- ④ 판정 수·객체 판정만으로 나아짐·나빠짐을 재려 했습니다. 배치 가능 여부가 바뀌면 모집단이 바뀝니다.
- ⑤ 근거 자리 목록이 모자랐습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 지금 배치(STABS)와 계산이 맞음 | T813 `thread.o` STABS python(`_thread_call` s32, `timer_elt` s48, `thread` s396), 배치 계산 python | ✅ |
| 원본 `deadline` 경로의 변위 | 목록 0xf00699b0–0xf0069a38, 0xf007704c–0xf0077144 열람 | ✅ |
| `depress_timer` 0x150, `active` 0x188, `processor_set` 0x190, `bound_processor` 0x194, `allocInProgress` 0x198, `_thread_timeout_setup` 의 +0x140/+0x144/+0x178/+0x17c | 목록 0xf0070c98–0xf0070cc8, 0xf0072a94, 0xf00748f4, 0xf0075bc4, 0xf0071214, 0xf00740d0 열람 | ✅ 표에 넣음 |
| `struct thread` 0x1a0: `_thread_init` → `_zinit`, `_thread_create` → `_memcpy` | 목록 0xf0073ff4(뒤 0xf0074008 `_zinit`), 0xf0074140–0xf0074144(`_memcpy` 0xf00072a0) 열람, `(0x19c+7)//8*8 = 0x1a0` python | ✅ 내 오류 ① |
| `service_timer` 의 +0x34/+0x28/+0x2c | 목록 0xf0069984–0xf006998c 열람 | ✅ |
| 64 비트 산술 `addcc/addx`·`ldd`+`subcc/subx` | 목록 0xf0076974–0xf0076978, 0xf007678c–0xf0076798 열람 | ✅ 814.1 |
| 8 바이트 정렬 `tvalspec` 도 같은 배치 | 설계(배치 계산) | ✅ 814.3 의 구분 |
| `kern_synch.c` 는 `_thread_set_timeout` 을 부름 | 07 grep(`kern_synch.c` 에 `timer_elt` 직접 사용 없음) | ✅ 내 오류 ② |
| 의존 104·비의존 117, 104 가운데 14 는 `__text` 배치 없음 | `m3p813-cc` 의존 목록 python(104), 배치 python(14, 목록 같음) | ✅ 내 오류 ③④ |
| `thread_call_private.h` 는 Darwin 원문, 07 반영 때 고지·출처 처리 | PROVENANCE 37 행 열람 | ✅ 814.3 |

### 814.6 결과(2026-11-13; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m3-sparc-config-thread_call-20261113.json`)
- **도구.** `10_tools/reconstruction/m3_sparc_struct.py`(stage·cmd·compare; `m3_sparc_config.py` 의 함수를 가져다 씀)와 합성 시험 `test_m3_sparc_struct.py`(3 개 통과)를 썼습니다.
- **스테이지 `m3p814-stage`.** `m3p813-stage` 와 다른 것은 `src/kern/thread_call_private.h` 54 행(`unsigned long long deadline;`) 하나입니다.
- **run `m3p814-cc`**(442 명령, `m3p813-cc` 와 줄마다 같고 접두만 `U814__`): 모두 종료 0, 게시했습니다(1106 파일).
- **대조**(기준 `m3p813-cc`):
  - 대조군 117(이 머리를 거치지 않음)은 `canon`·`obj_sig` 가 같고, 파일째도 같습니다.
  - 거치는 104 가운데 바뀐 것은 19 입니다. 바뀐 객체의 함수 246 의 상태 전이는 다음과 같습니다.
    - 같음→같음 184.
    - 크기 같음·DIFF → 같음 49, 크기 다름 → 같음 1(`_thread_init`).
    - 크기 같음·DIFF → 크기 같음·MATCH_UNVERIFIED 2(`_set_timeout`·`_reset_timeout`).
    - 그대로 남은 것 10: 크기 다름 6, 크기 같음·DIFF 2(`kern_exit` 의 `_init_process`·`_waitpgrp`), MATCH_UNVERIFIED 2.
    - **나빠짐 0** 입니다.
    - 크기 다름 6 은 원본 범위가 이름이 지워진 정적 함수까지 덮는 경우입니다(`clnt_kudp`·`nfs_vnodeops`·`_clock_interrupt`).
  - 근거 자리 16 가운데 14 가 "같음"(이전에 이미 같음이던 `_thread_set_timeout`·`_swtch_pri` 포함)이고, `_set_timeout`·`_reset_timeout` 은 MATCH_UNVERIFIED(크기·바이트 같음, 참조 하나 미검증)입니다.
  - OBJECT_MATCH 는 140 → **155** 입니다. 새로 맞은 15 는 다음과 같습니다: `priority`·`ipc_sched`·`processor`·`task`·`thread`·`sched_prim`·`syscall_subr`·`sys_generic`·`clnt_kudp`·`ast`·`kern_resource`·`kern_synch`·`kern_sig`·`exception`·`ipc_mig`.
  - `__text` 배치가 되는 객체는 197 → 198 입니다.
  - 새 `thread.o` 의 STABS 크기는 `_thread_call` 0x28, `timer_elt` 0x38, `struct thread` 0x1a0 으로, 원본의 `_zinit`·`_memcpy` 크기와 같습니다.
- **재현과 검증.**
  - 대조를 두 번 돌린 기록이 바이트까지 같습니다(`ec1d2846…`; 도구 SHA `e481eb27…`).
  - 독립 검증 `scratch/p814/verify814.py` 6 항목이 모두 통과했습니다. 이 스크립트는 프로젝트 도구를 가져오지 않고, 자체 Mach-O 해석과 재배치 계산을 씁니다. 확인한 것은 다음과 같습니다.
    - 스테이지 한 줄 차이, 대조군 117 파일째 같음, STABS 크기.
    - 새로 맞은 15 객체의 크기가 같은 외부 함수 220 개 모두가 원본과 같음.
      - 외부 참조는 기호 주소+가산값(PAIR 결합)으로 계산했습니다.
      - 내부 참조는 `__text` 배치 차이로 계산하고, 기호 없는 데이터 절은 참조 짝에서 배치를 추론한 뒤 절 바이트(재배치 자리 제외)를 대조했습니다.
      - 문자열 절은 내용으로 비교했습니다.
- **검증 중 내 오류**(결과에는 영향 없음, 도구 판정이 맞았음): 독립 검증 스크립트의 재배치 처리를 세 번 고쳤습니다.
  - ① 가산값 0 만 받음.
  - ② 점프 표(내부 VANILLA)를 명령 꼴로 비교.
  - ③ 기호 없는 데이터 절을 문자열로 비교.
  - 처음에는 180/220 이었고, 고친 뒤 220/220 이 되었습니다. 또 §813 의 검증 스크립트는 PAIR 를 갖는 종류를 (2,3,6,9,10) 으로 적었습니다. 맞는 것은 (2,3,6,7,8) 입니다. §813 의 대상 함수에는 6–10 종류가 없어 그 결과는 그대로입니다.
- **판단.**
  - SPARC 의 `struct _thread_call.deadline` 은 8 바이트 정렬입니다(배치는 확인된 사실). 원본 산술(`addcc/addx`, `ldd`+`subcc/subx`)로 보아 64 비트 정수입니다(따로 뒷받침됨). C 철자는 정하지 않습니다.
  - 이 한 줄로 `struct timer_elt`·`struct thread` 의 배치가 원본과 같아집니다. 함수 50 개가 새로 같아지고, OBJECT_MATCH 가 15 늘며, 나빠짐은 0 입니다.
  - 07 반영은 별도 계획입니다. `thread_call_private.h` 는 Darwin 원문이므로 고지를 유지하고, PROVENANCE 를 수정 출처로 바꾸며, MODIFICATIONS 와 x86·m68k 회귀 관문을 함께 둡니다.
  - `SIMPLE_CLOCK 1`(§813)과 함께 07 에 넣는 방안이 다음 후보입니다.

## 815. M3-SPARC-7 — `SIMPLE_CLOCK 1`(§813)과 64 비트 `deadline`(§814)을 07 SPARC 덮어쓰기에 넣고 재현(코딩 전 계획, 2026-11-13; x86·m68k 트리 변경 없음)
§813·§814 의 시험 결과를 07 로 옮깁니다(D068; m68k §433·§434 꼴). 판정으로 새로 더하는 것은 SPARC 구성 표의 `simple_clock` 상태(confirmed) 하나입니다.

### 815.1 사실(읽기 전용; 검토 재검증)
- **생성기.** `gen_config_headers.py`(85 행)는 `--arch m68k` 를 `ARCH` 표 한 항목(26 행)으로 처리합니다. 그 표의 머리만 `07_kernel/v183.34/m68k/generated/` 에 쓰고 `meta_features.h` 는 만들지 않습니다.
  - 쓰기 때 출력 디렉터리를 만들지 않으므로, `v183.34/sparc/generated/` 는 따로 만들어야 합니다.
  - `--check` 는 기대 파일만 보고, 남는 파일은 잡지 않습니다.
  - 다른 도구(`m3_m68k_generated.py`·`m3_m68k_offsets.py`)는 생성기를 `--check` 로 부르기만 하고, 생성기 SHA 를 기록합니다. `m3_m68k_generated.py` 는 m68k 생성 디렉터리의 파일 목록을 따로 셉니다.
- **값의 꼴.** m68k 생성 `simple_clock.h` 는 `#define SIMPLE_CLOCK 1\n`, x86 판은 `…0\n`, §813 시험 파일은 `…1\n` 입니다.
  - m68k 표의 `simple_clock` 은 조건 갈래가 바이트로 맞을 때 confirmed 입니다. 개수 값이 바이트로 갈리지 않는 행은 hypothesis 입니다.
- **`kern/thread_call_private.h`** 는 Darwin 0.1 원문입니다(PROVENANCE 37 행 "verbatim", Apple/APSL·NeXT 고지). §814 는 54 행만 바꿨습니다.
- **수정된 Darwin 파일의 m68k 덮어쓰기 선례**: `v183.34/m68k/src/vm/vm_fault.c`·`vm_pageout.c`(PROVENANCE 1076–1077 행).
  - 꼴: source_id `darwin01`, 원 보관본 SHA·경로, 라이선스, "restoration edit … (plan N; MODIFICATIONS; diff `06_reconstruction/evidence/…diff`) … derived from 07 … SHA", 근거.
- **`stage_sparc.py`**(§811)는 기준 시험 스테이지(`m3p810-stage-1`), 기준 run(`m3p810-cc`), 접두, 명령 수(148), 기록 꼴(`plan=811`), G1 관문 run ID(`m3p811-g1x`, 이미 있어 `l2_rebuild prepare` 가 거부함)를 박아 두었습니다.
  - 덮어쓰기에 새 파일이 들어가면 811 모드의 토큰 사전 검사가 실패합니다.
  - 덮어쓰기 `.h` 가 07 본 파일에서 파생됐는지는 검사하지 않습니다(m68k 도 `.c` 만 검사).

### 815.2 넣을 것
1. **새 표** `06_reconstruction/config_options-sparc.tsv`(x86 표와 같은 6 열)에 `simple_clock SIMPLE_CLOCK simple_clock.h 1 confirmed` 1 행을 둡니다.
   - 근거: plans 813–814 에서 `_thread_info`·`_recompute_priorities`·`_sched_init` 이 원본과 같음, 원본 기호·명령 꼴, x86 값 0.
   - "켜짐" 이 확인된 것이며, 매크로 철자나 1 과 다른 참값을 가르지는 못한다고 적습니다.
2. **`gen_config_headers.py`**: `ARCH` 에 `sparc` 한 항목, 문서 문자열 두 줄. 쓰기 모드에서 출력 디렉터리를 만듭니다(`os.makedirs(..., exist_ok=True)`; x86·m68k 출력 디렉터리는 이미 있으므로 동작 같음).
3. **`--arch sparc`** 로 `07_kernel/v183.34/sparc/generated/simple_clock.h` 를 생성합니다.
4. **`07_kernel/v183.34/sparc/src/kern/thread_call_private.h`** = 07 판 전체(고지 그대로) + 54 행을 `    unsigned long long\tdeadline;\t/* plan 815 (SPARC): 64-bit, 8-byte aligned (plan 814) */` 로 바꿉니다.
   - 차이 파일 `06_reconstruction/evidence/sparc-thread_call_private.diff` 를 둡니다.
   - PROVENANCE 는 1076 행 꼴(`darwin01`, restoration edit, 본 파일 SHA·결과 SHA)이고, 본 파일의 verbatim 행은 그대로 둡니다.
5. **기록:**
   - `v183.34/README.md` 에 SPARC 생성 구성·수정 머리 문단을, `07_kernel/generated/README` 에 plan 815 줄을 덧붙입니다.
   - `PROVENANCE.tsv`·`MODIFICATIONS.md` 에 2 행씩, `06_reconstruction/evidence/sparc-overlay.md` 에 2 행을 덧붙입니다.
6. **`stage_sparc.py`**: `stage`·`gates` 에 선택 인자 `--plan N` 을 둡니다(없으면 811; m68k `stage_m68k.py` 꼴). `cmd`·`diag`·`compare` 는 811 전용으로 그대로 둡니다.
   - 덮어쓰기 파일마다 도입 계획을 등록합니다(`OVLFROM`). 811 은 811 파일만 고르므로 §811 의 검사가 그대로 성립합니다(기록된 도구 SHA 는 옛 판이며, 동작 호환은 따로 확인).
   - 815 의 사전 검사:
     - 기준을 `m3p814-stage` 로 합니다. 경로 집합이 같고, 내용이 다른 파일은 `thread_call_private.h` 하나여야 합니다.
     - 그 파일은 표시 줄을 되돌리면 07 본 파일과 바이트가 같고, §814 시험 파일과 토큰이 같아야 합니다.
     - `simple_clock.h` 는 시험 파일과 바이트가 같아야 합니다.
   - `gates` 의 G1 run ID 는 계획마다 둡니다(815 → `m3p815-g1x`).
7. **새 도구** `10_tools/reconstruction/m3_sparc_adopt.py`(cmd·compare): 명령은 `m3p814-cc` 의 `run.cmd` 와 줄마다 같고, 접두만 `V815__` 입니다.

### 815.3 관문(미리 정함)
- **생성기:**
  - 수정 전후 x86 `render()` 결과(파일 이름·내용 해시)가 같아야 합니다.
  - x86 `--check`·`--arch m68k --check` 가 종료 0 이어야 하고, m68k 생성 디렉터리의 파일 목록·해시가 그대로여야 합니다.
  - 쓰기 뒤 `--arch sparc --check` 가 종료 0 이고, SPARC 생성 디렉터리에는 `simple_clock.h` 하나만 있어야 합니다.
  - 모르는 `--arch`(예: `hppa`)는 거부해야 합니다.
- **스테이지:** `stage_sparc.py --plan 815 stage 08_build/runs/tools/m3p815-stage` 의 사전 검사를 통과해야 합니다. `--plan 811` 동작 호환은 새 디렉터리에 811 스테이지를 다시 만들어 `m3p811-stage` 매니페스트와 같은지로 확인합니다.
- **재현:** run `m3p815-cc`(221 + `-M`)입니다.
  - 객체 집합이 같아야 합니다. 객체마다 `m3p814-cc` 객체와 `canon`·`obj_sig`(STABS 제외)가 같고, L1 객체 판정이 §814 기록의 그 객체(이후 판정)와 같아야 합니다.
  - `-M` 의존이 새 매니페스트 안에 있어야 합니다. `-imacros` 감사(442 명령, 생성 머리 50 에 중첩 없음, 바뀐 것은 SPARC 생성 `simple_clock.h` 의 출처뿐)도 합니다. 덮어쓰기 출처를 적습니다.
  - 파일째 같음은 관찰로 적습니다(같은 줄의 주석만 바뀌므로 같을 것으로 보되 단정하지 않음).
- **x86·m68k·07 G1:** `stage_sparc.py --plan 815 gates` 로 `s6ln-g*` 7 묶음 매니페스트, `m4p786-base-stage` 재생성, 지금 07 G1 = `m3p809-g1x` 를 확인합니다.
- **`git status`:**
  - 07 의 변경은 `v183.34/sparc/` 아래 새 파일과 덧붙이기(README 둘·PROVENANCE·MODIFICATIONS)뿐이어야 합니다.
  - 도구 변경은 `gen_config_headers.py`·`stage_sparc.py`, 06 의 새 표·차이 파일·근거 표입니다.
  - `check-ignore` 로 새 경로가 공개 대상인지 확인합니다.

### 815.4 해석
- 재현이 기준대로면, SPARC 빌드의 `SIMPLE_CLOCK` 값과 `_thread_call` 배치는 07 이 근거가 됩니다.
- 한계는 §813·§814 그대로입니다: 배치는 확인됨, 64 비트 정수 해석은 따로 뒷받침됨, C 철자는 미정, 머리 전체·링크·실행은 말하지 않음.
- 남은 SPARC 구성 값은 여전히 x86 표를 따릅니다(측정 전).

### 815.5 하지 않는 것
- 다른 구성 값
- `driverServerServer.c` 의 SPARC 판(§812)
- M5 소스 차이
- 커밋

### 815.6 codex 검토와 재검증(작업 `kbkltrgt8`, 2026-11-13)
내 오류(먼저):
- ① "없으면 811" 이라는 기본값만으로 811 동작이 지켜진다고 봤습니다. 새 덮어쓰기 파일이 811 의 토큰 검사를 깨므로, 파일마다 도입 계획을 둬야 합니다.
- ② `stage_sparc.py` 의 박힌 값(기준 run·명령 수·기록 꼴·G1 run ID)을 놓쳤습니다.
- ③ 생성기가 출력 디렉터리를 만들지 않는 점을 놓쳤습니다.
- ④ 재현 기준이 OBJECT_MATCH 합계뿐이었습니다(객체마다 판정이 바뀌어도 합계는 같을 수 있음).
- ⑤ "새 판정 없음" 이라고 썼지만, 표의 confirmed 가 새로 정하는 것입니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 815.1 의 생성기·값·원문·§814 수가 맞음 | 생성기 전문 열람, `simple_clock.h` 셋 열람, PROVENANCE 37 행, §814 기록 python | ✅ |
| 811 기본값으로는 811 의 토큰 검사가 깨짐 | `stage_sparc.py:105-150` 의 사전 검사 열람(덮어쓰기 전체를 §810 시험 머리와 비교) | ✅ 내 오류 ① |
| 박힌 기준 run·명령 수·기록 꼴·G1 run ID, `prepare` 는 기존 출력을 거부 | `stage_sparc.py:38-39·151·229·331` grep, `l2_rebuild.py:149-155` 열람 | ✅ 내 오류 ②; `cmd`·`compare` 는 새 도구로 |
| confirmed 는 표의 관례상 맞되 철자·값은 못 가름 | m68k 표 `simple_clock`·`od` 행 열람 | ✅ 내 오류 ⑤ |
| 생성기는 디렉터리를 만들지 않고 `--check` 는 남는 파일을 안 봄, 다른 도구는 CLI 만 씀 | 생성기 열람, `m3_m68k_generated.py:122-128`·`m3_m68k_offsets.py:114` grep | ✅ 내 오류 ③ |
| 수정 Darwin 덮어쓰기 선례 1076–1077 행 | 두 행 열람 | ✅ 그 꼴 |
| 덮어쓰기 `.h` 의 파생 검사가 없음 → 되돌림 검사 | `stage_sparc.py` 의 `.c` 거부만, `stage_m68k.py` 의 `check_derived` 는 `.c` 만(686 행 근처) | ✅ 815.2-6 |
| i386·m68k 에서 두 꼴의 배치가 같으므로 본 파일 수정도 실행 바이트는 같을 것; 덮어쓰기는 D068 범위 때문에 맞음 | 배치 계산은 §813 검증 스크립트에서 python 으로 했음; ABI 탐침 기록은 다시 열지 않음 | ⏭️ 문서에 "본 파일 수정 시 x86·m68k 바이트" 주장은 넣지 않음 |
| 객체마다 판정 같음, `-imacros` 감사, 의존 포함 | 설계 | ✅ 내 오류 ④ |
| 같은 줄 주석이면 STABS 차이를 예측할 근거가 없음 | 설계 | ✅ 관찰로 적음 |

### 815.7 결과(2026-11-13; 실기는 컴파일만; 07 은 `v183.34/sparc/` 새 파일 2 와 기록 덧붙이기, 커밋 안 함; 기록 `09_validation/reconstruction/m3-sparc-adopt-20261113.json`)
- **07·06 에 넣은 것:**
  - `06_reconstruction/config_options-sparc.tsv`(1 행 `simple_clock` 1 confirmed — "켜짐" 확인이며, 철자·값 1 은 가르지 못함을 적음).
  - `gen_config_headers.py`(85 → 91 행: `ARCH['sparc']`, 문서 문자열, 쓰기 때 디렉터리 생성)와, 그것으로 만든 `07_kernel/v183.34/sparc/generated/simple_clock.h`(`#define SIMPLE_CLOCK 1`, §813 시험 파일과 바이트 같음).
  - `07_kernel/v183.34/sparc/src/kern/thread_call_private.h`(07 본 파일 = Darwin 원문 + 54 행만 `unsigned long long deadline`, 표시 `plan 815 (SPARC)`; 고지 그대로)와 차이 파일 `06_reconstruction/evidence/sparc-thread_call_private.diff`.
  - 기록: `PROVENANCE.tsv` 1280 → 1282(1076 행 꼴, 본 파일 SHA·결과 SHA; 본 파일 행은 verbatim 그대로), `MODIFICATIONS.md` 810 → 812, `v183.34/README.md` 42 → 46, `07_kernel/generated/README` 62 → 64, `sparc-overlay.md` 21 → 28.
- **생성기 관문:**
  - 수정 전후 x86 `render()` 51 파일 해시가 같고, m68k 생성 디렉터리 24 파일 해시도 같습니다(`08_build/artifacts/m3p815/gen-pre.json`).
  - x86·m68k·sparc `--check` 가 종료 0 이고, `--arch hppa` 는 거부합니다. SPARC 생성 디렉터리에는 `simple_clock.h` 하나뿐입니다.
- **`stage_sparc.py`**(352 → 397 행): `stage`·`gates` 에 `--plan`, 덮어쓰기 도입 계획표 `OVLFROM`, 815 사전 검사(되돌림 = 07 본 파일, 토큰 = §814 시험 파일, `simple_clock.h` 바이트 같음), 계획별 G1 run ID 를 넣었습니다.
  - 811 모드로 새 디렉터리에 다시 만든 스테이지의 매니페스트가 `m3p811-stage` 와 같습니다(동작 호환; §811 기록의 도구 SHA 는 옛 판).
- **스테이지 `m3p815-stage`**(891 파일): `m3p814-stage` 와 다른 파일은 `thread_call_private.h`(같은 줄의 주석) 하나이고, 사전 검사 3/3 을 통과했습니다.
- **새 도구:** `10_tools/reconstruction/m3_sparc_adopt.py`(cmd·compare)와 시험 `test_m3_sparc_adopt.py`(2 개 통과).
- **run `m3p815-cc`**(442 명령, `m3p814-cc` 와 줄마다 같고 접두만 `V815__`): 모두 종료 0, 게시했습니다(1106 파일).
- **재현:**
  - 221/221 이 `m3p814-cc` 객체와 `canon`·`obj_sig`·L1 객체 판정이 같고, **파일째도 221 모두 같습니다**. OBJECT_MATCH 155 입니다.
  - `-imacros` 감사는 442/442 이고, 생성 머리 50 에 중첩 0, 덮어쓰기 출처의 생성 머리는 `simple_clock.h` 뿐입니다.
  - 덮어쓰기 파일을 읽는 객체는 149 이고, 그 가운데 `thread_call_private.h` 를 읽는 것이 104 입니다.
- **관문**(`stage_sparc.py --plan 815 gates`): x86 `s6ln-g*` 7 묶음 매니페스트가 같고 `v183.34` 경로 0, m68k `m4p786-base-stage` 재생성이 같고(1047 파일, `sparc` 경로 0), 지금 07 의 G1(`m3p815-g1x`)이 `m3p809-g1x` 와 같습니다.
- **재현과 검증.**
  - 대조를 두 번 돌린 기록이 바이트까지 같습니다(`fab9c1df…`; 도구 SHA `a09a35ab…`).
  - 독립 검증 `scratch/p815/verify815.py` 30 항목이 모두 통과했습니다. 확인한 것은 다음과 같습니다.
    - 생성기 관문, 덮어쓰기 = 본 파일 + 한 줄(본 파일 = Darwin 원문, 고지 유지), 차이 파일 재현.
    - PROVENANCE·MODIFICATIONS 행과 SHA, HEAD 내용 보존, 스테이지.
    - 811 호환, 객체 221 파일째 같음, 관문, `git status`·`check-ignore`.
- **판단.**
  - SPARC 빌드의 `SIMPLE_CLOCK`(1)과 `_thread_call` 배치(64 비트 `deadline`)는 이제 07 의 SPARC 덮어쓰기가 근거입니다. 07 에서 §814 결과(OBJECT_MATCH 155)가 그대로 재현됩니다.
  - x86·m68k 빌드는 바뀌지 않습니다.
  - 한계는 §813·§814 그대로입니다: 철자 미정, 머리 전체·링크·실행은 말하지 않음, 남은 SPARC 구성 값은 x86 표.

## 816. M3-SPARC-8 — SPARC 가 물려받은 x86 구성 값 53 행의 목록화(코딩 전 계획, 2026-11-13; 07 변경 없음, 읽기 전용 표)
M3 를 닫기 전에, x86 표의 옵션마다 SPARC 원본의 근거와 지금 컴파일 객체와의 관계를 표로 둡니다(m68k §438 꼴). 컴파일하지 않고 07·06 표도 바꾸지 않습니다. 이 절은 SPARC 구성 검토의 마감이 아니라 목록입니다.

### 816.1 사실(탐색 `scratch/p816/explore816.py`, python, 읽기 전용; 검토 재검증)
- **표.** x86 표 53 행(confirmed 8, hypothesis 42, undetermined 3), SPARC 표 `simple_clock` 1 행입니다.
- **판정 분포**(탐색 규칙): 근거 기호 유무 같음 32, 기호 근거 없음 14, 생성 안 됨 3, 덮어쓰지 않았는데 근거가 갈림 3, 덮어씀 1.
- **갈리는 셋**(근거 기호의 SPARC 부재는 단서일 뿐, 값의 모순은 아님):
  - `pc_support`: `_PCcallMonitor`·`_PCcreate`·`_PCexception`·`_PCresume` 없음, 값 시험 자리 0.
  - `uxpr`: `_uxprGlobal`·`_xprLocked`·`_xpr_lock` 없음, 시험은 `kern/xpr.h:125` 하나이고 `#if XPR_DEBUG`(0) 안.
  - `xpr_debug`: `_IOAddDDMEntry` 없음, `_IOMalloc` 있음, 시험은 `kern/xpr.h:121`·`driverkit/ddm.c:92·105`(ddm.c 는 컴파일 대상 아님).
- **근거 칸의 꼴.** 근거 칸에는 접두 꼴(`_clntkudp*`·`_svckudp*`·`_authdes*`·`_dli*`·`_gdb*`·`_kgdb*`·`_nfsmeas*`)과 산문의 부재 주장이 섞여 있습니다. 정확한 이름과 접두 꼴은 따로 다뤄야 합니다.
- **값 시험 자리**(m3p815-stage, 주석 제거, `machdep/{i386,ppc,hppa,m68k}`·`*/i386/` 제외, SPARC 덮어쓰기 포함):
  - `defined(X)` 시험과 숫자 쓰임(`X > 0` 등)이 섞여 있습니다.
  - 소스가 다시 정의하는 경우도 있습니다: `bsd/netinet/if_ether.c:98-102` 는 vax 가 아니면 `NEN 0` 으로 정의하므로, 생성값 `NEN` 이 그 객체에 효과가 없습니다.
- **머리 사용자.** `-M` 기준으로 `kern/lock.h` 사용 객체 162, `kern/sched.h` 106, `kern/xpr.h` 12 입니다. `lock.h:66` 은 `MACH_SLOCKS` 를 `NCPUS`·`MACH_LDEBUG`·`DRIVERKIT` 에서 만듭니다.
- **지금 판정**(§815 기록, 221 객체 = OBJECT_MATCH 155 / NOT_MATCH 66):
  - 값 시험을 자기 소스에 가진 객체가 모두 OBJECT_MATCH 인 옵션: `MACH_FIXPRI`(6/6)·`NCPUS`(9/9)·`MACH_HOST`(10/10)·`KERNOBJC`(1/1, `kern_server`).
  - 일부만인 옵션: `MACH_IPC_COMPAT` 12/14 등.
  - 모두 NOT_MATCH 인 옵션: `QUOTA`(ufs 5)·`GDB`(`if_venip`)·`NEN`(`if_ether`, 재정의)·`NPTY`(`tty_pty`).
- **원본 바이트 참고**(목록 열람): `_clock_interrupt` 가 `_timer_normalize` 를 부르고(0xf0069804, `STAT_TIME` 쪽), `_thread_init` 이 `_initKernelStacks` 를 부릅니다(0xf00740cc, `KERNEL_STACK` 쪽). 지금 값과 어긋나지 않는 단서입니다.

### 816.2 방법(새 도구 `10_tools/reconstruction/m3_sparc_config_review.py`; D182 S1 에 따라 m68k 도구를 고치지 않고 SPARC 판으로 둠)
1. **근거 기호.** 옵션마다 근거 칸을 다음으로 나눕니다: 정확한 `_이름`, 접두 꼴(`_이름*` → 기호표의 접두 일치 수), 그 밖 산문(기록만). x86·SPARC 기호표 각각에서 유무(접두 꼴은 일치 수)를 적습니다.
2. **매크로 쓰임.** 이어진 줄(`\`)을 합친 뒤 지시문을 나눠 셉니다: `#if`/`#elif` 안의 숫자 쓰임, `defined()`/`#ifdef`/`#ifndef`, `#define`/`#undef`(소스의 재정의), 그 밖.
3. **객체 연결.**
   - 직접: 값 시험을 자기 소스에 가진 컴파일 객체.
   - 머리: 시험이 머리에 있으면, `-M` 의존에 그 머리가 있는 객체.
   - `MACH_SLOCKS` 처럼 다른 매크로를 거치는 경우는 `lock.h` 의 파생 관계 하나만 적습니다(그 밖의 파생은 한계로 적음).
   - 객체마다 §815 판정을 붙입니다.
4. **판정**(분류일 뿐, 값의 판별이 아님):
   - "덮어씀"; "생성 안 됨"; "덮어쓰지 않았는데 근거가 갈림".
   - "근거 기호 유무 같음" / "기호 근거 없음" 은 다시 셋으로 나눕니다: "직접 시험 객체가 있고 모두 OBJECT_MATCH" / "일부 또는 모두 NOT_MATCH" / "직접 시험 객체 없음(머리 사용자만 또는 없음)".
   - 재정의되는 자리(예: `NEN`)는 따로 표시합니다.
5. **산출.** 기록 `09_validation/reconstruction/m3-sparc-config-review-20261113.json`.
   - 한계를 기록에 적습니다: 문자열 검사이고 전처리 닫힘이 아님, 다른 매크로를 거친 시험은 `lock.h` 만, OBJECT_MATCH 는 지금 구성에서 그 산출물이 맞다는 것이지 다른 값이 코드를 바꾸는지·그 시험이 켜져 있는지를 보이지 않음, L1 은 0 채움 절을 배치로만 확인함.

### 816.3 해석(미리 정함)
- 각 행은 "감사한 산출물과 어긋나지 않음, 값 판별은 미해결" 또는 다음 측정 후보로 적습니다.
- 다음 측정 후보:
  - 근거가 갈리는 셋.
  - 직접 시험 객체가 모두 NOT_MATCH 인 옵션.
  - 숫자 쓰임(개수·배열 크기)이 있는 옵션.
  - 지금 일치가 값을 가르지 못하는 옵션.
- 값 변경은 이번에 하지 않습니다.

### 816.4 하지 않는 것
- 컴파일, 07·06 표 변경, 커밋

### 816.5 codex 검토와 재검증(작업 `kset031ck`, 2026-11-13)
내 오류(먼저):
- ① 일치하는 시험 객체가 있으면 "바꿀 근거 없음" 이라고 하려 했습니다. 일치는 지금 구성의 산출물만 보증하며, 값 판별은 아닙니다.
- ② "근거 같음" 은 과합니다. 기호 유무가 같을 뿐입니다.
- ③ 근거 칸의 접두 꼴(`_clntkudp*` 등)을 정확한 이름처럼 다뤘습니다.
- ④ 객체 연결을 자기 소스로만 해서 머리 사용자(`lock.h` 162 등)를 놓쳤습니다.
- ⑤ `defined()` 시험과 숫자 쓰임, 소스의 재정의를 가르지 않았습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 수·분포·인용한 객체 목록이 맞음, L1 155/66 재현 | 탐색 출력(32·14·3·3·1, 객체 목록), §815 기록 python | ✅ |
| 갈리는 셋의 기호·자리가 맞음, `simple_clock` 도 원래 기호가 갈림 | 탐색 출력, `kern/xpr.h:121·125`·`ddm.c:92·105` grep, SPARC 기호 python | ✅ "덮어쓰지 않았는데" 로 적음 |
| 근거 칸의 접두 꼴이 정확한 이름으로 잘못 셈 | 근거 칸 grep(`_…*` 8 꼴) | ✅ 내 오류 ③ |
| 기호 부재는 단서이지 모순이 아님 | 설계 | ✅ 816.1 |
| `defined()` 와 숫자 쓰임을 갈라야 함, `if_ether.c:98-102` 의 `NEN 0` 재정의 | 98–102 행 열람 | ✅ 내 오류 ⑤ |
| 머리 사용자 `lock.h` 162·`sched.h` 106·`xpr.h` 12, `lock.h:66` 의 `MACH_SLOCKS` | `m3p815-cc` `-M` python(162·106·12), `lock.h:66` 은 §810 에서 열람 | ✅ 내 오류 ④ |
| OBJECT_MATCH 는 값 판별이 아니고, L1 은 0 채움을 배치로만 확인 | `l1_sparc.py:240-247` 열람(§813 때) | ✅ 내 오류 ① |
| `_timer_normalize`(0xf0069804)·`_initKernelStacks`(0xf00740cc) 호출 | 목록 python | ✅ 816.1 참고 |
| `_host_stack_usage` 반올림, NCPUS 비교, MAXUSERS 8 | 다시 열지 않음 | ⏭️ 문서에 넣지 않음 |

### 816.6 결과(2026-11-13; 로컬 python, 실기 없음; 07·06 표 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m3-sparc-config-review-20261113.json`)
- **도구.** `10_tools/reconstruction/m3_sparc_config_review.py` 와 합성 시험 `test_m3_sparc_config_review.py`(4 개 통과)를 썼습니다.
- **구현 중 내 오류:**
  - ① 시험 하나의 기대값이 틀렸습니다(주석을 지운 자리에 공백이 생긴다고 봄).
  - ② "숫자 쓰임" 을 처음에 `#if X` 같은 참/거짓 시험까지 넣어 42 로 넓게 셌습니다. 그다음에는 `#endif X` 이름표까지 셌습니다. 비교 연산(`value_compare`)·C 코드 쓰임만으로 좁혔고, 다음 후보는 하나로 합치지 않고 갈래별 목록으로 두었습니다.
  - 결과는 고친 뒤의 것입니다.
- **분류**(53 행; 값의 판별이 아님):

  | 분류 | 수 |
  |---|---:|
  | 근거 기호 유무 같음 — 직접 시험 객체가 모두 OBJECT_MATCH | 8 |
  | 근거 기호 유무 같음 — 일부 또는 모두 NOT_MATCH | 17 |
  | 근거 기호 유무 같음 — 직접 시험 객체 없음 | 7 |
  | 기호 근거 없음 — 모두 OBJECT_MATCH | 4 |
  | 기호 근거 없음 — 일부 또는 모두 NOT_MATCH | 4 |
  | 기호 근거 없음 — 직접 시험 객체 없음 | 6 |
  | 덮어쓰지 않았는데 근거가 갈림(`pc_support`·`uxpr`·`xpr_debug`) | 3 |
  | 생성 안 됨(undetermined) | 3 |
  | 덮어씀(`simple_clock`) | 1 |

- **다음 측정 후보**(갈래별):
  - 근거가 갈림: `pc_support`·`uxpr`·`xpr_debug` 셋 모두, 지금 컴파일 객체에는 직접 시험이 없습니다.
  - 직접 시험 객체가 모두 NOT_MATCH: `en`·`gdb`·`pty`·`quota`.
  - 소스의 재정의: `en`(`if_ether.c`), `hy`(`in_proto.c`), `mach_assert`(`kern/assert.h`), `pty`(`tty_pty.c`).
  - 숫자 쓰임: `cpus`·`driverkit`·`en`·`ether`·`hy`·`imp`·`kernel_stack`·`mach_ldebug`·`mach_xp`·`maxusers`·`pty`·`xpr_debug` 의 12.
    - `driverkit`·`mach_ldebug` 는 `lock.h:66` 의 `MACH_SLOCKS` 파생이고, `lock.h` 를 읽는 객체가 162 입니다.
- **재현과 검증.**
  - 두 번 돌린 기록이 바이트까지 같습니다(`201f5bc5…`; 도구 SHA `4e790dff…`).
  - 독립 검증 `scratch/p816/verify816.py` 13 항목이 모두 통과했습니다. 이 스크립트는 프로젝트 도구를 가져오지 않습니다. 확인한 것은 다음과 같습니다.
    - 53 행 이름, 범주 합계 32/14/1/3/3, 갈리는 셋의 기호.
    - 직접 시험 객체를 따로 grep 으로 다시 셈(`MACH_FIXPRI` 6/6·`NCPUS` 9/9·`MACH_HOST` 10/10·`KERNOBJC` 1/1·`MACH_IPC_COMPAT` 14/12).
    - 모두 NOT_MATCH 넷, `NEN` 재정의, `lock.h` 사용자 162.
- **판단.**
  - 각 행은 "감사한 산출물과 어긋나지 않음, 값 판별은 미해결" 입니다.
  - 근거가 갈리는 셋은 지금 컴파일 객체에 직접 시험이 없습니다(SPARC 에서 그 파일이 컴파일 대상이 아님).
  - 지금 컴파일하는 객체에 영향을 주면서 원본 근거와 어긋나는 값은 이 목록에서 나오지 않았습니다. 그러나 이것은 값의 확인이 아닙니다.
  - 다음 M3 항목은 m68k §443 꼴의 구조체 오프셋 탐침과 M3 끝 조건 판정입니다.

## 817. M3-SPARC-9 — M3 끝 조건 점검: SPARC 구조체 오프셋 탐침과 근거 집계(코딩 전 계획, 2026-11-13; 07 변경 없음)
MULTIARCH 표준 M3 의 끝 조건(137–139 행)은 둘입니다: "M0-3 probe 와 원본의 구조체 오프셋 근거가 맞음", "생성 코드가 GCC 2.7 규칙을 만족". m68k §443 꼴로 SPARC 를 점검하되, 판정은 측정한 범위로 한정합니다.

### 817.1 사실(읽기 전용; 검토 재검증)
- **M0-3 ABI 탐침**: `09_validation/reconstruction/m0-abi-sparc-20261112.json`(§792).
- **지금 수치**: 이름 대응 공통부 C 227 가운데 컴파일 221·OBJECT_MATCH 155·NOT_MATCH 66(§815, 07 에서 재현).
- **원본 근거**(목록 열람, 계산 python):

  | 항목 | 기대값 | 원본 근거 |
  |---|---:|---|
  | `pcb` 사용자 레지스터(`pcb_p810_user_regs`) | 0x234 | `_init_task` 0xf0009688(pcb 읽기)·0xf0009694(`add 0x234`)·0xf000969c(저장) |
  | `thread.pcb` | 0x28 | `_init_task` 0xf0009688 |
  | `task.map` / `vm_map.pmap` / `vm_map.size` / `pmap.stats.resident_count` | 0xc / 0x24 / 0x28 / 0x20 | `_task_info` 0xf0073bf8 / 0xf0073c08 / 0xf0073c00 / 0xf0073c0c |
  | `task.priority` / `kernel_privilege` / `kernel_vm_space` | 0x48 / 0x4c / 0x50 | `_task_create` 0xf0073050 / 0xf0072fd8–fdc / 0xf0072ecc(·`_task_init` 0xf0072e4c–e50) |
  | `sizeof(struct task)` | 0x8c | `_task_init` 0xf0072e08 → `_zinit` 0xf0072e20 |
  | `thread.timer` / `depress_timer` / `active` / `ast` | 0x118 / 0x150 / 0x188 / 0x18c | §814 표 |
  | `thread.processor_set` / `bound_processor` / `allocInProgress` | 0x190 / 0x194 / 0x198 | 0xf0075bc4 / 0xf0071214 / 0xf00740d0 |
  | `sizeof(struct thread)` | 0x1a0 | `_thread_init` 0xf0073ff4 → `_zinit` 0xf0074008; `_thread_create` `_memcpy` 0xf0074144 |
  | `_thread_call.deadline` / `sizeof(struct _thread_call)` / `timer_elt.set` / `sizeof(struct timer_elt)` | 0x18 / 0x28 / 0x34 / 0x38 | `std` 0xf00770a0, `_set_timeout` 0xf0069a38; 같은 꼴의 `callout_entry` 는 `_kalloc(0x28)` 0xf0076e48 |
  | `sizeof(struct pmap)` | 0x28 | `_pmap_init` 0xf009c70c(zone 원소), `_pmap_create` `_bzero(…,0x28)` 0xf009c814 |
  | SDK `struct regs` 의 `r_pc`·`r_npc`·`r_g1`·`r_o0`·`r_o6` | 4·8·0x10·0x2c·0x44 | `_sigreturn` 의 pcb(+0x234 기준) 쓰기 0xf00aa82c·834·85c·864·824 |

  - `_thread_call` 이라는 C 이름은 바이너리에 없습니다. 배치를 해석해 연결한 것입니다.
  - `regs` 해석은 `_init_task` 가 `pcb+0x234` 를 `u_ar0`(`bsd/sys/user.h:365` `uthread->uu_ar0`)에 넣는 것과 이어 본 것입니다. `_sigreturn` 의 형 있는 접근을 직접 본 것은 아닙니다.
- **정렬에 민감한 항목.** `deadline` 정렬이 4 냐 8 이냐에 따라 `_thread_call`·`timer_elt` 와, 그 뒤 `thread` 필드·크기가 갈립니다. pcb·pmap 의 자리 필드와 모두 int 인 `regs` 는 머리 선택·스칼라 배치를 볼 뿐, 정렬 정책을 가르지 않습니다.
- **생성 코드.**
  - 구성 머리: `gen_config_headers.py` x86·sparc `--check` 종료 0(§815).
  - MIG: `-arch sparc` 재생성으로 28/29 가 07 과 같습니다(§812).
  - 이 머리·MIG 출력은 실기 cc-744.13 SPARC 로 컴파일된 부분집합(run `m3p815-cc`)입니다. `driverServerServer.c` 는 SPARC 판이 필요하고(§812), `driverTypesPrivate.h` 부재로 컴파일되지 않았습니다.
- **진단.** SPARC 는 명령 수준 덩어리 진단(D-struct)을 하지 않았습니다. 남은 NOT_MATCH 66 은 원인을 가르지 않았으므로, 머리·형·구성의 원인도 배제되지 않습니다.
- **명령 고르기.** `m3p815-cc/run.cmd` 의 `kern/ast.c` 는 `-c … -o` 줄과 `-M` 줄 둘에 나옵니다. 탐침 명령은 `-c`·`-o` 가 있는 줄을 고릅니다.

### 817.2 방법(새 도구 `10_tools/reconstruction/m3_sparc_offsets.py`)
1. **스테이지와 탐침.** 시험 스테이지 `m3p817-stage` = `m3p815-stage` + `src/probe/sparc_offsets.c` 하나(매니페스트)입니다.
   - 탐침은 m68k 꼴 `KR_OFF` 식으로, 표시 낱말 사이에 `unsigned long kr_m3_offsets[]` 를 `__data` 에 둡니다.
   - 가져오는 머리: `kern/task.h`·`kern/thread.h`·`kern/time_out.h`·`kern/thread_call_private.h`·`vm/vm_map.h`·`machdep/sparc/thread.h`·`machdep/sparc/pmap.h`·`architecture/sparc/reg.h`. 순서는 실행 때 컴파일로 확인합니다.
2. **명령.** `m3p815-cc` 의 `kern/ast.c` 의 `-c`/`-o` 줄과 같은 플래그(`-imacros meta_features.h` 포함)로 하고, 소스는 `src/src/probe/sparc_offsets.c`(run 기준), 출력은 `stage/P817__sparc_offsets.o` 입니다. 실기 run `m3p817-pr1`(1 명령)입니다.
3. **읽기.** 다음을 단정합니다.
   - SPARC `MH_OBJECT`, big-endian, 기호 `_kr_m3_offsets` 가 `__DATA,__data` 에 있고, 표의 경계와 표시 낱말이 맞고, 원소 폭이 4 B 이고, 표에 겹치는 재배치가 없음.
   - 원래 바이트, 객체·입력·도구 해시, 게시 여부를 남깁니다.
   - 기록만 하는 항목(`sizeof(struct regs)`·`sizeof(struct pcb)`)은 분모에서 뺍니다.
   - 하나라도 다르거나 읽기가 깨지면 통과 판정을 내리지 않습니다.
4. **근거 집계**(기록 `09_validation/reconstruction/m3-sparc-closure-20261113.json`):
   - ABI 탐침 기록, 생성물 관문, 현재 수치.
   - 넘기는 항목:
     - 원인을 가르지 않은 NOT_MATCH 66 과 컴파일 실패 6.
     - `driverServerServer.c` 의 SPARC 판과 `driverTypesPrivate.h`, 요청·응답 배치 확인.
     - pcb·pmap 의 자리 필드.
     - §816 의 구성 후보.

### 817.3 해석(미리 정함)
- **(1)** 탐침이 원본 근거와 모두 같으면 "열거한 배치 근거의 범위에서 충족" 으로 적습니다. D-struct 진단이 없고 NOT_MATCH 66 의 원인이 갈리지 않았다는 한계를 함께 적습니다.
- **(2)** "점검한 머리와 컴파일에 성공한 생성 부분집합이 GCC 2.7 규칙을 만족" 으로 적습니다. `driverServerServer.c` 와 물려받은 x86 구성 가설은 넘기는 항목입니다.
- **M3 를 닫는다는 판정:** 위 두 범위 한정과 넘기는 항목 목록을 붙여서만 적습니다.
- GCC27 문서 완료 판정 3–5(전체 컴파일·링크·부팅)는 M4–M8 입니다.

### 817.4 하지 않는 것
- 07 변경, 구성 값 변경, 명령 수준 진단, 커밋

### 817.5 codex 검토와 재검증(작업 `km5iq96ij`, 2026-11-13)
내 오류(먼저):
- ① "M5 소스 차이" 라고 묶은 NOT_MATCH 66 은 원인을 가르지 않은 것입니다. 머리·형·구성 원인도 남아 있습니다.
- ② `driverServerServer.c` 까지 "컴파일되었다" 고 쓸 뻔했습니다(제외됨).
- ③ `regs` 의 근거를 `_sigreturn` 이 `u_ar0` 로 쓴다고 적었습니다. `_sigreturn` 은 pcb 로 쓰고, `u_ar0` 연결은 `_init_task` 에서 옵니다.
- ④ 탐침 항목이 정렬을 가르는 것과 아닌 것을 구별하지 않았습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 기대값의 목록 근거(주소들) | 목록 0xf0009684–9c, 0xf0073bf8–0xf0073c0c, 0xf0072e04–e24, 0xf0073ff0–0xf0074008, 0xf0074138–44 열람 | ✅ |
| `_thread_call` 크기 근거 `_calloutEntryAllocate` 0xf0076e48 | 열람(`_kalloc` 지연 슬롯 `mov 0x28`) | ✅ 같은 꼴의 `callout_entry` 근거로 적음 |
| `_sigreturn` 은 pcb 로 씀, `u_ar0` 연결은 `user.h:353` | `_sigreturn` 0xf00aa7a4(pcb)·쓰기 다섯 열람; `user.h` grep: 대응은 **365 행**(353 행 아님) | ⚖️ 내 오류 ③; 줄 번호는 codex 오기 |
| 명령 고르기 함정(`kern/ast.c` 가 `-c` 와 `-M` 두 줄) | `run.cmd` 의 해당 두 줄(§813 이후 같은 꼴) | ✅ 817.2-2 |
| 필드 이름 `pcb_p810_user_regs`·`stats.resident_count`, `KERNEL_PRIVATE`·`time_out.h` | 07 덮어쓰기 머리(§811), `thread.h` 236·237·247 행 열람 | ✅ |
| 정렬에 민감한 항목과 아닌 항목 | §814 배치 계산 | ✅ 내 오류 ④ |
| 더할 항목: `vm_map.size` 0x28, `task` +0x48/+0x4c/+0x50, `thread` +0x190/+0x194/+0x198, `sizeof(pmap)` 0x28 | 목록 0xf0073c00, 0xf0073050, 0xf0072fd8–fdc, 0xf0072ecc, 0xf0075bc4, 0xf0071214, 0xf00740d0, 0xf009c70c, 0xf009c814 열람; `pmap_statistics` 는 int 둘 | ✅ 표에 더함 |
| 읽기 단정 강화 | 설계 | ✅ 817.2-3 |
| (1)·(2) 판정 범위를 한정하고 넘기는 항목을 구체화 | 설계 | ✅ 내 오류 ①② |

### 817.6 진행 상태(2026-11-13 21:08 KST; 중단 — 실기 응답 없음)
- **된 것.**
  - 도구 `10_tools/reconstruction/m3_sparc_offsets.py` 와 시험 `test_m3_sparc_offsets.py`(2 개 통과)를 썼습니다.
  - 시험 스테이지 `08_build/runs/tools/m3p817-stage`(892 파일 = `m3p815-stage` + `src/probe/sparc_offsets.c`)와 명령 `08_build/runs/tools/m3p817-pr1.cmd` 를 만들었습니다. 명령은 `kern/ast.c` 의 `-c`/`-o` 줄과 같은 플래그입니다.
  - `kr_run prepare m3p817-pr1` 을 했고, `launch` 는 "launched" 를 받았습니다.
- **멈춘 곳.**
  - 실기가 run 을 시작했습니다(20:35 `08_build/runs/LOCK`, 소유 `m3p817-pr1 6341`). 그러나 `input.actual` 이 0 B 인 채로 진행이 없었고, `wait` 은 "still holds LOCK" 로 끝났습니다.
  - 21:07 에 gcdsd 무응답, 실기 주소로의 `ping` 이 100 % 손실이었습니다. 실기가 멈췄거나 망이 끊긴 것으로 보입니다.
- **이어갈 때.**
  - 실기 확인·재시작은 사용자 몫입니다. 재시작 뒤 `tools/nx-mount.sh` 와 `tools/nx-daemon.sh start` 가 필요합니다.
  - LOCK(`08_build/runs/LOCK`·`LOCK.owner`)은 실기를 확인한 뒤에만 손으로 지웁니다.
  - `m3p817-pr1` 디렉터리는 그대로 두고, 새 run ID(`m3p817-pr2`)로 같은 명령을 다시 준비해 돌립니다. 그 뒤 `compare` → 독립 검증 → 결과 기록을 합니다.

### 817.7 결과(2026-11-13; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m3-sparc-closure-20261113.json`)
- **경과.** 첫 run `m3p817-pr1` 은 실기가 응답을 멈춰 끝나지 않았습니다(§817.6; 게시 안 함, 디렉터리는 그대로 둠).
  - 사용자 재부팅 뒤 실기 디스크 여유가 155 MB 였습니다. 사용자 결정으로 `/me` 의 커널 작업 밖 7 항목(386 MB)을 호스트 `NeXT_DRIVER/realmachine-backup-20261113/` 에 tar 로 옮겼습니다. 파일마다 SHA-256 을 대조한 뒤 실기에서 지웠습니다(여유 541 MB).
  - 실기 로그에는 디스크 가득 참·NFS 오류 기록이 없어 멈춘 원인은 정하지 못했습니다.
  - 실기에 run 이 없음을 telnet `ps` 로 확인한 뒤 남은 LOCK 을 지웠습니다.
- **run `m3p817-pr2`**(같은 스테이지·명령, 1 명령): 종료 0, 오류 없음, 게시했습니다.
- **탐침**: 원본 근거가 있는 **28/28 이 기대값과 같습니다**(표 817.1 의 모든 항목). 기록만 하는 값은 `sizeof(struct regs)` 0x4c, `sizeof(struct pcb)` 0x280(자리 배치)입니다.
  - 읽기 단정(SPARC `MH_OBJECT`, big-endian, `_kr_m3_offsets` 가 `__data` 에, 표시 낱말, `__data` 재배치 0)을 통과했습니다.
- **재현과 검증.**
  - 대조를 두 번 돌린 기록이 바이트까지 같습니다(`f81de730…`; 도구 SHA `f3e4aa5e…`).
  - 독립 검증 `scratch/p817/verify817.py` 7 항목이 모두 통과했습니다. 자체 Mach-O 해석으로 표를 읽고, 기대값 28 을 원본 목록의 해당 주소 명령에서 python 으로 다시 뽑아 모두 같았습니다.

**M3 끝 조건 판정(SPARC)**
- **(1) 구조체 오프셋:** M0-3 ABI 탐침(§792)과 이번 탐침이 열거한 원본 배치 근거 28/28 과 맞습니다.
  - 정렬에 민감한 `_thread_call`·`timer_elt` 와 그 뒤 `thread` 필드·크기가 포함됩니다.
  - → **열거한 배치 근거의 범위에서 충족**입니다.
  - 한계: 명령 수준 D-struct 진단을 하지 않았고, NOT_MATCH 66 의 원인이 갈리지 않았습니다(머리·형·구성 원인도 배제되지 않음).
- **(2) 생성 코드:** 구성 머리는 표와 명령으로 만듭니다(x86·sparc `--check` 0). MIG 는 `-arch sparc` 재생성으로 28/29 가 07 과 같고, 이 머리·출력의 컴파일 성공 부분집합이 cc-744.13 SPARC 로 컴파일되었습니다(run `m3p815-cc`).
  - → **점검한 머리와 컴파일에 성공한 생성 부분집합의 범위에서 충족**입니다.
  - 남은 것: `driverServerServer.c` 의 SPARC 판, 물려받은 x86 구성 가설.
- 따라서 **SPARC M3 를 위 두 범위 한정과 아래 넘기는 항목을 붙여 닫습니다.** 넘기는 항목은 다음과 같습니다.
  - 원인을 가르지 않은 NOT_MATCH 66 과 컴파일 실패 6(`kern_xxx`·`mach_process`·`memcpy`·`driverServerServer`·`kalloc`·`ns_timer`): M5 진단에서 먼저 원인을 가릅니다.
  - `driverServerServer.c` 의 SPARC MIG 판, `driverkit/sparc/driverTypesPrivate.h`, 요청·응답 배치 확인: M6.
  - pcb·pmap 의 자리 필드(잰 변위만 알려짐): M4.
  - §816 의 구성 후보(근거 갈림 3, 모두 NOT_MATCH 4, 재정의 4, 숫자 쓰임 12): 그 객체를 다룰 때 정합니다.
  - GCC27 문서 완료 판정 3–5(전체 컴파일·링크·부팅): M4–M8.
