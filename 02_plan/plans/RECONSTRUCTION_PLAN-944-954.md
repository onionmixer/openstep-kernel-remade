# 커널 소스 복원 작업계획 — 보관 §944–954

`02_plan/RECONSTRUCTION_PLAN.md` 의 §944–954(SPARC M4 의 가운데 구간: 범위 조사(§944, D257), 어셈블리 덩어리 `midasm.s` 의 탐침과 반영(§945·§946, D258·D259), 작은 키 C 일곱의 탐침(§947, D260; §949, D263)과 `checksum_16`·`ufs_machdep` 반영(§948, D261·D262), `kern_machdep`·`vm_machdep`·`mem`·`cons` 반영(§950, D264), `in_cksum` 의 RTL 덤프 진단·제자리 탐침·반영(§951–§953, D265–D267), 남은 단위 조사(§954, D268))를 절 번호·내용 그대로 옮긴 보관본입니다(2026-11-27, D026 방식, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 본문은 `---` 아래부터입니다.

---

## 944. M4-SPARC-14 — 가운데 구간(M4-c) 범위 조사와 단위 차례(코딩 전 계획, 2026-11-26; D257; 조사만, 07·도구 불변, 실기 없음)

### 944.1 사실(python; `scratch/p944/_facts1.out`–`_facts12.out`, 읽기만)
- **구간**: 0xf0094288–0xf00c5f30(203,944 B). §931 기록의 입구 1,181(함수 confirmed 1,082·unconfirmed 99), 주인 행 163(M2 행과 `window-after-*`). §931 분류는 M4 171,880 B(입구 966)·M6 27,476 B(193)·모호 4,588 B(22)입니다.
- **원본 기호표**: 기호 4,531 개는 모두 외부 기호(SECT 4,436·ABS 95)이고, stab·지역 기호·`gcc2_compiled.` 표지는 없습니다. 가운데 구간 텍스트의 기호는 922 개입니다. 곧 객체(파일) 경계는 기호표에서 얻을 수 없습니다.
- **글꼴 단서(원본 바이트, `_facts6.out`·`_facts7.out`)**:
  - 0xf0094940–0xf00976e4(11,684 B, 입구 210; 행 `sparc-253`–`sparc-270`)에만 특권 명령(`rd`/`wr` `%psr`·`%wim`·`%tbr`)과 대체 공간 적재·저장(ASI)이 있습니다(그런 입구 103 이 모두 이 안에 있고, 첫 입구가 덩어리의 시작, 마지막 입구의 끝이 덩어리의 끝). 덩어리 입구 210 은 §931 판정으로 confirmed 121·unconfirmed 89 입니다. 즉시값 `save` 틀은 96 B 여섯(`_save_context`·`_save_fpu_context`·`_load_context`·`_bcopy`·`_bzero`·`_vik_1137125_wa`)과 64 B 하나(`_longjmp`)이고, 레지스터꼴 `save` 가 다섯 입구(`_srmmu_mmu_sys_unf`·`_srmmu_mmu_wu`·`window_overflow`·`window_underflow`·`wu_chk_flt`)에 있으며, `save` 가 전혀 없는 입구가 198 입니다(`save` 가 없다고 잎은 아님: `_call_continuation` 은 부름과 간접 부름이 있음). 텍스트 안에 NUL 로 끝나는 문자열 다섯(인쇄 가능 문자·탭·줄바꿈 8 자 이상 + NUL, 217 B, `hw bcopy stream operation failed…` 등)이 있고, 하나는 낱말 경계가 아닌 0xf0095559 에서 시작합니다. 손으로 쓴 어셈블리로 보이는 덩어리입니다(이하 '어셈블리 덩어리'; 원래 언어·객체 경계를 정한 것이 아니라 단위로 고른 구간).
  - 그 밖의 입구 971 가운데 964 가 `save` 로 시작하고, 틀 크기는 104 B 651·112 B 209·120 B 44 … 로 gcc 꼴입니다. `save` 없는 일곱은 `_setzssoft`·`_clrzssoft`·`_zszread`·`_zszwrite`(각 12 B)와 `_ev_lock`·`_ev_unlock`·`_ev_try_lock`(합 60 B, x86 키 `bsd/dev/i386/EventShmemLock.s`)입니다. 96 B 틀은 덩어리 밖에 하나(`_zsintr_hi`, 0xf00bb4d0)뿐이라 [0xf00bb4d0, 0xf00bb570)(160 B)는 작은 어셈블리 조각 후보입니다. 이 툴체인의 C 출력 비교: M5 로 받아들인 텍스트(다섯 빈 구간 밖)의 즉시값 `save` 2,465 개는 틀이 모두 104 B 이상이고 96 B 는 없습니다(`_facts14.out`). 96 B 틀은 어셈블리의 강한 단서이지만 증명은 아니므로, `_bcopy`·`_bzero`·`_zsintr_hi` 등의 언어는 그 단위의 본문 근거로 정합니다.
- **나눔(`_facts8.out`)**: 203,944 B = M4 C 꼴 160,136(입구 753) + 어셈블리 덩어리 11,684(210) + `_ev_lock` 조각 60(3) + M6 27,476(193) + 모호 4,588(22).
  - M4 C 꼴 행 114 가운데 x86/m68k 키가 있는 것 64 행 36,084 B(22.5 %), 키 없는 것(`unmapped`·`window-after-*`) 50 행 124,052 B 입니다.
  - 키 파일 묶음 31: 큰 것은 `pmap` 14 행 9,440 B, `trap` 5 행 5,784 B, `FBConsole` 4,256 B, `zs` 2,108 B, `pcb` 8 행 1,744 B, `unix_startup|machdep` 1,484 B. 작은 것은 `checksum_16` 96 B, `kern_machdep` 40 B, `vm_machdep`(`_pagemove`) 28 B, `in_cksum` 408 B, `ufs_machdep` 480 B, `mem` 584 B, `cons` 924 B, `machine_clock` 4 행 968 B 등입니다. 키 파일은 모두 07 본 트리(`07_kernel/src/machdep/{i386,m68k}/…`)에 있습니다(SPARC ObjC 모듈 경로 행은 07 에 없음).
  - 키 없는 큰 행: `sparc-356`(`_peek` 등 86 입구 24,196 B), `sparc-348`(`_map_alloc` 등 109 입구 22,272 B), `sparc-326`(`_get_context`·`_pmap_vacflush` 등 8,272 B), `sparc-332`(`_set_clk_mode` 등 7,124 B), `sparc-295`(`_mb_mapalloc` 등 6,420 B), `sparc-330`(`_srmmu_init` 등 5,692 B), `sparc-324`(`_pmap_print_info` 5,592 B).
- **Sun 계보 단서(`_facts4.out`)**: `__data` 의 SCCS 문자열 12 개가 `__data` 를 13 칸으로 나눕니다. 칸마다 그 칸을 가리키는 가운데 구간 입구를 세었습니다. 예: `in_cksum.c 5.9` 칸은 `sparc-283`(`_not_serviced`·`_addintr` 등) 입구 8 만, `kern_softint.c 1.10` 칸은 `sparc-285`·`286`·`288`–`291`(`_softcall`·`_reboot_mach`·`_callout_dispatch` 등) 입구 8 이, `mb_machdep.c 1.37` 칸은 행 33 의 입구 136 이 가리킵니다. 칸은 SCCS 표지 뒤의 주소 구간일 뿐 원래 객체의 나눔이 아니고, 한 칸에는 SCCS 없는 다른 파일의 자료와 남의 외부 변수도 들어 있습니다. 가리킴도 `sethi %hi` 와 같은 레지스터의 `add`/`or` 즉시값·적재·저장 짝만 센 어림 후보입니다(`facts3b.py`; 첫 해독기 `facts3.py` 는 `srl` 같은 산술도 주소로 세어 고쳤음). 예컨대 `in_cksum.c` 칸을 가리키는 것은 `sparc-283` 이지 `_in_cksum` 이 아니므로, 이 셈은 단서일 뿐 파일→텍스트 범위를 정하지 않습니다.
- **기대는 관계(직접 `call`, `_facts3.out`·`_facts9.out`)**: 가운데 구간 입구의 `call` 은 구간 안 1,755, M5 838, 앞 구간(M4 받아들임) 260, M6 511, 보류 1, `__text` 밖 42 입니다. `__text` 밖 42 는 어셈블리 덩어리의 문자열 바이트를 `call` 로 읽은 것입니다(`_facts10.out`·`_codexcheck.out`; 모두 문자열 구간 안, 명령이 아님). 문자열을 빼면 명령 `call` 은 3,365 입니다.
  - 어셈블리 덩어리 밖으로 나가는 `call` 은 앞 구간 3(`_flush_user_windows`·`_flush_windows`·`_reset_windows`), M5 1(`_panic`), 가운데 구간 C 3(`_fp_is_disabled`·`_fp_runq`·`_trap`)이고, 밖으로 나가는 분기는 `locore.s` 의 `sys_rtt` 5·`_sys_trap` 2·`st_chk_flt` 1·`sr_chk_flt` 1 입니다(`_codexcheck.out`). 주소 짝·간접 이동·바깥 자료는 탐침 절에서 셉니다.
  - 작은 키 단위: `checksum_16`·`kern_machdep`·`_ev_lock` 은 부름 없음, `vm_machdep` 는 `_pmap_move_page` 하나, `in_cksum` 은 `_printf`·`_ocsum`·`_swab`, `ufs_machdep` 는 `.udiv`·`.umul`·`_brelse`·`_getnewbuf`·`_pagemove`·`_spl5`·`_spln`.
  - M6 에 기대는 M4 행: `kdp_machdep`(`_en_*` 셋), `sparc-332`·`sparc-333`(`_objc_msgSend`), `FBConsole`(`_sparcfb*`), `ev`(`_IOGetKernPort`), `sparc-386`·`sparc-392`(`_IOSendInterrupt`), `sparc-402`(`_KernLock*`) 등. 컴파일 단위의 OBJECT_MATCH 는 미정의 기호로 되므로 이 관계는 링크(M7)의 문제입니다.
- **머리**: SPARC SDK 머리 45(`08_build/artifacts/m0p792/sdk-sparc`)와 07 SPARC 덮어쓰기 머리(`machdep/sparc/{pmap,thread,ast,mach_param,machspl,time_stamp,xpr}.h`, `bsd/sparc/{reg,spl,reboot}.h` 등, M3·M5 에서 쓴 것)가 있습니다. C 단위의 구조체 배치는 단위마다 원본 바이트로 확인해야 합니다.
- **선례**: 앞 구간의 생성 어셈블리(§940 `sparclib.s`, §942 `locore.s`)는 두 번 다 첫 시도나 둘째 시도에 OBJECT_MATCH 였습니다(ASI 적재·저장, 자료 낱말 `.long`, 일반 주소 짝). m68k M4 는 단순 C(`checksum_16`·`dkbad`·`ufs_machdep`, §497)부터 했으나, 그 셋은 §496 에서 NeXTMach 글이 이미 원본과 맞았던 것입니다(`plans/RECONSTRUCTION_PLAN-495-508.md:222`). SPARC 의 작은 키 C 에는 그런 확인된 후보가 아직 없습니다.

### 944.2 방법(조사만; 조사 스크립트 `scratch/p944/scope944.py`, 프로젝트 도구는 고치지 않음)
1. **기록** `09_validation/reconstruction/m4-sparc-midscope-944-20261126.json`(두 번 만들어 바이트째 같음):
   - 실행: `python3 scratch/p944/scope944.py OUT.json`(있는 파일이면 멈춤), JSON 은 키 차례를 고정하고 입구는 주소 차례, 별칭은 기호표 차례 그대로.
   - 입력 해시: 원본, §931·§919 기록, M2 TSV(`sparc-objects`·`sparc-functions`·`sparc-data-map`), 스크립트. 07 대응 파일의 있음/없음은 경로와 SHA 로 적음.
   - 입구마다(1,181): 입구·끝·바이트·주인 행·키·§931 분류, 글꼴 표지(첫 낱말 `save`, 즉시값·레지스터꼴 `save` 수와 틀 크기, `ret`/`retl` 수, 특권 명령 수, ASI 적재·저장 수), 직접 `call` 의 자리·대상 주소·이름·영역(문자열 구간 안 낱말은 따로 표시), 어림 주소 후보(facts3b 규칙)의 자료 절별 수.
   - 행마다(163): 바이트·입구 수·글꼴 합·영역별 부름·M6 부름 이름·07 대응 파일(있음/없음).
   - 나눔: 어셈블리 덩어리·`_ev_lock` 조각·M4 C 꼴·M6·모호, 합 = 203,944 B 단언. 텍스트 안 문자열(주소·길이).
   - SCCS 칸 표(칸마다 가리키는 입구 수·주인 행·텍스트 범위), '단서일 뿐' 표시.
   - 후보 단위의 기대는 닫힘(단위 밖 부름 대상, 영역별).
   - **규칙(실행 전 고정)**: 어셈블리 덩어리 = 특권 명령이나 ASI 가 있는 입구의 최소·최대가 이루는 [0xf0094940, 0xf00976e4) 를 기록에서 다시 셈해 단언(사실 절의 값과 다르면 멈춤). 문자열 = 8 자 이상 인쇄 가능 + NUL. 영역 = 앞 구간·M5(받아들임 또는 보류 `kern_prot`·`ip_output` 자리)·가운데 구간·M6 빈 구간 셋·`__text` 밖.
2. **독립 검증** `scratch/p944/verify944.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음): 원본 Mach-O 와 §931 기록·M2 TSV 를 스스로 읽어 입구(가운데 구간 안, 겹침 없음, 합 203,944)·글꼴 표지·부름·문자열·나눔·SCCS 칸 표·후보 단위의 구성원을 다시 만들고 기록과 맞댑니다(입력 해시도). 음성 시험: 바이트 하나 바꾼 원본 사본, 경계 하나 옮김, 분류 하나 바꿈, 합 하나 바꿈이 각각 잡히는지. §931 의 경고(다음 입구까지의 구간은 덮음의 증명이 아님)를 기록에 그대로 둡니다. 앞 검증기는 D246 에 따라 verify943 본문만(얼린 출력 `scratch/p944/verify943-body-pre944.out`, 12 / 15, SHA `7b646b39`)과 맞댑니다.
3. **차례 제안**(사용자 결정으로 정함, 944 끝에서 D258 로 물음):
   - **M4-c1(먼저, 권장)**: 어셈블리 덩어리 [0xf0094940, 0xf00976e4)(11,684 B, 입구 210, 이름 224; 이름 없는 입구 없음)를 §940·§942 처럼 원본 바이트에서 만든 어셈블리 한 파일로 탐침. 새로 필요한 것은 텍스트 안 문자열 다섯(217 B)과 덩어리 밖 부름 일곱의 이름 처리 정도로 보입니다. 파일 이름(원본 흔적 없음)과 07 자리는 그 탐침 절에서 따로 정합니다. 위험: 덩어리가 원래 여러 객체였을 수 있음(합성 단위), 어셈블리 파일이 정의했을 `__data`·`__bss`·`__common` 자료는 미룸(미정의로 둠), 별칭·채움·정렬 보존, 낱말 경계 아닌 문자열 이름표(§942 생성기는 안쪽 대상을 낱말 정렬로 단언함, `m4_sparc_locore.py:115`).
   - **M4-c2**: 작은 키 C 단위 — `checksum_16`(96 B, 부름 없음)·`kern_machdep`(40 B)·`vm_machdep`(28 B)·`in_cksum`(408 B; SCCS `in_cksum.c 5.9` 단서)·`ufs_machdep`(480 B)·`mem`·`cons` 등. 07 의 x86·m68k 파일을 후보로 컴파일해 보고, 맞지 않으면 원본 바이트에서 C 를 씁니다(D024·D237; m68k §497 선례).
   - **M4-c3**: 작은 어셈블리 조각(`_ev_lock` 60 B, `zs` 쪽 160 B 후보) — 어셈블리 덩어리와 같은 방법.
   - **M4-c4**: 키 있는 큰 C(`pcb`·`machine_clock`·`machdep`·`trap`·`pmap` 등), 그 뒤 키 없는 Sun 계보 C(124,052 B). 객체 경계는 단위마다 원본 바이트(자료 참조·문자열 차례)로 정합니다.
   - M6 행(27,476 B)과 모호 행(4,588 B)은 M6 에서 다룹니다(§931 차례 그대로).

### 944.3 하지 않는 것
- 07·덮어쓰기·도구 변경, 컴파일·실기, 새 자료 수집, 파일→텍스트 범위 판정(단서로만 적음), 라이선스 판단(사용자), 커밋.

### 944.4 교차검토(codex, 코딩 전, 2026-11-26; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 15 건을 하나씩 다시 셈하거나 열어 판정했습니다(`scratch/p944/_codexcheck.py`·`.out`, `facts3b.py`·`_facts3b.out`, `_facts4b.out`, `_facts14.out`). 내 초안의 오류부터 적습니다.

내 오류:
1. 덩어리의 '나머지 203 입구는 `save` 가 없는 잎' 은 틀렸습니다. 즉시값 틀이 없는 것이 203 이고, 그 가운데 다섯은 레지스터꼴 `save` 가 있어 `save` 가 전혀 없는 것은 198 이며, `save` 가 없어도 잎이 아닌 것이 있습니다(`_call_continuation`).
2. 자료 가리킴 해독기(`facts3.py`)가 `srl` 등 모든 즉시값 산술을 주소 더하기로 셌고, 저장을 레지스터 쓰기로 보았으며, 부름·창을 넘어 상태를 들고 갔습니다(예: 0xf009da0c `srl %o0,5,%o1` → 가짜 0xf0117c05). `facts3b.py` 로 고쳐 SCCS 칸 셈을 다시 했습니다(`mb_machdep.c` 칸 137 → 136 등; `in_cksum.c`·`kern_softint.c` 칸은 그대로 8).
3. 문자열 바이트를 처음 222 로 셌습니다(`_facts11.out`, NUL 을 두 번 셈). 바른 값은 217 입니다.
4. 덩어리 밖으로 나가는 것을 `call` 일곱만 적었습니다. `locore.s` 로 가는 분기 넷 종류(9 곳)가 더 있습니다.
5. §497 선례를 '작은 것부터' 로만 적었습니다. 그 셋은 §496 에서 이미 맞은 후보였습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 나눔 합 203,944 재현; 구간은 장부일 뿐 | `_facts8.out:1`(합), §931 경고 문구 `scratch/p931/scope.py:173` 열람 | ✅ 채택: 944.2 에 경고 유지 |
| 2 | 덩어리 210 입구·이름 224 재현; confirmed 121·unconfirmed 89 | `_codexcheck.out` C2(121/89) | ✅ 채택: 944.1 에 적음 |
| 3 | 특권·ASI 입구 103 의 테두리 재현; 소유 증명 아님 | `_facts13.out`(103, 첫 입구·끝) | ✅ 채택: '단위로 고른 구간' 으로 적음 |
| 4 | 밖 964/971, 틀 빈도 재현(입구마다 서로 다른 크기를 셈) | `_facts7.out`·`_facts6.out`, `facts6.py` 의 `frames` 가 집합임을 열람 | ✅ 채택 |
| 5 | '203 은 save 없는 잎' 은 틀림: 198, 레지스터꼴 다섯, `_call_continuation` 은 부름 | `_codexcheck.out` C5(198/203, 다섯 이름, `_call_continuation` 낱말 `7ffdc106`·`9fc20000` 등) | ✅ 채택(내 오류 1) |
| 6 | 217 재현, `_facts11.out` 222 와 어긋남; 글자 모임을 밝힐 것 | `_codexcheck.out` C6(217), 정규식 `[\x20-\x7e\t\n]{8,}\x00` | ✅ 채택(내 오류 3): 944.1 에 글자 모임 적음 |
| 7 | 키 64 행 36,084 / 50 행 124,052, 22.5 % 재현 | `_facts8.out:4`, python 22.5 | ✅ 채택 |
| 8 | 부름 셈은 낱말 해독; 밖 42 는 모두 문자열 안 | `_codexcheck.out` C8(42, 모두 문자열 구간 안) | ✅ 채택: 명령 부름 3,365 를 따로 적음 |
| 9 | 명령 상수 맞음; ASI 는 넓은 칸 | `facts6.py:10` 열람; 이 영상의 ASI 칸 낱말은 op=3·op3 0x10–0x1f 로만 셈(무효 꼴은 기록에서 즉시값 비트와 함께 다시 셈) | ⚖️ 부분 채택: 기록에서 op3 별로 셈 |
| 10 | hi/lo 해독기 결함, 0xf009da0c 예 | `_codexcheck.out` C10(`93322005` op3 0x26 = `srl`, 가짜 주소 0xf0117c05 가 `0xf009d7f8` 입구의 셈에 있었음); `facts3b.py` 뒤 사라짐 | ✅ 채택(내 오류 2) |
| 11 | 테두리 규칙은 언어 분류에 부족; 96 B 틀의 툴체인 근거 없음 | 테두리는 단위 선택으로만 씀; 툴체인 근거는 내가 따로 셈: M5 텍스트의 즉시값 `save` 2,465 모두 ≥104 B(`_facts14.out`) | ⚖️ 부분 채택: 툴체인 근거를 944.1 에 넣고, 개별 입구의 언어는 단위에서 정함 |
| 12 | SCCS 칸 한계 적절; 칸은 객체 나눔 아님, `in_cksum` 칸은 `sparc-283` | `_facts4b.out`(`in_cksum.c` 칸 주인 `sparc-283` 하나) | ✅ 채택 |
| 13 | 차례는 타당; §497 선례는 §496 에서 맞은 후보 | `plans/RECONSTRUCTION_PLAN-495-508.md:222` 열람(“§496 에서 … 원본과 같았습니다”) | ✅ 채택(내 오류 5) |
| 14 | 밖으로 나가는 분기, 바깥 자료, 별칭·채움·정렬, 바이트 이름표(0xf0095559; `m4_sparc_locore.py:115` 낱말 정렬 단언) | `_codexcheck.out` C14(`sys_rtt` 5·`_sys_trap` 2·`st_chk_flt` 1·`sr_chk_flt` 1; 0xf0095559); `m4_sparc_locore.py:115` 열람 | ✅ 채택(내 오류 4): M4-c1 위험에 적음 |
| 15 | 944.2 재현 계약·검증기가 기록을 믿지 말 것·음성 시험 | 944.2 열람 | ✅ 채택: 실행·차례·자리·입력 해시·음성 시험을 944.2 에 넣음(시간 예산 안의 크기로) |

### 944.5 결과(2026-11-26; 조사만, 07·도구 불변, 실기 없음)
내 오류(먼저): 계획 단계의 오류 다섯('203 은 save 없는 잎', 자료 가리킴 해독기, 문자열 222 B, 덩어리 밖 분기 누락, §497 선례)은 944.4 에 적고 코딩 전에 고쳤습니다. 코딩 중 오류는 하나였습니다. 초안 인용을 고치는 스크립트가 `m4_sparc_locore.py:113` 을 둘로 단언했는데 셋이었고, 쓰기 전에 단언이 멈춰 바뀐 것은 없었습니다(셋으로 고쳐 다시 실행).
- **기록** `09_validation/reconstruction/m4-sparc-midscope-944-20261126.json`(SHA `c93f15cd…`, 조사 스크립트 `scratch/p944/scope944.py`, 두 번 돌려 바이트째 같음):
  - 가운데 구간 203,944 B, 입구 1,181(confirmed 1,082·unconfirmed 99) = M4 C 꼴 160,136(753) + 어셈블리 덩어리 [0xf0094940, 0xf00976e4) 11,684(210) + `_ev_lock` 조각 60(3) + M6 27,476(193) + 모호 4,588(22). 덩어리는 특권·ASI 입구 103 의 테두리로 정한 단위이며 원래 객체 경계나 언어의 증명이 아닙니다.
  - 글꼴: 덩어리의 즉시값 `save` 7·레지스터꼴만 5·`save` 없음 198, 덩어리 밖 입구의 첫 낱말 `save` 964 / 971, 96 B 틀 7(덩어리 밖은 `_zsintr_hi` 하나), M5 텍스트의 즉시값 `save` 2,465 가운데 104 B 미만 0. 텍스트 안 문자열 5(217 B), `call` 꼴 낱말 가운데 42 는 문자열 안.
  - M4 C 꼴 행: 키 있음 64 행 36,084 B, 키 없음 50 행 124,052 B. 07 대응 파일은 경로와 SHA 로 기록.
  - SCCS 칸 13(어림 주소 후보로 센 단서), 후보 단위 열의 기대는 닫힘(나가는 `call`·분기). M4-c1 덩어리에서 나가는 것은 `call` 7 이름(`_panic` 등)과 `locore.s` 로 가는 분기 9 곳(`sys_rtt` 5·`_sys_trap` 2·`st_chk_flt` 1·`sr_chk_flt` 1)입니다. `zs` 후보 조각은 덩어리 안 `_set_intreg` 로 분기 2.
- **독립 검증** `scratch/p944/verify944.py`(SHA `733d990b`, 프로젝트 도구를 들이지 않음): ALL OK 15 / 15(`scratch/p944/verify944.out`). 입구·글꼴·부름·주소 후보·나눔·문자열·행·SCCS 칸·단위를 원본과 TSV 에서 다시 만들어 기록과 맞댐, 음성 시험 여섯(원본 바이트 하나, 경계, 분류, 합, 단위 가장자리, SCCS 셈) 모두 잡음, 07·도구·다른 기록 불변. 앞 검증기(D246)는 verify943 본문의 출력이 얼려 둔 §944 앞 출력(`7b646b39`, FAILURES 12 / 15: 시간에 기대는 `07`·`tools`·`documents`)과 바이트째 같았습니다.
- **다음**: 첫 M4-c 단위를 사용자 결정 D258 로 정합니다(944.2 의 3: 권장 M4-c1 어셈블리 덩어리).

## 945. M4-SPARC-15 — D258: 가운데 구간의 어셈블리 덩어리(11,684 B)를 원본 바이트에서 만든 어셈블리 한 파일로 SPARC 탐침(코딩 전 계획, 2026-11-26; 07 변경 없음, 실기는 컴파일만)

### 945.1 사실(python; `scratch/p945/_facts1.out`–`_facts7b.out`, 읽기만)
- **범위**: [0xf0094940, 0xf00976e4), 11,684 B, 2,921 낱말입니다. 앞은 §944 `sparc-252`(`_PMConnect` 등 APM 행), 뒤는 `_checksum_16` 입니다. 원본 기호 224(모두 외부, 낱말 정렬)가 자리 210 에 있고, 그 자리는 §944 기록의 덩어리 입구 210 과 같습니다. 밑줄 없는 이름 넷(`window_overflow`·`window_underflow`·`wo_chk_flt`·`wu_chk_flt`)이 있고, `L` 로 시작하는 이름은 없습니다.
- **§942 해독기(`m4_sparc_locore.decode`)로 풀리지 않는 것**(문자열 구간 낱말 56 을 빼고 146):
  - 부동소수 적재·저장 140: `ld [..],%fN`(op3 0x20) 32, `ld [..],%fsr`(0x21) 4, `ldd [..],%fN`(0x23) 16, `st %fN,[..]`(0x24) 32, `st %fsr,[..]`(0x25) 7, `std %fq,[..]`(0x26) 1, `std %fN,[..]`(0x27) 48.
  - `swapa [..]asi,%rd`(op3 0x1f) 2(`_swphys`).
  - 0 낱말 4: 0xf0094b0c(`_bcopy` 앞), 0xf0095038·0xf009503c(`_hwbzero` 앞), 0xf0096b1c(`_spl8` 앞).
  - 부동소수 분기(op2 6)와 FPop(op3 0x34·0x35)은 없습니다.
- **텍스트 안 문자열 다섯**(§944): 0xf0095004(49 B)·0xf00950cc(49)·0xf0095508(40)·0xf0095530(41)·0xf0095559(38), 뒤에 0 채움 3·3·0·0·1 바이트. 넷째의 끝과 다섯째의 시작이 같은 낱말 안입니다.
  - 덩어리 안 주소 짝이 가리키는 것은 첫째·둘째·셋째뿐입니다. 넷째·다섯째를 가리키는 것은 이 셈들(§944 어림 주소 후보, `__text` 의 `sethi %hi(0xf0095400)` 두 곳과 그 쓰는 곳 0xf0095508·0xf0095400, `__data`·`__const` 의 같은 값 낱말)로는 찾지 못했습니다(`facts4.py`·`_facts4.out`). 그래서 바이트 경계 이름표를 두지 않습니다(찾지 못한 것이지 없다는 증명은 아님).
- **`sethi` 534** = 커널 주소 134 + `nop` 305 + 그 밖의 상수 95(`_codexcheck.out`).
  - 쓰는 곳 찾기(§942 규칙에 한 가지를 더함, 945.2 의 1(다)): 쓰는 곳이 하나 130, 둘 1, 셋 1, 없음 2 이고, 쓰는 곳 135 는 `or` 43·정수 적재·저장 89·부동소수 적재·저장 3 입니다(`_facts7b.out`). 모두 `%lo` 꼴입니다(원본 즉치 = 대상 & 0x3ff). 없음 둘(0xf0096894·0xf00975b0)은 `%sp` 와 레지스터꼴 `subcc` 로 견주는 경계 상수 0xf0000000 입니다.
  - §942 규칙 그대로면 0xf0094fcc·0xf0095094 의 `sethi %hi(_bcopy_res)` 가 조건 분기(`bne,a`)와 지연 칸 뒤 분기하지 않는 길의 `st %g0,[%o5+768]`(0xf0094fe0·0xf00950a8)에서 쓰이는 것을 놓칩니다. 놓치면 바이트는 같아도 재배치가 빠집니다.
  - 대상: 문자열 3, 덩어리 안(낱말 정렬) 12, 덩어리 밖 120 = `__data` 99 + `__common` 13 + `__text` 8. 밖 120 은 원본 기호 76 이고, 거리가 0 이 아닌 것은 `_fpu_exists+4` 셋뿐입니다.
- **바깥 부름·분기**(§944 기록): `call` 12 곳(이름 7: `_panic` 3·`_flush_windows` 2·`_reset_windows` 2·`_trap` 2·`_flush_user_windows`·`_fp_is_disabled`·`_fp_runq`), 분기 9 곳(이름 4: `sys_rtt` 5·`_sys_trap` 2·`st_chk_flt`·`sr_chk_flt`; 모두 §943 `locore.s` 의 전역). 바깥 이름은 모두 87(부름 7 + 분기 4 + 주소 짝 76, 겹침 없음)입니다. §942 객체에는 바깥 대상 `WDISP22` 재배치(`_mmu_sys_ovf`·`_fp_disabled`·`_fp_exception`)가 있어, 바깥 분기는 이 툴체인에서 이미 쓰였습니다(`scratch/p942/verify942.out` 6 행). 재배치 종류는 1 PAIR·2 HI22·3 LO10·4 WDISP22·5 WDISP30 입니다(`_facts7.out`).
- **기준**: 마지막 전체 run 은 `m3p943-cc`(스테이지 `08_build/runs/tools/m3p943-stage`, 894 파일, plan 943), libc 줄은 `strchr`(`stage/V943__L2_010__strchr.o`), 도구 지문은 `08_build/artifacts/m3p943/tools-post.txt` 입니다.

### 945.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_midasm.py` + 시험; §940·§942 도구는 들이되 고치지 않음)
1. **글 만들기**(`gen`): §942 의 해독·주소 짝 규칙을 이 도구 안에 옮기고(범위만 바꿈) 다음을 더합니다.
   - (가) 부동소수 적재·저장(`ld [a],%fN`·`ld [a],%fsr`·`ldd [a],%fN`·`st %fN,[a]`·`st %fsr,[a]`·`std %fq,[a]`·`std %fN,[a]`; 주소는 §940 꼴로 `+%g0`·즉치를 늘 밝혀 i 비트를 지킴). `ldd`/`std` 의 홀수 `%f` 와 `%fsr`·`%fq` 의 rd ≠ 0 은 단정으로 거부합니다(이 덩어리에는 없음). 주소 짝을 쓰는 곳이 부동소수 적재·저장이면 `[%rs1+%lo(T)]` 로 씁니다. 쓰는 곳 찾기에서 부동소수 적재·저장은 정수 레지스터를 쓰지 않는 것으로 봅니다(§942 `writes()` 는 이를 정수 rd 쓰기로 봄; 이 덩어리의 셈은 바뀌지 않음, `_facts6.out`).
   - (나) `swapa [%rs1+%rs2]asi,%rd`(i = 0 단정).
   - (다) 쓰는 곳 찾기: §942 규칙(같은 레지스터를 rs1 로 13 비트 즉치와 쓰는 다음 명령; 그 레지스터를 쓰면 멈춤)에서, 조건 분기(`Bicc`, 조건이 `a`·`n` 아님)는 지연 칸 뒤 분기하지 않는 길로 계속 봅니다. `ba`·`bn`·`call`·`jmpl`·`rett`·`Ticc` 는 지금처럼 지연 칸 뒤에서 멈춥니다. 이 덩어리에서 더해지는 것은 위 `_bcopy_res` 둘뿐이고, 보는 길이를 9 에서 33 으로 늘려도 쓰는 곳은 135 그대로입니다(`_facts7.out`).
   - (라) 문자열 다섯: 인쇄 가능 글자는 `.ascii "…"`(줄바꿈은 `\n`; 글을 만들 때 `\`·`"` 는 escape, 이 다섯에는 없음), NUL 하나와 뒤 채움은 `.byte 0` 으로 씁니다(넷째와 다섯째 사이에 정렬 없음). 0 낱말 넷은 `.long 0` 으로 씁니다(채움인지 정렬인지 정하지 않고 바이트만 둠; `.align` 을 쓰지 않음).
   - (마) 이름: 원본 기호 224 를 모두 `.globl` 로 원본 자리에 둡니다. 범위 안 대상은 그 자리 이름 또는 `L<주소>`, 밖은 원본 기호 이름 + 거리(§942 고르기: 대상 이하의 가장 가까운 원본 기호, 이름이 여럿이면 기호표 차례 첫 이름). 자료는 두지 않습니다(`.data` 없음).
   - 그 밖의 낱말은 §942 와 같이 표준 명령 꼴로 쓰고, 각 줄 주석에 주소와 원본 낱말을 둡니다. 명령 폴백 `.word` 는 0 이어야 합니다.
2. **탐침 스테이지**: 반복마다 `m4p945-pNN-stage` = `m3p943-stage` + `src/machdep/sparc/midasm.s` 하나입니다. 파일 이름(`midasm.s`)과 자리는 탐침용 임시 선택이고, 받아들일 때 D 결정으로 정합니다(원본에 이 덩어리의 파일 이름 흔적 없음).
3. **명령**: §942 와 같이 `m3p943-cc` 의 libc 줄(`strchr`) 꼴이고, 원본·출력 이름만 바꿉니다(-M 한 줄 + 컴파일 한 줄, 2 RUN).
4. **비교**:
   - `__TEXT,__text` 를 0xf0094940 에 고정합니다.
   - 관문: MH_OBJECT·SPARC·`__text` 11,684 B 하나(정렬 2^2 이하; 다른 절 없음), 바깥 정의 224 가 원본 자리에, 정의되지 않은 기호 = 생성기의 바깥 이름 집합(87 으로 예상), 지역 기호 없음, `.word` 0, **재배치 자리 = 생성기가 기대하는 자리**(PAIR 아닌 재배치의 자리 집합 = 주소 짝의 `sethi`·쓰는 곳 전부와 바깥 `call`·분기의 자리; 원본과 바이트가 같아도 재배치가 빠진 짝은 실패).
   - 구간 210 의 시작과 끝이 원본 입구·끝과 같고(덩어리 전체를 덮음) 모두 MATCH, 재배치 미검증 0, 객체 OBJECT_MATCH(사유 없음), 글이 생성기 출력과 같음(전역 조건)이어야 supported 입니다.
5. **반복**: 최대 8 번(pNN). 반복마다 글·스테이지·명령·run·비교를 남기고(`scratch/p945/iter/pNN/midasm.s`), 고친 이유를 `scratch/p945/iter.tsv` 에 적습니다. 기록은 `09_validation/reconstruction/m4-sparc-midasm-945-20261126.json` 입니다.
6. **실기**: `scratch/p945/run945.sh`(§942 꼴). 먼저 `08_build/runs/LOCK` 없음과 gnfsd(CPU, `ss -uan` 의 :2049 Recv-Q)를 봅니다. 도구 지문은 run 앞뒤로 남기고 `m3p943` 뒤 지문과 `cmp` 합니다.

### 945.3 하지 않는 것
- 07 변경, `stage_sparc.py` 변경, 링크, 커밋. 범위 밖 자료의 정의(누가 정의하는지는 M7 링크 때 봄). 덩어리가 원래 몇 파일이었는지와 파일 이름의 판정.

### 945.4 검증·한계·다음
- **시험** `10_tools/reconstruction/test_m4_sparc_midasm.py`: 새 해독 꼴(부동소수 적재·저장 일곱·`swapa`), 부동소수 적재·저장이 정수 레지스터를 쓰지 않음, 조건 분기 뒤 쓰는 곳(`_bcopy_res` 꼴)과 `ba`·`call` 뒤 멈춤, 문자열·채움·0 낱말 줄, 주소 짝의 부동소수 쓰는 곳, 이름 고르기(`_fpu_exists+4`), 기대 재배치 자리, 음성(i = 1 `swapa`, 홀수 `ldd %f`, 범위 밖 해독 실패, `%lo` 아닌 쓰는 곳).
- **독립 검증기** `scratch/p945/verify945.py`(§942 꼴, 프로젝트 도구를 들이지 않음): 스테이지·명령·run, 객체를 스스로 해석(`WDISP22`·`WDISP30`·`HI22`/`LO10`+PAIR 의 전체 대상을 원본에서 스스로 만든 '재배치 자리 → 원본 전체 대상' 표와 맞대고, 그 표의 자리 집합과 객체의 재배치 자리 집합이 같음; §942 검증기는 재배치 없는 낱말을 바이트만 보아 받았으므로(`scratch/p942/verify942.py:243`) 이 점을 더함; 음성: 짝 하나를 같은 바이트의 숫자 명령으로 바꾼 객체가 잡힘), 기호 224·미정의 집합, 글(문자열·0 낱말 자리와 값, 명령 줄 주석 낱말 = 원본), 07·도구 불변, 계획 접두.
- **앞 검증기**(D246): verify944 본문(1–14 절)만 다시 돌립니다. 기준은 `scratch/p945/verify944-body-pre945.out`(ALL OK 14 / 14, `135fd917`). 예측: 14 절(07·도구·09 의 git status, `scratch/p944/verify944.py:330`)이 새 도구·시험·기록 때문에 FAIL, 끝 줄 `FAILURES 13 / 14`(통과 13).
- **한계**: SPARC 컴파일만입니다. 글은 원본 바이트로 만든 재구성이고, 파일 이름·자리·원래 파일 나눔과 범위 밖 자료의 주인은 정하지 못합니다.
- **다음**: supported 이면 받아들임과 파일 이름·자리를 여쭙니다(D259).

### 945.5 교차검토(codex, 코딩 전, 2026-11-27; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 11 건을 하나씩 다시 셈하거나 열어 판정했습니다(`scratch/p945/_codexcheck.py`·`.out`, `facts6.py`·`facts7.py`·`_facts6.out`·`_facts7.out`·`_facts7b.out`, `facts4.py`·`_facts4.rerun.out`). 내 초안의 오류부터 적습니다.

내 오류:
1. 커널 주소 `sethi` 를 137 로 적었습니다. 쓰는 곳 수의 분포(0:4, 1:128, 2:1, 3:1)를 python 으로 더하지 않고 적은 잘못이고, 바른 값은 134 입니다.
2. '그 밖의 `sethi` 400 은 상수' 에 `nop` 305 가 들어 있었습니다(상수 95).
3. §942 의 쓰는 곳 규칙을 그대로 옮겨, 조건 분기 뒤의 `_bcopy_res` 저장 둘을 놓쳤습니다(쓰는 곳 133 → 135, 정수 적재·저장 87 → 89, 밖 118 → 120).
4. 문자열 넷째·다섯째를 '가리키는 것 없음' 으로 적었습니다. 이 셈들로 찾지 못한 것입니다. 또 그 셈은 인라인 스니펫이라 파일로 남지 않았습니다(`facts4.py` 로 남기고 다시 돌려 출력이 같음을 확인).

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | facts1·2·3·5 출력 재현; 기호 224/자리 210, 거부 146 의 꼴별 수 | `_facts1.out`·`_facts2.out` 열람(같은 수), python 140 = 32+4+16+32+7+1+48, 146 = 140+2+4 | ✅ 채택 |
| 2 | 커널 `sethi` 는 134; '400' 중 `nop` 305, 상수 95 | `_codexcheck.out` C2(534 = 134 + 305 + 95) | ✅ 채택(내 오류 1·2) |
| 3 | `writes()` 가 부동소수 적재·저장을 정수 쓰기로 봄; 셈은 그대로 | `m4_sparc_locore.py:69`–72 열람(`STORE`·`ASI_STORE` 밖이면 `{rd}`), `_facts6.out`(차이 []; `writes(stf)` = {0}) | ✅ 채택: 새 도구에서 둘 다 고침 |
| 4 | 분기 뒤 쓰는 곳 둘(`_bcopy_res`, 0xf0094fe0·0xf00950a8)을 놓침 | `_codexcheck.out` C4(`sethi`; `bne,a`; `nop`; `st %g0,[%o5+768]`; `uses_of` []), `_facts7.out`(확장 규칙이 이 둘만 더함, `%lo` 어김 0) | ✅ 채택(내 오류 3): 945.2 1(다) |
| 5 | 쓰는 곳 없는 둘은 `%sp` 와 견주는 경계 상수 0xf0000000 | `_codexcheck.out` C5(`sethi`; `subcc %g1,%sp,%g0` 등) | ✅ 채택: 숫자로 둠(§942 와 같음) |
| 6 | 문자열 길이·채움 맞음; 넷째·다섯째는 '찾지 못함' 으로; `facts4.py` 없음 | `facts4.py` 를 만들고 다시 돌려 `_facts4.out` 과 `cmp` 같음; 채움 3·3·0·0·1 은 `_facts1.out` | ✅ 채택(내 오류 4) |
| 7 | 명령 철자가 표준; `+%g0` 로 i = 0 유지; 홀수 이중 레지스터 없음; `swapa` 둘 i = 0, ASI 0x20 | `_facts2.out` 의 낱말(`f0fe4400`·`d0fa4400`: i 비트 0, python: 둘 다 op3 0x1f·i 0·ASI 0x20), §940 `address()` 열람(`m4_sparc_fronttail.py` 72 행) | ✅ 채택: 홀수 이중·rd ≠ 0 의 `%fsr`/`%fq` 를 단정으로 거부. NeXT `as` 의 실제 받아들임은 탐침 결과로 확인 |
| 8 | `.ascii` 에 NUL 하나와 채움; `\`·`"` escape; `!` 주석에 cpp 에 걸릴 글을 두지 않음 | 문자열 다섯의 글 열람(`_facts1.out`, 따옴표·역사선·`!` 없음) | ✅ 채택: 945.2 1(라) |
| 9 | 재배치가 빠져도 바이트가 같으면 통과하는 구멍(§942 검증기 243 행); 재배치 자리 관문과 음성 시험 | `scratch/p942/verify942.py:240`–250 열람(`if k not in prim: if w != g: bad`) | ✅ 채택: 관문·검증기·음성 시험에 넣음 |
| 10 | 앞 검증기 예측(14 절 FAIL, `FAILURES 13 / 14`) 맞음 | `scratch/p944/verify944.py:330` 의 14 절 열람(정확한 git status 목록 비교), 기준 출력 `135fd917` | ✅ 채택 |
| 11 | 바깥 `WDISP22` 는 §942 객체에 이미 있음; 이름 보존 | `scratch/p942/verify942.out` 6 행 열람, `_facts7.out` 의 재배치 종류(4 WDISP22 extern 3) | ✅ 채택: 945.1 에 적음 |

### 945.6 결과(2026-11-27; 기록 `09_validation/reconstruction/m4-sparc-midasm-945-20261126.json`, SHA f502746b; `verify945` ALL OK 12 / 12, 1.4 초)
내 오류(먼저): 계획 단계의 오류 넷(커널 `sethi` 137, 상수 400 에 `nop` 포함, 조건 분기 뒤 `_bcopy_res` 쓰는 곳 둘 누락, 문자열 넷째·다섯째를 '가리킴 없음' 으로 적음)은 945.5 에 적고 코딩 전에 고쳤습니다. 기록 이름의 날짜(20261126)는 계획에서 정한 이름을 그대로 쓴 것입니다(실행은 2026-11-27). 코딩·실행 중 오류는 셋이었고 모두 실행 전에 잡았습니다.
1. `run945.sh` 를 만드는 스크립트가 바꿀 `m4p942` 의 수를 9 로 짐작해 단언했습니다. 실제는 7(머리줄 2 + 5)이었고, 쓰기 전에 단언이 멈췄습니다. 줄마다 연 뒤 다시 만들었습니다.
2. 시험의 바깥 분기 기대 줄(`ba sys_rtt` 의 자리·낱말)을 짐작으로 적었습니다. 시험을 돌리기 전에 생성 글을 열어 실제 줄(0xf0095220 `10bdb8a0`, 0xf0095c68 `ba,a st_chk_flt`)로 바꿨습니다.
3. 독립 검증기의 음성 시험 식에 늘 참인 튜플이 들어갔습니다. 돌리기 전에 지워 실제 포함 검사만 남겼습니다.
- **p01 이 첫 시도에 supported** 입니다(`scratch/p945/iter.tsv`): 글 `scratch/p945/iter/p01/midasm.s`(SHA `0cbdb76c…`, 3,479 줄: 명령 2,861 + `.long 0` 넷 + `.ascii` 다섯 + `.byte 0` 열둘, `.globl` 224, `.word` 0), run `m4p945-sparc-p01`(2 명령 모두 0, stderr 빈 것, 도구 지문 앞 = 뒤 = §943 뒤), 객체 `P945p01__midasm.o`(SHA `ee738334837c…`).
  - 관문 다섯 모두 참: MH_OBJECT·SPARC·`__text` 11,684 B 하나(정렬 2^2), 정의 224 와 미정의 87 이 생성기 집합과 같음, 재배치 자리 288(HI22 132·LO10 135·WDISP30 12·WDISP22 9)이 기대와 같음(빠짐·남음·종류 틀림 0, 자리마다 하나).
  - L1: OBJECT_MATCH(사유 없음), 구간 210 의 시작·끝이 원본 입구·끝과 같고 모두 MATCH, 낱말 차이 0. 비교를 두 번 돌려 기록이 바이트째 같았습니다.
- **시험** `test_m4_sparc_midasm.py` 5 OK(`scratch/p945/test_midasm.out`), §942 도구 시험 4 OK 그대로.
- **독립 검증** `scratch/p945/verify945.py`(SHA `56843f06`): 스테이지·명령·run, 원본(기호 224/자리 210, 자체 문자열 찾기 = 계획 다섯, 0 낱말 = 계획 넷), 자체 지도(커널 `sethi` 134, 쓰는 곳 135, `_bcopy_res` 둘 포함), 객체(자체 해석기가 재배치 자리 집합까지 맞댐), 자체 시험 일곱(재배치 하나를 빼고 낱말을 원본 값으로 둔 사본이 '재배치 자리 빠짐' 으로 잡힘 포함), 기록, 글, 불변, 문서 — ALL OK 12 / 12. 앞 검증기(D246)는 verify944 본문이 예측대로 git status 한 줄만 FAIL 로 바뀌어 `FAILURES 13 / 14` 였습니다.
- **한계**: SPARC 컴파일만입니다. 글은 원본 바이트로 만든 재구성이며, 파일 이름(`midasm.s` 는 탐침용 임시)·07 자리·원래 파일 나눔·범위 밖 자료의 주인은 정하지 않았습니다.
- **다음**: 받아들임과 파일 이름·자리를 사용자 결정 D259 로 여쭙니다.

## 946. M4-SPARC-16 — D259 반영: 가운데 구간 어셈블리 덩어리 `midasm.s` 를 SPARC 덮어쓰기로, 235 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-11-27; 실기는 컴파일만, 07 본 트리 불변)

### 946.1 사실(python; `scratch/p946/_facts.out`·`_facts2.out`)
- **받아들일 글**: §945 p01 `scratch/p945/iter/p01/midasm.s`(3,479 줄, 118,025 B, ASCII, SHA 0cbdb76c)입니다.
  - 탐침 스테이지 파일 `08_build/runs/tools/m4p945-p01-stage/src/machdep/sparc/midasm.s` 와 같습니다.
  - 탐침 객체는 `08_build/runs/m4p945-sparc-p01/out/P945p01__midasm.o`(SHA ee738334)이고, 기록 f502746b 에서 supported 입니다.
  - 탐침 고정값: 스테이지 목록 7fe4d370, 명령 파일 100809cb, 출력 목록 ddd992f9, 지문 999e6571(= §943 뒤 지문), 바탕 `m3p943-stage` 목록 7fea3abd. 모두 기록의 입력 해시와 같습니다.
- **자리**(D259): `07_kernel/v183.34/sparc/src/machdep/sparc/midasm.s` 입니다. 이 자리와 07 본 트리·공통 덮어쓰기의 같은 경로에는 파일이 없습니다. 같은 디렉터리에는 `locore.s`(§943)와 SPARC 머리 일곱이 있습니다.
- **`stage_sparc.py`**(3600 줄): `SPARC_C` 는 45 항목(ast 로 셈; 229–273 행)이고, `.s` 는 `sparclib.s`(941)·`locore.s`(943) 둘입니다. 등록된 `.s` 는 첫 계획이 941 이상이면 받습니다(`overlay_kind`).
- **전체 run `m3p943-cc`**(명령 파일 SHA 9d7c56cd): RUN 468·EXPECT 235 이고, 마지막이 `locore`(RUN 466–467, EXPECT 234)입니다. 스테이지 `m3p943-stage` 는 894 파일, `replaced` 67·`added` 12 이고, 관문 `08_build/artifacts/m3p943/gates/gates.json` 은 63(모두 참, 마지막 `sparc941`)입니다.
- **문서**: PROVENANCE 1343 줄, MODIFICATIONS 878 줄, README 61 줄(나눈 줄)이며, 셋 모두 `midasm` 은 0 번입니다. README 에서 libc 디렉터리 경로·`` `dihelp.c` ``·`` `sparclib.s` ``·`` `sparc/src/machdep/sparc/locore.s` ``·`` `--plan 943` `` 는 한 번씩이고(§935·§939·§941·§943 의 README 검사가 셈), 46 행은 `` `--plan 943` 부터 스테이징됩니다. `` 로 끝납니다.
- **시험**: `test_stage_sparc.py` 3181 줄, 시험 73(저장 출력 73 OK).
- **앞 검증기 기준점**(D246): `verify945` 본문(1–11 절) 출력 `scratch/p946/verify945-body-pre946.out`(5361cf1b)은 ALL OK 11 / 11 입니다.
- **M4 장부**: §943 뒤 82 입니다. 이 단위의 기호는 224(자리 210)이므로 받아들이면 306 입니다.

### 946.2 방법(§943 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_maadopt.py`)
1. **07 기록**(`scratch/p946/write946.py`; 고치기 전 보존본):
   - 새 파일 `07_kernel/v183.34/sparc/src/machdep/sparc/midasm.s` = p01 바이트 그대로입니다(표지 줄 없음; 머리 주석이 plan 945·D024·D237·D258 을 적음).
   - PROVENANCE 끝 한 행(`authored`; 도구·SHA, D024·D237·D258·D259, 파일 SHA, 파일 이름은 프로젝트 선택, 증거 §945 기록·이 절 기록)입니다.
   - MODIFICATIONS 한 행입니다. 앞 반영 도구들이 `` `v183.34/sparc/<경로>` `` 꼴 선택자로 자기 행을 한 번 세므로(`m4_sparc_dihadopt.py:247`·`m4_sparc_ftadopt.py:235`·`m4_sparc_libcadopt.py:334`·`m4_sparc_lcadopt.py:241`), 새 행은 앞 덮어쓰기의 그 선택자를 쓰지 않습니다.
   - README 46 행 끝 한 문장입니다. 앞 절들이 한 번으로 세는 다섯 토큰은 쓰지 않고, `` `sparc/src/machdep/sparc/midasm.s` `` 와 `` `--plan 946` `` 를 한 번씩 적습니다.
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯, §943 꼴):
   - `SPARC_C` 마지막 항목 뒤에 `src/machdep/sparc/midasm.s`: 946(46 항목)을 넣습니다(옛 마지막 줄의 `}` 가 `,` 로 바뀜). `overlay_kind` 는 고치지 않습니다.
   - 머리 설명에 Plan 946 문단, 상수 `STAGE_943`·`STAGE_943_SHA`(7fea3abd…)·`MIDASM`·`MIDASM_PROBE`(`m4p945-p01-stage`)·`MIDASM_SHA`(0cbdb76c…), `precheck_946`(m3p943-stage 경로 + `midasm.s` 하나, 나머지 같음, = 탐침 스테이지 파일, 출처 SPARC 덮어쓰기).
   - 사슬 셋(`ts`·`pre`·관문 `(943, STAGE_943)`; 관문 64, 새 `sparc943`)과 허용 계획 946 을 더합니다.
   - 시험 `test_precheck_946`: 양성·음성, 946 앞 허용 계획 모두에서 `skip`, 등록되지 않은 `.s` 는 여전히 거부, `locore.s` 943·`sparclib.s` 941 그대로. 73 → 74 입니다.
