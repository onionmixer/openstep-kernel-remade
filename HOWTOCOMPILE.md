# HOWTOCOMPILE — OPENSTEP 4.2 실기에서 커널 빌드하기(x86, m68k, SPARC)

이 문서는 `07_kernel/` 의 복원 소스를 OPENSTEP 4.2 i386 실기에서 컴파일하고 링크해
`mach_kernel` 을 만드는 방법을 적습니다. 2026-10-08 에 이 절차로 만든 커널은 원본
`03_original/x86/binaries/mach_kernel` 과 바이트 단위로 같았고, 그 뒤의 전체 재빌드도 같았습니다(run `s6p404-ln1`, `s6p1081-ln1`, 마지막 `s6p1132-ln1`(2026-12-24, 1132 절),
SHA-256 `33469393c0843fc741942c3ae9d91d838467d72abd647dcf2e5bf499a3f14890`,
1,117,920 B). 근거와 경위는 `02_plan/plans/RECONSTRUCTION_PLAN-374-408.md` 393–405 절, `02_plan/plans/RECONSTRUCTION_PLAN-1077-1099.md` 1081 절에 있습니다(보관된 절은 `02_plan/plans/` 에 있고, 계획서의 "보관된 세부 계획 색인" 이 파일을 알려 줍니다). 1–9 절은 x86 입니다.
m68k 커널은 10 절, SPARC 커널은 11 절을 봅니다.

**저장소의 파일만으로, 실기 혼자서 빌드하려면 `BUILDING_ON_OPENSTEP.md`(영어) 를 보십시오**(계획 1130). `gcds`·NFS·Python·로컬 기록이 필요 없고, 세 커널이 원본과 같게 나옵니다. 이 문서는 소스를 고치며 작업할 때 쓰는, 호스트에서 실기를 부리고 입력과 출력을 모두 기록하는 방법입니다.

## 1. 준비물

| 항목 | 내용 |
|---|---|
| 빌드 호스트 | OPENSTEP 4.2 i386 실기. 컴파일러 `cc-744.13`(`NeXT Software, Inc. version cc-744.13, gcc version 2.7.2.1`) |
| 실기 도구 | `/bin/cc`, `/bin/as`, `/bin/ld`, `/bin/strip`, `/usr/bin/mig`, `/lib/cpp`, `/lib/i386/*`, 라이브러리 `/lib/libcc.a`. 도구 16 개의 해시(실기 = i386 VM)는 `08_build/toolchains/real-i386-20261001/sha256-vs-vm.json`, `/usr/lib/migcom3` 은 `real-only-20261002.json`(로컬 전용 디렉터리). 실행할 때 kr_run 이 해시를 검사하는 것은 `kr_run.py` 의 `ALLOWED_TOOLS` 9 개뿐입니다(`/lib/i386/cc1obj` 등 백엔드와 `/lib/libcc.a` 는 실행 시 검사하지 않음; `/lib/libcc.a` 는 2026-10-08 krsha256 으로 원본 보관본 `03_original/x86/userland/binaries/lib/libcc.a` 와 같음을 따로 확인) |
| 파일 공유 | 실기가 호스트의 `NeXT_DRIVER/` 디렉터리를 NFS 로 `/ndrv` 에 마운트합니다. 이 저장소는 실기에서 `/ndrv/openstep-kernel-remade` 입니다 |
| 원격 실행 | 호스트의 `NeXT_DRIVER/bin/gcds` 와 저장소 밖 설정 파일 `NeXT_DRIVER/etc/gcds.cnf` 로 실기에 명령을 보냅니다. 주소·계정은 이 설정 파일에만 있고 저장소에는 넣지 않습니다 |
| 호스트 | Python 3(도구 실행), 이 저장소, `01_resources/` 의 참조 원문(Darwin 0.1·NeXTMach·Mach4), 실기에서 읽어 온 SDK 머리 사본 `07_kernel/nextdev/` 와 그 위에 쓴 작성 머리 `07_kernel/nextdev_private/`(둘 다 D429 로 저장소에 있음), krsha256 도구 `08_build/runs/tools/target/krsha256-default`, 이전 기록(`06_reconstruction/l2_build_forms.tsv`, 그 행이 가리키는 `08_build/runs/<run>/` 의 실행 기록·스테이징 manifest, 기준선 `09_validation/reconstruction/s6-l2-baseline-20261008/`) |

