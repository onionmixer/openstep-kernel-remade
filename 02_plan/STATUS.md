# 현재 상태 — 2026-12-23

`§N` 은 계획서 `RECONSTRUCTION_PLAN.md` 의 절입니다. 끝난 절(§11–§1121)은 `02_plan/plans/` 의 보관본으로 옮겼고, 계획서의 "보관된 세부 계획 색인" 이 보관된 절의 파일을 알려 줍니다.

**저장소만으로 빌드(§1130, D429)**: SDK 머리까지 저장소에 있고, 실기 한 대에서 `gcds`·NFS·Python 없이 세 커널을 원본과 같게 만들 수 있습니다(`BUILDING_ON_OPENSTEP.md`). 라이선스는 정해지지 않았습니다(D017).

## x86(Intel) — 재구성 완료(L2 바이트 동일, QEMU L3)

- **07 로 다시 만든 커널이 원본과 바이트 단위로 같습니다.** 403 객체를 OPENSTEP 4.2 실기의 `cc-744.13`(GCC 2.7.2.1)로 컴파일하고 링크한 뒤
  `strip -x` 한 결과가 원본 `03_original/x86/binaries/mach_kernel`(SHA-256 `33469393…`, 1,117,920 B)과 같습니다
  (링크 run `s6p402-ln1`, 고지 주석 뒤 `s6p404-ln1`, 지금 07 전체 재빌드 `s6p1132-ln1`(2026-12-24); §402·404·1081·1118·1120·1123·1126·1127·1131·1132). 실기 디스크의 `/mach_kernel` 도 같은 SHA 입니다(§403).
- **QEMU i386 부팅(L3)**: 위 커널에 이 QEMU 의 PIC 결함 대응 12 B 수정을 더한 판이 Workspace 까지 부팅했고, `hostinfo` 가 원본 판 문자열을 보였습니다(§406).
  부팅한 것은 PIC 수정판이며, 수정 없는 판의 대조 부팅과 다시 만든 파일로의 실기 부팅은 하지 않았습니다(실기 부팅은 남은 일이 아님, D428).
- **L4 회귀 시험(QEMU, §1129)**: 31 항목 가운데 30 통과. 통과하지 못한 `N.host`(바깥 네트워크)는 QEMU 82557 의 수신 한계입니다(`09_validation/regression/L4_QEMU_TESTS.md`).
- 객체 표(python 집계): `objects_confirmed.tsv` 315(A 314, A\* 1), `objects_partial.tsv` 70(P), `objects_data.tsv` 18(A), `objects_toolchain.tsv` 2(L) — 합 405.
  `__text` 851,436 B 중 A 622,696 B(73.13 %), P 227,802 B(26.76 %), L 340 B(0.04 %), 남은 598 B 는 정렬 채움(§398 기록 값, 이번에 python 으로 합·비율 재확인).
- **등급 P 70 객체의 링크 배치 증명(§408, D063)**: 객체 단독 L1 로 위치를 정하지 못한 절(`__bss`·`__const`)을 strip 전 링크 결과의 절 끝·기호·STAB 으로 확인했고,
  70 개 모두 통과했습니다(`09_validation/reconstruction/s6-l2-place-20261008.json`, 표의 `l2_placement` 열). 등급은 P 로 둡니다. 증명은 저장된 재빌드 링크에서의 배치이며,
  구별할 수 없는 0 저장소·반복 상수의 역사적 귀속은 증명하지 않습니다.
- 출처 기록: `07_kernel/PROVENANCE.tsv`(레코드 1,480, 2026-12-23; 세 아키텍처 합), `07_kernel/MODIFICATIONS.md`, 라이선스 `LICENSE`(BSD-2-Clause + 제3자 코드는 원 라이선스, D062).
- 이 결과는 원본 바이트를 재현한다는 뜻이며, 역사적 원 소스 텍스트와 같다는 주장이나 실행 동작 전체의 증명이 아닙니다.

- 키맵 둘째 사본(`__const` 0x1d58e4, 882 B)은 따로 컴파일한 `PCKeymap.c` 의 것으로 바꿨습니다(§1081, D411; D058 의 그 부분을 바꿈). `PCinit.c` 는 다시 Darwin 원문입니다. 임자는 SPARC 근거와 `files.i386:67` 에 따른 추론입니다(두 배치 모두 원본과 바이트째 같음; §1080).

남은 x86 항목: PIC 없는 대조 부팅, PROVENANCE 의 "license TBD"(D017) 판단.

## m68k — 재구성 완료(L2 바이트 동일, QEMU L3)

