# 커널 소스 복원 작업계획 — 보관 §842–865

`02_plan/RECONSTRUCTION_PLAN.md` 의 §842–865(SPARC M5 둘째 묶음: `kern_exit`·`ipc_kmsg` 첫 탐침과 옵션 진단, `miniMon`·`spec_vnodeops`·`xdr_mem`·`nfs_vnodeops`·`vfs_bio`·`ufs_vnodeops`·`ufs_dir`·`ufs_inode`·`ufs_alloc`·`ufs_vfsops`)를 절 번호·내용 그대로 옮긴 보관본입니다(2026-11-16, D026 방식, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 본문은 `---` 아래부터입니다.

---

## 842. M5-SPARC-25 — `kern_exit` `waitpgrp` 의 레지스터 배정 차이를 세 아키텍처 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만)

### 842.1 사실(python·열람; `scratch/p842/`)
- **남은 32 객체 분류**(`p842_triage.out`, `p842_metric.out`): 함수 단위로 차이가 보이는 10 객체 가운데, DIFF 함수 전체의 바이트 차이·참조 차이 합으로 `kern_exit` 가 가장 작습니다(10 B·0; 다음 `ipc_kmsg` 19 B·0, `miniMon` 146 B·21). 분류표는 `V815__` 객체로 뽑았고, `kern_exit.c` 는 §822(V3)에서 바뀌어 지금 객체로 다시 셌습니다(`V815__` SHA `935265fd…`).
- **지금 SPARC 객체** `m3p822-cc`·`m3p832-cc` 의 `V8xx__L2_154__kern_exit.o`(둘 다 SHA `4e955ed8…`):
  - 객체 L1 은 `NOT_MATCH`, 사유 `__TEXT,__text: fail` 하나입니다. DIFF 함수는 `_waitpgrp` 하나이고 바이트 10 개, 참조 차이 0 입니다(`_kexit_v832.out`).
  - `_init_process` 는 V3 로 이미 맞습니다(V815 에서는 바이트 6 개가 달랐음).
- **`_waitpgrp`**(원본 0xf000d2dc, 824 B; 객체도 824 B): 다른 낱말 9 개는 모두 레지스터 이름만 다릅니다(`_waitpgrp_v832.out`).
  - `f` 의 임시값: 원본 `%o4`, 객체 `%o0`. 해당 낱말은 +0x30(STABS 621 행)·+0x58·+0x60(624 행)·+0x6c(624 행의 저장이 지연 슬롯에 있어 STABS 는 625 행), +0x24c·+0x250(680 행)입니다.
  - `p->task`: 원본 `%o0`, 객체 `%o1`. 해당 낱말은 +0x5c·+0x64(625 행)와 +0x190(664 행 `p->task->user_stop_count`, 같은 값을 다시 씀)입니다.
  - 명령 순서·분기·스택 칸은 같습니다.
- **스택 칸**(원본·객체 같음): `status` `[%fp-0xc]`(주소를 넘김), `uap` `[%fp-0x10]`, `f` `[%fp-0x14]`.
  - `setjmp` 를 부르는 함수라 `register` 가 아닌 지역은 메모리에 있습니다. `register` 인 `p` 는 `%l0` 입니다.
  - 해석(가설, 확인 안 됨): 주소를 넘긴 `status` 는 `&` 를 만날 때 메모리로 옮겨지고(공개 GCC 2.7.2 `c-typeck.c` 의 `put_var_into_stack`), `uap`·`f` 는 `setjmp_protect` 가 나중에 옮긴다고 봅니다. 이번 컴파일러는 NeXT `cc-744.13` 이고 읽은 소스는 Debian 2.7.2.3 후보라, 이 설명은 결과를 읽는 데만 쓰고 판정에는 쓰지 않습니다.
- **소스**: SPARC 는 183.34 공통 덮어쓰기 `07_kernel/v183.34/common/src/bsd/kern/kern_exit.c` 를 컴파일합니다(스테이지 매니페스트 출처).
  - `waitpgrp` 는 607–700 행 부근이고, 계획 213 에서 x86 바이트로 쓴 글입니다(D024, 참조 글 없음).
  - x86 의 계획 213.1 은 이미 변형을 시험했습니다: `v2` 포인터 선언 순서 4 가지(그때는 `uap` 가 `register`) 효과 없음, `v3` `uap` 비-`register`, `v6` `u.u_r.r_val1 = status = 0`.
  - 616 행 `int f, status;`, 618 행 `f = 0;`, 624 행 `f++;`, 680 행 `if (f == 0) {`.
  - m68k 덮어쓰기의 `waitpgrp` 는 공통과 같고 9 줄 아래에 있습니다(625·627·633·689 행). x86 기준 `s6ln-g1a/src` 의 파일은 07 본 파일(SHA `1474527d…`)입니다.
- **대조 객체**: SPARC 는 `V832__L2_154__kern_exit.o`, m68k 는 `M5_kern_exit.o`(`M822_kern_exit.o` 와 canon·obj_sig 같음), x86 은 `s6ln-g1a/out/L2_154__kern_exit.o` 입니다.

### 842.2 방법(`m5_sparc_probe3.py` 를 `--plan 842` 로 넓힘; §835·§836 기록은 도구 SHA 말고 그대로 재현되어야 함)
1. **도구**: `CONF[842]` 에 계획별 기준 스테이지와 SPARC 대조 객체를 둡니다. 835·836 은 지금 값(`BASE`·`REFRUN`) 그대로 둡니다.
   - 기준: SPARC `m3p841-stage`, m68k `m4p837-stage`, x86 `s6ln-g1a/src`.
   - SPARC 대조: 전체 경로 `08_build/runs/m3p832-cc/out/V832__L2_154__kern_exit.o`. 지금 `cmd_compare` 는 `REFRUN[arch]` 에 명령 줄 `-o` 의 파일 이름(`V815__…`)을 붙이므로, 디렉터리만 바꾸면 안 됩니다. m68k·x86 은 기본값(`M5_kern_exit.o`, `s6ln-g1a/out/L2_154__kern_exit.o`)입니다.
   - 835·836 에 이 값들이 새지 않음을 시험합니다(842 로 바꾼 뒤 835 로 돌아오기 포함).
2. **변형**(실행 전 고정; 줄 번호는 공통·x86 기준). 모든 편집은 `block` 으로 쓰고 m68k 에는 `old68 = old` 를 주어 줄 번호 대신 유일한 글로 찾습니다(m68k 는 9 줄 아래). 편집은 plan 822 표지 줄(공통 733·735–737, m68k 742·744–746)에 닿지 않습니다. `apply_edits` 는 고치지 않습니다.
   - `z00` 대조.
   - `z01` `++f;`(624 행). 공개 GCC 소스상 결과를 쓰지 않는 `f++` 와 같은 전개라 같은 객체가 나올 것으로 봅니다(대조 구실).
   - `z02` `f += 1;`(624 행).
   - `z03` `int f = 0, status;`(616 행), 618 행 `f = 0;` 은 빈 줄로(뒤 줄 번호 유지).
   - `z04` `int status, f;`(616 행).
   - `z05` 616 행 `int f, status;` 를 `register struct proc *p, *q;`(614 행) 앞으로(`uap` 는 계속 `f` 앞). 614–616 행 세 줄을 블록으로 바꿉니다.
   - `z06` 615 행 `register struct proc *curproc;` 를 614 행 앞으로. 이 줄은 파일에 두 번 있어 한 줄 바꿈이 아니라 614–615 행 블록으로 바꿉니다.
3. **run** `m5p842-{sparc,m68k,x86}-zNN` 21 개(대조 3 + 변형 18). 대조 셋을 먼저 돌려 대조 검사를 통과한 뒤 나머지를 돌립니다. run 마다 `prepare`·`launch`·`wait`·`collect` 를 차례로 하고(LOCK 은 `wait` 가 확인), 백엔드 지문을 앞뒤로 뜹니다. 한 run 에 한 변형만 넣습니다(§821 의 입력 해시 줄 길이 문제를 피함; 생성된 `run.sh` 의 줄 길이를 재어 기록).
4. **판정**(미리 정함, §835·§836 과 같은 규칙):
   - 대조 셋이 각 대조 객체와 canon·obj_sig 가 같아야 합니다(x86 은 L1 OBJECT_MATCH 도). 그렇지 않으면 판정하지 않습니다.
   - 변형마다 SPARC 객체 L1 이 사유 없는 OBJECT_MATCH 인지, x86 객체가 대조와 같은지(아니면 L1 충돌 여부), m68k 객체가 대조와 같은지를 봅니다. 결론은 `m5_sparc_probe2.conclude` 를 씁니다.
   - stderr 는 대조 stderr 와 비교해 기록합니다(판정 조건이 아님).
5. **기록** `09_validation/reconstruction/m5-sparc-probe3-842-20261114.json`. 비교 도구를 두 번 돌려 같아야 합니다. 합성 시험(새 CONF, 계획별 기준·대조, 842 → 835 되돌림)과 독립 검증 `scratch/p842/verify842.py` 를 둡니다. 고친 도구로 §835(기본·`--plan 835`)·§836 `compare` 를 다시 돌려 기록이 `m5_sparc_probe3.py` SHA 말고 같아야 합니다.
6. 07 반영은 결과를 보고 사용자 결정으로 합니다.

### 842.3 하지 않는 것
- 07 변경, 링크, 다른 남은 객체, 커밋

### 842.4 codex 검토와 재검증(작업 `kxrf46xnz`, 2026-11-14)
내 오류(먼저):
- ① "`kern_exit` 가 가장 작음" 의 기준을 적지 않았습니다. DIFF 함수 전체의 바이트·참조 차이 합을 python 으로 세어(`p842_metric.out`) 기준을 적었습니다.
- ② +0x6c 를 624 행으로 적었으나 STABS 는 625 행입니다(624 행의 저장이 지연 슬롯에 있음).
- ③ 스택 칸 순서 설명을 사실처럼 적었습니다. 확인 안 된 가설로 낮췄습니다.
- ④ `z06` 의 줄은 파일에 두 번 있어 한 줄 바꿈으로는 적용되지 않습니다. m68k 에서는 `old68` 가 없으면 줄 번호 검사로 실패합니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 대조 경로는 `REFRUN` + `-o` 이름이라 SPARC 는 전체 경로가 필요 | `m5_sparc_probe3.py:149` 열람 | ✅ 초안이 이미 전체 경로; 이유를 적음 |
| V815 `935265fd…` 는 낡음, V822 = V832 `4e955ed8…` | 내 `sha256sum`, 앞의 L1 출력 | ✅ |
| m68k 대조 `M822` = `M5` (canon·obj_sig), obj_sig 는 STABS 를 뺌 | 내 python(앞 출력 True True), `m5_sparc_probe.py:264` 열람 | ✅ |
| "가장 작음" 반례 `nfs_vnodeops` 3 B | 내 python: 그 3 B 는 4 함수로 자른 출력의 `_rwvp` 하나; 객체 전체 1,486 B·참조 80 | ⚖️ 기준 없음은 내 오류 ①, 반례는 기각 |
| 9 낱말 레지스터만, 주소·크기·칸 맞음; +0x6c 는 STABS 625 | `_waitpgrp_v832.out` 열람 | ✅ 내 오류 ② |
| 소스 위치(공통·x86 607–700, m68k 616–709), x86 SHA, 계획 213 이력 | 앞의 `grep -n`·`sha256sum`, 계획 213.1 열람 | ✅ |
| 칸 순서 설명은 확인 안 됨; 읽은 GCC 소스는 Debian 후보 | `scratch/p725/gccsrc/c-typeck.c:3341`(`put_var_into_stack`), `plan725_11.md:4` 열람 | ✅ 내 오류 ③ |
| `z01` 은 같은 전개(무변화 예상) | `expr.c:6251` `PREINCREMENT_EXPR` 열람 | ⚖️ 예상으로만 적고 그대로 시험 |
| `z05` 는 f-앞-uap 가설을 시험하지 않음 | 초안 변형 글 | ✅ 그 가설용 변형은 넣지 않음(칸이 바뀔 것이 뻔해 후보가 아님) |
| m68k 는 `old68 = old`, `curproc` 줄은 두 번 있음 | `apply_edits` 열람(`m5_sparc_probe.py:118` 부근), 내 `grep -c` 2 | ✅ 내 오류 ④ |
| run 21, 대조 먼저, 입력 해시 줄 길이 | 설계; 길이 수치는 옮기지 않고 생성 뒤 내가 잼 | ⚖️ |
| §835·§836 재현, 842 → 835 되돌림 시험 | `test_m5_sparc_probe3.py:31` 열람 | ✅ |

### 842.5 결과(2026-11-14; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-probe3-842-20261114.json`)
내 오류(먼저):
- ① 계획 842.2 의 `z06` 블록을 614–615 행 두 줄로 적었습니다. 이 두 줄은 `wait1`(467–468 행)에도 있어 블록이 유일하지 않습니다. 합성 시험이 잡았고, 614–616 행 세 줄 블록으로 넓혔습니다(바꾸는 줄은 같음).
- ② 독립 검증의 자체 Mach-O 판독을 빅엔디언만 처리하게 써서 x86 객체에서 멈췄습니다. 마법 수로 바이트 순서를 정하고 리틀엔디언 재배치 비트 배치를 더했습니다.
- **도구**:
  - `m5_sparc_probe3.py --plan 842`: `CONF` 의 계획별 `base`·`ref` 와 `base_of`·`ref_of` 를 더했습니다. 835·836 은 기본값 그대로입니다.
  - 시험 `test_m5_sparc_probe3` 3/3 이 통과했습니다. 세 기준 파일에 변형을 실제로 적용하고, 바뀐 줄만 바뀜, plan 822 표지 줄 안 닿음, 842 → 835 되돌림을 시험합니다.
  - 고친 도구로 §835(기본·`--plan 835`)·§836 `compare` 를 다시 돌리면 기록은 `m5_sparc_probe3.py` SHA 말고 같습니다.
- **run** 21 개(`m5p842-{sparc,m68k,x86}-z00…z06`):
  - 대조 셋을 먼저 돌려 확인했습니다. 셋 모두 대조 객체와 canon·obj_sig 가 같고, x86 은 L1 OBJECT_MATCH 입니다.
  - 모두 종료 0 입니다. `run.sh` 의 가장 긴 줄은 SPARC 26,048·m68k 30,320·x86 24,263 자입니다(`awk` 로 잼).
  - 백엔드 지문은 앞뒤 두 번이 모두 같고 §841 과도 같습니다. LOCK 은 run 마다 `wait` 가 확인했습니다.
- **판정**: 여섯 변형 모두 **지지 안 됨**입니다.
  - 18 개 변형 객체가 각 아키텍처의 대조와 canon·obj_sig 가 같습니다. 바뀐 함수가 없고, stderr 도 같습니다.
  - SPARC 는 대조와 같이 `_waitpgrp` DIFF(바이트 10, 참조 0)입니다.
  - 곧 `++f`·`f += 1`·선언 때 초기화·`f`/`status` 순서·`f`·`status` 를 포인터 앞으로·`curproc` 를 앞으로는 컴파일러 출력에 아무 차이를 내지 않습니다.
- **뜻**: SPARC `waitpgrp` 의 `f`·`p->task` 레지스터 차이는 이 여섯 가지 선언·증가 꼴로는 설명되지 않습니다. 원인은 다른 소스 꼴(식의 짜임, 조건 차례, 다른 문장)이거나 소스 밖일 수 있습니다(미해결). 집계는 그대로입니다(OBJECT_MATCH 166, 남은 32).
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다(`dc3857fb…`; 도구 `fc6bd964…`).
  - 독립 검증 `scratch/p842/verify842.py`(자체 판독, 빅·리틀엔디언) 46 항목이 모두 통과했습니다.
    - 21 개 스테이지 파일이 계획한 줄만 다르고, 대조 셋이 대조 객체와 절·바이트·재배치·기호까지 같습니다.
    - 변형 18 개가 각 대조와 같습니다.
    - SPARC 대조의 `_waitpgrp`(원본 0xf000d2dc)가 원본과 다른 낱말이 앞서 적은 9 개 그대로입니다.
    - 지문이 같고, 07 은 git 상 불변입니다.

## 843. M5-SPARC-26 — `ipc_kmsg` `ipc_kmsg_copyin` 의 명령 차례 차이를 세 아키텍처 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만)

### 843.1 사실(python·열람; `scratch/p843/`)
- **지금 SPARC 객체**: `ipc_kmsg.c` 는 SPARC·m68k·x86 모두 07 본 파일 하나입니다(`07_kernel/src/ipc/ipc_kmsg.c`, SHA `a6fa1bf8…`; 덮어쓰기 없음; PROVENANCE 630 행 `mach4`).
  - §815 이후 스테이지에서 이 파일은 바뀌지 않았습니다. `V815__`·`V832__L2_192__ipc_kmsg.o` 는 SHA 가 같습니다(`4e145215…`).
  - 객체 L1 은 `NOT_MATCH`, 사유 `__TEXT,__text: fail` 하나입니다. DIFF 함수는 `_ipc_kmsg_copyin` 하나이고 바이트 19 개, 참조 차이 0 입니다(§842 의 합 기준 다음으로 작음).
- **`_ipc_kmsg_copyin`**(원본 0xf0055e50, 948 B; 객체도 948 B; `_ipc_kmsg_diffs.out`, `_copyin_side.out`):
  - 재배치가 없는 낱말 가운데 다른 것은 +0x7c–+0x90 의 6 낱말뿐입니다. 같은 6 명령의 차례만 다릅니다. 그 밖에 다른 낱말은 재배치 칸뿐입니다(외부 `call`·`sethi`/`ld`, 링크 전 값).
  - 원본: `ld [%i0+0x1c],%g2` · `st %g2,[%fp-0x1c]`(1449 행 `dest = …msgh_remote_port`) → `ld [%i0+0x18],%o0` · `add 0x2c,%i0,%l1` · `add 0x14,%o0,%o0` · `add %i0,%o0,%i2`(1463–1464 행 `saddr`·`eaddr`).
  - 객체: `ld [%i0+0x18]` · `add 0x2c` · `ld [%i0+0x1c],%g2` · `add 0x14` · `add %i0,%o0,%i2` · `st %g2,[%fp-0x1c]`. 곧 `dest` 의 읽기·저장이 `saddr`·`eaddr` 계산 사이와 뒤로 섞였습니다.
  - `dest` 는 `[%fp-0x1c]` 에 저장되고 1627 행(+0x34c)에서 다시 읽힙니다. `complex = FALSE` 는 +0x38 `clr %l2`(지연 슬롯) 로 보이며 두 쪽이 같습니다.
- **소스**(1432–1464 행): 선언 `ipc_object_t dest;`(1432) · `vm_offset_t saddr, eaddr;`(1433) · `boolean_t complex;`(1434). 문장 `dest = …;`(1449) · `complex = FALSE;`(1450) · `#if !MACH_OLD_VM_COPY` 1451–1454(세 아키텍처 모두 `MACH_OLD_VM_COPY 1` 이라 빠짐) · `saddr = …;`(1463) · `eaddr = …;`(1464).
  - 이 차례는 Mach4 `kernel/ipc/ipc_kmsg.c:1385–1404`(`ipc_kmsg_copyin_body`)와 같습니다.
  - 1432 행·1449 행 말고 1433·1434·1450·1463·1464 행 글은 파일에 여러 번 있고, 1463–1464 두 줄 쌍도 다섯 곳에 있습니다. 1449–1464 열여섯 줄 블록은 하나뿐입니다. 그래서 선언 편집은 1432–1434 블록, 문장 편집은 1449–1464 블록으로 씁니다.
  - 세 스테이지 모두 `NORMA_IPC 0` 이라 1456–1461 행도 빠집니다.
- **해석(가설)**: 같은 소스로 m68k·x86 은 원본과 같으므로, 이 차이는 SPARC 의 명령 배치(스케줄)가 소스 꼴에 따라 달라진 것으로 봅니다. 확인 안 됨.
- **대조 객체**: SPARC `08_build/runs/m3p832-cc/out/V832__L2_192__ipc_kmsg.o`, m68k `m7p787-cc1/out/M5_ipc_kmsg.o`, x86 `s6ln-g1a/out/L2_192__ipc_kmsg.o`. 컴파일 줄은 SPARC `08_build/runs/tools/m3p815-cc.cmd:431`(`-O2`), m68k `08_build/artifacts/m7p787/m7p787-cc1.cmd:120`(`-O2`), x86 `08_build/runs/s6ln-g1a/run.cmd:385`(`-O3`) 입니다.

### 843.2 방법(`m5_sparc_probe3.py --plan 843`; §842 의 `CONF` `base`·`ref` 를 씀; 07 변경 없음)
1. **도구**: `CONF[843]` = 원본 `src/ipc/ipc_kmsg.c`, run `m5p843`, 출력 접두 `p843`, 대조 `w00`, 기준 스테이지 §842 와 같음(SPARC `m3p841-stage`, m68k `m4p837-stage`, x86 `s6ln-g1a/src`), SPARC 대조는 위 전체 경로.
2. **변형**(실행 전 고정; 세 아키텍처가 같은 파일이라 줄 번호가 같음; 모두 블록 편집):
   - `w00` 대조.
   - `w01` 1449–1450 행 차례 바꿈(`complex = FALSE;` 먼저).
   - `w02` 1432–1433 행 차례 바꿈(`vm_offset_t saddr, eaddr;` 먼저).
   - `w03` 1449 행을 1464 행 뒤로 옮김(`complex`·`saddr`·`eaddr` 뒤에 `dest`).
   - `w04` 1432–1434 행을 `complex`·`dest`·`saddr, eaddr` 차례로.
   - `w05` 1432 행을 `register ipc_object_t dest;` 로.
   - `w06` 1463–1464 행을 1449 행 앞으로 옮김(`saddr`·`eaddr`·`dest`·`complex`).
   - `w07` `dest`·`complex` 는 그대로 두고 1464 행 `eaddr` 를 1463 행 `saddr` 앞으로.
   - 줄 수는 모든 변형에서 그대로입니다(옮김·바꿈만). 문장을 옮기는 변형(`w01`·`w03`·`w06`·`w07`)은 1449–1464 블록 전체를 바꿈으로 씁니다.
   - `w03`·`w06` 은 지금 구성(`MACH_OLD_VM_COPY 1`, `NORMA_IPC 0`)에서만 뜻이 같습니다(빠진 분기에서 `dest` 를 먼저 씀). 다른 구성에서의 동등은 주장하지 않습니다.
   - 예상(판정 아님): 공개 GCC 2.7.2.3 은 `-O2` 에서 배정 전 스케줄 → 배정·reload → 후속 스케줄을 합니다. 그래서 `w01`·`w05` 는 객체가 그대로일 가능성이 크고, 다른 변형도 스케줄이 같은 차례로 되돌릴 수 있습니다. `-fno-schedule-insns` 같은 옵션 진단은 이번에 하지 않습니다.
3. **run** `m5p843-{sparc,m68k,x86}-wNN` 24 개(대조 3 + 변형 21). 차례는 `stage` → `cmd` → 대조 셋 run → **`--plan 843 controls`**(새 하위 명령: `compare` 의 대조 검사만 같은 함수로 돌려 결과를 찍음; `compare` 는 그 함수를 함께 쓰도록 나누되 기록이 바뀌지 않아야 함) 통과 → 변형 run 입니다. run 마다 `prepare`·`launch`·`wait`·`collect`(입력 재해시·출력 매니페스트 검사), 백엔드 지문 앞뒤, LOCK 확인, `run.sh` 가장 긴 줄을 잽니다.
4. **판정**(§842 와 같은 규칙): 대조 셋이 대조 객체와 canon·obj_sig 같음(x86 은 L1 OBJECT_MATCH 도)을 먼저 봅니다. 변형마다 SPARC L1, x86(`preserved` 또는 객체가 달라도 L1 사유 없는 OBJECT_MATCH 면 `kept`), m68k(canon·obj_sig 그대로만 `preserved`; m68k 원본과의 같음은 파일째 같은 커널 링크에 근거)를 보고 `conclude` 로 결론을 냅니다. `SPARC only` 는 공통 반영 근거가 아닙니다. 모든 변형이 지지되지 않으면 결론은 '이 변형들로 설명되지 않음' 까지입니다.
5. **기록** `09_validation/reconstruction/m5-sparc-probe3-843-20261114.json`. 비교 도구를 두 번 돌려 같아야 합니다. 합성 시험(세 기준 파일에 실제 적용, 바뀐 줄만, 843 → 842·836·835 되돌림의 기준·대조 경로)을 둡니다. §835(기본·`--plan 835`)·§836·§842 `compare` 를 다시 돌려 도구 SHA 말고 같아야 합니다.
   - 독립 검증 `scratch/p843/verify843.py`: 스테이지 파일 줄, 대조, 변형별로 객체가 대조와 같은지 아니면 무엇이 바뀌었는지를 봅니다. 바뀐 SPARC 객체가 있으면 원본 `_ipc_kmsg_copyin` 와 재배치를 풀어 낱말째 대조하고, stderr 차이도 기록합니다.
6. 지지되는 변형이 있으면 07 반영은 사용자 결정으로 합니다.

### 843.3 하지 않는 것
- 07 변경, 링크, 다른 남은 객체, 커밋

### 843.4 codex 검토와 재검증(작업 `kujloym1e`, 2026-11-14)
내 오류(먼저):
- ① 1463 행과 1463–1464 쌍이 여러 번 있다는 것을 빠뜨렸습니다(내 python: 1463 행 글 여섯 곳, 쌍 다섯 곳, 1449–1464 블록 한 곳).
- ② `NORMA_IPC 0` 과 x86 `-O3` 를 사실에 적지 않았습니다.
- ③ 대조만 먼저 판정하는 방법을 적지 않았습니다. 지금 `compare` 는 모든 변형 run 을 요구합니다(`m5_sparc_probe3.py` `cmd_compare` 의 `run_ok`).
- ④ `w03`·`w06` 이 지금 구성에서만 뜻이 같다는 제약을 적지 않았습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| SHA·출처·L1(19 B·참조 0) 맞음 | 앞의 `sha256sum`·L1 출력 | ✅ |
| 6 낱말 순열, 다른 불일치는 재배치 칸뿐; 행 번호는 객체 STABS 기준 | `_ipc_kmsg_diffs.out` 열람(R 표시 줄만 남음) | ✅ |
| `dest` 저장·+0x34c 재적재, `complex` `%l2` | `_copyin_side.out` 열람 | ✅ reload 설명은 가설로 둠 |
| `NORMA_IPC 0` 세 스테이지, x86 `-O3` | 세 `norma_ipc.h`, 컴파일 줄 `grep -o -- -O[0-9]` | ✅ 내 오류 ② |
| 1463·쌍도 중복, 블록은 하나 | 내 python 출력 | ✅ 내 오류 ① |
| `w03`·`w06` 은 지금 구성 한정 | 1451–1461 행의 `dest` 사용 열람 | ✅ 내 오류 ④ |
| `w01`·`w05` 무변화 가능성 큼, GCC 스케줄 차례 | 공개 소스 근거만; NeXT 백엔드 미확인 | ⚖️ 예상으로만 적음 |
| 변형 `w07` `eaddr` 먼저 | 설계; 1449–1464 블록 유일(내 python) | ✅ 더함 |
| x86 `kept`·m68k `preserved` 문구, `SPARC only` 는 공통 근거 아님 | `m5_sparc_probe2.py:61–76` 열람 | ✅ |
| 대조만 먼저 판정하는 방법 필요 | `m5_sparc_probe3.py` `cmd_compare`·`run_ok` 열람 | ✅ 내 오류 ③ → `controls` 하위 명령 |
| 독립 검증을 바뀐 후보에 맞게 넓힘, 되돌림 시험 | 설계 | ✅ |

### 843.5 결과(2026-11-14; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-probe3-843-20261114.json`)
내 오류(먼저): 이번 절의 실행·판정에서 새로 찾은 내 오류는 없습니다. 계획 단계의 오류 ①–④ 는 843.4 에 적었습니다.
- **도구**:
  - `m5_sparc_probe3.py --plan 843`: 변형 표 `VARIANTS843` 를 더했습니다. 선언은 1432–1434 블록, 문장은 1449–1464 블록이고, 옮김만 허용합니다(단정).
  - 새 하위 명령 `controls` 를 더하고, `compare` 의 대조 검사는 같은 함수 `controls()` 로 나눴습니다.
  - 시험 `test_m5_sparc_probe3` 4/4 가 통과했습니다. 세 기준 파일에 실제로 적용하고, 블록 밖이 그대로임과 843 → 842·836·835 되돌림을 시험합니다.
  - 고친 도구로 §835(기본·`--plan 835`)·§836·§842 `compare` 를 다시 돌리면 기록이 도구 SHA 말고 같습니다. `--plan 842 controls` 도 셋 다 참입니다.
- **run** 24 개: 대조 셋을 먼저 돌려 `--plan 843 controls` 로 확인했습니다(SPARC·x86 L1 이 대조 객체와 같음, x86 OBJECT_MATCH). 이어 변형 21 개를 돌렸습니다.
  - 모두 종료 0 입니다. `run.sh` 가장 긴 줄은 §842 와 같습니다. 백엔드 지문은 앞뒤 두 번이 모두 같고 §842 와도 같습니다.
- **판정**: 일곱 변형 모두 **지지 안 됨**입니다.
  - SPARC: 여섯 변형(`w01`–`w05`·`w07`)은 대조와 같은 객체(19 B 차이 그대로)입니다. `w06`(`saddr`·`eaddr` 먼저)만 바뀌었고 22 B 로 더 멀어졌습니다.
  - x86: `w05` 말고는 모두 객체가 바뀌어 L1 충돌입니다(`_ipc_kmsg_copyin` 7–42 B).
  - m68k: `w01`·`w02`·`w03`·`w06`·`w07` 은 바뀌었고, `w04`·`w05` 는 그대로입니다.
  - `w05`(`register dest`)는 세 아키텍처 모두 그대로입니다.
- **뜻**:
  - x86·m68k 원본은 07 의 선언·문장 차례(Mach4 와 같음)를 지지합니다. 그 차례를 바꾸면 x86 이 원본과 달라집니다.
  - SPARC 의 6 낱말 차례 차이는 이 일곱 가지 소스 차례로 설명되지 않습니다. SPARC 객체는 문장 차례에 거의 둔감했습니다(미해결). 집계는 그대로입니다(OBJECT_MATCH 166, 남은 32).
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다(`d7d18cc5…`; 도구 `25d1c36e…`).
  - 독립 검증 `scratch/p843/verify843.py`(자체 판독) 81 항목이 모두 통과했습니다.
    - 세 기준 파일이 07 본 파일과 같고, 24 개 스테이지 파일이 계획한 블록만 다릅니다. 대조 셋이 대조 객체와 절·바이트·재배치·기호까지 같습니다.
    - 변형마다 대조와의 같음·다름을 자체 판독으로 셌고, 기록과 맞습니다.
    - SPARC 대조의 `_ipc_kmsg_copyin` 이 원본과 다른 재배치 밖 낱말이 +0x7c–+0x90 의 6 개이고, `w06` 은 948 B 그대로 7 낱말이 다릅니다.
    - 지문이 같고, 07 은 git 상 불변입니다.

## 844. M5-SPARC-27 — D199: `kern_exit`·`ipc_kmsg` 의 SPARC 남은 차이를 옵션 진단 컴파일로 살핌(코딩 전 계획, 2026-11-14; 07·옵션 변경 없음, 실기는 컴파일만)

### 844.1 사실(python·열람)
- **D199**(사용자 확정): 두 객체만 SPARC 에서 옵션을 바꾼 진단 컴파일로 차이가 생기는 단계를 봅니다. 진단일 뿐 D183 옵션(`-g -O2 -fno-omit-frame-pointer -fwritable-strings`)은 바꾸지 않고, 결과를 채택 근거로 쓰지 않습니다.
- **남은 차이**(§842·§843):
  - `kern_exit` `_waitpgrp`(원본 0xf000d2dc, 824 B): 레지스터만 다른 9 낱말(`f` 임시 `%o4`↔`%o0`, `p->task` `%o0`↔`%o1`). 소스 변형 여섯 가지에 SPARC 객체의 canon·obj_sig 가 바뀌지 않았습니다(STABS 는 바뀔 수 있어 파일째 같음은 아님).
  - `ipc_kmsg` `_ipc_kmsg_copyin`(원본 0xf0055e50, 948 B): 같은 6 명령의 차례(+0x7c–+0x90). 소스 변형 일곱 가지 가운데 여섯에 SPARC 객체의 canon·obj_sig 가 바뀌지 않았습니다(예: `w01` 은 파일 SHA `97b56227…` 로 대조 `4e145215…` 와 다름).
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:387`(`kern_exit.c`)·`:431`(`ipc_kmsg.c`). 옵션 부분은 `-g -O2 -fno-omit-frame-pointer` 이고 앞에 `-fwritable-strings` 가 있습니다.
- **지금 스테이지** `m3p841-stage` 의 두 파일은 §842·§843 대조와 같습니다(`kern_exit.c` `b82c106b…`, `ipc_kmsg.c` `a6fa1bf8…`). 그 대조 객체는 `V832__` 객체와 파일째 같았습니다.
- **§793 의 옵션 측정**(`m0_sparc_opt.py` V0–V11)은 최적화 단계·`-g`·`-fno-omit-frame-pointer`·`-fno-builtin`·`-fwritable-strings` 만 바꿨습니다. 스케줄·caller-saves 옵션은 재지 않았습니다.
- **예상(판정 아님, 확인 안 됨)**: GCC 2.7 은 `-O2` 에서 두 스케줄 단계와 `-fcaller-saves` 를 켠다고 알고 있습니다. 다만 그 부분(`toplev.c`)은 로컬 사본(`scratch/p725/gccsrc/`)에 없어 열지 않았고, NeXT `cc-744.13` 에서 같은지도 모릅니다. 어떤 꼴이 대조와 같은 출력을 내면, 그것은 '이 두 입력의 관측한 출력에는 영향 없음' 일 뿐입니다(그 단계가 꺼져 있는지와 구별하지 못함).
- **플래그 전달**: 저장된 SPARC `specs`(`08_build/toolchains/real-cross-20261009/specs-sparc`)는 `cc1` 항목뿐이라 `-f` 옵션 전달을 보여 주지 않습니다. 그래서 모든 줄에 `-v` 를 더해 stderr 의 `cc1obj` 호출 줄에서 실제로 넘어간 옵션을 확인합니다.

### 844.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_optdiag.py`; 07·스테이지 변경 없음)
1. **진단 꼴**(실행 전 고정; 각 줄에서 옵션 부분만 바꿈):
   - `o0` 대조(그대로).
   - `o1` `-fno-schedule-insns` 더함.
   - `o2` `-fno-schedule-insns2` 더함.
   - `o3` 둘 다 더함.
   - `o4` `-fno-caller-saves` 더함.
   - `o5` `-g` 뺌(§793 V9 와 같은 옵션 조각; `-g` 가 코드 배치를 바꾸는지 봄).
   - `o6` `-fno-expensive-optimizations` 더함(공개 GCC `local-alloc.c:1004` 의 레지스터 복사 최적화 조건).
   - `o7` `-fno-cse-follow-jumps` 더함(공개 GCC `cse.c:8326` 의 CSE 경로).
   - 모든 꼴(대조 포함)에 `-v` 를 더합니다. `-v` 는 출력 객체를 바꾸지 않는다고 보지만, 대조 `o0` 가 `V832__` 와 canon·obj_sig·L1 이 같은지로 확인합니다.
   - 두 객체 × 여덟 꼴 = 명령 16 줄을 **run 하나** `m5p844-sparc-1` 로 돌립니다(기준 스테이지 `m3p841-stage` 그대로). 출력은 `-o stage/D844_oN__<원래 이름>`, `EXPECT D844_oN__<원래 이름>`(`stage` 기준)입니다.
2. **run**: 백엔드 지문 앞뒤, LOCK 확인, `run.sh` 가장 긴 줄 잼, `prepare`·`launch`·`wait`·`collect`.
3. **기록할 것**(판정 아님, 미리 정한 항목):
   - 꼴마다 명령 줄, 로그 번호, 종료 값, stderr 의 `cc1obj` 호출 줄(옵션이 넘어갔는지), 객체 SHA.
   - 꼴마다 객체 L1 판정·사유·DIFF 함수(바이트·참조 차이). 크기가 바뀌어 객체 배치가 안 되면 `func_report`(함수별 배치)를 씁니다.
   - 대상 함수(`_waitpgrp`·`_ipc_kmsg_copyin`)의 크기, 원본과 재배치 밖에서 다른 낱말의 위치·명령.
   - `o0` 과 견준 canon·obj_sig 같음, 바뀐 함수 이름.
   - `o0` 이 `V832__` 객체와 canon·obj_sig·L1 이 같지 않으면 나머지를 읽지 않습니다. `collect` 가 끝난 뒤에만 읽습니다.
   - 대상 함수가 원본과 같아지는 꼴이 있으면, 같은 명령을 둘째 run `m5p844-sparc-2` 로 다시 돌려 같은 객체가 나오는지 봅니다(비교 도구를 두 번 돌리는 것은 기록의 재현일 뿐 컴파일러 결정성이 아님).
4. **뜻 읽기의 한계**: 목적은 옵션 민감도를 재어 관련 단계 후보를 좁히는 것입니다. 어떤 꼴에서 대상 함수가 원본과 같아지거나 출력이 바뀌어도, 그 개입에 민감하다는 진단 근거일 뿐입니다(`-fno-caller-saves` 는 caller-save 쓰임만 시험하고 레지스터 배정 일반을 시험하지 않음). 원본 빌드 옵션을 그렇다고 단정하지 않으며, 다른 객체에 미치는 영향은 재지 않았습니다. 옵션 변경은 별도 계획과 사용자 결정이 필요합니다.
5. **기록** `09_validation/reconstruction/m5-sparc-optdiag-20261114.json`(입력·도구·대조 해시 포함). 비교 도구를 두 번 돌려 같아야 합니다. 합성 시험(옵션 줄 바꿈: 정확히 한 번 있는 옵션 부분만 바뀜, `-g` 빼기, `-v` 더하기)을 둡니다.
   - 독립 검증 `scratch/p844/verify844.py` 는 재배치 낱말을 통째로 건너뛰지 않습니다. 재배치 칸(HI22 의 22 비트, LO10 의 10 비트, WDISP30 의 30 비트)만 가리고 옵코드·레지스터 비트는 비교하며, PAIR 항목을 짝으로 소비합니다.

### 844.3 하지 않는 것
- 07·D183 옵션 변경, 다른 객체, m68k·x86 컴파일, 링크, 커밋

### 844.4 codex 검토와 재검증(작업 `kkiefxmg8`, 2026-11-14)
내 오류(먼저):
- ① "SPARC 객체가 바뀌지 않았습니다" 는 canon·obj_sig 기준인데 파일째 같다는 뜻으로 읽힐 수 있었습니다. 고쳤습니다(내 확인: §843 `w01` SHA `97b56227…` ≠ 대조 `4e145215…`, canon·obj_sig 는 True·True).
- ② 같은 출력이면 "플래그가 꺼져 있거나 영향 없음" 이라고 적었습니다. 둘을 구별할 수 없으니 "관측한 출력에 영향 없음" 으로 고쳤습니다.
- ③ 옵션이 실제로 백엔드에 넘어갔는지 확인하는 방법이 없었습니다. `-v` 를 더했습니다.
- ④ 판정 전에 `collect` 를 마쳐야 한다는 조건, 함수별 배치(`func_report`), 정보가 있는 꼴의 재컴파일, 재배치 칸만 가리는 독립 검증을 적지 않았습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 844.1 의 주소·크기·낱말 사실 | §842·§843 의 내 출력과 독립 검증 | ✅ |
| 컴파일 줄·SHA·대조·D199·§793 범위 | 앞의 `grep`·`sha256sum`, `m0_sparc_opt.py:50–56` 열람 | ✅ |
| "바뀌지 않았다" 는 canon·obj_sig 기준 | 내 python(위) | ✅ 내 오류 ① |
| 공개 GCC 는 세 옵션을 받고 `-O2` 가 켬; NeXT 백엔드는 미확인 | 로컬에 `toplev.c` 없음(열지 않음); `-v` 로 확인하기로 | ⚖️ 옮기지 않음 |
| 저장된 NeXT 드라이버에 `%{f*}` 전달 | `specs-sparc` 를 `grep`: `cc1` 항목뿐, 전달 줄 없음 | ❌ 근거 확인 못 함 → `-v` |
| 저장된 지문은 기본 플래그를 보여 주지 않음 | `tools-pre.txt` 는 해시·크기만 | ✅ |
| 같은 출력은 비활성과 구별 못 함 | 논리 | ✅ 내 오류 ② |
| `-fno-expensive-optimizations`·`-fno-cse-follow-jumps` 추가 | `local-alloc.c:1004`·`cse.c:8326` 열람 | ✅ `o6`·`o7` |
| `-fno-delayed-branch` 는 나중 | 설계 | ✅ 넣지 않음 |
| run 하나에 여러 줄 가능, `EXPECT` 는 `stage` 기준 | `kr_run.py:340–345` 열람, §843 cmd 의 `EXPECT` | ✅ |
| 대조에 L1 까지, `collect` 뒤 판정, `func_report`, 재컴파일, 재배치 칸 가림 | `m5_sparc_probe.py:311` 열람 | ✅ 내 오류 ④ |
| 목적 문구를 "민감도" 로 | 설계 | ✅ |

### 844.5 결과(2026-11-14; 진단만, D199; 실기는 컴파일만; 07·D183 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-optdiag-20261114.json`)
내 오류(먼저): 이번 절의 실행·판정에서 새로 찾은 내 오류는 없습니다. 계획 단계의 오류 ①–④ 는 844.4 에 적었습니다.
- **도구**: 새 `m5_sparc_optdiag.py`(`cmd`·`compare`)와 시험 `test_m5_sparc_optdiag` 3/3(옵션 세 낱말이 정확히 한 번, 그 밖의 낱말 불변, `-g` 빼기, `-v`, 출력 이름, `cc1obj` 줄 찾기).
- **run** `m5p844-sparc-1`(명령 16 줄, 기준 `m3p841-stage` 그대로):
  - 모두 종료 0 입니다. `run.sh` 가장 긴 줄은 26,048 자입니다. 백엔드 지문은 앞뒤가 같고 §843 과도 같습니다. LOCK 은 `wait` 가 확인했습니다.
  - `cc1obj` 호출 줄에서 꼴마다 정한 옵션이 백엔드에 넘어갔음을 확인했습니다(`o5` 는 `-g` 없음).
- **대조**: 두 `o0` 객체가 `V832__` 객체와 canon·obj_sig·L1 이 같습니다. `-v` 는 출력을 바꾸지 않았습니다.
- **관측**(진단, 판정 아님): 어느 꼴도 대상 함수를 원본과 같게 만들지 못했습니다(`target_matches` 빈 목록).

  | 꼴 | `kern_exit` (`_waitpgrp`, 대조 9 낱말) | `ipc_kmsg` (`_ipc_kmsg_copyin`, 대조 6 낱말) |
  |---|---|---|
  | `o1` `-fno-schedule-insns` | 바뀜, 대상 크게 멀어짐; 다른 함수 5 개도 바뀜 | 바뀜, 대상 멀어짐; 다른 함수 13 개도 바뀜 |
  | `o2` `-fno-schedule-insns2` | 대상의 원래 9 낱말 그대로(+ 다른 자리); 다른 함수 3 개 바뀜 | 대상 6 낱말 그대로; 다른 함수 11 개 바뀜 |
  | `o3` 둘 다 | 바뀜, 대상 820 B 로 멀어짐 | 바뀜, 대상 멀어짐 |
  | `o4` `-fno-caller-saves` | o0 과 같음 | o0 과 같음 |
  | `o5` `-g` 없음 | o0 과 같음(canon·obj_sig) | o0 과 같음 |
  | `o6` `-fno-expensive-optimizations` | 대상 9 낱말 그대로; 다른 함수 3 개 바뀜 | 바뀜, 대상 멀어짐 |
  | `o7` `-fno-cse-follow-jumps` | 바뀜, 대상 836 B 로 멀어짐 | 대상 6 낱말 그대로; 다른 함수 7 개 바뀜 |

  (낱말 수는 독립 검증의 재배치 칸 가림 기준입니다: `kern_exit` `o1` 146·`o2` 17·`o3` 180·`o4`–`o6` 9·`o7` 175, `ipc_kmsg` `o1` 26·`o2` 6·`o3` 29·`o4`·`o5` 6·`o6` 29·`o7` 6.)
- **뜻(진단 범위)**:
  - 두 차이는 후속 스케줄(`-fschedule-insns2`), caller-saves, `-g` 를 끄는 것으로는 바뀌지 않습니다. 앞 스케줄을 끄면 대상이 크게 바뀌지만 원본에서 더 멀어집니다.
  - 따라서 이 차이는 이번 꼴들로는 한 옵션의 켜고 끔으로 설명되지 않습니다. 원본 빌드 옵션에 대해서는 아무것도 단정하지 않습니다.
  - 대상이 원본과 같아진 꼴이 없어, 계획대로 둘째 재컴파일 run 은 하지 않았습니다. 두 객체는 미해결로 남고, 집계는 그대로입니다(OBJECT_MATCH 166, 남은 32).
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다(`d2c5c46f…`; 도구 `e6a8d305…`).
  - 독립 검증 `scratch/p844/verify844.py` 68 항목이 모두 통과했습니다.
    - 자체 판독으로 16 명령 줄이 기준 줄에서 옵션 세 낱말만 바뀌었는지 봤습니다. 각 `cc1obj` 줄의 옵션도 확인했습니다.
    - `o0` = 대조 객체(절·바이트·재배치·기호), `o0` 의 대상 함수 차이 낱말이 §842·§843 과 같음을 확인했습니다. 재배치 칸만 가리고 옵코드·레지스터 비트는 비교했고, PAIR 는 짝으로 소비했습니다.
    - 꼴마다 o0 과의 같음이 기록과 맞고, 모든 꼴에서 대상이 원본과 다름을 확인했습니다. 지문이 같고, 07 은 git 상 불변입니다.

## 845. M5-SPARC-28 — `miniMon` 의 `safe_prf` 끝 NUL 쓰기와 `miniMonLoop` 의 빈 루프를 세 아키텍처 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만)

### 845.1 사실(python·열람; `scratch/p845/`)
- **소스**: SPARC·m68k·x86 모두 07 본 파일 `07_kernel/src/kern/miniMon.c`(245 줄, SHA `ddd67135…`; PROVENANCE 600 행 `authored`, 계획 239 의 x86 바이트 작성 글 D024, 계획 482 의 m68k 보완)를 컴파일합니다(덮어쓰기 없음). m68k `M5_miniMon.o` 와 x86 은 이 글로 `__text`·`__data` 가 원본과 같고, `__bss` 는 참조 추론으로만 맞습니다. 지금 x86 기준 객체 `s6ln-g1a/out/L2_341__miniMon.o` 의 L1 도 사유가 `['__DATA,__bss: unverified']` 하나입니다(내 python).
- **지금 SPARC 객체** `V815__`·`V832__L2_341__miniMon.o`(같은 SHA `f0a5f4f9…`; `_minimon.out`):
  - 객체 L1 은 `NOT_MATCH` 입니다. 사유는 `__TEXT,__text: fail`(참조 21 다름·5 미검증), `__DATA,__data: fail`(참조 2 다름), `__DATA,__bss: unverified` 입니다.
  - 배치는 `__text` 0xf006dc24, `__data` 0xf010fd88 입니다. 절은 `__text` 1,208 B·`__data` 714 B·`__bss` 640 B 입니다. M2 후보 `sparc-187`(`sparc-objects.tsv:190`)은 [0xf006dc24, 0xf006e0e4) 1,216 B 입니다(다음 기호 `_ns_hardclock_init`).
- **차이 두 곳**(`_obj_diff.out`, 원본 배치에서 낱말째 비교):
  1. **`safe_prf`**(217 행 `*p = '\0';`): 원본은 `prf` 호출 뒤 `ld [%fp-0xc],%o1` · `add 0x1,%o1,%o0` · `st %o0,[%fp-0xc]` · `clrb [%o1]` 입니다. 객체는 `ld [%fp-0xc],%o0` · `clrb [%o0]` 입니다.
     - 원본은 2 낱말 더 깁니다. 객체 `__text` 1,208 B 와 M2 1,216 B 의 차이 8 B 와 맞습니다(python). 함수 크기는 객체 128 B, 원본 136 B 입니다(나란히 보기의 236 B 는 뒤 static 함수까지 포함한 기호 간격).
     - 해석(가설): 원본 SPARC 는 `*p++ = '\0';` 입니다.
     - 그 뒤 `mm_reset`·`mm_gdb` 는 8 B 밀린 같은 글로 보입니다.
     - `__data` 의 참조 2 다름은 명령 표의 함수 포인터입니다(내 python 해독). `__data`+0x28 은 객체 `mm_gdb` 0xf006e08c·원본 0xf006e094, `+0x34` 는 객체 `mm_reset` 0xf006e078·원본 0xf006e080 으로 둘 다 8 B 차이입니다. 나머지 `__text` 가리킴 셋은 같습니다.
  2. **`miniMonLoop` 의 panic 블록**(152–162 행):
     - `sethi` 셋의 이동을 포함한 명령 스케줄 차이입니다. 원본은 `for (;;)` 루프에서 쓰는 문자열 주소 `sethi` 셋(`%l0`·`%i1`·`%i2`)을 둘째 `safe_prf("%s\n", panicstr)` 호출 앞에 둡니다(`%i2` 는 그 호출의 지연 슬롯). 또 형식 문자열을 `%o0` 에 먼저 만들고 `panicstr` 를 `%o1` 로 읽습니다.
     - 객체는 `sethi` 셋을 셋째 호출 뒤, 루프 바로 앞에 두고, 둘째 호출의 인자 차례도 다릅니다.
     - 07 은 159–160 행에 `do { } while (0);` 를 둡니다. x86 원본의 인자 정리 지점을 맞추려고 계획 239.1 이 넣은 빈 루프입니다(주석 154–158 행).
     - 해석(가설): SPARC 원본에는 이 위치의 경계가 없거나 다른 꼴입니다. 계획 239.1 기록상 x86 에서는 p1(빈 루프)과 p2(셋째 출력을 `do … while (0)` 안에 둠, `08_build/runs/s5p224-v1/src/src/kern/miniMon_p2.c:152–154`)가 둘 다 원본과 같았습니다.
  - 그 밖의 차이 낱말은 `safe_prf` 뒤를 8 B 밀어 맞추면 모두 재배치 칸(링크 전 값)입니다(제자리 비교 `_obj_diff.out` 에는 밀린 `ret`·`restore` 같은 차이도 보임).
- **컴파일 줄**: SPARC `08_build/runs/tools/m3p815-cc.cmd:146`, m68k `08_build/artifacts/m7p787/m7p787-cc1.cmd:181`, x86 `08_build/runs/s6ln-g1a/run.cmd:555`. 세 기준 스테이지의 파일은 같습니다(`ddd67135…`).

### 845.2 방법(`m5_sparc_probe3.py --plan 845`; §842 의 `CONF` `base`·`ref`; 07 변경 없음)
1. **도구**: `CONF[845]` = 원본 `src/kern/miniMon.c`, run `m5p845`, 접두 `p845`, 대조 `u00`, 기준 §842 와 같음, SPARC 대조 `08_build/runs/m3p832-cc/out/V832__L2_341__miniMon.o`.
2. **변형**(실행 전 고정; 줄 수 유지; 블록 편집):
   - `u00` 대조.
   - `u01` 217 행 `\t*p++ = '\0';`.
   - `u02` 159–160 행 `do {` / `} while (0);` 를 빈 줄 둘로(154–158 행 주석은 그대로).
   - `u03` `u01` + `u02`.
   - `u04` 계획 239 p2 꼴: 159–161 행을 `do {` / 셋째 `safe_prf` / `} while (0);` 로(줄 수 유지 위해 160 행 자리에 출력).
   - `u05` `u01` + `u04`.
   - `u02` 는 x86 에서 충돌이 예상됩니다(계획 239.1 의 인자 정리). 그래도 탐침은 유효하고, 그 경우 공통 반영 근거가 되지 않을 뿐입니다.
3. **run** `m5p845-{sparc,m68k,x86}-uNN` 18 개. §843 과 같이 대조 셋 → `--plan 845 controls`(통과해야 다음으로) → 변형 15 개 차례입니다. 백엔드 지문 앞뒤, LOCK, `run.sh` 가장 긴 줄, `collect` 를 합니다.
4. **판정**(§842·§843 과 같은 규칙, `conclude`):
   - **대조 관문(845 한정)**: x86 대조는 기준 객체와 canon·obj_sig·L1 이 같고, L1 사유가 정확히 `['__DATA,__bss: unverified']` 이면 통과입니다(`CONF[845]` 의 `bss_only_ok`). 835–843 의 관문은 그대로입니다.
   - SPARC 객체 L1 이 사유 없는 OBJECT_MATCH 이면 지지입니다.
   - 사유가 정확히 `['__DATA,__bss: unverified']` 이고 DIFF 함수가 없으면 `text_data_ok` 로 따로 적습니다. 이것은 OBJECT_MATCH 가 아닙니다. 이 경우 §825 방식(bss 자리 추론, CODE+BSS_INFERRED)을 다음 절에서 이 객체에 따로 적용합니다(§825 도구는 대상 목록이 고정이라 그대로 쓰지 않음).
   - x86 은 `preserved`, 또는 객체가 바뀌어도 L1 사유가 bss 하나뿐이고 DIFF 함수가 없으면 `kept` 입니다. m68k 는 canon·obj_sig `preserved` 일 때만입니다. `SPARC only` 는 공통 반영 근거가 아닙니다.
   - x86 은 `preserved` 또는 `kept`, m68k 는 canon·obj_sig `preserved` 일 때만 공유 후보입니다. `SPARC only` 는 공통 반영 근거가 아닙니다.
5. **기록** `09_validation/reconstruction/m5-sparc-probe3-845-20261114.json`. 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험: 세 기준 파일에 실제 적용, 블록 밖 불변, 845 → 843·842·836·835 되돌림, `bss_only_ok` 가 845 에서만 켜짐.
   - §835(기본·`--plan 835`)·§836·§842·§843 `compare` 회귀: 도구 SHA 말고 같아야 합니다.
   - 독립 검증 `scratch/p845/verify845.py`: 모든 스테이지 파일, 대조, x86·m68k 보존 판정, stderr 를 봅니다. 바뀐 SPARC 후보는 원본 [0xf006dc24, 0xf006e0e4) 와 재배치 칸만 가려 낱말째 대조합니다. 재배치의 참조 값·대상(기호 이름, 절 안 대상 주소)도 원본 낱말에서 풀어 맞춥니다. `__data` 도 원본 0xf010fd88 부터 같은 방식으로 대조합니다.
6. 지지되는 변형이 있으면 07 반영 꼴은 사용자 결정입니다.

### 845.3 하지 않는 것
- 07 변경, 링크, 다른 남은 객체, 커밋

### 845.4 codex 검토와 재검증(작업 `k2ijqxbc7`, 2026-11-14)
내 오류(먼저):
- ① x86 대조 관문이 이대로는 실패합니다. x86 기준 객체도 L1 사유가 `__DATA,__bss: unverified` 하나입니다(내 python). 845 한정 `bss_only_ok` 를 넣었습니다.
- ② `__bss` 만 남는 결과를 `not supported` 로 묻어 버리는 판정이었습니다. `text_data_ok` 로 따로 남기게 했습니다.
- ③ `__data` 차이를 "보입니다" 로만 적었습니다. 해독해 확정했습니다.
- ④ "그 밖은 모두 재배치 칸" 은 8 B 밀어 맞춘 비교에서만 맞습니다. 조건을 붙였습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| x86 대조도 bss 미검증, 관문 실패 | 내 python `Q.l1`: 사유 `['__DATA,__bss: unverified']` | ✅ 내 오류 ① |
| 소스·SHA·컴파일 줄 맞음, "원본과 같음" 은 bss 추론으로 한정 | 앞의 `sha256sum`·`grep` | ✅ |
| 크기 1,208/714/640, M2 1,216; 함수 크기 208·136 | python 1216−1208=8, 128+8 | ✅ |
| `*p++` 해석, 뒤 함수 8 B 밀림 | `_safeprf_side.out`·`_obj_diff.out` 열람 | ✅ (소스 표기는 증명 안 됨) |
| `__data` +0x28·+0x34 가 `mm_gdb`·`mm_reset` 포인터, 8 B 차이 | 내 python 재배치 해독(5 개 중 2 개 8 B) | ✅ 내 오류 ③ |
| panic 블록은 `sethi` 이동을 포함한 스케줄 차이 | `_loop_side.out` 열람 | ✅ 문구 고침 |
| 그 밖 차이는 8 B 보정 뒤 재배치 칸 | `_obj_diff.out` 의 밀린 `ret`·`restore` | ✅ 내 오류 ④ |
| u01–u03 적절, u02 의 x86 충돌 예상, 대안 p2 | 계획 239.1 열람(`RECONSTRUCTION_PLAN-200-244.md:1047`), `miniMon_p2.c:152–154` 열람 | ✅ p2 는 후속이 아니라 이번에 `u04`·`u05` 로 넣음 |
| bss 640 = `buf` 512 + `mm_line` 128 | 내 python STABS(`buf` 0, `mm_line` 512) | ✅ |
| bss 만 남으면 §825 로 CODE+BSS_INFERRED, §826 승격 사례 아님 | `zerofill_sparc.py` 대상 고정 여부는 열지 않음 | ⚖️ 다음 절에서 확인 |
| controls 필수, 되돌림 범위, 독립 검증 범위(참조 값·대상) | 설계 | ✅ |

### 845.5 결과(2026-11-14; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-probe3-845-20261114.json`)
내 오류(먼저): 이번 절의 실행·판정에서 새로 찾은 내 오류는 없습니다. 독립 검증 스크립트의 사전 합치기 문법 오류 하나는 실행 전에 고쳤습니다. 계획 단계의 오류 ①–④ 는 845.4 에 적었습니다.
- **도구**:
  - `m5_sparc_probe3.py --plan 845`: `VARIANTS845` 와 `bss_only()` 를 더했고, `CONF[845]` 에만 `bss_only_ok` 를 켰습니다(x86 대조 관문, SPARC `text_data_ok`, x86 `kept-bss`, `conclusion_text_data`).
  - 시험 `test_m5_sparc_probe3` 5/5 가 통과했습니다. §835(기본·`--plan 835`)·§836·§842·§843 `compare` 회귀는 도구 SHA 말고 같습니다.
- **run** 18 개(대조 셋 → `controls` 통과 → 변형 15 개): 모두 종료 0 입니다. 백엔드 지문은 앞뒤가 같고 §844 와도 같습니다.
- **결과**(SPARC L1 / x86 / m68k):

  | 변형 | SPARC | x86 | m68k | 결론(엄격 / text·data) |
  |---|---|---|---|---|
  | `u01` `*p++ = '\0'` | `_safe_prf`·`__data` 맞음, `_miniMonLoop` DIFF 14 B·참조 8 | 그대로 | 그대로 | 지지 안 됨 / 지지 안 됨 |
  | `u02` 빈 루프 없음 | `_miniMonLoop` 맞음(바이트 0), `safe_prf` 뒤는 그대로 | 충돌 | 바뀜 | 지지 안 됨 / 지지 안 됨 |
  | `u03` 둘 다 | 사유 `__DATA,__bss: unverified` 하나(`text_data_ok`) | 충돌 | 바뀜 | 지지 안 됨 / **SPARC only** |
  | `u04` p2 꼴 | `_miniMonLoop` DIFF 그대로 | 그대로 | 그대로 | 지지 안 됨 / 지지 안 됨 |
  | `u05` `u01`+p2 | `u01` 과 같음 | 그대로 | 그대로 | 지지 안 됨 / 지지 안 됨 |
- **뜻**:
  - `safe_prf` 의 `*p++ = '\0'` 은 SPARC 를 맞추면서 x86·m68k 객체를 바꾸지 않습니다(세 원본과 어긋나지 않음).
  - `miniMonLoop` 은 빈 루프(`do { } while (0)`)를 빼야 SPARC 가 맞습니다. 빼면 x86 은 충돌하고 m68k 도 바뀝니다. 곧 이 부분은 SPARC 만의 꼴입니다. p2 꼴은 SPARC 를 고치지 못합니다.
  - `u03` 은 `__text`·`__data` 가 원본과 같고, `__bss` 는 L1 이 바이트로 검증하지 않아 미검증입니다. OBJECT_MATCH 는 아닙니다. 집계는 그대로입니다(OBJECT_MATCH 166, 남은 32).
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다(`d67b41c9…`; 도구 `bb7a303d…`).
  - 독립 검증 `scratch/p845/verify845.py` 51 항목이 모두 통과했습니다.
    - 스테이지 파일 18 개가 계획한 줄만 다르고, 대조 셋이 대조 객체와 같습니다.
    - 변형마다 대조와의 같음이 기록과 맞습니다. x86·m68k 는 `u01`·`u04`·`u05` 에서 그대로, `u02`·`u03` 에서 바뀝니다.
    - **SPARC `u03` 의 `__text`(0xf006dc24)·`__data`(0xf010fd88) 모든 낱말이, 재배치 값을 원본 기호 주소와 절 배치로 풀어 넣으면 원본과 같습니다.** `__bss` 참조 5 개(HI22 0xf012f400·0xf012f800)는 하나의 `__bss` 시작 0xf012f69c 로 모입니다(`buf` 0xf012f69c, `mm_line` 0xf012f89c = +512; python).
    - 다른 변형은 원본과 다르고, 지문이 같고, 07 은 git 상 불변입니다.
- **다음**: 07 반영 꼴은 사용자 결정입니다. 반영한 뒤 `__bss` 자리를 §825 방식으로 따로 판정하면(다른 객체 bss 와 겹치지 않음 포함) CODE+BSS_INFERRED 가 될 수 있습니다. OBJECT_MATCH 로 세지는 않습니다.

## 846. M5-SPARC-29 — D200: `miniMon.c` 의 SPARC 꼴을 SPARC 덮어쓰기로 07 에 반영하고 `__bss` 자리를 판정(코딩 전 계획, 2026-11-14; 실기는 컴파일만)

### 846.1 사실(python·열람)
- **D200**(사용자 확정): `07_kernel/v183.34/sparc/src/kern/miniMon.c` = 07 본 파일에서 두 곳만 바꾼 글입니다. 공통·m68k 덮어쓰기와 07 본 트리는 바꾸지 않습니다.
- **07 본 파일** `07_kernel/src/kern/miniMon.c`(245 줄, SHA `ddd67135…`; PROVENANCE 600 행 `authored`, D024).
  - 159–160 행 `\t\tdo {` / `\t\t} while (0);`(앞 154–158 행은 계획 239.1 주석)
  - 217 행 `\t*p = '\0';`
- **§845 `u03` 탐침**: 스테이지 파일은 159–160 행이 빈 줄이고 217 행이 `\t*p++ = '\0';` 입니다. 객체 `m5p845-sparc-u03/out/p845_u03__V815__L2_341__miniMon.o` 는 L1 사유가 `__DATA,__bss: unverified` 하나입니다. 독립 검증에서 `__text`·`__data` 가 재배치 값을 풀어 원본과 같았고, `__bss` 참조 5 개가 0xf012f69c 로 모였습니다.
- **SPARC 덮어쓰기 트리**: `src/` 아래에 `kern/` 이 있고 `kern_uname` 은 `src/bsd/kern/` 입니다. `src/kern/` 에는 `thread_call_private.h`(계획 815)가 있습니다. `SPARC_C` 는 `netbuf.c`·`vm_mem_region.c`·`kern_uname.c`·`ufs_dsort.c`(828·834·839·841) 입니다.
- **§825 bss 후보**(`m5-sparc-zerofill-20261114.json`, 21 객체): miniMon 후보 [0xf012f69c, 0xf012f91c)(640 B)는 이웃 `mach_net` [0xf012f684, 0xf012f69c)·`power` [0xf012f928, 0xf012f92c) 와 겹치지 않습니다(python). `zerofill_sparc.analyse()` 는 객체 하나에 쓸 수 있는 함수입니다. `main()` 은 21 객체를 단정하므로 그대로 쓰지 않습니다.
- **집계 기준**: §841 결과 OBJECT_MATCH 166 + CODE+BSS_INFERRED 21 + L1_RESOLVED_MATCH 2, 남은 32. `V815__L2_341__miniMon.o` 는 NOT_MATCH 입니다.

### 846.2 방법
1. **07 파일**(D200 범위; 줄 수 유지):
   - 159 행 → `\t\t/* plan 846 (SPARC): no empty loop here in the SPARC original (plan 845); */`
   - 160 행 → `\t\t/* the removed do { } while (0) is the x86 and m68k form (plan 239.1) */`
   - 217 행 → `\t*p++ = '\0';\t/* plan 846 (SPARC): the SPARC original _safe_prf (plan 845) */`
   - 주석만 다르고 문장·줄 번호가 `u03` 과 같으므로 객체가 `u03` 객체와 파일째 같을 것으로 봅니다. 다만 주석 제거 뒤 공백은 다를 수 있어 전처리 결과가 같다고 단정하지 않고, 실제 컴파일 뒤 파일째 같음(STABS 포함)을 판정 항목으로 둡니다.
   - 이 편집은 SPARC 바이트에 맞춘 것이고 원본 소스의 표기를 증명하지 않습니다(D200).
   - 차이 `06_reconstruction/evidence/sparc-miniMon.diff`. `PROVENANCE.tsv` 1 행(1300 → 1301; `authored`, D024·D200; `kern_uname` 1299 행 꼴로 6 칸에 07 본 파일 SHA·새 SHA; 600 행의 계획 482·D027·D098 설명은 그 파일의 것이라 '07 본 파일에서 이어받음' 으로 적음; 일곱 칸), `MODIFICATIONS.md` 1 행(835 → 836), `v183.34/README.md` 한 문장.
2. **`stage_sparc.py --plan 846`**:
   - `SPARC_C` 에 `'src/kern/miniMon.c': 846`.
   - 계획 선택 두 곳에서 846 을 841 보다 먼저(비교 스테이지 `m3p841-stage`), 허용 목록에 846, 머리 설명.
   - `minimon_restore`(줄째 바이트 단정): `plan 846 (SPARC)` 표지가 정확히 2 줄(159·217 행; 160 행은 표지 없는 주석)이고, 159·160·217 행이 정한 글과 바이트째 같고, 그 밖의 줄은 07 본 파일과 같을 때만 07 본 파일을 돌려줍니다.
   - `precheck_846`: 경로 같음, 다른 파일은 `miniMon.c` 하나. 되돌림이 07 본 파일과 같음. 159·160 행을 빈 줄로, 217 행을 `\t*p++ = '\0';` 로 바꾸면 §845 `u03` 스테이지 파일과 같음. 출처가 SPARC 덮어쓰기.
   - 관문: 841 관문 23 개 + `sparc841`(841 스테이지 매니페스트 재현; `cmd_gates` 에 `(841, STAGE_841)` 을 `PLAN >= 846` 조건으로 명시해 더함), 모두 24 개. m68k 는 바뀌지 않아 `m68k837_manifest` 가 마지막입니다.
   - 스테이지 `m3p846-stage`.
3. **run** `m3p846-cc`: `m3p815-cc.cmd:146` 에서 `-o` 만 `stage/V846__L2_341__miniMon.o`. 백엔드 지문 앞뒤, LOCK, `collect`.
4. **판정**(미리 정함; 새 작은 도구 `10_tools/reconstruction/m5_sparc_minimon.py` 의 `adopt-cmd`·`adopt-compare`):
   - run 무결성: `DONE`, `FAILED` 없음, 입력·도구 기대와 실제 같음, 준비 스테이지가 `m3p846-stage`, 종료 0.
   - stderr 가 `m5p845-sparc-u03` 의 stderr 와 같음.
   - 새 객체가 `u03` 객체와 파일째 같음. 객체 L1 사유가 정확히 `['__DATA,__bss: unverified']` 이고 DIFF 함수 없음.
   - **bss 판정**: L1 사유가 정확히 bss 하나임을 먼저 단정합니다. `zerofill_sparc.analyse(O, name, path)` 를 그대로 부릅니다(정렬, 이미지 zerofill 절 안, 안에 기호 없음, 대상 범위, L1 배치와 같음; `no_known_overlap` 은 그 함수 안에서 늘 참이라 쓰지 않음).
     - 그 뒤 §825 의 21 후보 각각과 반열린 구간 겹침(`max(lo) < min(hi)`)을 따로 검사해 `no_candidate_overlap` 과 겹친 객체 이름을 적습니다. 끝점이 닿는 것은 통과입니다.
     - `checks_ok` 를 계산하고 `split_single()`·`conclude()` 로 결론을 냅니다. 내 사전 실행 결과는 `reference-inferred`(HI22 2·LO10 3, 음성 검사 잡힘, `split_single` 거짓)입니다.
     - 통과하면 이 객체를 **CODE+BSS_INFERRED** 로 셉니다. L1 판정 자체는 NOT_MATCH 로 그대로 적고 분류를 따로 적습니다.
   - 매니페스트(계획 846, 사전 검사 참, 출처), `tools.actual`(§845 run 과 같음), 관문 24 개(이름 집합), PROVENANCE·MODIFICATIONS 를 확인합니다.
   - **재집계**(python, 기록에서): §815 행 → `m5_sparc_dsort.changes()` + §841 기록의 `changed` 적용 → §825(`code_bss_inferred`)·§826(`l1_resolved_match`)·§846 분류 집합(서로 겹치지 않음을 단정)을 더합니다. 기대 221 = 166 + 21 + 2 + 32 → 166 + 22 + 2 + 31. §825 기록의 글 `OBJECT_MATCH 159` 는 쓰지 않습니다.
   - 기록 `09_validation/reconstruction/m5-sparc-minimon-adopt-20261114.json`. 비교 도구를 두 번 돌려 같아야 합니다. 합성 시험: `minimon_restore` 의 누락·중복·자리 어긋남·글 변조·이웃 줄·셋째 표지 거부, `SPARC_C` 846 문턱, 겹침 검사(닿음 통과·일부 겹침·포함), 재집계. 독립 검증 `scratch/p846/verify846.py`: 재배치 값을 풀어 원본과 낱말째, bss 시작 하나로 모임, 겹침 없음, 차이 파일 재생성, 07 본 파일 불변. 새 도구의 머리 설명도 둡니다.
5. 함께 확인: 고친 `stage_sparc.py` 로 §841 스테이지 매니페스트가 재현되는지(관문 `sparc841`), §841 `adopt-compare` 가 도구 SHA 말고 같은지, §845 `compare` 가 같은지.

### 846.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, m68k·x86 컴파일, 링크, §825 기록 변경, 커밋

### 846.4 codex 검토와 재검증(작업 `kvs939jah`, 2026-11-14)
내 오류(먼저):
- ① "전처리 결과가 같아" 라고 단정했습니다. 주석 제거 뒤 공백은 다를 수 있어 실제 컴파일 뒤 파일째 같음으로만 판정하게 고쳤습니다.
- ② `analyse()` 의 `no_known_overlap` 이 늘 참이라는 것을 보지 않았습니다. 21 후보와의 겹침 검사를 따로 두었습니다.
- ③ 재집계를 "§825 기록 + 이번 기록" 으로 적었습니다. §815 행부터 변경 기록 사슬과 세 분류 집합을 합쳐야 맞습니다.
- ④ `sparc841` 을 "§841 관문 재현" 으로 적었습니다. 스테이지 매니페스트 재현입니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 846.1 소스·D200·u03 사실 맞음 | 앞의 열람과 §845 독립 검증 | ✅ |
| 트리·등록·이웃·집계 시작점 맞음 | `ls`, `stage_sparc.py` `SPARC_C`, 내 python 겹침 계산 | ✅ |
| 주석 줄은 토큰·줄을 바꾸지 않으나 전처리 같음은 단정 과함 | 컴파일 줄에 `-traditional-cpp -g`, `-C` 없음(`m3p815-cc.cmd:146`) | ✅ 내 오류 ① |
| SPARC 덮어쓰기의 줄 바꿈 관례 허용, 160 행 문구 고침 | `uname_restore` 열람 | ✅ |
| `analyse()` 그대로 됨, 결과 `reference-inferred`, `split_single` 거짓 | 내 python 실행(검사 7 개 참, 음성 검사 잡힘, HI22 2·LO10 3) | ✅ |
| `no_known_overlap` 은 늘 참, 겹침 검사 따로 | `zerofill_sparc.py` 열람(`chk['no_known_overlap'] = True`) | ✅ 내 오류 ② |
| 재집계는 §815 행 + 변경 사슬 + 세 분류 집합 | 설계(구현에서 python 으로 셈) | ✅ 내 오류 ③ |
| 관문 24, `(841, STAGE_841)` 명시 필요, `sparc841` 은 매니페스트 | `stage_sparc.py` `cmd_gates` 열람 | ✅ 내 오류 ④ |
| PROVENANCE `authored`, 600 행 설명 보존, 열 위치 | `PROVENANCE.tsv:1299`·`:600` 열람 | ✅ |
| run 무결성 검사, 시험 추가, §845 재현 | 설계 | ✅ |

### 846.5 결과(2026-11-14; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-minimon-adopt-20261114.json`)
내 오류(먼저): 계획을 문서에 붙이는 스크립트가 맞출 글을 찾지 못해 한 번 멈췄습니다(초안의 문장이 앞 문장과 한 줄). 문서는 바뀌지 않았고, 맞출 글을 고쳐 다시 붙였습니다. 실행·판정에서 새로 찾은 내 오류는 없습니다.
- **07 파일**:
  - `07_kernel/v183.34/sparc/src/kern/miniMon.c`(245 줄, SHA `f2c82c96…`) = 07 본 파일의 159·160·217 행만 바꾼 글입니다. 차이는 `06_reconstruction/evidence/sparc-miniMon.diff` 입니다.
  - `PROVENANCE.tsv` 1301 줄(`authored`, 일곱 칸), `MODIFICATIONS.md` 836 줄, `v183.34/README.md` 한 문장, `DECISIONS.md` D200 을 고쳤습니다. 07 본 트리는 그대로입니다(`git status` 0).
- **도구**:
  - `stage_sparc.py --plan 846`: `SPARC_C` 등록, `minimon_restore`·`precheck_846`, 비교 스테이지 `m3p841-stage`, 관문에 `sparc841`, 허용 목록, 머리 설명을 고쳤습니다.
  - 새 도구 `m5_sparc_minimon.py`(`adopt-cmd`·`adopt-compare`; `zerofill_sparc.analyse` 를 바꾸지 않고 부르고 21 후보와 겹침을 따로 봄; 기록으로 재집계)를 두었습니다.
  - 시험: `test_stage_sparc` 10/10(`minimon_restore` 의 누락·밀림·세 줄 각각의 변조·이웃 줄·셋째 표지·160 행 미변경 거부, 846 문턱), `test_m5_sparc_minimon` 2/2(겹침: 닿음·일부·포함; 재집계 서로소), 그 밖의 SPARC 시험이 모두 통과했습니다.
- **스테이지·관문**: `m3p846-stage`(파일 891, 매니페스트 `ec87a548…`), 사전 검사 3/3, 관문 24 개 모두 참입니다.
- **run** `m3p846-cc`: 종료 0 입니다. stderr 는 §845 `u03` run 과 같습니다. 백엔드 지문은 앞뒤가 같고 §845 와도 같습니다. `tools.actual` 은 `u03` run 과 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`):
  - 새 객체 `V846__L2_341__miniMon.o` 가 §845 `u03` 객체와 파일째 같습니다(주석만 바뀜, STABS 포함 같음).
  - 객체 L1 은 `NOT_MATCH`, 사유 `__DATA,__bss: unverified` 하나이고 DIFF 함수가 없습니다.
  - bss: `reference-inferred` 입니다. 후보 [0xf012f69c, 0xf012f91c), 참조 5 개(HI22 2·LO10 3)이고, 정렬·이미지 zerofill 절 안·안에 기호 없음·대상 범위·L1 배치와 같음·21 후보와 겹침 없음이 모두 참이며, 음성 검사가 잡혔습니다.
  - 분류는 **CODE+BSS_INFERRED** 입니다.
- **집계.** OBJECT_MATCH 166 + CODE+BSS_INFERRED 21 → **22** + L1_RESOLVED_MATCH 2 입니다. 남은 것은 31 입니다(배치 불가 22 · 바이트 차이 9). §815 행·변경 기록 사슬·세 분류 집합으로 python 으로 셌습니다.
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다(`47810eca…`; 도구 `5a88ef53…`, `stage_sparc.py` `bc56bd60…`).
  - 고친 도구로 §841 `adopt-compare` 를 다시 돌리면 `stage_sparc.py` SHA 말고 같습니다. §845 `compare` 는 그대로 같습니다.
  - 독립 검증 `scratch/p846/verify846.py` 18 항목이 모두 통과했습니다.
    - 덮어쓰기를 07 본 파일에서 직접 만들어 같음을 보였고, 주석을 지우면 `u03` 파일과 같고, 차이 파일을 재생성해 같습니다. 스테이지·명령 줄·객체·stderr·지문을 다시 확인했습니다.
    - 재배치 값을 풀어 `__text`·`__data` 모든 낱말이 원본과 같고, bss 참조가 0xf012f69c 하나로 모입니다. 그 범위는 원본 `__bss` 안이고 기호가 없으며 21 후보와 겹치지 않습니다.
    - 자체 재집계(변경 기록 9 개)가 맞고, 관문·PROVENANCE·MODIFICATIONS 가 맞으며, `verify845` 가 지금도 통과합니다.

## 847. M5-SPARC-30 — `spec_vnodeops` `spec_open` 의 VBLK 갈래 꼴을 세 아키텍처 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만)

### 847.1 사실(python·열람; `scratch/p847/`)
- **소스**: SPARC·m68k·x86 모두 07 본 파일 `07_kernel/src/bsd/specfs/spec_vnodeops.c`(819 줄, SHA `144ad73b…`; PROVENANCE 1013 행 `nextmach`, NeXTMach mk-108.1 + 계획 354·370 작성 줄)를 컴파일합니다(덮어쓰기 없음).
  - x86 기준 객체 `s6ln-g1a/out/L2_307__spec_vnodeops.o` 는 L1 사유 없는 OBJECT_MATCH 입니다. m68k `M5_spec_vnodeops.o` 는 파일째 같은 커널의 객체입니다.
- **지금 SPARC 객체** `V815__`·`V832__L2_307__spec_vnodeops.o`(같은 SHA `2afbdf1b…`; `_spec.out`):
  - 객체 L1 은 `NOT_MATCH` 입니다. 사유는 `__TEXT,__text: fail`(참조 24 다름), `__DATA,__data: fail`(참조 1 다름)입니다.
  - `__text` 3,280 B, `__data` 252 B 이고, `__text` 배치 0xf0047af0 은 뒤 공개 기호로 정해졌습니다.
  - M2 후보 `sparc-138`(`sparc-objects.tsv:141`)은 [0xf0047aec, 0xf00487c0) 3,284 B 입니다. 원본 `spec_open` 은 [0xf0047aec, 0xf0047cc8) 476 B(`sparc-functions.tsv:1171`, 낱말 119), 객체는 472 B 입니다. 뒤 함수들은 지금 배치에서 비재배치 비트와 참조가 맞으므로 차이 4 B 는 `spec_open` 안에 있습니다(python).
- **`spec_open` 의 차이**(원본 시작 0xf0047aec 에 맞춘 나란히 보기 `_spec_open_side.out`):
  - VBLK 갈래(07 241–247 행)의 꼴이 다릅니다.
    - 원본은 ENXIO 쪽이 `b +0x190; mov 6,%i0` 로, `d_open` 호출 결과를 받는 `mov %o0,%i0` 다음의 공통 `cmp %i0,0x0` / `bne` 로 갑니다(+0x190 = 0xf0047c7c; python). `set_blocksize` 의 둘째 인자는 그 뒤 `%l0` 에서 `sll`/`sra` 로 다시 부호 확장합니다.
    - 객체는 ENXIO 쪽이 함수 끝(+0x1b8)으로 가고, `set_blocksize(sp, dev)` 는 `else` 안에서만 부릅니다(07 의 꼴).
  - 해석(가설): 원본은 `if (major(dev) >= nblkdev) error = ENXIO; else error = (*bdevsw[…].d_open)(dev, flag); if (error == 0) set_blocksize(sp, dev);` 꼴입니다(`set_blocksize` 가 `if/else` 밖).
  - 함수 앞쪽에서 `dev` 가 원본은 `%l0`, 객체는 `%o2` 인 것(+0x20·+0x58·+0x64·+0x70)은, `dev` 가 VBLK 의 합쳐진 뒤까지 살아 있게 되는 이 꼴의 결과로 봅니다(확인은 탐침에서).
  - 그 밖에 `d_open` 인자 설정 차례, 원본 `mov %o0,%i0`·`cmp` 대 객체 `orcc`, 재확장 명령의 있고 없음도 실제 차이입니다. 원본은 ENXIO 가 공통 검사로 들어오므로 결과 복사와 검사가 갈리는 것이 자연스럽고, `s01` 은 이것들을 함께 설명할 후보입니다. 나머지는 재배치 칸이거나 4 B 밀린 분기 대상입니다.
- **`__data` 참조 1 다름**: vnode ops 표 첫 칸의 `spec_open` 포인터입니다(내 python 해독: `__data`+0x0, 원본 0xf0047aec, 객체 배치로는 0xf0047af0, 4 B 차이; 다른 칸은 같음; 소스 89–91 행 표의 첫 항목).
- **x86 이력**(`02_plan/plans/RECONSTRUCTION_PLAN-321-373.md:1004`·`:1447–`): 계획 354·370 은 x86 에서 `spec_open` 의 레지스터 차이를 `void set_blocksize();` 선언(07 131 행)으로 풀었습니다. 보존된 `s5p370-spe3`·`spe4` 의 VBLK 꼴은 `if ((error = …) == 0) set_blocksize(…)` 를 `else` 안에 둔 결합 대입 꼴이고(내 열람), `spe5` 는 초기화 변형입니다. 위의 '`if/else` 밖 `set_blocksize`' 꼴은 시험되지 않았습니다.
- **NeXTMach** `mk-108.1/specfs/spec_vnodeops.c:236–240` 은 `if … error = ENXIO; else error = (*bdevsw…)(dev, flag); break;` 이고 `set_blocksize` 가 없습니다. 그래서 `set_blocksize` 부분은 계속 원본 바이트로 쓴 재구성 후보(D024)입니다.
- **컴파일 줄**: SPARC `08_build/runs/tools/m3p815-cc.cmd:465`, m68k `08_build/artifacts/m7p787/m7p787-cc1.cmd:215`, x86 `08_build/runs/s6ln-g1a/run.cmd:489`. 세 기준 스테이지의 파일은 같습니다(`144ad73b…`). 241–247 행 블록은 파일에 하나뿐입니다.

### 847.2 방법(`m5_sparc_probe3.py --plan 847`; `CONF` `base`·`ref`; 07 변경 없음)
1. **도구**: `CONF[847]` = 원본 `src/bsd/specfs/spec_vnodeops.c`, run `m5p847`, 접두 `p847`, 대조 `s00`, 기준 §842 와 같음, SPARC 대조 `08_build/runs/m3p832-cc/out/V832__L2_307__spec_vnodeops.o`. `bss_only_ok` 없음.
2. **변형**(실행 전 고정; 241–247 행 블록, 줄 수 유지):
   - `s00` 대조.
   - `s01` `if/else` 밖 `set_blocksize`:
     ```
     		if ((u_int)major(dev) >= nblkdev)
     			error = ENXIO;
     		else
     			error = (*bdevsw[major(dev)].d_open)(dev, flag);
     		if (error == 0)				/* plan 354 */
     			set_blocksize(sp, dev);		/* plan 354 (original call 0x139cf8) */
     		/* plan 847 probe */
     ```
     (일곱째 줄은 줄 수 유지를 위한 주석)
3. **run** `m5p847-{sparc,m68k,x86}-sNN` 6 개. 대조 셋 → `--plan 847 controls` 통과 → 변형 셋. 백엔드 지문 앞뒤, LOCK, `run.sh` 가장 긴 줄, `collect` 를 합니다.
4. **판정**: §842·§843 과 같은 규칙(`conclude`)입니다. SPARC 는 L1 사유 없는 OBJECT_MATCH 이면 지지, x86 은 `preserved`·`kept`, m68k 는 canon·obj_sig `preserved` 일 때 공유 후보입니다. `SPARC only` 는 공통 반영 근거가 아닙니다.
5. **기록** `09_validation/reconstruction/m5-sparc-probe3-847-20261114.json`. 비교 도구를 두 번 돌려 같아야 합니다. 합성 시험(세 기준 파일에 실제 적용, 블록 밖 불변, 847 → 845·843·842·836·835 되돌림), §835·§836·§842·§843·§845 `compare` 회귀(도구 SHA 말고 같음), 독립 검증 `scratch/p847/verify847.py`(실제 생성 스테이지 파일, 대조, x86·m68k 보존, stderr; 바뀐 SPARC 후보는 크기·경계를 확인한 뒤 원본 [0xf0047aec, 0xf00487c0) 에 놓고 재배치 값을 풀어 대상까지 낱말째, `__data` 는 원본 0xf010e3c8 부터)를 둡니다. 원본 시작에 맞춘 진단과 기호 기반 L1 판정은 구별해 적습니다. 회귀는 §835 기본·`--plan 835` 둘 다 하고, `bss_only_ok` 가 845 에만 켜져 있음을 시험합니다. 지지되지 않으면 결론은 '이 변형으로 설명되지 않음' 까지입니다.
6. 지지되는 변형이 있으면 07 반영 꼴은 사용자 결정입니다.

### 847.3 하지 않는 것
- 07 변경, 링크, 다른 남은 객체, 커밋

### 847.4 codex 검토와 재검증(작업 `kdru9951l`, 2026-11-14)
내 오류(먼저):
- ① 함수 표의 근거를 '119 줄' 로 적었습니다. 119 는 낱말 수이고 행은 `sparc-functions.tsv:1171` 입니다.
- ② 계획 370 의 e4·e5 를 'VBLK 대입 꼴' 로 적었습니다. 보존된 `spe3`·`spe4` 가 결합 대입 꼴(호출은 `else` 안)이고 `spe5` 는 초기화 변형입니다.
- ③ "그 밖은 재배치 칸이거나 밀린 분기 대상" 이라고 적었으나, 인자 설정 차례·`mov`+`cmp` 대 `orcc`·재확장 명령도 실제 차이입니다.
- ④ `__data` 차이를 가설로 적었습니다. 계획 단계에서 직접 해독해 확정했습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 소스·SHA·기준 객체·x86 L1 맞음 | 앞의 `sha256sum`·L1 출력 | ✅ |
| 크기·위치 맞음, 함수 TSV 는 1171 행 | `grep -n '^0xf0047aec'` → 1171 | ✅ 내 오류 ① |
| ENXIO 대상 +0x190 은 `mov %o0,%i0` 다음 공통 `cmp`, `%l0` 재확장 | `_spec_open_side.out` 열람 | ✅ 문구 고침 |
| 인자 차례·`orcc`·재확장도 실제 차이 | `_spec_open_side.out` +0x184–+0x1a4 열람 | ✅ 내 오류 ③ |
| `__data`+0x0 = `spec_open` 포인터, 4 B | 내 python 해독(다른 칸은 같음) | ✅ 내 오류 ④ |
| `s01` 타당, 일곱째 주석 줄 무방 | 설계 | ✅ |
| 계획 370 은 `s01` 을 시험 안 함; `spe3`·`spe4` 는 결합 대입 | `s5p370-spe3`·`spe4` 의 VBLK 블록 열람 | ✅ 내 오류 ② |
| '200 B' 는 함수 크기가 아니라 L1 바이트 차이 수, 함수 376 B | 기록 문구만 봄, 수치는 다시 재지 않음 | ⏭️ 옮기지 않음 |
| 독립 검증 범위·회귀·결론 문구 | 설계 | ✅ |

### 847.5 결과(2026-11-14; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-probe3-847-20261114.json`)
내 오류(먼저):
- ① 계획을 붙이는 스크립트의 맞출 글에서 초안의 굵은 글씨(`**NeXTMach**`)를 빠뜨려 한 번 멈췄습니다. 문서는 바뀌지 않았습니다.
- ② 독립 검증 생성 스크립트를 처음에 파일로 두지 않아, 배치 상수 개수 단정(주석에도 있음)과 `__bss` 없는 객체 처리를 고친 뒤 파일로 다시 만들었습니다.
- 실행·판정에서 새로 찾은 내 오류는 없습니다.
- **도구**: `m5_sparc_probe3.py --plan 847`(`VARIANTS847`, `SV_VBLK`·`SV_FLAT`)를 더했습니다. 시험 `test_m5_sparc_probe3` 6/6(세 기준 파일에 실제 적용, 847 → 845·843·842·836·835 되돌림, `bss_only_ok` 는 845 에만)이 통과했습니다. §835(기본·`--plan 835`)·§836·§842·§843·§845 `compare` 회귀는 도구 SHA 말고 같습니다.
- **run** 6 개(대조 셋 → `controls` 통과 → `s01` 셋): 모두 종료 0 입니다. 백엔드 지문은 앞뒤가 같고 §846 과도 같습니다.
- **판정**: `s01`(`set_blocksize` 를 `if/else` 밖으로)은 **공유 후보(shared candidate)** 입니다.
  - SPARC 객체 L1 은 사유 없는 OBJECT_MATCH 입니다.
  - x86·m68k 객체는 각 대조와 canon·obj_sig 가 같고(`preserved`), stderr 도 같습니다.
- **뜻**: 원본 바이트는 `set_blocksize` 가 `if/else` 밖에 있는 꼴을 세 아키텍처 모두 받아들입니다. SPARC 는 이 꼴만 원본과 같고, x86·m68k 는 두 꼴이 같은 객체를 냅니다. 집계는 07 반영 전이라 그대로입니다(OBJECT_MATCH 166, CODE+BSS_INFERRED 22, 남은 31).
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다(`ebbc1de1…`; 도구 `4987175f…`).
  - 독립 검증 `scratch/p847/verify847.py`(자체 판독, `scratch/p847/gen_verify847.py` 로 만듦) 24 항목이 모두 통과했습니다.
    - 세 기준 파일이 07 본 파일과 같고, 스테이지 파일이 241–247 행만 다르며, 대조 셋이 대조 객체와 같습니다. x86·m68k `s01` 은 대조와 같습니다.
    - SPARC `s01` 은 `__text` 3,284 B(= M2 [0xf0047aec, 0xf00487c0))·`__data` 252 B 이고, `_spec_setattr` 가 0xf0047aec 기준으로 원본 주소에 옵니다. 재배치 값을 대상까지 풀어 `__text`·`__data` 모든 낱말이 원본과 같습니다.
    - 지문이 같고, 07 은 git 상 불변입니다.
- **다음**: 07 반영 꼴은 사용자 결정입니다. 선례(D186·D191·D193·D195)로는 183.34 공통 덮어쓰기입니다(m68k 덮어쓰기에 이 파일은 없음).

## 848. M5-SPARC-31 — D201: `spec_vnodeops.c` 의 `spec_open` VBLK 꼴을 183.34 공통 덮어쓰기에 반영(코딩 전 계획, 2026-11-14; 실기는 컴파일만)

### 848.1 사실(python·열람)
- **D201**(사용자 확정): `07_kernel/v183.34/common/src/bsd/specfs/spec_vnodeops.c` 에 `#if !m68k && !sparc` 표지 꼴로 둡니다. 07 본 트리와 m68k 덮어쓰기(이 파일 없음)는 바꾸지 않습니다.
- **07 본 파일** `07_kernel/src/bsd/specfs/spec_vnodeops.c`(819 줄, SHA `144ad73b…`; PROVENANCE 1013 행 `nextmach`). 바꿀 블록은 241–247 행(VBLK 갈래 7 줄)입니다.
- **§847 `s01`**: 183.34 쪽 글은 `s01` 의 처음 6 줄입니다(일곱째 `/* plan 847 probe */` 는 줄 수 유지용 탐침 표지라 넣지 않음). SPARC `s01` 객체는 L1 사유 없는 OBJECT_MATCH, x86·m68k `s01` 객체는 각 대조와 canon·obj_sig 가 같았습니다(파일째 같음은 아님). 세 `s01` run 의 stderr 는 모두 0 B 입니다.
- **공통 덮어쓰기 규칙**(`common_18334.py`): `PLANS`(822…837), `PROBE`, `COMMON`(14 파일), `M68K`(m68k 사본이 같은 줄을 지닌 5 파일), `wrap()`(`#if` / 07 줄 / `#else` / 183.34 줄 + 꼬리 / `#endif`), `strip()`·`view()`·`view_lines()`. `src/bsd/specfs/` 는 공통 트리에 아직 없습니다.
- **스테이징**:
  - `stage_m68k.py` 는 `EXCEPTS` 의 열쇠를 계획 목록으로 쓰고(`EXCEPTS[837]` 이 마지막), 공통 `.c` 는 `COMMON[rel][2]` 계획부터 넣고 `check_derived(…, COMMON_MARKERS)` 로 검사합니다.
  - `stage_sparc.py` 는 `--plan 846` 이 마지막이고, 관문이 m68k 스테이지를 `stage_m68k.py --plan N` 으로 만들어 견줍니다(§837 `m68k837`).
- **컴파일 줄**: SPARC `m3p815-cc.cmd:465`(`V815__L2_307__spec_vnodeops.o`), m68k `m7p787-cc1.cmd:215`(`M5_spec_vnodeops.o`).
- **집계 기준**: §846 결과 OBJECT_MATCH 166 + CODE+BSS_INFERRED 22 + L1_RESOLVED_MATCH 2, 남은 31. `V815__L2_307__spec_vnodeops.o` 는 NOT_MATCH.

### 848.2 방법
1. **표지 규칙**(`common_18334.py`): `PLANS` 에 848, `PROBE[848] = 847`, `COMMON['src/bsd/specfs/spec_vnodeops.c'] = ('s01', 9, 848)`(감쌈 3 줄 + 183.34 쪽 6 줄). `M68K` 는 그대로입니다. 머리 설명에 848 을 더합니다.
2. **07 파일**(D201 범위): 공통 `spec_vnodeops.c` = 07 본 파일에서 241–247 행을 `wrap(07 의 7 줄, s01 의 6 줄, 's01', 848)` 으로 바꾼 글(감쌈 블록 16 줄 = `#if` 1 + 07 줄 7 + `#else` 1 + 183.34 줄 6 + `#endif` 1; 819 − 7 + 16 = 828 줄, python).
   - 차이 `06_reconstruction/evidence/183.34-common-spec_vnodeops.diff`, `183.34-common.md` 에 행·절.
   - `PROVENANCE.tsv` 1 행(1301 → 1302; 일곱 칸; 둘째 칸 `nextmach+derived`, 셋째 칸에 NeXTMach 저장소·커밋과 07 본 파일 경유(SHA), 넷째 칸 `mk-108.1/specfs/spec_vnodeops.c`, 다섯째 칸 고지는 파일 안·`set_blocksize` 부분은 D024 작성 글, 여섯째 칸 편집 설명과 새 SHA, 일곱째 칸 기록; §837 의 1298 행 꼴), `MODIFICATIONS.md` 1 행(836 → 837), `v183.34/README.md` 공통 파일 15 개. `check_derived` 의 머리 설명에 '감싼 바꿈도 줄 더함으로 검사됨' 을 적습니다.
3. **스테이징 도구**:
   - `stage_m68k.py`: `EXCEPTS[848] = dict(EXCEPTS[837])`, 머리 설명.
   - `stage_sparc.py --plan 848`: 계획 선택 두 곳에서 848 을 846 보다 먼저(비교 스테이지 `m3p846-stage`), 허용 목록, 머리 설명.
     - `precheck_848`: 경로 같음, 다른 파일은 `spec_vnodeops.c` 하나. `strip` = 07 본 파일, `view` = §847 `s01` SPARC 스테이지 파일에서 일곱째 줄(탐침 표지)을 뺀 글. 출처는 공통 덮어쓰기.
     - 관문: 846 관문 24 개 + `sparc846`(846 스테이지 매니페스트 재현) + `m68k848`(m68k 848 스테이지가 `m4p837-stage` 와 경로 같고 다른 파일은 `spec_vnodeops.c` 하나, `view` = §847 `s01` m68k 파일에서 일곱째 줄을 뺀 글, `strip` = `m4p837-stage` 파일, 출처 공통), 모두 26 개.
   - 스테이지 `m3p848-stage`·`m4p848-stage`.
4. **run**: SPARC `m3p848-cc`(`m3p815-cc.cmd:465` 에서 `-o` 의 접두 `V815__` → `V848__`), m68k `m4p848-cc`(`m7p787-cc1.cmd:215` 에서 `M5_` → `M848_`). 백엔드 지문 앞뒤, LOCK, `collect`.
5. **판정**(미리 정함; 새 작은 도구 `10_tools/reconstruction/m5_sparc_specvn.py` 의 `adopt-cmd`·`adopt-compare`):
   - 두 run 의 무결성(`DONE`, `FAILED` 없음, 입력·도구 기대=실제, 준비 스테이지)과 종료 0. stderr 는 0 B 여야 합니다(§847 `s01` 도 0 B; 줄 대응으로 새 경고를 허용하지 않음). 두 run 의 `tools.actual` 이 각 §847 `s01` run 과 같아야 합니다.
   - SPARC 새 객체가 §847 `s01` SPARC 객체와 canon·obj_sig 같음(표지 줄로 STABS 줄이 옮겨 파일째 같음은 요구하지 않음). 객체 L1 은 사유 없는 OBJECT_MATCH.
   - m68k 새 객체가 §847 `s01` m68k 객체와, 그리고 `M5_spec_vnodeops.o` 와 canon·obj_sig 같음.
   - **STABS 줄 대응**(두 아키텍처): 스테이지 줄 → `view_lines` 로 view 줄 `k` → `s01` 파일 줄은 `k < 247` 이면 `k`, 아니면 `k + 1`(`s01` 의 247 행 탐침 표지 때문). STABS 수가 같고, 대응으로 맞는 `n_desc` 말고는 모든 칸이 같아야 합니다. §837 의 Net/2 전용 `line_map` 은 쓰지 않습니다.
   - 매니페스트(계획 848, 사전 검사 참, 출처 공통), 관문 26 개(이름 집합), PROVENANCE·MODIFICATIONS.
   - 재집계(python, 기록에서): §815 행 → 변경 기록 사슬(§841 까지) → 분류 집합(§825 + §846 의 `classification` 으로 `miniMon` 을 더함, §826) → 이번 `spec_vnodeops` 행만 바꿈. OBJECT_MATCH 166 → 167, CODE+BSS_INFERRED 22, L1_RESOLVED_MATCH 2, 남은 31 → 30. §846 기록에는 `object_match.changed` 가 없으므로 그 분류를 따로 적용합니다.
   - 기록 `09_validation/reconstruction/m5-sparc-specvn-adopt-20261114.json`. 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험: 이 파일에서 `wrap`·`strip`(848 문턱 포함)·`view`·`view_lines` 의 합성 대응, `check_derived` 통과, `PROBE` 848, `COMMON_MARKERS` 의 표지 집합 단정(`test_common_18334.py:33`) 갱신, SPARC `overlay_kind` 의 848 전·848 자격. 회귀: §837·§841·§846 `adopt-compare` 가 도구 SHA 칸 말고 같음.
   - 독립 검증 `scratch/p848/verify848.py`: 덮어쓰기를 07 본 파일에서 직접 만들어 같음, strip·view 자체 계산, 스테이지·명령 줄, SPARC 객체의 재배치 값을 풀어 원본과 낱말째(0xf0047aec·0xf010e3c8), m68k 객체 = M5, 재집계.

### 848.3 하지 않는 것
- 07 본 트리·m68k 덮어쓰기 변경, x86 컴파일(07 본 트리 그대로라 관문으로 확인), 링크, 커밋

### 848.4 codex 검토와 재검증(작업 `kdxux6hr9`, 2026-11-14)
내 오류(먼저):
- ① stderr 를 '줄 대응으로 비교' 로 적었습니다. §847 `s01` 세 run 의 stderr 가 0 B 이므로(내 `wc -c`) 0 B 를 요구하게 고쳤습니다.
- ② m68k 새 객체를 `M5` 와만 견주게 적었습니다. §837 선례대로 m68k `s01` 객체와도 견줍니다.
- ③ STABS 줄 대응을 `view_lines` 만으로 적었습니다. `s01` 의 탐침 표지 한 줄 때문에 247 행부터 1 을 더해야 합니다.
- ④ 재집계에서 §846 기록이 `object_match.changed` 가 아니라 `classification` 을 지닌다는 것을 적지 않았습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 848.1 소스·SHA·줄·D201 맞음 | 앞의 `wc -l`·`sha256sum`, `DECISIONS.md:205` | ✅ |
| `s01` 6 줄 + 탐침 표지, 결과·컴파일 줄 맞음 | §847 기록·`verify847` | ✅ "preserved" 를 canon·obj_sig 로 명시 |
| 감쌈 16 줄·표지 9·828 줄·view 818, `check_derived` 통과 | python 819−7+16=828; 구현에서 실제로 돌림 | ✅ |
| `M68K` 그대로, `EXCEPTS[848]` 필요 | `stage_m68k.py` 의 `int(a[1]) in EXCEPTS` 열람 | ✅ |
| 관문 26, `m68k837`·`m68k837_manifest` 유지 | `stage_sparc.py` `cmd_gates` 열람 | ✅ |
| m68k 848 스테이지는 `m4p837-stage` 와 파일 항목으로 비교 | 설계 | ✅ |
| STABS 합성 대응(247 부터 +1) | `s01` 247 행 = 탐침 표지(내 §847 검증) | ✅ 내 오류 ③ |
| stderr 0 B 요구, m68k `s01` 비교, 지문 비교 | 내 `wc -c` 0·0·0 | ✅ 내 오류 ①② |
| 재집계 166/22/2/31 → 167/22/2/30, §846 분류 따로 | 구현에서 python 으로 셈 | ✅ 내 오류 ④ |
| PROVENANCE 칸·시험 항목·회귀 범위 | `PROVENANCE.tsv:1298`·`test_common_18334.py:33` 열람 | ✅ |

### 848.5 결과(2026-11-14; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-specvn-adopt-20261114.json`)
내 오류(먼저):
- ① 합성 시험에 `view_lines` 길이를 818 로 적었습니다. `split` 조각 수(819, 마지막 빈 조각 포함)가 맞아 시험을 고쳤습니다(도구는 그대로).
- ② 독립 검증에서 스테이지 경로에 `src/` 를 두 번 붙여 두 항목이 실패했습니다. 고쳐 다시 돌렸습니다.
- **07 파일**:
  - `07_kernel/v183.34/common/src/bsd/specfs/spec_vnodeops.c`(828 줄, SHA `53afdbb7…`) = 07 본 파일 + `plan 848 (183.34)` 표지 9 줄(241–247 행을 16 줄 감쌈으로)입니다. 차이는 `06_reconstruction/evidence/183.34-common-spec_vnodeops.diff` 입니다.
  - `183.34-common.md` 행·절, `PROVENANCE.tsv` 1302 줄(`nextmach+derived`, 일곱 칸), `MODIFICATIONS.md` 837 줄, `v183.34/README.md`(공통 파일 15 개), `DECISIONS.md` D201 을 고쳤습니다. 07 본 트리는 그대로입니다(`git status` 0).
- **도구**:
  - `common_18334.py`(`PLANS`·`PROBE[848]`·`COMMON`), `stage_m68k.py`(`EXCEPTS[848]`, `check_derived` 설명), `stage_sparc.py --plan 848`(`precheck_848`, `specvn_view_expected`, 관문 `sparc846`·`m68k848`, 선택·허용 목록)를 고쳤습니다.
  - 새 도구 `m5_sparc_specvn.py`(`adopt-cmd`·`adopt-compare`; 합성 STABS 줄 대응 `line_map`, 재집계는 `m5_sparc_minimon` 의 `verdicts_now`·`tally` 에 §846 분류를 더함)를 두었습니다.
  - 시험: `test_common_18334` 13/13(표지 집합에 848, 이 파일의 `check_derived`·`strip`(837·848 문턱)·`view`·`view_lines`), `test_stage_sparc` 10/10(848 전 skip·848 common), `test_m5_sparc_specvn` 1/1(줄 대응), 그 밖의 SPARC 시험이 모두 통과했습니다.
- **스테이지·관문**: `m3p848-stage`(파일 891, 사전 검사 3/3), `m4p848-stage`(파일 1047; `m4p837-stage` 와 경로 같고 다른 파일은 `spec_vnodeops.c` 하나). 관문 26 개가 모두 참입니다.
- **run** `m3p848-cc`·`m4p848-cc`: 둘 다 종료 0, stderr 0 B 입니다. 백엔드 지문은 앞뒤가 같고 §847 과도 같습니다. `tools.actual` 은 §847 `s01` run 과 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`):
  - SPARC 새 객체가 §847 `s01` SPARC 객체와 canon·obj_sig 같고, 객체 L1 은 사유 없는 OBJECT_MATCH 입니다.
  - m68k 새 객체가 §847 `s01` m68k 객체와, 그리고 `M5_spec_vnodeops.o` 와 canon·obj_sig 같습니다.
  - STABS 는 합성 줄 대응으로 맞습니다(SPARC 801 개 중 `n_desc` 다름 349, m68k 826 개 중 366, 다른 칸 차이 없음).
  - 매니페스트·출처·관문 이름 집합·PROVENANCE·MODIFICATIONS 가 맞습니다.
- **집계.** OBJECT_MATCH 166 → **167**(`spec_vnodeops`) + CODE+BSS_INFERRED 22 + L1_RESOLVED_MATCH 2 입니다. 남은 것은 30 입니다(배치 불가 22 · 바이트 차이 8).
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다(`0aa58262…`; 도구 `8add3e31…`).
  - 고친 도구로 §837(`--plan 836 adopt-compare`)·§841·§846 `adopt-compare` 를 다시 돌리면 도구 SHA 칸 말고 같습니다.
  - 독립 검증 `scratch/p848/verify848.py`(`gen_verify848.py` 로 만듦) 21 항목이 모두 통과했습니다.
    - 덮어쓰기를 07 본 파일과 `s01` 에서 직접 만들어 같음, 자체 strip·view, 차이 파일 재생성을 확인했습니다.
    - 두 스테이지의 파일별 해시, 두 명령 줄, stderr 0 B, 지문을 확인했습니다.
    - m68k 새 객체 = `M5`·`s01` 객체(절·바이트·재배치·기호), SPARC 새 객체 = `s01` 객체이고, 재배치 값을 풀어 원본과 낱말째 같습니다.
    - 자체 재집계(변경 기록 9 + §846 분류), 관문 26, PROVENANCE·MODIFICATIONS 를 확인했고, `verify847` 이 지금도 통과합니다.

## 849. M5-SPARC-32 — `xdr_mem` 의 SPARC 정렬 검사 꼴을 원본 바이트로 작성해 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만)

### 849.1 사실(python·열람; `scratch/p849/`)
- **소스**: SPARC·m68k·x86 모두 07 본 파일 `07_kernel/src/bsd/rpc/xdr_mem.c`(162 줄, SHA `ab157376…`; PROVENANCE 413 행 `nextmach`, NeXTMach mk-108.1 그대로)를 컴파일합니다(덮어쓰기 없음). m68k `M5_xdr_mem.o` 는 파일째 같은 커널의 객체입니다.
- **지금 SPARC 객체** `V815__`·`V832__L2_086__xdr_mem_118.o`(같은 SHA `3256ff7d…`; `_xdrmem.out`):
  - 객체 L1 은 `NOT_MATCH` 입니다. 사유는 `__TEXT,__text: fail`(참조 2 다름), `__DATA,__data: fail`(참조 6 다름)입니다.
  - `__text` 484 B, `__data` 32 B 입니다. M2 후보 `sparc-131`(`sparc-objects.tsv:134`)은 [0xf00460e0, 0xf0046324) 580 B 입니다(원본이 96 B 큼, python).
- **원본 [0xf00460e0, 0xf0046324)**(자체 해독 `_orig_xdrmem.out`, 함수 9 개 차례는 07 과 같음):
  - `xdrmem_getlong`(0xf0046114): `x_handy -= 4` 가 0 보다 작으면 FALSE.
    - 그 뒤 `x_private & 3`(`btst 0x3,%o0`) 또는 `lp & 3` 이면 `bcopy(x_private, lp, 4)`, 아니면 `*lp = *(long *)x_private`.
    - 이어 `x_private += 4`, TRUE.
  - `xdrmem_putlong`(0xf0046180): 같은 검사 뒤 `bcopy(lp, x_private, 4)` 또는 `*(long *)x_private = *lp`.
  - `xdrmem_inline`(0xf00462dc): `x_handy >= len` 이면 `x_private & 3` 을 검사해, 정렬이 어긋나면 따로 `clr %i0` 로 0 을 돌려줍니다. 맞으면 `x_handy -= len; buf = x_private; x_private += len`.
  - 그 밖의 함수(`create`·`destroy`·`getbytes`·`putbytes`·`getpos`·`setpos`)는 크기가 객체와 같습니다(python: 함수별 늘어남 `getlong` 36·`putlong` 36·`inline` 24, 합 96 = 580 − 484; 나머지 0).
  - `__data` 32 B 는 ops 표 8 칸입니다(원본 0xf010e150: `getlong`·`putlong`·`getbytes`·`putbytes`·`getpos`·`setpos`·`inline`·`destroy`; 07 37–46 행과 같은 차례; 내 python). 그다음 낱말 0xf010e170 은 다른 객체의 것입니다.
  - SPARC 에서 `ntohl`·`htonl` 은 그대로 값이라 따로 명령이 없습니다.
- **참조 글**: 같은 이름 파일은 NeXTMach `mk-108.1/rpc/xdr_mem.c` 하나뿐이고, 정렬 검사가 없습니다(내 `find`; Darwin 0.1 `kernel`·`Libc` 에는 `xdr_mem.c` 가 없음). 그래서 이 부분은 원본 바이트로 쓴 글(D024)입니다.
- **해석**: m68k·x86 원본은 07 꼴(검사 없음)과 같으므로 이 검사는 SPARC 만의 글입니다(SPARC 는 정렬 안 된 4 바이트 읽기·쓰기를 허용하지 않음; 가설).
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:24`(`-o stage/V815__L2_086__xdr_mem_118.o`). 기준 스테이지 `m3p848-stage` 의 파일은 07 본 파일과 같습니다(`ab157376…`).

### 849.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_xdrmem.py`; §838 `m5_sparc_uname.py` 의 탐침 짜임; 07 변경 없음)
1. **변형**(실행 전 고정; 새 줄과 바꾼 줄에 `/* plan 849 (SPARC) */`):
   - `t01`:
     - 80 행을 `if (((int)xdrs->x_private & 3) || ((int)lp & 3))` / `bcopy(xdrs->x_private, (caddr_t)lp, sizeof(long));` / `else` / 07 의 80 행으로 바꿉니다.
     - 93 행을 같은 검사 / `bcopy((caddr_t)lp, xdrs->x_private, sizeof(long));` / `else` / 07 의 93 행으로 바꿉니다.
     - 156 행 뒤에 `if ((int)xdrs->x_private & 3)` / `return (0);` 를 끼웁니다.
   - `t02`: `t01` 에서 `inline` 만 `if (xdrs->x_handy >= len && ((int)xdrs->x_private & 3) == 0) {` 로(되돌림 길은 `buf` 하나; 원본의 따로 된 `clr` 길과 견주기 위한 대조형).
2. **스테이지** `08_build/runs/tools/m5p849-{t01,t02}/src` = `m3p848-stage` 사본 + `xdr_mem.c` 한 파일만(단정, 매니페스트).
3. **run** `m5p849-sparc-t01`·`m5p849-sparc-t02`: `m3p815-cc.cmd:24` 에서 `-o` 만 `stage/P849_tNN__V815__L2_086__xdr_mem_118.o`. 백엔드 지문 앞뒤, LOCK, `collect`.
4. **판정**(미리 정함):
   - run 무결성(`DONE`, `FAILED` 없음, 입력·도구 기대=실제, 준비 스테이지 = 그 변형의 스테이지, 바뀐 소스는 `xdr_mem.c` 하나), 종료 0, stderr 0 B(대조 `m3p815-cc`·`m3p832-cc` 의 이 명령 stderr 가 0 B; 내 `wc -c`).
   - 지지: 객체 L1 이 사유 없는 OBJECT_MATCH 이고, `__text` 580 B, `__data` 32 B, `__text` 배치 0xf00460e0 입니다.
   - 둘 다 지지되면 바이트가 두 꼴을 가리지 못한 것이므로 07 반영 때 둘을 함께 보고합니다. 하나만 지지되면 그것을 후보로 합니다. 둘 다 지지되지 않으면 두 결과를 남기고, 원인을 본 뒤에 새 변형을 따로 계획합니다(`t01` 이 이른 FALSE 블록 자리만 다르면 그 자리를 겨냥한 변형이 바이트로 정당함).
   - 기준 스테이지 `m3p848-stage` 의 `xdr_mem.c` 의존 머리는 §832 스테이지와 같습니다(codex 가 34 경로를 대조했다고 함; 내 확인은 구현에서 다시 함).
5. **m68k·x86 은 컴파일하지 않습니다.** 이 검사는 SPARC 만의 글이고(위 해석), 07 반영 꼴(SPARC 덮어쓰기)은 사용자 결정입니다.
6. **기록** `09_validation/reconstruction/m5-sparc-xdrmem-20261114.json`. 비교 도구를 두 번 돌려 같아야 합니다. 합성 시험(편집 자리·줄)과 독립 검증 `scratch/p849/verify849.py` 를 둡니다. 독립 검증은 재배치 칸만 가리지 않고 재배치 값을 대상까지 풀어 옵코드·레지스터 비트와 함께 원본과 낱말째 비교하고, 지원하지 않거나 남는 재배치가 있으면 실패로 합니다. `__data` ops 표 8 칸의 대상과 차례, 두 절의 배치, 함수 경계 9 개도 봅니다.

### 849.3 하지 않는 것
- 07 변경, m68k·x86 컴파일, 링크, 다른 남은 객체, 커밋

### 849.4 codex 검토와 재검증(작업 `kilolmn0c`, 2026-11-14)
내 오류(먼저):
- ① 독립 검증에 '`__data` 의 ops 표 9 칸' 으로 적었습니다. 8 칸입니다(내 python: 0xf010e150 부터 8 낱말, 아홉째는 `0x1`).
- ② 처음 초안에 m68k 객체 이름을 `M5_xdr_mem_118.o` 로 적었습니다(실제 `M5_xdr_mem.o`; codex 회신 전 내가 고침).
- ③ stderr 기준을 '다르면 대조와 같음으로' 처럼 열어 두었습니다. 대조가 0 B 라 0 B 로 못박았습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 849.1 메타데이터·NOT_MATCH 사유 맞음 | 앞의 `sha256sum`·L1 출력 | ✅ |
| 세 함수 해독 맞음(이른 FALSE 블록, `bcopy` 인자 차례, `be,a`) | `_orig_xdrmem.out` 열람 | ✅ |
| 늘어남 36+36+24 = 96, 나머지 여섯은 재배치 칸 말고 같음 | 내 python 함수별 크기 | ✅ (명령 단위 같음은 구현에서 객체로 다시 봄) |
| ops 표는 8 칸 | 내 python 0xf010e150 9 낱말 읽기 | ✅ 내 오류 ① |
| `t01` 이 주 후보, 바이트로 정당한 추가 변형은 결과를 보고 따로 | 설계 | ✅ |
| SPARC 만의 글, x86·m68k 컴파일 불필요 | 해석은 m68k·x86 원본 = 07 꼴(이전 기록) | ✅ 공통 글·머리를 바꿀 때 다시 봄 |
| 대조 stderr 0 B(`22.err` 둘) | 내 `wc -c` 0·0 | ✅ 내 오류 ③ |
| 의존 경로 34 개가 832·848 스테이지에서 같음 | 열지 않음 | ⏭️ 구현에서 내가 다시 셈 |
| 독립 검증 강화(재배치 값·대상, 남는 재배치 실패, ops 표, 경계) | 설계 | ✅ |
| 비교 도구가 `expected` 거짓이면 실패로 끝나야 함 | 탐침은 '지지 안 됨' 도 정상 결과라 기록에 남기고 끝냄 | ⚖️ 대신 실행 오류·무결성 단정은 실패로 끝냄 |

### 849.5 결과(2026-11-14; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-xdrmem-20261114.json`)
내 오류(먼저): 이번 절의 실행·판정에서 새로 찾은 내 오류는 없습니다. 계획 단계의 오류 ①–③ 은 849.4 에 적었습니다.
- **도구**: 새 `m5_sparc_xdrmem.py`(`stage`·`cmd`·`compare`)와 시험 `test_m5_sparc_xdrmem` 1/1(07 파일에 실제 적용, 표지 줄을 빼면 07 줄과 같음, 자리 단정)을 두었습니다.
- **확인**: 기준 스테이지 `m3p848-stage` 와 §832 스테이지에서 `xdr_mem.c` 의 의존 경로 33 개가 모두 같습니다(내 python; codex 는 34 라 했으나 `-M` 출력의 `src/` 경로는 33).
- **run** `m5p849-sparc-t01`·`m5p849-sparc-t02`: 둘 다 종료 0, stderr 0 B 입니다. 백엔드 지문은 앞뒤가 같고 §848 과도 같습니다.
- **판정**:
  - **`t01` 지지**: 객체 L1 은 사유 없는 OBJECT_MATCH 이고, `__text` 580 B·`__data` 32 B·배치 0xf00460e0 입니다.
  - `t02` 는 지지되지 않았습니다(`__text` 568 B, `_xdrmem_inline` DIFF 25 B). 곧 원본 `inline` 의 따로 된 `clr %i0` 되돌림 길은 `t01` 의 `return (0)` 꼴과 맞습니다.
- **뜻**: SPARC `xdr_mem` 은 `getlong`·`putlong` 의 정렬 검사와 `bcopy`, `inline` 의 정렬 검사가 더해진 꼴입니다. m68k·x86 원본은 07 꼴이라 SPARC 만의 글입니다. 집계는 07 반영 전이라 그대로입니다(OBJECT_MATCH 167, 남은 30).
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다(`7f944cae…`; 도구 `464eb772…`).
  - 독립 검증 `scratch/p849/verify849.py`(`gen_verify849.py` 로 만듦) 14 항목이 모두 통과했습니다.
    - `t01` 스테이지 파일을 07 본 파일에서 직접 만들어 같음, 두 스테이지가 `xdr_mem.c` 하나만 다름, 명령 줄·종료·stderr·지문을 확인했습니다.
    - `t01` 객체의 절 크기, 함수 시작 9 개가 M2 함수 시작과 같음을 확인했습니다.
    - 재배치 값을 대상까지 풀어 `__text`·`__data` 모든 낱말이 원본과 같고, ops 표 8 칸이 07 차례대로 `t01` 함수 주소를 가리킴을 확인했습니다. `t02` 는 원본과 다릅니다.
- **다음**: 07 반영 꼴은 사용자 결정입니다(SPARC 만의 글이라 선례는 SPARC 덮어쓰기, D190·D194·D197·D198·D200).

## 850. M5-SPARC-33 — D202: `xdr_mem.c` 의 SPARC 정렬 검사를 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-14; 실기는 컴파일만)

### 850.1 사실(python·열람)
- **D202**(사용자 확정): `07_kernel/v183.34/sparc/src/bsd/rpc/xdr_mem.c` = 07 본 파일 + §849 `t01` 의 줄(표지 `plan 850 (SPARC)`). 공통·m68k 덮어쓰기와 07 본 트리는 바꾸지 않습니다.
- **07 본 파일** `07_kernel/src/bsd/rpc/xdr_mem.c`(162 줄, SHA `ab157376…`; PROVENANCE 413 행 `nextmach`, NeXTMach mk-108.1 그대로, 고지는 파일 안).
- **§849 `t01`**: 80 행·93 행을 각 4 줄(검사·`bcopy`·`else`·07 줄을 한 탭 더 들인 줄)로, 156 행 뒤에 2 줄을 끼웠습니다(162 − 2 + 8 + 2 = 170 줄, python).
  - 새 줄 8 개에는 `plan 849 (SPARC)` 꼬리가 있고, 들여쓰기만 바뀐 07 줄 2 개에는 꼬리가 없습니다.
  - SPARC 객체 `P849_t01__…` 는 L1 사유 없는 OBJECT_MATCH 입니다.
- **SPARC 덮어쓰기 트리** `src/bsd/` 에는 `kern`·`net`·`sparc`·`ufs` 가 있고 `rpc` 는 없습니다. `SPARC_C` 는 828·834·839·841·846 의 다섯 파일입니다. `stage_sparc.py` 의 마지막 계획은 848(관문 26)입니다.
- **집계 기준**: §848 결과 OBJECT_MATCH 167 + CODE+BSS_INFERRED 22 + L1_RESOLVED_MATCH 2, 남은 30. `V815__L2_086__xdr_mem_118.o` 는 NOT_MATCH.

### 850.2 방법
1. **07 파일**(D202 범위; 170 줄): `t01` 과 같은 글에, 표지를 `plan 850 (SPARC)` 로 하고 들여쓰기만 바뀐 07 줄 2 개에도 같은 꼬리를 붙입니다(바뀐 줄은 모두 표지가 있게; 표지 줄 10 개).
   - 차이 `06_reconstruction/evidence/sparc-xdr_mem.diff`. `PROVENANCE.tsv` 1 행(1302 → 1303; `nextmach+derived`, `netbuf.c` 1291 행 꼴, 일곱 칸; 셋째 칸에 07 본 파일 경유 SHA, 다섯째 칸에 고지는 파일 안·검사 줄은 D024 작성 글), `MODIFICATIONS.md` 1 행(837 → 838), `v183.34/README.md` 한 문장.
2. **`stage_sparc.py --plan 850`**:
   - `SPARC_C` 에 `'src/bsd/rpc/xdr_mem.c': 850`.
   - `xdrmem_build(main)`(07 본 파일 줄에서 덮어쓰기 글을 정해진 대로 만듦)와 `xdrmem_restore(overlay, main)`(덮어쓰기가 `xdrmem_build(main)` 과 바이트째 같을 때만 07 본 파일을 돌려줌).
   - `precheck_850`: 비교 스테이지 `m3p848-stage`, 경로 같음, 다른 파일은 `xdr_mem.c` 하나. 덮어쓰기 = `xdrmem_build(main)` 의 전체 바이트 단정(되돌림이 07 본 파일과 같음). 850 스테이지 파일에서 줄 끝의 `\t/* plan 850 (SPARC) */` 만, §849 `t01` 파일에서 줄 끝의 `\t/* plan 849 (SPARC) */` 만 뗀 두 글이 공백·들여쓰기 그대로 같음(넓은 주석 제거·정규화 없음). 출처가 SPARC 덮어쓰기.
   - 관문: 848 관문 26 개 + `sparc848`(848 스테이지 매니페스트 재현; `STAGE_848` 상수와 `cmd_gates` 목록의 `((848, STAGE_848),)` 를 `PLAN >= 850` 조건으로 명시해 더함), 모두 27 개. m68k 는 바뀌지 않아 `m68k848` 이 마지막입니다.
   - 계획 선택 두 곳(850 을 848 보다 먼저), 허용 목록, 머리 설명.
   - 스테이지 `m3p850-stage`.
3. **run** `m3p850-cc`: `m3p815-cc.cmd:24` 에서 `-o` 만 `stage/V850__L2_086__xdr_mem_118.o`. 백엔드 지문 앞뒤, LOCK, `collect`.
4. **판정**(미리 정함; `m5_sparc_xdrmem.py` 에 `adopt-cmd`·`adopt-compare`):
   - run 무결성, 종료 0, stderr 0 B, `tools.actual` 이 `m5p849-sparc-t01` 과 같음.
   - 새 객체가 §849 `t01` 객체와 파일째 같음(STABS 포함 전체 바이트; 꼬리 주석만 다르고 줄 수·자리가 같다고 보지만 전처리 결과가 같다고 단정하지 않고 실제 컴파일로 판정). 객체 L1 은 사유 없는 OBJECT_MATCH.
   - 매니페스트(계획 850, 사전 검사 3 개 참, 출처), 관문 27 개(이름 집합), PROVENANCE·MODIFICATIONS.
   - 재집계(python): `m5_sparc_minimon.verdicts_now()`(§841 까지)는 그대로 두고, 이 도구 안에서 §848 기록의 `changed` 를 더 적용합니다(각 항목의 지금 판정이 기록의 이전 값과 같음을 단정). 분류 집합은 §825 `code_bss_inferred` + §846 `classification` 의 `miniMon`, §826 `l1_resolved_match`. 그 뒤 이번 행만 새 L1 판정으로 바꿉니다. 내 사전 계산은 167/22/2/30 이고 기대는 168/22/2/29 입니다. 공용 `verdicts_now()` 를 고치면 §846·§848 기록의 기준이 바뀌므로 고치지 않습니다. 소비한 기록들의 해시를 기록에 남깁니다.
   - 기록 `09_validation/reconstruction/m5-sparc-xdrmem-adopt-20261114.json`. 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험: `xdrmem_restore` 의 누락·중복·자리 어긋남·글 변조·이웃 줄·꼬리 없는 바뀐 줄·추가 표지 거부, `xdrmem_build` 의 앵커 변조 거부, `SPARC_C` 850 문턱, §848 변경을 빠뜨리면 재집계가 다름을 보이는 시험. 회귀: §837·§841·§846·§848 `adopt-compare` 와 §849 `compare`(도구 SHA 칸 말고 같음).
   - `m5_sparc_xdrmem.py` 의 머리 설명(지금 '07 unchanged')도 고칩니다.
   - 독립 검증 `scratch/p850/verify850.py`: 덮어쓰기를 07 본 파일에서 직접 만들어 같음, 꼬리를 뗀 글 = `t01`, 스테이지·명령 줄, 객체 = `t01` 객체, 재배치 값을 풀어 원본과 낱말째, 재집계, 차이 파일 재생성.

### 850.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, m68k·x86 컴파일, 링크, 커밋

### 850.4 codex 검토와 재검증(작업 `k6bajh8bo`, 2026-11-14)
내 오류(먼저):
- ① 초안에 `t01` 을 169 줄로 적었습니다(실제 170 줄; codex 회신 전 내가 python 으로 고침).
- ② 재집계를 '변경 기록 사슬(§848 까지)' 로만 적어, 공용 `verdicts_now()` 가 §841 까지만 적용한다는 점과 그것을 고치면 앞 기록의 기준이 바뀐다는 점을 적지 않았습니다.
- ③ 꼬리 제거 비교의 범위(정확한 꼬리만, 정규화 없음)와 전체 바이트 단정이 따로 필요하다는 것을 적지 않았습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 850.1 소스·탐침 사실(162·170 줄, 표지 8, OBJECT_MATCH) | 내 python(`t01` 170 줄·표지 8) | ✅ |
| 트리·`SPARC_C` 다섯·마지막 848·관문 26·집계 | 앞의 `ls`·열람 | ✅ |
| 바뀐 두 문장은 `t01` 83·99 행, 꼬리 주석으로 줄 유지 | 내 python 83·99 행 출력 | ✅ 전체 바이트 비교 유지 |
| 꼬리 제거는 정확한 꼬리만, 전체 바이트 단정은 따로 | 설계 | ✅ 내 오류 ③ |
| 관문 27, `STAGE_848`·`(848, STAGE_848)` 명시 필요 | `stage_sparc.py` `cmd_gates` 열람(§848 에서 내가 쓴 꼴) | ✅ |
| 집계는 §848 `changed` 를 이 도구 안에서 적용, 공용 함수 불변 | 내 python 재집계 167/22/2/30, 이전 값 단정 통과 | ✅ 내 오류 ② |
| PROVENANCE 열 내용, 1302→1303·837→838 | `PROVENANCE.tsv:1291`·`:413` 열람, 내 줄 수 | ✅ |
| `m5_sparc_xdrmem.py` 머리 설명, 시험 추가, §837·§841·§846 회귀 | 설계 | ✅ |

### 850.5 결과(2026-11-14; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-xdrmem-adopt-20261114.json`)
내 오류(먼저): 이번 절의 실행·판정에서 새로 찾은 내 오류는 없습니다. 계획 단계의 오류 ①–③ 은 850.4 에 적었습니다.
- **07 파일**:
  - `07_kernel/v183.34/sparc/src/bsd/rpc/xdr_mem.c`(170 줄, SHA `d5af26b5…`) = `xdrmem_build(07 본 파일)`, 표지 `plan 850 (SPARC)` 10 줄입니다. 차이는 `06_reconstruction/evidence/sparc-xdr_mem.diff`(35 줄)입니다.
  - `PROVENANCE.tsv` 1303 줄(`nextmach+derived`, 일곱 칸), `MODIFICATIONS.md` 838 줄, `v183.34/README.md` 한 문장, `DECISIONS.md` D202 를 고쳤습니다. 07 본 트리는 그대로입니다(`git status` 0).
- **도구**:
  - `stage_sparc.py --plan 850`: `SPARC_C` 등록, `xdrmem_build`·`xdrmem_restore`·`tail_off`·`precheck_850`, 관문 `sparc848`, 선택·허용 목록, 머리 설명을 고쳤습니다.
  - `m5_sparc_xdrmem.py`: `adopt-cmd`·`adopt-compare`, `verdicts_850`(§848 의 `changed` 를 이전 값 단정과 함께 적용), 머리 설명을 고쳤습니다.
  - 시험: `test_stage_sparc` 11/11(`xdrmem_restore` 의 누락·중복·표지 줄 각각 변조·표지 없는 줄 변조·들여쓴 줄 표지 빠짐·추가 표지·build 앵커 변조·07 변경 거부, 850 문턱), `test_m5_sparc_xdrmem` 2/2(§848 변경을 빼면 OBJECT_MATCH 수가 하나 적음), 그 밖의 SPARC 시험이 모두 통과했습니다.
- **스테이지·관문**: `m3p850-stage`(파일 891, 사전 검사 3/3), 관문 27 개가 모두 참입니다.
- **run** `m3p850-cc`: 종료 0, stderr 0 B 입니다. 백엔드 지문은 앞뒤가 같고 §849 와도 같습니다. `tools.actual` 은 `m5p849-sparc-t01` 과 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`): 새 객체 `V850__L2_086__xdr_mem_118.o` 가 §849 `t01` 객체와 파일째 같고, 객체 L1 은 사유 없는 OBJECT_MATCH 입니다. 매니페스트·출처·관문 이름 집합·PROVENANCE·MODIFICATIONS 가 맞습니다.
- **집계.** OBJECT_MATCH 167 → **168**(`xdr_mem`) + CODE+BSS_INFERRED 22 + L1_RESOLVED_MATCH 2 입니다. 남은 것은 29 입니다(배치 불가 22 · 바이트 차이 7).
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다(`ba86e5e1…`; 도구 `f429933c…`, `stage_sparc.py` `82ae8acb…`).
  - 고친 도구로 §837(`--plan 836 adopt-compare`)·§841·§846·§848 `adopt-compare` 와 §849 `compare` 를 다시 돌리면 도구 SHA 칸 말고 같습니다.
  - 독립 검증 `scratch/p850/verify850.py`(`gen_verify850.py` 로 만듦) 14 항목이 모두 통과했습니다.
    - 덮어쓰기를 07 본 파일에서 직접 만들어 같음, 꼬리를 뗀 글 = `t01`, 차이 파일 재생성, 스테이지·명령 줄·stderr·지문을 확인했습니다.
    - 객체 = `t01` 객체이고, 재배치 값을 풀어 원본과 낱말째 같습니다.
    - 자체 재집계(변경 기록 10 개, §848 포함)와 관문 27·PROVENANCE·MODIFICATIONS 를 확인했고, `verify849` 가 지금도 통과합니다.

## 851. M5-SPARC-34 — `nfs_vnodeops` `nfs_pagein` 의 직접 읽기 갈래가 SPARC 원본에 없음을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만)

### 851.1 사실(python·열람; `scratch/p851/`)
- **소스**: SPARC·m68k·x86 모두 07 본 파일 `07_kernel/src/bsd/nfs/nfs_vnodeops.c`(2,517 줄, SHA `d8708b12…`; PROVENANCE 649 행 `nextmach`, NeXTMach mk-108.1 + 계획 282 등 작성 줄)를 컴파일합니다(덮어쓰기 없음). m68k `M5_nfs_vnodeops.o` 와 x86 은 이 글로 `__text`·`__data` 가 원본과 같습니다(bss 는 참조 추론).
- **지금 SPARC 객체** `V815__`·`V832__L2_357__nfs_vnodeops.o`(같은 SHA `9c13b0f9…`; `_nfsvn.out`):
  - 객체 L1 은 `NOT_MATCH` 입니다. 사유는 `__TEXT,__text: fail`(참조 80 다름·3 미검증), `__DATA,__data: fail`(참조 3 다름), `__DATA,__bss: unverified` 입니다.
  - `__text` 10,820 B · `__data` 822 B · `__bss` 8 B 입니다. M2 후보 `sparc-112`(`sparc-objects.tsv:115`)은 [0xf003ed9c, 0xf004169c) 10,496 B 입니다(객체가 324 B 큼).
- **함수별 크기**(`_sizes.out`, M2 함수 39 개와 객체 함수 39 개를 차례대로): 크기가 다른 것은 `nfs_pagein` 하나입니다(객체 1,436 B, 원본 1,112 B; 차이 324 B = 전체 차이, python). 그 뒤 함수의 DIFF 는 밀린 결과로 봅니다.
- **`nfs_pagein` 호출 차례**(`_pagein_calls.out`): 원본 27 개, 객체 34 개입니다(목록의 마지막 `jmpl` 은 `ret`(원본 0xf00412e4 `81c7e008`)이라 뺌; `breada`·`bread` 는 배치 차례이고 실행에서는 둘 중 하나).
  - `nfs_validate_caches` 까지는 같습니다.
  - 그 뒤 원본은 `jmpl`(read-ahead 용 `VOP_BMAP`) → `breada` → `bread` → `copy_to_phys` → `brelse` → … 입니다.
  - 객체는 그 사이에 07 의 직접 읽기 갈래(2227–2255 행: `VOP_BMAP` 셋, `breadDirect`, `vnReadAhead` 둘)와 2258 행 `incore` 호출을 더 지닙니다.
- **SPARC 원본 기호표**: `_breadDirect`·`_vnReadAhead` 가 없습니다. `_incore`(0xf00249cc)·`_breada`·`_copy_to_phys`·`_nfsslowlink`(0xf013ac10)는 있습니다.
  - 지금 SPARC 객체 가운데 `_breadDirect`·`_vnReadAhead` 를 정의하는 것은 `vfs_bio`, 부르는 것은 `ufs_vnodeops`·`nfs_vnodeops` 입니다. `vfs_bio`·`ufs_vnodeops` 는 배치 불가 22 객체에 들어 있습니다.
  - 해석(가설): 이 SPARC `nfs_pagein` 에는 직접 읽기 갈래가 없습니다. 기호 부재만으로 커널 전체에 직접 읽기가 없다고 확정하지 않고, `vfs_bio`·`ufs_vnodeops` 는 따로 합니다.
- **NeXTMach** `mk-108.1/nfs/nfs_vnodeops.c` 는 `breadDirect` 갈래를 조건 없이 지니고, 버퍼 캐시 갈래 안에서 `incore` 이면 `nfs_validate_caches` 를 부릅니다. 07 은 계획 282 에서 x86 바이트로 `nfs_validate_caches` 를 앞으로 옮기고 `incore` 의 몸을 비웠습니다(2258–2262 행).
- **`nfsslowlink`**: 2098 행 `int nfsslowlink;`(정의, 계획 282·400)와 2231 행(직접 읽기 갈래 안)에서 쓰입니다. 정의는 그대로 둡니다(원본에 `_nfsslowlink` 가 있음).
- **함께 남는 차이 `_rwvp`**(`_nfsvn.out`): 486 행 `if (vp->vm_info->vnode_size < rp->r_size)` 에서 객체는 `cmp %o0,%o1; bcs,a`, 원본은 `cmp %o1,%o0; bgu,a` 입니다(바이트 3). `nfs_pagein` 편집으로 풀리지 않는 별개 차이입니다.
- **`__data` 참조 3 다름**: vnode ops 표의 `nfs_pageout`·`nfs_nlinks`·`nfs_devblocksize` 포인터(원본 0xf010d644·0xf010d648·0xf010d64c)로, 객체 쪽이 324 B 큽니다(codex 해독; 탐침 객체에서 내가 다시 봄). 앞 함수들의 'DIFF 0 B' 는 이 `__data` 실패가 함수 판정에 옮은 것입니다.
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:511`. 기준 스테이지 `m3p850-stage` 의 파일은 07 본 파일과 같습니다(`d8708b12…`).

### 851.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_nfspagein.py`; §849 `m5_sparc_xdrmem.py` 의 탐침 짜임; 07 변경 없음)
1. **변형**(실행 전 고정; 새 줄과 바꾼 줄에 `/* plan 851 (SPARC) */`):
   - `n01`: 2226 행 `error = 0;` 은 그대로 두고, 2227–2284 행(두 갈래 전체)을 버퍼 캐시 갈래의 몸만으로 바꿉니다. 바꾼 몸은 07 의 2263–2283 행을 한 단계 덜 들인 것이고, `incore` 블록(2258–2262 행)은 넣지 않습니다.
   - `n02`: `n01` 에 07 의 `incore` 블록(빈 몸)을 앞에 그대로 둡니다(원본에 `incore` 호출이 없음을 객체로 확인하는 음성 대조형; 지지되지 않을 것으로 봄).
   - `n03`: `n01` + 486 행을 `if (rp->r_size > vp->vm_info->vnode_size)` 로(비교 차례만; `_rwvp` 를 SPARC 에서 함께 시험. 공유 여부는 뒤에 세 아키텍처로 따로 봄).
   - 두 갈래 밖의 `nfs_pagein` 줄(`NFS_PAGEREQ`, `nfs_validate_caches` 자리, `error = 0`, `rp->r_lastr = lbn`)은 그대로 둡니다(codex 해독: 원본에 모두 있음; 내 호출 차례와 맞음).
2. **스테이지** `08_build/runs/tools/m5p851-{n01,n02,n03}` = `m3p850-stage` 사본 + `nfs_vnodeops.c` 한 파일만(단정, 매니페스트). 기준 스테이지의 이 파일 의존 머리가 §832 스테이지와 같음을 python 으로 다시 셉니다.
3. **run** `m5p851-sparc-n01`·`n02`·`n03`: `m3p815-cc.cmd:511` 에서 `-o` 만 `stage/P851_nNN__V815__L2_357__nfs_vnodeops.o`. 백엔드 지문 앞뒤, LOCK, `collect`.
4. **판정**(미리 정함):
   - run 무결성, 종료 0. stderr 는 대조(`m3p815-cc` 명령 436 의 `436.err`, 1,846 B)와 바이트째 같아야 합니다(대조의 경고 줄 번호는 모두 1840 이하로 편집 구간 앞; 내 `grep`).
   - `n01`·`n02` 의 판정은 `nfs_pagein` 자체입니다. 지지: `__text` 10,496 B, 배치 0xf003ed9c, `func_report` 의 `nfs_pagein` 이 `same`(크기·바이트·참조), `__data` 의 ops 표 포인터 차이가 없어짐. 남은 객체 사유가 `_rwvp` 의 알려진 차이와 bss 미검증뿐인지 적습니다.
   - `n03` 의 판정은 객체 전체입니다. 지지: 객체 L1 이 사유 없는 OBJECT_MATCH, 또는 사유가 정확히 `__DATA,__bss: unverified` 이고 DIFF 함수가 없음(`text_data_ok`, OBJECT_MATCH 와 따로 적음).
   - 백엔드 지문이 대조 run 과 같아야 합니다.
5. **m68k·x86 은 컴파일하지 않습니다.** 두 원본은 직접 읽기 갈래를 지닌 07 꼴과 같아, 이 변경은 SPARC 만의 글입니다(해석). 07 반영 꼴은 사용자 결정입니다.
6. **기록** `09_validation/reconstruction/m5-sparc-nfspagein-20261114.json`. 비교 도구를 두 번 돌려 같아야 합니다. 합성 시험(편집 자리·줄, `nfs_pagein`·486 행 밖 불변)과 독립 검증 `scratch/p851/verify851.py` 를 둡니다. 독립 검증은 재배치 값을 대상까지 풀어(PAIR 를 짝으로, 비재배치 비트 포함) 원본과 낱말째 비교하고, `__data` 는 원본 0xf010d5c8 부터, bss 참조는 시작 하나로 모이는지 봅니다.

### 851.3 하지 않는 것
- 07 변경, `vfs_bio`·`ufs_vnodeops`, m68k·x86 컴파일, 링크, 커밋

### 851.4 codex 검토와 재검증(작업 `kvl67brwe`, 2026-11-14)
내 오류(먼저):
- ① 호출 수를 28·35 로 적었습니다. 마지막 `jmpl` 은 `ret` 이라 27·34 입니다(내 확인: 원본 0xf00412e4 = `81c7e008`).
- ② 판정을 '객체 전체 OBJECT_MATCH 또는 bss 만' 으로 적었습니다. `_rwvp` 의 별개 차이(486 행 비교 차례) 때문에 `nfs_pagein` 만 고친 변형은 그 조건을 만족할 수 없습니다. `n01`·`n02` 는 `nfs_pagein` 판정으로, 객체 전체는 `n03` 으로 나눴습니다.
- ③ stderr 를 줄 대응으로 비교하게 적었으나, 경고가 모두 편집 구간 앞(최대 1840 행)이라 바이트째 같아야 합니다.
- ④ 기호 부재에서 '커널 전체에 직접 읽기가 없다' 로 넘어가는 문장을 이 함수로 좁혔습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 크기·SHA·L1 수치 맞음 | 앞의 `_sizes.out`·`sha256sum` | ✅ |
| 호출 수 27·34(`ret` 을 셈) | 원본 0xf00412e4 읽기 → `81c7e008` | ✅ 내 오류 ① |
| `error = 0`·`r_lastr = lbn`·`validate_caches` 자리 원본에 있음 | 내 호출 차례(`_pagein_calls.out`)와 맞음; 낱말 주소는 열지 않음 | ⚖️ 그 줄들을 그대로 둠 |
| `NFS_PAGEREQ` 자리 유지, 그 밖 흐름 차이 없음 | 설계 | ⚖️ 탐침으로 확인 |
| `nfsslowlink` read-ahead 는 다른 곳에도 없음, 정의 유지 | 원본 기호표에 `_nfsslowlink` 있음(내 python) | ✅ |
| 기호 부재로 커널 전체 단정 불가 | 논리 | ✅ 내 오류 ④ |
| 324 B 는 삭제와 코드 생성 변화의 합(예측) | 탐침으로 확인 | ⏭️ 수치 옮기지 않음 |
| `__data` 3 다름 = ops 표 뒤 포인터 셋, 앞 함수 DIFF 0 B 는 전파 | 탐침 객체에서 다시 봄 | ⚖️ 계획에 'codex 해독' 으로 적음 |
| `_rwvp` 486 행 비교 차례는 별개 차이 | `_nfsvn.out` 의 +0x568·+0x56c 열람, 07 486 행 열람 | ✅ 내 오류 ② → `n03` |
| stderr 는 그대로 같아야 함 | `436.err` 줄 번호 최대 1840(내 `grep`) | ✅ 내 오류 ③ |
| 의존 154 개·지문 같음, 판정 범위 문구 | 구현에서 내가 다시 셈 | ⏭️ |

### 851.5 결과(2026-11-14; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-nfspagein-20261114.json`)
내 오류(먼저):
- ① 합성 시험 둘을 잘못 적었습니다. 표지 주석 자체에 `breadDirect` 낱말이 있고, 파일의 다른 함수에도 `incore(` 가 있습니다. 시험 기대를 고쳤습니다(도구는 그대로).
- 실행·판정에서 새로 찾은 내 오류는 없습니다. 계획 단계의 오류 ①–④ 는 851.4 에 적었습니다.
- **확인**: `m3p850-stage` 와 §832 스테이지에서 `nfs_vnodeops.c` 의 의존 경로 154 개가 모두 같습니다(내 python).
- **도구**: 새 `m5_sparc_nfspagein.py`(`stage`·`cmd`·`compare`)와 시험 `test_m5_sparc_nfspagein` 1/1(07 파일에 실제 적용, 편집 구간 밖 불변, 본문은 07 2263–2283 행을 한 단계 덜 들인 것, `n02`·`n03` 의 차이)을 두었습니다.
- **run** `m5p851-sparc-n01`·`n02`·`n03`: 모두 종료 0 이고, stderr 는 대조 `436.err` 와 바이트째 같습니다. 백엔드 지문은 앞뒤가 같고 §850 과도 같습니다. `tools.actual` 은 대조 run 과 같습니다.
- **판정**:
  - **`n01` 지지**: `__text` 10,496 B·배치 0xf003ed9c 이고, `nfs_pagein` 이 원본과 같으며, `__data` 의 ops 표 차이가 사라졌습니다. 남은 객체 사유는 `_rwvp` 의 3 B(486 행 비교 차례)와 bss 미검증뿐입니다.
  - `n02`(빈 `incore` 블록을 남김)는 지지되지 않았습니다(`__text` 10,508 B). 곧 원본에는 `incore` 호출이 없습니다.
  - **`n03`**(`n01` + 486 행 `rp->r_size > vp->vm_info->vnode_size`)은 객체 L1 사유가 `__DATA,__bss: unverified` 하나뿐입니다(`text_data_ok`, OBJECT_MATCH 아님).
- **뜻**:
  - SPARC `nfs_pagein` 은 직접 읽기 갈래(`breadDirect`·`vnReadAhead`·`nfsslowlink` 의 read-ahead)와 `incore` 호출이 없는 버퍼 캐시 꼴입니다. m68k·x86 원본은 그 갈래가 있는 07 꼴이라 SPARC 만의 글입니다.
  - `_rwvp` 의 비교 차례는 따로 세 아키텍처로 봐야 공통·SPARC 만을 가립니다.
  - 집계는 그대로입니다(OBJECT_MATCH 168, 남은 29).
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다(`830d6436…`; 도구 `1984c992…`).
  - 독립 검증 `scratch/p851/verify851.py`(`gen_verify851.py` 로 만듦) 18 항목이 모두 통과했습니다.
    - 세 스테이지 파일을 07 본 파일에서 직접 만들어 같음, 명령 줄·stderr·지문을 확인했습니다.
    - `n03` 의 `__text`·`__data` 모든 낱말이 재배치 값을 풀어 원본과 같고, bss 참조 시작이 0xf012f524 하나로 모입니다.
    - `n01` 은 `_rwvp` 안 두 낱말(+0x568·+0x56c)만 다르고, `n02` 는 원본과 다릅니다.
- **다음**:
  - `_rwvp` 486 행 비교 차례의 세 아키텍처 탐침(공통 후보인지)을 합니다.
  - 그 뒤 07 반영 꼴을 사용자 결정으로 정하고, 반영 절에서 bss 를 §825 방식으로 판정합니다.

## 852. M5-SPARC-35 — `nfs_vnodeops` `rwvp` 486 행 비교 차례를 세 아키텍처 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만)

### 852.1 사실(python·열람)
- **§851**:
  - `n01`(`nfs_pagein` 만 고침)에서 남은 SPARC 차이는 `_rwvp` 의 두 낱말(+0x568 `cmp %o0,%o1` / +0x56c `bcs,a`, 원본 `cmp %o1,%o0` / `bgu,a`)입니다.
  - `n03`(+ 486 행 `if (rp->r_size > vp->vm_info->vnode_size)`)에서 그 차이가 없어졌습니다.
- **소스**: 486 행 `\t\t\t\tif (vp->vm_info->vnode_size < rp->r_size)` 는 파일에 하나뿐입니다. 이 행은 계획 282 의 x86 작성 줄입니다(485 행 주석 'keep the mapped size in step (original 0x1316b7)').
  - 세 기준 스테이지(SPARC `m3p850-stage`, m68k `m4p848-stage`, x86 `s6ln-g1a/src`)의 파일은 모두 07 본 파일과 같습니다(`d8708b12…`).
- **대조 객체**:
  - SPARC `08_build/runs/m3p832-cc/out/V832__L2_357__nfs_vnodeops.o`.
  - m68k `m7p787-cc1/out/M5_nfs_vnodeops.o`.
  - x86 `s6ln-g1a/out/L2_357__nfs_vnodeops.o`. 이 x86 대조의 L1 사유는 `__DATA,__bss: unverified` 하나입니다(내 python).
- **컴파일 줄**: SPARC `m3p815-cc.cmd:511`, m68k `m7p787-cc1.cmd:192`, x86 `s6ln-g1a/run.cmd:587`.

### 852.2 방법(`m5_sparc_probe3.py --plan 852`; 07 변경 없음)
1. **`CONF[852]`**: 원본 `src/bsd/nfs/nfs_vnodeops.c`, run `m5p852`, 접두 `p852`, 대조 `r00`, 기준 위 셋, SPARC 대조 위 경로, `bss_only_ok`(x86 대조 관문·x86 `kept-bss`; §845 와 같음).
   - 새 칸 `sparc_fn = '_rwvp'`(852 에만): SPARC 지지를 객체 전체가 아니라 그 함수 자체의 차이 수로 판정합니다. `_rwvp` 는 자기 차이가 없어져도 `__data` 실패를 물려받아 L1 상태가 DIFF 로 남을 수 있기 때문입니다(codex 지적; §851 `n01`·`n02` 기록의 `_rwvp` 는 `DIFF 3 B·참조 0`).
     - 지지 조건: 대조 L1 의 `_rwvp` 가 바이트 차이 3 이고, 변형 L1 의 `_rwvp` 가 없거나 바이트 0·참조 0 입니다.
     - 그리고 그 밖의 함수 항목(이름·상태·바이트·참조)이 대조와 모두 같고, 객체 사유도 대조와 같아야 합니다(다른 함수의 악화를 막음).
   - `bss_only_ok` 는 845·852 에 켭니다. 852 의 결론은 x86 `kept-bss` 를 `kept` 로 읽어 `conclude` 에 넣습니다(x86 대조 자체가 bss 만 미검증). 전역 도우미는 바꾸지 않습니다.
2. **변형**(실행 전 고정): `r00` 대조, `r01` 486 행을 `\t\t\t\tif (rp->r_size > vp->vm_info->vnode_size)` 로.
3. **run** `m5p852-{sparc,m68k,x86}-r0N` 6 개. 대조 셋 → `--plan 852 controls` 통과 → 변형 셋.
4. **판정**: x86 은 `preserved` 또는 `kept`·`kept-bss`, m68k 는 canon·obj_sig `preserved` 일 때 공유 후보입니다(`conclude`). x86 이나 m68k 가 바뀌면 결론은 `SPARC only (…)` 입니다. x86 보존을 미리 예상하지 않습니다(x86 원본은 메모리 피연산자 `cmp`+`jae`, m68k 는 `cmp.l`+`bls` 라 codex 가 읽었으나 나는 열지 않음). stderr 는 각 대조와 같아야 합니다.
5. **기록** `09_validation/reconstruction/m5-sparc-probe3-852-20261114.json`. 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험: 세 기준 파일에 실제 적용; `sparc_fn` 은 852 에만, `bss_only_ok` 는 845·852 에만 켜짐; 852 → 847·845·843·842·836·835 되돌림; `sparc_fn` 판정 함수가 `__data` 실패를 물려받은 DIFF 0 B 를 지지로, 대상 없음·배치 실패·다른 함수 악화·자기 차이 남음을 비지지로 판정함.
   - §835(기본·`--plan 835`)·§836·§842·§843·§845·§847 `compare` 회귀(도구 SHA 말고 같음).
   - 독립 검증 `scratch/p852/verify852.py`(스테이지 줄, 대조, x86·m68k 의 실제 결과와 기록의 일관성, SPARC `_rwvp` [0x264, 0x644) 낱말이 원본 [0xf003f000, 0xf003f3e0) 과 재배치 값을 풀어 같음).
6. 07 반영(§851 의 `nfs_pagein` 과 함께)은 결과를 보고 사용자 결정으로 합니다.

### 852.3 하지 않는 것
- 07 변경, 링크, 다른 남은 객체, 커밋

### 852.4 codex 검토와 재검증(작업 `kngi10u7r`, 2026-11-14)
내 오류(먼저):
- ① SPARC 지지를 '`_rwvp` 가 DIFF 가 아님' 으로 적었습니다. `_rwvp` 는 `__data` 실패를 물려받아 자기 차이가 없어도 DIFF 로 남을 수 있어 그 조건은 성립하지 않습니다. 자기 바이트·참조 차이로 고쳤습니다.
- ② 다른 함수는 'DIFF 이름 집합이 같음' 만 보게 적어 악화를 놓칠 수 있었습니다. 항목 전체가 같아야 하게 고쳤습니다.
- ③ '`bss_only_ok` 가 852 에만' 으로 적었습니다. 845·852 에 켜지고, 852 에만 켜지는 것은 `sparc_fn` 입니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| `_rwvp` 는 `__data` 실패를 물려받아 DIFF 로 남음 | §851 기록의 `_rwvp` 항목 `DIFF 3 B·참조 0`(내 python); 물려받음의 구현은 열지 않음 | ✅ 내 오류 ① (자기 차이로 판정하면 어느 쪽이든 맞음) |
| 다른 함수 악화 검사, 상세 L1 보존 | 설계 | ✅ 내 오류 ② |
| `_rwvp` 배치 맞음, 함수 기준 +0x304·+0x308 | §851 독립 검증의 `_rwvp` 범위 판정 | ✅ |
| 852.1 사실 맞음 | 앞의 `sha256sum`·`grep -n`·L1 | ✅ |
| x86 보존을 예상하지 말 것 | 설계 | ✅ |
| x86·m68k 원본의 비교 바이트(`cmp`+`jae`, `cmp.l`+`bls`) | 열지 않음 | ⏭️ 옮기지 않음(탐침 결과로 판정) |
| `kept-bss` 는 `conclude` 에서 따로 처리해야 함, `bss_only_ok` 범위 | `m5_sparc_probe3.py` `conclusion_text_data` 경로 열람 | ✅ 내 오류 ③ |
| 합성 시험·독립 검증 항목 추가 | 설계 | ✅ |

### 852.5 결과(2026-11-14; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-probe3-852-20261114.json`)
내 오류(먼저): 독립 검증의 재배치 풀이가 원본에 없는 기호(`_breadDirect`)에서 멈췄습니다. 그런 참조는 차이로 적도록 고쳐 다시 돌렸습니다. 계획 단계의 오류 ①–③ 은 852.4 에 적었습니다.
- **도구**:
  - `m5_sparc_probe3.py --plan 852`: `VARIANTS852`, `fn_fixed()`, `CONF[852]` 의 `sparc_fn`·`bss_only_ok` 를 더했습니다.
  - 시험 `test_m5_sparc_probe3` 7/7 이 통과했습니다. `fn_fixed` 는 물려받은 DIFF 0 B 를 지지로, 자기 차이 남음·참조 차이·다른 함수 악화·사유 바뀜·대조에 고칠 것 없음을 비지지로 판정합니다. 852 → 앞 계획 되돌림도 시험합니다.
  - §835(기본·`--plan 835`)·§836·§842·§843·§845·§847 `compare` 회귀는 도구 SHA 말고 같습니다.
- **run** 6 개(대조 셋 → `controls` 통과 → `r01` 셋): 모두 종료 0, stderr 는 각 대조와 같습니다. 백엔드 지문은 §851 과 같습니다.
- **판정**: `r01`(486 행 `rp->r_size > vp->vm_info->vnode_size`)은 **공유 후보**입니다.
  - SPARC `_rwvp` 의 자기 차이가 3 B → 0 B·참조 0 이 됩니다(`fn_fixed`; 상태는 `__data` 실패를 물려받아 DIFF). 다른 함수 항목과 객체 사유는 대조와 같습니다.
  - x86(`preserved`)·m68k(`preserved`) 객체는 대조와 같습니다.
- **뜻**: 486 행 비교 차례는 세 아키텍처 원본과 어긋나지 않는 183.34 꼴 후보입니다. `nfs_pagein`(§851, SPARC 만)과 합치면 SPARC 객체는 bss 만 미검증이 됩니다(§851 `n03`). 집계는 그대로입니다(OBJECT_MATCH 168, 남은 29).
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다(`c8345310…`; 도구 `3d4598c1…`).
  - 독립 검증 `scratch/p852/verify852.py`(`gen_verify852.py` 로 만듦) 19 항목이 모두 통과했습니다.
    - 스테이지 줄과 대조 셋을 확인했고, x86·m68k `r01` 객체가 대조와 같고 기록·결론과 맞음을 확인했습니다.
    - SPARC `_rwvp` [0x264, 0x644) 에서 대조는 +0x568·+0x56c 두 낱말이 다르고, `r01` 은 재배치 값을 풀어 다른 낱말이 없으며, 그 밖의 다른 낱말은 대조와 같습니다.
- **다음**: §851 의 `nfs_pagein`(SPARC 만)과 이 486 행(공유 후보)을 07 에 넣는 꼴은 사용자 결정입니다.

## 853. M5-SPARC-36 — D203: `nfs_vnodeops.c` 의 SPARC 꼴(§851 `n03`)을 SPARC 덮어쓰기로 07 에 반영하고 `__bss` 자리를 판정(코딩 전 계획, 2026-11-14; 실기는 컴파일만)

### 853.1 사실(python·열람)
- **D203**(사용자 확정): `07_kernel/v183.34/sparc/src/bsd/nfs/nfs_vnodeops.c` = 07 본 파일 + §851 `n03` 의 두 곳. 공통 덮어쓰기는 만들지 않습니다. 07 본 트리·공통·m68k 덮어쓰기는 바꾸지 않습니다.
- **07 본 파일** `07_kernel/src/bsd/nfs/nfs_vnodeops.c`(2,517 줄, SHA `d8708b12…`; PROVENANCE 649 행 `nextmach`, 고지는 파일 안).
- **§851 `n03` 스테이지 파일**:
  - 486 행이 `\t\t\t\tif (rp->r_size > vp->vm_info->vnode_size)\t/* plan 851 (SPARC) */` 입니다.
  - 07 기준 2227–2284 행(58 줄)이 표지 주석 한 줄 + 07 2263–2283 행을 한 단계 덜 들인 21 줄(비지 않은 줄 18, 빈 줄 3)로 바뀌었습니다. `n03` 에서는 2227–2248 행입니다(줄 수 2517 − 58 + 22 = 2481; 내 python).
  - 객체 `P851_n03__…` 는 L1 사유가 `__DATA,__bss: unverified` 하나(`text_data_ok`)입니다. §851 독립 검증에서 `__text`·`__data` 가 재배치 값을 풀어 원본과 같았고, bss 참조가 0xf012f524 로 모였습니다.
- **bss**: 객체 `__bss` 8 B 입니다. 후보 [0xf012f524, 0xf012f52c) 는 §825 후보 `nfs_vfsops` [0xf012f4f0, 0xf012f524) 의 끝과 `pmap_kgetport` [0xf012f52c, 0xf012f556) 의 시작에 맞닿고 겹치지 않습니다(python). §846 `miniMon` 후보 [0xf012f69c, 0xf012f91c) 와도 떨어져 있습니다.
- **SPARC 덮어쓰기 트리** `src/bsd/` 에는 `kern`·`net`·`rpc`·`sparc`·`ufs` 가 있고 `nfs` 는 없습니다. `SPARC_C` 는 828·834·839·841·846·850 의 여섯 파일이고, `stage_sparc.py` 의 마지막 계획은 850(관문 27)입니다.
- **집계 기준**: §850 결과 OBJECT_MATCH 168 + CODE+BSS_INFERRED 22 + L1_RESOLVED_MATCH 2, 남은 29. `V815__L2_357__nfs_vnodeops.o` 는 NOT_MATCH.

### 853.2 방법
1. **07 파일**(D203 범위; `n03` 과 같은 줄 수):
   - 486 행 → `\t\t\t\tif (rp->r_size > vp->vm_info->vnode_size)\t/* plan 853 (SPARC) */`.
   - 2227 행 자리 → `\t\t/* plan 853 (SPARC): the buffer-cache read only, no breadDirect branch (plan 851) */`.
   - 들인 몸 21 줄 가운데 비지 않은 18 줄에는 꼬리 `\t/* plan 853 (SPARC) */` 를 붙입니다(바뀐 줄은 모두 표지; §850 선례; 표지 줄 모두 20). 빈 줄·공백만 있는 줄은 `n03` 과 같게 둡니다. 다시 들였다고 물려받은 몸의 글이 새로 쓴 글이 되지는 않습니다(PROVENANCE 에 그렇게 적음).
   - 차이 `06_reconstruction/evidence/sparc-nfs_vnodeops.diff`. `PROVENANCE.tsv` 1 행(1303 → 1304; `nextmach+derived`, 일곱 칸, 셋째 칸에 07 본 파일 경유 SHA, 다섯째 칸에 고지는 파일 안·이 줄들은 원본 바이트로 쓴 글 D024), `MODIFICATIONS.md` 1 행(838 → 839), `v183.34/README.md` 한 문장.
2. **`stage_sparc.py --plan 853`**:
   - `SPARC_C` 에 `'src/bsd/nfs/nfs_vnodeops.c': 853`.
   - `nfsvn_build(main)`·`nfsvn_restore(overlay, main)`(덮어쓰기 = build 의 전체 바이트 단정).
   - `precheck_853`: 비교 스테이지 `m3p850-stage`, 경로 같음, 다른 파일은 `nfs_vnodeops.c` 하나, build 단정. 853 스테이지 파일에서 정확한 `\t/* plan 853 (SPARC) */` 꼬리만 떼고 2227 행 표지 주석을 `n03` 의 주석으로 바꾼 글이, `n03` 파일에서 `\t/* plan 851 (SPARC) */` 꼬리만 뗀 글과 같음. 출처가 SPARC 덮어쓰기.
   - 관문: 850 관문 27 개 + `sparc850`, 모두 28 개(`STAGE_850`, `cmd_gates` 의 `((850, STAGE_850),)` 를 `PLAN >= 853` 으로 명시).
   - 선택 두 곳, 허용 목록, 머리 설명. 스테이지 `m3p853-stage`.
3. **run** `m3p853-cc`: `m3p815-cc.cmd:511` 에서 `-o` 만 `stage/V853__L2_357__nfs_vnodeops.o`. 백엔드 지문 앞뒤, LOCK, `collect`.
4. **판정**(미리 정함; 새 작은 도구 `10_tools/reconstruction/m5_sparc_nfsvn.py` 의 `adopt-cmd`·`adopt-compare`):
   - run 무결성, 종료 0, stderr 가 `m5p851-sparc-n03` stderr 와 바이트째 같음(= 대조 `436.err`), `tools.actual` 이 `n03` run 과 같음.
   - 새 객체가 `n03` 객체와 파일째 같음(STABS 포함; 주석만 다르고 줄 수·자리가 같다고 보나 실제 컴파일로 판정). 객체 L1 은 `NOT_MATCH`, 사유가 정확히 `['__DATA,__bss: unverified']`, DIFF 함수 없음.
   - **bss**: §846 과 같이 `zerofill_sparc.analyse()` 를 바꾸지 않고 부릅니다(`no_known_overlap` 은 쓰지 않음). 내 사전 실행(`n03` 객체): 참조 18 개(HI22 6·LO10 12), 검사 7 개 참, 음성 검사 잡힘, `split_single` 거짓, `reference-inferred`. 후보가 §825 의 21 후보와 §846 `miniMon` 후보(16 진 글을 정수로 바꿔) 모두와 겹치지 않음(반열린, 닿음 통과)을 따로 봅니다. `split_single()`·`conclude()` 로 `reference-inferred` 또는 D188 조건의 `reference-inferred-single` 이면 **CODE+BSS_INFERRED** 입니다(L1 판정은 NOT_MATCH 로 그대로 적음).
   - 매니페스트(계획 853, 사전 검사 3 개 참, 출처), 관문 28 개(이름 집합 = §850 의 이름 + `sparc850`), PROVENANCE·MODIFICATIONS.
   - **재집계**(python): `m5_sparc_minimon.verdicts_now()`(§841 까지)에 §848·§850 기록의 `changed` 를 이전 값 단정과 함께 더합니다. 분류 집합은 §825 `code_bss_inferred` + §846 `miniMon` + 이번 객체, §826 은 따로. 168/22/2/29 → 168/23/2/28.
   - 기록 `09_validation/reconstruction/m5-sparc-nfsvn-adopt-20261114.json`. 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험(`test_stage_sparc`·`test_m5_sparc_nfsvn`): `nfsvn_restore` 의 누락·중복·표지 줄 변조·꼬리 빠짐·표지 옮김·표지 없는 줄 변조·추가 표지·build 앵커 변조·07 변경 거부, `SPARC_C` 853 문턱, 겹침 검사(`miniMon` 하나와만 겹치는 경우 포함), 재집계(§848·§850 변경을 빼거나 두 번 적용하면 거부·다름).
   - 회귀: §837·§841·§846·§848·§850 `adopt-compare`, §851 `compare`(도구 SHA 칸 말고 같음).
   - 기록에 소비한 기록·도구 해시와 한계(진단 분류, 원본 표기 증명 아님)를 남깁니다. 새 도구 머리 설명과 `m5_sparc_nfspagein.py` 의 '07 unchanged' 문구를 고칩니다.
   - 독립 검증 `scratch/p853/verify853.py`: 덮어쓰기를 07 본 파일에서 직접 만들어 같음, 꼬리 뗀 글 = `n03`, 차이 파일 재생성, 스테이지·명령 줄·stderr·지문, 객체 = `n03` 객체, 재배치 값을 풀어 원본과 낱말째, bss 시작 하나로 모임·원본 `__bss` 안·기호 없음·22 후보와 겹침 없음, 자체 재집계.

### 853.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, m68k·x86 컴파일, `vfs_bio`·`ufs_vnodeops`, 링크, §825 기록 변경, 커밋

### 853.4 codex 검토와 재검증(작업 `kwi26sw2d`, 2026-11-14)
내 오류(먼저):
- ① 사전 검사의 비교 대상을 '850 스테이지 파일' 로 적었습니다. 꼬리를 뗄 것은 853 스테이지 파일입니다.
- ② '2227–2284 행' 이 07 기준 줄이고 `n03` 에서는 2227–2248 행이라는 것을 적지 않았습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 줄 수 2517 → 2481, 몸 21 줄(비지 않은 18·빈 3) | 내 python(2481, 18) | ✅ 내 오류 ② |
| bss 후보·이웃·miniMon·`SPARC_C`·마지막 850·집계 | 내 python(이웃 둘 닿음, miniMon 떨어짐), 앞의 열람 | ✅ |
| 표지 줄 20, 꼬리 뗀 글 = `n03`; 파일째 같음은 컴파일로 판정 | 설계(구현에서 python 으로 만듦) | ✅ |
| 비교 대상은 853 스테이지 파일 | 초안 열람 | ✅ 내 오류 ① |
| `analyse()` 참조 18(HI22 6·LO10 12), `reference-inferred`, `split_single` 거짓 | 내 사전 실행 출력 | ✅ |
| 겹침 목록에 miniMon 포함, 16 진 글을 정수로 | `m5-sparc-minimon-adopt` 기록의 후보가 16 진 글(내 출력) | ✅ |
| 재집계 사슬(§848 → §850 `changed`, 이전 값 단정)과 168/23/2/28 | 구현에서 python 으로 셈 | ✅ |
| 관문 28, `STAGE_850`·`(850, STAGE_850)` | `stage_sparc.py` 열람(§850 에서 내가 쓴 꼴) | ✅ |
| PROVENANCE 칸 내용, 다시 들인 몸은 새 작성 글 아님 | `PROVENANCE.tsv:649`·`:1291` 열람 | ✅ |
| 시험·문서 보강, §837 회귀 | 설계 | ✅ |

### 853.5 결과(2026-11-14; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-nfsvn-adopt-20261114.json`)
내 오류(먼저):
- ① 기록 스크립트의 PROVENANCE 글에 `cmp %o1,%o0` 를 `%` 서식 문자열 안에 써서 `TypeError` 로 멈췄습니다. 쓰기 전에 멈춰 세 기록 파일이 백업과 같음을 `cmp` 로 확인했고, 이어붙이기로 고쳐 다시 돌렸습니다.
- ② 독립 검증 생성 스크립트에서 §851 재배치 해석 구간의 `TEXT0`·`DATA0` 개수를 3 으로 단정했습니다. 실제 개수는 2(주석 한 번·배치 한 번)여서 단정을 고쳤습니다.
- ③ 계획(853.2 의 3)은 지문을 §851 `tools-post` 와 맞대라고 했습니다. 실행 전에 더 새 §852 지문(`m5p852/tools-post-var.txt`, §851 지문과 `cmp` 같음)이 있음을 보고 그것과 맞댔습니다.
- **07 파일**:
  - `07_kernel/v183.34/sparc/src/bsd/nfs/nfs_vnodeops.c`(2,481 줄, SHA `54d08e90…`) = `nfsvn_build(07 본 파일)` 입니다. 표지 `plan 853 (SPARC)` 은 20 줄(486 행, 표지 주석 한 줄, 다시 들인 몸의 비지 않은 18 줄)입니다. 차이는 `06_reconstruction/evidence/sparc-nfs_vnodeops.diff`(97 줄)입니다.
  - `PROVENANCE.tsv` 1304 줄(`nextmach+derived`, 일곱 칸), `MODIFICATIONS.md` 839 줄, `v183.34/README.md` 한 문장, `DECISIONS.md` D203 을 고쳤습니다. 07 본 트리는 그대로입니다(`git status` 0). 공통·m68k 덮어쓰기에는 이 파일이 없습니다.
- **도구**:
  - `stage_sparc.py --plan 853`: `SPARC_C` 등록, `STAGE_850`, `nfsvn_build`·`nfsvn_restore`·`precheck_853`, 관문 `sparc850`, 선택·허용 목록, 머리 설명을 고쳤습니다.
  - 새 `m5_sparc_nfsvn.py`(`adopt-cmd`·`adopt-compare`, 순수 부분 `apply_changes`·`candidates`)와 `test_m5_sparc_nfsvn` 2/2(변경 두 번 적용·없는 객체 거부, §850 변경을 빼면 집계가 다름, 닿음 통과·miniMon 하나와만 겹침 검출, 잘못된 miniMon 후보 거부)를 두었습니다.
  - `test_stage_sparc` 12/12: `nfsvn_restore` 의 누락·중복·표지 줄 각각 변조·꼬리 빠짐·표지 줄 자리 바꿈·표지 없는 줄 변조·빈 줄 표지·추가 표지·build 앵커 두 곳 변조·07 변경 거부, 853 문턱을 시험합니다. 그 밖의 SPARC 시험도 모두 통과했습니다.
  - `m5_sparc_nfspagein.py` 머리 설명의 '07 unchanged' 를 '탐침(§851)은 07 을 바꾸지 않음; §853 에서 SPARC 덮어쓰기로 반영' 으로 고쳤습니다.
- **스테이지·관문**: `m3p853-stage`(파일 891, 사전 검사 3/3)를 만들었습니다. 관문 28 개가 모두 참이고, 이름 집합 = §850 이름 + `sparc850` 입니다.
- **run** `m3p853-cc`: 명령은 `m3p815-cc.cmd:511` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 는 `n03` 및 대조 `436.err` 와 바이트째 같습니다(1,846 B). 백엔드 지문은 앞뒤가 같고 §852 와도 같습니다. `tools.actual` 은 `m5p851-sparc-n03` 과 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`):
  - 새 객체 `V853__L2_357__nfs_vnodeops.o` 는 §851 `n03` 객체와 파일째 같습니다. 객체 L1 은 `NOT_MATCH`, 사유는 정확히 `['__DATA,__bss: unverified']`, DIFF 함수는 없습니다(MATCH_UNVERIFIED 2).
  - **bss**: `zerofill_sparc.analyse()` 결과는 후보 [0xf012f524, 0xf012f52c), 참조 18(HI22 6·LO10 12), 검사 8 개 참(그 도구 안의 `no_known_overlap` 포함, 덧붙인 `no_candidate_overlap` 참), 음성 검사 잡힘(LO10 나머지 다름), `split_single` 거짓, 결론 `reference-inferred` 입니다. 22 후보와 겹치지 않고, `nfs_vfsops`·`pmap_kgetport` 두 후보에만 맞닿습니다. 그래서 **CODE+BSS_INFERRED** 입니다(L1 판정은 NOT_MATCH 그대로).
  - 매니페스트·출처·관문·PROVENANCE·MODIFICATIONS 가 맞습니다.
- **집계.** OBJECT_MATCH 168 + CODE+BSS_INFERRED 22 → **23**(`nfs_vnodeops`) + L1_RESOLVED_MATCH 2 입니다. 남은 것은 28 입니다(배치 불가 22 · 바이트 차이 6: `kern_exit`·`ipc_kmsg`·`mach_loader`·`ufs_vfsops`·`ufs_lockf`·`if_vtrip`).
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다(`d9bffae6…`; 도구 `43745e55…`, `stage_sparc.py` `ab50ff1a…`).
  - 고친 도구로 §837(`--plan 836 adopt-compare`)·§841·§846·§848·§850 `adopt-compare`, §851 `compare`, §852 `compare` 를 다시 돌리면 도구 SHA 칸 말고 같습니다(§852 는 차이 없음).
  - 독립 검증 `scratch/p853/verify853.py`(`gen_verify853.py` 로 만듦, 프로젝트 도구를 들이지 않음) 19 항목이 모두 통과했습니다.
    - 덮어쓰기를 07 본 파일에서 직접 만들어 같음, 꼬리를 뗀 글 = `n03`, 차이 파일 재생성, 스테이지·명령 줄·stderr·지문을 확인했습니다.
    - 객체 = `n03` 객체이고, 재배치 값을 풀어 원본과 낱말째 같습니다. bss 참조 18 개가 0xf012f524 하나로 모이고, 그 범위는 원본 `__bss` 안이며 원본 기호가 없고, 22 후보와 겹치지 않습니다.
    - 자체 재집계(변경 기록 11 개, §848·§850 포함)와 관문 28·PROVENANCE·MODIFICATIONS(백업 + 1 줄)를 확인했고, `verify851` 이 지금도 통과합니다.
- **한계**: CODE+BSS_INFERRED 는 진단 분류이고 OBJECT_MATCH 가 아닙니다. 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다. m68k·x86 은 컴파일하지 않았고, 그 스테이지가 그대로임을 관문으로 보였습니다.

## 854. M5-SPARC-37 — `vfs_bio` 의 직접 읽기 함수 넷이 SPARC 원본에 없음을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만)

### 854.1 사실(python·열람; `scratch/p854/facts1.py`·`facts2.py`, 출력 `_sizes.out`)
- **소스**: SPARC 는 07 본 파일 `07_kernel/src/bsd/vfs/vfs_bio.c`(1,035 줄, SHA `52eed696…`; PROVENANCE 560 행 `nextmach`, NeXTMach mk-108.1 + 계획 208 등 작성 줄)를 컴파일합니다. 공통·m68k·SPARC 덮어쓰기는 없습니다. `m3p853-stage` 의 파일은 07 본 파일과 같습니다.
- **지금 SPARC 객체** `V815__`·`V832__L2_151__vfs_bio.o`(같은 SHA `4c43a262…`):
  - `__text` 5,168 B · `__data` 270 B 입니다. 객체 L1 은 `NOT_MATCH` 이고, 사유는 `__TEXT,__text: unverified`·`__DATA,__data: unverified` 이며, 이미지 배치가 정해지지 않습니다.
  - M2 후보 `sparc-069`(`sparc-objects.tsv:72`)는 [0xf0024520, 0xf00256b4) 4,500 B, 끝 확정(`exact` 1)입니다.
- **함수별 크기**(객체 27 함수, 원본 범위 안 기호 21 개):
  - 객체에만 있는 함수는 `vnStartRead` 200 B·`vnCleanBuffer` 44 B·`vnReadAhead` 156 B·`breadDirect` 268 B 입니다. 합 668 B = 객체 − 원본 차이 668 B 입니다(python).
  - `bsetvp` 52 B·`brelvp` 36 B 는 07 에서 이미 `static` 이고(계획 208), SPARC 원본 기호표에 없습니다. 원본 `_binval` 의 기호 사이 범위 228 B = 객체 `binval` 140 B + 88 B(= 52 + 36, python)입니다. 그 밖의 20 함수는 크기가 원본과 같습니다(python).
- **원본 기호표**: SPARC 에는 `_breadDirect`·`_vnReadAhead`·`_vnStartRead`·`_vnCleanBuffer` 가 없습니다. 다른 원본은 두 기호를 지닙니다.
  - x86 `03_original/x86-mk-183.34/binaries/mach_kernel`(`m5_sparc_probe.IMG['x86']`): `_breadDirect` 0x119cd0·`_vnReadAhead` 0x119c58. `03_original/x86/binaries/mach_kernel` 에서는 0x119e00·0x119d88 입니다.
  - m68k: `_breadDirect` 0x4017930·`_vnReadAhead` 0x40178a2.
  - 나머지 둘은 x86·m68k 원본에 기호가 없습니다(07 은 계획 208 에서 `static`). 원본 소스의 선언 꼴은 증명되지 않았습니다.
- **`__data` 예상**: 객체 `__data` 는 8 바이트 정렬 문자열 13 개입니다. `"breadrabp"` 가 오프셋 32 와 48 에 두 번 있습니다. 재배치로 보면 32 는 `_breada`(텍스트 0x1e4/0x1ec, 소스 141 행), 48 은 `_vnReadAhead`(0x39c/0x3a4, 소스 240 행)의 것입니다. 오프셋 48 의 16 B 칸을 뺀 254 B 가 원본 `__data` 0xf010bed8 에서 한 곳에만 그대로 나옵니다(python).
- **07 구간**: 160–320 행(`vnStartRead` 앞 주석부터 `breadDirect` 의 닫는 괄호까지)이 네 함수와 그 주석입니다. 158–159·321–322 행은 빈 줄, 323 행은 `bwrite` 앞 주석입니다. 네 함수 이름은 이 구간 밖에 나오지 않습니다(`vfs_bio.c` 안 전수, python). `bsetvp`·`brelvp` 는 구간 밖에서도 씁니다(427·546·575·884·917·944·994 행 등).
- **SPARC 의 다른 호출**: 07 의 `ufs_vnodeops.c` 1648 행(`ufs_pagein`)이 `breadDirect` 를 부릅니다. SPARC `nfs_vnodeops` 덮어쓰기(§853)는 부르지 않습니다. `ufs_vnodeops` 는 이번 절에서 다루지 않습니다(링크는 그 뒤 일).
- **NeXTMach** `mk-108.1/bsd/vfs_bio.c` 도 네 함수를 조건 없이 지닙니다(164·199·213·260 행).
- **기호**(대조 객체, python): SECT 27·COMMON 12·UNDF 15. 미정의 가운데 네 함수만 쓰는 것은 `_copy_to_phys`·`_page_size` 입니다. 정적 꼬리는 `bsetvp` 0xf002565c·`brelvp` 0xf0025690, 끝 0xf00256b4 로 예상됩니다(python).
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:381`(`-c`; 382 행은 `-M`). 대조 stderr `m3p815-cc/out/_log/306.err` 는 0 B 입니다. 대조 객체 `V832__` 의 의존 135 개(`m3p832-cc/out/_log/307.out`)는 `m3p832-stage` 와 `m3p853-stage` 에서 모두 같고(`m3p815-stage` 는 `vm_pager.h` 하나 다름), `tools.actual` 도 같습니다(python).

### 854.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_vfsbio.py`; §840 `m5_sparc_dsort.py` 의 짜임; 07 변경 없음)
1. **변형**(실행 전 고정, 하나): `v01` = 07 본 파일의 159 행 뒤에 `#ifndef\tsparc\t/* plan 854 (SPARC): no direct-read functions in the SPARC original */`, 320 행 뒤에 `#endif\t/* plan 854 (SPARC) */` 를 넣습니다(§840 의 꼴; 줄 수 +2). 그 밖은 바꾸지 않습니다.
2. **스테이지** `08_build/runs/tools/m5p854-stage` = `m3p853-stage` 사본 + `vfs_bio.c` 한 파일만(단정, 매니페스트).
3. **run** `m5p854-sparc-1`: `m3p815-cc.cmd:381` 에서 `-o` 만 `stage/P854__L2_151__vfs_bio.o`. 백엔드 지문 앞뒤(§853 지문과 같아야 함), LOCK, `collect`.
4. **판정**(미리 정함):
   - 관문: run 무결성, 종료 0, stderr 0 B(대조와 같음), 대조 객체 SHA `4c43a262…`·원본 이미지 SHA, `tools.actual` 이 `m3p832-cc` 와 같음, 지문 앞뒤 같음.
   - 기호(STABS 무시, 대조와 이름으로 비교): 텍스트 정의 23 = 대조 27 − 네 함수, COMMON 12 이름 그대로, 미정의 = 대조 15 − {`_copy_to_phys`, `_page_size`}, 절은 `__text`·`__data` 둘.
   - 지지: `l1_sparc.compare(이미지, 객체, placements_from_image(...))` 를 직접 불러(`Q.l1` 은 추론 배치를 버림) 객체 판정이 사유 없는 OBJECT_MATCH 이고, 결과 `placements` 가 `__TEXT,__text` 0xf0024520·`__DATA,__data` 0xf010bed8, 크기가 `__text` 4,500 B·`__data` 254 B.
   - 그렇지 않으면 지지 안 됨으로 적고, 함수별 보고를 남깁니다.
5. **m68k·x86 은 컴파일하지 않습니다.** 두 원본은 네 함수를 지녀 07 꼴과 같으므로 SPARC 만의 글입니다(해석). 07 반영 꼴은 사용자 결정입니다.
6. **기록** `09_validation/reconstruction/m5-sparc-vfsbio-20261114.json`. 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험(`test_m5_sparc_vfsbio.py`): 편집 자리·줄 수, 앵커 변조 거부(경계 줄·이름이 구간 밖에 나옴), 구간 밖 줄 불변, 기호 관문 함수의 거부(정의 하나 더·덜, COMMON 바뀜, 미정의 하나 더).
   - 독립 검증 `scratch/p854/verify854.py`(프로젝트 도구를 들이지 않음): 스테이지 글 직접 구성, 명령 줄, 지문, 재배치 값을 대상까지 풀어 `__text` 0xf0024520·`__data` 0xf010bed8 부터 절 전체(이름 없는 정적 꼬리 포함)를 원본과 낱말째, 객체 절 주소는 파일에서 읽음.
   - 한계: 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다.

### 854.3 하지 않는 것
- 07 변경, `ufs_vnodeops`, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 854.4 codex 검토와 재검증(작업 `kh7gwrxda`, 2026-11-14)
내 오류(먼저):
- ① x86 주소 0x119cd0·0x119c58 이 어느 이미지의 값인지 적지 않았습니다. 이 값은 `03_original/x86-mk-183.34/binaries/mach_kernel`(`m5_sparc_probe.IMG['x86']`)의 것이고, `03_original/x86/binaries/mach_kernel` 에서는 0x119e00·0x119d88 입니다.
- ② "나머지 둘은 x86·m68k 에서 `static`" 이라고 적었습니다. 원본 소스의 선언 꼴은 증명되지 않았고, 사실로 적을 수 있는 것은 두 원본에 기호가 없다는 것뿐입니다(07 은 계획 208 에서 `static`).
- ③ 초안에서 "그 밖의 19 함수" 라고 썼습니다. python 으로 세면 20 이어서 codex 에 넘기기 전에 고쳤습니다.
- ④ 판정에 `__data` 배치를 넣었지만, `m5_sparc_probe2.l1()` 은 `compare()` 가 추론한 배치를 버립니다. 그래서 그대로는 판정을 할 수 없는 계획이었습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 소스·대조·크기·M2 행·함수 수와 합 668·88·기호 부재 | 내 `facts1/2.py` 출력, python 재셈(27 함수, 같은 크기 20, 다른 것 `_binval` 하나) | ✅(③ 은 내가 먼저 고침) |
| x86 주소는 `x86-mk-183.34` 이미지 것, `03_original/x86` 은 0x119e00·0x119d88 | 두 이미지 기호표를 내 python 으로 읽음 | ✅ 내 오류 ① |
| 나머지 둘의 원본 `static` 은 확인 불가 | 원본에 기호 없음만 확인(x86·m68k 기호 조회 출력) | ✅ 내 오류 ② |
| `"breadrabp"` 의 소유: 0x1e4/0x1ec → `_breada`(데이터 32), 0x39c/0x3a4 → `_vnReadAhead`(48); 소스 141·240 행 | 내 재배치 해석 python, `vfs_bio.c:141`·`:240` 열람 | ✅ |
| 160–320 행 경계, 네 이름이 구간 밖에 없음, 머리 파일 수정 불필요 | 내 python(줄 경계·이름 전수), `grep` 결과 07 `.h` 에 없음 | ✅ |
| NeXTMach 인용에 199 행(`vnCleanBuffer`) 빠짐 | `mk-108.1/bsd/vfs_bio.c:199` 열람 | ✅ |
| `#ifndef sparc` 동작 근거 §840 | `RECONSTRUCTION_PLAN.md:6590` 이하·`m5-sparc-dsort-20261114.json` 열람 | ✅ |
| 의존 135 개가 832 = 853 스테이지, 815 는 `vm_pager.h` 하나 다름; 도구 같음 | `m3p832-cc/out/_log/307.out` 의 의존 목록으로 내 python | ✅(대조 재사용 근거로 기록) |
| `Q.l1` 은 추론 배치를 버림; `compare()` 의 `placements` 를 써야 함 | `m5_sparc_probe2.py:143–147`, `l1_sparc.py:213–222,341`, `l1_compare.py:467–479` 열람 | ✅ 내 오류 ④ |
| 정적 꼬리 `bsetvp` 0xf002565c·`brelvp` 0xf0025690·끝 0xf00256b4 | 내 python(0xf00255d0 + 140, + 52, + 36) | ✅(구간 전체 비교로 판정) |
| 관문: 기호 23·COMMON 12·미정의 변화·STABS 무시·도구 같음 | 내 python: SECT 27·COMMON 12·UNDF 15, 넷만 쓰는 것 `_copy_to_phys`·`_page_size` → 예상 23·12·13 | ✅ |
| §851 `supported` 에 도구 같음이 빠짐, §840 은 단단한 관문(`m5_sparc_dsort.py:206`) | 두 파일 열람 | ✅(이번엔 관문으로 둠) |
| 대조와 의미로 재배치 비교(§840 `rel_key`) | 열람. 빠지는 구간이 가운데라 외부 `call` 변위와 데이터 참조값이 모두 바뀜 | ⚖️ 원본 대조(L1)와 독립 검증의 재배치 풀이로 판정하고, 대조와의 기호 집합 비교만 둠 |
| 객체 `__data` 시작 4,504(정렬) | 설계(검증기는 객체 절 주소를 그대로 읽음) | ⚖️ 계산에 쓰지 않음 |
| 하지 않는 것에 설치·부팅·실기 변경, 원본·참조 편집 명시; 한계 문구 | 설계 | ✅ |

### 854.5 결과(2026-11-14; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-vfsbio-20261114.json`)
내 오류(먼저):
- ① 독립 검증 생성 스크립트가 §851 의 재배치 해석을 옮겨 쓰면서 `__bss` 가 있다고 가정해 `IndexError` 로 멈췄습니다. 앞 절에서 한 번 고친 문제인데 이번에 그 처리를 빠뜨렸습니다. `__bss` 가 없으면 `None` 으로 두도록 고쳐 다시 돌렸습니다.
- 계획 단계의 오류 ①–④ 는 854.4 에 적었습니다.
- **스테이지** `m5p854-stage`(매니페스트 `1dc11abf…`): `m3p853-stage` 와 경로가 같고, 다른 파일은 `vfs_bio.c` 하나입니다(07 본 파일 + 표지 2 줄, 159 행 뒤와 320 행 뒤).
- **도구**: 새 `m5_sparc_vfsbio.py`(`stage`·`cmd`·`compare`; 순수 부분 `edit`·`symbol_gate`)와 `test_m5_sparc_vfsbio` 3/3 을 두었습니다. 시험은 편집 자리·줄 수, 경계 줄 이동·구간 밖 이름·앵커 변조 거부, 기호 관문의 정의 더·덜·COMMON 바뀜·미정의 더·다른 종류·중복 거부를 다룹니다. 공유 도구는 바꾸지 않았습니다.
- **run** `m5p854-sparc-1`: 명령은 `m3p815-cc.cmd:381` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 0 B(대조 `306.err` 와 같음)입니다. 백엔드 지문은 앞뒤가 같고 §853 과도 같습니다. `tools.actual` 은 `m3p832-cc` 와 같습니다.
- **판정**(미리 정한 기준 모두 충족, `supported: true`, `gates_ok: true`):
  - 객체 `P854__L2_151__vfs_bio.o`(`8d5cb869…`)의 L1 은 **사유 없는 OBJECT_MATCH** 입니다. `compare()` 의 배치는 `__TEXT,__text` 0xf0024520·`__DATA,__data` 0xf010bed8 이고(데이터는 재배치로 추론), 절은 `__text` 4,500 B·`__data` 254 B 둘입니다.
  - 기호: 텍스트 정의 23 = 대조 27 − 네 함수, COMMON 12 이름 그대로, 미정의 13 = 대조 15 − {`_copy_to_phys`, `_page_size`} 입니다.
  - 함수별 보고는 같음 20, `binval` 하나가 `size-differs` 입니다. 원본 기호 사이 범위에 기호 없는 정적 꼬리 `bsetvp`·`brelvp` 가 들어가기 때문이며, 객체 판정은 절 전체로 합니다.
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다(`cecc8ceb…`; 도구 `2a879655…`).
  - 독립 검증 `scratch/p854/verify854.py`(`gen_verify854.py` 로 만듦, 프로젝트 도구를 들이지 않음) 14 항목이 모두 통과했습니다.
    - 스테이지 글을 07 본 파일에서 직접 만들어 같음, 명령 줄·stderr·지문·도구를 확인했습니다.
    - 재배치 값을 대상까지 풀어 `__text`(이름 없는 정적 꼬리 포함)·`__data` 전체가 원본과 낱말째 같고, 기호 집합과 원본 기호표 전체에 네 기호가 없음도 확인했습니다.
- **해석과 한계**: SPARC 183.34 커널의 `vfs_bio` 에는 직접 읽기 함수 넷이 없습니다(§851 `nfs_pagein` 과 맞음). x86·m68k 원본은 지니므로 SPARC 만의 글입니다. 바이트가 같다고 원본 소스 표기(`#ifndef` 인지 삭제인지)가 증명되지는 않습니다.
- **SPARC 집계는 바뀌지 않습니다**(07 불변; 168 + 23 + 2, 남은 28). 반영하면 OBJECT_MATCH 169, 남은 27 이 됩니다.
- **반영 시 주의**: 07 `ufs_vnodeops.c:1648` 의 `ufs_pagein` 이 아직 `breadDirect` 를 부릅니다. 이 객체도 SPARC 원본에 없는 갈래를 지닌 것으로 보이며(다음 절), 링크(M7) 전에 함께 맞아야 합니다. 07 반영 꼴은 사용자 결정입니다.

## 855. M5-SPARC-38 — D204: `vfs_bio.c` 의 SPARC 꼴(§854 `v01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-14; 실기는 컴파일만)

### 855.1 사실(python·열람)
- **D204**(사용자 확정): `07_kernel/v183.34/sparc/src/bsd/vfs/vfs_bio.c` = 07 본 파일 + §854 `v01` 의 두 줄(159 행 뒤 `#ifndef sparc`, 320 행 뒤 `#endif`). 공통·m68k 덮어쓰기와 07 본 트리는 바꾸지 않습니다. 같은 꼴의 선례는 §841(D198, `ufs_dsort`)입니다.
- **07 본 파일** `07_kernel/src/bsd/vfs/vfs_bio.c`(1,035 줄, SHA `52eed696…`; PROVENANCE 560 행 `nextmach`, NeXTMach `f6bdb9c3…` `mk-108.1/bsd/vfs_bio.c`, 고지는 파일 안).
- **SPARC 덮어쓰기 트리** `src/bsd/` 에는 `kern`·`net`·`nfs`·`rpc`·`sparc`·`ufs` 가 있고 `vfs` 는 없습니다. 공통·m68k 덮어쓰기에도 `vfs` 는 없습니다. `SPARC_C` 는 일곱 파일(828·834·839·841·846·850·853)이고, `stage_sparc.py` 의 마지막 계획은 853(관문 28)입니다.
- **§854 탐침**: `m5p854-stage`(= `m3p853-stage` + 표지 `plan 854 (SPARC)` 두 줄), 객체 `P854__L2_151__vfs_bio.o`(`8d5cb869…`)가 사유 없는 OBJECT_MATCH, `compare()` 배치 `__TEXT,__text` 0xf0024520·`__DATA,__data` 0xf010bed8.
- **집계 기준**(python): `m5_sparc_minimon.verdicts_now()` 에 §848·§850 `changed` 를 더한 판정에서 `V815__L2_151__vfs_bio.o` 는 NOT_MATCH 이고 CBI·L1_RESOLVED 집합에 없습니다. CBI 집합 = §825 + `miniMon` + `nfs_vnodeops`(§853 분류). 168/23/2/28 → 반영 시 169/23/2/27.
- 기록 줄 수: PROVENANCE 1304, MODIFICATIONS 839, `v183.34/README.md` 60.

### 855.2 방법
1. **07 파일**: 07 본 파일의 159 행 뒤에 `#ifndef\tsparc\t/* plan 855 (SPARC): no direct-read functions in the SPARC original (plan 854) */`, 320 행 뒤에 `#endif\t/* plan 855 (SPARC) */` (표지 줄 2, 1,037 줄).
   - 차이 `06_reconstruction/evidence/sparc-vfs_bio.diff`(`diff -u --label`, 기존 꼴).
   - `PROVENANCE.tsv` 1 행(1304 → 1305; 일곱 칸): `nextmach+derived` / NeXTMach `https://github.com/johnsonjh/NeXTMach.git f6bdb9c3…`(전체 리비전) + 07 본 파일 경유 SHA + D013·D024·D204 / `mk-108.1/bsd/vfs_bio.c`(`vnStartRead`·`vnCleanBuffer`·`vnReadAhead`·`breadDirect`) / 고지는 파일 안, 물려받은 계획 208 등 작성 줄은 그대로, 새로 쓴 것은 표지 두 줄뿐(D024) / 편집 설명·근거(SPARC 원본에 네 기호 없음, §854 OBJECT_MATCH), 차이 파일, 덮어쓰기 SHA / §854·§855 기록.
   - `MODIFICATIONS.md` 1 행(839 → 840), `v183.34/README.md` 한 문장(SPARC 만의 글, `ufs_pagein` 의존 메모 포함).
2. **`stage_sparc.py --plan 855`**:
   - `SPARC_C` 에 `'src/bsd/vfs/vfs_bio.c': 855`, `STAGE_853`.
   - `vfsbio_restore(overlay, main)`: 덮어쓰기가 정확히 main 의 159 행 뒤 OPEN·320 행 뒤 CLOSE 이고 표지가 그 둘뿐이면 main(바이트), 아니면 None(`dsort_restore` 꼴).
   - `precheck_855`: 비교 스테이지 `m3p853-stage`, 경로 같음, 다른 파일은 `vfs_bio.c` 하나; 표지 줄을 떼면 07 본 파일; 표지 두 줄을 §854 표지 줄로 바꾸면 §854 탐침 스테이지 파일과 바이트째 같음; 출처가 SPARC 덮어쓰기.
   - 관문: 853 관문 28 개 + `sparc853`, 모두 29 개(`cmd_gates` 에 `((853, STAGE_853),)` 를 `PLAN >= 855` 로).
   - 선택 두 곳, 허용 목록, 머리 설명. 스테이지 `m3p855-stage`.
3. **run** `m3p855-cc`: `m3p815-cc.cmd:381` 에서 `-o` 만 `stage/V855__L2_151__vfs_bio.o`. 백엔드 지문 앞뒤(§854 지문과 같아야 함), LOCK, `collect`.
4. **판정**(미리 정함; `m5_sparc_vfsbio.py` 에 `adopt-cmd`·`adopt-compare`):
   - run 무결성, 종료 0, stderr 0 B(§854 run 과 같음), `tools.actual` 이 §854 run·`m3p832-cc` 와 같음.
   - 새 객체가 §854 탐침 객체와 파일째 같음(표지 주석 글만 다르고 줄 수·자리가 같다고 보나 실제 컴파일로 판정).
   - L1(`compare()` 직접): 사유 없는 OBJECT_MATCH, 배치 0xf0024520·0xf010bed8.
   - 매니페스트(계획 855, 사전 검사 3 개 참, 출처), 관문 29 개(이름 집합 = §853 이름 + `sparc853`), PROVENANCE·MODIFICATIONS.
   - **재집계**(python): `verdicts_now()` + §848·§850 `changed`(이전 값 단정, `m5_sparc_nfsvn.apply_changes`), CBI 집합은 §825 + `miniMon` + `nfs_vnodeops`(§853 기록의 분류에서). 168/23/2/28 → 169/23/2/27.
   - 기록 `09_validation/reconstruction/m5-sparc-vfsbio-adopt-20261114.json`. 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험: `vfsbio_restore` 의 누락·중복·표지 줄 변조·표지 줄 옮김·표지 없는 줄 변조·추가 표지·07 변경 거부, `SPARC_C` 855 문턱. 재집계 순수 함수(`cbi_now`)의 시험: §853 분류가 빠지거나 CODE+BSS_INFERRED 가 아니면 다름, §848·§850 변경을 빼거나 두 번 적용하면 다름·거부.
   - 기록에 소비한 기록·도구 해시와 한계('바이트가 같다고 원본 소스 표기가 증명되지 않음', 'CBI 는 진단 분류')를 남깁니다. 회귀 출력은 `scratch/p855/` 에만 씁니다(기존 기록을 덮지 않음).
   - 회귀: §837·§841·§846·§848·§850·§853 `adopt-compare`, §854 `compare`(도구 SHA 칸 말고 같음).
   - 독립 검증 `scratch/p855/verify855.py`: 덮어쓰기를 07 본 파일에서 직접 만들어 같음, 차이 파일 재생성, 스테이지·명령 줄·stderr·지문, 객체 = §854 객체, 재배치 값을 풀어 원본과 낱말째, 자체 재집계, 관문 29, 기록 줄 수(백업 + 1).

5. **남는 의무(D204)**: 07 `ufs_vnodeops.c:1648` 의 `ufs_pagein` 이 `breadDirect` 를 부릅니다. SPARC `vfs_bio` 에서 그 정의가 빠지므로, M7 링크 전에 `ufs_vnodeops` 를 따로 맞춥니다(다음 절 후보). HANDOFF·STATUS 에 이 의무를 적습니다.

### 855.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, `ufs_vnodeops`, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 855.4 codex 검토와 재검증(작업 `k9wq7qrcj`, 2026-11-14)
내 오류(먼저):
- ① D204 에 적은 의무, 즉 `ufs_pagein`(07 `ufs_vnodeops.c:1648`)이 `breadDirect` 를 부르므로 M7 링크 전에 따로 맞춰야 한다는 점을 계획에 넣지 않았습니다. '하지 않는 것' 에만 `ufs_vnodeops` 를 적었습니다.
- ② PROVENANCE 행의 칸 내용을 구체적으로 적지 않았고, 재집계 시험과 기록에 남길 입력·도구 해시·한계 문구도 빠뜨렸습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 줄 수·SHA·기록 줄 수·`SPARC_C` 일곱·`vfs` 덮어쓰기 없음·관문 28 → 29 | 내 python·`ls`(855.1 사실 수집 출력), `gates.json` 28 | ✅ |
| 덮어쓰기 1,037 줄, 표지 160·322 행; 복원 = 07, 표지 교체 = §854 스테이지 파일 | 내 python 모의(`1037 [160, 322]`, `restore True`, `swap True`) | ✅ |
| 표지 두 개·통째 줄 바이트 단정은 `dsort_restore`(`stage_sparc.py:243–252`) 꼴 | `stage_sparc.py:243` 이하 열람 | ✅ |
| 고칠 자리 `:96`(`SPARC_C`)·`:384–385`(선택)·`:765`(관문)·`:953`(허용 목록) | 그 줄들을 열람 | ✅ |
| 파일째 같음 근거: §841 반영·탐침 객체가 같은 SHA `57c97571…` | `m5-sparc-dsort-adopt-20261114.json` 의 `objects` 열람 | ✅(판정은 실제 컴파일로) |
| 재집계 사슬(§848·§850 `changed` 만 더함, CBI 에 §853 분류) 168/23/2/28 → 169/23/2/27 | 855.1 의 내 python 출력 | ✅ |
| 회귀 출력은 scratch 로(기존 기록을 덮으면 뒤 기록의 `inputs` 해시가 바뀜) | 내 회귀 방식(§853 도 `scratch/p853/re*.json`), `m5_sparc_vfsbio.py:127–134` 가 자기 SHA 를 적음 열람 | ✅ |
| D204 의 `ufs_pagein` 의무를 계획에 넣을 것 | `ufs_vnodeops.c:1648`·`DECISIONS.md:208` 열람 | ✅ 내 오류 ① |
| PROVENANCE 칸 내용 명시, 재집계 시험, 입력·도구 해시·한계 문구 | 설계 | ✅ 내 오류 ② |

### 855.5 결과(2026-11-14; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-vfsbio-adopt-20261114.json`)
내 오류(먼저): 이번 절의 실행·판정에서 새로 찾은 내 오류는 없습니다. 계획 단계의 오류 ①·② 는 855.4 에 적었습니다.
- **07 파일**:
  - `07_kernel/v183.34/sparc/src/bsd/vfs/vfs_bio.c`(1,037 줄, SHA `827fed72…`) = 07 본 파일 + 159 행 뒤 `#ifndef sparc`, 320 행 뒤 `#endif`(표지 `plan 855 (SPARC)` 2 줄)입니다. 차이는 `06_reconstruction/evidence/sparc-vfs_bio.diff`(18 줄)입니다.
  - `PROVENANCE.tsv` 1305 줄(`nextmach+derived`, 일곱 칸), `MODIFICATIONS.md` 840 줄, `v183.34/README.md` 한 문장(`ufs_pagein` 의존 메모 포함), `DECISIONS.md` D204 를 고쳤습니다. 07 본 트리는 그대로입니다(`git status` 0). 공통·m68k 덮어쓰기에는 이 파일이 없습니다.
- **도구**:
  - `stage_sparc.py --plan 855`: `SPARC_C` 등록, `STAGE_853`·`VB_*`, `vfsbio_restore`·`precheck_855`, 관문 `sparc853`, 선택·허용 목록, 머리 설명을 고쳤습니다.
  - `m5_sparc_vfsbio.py`: `adopt-cmd`·`adopt-compare`, 순수 함수 `cbi_now`, 머리 설명을 고쳤습니다.
  - 시험: `test_stage_sparc` 13/13(`vfsbio_restore` 의 누락·중복·표지 줄 각각 변조·감싸기 자리 옮김·표지 없는 줄 변조·추가 표지·탐침 표지·07 변경 거부, 855 문턱), `test_m5_sparc_vfsbio` 4/4(`cbi_now` 의 §853 분류 없음·이미 있음 거부, §850 변경을 빼거나 §853 분류를 빼면 집계가 다름, 변경 두 번 적용 거부). 그 밖의 SPARC 시험도 모두 통과했습니다.
- **스테이지·관문**: `m3p855-stage`(파일 891, 사전 검사 3/3)를 만들었습니다. 관문 29 개가 모두 참이고, 이름 집합 = §853 이름 + `sparc853` 입니다.
- **run** `m3p855-cc`: 명령은 `m3p815-cc.cmd:381` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 0 B 입니다. 백엔드 지문은 앞뒤가 같고 §854 와도 같습니다. `tools.actual` 은 §854 run·`m3p832-cc` 와 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`): 새 객체 `V855__L2_151__vfs_bio.o` 가 §854 탐침 객체와 파일째 같습니다(`8d5cb869…`, STABS 포함). L1 은 사유 없는 OBJECT_MATCH, 배치는 0xf0024520·0xf010bed8 입니다. 매니페스트·출처·관문 이름 집합·PROVENANCE·MODIFICATIONS 가 맞습니다.
- **집계.** OBJECT_MATCH 168 → **169**(`vfs_bio`) + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2 입니다. 남은 것은 **27** 입니다(바이트 차이 6 · 그 밖 21).
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다(`9bc0a98c…`; 도구 `6794b437…`, `stage_sparc.py` `8023d0ad…`).
  - 고친 도구로 §837(`--plan 836 adopt-compare`)·§841·§846·§848·§850·§853 `adopt-compare` 와 §854 `compare` 를 다시 돌리면 도구 SHA 칸 말고 같습니다. 회귀 출력은 `scratch/p855/re*.json` 에만 썼습니다.
  - 독립 검증 `scratch/p855/verify855.py`(`gen_verify855.py` 로 만듦, 프로젝트 도구를 들이지 않음) 15 항목이 모두 통과했습니다.
    - 덮어쓰기를 07 본 파일에서 직접 만들어 같음, 표지 교체 = §854 스테이지 파일, 차이 파일 재생성, 스테이지·명령 줄·stderr·지문·도구를 확인했습니다.
    - 객체 = §854 객체이고, 재배치 값을 풀어 `__text`·`__data` 전체가 원본과 낱말째 같습니다.
    - 자체 재집계(변경 기록 11 개, §848·§850 포함, CBI 에 `miniMon`·`nfs_vnodeops`)와 관문 29·PROVENANCE·MODIFICATIONS(백업 + 1 줄)를 확인했고, `verify854` 가 지금도 통과합니다.
- **남는 의무(D204)**: 07 `ufs_vnodeops.c:1648` 의 `ufs_pagein` 이 SPARC 에서 정의가 빠진 `breadDirect` 를 부릅니다. M7 링크 전에 `ufs_vnodeops` 를 맞춰야 합니다(남은 객체 가운데 하나).
- **한계**: 바이트가 같다고 원본 소스 표기(`#ifndef` 인지 삭제인지)가 증명되지는 않습니다. m68k·x86 은 컴파일하지 않았고, 그 스테이지가 그대로임을 관문으로 보였습니다.

## 856. M5-SPARC-39 — `ufs_vnodeops` 의 i386 바이트 교환(`rwip`)과 `ufs_pagein` 직접 읽기 갈래가 SPARC 원본에 없음을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만)

### 856.1 사실(python·열람; `scratch/p856/facts1.py`·`facts2.py`·`facts3.py`, 출력 `_sizes.out`·`_calls.out`)
- **소스**: SPARC 는 07 본 파일 `07_kernel/src/bsd/ufs/ufs_vnodeops.c`(1,809 줄, SHA `f3c84118…`)를 컴파일합니다. 공통·SPARC 덮어쓰기는 없고, m68k 덮어쓰기(계획 449, 바이트 교환 두 곳을 `#ifndef m68k`)는 SPARC 에 쓰이지 않습니다. `m3p855-stage` 의 파일은 07 본 파일과 같습니다.
- **지금 SPARC 객체** `V815__`·`V832__L2_158__ufs_vnodeops.o`(같은 SHA `0d040fb4…`; 의존 142 개가 `m3p832-stage`·`m3p855-stage` 에서 같고 `tools.actual` 도 같음, python): `__text` 10,132 B · `__data` 381 B. L1 `NOT_MATCH`(사유 `__TEXT,__text: unverified`, `__DATA,__data: fail`·참조 33 미검증), 데이터 배치만 `_ufs_vnodeops` 기호로 0xf010f160.
- **원본 함수 경계**: §804 표 `06_reconstruction/sparc-functions.tsv` 의 `sparc-147` 행 36 개가 0xf005138c–0xf00539dc(9,808 B)에 끊김 없이 이어집니다. 원본 기호는 `_rdwri`(0xf0052ffc)·`_ufs_nlinks`(0xf00539c4) 둘뿐입니다(07 에서는 나머지가 `static`; 원본 선언 꼴은 확인 안 됨). `sparc-objects.tsv:150` 의 시작은 [0xf00512cc, 0xf005138c] 후보(`exact` 0)입니다. 위쪽 끝 0xf005138c 를 배치 가설로 씁니다(원본 연산 표 32 번 항목 0xf010f1e0 이 이 주소를 가리킴, python).
- **함수별 크기**(객체 36 함수와 원본 36 함수를 차례대로, python): 다른 것은 둘입니다. `rwip` 1,484 / 1,424(+60), `ufs_pagein` 1,060 / 796(+264). 합 324 = 10,132 − 9,808 입니다.
- **호출 차례**(`_calls.out`):
  - `rwip`: 호출 원본 19, 객체 21(`ret` 제외). 객체에만 `_byte_swap_dir_block_in`·`_byte_swap_dir_block_out` 이 있습니다(07 399–400·402–403 행, 계획 217 의 x86 줄).
  - `ufs_pagein`: 호출 원본 13, 객체 17(`ret` 제외). `_wakeup` 은 원본 3, 객체 5 입니다. 객체에만 `_breadDirect` 와 그 오류 갈래의 `_printf`·`_wakeup` 이 있습니다. 원천의 `IUNLOCK` 은 6 곳(1588·1619·1625·1655·1676·1702 행)이고, 원본은 ABSENT 두 출구와 오류 두 출구의 꼬리를 공유합니다. 직접 갈래를 뺀 뒤 꼬리 공유가 원본처럼 되는지는 예측하지 않고 컴파일로 판정합니다.
- **원본 기호표**: SPARC 에는 `_byte_swap_dir_block_in/out`·`_breadDirect` 가 없고, `_breada`(0xf00245d8)·`_copy_to_phys`(0xf009f93c)는 있습니다.
- **m68k 선례(계획 449)**: m68k 원본에도 `rwip` 의 바이트 교환이 없어서, m68k 덮어쓰기가 그 두 곳을 `#ifndef m68k` 로 감쌉니다. NeXTMach `mk-108.1/ufs/ufs_vnodeops.c` 에도 바이트 교환은 없고, `breadDirect` 갈래는 있습니다(조건 1610 행, 호출 1618 행, `else` 1633 행).
- **`__data` 예상**: 연산 표 `_ufs_vnodeops` 는 0–131(재배치 33 개, 모두 지역 VANILLA), 132–139 채움, `_stickyhack` 140, `_dosymlink` 180 입니다. 오프셋 240 의 `"IO error on pagein (breadDirect)\n"` 칸 [240, 280)(34 B + 채움 6)을 빼면 341 B 이고, 오프셋 144 이후가 원본 0xf010f160 + 144 이후와 그대로 같습니다(python). 연산 표는 L1 이 재배치로 판정합니다.
- **기호**(대조, python): 텍스트 정의 36·데이터 정의 3·COMMON 17·미정의 59. 바꿀 기호를 쓰는 줄은 400·403 행(`_byte_swap_dir_block_in/out`)과 1648 행(`_breadDirect`)뿐입니다.
- **단서(이번 절 밖)**: SPARC 남은 27 객체 가운데 15 개가 m68k 덮어쓰기를 지닌 파일입니다(`ufs_alloc`·`ufs_dir`·`ufs_inode`·`ufs_vfsops`·`ufs_vnodeops` 와 `init_main`·`kern_clock`·`kern_exec`·`kern_exit`·`kern_proc`·`vfs_dnlc`·`ip_output`·`tcp_input`·`mach_clock`·`vm_kern`). 빅엔디언 공통 원인일 수 있으나 이번 절은 `ufs_vnodeops` 만 다룹니다.
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:393`(`-c`; 394 행은 `-M`). 대조 stderr `m3p815-cc/out/_log/318.err` 는 0 B 입니다(python).

### 856.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_ufsvn.py`; §851·§854 의 짜임; 07 변경 없음)
1. **변형**(실행 전 고정; 표지 `plan 856 (SPARC)`):
   - `u01`: 399–400 행과 402–403 행(각 `if` 와 호출)을 각각 `#ifndef\tsparc` … `#endif` 로 감쌉니다. `uiomove` 는 밖입니다(계획 449 의 m68k 꼴, 끼운 줄 4, 1,813 줄).
   - `u02`: `u01` + `ufs_pagein` 의 1640–1690 행(51 줄)을 표지 주석 한 줄 + 1665–1689 행을 앞 탭 하나 뺀 25 줄(공백 줄 1670·1680·1684·1686 도 같은 변환)로 바꿉니다(26 줄, 1,788 줄; §851 `n01` 꼴). 1539 행의 `numBytes`·`error` 선언은 남깁니다. 편집은 07 원 줄 번호로 합니다(뒤 구간부터).
2. **스테이지** `08_build/runs/tools/m5p856-{u01,u02}` = `m3p855-stage` 사본 + `ufs_vnodeops.c` 한 파일만(단정, 매니페스트).
3. **run** `m5p856-sparc-{u01,u02}`: `-o` 만 `stage/P856_uNN__V815__L2_158__ufs_vnodeops.o`. 백엔드 지문 앞뒤(§855 지문과 같아야 함), LOCK, `collect`.
4. **판정**(미리 정함):
   - 관문: run 무결성(`DONE`, `FAILED` 없음, 입력·도구 목록 같음, 스테이지·명령 확인), 종료 0, stderr 0 B(대조와 같음), `tools.actual` 이 대조 run 과 같음, 대조 객체·이미지 SHA.
   - 기호 관문(대조와 이름으로): 텍스트 36·데이터 3·COMMON 17 그대로, 미정의 `u01` 57(바이트 교환 둘 빠짐)·`u02` 56(+ `_breadDirect`).
   - `u01`(진단): `compare()` 에 `__TEXT,__text` 0xf005138c 를 주고, `compare()['functions']` 전체에서 `ufs_pagein` 앞 함수(`rwip` 포함)의 크기·바이트 차이 수·참조 다름 수가 0 인지 봅니다(함수 판정은 `__data` 실패를 물려받으므로 쓰지 않음).
   - `u02`(지지): `compare()`(배치는 기호로, `placements` 를 직접 씀)가 사유 없는 OBJECT_MATCH, `__text` 9,808 B 가 0xf005138c, `__data` 341 B 가 0xf010f160.
   - 지지 안 되면 함수별 보고와 호출 차례를 남기고, 다음 변형은 결과를 보고 다시 계획합니다.
5. **m68k·x86 은 컴파일하지 않습니다.** 바이트 교환 제거는 m68k 덮어쓰기에 이미 있고(x86 원본은 지님), `breadDirect` 갈래 제거는 SPARC 만의 글입니다(m68k·x86 원본은 `_breadDirect` 를 지님). 07 반영 꼴은 사용자 결정입니다.
6. **기록** `09_validation/reconstruction/m5-sparc-ufsvn-20261115.json`. 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험(`test_m5_sparc_ufsvn.py`): 두 편집의 자리·줄 수, 앵커 변조·이동 거부, 구간 밖 줄 불변, 기호 관문 함수의 거부(정의 더·덜, COMMON 바뀜, 미정의 더·덜).
   - 기록에 전체 해시·지문·명령·배치·함수 진단 전체를 남기고, 한계('바이트가 같다고 원본 소스 표기가 증명되지 않음')를 적습니다.
   - 독립 검증 `scratch/p856/verify856.py`(프로젝트 도구를 들이지 않음): 스테이지 글 직접 구성, 명령 줄, 지문, `u02` 객체의 재배치 값을 대상까지 풀어(PAIR 와 재배치 밖 비트 포함) `__text`(0xf005138c)·`__data`(0xf010f160) 전체가 원본과 낱말째.

### 856.3 하지 않는 것
- 07 변경, 다른 남은 객체(m68k 덮어쓰기 단서 포함), m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 856.4 codex 검토와 재검증(작업 `kxh2j8426`, 2026-11-15)
내 오류(먼저):
- ① 호출 수를 `rwip` 20/22, `ufs_pagein` 14/18 이라고 적었습니다. 셈에 함수 끝의 `ret`(`jmpl %i7+8`, 0x81c7e008)이 들어가 있었습니다. 실제 호출은 19/21, 13/17 입니다.
- ② `__data` 의 앞 144 B 를 '연산 표' 라고 했습니다. 실제 연산 표는 132 B(재배치 33 개)이고, 132–139 는 채움, 140 은 `_stickyhack`, 180 은 `_dosymlink` 입니다.
- ③ `u01` 의 기준을 "`ufs_pagein` 앞 함수가 모두 MATCH" 로 정했습니다. 하지만 `__data` 가 실패하면 그 절을 참조하는 함수는 모두 DIFF 가 됩니다(`l1_sparc.py:311–312`). 그대로는 쓸 수 없는 기준이었습니다.
- ④ "나머지는 `static`" 은 원본 소스에 대한 확인되지 않은 주장입니다. 확인된 것은 원본에 기호가 없다는 것뿐입니다.
- ⑤ NeXTMach 인용 1612–1626 행은 일부만 가리켰습니다. 조건 1610 행, 호출 1618 행, `else` 1633 행입니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 기초 사실(줄 수·SHA·크기·차이 둘·명령 393/394·`318.err` 0 B·의존 142·남은 27·m68k 15) | 내 `facts1–3.py` 와 의존 비교 python 출력 | ✅ |
| 호출 수는 `ret` 를 빼면 19/21, 13/17 | 내 python: 원본 `call` 19·13, 객체 21·17, `jmpl` 단어 0x81c7e008 | ✅ 내 오류 ① |
| `u01` 은 `if` 와 호출을 함께 감싸고 `uiomove` 는 밖(m68k 399–407 행 꼴) | m68k 덮어쓰기 diff 열람(398a399…403a407) | ✅ |
| `u02` 51 → 26 줄, 공백 줄 1670·1680·1684·1686 은 같은 변환으로, 1664 는 버림; 줄 수 u01 1,813·u02 1,788; 편집은 원 줄 번호로 | 줄 출력 열람, 내 python(1813, 1788) | ✅ |
| `numBytes`·`error`(1539 행) 선언은 남김 | 설계(편집 범위를 넓히지 않음) | ✅ |
| 시작 0xf005138c 는 `exact=0` 후보 안의 위쪽 끝; 원본 연산 표 32 번 항목(0xf010f1e0)이 그 주소를 가리킴 | `sparc-objects.tsv:150`, 내 python(`0xf010f1e0 -> 0xf005138c`) | ✅(배치 가설로 적음) |
| `compare()` 함수 판정은 데이터 실패를 물려받음; `func_report` 는 원본 이름 없는 함수를 뺌 | `l1_sparc.py:299–325`·`m5_sparc_probe.py:317–319` 열람 | ✅ 내 오류 ③ |
| `_wakeup` 3 대 5, 직접 갈래를 빼면 꼬리 공유가 돌아올 수 있음(예측 못 함) | `inode.h:271` 매크로, 원천 `IUNLOCK` 6 곳(내 python) | ✅(컴파일로 판정) |
| `__data` 연산 표 132 B·재배치 33·`_stickyhack` 140·`_dosymlink` 180; 341 B 예상은 맞음 | 내 python(재배치 33, 최대 주소 128), `facts3.py` 출력 | ✅ 내 오류 ② |
| 원본 `static` 은 확인 불가 | 원본 기호표 열람(기호 둘뿐) | ✅ 내 오류 ④ |
| NeXTMach 1610·1618·1633 행 | 그 줄 열람 | ✅ 내 오류 ⑤ |
| 기호 관문: 텍스트 36·데이터 3·COMMON 17, 미정의 59 → 57 → 56 | 내 python(36·3·17·59); 바꿀 기호를 쓰는 줄은 400·403·1648 행뿐(grep) | ✅ |
| stderr 는 비어 있어야 함(대조가 0 B) | `318.err` 0 B | ✅ |
| 무결성·전체 해시·함수 진단·재배치 범위 기록, 한계 문구 | 설계 | ✅ |

### 856.5 결과(2026-11-15; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-ufsvn-20261115.json`)
내 오류(먼저): 이번 절의 실행·판정에서 새로 찾은 내 오류는 없습니다. 계획 단계의 오류 ①–⑤ 는 856.4 에 적었습니다.
- **스테이지** `m5p856-u01`·`m5p856-u02`(매니페스트 `9d327d8c…`): `m3p855-stage` 와 경로가 같고, 다른 파일은 `ufs_vnodeops.c` 하나입니다(1,813 줄·1,788 줄).
- **도구**: 새 `m5_sparc_ufsvn.py`(`stage`·`cmd`·`compare`; 순수 부분 `edit`·`symbol_gate`)와 `test_m5_sparc_ufsvn` 4/4 를 두었습니다. 시험은 두 편집의 자리·줄 수·구간 밖 불변, 앵커 이동·구간 밖 이름·없는 변형 거부, 기호 관문의 정의 더·덜·종류·절 바뀜·미정의 더·덜 거부를 다룹니다. 공유 도구는 바꾸지 않았습니다.
- **run** `m5p856-sparc-u01`·`-u02`: 명령은 `m3p815-cc.cmd:393` 에서 `-o` 만 바꾼 것입니다. 둘 다 종료 0, stderr 0 B 입니다. 백엔드 지문은 앞뒤가 같고 §855 와도 같습니다. `tools.actual` 은 `m3p832-cc` 와 같습니다.
- **판정**(미리 정한 기준 모두 충족):
  - `u01`(진단, `355bbded…`): `__text` 10,072 B(= 10,132 − 60)입니다. 0xf005138c 에 두면 `ufs_pagein` 앞 함수 33 개(`rwip` 1,424 B 포함)의 바이트 차이·참조 다름이 모두 0 입니다. 차이는 `ufs_pagein` 과 그 뒤(밀림)뿐입니다. 미정의 57 입니다.
  - `u02`(지지, `29149a0e…`): L1 **사유 없는 OBJECT_MATCH** 입니다. `compare()` 배치는 `__TEXT,__text` 0xf005138c(기호 `_rdwri`·`_ufs_nlinks` 로)·`__DATA,__data` 0xf010f160, 절은 `__text` 9,808 B·`__data` 341 B 입니다. 기호 관문을 통과했습니다(정의 39·COMMON 17 그대로, 미정의 56). 직접 갈래를 빼자 `IUNLOCK` 꼬리 공유도 원본처럼 나왔습니다.
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다(`44ca99b2…`; 도구 `48194512…`).
  - 독립 검증 `scratch/p856/verify856.py`(`gen_verify856.py` 로 만듦, 프로젝트 도구를 들이지 않음) 16 항목이 모두 통과했습니다.
    - 두 스테이지 글을 07 본 파일에서 직접 만들어 같음, 명령 줄·stderr·도구·지문을 확인했습니다.
    - `u02` 의 재배치 값을 풀어 `__text`(재배치 519)·`__data`(33) 전체가 원본과 낱말째 같습니다.
    - 기호 집합을 확인했고, 원본 기호표 전체에 세 기호가 없으며, 원본 연산 표 32 번 항목이 0xf005138c 를 가리킵니다.
- **해석과 한계**:
  - SPARC 183.34 의 `ufs_vnodeops` 에는 i386 디렉터리 바이트 교환(m68k 와 같음, 계획 449)과 `ufs_pagein` 의 `breadDirect` 갈래(SPARC 만, §851·§854 와 같음)가 없습니다.
  - 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다. 0xf005138c 는 §803 시작 후보의 위쪽 끝이며, 이 객체가 거기서 원본과 같다는 것을 보인 것입니다.
- **집계는 바뀌지 않습니다**(07 불변; 169 + 23 + 2, 남은 27). 반영하면 OBJECT_MATCH 170, 남은 26 이 됩니다. 반영하면 D204 의 남는 의무(`ufs_pagein` 의 `breadDirect` 호출)도 풀립니다. 07 반영 꼴은 사용자 결정입니다.

## 857. M5-SPARC-40 — D205: `ufs_vnodeops.c` 의 SPARC 꼴(§856 `u02`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만)

### 857.1 사실(python·열람)
- **D205**(사용자 확정): `07_kernel/v183.34/sparc/src/bsd/ufs/ufs_vnodeops.c` = 07 본 파일 + §856 `u02` 의 두 곳. 공통 덮어쓰기는 만들지 않습니다. 07 본 트리와 m68k 덮어쓰기(계획 449)는 바꾸지 않습니다. 같은 꼴의 선례는 §853(D203)입니다.
- **07 본 파일** `07_kernel/src/bsd/ufs/ufs_vnodeops.c`(1,809 줄, SHA `f3c84118…`; PROVENANCE 570 행 `nextmach`, NeXTMach `f6bdb9c3…` `mk-108.1/ufs/ufs_vnodeops.c`, 고지는 파일 안).
- **SPARC 덮어쓰기 트리** `src/bsd/ufs/` 에는 `ufs_dsort.c` 만 있습니다. `SPARC_C` 는 여덟 파일(… 853·855)이고, `stage_sparc.py` 의 마지막 계획은 855(관문 29)입니다.
- **§856 `u02`**: 스테이지 `m5p856-u02`(1,788 줄), 객체 `P856_u02__V815__L2_158__ufs_vnodeops.o`(`29149a0e…`)가 사유 없는 OBJECT_MATCH, 배치 0xf005138c·0xf010f160.
- **다시 들일 몸**: 07 1665–1689 행 25 줄 가운데 비지 않은 줄 21, 빈 줄 4(앞 탭을 빼면 빈 줄이 되는 1670·1680·1684·1686 행; python).
- **남는 호출**(SPARC 스테이지 전수, python): 반영 뒤 `breadDirect` 를 가리키는 곳은 `nfs_vnodeops.c:2227` 의 주석과 `vfs_bio.c` 의 `#ifndef sparc` 안뿐입니다. 그래서 D204 의 의무가 풀립니다. (반영 뒤에는 새 주석 줄 1644 행에도 낱말이 남지만 호출은 아닙니다.) `byte_swap_dir_block_in/out` 은 `ufs_dir.c`(남은 객체)에서 선언 2(75–76 행)·호출 10 곳이 남습니다. 그 정의 파일 `ufs_byte_order.c` 는 스테이지에는 있으나 SPARC 컴파일 줄이 없습니다. 이것은 링크 전 의무로 남깁니다(이번 절 밖).
- **집계 기준**(python): `verdicts_now()` + §848·§850·§855 `changed`; CBI = §825 + `miniMon` + `nfs_vnodeops`. `V815__L2_158__ufs_vnodeops.o` 는 NOT_MATCH, CBI·L1_RESOLVED 에 없음. 169/23/2/27 → 반영 시 170/23/2/26.
- 기록 줄 수: PROVENANCE 1305, MODIFICATIONS 840, `v183.34/README.md` 60.

### 857.2 방법
1. **07 파일**(`ufsvn_build(main)`; `u02` 와 같은 줄 수 1,788):
   - 399–400 행과 402–403 행을 각각 `#ifndef\tsparc\t/* plan 857 (SPARC): i386 directory byte swap (plan 217) not in the SPARC original (plan 856) */` … `#endif\t/* plan 857 (SPARC) */` 로 감쌉니다(끼운 줄 4).
   - 1640–1690 행을 `\t\t/* plan 857 (SPARC): the buffer-cache read only, no breadDirect branch (plan 856) */` + 1665–1689 행을 앞 탭 하나 뺀 25 줄로 바꿉니다. 비지 않은 21 줄에 꼬리 `\t/* plan 857 (SPARC) */` 를 붙이고(§853 선례), 빈 줄 4 는 그대로 둡니다. 표지 줄은 모두 26 입니다.
   - 차이 `06_reconstruction/evidence/sparc-ufs_vnodeops.diff`(`diff -u --label`).
   - `PROVENANCE.tsv` 1 행(1305 → 1306; 일곱 칸): `nextmach+derived` / NeXTMach URL·전체 리비전 `f6bdb9c3268f0eadc545d41bcc0564453b17001e` + 07 본 파일 경유 SHA + D013·D024·D205 / `mk-108.1/ufs/ufs_vnodeops.c:258`(`rwip`)·`:1493`(`ufs_pagein`) / 고지는 파일 안, 물려받은 작성 줄은 그대로, 새로 쓴 것은 감싸는 줄·주석 줄과 표지 꼬리뿐(D024; 다시 들인 몸은 새 글이 아님) / 편집 설명·근거·차이 파일·덮어쓰기 SHA / §856·§857 기록.
   - `MODIFICATIONS.md` 1 행(840 → 841). `v183.34/README.md`: 46 행의 `vfs_bio` 문장 가운데 "`ufs_pagein` 이 아직 `breadDirect` 를 부르므로…" 를 "계획 857 의 `ufs_vnodeops` 덮어쓰기로 풀림" 으로 고치고, `ufs_vnodeops` 문장 하나(`ufs_dir` 의 바이트 교환 의무 포함)를 더합니다. HANDOFF·STATUS 의 '반영 결정 대기' 문구를 고칩니다. `m5_sparc_ufsvn.py` 머리의 '07 unchanged' 를 탐침(§856) 한정으로 고칩니다.
2. **`stage_sparc.py --plan 857`**:
   - `SPARC_C` 에 `'src/bsd/ufs/ufs_vnodeops.c': 857`, `STAGE_855`.
   - `ufsvn_build(main_text)`(앵커 모두 단정) · `ufsvn_restore(overlay, main)`(덮어쓰기 = build 전체 바이트 단정이면 main).
   - `precheck_857`: 비교 스테이지 `m3p855-stage`, 경로 같음, 다른 파일은 `ufs_vnodeops.c` 하나, build 단정; 감싸는 줄·주석 줄을 §856 의 줄로 통째 바꾸고 정확한 꼬리를 뗀 글이 §856 `u02` 스테이지 파일과 같음; 출처가 SPARC 덮어쓰기.
   - 관문: 855 관문 29 개 + `sparc855`, 모두 30 개(`((855, STAGE_855),)` 를 `PLAN >= 857` 로). 선택 두 곳, 허용 목록, 머리 설명. 스테이지 `m3p857-stage`.
3. **run** `m3p857-cc`: `m3p815-cc.cmd:393` 에서 `-o` 만 `stage/V857__L2_158__ufs_vnodeops.o`. 지문 앞뒤(§856 지문과 같아야 함), LOCK, `collect`.
4. **판정**(미리 정함; `m5_sparc_ufsvn.py` 에 `adopt-cmd`·`adopt-compare`):
   - run 무결성, 종료 0, stderr 0 B(§856 `u02` run 과 같음), `tools.actual` 이 §856 `u02` run·`m3p832-cc` 와 같음.
   - 새 객체가 §856 `u02` 객체와 파일째 같음(주석·꼬리만 다르고 줄 수·자리가 같다고 보나 실제 컴파일로 판정).
   - L1(`compare()` 직접): 사유 없는 OBJECT_MATCH, 배치 0xf005138c·0xf010f160.
   - 매니페스트(계획 857, 사전 검사 3 개 참, 출처), 관문 30 개(이름 집합 = §855 이름 + `sparc855`), PROVENANCE·MODIFICATIONS.
   - **재집계**(python): `verdicts_now()` + §848·§850·§855 `changed`(이전 값 단정, `apply_changes`), CBI 는 `m5_sparc_vfsbio.cbi_now`. 169/23/2/27 → 170/23/2/26.
   - 기록 `09_validation/reconstruction/m5-sparc-ufsvn-adopt-20261115.json`(소비한 기록·도구 해시와 한계 포함). 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험: `ufsvn_restore` 의 누락·중복·표지 줄 변조·꼬리 빠짐·표지 줄 옮김·표지 없는 줄 변조·빈 줄 표지·추가 표지·build 앵커 변조·07 변경 거부, `SPARC_C` 857 문턱, 정규화 차례(꼬리를 먼저 떼면 다름). 재집계 시험: §855 변경을 빼면 다름, 두 번 적용하면 거부.
   - 회귀(출력은 `scratch/p857/` 에만): §837·§841·§846·§848·§850·§853·§855 `adopt-compare`, §854·§856 `compare`(도구 SHA 칸 말고 같음).
   - 독립 검증 `scratch/p857/verify857.py`: 덮어쓰기를 07 본 파일에서 직접 만들어 같음, 표지 교체·꼬리 뗀 글 = `u02` 스테이지 파일, 차이 파일 재생성, 스테이지·명령 줄·stderr·지문, 객체 = `u02` 객체, 재배치 값을 풀어 원본과 낱말째, 자체 재집계, 관문 30, 기록 줄 수(백업 + 1), SPARC 스테이지에 `breadDirect` 호출이 남지 않음(`\bbreadDirect\s*\(` 가 `#ifndef sparc` 안의 `vfs_bio.c` 밖에 없음). `verify856` 은 '덮어쓰기 없음' 확인(68 행) 하나만 실패하고 나머지 15 개가 통과함을 봅니다(이전 전제가 바뀐 것뿐).

### 857.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, `ufs_dir` 등 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 857.4 codex 검토와 재검증(작업 `kya4yxtsz`, 2026-11-15)
내 오류(먼저):
- ① `ufs_dir.c` 에서 `byte_swap_dir_block_in/out` 을 "12 곳에서 부름" 이라고 적었습니다. 75–76 행은 선언이고, 실제 호출은 10 곳입니다.
- ② `ufs_byte_order.c` 를 "SPARC 빌드에 없음" 이라고 적었습니다. 정확히는 스테이지에는 있고(매니페스트), 컴파일 줄이 없습니다.
- ③ 반영 뒤 `breadDirect` 낱말이 남는 곳에서 새 주석 줄(`ufs_vnodeops.c` 1644 행)을 빠뜨렸습니다. 호출은 남지 않습니다.
- ④ `v183.34/README.md:46` 의 `vfs_bio` 문장("`ufs_pagein` 이 아직 `breadDirect` 를 부름")은 덧붙이지 말고 고쳐야 하는데, 계획에 그렇게 적지 않았습니다. 또 §856 독립 검증의 '덮어쓰기 없음' 확인(`verify856.py:68`)이 반영 뒤에는 실패하는 이전 전제라는 것도 적지 않았습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 줄 수 1,788·표지 26·몸 21 + 4(1670·1680·1684·1686)·기록 줄 수·`SPARC_C` 8·관문 29 → 30 | 내 python 모의(`lines 1788 marked 26`), 앞의 사실 수집 출력 | ✅ |
| 사전 검사는 통째 줄 바꿈 다음에 꼬리 떼기(반대면 다름) | 내 python 모의(`True` / `False`) | ✅ |
| 객체가 `u02` 와 파일째 같을 것(STABS 1,951, 같은 원천 이름) | §853·§855 선례; 실제 컴파일로 판정 | ✅(판정 기준으로 둠) |
| `ufs_dir.c` 는 선언 2(75–76) + 호출 10 | `sed -n 74,77p` 와 내 python(이름 뒤 `(` 가 있는 줄 12 개) | ✅ 내 오류 ① |
| `ufs_byte_order.c` 는 스테이지에 있고 컴파일 줄 없음 | 매니페스트 python, `grep -c ufs_byte_order m3p815-cc.cmd` → 0 | ✅ 내 오류 ② |
| `breadDirect` 가 새 주석 줄 1644 에도 있음(호출 아님) | `m5p856-u02` 1644 행 열람 | ✅ 내 오류 ③ |
| 재집계: §848·§850·§855 `changed` 를 한 번씩, CBI 는 `cbi_now` | 857.1 의 내 python 출력(169/23/2/27) | ✅ |
| 회귀: §856 `compare` 의 도구 SHA 는 바뀜, 기존 기록은 덮지 않음 | `m5_sparc_ufsvn.py` 의 `tools` 칸(자기 해시) 열람 | ✅ |
| `verify856.py:68` 은 반영 뒤 실패(이전 전제) | 그 줄 열람 | ✅ 내 오류 ④ |
| NeXTMach `rwip` 258 행·`ufs_pagein` 1493 행을 PROVENANCE 에 | 두 줄 열람 | ✅ |
| README 46 행의 `vfs_bio` 의무 문장을 고침, HANDOFF·STATUS, 도구 머리의 '07 unchanged' 를 탐침 한정으로 | 설계 | ✅ 내 오류 ④ |
| 시험: 정규화 차례, §855 변경 빠짐·두 번, CBI 서로소 | 설계 | ✅ |

### 857.5 결과(2026-11-15; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-ufsvn-adopt-20261115.json`)
내 오류(먼저):
- ① `precheck_857` 의 표지 자리 단정을 399·405 / 402·408 로 적었습니다. 실제 자리는 399·404 / 402·407 입니다. 스테이지를 만들기 전에 python 으로 실제 자리를 계산해 찾았고 고쳤습니다.
- ② PROVENANCE 행에 "the x86 original has both forms of the 07 file" 이라는 뜻이 분명하지 않은 글을 썼습니다. 쓴 직후 "has the 07 form" 으로 고쳤습니다.
- ③ 독립 검증의 `verify856` 확인이 실패 줄을 `FAIL` 로 시작하는 줄로 골라, 요약 줄 `FAILURES 15 / 16` 까지 세었습니다. `FAIL `(빈칸)로 고쳐 다시 돌렸습니다.
- 계획 단계의 오류 ①–④ 는 857.4 에 적었습니다.
- **07 파일**:
  - `07_kernel/v183.34/sparc/src/bsd/ufs/ufs_vnodeops.c`(1,788 줄, SHA `40b16399…`) = `ufsvn_build(07 본 파일)` 입니다. 표지 `plan 857 (SPARC)` 26 줄(감싸는 줄 4, 주석 줄 1, 다시 들인 몸의 비지 않은 21 줄)입니다. 차이는 `06_reconstruction/evidence/sparc-ufs_vnodeops.diff`(102 줄)입니다.
  - `PROVENANCE.tsv` 1306 줄(`nextmach+derived`, 일곱 칸, NeXTMach `:258`·`:1493`), `MODIFICATIONS.md` 841 줄, `DECISIONS.md` D205 를 고쳤습니다.
  - `v183.34/README.md` 는 `vfs_bio` 문장의 '아직 `breadDirect` 를 부름' 을 '계획 857 로 풀림' 으로 고치고, `ufs_vnodeops` 문장(`ufs_dir` 의무 포함)을 더했습니다.
  - 07 본 트리는 그대로이고(`git status` 0), 공통 덮어쓰기는 없으며, m68k 덮어쓰기도 그대로입니다.
- **도구**:
  - `stage_sparc.py --plan 857`: `SPARC_C` 등록, `STAGE_855`·`UV_*`, `ufsvn_build`·`ufsvn_restore`·`ufsvn_probe_form`·`precheck_857`(표지 자리 단정 포함), 관문 `sparc855`, 선택·허용 목록, 머리 설명을 고쳤습니다.
  - `m5_sparc_ufsvn.py`: `adopt-cmd`·`adopt-compare`, `changes_857`, 머리 설명(탐침 한정 '07 unchanged')을 고쳤습니다.
  - 시험: `test_stage_sparc` 14/14(`ufsvn_restore` 의 누락·중복·표지 줄 각각 변조·꼬리 빠짐·표지 줄 자리 바꿈·표지 없는 줄 변조·빈 줄 표지·추가 표지·build 앵커 두 곳 변조·07 변경 거부, 정규화 차례, 857 문턱), `test_m5_sparc_ufsvn` 5/5(§855 변경 빠짐은 다름, 두 번 적용은 거부). 그 밖의 SPARC 시험도 모두 통과했습니다.
- **스테이지·관문**: `m3p857-stage`(파일 891, 사전 검사 3/3)를 만들었습니다. 관문 30 개가 모두 참이고, 이름 집합 = §855 이름 + `sparc855` 입니다.
- **run** `m3p857-cc`: 명령은 `m3p815-cc.cmd:393` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 0 B 입니다. 지문은 앞뒤가 같고 §856 과도 같습니다. `tools.actual` 은 §856 `u02` run·`m3p832-cc` 와 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`): 새 객체 `V857__L2_158__ufs_vnodeops.o` 가 §856 `u02` 객체와 파일째 같습니다(`29149a0e…`, STABS 포함). L1 은 사유 없는 OBJECT_MATCH, 배치는 0xf005138c·0xf010f160 입니다. 매니페스트·출처·관문 이름 집합·PROVENANCE·MODIFICATIONS 가 맞습니다.
- **집계.** OBJECT_MATCH 169 → **170**(`ufs_vnodeops`) + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2 입니다. 남은 것은 **26** 입니다(바이트 차이 6 · 그 밖 20).
- **D204 의무**: SPARC 스테이지에서 `breadDirect(` 가 나오는 곳은 `vfs_bio.c` 의 `#ifndef sparc` 안뿐입니다(독립 검증). 이로써 의무가 풀렸습니다. 새로 남는 링크 전 의무는 `ufs_dir.c` 의 `byte_swap_dir_block_in/out` 호출 10 곳입니다(정의 파일 `ufs_byte_order.c` 에 SPARC 컴파일 줄이 없음).
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 고친 도구로 §837·§841·§846·§848·§850·§853·§855 `adopt-compare` 와 §854·§856 `compare` 를 다시 돌리면 도구 SHA 칸 말고 같습니다(출력은 `scratch/p857/re*.json`).
  - 독립 검증 `scratch/p857/verify857.py`(프로젝트 도구를 들이지 않음) 16 항목이 모두 통과했습니다. 덮어쓰기 직접 구성, 정규화 차례대로의 `u02` 대응, 차이 파일, 스테이지, `breadDirect` 호출 전수, 명령·stderr·지문·도구, 객체 = `u02` 객체, 재배치 값을 풀어 원본과 낱말째, 자체 재집계(변경 기록 12 개), 관문 30, 기록 줄 수를 확인했습니다. `verify856` 은 이전 전제('덮어쓰기 없음') 하나만 실패하고 15 개가 통과합니다.
- **한계**: 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다. m68k·x86 은 컴파일하지 않았고, 그 스테이지가 그대로임을 관문으로 보였습니다.

## 858. M5-SPARC-41 — `ufs_dir` 의 i386 디렉터리 바이트 교환(계획 355·370)이 SPARC 원본에 없음을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만)

### 858.1 사실(python·열람; `scratch/p858/facts1.py`·`facts2.py`, 출력 `_sizes.out`·`_calls.out`)
- **소스**: SPARC 는 07 본 파일 `07_kernel/src/bsd/ufs/ufs_dir.c`(1,631 줄, SHA `8a403589…`; PROVENANCE 1014 행 `nextmach`)를 컴파일합니다. 공통·SPARC 덮어쓰기는 없고, m68k 덮어쓰기(계획 451)는 SPARC 에 쓰이지 않습니다. `m3p857-stage` 의 파일은 07 본 파일과 같습니다.
- **지금 SPARC 객체** `V815__`·`V832__L2_308__ufs_dir.o`(같은 SHA `392892ae…`; 의존 54 개가 `m3p832-stage`·`m3p857-stage` 에서 같음, python): `__text` 8,328 B · `__data` 449 B. L1 `NOT_MATCH`, 사유 `__TEXT,__text: unverified` 하나이고, 데이터는 기호로 0xf010e9f0 에 놓입니다.
- **원본**: M2 후보 `sparc-141`(`sparc-objects.tsv:144`)는 [0xf004b108, 0xf004d11c) 8,212 B, 끝 확정(`exact` 1)입니다. §804 표의 `sparc-141` 함수 16 개가 끊김 없이 이어집니다.
- **함수별 크기**(python, `facts2.py`; `facts1.py` 의 대조표는 도우미를 빼지 않아 한 칸 밀려 있음): 객체 첫 함수 `_brelse_and_swap`(40 B)은 원본에 없습니다. 이것을 빼고 차례대로 맞대면 이름 있는 원본 함수와 이름이 모두 맞습니다. 크기가 다른 것은 아홉입니다. `dirlook`·`dircheckforname`·`dirrename`·`dirfixdotdot`·`diraddentry`·`dirmakedirect`·`dirremove`·`dircheckpath` 가 각 +8, `blkatoff` 가 +12 입니다. 40 + 76 = 116 = 8,328 − 8,212 입니다.
- **호출**(`_calls.out`): +8 인 여덟 함수는 단독 `_byte_swap_dir_block_out` 호출 하나씩을, `blkatoff` 는 `_byte_swap_dir_block_in` 하나를 지닙니다. `_brelse_and_swap` 은 `dirlook` 등에서 불립니다.
- **원본 기호표**: SPARC 에는 `_brelse_and_swap`·`_byte_swap_dir_block_in/out` 이 없습니다(기호 부재만으로 같은 일을 하는 이름 없는 코드의 부재가 증명되지는 않음; 크기 셈과 컴파일로 판정). `_dirlook`(0xf004b108)·`_blkatoff`(0xf004cbe8)·`_mastertemplate`(0xf010e9f0)·`_dirchk`(0xf010ea08)는 있습니다.
- **07 의 바이트 교환 줄**(python): 도우미 정의 78–91 행(주석 포함; 84 행 `brelse_and_swap(bp)`), 그 호출 8 곳(169·270·491·544·633·857·1367·1607 행), 선언 75–76 행, 단독 호출 `byte_swap_dir_block_out` 9 곳(88 행은 도우미 안, 밖은 226·613·718·815·915·1195·1321·1587 행)·`byte_swap_dir_block_in` 1 곳(1406 행).
- **m68k 선례(계획 451)**: m68k 덮어쓰기는 도우미 정의(78–91 행)를 `#ifndef m68k` 로 빼고, 91 행 뒤 `#if m68k` 묶음에 매크로 셋(`brelse_and_swap(bp)` → `brelse(bp)`, 두 교환 → 빈 매크로)을 둡니다(끼운 줄 7). 그 결과 m68k 는 OBJECT_MATCH 였습니다(§451.2). NeXTMach `mk-108.1/ufs/ufs_dir.c` 에는 교환이 없고, 그 자리는 `brelse(x)` 입니다(§451).
- **기호**(대조, python): SECT 20(텍스트 17 + 데이터 3: `_mastertemplate` 0·`_dirchk` 24·지역 `_serialize_flag.40` 397)·COMMON 12·UNDF 32. 지역 기호의 꼬리 번호는 함수를 빼면 바뀔 수 있습니다(m68k: `.34` → `.32`, 둘 다 오프셋 28). `__data` 449 B(= 112·4 + 1)는 이미 원본 0xf010e9f0 과 같습니다(L1 사유 없음).
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:134`(`-c`; 135 행은 `-M`). 대조 stderr `m3p815-cc/out/_log/132.err` 는 0 B 입니다.
- **링크 의무**(§857): 이 객체를 맞추면 SPARC 에서 `byte_swap_dir_block_in/out` 호출이 사라져 그 의무도 풀립니다(반영 뒤 판정).

### 858.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_ufsdir.py`; §854·§856 의 짜임; 07 변경 없음)
1. **변형**(실행 전 고정, 하나): `d01` = 계획 451 의 m68k 꼴을 SPARC 로 둡니다. 77 행 뒤에 `#ifndef\tsparc\t/* plan 858 (SPARC): i386 directory byte swap helper (plan 355) not in the SPARC original */`, 91 행 뒤에 `#endif\t/* plan 858 (SPARC) */` + `#if\tsparc\t/* plan 858 (SPARC): no directory byte swap; NeXTMach brelse() at the plan 355 call sites */` + 매크로 셋(각 줄 표지) + `#endif\t/* plan 858 (SPARC) */` 를 넣습니다(끼운 줄 7, 1,638 줄).
2. **스테이지** `08_build/runs/tools/m5p858-stage` = `m3p857-stage` 사본 + `ufs_dir.c` 한 파일만(단정, 매니페스트).
3. **run** `m5p858-sparc-1`: `m3p815-cc.cmd:134` 에서 `-o` 만 `stage/P858__L2_308__ufs_dir.o`. 지문 앞뒤(§857 지문과 같아야 함), LOCK, `collect`.
4. **판정**(미리 정함):
   - 관문: run 무결성(`DONE`, `FAILED` 없음, 입력·도구 목록 같음, 스테이지, `-o` 만 다른 명령), 종료 0, stderr 0 B(대조와 같음), `tools.actual` 이 `m3p832-cc` 와 같음, 대조 객체·이미지 SHA.
   - 기호 관문(대조와 이름으로): 텍스트 정의 = 대조 17 − `_brelse_and_swap`(16), 외부 데이터 정의 `_mastertemplate`·`_dirchk` 그대로(같은 오프셋), 지역 데이터 하나는 `_serialize_flag.<수>` 꼴·비외부·같은 절·같은 오프셋이면 꼬리 번호가 달라도 통과, COMMON 12 는 이름·값(크기) 그대로, 미정의 = 대조 32 − 두 교환 기호(30), 절은 `__text`·`__data` 둘.
   - 지지: `compare()`(배치는 기호로, `placements` 를 직접 씀)가 사유 없는 OBJECT_MATCH, `__text` 8,212 B 가 0xf004b108, `__data` 449 B 가 0xf010e9f0.
   - 지지 안 되면 함수별 바이트·참조 차이와 호출을 남기고, 다음 변형은 결과를 보고 다시 계획합니다.
5. **m68k·x86 은 컴파일하지 않습니다.** m68k 는 계획 451 의 덮어쓰기를 이미 쓰고, x86 원본은 교환을 지닙니다. 07 반영 꼴은 사용자 결정입니다.
6. **기록** `09_validation/reconstruction/m5-sparc-ufsdir-20261115.json`(전체 해시·지문·명령·배치·함수 진단, 한계 '바이트가 같다고 원본 소스 표기가 증명되지 않음'). 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험(`test_m5_sparc_ufsdir.py`): 편집 자리·줄 수, 앵커 변조·이동 거부, 구간 밖 줄 불변. 기호 관문의 거부: 정의 더·덜, 지역 기호의 다른 이름·외부·다른 오프셋, COMMON 크기 바뀜, 미정의 더·덜, 다른 절.
   - 독립 검증 `scratch/p858/verify858.py`(프로젝트 도구를 들이지 않음): 스테이지 글 직접 구성, 명령 줄, 지문, 재배치 값을 대상까지 풀어 `__text`(0xf004b108)·`__data`(0xf010e9f0) 전체가 원본과 같음. 마지막 부분 낱말은 절 안 바이트만 비교합니다(앞 절 검증기는 절 끝 너머 1–3 B 까지 읽었음; 더 엄격한 쪽이라 거짓 통과는 없었음). 원본 기호표에 세 기호가 없음도 봅니다.

### 858.3 하지 않는 것
- 07 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 858.4 codex 검토와 재검증(작업 `k9q854f2o`, 2026-11-15)
내 오류(먼저):
- ① `facts1.py` 의 함수 대조표는 도우미 `_brelse_and_swap` 을 빼지 않고 맞대서 원본 칸이 한 칸 밀려 보였습니다. 결론은 `facts2.py`(도우미를 빼고 맞댐)에서 냈지만, 대조표 자체가 틀린 꼴이었습니다.
- ② 기호 관문에 '데이터 정의 3 그대로(이름째)' 를 넣었습니다. 지역 기호 `_serialize_flag.N` 의 꼬리 번호는 함수를 빼면 바뀔 수 있습니다. m68k 에서 `.34` → `.32` 로 바뀐 것을 확인했으므로, 이 조건은 틀린 불변식입니다.
- ③ 앞 절 독립 검증기(§854–§857)의 낱말 비교는 크기가 4 의 배수가 아닌 절에서 마지막 부분 낱말을 4 B 로 읽어, 절 끝 너머 1–3 B 까지 비교했습니다(254 = 63·4 + 2, 341 = 85·4 + 1). 더 엄격한 쪽이라 거짓 통과는 없지만 정확하지 않았습니다. 이번 검증기는 절 안 바이트만 비교합니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 소스·대조·의존 54·명령 134/135·`132.err` 0 B | 858.1 의 내 python 출력 | ✅ |
| 경계 16 함수·차이 아홉(+8 여덟, +12 하나)·합 116 | 내 `facts2.py` 출력 | ✅ |
| `facts1.py` 대조표가 한 칸 밀림 | `_sizes.out` 열람(첫 줄 `_brelse_and_swap` 옆에 `_dirlook`) | ✅ 내 오류 ① |
| 원본 `_brelse` 직접 호출 12(0xf0024868); 기호 부재만으로는 같은 코드의 부재를 증명하지 못함 | NeXTMach `brelse(` 12(`grep -c`), `_brelse` 0xf0024868 는 §854 함수표 | ✅(한계로 적음) |
| `d01` 은 m68k 덮어쓰기와 같은 일곱 줄; 1,638 줄; 1586 행의 `if (bp) {` 안 | m68k diff 열람, 내 python(1631 + 7) | ✅ |
| NeXTMach 와의 비 교환 차이(`#if QUOTA`·초기화·분기 차례·`EISDIR`)는 m68k 에서도 그대로 맞음 | 내 diff 출력, §451.2 열람 | ✅(SPARC 는 실행이 판정) |
| 지역 `_serialize_flag` 꼬리 번호가 m68k 에서 `.34` → `.32` | 내 python: `W429__` `.34`·`F451__` `.32`, 둘 다 오프셋 28 | ✅ 내 오류 ② |
| `__data` 449 B 는 원본 0xf010e9f0 과 이미 같음, 449 = 112·4 + 1 | 내 python `divmod`; L1 사유에 `__data` 없음(858.1) | ✅ 내 오류 ③ 과 함께 |
| 무결성·전체 해시·진단·음성 시험 보강 | 설계 | ✅ |

### 858.5 결과(2026-11-15; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-ufsdir-20261115.json`)
내 오류(먼저): 실행 전에 대조 객체 SHA 를 앞 16 자로만 단정하도록 썼습니다. 컴파일 전에 전체 값으로 고쳤습니다. 계획 단계의 오류 ①–③ 은 858.4 에 적었습니다.
- **스테이지** `m5p858-stage`: `m3p857-stage` 와 경로가 같고, 다른 파일은 `ufs_dir.c` 하나입니다(1,638 줄). m68k 덮어쓰기와는 `m68k` → `sparc` 와 표지만 다릅니다(일곱 줄).
- **도구**: 새 `m5_sparc_ufsdir.py`(`stage`·`cmd`·`compare`; 순수 부분 `edit`·`symbol_gate`·`obj_symbols`)와 `test_m5_sparc_ufsdir` 3/3 을 두었습니다. 시험은 편집 자리, m68k 덮어쓰기와 같은 일곱 자리, 앵커 변조, 기호 관문 거부 11 가지(지역 기호의 다른 이름·외부·다른 오프셋, COMMON 크기, 다른 절 등)를 다룹니다. 공유 도구는 바꾸지 않았습니다.
- **run** `m5p858-sparc-1`: 명령은 `m3p815-cc.cmd:134` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 0 B 입니다. 지문은 앞뒤가 같고 §857 과도 같습니다. `tools.actual` 은 `m3p832-cc` 와 같습니다.
- **판정**(미리 정한 기준 모두 충족, `supported: true`, `gates_ok: true`):
  - 객체(`P858__…`)의 L1 은 **사유 없는 OBJECT_MATCH** 입니다. `compare()` 배치는 `__TEXT,__text` 0xf004b108·`__DATA,__data` 0xf010e9f0, 절은 `__text` 8,212 B·`__data` 449 B 둘입니다.
  - 기호: 텍스트 16(= 17 − `_brelse_and_swap`), 외부 데이터 `_mastertemplate` 0·`_dirchk` 24 그대로, 지역 `_serialize_flag.38`(대조 `.40`, 오프셋 397 그대로), COMMON 12(이름·크기 그대로), 미정의 30 입니다.
  - 함수 판정은 모두 MATCH 입니다. 07 의 비 교환 차이(`#if QUOTA`·초기화·분기 차례·`EISDIR`)도 SPARC 원본과 맞았습니다.
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 독립 검증 `scratch/p858/verify858.py`(프로젝트 도구를 들이지 않음) 11 항목이 모두 통과했습니다.
    - 스테이지 글을 직접 만들어 같음을 확인했고, m68k 덮어쓰기와 일곱 줄만 다릅니다. 명령 줄·stderr·도구·지문도 확인했습니다.
    - 재배치 값을 풀어 `__text`·`__data` 전체가 원본과 같습니다. 마지막 부분 낱말은 절 안 1 B 만 비교합니다. 사본 실험에서 절 안 마지막 바이트를 바꾸면 잡히고, 절 밖 바이트는 비교하지 않음을 확인했습니다.
    - 기호 집합을 확인했고, 원본 기호표 전체에 세 기호가 없습니다.
- **해석과 한계**: SPARC 183.34 의 `ufs_dir` 에는 i386 디렉터리 바이트 교환(계획 355·370)이 없습니다(m68k 계획 451 과 같음). 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다.
- **집계는 바뀌지 않습니다**(07 불변; 170 + 23 + 2, 남은 26). 반영하면 OBJECT_MATCH 171, 남은 25 가 되고, §857 의 링크 전 의무(`ufs_dir` 의 `byte_swap_dir_block_*` 호출)도 풀립니다. 07 반영 꼴은 사용자 결정입니다.

## 859. M5-SPARC-42 — D206: `ufs_dir.c` 의 SPARC 꼴(§858 `d01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만)

### 859.1 사실(python·열람)
- **D206**(사용자 확정): `07_kernel/v183.34/sparc/src/bsd/ufs/ufs_dir.c` = 07 본 파일 + §858 `d01` 의 7 줄. 공통 덮어쓰기는 만들지 않습니다. m68k 는 계획 451 의 자기 덮어쓰기를 그대로 쓰고, 07 본 트리는 바꾸지 않습니다. 같은 꼴의 선례는 §855(D204, 끼운 줄만 있는 덮어쓰기)입니다.
- **07 본 파일** `07_kernel/src/bsd/ufs/ufs_dir.c`(1,631 줄, SHA `8a403589…`; PROVENANCE 1014 행 `nextmach`, NeXTMach `f6bdb9c3…` `mk-108.1/ufs/ufs_dir.c`, 고지는 파일 안).
- **SPARC 덮어쓰기 트리** `src/bsd/ufs/` 에는 `ufs_dsort.c`·`ufs_vnodeops.c` 가 있습니다. `SPARC_C` 는 아홉 파일이고, `stage_sparc.py` 의 마지막 계획은 857(관문 30)입니다.
- **§858 탐침**: `m5p858-stage`(1,638 줄, 표지 `plan 858 (SPARC)` 7 줄), 객체 `P858__L2_308__ufs_dir.o`(`eb42c1a4…`)가 사유 없는 OBJECT_MATCH, 배치 0xf004b108·0xf010e9f0.
- **집계 기준**(python): `verdicts_now()` + §848·§850·§855·§857 `changed`; CBI = §825 + `miniMon` + `nfs_vnodeops`. `V815__L2_308__ufs_dir.o` 는 NOT_MATCH, CBI·L1_RESOLVED 에 없음. 170/23/2/26 → 반영 시 171/23/2/25.
- **링크 의무**(python): 전체 빌드 `m3p832-cc` 의 객체 221 개 가운데 `_byte_swap_dir_block_in/out`·`_breadDirect`·`_vnReadAhead`·`_brelse_and_swap` 을 정의하거나 참조하는 것은 `vfs_bio`·`ufs_vnodeops`·`ufs_dir`·`nfs_vnodeops` 넷뿐입니다. 셋은 이미 반영됐고(§853·§855·§857), 이번에 `ufs_dir` 를 반영합니다. 원천 글에는 `ufs_vnodeops.c` 의 `#ifndef sparc` 안, `ufs_dir.c` 의 매크로로 지워지는 자리, 컴파일 줄이 없는 `ufs_byte_order.c` 에 이름이 남으므로, 의무는 객체 기호로 판정합니다.
- 기록 줄 수: PROVENANCE 1306, MODIFICATIONS 841, `v183.34/README.md` 60.

### 859.2 방법
1. **07 파일**: 07 본 파일의 77 행 뒤에 `#ifndef\tsparc\t/* plan 859 (SPARC): i386 directory byte swap helper (plan 355) not in the SPARC original (plan 858) */`, 91 행 뒤에 `#endif\t/* plan 859 (SPARC) */` + `#if\tsparc\t/* plan 859 (SPARC): no directory byte swap; NeXTMach brelse() at the plan 355 call sites */` + 매크로 셋(각 줄 꼬리 `\t/* plan 859 (SPARC) */`) + `#endif\t/* plan 859 (SPARC) */` 를 넣습니다(표지 줄 7, 1,638 줄).
   - 차이 `06_reconstruction/evidence/sparc-ufs_dir.diff`(`diff -u --label`).
   - `PROVENANCE.tsv` 1 행(1306 → 1307; 일곱 칸): `nextmach+derived` / NeXTMach URL·전체 리비전 + 07 본 파일 경유 SHA + D013·D024·D206 / `mk-108.1/ufs/ufs_dir.c`(교환·도우미가 없고, 그 자리는 `brelse(x)`: 예 `:150`·`:471`·`:1376`, 모두 12 곳) / 고지는 파일 안, 물려받은 작성 줄은 그대로, 새로 쓴 것은 표지 7 줄뿐(m68k 계획 451 과 같은 꼴, D024) / 편집 설명·근거·차이 파일·덮어쓰기 SHA / §858·§859 기록.
   - `MODIFICATIONS.md` 1 행(841 → 842), `v183.34/README.md`: `ufs_vnodeops` 문장의 '`ufs_dir.c` 는 아직 … 따로 맞춥니다' 를 '계획 859 로 풀림' 으로 고치고 `ufs_dir` 문장 하나를 더합니다. HANDOFF·STATUS 의 '반영 결정 대기'·링크 의무 문구를 고칩니다.
2. **`stage_sparc.py --plan 859`**:
   - `SPARC_C` 에 `'src/bsd/ufs/ufs_dir.c': 859`, `STAGE_857`.
   - `ufsdir_restore(overlay, main)`: 덮어쓰기가 정확히 main 의 77 행 뒤 한 줄, 91 행 뒤 여섯 줄(정해진 글)이고 표지가 그 일곱뿐이면 main(바이트), 아니면 None(`vfsbio_restore` 꼴).
   - `precheck_859`: 비교 스테이지 `m3p857-stage`, 경로 같음, 다른 파일은 `ufs_dir.c` 하나; 끼운 줄을 떼면 07 본 파일; 끼운 일곱 줄을 §858 의 일곱 줄로 바꾸면 §858 스테이지 파일과 바이트째 같음; 출처가 SPARC 덮어쓰기.
   - 관문: 857 관문 30 개 + `sparc857`, 모두 31 개(`((857, STAGE_857),)` 를 `PLAN >= 859` 로). 선택 두 곳, 허용 목록, 머리 설명. 스테이지 `m3p859-stage`.
3. **run** `m3p859-cc`: `m3p815-cc.cmd:134` 에서 `-o` 만 `stage/V859__L2_308__ufs_dir.o`. 지문 앞뒤(§858 지문과 같아야 함), LOCK, `collect`.
4. **판정**(미리 정함; `m5_sparc_ufsdir.py` 에 `adopt-cmd`·`adopt-compare`; 탐침 상수와 동작은 그대로, 머리 설명의 '07 unchanged' 는 탐침(§858) 한정으로):
   - run 무결성(`output.manifest` 의 객체 SHA·크기가 수집된 객체와 같음 포함), 종료 0, stderr 0 B(§858 run 과 같음), `tools.actual` 이 §858 run·`m3p832-cc` 와 같음.
   - 새 객체가 §858 객체와 파일째 같음(표지 글만 다르고 줄 수·자리가 같다고 보나 실제 컴파일로 판정).
   - L1(`compare()` 직접): 사유 없는 OBJECT_MATCH, 배치 0xf004b108·0xf010e9f0.
   - 매니페스트(계획 859, 사전 검사 3 개 참, 출처), 관문 31 개(이름 집합 = §857 이름 + `sparc857`), PROVENANCE·MODIFICATIONS.
   - **재집계**(python): `verdicts_now()` + §848·§850·§855·§857 `changed`(이전 값 단정, `apply_changes`), CBI 는 `cbi_now`. 170/23/2/26 → 171/23/2/25.
   - 기록 `09_validation/reconstruction/m5-sparc-ufsdir-adopt-20261115.json`(소비한 기록·도구 해시와 한계). 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험: `ufsdir_restore` 의 누락·중복·표지 줄 각각 변조·끼운 자리 옮김·표지 없는 줄 변조·추가 표지·탐침 표지·07 변경 거부, `SPARC_C` 859 문턱. 표지 바꿈은 통째 줄로 합니다(번호만 바꾸면 첫 줄의 `(plan 858)` 글이 남음). 재집계 시험: §857 변경을 빼면 다름, 두 번 적용은 거부.
   - 회귀(출력은 `scratch/p859/` 에만): §837·§841·§846·§848·§850·§853·§855·§857 `adopt-compare`, §854·§856·§858 `compare`(도구 SHA 칸 말고 같음).
   - 독립 검증 `scratch/p859/verify859.py`: 덮어쓰기를 07 본 파일에서 직접 만들어 같음, 표지 교체 = §858 스테이지 파일, m68k 덮어쓰기와 일곱 자리만 다름, 차이 파일 재생성, 스테이지·명령 줄·stderr·지문, 객체 = §858 객체, 재배치 값을 풀어 원본과 같음(마지막 부분 낱말은 절 안 바이트만), 자체 재집계, 관문 30 → 31, 기록 줄 수(백업 + 1). **링크 의무 판정**: `m3p832-cc` 의 객체 221 개를 뒤 반영 run(`m3p834-cc`…`m3p859-cc`)의 객체로 단위마다 바꾼 '가장 새 객체' 목록(221, 예상 밖 키는 거부)에서 다섯 기호를 정의·참조하는 객체가 없음. 판정 범위는 이 목록이며, 링크 전체의 보증은 아닙니다. `verify858` 의 '덮어쓰기 없음' 전제 하나만 실패함.

### 859.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, 이전 검증 기록·run·스테이지 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 859.4 codex 검토와 재검증(작업 `k2ie0c8k0`, 2026-11-15)
내 오류(먼저):
- ① PROVENANCE 의 참조 칸을 경로만으로 적었습니다(AGENTS.md 의 path:line 요구). NeXTMach 의 `brelse(…)` 자리 `mk-108.1/ufs/ufs_dir.c:150`·`:471`·`:1376` 등을 적습니다.
- ② 링크 의무 판정을 '§832 객체 221 + 반영된 넷' 으로만 정했습니다. 그 사이 다른 반영 run(§834–§850)의 객체가 빠집니다. '단위마다 가장 새 객체' 목록으로 정하고, 예상하지 않은 키는 거부합니다.
- ③ run 무결성에서 `output.manifest` 의 내용(객체 SHA·크기)을 대조하지 않았습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 줄 수·SHA·기록 줄 수·`SPARC_C` 9·ufs 덮어쓰기 둘·관문 30 → 31 | 859.1 의 내 python·`ls` 출력, `gates.json` 30 | ✅ |
| 덮어쓰기 1,638 줄·표지 78·93–98 행·복원 = 07·통째 줄 바꿈 = §858 스테이지 | 내 python 모의(`1638 [78, 93, 94, 95, 96, 97, 98]`, `True`, `True`) | ✅ |
| 객체 파일째 같음은 컴파일로 판정 | §853·§855·§857 선례 | ✅ |
| 재집계 사슬(§848·§850·§855·§857 `changed`, §853 은 CBI 분류) 170/23/2/26 → 171/23/2/25 | 859.1 의 내 python 출력 | ✅ |
| 링크 의무: 단위마다 가장 새 객체로 판정, 예상 밖 키 거부 | `ls 08_build/runs/m3p8*-cc`(830–857 의 열두 run) | ✅ 내 오류 ② |
| `output.manifest` 에 객체 SHA·크기가 있음 | `m3p857-cc/output.manifest` 첫 줄 열람 | ✅ 내 오류 ③ |
| NeXTMach `brelse(` 자리 150·471·1376(모두 12) | 그 줄 열람, `grep -c` 12 | ✅ 내 오류 ① |
| §857 도구의 이전 `limits` 글·§858 탐침 상수는 바꾸지 않음 | 설계 | ✅ |
| `verify858` 은 '덮어쓰기 없음' 하나만 실패 | `verify858.py:68` 열람 | ✅ |
| HANDOFF 13 행 '마지막 D205' 가 낡음 | `sed -n 13p HANDOFF.md` | ✅ |
| 사전 검사 음성 시험(경로·차이·출처·탐침 글), 하지 않는 것에 이전 기록·run 보존 | 설계 | ✅ |

### 859.5 결과(2026-11-15; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-ufsdir-adopt-20261115.json`)
내 오류(먼저): 이번 절의 실행·판정에서 새로 찾은 내 오류는 없습니다. 계획 단계의 오류 ①–③ 은 859.4 에 적었습니다.
- **07 파일**:
  - `07_kernel/v183.34/sparc/src/bsd/ufs/ufs_dir.c`(1,638 줄, SHA `4c27007f…`) = 07 본 파일 + 표지 `plan 859 (SPARC)` 7 줄(77 행 뒤 하나, 91 행 뒤 여섯)입니다. m68k 덮어쓰기와 같은 일곱 자리에서만 다릅니다. 차이는 `06_reconstruction/evidence/sparc-ufs_dir.diff` 입니다.
  - `PROVENANCE.tsv` 1307 줄(`nextmach+derived`, 일곱 칸, NeXTMach `:150`·`:471`·`:1376` 등), `MODIFICATIONS.md` 842 줄, `DECISIONS.md` D206 을 고쳤습니다.
  - `v183.34/README.md` 는 `ufs_vnodeops` 문장의 링크 의무를 '계획 859 로 풀림' 으로 고치고, `ufs_dir` 문장을 더했습니다.
  - 07 본 트리는 그대로이고(`git status` 0), 공통 덮어쓰기는 없으며, m68k 덮어쓰기도 그대로입니다.
- **도구**:
  - `stage_sparc.py --plan 859`: `SPARC_C` 등록, `STAGE_857`·`UD_*`, `ufsdir_restore`·`ufsdir_probe_form`·`precheck_859`, 관문 `sparc857`, 선택·허용 목록, 머리 설명을 고쳤습니다.
  - `m5_sparc_ufsdir.py`: `adopt-cmd`·`adopt-compare`, `changes_859`, `manifest_entry`(`output.manifest` 대조), 머리 설명(탐침 한정 '07 unchanged')을 고쳤습니다.
  - 시험: `test_stage_sparc` 15/15(`ufsdir_restore` 의 누락·중복·표지 줄 각각 변조·끼운 자리 옮김·표지 없는 줄 변조·추가 표지·탐침 표지·07 변경 거부, 번호만 바꾼 꼴은 탐침 꼴이 아님, 859 문턱), `test_m5_sparc_ufsdir` 5/5(§857 변경 빠짐은 다름·두 번은 거부, 매니페스트 읽기). 그 밖의 SPARC 시험도 모두 통과했습니다.
- **스테이지·관문**: `m3p859-stage`(파일 891, 사전 검사 3/3)를 만들었습니다. 관문 31 개가 모두 참이고, 이름 집합 = §857 이름 + `sparc857` 입니다.
- **run** `m3p859-cc`: 명령은 `m3p815-cc.cmd:134` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 0 B 이고, `output.manifest` 의 SHA·크기가 객체와 같습니다. 지문은 앞뒤가 같고 §858 과도 같습니다. `tools.actual` 은 §858 run·`m3p832-cc` 와 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`): 새 객체 `V859__L2_308__ufs_dir.o` 가 §858 객체와 파일째 같습니다(`eb42c1a4…`, STABS 포함). L1 은 사유 없는 OBJECT_MATCH, 배치는 0xf004b108·0xf010e9f0 입니다. 매니페스트·출처·관문·PROVENANCE·MODIFICATIONS 가 맞습니다.
- **집계.** OBJECT_MATCH 170 → **171**(`ufs_dir`) + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2 입니다. 남은 것은 **25** 입니다(바이트 차이 6 · 그 밖 19).
- **링크 의무**: 단위마다 가장 새 객체 목록(221 = `m3p832-cc` 전체 빌드 + 뒤 반영 run 11 개의 객체, 예상 밖 키 없음)에서 `_byte_swap_dir_block_in/out`·`_breadDirect`·`_vnReadAhead`·`_brelse_and_swap` 을 정의하거나 참조하는 객체가 없습니다(독립 검증). §855·§857 의 의무가 모두 풀렸습니다. 판정 범위는 이 목록이며, 링크 전체의 보증은 아닙니다.
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 고친 도구로 §837·§841·§846·§848·§850·§853·§855·§857 `adopt-compare` 와 §854·§856·§858 `compare` 를 다시 돌리면 도구 SHA 칸 말고 같습니다(출력은 `scratch/p859/re*.json`).
  - 독립 검증 `scratch/p859/verify859.py`(프로젝트 도구를 들이지 않음) 16 항목이 모두 통과했습니다. `verify858` 은 이전 전제('덮어쓰기 없음') 하나만 실패하고 10 개가 통과합니다.
- **한계**: 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다. m68k·x86 은 컴파일하지 않았고, 그 스테이지가 그대로임을 관문으로 보였습니다.

## 860. M5-SPARC-43 — `ufs_inode` 의 i386 아이노드 바이트 교환(계획 215)이 SPARC 원본에 없음을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만)

### 860.1 사실(python·열람; `scratch/p860/facts1.py`·`facts2.py`, 출력 `_sizes.out`·`_calls.out`)
- **소스**: SPARC 는 07 본 파일 `07_kernel/src/bsd/ufs/ufs_inode.c`(1,170 줄, SHA `0744e814…`)를 컴파일합니다. 공통·SPARC 덮어쓰기는 없고, m68k 덮어쓰기(계획 449)는 SPARC 에 쓰이지 않습니다. `m3p859-stage` 의 파일은 07 본 파일과 같습니다.
- **지금 SPARC 객체** `V815__`·`V832__L2_156__ufs_inode.o`(같은 SHA `02cf1cfb…`; 의존 75 개가 `m3p832-stage`·`m3p859-stage` 에서 같음, python): `__text` 6,004 B · `__data` 288 B. L1 `NOT_MATCH`, 사유 `__TEXT,__text: unverified` 하나이고, 데이터는 기호로 0xf010ebb8 에 놓입니다.
- **원본**: M2 후보 `sparc-143`(`sparc-objects.tsv`)는 [0xf004dac4, 0xf004f240) 6,012 B, 끝 확정(`exact` 1)입니다. §804 표의 `sparc-143` 함수 15 개가 끊김 없이 이어지고, 이름도 모두 있습니다.
- **함수별 크기**(python, 차례대로 15 대 15): 다른 것은 `iget` 하나입니다(객체 1,208 / 원본 1,216, −8). 합 −8 = 6,004 − 6,012 입니다. `iupdat` 은 크기가 같지만(440) 내용이 다릅니다(아래).
- **호출 차례**(`_calls.out`, `ret` 제외): `iget` 은 21 대 21, `iupdat` 은 12 대 12 입니다. 다른 곳은 하나씩입니다. 원본 `_memcpy` 자리에 객체는 `_byte_swap_inode_in`(`iget`)·`_byte_swap_inode_out`(`iupdat`)을 부릅니다. (`iget` 의 `local` 은 같은 객체의 `_new_inode` 입니다.)
- **원본 기호표**: SPARC 에는 `_byte_swap_inode_in/out` 이 없고, `_memcpy` 는 있습니다(호출 대상으로 풀림). 두 함수를 정의하는 `ufs_byte_order.c` 는 SPARC 컴파일 줄이 없습니다. 그래서 지금 SPARC `ufs_inode` 객체의 두 미정의 기호도 링크 전 의무입니다.
- **07 의 교환 줄**(계획 215): 471 행 `byte_swap_inode_in(dp, ip);`, 646 행 `byte_swap_inode_out(ip, dp);`. NeXTMach `ufs/ufs_inode.c` 는 그 자리가 구조체 대입 `ip->i_ic = dp->di_ic;`·`dp->di_ic = ip->i_ic;` 입니다(§449).
- **m68k 선례(계획 449)**: m68k 덮어쓰기는 471 행과 646 행을 각각 `#if m68k` + NeXTMach 구조체 대입 + `#else` + 07 줄 + `#endif` 로 둡니다(끼운 줄 8). m68k 원본은 구조체 대입이 `_bcopy` 로 나왔고 OBJECT_MATCH 였습니다(§449.2). SPARC 원본은 그 자리가 `_memcpy` 입니다(컴파일러가 구조체 대입을 `memcpy` 로 내는지는 실행이 판정).
- **`iupdat` 의 uid/gid**: 원본은 0xf004e6c8·0xf004e6d0 에서 `lduh [%i0+0xe4]`·`lduh [%i0+0xe6]` 이고, 대조는 `ldsh` 입니다(python 해독). 07 653–654 행은 `dp->di_uid = NXSwapHostLongToBig(ip->i_ruid);` 이고(계획 215, `uid_t`·`gid_t` 는 `short`), NeXTMach 는 `dp->di_uid = ip->i_ruid;`·`dp->di_gid = ip->i_rgid;` 입니다(`mk-108.1/ufs/ufs_inode.c` 612–613 행). m68k 는 이 두 줄을 남기고도 맞았습니다.
- **남기는 x86 동기 줄**: `NXSwapBigLongToHost`(980·995 행)·`#import <architecture/byte_order.h>`(84 행)는 빅엔디언에서 항등입니다. `itrunc`·`indirtrunc`(`_bcopy`)는 크기가 원본과 같습니다.
- **기호**(대조, python): SECT 18(텍스트 15 + 데이터 3: `_nogroup` 0·`_iftovt_tab` 4·`_vttoif_tab` 36, 모두 외부)·COMMON 17·UNDF 34(`_memcpy` 포함).
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:389`(`-c`; 390 행은 `-M`). 대조 stderr `m3p815-cc/out/_log/314.err`(975 B)는 11 줄(경고 8, `In function` 3)입니다. 줄 번호는 160·170·171·407·409·439(편집 앞)와 1045(편집 뒤)입니다.

### 860.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_ufsinode.py`; §858 의 짜임; 07 변경 없음)
1. **변형**(실행 전 고정, 둘): `i01` = 계획 449 의 m68k 꼴을 SPARC 로 둡니다. 470 행 뒤에 `#if\tsparc\t/* plan 860 (SPARC): NeXTMach ufs_inode.c structure assignment (original _memcpy, 0x80) */`·`\tip->i_ic = dp->di_ic;\t/* plan 860 (SPARC) */`·`#else\t/* plan 860 (SPARC) */`, 471 행 뒤에 `#endif\t/* plan 860 (SPARC) */`를 넣습니다. 645 행 뒤·646 행 뒤도 같은 꼴(`\t\tdp->di_ic = ip->i_ic;`)입니다(끼운 줄 8, 1,178 줄).
   - `i02` = `i01` + 653–654 행을 `#if\tsparc` + NeXTMach 두 줄(`\t\t\t dp->di_uid = ip->i_ruid;`·`\t\t\t dp->di_gid = ip->i_rgid;`, 각 표지) + `#else` + 07 두 줄 + `#endif` 로 둡니다(끼운 줄 모두 13, 1,183 줄).
2. **스테이지** `08_build/runs/tools/m5p860-{i01,i02}` = `m3p859-stage` 사본 + `ufs_inode.c` 한 파일만(단정, 매니페스트).
3. **run** `m5p860-sparc-{i01,i02}`: `m3p815-cc.cmd:389` 에서 `-o` 만 `stage/P860_iNN__V815__L2_156__ufs_inode.o`. 지문 앞뒤(§859 지문과 같아야 함), LOCK, `collect`.
4. **판정**(미리 정함):
   - 관문: run 무결성(`output.manifest` SHA·크기 포함), 종료 0, `tools.actual` 이 `m3p832-cc` 와 같음, 대조 객체·이미지 SHA. stderr 는 `ufs_inode.c:N:` 의 N 을 07 줄로 되돌리면(편집 자리의 07 줄은 471 → 474·646 → 653 등으로 따로, 끼운 줄 위의 경고는 없어야 함) 대조 `314.err` 와 바이트째 같음(§840 의 줄 대응 꼴).
   - 기호 관문(대조와 이름으로): 텍스트 15(이름·결합; 함수 크기가 바뀌면 오프셋은 바뀜)·데이터 3(이름·오프셋·결합)·COMMON 17(이름·크기) 그대로, 미정의 = 대조 34 − `_byte_swap_inode_in/out`(32), 절은 `__text`·`__data` 둘.
   - 지지: `compare()`(배치는 기호로, `placements` 를 직접 씀)가 사유 없는 OBJECT_MATCH, `__text` 6,012 B 가 0xf004dac4, `__data` 288 B 가 0xf010ebb8.
   - 변형마다 판정합니다. 둘 다 지지되면 07 에 덜 넣는 `i01` 을 앞에 둡니다. 지지 안 된 변형은 함수별 바이트·참조 차이, 호출, `iupdat` 의 uid/gid 적재 해독을 남깁니다. 둘 다 안 되면 결과를 보고 다시 계획합니다.
   - 탐침이 지지돼도 반영·집계는 바꾸지 않습니다(사용자 결정).
5. **m68k·x86 은 컴파일하지 않습니다.** m68k 는 계획 449 의 덮어쓰기를 이미 쓰고, x86 원본은 교환을 지닙니다. 07 반영 꼴은 사용자 결정입니다.
6. **기록** `09_validation/reconstruction/m5-sparc-ufsinode-20261115.json`(전체 해시·지문·명령·배치·함수 진단, 한계). 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험(`test_m5_sparc_ufsinode.py`): 두 편집의 자리·줄 수, `i01` 이 m68k 덮어쓰기와 같은 여덟 자리, 앵커 변조·이동 거부, 줄 대응 함수(끼운 줄은 None, 편집 자리·앞뒤 정확), 기호 관문 거부(정의 더·덜·중복, 결합 바뀜, 데이터 오프셋, COMMON 크기, 미정의 더·덜, 다른 절).
   - 독립 검증 `scratch/p860/verify860.py`(프로젝트 도구를 들이지 않음): 스테이지 글 직접 구성, 명령 줄, stderr 줄 대응, 지문, 지지된 변형 객체의 재배치 값을 대상까지 풀어 `__text`(0xf004dac4)·`__data`(0xf010ebb8) 전체가 원본과 같음(마지막 부분 낱말은 절 안 바이트만), 원본 기호표에 두 기호 없음.

### 860.3 하지 않는 것
- 07 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 이전 기록·run 변경, 커밋

### 860.4 codex 검토와 재검증(작업 `kbbcortk3`, 2026-11-15)
내 오류(먼저):
- ① `iupdat` 은 "크기가 같고 다른 것은 호출 대상 하나" 라고 보았습니다. 실제로는 uid/gid 적재가 다릅니다. 원본은 0xf004e6c8·0xf004e6d0 에서 `lduh [%i0+0xe4]`·`lduh [%i0+0xe6]` 이고, 대조 객체는 +0x184·+0x18c 에서 `ldsh` 입니다. 07 653–654 행의 `NXSwapHostLongToBig(ip->i_ruid)`(`uid_t`·`gid_t` 는 `short`)가 부호 확장을 낳는 것으로 보입니다. NeXTMach 는 그 자리가 직접 대입 `dp->di_uid = ip->i_ruid;` 입니다(`mk-108.1/ufs/ufs_inode.c` 612–613 행). 그래서 변형이 하나로는 부족했습니다.
- ② stderr 줄 대응을 "+4 / +8" 로만 적었습니다. 편집 자리의 07 줄(471 → 474, 646 → 653)과 끼운 줄(471–473·475·650–652·654 → 대응 없음)을 따로 다뤄야 합니다.
- ④ 확정 계획에 NeXTMach uid/gid 줄을 611–612 행이라고 적었습니다. 열어 보니 611 행은 `if (…) {` 이고, 두 대입은 612–613 행입니다(`sed -n 612,613p`). 덧붙인 뒤 바로 고쳤습니다.
- ③ 기호 관문을 "텍스트 15 그대로" 로만 적어, 함수 크기가 바뀌면 오프셋이 바뀐다(`_iput`·`_iupdat` 등 +8)는 점을 적지 않았습니다. 텍스트는 이름·결합만 보고, 데이터는 오프셋까지 봅니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 기초 사실(줄 수·SHA·크기·차이 하나·호출 21/21·12/12·의존 75) | 860.1 의 내 python 출력 | ✅ |
| `i01` 1,178 줄·끼운 줄 8, m68k 꼴과 같음, 646 자리는 `#if NeXT` 안 | 내 python(`lines 1178`, 끼운 자리), m68k diff 열람 | ✅ |
| 같은 객체의 `tip = *oip`(820 행)가 `_memcpy` 를 냄 | 내 python: 대조 `_itrunc` +0xfd0 에 `_memcpy` 재배치 | ✅ |
| `iupdat` uid/gid 적재: 원본 `lduh`, 대조 `ldsh` | 내 python 해독(원본 0xd01620e4/0xd01620e6, 대조 0xd05620e4/0xd05620e6) | ✅ 내 오류 ① |
| `uid_t`·`gid_t` 는 `short` | 스테이지 `bsd/sys/types.h:122–123` 열람 | ✅ |
| NeXTMach 의 uid/gid 직접 대입 | `mk-108.1/ufs/ufs_inode.c` 600–620 행 열람 | ✅ |
| 줄 대응: 471 → 474, 646 → 653, 끼운 줄 471–473·475·650–652·654, 1045 → 1053 | 내 python 구성 | ✅ 내 오류 ② |
| 텍스트 오프셋은 바뀌어도 됨, 이름·결합·데이터 오프셋은 같아야 함 | 설계(`iget` 이 8 B 커짐) | ✅ 내 오류 ③ |
| `itrunc`·`indirtrunc`(`_bcopy`)·`NXSwapBigLongToHost` 는 바꾸지 않음 | 860.1 함수 크기 같음 | ✅ |
| 무결성 관문 명시, 음성 시험, 실패 시 uid/gid 해독 남김; 탐침 성공을 반영·집계로 보지 않음 | 설계 | ✅ |

### 860.5 결과(2026-11-15; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-ufsinode-20261115.json`)
내 오류(먼저):
- ① 초안에 대조 stderr 를 "경고 아홉 줄" 이라고 셈하기 전에 적었습니다. 실제는 11 줄(경고 8, `In function` 3)이며, codex 에 넘기기 전에 고쳤습니다.
- ② 합성 시험의 줄 대응 기대값을 `i02` 에도 `i01` 의 값(07 1045 ↔ 스테이지 1053)으로 적었습니다. `i02` 는 그 앞에 다섯 줄을 더 끼우므로 1058 이 맞습니다. 도구는 맞았고 시험 기대값만 틀려, 시험을 고쳤습니다.
- ③ 도구 첫 판에서 대조·이미지 SHA 를 기록에만 남기고 관문(`gates_ok`)에는 넣지 않았습니다. 컴파일 전에 넣었습니다.
- 계획 단계의 오류 ①–④ 는 860.4 에 적었습니다.
- **스테이지** `m5p860-i01`·`m5p860-i02`(매니페스트 기록): `m3p859-stage` 와 경로가 같고, 다른 파일은 `ufs_inode.c` 하나입니다(1,178 줄·1,183 줄). `i01` 은 m68k 덮어쓰기와 표지 여덟 줄만 다릅니다(`m68k` → `sparc`, `_bcopy` → `_memcpy` 주석).
- **도구**: 새 `m5_sparc_ufsinode.py`(`stage`·`cmd`·`compare`; 순수 부분 `edit`·`line_map`·`map_stderr`·`symbol_gate`)와 `test_m5_sparc_ufsinode` 5/5 를 두었습니다. 시험은 `i01` = m68k 꼴, 두 변형의 줄 대응 전수, 끼운 줄 위 경고 거부, 앵커 변조, 기호 관문 거부 열 가지를 다룹니다. 공유 도구는 바꾸지 않았습니다.
- **run** `m5p860-sparc-i01`·`-i02`: 명령은 `m3p815-cc.cmd:389` 에서 `-o` 만 바꾼 것입니다. 둘 다 종료 0 이고, stderr 는 줄 번호를 07 로 되돌리면 대조 `314.err` 와 같습니다. 지문은 앞뒤가 같고 §859 와도 같습니다. `tools.actual` 은 `m3p832-cc` 와 같습니다.
- **판정**(미리 정한 기준, 변형마다):
  - `i01`(m68k 꼴만): 지지 안 됨입니다. L1 `NOT_MATCH`(`__TEXT,__text: fail`)이고, 배치·크기는 맞습니다. 남은 차이는 `iupdat` 의 uid/gid 적재 두 낱말(+0x184·+0x18c, 대조처럼 `ldsh`)뿐입니다(함수 판정 DIFF 2 B). 구조체 대입은 원본처럼 `_memcpy` 로 나왔습니다.
  - `i02`(+ NeXTMach uid/gid 직접 대입): **지지됩니다**(객체 `21a2c6ea…`). L1 사유 없는 OBJECT_MATCH, `compare()` 배치 `__TEXT,__text` 0xf004dac4·`__DATA,__data` 0xf010ebb8, 절 `__text` 6,012 B·`__data` 288 B 이고, uid/gid 적재는 원본처럼 `lduh` 입니다. 기호 관문을 통과했습니다(텍스트 15·데이터 3·COMMON 17 그대로, 미정의 32).
  - 선택은 `i02` 입니다.
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 독립 검증 `scratch/p860/verify860.py`(프로젝트 도구를 들이지 않음) 16 항목이 모두 통과했습니다.
    - 두 스테이지 글을 직접 구성해 같음, NeXTMach 줄, 명령·stderr 줄 대응·도구·지문을 확인했습니다.
    - `i02` 는 재배치 값을 풀어 `__text`·`__data` 전체가 원본과 같습니다.
    - `i01` 은 다른 낱말이 `iupdat` 의 두 적재뿐입니다.
    - 기호 집합을 확인했고, 원본 기호표 전체에 두 교환 기호가 없습니다.
- **해석과 한계**: SPARC 183.34 의 `ufs_inode` 에는 i386 아이노드 바이트 교환(계획 215)이 없습니다. uid/gid 복원도 NeXTMach 의 직접 대입 꼴입니다(m68k 는 07 줄로도 같은 바이트였음). 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다.
- **집계는 바뀌지 않습니다**(07 불변; 171 + 23 + 2, 남은 25). 반영하면 OBJECT_MATCH 172, 남은 24 가 되고, `_byte_swap_inode_in/out` 링크 의무도 풀립니다. 07 반영 꼴은 사용자 결정입니다.

## 861. M5-SPARC-44 — D207: `ufs_inode.c` 의 SPARC 꼴(§860 `i02`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만)

### 861.1 사실(python·열람)
- **D207**(사용자 확정): `07_kernel/v183.34/sparc/src/bsd/ufs/ufs_inode.c` = 07 본 파일 + §860 `i02` 의 13 줄. 공통 덮어쓰기는 만들지 않습니다. m68k 는 계획 449 의 자기 덮어쓰기를 그대로 쓰고, 07 본 트리는 바꾸지 않습니다. 같은 꼴(끼운 줄만 있는 덮어쓰기)의 선례는 §859(D206)입니다.
- **07 본 파일** `07_kernel/src/bsd/ufs/ufs_inode.c`(1,170 줄, SHA `0744e814…`; PROVENANCE 568 행 `nextmach`, NeXTMach `f6bdb9c3…` `mk-108.1/ufs/ufs_inode.c`, 고지는 파일 안).
- **SPARC 덮어쓰기 트리** `src/bsd/ufs/` 에는 `ufs_dir.c`·`ufs_dsort.c`·`ufs_vnodeops.c` 가 있습니다. `SPARC_C` 는 열 파일이고, `stage_sparc.py` 의 마지막 계획은 859(관문 31)입니다.
- **§860 `i02`**: 스테이지 `m5p860-i02`(1,183 줄, 표지 `plan 860 (SPARC)` 13 줄: 471–473·475·650–652·654·661–664·667 행), 객체 `P860_i02__…`(`21a2c6ea…`)가 사유 없는 OBJECT_MATCH, 배치 0xf004dac4·0xf010ebb8. 대조 stderr 와는 줄 대응으로 같습니다(대조 `314.err` 975 B, 경고 8).
- **python 모의**: `i02` 의 표지 번호만 861 로 바꾼 글은 1,183 줄, 표지 13 줄입니다. 그 13 줄을 떼면 07 본 파일이고, 그 13 줄을 §860 줄로 통째 바꾸면 `i02` 스테이지 파일입니다.
- **집계 기준**(python): `verdicts_now()` + §848·§850·§855·§857·§859 `changed`; CBI = §825 + `miniMon` + `nfs_vnodeops`. `V815__L2_156__ufs_inode.o` 는 NOT_MATCH, CBI·L1_RESOLVED 에 없음. 171/23/2/25 → 반영 시 172/23/2/24.
- **링크 의무**: 지금 SPARC `ufs_inode` 객체는 `_byte_swap_inode_in/out` 을 참조하고, 그 정의 파일 `ufs_byte_order.c` 는 SPARC 컴파일 줄이 없습니다. 반영 뒤 '가장 새 객체' 목록(§859 방법)으로 판정합니다. 가장 새 객체 221 개 가운데 `ufs_byte_order.c` 의 함수 15 개를 참조하는 것은 셋입니다(python): `ufs_inode`(이번), `ufs_alloc`(`_byte_swap_cylgroup`, 07 `ufs_alloc.c:824`), `ufs_vfsops`(`_byte_swap_ints`·`_byte_swap_superblock`, 07 `ufs_vfsops.c:416`·`:308`). 뒤의 둘은 이 절 뒤에도 남는 의무입니다.
- 기록 줄 수: PROVENANCE 1307, MODIFICATIONS 842, `v183.34/README.md` 60.

### 861.2 방법
1. **07 파일**: `i02` 와 같은 13 줄을 표지 `plan 861 (SPARC)` 로 넣습니다(1,183 줄). 줄 글은 `stage_sparc.py` 에 통째 줄로 둡니다(번호만 바꾸는 치환은 쓰지 않음).
   - 차이 `06_reconstruction/evidence/sparc-ufs_inode.diff`(`diff -u --label`).
   - `PROVENANCE.tsv` 1 행(1307 → 1308; 일곱 칸): `nextmach+derived` / NeXTMach URL·전체 리비전 + 07 본 파일 경유 SHA + D013·D024·D207 / `mk-108.1/ufs/ufs_inode.c:431`·`:606`(구조체 대입)·`:612–613`(uid/gid) / 고지는 파일 안, 물려받은 작성 줄은 그대로, 새로 쓴 것은 표지 13 줄뿐(넣은 대입 문장 네 개는 NeXTMach 의 문장과 같고, 줄의 주석만 표지로 바뀜) / 편집 설명·근거·차이 파일·덮어쓰기 SHA / §860·§861 기록.
   - `MODIFICATIONS.md` 1 행(842 → 843; NeXTMach 리비전·path:line, 고지 그대로), `v183.34/README.md` 한 문장(`ufs_inode`, 남는 두 의무 포함). HANDOFF(13 행 '마지막 D206', 25 행의 낡은 `ufs_dir` 116 B 문구 포함)·STATUS 의 '반영 결정 대기'·링크 의무 문구를 고칩니다.
2. **`stage_sparc.py --plan 861`**:
   - `SPARC_C` 에 `'src/bsd/ufs/ufs_inode.c': 861`, `STAGE_859`.
   - `ufsinode_build(main)`(앵커 단정)·`ufsinode_restore(overlay, main)`(build 전체 바이트 단정이면 main)·`ufsinode_probe_form(overlay)`(표지 13 줄을 §860 줄로 통째 바꿈).
   - `precheck_861`: 비교 스테이지 `m3p859-stage`, 경로 같음, 다른 파일은 `ufs_inode.c` 하나, build 단정·표지 자리 13 개 단정; probe 꼴 = §860 `i02` 스테이지 파일; 출처가 SPARC 덮어쓰기.
   - 관문: 859 관문 31 개 + `sparc859`, 모두 32 개(`((859, STAGE_859),)` 를 `PLAN >= 861` 로). 선택 두 곳, 허용 목록, 머리 설명. 스테이지 `m3p861-stage`.
3. **run** `m3p861-cc`: `m3p815-cc.cmd:389` 에서 `-o` 만 `stage/V861__L2_156__ufs_inode.o`. 지문 앞뒤(§860 지문과 같아야 함), LOCK, `collect`.
4. **판정**(미리 정함; `m5_sparc_ufsinode.py` 에 `adopt-cmd`·`adopt-compare`; 탐침 상수·동작은 그대로, 머리 설명의 '07 unchanged' 는 탐침 한정):
   - run 무결성(`output.manifest` SHA·크기 포함), 종료 0, stderr 가 §860 `i02` run 과 바이트째 같음(줄 수·자리가 같으므로), `tools.actual` 이 §860 `i02` run·`m3p832-cc` 와 같음.
   - 새 객체가 §860 `i02` 객체와 파일째 같음(실제 컴파일로 판정).
   - L1(`compare()` 직접): 사유 없는 OBJECT_MATCH, 배치 0xf004dac4·0xf010ebb8.
   - 매니페스트(계획 861, 사전 검사 3 개 참, 출처), 관문 32 개(이름 집합 = §859 이름 + `sparc859`), PROVENANCE·MODIFICATIONS.
   - **재집계**(python): `verdicts_now()` + §848·§850·§855·§857·§859 `changed`(이전 값 단정), CBI 는 `cbi_now`. 171/23/2/25 → 172/23/2/24.
   - 기록 `09_validation/reconstruction/m5-sparc-ufsinode-adopt-20261115.json`(소비한 기록·도구 해시와 한계). 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험: `ufsinode_restore` 의 누락·중복·표지 줄 각각 변조·끼운 자리 옮김·표지 없는 줄 변조·추가 표지·탐침 표지·07 변경 거부, `SPARC_C` 861 문턱, probe 꼴. 매니페스트 읽기의 거부(없는 경로)도 봅니다. 재집계 시험: §859 변경을 빼면 다름, 두 번 적용은 거부.
   - 회귀(출력은 `scratch/p861/` 에만): §837·§841·§846·§848·§850·§853·§855·§857·§859 `adopt-compare`, §854·§856·§858·§860 `compare`(도구 SHA 칸 말고 같음).
   - 독립 검증 `scratch/p861/verify861.py`: 덮어쓰기를 07 본 파일에서 직접 만들어 같음, 표지 교체 = `i02` 스테이지 파일, 차이 파일 재생성, 스테이지·명령 줄·stderr·지문·매니페스트, 객체 = `i02` 객체, 재배치 값을 풀어 원본과 같음(마지막 부분 낱말은 절 안 바이트만), 자체 재집계, 관문 32, 기록 줄 수(백업 + 1), **링크 의무**: 가장 새 객체 목록(`m3p832-cc` 다음 834·837·839·841·846·848·850·853·855·857·859·861 run 의 객체로 단위마다 덮음; 각 run 의 객체가 있어야 하고, 예상 밖·중복 키 거부, 221)에서 `_byte_swap_inode_in/out` 과 §859 의 다섯 기호를 정의·참조하는 객체가 없음. 남는 의무(`ufs_alloc`·`ufs_vfsops` 의 세 기호)는 그대로 있음을 함께 적습니다(판정 범위는 이 목록). `verify860` 은 '덮어쓰기 없음' 전제 하나만 실패함.

### 861.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, 이전 검증 기록·run·스테이지 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 861.4 codex 검토와 재검증(작업 `k7cyl3nu1`, 2026-11-15)
내 오류(먼저):
- ① PROVENANCE 계획에 "넣은 NeXTMach 글 네 줄은 NeXTMach 원문" 이라고 적었습니다. 같은 것은 대입 문장이고, 줄 전체는 아닙니다(NeXTMach 의 `/* structure assignment */` 주석 대신 표지 주석).
- ② 링크 의무 판정의 run 목록을 적지 않았고, 이 절 뒤에도 남는 바이트 교환 의무를 적지 않았습니다. 남는 것은 `ufs_alloc` 의 `_byte_swap_cylgroup`(07 `ufs_alloc.c:824`)과 `ufs_vfsops` 의 `_byte_swap_ints`·`_byte_swap_superblock`(07 `ufs_vfsops.c:416`·`:308`)입니다(내 python 전수: 가장 새 객체 221 개 가운데 `ufs_byte_order.c` 함수 15 개를 참조하는 것은 `ufs_alloc`·`ufs_inode`·`ufs_vfsops` 셋).
- ③ HANDOFF 25 행의 "`ufs_dir` 은 원본보다 116 B 큼" 은 §859 뒤에 낡은 글이었는데, 고칠 대상으로 적지 않았습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 줄 수 1,170 → 1,183·표지 13 의 자리·복원·통째 줄 바꿈 | 내 python 모의(861.1) | ✅ |
| `SPARC_C` 10·관문 31 → 32·기록 줄 수 1307/842/60 | 내 python·`wc` 출력 | ✅ |
| NeXTMach `:431`·`:606`·`:612` 의 대입 문장은 같고, 줄 전체는 주석이 다름 | 그 줄 열람(`/* structure assignment */`) | ✅ 내 오류 ① |
| 재집계 사슬(§848·§850·§855·§857·§859 `changed`, §853 은 CBI) 171/23/2/25 → 172/23/2/24 | 내 python 출력 | ✅ |
| 링크 의무 run 목록(`m3p832-cc` + 834·837·839·841·846·848·850·853·855·857·859·861), 예상 밖·중복 키 거부, 221 | §859 의 내 검증기 방법, `ls` 출력 | ✅ 내 오류 ② |
| 남는 의무: `ufs_alloc` `_byte_swap_cylgroup`, `ufs_vfsops` `_byte_swap_ints`·`_byte_swap_superblock` | 내 python 전수, 07 `ufs_alloc.c:824`·`ufs_vfsops.c:308`·`:416` 열람 | ✅ 내 오류 ② |
| 반영 stderr 는 `i02` run 과 바이트째 비교(경고 유지) | `i02` stderr 가 대조와 줄 대응으로 같음(§860.5) | ✅ |
| `verify860` 은 '덮어쓰기 없음' 하나만 실패(15/16) | `verify860.py:68` 열람 | ✅ |
| HANDOFF 13 행 '마지막 D206'·25 행 '`ufs_dir` 116 B' 가 낡음 | `sed -n 13p`·`25p` | ✅ 내 오류 ③ |
| 사전 검사·run 무결성 음성 시험(출처·경로·다른 파일·탐침 바이트·매니페스트) | 설계 | ✅ |

### 861.5 결과(2026-11-15; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-ufsinode-adopt-20261115.json`)
내 오류(먼저): 이번 절의 실행·판정에서 새로 찾은 내 오류는 없습니다. 계획 단계의 오류 ①–③ 은 861.4 에 적었습니다.
- **07 파일**:
  - `07_kernel/v183.34/sparc/src/bsd/ufs/ufs_inode.c`(1,183 줄, SHA `f9b6c705…`) = `ufsinode_build(07 본 파일)` 입니다. 표지 `plan 861 (SPARC)` 13 줄(471–473·475·650–652·654·661–664·667 행)이며, §860 `i02` 스테이지 파일과 그 13 줄만 다릅니다. 차이는 `06_reconstruction/evidence/sparc-ufs_inode.diff`(39 줄)입니다.
  - `PROVENANCE.tsv` 1308 줄(`nextmach+derived`, 일곱 칸, NeXTMach `:431`·`:606`·`:612–613`), `MODIFICATIONS.md` 843 줄(리비전·path:line), `v183.34/README.md` 한 문장(남는 두 의무 포함), `DECISIONS.md` D207 을 고쳤습니다.
  - 07 본 트리는 그대로이고(`git status` 0), 공통 덮어쓰기는 없으며, m68k 덮어쓰기도 그대로입니다.
- **도구**:
  - `stage_sparc.py --plan 861`: `SPARC_C` 등록, `STAGE_859`·`UI_*`·`_ui_lines`, `ufsinode_build`·`ufsinode_restore`·`ufsinode_probe_form`·`precheck_861`(표지 자리 단정), 관문 `sparc859`, 선택·허용 목록, 머리 설명을 고쳤습니다.
  - `m5_sparc_ufsinode.py`: `adopt-cmd`·`adopt-compare`, `changes_861`, 머리 설명(탐침 한정 '07 unchanged')을 고쳤습니다.
  - 시험: `test_stage_sparc` 16/16(`ufsinode_restore` 의 누락·중복·표지 줄 13 개 각각 변조·표지 줄 옮김·표지 없는 줄 변조·추가 표지·탐침 꼴·build 앵커 변조·07 변경 거부, probe 꼴, 861 문턱), `test_m5_sparc_ufsinode` 7/7(§859 변경 빠짐은 다름·두 번은 거부, 매니페스트 읽기). 그 밖의 SPARC 시험도 모두 통과했습니다.
- **스테이지·관문**: `m3p861-stage`(파일 891, 사전 검사 3/3)를 만들었습니다. 관문 32 개가 모두 참이고, 이름 집합 = §859 이름 + `sparc859` 입니다.
- **run** `m3p861-cc`: 명령은 `m3p815-cc.cmd:389` 에서 `-o` 만 바꾼 것입니다. 종료 0 이고, stderr 는 §860 `i02` run 과 바이트째 같습니다(경고 8 줄 유지). `output.manifest` 의 SHA·크기가 객체와 같습니다. 지문은 앞뒤가 같고 §860 과도 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`): 새 객체 `V861__L2_156__ufs_inode.o` 가 §860 `i02` 객체와 파일째 같습니다(`21a2c6ea…`, STABS 포함). L1 은 사유 없는 OBJECT_MATCH, 배치는 0xf004dac4·0xf010ebb8 입니다. 매니페스트·출처·관문·PROVENANCE·MODIFICATIONS 가 맞습니다.
- **집계.** OBJECT_MATCH 171 → **172**(`ufs_inode`) + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2 입니다. 남은 것은 **24** 입니다.
- **링크 의무**:
  - 가장 새 객체 목록(221 = `m3p832-cc` + 반영 run 12 개)에서 `_byte_swap_inode_in/out` 과 §859 의 다섯 기호를 정의·참조하는 객체가 없습니다.
  - `ufs_byte_order.c` 의 함수를 아직 참조하는 것은 `ufs_alloc`(`_byte_swap_cylgroup`)과 `ufs_vfsops`(`_byte_swap_ints`·`_byte_swap_superblock`) 둘뿐이고, 남는 의무로 기록했습니다(독립 검증).
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 고친 도구로 §837·§841·§846·§848·§850·§853·§855·§857·§859 `adopt-compare` 와 §854·§856·§858·§860 `compare` 를 다시 돌리면 도구 SHA 칸 말고 같습니다(출력은 `scratch/p861/re*.json`).
  - 독립 검증 `scratch/p861/verify861.py`(프로젝트 도구를 들이지 않음) 17 항목이 모두 통과했습니다. `verify860` 은 이전 전제('덮어쓰기 없음') 하나만 실패하고 15 개가 통과합니다.
- **한계**: 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다. m68k·x86 은 컴파일하지 않았고, 그 스테이지가 그대로임을 관문으로 보였습니다.

## 862. M5-SPARC-45 — `ufs_alloc` 의 i386 실린더 그룹 바이트 교환·`blkpref` 의 큰 끝 읽기(계획 214)가 SPARC 원본에 없음을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만)

### 862.1 사실(python·열람; `scratch/p862/facts1.py`·`facts2.py`, 출력 `_sizes.out`·`_calls.out`)
- **소스**: SPARC 는 07 본 파일 `07_kernel/src/bsd/ufs/ufs_alloc.c`(1,414 줄, SHA `aa049fac…`; PROVENANCE 567 행 `nextmach`)를 컴파일합니다. 공통·SPARC 덮어쓰기는 없고, m68k 덮어쓰기(계획 452)는 SPARC 에 쓰이지 않습니다. `m3p861-stage` 의 파일은 07 본 파일과 같습니다.
- **지금 SPARC 객체** `V815__`·`V832__L2_155__ufs_alloc.o`(같은 SHA `a1ba95f6…`; 의존 52 개가 `m3p832-stage`·`m3p861-stage` 에서 같음): `__text` 9,024 B · `__TEXT,__const` 4 B(지역 `_ufs_alloc_const_4` = 4, 계획 397) · `__data` 1,320 B(재배치·기호 없음). L1 `NOT_MATCH`, 사유 `__text`·`__const`·`__data` 모두 unverified, 이미지 배치 없음.
- **원본**: M2 후보 `sparc-139` 는 [0xf00487c0, 0xf004aaf4) 9,012 B, 끝 확정입니다. §804 표의 `sparc-139` 함수 17 개가 끊김 없이 이어지고 이름도 모두 있습니다.
- **함수별 크기**(python): 객체 첫 함수 `_verify_and_swap_cg`(88 B, 계획 214 의 도우미)는 원본에 없습니다. 이것을 빼고 맞대면 17 대 17 의 이름이 모두 맞습니다. 크기가 다른 것은 넷입니다. `blkpref` −20, `ialloccg` −8, `free_block` −24, `ifree` −24 입니다. 합 −76 + 88 = +12 = 9,024 − 9,012 입니다.
- **호출 차례**(`_calls.out`): `fragextend`·`alloccg`·`ialloccg`·`free_block`·`ifree` 에 원본에 없는 `_verify_and_swap_cg`·`_byte_swap_cylgroup` 호출이 있습니다(`free_block`·`ifree` 는 그 자리가 원본 `_brelse`). `blkpref` 는 원본보다 `.umul` 이 둘 적습니다. `alloccg` 의 `_bdwrite` 는 원본 셋(0xf0049864·0xf00499b4·0xf0049ac4), 대조 둘입니다(컴파일로 판정). 원본의 실린더 그룹 검사(`sethi %hi(0x90255)`)는 다섯 자리입니다(0xf0049550·0xf00497fc·0xf0049f04·0xf004a264·0xf004a728). `realloccg` 의 `_blkclr`/`_bzero` 는 원본에서 같은 주소(0xf0094e58)의 별명이라 차이가 아닙니다.
- **원본 기호표**: SPARC 에는 `_byte_swap_cylgroup`·`_verify_and_swap_cg` 가 없습니다. `_getthetime`(0xf0012f8c)은 있습니다.
- **`__data`**: 객체 `__data` 1,320 B 전체가 원본 0xf010e4c8 에서 한 곳에서만 그대로 나옵니다(python).
- **`__TEXT,__const`**: `_ufs_alloc_const_4` 는 어디서도 참조되지 않는 상수입니다(07 `ufs_alloc.c:104–109`, 계획 397 의 x86 바이트용 글, 이름·소유 파일은 근거 없음). 객체 텍스트의 재배치 가운데 `__const` 를 가리키는 것은 없습니다(python). 그래서 `compare()` 가 자리를 추론할 수 없습니다. SPARC 원본 `__TEXT,__const`(0xf00f4a98, 23,124 B)에는 `"swapfs\0"` 가 없고, 4 바이트 정렬 `00000004` 는 여섯 곳입니다. M2 소유 표(`sparc-data-map.tsv:162–163`)에서 `netif` 묶음 끝(`"null"`, 0xf00f4d50)과 `kern_server` 의 `_kern_serv_proto`(0xf00f4d5c) 사이 0xf00f4d58 에 `00000004` 가 있습니다. 텍스트 순서도 `netif`(0xf002bbe0) < `ufs_alloc`(0xf00487c0) < `kern_server`(0xf0079d2c)입니다. x86·m68k 와 같은 꼴(바로 뒤가 `kern_server`)이므로 0xf00f4d58 을 미리 정한 예상 자리로 둡니다. 다만 이것은 링크 차례와 이웃에 의한 추정이고, 4 B 가 같다는 것만으로 자리가 증명되지는 않습니다(여섯 후보를 모두 기록).
- **m68k 선례(계획 452)**: m68k 덮어쓰기는 07 본 파일 + 표지 `plan 452 (m68k)` 64 줄입니다(표지 줄을 떼면 07 본 파일과 같음, python). 도우미 121–142 행·`prevblk` 666 행을 `#ifndef m68k`, 빈 `byte_swap_cylgroup` 매크로, `blkpref` 네 자리와 실린더 그룹 검사 다섯 자리를 `#if m68k` NeXTMach 꼴 / `#else` 07 / `#endif` 로 둡니다. m68k 에서 텍스트는 모두 같았고, 상수는 명시 배치로 OBJECT_MATCH 였습니다(§452.2).
- **기호**(대조, python): SECT 19(텍스트 18 + 상수 1)·COMMON 12·UNDF 34.
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:78`(`-c`; 79 행은 `-M`). 대조 stderr `m3p815-cc/out/_log/76.err` 는 0 B 입니다.
- **링크 의무**(§861): 이 객체의 `_byte_swap_cylgroup` 참조는 남은 의무입니다(반영 뒤 판정).

### 862.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_ufsalloc.py`; §858·§860 의 짜임; 07 변경 없음)
1. **변형**(실행 전 고정, 하나): `a01` = m68k 덮어쓰기 64 줄을 SPARC 로 둡니다. 표지 줄에서만 `#ifndef\tm68k` → `#ifndef\tsparc`, `#if\tm68k` → `#if\tsparc`, `plan 452 (m68k)` → `plan 862 (SPARC)`, `the m68k original` → `the SPARC original`, `on m68k` → `on SPARC` 로 바꾸고, 바꾼 뒤 `m68k` 글자가 남지 않음을 단정합니다. 표지 없는 줄은 07 본 파일과 같아야 합니다(1,478 줄).
2. **스테이지** `08_build/runs/tools/m5p862-stage` = `m3p861-stage` 사본 + `ufs_alloc.c` 한 파일만(단정, 매니페스트).
3. **run** `m5p862-sparc-1`: `m3p815-cc.cmd:78` 에서 `-o` 만 `stage/P862__L2_155__ufs_alloc.o`. 지문 앞뒤(§861 지문과 같아야 함), LOCK, `collect`.
4. **판정**(미리 정함):
   - 관문: run 무결성(`DONE`, `FAILED` 없음, 입력·도구 목록 같음, 스테이지, `-o` 만 다른 명령, `output.manifest` SHA·크기), 종료 0, stderr 0 B(대조와 같음), `tools.actual` 이 `m3p832-cc` 와 같음, 대조 객체·이미지 SHA.
   - 기호 관문(대조와 이름으로): 텍스트 = 대조 18 − `_verify_and_swap_cg`(17, 이름·결합), 상수 `_ufs_alloc_const_4` 하나(지역, 오프셋 0), COMMON 12(이름·크기) 그대로, 미정의 = 대조 34 − `_byte_swap_cylgroup`(33), 절은 `__text`·`__const`·`__data` 셋.
   - 지지(텍스트·데이터): `compare()`(배치는 기호로, `placements` 를 직접 씀)에서 `__text` 9,012 B 가 0xf00487c0, `__data` 1,320 B 가 0xf010e4c8 에 놓이고, 사유가 `__TEXT,__const: unverified` 뿐이거나 없음.
   - 상수는 참조가 없어 기호 배치·추론으로 정해지지 않을 것으로 봅니다. 그때 기본 판정의 사유는 `__TEXT,__const: unverified` 하나여야 합니다. 그리고 §452 의 m68k 선례처럼 `__TEXT,__const` 를 미리 정한 0xf00f4d58 에 명시해 다시 비교하면 사유 없는 OBJECT_MATCH 여야 합니다. 대조 자리로 0xf00f4d54·0xf00f4d5c 에서는 맞지 않아야 합니다. 이 둘을 함께 만족하면 '텍스트·데이터 지지, 상수는 명시 배치(추정 자리)로 지지' 로 적습니다(§452 와 같은 등급; 기본 판정은 OBJECT_MATCH 가 아님).
   - 지지 안 되면 함수별 바이트·참조 차이와 호출을 남기고, 다음 변형은 결과를 보고 다시 계획합니다.
5. **m68k·x86 은 컴파일하지 않습니다.** 07 반영 꼴은 사용자 결정입니다. 탐침이 지지돼도 반영·집계는 바꾸지 않습니다.
6. **기록** `09_validation/reconstruction/m5-sparc-ufsalloc-20261115.json`(전체 해시·지문·명령·배치·함수 진단, 한계). 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험(`test_m5_sparc_ufsalloc.py`): 변환 자리·줄 수, 표지 없는 줄 = 07, `m68k` 글자 없음, m68k 덮어쓰기와 64 자리만 다름, 앵커 변조 거부, 기호 관문 거부(정의 더·덜·중복, 결합·절 바뀜, 상수 이름·오프셋, COMMON 크기, 미정의 더·덜).
   - 기록에 비교 도구들(`sparc_reloc.py` 포함)과 독립 검증기의 해시, 여섯 상수 후보, 상수 소유 근거(계획 397 의 '근거 없음')를 남깁니다.
   - 독립 검증 `scratch/p862/verify862.py`(프로젝트 도구를 들이지 않음): 스테이지 글 직접 구성, 명령 줄, 지문, 재배치 값을 대상까지 풀어 `__text`(0xf00487c0)·`__data`(0xf010e4c8)·`__const`(정해진 자리) 전체가 원본과 같음(마지막 부분 낱말은 절 안 바이트만), 원본 기호표에 두 기호 없음.

### 862.3 하지 않는 것
- 상수를 근거 없이 다른 자리에 두거나 지우는 것, 호출 정렬을 흐름의 증명으로 쓰는 것, 부분 결과를 OBJECT_MATCH 로 적는 것
- 07 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 이전 기록·run 변경, 커밋

### 862.4 codex 검토와 재검증(작업 `kk3v0wzi6`, 2026-11-15)
내 오류(먼저):
- ① 처음 초안에서 상수 자리를 `compare()` 의 추론이나, 원본 텍스트에서 그 상수를 가리키는 HI22/LO10 쌍으로 정한다고 적었습니다. 이 상수는 참조가 없어 둘 다 불가능합니다. codex 회신 전에 내 python(객체 텍스트에 `__const` 를 가리키는 재배치 0)으로 찾았고, M2 소유 표로 예상 자리를 정해 초안을 고쳤습니다.
- ② `facts1.py` 의 첫 대조표는 도우미를 빼지 않고 맞대 한 칸 밀렸습니다. 같은 실행 안에서 고쳐 다시 냈습니다.
- ③ `alloccg` 의 `_bdwrite` 를 정렬 결과만 보고 '하나와 맞지 않음' 이라고 적었습니다. 정확히는 원본에 셋(0xf0049864·0xf00499b4·0xf0049ac4), 대조 객체에 둘입니다(내 python).

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 기초 사실(줄 수·SHA·의존 52·17 함수·차이 넷·합 12·별명 0xf0094e58·`__data` 0xf010e4c8·기호 19/12/34·명령 78/79) | 862.1 의 내 python 출력 | ✅ |
| `a01` 변환(표지 64, 떼면 07, `m68k` 글자 없음, 1,478 줄) | 내 python(`unmarked == main True`, 1414 + 64) | ✅ |
| 원본 `blkpref` 는 `bap[indx-1]` 를 직접 읽음; 실린더 그룹 검사 다섯 자리 | 내 python: `sethi %hi(0x90255)` 다섯 곳(0xf0049550·0xf00497fc·0xf0049f04·0xf004a264·0xf004a728) | ✅(검사 자리) |
| 원본 `alloccg` 의 `_bdwrite` 셋 | 내 python(셋), 대조 둘 | ✅ 내 오류 ③ |
| `getthetime`·`VOP_DEVBLOCKSIZE`·`cmesg = umesg = 0`·`bno` 는 SPARC 원본에도 있음 | `_getthetime` 0xf0012f8c 기호와 호출 차례(대조·원본 같음, `_calls.out`) | ⚖️ 호출 차례만 직접 봄, 나머지는 컴파일 판정 |
| 상수는 참조가 없어 추론 불가; 여섯 후보; `ufs_alloc` 안에 그것을 가리키는 쌍 없음 | 내 python(재배치 0), 원본 `__TEXT,__const` 열람 | ✅ 내 오류 ① |
| 4 B 가 같다는 것만으로 자리를 증명할 수 없음 | 설계 판단 | ✅(판정 등급과 한계로 적음) |
| 무결성·기호 메타·함수 경계 시험, 사실 스크립트 보강 | 설계 | ✅ |

### 862.5 결과(2026-11-15; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-ufsalloc-20261115.json`)
내 오류(먼저):
- ① 시험·스테이지·명령을 한 줄에서 `;` 로 이어 돌려, 시험 하나가 실패했는데도 스테이지와 명령 파일이 만들어졌습니다. 실패한 시험은 `edit` 의 약점을 드러냈습니다. `mc68k` 처럼 `m68k` 글자를 품지 않은 다른 철자는 바뀌지 않고 지나갈 수 있었습니다. `edit` 에 지시문 변환 수의 단정을 넣고 시험을 더했습니다. 시험 통과를 확인한 뒤, 방금 만든 스테이지를 지우고 다시 만들었습니다. 명령 파일은 스테이지 내용과 무관해 그대로입니다.
- 계획 단계의 오류 ①–③ 은 862.4 에 적었습니다.
- **스테이지** `m5p862-stage`: `m3p861-stage` 와 경로가 같고, 다른 파일은 `ufs_alloc.c` 하나입니다(1,478 줄). m68k 덮어쓰기와는 표지 64 줄만 다릅니다(`m68k` → `sparc`).
- **도구**: 새 `m5_sparc_ufsalloc.py`(`stage`·`cmd`·`compare`; 순수 부분 `edit`·`symbol_gate`·`obj_symbols`·`manifest_entry`·`compare_at`)와 `test_m5_sparc_ufsalloc` 3/3 을 두었습니다. 시험은 변환·07 같음·`m68k` 없음, 07 변경·표지 빠짐·남은 다른 철자 거부, 기호 관문 거부 열한 가지를 다룹니다. 공유 도구는 바꾸지 않았습니다.
- **run** `m5p862-sparc-1`: 명령은 `m3p815-cc.cmd:78` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 0 B 이고 `output.manifest` 가 맞습니다. 지문은 앞뒤가 같고 §861 과도 같습니다.
- **판정**(미리 정한 기준 모두 충족, `supported: true`, 등급 '텍스트·데이터 일치, 상수는 명시(추정) 배치'):
  - 기본 판정은 `NOT_MATCH` 이고, 사유는 `__TEXT,__const: unverified` 하나뿐입니다. 배치는 `__TEXT,__text` 0xf00487c0·`__DATA,__data` 0xf010e4c8 이고, 절은 9,012·4·1,320 B 입니다. 함수 판정은 모두 MATCH 입니다(`alloccg` 의 `_bdwrite` 셋 포함).
  - `__TEXT,__const` 를 미리 정한 0xf00f4d58 에 명시하면 사유 없는 OBJECT_MATCH 입니다. 대조 자리 0xf00f4d54·0xf00f4d5c 에서는 `__TEXT,__const: fail` 입니다.
  - 기호 관문을 통과했습니다(텍스트 17, 상수 `_ufs_alloc_const_4` 그대로, COMMON 12, 미정의 33).
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 독립 검증 `scratch/p862/verify862.py`(프로젝트 도구를 들이지 않음) 13 항목이 모두 통과했습니다.
    - 스테이지 글을 m68k 덮어쓰기에서 직접 만들어 같음, 명령·stderr·도구·매니페스트·지문을 확인했습니다.
    - 재배치 값을 풀어 `__text`·`__data` 전체가 원본과 같습니다. 상수 4 B 는 0xf00f4d58 의 원본과 같고 이웃과는 다릅니다.
    - 상수를 가리키는 재배치는 없습니다. 원본의 여섯 후보 가운데 0xf00f4d58 만 `_kern_serv_proto` 바로 앞입니다.
    - 기호 집합을 확인했고, 원본 기호표 전체에 두 기호가 없습니다.
- **해석과 한계**: SPARC 183.34 의 `ufs_alloc` 에는 i386 실린더 그룹 바이트 교환과 `blkpref` 의 큰 끝 읽기(계획 214)가 없습니다(m68k 계획 452 와 같음). 07 의 다른 x86 동기 줄은 SPARC 에서도 맞았습니다. 상수 자리는 링크 차례와 이웃에 의한 추정이고, 4 B 가 같다는 것은 증명이 아닙니다. 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다.
- **집계는 바뀌지 않습니다**(07 불변; 172 + 23 + 2, 남은 24). 반영하면 `_byte_swap_cylgroup` 링크 의무가 풀립니다. 이 객체를 어느 집계에 넣을지(명시 상수 배치)는 반영 꼴과 함께 사용자 결정입니다.

## 863. M5-SPARC-46 — D208: `ufs_alloc.c` 의 SPARC 꼴(§862 `a01`)을 SPARC 덮어쓰기로 07 에 반영하고 명시 상수 배치로 OBJECT_MATCH 에 셈(코딩 전 계획, 2026-11-15; 실기는 컴파일만)

### 863.1 사실(python·열람)
- **D208**(사용자 확정): ① `07_kernel/v183.34/sparc/src/bsd/ufs/ufs_alloc.c` = 07 본 파일 + §862 `a01` 의 64 줄입니다. 공통 덮어쓰기는 만들지 않고, m68k 는 계획 452 덮어쓰기를 그대로 쓰며, 07 본 트리는 바꾸지 않습니다. ② 이 객체를 m68k §452 처럼 명시 상수 배치 하나를 넣은 OBJECT_MATCH 로 셉니다. 기본 L1 판정과 배치 근거는 기록에 그대로 둡니다.
- **07 본 파일** `07_kernel/src/bsd/ufs/ufs_alloc.c`(1,414 줄, SHA `aa049fac…`; PROVENANCE 567 행 `nextmach`, NeXTMach `f6bdb9c3…` `mk-108.1/ufs/ufs_alloc.c`, 고지는 파일 안).
- **SPARC 덮어쓰기 트리** `src/bsd/ufs/` 에는 `ufs_dir.c`·`ufs_dsort.c`·`ufs_inode.c`·`ufs_vnodeops.c` 가 있습니다. `SPARC_C` 는 열한 파일이고, `stage_sparc.py` 의 마지막 계획은 861(관문 32)입니다.
- **§862 탐침**: 스테이지 `m5p862-stage`(1,478 줄, 표지 `plan 862 (SPARC)` 64 줄), 객체 `P862__L2_155__ufs_alloc.o`(`8a3bff61…`). 기본 판정의 사유는 `__TEXT,__const: unverified` 하나뿐입니다. `__TEXT,__const` 를 0xf00f4d58 에 명시하면 사유 없는 OBJECT_MATCH 이고, 이웃 0xf00f4d54·0xf00f4d5c 에서는 `fail` 입니다.
- **python 모의**: `a01` 의 표지 번호만 863 으로 한 글은 1,478 줄·표지 64 줄입니다. 표지 줄을 떼면 07 본 파일이고, 번호를 862 로 하면 §862 스테이지 파일입니다.
- **집계 기준**(python): `verdicts_now()` + §848·§850·§855·§857·§859·§861 `changed`; CBI = §825 + `miniMon` + `nfs_vnodeops`. `V815__L2_155__ufs_alloc.o` 는 NOT_MATCH, CBI·L1_RESOLVED 에 없음. 172/23/2/24 → 반영 시 173/23/2/23(D208 ②).
- **링크 의무**(§861): `ufs_alloc` 의 `_byte_swap_cylgroup` 과 `ufs_vfsops` 의 `_byte_swap_ints`·`_byte_swap_superblock` 이 남아 있습니다. 반영 뒤 `ufs_vfsops` 의 둘만 남아야 합니다.
- 기록 줄 수: PROVENANCE 1308, MODIFICATIONS 843, `v183.34/README.md` 60. 관문 32.

### 863.2 방법
1. **07 파일**: `a01` 과 같은 64 줄을 표지 `plan 863 (SPARC)` 로 둡니다(1,478 줄). 글은 `stage_sparc.py` 의 `ufsalloc_build(main, m68k, n)` 이 m68k 덮어쓰기(07 의 일부)에서 만듭니다. 표지 줄만 `#ifndef m68k`·`#if m68k` → `sparc`, 표지 번호, 설명의 m68k → SPARC 로 바꿉니다. 지시문 변환 수를 단정하고, `m68k` 글자가 남지 않음도 단정합니다.
   - 차이 `06_reconstruction/evidence/sparc-ufs_alloc.diff`(`diff -u --label`).
   - `PROVENANCE.tsv` 1 행(1308 → 1309; 일곱 칸): `nextmach+derived` / NeXTMach URL·전체 리비전 `f6bdb9c3268f0eadc545d41bcc0564453b17001e` + 07 본 파일 경유 SHA + D013·D024·D208 / `mk-108.1/ufs/ufs_alloc.c:622`(`blkpref`; 읽기 `:634`·`:643`·`:646`·`:667`·`:669`), 실린더 그룹 검사 `:771`·`:830`·`:1061`·`:1144`·`:1240` / 고지는 파일 안, 물려받은 작성 줄은 그대로, 새로 쓴 것은 표지 줄(m68k 계획 452 와 같은 꼴, D024) / 편집 설명·근거·차이 파일·덮어쓰기 SHA·상수 배치 근거 / §862·§863 기록.
   - `MODIFICATIONS.md` 1 행(843 → 844). `v183.34/README.md`: 46 행의 '`ufs_byte_order.c` 의 함수를 아직 참조하는 SPARC 객체는 `ufs_alloc`…·`ufs_vfsops`…' 를 '`ufs_vfsops`…' 만으로 고치고, `ufs_alloc` 문장 하나를 더합니다. HANDOFF(13 행 '마지막 D207', 25 행)·STATUS(32 행)의 '반영 결정 대기'·링크 의무 문구를 고칩니다.
2. **`stage_sparc.py --plan 863`**:
   - `SPARC_C` 에 `'src/bsd/ufs/ufs_alloc.c': 863`, `STAGE_861`.
   - `ufsalloc_build(main_text, m68k_text, n)`·`ufsalloc_restore(overlay, main, m68k)`(build 전체 바이트 단정이면 main).
   - `precheck_863`: 비교 스테이지 `m3p861-stage`, 경로 같음, 다른 파일은 `ufs_alloc.c` 하나. 소비한 m68k 덮어쓰기 SHA 를 단정합니다(`a115a0d2d70119d5…`). 덮어쓰기 = `ufsalloc_build(07, m68k, 863)` 입니다. 덮어쓰기의 표지 번호만 862 로 바꾼 글이 고정된 §862 스테이지 파일과 바이트째 같아야 합니다(표지 줄 안의 실제 글 변경을 잡음). 출처가 SPARC 덮어쓰기여야 합니다.
   - 관문: 861 관문 32 개 + `sparc861`, 모두 33 개(`((861, STAGE_861),)` 를 `PLAN >= 863` 로). 선택 두 곳, 허용 목록, 머리 설명. 스테이지 `m3p863-stage`.
3. **run** `m3p863-cc`: `m3p815-cc.cmd:78` 에서 `-o` 만 `stage/V863__L2_155__ufs_alloc.o`. 지문 앞뒤(§862 지문과 같아야 함), LOCK, `collect`.
4. **판정**(미리 정함; `m5_sparc_ufsalloc.py` 에 `adopt-cmd`·`adopt-compare`; 탐침 상수·동작은 그대로, 머리 설명의 '07 unchanged' 는 탐침 한정):
   - run 무결성(`output.manifest` 포함), 종료 0, stderr 0 B(§862 run 과 같음), `tools.actual` 이 §862 run·`m3p832-cc` 와 같음.
   - 새 객체가 §862 객체와 파일째 같음(실제 컴파일로 판정).
   - L1(`compare()` 직접): 기본 사유가 `__TEXT,__const: unverified` 하나이고 배치 0xf00487c0·0xf010e4c8; `__TEXT,__const` 0xf00f4d58 명시에서 사유 없는 OBJECT_MATCH; 이웃 두 자리는 `fail`.
   - 매니페스트(계획 863, 사전 검사 3 개 참, 출처), 관문 33 개(이름 집합 = §861 이름 + `sparc861`), PROVENANCE·MODIFICATIONS.
   - **재집계**(python): `verdicts_now()` + §848·§850·§855·§857·§859·§861 `changed`(이전 값 단정), CBI 는 `cbi_now`. 이 객체의 변경은 `NOT_MATCH → OBJECT_MATCH` 로 적고, 근거 `explicit_placement: {'__TEXT,__const': '0xf00f4d58'}`(D208)를 같은 기록에 둡니다. 172/23/2/24 → 173/23/2/23.
   - 기록 `09_validation/reconstruction/m5-sparc-ufsalloc-adopt-20261115.json`(소비한 기록·도구 해시와 한계). 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험: `ufsalloc_restore` 의 누락·중복·표지 줄 변조·끼운 자리 옮김·표지 없는 줄 변조·추가 표지·탐침 표지·07 변경·m68k 덮어쓰기 변경(표지 줄 안의 실제 글 포함) 거부, `SPARC_C` 863 문턱. 재집계 시험: §861 변경을 빼면 다름, 두 번 적용은 거부. 분류 시험: 명시 배치 결과가 없거나 다른 자리면 OBJECT_MATCH 로 세지 않음.
   - 회귀(출력은 `scratch/p863/` 에만): §837·§841·§846·§848·§850·§853·§855·§857·§859·§861 `adopt-compare`, §854·§856·§858·§860·§862 `compare`(도구 SHA 칸 말고 같음).
   - 독립 검증 `scratch/p863/verify863.py`: 덮어쓰기를 07·m68k 덮어쓰기에서 직접 만들어 같음, §862 스테이지와 표지 64 줄만 다름, 차이 파일 재생성, 스테이지·명령 줄·stderr·지문·매니페스트, 객체 = §862 객체, 재배치 값을 풀어 `__text`·`__data` 가 원본과 같음, 상수 4 B = 0xf00f4d58·이웃과 다름, 자체 재집계(이 절이 쓰는 기록의 명시 목록; glob 쓰지 않음), 관문 33, 기록(백업이 앞부분이고 그 뒤 첫 행이 이 행; 줄 수에 기대지 않음), 링크 의무(가장 새 객체 목록: 832 + 834…863 의 반영 run): 정의 파일 함수의 참조는 `ufs_vfsops` 둘만 남음. `verify862` 는 '덮어쓰기 없음' 전제 하나만 실패함. 이전 검증기(853·855·857·859·861)를 다시 돌려 실패 항목이 재집계 glob·줄 수 검사 두 종류뿐임을 적음(고치지 않음).

### 863.3 하지 않는 것
- 상수를 다른 자리에 두거나 지우는 것, 07 본 트리·공통·m68k 덮어쓰기 변경, 이전 검증 기록·run·스테이지 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 863.4 codex 검토와 재검증(작업 `k0w8q0m1n`, 2026-11-15)
내 오류(먼저):
- ① 앞 절 독립 검증기를 시간에 안정적이지 않게 썼습니다(codex 회신 전에 내가 먼저 찾음). 재집계는 기록을 `m5-sparc-*-adopt-2026111[45].json` glob 으로 모으고, PROVENANCE·MODIFICATIONS 는 '백업 + 1 줄' 로 셉니다. 그래서 뒤 절이 기록을 더하면 깨집니다. 지금 `verify853`·`855`·`857`·`859` 가 그 두 검사에서 실패하고(실행 출력), `verify861` 도 이번 기록이 생기면 같은 꼴로 깨집니다. 산출물이 바뀐 것은 아닙니다. 도구의 `adopt-compare` 는 명시 목록을 써서 회귀가 통과했습니다. 앞으로의 검증기는 그 절에서 쓰는 기록을 명시 목록으로, PROVENANCE·MODIFICATIONS 는 '백업 = 앞부분이고 그 뒤 첫 행이 이 행' 으로 셉니다. 이전 검증기는 기록으로 남기므로 고치지 않고, 실패의 원인 종류만 적습니다.
- ② `m5_sparc_ufsalloc.edit()` 은 표지 줄의 구조·지시문 변환만 보고, 표지 줄 안의 실제 글 변경은 받아들입니다. 내 python 에서 `fs_maxbpg == 0` → `== 1` 로 바꾼 m68k 글을 그대로 받아들였습니다. 사전 검사는 고정된 §862 스테이지 파일과의 바이트 비교와, 소비한 m68k 덮어쓰기 SHA 단정을 함께 해야 합니다.
- ③ README 46 행의 '`ufs_byte_order.c` 의 함수를 아직 참조하는 SPARC 객체는 `ufs_alloc`·`ufs_vfsops`' 를 덧붙이지 말고 고쳐야 한다는 점을 적지 않았습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 줄 수·표지 64·복원·번호 바꿈 = §862 스테이지·`SPARC_C` 11·관문 32 → 33·기록 줄 수 | 863.1 의 내 python 모의·`wc` 출력 | ✅ |
| 재집계 사슬 166 → … → 172, 반영 시 173/23/2/23, 두 번 적용 거부 | 863.1 의 내 python, `apply_changes` 단정 | ✅ |
| 표지 줄 안의 실제 글 변경을 `edit()` 이 받아들임; 고정 탐침 비교가 필요 | 내 python(`accepted True`, 탐침과 다름) | ✅ 내 오류 ② |
| `apply_changes` 는 `changed` 만 씀; 기본·명시 결과를 함께 기록 | `m5_sparc_nfsvn.py` 의 `apply_changes` 열람 | ✅ |
| 이전 검증기(857·859·861)의 glob 이 새 기록을 섞음 | 내 실행 출력(853·855·857·859 실패, 861 통과) | ✅ 내 오류 ① |
| 링크 의무: 반영 뒤 `ufs_vfsops` 의 둘만 남음 | §861 의 내 전수(셋 → 이번 뒤 하나) | ✅(반영 뒤 검증기에서 판정) |
| NeXTMach `blkpref` 622, 읽기 634·643·646·667·669, 실린더 검사 771·830·1061·1144·1240 | 그 줄 열람 | ✅ |
| README 46 행·HANDOFF 13 행('마지막 D207')·25 행·STATUS 32 행 갱신 | `sed`·`grep` 출력 | ✅ 내 오류 ③ |
| 분류 음성 시험(명시 배치 없음·다른 자리), 기록 분리 | 설계 | ✅ |

### 863.5 결과(2026-11-15; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-ufsalloc-adopt-20261115.json`)
내 오류(먼저): 이번 절의 실행·판정에서 새로 찾은 내 오류는 없습니다. 계획 단계의 오류 ①–③ 은 863.4 에 적었습니다(① 이전 검증기의 시간 불안정은 아래에 정리).
- **07 파일**:
  - `07_kernel/v183.34/sparc/src/bsd/ufs/ufs_alloc.c`(1,478 줄, SHA `d0801eed…`) = `ufsalloc_build(07, m68k 덮어쓰기, 863)` 입니다. 표지 `plan 863 (SPARC)` 64 줄이며, 고정된 §862 스테이지 파일과는 표지 번호만 다릅니다. 차이는 `06_reconstruction/evidence/sparc-ufs_alloc.diff`(177 줄)입니다.
  - `PROVENANCE.tsv` 1309 줄(`nextmach+derived`, 일곱 칸, NeXTMach `:622`·`:634`…·`:771`…), `MODIFICATIONS.md` 844 줄, `DECISIONS.md` D208 을 고쳤습니다.
  - `v183.34/README.md` 는 46 행의 남은 의무 문장을 `ufs_vfsops` 만으로 고치고, `ufs_alloc` 문장을 더했습니다.
  - 07 본 트리는 그대로이고(`git status` 0), 공통 덮어쓰기는 없으며, m68k 덮어쓰기도 그대로입니다(`a115a0d2…`).
- **도구**:
  - `stage_sparc.py --plan 863`: `SPARC_C` 등록, `STAGE_861`·`UA_*`(m68k 덮어쓰기 SHA 고정), `ufsalloc_build`·`ufsalloc_restore`·`precheck_863`(고정 §862 스테이지와 바이트 비교), 관문 `sparc861`, 선택·허용 목록, 머리 설명을 고쳤습니다.
  - `m5_sparc_ufsalloc.py`: `adopt-cmd`·`adopt-compare`, `changes_863`, `classify`(D208 의 분류 규칙), 머리 설명(탐침 한정 '07 unchanged')을 고쳤습니다.
  - 시험: `test_stage_sparc` 17/17(`ufsalloc_restore` 의 누락·중복·표지 줄 변조·옮김·표지 없는 줄 변조·추가 표지·탐침 꼴·07 변경·m68k 표지 줄 안의 글 변경 거부, 고정 탐침이 그 변경을 잡음, 863 문턱), `test_m5_sparc_ufsalloc` 5/5(§861 변경 빠짐·두 번, 분류의 거부 일곱 가지). 그 밖의 SPARC 시험도 모두 통과했습니다.
- **스테이지·관문**: `m3p863-stage`(파일 891, 사전 검사 3/3)를 만들었습니다. 관문 33 개가 모두 참이고, 이름 집합 = §861 이름 + `sparc861` 입니다.
- **run** `m3p863-cc`: 명령은 `m3p815-cc.cmd:78` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 0 B 이고, `output.manifest` 가 맞습니다. 지문은 앞뒤가 같고 §862 와도 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`):
  - 새 객체 `V863__L2_155__ufs_alloc.o` 가 §862 객체와 파일째 같습니다(`8a3bff61…`).
  - 기본 L1 은 `NOT_MATCH`(사유 `__TEXT,__const: unverified` 하나)입니다. `__TEXT,__const` 0xf00f4d58 명시에서 사유 없는 OBJECT_MATCH, 이웃 두 자리는 `fail` 입니다.
  - D208 에 따라 셈 판정은 OBJECT_MATCH 이고, 근거(`basis`: D208, 기본 L1, 명시 배치)를 기록에 둡니다.
- **집계.** OBJECT_MATCH 172 → **173**(`ufs_alloc`, 명시 상수 배치 하나) + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2 입니다. 남은 것은 **23** 입니다.
- **링크 의무**: 가장 새 객체 목록(221 = `m3p832-cc` + 반영 run 13 개)에서 `_byte_swap_cylgroup`·`_verify_and_swap_cg` 와 앞 일곱 기호를 정의·참조하는 객체가 없습니다. `ufs_byte_order.c` 함수를 아직 참조하는 것은 `ufs_vfsops`(`_byte_swap_ints`·`_byte_swap_superblock`) 하나입니다(독립 검증).
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 고친 도구로 §837·§841·§846·§848·§850·§853·§855·§857·§859·§861 `adopt-compare` 와 §854·§856·§858·§860·§862 `compare` 를 다시 돌리면 도구 SHA 칸 말고 같습니다(출력은 `scratch/p863/re*.json`).
  - 독립 검증 `scratch/p863/verify863.py`(프로젝트 도구를 들이지 않음) 18 항목이 모두 통과했습니다.
    - 재집계는 이 절이 쓰는 변경 기록 15 개의 명시 목록으로 했습니다. 기록 검사는 '백업이 앞부분이고 그 뒤 첫 행이 이 행' 으로 했습니다.
    - `verify862` 는 이전 전제('덮어쓰기 없음') 하나만 실패합니다.
- **이전 검증기의 현재 상태**(`scratch/p863/historical_verifiers.out`; 고치지 않음):
  - 851·852·854 는 그대로 통과합니다.
  - 856·858·860·862 는 '덮어쓰기 없음' 전제 하나만 실패합니다(뒤 절의 반영으로 덮어쓰기가 생김).
  - 853·857·859·861 은 재집계 glob 과 기록 줄 수 검사 두 종류만 실패합니다. 855 는 기록 줄 수 검사만 실패합니다.
  - 850 은 재집계 glob 에 뒤의 CBI 기록(`nfsvn-adopt`, `object_match` 칸 없음)이 섞여 멈춥니다.
  - 모두 뒤 절의 기록·덮어쓰기가 생겨 깨진 시간 의존 검사이며, 산출물(객체·덮어쓰기·기록)의 바뀜이 아닙니다. 도구의 `adopt-compare` 회귀는 명시 목록이라 모두 통과합니다.
- **한계**: D208 의 셈은 명시 배치 하나를 넣은 OBJECT_MATCH 입니다. 기본 L1 은 NOT_MATCH 이고, 상수 자리는 링크 차례·이웃에 의한 추정이며, 4 B 일치는 증명이 아닙니다. 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다.

## 864. M5-SPARC-47 — `ufs_vfsops` 의 i386 슈퍼블록 바이트 교환(계획 216)이 SPARC 원본에 없음을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만)

### 864.1 사실(python·열람; `scratch/p864/facts1.py`·`facts2.py`, 출력 `_sizes.out`·`_calls.out`)
- **소스**: SPARC 는 07 본 파일 `07_kernel/src/bsd/ufs/ufs_vfsops.c`(791 줄, SHA `c31c7bd0…`; PROVENANCE 569 행 `nextmach`)를 컴파일합니다. 공통·SPARC 덮어쓰기는 없고, m68k 덮어쓰기(계획 450)는 SPARC 에 쓰이지 않습니다. `m3p863-stage` 의 파일은 07 본 파일과 같습니다.
- **지금 SPARC 객체** `V815__`·`V832__L2_157__ufs_vfsops.o`(같은 SHA `1df84d69…`; 의존 85 개가 `m3p832-stage`·`m3p863-stage` 에서 같음): `__text` 3,316 B · `__data` 203 B. L1 `NOT_MATCH`(`__text` 참조 82 다름·7 미검증, `__data` 참조 3 다름).
- **원본**: M2 후보 `sparc-146` 는 시작 0xf00506e8, 끝 [0xf00512cc, 0xf005138c](`exact` 0)입니다. §804 표의 `sparc-146` 함수 11 개(이름은 `_sbupdate` 하나)와, 그 뒤 0xf0051380 의 12 B 함수('window-after-sparc-146')가 이어집니다. 합 3,236 B = 0xf005138c − 0xf00506e8 입니다(python). §856 에서 `ufs_vnodeops` 가 0xf005138c 에서 시작함을 보였습니다.
- **함수별 크기**(차례대로 12 대 12, python): 다른 것은 `mountfs` +60, `sbupdate` +20 입니다. 합 80 = 3,316 − 3,236 입니다. 프레임(`save %sp, -N`)은 열두 함수 모두 원본과 같습니다(`facts2.py` 는 함수 끝을 넘어 읽어 마지막 12 B 함수의 원본에 다음 함수의 `save` 를 하나 더 셌음; 864.4). `mountfs` 도 −176 으로 같습니다. 그래서 m68k 와 달리 계획 216.1 의 `char unused[64]` 는 SPARC 에서 그대로 맞는 것으로 봅니다.
- **직접 호출 차례**(`_calls.out`; 간접 호출은 세지 않음): 객체에만 `_byte_swap_superblock`(`mountfs` 넷·`sbupdate` 하나)·`_byte_swap_ints`(`mountfs`·`sbupdate` 각 하나)가 있습니다. 그 밖의 '다름' 은 원본 쪽 이름 없는 지역 함수 주소와 객체의 이름(같은 대상), `_blkclr`/`_bzero`(같은 주소 0xf0094e58의 별명)뿐입니다. `_copyin`(0xf0098058)·`_copyinmsg`(0xf00980b0)는 SPARC 에서 다른 주소지만 호출 차례는 같습니다.
- **원본 기호표**: SPARC 에는 `_byte_swap_superblock`·`_byte_swap_ints` 가 없습니다. REMOUNT 경로(0xf00509c0 `bne,a`·0xf00509c4 `mov`)에는 `tp->b_un.b_fs` 적재가 없습니다(NeXTMach `ufs_vfsops.c:245–247` 과 같음).
- **데이터**: `_ufs_vfsops` 0xf010f090·`_mounttab` 0xf010f0ac(+28)이고, 재배치 밖의 데이터 바이트는 0xf010f090 부터 원본과 모두 같습니다(python).
- **07 의 교환 줄**(계획 216): 257–258 행(`fsp = tp->b_un.b_fs;` + 교환, REMOUNT 경로)·308·329·337·416·691·715 행, 일곱 묶음입니다. m68k 덮어쓰기는 이 일곱 묶음을 `#ifndef m68k` 로 감싸고(14 줄), `unused` 를 `#if m68k char unused[58]` 로 둡니다(4 줄, D073). m68k 는 OBJECT_MATCH 였습니다(§450.2).
- **기호**(대조, python): SECT 16(텍스트 12 + 데이터 4: `_ufs_vfsops` 0·`_mounttab` 28 외부, 지역 `_ufsrootdone.24` 32·`_initdone.27` 44)·COMMON 14·UNDF 37.
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:391`(`-c`; 392 행은 `-M`). 대조 stderr `m3p815-cc/out/_log/316.err` 는 0 B 입니다.
- **링크 의무**(§863): 이 객체의 `_byte_swap_superblock`·`_byte_swap_ints` 가 마지막 남은 바이트 교환 의무입니다.

### 864.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_ufsvfsops.py`; §858 의 짜임; 07 변경 없음)
1. **변형**(실행 전 고정, 하나): `v01` = 07 본 파일의 일곱 교환 묶음(257–258·308·329·337·416·691·715 행)을 각각 `#ifndef\tsparc\t/* plan 864 (SPARC): i386 byte swap (plan 216) not in the SPARC original */` … `#endif\t/* plan 864 (SPARC) */` 로 감쌉니다(m68k 의 일곱 쌍과 같은 자리, 끼운 줄 14, 805 줄). `unused` 는 바꾸지 않습니다.
2. **스테이지** `08_build/runs/tools/m5p864-stage` = `m3p863-stage` 사본 + `ufs_vfsops.c` 한 파일만(단정, 매니페스트).
3. **run** `m5p864-sparc-1`: `m3p815-cc.cmd:391` 에서 `-o` 만 `stage/P864__L2_157__ufs_vfsops.o`. 지문 앞뒤(§863 지문과 같아야 함), LOCK, `collect`.
4. **판정**(미리 정함):
   - 관문: run 무결성(`DONE`, `FAILED` 없음, 입력·도구 목록, 스테이지, `-o` 만 다른 명령, `output.manifest`), 종료 0, stderr 0 B(대조와 같음), `tools.actual` 이 `m3p832-cc` 와 같음, 대조 객체·이미지 SHA.
   - 기호 관문(대조와 이름으로): 텍스트 12(이름·결합·중복 없음), 외부 데이터 `_ufs_vfsops`·`_mounttab`(이름·오프셋), 지역 데이터 둘은 `_ufsrootdone.N`·`_initdone.N` 꼴·비외부·같은 오프셋(꼬리 번호는 바뀌어도 됨), COMMON 14(이름·크기), 미정의 = 대조 37 − 두 교환 기호(35), 절은 `__text`·`__data` 둘.
   - 지지: `compare()`(배치는 기호로, `placements` 를 직접 씀)가 사유 없는 OBJECT_MATCH, `__text` 3,236 B 가 0xf00506e8, `__data` 203 B 가 0xf010f090. 지지 판정은 관문을 모두 만족할 때만 참입니다(`supported = gates_ok and …`).
   - 실행 뒤 `mountfs` 의 프레임이 −176 그대로인지 함수 안에서만 읽어 적습니다.
   - 지지 안 되면 함수별 바이트·참조 차이와 프레임을 남기고(특히 `mountfs`), 다음 변형(`unused` 크기)은 결과를 보고 다시 계획합니다.
5. **m68k·x86 은 컴파일하지 않습니다.** 07 반영 꼴은 사용자 결정입니다. 탐침이 지지돼도 반영·집계는 바꾸지 않습니다.
6. **기록** `09_validation/reconstruction/m5-sparc-ufsvfsops-20261115.json`(전체 해시·지문·명령·배치·함수 진단, 한계). 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험(`test_m5_sparc_ufsvfsops.py`): 편집 자리·줄 수, m68k 덮어쓰기의 일곱 쌍과 같은 자리, 앵커 변조·이동 거부, 구간 밖 줄 불변, 기호 관문 거부(텍스트 결합 바뀜·중복, 지역 기호 하나씩 다른 이름·외부·다른 오프셋·두 오프셋 맞바꿈, 외부 데이터 오프셋, COMMON 크기, 미정의 더·덜, 다른 절).
   - 한계: STABS 는 판정 밖, 소스 표기와 `unused` 자리 메움은 추정, 실행·커널 전체 호환은 주장하지 않음.
   - 독립 검증 `scratch/p864/verify864.py`(프로젝트 도구를 들이지 않음; 재집계 없음, 시간에 안정적인 검사만): 스테이지 글 직접 구성, 명령 줄, 지문, 재배치 값을 대상까지 풀어 `__text`(0xf00506e8)·`__data` 전체가 원본과 같음(마지막 부분 낱말은 절 안 바이트만), 원본 기호표에 두 기호 없음.

### 864.3 하지 않는 것
- 07 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 이전 기록·run 변경, 커밋

### 864.4 codex 검토와 재검증(작업 `kkbabx2mk`, 2026-11-15)
내 오류(먼저):
- ① `facts2.py` 의 프레임 판독이 함수 끝을 넘어 16 B 를 읽었습니다(`range(a, a+16, 4)`). 그래서 12 B 함수(0xf0051380)에서 다음 함수의 `save`(0xf005138c, 0x9de3bf98)까지 세어 원본 프레임을 `[-104, -104]` 로 적었습니다. 다른 함수의 프레임 판정은 맞습니다. 판독은 함수 끝 안으로 묶어야 합니다.
- ② '호출 차례' 는 직접 호출(`call`)만 셈한 것이라 간접 호출은 빠져 있습니다. 문구를 '직접 호출 차례' 로 고칩니다.
- ③ 데이터의 예상 자리를 '기호로 정해진 자리' 로만 적었습니다. 미리 0xf010f090 으로 고정해야 합니다(회신 전 내 python: `_ufs_vfsops` 0xf010f090·`_mounttab` 0xf010f0ac, 재배치 밖 데이터 바이트 차이 0).
- ④ 판정 문구에서 관문과 지지를 함께 만족해야 한다고 적지 않았습니다. 또 앞 절 §858 의 기호 관문은 텍스트 결합(외부/지역)을 보지 않았습니다(`m5_sparc_ufsdir.py:64–70`). 이번 도구는 둘 다 넣습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 소스·대조·의존 85·크기·차이 둘(+60·+20)·합 80 | 864.1 의 내 python 출력 | ✅ |
| 0xf0051380 의 12 B 는 `save; ret; restore …` 이고, `_ufs_badvfsop` 은 차례·몸으로 추정 | 내 python: 0xf005138c 의 다음 `save` | ✅(추정으로 적음) |
| 프레임 판독이 함수 끝을 넘음 | `facts2.py:11` 열람 | ✅ 내 오류 ① |
| 호출은 직접 호출만 셈 | 사실 스크립트의 `w>>30==1` | ✅ 내 오류 ② |
| REMOUNT 경로: 원본 0xf00509c0 `bne,a`·0xf00509c4 `mov` 로 `b_un.b_fs` 적재 없음 → 257 행도 감쌈 | 내 python 해독, NeXTMach `ufs_vfsops.c:245–247` 열람 | ✅ |
| 계획 216 의 다른 줄(장치 블록 크기 간접 호출 등)은 SPARC 에도 있음 | 함수 크기·프레임·직접 호출 같음(내 출력) | ⚖️ 간접 호출은 실행이 판정 |
| 기호: 16/14/37, 예상 35, 데이터 오프셋 0·28·32·44, 데이터 자리 0xf010f090 | 내 python | ✅ 내 오류 ③ |
| 관문과 지지를 함께, 텍스트 결합 포함; 지역 기호 하나하나 시험 | `m5_sparc_ufsdir.py:64–70` 열람 | ✅ 내 오류 ④ |
| 한계: STABS 제외, 소스 표기·자리 메움은 추정, 실행·커널 전체 보증 아님 | 설계 | ✅ |

### 864.5 결과(2026-11-15; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-ufsvfsops-20261115.json`)
내 오류(먼저): 이번 절의 실행·판정에서 새로 찾은 내 오류는 없습니다. 계획 단계의 오류 ①–④ 는 864.4 에 적었습니다.
- **스테이지** `m5p864-stage`: `m3p863-stage` 와 경로가 같고, 다른 파일은 `ufs_vfsops.c` 하나입니다(805 줄; 교환 묶음 일곱 개를 `#ifndef sparc`, m68k 덮어쓰기의 일곱 쌍과 같은 묶음).
- **도구**: 새 `m5_sparc_ufsvfsops.py`(`stage`·`cmd`·`compare`; 순수 부분 `edit`·`symbol_gate`·`obj_symbols`·`manifest_entry`·`frames`)와 `test_m5_sparc_ufsvfsops` 3/3 을 두었습니다. 시험은 편집, m68k 의 일곱 쌍과 같은 묶음, 앵커 변조, 기호 관문 거부 열두 가지(텍스트 결합 바뀜·중복, 지역 기호 하나씩·맞바꿈 등)를 다룹니다. `supported` 는 관문을 모두 만족할 때만 참입니다. 공유 도구는 바꾸지 않았습니다.
- **run** `m5p864-sparc-1`: 명령은 `m3p815-cc.cmd:391` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 0 B 이고 `output.manifest` 가 맞습니다. 지문은 앞뒤가 같고 §863 과도 같습니다.
- **판정**(미리 정한 기준 모두 충족, `gates_ok`·`supported` 참):
  - 객체(`P864__…`)의 L1 은 **사유 없는 OBJECT_MATCH** 입니다. 배치는 `__TEXT,__text` 0xf00506e8·`__DATA,__data` 0xf010f090 이고, 절은 3,236·203 B 입니다.
  - `mountfs` 프레임은 함수 안에서 읽어 −176 입니다(`unused[64]` 그대로 맞음).
  - 기호 관문을 통과했습니다(텍스트 12 결합 포함, 데이터 외부 둘·지역 둘, COMMON 14, 미정의 35).
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 독립 검증 `scratch/p864/verify864.py`(프로젝트 도구를 들이지 않음; 재집계 없이 시간에 안정적인 검사만) 13 항목이 모두 통과했습니다.
    - 스테이지 글 직접 구성, NeXTMach 의 REMOUNT 꼴, 명령·stderr·도구·매니페스트·지문을 확인했습니다.
    - 재배치 값을 풀어 `__text`·`__data` 전체가 원본과 같고, `mountfs` 프레임과 기호 집합도 확인했습니다.
    - 원본 기호표 전체에 두 기호가 없고, REMOUNT 의 `bne,a` 도 확인했습니다.
- **해석과 한계**: SPARC 183.34 의 `ufs_vfsops` 에는 i386 슈퍼블록 바이트 교환(계획 216)이 없습니다(m68k 계획 450 과 같음). 다만 SPARC 는 m68k 와 달리 `unused[64]`(x86 크기)로 프레임이 맞습니다. 소스 표기와 자리 메움은 추정이며, 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다. STABS 는 판정 밖입니다.
- **집계는 바뀌지 않습니다**(07 불변; 173 + 23 + 2, 남은 23). 반영하면 OBJECT_MATCH 174, 남은 22 가 되고, 마지막 바이트 교환 링크 의무도 풀립니다. 07 반영 꼴은 사용자 결정입니다.

## 865. M5-SPARC-48 — D209: `ufs_vfsops.c` 의 SPARC 꼴(§864 `v01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만)

### 865.1 사실(python·열람)
- **D209**(사용자 확정): `07_kernel/v183.34/sparc/src/bsd/ufs/ufs_vfsops.c` = 07 본 파일 + §864 `v01` 의 14 줄. `unused[64]` 는 바꾸지 않습니다. 공통 덮어쓰기는 만들지 않습니다. m68k 는 계획 450 덮어쓰기를 그대로 쓰고, 07 본 트리는 바꾸지 않습니다. 같은 꼴(끼운 줄만 있는 덮어쓰기)의 선례는 §859·§861 입니다.
- **07 본 파일** `07_kernel/src/bsd/ufs/ufs_vfsops.c`(791 줄, SHA `c31c7bd0…`; PROVENANCE 569 행 `nextmach`, NeXTMach `f6bdb9c3…` `mk-108.1/ufs/ufs_vfsops.c`, 고지는 파일 안).
- **SPARC 덮어쓰기 트리** `src/bsd/ufs/` 에는 다섯 파일(`ufs_alloc`·`ufs_dir`·`ufs_dsort`·`ufs_inode`·`ufs_vnodeops`)이 있습니다. `SPARC_C` 는 열두 파일이고, `stage_sparc.py` 의 마지막 계획은 863(관문 33)입니다.
- **§864 탐침**: 스테이지 `m5p864-stage`(805 줄, 표지 `plan 864 (SPARC)` 14 줄), 객체 `P864__L2_157__ufs_vfsops.o`(`539e2e93…`)가 사유 없는 OBJECT_MATCH, 배치 0xf00506e8·0xf010f090.
- **python 모의**: `v01` 의 표지 번호만 865 로 한 글은 805 줄, 표지 14 줄(257·260·310·312·333·335·343·345·424·426·701·703·727·729 행)입니다. 표지 줄을 떼면 07 본 파일이고, 번호를 864 로 되돌리면 §864 스테이지 파일입니다.
- **집계 기준**(python): `verdicts_now()` + §848·§850·§855·§857·§859·§861·§863 `changed`; CBI = §825 + `miniMon` + `nfs_vnodeops`. `V815__L2_157__ufs_vfsops.o` 는 NOT_MATCH, CBI·L1_RESOLVED 에 없음. 173/23/2/23 → 반영 시 174/23/2/22.
- **링크 의무**(§863): `ufs_byte_order.c` 함수를 아직 참조하는 것은 `ufs_vfsops` 의 `_byte_swap_ints`·`_byte_swap_superblock` 하나뿐입니다. 반영 뒤에는 없어야 합니다.
- 기록 줄 수: PROVENANCE 1309, MODIFICATIONS 844, `v183.34/README.md` 60. 관문 33.

### 865.2 방법
1. **07 파일**: `ufsvfsops_build(main, 865)` 가 07 본 파일에서 직접 만듭니다(다른 덮어쓰기에 기대지 않음). 일곱 묶음을 각각 `#ifndef\tsparc\t/* plan 865 (SPARC): i386 byte swap (plan 216) not in the SPARC original */` … `#endif\t/* plan 865 (SPARC) */` 로 감쌉니다(탐침과 같은 글에 번호만 865; 앵커 여덟 줄 단정; 805 줄).
   - 차이 `06_reconstruction/evidence/sparc-ufs_vfsops.diff`(`diff -u --label`).
   - `PROVENANCE.tsv` 1 행(1309 → 1310; 일곱 칸): `nextmach+derived` / NeXTMach URL·전체 리비전 + 07 본 파일 경유 SHA + D013·D024·D209 / `mk-108.1/ufs/ufs_vfsops.c:202`(`mountfs`)·`:661`(`sbupdate`)·REMOUNT `:245–247`(교환 없음) / 고지는 파일 안, 물려받은 작성 줄(계획 216.1 의 `unused[64]` 포함)은 그대로, 새로 쓴 것은 표지 14 줄(m68k 계획 450 의 일곱 쌍과 같은 묶음, D024) / 편집 설명·근거·차이 파일·덮어쓰기 SHA / §864·§865 기록.
   - `MODIFICATIONS.md` 1 행(844 → 845), `v183.34/README.md`: 남은 의무 문장('계획 863 뒤로 `ufs_vfsops`…뿐')을 '계획 865 로 모두 풀림' 으로 고치고 `ufs_vfsops` 문장을 더합니다. HANDOFF(13 행 '마지막 D208', 25 행의 '반영 결정' 문구)·STATUS(32 행)를 고칩니다. '모두 풀림' 은 점검한 가장 새 객체 목록 범위로 적습니다.
2. **`stage_sparc.py --plan 865`**:
   - `SPARC_C` 에 `'src/bsd/ufs/ufs_vfsops.c': 865`, `STAGE_863`.
   - `ufsvfsops_build(main_text, n)`·`ufsvfsops_restore(overlay, main)`(build 전체 바이트 단정이면 main).
   - `precheck_865`: 비교 스테이지 `m3p863-stage`, 경로 같음, 다른 파일은 `ufs_vfsops.c` 하나. 덮어쓰기 = `ufsvfsops_build(07, 865)` 이고, 표지 자리 14 개를 단정합니다. `ufsvfsops_build(07, 864)` 가 아니라 덮어쓰기의 번호만 864 로 되돌린 글이 고정된 §864 스테이지 파일과 바이트째 같아야 합니다. 출처가 SPARC 덮어쓰기여야 합니다.
   - 관문: 863 관문 33 개 + `sparc863`, 모두 34 개(`((863, STAGE_863),)` 를 `PLAN >= 865` 로). 선택 두 곳, 허용 목록, 머리 설명. 스테이지 `m3p865-stage`.
3. **run** `m3p865-cc`: `m3p815-cc.cmd:391` 에서 `-o` 만 `stage/V865__L2_157__ufs_vfsops.o`. 지문 앞뒤(§864 지문과 같아야 함), LOCK, `collect`.
4. **판정**(미리 정함; `m5_sparc_ufsvfsops.py` 에 `adopt-cmd`·`adopt-compare`; 탐침 상수·동작은 그대로, 머리 설명의 '07 unchanged' 는 탐침 한정):
   - run 무결성(`output.manifest` 포함), 종료 0, stderr 0 B(§864 run 과 같음), `tools.actual` 이 §864 run·`m3p832-cc` 와 같음.
   - 새 객체가 §864 객체와 파일째 같음(실제 컴파일로 판정).
   - L1(`compare()` 직접): 사유 없는 OBJECT_MATCH, 배치 0xf00506e8·0xf010f090.
   - 매니페스트(계획 865, 사전 검사 3 개 참, 출처), 관문 34 개(이름 집합 = §863 이름 + `sparc863`), PROVENANCE·MODIFICATIONS.
   - **재집계**(python): `verdicts_now()` + 일곱 `changed`(이전 값 단정, `apply_changes`), CBI 는 `cbi_now`. 173/23/2/23 → 174/23/2/22.
   - 기록 `09_validation/reconstruction/m5-sparc-ufsvfsops-adopt-20261115.json`(소비한 기록·도구 해시와 한계). 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험: `ufsvfsops_restore` 의 누락·중복·표지 줄 변조·옮김·표지 없는 줄 변조·추가 표지·탐침 표지·07 변경 거부, `SPARC_C` 865 문턱, 감싸는 줄 글을 바꾸면 번호 되돌림이 고정 탐침과 달라짐. 재집계 시험: §863 변경을 빼면 다름, 두 번 적용은 거부. 매니페스트 읽기의 없는 경로 거부.
   - 회귀(출력은 `scratch/p865/` 에만): §837…§863 `adopt-compare` 열하나, §854…§864 `compare` 여섯(도구 SHA 칸 말고 같음).
   - 독립 검증 `scratch/p865/verify865.py`(재집계는 명시 기록 목록; 기록 검사는 백업 앞부분 + 그 뒤 첫 행): 덮어쓰기를 07 에서 직접 만들어 같음, 고정 §864 스테이지와 표지 14 줄만 다름, 차이 파일 재생성, 스테이지·명령 줄·stderr·지문·매니페스트, 객체 = §864 객체, 재배치 값을 풀어 원본과 같음, 자체 재집계, 관문 34. **링크 의무**: 가장 새 객체 목록(832 + 834…865 의 반영 run, 221)에서 `ufs_byte_order.c` 함수 15 개와 앞의 기호들을 정의·참조하는 객체가 없음(판정 범위는 이 목록). `verify864` 는 '덮어쓰기 없음' 전제가 없으므로 그대로 통과하는지 봅니다.

### 865.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, `unused` 크기 변경, 이전 검증 기록·run·스테이지 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 865.4 codex 검토와 재검증(작업 `kbga3h0p4`, 2026-11-15)
내 오류(먼저):
- ① 감싸는 줄의 주석에 `(plan 864)` 를 덧붙인다고 적었습니다. 그러면 '번호만 864 로 되돌린 글 = 고정된 §864 스테이지 파일' 이라는 사전 검사가 성립하지 않습니다(내 python: 덧붙이면 `False`, 빼면 `True`). 감싸는 줄의 글은 탐침과 같게 두고 번호만 865 로 합니다.
- ② PROVENANCE 참조 칸에 REMOUNT 자리만 적고, 바뀐 두 함수의 자리(`mountfs` `:202`, `sbupdate` `:661`)를 빠뜨렸습니다.
- ③ 사전 검사의 경계(출처·경로 집합·다른 파일·고정 탐침 불일치)와 반영 run 매니페스트 불일치에 대한 음성 시험을 적지 않았습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 감싸는 줄에 `(plan 864)` 를 넣으면 번호 되돌림 비교가 깨짐 | 내 python(`False` / `True`) | ✅ 내 오류 ① |
| 줄 수 805·표지 14 의 자리·복원·`SPARC_C` 12·관문 33 → 34·기록 줄 수 | 865.1 의 내 python 모의·`wc` 출력 | ✅ |
| 재집계 사슬(D208 기록 포함) 173/23/2/23 → 174/23/2/22; `apply_changes` 는 `basis` 를 보지 않음 | 865.1 의 내 python, `m5_sparc_nfsvn.py` 의 `apply_changes` | ✅(`basis` 는 기록 확인에서 따로 봄) |
| 링크 의무 run 목록 832 + 834…865; 반영 뒤 바이트 교환 기호 참조 없음 | §863 의 내 전수(`ufs_vfsops` 둘만 남음) | ✅(반영 뒤 검증기에서 판정) |
| `verify864` 에는 '덮어쓰기 없음' 전제가 없음 | `grep` 0 줄 | ✅ |
| NeXTMach `mountfs:202`·`sbupdate:661`·REMOUNT `:245–247` | 그 줄 열람 | ✅ 내 오류 ② |
| HANDOFF 13·25 행, STATUS 32 행, README 46 행 갱신; '모두 풀림' 은 점검한 목록 범위로 | `sed`·`grep` 출력 | ✅ |
| 사전 검사·매니페스트 음성 시험 | 설계 | ✅ 내 오류 ③ |

### 865.5 결과(2026-11-15; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-ufsvfsops-adopt-20261115.json`)
내 오류(먼저): 이번 절의 실행·판정에서 새로 찾은 내 오류는 없습니다. 계획 단계의 오류 ①–③ 은 865.4 에 적었습니다.
- **07 파일**:
  - `07_kernel/v183.34/sparc/src/bsd/ufs/ufs_vfsops.c`(805 줄, SHA `41bfed8c…`) = `ufsvfsops_build(07, 865)` 입니다. 표지 `plan 865 (SPARC)` 14 줄이며, 고정된 §864 스테이지 파일과는 표지 번호만 다릅니다. 차이는 `06_reconstruction/evidence/sparc-ufs_vfsops.diff`(73 줄)입니다.
  - `PROVENANCE.tsv` 1310 줄(`nextmach+derived`, 일곱 칸, NeXTMach `:202`·`:661`·`:245–247`), `MODIFICATIONS.md` 845 줄, `DECISIONS.md` D209 를 고쳤습니다.
  - `v183.34/README.md` 는 46 행의 의무 문장을 '계획 859–865 로 모두 풀림(가장 새 SPARC 객체 목록 기준)' 으로 고치고, `ufs_vfsops` 문장을 더했습니다.
  - 07 본 트리는 그대로이고(`git status` 0), 공통 덮어쓰기는 없으며, m68k 덮어쓰기도 그대로입니다.
- **도구**:
  - `stage_sparc.py --plan 865`: `SPARC_C` 등록, `STAGE_863`·`UF_*`, `ufsvfsops_build`·`ufsvfsops_restore`·`precheck_865`(표지 자리·고정 §864 스테이지 바이트 비교), 관문 `sparc863`, 선택·허용 목록, 머리 설명을 고쳤습니다.
  - `m5_sparc_ufsvfsops.py`: `adopt-cmd`·`adopt-compare`, `changes_865`, 머리 설명(탐침 한정 '07 unchanged')을 고쳤습니다.
  - 시험: `test_stage_sparc` 18/18(`ufsvfsops_restore` 의 누락·중복·표지 줄 14 개 각각 변조·옮김·표지 없는 줄 변조·추가 표지·탐침 꼴·감싸는 줄 글 변경·build 앵커 변조·07 변경 거부, 번호 되돌림 = 고정 탐침, 865 문턱), `test_m5_sparc_ufsvfsops` 5/5(§863 변경 빠짐·두 번, 매니페스트 읽기). 그 밖의 SPARC 시험도 모두 통과했습니다.
- **스테이지·관문**: `m3p865-stage`(파일 891, 사전 검사 3/3)를 만들었습니다. 관문 34 개가 모두 참이고, 이름 집합 = §863 이름 + `sparc863` 입니다.
- **run** `m3p865-cc`: 명령은 `m3p815-cc.cmd:391` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 0 B 이고 `output.manifest` 가 맞습니다. 지문은 앞뒤가 같고 §864 와도 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`): 새 객체 `V865__L2_157__ufs_vfsops.o` 가 §864 객체와 파일째 같습니다(`539e2e93…`). L1 은 사유 없는 OBJECT_MATCH, 배치는 0xf00506e8·0xf010f090 입니다. 매니페스트·출처·관문·PROVENANCE·MODIFICATIONS 가 맞습니다.
- **집계.** OBJECT_MATCH 173 → **174**(`ufs_vfsops`) + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2 입니다. 남은 것은 **22** 입니다.
- **링크 의무**: 가장 새 객체 목록(221 = `m3p832-cc` + 반영 run 14 개)에서 `ufs_byte_order.c` 함수 15 개와 도우미·직접 읽기 기호 넷을 정의·참조하는 객체가 하나도 없습니다(독립 검증). 바이트 교환·직접 읽기에서 생긴 링크 의무가 이 목록 범위에서 모두 풀렸습니다.
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 고친 도구로 §837…§863 `adopt-compare` 열하나와 §854…§864 `compare` 여섯을 다시 돌리면 도구 SHA 칸 말고 같습니다(출력은 `scratch/p865/re*.json`).
  - 독립 검증 `scratch/p865/verify865.py`(프로젝트 도구를 들이지 않음) 16 항목이 모두 통과했습니다. 재집계는 변경 기록 16 개의 명시 목록(D208 의 근거 포함)으로, 기록 검사는 백업 앞부분 + 그 뒤 첫 행으로 했습니다. `verify864` 도 그대로 통과합니다.
- **한계**: 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다. `unused[64]` 의 이름·자리는 추정(계획 216.1)입니다. m68k·x86 은 컴파일하지 않았고, 그 스테이지가 그대로임을 관문으로 보였습니다. 링크 의무 판정은 가장 새 객체 목록 범위이며, 링크 전체의 보증은 아닙니다.