연결 확인(호스트의 `NeXT_DRIVER/` 에서):

```sh
GCDS_CONF=etc/gcds.cnf ./bin/gcds next 'cc -v; ls -l /bin/ld /bin/strip /lib/libcc.a'
```

실기 재부팅, 커널 교체, 데몬 재시작은 사용자가 합니다. 빌드 출력은 모두 NFS 위 `08_build/runs/<RID>/` 에 씁니다.
예외: G3 묶음(원본 ObjC 모듈 이름이 절대 경로인 객체 19 개)은 실기의 심볼릭 링크
`/BinarySourceCache_Mario1A/mk/mk-183.34.4` → `/ndrv/openstep-kernel-remade/08_build/runs/ABSROOT` 가
있어야 합니다(사용자가 한 번 만들어 둠, 계획 304). kr_run 은 명령 파일에 `ABSROOT` 가 있으면 실행마다
`08_build/runs/ABSROOT` 를 그 실행의 `src/src` 로 다시 걸고 끝나면 지웁니다.

## 2. 소스와 컴파일 꼴

- 복원 소스: `07_kernel/src/`(Darwin `kernel/` 경로 꼴), 생성 머리 `07_kernel/generated/`
  (`10_tools/reconstruction/gen_config_headers.py` 가 `06_reconstruction/config_options.tsv` 로 만듦;
  `--check` 로 확인), SDK 머리 사본 `07_kernel/nextdev/`, 작성 머리 `07_kernel/nextdev_private/`.
- 객체마다 컴파일 명령은 `06_reconstruction/l2_build_forms-p1081.tsv` 의 `argv`·`runin_dir`·
  `stage_options` 열에 있습니다(403 행: 기록된 객체 385 + 데이터만 있는 객체 18). 이 표는
  `python3 10_tools/reconstruction/l2_forms_p1081.py OUT.tsv OUT_EXPECT.json`(앞 표 `l2_build_forms-s6p398.tsv` 에 행 하나를 더함) 으로 다시 만들 수 있습니다.
- 커널 C 파일의 기본 꼴(예):

  ```
  /bin/cc -arch i386 -static -fwritable-strings -traditional-cpp -nostdinc
    -imacros src/generated/meta_features.h -DARCH_PRIVATE -D_KERNEL -DKERNEL
    -DKERNEL_PRIVATE -DDRIVER_PRIVATE -DKERNEL_BUILD -DINET -DMACH -DMULTICAST
    -DPOSIX_KERN -D_POSIX_SOURCE -DNeXT -D_NEXT_SOURCE -Isrc/generated -Isrc/src
    -Isrc/src/bsd -Isrc/src/bsd/include -Isrc/src/machdep -Isrc/components
    -Isrc/components/architecture -Isrc/components/driverkit-1 -Isrc/nextdev
    -Isrc/nextdev/bsd -Isrc/nextdev/ansi -g -O3 -fno-omit-frame-pointer
    -c src/src/<경로>.c -o stage/<이름>.o
  ```

  libDriver(`-fwritable-strings` 없음, 일부 `-DMACH_USER_API`), ObjC 런타임(`-O`), libc(대부분 `-O4`,
  일부 `-funroll-all-loops`, `pagesize.c` 는 `-O3`) 등은 표의 꼴을 그대로 씁니다. `-fno-common` 은 쓰지 않습니다
  (`08_build/GCC27_COMPATIBILITY.md`).

## 3. 스테이징