3. **스테이지** `m3p946-stage`(`base` 는 `m3p809-stage` 그대로, `test_stage` 는 `m3p943-stage`; `replaced` 67·`added` 13, 895 파일 — `added` 는 덮어쓰기 복사의 누적, `stage_sparc.py:2255`), **관문** `08_build/artifacts/m3p946/gates/gates.json`(64, 모두 참)입니다.
4. **명령** `m3p946-cc`: `m3p943-cc` 의 줄에서 출력 앞머리 `V943__` 만 `V946__` 로 바꾸고, 끝에 §945 p01 의 `-M`·컴파일 줄(출력 `V946__S4_004__midasm.o`)과 EXPECT 를 붙입니다. RUN 470·EXPECT 236 입니다(명령 차례는 원본 이미지 차례가 아님, §943.1).
5. **실기** `scratch/p946/run946.sh`(§943 꼴): LOCK·gnfsd 를 먼저 봅니다. 지문 앞 = §945 p01 뒤(999e6571)이고, 상태 470 줄이 모두 0 이어야 합니다(셈은 python).
6. **반영 비교**(새 도구; 앞 도구는 들이되 고치지 않음):
   - 235 객체가 `m3p943-cc` 와 파일째 같고, 명령 0–467 의 상태·`.err`·`.out` 이 같아야 합니다.
   - `midasm` 객체는 §945 p01 객체와 파일째 같고, 로그도 같아야 합니다. 탐침 쪽은 `m4_sparc_midasm` 의 `commands('01')`·`run_info('01', …)` 를 쓰고, 그 입력을 위 고정값으로 맞댑니다.
   - 판정은 `m4_sparc_midasm` 의 `gates(ob, syms, undef, want_relocs, block)`(정의되지 않은 이름 = 생성기 집합, 재배치 자리 = 기대 집합)·`judge(global_ok, state, gates, l1, block)` 로 supported 여야 합니다(`generated(O)` 는 `gen, undef, want_relocs, pairs`, `block = block_syms(O)`). 07 파일 = 생성기 출력도 봅니다.
   - M4 장부는 82 → 306(기호 이름 224, 자리 210)입니다. 기록 꼴은 §943 과 같이 `added`·`before_accepted`·`note`·`accepted` 입니다.
   - 문서 행·문장, 스테이지·관문, D258·D259 행도 봅니다(D259 의 선택은 하나: "midasm.s 로 받아들임 (Recommended)"). 도구 해시 목록은 §943 목록에서 자기 이름을 `m4_sparc_maadopt.py` 로 바꾸고 `m4_sparc_midasm.py` 를 더합니다.
   - 기록 `09_validation/reconstruction/m4-sparc-midasm-adopt-20261127.json` 은 두 번 같아야 합니다.
