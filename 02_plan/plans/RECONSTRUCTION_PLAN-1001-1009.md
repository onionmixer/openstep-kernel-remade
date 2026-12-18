# 커널 소스 복원 작업계획 — 보관 §1001–1009

`02_plan/RECONSTRUCTION_PLAN.md` 의 §1001–1009(SPARC M4 가운데 구간 M4-c 의 이어짐: 시계·복사 조각의 나눔 조사·탐침과 K2 꼴 `machine_clock.c`·`fault_copy.c` 반영(§1001–§1003, D339–D341), fillsysinfo·memerr·fpu 의 탐침과 FM_P 꼴 `fillsysinfo.c`·`fpu.c` 반영(§1004·§1005, D342·D343), 남은 M4 다시 셈(§1006, D344), pcb 의 탐침·RTL 진단과 `pcb.c` 반영(§1007–§1009, D345–D347))를 절 번호·내용 그대로 옮긴 보관본입니다(2026-12-18, D026 방식, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 본문은 `---` 아래부터입니다.

---

## 1001. M4-SPARC-71 — D339: 시계·복사 조각(행 sparc-272–281)의 나눔 조사(읽기 전용, 2026-12-11; 07 불변, 실기 run 없음; §983 꼴)

### 1001.1 사실(python; `scratch/p1001/facts1001.py` → `_facts.out`(항목마다 호출·자료 대상·명령 꼴, 밖에서 들어오는 호출, 자료 낱말), `facts1001b.py` → `_factsb.out`(`fillsysinfo.c` 묶음 앞뒤 자료 기호·글과 주인, bss 대상, `alu` 꼴 참조), `facts1001c.py` → `_factsc.out`(bss [0xf0131250, 0xf01314a0) 로 가는 모든 참조와 풀이), `facts1001d.py` → `_factsd.out`(텍스트 차례·주인, `_v_*` 낱말과 사용자, `__const` 대상), `facts1001e.py` → `_factse.out`(자료 낱말, 다시 기준 잡기를 한 번 따른 참조), 셈 `calc1001.py` → `_calc.out`; 주인 객체는 run `m3p1000-cc` 의 274 객체(EXPECT 줄) 기호로 셈)
- **조각**: §997 기록의 조각 0, 텍스트 [0xf0097744, 0xf0098e88) 5,956 B. §962 항목 40 개(크기 합 5,956 B, 이어져 있음, 모두 `save` 하나·`jmpl %i7+8` 과 `restore` 로 끝남; `_copywithin`·`_copyinmsg`·`_copyoutmsg` 셋은 값을 옮기는 `restore`)이고 이름 없는 항목은 셋(0xf0097ab4 176 B, 0xf00981d0 376 B, 0xf0098348 504 B)입니다. 앞은 받아들인 `_checksum_16`(§948), 뒤는 받아들인 `_in_cksum`(§953)입니다. M4 의 남은 텍스트 129,860 B(§997 의 134,336 B − §1000 의 4,476 B)의 4.6 % 입니다.
- **받아들인 이웃의 텍스트 차례**: `vol`(0xf00936ac) → `kdp`(0xf0094288) → `miniMonMachdep`(0xf00947cc) → `APM`(0xf00948ac) → `midasm`(0xf0094940) → `checksum_16`(0xf00976e4) → 이 조각 → `in_cksum`(0xf0098e88) → `intr_iom`(0xf0099020). `APM`·`midasm`·`checksum_16` 객체에는 `__data` 가 없습니다.
- **텍스트의 다섯 부분**(경계는 아래 자료·이름 단서로 나눈 것이며 원래 파일의 증명이 아님):

| 부분 | 텍스트 | 크기 | 항목 | 행 |
|---|---|---|---|---|
| 시계 | [0xf0097744, 0xf0097cdc) | 1,432 B | 15(이름 없음 1: 0xf0097ab4) | sparc-272–278 |
| 복사 | [0xf0097cdc, 0xf0098140) | 1,124 B | 9 | sparc-279–280 |
| fillsysinfo | [0xf0098140, 0xf0098a44) | 2,308 B | 8(이름 없음 2) | sparc-281 |
| memerr | [0xf0098a44, 0xf0098ab0) | 108 B | 2 | sparc-281 |
| fpu | [0xf0098ab0, 0xf0098e88) | 984 B | 6 | sparc-281 |

- **시계**(`_sparc_hardclock`·`_hardclock_init`·`_statclock_init`·`_us_spin`·`_us_spin_calibrate`·`_clock_timer_init`·`_clock_value`·`_set_clock`·`_clock_attributes`·`_timer_attributes`·`_set_timer_expire_func`·`_set_timer`·이름 없음·`_event_set_ts`·`_event_get`):
  - 07 x86 `07_kernel/src/machdep/i386/machine_clock.c` 의 정의 15 개 가운데 11 개가 이름이 같고 차례도 같습니다(x86: `system_timer_dispatch`, `hardclock_init`, `statclock_init`, `machine_hardclock`, `us_spin_calibrate`, `clock_timer_constant`, `clock_timer_init`, `clock_value`, `set_clock`, `clock_attributes`, `timer_attributes`, `set_timer_expire_func`, `set_timer`, `system_time_stamp`, `event_get`). m68k `machine_clock.c` 와는 9 개가 같습니다. `_us_spin` 의 §962 키는 x86 `machdep.c` 이지만 SPARC 에서는 시계 함수들 사이에 있습니다.
  - `__bss`: 쓰는 자리는 0xf0131468(8 B, `ldd`/`std`), 0xf0131478(8 B), 0xf0131480(8 B; +4 를 `ld`), 0xf0131488(8 B), 0xf0131490(4 B), 0xf0131494(4 B)이고 이름 기호는 없습니다. 쓰는 자리는 40 B 이고, 그 둘레 [0xf0131468, 0xf0131498) 48 B 는 §994 kdp 의 추론 구간 [0xf0131268, 0xf0131468) 의 끝과 §964 `machdep` 의 추론 구간 시작 0xf0131498 사이입니다. 가운데 0xf0131470–0xf0131478 의 8 B 는 쓰는 자리가 없어, 시계 객체의 쓰지 않는 변수인지, 맞춤 틈인지, 다른 객체의 것인지 열려 있습니다.
  - 첫 훑기가 낸 0xf0131404(kdp 구간 안)는 잘못 읽은 것입니다: 이름 없는 0xf0097ab4·`_event_set_ts`·`_event_get` 은 `or %o1,128,%o1` 로 기준을 0xf0131480 으로 바꾼 뒤 `ld [%o1+4]` 를 하므로 실제 주소는 0xf0131484 입니다(`_factsc.out` 풀이). 그래서 §994 의 bss 추론과 부딪히지 않습니다.
  - `__const`: `_clock_attributes`(둘)·`_timer_attributes`(하나)가 [0xf00f4fc8, 0xf00f4ff8) 의 16 B 셋(`ffffffff ffffffff 00000000 00989680`, `… 3b9aca00`, `… 00989680`)을 씁니다. 앞은 §994 kdp 의 `__const` [0xf00f4e68, 0xf00f4fc8)(352 B) 끝, 뒤는 `_NSPanel`(0xf00f4ff8) 입니다. 세 값의 시작은 모두 8 B 맞춤이고 16 B 맞춤은 아닙니다(주소 % 16 = 8). 쓰는 함수가 시계 함수라는 것이지 주인이 증명된 것은 아닙니다. 그 사이 텍스트 차례의 객체(`miniMonMachdep`·`APM`·`midasm`·`checksum_16`)에는 `__const` 가 없습니다.
  - `__data`: 자기 자료를 쓰는 자리는 없습니다. `_tick`·`_time`(받아들인 `mach_clock.o` 가 정의)만 씁니다.
- **복사**(`_lbcopytoz`·`_copyinstr`·`_copywithin`·`_copystr`·`_copyoutstr`·`_copyin`·`_copyinmsg`·`_copyout`·`_copyoutmsg`):
  - 참조 Darwin 0.1 `kernel/machdep/ppc/fault_copy.c` 에 아홉 이름이 모두 정의되어 있습니다(그 파일의 차례는 `…copyin`, `copyout`, `copyinmsg`, `copyoutmsg` 로 SPARC 의 `copyin`, `copyinmsg`, `copyout`, `copyoutmsg` 와 한 곳이 다름; 그 파일에는 `safe_bcopy`·`safe_bzero`·`copy_for_kdp*` 도 있음). 07 x86 `07_kernel/src/machdep/i386/fault_copy.c` 에도 `lbcopytoz` 를 뺀 여덟 이름이 정의되어 있습니다(283–480 줄, `int copyin(` 꼴). 두 글 모두 내용은 아직 보지 않았습니다(이름만 셈).
  - 자기 `__data`·`__bss`·`__const` 를 쓰는 자리는 없습니다. `_page_size`(받아들인 `vm_resident.o`), 공통 `_active_threads` 를 씁니다. 직접 호출 자리는 조각 밖에서 `_copyin` 56·`_copyout` 70 곳이고, 조각 안의 `_copyinmsg`·`_copyoutmsg` 에서 하나씩 더 있습니다(호출 자리 수이며 부르는 함수 수가 아님).
- **fillsysinfo·memerr·fpu**:
  - `__data` 의 SCCS 글 `@(#)fillsysinfo.c 1.60 94/01/03 SMI`(0xf0112910, §962 묶음 3)이 시작이고, 묶음 3 의 텍스트 구간 시작이 `_map_wellknown_devices`(0xf0098140) 입니다(§962 의 텍스트 구간은 그 묶음 자료를 쓰는 항목의 둘레이므로 객체 경계의 증명은 아님).
  - 자료 차례: SCCS 글 → `_sbus_numslots`·`_sbus_basepage`·`_sbus_slotsize`·`_mach_info`·`_iommu_info`·`_mmc_info`·`_mod_info`·`_sysname`·`_modname`·`_mcname`·`_obpctx`·`_obp_mailbox`·`_debug_fillsysinfo`·`_psname`…`_pscpu`(이름 글 배열) → 함수 본문 글(`required device %s not mapped\n` 등) → 장치 설명 표 [0xf01133f8, 0xf0113470)(20 B 여섯: `memory-controller`·`eccmemctl`·`parmemctl`·`iommu`·`cpu`·`processor`; `_fill_node` 가 80 B·40 B 두 표로 씀) → `_report_ce`(1)·`_efervalue`(0x101)(0xf0113470; `_sun4m_memerr_init` 가 씀) → `_fp_ctxp`(0xf0113478; fpu 함수들이 씀) → 글 `Can't allocate FPU context structure!`(`_fpu_ctxalloc`)·`fp_traps: bad ftt`(`_fp_traps` 가 분기 지연 칸의 `sethi` 와 `_panic` 호출 지연 칸의 `or` 로 만듦; 흐름을 보지 않는 훑기는 놓침)·`fp_disabled: no FPU but EF bit set`(`_fp_is_disabled`) → 0 채움 → 0xf01134e8 `in_cksum.c` SCCS 글(받아들인 `in_cksum` 의 자료).
  - 셈: fillsysinfo 자료 [0xf0112910, 0xf0113470) 2,912 B, memerr 자료 8 B, fpu 자료 [0xf0113478, 0xf01134e8) 112 B(글 끝 0xf01134e3 뒤 0 채움 포함). `__bss` 는 쓰지 않습니다. `__common` 은 `_hostid`(밖 `_gethostid`·`_sethostid` 도 씀)·`_utimersp`(밖 `_setcpudelay`)·`_fptraprp`(밖 `_syncfpu`)·`_active_threads` 등입니다.
  - 밖 자료: `_small_4m`(묶음 6 `mb_machdep.c`, 이름 없음 0xf0098348 이 읽음)·`_beval`(묶음 8 `trap.c`, `_fp_traps` 가 읽음)은 받아들이지 않은 다른 객체의 자료입니다.
  - `__data` 의 `_v_memerr_init`·`_v_ebe_handler` 가 `_sun4m_memerr_init`·`_sun4m_ebe_handler` 를 가리킵니다(이 조각을 가리키는 자료 낱말은 이 둘뿐).
- **주인을 정할 수 없는 자료 [0xf01128b1, 0xf0112910)(95 B)**: 받아들인 `miniMonMachdep` 의 자료(0xf01128a0, 17 B) 끝과 `fillsysinfo.c` SCCS 글 사이입니다. 0 23 B 뒤 `_fpu_exists`(0xf01128c8, 값 1; +4 는 0)·`_fpu_version`(0xffffffff)·`_v_get_sysctl`…`_v_init_all_fsr`(14 낱말, `midasm` 의 `_sun4m_*` 어셈블리 함수와 이 조각의 둘, `_sun4m_l15_async_fault` 를 가리킴)·0 4 B 입니다. `_fpu_exists` 는 이 조각의 fpu 함수 셋과 밖의 `_fp_disabled`·`_fpu_probe` 가 씁니다. `_v_*` 는 대개 같은 이름에서 `v_` 를 뺀 밖의 함수가 읽지만, `_set_diagmesg`(0xf00970f8 `ld [%o5+224]`)는 `_v_get_diagmesg` 를 읽고 `_v_set_diagmesg` 를 읽는 곳은 찾지 못했으며, `_p4m35_sys_setfunc`·`_p4m50_sys_setfunc`·`_p4m690_sys_setfunc` 가 `_v_get_sysctl` 의 주소를 만듭니다. 0 23 B 가운데 7 B 는 8 B 맞춤의 틈일 수 있어(다음 8 B 자리 0xf01128b8), 객체가 가진 자료는 88 B 이하입니다. 링크 차례가 텍스트 차례와 같다면 시계·복사·fillsysinfo(SCCS 글 앞에 정의)가 후보입니다. 다만 이것이 전부는 아닙니다: 텍스트 없는 자료만의 객체, 받아들인 `APM`·`midasm`·`checksum_16` 이 원본에서 쓰지 않는 전역 자료를 가졌을 가능성(받아들인 객체의 비교는 그런 자료를 보지 못함)도 남습니다. 바이트로는 정할 수 없습니다.
- **잡음과 훑기의 한계**: `alu` 꼴(비교·자리옮김) 참조 40 개(`_factsb.out` 끝; `subcc` 33·`srl` 3·`andcc` 2·`sll` 2)는 모두 그 사이에 레지스터가 다시 쓰인 자리라, 훑기가 낸 대상 주소는 거짓입니다(그 피연산자가 다른 포인터일 수는 있음). 이름이 `_panel_req_port+…`·`_mod_info+412`·`_cnt+64` 따위로 나오는 것이 이것입니다. 훑기는 흐름을 보지 않고 낡은 레지스터 값을 주소·메모리 꼴에도 그대로 쓰므로(0xf0131404, `fp_traps: bad ftt` 가 그 예), 이 절의 "찾지 못함" 은 훑기 결과이고 없다는 증명이 아닙니다.

### 1001.2 나눔 판단(단서; 원래 파일의 증명이 아님)과 다음 제안
- **경계**: 시계|복사 경계(0xf0097cdc)는 x86 `machine_clock.c`·x86/Darwin ppc `fault_copy.c` 의 이름 묶음과 맞고, 복사|fillsysinfo 경계(0xf0098140)는 §962 의 SCCS 묶음 3 텍스트 둘레의 시작과 맞습니다(둘 다 단서). fillsysinfo·memerr·fpu 는 자료 차례(fillsysinfo 자료 → `_report_ce`·`_efervalue` → `_fp_ctxp`·FPU 글)로 보아 이 차례의 한 파일이거나 여러 파일로 나뉜 것이며, 더 잘게 나뉘거나 자료만의 단위가 따로 있을 수도 있습니다. 초기값 있는 변수를 파일 가운데에 두면 한 파일로도 이 배치가 나올 수 있다는 것은 §998 에서 본 꼴에 기댄 가설이고, 이 조각에서 GCC 2.7.2.1 탐침으로 확인한 것은 아닙니다(글·채움 자리 포함). 바이트로는 가를 수 없습니다(§995·§999 와 같은 사정).
- **열린 것**: 주인을 정할 수 없는 자료 95 B. fillsysinfo 쪽을 탐침할 때 이 자료를 어느 단위에 둘지 꼴을 나누어 보아야 합니다(시계·복사 탐침은 텍스트·`__const`·`__bss` 를 맞추는 시험으로 이 자료를 넣지 않습니다. 두 객체 모두 자기 자료를 쓰는 자리가 없지만, 쓰지 않는 자료를 가졌을 가능성은 탐침이 가리지 못하므로, 탐침이 맞아도 이 자료의 주인은 열린 채로 둡니다).
- **제안(사용자 결정)**: 시계와 복사를 두 단위(가칭 `machdep/sparc/machine_clock.c`·`machdep/sparc/fault_copy.c`)로 한 run 에서 바이트 탐침하는 것을 권합니다.
  - 시계: 원본 바이트에서 C 글을 씁니다(D024·D237). 07 x86 `machine_clock.c` 의 꼴을 참고 후보로 볼 수 있습니다(받아들임은 바이트로만). 지지 조건은 텍스트·`__const` 48 B 가 같고(8 B 맞춤), `__bss` 는 [0xf0131468, 0xf0131498) 안에 놓이며 §963 의 `__bss` 판정(text·data 지지, bss 추론)을 따릅니다. 쓰지 않는 8 B(0xf0131470)를 시계 객체에 둘지는 꼴을 나누어 봅니다.
  - 복사: Darwin 0.1 ppc `fault_copy.c` 와 07 x86 `fault_copy.c`(여덟 이름)는 후보 글입니다(AGENTS: 후보이지 사실이 아님). 그 글을 쓰면 §994 kdp 처럼 APSL 고지와 출처 기록이 필요합니다(이 조사에서는 이름만 보았음). 자기 자료를 쓰지 않으므로 지지 조건은 텍스트가 같고 설명되지 않는 자료·bss 가 없는 것입니다.
  - fillsysinfo·memerr·fpu(3,400 B, 자료 3,032 B + 열린 95 B)는 그 뒤 단위로 남깁니다.

### 1001.3 하지 않는 것
- 07·`stage_sparc.py`·도구·앞 기록은 바꾸지 않고, 실기 run 도 하지 않습니다(D339: 읽기 전용).
- SunOS 등 밖의 글은 보지 않습니다(D237). Darwin 0.1 ppc `fault_copy.c`·07 x86 `machine_clock.c` 는 이름 차례만 보았고, 글 내용의 채택은 탐침 절에서 바이트로만 정합니다.
- `alu` 꼴 잡음과 `__common` 의 `+N` 이름은 하나하나 풀지 않습니다(위에서 풀이로 본 것: 0xf0131404 → 0xf0131484, `fp_traps: bad ftt`).

### 1001.4 교차검토(codex, 1001.1–1001.3 코딩 전, 2026-12-11; gpt-6.1-sol, 읽기 전용) 판정
codex 주장 34 개를 원본 바이트·python·파일로 하나씩 다시 보았습니다(`scratch/p1001/check1001codex.py` → `_check1001codex.out`, `verify1001.py`). 틀린 주장은 없었습니다. 제 오류 셋(객체 수, x86 `fault_copy.c` 이름, 다시 기준 잡기를 하는 함수)과 과한 표현 여럿을 고쳤습니다.
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. 객체 수는 270 이 아니라 274 | `m3p1000-cc.cmd` 의 EXPECT 줄 python 셈 274, 겹침 없음 | ✅ 채택(내 오류): 1001.1 고침 |
| 2. x86 `fault_copy.c` 에 복사 이름 여덟이 있음(`lbcopytoz` 만 없음) | `_check1001codex.out` 2: 283·324·332·378·419·428·452·480 줄 `int name(`; 내 정규식은 줄 머리 이름만 봄 | ✅ 채택(내 오류; 같은 정규식을 쓴 첫 검증기 검사도 틀림): 1001.1·1001.2 와 검증기 고침 |
| 3. 0xf0131484 를 `ld` 하는 곳은 `_set_timer` 가 아니라 이름 없는 0xf0097ab4·`_event_set_ts`·`_event_get` | 0xf0097b30·0xf0097be0·0xf0097ca4 풀이, `_set_timer` 는 [0xf0097a7c, 0xf0097ab4) | ✅ 채택(내 오류: `_factsc.out` 의 가까운 기호 `_set_timer+56` 을 그대로 씀): 1001.1 고침 |
| 4. `_v_*` 를 "같은 이름 함수가 씀" 은 예외가 있음(`_set_diagmesg` 가 `_v_get_diagmesg` 를 읽음, `_p4m*_sys_setfunc` 가 주소를 만듦) | 0xf00970f4 `sethi %hi(0xf0112800)` + 0xf00970f8 `ld [%o5+224]` = 0xf01128e0; `_factsd.out` 3 | ✅ 채택: 1001.1 고침 |
| 5. `alu` 꼴은 41 이 아니라 40(`subcc` 33·`srl` 3·`andcc` 2·`sll` 2), "주소 아님" 이 아니라 "훑기 대상이 거짓" | `_check1001codex.out` 5 | ✅ 채택: 1001.1 고침 |
| 6. `_copyin`/`_copyout` 56/70 은 조각 밖 호출 자리이고 조각 안 1·1 이 더 있음 | 텍스트 전체 `call` python 셈 | ✅ 채택: 범위·"자리" 를 밝힘 |
| 7. `facts1001c.py` 가 끝에서 실패(옛 객체 이름 V994) | 첫 실행 exit 1(옛 출력 `_factsc.v1-kdp-name-error.out`) | ✅ 채택(내 오류): V1000 으로 고쳐 다시 돌림(exit 0; kdp `__bss` 512 B 는 `_rdpPrintfBuf.24` 하나) |
| 8–14·16·18·19·22·25–27·29·30. 항목·나눔·셈·이웃 차례·이름 비교·bss 사용 자리·`__const` 값·자료 간격·FPU 글·`_fp_traps` 의 글 만들기·자료 낱말 둘 | `verify1001.py` # 1–# 7 | ✅ 사실 |
| 15. bss 는 쓰는 40 B + 쓰지 않는 8 B, 8 B 의 주인은 열림 | 사용 자리 열둘·다시 기준 셋의 너비 python | ✅ 채택: 1001.1·1001.2 고침 |
| 17. `__const` 세 값은 8 B 맞춤(16 B 아님), 쓰는 함수 ≠ 주인 | python: 주소 % 16 = 8 | ✅ 채택: 1001.1·1001.2 에 보탬 |
| 20·21. 95 B 는 둘레이고 7 B 는 맞춤 틈일 수 있음(88 B), 주인 후보는 다 들지 못함(자료만의 객체, 받아들인 객체의 쓰지 않는 전역) | `_calc.out`; 받아들인 객체 비교가 쓰지 않는 원본 전역을 보지 못함은 L1 비교의 꼴(객체 쪽 절만 맞대어 봄) | ✅ 채택: 1001.1 고침 |
| 23. §962 묶음 3 의 텍스트 구간은 둘레이지 객체 경계가 아님 | §962 기록 `sccs_groups` 3 의 `text` 는 [0xf0098140, 0xf00b15bc) 103,548 B | ✅ 채택: 1001.1·1001.2 고침 |
| 24. "메모리 제어기 표" 는 장치 설명 20 B 여섯(80 B·40 B 두 표) | `_check1001codex.out` 24 | ✅ 채택: 1001.1 고침 |
| 28. 2,912/8/112 B, 3,032 B·3,400 B 셈 | `_calc.out` | ✅ 사실 |
| 31. 한·둘·셋 파일 말고 더 잘게 나뉠 수도 있음 | 판단형 | ✅ 채택: 1001.2 고침 |
| 32. "GCC 2.7 은 초기값 변수를 정의 자리에서 냄" 은 이 조각에서 탐침하지 않은 가설 | §998.1 은 배치에서 읽은 꼴이고 탐침이 아님 | ✅ 채택: 1001.2 를 가설로 고침 |
| 33. 탐침에서 자료를 빼면 "주인" 은 정하지 못함, "설명되지 않는 자료" 로 | 판단형 | ✅ 채택: 1001.2 고침 |
| 34. 훑기는 주소·메모리 꼴에도 낡은 레지스터를 씀, "찾지 못함" 은 증명 아님 | 0xf0131404 과 `fp_traps: bad ftt` 가 그 예 | ✅ 채택: 1001.1 잡음 항목 고침 |

### 1001.5 결과(2026-12-11; 07 불변, 실기 run 없음)
- **내 오류(먼저)**: (1) 주인 객체 수를 270 으로 적음(274). (2) 07 x86 `fault_copy.c` 에 복사 이름이 없다고 적음(여덟이 있음; 줄 머리 이름만 본 정규식 탓이며, 같은 정규식을 쓴 첫 검증기 검사도 틀렸음). (3) 0xf0131484 를 읽는 곳에 `_set_timer` 를 넣음(이름 없는 0xf0097ab4). (4) `facts1001c.py` 의 객체 이름(V994 → V1000). (5) 첫 검증기의 함수 끝 검사가 값을 옮기는 `restore` 셋을 BAD 로 냄(조건이 좁았음). 모두 1001.1–1001.2 와 스크립트·검증기를 고쳤습니다.
- **나눔**: 조각 5,956 B 는 시계 1,432 B·복사 1,124 B·fillsysinfo 2,308 B·memerr 108 B·fpu 984 B 의 다섯 부분으로 보입니다(단서). 시계는 07 x86 `machine_clock.c` 와 11 이름·차례가 같고, `__const` 48 B 와 `__bss` 둘레 48 B(쓰는 40 B)가 이웃 추론 구간 사이에 놓입니다. 복사는 Darwin 0.1 ppc `fault_copy.c`(아홉)·07 x86 `fault_copy.c`(여덟)와 이름이 같고 자기 자료를 쓰지 않습니다. fillsysinfo·memerr·fpu 는 SCCS 글 `fillsysinfo.c` 에서 `in_cksum.c` 앞까지의 자료 3,032 B 를 씁니다. `miniMonMachdep` 자료와 그 SCCS 글 사이 88–95 B(`_fpu_exists`·`_fpu_version`·`_v_*`)의 주인은 정하지 못했습니다.
- **제안**: 시계와 복사를 두 단위로 한 run 에서 바이트 탐침합니다(1001.2). 탐침 여부·꼴·후보 글(07 x86 글, Darwin ppc 글: 쓰면 APSL 고지와 출처 기록)은 사용자 결정입니다.
- **검증**: 독립 검증 `scratch/p1001/verify1001.py`(프로젝트 도구 없이 원본 Mach-O·객체를 직접 읽음; 읽기 부분은 verify983 의 것을 옮김) **47/47**(`scratch/p1001/_verify1001.out`). 앞 검증기 verify1000 본문(D246) **54/57**(`scratch/p1001/_verify1000-body-post1001.out`): BAD 는 DECISIONS 마지막 행(D339), §1000 보관, git 상태의 셋으로, 돌리기 전에 예측했습니다(`scratch/p1001/verify1000-prediction.txt`).
- **다음**: 시계·복사 탐침을 할지, 한다면 어떤 후보 글로 할지는 사용자 결정입니다. §1001 과 D339 는 커밋하지 않았습니다.

## 1002. M4-SPARC-72 — D340: 시계·복사 두 단위의 바이트 탐침(2026-12-11; 07 불변, 실기는 컴파일만; §999 꼴)
### 1002.1 사실(python; `scratch/p1002/facts1002.py` → `_facts.out`·`_facts.json`, 셈 `calc1002.py` → `_calc.out`, 놓친 자리 확인 `_check_sites.out`·`_check1002codex.out`; 나눔은 §1001)
- `facts1002.py` 는 곧은 줄 `sethi`/낮은 값 훑기(가지 대상에서 비움)이고, 가지 지연 칸·다시 기준 잡기·레지스터+레지스터 꼴을 따라가지 못하며 호출이 레지스터를 지우는 것도 보지 않습니다. 아래 참조 목록은 그 훑기에 1002.4 에서 손으로 확인한 자리를 더한 것이고, 빠짐없다는 증명은 아닙니다(판정은 L1 이 함).
- **시계**(텍스트 [0xf0097744, 0xf0097cdc) 1,432 B, 15 항목): `_sparc_hardclock` 248·`_hardclock_init` 24·`_statclock_init` 12·`_us_spin` 20·`_us_spin_calibrate` 20·`_clock_timer_init` 128·`_clock_value` 156·`_set_clock` 100·`_clock_attributes` 52·`_timer_attributes` 32·`_set_timer_expire_func` 32·`_set_timer` 56·이름 없는 0xf0097ab4 176·`_event_set_ts` 196·`_event_get` 180.
  - 이름 없는 0xf0097ab4 는 `_clock_value` 가 부릅니다(파일 static 함수로 봄).
  - `__bss` [0xf0131468, 0xf0131498) 48 B 를 쓰는 함수는 열(`_sparc_hardclock`·`_hardclock_init`·`_clock_timer_init`·`_clock_value`·`_set_clock`·`_set_timer_expire_func`·`_set_timer`·이름 없는 것·`_event_set_ts`·`_event_get`)이고, 쓰는 자리는 오프셋 0(8 B)·16(8 B)·24(8 B, +4 도 읽음)·32(8 B, +4 도 읽음: `_sparc_hardclock` 0xf00977cc·0xf0097804)·40(4 B)·44(4 B)입니다. 오프셋 8–16 은 쓰는 자리가 없습니다(§1001.1).
  - `__const` [0xf00f4fc8, 0xf00f4ff8) 48 B 는 16 B 값 셋(`{-1, 10000000}`·`{-1, 1000000000}`·`{-1, 10000000}`)이고, `_clock_attributes` 가 앞 둘을, `_timer_attributes` 가 셋째를 씁니다. 시작은 8 B 맞춤입니다.
  - 그 밖에는 `_tick`·`_time`(`__data`, mach_clock)을 씁니다. `_clock_timer_init` 은 `_get_tod` 를 구조 돌려받기 꼴(호출 뒤 `unimp 8`, 돌려받을 자리 `&time` 을 [%sp+64] 에)로 부르고 `_time+4` 에 0 을 넣습니다(0xf00978bc). 이름 없는 것·`_event_set_ts`·`_event_get` 은 절대 주소 0xfeffd004(`sethi 0xfeff9000` + 0x4004 의 레지스터+레지스터 읽기; 장치 레지스터로 봄)를 읽고, `_sparc_hardclock` 은 오프셋 40 의 함수 포인터를 간접 호출합니다(0xf009782c `jmpl %o3`). 밖 함수는 밖 함수 `_clock_interrupt`·`_hardclock`·`_usec_delay`·`_setcpudelay`·`_get_tod`·`_timeval_to_ns_time`·`_startrtclock`·`_ns_time_to_timeval`·`_set_tod`·`_splusclock`(같은 자리 이름 `_spl6`·`_splhigh`·`_splsched`)·`_splx`(같은 자리 `_spln`)입니다. 자기 `__data` 는 없습니다.
- **복사**(텍스트 [0xf0097cdc, 0xf0098140) 1,124 B, 9 항목): `_lbcopytoz` 72·`_copyinstr` 312·`_copywithin` 104·`_copystr` 108·`_copyoutstr` 296·`_copyin` 88·`_copyinmsg` 28·`_copyout` 88·`_copyoutmsg` 28.
  - 자기 자료·`__const`·`__bss` 는 없습니다. COMMON `_active_threads`(넷)·`_etext`(`_copywithin`)와 `__data` 의 `_page_size`(0xf0111d3c; `_copyinstr` 0xf0097d78·`_copyoutstr` 0xf0097f84)를 쓰고, `_setjmp`·`_bcopy`·`_pmap_change_prot` 를 부릅니다.
  - 짜임: `_copyin` 은 `setjmp(&jb)` 가 0 이 아니면 14(EFAULT)를 돌려주고, 아니면 `current_thread()->recover`(+116) 에 `&jb` 를 넣고 `bcopy` 한 뒤 0 을 넣고 0 을 돌려줍니다. `_copywithin` 은 `setjmp` 없이 `0xefffffff`·`etext` 와 견주어 `pmap_change_prot`(7, 1)와 `bcopy` 를 부릅니다. `_copyinstr`·`_copyoutstr`·`_copystr` 는 길이를 다 쓰면 2 를 돌려줍니다(0xf0097e08·0xf0098028·0xf0097f24).
- **후보 글**(AGENTS: 후보이지 사실이 아님):
  - 시계: 07 x86 `07_kernel/src/machdep/i386/machine_clock.c`(D024, 이 프로젝트가 x86 바이트에서 씀, 292 줄). 같은 11 이름이 같은 차례이고, `__const` 의 16 B 기록 셋(`clock_attrs[2]`·`timer_attrs`, `{max_value, resolution}`)과 값이 SPARC 와 같습니다. 파일 static 의 짜임(`system_time`·`timer_deadline`·`timer_expire`·`hardclock_enabled` 등)과 `system_time_stamp`(static, `clock_value` 가 부름)도 대응 후보입니다.
  - 복사: Darwin 0.1 ppc `fault_copy.c`(APSL)의 `setjmp`+`recover` 짜임이 `_copyin`·`_copyout`·`_copyinstr`·`_copyoutstr` 와 닮았으나 `cioseg` 등 ppc 부분은 SPARC 에 없고, `copywithin` 은 짜임이 다릅니다. 07 x86 `fault_copy.c` 는 Darwin 0.1 x86 글 그대로(x86 전용 몸)라 짜임 후보가 아닙니다.
- **바탕**: 스테이지 `m3p1000-stage`(926 파일, manifest fe592d41, plan 1000; §1000 기록 `m4-sparc-pp-adopt-20261208.json` 70b9a810 의 입력과 같음). 지문 `08_build/artifacts/m3p1000/tools-post.txt`(999e6571, pre 와 같음). G1X 명령 `m3p809-g1x.cmd`(deaee386). `src/machdep/sparc/` 에는 스무 파일이 있고 `machine_clock.c`·`fault_copy.c` 는 없습니다(i386 쪽에만 있음).

### 1002.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_ccm.py`; §999 `m4_sparc_ppm.py` 를 옮겨 고치고, `__const` 판정은 §993 `m4_sparc_kdpm.py` 꼴)
1. **후보 글**(`scratch/p1002/iter/pNN/`; 원본 바이트에서 씀, D024·D237): 머리 하나(`#import`·extern; 끝에 MARK)와 몸 둘 `clock.body`·`copy.body`. 단위 셋: `machine_clock`(머리 + 시계)·`fault_copy`(머리 + 복사)·`clockcopy`(머리 + 시계 + 복사, 한 파일 꼴의 진단). 꼴: K2 = machine_clock | fault_copy(주 꼴), K1 = clockcopy. 경로(가칭)는 `src/machdep/sparc/<단위>.c` 이고 모두 바탕에 없는 새 경로입니다.
   - 첫 가설(바이트로 고침): 시계는 x86 글의 꼴(16 B 기록의 `static const` 둘, 파일 static `ns_time_t` 와 함수 포인터·플래그, static `system_time_stamp`)을 SPARC 바이트에 맞추어 씁니다. 쓰지 않는 오프셋 8 의 8 B 는 쓰지 않는 파일 static 으로 먼저 두고, 맞지 않으면 꼴을 바꿉니다. 복사는 `setjmp`/`recover` 꼴을 바이트에 맞추어 씁니다.
   - 이름(파일·static·구조·필드)은 가칭입니다.
2. **단위 판정**(§999 꼴 + `__const`):
   - 절은 정확히: 시계 `__text` 1,432·`__TEXT,__const` 48(보통)·`__DATA,__bss` 48(zero-fill); 복사 `__text` 1,124 만; 합친 단위는 `__text` 2,556·`__const` 48·`__bss` 48. `__data` 는 없어야 합니다.
   - 텍스트 정의는 단위 함수가 상대 자리에 있어야 합니다(이름 없는 하나는 국소 가칭, 나머지 23 은 외부).
   - `__const`·`__bss` 정의는 국소만이고 이미지 이름이 아니며 절 안에 있어야 합니다. `__const` 는 재배치가 없고 48 B 가 원본과 같아야 합니다. `__bss` 국소의 차례·자리는 기록만 합니다(쓰는 오프셋은 아래 L1 의 참조 비교로 봄; 쓰지 않는 자리·이름은 바이트로 가를 수 없음).
   - L1 은 고정한 `__TEXT` 절마다 기호 경계로 "함수" 항목을 만듭니다. 그래서 `__const` 항목은 kdpm 처럼 하나로 못 박지 않고, `__const` 항목들이 [0, 48) 을 빈틈없이 덮고(원본 [0xf00f4fc8, 0xf00f4ff8)) 모두 MATCH 이며 바이트·참조 차이가 없어야 합니다. kdpm 의 `__data` 고정은 옮기지 않습니다.
   - 그 밖 기호: 원본에 정의된 이름(같은 자리 별칭 `_splusclock`·`_spl6` 따위 포함)의 외부 미정의(값 0) 또는 외부 COMMON(원본에 정의된 이름). ppm 의 검사는 미정의 이름을 원본 이름과 견주지 않으므로 이 도구에서 더합니다. COMMON 의 크기(`_active_threads`·`_etext` 등)는 기록만 하고 지지 판정 밖에 둡니다(링크 때 자리를 정하는 것이라 이 탐침의 범위가 아님). 외부 재배치가 국소를 가리키지 않고, 국소 재배치 대상이 제 절 안이며(`targets_inside`), 고정 자리가 맞춤의 배수여야 합니다(`__const` 0xf00f4fc8 은 16 B 맞춤이 아니므로 맞춤 2^4 이면 실패).
   - L1(`l1_sparc`; 텍스트·`__const`·`__bss` 를 원본 자리에 고정, 텍스트만 "기호로 줌", §958 꼴): OBJECT_MATCH 이면 'supported'. 텍스트의 bss 참조는 고정한 bss 자리로 풀려 원본과 견주어지므로 bss 안 오프셋은 참조로 확인되고, 남는 것은 bss 자리 자체입니다. 그래서 함수가 모두 MATCH 이되 bss 를 쓰는 열 함수만 `MATCH_UNVERIFIED`(그 이유가 `__DATA,__bss` 하나)이고 L1 이유가 정확히 `['__DATA,__bss: unverified']` 이면 'text and const supported, bss unverified' 입니다. 그 밖은 'not supported' 입니다.
   - `-M`·컴파일 stderr 빈 것.
   - 위 검사는 합친 단위에도 그대로 따로 적용합니다(bss 를 쓰는 함수 열은 이름 없는 함수의 가칭 기호를 넣은 목록).
   - 예측: 시계는 'text and const supported, bss unverified'(§963·§994 꼴), 복사는 'supported', 합친 단위는 시계와 같은 판정. 컴파일 전의 예측일 뿐입니다.
3. **도구**(`m4_sparc_ppm.py` 를 옮겨 고침; 차이 `scratch/p1002/ccm-vs-ppm.diff`):
   - 바탕 `m3p1000-stage`(pin fe592d41…, §1000 기록 입력과 같음을 단정), 지문 기준 `m3p1000/tools-post.txt`, 앞 기록 §1000(70b9a810), MAX_ITER 12.
   - 단위마다 `-M`·컴파일 두 줄(G1X `machdep.c` 줄에서 원본 경로만 바꿈), run `m4p1002-sparc-pNN`, 출력 `P1002pNN__<열쇠>__<단위>.o`.
   - `original_ok`: 함수 24 의 자리·연속, [0xf0097744, 0xf0098140) 안 기호가 정확히 외부 이름 23(이름 없는 자리에 기호 없음), `_checksum_16` 끝 = 시작, 끝에 `_map_wellknown_devices`; `__const` 구간 안 기호 없음·값 셋, 뒤 `_NSPanel`; `__bss` 구간이 zero-fill `__bss` 안이고 기호 없음.
   - 시험 `test_m4_sparc_ccm.py`(순수 함수와 원본 검사, 음성 사례).
4. **실기** `scratch/p1002/run1002.sh`(`run999.sh` 꼴): 돌리기 전 LOCK·gnfsd 확인, 지문 앞뒤, RUN 6·EXPECT 3.
5. **되풀이**: 꼴 K2 가 지지되지 않으면 원본 해독과 객체 해독을 맞대어 까닭을 적고 몸을 고칩니다(최대 12; 되풀이마다 이 절에 적음). 두 단위가 같은 되풀이에서 지지되면 멈추고, K1 결과는 그대로 적습니다.
6. **기록**: 마지막 되풀이의 비교를 두 번 돌려 바이트째 같으면 `09_validation/reconstruction/m4-sparc-ccm-1002-<날짜>.json` 에 둡니다.
7. **독립 검증** `scratch/p1002/verify1002.py`(verify999 의 Mach-O 읽기·재배치 평가를 옮김; 프로젝트 도구 없음): 기록·run·지문·스테이지(= 바탕 + 후보 셋), 원본 검사, 단위마다 절·정의, 텍스트 재배치 평가(텍스트·`__const` 를 원본 자리에, bss 는 자리만 가정), `__const` 바이트, 합친 글 짜임, 결정·계획·git.
8. **앞 검증기**(D246) verify1001 본문 예측: **45 / 47** 입니다. "D339 last" 가 BAD 이고, 새 도구 파일 둘과 새 기록이 `git status` 에 나타나 git 검사가 BAD 입니다.

### 1002.3 하지 않는 것
07·`stage_sparc.py`·앞 기록·도구·검증기는 바꾸지 않고, 링크·부팅·받아들임·커밋도 하지 않습니다. 원래 파일 이름과 나눔(K1·K2), static·구조·필드 이름, bss 국소의 차례와 쓰지 않는 8 B 의 정체는 이 탐침으로 정하지 않습니다(바이트로 가를 수 없으면 07 반영 때 사용자 결정). `__bss` 자리는 미검증으로 남을 수 있습니다. 후보 글(07 x86 `machine_clock.c`, Darwin 0.1 ppc `fault_copy.c`)은 짜임을 견주는 데만 쓰고 글을 옮기지 않습니다. SPARC 의 동작(`recover` 를 0 으로 지움, 길이를 다 쓰면 2, `copywithin` 의 보호 바꿈)을 따르며, Darwin 의 `recover` 되돌리기·다른 오류값·ppc 매핑·도우미 함수는 들이지 않습니다. 되풀이마다 함수별로 참고 글을 실제로 어떻게 썼는지 적고, 몸이 Darwin 글과 같아지는 함수가 있으면 07 반영 때 AGENTS 대로 APSL 고지·출처 기록이 반드시 필요합니다(D030 는 kernel/machdep 에 해당하지 않음). 탐침이 지지되어도 원래 파일의 주인·링크·부팅을 증명하지는 않습니다. SunOS 등 다른 참조 글은 쓰지 않으며 Linux 글은 보지 않습니다(D055).

### 1002.4 교차검토(codex, 1002.1–1002.3 코딩 전, 2026-12-11; gpt-6.1-sol, 읽기 전용) 판정과 계획 고침
codex 주장 여섯 묶음을 원본 해독·파일·실행으로 하나씩 다시 보았습니다(`scratch/p1002/_check_sites.out`, `_check1002codex.out`, `_verify1001-now.out`). 틀린 주장은 없었습니다. 제 잘못은 사실 훑기가 놓친 참조(`_page_size`, 0xfeffd004, `_time+4`, bss +36 읽기, 간접 호출)와 그 훑기를 "모든 쓰기에서 비움" 이라 과하게 적은 것, 그리고 판정 사양의 빈틈 둘(`__const` 항목, 미정의 이름)입니다. 1002.1–1002.3 을 고쳤습니다.
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. 항목·크기·bss·const·호출·바탕 고정값은 맞음, 다만 복사가 `_page_size`(0xf0111d3c)를 0xf0097d78·0xf0097f84 에서 읽는 것이 빠짐 | `_check_sites.out`: `sethi 0xf0111c00` → `%i0`, `ld [%i0+316]`; 이미지 기호 `_page_size` = 0xf0111d3c(`_check1002codex.out`) | ✅ 채택(내 오류): 1002.1 에 보탬 |
| 2. L1 은 고정한 bss 로 텍스트 참조를 풀어 견주므로 쓰는 오프셋이 틀리면 잡히고, 쓰지 않는 자리·이름은 못 가림 | `l1_sparc.py` 231–242(zero-fill 은 절 단위 unverified)·290–324(함수 판정; 참조 `differs` 면 DIFF) 읽음 | ✅ 채택: 1002.2 에 "쓰지 않는 자리·이름은 가를 수 없음" 보탬 |
| 3. kdpm 의 `__const` 판정은 이름 없는 항목 하나를 요구하므로 이름 붙은 국소 const 와 맞지 않음; 덮음·MATCH 로 적어야 함, `__data` 고정은 옮기지 말 것 | `m4_sparc_kdpm.py` 229–236(`len(cf) == 1 and cf[0]['names'] == [PSEUDO]`) 읽음 | ✅ 채택: 1002.2 고침 |
| 4. 사실 훑기가 놓친 자리: `_sparc_hardclock` 0xf00977cc·0xf0097804(→0xf013148c)·0xf00977e4·0xf009781c(→0xf0131488)·0xf0097828(→0xf0131490), 0xf00978bc(`_time+4`), 이름 없는 것·`_event_set_ts`·`_event_get` 의 0xfeffd004 와 0xf0131480/0xf0131484, `_page_size` 둘, 간접 호출 0xf009782c; 호출이 레지스터를 지우는 것도 안 봄 | `_check_sites.out` 에서 스물한 자리의 앞 일곱 줄을 읽음: 0xf00977c8 `or %i0,136,%i1` 뒤 `ld [%i1+4]`, 0xf00977a8 `sethi 0xf0131400` → `%l0` + 144, 0xf00978a8 `or %l0,1000`(`_time`) 뒤 `st %g0,[%l0+4]`, `sethi 0xfeff9000`+`0x4004` 의 `ld [%o1+%o2]`, 가지 지연 칸 `sethi 0xf0131400` 뒤 `+128`, 0xf009782c `jmpl %o3+%g0,%o7` | ✅ 채택(내 오류): 1002.1 에 자리와 훑기의 한계를 적음. 덧붙여 0xf00978b8 의 `unimp 8`(구조 돌려받기)을 제가 찾아 적음 |
| 5. verify1001 본문은 지금 46/47(BAD "D339 last" 하나), 도구·기록이 생기면 45/47 | `verify1001.py` 를 지금 돌림 → 46/47, BAD 는 DECISIONS 하나 | ✅ 사실(예측 45/47 유지) |
| 6a. ppm 의 미정의 기호 검사는 이름을 원본과 견주지 않음 | `m4_sparc_ppm.py` 231 `(k == 'UNDF' and e and v == 0)` | ✅ 채택: 원본 정의 이름(별칭 포함)으로 묶음 |
| 6b. COMMON 크기를 보지 않음 | ppm `others_ok` 는 이름만 봄(같은 줄) | ⚖️ 부분 채택: 크기는 기록만 하고 지지 판정 밖이라고 1002.2 에 밝힘(D136 꼴; 자리는 링크가 정함) |
| 6c. Darwin 글을 받아들이면 고지는 선택이 아님, 함수별 실제 쓰임을 적을 것 | `AGENTS.md` 5–6 줄(Darwin 0.1 은 고지·출처와 함께만, D030 은 kernel/machdep 밖) 읽음 | ✅ 채택: 1002.3 고침 |
| 6d. SPARC 동작(recover 지움, 길이 다 쓰면 2)을 지키고 Darwin 의 다른 동작은 들이지 말 것 | 0xf0097e08·0xf0098028 `or %g0,2,%o0`, 0xf0097f24 `or %g0,2,%i0`(`_check1002codex.out`); `_copyin` 0xf00980a4 `st %g0,[%o0+116]` | ✅ 채택: 1002.1·1002.3 에 보탬 |

### 1002.5 결과(2026-12-11; p07 에서 꼴 K2·K1 지지, 07 불변, 실기는 컴파일만; 기록 `09_validation/reconstruction/m4-sparc-ccm-1002-20261211.json` 8d911f46)
- **도구**: `10_tools/reconstruction/m4_sparc_ccm.py`(556 줄, bd4d1f71; ppm 과의 차이 `scratch/p1002/ccm-vs-ppm.diff`)·`test_m4_sparc_ccm.py`(1e380d84) 시험 10 OK(`scratch/p1002/test_ccm-final.out`). 실기 `scratch/p1002/run1002.sh`(`run999.sh` 와의 차이 `run1002-vs-999.diff`), 되풀이마다 LOCK 없음·gnfsd 1 을 확인했고 지문은 앞뒤 모두 m3p1000 과 같았습니다.
- **되풀이**(`scratch/p1002/iter/pNN/parts/`, 비교 `scratch/p1002/cmp/pNN.json`, 목록 `scratch/p1002/iter.tsv`):
  - p01: 시계는 관문(`clock_value` 원형이 없어 int 로 암묵 선언 → 경고, `__text` 1,408 B), 복사는 `_copyinstr`·`_copyoutstr` 의 `error` 자리만 다름(-36 대 원본 -40)이고 `KERNELBASE` 다시 정의 경고.
  - p02: `clock_value` 원형과 `static inline` 앞선 선언, 복사 두 함수에 쓰지 않는 지역 변수 하나(`setjmp` 를 부르는 함수는 선언된 변수를 모두 스택에 둠), 머리의 `KERNELBASE` 사용 → **복사 'supported'(OBJECT_MATCH)**. 시계는 `clock_value` 가 8 B 짧음(합류 뒤 `now` 를 다시 읽음).
  - p03: `clock_value` 를 case 마다 돌려주는 꼴로 → `clock_value` MATCH. 이름 없는 함수는 `d` 가 32 비트라 8 B 짧음.
  - p04: `d` 를 `ns_time_t` 로 → 크기 1,432 B 같음, 합을 받는 쌍과 비교 차례가 다름.
  - p05: `d = now + d`, `last_stamp == d` → `addcc` 피연산자 차례만 다름. p06: `d += now` 도 같은 기계어.
  - p07: 새 변수 `t = now + d` → **시계 'text and const supported, bss unverified'**(L1 이유 `['__DATA,__bss: unverified']` 하나, bss 를 쓰는 열 함수만 MATCH_UNVERIFIED, `__const` 항목 `_clock_attrs` [0, 32)·`_timer_attrs` [32, 48) MATCH, `__const` 48 B 원본과 같음), **복사 'supported'**, **합친 단위 시계와 같은 판정** → 꼴 K2·K1 모두 지지. 비교를 두 번 돌려 바이트째 같아(8d911f46) 기록으로 두었습니다.
- **판단**: K1 과 K2 를 바이트로 가를 수 없습니다(예측대로; §995·§999 와 같은 사정). 두 파일 꼴(K2)은 x86·Darwin 의 이름 묶음과 맞는 단서입니다. bss 는 쓰는 오프셋이 참조로 맞았고, 쓰지 않는 오프셋 8 의 파일 static 은 객체에서 그 자리에 놓였으나 원본에서 그것이 무엇이었는지는 알 수 없습니다(자리 자체도 미검증).
- **참고 글을 실제로 쓴 곳**(함수별; 07 반영 때의 출처 기록 근거):
  - 시계: 07 x86 `machine_clock.c`(D024, 이 프로젝트 글)의 꼴을 `__const` 기록(구조·값·차례), `clock_attributes`·`timer_attributes`·`set_timer_expire_func`·`set_clock` 의 짜임, static `system_time_stamp` 를 `clock_value` 가 부르는 짜임에 썼습니다. `sparc_hardclock`·`clock_timer_init`·`clock_value`·`set_timer`·`system_time_stamp` 의 몸·`event_set_ts`·`event_get`·`us_spin`·`us_spin_calibrate`·`hardclock_init` 는 SPARC 바이트에서 썼습니다. 다른 참조 글은 쓰지 않았습니다.
  - 복사: Darwin 0.1 ppc `fault_copy.c` 의 `lbcopytoz` 와 **몸이 같은 짜임**(ANSI 꼴로 씀)이고, `copyinstr`·`copyoutstr` 는 Darwin 의 `do`/`while` 고리와 변수 이름(`segroom`·`room`·`oto`·`l`·`error`·`jmpbuf`)을 따랐습니다(쓰지 않는 변수는 Darwin 의 `mapped_from` 에 해당). Darwin 의 `tmpbuf`/`recover` 되돌리기·`cioseg`·ENAMETOOLONG 은 SPARC 바이트에 없어 들이지 않았습니다. `copyin`·`copyout`·`copyinmsg`·`copyoutmsg`·`copywithin`·`copystr` 는 SPARC 바이트에서 썼습니다. 그러므로 `fault_copy.c` 를 07 에 들일 때는 AGENTS 대로 Darwin 0.1 의 APSL 고지와 출처 기록이 반드시 필요합니다(§994 kdp 꼴).
- **검증**: 독립 검증 `scratch/p1002/verify1002.py`(verify999 의 Mach-O 읽기·재배치 평가를 그대로 옮김; 프로젝트 도구 없음) 50/50(첫 실행 49/50 은 검증기 잘못: 주석의 "registers" 를 `register` 키워드로 셈 → 낱말 경계로 고침, 후보 불변)(`scratch/p1002/_verify1002.out`). 앞 검증기 verify1001 본문(D246) 45/47(실패 2 = D340 행이 마지막이 됨, §1002 새 기록·도구·시험 파일; 둘 다 예측대로)(`scratch/p1002/_verify1001-post1002.out`).
- **다음**: 07 반영(꼴 K2 두 파일 또는 K1 한 파일, 경로·이름, 복사의 APSL 고지)은 사용자 결정입니다. §1001·§1002·D339·D340 은 커밋하지 않았습니다.

## 1003. M4-SPARC-73 — D341 반영: 시계·복사 꼴 K2(§1002 p07 `machine_clock.c`·`fault_copy.c`)를 SPARC 덮어쓰기 새 파일 둘로, 고지·머리 주석을 고친 글을 먼저 탐침한 뒤 274 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-12-11; 실기는 컴파일만, 07 본 트리 불변; §1000 꼴에 §994 의 Darwin 고지 꼴)

### 1003.1 사실(python; `scratch/p1003/facts1003.py` → `_facts.out`, 예측 셈 `scratch/p1003/calc1003.py` → `_calc.out`)
- **먼저 제 잘못 하나**: D339·D340 행 끝에 `| §1001 |`·`| §1002 |` 칸을 더 붙여, 칸 셋인 표에 칸 넷 행을 두 번 만들었습니다(§994 의 D330 과 같은 잘못). D341 을 적기 전에 그 칸만 지웠습니다(보존본 `scratch/p1003/DECISIONS.md.bak-d341`).
- **§1002 p07 글**(`scratch/p1002/iter/p07/`): 둘 다 ASCII, 줄 끝 공백 없음, 모드 664이고, 기록 1002 의 `source_sha256` 와 같습니다.

  | 글 | SHA | 줄 | 바이트 |
  |---|---|---|---|
  | `machine_clock.c` | fe9c41e2 | 239 | 4,682 |
  | `fault_copy.c` | 27044133 | 173 | 3,658 |

  - 공통 머리는 20 줄입니다: 1–6 줄 탐침 주석("plan 1002 byte probe (provisional; D340): the head shared by …"), 7 줄 빈 줄, 8–19 줄 `#import` 열둘, 20 줄 MARK. 두 글 모두 `__LINE__`·`assert` 는 0 번입니다.
  - 탐침 객체(`08_build/runs/m4p1002-sparc-p07/out/`):

    | 단위 | 객체 | 구역(재배치) | stab | 미정의 | COMMON |
    |---|---|---|---|---|---|
    | 시계 | `P1002p07__C__machine_clock.o` ff90d319 | `__text` 1,432(157)·`__const` 48(0)·`__bss` 48 | 725 | 13 | `_master_cpu` 8 |
    | 복사 | `P1002p07__F__fault_copy.o` d537954c | `__text` 1,124(54) | 707 | 6 | `_master_cpu` 8 |

  - 탐침 로그: 명령 00/01(시계)·02/03(복사). `-M` stdout 은 3,283·3,277 B, 컴파일 stdout 은 0 B, stderr 는 모두 0 B 입니다. 경로는 `src/src/machdep/sparc/<단위>.c` 입니다.
  - 미정의: 시계 `_clock_interrupt`·`_get_tod`·`_hardclock`·`_ns_time_to_timeval`·`_set_tod`·`_setcpudelay`·`_splusclock`·`_splx`·`_startrtclock`·`_tick`·`_time`·`_timeval_to_ns_time`·`_usec_delay`, 복사 `_active_threads`·`_bcopy`·`_etext`·`_page_size`·`_pmap_change_prot`·`_setjmp`.
- **탐침 경로 = 받아들임 경로**: `src/machdep/sparc/<단위>.c`.
- **07 자리**: `07_kernel/v183.34/sparc/src/machdep/sparc/`(지금 스무 파일). 두 경로는 sparc·common 덮어쓰기, 07 본 트리(`07_kernel/src/machdep/sparc/`), `m3p1000-stage` 어디에도 없습니다.
  - 이름 찾기(함수 24 의 `_` 없는 이름과 `clock_attrs`·`timer_attrs`·`mc_counters`·`MC_COUNTERS`·`mc_attributes`, 낱말 경계): 07 SPARC·common 덮어쓰기에서 나온 것은 부름·선언·주석뿐입니다(예: `kern_clock.c:131`·`callout.c:42` 는 선언, `ipc_kmsg.c:692` 는 주석; `zs_async.c`·`zs_common.c` 의 `us_spin`, `kern_clock.c`·`callout.c` 의 `clock_value`, `callout.c` 의 `set_timer`·`set_timer_expire_func`·`timer_attributes`, `kern_exec.c`·`kern_uname.c`·`ufs_vfsops.c` 등의 copy 함수). 정의는 0 건입니다.
  - PROVENANCE 에서 두 파일 이름이 나오는 행은 `07_kernel/src/machdep/i386/fault_copy.c`(darwin01 그대로)·`07_kernel/src/machdep/i386/machine_clock.c`(authored, D024)·`07_kernel/src/machdep/m68k/machine_clock.c`(authored+nextmach) 셋뿐입니다. README 에 두 이름은 0 번입니다.
- **바탕 객체**(`m3p1000-cc` 274 객체의 기호표): 함수 24 와 `_clock_attrs`·`_timer_attrs` 를 정의하는 객체는 없습니다. 미정의 가운데 `_bcopy`·`_setjmp` 등은 앞서 받아들인 객체가 정의합니다(예: `_bcopy` 는 `V1000__S4_004__midasm.o`, `_clock_interrupt` 는 `V1000__L2_339__mach_clock.o`, `_hardclock` 은 `V1000__L2_172__kern_clock.o`). 링크는 하지 않습니다.
- **`__bss`**(§825 `zerofill_sparc.analyse`, 탐침 시계 객체, 읽기만):
  - 후보 [0xf0131468, 0xf0131498), 참조 56(HI22 26·LO10 30), 검사 일곱 참, 음성 검사 잡힘(`__TEXT,__text` 8 의 LO10), 결론 `reference-inferred`.
  - 앞 후보 35 개(§994 `others32` 의 32 + kdp [0xf0131268, 0xf0131468) + §1000 peekpoke [0xf013178c, 0xf0131798)·memlist [0xf0131798, 0xf013179c))와 겹침이 없습니다. 이웃은 아래 `V994__S4_036__kdp.o`(정확히 맞닿음), 위 `V964__S4_020__machdep.o`(정확히 맞닿음)입니다.
  - 바탕 run `m3p1000-cc` 에서 `__bss` 가 비지 않은 객체 35 개 = 앞 후보 35 개(빠짐·남음 없음).
- **참고 글과의 거리**(difflib 비율, 공백을 접은 비지 않은 줄; `_facts.out` H 절):
  - 시계: 07 x86 `machine_clock.c`(이 프로젝트, D024)와 `_statclock_init`·`_timer_attributes`·`_set_timer_expire_func` 1.0, `_clock_attributes` 0.917, `_hardclock_init` 0.8(매개변수 `(void)` 만 다름), `_set_clock` 0.769. Darwin ppc·i386 `machine_clock.c` 와는 `_hardclock_init` 1.0(문장 하나 `hardclock_enabled = TRUE;`, 들여쓰기만 다름), `_event_get` 0.667(07 x86 과도 0.667), 나머지 0.353 이하 또는 짝 없음. 따라서 시계 글은 07 x86 꼴과 SPARC 바이트에서 쓴 `authored` 로 두고, `_hardclock_init` 의 일치는 PROVENANCE 에 밝힙니다.
  - 복사: Darwin ppc `fault_copy.c`(61aa058b, 480 줄)와 `_copyinstr` 0.6·`_lbcopytoz` 0.583·`_copyoutstr` 0.563·`_copyinmsg`·`_copyoutmsg` 0.6·`_copystr` 0.383, `_copywithin` 0.207·`_copyin`·`_copyout` 0.19. i386(= 07 x86 `fault_copy.c`, be8d871d)과는 모두 0.444 이하입니다. ppc 파일 머리의 이력에 "Created from sparc." 가 있습니다.
  - ppc 함수 자리(유형 줄–닫는 괄호, python `scratch/p1003/_ppc_ranges.out`): `lbcopytoz` 113–126, `copyinstr` 138–186, `copywithin` 191–210, `copystr` 303–336, `copyoutstr` 348–398, `copyin` 402–434, `copyout` 436–468, `copyinmsg` 470–474, `copyoutmsg` 476–480. (처음에 눈으로 적은 끝 줄 넷 — 125·188·209·401 — 이 틀려 python 값으로 고쳤습니다.) ppc 1–23 줄은 APSL 고지(줄 끝 공백 5·13·21 줄), 24 줄 빈 줄, 25–46 줄 Apple 1997·NeXT 1994 고지와 이력, 47 줄 빈 줄입니다.
  - 그러므로 `fault_copy.c` 는 §994 kdp 처럼 `darwin01+authored` 이고, AGENTS.md 대로 APSL 고지·Apple/NeXT 고지와 출처 기록이 함께 가야 합니다(D030 예외 아님: Darwin kernel/machdep 파일).
- **바탕 run** `m3p1000-cc`: RUN 546·EXPECT 274, 마지막 `V1000__S4_042__obio.o`, cmd 942df928, 주석 줄 1. DONE `m3p1000-cc 546`, FAILED 없음.
- **스테이지** `m3p1000-stage`: 926, `replaced` 73·`added` 44, 사전 검사 12, manifest fe592d41, `test_stage` = `m3p996-stage`. **관문** 84(plan 1000; `gates.json` 의 열쇠 다섯).
- **`stage_sparc.py`** 4,164 줄(53cd99e7), 허용 계획 71(끝 1000).
  - 바뀔 옛 줄 다섯: 377(`SPARC_C` 끝 `'src/bsd/dev/sparc/obio.c': 1000}`), 2465(`ts`), 2466(`pre`), 3959(관문 사슬 끝), 4147(허용 계획).
  - 더할 자리: 머리 설명 §1000 문단(244 줄부터) 끝 뒤, `PP1000` 끝(2063 줄) 뒤, `def cmd_cmd` 3815 줄 앞(`precheck_1000` 뒤).
  - 시험 파일 `test_stage_sparc.py` 4,701 줄(0c386015), 시험 94.
- **문서**: PROVENANCE 1,381 행(f873858e), MODIFICATIONS 916 줄(a17ac304), README 줄바꿈 60(91ff7c66).
- **M4 장부** 491(OBJECT_MATCH 444·CBI 47; 기록 1000 70b9a810).
- **아직 없는 것**: `m3p1003-cc`·`m3p1003-stage`·`08_build/artifacts/m3p1003`·`scratch/p1003/n01`·`m4p1003-sparc-n01`·LOCK·새 도구 둘·`06_reconstruction/evidence/sparc-fault_copy.diff`.
- **예측 셈**(python; `_calc.out`):
  - 고지 탐침: RUN 4·EXPECT 2.
  - 스테이지 928·`added` 46·사전 검사 6, 관문 85(새 `sparc1000`).
  - RUN 550·EXPECT 276(새 줄 자리 546–549), 새 열쇠 S4_043(machine_clock)·S4_044(fault_copy).
  - 장부 514 = OBJECT_MATCH 453(복사 아홉) + CBI 61(시계의 이름 있는 열넷). 이름 없는 정적 0xf0097ab4(가칭 `_system_time_stamp`)는 주소로 따로 적습니다.
  - 허용 계획 72, 시험 95, 회귀 111, PROVENANCE 1,383·MODIFICATIONS 918, README 줄바꿈 60.
  - 앞 검증기 verify1002 본문 47/50(BAD 셋: D340 마지막 행, 07 파일·`stage_sparc.py`, git).

### 1003.2 방법(§994 의 고지 탐침 + §1000 의 반영 꼴, 단위 둘)
1. **n01 글**(`scratch/p1003/make_n01.py` → `scratch/p1003/n01/{machine_clock,fault_copy}.c`; 단정 먼저, 쓰기 마지막):
   - `machine_clock.c` = 새 머리 주석(이 프로젝트 저작 D024·D237·D340·D341, 원본 범위 셋, 07 x86 `machine_clock.c` 의 짜임을 따르고 함수 몸은 SPARC 바이트에서 씀, `_hardclock_init` 이 Darwin 과 문장 하나가 같음, 이름·자리 가칭) + p07 7–19 줄 + p07 21 줄–끝. 탐침 주석 1–6 줄과 MARK 20 줄만 뺍니다.
   - `fault_copy.c` = ppc 1–23 줄(줄 끝 공백 그대로), 빈 줄, `/* Modified 2026-12-11: see 07_kernel/MODIFICATIONS.md */`, 빈 줄, ppc 25–46 줄, 빈 줄, 새 SPARC 주석 블록(원본 범위, 함수마다 출처: ppc 를 따른 것과 바이트에서 쓴 것, SPARC 쪽 차이 — `tmpbuf` 되돌리기·`cioseg`·DIAGNOSTIC·ENAMETOOLONG 없음, `page_size` 조각, `pmap_change_prot` — 이름 가칭), 빈 줄, p07 8–19 줄, p07 21 줄–끝.
   - 단정: 두 글에서 주석과 빈 줄을 빼면 p07 글과 같음(python 으로 `/* … */` 를 지운 토큰 열), 고지 두 덩이 = ppc 의 해당 줄, ASCII, 줄 끝 공백은 ppc 고지의 세 줄뿐.
2. **고지 탐침**(새 도구 `10_tools/reconstruction/m4_sparc_ccn.py`; ccm 은 바꾸지 않고 그 순수 함수 `gates`·`want_places`·`const_check`·`judge`·`original_ok` 를 가져다 씀):
   - `stage n01`: `m3p1000-stage` + 두 글을 `src/machdep/sparc/` 에(`m4p1003-n01-stage`, 926 + 2 = 928 파일; manifest 꼴은 ccm 꼴로 `stage_sparc.py` 의 꼴과 다름). 돌리기 전에 스테이지 디렉터리와 `.manifest.json` 이 둘 다 없음을 단정합니다.
   - `cmd n01`: 명령 넷(단위마다 `-M`·컴파일)과 EXPECT 둘. ccm `commands_from` 꼴로 만들고, 얼린 `m4p1002-sparc-p07.cmd` 의 명령 0–3 과 출력 낱말(`P1002p07__X__u.o` → `N1003n01__X__u.o`)만 다름을 단정합니다.
   - 실기 `scratch/p1003/runn01.sh`(`run1002.sh` 꼴; LOCK·gnfsd 검사, 지문 기준 `m4p1002/p07-tools-post.txt`).
   - `compare n01` 두 번(바이트째 같아야 함): 단위 판정은 ccm 것(시계 'text and const supported, bss unverified', 복사 'supported' 이어야 함), 코드 뷰(`m4_sparc_ckd.obj_view`)가 p07 탐침 객체와 같음, `-M` 로그가 p07 로그 00·02 와 바이트째 같음, 컴파일 stdout·stderr 빔. 파일째 같음과 stab 차이는 기록만.
   - 기록 `09_validation/reconstruction/m4-sparc-ccn-1003-20261211.json`. 조건이 하나라도 거짓이면 멈추고 보고합니다(글을 되풀이로 고치지 않음).
3. **07 기록**(`scratch/p1003/write1003.py`; 단정 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 둘 = n01 바이트 그대로(모드 644).
   - PROVENANCE 두 행(7 칸):
     - `machine_clock.c` `authored`: 근거 D024·D237·D340·D341, 07 x86 `machine_clock.c`(이 프로젝트, 3aabbc41)의 짜임; 출처 `(none; written from the original bytes)`; 고지 칸 이 프로젝트 저작(D024, D027), 이름·자리 가칭; 바뀐 것 칸에 원본 범위 셋, 이름 없는 정적 0xf0097ab4, §1002 p07·§1003 n01 판정, `_hardclock_init` 의 Darwin 일치, `__bss` CODE+BSS_INFERRED(§825 `reference-inferred`), COMMON `_master_cpu`, 파일 SHA; 기록 칸 기록 셋(§1002·§1003 탐침·§1003 반영).
     - `fault_copy.c` `darwin01+authored`: 판 `kernel-1.tar.gz` sha256 0c19…; 원래 경로 칸 ppc 1–23·25–46 과 위 함수 자리; 고지 칸 `07_kernel/LICENSES/APSL-1.0.txt`, 고지 판단은 사용자의 것; 바뀐 것 칸 함수마다 출처와 SPARC 차이, 원본 범위, 파일 SHA; 기록 칸 기록 셋.
   - MODIFICATIONS 두 행(`| 2026-12-11 | `, `plan 1003 (D340, D341)`; 복사 행 근거 칸에 `06_reconstruction/evidence/sparc-fault_copy.diff`).
   - 근거 차이 `06_reconstruction/evidence/sparc-fault_copy.diff`: `diff -u` 로 ppc 파일 → 07 SPARC 파일(이름표는 두 경로, 시각 없음; `sparc-kdp_machdep.diff` 꼴).
   - 06 기록 `06_reconstruction/evidence/sparc-machine_clock_fault_copy.md`(새 파일): 두 파일의 함수별 출처(시계: 07 x86 짜임과 SPARC 바이트, `_hardclock_init` 의 Darwin 일치; 복사: 위 1002.5 의 쓰임과 ppc 함수 자리), 원본 범위, 기록 링크. PROVENANCE 두 행의 근거 칸에도 이 파일을 적습니다(AGENTS.md: 파일·함수별 출처를 PROVENANCE 와 06 에).
   - README: §1000 문장이 있는 항목(줄 46, 나눈 항목 45) 끝에 한 문장(줄바꿈 60 그대로; 앞 토큰 64 개는 각 한 번 그대로, 새 경로 둘·`--plan 1003` 각 한 번; 붙일 자리와 토큰 수는 python 으로 단정).
4. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯 [377, 2465, 2466, 3959, 4147]):
   - 머리 설명 §1003 문단, `SPARC_C` 두 항목(1003), 상수 `STAGE_1000`·`STAGE_1000_SHA`(fe592d41…)·`CC1003 = {경로: SHA}`, `precheck_1003`(`precheck_1000` 꼴, 2 × 3 = 6), 사슬 `ts`·`pre`(맨 앞), 관문 `(1000, STAGE_1000)`(85, 새 `sparc1000`, 조건 `PLAN >= 1003`), 허용 계획 1003.
   - 시험 `test_precheck_1003`(94 → 95). 고치기 스크립트 `scratch/p1003/edit_stage1003.py` 는 difflib 로 바뀐 옛 줄을 단정합니다.
5. **스테이지** `m3p1003-stage` 예측 928·`replaced` 73·`added` 46, 사전 검사 6. 바탕 `m3p1000-stage` 와 비교해 새 경로 둘만 더해져야 합니다. **관문** 85.
6. **명령** `m3p1003-cc`: `m3p1000-cc` 줄(`V1000__` → `V1003__`, 출력 낱말만) 다음에 n01 탐침 명령 넷을 붙이고, 컴파일 줄의 출력만 `N1003n01__C__machine_clock.o` → `V1003__S4_043__machine_clock.o`, `N1003n01__F__fault_copy.o` → `V1003__S4_044__fault_copy.o` 로 바꿉니다. 탐침 줄은 `m4_sparc_ccn.commands('n01')` 이 얼린 `m4p1003-sparc-n01.cmd` 와 같음을 먼저 단정합니다. RUN 550·EXPECT 276.
7. **실기** `scratch/p1003/run1003.sh`(`run1000.sh` 꼴; 바꿀 자리는 diff 로 확인). 지문 기준 `08_build/artifacts/m4p1003/n01-tools-post.txt`.
8. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-cc-adopt-20261211.json`; 새 도구 `m4_sparc_ccadopt.py` 는 `m4_sparc_ppadopt.py` 를 바탕으로, 차이는 `scratch/p1003/ccadopt-vs-ppadopt.diff`):
   - 274 객체가 `m3p1000-cc` 와 파일째 같고, 명령 0–545 의 상태·로그가 같아야 합니다.
   - 새 객체 둘: 코드 뷰가 n01 탐침 객체와 같고 p07 탐침 객체와도 같음(판정 조건; 파일째 같음과 stab 은 기록만), `-M`·컴파일 로그가 n01 탐침 로그와 바이트째 같고 stderr 빔, ccm 판정으로 복사 'supported'·시계 'text and const supported, bss unverified'.
   - 단위 조건(§1000 `unit_ok` 를 ccm 판정에 맞게 바꿈): 둘 다 `const.ok` 참, `text_const_supported` 참, 코드 뷰 n01·p07 둘 다 같음, 로그 같음, stderr 빔, 상태 `['0', '0']`, COMMON 은 `[['_master_cpu', 8]]` 하나뿐(§1000 의 `commons == []` 는 쓰지 않음; §994 kdp 도 같은 COMMON). 시계는 상태 'text and const supported, bss unverified'·`supported` 거짓·`bss_only_unverified` 참·bss 분류 CODE+BSS_INFERRED, 복사는 'supported'·`supported` 참·bss 분류 없음. ccm 의 `spec` 에는 `data` 가 없으므로 §1000 의 자료 검사는 쓰지 않습니다.
   - 시계 `__bss`: `zerofill_sparc.analyse` → 앞 후보 35 와의 겹침(`m5_sparc_minimon.overlaps`, 반쯤 열린 구간) → `conclude`. 후보 [0xf0131468, 0xf0131498)·검사 일곱 참·음성 잡힘·겹침 없음·`reference-inferred` 일 때만 CODE+BSS_INFERRED. 바탕 run 의 `__bss` 가 비지 않은 객체 35 = 앞 후보 35(`bss_set_ok`).
   - 받아들임 열쇠(§994 의 열셋 꼴: global·stage·gates·run·cohort·bss_set·units·provenance·modifications·readme·decision·notice·evidence_diff, 모두 참이어야 함): 위 단위 조건, `bss_set_ok`, 기록·객체·지문 고정값(기록 1002·n01·1000·994·923·964·981, 탐침 객체 넷, 지문), `notice_ok`(07 `fault_copy.c` 1–23 = ppc 1–23, 25 줄 Modified, 27–48 = ppc 25–46), `evidence_diff_ok`(지금 다시 만든 것과 같음), PROVENANCE(`authored`·`darwin01+authored`, 7 칸, 파일 SHA, 기록 셋)·MODIFICATIONS·README·D340/D341 행, 스테이지·관문.
   - **M4 장부** 491 → 514(OBJECT_MATCH 453·CBI 61; 이름 없는 0xf0097ab4 는 주소로).
   - 반영 기록 `limits` 에 기록 1002 의 "Darwin 0.1 ppc fault_copy.c compared for shape only" 글을 바로잡습니다. 함수별 쓰임은 1002.5 의 기록 그대로입니다: `lbcopytoz` 는 Darwin ppc 몸과 같은 짜임(ANSI 꼴), `copyinstr`·`copyoutstr` 는 Darwin 의 고리와 변수 이름을 따름, `copyin`·`copyout`·`copyinmsg`·`copyoutmsg`·`copywithin`·`copystr` 는 SPARC 바이트에서 씀(difflib 비율은 참고로만 적음). 새 머리 주석·PROVENANCE·MODIFICATIONS·06 기록도 같은 글로 씁니다.
9. **시험·회귀·검증**
   - **시험** `test_m4_sparc_ccn.py`·`test_m4_sparc_ccadopt.py`(음성 사례: 탐침 줄 수·출력 이름·합친 단위 줄이 섞임·bss 분류 조합·고지 줄).
   - **회귀**: 110 + §1000 반영 비교 = 111. `scratch/p1000/regress.py` 를 `scratch/p1003/regress.py` 로 옮기고 새 일 `('m4_sparc_ppadopt.py', 'compare', 1000)`, 출력 `scratch/p1003/re%d.json`, 기준 `scratch/p1000/re%d.json`(925 특례의 기준 경로도 `scratch/p1000`), 929 예외 유지. 도구 칸 차이는 `stage_sparc.py` 만 허용, `ALL True 111` 이 아니면 종료 1.
   - **독립 검증** `scratch/p1003/verify1003.py`: verify1002 의 Mach-O 읽기·재배치 평가를 옮기고 프로젝트 도구는 쓰지 않습니다. 반영 객체 둘의 텍스트 재배치를 원본 자리에서 풀고, 시계 `__bss` 자리는 verify1000 처럼 HI22 구간과 LO10 나머지를 겹쳐 해가 하나인지 봅니다. `__const` 48 B 를 원본과 대고, 문서·고지 줄(ppc 와 바이트 비교)·근거 차이·스테이지·관문·명령·바탕 객체·로그·기록·장부를 봅니다.
   - **앞 검증기**(D246) verify1002 본문 예측 **47 / 50**.

### 1003.3 하지 않는 것
- 링크·부팅·커밋은 하지 않습니다. 합친 단위 `clockcopy.c` 는 07 에 두지 않습니다.
- p07 의 함수 몸·선언은 한 바이트도 바꾸지 않습니다(바뀌는 것은 머리 주석·MARK·고지뿐).
- 앞 기록·도구·검증기(`m4_sparc_ccm.py`·`m4_sparc_ppadopt.py`·`zerofill_sparc.py` 포함)는 바꾸지 않습니다.
- n01 이 p07 과 코드가 다르면 07 에 쓰지 않고 멈춥니다.
- `_tick`·`_time` 등 미정의 이름의 정의와 소속은 이 계획 밖입니다.

### 1003.4 codex 교차검토(gpt-6.1-sol, 읽기 전용, 1003.1–1003.3 코딩 전) 판정과 계획 고침
- **먼저 제 잘못**:
  - (1) D339·D340 의 넷째 칸(1003.1 맨 앞).
  - (2) ppc 함수 자리 끝 줄 넷을 눈으로 적어 틀렸습니다(1003.1 에서 python 값으로 고침).
  - (3) 1003.2-8 에서 복사 함수의 쓰임을 "복사 함수 넷과 `copy*msg` 는 Darwin ppc 글을 따름" 이라 적어, 제가 1002.5 에 적은 쓰임(따른 것은 `lbcopytoz`·`copyinstr`·`copyoutstr` 셋, 나머지 여섯은 바이트에서 씀)과 어긋났습니다.
  - (4) 고지 탐침 스테이지를 "928 아님: 926 + 2" 라고 모순되게 적었습니다(926 + 2 = 928).
  - (5) 이름 찾기 결과를 "모두 부르는 쪽" 이라 적었으나 선언·주석도 있습니다.
  - (6) codex 와 따로, §1000 도구를 읽다가 찾은 빠짐: §1000 의 `unit_ok` 는 COMMON 이 없어야 하는데, 이번 두 객체에는 `_master_cpu`(8) COMMON 이 있습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. 1003.2-8 의 복사 쓰임 글이 1002.5(1396 줄)와 어긋남; 비율만으로는 실제 쓴 글을 정할 수 없음 | 계획 1396·1483 줄을 `sed` 로 열어 맞댐 | ✅ 채택(제 잘못 3). 1002.5 의 함수별 쓰임으로 통일하고, 머리 주석·PROVENANCE·MODIFICATIONS·06 기록·`limits` 에 같은 글을 씀 |
| 2. ppadopt 의 `text_data_supported`·`data.ok`·`commons == []` 는 그대로 못 씀; ccm 은 `text_const_supported` 를 돌려주고 `spec` 에 `data` 가 없음 | `m4_sparc_ccm.py` 234·267–268 줄(`text_const_supported`), 95 줄(`spec` 의 열쇠에 `data` 없음), `m4_sparc_ppadopt.py` 140–143 줄(`commons == []`, `data.ok`) | ✅ 채택. 1003.2-8 에 단위 조건을 따로 적음(COMMON 은 `_master_cpu` 8 하나만 허용; 제 잘못 6 과 같은 곳) |
| 3. 시계의 06 기록이 계획에 없음(AGENTS.md: 파일·함수별 출처를 PROVENANCE 와 06 에) | AGENTS.md 5 줄, `06_reconstruction/README.md` 를 열람. `grep -rln 'peekpoke\|plan 1000'` 로 §1000 의 06 기록 없음 확인, `06_reconstruction/evidence/` 의 `sparc-*` 46 개는 Darwin·NeXTMach 글을 쓴 파일의 diff 와 `sparc-overlay.md` 뿐 | ⚖️ 부분 채택. 두 파일을 함께 다루는 06 기록 하나(`sparc-machine_clock_fault_copy.md`)를 더함. §935 이후 바이트에서 쓴 SPARC 파일들에 06 기록이 없는 앞선 관행은 이 계획에서 고치지 않고 보고에 적음 |
| 4. "928 아님: 926 + 2" 모순 | 계획 1458 줄 열람, 926 + 2 = 928(`_calc.out`) | ✅ 채택(제 잘못 4) |
| 5. 이름 찾기 결과에 선언·주석이 섞임 | `kern_clock.c:131` `extern ns_time_t clock_value();`, `callout.c:42` `extern callout_time_t clock_value();`, `ipc_kmsg.c:692` 주석 `Successful copyin.` 을 `sed` 로 열람 | ✅ 채택(제 잘못 5) |
| 6. 1003.1 의 수·SHA·줄 번호가 모두 맞음(facts·calc 를 다시 돌려 같은 출력) | 이 세션에서 제가 돌린 `_facts.out`·`_calc.out`·`_ppc_ranges.out` 과 같은 값임을 확인. codex 의 재실행 자체는 근거로 쓰지 않음 | ✅ 사실(제 출력 기준) |
| 7. ccm 서명 다섯이 제 가정대로 | `m4_sparc_ccm.py` 146·200·213·232·408 줄 `def` 를 grep 으로 확인(이 세션 `grep -n "def "` 출력) | ✅ 사실 |
| 8. 코드 뷰는 `obj_view(...)[0]` 로 대야 함(둘째 값은 stab) | `m4_sparc_ckd.py` 71–82 줄 열람(`return dict(...), stabs`), `m4_sparc_ppadopt.py` 의 `[0]` 사용 | ✅ 채택(구현에서 지킴) |
| 9. README 앞 토큰 64 개가 각 한 번, 새 토큰 셋은 0 번, 항목 45 에 붙임 | python: `TOK59 + NEW5` 64 개 모두 1 번, `--plan 1000` 이 든 항목 [45], 새 토큰 [0, 0, 0] | ✅ 채택(1003.2-3 에 적음) |
| 10. 회귀 고칠 곳: 새 일 `('m4_sparc_ppadopt.py','compare',1000)`, 출력 p1003, 925 기준 p1000, 기준 p1000, 끝 수 111, 929 예외 유지 | `scratch/p1000/regress.py` 1–124 줄 열람(64 줄 뒤 일 목록 끝, 96·104·115·124 줄) | ✅ 사실(제 계획과 같음, 끝 수 111 을 구현에서 바꿈) |
| 11. verify1002 지금 49/50, 계획 뒤 47/50(340·347·352 줄 검사) | 지금 수는 D341 을 적은 뒤의 예측과 같음; 반영 뒤 실행으로 확인 | ⏭️ 예측은 실행으로 확인(아래 결과) |
| 12. `stage_sparc.py` 는 스테이지 디렉터리만 막고(2439 줄) manifest 는 늘 씀(2471 줄) | `sed -n 2436,2442p`·`2469,2473p` 로 열람: `assert not os.path.exists(stage)`, `json.dump(man, open(stage + '.manifest.json', 'w'))` | ✅ 채택. 스테이지를 만들기 전에 디렉터리와 manifest 가 둘 다 없음을 단정함 |
| 13. 장부·스테이지·RUN 예측 수가 맞음 | `_calc.out`(python) | ✅ 사실 |
| 14. 분류(시계 `authored`·복사 `darwin01+authored`)는 타당, D030 해당 없음 | AGENTS.md 의 D030 문장, ppc 파일 경로(`kernel/machdep`) | ✅ 사실 |

### 1003.5 결과(2026-12-11; 실기는 컴파일만, 커밋 안 함)
- **제 잘못 넷**(모두 결과 전에 바로잡음):
  - 관문 작업 디렉터리를 선례(`m3p1000/gates`)와 달리 `08_build/artifacts/m3p1003` 바로 아래에 만들었습니다. 이 출력과 첫 실행이 남긴 `m3p1003-g1x-stage`·`.manifest.json`·`.cmd`(오늘 22:43 에 제 실행이 만든 것임을 시각으로 확인)를 지우고 `m3p1003/gates` 에서 다시 돌렸습니다.
  - `run1003.sh` 를 만드는 스크립트에서 바꿀 자리 수를 6 으로 적었는데 8 이 맞았고, 마지막 단정이 제가 새로 쓴 머리 줄의 `m3p1000-cc` 에 걸렸습니다. 둘 다 파일을 쓰기 전에 멈췄고, 머리 줄을 빼고 검사하도록 고쳤습니다.
  - verify1003 을 조립하는 스크립트의 import 검사가 docstring 의 "from the text…" 줄에 걸렸습니다. ast 로 import 만 보도록 고쳤습니다.
  - verify1003 첫 실행이 56/57 이었습니다. APSL 시작 표지를 ppc 2–3 줄에서 찾도록 썼는데, 실제로는 4 줄(` * @APPLE_LICENSE_HEADER_START@`)에 있습니다. 바이트 비교 조건 여섯은 모두 참이었고, 그 첨자만 고쳐(보존본 `verify1003.py.bak-1`·`verify1003.out.bak-1`) 57/57 이 되었습니다.
- **n01 글**(`make_n01.py`): `machine_clock.c` 06606bbe(246 줄), `fault_copy.c` 6f73b994(227 줄). 주석과 빈 줄을 빼면 p07 글과 같습니다.
- **고지 탐침**(`m4_sparc_ccn.py` cf965a6b, 시험 `test_m4_sparc_ccn.py` dafe8ee6 6 OK): 스테이지 `m4p1003-n01-stage` 928, run `m4p1003-sparc-n01` 명령 넷 모두 상태 0, 지문 = m4p1002 p07. 비교 두 번 바이트째 같음, 기록 `m4-sparc-ccn-1003-20261211.json` 907bcba1. `supported_n01` 참: 시계 'text and const supported, bss unverified', 복사 'supported', 둘 다 p07 과 코드 뷰·로그가 같고 파일은 다름(stab 차이 180·173, 줄 번호 디버그 항목뿐).
- **07**(`scratch/p1003/write1003.py`, 단정 먼저·보존본 다음·쓰기 마지막):
  - 새 파일 둘 = n01 바이트 그대로, 모드 644.
  - PROVENANCE 1,381 → 1,383(`authored`, `darwin01+authored`), MODIFICATIONS 916 → 918, README 줄바꿈 60 그대로(46 번째 항목 끝에 한 문장).
  - 근거 차이 `06_reconstruction/evidence/sparc-fault_copy.diff`(773e5f81, 552 줄), 06 기록 `sparc-machine_clock_fault_copy.md`(0b19559f).
- **`stage_sparc.py`** 4,164 → 4,191 줄(68744cb8). 바뀐 옛 줄은 [377, 2465, 2466, 3959, 4147] 입니다. `test_stage_sparc.py` 는 4,701 → 4,774 줄(1c8654e7)이고, 시험 95 OK 입니다.
- **스테이지** `m3p1003-stage`: 928·`replaced` 73·`added` 46, 사전 검사 6/6, manifest 52c23bdf. **관문** 85 모두 참(새 `sparc1000`).
- **새 도구** `m4_sparc_ccadopt.py`(3c94b028; 앞 도구와의 차이 `scratch/p1003/ccadopt-vs-ppadopt.diff` 515 줄)와 시험 `test_m4_sparc_ccadopt.py`(1187808d, 12 OK).
- **명령** `m3p1003-cc.cmd`(753f9f88): RUN 550·EXPECT 276.
- **실기** `run1003.sh`: 지문은 앞뒤 같고 = m4p1003 n01. DONE 550, 상태 550 개 모두 0.
- **반영 비교**(두 번 바이트째 같음; 기록 `m4-sparc-cc-adopt-20261211.json` 03e8c6e7 = `cc1.json`):
  - 받아들임 열쇠 열셋과 `accepted` 가 참입니다.
  - 274 객체는 `m3p1000-cc` 와 파일째 같고, 명령 0–545 의 로그·상태가 같습니다.
  - 새 객체 둘은 n01 탐침 객체와 파일째 같고, 코드 뷰는 p07 객체와도 같으며, 로그는 n01 로그와 같습니다. COMMON 은 `_master_cpu` 8 하나뿐입니다.
  - fault_copy: 'supported'(L1 OBJECT_MATCH).
  - machine_clock: 'text and const supported, bss unverified'. `__bss` 는 [0xf0131468, 0xf0131498)에 놓였고(참조 56: HI22 26·LO10 30), 앞 후보 35 와 겹침이 없으며, 결론 `reference-inferred` 로 CODE+BSS_INFERRED 입니다.
  - `bss_set` 은 35 = 35 입니다.
  - **M4 장부** 491 → 514(OBJECT_MATCH 453·CBI 61). 이름 없는 정적 0xf0097ab4(176 B)는 주소로 따로 적었습니다.
  - 기록의 `limits` 에 함수별 쓰임을 1002.5 그대로 적어, 기록 1002 의 "compared for shape only" 문구를 바로잡았습니다(기록 1002 자체는 바꾸지 않음).
- **회귀** `scratch/p1003/regress.py`: ALL True 111(새 일 1000 포함; 도구 칸 차이는 `stage_sparc.py` 뿐, 925·929 특례 예측대로).
- **독립 검증** `scratch/p1003/verify1003.py`(c85c13d3): 57/57.
  - bss 를 따로 풀어 낸 결과: HI22 26·LO10 30 에서 0xf0131468, 해가 하나입니다.
- **앞 검증기**(D246) verify1002 본문: **47/50**, 예측과 같습니다. BAD 는 셋(마지막 결정 행이 이제 D341, 07 새 파일과 `stage_sparc.py`, git)입니다(`scratch/p1003/_verify1002-post1003.out`).
- **아직 하지 않은 것**: 커밋. `_tick`·`_time` 등 미정의 이름의 정의. 앞서 받아들인 SPARC 파일 가운데 06 기록이 없는 것(1003.4 항목 3 의 관행 차이; 사용자에게 보고).

## 1004. M4-SPARC-74 — D342: fillsysinfo·memerr·fpu 부분의 바이트 탐침(2026-12-11; 컴파일만, 07 불변)

### 1004.1 사실(python; `scratch/p1004/facts1004.py` → `_facts.out`, 셈 `calc1004.py` → `_calc.out`; 원본 `03_original/sparc/binaries/mach_kernel`)
- **텍스트** [0xf0098140, 0xf0098e88) 3,400 B, §962 항목 16 개(이어져 있음; 모두 `save` 하나로 열고 `ret; restore` 로 닫음). §1001 의 단서로 세 부분입니다(원래 파일의 증명이 아님):

| 부분(가칭) | 텍스트 | 크기 | 항목 | 자료 |
|---|---|---|---|---|
| fillsysinfo(F) | [0xf0098140, 0xf0098a44) | 2,308 B | 8: `_map_wellknown_devices`, 이름 없음 0xf00981d0(376 B), 이름 없음 0xf0098348(504 B), `_fill_machinfo`, `_fill_hostidinfo`, `_fill_node`, `_fill_nodeinfo`, `_fill_modinfo` | [0xf0112910, 0xf0113470) 2,912 B |
| memerr(M) | [0xf0098a44, 0xf0098ab0) | 108 B | 2: `_sun4m_memerr_init`, `_sun4m_ebe_handler` | [0xf0113470, 0xf0113478) 8 B |
| fpu(P) | [0xf0098ab0, 0xf0098e88) | 984 B | 6: `_fpu_ctxalloc`, `_fpu_ctxfree`, `_fpu_fork_context`, `_fp_traps`, `_fp_is_disabled`, `_fp_runq` | [0xf0113478, 0xf01134e8) 112 B |

- `save` 의 틀 크기: -104 가 아홉 개, -304(0xf00981d0), -488(0xf0098348), -136(`_fill_hostidinfo`), -144(`_fill_node`·`_fill_modinfo`), -152(`_fp_is_disabled`·`_fp_runq`).
- **자료**(모두 `__DATA,__data`; `__bss`·`__const` 는 쓰지 않음, §1001.1):
  - F: SCCS 글 `@(#)fillsysinfo.c 1.60 94/01/03 SMI`(0xf0112910, 36 B) → 외부 기호 26 개(`_sbus_numslots` … `_debug_fillsysinfo` 는 0 이 대부분인 표, `_psname` … `_psproc` 는 OBP 속성 이름 글 배열, `_pscpu` 는 "cpu") → `_pscpu` 뒤 [0xf0112df4, 0xf0113470) 1,660 B 는 이름 없는 정적 자료(12 B 꼴 표와 그 글, 함수 본문 글, 속성 표, 20 B 여섯의 장치 설명 표). 포인터로 보이는 낱말 110 개가 모두 이 이름 없는 구간에 있고 모두 F 자료 안을 가리킵니다(값이 원본 `__data` 범위 안인 4 B 맞춤 낱말을 센 것이며, 포인터임은 탐침 객체의 재배치로 확인함).
  - M: `_report_ce`(1)·`_efervalue`(0x101).
  - P: `_fp_ctxp`(0xf0113478, 값 0) 뒤 글 셋(`Can't allocate FPU context structure!`, `fp_traps: bad ftt`, `fp_disabled: no FPU but EF bit set`, 끝 0xf01134e3) → 0 다섯 바이트 → 0xf01134e8 의 받아들인 `in_cksum` 자료.
  - 합 3,032 B. 그 앞 [0xf01128b1, 0xf0112910) 95 B(`_fpu_exists`·`_fpu_version`·`_v_*` 14 낱말; `_v_memerr_init`·`_v_ebe_handler` 는 M 의 두 함수를 가리킴)는 주인을 정하지 못했고(§1001.2) 이 탐침의 단위에 넣지 않습니다.
- **참고 글**: `01_resources`·`07_kernel`(linux 트리 제외)에서 이 이름들(`fpu_ctxalloc`·`fp_ctxp`·`mod_info`·`mach_info`·`sbus_basepage`·`map_wellknown_devices`·`fill_machinfo`·`memerr_init`·`fpu_exists`·`debug_fillsysinfo` 등)과 파일 이름(`fillsysinfo`·`memerr`·`sun4m`)을 찾았으나 정의는 없습니다. 걸린 것은 받아들인 `midasm.s` 의 참조와 `intr_iom.c` 의 부분 선언 `struct modinfo` 뿐입니다. 글은 원본 바이트에서 씁니다(D024·D237; SunOS 글은 보지 않음).
- **바탕**: 스테이지 `08_build/runs/tools/m3p1003-stage`(928, manifest 52c23bdf), 컴파일 줄은 §1002 와 같이 G1X `machdep.c` 줄을 SPARC 로 옮긴 꼴, 지문 기준 `08_build/artifacts/m3p1003/tools-post.txt`.
- **앞 검증기**: verify1003 은 커밋과 D342 뒤 지금 54/57 입니다(`scratch/p1004/_verify1003-now.out`; BAD 는 D342 마지막 행·커밋 뒤 git 상태·HEAD). §1004 는 07·앞 도구·앞 기록을 바꾸지 않으므로 끝난 뒤에도 54/57 을 예측합니다.

### 1004.2 방법(§999 탐침의 자료 판정 + §1002 의 머리·몸 조립)
1. **새 도구** `10_tools/reconstruction/m4_sparc_fsm.py`(+ 시험 `test_m4_sparc_fsm.py`): `m4_sparc_ppm.py` 와 `m4_sparc_ccm.py` 를 바탕으로 씁니다. 앞 도구는 바꾸지 않습니다.
   - 몸 셋 `F`·`M`·`P`(함수 이름·주소·크기, 이름 없는 둘은 가칭 local). **1004.4 에서 고침**: M 은 F 의 정적 장치표를 읽으므로 F 와 한 객체여야 합니다. 단위 셋: `fsysmem`(F+M), `fpu`(P), `fsysmemfpu`(F+M+P). 꼴 둘: FM_P = FM·P, S1 = FMP. 꼴은 그 단위가 모두 'supported' 일 때 지지됩니다.
   - 단위 글 = 공유 머리 `head.c`(MARK 로 끝남) + 몸 글을 차례대로 붙인 것(§1002 꼴, 바이트째 조립). 탐침 경로 `src/machdep/sparc/<unit>.c`.
   - 단위마다 판정(§999 꼴): 관문(텍스트 정의 이름·자리·차례, 이름 없는 둘은 local 이고 이미지 이름을 갖지 않음, 정의되지 않은 기호는 원본 SECT 이름, COMMON 은 원본에 정의된 이름(크기·원본 절은 기록만, 판정 밖; 1004.4), `__bss`·`__const` 없음, 자료 외부 기호의 이름과 자리는 정확히, 국소 자료 기호는 이미지 이름이 아니고 절 안이면 허용(§984 fbm 꼴), MH_OBJECT·SPARC·절 목록·맞춤·이름 겹침 없음·외부 재배치가 국소를 가리키지 않음·국소/scattered 재배치 대상이 절 안), L1(텍스트와 `__data` 를 원본 자리에 놓고 바이트·참조 비교), 자료 검사 `data_check`(재배치 밖 바이트 = 원본, 재배치 자리 = 원본의 포인터 낱말 자리 목록, 재배치 값은 L1 로, 덮지 않는 꼬리는 0, 길이 범위: FM 2,920, P 107–112, FMP 3,027–3,032 — 안쪽 몸의 자료는 원본 구간 그대로, 마지막 몸의 꼬리만 0 채움을 허용; 글 자리는 포인터 낱말과 겹치지 않는 실제 글만).
   - 상태: 'supported'(L1 OBJECT_MATCH, 자료 검사 참) / 'not supported' / 'gate'. bss 가 없으므로 §999 의 bss 상태는 쓰지 않습니다.
2. **되풀이**: `scratch/p1004/iter/pNN/parts/{head.c, F.body, M.body, P.body}` → `pNN/<unit>.c`. 스테이지 `m4p1004-pNN-stage` = `m3p1003-stage` + 단위 셋(928 + 3 = 931; 스테이지 디렉터리와 manifest 가 없음을 먼저 단정). 명령 여섯(단위마다 `-M`·컴파일)과 EXPECT 셋. 실기 `scratch/p1004/run1004.sh NN`(`run1002.sh` 꼴, NN 은 01–15; LOCK·gnfsd 검사, 지문은 앞뒤 같고 = m3p1003 post). 비교 `compare NN OUT`. 줄마다 `iter.tsv` 에 적습니다.
   - 한 되풀이에서는 글만 고칩니다(도구·판정은 바꾸지 않음; 도구를 고쳐야 하면 멈추고 계획에 적은 뒤 다시 시험). 함수 맞대기는 §1002 의 `odis1002.py` 꼴 보조 스크립트로 합니다.
   - 되풀이 상한 15. 꼴 하나가 지지되면 그 되풀이의 비교를 두 번 돌려 바이트째 같은지 보고, 기록 `09_validation/reconstruction/m4-sparc-fsm-1004-20261211.json` 을 남깁니다(날짜는 기록 날). 상한까지 지지되지 않으면 가장 가까운 되풀이를 기록하고 멈추어 보고합니다.
3. **글 쓰기 규칙**: C89 꼴, GCC 2.7 로 컴파일(07 의 다른 SPARC 단위와 같은 줄). 함수 몸·자료 표는 원본 바이트에서 씁니다. 구조체·필드·정적·이름 없는 함수 이름은 가칭이고, 머리 주석에 "탐침용, 이름 가칭" 을 적습니다. 원본에 없는 기능을 더하지 않습니다.
4. **검증**: 독립 검증기 `scratch/p1004/verify1004.py`(verify1003 의 Mach-O 읽기·재배치 평가를 그대로 옮기고 프로젝트 도구는 쓰지 않음): 지지된 꼴의 객체마다 텍스트·자료 재배치를 원본 자리에서 풀어 원본과 같음, 자료 바이트·포인터 자리 110(F), 기록·스테이지·명령·로그·지문·git. 앞 검증기 verify1003 본문 예측 **54/57**.
5. **결과·보고**: 1004.5 에 결과, HANDOFF·메모리 갱신. 07 반영은 사용자 결정(다음 절).

### 1004.3 하지 않는 것
- 07·`stage_sparc.py`·앞 도구·앞 기록은 바꾸지 않습니다. 링크·부팅·커밋은 하지 않습니다.
- 95 B 자료(`_fpu_exists`·`_fpu_version`·`_v_*`)의 주인, `_small_4m`·`_beval` 등 밖 자료의 정의는 이 절 밖입니다.
- SunOS 등 밖의 글은 보지 않습니다(D237). Linux 글은 보지 않습니다(D055).

### 1004.4 codex 교차검토(gpt-6.1-sol, 읽기 전용, 1004.1–1004.3 코딩 전) 판정과 계획 고침
codex 주장 스물을 원문(파일·줄)과 python 으로 하나씩 다시 보았습니다(`scratch/p1004/check1004codex.py` → `_check1004codex.out`, `_verify1003-now.out`). 틀린 주장은 없었습니다. **제 잘못 하나(codex 도 놓침)**: 1004.2 의 단위 여섯·꼴 넷은 M 을 F 와 떼는 꼴(S3·F_MP, 단위 `memerr`·`memfpu`)을 넣었으나, `_sun4m_memerr_init`(0xf0098a4c `lduh [%g2+522]` = 0xf0112e0a)이 F 의 이름 없는 장치표(0xf0112df4, 12 B 항목)의 둘째 항목("eccmemctl")의 +10 을 읽습니다. 원본 이미지에는 국소 기호가 없고(0 개) 그 표 자리에 외부 이름도 없으므로 정적이며, 다른 객체가 이름으로 가리킬 수 없습니다. 그래서 M 을 F 와 한 객체로 두는 꼴만 남깁니다. 또 1004.1 의 제 "-104 가 열 개" 는 python 셈으로 아홉으로 고쳤고(붙이기 전), 이 표의 줄 인용 일곱(ppm 119·125·196·213·232·265, ccm 317)을 눈으로 적었다가 python 대조로 바른 줄로 고쳤습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1–3. 항목 8/2/6·2,308/108/984 B·합 3,400, 틀 크기, 자료 2,912/8/112 B·외부 기호 26/2/1 이 맞음 | `_facts.out`·`_calc.out`(python, 이 절 1004.1) 다시 읽음; 틀 크기 Counter(-104:9, -144:2, -152:2, -304:1, -488:1, -136:1) | ✅ 사실 |
| 4. 포인터 후보 110 은 컴파일 전 후보 수 | `_calc.out` "pointer words 110 all in F data True" | ✅ 사실(1004.1 에 이미 "포인터임은 재배치로 확인" 이라 적음) |
| 5. 글 끝 0xf01134e3, 0 다섯 바이트, P 107–112 | `_check1004codex.out`: pad 0000000000, P 107 112 | ✅ 사실 |
| 6. 95 B 는 객체가 가진 자료가 아니라 둘레이며, §1001 은 객체 자료 88 B 이하라 함 | 계획 1280 줄 "객체가 가진 자료는 88 B 이하" 읽음 | ✅ 채택: 1004.3 에 "탐침이 지지되어도 95 B 주인은 열림" 을 그대로 둠 |
| 7. 꼴 넷은 F/M/P 셋 나눔의 전부(더 잘게 나눈 꼴·자료만의 객체는 제외) | 네 꼴 셈은 맞음 | ⚖️ 부분: 사실이나, 위 제 잘못으로 M 을 떼는 둘은 뺌(남는 꼴 FM_P·S1) |
| 8. 합친 단위 길이 FM 2,920, MP 115–120, FMP 3,027–3,032; 안쪽 몸은 원본 구간 그대로, 마지막 꼬리만 변함 | `_check1004codex.out` 같은 수; `m4_sparc_ppm.py` 122–127(안쪽 몸 이어짐 단정, 오프셋은 원본 주소 차) | ✅ 채택: 1004.2 길이 범위 고침(MP 는 단위 삭제로 쓰지 않음) |
| 9. 덮지 않는 꼬리 0 규칙은 마지막에만 | ppm 270·273(`tail = orig[len(db):]`, `uncovered_zero`) | ✅ 채택 |
| 10. 머리·몸 조립은 자료 배치를 보장하지 않음, 머리에 뜻하지 않은 초기화 정의를 두지 말 것 | 사실(탐침이 보여야 할 것) | ✅ 채택: 머리에는 선언·형만 둠 |
| 11. 같은 객체 안 글을 가리키는 재배치는 L1 이 local/scattered 모두 대상 절의 delta 로 풀어 주소를 견줌 | `l1_sparc.py` 68–74(`target_section`: scattered 는 `r_value` 로 절, local 은 `symbolnum`) 읽음 | ✅ 사실 |
| 12. data_check 는 재배치 자리를 견주고 값은 L1 이 봄; 4 B VANILLA·pcrel 아님 | ppm 241–249(`reloc_mask` 단정), 252–276(`data_check`) 읽음 | ✅ 사실(ppm 꼴 그대로 옮김) |
| 13. 다른 객체 자료를 가리키는 포인터는 여기 없음 | `_calc.out` "all in F data True" | ✅ 사실 |
| 14. ppm 의 정의 관문은 국소까지 고정 목록과 견주므로 가칭 정적이면 거짓 거절; fbm 은 외부·국소를 가름 | ppm 197(`ddefs` 에 국소 포함)·222(`definitions_ok`), fbm 193–194(`dext`·`dloc`)·213–214 읽음 | ✅ 채택: fbm 꼴 |
| 15. ppm `original_ok` 의 "남은 바이트 0" 을 옮기면 안 됨(F 에 0 아닌 수 필드), 훑기 STR 이 모두 글은 아님(0xf0112fc6 은 0xf0112fc4 포인터 안) | ppm 501 줄 `all(cov[j] or d[j] == 0 …)`; `_check1004codex.out`: 0xf0112fc4 = f0112a5c, 0xf0112fc6 = `*\`; 장치표 0xfefe0000 등 | ✅ 채택: 원본 점검은 기호·포인터 자리 110·실제 글 목록(포인터와 겹치지 않음)으로 |
| 16. 관문 전부(MH_OBJECT·절·맞춤·이름 겹침·targets_inside·외부→국소 없음·stderr·고정 자리·L1 이유·data_check)를 밝힐 것 | ppm 185–235(`gates`), fbm 141(`reloc_targets`)(`reloc_targets`: L1 local 경로는 절 안을 보지 않음) 읽음 | ✅ 채택: 1004.2 관문 줄 고침 |
| 17. COMMON 을 원본 `__common` 이름으로 묶는 것은 앞 도구보다 엄함; 크기는 판정 밖임을 밝힐 것 | ppm 231(`COMMON and e and n in original_names`); 계획 1351(크기 기록만); `_check1004codex.out`: `_hostid` 등 다섯은 `__common`, `_fpu_exists` 는 `__data`(가칭 정의로 COMMON 이 되면 엄한 규칙이 다른 이유로 거절) | ⚖️ 부분 채택: 앞 도구 규칙(원본 정의 이름)으로 판정, 원본 절·크기는 기록만 |
| 18. 스테이지 928→934, 명령 12, EXPECT 6 은 맞으나 run1002.sh 는 NN 을 12 까지만 받음 | `run1002.sh` 3 줄 `0[1-9]|1[0-2]` 읽음 | ✅ 채택: run1004.sh 는 01–15(단위 셋으로 931·6·3 이 됨) |
| 19. 고정값·`original_ok`·`base_check`·collect-ok·지문·도구 해시를 지키고, manifest 없음도 단정할 것; 상한은 노력 한계 | ccm 288(`base_check`), 320(`assert not os.path.exists(st)` — 디렉터리만) 읽음 | ✅ 채택: 디렉터리와 `.manifest.json` 둘 다 없음 단정; 상한 소진은 "재구성 불가" 가 아님을 결과에 밝힘 |
| 20. verify1003 지금 54/57, 예측 유지 | 제가 돌린 `_verify1003-now.out` 54/57(BAD 셋: DECISIONS·git·HEAD) | ✅ 사실 |

### 1004.5 결과(2026-12-11; 실기는 컴파일만, 07 불변, 커밋 안 함)
- **제 잘못 하나**: p01 비교 명령에서 `scratch/p1004/cmp` 디렉터리를 만들기 전에 출력 돌림을 걸어 첫 명령이 셸에서 멈췄습니다(비교는 돌지 않음). 디렉터리를 만든 뒤 같은 비교를 다시 돌렸습니다.
- **결과**: 되풀이 넷째(p04)에서 세 단위 `fsysmem`·`fpu`·`fsysmemfpu` 가 모두 'supported'(L1 OBJECT_MATCH, 자료 검사 참)이고, 꼴 FM_P 와 S1 이 둘 다 지지됩니다. 바이트는 F+M / P 두 파일과 한 파일을 가리지 못합니다(§995 의 C1–C3 와 같은 처지).
- **되풀이**(`scratch/p1004/iter.tsv`, 상한 15 중 4 사용; 함수 맞대기 `odis1004.py`, 요약 `show1004.py`):
  - p01: 원본 바이트에서 쓴 첫 글. 세 단위 모두 `__data` 는 처음부터 원본과 같았고(재배치 110 포함), 함수 열이 달랐습니다.
  - p02: 머리에서 pcb 안의 레지스터 묶음(+564)·`enum` 형 ftt·부호 없는 `pd_type`; `fill_node` 의 이름 읽기 실패 시 곧바로 돌아감; `fill_modinfo` 꼬리의 세 갈래 if; `fill_machinfo` 의 포인터 지역 변수; `map_dev` 의 `rp = regs` 선언 초기화; `fpu_fork_context` 의 레지스터 묶음 포인터; `fp_runq` 의 while 꼴. `fpu` 가 'supported' 가 되었습니다.
  - p03: `map_dev` 의 `dp = wkdevs` 선언 초기화, `fill_nodeinfo` 의 case 1 과 case 2 를 따로 둔 몸. 남은 차이는 `map_dev` 안쪽 페이지 고리의 명령 차례뿐이었습니다(참조는 같음).
  - p04: 페이지 고리를 `prom_map(dp->wk_vaddr + (pg << PGSHIFT), space, phys, NBPG); phys += NBPG; pg++;` 로 바꾸어 모두 맞았습니다.
- **p04 글**: `head.c` 9a969afe(216 줄), `F.body` 75e016ce(362), `M.body` 7b26db7d(20), `P.body` 3cddffa8(155). 단위 글은 머리와 몸을 바이트째 붙인 것입니다: `fsysmem.c` 457a0f8e(598), `fpu.c` 193697b0(371), `fsysmemfpu.c` c8578782(753). 이름은 모두 가칭입니다.
- **실기**: 스테이지 `m4p1004-p04-stage` 931(= m3p1003 928 + 3), run `m4p1004-sparc-p04` 명령 여섯 모두 상태 0, stderr 비어 있음. 지문은 p01–p04 모두 앞뒤 같고 m3p1003 post 와 같습니다.
- **객체**(SHA 앞 8 자리): `fsysmem` 602ca442(`__text` 2,416 B·재배치 329, `__data` 2,920 B·재배치 110, 국소 자료 이름 38), `fpu` 41372761(984 B·100, 107 B·0), `fsysmemfpu` a61db1cb(3,400 B·429, 3,027 B·110). COMMON 은 없습니다.
- **기록**: `09_validation/reconstruction/m4-sparc-fsm-1004-20261211.json` c8df01e4. 비교를 세 번(p04.json, p04b.json, 기록) 돌려 셋 다 바이트째 같습니다.
- **도구**: `m4_sparc_fsm.py` 85e29592(598 줄), 시험 `test_m4_sparc_fsm.py` 14071e34(265 줄) 10 OK. 실기 스크립트 `scratch/p1004/run1004.sh` 198fb1f5.
- **검증**: `scratch/p1004/verify1004.py`(f2e355b7; 프로젝트 도구를 쓰지 않고, 텍스트와 `__data` 를 원본 자리에 놓아 두 절의 재배치 칸을 모두 원본과 맞춤) **48/48**(`_verify1004.out`). 앞 검증기 verify1003 본문은 예측대로 **54/57**(`scratch/p1004/_verify1003-post1004.out`)이고, BAD 셋(DECISIONS 마지막 줄·git·HEAD)은 §1004 작업 전과 같습니다.
- **남은 것**:
  - 이름(파일·구조체·필드·정적·이름 없는 두 함수)은 가칭입니다. 국소 자료 이름 38 의 차례는 원본 자리와 같지만 이름은 증명되지 않습니다.
  - D0 앞 `__data` 95 B(`_fpu_exists`, `_fpu_version`, `_v_*`)의 주인은 아직 열려 있습니다.
  - 지지된 탐침은 채택이 아닙니다. 07 반영과 그 꼴(FM_P 또는 S1)은 사용자 결정입니다.

## 1005. M4-SPARC-75 — D343 반영: fillsysinfo·memerr·fpu 꼴 FM_P(§1004 p04)를 SPARC 덮어쓰기 새 파일 `fillsysinfo.c`·`fpu.c` 둘로, 머리 주석을 고친 글을 먼저 탐침한 뒤 276 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-12-12; 실기는 컴파일만; §1003 꼴)

### 1005.1 사실(python; `scratch/p1005/facts1005.py` → `_facts.out`, 예측 셈 `scratch/p1005/calc1005.py` → `_calc.out`)
- **꼴과 이름(권장안)**: 앞선 반영 §996(C2)·§1003(K2)은 두 꼴이 다 맞을 때 이름 묶음대로 나눈 꼴을 골랐습니다. 여기서도 FM_P 를 고릅니다.
  - `fillsysinfo.c` = 탐침 단위 `fsysmem`(몸 F + M). 이름은 원본 `__data` 0xf0112910 의 sccsid 문자열 `@(#)fillsysinfo.c 1.60 94/01/03 SMI` 를 따릅니다. `sun4m_memerr_init` 이 F 의 정적 장치표를 읽으므로 memerr 쪽은 이 파일에 둡니다(§1004.4). `sun4m_ebe_handler` 는 빈 함수로, 원본 차례대로 그 뒤에 놓입니다.
  - `fpu.c` = 탐침 단위 `fpu`(몸 P). 원본에 이름 단서가 없으므로 가칭이고, 탐침 경로 이름과 같습니다.
- **§1004 p04 글**(`scratch/p1004/iter/p04/`; 모두 ASCII, 줄 끝 공백 없음, 모드 664, 기록 1004 의 `source_sha256` 와 같음):

  | 글 | SHA | 줄 | 바이트 |
  |---|---|---|---|
  | `parts/head.c` | 9a969afe | 216 | 4,867 |
  | `parts/F.body` | 75e016ce | 362 | 10,151 |
  | `parts/M.body` | 7b26db7d | 20 | 244 |
  | `parts/P.body` | 3cddffa8 | 155 | 3,158 |
  | `fsysmem.c` | 457a0f8e | 598 | 15,262 |
  | `fpu.c` | 193697b0 | 371 | 8,025 |

  - 머리: 1–6 줄 탐침 주석("Plan 1004 probe (scratch only): …"), 7 줄 빈 줄, 8 줄 `#import <sys/types.h>`(유일한 import), 216 줄 MARK. 9–215 줄은 매크로·구조체·외부 선언으로, 두 몸이 함께 씁니다(F 쪽 장치·속성 구조체와 P 쪽 fpu 구조체가 섞여 있음).
  - 탐침 객체(`08_build/runs/m4p1004-sparc-p04/out/`):

    | 단위 | 객체 | 구역(재배치) | stab | 미정의 | COMMON |
    |---|---|---|---|---|---|
    | `fsysmem` | `P1004p04__FM__fsysmem.o` 602ca442 | `__text` 2,416(329)·`__data` 2,920(110) | 455 | 18 | 없음 |
    | `fpu` | `P1004p04__P__fpu.o` 41372761 | `__text` 984(100)·`__data` 107(0) | 252 | 16 | 없음 |

  - 탐침 로그: 명령 00/01(fsysmem)·02/03(fpu). `-M` stdout 318·310 B, 컴파일 stdout 0 B, stderr 모두 0 B. `-M` 첫 줄은 `fsysmem.o: src/src/machdep/sparc/fsysmem.c …`·`fpu.o: src/src/machdep/sparc/fpu.c …` 입니다. 따라서 `fillsysinfo.c` 로 이름을 바꾸면 그 `-M` 로그의 첫 줄 두 낱말이 달라집니다(`fpu.c` 는 같은 경로).
- **07 자리**: `07_kernel/v183.34/sparc/src/machdep/sparc/`(지금 22 파일). `src/machdep/sparc/fillsysinfo.c`·`fpu.c` 는 sparc·common 덮어쓰기, 07 본 트리, `m3p1003-stage` 어디에도 없습니다. 07 전체에서 `fillsysinfo*`·`fpu.c` 이름의 파일은 없고 `fpu.h` 는 `07_kernel/nextdev/architecture/i386/fpu.h` 하나뿐입니다(무관).
- **이름 정의**: 바탕 run `m3p1003-cc` 276 객체 가운데 함수 16(이름 없는 둘 포함 가칭)과 자료 29 이름을 정의(SECT·COMMON)하는 객체는 없습니다. 미정의로 부르는 곳: `_fp_ctxp`·`_fp_is_disabled`·`_fp_runq` 각 1 객체, `_mod_info` 2 객체. 07 SPARC·common·본 sparc 글에서 그 이름을 낱말로 쓰는 파일은 `sparc/src/bsd/kern/kern_uname.c`·`sparc/src/machdep/sparc/intr_iom.c` 둘입니다(정의 아님은 바탕 객체 기호로 확인).
- **바탕 run** `m3p1003-cc`: RUN 550·EXPECT 276, 마지막 `V1003__S4_044__fault_copy.o`, cmd 753f9f88, 주석 줄 1, DONE `m3p1003-cc 550`, FAILED 없음.
- **스테이지** `m3p1003-stage`: 928, `replaced` 73·`added` 46, 사전 검사 6, manifest 52c23bdf, `test_stage` = `m3p1000-stage`. **관문** 85(plan 1003, 모두 참).
- **`stage_sparc.py`** 4,191 줄(68744cb8), 허용 계획 72(끝 1003).
  - 바뀔 옛 줄 다섯: 382(`SPARC_C` 끝 `'src/machdep/sparc/fault_copy.c': 1003}`), 2474(`ts`), 2475(`pre`), 3986(관문 사슬 끝), 4174(허용 계획).
  - 더할 자리: 머리 설명 §1003 문단(249 줄 둘레) 끝 뒤, `CC1003` 끝(2072 줄) 뒤, `def cmd_cmd` 3841 줄 앞(`precheck_1003` 뒤).
  - 시험 `test_stage_sparc.py` 4,774 줄(1c8654e7), 시험 95.
- **문서**: PROVENANCE 1,383 행(9a1f315f), MODIFICATIONS 918 줄(ba2cfcfe), README 줄바꿈 60(e119dde9; 46 번째 항목은 `--plan 1003` 문장으로 끝남), DECISIONS 347 줄(D343 이 마지막).
- **M4 장부** 514(OBJECT_MATCH 453·CBI 61; 기록 1003 03e8c6e7). 회귀 `scratch/p1003/regress.py` ALL True 111.
- **예측 셈**(python; `_calc.out`):
  - `fillsysinfo.c` 텍스트 [0xf0098140, 0xf0098ab0) 2,416 B·10 함수(이름 있는 8), `__data` [0xf0112910, 0xf0113478) 2,920 B(외부 이름 28). `fpu.c` 텍스트 [0xf0098ab0, 0xf0098e88) 984 B·6 함수, `__data` [0xf0113478, 0xf01134e3) 107 B(외부 이름 1; 0xf01134e8 까지 5 B 는 0 채움).
  - 고지 탐침: 스테이지 930, RUN 4·EXPECT 2.
  - 반영 스테이지 930·`replaced` 73·`added` 48·사전 검사 6, 관문 86(새 `sparc1003`).
  - RUN 554·EXPECT 278(새 줄 자리 550–553), 새 열쇠 S4_045(fillsysinfo)·S4_046(fpu).
  - 장부 528 = OBJECT_MATCH 467(+14: fillsysinfo 쪽 이름 있는 8, fpu 6) + CBI 61. 이름 없는 둘(0xf00981d0 `map_tree`, 0xf0098348 `map_dev`, 가칭)은 주소로 적습니다.
  - 허용 계획 73, 시험 96, 회귀 112, PROVENANCE 1,385·MODIFICATIONS 920, README 줄바꿈 60.
  - 앞 검증기 verify1004 본문 예측 **45/48**(BAD 셋: D342 마지막 행, 07 에 두 파일이 생김, git).

### 1005.2 방법(§1003 의 고지 탐침과 반영 꼴, 단위 둘; Darwin 고지와 근거 차이는 없음)
1. **n01 글**(`scratch/p1005/make_n01.py` → `scratch/p1005/n01/{fillsysinfo,fpu}.c`; 단정 먼저, 쓰기 마지막):
   - `fillsysinfo.c` = 새 머리 주석 + p04 `head.c` 7–215 줄 + `F.body` + `M.body`.
   - `fpu.c` = 새 머리 주석 + p04 `head.c` 7–215 줄 + `P.body`.
   - 머리 주석: 이 프로젝트 저작(D024·D237·D342·D343), 원본 텍스트·`__data` 범위, 원본 바이트에서 씀(참고 글 없음), sccsid 는 원본 `__data` 바이트, 이름 없는 둘(0xf00981d0·0xf0098348)은 파일 정적 `map_tree()`·`map_dev()`, 두 파일이 같은 선언 머리를 그대로 가짐(탐침한 글을 바꾸지 않기 위함), 파일 나눔은 사용자 선택이고 원래 경계는 정해지지 않음, 이름·자리 가칭.
   - 단정: 두 글에서 주석과 빈 줄을 빼면 p04 단위 글(`fsysmem.c`·`fpu.c`)과 같음(`code()`), 머리 주석 뒤 줄들이 p04 의 해당 줄과 바이트째 같음, ASCII, 줄 끝 공백 없음, MARK·"Plan 1004 probe" 없음, 머리 주석 줄 80 열 이하.
   - 함수 몸·선언은 한 바이트도 바꾸지 않습니다. 쓰지 않는 선언을 파일마다 덜어내는 것은 하지 않습니다(§1003 처럼 바뀌는 것은 주석뿐).
2. **고지 탐침**(새 도구 `10_tools/reconstruction/m4_sparc_fsn.py`; fsm 은 바꾸지 않고 그 순수 함수 `gates`·`want_places`·`data_check`·`judge`·`original_ok` 를 탐침 단위 이름 `fsysmem`·`fpu` 로 부름):
   - `stage n01`: `m3p1003-stage` + 두 글을 `src/machdep/sparc/` 에(`m4p1005-n01-stage`, 928 + 2 = 930). 스테이지 디렉터리와 `.manifest.json` 이 둘 다 없음을 먼저 단정합니다.
   - `cmd n01`: 명령 넷과 EXPECT 둘. 얼린 `m4p1004-sparc-p04.cmd` 의 RUN 0–3 에서 출력 낱말(`P1004p04__X__u.o` → `N1005n01__X__u.o`)과, `fsysmem` 쪽만 원본 경로 낱말(`src/src/machdep/sparc/fsysmem.c` → `…/fillsysinfo.c`, `-M` 줄과 컴파일 줄에서 각 한 번)이 바뀌고 다른 낱말은 같음을 단정합니다. 출력 이름은 `N1005n01__FM__fillsysinfo.o`·`N1005n01__P__fpu.o`. 합친 단위 줄은 넣지 않습니다.
   - 실기 `scratch/p1005/runn01.sh`(`scratch/p1003/runn01.sh` 꼴; LOCK·gnfsd 검사, 지문 기준 `08_build/artifacts/m4p1004/p04-tools-post.txt`).
   - `compare n01` 두 번(바이트째 같아야 함). 단위마다: fsm 판정 'supported'(관문 참, L1 OBJECT_MATCH, `data_check` 참), 코드 뷰(`m4_sparc_ckd.obj_view(...)[0]`; 절 바이트·재배치·비 stab 기호)가 p04 탐침 객체와 같음, `-M` 로그가 p04 로그와 같음(`fillsysinfo` 는 첫 줄의 `fsysmem.o`·`fsysmem.c` 두 낱말만 `fillsysinfo.o`·`fillsysinfo.c` 로 바꾼 것과 바이트째 같음, `fpu` 는 그대로 같음), 컴파일 stdout·stderr 빔, 상태 0. 파일째 같음과 stab 차이는 기록만.
   - 기록 `09_validation/reconstruction/m4-sparc-fsn-1005-20261212.json`. 조건이 하나라도 거짓이면 멈추고 보고합니다(글을 되풀이로 고치지 않음).
3. **07 기록**(`scratch/p1005/write1005.py`; 단정 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 둘 = n01 바이트 그대로(모드 644).
   - PROVENANCE 두 행(7 칸, 둘 다 `authored`): 근거 칸 D024(원본 바이트에서 씀, 참고 글 없음)·새 SPARC 전용 파일·D237·D342·D343; 출처 `(none; written from the original bytes)`; 고지 칸 이 프로젝트 저작(D024, D027), sccsid 는 원본 `__data` 바이트(§934·§964 꼴), 이름·자리 가칭; 바뀐 것 칸에 원본 범위, 함수 차례, 이름 없는 둘, §1004 p04·§1005 n01 판정, 공유 선언 머리, 나눔은 사용자 선택, 파일 SHA; 기록 칸 기록 셋(§1004 탐침·§1005 고지 탐침·§1005 반영)과 06 기록.
   - MODIFICATIONS 두 행(`| 2026-12-12 | `, `plan 1005 (D342, D343)`).
   - 06 기록 `06_reconstruction/evidence/sparc-fillsysinfo_fpu.md`(새 파일): 원본 범위, 함수별로 바이트에서 찾은 형태(§1004.5 의 되풀이: 장치표 플래그 낱말 읽기, `fill_node` 의 곧바로 돌아감, case 1·2 를 따로 둔 몸, 부호 없는 switch, pcb 레지스터 묶음 포인터, while 꼴, 페이지 고리 문장 차례), 자료 배치(sccsid, 외부 이름 28·1, 국소 정적 38, 문자열 차례), 판정 기록 링크. 근거 차이 파일은 만들지 않습니다(참고 글 없음).
   - README: 46 번째 항목 끝에 한 문장(줄바꿈 60 그대로; 앞 토큰 67 개(§1003 의 64 + 새 셋)는 각 한 번 그대로, 새 경로 둘·`--plan 1005` 각 한 번).
4. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯 [382, 2474, 2475, 3986, 4174]):
   - 머리 설명 §1005 문단, `SPARC_C` 두 항목(1005), 상수 `STAGE_1003`·`STAGE_1003_SHA`(52c23bdf…)·`FS1005 = {경로: SHA}`, `precheck_1005`(`precheck_1003` 꼴, 2 × 3 = 6), 사슬 `ts`·`pre`(맨 앞), 관문 `(1003, STAGE_1003)`(86, 새 `sparc1003`, 조건 `PLAN >= 1005`), 허용 계획 1005.
   - 시험 `test_precheck_1005`(95 → 96; 그 안의 `SPARC_C` 항목 수 단정은 85 → 87, 관문 수 86 과 다름). 고치기 스크립트 `scratch/p1005/edit_stage1005.py` 는 difflib 로 바뀐 옛 줄을 단정합니다(`--dry` 먼저).
5. **스테이지** `m3p1005-stage` 예측 930·`replaced` 73·`added` 48, 사전 검사 6. `stage_sparc.py` 는 디렉터리만 막고 manifest 는 늘 쓰므로(2448·2480 줄), 돌리기 전에 `m3p1005-stage` 디렉터리와 `.manifest.json` 이 둘 다 없음을 밖에서 단정합니다(1005.4). 바탕 `m3p1003-stage` 와 비교해 새 경로 둘만 더해져야 합니다. **관문** 86.
6. **명령** `m3p1005-cc`: `m3p1003-cc` 줄(`V1003__` → `V1005__`, 출력 낱말만) 다음에 n01 탐침 명령 넷을 붙이고, 컴파일 줄의 출력만 `N1005n01__FM__fillsysinfo.o` → `V1005__S4_045__fillsysinfo.o`, `N1005n01__P__fpu.o` → `V1005__S4_046__fpu.o` 로 바꿉니다. 탐침 줄은 얼린 `m4p1005-sparc-n01.cmd` 와 같음을 먼저 단정합니다. RUN 554·EXPECT 278.
7. **실기** `scratch/p1005/run1005.sh`(`scratch/p1003/run1003.sh` 꼴; 바꿀 자리는 diff 로 확인, `scratch/p1005/run1005-vs-1003.diff`). 지문 기준 `08_build/artifacts/m4p1005/n01-tools-post.txt`.
8. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-fs-adopt-20261212.json`; 새 도구 `m4_sparc_fsadopt.py` 는 `m4_sparc_ccadopt.py` 를 바탕으로, 차이는 `scratch/p1005/fsadopt-vs-ccadopt.diff`):
   - 276 객체가 `m3p1003-cc` 와 파일째 같고, 명령 0–549 의 상태·로그가 같아야 합니다.
   - 새 객체 둘: 코드 뷰가 n01 탐침 객체와 같고 p04 탐침 객체와도 같음, `-M`·컴파일 로그가 n01 로그와 바이트째 같고 stderr 빔, 상태 `['0', '0']`, COMMON 없음, fsm 판정 'supported'(관문·L1 OBJECT_MATCH·`data_check`).
   - `__bss` 가 없으므로 §1003 의 `__bss` 분류와 `bss_set`(앞 후보 35)은 쓰지 않습니다. 대신 바탕 run 에서 `__bss` 가 비지 않은 객체(지금 36, 접두를 뗀 이름)와 반영 run 의 그것이 같음(새 객체 둘은 `__bss` 없음)을 `cohort_ok` 의 조건으로 넣습니다(1005.4).
   - 받아들임 열쇠: global·stage·gates·run·cohort·units·provenance·modifications·readme·decision·note(06 기록이 두 파일 SHA 와 반영 기록을 한 번씩 적음), 모두 참이어야 합니다. 고정값: 기록 1004·n01·1003, 탐침 객체 넷, 지문.
   - **M4 장부** 514 → 528(OBJECT_MATCH 467·CBI 61; 이름 없는 둘은 주소로). 장부는 받아들임 열쇠가 모두 참일 때만 더합니다(§1003 도구는 `units_ok` 로 더했음; 1005.4).
   - 판정이 거짓이면 두 새 도구(`fsn`·`fsadopt`)는 기록을 쓴 뒤 종료 1 로 끝납니다(§1003 도구는 0 으로 끝났음; 1005.4). 07 쓰기 스크립트는 n01 기록의 판정·단위별 조건을 단정합니다.
9. **시험·회귀·검증**
   - **시험** `test_m4_sparc_fsn.py`·`test_m4_sparc_fsadopt.py`(음성 사례: 탐침 줄의 경로·출력 이름, 합친 단위 줄이 섞임, `-M` 로그 이름 바꿈이 두 낱말 밖으로 번짐, 받아들임 열쇠 하나 거짓, 장부 셈).
   - **회귀**: 111 + §1003 반영 비교 = 112. `scratch/p1003/regress.py` 를 `scratch/p1005/regress.py` 로 옮기고 새 일 `('m4_sparc_ccadopt.py', 'compare', 1003)`, 출력 `scratch/p1005/re%d.json`, 기준 `scratch/p1003/re%d.json`(925 의 따로 기준도 p1003), 앞 예외 유지. plan 1003 기록은 고지·반영 둘이고 `scratch/p1003/re1003.json` 은 없으므로, 1003 의 기준은 반영 기록 `m4-sparc-cc-adopt-20261211.json` 으로 밝혀 둡니다(유일 기록 대체로는 None 이 됨; 1005.4). 도구 칸 차이는 `stage_sparc.py` 만 허용, `ALL True 112` 가 아니면 종료 1.
   - **독립 검증** `scratch/p1005/verify1005.py`: verify1004 의 Mach-O 읽기·재배치 평가를 옮기고 프로젝트 도구는 쓰지 않습니다. 반영 객체 둘의 텍스트·`__data` 재배치를 원본 자리에서 풀어 원본과 같음, 07 글 = n01 글, 문서 행·06 기록·README 문장·스테이지·관문·명령·바탕 객체 276 파일째 같음·로그·기록·장부를 봅니다.
   - **앞 검증기**(D246) verify1004 본문 예측 **45/48**.

### 1005.3 하지 않는 것
- 링크·부팅·커밋은 하지 않습니다. 합친 단위 `fsysmemfpu.c` 는 07 에 두지 않습니다.
- p04 의 함수 몸·선언은 한 바이트도 바꾸지 않습니다(바뀌는 것은 머리 주석과 MARK 뿐). 파일 이름 `fsysmem` → `fillsysinfo` 는 경로만 바꿉니다.
- 앞 기록·도구·검증기(`m4_sparc_fsm.py`·`m4_sparc_ccadopt.py` 포함)는 바꾸지 않습니다.
- n01 이 p04 와 코드 뷰가 다르면 07 에 쓰지 않고 멈춥니다.
- D0 앞 `__data` 95 B(`_fpu_exists`·`_fpu_version`·`_v_*`)의 주인과 미정의 이름(`_prom_*`·`_fp_emulator` 등)의 정의는 이 계획 밖입니다.

### 1005.4 codex 교차검토(gpt-6.1-sol, 읽기 전용, 1005.1–1005.3 코딩 전) 판정과 계획 고침
- **제 잘못 셋**: (1) D343 행과 1005.1 에 "memerr 두 함수가 장치표를 읽음" 이라 적었으나 `sun4m_ebe_handler` 는 빈 함수입니다(`M.body` 8 줄이 `wkdevs[1]` 을 읽고, 18–20 줄 `sun4m_ebe_handler` 는 몸이 빔) — 두 곳을 고쳤습니다(보존본 `DECISIONS.md.before-d343fix`). (2) n01 스테이지에는 manifest 사전 단정을 적고 반영 스테이지에는 빠뜨렸습니다(§1003.4 12 번에서 이미 채택한 것). (3) `_facts.out` 을 D343 을 적기 전에 뽑아 DECISIONS 를 346 줄로 남겼습니다 — 다시 돌립니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. ccn 은 `supported_n01` 이 거짓이어도 기록을 쓰고 정상 종료, ccadopt 도 `accepted` 거짓에 종료 1 이 없음; 장부는 `units_ok` 로 더함 | `m4_sparc_ccn.py:275`, `m4_sparc_ccadopt.py:420·443`(grep), 두 `main()` 열람(종료 코드 없음) | ✅ 채택: 새 도구는 거짓이면 종료 1, 장부는 받아들임 뒤에만 |
| 2. 반영 스테이지의 manifest 사전 단정이 빠짐 | `stage_sparc.py` 2448(`assert not os.path.exists(stage)`)·2480(`json.dump(man, open(stage + '.manifest.json', 'w'))`) 열람, 계획 1521 줄(§1003.4 12 번) 열람 | ✅ 채택: 1005.2-5 고침 |
| 3. 비지 않은 `__bss` 집합 검사를 받아들임 열쇠에 넣을 것; 지금 36(35 아님) | python: `m3p1003-cc` 276 객체 중 `__bss` 크기 > 0 은 36, 그중 `V1003__S4_043__machine_clock.o` 포함 | ✅ 채택: `cohort_ok` 조건, 36 |
| 4. `_facts.out` 이 D343 전 것(346·2ab1fae2) | `_facts.out` J 절 346 확인, 지금 DECISIONS 347 줄 | ✅ 채택(제 잘못 3) |
| 5. 1005.1 사실·셈 모두 맞음 | 제 `facts1005.py`·`calc1005.py` 출력과 같음; README 토큰 67 개 각 한 번은 제가 python 으로 따로 셈 | ✅ 사실 |
| 6. FM_P·이름은 D333·D341·D343 와 sccsid 로 뒷받침; 단 ebe_handler 는 빈 함수 | `DECISIONS.md` 337(D333 C2 = consconf.c + dma.c)·347 줄, `M.body` 열람 | ⚖️ 부분: 꼴·이름 유지, 표현 고침(제 잘못 1) |
| 7. 공유 선언 머리는 저장 정의를 늘리지 않음; 이름 바뀐 -g 출력은 n01 로 확인해야 함 | `head.c` 열람(매크로·형·extern·원형뿐), 계획 1005.2-2 가 이미 코드 뷰 같음을 조건으로 둠 | ✅ 사실(계획 그대로) |
| 8. 명령 바꿈 자리 맞음; fillsysinfo `-M` 로그는 318 → 326 B, fpu 310 그대로; 키 `fsysmem` 과 파일 이름 구분 | python: p04 `00.out` 318 B 에서 `fsysmem` 2 번, 첫 줄 앞머리 바꿈 뒤 326 B | ✅ 사실: 앞머리 고정 바꿈(한 번)과 나머지 바이트째 같음을 단정 |
| 9. 스테이지 고침 맞음; 단 시험의 `SPARC_C` 수 단정은 85 → 87 | `test_stage_sparc.py:4716` `== 85` 열람 | ✅ 채택: 1005.2-4 에 적음 |
| 10. 회귀 112 맞음; plan 1003 기록이 둘이라 기준 대체가 None 이 됨 | `scratch/p1003/regress.py` 117–118 줄(`ref_p` 없으면 `len(recs[plan]) == 1` 일 때만), 106 줄(925 기준 p1000), 기록 1003 둘(ccn·cc-adopt) | ✅ 채택: 1003 기준을 반영 기록으로 밝힘 |
| 11. verify1004 지금 47/48, 반영 뒤 45/48(332·339·343 줄) | 제가 돌림: 47/48(D343 때문) | ✅ 사실 |
| 12. 앞으로 만들 도구·컴파일은 검증 못함 | — | ⏭️ 실행으로 확인 |

- 이 표의 파일:줄 인용 17 개는 python 으로 그 줄의 글과 대조했습니다. 처음 적은 두 곳(`M.body` 5·17, `regress.py` 115–116)이 틀려 위처럼 고쳤습니다.

### 1005.5 결과(2026-12-12; 실기는 컴파일만, 커밋 안 함)
- **제 잘못 여섯**(모두 결과 전에 바로잡음, 파일을 잘못 쓴 것은 없음):
  - 06 기록 초안에 `for (; dp->wk_name; dp++)` 고리와 레지스터 포인터를 `map_wellknown_devices` 의 것으로 적었습니다. p04 `F.body` 95·101 줄을 열어 보니 `map_dev` 의 것이어서, 쓰기 전에 고쳤습니다.
  - `runn01.sh` 를 sed 로 만들 때 머리 주석 줄이 바뀌지 않았습니다(`n01` 이 글자 그대로 있음). python 으로 그 줄을 고쳤고, `1003` 이 남지 않음을 단정했습니다.
  - `run1005.sh` 를 만드는 스크립트의 바꿀 자리 수를 5 로 적었는데 8 이 맞았습니다. 고친 뒤에는 남은 `1003` 검사가 제가 새로 쓴 머리 줄("the 276 m3p1003-cc objects")에 걸렸습니다. 두 번 다 파일을 쓰기 전에 멈췄고, 머리 줄을 빼고 검사하도록 고쳤습니다.
  - `test_m4_sparc_fsn.py` 에 뜻 없는 단정 한 줄을 썼다가 실행 전에 지웠습니다.
  - `m4_sparc_fsadopt.py` 의 `PROBE_OBJ` 에 기록을 읽기 전 자리 채움 값을 썼습니다. 비교 전에 n01 기록의 객체 SHA(fde69e90·17bc856e)로 바꿨습니다.
  - fsn 의 줄 유도를 `10_tools/reconstruction` 에서 돌려 상대 경로 오류가 났습니다. 저장소 뿌리에서 다시 돌렸습니다.
- **n01 글**(`scratch/p1005/make_n01.py`): `fillsysinfo.c` f40810ff(609 줄, 15,958 B), `fpu.c` c64b6654(377 줄, 8,404 B). 주석과 빈 줄을 빼면 p04 단위 글과 같고, 머리 주석 뒤는 p04 글(MARK 줄을 뺀 것)과 바이트째 같습니다.
- **고지 탐침**(`m4_sparc_fsn.py` 8c102f69, 시험 `test_m4_sparc_fsn.py` 6 OK):
  - 스테이지 `m4p1005-n01-stage` 930, run `m4p1005-sparc-n01` 의 명령 넷 모두 상태 0, 지문 = m4p1004 p04.
  - 비교 두 번 바이트째 같음. 기록 `m4-sparc-fsn-1005-20261212.json` 1ba1f982.
  - `supported_n01` 참. 두 단위 모두 'supported'(OBJECT_MATCH, `__data` 검사 참)이고, p04 와 코드 뷰·로그가 같습니다. fillsysinfo 의 `-M` 출력은 앞머리만 바뀌어 318 → 326 B 입니다.
  - 파일은 p04 와 다릅니다(stab 차이 328·140; 줄 번호와 파일 이름의 디버그 항목뿐).
- **07**(`scratch/p1005/write1005.py`, 단정 먼저·보존본 다음·쓰기 마지막):
  - 새 파일 둘 = n01 바이트 그대로, 모드 644.
  - PROVENANCE 1,383 → 1,385(둘 다 `authored`), MODIFICATIONS 918 → 920, README 줄바꿈 60 그대로(46 번째 항목 끝에 한 문장).
  - 06 기록 `06_reconstruction/evidence/sparc-fillsysinfo_fpu.md`(2e5dd28d). 참조 글이 없으므로 근거 차이 파일은 없습니다.
- **`stage_sparc.py`** 4,191 → 4,218 줄(3b7e82ed). 바뀐 옛 줄은 [382, 2474, 2475, 3986, 4174] 입니다. `test_stage_sparc.py` 는 4,774 → 4,847 줄(a9a8cc35)이고, 시험 96 OK 입니다.
- **스테이지** `m3p1005-stage`: 만들기 전에 디렉터리·manifest·g1x 경로가 없음을 밖에서 단정했습니다(1005.4). 930·`replaced` 73·`added` 48, 사전 검사 6/6, manifest 345b3c2b. **관문** 86 모두 참(새 `sparc1003`).
- **새 도구** `m4_sparc_fsadopt.py`(3cd15369; 앞 도구와의 차이 `scratch/p1005/fsadopt-vs-ccadopt.diff` 535 줄)와 시험 `test_m4_sparc_fsadopt.py`(10 OK).
- **명령** `m3p1005-cc.cmd`(781f5e99): RUN 554·EXPECT 278.
- **실기** `run1005.sh`: 지문은 앞뒤 같고 = m4p1005 n01. DONE 554, 상태 554 개 모두 0.
- **반영 비교**(두 번 바이트째 같음; 기록 `m4-sparc-fs-adopt-20261212.json` 5b232208 = `fs1.json`; 종료 0):
  - 받아들임 열쇠 열하나와 `accepted` 가 참입니다.
  - 276 객체는 `m3p1003-cc` 와 파일째 같고, 명령 0–549 의 로그·상태가 같습니다. `__bss` 가 비지 않은 객체는 두 run 모두 같은 36 이고, 새 객체 둘에는 `__bss` 가 없습니다.
  - 새 객체 둘은 n01 탐침 객체와 파일째 같고, 코드 뷰는 p04 객체와도 같으며, 로그는 n01 로그와 같습니다. COMMON 은 없습니다.
  - 두 단위 모두 'supported'(L1 OBJECT_MATCH, `__data` 검사 참).
  - **M4 장부** 514 → 528(OBJECT_MATCH 467·CBI 61). 이름 없는 정적 둘(0xf00981d0 `map_tree` 376 B, 0xf0098348 `map_dev` 504 B)은 주소로 따로 적었습니다.
- **회귀** `scratch/p1005/regress.py`: ALL True 112(새 일 1003 은 반영 기록과 대조; 도구 칸 차이는 `stage_sparc.py` 뿐, 925·929 특례 예측대로).
- **독립 검증** `scratch/p1005/verify1005.py`(eca5e92b; 프로젝트 도구를 import 하지 않음): 53/53.
  - 새 객체 둘의 텍스트와 `__data` 의 모든 재배치 칸을 원본 자리에서 따로 계산해 맞췄습니다(fillsysinfo `__data` 110, fpu 0).
- **앞 검증기**(D246) verify1004 본문: **45/48**, 예측과 같습니다. BAD 는 셋(마지막 결정 행이 이제 D343, 07 새 파일, git)입니다(`scratch/p1005/_verify1004-post1005.out`).
- **아직 하지 않은 것**: 커밋. D0 앞 `__data` 95 B(`_fpu_exists`·`_fpu_version`·`_v_*`)의 주인과 미정의 이름의 정의. 파일·구조체·필드·정적 이름은 모두 가칭입니다.

## 1006. M4-SPARC-76 — D344: 남은 M4 다시 셈(§1000·§1003·§1005 받아들임까지; `scsi_control` 묶음 제외; 코딩 전 계획, 2026-12-12; 읽기 전용, 07·10_tools 불변, 실기 run 없음; §997 꼴)

### 1006.1 사실(python; `scratch/p1006/facts1006.py` → `_facts.out`, 예측 셈 → `_calc.out`)
- **§997 기록**(`m4-sparc-m4cscope5-997-20261208.json` 90cf7a8e): 남은 582 항목·134,336 B·이름 없음 85·82 행. 구간 밖 511·114,204 B·85·81 행. 조각 16, 작은 닫힌 행 47.
- **§997 뒤 받아들임 기록 셋**(모두 `accepted` 참):
  - §1000 `m4-sparc-pp-adopt-20261208.json`(70b9a810): 이름 19, 이름 없는 다섯(0xf00b2d58 96, 0xf00b2db8 220, 0xf00b2e94 92, 0xf00b3124 140, 0xf00b3488 152).
  - §1003 `m4-sparc-cc-adopt-20261211.json`(03e8c6e7): 이름 23, 이름 없는 하나(0xf0097ab4 176).
  - §1005 `m4-sparc-fs-adopt-20261212.json`(5b232208): 이름 14, 이름 없는 둘(0xf00981d0 376, 0xf0098348 504).
- 이름 56 개는 §962 남은 항목에 하나씩 있고, 이름 없는 여덟은 §962 의 이름 없는 항목과 주소·크기가 같습니다. **빠질 항목 64 개·10,432 B(이름 없음 8)** 입니다.
  - 행: sparc-272–281 의 열 행(40 항목)은 남은 항목이 모두 빠집니다. sparc-356 은 구간 밖 24 항목이 모두 빠지고, `scsi_control` 묶음 안의 58 항목은 남습니다. 묶음 안에서 빠지는 것은 없습니다.
  - §997 조각 0 [0xf0097744, 0xf0098e88)(40 항목, 시계·복사·fillsysinfo·fpu)과 조각 4 [0xf00b25d0, 0xf00b374c)(24 항목, peek/poke)가 통째로 빠집니다. 다른 조각에는 빠지는 항목이 없습니다.
- **예측**(python):
  - 남은 **518 항목·123,904 B·이름 없음 77·72 행**.
  - 구간 밖 **447·103,772 B·77·70 행**, 조각 **14**.
  - `scsi_control` 묶음 안의 항목·바이트는 §997 과 같음(71·20,132 B). 다만 `rows_also_outside` 는 `['sparc-356']` → `[]` 로 바뀝니다(sparc-356 의 구간 밖 항목이 모두 빠짐; 1006.4).
  - 작은 닫힌 행 **39**: §997 의 47 에서 sparc-272·273·274·275·277·278·279·280 이 빠집니다. 새로 닫히는 행은 없으리라 봅니다. sparc-356 의 남은 묶음 항목(58·18,704 B)은 이름 없는 항목 0·이름 없는 대상 부름 0 이지만, SCCS 구간이 둘 이상([2, 6, 9, 10] 으로 셈)이어서 조건에 맞지 않습니다(실행으로 확인; 1006.4 에서 고침).
  - 부름 분류: 부름 자리가 빠질 항목 안에 있으면 `other_remaining` → `elsewhere` 로 옮깁니다. §997 조각 1 [0xf009a0b0, …): 7 개(26→19), 조각 2 [0xf00a7620, …): 2 개(5→3), 조각 3 [0xf00aaf0c, …): 41 개(64→23). `total`·`inside` 는 그대로입니다.
  - 이웃 표지: 빠지는 두 조각의 양옆은 다른 조각이 아니므로(조각 0 의 앞뒤는 받아들인 코드, 조각 4 의 뒤는 `scsi_control` 묶음) 남는 조각의 이웃 표지는 바뀌지 않으리라 봅니다(실행으로 확인).
- **앞 검증기 기준점**(D246): verify1005 본문은 지금 **51 / 53** 입니다(`scratch/p1006/_verify1005-now.out`). §1004–§1005 커밋으로 git 기대 목록과 HEAD 검사가 깨졌습니다. D344 를 더하면 "D343 last" 가 깨지므로 **50 / 53** 을 예측합니다. 07·10_tools·기록·run 은 바뀌지 않습니다.

### 1006.2 방법(조사 스크립트 `scratch/p1006/scope1006.py`; 새 도구 없음, 07·10_tools 불변)
1. `scratch/p997/scope997.py` 를 옮겨 바꿉니다.
   - 받아들임 기록 `NEW` 에 1000·1003·1005 를 더합니다.
   - 계획 1006·결정 D344·스크립트 이름을 바꾸고, §997 기록을 입력 해시와 대조(`small_closed_change_997`)에 더합니다.
   - 셈 방법·정의는 바꾸지 않습니다. 차이는 `scratch/p1006/scope1006-vs-997.diff` 로 남깁니다.
2. 두 번 돌려 바이트째 같으면 기록 `09_validation/reconstruction/m4-sparc-m4cscope6-1006-20261212.json` 에 둡니다.
3. **독립 검증** `scratch/p1006/verify1006.py`: `scratch/p997/verify997.py` 를 옮기고 셈·기록 이름·결정(D344)·계획 절(1006)·예측 수를 바꿉니다(프로젝트 도구 없음).
   - 받아들인 이름 177(121 + 56)·이름 없는 16(8 + 8), 남은 장부, 구간 나눔, 조각 덮음·이어짐·최대성, 이웃 표지, 자료 셈, 닫힌 행 집합과 네 변화 객체(§962·§985·§990·§997 대비)를 봅니다.
   - 검증기의 받아들임 목록 `NEWF` 에 `pp`·`cc`·`fs` 를 더합니다(조사 스크립트의 `NEW` 와 따로 있음; 1006.4).
   - §997 기록과의 대조: 남은 장부 = §997 남은 장부 − 64 항목, 조각 = §997 조각 − 둘(조각 0·4), 나머지 조각의 경계·항목·자료·이웃은 같고 부름은 위 예측대로 바뀝니다. verify997 의 §990 대비 검사(빠진 조각 시작·이름, 부름 변화)는 이 §997 대비 검사로 바꿉니다.
   - 묶음 객체는 통째 같음 대신, 항목·바이트·ESP·S·`accepted_inside_after_962` 가 §985·§990·§997 기록과 같고 `rows_also_outside` 만 `[]` 로 바뀌었음을 따로 봅니다(1006.4).
   - 계획 절 검사는 1006.1–1006.4 가 있음을 봅니다(1006.4 = 이 교차검토 판정).
   - 표본 손 해독: 997.2 와 같은 규칙(`__data` 후보가 있고 이름이 있는 남은 구간 밖 항목 가운데 주소가 가장 낮은 것과 가장 높은 것)으로 다시 고릅니다. §997 의 첫 표본 `_sparc_hardclock` 은 빠지므로 바뀝니다.
4. **제안**: 사실에서만 다음 탐침 후보 셋 안팎을 보여 사용자 결정으로 여쭙니다.
5. **앞 검증기**(D246) verify1005 본문 50 / 53 예측.

### 1006.3 하지 않는 것
실기 run, 07·10_tools 변경, 받아들임, 커밋은 하지 않습니다. `scsi_control` 묶음을 다시 열지 않고, §944 항목 경계·`refs` 도 다시 해독하지 않습니다(표본 둘의 원본 명령만 따로 해독해 맞댐). 앞 기록·스크립트·검증기는 바꾸지 않습니다.

### 1006.4 codex 교차검토(gpt-6.1-sol, 읽기 전용, 1006.1–1006.3 코딩 전) 판정과 계획 고침
- **제 잘못 둘**: (1) sparc-356 의 남은 묶음 항목을 §962 항목에서 §1000·§1003·§1005 것만 빼고 세어 "이름 없는 대상 부름 2" 라 적었습니다. 앞서 받아들인 묶음 안 항목을 빼지 않은 셈이었고, §997 행(부름 3)에서 조각 4(부름 3)를 빼면 0 입니다. 결론(닫히지 않음)은 같습니다. (2) 묶음 객체의 `rows_also_outside` 가 바뀌는 것을 놓쳐 verify997 의 "묶음 객체 통째 같음" 검사를 그대로 옮기려 했습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. sparc-356 남은 묶음 항목은 58·18,704 B·이름 없음 0·이름 없는 대상 부름 0, SCCS [2, 6, 9, 10] 이라 닫히지 않음 | python: §997 기록 `rows['sparc-356']`(82·23,180·5·3) − `fragments[4]`(24·4,476·5·3) = 58·18,704·0·0 | ✅ 채택(제 잘못 1; 1006.1 고침) |
| 2. 묶음 객체의 `rows_also_outside` 가 `['sparc-356']` → `[]` 로 바뀌어 `verify997.py:95` 의 통째 같음 검사가 깨짐 | §997 기록 `scsi_control_group.rows_also_outside` = `['sparc-356']` 확인; `scope997.py:92` 가 그 칸을 다시 셈; `verify997.py:95` 가 `g == R85[...] == R90[...]` | ✅ 채택(제 잘못 2; 칸별 비교로 바꿈) |
| 3. 검증기의 `NEWF`(`verify997.py:60`)도 따로 고쳐야 함 | `verify997.py:60` 열람: `NEWF = ['ks', ..., 'le', 'kdp', 'cd']` | ✅ 채택(1006.2-3 에 적음) |
| 4. §990 대비 검사(`verify997.py:103`·`:193`)는 이름만 바꿔서는 안 됨; §997 대비로 따로 둘 수 있음 | `verify997.py:103`(빠진 조각 0xf0094288·0xf00b1c0c·0xf00c2e6c)·`:193`(G90 대비 부름 변화) 열람 | ⚖️ 부분: 계획은 이미 §997 대비 대조를 적었으나 §990 검사를 바꾼다는 말이 없었음 — 명시함. 부름 변화는 §997 대비 26→19·5→3·64→23(codex 의 88→23 은 §990 대비 값) |
| 5. 계획 절 검사(`verify997.py:234`)는 .1–.4 를 요구 | `verify997.py:234` 열람 | ⚖️ 부분: 이 1006.4 가 생겨 .1–.4 가 있게 되므로 꼴은 그대로 맞음; 계획에 명시함 |
| (확인) 64·10,432·8, 518·123,904·77·72, 447·103,772·77·70, 조각 14, 닫힌 행 39, 부름 7·2·41, 이웃 불변, NEW 추가로 단정 안 깨짐, verify1005 50/53 | 지적이 없다는 것은 근거가 아님: 셈은 `_facts.out`·`_calc.out`(python), 단정·이웃·verify 수는 실행으로 확인 | ⏭️ 실행으로 확인 |

### 1006.5 결과(2026-12-12; 읽기 전용, 07·10_tools 불변, 실기 run 없음; 기록 `09_validation/reconstruction/m4-sparc-m4cscope6-1006-20261212.json` 2c938713)
- **제 잘못 하나**: `scope1006.py` 를 `scratch/p1006` 에서 상대 경로 `s1.json`·`s2.json` 으로 돌렸는데, 스크립트가 저장소 뿌리로 chdir 하므로 두 파일이 저장소 뿌리에 쓰였습니다. 바로 `scratch/p1006/` 로 옮겼고(`mv -n`), 뿌리에는 남지 않았습니다.
- **조사**: `scratch/p1006/scope1006.py`(f64e2ef7; §997 스크립트와의 차이 `scope1006-vs-997.diff` 43 줄)를 두 번 돌려 바이트째 같았습니다(`s1.json` = `s2.json`).
- **남은 장부**: **518 항목·123,904 B·이름 없음 77·72 행**(받아들인 이름 177·이름 없는 16, §962 대비 193 항목 31,576 B 빠짐). 구간 밖 **447·103,772 B·77·70 행**, 조각 **14**. `scsi_control` 묶음은 71·20,132 B 로 같고 `rows_also_outside` 만 `[]` 로 바뀌었습니다. 작은 닫힌 행 39(§997 대비 새로 닫힘 없음, sparc-272–280 의 여덟 빠짐). 부름은 26→19·5→3·64→23 으로 옮겨졌고, 남은 조각의 경계·항목·자료·이웃은 §997 과 같습니다. 1006.1(1006.4 로 고친 것)의 예측이 모두 맞았습니다.
- **독립 검증** `scratch/p1006/verify1006.py`(5fdbccb4; 프로젝트 도구 없음) **26 / 26**(`_verify1006.out`). 표본은 `_mb_mapalloc`·`_msinput`(후보 191)이고, 손 해독한 `__data` 주소가 §944 `refs` 와 같았습니다.
- **앞 검증기**(D246) verify1005 본문 **50 / 53**(`scratch/p1006/_verify1005-after1006.out`; 예측대로 "D343 last"·git·HEAD 만 BAD).
- **남은 조각**(`scratch/p1006/_candidates.out`; 장부 단서이며 원래 파일 경계의 증거가 아님):
  - 큰 C 조각 셋:
    - 조각 0 [0xf009a0b0, 0xf00a6f40) 52,880 B·196 항목(이름 없음 7)·39 행: pcb 열쇠 행 sparc-296–303(작은 닫힌 행 여럿), pmap 열쇠 행 sparc-305–325, 큰 unmapped 행 sparc-295(6,420 B)·324(5,592 B)·326(8,272 B)·330(5,692 B)·332(7,124 B). 앞 이웃 받아들인 `_machine_table`(957), 뒤 이웃 ambiguous `_setconf`.
    - 조각 1 [0xf00a7620, 0xf00aa288) 11,368 B·21 항목(이름 없음 3)·9 행: 열쇠가 모두 trap.c 이거나 unmapped(`_badtrap`·`_trap`·`_syscall`·`_unix_syscall_return` 등). 앞 이웃 ambiguous `_initrootnet`, 뒤 이웃 받아들인 `_pagemove`(950). 부름 69 가운데 45 가 조각 안.
    - 조각 2 [0xf00aaf0c, 0xf00b1870) 26,980 B·151 항목(이름 없음 20)·5 행: sparc-348(22,272 B, `__fp_*`·`_fpu_simulator` 등 109 항목)과 autoconf 열쇠의 작은 행·sparc-350·352. 앞뒤 이웃 모두 받아들인 코드(`_startup` 959, `_cnopen` 950).
  - M6(ObjC 메서드) 사이에 끼인 작은 조각: 조각 3·4(콘솔, 5,296 B 중 이름 없음 33)·5(키보드 sparc-386)·6–9(키보드·마우스)·11–13(SPARCKernBus). §998 에서 마우스 조각이 ObjC `SUNMouse.m` 의 꼬리임을 찾은 것처럼, ObjC 파일의 일부일 수 있어 C 조각으로 따로 탐침하지 않았습니다.
  - 조각 10(le 뒤 이름 없는 532 B)은 §997 과 같습니다.

## 1007. M4-SPARC-77 — D345: pcb 단위(행 sparc-296–303)의 바이트 탐침(2026-12-13; 컴파일만, 07 불변; §1004 꼴)

### 1007.1 사실(python; `scratch/p1007/facts1007.py` → `_facts.out`, `facts1007b.py` → `_factsb.out`, 해독 `dis1007.py` → `_dis.out`, 셈 `calc1007.py` → `_calc.out`; 원본 `03_original/sparc/binaries/mach_kernel`)
- **텍스트** [0xf009b9d8, 0xf009c0a8) 1,744 B(436 낱말), §944 항목 24 개가 이어져 있습니다. 원본 기호 24 개는 모두 외부 기호이고, 한 주소에 두 이름인 것은 없습니다.
  - 차례: `_pcb_module_init`, `_pcb_init`, `_thread_setstatus`, `_set_thread_state`, `_set_thread_fpstate`, `_thread_getstatus`, `_get_thread_state`, `_get_thread_fpstate`, `_get_thread_state_flavor_list`, `_thread_userstack`, `_thread_entrypoint`, `_thread_dup`, `_pcb_terminate`, `_pcb_synch`, `_stack_attach`, `_stack_detach`, `_stack_handoff`, `_switch_context`, `_thread_bootstrap_return`, `_thread_exception_return`, `_thread_syscall_return`, `_thread_set_syscall_return`, `_start_initial_context`, `_task_map_io_ports`.
  - 모두 `save %sp,-104,%sp` 하나로 엽니다. `_stack_detach`·`_task_map_io_ports` 만 `restore` 에 값을 싣습니다.
  - 앞 이웃은 `_get_vik_rev_level`(0xf009b97c, 92 B, 행 sparc-295)이고, 뒤 이웃은 `_pmap_allocate_mapping`(0xf009c0a8, 행 sparc-304)입니다. 두 경계 모두 8 B 맞춤입니다.
- **함수 순서**: 07 의 i386·m68k `pcb.c`, Darwin 0.1 ppc `pcb.c`, NeXTMach `next/pcb.c` 의 함수 순서는 모두 이와 다릅니다(`grep` 한 함수 줄). 그래서 몸은 원본 바이트에서 씁니다(D024·D237).
- **pcb 꼴**(해독에서; 이름은 가칭):
  - 크기 676: `zinit(676, 346112 = 676·512, 43264 = 676·64, 0, "pcb")`, `blkclr(pcb, 676)`.
  - 쓰는 자리: +0, +4, +8(`ipltospl(10) | 160`), +564–+639(레지스터 19 낱말 76 B; +564 에 128), +568, +572, +604, +608, +612, +644(FPU 문맥 포인터; 복사 272 B = 68 낱말), +672.
  - thread 는 +12(task)·+40(pcb)·+44(커널 스택)·+52 를 씁니다. task 는 +12(map)·+60·+76(`_set_thread_state` 가 이 값으로 레지스터 복사 길과 `_thread_start` 길을 가름; 1007.4) 을 씁니다. map 은 +36, task+60 이 가리키는 것은 `ldsh` +48 입니다.
  - `_dis.out` 의 `ld [%o0+36]` 옆 `; _active_pcb` 표시는 해독 스크립트가 덮어쓴 레지스터의 `sethi` 값을 그대로 둔 탓이고, 실제로는 map+36 읽기입니다. `_active_pcb` 를 쓰는 곳은 세 함수의 `st %o1,[%o0+36]`(`sethi %hi(0xf010a000)` 뒤) 입니다.
  - 07 의 `machdep/sparc/thread.h` 는 자리표시 꼴(0x234 패드 + 19 낱말)이어서 이 필드들을 가지지 않습니다. 받아들인 `fpu.c`·`fillsysinfo.c` 는 커널 머리 파일 대신 파일 안에 가칭 형(`fsi_thread`·`fsi_pcb`)을 두었으므로, 탐침 글도 같은 꼴(머리 파일 없이 가칭 형)로 씁니다. `thread.h` 는 바꾸지 않습니다.
- **자료**:
  - 단위 `__data` = [0xf0117ad8, 0xf0117b08) 48 B: `"pcb"`(0)·0 넷·`"switch_context(), old == THREAD_NULL\n"`(8, NUL 까지 38 B, 0xf0117b06 에서 끝남)·0 둘.
  - 이 구간 안에 원본 기호는 없고, 이 구간을 가리키는 §944 항목은 `_pcb_module_init`·`_switch_context` 둘뿐입니다.
  - 앞 [0xf0117ad0, 0xf0117ad8) 은 행 sparc-295(`_vik_mmu_print_sfsr`)의 `"\n"` 과 0 입니다. 뒤 0xf0117b08 은 외부 기호 `_level3_only`(pmap 쪽)입니다.
  - 이 구간에 포인터 낱말은 없고, 이 텍스트가 가리키는 `__bss`·`__const` 자리도 없습니다. 탐침 객체에 `__bss`·`__const` 가 없어야 한다는 것은 관문이며, 원본 입력 객체의 절 목록이 링크된 이미지에서 증명되는 것은 아닙니다(1007.4).
  - 밖 자료: COMMON `_pcb_zone`(0xf013de00)·`_active_threads`(0xf0134260)·`_active_stacks`(0xf013c058), 그리고 `__data` 외부 기호 `_active_pcb`(0xf010a024, 이 단위의 자료 밖) 입니다.
- **부름**: `_zinit`·`_zalloc`·`_zfree`·`_blkclr`(= `_bzero` 와 같은 주소 0xf0094e58)·`_ipltospl`·`_memcpy`·`_thread_start`·`_fpu_ctxalloc`·`_fpu_ctxfree`·`_fpu_fork_context`·`_fp_dumpregs`·`_flush_user_windows_to_stack`·`_flush_user_windows`·`_save_fpu_context`·`_save_context`·`_load_context`·`_pmap_activate`·`_pmap_deactivate`·`_panic`·`_check_for_ast`·`_return_with_state`, 그리고 단위 안의 함수입니다.
- **바탕**: 스테이지 `08_build/runs/tools/m3p1005-stage`(930 파일, manifest 345b3c2b), 지문 기준 `08_build/artifacts/m3p1005/tools-post.txt`(999e6571). 컴파일 줄은 §1004 와 같이 G1X `machdep.c` 줄을 SPARC 로 옮긴 꼴입니다.
- **앞 검증기**(D246): verify1006 본문은 지금 26/26 입니다. D345 를 더하면 "D344 last" 가, 새 도구 파일 둘을 더하면 git(07·10_tools) 검사가 깨지므로 끝난 뒤 **24 / 26** 을 예측합니다.

### 1007.2 방법(§1004 탐침 꼴, 단위 하나)
1. **새 도구** `10_tools/reconstruction/m4_sparc_pcbm.py`(+ 시험 `test_m4_sparc_pcbm.py`): `m4_sparc_fsm.py` 를 옮겨 설정과 원본 점검만 바꿉니다. 앞 도구는 바꾸지 않습니다.
   - 몸 하나 `B`(함수 24 개, 이름 없는 함수 없음), 단위 하나 `pcb`(`src/machdep/sparc/pcb.c`), 꼴 하나 `P1 = [pcb]`.
   - 자료: 시작 0xf0117ad8, 원본 48 B, 길이 46–48 B 허용(끝 0 둘만 짧아질 수 있음), 외부 자료 정의 없음, 포인터 자리 없음, 글 자리 0·8.
   - 관문·L1·`data_check`·상태 판정은 fsm 그대로입니다. 국소 자료 기호(글)는 이미지 이름이 아니고 절 안이면 허용합니다. COMMON 은 원본에 정의된 이름이면 허용합니다(크기와 원본 절은 기록만 하고 판정 밖).
   - 원본 점검(`original_ok`)은 새로 씁니다. 텍스트 24 기호(모두 외부)·자리·크기, 앞뒤 이웃(`_get_vik_rev_level` 0xf009b97c 92 B, `_pmap_allocate_mapping` 0xf009c0a8), 자료 구간 안 기호·포인터 꼴 낱말 없음, 두 글의 바이트와 글 시작 [0, 8], 끝 0 둘을 봅니다.
     자료 왼쪽은 이름 있는 기호가 아니라 날 바이트(앞 8 B = `0a00000000000000`, 그 안 기호 없음)로 봅니다. 오른쪽은 fsm 처럼 "D1 에 기호 없음" 이 아니라 0xf0117b08 = `_level3_only` 를 요구합니다(1007.4).
   - 그 밖에 바꿀 곳(1007.4): 받아들임 기록 고정은 plan 1003 이 아니라 §1005 `m4-sparc-fs-adopt-20261212.json`(5b232208) 의 `inputs` 로 하고, manifest `plan` 단정은 1005 로 합니다. 스테이지·run·객체·후보·부분 경로, 명령 파일 머리글, `collect-ok` 경로, 기록의 plan·decision·도구·범위 칸도 바꿉니다.
     run 안의 도구 지문 검사(`V.TOOLS_REF`, fsm 408 줄)는 그대로 두고, 앞뒤 지문(`FP_BASE`)만 `m3p1005/tools-post.txt` 로 바꿉니다. 둘은 다른 파일입니다.
   - 시험 `test_m4_sparc_pcbm.py` 는 pcb 에 맞는 가짜 객체로 씁니다. fsm 시험 138 줄처럼 외부 자료 정의가 있다고 가정하는 시험은 옮기지 않습니다.
   - 바탕은 `m3p1005-stage`(manifest 345b3c2b 단정)이고, 지문은 `m3p1005/tools-post.txt` 와 같아야 합니다.
2. **되풀이**:
   - 글: `scratch/p1007/iter/pNN/parts/{head.c, B.body}` → `pNN/pcb.c`(머리 + 몸을 바이트째 붙임).
   - 스테이지 `m4p1007-pNN-stage` = `m3p1005-stage` + 1(931). 스테이지 디렉터리와 manifest 가 없음을 먼저 단정합니다.
   - 명령 둘(`-M`·컴파일), EXPECT 하나. 실기 `scratch/p1007/run1007.sh NN`(`run1004.sh` 꼴, NN 01–15; LOCK·gnfsd 검사, 지문은 앞뒤 같고 = m3p1005 post).
   - 비교 `compare NN OUT`, 줄마다 `iter.tsv` 에 적습니다. 함수 맞대기는 `odis1004.py` 꼴 `odis1007.py` 로 합니다.
   - 한 되풀이에서는 글만 고칩니다. 도구를 고쳐야 하면 멈추고 계획에 적은 뒤 다시 시험합니다.
   - 상한 15. 지지되면 비교를 두 번 더 돌려 바이트째 같음을 보고 기록 `09_validation/reconstruction/m4-sparc-pcbm-1007-YYYYMMDD.json` 을 남깁니다. 상한까지 지지되지 않으면 가장 가까운 되풀이를 기록하고 멈추어 보고합니다(상한 소진은 "재구성 불가" 가 아님).
3. **글 쓰기 규칙**:
   - C89, GCC 2.7(07 SPARC 단위와 같은 줄).
   - 형·필드·매크로 이름은 가칭이고, 머리 주석에 "탐침용, 이름 가칭" 을 적습니다.
   - `_blkclr` 과 `_bzero` 는 같은 주소라 바이트가 이름을 가리지 못합니다. 글은 `blkclr` 로 쓰고 이를 기록합니다(i386 `pcb.c` 를 보고 정하지 않음).
   - `_active_threads`·`_active_stacks`·`_pcb_zone` 을 `extern` 으로 둘지 잠정 정의(COMMON)로 둘지는 링크 결과가 같아 바이트로 가리지 못합니다. 첫 글은 `_pcb_zone` 만 이 파일의 정의로 둡니다.
   - 원본에 없는 기능은 더하지 않습니다.
4. **검증**: 독립 검증기 `scratch/p1007/verify1007.py`. verify1004 의 Mach-O 읽기와 재배치 평가를 옮기고, 프로젝트 도구는 쓰지 않습니다.
   - verify1004 의 P 꼬리 5 B 셈(297 줄)과 "나머지 기호는 값 0 인 정의 없음" 검사(315 줄 뒤)는 이 단위에 맞게 바꿉니다. 원본에 정의된 이름의 외부 COMMON(값 = 크기)을 허용하고 그 이름·크기를 기록합니다(1007.4).
   - 지지된 객체의 텍스트·`__data` 재배치를 원본 자리에서 풀어 원본과 같음을 봅니다.
   - 자료 바이트(글 둘·0)를 봅니다.
   - 기록·스테이지·명령·로그·지문·git 을 봅니다.
   - 앞 검증기 verify1006 본문은 **24 / 26** 을 예측합니다. D345 를 더한 지금은 25 / 26 입니다(`scratch/p1007/_verify1006-now.out`; BAD 는 "D344 last" 하나).
5. **결과·보고**: 1007.5 에 결과를 적고 HANDOFF·메모리를 갱신합니다. 07 반영은 사용자 결정입니다.

### 1007.3 하지 않는 것
- 07(특히 `machdep/sparc/thread.h`)·`stage_sparc.py`·앞 도구·앞 기록은 바꾸지 않습니다. 링크·부팅·커밋은 하지 않습니다.
- 원래 파일 나눔(한 파일인지, 예를 들어 `_stack_attach` 앞에서 나뉘는지)은 바이트로 가리지 못합니다. 나눌 자리의 바이트 근거가 없으므로 한 파일 꼴만 탐침하고 나눔은 열어 둡니다.
- 이웃 행 sparc-295(`mb_machdep` 쪽)·sparc-304 이하(pmap)는 이 절 밖입니다.
- SunOS·Linux 글은 보지 않습니다(D237·D055). 07·참조의 다른 아키텍처 `pcb.c` 는 함수 순서 비교에만 썼습니다.

### 1007.4 codex 교차검토(gpt-6.2-sol, 읽기 전용, 1007.1–1007.3 코딩 전) 판정과 계획 고침
- **제 잘못 둘**:
  - (1) `_set_thread_state` 의 task+76 읽기(`_dis.out` 59 줄 `ld [%o0+76]`)를 1007.1 의 필드 목록에서 빠뜨렸습니다.
  - (2) "`__bss`·`__const` 는 없습니다" 를 원본 사실처럼 적었습니다. 링크된 이미지로 보이는 것은 이 텍스트가 그 절을 가리키지 않는다는 것뿐입니다.
  - 둘 다 1007.1 에서 고쳤습니다.
- **codex 인용 줄**: 여럿이 어긋났습니다. 판단은 실제 줄로 했습니다.
  - `_dis.out:52` 는 함수 머리이고 실제 줄은 59, `:336` 은 `sethi` 이고 map 읽기는 347·353·381·387, `:389` 는 `or` 이고 `_panic` 부름은 394 입니다.
  - `m4_sparc_fsm.py:554` 는 `forms_of` 이고 기록 칸은 560 이며, `_factsb.out:34` 는 머리 줄입니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1a. task+76 을 빠뜨림 | `_dis.out` 59 줄 `24 d002204c ld [%o0+76],%o0`(앞 지연 칸 `ld [%i0+12]`) | ✅ 채택(제 잘못 1) |
| 1b. `ld [%o0+36]` 의 `_active_pcb` 표시는 낡은 `sethi` 값이고 실제 map+36; `_active_pcb` 는 `st` 쪽 | `_dis.out` 347·353·381·387 줄(`ld [%o0+36]`) 앞 줄이 `ld [%o3+12]`·`ld [%o0+12]`; `dis1007.py` 22 줄 `hi = {}` 는 함수마다만 비움 | ⚖️ 부분: 사실이나 1007.1 은 이미 "map 은 +36" 이라 적었음. 오해를 막으려 설명 줄만 더함 |
| 2a. 판정부(`gates`·`data_check`·L1·`judge`)는 그대로 쓸 수 있음; 외부 자료 정의 0·자료 재배치 0·국소 글 둘·길이 46–48 인 가짜 객체가 관문을 지남 | `m4_sparc_fsm.py` 161–206(`dext == sorted(... sd['defs'])`, 빈 목록이면 빈 목록), 222–245(`strings`·`size_ok`) 읽음 | ⏭️ 그 시험은 새 도구 시험으로 내가 다시 돌림(계획에 적음) |
| 2b. `original_ok`·`DATA_LEFT`(이름 기호 요구)·`DATA_RIGHT`(D1 에 기호 없음 요구)·plan 1003 고정·이름·머리글·기록 칸을 바꿔야 함 | fsm 33·36·122·309–322(`m['plan'] == 1003`)·438–471(`O.single(DATA_LEFT[0])`, `not any(D1 - 8 < y['value'] <= D1 …)`)·556·560 읽음 | ✅ 채택: 1007.2 에 적음 |
| 2c. run 안 `V.TOOLS_REF` 와 앞뒤 지문 `FP_BASE` 는 다른 것이니 섞지 말 것 | fsm 408 줄(`V.TOOLS_REF`)·541 줄(`FP_BASE`) | ✅ 채택(주의로 1007.2 에 적음) |
| 3a. fsm 시험 138 줄이 외부 자료 정의 첫째를 늘 집음 | `test_m4_sparc_fsm.py` 138 줄 `d0 = s['data']['defs'][0]` | ✅ 채택: pcb 전용 시험 |
| 3b. verify1004 의 P 꼬리 셈과 "나머지 기호 값 0" 검사가 COMMON 을 거절함 | `verify1004.py` 297 줄(`5 if bodies[-1] == 'P'`), 315·319 줄(`kind(y) == 0 and y['value'] == 0`) | ✅ 채택: 1007.2-4 에 적음 |
| 3c. COMMON 셋의 객체 크기·주인은 이미지로 정해지지 않음; `__bss`·`__const` 없음은 관문이지 원본 사실이 아님 | `_factsb.out` 셋 다 `__common` 기호(다음 기호까지 8 B); 원본은 링크된 이미지 | ✅ 채택(제 잘못 2) |
| 4. 단위 안 부름은 L1·독립 평가기가 다루고, `_blkclr` 표기는 검사와 맞으며, 패닉 글 참조와 그 뒤 흐름을 지킬 것 | `l1_sparc.py` 99 줄(`WDISP30`), `_calc.out` 14 줄(같은 주소 0xf0094e58), `_dis.out` 394 줄(`call _panic`)·뒤 `_load_context` | ⏭️ 계획 그대로(행동 바뀜 없음) |
| 5. verify1006 은 지금 25/26, 끝난 뒤 24/26 | 내가 돌린 `scratch/p1007/_verify1006-now.out` 25/26(BAD 는 D344 last 하나) | ✅ 사실(1007.2-4 에 적음; 24/26 은 실행으로 확인) |

### 1007.5 중간 결과(2026-12-13; 되풀이 다섯에서 멈춤, 07 불변, 실기는 컴파일만, 커밋 안 함)
- **제 잘못 하나**: `make_pcbm.py` 의 `REC1003` 바꿈 수를 4 로 셈했으나 정의 줄을 바꾼 뒤 남는 것은 6 이었습니다. 단정에서 멈추어 아무것도 쓰이지 않았고, 수를 고쳐 다시 만들었습니다.
- **도구**:
  - `m4_sparc_pcbm.py` 6a47bd2c(570 줄)를 `scratch/p1007/make_pcbm.py` 로 fsm 에서 만들었습니다. `original_ok` 는 이 단위로 새로 썼고 원본에서 참입니다. 바탕 점검은 930 파일입니다.
  - 시험 `test_m4_sparc_pcbm.py` bd3afa6f(222 줄)는 10 OK 입니다.
  - 실기 스크립트는 `scratch/p1007/run1007.sh` 97fcd809, 함수 맞대기는 `odis1007.py`, 요약은 `show1007.py` 입니다.
- **되풀이**(`scratch/p1007/iter.tsv`): p01–p05 모두 run 상태 0, stderr 비어 있음이고, 지문은 앞뒤가 같으며 m3p1005 post 와 같습니다.
  - p01: 첫 글. `__data` 는 처음부터 원본과 같았습니다(46 B, 글 둘, 재배치 0). 텍스트는 1,736 B(8 B 짧음)였습니다.
  - p02: `_pcb_synch` 의 선언 초기화, `new->task != old->task` 차례로 바꿨습니다. `_set_thread_state` 는 두 길에서 따로 돌아가게 했고, `_thread_userstack` 은 if/else 로 썼습니다.
  - p03: `_set_thread_state` 는 `thread_start` 쪽을 먼저 빠져나가는 if 로, `_thread_userstack` 은 임시 변수에 USRSTACK 를 먼저 넣는 꼴로 바꿨습니다. **23/24 MATCH** 이고, 텍스트 1,744 B·자료 46 B 로 크기가 같습니다. 객체는 3ba052af 입니다.
  - p04: pcb 를 정하는 줄을 if 뒤로 옮겼더니 `_set_thread_state` 가 더 멀어졌습니다.
  - p05: task+76 값을 변수에 먼저 읽었으나 p03 과 같았습니다.
- **남은 차이**(p03·p05): `_set_thread_state` 의 한 낱말 자리입니다.
  - 원본은 `ld [%i0+40],%i2` 를 비교(`subcc`) 앞에 두고, `bne` 의 지연 칸에는 뒤따르는 `add %i2,564,%o0` 을 둡니다.
  - 탐침 객체는 그 `ld` 를 `bne` 의 지연 칸으로 옮깁니다. 나머지 바이트와 참조는 같습니다.
  - 이것은 지연 칸 채우기(reorg)의 선택에서 생기는 차이로 보입니다(추정). 글 차례만 바꾼 세 변형으로는 움직이지 않았습니다.
- **멈춘 까닭**: 다음 걸음은 둘 가운데 하나입니다. 하나는 §951 꼴의 RTL 덤프 진단 run(`.sched2`·`.dbr` 로 지연 칸 이전 차례를 봄)이고, 이것은 1007.2 에 없는 단계라 계획과 교차검토가 먼저입니다. 다른 하나는 공개 GCC 2.7.2 `reorg.c` 열람이고, §951 에서 사용자 결정으로 남긴 일입니다. 그래서 상한(15) 전에 멈추고 여쭙습니다.
- 07·`stage_sparc.py`·앞 도구·앞 기록은 바뀌지 않았습니다. 기록(`m4-sparc-pcbm-1007-*.json`)과 verify1007 은 아직 만들지 않았습니다.
- **이어서(2026-12-13, §1008 뒤)**: §1008 의 진단으로 얻은 꼴(v09)을 되풀이 **p06** 으로 제자리에서 탐침했습니다. p06 은 p03 에서 `_set_thread_state` 의 두 줄만 바꾼 글입니다(`pcb = *(volatile pcb_t *)&thread->pcb;`, `thread_start(thread, *(volatile int *)&ts->r_pc);`).
  - 결과: **supported**(OBJECT_MATCH, 24/24 MATCH, 다른 바이트·참조 0, `__data` 46 B 맞음, stderr 비어 있음, 꼴 P1 지지). 비교 세 번이 바이트째 같습니다.
  - 객체는 `P1007p06__B__pcb.o`(3aa0085b)이고, COMMON 은 `_pcb_zone`(크기 8) 하나입니다(기록만).
  - 기록 `09_validation/reconstruction/m4-sparc-pcbm-1007-20261213.json`(3300ef5a) = `scratch/p1007/cmp/p06-1.json` = `p06-2` = `p06-3` 입니다.
  - 독립 검증은 1008.2 의 8 대로 verify1008 이 겸합니다(1008.5).
  - 07 은 바뀌지 않았습니다. 받아들임(07 반영)과 volatile 을 어디에 둘지는 사용자 결정입니다.

## 1008. M4-SPARC-78 — D346: pcb `_set_thread_state` 의 RTL 덤프 진단(코딩 전 계획, 2026-12-13; 07 불변, 실기는 컴파일만; §951 꼴)

### 1008.1 사실(python; `scratch/p1008/facts1008.py` → `_facts.out`)
- **p03**(§1007 의 가장 가까운 되풀이):
  - 스테이지 `08_build/runs/tools/m4p1007-p03-stage`(목록 a1d1a11b, `m4_sparc_pcbm.stage_check('03')` 통과, 931 파일).
  - 그 안의 `src/machdep/sparc/pcb.c` = `scratch/p1007/iter/p03/pcb.c`(2939be1f, 9,859 B).
  - 명령 파일 `m4p1007-sparc-p03.cmd`(fd933566): RUN 이 2·3 줄(`-M`, 컴파일), EXPECT 가 4 줄입니다.
  - 컴파일 줄은 41 낱말입니다. 그 가운데 `-Isrc/…` 11 개, `-imacros` 1 개(인수 `src/generated/meta_features.h`), `-g` 1 개가 있고 `-d…` 깃발은 없습니다. `-c src/src/machdep/sparc/pcb.c`, `-o stage/P1007p03__B__pcb.o` 입니다.
  - 객체는 `P1007p03__B__pcb.o`(3ba052af)입니다. 비교 기록 `scratch/p1007/cmp/p03.json`(0d157fac)에서 23/24 MATCH 이고, `_set_thread_state`(0xf009ba98, 132 B, `__text` 안 192)만 DIFF 11 B 입니다. 다른 바이트는 `__text` 오프셋 220–231(함수 안 28–39, 세 낱말) 창 안에 있고, 그 가운데 222 는 같습니다.
- **남은 차이**(1007.5): 원본은 함수 안 28 `ld [%i0+40],%i2`, 32 `subcc %o0,0,%g0`, 36 `bne ->108`, 40 `add %i2,564,%o0`(지연 칸, 끊지 않는 `bne`) 순입니다. p03 은 28 `subcc`, 32 `bne`, 36 `ld`(지연 칸), 40 `add` 순입니다.
- **덤프 방법 선례**: §951 `m4p951-d01`(`scratch/p951/run951d.sh` 91e1ff01, 도구 `m4_sparc_ckd.py` 43e6ae3d)의 덤프 13 개(`rtl jump cse loop cse2 flow combine sched lreg greg sched2 jump2 dbr`)가 `out/d01/<소스>.c.<패스>` 로 생겼습니다. `.dbr` 머리는 `;; Reorg pass #1:` … 이고, 함수 앞에는 `;; Function <이름>` 줄이 섭니다. 이번 단위는 함수 24 개이므로 덤프를 함수별로 잘라 읽어야 합니다.
- **실기**: 지문 `08_build/artifacts/m3p1005/tools-post.txt` 999e6571(= m3p950 post). run ID `m4p1008-d01`·`m4p1008-v01`·`m4p1008-v02` 는 REGISTRY 에 없고 디렉터리도 없습니다.
- **앞 검증기 기준점**(D246): verify1006 을 지금 돌리면 **24 / 26** 입니다(`scratch/p1008/_verify1006-pre1008.out`). BAD 는 "D344 last"(D345·D346 이 뒤에 있음)와 git(새 도구 `m4_sparc_pcbm.py`·시험) 둘입니다. verify1007 은 아직 없습니다(§1007 이 지지 전에 멈춤).

### 1008.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_pcd.py` + 시험 `test_m4_sparc_pcd.py`; 앞 도구는 import 해 쓰기만)
1. **덤프 run `m4p1008-d01`**:
   - 스테이지는 `m4p1007-p03-stage` 그대로입니다(목록 SHA 고정, `pcbm.stage_check('03')`).
   - p03 컴파일 줄(파일 3 줄)을 python 으로 바꿔 한 줄 `RUNIN stage/d01 …` 을 만듭니다. `-imacros` 인수, `-Isrc/…` 11 개, `-c` 인수에만 `@R/` 를 붙이고, `-g` 앞에 §951 의 덤프 깃발 13 개를 넣고, `-o @R/stage/d01/pcb.o` 로 합니다.
   - 바뀐 낱말 수(imacros 1·c 1·o 1·I 11)와 나머지 낱말이 그대로임을 단정합니다. EXPECT 는 `d01/pcb.o` 하나입니다.
   - 실기 스크립트 `scratch/p1008/run1008.sh d01`(§951 꼴: LOCK·gnfsd 확인, 지문 앞 = m3p1005 post, `kr_run` prepare/launch/wait/collect, 지문 뒤 = 앞)입니다. §951 스크립트와 달리 `collect` 가 실패해도 뒤 지문을 먼저 받은 뒤 실패로 끝냅니다(1008.4).
2. **덤프가 p03 의 코드를 그리는지 확인**(`pcd.py equiv d01`):
   - d01 객체의 절(이름·크기·주소·정렬·깃발·바이트), 재배치 전부, 비디버그 기호가 p03 객체와 같아야 합니다(`m4_sparc_ckd.obj_view(...)[0]`).
   - 디버그는 따로 봅니다. stab 전체(이름·종류·절·desc·값)를 차례대로 맞대고, 다른 것이 소스 경로(`N_SO` 등 경로 글)뿐인지 적습니다. `obj_view` 의 stab 보기는 값을 빼고 정렬하므로 이 확인에 쓰지 않습니다(§952.4).
   - 덤프 파일 이름이 정확히 `d01/pcb.c.<패스>` 13 개인지, stderr 가 비었는지, 그 밖의 파일이 없는지 봅니다. 하나라도 어긋나면 덤프 해석과 변형 run 을 멈춥니다.
3. **덤프 읽기**(`pcd.py dumps d01 OUT`, 출력 `scratch/p1008/dumps-d01.out`):
   - 패스마다 `;; Function set_thread_state` 부터 다음 `;; Function` 앞까지만 잘라, insn·jump_insn·call_insn 기록(번호, 꼴)을 차례대로 적습니다. 함수의 끝은 다음 함수의 Reorg 셈 줄(`;; Reorg pass` …) 앞에서 끊습니다.
   - `.dbr` 의 `sequence` 기록은 안의 분기(또는 호출)와 지연 칸 insn(`insn/s` 꼴 포함)으로 풀어 적고, `REG_DEAD`·`REG_UNUSED` 메모는 그것을 가진 안쪽 insn 에 붙입니다.
   - insn 번호는 함수마다 새로 시작하고 패스 사이에서 바뀔 수 있으므로, 같은 연산은 번호만이 아니라 피연산자(번지 `+40`·`+12`·`+76`·`+564`)와 흐름으로 맞춥니다. 배정 전 패스에서는 의사 레지스터 번호를 적습니다.
   - 찾을 것: (가) `thread+40` 읽기(pcb), (나) `thread+12` 읽기와 `task+76` 읽기, (다) 0 과의 비교, (라) 조건 분기, (마) `pcb+564` 더하기(memcpy 의 첫 인수), (바) `count` 비교와 그 분기.
   - `.sched`·`.lreg`·`.greg`·`.sched2`·`.jump2`·`.dbr` 에서 (가)–(마)의 차례와 배정된 하드 레지스터를 표로 남기고, `.dbr` 에서는 어느 insn 이 어느 분기의 지연 칸(`sequence`)에 들어갔는지를 적습니다. 그 insn 에 붙은 메모(`REG_DEAD`·`REG_UNUSED` 등)도 적습니다.
   - Reorg 셈 줄은 그 함수의 `;; Function` 머리 **앞에** 섭니다(§978 `scsi_config.c.dbr` 355–370 줄, §951 `in_cksum.c.dbr` 1–16 줄). `set_thread_state` 머리 바로 앞의 셈 줄을 이 함수의 것으로 적습니다.
   - 덤프 글에서 읽은 사실만 적습니다. 컴파일러 내부의 이유는 "추정" 으로 표시합니다. `.sched2`·`.dbr` 가 없거나 (가)–(라)를 찾지 못하면 변형 run 없이 멈추고 여쭙니다.
4. **변형 run `m4p1008-v01`**(덤프를 읽은 뒤):
   - 3 의 결과로 세운 변형을 한 run 에 최대 8 개 넣습니다.
   - 각 변형은 p03 `pcb.c` 에서 `_set_thread_state` 함수 안의 줄만 바꾼 글입니다. 함수 첫 줄 바로 위에 표시 `/* plan 1008 vNN */` 을 한 번 둡니다(줄 번호가 밀려 stab 만 달라짐). 함수 밖의 글은 바이트째 같아야 하고, 표시는 반환형 줄(`kern_return_t`) 바로 위에 정확히 하나입니다. 바뀐 diff 줄(더한 줄 + 뺀 줄, 표시 포함)은 v01·v02 모두 12 줄 이하입니다. 표시는 RTL 덤프의 줄 메모와 stab 의 줄 번호도 밉니다. 코드가 같은지는 제자리 탐침(6)에서 다시 봅니다.
   - 돌리기 전에 `scratch/p1008/iter.tsv` 에 이름·SHA·의도를 적습니다.
   - 스테이지 `08_build/runs/tools/m4p1008-v01-stage` = `m4p1007-p03-stage` 의 파일 전부 + 새 파일 `src/m4probe1008/vNN/pcb.c` 입니다. 나무 전체를 걸어 바탕과 같음과 더한 것 = 변형 수를 단정합니다.
   - 명령은 변형마다 `RUNIN stage/vNN` 한 줄(1 과 같은 꼴, `-c @R/src/src/m4probe1008/vNN/pcb.c`)이고, EXPECT 는 `vNN/pcb.o` 입니다. 덤프도 함께 받습니다.
5. **판정**(`pcd.py compare RUN OUT.json`, 두 번 돌려 바이트째 같음):
   - run 무결성은 §951 비교 꼴로 봅니다(DONE, 입력, 스테이지 = 입력, 도구, prepare, 명령, 상태 0).
   - 변형 객체마다 pcbm 의 `gates`·`want_places`·`data_check`·`judge` 를 `unit='pcb'` 로 그대로 부르고, `l1_sparc` 비교(`__text` 0xf009b9d8, `__data` 0xf0117ad8 고정)를 씁니다. 네 함수는 객체 내용·자리·주어진 상태만 쓰고 파일 이름·소스 경로·nn 을 보지 않습니다(`m4_sparc_pcbm.py` 142–185·203–254 줄). `compare_unit` 은 pNN 경로와 `-M`·컴파일 짝 로그 번호에 묶여 있어 부르지 않고, 재배치 대상 검사(`FBM.reloc_targets`)와 L1 결과 바꾸기만 같은 꼴로 옮깁니다.
   - 변형 run 에는 `-M` 줄이 없으므로 `judge` 의 `dep_ok` 는 참으로 두고(따로 된 의존 명령 없음), 그 변형의 컴파일 상태 0·객체 있음·stderr 빈 것을 따로 요구합니다.
   - `supported` 는 "글 일치 후보" 로만 적습니다. 경로가 탐침 자리라 §1007 판정과 같지 않습니다.
   - 진단으로는 함수별 다른 바이트 수와 `_set_thread_state` 의 다른 낱말 자리를 적습니다.
6. **제자리 탐침**(후보가 있을 때): 후보 가운데 p03 에서 가장 적게 바꾼 것 하나의 `_set_thread_state` 를 §1007 의 되풀이 p06 `B.body` 로 옮깁니다(머리는 p03 그대로, 표시 주석은 넣지 않음). 그 뒤 §1007.2 그대로 pcbm 도구로 stage/cmd/`run1007.sh 06`/compare 를 돌리고, 지지되면 비교를 두 번 더 돌려 바이트째 같음을 봅니다. 이어 §1007 의 기록 `m4-sparc-pcbm-1007-YYYYMMDD.json` 을 남깁니다. pcbm 도구는 바꾸지 않습니다.
7. **멈춤 규칙**:
   - 변형 run 은 이 절에서 둘(`v01`, 필요하면 `v02`)까지입니다. v02 는 v01 결과를 본 뒤에만 세웁니다.
   - 변형 하나가 컴파일에 실패해 run 이 거둬지지 않으면 `stage` 의 로그를 증거로 남기고, 그 변형을 빼고 다음 run 번호로 다시 돌립니다(둘 한도 안).
   - 둘 다 맞지 않거나 p06 이 지지되지 않으면, 덤프 사실·시험한 꼴·남은 차이를 적고 사용자께 다음을 여쭙니다(예: 공개 GCC 2.7.2 `reorg.c` 열람, pcb 를 남은 단위로 미룸).
8. **기록과 검증**:
   - 진단 기록 `09_validation/reconstruction/m4-sparc-pcd-1008-YYYYMMDD.json` 에 d01 같음, 덤프 파일 SHA, 덤프 읽기 출력 SHA, 변형 run 의 두 비교를 담습니다. d01 에서 멈추거나 변형 run 이 거둬지지 않은 경우에도 기록을 남깁니다(거둬지지 않은 run 은 `stage/_log/status`·`output.manifest`·로그의 SHA 와 앞뒤 지문을 담음).
   - verify1008 은 §1007 의 독립 검증(1007.2 의 4)을 겸합니다. 따로 verify1007 을 만들지 않습니다.
   - 독립 검증기 `scratch/p1008/verify1008.py` 는 프로젝트 도구를 쓰지 않습니다. 자체 Mach-O 읽기(verify1004 에서 옮김)로 다음을 봅니다.
     - d01 의 같음
     - 덤프 파일 SHA
     - 후보 객체의 텍스트·`__data` 를 원본 자리에서 재배치를 풀어 원본과 맞댐
     - p06 이 지지되면 §1007.2 의 4 의 검사(외부 COMMON 허용과 크기 기록, 글 둘·0)
     - 기록·스테이지·명령·로그·지문·git
   - 앞 검증기는 D246 대로 verify1006 본문입니다. 예측: **24 / 26** 이고, BAD 는 지금과 같은 둘입니다(git 줄에 새 도구 둘이 더 보임). `stage_sparc.py` 를 바꾸지 않으므로 회귀는 돌리지 않습니다.
9. **결과·보고**: 1008.5 에 결과를 적고, §1007 이 지지되면 1007.5 에 이어 적습니다. HANDOFF·메모리를 갱신합니다. 07 반영은 사용자 결정입니다.

### 1008.3 하지 않는 것
- 07·`stage_sparc.py`·`m4_sparc_pcbm.py`·`m4_sparc_ckd.py`·앞 기록은 바꾸지 않습니다.
- gcc 원본(`reorg.c`·`sched.c`·`config/sparc`)은 받지 않습니다(D346 은 1 만 고름).
- 받아들임, 링크·부팅, 커밋은 하지 않습니다.
- SunOS·Linux 글은 보지 않습니다(D237·D055).

### 1008.4 codex 교차검토(gpt-6.2-sol, 읽기 전용, 1008.1–1008.3 코딩 전) 판정과 계획 고침
codex 가 인용한 파일:줄 34 곳을 python 으로 뽑아 열었습니다(`scratch/p1008/_codex_cites.out`, 모두 있음). 내 오류부터 적습니다.

내 오류:
1. 1008.1 에서 "DIFF 11 B(객체 오프셋 220–231)" 라고만 적어, 12 B 창 안에서 222 가 같다는 점이 빠졌습니다(`cmp/p03.json` 628–640 줄).
2. 덤프를 `;; Function` 머리에서 다음 머리까지 자르면, 이 함수의 Reorg 셈 줄(머리 앞에 섬)을 놓치고 다음 함수의 셈 줄을 끌어옵니다.
3. 거둬지지 않은 run 의 처리가 모자랐습니다. §951 스크립트는 `collect` 가 실패하면 뒤 지문 전에 끝나고(`run951d.sh` 22·23 줄), d01 에서 멈출 때의 기록 꼴도 정하지 않았습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 1008.1 의 SHA·줄·셈·차례는 맞음. 다만 220–231 은 `__text` 오프셋 창이고 222 는 같음 | `_facts.out` 1–24 줄, `cmp/p03.json` 611–640 줄(범위 [192,324], diff 11 개에 222 없음), `_dis.out` 59–66 줄(원본 `ld; subcc; bne ->108; add`) 열람 | ✅ 채택(내 오류 1): 1008.1 |
| 2 | p03 줄을 §951 꼴로 바꾸면 `parse_cmdfile` 을 통과함(14 곳 바꿈). `dump_line` 의 p07 고정값·`in_cksum.o` 를 바꿔야 함 | `m4_sparc_ckd.py` 36–61 줄(REL·P07_OUT·`in_cksum.o` 고정), `kr_run.py` 108–128 줄(낱말마다 `@R` 하나, `@R/`·`-I@R/` 로 시작), 196·248–253 줄 열람. 통과 여부는 도구 시험에서 `parse_cmdfile` 을 직접 불러 확인함 | ⚖️ 부분 채택: 바꿀 곳은 확인, 통과는 시험에서 확인 |
| 3 | pcbm 의 `gates`·`want_places`·`data_check`·`judge` 는 이름·경로·nn 을 안 봄. `compare_unit` 은 봄. `dep_ok` 를 문서화할 것 | `m4_sparc_pcbm.py` 142–185·203–254 줄(인수는 `unit`·객체·상태뿐), 447–487 줄(`cand(nn…)`·`out(nn…)`·`2*j` 로그) 열람 | ✅ 채택: 1008.2 의 5 |
| 4 | 셈 줄이 머리 앞에 섬. `sequence` 를 풀고 메모를 안쪽 insn 에 붙일 것. 번호는 함수마다 새로 시작 | `scsi_config.c.dbr` 354–372·404–422 줄(앞 함수 끝 note → 셈 → `;; Function`), `in_cksum.c.dbr` 45–88 줄(`sequence[` 안 `jump_insn`·`insn/s`, `REG_DEAD` 는 안쪽), `m4_sparc_ckd.py` 85–100 줄(`parse_dump` 은 바깥 기록 하나로 묶음) 열람 | ✅ 채택(내 오류 2): 1008.2 의 3 |
| 5 | 표시 줄 검사 가능. 한도를 v02 에도. `__LINE__`·`__FILE__` 없음. 표시는 RTL 줄 메모도 밂 | `p03/pcb.c` 165–187 줄 열람. python 으로 `pcb.c` 와 `-M` 출력(`00.out`)의 머리 파일 10 개에서 `__LINE__`·`__FILE__` 0 건 | ✅ 채택: 1008.2 의 4 |
| 6 | verify1006 예측 24 / 26, BAD 둘 그대로(git 줄에 새 파일이 더 보임) | `verify1006.py` 238–241 줄(D344 마지막, git 정확 목록), `_verify1006-pre1008.out` 31–35 줄(24/26) 열람 | ✅ 채택 |
| 7 | p06 은 상한 안이고 아직 없음. §1007 독립 검증을 분명히 할 것. 실패 run 기록과 뒤 지문 | `RECONSTRUCTION_PLAN.md` 1884–1902 줄(NN 01–15, 1007.2 의 4), `m4_sparc_pcbm.py` 330–348 줄(stage 가 `pcb.c` 를 만듦), `kr_run.py` 326–360 줄(collect 와 거둔 뒤 다시 해시), `run951d.sh` 21–24 줄 열람. 08_build/runs 에 `m4p1007-sparc-p06` 없음(`_facts.out` 의 같은 꼴 검사는 1008 ID 만 봤으므로 도구가 stage 때 단정) | ✅ 채택(내 오류 3): 1008.2 의 1·8 |
| 8 | 변형 힌트(추측): task 포인터 변수, 레지스터 묶음 포인터 변수, 같은 뜻의 다른 분기 꼴. `.sched2`·`.jump2` 를 먼저 볼 것. p04·p05 는 이미 해 봄 | `p04/pcb.c` 172–181 줄, `p05/pcb.c` 170–182 줄 열람(사실 부분만). 힌트는 결과를 보지 않은 추측 | ⏭️ 덤프 읽기 뒤 변형 후보로만 |

### 1008.5 결과(2026-12-13; 기록 `09_validation/reconstruction/m4-sparc-pcd-1008-20261213.json` a95cd957, §1007 기록 3300ef5a; verify1008)
내 오류(먼저): 모두 시험·단정·첫 실행에서 잡았고, 잘못된 결과가 기록에 들어간 것은 없습니다.
1. 도구 첫 글의 세 곳이 시험에서 실패했습니다.
   - Reorg 셈 줄에 빈 `;; ` 줄이 섞였습니다.
   - `sequence` 의 안쪽 insn 을 첫 `] )` 에서 끊었는데, 그것은 호출의 `parallel` 을 닫는 줄이었습니다. 들여쓰기로 끊도록 고쳤습니다.
   - 변형 검사가 표시 줄만 더한 글도 받아들였습니다.
   셋 다 실기 run 전에 고쳤고, 시험은 7 OK 입니다.
2. `p03_check` 에 두 참거짓을 `==` 로 맞대는 뜻 없는 단정을 썼습니다. 돌리기 전에 고쳤습니다.
3. `odis1008.py` 를 만들 때 함수 거르기 인수 번호를 옮기지 않아 처음에 모든 함수를 찍었습니다. 고쳐서 다시 찍었습니다.
4. verify1008 첫 글에 쓰지 않는 줄 셋(빈 고리, 쓰지 않는 상수, `if False`)이 남아 있었습니다. 돌리기 전에 지웠습니다.

- **도구**: `m4_sparc_pcd.py` 와 시험 `test_m4_sparc_pcd.py`(7 OK, `scratch/p1008/test_pcd.out`)입니다. 실기 스크립트는 `scratch/p1008/run1008.sh` 입니다.
  - 세 run 모두 상태 0 이고, 지문은 앞뒤가 같으며 m3p1005 post 와 같습니다.
  - 명령 파일은 쓰기 전에 `kr_run.parse_cmdfile` 로 통과를 확인했습니다.
- **덤프 run `m4p1008-d01`**:
  - d01 객체는 p03 객체와 절 바이트·재배치·비디버그 기호가 같습니다.
  - stab 378 개를 차례·값까지 맞대어, 다른 것은 소스 경로 하나뿐입니다(`equiv-d01.out`).
  - 덤프는 정확히 13 개이고 stderr 는 비었습니다.
- **덤프 읽기**(`scratch/p1008/dumps-d01.out`; 덤프 글의 사실만):
  - `.sched`·`.sched2`·`.jump2` 의 차례는 같습니다. insn 30(`thread+12` → `%o0`), 32(`+76` → `%o0`), **27(`thread+40` → `%i2`, pcb)**, 33(`%o0` 과 0 비교), 34(`bne`), 59(`%i2+564` → `%o0`) 순입니다.
  - 이 차례는 원본 최종 바이트의 차례(함수 안 24·28·32·36·40)와 같습니다. 곧 지연 칸 채우기 앞까지는 원본과 같습니다.
  - `.dbr` 에서는 34 의 `sequence` 지연 칸에 27 이 들어갔습니다(p03 의 차이). 이 함수의 Reorg 셈은 첫째 패스에서 8 개 가운데 5 개가 첫째 함수에서 채워졌고, 둘째 함수(insn 17 의 끊는 칸)에서 1 개가 채워졌습니다.
  - `.greg` 배정: pcb(의사 72) → 26(`%i2`), thread(68) → 24, ts(69) → 25 입니다.
- **변형 run `m4p1008-v01`**(8 개, `scratch/p1008/iter.tsv`; 비교 두 번 같음):
  - v02–v06(`t_w76` volatile, `register` 뺌, 쉼표 식, `!= 0`, ts 의 `register` 뺌)은 p03 과 같은 세 낱말(28·32·36)이 다릅니다.
  - v01·v08(pcb 읽기만 volatile)은 pcb 읽기가 비교 앞(28, 원본과 같음)에 남습니다. 대신 `bne,a` 의 끊는 지연 칸이 분기 대상 쪽 첫 insn(42, `ld [%i1+4],%o1`)으로 채워져 68 B 가 다릅니다.
  - v07(둘 다 volatile)은 74 B 가 다릅니다.
- **변형 run `m4p1008-v02`**(v01 결과를 본 뒤 4 개):
  - **v09·v10·v11 은 supported 입니다**(관문 모두 참, OBJECT_MATCH, 24/24, `__data` 맞음, stderr 비어 있음). 셋은 pcb 읽기와 `thread_start` 인수(`ts->r_pc`) 읽기를 모두 volatile 로 읽습니다(v09 는 두 cast, v10 은 volatile 구조체 포인터 cast, v11 은 ts 를 volatile 가리킴으로 선언).
  - 세 객체의 코드(절 바이트·재배치)는 서로 같고, p06 의 코드와도 같습니다.
  - v12(인수 읽기만 volatile)는 p03 과 같습니다.
  - 바뀐 줄 수는 셋 모두 5 줄(표시 포함)로 같습니다. 그래서 덤프가 가리킨 두 읽기(27·42)에만 손댄 v09 를 p06 으로 옮겼습니다.
- **추정(확인하지 않음)**: 이 컴파일러의 지연 칸 채우기는 volatile 메모리 읽기를 지연 칸으로 옮기지 않는 것으로 보입니다(v01·v08 의 27, v09–v11 의 42).
  - 그래서 원본에서는 pcb 읽기와 대상 쪽 첫 읽기가 모두 옮겨지지 않았고, 떨어지는 쪽의 `add` 가 끊지 않는 칸에 들어간 것으로 보입니다.
  - `reorg.c` 를 읽지 않았으므로 내부 이유는 적지 않습니다. 원본에서 volatile 이 어디에 있었는지(함수 안 cast, 포인터 선언, 구조체 필드나 머리 파일의 형)는 바이트로 가리지 못합니다(v09·v10·v11 이 같은 코드).
- **§1007 마무리**: 1007.5 끝에 p06 결과를 이어 적었습니다(supported, 기록 3300ef5a).
- **독립 검증** `scratch/p1008/verify1008.py`: 프로젝트 도구 없이 verify1004 의 Mach-O 읽기와 재배치 평가를 그대로 옮겼습니다. 이 절을 쓰기 전에는 52 개 가운데 계획 절 검사 하나만 BAD 였습니다(`_verify1008-pre.out`).
  - p06 과 v09·v10·v11 객체는 원본 자리에서 텍스트 재배치를 모두 풀어 원본과 같고, `__data` 는 재배치 없이 원본 바이트와 같습니다.
  - d01 = p03 코드, 덤프 차례, `sequence`, 셈 줄, 변형 글 규칙, 기록·스테이지·명령·지문·git 도 봅니다.
- **앞 검증기**(D246): verify1006 은 예측대로 **24 / 26** 입니다(`_verify1006-post1008.out`; BAD 는 "D344 last" 와 git, git 줄에 새 도구 넷이 보임). `stage_sparc.py` 를 바꾸지 않았으므로 회귀는 돌리지 않았습니다.
- **한계**: SPARC 만, 컴파일만 했습니다. 변형은 탐침 자리에서, p06 은 제자리(`src/machdep/sparc/pcb.c`)에서 컴파일했습니다. 07 은 바뀌지 않았습니다. 형·필드 이름은 가칭이고, 파일 나눔과 volatile 의 자리는 열려 있습니다. 받아들임은 사용자 결정입니다.

## 1009. M4-SPARC-79 — D347 반영: pcb 단위(§1007 p06, 꼴 P1)를 SPARC 덮어쓰기 새 파일 `pcb.c` 로, 머리 주석을 고친 글을 먼저 탐침한 뒤 278 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-18; 실기는 컴파일만; §1005 꼴)

### 1009.1 사실(python; `scratch/p1009/facts1009.py` → `_facts.out`, 예측 셈 `scratch/p1009/calc1009.py` → `_calc.out`)
- **꼴(권장안, D347)**: §1007 은 한 파일 꼴 P1 만 탐침했고, 제자리(`src/machdep/sparc/pcb.c`)에서 지지된 글은 p06 하나입니다. 그래서 p06 을 그대로 씁니다.
  - volatile 은 p06 의 두 cast(`pcb = *(volatile pcb_t *)&thread->pcb;`, `thread_start(thread, *(volatile int *)&ts->r_pc);`)입니다. §1008 의 v10(구조체 포인터 cast)·v11(`ts` 를 volatile 가리킴으로 선언)도 같은 코드였지만 탐침 자리에서만 컴파일했으므로 쓰지 않습니다.
  - 원래 파일 나눔, volatile 의 원래 자리, 형·필드 이름은 바이트로 정해지지 않습니다. 파일 이름 `pcb.c` 도 가칭입니다(원본 `__data` 에 sccsid 가 없음).
- **§1007 p06 글**(`scratch/p1007/iter/p06/`; 모두 ASCII, 줄 끝 공백 없음, 모드 664, 기록 1007(3300ef5a) 의 `source_sha256` 와 같음):

  | 글 | SHA | 줄 | 바이트 |
  |---|---|---|---|
  | `parts/head.c` | fd667d62 | 131 | 3,095 |
  | `parts/B.body` | 335687cf | 303 | 6,802 |
  | `pcb.c` | 1c5c3c39 | 434 | 9,897 |

  - `pcb.c` = `head.c` + `B.body` 바이트째입니다. 머리는 1–6 줄 탐침 주석("Plan 1007 probe (scratch only): …"), 7 줄 빈 줄, 8 줄 `#import <sys/types.h>`(유일한 import), 131 줄 MARK(`/* end of the shared head */`)입니다.
  - p03 과 다른 곳은 `_set_thread_state` 의 두 줄(174·176 줄)뿐입니다. 가장 긴 줄은 탭을 8 칸으로 펴서 89 열입니다(몸 쪽; 바꾸지 않음).
  - 탐침 객체 `08_build/runs/m4p1007-sparc-p06/out/P1007p06__B__pcb.o`(3aa0085b): `__text` 1,744(재배치 104)·`__data` 46(0), stab 379, 미정의 24, COMMON `_pcb_zone`(값 8) 하나. 정의는 함수 24 개(SECT)와 `_pcb_zone` 입니다.
  - 탐침 로그: 명령 00(`-M`) stdout 310 B, 01(컴파일) stdout 0 B, stderr 둘 다 0 B, 상태 둘 다 0. `-M` 첫 줄은 `pcb.o: src/src/machdep/sparc/pcb.c src/src/bsd/sys/types.h \` 입니다. 경로가 반영 자리와 같으므로 이름 바꿈이 없습니다(§1005 의 `fillsysinfo` 와 다름).
  - 명령 파일 `m4p1007-sparc-p06.cmd`(2cc06ea1): 머리 주석 1 줄, RUN 2(-M·컴파일), EXPECT 1. 스테이지 `m4p1007-p06-stage` 931 파일(manifest 885ed085). 지문 앞뒤 999e6571 = `m3p1005/tools-post.txt`.
- **07 자리**: `07_kernel/v183.34/sparc/src/machdep/sparc/`(지금 24 파일). `src/machdep/sparc/pcb.c` 는 sparc·common 덮어쓰기, 07 본 트리, `m3p1005-stage` 어디에도 없습니다. 07 의 `pcb*` 파일은 `src/machdep/i386/pcb.c`·`src/machdep/m68k/pcb.c` 둘이고, `m3p1005-stage` 에는 `src/machdep/i386/pcb.c` 하나가 있습니다(SPARC 컴파일 줄에 없음).
- **이름 정의**: 바탕 run `m3p1005-cc` 278 객체 가운데 함수 24 개와 `_pcb_zone` 을 정의(SECT·COMMON)하는 객체는 없습니다. 미정의로 부르는 객체는 함수 18 개에 걸쳐 있고(`_thread_exception_return` 4 등), `_pcb_zone` 을 부르는 객체는 없습니다. 07 SPARC·common 글에서 그 이름을 낱말로 쓰는 파일은 넷(`init_main.c`·`kern_fork.c`·`mach_loader.c`·`machdep/sparc/thread.h`)이고, `thread.h` 의 것은 "pcb_synch 는 원본의 함수라 여기서 정의하지 않음" 이라는 주석입니다. `pcb.c` 는 `thread.h` 를 가져오지 않습니다(import 는 `sys/types.h` 하나).
- **바탕 run** `m3p1005-cc`: RUN 554·EXPECT 278, 마지막 `V1005__S4_046__fpu.o`, cmd 781f5e99, 주석 줄 1, DONE `m3p1005-cc 554`, FAILED 없음. `__bss` 가 비지 않은 객체 36.
- **스테이지** `m3p1005-stage`: 930, `replaced` 73·`added` 48, 사전 검사 6, manifest 345b3c2b, `test_stage` = `m3p1003-stage`. **관문** 86(plan 1005, 모두 참).
- **`stage_sparc.py`** 4,218 줄(3b7e82ed), 허용 계획 73(끝 1005).
  - 바뀔 옛 줄 다섯: 387(`SPARC_C` 끝 `'src/machdep/sparc/fpu.c': 1005}`), 2483(`ts`), 2484(`pre`), 4013(관문 사슬 끝), 4201(허용 계획).
  - 더할 자리: 머리 설명 §1005 문단(250–252 줄) 뒤, `FS1005` 끝(2081 줄) 뒤, `def cmd_cmd` 3867 줄 앞(`precheck_1005` 뒤).
  - 시험 `test_stage_sparc.py` 4,847 줄(a9a8cc35), 시험 96. `SPARC_C` 수 단정은 4789 줄 `<= 1005` 가 87 입니다.
- **문서**: PROVENANCE 1,385 행(4e098a08), MODIFICATIONS 920 줄(1c16bd4f), README 줄바꿈 60(86abb0a9; 46 번째 항목은 `--plan 1005` 문장으로 끝남), DECISIONS 351 줄(D347 이 마지막).
- **M4 장부** 528(OBJECT_MATCH 467·CBI 61; 기록 1005 5b232208). 회귀 `scratch/p1005/regress.py`(3697e336) ALL True 112.
- **COMMON 선례**: §1003 `fault_copy`(OBJECT_MATCH)는 COMMON `_master_cpu`(값 8) 를 가진 채 받아들였습니다(`m4_sparc_ccadopt.py` 58 줄 `COMMONS_WANT`). `_pcb_zone` 을 `extern` 으로 둘지 잠정 정의로 둘지는 링크 결과가 같아 바이트로 가리지 못합니다(§1007.2-3).
- **run ID**: `m4p1009-sparc-n01`·`m3p1009-cc`, 스테이지 `m4p1009-n01-stage`·`m3p1009-stage`(와 manifest)는 없습니다.
- **앞 검증기**(D246) verify1008 본문은 지금 **49/52** 입니다(`scratch/p1009/_verify1008-now.out`; BAD 는 "D346 last"·git·HEAD). 반영 뒤에는 "07 에 pcb.c 없음" 도 깨지므로 **48/52** 를 예측합니다.
- **예측 셈**(python; `_calc.out`):
  - 단위: 텍스트 [0xf009b9d8, 0xf009c0a8) 1,744 B·24 함수, `__data` [0xf0117ad8, 0xf0117b08) 48 B(덮음 46 B, 끝 0 둘은 덮지 않음).
  - 고지 탐침: 스테이지 931, RUN 2·EXPECT 1.
  - 반영 스테이지 931·`replaced` 73·`added` 49·사전 검사 3, 관문 87(새 `sparc1005`).
  - RUN 556·EXPECT 279(새 줄 자리 554–555), 새 열쇠 S4_047(pcb).
  - 장부 552 = OBJECT_MATCH 491(+24) + CBI 61.
  - 허용 계획 74, 시험 97(`SPARC_C` `<= 1009` 88), 회귀 113, PROVENANCE 1,386·MODIFICATIONS 921, README 줄바꿈 60.

### 1009.2 방법(§1005 의 고지 탐침과 반영 꼴, 단위 하나; 경로 이름 바꿈 없음)
1. **n01 글**(`scratch/p1009/make_n01.py` → `scratch/p1009/n01/pcb.c`; 단정 먼저, 쓰기 마지막):
   - `pcb.c` = 새 머리 주석 + p06 `head.c` 7–130 줄(MARK 줄 뺌) + `B.body`.
   - 머리 주석(80 열 이하): 이 프로젝트 저작(D024·D237·D345–D347), 원본 텍스트·`__data` 범위, 원본 바이트에서 씀(어느 참조 `pcb.c` 도 이 함수 순서가 아니므로 참조 글을 쓰지 않음), 형은 파일 안 가칭(`fpu.c` 와 같은 꼴), `blkclr`·`bzero` 는 원본에서 같은 주소라 이름을 바이트가 고르지 못함, `pcb_zone` 은 여기서 잠정 정의로 둠(외부 COMMON; 이 글의 선택이며, `extern` 과 같은 자리가 되는지는 링크가 정하고 이 계획은 링크하지 않음), `set_thread_state` 의 두 volatile cast(두 읽기를 volatile 로 하면 지연 칸이 원본과 같이 채워짐을 §1008 에서 봄; 원본의 volatile 자리는 정해지지 않음), 한 파일은 탐침한 꼴일 뿐 원래 나눔은 정해지지 않음, 파일·형·필드·매크로·변수 이름과 자리는 가칭.
   - 단정: 주석과 빈 줄을 빼면 p06 `pcb.c` 와 같음(`code()`), 머리 주석 뒤 줄들이 p06 의 해당 줄(MARK 줄을 뺀 것)과 바이트째 같음, ASCII, 줄 끝 공백 없음, MARK·"Plan 1007 probe" 없음, 머리 주석 줄 80 열 이하, `Copyright`·`APPLE_LICENSE`·`Sun Microsystems`·`SunOS`·`@(#)` 없음, volatile 줄 둘이 p06 과 같음.
   - 함수 몸·선언은 한 바이트도 바꾸지 않습니다.
2. **고지 탐침**(새 도구 `10_tools/reconstruction/m4_sparc_pcn.py`; pcbm 은 바꾸지 않고 그 순수 함수 `gates`·`want_places`·`data_check`·`judge`·`original_ok`·`spec` 를 단위 `pcb` 로 부름; `m4_sparc_fsn.py` 를 바탕으로 쓰고 차이는 `scratch/p1009/pcn-vs-fsn.diff` 로 남김):
   - `stage`: `m3p1005-stage` + `src/machdep/sparc/pcb.c`(`m4p1009-n01-stage`, 930 + 1 = 931). 스테이지 디렉터리와 `.manifest.json` 이 둘 다 없음을 먼저 단정합니다. 바탕 점검은 `pcbm.base_check()` 입니다.
   - `cmd`: 명령 둘과 EXPECT 하나. 얼린 `m4p1007-sparc-p06.cmd` 의 RUN 0–1 에서 컴파일 줄의 출력 낱말(`stage/P1007p06__B__pcb.o` → `stage/N1009n01__B__pcb.o`)만 바뀌고, `-M` 줄과 다른 낱말은 같음을 단정합니다.
   - 실기 `scratch/p1009/runn01.sh`(`scratch/p1005/runn01.sh` 꼴; LOCK·gnfsd 검사, 지문 기준 `08_build/artifacts/m4p1007/p06-tools-post.txt`).
   - `compare` 두 번(바이트째 같아야 함). 판정: pcbm 판정 'supported'(관문 참, L1 OBJECT_MATCH, `data_check` 참), 코드 뷰(`m4_sparc_ckd.obj_view(...)[0]`)가 p06 탐침 객체와 같음, `-M`·컴파일 로그가 p06 로그와 바이트째 같음(경로가 같으므로 이름 바꿈 없음), stderr 빔, 상태 `['0', '0']`, COMMON 이 정확히 `[['_pcb_zone', 8]]` 이고 외부 기호(1009.4). 파일째 같음과 stab 차이는 기록만.
   - 기록 `09_validation/reconstruction/m4-sparc-pcn-1009-YYYYMMDD.json`. 조건이 하나라도 거짓이면 기록을 쓴 뒤 종료 1 로 멈추고 보고합니다(글을 되풀이로 고치지 않음).
   - 실패 처리(1009.4): 실기 스크립트가 실패(LOCK, 지문 다름, prepare·launch·wait 실패, FAILED, 상태 파일 없음, collect 실패)로 끝나면 비교를 돌리지 않고 run 디렉터리와 로그를 그대로 두고 멈춥니다. `compare` 는 거둔 run(`DONE`·`out/`)에만 돌리며, 이때 판정 거짓은 기록 JSON 을 쓴 뒤 종료 1 입니다.
3. **07 기록**(`scratch/p1009/write1009.py`; 단정 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 `07_kernel/v183.34/sparc/src/machdep/sparc/pcb.c` = n01 바이트 그대로(모드 644).
   - PROVENANCE 한 행(7 칸, `authored`): 근거 칸 D024(원본 바이트에서 씀)·새 SPARC 전용 파일·D237·D345·D346·D347; 출처 `(none; written from the original bytes)`; 고지 칸 이 프로젝트 저작(D024, D027), 참조 함수 글 없음, 이름·자리 가칭; 바뀐 것 칸에 원본 범위, 함수 24 개 차례, volatile 두 cast 와 §1008, `blkclr`, `_pcb_zone`, §1007 p06·§1009 n01 판정, 파일 SHA; 기록 칸 기록 넷(§1007 탐침·§1008 진단·§1009 고지 탐침·§1009 반영)과 06 기록.
   - MODIFICATIONS 한 행(`| 2026-12-18 | `, `plan 1009 (D345, D346, D347)`).
   - 06 기록 `06_reconstruction/evidence/sparc-pcb.md`(새 파일): 원본 범위, 함수별로 바이트에서 찾은 형태(§1007.5 되풀이 p01–p06: `_pcb_synch` 선언 초기화와 비교 차례, `_set_thread_state` 의 이른 빠져나감과 volatile 두 읽기, `_thread_userstack` 의 임시 변수), §1008 덤프 사실(지연 칸 채우기 앞 차례는 원본과 같고 `.dbr` 에서 갈림)과 추정 표시, 자료 배치(글 둘, 외부 자료 정의 없음, COMMON 하나), 판정 기록 링크. 근거 차이 파일은 만들지 않습니다(참조 글 없음).
   - README: 46 번째 항목 끝에 한 문장(줄바꿈 60 그대로; 앞 토큰 70 개(§1005 의 67 + 그 셋)는 각 한 번 그대로, 새 경로 `sparc/src/machdep/sparc/pcb.c`·`--plan 1009` 각 한 번).
4. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯 [387, 2483, 2484, 4013, 4201]):
   - 머리 설명 §1009 문단, `SPARC_C` 한 항목(1009), 상수 `STAGE_1005`·`STAGE_1005_SHA`(345b3c2b…)·`PCB1009 = {경로: SHA}`, `precheck_1009`(`precheck_1005` 꼴, 1 × 3 = 3), 사슬 `ts`·`pre`(맨 앞), 관문 `(1005, STAGE_1005)`(87, 새 `sparc1005`, 조건 `PLAN >= 1009`), 허용 계획 1009.
   - 시험 `test_precheck_1009`(96 → 97; 그 안의 `SPARC_C` 수 단정은 `<= 1009` 가 88). 고치기 스크립트 `scratch/p1009/edit_stage1009.py` 는 difflib 로 바뀐 옛 줄을 단정합니다(`--dry` 먼저).
5. **스테이지** `m3p1009-stage` 예측 931·`replaced` 73·`added` 49·사전 검사 3. 돌리기 전에 `m3p1009-stage` 디렉터리와 `.manifest.json` 이 둘 다 없음을 밖에서 단정합니다. 바탕 `m3p1005-stage` 와 비교해 새 경로 하나만 더해져야 합니다. **관문** 87: `stage_sparc.py --plan 1009 gates 08_build/artifacts/m3p1009/gates`. 돌리기 전에 그 디렉터리와 G1 출력 `08_build/runs/tools/m3p1009-g1x-stage`·그 `.manifest.json`·`m3p1009-g1x.cmd` 가 없음을 단정합니다(`l2_rebuild.py` 154–156 줄이 있으면 멈춤; 1009.4).
6. **명령** `m3p1009-cc`: `m3p1005-cc` 줄(`V1005__` → `V1009__`, 출력 낱말만) 다음에 n01 탐침 명령 둘을 붙이고, 컴파일 줄의 출력만 `N1009n01__B__pcb.o` → `V1009__S4_047__pcb.o` 로 바꿉니다. 탐침 줄은 얼린 `m4p1009-sparc-n01.cmd` 와 같음을 먼저 단정합니다. RUN 556·EXPECT 279.
7. **실기** `scratch/p1009/run1009.sh`(`scratch/p1005/run1005.sh` 꼴; 바꿀 자리는 diff 로 확인, `scratch/p1009/run1009-vs-1005.diff`). 지문 기준 `08_build/artifacts/m4p1009/n01-tools-post.txt`.
8. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-pc-adopt-YYYYMMDD.json`; 새 도구 `m4_sparc_pcadopt.py` 는 `m4_sparc_fsadopt.py` 를 바탕으로, 차이는 `scratch/p1009/pcadopt-vs-fsadopt.diff`):
   - 278 객체가 `m3p1005-cc` 와 파일째 같고, 명령 0–553 의 상태·로그가 같아야 합니다.
   - 새 객체: 코드 뷰가 n01 탐침 객체와 같고 p06 탐침 객체와도 같음, `-M`·컴파일 로그가 n01 로그와 바이트째 같고 stderr 빔, 상태 `['0', '0']`, COMMON 이 정확히 `[['_pcb_zone', 8]]` 이고 외부 기호(§1003 `fault_copy` 꼴), pcbm 판정 'supported'(관문·L1 OBJECT_MATCH·`data_check`).
   - `__bss` 가 비지 않은 객체 집합이 바탕(36)과 같고 새 객체에는 `__bss` 가 없음을 `cohort_ok` 에 넣습니다(§1005 꼴).
   - 받아들임 열쇠: global·stage·gates·run·cohort·units·provenance·modifications·readme·decision·note, 모두 참이어야 합니다. `decision_ok` 는 D345·D346·D347 행이 각각 하나이고 D347 행이 사용자 답 "다음작업을 신중하게 진행합니다." 를 담음을 봅니다. 고정값: 기록 1005·1007·1008·n01, 탐침 객체 둘(p06·n01), 지문.
   - **M4 장부** 528 → 552(OBJECT_MATCH 491·CBI 61). 장부는 받아들임 열쇠가 모두 참일 때만 더합니다. 이름 없는 함수는 없습니다.
   - 판정이 거짓이면 두 새 도구(`pcn`·`pcadopt`)는 기록을 쓴 뒤 종료 1 로 끝납니다. 07 쓰기 스크립트는 n01 기록의 판정·단위 조건을 단정합니다.
9. **시험·회귀·검증**
   - **시험** `test_m4_sparc_pcn.py`·`test_m4_sparc_pcadopt.py`(음성 사례: 탐침 줄의 출력 이름 밖 낱말이 바뀜, `-M` 줄이 바뀜, COMMON 이 다르거나 없음, 받아들임 열쇠 하나 거짓, 장부 셈, README 문장의 토큰 수).
   - **회귀**: 112 + §1005 반영 비교 = 113. `scratch/p1005/regress.py` 를 `scratch/p1009/regress.py` 로 옮기고 새 일 `('m4_sparc_fsadopt.py', 'compare', 1005)`, 출력 `scratch/p1009/re%d.json`, 기준 `scratch/p1005/re%d.json`(925 의 따로 기준은 그대로). plan 1005 기록은 고지·반영 둘이므로 1005 의 기준은 반영 기록 `m4-sparc-fs-adopt-20261212.json` 으로 밝혀 둡니다. 도구 칸 차이는 `stage_sparc.py` 만 허용, `ALL True 113` 이 아니면 종료 1.
   - **독립 검증** `scratch/p1009/verify1009.py`: verify1008 의 Mach-O 읽기·재배치 평가를 옮기고 프로젝트 도구는 쓰지 않습니다. 반영 객체의 텍스트 재배치를 원본 자리에서 풀어 원본과 같음, `__data` 는 재배치 0 이고 46 B 가 원본 [0xf0117ad8, +46) 과 같으며 덮지 않는 원본 끝 2 B 가 0 임을 따로 봄, 외부 COMMON 은 `_pcb_zone`(값 8) 하나(1009.4), 07 글 = n01 글, 문서 행·06 기록·README 문장·스테이지·관문·명령·바탕 객체 278 파일째 같음·로그·기록·장부를 봅니다.
   - **앞 검증기**(D246) verify1008 본문 예측 **48/52**.

### 1009.3 하지 않는 것
- 링크·부팅·커밋은 하지 않습니다. `machdep/sparc/thread.h` 와 다른 07 파일은 바꾸지 않습니다.
- p06 의 함수 몸·선언은 한 바이트도 바꾸지 않습니다(바뀌는 것은 머리 주석과 MARK 줄뿐). v10·v11 꼴로 바꾸지 않습니다.
- 앞 기록·도구·검증기(`m4_sparc_pcbm.py`·`m4_sparc_pcd.py`·`m4_sparc_fsn.py`·`m4_sparc_fsadopt.py` 포함)는 바꾸지 않습니다.
- n01 이 p06 과 코드 뷰가 다르면 07 에 쓰지 않고 멈춥니다.
- 이웃 행(sparc-295 `mb_machdep` 쪽, sparc-304 이하 pmap)과 `_active_pcb`·`_active_threads`·`_active_stacks` 의 정의는 이 계획 밖입니다.
- SunOS·Linux 글은 보지 않습니다(D237·D055).

### 1009.4 codex 교차검토(gpt-6.2-sol, 읽기 전용, 1009.1–1009.3 코딩 전) 판정과 계획 고침
codex 가 인용한 파일:줄은 python 으로 뽑아 열었습니다(`scratch/p1009/_codex_cites.out`). 이번에는 제 쪽 잘못으로 확인된 것은 없습니다. codex 가 제 삽입 자리 하나를 틀렸다고 했으나 원문으로 반증했습니다(3 번).

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 1009.1 의 글·객체·로그·run 사실이 맞음 | 제 `facts1009.py` 출력 `_facts.out` A·B 절과 같음(SHA 셋, 줄·바이트, 객체 3aa0085b, 절·재배치, stab 379, 미정의 24, COMMON `_pcb_zone` 8, 로그 310/0 B, cmd 2cc06ea1, 스테이지 885ed085, 지문 999e6571) | ✅ 사실 |
| 2 | 바탕·문서·장부·회귀 수와 verify1008 49/52 → 48/52 | `_facts.out` E–L 절, `scratch/p1005/regress.out` 끝 줄 `ALL True 112`, `_verify1008-now.out` 끝 줄 `49/52`(BAD 셋) | ✅ 사실 |
| 3 | `FS1005` 은 2082 줄에서 닫히므로 상수는 2082 뒤에 넣을 것 | `stage_sparc.py` 2080–2082 열람: 사전은 **2081 줄**(`…09a7'}`)에서 닫히고 2082 줄은 `LIBC_DIR = …` | ❌ 기각: 계획의 "2081 줄 뒤" 가 맞음 |
| 4 | 같은 경로 단위로 §1005 꼴이 옮겨지고, pcbm 이 부를 함수를 모두 가짐(출력 열쇠는 `B`) | `m4_sparc_pcbm.py` 75(`spec`)·105–108(`rel`·`cand`·`out`)·142(`gates`)·203(`data_check`)·229(`want_places`)·234(`judge`)·285(`commands`)·297(`base_check`)·419(`original_ok`), 66–68(`UNITS['pcb'] = ('B', ['B'])`) 열람 | ✅ 사실 |
| 5 | 바꿀 자리를 1009.2 에 분명히(p04 → p06, `LOG_OLD`/`LOG_NEW` 뺌, COMMON, 열쇠 S4_047, TOK67 + NEW3, 문서 판정, `LEDGER_BEFORE` 528, `N_BSS` 36) | `m4_sparc_fsn.py`·`m4_sparc_fsadopt.py` 전문 열람(이 세션), `_facts.out` E 절(`__bss` 36), README 토큰 70 개 각 한 번(python) | ✅ 채택: 코딩 목록으로 씀(행동은 1009.2 와 같음) |
| 6 | 예측 셈과 S4_047 이 맞음 | `_calc.out`, `m3p1005-cc.cmd` 831–833 줄(S4_044·045·046) | ✅ 사실 |
| 7 | COMMON 을 외부 기호 값 8 로 요구하고, 잠정 정의를 이 글의 선택으로 적으며 `extern` 과 같다는 말은 링크에 맡길 것 | `_facts.out` B 절 정의 목록 `('_pcb_zone', 'COMMON', True)`(외부), `m4_sparc_ckd.py` 80 줄(코드 뷰가 기호 형·값을 담음), `m4_sparc_pcbm.py` 182·184 줄(COMMON 은 원본 이름이면 허용, 목록은 판정 밖) | ✅ 채택: 1009.2-1·2·8 고침 |
| 8 | 회귀의 1005 기준은 반영 기록으로 밝힐 것, 925·929 예외 유지 | `scratch/p1005/regress.py` 107–121 줄(925·929 예외, `ref_p` 없으면 기록이 하나일 때만 대체) | ✅ 사실(계획에 이미 적음; 예외 유지를 코딩 때 단정) |
| 9 | 관문 실행 줄과 G1 출력이 없음을 먼저 볼 것 | `stage_sparc.py` 3922–3945(`cmd_gates` 가 `m3p%d-g1x` 를 `l2_rebuild.py prepare` 로 만듦), `l2_rebuild.py` 152–156(있으면 `SystemExit`), `08_build/runs/tools/m3p1009-g1x*` 없음(ls) | ✅ 채택: 1009.2-5 고침 |
| 10 | 실패 처리와 독립 검증을 분명히(46 B 와 덮지 않는 2 B, 외부 COMMON) | `m4_sparc_fsn.py` `run_info` 가 `DONE` 을 그냥 열음(없으면 예외), `scratch/p1008/verify1008.py` 263–270 줄(COMMON `_pcb_zone` 8, `__data` 재배치 0·글 둘) | ✅ 채택: 1009.2-2·9 고침 |

### 1009.5 결과(2026-12-18; 반영 받아들임, 링크·부팅·커밋 없음)
- **고지 탐침 n01** (`scratch/p1009/make_n01.py` → `_n01.out`): `n01/pcb.c` 42aab3f0, 449 줄, 10,889 B, 머리 주석 22 줄(가장 긴 줄 74 칸); 단정(코드 = p06, 주석 뒤 줄 = p06 에서 MARK 줄만 뺀 것, ASCII, 끝 공백 없음, 저작권·SunOS·SCCS 글 없음, volatile 두 줄 = p06) 모두 통과. 새 도구 `m4_sparc_pcn.py`(1949d2d5; fsn 과의 차이 `scratch/p1009/pcn-vs-fsn.diff`)와 시험 6 개 OK. 스테이지 `m4p1009-n01-stage` 931(매니페스트 c3eee8c4), cmd `m4p1009-sparc-n01.cmd`(5585966f; p06 줄에서 컴파일 출력 이름만 바꿈). 실기 `runn01.sh`: 지문 = p06, 상태 0·0, 거둠. 비교 두 번 바이트째 같음: `supported_n01` 참, 전역 검사 여섯 참, OBJECT_MATCH, 코드 뷰 = p06, 로그 = p06(`-M` 310 B), COMMON `[['_pcb_zone', 8]]` 외부, `__data` 46 B·덮지 않는 원본 2 B 는 0; 파일은 p06 과 다름(stab 279 개, 줄 번호). 기록 `09_validation/reconstruction/m4-sparc-pcn-1009-20261218.json`(a7c83be8).
- **07 쓰기** (`write1009.py` → `_write.out`): 새 SPARC 덮어쓰기 `07_kernel/v183.34/sparc/src/machdep/sparc/pcb.c`(= n01 글, 644), PROVENANCE 1,386 줄(authored 한 줄), MODIFICATIONS 921 줄, README 46 번 항목 끝에 한 문장(줄바꿈 60 그대로), 증거 노트 `06_reconstruction/evidence/sparc-pcb.md`(843923dc). 백업 `scratch/p1009/*.before1009`.
- **stage_sparc.py** (`edit_stage1009.py`, `--dry` 뒤 적용): 3b7e82ed 4,218 줄 → 1af4ba2b 4,242 줄(머리 문단, `SPARC_C` 의 `pcb.c: 1009`, `STAGE_1005`·`STAGE_1005_SHA`·`PCB1009`, `precheck_1009`, `ts`/`pre` 사슬, 관문 `(1005, STAGE_1005)`, 허용 계획 1009); 시험 파일 a9a8cc35 → c8b20a3a(4,920 줄, `test_precheck_1009`), 시험 97 개 OK. 스테이지 `m3p1009-stage` 931·replaced 73·added 49·사전 검사 3/3(매니페스트 3229f6c6; m3p1005-stage 에 새 경로 하나만 더함). 관문 `08_build/artifacts/m3p1009/gates`(돌리기 전 g1x 출력 셋 없음 확인): 87 개 모두 참, 새 것 `sparc1005` 하나(gates.json 62c0ac6e).
- **전체 재컴파일** `m3p1009-cc`(cmd fbefdaef: 556 RUN / 279 EXPECT; `run1009.sh`): 지문 = n01, 상태 556 개 모두 0, post = pre. 새 도구 `m4_sparc_pcadopt.py`(15c5ed9c; fsadopt 와의 차이 `scratch/p1009/pcadopt-vs-fsadopt.diff`)와 시험 10 개 OK. 비교 두 번 바이트째 같음(`pa1.json` = `pa2.json`): 받아들임 열쇠 11 개 모두 참, `accepted` 참; 278 객체가 m3p1005-cc 와 파일째 같고 로그 0–553 같음, `__bss` 있는 객체 36 = 36; 새 객체 `V1009__S4_047__pcb.o` 는 OBJECT_MATCH, 코드 뷰 = n01 = p06, n01 객체와 파일째 같음, COMMON `_pcb_zone` 8 외부. **M4 장부 528 → 552**(OBJECT_MATCH 467 → 491, CBI 61). 기록 `09_validation/reconstruction/m4-sparc-pc-adopt-20261218.json`(7b00f287).
- **회귀** `scratch/p1009/regress.py`(§1005 회귀 + fs-adopt 비교, 1005 기준은 fs-adopt 기록으로 밝힘, 925·929 예외 유지): 113 개 모두 OK(`ALL True 113`, 종료 0; 도구 해시 차이는 `stage_sparc.py` 하나뿐; `regress.out`).
- **검증**: verify1008 48/52(BAD 넷 = D346 마지막 행, 07 에 pcb.c 없음, git, HEAD — 모두 §1009 뒤 예상한 것; `_verify1008-post.out`). 새 독립 검증 `scratch/p1009/verify1009.py`(프로젝트 도구 가져오지 않음; Mach-O 읽기·재배치 풀이는 verify1008 것 그대로 복사): **51/51**(`_verify1009.out`). 첫 실행은 47/51 이었고(`_verify1009-first.out`) BAD 넷 모두 검증 글 쪽 잘못: §1009.5 를 아직 안 써서(차례 문제), 손으로 자른 기대 문자열 둘(stage_sparc 지운 줄 머리 하나가 29 자, verify1008 BAD 머리 넷), 그리고 "n01 과 p06 은 stab 만 다름" 을 verify1008 의 stab 묶음(이름·형·절·값)으로 잰 것 — 그 묶음에는 줄 번호(`n_desc`)가 없어 같게 나옴. python 으로 따로 재어 두 객체(12,296 B)의 다른 295 B 가 모두 stab 279 개의 `n_desc`(항목 안 6–7 바이트)임을 확인하고, 그 검사를 바이트 자리 검사로 바꿈; 앞 둘은 `startswith` 비교로 바꿈(고친 차이 `scratch/p1009/verify1009-fix.diff`, 첫 판 `verify1009.first.py`). 판정이 바뀐 사실은 없음.
- **제 실수(모두 쓰기 전 단정 또는 문법 검사 단계에서 잡음)**: (1) `runn01.sh` 를 만들 때 바꿈 횟수를 9·1 로 예측했으나 실제 11·2 → 단정에서 멈춤, 파일 안 씀; (2) collect 실패 분기의 바꿈이 없는 파일을 부르는 줄을 만들었음 → 바로 멈추는 줄로 고침(§1009.4 실패 처리 그대로); (3) `run1009.sh` 머리 주석이 일괄 바꿈으로 "278 m3p1009-cc objects" 가 됨 → m3p1005-cc 로 고침(주석만); (4) `edit_stage1009.py` 의 시험 줄 수 예측이 빈 줄 하나를 빠뜨림(72 → 73) → 단정에서 멈춤, §1005 시험 길이를 python 으로 세어 고침. (5) §1009.5 를 붙이는 스크립트가 `V1009` 개수를 1 로 단정했으나 초안에 `V1009__S4_047__pcb.o` 도 있어 2 → 단정에서 멈춤, 계획 안 바뀜; 자리 표시를 `: V1009.` 로 좁혀 다시 씀. (6) 위 verify1009 첫 실행의 검증 글 잘못.
- 하지 않은 것: 링크·부팅·커밋, `thread.h` 변경, p06 본문 변경, v10/v11 꼴 사용, 이전 도구·기록 변경 — 모두 하지 않음. 파일 나눔·volatile 자리·이름은 계속 가칭.