먼저 생성 머리를 만들고 확인합니다.

```sh
python3 10_tools/reconstruction/gen_config_headers.py
python3 10_tools/reconstruction/gen_config_headers.py --check
```

컴파일은 실기에서 `08_build/runs/<RID>/src/` 아래의 스테이징 사본으로 합니다. 스테이징은
호스트에서 `stage_headers.py` 가 소스와 그 include 닫힘을 모읍니다.

```sh
python3 10_tools/reconstruction/stage_headers.py --prefer-07 --nextdev --bsd-set nextos \
    --mach-set sdk STAGE_DIR bsd/kern/tty.c [다른 소스 ...]
```

- 결과 `STAGE_DIR.manifest.json` 에 파일마다 출처와 SHA-256 이 적힙니다. 최종 빌드는
  07 밖에서 읽는 파일이 없어야 합니다(아래 5 절의 `cc -M` 검사).
- 첫 인자는 스테이징 디렉터리입니다. `--help` 같은 낱말을 첫 위치에 주면 그 이름의 디렉터리가
  만들어지니 주의하십시오.

## 4. 실행 규약: kr_run

모든 빌드는 `10_tools/reconstruction/kr_run.py` 로 합니다. 명령 파일(`RUN`·`RUNIN`·`EXPECT` 줄)을
받아 실기에서 실행하고, 입력·도구·출력을 SHA-256 으로 검증합니다.

```sh
python3 10_tools/reconstruction/kr_run.py prepare RID STAGE_DIR CMDFILE   # 08_build/runs/RID 생성(같은 RID 재사용 금지)
python3 10_tools/reconstruction/kr_run.py launch  RID                     # 실기에서 run.sh 시작(gcds)
python3 10_tools/reconstruction/kr_run.py wait    RID                     # DONE/FAILED 까지 기다림
python3 10_tools/reconstruction/kr_run.py collect RID                     # 검증 뒤 stage/ -> out/ 공개
```

- 허용 도구는 `kr_run.py` 의 `ALLOWED_TOOLS` 와 해시 기록에 있는 것뿐입니다. 실행 스크립트가 빌드 전에
  실기 도구 해시를 검사합니다.
- 실패하면 `08_build/runs/<RID>/stage/_log/NN.err` 를 먼저 보고, 새 RID 로 다시 실행합니다.
- RID 는 정규식 `^[a-z0-9][a-z0-9._-]{2,60}$`(3–61 자, 첫 글자는 소문자나 숫자)에 맞아야 하고, 한 번 쓴 RID 는
  다시 쓰지 않습니다(`08_build/runs/REGISTRY`).
- `wait` 는 실행이 끝나고 실기의 LOCK 이 풀릴 때까지 최대 1,800 초 기다립니다(명령행으로 바꾸는 옵션 없음).
  더 오래 걸리면 `wait` 를 다시 부릅니다.

## 5. 전체 커널 빌드(403 객체)

객체는 스테이징 방식이 같은 묶음 G1·G2a·G2b·G3·G4·G5·G6 으로 나눠 빌드합니다
(`l2_rebuild.py groups` 로 확인). 묶음마다:

```sh
export L2_FORMS=06_reconstruction/l2_build_forms-p1081.tsv
export L2_EXPECT=06_reconstruction/l2_expect-p1081.json
G=G1; RID=<새 RID, 예: s6l5-g1a>
python3 10_tools/reconstruction/l2_rebuild.py prepare $G $RID
python3 10_tools/reconstruction/kr_run.py prepare $RID 08_build/runs/tools/$RID-stage 08_build/runs/tools/$RID.cmd
python3 10_tools/reconstruction/kr_run.py launch $RID
python3 10_tools/reconstruction/kr_run.py wait $RID
python3 10_tools/reconstruction/kr_run.py collect $RID
python3 10_tools/reconstruction/l2_rebuild.py check $G $RID 09_validation/reconstruction/s6-l1-$G-$RID.json
```