7. **시험** `test_m4_sparc_maadopt.py`: 명령 대응, 받아들임 조건, README 문장입니다.
8. **회귀**: §943 의 89 + §943 반영 비교 = 90 입니다. 도구 칸 차이는 `stage_sparc.py` 만이고(기준 `scratch/p943/re<plan>.json`, 새 일은 기록), 925·929 예외는 §943 과 같이 둡니다.
9. **독립 검증** `scratch/p946/verify946.py`(§943 꼴; §945 검증기의 자체 지도·재배치 자리 해석기를 옮김): 07·스테이지·관문·명령·run, 235 짝, `midasm` 객체(스스로 해석, 재배치 자리 집합까지), 기록, 도구(`stage_sparc.py` 의 바뀐 옛 줄 다섯), 회귀, 문서.
   - **앞 검증기**(D246): `verify945` 본문만 다시 돌립니다. 예측: 10 절 `unchanged`(07·10_tools·09 의 git status) OK → FAIL, 11 절 `documents`(계획 접두)는 OK 그대로, 끝 줄 `FAILURES 10 / 11`.

### 946.3 하지 않는 것
- 07 본 트리·공통·m68k, x86·m68k 컴파일, 링크, 커밋은 하지 않습니다.
- 앞 도구·기록·검증기는 고치지 않습니다(`stage_sparc.py` 와 그 시험만).
- 범위 밖 자료의 정의, 링크 차례, 원래 파일 나눔은 이 절에서 정하지 않습니다.

### 946.4 교차검토(codex, 코딩 전, 2026-11-27; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 12 건을 하나씩 열어 판정했습니다. 내 오류부터 적습니다.

내 오류: `facts.py` 의 `SPARC_C` 셈을 정규식으로 해 44 가 나왔습니다(첫 항목을 놓침). ast 로 다시 세어 45 를 얻었고(`_facts2.out`), 초안에는 45 를 적었습니다. codex 는 D259 를 `DECISIONS.md` 262 행으로 인용했으나 263 행입니다(262 행은 D258).

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 글·탐침 고정값 맞음 | `_facts.out` 열람(118,025 B, 3,479 줄, 0cbdb76c, 고정값 다섯이 기록 입력과 같음) | ✅ 채택 |
| 2 | `m3p943-cc` 468/235, 스테이지 894/67/12, 관문 63, 문서 줄·README 토큰, 시험 73 맞음 | `_facts.out` 열람 | ✅ 채택 |
| 3 | `SPARC_C` 45(정규식 44 는 틀림), 장부 306 | `_facts2.out`(ast 45, 229–273 행), python 82 + 224 = 306 | ✅ 채택(내 오류) |
| 4 | 스테이지 895/67/13; `added` 는 누적; `test_stage` 를 `m3p943-stage` 로 | `stage_sparc.py:2248`–2256 열람(`BASE` 에서 시작, `replaced, added = [], []`), 2278 행 `ts` 사슬 | ✅ 채택: 946.2 의 3 에 적음 |
| 5 | 관문 `sparc943` 으로 64, 명령 470/236 | `stage_sparc.py:3399` 열람(`G['sparc%d' % n]`), python 468 + 2·235 + 1 | ✅ 채택 |
| 6 | 바뀐 옛 줄 다섯 = 273·2278·2279·3395·3583 | 그 다섯 줄을 열어 봄(`locore.s': 943}`, `ts =`, `pre =`, 관문 사슬 끝, `assert PLAN in`) | ✅ 채택 |
| 7 | 문서 추가가 앞 반영 검사를 깨지 않음; README 가 피할 토큰 다섯; MODIFICATIONS 선택자 | `m4_sparc_dihadopt.py:247`·`m4_sparc_ftadopt.py:235`·`m4_sparc_libcadopt.py:334` 열람(`` `v183.34/sparc/%s` `` 선택자) | ✅ 채택: 946.2 의 1 에 적음 |
| 8 | 회귀 90 건, 기준 `scratch/p943/re<plan>.json`, 932–934 허용 빈 것 유지 | `scratch/p943/regress.py:73` 열람(`set() if plan in (932, 933, 934) else ALLOWED`) | ✅ 채택 |
| 9 | 925 예외는 그대로 `as_predicted` | `scratch/p943/regress.py` 60–66 행 열람(넷 문서 입력 해시 = 지금 파일, `readme_ok`·`expected` 거짓) | ⚖️ 부분 채택: 논리는 맞음, 실제 결과는 회귀 실행으로 확인 |
| 10 | §945 탐침 도구는 영향 없음 | `m4_sparc_midasm.py` 의 입력 목록(얼린 스테이지·run 만, 문서·`stage_sparc.py` 없음) 열람 | ✅ 채택 |
| 11 | 앞 검증기 예측(10 절만 FAIL, `FAILURES 10 / 11`) 맞음 | `scratch/p945/verify945.py:463` 의 10 절과 11 절(계획 접두) 열람 | ✅ 채택 |
| 12 | 새 도구의 API·장부 꼴·D259 선택 하나·도구 해시 목록을 밝힐 것 | `m4_sparc_midasm.py:316`(`gates` 서명) 열람, `DECISIONS.md:263` 열람 | ✅ 채택: 946.2 의 6 에 적음 |

### 946.5 결과(2026-11-27; 기록 `09_validation/reconstruction/m4-sparc-midasm-adopt-20261127.json`, SHA 4cd92921; `verify946` ALL OK 16 / 16, 0.9 초)
내 오류(먼저): 계획 단계의 오류(정규식 `SPARC_C` 셈 44)는 946.4 에 적었습니다. 코딩 중 오류는 셋이었고, 모두 실행 전에 잡았거나 결과에 쓰지 않았습니다.
1. `run946.sh` 를 만들 때 전역 치환이 머리 주석의 "the 235 m3p943-cc objects" 까지 `m3p946-cc` 로 바꿨습니다. 실행 전에 주석만 되돌리고, 그 줄 밖에 `m3p943` 이 없음을 단정했습니다.
2. 회귀 스크립트를 만드는 단언에서 `scratch/p943/` 의 수를 2 로 적었으나 머리 주석까지 3 이었습니다. 쓰기 전에 단언이 멈췄고, 줄을 연 뒤 3 으로 고쳐 다시 만들었습니다.
3. 회귀 뒤 확인 명령에 셸 `grep -c` 를 하나 넣었습니다(출력은 버렸고, 셈은 같은 명령의 python 으로 함). 셸 셈을 쓰지 않는 규칙을 어긴 것이며 결과에는 쓰지 않았습니다.
- **07**: `07_kernel/v183.34/sparc/src/machdep/sparc/midasm.s` = §945 p01 그대로(0cbdb76c), PROVENANCE 1343 → 1344, MODIFICATIONS 878 → 879, README 46 행 끝 한 문장(앞 다섯 토큰 한 번씩 그대로, `midasm` 경로·`--plan 946` 한 번씩). `scratch/p946/write946.py`.
- **`stage_sparc.py`** 3600 → 3631 줄(더함 31, 바뀐 옛 줄 다섯: 273·2278·2279·3395·3583), `SPARC_C` 46. 시험 74 OK(`test_precheck_946` 더함).
- **스테이지** `m3p946-stage`(895 파일, `replaced` 67·`added` 13, 사전 검사 3/3, 목록 48e79644), **관문** 64(모두 참, 새 `sparc943`; 29 초).
- **run** `m3p946-cc`(RUN 470·EXPECT 236): 상태 470 줄 모두 0, 도구 지문 앞 = 뒤 = §945 p01 뒤.
- **반영 비교**(새 도구 `m4_sparc_maadopt.py`, 시험 3 OK; 두 번 돌려 같음): 받아들임 열쇠 열 모두 참. 235 객체가 `m3p943-cc` 와 파일째 같고 명령 0–467 의 상태·로그도 같음. `midasm` 객체는 §945 p01 객체(ee738334)와 파일째 같고 로그도 같으며, §945 판정(관문 다섯·L1 OBJECT_MATCH 구간 210)으로 supported. **SPARC M4 장부 82 → 306**(기호 이름 224, 자리 210).
- **회귀** 90 건 모두 OK(`scratch/p946/regress.py`·`.out`, 1 분 24 초): 도구 칸 차이는 `stage_sparc.py` 만, 925·929 예외는 예측대로.
- **독립 검증** `scratch/p946/verify946.py`(SHA `34966153`): 07·스테이지·관문·명령·run·235 짝·원본·자체 지도·객체(재배치 자리 집합까지)·자체 시험·탐침 객체와 로그·기록·도구·회귀·문서 — ALL OK 16 / 16. 앞 검증기(D246)는 verify945 본문이 예측대로 `unchanged` 만 FAIL 로 바뀌어 `FAILURES 10 / 11` 이었습니다.
- **한계**: SPARC 컴파일만입니다. 글은 원본 바이트로 만든 재구성이며, 파일 이름은 프로젝트 선택이고, 원래 파일 나눔·범위 밖 자료의 주인·링크 차례는 정하지 않았습니다.
- **다음**: 다음 M4-c 단위를 사용자 결정 D260 으로 여쭙니다(§944.2 의 차례: M4-c2 작은 키 C, M4-c3 작은 어셈블리 조각, M4-c4 큰 C).

## 947. M4-SPARC-17 — D260: 가운데 구간의 작은 키 C 일곱 단위를 07 의 x86·m68k 파일 그대로 SPARC 로 컴파일하는 탐침(코딩 전 계획, 2026-11-27; 07 변경 없음, 실기는 컴파일만)

### 947.1 사실(python; `scratch/p947/_facts1.out`·`_facts1b.out`·`_facts2.out`·`_facts3.out`)
- **단위 일곱**(§944 기록의 키 행; 원본 함수 이름·자리·크기, 모두 합 2,560 B·함수 17):
  - `checksum_16`(`sparc-271`): `_checksum_16` 0xf00976e4 96 B.
  - `kern_machdep`(`sparc-284`): `_check_cpu_subtype` 0xf0099a24 20 B, `_grade_cpu_subtype` 0xf0099a38 20 B.
  - `vm_machdep`(`sparc-343`): `_pagemove` 0xf00aa288 28 B.
  - `in_cksum`(`sparc-282`): `_in_cksum` 0xf0098e88 408 B.
  - `ufs_machdep`(`sparc-344`): `_allocbuf` 0xf00aa2a4 464 B, `_bfree` 0xf00aa474 16 B.
  - `mem`(`sparc-355`): `_mmread` 0xf00b2388 32 B, `_mmwrite` 0xf00b23a8 32 B, `_mmrw` 0xf00b23c8 520 B.
  - `cons`(`sparc-353`): `_cnopen` 0xf00b1870 428 B, `_cnread` 80, `_cnwrite` 80, `_cnioctl` 208, `_cnselect` 80, `_cngetc` 20, `_cnputc` 28(0xf00b1bf0).
  - 행의 경계는 M2 키 행이며 원래 객체의 경계를 증명하지 않습니다(§944).
- **후보 글**(07 본 트리, 둘 다 있음): `07_kernel/src/machdep/i386/<단위>.c`(x86)와 `07_kernel/src/machdep/m68k/<단위>.c`(m68k, D103).
  - x86 G1 객체(`08_build/runs/s6ln-g1a/out`)의 외부 텍스트 기호: `vm_machdep` 는 `_kernacc`·`_pagemove`(원본 SPARC 행에는 `_pagemove` 만), 나머지는 원본 행과 이름 집합이 같습니다. x86 `vm_machdep`·`mem` 객체에는 `__data`(·`__const`)가 있습니다.
  - m68k 객체(`08_build/runs/m7p787-cc1/out`): `in_cksum` 에 `_oc_cksum`, `mem` 에 `_mmmmap`·`_mmopen` 이 더 있고, 나머지는 원본 행과 이름 집합이 같습니다. m68k `vm_machdep`·`mem` 에는 `__cstring` 이 있습니다.
  - 다른 아키텍처 어셈블리: x86 `in_cksum.c:25` 의 `asm(`, m68k `in_cksum.c:60` 의 파일 범위 `asm(`(`_oc_cksum`, D111), x86 `vm_machdep.c` 가 부르는 `machdep/i386/cpu_inline.h` 의 `asm volatile`(44·58·69 행). 모두 조건 없이 쓰이므로 SPARC 에서는 컴파일되지 않을 것으로 봅니다(예측). 나머지 파일에는 아키텍처 조건문이 없고, `cons` 만 `#if NCPUS > 1` 이 있습니다.
  - COMMON: 스테이지 머리의 임시 정의(`bsd/sys/buf.h:110` `struct buf *buf;` 등, KERNEL 아래)와 두 `cons.c` 의 `struct tty cons, *cons_tp;`(i386 48 행)는 외부 COMMON 기호가 됩니다. M5 탐침은 원본에 있는 외부 COMMON 을 관문에서 허용했습니다(`m5_sparc_procdup.py:80`–87; m68k D136 과 같은 규칙).
- **스테이지** `m3p946-stage`(895 파일): x86 파일 일곱은 07 그대로 있고, `src/machdep/m68k/` 는 0 파일입니다.
  - 머리: SPARC 줄의 `-I`(`checksum_16`·`kern_machdep` 는 10 개, 나머지는 `src/components/driverkit-1` 을 더해 11 개; `src/generated`·`src/src`·… `src/nextdev/ansi`)에서, 직접 `#import` 만 보면 x86 파일 일곱의 `#import` 는 모두 스테이지에 있습니다. m68k 파일은 `kern_machdep.c:29` 의 `<m68k/cpu.h>`, `mem.c:47` 의 `<m68k/mmu.h>` 와 `<dev/m68k/snd_dspreg.h>` 가 스테이지에 없고(조건 없는 `#import`), `m68k/cpu.h`·`m68k/mmu.h` 는 07 어디에도 없습니다(`snd_dspreg.h` 는 `07_kernel/nextmach/nextdev` 뿐). 그래서 m68k `kern_machdep`·`mem` 은 그대로는 `-M` 단계부터 실패할 것으로 봅니다(예측, 판정 기준 아님). 함수 차례는 원본 행과 x86·m68k 객체가 같습니다(`_facts4.out`; m68k `mem` 은 앞뒤에 `_mmopen`·`_mmmmap` 이 더 있음).
- **x86 G1X 줄**(`m3p809-g1x.cmd`, SHA deaee386): 일곱 모두 한 줄씩 있습니다. 여섯은 커널 묶음 `-g -O3 -fno-omit-frame-pointer` 가 있어 `m3_sparc_wide.sparc_line` 으로 SPARC 줄(D183 `-g -O2 -fno-omit-frame-pointer`)이 됩니다. `kern_machdep` 줄은 이미 `-g -O2 -fno-omit-frame-pointer` 이고 `-Isrc/components/driverkit-1` 이 없어(`cons` 줄과의 낱말 차이 둘) `sparc_line` 이 거부합니다.
- **기준**: 도구 지문 `08_build/artifacts/m3p946/tools-post.txt`(999e6571). 앞 검증기 기준점(D246): `verify946` 본문(1–14 절) 출력 `scratch/p947/verify946-body-pre947.out`(f0bcea1c, ALL OK 15 / 15).

### 947.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_mdc.py` + 시험; 앞 도구는 들이되 고치지 않음)
1. **탐침 스테이지** `08_build/runs/tools/m4p947-stage` = `m3p946-stage` + `src/machdep/m68k/<단위>.c` 일곱(07 본 트리 바이트 그대로). 다른 파일은 같음을 단정합니다. m68k 머리는 넣지 않습니다(07 그대로의 시험).
2. **명령**(run 하나 `m4p947-sparc`; 파일마다 `-M` 줄 + 컴파일 줄, RUN 28·EXPECT 14):
   - x86 파일: G1X 줄을 `sparc_line`(driverkit 아님)으로 바꿉니다. `kern_machdep` 만 `-arch i386` → `-arch sparc` 와 출력 이름만 바꾸고, 그 최적화 묶음이 D183 묶음과 같음을 단정합니다.
   - m68k 파일: 같은 단위의 x86 에서 만든 SPARC 줄에서 `-c src/src/machdep/i386/<단위>.c` 만 `-c src/src/machdep/m68k/<단위>.c` 로 바꿉니다.
   - 출력 이름 `P947x__<x86 열쇠>__<단위>.o`·`P947m__<x86 열쇠>__<단위>.o`. 도구는 줄 사이 낱말 차이가 위에 적은 자리뿐임을 단정합니다. 색인: `-M` 은 0·2·…·26, 컴파일은 1·3·…·27, EXPECT 는 컴파일 색인 // 2(python 확인).
3. **실기** `scratch/p947/run947.sh`(§932 꼴): LOCK·gnfsd 확인, 지문 앞 = §946 뒤, run, 지문 뒤 = 앞. `kr_run` 은 명령마다 상태를 적고 끝까지 돌지만(`kr_run.py:245`–252), 실패가 있으면 게시하지 않습니다. 그래서 §932 와 같이 스테이지 파일 전체를 실기 `output.manifest` 와 맞대고 객체는 `stage/` 에서 읽습니다. collect 출력은 실패한 모든 색인의 `command N exit RC` 줄과 실패한 컴파일의 EXPECT 빠짐 줄로만 되어야 하고, `-M` 실패는 같은 단위의 컴파일도 실패할 때만 허용합니다(§932 의 `-M` 거부를 이 범위로 넓힘; m68k 머리 빠짐 예측 때문). 입력·도구·상태·준비·정규 파일 검사(§932 `run_info`)는 그대로 두고, run 무결성 실패는 후보 관문 실패와 따로 둡니다.
4. **판정**(`compare`, 객체마다; 실행 전 고정):
   - 실패 갈래: `-M` 실패는 `preprocess failed`, 컴파일만 실패는 `compile failed` 로 따로 셉니다(stderr 를 적음).
   - 관문: `MH_OBJECT`·SPARC·빅엔디언; 절이 정확히 `__TEXT,__text` 하나(빈 절도 거부)이고 크기 = 원본 행 합; 정의 텍스트 기호 = 원본 행의 외부 이름들이 원본과 같은 상대 자리에, 그 수와 이름이 정확히 같음(지역 텍스트·자료 정의·ABS·INDR·중복 거부). 미정의 기호는 허용하고(부름), 외부 COMMON 은 그 이름이 원본에 정의된 기호일 때만 허용하며 이름과 원본 절을 적습니다(M5 규칙). 이 관문으로 x86 `vm_machdep`·`mem` 처럼 문자열·자료 절이 남는 객체는 바이트가 맞아도 `gate` 가 됩니다(한계로 적음).
   - 지지: L1 비교에서 `__TEXT,__text` 를 원본 행 첫 함수 자리에 고정하고(L1 은 절 전체를 한 번 옮길 뿐 함수를 다시 놓지 않음, `l1_sparc.py:209`; `ranges` 는 강제하지 않으므로 이름·수·자리·`image_range` 를 도구가 따로 봄), 사유 없는 `OBJECT_MATCH`, 함수 모두 `MATCH`(바이트·참조 차이 0, 미검증 0)이며 함수 `image_range` 가 원본 자리·크기와 같아야 합니다(`cons` 의 상대 자리 0·428·508·588·796·876·896).
   - 갈래: `supported` / `not supported`(관문 통과, 바이트 다름) / `gate`(절·기호가 다름; 무엇이 다른지 적음) / `compile failed`. `supported` 가 아니면, 컴파일되어 읽을 수 있는 SPARC 객체에 한해 이름별 함수 비교(`m5_sparc_probe.func_report`; 함수마다 절 전체를 옮겨 맞대는 진단, `m5_sparc_probe.py:311`)를 적어 다음 탐침의 단서로 둡니다.
   - 진단: 같은 단위의 x86·m68k 객체가 파일째 같은지, `-M` 출력.