- **07 로 한 번에 다시 만든 커널이 원본과 바이트 단위로 같습니다.** 링크 입력 296 객체(M4 76·M5 204·R 3·D 13)를 OPENSTEP 4.2 실기의 `cc-744.13 -arch m68k` 로 한 run 에서 컴파일하고(`m7p787-cc1`), `ld -arch m68k` 와 `strip -x` 로 만든 결과(`m7p787-ln1`)가 `03_original/m68k/binaries/mach_kernel`(SHA-256 `dff6c51c…`, 832,196 B)과 같습니다(§787).
- 2026-12-23 에 그 뒤 바뀐 07(24 파일)로 다시 컴파일·링크해 같은 결과를 확인했습니다(`m7p1101-m68k-cc`·`m7p1101-m68k-ln`, §1101). 고지를 넣은 뒤의 마지막 확인은 `m7p1132-m68k-ln`(§1132)입니다(PR #2 의 FPSP 는 §1128 에서 합침).
- **QEMU m68k 부팅(L3)**: 시험 디스크 사본에 `/sdmachl2` 로 넣고 `--snapshot` 으로 단일 사용자 `hostinfo`, 다중 사용자 로그인 창, 로그인 뒤 Workspace 와 Terminal `hostinfo` 까지 확인했습니다(§788). 이 커널은 디스크에 설치된 `/sdmach` 와 같은 바이트이므로, 부팅은 절차 확인이고 소스에 대한 증거는 재빌드입니다. 실기 부팅은 없습니다(D067).
- 받아들인 M4 76 객체: `OBJECT_MATCH` 54, `CODE+BSS_INFERRED` 22(`06_reconstruction/m68k-m4-status.tsv`). M5 코드 검증 208/208. `__data` 22,552 B 가운데 22,547 B 를 객체로 검증했고 나머지 5 B 는 1 B 정렬 채움입니다. 전체 파일이 원본과 같으므로 링크 수준에서는 모두 일치합니다.
- 재현: `HOWTOCOMPILE.md` 10 절, 명령 파일 `06_reconstruction/m68k-l2-compile.cmd`·`m68k-l2-link.cmd`.
- 한계: 링크 옵션과 객체별 컴파일 줄은 바이트와 맞는 후보이며 원래 빌드 명령의 증거가 아닙니다. 일부 이름(`fpsp_cnt0`–`8` 등)은 가칭입니다. 바이트 일치는 원본 소스의 증명이 아닙니다.

- **L4 회귀 시험(M9; QEMU, §1129)**: 31 항목 가운데 30 통과. 통과하지 못한 `V.protect`(쓰기 금지 메모리에 쓰기)는 QEMU 68040 의 예외 프레임 한계입니다(`09_validation/regression/L4_QEMU_TESTS.md`).

남은 m68k 항목: 없습니다(실기 부팅은 하지 않음, D428).

## SPARC — 재구성 완료(L2 바이트 동일, QEMU L3)와 세 아키텍처 공통 출처 고침

- 출처 재기(§1100, 읽기만): SPARC 밖 `authored` 288 파일 가운데 15 는 참조 글의 지역 이름과 차례까지 따르고(Darwin 12, GCC `libgcc2.c` 3), 4 는 일부 따름. 사용자 결정(D419)에 따라 §1106 에서 20 파일(사본 포함)에 고지를 넣고 m68k 시프트 셋을 바이트에서 만든 `.s` 로 바꿈. 그 07 로 다시 만든 x86·m68k·SPARC 커널이 모두 원본과 같음(`s6p1106-ln1`·`m7p1106-m68k-ln`·`m3p1106-cc`). 출처가 섞인 130 파일도 재어(§1108) 빠진 고지와 틀린 출처 문장을 36 파일에서 고쳤고(§1109), 그 07 로 다시 만든 세 커널도 원본과 같음(`s6p1109-ln1`·`m7p1109-m68k-ln`·`m3p1109-cc`). 출처가 하나로 적힌 555 파일도 재어(§1110) 고지가 빠진 40 파일을 찾았고, 사본 셋을 더한 43 파일을 고친 뒤(§1111) 다시 만든 세 커널도 원본과 같음(`s6p1111-ln1`·`m7p1111-m68k-ln`·`m3p1111-cc`). 함수가 없는 소스 347 파일과 남은 33 파일도 줄 단위로 재어(§1112) 고지가 빠진 4 파일, 문장이 모자란 4 파일, 출처 행이 없는 생성 헤더 22 를 찾았고, 반영한 뒤(§1113) 다시 만든 세 커널도 원본과 같음(`s6p1113-ln1`·`m7p1113-m68k-ln`·`m3p1113-cc`). m68k 의 함수 3,556 행을 07 의 소스 줄·출처·가장 가까운 참조와 잇는 표를 만듦(§1114, `06_reconstruction/m68k-function-sources.tsv`). SPARC 의 함수 5,097 행도 같은 표로 만듦(§1115, `06_reconstruction/sparc-function-sources.tsv`). 그 가운데 NeXTMach 저작권 줄이 빠진 4 파일(`vm_object.c`·`thread.c`·`task.c`·`thread.h`)을 새로 찾았고, §1118 에서 고침. x86 함수 표의 출처 27 행을 고치면서(§1116) 같은 파일을 둘 더 찾음(`in_pcb.c`, i386 `trap.c`). `ipc_marequest.c` 까지 일곱 파일의 고지를 초안으로 만들고(§1117) 07 에 넣었으며, 세 커널은 그대로 원본과 같음(§1118). m68k `snd_server.c` 의 출처 문장을 "Darwin 0.1 `snd_server.m` 과 거의 같음"(D030 꼴)으로 고쳤고(§1120, D421), 세 커널은 그대로 원본과 같음(`s6p1120-ln1`·`m7p1120-m68k-ln`·`m3p1120-cc`). SPARC `BasicConsole.c` 에 Mach4 `kd.c` 의 고지를 넣고 `ip_output.c` 를 세 아키텍처가 함께 쓰는 한 글로 합친 뒤(§1123)의 세 커널도 원본과 같음. 주석이 참조와 절반 넘게 같은 D030·D032 파일 131 에 Darwin 고지를 넣은 뒤(§1126·§1127·§1131·§1132, D425·D426·D430·D431)의 세 커널도 원본과 같음.
- SPARC 의 지금 상태는 아래 "SPARC 의 지금 빌드" 줄입니다(M7·M8 L3 끝). 이 줄은 그 전까지의 경과입니다. SPARC 는 M0(도구·ABI·옵션; C 옵션 D183)과 M2 목록화(객체 후보 행 492, 함수 후보 5,103 가운데 규칙상 범위 확인 4,920; 객체 분할·소유는 열린 항목)까지 했고, M3 를 범위 한정으로 닫았습니다(§817; 07 덮어쓰기 `v183.34/sparc/` 에 `machdep` 머리 16·생성 `simple_clock.h`·`thread_call_private.h`, §811·§815; 이름 대응 공통부 C 227 가운데 221 컴파일·155 OBJECT_MATCH). M5(공통부 소스)는 진행 중입니다: 해독기·명령 수준 분류(§819–§820), 소스 변형 탐침(§821), 183.34 공통 덮어쓰기 `v183.34/common/` 8 파일(§822 D186 의 7, §824 D187 의 `tty.c`)로 OBJECT_MATCH 159; 함수 단위 판정의 부분 보정(§823); bss 만 미검증인 21 객체는 CODE+BSS_INFERRED(§825, D188; OBJECT_MATCH 아님). L1 미검증을 증거로 푼 2 객체는 L1_RESOLVED_MATCH(§826; D189 로 OBJECT_MATCH 와 따로 셈). `netbuf` `nb_free_wrapper` 의 `m_freem` 은 m68k·x86 183.34 원본과 충돌하는 SPARC 만의 차이라(§827) SPARC 덮어쓰기 `v183.34/sparc/src/bsd/net/netbuf.c` 로 넣었습니다(§828, D190). SPARC 집계는 OBJECT_MATCH 160 + CODE+BSS_INFERRED 21 + L1_RESOLVED_MATCH 2, 남은 38 입니다. 세 아키텍처 탐침으로 `vm_pager`(NeXTMach `vm_pager_deallocate` 본문)와 `if_venip`(183 행 `u_short` 읽기)의 공유 후보를 찾았습니다(§829). `if_venip` 은 183.34 공통·m68k 덮어쓰기에 넣어(§830, D191) OBJECT_MATCH 161, 남은 37 이고, `vm_pager` 는 머리 영향을 SPARC·m68k 전체 재컴파일로 재어 의도한 SPARC 변경 말고는 영향이 없음을 확인했고(§831, D192), 183.34 공통 덮어쓰기 네 파일과 m68k 덮어쓰기에 넣었습니다(§832, D193). SPARC 집계는 OBJECT_MATCH 162 + CODE+BSS_INFERRED 21 + L1_RESOLVED_MATCH 2, 남은 36 입니다. `vm_mem_region` 의 SPARC 만의 `vm_alloc_from_regions` 꼴을 원본 바이트로 써서(§833) SPARC 덮어쓰기에 넣었습니다(§834, D194). SPARC 집계는 OBJECT_MATCH 163 + CODE+BSS_INFERRED 21 + L1_RESOLVED_MATCH 2, 남은 35 입니다. `tcp_output` 은 Net/2 `opt` 포인터 꼴이 세 아키텍처와 맞아(§836) Net/2 고지와 함께 183.34 공통 덮어쓰기에 넣었습니다(§837, D195·D196). SPARC 집계는 OBJECT_MATCH 164 + CODE+BSS_INFERRED 21 + L1_RESOLVED_MATCH 2, 남은 34 입니다. `kern_uname` 의 SPARC machine 칸(`"Unknown"`)을 탐침으로 확인하고(§838) SPARC 덮어쓰기에 넣었습니다(§839, D197). SPARC 집계는 OBJECT_MATCH 165 + CODE+BSS_INFERRED 21 + L1_RESOLVED_MATCH 2, 남은 33 입니다. `ufs_dsort` 는 고전 `disksort` 를 `#ifndef sparc` 로 뺀 탐침이 OBJECT_MATCH 이고(§840; m68k 계획 457 과 같은 꼴), SPARC 덮어쓰기에 넣었습니다(§841, D198). SPARC 집계는 OBJECT_MATCH 166 + CODE+BSS_INFERRED 21 + L1_RESOLVED_MATCH 2, 남은 32 입니다. `kern_exit` `_waitpgrp` 의 레지스터 차이는 선언·증가 꼴 여섯 변형으로 바뀌지 않았고(§842), `ipc_kmsg` `_ipc_kmsg_copyin` 의 명령 차례 차이도 선언·문장 차례 일곱 변형으로 설명되지 않았습니다(§843; x86 은 07 차례를 지지). 둘 다 미해결이며, 옵션 진단(§844, D199)에서도 스케줄·caller-saves·`-g`·CSE 옵션을 켜고 끄는 것으로 원본과 같아지지 않았습니다. `miniMon` 은 `safe_prf` `*p++` 와 빈 루프 제거로 `__text`·`__data` 가 원본과 같아지고(§845), SPARC 덮어쓰기에 넣어 `__bss` 를 참조로 추론해 CODE+BSS_INFERRED 가 되었습니다(§846, D200). SPARC 집계는 OBJECT_MATCH 166 + CODE+BSS_INFERRED 22 + L1_RESOLVED_MATCH 2, 남은 31 입니다. `spec_vnodeops` 는 `spec_open` VBLK 갈래의 `set_blocksize` 를 `if/else` 밖으로 둔 꼴이 세 아키텍처 공유 후보이고(§847), 183.34 공통 덮어쓰기에 넣었습니다(§848, D201). SPARC 집계는 OBJECT_MATCH 167 + CODE+BSS_INFERRED 22 + L1_RESOLVED_MATCH 2, 남은 30 입니다. `xdr_mem` 은 SPARC 정렬 검사를 원본 바이트로 쓴 탐침 `t01` 이 OBJECT_MATCH 이고(§849), SPARC 덮어쓰기에 넣었습니다(§850, D202). `nfs_vnodeops` 는 `nfs_pagein` 의 직접 읽기 갈래가 없는 꼴과 `_rwvp` 비교 차례로 bss 만 미검증이 됩니다(§851). `_rwvp` 비교 차례는 세 아키텍처 공유 후보입니다(§852). 두 곳을 SPARC 덮어쓰기에 넣고 bss 자리를 §825 방법으로 판정해 CODE+BSS_INFERRED 가 되었습니다(§853, D203). `vfs_bio` 는 직접 읽기 함수 넷이 없는 꼴로 OBJECT_MATCH 이고(§854), SPARC 덮어쓰기에 넣었습니다(§855, D204). SPARC 집계는 OBJECT_MATCH 169 + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2, 남은 27 입니다. `ufs_vnodeops` 는 `rwip` 의 i386 바이트 교환과 `ufs_pagein` 의 `breadDirect` 갈래가 없는 꼴로 OBJECT_MATCH 이고(§856), SPARC 덮어쓰기에 넣었습니다(§857, D205; `breadDirect` 의무 풀림). `ufs_dir` 은 i386 디렉터리 바이트 교환이 없는 꼴(m68k 계획 451 과 같음)로 OBJECT_MATCH 이고(§858), SPARC 덮어쓰기에 넣었습니다(§859, D206). 교환·직접 읽기 기호의 링크 의무가 풀렸습니다. `ufs_inode` 는 i386 아이노드 바이트 교환이 없고 uid/gid 가 NeXTMach 직접 대입인 꼴로 OBJECT_MATCH 이고(§860), SPARC 덮어쓰기에 넣었습니다(§861, D207). SPARC 집계는 OBJECT_MATCH 172 + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2, 남은 24 입니다. `ufs_alloc` 은 m68k 계획 452 꼴로 텍스트·데이터가 맞고 참조 없는 상수만 추정 자리 명시 배치로 맞아(§862), SPARC 덮어쓰기에 넣고 OBJECT_MATCH 로 셉니다(§863, D208). `ufs_vfsops` 는 교환 일곱 묶음을 뺀 꼴로 OBJECT_MATCH 이고(§864), SPARC 덮어쓰기에 넣었습니다(§865, D209). SPARC 집계는 OBJECT_MATCH 174 + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2, 남은 22 입니다. 가장 새 SPARC 객체 목록에서 `ufs_byte_order.c` 함수 참조는 없습니다. `tcp_input` 은 TCP 머리 필드 넷을 NeXTMach 자기 대입 꼴로 둔 탐침이 OBJECT_MATCH 이고(§866), SPARC 덮어쓰기에 넣었습니다(§867, D210; 고지는 07 꼴 그대로, D211). SPARC 집계는 OBJECT_MATCH 175 + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2, 남은 21 입니다. `init_main` 은 `classHandler` 자리와 `kmDisableAnimation()` 호출로 함수 차례·크기가 맞았고, 해시 지우기 루프는 연쇄 대입 꼴로 맞아 탐침이 OBJECT_MATCH 이고(§868–§869), SPARC 덮어쓰기에 넣었습니다(§870, D212; 새 미정의 `_kmDisableAnimation` 은 링크 의무). SPARC 집계는 OBJECT_MATCH 176 + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2, 남은 20 입니다. `kern_clock` 은 m68k 계획 455 의 `SIMPLE_CLOCK` 꼴에 C 의 64 비트 나눗셈을 쓴 탐침이 OBJECT_MATCH 이고(§871), 공통 덮어쓰기를 가리는 SPARC 덮어쓰기에 넣었습니다(§872, D213; 새 미정의 `__udivdi3` 는 링크 의무). SPARC 집계는 OBJECT_MATCH 177 + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2, 남은 19 입니다. `vfs_dnlc` 는 큐 도우미 넷을 `static inline` 으로 둔 탐침이 OBJECT_MATCH 이고(§873), SPARC 덮어쓰기에 넣었습니다(§874, D214). SPARC 집계는 OBJECT_MATCH 178 + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2, 남은 18 입니다. `vm_resident` 는 `vm_page_startup` 이 `round_page(virtual_avail)` 을 돌려주는 SPARC 꼴(x86·m68k 는 `vavail`)의 탐침이 OBJECT_MATCH 이고(§875; 새 미정의 `_virtual_avail` 은 이미 있는 링크 의무), SPARC 덮어쓰기에 넣었습니다(§876, D215). SPARC 집계는 OBJECT_MATCH 179 + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2, 남은 17 입니다. `kern_prot` 은 `_setuid`·`_setgid` 의 `suser()` 참 갈래를 먼저 둔 탐침으로 그 갈래는 원본과 같아졌으나, 검사 쪽 둘째 비교의 배치가 달라 지지되지 않았습니다(§877). 검사를 `||`·빈 `then` 꼴로 바꾼 탐침은 07 꼴과 같은 코드가 되어 지지되지 않았습니다(§878). `xdr_mbuf` 는 `xdr_mem` 과 같은 SPARC 정렬 검사 꼴의 탐침이 OBJECT_MATCH 이고(§879), SPARC 덮어쓰기에 넣었습니다(§880, D216). SPARC 집계는 OBJECT_MATCH 180 + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2, 남은 16 입니다. `mach_clock` 은 m68k 계획 473 꼴(`time_of_boot` 없음) 탐침으로 텍스트·데이터가 맞고 `__bss` 만 미검증이었으며(§881), SPARC 덮어쓰기에 넣고 `__bss` 를 §825 방법으로 추론해 CODE+BSS_INFERRED 로 셉니다(§882, D217). SPARC 집계는 OBJECT_MATCH 180 + CODE+BSS_INFERRED 24 + L1_RESOLVED_MATCH 2, 남은 15 입니다. `kern_proc` 은 `alloc_posix_proc` 을 `memset` 뒤 `p_pid` 저장 꼴로 둔 탐침(`memset` 직접·생성자 식, 같은 바이트)이 텍스트·데이터 지지, `__bss` 만 미검증이었고(§883), `memset` 꼴(D218)을 SPARC 덮어쓰기에 넣고 `__bss` 를 §825 방법으로 추론해 CODE+BSS_INFERRED 로 셉니다(§884). SPARC 집계는 OBJECT_MATCH 180 + CODE+BSS_INFERRED 25 + L1_RESOLVED_MATCH 2, 남은 14 입니다. `vm_kern` 은 m68k 계획 460 꼴(`find_space`)과 NeXTMach 꼴 `mb_map` 하나 검사(SPARC 에 swapfs 없음)의 탐침이 OBJECT_MATCH 이고(§885), SPARC 덮어쓰기에 넣었습니다(§886, D219). SPARC 집계는 OBJECT_MATCH 181 + CODE+BSS_INFERRED 25 + L1_RESOLVED_MATCH 2, 남은 13 입니다. `kern_exec` 은 `execve` 의 SPARC 사용자 스택 꾸리기(`SA()`·`WINDOWSIZE`, `unixproc` 안의 dyld 낱말, PC·nPC)를 원본 바이트로 쓴 탐침이 OBJECT_MATCH 이고(§887), SPARC 덮어쓰기에 넣었습니다(§888, D220). SPARC 집계는 OBJECT_MATCH 182 + CODE+BSS_INFERRED 25 + L1_RESOLVED_MATCH 2, 남은 12 입니다. `ip_output` 은 m68k 계획 459 의 고리 머리 꼴 탐침이 대조와 같은 객체를 내어 지지되지 않았습니다(§889; 원본은 `flags` 를 스택에 둠). 선언 차례·`register` 변형 열도 모두 대조와 같은 객체였습니다(§890). 고리 안 체크섬 저장에서 `map` 을 다시 쓰지 않는 꼴은 가까움 D 를 85 에서 34 로 줄였으나 지지되지는 않았습니다(§891). `ip_output` 은 보류했습니다(§891.7). `vnode_pager` 는 `swapfs_enabled` 검사가 없는 SPARC 꼴의 탐침이 텍스트·데이터 지지, `__bss` 만 미검증이었고(§892), 공통 파일을 가리는 SPARC 덮어쓰기에 넣고 `__bss` 를 §825 방법으로 추론해 CODE+BSS_INFERRED 로 셉니다(§893, D221). `kern_fork` 는 `insert_posix_proc` 실패 때 `mpid++` 뒤 `retry` 로 가는 SPARC 꼴로 `_cloneproc` 이 원본과 같아졌으나, `_newproc` 의 호출 차례(원본은 `alloc_posix_proc()` 먼저)가 남아 지지되지 않았습니다(§894). 두 묶음을 함께 넣은 탐침 `g01` 은 L1 `OBJECT_MATCH` 이고(§895), SPARC 덮어쓰기로 07 에 넣었습니다(§896, D222). `ufs_lockf` 의 `lf_get_svnode` 여섯 변형은 지지되지 않았고, 원본이 새 그림자 vnode 를 따로 두는 듯한 단서를 얻었습니다(§897). 새 것을 다른 변수에 받는 탐침 `n01` 은 L1 `OBJECT_MATCH` 이고(§898), SPARC 덮어쓰기로 07 에 넣었습니다(§899, D223). `vfs` 는 `smount` 가 NeXTMach 의 VROOT 검사 뒤 접근 검사 조건을 다시 시험하는 SPARC 꼴의 탐침 `v01` 이 텍스트·데이터 지지, `__bss` 만 미검증이었고(§900), SPARC 덮어쓰기에 넣고 `__bss` 를 §825 방법으로 추론해 CODE+BSS_INFERRED 로 셉니다(§901, D224). `kern_prot` 의 선언·연쇄 대입 차례 탐침 셋도 지지되지 않았습니다(§902). `mach_loader` 는 두 성공 출구 꼴 변형 넷이 모두 지지되었고(§903, 공유 후보), D225 로 SPARC 덮어쓰기에 넣어 OBJECT_MATCH 가 되었습니다(§904). `ipc_kmsg` 는 Mach4 의 죽은 page-list 계산을 남긴 꼴이 지지되었고(§905, 공유 후보), D226 으로 SPARC 덮어쓰기에 넣어 OBJECT_MATCH 가 되었습니다(§906). `kern_exit` 는 `waitpgrp` 의 `register int f` 꼴이 지지되었고(§907, 공유 후보), D227 로 공통 덮어쓰기를 가리는 SPARC 덮어쓰기에 넣어 OBJECT_MATCH 가 되었습니다(§908). `disk_label` 은 Darwin 0.1 ppc 꼴 바이트 복사 도우미로 지지되었고(§909, SPARC 만), D228 로 SPARC 덮어쓰기(D030 꼴)에 넣어 OBJECT_MATCH 가 되었습니다(§910). `if_vtrip` 은 정의 차례(`vtrip_control`·`vtrip_getbuf` 가 `vtrip_input` 앞)와 `vtrip_attach` 두 줄의 꼴로 지지되었고(§911 `t01`, SPARC 만), D229 로 SPARC 덮어쓰기에 넣어 OBJECT_MATCH 가 되었습니다(§912). `tty` 는 특수 문자 비교(`CCEQ`)를 부호 없는 바이트로 바꾼 탐침 `c01` 이 가장 가깝고(§913, 지지 안 됨), `_ttcooked`·`_ttread`·`_ttwrite` 에 차이가 남았습니다. §914 에서 세 차이의 꼴(N·R·W)을 더한 `e01` 이 텍스트·데이터 지지(`__bss` 미검증)가 되었고, D230 으로 SPARC 덮어쓰기(공통 파일을 가림)에 넣어 CODE+BSS_INFERRED 가 되었습니다(§915). SPARC 집계는 OBJECT_MATCH 189 + CODE+BSS_INFERRED 28 + L1_RESOLVED_MATCH 2, 남은 2 입니다. `kern_prot` 은 §916 `s03`(저장값을 검사 뒤에 정하는 꼴)·§917 `u01`(한 변수) 이 두 함수 각 −4 B 로 가장 가깝습니다(지지 안 됨). §918 세 아키텍처 탐침에서 이 꼴들은 모두 m68k·x86 의 두 함수를 바꿔, 같은 소스 가정에서는 원 소스가 아닙니다. D231 로 `kern_prot` 은 `ip_output` 처럼 보류했습니다. §919 조사에서 공통부 221 이 `__text` 의 56.3% 를 덮고, 컴파일되지 않은 공통 소스 5 단위(`kern_xxx`·`mach_process`·`kalloc`·`ns_timer`·`vm_unix`)가 M5 잔여로 남았습니다. 다음은 이 5 단위, 그 뒤 M4 입니다. §920 에서 `kalloc` 탐침 세 꼴이 모두 텍스트·데이터 지지(`__bss` 미검증)되어 D232 로 a01 꼴을 SPARC 덮어쓰기로 반영했습니다(§921; `__bss` 는 §825 방법으로 단일 참조 추론(D188), CODE+BSS_INFERRED; 221 집계는 그대로, M5 잔여 1/5). §922 에서 `ns_timer` 탐침 세 꼴 가운데 a01(Darwin 0.1 ppc `llp_div_l` 꼴의 C 나눗셈, `ns_sleep` pri 1)만 텍스트·데이터 지지(`__bss` 미검증)였습니다. D233 으로 a01 꼴을 SPARC 덮어쓰기(APSL·NeXT 고지 묶음 포함)로 반영했습니다(§923; `__bss` 는 §825 방법으로 `reference-inferred`, CODE+BSS_INFERRED; 221 집계는 그대로, M5 잔여 2/5, 남은 미컴파일 셋 `kern_xxx`·`mach_process`·`vm_unix`). §924 에서 `kern_xxx` 탐침 두 꼴(`RB_COMMAND` 를 SPARC SDK 머리 꼴 또는 소스 팔로)이 모두 사유 없는 OBJECT_MATCH 였고, 머리 꼴은 다른 223 객체를 바꾸지 않았습니다. D234 로 머리 꼴을 SPARC 덮어쓰기 `bsd/sparc/reboot.h` 로 반영했습니다(§925; `kern_xxx` OBJECT_MATCH, 다른 223 객체는 파일째 그대로; M5 잔여 3/5, 남은 미컴파일 `mach_process`·`vm_unix`). §926 에서 `vm_unix` 를 07 글 그대로 처음 SPARC 로 컴파일했습니다. 함수 24 가운데 23 이 MATCH 이고 `_procdup` 하나만 −8 B 입니다(원본은 맨 먼저 `_flush_user_windows_to_stack` 을 부름). 미리 정한 기호 관문이 원본도 부르는 둘을 빠뜨려 판정은 무효·지지 안 됨이며, `vm_unix` 는 아직 받아들이지 않았습니다. §927 에서 `procdup` 선언 뒤에 `#if sparc` 팔로 `flush_user_windows_to_stack();` 를 넣은 탐침 p01 이 사유 없는 OBJECT_MATCH(함수 24 모두 MATCH)였고, D235 로 SPARC 덮어쓰기 `vm/vm_unix.c` 로 반영했습니다(§928; `vm_unix` OBJECT_MATCH, 다른 224 객체는 파일째 그대로; M5 잔여 4/5, 남은 미컴파일 `mach_process`). §929 에서 `mach_process` 의 PC·`PSL_T` 쓰기를 빈 `#if sparc` 팔로 뺀 탐침 q01 이 사유 없는 OBJECT_MATCH 였고(원본 `_ptrace` 는 `uap->addr` 를 읽지 않음; `locr0` 대입까지 뺀 q02 는 612 B 로 맞지 않음), D236 으로 SPARC 덮어쓰기 `bsd/kern/mach_process.c` 로 반영했습니다(§930; `mach_process` OBJECT_MATCH, 다른 225 객체는 파일째 그대로). 이로써 M5 잔여 다섯을 모두 받아들였습니다(OBJECT_MATCH 3·CODE+BSS_INFERRED 2). M5 에는 보류 둘(`kern_prot`·`ip_output`)만 남습니다. §931 에서 M4·M6 범위를 조사했습니다(M4 198,596 B·M6 219,116 B·모호 10,152 B; 원본에 Sun SCCS 10, 참조 글 없음). D237 로 SPARC M4 는 원본 바이트에서 작성하고, D238 로 첫 단위는 libc 문자열 함수 여섯입니다. §932 탐침에서 x86 07 C 를 SPARC 커널 깃발로 컴파일하니 `strcat` 은 지지, `strncat` 은 텍스트 지지(Sun SCCS 자료 미포함)였고, `index`·`strchr`·`strrchr` 는 원본의 char 자르기 두 낱말만 빠졌으며, `memchr` 은 i386 asm 이라 컴파일되지 않았습니다. §933 탐침에서 `index`·`strchr`·`strrchr` 는 char 자르기 세 꼴이 모두 사유 없는 OBJECT_MATCH 였고(세 꼴의 명령 바이트가 같아 꼴은 바이트로 정하지 못함), `memchr` 은 원본 바이트에서 쓴 C 몸이 v1·v2 꼴에서 OBJECT_MATCH 였습니다. 여섯 모두 텍스트가 맞는 글이 있으나 아직 받아들이지 않았습니다(사용자 결정 D239 꼴 v2·D240 같은 경로 SPARC 덮어쓰기·D241 받아들임 전에 `strncat` 의 `sccsid` 탐침). §934 탐침에서 `static char sccsid[]` 한 줄을 더한 `strncat` 이 텍스트와 `__data` 31 B 모두 원본과 맞았습니다(`__data` 자리는 문자열 자리를 준 것). 사용자 결정 D242 로 `strncat` 도 이 꼴로 SPARC 덮어쓰기했습니다. §935 에서 덮어쓰기 다섯을 받아들여 여섯 모두 OBJECT_MATCH(탐침 객체와 파일째 같음)가 되었고, 이것이 SPARC M4 장부의 첫 받아들임 6 입니다(독립 검증 13/13). 사용자 결정 D243 으로 M4 의 다음 단위는 64 비트 도우미이며, D244·D245 로 NeXT GCC 2.7.2 `libgcc2.c` 와 `__ffsdi2` 도 탐침에 넣었습니다. §936 탐침에서 `-DNO_ASM` 묶음이 열넷 가운데 아홉을 원본과 바이트째 맞췄습니다(받아들임 아님). 나누기 넷과 `__lshldi3` 는 맞지 않습니다. 사용자 결정 D247 로 아홉은 바이트에서 쓴 프로젝트 저작 C 로 받아들이고(GNU 글은 07 에 넣지 않음), D248 의 §937 탐침에서 나누기 넷(`__negdi2`·`__udivmoddi4` 를 바깥 부름으로)과 `__lshldi3`(`__ashldi3` 본문에 그 이름)도 원본과 바이트째 맞아, 열넷 모두 맞는 꼴이 있습니다. §938 에서 원본 바이트에서 쓴 프로젝트 저작 C 한 파일(`dihelp.c`)이 열넷과 표까지 원본과 바이트째 같아졌고, §939 에서 SPARC 덮어쓰기로 받아들였습니다(D251; §1020 에서 원본 바이트로 만든 `dihelp.s` 로 바꿈, D358; 전체 run 232 객체 불변, SPARC M4 장부 20). D252·D253 의 앞 구간 꼬리(기호 30, 10,516 B)는 §940 에서 원본 바이트로 만든 어셈블리 한 파일이 원본과 바이트째 같아졌고, §941 에서 SPARC 덮어쓰기로 받아들였습니다(D254; 233 객체 불변, SPARC M4 장부 50). D255 의 트랩 표·시작·창 처리(12,872 B)는 §942 에서 원본 바이트로 만든 어셈블리가 원본과 바이트째 같아졌고, §943 에서 SPARC 덮어쓰기 `machdep/sparc/locore.s` 로 받아들였습니다(D256; 234 객체 불변, SPARC M4 장부 82; 앞 구간 [0xf0002000, 0xf000885c) 의 원본 기호 82 모두 받아들임, M4-a·M4-b 끝). §944 에서 가운데 구간 [0xf0094288, 0xf00c5f30)(203,944 B)의 범위를 조사했습니다(조사만; gcc 꼴 M4 C 160,136 B 가운데 x86·m68k 키가 있는 것 36,084 B, 손 어셈블리로 보이는 덩어리 11,684 B·`_ev_lock` 조각 60 B, M6 27,476 B, 모호 4,588 B; 독립 검증 15/15). 사용자 결정 D258 로 첫 M4-c 단위는 어셈블리 덩어리 [0xf0094940, 0xf00976e4) 이고, §945 에서 원본 바이트로 만든 어셈블리 한 파일(부동소수 적재·저장·`swapa`·텍스트 안 문자열 포함)이 첫 시도에 원본과 바이트째 같아졌습니다(OBJECT_MATCH, 구간 210, 재배치 자리 288 이 기대와 같음; 받아들임 아님, 독립 검증 12/12). D259 로 §946 에서 SPARC 덮어쓰기 `machdep/sparc/midasm.s` 로 받아들였습니다(235 객체 불변, SPARC M4 장부 306; 독립 검증 16/16). D260 의 §947 탐침에서 작은 키 C 일곱을 07 의 x86·m68k 파일 그대로 SPARC 로 컴파일하니, `checksum_16`(m68k 파일)과 `ufs_machdep`(x86·m68k 같은 NeXTMach 글)가 원본과 바이트째 같았고(OBJECT_MATCH; 받아들임 아님), 나머지 다섯은 맞지 않거나 컴파일되지 않았습니다(독립 검증 11/11). D261·D262 로 §948 에서 둘을 받아들였습니다(`checksum_16` 은 같은 경로 SPARC 덮어쓰기 `machdep/i386/checksum_16.c` 에 m68k NeXTMach 글, `ufs_machdep` 은 07 본 파일 그대로; 236 객체 불변, SPARC M4 장부 309; 독립 검증 14/14). D263 의 §949 바이트 탐침(반복 8)에서 `kern_machdep`·`vm_machdep`·`mem`·`cons` 넷이 원본과 바이트째 같아졌고(받아들임 아님), `in_cksum` 은 가장 가까운 반복에서 네 낱말 두 자리가 남았습니다(독립 검증 11/11). D264 로 §950 에서 넷을 같은 경로 SPARC 덮어쓰기로 받아들였습니다(238 객체 불변, SPARC M4 장부 322; 독립 검증 14/14). D265 로 §951 에서 `in_cksum` 을 진단했습니다: RTL 덤프 13 개와 변형 12 개로, 탐침 자리의 짝 변형 넷(v09–v12, 같은 코드)이 원본과 바이트째 같습니다(07 불변; 독립 검증 12/12). D266 으로 §952 에서 v10 을 제자리(`src/machdep/i386/in_cksum.c`)에 두고 컴파일해 원본과 바이트째 같음을 확인했습니다(07 불변; 독립 검증 9/9). D267 로 §953 에서 주석을 고친 v10 을 같은 경로 SPARC 덮어쓰기로 받아들였습니다(242 객체 불변, SPARC M4 장부 323; 독립 검증 13/13). D268 로 §954 에서 M4-c 남은 단위를 살폈습니다(키 있는 행 57·33,524 B, 객체 통째 탐침 적격 다섯·1,936 B, M4-c3 조각 둘; 독립 검증 7/7). D269 로 §955 에서 적격 다섯을 07 글 그대로 SPARC 로 컴파일해 맞댔으나 다섯 모두 지지되지 않았습니다(next_table 은 `<m68k/cpu.h>` 없음, 넷은 텍스트 크기가 다름; 독립 검증 8/8). D270 으로 §956 에서 작은 넷(`next_table`·`next_exception`·`APM`·`miniMonMachdep`)을 바이트 탐침해 첫 시도(p01)에 넷 모두 원본과 바이트째 같았습니다(탐침 자리, 07 불변; 독립 검증 9/9). D271 로 §957 에서 작은 넷을 SPARC 덮어쓰기 새 파일 `machdep/sparc/<단위>.c` 로 받아들였습니다(243 객체 불변, SPARC M4 장부 341; 독립 검증 13/13). D272 로 §958 에서 `unix_startup` 을 바이트 탐침해 첫 시도(p01)에 원본과 바이트째 같았습니다(텍스트 1,484 B·`__data` 223 B, 탐침 자리, 07 불변; 독립 검증 9/9). D273 으로 §959 에서 그 글을 SPARC 덮어쓰기 새 파일 `machdep/sparc/unix_startup.c` 로 받아들였습니다(247 객체 불변, 탐침과 파일째 같음, SPARC M4 장부 343; 독립 검증 13/13). D274 로 §960 에서 M4-c3 조각 `EventShmemLock`(`_ev_lock`·`_ev_unlock`·`_ev_try_lock`, 60 B)과 `zsasm`(`_zsintr_hi` 등 다섯, 160 B)을 원본 바이트에서 만든 어셈블리로 탐침해 첫 시도(p01)에 둘 다 원본과 바이트째 같았습니다(탐침 자리, 07 불변, M4 장부 343 그대로; 독립 검증 10/10). D275 로 §961 에서 두 조각을 SPARC 덮어쓰기 새 파일 `bsd/dev/sparc/EventShmemLock.s`·`machdep/sparc/zsasm.s` 로 받아들였습니다(248 객체 불변, 탐침과 파일째 같음, SPARC M4 장부 351; 독립 검증 14/14). D276 으로 §962 에서 남은 M4-c 를 다시 살폈습니다(조사만, 07 불변): 남은 것은 102 행·항목 711·155,480 B(이름 없음 93)이고, SCCS 묶음 후보는 넷(`kern_softint` 구간 1,528 B·`in_cksum` 구간 2,412 B·`zs` 드라이버 8,132 B·`scsi_control` 구간 21,124 B), 작은 닫힌 행 55·23,168 B 입니다(독립 검증 21/21). D277 로 §963 에서 `kern_softint` 묶음에 `_md_do_shutdown` 을 더한 [0xf0099a4c, 0xf009a098)(받아들인 `kern_machdep`·`next_table` 사이 1,612 B)를 두 단위로 바이트 탐침했습니다. p02 에서 `kern_softint`(텍스트 448 B·`__data` 83 B)은 OBJECT_MATCH 이고, `machdep`(텍스트 1,164 B·`__data` 303 B·`__bss` 4 B)은 텍스트·자료 지지, `__bss` 만 미검증입니다(탐침 자리, 07 불변, M4 장부 351 그대로; 독립 검증 27/27). D278·D279 로 §964 에서 두 파일을 SPARC 덮어쓰기 새 파일 `sparc/src/machdep/sparc/kern_softint.c`·`machdep.c` 로 받아들였습니다(`machdep.c` 는 고지 네 줄의 줄 끝 공백을 되살림; run `m3p964-cc` 502 명령, 250 객체 파일째 같음, 새 객체 둘은 탐침과 파일째 같음; `kern_softint` OBJECT_MATCH, `machdep` 은 `__bss` 자리를 참조로 추론한 CODE+BSS_INFERRED — M4 에서 처음; 회귀 97 건, 독립 검증 38/38). SPARC M4 장부는 366(OBJECT_MATCH 353·CODE+BSS_INFERRED 13)입니다. D280 으로 §965 에서 `in_cksum` 구간(행 sparc-283, 텍스트 [0xf0099020, 0xf0099a24) 2,564 B·`__data` 15,122 B·포인터 61)을 원본 바이트에서 쓴 C 한 파일로 바이트 탐침했습니다. 반복 8 번째 p08 에서 텍스트 L1 OBJECT_MATCH(함수 15)·자료 판정 통과였고, 관문에 걸린 것은 가칭 국소 정적 하나(`__data` 14908, 원본 0 4 B)뿐이라 D281 로 그 자리 국소 정의 하나를 허용하도록 관문을 고쳐 지지로 판정했습니다(탐침 자리, 07 불변, M4 장부 366 그대로; 독립 검증 31/31). D282·D283 으로 p08 의 경고 원인 둘(내 글의 결함: 매크로 인수 이름이 `struct map` 태그를 바꿈, 앞선 선언 없음)을 고친 p09 를 한 번 탐침해 경고 없음·p08 객체와 코드 같음·지지를 확인하고, §966 에서 SPARC 덮어쓰기 새 파일 `sparc/src/machdep/sparc/intr_iom.c` 로 받아들였습니다(252 + 1 객체 전체 재컴파일, 252 객체 파일째 같음, 새 객체 OBJECT_MATCH; 회귀 98 건, 독립 검증 29/29). §967(D284, D285)에서 이 `scsi_transport.c` 구간(텍스트 [0xf00b94bc, 0xf00bb4d0) 8,212 B, 함수 33)을 세 단위 E `espdma`·ZA·ZC 로 보고, E(408 B, 함수 셋, `__data` 219 B)를 먼저 바이트 탐침해 첫 반복 p01 에서 지지됐습니다(L1 OBJECT_MATCH, 국소 정적 1 B, stderr 0 B; 독립 검증 35/35). §968(D286)에서 SPARC 덮어쓰기 새 파일 `sparc/src/bsd/dev/sparc/espdma.c` 로 받아들였습니다(253 + 1 객체 전체 재컴파일, 253 객체 파일째 같음, 새 객체 OBJECT_MATCH; 회귀 99 건, 독립 검증 29/29). SPARC M4 장부는 이제 383(OBJECT_MATCH 370·CODE+BSS_INFERRED 13)입니다. §969(D287: ZC 자료를 G11 오프셋 328 부터 304 B 로 보는 나눔 P4)에서 ZC(텍스트 2,172 B, 함수 아홉)를 바이트 탐침했으나 반복 8 번 안에 지지되지 않았습니다: 가장 가까운 p06 은 크기·관문·자료 304 B 가 모두 맞고 함수 여덟이 MATCH, `_zslevel6intr` 의 낱말 셋(10 B, 호출 값 시험과 복사의 순서)만 다릅니다(기록 `09_validation/reconstruction/m4-sparc-zcm-969-20261204.json`, 독립 검증 35/35, 07 불변). §970(D288, RTL 진단): `.cse` 에서 시험 피연산자가 호출 값에서 `int v` 로 바뀌는 것이 세 낱말의 원인으로 보이며, `v` 를 int 보다 좁은 형으로 둔 변형 7 개가 모두 OBJECT_MATCH 입니다(탐침 경로; 기록 `09_validation/reconstruction/m4-sparc-zcd-970-20261204.json`, 독립 검증 35/35). D289 로 `register short v` 를 골랐고, §971 단위 경로 탐침이 지지되었습니다(OBJECT_MATCH, 기록 `09_validation/reconstruction/m4-sparc-zcp-971-20261204.json`, 독립 검증 27/27, 07 불변). §972(D290)에서 SPARC 덮어쓰기 새 파일 `sparc/src/bsd/dev/sparc/zs_common.c` 로 받아들였습니다(254 + 1 객체 전체 재컴파일, 254 객체 파일째 같음, 새 객체 OBJECT_MATCH; 기록 `09_validation/reconstruction/m4-sparc-zc-adopt-20261204.json`, 회귀 100 건, 독립 검증 33/33). SPARC M4 장부는 이제 392(OBJECT_MATCH 379·CODE+BSS_INFERRED 13)입니다. §973(D293)에서 ZA(zs 비동기 줄 쪽, 텍스트 [0xf00b9654, 0xf00bac54) 5,632 B·함수 21, `__data` 0xf011facc)를 원본 바이트에서 쓴 C 한 파일로 바이트 탐침해 반복 다섯째 p05 에서 지지됐습니다(L1 OBJECT_MATCH, 함수 21 모두 MATCH, `__data` 64 B·국소 정적 하나(값 1)·재배치 여섯, stderr 0 B; G11 324 의 0 낱말은 ZC `__data` 의 8 B 맞춤 틈으로 설명됨; 기록 `09_validation/reconstruction/m4-sparc-zam-973-20261204.json`, 독립 검증 33/33, 07 불변, M4 장부 392 그대로). 07 반영은 사용자 결정 뒤입니다. D294 로 §974 에서 SPARC 덮어쓰기 새 파일 `sparc/src/bsd/dev/sparc/zs_async.c` 로 받아들였습니다(p05 글의 머리 주석 8–11 줄만 고침; 255 + 1 객체 전체 재컴파일, 255 객체 파일째 같음, 새 객체는 탐침과 파일째 같고 OBJECT_MATCH; 기록 `09_validation/reconstruction/m4-sparc-za-adopt-20261204.json`, 회귀 101 건, 독립 검증 33/33). SPARC M4 장부는 이제 418(OBJECT_MATCH 405·CODE+BSS_INFERRED 13)입니다(§977 에서 413 → 418). D296 으로 §975 에서 `scsi_control.c` 묶음(§962 G10)을 원본 바이트 단서로 ESP·SC·C·R(/D)·S·T 로 나누었고(읽기 전용, 07 불변, 독립 검증 21/21), 첫 바이트 탐침 후보로 T(`_pkt_transport`)와 C(`_scsi_ifgetcap` 등 넷)를 제안했습니다. D297 로 §976 에서 두 단위를 원본 바이트에서 써서 탐침했고, 첫 반복 p01 에서 둘 다 OBJECT_MATCH(재배치 0, 기록 `09_validation/reconstruction/m4-sparc-scm-976-20261204.json`, 독립 검증 18/18)입니다. D298 로 §977 에서 두 파일을 07 SPARC 덮어쓰기 새 파일(`sparc/src/bsd/dev/sparc/scsi_control.c`·`scsi_transport.c`)로 받아들였습니다(run `m3p977-cc`, 앞 객체 256 개 파일째 같음, 새 객체 = 탐침 객체, 기록 `09_validation/reconstruction/m4-sparc-sc-adopt-20261204.json`, 회귀 102, 독립 검증 28/28; 커밋 안 함). D300·D301 로 §978 에서 SC(`_scsi_add_device`·`_scsa_config`·`_scsi_config`·이름 없는 정적·`_scsi_slave`, 텍스트 1,604 B, 자료 96 B)를 원본 바이트에서 써서 탐침했고, `_scsi_slave` 의 끝 판정은 RTL 덤프 진단(run `m4p978-d01`·`m4p978-v01`)으로 뒤집은 if/else 꼴을 찾아 p04 에서 `_scsi_slave` 를 넣은 꼴(S1)과 뺀 꼴(S0) 모두 OBJECT_MATCH 입니다(기록 `09_validation/reconstruction/m4-sparc-sccm-978-20261205.json`·`m4-sparc-sccd-978-20261205.json`, 독립 검증 46/46; 07 불변, 커밋 안 함). D302·D303 으로 §979 에서 그 S1 꼴을 SPARC 덮어쓰기 새 파일 `sparc/src/bsd/dev/sparc/scsi_config.c` 로 받아들였습니다(run `m3p979-cc`, 앞 객체 258 개 파일째 같음, 새 객체 = 탐침 객체, M4 장부 418 → 422, 기록 `09_validation/reconstruction/m4-sparc-scc-adopt-20261205.json`, 회귀 103, 독립 검증 32/32; 커밋 안 함). D304 로 §980 에서 같은 묶음의 단위 R(텍스트 [0xf00b872c, 0xf00b8f08) 2,012 B, `_scsi_chkdma` 를 넣은 R1·뺀 R0; 자료 784 B; `__bss` 108 B)을 원본 바이트에서 써서 탐침했습니다: p03 에서 R1·R0 모두 "text and data supported, bss unverified"(DVMA 는 원본의 ABS 기호 `_DVMA` 로 `extern char DVMA[]`; 기록 `09_validation/reconstruction/m4-sparc-rdm-980-20261205.json`, 독립 검증 44/44; 07 불변, 커밋 안 함). D305 로 §981 에서 그 R1 꼴을 SPARC 덮어쓰기 새 파일 `sparc/src/bsd/dev/sparc/scsi_resource.c` 로 받아들였습니다(run `m3p981-cc`, 앞 객체 259 개 파일째 같음, 새 객체 = 탐침 객체; 텍스트·자료는 원본과 같고 `__bss` 108 B 는 참조 43 개로 자리를 추론해 CODE+BSS_INFERRED; M4 장부 422 → 434(OBJECT_MATCH 409·CBI 25), 기록 `09_validation/reconstruction/m4-sparc-rs-adopt-20261205.json`, 회귀 104, 독립 검증 36/36). D320 으로 §985 에서 `scsi_control` 묶음을 뺀 남은 M4 를 다시 셌고(읽기 전용, 622 항목·139,304 B), D321·D322 로 §986·§987 에서 fb 조각 여덟 함수를 원본 바이트에서 쓴 네 파일(`sparc/src/bsd/dev/sparc/fbutil.c`·`cg14.c`·`sx.c`·`s24.c`)로 탐침해 SPARC 덮어쓰기로 받아들였습니다(M4 장부 434 → 442, 회귀 105). D323·D324 로 §988·§989 에서 `_sendsig`·`_sigreturn` 을 `sparc/src/machdep/sparc/unix_signal.c` 로 받아들였고(장부 444, 회귀 106), D325 로 §990 에서 다시 셌습니다(612 항목·137,752 B). D326·D327 로 §991·§992 에서 le 조각 다섯 함수를 두 파일 꼴(`sparc/src/bsd/dev/sparc/lebuffer.c`·`ledma.c`)로 받아들였습니다(세 파일 꼴과 바이트로는 가를 수 없어 사용자 선택; M4 장부 449 = OBJECT_MATCH 424·CODE+BSS_INFERRED 25, 회귀 107, 독립 검증 40/40). D329·D330 으로 §993·§994 에서 kdp 조각 16 항목을 탐침하고, 함수 몸이 Darwin 0.1 ppc `kdp_machdep.c` 를 따르므로 그 APSL·Apple/NeXT 고지를 붙인 `sparc/src/machdep/sparc/kdp_machdep.c`(`darwin01+authored`)로 받아들였습니다(텍스트·자료·상수는 원본과 같고 `__bss` 512 B 는 참조 3 개로 자리를 추론해 CODE+BSS_INFERRED; M4 장부 463 = OBJECT_MATCH 424·CODE+BSS_INFERRED 39, 회귀 108, 독립 검증 36/36). D332·D333 으로 §995·§996 에서 sparc-354 조각(콘솔 구성 네 함수와 SBus DMA 다섯 함수)을 탐침하고, 한 파일·두 파일·`cons.c` 끝 꼴이 모두 맞아 바이트로 가를 수 없었으므로 사용자 선택에 따라 두 파일 꼴 `sparc/src/bsd/dev/sparc/consconf.c`·`dma.c`(바이트에서 씀, `authored`)로 받아들였습니다(M4 장부 472 = OBJECT_MATCH 433·CODE+BSS_INFERRED 39, 회귀 109, 독립 검증 35/35). D335 로 §997 에서 다시 셌고(582 항목·134,336 B), 마우스 조각이 ObjC `SUNMouse.m` 과 한 컴파일 단위임을 찾아(§998) D337 로 peek/poke 조각 24 항목을 탐침했습니다(§999). D338 로 §1000 에서 네 파일 꼴 `sparc/src/bsd/dev/sparc/peekpoke.c`·`memlist.c`·`devpath.c`·`obio.c`(바이트에서 씀, `authored`)로 받아들였습니다(`devpath`·`obio` 는 OBJECT_MATCH, `peekpoke`·`memlist` 는 `__bss` 자리를 추론해 CODE+BSS_INFERRED; M4 장부 491 = OBJECT_MATCH 444·CODE+BSS_INFERRED 47, 회귀 110, 독립 검증 57/57). D339 로 §1001 에서 시계·복사 조각을 다섯 부분으로 나누어 살폈고, D340 으로 §1002 에서 시계(`machine_clock`)·복사(`fault_copy`) 단위를 바이트 탐침했습니다(p07 에서 두 파일 꼴과 합친 한 파일 꼴이 모두 맞아 바이트로 가를 수 없음). D341 로 §1003 에서 사용자 선택에 따라 두 파일 꼴 `sparc/src/machdep/sparc/machine_clock.c`(바이트에서 씀, `authored`)·`fault_copy.c`(Darwin 0.1 ppc 의 APSL·Apple/NeXT 고지를 둠, `darwin01+authored`)로 받아들였습니다(`fault_copy` 는 OBJECT_MATCH, `machine_clock` 은 텍스트·상수가 원본과 같고 `__bss` 48 B 는 참조로 자리를 추론해 CODE+BSS_INFERRED; M4 장부 514 = OBJECT_MATCH 453·CODE+BSS_INFERRED 61, 회귀 111, 독립 검증 57/57). D342 로 §1004 에서 fillsysinfo·memerr·fpu 조각을 바이트 탐침했습니다(p04 에서 두 파일 꼴 FM_P 와 한 파일 꼴 S1 이 모두 맞아 바이트로 가를 수 없음). D343 으로 §1005 에서 권장안인 두 파일 꼴 `sparc/src/machdep/sparc/fillsysinfo.c`(sccsid 이름)·`fpu.c`(가칭)로 받아들였습니다(둘 다 바이트에서 씀, `authored`, `__data` 까지 OBJECT_MATCH; M4 장부 528 = OBJECT_MATCH 467·CODE+BSS_INFERRED 61, 회귀 112, 독립 검증 53/53). D344 로 §1006 에서 남은 M4 를 다시 세고, D345·D346 으로 §1007·§1008 에서 pcb 조각을 탐침·RTL 진단한 뒤, D347 로 §1009 에서 `sparc/src/machdep/sparc/pcb.c` 로 받아들였습니다(OBJECT_MATCH; M4 장부 552 = OBJECT_MATCH 491·CODE+BSS_INFERRED 61, 회귀 113, 독립 검증 51/51). D348–D355 로 §1010–§1017 에서 trap/syscall 조각을 나누어 탐침하고, 남은 6 B 를 레지스터 배정 모형으로 풀었습니다(한 파일 꼴과 두 파일 꼴이 모두 맞아 바이트로 가를 수 없음). D356 으로 §1018 에서 한 파일 꼴 `sparc/src/machdep/sparc/trap.c`(`darwin01+nextmach+authored`)로 받아들였습니다(OBJECT_MATCH; M4 장부 570 = OBJECT_MATCH 509·CODE+BSS_INFERRED 61, 회귀 114, 독립 검증 39/39). D357·D358 로 §1019·§1020 에서 참조 글과의 닮음을 재어, 참조 글을 따른 07 파일 23 개(x86·m68k·공통·SPARC)에 Darwin 0.1·NeXTMach 고지를 넣고 출처 기록을 고쳤으며, `dihelp.c` 를 원본 바이트에서 만든 `dihelp.s` 로 바꾸었습니다(코드 불변은 객체 비교로 확인; 고친 뒤의 x86 전체 재빌드·링크 `cmp` 는 아직 하지 않음; 회귀 115, 독립 검증 18/18). D359 로 §1021 에서 다시 세어 남은 M4 는 473 항목·110,792 B 입니다. D360 으로 §1022 에서 조각 A [0xf009a0b0, 0xf009b9d8) 6,440 B 를 바이트에서 쓴 글이 모두 맞았고, D361 로 §1023 에서 다섯 파일(`ipltospl.c`·`mb_machdep.c`·`module.c`·`swift.c`·`vik.c`; 나눔은 사용자 선택)로 받아들였습니다(M4 장부 596 = OBJECT_MATCH 531·CODE+BSS_INFERRED 65, 회귀 115, 독립 검증 44/44). 남은 M4 는 444 항목·104,352 B 입니다. D363 으로 §1025 에서 조각 B 의 시계·비동기 오류·p4m35 [0xf00a5308, 0xf00a6e5c) 6,996 B 를 바이트에서 쓴 글이 모두 맞았고, D364 로 §1026 에서 세 파일(`clock.c`·`async_fault.c`·`p4m35_memerr.c`; 나눔은 사용자 선택)로 받아들였습니다(M4 장부 624 = OBJECT_MATCH 559·CODE+BSS_INFERRED 65, 회귀 117, 독립 검증 47/47). 남은 M4 는 416 항목·97,356 B 입니다. D365 로 §1027 에서 조각 B 의 기계 시작·SRMMU 시작·자원 지도 [0xf00a32fc, 0xf00a5308) 8,204 B 를 바이트에서 쓴 글이 모두 맞았고, D366 으로 §1028 에서 세 파일(`sparc_init.c`·`srmmu_init.c`·`rmap.c`; 나눔은 사용자 선택)로 받아들였습니다(M4 장부 652 = OBJECT_MATCH 580·CODE+BSS_INFERRED 72, 회귀 118, 독립 검증 52/52). 남은 M4 는 388 항목·89,152 B 입니다. D367 로 §1029 에서 조각 B 의 SRMMU 표 관리·잠금 함수 [0xf00a14a8, 0xf00a32fc) 7,764 B 를 바이트에서 쓴 글이 모두 맞았고, D368 로 §1030 에서 두 파일(`pmap_srmmu.c`·`simple_lock.c`)로 받아들이면서 `pmap.h` 의 `struct pmap` 을 실제 칸으로 적었습니다(M4 장부 676 = OBJECT_MATCH 604·CODE+BSS_INFERRED 72, 회귀 119, 독립 검증 41/41). 남은 M4 는 364 항목·81,388 B 입니다. D369 로 §1031 에서 조각 B 의 pmap 본체 [0xf009c0a8, 0xf00a14a8) 21,504 B, 58 함수를 바이트에서 쓴 글이 모두 맞았습니다(세 유닛 OBJECT_MATCH, 독립 검증 34/34), D370 으로 §1032 에서 Darwin 0.1 i386 `pmap.c` 의 고지를 넣은 한 파일 `pmap.c`(한 파일은 사용자 선택)로 받아들이면서 `pmap_srmmu.c` 의 네 함수가 구조체를 값으로 받게 고쳤습니다(M4 장부 734 = OBJECT_MATCH 662·CODE+BSS_INFERRED 72, 회귀 120). 남은 M4 는 306 항목·59,884 B 입니다. D371 로 §1033 에서 그 가운데 [0xf00aaf0c, 0xf00b1870) 26,980 B 의 나눔을 읽기 전용으로 조사했습니다(부동소수점 에뮬레이터 15,592 B·PROM 6,180 B·장치 자동 구성 4,708 B 등; 독립 검증 24/24; 07 과 장부는 그대로). D372 로 §1034 에서 그 가운데 PROM 호출 함수 65 개와 `_atou`(6,332 B)의 바이트 탐침을 했습니다(텍스트와 자료 모두 원본과 같음, `__bss` 552 B 의 내용은 미확인, 두 파일 꼴과 한 파일 꼴이 모두 지지됨; 독립 검증 38/38). D373 으로 §1035 에서 NeXTMach `stand/prf.c`·`stand/sys.c` 의 CMU·BSD 고지를 넣은 두 파일(`prom.c`·`atou.c`; 나눔은 사용자 선택)로 받아들였습니다(M4 장부 799 = OBJECT_MATCH 663·CODE+BSS_INFERRED 136, 회귀 121, 독립 검증 48/48). 남은 M4 는 236 항목·53,552 B 입니다(§1028 부터 적은 388·364·306 항목은 이름 없는 함수 넷을 빼지 않은 잘못이며 맞는 값은 384·360·302). D374 로 §1036 에서 장치 자동 구성 함수 42 개(4,708 B)의 바이트 탐침을 했습니다(텍스트와 자료 988 B 모두 원본과 같음, OBJECT_MATCH; 독립 검증 27/27). D375 로 §1037 에서 NeXTMach `next/autoconf.c` 의 NeXT 고지를 넣은 한 파일 `autoconf.c`(한 파일은 사용자 선택)로 받아들였습니다(M4 장부 835 = OBJECT_MATCH 699·CODE+BSS_INFERRED 136, 회귀 122, 독립 검증 45/45). 남은 M4 는 194 항목·48,844 B 입니다. D376 으로 §1038 에서 부동소수점 에뮬레이터와 `_map_alloc`·`_map_free`(43 함수, 15,940 B)의 나눔을 읽기 전용으로 조사했습니다(A 348 B·F1 9,544 B·F2 6,048 B; 독립 검증 25/25; 07 과 장부는 그대로). D377 로 §1039 에서 A 와 F2 의 29 함수(6,396 B)를 바이트 탐침했습니다(텍스트가 모두 원본과 같음, OBJECT_MATCH; 독립 검증 23/23). D378 로 §1040 에서 F1 의 14 함수(9,544 B)를 바이트 탐침했습니다(F1 만의 파일로도, F2 와 한 파일로도 원본과 같음, OBJECT_MATCH; 독립 검증 26/26). D379 로 §1041 에서 이 43 함수를 `map_alloc.c`(NeXTMach `vm/vm_kern.c` 의 CMU 고지)와 `fpu_sim.c`(한 파일은 사용자 선택)로 받아들였습니다(M4 장부 865 = OBJECT_MATCH 729·CODE+BSS_INFERRED 136, 회귀 123, 독립 검증 46/46). 남은 M4 는 151 항목·32,904 B 입니다. D380 으로 §1042 에서 `scsi_control` 밖의 조각 12 개(12,772 B)의 소속을 조사했습니다: 열하나(41 항목·7,476 B)는 ObjC 파일 여섯의 일부(M6)이고, 하나(39 항목·5,296 B)만 C 파일 셋(`BasicConsole.c`·`FBConsole.c`·`ev.c`)입니다(읽기 전용, 독립 검증 24/24). D381 로 ObjC 쪽 41 항목·7,476 B 를 M6 목록으로 옮겼고(남은 M4 는 110 항목·25,428 B), §1043 에서 C 파일 셋의 39 함수를 바이트 탐침했습니다(텍스트와 자료 모두 원본과 같음, OBJECT_MATCH; 독립 검증 40/40). D382 로 §1044 에서 이 셋을 SPARC 덮어쓰기 새 파일로 받아들였습니다(`FBConsole.c`·`ev.c` 는 Darwin 0.1 과 거의 같은 텍스트, D030; M4 장부 871 = OBJECT_MATCH 735·CODE+BSS_INFERRED 136, 회귀 124, 독립 검증 53/53). 남은 M4 는 멈춰 둔 `scsi_control` 묶음 71 항목·20,132 B 뿐입니다. D383 으로 §1045 에서 남은 일 전체를 조사했습니다(읽기 전용, 독립 검증 14/14): 지금의 07 로 컴파일한 객체 300 개가 원본 `__text` 의 728,052 B(73.25 %)를 덮고, 남은 265,892 B 는 보류 M5 9,016·멈춘 M4 20,132·M6 236,744 B(ObjC 모듈 73)입니다. 링크에 모자란 이름은 217 개이고, 그 가운데 자료 112 개에는 SPARC 에서 아직 컴파일하지 않은 자료 파일(`conf`·`param`·`init_sysent` 등)의 이름 30 개가 있습니다. D384 로 §1046 에서 그 자료 파일 열하나를 x86 07 글 그대로 SPARC 로 컴파일해 원본 `__data` 와 견주었습니다(07 변경 없음, 검증 13/13): 일곱(`tty_conf`·`uipc_proto`·`in_proto`·`ufs_tables`·`param`·`counters`·`ioconf`)은 같고, 넷(`init_sysent` 0 번 항목, `conf` 장치 표, `vers` 판 글, `vfs_conf` 표)은 SPARC 판 내용이 다릅니다. D385 로 §1047 에서 그 일곱을 SPARC 실행 `m3p1047-cc` 에 더했습니다(309 객체, 07·스테이지 불변, 검증 16/16): M5 자료 파일은 OBJECT_MATCH 7, 남음 4 이고, 부르지만 정의가 없는 이름은 217 에서 197 로 줄었습니다. D386 으로 §1048 에서 남은 넷(`vers`·`init_sysent`·`vfs_conf`·`conf`)의 SPARC 꼴을 원본 바이트로 써서 시험했고, 넷 모두 첫 시도에 원본과 같았습니다(시험 스테이지만, 07 불변, 검증 11/11). §1049 에서 그 넷을 07 의 SPARC 덮어쓰기(`sparc/src/conf/vers.c`·`sparc/src/bsd/kern/init_sysent.c`·`sparc/src/bsd/vfs/vfs_conf.c`)와 새 파일 `sparc/src/bsd/dev/sparc/conf.c` 로 넣고 실행 `m3p1049-cc`(객체 313)에 더해 받아들였습니다(D387; M5 자료 파일 11/11 OBJECT_MATCH, M4 장부 871 그대로, 회귀 124 같음). §1050 에서 M6 시작 전 읽기 전용 조사를 했습니다(D388): ObjC 모듈 73 = 절대 경로 이름 23(실기 링크가 필요, 사용자 작업) + 상대 이름 50, x86 에 같은 이름 모듈이 있는 것 58, 비교 도구는 `l1_sparc` 의 ObjC 배치가 먼저 필요합니다. §1051(D389)에서 SPARC ObjC 배치 도구 `objc_sparc_place.py` 를 새로 두고, 07 의 `NXSpinLock`·`NXConditionLock`·`NXLock` 을 SPARC 로 그대로 컴파일해 셋 모두 `-O2`·`-O3` 어느 쪽으로도 OBJECT_MATCH 임을 보았습니다(두 수준의 절 바이트가 같아 바이트로는 수준을 못 가름, 07 불변). §1052(D390)에서 셋을 `-O2` 로 SPARC 빌드에 넣었습니다(`stage_sparc.py` 의 새 표 `MAIN_07` 로 07 본 트리 파일을 스테이지에 더함, 실행 `m3p1052-cc` 객체 316, 셋 OBJECT_MATCH, 앞 313 파일째 그대로, 관문 100 모두 참; M6 ObjC 모듈 73 가운데 OBJECT_MATCH 3, 남음 70; 07 불변). §1053(D391)에서 M6 구멍의 M2 행 122 를 읽기 전용으로 등급을 매겼습니다(곧바로 탐침 R0 1·SDK 머리를 더하면 R1 11, 합 29,732 B; 락 셋 바로 뒤 다섯 행 4,372 B 가 다음 탐침 후보). §1054(D392)에서 그 다섯을 탐침해 `-O3` 에서 모두 지지됨(`IONetwork.m` 은 콜백 넷의 조건을 뒤집은 글로, x86 객체 불변; `generalFuncsPrivate` 는 bss 확인 못 함; `-O2` 로는 셋이 맞지 않음). §1055(D393)에서 다섯을 `-O3` 로 SPARC 빌드에 반영하고 07 `IONetwork.m` 의 콜백 넷을 고치고 락 셋도 `-O3` 로 바꿈(실행 `m3p1055-cc`, 객체 321; M6 ObjC 모듈 73 가운데 OBJECT_MATCH 6 + CBI 1, 그 밖에 `devswAndVfssw.m` OBJECT_MATCH). §1056(D394) 탐침에서 `IOTokenRing.m`·`SCSIDiskThread.m` 이 07 글 그대로 `-O3` 로 `L1_RESOLVED_MATCH`(후자는 공개 SDK `kernserv/queue.h` 로 컴파일할 때만). §1057(D395)에서 둘을 SPARC 빌드에 반영(실행 `m3p1057-cc`, 객체 323; M6 ObjC 모듈 73 가운데 9: OBJECT_MATCH 6 + CBI 1 + L1_RESOLVED_MATCH 2). §1058(D396, 연속 10회의 1회) 탐침에서 `IODisplay`·`EventIO`·`IOEventSource` OBJECT_MATCH, `EventDriver`·`KeyMap` L1_RESOLVED_MATCH(합 17,556 B; 아직 빌드에 반영하지 않음). §1059(2회) 탐침에서 오디오를 뺀 libDriver 파일 열다섯이 모두 지지됨(OBJECT_MATCH 8, L1_RESOLVED_MATCH 4, bss 미확인 3; SPARC 에서 글이 다른 곳 셋; 아직 반영하지 않음). §1060(3회) 탐침에서 오디오 아홉과 `IOEthernetDebugger` 가 모두 지지됨(OBJECT_MATCH 4, L1_RESOLVED_MATCH 3, bss 미확인 3; 다섯은 공개 SDK 큐 머리; 아직 반영하지 않음). §1061(4회) 탐침에서 objc-runtime 열넷이 모두 지지됨(OBJECT_MATCH 9, L1_RESOLVED_MATCH 4, bss 미확인 1; 선택지는 `-O` 에 `-fno-omit-frame-pointer` 없음; 아직 반영하지 않음). §1062(5회)에서 §1058–§1061 의 마흔넷을 SPARC 빌드에 반영함(실행 `m3p1062-cc` 객체 367): M6 ObjC 모듈 73 가운데 47, 남음 26. §1063(6회)에서 절대 경로 모듈 열둘(`driverkit/`·`bsd/dev/`)이 `-O2` 로 모두 지지됨(탐침, 07 불변; 반영은 SPARC 접두의 링크 뒤). §1064(7회)에서 `driverServerServer`(SPARC MIG 판)·`IOSPARCDirectDevice`·`IOSPARCDeviceDescription` 이 OBJECT_MATCH(탐침). §1065(8회)에서 `bsd/dev/sparc/` 의 `EventSrcPCKeyboard`·`EventSrcPCPointer`·`PCPointer` 가 지지됨(탐침; 링크 뒤 반영). §1066(9회)에서 `driverkit/sparc/` 의 `autoconf_sparc`·`SPARCKernBus`·`SPARCKernDeviceDescription` 이 지지됨(탐침; 링크 뒤 반영). §1067(10회)에서 `swapgeneric`·`kmGraphics` 가 지지됨(탐침). 남은 모듈 26 가운데 21 은 탐침이 지지되고 5 는 탐침 전. §1068 에서 나머지 다섯(`km`·`kmDevice`·`TYPE5Keyboard`·`SUNMouse` 는 bss 미확인, `SPARCFrameBufferDisplay` 는 OBJECT_MATCH)도 지지되어 남은 모듈 26 모두 탐침이 지지됨(반영 전; 행 461 의 `sparcfb` C 함수 7,096 B 는 따로 남음). §1069 에서 상대 경로 모듈 셋(`IOSPARCDirectDevice`·`IOSPARCDeviceDescription`·`SPARCFrameBufferDisplay`)을 SPARC 빌드에 반영함(실행 `m3p1069-cc` 객체 370, 셋 다 OBJECT_MATCH): M6 ObjC 모듈 73 가운데 50, 남음 23(모두 실기의 SPARC 접두 링크 뒤). §1070 에서 행 461 의 `sparcfb` C 함수 16 개(7,096 B)에 맞는 글을 찾음(글·데이터 지지, `__bss` 소유는 미확인; 07 에는 아직 없음). §1071 에서 `sparcfb.c`·`driverServerServer`(SPARC MIG 산출물)·`objc_support` 를 SPARC 빌드에 반영함(실행 `m3p1071-cc` 객체 373; L1_RESOLVED+BSS_INFERRED 하나, OBJECT_MATCH 둘): M6 바이트 176,796, 남은 ObjC 모듈 23 은 그대로. §1072 에서 그 23 을 실기의 SPARC 접두 링크(D401)로 컴파일해 모듈 이름까지 원본과 맞음을 확인함(탐침만, 07 에는 아직 없음). §1073 에서 그 23 을 07 과 SPARC 빌드에 반영함(실행 `m3p1073-cc` 객체 396): **M6 ObjC 모듈 73/73**, M6 바이트 235,776, 정의 없는 이름 99. §1074 의 조사: 놓인 절은 모두 재배치 밖 비트가 원본과 같고 `__text` 의 96.97 % 가 놓임; 열린 구간 28(텍스트 30,116·`__const` 2,299·`__data` 59,898·`__bss` 131 B), 어느 객체도 갖지 않은 원본 이름 232. §1075 에서 자료 파일 다섯(`dma.c`·`SCSIGlobals.m`·`vers.c`·`objc-globaldata.m`·`objc_vers.c`)이 원본과 맞음을 확인함(탐침만, 07 에는 SPARC 판 문자열 둘이 아직 없음). §1076 에서 `__IOCopyMemory`(84 B)와 `_objc_msgSend` 묶음(884 B)이 원본과 맞음을 확인함(탐침만). §1077 에서 이 일곱을 07(새 SPARC 덮어쓰기 넷)과 SPARC 빌드에 반영함(D407; 실행 `m3p1077-cc` 객체 403, 정의 없는 이름 81, 원본에만 있는 이름 210; 앞 객체는 `KernDeviceDescription` 의 디버그 줄 번호 말고는 그대로; 컴파일만). §1078 에서 이름 없는 `__const` 868 B(0xf00f9214)는 따로 컴파일한 `PCKeymap.c` 가 채움을 확인함(D408; 탐침만; 임자는 Darwin `files.i386` 67 행에 따른 추론이고 바이트만으로는 정해지지 않음). §1079 에서 그 `PCKeymap` 을 SPARC 빌드에 더함(D409; 실행 `m3p1079-cc`, 객체 404, 앞 객체 403 그대로, 열린 구간 20 남음; 07 불변, 컴파일만). D246 으로 앞 검증기는 바로 앞 하나만 다시 돌립니다. `get_macho_vnode` 의 초기화 변형은 지지되지 않았습니다(§835). mk-183.34(1997-04-27)로 x86(mk-183.34.4)과 판이 다릅니다.
  작업 기준은 로컬 전용 문서 `02_plan/MULTIARCH_RECONSTRUCTION_STANDARD.md`(`.gitignore` 대상)에 있습니다.
- 이름 없는 `__const` 표(§1082, D412, 읽기만): 0xf00f9c60 의 낱말 256 개. `sparcfb.o` 의 `__const` 맨 앞으로 보이고, 값 239 개가 모두 Darwin `driverkit-1` 의 색인에서 배포되지 않은 머리글 `sparc/sparcfb.h` 의 낱말임. §1083~§1085 의 탐침에서 이 표, 드라이버 구성표와 자판 표(새 파일 `ioconf.c`, `keytables.c`), `locore.s`·`midasm.s` 의 자료가 원본과 같음이 나왔고, §1086 에서 다섯 파일을 07 과 SPARC 빌드에 반영함.
- SPARC 의 지금 빌드(§1097, D418): **M7 끝.** 07(`nextdev`·`nextdev_private` 포함; 둘은 §1130 부터 저장소에 있음, D429)과 실기 SDK 의 SPARC 머리 32(사본 `sdk-sparc`, 저장소에는 `08_build/native/headers/sparc/`; 그 밖의 입력은 없음, §1099)에서 한 실행(`m3p1097-cc`, 명령 818)으로 408 객체를 컴파일하고 링크한 커널이 원본 `mach_kernel` 과 바이트까지 같음(1,441,656 B, SHA-256 `287ababa…`). 스테이지 `m3p1097-stage` 1175 파일, 기록 `m7-sparc-p1097-build-20261223.json`. 고지를 넣을 때마다 다시 만들어 같음을 확인했고, 마지막은 `m3p1132-cc`(§1132). 링크 옵션 `-arch sparc -static -e _start -segaddr __TEXT 0xf0000000 -sectalign __TEXT __text 1000 -sectalign __DATA __data 10`, 묶음 둘은 `ld -r`, 끝에 `strip -x`. 자리나 임자가 바이트로 정해지지 않는 선언과 60 B 는 1096.3 의 B 배치(사용자 선택). **M8 L3(QEMU) 충족**(§1098): SS-20·OBP 2.22 에서 이 커널을 새 이름 `/mach_kernel.l2` 로 부팅해 단일 사용자 셸과 `hostinfo`, 다중 사용자 로그인 창까지 확인(네트워크 대기는 Ctrl+C 로 넘김). 커널이 설치본과 같은 바이트라 소스에 대한 새 증거는 아님. 실기 부팅은 없음.

- **L4 회귀 시험(QEMU, §1129)**: 31 항목 모두 통과(`09_validation/regression/L4_QEMU_TESTS.md`).

남은 SPARC 항목: 없습니다(실기 부팅은 하지 않음, D428).

## 사용법

빌드는 `HOWTOCOMPILE.md`, 확인·QEMU 부팅은 `HOWTOUSE.md` 를 봅니다.

---

## 이전 기록 — 2026-09-11(분석 단계, 고치지 않고 보존)


x86 기준 바이너리의 전체 분석 **자료 확보 단계**를 완료했다.
이는 원본 소스 복원이나 디컴파일 결과의 의미적 정확성 검증 완료를 뜻하지 않는다.
자세한 증거·한계·경로는 [전체 분석 보고서](../09_validation/reports/full-analysis/README.md)에 있다.

- Ghidra 최종 기준: `04_ghidra/exports/x86/full-pass5/`, 저장 프로젝트 `04_ghidra/projects/x86-full.gpr`.
  일반 함수로 분류한 항목 4,761개와 별도 분석 조각 492개에 assembly·pseudocode를 저장했다.
  분석 조각은 독립적인 실제 함수로 세지 않는다. export 실패는 없다.
- 원본 `__text` 851,436바이트를 명령·데이터·정렬로 분류했다.
  미표현 바이트, 비정렬 미분류 구간, 함수/분석 조각 밖 명령 구간은 없다.
  원본 코드 심볼과 Objective-C 메서드 진입점의 누락 검사를 통과했다.
- IDA 보조 자료: 주소별 디컴파일 성공 4,519개, 실패 244개 및 원시 응답 보존.
  독립적인 IDA 전체 함수 열거·assembly export와 DB 내부 바이트 검증은 권한 제한으로 미수행이다.
- Ghidra 경고가 있는 함수/분석 조각 884개를 별도 목록으로 보존했다.
  함수 경계, 호출 규약, 타입, 간접 분기 등의 의미 검토는 후속 작업이다.
- 사용자 요구: 모든 계산은 Python으로 수행한다.
- 구현, 커널 빌드/부팅은 아직 수행하지 않았다.
- 사용자 요구 확정: 최종 커널 소스는 GCC 2.7에서 컴파일 가능해야 한다.
  정확한 2.7.x/NeXT 수정판 식별 및 실제 컴파일 검증은 P3에서 수행할 미완료 항목이다.
- x86 로컬 기준: NeXT Mach 4.2, mk-183.34.4, RELEASE_I386 (내장 문자열 기준).
- 두 로컬 커널 보관본 SHA-256:
  `33469393c0843fc741942c3ae9d91d838467d72abd647dcf2e5bf499a3f14890`.
- 로컬 복사·기초 인벤토리 결과: `03_original/manifest.json`, `03_original/x86/inventory/`.
  원본/스냅샷 해시, 저장 인벤토리 재검증 및 기존 도구와 외부 심볼 전체 3,751개 대조를 통과했다.
- 기존 IDA 스냅샷은 보존하고 작업 복사본을 열어 autoanalysis 완료와 Hex-Rays 사용 가능 상태를 확인했다.
  입력 경로는 확인했으나 DB 내부 바이트 패치 여부는 미검증이다.
- Ghidra MCP 대신 설치된 Ghidra 12.1을 프로젝트 내부 설정 경로를 사용하는 headless 방식으로 실행했다.
- 공개 소스 수집 완료: Git 저장소 2개 + Darwin 아카이브 3개 + 라이선스 1개.
  사용자가 일반 터미널에서 다운로드한 결과를 검증했다.
  kernel/driverkit 파일은 확장자와 달리 plain tar여서 기존 검사기가 거부했다.
  검사기를 수정하고 기존 `.part` 전체를 검증하여 재다운로드 없이 복구했다.
  고정 commit, 파일 SHA-256, 실제 압축 형식은 `01_resources/manifests/acquisition.json`에 기록했다.
- Darwin 아카이브를 `01_resources/upstream/darwin01/`에 추출하고 파일별 해시를
  `01_resources/manifests/darwin-extraction.json`에 기록했다.
- 2026-09-21 사용자 제공 OPENSTEP 4.2J 설치 ISO의 UFS `/mach_kernel`에서 SPARC와
  m68k 원본 슬라이스를 확보했다. 원본 컨테이너와 추출 근거는
  `03_original/installation-media/os42j/provenance.json`에, 별도 정적 분석 규칙은
  `02_plan/MULTIARCH_STATIC_ANALYSIS.md`에 기록한다.
- m68k·SPARC의 big-endian raw Mach-O inventory와 각 IDA Pro 9.3 초기 DB·함수별
  assembly corpus를 전용 경로에 기록했다. SPARC 자동 loader의 little-endian DB는 거부
  기록으로 격리했으며, `-psparcb`로 확인한 big-endian DB만 유효 자료로 사용한다.
  근거와 범위는 `09_validation/reports/multiarch-input-20260921/README.md`를 따른다.
- 원본 nlist와 IDA 함수 후보 시작 주소도 각 Mach-O 범위에 독립 대조했다. absolute nlist는
  주소 범위 밖을 오류로 처리하지 않고 별도 분류했으며, 두 대상에서 non-absolute unmapped
  심볼과 `__text` 밖 함수 후보 시작점은 없다.
- 함수 후보와 독립적으로 두 canonical IDA DB에서 원본 `__text` 전체 item inventory를
  만들고, 각 export 행의 주소·file offset·길이·바이트가 원본과 연속 일치함을 검증했다.
  IDA의 code/data/unknown 표시는 아직 도구 가설로 유지한다.
- canonical DB는 보존한 채 복사 working DB에서 m68k·SPARC의 모든 Mach-O load range도
  별도 item inventory로 export했다. `__PAGEZERO`은 file byte·loader item이 없는 address-zero
  guard range로 명시적으로 제외했고, file-backed range의 `original_bytes`는 원본 file offset에
  전수 대조했다. zero-fill virtual range에는 원본 파일 byte가 없으므로 원본 byte 비교를
  주장하지 않는다. m68k의 file-backed IDA value는 원본과 일치하지만 SPARC에서는 DB value와
  원본 byte가 다를 수 있어 두 값을 분리해 보존한다. 이 차이는 loader·runtime memory·의미의
  근거가 아니다. 근거는
  `09_validation/reports/multiarch-input-20260921/all-load-units-validation.json` 및
  `09_validation/reports/multiarch-input-20260921/sparc-file-backed-ida-value-differences-audit.json`에
  있다.
- 두 canonical IDA DB의 전체 xref를 아키텍처별 TSV로 export했다. 모든 source endpoint는
  원본 mapped 영역 안에 있고, outside destination은 의미 판단 없이 보존한다. m68k의
  unknown 6바이트도 근거 부족으로 DB를 수정하지 않고 unknown으로 유지한다.
- 30회 연속 정적 감사는 25개 원본 구조·바이트·경로 불변식 통과와 5개 비확정 관측을
  분리해 보존했다. 관측값을 함수 경계·의미·code/data 확정으로 사용하지 않는다.
- 2026-09-22의 별도 30회 연속 감사는 원본 hash·big-endian IDA 조건·xref endpoint·unknown
  보류·SPARC raw `__OBJC` NUL-section evidence를 순차 대조했다. 통과 28개와 비확정 관측
  2개를 분리했으며, 집계는
  `09_validation/reports/multiarch-continuous-20260922/aggregate.json`에 보존했다.
- continuation 2에서도 같은 원본 불변식을 새 전용 경로에서 30회 순차 대조해 통과 28개와
  비확정 관측 2개를 분리했다. 집계는
  `09_validation/reports/multiarch-continuous-20260922-continuation2/aggregate.json`에 보존했다.
- steps3에서도 원본 불변식을 새 전용 경로에서 30단계 순차 대조해 통과 28개와 비확정 관측
  2개를 분리했다. 집계는
  `09_validation/reports/multiarch-continuous-20260922-steps3/aggregate.json`에 보존했다.
- canonical big-endian IDA DB에서 Hex-Rays capability를 비변경 probe했다. m68k·SPARC
  모두 모듈 import는 됐지만 plugin 초기화는 실패했으므로 pseudocode를 생성하지 않았다.
  원본 해시 재계산을 포함한 검증은
  `09_validation/reports/multiarch-input-20260921/ida-decompiler-capability-validation.json`에
  보존했다.
- 원본 big-endian segment와 `__text` item을 교차한 xref endpoint audit에서 m68k 241,893개,
  SPARC 311,716개 출발점은 모두 mapped 영역에 있었다. 도착점은 code·data·unknown·mapped
  밖 분포만 기록했고, m68k unknown 6바이트 범위의 도착점 1개는 보류 상태를 유지했다. IDA
  item·xref 분류는 의미 판정에 사용하지 않으며, 원시 분포는
  `09_validation/reports/multiarch-input-20260921/xref-source-kind-audit.json`에 보존했다.
- 원본 `__OBJC` word-layout은 m68k section 0개와 SPARC file-backed·4바이트 정렬 section
  20개를 분리해 big-endian 32비트 값으로 감사했다. 값의 mapped section 일치는 pointer·
  Objective-C metadata·동작 의미로 판정하지 않으며, 근거는
  `09_validation/reports/multiarch-input-20260921/objc-word-layout-audit.json`에 보존했다.
- SPARC `__OBJC`의 flag `0x2` file-backed section 세 개를 7,527개 NUL-delimited raw byte
  record로 export하고, record address·file offset과 TSV 재조합 payload를 원본에 대조했다.
  section layout을 runtime 의미로 해석하지 않으며, 검증은
  `09_validation/reports/multiarch-input-20260921/objc-nul-section-tsv-validation.json`에
  보존했다.
- canonical SPARC xref 중 이 raw record 시작 주소에 닿는 4,293개 행은 주소 경계 교차
  사실로만 기록했다. record text·xref type을 runtime 의미로 해석하지 않으며, 근거는
  `09_validation/reports/multiarch-input-20260921/sparc-objc-nul-xref-endpoint-audit.json`에
  보존했다.
- 이 4,293개 xref 출발점은 모두 원본 SPARC `__OBJC` segment와 `__text` 밖에 분포한다.
  section 배치는 runtime 의미로 해석하지 않으며, 근거는
  `09_validation/reports/multiarch-input-20260921/sparc-objc-nul-xref-source-audit.json`에
  보존했다.
- 원본 bytes·계산 target·type-17 xref를 전수 대조한 direct-call edge corpus는 m68k BSR
  10,521개·JSR 22개와 SPARC CALL 17,607개를 보존한다. 이는 control-transfer edge만
  확정하며 callee behavior·ABI·함수 의미는 후속 검증 대상이다. 근거는
  `09_validation/reports/multiarch-input-20260921/direct-call-edge-tsv-validation.json`에
  보존했다.
- direct-call corpus 전체의 인접 item도 원본 bytes로 대조했다. m68k 10,543개 CALL의 다음
  item은 모두 code이고 직전 data item은 2개다. SPARC 17,607개 CALL의 post-delay item은 모두
  code이고 predecessor·delay-slot data item은 각각 2개다. 여섯 non-code adjacency 예외는 raw
  context와 current candidate ownership으로 따로 보존했다. 이는 argument preparation·delay-slot
  실행·call return·ABI의 증거가 아니다. 근거는
  `09_validation/reports/multiarch-input-20260921/multiarch-direct-call-adjacency-audit.json`과
  `09_validation/reports/multiarch-input-20260921/direct-call-adjacency-noncode-exceptions-audit.json`에
  보존했다.
- raw direct target entry에서 m68k `LINK` 562개와 SPARC IDA `save` 2,465개의 immediate/register
  bit fields를 Python으로 추출했고, lexical-exit endpoint와 구조적으로 교차했다. 이는 stack
  frame·local·argument·calling convention·ABI를 확정하지 않는 raw instruction 관측이다. 근거는
  `09_validation/reports/multiarch-input-20260921/direct-target-entry-frame-operand-observations.json`과
  `09_validation/reports/multiarch-input-20260921/direct-target-entry-exit-structure-audit.json`에
  보존했다.
- 원본 `_start` entry transition과 startup direct-call 네 개씩을 raw bytes·symbol·xref로
  검증했다. direct-call source 후보 범위 교차에서 m68k source 1,127개가 원본 `__text` gap
  66개에 있어 함수 경계 review 대상으로 보존했고, gap 자체를 missing function·code/data
  오류로 단정하지 않는다. 근거는
  `09_validation/reports/multiarch-input-20260921/direct-call-function-candidate-coverage.json`과
  `09_validation/reports/multiarch-input-20260921/m68k-direct-call-outside-function-candidates.json`에
  보존했다.
- m68k의 66개 direct-call source gap은 시작·끝 item과 첫·마지막 call endpoint를 원본
  big-endian bytes로 대조했다. endpoint 표본 120개의 BSR/JSR target은 Python 계산과 type-17
  xref에 일치하며, 1,127개 source 전체의 즉시 다음 item은 원본 code item으로 같은 gap 안에
  있다. 이는 static adjacency·boundary 관측일 뿐 call return·reachability·function ownership·
  ABI·동작을 확정하지 않는다. 근거는
  `09_validation/reports/multiarch-input-20260921/m68k-direct-call-gap-boundary-endpoints-audit.json`와
  `09_validation/reports/multiarch-input-20260921/m68k-gap-direct-call-next-item-audit.json`에 보존했다.
- 양 아키텍처 startup direct-call 네 개씩의 바로 앞·call·바로 뒤 code item도 원본 bytes와
  대조했다. 이 인접 명령 관측은 인자값·calling convention·ABI·return value·side effect를
  확정하지 않는다. 근거는
  `09_validation/reports/multiarch-input-20260921/startup-direct-call-adjacency-audit.json`에 보존했다.
- startup callee 여덟 entry는 raw symbol·원본 code item·IDA 후보 시작점에 일치한다. SPARC
  네 entry의 같은 opening bytes pattern은 ABI가 아닌 entry boundary 관측으로 보존한다. 근거는
  `09_validation/reports/multiarch-input-20260921/startup-callee-entry-candidate-audit.json`에 보존했다.
- SPARC 후보 범위 밖 direct-call source 28개는 원본 `__text`의 단일 gap
  0xf0003aa4–0xf0004e70에 있고, 모든 CALL instruction을 원본 big-endian bytes와 대조했다.
  이 gap도 missing function·code/data 오류·ABI·동작의 증거가 아닌 함수 경계 review 대상으로
  유지한다. 근거는
  `09_validation/reports/multiarch-input-20260921/sparc-direct-call-outside-function-candidates.json`에
  보존했다.
- 같은 SPARC gap의 CALL 28개는 source window·delay slot·post-delay item·Python `disp30`
  target·type-17 xref·target code entry를 모두 원본 big-endian bytes로 대조했다. target은
  현재 IDA 후보 시작점이지만, delay-slot 실행·call return·gap ownership·reachability·ABI·동작은
  미확정이다. 근거는
  `09_validation/reports/multiarch-input-20260921/sparc-gap-direct-call-window-audit.json`에 보존했다.
- 모든 고유 direct-call target entry도 원본 bytes로 대조했다. m68k 2,313개와 SPARC 2,607개의
  target을 lexical-exit 후보 분류와 연결했으나, raw entry pattern과 IDA mnemonic은 function
  boundary·prologue semantics·calling convention·ABI·인자·반환값·동작의 증거가 아니다. 근거는
  `09_validation/reports/multiarch-input-20260921/direct-call-target-entry-observations.json`에 보존했다.
- 이 SPARC gap 직전 후보는 raw branch·delay slot 뒤에서 끝나며, Python으로 계산한 branch
  target은 gap 밖이다. gap으로 들어오는 direct control xref 152개는 모두 gap 내부 source에
  있다. 이 관측은 function boundary·runtime reachability·interrupt behavior·ABI·동작을
  확정하지 않는다. 근거는
  `09_validation/reports/multiarch-input-20260921/sparc-direct-call-gap-boundary-observation.json`에
  보존했다.
- 후보 함수 시작점과 일치하지 않은 m68k direct-call target 다섯 건은 모두 raw symbol
  `_mini_mon` 0x4093976이며, source BSR.L과 target first code item을 원본 big-endian bytes로
  대조했다. 이 결과는 direct-call destination과 code-item start만 뒷받침하며 함수 경계·ABI·
  인자·반환·callee semantics는 미확정으로 유지한다. 근거는
  `09_validation/reports/multiarch-input-20260921/m68k-direct-call-target-noncandidate-review.json`에
  보존했다.
- `_mini_mon` 0x4093976은 raw symbol·BSR.L 다섯 개·target `4e56fefc`·이후 첫 lexical
  `UNLK`/`RTS` pair `4e5e`/`4e75`를 원본 big-endian bytes와 대조했다. 이것은 제한된 함수
  경계 evidence이고, control-flow reachability·전체 extent·ABI·인자·반환·동작은 미확정으로
  유지한다. 근거는
  `09_validation/reports/multiarch-input-20260921/m68k-mini-mon-boundary-evidence.json`에 보존했다.
- 같은 `_mini_mon` 제한 구간의 prologue·register save/restore·lexical exit 및 `a6` relative
  code item 20개도 원본 bytes와 대조했다. positive/negative offsets는 frame-layout 가설의
  근거일 뿐 인자·local variable·ABI·type·value·동작을 확정하지 않는다. 근거는
  `09_validation/reports/multiarch-input-20260921/m68k-mini-mon-frame-access-observation.json`에
  보존했다.
- `_mini_mon` entry부터 첫 lexical `RTS` 직후까지의 연속 text item 347개는 원본 bytes와
  대조했지만 code 346개와 data item `02d6` 하나를 포함한다. 따라서 그 bounded range를 연속
  code 또는 완전한 function extent로 확정하지 않는다. 근거는
  `09_validation/reports/multiarch-input-20260921/m68k-mini-mon-bounded-text-layout-audit.json`에
  보존했다.
- m68k 0x409ce56–0x409ce5c 원본 6 bytes는 독립 big-endian decoder에서 sequential instruction
  후보를 낼 수 있으나, code/data·도달성을 판별하지 못한다. IDA unknown state를 유지하고 DB는
  수정하지 않는다. 근거는
  `09_validation/reports/multiarch-input-20260921/m68k-unknown-independent-decoder-observation.json`에
  보존했다.
- 함수 후보 전체 lexical-exit 감사에서 m68k 3,214개 중 3,019개, SPARC 5,075개 중 4,936개가
  원본 return opcode를 포함한다. lexical-exit 부재 후보의 terminal direct branch·jump/call·BSR
  및 SPARC delay-slot window도 원본 bytes로 분류했으며, 이는 함수 경계·제어 흐름 review 근거일
  뿐 runtime target·reachability·ABI·동작은 미확정이다. 근거는
  `09_validation/reports/multiarch-input-20260921/function-candidate-lexical-exit-audit.json`과
  `09_validation/reports/multiarch-input-20260921/noexit-terminal-direct-branch-audit.json`에 보존했다.
- m68k register-indirect terminal jump 16개는 provenance window로 제한 분류했고, indexed
  dispatch 후보 8개 뒤의 contiguous code-start pointer word 112개를 원본 big-endian bytes와
  대조했다. pointer run은 complete dispatch table·index bound·runtime target을 확정하지 않는다.
  근거는 `09_validation/reports/multiarch-input-20260921/m68k-indexed-jump-pointer-run-audit.json`에
  보존했다.
- 후속 JSR·remaining-window 감사를 포함한 no-exit terminal raw-coverage closure에서 m68k
  195개와 SPARC 139개 candidate 모두가 raw encoding 또는 bounded raw-window 감사에 배정됐고,
  미배정은 0개다. 이는 terminal byte/window coverage의 종료일 뿐 transfer semantics·path
  reachability·함수 경계·ABI·return behavior·동작은 미확정이다. 근거는
  `09_validation/reports/multiarch-input-20260921/noexit-terminal-raw-coverage-closure-audit.json`에
  보존했다.

다음 작업:

수집한 원본 바이너리와 원본 바이트에서 유도한 분석 출력만으로 함수 경계·제어 흐름·ABI
가설을 제한적으로 검증하는 일이 후속 단계다.
이번 실행에서는 다음 단계 구현으로 넘어가지 않았다.