- `prepare` 는 객체마다 `cc -M` 줄과 컴파일 줄을 씁니다. `check` 는 (a) 객체가 모두 나왔는지,
  (b) `cc -M` 의존이 모두 07 에서 왔는지, (c) 원본과의 L1 비교가 기준선(또는 `L2_EXPECT` 의 기대)과
  같은지 봅니다. 결과의 `deps_not_from_07` 이 비어 있어야 합니다.
- `check` 는 통과/실패로 끝나지 않습니다(문제가 있어도 정상 종료). 결과 json 에서 `problem`, `same_as_baseline`/
  `expected_ok`, `deps_group_vs_singleton_differ`, `deps_not_from_07` 를 모두 확인해야 합니다. `l2_link.py` 는
  `problem`·기준선/기대 불일치만 거부합니다.
- 실기 시간(2026-12-22, `s6lo`): G1(313 객체) 약 3 분, 일곱 묶음 모두 약 5 분이었습니다.
- 같은 접두어(예: `s6l5`)로 일곱 묶음을 모두 빌드하면 링크 입력이 갖춰집니다.

## 6. 링크와 strip

링크 순서와 명령은 `l2_link.py` 가 만듭니다. Darwin 0.1 의 커널 빌드 규칙
`LDOBJS=${LDOBJS_PREFIX} ${OBJS} subr_prof.o ioconf.o ${LDOBJS_SUFFIX}`(`conf/Makefile.template:232`; PREFIX = libc 객체,
SUFFIX = libDriver·libobjc 묶음, `conf/Makefile.i386:68–69`)와 `${LDOBJS} $(MACH_OFILES) vers.o … ${LIBS}`(`:386–387`)
를 따릅니다. 재구성 링크 목록에는 `subr_prof.o` 가 없습니다(Darwin `conf/files:391` 에서 `subr_prof.c` 는 주석 처리됨; 이 목록으로 링크한 결과가 원본과 같음).

```sh
RID=<새 RID, 예: s6p406-ln1>
python3 10_tools/reconstruction/l2_link.py prepare $RID s6l5      # 5 절 빌드의 RID 접두어
python3 10_tools/reconstruction/kr_run.py prepare $RID 08_build/runs/tools/$RID-src 08_build/runs/tools/$RID.cmd
python3 10_tools/reconstruction/kr_run.py launch $RID
python3 10_tools/reconstruction/kr_run.py wait $RID
python3 10_tools/reconstruction/kr_run.py collect $RID
```

실기에서 실행되는 명령은 넷입니다.

```
/bin/ld -r -o stage/libDriver_kern.o <libDriver 객체 67 개, 마지막 vers.o>     # driverkit-1/libDriver/Makefile:631
/bin/ld -r -o stage/libkobjc.o <ObjC 런타임 객체 17 개, 마지막 objc_vers.o>    # objc/Makefile.postamble:155
/bin/ld -static -e _start -segaddr __TEXT 0x100000 -segaddr __LINKEDIT 0x780000 \
    -segalign 0x1000 -force_cpusubtype_ALL -u __muldi3 -o stage/mach_kernel.sys \
    <libc·OBJS·ioconf 304 개> stage/libDriver_kern.o stage/libkobjc.o <mach 스텁 14 개> <vers.o> -lcc
/bin/strip -x -o stage/mach_kernel stage/mach_kernel.sys                    # conf/Makefile.template:272
```

링크 목록과 근거(데이터만 있는 객체의 자리 등)는 `08_build/runs/tools/$RID.link.json` 에 남습니다.

## 7. 원본과 비교

```sh
python3 10_tools/reconstruction/l2_compare.py 08_build/runs/$RID/out/mach_kernel \
    03_original/x86/binaries/mach_kernel 09_validation/reconstruction/s6-l2-link-$RID.json
cmp 08_build/runs/$RID/out/mach_kernel 03_original/x86/binaries/mach_kernel && echo identical
```