5. **기록** `09_validation/reconstruction/m4-sparc-mdc-947-20261127.json`(두 번 같음). 지지는 받아들임이 아닙니다.
6. **시험** `test_m4_sparc_mdc.py`: 줄 만들기(`kern_machdep` 꼴 포함, 낱말 차이), 관문(절·크기·기호 자리·지역·자료), 판정 갈래, 섞인 성공의 collect 꼴과 `-M` 실패 거부.
7. **독립 검증** `scratch/p947/verify947.py`(프로젝트 도구를 들이지 않음): 07·탐침 스테이지·명령 줄(스스로 만듦)·run 무결성·지문, 객체 절·기호, 지지된 객체는 낱말 하나하나를 재배치를 풀어 원본과 맞댐, 자체 시험, 기록, 도구 불변, 계획 접두.
   - **앞 검증기**(D246): `verify946` 본문만 다시 돌립니다. 예측: 12 절 `tools`(10_tools 의 git status)만 OK → FAIL(새 도구·시험), 끝 줄 `FAILURES 14 / 15`. 07 은 바뀌지 않으므로 1 절은 OK 그대로입니다.

### 947.3 하지 않는 것
- 07 변경, `stage_sparc.py` 변경, m68k 머리를 탐침 스테이지에 넣기, 링크, 커밋. 지지된 것의 받아들임과 맞지 않는 것의 원본 바이트 C 는 다음 절(사용자 결정).

### 947.4 교차검토(codex, 코딩 전, 2026-11-27; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 14 건을 하나씩 열거나 다시 셈해 판정했습니다. 내 초안의 오류부터 적습니다.

내 오류:
1. m68k 머리가 빠지면 `-M` 부터 실패하는데, §932 의 `-M` 실패 거부를 그대로 옮겨 run 전체가 무효가 될 설계였습니다.
2. 관문에서 COMMON 을 모두 거부해, 머리의 임시 정의(`buf.h:110` 등)와 `cons.c` 의 `cons`·`cons_tp` 때문에 바이트가 맞아도 지지될 수 없었습니다(M5 는 원본에 있는 외부 COMMON 을 허용).
3. `-I` 를 '열 개' 로 적었습니다. `checksum_16`·`kern_machdep` 는 10, 나머지는 11 입니다.
4. 인라인 어셈블리를 글자 셈('3')으로만 적고, 조건 없는 다른 아키텍처 어셈블리(x86·m68k `in_cksum`, x86 `vm_machdep` 의 `cpu_inline.h`)를 실패 예측에 넣지 않았습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | m68k 머리 빠짐은 `-M` 실패를 낳고, 옮긴 `collect_ok` 는 짝수 색인 실패를 모두 거부함 | `kern_machdep.c:29`·`mem.c:47` 열람(조건 없는 `#import`), `m4_sparc_libc.py:84`(`all(k % 2 == 1 …)`), `kr_run.py:245`–252(명령마다 상태) | ✅ 채택(내 오류 1): 947.2 의 3 |
| 2 | COMMON 거부는 큰 누락 | `buf.h:110`·`i386/cons.c:48` 열람, `m5_sparc_procdup.py:80`–87(외부 COMMON 허용) | ✅ 채택(내 오류 2): 947.2 의 4 |
| 3 | 원본 자리·크기·합 2,560/17 맞음 | `_facts1.out` 열람, python 합 2560·함수 17 | ✅ 채택 |
| 4 | 객체·스테이지 사실 맞음 | `_facts1.out`·`_facts2.out` 열람(895, m68k 0) | ✅ 채택 |
| 5 | 머리 찾기 자리 대응은 맞으나 `cons` 의 `-I` 로만 봄, 간접 포함 안 봄 | `facts2.py` 열람(`inc_dirs` 를 `cons` 줄에서 만듦) | ⚖️ 부분 채택: 직접 `#import` 만 본 셈임을 적음(결과 같음은 codex 재셈; 실제 결과는 run 이 정함) |
| 6 | `-I` 는 10/11 | `_facts3.out`(`kern_machdep` 에 `-Isrc/components/driverkit-1` 없음) | ✅ 채택(내 오류 3) |
| 7 | G1X 변환과 `kern_machdep` 예외 맞음 | `_facts2.out`·`_facts3.out` 열람 | ✅ 채택 |
| 8 | 경로만 바꿔도 i386 갈래를 고르지 않음(`sparc` 정의, `i386`·`m68k` 없음) | `_facts1b.out`(m68k 파일에 아키텍처 조건문 없음, `cons` 의 `NCPUS` 만) | ⚖️ 부분 채택: 조건문 없음은 확인; 컴파일러 매크로 출력은 실기 run 의 결과로 봄 |
| 9 | 절 전체 고정이 맞음; 차례가 다르면 실패 | `l1_sparc.py:209` 인용은 codex 의 것; 내 확인은 `_facts4.out`(원본 행과 객체의 함수 차례 같음) | ⚖️ 부분 채택: 947.2 의 4 에 적음 |
| 10 | 이름·수·자리·`image_range` 를 따로 볼 것; 중복·ABS·INDR 거부; SPARC 확인 | §932 `gates`(`m4_sparc_libc.py:88`) 열람 | ✅ 채택 |
| 11 | `func_report` 는 진단, 읽을 수 있는 객체에만 | `m4_sparc_libc.py:253`(`g['mh_object']` 일 때만) 열람 | ✅ 채택 |
| 12 | `in_cksum` 둘·x86 `vm_machdep` 의 다른 아키텍처 어셈블리 | `i386/in_cksum.c:25`·`m68k/in_cksum.c:60`·`cpu_inline.h:44` 열람 | ✅ 채택(내 오류 4) |
| 13 | 색인 0·2·…·26 / 1·3·…·27, EXPECT = // 2; `run_info` 검사 유지 | python 28·14, `m4_sparc_libc.py:183` 열람 | ✅ 채택 |
| 14 | 앞 검증기 예측(12 절만, `FAILURES 14 / 15`) 맞음 | `scratch/p947/verify946_body.py` 의 12 절(10_tools git status 전체 비교) 열람 | ✅ 채택 |

### 947.5 결과(2026-11-27; 기록 `09_validation/reconstruction/m4-sparc-mdc-947-20261127.json`, SHA 869cc226; `verify947` ALL OK 11 / 11, 0.6 초)
내 오류(먼저): 계획 단계의 오류 넷(`-M` 실패 거부, COMMON 거부, `-I` 수, 어셈블리 예측 누락)은 947.4 에 적고 코딩 전에 고쳤습니다. 코딩 중 오류는 하나였습니다. 새 도구에서 `SRC()` 가 이미 `src/` 로 시작하는데 줄을 찾을 때 `src/src/` 를 또 붙였습니다. 처음 실행의 단정(`x86_lines`)이 멈췄고, 세 곳을 고친 뒤 줄을 열어 확인했습니다. 기준 스테이지 SHA 를 앞머리만 단정하던 것도 전체 SHA 로 바꿨습니다(실행 전).
- **탐침 스테이지** `m4p947-stage`(= `m3p946-stage` + m68k 파일 일곱), **run** `m4p947-sparc`(RUN 28·EXPECT 14): 실패는 명령 6·7·9·11·13·15·22·23 이고 허용한 꼴(`-M` 실패 6·22 는 그 컴파일도 실패)이라 게시되지 않은 run 을 스테이지에서 읽었습니다. 도구 지문 앞 = 뒤 = §946 뒤.
- **판정**(두 번 돌려 기록 같음; 시험 3 OK):

| 단위 | x86 07 파일 | m68k 07 파일 |
|---|---|---|
| `checksum_16`(96 B) | gate(텍스트 144 B, 바이트 다름) | **supported**(OBJECT_MATCH) |
| `kern_machdep`(40 B) | gate(텍스트 396 B) | preprocess failed(`<m68k/cpu.h>` 없음) |
| `vm_machdep`(28 B) | compile failed(`cpu_inline.h` 의 `TSS_SEL` 등) | compile failed(`m68k_page_size` 미선언) |
| `in_cksum`(408 B) | compile failed(i386 레지스터 `asm`) | compile failed(m68k 파일 범위 `asm`) |
| `ufs_machdep`(480 B) | **supported**(OBJECT_MATCH; COMMON 10 은 원본에 있음) | **supported**(같음; 두 07 파일은 바이트째 같은 NeXTMach `next/ufs_machdep.c`) |
| `mem`(584 B) | gate(`__data` 5 B; `_mmread`·`_mmwrite` 는 원본과 같고 `_mmrw` 는 548 B) | preprocess failed(`<m68k/mmu.h>`·`<dev/m68k/snd_dspreg.h>` 없음) |
| `cons`(924 B) | gate(텍스트 1,036 B; `_cnread`·`_cnwrite`·`_cnioctl`·`_cnselect` 는 같고, `_cnopen` 은 크기가 같고 2 바이트 다름, `_cngetc`·`_cnputc` 는 큼) | gate(텍스트 1,048 B; 같은 넷은 같고 `_cnopen` 440 B) |

  - 함수별 비교는 진단일 뿐 지지가 아닙니다(함수마다 절 전체를 옮겨 맞댐).
- **독립 검증** `scratch/p947/verify947.py`(SHA `87e099db`): 07 불변, 탐침 스테이지, 명령(스스로 만듦), run 무결성(실패 집합·게시 안 됨·스테이지 = 목록·collect 꼴·지문), 원본, 객체(자체 관문과 재배치를 풀어 낱말마다 원본과 맞댐; 지지 셋이 기록과 같고 모든 상태가 기록과 같음), 자체 시험, 기록, 도구, 문서 — ALL OK 11 / 11. 앞 검증기(D246)는 verify946 본문이 예측대로 `tools` 만 FAIL 로 바뀌어 `FAILURES 14 / 15` 였습니다.
- **한계**: SPARC 컴파일만입니다. 단위 경계는 M2 키 행이고, 지지는 받아들임이 아닙니다. 맞은 글은 NeXTMach 글입니다(D013 은 NeXTMach 글의 커밋을 허용; 라이선스 판단은 사용자).
- **다음**: 지지된 두 단위(`checksum_16`: m68k 07 파일, `ufs_machdep`: 07 파일 하나)의 받아들임과 자리, 그리고 남은 다섯의 다음 걸음을 사용자 결정 D261 로 여쭙니다.

## 948. M4-SPARC-18 — D261 반영: `checksum_16`·`ufs_machdep`(NeXTMach 글)을 SPARC 커널 컴파일에 넣고, 236 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-11-27; 실기는 컴파일만)

### 948.1 사실(python; `scratch/p948/_facts.out`)
- **§947 지지 객체**(`08_build/runs/m4p947-sparc/stage/`, 게시 안 된 run): `P947m__L2_026__checksum_16.o`(575bc0de, `__text` 96 B, m68k 07 파일), `P947x__L2_165__ufs_machdep.o`(cf4a9e29, 480 B, x86 07 파일), `P947m__L2_165__ufs_machdep.o`(d07ce57d). 객체에는 STABS 가 있고 소스 경로 문자열(`src/src/machdep/m68k/checksum_16.c` 등)이 들어 있습니다. x86·m68k `ufs_machdep` 객체는 크기가 같고 3 바이트만 다릅니다(경로의 `i386`↔`m68k`; 두 07 파일은 바이트째 같음). 곧 같은 길이의 경로라면 객체는 경로 바이트만큼 탐침과 다를 것으로 봅니다(관찰은 이 한 쌍). 경로 길이는 `src/src/machdep/sparc/<단위>.c` 35 B, `…/m68k/…`·`…/i386/…` 34 B 입니다(python).
- **글과 출처**: `07_kernel/src/machdep/m68k/checksum_16.c`(NeXTMach mk-108.1 `next/checksum_16.c`, PROVENANCE), `07_kernel/src/machdep/{i386,m68k}/ufs_machdep.c`(둘 다 NeXTMach `next/ufs_machdep.c`, 바이트째 같음). D013 은 NeXTMach 글의 커밋을 허용합니다(라이선스 판단은 사용자).
- **스테이지** `m3p946-stage`: `src/machdep/i386/{checksum_16,ufs_machdep}.c`(07 본 파일, x86 글)는 있고, `src/machdep/m68k/` 와 `src/machdep/sparc/{checksum_16,ufs_machdep}.c` 는 없습니다. `m3p946-cc`(RUN 470·EXPECT 236)는 두 단위를 컴파일하지 않습니다(M5 고르기가 `/i386/` 를 뺌).
- **`stage_sparc.py`** 3631 줄, `SPARC_C` 46(ast). 등록되지 않은 덮어쓰기 `.c` 는 거부됩니다(`overlay_kind`). 같은 경로 덮어쓰기의 선례는 §935 libc(D240; `replaced`), 07 본 파일을 그대로 SPARC 가 컴파일한 선례는 §935 `strcat` 입니다.
- **문서**: PROVENANCE 1344 줄, MODIFICATIONS 879 줄, README 는 `split('\n')` 61 항목(줄바꿈 60;앞 반영 검사가 한 번으로 세는 토큰 일곱이 한 번씩; `checksum_16`·`ufs_machdep` 0).
- **M4 장부** 306 → 받아들이면 309(`_checksum_16`, `_allocbuf`, `_bfree`).
- **앞 검증기 기준점**(D246): `verify947` 본문(1–10 절) `scratch/p948/verify947-body-pre948.out`(e7b6a0cc, ALL OK 10 / 10).

### 948.2 자리(사용자 결정 D262 로 정함; 코딩 전 여쭘)
- **(가) SPARC 전용 새 파일 둘**: `07_kernel/v183.34/sparc/src/machdep/sparc/checksum_16.c`(= m68k 07 파일 바이트), `…/machdep/sparc/ufs_machdep.c`(= 07 NeXTMach 글 바이트). 원본 M2 키(`machdep/<arch>/…`)와 m68k 의 아키텍처별 사본 선례(D103)에 맞습니다. `SPARC_C` 에 948 로 등록(`added` 13 → 15). `machdep/sparc/` 경로가 1 B 길어 STABS 문자열 표의 길이·자리가 바뀌므로, 받아들임은 파일 같음이 아니라 §947 판정(관문·L1)으로 다시 보고, 절·기호·재배치가 탐침과 같음을 따로 단정합니다(고정 자리 바이트 비교는 쓰지 못함). i386 의 x86 `checksum_16.c` 는 스테이지에 쓰지 않는 채로 남습니다.
- **(나) 탐침 자리 그대로(권장, 948.5 의 11)**: `ufs_machdep` 은 07 본 파일 `src/machdep/i386/ufs_machdep.c` 를 SPARC 도 그대로 컴파일(07 불변; `strcat` 선례; 객체는 탐침 x 와 파일째 같을 것으로 봄). `checksum_16` 은 같은 경로 SPARC 덮어쓰기 `v183.34/sparc/src/machdep/i386/checksum_16.c` = m68k 글(D240 꼴; `replaced` 67 → 68; 경로가 탐침 m 과 달라 판정으로). i386 경로에 m68k 글이 놓여 이름이 어긋납니다. 경로 길이가 탐침과 같으므로 `ufs_machdep` 객체는 탐침 x 와 파일째 같고, `checksum_16` 객체는 STABS 경로의 `m68k`↔`i386` 자리만 다를 것으로 봅니다(예측; run 뒤 확인). `precheck_948` 은 경로 집합 그대로, `checksum_16.c` 내용만 바뀜(= m68k 07 파일), `ufs_machdep.c` 는 07 본 파일 출처임을 봅니다(`replaced` 67 → 68, `added` 13). `ufs_machdep` 은 §935 `strcat` 처럼 덮어쓰기·`SPARC_C` 등록이 필요 없습니다.

### 948.3 방법(§946 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_mdadopt.py`)
1. **07 기록**(`scratch/p948/write948.py`; 보존본 먼저): 고른 자리에 바이트 그대로 둡니다(표지 줄 없음; NeXTMach 고지는 글 안에 있는 그대로). PROVENANCE 행(새 덮어쓰기 파일마다; `nextmach`, 저장소·커밋·경로는 07 본 파일 행과 같음, 함수 자리 `checksum_16.c:6`·`ufs_machdep.c:35`·`:102`, 고지는 `checksum_16` 없음·`ufs_machdep` 은 NeXT·Berkeley 고지를 글 안에 그대로, D013·D261·D262; 07 본 파일을 그대로 쓰는 것은 §935 `strcat` 처럼 행을 더하지 않음), MODIFICATIONS 행(앞 도구의 선택자인 앞 덮어쓰기 경로를 쓰지 않음), README 46 행 끝 한 문장(앞 토큰 일곱은 쓰지 않음; 새 경로와 `--plan 948` 한 번씩).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯: `SPARC_C` 의 마지막 항목 줄, `ts`·`pre` 사슬, 관문 사슬, 허용 계획): `SPARC_C` 에 948 등록, 상수 `STAGE_946`·`STAGE_946_SHA`(48e79644…), `precheck_948`(m3p946-stage 경로 + 새 파일, 나머지 같음, 각 파일 = 07 의 원 글 바이트, 출처 SPARC 덮어쓰기), 관문 `(946, STAGE_946)`(65, 새 `sparc946`), 시험 `test_precheck_948`(74 → 75).
3. **스테이지** `m3p948-stage`, **관문** 65.
4. **명령** `m3p948-cc`: `m3p946-cc` 줄(출력 앞머리 `V946__` → `V948__`)에, 두 단위의 `-M`·컴파일 줄(§947 의 x 줄 꼴: G1X 줄의 `sparc_line`, 소스 경로만 고른 자리, 출력 `V948__S4_005__checksum_16.o`·`V948__S4_006__ufs_machdep.o`)을 끝에 붙입니다. RUN 474·EXPECT 238.
5. **실기** `scratch/p948/run948.sh`(§946 꼴): 지문 앞 = §947 뒤, 상태 474 줄 모두 0(셈은 python).
6. **반영 비교**: 236 객체가 `m3p946-cc` 와 파일째 같고 명령 0–469 의 상태·로그가 같음. 새 둘은 `m4_sparc_mdc` 의 `gates`·`judge` 와 L1(고정 자리 = 원본 첫 함수)로 supported, stderr 빈 것, 탐침 객체와의 차이는 경로 문자열 자리뿐(같은 길이일 때) 또는 파일째 같음. M4 장부 306 → 309. 문서·스테이지·관문·D261·D262 행. 기록 `09_validation/reconstruction/m4-sparc-md-adopt-20261127.json`(두 번 같음).
7. **시험** `test_m4_sparc_mdadopt.py`, **회귀** 90 + §946 반영 비교 = 91(도구 칸 차이는 `stage_sparc.py` 만), **독립 검증** `scratch/p948/verify948.py`.
      - `-M` 출력은 `checksum_16.o:` 처럼 이름만 적으므로, 그 의존 경로가 고른 소스를 가리키는지 봅니다.
   - **앞 검증기**(D246): `verify947` 본문만. 예측: 1 절 `07`(07 git status) 과 9 절 `tools`(10_tools git status·`stage_sparc.py` SHA) 이 OK → FAIL, 끝 줄 `FAILURES 8 / 10`.

### 948.4 하지 않는 것
- 07 본 트리 변경(나 의 경우도 본 파일은 그대로), x86·m68k 컴파일, 링크, 커밋. 나머지 다섯 단위.

### 948.5 교차검토(codex, 코딩 전, 2026-11-27; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 12 건을 하나씩 열거나 다시 셈해 판정했습니다. 내 초안의 오류부터 적습니다.

내 오류:
1. (가) 에서 '탐침 객체와의 차이는 같은 길이의 경로 문자열 자리뿐' 이라고 적었으나, `machdep/sparc/` 경로는 1 B 길어(python 35 대 34) 문자열 표의 길이·자리가 바뀝니다. codex 회신 전에 내 셈으로도 확인했습니다.
2. 사실 절에서 경로가 바뀌면 경로 바이트만큼만 다르다고 일반화했습니다. 관찰은 같은 길이의 한 쌍뿐입니다.
3. (나) 의 `precheck_948` 을 (가) 꼴로만 적었습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 객체 사실 맞음; 다른 3 B 는 아키텍처 이름 안; 마지막 문장 지나침 | `_facts.out` 1–4 행 열람 | ✅ 채택(내 오류 2) |
| 2 | 스테이지·셈 맞음; README 는 61 항목·줄바꿈 60 | `_facts.out` 열람 | ✅ 채택: 표현 고침 |
| 3 | (가) 는 등록하면 받아들여지고 `added` 15 | `stage_sparc.py:2225` 근처 `overlay_kind`(등록된 `.c` 는 `sparc_c`) 열람 | ⚖️ 부분 채택: 실제 셈은 스테이지를 만든 뒤 봄 |
| 4 | (나) 는 `replaced` 68·`added` 13; 본 `ufs_machdep` 은 스테이지 변경 없음; `precheck_948` 은 달라야 함 | `m4_sparc_libcadopt.py:203`(`no_strcat_overlay`) 열람 | ✅ 채택(내 오류 3) |
| 5 | (가) 경로 길이 다름 | python 35/34 | ✅ 채택(내 오류 1) |
| 6 | 명령 변환은 맞음; 객체 같음은 run 뒤 확인 | `m4_sparc_mdc.py:58` 근처 `sparc_x_line` 열람 | ✅ 채택 |
| 7 | 474/238, 관문 65, 시험 75, 옛 줄 279·2289·2290·3426·3614, 회귀 91 | 그 다섯 줄 열람(`midasm.s': 946}`, `ts =`, `pre =`, 관문 사슬 끝, `assert PLAN in`), python 470 + 4·236 + 2 | ✅ 채택 |
| 8 | 앞 검증기 예측(1·9 절, `FAILURES 8 / 10`) 맞음 | `scratch/p947/verify947.py` 1·8·9·10 절 열람(8 절 입력은 본 후보 파일, 도구 목록에 `stage_sparc.py` 없음) | ✅ 채택 |
| 9 | README 가 피할 토큰 일곱 | `m4_sparc_maadopt.py:95`–104 열람 | ✅ 채택 |
| 10 | MODIFICATIONS 선택자; 본 `ufs` 출처 행을 고칠 것 | 선택자는 `m4_sparc_libcadopt.py:333`·`m4_sparc_maadopt.py:246` 열람 | ⚖️ 부분 채택: 선택자는 채택; 본 파일 행은 고치지 않음(§935 `strcat` 은 본 파일 행을 그대로 둠, PROVENANCE 78 행) |
| 11 | (나) 가 검증 위험이 작음; `-M` 이름만 적음 | §947 `-M` 출력 꼴 | ✅ 채택: 권장을 (나) 로 바꿈(사용자 결정) |
| 12 | 고지 표현·함수 자리; `06_reconstruction/` 기록 | `PROVENANCE.tsv:1100` 열람(고지 없음); `06_reconstruction` 에 SPARC 받아들임(§935–§946) 기록 없음(grep) | ⚖️ 부분 채택: 고지·함수 자리는 채택, 06 기록은 SPARC 선례에 없어 하지 않음 |

