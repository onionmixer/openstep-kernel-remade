# 커널 소스 복원 작업계획 — 보관 §1010–1021

`02_plan/RECONSTRUCTION_PLAN.md` 의 §1010–1021(SPARC M4 가운데 구간 M4-c 의 이어짐: trap/syscall 조각의 나눔 조사와 탐침(§1010·§1011, D348·D349), 남은 6 B 의 RTL 진단과 GCC 배정 모형(§1012–§1016, D350–D354), 세 단위 확인과 T1 꼴 `trap.c` 반영(§1017·§1018, D355·D356), SPARC `authored` 파일의 출처 재기와 고지·출처 고침, `dihelp.s`(§1019·§1020, D357·D358), 남은 M4 다시 셈과 조각 A 나눔 조사(§1021, D359))를 절 번호·내용 그대로 옮긴 보관본입니다(2026-12-18, D026 방식, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 본문은 `---` 아래부터입니다.

---

## 1010. M4-SPARC-80 — D348: trap/syscall 조각(§1006 조각 1, 행 sparc-334–342)의 나눔 조사(읽기 전용, 2026-12-18; 07·10_tools 불변, 실기 run 없음; §1001 꼴)

### 1010.1 사실(python; `scratch/p1010/facts1010.py` → `_facts.out`(§1001 스크립트에서 조각·run·경로만 바꿈, 차이 `facts1010-vs-1001.diff`), `facts1010b.py` → `_factsb.out`(묶음 8 자료 배치, 묶음 8 로 가는 텍스트 전체 참조, 참조 trap.c 이름), `facts1010c.py` → `_factsc.out`(자료 끝 경계, 밖 참조), `facts1010d.py` → `_factsd.out`·`facts1010h.py` → `_factsh.out`·`facts1010i.py` → `_factsi.out`(sethi/사용 쌍 사이의 레지스터 다시 쓰기; 선형 검사), `facts1010e.py` → `_factse.out`(셈·자료 차례·이름 없는 항목의 부르는 곳·초기값), 바이트 덤프 `facts1010f.py` → `_factsf.out`·`facts1010g.py` → `_factsg.out`(f·g·i 는 처음에 heredoc 으로 돌렸고, 같은 코드를 파일로 남겨 다시 돌린 출력이 바이트까지 같음), 흐름을 따른 손 확인 `check1010codex.py`·`check1010codex2.py`·`check1010codex3.py` → `_check1010codex*.out`, 셈 `calc1010.py` → `_calc.out`; 원본 `03_original/sparc/binaries/mach_kernel`)
- **조각**: §1006 기록의 조각 1, 텍스트 [0xf00a7620, 0xf00aa288) 11,368 B. §962 항목 21 개(크기 합 11,368 B, 이어져 있음; 모두 `save` 하나로 열고 `ret; restore` 로 끝남), 이름 없는 항목 셋(0xf00a96f0 108 B, 0xf00a975c 72 B, 0xf00a9fdc 132 B). 앞 이웃은 ambiguous `_initrootnet`, 뒤 이웃은 받아들인 `_pagemove`(§950). §1009 뒤 남은 M4 텍스트 122,160 B(494 항목)의 9.31 % 입니다.
- **항목**(차례, B): `_badtrap` 308, `_get_faulttype` 140, `_check_fsr` 288, `_user_trap` 3,156, `_kernel_trap` 956, `_trap` 80, `_syscall` 500, `_unix_syscall_return` 700, `_machcall` 872, `_indir` 272, `_traceback` 340, `_tracedump` 28, `_showregs` 760, 이름 없음 108, 이름 없음 72, `_getregaddr` 64, `_do_unaligned` 1,120, `_simulate_unimp` 672, `_fix_addr` 248, 이름 없음 132, `_check_for_ast` 552. 가장 큰 `_user_trap` 이 조각의 27.8 % 입니다.
- **밖에서 들어오는 호출**: `_trap` 9, `_unix_syscall_return` 9, `_check_for_ast` 3, `_machcall`·`_syscall`·`_fix_addr` 각 1(호출 자리 수). 자료 낱말로 가리키는 것은 `_sysent+4` → `_indir` 하나입니다.
- **자료 — SCCS 묶음 8**(§962, `@(#)trap.c 2.69 93/06/30`, [0xf011b360, 0xf011c138)): 이 묶음의 끝부분은 trap 의 자료가 아닙니다. 받아들인 `sendsig` 객체(§989)의 `__data` 가 0xf011bff8 에, `unix_startup` 객체(§959)의 `__data` 가 0xf011c058 에 놓여 있습니다(두 반영 기록의 `__DATA,__data` 놓음). 그래서 trap 자료 후보는 **[0xf011b360, 0xf011bff8) 3,224 B** 이고, 조각이 쓰는 가장 높은 주소는 0xf011bfd8 입니다(`_do_unaligned` 의 마지막 글 29 자, 끝 NUL 을 포함한 0 바이트 셋으로 0xf011bff8 까지 채움). 0xf011bff8 은 굳은 위 경계이지만, 이름도 SCCS 글도 없는 다른 객체의 자료가 이 구간 안쪽에 있을 가능성은 바이트로 배제하지 못했으므로 이 구간은 **후보**입니다.
  - 배치: SCCS 글 28 B(글 24 자 + 0 넷) → `_trap_type`(0xf011b37c; 포인터 44 낱말, 0 한 낱말, 그 글들 [0xf011b430, 0xf011b808); 포인터 차례와 글 주소 차례가 거꾸로) → 변수 여덟 낱말 [0xf011b808, 0xf011b828): `_tudebug`·`_tudebugbpt`·`_tudebugfpe`·`_aligndebug`·`_alignfaults`·`_log_user_alignment_traps`·`_fix_user_alignment` 는 0, `_beval` 은 4 → 함수들의 글 → `_dev_null`(0xf011bebc, 0) → `_sizestr`(0xf011bec0; 포인터 넷이 바로 뒤 글 넷을 거꾸로 가리킴) → `_do_unaligned` 의 글. 원본 기호는 모두 외부 기호이고, 묶음 8 안의 `_nbuf`·`_nmfsbuf`·`_bufpages`·`_debug_init_done`·`_show_space` 는 0xf011c058 이후(unix_startup 쪽)입니다.
  - `_trap_type` 표 뒤의 0 한 낱말(0xf011b42c)이 표의 끝 항목(NULL)인지 맞춤 틈인지는 열려 있습니다.
- **자료 차례**: 조각 안 함수가 쓰는 trap 자료 주소 85 개(훑기 값, addr·mem 꼴, 서로 다른 주소; 거짓 후보가 섞여 있음: 0xf011b801 은 0xf00a7d58 의 `add %o0,1,%o0`(읽은 `_alignfaults` 값에 1 을 더함), 0xf011b804 는 0xf00a7ecc·0xf00a88f0 의 `add %o0,4,%o0`(`[%i1+8]` 에서 읽은 값에 4 를 더함); 바로잡은 수는 세지 않음)의 첫 사용 함수를 자료 주소 차례로 보면, 변수 묶음 다음은 `_badtrap` → `_get_faulttype` → `_check_fsr` → `_user_trap` → `_kernel_trap` → `_syscall`("syscall") → `_machcall` → `_traceback`(이름 없는 0 초기값 낱말 0xf011bc7c 와 글) → `_showregs` → `_getregaddr`(`_dev_null`) → `_do_unaligned`(`_sizestr` 와 글)로 텍스트 차례와 같습니다. 거꾸로 된 자리 다섯 가운데 둘은 맨 앞 변수 묶음에서 나옵니다(0xf011b814→0xf011b818, 0xf011b820→0xf011b828; 정의가 앞에 있고 쓰는 함수가 뒤). 셋(0xf011b830 을 `_user_trap` 이 `ldsh` 로, 0xf011bbfc 를 `_machcall` 이, 0xf011bc84 를 `_syscall` 이)은 낡은 값입니다. 손으로 흐름을 따라 확인했습니다(`_check1010codex.out`·`_check1010codex3.out`): `ldsh [%o2+48]` 의 `%o2` 는 0xf00a7dcc 의 `ld` 값이고 이 창으로 뛰어드는 분기는 없습니다. 0xf00a8e48 의 `%o0` 는 0xf00a8e44 `or %l1,476,%o0` 의 값이며, 0xf00a8e20 에서 0xf00a8e34 로 들어오는 분기도 그 `or` 를 지납니다. 0xf00a898c 의 `%o0` 는 0xf00a8988 `ld [%fp-40]` 의 값이며, 0xf00a8974 의 분기도 그 `ld` 로 들어옵니다(0xf00a8984 의 지연 슬롯 `or` 는 같은 sethi 의 다른 실제 사용 0xf011bc38 "syscall"). `_traceback` 의 0xf011bc7c 는 0xf00a92a4 `ld` 와 0xf00a92b4 `st`(분기 지연 슬롯)로 실제로 씁니다. **선형 검사의 한계**: `_factsd.out`·`_factsh.out`·`_factsi.out` 의 STALE/LIVE 는 흐름을 따르지 않으므로 그 자체로는 판정이 아닙니다. 지연 슬롯의 sethi 를 놓쳐 실제 사용을 STALE 로 찍은 곳이 있습니다(0xf00a80d0 `bne` 의 지연 슬롯 sethi → 0xf00a80e4, 0xf00a7954 `be,a` 의 지연 슬롯 sethi → 0xf00a801c; 둘 다 `_tudebug` 를 읽음, `_check1010codex2.out`). 위 판정은 모두 손 확인에 기댑니다.
- **이름 없는 항목의 부르는 곳**(텍스트 전체 `call`): 0xf00a96f0 ← `_do_unaligned` 4·`_simulate_unimp` 2, 0xf00a975c ← `_do_unaligned` 2·`_simulate_unimp` 1, 0xf00a9fdc ← `_fix_addr` 2. 원본에 이름이 없으므로 정적 함수로 보이며(추론; C 의 `static` 은 확인하지 못함), 그렇다면 부르는 함수와 같은 파일입니다. `_simulate_unimp` 는 `_do_unaligned` 를 부르지 않습니다(`_check1010codex2.out`의 호출 목록).
- **밖 자료와 밖 사용자**: 조각 밖에서 trap 자료를 읽는 곳은 받아들인 `fpu.c` 의 `_fp_traps`(`_beval`) 하나입니다(`_sendsig` 의 0xf011bff7 셋은 `and` 꼴 잡음). 조각은 `_sysent`·`_nsysent`(묶음 1), `_mach_trap_table`·`_mach_trap_count`(받아들인 `syscall_sw.o`), `_tick`·`_page_size`·`_pmsgbuf`(받아들인 객체), `_small_4m`·`_cpuid`(묶음 6, 받아들이지 않은 `mb_machdep.c` 쪽)를 읽습니다.
- **`__bss`·`__common`**: 훑기에서 조각 밖 사용자가 0 인 행은 넷이고 모두 `__common` 입니다(`_facts.out` 의 `outside(0)` 행). 넷 모두 훑기의 가짜입니다: `_kernel_seg_tables_end+7` 셋은 `andcc` 의 마스크 값이고, `_memlists+272` 의 0xf00a8678 `ld` 는 0xf00a8608 `be` 의 지연 슬롯 sethi 로 들어와 실제로는 0xf01192b0 `_small_4m` 을 읽습니다. `_olvl12_spurious+4` 는 0xf00a9000 에서 읽은 포인터 `%l1` 이 바탕이고, `_posix_proc_hash+124` 다섯 자리는 앞 `ld [%o0+432],%o0` 로 읽은 포인터가 바탕입니다(`_check1010codex.out`·`_check1010codex2.out`). 나머지 `__bss`(`_clk_intr+N`)·`__common`(`_active_threads`·`_active_u`·`_need_ast`·`_cpu` 등)은 조각 밖에도 사용자가 많습니다. 훑기는 흐름을 보지 않으므로 이는 "찾지 못함" 이지 증명이 아닙니다.
- **참조 trap.c 의 함수 이름**(이름만; 글 내용은 보지 않음): 07 i386 `trap.c` 13 정의 중 F 와 같은 이름 4(`user_trap`·`kernel_trap`·`unix_syscall_return`·`check_for_ast`, F 와 같은 차례), 07 m68k 9 중 3(`unix_syscall_return`·`check_for_ast`·`traceback`; F 와 차례가 다름), NeXTMach `next/trap.c` 10 중 2(`trap`·`traceback`), Darwin 0.1 i386 12 중 3, Darwin 0.1 ppc 5 중 1(`trap`), Mach4 i386 10 중 2. SPARC 용 참조 trap.c 는 어느 나무에도 없습니다(`find -name trap.c`).
- **M4 장부**: 552(OBJECT_MATCH 491, CBI 61; §1009 기록).

### 1010.2 나눔 판단(단서; 원래 파일의 증명이 아님)과 다음 제안
- **한 파일 단서**: trap 자료의 글이 `_badtrap` 에서 `_do_unaligned` 까지 함수 텍스트 차례대로 놓이고, 초기값 있는 전역(`_dev_null`·`_sizestr`)이 쓰는 함수 바로 앞 자리에 끼어 있습니다. `_do_unaligned` 와 `_simulate_unimp` 는 이름 없는 두 항목(정적으로 보임)을 함께 부릅니다. 그래서 [`_badtrap`, `_simulate_unimp`] 10,436 B 는 SCCS 글 `trap.c` 의 한 파일로 보입니다(머리 부분).
- **열린 꼬리**: `_fix_addr`·이름 없음 0xf00a9fdc·`_check_for_ast`(932 B)는 trap 자료를 쓰지 않아 자료로는 가리지 못합니다. 머리와 같은 파일일 수도, 다른 파일일 수도 있습니다. `_fix_addr` 와 그 도우미 0xf00a9fdc 는 `_check_for_ast` 와 부르는 꼴이 달라, 경계가 `_check_for_ast` 앞에 있을 가능성도 열려 있습니다.
- **열린 것**: `_trap_type` 뒤 0 낱말, 이름 없는 셋이 정적인지(이름 없음은 단서), COMMON 을 이 파일이 잠정 정의하는지(탐침에서 꼴을 나눔), `_beval` 을 `fpu.c` 가 `extern` 으로 읽는 것(받아들인 `fpu.c` 는 `_beval` 을 미정의로 가짐)이 이 파일 정의와 맞는지.
- **제안(사용자 결정)**: 다음은 바이트 탐침(§1011)입니다. 두 꼴을 한 run 에서 봅니다: **T1** 한 파일(텍스트 11,368 B + `__data` 3,224 B, 가칭 `machdep/sparc/trap.c`, 이름은 SCCS 글에서), **T2** 머리(10,436 B + `__data`)와 꼬리(932 B)의 두 파일. 바이트에서 C 글을 씁니다(D024·D237; SunOS 글 없음). 07 i386 `trap.c` 의 `unix_syscall_return`·`check_for_ast` 는 이름·차례가 같은 후보 글이지만, 받아들임은 바이트로만 정하고 그 글을 쓰면 출처를 기록합니다. 크기가 커서 되풀이 상한(예: 20)과 중간 보고 자리를 계획에 둡니다. 판정은 재배치를 맞춘 텍스트·자료 바이트, 재배치 자리와 대상, 절 맞춤과 채움, 기호 종류(외부·지역·COMMON·미정의; `_beval`, `_sysent+4` → `_indir` 포함)로 합니다. 한 꼴만 맞으면 두 꼴을 가르지만, 둘 다 맞으면 바이트로는 원래 나눔을 정하지 못합니다(§995 와 같은 처지).

### 1010.3 하지 않는 것
- 07·`stage_sparc.py`·도구·앞 기록을 바꾸지 않고, 실기 run 도 하지 않습니다(D348: 읽기 전용).
- SunOS 글은 보지 않습니다(D237). 참조 trap.c 는 함수 이름과 차례만 셌습니다.
- `alu` 꼴 잡음과 `__common`·`__bss` 의 `+N` 이름은 하나하나 풀지 않습니다. 위에서 손으로 푼 것은 자료 차례의 낡은 값 세 자리(`_user_trap`·`_machcall`·`_syscall`)와 밖 사용자 0 인 `__common` 네 행입니다. 바로잡은 자료 주소 수와 흐름을 따른 전체 정리는 하지 않았습니다.

### 1010.4 codex 교차검토(읽기 전용, 2026-12-18, gpt-6.2-sol·medium; 회신은 입력일 뿐이며, 주장마다 원본 바이트·기록을 다시 열거나 python 으로 다시 셈)
| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 1. 조각 크기·항목·남은 양·9.31 %·27.8 %·장부 552 가 맞음 | `_facts.out`·`_calc.out`(python 셈), `calc1010.py` 가 §1006·§1009 기록에서 다시 읽음 | ✅ 바꿀 것 없음 |
| 2. 밖 호출 수·`_sysent+4`·이름 없는 항목의 부르는 곳·참조 trap.c 이름 수가 재현됨 | `_facts.out`·`_factse.out`, `_check1010codex2.out`(두 함수의 호출 목록) | ✅ 바꿀 것 없음 |
| 3. 마지막 글은 29 자 + 끝 NUL 포함 0 셋(계획의 "NUL 뒤 0 셋" 은 틀림); `_calc.out` 의 988 B 는 0xf011b42c 의 0 낱말을 포함 | `_check1010codex.out`: 29 자, 0 바이트 3; `calc1010.py` 의 글 구간 표지가 0xf011b42c 에서 시작함을 열어 봄(계획 본문은 [0xf011b430, 0xf011b808) 로 적었고 988 은 쓰지 않음) | ✅ 계획 고침(마지막 글 표현). 988 은 계산 표지로만 남김 |
| 4. 0xf011bff8 은 굳은 위 경계이나 구간 전체가 trap 의 것인지는 미확인 | sendsig·unix_startup 반영 기록의 놓음을 다시 읽음(`facts1010c.py` A); 이름·SCCS 없는 다른 객체 자료를 배제할 바이트 근거가 없음을 확인 | ⚖️ 받음: "후보" 로 적고 그 까닭을 덧붙임 |
| 5. 85 는 거짓 후보(0xf011b801, 0xf011b804)를 포함한 훑기 값 | `_check1010codex.out`: 0xf00a7d58 `add %o0,1,%o0`, 0xf00a7ecc·0xf00a88f0 `add %o0,4,%o0` | ✅ 계획 고침(훑기 값이라 밝힘; 바로잡은 수는 세지 않음) |
| 6. 선형 STALE 검사가 지연 슬롯 sethi 를 놓쳐 거짓 STALE 을 냄(0xf00a80d0, 0xf00a7954) | `_check1010codex2.out`: 0xf00a80d0 `bne`(annul 아님) → 0xf00a80e4, 0xf00a7954 `be,a` → 0xf00a801c, 둘 다 0xf011b808 `_tudebug` 를 읽음 | ✅ 계획 고침(선형 검사는 판정이 아니라고 적고, 판정은 손 확인에 기댐) |
| 7. 순서가 거꾸로인 세 자리의 낡은 값 판정과 `_traceback` 실제 사용은 흐름으로도 유지 | `_check1010codex.out`(세 자리 역어셈), `_check1010codex3.out`(창으로 들어오는 분기: `_user_trap` 0, `_machcall` 0xf00a8e20 → 0xf00a8e34, `_syscall` 0xf00a8974 → 0xf00a8988; 둘 다 정의를 지남) | ✅ 계획에 흐름 근거를 적음 |
| 8. 밖 사용자 0 인 행은 넷이며 모두 `__common`(`_posix_proc_hash+124` 누락); `_memlists+272` 로드는 실제로 0xf01192b0 `_small_4m` | `_facts.out:298,301,303,312`; `_check1010codex2.out`: 0xf00a8608 `be` 지연 슬롯 sethi 0xf0119000 + 688 = 0xf01192b0 = `_small_4m`; `_posix_proc_hash+124` 다섯 자리는 `ld [%o0+432],%o0` 뒤 | ✅ 계획 고침(네 행, `__common`, 각 까닭) |
| 9. 나눔은 작업 가설로 타당; `_simulate_unimp` 는 `_do_unaligned` 를 부르지 않음; 경계가 `_check_for_ast` 앞일 수 있음; 탐침 판정 항목과 "둘 다 맞으면 나눔은 열림" | `_check1010codex2.out` 호출 목록(`_simulate_unimp` → 0xf00a96f0 2, 0xf00a975c 1, `_do_unaligned` 없음); 계획의 그 문장이 모호했음을 열어 봄 | ✅ 계획 고침(문장 바로잡음, 꼬리 경계·판정 항목 추가) |
| 10. §1010.3 의 "다섯 곳" 이 앞 내용과 맞지 않음; 증거 목록에 `_factsi.out` 과 그 스크립트가 빠짐 | 계획 원문을 열어 봄; f·g·i 는 heredoc 으로 돌려 파일이 없었음 → 같은 코드를 `facts1010f/g/i.py` 로 남겨 다시 돌리니 세 출력이 바이트까지 같음 | ✅ 계획 고침 |
- 내 실수: (1) 마지막 글의 0 바이트를 "NUL 뒤 셋" 으로 잘못 적음. (2) 85 를 거짓 후보를 거르지 않은 채 적음. (3) 선형 검사의 STALE/LIVE 를 판정처럼 적음. (4) `__common` 행을 `__bss` 처럼 읽히게 적고 한 행을 빠뜨림. (5) `_simulate_unimp` 문장이 모호함. (6) heredoc 출력의 스크립트를 남기지 않음. (7) `check1010codex.py` 의 `_simulate_unimp` 호출 범위를 잘못 잡음(0xf00a9de4 부터; `check1010codex2.py` 에서 §962 범위로 다시 셈). (8) heredoc 을 기록에서 뽑으려던 스크립트가 첫 일치에서 멈춤(파일을 쓰지 않았고 원래 출력은 그대로; 코드를 직접 파일로 씀).

### 1010.5 결과(2026-12-18)
- 나눔 조사를 마쳤습니다(읽기 전용). 07·10_tools·앞 기록은 바꾸지 않았고, 실기 run 은 없었으며, 커밋도 하지 않았습니다. 바뀐 것은 이 절과 DECISIONS 의 D348 한 줄뿐이고, 나머지는 모두 `scratch/p1010/` 에 있습니다.
- 결론(단서): [`_badtrap`, `_simulate_unimp`] 10,436 B 와 trap 자료 후보 [0xf011b360, 0xf011bff8) 3,224 B 는 한 파일(SCCS `trap.c 2.69`)로 보입니다. 꼬리 932 B(`_fix_addr`·0xf00a9fdc·`_check_for_ast`)는 열려 있습니다.
- 검증: 독립 검증기 `scratch/p1010/verify1010.py` 35/35(`_verify1010.out`). 앞 검증기 verify1009 는 50/51 이며, BAD 는 예측한 대로 "DECISIONS: D347 이 마지막 줄" 하나입니다(`_verify1009-post.out`, 예측 `_verify1009-prediction.txt`).
- 다음(사용자 결정): §1010.2 의 T1/T2 바이트 탐침(§1011), 또는 §1006 의 다른 후보(C 키보드, pmap 행, `_fpu_simulator`). §1009–§1010 커밋도 사용자 결정입니다.

## 1011. M4-SPARC-81 — D349: trap/syscall 조각 1 의 바이트 탐침, 꼴 T1·T2(2026-12-18; 컴파일만, 07 불변; §1004·§1007 꼴)

### 1011.1 사실(python; `scratch/p1011/dis1011.py` → `_dis.out`(dis1007.py 에서 범위·글 표시만 바꿈, 차이 `dis1011-vs-1007.diff`), `facts1011.py` → `_facts.out`, `gen1011.py` → `_gen.out`(gen1004.py 에서 구간만 바꿈, 차이 `gen1011-vs-1004.diff`), 절 조사 `_secs.out`, 셈 `_calc.out`; 원본 `03_original/sparc/binaries/mach_kernel`)
- **텍스트**: §1010 의 조각, [0xf00a7620, 0xf00aa288) 11,368 B(2,842 낱말), 항목 21. 몸 **H** = `_badtrap`..`_simulate_unimp` 18 항목 10,436 B(2,609 낱말, [0xf00a7620, 0xf00a9ee4)), 몸 **T** = `_fix_addr`·이름 없음 0xf00a9fdc·`_check_for_ast` 3 항목 932 B(233 낱말).
  - 이름 없는 셋(0xf00a96f0 108 B, 0xf00a975c 72 B, 0xf00a9fdc 132 B)은 파일 정적 함수로 둡니다(가칭 이름).
  - 프레임(`save %sp,-N,%sp`): 104 가 9 항목, 112 가 5, 120 이 4, 128 이 1(`_showregs`), 136 이 2(`_syscall`·`_do_unaligned`).
  - **텍스트 안 점프 표**: `_get_faulttype` +48 부터 6 낱말, `_simulate_unimp` +248 부터 22 낱말(절대 주소, switch). 객체에서는 `__text` 의 지역 재배치가 됩니다.
  - 부름: `_printf`·`_panic`·`_showregs`·`_badtrap`·`_vm_fault`·`_copyin`·`_copyout`·`_fuword`·`_fubyte`·`_suword`·`_issig`·`_psig`·`_thread_block_with_continuation`·`_thread_halt_self`·`_exception`·`_addupc`·`.div`·`__ip_*` 여덟 등(`_facts.out`). `_spl7` 과 `_splaudio`, `_spln` 과 `_splx` 는 같은 주소라 바이트로 이름을 가리지 못합니다.
- **자료**(H 만; T 는 trap 자료를 쓰지 않음, §1010): [0xf011b360, 0xf011bff8) 3,224 B, 외부 정의 11(`_trap_type` 28, `_tudebug` 1192 … `_beval` 1220, `_dev_null` 2908, `_sizestr` 2912; `_gen.out`), 포인터 낱말 48(`_trap_type` 44 + `_sizestr` 4), 글 시작 128(두 자 이상 규칙), 마지막 글은 3,222 에서 끝나고 끝 0 둘. 이름 없는 0 초기값 낱말 0xf011bc7c(오프셋 2332, `_traceback`).
- **절 꼴**(`_secs.out`, m3p1009-cc 객체 279): `__text` 절 하나만 가진 객체가 71 입니다(자료 없는 파일의 선례; `__data` 가 없어도 `__const`·`__cstring`·`__bss` 를 가진 객체도 있음). 그래서 T 만의 단위는 `__text` 하나를 **관문으로** 요구하고, H 가 든 단위는 `__text`·`__data` 둘을 요구합니다.
- **텍스트 점프 표 재배치 선례**: m3p1009-cc 의 `ipc_sched.o` 는 `__text` 에 지역(extern 아님)·절 1(`__text`)·4 바이트·pcrel 아님인 VANILLA 재배치 30 개를 가집니다(`_jt_precedent.out`).
- **컴파일 줄**: SPARC 줄은 G1X x86 줄의 `-O3` 을 `-O2` 로 바꾸고 `-fwritable-strings`·`-traditional-cpp`·`-g`·`-fno-omit-frame-pointer` 를 가지며 `-W` 깃발은 없습니다(`m4p1007-sparc-p06.cmd` 셋째 줄).
- **바탕**: 스테이지 `08_build/runs/tools/m3p1009-stage`(931 파일, manifest 3229f6c6, `plan` 1009), 지문 `08_build/artifacts/m3p1009/tools-post.txt`(999e6571), 고정 기록 `m4-sparc-pc-adopt-20261218.json`(7b00f287; `inputs` 에 그 manifest 가 있음).
- **참조 글**: SPARC trap.c 는 어느 나무에도 없습니다(§1010). 07 i386 `trap.c` 의 `unix_syscall_return`·`check_for_ast` 는 이름·차례가 같은 후보이나 SPARC 바이트와 다른 아키텍처의 글이므로, 몸은 원본 바이트에서 씁니다(D024·D237).
- **앞 검증기**(D246): verify1010 은 D349 를 적은 지금 34/35 입니다(BAD 는 "D348 이 마지막" 하나, `_verify1010-now.out`). 새 도구 파일이 들어가면 git 검사도 깨지므로 끝난 뒤 **33/35** 를 예측합니다.

### 1011.2 방법
1. **새 도구** `10_tools/reconstruction/m4_sparc_trm.py`(+ 시험 `test_m4_sparc_trm.py`): `m4_sparc_fsm.py` 를 옮겨 바꿉니다(앞 도구는 바꾸지 않음). 바꿀 곳:
   - 몸 `H`(18 함수, 지역 2: 가칭 이름, 자료 3,224 B·길이 3,222–3,224 허용)와 `T`(3 함수, 지역 1, **자료 없음**). 단위 `trap`(H+T)·`traph`(H)·`trapt`(T), 꼴 `T1 = [trap]`, `T2 = [traph, trapt]`.
   - `spec`: 자료가 있는 몸만 골라 이어짐·안쪽 몸 길이 단정을 하고, 길이 아래 끝은 자료가 있는 마지막 몸(언제나 H)에 적용합니다(3,222–3,224). 자료가 없는 단위는 `data=None`.
   - `gates`: 자료 없는 단위는 절이 `__text` 하나(정규, 크기 맞음)이고, 외부·지역 자료 정의 0, 자료 절·자료 재배치 없음; 맞춤 핀은 텍스트만. `data_size=None`·`local_data=[]` 는 진단으로 둡니다. 그 밖의 관문(지역 이름이 이미지 이름이 아님, 외부→지역 재배치 없음, 대상이 절 안, 맞춤, 기타 기호는 외부 미정의 또는 원본 이름의 COMMON, 이름 하나씩)은 fsm 그대로.
   - **점프 표 관문(새)**: H 가 든 단위는 원본 점프 표 28 자리(`_get_faulttype` +48 부터 6, `_simulate_unimp` +248 부터 22; 객체 안 오프셋은 함수 자리에서 셈) 마다 `__text` 재배치가 정확히 하나 있고, 그것이 4 바이트·pcrel 아님·지역 VANILLA 로 `__text` 절을 가리켜야 합니다(흩어진 꼴은 대상이 `__text` 안일 때만 허용). 빠짐·겹침·다른 꼴·다른 대상을 기록합니다. 값은 L1 이 맞춥니다. L1 과 다른 관문은 재배치가 없어도 바이트만 맞으면 지나갈 수 있어 이 관문을 더합니다.
   - `data_check`·`want_places`·`compare_unit`: 자료 없는 단위는 `db is None` 실패보다 먼저 갈라 `ok` 참·길이 None 으로 두고, 놓음은 `__TEXT,__text` 만, 원본 자료 읽기와 자료 차이 진단은 건너뜁니다. 그런 단위가 `__data` 를 내면 절 관문에서 떨어집니다. H 가 든 단위에서 자료 절이 없으면 실패입니다.
   - `original_ok`: 새로 씁니다 — 21 항목 자리·크기, 이름 없는 셋에 기호 없음, [T0, T1) 안 기호 = 이름 있는 18, 모두 외부; 왼쪽 `_initrootnet` 이 T0 에서 끝남(크기는 §962 기록에서), 오른쪽 `_pagemove` = T1; 자료 [D0, D1) 안 기호 = 11 정의, D0 = SCCS 글 시작, D1 = sendsig 글("sendsig:") 시작이고 sendsig 반영 기록의 놓음과 같음; 포인터 낱말 = 48 자리, 대상 모두 H 자료 안; 글 시작 128; 끝 0 둘.
   - 바탕·지문·고정 기록·이름(`m4p1011-…`, `P1011…`, `scratch/p1011/…`)·명령 머리글·기록 칸(plan 1011, D349)·`limits` 를 바꿉니다. `REC` 고정은 pc-adopt 기록, manifest `plan` 단정은 1009.
   - 시험은 fsm 시험을 옮겨 trap 에 맞는 가짜 객체로 씁니다. 자료 없는 단위가 지나는 시험과 남는 절이 있으면 떨어지는 시험, 점프 표 관문의 빠짐·겹침·꼴 시험, 명령 수(RUN 여섯·EXPECT 셋), 놓음, 상한 20 을 더합니다.
2. **글**: `scratch/p1011/iter/pNN/parts/{head.c, H.body, T.body}`. `head.c` 는 형·`extern` 선언만(자료·코드를 내지 않음). 정적 함수의 원형·정의, 초기값 있는 자료, 잠정 정의(COMMON)는 그것을 가진 몸에 둡니다(머리에 H 만의 정적 원형을 두면 T 단위에 정의 없는 선언이 남음). 단위 셋은 머리 + 몸을 바이트째 붙이며, 글은 LF 줄끝만 씁니다(CR 없음; 도구는 읽을 때 줄끝을 바꾸지 않게 `newline=''` 로 읽음). 머리 주석에 "탐침용, 이름 가칭" 을 적습니다. 경고 한 줄도 stderr 를 비우지 못하게 하여 지지를 막습니다.
   - C89, GCC 2.7(07 SPARC 단위와 같은 줄). 원본에 없는 기능은 더하지 않습니다. 구조체·필드 이름은 가칭입니다.
   - 같은 주소 두 이름(`_spl7`/`_splaudio`, `_spln`/`_splx`, `_blkclr`/`_bzero` 꼴)은 한쪽을 골라 쓰고 기록합니다.
3. **되풀이**: 스테이지 `m4p1011-pNN-stage` = `m3p1009-stage` + 3(934 파일), 명령 여섯(`-M`·컴파일 × 3), EXPECT 셋, 실기 `scratch/p1011/run1011.sh NN`(run1007.sh 꼴; LOCK·gnfsd 검사, 지문 앞뒤 같고 = m3p1009 post). 비교 `compare NN OUT` 줄마다 `iter.tsv`.
   - 한 되풀이에서는 글만 고칩니다. 도구를 고쳐야 하면 멈추고 계획에 적은 뒤 다시 시험합니다.
   - **상한 20**(p01–p20 은 컴파일 run 수; 확인 비교 두 번은 같은 산출물을 다시 비교하므로 세지 않음). p01 은 멈춤 자리가 아니며 결과를 `iter.tsv` 에 적고 이어 갑니다. 점수는 꼴마다(T1 = `trap` 의 MATCH 함수 수, T2 = `traph`+`trapt` 의 MATCH 함수 수, 둘 다 21 이 끝)로 셉니다. 멈춤 자리: (b) 유효한 run 세 번 잇달아 두 꼴의 점수가 모두 늘지 않을 때(실기·수집 실패로 무효인 run 은 상한에는 세고 잇달음에는 세지 않음), (c) 지연 슬롯 꼴처럼 글 차례로 움직이지 않는 차이가 남아 RTL 덤프 진단(§1008 꼴)이 필요할 때 — 그때 멈추고 여쭙니다. 한 꼴이 먼저 지지되어도 다른 꼴은 상한·멈춤 자리까지 이어 가며, 상한에 이르면 꼴마다 가장 가까운 되풀이를 보고합니다.
   - 지지되면 비교를 두 번 더 돌려 바이트째 같음을 보고 기록 `09_validation/reconstruction/m4-sparc-trm-1011-YYYYMMDD.json` 을 남깁니다. 한 꼴의 지지는 그 꼴의 글이 바이트를 낼 수 있다는 것뿐이고, 다른 꼴은 "시도한 글로는 지지 안 됨" 으로 적습니다. T1·T2 가 둘 다 지지되면 바이트로는 나눔을 정하지 못한다고 적습니다(§995 처지). COMMON 의 주인, 정적 연결, 원래 파일 이름, 링크·부팅은 열린 채입니다.
4. **검증**: 독립 검증기 `scratch/p1011/verify1011.py`. §1008 에서 verify1007 구실을 verify1008 이 겸했으므로(verify1007 은 없음) `scratch/p1008/verify1008.py` 의 Mach-O 읽기·재배치 평가(절대 VANILLA 셈 포함)를 옮기고, 두 절을 가정하는 객체 검사는 자료 없는 단위에 맞게 바꿉니다. 프로젝트 도구는 쓰지 않습니다. 앞 검증기 verify1010 은 33/35 예측.
5. **결과**: 1011.5 에 적고 HANDOFF·기억을 갱신합니다. 07 반영·커밋은 사용자 결정입니다.

### 1011.3 하지 않는 것
- 07·`stage_sparc.py`·앞 도구·앞 기록은 바꾸지 않습니다. 링크·부팅·커밋은 하지 않습니다.
- SunOS·Linux 글은 보지 않습니다(D237·D055). 참조 trap.c 는 이름·차례 비교에만 씁니다.
- `_trap_type` 뒤 0 낱말(0xf011b42c)은 첫 글에서 글 맞춤으로 보는 배치 가설이며 따로 만들지 않습니다. 맞더라도 맞춤과 NULL 끝 항목 둘 다 설명으로 남습니다.
- 조각 밖(`_initrootnet`·`_pagemove`·sendsig·unix_startup)은 경계 점검과 `_sysent+4` → `_indir` 사실 말고는 다루지 않습니다.

### 1011.4 codex 교차검토(읽기 전용, 2026-12-18, gpt-6.2-sol·medium, 1011.1–1011.3 코딩 전; 회신은 입력일 뿐이며 주장마다 다시 열거나 다시 셈)
| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 1. 텍스트 경계·항목·프레임 수가 맞음 | 프레임 수 python 다시 셈 `[('104', 9), ('112', 5), ('120', 4), ('128', 1), ('136', 2)]`, `_calc.out` | ✅ 바꿀 것 없음 |
| 2. 점프 표 두 자리·길이, 같은 주소 이름 쌍이 맞음 | `_dis.out` `_get_faulttype` +48–+68, `_simulate_unimp` +248–+332; `(332-248)//4+1 = 22` | ✅ 바꿀 것 없음 |
| 3. 자료 수치가 맞음(0xf011bc7c = 오프셋 2332) | `_gen.out`; §1010 verify1010 3 절 | ✅ 바꿀 것 없음 |
| 4a. 절 조사의 객체 수는 286 이 아니라 279 | python 합 `142+71+…+1 = 279`, `ls …/out/*.o \| wc -l` = 279 | ✅ 계획 고침(제 잘못: 셈하지 않고 적음) |
| 4b. verify1010 은 지금 34/35, 새 도구 뒤 33/35 | `_verify1010-now.out` 34/35(BAD: D348 마지막) | ✅ 계획 고침 |
| 4c. `__text` 하나만인 71 은 선례이고 trapt 꼴은 관문으로 적을 것 | `_secs.out`(`__const`·`__cstring`·`__bss` 만 가진 객체도 있음) | ✅ 계획 고침 |
| 5. fsm 의 자료 가정 자리(`spec` 102–103, `gates` 167–170·181–196, `data_check`, `want_places`, `compare_unit` 512–526)를 모두 바꿀 것 | fsm 100–110·165–171·512–526 줄을 열어 봄(`assert all(d['dmin'] == d['orig'] …)`, `want = [('__TEXT','__text'),('__DATA','__data')]`, `orig = O.img.read(s['data']['addr'], …)`) | ✅ 계획 고침(1011.2-1 에 항목으로) |
| 6. 단위·명령 수는 fsm 이 이미 일반화함; 이름·고정·머리글·실기 스크립트 범위(01–15)를 바꿀 것 | fsm `commands_from` 은 `for u in UNITS`(139–158 근처) | ✅ 받음(run1011.sh 범위 01–20) |
| 7. L1·`reloc_targets` 는 `__text` VANILLA 를 다루나, 재배치 없이 바이트만 맞는 경우를 막는 자리 관문이 없음 | `m4_sparc_fbm.py` 141–173 `reloc_targets`(지역·흩어진 대상만 봄); `_jt_precedent.out` | ✅ 계획 고침(점프 표 관문 28 자리) |
| 8. 컴파일 줄에 `-W` 없음, `-O2`; 머리에 정적 원형 두지 말 것; `unit_text` 는 줄끝 번역 | `m4p1007-sparc-p06.cmd` 셋째 줄(`-O2`, `-W` 없음); fsm `unit_text` `open(..., encoding='latin1')`(newline 기본) | ✅ 계획 고침(LF·`newline=''`·원형 자리) |
| 9. 0 낱말은 가설, 경계 점검은 허용, 한 꼴 지지의 뜻, 검증기 씨앗은 verify1008, 멈춤 셈 규칙 | `ls scratch/p1007/verify1007.py` 없음, `scratch/p1008/verify1008.py` 있음 | ✅ 계획 고침(제 잘못: 없는 verify1007 을 씨앗으로 적음) |
- 내 실수: (1) 절 조사 객체 수 286 을 셈하지 않고 적음(279). (2) 검증기 씨앗을 없는 verify1007 로 적음. (3) 점프 표 재배치를 L1 에만 맡겨 재배치 없는 바이트 일치를 막지 못하게 적음. 셋 다 고쳤습니다.

### 1011.5 중간 결과(2026-12-18; p05 에서 멈춤 자리 (c), 사용자 답 "1" = D350 → §1012)
내 오류(먼저):
1. 1011.1 의 점프 표를 둘(28 낱말)로 적었습니다. p01 비교 뒤 조각 안을 가리키는 낱말을 모두 훑으니 `_unix_syscall_return` +76 부터 18 낱말이 하나 더 있어 셋, 46 낱말이었습니다. 관문을 약하게 했을 뿐 결과를 틀리게 하지는 않았습니다(그 낱말은 L1 함수 비교에서 따로 맞춤). 백업(`scratch/p1011/m4_sparc_trm.py.before-jt3`, 시험도 같은 꼴) 뒤 `JT` 와 시험의 기대값을 고쳤고(도구 e380ce46 → 1230a0fa), 시험은 11 OK 입니다. p01 비교는 고친 도구로 다시 했습니다(옛 도구의 것은 `compare-jt2.*`).
2. p02 에서 소스의 가칭 이름을 `p1011_ua_*` 로 써서 정의 관문이 `UNNAMED`(`_ua_getreg`·`_ua_putreg`·`_fa_getreg`)와 맞지 않았습니다. p03 에서 이름을 바꿨습니다(바꾼 수 7·4·4 를 단정).
3. 함수 길이를 처음에 `image_range`(객체 쪽 길이)에서 읽었습니다. BODY 표에 맞대어 python 으로 다시 셈했습니다(p01: `_user_trap` -4, `_kernel_trap` -8, `_fix_addr` +12).
4. 1011.1 에서 verify1010 이 끝난 뒤 33/35 라고 예측했으나, 지금은 **32/35** 입니다. 셋째 BAD "plan 1010 text" 는 검사가 §1010 머리부터 **계획 끝까지**를 잘라 codex 표 줄(`| 숫자. `)을 세기 때문입니다. §1011 의 표 줄이 더해져 18 이 됩니다(python: §1010 안만 세면 10, `scratch/p1012/_verify1010-pre1012.out`).

- **되풀이**(`scratch/p1011/iter.tsv`, run `m4p1011-sparc-p01`–`p05`, 상한 20 가운데 5; 비교 기록 `iter/pNN/compare.json`: p01 5139ae57, p02 b7e58c9c, p03 2ec0f1fc, p04 51a4ea77, p05 5870b3ff):

  | 되풀이 | 상태 | trap 텍스트 | `__data` | T1 | T2 |
  |---|---|---|---|---|---|
  | p01 | 관문(셋 모두) | 11,368 | 3,214 | 2/21 | 0/21 |
  | p02 | 관문(셋 모두) | 11,380 | 3,222 | 16/21 | 16/21 |
  | p03 | traph 지지 안 됨, trap·trapt 관문 | 11,372 | 3,222 | 16/21 | 16/21 |
  | p04 | 셋 모두 지지 안 됨(관문 통과) | 11,368 | 3,222 | 19/21 | 19/21 |
  | p05 | p04 와 같음 | 11,368 | 3,222 | 19/21 | 19/21 |

- p04 부터 세 단위 모두 관문을 지나고 `__data` 도 맞습니다(3,222 B, 허용 3,222–3,224).
  - p01 자료가 8 B 밀린 까닭은 오프셋 1960 의 빈 글(`""`)이었습니다.
  - 오프셋 1224 의 "BAD TRAP" 은 `H_STRS` 에 없습니다. 앞 바이트가 `_beval` 의 값 4 라서 "NUL 뒤에서 시작" 조건에 걸리지 않기 때문입니다. 자료 비교는 바이트로 하므로 판정에는 영향이 없습니다.
- **남은 차이**(p05; 세 단위에서 같은 낱말):
  - `_fix_addr`(248 B) 함수 안 172·176·184 의 세 낱말: 우리 `sll %l0,19,%o0`·`ld [%fp-12],%o1`·`sra %o0,19,%o0`, 원본 `sll %l0,19,%o1`·`ld [%fp-12],%o0`·`sra %o1,19,%o1`. 두 갈래가 함께 쓰는 236 의 `add %o1,%o0,%i0` 는 같습니다. 즉치값과 `rs1val` 이 `%o1`·`%o0` 을 서로 바꿔 가집니다.
  - `_simulate_unimp`(672 B) 함수 안 156·164 의 두 낱말: 우리 `sll %l1,19,%o0`·`sra %o0,19,%o2`, 원본 `%o1` 입니다(앞 `be ->168` 의 지연 칸은 둘 다 `ld [%fp-20],%l0`).
- **배운 컴파일러 동작**(글 → 바이트, 이 컴파일러에서 관찰한 것):
  - if/else 두 갈래가 모두 `return` 이면 then 갈래가 뒤에 놓입니다.
  - `(x-1)+ps` 는 `x+(ps-1)` 로 다시 묶입니다. `(u_int)(x) + (page_size - 1)` 은 원본과 같은 `(x + -1) + ps` 를 냅니다.
  - 같은 갈래로 가는 case 값들은 범위로 묶입니다. -1 에 따로 갈래를 주니 원본의 비교 나무가 나왔습니다.
  - 고리 밖으로 나가는 오류 블록은 앞에 조건 분기가 하나일 때만 고리 앞으로 옮겨지고, 두 오류 블록은 꼬리 합치기로 하나가 됩니다.
  - 꼬리 합치기는 갈래 끝을 떨어지는 쪽으로 모읍니다(`_do_unaligned` 의 끝 `return (1)` 하나, `_simulate_unimp` 의 형식 3 블록과 끝 `return SIMU_ILLEGAL`, `_kernel_trap` 의 `vm_fault` 두 호출).
- **시도했으나 바이트가 그대로인 꼴**: `_simulate_unimp` 의 `(int)(inst<<19)>>19`·`((int)inst<<19)>>19`·`(int)((inst&0x1fff)<<19)>>19`, `_fix_addr` 의 덧셈 피연산자 차례. 남은 차이는 글 차례가 아니라 레지스터 배정에서 생기는 것으로 보여(추정) 멈춤 자리 (c) 에서 멈추고 여쭈었습니다.
- 07·`stage_sparc.py` 는 바뀌지 않았습니다. 기록 `m4-sparc-trm-1011-*.json` 과 독립 검증은 §1012 끝에서 합니다(1012.2 의 8).

## 1012. M4-SPARC-82 — D350: trap p05 의 RTL 덤프 진단, `_fix_addr`·`_simulate_unimp` 즉치 블록의 레지스터 배정(코딩 전 계획, 2026-12-18; 07 불변, 실기는 컴파일만; §1008 꼴)

### 1012.1 사실(python; `scratch/p1012/facts1012.py` → `_facts.out`)
- **p05**(§1011 의 가장 가까운 되풀이):
  - 스테이지 `08_build/runs/tools/m4p1011-p05-stage`(manifest aaa0fc73, `m4_sparc_trm.stage_check('05')` 통과, 934 파일).
  - 명령 파일 `m4p1011-sparc-p05.cmd`(9462b0a0): RUN 여섯(`-M` 39 낱말, 컴파일 41 낱말 × 3), EXPECT 셋.
  - trap 컴파일 줄(둘째 RUN)은 `-Isrc/…` 11 개, `-imacros` 1 개, `-g` 1 개이고 `-d…` 깃발은 없습니다. `-c src/src/machdep/sparc/trap.c`, `-o stage/P1011p05__TR__trap.o` 입니다.
  - 글 `scratch/p1011/iter/p05/trap.c`(d7a98c13, 33,311 B) = 스테이지의 것. 객체 `P1011p05__TR__trap.o` 2188065d(traph 52031d05, trapt cea25662).
- **남은 차이**(1011.5)는 trap 객체에서 `_simulate_unimp`(객체 9764–10436) 156·164, `_fix_addr`(10436–10684) 172·176·184 입니다. traph 의 `_simulate_unimp`, trapt 의 `_fix_addr` 도 같은 낱말이 같은 값으로 다릅니다. 그래서 두 함수를 함께 가진 trap 단위 하나만 덤프합니다.
- **`__FILE__`·`__LINE__`**: p05 trap 의 `-M` 출력 파일 125 개 가운데 `kern/assert.h` 만 둘을 쓰고, trap.c 는 `assert` 를 쓰지 않습니다. 그래서 탐침 경로에서 컴파일해도 자료는 바뀌지 않을 것으로 보며, 이는 변형 판정의 자료 검사로 다시 확인합니다.
- **덤프 방법 선례**: §1008 `m4_sparc_pcd.py`(49bc4183)의 `func_slice`·`records`·`body_of`(순수 함수, 시험됨)와 `m4_sparc_ckd.py`(43e6ae3d)의 `DFLAGS` 13 개·`PASSES` 13 개.
- **실기**: 지문 기준 `08_build/artifacts/m3p1009/tools-post.txt`(999e6571). `08_build/runs/REGISTRY`(5,380 줄)에 `m4p1012` 로 시작하는 ID 와 `m4p1011-sparc-p06` 이 없고, run `m4p1012-d01`·`-v01`·`-v02` 의 디렉터리·명령 파일, p06 의 스테이지·run 도 없습니다. LOCK 도 없습니다. 도구는 run 마다 다시 확인하고 겹치면 멈춥니다.
- **앞 검증기 기준점**(D246): verify1011 은 아직 없습니다(§1011 이 지지 전에 멈춤). verify1010 은 지금 **32/35** 입니다(`scratch/p1012/_verify1010-pre1012.out`). BAD 셋은 "D348 이 마지막 줄", "plan 1010 text"(1011.5 의 4), git(§1009 이후 새 파일) 입니다.

### 1012.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_trd.py` + 시험 `test_m4_sparc_trd.py`; 앞 도구는 import 해 쓰기만)
1. **덤프 run `m4p1012-d01`**:
   - 스테이지는 `m4p1011-p05-stage` 그대로입니다(`trm.stage_check('05')`).
   - p05 의 trap 컴파일 줄을 python 으로 바꿔 `RUNIN stage/d01 …` 한 줄을 만듭니다(§1008 `dump_line` 꼴, 경로만 trap): `-imacros` 인수·`-Isrc/…` 11 개·`-c` 인수에 `@R/`, `-g` 앞에 덤프 깃발 13 개, `-o @R/stage/d01/trap.o`. 바뀐 낱말 수(imacros 1·c 1·o 1·I 11)와 나머지 낱말이 그대로임을 단정합니다. EXPECT 는 `d01/trap.o` 하나입니다. 명령 글은 쓰기 전에 `kr_run.parse_cmdfile` 로 통과를 봅니다.
   - 실기 스크립트 `scratch/p1012/run1012.sh d01|v01|v02` 는 `run1008.sh` 꼴입니다(LOCK·gnfsd 검사, 앞 지문 = m3p1009 post, `kr_run` prepare/launch/wait/collect, `collect` 가 실패해도 뒤 지문을 먼저 받은 뒤 실패로 끝남, 뒤 지문 = 앞).
2. **덤프가 p05 의 코드를 그리는지 확인**(`trd.py equiv`): d01 객체와 p05 trap 객체의 절(이름·크기·주소·정렬·깃발·바이트)·재배치 전부·비디버그 기호가 같아야 합니다(`ckd.obj_view(...)[0]`). stab 은 차례·값까지 맞대고, 다른 것이 소스 경로뿐인지 봅니다. 덤프 파일이 정확히 `d01/trap.c.<패스>` 13 개인지, stderr 가 비었는지, 그 밖의 파일이 없는지 봅니다. 하나라도 어긋나면 덤프 해석과 변형 run 을 멈춥니다.
3. **덤프 읽기**(`trd.py dumps d01 OUT`, 출력 `scratch/p1012/dumps-d01.out`):
   - 함수 `fix_addr`·`simulate_unimp` 마다, 패스마다 `pcd.func_slice` 로 자르고 `pcd.records` 로 insn·jump_insn·call_insn 기록을 차례대로 적습니다(`sequence` 는 풀어 적음). `.lreg`·`.greg` 에서는 `;; Register dispositions`·`;; Hard regs used` 줄과 배정 줄을 적습니다.
   - 찾을 것(`fix_addr`): (가) `inst` 의 19 왼쪽 밀기, (나) 19 산술 오른쪽 밀기, (다) `rs1val`(프레임 -12) 읽기, (라) 즉치 갈래의 더하기, (마) 다른 갈래의 `rs1val + rs2val` 더하기와 두 더하기가 하나가 되는 자리(`.jump2`·`.dbr`).
   - 찾을 것(`simulate_unimp`): (가) 19 왼쪽 밀기, (나) `rs2` 로 가는 오른쪽 밀기, (다) `val`(프레임 -20) 을 `rs1` 로 읽기, (라) 그 블록 앞뒤 분기.
   - 각 연산의 의사 레지스터 번호, `.sched`(첫째 스케줄) 뒤 차례, `.lreg` 와 `.greg` 에서 그 의사 레지스터가 받은 하드 레지스터와 어느 패스에서 받았는지, 그 자리에서 살아 있는 다른 값(메모 `REG_DEAD`·`REG_UNUSED`)을 표로 남깁니다.
   - 레지스터 줄은 §1008 의 거르개(`;; Register dispositions`·`;; Hard regs used`·숫자로 시작하는 배정 줄)로는 모자랍니다. `.lreg` 의 `;; Register N in M.` 줄은 `;;` 로 시작해 빠집니다(`m4p1008-d01` 의 `pcb.c.lreg` 556–566 줄). 그래서 `.lreg` 의 `;; Register N in M.` 줄과 `.greg` 의 `;; N regs to allocate`·`;; N conflicts`·`;; N preferences`·배정·`;; Hard regs used` 줄을 모두 적습니다.
   - 두 함수의 기록은 자르지 않고 온전히 적습니다(§1008 은 260 자에서 자름; 메모가 뒤에 붙음).
   - insn·의사 레지스터 번호는 함수마다 새로 시작하고 패스 사이에서 바뀔 수 있으므로, 번호만이 아니라 피연산자(밀기 수 19, 프레임 -12·-20)와 흐름으로 맞춥니다.
   - 덤프 글에서 읽은 사실만 적습니다. 컴파일러 내부의 이유는 "추정" 으로 표시합니다. `.lreg`·`.greg` 가 없거나 (가)–(다)를 찾지 못하면 변형 run 없이 멈추고 여쭙니다.
4. **변형 run `m4p1012-v01`**(덤프를 읽은 뒤):
   - 3 의 결과로 세운 변형을 한 run 에 최대 8 개 넣습니다. 돌리기 전에 `scratch/p1012/iter.tsv` 에 이름·SHA·의도를 적습니다.
   - 각 변형은 p05 `trap.c` 에서 `simulate_unimp`·`fix_addr` 두 함수 안의 줄만 바꾼 글입니다. p05 에서 두 함수는 1286–1369 줄(`int` / `simulate_unimp(rp)` … `}`)과 1376–1413 줄(`int` / `fix_addr(rp)` … `}`)입니다. 도구는 이 닻(`int` 줄과 바로 다음 이름 줄, 닫는 `}`)을 찾아 앞부분, 두 함수 사이(1370–1375 줄), 뒷부분이 바이트째 같은지 봅니다.
   - 적어도 한 함수는 실제로 바뀌어야 합니다. 표시 `/* plan 1012 vNN */` 은 내용이 바뀐 첫 함수의 `int` 줄 바로 위에 한 번만 둡니다. 바뀐 diff 줄(함수마다 더한 줄 + 뺀 줄을 더하고, 표시 한 줄을 더함, diff 머리 줄 제외)은 12 줄 이하입니다. 표시는 줄 번호만 밉니다(stab·RTL 줄 메모).
   - 스테이지 `08_build/runs/tools/m4p1012-v01-stage` = `m4p1011-p05-stage` 의 파일 전부 + 새 파일 `src/m4probe1012/vNN/trap.c`. 나무 전체를 걸어 바탕과 같음과 더한 수 = 변형 수를 단정합니다.
   - 명령은 변형마다 `RUNIN stage/vNN` 한 줄(1 과 같은 꼴, `-c @R/src/src/m4probe1012/vNN/trap.c`)이고 EXPECT 는 `vNN/trap.o` 입니다. 덤프도 함께 받습니다.
5. **판정**(`trd.py compare RUN OUT.json`, 두 번 돌려 바이트째 같음):
   - run 무결성은 §1008 꼴로 봅니다(DONE, 입력, 스테이지 = 입력, 도구, prepare, 명령, 상태 0, 지문). 전역 검사는 `trm.cmd_compare` 와 같게 이미지 SHA·`trm.original_ok`·고정 기록(`REC1009`) 핀을 함께 봅니다.
   - 객체마다 `obj_symbols` 와 `FBM.reloc_targets` 를 `trm.compare_unit` 과 같은 꼴로 만들어 `gates` 에 넘깁니다.
   - 변형 객체마다 `m4_sparc_trm` 의 `gates`(점프 표 46 자리 포함)·`want_places`·`data_check`·`judge` 를 `unit='trap'` 으로 그대로 부르고, L1 비교는 `trm.compare_unit` 과 같은 꼴(텍스트만 기호로 주고 `__data` 핀)로 씁니다. `compare_unit` 은 pNN 경로와 `-M`·컴파일 짝 로그 번호에 묶여 있어 부르지 않습니다. 이 네 함수가 이름·경로·nn 을 보지 않는지는 코딩 전에 줄을 열어 확인합니다.
   - 변형 run 에는 `-M` 줄이 없으므로 `judge` 의 `dep_ok` 는 참으로 두고, 그 변형의 컴파일 상태 0·객체 있음·stderr 빈 것을 따로 요구합니다.
   - `supported` 는 "글 일치 후보" 로만 적습니다(탐침 경로이고 T1 단위만 컴파일).
   - 진단으로 함수별 다른 바이트 수와 두 함수의 다른 낱말 자리를 적습니다.
6. **제자리 탐침**(후보가 있을 때): 후보 가운데 p05 에서 가장 적게 바꾼 것(diff 줄 수가 같으면 번호가 작은 것) 하나의 함수를 §1011 되풀이 p06 의 몸(`simulate_unimp` 는 `H.body`, `fix_addr` 는 `T.body`)으로 옮깁니다(머리와 다른 몸은 p05 그대로, 표시 주석은 넣지 않음). 그 뒤 §1011.2 그대로 trm 도구로 `stage 06`·`cmd 06`·`run1011.sh 06`·`compare 06` 을 돌려 세 단위를 모두 판정합니다. p06 은 §1011 의 상한(20)에 셉니다. 멈춤 셈(b)은 꼴마다(T1·T2) 따로 적습니다. p05 가 늘지 않은 첫째이므로, 유효한 p06 이 두 꼴 모두 늘지 않으면 둘째입니다. 실기·수집 실패로 무효인 p06 은 상한에는 세고 잇달음에는 세지 않습니다. 지지되면 비교를 두 번 더 돌려 바이트째 같음을 봅니다. trm 도구는 바꾸지 않습니다.
7. **멈춤 규칙**:
   - 변형 run 은 이 절에서 둘(`v01`, 필요하면 `v02`)까지입니다. v02 는 v01 결과를 본 뒤에만 세웁니다.
   - 변형 하나가 컴파일에 실패해 run 이 거둬지지 않으면 로그를 증거로 남기고, 그 변형을 빼고 다음 run 번호로 다시 돌립니다(둘 한도 안).
   - 둘 다 맞지 않거나 p06 이 지지되지 않으면, 덤프 사실·시험한 꼴·남은 차이를 적고 사용자께 다음을 여쭙니다(예: 공개 GCC 2.7.2 `local-alloc.c`·`global.c` 열람, 남은 6 B 를 열린 차이로 두고 §1011 마감). p06 이 지지되지 않으면 (b) 에 닿지 않았어도 이 자리에서 멈춥니다(§1011 의 (b) 보다 이른 멈춤).
8. **기록과 검증**:
   - 진단 기록 `09_validation/reconstruction/m4-sparc-trd-1012-YYYYMMDD.json`: d01 같음, 덤프 파일 SHA, 덤프 읽기 출력 SHA, 변형 run 의 두 비교. 멈추거나 run 이 거둬지지 않은 경우에도 남깁니다. `kr_run collect` 는 명령 하나라도 실패하면 run 전체를 거두지 않으므로(`kr_run.py` 328–329 줄), 그때는 `stage/_log/status`·로그·`output.manifest` 의 SHA 와 받은 지문을 담습니다.
   - §1011 기록 `09_validation/reconstruction/m4-sparc-trm-1011-YYYYMMDD.json` 은 §1011 이 끝날 때(지지, 또는 사용자 결정으로 마감) 모든 되풀이의 비교 SHA·점수·`iter.tsv` SHA 를 담아 남깁니다.
   - 독립 검증기 `scratch/p1012/verify1012.py` 는 §1011 의 독립 검증을 겸합니다(따로 verify1011 을 만들지 않음, §1008 꼴). 프로젝트 도구 없이 `scratch/p1008/verify1008.py` 의 Mach-O 읽기와 재배치 평가를 옮겨 다음을 봅니다.
     - d01 의 같음, 덤프 파일 SHA.
     - p05 객체의 텍스트를 원본 자리에서 재배치를 풀어 원본과 맞대어, 다른 낱말이 1011.5 의 다섯 자리뿐인지; `__data` 는 재배치 자리를 빼고 원본과 같은지. p06 이 있으면 그 객체에서 실제로 다른 낱말을 스스로 다시 얻어 비교 기록과 맞대고, 지지된 꼴의 단위에서만 0 을 요구합니다.
     - 조각 안을 가리키는 텍스트 낱말을 자체로 훑어 점프 표가 세 줄 46 낱말인지.
     - 후보 객체(있으면)의 텍스트·`__data` 맞댐.
     - 기록·스테이지·명령·로그·지문·`iter.tsv`·문서·git.
   - 앞 검증기는 D246 대로 verify1010 본문입니다. 예측: **32/35** 이고 BAD 는 지금과 같은 셋입니다(git 줄에 새 파일이 더 보임). `stage_sparc.py` 를 바꾸지 않으므로 회귀는 돌리지 않습니다.
9. **결과·보고**: 1012.5 에 결과를 적고, §1011 이 이어지면 1011.5 에 이어 적습니다. HANDOFF·메모리를 갱신합니다. 07 반영과 커밋은 사용자 결정입니다.

### 1012.3 하지 않는 것
- 07·`stage_sparc.py`·`m4_sparc_trm.py`·`m4_sparc_pcd.py`·`m4_sparc_ckd.py`·앞 기록은 바꾸지 않습니다.
- gcc 원본(`local-alloc.c`·`global.c`·`sched.c`·`config/sparc`)은 받지 않습니다(D350 은 1 만 고름).
- 받아들임, 링크·부팅, 커밋은 하지 않습니다.
- SunOS·Linux 글은 보지 않습니다(D237·D055).

### 1012.4 codex 교차검토(gpt-6.2-sol·medium, 읽기 전용, 2026-12-18, 1011.5–1012.3 코딩 전; 회신은 입력일 뿐이며 주장마다 다시 열거나 다시 셈)
내 오류(먼저): `facts1012.py` 47 줄이 없는 파일 `08_build/runs/REGISTRY.tsv` 를 열어 "no REGISTRY.tsv" 를 찍었습니다. 계획의 "REGISTRY 에 없음" 은 따로 `grep -c m4p1012 08_build/runs/REGISTRY`(0)로 본 것이었으나 사실 스크립트가 근거를 남기지 못했습니다. 백업(`facts1012.py.before-fix1`, `_facts.out.before-fix1`) 뒤 `REGISTRY` 를 읽도록 고쳐 다시 돌렸습니다(`m4p1012` ID 없음, `m4p1011-sparc-p06` 없음, LOCK 없음).

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 1. 1012.1 의 SHA·수·이름이 맞고, 다른 낱말은 함수 안 156·164 와 172·176·184, 바이트 6 | `_facts.out` 1–28 줄(다시 돌린 것) 과 `odis1011.py 05 trap _fix_addr`·`_simulate_unimp` 출력을 열어 봄; p05 비교 요약 `show1011.py 05` 의 바이트 4 + 2 | ✅ 바꿀 것 없음 |
| 2a. `pcd.func_slice`·`records`·`body_of` 는 함수마다 쓸 수 있고, 두 함수는 정적이 아니며 셈 줄은 머리 앞에 섬 | p05 `trap.c` 1286–1287·1376–1377 줄(`int` / 이름 줄, `static` 아님), `m4_sparc_pcd.py` 78–157 줄(`func_slice` 은 84 줄에서 이름이 정확히 하나인지 단정, `records` 108 줄, `body_of` 154 줄) | ✅ 바꿀 것 없음 |
| 2b. §1008 의 레지스터 줄 거르개가 `.lreg` 의 `;; Register N in M.` 줄을 놓침; `.greg` 의 충돌·선호 줄도 받을 것; 기록을 자르지 말 것 | `pcb.c.lreg` 556–566 줄(`;; Register 74 in 8.` 꼴), `pcb.c.greg` 449–463 줄(`;; 3 regs to allocate`, `conflicts`, `preferences`, 배정 줄), `m4_sparc_pcd.py` 285–290 줄(거르개는 `;; Register dispositions`·`;; Hard regs used`·숫자로 시작하는 줄만), 283·285 줄의 `[:260]` | ✅ 계획 고침(1012.2 의 3) |
| 3. `gates`·`data_check`·`judge`·`want_places` 는 경로·nn 을 안 봄; `compare_unit` 의 기호·재배치 대상 입력과 전역 검사(`original_ok` 등)를 옮길 것 | `m4_sparc_trm.py` 161–326 줄(인수는 객체·단위·상태뿐), 531–553 줄(550 `obj_symbols`, 552 `FBM.reloc_targets`), 586–600 줄(이미지 SHA, 598 `original_ok`, 599 `REC1009`) | ✅ 계획 고침(1012.2 의 5) |
| 4. 변형 규칙은 p05 의 1286–1369·1376–1413 줄로 검사 가능; 닻, 사이 글, 적어도 하나 바뀜, 표시 자리, 셈 방법, 같은 수일 때 고르는 규칙을 정할 것 | python 으로 p05 `trap.c` 1286·1287·1369·1370·1376·1377·1413·1414 줄을 찍음(`int`, `simulate_unimp(rp)`, `}`, 빈 줄, `int`, `fix_addr(rp)`, `}`, 빈 줄) | ✅ 계획 고침(1012.2 의 4·6) |
| 5. verify1010 예측 32/35 와 BAD 셋이 맞음 | `_verify1010-pre1012.out` 끝(32/35, BAD 셋), `verify1010.py` 202–213 줄 | ✅ 바꿀 것 없음 |
| 6. 1011.5 의 4: §1010 안은 10, 끝까지는 18 | python 으로 다시 셈(§1010 안 10, `## 1010.` 부터 끝까지 18; 이 절을 쓰기 전 값) | ✅ 바꿀 것 없음(이 절이 더해져 끝까지의 수는 더 늚, 판정은 그대로 BAD) |
| 7a. ID 가 비었음; run 마다 겹침을 다시 볼 것; 명령 글은 파일로 써서 `parse_cmdfile` 로 볼 것 | `REGISTRY` 5374–5380 줄(마지막 `m4p1011-sparc-p05`), 다시 돌린 `_facts.out`, `kr_run.py` 99–103 줄(`parse_cmdfile(path)`) | ✅ 계획 고침(1012.1) |
| 7b. `collect` 는 명령 하나라도 실패하면 run 전체를 거두지 않음; 실패 기록 꼴을 정할 것 | `kr_run.py` 326–348 줄(328–329 줄 `need(rc == '0', …)`) | ✅ 계획 고침(1012.2 의 8) |
| 7c. p06 의 상한·잇달음 셈을 꼴마다, 무효 run 처리, p06 이 지지되지 않으면 이른 멈춤을 분명히; 검증기는 p06 의 실제 차이를 다시 얻을 것 | `DECISIONS.md` 354 줄(D350), `iter.tsv` p04–p05 줄, 계획 1011.2 의 3(멈춤 자리 (b)) | ✅ 계획 고침(1012.2 의 6·7·8) |
- codex 는 부르기만 했고 파일을 바꾸지 않았습니다(읽기 전용). 회신 가운데 시험 파일 쓰기가 막혔다는 말은 codex 쪽 사정이며 이 계획과 상관없습니다.

### 1012.5 결과(2026-12-18; 기록 `09_validation/reconstruction/m4-sparc-trd-1012-20261218.json` 5e195b41; verify1012)
내 오류(먼저): 모두 시험·단정·첫 실행 전에 잡았고, 잘못된 결과가 기록에 들어간 것은 없습니다.
1. `facts1012.py` 의 REGISTRY 파일 이름 잘못(1012.4 머리에 적음).
2. 도구 첫 글의 `word_diffs` 에 뜻 없는 식(`O.img.read(a, 4 * 0 + 0) + …`)을 넣었습니다. 실기 run 전에 지웠습니다.
3. `kr_run` 의 REGISTRY 함수 이름을 짐작해 `hasattr` 로 썼습니다. 줄을 열어 `kr_run.registered()`(176–179 줄)로 바꿨습니다.
4. 시험 하나의 기대값을 거꾸로 적었습니다(9 줄 변형을 거짓으로 기대). 돌리기 전에 고쳤습니다.
5. `iter.tsv` 머리 줄에 `run` 칸이 빠졌습니다. 돌리기 전에 고쳤습니다.

- **도구**: `m4_sparc_trd.py`(690c7a8e)와 시험 `test_m4_sparc_trd.py`(d1f486f2, 8 OK, `scratch/p1012/test_trd.out`)입니다. 실기 스크립트는 `scratch/p1012/run1012.sh`(40f6c5e3, `run1008.sh` 와의 차이 `run1012-vs-1008.diff`)입니다.
  - 두 run 모두 상태 0 이고, 지문은 앞뒤가 같으며 m3p1009 post 와 같습니다.
  - 명령 파일은 쓰기 전에 `kr_run.parse_cmdfile` 로 통과를 확인했습니다.
- **덤프 run `m4p1012-d01`**: d01 객체는 p05 trap 객체와 절 바이트·재배치·비디버그 기호가 같습니다. stab 1,687 개를 차례·값까지 맞대어, 다른 것은 소스 경로 11 개뿐입니다(`equiv-d01.out`). 덤프는 정확히 13 개이고 stderr 는 비었습니다.
- **덤프 읽기**(`scratch/p1012/dumps-d01.out` 1f35f6aa, 5,237 줄; 덤프 글의 사실만):

  | 함수 | 연산(combine 뒤) | `.sched` 차례 | `.lreg` 배정 | 원본 바이트의 레지스터 |
  |---|---|---|---|---|
  | `fix_addr` | 120 `90 = 69 << 19`, 121 `91 = 90 >>a 19`, 123 `92 = [%fp-12]`, 124 `73 = 91 + 92` | 120, 123, 121, 124 | 90 → 8, 91 → 8, 92 → 9 | sll·sra `%o1`(9), ld `%o0`(8) |
  | `fix_addr` 다른 갈래 | 157 `96 = [%fp-12]`, 159 `97 = [%fp-16]`, 160 `73 = 96 + 97` | 같음 | 96 → 9, 97 → 8 | 같음(`%o1`·`%o0`) |
  | `simulate_unimp` | 96 `90 = 69 << 19`, 97 `75 = 90 >>a 19`(75 = `rs2`, 전역 10) | — | 90 → 8 | sll `%o1`(9) |

  - 남은 차이 다섯 낱말은 모두 지역 배정(`.lreg`)에서 정해집니다. `.greg`·`.sched2`·`.dbr` 은 그 배정을 바꾸지 않습니다.
  - `fix_addr` 의 두 더하기(124 `%o0+%o1`, 160 `%o1+%o0`)는 `.jump2` 에서 하나가 됩니다(124 가 사라지고 분기 125 에 `REG_DEP_ANTI 124` 가 남음). 피연산자 차례가 달라도 합쳐지므로, 원본에서도 같은 합치기로 보입니다.
  - 두 즉치 블록이 시작할 때 살아 있는 하드 레지스터는 `fix_addr` 가 fp(30), `simulate_unimp` 가 sp(14)·fp(30)입니다(`Registers live at start`; 처음에 "fp 뿐" 이라고 잘못 적어 1013.4 에서 고침). 둘 다 배정 대상이 아니므로, 우리 컴파일에서는 블록 안 지역 값이 `%o0` 부터 받습니다.
- **변형 run `m4p1012-v01`**(7 개, `scratch/p1012/iter.tsv` e2f093d4; 비교 두 번 같음, da9810fa):

  | 변형 | 꼴 | 결과 |
  |---|---|---|
  | v01·v02 | 지역 공용체의 부호 있는 13 비트 비트필드 | 텍스트 11,376 B(+8), 관문 |
  | v03 | `fix_addr`: `rs1val` 을 먼저 블록 변수로 읽음 | `_fix_addr` 10 B 다름(읽기가 `%o1`, 밀기가 `%o0`; 지연 칸이 바뀜) |
  | v04 | `fix_addr`: 한 변수에 sll 뒤 `>>=` | p05 와 같은 다섯 낱말 |
  | v05 | `simulate_unimp`: `rs2` 에 sll 뒤 `>>=` | 같음 |
  | v06 | `simulate_unimp`: 밀린 값을 블록 변수로(대조) | 같음 |
  | v07 | `simulate_unimp`: `rs1 = val` 을 두 갈래 안에 | 같음 |

- **앞 되풀이에서 본 것**(새 run 없음, `odis1011.py`): `fix_addr` 가 즉치 갈래 안에서 바로 `return` 하던 p01–p03 은 `sll %i0,19,%i0`·`sra %i0,19,%i0` 를 냈습니다. 결과가 하드 레지스터(`%i0`)로 바로 가면 지역 값이 그 레지스터를 받습니다.
- **추정(확인하지 않음)**:
  - 원본의 두 블록에서 sll 값이 `%o1` 을 받은 것은, 원본 블록에서 `%o0` 을 먼저 차지한 지역 값이 있었거나 sll 값에 `%o1` 쪽 제안이 있었기 때문으로 보입니다.
  - 그러나 원본의 최종 바이트에는 그런 값·복사가 보이지 않습니다. 원본의 RTL 이 우리와 다르면서 같은 명령을 낸 것인지, 컴파일러(판)가 다른 것인지는 바이트와 이 덤프로 가리지 못합니다.
  - GCC 원본을 읽지 않았으므로 지역 배정의 차례 규칙은 적지 않습니다.
- **v02 를 돌리지 않음**: 덤프 사실에 기댄 다음 변형을 세우지 못했습니다(1012.2 의 7 은 v02 를 "필요하면" 으로 둠). 그래서 v01 뒤 멈춤 자리에서 멈춥니다. 후보가 없으므로 p06 도 돌리지 않았고, §1011 의 되풀이 수는 5/20 그대로입니다.
- **독립 검증** `scratch/p1012/verify1012.py`: 프로젝트 도구 없이 verify1008 의 Mach-O 읽기와 재배치 평가를 그대로 옮겼습니다. §1011 의 독립 검증을 겸합니다. 이 절을 쓰기 전에는 30 개 가운데 계획 절 검사와 verify1010 사후 검사 둘만 BAD 였습니다(`_verify1012-pre.out`). 보는 것은 다음과 같습니다.
  - 원본 조각의 점프 표(세 줄, 46 낱말)와 원본 다섯 낱말.
  - p05 trap 객체의 텍스트·`__data` 를 원본 자리에서 재배치를 풀어 맞대어, 다른 것이 다섯 낱말(6 바이트)뿐인지.
  - d01 의 같음, 덤프 SHA, 덤프 사실(combine·sched·lreg·jump2), v01 변형 글 규칙·스테이지·지문·결과, 기록·문서·git.
- **앞 검증기**(D246): verify1010 은 예측대로 **32/35** 입니다(`_verify1010-post1012.out`; BAD 는 "D348 last", "plan 1010 text", git 의 셋). `stage_sparc.py` 를 바꾸지 않았으므로 회귀는 돌리지 않았습니다.
- **한계**: SPARC 만, 컴파일만 했습니다. 변형은 탐침 자리에서 T1 단위로만 컴파일했습니다. 07 은 바뀌지 않았습니다. 다음 걸음(예: 공개 GCC 2.7.2 `local-alloc.c` 열람, 남은 6 B 를 열린 차이로 두고 §1011 마감, 다른 글 꼴 탐색)은 사용자 결정입니다.

## 1013. M4-SPARC-83 — D351: GCC 지역 배정 규칙을 원문에서 읽고 trap 남은 6 B 의 변형 탐침(코딩 전 계획, 2026-12-18; 07 불변, 실기는 읽기와 컴파일만)

### 1013.1 사실
- **원문 자리**: OPENSTEP 실기 `/NextDeveloper/Source/GNU/gcc/`(D050 의 그 나무, `version.c` "2.7.2.1")에 `local-alloc.c` 77,529 B, `global.c` 54,907 B, `flow.c` 95,242 B, `regs.h` 6,279 B, `hard-reg-set.h` 9,749 B, `config/sparc/sparc.h` 100,337 B, `config/sparc/sparc.c` 144,835 B, `config/sparc/next.h` 4,532 B 가 있습니다(gcds `ls -l`, 2026-12-18).
- **저장소**: `01_resources/upstream/next-gcc-2.7.2/` 에는 D050 의 18 파일만 있고 위 8 파일은 없습니다. 같은 이름의 `01_resources/upstream/mach4/mig/global.c`, `01_resources/upstream/darwin01/kernel/machdep/i386/regs.h` 는 GCC 와 무관합니다. `01_resources/upstream/*` 는 `.gitignore` 1 줄로 추적되지 않고, `01_resources/manifests/` 와 `SOURCES.md` 만 추적됩니다.
- **§1012 덤프 사실**(1012.5, 기록 5e195b41): 남은 다섯 낱말은 `.lreg` 의 지역 배정에서 정해집니다. 아래 관찰은 규칙이 다시 그려 내야 하는 것입니다.
  - (O1) p05 `fix_addr`: {90, 91} → 8, 92 → 9.
  - (O2) p05 `fix_addr` 다른 갈래: 96 → 9, 97 → 8.
  - (O3) p05 `simulate_unimp`: 90 → 8.
  - (O4) v03 `fix_addr`: 90(읽기, 먼저) → 9, 91 → 8, 92 → 8.
  - (O5) p02·p03 `fix_addr`(갈래 안 `return`): sll·sra 가 `%i0`. 이것은 객체에서 본 것이고 그 RTL 덤프는 없습니다. 그래서 규칙 확인에서는 대조(객체 수준)로만 씁니다.
  - (O6) 다른 블록의 대조: `simulate_unimp` 블록 5 의 83 → 12, 84 → 10(`dumps-d01.out` 2202–2203·2232–2233 줄), 같은 함수의 나머지 지역 배정 줄 전부.
  - 참조 수와 걸친 insn 수는 패스마다 다릅니다. 예를 들어 p05 `fix_addr` 의 92 는 `.flow` 에서 "2 times across 2 insns", `.lreg` 에서 "2 times across 6 insns" 입니다(4047·4598 줄). v03 의 읽기 insn 122 는 `.sched` 와 `.lreg` 사이에서 `REG_EQUIV` 메모를 얻습니다(`dumps-v01-v03.out` 4557·4691 줄).
  - 원본에서는 sll 값이 두 함수 모두 9 이고, `fix_addr` 의 읽기가 8 입니다.
- **실기**: run ID `m4p1013-v01`·`-v02` 는 REGISTRY 에 없습니다. LOCK 이 없고 gnfsd 가 돌고 있습니다.
- **앞 검증기 기준점**(D246): verify1012 는 D351 을 적은 지금 **29/30** 입니다(BAD 는 "D350 이 마지막 줄" 하나, `scratch/p1013/_verify1012-pre1013.out`).

### 1013.2 방법
1. **원문 들이기**(D050 꼴):
   - 실기에서 gcds 로 `cat SRC > /ndrv/openstep-kernel-remade/01_resources/upstream/next-gcc-2.7.2/<같은 상대 경로>` 를 합니다(`cp -p` 쓰지 않음).
   - 실기 `krsha256` 출력과 호스트 SHA-256·크기를 맞대고, 새 manifest `01_resources/manifests/next-gcc-2.7.2-alloc.json`(D050 manifest 와 같은 칸)에 적습니다. `SOURCES.md` 에 D351 줄을 더합니다.
   - 들일 파일은 1013.1 의 8 개에서 시작합니다. 이어 `config/sparc/next.h` 부터 `#include` 를 따라가 SPARC 설정 사슬(i386 은 `s5p362-depgcc2` 의 `-M` 출력에서 `config/i386/next.h` → `gas.h`·`i386.h`·`bsd.h`·`unix.h`·`next/nextstep.h`)을 적고, 사슬에 있으면서 저장소에 없는 GCC 파일을 같은 방법으로 더 들입니다. 이미 저장소에 있는 파일(예: `config/next/nextstep.h`)은 실기 `krsha256` 이 저장소 해시와 같은지만 봅니다.
   - 덮어쓰지 않음: 받을 자리에 파일이 있으면 멈춥니다. 먼저 무시되는 임시 자리(`01_resources/upstream/next-gcc-2.7.2/.incoming-1013/`)에 받아 명령 상태·해시·크기를 확인한 뒤, 같은 상대 경로로 옮기며 자리가 비었음을 다시 봅니다.
   - `REG_ALLOC_ORDER`·`ORDER_REGS_FOR_LOCAL_ALLOC` 등 배정 차례 매크로가 사슬의 어느 파일 어느 줄에서 정의되는지 적습니다(i386 판은 `config/i386/i386.h` 360·377 줄).
2. **읽기**(`scratch/p1013/reading1013.md`, 파일:줄과 요약):
   - `local-alloc.c`: 블록마다 지역 값에 수량(qty)을 주는 과정, 출력과 입력을 묶는 조건(`combine_regs`), 하드 레지스터 제안이 생기는 조건, 수량의 배정 차례(우선순위 식, 제안 있는 수량의 처리), 빈 레지스터를 고르는 차례(`find_free_reg`).
   - `config/sparc/sparc.h`·`sparc.c`·`next.h`: `REG_ALLOC_ORDER` 와 지역 배정 전에 차례를 바꾸는 장치가 있는지.
   - `flow.c`: 지역 배정이 쓰는 참조 수·생존 정보가 어떻게 세어지는지.
   - `NeXT` 조건부 글(`#ifdef NeXT` 등)이 이 경로에 있는지.
   - 계획·결과·추적 파일에는 GCC 글을 옮기지 않고 파일:줄과 요약만 씁니다. 원문은 `01_resources/upstream/` 에만 둡니다.
3. **규칙 확인(관문)**: 읽은 규칙을 §1012 덤프에 적용해 (O1)–(O4)·(O6) 의 배정을 다시 그려 내는지 python 으로 셈합니다(`scratch/p1013/model1013.py`). (O5) 는 RTL 이 없으므로 규칙이 낼 꼴을 말로 적고 객체와 맞대기만 합니다.
   - 입력: 원시 덤프(요약 출력이 아님)에서 `.lreg` 가 보는 차례의 블록 insn(피연산자·모드 전부), 블록 경계와 시작 생존, 하드 레지스터 쓰기·버림(clobber), 메모(`REG_DEAD`·`REG_UNUSED`·`REG_EQUIV` 와 그것을 낸 패스). 참조 수·생존 길이 같은 배정기 입력은 원문이 정한 대로 셉니다. `.lreg` 의 배정 결과는 입력으로 쓰지 않고 맞대기에만 씁니다.
   - 출력: 수량 묶음, 제안, 우선순위와 같을 때의 차례, 쓸 수 있는 레지스터, 배정. 맞지 않으면 처음 어긋나는 자리를 적습니다.
   - 하나라도 못 그리면 입력이 모자라거나, 설정을 잘못 읽었거나, 이 판의 원문이 cc-744.13 과 다를 수 있습니다. 판이 다르다고 단정하지 않고, 변형 run 없이 멈추고 여쭙니다.
4. **원본 배정을 낼 조건**: 규칙에서 sll 값이 9 를 받고 `fix_addr` 의 읽기가 8 을 받으려면 블록의 RTL 이 어떠해야 하는지 적습니다. 그 조건을 만족하면서 최종 명령이 원본과 같을 글 꼴을 후보로 세웁니다. 세우지 못하면(예: 최종 바이트에 없는 명령이 필요) 변형 run 없이 멈추고 여쭙니다.
5. **변형 run `m4p1013-v01`**(최대 8 개, 필요하면 `v02` 는 v01 결과를 본 뒤에만):
   - 새 도구 `10_tools/reconstruction/m4_sparc_trv.py`(+ 시험 `test_m4_sparc_trv.py`)는 `m4_sparc_trd.py` 를 옮겨 이름만 바꿉니다(plan 1013, D351, `m4p1013-…`, `scratch/p1013/…`, 표시 `/* plan 1013 vNN */`). 바꿀 자리를 빠짐없이 봅니다: `RID`·`FP`·`VSRC`·`VREL`·`VSTAGE`·`BATCH_FILE`·`MARK` 와 두 번째 표시 머리 셈(`'/* plan 1012 '`), `_parse_check.cmd` 자리, `TOOLS`, 스테이지 manifest, 명령 머리글, 비교 JSON 의 plan·decision·limits, 기록의 run ID 자르기(`'m4p1012-'`). `RUNS = ('v01', 'v02')`, 묶음 상한 8, 두 묶음 사이 이름 겹침 금지, p05 고정값과 `REC1009` 검사는 그대로 둡니다.
   - d01 명령·`equiv` 와 기록의 d01 부분은 빼고, 기록에는 §1012 기록의 SHA-256 전체를 고정해 담습니다. 컴파일 전에 멈춘 경우와 수집 실패의 기록 꼴도 1012.2 의 8 처럼 둡니다. 차이 파일 `scratch/p1013/trv-vs-trd.diff` 를 남깁니다. trd 는 바꾸지 않습니다.
   - 변형 규칙·스테이지·명령·판정은 1012.2 의 4·5 와 같습니다(두 함수 안의 줄만, 12 줄 이하, `trm` 의 관문·자료·L1·judge, `unit='trap'`).
   - 실기 스크립트 `scratch/p1013/run1013.sh v01|v02`(`run1012.sh` 꼴).
6. **제자리 탐침**: 1012.2 의 6 과 같습니다. 가장 적게 바꾼 후보(같으면 번호가 작은 것)의 바뀐 함수를(둘 다 바뀌었으면 둘 다) §1011 p06 의 몸으로 옮겨 trm 으로 세 단위를 판정합니다. p06 은 §1011 상한에 셉니다. (b) 의 셈은 꼴마다 따로 하며 p05 가 첫째입니다. 지지되면 비교를 두 번 더 돌리고 §1011 기록 `m4-sparc-trm-1011-YYYYMMDD.json` 을 남깁니다.
7. **멈춤 규칙**: 3·4 에서 멈추거나, 변형 run 둘이 맞지 않거나, p06 이 지지되지 않으면 사실을 적고 여쭙니다.
8. **기록과 검증**:
   - 진단 기록 `09_validation/reconstruction/m4-sparc-trv-1013-YYYYMMDD.json`: 원문 manifest SHA, 읽기 노트 SHA, 규칙 확인 결과, 변형 비교 두 번.
   - 독립 검증기 `scratch/p1013/verify1013.py`(프로젝트 도구 없음, verify1012 의 읽기 함수를 옮김): 원문 파일 해시 = manifest, 규칙 확인 출력, 변형·p06 객체를 원본 자리에서 재배치를 풀어 맞댐, 기록·스테이지·지문·문서·git.
   - 앞 검증기는 verify1012 입니다. 예측: 새 도구·시험·기록이 02/06/07/09/10 에 들어가면 **28/30**(BAD 는 "D350 이 마지막 줄"·git 의 둘), p06 을 돌리면 **27/30**(셋째 BAD 는 "no m4p1011-sparc-p06"). 3·4 에서 멈춰 `01_resources`·scratch 만 바뀌면 **29/30** 입니다.
9. **결과·보고**: 1013.5 에 적고 HANDOFF·메모리를 갱신합니다. 07 반영과 커밋은 사용자 결정입니다.

### 1013.3 하지 않는 것
- GCC 원문을 공개 저장소에 올리지 않습니다(`01_resources/upstream/` 은 추적되지 않음; 계획·결과에 글을 옮기지 않음). 규칙 모형 코드(`model1013.py`)·시험·기록에도 GCC 글이나 그 직역을 넣지 않습니다(모형은 무시되는 scratch 에 둠). 들인 파일마다 머리의 저작권·허가 고지를 읽어 manifest 에 적고, 커밋 전에는 색인과 차이에 GCC 글이 없는지 봅니다.
- 07·`stage_sparc.py`·`m4_sparc_trm.py`·`m4_sparc_trd.py`·앞 기록은 바꾸지 않습니다. 받아들임·링크·부팅·커밋은 하지 않습니다.
- GCC 를 고치거나 다시 빌드하지 않습니다. 컴파일러 판이 다르다는 결론을 바이트 없이 내지 않습니다.
- 인터넷에서 FSF 판을 받지 않습니다(실기 원문이 없을 때만 여쭙고 받음). SunOS·Linux 글은 보지 않습니다(D237·D055).

### 1013.4 codex 교차검토(gpt-6.2-sol·medium, 읽기 전용, 2026-12-18, 1013.1–1013.3 코딩 전; 회신은 입력일 뿐이며 주장마다 다시 열어 봄)
내 오류(먼저): 1012.5 에 두 즉치 블록 시작의 하드 레지스터를 "fp(30)뿐" 이라고 적었으나 `simulate_unimp` 블록 8 은 14·30 입니다(`dumps-d01.out` 2286–2287 줄). 1012.5 의 그 줄을 고쳤습니다(배정 대상이 아니므로 결론은 같음).

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 1. (O1)–(O4) 는 덤프와 맞고, (O5) 는 객체에서만 보이므로 대조로 쓸 것 | `dumps-d01.out` 4626–4627·4647–4648 줄(96 → 9, 97 → 8), §1012 에서 연 `.lreg` 줄(90·91 → 8, 92 → 9), `dumps-v01-v03.out` 4691–4694 줄(v03 의 122·124·125); p02·p03 `odis1011.py` 출력(§1012 에서 실행, `sll %i0`·`sra %i0`) | ✅ 계획 고침(1013.1 의 O5, 1013.2 의 3) |
| 2a. 다른 블록(simulate_unimp 블록 5: 83 → 12, 84 → 10)을 대조로 넣을 것 | `dumps-d01.out` 2202–2203 줄(83·84 가 블록 5 의 지역 값), 2232–2233 줄(`;; Register 83 in 12.`·`84 in 10.`) | ✅ 계획 고침(O6) |
| 2b. 참조 수·걸친 insn 수가 패스마다 다름(92: `.flow` 2 insns, `.lreg` 6 insns) | `dumps-d01.out` 4047 줄(`.flow`, "across 2 insns"), 4598 줄(`.lreg`, "across 6 insns") | ✅ 계획 고침(1013.1) |
| 2c. 1012.5 의 시작 생존 줄이 틀림(simulate_unimp 는 14·30) | `dumps-d01.out` 2286–2287 줄 | ✅ 고침(내 오류) |
| 3. 관문 입력은 원시 덤프, 메모와 그 패스, `REG_EQUIV` 는 `.sched`→`.lreg` 사이에 생김; 배정 결과를 입력으로 쓰지 말 것; 어긋나면 처음 자리를 적고 판 차이로 단정하지 말 것 | `dumps-v01-v03.out` 4557 줄(`.sched` 의 122, 메모 없음)과 4691 줄(`.lreg` 의 122, `REG_EQUIV`); `m4_sparc_trd.py` 의 `slice_lines`·`func_dump`(요약은 기록 종류를 거름) | ✅ 계획 고침(1013.2 의 3) |
| 4a. 8 파일은 출발점; SPARC 설정 사슬을 적을 것(i386 사슬은 `-M` 출력에 있음, 차례 매크로는 `i386.h`) | `08_build/runs/s5p362-depgcc2/out/_log/00.out` 1–13 줄(`config/i386/next.h`, `gas.h`, `i386.h`, `bsd.h`, `unix.h`, `next/nextstep.h`, `nextstep.def`), `i386.h` 360·377 줄(`REG_ALLOC_ORDER`, `ORDER_REGS_FOR_LOCAL_ALLOC`); `nextstep.h` 815 줄은 `nextstep.def` 를 조건부로 읽는 줄 | ✅ 계획 고침(1013.2 의 1) |
| 4b. 덮어쓰지 않음을 강제할 것(임시 자리, 상태·해시 확인 뒤 옮김) | D050 manifest 칸(`next-gcc-2.7.2.json`: source, base_path, retrieved_utc, decision, method, selection, files[path, real_machine_path, sha256, size, target_krsha256_match]), `.gitignore` 1 줄(`/01_resources/upstream/*`) | ✅ 계획 고침 |
| 4c. 공개 금지를 모형 코드·시험·기록에도; 파일마다 고지를 볼 것 | `.gitignore` 1 줄, `SOURCES.md` 36–40 줄(D050 은 libgcc2.c 의 특별 예외를 따로 적음) | ✅ 계획 고침(1013.3) |
| 5. 도구 복사는 타당; 바꿀 자리 목록, `RUNS`·상한·겹침 금지 유지, d01 빼고 §1012 기록 SHA 전체 고정, 멈춤·수집 실패 기록, p06 은 두 함수 모두 옮김 | `m4_sparc_trd.py` 의 상수(`RID`…`RUNS`), `variant_info` 의 `'/* plan 1012 '` 셈, `check_parse` 의 `scratch/p1012/_parse_check.cmd`, `cmd_record` 의 `'m4p1012-'` 자르기를 열어 봄 | ✅ 계획 고침(1013.2 의 5·6) |
| 6. verify1012 예측: 지금 29/30; 새 도구 등이 들면 28/30; p06 이 생기면 27/30; 3·4 에서 멈추면 29/30 | `_verify1012-pre1013.out`(29/30, BAD 는 D350 하나), `verify1012.py` 의 git 검사는 02/06/07/09/10 만 보고 runs 검사는 `m4p1011-sparc-p06` 을 봄 | ✅ 계획 고침(1013.2 의 8) |
- codex 는 파일을 바꾸지 않았습니다(읽기 전용). 실기 상태와 SPARC 설정 사슬은 codex 가 볼 수 없었으므로 1013.2 의 1 에서 제가 확인합니다.

### 1013.5 결과(2026-12-18; 1013.2 의 4 에서 멈춤 — 변형 run·p06 없음, 07 불변, 커밋 없음)
1. **원문 들이기**(1013.2 의 1):
   - 실기에서 8 파일을 `.incoming-1013/` 에 받았고, 실기 krsha256 과 호스트 SHA-256·크기가 모두 같았습니다. 빈 자리를 확인하고 같은 상대 경로로 옮겼습니다.
   - `config/next/nextstep.h` 는 실기 해시가 저장소 사본과 같았습니다.
   - 첫 gcds 명령은 "command line too long" 으로 아무것도 실행되지 않았습니다(rc 125). 대상 쪽 `for` 문으로 줄여 다시 돌렸습니다(`scratch/p1013/_import-target.out`).
   - **계획에서 벗어난 점**: 피연산자 제약을 읽으려고 `config/sparc/sparc.md`(182,732 B)를 같은 방법으로 더 들였습니다(`.incoming-1013b/`, `_import-target-b.out`). 1013.2 의 1 이 말한 `#include` 사슬 밖의 대상 파일입니다.
   - manifest `01_resources/manifests/next-gcc-2.7.2-alloc.json`(f4c2045c): 9 파일, 합 676,142 B. 파일마다 고지를 적었습니다(8 파일 FSF·GPL v2 이후 판; `next.h` 는 고지 없음). `SOURCES.md` 에 D351 줄을 더했습니다.
   - SPARC 사슬은 `next.h` 13–14 줄에서 `sparc/sparc.h`, `next/nextstep.h` 로 이어집니다. 배정 차례 매크로는 `sparc.h` 910(`REG_ALLOC_ORDER`)·956(`ORDER_REGS_FOR_LOCAL_ALLOC`)에만 있습니다.
2. **읽기**(1013.2 의 2): `scratch/p1013/reading1013.md`(a854d5f4; 파일:줄과 요약 41 곳을 python 으로 원문과 맞댐). 요점은 다음과 같습니다.
   - 지역 배정 대상: 한 블록에서만 쓰이고 한 번 죽는 값(`local-alloc.c` 470–478).
   - 출력과, 그 insn 에서 죽는 입력을 묶음(1211–1300, 1722–1886).
   - 우선순위 = `floor_log2(참조)×참조÷수명×10000`, 큰 것부터 `REG_ALLOC_ORDER`(`%o0` 먼저)의 첫 빈 레지스터(1578–1595, 2073–2182).
   - 수량이 셋 이하일 때는 비교에 수량 번호 0·1·2 를 그대로 씀(1491–1502).
   - 이 경로에 NeXT 조건부는 없습니다.
3. **규칙 확인(관문) — 통과**: `scratch/p1013/model1013.py`(84dfd4b6; GCC 글 없이 내 말로 옮긴 모형, 추적 안 함).
   - 입력: 원시 `.lreg` 의 insn 사슬, 블록 경계, 시작 생존, 레지스터 줄, `sparc.md` 의 제약. 덤프의 배정 줄은 맞대기에만 씁니다.
   - 결과: d01 과 §1012 v01–v07 덤프 8 개에서 모형이 다루는 모든 함수의 지역 배정이 맞았습니다(합 **2,028/2,028**). (O1)–(O4)·(O6) 이 모두 들어 있습니다.
   - 다루지 못한 함수(SUBREG 피연산자 또는 죽지 않는 수량; 덤프마다 6–7 개)는 `SKIP` 으로 따로 적었습니다. 두 대상 함수는 d01·v03–v07 에서 모두 다뤘습니다.
   - 모형의 첫 판은 traceback·syscall 에서 10 줄이 어긋났습니다. 원인은 셋 이하 정렬에서 칸 번호로 비교한 제 잘못이었고, 원문대로 고치자 모두 맞았습니다(고치기 전 사본은 `model1013.py.before-fix*`).
   - (O5) 는 말로만 맞댔습니다. 더하기의 출력이 하드 레지스터 `%i0` 이면 시프트 수량에 24 가 제안되어 `%i0` 을 받습니다(1798–1838). 이것은 p02·p03 객체의 `sll %i0`·`sra %i0` 과 맞습니다.
4. **원본 배정의 조건**(1013.2 의 4, `scratch/p1013/cond1013.py` 4de0ac6a → `_cond1013.out` 38f82af4):
   - (a) `fix_addr`:
     - 원본 네 insn(sll·ld·sra·add)만 있는 꼴은 의존성이 허락하는 모든 차례와 두 더하기 피연산자 차례 어디에서도 원본 배정(sll·sra → 9, ld → 8)이 나오지 않습니다.
     - 원본 배정은 ld 값의 복사(`Y = X`, X 가 죽음)가 지역 배정까지 남아 있고, 그 복사·ld 가 sll 뒤에 있는 꼴에서만 나옵니다(26 꼴 가운데 6). 이 복사는 배정 뒤 `mov %o0,%o0` 이 되어 지워지므로, 최종 낱말은 원본과 같을 수 있습니다.
     - 이 셈은 블록 안의 지역 배정만 다룹니다. 시프트 값이 전역 배정으로 가는 꼴은 (b) 와 같은 이유로 셈 밖입니다.
   - (b) `simulate_unimp`:
     - 즉치 블록의 지역 값은 sll 임시값 하나뿐이고 시작 생존 하드 레지스터에 8 이 없습니다. 그래서 지역 배정에서는 언제나 8 입니다(복사를 더해도 8).
     - 원본의 9 가 나오려면 둘 중 하나여야 합니다. 그 임시값이 지역 배정 대상이 아니어서(두 블록 이상에서 쓰이거나 죽음 수가 1 이 아님) 전역 배정(`global.c`)으로 가거나, 블록 안에 하드 레지스터 9 의 제안을 남기고 나중에 사라지는 insn 이 있어야 합니다.
     - 전역 배정 규칙(선호 회피 `regs_someone_prefers`, 첫 바퀴의 "아직 안 쓴 레지스터 피함")은 읽었으나 모형으로 확인하지 않았습니다.
   - 두 조건을 낳으면서 다른 낱말을 바꾸지 않는 글 꼴은 세우지 못했습니다. 근거는 다음과 같습니다.
     - §1012 의 v03(블록 변수로 먼저 읽음)·v04(두 번 대입)·v05·v07 은 복사를 남기지 않거나 같은 배정을 냈습니다.
     - combine 이 남은 복사를 없애는지, 어떤 글이 임시값을 전역으로 만드는지는 이 읽기로 정할 수 없습니다(추측으로 변형을 세우지 않음).
   - 그래서 1013.2 의 4 의 멈춤 규칙대로 변형 run(`m4p1013-v01`)·도구 `m4_sparc_trv.py`·p06·진단 기록을 만들지 않았습니다. §1011 은 20 회 가운데 5 회 그대로입니다.
5. **검증**:
   - 새 독립 검증기 `scratch/p1013/verify1013.py`(1da83a95): **20/20**(`_verify1013.out`). 프로젝트 도구를 쓰지 않고 다음을 봅니다.
     - manifest·실기 해시·고지, 원문이 추적되지 않음
     - 원시 덤프에서 직접 읽은 (O1)–(O4)·(O6)
     - 모형을 다시 돌린 출력 8 개가 같음, 합 2,028/2,028
     - 조건 셈, run·기록·도구가 없음
     - 문서, 추적 문서에 GCC 50 자 이상 줄 없음
     - git 상태, trd·§1012 기록 불변
   - 첫 실행은 19/20 이었습니다. "upstream 에 추적 파일 없음" 이라는 제 기대가 틀렸고(`01_resources/upstream/.gitkeep` 은 원래 추적됨), 기대를 고쳐 다시 돌렸습니다(`_verify1013-first.out`, `verify1013.py.before-fix1`).
   - 앞 검증기 verify1012 는 **29/30** 으로 예측(4 에서 멈춤)과 같습니다. BAD 는 "D350 이 마지막 줄" 하나입니다(`_verify1012-post1013.out`).
6. **내 오류**: 아래 다섯입니다(바로잡음).
   - 1012.5 의 시작 생존 줄(1013.4).
   - 모형의 블록 줄 정규식(빈 줄을 못 봄).
   - 클래스를 `GENERAL_REGS or none` 으로만 본 지역 대상 조건(`pref ALL_REGS` 인 레지스터 120 을 놓침; 원문 472–474 에는 그런 조건이 없음).
   - 셋 이하 정렬 비교.
   - verify1013 의 추적 파일 기대.
7. **다음은 사용자 결정**: 전역 배정 모형으로 (b) 를 확인, 조건을 노린 변형 run(추측 포함), §1011 마감(6 B 열린 차이), 커밋.

## 1014. M4-SPARC-84 — D352: 전역 배정 모형과 trap 남은 6 B 의 전역 배정 가설 셈(코딩 전 계획, 2026-12-18; 07 불변, 실기 쓰지 않음)

### 1014.1 사실
- **원문**: `01_resources/upstream/next-gcc-2.7.2/global.c`(D351 로 들임, manifest SHA `next-gcc-2.7.2-alloc.json`). 읽은 곳은 다음과 같습니다.
  - `global_alloc` 277–581: 대상 고르기 388–402, `regs_used_so_far` 332–360, 차례 546, 고르기 556–570.
  - `allocno_compare` 587–608.
  - `global_conflicts` 614–775.
  - `expand_preferences` 781–824.
  - `prune_preferences` 834–883.
  - `find_reg` 904–1193.
  - `record_one_conflict`·`record_conflicts`·`mark_reg_store`·`mark_reg_clobber`·`mark_reg_death` 1236–1505.
  - `set_preference` 1535–1619.
  - `mark_reg_live_nc` 1513–1523.
  - `dump_conflicts` 1647–1692, `dump_global_regs` 1695–1714.
- **SPARC 설정**: `sparc.h` 에 `LEAF_REGISTERS`(964·979), `FRAME_POINTER_REQUIRED`(723), `HARD_REGNO_MODE_OK`(669)가 있습니다. `ELIMINABLE_REGS`·`OVERLAPPING_REGNO_P` 는 없습니다(grep).
- **덤프**: §1012 의 `.greg` 덤프(d01, v01–v07)에는 함수마다 `dump_conflicts` 의 출력이 있습니다.
  - 배정 차례(`;; N regs to allocate: …`), 값마다 충돌(값과 하드 레지스터), 가지치기 뒤 선호(`preferences`).
  - 그 뒤에 `dump_global_regs` 의 배정(`Register dispositions`; reload 뒤)이 있습니다.
  - d01 에서는 21 함수 가운데 20 함수에 차례 줄이 있습니다. `tracedump` 은 차례 줄 없이 배정으로 바로 갑니다(전역 값 0). 공유 표시(`+N`)와 크기 표시(`(N)`)는 없습니다.
  - 컴파일 플래그는 `-O2 -g -fno-omit-frame-pointer -fwritable-strings` 입니다(`08_build/runs/tools/m4p1012-d01.cmd`). 그래서 프레임 포인터가 필요하고, fp(30)는 전역 배정 금지입니다(`global.c` 323–325).
  - 예: d01 `simulate_unimp` 의 75 는 충돌 하드 레지스터가 0·8·9·14 이고 10 을 받았습니다.
- **§1013**: 지역 배정 모형 `scratch/p1013/model1013.py`(84dfd4b6)가 지역 배정 2,028/2,028 과 맞았습니다. 조건 셈(`_cond1013.out`)에서 `simulate_unimp` 의 원본 배정은 sll 임시값이 지역 대상일 때는 나오지 않았습니다.
- **앞 검증기**(D246): verify1013 은 지금 19/20 이어야 합니다(D352 를 더해 "DECISIONS: backup + D351 row only" 가 BAD). 코딩 전에 돌려 기준을 적습니다.

### 1014.2 방법
1. **읽기 노트** `scratch/p1014/reading1014.md`: `global.c` 의 위 함수들을 파일:줄과 내 말로 적습니다. 줄 인용은 python 으로 원문과 맞댑니다.
2. **모형** `scratch/p1014/gmodel1014.py`(GCC 글 없이 다시 씀, scratch 전용):
   - 입력:
     - `.lreg` 덤프의 insn 사슬, 블록 경계와 시작 생존, 레지스터 줄(참조 수·수명 `across N insns`·호출 횟수·클래스).
     - 지역 배정 결과(관문에서는 `.lreg` 의 `;; Register N in M.` 줄; 가설 셈에서는 §1013 모형의 출력).
     - `sparc.h` 의 상수.
     - 함수마다 정하는 것:
       - `regs_ever_live`: RTL 에 설정·사용으로 나온 하드 레지스터. `flow.c` 2033–2048·2425–2486 의 근사이며, 관문이 이 근사를 시험합니다.
       - `reg_alloc_order`: `regs_ever_live[15]` 이면 비잎 차례, 아니면 잎 차례(`sparc.c` 3597–3606). 전역 고르기와 밀어내기가 같은 표를 씁니다.
       - 싼 레지스터: 호출이 없고 잎 레지스터만 쓰면 잎 레지스터, 아니면 호출 사용 레지스터(`global.c` 338–349).
     - 블록 시작 생존은 의사 레지스터까지 모두 씁니다.
   - 계산(원문 순서대로):
     - 대상 값과 번호(레지스터 번호 순).
     - `regs_used_so_far`: RTL 에 나온 하드 레지스터 + 비잎 함수의 호출 사용 레지스터 + 지역 배정 레지스터.
     - 충돌(블록마다 버림 → `REG_DEAD` → 저장(선호 포함) → `REG_UNUSED`).
     - 제거 가능 레지스터(fp 30)의 충돌·선호 지움, 선호 넓히기, 차례, 가지치기, 차례대로 `find_reg`.
   - 지역 배정을 밀어내는 경로(1102–1157)와 caller-save 경로(1078–1095)도 원문대로 둡니다. 쓰였는지는 출력에 적습니다.
   - `flag_caller_saves` 는 NeXT 의 옵션 초기화(toplev.c)가 없어 확인할 수 없습니다. 켬과 끔 두 설정으로 모두 돌려, 결과가 이 값에 기대는지 적습니다.
3. **관문**: 모형이 다루는 모든 함수에서 덤프와 넷이 모두 같아야 합니다.
   - (G1) 배정 차례, (G2) 값마다 충돌 집합, (G3) 가지치기 뒤 선호, (G4) 전역 값의 배정(reload 뒤 배정).
   - 함수마다 다루는지 여부를 비교 전에 정합니다. 전역 값이 0 인 함수는 G1–G3 이 빈 경우입니다.
   - G2 는 값 사이 충돌과 하드 레지스터 충돌을 따로 맞대고, G3 은 줄이 없으면 빈 선호로 봅니다.
   - G4 는 배정을 받지 못한 값도 포함합니다. 전역 배정이 밀어낸 지역 값도 적습니다.
   - 배정(`Register dispositions`)은 reload 뒤의 값일 수 있습니다. 그러나 차이를 "reload 가 바꿈" 으로 분류하려면 그 값에 대한 따로 된 증거가 있어야 하고, 어긋남 자체를 근거로 삼지 않습니다. 그런 증거가 없는 G4 차이는 설명되지 않는 차이로 봅니다.
   - 하나라도 설명되지 않는 차이가 남으면 처음 어긋난 자리를 적고 멈춰 여쭙니다. 이때는 가설 셈을 하지 않습니다.
   - 다루지 못한 함수는 `SKIP` 과 까닭을 따로 적습니다. 두 대상 함수(`fix_addr`, `simulate_unimp`)는 d01 과 v03–v07 에서 반드시 다뤄야 합니다.
4. **가설 셈**(관문 통과 뒤; `scratch/p1014/hyp1014.py`): d01 덤프에서 insn 은 그대로 두고, 지역 대상 판정만 바꿔 §1013 지역 모형 → 전역 모형을 잇습니다.
   - H1 `simulate_unimp`: sll 임시값 90 을 지역 대상에서 뺌(전역 값).
   - H2 `fix_addr`: 90 만, 91 만, 둘 다 뺌.
   - 셀 것: 두 함수의 모든 의사 레지스터 배정이 d01 과 어디서 달라지는지, 원본 배정(`simulate_unimp`: 90 → 9, 75 → 10; `fix_addr`: 90·91 → 9, 92 → 8)이 나오는지, 다른 배정이 바뀌는지.
   - 다른 배정이 바뀌면 원본 낱말과 다를 수 있습니다. 이때는 "그 꼴은 다른 곳도 바꿈" 으로 적습니다.
   - 이 셈은 "전역 값이면" 이라는 가정의 결과일 뿐입니다. 어떤 소스 꼴이 그 가정을 만드는지는 정하지 않습니다.
   - 셈의 범위:
     - 동등 처리(`update_equiv_regs`) 뒤에 지역 대상 판정만 끄고, RTL·블록·메모·flow 통계(참조 수·수명·호출 횟수·블록 시작 생존)는 그대로 둡니다.
     - 그 위에서 지역 수량·배정을 모두 다시 셈한 뒤 전역 값·차례·충돌·선호를 다시 세웁니다.
   - 실제 소스에서 임시값이 다른 블록에서도 쓰이면, 블록 시작 생존·참조 수·수명·죽음 수가 달라지고 동등 처리도 달라질 수 있습니다. 이 셈은 그것을 다루지 않습니다.
   - 긍정 결과는 "그 개입 아래 가능", 부정 결과는 "그 고정된 경우에서 불가" 만 뜻합니다. 원본 소스나 바이트 일치를 세우지 않습니다.
5. **기록과 검증**:
   - 결과는 1014.5 와 scratch 파일(해시)로 남깁니다. 09 기록·10 도구·실기 run 은 만들지 않습니다(§1013 과 같음).
   - 독립 검증기 `scratch/p1014/verify1014.py`(프로젝트 도구 없음): 덤프의 G1–G4 를 모형과 따로 다시 읽어 맞댐, 모형 재실행 출력이 같음, 가설 셈 출력, 문서, git, 07·도구 불변.
   - 앞 검증기 verify1013 의 예측은 **19/20** 입니다(BAD 는 "DECISIONS: backup + D351 row only" 하나). 이 예측은 git 상태의 경로 집합이 지금과 같을 때만 맞습니다. 새 추적 경로나 새로 바뀐 추적 파일이 생기면 git 검사도 BAD 가 됩니다. §1014 의 산출물은 scratch 와 HANDOFF(둘 다 무시됨)뿐입니다.
6. **보고**: 1014.5 에 적고 HANDOFF·메모리를 갱신합니다. 다음 걸음(변형 run 등)은 사용자 결정입니다.

### 1014.3 하지 않는 것
- 실기 run, 변형 run, p06, 09 기록, 10 도구는 만들지 않습니다. 07·`stage_sparc.py`·앞 도구·앞 기록은 바꾸지 않습니다. 커밋하지 않습니다.
- GCC 글을 추적 파일에 옮기지 않습니다(모형·노트는 scratch). 인터넷에서 GCC 를 받지 않습니다. SunOS·Linux 글은 보지 않습니다.
- 관문을 통과하지 못한 모형으로 가설을 판정하지 않습니다.
- 이전 계획의 `scratch/p725/gccsrc/`(다른 판 GCC 원문)는 근거로 쓰지 않습니다.

### 1014.4 codex 교차검토(gpt-6.2-sol·medium, 읽기 전용, 2026-12-18, 1014.1–1014.3 코딩 전; 회신은 입력일 뿐이며 주장마다 다시 열어 봄)
내 오류(먼저): 1014.1 에 "함수마다 `dump_conflicts` 출력이 있다" 고 적었는데, `tracedump` 에는 없습니다(전역 값 0). 고쳤습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 1a. 줄 범위는 맞음; `dump_global_regs` 는 1695–1714, `mark_reg_live_nc` 1513–1523 을 더할 것 | `global.c` 1712–1714(줄바꿈 출력과 `}`), 1513–1523(`mark_reg_live_nc`)을 열어 봄 | ✅ 고침 |
| 1b. `tracedump` 은 차례 줄이 없음 | d01 `.greg` 을 함수별로 나눠 python 으로 셈: 21 함수 가운데 `tracedump` 만 NO-ORDER, `+`·`(` 표시 0 | ✅ 고침 |
| 1c. `regs_ever_live` 는 flow 가 지우고 하드 레지스터 설정·사용에서 세움; RTL 합은 근사 | `flow.c` 907(`bzero (regs_ever_live…)`), 2046(설정), 2444(사용, 제거 가능 제외), 2485(사용) | ✅ 근사로 명시, 관문이 시험 |
| 1d. `reg_alloc_order` 는 `regs_ever_live[15]` 로 바뀌는 공유 표이고 전역 고르기와 밀어내기도 씀 | `sparc.c` 3597–3606(`order_regs_for_local_alloc`), `global.c` 960–966(`reg_alloc_order[i]`), 1109–1110 | ✅ 함수마다 차례를 정하도록 고침 |
| 1e. `-fno-omit-frame-pointer` 라 프레임 포인터 필요, fp 는 전역 배정 금지 | `08_build/runs/tools/m4p1012-d01.cmd` 의 플래그(`-O2`, `-fno-omit-frame-pointer`, `-g`, `-fwritable-strings`), `global.c` 283–288·323–325 | ✅ 고침 |
| 1f. `flag_caller_saves` 는 확인 불가(추측: -O2 에서 켜짐) | toplev.c 가 저장소에 없음(파일 목록); 기본 수익 판정은 `regs.h` 164–165(`4 * (CALLS) < (REFS)`) | ✅ 두 설정 모두 돌리도록 고침 |
| 1g. 수명 "across N" 은 `reg_live_length` 그대로; 지역 배정 중에 고쳐질 수 있으니 `.lreg` 값을 씀 | `flow.c` 2888–2889(출력), `local-alloc.c` 820–831·1058–1064(수명 조정), 781–783·913–914·1079–1110(참조 수 조정) | ✅ 계획대로(`.lreg` 값) |
| 1h. `regs_may_share` 를 채우는 곳은 확인 안 됨 | 들인 파일에서 grep: `flow.c` 252(정의), `global.c` 374(읽기), `regs.h` 148(선언)뿐; d01 덤프에 `+` 표시 0 | ✅ 공유 없음을 관문(G1)으로 확인 |
| 2. 덤프는 차례·가지치기 뒤, `find_reg` 전; 선호 줄은 가지치기한 보통 선호만 | `global.c` 546(qsort)·548(prune)·550–551(dump)·556–570(find_reg); 1679–1689(보통 선호만 출력) | ✅ |
| 3. 배정은 reload 뒤 값으로 보임(호출 위치는 toplev.c 없어 미확인) | `global.c` 580(`return reload (…)`), 1695–1707(현재 `reg_renumber` 출력), 1203–1227(`retry_global_alloc`) | ✅ 계획에 적음 |
| 4. 관문을 기계적으로: 다룸 여부를 먼저 정함, G2 를 둘로 나눔, 빈 선호, G4 차이는 따로 된 증거 없이 reload 로 분류하지 말 것 | 1014.2 의 3 을 다시 읽음 — 어긋남을 근거로 분류하던 문장이 있었음 | ✅ 고침 |
| 5. H1/H2 는 고정 입력의 민감도 셈; 범위와 한계를 적을 것 | `local-alloc.c` 470–478(지역 판정), 1057–1114(동등 처리가 참조 수·수명을 바꿈) | ✅ 고침 |
| 6. verify1013 은 19/20; git 상태 경로 집합이 같아야 유지 | `scratch/p1014/_verify1013-pre1014.out`(19/20), `scratch/p1013/verify1013.py` 의 git 검사(경로 집합 비교) | ✅ 고침 |
| 7. 공개 범위: GCC 글·직역을 산출물에 넣지 말고 해시를 고정 | `.gitignore` 1 줄(`/01_resources/upstream/*`), scratch 무시 | ✅ 계획대로 |
| (참고) Debian `scratch/p725/gccsrc/` 의 `regclass.c`·`reload1.c` 를 후보로 인용 | 다른 판 원문이라 이번 근거로 쓰지 않음 | ❌ 근거로 쓰지 않음(1014.3 에 적음) |
- codex 는 파일을 바꾸지 않았습니다.

### 1014.5 결과(2026-12-18, 실기 run 없음, 07·09·10 변경 없음, 커밋 없음)
오류(먼저):
- 모형 첫 실행은 21 함수를 모두 건너뛰었습니다. 원인은 내 모형의 해석 오류 넷입니다.
  - 기록 표시(`reg/v:SI`)가 붙은 레지스터에서 모드를 못 읽었습니다.
  - 대체 클래스가 없는 `pref ALL_REGS` 줄에서 멈췄습니다. 지금은 그 값이 실제로 대체 클래스를 쓸 때만 멈춥니다.
  - 출력이 둘인 PARALLEL 에서 멈췄습니다. 지금은 REG_UNUSED 가 없는 SET 하나를 single_set 으로 봅니다(rtlanal.c 가 없어 가정이며, 관문으로만 시험됨).
  - 표시가 붙은 명령(`insn/i`)을 명령으로 세지 않아 4 함수의 G2 가 어긋났습니다(`user_trap`·`unix_syscall_return`·`machcall`·`check_for_ast`, 하드 0·15 충돌 누락).
  - 고친 뒤 백업은 `gmodel1014.py.before-fix1`·`.before-fix2` 입니다.
  - §1013 지역 모형이 다루는 함수와 두 대상 함수에는 표시 붙은 명령이 0 개라 §1013 결과는 영향이 없습니다(8 덤프 모두 python 으로 셈).
- 인용 대조에서 내가 고른 대조 글자 셋(`global.c` 358·414·1679)이 그 줄에 없었습니다. 줄 범위(358–360, 414–424, 1679–1689)는 맞고 대조 글자만 다음 줄의 것이었습니다.

관문(모형 `scratch/p1014/gmodel1014.py`, 덤프의 지역 결과를 입력으로):

| 덤프 | caller-save 켬 | caller-save 끔 |
|---|---|---|
| d01, v01–v07(8 개) | G1 21/21 · G2 21/21 · G3 21/21 · G4 21/21, 건너뜀 0 | 같음 |

- 출력은 `scratch/p1014/_g-{d01,v01..v07}-cs{1,0}.out` 입니다. 차이 줄은 0 이고, 밀어내기·caller-save 경로는 한 번도 쓰이지 않았습니다.
- 그래서 이번 함수들에서는 `flag_caller_saves` 값이 결과를 바꾸지 않습니다.

가설 셈(`scratch/p1014/hyp1014.py`, d01, 출력 `_hyp1014.out`, 두 caller-save 설정 같은 결과):

| 경우 | 끈 지역 판정 | 대상 배정 | 원본 | 판정 |
|---|---|---|---|---|
| H0 simulate_unimp | 없음 | 90→8, 75→10 | 90→9, 75→10 | 두 모형을 이은 결과 = d01 배정(참) |
| H0 fix_addr | 없음 | 90→8, 91→8, 92→9 | 90→9, 91→9, 92→8 | 두 모형을 이은 결과 = d01 배정(참) |
| **H1** simulate_unimp | 90 | **90→9, 75→10** | 90→9, 75→10 | **원본과 같음**, 다른 배정 변화 0 |
| H2a fix_addr | 90 | 90→8, 91→8, 92→9 | 위 | 원본 아님 |
| H2b fix_addr | 91 | 90→8, 91→8, 92→9 | 위 | 원본 아님 |
| H2c fix_addr | 90·91 | 90→10, 91→9, 92→8 | 위 | 원본 아님(91·92 는 맞고 90 만 10) |

- H1 에서 90 은 차례 3 번째이고, 가지친 선호가 9 하나라 9 를 받습니다(`_why1014.out`).
- H2c 에서 90 의 충돌은 8(지역 92)과 자신, 가지친 선호는 10 하나라 10 을 받습니다.

뜻(1014.2 의 범위대로):
- simulate_unimp: "sll 임시값이 전역 값이면 %o1" 은 그 개입 아래 가능합니다. 어떤 소스 꼴이 그 값을 전역으로 만드는지, 그때 다른 통계가 그대로인지는 정하지 않았습니다.
- fix_addr: 임시값을 전역으로 돌리는 것만으로는 고정된 경우에서 원본 배정이 나오지 않습니다. §1013 의 "ld 값 복사가 남는 꼴"(지역 배정으로 원본이 나온 6 모양)이 남은 후보입니다.
- 둘 다 원본 소스나 바이트 일치를 세우지 않습니다.

검증: `scratch/p1014/verify1014.py` 와 앞 검증기 verify1013(예측 19/20) 결과는 아래 1014.6 에 적습니다.

### 1014.6 검증(2026-12-18)
- `scratch/p1014/verify1014.py` = **18/18** (`_verify1014.out`).
  - GCC 원문 9 파일 해시 = 목록 파일.
  - 관문 출력 16 개 모두 통과, d01 재실행 = 저장 출력.
  - 차례 줄 160 개를 모형과 따로 된 코드로 다시 셈(일치).
  - 가설 재실행 = 저장 출력, git 상태 23 경로 그대로, GCC 원문 줄 복사 0.
  - 한계: 덤프 해시 16 개는 이 검증기 첫 실행에서 고정했습니다(`_dump-hashes1014.json`). 이후 바뀜만 잡습니다.
- 앞 검증기 verify1013 = **19/20** (`_verify1013-post1014.out`), BAD 는 예측한 "DECISIONS: backup + D351 row only" 하나입니다.
- 다음 걸음은 사용자 결정입니다.

## 1015. M4-SPARC-85 — D353: `simulate_unimp` 시프트 임시값을 전역 값으로 만드는 소스 꼴 후보를 모형으로 고르기(코딩 전 계획, 2026-12-18; 07 불변, 가 단계는 실기 쓰지 않음)

### 1015.1 사실
- **§1014 결과**: H1(시프트 임시값 90 의 지역 대상 판정만 끔)에서 90→9(%o1), 75→10(%o2) 로 원본 배정이 나왔습니다. 다른 배정은 바뀌지 않았습니다. 이것은 고정 입력의 셈이라 소스 꼴을 정하지 않습니다.
- **지역 대상에서 빠지는 조건**(원문을 열어 봄):
  - `local-alloc.c` 470–478: 한 블록에서만 쓰이고(`reg_basic_block >= 0`) 한 번만 죽는(`reg_n_deaths == 1`) 의사 레지스터만 지역 대상입니다.
  - `flow.c` 에서 블록이 "전역"이 되는 곳은 넷입니다.
    - 1200–1204: 함수 첫 블록 시작에서 살아 있는 값(설정 전 사용).
    - 1418–1428: 블록 끝에서 살아 있는 값.
    - 2057–2061(설정)·2493–2497(사용): 둘 이상의 블록에서 쓰이는 값.
- **d01 `simulate_unimp`**(python, `scratch/p1015/_facts-a.out`, `_stabs-simu.out`):
  - 즉치 블록은 블록 8(insn 96–98)입니다. 그 시작에서 살아 있는 의사 레지스터는 68–74 입니다.
  - 변수와 의사 레지스터의 짝은 d01 객체의 stab(레지스터 번호)과 배정으로 맞춥니다.

    | 변수 | 의사 | 형 | 블록 8 시작에서 생존 | 배정 |
    |---|---|---|---|---|
    | rp | 68 | 포인터(매개변수) | 예 | 24 |
    | inst | 69 | u_int | 예 | 17 |
    | do_y | 70 | int | 예 | 19 |
    | regs | 71 | 포인터 | 예 | 21 |
    | sp | 72 | 포인터 | 예 | 20 |
    | rd | 73 | u_int | 예 | 22 |
    | rs1 | 74 | int | 예 | 16 |
    | rs2 | 75 | int | 아니오(블록 8 에서 설정) | 10 |
    | rv | 76 | int | 아니오 | 8 |

  - `res`·`val` 은 메모리(프레임)라 레지스터 후보가 아닙니다.
- **이미 해 본 꼴**: §1012 v05(`rs2 = inst << 19; rs2 >>= 19;`)는 임시값 없이 75 에 바로 넣었고, 남은 다섯 낱말이 p05 와 같았습니다. v05 의 실제 덤프가 있습니다(`08_build/runs/m4p1012-v01/out/v05/`). 거기서 75 는 참조 12·수명 31·죽음 8 입니다(d01 은 10·30·8).

### 1015.2 방법
**가 단계(실기 없음)**
1. **후보 세우기**: 블록 8 시작에서 살아 있지 않은 정수 변수만 "임시값을 담을 변수" 후보가 됩니다. 그런 변수는 `rs2` 와 `rv` 둘뿐입니다.
   - 살아 있는 변수에 담으면 그 값이 덮여 코드가 바뀌므로 뺍니다.
   - 설정 전 사용(1200–1204)으로 전역을 만드는 꼴은 읽기 코드가 더 생기므로 뺍니다.
   - 시프트를 갈래 앞 블록으로 옮기는 꼴은 원본의 낱말 자리(sll 이 `be` 뒤 156)와 맞지 않으므로 뺍니다.
   - 후보 꼴은 다음 둘입니다.
     - A1(`rv`): `rv = inst << 19; rs2 = rv >> 19;`
     - A2(`rs2`, 맞추기용): v05 와 같은 꼴.
2. **바꾼 입력 만들기**(`scratch/p1015/subst1015.py`): d01 `.lreg` 의 `simulate_unimp` 조각에서
   - insn 96·97 의 `(reg:SI 90)` 을 후보 변수의 의사 레지스터로 바꾸고, 죽음 메모도 그에 맞춥니다.
   - 레지스터 줄 셈(참조·수명·죽음)은 규칙으로 고칩니다.
     - A1: 76 의 참조 +2, 수명 +2(90 의 수명), 죽음 +1.
     - A2: 75 의 참조 +2, 수명 +1, 죽음 그대로. 이 규칙은 v05 의 실제 줄(12·31·8)과 맞아야 합니다.
   - 블록 경계·시작 생존은 그대로 둡니다. 90 은 블록 8 안에서만 살기 때문입니다.
   - 이 고침은 flow 의 셈을 다시 하는 것이 아니라 근사입니다. 그래서 맞추기(3)로 시험합니다.
3. **맞추기 관문(A2)**: 바꾼 d01 입력을 §1013 지역 모형 → §1014 전역 모형으로 돌린 배정이 v05 실제 덤프의 배정(`Register dispositions`)과 모든 의사 레지스터에서 같아야 합니다. 의사 번호는 v05 에서 90 뒤가 하나씩 당겨지므로, 짝은 insn 의 위치로 맞춥니다. 어긋나면 A1 은 판정하지 않고 멈춥니다.
4. **A1 셈**: 같은 방법으로 A1 의 배정을 셉니다. 판정은 다음과 같습니다.
   - "원본 배정" = sll 대상과 sra 입력이 9, 75 가 10, 그 밖의 배정이 d01 과 같음.
   - 그 밖의 배정이 바뀌면 다른 낱말도 바뀌므로 원본이 아닙니다.
5. 두 caller-save 설정 모두로 셉니다.

**나 단계(가 단계에서 A1 이 원본 배정일 때만)**
- 실기 변형 run(새 run ID `m4p1015-v01`, §1012 의 꼴)으로 A1 을 RTL 덤프와 함께 컴파일하고, `_simulate_unimp` 바이트와 나머지 함수의 변화를 봅니다.
- 도구와 run 의 자세한 계획은 가 단계 결과를 적은 뒤 따로 쓰고, 코딩 전에 codex 교차검토를 다시 받습니다. 가 단계에서 A1 이 원본이 아니면 실기 run 없이 멈추고 여쭙니다.

**검증과 보고**
- `scratch/p1015/verify1015.py`(입력 해시, 바꾼 입력의 insn 변화가 두 insn 뿐인지, 맞추기·A1 재실행 = 저장 출력, 계획·결정 줄, git 상태).
- 앞 검증기 verify1014 의 예측은 **17/18** 입니다. BAD 는 "V8b DECISIONS last row D352" 하나입니다(D353 이 더해짐). git 상태의 경로 집합이 지금과 같을 때만 이 예측이 맞습니다.
- 1015.5 에 결과를 적고 HANDOFF·메모리를 갱신합니다.

### 1015.3 하지 않는 것
- 가 단계에서는 실기 run, 변형 run, p06, 09 기록, 10 도구를 만들지 않습니다. 07·`stage_sparc.py`·앞 도구·앞 기록은 바꾸지 않습니다. 커밋하지 않습니다.
- GCC 글을 추적 파일에 옮기지 않습니다. SunOS·Linux 글은 보지 않습니다.
- 모형 결과만으로 소스 꼴을 채택하지 않습니다. 채택은 바이트 비교 뒤 사용자 결정입니다.
- `fix_addr` 는 이번 범위가 아닙니다.

### 1015.4 codex 교차검토(gpt-6.2-sol·medium, 읽기 전용, 2026-12-18, 1015.1–1015.3 코딩 전; 회신은 입력일 뿐이며 주장마다 다시 열어 봄)
내 오류(먼저): 1015.2 의 A1 판정 규칙이 스스로 모순이었습니다. "sll 대상이 9" 이면서 "그 밖의 배정이 d01 과 같음" 을 함께 요구했는데, A1 에서 sll 대상은 `rv`(76) 자신입니다. 76 은 d01 에서 8 이므로 둘을 함께 만족할 수 없습니다. 아래 5 로 고쳤습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 1. 전역이 되는 네 곳은 맞지만 지역 조건 목록은 덜 됨: setjmp 에서 사는 값, 루프 깊이 가중, `update_equiv_regs` 의 복사 최적화가 죽음 수를 바꿀 수 있음; 그래도 d01 의 90 을 비지역으로 만드는 길은 못 찾음 | `flow.c` 1255–1262(setjmp 에서 사는 값은 `reg_basic_block = -1`·수명 -1), `local-alloc.c` 406–408(`update_equiv_regs` 호출), `global.c` 384–392(수명 -1 은 전역 대상도 아님) | ⚖️ 사실은 받음. trap.c 에 setjmp 가 없어 이 함수에는 해당하지 않으며, 1015.1 에 적음 |
| 2. 후보는 `rs2`·`rv` 뿐이 맞으나, 새 변수가 시프트 값과 뒤의 다른 수명(`rv` 의 호출 결과)을 함께 맡는 꼴도 있음 | 그 꼴은 `rv` 의 모든 쓰임을 맡아야 하므로(스위치 뒤 비교·반환이 변수 하나를 읽음) RTL 이 A1 과 같습니다. 아래 5 의 바이트 전제로 함께 빠집니다 | ⚖️ 받되 A1 과 같은 것으로 처리 |
| 3. 셈 고침은 고정 RTL 에서 맞음: A1 은 76 이 참조 12·수명 25·죽음 2, A2 는 +2·+1·그대로(같은 명령에서 설정되면 REG_DEAD 를 만들지 않음); A1 은 실제 컴파일에서 RTL 자체가 달라질 수 있음 | `flow.c` 2063–2073(설정마다 참조·수명 더함), 2499–2533(같은 명령에서 설정되면 죽음 메모를 만들지 않음) | ✅ (가 단계의 모형 셈은 아래 5 때문에 돌리지 않음) |
| 4. A2 맞추기는 배정만 보면 약함: d01 과 v05 의 실제 배정은 90 을 빼고 번호를 당기면 이미 같음 | python: d01 배정 26 개에서 90 을 빼고 90 뒤 번호를 1 당기면 v05 배정 25 개와 같음(`scratch/p1015/_v05-vs-d01-disp.out`, 차이 0) | ✅ 맞추기가 약함을 받음(모형을 돌린다면 차례·충돌·선호까지 맞대야 함) |
| 5. A1 에서 시프트를 담은 76 은 모든 쓰임에서 한 레지스터를 받으므로, 9 를 받으면 호출 결과·비교·반환의 낱말도 바뀜 | 원본 낱말(python, `scratch/p1015/pre1015.py` → `_pre1015.out`): `rv` 는 364·588 `subcc %o0,1`, 604 `or %g0,%o0,%i0` 로 %o0; `rs2` 는 200 `ld [%fp-20],%o2`, 340 `or %g0,%o2,%o1` 로 %o2; 시프트 대상은 156 `sll %l1,19,%o1`. 한 의사 레지스터는 한 하드 레지스터를 받습니다(`global.c` 1167 `reg_renumber[...] = best_reg`) | ✅ 받음: 계획을 고침(아래) |

**계획 고침(코딩 전)**: 1015.2 가 단계 앞에 **바이트 전제**를 둡니다.
- 시프트 값을 담는 변수는 함수 안의 모든 쓰임에서 같은 레지스터에 있어야 합니다. 그 레지스터는 원본에서 시프트 대상인 %o1 이어야 합니다.
- 원본 낱말로 후보 변수의 레지스터를 읽어, %o1 이 아니면 그 후보는 모형 셈 없이 뺍니다.
- reload 가 그 값을 메모리로 내보내는 길은 읽기·쓰기 낱말을 더합니다. 원본 `_simulate_unimp` 는 우리 것과 길이가 같고(672 B), §1011 의 L1 비교에서 다른 낱말은 156·164 두 개뿐이라 그 길은 빠집니다(reload1.c 는 들이지 않아 원문으로 확인하지는 않음).
- 남는 후보가 없으면 2–5(바꾼 입력, 맞추기, A1 셈)를 돌리지 않고 멈춥니다.

### 1015.5 결과(2026-12-18, 실기 run 없음, 07·09·10 변경 없음, 커밋 없음)
- **바이트 전제**(`scratch/p1015/_pre1015.out`, 대조 8/8 OK):
  - 원본에서 `rv` 는 %o0(364·588 `subcc %o0,1`, 604 `or %g0,%o0,%i0`), `rs2` 는 %o2(200 `ld [%fp-20],%o2`, 340 `or %g0,%o2,%o1`)에 있습니다.
  - 시프트 대상은 %o1(156)입니다. 두 후보 모두 %o1 이 아니므로 A1·A2 는 원본 낱말을 낼 수 없습니다.
  - A2 는 §1012 v05 의 실제 결과(같은 다섯 낱말)와도 맞습니다.
- **결론**: 소스 변수에 임시값을 담아 전역 값으로 만드는 꼴은 `simulate_unimp` 에서 원본 바이트를 낼 수 없습니다.
  - **정정(§1016.1)**: 이 결론은 지나쳤습니다. 맞는 범위는 기존 변수 `rv`·`rs2` 까지입니다. 다른 블록의 쓰임이 combine 에서 사라지는 새 변수는 보지 않았습니다.
  - d01 에서 %o1(9)을 받은 의사 레지스터는 81·112·116 셋이고, 셋 모두 `reg/v` 표시가 없는 컴파일러 임시값입니다(`scratch/p1015/_in9.out`; 112 는 스위치 색인 `add %o0,-10,%o1`, 212). 소스 변수로 잡을 수 있는 값이 아닙니다.
  - 남는 길은 컴파일러가 만드는 임시값 자체가 둘 이상의 블록에서 쓰이거나 죽음 수가 1 이 아닌 경우입니다. 그런 소스 꼴은 이번에 세우지 못했습니다.
- 계획대로 2–5(바꾼 입력, 맞추기, A1 셈)와 나 단계(실기 run)는 돌리지 않았습니다.
- 검증: `scratch/p1015/verify1015.py` 와 앞 검증기 verify1014(예측 17/18) 결과는 1015.6 에 적습니다.

### 1015.6 검증(2026-12-18)
- `scratch/p1015/verify1015.py` = **13/13** (`_verify1015.out`).
  - 원본 이미지에서 `_simulate_unimp`(672 B)의 일곱 낱말을 비트 필드로 따로 풀어, 시프트 %o1, `rs2` %o2, `rv` %o0 를 확인했습니다.
  - 그 밖의 검사: stab 짝, 블록 8 시작 생존, %o1 의 의사 레지스터 셋, d01·v05 배정, 덤프 해시(§1014 고정값), 계획·결정 줄(덧붙이기만), run 없음, git 상태 23 경로.
- 앞 검증기 verify1014 = **17/18** (`scratch/p1015/_verify1014-post1015.out`), BAD 는 예측한 "V8b DECISIONS last row D352" 하나입니다.
- 다음 걸음은 사용자 결정입니다.

## 1016. M4-SPARC-86 — D354: trap 즉치 블록의 임시값을 "흔적 없이 전역" 으로 만드는 소스 꼴(코딩 전 계획, 2026-12-18; 07 불변, 실기는 컴파일만)

### 1016.1 사실과 §1015 정정
- **정정(내 오류)**: §1015.5 의 "소스 변수에 임시값을 담아 전역 값으로 만드는 꼴은 원본 바이트를 낼 수 없다" 는 지나쳤습니다.
  - 그 논증은 마지막 코드에 남는 쓰임만 셌습니다. 맞는 범위는 "기존 변수 `rv`·`rs2` 로는 안 된다" 까지입니다.
  - `reg_basic_block` 은 `flow.c` 에서만 쓰입니다(들인 파일 grep: 1204·1241·1261·1299–1301·1428·2058–2061·2494–2497). flow 는 combine 앞의 패스입니다. 다른 블록의 쓰임이 combine 에서 다른 명령에 합쳐져 사라져도 전역 표시는 남을 수 있습니다(추정; combine.c 와 toplev.c 는 들이지 않음).
  - 저장소의 `.lreg` 덤프 75 개에서 "전역인데 남은 참조가 한 블록뿐" 인 의사 레지스터는 0 개였습니다(`scratch/p1016/stale1016.py`, `_stale-all.out`). 반증은 아니지만 실례도 없으므로 컴파일로 시험해야 합니다.
- **원본의 갈래 조건**은 두 함수가 같은 꼴입니다: `srl inst,13,%o0`·`andcc %o0,1`·`be`(simulate_unimp 140–148, fix_addr 160–168). 조건을 변수 x 에 담아도 x 의 설정과 비교가 `andcc` 로 합쳐지면 바이트에 남지 않습니다.
- **fix_addr 원본**: 172 `sll %l0,19,%o1`, 176 `ld [%fp-12],%o0`, 184 `sra %o1,19,%o1`, 공통 236 `add %o1,%o0,%i0`.
  - §1014 H2a–c 는 sll·sra 임시값이 두 의사 레지스터일 때만 보았습니다. 한 변수에 `x = inst << 19; x >>= 19;` 하는 꼴(한 의사 레지스터, §1012 v04)이 전역인 경우는 보지 않았습니다.

### 1016.2 방법
**가 단계(실기 없음)** `scratch/p1016/hyp1016.py`
1. G1: §1012 v04 덤프의 `fix_addr`(한 의사 레지스터)에서 그 값의 지역 판정만 끄고 §1013 → §1014 모형을 돌립니다. 끄지 않은 셈이 v04 실제 배정과 같아야 합니다(기준).
2. G2: d01 `simulate_unimp` 의 90 은 §1014 H1 로 이미 %o1 입니다.
3. 사라진 쓰임이 참조 수와 수명에 남는지 모르므로, 참조 +0..+3, 수명 +0..+4 의 격자로 모두 셉니다. 두 caller-save 설정도 모두 셉니다.
4. 두 함수 모두 격자의 어느 점에서도 원본 배정이 아니면 실기 없이 멈춥니다.

**나 단계(실기 컴파일 한 번, run `m4p1016-v01`)**
1. 변형은 p05 `trap.c` 에서 두 함수 안의 줄만 바꿉니다. 새 변수 하나(`register int`)를 더합니다.

   | 변형 | simulate_unimp | fix_addr |
   |---|---|---|
   | v01 | `x = (inst >> 13) & 1; if (x) { x = inst << 19; rs2 = x >> 19; }` | 같은 조건; `x = inst << 19; x >>= 19; addr = x + rs1val;` |
   | v02 | v01 과 같되 `x >>= 19; rs2 = x;` | 같은 조건; `x = inst << 19; addr = (x >> 19) + rs1val;`(H2a 대조) |
   | v03 | x 를 레지스터 번호로: `x = (inst >> 14) & 31`, `x = inst & 31` 을 호출 인자로 넘김; 즉치 쪽은 v01 | 같은 꼴; 즉치 쪽은 v01 |
   | v04 | 번호 변수를 `else` 쪽에서만 씀; 즉치 쪽은 v01 | 같은 꼴; 즉치 쪽은 v01 |

2. 도구는 scratch 전용 `scratch/p1016/trf1016.py` 입니다. `m4_sparc_trd.py` 를 import 하고(파일은 바꾸지 않음) run ID·경로·표시·줄 한도(40)만 이 절의 것으로 바꿔 끼웁니다. 관문·자료 검사·L1·판정은 그대로입니다.
3. 실기 스크립트 `scratch/p1016/run1016.sh` 는 `run1012.sh` 꼴입니다(LOCK·gnfsd·지문 앞뒤 검사).
4. 판정은 변형 객체의 바이트로만 합니다. 비교를 두 번 돌려 같은지 봅니다. 덤프에서 x 가 `in block` 없이 남았는지와 배정을 읽어 기제를 확인합니다.
5. 두 함수가 서로 다른 변형에서만 맞으면, 맞는 꼴끼리 합친 변형으로 run `m4p1016-v02` 를 한 번 더 할 수 있습니다. run 은 이 둘까지입니다.
6. 지지되는 변형이 있으면 글 후보일 뿐입니다. §1011 순서의 p06(세 단위) 확인과 07 채택은 따로 계획하고 사용자 결정을 받습니다.

**검증**: `scratch/p1016/verify1016.py`(원본 낱말을 직접 읽어 변형 객체와 비교, 덤프 사실, 글 규칙, 지문, 문서, git). 앞 검증기 verify1015 는 **12/13** 을 예측합니다(BAD 는 D353 마지막 줄 검사 W8c).

### 1016.3 하지 않는 것
- 07·`stage_sparc.py`·앞 도구·앞 기록은 바꾸지 않습니다. 09 기록과 10 도구는 만들지 않습니다(p06 계획에서 정함). 커밋하지 않습니다.
- GCC 글을 추적 파일에 옮기지 않습니다. SunOS·Linux 글은 보지 않습니다. 변형의 변수 이름은 제가 지은 것이며 원본 이름이라는 뜻이 아닙니다.

### 1016.4 codex 교차검토(gpt-6.2-sol·medium, 읽기 전용, 2026-12-18, 코딩 전; 회신은 입력일 뿐이며 주장마다 다시 열어 봄)

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 1. 남는 전역 표시는 그럴듯하고 §1015.5 정정은 맞음; "남는 길은 컴파일러 임시값뿐" 이라는 줄도 고칠 것; sched·combine·패스 차례는 원문이 없어 미확인 | `local-alloc.c` 에 `reg_basic_block[…] =` 대입 0(grep), 1051 은 읽기만; 쓰기는 `flow.c` 뿐 | ✅ 그 줄도 이 절로 바꿔 읽음 |
| 2. `stale1016.py` 는 거르기일 뿐: 낡은 시작 생존 때문에 빠지는 것, 호출 인자 무시, flow 블록 수를 요구하지 않음 | 스크립트 줄을 다시 읽음(시작 생존이면 건너뜀) | ✅ 0 개 결과를 근거로 쓰지 않음; 변형에서는 flow → combine → lreg 로 같은 값을 따라감 |
| 3. v01 이 가장 강함: 조건의 `and` 는 combine 에서 비교로 합쳐짐 | d01: `.flow` insn 92 `89 = 88 & 1`, 93 비교; `.combine` 에서 92 없음, 93 이 `*cmp_zero_extract`; `sparc.md` 2944–2959 가 `andcc` 를 냄 | ✅ |
| 4. v03·v04: `inst & 31` 은 combine 에서 바로 %o2 설정으로 합쳐짐; CSE 가 먼저 없앨 수도 있음 | d01: `.flow` insn 103 `91 = 69 & 31`, `.combine` insn 110 `%o2 = 69 & 31`; 첫 호출도 64 → 71 로 같음 | ✅ |
| 5. 격자의 모든 점에서 두 함수가 원본 배정 | 내 `hyp1016.py` 로 다시 셈(1016.5) | 결과는 1016.5 |
| 6. 바꿔 끼우기만으로 부족: 기본 인자 `limit`, 표시 글, `_parse_check.cmd`, 계획·결정 칸 | `m4_sparc_trd.py` 111·116·142·203·220·311·353·474·476 을 열어 봄 | ✅ 방식을 바꿈: 도구 글(SHA 고정)을 읽어 `1012`→`1016` 등 글자만 바꾸고(수를 단정) 실행 |
| 7. `dump_lines` 는 덤프가 없어도 계속함; 기제를 말하려면 덤프를 요구할 것 | 266–275 줄(`missing` 을 적고 계속) | ✅ 검증기가 변형마다 덤프 13 개를 요구 |
| 8. 대조 변형: 조건에만 쓰기, 즉치에만 쓰기, `int x`; 시프트는 `(int)(inst << 19)` 로 | 즉치에만 쓰는 꼴은 §1012 v04·v06 으로 이미 해 봄(지지 안 됨) | ⚖️ 조건에만(v05), `register` 없이(v06) 둘을 더함 |

**계획 고침**: 변형은 여섯입니다. v05 = 조건에만 x, 즉치는 p05 식(대조). v06 = v01 에서 `register` 없는 `int x`. "지지" 는 객체 전체 판정으로만 부르고, 함수 하나의 일치는 합친 변형을 고르는 데만 씁니다.

### 1016.5 결과(2026-12-18, 실기 컴파일 run `m4p1016-v01` 한 번, 07·09·10 변경 없음, 커밋 없음)
- **오류(먼저)**: §1015 의 결론이 지나쳤습니다(1016.1 의 정정). 그 결론대로 멈췄다면 이 꼴을 놓쳤을 것입니다.
- **가 단계**(`_hyp1016.out`): 끄지 않은 셈 = 실제 덤프. 지역 판정을 끄면 두 함수 모두 격자 40/40 점에서 원본 배정, 다른 배정 변화 0.
- **나 단계**(비교 두 번 같음, `cmp-v01-1.json`):

  | 변형 | simulate_unimp | fix_addr | trap 단위 판정 |
  |---|---|---|---|
  | v01 조건 변수를 시프트에 다시 씀 | 같음 | 같음 | **지지(OBJECT_MATCH, 21/21)** |
  | v02 v01 과 시프트 나눔이 다름 | 같음 | 172·176·184 다름 | 지지 안 됨 |
  | v03 레지스터 번호 변수(두 호출) | 같음 | 같음 | **지지** |
  | v04 레지스터 번호 변수(`else` 쪽만) | 같음 | 같음 | **지지** |
  | v05 조건에만 x(대조) | 156·164 다름 | 172·176·184 다름 | 지지 안 됨(p05 와 같음) |
  | v06 v01 에서 `register` 없음 | 같음 | 같음 | **지지** |

- **기제**(덤프, `_verify1016.out`): 지지된 변형의 x 는 flow 에서 둘 이상의 블록에 있고, lreg 에서는 즉치 블록 하나에만 남지만 블록 표시는 전역이며 %o1 을 받습니다. v05 의 시프트 값은 처음부터 한 블록이라 지역으로 %o0 을 받습니다. v02 의 fix_addr 는 §1014 H2a 의 예측(전역이어도 %o0)과 같습니다.
- **한계**:
  - 네 꼴이 모두 같은 바이트를 내므로 바이트로는 원본의 글을 정할 수 없습니다. 변수 이름도 제가 지은 것입니다.
  - 탐침 경로에서 T1 단위 하나만 컴파일했습니다. §1011 의 세 단위(T1·T2)와 실제 경로는 p06 에서 확인해야 합니다.
- **권고**: p06 의 글은 v01 입니다. 지지된 꼴 가운데 p05 에서 바뀐 줄이 v06 과 함께 가장 적고(20), 주변 변수의 `register` 꼴과 맞습니다.
- 다음 걸음(p06, 07 채택, 커밋)은 사용자 결정입니다.

### 1016.6 검증(2026-12-18)
- `scratch/p1016/verify1016.py` = **14/14** (`_verify1016.out`). 도구의 판정을 부르지 않고, 객체의 재배치 아닌 낱말을 원본 이미지와 직접 맞대고 덤프의 기제를 따로 따라갔습니다. 재배치와 자료는 도구의 L1 판정을 읽었습니다.
- 앞 검증기 verify1015 = **12/13** (`_verify1015-post1016.out`), BAD 는 예측한 W8c 하나입니다.

## 1017. M4-SPARC-87 — D355: trap 조각 §1011 되풀이 p06(세 단위, 실제 경로)(코딩 전 계획, 2026-12-18; 07 불변, 실기는 컴파일만)

### 1017.1 사실
- §1016 의 v01 은 탐침 경로의 trap 단위(H+T)에서 OBJECT_MATCH 21/21 이었습니다(`scratch/p1016/cmp-v01-1.json`, `_verify1016.out`).
- §1011 은 상한 20 가운데 p01–p05 다섯 번을 썼고, p06 의 스테이지·명령·run·등록은 없습니다.
- §1011 도구 `m4_sparc_trm.py`(1230a0fa)와 `scratch/p1011/run1011.sh` 는 p06 을 그대로 받습니다(번호 01–20). 둘 다 바꾸지 않습니다.
- 단위: trap = 머리+H+T(꼴 T1), traph = 머리+H 와 trapt = 머리+T(꼴 T2). 경로는 `src/machdep/sparc/{trap,traph,trapt}.c` 입니다.

### 1017.2 방법
1. **글**(`scratch/p1017/mk_p06.py`): p05 의 `parts` 를 옮겨 두 곳만 바꿉니다(바꾼 수 단정).
   - `H.body` 의 `simulate_unimp`, `T.body` 의 `fix_addr` = §1016 v01 의 글. `head.c` 는 p05 그대로입니다.
   - 붙인 trap 단위의 글이 `scratch/p1016/iter/v01/trap.c` 에서 표시 주석 한 줄을 뺀 것과 바이트째 같아야 합니다.
2. **실기**: `stage 06` → `cmd 06` → `run1011.sh 06`(LOCK·gnfsd·지문 앞뒤 검사) → `compare 06`. 컴파일만 합니다.
3. **판정**: 도구의 관문·자료·L1 을 그대로 씁니다. 세 단위가 모두 지지되면 비교를 두 번 더 돌려 바이트째 같음을 봅니다. 하나라도 지지되지 않으면 차이를 적고 멈춰 여쭙니다.
4. **기록**(지지될 때): 1011.2·1012.2 의 8 이 정한 `09_validation/reconstruction/m4-sparc-trm-1011-20261218.json` 을 남깁니다(`scratch/p1017/record1017.py`). p01–p06 의 비교 SHA·점수, `iter.tsv` SHA, §1016 run 의 비교·변형 글 SHA, 한계를 담습니다. `iter.tsv` 에 p06 줄을 더합니다.
5. **독립 검증** `scratch/p1017/verify1017.py`: trm·trd 를 부르지 않고 verify1012 의 Mach-O 읽기와 재배치 평가로 세 객체의 텍스트 전체와 `__data` 를 원본 자리에서 풀어 원본과 낱말마다 맞댑니다. 기호의 자리는 원본 기호표와 조각의 함수 자리에서 얻습니다.
6. 앞 검증기 verify1016 의 예측은 **12/14** 입니다(BAD 는 D354 마지막 줄 검사 D1, 새 09 파일로 24 경로가 되는 D2).

### 1017.3 하지 않는 것
- 07·`stage_sparc.py`·10 도구·앞 기록은 바꾸지 않습니다. 커밋하지 않습니다.
- 지지되어도 채택이 아닙니다. 07 채택(글의 이름·머리글 고지·T1/T2 선택·출처)은 따로 계획하고 사용자 결정을 받습니다.

### 1017.4 codex 교차검토(gpt-6.2-sol·medium, 읽기 전용, 2026-12-18, 코딩 전; 주장마다 다시 열어 봄)

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 1. 도구가 06 을 그대로 받음; `compare` 는 매번 새 `.json` 자리 | `m4_sparc_trm.py` `vid`(1–20)·`part`·`cand`·`cmd_stage`·`cmd_compare`(있으면 단정 실패), `run1011.sh` 의 번호 꼴; p06 자리 없음(ls, 등록 0) | ✅ |
| 2. 붙인 글 = v01 − 표시 줄; `T.body` 앞머리(선언·주석)는 p05 그대로 두고 함수만 옮길 것 | `mk_v01.py` 의 자르기(F0 은 `int\nfix_addr` 부터), `T.body` 1–8 줄(정적 선언과 주석) | ✅ 함수 구간만 바꿈 |
| 3. 기록은 꼴마다 판정·점수, 추가 비교 둘의 SHA, §1016 자료; 부분 지지일 때도 지지된 꼴은 비교를 되풀이; 독립 검증에 기록·스테이지·로그·지문·git 포함 | §1011.2 의 상한·지지 줄을 다시 엶(꼴마다, "둘 다 지지면 나눔을 정하지 못함") | ✅ 반영 |
| 4. 검증기는 단위마다 놓음을 달리하고(trapt 는 `_fix_addr` 자리), `bad` 를 따로 요구; COMMON `_master_cpu` 는 참조 없음 | `verify1012.py` `evaluate`(못 푼 대상은 `bad` 에만 들어감), `text_eval`(T0 고정) | ✅ 반영; `_master_cpu` 는 p06 객체에서 확인 |
| 5. verify1016 은 12/14 | `verify1016.py` 의 D1·D2 | ✅ |

### 1017.5 결과(2026-12-18, 실기 컴파일 run `m4p1011-sparc-p06` 한 번, 07·10 변경 없음, 커밋 없음)
- **세 단위 모두 지지**(비교 세 번 바이트째 같음, 018b9e5c):

  | 단위 | 꼴 | 텍스트 | `__data` | 함수 MATCH | L1 |
  |---|---|---|---|---|---|
  | trap(H+T) | T1 | 11,368 B | 3,222 B | 21/21 | OBJECT_MATCH |
  | traph(H) | T2 | 10,436 B | 3,222 B | 18/18 | OBJECT_MATCH |
  | trapt(T) | T2 | 932 B | 없음 | 3/3 | OBJECT_MATCH |

- §1011 은 여섯 번째 되풀이(상한 20)에서 지지로 끝났습니다. 기록은 `09_validation/reconstruction/m4-sparc-trm-1011-20261218.json` 입니다.
- **열린 채**:
  - T1 과 T2 가 둘 다 지지되므로 바이트로는 파일 나눔(한 파일인지 둘인지)을 정하지 못합니다.
  - 두 함수는 §1016 의 네 꼴이 같은 바이트를 내므로 원래 글을 정하지 못합니다.
  - 파일·구조체·필드·정적·변수 `x`·이름 없는 세 함수의 이름은 잠정입니다. COMMON 의 주인, 정적 연결, 링크, 부팅은 보지 않았습니다.
- 채택이 아닙니다. 07 채택은 사용자 결정입니다.

### 1017.6 검증(2026-12-18)
- `scratch/p1017/verify1017.py` = **21/21** (`_verify1017.out`). 세 객체의 텍스트와 `__data` 를 원본 자리에서 재배치까지 풀어 맞댔고, 다른 바이트와 못 푼 재배치가 0 입니다. 점프 표 46 낱말, 자료 포인터 48, 외부 정의의 자리도 원본과 같습니다. COMMON `_master_cpu` 는 세 객체 모두에서 참조가 없습니다.
- 앞 검증기 verify1016 = **12/14** (`_verify1016-post1017.out`), BAD 는 예측한 D1·D2 입니다.

## 1018. M4-SPARC-88 — D356: trap 조각 1(§1017 p06, 꼴 T1)을 SPARC 덮어쓰기 새 파일 `trap.c` 로 반영, 고지를 붙인 글을 먼저 탐침한 뒤 279 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-18; 실기는 컴파일만; §1009 꼴)

### 1018.1 사실(python; `scratch/p1018/facts1018.py` → `_facts.out`, `simil1018.py` → `_simil.out`, `lines1018.py` → `_lines.out`, `names1018.py` → `_names.out`, `calc1018.py` → `_calc.out`)
- **글**: p06 `trap.c` dc7b1950, 1,481 줄, 33,393 B = `head.c`(4d08699a, 143 줄) + `H.body`(398c1085) + `T.body`(204a32b8). 1–7 줄이 탐침 주석(2 줄에 ASCII 아닌 글자), 8 줄 빈 줄, 9 줄부터 import, 143 줄 MARK. 줄 끝 공백 없음.
- **객체**: `P1011p06__TR__trap.o`(028f11bf) `__text` 11,368(재배치 1,023)·`__data` 3,222(48), 외부 정의 29(함수 18·자료 11), 지역 `_sccsid`·`_done.44`·`_ua_getreg`·`_ua_putreg`·`_fa_getreg`, 미정의 64, COMMON `_master_cpu`(값 8). 바탕 run 의 116 객체가 같은 COMMON 을 가집니다(`kern/cpu_number.h`).
- **이름 충돌 없음**: 외부 정의 29 개를 바탕 279 객체가 정의하지 않습니다. 07 과 `m3p1009-stage` 에 `src/machdep/sparc/trap.c` 가 없습니다.
- **정정 — "참조 글 없음" 은 틀린 말입니다.** §1011.1 은 몸을 원본 바이트에서 쓴다고 했으나, 글을 재어 보면 일부는 07 i386 `trap.c`(Darwin 0.1 바탕 + NeXTMach u 영역)와 같은 줄입니다(주석·공백을 뺀 코드 줄 1,296 가운데 두 줄 이상 이어진 무리로 07 i386 89 줄, Darwin i386 35 줄, NeXTMach 25 줄; 서로 겹침).
  - `check_for_ast`: 07 i386 과 토큰 유사도 0.929, Darwin 0.1 i386 과 0.768.
  - `user_trap` 의 `T_AST` 고리(p06 540–562 줄), 신호 검사와 시간 셈(573–594·904–920 줄), `syscall` 의 `setjmp` 부분(794–804 줄), `unix_syscall_return` 의 오류 switch 와 끝 고리(813–830·848–852 줄)도 같은 무리입니다.
  - 나머지 함수(`badtrap`·`get_faulttype`·`check_fsr`·`kernel_trap`·`trap`·`indir`·`traceback`·`tracedump`·`showregs`·`ua_getreg`·`ua_putreg`·`getregaddr`·`do_unaligned`·`simulate_unimp`·`fix_addr`·`fa_getreg`)는 이어진 무리가 없습니다.
- **고지 선례**: m68k `trap.c`(D144)는 같은 두 함수의 틀 때문에 Darwin APSL·NeXT 1992 고지와 NeXTMach 고지를 함께 두고 `darwin01+nextmach+authored` 로 적었습니다. SPARC `fault_copy.c`(D341)는 `darwin01+authored` 로 APSL 고지와 "Modified" 줄을 두었습니다.
- **이름의 출처**: `X_FAULT_TYPE`·`FT_PROT`·`T_DATA_STORE`·`T_DATA_FAULT` 는 원본의 글에 있습니다. `T_UNIMP_INSTR`·`T_PRIV_INSTR`·`T_FP_EXCEPTION`·`T_TAG_OVERFLOW`·`T_DIV0` 은 SDK `mach/sparc/exception.h` 에도 있습니다. `SIMU_*`·`FT_INVALID`·`FT_PRIV`·`FT_TRANS`·`S_*`·`fr_*`·`pcb_*` 와 남은 `T_*` 일부는 01_resources 어디에도 근거가 없는 가칭입니다.
- **선례(계획 번호 이름)**: `unix_signal.c` 의 `p988_*`, `lebuffer.c`·`ledma.c` 의 `p991_*` 처럼 `p1011_*` 이름을 그대로 둡니다.
- **파일 이름**: 원본 자료의 `@(#)trap.c 2.69 93/06/30` 을 따릅니다. 이 글은 §1017 이 한 파일(T1)과 두 파일(T2)을 모두 지지했으므로 원래 나눔의 증명이 아닙니다. T2 의 뒤쪽에 따로 된 표지가 없으므로 T1 을 고릅니다(단서).
- **바탕**: `m3p1009-cc`(556 RUN·279 EXPECT, 마지막 `V1009__S4_047__pcb.o`, cmd fbefdaef), `m3p1009-stage`(931·replaced 73·added 49, manifest 3229f6c6), 관문 87, `stage_sparc.py` 1af4ba2b(4,242 줄), 시험 c8b20a3a(4,920 줄·97 개), PROVENANCE 331f3987(1,386), MODIFICATIONS c5aed952(921), README 3bfa1754(줄바꿈 60), 장부 552(OBJECT_MATCH 491·CBI 61), 회귀 113, `__bss` 있는 객체 36, 지문 999e6571.
- **예측**(`_calc.out`): 스테이지 932·replaced 73·added 50·사전 검사 3, 관문 88(새 `sparc1009`), RUN 558·EXPECT 280(새 줄 556–557, 열쇠 S4_048), 장부 570 = OBJECT_MATCH 509 + CBI 61(이름 있는 함수 18; 이름 없는 셋은 따로 목록), `SPARC_C` ≤1018 89, 허용 계획 75, 시험 98, 회귀 114, PROVENANCE 1,387·MODIFICATIONS 922, README 토큰 72. 앞 검증기 verify1017 은 19/21(BAD: D355 마지막, git·07 에 trap.c 없음).

### 1018.2 방법(§1009 꼴, 단위 하나)
1. **n01 글**(`scratch/p1018/make_n01.py` → `scratch/p1018/n01/trap.c`): 새 머리 = Darwin i386 `trap.c` 1–23 줄의 APSL 고지(바이트 그대로) + "Modified 2026-12-18" 줄 + 같은 파일 25–34 줄 NeXT 1992 고지 + NeXTMach 고지(m68k `trap.c` 꼴) + SPARC 설명 주석(함수별 출처, 파일 나눔·이름·두 함수의 글이 정해지지 않음). 그 뒤는 p06 8–1481 줄에서 MARK 줄만 뺀 것입니다. 단정: 코드(주석·빈 줄 뺌)가 p06 과 같음, 머리 뒤 줄이 바이트째 같음, ASCII, 설명 주석 80 열 이하, "Plan 1011 probe" 없음, 고지 줄이 원문과 바이트째 같음.
2. **고지 탐침**: 새 도구 `m4_sparc_trn.py`(`m4_sparc_pcn.py` 바탕, 판정 함수는 `m4_sparc_trm.py` 를 부름). 스테이지 `m4p1018-n01-stage`(932), run `m4p1018-sparc-n01`(RUN 2·EXPECT 1; p06 명령 0–1 에서 출력 이름만 바꿈). 조건: supported, OBJECT_MATCH, `data_check`, 코드 뷰와 로그가 p06 과 같음, stderr 빔, 상태 0, COMMON 이 정확히 `[['_master_cpu', 8]]`·외부. 비교 두 번 같음. 거짓이면 기록을 쓰고 종료 1, 멈춤. 기록 `m4-sparc-trn-1018-20261218.json`.
3. **07 기록**(`scratch/p1018/write1018.py`; 단정 → 보존본 → 쓰기): `07_kernel/v183.34/sparc/src/machdep/sparc/trap.c` = n01(644), PROVENANCE 한 행(`darwin01+nextmach+authored`, 줄 범위, 고지), MODIFICATIONS 한 행, README 46 번 항목 끝 한 문장, 06 기록 `06_reconstruction/evidence/sparc-trap.md`.
4. **`stage_sparc.py`**: §1009 와 같은 다섯 자리(`SPARC_C` 1018, `STAGE_1009`·`TRAP1018`·`precheck_1018`, `ts`/`pre` 사슬, 관문 `(1009, STAGE_1009)`, 허용 계획) 와 머리 문단. 시험 `test_precheck_1018`. `--dry` 먼저.
5. **스테이지·관문**: `m3p1018-stage`, `stage_sparc.py --plan 1018 gates 08_build/artifacts/m3p1018/gates`. 돌리기 전에 출력과 `m3p1018-g1x*` 가 없음을 봅니다.
6. **재컴파일** `m3p1018-cc`: `m3p1009-cc` 줄(접두만 바꿈) + n01 두 줄(출력 `V1018__S4_048__trap.o`).
7. **반영 비교** 새 도구 `m4_sparc_tradopt.py`(`m4_sparc_pcadopt.py` 바탕), 두 번 같음. 279 객체 파일째 같음·로그 0–555 같음·`__bss` 집합 36 같음, 새 객체는 2 의 조건과 n01·p06 코드 뷰. 받아들임 열쇠는 §1009 와 같은 11 개이며 `provenance_ok` 는 APSL 고지를 요구하고 `note_ok` 는 고지가 파일에 있음을 봅니다. `decision_ok` 는 D349·D355·D356. 기록 `m4-sparc-tr-adopt-20261218.json`.
8. **시험·회귀·검증**: 새 도구 시험 둘(음성 사례 포함), 회귀 114(기준은 §1009 회귀 결과, 1009 는 반영 기록), 독립 검증 `scratch/p1018/verify1018.py`(새 도구를 부르지 않고 반영 객체의 재배치를 원본 자리에서 풂; 고지 줄을 참조 원문과 맞댐), verify1017 예측 19/21.

### 1018.3 하지 않는 것
- 링크·부팅·커밋. 앞 도구·기록 변경. p06 의 코드 변경(이름 바꿈 포함). T2 두 파일 꼴 반영.
- SunOS·Linux 글을 보는 일(D237·D055).

### 1018.4 codex 교차검토(gpt-6.2-sol, 읽기 전용, 코딩 전) 판정과 계획 고침
제 쪽 잘못 셋을 먼저 적습니다. (가) 1018.1 은 904–920 줄을 `user_trap` 쪽 무리로 적었으나 `machcall`(863 줄부터)입니다. `machcall` 의 번호 검사·`kern_invalid`·표 찾기는 Darwin i386 `mach_kernel_trap`(591–611 줄)과 같은 차례인데 목록에 없었습니다. (나) `setjmp` 무리는 794–804 가 아니라 793–802 줄입니다(804 줄은 다음 선언). (다) APSL 고지의 5·13·21 줄에는 줄 끝 공백이 있어 "끝 공백 없음" 단정은 고지 밖에만 걸어야 합니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 글·객체·바탕 수치가 맞음 | `_facts.out` A·B·C·E·F·G 절(제 python 출력)과 같음 | ✅ 사실 |
| 2 | 함수 출처 목록이 빠졌거나 틀림(machcall, setjmp 범위); 줄 무리 재기는 저작 독립의 증명이 아님 | p06 745·805·863·793–805 줄, 07 i386 599–620·700–722 줄, Darwin i386 591–611 줄 열람 | ✅ 채택: 아래 출처 표, "나머지는 무리가 없음" 은 재기 결과로만 적음 |
| 3 | 고지와 부류가 선례와 맞음; 고지의 끝 공백을 지킬 것 | PROVENANCE 639·1191·1383 행, m68k `trap.c` 1–23·27–36 줄이 Darwin 1–23·25–34 와 바이트째 같음(python), 끝 공백 줄 5·13·21 | ✅ 채택 |
| 4 | trm 은 `'06'` 을 받고 6 RUN/3 EXPECT, 열쇠 TR; 기록 모양이 다름(세부 고정값은 비교 JSON 의 `summary.units.trap`) | `m4_sparc_trm.py` 전문 열람, 기록 1011 의 `iterations.p06` 열쇠 출력 | ✅ 채택: 여섯 줄을 얼린 cmd 와 맞춘 뒤 0–1 을 씀; 기록 1009·1011·1012 와 p06 비교를 고정 |
| 5 | 이름 있는 18 개와 이름 없는 셋을 따로; README 토큰 72; 고지는 묶음째 비교 | `m4_sparc_pcadopt.py` 해당 함수 열람 | ✅ 채택 |
| 6 | 예측과 고칠 자리가 맞음; verify1017 은 지금 20/21, 반영 뒤 19/21 | `stage_sparc.py` 391·2088·2490·2491·4037·4225 줄 출력, verify1017 다시 실행(20/21, BAD = D355 마지막) | ✅ 사실 |
| 7 | 실패 처리와 독립 검증을 넓힐 것(점프 표 46, 자료 포인터 48, 끝 2 B, 기호 집합, 음성 사례) | `runn01.sh`·`run1009.sh`·`verify1017.py`·`verify1009.py` 열람(멈춤 처리는 이미 있음; pcb 검증은 자료 재배치 0 을 가정) | ✅ 채택 |

**출처 표**(파일 머리·PROVENANCE 에 씀; 나머지 함수는 참조와 이어진 같은 줄 무리를 찾지 못했고 원본 바이트에서 씀)

| SPARC 함수 | 참조(Darwin 0.1 i386 `trap.c` 는 07 i386 을 거침) |
|---|---|
| `check_for_ast`, `user_trap` 의 `T_AST` 고리와 신호 검사 | Darwin `check_for_ast`; u 영역 꼴은 07 i386(NeXTMach) |
| `machcall` 의 번호 검사·표 찾기 | Darwin `mach_kernel_trap` |
| `syscall` 의 `setjmp` 부분, `unix_syscall_return` 의 오류 switch 와 `NORMALRETURN` 갈래 | NeXTMach `unix_syscall`; 함수로 나눈 꼴은 07 i386 |
| `user_trap`·`machcall` 끝의 시간 셈(`addupc`)과 `csw_needed` | NeXTMach `trap`·`unix_syscall` |

### 1018.5 결과(2026-12-18; 반영 받아들임, 링크·부팅·커밋 없음)
- **고지 탐침 n01**: `scratch/p1018/n01/trap.c` b4651351, 1,544 줄, 35,857 B(머리 71 줄). 코드 1,296 줄이 p06 과 같습니다. run `m4p1018-sparc-n01` 상태 0·0, 비교 두 번 같음: supported, OBJECT_MATCH, 코드 뷰·로그 = p06, COMMON `_master_cpu` 8 외부. 새 도구 `m4_sparc_trn.py`(시험 7). 기록 `m4-sparc-trn-1018-20261218.json`(a46f654d).
- **07**: 새 파일 `07_kernel/v183.34/sparc/src/machdep/sparc/trap.c`(= n01, 644), PROVENANCE 1,387(`darwin01+nextmach+authored`), MODIFICATIONS 922, README 46 번 항목 끝 한 문장, `06_reconstruction/evidence/sparc-trap.md`(ec53aa04).
- **`stage_sparc.py`** 1af4ba2b → 47d2b29e(4,266 줄), 시험 986513b6(98 개 OK). 스테이지 `m3p1018-stage` 932·73·50·사전 검사 3/3. 관문 88 개 모두 참(새 것 `sparc1009`).
- **전체 재컴파일** `m3p1018-cc`: 558 개 상태 모두 0, 지문 같음. 비교 두 번 같음(b4054164): 받아들임 열쇠 11 개 모두 참, 279 객체가 `m3p1009-cc` 와 파일째 같고 로그 0–555 같음, `__bss` 집합 36 = 36, 새 객체 `V1018__S4_048__trap.o` 는 OBJECT_MATCH 이고 n01 객체와 파일째 같음. 새 도구 `m4_sparc_tradopt.py`(시험 11). 기록 `m4-sparc-tr-adopt-20261218.json`.
- **M4 장부 552 → 570**(OBJECT_MATCH 491 → 509, CBI 61). 이름 없는 세 함수는 주소로 따로 적었습니다.
- **회귀** 114 개 모두 OK. 조건은 §1009 와 같고, 순서대로 돌리던 것을 여덟 개씩 함께 돌렸습니다(비교 명령은 자기 출력만 씀).
- **열린 채**: 파일 나눔(T1·T2 둘 다 지지), `simulate_unimp`·`fix_addr` 의 원래 글, 가칭 이름, 링크와 부팅. `SIMU_*`·`fr_*` 같은 이름은 01_resources 에 근거가 없습니다.
- **제 실수**: §1011.1 의 "참조 글 없음" 과 1018.4 에 적은 셋. 스크립트 쪽은 도구 옮기기의 남은 낱말 단정 하나, 시험 글의 재배치 거르기 하나를 고쳤습니다(판정에 영향 없음).

### 1018.6 검증(2026-12-18)
- `scratch/p1018/verify1018.py` = **39/39**(`_verify1018.out`; 새 도구를 부르지 않음). p06·n01·반영 객체 셋의 텍스트와 자료를 원본 자리에서 재배치까지 풀어 다른 바이트 0, 점프 표 46·자료 포인터 48, 기호 집합과 자리, 고지 줄이 참조 원문과 바이트째 같음, 바탕 279 객체 파일째 같음을 봤습니다.
- 앞 검증기 verify1017 = **19/21**(`_verify1017-post.out`), BAD 둘은 예측대로입니다(D355 마지막, git·07 에 trap.c 없음).

## 1019. SPARC `authored` 파일의 출처 재기 — 읽기만(2026-12-18, D357)

### 1019.1 목적과 사실
- §1018 에서 trap 글의 "참조 글 없음"(§1011)이 사실이 아님을 찾았습니다. 같은 말을 적은 앞선 SPARC 파일은 재어 본 적이 없습니다. 이 계획은 **재고 읽기만** 합니다. 07, PROVENANCE, MODIFICATIONS, 앞선 기록과 도구는 바꾸지 않습니다. 고칠 것이 나오면 다음 계획에서 사용자 결정으로 합니다.
- 대상 1 차: `07_kernel/v183.34/sparc/` 108 개 가운데 출처 종류가 `authored` 인 53 개(52 개는 `origin/main` 에 있고 `pcb.c` 는 로컬). 2 차: 종류에 `authored` 나 `derived` 가 섞인 나머지 파일에서, 적지 않은 나무의 글이 있는지만 봅니다.
- 참조: `01_resources/upstream` 의 darwin01·nextmach·mach4·net2·bsd44lite·next-gcc-2.7.2 의 `.c .h .s .S .m`, 그리고 07 의 SPARC 밖 파일(거쳐 온 글을 찾으려는 것). **Mach4 안 경로에 `gpl` 또는 `linux` 가 있는 파일은 열지 않습니다(D055)**. SunOS 글은 없고 들이지 않으므로(D237) **Sun 글과의 비슷함은 이 계획으로 말할 수 없습니다.**

### 1019.2 방법
1. **정확한 줄**: 주석과 빈칸을 뺀 코드 줄이 두 줄 이상 이어지고 45 자 이상인 곳을 모든 참조 파일과 견줍니다(§1018 `lines1018.py` 방식, 파일 이름으로 좁히지 않음).
2. **이름을 지운 토큰**: 함수마다 이름을 한 기호로 바꾼 토큰 줄과 원래 토큰 줄을 모든 참조 함수와 견줍니다. 토큰 조각으로 후보를 고른 뒤 정렬 비율(difflib)을 잽니다. 이름을 바꾼 글을 놓치지 않으려는 것입니다.
3. **주석과 문자열**: 주석의 이어진 낱말 8 개 이상, 12 자 이상 문자열 상수를 따로 견줍니다. 원본 커널에 있는 문자열은 바이트 근거이므로 구별해 적습니다.
4. **같은 함수 이름**: 참조에 같은 이름의 함수가 있으면 점수와 상관없이 두 글을 눈으로 읽습니다.
5. **문턱**은 53 개를 재기 전에 정하고 그 뒤로 바꾸지 않습니다. 양성 = 출처를 아는 글(`trap.c` 의 `check_for_ast`·`machcall`·`unix_syscall_return`, `fault_copy.c`, `kdp_machdep.c`, `machdep.c` 의 `addupc`), 음성 = 서로 무관한 글(GCC 2.7.2 함수와 커널 나무). 짧은 함수는 우연히 같기 쉬우므로 토큰 수를 함께 적습니다.
6. 문턱을 넘은 곳과 같은 이름의 함수는 모두 눈으로 읽고 넷으로 나눕니다: **N** 근거 없음, **F** 바이트나 부르는 꼴이 정하는 짧은 겹침, **S** 참조의 표현을 따름(적은 말이 틀림), **D** 이미 적혀 있음(예: D030 문구). 판단마다 양쪽 파일:줄을 적습니다.
7. 생성한 `.s` 다섯은 글이 바이트에서 도구로 나왔는지를 봅니다(도구 SHA-256 과 파일 머리, 참조 `.s` 와 줄 견주기).
8. `authored` 행의 말("no reference text" 등)과 파일 머리의 말을 결과와 견줍니다.

### 1019.3 산출물과 검증
- 작업 파일은 `scratch/p1019/`. 기록 `09_validation/reconstruction/m4-sparc-provscan-1019-20261218.json` 에는 파일:줄, 길이, 점수, 판단만 적고 **참조 글은 넣지 않습니다**.
- 독립 검증 `verify1019.py`: 다른 방법(토큰 12 개 조각의 집합)으로 같은 대상을 다시 훑어 빠진 파일이 없는지, 인용한 줄이 실제로 같은지, 대상 108 개와 git 상태가 그대로인지 봅니다. 앞 검증기는 verify1018 만 돌립니다(예측: D356 마지막과 git 수만 BAD).
- 실기·빌드·커밋 없음. 계산은 모두 python 입니다.

### 1019.4 방법 고침과 문턱(53 개를 재기 전에 고정, 2026-12-18)
- codex 검토 뒤 고친 것: 문자열을 아는 낱말 나누기, `#if` 로 겹친 정의 모두 보기, 함수 밖 표와 선언까지 보는 "같은 토큰 24 개 이상 이어짐", 후보 고르기를 짧은 조각(이름 지운 토큰 6 개)으로, 이름 짝의 한결같음 재기, **겹침**(N/F/S)과 **이미 적힘**(예/아니오)을 따로 적기. 함수 찾기가 놓친 곳은 24 토큰 줄이 덮습니다.
- 점수 = (이름 지운 비율 + 이어진 덮개 + 원래 토큰 비율) / 3. 보정(`scan1019.py calib`, `_calib.out`, 참조 함수 25,665): 만든 양성(이름 60 % 바꿈, 문장 15 % 뺌, 15 % 자리 바꿈, 15 % 끼움)의 하위 5 % 와 무관한 글(GCC)의 상위 1 % 는 100 토큰 이상 0.681 / 0.435, 40–99 토큰 0.600 / 0.641, 40 미만 0.412 / 0.763.
- **문턱: 100 토큰 이상 0.45, 40–99 0.60, 40 미만 0.75.** 여기에 같은 이름의 함수와 24 토큰 이상 같은 줄을 더해 모두 눈으로 봅니다. 40 토큰 미만은 점수만으로 판단하지 않습니다. 원래 함수를 후보에 올린 비율은 268/268, 165/175, 115/143 이므로 짧은 함수는 놓칠 수 있습니다.

### 1019.5 codex 교차검토 판정과 결과(2026-12-18)
codex 회신은 32 항목이며, 줄 범위는 따로 짠 낱말 나누기로 다시 쟀습니다(`codex1019.py` → `_codex_check.out`). 판단은 제가 원문을 열어 했습니다.

| codex 항목 | 확인 방법과 값 | 판정 |
|---|---|---|
| 3–6 방법의 빈틈(문자열 안 빈칸, 겹친 정의, 표, 한 기호로 뭉갬, 겹침과 적힘의 축) | `lines1018.py` 8 행, `if_vtrip.c` 164·357 의 두 `vtrip_control` | 받아들임(1019.4) |
| 7 음성이 GCC 뿐이면 약함 | 만든 양성은 더했으나 음성은 GCC 그대로 | 일부 받아들임, 한계로 남김 |
| 9 `mach_loader.c` 391–564 = Darwin 550–737 | 842 토큰 모두 같음; 17–723 = 07 본 파일 3,244 토큰 | 받아들임 |
| 11 `miniMon.c` 짝 | 다시 켜기 갈래 59 토큰 같음; 여덟 함수의 이름 짝 0.94–1.00 | 받아들임 |
| 13 `mem.c` "토큰마다 같음" | 184 가운데 181 이어 같음(`#if MACH_LOAD` 차이) | 거의 맞음 |
| 15 `unix_startup.c` | Darwin 과 162 토큰 이어 같음 | 받아들임 |
| 17 `dihelp.c` 표와 `_udivmoddi4` | 표 256 개 같고 색인의 비트 길이와 같음; 함수 점수 0.852, 이름 짝 0.97 | 받아들임 |
| 20 `if_vtrip.c` 나머지에는 닮은 곳 없음 | `vtrip_output` 0.601, `vtrip_getbuf` 0.654, 안쪽 접근 함수 셋 | 기각 |
| 21 `zs_async.c` 는 좁은 겹침 | 89 토큰 같음은 맞음; `zs.c` 의 `zsioctl`·`zsmctl`·`dmtozs`·`zstodm` 도 문턱을 넘음 | 일부 받아들임 |
| 22 `disk_label.c` 1,751 토큰, 이미 적힘 | 같음 | 받아들임 |
| 23 `machine_clock.c` 세 함수가 07 글과 같음 | 104 가운데 97 이어 같음 | 거의 맞음(07 안의 일) |
| 24 `pcb.c` 는 약한 겹침 | `pcb_module_init` 0.926, `thread_entrypoint` 0.825, `stack_detach` 0.885, `thread_setstatus` 0.800 | 일부 받아들임(더 넓음) |
| 28 108·53(`.c` 38, `.h` 10, `.s` 5)·31 | 같음 | 받아들임 |
| 29 "재어 본 적이 없습니다" 는 지나침 | `dihelp.c` 는 §938.5, `hardclock_init` 은 §1003.1 에서 견준 적이 있음 | 받아들임, **제 1019.1 의 말이 틀림** |
| 32 verify1018 의 git 예측이 낡음 | 새 기록이 생기면 33 개라 예측대로 BAD | 기각 |

**결과**(기록 `m4-sparc-provscan-1019-20261218.json`; 참조 6,001 파일, 함수 25,665):
- 53 개 가운데 **S 6, P 3, D 1, F 14, N 29**.
- **S(참조 글을 따르는데 다르게 적혀 있음)**: `kern/mach_loader.c`·`kern/miniMon.c`·`machdep/i386/mem.c`·`machdep/sparc/unix_startup.c`(Darwin 0.1), `bsd/net/if_vtrip.c`(NeXTMach `net/if_venip.c`), `machdep/i386/libc/dihelp.c`(GCC 2.7.2 `libgcc2.c`, GPL 2 이상과 libgcc 예외; D251 은 "식의 꼴이 닮음" 까지만 적음). 지역 변수 이름은 원본에 남지 않으므로, 이름까지 같은 것은 바이트로 설명되지 않습니다.
- **P(일부만, 같은 조상이나 바이트가 정한 꼴과 가를 수 없음)**: `machdep/sparc/pcb.c`(아직 커밋 안 함), `bsd/dev/sparc/zs_async.c`, `machdep/sparc/unix_signal.c`.
- **D**: `driverkit/disk_label.c`(D030 문구 있음). 생성한 `.s` 다섯은 도구 SHA 가 행과 같고 도구가 참조를 열지 않습니다.
- **2 차**(섞인 종류 31 개 가운데 나머지 27 개): `bsd/kern/kern_proc.c`(주석 문장까지 Darwin 과 같음), `vm/vnode_pager.c`, `bsd/kern/kern_exec.c`(함수 하나)에 적지 않은 Darwin 글이 있습니다.
- S 여섯 가운데 다섯은 07 본 트리의 x86 파일에서 온 글이라 같은 문제가 그쪽에도 있습니다. SPARC 밖의 `authored` 행은 274 개이고, "no reference text" 가 117 개, "structure only" 가 15 개입니다. 이 계획에서는 재지 않았습니다.
- 이것은 **글이 같다는 측정**입니다. 누가 어떻게 옮겼는지, 라이선스를 어떻게 볼지는 말하지 않습니다(D017). 40 토큰 미만 함수는 놓칠 수 있고, Sun 글과는 견주지 못했습니다.

### 1019.6 검증(2026-12-18)
- `verify1019.py`(따로 짠 낱말 나누기, 12 토큰 조각 집합): 10 개 검사. 인용한 줄이 모두 실제로 겹치고, S 파일은 모두 N·F 로 본 어느 파일보다 겹침이 큽니다.
- 처음 돌렸을 때 제 검사 조건 둘이 잘못되어 고쳤습니다: 근거 없는 12 % 기준(`if_vtrip.c` 10.4 %, `dihelp.c` 8.0 %), 1018 기록의 입력에 없는 07 문서. 판단과 기록은 바꾸지 않았습니다.
- 앞 검증기 verify1018 = 37/39, BAD 둘은 예측대로(D356 마지막, git).

## 1020. 고지와 출처 고치기 — 참조 글을 따른 파일에 원래 고지를 넣고, `dihelp.c` 를 바이트에서 만든 `dihelp.s` 로 바꿈(코딩 전 계획, 2026-12-18, D358)

### 1020.1 목적과 범위
- §1019 에서 S·P 로 본 파일과 섞인 파일 셋, 그리고 그 뿌리인 07 본 파일에 참조 글의 고지를 넣고, 틀린 말("no reference text", "structure only" 따위)을 사실대로 고칩니다. **코드 토큰은 바꾸지 않습니다.**
- 사용자 결정(D358): ① `dihelp.c` 는 원본 바이트에서 만든 `dihelp.s` 로 바꾸고 07 에서 뺌(D247 의 "GNU 글은 07 에 넣지 않는다" 를 지킴) ② P 셋에도 고지를 넣음.
- 바꾸는 글 파일 23 개:

| 글 | 파일(`07_kernel/` 아래) | 넣는 고지(참조 파일:줄) |
|---|---|---|
| mach_loader | `src/kern`, `sparc/src/kern` | darwin01 `kern/mach_loader.c`:1–23, 25–35 |
| miniMon | `src/kern`, `sparc/src/kern` | darwin01 `kern/miniMon.c`:1–23, 25–34 |
| mem | `src/machdep/i386`, `sparc/src/machdep/i386` | darwin01 `bsd/dev/i386/mem.c`:1–23, 25–65 |
| unix_startup | `src/machdep/i386`, `sparc/src/machdep/sparc` | darwin01 `machdep/i386/unix_startup.c`:1–23, 25–34 |
| if_vtrip | `src/bsd/net`, `sparc/src/bsd/net` | nextmach `net/if_venip.c`:1–3 |
| pcb(P) | `sparc/src/machdep/sparc` | darwin01 `machdep/i386/pcb.c`:1–23, 25–34 |
| zs_async(P) | `sparc/src/bsd/dev/sparc` | nextmach `nextdev/zs.c`:1, 14–18; `nextdev/km.c`:1; `bsd/tty_pty.c`:1–6, 40–46 |
| unix_signal(P) | `src/machdep/i386`(빠진 92–98 만 더함), `sparc/src/machdep/sparc` | nextmach `next/machdep.c`:1–3, 92–98 |
| kern_proc | `src`, `m68k/src`, `sparc/src` 의 `bsd/kern` | darwin01 `bsd/kern/kern_proc.c`:1–23, 25, 26–59 |
| kern_exec | 위와 같은 셋 | darwin01 `bsd/kern/kern_exec.c`:1–23, 25, 26–31, 65–103 |
| vnode_pager | `src/vm`, `common/src/vm`, `sparc/src/vm` | darwin01 `vm/vnode_pager.c`:1–23, 25–30 |

  (`sparc/`·`m68k/`·`common/` = `v183.34/` 아래.) 여기에 `dihelp.c` → `dihelp.s` 하나.
- 범위 밖: SPARC 밖 `authored` 274 행(재지 않음), `src/machdep/m68k/mem.c`(NeXTMach 바탕이고 고지가 이미 있음), `driverkit/disk_label.c`(D030 문구 있음). 공개된 git 이력은 고치지 않습니다.

### 1020.2 글의 꼴
- 고지는 참조 파일의 줄을 **바이트 그대로**(줄 끝 빈칸까지) 옮깁니다. S·P 파일은 머리에 APSL, `/* Modified 2026-12-18: see 07_kernel/MODIFICATIONS.md */`, 둘째 고지, 고친 설명 주석 순서(§1018 꼴)로, 섞인 셋은 첫 고지 주석 바로 뒤에 한 덩어리로(§872 꼴) 둡니다.
- 본 파일과 그 파생(sparc·m68k·common)에는 **같은 덩어리**를 넣습니다. 그래야 `check_derived`(표지 줄을 빼면 본 파일과 같음)가 그대로 성립합니다. 덩어리 안에 등록된 표지 글자(`plan N (SPARC)` 따위)를 쓰지 않습니다.
- 설명 주석에는 어느 함수가 어느 파일:줄을 따르는지 적습니다. "누가 옮겼다" 나 라이선스 판단은 적지 않습니다(D017).

### 1020.3 `dihelp.s`
- 원본 [0xf000532c, 0xf0005ea4) 734 낱말을 `m4_sparc_fronttail.decode` 로 풉니다(미리 풀어 보니 못 푸는 낱말 0). 표 `0xf00f4a98` 256 B 는 `.const`. 밖으로 나가는 부름은 `_ffs`·`.umul`·`.udiv`·`.urem` 넷뿐이고 표를 부르는 주소 쌍은 셋(0xf00055f8·0xf0005788·0xf0005a34). 외부 기호 14 개, 표는 지역 이름.
- 새 도구 `m4_sparc_dihs.py` 가 만듭니다. GCC 글도 `dihelp.c` 도 읽지 않습니다. 받아들임: 텍스트 2,936 B·상수 256 B 가 원본과 같고, L1 열넷 모두 MATCH, 외부 정의와 미정의가 `dihelp.o` 와 같음.
- 탐침은 m3p1018-stage 사본에서 `sparclib.s` 의 컴파일 줄로 합니다(`m4p1020-sparc-s01`, 최대 4 번).

### 1020.4 앞선 도구와 기록
- 바뀌는 본·파생 파일의 SHA 를 `stage_sparc.py`·`stage_m68k.py` 의 앞 계획 검사와 맞댐 도구 여럿이 못박고 있습니다. 앞선 도구와 기록은 고치지 않습니다.
- 새 도구 `pre1020_tree.py` 가 **되돌린 나무**를 만듭니다: 저장소 맨 위 항목은 심볼릭 링크, `07_kernel` 만 복사해 24 파일을 1020 앞의 글로 되돌리고 SHA 를 모두 확인합니다. 앞의 글은 `10_tools/reconstruction/pre1020.json`(바뀐 줄만, 되돌리는 조각)에서 다시 만듭니다. `dihelp.c` 는 GNU 와 닮은 글이므로 이 json 에 넣지 않고, 추적하지 않는 동결 stage(`m4p938` p06)에서 가져옵니다.
- `stage_sparc.py`: `--plan 1020` 하나를 더하고, `cmd_gates` 는 PLAN ≥ 1020 이면 되돌린 나무로 들어가 앞 계획 관문을 그대로 돌립니다. 회귀 115 개(§1018 의 114 개와 §1018 채택 맞댐 하나)도 되돌린 나무에서 돌립니다. 07 문서 셋도 1020 앞 꼴로 되돌립니다(바꾼 행은 옛 행으로, 더한 행은 뺌).

### 1020.5 검증 차례
1. 코드 토큰 같음: 23 파일의 주석 뺀 토큰 줄이 앞과 같음(따로 짠 낱말 나누기 둘).
2. 실기 컴파일(컴파일만): x86 9 줄(앞·뒤), m68k 5 줄(앞·뒤), SPARC `dihelp.s` 탐침.
3. 07 에 쓰고 `m3p1020-stage` → 280 객체 전체 재컴파일(`dihelp` 줄만 `.s` 로). 견주기: 바뀐 글 11 개의 SPARC 객체는 코드 보기(섹션·재배치·기호)가 같고, `dihelp` 는 위 조건, 나머지 268 은 파일째 같음. x86·m68k 도 앞뒤 코드 보기가 같음. 주석으로 줄이 밀려 디버그 줄 번호만 달라집니다.
4. 단위 시험, 관문, 회귀, 독립 검증 `verify1020.py` 와 앞 검증기 verify1019 하나(예측을 먼저 적음).
5. PROVENANCE(24 행)·MODIFICATIONS·README·근거 노트, HANDOFF. M4 장부 수는 바뀌지 않습니다(570). 커밋은 사용자가 요청할 때만.
- 멈추는 조건: 코드 보기가 하나라도 다르면 07 을 되돌리고 보고합니다.

### 1020.6 codex 교차검토 판정(2026-12-18, 코딩 전)
codex 회신 36 항목. 제가 원문을 열거나 python 으로 다시 재어 판정했습니다.

| codex 항목 | 확인 방법과 값 | 판정 |
|---|---|---|
| 1 표의 고지 편집은 22 개인데 23 이라 적음 | python 합 22 | 받아들임, **제 수가 틀림** |
| 13 x86 `unix_signal.c` 에 Regents 고지가 없음 | 07 파일 12–16 에는 NeXT 줄만, `next/machdep.c`:92–98 은 Regents 고지 | 받아들임, 범위에 더해 23 개. **제가 "고지 있음" 으로 잘못 뺌** |
| 2–12 고지 줄 범위 | 저작권 글자가 든 주석을 모두 뽑은 값과 같음 | 받아들임. `unix_startup.c`·`pcb.c` 는 ppc 글과도 겹침을 출처에 적음 |
| 16 같은 덩어리를 본·파생에 넣으면 `check_derived` 성립 | 지금 세 짝 통과; 편집 뒤 다시 돌림 | 받아들임 |
| 17–19, 35 옛 보기·줄 번호·SHA 못박음이 깨짐 | 못박은 도구 목록(§1020 사실 모으기)과 같음 | 받아들임, 되돌린 나무로 풂 |
| 20 `regress.py` 는 절대 경로로 돌아가고 출력 이름이 겹침 | 6·103–106 줄 | 받아들임, 새 사본 `scratch/p1020/regress.py` 는 되돌린 나무에서 새 출력 이름으로 |
| 21 `l2_rebuild.py prepare` 가 살아 있는 `08_build` 에 씀, 따로 쓸 곳 필요 | 앞 계획들도 같은 자리에 계획마다 새 이름(`m3pN-g1x`)으로 썼고 겹치면 멈춤 | 쓰는 것은 사실, 따로 둘 필요는 기각 |
| 24 문서도 되돌려야 함 | `m4_sparc_dihadopt.py`·`m4_sparc_ftadopt.py` 가 README·PROVENANCE 를 봄 | 받아들임 |
| 25 `--plan 1020` 은 새 precheck 가 있어야 함 | `stage_sparc.py` 2498 줄 | 받아들임 |
| 27 `vnode_pager.c` 의 assert 는 `__LINE__` 을 씀 | `assert.h` 37–71; 세 stage 모두 `MACH_ASSERT 0` | 받아들임, 컴파일 비교로 확인 |
| 30–32 `generate` 는 그대로 못 씀; 글 같음은 재배치를 푼 뒤의 말 | 지금 `dihelp.o` 는 날 낱말 43 개가 다름; 표 256 B 는 같음 | 받아들임, 새 생성기. 정렬 2·3, 외부 14, 미정의 4 를 조건으로 |
| 33 링크 자리는 `strchr` 와 `memchr` 사이 | run 460–467 줄 | 받아들임 |
| 34 C 라고 적은 현재 문서 | `STATUS.md`:32, 계획 1144 | 받아들임, 날짜 있는 기록은 두고 현재 상태 문장만 고침 |

### 1020.7 결과(2026-12-18)
- 07: 글 23 개에 고지를 넣고 틀린 말을 고쳤습니다. `dihelp.c` 를 빼고 원본 바이트에서 만든 `dihelp.s`(cd393bd2, 854 줄)를 넣었습니다. PROVENANCE 24 행을 고치고 MODIFICATIONS 에 24 행을 더했습니다. 근거 노트는 `06_reconstruction/evidence/notices-1020.md` 입니다. 앞선 노트와 기록은 그대로 두고, 이 노트가 대신한다고 적었습니다.
- 코드: 23 개 모두 주석을 뺀 글이 전과 같습니다. x86 9 개, m68k 5 개, SPARC 11 개 객체는 섹션·재배치·기호가 같고 디버그 항목만 다릅니다. `dihelp.s` 는 열네 함수와 표가 OBJECT_MATCH 입니다. 나머지 268 개 객체는 파일째 같습니다(run `m3p1020-cc2`, 558 줄 모두 상태 0).
- 관문 89 개와 회귀 115 개가 모두 참입니다(되돌린 나무에서). 단위 시험은 새 `test_notice1020.py` 8 개, 앞 시험 여덟 모듈 142 개 통과. M4 장부는 570(OM 509 + CBI 61) 그대로입니다.
- 기록 `09_validation/reconstruction/notices-1020-20261218.json`(1d44ae49), 맞댐 두 번 같음. 독립 검증 `verify1020.py`.
- 일하다가 고친 것:
  - x86 `unix_startup.c` 의 `startup_early` 도 일부가 Darwin 글과 같음(34 토큰)을 07 에 쓴 뒤에 찾아, 머리글과 행을 고치고 그 파일만 다시 컴파일했습니다(`m4p1020-x86-n2`).
  - 첫 전체 run `m3p1020-cc` 는 실행 스크립트의 stage 이름이 틀려 준비에서 멈췄습니다(컴파일 안 함). 그 이름은 다시 쓰지 않습니다.
  - 회귀 첫 번째는 925 작업의 문서 조건이 되돌린 나무와 맞지 않아 114/115 였고, 조건을 고쳐 전부 다시 돌렸습니다.
  - 독립 검증기가 재배치를 기호 번호로 견주어 x86 `unix_signal.o` 를 다르다고 했습니다. 이름으로 견주면 같습니다(줄 번호 항목이 317 에서 312 로 줄어 번호가 밀림).
- 한계: 링크와 부팅은 하지 않았습니다. `dihelp.s` 를 넣은 실제 링크는 M7 에서 봅니다. SPARC 밖 `authored` 274 행은 아직 재지 않았습니다. 공개된 이력에는 앞의 `dihelp.c` 와 고지 없는 글이 남아 있습니다.
- 앞으로 앞 계획의 스테이지·관문·회귀·시험은 `pre1020_tree.py` 가 만든 나무에서 돌립니다.
- 앞 검증기 verify1019 의 예측(돌리기 전에 적음): BAD 는 53 개 SHA, 인용 줄(바뀐 글의 줄이 밀림; 줄 검사 둘), D357 마지막, 07 불변, git 수.
- 검증(2026-12-18): verify1020 = 18/18. verify1019 는 제 예측과 달리 첫 BAD(SHA) 뒤 `dihelp.c` 가 없어 멈췄습니다. 되돌린 나무에서 돌리면 7/10 이고, BAD 셋은 D357 마지막, 07 상태, git 수입니다(인용 줄 검사 둘은 거기서 통과).

## 1021. M4-SPARC-89 — D359: 남은 M4 다시 셈(§1009·§1018 받아들임까지)과 다음 조각 A(행 sparc-294·295)의 나눔 조사(코딩 전 계획, 2026-12-18; 읽기 전용, 07·10_tools 불변, 실기 run 없음; §1006·§1010 꼴)

### 1021.1 사실(python; `scratch/p1021/facts1021.py`·`b`–`f` → `_facts*.out`, 예측 셈 `calc1021.py` → `_calc.out`)
- **제 말 바로잡음**: §1020 보고의 선택지 "trap/syscall 다음 조각" 은 정확하지 않았습니다. trap/syscall 조각(21 항목 11,368 B)은 §1018 에서 모두 받아들였고, 남은 것은 다른 조각입니다.
- **빠질 항목**: §1009 이름 24·1,744 B(행 sparc-296–303), §1018 이름 18·이름 없음 3·11,368 B(행 sparc-334–342).
- **예측**(조사를 돌리기 전): 남은 **473 항목·110,792 B·이름 없음 74·55 행**. 구간 밖 **402·90,660 B·74·53 행**, 조각 **14**(trap 조각이 빠지고, 조각 0 이 pcb 자리에서 둘로 갈라짐: [0xf009a0b0, 0xf009b9d8) 6,440 B·29 항목, [0xf009c0a8, 0xf00a6f40) 44,696 B·143 항목). 작은 닫힌 행 39 → **29**(sparc-296–301·303·336·338·342 가 빠짐). `scsi_control` 묶음은 그대로.
- **조각 A = [0xf009a0b0, 0xf009b9d8)** 6,440 B, 29 항목(이름 없음 3), 이어져 있음. 앞은 받아들인 `next_table.c`(끝 0xf009a0b0), 뒤는 받아들인 `pcb.c`(시작 0xf009b9d8)입니다. 양옆이 받아들인 코드라 텍스트 경계가 굳습니다. 남은 M4 의 5.81 %.
  - 특권 명령·ASI·밖으로 나가는 분기·`unimp` 는 없습니다(§962 항목 칸).
  - 밖에서 부르는 자리: `_ipltospl` 7, `_mb_mapalloc` 2, `_mb_mapfree`·`_module_setup`·`_swab` 각 1. 자료의 함수 포인터가 A 를 가리키는 낱말은 아홉입니다(`_v_*` 표의 다섯, `_module_info` 의 넷). A 안의 직접 부름은 여섯 자리이고, 간접 부름 셋(0xf009a558, 0xf009a6a4, 0xf009a6c0)이 있습니다.
- **자료**: 조각 A 의 자료 후보는 이어진 `__data` **[0xf01171d8, 0xf0117ad8) 2,304 B** 입니다. A 밖에서도 읽습니다: `_v_*` 표 38 낱말은 받아들인 어셈블리(`_mmu_*`·`_vac_*`·`window_overflow` 등)가, `_viking`·`_mxcc` 는 pmap 쪽(`_srmmu_init`·`_pmap_alloc_reg_entry` 등)이, `_do_work_arounds` 는 `sys_trap` 이 읽습니다. 그래서 이 이름들은 외부 기호여야 합니다. 앞 끝은 SCCS 글 `@(#)mb_machdep.c 1.37 93/08/04 SMI`, 뒤 끝은 받아들인 pcb 자료의 시작(§1007)입니다. 앞 이웃은 받아들인 `machdep.c` 의 자료 [0xf01170a8, 0xf01171d7) 303 B 로, 보존 객체의 `__data` 와 원본이 바이트째 같습니다(`_check1021codex.out`). 그 뒤 0 하나는 맞춤입니다.
  - 차례는 텍스트 차례와 같습니다: `_mb_mapalloc`·`_mb_mapfree`·이름 없음의 글 → `_v_*` 포인터 표 38 낱말 → `_module_setup`·`_srmmu_*` 의 글 → `_module_info`(네 포인터)·`_module_info_size`(2) → `_swift_*` 변수와 글 → `_viking`… 변수와 `_vik_*`·`_mxcc_*` 의 글.
  - 훑기가 `_vik_vac_init` 등에 붙인 0xf0119004–0xf0119400 은 구간 밖 다른 파일의 자료(묶음 6 뒤쪽 `_use_*`·`_cache`·`_vac` 등; 일부는 상수 계산의 가짜)입니다.
- **`__bss`**: 조각 A 만 쓰는 [0xf013153c, 0xf013155c) 32 B(0xf013153c 부터 20 B 와 낱말 셋). 쓰는 곳은 이름 있는 둘(`_mb_mapalloc`·`_mb_mapfree`)과 이름 없는 셋입니다. 구간 밖에서 쓰는 곳은 직선 훑기로 찾지 못했습니다(레지스터로 넘긴 주소와 분기 흐름은 보지 않음). 바로 뒤 0xf013155c 는 `_sparc_init` 이 씁니다.
- **참조 글**: `srmmu_*`·`swift_*`·`vik_*`·`mxcc_*`·`module_*`·`mb_nbmapalloc` 이름은 07·`01_resources` 의 어느 글에도 없습니다(gpl·linux 경로는 열지 않음). `ipltospl` 은 07·Darwin 0.1 i386 `intr.c` 와 NeXTMach 에, `swab` 은 Darwin `swab.c` 에 같은 이름이 있습니다. 나머지는 바이트에서 씁니다(D024·D237: SunOS 글은 보지 않음).

### 1021.2 나눔 판단(단서; 원래 파일의 증명이 아님)
- **틀린 단서 하나를 버림**: `MMU sfsr=%x:` 같은 같은 글 17 개가 세 벌씩 있어 처음에는 파일 셋의 근거로 보았습니다. 그러나 우리 보존 빌드의 커널 옵션에는 `-fwritable-strings` 가 있고(객체 280 가운데 270), 그 객체들에서는 한 파일 안에서도 같은 글이 합쳐지지 않습니다(객체 30 개에 같은 글이 두 벌 이상; `_factsd.out`). 그래서 파일이 셋이라는 근거로 쓰지 않습니다. 세 오류 출력 함수가 같은 짜임이라는 것만 알려 줍니다.
- **맞춤 틈**: 글 바로 뒤의 낱말 변수는 보통 다음 4 의 배수에 옵니다. `_v_mmu_getcr`(0xf01172a0)와 `_viking`(0xf01176d0)은 한 낱말 더 뒤의 8 의 배수에 있어, 새 객체의 `__data` 시작(맞춤 2^3)과 맞습니다. 다만 받아들인 객체 안에서도 한 낱말 틈이 23 곳 있어(배열 맞춤이나 0 변수) 증명은 아닙니다(이 셈은 이름 있는 기호 앞의 글자와 0 을 세는 어림). `_viking` 의 틈은 `_factse.out` 이 놓쳐 따로 확인했습니다(0xf01176c8 의 `0a 00` 뒤). `_swift_kdnc`(0xf0117560)는 앞 낱말에 바로 이어져 어느 쪽도 가리키지 않습니다.
- **나눔 후보**(이름 묶음 + 자료 차례):
  | 단위 | 텍스트 | 크기 | 자료 | 크기 |
  |---|---|---|---|---|
  | I `_ipltospl` | [0xf009a0b0, 0xf009a0c4) | 20 | 없음 | 0 |
  | M `_mb_mapalloc`…`_mb_nbmapalloc`(7 항목) | [0xf009a0c4, 0xf009a684) | 1,472 | [0xf01171d8, 0xf01172a0) + `__bss` 32 | 200 |
  | O `_module_setup`…`_srmmu_writeptp`(6) | [0xf009a684, 0xf009a9f4) | 880 | [0xf01172a0, 0xf0117560) | 704 |
  | S `_swift_*`(6) | [0xf009a9f4, 0xf009afe4) | 1,520 | [0xf0117560, 0xf01176d0) | 368 |
  | V `_vik_*`·`_mxcc_*`·`_get_vik_rev_level`(9) | [0xf009afe4, 0xf009b9d8) | 2,548 | [0xf01176d0, 0xf0117ad8) | 1,032 |
  - 열린 것: I 가 M 과 한 파일인지, `_module_info`·`_module_info_size`(20 B)가 O 의 끝인지 따로 선 자료 파일인지, O·S·V 가 한 파일인지, `_swab` 이 M 인지.

### 1021.3 방법
1. `scratch/p1021/scope1021.py`(§1006 스크립트에 1009·1018 기록과 §1006 대비만 더함; 차이 `scope1021-vs-1006.diff` 42 줄)를 두 번 돌려 바이트째 같으면 기록 `09_validation/reconstruction/m4-sparc-m4cscope7-1021-20261218.json` 에 둡니다.
2. 독립 검증 `scratch/p1021/verify1021.py`(프로젝트 도구 없음): 장부·조각·부름·닫힌 행을 원본 글자에서 다시 세고 §1006 과 맞대며, 1021.1 의 조각 A 사실(항목 이어짐, 자료·`__bss` 사용자, 포인터 낱말, SCCS 글, 밖 부름, 나눔표 합)을 스스로 짠 해독으로 다시 확인합니다.
3. 앞 검증기(D246) verify1020: 예측 17/18, BAD 는 "D358 마지막" 하나(`_verify1020-prediction.txt`).
4. 다음 제안(사용자 결정): 조각 A 의 바이트 탐침. 다섯 단위를 따로 판정하되, 먼저 작은 단위부터 쓰고, 합친 꼴(O+S+V 한 파일, I+M 한 파일)도 한 번 봅니다. 판정은 텍스트 바이트, 자료 차례와 맞춤, 재배치의 종류·대상·더하는 값, `__bss` 놓음, 밖에서 읽는 이름의 외부 여부, `_v_*`·`_module_info` 포인터로 합니다. 둘 다 맞으면 나눔은 바이트로 정하지 못합니다. 한쪽만 맞아도 "지금 글과 옵션에서 재현됨" 으로만 적습니다. `_swab` 만 따로 선 꼴, `_module_info` 자료만의 객체, 일부만 합친 꼴은 이 두 꼴로 가리지 못하므로 열린 것으로 남깁니다.

### 1021.4 하지 않는 것
실기 run, 07·10_tools·앞 기록 변경, 받아들임, 커밋은 하지 않습니다. 조각 B [0xf009c0a8, 0xf00a6f40)(pmap 등)와 다른 조각은 다시 세기만 하고 나눔을 보지 않습니다. `scsi_control` 묶음은 다시 열지 않습니다(D320).

### 1021.5 codex 교차검토 판정(2026-12-18, 조사 실행 전; gpt-6.2-sol·medium, 읽기 전용; 주장마다 원본 바이트로 다시 확인, `scratch/p1021/check1021codex.py` → `_check1021codex.out`)
| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 1. 예측 수·조각 A·B 가 맞음 | `_facts.out`·`_calc.out`, 이어서 조사 실행과 verify1021 | ✅ 바꿀 것 없음 |
| 2a. 스크립트 셈은 §1006 과 같음 | 차이 42 줄을 읽음, 두 번 실행 바이트째 같음 | ✅ |
| 2b. 조각·부름·이웃의 §1006 대비는 기록에 없으니 검증에서 볼 것; `_calc.out` 의 부름 칸은 `scsi_control` 을 나누지 않음; 122160 은 손으로 적은 값 | verify1021 3·5 절에 넣음; 남은 바이트는 `_facts.out` 이 기록에서 셈(110,792) | ✅ 받음 |
| 3a. "A 만 쓰는 자료" 는 틀림 | 0xf00955dc·0xf00a3e7c·0xf00a21c8·0xf00031cc 의 낱말을 읽어 `_v_mmu_getcr`·`_viking`·`_mxcc`·`_do_work_arounds` 로 풀림; §944 `refs` 의 밖 사용자 45 개와도 맞음 | ✅ 고침(회신 전에 저도 찾음) |
| 3b. "나머지는 함수 포인터로 불림" 이 너무 넓음 | A 안 직접 부름 6·간접 부름 3 을 셈 | ✅ 고침 |
| 3c. 앞 이웃은 `machdep.o` 303 B, `_factsc.out` 의 `kern_softint` 놓음은 틀림 | 세 객체의 `__data` 를 원본과 맞대 모두 같음 | ✅ 고침(`_factsd.out` 에서 이미 바로잡힌 값) |
| 4. `__bss` 는 32 B, 쓰는 곳은 이름 둘 + 이름 없는 셋 | `_factsf.out` | ✅ 고침(제 글은 "이름 있는 셋") |
| 5a. M 은 7, V 는 9 항목 | 경계로 다시 셈: 1·7·6·6·9 = 29 | ✅ 고침 |
| 5b. 문자열 단서를 버린 것은 맞으나 원본의 옵션을 단정하지 말 것; 틈 셈은 어림; `_viking` 은 따로 확인 | `_factsd.out`, 세 벌 17·두 벌 5 를 다시 셈, 0xf01176c0 의 24 바이트를 읽음 | ✅ 표현 고침 |
| 6. 검증 항목·훑기 한계·verify1020 예측·탐침 판정 기준이 빠짐 | 계획 원문을 읽음 | ✅ 1021.3 에 더함. 흐름을 모두 따르는 훑기는 하지 않고 한계로 적음 |
- 제 잘못: 자료를 A 만 쓴다고 적은 것, 나눔표 항목 수 둘, `__bss` 사용자 수, 문자열 단서를 처음에 나눔 근거로 본 것, `facts1021c.py` 의 객체 놓음 셈.

### 1021.6 결과(2026-12-18; 읽기 전용, 07·10_tools 불변, 실기 run 없음, 커밋 안 함)
- 기록 `09_validation/reconstruction/m4-sparc-m4cscope7-1021-20261218.json`(d295eddf), 두 번 실행 바이트째 같음. 독립 검증 `verify1021.py` 35/35. 1021.1 의 예측 수가 모두 맞았습니다.
- **남은 M4**: 473 항목·110,792 B·이름 없음 74·55 행. 구간 밖 402·90,660 B, 조각 14. 큰 조각은 A 6,440 B, B [0xf009c0a8, 0xf00a6f40) 44,696 B(pmap 등), [0xf00aaf0c, 0xf00b1870) 26,980 B(`_fpu_simulator`·autoconf 쪽)입니다. 나머지 열하나는 12,544 B 로, M6(ObjC) 사이에 끼인 작은 조각이 대부분입니다.
- **조각 A 의 나눔**: 다섯 단위 I·M·O·S·V(항목 1·7·6·6·9). `_v_*` 표를 빼면 한 단위의 코드가 다른 단위의 자료를 쓰는 곳이 없습니다(직선 훑기, verify1021 6b). 나눔과 맞는 단서이지만 증명은 아닙니다.
- **다음 제안(사용자 결정)**: 조각 A 의 바이트 탐침(§1022). 특권 명령과 어셈블리가 없는 C 6,440 B, 자료 2,304 B 이고, 참조 글이 거의 없어 바이트에서 씁니다.