`l2_compare.py` 는 Mach-O 머리·로드 명령·절 바이트(다른 구간)·기호·공통 기호 주소를 비교합니다.

## 8. QEMU 부팅용 판

원본(= 이 빌드 결과) 커널은 이 저장소의 QEMU 에서 IDE 인터럽트가 잠겨 부팅되지 않습니다.
QEMU 에서는 `_intr_handler` 12 B 를 고친 판을 씁니다.

```sh
python3 10_tools/runtime/make_i386_pic_kernel.py --in 08_build/runs/$RID/out/mach_kernel OUT
```

출력 SHA-256 은 `304cb696924f4e389c8365371d386bfa8ea0fa56ea8aac4bb4fc546dc735250f` 이어야 합니다.
시험 디스크와 부팅 방법은 `11_emulation/README.md`, `11_emulation/QEMU_VM_CONFIGURATIONS.md` 에 있습니다.

## 9. 주의

- `01_resources/`·`03_original/` 은 읽기만 합니다. 소스 편집은 `07_kernel/` 에서만 합니다.
- NFS 위로 읽기 전용 파일을 `cp -p` 하면 빈 파일이 될 수 있습니다. `cat src > dst` 로 복사하고
  호스트에서 SHA-256 을 확인하십시오.
- gcds 로 `ps` 를 실행하면 멈출 수 있습니다. 실기 `sort` 는 `-k` 대신 `+N` 을 씁니다.
- 07 을 고친 뒤에는 5–7 절을 다시 돌려, 결과가 원본과 같은지 확인합니다.

## 10. m68k 커널 빌드(296 객체)

2026-11-09 에 이 절차로 만든 커널은 원본 `03_original/m68k/binaries/mach_kernel` 과 바이트 단위로 같았습니다(run `m7p787-cc1`·`m7p787-ln1`, SHA-256 `dff6c51c952add68ce326d861150df799737b9476bad95e51976b36683ba5d75`, 832,196 B). 2026-12-24 에 그 뒤 바뀐 07 로 다시 만들어 같은 결과를 얻었습니다(run `m7p1132-m68k-cc`·`m7p1132-m68k-ln`). 근거는 787 절(`02_plan/plans/RECONSTRUCTION_PLAN-778-789.md`), 1101·1106·1109·1111·1113·1118 절(`02_plan/plans/RECONSTRUCTION_PLAN-1100-1118.md`), 1120 절(`02_plan/plans/RECONSTRUCTION_PLAN-1119-1121.md`), 1123·1126·1127·1128·1131·1132 절(`02_plan/RECONSTRUCTION_PLAN.md`)입니다.

- 입력(저장소에 없는 로컬 전용 포함): `08_build/runs/tools/s6ln-g1a-stage` 와 그 `.manifest.json`(x86 G1 스테이지), `08_build/artifacts/m0p413/sdk-m68k` 와 `sdk-m68k.target-sha.txt`, 저장소에 있는 `07_kernel/nextdev/`·`07_kernel/nextdev_private/`.
- 컴파일러: 같은 i386 실기의 `/bin/cc -arch m68k`(`/lib/m68k/*`). `kr_run` 은 `/lib/m68k/*` 를 해시하지 않으므로, 기준 지문(`08_build/artifacts/m0p413/tools-post.txt`)과 같은지 실기의 `krsha256-default` 로 따로 확인합니다.
- 소스: `07_kernel/src/`, 1997 판 공통 오버레이 `07_kernel/v183.34/common/`, m68k 오버레이 `07_kernel/v183.34/m68k/`, NeXTMach 유래 머리 `07_kernel/nextmach/`, FPSP 는 아래.
- FPSP(계획 1128, D427): `07_kernel/motorola/fpsp/` 의 Motorola `.sa` 를 `python3 10_tools/reconstruction/gen_fpsp.py` 로 변환한 `07_kernel/v183.34/m68k/generated/fpsp/` 를 FPSP Makefile 대로 파일마다 `cc -c -g` 하고 `ld -r` 로 묶어 `M4_fpsp.o` 를 만듭니다. 스테이지 전에 `gen_fpsp.py --check` 가 통과해야 합니다(호스트의 C 컴파일러가 필요합니다).
- 명령 파일: `06_reconstruction/m68k-l2-compile.cmd`(`RUN` 295 줄과 FPSP 의 `RUNIN stage/fpsp` 42 줄)와 `m68k-l2-link.cmd`(`ld`·`strip`)입니다. 컴파일 줄은 객체를 받아들일 때 쓴 줄에서 `-o` 출력 경로만 정리한 것이며 옵션 묶음이 18 가지입니다. 커널 Makefile 을 재현한 것은 아닙니다.