### 948.6 결과(2026-11-27; 기록 `09_validation/reconstruction/m4-sparc-md-adopt-20261127.json`, SHA 14a36546; `verify948` ALL OK 14 / 14, 0.5 초)
사용자 결정 D262 로 자리는 (나)입니다. 내 오류(먼저): 계획 단계의 오류 셋은 948.5 에 적었습니다. 코딩·실행 중 오류는 둘이었습니다.
1. 반영 도구 `m4_sparc_mdadopt.py` 에 `STAGE_946_SHA` 를 적을 때, 앞 12 자(`48e79644fa66`)만 알고 나머지를 지어 적었습니다. 첫 비교에서 `stage_ok` 만 거짓이 되어 드러났고(받아들임 거짓), 실제 SHA 로 고친 뒤 도구의 64 자 상수를 모두 파일과 맞대 확인했습니다. 잘못된 상수로 만든 비교 출력 둘(scratch)은 지우고 비교를 두 번 다시 돌렸습니다.
2. §946 에 쓴 `test_precheck_946` 이 `len(S.SPARC_C) == 46` 으로 전체 수를 단정해, 항목이 늘자 깨졌습니다(§943 시험은 `v <= 943` 인 항목만 셈). 그 한 줄을 `v <= 946` 꼴로 고쳤고, 시험 파일의 바뀐 옛 줄은 이 하나입니다.
- **07**: 같은 경로 SPARC 덮어쓰기 `07_kernel/v183.34/sparc/src/machdep/i386/checksum_16.c` = m68k 07 파일(NeXTMach mk-108.1 `next/checksum_16.c`, dbc35e13) 그대로. `ufs_machdep` 은 07 본 파일을 그대로 씀(덮어쓰기·새 행 없음). PROVENANCE 1344 → 1345(`nextmach` 행), MODIFICATIONS 879 → 880, README 46 행 끝 한 문장(앞 토큰 일곱 한 번씩 그대로). `scratch/p948/write948.py`.
- **`stage_sparc.py`** 3631 → 3661 줄(더함 30, 바뀐 옛 줄 다섯: 279·2289·2290·3426·3614), `SPARC_C` 47, `precheck_948`(경로 집합 그대로, `checksum_16.c` 만 바뀜, `ufs_machdep.c` 는 본 파일). 시험 75 OK.
- **스테이지** `m3p948-stage`(895, `replaced` 68·`added` 13, 사전 검사 4/4), **관문** 65(새 `sparc946`, 모두 참).
- **run** `m3p948-cc`(RUN 474·EXPECT 238): 상태 474 줄 모두 0, 지문 앞 = 뒤 = §947 뒤.
- **반영 비교**(새 도구 `m4_sparc_mdadopt.py`, 시험 3 OK; 두 번 같음): 받아들임 열쇠 열 모두 참. 236 객체가 `m3p946-cc` 와 파일째 같고 로그도 같음. `ufs_machdep` 객체는 §947 탐침 x 객체와 파일째 같고, `checksum_16` 객체는 §947 탐침 m 객체와 STABS 경로(`m68k` → `i386`, 같은 길이) 안에서만 다름. 둘 다 §947 판정(관문·L1 OBJECT_MATCH)으로 supported. **SPARC M4 장부 306 → 309**.
- **회귀** 91 건 모두 OK(38 초; 도구 칸 차이는 `stage_sparc.py` 만). **독립 검증** `scratch/p948/verify948.py`(SHA `ffc62ef0`) ALL OK 14 / 14; 앞 검증기(D246)는 verify947 본문이 예측대로 `07`·`tools` 만 FAIL 로 바뀌어 `FAILURES 8 / 10`.
- **한계**: SPARC 컴파일만입니다. `checksum_16` 은 i386 경로에 m68k NeXTMach 글이 놓인 덮어쓰기입니다. 단위 경계는 M2 키 행이며, 링크 차례는 M7 몫입니다.
- **다음**: 남은 다섯(`kern_machdep`·`vm_machdep`·`in_cksum`·`mem`·`cons`)의 다음 걸음을 사용자 결정 D263 으로 여쭙니다.

## 949. M4-SPARC-19 — D263: 남은 작은 키 C 다섯(`kern_machdep`·`vm_machdep`·`in_cksum`·`mem`·`cons`)의 바이트 탐침(코딩 전 계획, 2026-11-27; 07 변경 없음, 실기는 컴파일만)

### 949.1 사실(python; `scratch/p949/_dis_small.out`·`_dis_incksum.out`·`_facts_data.out`, `scratch/p949/dis.py`·`odis.py` 출력)
- **`kern_machdep`**(0xf0099a24, 20 B 둘): `_check_cpu_subtype`·`_grade_cpu_subtype` 모두 `save; subcc %g0,%i0,%g0; subx %g0,-1,%i0; ret; restore` 곧 `cpu_subtype == 0` 을 돌려줍니다. 스테이지 `mach/machine.h:309` 에 `CPU_SUBTYPE_SPARC_ALL` = 0 이 있습니다. x86 글(Darwin)·m68k 글(D024 저작)은 `machine_slot` 을 읽습니다.
- **`vm_machdep`**(`_pagemove` 0xf00aa288, 28 B): `save; 인자 셋을 %o0–%o2 로; call _pmap_move_page; ret; restore %g0,%o0,%o0` 곧 `return pmap_move_page(from, to, size);`. x86 글(Darwin)은 i386 페이지 표를 직접 고칩니다.
- **`in_cksum`**(0xf0098e88, 408 B, 102 낱말): gcc 꼴(`save %sp,-112`). mbuf 사슬(`m_next` 0, `m_off` 4, `m_len` short 8; 스테이지 `bsd/sys/mbuf.h:89`–92, `mtod` 75 행)을 따라 `_ocsum(w, n)` 과 `_swab(&t, &t, 2)` 를 부르고, 홀수 자리는 `<< 8` 로 더하고, 끝에 합을 두 번 접어 `~sum & 0xffff` 를 돌려줍니다. 빠른 길(`len <= m->m_len` 이고 짝수)은 `~ocsum(mtod(m), len >> 1) & 0xffff`. 데이터가 모자라면 `printf("cksum: out of data\n")`.
  - 원본 `__data`: 0xf01134e8 에 `@(#)in_cksum.c 5.9 89/08/31 Copyr 1983 Sun Micro`(49 B, NUL 포함), 0 채움 7 B, 0xf0113520 에 `cksum: out of data\n`(20 B). 원본 낱말의 즉치(`or %o0,288`)가 0xf0113520 의 낮은 10 비트와 같습니다. 07 x86 `in_cksum.c` 는 i386 `asm`(§947 컴파일 실패)이고 이미 원본 바이트에서 쓴 프로젝트 글입니다.
- **`mem`**(584 B): §947 x86 객체(07 x86 글, 프로젝트 저작)와 원본을 맞대면 `_mmread`·`_mmwrite` 는 같고, `_mmrw` 는 case 1 의 `kernacc` 검사 7 낱말만 원본에 없습니다. `panic("mmrw")` 의 문자열은 원본 `__data` 0xf011dd18(5 B; 즉치 280 = 낮은 10 비트)입니다.
- **`cons`**(924 B): §947 x86 객체(07 글, NeXTMach+Darwin)와 원본을 맞대면 `_cnread`·`_cnwrite`·`_cnioctl`·`_cnselect` 는 같습니다. `_cnopen` 은 `pp->p_pgrp != cons_tp->t_pgrp` 비교의 피연산자 차례 한 낱말만 다릅니다. 원본 `_cngetc` 는 `return kmgetc(0);`, `_cnputc` 는 `return kmputc(0, c);`(`c` 는 `char`, `sll`/`sra 24`)입니다.
- **스테이지** `m3p948-stage`(b1bd5e6b): 다섯의 x86 파일이 `src/machdep/i386/<단위>.c` 에 있습니다(07 본 파일). `pmap_move_page`·`kmgetc`·`kmputc`·`ocsum`·`swab` 의 선언은 스테이지 머리에 없습니다.
- **앞 검증기 기준점**(D246): `verify948` 본문(1–14 절) `scratch/p949/verify948-body-pre949.out`(c9b2baa8, ALL OK 13 / 13).

### 949.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_mdb.py` + 시험; §947 도구는 들이되 고치지 않음)
1. **후보 글**(반복 pNN 마다 `scratch/p949/iter/pNN/<단위>.c` 다섯; `kern_machdep`·`vm_machdep`·`in_cksum` 은 원본 바이트에서 쓴 프로젝트 글(D024·D237), `mem` 은 07 x86 프로젝트 글을, `cons` 는 07 x86 글(NeXTMach+Darwin, 고지·출처 그대로)을 고친 것입니다; D263):
   - `kern_machdep.c`: 두 함수가 `return (cpu_subtype == CPU_SUBTYPE_SPARC_ALL);`.
   - `vm_machdep.c`: `pagemove(from, to, size)` 가 `return (pmap_move_page(from, to, size));`(바깥 선언 `extern int pmap_move_page();`).
   - `in_cksum.c`: `static char sccsid[] = "@(#)in_cksum.c 5.9 89/08/31 Copyr 1983 Sun Micro";`(원본 `__data` 바이트, §934 의 `strncat` 꼴, D242; 원본 자료를 되살릴 뿐 Sun 글이나 원래 선언 꼴의 증거가 아님)과 위 구조를 원본 바이트에서 쓴 `in_cksum(m, len)`. 원본의 길: 빠른 길(부호 있는 `len <= m->m_len` 이고 짝수, 주소 정렬 검사 없음), `mlen == -1` 이면 다음 mbuf 첫 바이트를 **밀지 않고** 더하고 `len--`·`mlen = m->m_len - 1`, 정렬된 길의 남는 바이트는 `<< 8` 로 더하고 `mlen = -1`, 홀수 주소 길은 첫 바이트를 `<< 8` 로 더한 뒤 `ocsum` 결과를 `u_short` 에 받아 `swab` 하고, 남는 바이트는 밀지 않고 더하며 없으면 `mlen = -1`; 남은 `len` 을 먼저 보고, 빈 mbuf 를 건너뛰고, 사슬이 끝나면 `printf`; 끝에 산술 오른쪽 밀기로 두 번 접음. 처음에 `m` 이 0 인지 보지 않음. Sun 글은 보지 않습니다(D237; 우리에게 없음).
   - `mem.c`: 07 x86 글에서 case 1 의 `kernacc` 검사 셋 줄만 뺌.
   - `cons.c`: 07 x86 글에서 `cngetc`·`cnputc` 의 몸을 `return (kmgetc(0));`·`return (kmputc(0, c));` 로, `cnopen` 의 비교를 `cons_tp->t_pgrp != pp->p_pgrp` 로 바꿈.
   - 반복에서 맞은 단위는 다음 반복에도 그대로 둡니다. 반복은 최대 8 번이고, 고친 이유를 `scratch/p949/iter.tsv` 에 적습니다.
2. **탐침 스테이지** `m4p949-pNN-stage` = `m3p948-stage` 에서 `src/machdep/i386/<단위>.c` 다섯만 후보로 바꿈(같은 경로; 경로 길이는 같지만 STABS 내용이 같다는 뜻은 아님). 경로 집합 같음, 바뀐 파일이 정확히 다섯, 후보 SHA, 새 목록을 단정합니다(§934 꼴).
3. **명령**(run `m4p949-sparc-pNN`, RUN 10·EXPECT 5): §947 의 x 줄(G1X 줄의 `sparc_x_line`)과 출력 이름만 다름(`P949pNN__<x86 열쇠>__<단위>.o`).
4. **판정**(실행 전 고정; §947 판정에 자료 절을 더함):
   - 관문(§934 꼴로 조임): `MH_OBJECT`·SPARC; 절 집합이 정확히 `__TEXT,__text`(원본 크기)와, 자료 단위만 보통 꼴의 `__DATA,__data` 하나이고 그 크기가 미리 정한 집합 안(`mem` 5·8, `in_cksum` 76·80; 원본에서 다음 기호까지 676 B·120 B 안). 정의 기호 = 원본 외부 텍스트 이름들의 상대 자리 + `in_cksum` 만 지역 자료 기호 `_sccsid` 가 `__data` 상대 0 에; 다른 것은 미정의와 원본에 있는 외부 COMMON 만(COMMON 은 이름만 보고 크기는 보지 않음). 텍스트 함수 차례는 원본 행과 같아야 합니다.
   - L1: `__TEXT,__text` 를 첫 함수 자리에(이름으로 고정한 것은 텍스트만), `__DATA,__data` 를 원본 자리(`mem` 0xf011dd18, `in_cksum` 0xf01134e8)에 사용자 고정; 사유 없는 `OBJECT_MATCH`, 함수 모두 `MATCH`, 범위가 원본과 같음. 두 번째 문자열의 8 B 정렬은 이 컴파일러의 출력 꼴(`08_build/runs/m0p792-abi1/out/sparc_O_c_str.s:33`·`37` 의 `.align 3`)로 예측할 뿐이고 run 이 정합니다.
   - 갈래와 진단은 §947 과 같습니다(`preprocess failed`/`compile failed`/`gate`/`not supported`/`supported`, 함수별 비교).
5. **실기** `scratch/p949/run949.sh`(반복 번호를 받음; LOCK·gnfsd, 지문 앞 = §948 뒤, run, 지문 뒤 = 앞; 실패가 있으면 §947 꼴로 게시 안 된 run 을 다룸).
6. **기록** `09_validation/reconstruction/m4-sparc-mdb-949-20261127.json`(마지막 반복, 두 번 같음). 지지는 받아들임이 아닙니다.
7. **시험** `test_m4_sparc_mdb.py`, **독립 검증** `scratch/p949/verify949.py`(자료 절도 원본과 맞댐; 자체 시험).
   - **앞 검증기**(D246): `verify948` 본문만. 예측: 12 절 `tools`(10_tools git status)만 OK → FAIL, 끝 줄 `FAILURES 12 / 13`.

### 949.3 하지 않는 것
- 07 변경, `stage_sparc.py` 변경, 받아들임, 링크, 커밋. Sun 글 수집(D237).

### 949.4 교차검토(codex, 코딩 전, 2026-11-27; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 15 건을 하나씩 열거나 다시 셈해 판정했습니다. 내 초안의 오류부터 적습니다.

내 오류:
1. 자료 관문을 '크기는 적고 L1 이 봄' 으로만 적어, 앞부분만 맞는 자료도 받아들일 수 있었습니다(§934 는 크기 집합과 `_sccsid` 자리를 정함).
2. 다섯 후보 모두를 '프로젝트 글' 로 적었으나, `cons` 는 NeXTMach+Darwin 글을 고친 것입니다.
3. `in_cksum` 의 길을 대강만 적어, 밀지 않고 더하는 자리(`mlen == -1`, 홀수 길의 남는 바이트)를 밝히지 않았습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | `kern_machdep` 읽기 맞음 | `_dis_small.out` 1–10 행 열람 | ✅ 채택 |
| 2 | `_pagemove` 맞음; 후보에는 `_pagemove` 만 | `_dis_small.out` 11–17 행 열람 | ✅ 채택 |
| 3 | 빠른 길: 부호 있는 비교, 짝수, 정렬 검사 없음 | `_dis_incksum.out` 2–16 행(`ldsh`·`bg`·`andcc 1`·`sra 1`) 열람 | ✅ 채택 |
| 4 | `mlen == -1` 이면 밀지 않고 더함 | `_dis_incksum.out` 19–29 행(`ldub`·`add %l2,%o1` 에 `sll` 없음) 열람 | ✅ 채택(내 오류 3) |
| 5 | 홀수 길: 첫 바이트 `<< 8`, `u_short` 에 받아 `swab`, 남는 바이트는 밀지 않음 | `_dis_incksum.out` 55–77 행(`sll %o0,8`·`sth`·`_swab`·`lduh`·끝 `ldub` 뒤 `sll` 없음) 열람 | ✅ 채택(내 오류 3) |
| 6 | 남은 `len` 먼저, 빈 mbuf 건너뜀, `printf`, 산술 밀기로 두 번 접음, 처음 0 검사 없음 | `_dis_incksum.out` 78–102 행 열람(`sra %l2,16` 둘) | ✅ 채택 |
| 7 | `cons` 읽기 맞음; K&R `char c` 유지 | `dis.py f00b1bdc:f00b1c0c` 출력(`sll 24`·`sra 24`) | ✅ 채택 |
| 8 | `mem` 읽기 맞음(가설) | `odis.py … _mmrw` 출력(`_kernacc` 일곱 낱말만 더 있음) | ✅ 채택 |
| 9 | 자료 사실 재현 | `_facts_data.out` 열람 | ✅ 채택 |
| 10 | 두 번째 문자열 8 B 정렬은 `.align 3` 출력으로 뒷받침(예측) | `sparc_O_c_str.s` 25–40 행 열람(`.align 3` 둘) | ✅ 채택: 예측으로 적음 |
| 11 | 자료 관문을 조일 것 | `m4_sparc_sccs.py:35`(`DATA_SIZES`)·`:64` 열람; 원본에서 다음 기호까지 676·120 B(python) | ✅ 채택(내 오류 1) |
| 12 | L1 은 고정된 보통 `__data` 를 맞댐; 이름 고정은 텍스트만; COMMON 은 이름만 | `m4_sparc_sccs.py:273`–274 열람(`by_symbol` 은 텍스트만), `l1_sparc.py:202`–212 열람 | ✅ 채택 |
| 13 | 스테이지 바꿈은 맞음; 경로 같아도 STABS 같음 아님; 함수 차례 유지 | `m4_sparc_sccs.py:112` 근처 스테이지 검사 꼴 | ✅ 채택: 949.2 의 2 |
| 14 | 앞 검증기 예측(12 절만, `FAILURES 12 / 13`) | `scratch/p949/verify948_body.py` 11–14 절 열람 | ✅ 채택 |
| 15 | 탐침은 stderr 를 요구하지 않음; 고지·출처 보존; '프로젝트 글' 표현이 넓음 | `m4_sparc_mdc.py:124`(`judge`) 열람 | ✅ 채택(내 오류 2) |

### 949.5 결과(2026-11-27; 기록 `09_validation/reconstruction/m4-sparc-mdb-949-20261127.json`(마지막 반복 p08), SHA 6f5b9292; `verify949` ALL OK 11 / 11, 1.2 초)
내 오류(먼저): 계획 단계의 오류 셋은 949.4 에 적었습니다. 코딩·실행 중 오류는 둘이었습니다. (1) 독립 검증기에서 `SRCP()` 가 이미 `src/` 로 시작하는데 `src/src/` 를 또 붙여(§947 도구와 같은 실수) 명령 검사가 FAIL 이었고, 고친 뒤 ALL OK 였습니다. (2) 검증기 실행 뒤 확인 명령에 셸 `grep -c` 를 다시 넣었습니다(출력은 버리고 셈은 python 으로 함).
- **반복 여덟**(`scratch/p949/iter.tsv`; 모두 10 명령이 0 으로 끝나고 게시됨, 도구 지문 앞 = 뒤 = §948 뒤):

| 반복 | 지지(OBJECT_MATCH) | `in_cksum` 의 다른 바이트(함수별 진단) | 고친 것 |
|---|---|---|---|
| p01 | `kern_machdep`·`vm_machdep`·`mem`·`cons` | 102 | 첫 글 |
| p02 | 같음 | 81 | `mlen = 0` 을 빠른 길 뒤로, `n <<= 1; w += n` |
| p03 | 같음 | 81 | 선언 차례(효과 없음) |
| p04 | 같음 | 46 | `sum = 0` 도 빠른 길 뒤, 홀수 갈래 `w += n << 1` |
| p05 | 같음 | 100 | 초기화를 선언으로(나빠짐) |
| p06 | 같음 | 46 | `register` 뺌(객체가 p04 와 같음) |
| p07 | 같음 | **10** | 빠른 길 `sum = ocsum(…); return (~sum & 0xffff)`: 레지스터 모두 원본과 같음 |
| p08 | 같음 | 47 | 정렬 갈래 인자 안 `n = …`(효과 없음), 홀수 갈래 `n <<= 1`(다시 끌어올려짐) |

  - **지지된 넷**(p01 부터 같은 후보, 여덟 반복의 객체가 파일째 같음): `kern_machdep`(원본 바이트에서 씀: 두 함수가 `cpu_subtype == CPU_SUBTYPE_SPARC_ALL`), `vm_machdep`(원본 바이트에서 씀: `return pmap_move_page(from, to, size)`), `mem`(07 x86 프로젝트 글에서 `kernacc` 검사를 뺌; `__data` 의 `"mmrw"` 도 원본 0xf011dd18 과 같음), `cons`(07 x86 글(NeXTMach+Darwin)에서 `cnopen` 비교 차례, `cngetc`·`cnputc` 를 `kmgetc(0)`·`kmputc(0, c)` 로).
  - **`in_cksum`**: 맞지 않음. 가장 가까운 p07 은 관문(텍스트 408 B, `__data` 76 B 에 SCCS 와 메시지)을 지나고, 다른 것은 네 낱말 두 자리입니다(정렬 갈래의 `ocsum` 인자 계산 차례, 홀수 갈래 `swab` 뒤 `n` 밀기의 레지스터). 계획에서 정한 반복 8 에 이르러 멈췄습니다.
- **독립 검증** `scratch/p949/verify949.py`(SHA `647d04f7`): 07 불변, 탐침 스테이지 여덟, 명령(스스로 만듦), run 여덟, 원본(자료 문자열 포함), 객체(자료 절까지 원본 자리에 두고 재배치를 풀어 낱말마다 맞댐; p07 `in_cksum` 은 네 낱말 두 자리만 다름), 자체 시험 다섯, 기록, 도구, 문서 — ALL OK 11 / 11. 앞 검증기(D246)는 verify948 본문이 예측대로 `tools` 만 FAIL 로 바뀌어 `FAILURES 12 / 13` 이었습니다.
- **한계**: SPARC 컴파일만입니다. 지지는 받아들임이 아닙니다. `in_cksum` 의 남은 두 자리는 레지스터 배정·명령 차례이며, 다음 걸음(받아들임과 `in_cksum` 의 진단)은 사용자 결정입니다.
- **다음**: 사용자 결정 D264 로 여쭙니다.

## 950. M4-SPARC-20 — D264 반영: `kern_machdep`·`vm_machdep`·`mem`·`cons` 를 같은 경로 SPARC 덮어쓰기로, 238 + 4 객체 전체 재컴파일(코딩 전 계획, 2026-11-27; 실기는 컴파일만, 07 본 트리 불변)

### 950.1 사실(python; `scratch/p950/_facts.out`)
- **받아들일 글**(§949 후보, p01 = p08, 탐침 스테이지 `m4p949-p08-stage` 의 파일과 같음): `scratch/p949/iter/p08/{kern_machdep (4a78481b, 19 줄), vm_machdep (79f9e53e, 15 줄), mem (0ca4ed61, 109 줄), cons (040a57cb, 178 줄)}.c`. 탐침 객체(`08_build/runs/m4p949-sparc-p08/out/`): 96c2f1cc·92c60f5f·0ca42a36·a2102b9d, 기록 6f5b9292 에서 넷 모두 supported.
  - 출처: `kern_machdep`·`vm_machdep` 는 원본 바이트에서 쓴 프로젝트 글(D024·D237). `mem` 은 07 x86 프로젝트 글(원본 바이트에서 씀, PROVENANCE `authored`)에서 `kernacc` 검사를 뺀 것. `cons` 는 07 x86 글(NeXTMach mk-108.1 `next/cons.c` + Darwin 0.1 `bsd/dev/i386/cons.c:47`)의 세 곳을 고친 것이며 고지·표지는 그대로입니다.
- **자리**(D264): 같은 경로 SPARC 덮어쓰기 `07_kernel/v183.34/sparc/src/machdep/i386/<단위>.c`(§948 `checksum_16` 꼴). 이 넷의 덮어쓰기·공통 덮어쓰기는 지금 없고, 07 본 파일(0d4c7b6a·18997752·cd6e6c4e·29f8cd23)은 그대로 둡니다. 소스 경로·바이트·컴파일 깃발이 탐침과 같고 출력 이름은 객체에 들어가지 않으므로(p08 객체의 `N_SO` 는 `src/src/machdep/i386/<단위>.c`; §948 `ufs_machdep` 반영 객체가 탐침과 파일째 같았음), 객체는 탐침과 파일째 같을 것으로 봅니다(예측; run 뒤 확인).
- **기준 run** `m3p948-cc`(명령 파일 971b4eee): RUN 474·EXPECT 238. 스테이지 `m3p948-stage`(895, `replaced` 68·`added` 13, 목록 b1bd5e6b), 관문 65.
- **`stage_sparc.py`** 3661 줄, 시험 파일 3323 줄. **문서**: PROVENANCE 1345, MODIFICATIONS 880, README 61 항목(46 행 끝 `` `--plan 948` 부터 스테이징됩니다. ``; 앞 반영 검사가 한 번으로 세는 토큰 아홉).
- **M4 장부** 309 → 받아들이면 322(함수 이름 2 + 1 + 3 + 7 = 13).
- **앞 검증기 기준점**(D246): `verify949` 본문(1–10 절) `scratch/p950/verify949-body-pre950.out`(c1742367, ALL OK 10 / 10).