스테이징과 빌드(호스트에서; `RID` 는 소문자, 재사용 금지):

```sh
# 두 디렉터리 모두 새 이름이어야 합니다
python3 10_tools/reconstruction/stage_m68k.py --plan 1132 stage 08_build/runs/tools/m68k-base
python3 10_tools/reconstruction/stage_current.py refresh m68k 08_build/runs/tools/m68k-base 08_build/runs/tools/m68k-stage

A=<컴파일 RID>
python3 10_tools/reconstruction/kr_run.py prepare $A 08_build/runs/tools/m68k-stage 06_reconstruction/m68k-l2-compile.cmd
python3 10_tools/reconstruction/kr_run.py launch $A
python3 10_tools/reconstruction/kr_run.py wait $A
python3 10_tools/reconstruction/kr_run.py collect $A

B=<링크 RID>; SRC=08_build/runs/tools/$B-src
[ ! -e "$SRC" ] && mkdir -p "$SRC/o" && cp 08_build/runs/$A/out/*.o "$SRC/o/"   # SRC 는 새 디렉터리여야 합니다
python3 10_tools/reconstruction/kr_run.py prepare $B $SRC 06_reconstruction/m68k-l2-link.cmd
python3 10_tools/reconstruction/kr_run.py launch $B
python3 10_tools/reconstruction/kr_run.py wait $B
python3 10_tools/reconstruction/kr_run.py collect $B

cmp 08_build/runs/$B/out/mach_kernel 03_original/m68k/binaries/mach_kernel
```

- `stage_m68k.py` 는 고정된 바탕 스테이지에서 시작하므로 그 뒤 고친 07 파일이 옛 글로 남을 수 있습니다. `stage_current.py refresh` 가 지금의 07 로 바꾼 사본을 만들고, `stage_current.py check m68k STAGE` 가 같은지 확인합니다(다르면 상태 1). 07 에 새로 생긴 파일은 알려 주지 않습니다.
- 링크 꼴: `/bin/ld -arch m68k -static -seg1addr 0x4000000 -e _start -segalign 4 -noseglinkedit -force_cpusubtype_ALL`, 그 뒤 `/bin/strip -x`. 입력 순서는 명령 파일에 있습니다. 바이트와 맞는 후보이며 원래 빌드 명령의 증거가 아닙니다.
- 모든 명령의 종료 상태와 `collect` 결과를 확인합니다. strip 하지 않은 `mach_kernel.sys` 는 원본과 같지 않습니다(기호표·STABS 가 남음).

## 11. SPARC 커널 빌드(408 객체)

2026-12-23 에 이 절차로 만든 커널은 원본 `03_original/sparc/binaries/mach_kernel` 과 바이트 단위로 같았습니다(run `m3p1097-cc`, 고지를 넣은 뒤 `m3p1106-cc`·`m3p1109-cc`·`m3p1111-cc`·`m3p1113-cc`·`m3p1118-cc`·`m3p1120-cc`·`m3p1123-cc`·`m3p1126-cc`·`m3p1127-cc`·`m3p1131-cc`·`m3p1132-cc`; SHA-256 `287ababa091f5f64b42cad2d289f0e828d88127cba858ba8fe440f88ae65b8e1`, 1,441,656 B). 근거는 1097·1099 절(`02_plan/plans/RECONSTRUCTION_PLAN-1077-1099.md`), 1106·1109·1111·1113·1118 절(`02_plan/plans/RECONSTRUCTION_PLAN-1100-1118.md`), 1120 절(`02_plan/plans/RECONSTRUCTION_PLAN-1119-1121.md`), 1123·1126·1127·1128·1131·1132 절(`02_plan/RECONSTRUCTION_PLAN.md`)입니다.