### 950.2 방법(§948 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_md4adopt.py`)
1. **07 기록**(`scratch/p950/write950.py`; 보존본 먼저): 넷을 바이트 그대로 둡니다. PROVENANCE 넷(`kern_machdep`·`vm_machdep` 는 `authored`; `mem` 은 `authored`(07 x86 프로젝트 글 경유); `cons` 는 07 본 행(PROVENANCE 640)의 출처(저장소·커밋·묶음 해시·경로, NeXT 고지·APSL·plan 400 Darwin 표시)를 그대로 옮기고 SPARC 고침 셋과 새 해시를 따로 적음; D024·D237·D263·D264), MODIFICATIONS 넷(앞 도구의 선택자 경로를 쓰지 않음), README 46 행 끝 한 문장(앞 토큰 아홉을 쓰지 않음; 새 경로 넷을 한 번씩, `--plan 950` 한 번).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯): `SPARC_C` 넷을 950 으로(옛 마지막 항목 줄의 `}` → `,`), 상수 `STAGE_948`·`STAGE_948_SHA`·넷의 경로·SHA, `precheck_950`(m3p948-stage 경로 그대로, 바뀐 파일이 정확히 넷, 각 = §949 후보 바이트(= p08 탐침 스테이지 파일), 출처 SPARC 덮어쓰기), 사슬 `ts`·`pre`(`precheck_950` 을 `precheck_948` 앞에), 관문 `(948, STAGE_948)`(66, 새 `sparc948`), 허용 계획 950. 시험 `test_precheck_950`(75 → 76; 전체 수는 `v <= 950` 꼴로 셈).
3. **스테이지** `m3p950-stage`(895, `replaced` 72·`added` 13), **관문** 66.
4. **명령** `m3p950-cc`: `m3p948-cc` 줄(`V948__` → `V950__`)에 넷의 §949 p08 줄(출력 `V950__S4_007__kern_machdep.o`·`S4_008__vm_machdep`·`S4_009__mem`·`S4_010__cons`)을 끝에 붙임. RUN 482·EXPECT 242.
5. **실기** `scratch/p950/run950.sh`(§948 꼴): 지문 앞 = §949 p08 뒤, 상태 482 줄 모두 0(셈은 python).
6. **반영 비교**: 238 객체가 `m3p948-cc` 와 파일째 같고 명령 0–473 의 상태·로그가 같음. 넷은 §949 판정(`m4_sparc_mdb` 의 관문·판정, `mem` 은 `__data` 고정)으로 supported 이고, §949 p08 탐침 객체와 파일째 같으며 `-M`·컴파일 로그가 같음(stderr 빈 것). M4 장부 309 → 322. 문서·스테이지·관문·D263·D264 행. 기록 `09_validation/reconstruction/m4-sparc-md4-adopt-20261127.json`(두 번 같음).
7. **시험** `test_m4_sparc_md4adopt.py`, **회귀** 91 + §948 반영 비교 = 92(도구 칸 차이는 `stage_sparc.py` 만; 기준 `scratch/p948/re<plan>.json`), **독립 검증** `scratch/p950/verify950.py`.
   - **앞 검증기**(D246): `verify949` 본문만. 예측: 1 절 `07`(07 git status)과 9 절 `tools`(10_tools git status·`stage_sparc.py` SHA)만 OK → FAIL, 끝 줄 `FAILURES 8 / 10`.

### 950.3 하지 않는 것
- 07 본 트리 변경, `in_cksum`, x86·m68k 컴파일, 링크, 커밋.

### 950.4 교차검토(codex, 코딩 전, 2026-11-27; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 9 건을 하나씩 열거나 다시 셈해 판정했습니다. 내 오류부터 적습니다.

내 오류: 객체가 같을 근거를 '경로 길이가 같음' 으로만 적었습니다. 근거는 소스 경로·바이트·깃발이 같고 출력 이름이 객체에 들어가지 않는다는 것입니다. 또 사실 절이 인용한 `_facts.out` 을 처음에는 인라인 셈으로만 얻었고, 회신을 기다리는 동안 `facts.py` 로 남겨 같은 값을 확인했습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 후보·객체 사실 맞음 | `_facts.out` 1–4 행 | ✅ 채택 |
| 2 | 기준 셈 맞음; 장부 13 이름 | `_facts.out`, python 309 + 13 = 322 | ✅ 채택 |
| 3 | 예측 895/72/13, 관문 66, 482/242, 시험 76, 회귀 92; `SPARC_C` 950 까지 51 | python 68 + 4 = 72, 474 + 8 = 482, 238 + 4 = 242 | ✅ 채택(실제 셈은 만든 뒤 봄) |
| 4 | 옛 줄 283·2299·2300·3456·3644; `precheck_950` 을 앞에 | 다섯 줄을 열어 봄 | ✅ 채택 |
| 5 | 출력 이름은 객체에 없음; §948 `ufs_machdep` 은 파일째 같았음 | `_facts.out` 의 `plan 948 ufs probe relation file-identical` | ✅ 채택(내 오류) |
| 6 | README 토큰 아홉, MODIFICATIONS 선택자 | `m4_sparc_mdadopt.py` 의 `TOK7`·`readme_sentence_ok` 열람 | ✅ 채택 |
| 7 | 앞 반영 비교들은 자기 스테이지를 써서 깨지지 않음 | 실제 결과는 회귀 실행으로 확인 | ⚖️ 부분 채택: 회귀로 확인 |
| 8 | 앞 검증기 예측(1·9 절, `FAILURES 8 / 10`) | `scratch/p949/verify949.py` 1·8·9·10 절 열람 | ✅ 채택 |
| 9 | `mem` 은 `authored` 유지, `cons` 는 본 행 출처를 옮김 | `PROVENANCE.tsv:640` 열람, `mem` 행(`authored`) 열람 | ✅ 채택: 950.2 의 1 |

### 950.5 결과(2026-11-27; 기록 `09_validation/reconstruction/m4-sparc-md4-adopt-20261127.json`, SHA 4f22862b; `verify950` ALL OK 14 / 14)
내 오류(먼저): 계획 단계의 오류는 950.4 에 적었습니다. 코딩 중 오류는 둘이었습니다.
1. `write950.py` 의 MODIFICATIONS 단정을 너무 넓게 잡았습니다(07 본 파일 경로가 옛 행에 이미 있음). 그 단정 앞의 쓰기(덮어쓰기 넷, PROVENANCE 4 행)는 끝난 뒤였습니다. 상태(덮어쓰기 = 후보, PROVENANCE = 보존본 + 4 행, MODIFICATIONS·README = 보존본)를 python 으로 확인하고, 남은 두 단계만 `write950b.py`(새 선택자 넷이 없음을 단정)로 마쳤습니다. 단정을 쓰기보다 앞에 모아 두었어야 했습니다.
2. 반영 도구에서 `REL()` 이 이미 `src/` 로 시작하는데 `src/src/` 를 또 붙였습니다(§947·§949 에 이은 세 번째). 첫 줄 만들기에서 단정이 멈췄고 두 곳을 고쳤습니다.
- **07**: 같은 경로 SPARC 덮어쓰기 넷 `07_kernel/v183.34/sparc/src/machdep/i386/{kern_machdep,vm_machdep,mem,cons}.c` = §949 후보(p01 = p08). PROVENANCE 1345 → 1349(`authored` 셋, `cons` 는 본 행 출처 `nextmach+darwin01` 를 옮김), MODIFICATIONS 880 → 884, README 46 행 끝 한 문장.
- **`stage_sparc.py`** 3661 → 3693 줄(더함 32, 바뀐 옛 줄 다섯: 283·2299·2300·3456·3644), `SPARC_C` 51, `precheck_950`. 시험 76 OK.
- **스테이지** `m3p950-stage`(895, `replaced` 72·`added` 13, 사전 검사 8/8), **관문** 66(새 `sparc948`, 모두 참).
- **run** `m3p950-cc`(RUN 482·EXPECT 242): 상태 482 줄 모두 0, 지문 앞 = 뒤 = §949 p08 뒤.
- **반영 비교**(새 도구 `m4_sparc_md4adopt.py`, 시험 2 OK; 두 번 같음): 받아들임 열쇠 열 모두 참. 238 객체가 `m3p948-cc` 와 파일째 같고 로그도 같음. 넷은 §949 p08 탐침 객체와 파일째 같고 로그도 같으며(stderr 빈 것), §949 판정(`mem` 은 `__data` 고정)으로 supported. **SPARC M4 장부 309 → 322**.
- **회귀** 92 건 모두 OK(1 분 36 초; 도구 칸 차이는 `stage_sparc.py` 만). **독립 검증** `scratch/p950/verify950.py`(SHA `fa818f7c`) ALL OK 14 / 14; 앞 검증기(D246)는 verify949 본문이 예측대로 `07`·`tools` 만 FAIL 로 바뀌어 `FAILURES 8 / 10`.
- **한계**: SPARC 컴파일만입니다. i386 경로에 SPARC 글이 놓인 같은 경로 덮어쓰기입니다. `in_cksum` 은 아직 맞지 않습니다(§949, 네 낱말 두 자리).
- **다음**: 사용자 결정 D265 로 여쭙니다.

## 951. M4-SPARC-21 — D265 `in_cksum` 진단: RTL 덤프와 한 run 여러 변형(코딩 전 계획, 2026-11-27; 07 불변, 실기는 컴파일만)

### 951.1 사실(python; `scratch/p951/_facts1.out`·`_facts2.out`)
- **가장 가까운 글** §949 p07 `scratch/p949/iter/p07/in_cksum.c`(c7507597, 81 줄), 탐침 스테이지 `08_build/runs/tools/m4p949-p07-stage`(목록 42032964, 그 안의 `src/machdep/i386/in_cksum.c` = p07), 객체 `08_build/runs/m4p949-sparc-p07/out/P949p07__L2_177__in_cksum.o`(4f761b32). 판정은 `scratch/p949/cmp-p07.json` 에만 있습니다(§949 기록 6f5b9292 는 p08 만 담음): `_in_cksum` DIFF 10 B, `__text` 0xf0098e88·`__data` 0xf01134e8 고정.
- **다른 낱말 넷**(재배치 자리 아님; 원본 | p07):
  - (가) 정렬 갈래, 낱말 40–41: 원본 `or %g0,%l1,%o0; sra %l3,1,%l0` | p07 `sra %l3,1,%l0; or %g0,%l1,%o0`. 앞뒤(`bne,a; add %l3,-1,%l3` … `call; or %g0,%l0,%o1`)는 같음. 즉 `ocsum` 첫 인자(`w`)를 `%o0` 에 놓는 것과 `n = mlen >> 1` 의 차례만 다릅니다.
  - (나) 홀수 갈래, 낱말 67–68(`swab` 호출 뒤): 원본 `sll %l0,1,%l0; add %l1,%l0,%l1` | p07 `sll %l0,1,%o0; add %l1,%o0,%l1`. 원본은 밀린 값을 `n` 의 레지스터에 되담고(`n <<= 1; w += n` 꼴의 결과), p07 은 임시 `%o0` 를 씁니다.
- **이미 시험한 소스 꼴**(§949 `scratch/p949/iter.tsv`): p08 `ocsum(w, n = mlen >> 1)` 은 (가)에 효과 없음; 홀수 갈래 `n <<= 1; w += n` 은 밀기가 두 호출 위로 올라감(47 B). 따라서 쉬운 소스 꼴은 끝났고, 왜 그렇게 나오는지를 컴파일러 중간 표현으로 봅니다.
- **덤프 방법 선례**: m68k §725.15(run `m4p725-d1`): `RUNIN stage/rtl` 과 `@R/` 경로로 컴파일하면 드라이버가 `-dumpbase` 로 넘긴 바탕이름 `<소스>.c.<패스>` 덤프가 작업 디렉터리 `stage/rtl/` 에 생기고, `kr_run` 은 준비 때 정한 입력만 다시 해시하므로 덤프로 실패하지 않으며, `collect` 는 EXPECT 의 존재만 봅니다(`kr_run.py` 340–345 줄 열람). m68k 에는 명령 스케줄링이 없어 `-dS`·`-dR`·`-dd` 는 쓰지 않았습니다. SPARC 에는 스케줄링(첫째·둘째)과 지연 슬롯 채우기가 있으므로 이 셋이 이번의 핵심입니다. 확장자는 확인한 원본이 없으므로 첫 run 의 EXPECT 는 객체 하나만 두고 생긴 파일을 셉니다. `collect` 는 EXPECT 의 존재 말고도 모든 명령의 상태 0, 입력 해시, `stage` 파일 목록 = `output.manifest`, 출력 해시를 보며(`kr_run.py` 316–356 줄), 거둔 뒤 덤프는 `out/d01/` 에 있습니다(`stage` 가 `out` 으로 이름이 바뀜, 356 줄). 한 명령이라도 0 이 아니면 run 전체가 거둬지지 않습니다.
- **gcc 원본**: `scratch/p725/gccsrc/`(§725.11 사용자 허락, 공개 GCC 2.7.2.3, 무시 디렉터리)에 `calls.c`·`expr.c`·`cse.c`·`combine.c`·`flow.c`·`local-alloc.c`·`global.c`·`reload*.c`·`jump.c`·`stmt.c` 등 16 개와 `config/m68k` 만 있고 `sched.c`·`reorg.c`·`toplev.c`·`config/sparc` 은 없습니다. 이번 절은 이것을 새로 받지 않습니다(필요하면 사용자 결정).
- **실기**: 지문 `08_build/artifacts/m3p950/tools-post.txt`(999e6571) = §949 p07 뒤. run ID `m4p951-d01`·`m4p951-v01`·`m4p951-v02` 는 REGISTRY 에 없음.
- **앞 검증기 기준점**(D246): `verify950` 본문(1–13 절) `scratch/p951/verify950-body-pre951.out`(a522cd45, ALL OK 13 / 13).

### 951.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_ckd.py`, 시험 `test_m4_sparc_ckd.py`; 앞 도구는 쓰기만)
1. **덤프 run `m4p951-d01`**(스테이지 `m4p949-p07-stage` 그대로, 목록 SHA 고정): p07 의 컴파일 줄(`m4p949-sparc-p07.cmd` RUN 5)을 python 으로 바꿔 한 줄 `RUNIN stage/d01 …` 을 만듭니다. 상대 경로 낱말(`-imacros` 인수, `-I…`, `-c` 인수)만 `@R/` 를 앞에 붙이고, `-g` 앞에 `-dr -dj -ds -dL -dt -df -dc -dS -dl -dg -dR -dJ -dd` 를 넣고, `-o @R/stage/d01/in_cksum.o`. 다른 낱말은 그대로임을 단정합니다(`-imacros` 와 경로는 따로 된 두 낱말; `kr_run` 의 `parse_cmdfile` 이 낱말마다 `@R` 하나, `@R/`·`-I@R/` 로 시작만 허용, 108–128 줄). EXPECT 는 `d01/in_cksum.o` 하나.
   - 실행 스크립트 `scratch/p951/run951d.sh`(§949 꼴: LOCK·gnfsd 확인, 지문 앞 = m3p950 뒤, `kr_run` prepare/launch/wait/collect, 지문 뒤 = 앞).
2. **덤프가 우리 코드를 그리는지 확인**: d01 객체의 `__text`·`__data` 바이트, 절 크기, 정의 기호(이름·절·값)와 재배치 항목 전부(주소·종류·pcrel·길이·extern·scattered, 외부면 기호 이름, 내부면 대상 절, PAIR 의 내용)가 p07 객체와 같아야 합니다. 디버그 정보(`N_SO` 등 stab)는 경로·작업 디렉터리가 달라 다를 수 있으므로 이 단정에서 빼고 차이를 따로 적습니다. 같지 않으면 덤프 해석과 변형 run 을 멈춥니다. stderr 에 `unrecognized` 같은 경고가 있으면 그 글자를 적고 생긴 덤프만 씁니다.
3. **덤프 읽기**(python `ckd.py dumps`, 출력 `scratch/p951/dumps-d01.out`): 패스를 정한 차례(`.rtl`, `.jump`, `.cse`, `.loop`, `.cse2`, `.flow`, `.combine`, `.sched`, `.lreg`, `.greg`, `.sched2`, `.jump2`, `.dbr`; 생긴 것만)로 읽고, (가)의 세 insn(`w`→하드 레지스터 8(`%o0`) 이동, `n` 의 `ashiftrt`, `n`→하드 레지스터 9(`%o1`) 이동)과 (나)의 `ashift` 와 그 결과를 쓰는 `plus` 를 찾아 insn 번호·차례·대상 레지스터(의사 번호, 배정 뒤 하드 번호)를 표로 남깁니다. `.lreg`·`.greg` 에서는 의사 레지스터 배정 표와 `REG_DEAD` 메모도 적습니다. (가)는 어느 패스에서 차례가 정해지는지, (나)는 어느 패스에서 임시 의사 레지스터가 생기고 무엇에 배정되는지를 봅니다. 해석은 덤프 글에서 읽은 사실만 적고, 컴파일러 내부의 이유는 "추정"으로 표시합니다. `.sched`·`.sched2`·`.dbr` 가 생기지 않거나 해당 insn 을 찾을 수 없으면 변형 run 없이 멈추고 여쭙니다.
4. **변형 run `m4p951-v01`**(덤프 읽기 뒤): 3 의 결과로 세운 변형을 한 run 에 최대 8 개 넣습니다. 각 변형은 p07 에서 표시한 한 곳만 바꾼 글입니다. §949 p08 은 두 자리를 함께 바꿨으므로 홀로 바꾼 변형을 먼저 두고, 짝은 홀로 바꾼 결과를 본 뒤에만 넣습니다. 이름은 `v01`… 처럼 실제 문자열로 둡니다. 돌리기 전에 `scratch/p951/iter.tsv` 에 이름·SHA·의도를 적습니다.
   - 스테이지 `08_build/runs/tools/m4p951-v01-stage` = `m4p949-p07-stage` 의 파일 전부(경로 → 해시 표로 비교; p07 목록은 바뀐 파일만 담으므로 나무 전체를 걸음) + 새 파일 `src/m4probe951/vNN/in_cksum.c`(바뀐 것 0·더한 것 = 변형 수를 단정). run 안에서는 `@R/src/src/m4probe951/vNN/in_cksum.c` 입니다(`prepare` 가 스테이지를 run 의 `src` 로 복사, 196 줄).
   - 명령: 변형마다 `RUNIN stage/<vNN>` 한 줄(1 과 같은 꼴, `-c @R/src/src/m4probe951/<vNN>/in_cksum.c`), EXPECT `<vNN>/in_cksum.o`. 덤프도 함께 받습니다.
5. **판정**(`ckd.py compare RUN OUT.json`, 두 번 같음): 객체마다 §949 의 관문(`m4_sparc_mdb.gates`: 절 크기·정의·기호 제약, `__data` 포함)과 `l1_sparc` 비교(`__text` 0xf0098e88, `__data` 0xf01134e8 고정)를 그대로 씁니다. 객체 판정 `OBJECT_MATCH`·함수 판정 `MATCH` 이고 관문이 모두 참이면 "글 일치 후보" 로만 적습니다(다른 바이트 수와 재배치 자리가 아닌 다른 낱말 목록은 진단으로만 적음; 판정은 재배치 필드만 가리고 나머지 비트를 보는 `l1_sparc` 의 것)(경로가 탐침 자리가 아니므로 §949 판정과 같지 않음; 받아들이려면 다음 절에서 제자리 탐침과 사용자 결정).
6. **멈춤 규칙**: d01 이 2 의 같음을 못 채우거나 3 의 덤프가 쓸 수 없으면 거기서 멈춥니다. 변형 run 은 이 절에서 둘(`v01`, 필요하면 `v02`)까지. 변형 하나가 컴파일에 실패해 run 이 거둬지지 않으면 `stage` 의 로그를 증거로 남기되 거둔 run 으로 세지 않고, 그 변형을 빼고 다음 run 번호로 다시 돌립니다(둘 한도 안). 둘 다 맞지 않으면 덤프 사실·시험한 꼴·남은 차이를 적고 사용자께 다음을 여쭙니다(예: 공개 GCC 2.7.2 `sched.c`·`reorg.c`·`config/sparc` 읽기 허락, `in_cksum` 을 남은 단위로 미룸 등).
7. **기록** `09_validation/reconstruction/m4-sparc-ckd-951-20261127.json`(덤프 run 과 변형 run 의 판정, 덤프 파일 SHA, 덤프 읽기 표), **독립 검증** `scratch/p951/verify951.py`, 앞 검증기는 D246 대로 verify950 본문만(예측: 10_tools git status 를 보는 11 절 `tools` 만 OK → FAIL, `FAILURES 12 / 13`; `stage_sparc.py` 를 바꾸지 않으므로 회귀는 돌리지 않음).

### 951.3 하지 않는 것
- 07 변경, `stage_sparc.py` 변경, 받아들임, 커밋, gcc 원본 새로 받기, Sun 글 참조(D237), x86·m68k 컴파일, 링크.

### 951.4 교차검토(codex, 코딩 전, 2026-11-27; gpt-6.1-sol, 읽기 전용) 판정
codex 가 인용한 파일:줄 43 곳을 python 으로 뽑아 열었습니다(`scratch/p951/_codex_cites.out`). 내용 주장은 아래처럼 판정했습니다. 내 오류부터 적습니다.

내 오류: (1) 판정 이름을 `SAME` 으로 적었습니다. `l1_sparc` 는 함수 `MATCH`/`DIFF`, 객체 `OBJECT_MATCH`/`NOT_MATCH` 를 돌려줍니다(`l1_sparc.py` 314·318·336 줄). (2) `%o8` 은 RTL 하드 레지스터 번호 8 과 이름 `%o0` 을 섞은 잘못입니다(`sparc_disasm.py:12` 표에 `%o8` 없음). (3) `collect` 가 "EXPECT 의 존재만 본다"고 적었는데, 상태·입력·파일 목록·해시도 봅니다(`kr_run.py` 316–356 줄). (4) d01 같음 검사의 재배치 필드가 모자랐고, `N_SO` 만 다를 것이라고 단정했습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | `RUNIN stage/d01` 과 `@R/`·`-I@R/` 낱말이 통과; `-imacros@R/…` 붙여 쓰기는 거부 | `kr_run.py` 108–128 줄(`parse_cmdfile`), 249 줄(`replace('@R/', '$R/', 1)`) 열람 | ✅ 채택: 951.2 의 1 |
| 2 | `collect` 는 상태·입력·목록·해시도 보고, 거둔 뒤 `out/d01/` | `kr_run.py` 316·326·334·340–345·356 줄 열람 | ✅ 채택(내 오류 3): 951.1 |
| 3 | 덤프 글자·확장자 13 쌍은 공개 2.7.2.3 설명서와 맞음 | 그 설명서는 저장소에 없어 열지 못함; m68k `m4p725-d1/output.manifest` 의 8 확장자만 확인 | ⚠️ 미확인: 첫 run 은 EXPECT 를 객체 하나로 두고 생긴 파일을 셈 |
| 4 | 덤프 깃발은 코드를 바꾸지 않을 것이나 이 컴파일러에서는 미확인; `-O2` 의 두 스케줄 패스도 미확인 | 원본 없음 | ⚖️ 부분 채택: 951.2 의 2(같음 검사)·3(`.sched`·`.sched2` 없으면 멈춤) |
| 5 | `calls.c` 는 레지스터 인수를 하드 레지스터에 싣기 전에 모두 미리 계산; `PUSH_ARGS_REVERSED` 는 `PUSH_ROUNDING` 이 있을 때만 | `calls.c` 33–45·985–1000·1615–1640 줄, 1843 줄 열람 | ✅ 채택: (가)를 "오른쪽부터 계산" 으로 설명하지 않음(SPARC 설정은 저장소에 없음) |
| 6 | (나)는 확장(`store_expr`/`expand_shift` 의 target)·수명·배정이 함께 얽힘; `local-alloc` 의 묶기와 호출 넘김 | `expr.c` 2661·2672·2816·5628·6453 줄, `local-alloc.c` 30·41·1851·2101·2374 줄, `global.c` 573·922 줄 열람(줄 머리만; 원인은 아님) | ⚖️ 부분 채택: 덤프에서 볼 자리로만 씀, 원인은 덤프 뒤 "추정" |
| 7 | 시험할 꼴: (가) `ocsum(w, mlen >> 1)` 뒤에 `n` 계산; (나) `w += (n <<= 1)`, `n += n; w += n` | 결과는 미확인(codex 도 추측으로 표시) | ⚖️ 부분 채택: 덤프 읽기 뒤 변형 후보로만 |
| 8 | §949 p08 은 두 자리를 함께 바꿨으므로 홀로 바꾼 변형이 먼저 | `scratch/p949/iter/p08/in_cksum.c` 43·56 줄 열람(두 자리 모두 바뀜) | ✅ 채택: 951.2 의 4 |
| 9 | 재배치 같음은 pcrel·길이·extern·scattered·대상 절·PAIR 까지; `__data` 도 | `sparc_reloc.py` 5·40–52 줄(HI22/LO10 마다 PAIR) 열람 | ✅ 채택(내 오류 4): 951.2 의 2 |
| 10 | 디버그 정보는 단정에서 빼고 따로 적음 | 명령이 `-I`·작업 디렉터리를 바꿈(1 의 변환) | ✅ 채택(내 오류 4): 951.2 의 2 |
| 11 | 스테이지 안 `src/m4probe951/…` 은 run 안에서 `src/src/…`; p07 목록은 바뀐 파일만 담음 | `kr_run.py:196`, `m4p949-p07-stage.manifest.json:7`(`replaced`) 열람 | ✅ 채택: 951.2 의 4(나무 전체를 걸어 비교) |
| 12 | 판정은 §949 관문 + `OBJECT_MATCH`/`MATCH`; 재배치 낱말을 통째로 빼지 말 것 | `l1_sparc.py` 250·282 줄(재배치 필드만 가림), `m4_sparc_mdb.py` 63·108 줄 열람; `cmp-p07.json` 의 p07 `NOT_MATCH`/`DIFF`, §949 기록 p08 `mem` `OBJECT_MATCH`/`MATCH` 출력 | ✅ 채택(내 오류 1): 951.2 의 5 |
| 13 | 앞 검증기 예측 `FAILURES 12 / 13`(11 절만) | `verify950_body.py` 100·362·375·383·393 줄 열람: 1 절은 07, 10 절은 옛 기록의 이름 붙은 파일, 11 절은 `10_tools` git status 정확 목록, 12 절은 저장된 회귀 출력, 13 절은 계획 접두 | ✅ 채택 |
| 14 | 패스 차례를 명시; `.lreg`·`.greg` 의 배정 표·`REG_DEAD` | 위 6 의 열람 | ✅ 채택: 951.2 의 3 |
| 15 | `%o8` 고침 | `sparc_disasm.py:12` 열람 | ✅ 채택(내 오류 2) |
| 16 | 컴파일 실패 한 건이 run 전체를 막음; 증거 보존과 처리 규칙 | `kr_run.py` 326–329·346–350 줄 열람 | ✅ 채택: 951.2 의 6 |