- 입력(저장소에 없는 로컬 전용): 바탕 스테이지 `08_build/runs/tools/m3p809-stage` 와 그 `.manifest.json`, 비교용 스테이지 `08_build/runs/tools/m3p1131-base-stage` 와 그 `.manifest.json`. `07_kernel/nextdev/`·`07_kernel/nextdev_private/` 는 저장소에 있습니다. 바탕 스테이지에는 실기 `/NextDeveloper/Headers` 의 SPARC 머리가 들어 있습니다(사본 `08_build/artifacts/m0p792/sdk-sparc`). 컴파일에 필요한 07 밖의 파일은 이 가운데 32 개뿐입니다(1099 절).
- 컴파일러: 같은 i386 실기의 `/bin/cc -arch sparc`(`/lib/sparc/*`). `kr_run` 은 `/lib/sparc/*` 를 해시하지 않으므로, 기준 지문(`08_build/artifacts/m6p1093/full-tools-pre.txt`)과 같은지 실기의 `krsha256-default` 로 따로 확인합니다.
- 소스: `07_kernel/src/`, 덮어쓰기 `07_kernel/v183.34/common/` 과 `07_kernel/v183.34/sparc/`.
- 명령 파일: `06_reconstruction/sparc-l2.cmd`(명령 818: `cc -M` 406, 컴파일 408, 링크와 `strip` 4). 컴파일과 링크를 한 실행에서 합니다. 객체 이름의 앞붙이 `V1097__` 은 이 저장소의 관리용 이름입니다.
- `ABSROOT` 줄이 있으므로 실기의 심볼릭 링크 `/private/Net/seaport/release/.sources/Sources6/mk_proj/mk-183.34` 가 `08_build/runs/ABSROOT` 를 가리켜야 합니다(1 절의 x86 링크와 같은 방식).

```sh
# 두 디렉터리 모두 새 이름이어야 합니다
python3 10_tools/reconstruction/stage_sparc.py --plan 1132 stage 08_build/runs/tools/sparc-base
python3 10_tools/reconstruction/stage_current.py refresh sparc 08_build/runs/tools/sparc-base 08_build/runs/tools/sparc-stage

A=<RID>
python3 10_tools/reconstruction/kr_run.py prepare $A 08_build/runs/tools/sparc-stage 06_reconstruction/sparc-l2.cmd
python3 10_tools/reconstruction/kr_run.py launch $A
python3 10_tools/reconstruction/kr_run.py wait $A
python3 10_tools/reconstruction/kr_run.py collect $A

cmp 08_build/runs/$A/out/k.kernel 03_original/sparc/binaries/mach_kernel
```

- 링크 꼴: `ld -r` 로 `libDriver_kern.o`(59 객체)와 `libkobjc.o`(16 객체)를 묶고, `/bin/ld -arch sparc -static -e _start -segaddr __TEXT 0xf0000000 -sectalign __TEXT __text 1000 -sectalign __DATA __data 10`, 그 뒤 `/bin/strip -x`. 바이트와 맞는 후보이며 원래 빌드 명령의 증거가 아닙니다.
- 입력 파일을 한꺼번에 해시하므로 스테이지가 너무 크면 실기에서 `arg list too long` 으로 시작하지 못합니다(1570 파일은 실패, 1175 파일은 됨).
- strip 하지 않은 결과는 `k.sys` 입니다.