### 951.5 결과(2026-11-27; 기록 `09_validation/reconstruction/m4-sparc-ckd-951-20261127.json`, SHA 8673346a; `verify951` ALL OK 12 / 12)
내 오류(먼저): 계획 단계의 오류는 951.4 에 적었습니다. 코딩 중 오류는 다음과 같습니다. 모두 단정이나 다시 읽기에서 잡았고, 잘못된 결과가 기록에 들어간 것은 없습니다.
1. `src/src/` 를 두 번 더 붙였습니다(도구의 단정 한 번, 기록의 기대 경로를 고치다 한 번 더 잘못 고침). 기대 경로는 실제 문자열과 python 으로 맞댄 뒤에 고쳤고, 잘못 만든 scratch 기록은 지우고 다시 만들었습니다.
2. 셈을 짐작해 단정에 넣었습니다. 실행 스크립트의 바꿀 자리 수(3, 실제 4; 쓰기 전에 멈춤), 시험의 기대(v02 넷이 모두 9 줄을 넘는다고 봄; 실제 v10 8 줄·v12 9 줄), 검증기 고치기의 줄 수. 시험이 실패했는데 `;` 로 이은 명령 탓에 v02 스테이지·명령 파일이 그대로 만들어졌습니다. 두 파일은 다시 검사해 맞음을 확인했습니다. 시험 고치기 하나는 단정을 쓰기 뒤에 두었습니다. 결과 절을 쓰는 스크립트는 `%` 서식이 글 안의 `%l0` 에 걸려 쓰기 전에 멈췄습니다.
3. 셈에 `grep -c` 를 세 번 썼습니다(두 번은 출력을 버림, 한 번은 파일이 없음을 셈; python 으로 다시 확인). `.out` 비교 하나는 파일을 자기 자신과 맞댔습니다(다시 맞대어 같음 확인). 검증기 9 절에 늘 참인 식(`all(…) is not None`)을 썼다가 돌리기 전에 다시 읽으며 고쳤습니다.
- **덤프 run `m4p951-d01`**: 덤프 13 개(`.rtl` … `.dbr`)가 모두 생겼고 stderr 는 비었습니다. 객체는 p07 객체와 절·바이트·재배치·기호가 같고, 디버그의 `N_SO` 경로만 다릅니다(덤프 깃발은 코드를 바꾸지 않음).
- **덤프 읽기**(`scratch/p951/dumps-d01.out`; 사실만):
  - (가) insn 111(`n = mlen >> 1`) → 114(`%o0 = w`) → 116(`%o1 = n`) → 118(호출)의 차례는 `.rtl` 에서 정해지고, 첫째·둘째 스케줄과 그 밖의 어느 패스에서도 바뀌지 않습니다. `.dbr` 에서 116 이 지연 슬롯으로 갑니다. `.rtl` 차례는 `calls.c` 1615 줄(레지스터 인수 미리 계산)·1843 줄(싣기)의 꼴과 맞습니다.
  - (나) 밀기 insn 184 는 새 의사 107 에 `n << 1` 을 담고, `.greg` 배정은 `n`(73) → 16(`%l0`), `w`(70) → 17(`%l1`), 107 → 8(`%o0`) 입니다.
- **변형 run `m4p951-v01`**(홀로 바꾼 8 개, `scratch/p951/iter.tsv`): `n` 에 밀린 값을 되담는 꼴(v01–v03)은 밀기가 호출 위로 올라가 47 B. v04·v06 은 p07 과 같음(10 B). **v05**(`sum += ocsum(w, mlen >> 1); n = (mlen >> 1) << 1; w += n;`)는 (가)가 원본과 같아져 67–68 만 남음(2 B). **v07·v08**(한 갈래에 따로 변수 `k`)은 (나)가 원본과 같아져 40–41 만 남음(8 B).
- **변형 run `m4p951-v02`**(짝 4 개): **v09·v10·v11·v12 모두 원본과 바이트째 같음**(§949 관문 모두 참, `__data` 76 B 고정, `l1_sparc` OBJECT_MATCH, 함수 `MATCH` 0 B). 넷의 코드는 서로 같습니다. 그중 p07 에서 가장 적게 바꾼 것은 **v10**(바뀐 줄 8: `register int k;` 하나를 더하고, 정렬 갈래를 `sum += ocsum(w, mlen >> 1); k = (mlen >> 1) << 1; w += k;` 로).
- **추정(확인하지 않음)**: (가)는 `n` 대신 이름 없는 임시가 인수가 되어 스케줄러가 본 의존이 달라진 결과, (나)는 정렬 갈래와 홀수 갈래가 서로 다른 변수를 쓰게 되어 홀수 갈래의 `n` 수명과 배정이 달라진 결과로 보입니다. `sched.c`·`reorg.c`·SPARC 설정을 읽지 않았으므로 이유는 적지 않습니다. 원본 소스가 어느 꼴이었는지도 바이트로는 가릴 수 없습니다(넷이 같은 코드).
- **한계**: 변형은 탐침 자리(`src/m4probe951/vNN/in_cksum.c`)에서 컴파일했습니다. 받아들이려면 제자리(`src/machdep/i386/in_cksum.c`) 컴파일과 사용자 결정이 필요합니다. 07 은 바뀌지 않았습니다. `stage_sparc.py` 를 바꾸지 않았으므로 회귀는 돌리지 않았습니다.
- **독립 검증** `scratch/p951/verify951.py`(SHA `9a053d6e`) ALL OK 12 / 12. 앞 검증기(D246)는 verify950 본문이 예측대로 `tools` 만 FAIL 로 바뀌어 `FAILURES 12 / 13`.
- **다음**: 사용자 결정 D266 으로 여쭙니다.

## 952. M4-SPARC-22 — D266 `in_cksum` v10 제자리 탐침(코딩 전 계획, 2026-11-27; 07 불변, 실기는 컴파일만)

### 952.1 사실(python; `scratch/p952/_facts.out`)
- **글**: `scratch/p951/iter/v10/in_cksum.c`(f227452e, 81 줄; 표시 `/* plan 951 v10 */` 한 번, 머리 주석은 p07 그대로 `plan 949`). §951 탐침 자리 객체 `08_build/runs/m4p951-v02/out/v10/in_cksum.o`(288f484d)가 §949 관문과 `l1_sparc` 로 OBJECT_MATCH 였습니다(기록 8673346a).
- **바탕 스테이지** `08_build/runs/tools/m3p950-stage`(목록 0d9a72c9, 895 파일, 걸음 = 목록). 그 안의 `src/machdep/i386/in_cksum.c` 는 07 본 파일(8348507f, x86 글)이며 SPARC·공통 덮어쓰기는 없습니다. 이 스테이지와 §949 p07 탐침 스테이지는 이 한 파일만 다릅니다.
- **명령**: §949 p07 run 의 in_cksum 두 줄(RUN 줄 순번 4·5, 0 부터; 파일 6·7 줄: `-M src/src/machdep/i386/in_cksum.c`, `-c … -o stage/P949p07__L2_177__in_cksum.o`). p07 의 `-M` 출력은 844 B(439d878c), 첫 줄 `in_cksum.o: src/src/machdep/i386/in_cksum.c …`. in_cksum 은 238 객체 묶음(`m3p948-cc`)과 `m3p950-cc` 어디에도 없는 새 단위이므로 받아들임 run 의 줄은 아직 없습니다. 이 줄은 §947 규칙(x86 빌드 줄에서 `-arch` 와 출력만 바꿈, `m4_sparc_mdc.py` 58–67 줄)에서 왔고, 그래서 in_cksum 의 x86 줄에 있는 `-Isrc/components/driverkit-1` 을 가집니다(§950 의 `kern_machdep` 줄에는 없음).
- **실기**: 지문 `08_build/artifacts/m3p950/tools-post.txt`(999e6571) = §951 v02 뒤. run ID `m4p952-sparc` 는 REGISTRY 에 없음.
- **앞 검증기 기준점**(D246): `verify951` 본문(앞 검증기 절 앞까지) `scratch/p952/verify951-body-pre952.out`(353a6460, ALL OK 11 / 11).

### 952.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_ckp.py`, 시험 `test_m4_sparc_ckp.py`; 앞 도구는 쓰기만)
1. **스테이지** `08_build/runs/tools/m4p952-stage` = `m3p950-stage` 복사에서 `src/machdep/i386/in_cksum.c` 하나만 v10 바이트로 바꿈. 단정: 경로 집합 같음, 다른 파일 정확히 하나, 그 해시 = v10. 목록 JSON(plan 952, 바탕과 그 목록 SHA, 바꾼 것 하나, 출처).
2. **명령** `m4p952-sparc`: p07 의 두 줄을 그대로 쓰고 출력 이름만 `stage/P952__L2_177__in_cksum.o` 로(다른 낱말 같음 단정). RUN 2·EXPECT 1.
3. **실기** `scratch/p952/run952.sh`(§951 꼴: LOCK·gnfsd 확인, 지문 앞 = m3p950 뒤, `kr_run` prepare/launch/wait/collect, 지문 뒤 = 앞). 바꿀 자리 수는 python 으로 먼저 센 뒤 단정합니다.
4. **판정**(`ckp.py compare OUT.json`, 두 번 같음): §949 의 관문(`m4_sparc_mdb.gates`)과 `judge`, `l1_sparc` 비교(`__text` 0xf0098e88, `__data` 0xf01134e8 고정). 더해서 다음 셋을 확인합니다.
   - (a) 코드 = §951 v10 탐침 객체의 코드(절 바이트·크기·주소·정렬·깃발, 재배치, 비디버그 기호; `m4_sparc_ckd.obj_view(...)[0]`). 디버그는 따로 봅니다: stab 전체(이름·종류·절·desc·값)를 차례대로 맞대어, 다른 것이 `N_SO` 경로 하나(`src/src/machdep/i386/in_cksum.c` 대 탐침 자리)뿐인지 봅니다(`obj_view` 의 stab 보기는 값을 빼고 정렬하므로 이 확인에 쓰지 않음).
   - (b) `-M` 출력 = p07 의 `-M` 출력(같은 머리 파일)
   - (c) stderr 빈 것
   run 무결성(입력·스테이지·명령·도구·지문·출력 목록)은 §951 비교 꼴로 따로 검사해 `judge` 의 `run_ok`·`global_ok` 에 넣습니다. 최종 "제자리에서 지지" 는 `judge` supported 이면서 (a)(b)(c) 가 모두 참일 때만입니다. 받아들이는 것은 아닙니다.
5. **기록** `09_validation/reconstruction/m4-sparc-ckp-952-20261127.json`, **독립 검증** `scratch/p952/verify952.py`. 앞 검증기는 D246 대로 verify951 본문만 다시 돌립니다. 예측: `07 and tools`(10_tools git status 에 새 도구 둘)만 OK → FAIL, `FAILURES 10 / 11`. `stage_sparc.py` 를 바꾸지 않으므로 회귀는 없습니다.

### 952.3 하지 않는 것
- 07 변경, `stage_sparc.py` 변경, 받아들임, v10 글 고침(표시 주석 포함, 받아들일 때 정함), 커밋.

### 952.4 교차검토(codex, 코딩 전, 2026-11-27; gpt-6.1-sol, 읽기 전용) 판정
codex 가 인용한 줄을 python 으로 열었습니다. 내 오류부터 적습니다.

내 오류: (1) 명령을 "RUN 4·5" 로만 적어 파일 줄(6·7)과 헷갈릴 수 있었습니다. (2) §951 의 d01 같음 검사(도구 `obj_view` 와 검증기 `oview`)는 stab 을 이름·종류(검증기)나 값 없이 정렬해(도구) 맞댔습니다. 그래서 951.5 의 "디버그의 `N_SO` 경로만 다릅니다" 는 근거가 약했습니다. 이번에 stab 157 개 전체를 차례·값까지 맞대어 다른 것이 `N_SO` 하나뿐임을 확인했습니다(`scratch/p952/_stabs951.out`). 951.5 의 글은 결과적으로 맞지만, 앞 기록은 고치지 않고 여기에 적습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 두 스테이지는 in_cksum 한 파일만 다르고 덮어쓰기는 없음 | `_facts.out` 3–5 행(내 python 걸음·SHA, 덮어쓰기 두 경로 없음) | ✅ 채택 |
| 2 | RUN 4·5 는 0 부터 센 순번이고 파일 6·7 줄; `driverkit-1` 포함 | `m4p949-sparc-p07.cmd` 1·6·7 줄 열람, python 순번 → 줄 번호 | ✅ 채택(내 오류 1): 952.1 |
| 3 | in_cksum 은 `m3p948-cc`·`m3p950-cc` 에 없음; 받아들임 줄은 미확인 | python 으로 `m3p950-cc.cmd` 482 줄에서 `in_cksum` 0 건; `m4_sparc_mdc.py` 58–67 줄 열람 | ✅ 채택: 952.1 |
| 4 | DATA·LOCAL·함수 명세(0xf0098e88/408, 0xf01134e8/76·80, `_sccsid`) 맞음; v10 탐침 객체가 관문·L1 통과 | `m4_sparc_mdb.py` 23·24 줄, `m4_sparc_mdc.py` 32 줄 열람; §951 기록(8673346a) v10 supported | ✅ 채택 |
| 5 | `obj_view` 의 stab 보기는 값을 빼고 정렬함 → 디버그는 따로 차례대로 맞대야 함 | `m4_sparc_ckd.py` 80·81 줄 열람 | ✅ 채택(내 오류 2): 952.2 의 4 (a) |
| 6 | `-M` 출력 같음 기대는 정당(소스 경로가 같고 머리 파일 같음) | `04.out` 1 줄 열람; 스테이지가 in_cksum 외 같음(1) | ✅ 채택 |
| 7 | 앞 검증기 예측 `FAILURES 10 / 11`(`07 and tools` 만) | `verify951_body.py` 316(10_tools 정확 목록)·362(이름 붙은 옛 run)·381(옛 스테이지)·467(옛 기록)·481(계획 접두) 줄 열람 | ✅ 채택 |
| 8 | `judge` 는 `run_ok`·`global_ok` 를 받기만 함 → run 무결성 검사를 따로, 최종 조건에 (a)(b)(c) | `m4_sparc_mdb.py` 93–112 줄(앞서 열람) | ✅ 채택: 952.2 의 4 |

### 952.5 결과(2026-11-27; 기록 `09_validation/reconstruction/m4-sparc-ckp-952-20261127.json`, SHA 66707401; `verify952` ALL OK 9 / 9)
내 오류(먼저): 계획 단계의 오류는 952.4 에 적었습니다. 코딩 중에는 문서를 고치는 스크립트에서 HANDOFF 줄 번호를 하나 빼어 잘못 잡았습니다(0 부터 센 번호를 또 줄임). 단정이 쓰기 전에 멈췄습니다. 그 밖의 셈은 python 으로 먼저 센 뒤 단정했고, 시험이 통과할 때만 스테이지를 만들었습니다(`&&`).
- **스테이지** `m4p952-stage`(895 파일; `m3p950-stage` 에서 `src/machdep/i386/in_cksum.c` 만 v10 으로), **run** `m4p952-sparc`(RUN 2·EXPECT 1): 상태 `00 0`·`01 0`, stderr 빈 것, 지문 앞 = 뒤 = §950 뒤.
- **판정**(새 도구 `m4_sparc_ckp.py`, 시험 2 OK; 두 번 같음): **제자리에서 지지**. §949 관문 모두 참(`__data` 76 B), `l1_sparc` OBJECT_MATCH, `_in_cksum` `MATCH` 0 B. 코드가 §951 v10 탐침 객체와 같고, 차례대로 맞댄 stab 157 개 가운데 다른 것은 `N_SO` 경로 하나(`src/src/machdep/i386/in_cksum.c` 대 탐침 자리)입니다. `-M` 출력은 p07 과 같습니다.
- **독립 검증** `scratch/p952/verify952.py`(SHA `8fd75cb1`) ALL OK 9 / 9. 앞 검증기(D246)는 verify951 본문이 예측대로 `07 and tools` 만 FAIL 로 바뀌어 `FAILURES 10 / 11`.
- **한계**: SPARC 컴파일만, 탐침 스테이지만입니다. 07 은 바뀌지 않았습니다. 받아들이는 것은 아닙니다.
- **다음**: 사용자 결정 D267 로 여쭙니다.

## 953. M4-SPARC-23 — D267 반영: 주석을 고친 `in_cksum` v10 을 같은 경로 SPARC 덮어쓰기로, 242 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-11-27; 실기는 컴파일만, 07 본 트리 불변)

### 953.1 사실(python; `scratch/p953/_facts.out`)
- **v10 글** `scratch/p951/iter/v10/in_cksum.c`(f227452e, 81 줄). 주석이 계획을 가리키는 곳은 둘입니다. 2 줄 머리 주석 `(plan 949, D024, D237, D263)` 과 44 줄 끝 표시 `/* plan 951 v10 */` 입니다. §952 제자리 탐침 객체 `08_build/runs/m4p952-sparc/out/P952__L2_177__in_cksum.o`(159a1447)는 OBJECT_MATCH 였습니다(기록 66707401).
- **자리**: SPARC·공통 덮어쓰기는 없고 07 본 파일 `07_kernel/src/machdep/i386/in_cksum.c`(8348507f, x86 프로젝트 글, PROVENANCE `authored`)가 스테이징됩니다. `SPARC_C` 51 항목, 마지막 계획 950. in_cksum 은 `SPARC_C` 에 없습니다.
- **기준 run** `m3p950-cc`: RUN 482·EXPECT 242(마지막 `V950__S4_010__cons.o`), in_cksum 줄 없음. 스테이지 `m3p950-stage`(895, `replaced` 72·`added` 13, 사전 검사 8, 목록 0d9a72c9), 관문 66(모두 참).
- **`stage_sparc.py`** 3693 줄, 시험 파일 3393 줄(시험 76). 바뀔 옛 줄: 291(`SPARC_C` 마지막 `'src/machdep/i386/cons.c': 950}`), 2314(`ts`), 2315(`pre`), 3488(관문 사슬 끝 `(((948, STAGE_948),) if PLAN >= 950 else ()):`), 3676(허용 계획).
- **문서**: PROVENANCE 1349 행, MODIFICATIONS 884 줄, README 61 항목(46 행 끝 `` `--plan 950` 부터 스테이징됩니다. ``; `in_cksum` 언급 0). M4 장부 322(§950 기록 4f22862b).
- **실기**: run ID `m3p953-cc` 비어 있음; 스테이지·산출 디렉터리 없음.
- **앞 검증기 기준점**(D246): `verify952` 본문 `scratch/p953/verify952-body-pre953.out`(8a3b37ad, ALL OK 8 / 8).

### 953.2 방법(§950 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_ckadopt.py`)
1. **받아들일 글** `scratch/p953/in_cksum.c` = v10 에서 두 줄만 고친 것(줄 수 81 그대로, 그 밖의 줄은 바이트 그대로):
   - 2 줄: ` * in_cksum.c -- SPARC: written for this project from the original SPARC mach_kernel bytes (plans 949, 951, 952; D024, D237, D263, D265-D267);`
   - 44 줄: 코드 부분(`/*` 앞)은 그대로, 표시를 `/* plans 951-952 (D265-D267) */` 로.
   - 단정: 다른 줄은 정확히 2·44 줄. 44 줄의 `/*` 앞 글은 같습니다. 2 줄은 주석 덩어리(1–4 줄) 안에 있습니다.
2. **07 기록**(`scratch/p953/write953.py`; `write950.py` 의 차례(보존본·덮어쓰기를 문서 단정보다 먼저)를 따르지 않고, 단정을 모두 먼저, 보존본 다음, 쓰기 마지막):
   - 덮어쓰기 `07_kernel/v183.34/sparc/src/machdep/i386/in_cksum.c` = 1 의 글.
   - PROVENANCE 1 행(7 칸): `authored`, D024·D237·D263·D265–D267, 원본 바이트에서 씀. 07 본 파일 글(x86)이 아님. 파일 SHA. 기록 셋(951·952·953).
   - MODIFICATIONS 1 행(새 선택자 `` `v183.34/sparc/src/machdep/i386/in_cksum.c` `` 한 번).
   - README 46 행 끝 한 문장(새 경로 한 번, `--plan 953` 한 번, 앞 반영 검사들이 한 번으로 세는 토큰 열넷(§950 도구의 `TOK9` 아홉 + 경로 넷 + `--plan 950`; python 으로 셈)은 쓰지 않음).
3. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯; 머리 설명에 §953 문단 하나 더함, §950 의 189 줄 문단 꼴):
   - `SPARC_C` 에 `'src/machdep/i386/in_cksum.c': 953` 을 둡니다(옛 291 줄 `}` → `,`).
   - 상수 `STAGE_950`·`STAGE_950_SHA`·`CK953 = {경로: SHA}` 를 더합니다.
   - `precheck_953` 을 더합니다: m3p950-stage 와 경로 같음, 다른 파일이 정확히 in_cksum, 그 SHA = 고정값, 출처가 SPARC 덮어쓰기.
   - 사슬을 고칩니다: `ts`·`pre`(`precheck_953` 을 맨 앞에), 관문 `(950, STAGE_950)`(67, 새 `sparc950`), 허용 계획 953.
   - 시험 `test_precheck_953` 을 더합니다(76 → 77): 953 등록, 앞 계획에서는 빠짐, 바른 사전 검사, 해시·출처·경로 집합·목록이 틀린 경우. 옛 시험의 `v <= 950` 셈(51)은 그대로 둡니다(새 항목의 첫 계획이 953).
4. **스테이지** `m3p953-stage`(895, `replaced` 73·`added` 13), **관문** 67.
5. **명령** `m3p953-cc`: `m3p950-cc` 줄(`V950__` → `V953__`) 다음에 §952 의 in_cksum 두 줄(출력 `V953__S4_011__in_cksum.o`). RUN 484·EXPECT 243(RUN 다음 EXPECT 꼴 유지). 새 도구는 §950 도구의 고정 가정을 하나씩 바꿉니다: `BASE_N` (482, 242), 바탕 접두 `V950__`, 바탕 마지막 줄 `V950__S4_010__cons.o`, 탐침 출력 `P952__L2_177__in_cksum.o`, 셈 484/243, 남은 접두 `V950__`·`P952__` 없음, 묶음은 앞 482 명령.
6. **실기** `scratch/p953/run953.sh`(§950 꼴; 바꿀 자리 수는 먼저 셈): 지문 앞 = §952 뒤, 상태 484 줄 모두 0.
7. **반영 비교**(두 번 같음):
   - 242 객체가 `m3p950-cc` 와 파일째 같고, 명령 0–481 의 상태·로그가 같아야 합니다.
   - in_cksum 은 §949 판정(관문·`judge`, `__data` 고정)으로 supported 이고, 코드가 §952 탐침 객체와 같아야 합니다(`obj_view(...)[0]`).
   - stab 을 차례대로 맞댄 결과(`m4_sparc_ckp.stab_list`; `obj_view(...)[1]` 은 정렬하고 값을 빼므로 쓰지 않음)와 파일째 같음 여부는 따로 적습니다. 같은 소스 경로이므로 차이가 없을 것으로 예측하지만 판정 조건에는 넣지 않습니다(D267). `debug_only_nso` 는 차이를 하나 이상 요구하므로 쓰지 않습니다.
   - §952 도구의 `base_check`·`stage_check`·`compare` 는 부르지 않습니다(`m4_sparc_ckp.py:70` 이 in_cksum 덮어쓰기가 없음을 단정함). 순수 함수(`probe_lines`·`stab_list`)와 얼린 증거만 씁니다.
   - `-M`·컴파일 로그가 §952 와 같고 stderr 는 빈 것이어야 합니다.
   - 07 글은 v10 과 2·44 줄만 다르고, 둘 다 주석만 다릅니다.
   - M4 장부 322 → 323(`_in_cksum`). 문서·스테이지·관문·D265–D267 행도 봅니다.
   - 기록 `09_validation/reconstruction/m4-sparc-ck-adopt-20261127.json`.
8. **시험** `test_m4_sparc_ckadopt.py`.
   - **회귀** 92 + §950 반영 비교 = 93. 도구 칸 차이는 `stage_sparc.py` 만이어야 합니다. `scratch/p950/regress.py` 에서 바꾸는 곳은 셋입니다. 새 출력은 `scratch/p953/re%d.json`(60 줄), 도구 해시 기준은 `scratch/p950/re%d.json`(79 줄; 새로 더한 950 일은 기준 파일이 없어 저장된 §950 기록으로 떨어짐), `p930` 의 기준은 `scratch/p950/re925.json`(68 줄)입니다. §929 시뮬레이션 경로와 932–934 의 예외는 그대로 둡니다.
   - **독립 검증** `scratch/p953/verify953.py`.
   - **앞 검증기**(D246): verify952 본문만. 예측: `07 and tools`(07 git status 에 새 덮어쓰기, in_cksum 덮어쓰기 없음 조건, `stage_sparc.py` SHA)만 OK → FAIL, `FAILURES 7 / 8`.

### 953.3 하지 않는 것
- 07 본 트리 변경, 다른 단위, x86·m68k 컴파일, 링크, 커밋.

### 953.4 교차검토(codex, 코딩 전, 2026-11-27; gpt-6.1-sol, 읽기 전용) 판정
codex 가 인용한 줄을 python 으로 열었습니다. 내 오류부터 적습니다.

내 오류: (1) 초안에서 §950 도구의 고정 가정(바탕 셈, 마지막 줄, 탐침 접두, 묶음 자르기)을 바꿔야 한다는 것을 적지 않았습니다. (2) §952 도구의 `base_check` 가 덮어쓰기 없음을 단정해, 받아들인 뒤에는 그 도구를 부를 수 없다는 것을 놓쳤습니다. (3) 디버그 비교에 쓸 함수를 정하지 않았습니다(`debug_only_nso` 는 이번 꼴에 맞지 않음). (4) 초안의 "앞 토큰" 수를 처음에 머리로 셌습니다(열셋). codex 에 보내기 전에 python 으로 다시 세어 열넷으로 고쳤습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 옛 줄 다섯(291·2314·2315·3488·3676)이 전부; 머리 설명·상수·`precheck_953` 은 더하기 | §950 diff(`stage_sparc.py.before950` 대 지금) 출력, `stage_sparc.py` 189·1906·3346 줄 열람 | ✅ 채택: 953.2 의 3(머리 설명) |
| 2 | 옛 시험 `v <= 950` 셈(51)은 그대로, 새 시험 하나로 77 | `test_stage_sparc.py` 3334·3335·3338·3360 줄 열람 | ✅ 채택: 953.2 의 3 |
| 3 | 895 / `replaced` 73 / `added` 13, 관문 67(`sparc950`) | `stage_sparc.py` 2291·2302 줄(바탕에 있는 경로는 `replaced`), `_facts.out`(바탕 72·13, 관문 66) | ✅ 채택(실제 셈은 만든 뒤 확인) |
| 4 | 484/243, `S4_011` 충돌 없음; §950 도구의 고정 가정을 바꿔야 함 | `m4_sparc_md4adopt.py` 20·77·84·89·94·204·208·222 줄 열람 | ✅ 채택(내 오류 1): 953.2 의 5 |
| 5 | 주석 고침은 2·44 줄만, 코드 같음 판정이 D267 과 맞음; 파일째 같음은 미확인 | 1 의 단정(만들 때 python), `DECISIONS.md` D267 행 | ✅ 채택 |
| 6 | stab 은 `stab_list` 로 차례대로; `obj_view(...)[1]`·`debug_only_nso` 쓰지 않음 | `m4_sparc_ckd.py` 81 줄, `m4_sparc_ckp.py` 51·55 줄 열람 | ✅ 채택(내 오류 3): 953.2 의 7 |
| 7 | 회귀 93, 바꿀 곳 셋(60·68·79 줄) | `scratch/p950/regress.py` 1–28·60·68·79 줄 열람 | ✅ 채택: 953.2 의 8 |
| 8 | 앞 검증기 예측 `FAILURES 7 / 8` | `verify952_body.py` 의 `07 and tools` 검사(덮어쓰기 없음·10_tools 목록·`stage_sparc.py` SHA)를 §952 에서 쓴 글로 확인; 다른 검사는 얼린 run·스테이지·객체·옛 기록·계획 접두 | ✅ 채택 |
| 9 | PROVENANCE 는 `authored`, x86 글의 유래를 옮기지 말 것; README 토큰 열넷 한 번씩 | PROVENANCE 07 본 in_cksum 행(x86 어셈블러 꼴, Darwin 구조 참고)과 §950 행 열람; python 토큰 셈 14 × 1 | ✅ 채택 |
| 10 | §952 도구의 `base_check` 등은 받아들인 뒤 부르지 말 것 | `m4_sparc_ckp.py:70` 열람 | ✅ 채택(내 오류 2): 953.2 의 7 |
| 11 | `write950.py` 의 쓰기 차례를 베끼지 말 것 | `scratch/p950/write950.py` 19–26 줄(보존본·덮어쓰기가 53·70 줄 단정보다 먼저) 열람 | ✅ 채택: 953.2 의 2 |

### 953.5 결과(2026-11-27; 기록 `09_validation/reconstruction/m4-sparc-ck-adopt-20261127.json`, SHA c19fefee; `verify953` ALL OK 13 / 13)
내 오류(먼저): 계획 단계의 오류는 953.4 에 적었습니다. 코딩 중 오류는 둘이었고, 둘 다 쓰기 전에 단정이 멈췄습니다. (1) 실행 스크립트의 남은 `m3p950` 수를 짐작해 10 으로 단정했습니다. 실제는 새 머리 줄의 "242 m3p950-cc objects" 까지 11 이었고, 전체 바꾸기였다면 머리 줄의 정당한 참조까지 바꿀 뻔했습니다. 줄마다 찍어 확인한 뒤, 머리 줄을 뺀 몸통만 바꿨습니다. (2) 관문 디렉터리를 셀 때 셸 `wc -l` 을 썼습니다(셈에는 쓰지 않음).
- **07**: 같은 경로 SPARC 덮어쓰기 `07_kernel/v183.34/sparc/src/machdep/i386/in_cksum.c` = `scratch/p953/in_cksum.c`(5e47fd3c, 81 줄). v10 과 2·44 줄만 다르고 둘 다 주석 안입니다. PROVENANCE 1349 → 1350(`authored`), MODIFICATIONS 884 → 885, README 46 행 끝 한 문장.
- **`stage_sparc.py`** 3693 → 3716 줄(더함 28, 바뀐 옛 줄 다섯: 291·2314·2315·3488·3676), `SPARC_C` 52, `precheck_953`. 시험 77 OK.
- **스테이지** `m3p953-stage`(895, `replaced` 73·`added` 13, 사전 검사 2/2), **관문** 67(새 `sparc950`, 모두 참).
- **run** `m3p953-cc`(RUN 484·EXPECT 243): 상태 484 줄 모두 0, 지문 앞 = 뒤 = §952 뒤.
- **반영 비교**(새 도구 `m4_sparc_ckadopt.py`, 시험 3 OK; 두 번 같음): 받아들임 열쇠 열하나 모두 참. 242 객체가 `m3p950-cc` 와 파일째 같고 로그도 같음. in_cksum 은 §949 판정으로 supported. §952 탐침 객체와 코드·차례대로 맞댄 stab·파일이 모두 같습니다(주석만 줄 안에서 바뀌어 객체가 그대로). 로그는 §952 와 같고 stderr 는 빈 것. **SPARC M4 장부 322 → 323**(`_in_cksum`).
- **회귀** 93 건 모두 OK(2 분 8 초; 도구 칸 차이는 `stage_sparc.py` 만). **독립 검증** `scratch/p953/verify953.py`(SHA `0258406f`) ALL OK 13 / 13. 앞 검증기(D246)는 verify952 본문이 예측대로 `07 and tools` 만 FAIL 로 바뀌어 `FAILURES 7 / 8`.
- **한계**: SPARC 컴파일만입니다. i386 경로에 SPARC 글이 놓인 같은 경로 덮어쓰기입니다. §947 의 작은 키 C 일곱 단위(checksum_16·kern_machdep·vm_machdep·in_cksum·ufs_machdep·mem·cons)가 이로써 모두 받아들여졌습니다.
- **다음**: 사용자 결정 D268 로 여쭙니다.

## 954. M4-SPARC-24 — D268 M4-c 남은 단위 범위 조사(코딩 전 계획, 2026-11-27; 분석만, 07 불변, 실기 run 없음)

### 954.1 사실(python; `scratch/p954/_explore.out`)
- **§944 기록** `09_validation/reconstruction/m4-sparc-midscope-944-20261126.json`: M4-c 키 있는 행 64(36,084 B), 키 없는 행 50(124,052 B), 작은 어셈블리 조각 둘(`M4-c3 ev_lock` 60 B·3 이름, 따로 `asm_evlock` 구역; `M4-c3 zs candidate` 160 B·5 이름, 키 없는 행 sparc-362(4,672 B) 안에 있어 따로 더하지 않음). 키 있음의 정의는 `scratch/p944/scope944.py:174`(`parts == ['M4_C']`, 키가 `None`·`unmapped` 아님).
- **받아들인 것**: 키 있는 행 7(2,560 B; checksum_16·in_cksum·kern_machdep·vm_machdep·ufs_machdep·cons·mem)과 어셈블리 덩어리(§946). 일부만 받아들인 행은 없습니다.
- **남은 키 있는 행** 57(33,524 B), 07 대응 키 32 개. 키 있는 행의 항목 200 가운데 28 은 이름이 없습니다(FBConsole 행은 22 가운데 21; `scratch/p954/_codex_check.out`). 가장 작은 것은 `machdep/i386/machdep.c`·`machdep/i386/intr.c`(각 20 B), 가장 큰 것은 `machdep/<arch>/pmap.c` 10 행(8,180 B)입니다.
- **07 x86 객체**: G1X 명령 `08_build/runs/tools/m3p809-g1x.cmd`(plan 394 의 G1 재빌드, 312 컴파일)의 run 디렉터리는 없습니다. 같은 꼴의 run(`s6l*-g1a`, `out/` 있음) 24 개가 남아 있습니다(23 개는 312 컴파일, `s6l0-g1a` 는 300). **07 m68k 객체**: `08_build/runs/m7p787-cc1/out`(296 객체; §787 의 바이트째 같은 m68k 재빌드).
- **앞 검증기 기준점**(D246): `verify953` 본문 `scratch/p954/verify953-body-pre954.out`(09eff01a, ALL OK 12 / 12).

### 954.2 방법(조사 스크립트 `scratch/p954/scope954.py`; 새 도구 없음, 07·10_tools 불변)
1. **입력 고정**: §944 기록(SHA), 원본 SPARC 상(`P.IMG_SHA`), x86 객체 run 하나, m68k 객체 run 하나.
   - x86 run 은 `s6l*-g1a` 가운데, 남은 행의 대응 x86 파일마다 다음 넷이 맞는 것을 고릅니다. (i) `input.expected` 의 파일 SHA 가 지금 07 파일(덮어쓰기 먼저)과 같음, (ii) 그 파일의 컴파일 줄이 있음(`-c` → `-o` 로 객체 이름을 얻음; 바탕이름이나 키로 짐작하지 않음), (iii) 상태 0, (iv) 객체가 `output.manifest` 의 해시와 같음. 여럿이면 REGISTRY 차례로 가장 늦은 것을 씁니다. 머리 파일·깃발·도구가 지금과 같은지는 이 비교로 확인되지 않으므로 "소스 글이 같음" 까지만 적습니다.
   - m68k 는 `m7p787-cc1` 의 입력이 지금 07 m68k 파일과 같은지 봅니다.
   - 다른 파일이 있으면 그 파일의 기호는 "확인 안 됨" 으로 둡니다.
2. **행 표**: 남은 키 있는 행 57 마다 행 번호·키·자리·바이트·항목 수·원본 이름(§944 `entries` 의 `names`)·07 대응 파일.
3. **파일 표**(남은 행의 07 대응 파일과 아키텍처(x86·m68k)마다 따로; 둘을 합쳐 보지 않음):
   - x86·m68k 객체가 정의한 텍스트 기호(외부·내부, stab 제외; 객체는 `macho_obj` 로 읽음).
   - 그 이름들이 원본 SPARC 에 있는지, 있다면 어느 구역인지. 원본 이름 찾기는 `__TEXT,__text` 의 stab 아닌 정의를 이름마다 전부 모은 표로 합니다(`OrigImg.single` 은 없음과 여럿을 함께 None 으로 돌려주므로 쓰지 않음; 같은 이름 여럿은 모두 둠). 구역은 주소로 먼저 정합니다. §944 범위 밖이면 "M4-c 밖" 이고, 안이면 항목(`entries`)을 찾아 `owner` → 행으로 잇습니다. 다음으로 받아들인 구간(§946 덩어리, §948·§950·§953 단위; 그 기록 SHA 를 고정)을 먼저 봅니다. 나머지는 남은 키 있는 M4_C, 키 없는 M4_C, `asm_evlock`, M6, ambiguous 로 나누고, zs 후보는 꼬리표로 붙입니다.
   - 반대로, 남은 행의 원본 이름 가운데 x86·m68k 객체가 정의하지 않는 이름도 셉니다.
   - 이름만으로는 닫힘을 말하지 않습니다(이름 없는 항목이 있음). 파일·아키텍처마다 결과 셋을 따로 적습니다. (a) 이름 들어맞음: 객체의 텍스트 정의 가운데 원본 이름과 같은 것이 남은 키 있는 행의 어느 항목에 드는지. (b) 설명되지 않는 것: 대상 행의 이름 없는 항목, 객체에 없는 대상 이름, 원본에서 하나로 정해지지 않는 객체 정의(같은 이름 여럿 또는 없음). (c) 객체 통째 탐침 적격: 대상 행이 한 키의 행들이고, 대상 행의 모든 항목이 이름이 있으며 객체 정의와 하나씩 맞고, 객체의 다른 텍스트 정의가 원본에 없거나 이미 다른 곳에 정해져 있음. 셈은 python 으로 합니다. 원본에 이름이 없다는 것은 아키텍처 전용이라는 증거가 아닙니다(이름 없는 몸일 수 있음). 다른 객체의 같은 이름 static 은 같은 함수라는 증거가 아닙니다. 이런 것은 "정해지지 않음" 으로 남깁니다. 다른 구역(받아들인 곳 포함)에 있는 정의는 파일 범위 충돌로 그 상태와 함께 적습니다.
4. **M4-c3 조각**: ev_lock·zs 후보의 이름·바이트·자리, 07 에서 같은 이름이 정의된 곳. 찾기는 `.c`·`.s` 뿐 아니라 몸을 담은 머리 파일도 넣습니다(x86 `EventShmemLock.s` 는 `nextdev_private/bsd/dev/i386/EventShmemLock.h` 를 들여옴). 찾은 글 위치는 사실로만 적고, 같은 함수인지는 정하지 않습니다.
5. **키 없는 행**: 수·바이트·가장 큰 것 다섯만 적습니다(M4-c4 뒤쪽으로 미룸).
6. **제안**(사실에서만): (가) M4-c3 조각, (나) 닫힌 작은 파일 묶음(§947 꼴: 07 x86·m68k 파일을 SPARC 로 그대로 컴파일해 맞대는 탐침), (다) 큰 파일 하나씩. 바이트·이름 수·닫힘 여부를 표로 보여 사용자 결정 D269 로 여쭙니다.
7. **기록** `09_validation/reconstruction/m4-sparc-m4cscope-954-20261127.json`(두 번 같음), **독립 검증** `scratch/p954/verify954.py`(§944 기록 다시 읽기, 원본 기호, 객체 기호를 따로 읽어 같은 표를 얻음). 앞 검증기는 D246 대로 verify953 본문만. 예측: 07·10_tools 를 바꾸지 않고, 계획 문서는 바뀌어도 검사가 요구하는 접두는 그대로이므로 **ALL OK 12 / 12**. 같은 줄이 바뀌면 그 까닭을 적습니다. §944 의 한계(다음 항목까지의 구간은 덮음이나 원본 객체 경계의 증거가 아님)는 기록에 그대로 옮깁니다.

### 954.3 하지 않는 것
- 실기 run, 07·`stage_sparc.py`·10_tools 변경, 받아들임, 커밋.

### 954.4 교차검토(codex, 코딩 전, 2026-11-27; gpt-6.1-sol, 읽기 전용) 판정
codex 의 주장을 python 으로 다시 셈하고 인용 줄을 열었습니다(`scratch/p954/_codex_check.out`). 내 오류부터 적습니다.

내 오류: (1) 남은 `s6l*-g1a` run 을 모두 312 컴파일이라고 적었습니다. 23 개만 312 이고 `s6l0-g1a` 는 300 입니다. 앞서 마지막 8 개만 출력해 본 것을 넓혀 적었습니다. (2) "닫힌 파일" 을 이름만으로 정의했습니다. 키 있는 행 항목 200 가운데 28 이 이름이 없어 이 정의로는 닫힘을 말할 수 없습니다. (3) zs 후보가 키 없는 행 안에 든다는 것, `asm_evlock` 구역, 원본 이름의 여럿·없음 구분을 놓쳤습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 954.1 의 셈(64/36,084, 7/2,560, 57/33,524, 32, 50/124,052)과 조각 구간 맞음 | `_explore.out`(내 python), §944 기록 `summary.units` | ✅ 채택 |
| 2 | zs 후보는 키 없는 행 안 → 따로 더하지 말 것; ev_lock 은 `asm_evlock` | python: 0xf00bb4d0 을 담은 행 = sparc-362(unmapped, `M4_C`, 4,672 B) | ✅ 채택: 954.1, 954.2 의 3 |
| 3 | `s6l0-g1a` 는 300 컴파일 | python: 24 run 가운데 23 개 312, `s6l0-g1a` 300 | ✅ 채택(내 오류 1): 954.1 |
| 4 | 객체 이름은 컴파일 줄에서 얻고, 상태·목록 해시도 확인; 소스 SHA 같음은 머리 파일·깃발 같음까지는 말하지 않음 | `s6ln-g1a`·`m7p787-cc1` 의 `run.cmd` 첫 컴파일 줄과 `input.expected` 의 trap.c·pmap.c SHA 를 python 으로 07 과 맞댐(같음) | ✅ 채택: 954.2 의 1 |
| 5 | 이름 없는 항목 때문에 이름만으로 닫힘을 말할 수 없음 → 결과 셋(들어맞음·설명 안 됨·통째 적격), 아키텍처마다 따로 | python: FBConsole 행 22 항목 가운데 21 이름 없음, 키 있는 행 전체 200 가운데 28 | ✅ 채택(내 오류 2): 954.2 의 3 |
| 6 | `OrigImg.single` 은 없음·여럿 모두 None → 이름마다 전부 모은 표 | `m5_sparc_probe.py` 의 `single` 세 줄 열람 | ✅ 채택(내 오류 3): 954.2 의 3 |
| 7 | 구역은 주소 → 항목 → `owner` → 행; 받아들인 구간은 그 기록으로 | §944 기록의 `entries[].owner`·`rows[].id` 구조(앞서 python 으로 읽음) | ✅ 채택: 954.2 의 3 |
| 8 | 어셈블리 찾기에 머리 파일 넣기(EventShmemLock.h) | `EventShmemLock.s` 의 `#import <bsd/dev/i386/EventShmemLock.h>`, 그 `.h` 있음 | ✅ 채택: 954.2 의 4 |
| 9 | 앞 검증기 예측 12 / 12; 계획은 바뀌어도 접두는 그대로 | `verify953` 본문 `documents` 검사가 `pl.startswith(bk + dr)`(§953 에서 내가 쓴 글) | ✅ 채택: 954.2 의 7 글 고침 |
| 10 | §944 의 한계와 받아들인 기록 SHA 고정 | §944 기록 `limits`(앞서 열람) | ✅ 채택: 954.2 의 3·7 |

### 954.5 결과(2026-11-27; 기록 `09_validation/reconstruction/m4-sparc-m4cscope-954-20261127.json`, SHA b6efafd6; `verify954` ALL OK 7 / 7)
내 오류(먼저): 계획 단계의 오류는 954.4 에 적었습니다. 코딩 중 오류는 넷이었습니다. 모두 결과에 들어가기 전에 바로잡았습니다.
1. 기록에 계획 번호·결정·스크립트 SHA 칸을 빠뜨렸습니다. 아무것도 기록을 가리키기 전에 스크립트를 고치고, 둔 기록과 scratch 출력을 지운 뒤 두 번 다시 만들었습니다(결과 같음).
2. 검증기의 Mach-O 읽기가 빅 엔디언만 받아 x86 객체에서 멈췄습니다. 두 엔디언을 읽는 자체 읽기를 더했습니다.
3. 검증기의 한 검사 설명이 그 검사가 보지 않는 것(git status)까지 말했습니다. 고치고 다시 돌렸습니다.
4. 쓸데없는 `grep -c` 를 다시 썼습니다(출력 버림).
- **남은 키 있는 행** 57(33,524 B), 키 32, 07 대응 파일 33(x86·m68k 따로). 모두 객체 run 이 정해졌습니다. x86 은 `s6ln-g1a`, m68k 는 `m7p787-cc1` 이고, 입력이 지금 07 글과 같고 컴파일 줄·상태 0·목록 해시가 맞습니다. 파일마다의 표는 `scratch/p954/_table.out` 에 있습니다.
- **객체 통째 탐침 적격**(대상 행이 한 키, 이어짐, 이름 없는 항목 없음, 객체의 텍스트 정의 = 대상 이름, 모두 원본에 하나씩) 다섯:
  - m68k `next_table.c`(24 B, 2 이름), `next_exception.c`(56 B, 1), `APM.c`(148 B, 9), `miniMonMachdep.c`(224 B, 6)
  - x86 `unix_startup.c`(1,484 B, 2)
  - 행 바이트 합 1,936 B. x86 `APM_i386.c`·`miniMonMachdep.c` 는 원본에 없는 정의가 하나·둘 더 있어 적격이 아닙니다.
- **이름 없는 항목만 걸리는 것**: x86 `ev.c`(472 B, 4 항목 중 1 이름 없음; 나머지 3 이름은 객체 정의와 같음), m68k `kdp_machdep.c`(1,212 B, 15 항목 중 2; 13 이름 같음).
- **큰 것**: `pmap.c`(x86 8,736 B·m68k 8,884 B; 두 키, 이어지지 않음), `FBConsole.c`(4,256 B, 22 항목 중 21 이름 없음), `trap.c`, `machdep.c` 등은 여러 키에 흩어지거나 원본에 없는 정의가 많습니다.
- **M4-c3 조각**: `ev_lock` 60 B(`_ev_lock`·`_ev_try_lock`·`_ev_unlock`). 07 에서 같은 이름은 x86 `nextdev_private/bsd/dev/i386/EventShmemLock.h` 25·46·63 줄에만 있습니다(x86 어셈블리이므로 SPARC 글로는 쓸 수 없음). `zs` 후보 160 B(5 이름)는 07 에서 같은 이름의 정의를 찾지 못했습니다(조사의 글꼴 찾기 기준).
- **키 없는 행** 50(124,052 B; 가장 큰 것 sparc-356 24,196 B·sparc-348 22,272 B): M4-c4 뒤쪽으로 미룹니다.
- **한계**: §944 의 다음 항목까지 구간은 덮음이나 원본 객체 경계의 증거가 아닙니다. 소스 글이 같음은 머리 파일·깃발까지 같다는 뜻이 아닙니다. 적격은 탐침을 고를 기준일 뿐 결과의 예측이 아닙니다.
- **독립 검증** `scratch/p954/verify954.py`(SHA `a945c02b`) ALL OK 7 / 7. 앞 검증기(D246)는 verify953 본문이 예측대로 바뀌지 않고 ALL OK 12 / 12.
- **다음**: 사용자 결정 D269 로 여쭙니다.
