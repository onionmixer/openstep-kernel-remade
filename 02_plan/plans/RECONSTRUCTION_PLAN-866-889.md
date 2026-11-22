# 커널 소스 복원 작업계획 — 보관 §866–889

`02_plan/RECONSTRUCTION_PLAN.md` 의 §866–889(SPARC M5 셋째 묶음: `tcp_input`·`init_main`·`kern_clock`·`vfs_dnlc`·`vm_resident`·`kern_prot`(§877–878)·`xdr_mbuf`·`mach_clock`·`kern_proc`·`vm_kern`·`kern_exec`, `ip_output` 첫 탐침)를 절 번호·내용 그대로 옮긴 보관본입니다(2026-11-16, D026 방식, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 본문은 `---` 아래부터입니다.

---

## 866. M5-SPARC-49 — `tcp_input` 의 TCP 머리 필드 변환이 SPARC 원본에서는 자기 대입(NeXTMach 꼴)임을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만)

### 866.1 사실(python·열람; `scratch/p866/survey.py`·`insn_align.py`·`facts1.py`·`facts2.py`, 출력 `_survey.out`·`_facts1.out`·`_facts2.out`)
- **고른 까닭**: 남은 22 객체 중 m68k 덮어쓰기가 있는 열 개를 훑었습니다(`_survey.out`). `kern_exec` 는 m68k 전용 변경, `ip_output` 은 흩어진 차이, `kern_proc`·`mach_clock` 은 `__bss` 가 있고 차이가 큽니다. `tcp_input` 은 차이가 한 함수의 한 묶음뿐이라 가장 좁습니다.
- **소스**: SPARC 는 07 본 파일 `07_kernel/src/bsd/netinet/tcp_input.c`(1,509 줄, SHA `85a1c68a…`; PROVENANCE 1012 행 `net2+nextmach`)를 컴파일합니다. 공통·SPARC 덮어쓰기는 없고, m68k 덮어쓰기(계획 463)는 SPARC 에 쓰이지 않습니다. `m3p865-stage` 의 파일은 07 본 파일과 같습니다.
- **지금 SPARC 객체** `V815__`·`V832__L2_306__tcp_input.o`(같은 SHA `ebede23c…`; 의존 56 개가 `m3p832-stage`·`m3p865-stage` 에서 같음): `__text` 7,400 B · `__data` 26 B. L1 `NOT_MATCH`(사유 `__TEXT,__text: unverified`; `__DATA,__data` 는 기호로 0xf010c8a8).
- **원본**: M2 후보 `sparc-098` [0xf0034c78, 0xf0036980) = 7,432 B(`exact` 1). 함수 여섯 개의 이름·차례가 객체와 같습니다.
- **함수별**(`func_report`, 함수마다 원본 주소에 둔 L1): `_tcp_reass`·`_tcp_dooptions`·`_tcp_pulloutofband`·`_tcp_xmit_timer`·`_tcp_mss` 다섯은 크기와 바이트가 같고(`same`, 차이 0), `_tcp_input` 만 5,764 대 5,796 B(−32)입니다.
- **명령 모양 정렬**(`difflib`, `autojunk=False`): `_tcp_input` 의 실제 차이는 원본 0xf00350dc 의 8 명령(32 B) 하나뿐입니다. 나머지 둘(원본 0xf0035bac·0xf00363b8, 객체 `__text`+0xf14·+0x1720 의 8 낱말)은 점프 표입니다. 객체 낱말은 0 이 아니라 지역 텍스트 오프셋(0xf34… · 0x1740…)이고 낱말마다 VANILLA 재배치가 있습니다. 정렬 도구가 피연산자를 버려 `op0_0` 으로 보일 뿐입니다(같음을 뜻하지 않음; 판정은 L1 전체 비교로 합니다).
- **원본 8 명령**(낱말을 직접 읽음): `ldub [%l2+33],%l5`(= `tiflags = ti->ti_flags`) 바로 뒤에 `ld [%l2+24],%o0`·`ld [%l2+28],%o1`·`lduh [%l2+34],%o2`·`st %o0,[%l2+24]`·`st %o1,[%l2+28]`·`lduh [%l2+38],%o0`·`sth %o2,[%l2+34]`·`sth %o0,[%l2+38]` 이 있고, 그 뒤가 `findpcb` 의 `sethi` 입니다. `struct tcpiphdr` 에서 24·28·34·38 은 `ti_seq`·`ti_ack`·`ti_win`·`ti_urp` 입니다(같은 값을 다시 저장).
- **07 의 자리**: 299–301 행 주석, 302–305 행 `NTOHL(ti->ti_seq);`·`NTOHL(ti->ti_ack);`·`NTOHS(ti->ti_win);`·`NTOHS(ti->ti_urp);`(net2 꼴). 스테이징 `bsd/sparc/endian.h`(SDK) 57 행 `BYTE_ORDER BIG_ENDIAN`, 71–80 행 빅엔디언 가지에서 `ntohl(x)`·`ntohs(x)`·`NTOHL(x)`·`NTOHS(x)`·`HTONS(x)` 는 모두 `(x)` 라 302–305 행은 코드를 만들지 않습니다.
- **NeXTMach** `mk-108.1/netinet/tcp_input.c`(SHA `315cdd33…`) 281–284 행: `ti->ti_seq = ntohl(ti->ti_seq);`·`ti->ti_ack = ntohl(ti->ti_ack);`·`ti->ti_win = ntohs(ti->ti_win);`·`ti->ti_urp = ntohs(ti->ti_urp);`. SPARC 에서는 값이 그대로인 자기 대입이라 위 8 명령 꼴(읽고 다시 저장)이 될 것으로 봅니다.
- **m68k 와 다른 점**: m68k 계획 463 은 302–305 행을 그대로 두고 맞았고(자기 대입 없음), 261 행 `ti_len` 의 두 번째 저장(NeXTMach 229 행)과 `tcp_mss` 의 `MIN` 꼴만 바꿨습니다. SPARC 는 `_tcp_mss` 가 이미 같고, `ti_len` 자리에서 원본에 추가 저장이 없습니다(정렬 차이 0). 그래서 SPARC 에는 302–305 행만 바꿉니다.
- **기호**(대조, python): SECT 8(텍스트 6 모두 외부 + 데이터 외부 2: `_tcprexmtthresh` 0·`_tcp_last_inpcb` 4), 지역 데이터 없음, COMMON 25, UNDF 38, 이름 중복 없음.
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:132`(`-c`; 133 행은 `-M`). 대조 stderr `m3p815-cc/out/_log/130.err` 는 470 B 로, `tcp_reass` 의 경고 넷(179·186·186·203 행, `remque`·`insque` 인자 형)이고 `m3p832-cc` 의 같은 파일과 바이트째 같습니다. 바꾸는 자리(302 행 이후)가 경고 줄보다 뒤라 경고의 줄 번호는 바뀌지 않아야 합니다.
- **집계**(python, §865 까지): 174/23/2, 남은 22. `V815__L2_306__tcp_input.o` 는 NOT_MATCH, CBI·L1_RESOLVED 에 없음. LOCK 없음.

### 866.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_tcpin.py`; §864 의 짜임; 07 변경 없음)
1. **변형**(실행 전 고정, 하나): `s01` = 07 본 파일의 302–305 행을 m68k 계획 463 의 표지 꼴로 감쌉니다(앵커 다섯 줄 단정, 끼운 줄 7, 1,516 줄).
   ```
   #if	sparc	/* plan 866 (SPARC) begin: host-format conversion as assignments (as NeXTMach mk-108.1/netinet/tcp_input.c:281-284) */
   	ti->ti_seq = ntohl(ti->ti_seq);
   	ti->ti_ack = ntohl(ti->ti_ack);
   	ti->ti_win = ntohs(ti->ti_win);
   	ti->ti_urp = ntohs(ti->ti_urp);
   #else	/* plan 866 (SPARC) end */
   	NTOHL(ti->ti_seq);   … 302–305 행 그대로 …
   #endif	/* plan 866 (SPARC) */
   ```
   표지 줄 셋 밖에는 `plan 866` 글자가 없음을 단정합니다(반영 때 번호 되돌리기 검사용, §865 의 교훈).
2. **스테이지** `08_build/runs/tools/m5p866-stage` = `m3p865-stage` 사본 + `tcp_input.c` 한 파일만(단정, 매니페스트).
3. **run** `m5p866-sparc-1`: `m3p815-cc.cmd:132` 에서 `-o` 만 `stage/P866__L2_306__tcp_input.o`. 지문 앞뒤(§865 지문과 같아야 함), LOCK, `collect`.
4. **판정**(미리 정함):
   - 관문: run 무결성(`DONE`, `FAILED` 없음, 입력·도구 목록, 스테이지, `-o` 만 다른 명령, `output.manifest`), 종료 0, stderr 가 대조 `130.err` 와 바이트째 같음(470 B), `tools.actual` 이 `m3p832-cc` 와 같음, 대조 객체·이미지 SHA.
   - 기호 관문(대조와 이름으로): 텍스트 6(이름·결합), 외부 데이터 둘(이름·오프셋), 지역 데이터 0, COMMON 25(이름·크기), 미정의 = 대조 38 과 이름·결합까지 같음(§864 관문은 이름만 비교하므로 결합을 더함), 절은 `__text`·`__data` 둘, 이름 중복 없음.
   - 지지: `compare()`(배치는 기호로, `placements` 를 직접 씀)가 사유 없는 OBJECT_MATCH, `__text` 7,432 B 가 0xf0034c78, `__data` 26 B 가 0xf010c8a8, 함수별 크기가 원본과 같음(`_tcp_input` 5,796).
   - 지지 안 되면 함수별 바이트·참조 차이와 정렬 결과를 남기고, 다음 변형은 결과를 보고 다시 계획합니다.
5. **m68k·x86 은 컴파일하지 않습니다.** 07 반영 꼴은 사용자 결정입니다. 탐침이 지지돼도 반영·집계는 바꾸지 않습니다.
6. **기록** `09_validation/reconstruction/m5-sparc-tcpin-20261115.json`(전체 해시·지문·명령·배치·함수 진단, 한계). 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험(`test_m5_sparc_tcpin.py`): 편집 자리·줄 수, `#if sparc` 줄부터 `#else` 줄까지(SPARC 가지와 표지)와 `#endif` 줄을 떼면 07 본 파일, 앵커 변조·이동 거부, 구간 밖 줄 불변, `plan 866` 이 표지 줄 셋에만 있음, 기호 관문 거부(텍스트 결합 바뀜·중복, 데이터 오프셋, COMMON 크기, 새 미정의, **미정의 기호의 결합 바뀜**).
   - 독립 검증 `scratch/p866/verify866.py`(프로젝트 도구를 들이지 않음; 재집계 없음, 시간에 안정적인 검사만): 스테이지 글 직접 구성, NeXTMach 281–284 행 글, 명령 줄, stderr, 지문, 재배치 값을 대상까지 풀어 `__text`(0xf0034c78)·`__data`(0xf010c8a8) 전체가 원본과 같음(마지막 부분 낱말은 낱말 전체를 읽기 전에 먼저 절 안 바이트만 비교; 외부 WDISP30 은 `절 주소 + 자리 + 4·변위` 로 더할 값을 구해 0 임을 단정하고 버리지 않음), 원본 0xf00350dc 의 8 낱말이 객체의 같은 자리에 있음.

### 866.3 하지 않는 것
- 07 변경, SDK `endian.h` 등 머리 변경, 261 행 `ti_len`·`tcp_mss` 변경(SPARC 에서 이미 같음), 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 이전 기록·run 변경, 커밋

### 866.4 한계(미리 적음)
- 바이트가 같아도 원본 소스 표기가 증명되지는 않습니다. 같은 코드는 원본 빌드의 `NTOHL`·`NTOHS` 가 대입 꼴로 정의된 머리에서도 나올 수 있습니다. `endian.h` 77–80 행에서 `NTOHL`·`NTOHS`·`HTONL`·`HTONS` 는 따로 정의되므로, 그 가설이 261 행 `HTONS` 의 대입을 뜻하지는 않습니다. 이번 계획은 머리를 바꾸지 않고(그 가설은 시험하지 않음) NeXTMach 의 소스 꼴을 씁니다. `s01` 은 261·1258 행의 매크로 전개를 바꾸지 않지만, `_tcp_input` 전체의 명령 배치·레지스터 배정은 컴파일해야 알 수 있으므로 판정은 절 전체 비교로 합니다.

### 866.5 codex 검토와 재검증(작업 `kaxuyyb6k`, 2026-11-15)
내 오류(먼저):
1. 초안 866.1 에 점프 표 두 곳의 객체 낱말이 '재배치 전 0' 이라고 적었습니다. 실제로는 지역 텍스트 오프셋(`__text`+0xf14: 0xf34·0xf3c…, +0x1720: 0x1740…)이고, 낱말마다 VANILLA 재배치가 있습니다. `insn_align.py` 가 피연산자를 버려 `op0_0` 으로 보였을 뿐입니다. 문장을 고쳤습니다.
2. 초안의 합성 시험 '표지 줄을 떼면 07 본 파일' 은 `#if … #else` 꼴에서는 성립하지 않습니다(SPARC 가지 넷이 남음). SPARC 가지와 표지를 떼는 것으로 고쳤습니다.
3. 초안 한계 문장의 '그 경우 261 행 `HTONS` 도 대입이 되어야' 는 지나쳤습니다(`endian.h` 77–80 행에서 따로 정의됨). 고쳤습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 점프 표 낱말은 0 이 아니라 지역 오프셋 + VANILLA 재배치 | python: `_tcp_input` 시작 0x2a4 + 0xc70 = 0xf14, + 0x147c = 0x1720 의 낱말 8 개씩 읽음(0xf34… · 0x1740…), 그 구간 재배치 `type 0`, 비산재, 비외부 | ✅ 내 오류 1 |
| 피연산자까지 비교하면 재배치 214 개가 풀리고 다른 차이 0 | 수를 다시 얻지 않음. 판정은 실제 컴파일 뒤 L1 전체 비교로 하므로 문서에 옮기지 않음 | ⏭️ |
| 표지 줄만 떼면 07 본 파일로 돌아가지 않음, 1,516 줄 | 설계 확인(`#else` 위 네 줄이 남음); 줄 수는 python(1,509 + 7) | ✅ 내 오류 2 |
| 미정의 관문이 이름만 봄(`m5_sparc_ufsvfsops.py:68,76`); `_in_cksum` 결합을 바꿔도 통과 | 그 줄을 열어 봄(66–78 행). python: 대조 기호에서 `_in_cksum` 만 비외부로 바꿔 `symbol_gate` → `ok True`(`GONE_UNDEF`·`LOCALS` 를 이 객체용으로 비움) | ✅ 결합 비교와 거부 시험 추가 |
| `verify864.py:179` 가 외부 WDISP30 의 더할 값을 버림; 대조는 모두 0 | `scratch/p864/verify864.py` 150–182 행을 열어 봄(외부면 `V = 0`). python: 대조의 외부 `type 5` 87 개 모두 `절 주소 + 자리 + 4·변위` = 0 | ✅ 0 단정을 검증기에 추가 |
| 부분 낱말 검사(`:159`)를 전체 낱말 읽기(`:156–158`) 앞으로 | 같은 줄을 열어 봄. 지금 차례는 거짓 통과를 만들지 않으나(절 밖 바이트를 비교에 쓰지 않음), 파일 끝이면 읽기 오류가 남. `__data` 26 B(python 26 % 4 = 2) | ⚖️ 차례를 바꿈(견고성) |
| `NTOHL`·`NTOHS` 와 `HTONS` 는 따로 정의(`endian.h:77–80`) | 스테이지 `bsd/sparc/endian.h` 76–80 행을 열어 봄 | ✅ 내 오류 3 |
| 머리 가설 변형(머리에서 `NTOHL`·`NTOHS` 만 재정의) 추가 | 머리 변경은 866.3 범위 밖. 바이트로는 두 가설을 가르지 못하므로 시험하지 않고 한계에 남김 | ❌ 채택 안 함(범위) |
| `s01` 은 261·1258 행 전개를 바꾸지 않으나 배치·레지스터는 컴파일해야 앎; 절 전체 비교 필요 | 07 261·1258 행과 `endian.h` 정의를 봄. 판정은 원래부터 L1 절 전체 | ✅ 한계 문장에 적음 |
| `sparc` 미리 정의: `specs-sparc:38`, `m0p792-abi1/out/_log/31.err:3` | `08_build/toolchains/real-cross-20261009/specs-sparc:38` 에 `-Dsparc`; `31.err` 3 행의 `/lib/sparc/cpp … -Dsparc`; `sparc/…/ufs_dir.c:94`·`ufs_inode.c:471` 의 `#if sparc` | ✅ |
| 경고 줄 179·186·186·203 이 편집보다 앞이라 stderr 바이트 관문이 맞음 | `130.err` 를 열어 봄; 편집은 302 행부터 | ✅ |
| 그 밖의 866.1 사실(해시·의존·배치·낱말·크기·기호·명령·집계)이 맞음 | 이 절의 내 python 출력(`_facts1.out`·`_facts2.out`, 낱말·오프셋 계산)으로 이미 확인 | ✅(내 검증) |

### 866.6 결과(2026-11-15; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-tcpin-20261115.json`)
내 오류(먼저):
1. 계획 단계의 오류 셋은 866.5 에 적었습니다.
2. 합성 시험을 처음 쓸 때 세 군데가 틀렸습니다(구현 전에 시험이 잡음).
   - 끼운 묶음은 11 줄인데 12 줄로 잘랐습니다.
   - 'NTOH 수 바뀜' 사례에서 한 줄에 매크로 둘을 넣었습니다. 줄 단위로 세므로 수가 바뀌지 않았습니다.
   - `#endif` 자리를 하나 틀렸습니다(310 → 311).
   도구는 바꾸지 않고 시험만 고쳤고, 시험은 4/4 입니다.
3. §865 의 HANDOFF '다음' 문장에 이미 풀린 `ufs_vfsops` 를 '바이트 차이 6' 에 남겼습니다. 바른 수는 바이트 차이 5 + 그 밖 17 = 22 입니다(python). 이번에 고쳤습니다.

- **스테이지** `m5p866-stage`: `m3p865-stage` 와 경로가 같고, 다른 파일은 `tcp_input.c` 하나입니다(1,516 줄; 302–305 행을 `#if sparc` 가지의 `#else` 아래에 둠).
- **도구**: 새 `m5_sparc_tcpin.py`(`stage`·`cmd`·`compare`; 순수 부분 `edit`·`unedit`·`symbol_gate`·`obj_symbols`·`manifest_entry`)와 `test_m5_sparc_tcpin` 4/4.
  - 시험이 다루는 것: 편집 앞뒤 줄 불변, `unedit` 왕복, 표지 줄만 떼면 돌아가지 않음, 앵커·자리·태그·`sparc`·NTOH 수 변조 거부, `unedit` 의 가지 변조·`#endif` 누락·표지 중복 거부.
  - 기호 관문 거부 열 가지: 미정의 결합 바뀜(866.5)을 포함합니다.
  - 공유 도구는 바꾸지 않았습니다.
- **run** `m5p866-sparc-1`: 명령은 `m3p815-cc.cmd:132` 에서 `-o` 만 바꾼 것입니다. 종료 0 이고 `output.manifest` 가 맞습니다. stderr 는 대조 `130.err` 와 바이트째 같습니다(470 B, 경고 넷의 줄 번호 그대로). 지문은 앞뒤가 같고 §865 와도 같습니다.
- **판정**(미리 정한 기준 모두 충족, `gates_ok`·`supported` 참):
  - 객체(`P866__…`)의 L1 은 **사유 없는 OBJECT_MATCH** 입니다. 배치는 `__TEXT,__text` 0xf0034c78·`__DATA,__data` 0xf010c8a8 이고, 절은 7,432·26 B 입니다.
  - 함수 크기 여섯이 원본과 같습니다(`_tcp_input` 5,796).
  - 기호 관문을 통과했습니다(텍스트 6, 외부 데이터 2, 지역 0, COMMON 25, 미정의 38 이 이름·결합까지 같음).
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다. 기록 파일도 그 출력과 같습니다.
  - 독립 검증 `scratch/p866/verify866.py`(프로젝트 도구를 들이지 않음; 재집계 없이 시간에 안정적인 검사만) 15 항목이 모두 통과했습니다.
    - 07 본 트리 불변, NeXTMach 281–284 행 글, 스테이지 글 직접 구성, SDK `endian.h` 정의, 명령·stderr·도구·매니페스트·지문을 확인했습니다.
    - 재배치 값을 풀어 `__text`·`__data` 전체가 원본과 같습니다. 부분 낱말을 먼저 비교하고, 외부 호출 87 개의 더할 값이 모두 0 입니다(866.5).
    - 0xf00350dc 의 8 낱말이 원본과 같고, 그 자리에는 재배치가 없습니다. 기호(미정의 결합 포함)와 원본 기호 주소도 확인했습니다.
  - 같은 검증기를 대조 객체(07 꼴)에 돌리면 15 가운데 4 항목이 실패합니다(검사가 차이를 잡음).
- **해석과 한계**: SPARC 183.34 의 `tcp_input` 은 TCP 머리 필드 넷을 자기 대입으로 변환합니다(NeXTMach `mk-108.1/netinet/tcp_input.c:281–284` 꼴). 07 의 net2 꼴 `NTOHL`/`NTOHS` 는 SDK SPARC 머리에서 코드를 만들지 않습니다.
  - m68k 와 달리 SPARC 에는 `ti_len` 두 번째 저장과 `tcp_mss` 의 `MIN` 꼴이 필요 없습니다(SPARC 원본과 이미 같음).
  - 같은 코드는 원본 빌드 머리의 대입 꼴 `NTOHL`/`NTOHS` 에서도 나올 수 있으며, 이 가설은 시험하지 않았습니다.
  - 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다. STABS 는 판정 밖입니다.
- **집계는 바뀌지 않습니다**(07 불변; 174 + 23 + 2, 남은 22). 반영하면 OBJECT_MATCH 175, 남은 21 이 됩니다. 07 반영 꼴은 사용자 결정입니다.

## 867. M5-SPARC-50 — D210: `tcp_input.c` 의 SPARC 꼴(§866 `s01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만)

### 867.1 사실(python·열람; `scratch/p867/_facts.out`)
- **D210**(사용자 확정): `07_kernel/v183.34/sparc/src/bsd/netinet/tcp_input.c` = 07 본 파일 + §866 `s01` 의 7 줄. 공통 덮어쓰기는 만들지 않습니다. m68k 는 계획 463 덮어쓰기를 그대로 쓰고, 07 본 트리는 바꾸지 않습니다. 같은 꼴(`#if sparc` / `#else` 07 줄 / `#endif`)의 선례는 §861 입니다.
- **07 본 파일** `07_kernel/src/bsd/netinet/tcp_input.c`(1,509 줄, SHA `85a1c68a…`; PROVENANCE 1012 행 `net2+nextmach`, Net/2 `tcp_input.c 7.25` + NeXTMach `f6bdb9c3…` `mk-108.1/netinet/tcp_input.c`, 고지는 파일 안).
- **m68k 덮어쓰기 행**(PROVENANCE 1093 행)도 `net2+nextmach` 이고, 셋째·넷째·다섯째 칸은 07 본 행과 같습니다. 이번 행은 이 꼴을 따릅니다.
- **SPARC 덮어쓰기 트리**: `src/bsd/netinet/` 은 아직 없습니다. `SPARC_C` 는 열세 파일이고, `stage_sparc.py` 의 마지막 계획은 865(관문 34)입니다.
- **§866 탐침**: 스테이지 `m5p866-stage`(1,516 줄, 표지 `plan 866 (SPARC)` 3 줄), 객체 `P866__L2_306__tcp_input.o`(`19e4c6fa…`)가 사유 없는 OBJECT_MATCH 이고, 배치는 0xf0034c78·0xf010c8a8 입니다.
- **python 모의**: `s01` 의 표지 번호만 867 로 한 글은 1,516 줄이고, 표지는 3 줄(302·307·312 행)입니다. 표지 밖에는 `plan 86` 글자가 없습니다. 번호를 866 으로 되돌리면 §866 스테이지 파일과 같습니다.
- **집계 기준**(python): `verdicts_now()` + §848·§850·§855·§857·§859·§861·§863·§865 `changed`; CBI = §825 + `miniMon` + `nfs_vnodeops`. `V815__L2_306__tcp_input.o` 는 NOT_MATCH 이고 CBI·L1_RESOLVED 에 없습니다. 174/23/2/22 → 반영 시 175/23/2/21.
- **링크**: 탐침 객체의 미정의 기호 38 개는 대조와 이름·결합까지 같아, 새 링크 의무가 생기지 않습니다.
- **고지**: NeXTMach 의 Berkeley 고지(`:8–19`, 7.15.1.2 짧은 꼴)는 07 본 파일·m68k 덮어쓰기에 글자 그대로 없습니다(`provided that this notice is preserved` grep 0). 07 36–40 행은 그것을 '위의 Berkeley 고지' 라고 가리키는데, 위에 있는 것은 Net/2 7.25 고지입니다. CMU 고지(44 행 부근)는 있습니다. 사용자 결정 D211: 머리는 07 꼴 그대로 두고 기록만 합니다.
- 기록 줄 수: PROVENANCE 1310, MODIFICATIONS 845, `v183.34/README.md` 60, DECISIONS 215(D210·D211 기록함). 관문 34.

### 867.2 방법
1. **07 파일**: `tcpin_build(main, 867)` 이 07 본 파일에서 직접 만듭니다(다른 덮어쓰기에 기대지 않음).
   - 감싸는 줄 세 줄은 §866 글과 같고, 번호만 다릅니다.
   - `#if\tsparc\t/* plan 867 (SPARC) begin: host-format conversion as assignments (as NeXTMach mk-108.1/netinet/tcp_input.c:281-284) */` + NeXTMach 네 줄 + `#else\t/* plan 867 (SPARC) end */` + 07 302–305 행 + `#endif\t/* plan 867 (SPARC) */`.
   - 단정: 앵커 다섯 줄, 1,509 → 1,516 줄, 표지 자리 302·307·312.
   - 차이 `06_reconstruction/evidence/sparc-tcp_input.diff`(`diff -u --label`).
   - `PROVENANCE.tsv` 1 행(1310 → 1311; 일곱 칸; m68k 덮어쓰기 행의 꼴):
     - `net2+nextmach`
     - Net/2·NeXTMach 출처는 07 본 행과 같고, 07 본 파일 경유 SHA·D013·D024·D210 을 더합니다.
     - `net2/sys/netinet/tcp_input.c; mk-108.1/netinet/tcp_input.c:22-46,210-211,365 (plan 368 (NeXTMach)), :281-284 (plan 867 (SPARC))`
     - 고지: 파일 안의 Net/2 Berkeley 고지·NeXTMach CMU 고지는 그대로 둡니다. NeXTMach 의 Berkeley 고지(`:8–19`, 7.15.1.2)는 글자 그대로는 파일에 없으며, 파일은 그것을 위의 Berkeley 고지로 가리킵니다(D211, `tcp_input` 세 파일 공통의 열린 항목). plan 867 네 줄은 NeXTMach `:281–284` 글이고, 새로 쓴 것은 감싸는 줄 셋뿐입니다(D024).
     - 편집 설명·근거·차이 파일·덮어쓰기 SHA
     - §866·§867 기록
   - `MODIFICATIONS.md` 1 행(845 → 846). `v183.34/README.md` 46 행의 `ufs_vfsops` 문장 뒤에 `tcp_input` 문장 하나를 더합니다(줄 수 60 그대로). HANDOFF·STATUS·`MULTIARCH_RECONSTRUCTION_STANDARD.md`·메모리를 고칩니다.
2. **`stage_sparc.py --plan 867`**:
   - `SPARC_C` 에 `'src/bsd/netinet/tcp_input.c': 867` 을 넣고, `STAGE_865` 를 둡니다.
   - `TI_*` 상수, `tcpin_build(main_text, n)`, `tcpin_restore(overlay, main)` 를 둡니다(build 결과와 바이트째 같으면 main 을 돌려줌).
   - `precheck_867`:
     - 비교 스테이지 `m3p865-stage` 와 경로가 같고, 다른 파일은 `tcp_input.c` 하나입니다.
     - 덮어쓰기 = `tcpin_build(07, 867)` 이고, 표지 자리 셋을 단정합니다.
     - 덮어쓰기의 번호만 866 으로 되돌린 글이 고정된 §866 스테이지 파일과 바이트째 같습니다.
     - 출처가 SPARC 덮어쓰기입니다.
   - 관문: 865 관문 34 개 + `sparc865`, 모두 35 개(`((865, STAGE_865),)` 를 `PLAN >= 867` 로). 선택 두 곳, 허용 목록, 머리 설명을 고칩니다. 스테이지는 `m3p867-stage` 입니다.
3. **run** `m3p867-cc`: `m3p815-cc.cmd:132` 에서 `-o` 만 `stage/V867__L2_306__tcp_input.o` 로 바꿉니다. 지문은 앞뒤를 뜨고(§866 지문과 같아야 함), LOCK 을 보고, `collect` 합니다.
4. **판정**(미리 정함; `m5_sparc_tcpin.py` 에 `adopt-cmd`·`adopt-compare`·`changes_867` 을 둡니다. 탐침 상수·동작은 그대로이고, 머리 설명의 '07 unchanged' 는 탐침 한정으로 고칩니다):
   - run 무결성(`output.manifest` 포함), 종료 0, stderr 가 §866 run 과 바이트째 같음(470 B), `tools.actual` 이 §866 run·`m3p832-cc` 와 같음.
   - 새 객체가 §866 객체와 파일째 같음(실제 컴파일로 판정).
   - L1(`compare()` 직접): 사유 없는 OBJECT_MATCH, 배치 0xf0034c78·0xf010c8a8.
   - 매니페스트(계획 867, 사전 검사 3 개 참, 출처), 관문 35 개(이름 집합 = §865 이름 + `sparc865`), PROVENANCE·MODIFICATIONS.
   - **재집계**(python): `verdicts_now()` + 여덟 `changed`(이전 값 단정, `apply_changes`), CBI 는 `cbi_now`. 174/23/2/22 → 175/23/2/21.
   - 기록 `09_validation/reconstruction/m5-sparc-tcpin-adopt-20261115.json`(소비한 기록·도구 해시와 한계). 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험:
     - `tcpin_restore` 는 다음을 거부해야 합니다: 줄 누락·중복, 표지 줄 셋 각각 변조, SPARC 가지 변조, 표지 옮김, 표지 없는 줄 변조, 추가 표지, 탐침 꼴, 감싸는 줄 글 변경, build 앵커 변조, 07 변경.
     - 번호를 되돌린 글 = 고정 탐침, `SPARC_C` 867 문턱.
     - 재집계: §865 변경을 빼면 결과가 다르고, 두 번 적용하면 거부됩니다.
     - `precheck_867` 음성 시험(임시 스테이지; §865 는 계획에 받아들이고도 이 시험을 두지 않았음): 출처가 SPARC 덮어쓰기가 아님, 경로 집합이 다름, 다른 파일도 다름, 스테이지 파일이 build 와 다름, 번호 되돌림이 고정 탐침과 다름(감싸는 줄 글 변경)을 각각 거부합니다.
     - `manifest_entry` 는 없는 경로에 `None`, 다른 SHA 를 그대로 돌려줍니다(반영 비교의 `output_manifest_ok` 가 거짓이 되는 입력).
   - 회귀(출력은 `scratch/p867/` 에만): §837…§865 `adopt-compare` 열셋(`probe3`·`uname`·`dsort`·`minimon`·`specvn`·`xdrmem`·`nfsvn`·`vfsbio`·`ufsvn`·`ufsdir`·`ufsinode`·`ufsalloc`·`ufsvfsops`; §865 는 §839 `uname` 을 빠뜨림), §854…§866 `compare` 일곱이 도구 SHA 칸 말고 같아야 합니다. 그보다 앞(§828–§834)은 범위 밖입니다.
   - 독립 검증 `scratch/p867/verify867.py`:
     - 프로젝트 도구를 들이지 않습니다. 재집계는 명시 기록 목록으로 하고, 기록 검사는 백업 앞부분 + 그 뒤 첫 행으로 합니다.
     - 덮어쓰기를 07 에서 직접 만들어 같고, 고정 §866 스테이지와는 표지 번호 세 줄만 다릅니다.
     - 차이 파일을 재생성해 같아야 합니다. 스테이지·명령 줄·stderr·지문·매니페스트를 확인합니다.
     - 객체 = §866 객체이고, 재배치 값을 풀어 원본과 같습니다(부분 낱말 먼저, 외부 더할 값 0).
     - 자체 재집계, 관문 35.
     - 가장 새 객체 목록(832 + 834…867 의 반영 run, 221)에서 키 중복·예상 밖 키가 없습니다.
     - `verify866` 은 '07 본 트리 불변' 만 보므로 그대로 통과하는지 봅니다.

### 867.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, 머리 변경, 이전 검증 기록·run·스테이지 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 867.4 codex 검토와 재검증(작업 `kgosrzc81`, 2026-11-15)
내 오류(먼저):
1. 초안에 '고지는 파일 안에 있습니다(… NeXTMach 부분의 CMU·Berkeley)' 라고 적었습니다. NeXTMach 의 Berkeley 고지 글은 파일에 없습니다. 사용자 결정 D211 에 따라 사실대로 적고 기록만 합니다.
2. 초안의 회귀 범위 '열둘' 은 §865 의 목록을 그대로 옮긴 것입니다. §865 는 §839 `uname` 을 빠뜨렸으므로 이번에는 열셋으로 합니다.
3. §865 는 사전 검사 음성 시험을 계획(865.4 ③)에 받아들이고도 구현하지 않았습니다(`10_tools/reconstruction/test_*.py` 에 `precheck` 0 줄). 초안에도 빠져 있었습니다. 이번에는 `precheck_867` 에 둡니다.
4. 초안은 표준 문서·메모리 갱신을 빠뜨렸습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| NeXTMach Berkeley 고지(`:8`)가 물려받은 Net/2 고지와 다름; PROVENANCE 고지 칸은 plan 368 만 다룸 | NeXTMach 1–20 행과 07 1–60 행을 열어 봄. `provided that this notice is preserved` 는 07·m68k 에서 grep 0. PROVENANCE 1012·1093 행 다섯째 칸을 python 으로 읽음 | ✅ 내 오류 1, 사용자 결정 D211 |
| `net2+nextmach` 분류는 맞음 | m68k 덮어쓰기 행(1093)이 같은 분류(python) | ✅ |
| 사전 검사 경계(출처·경로 집합·다른 파일·고정 탐침 불일치)와 run 매니페스트 음성 시험이 없음(865 가 `RECONSTRUCTION_PLAN.md:8632` 에서 받아들인 것) | 그 줄(865.4 ③)을 열어 봄. `grep -rn precheck 10_tools/reconstruction/test_*.py` 0 줄 | ✅ 내 오류 3 |
| 없는 출력 경로 시험은 `test_m5_sparc_ufsvfsops.py:84` 에 있음 | 그 파일 84 행 `test_manifest_entry` 를 열어 봄. `test_m5_sparc_tcpin.py` 에도 같은 시험이 이미 있음 | ✅(이미 있음) |
| `adopt-compare` 를 가진 §837–§865 도구는 열셋, §865 는 §839 를 빠뜨림 | `grep -l 'def cmd_adopt_compare'` 17 파일의 계획 번호를 python 으로 대응. §865 의 `re*.json` 17 개에 `re839` 가 없음 | ✅ 내 오류 2 |
| §865 는 표준 문서 400 행을 더함 | `scratch/p865/MULTIARCH_RECONSTRUCTION_STANDARD.md.before865` 와 지금 파일을 비교(§866 에서 본 diff) | ✅ 내 오류 4 |
| 수치 주장이 python 으로 맞음; `verify866` 15/15 | 867.1 의 내 python(`_facts.out`·모의)과 `verify866.out` | ✅(내 출력으로 확인) |

### 867.5 결과(2026-11-15; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-tcpin-adopt-20261115.json`)
내 오류(먼저):
1. 계획 단계의 오류 넷은 867.4 에 적었습니다.
2. 회귀를 처음 돌릴 때 §837 `m5_sparc_probe3.py` 를 `--plan 836` 없이 불러 종료 1 이 났습니다(도구 머리 설명 12 행이 `--plan 836` 을 요구함). 다시 불러 기록과 같음을 확인했습니다. 산출물은 바뀌지 않았습니다.

- **07 파일**:
  - `07_kernel/v183.34/sparc/src/bsd/netinet/tcp_input.c`(1,516 줄, SHA `d03649a8…`)는 `tcpin_build(07, 867)` 입니다. 표지 `plan 867 (SPARC)` 3 줄(302·307·312 행)과 NeXTMach 네 줄을 담고, 고정된 §866 스테이지 파일과는 표지 번호만 다릅니다.
  - 차이는 `06_reconstruction/evidence/sparc-tcp_input.diff`(20 줄)입니다.
  - 기록을 고쳤습니다.
    - `PROVENANCE.tsv` 1311 줄: `net2+nextmach`, 일곱 칸, NeXTMach `:281–284`, D211 고지 사실.
    - `MODIFICATIONS.md` 846 줄, `DECISIONS.md` D210·D211(215 줄).
    - `v183.34/README.md` 46 행에 `tcp_input` 문장을 더했습니다(60 줄 그대로).
  - 07 본 트리는 그대로이고(`git status` 0), 공통 덮어쓰기는 없으며, m68k 덮어쓰기도 그대로입니다. 머리의 고지는 07 본 파일과 같습니다(D211).
- **도구**:
  - `stage_sparc.py --plan 867`: `SPARC_C` 등록, `STAGE_865`·`TI_*`, `tcpin_build`·`tcpin_restore`·`precheck_867`, 관문 `sparc865`, 선택·허용 목록, 머리 설명을 고쳤습니다.
  - `m5_sparc_tcpin.py`: `adopt-cmd`·`adopt-compare`·`changes_867` 을 더하고, 머리 설명의 '07 unchanged' 를 탐침 한정으로 고쳤습니다.
  - 시험은 `test_stage_sparc` 20/20 입니다.
    - `tcpin_restore` 는 누락·중복·표지 셋 각각 변조·SPARC 가지 넷 각각 변조·`#else` 옮김·표지 없는 줄 변조·추가 표지·탐침 꼴·표지 글 변경·build 앵커 변조·07 변경을 거부합니다.
    - `precheck_867` 음성 시험은 출처·경로 집합·다른 파일·build 불일치·고정 탐침 불일치·탐침 꼴 여섯 가지입니다.
    - 그 밖에 867 문턱을 시험합니다.
  - `test_m5_sparc_tcpin` 5/5 입니다(§865 변경 빠짐·두 번, 매니페스트 다른 SHA). 그 밖의 SPARC 시험 24 개도 모두 통과했습니다.
- **스테이지·관문**: `m3p867-stage` 를 만들었습니다(파일 891, 사전 검사 3/3, `replaced` 37 → 38). 관문 35 개가 모두 참이고, 이름 집합은 §865 이름 + `sparc865` 입니다.
- **run** `m3p867-cc`: 명령은 `m3p815-cc.cmd:132` 에서 `-o` 만 바꾼 것입니다. 종료 0 이고 `output.manifest` 가 맞습니다. stderr 는 §866 run·대조와 바이트째 같습니다(470 B). 지문은 앞뒤가 같고 §866 과도 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`):
  - 새 객체 `V867__L2_306__tcp_input.o` 가 §866 객체와 파일째 같습니다(`19e4c6fa…`).
  - L1 은 사유 없는 OBJECT_MATCH 이고, 배치는 0xf0034c78·0xf010c8a8 입니다.
  - 매니페스트·출처·관문·PROVENANCE·MODIFICATIONS 가 맞습니다.
- **집계.** OBJECT_MATCH 174 → **175**(`tcp_input`) + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2 입니다. 남은 것은 **21** 입니다(바이트 차이 5 · 그 밖 16).
- **링크**: 미정의 기호 38 개는 대조와 이름·결합까지 같습니다. 가장 새 객체 목록(221 = `m3p832-cc` + 반영 run 15 개)에는 키 중복·예상 밖 키가 없고, `ufs_byte_order` 기호도 여전히 없습니다.
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 고친 도구로 회귀를 돌렸습니다(출력은 `scratch/p867/re*.json`). §837…§865 `adopt-compare` 열셋(§839 `uname` 포함)과 §854…§866 `compare` 일곱이 모두 도구 SHA 칸 말고 기록과 같습니다.
  - 독립 검증 `scratch/p867/verify867.py`(프로젝트 도구를 들이지 않음) 17 항목이 모두 통과했습니다.
    - 재집계는 변경 기록 17 개의 명시 목록으로 했습니다.
    - 기록 검사는 백업 앞부분 + 그 뒤 첫 행(DECISIONS 는 두 행)으로 했습니다.
  - `verify866` 15/15·`verify865` 16/16 도 그대로 통과합니다.
- **한계**:
  - 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다(대입 꼴 머리 가설은 시험 안 함).
  - NeXTMach Berkeley 고지 글이 `tcp_input` 세 파일에 없음은 열린 항목입니다(D211).
  - m68k·x86 은 컴파일하지 않았고, 그 스테이지가 그대로임을 관문으로 보였습니다.
  - 링크 판정은 가장 새 객체 목록 범위입니다.

## 868. M5-SPARC-51 — `init_main` 의 SPARC 꼴: `classHandler` 를 `main` 앞에 정의하고 `pfind(1)` 뒤에 `kmDisableAnimation()` 을 부름(SPARC 탐침; 코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만)

### 868.1 사실(python·열람; `scratch/p868/survey.py`·`facts1.py`·`facts2.py`, 출력 `_survey.out`·`_init_pairs.out`·`_facts1.out`·`_facts2.out`·`_facts3.out`)
- **고른 까닭**: 남은 21 객체 가운데 m68k 덮어쓰기를 지닌 아홉 중 여섯(`init_main`·`vm_kern`·`ip_output`·`vfs_dnlc`·`kern_clock`·`kern_exec`)을 함수별로 비교했습니다(`_survey.out`). 나머지 셋(`kern_exit`·`kern_proc`·`mach_clock`)은 §866 조사(`scratch/p866/_survey.out`)에서 `__text` fail 또는 `__bss`·큰 크기 차이로 뒤로 미뤘습니다.
  - `ip_output` 은 한 함수 안에 명령 모양 정렬 차이가 12 곳 흩어져 있습니다(`_ip_output_align.out`).
  - `vm_kern`·`vfs_dnlc`·`kern_exec` 는 여러 함수가 다르거나 원본에 이름 없는 함수가 있습니다. `kern_clock` 은 `_hardclock` 하나가 −56 B 다르며, 바이트 차이 315·참조 차이 33 입니다.
  - `init_main` 은 차이가 원인 셋(아래)으로 좁혀졌습니다.
- **소스**: SPARC 는 07 본 파일 `07_kernel/src/bsd/kern/init_main.c` 를 컴파일합니다.
  - 547 줄, SHA `5d36e3a2…`, PROVENANCE 592 행 `nextmach`, NeXTMach `mk-108.1/bsd/init_main.c`.
  - 공통·SPARC 덮어쓰기는 없습니다. m68k 덮어쓰기(계획 454)는 SPARC 에 쓰이지 않습니다.
  - `m3p867-stage` 의 파일은 07 본 파일과 같습니다.
- **지금 SPARC 객체** `V815__`·`V832__L2_171__init_main.o`(같은 SHA `c4ec6d99…`; 의존 114 개가 `m3p832-stage`·`m3p867-stage` 에서 같음): `__text` 1,988 B · `__data` 53 B. L1 `NOT_MATCH`(사유 `__TEXT,__text: unverified`; `__DATA,__data` 는 기호로 0xf010a7d0).
- **원본** `sparc-030` [0xf000915c, 0xf0009928) = 1,996 B(python). 함수 여덟 개는 다음 차례입니다: `_task_name` 56, 이름 없는 12 B, `_main` 1,232, `_init_task` 64, `_lightning_bolt` 108, `_bhinit` 56, `_binit` 364, `_cinit` 104.
- **객체의 함수 차례**는 `_task_name` 56, `_main` 1,224, `_init_task`·`_lightning_bolt`·`_bhinit`·`_binit`·`_cinit`(원본과 같은 크기), 지역 `_classHandler` 12(맨 끝)입니다. 합 1,988 B 이고, 원본보다 8 B 짧습니다(python).
- **원인 1(차례)**: 원본의 이름 없는 12 B 함수(0xf0009194)는 객체 `_classHandler` 와 세 낱말이 같습니다(`0x9de3bf98 0x81c7e008 0x91e82000`, 재배치 없음).
  - 07 에서는 이 함수를 544 행(파일 끝)에 정의합니다(계획 232; x86 원본에서는 0x10307c, 끝).
  - SPARC 는 `-O2`, x86 은 `-O3` 로 컴파일합니다(`m3p815-cc.cmd`·`m3p815-g1x.cmd` 의 `init_main.c` 줄).
  - 그래서 '원본 소스는 `classHandler` 를 `main` 앞에 정의했고, x86 은 `-O3` 의 함수 미룸으로 끝에 놓였다' 로 봅니다. 이것은 추정입니다. 미룸 동작은 이번 탐침의 SPARC `-O2` 결과로만 간접 확인합니다.
- **원인 2(`_main` +8 B)**:
  - 원본 `_main` 의 직접 호출 차례는 객체와 같고, `_pfind` 뒤에 `_kmDisableAnimation` 하나가 더 있습니다.
  - 원본 낱말: 0xf00095b4 `call _pfind`, 0xf00095b8 지연 슬롯 `st %g0,[%o1+0x4c]`, 0xf00095bc `sethi`, 0xf00095c0 `call _kmDisableAnimation`, 0xf00095c4 지연 슬롯 `init_proc` 저장(`st %o0,[%o1+…]`), 0xf00095c8 `call _ux_handler_init`, 0xf00095cc `nop`.
  - 객체는 `init_proc` 저장이 `call _ux_handler_init` 의 지연 슬롯에 있습니다. 차이는 2 낱말 = 8 B 입니다.
  - 07 407 행 `init_proc = pfind(1);` 바로 뒤에 `kmDisableAnimation();` 을 두는 꼴로 봅니다. NeXTMach `:425`·Darwin 0.1 `:603` 의 같은 자리에는 이 호출이 없으므로, 원본 바이트에서 쓰는 줄입니다(D024).
- **원인 3(`_main` 의 레지스터 배정)**: 07 292–295 행의 해시 지우기 루프(두 문장은 293·294 행)(계획 232 작성 꼴, 참조 소스에 없음)에서, 두 배열의 기준 레지스터가 원본과 맞바뀌어 있습니다(`_facts4.out`).
  - 객체: `%o4 = pgrphash`, `%o1 = posix_proc_hash`. 저장은 0x174 `st %g0,[%o2+%o4]`, 0x178 `st %g0,[%o2+%o1]` 입니다.
  - 원본: `%o1 = pgrphash`(0xf00092c4 `or %o1,0x3b0,%o1` → 0xf01347b0). 저장은 0xf00092dc `[%o2+%o1]`, 0xf00092e0 `[%o2+%o4]` 입니다.
  - 저장의 뜻과 차례(`pgrphash` 먼저)는 같고, 레지스터 배정만 다릅니다. 원인 1·2 의 편집만으로 바뀔지는 알 수 없습니다.
- **기호**(대조, python):
  - SECT 13: 텍스트 8(외부 7 + 지역 `_classHandler`) + 데이터 외부 5. COMMON 43, UNDF 78.
  - `_kmEnableAnimation` 은 이미 미정의 참조입니다. `_kmDisableAnimation` 은 원본 0xf00bcd38 에 있습니다.
  - `m3p832-cc` 객체 가운데 둘 중 어느 것도 정의하는 객체가 없습니다(km 드라이버 쪽, 아직 SPARC 객체 없음). 새 미정의 `_kmDisableAnimation` 은 `_kmEnableAnimation` 과 같은 성격의 링크 의무가 됩니다.
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:407`(`-c`; 408 행은 `-M`). 대조 stderr `m3p815-cc/out/_log/332.err` 는 0 B 입니다.
- **블록 안 선언**: 07 251 행 `static int classHandler();` 는 `main` 안의 블록 범위 선언입니다. ANSI C 에서는 함수에 `static` 을 쓸 수 없는 자리이지만, 지금 stderr 는 0 B 입니다. 정의를 앞으로 옮기면 경고가 생길 수 있으므로 변형 둘을 둡니다.
- **집계**(python, §867 까지): 175/23/2, 남은 21. `V815__L2_171__init_main.o` 는 NOT_MATCH 이고 CBI·L1_RESOLVED 에 없습니다. LOCK 은 없습니다.

### 868.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_initmain.py`; §866 의 짜임; 07 변경 없음)
1. **변형**(실행 전 고정, 둘; 표지 `plan 868 (SPARC)`):
   - `r01`:
     - (a) 226 행(`task_name` 뒤의 빈 줄) 뒤에 `#if\tsparc\t/* plan 868 (SPARC): classHandler defined before main (SPARC original order) */` + `static int` / `classHandler()` / `{` / `\treturn (0);` / `}` + `#endif\t/* plan 868 (SPARC) */` 를 넣습니다(빈 줄은 더하지 않음; 구현 중 실행 전에 고침).
     - (b) 407 행 뒤에 `#if\tsparc\t/* plan 868 (SPARC): original _main calls _kmDisableAnimation after _pfind (D024) */` / `\tkmDisableAnimation();` / `#endif\t/* plan 868 (SPARC) */` 를 넣습니다.
     - (c) 539–547 행(주석과 끝의 정의)을 `#ifndef\tsparc\t/* plan 868 (SPARC): defined before main */` … `#endif\t/* plan 868 (SPARC) */` 로 감쌉니다.
   - `r02` = `r01` + 251 행(블록 안 선언)을 `#ifndef\tsparc` / `#endif` 로 감쌉니다.
   - `r03` = `r01` + 293·294 행 두 문장의 차례를 `#if sparc` 가지에서 바꿉니다(`posix_proc_hash[i] = 0;` 먼저).
   - `r04` = `r02` + `r03` 의 루프 변경.
   - 원인 3 의 루프 꼴(`r03`·`r04`)은 원본에서 저장 차례가 같으므로 맞지 않을 수도 있습니다. 그 경우 다음 변형은 결과를 보고 다시 계획합니다.
   - 앵커(217·225·226·251·292–295·407·539–547 행의 글)와 줄 수(python: `r01` 559, `r02` 561, `r03` 564, `r04` 566)를 단정합니다. 표지 줄 밖에는 `plan 868` 글자가 없음도 단정합니다.
2. **스테이지** `m5p868-stage-r01`…`-r04` = `m3p867-stage` 사본 + `init_main.c` 한 파일만(단정, 매니페스트).
3. **run** 변형마다 하나(`kr_run prepare` 는 run 하나에 스테이지 하나): `m5p868-sparc-r01`…`-r04`. 명령은 `m3p815-cc.cmd:407` 에서 `-o` 만 `stage/P868rNN__L2_171__init_main.o` 로 바꿉니다. 지문은 앞뒤를 뜨고(§867 지문과 같아야 함), LOCK 을 보고, `collect` 합니다.
4. **판정**(미리 정함, 변형마다):
   - 관문:
     - run 무결성, 종료 0, `output.manifest` 를 봅니다.
     - stderr 0 B(대조와 같음), `tools.actual` 이 `m3p832-cc` 와 같음, 대조 객체·이미지 SHA.
   - 기호 관문(대조와 이름으로):
     - 텍스트 8(이름·결합; `_classHandler` 는 지역), 외부 데이터 5(이름·오프셋), 지역 데이터 0, COMMON 43(이름·크기).
     - 미정의 = 대조 78 + `_kmDisableAnimation`(79; 이름·결합), 절은 `__text`·`__data` 둘, 이름 중복 없음.
   - 지지:
     - `compare()` 가 사유 없는 OBJECT_MATCH 이고, `__text` 1,996 B 가 0xf000915c, `__data` 53 B 가 0xf010a7d0 입니다.
     - 함수 차례·크기가 원본과 같습니다(`_task_name` 56, `_classHandler` 12, `_main` 1,232, 나머지 다섯).
   - 고르기:
     - 지지되는 변형이 하나면 그 꼴입니다.
     - 여럿이 지지되면 그 객체들이 파일째 같은지 적고, 줄이 가장 적은 꼴을 권하되 반영 꼴과 함께 사용자에게 묻습니다.
     - 하나도 없으면 변형마다 함수별 차이와 정렬을 남기고 다시 계획합니다.
5. **m68k·x86 은 컴파일하지 않습니다.** 07 반영 꼴은 사용자 결정입니다. 탐침이 지지돼도 반영·집계는 바꾸지 않습니다.
6. **기록** `09_validation/reconstruction/m5-sparc-initmain-20261115.json`(전체 해시·지문·명령·배치·함수 진단, 한계). 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험(`test_m5_sparc_initmain.py`):
     - 편집 자리·줄 수를 봅니다. `unedit`(SPARC 가지와 표지를 떼고 `#ifndef` 묶음을 풂)이 07 본 파일로 돌아가야 합니다.
     - 앵커 변조·이동, 태그 위치, `sparc`·`plan 868` 이 이미 있음을 거부합니다.
     - 기호 관문 거부: 텍스트 결합 바뀜·중복, 데이터 오프셋, COMMON 크기, `_kmDisableAnimation` 빠짐, 그 밖의 새 미정의, 미정의 결합 바뀜.
     - `manifest_entry` 를 봅니다.
   - 독립 검증 `scratch/p868/verify868.py`(프로젝트 도구를 들이지 않음; 재집계 없음, 시간에 안정적인 검사만):
     - 스테이지 글을 직접 구성합니다. 명령 줄·stderr·지문을 봅니다.
     - 재배치 값을 대상까지 풀어 `__text`·`__data` 전체가 원본과 같아야 합니다. 부분 낱말을 먼저 비교합니다. 외부 호출(WDISP30)만 더할 값 0 을 단정하고, 외부 HI22/LO10 의 더할 값(대조에 `_active_u` +4·`_bfreelist` +0x88 이 있음)은 그대로 더합니다.
     - 검증기 자체 시험: 0 이 아닌 데이터 더할 값을 버리면 실패함을 보입니다.
     - 원본 0xf0009194 의 12 B 와 0xf00095c0 의 `call _kmDisableAnimation` 을 확인합니다.
     - 원본 기호표에 `_kmDisableAnimation` 이 있음을 확인합니다.

### 868.3 하지 않는 것
- 07 변경, 머리 변경, x86 `-O3` 미룸의 직접 시험(x86 컴파일), 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 이전 기록·run 변경, 커밋

### 868.4 한계(미리 적음)
- 바이트가 같아도 원본 소스 표기가 증명되지는 않습니다. `classHandler` 의 정의 자리는 함수 차례에서, `kmDisableAnimation()` 은 호출 낱말에서 추정합니다. 원본에서 이 호출이 `#if` 아래였는지는 알 수 없습니다.
- 새 미정의 `_kmDisableAnimation` 의 정의 객체는 아직 SPARC 에 없습니다(링크 의무).
- 선언 없이 부르면 `kmDisableAnimation` 은 암묵 `int` 함수입니다(정의는 `void`, `07_kernel/src/bsd/dev/i386/kmDevice.m:581`). 반환값을 버리므로 복사 명령은 생기지 않을 것으로 보지만, 배치는 컴파일로만 판정합니다. 07 의 `kmEnableAnimation()` 도 같은 꼴(선언 없음)입니다.

### 868.5 codex 검토와 재검증(작업 `kcvpf5wvq`, 2026-11-15)
내 오류(먼저):
1. 초안은 `init_main` 의 차이를 '원인 둘' 이라고 했습니다. `_main` 의 해시 지우기 루프에 레지스터 배정 차이가 하나 더 있습니다(원인 3). 변형 `r03`·`r04` 를 더했습니다.
2. 초안은 '아홉을 함수별로 비교' 라고 했지만, `survey.py` 가 본 것은 여섯입니다. `kern_clock` 을 '여러 함수가 다르거나 이름 없는 함수' 로 묶은 것도 틀렸습니다(`_hardclock` 하나). `ip_output` 의 '12 곳' 은 출력을 남기지 않고 적었으므로, 이번에 `_ip_output_align.out` 으로 남겼습니다.
3. 원본 호출 낱말의 설명에서 `_pfind` 의 지연 슬롯(0xf00095b8 `st %g0,[%o1+0x4c]`)을 빠뜨렸습니다.
4. 검증기 계획의 '외부 더할 값은 0 으로 단정' 이 무조건으로 읽혔습니다. 대조에는 0 이 아닌 외부 HI22/LO10 더할 값이 있으므로, 0 단정은 외부 호출에만 둡니다.
5. 계획 초안의 루프 줄 번호를 처음에 '291–294' 로 적었습니다(바르게는 292–295, 문장은 293·294 행).

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| `_main` 의 해시 지우기 루프(07:292)에서 기준 레지스터가 맞바뀜: 대조 0x174/0x178 `c022800c`/`c0228009`, 원본 0xf00092dc/e0 `c0228009`/`c022800c`; `%o1`/`%o4` 를 채우는 재배치도 맞바뀜 | python 으로 객체 0x140–0x180 과 원본 같은 자리를 낱말·`rd`·재배치 이름으로 나란히 읽음(`_facts4.out`). 객체 `%o4 = _pgrphash`·`%o1 = _posix_proc_hash`, 원본 0xf00092c4 `or %o1,0x3b0,%o1` = 0xf01347b0 = `_pgrphash` | ✅ 내 오류 1, 변형 둘 추가 |
| 검증기의 '외부 더할 값 0' 단정은 틀림; 대조에 `_active_u` +4·`_bfreelist` +0x88 HI22/LO10 | python 으로 외부 type 2/3 재배치의 짝 낱말에서 더할 값을 풀어 0 아닌 것 7 개(두 기호)를 얻음. `verify866.py` 의 `EXT_ADDENDS` 는 type 5 에만 있음 | ✅ 내 오류 4, 검증기 자체 시험 추가 |
| `survey.py` 는 여섯만 봄; `kern_clock` 은 `_hardclock` 하나; `ip_output` 의 '12' 근거 없음 | `survey.py` 3 행 목록(6 개), `_survey.out` 의 `kern_clock` 줄을 다시 읽음. `insn_align.py` 를 다시 돌려 `_ip_output_align.out` 에 남기고 python 으로 세어 12 | ✅ 내 오류 2 |
| `_pfind` 의 지연 슬롯을 빠뜨림(0xf00095b8 = `c022604c`) | `_facts2.out` 의 원본 낱말 목록에서 0xf00095b8 `0xc022604c` 를 확인 | ✅ 내 오류 3 |
| GCC 2.7 은 인라인 아닌 함수를 정의 차례대로 내고, `-O3` 의 자동 인라인 후보는 미룸 | 외부 웹 소스 주장. 이번 탐침의 SPARC `-O2` 결과로만 간접 확인하며, 문서에는 '추정' 으로 둠 | ⚖️ 사실 판단 보류(추정으로 적음) |
| 블록 안 `static` 함수 선언의 진단은 pedantic 에서만 | 외부 웹 소스 주장. `r01`/`r02` 의 stderr 로 실제 판정 | ⏭️(행동은 변형 둘로 이미 대비) |
| 선언 없는 `kmDisableAnimation()` 은 암묵 `int`, 정의는 `void`(`kmDevice.m:581`); 반환값을 버리면 복사 없음(`scratch/p725/gccsrc/calls.c:1985`) | `kmDevice.m` 579–583 행을 열어 581 `void`·582 `kmDisableAnimation()` 확인. `calls.c` 줄은 열지 않음 | ⚖️ `void` 정의만 확인, 코드 영향은 컴파일로 판정(한계에 적음) |
| `_init_task` 의 참조 1 차이는 배치의 부산물(지역 `_task_name` 호출) | 객체 전체 배치 비교에서 판정됨(탐침 결과로 확인) | ⏭️(판정 기준이 이미 객체 전체 비교) |
| 그 밖의 크기·차례·12 B 낱말·해시·의존·앵커·기호 수·옵션·정의 객체·집계가 맞음 | 868.1 의 내 python 출력(`_facts1.out`–`_facts3.out`) | ✅(내 출력으로 확인) |

### 868.6 결과(2026-11-15; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-initmain-20261115.json`)
내 오류(먼저):
1. 계획 단계의 오류 다섯은 868.5 에 적었습니다.
2. 구현하면서 실행 전에 두 곳을 계획과 맞췄습니다.
   - 도구에 `__TEXT,__text` 배치를 직접 정하는 줄을 넣었다가, 계획대로 기호 배치만 쓰도록 뺐습니다.
   - `classHandler` 를 넣는 자리를 '226 행(빈 줄) 뒤, 빈 줄 더하지 않음' 으로 구현하고, 계획 글도 그렇게 고쳤습니다.
3. 합성 시험에서 `#else` 누락 사례를 '예외가 나야 함' 으로 잘못 썼습니다. `unedit` 은 구조상 예외 없이 다른 글을 돌려주므로, '07 본 파일이 아님' 으로 고쳤습니다.

- **도구**: 새 `m5_sparc_initmain.py`(`stage`·`cmd`·`compare`; 순수 부분 `edit`·`unedit`·`symbol_gate`·`obj_symbols`·`manifest_entry`)와 `test_m5_sparc_initmain` 4/4 를 두었습니다. 공유 도구는 바꾸지 않았습니다.
- **스테이지와 run**:
  - 스테이지는 `m5p868-stage-r01`…`-r04` 입니다(559·561·564·566 줄).
  - run 은 `m5p868-sparc-r01`…`-r04` 이고, 명령은 `m3p815-cc.cmd:407` 에서 `-o` 만 바꾼 것입니다. 넷 모두 종료 0, stderr 0 B 이고 `output.manifest` 가 맞습니다.
  - 지문은 앞뒤가 같고 §867 과도 같습니다.
- **판정**(미리 정한 기준): **지지되는 변형은 없습니다.**
  - 넷 모두 관문(기호 포함, 새 미정의 `_kmDisableAnimation`)을 통과했습니다.
  - 넷 모두 절 크기가 1,996·53 B 이고, 함수 차례와 크기가 원본과 같습니다(`_classHandler` 12 B 가 `_task_name` 뒤, `_main` 1,232). 배치는 기호로 0xf000915c·0xf010a7d0 입니다.
  - 원인 1(`classHandler` 의 자리)과 원인 2(`kmDisableAnimation()`)는 바이트로 맞았습니다.
  - `r01`·`r02`(객체 `9fb319cc…`·`fb6bd668…`): L1 `fail`, 참조 4 다름. 원인 3 의 기준 레지스터 맞바뀜이 그대로입니다.
  - `r03`·`r04`(객체 `efc83860…`·`a33f19aa…`): L1 `fail`, 참조 다름 0. 레지스터 배정은 원본과 같아졌지만(`%o1 = pgrphash`), 두 저장의 차례가 원본과 반대입니다.
    - 객체 +0x180 `st %g0,[%o2+%o4]`(`posix_proc_hash`), +0x184 `[%o2+%o1]`.
    - 원본 0xf00092dc `[%o2+%o1]`(`pgrphash`), 0xf00092e0 `[%o2+%o4]`.
  - 블록 안 `static` 선언은 `-O2` 에서 경고·코드 차이를 만들지 않았습니다(`r01`·`r02` 의 stderr 가 같고, 다른 낱말도 같음).
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 독립 검증 `scratch/p868/verify868.py`(프로젝트 도구를 들이지 않음) 12 항목이 모두 통과했습니다.
    - 네 스테이지를 직접 구성하고, 명령·stderr·지문을 확인했습니다.
    - 재배치를 풀면(데이터 더할 값 유지, 외부 호출 더할 값 0) `r03`·`r04` 는 두 저장 낱말만 다르고, `r01`·`r02` 는 그 둘과 재배치 낱말 넷이 다릅니다.
    - 원본 12 B·`call _kmDisableAnimation` 을 확인했습니다.
    - 자체 시험: 데이터 더할 값을 버리면 비교가 실패합니다.
- **해석**: 원본 루프는 '`posix_proc_hash` 의 주소를 먼저 `%o4` 에 싣고, 저장은 `pgrphash` 먼저' 인 꼴입니다. 지금의 두 꼴(07 차례, 바꾼 차례)은 둘 다 이와 맞지 않습니다. 루프의 소스 꼴은 다음 절에서 다시 계획합니다.
- **집계는 바뀌지 않습니다**(175 + 23 + 2, 남은 21).

## 869. M5-SPARC-52 — `init_main` 해시 지우기 루프의 소스 꼴(연쇄 대입) SPARC 탐침(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만)

### 869.1 사실(python·Capstone 4.0.2; `scratch/p869/_loop.out`, §868 기록)
- **§868 결과**: `r01`(07 차례)과 `r03`(두 문장 차례를 바꿈)의 객체는 `__text`·`__data` 가 원본과 거의 같습니다.
  - `r03` 은 해시 지우기 루프의 두 저장 낱말(+0x180/+0x184)만 다릅니다.
  - `r01` 은 그 둘과, 두 배열 주소를 싣는 재배치 낱말 넷이 다릅니다.
  - `r01`=`r02`, `r03`=`r04` 는 절 바이트·재배치가 같습니다(python).
- **원본 루프**(0xf000915c + 0x148…0x194):
  - 0x148 `sethi 0x3c04d2,%o1`, 0x14c `or %o1,0xb0,%o4` 로 `%o4 = 0xf01348b0 = posix_proc_hash` 를 먼저 싣습니다.
  - 0x154 `sethi 0x3c04d1,%o1`, 0x168 `or %o1,0x3b0,%o1` 로 `%o1 = 0xf01347b0 = pgrphash` 를 그다음에 싣습니다(주소는 python).
  - 루프 몸 0x180 `st %g0,[%o2+%o1]`(`pgrphash`), 0x184 `st %g0,[%o2+%o4]`(`posix_proc_hash`) 이고, 이어서 `add`·`cmp`·`ble`·지연 슬롯 `add %o2,4,%o2` 입니다.
- **객체 둘에서 본 것**(일반 규칙은 아님): `r01` 은 `pgrphash` 를 먼저 싣고(`%o4`) 먼저 저장하고, `r03` 은 `posix_proc_hash` 를 먼저 싣고(`%o4`) 먼저 저장합니다. 두 문장 꼴 둘이 원본과 맞지 않음만 보였을 뿐, 레지스터 배정은 참조·수명·충돌·대상 레지스터 차례에 달려 있으므로(`scratch/p725/gccsrc/global.c`·`local-alloc.c`) 다른 꼴의 결과를 미리 말하지 못합니다.
- **원본은 '`posix_proc_hash` 를 먼저 싣고 `pgrphash` 를 먼저 저장' 입니다.**
  - 연쇄 대입 `posix_proc_hash[i] = … (pgrphash[i] = 0)` 이면, 바깥 대입의 대상을 먼저 전개하고(`scratch/p725/gccsrc/expr.c:2606–2607` `to_rtx = expand_expr (to, …)`) 값(안쪽 대입, `:6241` 재귀)을 그 뒤에 전개합니다(`:2661` `store_expr (from, …)`). 그래서 첫 RTL 은 '바깥 주소 먼저, 안쪽 저장 먼저' 입니다.
  - 루프 불변식 옮김(`loop.c` 는 로컬에 없음)과 레지스터 배정의 결과는 컴파일로만 판정합니다. 이 소스는 Debian GCC 2.7.2.3 이고, NeXT cc 와 다를 수 있어 후보로만 씁니다(계획 725.11).
- **선언**: SDK `sys/proc.h:250` `extern struct pgrp *pgrphash[];`, `:276` `extern struct posix_proc *posix_proc_hash[];`. 형이 달라 캐스트 없는 연쇄 대입은 '호환되지 않는 포인터 형' 경고를 낼 수 있습니다.
- **참조 소스**: NeXTMach·Darwin 0.1 `init_main` 에 이 루프는 없습니다(§868.1; 07 은 계획 232 작성 꼴).
- 바탕: §868 `r01` 편집(`classHandler` 를 앞에 정의, 끝 정의는 `#ifndef sparc`, `kmDisableAnimation()`). 블록 안 선언은 그대로 둡니다(`r02` 와 같은 객체였음).

### 869.2 방법(`m5_sparc_initmain.py` 에 `--plan 869` 을 더함; §868 의 상수·동작은 그대로; 07 변경 없음)
1. **변형**(실행 전 고정, 셋; 루프의 293–294 행을 `#if sparc` 가지에 새 꼴, `#else` 에 07 두 줄; 표지 `plan 869 (SPARC)`, 나머지 편집은 §868 `r01` 그대로 표지 `plan 868 (SPARC)`):
   - `s01`: `\t\tposix_proc_hash[i] = (struct posix_proc *)(pgrphash[i] = 0);`(원본 꼴의 후보)
   - `s02`: `\t\tpgrphash[i] = (struct pgrp *)(posix_proc_hash[i] = 0);`(규칙 확인용; '`pgrphash` 를 먼저 싣고 `posix_proc_hash` 를 먼저 저장' 을 예상)
   - `s03`: `\t\tposix_proc_hash[i] = pgrphash[i] = 0;`(캐스트 없음; `c-typeck.c:4159` 의 '호환되지 않는 포인터 형' 경고가 날 것으로 봄. 지지는 안 되고 바이트 진단만)
   - `s04`: `\t\tposix_proc_hash[i] = (struct posix_proc *)(pgrphash[i] = 0, 0);`(콤마 꼴. 캐스트가 없으면 오른쪽이 `INTEGER_CST` 가 아니어서 `c-typeck.c:4168–4176` 의 '정수에서 포인터' 경고가 날 것이므로 캐스트를 붙임; `store_expr` 의 `COMPOUND_EXPR` 처리 `expr.c:2700–2706`)
   - `s05`: `\t\t{` / `\t\t\tregister struct posix_proc **pp = &posix_proc_hash[i];` / `\t\t\tpgrphash[i] = 0;` / `\t\t\t*pp = 0;` / `\t\t}`(임시 포인터)
   - 줄 수(python): `s01`–`s04` 563, `s05` 567. 앵커는 §868 의 것과 293·294 행입니다.
   - 넣지 않는 것: `NULL` 표기(KERNEL 에서 `#define NULL 0`, `sys/param.h:152–154`; 구별 안 됨), 루프 한도 `i <= 63`·다른 루프 변수(그 낱말 `cmp %l1,0x3f`·`ble`·`%l1` 이 이미 원본과 같음).
2. **스테이지** `m5p869-stage-s01`…`-s05` = `m3p867-stage` 사본 + `init_main.c` 한 파일만. **run** `m5p869-sparc-s01`…`-s05`, 명령은 `m3p815-cc.cmd:407` 에서 `-o` 만 바꿉니다. 지문은 앞뒤를 뜨고(§868 지문과 같아야 함), LOCK 을 봅니다.
3. **판정**(미리 정함, §868 과 같은 관문과 지지):
   - 관문: stderr 0 B(`s03` 은 경고가 예상되므로, 경고 글을 기록하고 지지는 거짓으로 둠), 기호 관문(미정의 = 대조 + `_kmDisableAnimation`).
   - 지지: 사유 없는 OBJECT_MATCH, 배치 0xf000915c·0xf010a7d0, 절 1,996·53 B, 함수 차례·크기.
   - 진단으로 남기는 것: 변형마다 0x148…0x184 의 실은 레지스터·저장 차례(위 규칙과 맞는지)와, 원본과 다른 낱말.
   - 고르기(갈래를 모두 미리 정함):
     - 지지되는 것이 하나면 그 꼴입니다.
     - 여럿이면 객체가 파일째(또는 절째) 같은지 적고, 가장 단순한 꼴을 권하되 반영 꼴과 함께 사용자에게 묻습니다.
     - `s02` 만 지지되면 '연쇄 대입의 차례' 추정과 반대이므로, 해석을 다시 세우고 사용자에게 알립니다.
     - 경고가 난 꼴(`s03` 등)이 바이트로만 맞으면 지지 안 됨으로 적고 알립니다.
     - 하나도 없으면 변형마다 진단을 남기고 다시 계획합니다.
4. **기록** `09_validation/reconstruction/m5-sparc-initmain-869-20261115.json`. 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험: §868 시험은 그대로 둡니다. 869 편집 자리·줄 수, `unedit` 으로 07 본 파일 복원, 변형 이름 거부, 869 표지가 루프 자리에만 있음을 시험합니다. `unedit` 은 SPARC 가지를 버리므로, **변형마다 SPARC 가지의 글이 계획의 글과 똑같음**을 따로 단정합니다.
   - 독립 검증 `scratch/p869/verify869.py`(§868 검증기의 짜임): 스테이지를 직접 구성하고, 명령·지문, 재배치를 푼 비교, 변형마다 루프 낱말(실은 레지스터·저장 차례)을 확인합니다. stderr 는 변형마다 예상(`s03` 만 경고 가능)과 기록을 맞댑니다.
5. m68k·x86 은 컴파일하지 않습니다. 07 반영 꼴은 사용자 결정입니다.

### 869.3 하지 않는 것
- 07 변경, 머리 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 이전 기록·run 변경, 커밋

### 869.4 한계(미리 적음)
- 연쇄 대입 꼴은 바이트에서 추정한 것이고, 원본 소스 표기의 증명이 아닙니다. 캐스트 표기(`s01`)는 경고를 피하려고 고른 것이며, 원본이 캐스트를 썼는지는 알 수 없습니다.

### 869.5 codex 검토와 재검증(작업 `kw9emn58v`, 2026-11-15)
내 오류(먼저):
1. 초안은 `r01`·`r03` 두 결과에서 '규칙'(먼저 싣는 배열이 `%o4`, 싣는 차례 = 처음 쓰는 차례)을 세웠습니다. 두 꼴이 맞지 않음만 보인 것이므로 '본 것' 으로 낮췄습니다.
2. 초안의 변형 셋은 후보가 좁았고, 고르기 갈래(`s02` 만 지지, 여럿 지지)와 `s03` 의 stderr 처리를 빠뜨렸습니다.
3. 합성 시험이 `unedit` 왕복만으로는 SPARC 가지의 글이 틀린 것을 잡지 못한다는 점을 놓쳤습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 주소·레지스터·저장 차례 사실이 맞음; `verify868` 통과 | 869.1 의 내 python 출력(`_loop.out`, 주소 계산 0xf01348b0·0xf01347b0) | ✅(내 출력으로 확인) |
| `r01`/`r03` 관찰을 규칙으로 쓴 것은 지나침; 배정은 참조·수명·충돌·레지스터 차례에 달림(`global.c:546–606`·`:937–965`, `local-alloc.c:1568`) | 그 줄들은 열지 않음. 두 결과만으로 일반화할 수 없다는 논리는 맞음 | ⚖️ 표현을 낮춤(인용 줄은 문서에 옮기지 않고 파일 이름만 적음) |
| `expand_assignment` 는 바깥 대상을 먼저 전개(`expr.c:2607`), 값은 `store_expr`(`:2661`)에서, 안쪽 대입은 `:6241` 재귀 | `scratch/p725/gccsrc/expr.c` 2600–2612·2656–2664·6236–6244 행을 열어 봄 | ✅ |
| `loop.c` 는 로컬에 없고, 소스는 Debian 2.7.2.3 후보(계획 725.11) | `ls scratch/p725/gccsrc`(`loop.c` 없음), `scratch/p725/plan725_11.md` 1–6 행 | ✅ |
| `s03` 은 기본으로 경고: `c-typeck.c:3933–3947` 형 유지, `:4159` `warn_for_assignment`, `:4250` `pedwarn` | 그 세 곳을 열어 봄. `toplev.c` 웹 주장은 열지 않음 | ✅(소스 줄), 실제는 컴파일로 판정 |
| 콤마 꼴 `posix_proc_hash[i] = (pgrphash[i] = 0, 0);` 은 경고 없음 | `c-typeck.c` 4163–4180 행: 오른쪽이 `INTEGER_CST`(또는 정수 상수 `NOP_EXPR`)가 아니면 'makes pointer from integer without a cast'. 콤마식은 그 어느 것도 아님 | ❌ 경고 없음은 틀림. 캐스트를 붙인 `s04` 로 채택 |
| `store_expr` 는 `COMPOUND_EXPR` 의 앞 피연산자를 먼저 실행(`expr.c:2700–2706`) | 그 줄을 열어 봄 | ✅ |
| 임시 포인터 꼴도 시험 | 설계 | ✅ `s05` 추가 |
| `i <= 63`·다른 루프 변수도 시험 | 원본과 객체의 그 낱말(`cmp %l1,0x3f`, `ble`, `add %l1,1,%l1`)이 이미 같음(`_loop.out`) | ❌ 넣지 않음(차이가 없는 낱말) |
| `NULL` 은 KERNEL 에서 `0`(`sys/param.h:152–154`) | 스테이지 `param.h` 150–155 행을 열어 봄 | ✅ 구별 안 되므로 넣지 않음 |
| 고르기 갈래(`s02` 만, 여럿)와 `s03` stderr 처리, 변형마다 SPARC 가지 글 단정 | 초안 고르기 글과 `m5_sparc_initmain.py` 의 `unedit`(SPARC 가지를 버림)을 다시 읽음 | ✅ 내 오류 2·3 |

### 869.6 결과(2026-11-15; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-initmain-869-20261115.json`)
내 오류(먼저):
1. 계획 단계의 오류 셋은 869.5 에 적었습니다.
2. 구현에서 `compare_one` 에 루프 진단 줄을 넣었다가 §868 비교 출력이 바뀌게 되어 뺐습니다. 진단은 `compare869` 에서만 계산합니다. §868 `compare` 를 다시 돌려 기록과 도구 SHA 칸 말고 같음을 확인했습니다.
3. 시험 하나(가지와 표지를 뗀 글 = `r01` 글)에서 07 두 줄까지 뗀 잘못을 고쳤습니다.
4. 독립 검증기의 `s02` 항목을 '두 저장 낱말도 다름' 으로 잘못 기대했습니다. 실제로는 저장 낱말 자체는 원본과 같고 다른 배열을 씁니다. 다른 것은 주소를 싣는 재배치 낱말 넷뿐이므로, 항목을 사실대로 고쳤습니다.

- **도구**: `m5_sparc_initmain.py` 에 `edit869`·`arm869`·`unedit869`·`edit_any`·`loop_diag`·`compare869` 를 더했습니다. 스테이지·명령은 `sNN` 을 받습니다. §868 상수·동작은 그대로입니다. 시험 `test_m5_sparc_initmain` 은 5/5 입니다(변형마다 SPARC 가지의 글을 단정함).
- **run** `m5p869-sparc-s01`…`-s05`: 명령은 `m3p815-cc.cmd:407` 에서 `-o` 만 바꾼 것입니다. 모두 종료 0 이고 `output.manifest` 가 맞습니다. 지문은 앞뒤가 같고 §868 과도 같습니다.
- **판정**(미리 정한 기준): **지지되는 변형은 `s01`·`s04`·`s05` 셋**입니다.
  - 셋 모두 사유 없는 OBJECT_MATCH 입니다. 배치는 0xf000915c·0xf010a7d0, 절은 1,996·53 B 이고, 함수 차례·크기가 원본과 같습니다. stderr 는 0 B 이고, 기호 관문(미정의 = 대조 + `_kmDisableAnimation`)을 통과했습니다.
  - `s01`(캐스트 연쇄 대입)과 `s04`(캐스트 콤마 꼴)는 객체가 파일째 같습니다(`8ca7e125…`).
  - `s05`(임시 포인터)는 절 바이트·이름으로 본 재배치·STABS 밖 기호가 `s01` 과 같고, STABS 기호만 4 개 더 많습니다(934 대 938).
  - `s03`(캐스트 없음)도 바이트는 같습니다(`s01` 과 같은 객체). 그러나 예상대로 `init_main.c:301: warning: assignment from incompatible pointer type` 가 나서 지지되지 않습니다.
  - `s02`(반대 연쇄)는 예측대로 '`pgrphash` 를 먼저 싣고(`%o4`) `posix_proc_hash` 를 먼저 저장' 입니다. 주소를 싣는 재배치 낱말 넷이 다릅니다.
  - 연쇄 대입의 전개 차례(바깥 주소 먼저, 안쪽 저장 먼저)라는 해석과 결과가 맞습니다.
- **재현과 검증**:
  - `compare869` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 독립 검증 `scratch/p869/verify869.py`(프로젝트 도구를 들이지 않음) 13 항목이 모두 통과했습니다.
    - 다섯 스테이지를 직접 구성하고, 명령·지문, 변형마다 stderr(`s03` 은 경고 한 줄과 그 줄 번호)를 확인했습니다.
    - 재배치를 풀면(데이터 더할 값 유지) `s01`·`s03`·`s04`·`s05` 는 `__text`·`__data` 전체가 원본과 같습니다.
    - `s02` 의 다른 낱말 넷, `s01`=`s04`, `s05` 의 절 바이트를 확인했습니다.
    - 미정의 기호와 루프 낱말·두 배열 주소가 원본과 같습니다.
- **해석과 한계**:
  - SPARC 183.34 의 `init_main` 은 세 가지가 07 과 다릅니다.
    - `classHandler` 를 `main` 앞에 정의합니다.
    - `pfind(1)` 뒤에 `kmDisableAnimation()` 을 부릅니다.
    - 해시 지우기를 `posix_proc_hash[i] = … (pgrphash[i] = 0) …` 꼴로 합니다.
  - 루프의 정확한 표기(캐스트 연쇄, 캐스트 콤마, 임시 포인터)는 바이트로 가를 수 없습니다. 가장 단순한 것은 `s01` 입니다.
  - 원본이 캐스트 없는 꼴(경고 있음)이었을 가능성도 배제하지 못합니다.
  - x86 원본은 같은 루프를 07 꼴로 맞췄으므로(계획 232), 이 차이가 x86 에도 있는지는 이번에 보지 않았습니다(x86 은 `-O3`).
  - 새 미정의 `_kmDisableAnimation` 은 SPARC 링크 의무입니다.
- **집계는 바뀌지 않습니다**(07 불변; 175 + 23 + 2, 남은 21). 반영하면 OBJECT_MATCH 176, 남은 20 이 됩니다. 07 반영 꼴과 루프 표기는 사용자 결정입니다.

## 870. M5-SPARC-53 — D212: `init_main.c` 의 SPARC 꼴(§868 `r01` + §869 `s01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만)

### 870.1 사실(python·열람; `scratch/p870/_facts.out`)
- **D212**(사용자 확정): `07_kernel/v183.34/sparc/src/bsd/kern/init_main.c` = 07 본 파일 + §869 `s01` 의 편집. 공통 덮어쓰기는 만들지 않고, m68k 는 계획 454 덮어쓰기를 그대로 쓰며, 07 본 트리는 바꾸지 않습니다. 루프 표기는 `s01` 입니다.
- **07 본 파일** `07_kernel/src/bsd/kern/init_main.c`(547 줄, SHA `5d36e3a2…`; PROVENANCE 592 행 `nextmach`, NeXTMach `f6bdb9c3…` `mk-108.1/bsd/init_main.c`, 고지는 파일 안, 작성 줄 D024).
- **§869 탐침** `s01`:
  - 스테이지 `m5p869-stage-s01` 의 파일(563 줄)은 `edit869(07, 's01')` 와 같습니다.
  - 표지는 아홉 줄입니다: `plan 868 (SPARC)` 여섯(227·233·419·421·553·563 행), `plan 869 (SPARC)` 셋(300·302·305 행).
  - 객체 `P869s01__L2_171__init_main.o`(`8ca7e125…`)는 사유 없는 OBJECT_MATCH 이고, 배치는 0xf000915c·0xf010a7d0 입니다.
- **SPARC 덮어쓰기 트리**: `src/bsd/kern/` 에는 `kern_uname.c`(계획 839) 하나가 있고, `init_main.c` 는 없습니다. `SPARC_C` 는 열네 파일이고, `stage_sparc.py` 의 마지막 계획은 867(관문 35)입니다.
- **집계 기준**(python): `verdicts_now()` + §848…§867 `changed` 아홉; CBI = §825 + `miniMon` + `nfs_vnodeops`. `V815__L2_171__init_main.o` 는 NOT_MATCH 이고 CBI·L1_RESOLVED 에 없습니다. 175/23/2/21 → 반영 시 176/23/2/20.
- **링크**: 새 미정의 `_kmDisableAnimation` 이 생깁니다. 원본 0xf00bcd38 에 있고, `m3p832-cc` 객체 가운데 정의하는 것은 없습니다. 이미 미정의인 `_kmEnableAnimation` 과 같은 성격의 SPARC 링크 의무입니다.
- 기록 줄 수: PROVENANCE 1311, MODIFICATIONS 846, `v183.34/README.md` 60, DECISIONS 216(D212 기록함). 관문 35.

### 870.2 방법
1. **07 파일**: `initmain_build(main, n68, n69)` 가 07 본 파일에서 직접 만듭니다(탐침 도구에 기대지 않는, `stage_sparc.py` 안의 자체 구현).
   - 표지 글은 §869 `s01` 과 같고 번호만 다릅니다. 반영 글은 `initmain_build(07, 870, 870)` 이고, 563 줄입니다.
   - 단정: 앵커(§868 의 앵커와 293·294 행), 표지 자리 아홉, `initmain_build(07, 868, 869)` = 고정된 §869 `s01` 스테이지 파일.
   - 차이 `06_reconstruction/evidence/sparc-init_main.diff`(`diff -u --label`).
   - `PROVENANCE.tsv` 1 행(1311 → 1312; 일곱 칸):
     - `nextmach+derived`
     - NeXTMach URL·전체 리비전, 07 본 파일 경유 SHA, D013·D024·D212
     - `mk-108.1/bsd/init_main.c`(이 세 편집에 대응하는 NeXTMach 줄은 없음; `pfind(1)` 자리는 `:425`)
     - 고지는 파일 안에 있습니다. 새로 쓴 것은 표지 줄 아홉, `classHandler` 정의 사본(계획 232 의 작성 본문), `kmDisableAnimation();`, 루프 한 줄입니다(D024, 원본 바이트에서).
     - 편집 설명·근거·차이 파일·덮어쓰기 SHA
     - §868·§869·§870 기록
   - `MODIFICATIONS.md` 1 행(846 → 847). `v183.34/README.md` 46 행에 `init_main` 문장과 `_kmDisableAnimation` 링크 의무를 더합니다(줄 수 60 그대로).
   - HANDOFF·STATUS·표준 문서·메모리를 고칩니다.
2. **`stage_sparc.py --plan 870`**:
   - `SPARC_C` 에 `'src/bsd/kern/init_main.c': 870`, `STAGE_867`, `IM_*` 상수를 둡니다.
   - `initmain_build`·`initmain_restore(overlay, main)`(`initmain_build(main, 870, 870)` 과 바이트째 같으면 main)를 둡니다.
   - `precheck_870`:
     - 비교 스테이지 `m3p867-stage` 와 경로가 같고, 다른 파일은 `init_main.c` 하나입니다.
     - 덮어쓰기 = `initmain_build(07, 870, 870)` 이고, 표지 자리 아홉을 단정합니다.
     - 868 자리의 표지 번호를 868 로, 869 자리를 869 로 되돌린 글이 고정된 §869 `s01` 스테이지 파일과 바이트째 같아야 합니다.
     - 출처가 SPARC 덮어쓰기여야 합니다.
   - 관문: 867 관문 35 개 + `sparc867`, 모두 36 개(`((867, STAGE_867),)` 를 `PLAN >= 870` 로). 선택 두 곳, 허용 목록, 머리 설명을 고칩니다. 스테이지는 `m3p870-stage` 입니다.
3. **run** `m3p870-cc`: `m3p815-cc.cmd:407` 에서 `-o` 만 `stage/V870__L2_171__init_main.o` 로 바꿉니다. 지문은 앞뒤를 뜨고(§869 지문과 같아야 함), LOCK 을 보고, `collect` 합니다.
4. **판정**(미리 정함; `m5_sparc_initmain.py` 에 `adopt-cmd`·`adopt-compare`·`changes_870` 을 둡니다. 탐침 상수·동작은 그대로이고, 머리 설명의 '07 unchanged' 는 탐침 한정으로 고칩니다):
   - run 무결성(`output.manifest` 포함), 종료 0, stderr 0 B(§869 `s01` run 과 같음), `tools.actual` 이 §869 run·`m3p832-cc` 와 같음.
   - 새 객체가 §869 `s01` 객체와 파일째 같음(실제 컴파일로 판정).
   - L1(`compare()` 직접): 사유 없는 OBJECT_MATCH, 배치 0xf000915c·0xf010a7d0.
   - 매니페스트(계획 870, 사전 검사 3 개 참, 출처), 관문 36 개(이름 집합 = §867 이름 + `sparc867`), PROVENANCE·MODIFICATIONS.
   - **재집계**(python): `changes_870()` = `changes_867()`(여덟) + §867 의 `changed`, 모두 아홉입니다. `verdicts_now()` 에 아홉을 적용하면(이전 값 단정, `apply_changes`) 175/23/2/21 이고, 이번 객체의 결과를 열째로 적용하면 176/23/2/20 입니다. CBI 는 `cbi_now` 입니다.
   - 기록 `09_validation/reconstruction/m5-sparc-initmain-adopt-20261115.json`(§867 과 같이 소비한 기록·도구 해시와 한계: 바이트가 같아도 원본 소스 표기는 증명되지 않음, 루프 표기는 D212 의 선택, `_kmDisableAnimation` 링크 의무). 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험:
     - `initmain_restore` 는 다음을 거부해야 합니다: 줄 누락·중복, 표지 아홉 각각 변조, SPARC 가지(정의 사본·호출·루프) 각각 변조, 표지 옮김, 표지 없는 줄 변조, 추가 표지, 탐침 꼴, 표지 글 변경, build 앵커 변조, 07 변경.
     - 번호를 되돌린 글 = 고정 탐침, `SPARC_C` 870 문턱.
     - `precheck_870` 음성 시험(임시 스테이지): 출처·경로 집합·다른 파일·build 불일치·고정 탐침 불일치·탐침 꼴.
     - 재집계: §867 변경을 빼면 결과가 다르고, 두 번 적용하면 거부됩니다. `manifest_entry` 는 다른 SHA 를 그대로 돌려줍니다.
   - 회귀(출력은 `scratch/p870/` 에만):
     - §837…§867 `adopt-compare` 열넷(`probe3` 는 `--plan 836`).
     - §854…§866 `compare` 일곱, §868 `compare`, §869 `compare869`.
     - 모두 도구 SHA 칸 말고 기록과 같아야 합니다.
   - 독립 검증 `scratch/p870/verify870.py`:
     - 프로젝트 도구를 들이지 않습니다. 재집계는 명시 기록 목록으로 하고, 기록 검사는 백업 앞부분 + 그 뒤 첫 행으로 합니다.
     - 덮어쓰기를 07 에서 직접 만들어 같고, 고정 §869 스테이지와는 표지 번호 아홉 줄만 다릅니다.
     - 차이 파일을 재생성해 같아야 합니다. 스테이지·명령·stderr·지문·매니페스트를 확인합니다.
     - 객체 = §869 `s01` 객체이고, 재배치를 푼 비교(데이터 더할 값 유지, 외부 호출 0)에서 원본과 같습니다.
     - 자체 재집계, 관문 36.
     - 가장 새 객체 목록(832 + 834…870, 221)에 키 중복·예상 밖 키가 없고, `_kmDisableAnimation` 을 참조하는 객체는 `init_main` 하나뿐이며 정의하는 객체는 없습니다(링크 의무로 기록).
     - `verify869`·`verify868`·`verify867` 이 그대로 통과하는지 봅니다.

### 870.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, 머리 변경, 이전 검증 기록·run·스테이지 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 870.4 codex 검토와 재검증(작업 `k05ruoeuf`, 2026-11-15)
내 오류(먼저):
1. 초안은 `src/bsd/kern/` 이 SPARC 덮어쓰기 트리에 없다고 적었습니다. 실제로는 `kern_uname.c` 가 있습니다.
2. 초안은 870.1 에서 변경을 '아홉', 870.2 에서 '열' 이라고 적어 서로 어긋났습니다. 앞선 변경은 아홉이고, 이번 객체가 열째입니다.
3. 초안은 반영 기록에 넣을 소비 기록·도구 해시·한계를 빠뜨렸습니다(§867 에는 있음).

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| `changes_870()` 은 앞선 아홉, 이번 결과가 열째(선례 `m5_sparc_tcpin.py:255`) | python: `changes_867()` 길이 8, §867 반영 기록의 `changed` 1 개 → 9 | ✅ 내 오류 2 |
| 반영 기록에 소비 기록·도구 해시·한계를 넣어야 함(§867 `RECONSTRUCTION_PLAN.md:8813`) | 그 줄을 열어 봄(`소비한 기록·도구 해시와 한계`) | ✅ 내 오류 3 |
| SPARC `src/bsd/kern/` 에 이미 `kern_uname.c` 가 있음 | `ls 07_kernel/v183.34/sparc/src/bsd/kern/` → `kern_uname.c` | ✅ 내 오류 1 |

### 870.5 결과(2026-11-15; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-initmain-adopt-20261115.json`)
내 오류(먼저): 이번 절의 실행·판정에서 새로 찾은 내 오류는 없습니다. 계획 단계의 오류 셋은 870.4 에 적었습니다.

- **07 파일**:
  - `07_kernel/v183.34/sparc/src/bsd/kern/init_main.c`(563 줄, SHA `da1dda24…`)는 `initmain_build(07, 870, 870)` 입니다.
    - 늘어난 줄은 16 개입니다: 표지 `plan 870 (SPARC)` 9 줄, `classHandler` 정의 사본 5 줄, `kmDisableAnimation();` 1 줄, 루프 1 줄.
    - 고정된 §869 `s01` 스테이지 파일과는 표지 번호만 다릅니다.
  - 차이는 `06_reconstruction/evidence/sparc-init_main.diff`(52 줄)입니다.
  - 기록을 고쳤습니다.
    - `PROVENANCE.tsv` 1312 줄(`nextmach+derived`, 일곱 칸, D212, `_kmDisableAnimation` 링크 의무).
    - `MODIFICATIONS.md` 847 줄, `DECISIONS.md` D212(216 줄).
    - `v183.34/README.md` 46 행에 `init_main` 문장과 링크 의무를 더했습니다(60 줄 그대로).
  - 07 본 트리는 그대로이고(`git status` 0), 공통 덮어쓰기는 없으며, m68k 덮어쓰기도 그대로입니다.
- **도구**:
  - `stage_sparc.py --plan 870` 을 고쳤습니다.
    - `SPARC_C` 에 등록하고 `STAGE_867`·`IM_*` 를 두었습니다.
    - `initmain_build`·`initmain_restore`·`initmain_number_back`·`precheck_870` 을 두었습니다. `initmain_number_back` 은 표지 번호를 자리마다 868·869 로 되돌립니다.
    - 관문 `sparc867`, 선택·허용 목록, 머리 설명을 고쳤습니다.
  - `m5_sparc_initmain.py` 에 `adopt-cmd`·`adopt-compare`·`changes_870` 을 더하고, 머리 설명을 탐침 한정으로 고쳤습니다.
  - 시험은 `test_stage_sparc` 22/22 입니다.
    - `initmain_restore` 는 누락·중복·표지 아홉 각각·SPARC 가지 일곱 줄 각각·`#else` 옮김·표지 없는 줄·추가 표지·탐침 꼴·표지 글·build 앵커·07 변경을 거부합니다.
    - 번호를 되돌린 글 = 고정 탐침이고, 번호를 엇바꾸면 다릅니다.
    - `precheck_870` 음성 시험 여섯 가지와 870 문턱을 시험합니다.
  - `test_m5_sparc_initmain` 은 6/6 입니다. 그 밖의 SPARC 시험도 모두 통과했습니다.
- **스테이지·관문**: `m3p870-stage` 를 만들었습니다(파일 891, 사전 검사 3/3, `replaced` 39). 관문 36 개가 모두 참이고, 이름 집합은 §867 이름 + `sparc867` 입니다.
- **run** `m3p870-cc`: 명령은 `m3p815-cc.cmd:407` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 0 B 이고 `output.manifest` 가 맞습니다. 지문은 앞뒤가 같고 §869 와도 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`):
  - 새 객체 `V870__L2_171__init_main.o` 가 §869 `s01` 객체와 파일째 같습니다(`8ca7e125…`).
  - L1 은 사유 없는 OBJECT_MATCH 이고, 배치는 0xf000915c·0xf010a7d0 입니다.
  - 매니페스트·출처·관문·PROVENANCE·MODIFICATIONS 가 맞습니다.
- **집계.** OBJECT_MATCH 175 → **176**(`init_main`) + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2 입니다. 남은 것은 **20** 입니다.
- **링크 의무**: 가장 새 객체 목록(221 = `m3p832-cc` + 반영 run 16 개)에서 `_kmDisableAnimation` 을 참조하는 객체는 `init_main` 하나이고, 정의하는 객체는 없습니다(`_kmEnableAnimation` 도 같음). 원본에는 둘 다 있습니다(0xf00bcd38·0xf00bcc84). SPARC 링크 전에 km 쪽 객체가 있어야 합니다.
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 고친 도구로 회귀 스물셋을 돌렸습니다(출력은 `scratch/p870/re*.json`). §837…§867 `adopt-compare` 열넷, §854…§866 `compare` 일곱, §868 `compare`, §869 `compare869` 가 모두 도구 SHA 칸 말고 기록과 같습니다.
  - 독립 검증 `scratch/p870/verify870.py`(프로젝트 도구를 들이지 않음) 18 항목이 모두 통과했습니다. 재집계는 변경 기록 18 개의 명시 목록으로 했습니다. `verify869`·`verify868`·`verify867` 도 그대로 통과합니다.
- **한계**:
  - 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다. `classHandler` 의 자리·`kmDisableAnimation()`·루프 꼴은 바이트에서 추정했고, 루프 표기 `s01` 은 같은 코드를 내는 꼴 가운데 D212 의 선택입니다.
  - m68k·x86 은 컴파일하지 않았고, 그 스테이지가 그대로임을 관문으로 보였습니다.

## 871. M5-SPARC-54 — `kern_clock` 의 SPARC 꼴: `hardclock` 의 `SIMPLE_CLOCK` 경과 시간(m68k 계획 455 꼴, 나눗셈은 C 의 64 비트 나눗셈) SPARC 탐침(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만)

### 871.1 사실(python·Capstone; `scratch/p871/_pairs.out`·`_align.out`·`_dis.out`·`_facts1.out`·`_facts2.out`)
- **소스**: SPARC 는 183.34 공통 덮어쓰기 `07_kernel/v183.34/common/src/bsd/kern/kern_clock.c` 를 컴파일합니다.
  - 351 줄, SHA `495aeed8…`, PROVENANCE 1286 행 `nextmach+derived`(계획 822).
  - SPARC 덮어쓰기는 없습니다. m68k 덮어쓰기(계획 455, PROVENANCE 1085 행 `nextmach+darwin01`)는 SPARC 에 쓰이지 않습니다.
  - `m3p870-stage` 의 파일은 공통 덮어쓰기와 같습니다.
- **대조 객체** `V832__L2_172__kern_clock.o`(`68e1191c…`; `V815` 와는 다름, 계획 822 뒤). 의존 136 개가 `m3p832-stage`·`m3p870-stage` 에서 같습니다. `__text` 1,160 B 만 있습니다. L1 `NOT_MATCH`(사유 `__TEXT,__text: unverified`).
- **원본** `sparc-032` [0xf0009d8c, 0xf000a24c). 함수 여덟의 차례가 같고, 다른 것은 `_hardclock` 하나입니다(객체 428 대 원본 484 B, −56). 나머지 일곱은 크기가 같습니다(`_pairs.out`).
- **원본 `_hardclock` 의 머리**(0xf0009d8c…0xf0009dd0, `_dis.out`):
  - `save` 다음에 `ld [..+0x260],%l3` 로 `current_thread()` 를 먼저 싣습니다.
  - `call _clock_value`(지연 슬롯 `mov 1,%o0`)를 부릅니다. `System` = 1 입니다. `-DKERNEL_PRIVATE` 에서 `kernserv/clock_timer.h:19` 가 `kern/clock.h` 를 들이고, 그 79 행 열거의 둘째 값입니다. `kern/clock.h` 에는 `clock_value` 선언이 없습니다(grep 0).
  - `mov 0,%o2`·`mov 0x3e8,%o3` 후 `ldd [%l2+0x228]` 로 `last_hardclock[0]`(0xf0134a28, 원본 기호 `_last_hardclock`, `__common`, 외부)을 읽습니다.
  - `subcc`/`subx` 로 64 비트 뺄셈을 하고, `call __udivdi3`(+ `nop`)를 부릅니다.
  - `std %l0,[%l2+0x228]` 로 새 값을 저장하고, 몫은 `%l2` 로 옮깁니다(`mov %o1,%l2`).
  - 이 머리는 명령 모양 정렬에서 원본에만 있는 16 명령입니다.
- **뒤쪽 차이**(머리 묶음 밖):
  - 원본 0xf0009e50·0xf0009f38 은 `call _itimerdecr` 의 지연 슬롯에서 `mov %l2,%o1` 로 `myticks` 를 넘깁니다. 객체는 호출 앞에서 전역 `_tick` 을 싣고(`sethi`·`ld`), 지연 슬롯에서 타이머 포인터를 계산합니다. `#define tick myticks` 의 결과로 봅니다.
  - 레지스터 배정과 배치도 다릅니다. 원본 0xf0009df0 `be,a` 와 객체 +0x24 `be`, 타이머 주소의 `%o1`(원본 0xf0009e2c·0xf0009f14)과 `%o2`(객체 +0x60·+0x14c), 스레드의 `%l3`(원본 0xf0009e8c·0xf0009eb0)과 `%l1`(객체 +0xc4·+0xe8)입니다.
  - 이것들이 머리 묶음(`%l0`–`%l2` 사용)의 결과인지는 컴파일로 판정합니다.
  - `_gatherstats` 호출의 'L' 차이는 지역 재배치를 풀면 같습니다.
- **m68k 계획 455**: m68k 덮어쓰기는 공통 덮어쓰기에 다섯 묶음, 75 줄을 더합니다(python: 426 − 351).
  - 6 행 뒤: Darwin 고지 29 줄.
  - 99 행 뒤: 31 줄. `#import <kernserv/clock_timer.h>`, `extern ns_time_t clock_value();`, `ns_time_t last_hardclock[NCPUS];`, m68k 전용 `asm` 나눗셈 `ns_div_val` 을 담습니다.
  - 114 행 뒤: 지역 변수 6 줄(`#define tick myticks` 포함).
  - 116 행 뒤: 계산 6 줄. `myticks = ns_div_val(delta_hardclock, 1000);` 과 Darwin 0.1 `kern_clock.c:171` 의 줄을 담습니다.
  - 169 행 뒤: `#undef tick` 3 줄.
- **SPARC 값**: `SIMPLE_CLOCK` 은 생성 머리 `generated/simple_clock.h` 에서 1, `NCPUS` 는 `generated/cpus.h` 에서 1 입니다. `ns_time_t` 는 `unsigned long long` 입니다(`kernserv/clock_timer.h:16`). 그러므로 C 의 `delta_hardclock / 1000` 은 `__udivdi3(delta, 0:1000)` 호출이 될 것으로 봅니다(원본 인자와 같음).
- **원본 기호**: `_clock_value` 0xf0097908, `__udivdi3` 0xf0005df0, `_last_hardclock` 0xf0134a28(`__common`), `_tick` 0xf010fbe4.
- **대조 기호**: SECT 8(텍스트 외부 8), COMMON 2(`_master_cpu`·`_ncallout`, 8 B 씩), UNDF 21(`_tick` 포함).
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:409`(`-c`; 410 행은 `-M`). 대조 stderr `m3p815-cc/out/_log/334.err` 는 0 B 입니다.
- **집계**(python, §870 까지): 176/23/2, 남은 20. `V815__L2_172__kern_clock.o` 는 NOT_MATCH 이고 CBI·L1_RESOLVED 에 없습니다. LOCK 은 없습니다.

### 871.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_kclock.py`; 07 변경 없음)
1. **변형**(실행 전 고정, 하나): `c01` = 공통 덮어쓰기 + m68k 계획 455 의 다섯 묶음을 같은 자리에 넣되, 다음만 바꿉니다(400 줄, python).
   - 표지 `plan 455 (m68k)` → `plan 871 (SPARC)`, `plan 455 (Darwin)` → `plan 871 (Darwin)`.
   - 99 행 뒤 묶음:
     - 머리 줄을 `#if\tSIMPLE_CLOCK\t/* plan 871 (SPARC) begin: hardclock elapsed time (original _hardclock 0xf0009d8c; the plan 455 m68k form, D024) */` 로 바꿉니다.
     - `last_hardclock` 줄 주석을 `/* original __common 0xf0134a28; as Darwin 0.1 kern_clock.c */` 로 바꿉니다.
     - `ns_div_val` 의 주석·정의와 그 앞뒤 빈 줄(m68k 133–158 행)을 뺍니다(5 줄 남음).
   - 116 행 뒤 묶음:
     - 머리 줄을 `#if\tSIMPLE_CLOCK\t/* plan 871 (SPARC) begin: time since the previous hardclock, in microseconds (original 0xf0009d98-0xf0009dd0) */` 로 바꿉니다.
     - `myticks = ns_div_val(delta_hardclock, 1000);` 을 `\tmyticks = delta_hardclock / 1000;` 로 바꿉니다.
   - 도구의 `edit(common, m68k)` 는 m68k 덮어쓰기에서 다섯 묶음을 떼어 공통 덮어쓰기와 같아짐을 먼저 단정합니다(자리·줄 수). 그 묶음을 위 규칙으로만 바꿉니다. 바꾼 줄 수를 단정하고, 넣은 묶음 안에 m68k 표지(`plan 455 (m68k)`·`plan 455 (Darwin)`)와 `ns_div_val`·`divul`·`asm(`·m68k 주소(`0x40…`) 글자가 남지 않음을 단정합니다(실행 전 고침: 처음 글은 머리 줄의 'the plan 455 m68k form' 설명까지 막았음). 공통 덮어쓰기 242 행의 `#if !m68k && !sparc` 처럼 원래 있던 `m68k` 글자는 그대로 둡니다.
2. **스테이지** `m5p871-stage` = `m3p870-stage` 사본 + `kern_clock.c` 한 파일만(단정, 매니페스트).
3. **run** `m5p871-sparc-1`: `m3p815-cc.cmd:409` 에서 `-o` 만 `stage/P871__L2_172__kern_clock.o` 로 바꿉니다. 지문은 앞뒤를 뜨고(§870 지문과 같아야 함), LOCK 을 보고, `collect` 합니다.
4. **판정**(미리 정함):
   - 관문:
     - run 무결성, 종료 0, `output.manifest` 를 봅니다.
     - stderr 0 B(대조와 같음), `tools.actual` 이 `m3p832-cc` 와 같음, 대조 객체·이미지 SHA.
   - 기호 관문(대조와 이름으로):
     - 텍스트 8(이름·결합)이 같고, 데이터 절은 없습니다.
     - COMMON = 대조 둘 + `_last_hardclock` 8 B(외부).
     - 미정의 = 대조 21 + `_clock_value`·`__udivdi3`(이름·결합; `_tick` 은 남음), 절은 `__text` 하나, 이름 중복 없음.
   - 지지: `compare()`(배치는 기호로)가 사유 없는 OBJECT_MATCH, `__text` 1,216 B 가 0xf0009d8c, 함수 크기가 원본과 같음(`_hardclock` 484).
   - 지지 안 되면 함수별 차이와 정렬을 남기고 다시 계획합니다.
5. **m68k·x86 은 컴파일하지 않습니다.** 07 반영 꼴(Darwin 고지 포함)은 사용자 결정입니다. 탐침이 지지돼도 반영·집계는 바꾸지 않습니다.
6. **기록** `09_validation/reconstruction/m5-sparc-kclock-20261115.json`. 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험(`test_m5_sparc_kclock.py`):
     - 편집 자리·줄 수를 봅니다. m68k 묶음을 떼면 공통 덮어쓰기입니다.
     - `unedit`(SPARC 묶음을 뗌)이 공통 덮어쓰기로 돌아갑니다. 변형의 계산 묶음 글을 단정합니다.
     - 앵커 변조·m68k 덮어쓰기 변조를 거부합니다.
     - 기호 관문 거부: 텍스트 결합, COMMON 크기·빠짐, 새 미정의 빠짐·더함·결합, 다른 절.
     - `manifest_entry` 를 봅니다.
   - 독립 검증 `scratch/p871/verify871.py`(프로젝트 도구를 들이지 않음; 재집계 없음):
     - 스테이지 글을 직접 구성합니다. 명령·stderr·지문을 봅니다.
     - 재배치를 대상까지 풀어 `__text` 전체가 원본과 같아야 합니다(데이터 더할 값 유지, 외부 호출 0). COMMON `_last_hardclock` 은 원본 0xf0134a28 로 풉니다.
     - 원본 0xf0009d98 의 `call _clock_value`·0xf0009dc8 의 `call __udivdi3` 를 확인합니다.
     - 재배치 판독을 강화합니다. 짝 재배치의 너비·`pcrel` 을 확인하고, 같은 주소의 주 재배치가 둘이면 거부합니다.
     - 자체 시험: 데이터 더할 값(`_active_u` +4)을 버리면, COMMON 대상을 다른 주소로 풀면, 재배치 없는 명령 낱말 하나를 바꾸면 각각 비교가 실패해야 합니다.

### 871.3 하지 않는 것
- 07 변경, 공통·m68k 덮어쓰기 변경, 머리 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 이전 기록·run 변경, 커밋

### 871.4 한계(미리 적음)
- 바이트가 같아도 원본 소스 표기는 증명되지 않습니다. 나눗셈 표기(`/ 1000`)와 묶음의 자리는 m68k 계획 455 와 원본 바이트에서 추정합니다. Darwin 0.1 의 줄 하나를 쓰므로 반영할 때는 그 고지가 필요합니다(m68k 계획 455 와 같음, AGENTS 의 Darwin 규칙).

### 871.5 codex 검토와 재검증(작업 `klimej9vg`, 2026-11-15)
내 오류(먼저):
1. 초안은 넣은 글에 `m68k` 글자가 남지 않음을 단정한다고 적었습니다. 공통 덮어쓰기 242 행의 `#if !m68k && !sparc` 때문에 성립하지 않으므로, 단정을 넣은 묶음 안의 m68k 전용 글자로 좁혔습니다.
2. 초안의 차이 목록은 머리 16 명령과 `_tick` 둘만 적었습니다. `be,a`/`be`, 타이머 주소·스레드의 레지스터 배정 차이를 빠뜨렸습니다.
3. 초안은 `System` 과 `clock_value` 의 원형을 `kernserv/clock_timer.h` 의 것으로 적었습니다. `KERNEL_PRIVATE` 에서는 그 가지가 쓰이지 않고 `kern/clock.h` 가 쓰입니다(그 파일에 `clock_value` 선언은 없음).

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| `m68k` 없음 단정은 공통 242 행 `#if !m68k && !sparc` 때문에 실패함 | 그 줄을 `sed -n 242p` 로 봄 | ✅ 내 오류 1 |
| 원본 0xf0009df0 `be,a`(`2280000f`)와 객체 +0x24 `be`(`0280000f`); 타이머 주소 `%o1`(0xf0009e2c·0xf0009f14) 대 `%o2`(+0x60·+0x14c); 스레드 `%l3`(0xf0009e8c·0xf0009eb0) 대 `%l1`(+0xc4·+0xe8) | python 으로 열 낱말을 읽어 Capstone 으로 풂 | ✅ 내 오류 2 |
| `_itimerdecr` 지연 슬롯·`_tick` 싣기의 배치가 다름; `_gatherstats` 'L' 은 지역 재배치를 풀면 같음 | `_align.out`·`_dis.out` 의 원본 낱말과 객체 재배치 표 | ✅ |
| `KERNEL_PRIVATE` 에서 `clock_timer.h:19` 가 `kern/clock.h` 를 들이고, `System` 은 그 79 행; `clock_timer.h:37` 의 원형은 쓰이지 않음 | `clock_timer.h` 10–21 행, `grep` `kern/clock.h`(78·79 행, `clock_value` 없음) | ✅ 내 오류 3 |
| 검증기에 재배치 음성 시험(데이터 더할 값, COMMON 대상, 명령 낱말)과 짝 재배치 검사(너비·`pcrel`·중복 주 재배치)가 필요; `verify869.py:175` 의 묶음 처리가 이를 하지 않음 | `verify869.py` 의 `resolve` 를 다시 읽음(짝은 `type == 1` 만 봄, 사전 덮어쓰기) | ✅ 검증기에 더함 |
| `ldd`/`std` 풀이, `__udivdi3` 인자, 그 밖의 수(의존·크기·COMMON/UNDF·자리·29/31/6/6/3·400·176/23/2/20)가 맞음 | 871.1 의 내 python 출력 | ✅(내 출력으로 확인) |
| COMMON 배치는 따로 필요 없음(`l1_sparc.py:108` 이 외부 참조를 이미지 기호 이름으로 풂); 원본 객체의 소유는 증명하지 않음 | `l1_sparc.py` 108 행 부근은 열지 않음. 판정은 실제 비교 결과로 함 | ⚖️ 비교 결과로 확인(한계에 '소유 미증명' 을 적음) |
| Darwin 고지가 필요하고 D030 은 이 파일에 해당하지 않음 | AGENTS 의 Darwin 규칙과 D030(Darwin 전용 파일만) | ✅ 871.4 에 이미 적음 |

### 871.6 결과(2026-11-15; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-kclock-20261115.json`)
내 오류(먼저):
1. 계획 단계의 오류 셋은 871.5 에 적었습니다.
2. 실행 전에 금지 글자 검사를 고쳤습니다. 처음 글은 제가 쓴 머리 줄 설명('the plan 455 m68k form')까지 막았으므로, m68k 표지 글로 좁혔습니다. 계획 글도 함께 고쳤습니다.
3. 871.5 표에 `clock_timer.h:19` 가 `kern/clock.h` 를 들인다고 적었습니다. 19 행은 `#if KERNEL_PRIVATE` 이고 `#import <kern/clock.h>` 는 20 행입니다.
4. 독립 검증기의 첫 항목을 'git HEAD 와 같음' 으로 짰습니다. 공통 덮어쓰기는 아직 git 에 없고(`??`), m68k 덮어쓰기는 이전 작업으로 수정된 상태(` M`)이므로 맞지 않습니다. 탐침 기록의 SHA 와 맞대도록 고쳤습니다.
5. 같은 검증기의 머리 줄 색인이 한 줄 어긋났습니다. 고친 뒤 14/14 입니다.

- **도구**: 새 `m5_sparc_kclock.py`(`stage`·`cmd`·`compare`; 순수 부분 `m68k_blocks`·`sparc_blocks`·`edit`·`unedit`·`symbol_gate`·`obj_symbols`·`manifest_entry`)와 `test_m5_sparc_kclock` 4/4 를 두었습니다. 공유 도구는 바꾸지 않았습니다.
- **스테이지와 run**:
  - `m5p871-stage` 는 `m3p870-stage` 와 경로가 같고, 다른 파일은 `kern_clock.c` 하나입니다(400 줄). 매니페스트에는 m68k 덮어쓰기 SHA 를 적었습니다.
  - run `m5p871-sparc-1` 의 명령은 `m3p815-cc.cmd:409` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 0 B 이고 `output.manifest` 가 맞습니다.
  - 지문은 앞뒤가 같고 §870 과도 같습니다.
- **판정**(미리 정한 기준 모두 충족, `gates_ok`·`supported` 참):
  - 객체(`P871__…`)의 L1 은 **사유 없는 OBJECT_MATCH** 이고, 배치는 `__TEXT,__text` 0xf0009d8c, 1,216 B 입니다.
  - 함수 크기 여덟이 원본과 같습니다(`_hardclock` 484).
  - 기호 관문을 통과했습니다. 텍스트 8 이 같고, COMMON 은 대조 + `_last_hardclock` 8 B, 미정의는 대조 + `__udivdi3`·`_clock_value`(23) 입니다.
  - 871.1 에 적은 뒤쪽 레지스터 배정·배치 차이(`be,a`, `%o1`/`%o2`, `%l3`/`%l1`)도 모두 없어졌습니다. 머리 묶음의 결과였습니다.
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 독립 검증 `scratch/p871/verify871.py`(프로젝트 도구를 들이지 않음) 14 항목이 모두 통과했습니다.
    - 스테이지 글을 공통·m68k 덮어쓰기에서 직접 구성하고, Darwin 0.1 `:171` 의 줄과 머리 정의를 확인했습니다.
    - 명령·stderr·지문을 확인했습니다.
    - 재배치는 엄격하게 풀었습니다(짝 재배치의 너비·`pcrel`, 중복 주 재배치 거부). 데이터 더할 값을 유지하고 COMMON `_last_hardclock` 은 원본 0xf0134a28 로 풀어, `__text` 전체가 원본과 같습니다.
    - 원본의 `call _clock_value`·`call __udivdi3`·`ldd`/`std`, 기호를 확인했습니다.
    - 자체 시험 셋(데이터 더할 값 버림, COMMON 대상 이동, 재배치 없는 낱말 하나 바꿈)이 각각 비교를 실패시킵니다.
- **해석과 한계**:
  - SPARC 183.34 의 `kern_clock` 은 m68k 와 같이 `SIMPLE_CLOCK` 경과 시간을 씁니다(계획 455 꼴). 나눗셈은 C 의 64 비트 나눗셈(`__udivdi3`)입니다.
  - 나눗셈 표기와 묶음 자리는 추정입니다. COMMON `_last_hardclock` 은 이름·크기로 맞췄을 뿐, 원본 링크에서 이 객체가 소유하는지는 증명하지 않았습니다.
  - Darwin 0.1 의 줄 하나를 쓰므로, 반영할 때는 m68k 덮어쓰기와 같이 Darwin 고지가 필요합니다.
- **집계는 바뀌지 않습니다**(07 불변; 176 + 23 + 2, 남은 20). 반영하면 OBJECT_MATCH 177, 남은 19 가 됩니다. 07 반영 꼴은 사용자 결정입니다.

## 872. M5-SPARC-55 — D213: `kern_clock.c` 의 SPARC 꼴(§871 `c01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만)

### 872.1 사실(python·열람; `scratch/p872/_facts.out`)
- **D213**(사용자 확정): `07_kernel/v183.34/sparc/src/bsd/kern/kern_clock.c` = 183.34 공통 덮어쓰기 + §871 `c01` 의 묶음 다섯(Darwin 고지 묶음 포함). 07 본 트리·공통·m68k 덮어쓰기는 바꾸지 않습니다.
- **바탕 파일**(둘 다 커밋 안 된 이전 작업이므로 SHA 로 고정합니다):
  - 공통 덮어쓰기 `07_kernel/v183.34/common/src/bsd/kern/kern_clock.c` 는 351 줄, SHA `495aeed8b527…0269b`, git 에 없는 파일(`??`)입니다. PROVENANCE 1286 행 `nextmach+derived`(D186)입니다.
  - m68k 덮어쓰기 `07_kernel/v183.34/m68k/src/bsd/kern/kern_clock.c` 는 426 줄, SHA `60cfda84…51e0`, 수정된 파일(` M`)입니다. PROVENANCE 1085 행 `nextmach+darwin01`(Darwin `kernel-1.tar.gz` sha256 `0c19349b…`, `darwin01/kernel/bsd/kern/kern_clock.c:171`, APSL 1.0 고지는 파일 안, `07_kernel/LICENSES/APSL-1.0.txt`)입니다.
- **우선순위**: `stage_sparc.py` 의 `OVL` 은 `common` 다음 `sparc` 이고, 나중 파일이 앞 파일을 바꿉니다(D068).
  - 이번에 처음으로 SPARC 덮어쓰기가 공통 덮어쓰기와 같은 경로를 가집니다(지금 `SPARC_C` 열다섯 가운데 공통과 겹치는 것은 0).
  - 이 경우 매니페스트 `replaced` 에 같은 경로가 두 번 적힙니다. m68k 스테이지(계획 822·848 관문의 `m68k-stage-822`·`-848`)에서 `kern_clock.c`·`kern_exit.c` 등이 같은 꼴이고, 최종 파일은 아키텍처 덮어쓰기입니다(python).
- **§871 탐침**: 스테이지 `m5p871-stage` 의 파일(400 줄)에는 `plan 871 (` 글자가 열두 줄(7·9·35·129·133·149·154·157·161·162·216·218 행)에 열세 번 있습니다. 7 행에 SPARC·Darwin 표지가 함께 있습니다(python). 그 밖에 `plan 87` 글자는 없습니다. 객체 `P871__L2_172__kern_clock.o`(`b0a2e145…`)는 사유 없는 OBJECT_MATCH 입니다.
- **`SPARC_C`** 는 열다섯 파일이고, `stage_sparc.py` 의 마지막 계획은 870(관문 36)입니다.
- **집계 기준**(python): `changes_872()` = `changes_870()`(아홉) + §870 의 `changed`, 모두 열입니다. 적용하면 176/23/2/20 이고, 이번 객체를 열한째로 적용하면 177/23/2/19 입니다. `V815__L2_172__kern_clock.o` 는 NOT_MATCH 이고 CBI·L1_RESOLVED 에 없습니다.
- **링크**(가장 새 객체 목록 221):
  - `_clock_value` 는 이미 `time_stamp`·`callout`·`generalFuncs` 가 참조하고, 정의하는 객체는 없습니다(있던 의무).
  - `__udivdi3`(원본 0xf0005df0)는 정의·참조 객체가 없습니다(새 의무, 컴파일러 런타임).
  - `_last_hardclock`(원본 `__common` 0xf0134a28)은 다른 객체에 없습니다.
- 기록 줄 수: PROVENANCE 1312, MODIFICATIONS 847, `v183.34/README.md` 60, DECISIONS 217(D213 기록함). 관문 36.

### 872.2 방법
1. **07 파일**: `kclock_build(common, m68k, n)` 이 공통·m68k 덮어쓰기에서 직접 만듭니다(`stage_sparc.py` 안의 자체 구현, 탐침 도구에 기대지 않음).
   - 두 바탕 파일의 SHA 를 고정해 단정합니다(`KC_COMMON_SHA`·`KC_M68K_SHA`). 'm68k = 공통 + 묶음 다섯' 을 단정하고, §871 과 같은 바꿈을 표지 번호 `n` 으로 합니다.
   - 반영 글은 `kclock_build(공통, m68k, 872)`(400 줄)입니다. 표지 `plan 872 (SPARC)`·`plan 872 (Darwin)` 이 열두 줄에 있습니다.
   - 차이 `06_reconstruction/evidence/sparc-kern_clock.diff` 는 공통 덮어쓰기 대 SPARC 덮어쓰기입니다(`diff -u --label`).
   - `PROVENANCE.tsv` 1 행(1312 → 1313; 일곱 칸; m68k 덮어쓰기 행의 꼴):
     - `nextmach+darwin01`
     - NeXTMach URL·리비전, 공통 덮어쓰기 경유 SHA, Darwin `kernel-1.tar.gz` sha256, D013·D024·D186·D213
     - `mk-108.1/bsd/kern_clock.c; darwin01/kernel/bsd/kern/kern_clock.c:171 (one line)`
     - 고지는 파일 안에 있습니다. `plan 872 (Darwin)` 줄은 Apple APSL 1.0 입니다(고지 묶음은 파일 안, `07_kernel/LICENSES/APSL-1.0.txt`). 작성 줄은 D024 입니다.
     - 편집 설명·근거·링크 의무·차이 파일·덮어쓰기 SHA
     - §871·§872 기록
   - `MODIFICATIONS.md` 1 행(847 → 848). `v183.34/README.md` 46 행에 `kern_clock` 문장과 `__udivdi3` 링크 의무를 더합니다(60 줄 그대로).
   - HANDOFF·STATUS·표준 문서·메모리를 고칩니다.
2. **`stage_sparc.py --plan 872`**:
   - `SPARC_C` 에 `'src/bsd/kern/kern_clock.c': 872`, `STAGE_870`, `KC_*` 를 둡니다.
   - `kclock_build`·`kclock_restore(overlay, common, m68k)`·`kclock_number_back` 을 둡니다. `kclock_number_back` 은 `plan 872 (` → `plan 871 (` 로 바꾸며, 열두 줄 자리와 열세 번 바꿈을 단정합니다.
   - `precheck_872`:
     - 비교 스테이지 `m3p870-stage` 와 경로가 같고, 다른 파일은 `kern_clock.c` 하나입니다.
     - 덮어쓰기 = `kclock_build(공통, m68k, 872)` 이고, 번호를 되돌린 글이 고정된 §871 스테이지 파일과 바이트째 같아야 합니다.
     - 출처가 SPARC 덮어쓰기여야 합니다.
   - 관문: 870 관문 36 개 + `sparc870`, 모두 37 개(`((870, STAGE_870),)` 를 `PLAN >= 872` 로). 선택 두 곳, 허용 목록, 머리 설명을 고칩니다. 스테이지는 `m3p872-stage` 입니다.
   - 공통 덮어쓰기의 `check_derived` 는 그대로 돕니다(공통 파일은 먼저 복사되고 SPARC 파일이 바꿈).
3. **run** `m3p872-cc`: `m3p815-cc.cmd:409` 에서 `-o` 만 `stage/V872__L2_172__kern_clock.o` 로 바꿉니다. 지문은 앞뒤를 뜨고(§871 지문과 같아야 함), LOCK 을 보고, `collect` 합니다.
4. **판정**(미리 정함; `m5_sparc_kclock.py` 에 `adopt-cmd`·`adopt-compare`·`changes_872` 를 둡니다. 탐침 상수·동작은 그대로입니다):
   - run 무결성, 종료 0, stderr 0 B(§871 run 과 같음), `tools.actual` 이 §871 run·`m3p832-cc` 와 같음.
   - 새 객체가 §871 객체와 파일째 같음.
   - L1 사유 없는 OBJECT_MATCH, 배치 0xf0009d8c.
   - 매니페스트(계획 872, 사전 검사 3, 출처, `replaced` 에 `kern_clock.c` 두 번), 관문 37(§870 이름 + `sparc870`), PROVENANCE(`nextmach+darwin01`, Darwin sha256, D213)·MODIFICATIONS.
   - 재집계 176/23/2/20 → 177/23/2/19.
   - 기록 `09_validation/reconstruction/m5-sparc-kclock-adopt-20261115.json`(소비 기록·도구 해시·한계). 두 번 돌려 같아야 합니다.
   - 합성 시험:
     - `kclock_restore`: 누락·중복·표지 열두 줄 각각 변조, 계산 묶음(나눗셈 줄)·선언 줄 변조, 묶음 옮김, 표지 없는 줄 변조, 추가 표지, 탐침 꼴, 표지 글 변경, 공통 또는 m68k 덮어쓰기 변경(SHA 고정) 거부.
     - 번호 되돌림 = 고정 탐침, `SPARC_C` 872 문턱.
     - `precheck_872` 음성 시험 여섯 가지.
     - 재집계 시험(§870 변경 빠짐·두 번), `manifest_entry`.
   - 회귀(출력은 `scratch/p872/` 에만): §837…§870 `adopt-compare` 열다섯, §854…§866 `compare` 일곱, §868 `compare`, §869 `compare869`, §871 `compare`, 모두 스물다섯이 도구 SHA 칸 말고 기록과 같아야 합니다.
   - 독립 검증 `scratch/p872/verify872.py`:
     - 프로젝트 도구를 들이지 않습니다. 재집계는 명시 목록으로, 기록 검사는 백업 앞부분 + 첫 행으로 합니다.
     - 덮어쓰기를 직접 구성하고, 고정 §871 스테이지와 번호 열두 줄만 다름을 확인합니다. 차이 파일을 재생성합니다.
     - 스테이지·명령·stderr·지문·매니페스트(중복 `replaced` 포함)를 확인합니다.
     - 객체 = §871 객체이고, 엄격한 재배치 판독으로 원본과 같습니다.
     - 자체 재집계, 관문 37 을 확인합니다.
     - 가장 새 객체 목록(832 + 834…872)에 키 중복·예상 밖 키가 없어야 합니다. `__udivdi3` 를 참조하는 것은 `kern_clock` 하나이고 정의는 없습니다(링크 의무).
     - `verify871`·`verify870` 이 그대로 통과하는지 봅니다(`verify871` 은 `verify870` 을 부르지 않음).

### 872.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, 머리 변경, 이전 기록·run·스테이지 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 872.4 codex 검토와 재검증(작업 `kciknrwgt`, 2026-11-15)
내 오류(먼저):
1. 초안은 표지를 '열두 자리' 로만 적었습니다. 7 행에 표지가 둘 있어 글자는 열세 번 나오므로, 줄 자리 열둘과 바꿈 열셋을 따로 단정합니다.
2. 초안의 독립 검증은 `verify871` 만 다시 돌렸습니다. `verify871` 은 `verify870` 을 부르지 않으므로 둘 다 돌립니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 표지가 있는 줄은 12, `plan 871 (` 는 13 회; 7 행에 둘 | python: `count` 13, 줄 12, 7 행 2 회 | ✅ 내 오류 1 |
| `verify871` 은 `verify870` 을 부르지 않으니 함께 돌려야 함(§870 선례 `verify870.py:297`) | `grep` 으로 `verify870.py` 298 행(869·868·867 을 부름)과 `verify871.py` 에 부르는 줄 없음을 확인 | ✅ 내 오류 2 |

### 872.5 결과(2026-11-15; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-kclock-adopt-20261115.json`)
내 오류(먼저):
1. 계획 단계의 오류 둘은 872.4 에 적었습니다.
2. 구현에서 `kclock_build` 가 `hashlib` 을 썼는데, `stage_sparc.py` 는 그것을 들이지 않습니다. 첫 시험에서 `NameError` 로 드러나, 함수 안에서 들이도록 고쳤습니다(모듈 머리는 그대로).

- **07 파일**:
  - `07_kernel/v183.34/sparc/src/bsd/kern/kern_clock.c`(400 줄, SHA `fd40d53e…`)는 `kclock_build(공통, m68k, 872)` 입니다.
    - 공통 덮어쓰기보다 49 줄 깁니다.
    - 표지 `plan 872 (SPARC)`·`plan 872 (Darwin)` 는 열두 줄에 열세 번 있습니다.
    - 고정된 §871 스테이지 파일과는 표지 번호만 다릅니다. APSL 고지 묶음은 m68k 덮어쓰기와 같이 파일 안에 있습니다.
  - 차이는 공통 덮어쓰기 대비 `06_reconstruction/evidence/sparc-kern_clock.diff`(81 줄)입니다.
  - 기록을 고쳤습니다.
    - `PROVENANCE.tsv` 1313 줄: `nextmach+darwin01`, 일곱 칸, 공통·m68k SHA, Darwin sha256, D213, APSL, `__udivdi3` 링크 의무.
    - `MODIFICATIONS.md` 848 줄, `DECISIONS.md` D213(217 줄).
    - `v183.34/README.md` 46 행에 `kern_clock` 문장(공통 덮어쓰기를 가리는 첫 SPARC 덮어쓰기)을 더했습니다(60 줄 그대로).
  - 07 본 트리·공통·m68k 덮어쓰기는 그대로입니다. 두 덮어쓰기의 SHA 는 고정한 값과 같습니다.
- **도구**:
  - `stage_sparc.py --plan 872` 를 고쳤습니다.
    - `SPARC_C` 에 등록하고 `STAGE_870`·`KC_*`(두 바탕 SHA 고정)를 두었습니다.
    - `kclock_build`·`kclock_restore`·`kclock_number_back`(줄 열둘·바꿈 열셋)·`precheck_872` 를 두었습니다.
    - 관문 `sparc870`, 선택·허용 목록, 머리 설명을 고쳤습니다.
  - `m5_sparc_kclock.py` 에 `adopt-cmd`·`adopt-compare`·`changes_872` 를 더했습니다.
  - 시험은 `test_stage_sparc` 24/24 입니다.
    - `kclock_restore` 는 누락·중복·표지 열두 줄 각각·나눗셈 줄·선언 줄·묶음 옮김·표지 없는 줄·추가 표지·탐침 꼴·표지 글·공통 또는 m68k 덮어쓰기 변경을 거부합니다.
    - 번호를 되돌린 글 = 고정 탐침이고, 872 문턱을 시험합니다. 공통 쪽 `overlay_kind` 는 여전히 `common` 입니다.
    - `precheck_872` 음성 시험 여섯 가지를 둡니다.
  - `test_m5_sparc_kclock` 은 5/5 입니다. 그 밖의 SPARC 시험도 모두 통과했습니다.
- **스테이지·관문**:
  - `m3p872-stage` 를 만들었습니다(파일 891, 사전 검사 3/3).
  - `replaced` 40 개 가운데 `kern_clock.c` 가 두 번(공통, 그다음 SPARC) 있고, 최종 출처는 SPARC 덮어쓰기입니다.
  - 관문 37 개가 모두 참이고, 이름 집합은 §870 이름 + `sparc870` 입니다.
- **run** `m3p872-cc`: 명령은 `m3p815-cc.cmd:409` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 0 B 이고 `output.manifest` 가 맞습니다. 지문은 앞뒤가 같고 §871 과도 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`):
  - 새 객체 `V872__L2_172__kern_clock.o` 가 §871 객체와 파일째 같습니다(`b0a2e145…`).
  - L1 은 사유 없는 OBJECT_MATCH 이고, 배치는 0xf0009d8c 입니다.
- **집계.** OBJECT_MATCH 176 → **177**(`kern_clock`) + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2 입니다. 남은 것은 **19** 입니다.
- **링크 의무**(가장 새 객체 목록 221, 반영 run 17):
  - `__udivdi3` 는 `kern_clock` 만 참조하고 정의 객체가 없습니다(새 의무).
  - `_clock_value` 는 정의 객체가 없습니다(있던 의무).
  - `_last_hardclock` 은 `kern_clock` 의 COMMON 하나뿐입니다.
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 회귀 스물다섯이 모두 도구 SHA 칸 말고 기록과 같습니다. §837…§870 `adopt-compare` 열다섯, §854…§866 `compare` 일곱, §868 `compare`, §869 `compare869`, §871 `compare` 입니다.
  - 독립 검증 `scratch/p872/verify872.py`(프로젝트 도구를 들이지 않음, 엄격한 재배치 판독) 17 항목이 모두 통과했습니다. `verify871` 14/14·`verify870` 18/18 도 그대로 통과합니다.
- **한계**:
  - 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다. 나눗셈 표기와 묶음 자리는 추정입니다.
  - `_last_hardclock` 은 이름·크기로만 맞췄고, 원본 링크에서 이 객체가 소유하는지는 증명하지 않았습니다.
  - m68k·x86 은 컴파일하지 않았고, 그 스테이지가 그대로임을 관문으로 보였습니다.

## 873. M5-SPARC-56 — `vfs_dnlc` 의 SPARC 꼴: 큐 도우미 넷을 `static inline`(m68k 계획 462·§794 의 1997 꼴) SPARC 탐침(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만)

### 873.1 사실(python; `scratch/p873/_facts.out`(4 행의 '스테이지 = 07 아님' 은 경로를 잘못 조립한 출력이므로 `_facts_fix.out` 으로 바로잡음)·`_orig.out`, §794 기록 `09_validation/reconstruction/m0-sparc-vfsdnlc-p794-20261112.json`)
- **§794 의 진단**: m68k 덮어쓰기의 참 쪽(`static inline`)만 고른 진단 소스를 V2(`-g -O2 -fno-omit-frame-pointer`)로 컴파일했고, `vfs_dnlc` 가 OBJECT_MATCH(`__text` 2,304 B, `inl_V2` 객체 `2d0d3240…`)였습니다.
  - 그 명령(`08_build/runs/m0p794-d1/run.cmd` 의 둘째 `RUN`)은 실제 줄 `m3p815-cc.cmd:70` 과 소스·출력 경로만 다릅니다(python `shlex`·`difflib`; 옵션·포함 경로·정의는 같음).
  - 스테이지는 `m0p794-stage` 이고, 의존 45 개 가운데 `vm_pager.h` 하나만 지금 스테이지와 다릅니다. 계획 832 공통 덮어쓰기가 `#if !m68k && !sparc` / `#else` 로 `boolean_t vm_pager_deallocate();` 선언을 더한 것입니다.
  - §794 의 대조 객체(`ctl_V2`)는 지금 대조와 SHA 가 같습니다(`e75f23f5…`).
  - 그러므로 이번 탐침은 같은 꼴을 지금 스테이지·SPARC 소스 경로(07 덮어쓰기 꼴)로 다시 확인하는 것입니다.
- **소스**: SPARC 는 07 본 파일 `07_kernel/src/bsd/kern/vfs_dnlc.c` 를 컴파일합니다.
  - 506 줄, SHA `6e11f237…`, git 에서 바뀌지 않음.
  - 공통·SPARC 덮어쓰기는 없습니다. m68k 덮어쓰기(계획 462, 522 줄, SHA `3fac929c…`, git 에서 바뀌지 않음)는 SPARC 에 쓰이지 않습니다.
  - `m3p872-stage` 의 파일은 07 본 파일과 같습니다.
- **m68k 계획 462**: 07 55·71·82·92 행의 `static`(`insque2`·`remque2`·`nc_insque`·`nc_remque` 앞)을 각각 `#if\tm68k\t/* plan 462 (m68k) begin: queue helper inlined in the m68k original (-O2) */` / `static inline` / `#else\t/* plan 462 (m68k) end */` / `static` / `#endif\t/* plan 462 (m68k) */` 로 감쌉니다(넷 × 4 = 16 줄, python 522 − 506).
- **지금 SPARC 객체** `V815__`·`V832__L2_130__vfs_dnlc.o`(같은 SHA `e75f23f5…`; 의존 45 개가 `m3p832-stage`·`m3p872-stage` 에서 같음):
  - `__text` 2,256 B · `__data` 28 B 입니다.
  - 함수 15 개: 정적 6(`_insque2` 32, `_remque2` 36, `_nc_insque` 36, `_nc_remque` 36, `_dnlc_rm` 156, `_dnlc_search` 244)과 외부 9 입니다.
  - L1 `NOT_MATCH`(사유 `__TEXT,__text: unverified`; `__DATA,__data` 는 기호로 0xf010c090).
- **원본** `sparc-070` [0xf00256b4, 0xf0025fb4) = 2,304 B. 함수 11 개입니다: 외부 9(`_dnlc_init` 168, `_dnlc_enter` 588, `_dnlc_lookupSymLink` 88, `_dnlc_enterSymLink` 224, `_dnlc_lookup` 328, `_dnlc_remove` 112, `_dnlc_purge` 140, `_dnlc_purge_vp` 120, `_dnlc_purge1` 92)와 이름 없는 둘(200·244). 객체의 큐 도우미 넷이 원본에는 없고, 쓰는 함수가 더 깁니다. 이름 없는 200 B 는 `_dnlc_rm`(객체 156)이 인라인으로 커진 것으로 봅니다.
- **기호**(대조): SECT 16(텍스트 외부 9 + 지역 6, 데이터 외부 `_doingcache` 0), COMMON 5(`_nc_hash` 512, `_nc_lru` 16, `_ncache` 8, `_ncsize` 8, `_ncstats` 40), UNDF 8.
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:70`(`-c`; 71 행은 `-M`). 대조 stderr `m3p832-cc/out/_log/68.err` 는 0 B 입니다.
- **집계**(python, §872 까지): 177/23/2, 남은 19. `V815__L2_130__vfs_dnlc.o` 는 NOT_MATCH 이고 CBI·L1_RESOLVED 에 없습니다. LOCK 은 없습니다.

### 873.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_vfsdnlc.py`; 07 변경 없음)
1. **변형**(실행 전 고정, 하나): `d01` = m68k 계획 462 의 표지 넷을 SPARC 로 옮긴 꼴(522 줄).
   - 표지 줄의 `m68k` → `sparc`, `plan 462 (m68k)` → `plan 873 (SPARC)`, `the m68k original` → `the SPARC original` 로 바꿉니다.
   - 도구의 `edit(main, m68k)` 는 m68k 덮어쓰기에서 표지 묶음을 떼면 07 본 파일임을 먼저 단정합니다(자리 55·71·82·92, 줄 수). 바꾼 표지 줄 수(16 줄 가운데 8 줄의 `#if`·`#else` 글, 4 줄의 `#endif`)를 단정하고, 결과에 `m68k` 글자가 없음을 단정합니다. 07 본 파일에는 `m68k`·`sparc` 글자가 없습니다(python 으로 확인 예정).
   - 이 꼴은 m68k 와 SPARC 에 같은 소스 요인(`static inline`)이고, x86 원본(`-O3`)은 07 본 파일 꼴(`static`)로 맞았습니다(계획 184).
2. **스테이지** `m5p873-stage` = `m3p872-stage` 사본 + `vfs_dnlc.c` 한 파일만(단정, 매니페스트).
3. **run** `m5p873-sparc-1`: `m3p815-cc.cmd:70` 에서 `-o` 만 `stage/P873__L2_130__vfs_dnlc.o` 로 바꿉니다. 지문은 앞뒤를 뜨고(§872 지문과 같아야 함), LOCK 을 보고, `collect` 합니다.
4. **판정**(미리 정함):
   - 관문: run 무결성, 종료 0, stderr 0 B(대조와 같음), `tools.actual` 이 `m3p832-cc` 와 같음, 대조 객체·이미지 SHA.
   - 기호 관문(대조와 이름으로):
     - 텍스트 외부 9 이름·결합이 같습니다.
     - 지역 텍스트는 `_dnlc_rm`·`_dnlc_search` 둘만 남고(비외부), 큐 도우미 넷은 없어집니다. 자리와 크기를 명시합니다: `_dnlc_rm` 은 오프셋 1,860·크기 200, `_dnlc_search` 는 2,060·244(원본 이름 없는 함수 0xf0025df8·0xf0025ec0, python). 기호표 차례(search, rm)와 코드 차례(rm, search)는 다릅니다.
     - 데이터 외부 `_doingcache` 0, COMMON 5(이름·크기), 미정의 8(이름·결합)이 같습니다. 절은 `__text`·`__data` 둘, 이름 중복 없음.
   - 지지:
     - `compare()`(배치는 기호로)가 사유 없는 OBJECT_MATCH 이고, `__text` 2,304 B 가 0xf00256b4, `__data` 28 B 가 0xf010c090 입니다.
     - 함수 11 개의 크기가 원본 차례와 같습니다(지역 둘은 이름 없는 200·244 자리).
   - 지지 안 되면 함수별 차이와 정렬을 남기고 다시 계획합니다.
5. **m68k·x86 은 컴파일하지 않습니다.** 07 반영 꼴(SPARC 덮어쓰기 또는 공통 덮어쓰기)은 사용자 결정입니다. 탐침이 지지돼도 반영·집계는 바꾸지 않습니다.
6. **기록** `09_validation/reconstruction/m5-sparc-vfsdnlc-20261115.json`. 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험(`test_m5_sparc_vfsdnlc.py`):
     - 편집 자리·줄 수, m68k 표지 묶음과 같은 자리, `unedit` 으로 07 본 파일을 봅니다.
     - 앵커·m68k 덮어쓰기 변조 거부를 봅니다.
     - 기호 관문 거부: 텍스트 결합, 도우미가 남음, 지역 이름 바뀜, **두 지역 함수의 자리 맞바꿈**, COMMON 크기, 미정의 더함·결합, 다른 절.
     - `manifest_entry` 를 봅니다.
   - 독립 검증 `scratch/p873/verify873.py`(§872 검증기의 엄격한 재배치 판독; 프로젝트 도구를 들이지 않음; 재집계 없음):
     - 스테이지 글을 직접 구성합니다. 명령·stderr·지문을 봅니다.
     - 재배치를 풀어 `__text`(0xf00256b4)·`__data`(0xf010c090) 전체가 원본과 같아야 합니다(데이터 더할 값 유지, 외부 호출 0).
     - 재배치 판독을 더 강화합니다. 주 재배치 주소가 4 로 나뉘고 절 안에 있어야 하며, 모든 주 재배치가 비교에서 쓰였음을 단정합니다.
     - 자체 시험 다섯 가지가 각각 실패해야 합니다: 데이터 더할 값 버림, 외부 대상 이동, 낱말 바꿈, 어긋난 주소(1)의 재배치 더함, 절 끝 주소의 재배치 더함.
     - §794 진단 객체(`inl_V2`)와 이번 객체의 절 바이트를 비교해 적습니다(같거나 다름; 판정에는 쓰지 않음).

### 873.3 하지 않는 것
- 07 변경, 공통·m68k 덮어쓰기 변경, 머리 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 이전 기록·run 변경, 커밋

### 873.4 한계(미리 적음)
- 바이트가 같아도 원본 소스 표기(`static inline` 의 자리·표기)는 증명되지 않습니다. 이 꼴은 m68k 계획 462·§794 의 추정을 SPARC 줄로 다시 시험하는 것입니다.

### 873.5 codex 검토와 재검증(작업 `km50mvw95`, 2026-11-15)
내 오류(먼저):
1. 초안은 §794 진단이 'x86 줄에서 옵션만 바꿔' 실제 SPARC 줄로는 시험하지 않았다고 적었습니다. 실제로는 소스·출력 경로만 다른 같은 줄이었습니다. 스테이지 차이는 `vm_pager.h` 하나입니다.
2. 초안의 기호 관문은 두 지역 함수의 자리·크기를 묶지 않아, 맞바꾸어도 통과할 수 있었습니다.
3. 사실 파일 `_facts.out` 4 행('스테이지 = 07 아님')은 제가 경로를 잘못 조립한 출력이었습니다(`_facts_fix.out` 으로 바로잡음).
4. 이어받은 검증기의 재배치 판독은 어긋나거나 절 밖에 있는 주 재배치를 조용히 넘겼습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| §794 명령은 실제 줄 70 과 소스·출력 경로만 다름 | python `shlex`·`difflib`: 두 `replace`(소스, 출력)뿐 | ✅ 내 오류 1 |
| 스테이지 차이는 쓰이지 않는 `vm_pager_deallocate` 선언 하나; §794 대조 = 지금 대조 | python: 의존 45 개 해시 비교 → `vm_pager.h` 하나, `unified_diff` 로 세 줄 확인; §794 기록 `ctl_V2` SHA `e75f23f5…` = 지금 대조 | ✅(그 선언이 쓰이지 않는다는 판단은 탐침 결과로 확인) |
| 지역 기호 관문에 자리·크기 결합 필요(`_dnlc_rm` 1,860·200, `_dnlc_search` 2,060·244); 맞바꿔도 OBJECT_MATCH 였음 | python: 원본 이름 없는 함수 0xf0025df8·0xf0025ec0 의 오프셋 1,860·2,060, 크기 200·244(`_orig.out`). 맞바꿈 실험은 다시 하지 않음 | ✅ 내 오류 2(관문에 명시, 시험 추가) |
| 검증기가 어긋난·절 끝 주 재배치를 무시함(`verify872.py:176`) | `verify872.py` 의 `resolve` 를 다시 읽음: 낱말 자리 `k` 만 돌며 `prim` 을 찾고, 남은 `prim` 을 검사하지 않음 | ✅ 내 오류 4(판독·자체 시험 추가) |
| `_facts.out:4` 가 틀림 | 바른 경로로 다시 셈 → 같음 | ✅ 내 오류 3 |
| `inl_V2` 를 풀면 원본 두 절과 모두 같음 | §794 기록 `inl_V2` 의 `OBJECT_MATCH`·함수 MATCH 11 개를 열어 봄 | ✅(판정에는 이번 탐침만 씀) |

### 873.6 결과(2026-11-15; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-vfsdnlc-20261115.json`)
내 오류(먼저):
1. 계획 단계의 오류 넷은 873.5 에 적었습니다.
2. 구현에서 기호 관문에 아무 일도 하지 않는 조건(`for k in ()`)을 남겼다가, 실행 전에 지웠습니다.

- **도구**: 새 `m5_sparc_vfsdnlc.py`(`stage`·`cmd`·`compare`; 순수 부분 `groups`·`edit`·`unedit`·`symbol_gate`·`obj_symbols`·`manifest_entry`)와 `test_m5_sparc_vfsdnlc` 4/4 를 두었습니다. 시험은 두 지역 함수의 자리 맞바꿈 거부를 포함합니다. 공유 도구는 바꾸지 않았습니다.
- **스테이지와 run**:
  - `m5p873-stage` 는 `m3p872-stage` 와 경로가 같고, 다른 파일은 `vfs_dnlc.c` 하나입니다(522 줄).
  - run `m5p873-sparc-1` 의 명령은 `m3p815-cc.cmd:70` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 0 B 이고 `output.manifest` 가 맞습니다.
  - 지문은 앞뒤가 같고 §872 와도 같습니다.
- **판정**(미리 정한 기준 모두 충족, `gates_ok`·`supported` 참):
  - 객체(`P873__…`)의 L1 은 **사유 없는 OBJECT_MATCH** 입니다. 배치는 `__TEXT,__text` 0xf00256b4·`__DATA,__data` 0xf010c090 이고, 절은 2,304·28 B 입니다.
  - 함수 11 개의 크기가 원본 차례와 같고, 지역 둘은 `_dnlc_rm` 1,860·200, `_dnlc_search` 2,060·244 자리입니다. 큐 도우미 넷의 기호는 없어졌습니다.
  - 진단으로, 절 바이트가 §794 `inl_V2` 객체와 같습니다.
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 독립 검증 `scratch/p873/verify873.py`(프로젝트 도구를 들이지 않음) 13 항목이 모두 통과했습니다.
    - 07·m68k 덮어쓰기 불변, 스테이지 글 직접 구성(m68k 덮어쓰기와 표지 열두 줄만 다름), 명령·stderr·지문을 확인했습니다.
    - 재배치를 엄격하게 풀었습니다. 짝 재배치의 너비·`pcrel`, 중복 거부에 더해, 주 재배치가 4 로 나뉘고 절 안에 있으며 모두 쓰였음을 봤습니다. 그 결과 `__text`·`__data` 전체가 원본과 같습니다.
    - 지역 기호 자리와 COMMON·미정의를 확인했습니다.
    - 자체 시험 다섯 가지(데이터 더할 값 버림, 외부 대상 `_nc_hash` 이동, 낱말 바꿈, 어긋난 주소 1 의 재배치, 절 끝 주소의 재배치)가 각각 비교를 실패시킵니다.
- **해석과 한계**:
  - SPARC 183.34 의 `vfs_dnlc` 는 m68k 와 같이 큐 도우미 넷을 `static inline` 으로 둔 꼴입니다(§794 의 진단과 같은 결론을 지금 스테이지로 다시 확인).
  - x86 은 07 본 파일 꼴(`static`, `-O3`)로 맞았으므로, 이 차이는 `-O2` 빌드에서 드러나는 소스 표기입니다.
  - 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다.
- **집계는 바뀌지 않습니다**(07 불변; 177 + 23 + 2, 남은 19). 반영하면 OBJECT_MATCH 178, 남은 18 이 됩니다. 07 반영 꼴은 사용자 결정입니다.

## 874. M5-SPARC-57 — D214: `vfs_dnlc.c` 의 SPARC 꼴(§873 `d01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만)

### 874.1 사실(python·열람; `scratch/p874/_facts.out`)
- **D214**(사용자 확정): `07_kernel/v183.34/sparc/src/bsd/kern/vfs_dnlc.c` = 07 본 파일 + 표지 16 줄(§873 `d01`). 공통 덮어쓰기는 만들지 않습니다. m68k 는 계획 462 덮어쓰기를 그대로 쓰고, 07 본 트리는 바꾸지 않습니다. 선례는 §867(07 본 파일에서 직접 만드는 SPARC 덮어쓰기)입니다.
- **07 본 파일** `07_kernel/src/bsd/kern/vfs_dnlc.c`(506 줄, SHA `6e11f237…`, git 에서 바뀌지 않음; PROVENANCE 행 `nextmach`, NeXTMach `f6bdb9c3…` `mk-108.1/bsd/vfs_dnlc.c`, 고지는 파일 안, 작성 줄 D024). m68k 덮어쓰기 행도 `nextmach` 입니다.
- **§873 탐침**:
  - 스테이지 `m5p873-stage` 의 파일(522 줄)에는 `plan 873 (` 글자가 열두 줄(55·57·59·75·77·79·90·92·94·104·106·108 행)에 열두 번 있고, 그 밖에 `plan 87` 글자는 없습니다.
  - 객체 `P873__L2_130__vfs_dnlc.o`(`dbe819fa…`)는 사유 없는 OBJECT_MATCH 입니다.
- **SPARC 덮어쓰기 트리** `src/bsd/kern/` 에는 `kern_uname.c`·`init_main.c`·`kern_clock.c` 가 있고 `vfs_dnlc.c` 는 없습니다. 공통 덮어쓰기에도 없습니다. `SPARC_C` 는 열여섯 파일이고, 마지막 계획은 872(관문 37)입니다.
- **집계 기준**(python): `changes_874()` = `changes_872()`(열) + §872 의 `changed`, 모두 열하나입니다. 적용하면 177/23/2/19 이고, 이번 객체를 열두째로 적용하면 178/23/2/18 입니다.
- **링크**: 미정의 기호는 대조와 이름·결합까지 같습니다(§873 관문). 새 링크 의무는 없습니다.
- 기록 줄 수: PROVENANCE 1313, MODIFICATIONS 848, `v183.34/README.md` 60, DECISIONS 218(D214 기록함). 관문 37.

### 874.2 방법
1. **07 파일**: `vfsdnlc_build(main, n)` 이 07 본 파일에서 직접 만듭니다(`stage_sparc.py` 안의 자체 구현).
   - 표지 글은 §873 과 같고 번호만 다릅니다. 반영 글은 `vfsdnlc_build(07, 874)`(522 줄)입니다.
   - 단정: 앵커(55·71·82·92 행 `static`, 그 다음 줄 함수 이름), 표지 줄 자리 열둘과 글자 열두 번, `vfsdnlc_build(07, 873)` = 고정된 §873 스테이지 파일.
   - 차이 `06_reconstruction/evidence/sparc-vfs_dnlc.diff`.
   - `PROVENANCE.tsv` 1 행(1313 → 1314; 일곱 칸; m68k 덮어쓰기 행의 꼴):
     - `nextmach`
     - NeXTMach URL·리비전, 07 본 파일 경유 SHA, D013·D024·D214
     - `mk-108.1/bsd/vfs_dnlc.c`
     - 고지는 파일 안에 있습니다. 새로 쓴 것은 표지 16 줄입니다(D024).
     - 편집 설명·근거·차이 파일·덮어쓰기 SHA
     - §873·§874 기록
   - `MODIFICATIONS.md` 1 행(848 → 849). `v183.34/README.md` 46 행에 문장 하나를 더합니다(60 줄 그대로). HANDOFF·STATUS·표준 문서·메모리를 고칩니다.
2. **`stage_sparc.py --plan 874`**:
   - `SPARC_C` 에 `'src/bsd/kern/vfs_dnlc.c': 874`, `STAGE_872`, `VD_*` 를 둡니다.
   - `vfsdnlc_build`·`vfsdnlc_restore`·`vfsdnlc_number_back`(줄 자리 열둘·바꿈 열둘 단정)·`precheck_874` 를 둡니다. 사전 검사는 비교 스테이지 `m3p872-stage`, 다른 파일 하나, build·번호 되돌림 = 고정 탐침, 출처를 봅니다.
   - 관문: 872 관문 37 + `sparc872`, 모두 38 개. 선택 두 곳, 허용 목록, 머리 설명을 고칩니다. 스테이지는 `m3p874-stage` 입니다.
3. **run** `m3p874-cc`: `m3p815-cc.cmd:70` 에서 `-o` 만 `stage/V874__L2_130__vfs_dnlc.o` 로 바꿉니다. 지문은 앞뒤를 뜹니다(§873 지문과 같아야 함).
4. **판정**(미리 정함; `m5_sparc_vfsdnlc.py` 에 `adopt-cmd`·`adopt-compare`·`changes_874`):
   - run 무결성, 종료 0, stderr 0 B(§873 run 과 같음), `tools.actual` 이 §873 run·`m3p832-cc` 와 같음.
   - 새 객체가 §873 객체와 파일째 같음. L1 사유 없는 OBJECT_MATCH, 배치 0xf00256b4·0xf010c090.
   - 매니페스트(계획 874, 사전 검사 3, 출처), 관문 38(§872 이름 + `sparc872`), PROVENANCE·MODIFICATIONS.
   - 재집계 177/23/2/19 → 178/23/2/18.
   - 기록 `09_validation/reconstruction/m5-sparc-vfsdnlc-adopt-20261115.json`(소비 기록·도구 해시·한계). 두 번 돌려 같아야 합니다.
   - 합성 시험:
     - `vfsdnlc_restore`: 누락·중복·표지 열두 줄 각각·`static inline` 줄 넷 각각 변조, 묶음 옮김, 표지 없는 줄 변조, 추가 표지, 탐침 꼴, 표지 글 변경, build 앵커, 07 변경 거부.
     - 번호 되돌림 = 고정 탐침, 874 문턱.
     - `precheck_874` 음성 시험 여섯 가지.
     - `changes_874` 재집계 시험, `manifest_entry`.
   - 회귀(출력은 `scratch/p874/`): §837…§872 `adopt-compare` 열여섯, §854…§866 `compare` 일곱, §868·§871·§873 `compare`, §869 `compare869`, 모두 스물일곱이 도구 SHA 칸 말고 기록과 같아야 합니다.
   - 독립 검증 `scratch/p874/verify874.py`:
     - §873 의 강화된 재배치 판독을 씁니다(주소 정렬·범위·소비).
     - 덮어쓰기를 직접 구성하고, 고정 탐침과 번호 열두 줄만 다름을 확인합니다. 차이 파일을 재생성합니다.
     - 스테이지·명령·stderr·지문·매니페스트를 확인합니다. 객체 = §873 객체이고 원본과 같아야 합니다.
     - 자체 재집계(명시 목록 스물), 관문 38, 기록(백업 앞부분 + 첫 행; DECISIONS D214)을 확인합니다.
     - 가장 새 객체 목록(832 + 834…874, 221)에 키 중복·예상 밖 키가 없어야 합니다.
     - `verify873`·`verify872` 가 그대로 통과하는지 봅니다.

### 874.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, 머리 변경, 이전 기록·run·스테이지 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 874.4 codex 검토와 재검증(작업 `k1uofdgk0`, 2026-11-15)
내 오류(먼저): codex 가 찾은 구체적 문제는 없습니다. 이 절 초안에서 새로 찾은 내 오류도 없습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 874.1 의 사실·재집계·회귀 범위(스물일곱, `probe3 --plan 836`·`compare869` 포함)가 맞음 | 874.1 의 내 python 출력(`_facts.out`)과 §872 회귀 목록 | ✅(내 출력으로 확인) |
| m68k 트리는 `stage_m68k.py:50` 의 `OVL` 로 따로 쌓여 SPARC 덮어쓰기를 보지 않음 | 그 줄을 열어 봄(`common`, `m68k`) | ✅ |
| `nextmach` 분류는 `PROVENANCE.tsv:1092`(m68k `vfs_dnlc`)와 맞음 | 그 줄을 열어 봄(`nextmach`) | ✅ |
| 앞 계획의 SPARC 스테이지 매니페스트를 읽기 전용 모의로 재현함 | 열지 않음. 실제 관문 run 으로 판정 | ⏭️(관문 결과로 확인) |

### 874.5 결과(2026-11-15; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-vfsdnlc-adopt-20261115.json`)
내 오류(먼저): 구현에서 반영 비교 코드를 §872 도구에서 글 바꾸기로 옮기려다, 같은 글이 두 번 나오는 곳에서 단정이 멈췄습니다(산출물 없음). 그 방식을 버리고 같은 짜임의 코드를 직접 썼습니다. 그 밖에 새로 찾은 내 오류는 없습니다.

- **07 파일**:
  - `07_kernel/v183.34/sparc/src/bsd/kern/vfs_dnlc.c`(522 줄, SHA `b6a6536d…`)는 `vfsdnlc_build(07, 874)` 입니다.
    - 표지 `plan 874 (SPARC)` 12 줄과 `static inline` 4 줄을 담습니다.
    - 고정된 §873 스테이지 파일과는 표지 번호만 다릅니다.
  - 차이는 `06_reconstruction/evidence/sparc-vfs_dnlc.diff`(50 줄)입니다.
  - 기록을 고쳤습니다.
    - `PROVENANCE.tsv` 1314 줄(`nextmach`, 일곱 칸, D214).
    - `MODIFICATIONS.md` 849 줄, `DECISIONS.md` D214(218 줄).
    - `v183.34/README.md` 46 행에 문장 하나를 더했습니다(60 줄 그대로).
  - 07 본 트리·m68k 덮어쓰기는 그대로이고, 공통 덮어쓰기는 없습니다.
- **도구**:
  - `stage_sparc.py --plan 874` 를 고쳤습니다.
    - `SPARC_C` 에 등록하고 `STAGE_872`·`VD_*` 를 두었습니다.
    - `vfsdnlc_build`·`vfsdnlc_restore`·`vfsdnlc_number_back`·`precheck_874` 를 두었습니다.
    - 관문 `sparc872`, 선택·허용 목록, 머리 설명을 고쳤습니다.
  - `m5_sparc_vfsdnlc.py` 에 `adopt-cmd`·`adopt-compare`·`changes_874` 를 더했습니다.
  - 시험은 `test_stage_sparc` 26/26 입니다.
    - `vfsdnlc_restore` 는 누락·중복·표지 열두 줄 각각·`static inline` 넷 각각·묶음 옮김·표지 없는 줄·추가 표지·탐침 꼴·표지 글·build 앵커·07 변경을 거부합니다.
    - 번호 되돌림 = 고정 탐침이고, 874 문턱을 시험합니다.
    - `precheck_874` 음성 시험 여섯 가지를 둡니다.
  - `test_m5_sparc_vfsdnlc` 은 5/5 입니다. 그 밖의 SPARC 시험도 모두 통과했습니다.
- **스테이지·관문**: `m3p874-stage` 를 만들었습니다(파일 891, 사전 검사 3/3). 관문 38 개가 모두 참이고, 이름 집합은 §872 이름 + `sparc872` 입니다.
- **run** `m3p874-cc`: 명령은 `m3p815-cc.cmd:70` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 0 B 이고 `output.manifest` 가 맞습니다. 지문은 앞뒤가 같고 §873 과도 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`):
  - 새 객체 `V874__L2_130__vfs_dnlc.o` 가 §873 객체와 파일째 같습니다(`dbe819fa…`).
  - L1 은 사유 없는 OBJECT_MATCH 이고, 배치는 0xf00256b4·0xf010c090 입니다.
- **집계.** OBJECT_MATCH 177 → **178**(`vfs_dnlc`) + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2 입니다. 남은 것은 **18** 입니다.
- **링크**: 미정의 기호 8 개가 대조와 같아, 새 의무가 없습니다. 가장 새 객체 목록(221, 반영 run 18)에 키 중복·예상 밖 키가 없습니다.
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 회귀 스물일곱이 모두 도구 SHA 칸 말고 기록과 같습니다. §837…§872 `adopt-compare` 열여섯, §854…§866 `compare` 일곱, §868·§871·§873 `compare`, §869 `compare869` 입니다.
  - 독립 검증 `scratch/p874/verify874.py`(프로젝트 도구를 들이지 않음, 엄격한 재배치 판독) 17 항목이 모두 통과했습니다. `verify873` 13/13·`verify872` 17/17 도 그대로 통과합니다.
- **한계**: 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다. m68k·x86 은 컴파일하지 않았고, 그 스테이지가 그대로임을 관문으로 보였습니다.

## 875. M5-SPARC-58 — `vm_resident` 의 SPARC 꼴: `vm_page_startup` 이 `round_page(virtual_avail)` 을 돌려줌(SPARC 탐침; 코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만)

### 875.1 사실(python·열람; `scratch/p875/remaining.py`·`survey.py`·`facts1.py`·`facts2.py`·`facts3.py`·`align.py`, 출력 `_survey.out`·`_facts1.out`·`_facts2.out`·`_facts3.out`·`_vmres_align.out`·`_setuid_align.out`·`_setgid_align.out`·`_vmres_syms.out`)
- **고른 까닭**: 남은 18 객체를 함수별로 비교했습니다(`_survey.out`).
  - `vm_resident` 는 다른 함수가 `_vm_page_startup` 하나이고, 명령 모양 정렬 차이가 함수 끝 6 낱말뿐입니다(`_vmres_align.out`).
  - `kern_prot` 은 `__setuid`·`__setgid` 가 각각 +12 B 로 같은 꼴의 차이이고 `_setreuid` 는 참조만 다릅니다. 다음 후보로 남깁니다.
  - `kern_exit`(`_waitpgrp` 레지스터 배정)·`ipc_kmsg`(`_ipc_kmsg_copyin` 명령 차례)는 §842–§844 에서 풀리지 않았습니다.
  - `ip_output` 은 다른 함수가 `_ip_output` 하나이지만 바이트 차이 1,560·참조 차이 36 으로 넓습니다(§868 에서 정렬 차이 12 곳).
  - 나머지 열은 다른 함수가 여럿이거나, 객체 함수 이름 가운데 원본 기호표에 없는 것이 있습니다.
- **소스**: SPARC 는 07 본 파일 `07_kernel/src/vm/vm_resident.c` 를 컴파일합니다.
  - 965 줄, SHA `1ea8dccb…`. PROVENANCE 행 `darwin01`(Darwin 0.1 `kernel/vm/vm_resident.c`, APSL; CMU 고지도 파일 안).
  - 공통·SPARC·m68k 덮어쓰기는 없습니다. `m3p832-stage`·`m3p874-stage` 의 파일은 07 본 파일과 같습니다. 파일에 `sparc`·`m68k` 글자는 없습니다.
  - 424 행은 작성 표지 주석이고 425 행이 `\treturn(vavail);` 입니다(D016 작성; x86 원본 0x17adfd `mov eax,[ebp+0x10]`, MODIFICATIONS 50 행). 422 행은 `simple_lock_init(&vm_pages_needed_lock);` 입니다. 276 행에 `extern vm_offset_t virtual_avail;` 이 있고 파일에서 다른 곳에는 쓰이지 않습니다.
  - Darwin 0.1 은 같은 자리가 `return(virtual_avail);`(`:423`), NeXTMach `mk-108.1` 은 `return(mapped);`(`:556`) 입니다.
- **지금 SPARC 객체** `V815__`·`V832__L2_067__vm_resident.o`(같은 SHA `35a70a6b…`): `__text` 4,268 B · `__data` 185 B, 함수 17 개(모두 외부). L1 `NOT_MATCH`(사유 `__TEXT,__text: unverified`; `__DATA,__data` 는 기호로 0xf0111d38).
- **원본** `sparc-224` [0xf0088894, 0xf0089958) = 4,292 B, 함수 17 개(이름·차례가 객체와 같음). `_vm_page_startup` 만 1,196 B(객체 1,172 B, +24 B)이고 나머지 16 개는 크기가 같습니다(python).
- **차이**(`_vmres_align.out`·otool 원본 목록):
  - 원본 끝(0xf0088d84–0xf0088da8): `sethi`/`ld [_virtual_avail],%i0` · `sethi %hi(_vm_pages_needed_lock)` · `sethi`/`ld [_page_mask],%o0` · `clr [_vm_pages_needed_lock]` · `add %i0,%o0,%i0` · `andn %i0,%o0,%i0` · `ret` · `restore`.
  - 주소의 기호(python, 원본 기호표): 0xf013c110 `_virtual_avail`, 0xf013cc20 `_vm_pages_needed_lock`, 0xf01340d8 `_page_mask`.
  - 객체 끝: `sethi`/`clr [_vm_pages_needed_lock]` · `ret` · `restore %g0,%i2,%o0`(셋째 인자 `vavail`).
  - 그래서 SPARC 원본은 `simple_lock_init` 뒤에 `round_page(virtual_avail)` 을 돌려준다고 봅니다. 커널 안 `round_page` 는 `src/mach/vm_param.h:127` 의 `page_mask` 꼴이고, 같은 파일 342·394·398 행에서도 씁니다.
  - x86 원본(MODIFICATIONS 50 행)과 m68k(덮어쓰기 없이 07 본 파일로 바이트가 같음)는 `vavail` 을 돌려줍니다.
- **기호**(대조, python): SECT 24(텍스트 외부 17 + 데이터 외부 7), COMMON 26(`_page_mask` 8 포함), UNDF 18. `_virtual_avail` 은 대조에 없습니다.
- **링크**(가장 새 객체 목록 832 + 834…874, 221 단위): `_virtual_avail` 은 `vm_init`·`vm_mem_region`·`mach_init` 이 미정의로 참조하고 정의하는 객체가 없습니다. 원본에서는 `__common`(0xf013c110)에 있습니다. 이미 있는 링크 의무이고, 새 미정의가 하나 더 생깁니다.
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:287`(`-c`; 288 행은 `-M`). 대조 stderr `m3p832-cc/out/_log/212.err` 는 0 B, 상태 `212 0` 입니다.
- **집계**(python, §874 까지): 178/23/2, 남은 18. `V815__L2_067__vm_resident.o` 는 NOT_MATCH 이고 CBI·L1_RESOLVED 에 없습니다. LOCK 은 없습니다. `m5p875-*`·`m3p875-*` run·스테이지는 없습니다.

### 875.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_vmres.py`; 07 변경 없음)
1. **변형**(실행 전 고정, 하나): `r01` = 07 425 행 `\treturn(vavail);` 을 다음 다섯 줄로 바꿉니다(965 → 969 줄).
   ```
   #if	sparc	/* plan 875 (SPARC): the SPARC original returns round_page(virtual_avail) (D024) */
   	return(round_page(virtual_avail));
   #else	/* plan 875 (SPARC) */
   	return(vavail);
   #endif	/* plan 875 (SPARC) */
   ```
   - 도구의 `edit(main)` 은 앵커(422·424·425·426 행 글, 276 행 `extern`, 줄 수)를 먼저 단정하고, `plan 875` 글자가 세 줄에 세 번임을 단정합니다. `unedit` 은 `#if sparc` 팔과 표지 줄을 떼어 07 본 파일로 되돌립니다.
2. **스테이지** `m5p875-stage` = `m3p874-stage` 사본 + `vm_resident.c` 한 파일만(단정, 매니페스트).
3. **run** `m5p875-sparc-1`: `m3p815-cc.cmd:287` 에서 `-o` 만 `stage/P875__L2_067__vm_resident.o` 로 바꿉니다. 지문은 앞뒤를 뜨고(§874 지문과 같아야 함), LOCK 을 보고, `collect` 합니다.
4. **판정**(미리 정함):
   - 관문: run 무결성, 종료 0, stderr 0 B(대조와 같음), `tools.actual` 이 `m3p832-cc` 와 같음, 대조 객체·이미지 SHA.
   - 기호 관문(대조와 이름으로):
     - 텍스트 외부 17 은 이름·결합이 대조와 같습니다. 텍스트 오프셋은 대조와 같을 수 없으므로(`_vm_page_startup` 이 커짐) 원본 함수 크기 차례로 봅니다(아래 지지).
     - 데이터 외부 7 은 이름·오프셋이, COMMON 26 은 이름·크기가 대조와 같습니다.
     - 미정의는 대조 18(이름·결합) + `_virtual_avail`(외부) 하나입니다. `_virtual_avail` 은 COMMON 이 아닙니다.
     - 지역 기호 없음, 절은 `__text`·`__data` 둘, 이름 중복 없음.
   - 지지:
     - `compare()`(배치는 기호로)가 사유 없는 OBJECT_MATCH 이고, `__text` 4,292 B 가 0xf0088894, `__data` 185 B 가 0xf0111d38 입니다.
     - 함수 17 개의 크기가 원본 차례와 같습니다(`_vm_page_startup` 1,196).
   - 지지 안 되면 함수 끝 낱말 차이를 남기고 다시 계획합니다.
5. **m68k·x86 은 컴파일하지 않습니다.** 07 반영 꼴은 사용자 결정입니다. 탐침이 지지돼도 반영·집계는 바꾸지 않습니다.
6. **기록** `09_validation/reconstruction/m5-sparc-vmres-20261115.json`. 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험(`test_m5_sparc_vmres.py`):
     - 편집 자리·줄 수·표지 셋, `unedit` 으로 07 본 파일을 봅니다.
     - 앵커 변조(425·422 행, 줄 하나 더), 이미 `plan 875`·`sparc` 글자가 있는 입력, 표지 글 변경·누락·떠도는 `#endif` 거부를 봅니다.
     - 기호 관문 거부: 텍스트 결합, 중복, 지역 기호, 데이터 오프셋, COMMON 크기, `_virtual_avail` 없음·결합 다름·COMMON 으로 바뀜, 있던 미정의의 결합 다름, 다른 미정의 더함, 다른 절.
     - `manifest_entry` 를 봅니다.
   - 독립 검증 `scratch/p875/verify875.py`(§874 검증기의 엄격한 재배치 판독; 프로젝트 도구를 들이지 않음; 재집계 없음):
     - 스테이지 글을 직접 구성합니다. 명령·stderr·지문을 봅니다.
     - 재배치를 풀어 `__text`(0xf0088894)·`__data`(0xf0111d38) 전체가 원본과 같아야 합니다(데이터 더할 값 유지, 외부 호출 0).
     - 자체 시험(데이터 더할 값 버림, 외부 대상 이동, 낱말 바꿈, 정렬 어긋난·절 끝 가짜 재배치)이 각각 실패해야 합니다.
     - 기호를 직접 봅니다: 텍스트 외부 17 이름·결합, 데이터 외부 7 이름·오프셋, COMMON 26 이름·크기가 대조와 같고, 미정의가 대조 + `_virtual_avail`(외부, COMMON 아님)이며, 지역 기호가 없습니다.
     - 가장 새 객체 목록에서 `_virtual_avail` 을 정의하는 객체가 없음을 다시 셉니다.

### 875.3 하지 않는 것
- 07 변경, 공통·m68k 덮어쓰기 변경, 머리 변경, 다른 남은 객체(`kern_prot` 포함), m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 이전 기록·run 변경, 커밋

### 875.4 한계(미리 적음)
- 바이트가 같아도 원본 소스 표기(`#if sparc` 갈래인지, 다른 아키텍처도 같은 줄이었는지)는 증명되지 않습니다. x86 은 `vavail` 을 돌려주므로 아키텍처별 갈래로 적습니다.
- 같은 낱말을 낼 수 있는 다른 표기(`return((virtual_avail + page_mask) & ~page_mask);`, 또는 `vavail = round_page(virtual_avail);` 뒤 `return(vavail);`)는 컴파일해 보지 않습니다.
- 기계어에서는 `virtual_avail`·`page_mask` 적재가 자물쇠 지우기보다 앞섭니다. "`simple_lock_init` 뒤" 는 제안한 소스 차례이고, 기계어 차례가 아닙니다.
- `_virtual_avail` 의 정의는 SPARC 기계 의존 객체(아직 없음)의 몫이고, 링크 단계에서 확인합니다.

### 875.5 codex 검토와 재검증(작업 `ku6v4omk6`, 2026-11-15)
내 오류(먼저):
1. 초안의 고른 까닭은 `ipc_kmsg` 도 레지스터 차이라고 적었습니다. §843 은 `_ipc_kmsg_copyin` 의 명령 차례 차이입니다(codex 회신 전에 스스로 찾아 고쳤고, codex 도 같은 지적을 했습니다).
2. 초안은 '나머지는 여러 함수가 다르거나 원본에 이름 없는 함수가 있다' 고 적었습니다. `ip_output` 은 다른 함수가 하나이고 원본 기호표에 없는 이름도 없습니다. 또 조사 칸이 실제로 보는 것은 '객체 함수 이름 가운데 원본 기호표에 없는 것' 입니다.
3. 초안의 기호 관문은 텍스트 외부 기호의 오프셋까지 대조와 같아야 하는 것처럼 읽혔습니다. `_vm_page_startup` 이 24 B 커지면 뒤 함수의 오프셋은 대조와 같을 수 없습니다.
4. 초안의 독립 검증은 COMMON·미정의 기호를 따로 보지 않았습니다. 바이트가 같아도 기호 집합은 증명되지 않습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 875.1 의 줄·SHA·크기·주소, 컴파일 줄 287, `212.err`, Darwin `:423`, NeXTMach `:556`, MODIFICATIONS `:50`, PROVENANCE `:228` 이 맞음 | `_facts1.out`·`_facts3.out`·`_vmres_syms.out` 다시 읽음; `m3p832-cc/run.sh:232` 끝이 `2> stage/_log/212.err; echo "212 $?"`; 상태 213 행 `212 0`; 참조 두 파일을 `sed`·`grep` 으로 열어 봄 | ✅ |
| 원본은 `virtual_avail`·`page_mask` 를 먼저 적재하고 자물쇠를 지운 뒤 `add`·`andn` | otool 목록 139933–139940 행(0xf0088d84–0xf0088da0)을 열어 봄 | ✅ 875.4 에 기계어 차례를 적음 |
| 같은 낱말을 낼 수 있는 다른 표기 둘 | 컴파일하지 않음(가능성 주장) | ⚖️ 875.4 에 '시험 안 함' 으로만 적음 |
| `page_mask` 는 파일 범위 잠정 정의(118 행)라 COMMON, `virtual_avail` 은 276 행 지역 `extern` | 07 118 행 `vm_size_t\tpage_mask;`, 276 행을 열어 봄; `_facts1.out` COMMON 에 `_page_mask` 8 | ✅ |
| 텍스트 오프셋은 대조와 같을 수 없음; 선례도 이름·결합만 비교 | 함수 크기 `_facts1.out`(1,172)·`_facts3.out`(1,196); `m5_sparc_vfsdnlc.py:95` `text_ext` 는 이름만 | ✅ 내 오류 3, 관문 문구를 나눔 |
| 독립 검증에 기호 검사가 필요; §873 검증기는 COMMON·미정의를 봄 | 계획 9597 행 '지역 기호 자리와 COMMON·미정의를 확인' 을 열어 봄 | ✅ 내 오류 4, 검증 항목 더함 |
| 있던 미정의의 결합 변경 음성 시험(선례 `test_m5_sparc_vfsdnlc.py:65`) | 시험 파일 65 행 `rep(6, ('_x', 'UNDF', None, False, 0))` 을 열어 봄 | ✅ 시험에 더함 |
| 넓은 회귀는 이번 탐침의 결함이 아님 | 계획 9647 행(§874 의 회귀) 을 열어 봄; 이번 탐침은 공용 도구를 고치지 않음 | ✅(회귀는 반영 절에서) |
| `ipc_kmsg` 는 명령 차례 차이 | 계획 6799 행 §843 제목 | ✅ 내 오류 1 |
| `ip_output` 은 다른 함수 하나, 원본에 없는 이름 없음 | `_survey.out` 의 `ip_output` 묶음(`non-same 1`, `names w/o orig symbol: []`) | ✅ 내 오류 2 |
| 조사 칸 이름은 '객체 이름 가운데 원본 기호표에 없는 것' | `survey.py:34` `O.single(n[0]) is None` | ✅ 내 오류 2 |

### 875.6 결과(2026-11-15; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-vmres-20261115.json`)
- **구현**:
  - 새 도구 `10_tools/reconstruction/m5_sparc_vmres.py`(`edit`·`unedit`·`symbol_gate`·`stage`·`cmd`·`compare`)와 합성 시험 `test_m5_sparc_vmres.py`(4/4 통과)를 두었습니다.
  - 스테이지 `m5p875-stage` 는 `m3p874-stage` 와 `vm_resident.c` 한 파일만 다릅니다(969 줄, SHA `99b5a537…`).
  - run `m5p875-sparc-1`(`scratch/p875/run875.sh`)을 돌렸습니다. 지문은 앞뒤가 같고 §874 지문과도 같습니다. 상태 `00 0`, stderr 0 B 입니다.
- **판정**: 지지됩니다(`supported` true).
  - 사유 없는 OBJECT_MATCH 입니다. `__text` 4,292 B 가 0xf0088894, `__data` 185 B 가 0xf0111d38 에 놓입니다.
  - 함수 17 개의 크기가 원본 차례와 같습니다(`_vm_page_startup` 1,196).
  - 기호 관문을 통과했습니다. 미정의는 대조 18 + `_virtual_avail`(외부)이고, COMMON 26·데이터 외부 7 은 대조와 같으며, 지역 기호는 없습니다.
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 독립 검증 `scratch/p875/verify875.py`(프로젝트 도구를 들이지 않음) 14 항목이 모두 통과했습니다.
    - 07 불변, 스테이지 글을 직접 구성했고, 명령·stderr(`run.sh` 의 212 대응 포함)·지문을 확인했습니다.
    - 재배치를 엄격하게 풀어 두 절 전체가 원본과 같습니다.
    - 텍스트 기호 17 의 (오프셋, 이름)이 원본 기호와 같습니다. 데이터·COMMON·미정의는 대조 + `_virtual_avail` 입니다.
    - 자체 시험 다섯 가지(데이터 더할 값 버림, `_virtual_avail` 대상 이동, 낱말 바꿈, 어긋난 주소·절 끝 주소의 재배치)가 각각 비교를 실패시켰습니다.
    - 가장 새 객체 목록(221 단위)에서 `_virtual_avail` 은 `vm_init`·`vm_mem_region`·`mach_init` 만 미정의로 참조하고, 정의는 없습니다.
  - `verify874` 17/17·`verify873` 13/13 도 그대로 통과합니다.
  - 공용 도구를 고치지 않았으므로 앞 기록의 회귀는 돌리지 않았습니다(반영 절에서 돌림).
- **구현 중 내 실수**: 검증기에 계획에 없는 진단(대조와 탐침의 텍스트 비교)을 넣었다가, 잘라 쓰기가 틀리고 자료 참조가 24 B 옮겨지는 것도 빠뜨려 실패했습니다. 계획에 없는 항목이라 지웠습니다(14 항목이 계획대로입니다).
- **해석과 한계**:
  - SPARC 183.34 의 `vm_page_startup` 은 `round_page(virtual_avail)` 을 돌려줍니다. x86·m68k 의 `vavail` 과 다른 아키텍처별 꼴입니다.
  - `#if sparc` 갈래인지, 표기가 무엇인지(875.4 의 다른 꼴)는 증명되지 않습니다.
  - `_virtual_avail` 의 정의는 SPARC 기계 의존 쪽 몫이고, 이미 있는 링크 의무입니다.
  - 반영 꼴은 사용자 결정입니다. 집계는 바꾸지 않았습니다(178/23/2, 남은 18).

## 876. M5-SPARC-59 — D215: `vm_resident.c` 의 SPARC 꼴(§875 `r01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만)

### 876.1 사실(python·열람; `scratch/p876/facts.py`, 출력 `_facts.out`)
- **D215**(사용자 확정): `07_kernel/v183.34/sparc/src/vm/vm_resident.c` = 07 본 파일 + 표지 넷(425 행을 `#if sparc` 갈래로, 969 줄). 공통·m68k 덮어쓰기는 만들지 않고, 07 본 트리는 바꾸지 않습니다. 선례는 §874(07 본 파일에서 직접 만드는 SPARC 덮어쓰기)입니다.
- **07 본 파일** `07_kernel/src/vm/vm_resident.c`(965 줄, SHA `1ea8dccb…`, git 에서 바뀌지 않음).
  - PROVENANCE 행은 `darwin01`(Darwin 0.1 `kernel-1.tar.gz` SHA `0c19349b…`, `darwin01/kernel/vm/vm_resident.c`, `07_kernel/LICENSES/APSL-1.0.txt`; CMU 고지도 파일 안)입니다.
  - 파일 안의 APSL 고지는 1–23 행(`@APPLE_LICENSE_HEADER_START@`·`_END@` 4·22 행), 수정 표지는 25 행, CMU 고지는 27 행부터입니다(열람). 덮어쓰기는 앞 424 줄을 그대로 지니므로 이 고지도 그대로입니다.
- **§875 탐침**: 스테이지 `m5p875-stage` 의 파일(969 줄, SHA `99b5a537…`)에는 `plan 875` 글자가 세 줄(425·427·429 행)에 세 번 있습니다. 객체 `P875__L2_067__vm_resident.o` 는 사유 없는 OBJECT_MATCH 입니다.
- **SPARC 덮어쓰기 트리**에는 `src/vm/` 이 이미 있고(`vm_mem_region.c`), `vm_resident.c` 는 없습니다. 공통·m68k 덮어쓰기에도 없습니다. `SPARC_C` 는 열일곱 파일이고, 마지막 계획은 874(관문 38, 모두 통과)입니다. `m3p874-stage` 의 파일은 07 본 파일과 같습니다.
- **집계 기준**(python): `changes_876()` = `changes_874()`(열하나) + §874 의 `changed`, 모두 열둘입니다. 적용하면 178/23/2/18 이고, 이번 객체를 열셋째로 적용하면 179/23/2/17 입니다.
- **링크**: 새 미정의 `_virtual_avail` 은 이미 있는 링크 의무입니다(§875; `vm_init`·`vm_mem_region`·`mach_init` 도 미정의, 정의 객체 없음).
- 기록 줄 수: PROVENANCE 1314, MODIFICATIONS 849, `v183.34/README.md` 60, DECISIONS 219(D215 기록함). LOCK 없음, `m3p876-*` 없음.

### 876.2 방법
1. **07 파일**: `vmres_build(main, n)` 이 07 본 파일에서 직접 만듭니다(`stage_sparc.py` 안의 자체 구현).
   - 표지 글은 §875 와 같고 번호만 다릅니다. 반영 글은 `vmres_build(07, 876)`(969 줄)입니다.
   - 단정: 앵커(276·422·424·425·426 행 글, 줄 수, `sparc`·`m68k`·`plan 87` 글자 없음), 표지 줄 자리 셋(425·427·429)과 글자 세 번, `vmres_build(07, 875)` = 고정된 §875 스테이지 파일.
   - 차이 `06_reconstruction/evidence/sparc-vm_resident.diff`(`diff -u`, 07 본 파일 대비).
   - `PROVENANCE.tsv` 1 행(1314 → 1315; 일곱 칸; 07 본 파일 행의 꼴):
     - `darwin01`
     - Darwin 0.1 `kernel-1.tar.gz` SHA, 07 본 파일 경유 SHA, 07 본 파일이 이어받은 NeXTMach `vm_page_deactivate` 본문(`https://github.com/johnsonjh/NeXTMach.git` `f6bdb9c3…` `mk-108.1/vm/vm_resident.c:1017-1038`, D013), D016·D024·D215
     - `darwin01/kernel/vm/vm_resident.c`
     - `07_kernel/LICENSES/APSL-1.0.txt; file also carries CMU Mach notice`. 새로 쓴 것은 표지 셋과 `return(round_page(virtual_avail));` 한 줄입니다(D024).
     - 편집 설명(07 본 파일의 복원 편집을 그대로 승계: `vm_page_deactivate_first`·정적 `_vm_page_deactivate` 제거, `PALLOC_PAGES` 의 `round_page` 줄 제거, NeXTMach `vm_page_deactivate` 본문, D016 작성 줄 `return(vavail);`)·근거·링크 의무·차이 파일·덮어쓰기 SHA
     - §875·§876 기록
   - `MODIFICATIONS.md` 1 행(849 → 850; 출처 칸에 Darwin 0.1 과 NeXTMach `:1017-1038` 을 함께 적음). `v183.34/README.md` 46 행에 문장 하나를 더합니다(60 줄 그대로). HANDOFF·STATUS·표준 문서·메모리를 고칩니다.
2. **`stage_sparc.py --plan 876`**:
   - `SPARC_C` 에 `'src/vm/vm_resident.c': 876`, `STAGE_874`, `VR_*` 를 둡니다.
   - `vmres_build`·`vmres_restore`·`vmres_number_back`(줄 자리 셋·바꿈 셋 단정, `plan 875` 글자 없음)·`precheck_876` 을 둡니다. 사전 검사는 비교 스테이지 `m3p874-stage`, 다른 파일 하나, build·번호 되돌림 = 고정 탐침, 출처를 봅니다.
   - 관문: 874 관문 38 + `sparc874`, 모두 39 개. 선택 두 곳, 허용 목록, 머리 설명을 고칩니다. 스테이지는 `m3p876-stage` 입니다.
3. **run** `m3p876-cc`: `m3p815-cc.cmd:287` 에서 `-o` 만 `stage/V876__L2_067__vm_resident.o` 로 바꿉니다. 지문은 앞뒤를 뜹니다(§875 지문과 같아야 함).
4. **판정**(미리 정함; `m5_sparc_vmres.py` 에 `adopt-cmd`·`adopt-compare`·`changes_876`):
   - run 무결성, 종료 0, stderr 0 B(§875 run 과 같음), `tools.actual` 이 §875 run·`m3p832-cc` 와 같음.
   - 새 객체가 §875 객체와 파일째 같음. L1 사유 없는 OBJECT_MATCH, 배치 0xf0088894·0xf0111d38.
   - 매니페스트(계획 876, 사전 검사 3, 출처, `replaced` 에 한 번), 관문 39(§874 이름 + `sparc874`), PROVENANCE·MODIFICATIONS.
   - 재집계 178/23/2/18 → 179/23/2/17.
   - 기록 `09_validation/reconstruction/m5-sparc-vmres-adopt-20261115.json`(소비 기록·도구 해시·한계; 한계는 §875 의 'STABS 미판정·다른 표기 미시험·`_virtual_avail` 정의 없음' 을 이어받음). 두 번 돌려 같아야 합니다.
   - 합성 시험:
     - `vmres_restore`: 누락·중복·표지 세 줄 각각·새 `return` 줄 변조, 묶음 옮김, 표지 없는 줄 변조, 추가 표지, 탐침 꼴, 표지 글 변경, build 앵커, 07 변경 거부.
     - 번호 되돌림 = 고정 탐침, 876 문턱(`overlay_kind` 가 앞 계획들에서 `skip`).
     - `precheck_876` 음성 시험 여섯 가지(출처, 경로 집합, 다른 파일, build 아님, 고정 탐침 아님, 탐침 꼴).
     - `changes_876` 재집계 시험(열둘, 하나 빼면 다름, 중복 거부), `manifest_entry`.
   - 회귀(출력은 `scratch/p876/`): §874 의 스물일곱 + §874 `adopt-compare` + §875 `compare`, 모두 스물아홉이 도구 SHA 칸 말고 기록과 같아야 합니다.
   - 독립 검증 `scratch/p876/verify876.py`:
     - §875 의 엄격한 재배치 판독과 기호 검사를 씁니다. 자체 시험 다섯 가지(데이터 더할 값 버림, `_virtual_avail` 대상 이동, 재배치 없는 낱말 바꿈, 어긋난 주소·절 끝 주소의 가짜 재배치)도 이어받아 각각 실패해야 합니다.
     - 덮어쓰기를 직접 구성하고, 고정 탐침과 번호 세 줄만 다름을 확인합니다. 차이 파일을 재생성합니다. 덮어쓰기의 앞 424 줄(APSL·CMU 고지 포함)이 07 본 파일과 같음을 봅니다.
     - 스테이지·명령·stderr·지문·매니페스트를 확인합니다. 객체 = §875 객체이고 원본과 같아야 합니다.
     - 자체 재집계: §815 기록에서 출발해 §874 검증기의 명시 변경 기록 스물 + §874 기록 = 스물하나를 적용하면 178/23/2/18, 이번 기록을 더한 스물둘이면 179/23/2/17 이어야 합니다(도구의 `changes_876()` 열둘은 §841 까지 반영한 `verdicts_now()` 에서 출발하므로 수가 다름). 관문 39, 기록(백업 앞부분 + 첫 행; DECISIONS D215)을 확인합니다.
     - 가장 새 객체 목록(832 + 834…876, 221)에 키 중복·예상 밖 키가 없고, `_virtual_avail` 정의 객체가 없음을 봅니다.
     - `verify874` 는 그대로 통과해야 합니다. `verify875` 는 첫 항목('SPARC 덮어쓰기 없음' — 탐침 때의 전제)만 실패하고 나머지 13 항목은 통과해야 합니다(덮어쓰기를 만들면 그 전제는 의도대로 깨짐; 검증기는 고치지 않음).

### 876.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, 머리 변경, 이전 기록·run·스테이지 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 876.4 codex 검토와 재검증(작업 `k8thmit3p`, 2026-11-15)
내 오류(먼저):
1. 초안은 `verify875` 가 '그대로 통과' 해야 한다고 적었습니다. 그 첫 항목은 SPARC 덮어쓰기가 없어야 한다고 검사하므로, 반영하면 의도대로 실패합니다.
2. 초안의 독립 재집계 '명시 목록 열셋' 은 도구의 `changes_876()`(§841 까지 반영한 `verdicts_now()` 에서 출발) 수와 섞였습니다. §815 기록에서 출발하는 독립 목록은 스물하나 + 이번 기록 = 스물둘입니다.
3. 초안의 PROVENANCE 출처 설명은 Darwin 만 적고, 07 본 파일이 이어받은 NeXTMach `vm_page_deactivate` 본문(D013)을 빠뜨렸습니다.
4. 초안은 독립 검증기의 음성 자체 시험을 이어받는다고 적지 않았습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| `verify875.py:66` 이 SPARC 덮어쓰기 없음을 검사 | 그 줄을 열어 봄: `not any(os.path.exists('07_kernel/v183.34/%s/%s' % (a, SRC)) for a in ('common', 'sparc', 'm68k'))` | ✅ 내 오류 1; `verify875` 는 그 한 항목만 실패해야 한다고 고침(검증기는 고치지 않음) |
| §874 검증기의 독립 목록은 스물(§815 기록에서 출발), 그래서 스물하나·스물둘 | `verify874.py:256–261` 을 열고 python 으로 `recs` 의 기록 이름을 셈 → 20; `m5_sparc_minimon.py:67` `verdicts_now()` 가 §841 까지 반영함을 읽음 | ✅ 내 오류 2 |
| PROVENANCE 228 행에 NeXTMach `vm_page_deactivate` 본문(`mk-108.1/vm/vm_resident.c:1017-1038`, D013)이 있음 | 228 행 여섯째 칸을 `cut` 으로 열어 봄 | ✅ 내 오류 3; 새 행·MODIFICATIONS 에 승계 |
| `return(vavail);` 은 D016, 새 갈래는 D024 | DECISIONS 20·28 행(D016·D024), PROVENANCE 228 행 'authored line (D016)' | ✅ |
| §875 검증기의 자체 시험 다섯을 이어받아야 함 | `verify875.py` 의 자체 시험 항목(데이터 더할 값·`_virtual_avail` 이동·낱말·어긋난·절 끝)을 다시 읽음 | ✅ 내 오류 4 |
| 876.1 사실(줄 수·SHA·표지 자리·기록 줄 수·`SPARC_C` 17·관문 38·재집계·고지 줄) 정확 | `_facts.out`·07 1–50 행 열람으로 이미 확인한 값과 같음 | ✅ |
| `SPARC_C` 문턱 876 이면 앞 계획 스테이지는 그대로(복사 전 `skip`) | `stage_sparc.py:782–786` `overlay_kind` 를 읽음(계획 < 문턱이면 `skip`); 실제 보장은 관문 39 의 재현으로 확인함 | ✅(관문으로 실측) |
| 회귀는 스물아홉(§874 의 스물일곱 + §874 `adopt-compare` + §875 `compare`) | `scratch/p874/regress.py` 의 `jobs` 스물일곱을 읽음; 더할 둘은 계획에 적은 대로 | ✅ |
| 반영 기록에 §875 한계를 이어받음 | §875 기록의 `limits` 를 열어 봄 | ✅ 방법에 적음 |

### 876.5 결과(2026-11-15; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-vmres-adopt-20261115.json`)
내 오류(먼저): 독립 검증기의 마지막 항목은 `verify875` 출력에서 `FAIL` 로 시작하는 줄을 셌는데, 끝 줄 `FAILURES 13 / 14` 도 함께 세어 첫 실행이 실패했습니다. `FAIL `(빈칸 포함)로 좁혀 다시 돌렸습니다. 판정 기준은 바꾸지 않았습니다.

- **07 파일**:
  - `07_kernel/v183.34/sparc/src/vm/vm_resident.c`(969 줄, SHA `78e8e00f…`)는 `vmres_build(07, 876)` 입니다.
    - 표지 `plan 876 (SPARC)` 3 줄(425·427·429 행)과 작성 줄 `return(round_page(virtual_avail));` 하나를 담습니다.
    - 앞 424 줄(APSL·CMU 고지 포함)은 07 본 파일과 같습니다. 고정된 §875 스테이지 파일과는 표지 번호만 다릅니다.
  - 차이는 `06_reconstruction/evidence/sparc-vm_resident.diff` 입니다.
  - 기록을 고쳤습니다.
    - `PROVENANCE.tsv` 1315 줄(`darwin01`, 일곱 칸; NeXTMach `vm_page_deactivate` 본문 승계, D013·D016·D024·D215).
    - `MODIFICATIONS.md` 850 줄, `DECISIONS.md` D215(219 줄).
    - `v183.34/README.md` 46 행에 문장 하나를 더했습니다(60 줄 그대로).
  - 07 본 트리는 그대로이고, 공통·m68k 덮어쓰기는 없습니다.
- **도구**:
  - `stage_sparc.py --plan 876` 을 고쳤습니다.
    - `SPARC_C` 에 등록하고(열여덟) `STAGE_874`·`VR_*` 를 두었습니다.
    - `vmres_build`·`vmres_restore`·`vmres_number_back`·`precheck_876` 을 두었습니다.
    - 관문 `sparc874`, 선택 두 곳·허용 목록, 머리 설명을 고쳤습니다.
  - `m5_sparc_vmres.py` 에 `adopt-cmd`·`adopt-compare`·`changes_876` 을 더했습니다.
  - 시험은 `test_stage_sparc` 28/28, `test_m5_sparc_vmres` 5/5 입니다. 그 밖의 SPARC 시험 파일 스물여덟도 모두 통과했습니다.
    - `vmres_restore` 는 누락·중복·표지 세 줄 각각·새 `return` 줄·묶음 옮김·표지 없는 줄·추가 표지·탐침 꼴·표지 글·build 앵커 둘·07 변경을 거부합니다.
    - 번호 되돌림 = 고정 탐침이고, 876 문턱(앞 계획 열여덟에서 `skip`)을 시험합니다.
    - `precheck_876` 음성 시험 여섯 가지를 둡니다. `changes_876` 은 열둘·하나 뺌·중복 거부를 시험합니다.
- **스테이지·관문**: `m3p876-stage` 를 만들었습니다(파일 891, 사전 검사 3/3, `replaced` 에 한 번). 관문 39 개가 모두 참이고, 이름 집합은 §874 이름 + `sparc874` 입니다.
- **run** `m3p876-cc`: 명령은 `m3p815-cc.cmd:287` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 0 B 이고 `output.manifest` 가 맞습니다. 지문은 앞뒤가 같고 §875 와도 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`):
  - 새 객체 `V876__L2_067__vm_resident.o` 가 §875 객체와 파일째 같습니다.
  - L1 은 사유 없는 OBJECT_MATCH 이고, 배치는 0xf0088894·0xf0111d38 입니다.
- **집계.** OBJECT_MATCH 178 → **179**(`vm_resident`) + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2 입니다. 남은 것은 **17** 입니다.
- **링크**: 새 미정의 `_virtual_avail` 은 이미 있는 링크 의무입니다. 가장 새 객체 목록(221, 반영 run 19)에서 `vm_init`·`vm_mem_region`·`mach_init`·`vm_resident` 가 미정의로 참조하고, 정의는 없습니다.
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 회귀 스물아홉이 모두 도구 SHA 칸 말고 기록과 같습니다(§874 의 스물일곱 + §874 `adopt-compare` + §875 `compare`).
  - 독립 검증 `scratch/p876/verify876.py`(프로젝트 도구를 들이지 않음) 20 항목이 모두 통과했습니다.
    - 엄격한 재배치 판독과 기호 검사, 자체 시험 다섯을 이어받았습니다.
    - 재집계는 §815 기록에서 명시 변경 기록 스물하나 + 이번 기록으로 했습니다.
    - 기록 검사는 백업 앞부분 + 그 뒤 첫 행으로 했습니다.
  - `verify874` 17/17 이 그대로 통과합니다. `verify875` 는 계획대로 첫 항목('SPARC 덮어쓰기 없음' 전제)만 실패하고 나머지 13 은 통과합니다.
- **한계**: 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다(§875.4). m68k·x86 은 컴파일하지 않았고, 그 스테이지가 그대로임을 관문으로 보였습니다.

## 877. M5-SPARC-60 — `kern_prot` 의 SPARC 꼴: `_setuid`·`_setgid` 의 `suser()` 갈래 차례(SPARC 탐침; 코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만)

### 877.1 사실(python·열람; `scratch/p877/facts1.py`, 출력 `_facts1.out`·`_side_setuid.out`·`_side_setgid.out`·`_side_setreuid.out`; 맞대기 도구 `scratch/p835/side.py`)
- **고른 까닭**: §875 조사(`scratch/p875/_survey.out`)에서 남은 17 가운데 `kern_prot` 은 크기가 다른 함수가 `__setuid`·`__setgid` 둘이고, 둘 다 +12 B 로 같은 꼴입니다. `_setreuid` 는 참조만 다릅니다.
- **소스**: SPARC 는 07 본 파일 `07_kernel/src/bsd/kern/kern_prot.c` 를 컴파일합니다.
  - 613 줄, SHA `2218dd46…`. PROVENANCE 564 행 `nextmach`(`mk-108.1/bsd/kern_prot.c`, 작성 줄 D024).
  - 공통·SPARC·m68k 덮어쓰기는 없습니다. `m3p832-stage`·`m3p876-stage` 의 파일은 07 본 파일과 같습니다. 파일에 `sparc`·`m68k`·`plan 87` 글자는 없습니다.
  - `_setuid`(262 행, 261 행은 작성 표지)·`_setgid`(295 행, 294 행은 작성 표지)는 계획 212 에서 x86 바이트로 쓴 함수입니다(D024, 참조 글 없음). m68k 도 덮어쓰기 없이 이 글로 바이트가 같습니다.
  - 278–284 행: `if (!suser()) { if (uid != ruid && uid != svuid) { u.u_error = EPERM; return; } } else ruid = svuid = uid;`. 311–317 행은 같은 꼴(`gid`·`rgid`·`svgid`)입니다.
- **지금 SPARC 객체** `V815__`·`V832__L2_153__kern_prot.o`(같은 SHA `9e76c64e…`): `__text` 3,920 B · `__data` 4 B, 함수 27 개(모두 외부). L1 `NOT_MATCH`(사유 `__TEXT,__text: unverified`; `__data` 는 기호로 0xf010b1c8).
- **원본** `sparc-040` [0xf000ed4c, 0xf000fcb4) = 3,944 B, 함수 27 개(이름·차례가 객체와 같음). `__setuid` 284(객체 272)·`__setgid` 272(객체 260)만 크기가 다르고, 나머지 25 개는 같습니다(python).
- **차이**(`_side_setuid.out`; `__setgid` 도 같은 꼴):
  - `suser()` 호출 뒤 원본은 `cmp %o0,0; be,a` 로 **거짓일 때** 검사 쪽(0xf000f3a8)으로 뛰고, 참인 갈래(`mov %l0,%l2; mov %l0,%l1; b; mov %l2,%l3` = `ruid = svuid = uid`)가 바로 뒤에 옵니다.
  - 객체는 `bne,a` 로 **참일 때** 대입 쪽으로 뛰고, 검사 쪽이 바로 뒤에 옵니다(07 의 `if (!suser()) {검사} else 대입` 차례).
  - 원본은 검사 쪽 두 성공 길마다 `mov %l0,%l1` 을 두고, 객체는 `uid` 를 미리 `%l4` 에 옮겨 둡니다. 레지스터 쓰임(`_active_u` 기준 `%l5`/`%l6`, `px` `%l4`/`%l5`)도 다릅니다. 이 차이가 갈래 차례에서 따라오는지는 모릅니다.
  - `_setreuid` 의 참조 차이 셋은 같은 객체 안 `_suser`·`_crcopy` 호출입니다(뒤 함수가 옮겨진 탓으로 봄).
- **기호**(대조, python): SECT 28(텍스트 외부 27 + 데이터 외부 `_cractive` 0), COMMON 12, UNDF 17, 지역 없음.
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:385`(`-c`; 386 행은 `-M`). 대조 run `m3p832-cc/run.sh:330` 에서 이 줄의 로그는 `310.err` 입니다.
- **대조 stderr** `310.err` 는 162 B 입니다(python): `crfree` 의 `kfree(cr, …)`(07 511 행)에 대한 경고 한 건(`passing arg 1 of `kfree' makes integer from pointer without a cast`)입니다. 이번 편집은 511 행 앞에 18 줄을 더하므로, 탐침에서는 같은 경고가 529 행으로 옮겨질 것으로 봅니다(python: 511 + 9 + 9).
- **집계**(python, §876 까지): 179/23/2, 남은 17. LOCK 은 없습니다.

### 877.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_kprot.py`; 07 변경 없음)
1. **변형**(실행 전 고정, 하나): `r01` = 두 함수에서 `suser()` 갈래 차례를 바꾼 꼴(613 → 631 줄).
   - 278–284 행(7 줄)을 다음으로 감쌉니다. 311–317 행도 `gid`·`rgid`·`svgid` 로 같습니다.
     ```
     #if	sparc	/* plan 877 (SPARC): the SPARC original tests suser() true first (D024) */
     	if (suser())
     		ruid = svuid = uid;
     	else if (uid != ruid && uid != svuid) {
     		u.u_error = EPERM;
     		return;
     	}
     #else	/* plan 877 (SPARC) */
     	(07 278–284 행 그대로)
     #endif	/* plan 877 (SPARC) */
     ```
   - 근거(예측): GCC 의 조건문 펼치기는 `if (c) A else B` 를 '거짓이면 `B` 로 뜀, `A` 는 바로 뒤' 로 시작합니다. 원본의 `be,a`(거짓이면 검사 쪽)와 맞습니다. 다만 점프 최적화가 조건을 뒤집거나 구간을 맞바꿀 수 있으므로 최종 배치는 컴파일로만 확인합니다.
   - 도구의 `edit(main)` 은 앵커(두 묶음 14 줄 글, 262·295 행 함수 이름, 줄 수, 아키텍처 글자 없음)를 먼저 단정하고, `plan 877` 글자가 여섯 줄에 여섯 번임을 단정합니다. `unedit` 은 `#if sparc` 팔과 표지를 떼어 07 본 파일로 되돌립니다.
2. **스테이지** `m5p877-stage` = `m3p876-stage` 사본 + `kern_prot.c` 한 파일만(단정, 매니페스트).
3. **run** `m5p877-sparc-1`: `m3p815-cc.cmd:385` 에서 `-o` 만 `stage/P877__L2_153__kern_prot.o` 로 바꿉니다. 지문은 앞뒤를 뜨고(§876 지문과 같아야 함), LOCK 을 보고, `collect` 합니다.
4. **판정**(미리 정함):
   - 관문: run 무결성, 종료 0, stderr = 대조 `310.err` 에서 `kern_prot.c:511:` 만 `kern_prot.c:529:` 로 바꾼 글(다른 진단이 더 있으면 거부), `tools.actual` 이 `m3p832-cc` 와 같음, 대조 객체·이미지 SHA.
   - 기호 관문(대조와 이름으로): 텍스트 외부 27 은 이름·결합이 같고(오프셋은 원본 함수 크기로 봄), 데이터 외부 1 은 이름·오프셋, COMMON 12 는 이름·크기, 미정의 17 은 이름·결합이 같습니다. 지역 기호 없음, 절은 `__text`·`__data` 둘, 이름 중복 없음.
   - 지지: `compare()` 가 사유 없는 OBJECT_MATCH(`__text` 3,944 B 가 0xf000ed4c, `__data` 4 B 가 0xf010b1c8)이고, 함수 27 개의 크기가 원본 차례와 같습니다.
   - 지지 안 되면 두 함수의 낱말 차이를 남기고 다시 계획합니다. 그때의 후보(이번에는 돌리지 않음): `r01` 위에 (가) 연쇄 대입 차례 바꿈(`svuid = ruid = uid`), (나) 선언 차례 바꿈, (다) 요청 id 를 `int` 지역으로 두고 초기화의 `(uid_t)`/`(gid_t)` 캐스트는 유지. 원본의 성공 길 `mov %l0,%l1` 이 소스 대입에 대응하는지는 바이트로 정해지지 않습니다.
5. **m68k·x86 은 컴파일하지 않습니다.** 07 반영 꼴은 사용자 결정입니다. 탐침이 지지돼도 반영·집계는 바꾸지 않습니다.
6. **기록** `09_validation/reconstruction/m5-sparc-kprot-20261115.json`. 비교 도구를 두 번 돌려 같아야 합니다.
   - 합성 시험(`test_m5_sparc_kprot.py`): 편집 자리·줄 수·표지, `unedit`, 앵커 변조·아키텍처 글자·줄 하나 더·표지 변경·누락·떠도는 `#endif`·묶음 둘 중 하나만 있음 거부, 기호 관문 거부(텍스트 결합, 중복, 지역 기호, 데이터 오프셋, COMMON 크기, 미정의 더함·빠짐·결합, 다른 절), `#if sparc` 팔 안의 새 줄 변조, 묶음 하나가 두 번 있음·두 묶음을 맞바꿈 거부, stderr 기대 글 만들기(줄 번호 바꿈 하나만, 다른 진단 거부), `manifest_entry`.
   - 독립 검증 `scratch/p877/verify877.py`(§876 검증기의 엄격한 재배치 판독·기호 검사·자체 시험 다섯; 프로젝트 도구를 들이지 않음; 재집계 없음):
     - 스테이지 글을 직접 구성합니다. 명령·stderr·지문을 봅니다.
     - 재배치를 풀어 `__text`·`__data` 전체가 원본과 같아야 합니다.
     - 텍스트 기호 27 의 (오프셋, 이름)이 원본 기호와 같고, 데이터·COMMON·미정의가 대조와 같습니다.
     - 자체 시험은 이 객체에 맞춥니다: 외부 대상 이동은 이 객체가 참조하는 `_active_u` 로 하고(더할 값이 0 이 아닌 재배치도 있어 더할 값 버림 시험에도 쓰임), 절 끝 가짜 재배치는 3,944 B 자리로 둡니다.

### 877.3 하지 않는 것
- 07 변경, 공통·m68k 덮어쓰기 변경, 머리 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 이전 기록·run 변경, 커밋

### 877.4 한계(미리 적음)
- 바이트가 같아도 원본 소스 표기(`#if sparc` 갈래인지, 중괄호 등)는 증명되지 않습니다. 같은 트리를 내는 다른 표기(`if (suser()) { … } else { if (…) { … } }`)는 시험하지 않습니다.
- x86·m68k 는 07 의 `!suser()` 차례로 바이트가 같으므로, 아키텍처별 갈래로 적습니다(원본 판 차이인지 컴파일러 차이인지는 가리지 못함).

### 877.5 codex 검토와 재검증(작업 `k2sexa13t`, 2026-11-15)
내 오류(먼저):
1. 초안은 대조 stderr 를 0 B 로 적고 '대조와 같음' 을 관문으로 두었습니다. 실제 `310.err` 는 `crfree` 의 경고 한 건(162 B)이고, 편집으로 줄 번호가 511 → 529 로 옮겨지므로 글째 같을 수 없습니다. 앞 절의 꼴을 열어 보지 않고 옮긴 탓입니다.
2. 초안은 GCC 의 갈래 배치를 보장처럼 적었습니다. 점프 최적화가 조건을 뒤집을 수 있으므로 예측으로 고쳤습니다.
3. 초안의 독립 검증 자체 시험은 앞 객체의 `_virtual_avail` 이동을 그대로 이어받는 것처럼 읽혔습니다. 이 객체가 참조하는 `_active_u` 로 바꿉니다.
4. 초안의 합성 시험에 새 줄 변조·묶음 중복·맞바꿈 거부가 빠졌습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 877.1 의 SHA·크기·기호 수·함수 크기·컴파일 줄 385/386·로그 310 이 맞음; `run.sh` 줄은 330 | `_facts1.out` 다시 읽음; python 으로 `run.sh` 에서 이 객체 줄 번호 → `[330]` | ✅ 330 을 사실에 더함 |
| `310.err` 는 162 B, `crfree` 경고(511 행) | python 으로 길이·글을 읽음(162 B, `kern_prot.c:511: warning: passing arg 1 of `kfree' …`); 07 511 행 `kfree(cr, sizeof(*cr));` | ✅ 내 오류 1 |
| 편집이 18 줄을 더해 경고가 529 행으로 | python `511 + 9 + 9` = 529, `613 + 18` = 631 | ✅ 관문을 '줄 번호 하나만 바뀐 글' 로 고침 |
| GCC 의 배치는 보장이 아님(점프 최적화) | GCC 2.7 의 펼치기·점프 최적화 동작은 이 저장소에서 확인할 수 없음(외부 주소만 제시됨) | ⚖️ 문구만 '예측' 으로 낮춤(주장 자체는 판정에 쓰지 않음) |
| 원본은 0 이면 검사 쪽으로 뜀 | otool 13730–13740 행(0xf000f38c `cmp`, 0xf000f390 `be,a 0xf000f3a8`, 0xf000f398 `mov %l0,%l2`, 0xf000f39c `mov %l0,%l1`)을 열어 봄 | ✅ |
| `uid_t`·`gid_t` 는 `short` | `07_kernel/nextdev/bsd/sys/types.h:122–123`, 스테이지 `src/bsd/sys/types.h:122–123` | ✅ |
| 덧붙일 후보 셋(연쇄 대입 차례, 선언 차례, `int` 지역) | 바이트로 정해지지 않는 가능성 주장. 원본 참 갈래는 `%l2 = %l0` 뒤 `%l3 = %l2` 로 07 의 `ruid = svuid = uid` 차례와 같음(`_side_setuid.out` +0x068–+0x074) | ⚖️ 이번에는 `r01` 하나만 돌리고, 실패하면 다음 계획의 후보로 적음 |
| 기호 관문(새 기호 없음)이 맞음 | 편집이 새 식별자를 쓰지 않음(`suser`·`ruid`·`svuid`·`uid` 만) | ✅ |
| 자체 시험은 `_active_u`·3,944 B 로 | `_facts1.out` 미정의 목록에 `_active_u`; `_side_setuid.out` +0x004 재배치 | ✅ 내 오류 3 |
| 새 줄 변조·묶음 중복·맞바꿈 시험 | 선례 `test_m5_sparc_vmres.py` 의 팔 줄 변조·묶음 두 번 시험을 다시 읽음 | ✅ 내 오류 4 |

### 877.6 결과(2026-11-15; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-kprot-20261115.json`)
- **구현**: 새 도구 `10_tools/reconstruction/m5_sparc_kprot.py`(`edit`·`unedit`·`expected_stderr`·`symbol_gate`·`stage`·`cmd`·`compare`)와 합성 시험 `test_m5_sparc_kprot.py`(5/5)를 두었습니다. 스테이지 `m5p877-stage`(631 줄), run `m5p877-sparc-1`(`scratch/p877/run877.sh`)을 돌렸습니다. 지문은 앞뒤가 같고 §876 과도 같습니다. 상태 `00 0`, stderr 는 예측대로 대조 글에서 `:511:` → `:529:` 만 바뀌었습니다.
- **판정**: 지지되지 않습니다(`gates_ok` true, `supported` false). L1 은 `NOT_MATCH`(`__TEXT,__text: unverified`)이고, `__text` 는 3,928 B 입니다(대조 3,920, 원본 3,944).
  - `__setuid` 276 B(원본 284)·`__setgid` 264 B(원본 272)만 원본과 다르고, 함수 25 개는 크기가 같습니다. 기호 관문은 통과했습니다.
  - `suser()` 검사의 갈래는 이제 원본과 같습니다(`be,a` 로 거짓이면 검사 쪽, 참 갈래가 바로 뒤).
  - **남은 차이**(두 함수 같은 꼴; `scratch/p877/_r01_align_setuid.out`·`_r01_align_setgid.out`·`_side_r01_setuid.out`):
    - 둘째 비교(`uid != svuid`)에서 원본은 `bne` 로 오류 쪽으로 뛰고, 성공 길은 `b` 로 합류합니다(`b`·`mov %l0,%l1`). 탐침은 07 과 같이 `be` 로 합류하고 오류 쪽이 바로 뒤에 옵니다.
    - 원본은 세 성공 길마다 `mov %l0,%l1` 을 두고, 탐침은 `uid` 를 미리 `%l4` 에 옮깁니다(`mov %l0,%l4`).
- **재현과 검증**: `compare` 를 두 번 돌린 기록이 바이트까지 같습니다. 독립 검증 `scratch/p877/verify877.py`(프로젝트 도구를 들이지 않음) 9 항목이 모두 통과했습니다. 07 불변, 스테이지 직접 구성, 명령·stderr·지문, 함수 크기, 갈래 낱말(+0x64 `be,a` 일치, +0x94 `be` 대 원본 `bne`)을 확인했습니다.
- **해석(다음 계획의 가설)**: 원본의 둘째 비교 꼴은 GCC 가 `if (A || B) ; else E` 를 펼친 꼴(참이면 빈 `then` 을 거쳐 합류, `B` 가 거짓이면 `else` 의 오류 쪽)과 맞아 보입니다. 즉 검사가 `uid == ruid || uid == svuid` 이면 통과, 아니면 `EPERM` 인 꼴입니다. 이것은 예측이고 다음 절에서 컴파일로 시험합니다. §877.2 의 다른 후보(연쇄 대입·선언 차례·`int` 지역)는 이 차이를 직접 겨누지 않아 뒤로 둡니다.
- **한계**: 07 반영과 집계는 바꾸지 않았습니다(179/23/2, 남은 17).

## 878. M5-SPARC-61 — `kern_prot` 의 SPARC 꼴 둘째: 검사를 `if (uid == ruid || uid == svuid) ; else 오류` 로(SPARC 탐침; 코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만)

### 878.1 사실(§877.6; python `scratch/p878/_facts.out`)
- §877 `r01`(`suser()` 참 갈래 먼저)로 `suser()` 검사의 갈래는 원본과 같아졌습니다. 이번에 겨누는 남은 차이는 두 함수 모두 검사 쪽 비교 배치입니다. 그 밖에 앞쪽의 `mov %l0,%l4`(`_setgid` 는 `%l5`), 성공 길의 `mov %l0,%l1` 자리, 레지스터 배정과 뒤 저장도 다릅니다(`scratch/p877/_r01_align_*.out` 둘째 줄, `_side_r01_*.out` +0x03c). 이것들이 배치에서 따라오는지는 컴파일로만 압니다.
  - 원본(`__setuid` [0xf000f3a8, 0xf000f3e0), 합류는 0xf000f3e0, 오류 쪽은 0xf000f3d4): `cmp uid,ruid; be,a 합류(mov %l0,%l1)`, `cmp uid,svuid; bne 오류(ld …)`, `b 합류; mov %l0,%l1`, 오류: `mov 1,%o0; b 끝; stb …`.
  - `r01` 탐침: `cmp; be 합류`, `cmp; be 합류`, 오류 쪽이 바로 뒤(07 의 `uid != ruid && uid != svuid` 꼴).
- 원본 꼴은 GCC 가 `if (A || B) ; else E` 를 펼친 꼴로 예측됩니다(공개 GCC 2.7.2.3 소스 사본 `scratch/p725/gccsrc/` 의 `stmt.c:2009` `do_jump (cond, next_label, …)`, `expr.c:9043` `TRUTH_ORIF_EXPR`, `jump.c:1737` 무조건 점프를 건너는 조건 점프 뒤집기, `:1790` 점프 사슬; NeXT 컴파일러와 같다는 증거는 아님). 조건 펼치기는 `A` 가 참이면 빈 `then` 으로, `B` 가 거짓이면 `else` 로 뛰고, `then` 끝에 `else` 를 건너는 `b` 를 둡니다. 점프 최적화가 `A` 의 `then` 경유를 합류로 바로 잇는 것으로 봅니다(예측이며 컴파일로만 확인).
- 대조·원본·컴파일 줄·대조 stderr(`310.err`, 162 B, 511 행 경고 한 건)는 §877.1 과 같습니다. 집계는 179/23/2, 남은 17. LOCK 은 없고 `m5p878-*` 는 없습니다.

### 878.2 방법(도구 `m5_sparc_kprot.py` 에 계획 878 부분을 더함; §877 부분은 그대로; 07 변경 없음)
1. **변형**(실행 전 고정, 하나): `s01` = §877 `r01` 의 팔을 다음 8 줄로 바꾼 꼴(두 함수; `gid`·`rgid`·`svgid` 도 같음; 613 → 635 줄, 표지는 278·287·295·322·331·339 행).
   ```
   #if	sparc	/* plan 878 (SPARC): the SPARC original tests suser() true first and the permission as an || (D024) */
   	if (suser())
   		ruid = svuid = uid;
   	else if (uid == ruid || uid == svuid)
   		;
   	else {
   		u.u_error = EPERM;
   		return;
   	}
   #else	/* plan 878 (SPARC) */
   	(07 278–284 행 그대로)
   #endif	/* plan 878 (SPARC) */
   ```
   - `edit878(main)` 은 §877 과 같은 앵커를 단정하고 `plan 878` 글자가 여섯 줄에 여섯 번임을 단정합니다. `unedit878` 은 07 본 파일로 되돌립니다. 뜻(권한 판정)은 07 과 같습니다(드모르간).
   - 대조 stderr 의 경고는 511 → 533 행으로 옮겨질 것으로 봅니다(python).
2. **스테이지** `m5p878-stage` = `m3p876-stage` 사본 + `kern_prot.c` 한 파일만.
3. **run** `m5p878-sparc-s01`: `m3p815-cc.cmd:385` 에서 `-o` 만 `stage/P878__L2_153__kern_prot.o` 로 바꿉니다. 지문은 앞뒤를 뜨고 §877 지문과 같아야 합니다.
4. **판정**(미리 정함; §877 과 같은 관문·지지 기준): stderr 는 대조 글에서 `:511:` → `:533:` 만 바뀐 글, 기호 관문은 대조와 같음, 지지는 사유 없는 OBJECT_MATCH(`__text` 3,944 B 가 0xf000ed4c, `__data` 4 B 가 0xf010b1c8)와 함수 27 개 크기가 원본 차례와 같음. 지지 안 되면 남은 낱말 차이를 남기고 다시 계획합니다.
5. **기록** `09_validation/reconstruction/m5-sparc-kprot-878-20261115.json`(두 번 돌려 같아야 함). §877 기록은 바꾸지 않습니다. §877 `compare` 를 다시 돌려, `tools` 칸의 `m5_sparc_kprot.py` 해시 하나만 빼고 나머지 모든 칸(다른 도구 해시 포함)이 기록과 같음을 봅니다(도구 파일을 고치므로).
   - 합성 시험(`test_m5_sparc_kprot.py` 에 더함): `edit878` 자리·줄 수·표지·`unedit878`, 앵커·아키텍처 글자·줄 더함 거부, 표지 글 변경·표지 줄 누락·떠도는 `#endif`·팔 줄 변조·묶음 중복·맞바꿈·하나만 거부, `expected_stderr` 의 줄 번호(533), §877 시험은 그대로 통과.
   - 독립 검증 `scratch/p878/verify878.py`(어느 결과든 프로젝트 도구를 들이지 않고, 07 불변·스테이지 글 직접 구성·명령·stderr·지문을 봄): 지지되면 §876 검증기의 엄격한 재배치 판독·기호 검사·자체 시험 다섯(외부 대상은 `_active_u`, 절 끝은 3,944 B)으로 두 절 전체가 원본과 같음을 봅니다. 지지되지 않으면 §877 검증기처럼 남은 차이를 다시 잽니다.
6. **m68k·x86 은 컴파일하지 않습니다.** 07 반영 꼴은 사용자 결정입니다.

### 878.3 하지 않는 것
- 07 변경, 덮어쓰기 변경, 머리 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 이전 기록·run 변경, 커밋

### 878.4 한계(미리 적음)
- 바이트가 같아도 원본 소스 표기는 증명되지 않습니다. 빈 문장 `;` 와 빈 블록 `{ }`(주석 포함) 등 다른 표기는 시험하지 않으며, 바이트가 같다고 해서 그 가운데 어느 것인지 가릴 수 없습니다.
- x86·m68k 는 07 꼴로 바이트가 같으므로 아키텍처별 갈래로 적습니다(판 차이인지 컴파일러 차이인지는 가리지 못함).

### 878.5 codex 검토와 재검증(작업 `ksyqyj85a`, 2026-11-15)
내 오류(먼저):
1. 초안은 '남은 차이는 검사 쪽' 이라고 적어, 앞쪽 `mov %l0,%l4`·레지스터 배정·뒤 저장 차이를 빠뜨렸습니다. 이번에 겨누는 차이로 좁혀 적었습니다.
2. 초안 878.4 는 `;` 와 `{ }` 가 '같은 트리' 라고 적었습니다. 확인하지 않은 주장이라 '시험하지 않음, 바이트로 가릴 수 없음' 으로 낮췄습니다.
3. 초안의 합성 시험 목록에 표지 글 변경·표지 누락·떠도는 `#endif` 가 빠졌고, 독립 검증의 공통 항목(스테이지 직접 구성·명령·stderr·지문)을 지지 갈래에서 적지 않았습니다.
4. 초안의 §877 회귀는 '도구 SHA 칸 말고' 로 넓게 적었습니다. 바뀌는 도구 하나(`m5_sparc_kprot.py`)의 해시만 빼도록 좁혔습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 878.1 의 갈래 설명은 맞으나 남은 차이가 더 있음(앞쪽 이동, 레지스터) | `_side_r01_setgid.out:17` `mov %l0,%l5`(+0x03c), `_r01_align_setuid.out` 둘째 줄 `insert … +0x3c` 을 열어 봄; otool 13743–13756 행 | ✅ 내 오류 1 |
| GCC 소스의 근거 줄(`stmt.c:2009`, `expr.c:9043`, `:9537`, `jump.c:1737`, `:1790`) | 저장된 사본 `scratch/p725/gccsrc/` 에서 각 줄을 열어 봄: `do_jump (cond, thiscond->data.cond.next_label, NULL_RTX)`, `case TRUTH_ORIF_EXPR:`, `do_jump_for_compare`, '조건 점프가 무조건 점프를 건넘', '점프로 가는 점프'; 사본 출처는 `scratch/p725/plan725_11.md:4`(GCC 2.7.2.3, 사용자 허락) | ✅ 예측의 근거로만 적음(NeXT 컴파일러와 같다는 증거 아님) |
| 뜻이 정확히 같음(`suser()` 한 번, `short` 비교) | 07 278·311 행, `types.h:122–123` `short` | ✅ |
| '같은 트리' 는 확인 안 됨 | 주장을 뒷받침할 근거를 찾지 않았음(`stmt.c:2964` 는 `expand_start_bindings` 시작) | ✅ 내 오류 2 |
| 줄 수 635·표지 자리·경고 533 이 맞음 | `_facts.out` 의 python 출력 | ✅ |
| 시험·검증·회귀 목록 보완 | §877 계획(이 파일 877.2)·`test_m5_sparc_kprot.py` 의 거부 시험, §877 기록의 `tools` 이름 여섯을 python 으로 읽음 | ✅ 내 오류 3·4 |

### 878.6 결과(2026-11-15; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-kprot-878-20261115.json`)
내 오류(먼저): 878.1 의 예측('`if (A || B) ; else E` 는 원본의 `bne` 오류 쪽 배치가 됨')이 틀렸습니다. GCC 는 이 꼴을 07 의 `&&` 꼴과 같은 코드로 냈고, `suser()` 갈래 배치까지 07 쪽(`bne,a`)으로 되돌아갔습니다.

- **구현**: `m5_sparc_kprot.py` 에 계획 878 부분(`edit878`·`unedit878`·`stage878`·`cmd878`·`compare878`; 편집·스테이지·명령·비교는 매개변수로 묶음)을 더했습니다. 시험 6/6 입니다. §877 `compare` 를 다시 돌린 결과는 `tools` 의 `m5_sparc_kprot.py` 해시 하나만 빼고 기록과 같습니다(`scratch/p878/re877.json`).
- **run** `m5p878-sparc-s01`: 지문은 앞뒤가 같고 §877 과도 같습니다. 상태 `00 0`, stderr 는 예측대로 `:511:` → `:533:` 만 바뀌었습니다.
- **판정**: 지지되지 않습니다(`gates_ok` true, `supported` false, L1 `NOT_MATCH`).
  - 객체의 `__text`(3,920 B)·`__data`(4 B) 바이트와 재배치 항목이 대조(07 꼴)와 같습니다. STABS 만 다릅니다. `__setuid` 272·`__setgid` 260 으로 대조와 같습니다.
- **재현과 검증**: `compare878` 를 두 번 돌린 기록이 바이트까지 같습니다. 독립 검증 `scratch/p878/verify878.py` 8 항목이 모두 통과했습니다(07 불변, 스테이지 직접 구성, 명령·stderr·지문, 절·재배치·기호가 대조와 같음, 기록, `verify877` 9/9 그대로).
- **뜻**: 원본의 검사 배치는 검사 조건을 `||`·빈 `then` 으로 바꾸는 것만으로는 나오지 않습니다. §877 `r01`(갈래 차례만 바꿈)이 지금까지 가장 가깝습니다(두 함수 각 −8 B).
- **다음 후보**(이번에는 돌리지 않음): `r01` 위에 §877.2 의 후보 셋 — (가) 연쇄 대입 차례(`svuid = ruid = uid`), (나) 선언 차례, (다) 요청 id 를 `int` 지역으로(초기화의 캐스트 유지). 셋 다 원본의 `mov %l0,%l1` 자리·레지스터 배정을 겨누지만 바이트로 정해지는 근거는 없습니다.
- **한계**: 07 반영과 집계는 바꾸지 않았습니다(179/23/2, 남은 17).

## 879. M5-SPARC-62 — `xdr_mbuf` 의 SPARC 정렬 검사 꼴(§849 `xdr_mem` `t01` 과 같은 꼴)을 원본 바이트로 작성해 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만)

### 879.1 사실(python·열람; `scratch/p879/facts1.py`·`_facts1.out`·`_calc.out`, 맞대기 `_side_xdrmbuf_getlong.out`·`_side_xdrmbuf_putlong.out`·`_side_xdrmbuf_inline.out`)
- **고른 까닭**: `kern_prot` 은 §877–§878 의 두 탐침이 지지되지 않았고, 남은 후보에 바이트 근거가 없습니다. 그래서 선례가 뚜렷한 객체를 먼저 봅니다. `xdr_mbuf` 는 §849 `xdr_mem` 과 같은 세 함수가 같은 양만큼 늘어난 꼴입니다.
- **소스**: SPARC·m68k·x86 모두 07 본 파일 `07_kernel/src/bsd/rpc/xdr_mbuf.c` 를 컴파일합니다.
  - 301 줄, SHA `66215cb8…`. PROVENANCE 412 행 `nextmach`(NeXTMach `mk-108.1/rpc/xdr_mbuf.c` 그대로).
  - 덮어쓰기는 없습니다. `m3p832-stage`·`m3p876-stage` 의 파일은 07 본 파일과 같습니다. 파일에 `sparc`·`m68k`·`plan 87` 글자는 없습니다.
  - 95 행 `*lp = ntohl(*((long *)(xdrs->x_private)));`(`getlong`), 122 행 `*(long *)xdrs->x_private = htonl(*lp);`(`putlong`), 295 행 `if (xdrs->x_handy >= len) {`(`inline`).
- **지금 SPARC 객체** `V815__`·`V832__L2_085__xdr_mbuf_117.o`(같은 SHA `e5f81a11…`): `__text` 1,112 B · `__data` 160 B, 함수 11 개(모두 외부). L1 `NOT_MATCH`(사유 `__TEXT,__text: unverified`, `__DATA,__data: unverified`, `__DATA,__data: 0 refs differ, 8 unverified`; `__data` 는 기호로 0xf010e0b0).
- **원본** `sparc-130` [0xf0045c28, 0xf00460e0) = 1,208 B, 함수 11 개(이름·차례가 객체와 같음). `getlong` 176(객체 140)·`putlong` 176(140)·`inline` 72(48)만 다르고, 합 96 B = 1,208 − 1,112 입니다(python). `__data` 160 B 의 끝 0xf010e150 은 `xdr_mem` 의 `__data` 시작과 맞닿습니다.
- **원본 낱말**(맞대기):
  - `getlong`(0xf0045c6c): 끝 쪽에서 `x_private` 를 읽어 `btst 0x3` → 0 이 아니면 `bcopy(x_private, lp, 4)`; `btst 0x3,%i1`(`lp`) → 0 이면 `*lp = *(long *)x_private`(`be,a` 지연 칸의 `ld`), 아니면 `bcopy`. 그 뒤 `x_private += 4`, TRUE. 앞쪽(`x_handy` 검사·다음 mbuf)은 객체와 같습니다.
  - `putlong`: 같은 검사 뒤 `bcopy(lp, x_private, 4)` 또는 `*(long *)x_private = *lp`.
  - `inline`(0xf0046098): `x_handy >= len` 이면 `x_private & 3` 을 보고, 어긋나면 따로 `clr %i0` 로 0 을 돌려줍니다.
  - §849 의 `xdr_mem` 원본과 같은 꼴입니다. SPARC 에서 `ntohl`·`htonl` 은 코드가 없습니다.
- **해석**: m68k·x86 은 07 꼴(검사 없음)로 바이트가 같으므로 SPARC 만의 글입니다(D024 작성; 참조 NeXTMach 에는 검사 없음).
- **기호**(대조): SECT 12(텍스트 외부 11 + 데이터 외부 `_xdrmbuf_ops` 0), COMMON 8, UNDF 4(`_bcopy`·`_mclgetx`·`_printf`·`_xdr_u_int`), 지역 없음. `_bcopy` 는 이미 미정의라 새 기호가 없을 것으로 봅니다.
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:22`(`-c`; 23 행은 `-M`). 대조 run `m3p832-cc/run.sh:40` 의 로그는 `20.err`, 0 B(python 으로 잼).
- **집계**: 179/23/2, 남은 17. LOCK 은 없고 `m5p879-*` 는 없습니다.

### 879.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_xdrmbuf.py`; 07 변경 없음)
1. **변형**(실행 전 고정, 하나): `t01` = §850 `xdr_mem` 덮어쓰기와 같은 꼴(바꾼 줄·새 줄 끝에 `\t/* plan 879 (SPARC) */`; 301 → 309 줄, 표지 10 줄).
   - 95 행 → `\tif (((int)xdrs->x_private & 3) || ((int)lp & 3))` / `\t\tbcopy(xdrs->x_private, (caddr_t)lp, sizeof(long));` / `\telse` / `\t` + 07 95 행 글.
   - 122 행 → 같은 검사 / `\t\tbcopy((caddr_t)lp, xdrs->x_private, sizeof(long));` / `\telse` / `\t` + 07 122 행 글.
   - 295 행 뒤 → `\t\tif ((int)xdrs->x_private & 3)` / `\t\t\treturn (0);`.
   - `edit(main)` 은 앵커 세 줄·줄 수·아키텍처 글자 없음을 단정하고, 표지 줄 자리와 글자 수(열)를 단정합니다. `unedit` 은 표지 줄을 떼고 들여쓴 줄을 되돌려 07 본 파일로 되돌립니다.
2. **스테이지** `m5p879-stage` = `m3p876-stage` 사본 + `xdr_mbuf.c` 한 파일만.
3. **run** `m5p879-sparc-t01`: `m3p815-cc.cmd:22` 에서 `-o` 만 `stage/P879__L2_085__xdr_mbuf_117.o`. 지문은 앞뒤를 뜨고 §878 지문과 같아야 합니다.
4. **판정**(미리 정함):
   - 관문: run 무결성, 종료 0, stderr 0 B(대조 `20.err` 와 같음), `tools.actual` = `m3p832-cc`, 대조 객체·이미지 SHA.
   - 기호 관문(대조와 이름으로): 텍스트 외부 11 이름·결합(오프셋은 원본 함수 크기로), 데이터 외부 1 이름·오프셋, COMMON 8 이름·크기, 미정의 4 이름·결합이 같음. 지역 없음, 절 둘, 중복 없음.
   - 지지: 사유 없는 OBJECT_MATCH(`__text` 1,208 B 가 0xf0045c28, `__data` 160 B 가 0xf010e0b0), 함수 11 개 크기가 원본 차례와 같음.
   - 지지 안 되면 함수별 차이를 남기고 다시 계획합니다.
5. **m68k·x86 은 컴파일하지 않습니다.** 07 반영 꼴은 사용자 결정입니다.
6. **기록** `09_validation/reconstruction/m5-sparc-xdrmbuf-20261115.json`(두 번 돌려 같아야 함).
   - 합성 시험(`test_m5_sparc_xdrmbuf.py`): 편집 자리·줄 수·표지, `unedit`, 앵커 변조·아키텍처 글자·줄 더함 거부, 표지 글 변경·표지 줄 하나 지움·표지 없는 줄 변조 거부, 기호 관문 거부(텍스트 결합, 중복, 지역, 데이터 오프셋, COMMON 크기, 미정의 더함·빠짐·결합, 다른 절), `manifest_entry`.
   - 독립 검증 `scratch/p879/verify879.py`(프로젝트 도구를 들이지 않음). 어느 결과든 07 불변, 스테이지 글 직접 구성, 명령·stderr·지문을 봅니다. 지지되지 않으면 함수별 크기·차이를 따로 다시 잽니다(§877·§878 꼴). 지지되면 엄격한 재배치 판독으로 두 절 전체가 원본과 같음, 텍스트 기호 11 의 (오프셋, 이름) = 원본, 데이터·COMMON·미정의 = 대조, ops 표 8 칸이 07 차례대로 함수 주소를 가리킴, 자체 시험 다섯(데이터 더할 값 버림, 외부 대상 `_bcopy` 이동, 낱말 바꿈, 어긋난·절 끝(1,208 B) 가짜 재배치).

### 879.3 하지 않는 것
- 07 변경, 덮어쓰기 변경, 머리 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 이전 기록·run 변경, 커밋

### 879.4 한계(미리 적음)
- 바이트가 같아도 원본 소스 표기는 증명되지 않습니다. 표기는 §849·§850 `xdr_mem` 의 꼴을 따른 추정입니다.

### 879.5 codex 검토와 재검증(작업 `kpvw5owpz`, 2026-11-15)
내 오류(먼저): 초안의 독립 검증은 원본과의 전체 일치를 조건 없이 요구해, 지지되지 않는 결과(정상적인 탐침 결과)일 때의 검증 경로가 없었습니다. 공통 무결성 검사와 결과별 검사로 나눴습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 879.1 사실(줄·SHA·크기·기호·L1 사유·컴파일 줄 22·`run.sh:40`·`20.err` 0 B)이 맞음 | `_facts1.out` 다시 읽음; `run.sh` 40 행 끝 `2> stage/_log/20.err; echo "20 $?"` 를 열어 봄 | ✅ |
| 원본 해독(`x_private` 검사 먼저, `lp` 다음, `be,a` 지연 칸 `ld`, `bcopy` 인자 차례, `inline` 의 따로 된 `clr %i0`)이 맞음 | otool 70385–70390(`btst 0x3,%o0`; `bne`; `mov %i1,%o1`), 70430–70434(`putlong`, `x_private` 를 `%o1` 로), 70639–70643(`inline` `btst 0x3,%g2`; `be,a`) 를 열어 봄 | ✅ |
| `xdr_mem` 덮어쓰기 꼴과 같고, 대입문은 각 본 파일 표기를 지님; SPARC `ntohl`·`htonl` 은 그대로 값 | `xdr_mem` 덮어쓰기 80 행(앞 절 차이 파일), 스테이지 `src/bsd/sparc/endian.h:71–72` `#define ntohl(x) (x)` | ✅(최종 일치는 컴파일로 판정) |
| 309 줄·표지 10 줄(95–98·125–128·302–303 행) | 구현의 합성 시험에서 python 으로 단정함(아래 결과) | ✅(구현에서 확인) |
| 지지 안 될 때의 검증 경로가 없음 | 초안 38 행과 §878 방법(이 파일 878.2)을 맞대어 읽음 | ✅ 내 오류 |

### 879.6 결과(2026-11-15; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-xdrmbuf-20261115.json`)
내 오류(먼저): 계획의 자체 시험 '데이터 더할 값 버림' 은 외부 HI22/LO10 재배치에만 걸리는데, 이 객체에는 외부 HI22/LO10 이 하나도 없습니다(지역 10 개, python). 그래서 첫 실행에서 그 시험이 실패를 내지 못했습니다. 계획 때 이 객체에 맞는지 보지 않은 탓입니다. 같은 뜻(더할 값을 버리지 않고 비교함)의 시험으로, 첫 지역 LO10 낱말의 더할 값 비트를 바꾸면 그 자리에서 비교가 실패함을 보도록 바꿨습니다.

- **구현**: 새 도구 `10_tools/reconstruction/m5_sparc_xdrmbuf.py`(`edit`·`unedit`·`symbol_gate`·`stage`·`cmd`·`compare`)와 합성 시험 `test_m5_sparc_xdrmbuf.py`(4/4; 표지 줄 95–98·125–128·302–303 단정)를 두었습니다. 스테이지 `m5p879-stage`(309 줄), run `m5p879-sparc-t01`(`scratch/p879/run879.sh`)을 돌렸습니다. 지문은 앞뒤가 같고 §878 과도 같습니다. 상태 `00 0`, stderr 0 B(대조 `20.err` 와 같음)입니다.
- **판정**: 지지됩니다(`supported` true).
  - 사유 없는 OBJECT_MATCH 입니다. `__text` 1,208 B 가 0xf0045c28, `__data` 160 B 가 0xf010e0b0 에 놓입니다.
  - 함수 11 개의 크기가 원본 차례와 같습니다(`getlong`·`putlong` 176, `inline` 72). 기호 관문을 통과했습니다(새 기호 없음).
- **재현과 검증**: `compare` 를 두 번 돌린 기록이 바이트까지 같습니다. 독립 검증 `scratch/p879/verify879.py`(프로젝트 도구를 들이지 않음) 12 항목이 모두 통과했습니다.
  - 07 불변, 스테이지 글 직접 구성, 명령·stderr·지문을 확인했습니다.
  - 엄격한 재배치 판독으로 두 절 전체가 원본과 같습니다. 텍스트 기호 11 의 (오프셋, 이름)이 원본과 같고, 데이터·COMMON·미정의가 대조와 같습니다.
  - 원본 ops 표 8 칸이 07 37–44 행 차례대로 원본 함수 주소를 가리킵니다.
  - 자체 시험 다섯(지역 LO10 더할 값 바꿈, `_bcopy` 대상 이동, 낱말 바꿈, 어긋난·절 끝 가짜 재배치)이 각각 비교를 실패시켰습니다.
- **해석과 한계**: SPARC 183.34 의 `xdr_mbuf` 는 `xdr_mem` 과 같이 `getlong`·`putlong` 의 정렬 검사와 `bcopy`, `inline` 의 정렬 검사가 더해진 꼴입니다. m68k·x86 은 07 꼴이므로 SPARC 만의 글입니다. 표기는 §850 꼴을 따른 추정이고 바이트로 증명되지 않습니다. 반영 꼴은 사용자 결정이고 집계는 그대로입니다(179/23/2, 남은 17).

## 880. M5-SPARC-63 — D216: `xdr_mbuf.c` 의 SPARC 꼴(§879 `t01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만)

### 880.1 사실(python·열람; `scratch/p880/facts.py`, 출력 `_facts.out`)
- **D216**(사용자 확정): `07_kernel/v183.34/sparc/src/bsd/rpc/xdr_mbuf.c` = 07 본 파일 + 표지 10 줄(309 줄; 표지 `plan 880 (SPARC)`). 공통·m68k 덮어쓰기는 만들지 않고, 07 본 트리는 바꾸지 않습니다. 선례는 §850(`xdr_mem`, D202)·§876(07 본 파일에서 직접 만드는 SPARC 덮어쓰기)입니다.
- **07 본 파일** `07_kernel/src/bsd/rpc/xdr_mbuf.c`(301 줄, SHA `66215cb8…`, git 에서 바뀌지 않음). PROVENANCE 412 행 `nextmach`(NeXTMach `f6bdb9c3…` `mk-108.1/rpc/xdr_mbuf.c`, 고지는 파일 안). 1–4 행이 Sun Microsystems 1988 저작권 머리이고, 덮어쓰기는 앞 94 줄을 그대로 지니므로 이 머리도 그대로입니다.
- **§879 탐침**: 스테이지 `m5p879-stage` 의 파일(309 줄, SHA `4fad065e…`)에는 `plan 879 (SPARC)` 가 열 줄(95–98·125–128·302–303)에 있습니다. 객체 `P879__L2_085__xdr_mbuf_117.o` 는 사유 없는 OBJECT_MATCH 입니다.
- **SPARC 덮어쓰기 트리** `src/bsd/rpc/` 에는 `xdr_mem.c` 만 있고 `xdr_mbuf.c` 는 없습니다. 공통·m68k 덮어쓰기에도 없습니다. `SPARC_C` 는 열여덟이고, 마지막 계획은 876(관문 39, 모두 통과)입니다. `m3p876-stage` 의 파일은 07 본 파일과 같습니다.
- **집계 기준**(python): `changes_880()` = `changes_876()`(열둘) + §876 의 `changed`, 모두 열셋입니다. 적용하면 179/23/2/17 이고, 이번 객체를 적용하면 180/23/2/16 입니다.
- **링크**: 새 기호가 없습니다(§879).
- 기록 줄 수: PROVENANCE 1315, MODIFICATIONS 850, `v183.34/README.md` 60, DECISIONS 220(D216 기록함). LOCK 없음, `m3p880-*` 없음.

### 880.2 방법
1. **07 파일**: `xdrmbuf_build(main, n)` 이 07 본 파일에서 직접 만듭니다(`stage_sparc.py` 안의 자체 구현; §850 `xdrmem_build` 와 같은 짜임).
   - 표지 글은 §879 와 같고 번호만 다릅니다(`\t/* plan n (SPARC) */`). 반영 글은 `xdrmbuf_build(07, 880)`(309 줄)입니다.
   - 단정: 앵커(95·122·295 행 글, 각 한 번, 줄 수, `sparc`·`m68k`·`plan 87` 글자 없음), 표지 줄 자리 열과 글자 열 번, `xdrmbuf_build(07, 879)` = 고정된 §879 스테이지 파일.
   - 차이 `06_reconstruction/evidence/sparc-xdr_mbuf.diff`(`diff -u`, 07 본 파일 대비).
   - `PROVENANCE.tsv` 1 행(1315 → 1316; 일곱 칸; §850 `xdr_mem` 행의 꼴, `nextmach+derived`, NeXTMach URL·커밋, 07 본 파일 경유 SHA, D013·D024·D216, `mk-108.1/rpc/xdr_mbuf.c (xdrmbuf_getlong, xdrmbuf_putlong, xdrmbuf_inline)`, 고지는 파일 안·정렬 검사 줄은 작성(D024), 편집 설명·근거·차이 파일·덮어쓰기 SHA, §879·§880 기록).
   - `MODIFICATIONS.md` 1 행(850 → 851). `v183.34/README.md` 46 행에 문장 하나를 더합니다(60 줄 그대로). HANDOFF·STATUS·표준 문서·메모리를 고칩니다.
2. **`stage_sparc.py --plan 880`**:
   - `SPARC_C` 에 `'src/bsd/rpc/xdr_mbuf.c': 880`, `STAGE_876`, `XB_*` 를 둡니다.
   - `xdrmbuf_build`·`xdrmbuf_restore`·`xdrmbuf_number_back`(줄 자리 열·바꿈 열 단정, `plan 879` 글자 없음)·`precheck_880` 을 둡니다. 사전 검사는 비교 스테이지 `m3p876-stage`, 다른 파일 하나, build·번호 되돌림 = 고정 탐침, 출처를 봅니다.
   - 관문: 876 관문 39 + `sparc876`, 모두 40 개. 선택 두 곳, 허용 목록, 머리 설명을 고칩니다. 스테이지는 `m3p880-stage` 입니다.
3. **run** `m3p880-cc`: `m3p815-cc.cmd:22` 에서 `-o` 만 `stage/V880__L2_085__xdr_mbuf_117.o` 로. 지문은 앞뒤를 뜨고 §879 지문과 같아야 합니다.
4. **판정**(미리 정함; `m5_sparc_xdrmbuf.py` 에 `adopt-cmd`·`adopt-compare`·`changes_880`):
   - run 무결성, 종료 0, stderr 0 B(§879 run 과 같음), `tools.actual` 이 §879 run·`m3p832-cc` 와 같음.
   - 새 객체가 §879 객체와 파일째 같음. L1 사유 없는 OBJECT_MATCH, 배치 0xf0045c28·0xf010e0b0.
   - 매니페스트(계획 880, 사전 검사 3, 출처, `replaced` 에 한 번), 관문 40(§876 이름 + `sparc876`), PROVENANCE·MODIFICATIONS.
   - 재집계 179/23/2/17 → 180/23/2/16.
   - 기록 `09_validation/reconstruction/m5-sparc-xdrmbuf-adopt-20261115.json`(소비 기록·도구 해시·한계; 한계는 §879 를 이어받음). 두 번 돌려 같아야 합니다.
   - 합성 시험(`test_stage_sparc.py`·`test_m5_sparc_xdrmbuf.py` 에 더함):
     - `xdrmbuf_restore`: 누락·중복·표지 열 줄 각각 변조, 묶음 옮김, 표지 없는 줄 변조, 추가 표지, 탐침 꼴, 표지 글 변경, build 앵커, 07 변경 거부.
     - 번호 되돌림 = 고정 탐침, 880 문턱(앞 계획 열아홉에서 `skip`).
     - `precheck_880` 음성 시험 여섯 가지(출처, 경로 집합, 다른 파일, build 아님, 고정 탐침 아님, 탐침 꼴).
     - `changes_880` 재집계 시험(열셋, 하나 빼면 다름, 중복 거부).
   - 회귀(출력은 `scratch/p880/`): §876 의 스물아홉 + §876 `adopt-compare` + §877 `compare` + §878 `compare878` + §879 `compare`, 모두 서른셋이 도구 SHA 칸 말고 기록과 같아야 합니다.
   - 독립 검증 `scratch/p880/verify880.py`(프로젝트 도구를 들이지 않음):
     - §879 의 엄격한 재배치 판독·기호 검사·ops 표·자체 시험 다섯(지역 LO10 더할 값, `_bcopy` 이동, 낱말, 어긋난·절 끝 1,208 B)을 이어받습니다.
     - 덮어쓰기를 직접 구성하고, 고정 탐침과 번호만 다름(표지 열 줄)을 확인합니다. 앞 94 줄(머리 고지 포함)이 07 과 같음을 봅니다. 차이 파일을 재생성합니다.
     - 스테이지·명령·stderr·지문·매니페스트를 확인합니다. 객체 = §879 객체이고 원본과 같아야 합니다.
     - 자체 재집계: §815 기록에서 명시 변경 기록 스물둘(§876 검증기의 스물하나 + §876 기록)을 적용하면 179/23/2/17, 이번 기록을 더한 스물셋이면 180/23/2/16.
     - 관문 40, 기록(백업 앞부분 + 첫 행; DECISIONS D216).
     - 가장 새 객체 목록(832 + 834…880, 221 단위, 반영 run 스물)에 키 중복·예상 밖 키가 없습니다.
     - `verify876` 20/20 이 그대로 통과합니다. `verify879` 는 첫 항목('덮어쓰기 없음' 전제)만 실패하고 나머지 11 은 통과해야 합니다(검증기는 고치지 않음).

### 880.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, 머리 변경, 이전 기록·run·스테이지 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 880.4 codex 검토와 재검증(작업 `kx2ia73z2`, 2026-11-15)
내 오류: 이번 검토에서 드러난 계획의 오류는 없습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 880.1 사실이 맞음 | `_facts.out`(python) 을 다시 읽음 | ✅ |
| §876 선례의 접점·시험·기록·검증·회귀가 빠짐없음 | 계획 876.2 와 이 초안을 맞대어 읽음; `stage_sparc.py` 의 선택 두 곳·관문 사슬·허용 목록은 구현에서 고침 | ✅ |
| 독립 재집계 목록 스물둘 → 스물셋 | `verify876.py` 의 `recs` 를 python 으로 셈 → 21(+ §876 기록 = 22) | ✅ |
| `verify879` 첫 항목이 덮어쓰기 없음을 요구 | `verify879.py:64–68` 을 열어 봄 | ✅ 반영 뒤 실패가 의도된 것 |
| 회귀 서른셋 목록 | §876 `regress.py` 의 스물아홉 + 넷(계획대로) | ✅(실행 결과는 구현에서 직접 냄) |
| '33/33 다시 돌려 기록과 같음'·'덮어쓰기를 모의해 verify876 20/20' | codex 는 읽기 전용이고 `scratch/p880` 에 그 출력이 없음 | ⏭️ 근거로 쓰지 않음; 구현에서 직접 돌림 |
| 오래된 검증기(`verify850`·`verify828`)는 이미 시간 의존 조건으로 실패 | 이번 절과 무관(메모리의 기존 기록과 같음) | ⏭️ |
| PROVENANCE 행 꼴이 `xdr_mem` 행(1303)과 맞음 | PROVENANCE 1303·412 행을 열어 봄 | ✅ |

### 880.5 결과(2026-11-15; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-xdrmbuf-adopt-20261115.json`)
내 오류(먼저): `test_stage_sparc` 에 더한 시험 하나가 '표지 글을 바꾼 덮어쓰기에 `xdrmbuf_number_back` 이 None' 이라고 기대했습니다. 이 함수는 표지 자리·개수만 보므로 값을 돌려주는 것이 설계이고, 그 꼴은 사전 검사의 build 비교와 고정 탐침 비교에서 거부됩니다. 기대를 '돌려준 값이 고정 탐침과 다름' 으로 고쳤습니다(도구는 고치지 않음).

- **07 파일**: `07_kernel/v183.34/sparc/src/bsd/rpc/xdr_mbuf.c`(309 줄, SHA `90061c55…`)는 `xdrmbuf_build(07, 880)` 입니다. 표지 `plan 880 (SPARC)` 10 줄(95–98·125–128·302–303 행)을 담고, 앞 94 줄(Sun 머리 포함)은 07 본 파일과 같으며, 고정된 §879 스테이지 파일과는 표지 번호만 다릅니다. 차이는 `06_reconstruction/evidence/sparc-xdr_mbuf.diff`(35 줄)입니다.
  - 기록: `PROVENANCE.tsv` 1316 줄(`nextmach+derived`, 일곱 칸, D216), `MODIFICATIONS.md` 851 줄, `DECISIONS.md` D216(220 줄), `v183.34/README.md` 46 행에 문장 하나(60 줄 그대로).
  - 07 본 트리는 그대로이고, 공통·m68k 덮어쓰기는 없습니다.
- **도구**: `stage_sparc.py --plan 880`(`SPARC_C` 열아홉, `STAGE_876`·`XB_*`, `xdrmbuf_build`·`xdrmbuf_restore`·`xdrmbuf_number_back`·`precheck_880`, 관문 `sparc876`, 선택·허용 목록, 머리 설명). `m5_sparc_xdrmbuf.py` 에 `adopt-cmd`·`adopt-compare`·`changes_880`. 시험은 `test_stage_sparc` 30/30, `test_m5_sparc_xdrmbuf` 5/5 이고, SPARC 시험 파일 32 개가 모두 통과했습니다.
- **스테이지·관문**: `m3p880-stage`(파일 891, 사전 검사 3/3, `replaced` 에 한 번). 관문 40 개가 모두 참이고, 이름 집합은 §876 이름 + `sparc876` 입니다.
- **run** `m3p880-cc`: 명령은 `m3p815-cc.cmd:22` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 0 B, `output.manifest` 가 맞습니다. 지문은 앞뒤가 같고 §879 와도 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`): 새 객체 `V880__L2_085__xdr_mbuf_117.o` 가 §879 객체와 파일째 같고, L1 은 사유 없는 OBJECT_MATCH(배치 0xf0045c28·0xf010e0b0)입니다.
- **집계.** OBJECT_MATCH 179 → **180**(`xdr_mbuf`) + CODE+BSS_INFERRED 23 + L1_RESOLVED_MATCH 2 입니다. 남은 것은 **16** 입니다.
- **링크**: 새 기호가 없습니다. 가장 새 객체 목록(221, 반영 run 20)에 키 중복·예상 밖 키가 없습니다.
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 회귀 서른셋이 모두 도구 SHA 칸 말고 기록과 같습니다(§876 의 스물아홉 + §876 `adopt-compare` + §877 `compare` + §878 `compare878` + §879 `compare`).
  - 독립 검증 `scratch/p880/verify880.py`(프로젝트 도구를 들이지 않음) 20 항목이 모두 통과했습니다. 재집계는 §815 기록에서 명시 변경 기록 스물둘 + 이번 기록으로 했습니다.
  - `verify876` 20/20 이 그대로 통과합니다. `verify879` 는 계획대로 첫 항목('덮어쓰기 없음' 전제)만 실패하고 나머지 11 은 통과합니다.
- **한계**: 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다(§850 꼴을 따른 추정). m68k·x86 은 컴파일하지 않았고, 그 스테이지가 그대로임을 관문으로 보였습니다.

## 881. M5-SPARC-64 — `mach_clock` 의 SPARC 꼴: `time_of_boot` 와 그 갱신 두 줄이 없음(m68k 계획 473 꼴, SPARC 탐침; 코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만)

### 881.1 사실(python·열람; `scratch/p881/facts1.py`·`_facts1.out`·`_m68k.out`·`_side_clock_interrupt.out`)
- **고른 까닭**: 남은 16 가운데 m68k 덮어쓰기를 지닌 `mach_clock` 은 m68k 계획 473 의 원인(`time_of_boot` 없음)과 같은 표지가 원본에 보입니다(아래). `kern_prot` 은 바이트 근거가 있는 후보가 없어 뒤로 둡니다.
- **소스**: SPARC 는 07 본 파일 `07_kernel/src/kern/mach_clock.c` 를 컴파일합니다.
  - 382 줄, SHA `27ca00ba…`. PROVENANCE 595 행 `mach4`(Mach4 `mach4/kernel/kern/mach_clock.c`, 작성 줄 D024).
  - 공통·SPARC 덮어쓰기는 없습니다. `m3p832-stage`·`m3p876-stage` 의 파일은 07 본 파일과 같습니다. `sparc` 글자는 없고, `m68k` 글자는 201 행 주석 하나입니다(`plan 473 (D091): … as in the m68k original`).
  - 63 행 `unsigned long long\ttime_of_boot;\t/* plan 235: … */`, 182 행 `\t\t    time_of_boot -= tickdelta * 1000;\t/* plan 235 */`, 187 행 `… += …`. 계획 235 에서 x86 바이트로 쓴 줄입니다(x86 전용).
- **m68k 덮어쓰기**(계획 473, 388 줄, SHA `3ec202c4…`, git 에서 바뀌지 않음): 이 세 줄을 각각 `#ifndef\tm68k\t/* plan 473 (m68k): no _time_of_boot in the m68k original */` / `#endif\t/* plan 473 (m68k) */` 로 감쌉니다(표지 줄 63·65·184·186·191·193; 207 행은 07 의 201 행 주석). 이 여섯 줄만 빼면 07 본 파일과 같습니다(`_m68k2.out`; `_m68k.out` 셋째 줄의 False 는 내가 `plan 473` 글자 든 줄을 모두 빼 201 행 주석까지 지운 잘못된 검사).
- **지금 SPARC 객체** `V815__`·`V832__L2_339__mach_clock.o`(같은 SHA `18a1f212…`): `__text` 1,548 B · `__data` 59 B · `__bss` 4 B. 함수 10 개(외부 9 + 지역 `_service_timer` 오프셋 500, 104 B). L1 `NOT_MATCH`(사유 `__TEXT,__text: unverified`, `__DATA,__bss: unverified`; `__data` 는 기호로 0xf010fbe0).
- **원본** `sparc-178` [0xf00697b8, 0xf0069d60) = 1,448 B(객체보다 100 B 짧음, python). 원본 기호표에 `_time_of_boot` 가 없습니다.
  - `save` 자리(otool 목록)로 보면 `_clock_interrupt` 는 0xf00697b8–0xf0069948 = 400 B(객체 500 B)이고, 이름 없는 함수 0xf0069948–0xf00699b0 = 104 B 가 객체의 `_service_timer`(104 B) 자리입니다. 나머지 여덟 함수는 크기가 같습니다(python).
  - 객체에서 182·187 행 낱말은 11 + 12 = 23 낱말(92 B, STABS 줄 번호로 셈; 183 행으로 적힌 빼기 쪽 `std` 를 더하면 96 B, 원본이 두 갈래의 `timedelta` 저장 하나를 함께 쓰는 몫을 더하면 100 B 로 볼 수 있음 — 예측)이고, `_time_of_boot` 의 `ldd`/`subcc`·`subx`/`addcc`·`addx`/`std` 입니다. 곱하기 1000 은 자리 옮김이라 도우미 호출이 없습니다.
- **기호**(대조): SECT 텍스트 외부 9·지역 1(`_service_timer`), 데이터 외부 8, `__bss` 지역 1(`_timer_lock` 0), COMMON 2(`_master_cpu` 8, `_time_of_boot` 8), UNDF 25.
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:491`(`-c`; 492 행은 `-M`). 대조 run `m3p832-cc/run.sh:436` 의 로그는 `416.err`, 0 B(python 으로 잼).
- **집계**: 180/23/2, 남은 16. LOCK 은 없습니다.

### 881.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_mclock.py`; 07 변경 없음)
1. **변형**(실행 전 고정, 하나): `d01` = m68k 계획 473 의 묶음 셋을 SPARC 로 옮긴 꼴(388 줄).
   - 표지 줄을 `#ifndef\tsparc\t/* plan 881 (SPARC): no _time_of_boot in the SPARC original */` / `#endif\t/* plan 881 (SPARC) */` 로 둡니다.
   - `edit(main, m68k)` 은 m68k 덮어쓰기가 07 본 파일 + 표지 여섯 줄(그 자리)임을 먼저 단정하고, 같은 자리에 SPARC 표지를 둡니다. 결과에 `plan 473 (m68k)` 표지 줄이 없고 `plan 881` 글자가 여섯 줄에 여섯 번임을 단정합니다. `unedit` 은 07 본 파일로 되돌립니다.
2. **스테이지** `m5p881-stage` = `m3p876-stage` 사본 + `mach_clock.c` 한 파일만.
3. **run** `m5p881-sparc-1`: `m3p815-cc.cmd:491` 에서 `-o` 만 `stage/P881__L2_339__mach_clock.o`. 지문은 앞뒤를 뜨고 §880 지문과 같아야 합니다.
4. **판정**(미리 정함):
   - 관문: run 무결성, 종료 0, stderr 0 B(대조와 같음), `tools.actual` = `m3p832-cc`, 대조 객체·이미지 SHA.
   - 기호 관문(대조와 이름으로): 텍스트 외부 9 이름·결합, 지역은 `_service_timer`(텍스트, 오프셋 400)·`_timer_lock`(`__bss`, 0) 둘, 데이터 외부 8 이름·오프셋, COMMON 은 대조에서 `_time_of_boot` 하나만 빠진 `_master_cpu` 8, 미정의 25 이름·결합 같음, 절은 `__text`·`__data`·`__bss` 셋, 중복 없음.
   - 지지(텍스트·데이터): `compare()` 에서 `__text` 1,448 B 가 0xf00697b8, `__data` 59 B 가 0xf010fbe0 에 놓이고, 사유가 없거나 `__DATA,__bss: unverified` 하나뿐이며, 함수 크기가 원본 차례와 같음(지역 `_service_timer` 104 B 는 오프셋 400).
   - 사유가 `__bss` 하나만 남으면 '텍스트·데이터 지지, bss 미검증' 으로 적습니다. bss 자리 판정(§825 방법, CODE+BSS_INFERRED 분류)은 반영 절에서 따로 계획합니다(§846·§853 선례).
   - 지지 안 되면 함수별 차이를 남기고 다시 계획합니다.
5. **m68k·x86 은 컴파일하지 않습니다.** 07 반영 꼴은 사용자 결정입니다.
6. **기록** `09_validation/reconstruction/m5-sparc-mclock-20261115.json`(두 번 돌려 같아야 함).
   - 합성 시험(`test_m5_sparc_mclock.py`): 편집 자리·줄 수·표지, `unedit`, m68k 덮어쓰기 변조·07 앵커 변조·줄 더함 거부, 표지 글 변경·표지 줄 누락·떠도는 `#endif` 거부, 기호 관문 거부(텍스트 결합, 중복, 지역 이름·자리 바뀜, 데이터 오프셋, COMMON 에 `_time_of_boot` 남음·크기, 미정의 더함·빠짐·결합, 다른 절), `manifest_entry`.
   - 독립 검증 `scratch/p881/verify881.py`(프로젝트 도구를 들이지 않음). 어느 결과든 07·m68k 덮어쓰기 불변, 스테이지 글 직접 구성, 명령·stderr·지문을 봅니다. 지지되면 엄격한 재배치 판독으로 `__text`·`__data` 전체가 원본과 같고 `__bss` 참조는 모두 한 기준으로 맞음(§845 검증기 꼴; 그 기준의 자리 받아들임·겹침 검사·분류는 반영 절로 미룸), 외부 텍스트 기호 9 의 (오프셋, 이름)이 원본 기호와 같고 지역 `_service_timer` 가 원본 이름 없는 함수 자리(0xf0069948, 104 B)임, 자체 시험 다섯을 봅니다. 이 객체의 `__text` 재배치는 외부 호출 32·외부 HI22/LO10 20(더할 값 모두 0)·지역 HI22/LO10 71 입니다(`_relocs.out`, python). 그래서 더할 값 시험은 첫 지역 LO10 낱말의 더할 값 비트 바꿈으로 하고, 외부 대상 이동은 HI22/LO10 으로 참조하는 외부 기호 하나로, 낱말 바꿈, 어긋난 주소·절 끝(1,448 B) 가짜 재배치를 둡니다. 지지되지 않으면 함수별 크기·차이를 다시 잽니다.

### 881.3 하지 않는 것
- 07 변경, 공통·m68k 덮어쓰기 변경, 머리 변경, 다른 남은 객체, bss 자리 판정·분류, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 이전 기록·run 변경, 커밋

### 881.4 한계(미리 적음)
- 바이트가 같아도 원본 소스 표기(`#ifndef sparc` 갈래인지)는 증명되지 않습니다. x86 만 `time_of_boot` 를 지니므로, m68k·SPARC 는 같은 꼴로 봅니다.

### 881.5 codex 검토와 재검증(작업 `keuxsej6u`, 2026-11-15)
내 오류(먼저):
1. 사실 파일 `_m68k.out` 셋째 줄('표지를 빼면 07 과 같음: False')은 내가 `plan 473` 글자가 든 줄을 모두 빼 07 201 행 주석까지 지운 잘못된 검사였습니다. 여섯 표지 줄만 빼면 같습니다(`_m68k2.out`).
2. 초안의 독립 검증은 `__bss` 기준을 판정에 쓰지 않는다고 하면서 '두 절 전체가 원본과 같음' 을 약속했습니다. `__bss` 참조가 모두 한 기준으로 맞는지는 판독의 일부로 봐야 합니다(§845 선례).
3. 초안은 '텍스트 기호(오프셋·이름) = 원본' 이라고 적었으나 지역 `_service_timer` 는 원본에 기호가 없습니다. 외부 텍스트 기호로 좁혔습니다.
4. 초안의 '23 낱말 = 100 B 와 맞음' 은 183 행의 `std` 와 합쳐진 저장의 몫을 적지 않았습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 881.1 사실(줄·SHA·크기·기호·표지 자리·컴파일 줄 491·`run.sh:436`·`416.err`·재배치 수)이 맞음 | `_facts1.out`·`_relocs.out` 다시 읽음 | ✅ |
| 원본 `clock_interrupt` 400 B, 이름 없는 도우미 104 B(0xf0069948) | otool 107491–107494(`ret`·`restore`·`save`) 를 열어 봄 | ✅ |
| 183 행 `std` 가 빠짐(92 → 96 B), 원본의 공유 저장(0xf00698cc)으로 100 B | `_side_clock_interrupt.out:80`(+0x138 `std … _time_of_boot`, 183 행), otool 107462(`st %o0,[%o2+0x3f0]`) | ⚖️ 회계는 예측으로만 적음(판정은 컴파일) |
| `_m68k.out:3` 이 잘못됨 | python 으로 여섯 표지 줄만 빼서 비교 → True(`_m68k2.out`) | ✅ 내 오류 1 |
| `__bss` 참조의 한 기준 검사를 넣어야 함 | `scratch/p845/verify845.py:200–205`('the bss references agree on one __bss base') 를 열어 봄 | ✅ 내 오류 2 |
| 외부 텍스트 기호로 좁혀야 함 | 객체 지역 `_service_timer`, 원본에 기호 없음(`_facts1.out`) | ✅ 내 오류 3 |
| `_facts1.out`·맞대기 머리의 504 B 는 기호 기준 구간(이름 없는 도우미 포함) | `_facts1.out` 의 `orig funcs` 와 otool `save` 자리를 맞대어 봄 | ✅ 초안은 400/104 로 적음 |
| bss 처리·자체 시험 설계는 선례와 맞고 과장 없음 | §845·§846·§879 결과를 다시 읽음 | ✅ |

### 881.6 결과(2026-11-15; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-mclock-20261115.json`)
내 오류(먼저):
1. 합성 시험 하나가 '표지 줄만 빼면 07 과 다름' 을 기대했습니다. 이 꼴은 표지 줄만 끼우므로 빼면 같은 것이 맞습니다(`vfs_dnlc` 는 팔 줄이 따로 있었음). 단정을 '같음' 으로 고쳤습니다.
2. 독립 검증기 첫 실행에서 두 항목이 내 실수로 실패했습니다. ① `save` 명령 판별을 `w >> 19` 하나로 해 rd 칸까지 섞었습니다(`op`·`op3` 칸을 따로 보도록 고침). ② 외부 HI22/LO10 재배치 수 20 은 대조 객체의 수였습니다. 탐침에서는 `_time_of_boot` 참조 6 이 빠져 14 입니다. 기대값을 '대조의 수 − `_time_of_boot` 참조' 로 따로 셈하도록 고쳤습니다. 판정 기준은 바꾸지 않았습니다.

- **구현**: 새 도구 `10_tools/reconstruction/m5_sparc_mclock.py`(`groups`·`edit`·`unedit`·`symbol_gate`·`stage`·`cmd`·`compare`)와 합성 시험 `test_m5_sparc_mclock.py`(4/4)를 두었습니다. 스테이지 `m5p881-stage`(388 줄), run `m5p881-sparc-1`(`scratch/p881/run881.sh`)을 돌렸습니다. 지문은 앞뒤가 같고 §880 과도 같습니다. 상태 `00 0`, stderr 0 B(대조 `416.err` 와 같음)입니다.
- **판정**: 텍스트·데이터는 지지됩니다(`text_data_supported` true, `bss_only_unverified` true). OBJECT_MATCH 는 아닙니다(`supported` false).
  - L1 사유는 `__DATA,__bss: unverified` 하나입니다. `__text` 1,448 B 가 0xf00697b8, `__data` 59 B 가 0xf010fbe0 에 놓입니다(비교 도구는 `__bss` 자리를 0xf012f680 으로 냈으나 미검증).
  - 함수 10 개의 크기가 원본 차례와 같습니다(`_clock_interrupt` 400, 지역 `_service_timer` 104 B 는 오프셋 400). DIFF 함수는 없습니다.
  - 기호 관문을 통과했습니다. COMMON 은 대조에서 `_time_of_boot` 만 빠져 `_master_cpu` 하나이고, 미정의 25 는 대조와 같습니다.
- **재현과 검증**: `compare` 를 두 번 돌린 기록이 바이트까지 같습니다. 독립 검증 `scratch/p881/verify881.py`(프로젝트 도구를 들이지 않음) 13 항목이 모두 통과했습니다.
  - 07·m68k 덮어쓰기 불변, 스테이지 글 직접 구성(m68k 덮어쓰기와 표지 여섯 줄만 다름), 명령·stderr·지문을 확인했습니다.
  - 엄격한 재배치 판독으로 `__text`·`__data` 전체가 원본과 같습니다. `__bss` 참조 16(hi 8·lo 8)이 모두 한 기준 0xf012f680 으로 맞습니다(기록만; 자리 판정은 하지 않음).
  - 외부 텍스트 기호 9 의 (오프셋, 이름)이 원본과 같고, 지역 `_service_timer` 는 원본 `save` 자리 0xf0069948 입니다. `_time_of_boot` 는 원본 기호표에 없습니다.
  - 자체 시험 다섯(지역 LO10 더할 값, `_active_threads` 대상 이동, 낱말 바꿈, 어긋난·절 끝 가짜 재배치)이 각각 비교를 실패시켰습니다.
- **해석과 한계**: SPARC 183.34 의 `mach_clock` 은 m68k 와 같이 `time_of_boot` 와 그 갱신 두 줄이 없는 꼴입니다(x86 만 지님). `__bss` 4 B(`_timer_lock`)의 자리는 판정하지 않았습니다. 반영 꼴과 bss 처리(§846 처럼 §825 방법으로 자리를 추론해 CODE+BSS_INFERRED 로 분류할지)는 사용자 결정입니다. 집계는 그대로입니다(180/23/2, 남은 16).

## 882. M5-SPARC-65 — D217: `mach_clock.c` 의 SPARC 꼴(§881 `d01`)을 SPARC 덮어쓰기로 07 에 반영하고 `__bss` 를 §825 방법으로 추론해 CODE+BSS_INFERRED 로 셈(코딩 전 계획, 2026-11-16; 실기는 컴파일만)

### 882.1 사실(python·열람; `scratch/p882/facts.py`, 출력 `_facts.out`)
- **D217**(사용자 확정): `07_kernel/v183.34/sparc/src/kern/mach_clock.c` = 07 본 파일 + 표지 6 줄(388 줄; 표지 `plan 882 (SPARC)`). §846(D200)처럼 `__bss` 자리를 §825 방법으로 추론하고 겹침을 검사해 CODE+BSS_INFERRED 로 셉니다(L1 판정은 NOT_MATCH 그대로). 공통·m68k 덮어쓰기는 만들지 않고 07 본 트리는 바꾸지 않습니다.
- **07 본 파일** `07_kernel/src/kern/mach_clock.c`(382 줄, SHA `27ca00ba…`, git 에서 바뀌지 않음). PROVENANCE 595 행 `mach4`(CMU·Utah 고지가 파일 안). m68k 덮어쓰기 행(1099)도 `mach4` 이고 '07 본 파일에서 만듦·작성 줄 D024' 꼴입니다.
- **§881 탐침**: 스테이지 `m5p881-stage` 의 파일(388 줄, SHA `dcd5879a…`)에 `plan 881 (SPARC)` 가 여섯 줄(63·65·184·186·191·193)에 있습니다. 객체는 텍스트·데이터 지지, L1 사유 `__DATA,__bss: unverified` 하나, `__bss` 참조 16 이 한 기준 0xf012f680 입니다.
- **SPARC 덮어쓰기 트리** `src/kern/` 에는 `miniMon.c`·`thread_call_private.h` 가 있고 `mach_clock.c` 는 없습니다. 공통에도 없습니다. `SPARC_C` 는 열아홉이고, 마지막 계획은 880(관문 40, 모두 통과)입니다. `m3p880-stage` 의 파일은 07 본 파일과 같습니다.
- **`__bss` 후보**(python, 예측): [0xf012f680, 0xf012f684) 4 B. §825 후보 21 개·`miniMon`(§846)·`nfs_vnodeops`(§853) 후보와 겹치지 않고, 바로 앞 `kernel_stack`(0xf012f670–0xf012f680)·바로 뒤 `mach_net`(0xf012f684–0xf012f69c) 후보 사이에 꼭 맞습니다.
- **집계 기준**(python): `changes_882()` = `changes_880()`(열셋) + §880 의 `changed`, 모두 열넷. 적용하면 180/23/2/16 이고, 이번 객체를 CODE+BSS_INFERRED 로 더하면 180/24/2/15 입니다.
- 기록 줄 수: PROVENANCE 1316, MODIFICATIONS 851, `v183.34/README.md` 60, DECISIONS 221(D217 기록함). LOCK 없음, `m3p882-*` 없음.

### 882.2 방법
1. **07 파일**: `mclock_build(main, n)` 이 07 본 파일에서 직접 만듭니다(`stage_sparc.py`; 63·182·187 행을 `#ifndef\tsparc\t/* plan n (SPARC): no _time_of_boot in the SPARC original */` / `#endif\t/* plan n (SPARC) */` 로 감쌈).
   - 단정: 앵커 세 줄(각 글), `time_of_boot` 글자 세 번, 줄 수, `sparc`·`plan 88` 글자 없음, 표지 줄 자리 여섯과 글자 여섯 번, `mclock_build(07, 881)` = 고정된 §881 스테이지 파일.
   - 차이 `06_reconstruction/evidence/sparc-mach_clock.diff`(`diff -u`, 07 본 파일 대비).
   - `PROVENANCE.tsv` 1 행(1316 → 1317; 일곱 칸; m68k 덮어쓰기 행의 꼴, `mach4`, Mach4 URL·커밋, `mach4/kernel/kern/mach_clock.c (07 main file)`, `07_kernel/LICENSES/CMU-UTAH-MACH4.txt (CMU and Utah/CSL notice in file); authored lines (D024)`, 편집 설명·근거·bss 분류·차이 파일·07 본 파일 SHA·덮어쓰기 SHA, §881·§882 기록).
   - `MODIFICATIONS.md` 1 행(851 → 852). `v183.34/README.md` 46 행에 문장 하나(60 줄 그대로). HANDOFF·STATUS·표준 문서·메모리.
2. **`stage_sparc.py --plan 882`**: `SPARC_C` 에 `'src/kern/mach_clock.c': 882`, `STAGE_880`, `MC_*`, `mclock_build`·`mclock_restore`·`mclock_number_back`(줄 자리 여섯·바꿈 여섯 단정, `plan 881` 글자 없음)·`precheck_882`(비교 스테이지 `m3p880-stage`, 다른 파일 하나, build·번호 되돌림 = 고정 탐침, 출처). 관문: 880 관문 40 + `sparc880`, 모두 41. 선택 두 곳, 허용 목록, 머리 설명. 스테이지 `m3p882-stage`.
3. **run** `m3p882-cc`: `m3p815-cc.cmd:491` 에서 `-o` 만 `stage/V882__L2_339__mach_clock.o`. 지문은 앞뒤를 뜨고 §881 과 같아야 합니다.
4. **판정**(미리 정함; `m5_sparc_mclock.py` 에 `adopt-cmd`·`adopt-compare`·`changes_882`·`cbi_882`):
   - run 무결성, 종료 0, stderr 0 B(§881 run 과 같음), `tools.actual` 이 §881 run·`m3p832-cc` 와 같음.
   - 새 객체가 §881 객체와 파일째 같음. L1 은 `NOT_MATCH` 이고 사유는 `__DATA,__bss: unverified` 하나, DIFF 함수 없음(§846 의 `l1_bss_only` 꼴).
   - bss(§846·§853 과 같은 차례): `zerofill_sparc.analyse` 를 이 객체에 돌리고(§825 방법, 고치지 않음), 후보가 §825 후보 21·`miniMon`·`nfs_vnodeops` 와 겹치지 않음을 `no_candidate_overlap` 으로 더합니다. `checks_ok` = `l1_bss_only` 이고 모든 검사 참·문제 없음 → `split_single()` → `conclude()` → 분류(결론이 `reference-inferred` 또는 `reference-inferred-single` 이면 CODE+BSS_INFERRED). 미리 정한 기대는 음성 검사(LO10 +4)가 잡히고 결론 `reference-inferred`, `split_single` 거짓입니다(`-single` 은 음성 검사가 잡히지 않을 때의 따로 된 조건).
   - 매니페스트(계획 882, 사전 검사 3, 출처, `replaced` 에 한 번), 관문 41(§880 이름 + `sparc880`), PROVENANCE·MODIFICATIONS.
   - 재집계: `cbi_882` = `cbi_now`(§825 21 + `miniMon` + `nfs_vnodeops`) + 이번 객체(이번 기록의 분류가 CODE+BSS_INFERRED 일 때만). 180/23/2/16 → 180/24/2/15.
   - 기록 `09_validation/reconstruction/m5-sparc-mclock-adopt-20261116.json`(소비 기록 SHA·도구 SHA·한계·원시 `bss_records` 를 담음; 두 번 돌려 같아야 함).
   - 합성 시험: `mclock_restore`(누락·중복·표지 여섯 줄 각각 변조, 묶음 옮김, 표지 없는 줄 변조, 추가 표지, 탐침 꼴, 표지 글 변경, build 앵커, 07 변경 거부), 번호 되돌림 = 고정 탐침, 882 문턱(앞 계획 스물에서 `skip`), `precheck_882` 음성 시험 여섯, `changes_882` 재집계 시험(열넷, 하나 빼면 다름, 중복 거부), `cbi_882`(분류가 아니면 더하지 않음, 이미 있으면 거부).
   - 회귀(출력은 `scratch/p882/`): §880 의 서른셋 + §880 `adopt-compare` + §881 `compare`, 모두 서른다섯이 도구 SHA 칸 말고 기록과 같아야 합니다.
   - 독립 검증 `scratch/p882/verify882.py`(프로젝트 도구를 들이지 않음):
     - §881 검증기의 엄격한 재배치 판독·기호 검사·자체 시험 다섯(지역 LO10 더할 값, 외부 HI22/LO10 대상 이동, 낱말, 어긋난·절 끝 1,448 B)을 이어받습니다.
     - 덮어쓰기를 직접 구성하고, 고정 탐침과 번호 여섯 줄만 다름, 차이 파일 재생성, 덮어쓰기의 고지 머리가 07 과 같음을 봅니다.
     - 스테이지·명령·stderr·지문·매니페스트, 객체 = §881 객체.
     - bss 를 따로 풉니다: `__bss` 참조가 모두 한 기준 0xf012f680 이고, [0xf012f680, 0xf012f684) 가 원본 `__bss` 영채움 절 안, 4 정렬, 원본 기호가 안에 없음, 기록된 다른 후보 23 개(§825 기록·§846·§853 기록에서 직접 읽음)와 겹치지 않음.
     - 독립으로 푼 후보·기준이 기록의 `summary.bss.candidate`·L1 `__bss` 배치와 같고, 기록의 결론·분류·`expected` 가 기대대로임을 봅니다.
     - 자체 재집계: §815 기록에서 명시 변경 기록 스물셋(§880 검증기의 스물둘 + §880 기록)을 적용하고, CBI 집합 = §825 21 + `miniMon` + `nfs_vnodeops` + 이번 객체(이번 기록의 분류일 때) → 180/24/2/15.
     - 관문 41, 기록(백업 앞부분 + 첫 행; DECISIONS D217), 가장 새 객체 목록(반영 run 스물하나), `verify880` 20/20 그대로, `verify881` 은 첫 항목('SPARC 덮어쓰기 없음' 전제)만 실패하고 나머지 12 통과.

### 882.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, 머리 변경, §825 방법(`zerofill_sparc.py`) 변경, 이전 기록·run·스테이지 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 882.4 한계(미리 적음)
- CODE+BSS_INFERRED 는 OBJECT_MATCH 가 아닌 진단 분류입니다(§825). `__bss` 자리는 참조로 추론한 것이고, 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다.

### 882.5 codex 검토와 재검증(작업 `knqeci0sv`, 2026-11-16)
내 오류(먼저):
1. 초안은 '음성 검사가 잡힘' 을 요구하면서 결론에 `-single` 도 허용해 앞뒤가 맞지 않았습니다. §846·§853 의 차례(`checks_ok` → `split_single()` → `conclude()` → 분류)와 미리 정한 기대(`reference-inferred`, `split_single` 거짓)를 적었습니다.
2. 초안의 독립 검증은 후보를 따로 풀면서 그것을 새 기록의 후보·배치·결론·분류·`expected` 와 맞대지 않았고, 기록이 담을 소비 기록 SHA·도구 SHA·한계·원시 `bss_records` 를 적지 않았습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 882.1 사실·수치(후보·이웃, 180/23/2/16 → 180/24/2/15)가 맞음 | `_facts.out`(python) 다시 읽음 | ✅ |
| 결론 차례는 `checks_ok` → `split_single` → `conclude` | `m5_sparc_nfsvn.py:114–121` 을 열어 봄 | ✅ 내 오류 1 |
| `-single` 은 음성 검사가 잡히지 않을 때의 조건 | `zerofill_sparc.py:92–105`(`split_single`·`conclude`) 를 열어 봄 | ✅ |
| 이번 객체의 결과는 `reference-inferred`, `split_single` 거짓 | codex 의 실행 출력은 남아 있지 않음 | ⏭️ 기대로만 적고 구현에서 직접 냄 |
| `all(checks)` 에 `equal_to_l1_placement`·참조 대상 범위 검사가 들어 있음 | `zerofill_sparc.py` 의 `analyse` 검사 목록(`chk[...]` 일곱)을 열어 봄 | ✅ |
| 기록 대조·기록 내용 보완 | `verify880.py:340–346`, `m5_sparc_nfsvn.py:140–146` 을 열어 봄 | ✅ 내 오류 2 |
| `cbi_882` 를 새로 두고 `cbi_now` 를 유지 | `m5_sparc_vfsbio.py:151–157`·`m5_sparc_minimon.py:44–51` | ✅ |
| 관문 41·독립 변경 기록 23·반영 run 21·회귀 35 | 계획 880.5·`scratch/p880/regress.py` 와 맞대어 셈 | ✅(실행 결과는 구현에서) |
| 'verify880 20/20·verify881 12/13 을 모의로 확인' | 출력이 남지 않음 | ⏭️ 근거로 쓰지 않음; 구현에서 직접 돌림 |
| PROVENANCE 꼴이 m68k 행(1099)과 맞음 | 1099 행을 열어 봄 | ✅ |

### 882.6 결과(2026-11-16; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-mclock-adopt-20261116.json`)
내 오류(먼저): 독립 검증기의 bss 항목이 '원본 영채움 절 안' 을 내 파서에 없는 `flags` 칸으로 보게 써서, 첫 실행(21/21)에서 그 조건은 실제로 검사되지 않았습니다. 원본 `__DATA,__bss` 의 파일 오프셋이 0(파일 자료 없음)인지로 바꿔 다시 돌렸습니다(원본 `__data` 는 오프셋이 있고 `__bss`·`__common` 은 0).

- **07 파일**: `07_kernel/v183.34/sparc/src/kern/mach_clock.c`(388 줄, SHA `05472d1b…`)는 `mclock_build(07, 882)` 입니다. 표지 `plan 882 (SPARC)` 6 줄(63·65·184·186·191·193 행, m68k 계획 473 표지와 같은 자리)만 더했고, 고정된 §881 스테이지 파일과는 표지 번호만 다릅니다. 차이는 `06_reconstruction/evidence/sparc-mach_clock.diff`(29 줄)입니다.
  - 기록: `PROVENANCE.tsv` 1317 줄(`mach4`, 일곱 칸, D217, CODE+BSS_INFERRED 명시), `MODIFICATIONS.md` 852 줄, `DECISIONS.md` D217(221 줄), `v183.34/README.md` 46 행에 문장 하나(60 줄 그대로).
  - 07 본 트리·m68k 덮어쓰기는 그대로이고, 공통 덮어쓰기는 없습니다.
- **도구**: `stage_sparc.py --plan 882`(`SPARC_C` 스물, `STAGE_880`·`MC_*`, `mclock_build`·`mclock_restore`·`mclock_number_back`·`precheck_882`, 관문 `sparc880`, 선택·허용 목록, 머리 설명). `m5_sparc_mclock.py` 에 `adopt-cmd`·`adopt-compare`·`changes_882`·`cbi_882`·`bss_candidates`. 시험은 `test_stage_sparc` 32/32, `test_m5_sparc_mclock` 7/7 이고, SPARC 시험 파일 33 개가 모두 통과했습니다.
- **스테이지·관문**: `m3p882-stage`(파일 891, 사전 검사 3/3, `replaced` 에 한 번). 관문 41 개가 모두 참이고, 이름 집합은 §880 이름 + `sparc880` 입니다.
- **run** `m3p882-cc`: 명령은 `m3p815-cc.cmd:491` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 0 B, `output.manifest` 가 맞습니다. 지문은 앞뒤가 같고 §881 과도 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`):
  - 새 객체 `V882__L2_339__mach_clock.o` 가 §881 객체와 파일째 같습니다. L1 은 `NOT_MATCH`, 사유는 `__DATA,__bss: unverified` 하나이고 DIFF 함수는 없습니다.
  - bss(§825 방법): 참조 16(HI22 8·LO10 8), 후보 [0xf012f680, 0xf012f684), 검사 여덟 모두 참(`equal_to_l1_placement`·`no_candidate_overlap` 포함), 음성 검사가 잡힘, `split_single` 거짓 → 결론 `reference-inferred`, 분류 CODE+BSS_INFERRED. 이웃은 `kernel_stack`(…0xf012f680)·`mach_net`(0xf012f684…)입니다.
- **집계.** OBJECT_MATCH 180 + CODE+BSS_INFERRED 23 → **24**(`mach_clock`) + L1_RESOLVED_MATCH 2 입니다. 남은 것은 **15** 입니다.
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 회귀 서른다섯이 모두 도구 SHA 칸 말고 기록과 같습니다(§880 의 서른셋 + §880 `adopt-compare` + §881 `compare`).
  - 독립 검증 `scratch/p882/verify882.py`(프로젝트 도구를 들이지 않음) 21 항목이 모두 통과했습니다. 덮어쓰기 직접 구성, 엄격한 재배치 판독, 자체 시험 다섯, 자체 bss 자리(한 기준·원본 `__bss` 안·정렬·원본 기호 없음·기록된 23 후보와 겹치지 않음), 기록 대조, 재집계(명시 변경 기록 스물셋 + CBI 집합), 관문 41, 기록 검사를 했습니다.
  - `verify880` 20/20 이 그대로 통과합니다. `verify881` 은 계획대로 첫 항목('SPARC 덮어쓰기 없음' 전제)만 실패하고 나머지 12 는 통과합니다.
- **한계**: CODE+BSS_INFERRED 는 OBJECT_MATCH 가 아닌 진단 분류입니다. 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다. m68k·x86 은 컴파일하지 않았고, 그 스테이지가 그대로임을 관문으로 보였습니다.

## 883. M5-SPARC-66 — `kern_proc` 의 SPARC 꼴: `alloc_posix_proc` 이 상수 틀 복사 대신 `memset` 뒤 `p_pid` 저장(m68k 계획 471 과 같은 자리; SPARC 탐침 세 변형; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만)

### 883.1 사실(python·열람; `scratch/p883/facts1.py`·`_facts1.out`·`_facts2.out`·`_facts3.out`·`_side_alloc.out`)
- **고른 까닭**: 남은 15 가운데 m68k 덮어쓰기를 지닌 `kern_proc` 은 원본과 다른 함수가 `_alloc_posix_proc` 하나이고, m68k 계획 471 이 바로 그 함수를 고친 꼴입니다.
- **소스**: SPARC 는 07 본 파일 `07_kernel/src/bsd/kern/kern_proc.c` 를 컴파일합니다(514 줄, SHA `9a492c83…`; PROVENANCE 562 행 `nextmach`). 공통·SPARC 덮어쓰기는 없고, `m3p832-stage`·`m3p876-stage` 의 파일은 07 본 파일과 같습니다. `sparc`·`m68k` 글자는 없습니다.
  - 411 행 `static const struct posix_proc posix_proc_zero = { 0 };`, 419 행 `\t*px = posix_proc_zero;`(계획 211, x86 바이트로 씀).
- **m68k 덮어쓰기**(계획 471, 521 줄, SHA `eaa95fbc…`, git 에서 바뀌지 않음): 411 행을 `#ifndef m68k` 로, 419 행을 `#if m68k` 팔(`bzero((caddr_t)px, sizeof (struct posix_proc));` / `px->p_pid = 0;`) 의 `#else` 로 감쌉니다(표지 줄 411·413·421·424·426).
- **지금 SPARC 객체** `V815__`·`V832__L2_334__kern_proc.o`(같은 SHA `c2f2a1ff…`): `__text` 2,424 B·`__data` 245 B·`__const` 32 B·`__bss` 4 B. 함수 19 개(외부 18 + 지역 `_orphanpg` 오프셋 1,684). 지역 자료 `_posix_proc_zero`(`__const` 0)·`_proc_count`(`__bss` 0). L1 `NOT_MATCH`(사유 `__TEXT,__text`·`__DATA,__data`·`__TEXT,__const`·`__DATA,__bss` 모두 unverified).
- **원본** `sparc-039` [0xf000e408, 0xf000ed4c) = 2,372 B(객체보다 52 B 짧음). 기호 구간 18 개가 객체와 같은 차례이고, `_fixjobc` 376 B 는 객체의 `_fixjobc` 244 + 이름 없는 `_orphanpg` 132 와 같습니다. 크기가 다른 함수는 `_alloc_posix_proc` 하나(원본 40 B, 객체 92 B, −52 B)입니다(python). 원본 기호표에 `posix_proc_zero` 가 없습니다.
- **원본 `_alloc_posix_proc`**(0xf000eb8c, 10 낱말): `save` · `call _kalloc`(지연 칸 `mov 0x20,%o0`) · `mov %o0,%i0` · `clr %o1` · `call _memset`(지연 칸 `mov 0x20,%o2`) · `clr [%i0]` · `ret` · `restore`. 곧 `memset(px, 0, 32)` 뒤 첫 칸(`p_pid`, `struct posix_proc` 의 첫 필드, 스테이지 `src/bsd/sys/proc.h:257–258`)에 0 을 저장합니다.
- **`bzero`/`memset`**: 원본 `kern_proc` 안에서 `pqinit`(0xf000e62c)은 `_bzero` 를, `alloc_posix_proc`(0xf000eba0)은 `_memset` 을 부릅니다. 객체의 `pqinit` 도 `_bzero` 를 부릅니다. 그래서 이 파일에서 `bzero` 가 `memset` 으로 바뀌는 매크로 탓은 아닙니다. m68k 원본은 같은 자리에서 `bzero` 를 부릅니다(계획 471).
- **해석(가설 둘)**: (가) SPARC 원본 소스가 `memset` 을 직접 부름. (나) 원본 소스는 구조체를 지우는 꼴(예: GNU 생성자 식 `*px = (struct posix_proc){ 0 };`)임. 공개 GCC 2.7.2.3 사본에서 `store_constructor` 에 들어가면 필드가 모자란 구조체는 전체를 `clear_storage` 로 지운 뒤 적힌 원소를 `store_field` 로 저장하고(`scratch/p725/gccsrc/expr.c:3006`·`:3073`), BLKmode `clear_storage` 는 `TARGET_MEM_FUNCTIONS` 가 있으면 `memset`, 없으면 `bzero` 를 부릅니다(`:1839`). 이 경로가 골라지면 원본의 `memset` 뒤 `clr [%i0]`(첫 원소 `p_pid`)를 설명합니다. 다만 `expand_expr` 의 생성자에는 상수를 메모리에 두고 복사하는 길도 있어(`:4491`) 어느 길이 골라질지는 컴파일로만 압니다. NeXT SPARC·m68k 가 `TARGET_MEM_FUNCTIONS` 를 각각 정의하는지는 저장된 사본(일반 m68k 자료만 있음)으로 확인할 수 없습니다. 지금의 `static const` 틀 복사는 `emit_block_move` 길이라(`:2938`) 지우기로 바뀔 근거가 없고, 객체도 실제 load/store 복사를 냅니다.
- **기호**(대조): COMMON 34, UNDF 13(`_bzero` 포함, `_memset` 없음).
- **사실 파일 주의**: `_facts1.out` 의 `diff by name` 줄은 내 스크립트가 이름이 아니라 차례(`zip`)로 짝지어 `_orphanpg` 뒤를 엇갈리게 짝지은 잘못된 출력입니다(`facts1.py:31`; §877·§879·§881 의 같은 줄도 같은 잘못, 그 절들의 판정에는 쓰지 않음). 함수 크기는 위의 `obj funcs`·`orig funcs` 목록과 `save` 자리로 셉니다.
- **§882 검증기의 허점과 다시 검사**: §882 독립 검증기의 bss 항목은 짝이 되는 HI 가 없는 LO 를 기준 계산에서 조용히 빼, `__bss` LO10 낱말의 더할 값을 바꾼 가짜 객체도 통과시켰습니다(`_bss882_probe.out`). 모든 HI22·LO10 을 한 기준과 각자의 더할 값으로 다시 계산하는 엄격한 검사(`scratch/p883/recheck882.py`)로 §882 객체를 다시 보니 16 참조가 모두 0xf012f680 으로 맞고, 참조 낱말을 하나씩 바꾼 시험 16 개가 모두 거부됩니다(`recheck882.out`). §882 의 분류(프로젝트 도구 `zerofill_sparc.analyse` 가 모든 참조로 풂)는 그대로입니다.
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:485`(`-c`; 486 행은 `-M`). 대조 run `m3p832-cc/run.sh:430` 의 로그 `410.err` 는 618 B 이고, `kfree` 경고 넷(07 332·334·427·476 행)입니다.
- **집계**: 180/24/2, 남은 15. LOCK 은 없습니다.

### 883.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_kproc.py`; 07 변경 없음)
1. **변형**(실행 전 고정, 셋; 모두 m68k 계획 471 과 같은 자리·짜임, 표지 `plan 883 (SPARC)`):
   - 공통: 411 행을 `#ifndef\tsparc\t/* plan 883 (SPARC): the SPARC original has no constant template */` / `#endif\t/* plan 883 (SPARC) */` 로 감쌈. 419 행을 `#if\tsparc\t/* plan 883 (SPARC) begin: original _alloc_posix_proc 0xf000eb8c: memset, then p_pid (authored, D024) */` 팔의 `#else\t/* plan 883 (SPARC) end */` 쪽에 두고 `#endif\t/* plan 883 (SPARC) */`.
   - `c01` 팔: m68k 와 같은 `\tbzero((caddr_t)px, sizeof (struct posix_proc));` / `\tpx->p_pid = 0;`(대조형: `bzero` 를 부를 것으로 예측).
   - `c02` 팔: `\tmemset((caddr_t)px, 0, sizeof (struct posix_proc));` / `\tpx->p_pid = 0;`(가설 가).
   - `c03` 팔: `\t*px = (struct posix_proc){ 0 };`(가설 나).
   - `edit(main, m68k, vid)` 은 m68k 덮어쓰기 = 07 + 계획 471 묶음(그 자리)임을 먼저 단정하고, 앵커(411·419 행 글, 각 한 번)·줄 수·`sparc` 글자 없음을 단정합니다. `unedit` 은 07 로 되돌립니다. 편집은 줄 대응표(07 줄 → 새 줄)도 냅니다.
2. **스테이지** `m5p883-c01`·`-c02`·`-c03` = `m3p876-stage` 사본 + `kern_proc.c` 한 파일만.
3. **run** `m5p883-sparc-c01`·`-c02`·`-c03`: `m3p815-cc.cmd:485` 에서 `-o` 만 `stage/P883_cNN__L2_334__kern_proc.o`. 지문은 앞뒤를 뜨고 §882 와 같아야 합니다.
4. **판정**(미리 정함, 변형마다):
   - 관문: run 무결성, 종료 0, stderr = 대조 `410.err` 의 경고 넷을 줄 대응표로 옮긴 글(다른 진단이 있으면 그 글을 그대로 기록하고 관문은 거짓), `tools.actual` = `m3p832-cc`, 대조·이미지 SHA.
   - 기호 관문(대조와 이름으로): 텍스트 외부 18 이름·결합, 지역은 `_orphanpg`(텍스트, 오프셋 1,684; 줄어드는 함수보다 앞이라 대조와 같음)·`_proc_count`(`__bss` 0) 둘이고 `_posix_proc_zero` 는 없음, 절은 `__text`·`__data`·`__bss`(`__const` 없음), COMMON 34 이름·크기 같음, 미정의는 대조 13 에서 `c02`·`c03` 이면 `_memset` 하나 더함(`c01` 이면 같음), 중복 없음.
   - 지지(텍스트·데이터): L1 사유가 `[]` 이거나 `__DATA,__bss: unverified` 하나뿐이고, 절이 `__text` 2,372·`__data` 245·`__bss` 4 B 셋이며, `__text` 가 0xf000e408·`__data` 가 원본 자리에 놓이고, 함수 크기가 원본 차례와 같고, 모든 함수의 바이트 차이·참조 차이가 0 입니다(`MATCH_UNVERIFIED` 는 bss 참조 탓일 때만 허용). 사유가 bss 하나만 남으면 '텍스트·데이터 지지, bss 미검증' 으로 적고, bss 판정·분류는 반영 절로 미룹니다(§881 과 같음).
   - 둘 이상이 같은 바이트를 내면 바이트로 가르지 못한 것으로 적습니다. 하나도 지지되지 않으면 차이를 남기고 다시 계획합니다.
5. **m68k·x86 은 컴파일하지 않습니다.** 07 반영 꼴은 사용자 결정입니다.
6. **기록** `09_validation/reconstruction/m5-sparc-kproc-20261116.json`(변형 셋; 두 번 돌려 같아야 함).
   - 합성 시험(`test_m5_sparc_kproc.py`): 변형별 편집 자리·줄 수·표지·팔 글, `unedit`, 줄 대응표, m68k 덮어쓰기 변조·앵커 변조·줄 더함 거부, 표지 글 변경·누락·떠도는 `#endif` 거부, 기대 stderr 만들기(줄 옮김만, 다른 진단 거부), 기호 관문 거부(텍스트 결합, 중복, `_posix_proc_zero` 남음, 지역 자리, COMMON 크기, `_memset` 없음/있음 뒤바뀜, 다른 절), `manifest_entry`.
   - 독립 검증 `scratch/p883/verify883.py`(프로젝트 도구를 들이지 않음): 어느 결과든 07·m68k 덮어쓰기 불변, 세 스테이지 글 직접 구성과 각 스테이지가 `m3p876-stage` 와 `kern_proc.c` 하나만 다름, 명령·stderr·지문, 변형마다 기호·stderr 관문 결과가 기록과 같음. 지지된 변형은 §882 검증기의 엄격한 재배치 판독으로 `__text`(와 판정에 들인 `__data`) 전체가 원본과 같음, `__bss` 참조는 `recheck882.py` 의 엄격한 꼴(한 기준 + 모든 HI22·LO10 을 각자 더할 값으로 다시 계산)로 맞음, 외부 텍스트 기호 = 원본, 지역 `_orphanpg` = 원본 이름 없는 자리, 자체 시험 다섯(대조 객체 `__text` 재배치: 외부 호출 24·외부 HI22/LO10 48(더할 값 모두 0)·지역 HI22/LO10 25·지역 호출 16, `_relocs.out`; 그래서 더할 값 시험은 대상 절이 `__data` 인 지역 LO10 낱말로(절 조건으로 고름), 따로 `__bss` LO10 낱말의 더할 값 변조도 거부해야 함, 외부 대상 이동은 HI22/LO10 으로 참조하는 외부 기호 하나로, 낱말 바꿈, 어긋난·절 끝(2,372 B) 가짜 재배치; 기대 수는 탐침 객체에서 따로 셈). 지지되지 않은 변형은 함수별 크기·차이를 다시 잽니다.

### 883.3 하지 않는 것
- 07 변경, 공통·m68k 덮어쓰기 변경, 머리 변경, 다른 남은 객체, bss 자리 판정·분류, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 이전 기록·run 변경, 커밋

### 883.4 한계(미리 적음)
- `memset`/`bzero` 고름의 원인(가설 나의 `TARGET_MEM_FUNCTIONS`)은 이번에 확인하지 않습니다. `c02`·`c03` 이 둘 다 맞으면 바이트로 가를 수 없습니다. 한 변형만 맞아도 원본 소스 표기나 NeXT 컴파일러의 `TARGET_MEM_FUNCTIONS` 설정을 확정하지 않습니다.
- 기대 stderr(`_stderr_lines.out`, 내 python; 구현에서 단정): `c01`·`c02` 는 521 줄, 경고 332·334·434·483 행; `c03` 은 520 줄, 332·334·433·482 행.

### 883.5 codex 검토와 재검증(작업 `k30jqaeo6`, 2026-11-16)
내 오류(먼저):
1. 초안에 `_orphanpg` 오프셋을 1,632 로 적었습니다. python 없이 셈한 값이었고 틀렸습니다(python: 1,684; 줄어드는 함수보다 앞이라 대조와 같음). codex 회신 전에 고쳤습니다.
2. 사실 스크립트의 `diff by name` 줄은 차례로 짝지은 잘못된 출력입니다(§877·§879·§881 의 같은 줄도 같음, 판정에는 쓰지 않음).
3. **§882 독립 검증기의 bss 항목에 허점이 있었습니다.** 짝 HI 가 없는 LO 를 기준 계산에서 빼, 더할 값을 바꾼 `__bss` LO10 도 통과시켰습니다(직접 재현). 엄격한 다시 검사로 §882 결론은 그대로임을 확인했습니다(883.1).
4. 초안의 가설 (나)는 생성자 식이면 그 길로 간다고 단정했고, 지지 조건은 'DIFF 함수 없음' 만으로 열려 있었으며, 자체 시험의 더할 값 낱말을 절 조건 없이 골랐고, '어느 결과든' 검증 범위가 좁았습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 883.1 의 수치·호출·로그(절 크기, 52 B, `_fixjobc`/`_orphanpg` 구간·경계 0xf000ea9c, `alloc_posix_proc` 열 낱말, `pqinit`·`alloc` 호출 자리, 컴파일 줄 485/486, `run.sh:430`, `410.err` 618 B·경고 넷)가 맞음 | `_facts1.out`·`_facts2.out`·`_facts3.out`·`_side_alloc.out` 다시 읽음; python 으로 `_orphanpg` 오프셋 = 앞 함수 12 개 합 1,684, `0xf000e408 + 1684 = 0xf000ea9c` | ✅ |
| `diff by name` 은 `zip` 이라 잘못 | `facts1.py:31` 을 열어 봄 | ✅ 내 오류 2 |
| `store_constructor` 는 필드가 모자라면 전체 지우기 뒤 원소 저장, `clear_storage` 는 `TARGET_MEM_FUNCTIONS` 로 `memset`/`bzero` | 사본 `expr.c:3006–3009`·`:3073`·`:1839–1842` 를 열어 봄 | ✅ 근거로 적되 NeXT 설정은 미확인으로 둠 |
| 생성자 식에도 상수를 메모리에 두는 길이 있음 | `expr.c:4491–4494` 를 열어 봄 | ✅ 내 오류 4(단정을 낮춤) |
| `static const` 틀 복사는 `emit_block_move` 길 | `expr.c:2938–2940`, `c-typeck.c:979` 이하(`decl_constant_value`), 객체의 load/store 복사(`_side_alloc.out`) | ✅ |
| 세 변형 고정은 적절 | 설계(근거 있는 다른 변형 없음) | ✅ |
| 기대 stderr 521/520 줄, 434·483 / 433·482 | 내 python 줄 대응(`_stderr_lines.out`) | ✅ 같은 값(내 계산으로 적음) |
| 지지 조건을 엄격히(사유 `[]`/bss 하나, 바이트·참조 차이 0, 절 크기 고정) | `l1_sparc.py` 의 `MATCH_UNVERIFIED` 반환을 codex 가 인용; 내 §881 도구의 `text_data_supported` 조건과 맞대어 봄 | ✅ 내 오류 4 |
| §882 검증기 bss 허점(`verify882.py:218–222`, `:243`) | 그 줄을 열고, `__bss` LO10 더할 값을 바꾼 가짜 객체로 §882 판정식을 돌려 통과함을 재현(`_bss882_probe.out`) | ✅ 내 오류 3; `recheck882.py` 16/16 |
| 더할 값 시험은 `__data` 대상 지역 LO10 으로, bss LO10 변조도 따로 | 이번 객체의 첫 지역 LO10 이 bss 참조라는 주장은 구현에서 python 으로 셈 | ✅ 설계에 넣음 |
| 어느 결과든 스테이지 차이·관문 결과가 기록과 같은지 | 설계 | ✅ 내 오류 4 |

### 883.6 결과(2026-11-16; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-kproc-20261116.json`)
내 오류(먼저):
1. 합성 시험 하나가 팔(arm) 자리를 손으로 센 색인(420)으로 잡아 틀렸습니다(`#if` 표지가 421 행이고 팔은 그다음). 표지 위치에서 구하도록 고쳤습니다.
2. 독립 검증기의 'c02 = c03' 항목이 재배치 항목을 원시 기호 번호로 비교해 첫 실행에서 실패했습니다. 두 객체는 STABS 기호 수가 하나 달라 번호만 1 씩 다르고 가리키는 이름은 같습니다. 외부 재배치를 이름으로 풀어 비교하도록 고쳤습니다(원시 번호가 다르다는 것도 함께 단정).

- **구현**: 새 도구 `10_tools/reconstruction/m5_sparc_kproc.py`(`groups`·`edit`·`unedit`·`expected_stderr`·`symbol_gate`·`stage`·`cmd`·`compare`)와 합성 시험 `test_m5_sparc_kproc.py`(5/5)를 두었습니다. 스테이지 `m5p883-c01`·`-c02`·`-c03`, run `m5p883-sparc-c01`·`-c02`·`-c03`(`scratch/p883/run883.sh`)을 돌렸습니다. 지문은 셋 앞뒤로 같고 §882 와도 같습니다. 셋 다 상태 `00 0` 이고, stderr 는 대조 글에서 경고 줄 번호만 줄 대응표대로 옮겨졌습니다.
- **판정**:
  - `c01`(m68k 글, `bzero`): 지지되지 않습니다. `__text` 2,368 B, `_alloc_posix_proc` 36 B(원본 40)이고 `_bzero` 를 부릅니다(예측대로).
  - `c02`(`memset` 직접)·`c03`(GNU 생성자 식): 둘 다 텍스트·데이터가 지지됩니다(`text_data_supported`·`bss_only_unverified` 참). L1 사유는 `__DATA,__bss: unverified` 하나입니다. `__text` 2,372 B 가 0xf000e408, `__data` 245 B 가 0xf010b0d0 에 놓이고, 함수 크기 19 개가 원본 차례와 같으며, 바이트·참조 차이가 없습니다. 미정의에 `_memset` 이 하나 더해지고 `_posix_proc_zero`·`__const` 는 없어졌습니다.
  - `c02` 와 `c03` 은 절 바이트와 (이름으로 푼) 재배치가 같습니다. 바이트로는 둘을 가를 수 없습니다.
- **재현과 검증**: `compare` 를 두 번 돌린 기록이 바이트까지 같습니다. 독립 검증 `scratch/p883/verify883.py`(프로젝트 도구를 들이지 않음) 16 항목이 모두 통과했습니다.
  - 07·m68k 덮어쓰기 불변, 세 스테이지 글 직접 구성과 스테이지 차이 하나, 명령·줄 대응 stderr·지문, 변형마다 관문 결과가 기록과 같음.
  - `c02`·`c03` 은 엄격한 재배치 판독으로 `__text`·`__data` 전체가 원본과 같고, `__bss` 참조가 엄격한 꼴(한 기준 + 모든 HI22·LO10 을 각자 더할 값으로 다시 계산)로 0xf012f1fc 에 맞습니다(자리 판정은 하지 않음). 외부 텍스트 기호 18 이 원본 자리이고 지역 `_orphanpg` 는 원본 `save` 자리 1,684 입니다.
  - `c02` 자체 시험 여섯(`__data` 대상 지역 LO10 더할 값, `__bss` LO10 더할 값, `_active_u` 대상 이동, 낱말 바꿈, 어긋난·절 끝 가짜 재배치)이 각각 실패를 냈습니다.
- **해석과 한계**: SPARC 183.34 의 `alloc_posix_proc` 은 상수 틀 복사가 아니라 구조체를 0 으로 지운 뒤 `p_pid` 를 저장하는 꼴이고, 지우기는 `memset` 입니다. m68k 원본은 같은 자리에서 `bzero` 를 부르므로, (가) SPARC 만 `memset` 을 직접 쓴 소스이거나 (나) 같은 생성자 식 소스에서 컴파일러가 아키텍처마다 다른 도우미를 고른 것입니다. 바이트로는 가를 수 없고, (나)의 컴파일러 설정은 확인하지 않았습니다. `__bss` 4 B(`_proc_count`) 자리 판정과 반영 꼴은 사용자 결정입니다. 집계는 그대로입니다(180/24/2, 남은 15).

## 884. M5-SPARC-67 — D218: `kern_proc.c` 의 SPARC 꼴(§883 `c02`)을 SPARC 덮어쓰기로 07 에 반영하고 `__bss` 를 §825 방법으로 추론해 CODE+BSS_INFERRED 로 셈(코딩 전 계획, 2026-11-16; 실기는 컴파일만)

### 884.1 사실(python·열람; `scratch/p884/facts.py`, 출력 `_facts.out`)
- **D218**(사용자 확정): `07_kernel/v183.34/sparc/src/bsd/kern/kern_proc.c` = 07 본 파일 + 7 줄(m68k 계획 471 과 같은 자리; 팔은 `memset((caddr_t)px, 0, sizeof (struct posix_proc));` / `px->p_pid = 0;`; 521 줄; 표지 `plan 884 (SPARC)`). §882(D217)처럼 `__bss` 를 §825 방법으로 추론해 CODE+BSS_INFERRED 로 셉니다(L1 은 NOT_MATCH 그대로). 생성자 식(`c03`)은 고르지 않았습니다. 공통·m68k 덮어쓰기는 만들지 않고 07 본 트리는 바꾸지 않습니다.
- **07 본 파일** `07_kernel/src/bsd/kern/kern_proc.c`(514 줄, SHA `9a492c83…`, git 에서 바뀌지 않음). PROVENANCE 562 행 `nextmach`. m68k 덮어쓰기 행(1097)은 `nextmach+authored`, `…; D024`, `mk-108.1/bsd/kern_proc.c (07 main file)`, 고지는 파일 안·작성 줄 D024 꼴입니다.
- **§883 탐침 `c02`**: 스테이지 `m5p883-c02` 의 파일(521 줄, SHA `dbc52de5…`)에 `plan 883 (SPARC)` 가 다섯 줄(411·413·421·424·426)에 있습니다. 객체는 텍스트·데이터 지지, L1 사유 `__DATA,__bss: unverified` 하나, 엄격한 bss 기준 0xf012f1fc 입니다.
- **SPARC 덮어쓰기 트리** `src/bsd/kern/` 에는 `init_main.c`·`kern_clock.c`·`kern_uname.c`·`vfs_dnlc.c` 가 있고 `kern_proc.c` 는 없습니다. 공통에도 없습니다. `SPARC_C` 는 스물이고, 마지막 계획은 882(관문 41, 모두 통과)입니다. `m3p882-stage` 의 파일은 07 본 파일과 같습니다.
- **`__bss` 후보**(python, 예측): [0xf012f1fc, 0xf012f200) 4 B(원본 `__bss` 시작 0xf012f1f8 + 4). 기록된 후보 24 개(§825 21·`miniMon`·`nfs_vnodeops`·`mach_clock`)와 겹치지 않고 맞닿는 이웃 후보도 없습니다.
- **집계 기준**(python): `changes_884()` = `changes_882()`(열넷; §882 는 OBJECT_MATCH 변경이 없음). CBI 집합은 `cbi_882`(§825 21 + `miniMon` + `nfs_vnodeops` + `mach_clock`). 적용하면 180/24/2/15, 이번 객체를 CBI 로 더하면 180/25/2/14.
- 기록 줄 수: PROVENANCE 1317, MODIFICATIONS 852, `v183.34/README.md` 60, DECISIONS 222(D218 기록함). LOCK 없음, `m3p884-*` 없음.

### 884.2 방법(§882 짜임을 따름)
1. **07 파일**: `kproc_build(main, n)` 이 07 본 파일에서 직접 만듭니다(`stage_sparc.py`; 411 행을 `#ifndef\tsparc\t/* plan n (SPARC): the SPARC original has no constant template */` / `#endif\t/* plan n (SPARC) */` 로, 419 행을 `#if\tsparc\t/* plan n (SPARC) begin: original _alloc_posix_proc 0xf000eb8c: memset, then p_pid (authored, D024) */` / 팔 두 줄 / `#else\t/* plan n (SPARC) end */` / 07 419 행 / `#endif\t/* plan n (SPARC) */` 로).
   - 단정: 앵커(411·419 행 글, `posix_proc_zero` 두 번), 줄 수, `sparc`·`m68k`·`plan 88` 글자 없음, 표지 자리 다섯과 글자 다섯 번, `kproc_build(07, 883)` = 고정된 §883 `c02` 스테이지 파일.
   - 차이 `06_reconstruction/evidence/sparc-kern_proc.diff`.
   - `PROVENANCE.tsv` 1 행(1317 → 1318; m68k 덮어쓰기 행의 꼴, `nextmach+authored`; 편집 설명·근거·bss 분류·차이 파일·07 본 파일 SHA·덮어쓰기 SHA, §883·§884 기록). `MODIFICATIONS.md` 1 행(852 → 853). `v183.34/README.md` 46 행에 문장 하나. HANDOFF·STATUS·표준·메모리.
2. **`stage_sparc.py --plan 884`**: `SPARC_C` 에 `'src/bsd/kern/kern_proc.c': 884`, `STAGE_882`, `KP_*`, `kproc_build`·`kproc_restore`·`kproc_number_back`(자리 다섯·바꿈 다섯, `plan 883` 글자 없음)·`precheck_884`(비교 `m3p882-stage`, 다른 파일 하나, build·번호 되돌림 = 고정 탐침, 출처). 관문 41 + `sparc882` = 42. 선택 두 곳, 허용 목록, 머리 설명. 스테이지 `m3p884-stage`.
3. **run** `m3p884-cc`: `m3p815-cc.cmd:485` 에서 `-o` 만 `stage/V884__L2_334__kern_proc.o`. 지문은 앞뒤를 뜨고 §883 과 같아야 합니다.
4. **판정**(미리 정함; `m5_sparc_kproc.py` 에 `adopt-cmd`·`adopt-compare`·`changes_884`·`cbi_884`):
   - run 무결성, 종료 0, stderr = §883 `c02` run 의 stderr 와 같음(대조 경고 넷이 줄 대응대로 옮겨진 글), `tools.actual` 이 §883 run·`m3p832-cc` 와 같음.
   - 새 객체가 §883 `c02` 객체와 파일째 같음. L1 `NOT_MATCH`, 사유 `__DATA,__bss: unverified` 하나, DIFF 함수 없음.
   - bss(§846·§853·§882 차례): `zerofill_sparc.analyse` → 후보 24 개와 겹침 검사(`no_candidate_overlap`) → `checks_ok` → `split_single()` → `conclude()` → 분류. 기대: 음성 검사가 잡힘, `split_single` 거짓, 결론 `reference-inferred`, 후보 [0xf012f1fc, 0xf012f200), L1 `__bss` 배치와 같음.
   - 매니페스트(계획 884, 사전 검사 3, 출처, `replaced` 에 한 번), 관문 42(§882 이름 + `sparc882`), PROVENANCE·MODIFICATIONS.
   - 재집계: `cbi_884` = `cbi_882` + 이번 객체(이번 기록의 분류가 CBI 이고 L1 이 NOT_MATCH 일 때만). 180/24/2/15 → 180/25/2/14.
   - 기록 `09_validation/reconstruction/m5-sparc-kproc-adopt-20261116.json`(소비 기록 SHA·도구 SHA·한계·원시 `bss_records`; 두 번 돌려 같아야 함).
   - 합성 시험: `kproc_restore`(누락·중복·표지 다섯 각각·팔 두 줄 각각 변조, 묶음 옮김, 표지 없는 줄 변조, 추가 표지, 탐침 꼴, 표지 글 변경(번호 되돌림은 고정 탐침과 다름), build 앵커, 07 변경 거부), 번호 되돌림 = 고정 탐침, 884 문턱(앞 계획 스물하나에서 `skip`), `precheck_884` 음성 여섯, `changes_884`(열넷, 마지막 변경을 빼면 결과가 달라짐, 중복 적용 거부), `cbi_884`(분류 아니면 그대로, 이미 있으면 거부, OBJECT_MATCH 거부).
   - 회귀(출력은 `scratch/p884/`): §882 의 서른다섯 + §882 `adopt-compare` + §883 `compare`, 모두 서른일곱이 종료 0 이고 `tools` 칸 말고 기록 전체가 기존 기록과 같아야 합니다.
   - 독립 검증 `scratch/p884/verify884.py`(프로젝트 도구를 들이지 않음): §883 검증기의 엄격한 재배치 판독·엄격한 bss 기준·기호 검사·자체 시험 여섯을 이어받고, 덮어쓰기 직접 구성(고정 탐침과 번호 다섯 줄만 다름, 차이 파일 재생성, 고지 머리 = 07), 스테이지·명령·stderr·지문·매니페스트, 객체 = §883 `c02` 객체, 자체 bss 자리(원본 `__bss` 안(파일 오프셋 0)·4 정렬·원본 기호 없음·기록된 24 후보와 겹치지 않음), 기록 대조, 자체 재집계(명시 변경 기록 스물셋, CBI 집합 = §825 21 + 셋 + 이번 객체), 관문 42, 기록 검사(DECISIONS D218), 가장 새 객체 목록(반영 run 스물둘), `verify882` 21/21·`recheck882` 그대로, `verify883` 은 첫 항목('SPARC 덮어쓰기 없음' 전제)만 실패하고 나머지 15 통과.

### 884.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, 머리 변경, `zerofill_sparc.py` 변경, 이전 기록·run·스테이지 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 884.4 한계(미리 적음)
- CODE+BSS_INFERRED 는 진단 분류입니다. `memset` 직접 호출 표기는 바이트로 생성자 식과 가르지 못한 가운데 고른 것입니다(D218).

### 884.5 codex 검토와 재검증(작업 `ko4fhujxy`, 2026-11-16)
내 오류(먼저): 초안의 회귀 항목에 '종료 0 이고 `tools` 칸 말고 기록 전체가 같음' 이라는 합격 조건을 적지 않았고, `changes_884` 시험에 '마지막 변경을 빼면 다름·중복 적용 거부' 를 적지 않았습니다(선례에는 있음).

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 회귀 합격 조건 누락 | `scratch/p882/regress.py:14`(`strip` 으로 `tools` 를 빼고 비교)·`:25`(`ALL … rc 0 and len(cands)==1`) 를 열어 봄 | ✅ 내 오류 |
| `changes_884` 시험 조건 누락 | `test_m5_sparc_mclock.py` 의 `test_changes_882`(하나 빼면 다름, 중복 거부)를 열어 봄 | ✅ 내 오류 |
| 884.1 사실·집계·`changes_884 = changes_882` 가 맞음 | `_facts.out`(python); `m5_sparc_mclock.py` 의 `changes_882` 는 §880 기록까지만 더함 | ✅ |
| `c02` stderr 618 B, 경고 332·334·434·483; `_memset` 추가는 기호 검사로 확인 | §883 계획의 `_stderr_lines.out`(내 python)·`verify883` 의 기호 항목 | ✅ |
| 반영 뒤 `verify882` 21/21·`verify883` 15/16(첫 항목만) | codex 의 모의 실행 출력은 남지 않음 | ⏭️ 구현에서 직접 돌림 |
| PROVENANCE 꼴(1097 행 모델) | 1097 행 다섯 칸을 `_facts.out` 에서 읽음 | ✅ |

### 884.6 결과(2026-11-16; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-kproc-adopt-20261116.json`)
내 오류(먼저): 이번 절의 구현·실행에서 새로 찾은 내 오류는 없습니다. 계획의 오류는 884.5 에 적었습니다.

- **07 파일**: `07_kernel/v183.34/sparc/src/bsd/kern/kern_proc.c`(521 줄, SHA `6c6974d4…`)는 `kproc_build(07, 884)` 입니다. 표지 `plan 884 (SPARC)` 5 줄(411·413·421·424·426 행, m68k 계획 471 표지와 같은 자리)과 작성 2 줄(`memset(...)`·`px->p_pid = 0;`)을 더했고, 고정된 §883 `c02` 스테이지 파일과는 표지 번호만 다릅니다. 차이는 `06_reconstruction/evidence/sparc-kern_proc.diff`(25 줄)입니다.
  - 기록: `PROVENANCE.tsv` 1318 줄(`nextmach+authored`, 일곱 칸, D218, CODE+BSS_INFERRED·`_memset` 명시), `MODIFICATIONS.md` 853 줄, `DECISIONS.md` D218(222 줄), `v183.34/README.md` 46 행에 문장 하나(60 줄 그대로).
  - 07 본 트리·m68k 덮어쓰기는 그대로이고, 공통 덮어쓰기는 없습니다.
- **도구**: `stage_sparc.py --plan 884`(`SPARC_C` 스물하나, `STAGE_882`·`KP_*`, `kproc_build`·`kproc_restore`·`kproc_number_back`·`precheck_884`, 관문 `sparc882`, 선택·허용 목록, 머리 설명). `m5_sparc_kproc.py` 에 `adopt-cmd`·`adopt-compare`·`changes_884`·`cbi_884`. 시험은 `test_stage_sparc` 34/34, `test_m5_sparc_kproc` 7/7 이고, SPARC 시험 파일 34 개가 모두 통과했습니다.
- **스테이지·관문**: `m3p884-stage`(파일 891, 사전 검사 3/3, `replaced` 에 한 번). 관문 42 개가 모두 참이고, 이름 집합은 §882 이름 + `sparc882` 입니다.
- **run** `m3p884-cc`: 명령은 `m3p815-cc.cmd:485` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 는 §883 `c02` run 과 같은 글(대조 경고 넷의 427·476 행이 434·483 행으로 옮겨짐)이고 `output.manifest` 가 맞습니다. 지문은 앞뒤가 같고 §883 과도 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`):
  - 새 객체 `V884__L2_334__kern_proc.o` 가 §883 `c02` 객체와 파일째 같습니다. L1 은 `NOT_MATCH`, 사유는 `__DATA,__bss: unverified` 하나이고 DIFF 함수는 없습니다.
  - bss(§825 방법): 참조 9, 후보 [0xf012f1fc, 0xf012f200), 검사 모두 참, 음성 검사가 잡힘, `split_single` 거짓 → 결론 `reference-inferred`, 분류 CODE+BSS_INFERRED. 기록된 후보 24 개와 겹치지 않고 맞닿는 이웃 후보도 없습니다.
- **집계.** OBJECT_MATCH 180 + CODE+BSS_INFERRED 24 → **25**(`kern_proc`) + L1_RESOLVED_MATCH 2 입니다. 남은 것은 **14** 입니다.
- **링크**: 새 미정의 `_memset` 은 원본이 같은 자리에서 부르는 libc 함수입니다(정의 객체는 링크 단계에서 봄).
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 회귀 서른일곱이 모두 종료 0 이고 도구 SHA 칸 말고 기록과 같습니다(§882 의 서른다섯 + §882 `adopt-compare` + §883 `compare`).
  - 독립 검증 `scratch/p884/verify884.py`(프로젝트 도구를 들이지 않음) 18 항목이 모두 통과했습니다. 엄격한 재배치 판독, 엄격한 bss 기준(0xf012f1fc), 자체 시험 여섯, 자체 bss 자리(원본 `__bss` 안·정렬·원본 기호 없음·기록된 24 후보와 겹치지 않음), 기록 대조, 재집계(명시 변경 기록 스물셋 + CBI 집합), 관문 42, 기록 검사를 했습니다.
  - `verify882` 21/21·`recheck882` 가 그대로 통과합니다. `verify883` 은 계획대로 첫 항목('SPARC 덮어쓰기 없음' 전제)만 실패하고 나머지 15 는 통과합니다.
- **한계**: CODE+BSS_INFERRED 는 진단 분류입니다. `memset` 직접 호출 표기는 바이트로 생성자 식과 가르지 못한 가운데 고른 것입니다(D218). m68k·x86 은 컴파일하지 않았고, 그 스테이지가 그대로임을 관문으로 보였습니다.

## 885. M5-SPARC-68 — `vm_kern` 의 SPARC 꼴: `kmem_alloc_prim` 의 넷째 인자 `find_space`(m68k 계획 460 꼴)와 `kmem_mb_alloc` 의 `mb_map` 하나 검사(swapfs 없음)(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만)

### 885.1 사실(python·열람; `scratch/p885/facts1.py`·`_facts1.out`·`_facts2.out`·`_facts3.out`·`_sizes.out`·`_side_prim.out`·`_side_mb.out`·`_align_mb.out`)
- **고른 까닭**: 남은 14 가운데 m68k 덮어쓰기를 지닌 `vm_kern` 은 크기가 다른 함수 다섯이 두 원인으로 설명됩니다(아래).
- **소스**: SPARC 는 07 본 파일 `07_kernel/src/vm/vm_kern.c` 를 컴파일합니다(708 줄, SHA `93b00d97…`; PROVENANCE 603 행 `nextmach+mach4`). 공통·SPARC 덮어쓰기는 없고, `m3p832-stage`·`m3p884-stage` 의 파일은 07 본 파일과 같습니다. `sparc`·`m68k`·`plan 88` 글자는 없습니다.
  - 511 행 `\tif (map != mb_map && map != swapfs_bit_map && map != swapfs_rem_map)`(계획 243, x86 바이트로 씀; 116 행 `extern vm_map_t swapfs_bit_map, swapfs_rem_map;`, 509 행 주석).
- **m68k 덮어쓰기**(계획 460, 738 줄, SHA `357a8177…`, git 에서 바뀌지 않음): `kmem_alloc_prim` 에 넷째 인자 `find_space` 를 두고(`if (find_space) addr = vm_map_min(map); else addr = *addrp;`, `vm_map_find(…, offset, &addr, size, find_space)`), 호출하는 셋이 `TRUE` 를 넘깁니다. 표지 글자 `plan 460 (m68k)` 가 21 줄에 있습니다(`#if m68k`·`#else`·`#endif` 와 `boolean_t find_space;` 줄). 511 행은 바꾸지 않습니다.
- **지금 SPARC 객체** `V815__`·`V832__L2_175__vm_kern.o`(같은 SHA `be57d398…`): `__text` 2,768 B·`__data` 131 B. 함수 15 개(외부 13 + 지역 `_kmem_alloc_prim` 0·`_kmem_alloc_pages` 876). L1 `NOT_MATCH`(`__TEXT,__text`·`__DATA,__data` unverified).
- **원본** `sparc-217` [0xf0083530, 0xf0083ff4) = 2,756 B. `save` 자리(otool)로 끊은 함수 15 개가 객체와 같은 차례이고, 다른 것은 다섯입니다(python, `_sizes.out`): `kmem_alloc_prim` 360(객체 344, +16), `kmem_alloc` 48(+4), `kmem_alloc_wired` 44(+4), `kmem_alloc_zone` 44(+4), `kmem_mb_alloc` 732(−40). 합 −12 B = 2,756 − 2,768. 원본의 이름 없는 `kmem_alloc_pages` 는 오프셋 900 입니다(객체 876).
- **원인 1**(`_side_prim.out`): 원본 `kmem_alloc_prim` 은 `cmp %i3,0; be` 로 넷째 인자를 보고 `ld [%i0+0x14]`(`vm_map_min(map)`) 또는 `ld [%i1]`(`*addrp`)를 고르며, `vm_map_find` 의 여섯째 인자로 `%i3` 를 넘깁니다. m68k 계획 460 꼴과 같습니다.
- **원인 2**(`_side_mb.out`·`_align_mb.out`): 원본 `kmem_mb_alloc` 은 `_mb_map` 하나만 비교하고 `be,a` 로 넘어가며, 객체의 `_swapfs_bit_map`·`_swapfs_rem_map` 비교 10 낱말이 없습니다(−40 B). NeXTMach `mk-108.1/vm/vm_kern.c:454` 의 `if (map != mb_map)` 꼴입니다.
  - SPARC 원본 기호표에 swapfs 기호가 없고, SPARC 객체 목록에도 swapfs 가 없습니다. 지금 가장 새 목록(832 객체)에서 `_swapfs_bit_map`·`_swapfs_rem_map` 을 참조하는 것은 `vm_kern` 하나입니다(`_facts2.out`). 다른 swapfs 기호로는 `vnode_pager` 가 `_swapfs_enabled` 를 참조합니다(07 `vnode_pager.c:1123`; 남은 객체 `vnode_pager` 의 단서로 적어 둠, 이번 범위 밖).
- **기호**(대조): COMMON 2, UNDF 45(`_swapfs_bit_map`·`_swapfs_rem_map` 포함).
- **컴파일 줄**: `08_build/runs/tools/m3p815-cc.cmd:411`(`-c`; 412 행 `-M`). 대조 `m3p832-cc/run.sh:356` 의 로그 `336.err` 는 330 B, 경고 둘(07 680·706 행).
- **집계**: 180/25/2, 남은 14. LOCK 은 없습니다.

### 885.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_vmkern.py`; 07 변경 없음)
1. **변형**(실행 전 고정, 하나): `d01`(742 줄).
   - m68k 계획 460 의 묶음을 SPARC 로 옮깁니다. 표지 줄의 `m68k` → `sparc`, `plan 460 (m68k)` → `plan 885 (SPARC)`, `the m68k original` → `the SPARC original` 만 바꿉니다. `edit(main, m68k)` 은 m68k 덮어쓰기에서 `#if m68k` 팔과 표지를 떼면 07 본 파일임을 먼저 단정합니다.
   - 511 행을 `#if\tsparc\t/* plan 885 (SPARC): the SPARC original checks mb_map only, as NeXTMach mk-108.1/vm/vm_kern.c:454 (no swapfs) */` / `\tif (map != mb_map)` / `#else\t/* plan 885 (SPARC) */` / 07 511 행 / `#endif\t/* plan 885 (SPARC) */` 로 감쌉니다. 116 행 `extern` 과 509 행 주석은 그대로 둡니다(쓰지 않는 `extern` 은 기호를 내지 않을 것으로 봄; 기호 관문으로 확인).
   - `unedit` 은 07 로 되돌리고, 편집은 줄 대응표를 냅니다.
2. **스테이지** `m5p885-stage` = `m3p884-stage` 사본 + `vm_kern.c` 한 파일만.
3. **run** `m5p885-sparc-1`: `m3p815-cc.cmd:411` 에서 `-o` 만 `stage/P885__L2_175__vm_kern.o`. 지문은 앞뒤를 뜨고 §884 와 같아야 합니다.
4. **판정**(미리 정함):
   - 관문: run 무결성, 종료 0, stderr = 대조 `336.err` 의 경고 둘을 줄 대응표로 옮긴 글(다른 진단이 있으면 그대로 기록, 관문 거짓), `tools.actual` = `m3p832-cc`, 대조·이미지 SHA.
   - 기호 관문(대조와 이름으로): 텍스트 외부 13 이름·결합, 지역은 `_kmem_alloc_prim`(0)·`_kmem_alloc_pages`(900), COMMON 2 이름·크기, 미정의는 대조 45 에서 `_swapfs_bit_map`·`_swapfs_rem_map` 둘이 빠진 43(이름·결합), 절은 `__text`·`__data`, 중복 없음.
   - 지지: 사유 없는 OBJECT_MATCH(`__text` 2,756 B 가 0xf0083530, `__data` 131 B), 함수 15 개 크기가 원본 차례와 같음. 사유가 남으면 그대로 적고 다시 계획합니다.
5. **m68k·x86 은 컴파일하지 않습니다.** 07 반영 꼴은 사용자 결정입니다.
6. **기록** `09_validation/reconstruction/m5-sparc-vmkern-20261116.json`(두 번 돌려 같아야 함).
   - 합성 시험(`test_m5_sparc_vmkern.py`): 편집 자리·줄 수·표지(m68k 표지와 같은 자리 + mb 묶음), `unedit`, 줄 대응표, m68k 덮어쓰기 변조·07 앵커 변조·줄 더함 거부, 표지 글 변경·누락·떠도는 `#endif`·팔 줄 변조 거부, 기대 stderr 만들기, 기호 관문 거부(텍스트 결합, 중복, 지역 자리, COMMON 크기, `_swapfs_*` 남음, 다른 미정의 빠짐·더함·결합, 다른 절), `manifest_entry`.
   - 독립 검증 `scratch/p885/verify885.py`(프로젝트 도구를 들이지 않음): 어느 결과든 07·m68k 덮어쓰기 불변, 스테이지 글 직접 구성과 스테이지 차이 하나, 명령·stderr·지문, 관문 결과가 기록과 같음. 지지되지 않으면 함수별 크기·바이트/참조 차이와 미검증 사유를 독립으로 구해 기록과 맞댑니다. 지지되면 엄격한 재배치 판독으로 두 절 전체가 원본과 같음, 외부 텍스트 기호 = 원본, 지역 둘이 원본 `save` 자리, 자체 시험 다섯(대조 `__text` 재배치: 외부 호출 75·외부 HI22/LO10 62(더할 값 모두 0)·지역 HI22/LO10 20(대상 `__data` 20)·지역 호출 5, `_relocs.out`; 그래서 더할 값 시험은 `__data` 대상 지역 LO10 낱말로, 외부 대상 이동은 HI22/LO10 으로 참조하는 외부 기호 하나로, 낱말 바꿈, 어긋난·절 끝(2,756 B) 가짜 재배치; 기대 수는 탐침 객체에서 따로 셈).

### 885.3 하지 않는 것
- 07 변경, 공통·m68k 덮어쓰기 변경, 머리 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 이전 기록·run 변경, 커밋

### 885.4 한계(미리 적음)
- 바이트가 같아도 원본 소스 표기(`#if sparc` 갈래, `find_space` 이름)는 증명되지 않습니다. `find_space` 는 m68k 계획 460 의 추정 이름(D078)을 따릅니다.

### 885.5 codex 검토와 재검증(작업 `kbnq9jwfn`, 2026-11-16)
내 오류(먼저):
1. 초안의 합계 식 '−12 B = 2,768 − 2,756' 은 부호가 거꾸로였습니다(python: 2,756 − 2,768 = −12).
2. 초안은 '`_swapfs_*` 를 참조하는 것은 `vm_kern` 하나' 라고 넓게 적었습니다. `vnode_pager` 가 `_swapfs_enabled` 를 참조합니다. `_swapfs_bit_map`·`_swapfs_rem_map` 으로 좁혔습니다.
3. 초안의 독립 검증은 지지되지 않을 때 무엇을 다시 잴지 적지 않았습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 합계 식 부호 | python `2756 - 2768` = −12 | ✅ 내 오류 1 |
| `vnode_pager` 도 `_swapfs_enabled` 참조 | python 으로 832 객체 전부의 swapfs 기호를 셈 → `vm_kern` 의 둘, `vnode_pager` 의 `_swapfs_enabled`; 07 `vnode_pager.c:1123` 을 열어 봄 | ✅ 내 오류 2 |
| 비지지 결과의 독립 재검산 | §883 계획의 같은 요구와 맞대어 봄 | ✅ 내 오류 3 |
| 세 호출자가 `mov 1,%o3`(넷째 인자 TRUE) | otool 134292·134383·134628 행(0xf00836b4·0xf0083818·0xf0083bd0)을 열어 봄 | ✅ |
| 원본 `kmem_mb_alloc` 은 `_mb_map` 만 비교 | otool 0xf0083bec `sethi 0xf0134400`(= `_mb_map` 0xf0134780 의 위)와 `_side_mb.out` | ✅ |
| 나머지 174 낱말·`__data` 131 B 는 원본과 같다 | codex 의 실행 출력이 남지 않음 | ⏭️ 컴파일한 탐침을 엄격하게 비교해 직접 확인함 |
| 경고 줄 680→714·706→740, 742 줄, 미정의 43, 지역 0·900, 기준 적절 | 줄 대응은 구현에서 python 으로 단정 | ✅(구현에서 확인) |

### 885.6 결과(2026-11-16; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-vmkern-20261116.json`)
내 오류(먼저): 합성 시험 둘이 내 잘못으로 처음에 틀렸습니다. 하나는 항상 참인 비교를 남긴 것(지움), 하나는 m68k 덮어쓰기와 맞댈 때 mb 묶음 다섯 줄을 다 빼 07 511 행까지 지운 것(더한 네 줄만 빼도록 고침)입니다. 도구 쪽은 고치지 않았습니다.

- **구현**: 새 도구 `10_tools/reconstruction/m5_sparc_vmkern.py`(`strip_arms`·`edit`·`unedit`·`expected_stderr`·`symbol_gate`·`stage`·`cmd`·`compare`)와 합성 시험 `test_m5_sparc_vmkern.py`(5/5)를 두었습니다. 스테이지 `m5p885-stage`(742 줄), run `m5p885-sparc-1`(`scratch/p885/run885.sh`)을 돌렸습니다. 지문은 앞뒤가 같고 §884 와도 같습니다. 상태 `00 0`, stderr 는 대조 경고 둘이 680 → 714, 706 → 740 행으로만 옮겨졌습니다.
- **판정**: 지지됩니다(`supported` true). 사유 없는 OBJECT_MATCH 입니다. `__text` 2,756 B 가 0xf0083530, `__data` 131 B 가 0xf01119a0 에 놓이고, 함수 15 개 크기가 원본 차례와 같습니다. 미정의는 대조에서 `_swapfs_bit_map`·`_swapfs_rem_map` 둘만 빠진 43 입니다(116 행 `extern` 은 기호를 내지 않음).
- **재현과 검증**: `compare` 를 두 번 돌린 기록이 바이트까지 같습니다. 독립 검증 `scratch/p885/verify885.py`(프로젝트 도구를 들이지 않음) 10 항목이 모두 통과했습니다. 07·m68k 덮어쓰기 불변, m68k 덮어쓰기에서 팔을 떼면 07, 스테이지 글 직접 구성(표지 줄만 바꾼 m68k 글 + mb 묶음, 떼면 07), NeXTMach `vm_kern.c:454` 글, 명령·stderr·지문, 엄격한 재배치 판독으로 두 절 전체가 원본과 같음, 외부 텍스트 기호 13 = 원본, 지역 둘이 원본 `save` 자리(0·900), 자체 시험 다섯을 확인했습니다.
- **해석과 한계**: SPARC 183.34 의 `vm_kern` 은 m68k 와 같이 `kmem_alloc_prim` 에 넷째 인자 `find_space` 가 있고, swapfs 가 없어 `kmem_mb_alloc` 은 NeXTMach 처럼 `mb_map` 하나만 검사합니다. m68k 원본은 swapfs 검사를 지니므로(07 511 행 그대로 바이트가 같음) 이 검사는 SPARC 만의 꼴입니다. 표기와 `find_space` 이름은 바이트로 증명되지 않습니다. 반영 꼴은 사용자 결정이고 집계는 그대로입니다(180/25/2, 남은 14).

## 886. M5-SPARC-69 — D219: `vm_kern.c` 의 SPARC 꼴(§885 `d01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-16; 실기는 컴파일만)

### 886.1 사실(python·열람; `scratch/p886/facts.py`, 출력 `_facts.out`)
- **D219**(사용자 확정): `07_kernel/v183.34/sparc/src/vm/vm_kern.c` = 07 본 파일 + 34 줄(m68k 계획 460 의 묶음을 표지 줄만 바꿔 옮긴 것 + `kmem_mb_alloc` 의 `#if sparc` `if (map != mb_map)` 묶음; 742 줄; 표지 `plan 886 (SPARC)`). 공통·m68k 덮어쓰기는 만들지 않고 07 본 트리는 바꾸지 않습니다.
- **07 본 파일** `07_kernel/src/vm/vm_kern.c`(708 줄, SHA `93b00d97…`, git 에서 바뀌지 않음; PROVENANCE 603 행 `nextmach+mach4`). **m68k 덮어쓰기**(738 줄, SHA `357a8177…`, git 에서 바뀌지 않음; PROVENANCE 행 `nextmach+mach4`, NeXTMach·Mach4 URL·커밋, `mk-108.1/vm/vm_kern.c; mach4/kernel/vm/vm_kern.c:55 (kernel_map)`, NeXTMach CMU 고지·Mach4 CMU/Utah 고지·작성 줄 D024).
- **§885 탐침**: 스테이지 `m5p885-stage` 의 파일(742 줄, SHA `f518fcc7…`)은 사유 없는 OBJECT_MATCH 입니다.
- **SPARC 덮어쓰기 트리** `src/vm/` 에는 `vm_mem_region.c`·`vm_resident.c` 가 있고 `vm_kern.c` 는 없습니다. 공통에도 없습니다. `SPARC_C` 는 스물하나, 마지막 계획은 884(관문 42, 모두 통과). `m3p884-stage` 의 파일은 07 본 파일과 같습니다.
- **집계 기준**(python): `changes_886()` = `changes_884()`(열넷; §882·§884 는 OBJECT_MATCH 변경이 없음). CBI 집합은 `cbi_884`(§825 21 + `miniMon` + `nfs_vnodeops` + `mach_clock` + `kern_proc`). 적용하면 180/25/2/14, 이번 객체를 OBJECT_MATCH 로 바꾸면 181/25/2/13.
- 기록 줄 수: PROVENANCE 1318, MODIFICATIONS 853, `v183.34/README.md` 60, DECISIONS 223(D219 기록함). LOCK 없음, `m3p886-*` 없음.

### 886.2 방법(§880·§872 짜임)
1. **07 파일**: `vmkern_build(main, m68k, n)`(`stage_sparc.py`)이 SHA 로 고정한 07 본 파일과 m68k 덮어쓰기 글에서 만듭니다. m68k 덮어쓰기에서 팔을 떼면 07 임을 단정하고, `plan 460 (m68k)` 표지 줄의 `#if\tm68k`·`plan 460 (m68k)`·`the m68k original` 만 `#if\tsparc`·`plan n (SPARC)`·`the SPARC original` 로 바꾼 뒤, 07 511 행 자리에 `mb_map` 묶음(§885 와 같은 글, 번호만 n)을 둡니다.
   - 단정: 두 바탕 SHA, 줄 수, 표지 줄 자리와 개수, 결과에 `m68k` 글자 없음, 떼면 07, `vmkern_build(07, m68k, 885)` = 고정된 §885 스테이지 파일.
   - 차이 `06_reconstruction/evidence/sparc-vm_kern.diff`(07 본 파일 대비).
   - `PROVENANCE.tsv` 1 행(1318 → 1319; m68k 덮어쓰기 행의 꼴 `nextmach+mach4`, 두 URL·커밋·D024·D219, 경로, 고지 칸, 편집 설명(m68k 계획 460 묶음 + NeXTMach `vm_kern.c:454` 꼴 `mb_map` 묶음)·근거·07 본 파일 SHA·m68k 덮어쓰기 SHA·덮어쓰기 SHA·차이 파일, §885·§886 기록). `MODIFICATIONS.md` 1 행(853 → 854). `v183.34/README.md` 46 행에 문장 하나. HANDOFF·STATUS·표준·메모리.
2. **`stage_sparc.py --plan 886`**: `SPARC_C` 에 `'src/vm/vm_kern.c': 886`, `STAGE_884`, `VK_*`(고정 SHA 둘 포함), `vmkern_build`·`vmkern_restore`·`vmkern_number_back`(표지 자리·바꿈 수 단정, `plan 885` 글자 없음)·`precheck_886`(비교 `m3p884-stage`, 다른 파일 하나, build·번호 되돌림 = 고정 탐침, 출처). 관문 42 + `sparc884` = 43. 선택 두 곳, 허용 목록, 머리 설명. 스테이지 `m3p886-stage`.
3. **run** `m3p886-cc`: `m3p815-cc.cmd:411` 에서 `-o` 만 `stage/V886__L2_175__vm_kern.o`. 지문은 앞뒤를 뜨고 §885 와 같아야 합니다.
4. **판정**(미리 정함; `m5_sparc_vmkern.py` 에 `adopt-cmd`·`adopt-compare`·`changes_886`):
   - run 무결성, 종료 0, stderr = §885 run 의 stderr(대조 경고 둘이 714·740 행으로 옮겨진 글), `tools.actual` 이 §885 run·`m3p832-cc` 와 같음.
   - 새 객체가 §885 객체와 파일째 같음. L1 사유 없는 OBJECT_MATCH, 배치 0xf0083530·0xf01119a0.
   - 매니페스트(계획 886, 사전 검사 3, 출처, `replaced` 에 한 번), 관문 43(§884 이름 + `sparc884`), PROVENANCE·MODIFICATIONS.
   - 재집계: 180/25/2/14 → 181/25/2/13(CBI 집합은 `cbi_884` 그대로).
   - 기록 `09_validation/reconstruction/m5-sparc-vmkern-adopt-20261116.json`(소비 기록 SHA·도구 SHA·한계; 두 번 돌려 같아야 함).
   - 합성 시험: `vmkern_restore`(누락·중복·표지 줄 각각 변조, 묶음 옮김, 표지 없는 줄 변조, 추가 표지, 탐침 꼴, 표지 글 변경(번호 되돌림은 고정 탐침과 다름), m68k 바탕 SHA 다름, build 앵커, 07 변경 거부), 번호 되돌림 = 고정 탐침, 886 문턱(앞 계획 스물둘에서 `skip`), `precheck_886` 음성 여섯, `changes_886`(열넷, 하나 빼면 다름, 중복 거부).
   - 회귀(출력은 `scratch/p886/`): §884 의 서른일곱 + §884 `adopt-compare` + §885 `compare`, 모두 서른아홉이 종료 0 이고 `tools` 칸 말고 기록과 같아야 합니다.
   - 독립 검증 `scratch/p886/verify886.py`(프로젝트 도구를 들이지 않음): §885 검증기의 엄격한 재배치 판독·기호 검사·자체 시험 다섯을 이어받고, 덮어쓰기 직접 구성(고정 탐침과 번호만 다름, 떼면 07, 차이 파일 재생성, 고지 머리 = 07), 스테이지·명령·stderr·지문·매니페스트, 객체 = §885 객체, 자체 재집계(명시 변경 기록 스물셋 + 이번 기록 = 스물넷; CBI 집합 = §825 21 + 넷), 관문 43, 기록 검사(DECISIONS D219), 가장 새 객체 목록(반영 run 스물셋), `verify884` 18/18 그대로, `verify885` 는 첫 항목('SPARC 덮어쓰기 없음' 전제)만 실패하고 나머지 9 통과.

### 886.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, 머리 변경, 이전 기록·run·스테이지 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 886.4 codex 검토와 재검증(작업 `km3r45pqo`, 2026-11-16)
내 오류: 이번 검토에서 드러난 계획의 오류는 없습니다. 다만 오래된 검증기 하나의 영향을 초안에 적지 않았습니다(아래).

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 886.1 사실·`changes_886 = changes_884`·집계가 맞음 | `_facts.out`(python) 다시 읽음 | ✅ |
| 고정한 m68k 글에서 만드는 방법이 §872 선례와 맞음 | `stage_sparc.py` 의 `kclock_build`(고정 SHA `KC_M68K_SHA`)를 다시 읽음 | ✅ |
| 회귀 서른아홉·독립 재집계 스물넷·반영 run 스물셋·관문 43 | §884 `regress.py`·`verify884.py` 의 목록과 맞대어 셈 | ✅ |
| 반영 뒤 `verify884` 18/18·`verify885` 9/10 | codex 의 모의 출력은 남지 않음 | ⏭️ 구현에서 직접 돌림 |
| 오래된 `verify811` 은 덮어쓰기 전부에 'Carnegie 없음' 을 요구해 새 파일로 BAD 가 하나 더 생김 | `scratch/p811/verify811.py:13–14`(파일 수 16 고정)·`:55`('project text only')를 열고, 지금 돌려 보니 이미 `SOME BAD 65`(반영 전) | ✅ 낡은 전제의 검증기라 이번 판정에 쓰지 않음(반영 뒤 BAD 수만 기록) |
| PROVENANCE 꼴은 m68k 행(1090)을 따름 | 1090 행을 열어 봄 | ✅ |

### 886.5 결과(2026-11-16; 실기는 컴파일만; 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-vmkern-adopt-20261116.json`)
내 오류(먼저): `vmkern_build` 가 `hashlib` 를 쓰는데 `stage_sparc.py` 머리에는 들이지 않아(§872 때와 같은 일) 함수 안에서 들이도록 했습니다. 처음 둔 m68k 바탕 SHA 는 앞 8 자리만이었는데, 전체 64 자리로 고정하도록 바꿨습니다(실행 전, 산출물 없음).

- **07 파일**: `07_kernel/v183.34/sparc/src/vm/vm_kern.c`(742 줄, SHA `1d848405…`)는 `vmkern_build(07, m68k 덮어쓰기(고정), 886)` 입니다. 표지 `plan 886 (SPARC)` 가 24 줄에 있고(계획 460 표지 21 + `mb_map` 묶음 3), 고정된 §885 스테이지 파일과는 표지 번호만 다릅니다. 차이는 `06_reconstruction/evidence/sparc-vm_kern.diff`(93 줄)입니다.
  - 기록: `PROVENANCE.tsv` 1319 줄(m68k 덮어쓰기 행의 2–5 칸을 그대로 따른 `nextmach+mach4`, 두 바탕 SHA, D219), `MODIFICATIONS.md` 854 줄, `DECISIONS.md` D219(223 줄), `v183.34/README.md` 46 행에 문장 하나(60 줄 그대로).
  - 07 본 트리·m68k 덮어쓰기는 그대로이고, 공통 덮어쓰기는 없습니다.
- **도구**: `stage_sparc.py --plan 886`(`SPARC_C` 스물둘, `STAGE_884`·`VK_*`(07·m68k 바탕 SHA 고정), `vk_strip`·`vmkern_build`·`vmkern_restore`·`vmkern_number_back`·`precheck_886`, 관문 `sparc884`, 선택·허용 목록, 머리 설명). `m5_sparc_vmkern.py` 에 `adopt-cmd`·`adopt-compare`·`changes_886`. 시험은 `test_stage_sparc` 36/36, `test_m5_sparc_vmkern` 6/6 이고, SPARC 시험 파일 35 개가 모두 통과했습니다.
- **스테이지·관문**: `m3p886-stage`(파일 891, 사전 검사 3/3, `replaced` 에 한 번). 관문 43 개가 모두 참이고, 이름 집합은 §884 이름 + `sparc884` 입니다.
- **run** `m3p886-cc`: 명령은 `m3p815-cc.cmd:411` 에서 `-o` 만 바꾼 것입니다. 종료 0, stderr 는 §885 run 과 같은 글(경고 둘이 714·740 행)이고 `output.manifest` 가 맞습니다. 지문은 앞뒤가 같고 §885 와도 같습니다.
- **판정**(미리 정한 기준 모두 충족, `expected: true`): 새 객체 `V886__L2_175__vm_kern.o` 가 §885 객체와 파일째 같고, L1 은 사유 없는 OBJECT_MATCH(배치 0xf0083530·0xf01119a0)입니다.
- **집계.** OBJECT_MATCH 180 → **181**(`vm_kern`) + CODE+BSS_INFERRED 25 + L1_RESOLVED_MATCH 2 입니다. 남은 것은 **13** 입니다.
- **링크**: 가장 새 객체 목록(221, 반영 run 23)에서 `_swapfs_bit_map`·`_swapfs_rem_map` 을 참조하는 객체가 없어졌습니다(SPARC 에는 swapfs 정의가 없으므로 링크 의무가 줄어듦). `vnode_pager` 의 `_swapfs_enabled` 참조는 그대로입니다.
- **재현과 검증**:
  - `adopt-compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 회귀 서른아홉이 모두 종료 0 이고 도구 SHA 칸 말고 기록과 같습니다(§884 의 서른일곱 + §884 `adopt-compare` + §885 `compare`).
  - 독립 검증 `scratch/p886/verify886.py`(프로젝트 도구를 들이지 않음) 17 항목이 모두 통과했습니다. 덮어쓰기 직접 구성(고정 m68k 글에서; 떼면 07), 엄격한 재배치 판독, 자체 시험 다섯, 기록 대조, 재집계(명시 변경 기록 스물셋 + 이번 기록, CBI 집합 = §825 21 + 넷), 관문 43, 기록 검사를 했습니다.
  - `verify884` 18/18 이 그대로 통과합니다. `verify885` 는 계획대로 첫 항목('SPARC 덮어쓰기 없음' 전제)만 실패하고 나머지 9 는 통과합니다.
  - 오래된 `verify811`(덮어쓰기 16 개·고지 없는 글을 전제)은 반영 전 `SOME BAD 65`, 반영 뒤 `SOME BAD 66` 입니다. 늘어난 하나는 새 `vm_kern.c` 의 'project text only'(CMU 고지를 지니므로)입니다. 낡은 전제라 판정에 쓰지 않습니다.
- **한계**: 바이트가 같다고 원본 소스 표기가 증명되지는 않습니다(`find_space` 는 계획 460 의 추정 이름). m68k·x86 은 컴파일하지 않았고, 그 스테이지가 그대로임을 관문으로 보였습니다.

## 887. M5-SPARC-70 — `kern_exec` 의 SPARC 꼴: `execve` 의 SPARC 사용자 스택 꾸리기(8 바이트 맞춤 `SA()`, 창 저장 영역 `WINDOWSIZE`, `unixproc` 안의 dyld 낱말, `PC`·`nPC`)를 원본 바이트로 작성(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만)

### 887.1 사실(python·열람; `scratch/p887/sizes.py`·`_sizes.out`·`_align_execve.out`·`_side_execve.out`·`_facts1.out`·`_plan_calc.out`, otool 목록 10401–10496 행)
- **고른 까닭**: 남은 13 가운데 m68k 덮어쓰기를 지닌 `kern_exec` 은 원본과 다른 함수가 `_execve` 하나입니다(원본 2,852 B, 객체 2,796 B, +56 B = 14 낱말; `save` 자리로 끊은 함수 여섯 가운데 나머지 다섯은 크기가 같음, python).
- **소스**: SPARC 는 07 본 파일 `07_kernel/src/bsd/kern/kern_exec.c` 를 컴파일합니다(723 줄, SHA `ce184603…`, git 에서 바뀌지 않음). 공통·SPARC 덮어쓰기는 없고, `m3p832-stage`·`m3p886-stage` 의 파일은 07 본 파일과 같습니다. `sparc`·`m68k` 글자는 없습니다.
  - 442–482 행: `ucp = …user_stack;`, `if (load_result.unixproc) { ucp = ucp - nc - NBPW; ap = ucp - na*NBPW - 3*NBPW; u.u_ar0[SP] = ap; (void) suword((caddr_t)ap, na-ne); …(인자 복사 고리)… (void) suword((caddr_t)ap, 0); }`, 475–481 행 `if (load_result.dynlinker) { sp = u.u_ar0[SP] - NBPW; u.u_ar0[SP] = sp; suword(sp, mach_header); }`, 482 행 `u.u_ar0[PC] = load_result.entry_point;`(계획 210·291, x86 바이트로 씀; Darwin 0.1 `kern_exec.c:594–662` 과 같은 짜임).
  - m68k 덮어쓰기(계획 444·445)는 PC 를 SDK `PCH`/`PCL` 로 쓰고 PMON 사건 묶음을 둡니다. m68k 기계에 묶인 꼴이라 SPARC 에는 쓰지 않습니다.
- **원본 `_execve` 의 다른 자리**(0xf000c0ac–0xf000c1ec, otool):
  - `unixproc`(낱말 비트 31) 거짓이면 0xf000c1c4 로 뜁니다. 참이면 `%l2 = user_stack` 이고, `dynlinker`(비트 30) 를 봅니다.
  - `dynlinker` 참: `%l1 = %l2 - ((nc + na*4 + 0x1b) & ~7)`, `suword(%l1, mach_header)`, `u_ar0[SP] = %l1 - 0x40`, `%l1 += 4`.
  - 거짓: `%l1 = %l2 - ((nc + na*4 + 0x17) & ~7)`, `u_ar0[SP] = %l1 - 0x40`.
  - 이어서 `ucp = %l1 + na*4 + 0xc`, `suword(%l1, na - ne)`, 그 뒤 인자 복사 고리는 객체와 같은 꼴입니다.
  - 0xf000c1c4: `u_ar0[1] = entry_point`, `u_ar0[2] = entry_point + 4` 입니다(SDK `architecture/sparc/reg.h` 의 `PC`(1)·`nPC`(2); `SP` = `O6`(17) → +0x44). `unixproc` 밖의 따로 된 `dynlinker` 묶음은 없습니다.
- **레지스터 대응**(객체와 맞대어 봄, `_side_execve.out`): `nc` = `%l3`(295 행 `clr`), `na` = `%l5`, `ne` = `%i2`(447 행 `sub %l5,%i2`), `load_result.mach_header` = `[%fp-0xa8]`(480 행), `entry_point` = `[%fp-0xa4]`(482 행). 원본의 `user_stack` 읽기(`ld [%o0+0x84],%l2`)는 `bge` 의 지연 자리라 `unixproc` 거짓일 때도 돕니다.
- **SDK 이름**: 스테이지의 `components/architecture/sparc/asm_linkage.h`(Sun 1987 머리, 매크로만)에 `WINDOWSIZE (16*4)` 와 `SA(X) (((X)+(STACK_ALIGN-1)) & ~(STACK_ALIGN-1))`(`STACK_ALIGN` 8)이 있습니다. `SA(nc + na*NBPW + 4*NBPW)` 는 `(…+0x17) & ~7`, 한 낱말을 더하면 `0x1b` 로 원본 상수와 맞습니다(python). 참조 소스(NeXTMach·Darwin)에는 SPARC 꼴이 없습니다. 이 머리는 `reg.h` 를 들이고 매크로 21 이름(포함 막이 빼고)만 정의합니다(`#endif GPROF` 꼴 지시는 이미 쓰는 `reg.h:42` 에도 있음). 그 이름 가운데 어느 것도 07 `kern_exec.c` 에 나오지 않습니다(python). 34 행 뒤에 들이므로 그 뒤 머리와의 충돌은 stderr 관문과 바이트 비교로 잡습니다.
- **지금 SPARC 객체** `V815__`·`V832__L2_208__kern_exec.o`(같은 SHA `f84737ea…`): `__text` 3,696 B·`__data` 477 B, 지역 `_load_return_to_errno`(텍스트 3,568)·`_other_init.88`(자료 392). L1 `NOT_MATCH`(`__TEXT,__text: unverified`).
- **컴파일 줄**: `m3p815-cc.cmd:437`(`-c`; 438 행 `-M`). 대조 `m3p832-cc/run.sh:382` 의 로그 `362.err` 는 0 B.
- **집계**: 181/25/2, 남은 13. LOCK 은 없습니다.

### 887.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_kexec.py`; 07 변경 없음)
1. **변형**(실행 전 고정, 하나): `e01`(746 줄, 작성 D024; 표지 `plan 887 (SPARC)`).
   - 34 행(`#import <machine/reg.h>`) 뒤: `#if sparc` / `#import <architecture/sparc/asm_linkage.h>` / `#endif`.
   - 443–447 행을 `#if sparc` 팔(아래 12 줄)의 `#else` 쪽에 둡니다(팔과 `#else` 쪽이 같은 `{` 를 엽니다):
     ```
     	if (load_result.unixproc) {
     		if (load_result.dynlinker) {
     			ap = ucp - SA(nc + na*NBPW + 5*NBPW);
     			(void) suword((caddr_t)ap, load_result.mach_header);
     			u.u_ar0[SP] = ap - WINDOWSIZE;
     			ap += NBPW;
     		} else {
     			ap = ucp - SA(nc + na*NBPW + 4*NBPW);
     			u.u_ar0[SP] = ap - WINDOWSIZE;
     		}
     		ucp = ap + na*NBPW + 3*NBPW;
     		(void) suword((caddr_t)ap, na-ne);
     ```
   - 475–482 행을 `#if sparc` 팔 `\tu.u_ar0[PC] = load_result.entry_point;` / `\tu.u_ar0[nPC] = load_result.entry_point + 4;` 의 `#else` 쪽에 둡니다.
   - `edit(main)` 은 앵커(34·442–448·474–482 행 글, 줄 수, 아키텍처 글자 없음)를 단정하고, `unedit` 은 07 로 되돌리며, 편집은 줄 대응표를 냅니다.
2. **스테이지** `m5p887-stage` = `m3p886-stage` 사본 + `kern_exec.c` 한 파일만.
3. **run** `m5p887-sparc-1`: `m3p815-cc.cmd:437` 에서 `-o` 만 `stage/P887__L2_208__kern_exec.o`. 지문은 앞뒤를 뜨고 §886 과 같아야 합니다.
4. **판정**(미리 정함):
   - 관문: run 무결성, 종료 0, stderr 0 B(대조와 같음), `tools.actual` = `m3p832-cc`, 대조·이미지 SHA.
   - 기호 관문(대조와 이름으로): 텍스트 외부 5 이름·결합, 지역은 `_load_return_to_errno`(텍스트, 원본 `save` 자리 3,624)·`_other_init.88`(자료 392), 데이터 외부 3 이름·오프셋, COMMON 14 이름·크기, 미정의 38 이름·결합이 같음, 절 둘, 중복 없음.
   - 지지: 사유 없는 OBJECT_MATCH(`__text` 3,752 B 가 0xf000b848, `__data` 477 B), 함수 여섯 크기가 원본 차례와 같음. 지지 안 되면 `_execve` 의 남은 낱말 차이를 남기고 다시 계획합니다.
5. **m68k·x86 은 컴파일하지 않습니다.** 07 반영 꼴은 사용자 결정입니다.
6. **기록** `09_validation/reconstruction/m5-sparc-kexec-20261116.json`(두 번 돌려 같아야 함).
   - 합성 시험(`test_m5_sparc_kexec.py`): 편집 자리·줄 수·표지·팔 글, `unedit`, 줄 대응표, 앵커 변조·아키텍처 글자·줄 더함 거부, 표지 글 변경·누락·떠도는 `#endif`·팔 줄 변조 거부, 기호 관문 거부(텍스트 결합, 중복, 지역 자리·이름, 데이터 오프셋, COMMON 크기, 미정의 더함·빠짐·결합, 다른 절), `manifest_entry`.
   - 독립 검증 `scratch/p887/verify887.py`(프로젝트 도구를 들이지 않음): 어느 결과든 07 불변, 스테이지 글 직접 구성과 스테이지 차이 하나, 명령·stderr·지문, 관문 결과가 기록과 같음. 지지되지 않으면 함수별 크기·차이를 독립으로 다시 재 기록과 맞댑니다. 지지되면 엄격한 재배치 판독으로 두 절 전체가 원본과 같음, 외부 텍스트 기호 = 원본, 지역 텍스트 기호가 원본 `save` 자리, 자체 시험 아홉(대조 `__text` 재배치: 외부 호출 52·외부 HI22 25/LO10 38(`_active_u` 에 더할 값 4 하나)·지역 HI22 10/LO10 15(대상 `__data` 23·`__text` 2)·지역 VANILLA 8(대상 `__text`)·지역 호출 5, `__data` 재배치 없음, `_relocs2.out`; 그래서 (1) 외부 더할 값 버림(`_active_u` +4 가 사라져 실패함을 확인), (2) `__data` 대상 지역 LO10 더할 값 바꿈, (3) 외부 대상 이동, (4) 낱말 바꿈, (5) 어긋난 가짜 재배치, (6) 절 끝(3,752 B) 가짜 재배치, (7) `__data` 마지막 바이트(오프셋 476) 바꿈, (8) HI22 의 PAIR 뺌·떠도는 PAIR, (9) 같은 자리 primary 둘; 기대 수는 탐침 객체에서 따로 셈).

### 887.3 하지 않는 것
- 07 변경, 공통·m68k 덮어쓰기 변경, 머리 변경(SDK 머리를 들이기만 함), 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 이전 기록·run 변경, 커밋

### 887.4 한계(미리 적음)
- 원본 바이트로 쓴 글이라(D024) 표기(`SA`·`WINDOWSIZE` 매크로를 썼는지, 문장 차례)는 증명되지 않습니다. 같은 낱말을 내는 다른 표기(문자 상수 등)는 시험하지 않습니다.

### 887.5 codex 검토와 재검증(작업 `kqbtp5402`, 2026-11-16)
내 오류(먼저):
1. 초안은 Darwin `kern_exec.c` 의 범위를 612–664 행으로 적었습니다. 열어 보니 594–662 행이어서 고쳤습니다(codex 회신 전).
2. 초안의 자체 시험 목록은 '다섯' 이라 적었지만 열거한 것은 여섯이었습니다.
3. 초안은 지역 HI22/LO10 25 의 대상을 '`__data` 23·`__text` 일부' 라고 적었습니다. `_relocs.out` 의 23 은 지역 재배치 전체의 대상 수였는데 그렇게 읽은 것입니다. python 으로 다시 세니 지역 HI22/LO10 25 의 대상은 `__data` 23·`__text` 2 이고, VANILLA 8 과 호출 5 는 대상이 `__text` 입니다(`_relocs2.out`). 그렇게 고쳤습니다.
4. 초안의 음성 시험은 텍스트만 건드렸습니다. `__data` 끝 바이트와 재배치 짜임 손상 시험이 없었습니다(아래 채택).

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| `unixproc` 은 비트 31 부호 검사, `dynlinker` 는 `0x40000000` | otool 10414–10419 행(`cmp %o1,0`·`bge`·`sethi 0x40000000`·`btst`)을 열어 봄 | ✅ |
| `0x1b`/`0x17`, SP 에 더하기 전 `ap - 0x40`, dyld 쪽에서만 `ap += 4`, `ucp = ap + na*4 + 12` | otool 10422–10446 행(0xf000c0d4–0xf000c134)을 열어 봄 | ✅ |
| `user_stack` 읽기는 지연 자리라 `unixproc` 거짓일 때도 돈다 | otool 10416 행 `ld [%o0+0x84],%l2` 가 `bge`(취소 비트 없음) 뒤 | ✅ 사실에 적음 |
| PC/nPC 는 `u_ar0` +4/+8 에 `entry_point`·`entry_point + 4`, 따로 된 dyld 묶음 없음 | otool 0xf000c1c4–0xf000c1e8(10482–10491 행)을 열어 봄. codex 가 든 10479 행은 0xf000c1b8 이고 저장 묶음은 10482–10491 행 | ⚖️ 사실은 맞고 줄 번호가 3 줄 어긋남 |
| `nc`=`%l3`, `na`=`%l5`, `ne`=`%i2`, `mach_header`=`[%fp-0xa8]`, `entry_point`=`[%fp-0xa4]` | `_side_execve.out` 277 행(295 `clr %l3`)·542(447 `sub %l5,%i2`)·589(480 `ld [%fp+0xffffff58]`)·593(482 `ld [%fp+0xffffff5c]`)을 열어 봄. codex 가 든 275 행은 `clr %l5`(293 행 `na = 0`)였음 | ✅ 사실에 적음 |
| `nc` 는 `register nc;`(암묵 `int`), `na/ne/ucp/ap` 는 `int` | 07 `kern_exec.c` 119·122 행을 열어 봄 | ✅ |
| 두 팔이 `{` 를 열고 공통이 닫는 짜임이 맞고, 746 줄 | 구현의 `edit` 이 줄 수·되돌림을 단정하고 합성 시험이 확인함 | ✅(구현에서 확인) |
| `asm_linkage.h` 포함은 문제없음, `#endif GPROF` 꼴은 `reg.h` 에도 있음 | 스테이지 머리의 지시 줄을 모두 봄(`reg.h:42` `#endif KERNEL`), 21 매크로 이름이 07 `kern_exec.c` 에 없음(python) | ⚖️ 07 글과는 충돌이 없음. 그 뒤 머리와의 충돌은 stderr 관문·바이트 비교로 확인 |
| `_load_return_to_errno` 원본 오프셋 3,624, stderr 0 B | otool 10784 행 `save` 0xf000c670, `_facts1.out` 29 행 `err 0`, §887.1 python | ✅ |
| `__data` 마지막 1 B(오프셋 476) 변조 시험 추가 | `verify885.py` 197 행(부분 낱말 비교)과 280 행(텍스트만 변조)을 열어 봄 | ✅ 채택(시험 7) |
| HI22/LO10 PAIR 누락·고아 PAIR·같은 자리 primary 중복 거부 시험 추가 | `verify885.py` 186·187·190 행에 검사는 있고 음성 시험은 없음 | ✅ 채택(시험 8·9) |
| '자체 시험 다섯' 은 여섯, 외부 더할 값 버림은 `_active_u +4` 가 사라져 실패하는지 확인 | 초안 49 행을 셈, `_relocs.out` 1 행 | ✅ 내 오류 2, 채택 |
| 실제 컴파일은 하지 않음 | — | ⏭️ 판단 근거로 쓰지 않음 |

### 887.6 결과(2026-11-16; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-kexec-20261116.json`)
내 오류(먼저):
1. 합성 시험 둘의 기대가 내 잘못으로 처음에 틀렸습니다. 하나는 배열 이후 줄 수 식(+3−1 이 아니라 +1), 하나는 줄 대응표 범위(끝 빈 조각 724 를 빠뜨림)였습니다. 도구 쪽은 고치지 않았습니다.
2. 독립 검증기를 `verify885.py` 에서 조각으로 옮길 때 머리 71 줄을 잘라 왔습니다. 그 안에 `vm_kern` 전용 첫 검사가 딸려 와 처음 실행에서 FAIL 이 났습니다. 지웠습니다.
3. 검증기의 재배치 수 검사에 대조 객체의 수(외부 LO10 38)를 못박았습니다. 계획은 "기대 수는 탐침 객체에서 따로 셈" 이었습니다. 탐침은 외부 LO10 이 39 이고(HI22 25 는 같음), 더할 값 4 를 지닌 `_active_u` LO10 낱말은 13 입니다. 탐침에서 센 수로 고쳤습니다. 그 사이에 "nPC 저장이 `_active_u` 를 한 번 더 읽는다" 라는 까닭을 적었다가, 확인하지 않은 것이라 지웠습니다.

- **구현**: 새 도구 `10_tools/reconstruction/m5_sparc_kexec.py`(`edit`·`unedit`·`symbol_gate`·`stage`·`cmd`·`compare`; `strip_arms`·`obj_symbols`·`manifest_entry` 는 `m5_sparc_vmkern.py` 에서 씀)와 합성 시험 `test_m5_sparc_kexec.py`(4/4)를 두었습니다. 스테이지는 `m5p887-stage`(746 줄)입니다. run `m5p887-sparc-1`(`scratch/p887/run887.sh`)의 지문은 앞뒤가 같고 §886 과도 같습니다. 상태 `00 0`, stderr 0 B 로 대조와 같습니다.
- **판정**: 지지됩니다(`supported` true). 사유 없는 OBJECT_MATCH 입니다.
  - `__text` 3,752 B 가 0xf000b848, `__data` 477 B 가 0xf010ae78 에 놓입니다.
  - 함수 여섯의 크기가 원본 차례와 같습니다(`_execve` 2,852 B).
  - 지역 `_load_return_to_errno` 는 3,624(원본 `save` 자리; 대조 3,568), `_other_init.88` 은 자료 392 입니다.
  - 기호 관문(텍스트 외부 5·자료 외부 3·COMMON 14·미정의 38)이 대조와 같습니다.
- **재현과 검증**:
  - `compare` 를 두 번 돌린 기록이 바이트까지 같습니다.
  - 독립 검증 `scratch/p887/verify887.py`(프로젝트 도구를 들이지 않음) 11 항목이 모두 통과했습니다.
    - 07·m68k 덮어쓰기 불변.
    - 스테이지 글 직접 구성(검증기 안에 따로 적은 글, 떼면 07), SDK 머리의 `WINDOWSIZE`·`SA()` 글.
    - 명령·stderr·지문.
    - 엄격한 재배치 판독으로 두 절 전체가 원본과 같음.
    - 외부 텍스트 기호 5 = 원본, 원본 `save` 낱말 자리 = 외부 다섯 + 3,624.
    - 탐침에서 센 재배치 수.
    - 자체 시험 아홉: 외부 더할 값을 버리면 `_active_u` +4 LO10 낱말 13 이 정확히 실패, `__data` 대상 지역 LO10, 외부 대상 이동, 낱말 바꿈, 어긋난·절 끝 가짜 재배치, `__data` 마지막 바이트, PAIR 뺌·떠도는 PAIR, 같은 자리 primary 둘.
  - 합성 시험 `test_m5_sparc_vmkern.py` 6/6 도 그대로 통과합니다(저장소 뿌리에서 실행).
- **해석과 한계**: SPARC 183.34 의 `execve` 는 사용자 스택을 SPARC 꼴로 꾸립니다.
  - 인자 영역을 8 바이트로 맞추고, SP 를 창 저장 영역 64 B 아래에 둡니다.
  - dyld 낱말을 `unixproc` 묶음 안에서 쓰고, PC·nPC 를 둘 다 씁니다.
  - 원본 바이트로 쓴 글(D024)이므로 표기(`SA`·`WINDOWSIZE` 를 썼는지, 문장 차례)는 증명되지 않습니다.
  - 반영 꼴은 사용자 결정이고, 집계는 그대로입니다(181/25/2, 남은 13).

## 888. M5-SPARC-71 — D220: `kern_exec.c` 의 SPARC 꼴(§887 `e01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-16; 실기는 컴파일만)

### 888.1 사실(python·열람; `scratch/p888/facts.py`, 출력 `_facts.out`)
- **D220**(사용자 확정): `07_kernel/v183.34/sparc/src/bsd/kern/kern_exec.c` = 07 본 파일 + 23 줄(746 줄; 표지 `plan 888 (SPARC)` 8 줄; `#if sparc` 팔 셋 — SDK `architecture/sparc/asm_linkage.h` 들임, `unixproc` 묶음, PC·nPC). 공통·m68k 덮어쓰기는 만들지 않고, 07 본 트리는 바꾸지 않습니다. 선례는 §880(`xdr_mbuf`, D216: 07 본 파일에서 직접 만드는 SPARC 덮어쓰기)입니다.
- **07 본 파일** `07_kernel/src/bsd/kern/kern_exec.c`(723 줄, SHA `ce184603…`, git 에서 바뀌지 않음). PROVENANCE 661 행 `nextmach`(NeXTMach `f6bdb9c3…` `mk-108.1/bsd/kern_exec.c`, 고지는 파일 안, 편집·작성 줄 계획 210·291·D024). 덮어쓰기는 앞 34 줄(머리 고지 포함)을 그대로 지닙니다.
- **m68k 덮어쓰기**(계획 444·445, PROVENANCE 1075 행)는 따로 있고 이번에 바꾸지 않습니다. SPARC 는 m68k 덮어쓰기를 받지 않습니다.
- **§887 탐침**: 스테이지 `m5p887-stage` 의 파일(746 줄, SHA `6f077a8f…`)에는 `plan 887 (SPARC)` 가 여덟 줄에 있습니다. 객체 `P887__L2_208__kern_exec.o` 는 사유 없는 OBJECT_MATCH 입니다(`__text` 0xf000b848 3,752 B, `__data` 0xf010ae78 477 B).
- **SPARC 덮어쓰기 트리** `src/bsd/kern/` 에는 `init_main.c`·`kern_clock.c`·`kern_proc.c`·`kern_uname.c`·`vfs_dnlc.c` 가 있고 `kern_exec.c` 는 없습니다. 공통에도 없습니다. `SPARC_C` 는 스물둘, 마지막 계획은 886(관문 43, 모두 통과). `m3p886-stage` 의 파일은 07 본 파일과 같습니다.
- **집계 기준**(python): `changes_888()` = `changes_886()`(열넷) + §886 기록의 `changed`(`vm_kern`), 모두 열다섯입니다. CBI 집합은 `cbi_884` 그대로입니다. 적용하면 181/25/2/13, 이번 객체를 OBJECT_MATCH 로 바꾸면 182/25/2/12 입니다.
- **링크**: 새 기호가 없습니다(§887 기호 관문: 미정의 38 이 대조와 같음).
- **컴파일 줄**: `m3p815-cc.cmd:437`.
- 기록 줄 수: PROVENANCE 1319, MODIFICATIONS 854, `v183.34/README.md` 60, DECISIONS 224(D220 기록함). LOCK 없음, `m3p888-*` 없음.

### 888.2 방법(§880 짜임)
1. **07 파일**: `kexec_build(main, n)`(`stage_sparc.py` 안의 자체 구현)이 SHA 로 고정한 07 본 파일에서 만듭니다.
   - 표지 글은 §887 과 같고 번호만 다릅니다. 반영 글은 `kexec_build(07, 888)`(746 줄)입니다.
   - 단정: 07 SHA, 앵커(34·442–448·474–482 행 글, 각 한 번, 줄 수, `sparc`·`m68k`·`plan 88` 글자 없음), 표지 줄 자리 여덟(35·37·446·459·465·493·496·505 행), 떼면 07, 반영 글 SHA `3cb6e5d8…`(python), `kexec_build(07, 887)` = 고정된 §887 스테이지 파일.
   - 차이 `06_reconstruction/evidence/sparc-kern_exec.diff`(`diff -u`, 07 본 파일 대비).
   - `PROVENANCE.tsv` 1 행(1319 → 1320; 일곱 칸; §880 `xdr_mbuf` 행의 꼴 `nextmach+derived`, NeXTMach URL·커밋, 07 본 파일 경유 SHA, D013·D024·D220, `mk-108.1/bsd/kern_exec.c:84 (execve)`, 고지는 파일 안·SPARC 스택 줄은 작성(D024)·`SA`/`WINDOWSIZE` 는 SDK 머리에서 들이기만 함, 편집 설명·근거·차이 파일·덮어쓰기 SHA, §887·§888 기록).
   - `MODIFICATIONS.md` 1 행(854 → 855). `v183.34/README.md` 46 행에 문장 하나(60 줄 그대로). HANDOFF·STATUS·표준·메모리.
2. **`stage_sparc.py --plan 888`**: `SPARC_C` 에 `'src/bsd/kern/kern_exec.c': 888`, `STAGE_886`, `KX_*`(07 SHA 고정, 표지 자리 여덟), `kexec_build`·`kexec_restore`·`kexec_number_back`(표지 자리·바꿈 수 단정, `plan 887` 글자 없음)·`precheck_888`(비교 `m3p886-stage`, 다른 파일 하나, build·번호 되돌림 = 고정 탐침, 출처). 관문 43 + `sparc886` = 44. 선택 두 곳, 허용 목록, 머리 설명. 스테이지 `m3p888-stage`.
3. **run** `m3p888-cc`: `m3p815-cc.cmd:437` 에서 `-o` 만 `stage/V888__L2_208__kern_exec.o`. 지문은 앞뒤를 뜨고 §887 과 같아야 합니다.
4. **판정**(미리 정함; `m5_sparc_kexec.py` 에 `adopt-cmd`·`adopt-compare`·`changes_888`):
   - run 무결성, 종료 0, stderr 0 B(§887 run·대조와 같음), `tools.actual` 이 §887 run·`m3p832-cc` 와 같음.
   - 새 객체가 §887 객체와 파일째 같음. L1 사유 없는 OBJECT_MATCH, 배치 0xf000b848·0xf010ae78.
   - 매니페스트(계획 888, 사전 검사 3, 출처, `replaced` 에 한 번), 관문 44(§886 이름 + `sparc886`), PROVENANCE·MODIFICATIONS.
   - 재집계: 181/25/2/13 → 182/25/2/12(CBI 집합은 `cbi_884` 그대로).
   - 기록 `09_validation/reconstruction/m5-sparc-kexec-adopt-20261116.json`(소비 기록 SHA·도구 SHA·한계; 두 번 돌려 같아야 함).
   - 합성 시험(`test_stage_sparc.py`·`test_m5_sparc_kexec.py` 에 더함): `kexec_restore`(누락·중복·표지 줄 각각 변조, 묶음 옮김, 표지 없는 줄 변조, 추가 표지, 탐침 꼴, 표지 글 변경, build 앵커, 07 변경 거부), 번호 되돌림 = 고정 탐침, SPARC 팔 안 코드만 바꾼 글(`WINDOWSIZE` → `64`, nPC 줄) 거부(`kexec_restore` 는 build 결과 전체와 맞댐), 888 문턱(허용된 앞 계획 서른 전부에서 `skip`, 888 에서 `sparc_c`), `precheck_888` 음성 일곱(출처, 경로 집합, 다른 파일, build 아님, 탐침 꼴, 고정 탐침 쪽만 바꿈(`KX_PROBE` 를 임시 사본으로), 덮어쓰기 표지 글 변경) — 사례마다 검사 직전에 스테이지 파일을 쓰고, 실패가 기대한 검사 항목에서 났는지 오류 글로 확인, `changes_888`(열다섯, 하나 빼면 다름, 중복 거부).
   - 회귀(출력은 `scratch/p888/`): §886 의 서른아홉 + §886 `adopt-compare` + §887 `compare`, 모두 마흔하나가 종료 0 이고 `tools` 칸 말고 기록과 같아야 합니다.
   - 독립 검증 `scratch/p888/verify888.py`(프로젝트 도구를 들이지 않음): §887 검증기의 엄격한 재배치 판독·기호 검사·자체 시험 아홉을 이어받아 재배치 너비·pcrel 변조와 scattered 재배치 거부 시험 둘을 더하고(열하나), 덮어쓰기 직접 구성(고정 탐침과 번호만 다름, 떼면 07, 차이 파일 재생성, 고지 머리 = 07), 스테이지·명령·stderr·지문·매니페스트, 객체 = §887 객체, 자체 재집계(명시 변경 기록 스물넷 + 이번 기록 = 스물다섯; CBI 집합 = §825 21 + 넷), 관문 44, 기록 검사(DECISIONS D220), 가장 새 객체 목록(반영 run 스물넷, `kern_exec` = `m3p888-cc`), `verify886` 17/17 그대로, `verify887` 은 첫 항목('SPARC 덮어쓰기 없음' 전제)만 실패하고 나머지 10 통과.
   - 오래된 `verify811` 은 판정에 쓰지 않고 반영 앞뒤의 BAD 줄 수·검사 수와 늘어난 항목을 기록합니다(전체 출력을 남김). 반영 전은 검사 66·BAD 19(`scratch/p888/verify811_before.out`)이고, 반영 뒤 예측은 검사 67·BAD 20(새 파일의 'project text only')입니다.

### 888.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, 머리 변경, 이전 기록·run·스테이지 변경, 다른 남은 객체, m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 커밋

### 888.5 codex 검토와 재검증(작업 `kuq75mscs`, 2026-11-16)
내 오류(먼저):
1. §886 에서 `verify811` 의 출력을 끝 줄만 남기고(`scratch/p886/verify811_after.out` 1 줄), 끝 숫자를 BAD 수로 읽어 "BAD 65 → 66" 이라 적었습니다(§886.5 표·§886.6 결과·HANDOFF·메모리). `scratch/p811/verify811.py:109` 를 열어 보니 끝 숫자는 `len(ok)`(검사 수)입니다. 지금 전체 출력(`scratch/p888/verify811_before.out`)은 검사 66·BAD 19·OK 47 이고, `vm_kern.c` 의 'project text only' 가 BAD 가운데 하나입니다. 그래서 §886 의 바른 기록은 '검사 65 → 66, 늘어난 검사 하나가 BAD' 입니다. §886 반영 전의 BAD 수는 출력이 남지 않아 알 수 없습니다. HANDOFF·메모리는 고쳤고, §886 절의 글은 앞 기록이라 그대로 두고 여기에 바로잡습니다.
2. 초안의 '888 문턱(앞 계획 스물셋)' 은 §886 시험의 일부 목록을 따른 수였습니다. 허용된 앞 계획은 서른입니다(python, `stage_sparc.py` 의 허용 목록; 빠진 것 811·815·822·824·830·832·837).
3. 초안의 출처 칸 `mk-108.1/bsd/kern_exec.c (execve)` 에 줄 번호가 없었습니다(AGENTS.md 의 `path:line` 요구).

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 07 723 줄·SHA, 탐침 746 줄·`6f077a8f`, PROVENANCE 661·1075·1316·1319 행, 문서 줄 수, `changes_888` 15, 집계, 관문 44, 회귀 41, 명시 기록 24+1 | `_facts.out`(python)과 §888.1 작성 때 grep·`wc` 출력, `verify886.py` 341·325 행 목록 | ✅ |
| 번호만 바꾼 글의 SHA `3cb6e5d8…`, 표지 35·37·446·459·465·493·496·505 행, 앞 34 줄 = 07 | python 으로 `edit` 결과를 888 로 바꿔 셈(같은 값), 탐침 스테이지 파일 = `edit` 결과 | ✅ 계획에 적음 |
| 선택 두 곳·관문 사슬에 888 문턱을 앞에 붙이고 기본 `PLAN = 811` 유지 | `stage_sparc.py` 137·1099·1100·1789 행을 열어 봄 | ✅ |
| '앞 계획 스물셋' 은 일부, 허용 앞 계획은 서른 | python 으로 허용 목록 30, `test_stage_sparc.py:982` 목록 22 + 886 | ✅ 내 오류 2, 서른 전부 시험 |
| `overlay_kind` 는 등록 C 파일의 문턱을 C 금지보다 먼저 봄 | `stage_sparc.py` 1044–1048 행을 열어 봄 | ✅ |
| `verify886` 17/17 유지, `verify887` 은 첫 항목만 실패 | `verify886.py` 373–386 행(앞 기록 접두사 검사)·325 행(run 명시 목록), `verify887.py` 첫 검사를 읽음. 지금 둘 다 전체 통과(17/17·11/11) | ✅ 반영 뒤 실행으로 확인 |
| `verify811` 끝 숫자는 `len(ok)`, 지금 BAD 19/66, 반영 뒤 예측 BAD 20/67 | `verify811.py:55`·`:109` 를 열고 전체 출력의 BAD 줄을 셈(19) | ✅ 내 오류 1 |
| 출처 칸에 `path:line` | NeXTMach `mk-108.1/bsd/kern_exec.c` 84 행이 `execve()`(python) | ✅ 내 오류 3, `:84` 를 적음 |
| §886 음성 시험은 `ent()` 가 곧바로 파일을 써서, 검사 때 디스크에는 마지막 사례(탐침 꼴)만 남음 | `test_stage_sparc.py` 997–1015 행을 열어 봄: `put` 이 `ent` 호출 때 쓰고 `bads` 를 다 만든 뒤 검사 | ✅ 이번 시험은 사례마다 검사 직전에 쓰고 실패 항목을 확인. §880–§886 시험의 같은 약점은 이번 범위 밖이라 그대로 두고 적어 둠 |
| SPARC 팔 안 코드만 바꾸면 팔을 떼는 되돌림은 07 을 돌려줌, 전체 비교를 시험해야 함 | `test_m5_sparc_kexec.py` 의 `changed` 사례(`unedit` 이 07 을 돌려줌) | ✅ 채택 |
| `precheck_888` 에 고정 탐침 쪽만 바꾼 사례 | `precheck_886`(`stage_sparc.py` 1678–1681 행)은 build 비교와 탐침 비교가 따로이고, 표지 글 바꿈은 build 쪽에서 먼저 실패함 | ✅ 채택(`KX_PROBE` 를 임시 사본으로) |
| 재배치 너비·pcrel 변조, scattered 거부 시험 | `verify887.py` 엄격 판독의 해당 `assert` 는 있고 자체 시험 목록에는 없음 | ✅ 채택(시험 10·11) |
| `verify886` 15/15·`verify887` 10/10 부분 검사, `verify811` 실행 | codex 실행 출력이 남지 않음 | ⏭️ 판단 근거로 쓰지 않음(내 전체 실행 결과를 씀) |

### 888.6 결과(2026-11-16; 실기는 컴파일만; 07 본 트리 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-kexec-adopt-20261116.json`)
내 오류(먼저):
1. `kexec_build` 에서 `hashlib` 를 들이지 않아 첫 실행이 `NameError` 로 멈췄습니다. §886 과 같은 실수입니다. `vmkern_build` 처럼 함수 안에서 들이도록 고쳤습니다.
2. 합성 시험 둘의 기대가 내 잘못으로 처음에 틀렸습니다.
   - `vk_strip` 은 글이 아니라 줄 목록을 돌려줍니다.
   - 팔 안 줄을 바꾼 덮어쓰기는 고정 탐침과도 달라, 사전 검사 두 항목이 함께 실패합니다.
   - 시험 쪽만 고쳤고 도구는 고치지 않았습니다.
3. (§888.5 에 적은 §886 의 `verify811` 해석 오류는 여기서도 바른 수로 기록합니다.)

- **07 파일**:
  - `07_kernel/v183.34/sparc/src/bsd/kern/kern_exec.c`: 746 줄, SHA `3cb6e5d8…`, 표지 `plan 888 (SPARC)` 8 줄(35·37·446·459·465·493·496·505 행). `kexec_build(07, 888)` 로 만들었습니다.
  - 차이 `06_reconstruction/evidence/sparc-kern_exec.diff`(58 줄; 더한 줄 23, 뺀 줄 0)는 xdr_mbuf 차이와 같은 방법(`diff -u --label`)으로 만들었습니다.
  - PROVENANCE 1319 → 1320(`nextmach+derived`, `mk-108.1/bsd/kern_exec.c:84 (execve)`), MODIFICATIONS 854 → 855, `v183.34/README.md` 46 행에 문장 하나(60 줄 그대로)입니다.
- **스테이징**: `stage_sparc.py --plan 888` 에 다음을 두었습니다.
  - `SPARC_C` 스물셋, `STAGE_886`·`KX_*`, `kexec_build`·`kexec_restore`·`kexec_number_back`·`precheck_888`.
  - 선택 두 곳·관문 사슬·허용 목록·머리 설명.
  - 스테이지 `m3p888-stage`: 891 파일, 사전 검사 3/3. 관문은 44 개 모두 참이고, §886 이름에 `sparc886` 하나를 더한 것입니다.
- **run** `m3p888-cc`(`scratch/p888/run888.sh`):
  - 지문은 앞뒤가 같고 §887 과 같습니다. 상태 `00 0`, stderr 0 B 입니다.
  - 새 객체는 §887 탐침 객체와 파일째 같습니다.
  - 사유 없는 OBJECT_MATCH 이고, 배치는 0xf000b848·0xf010ae78 입니다.
- **판정**: `adopt-compare` 의 `expected` 가 참이고, 두 번 돌린 기록이 바이트까지 같습니다. 재집계는 181/25/2/13 → **182/25/2/12** 입니다(CBI 집합은 `cbi_884` 그대로).
- **시험**:
  - 합성 시험은 `test_stage_sparc.py` 38/38, `test_m5_sparc_kexec.py` 5/5, `test_m5_sparc_vmkern.py` 6/6 입니다.
  - 사전 검사 음성 시험은 사례마다 검사 직전에 파일을 썼고, 실패가 기대한 항목에서 났는지 확인했습니다.
    - 출처 사례는 출처 항목만 실패했습니다.
    - 고정 탐침 쪽만 바꾼 사례는 탐침 항목만 실패했습니다.
  - 문턱은 허용된 앞 계획 서른 전부에서 `skip` 입니다.
- **회귀**(`scratch/p888/regress.py`): 마흔하나(§886 의 서른아홉 + §886 `adopt-compare` + §887 `compare`)가 모두 종료 0 이고, 각각 저장된 기록 하나와 `tools` 칸 말고 같습니다.
- **독립 검증** `scratch/p888/verify888.py`(프로젝트 도구를 들이지 않음): 19 항목이 모두 통과했습니다.
  - 덮어쓰기: 검증기 안에서 직접 구성한 글과 같고, 고정 탐침과는 표지 여덟 줄의 번호만 다릅니다. 차이 파일 재생성이 같고, 고지 머리 34 줄이 07 과 같습니다.
  - 스테이지·명령·stderr·지문·매니페스트.
  - 엄격한 재배치 판독으로 두 절 전체가 원본과 같습니다. 기호와 재배치 수도 확인했습니다.
  - 자체 시험 열하나(§887 의 아홉 + 재배치 너비·pcrel 변조, scattered 재배치 거부).
  - 가장 새 객체 목록(반영 run 스물넷, `kern_exec` = `m3p888-cc`).
  - 자체 재집계(명시 변경 기록 스물넷 + 이번 기록), 관문 44, PROVENANCE·MODIFICATIONS·DECISIONS(D220).
  - `verify886` 은 17/17 그대로 통과합니다. `verify887` 은 계획대로 첫 항목('SPARC 덮어쓰기 없음' 전제)만 실패하고 나머지 10 은 통과합니다.
- **오래된 `verify811`**(판정에 쓰지 않음, 전체 출력 `scratch/p888/verify811_before.out`·`_after.out`):
  - 검사 66 → 67, BAD 19 → 20, OK 47 그대로입니다(python).
  - 새 BAD 줄은 새 `kern_exec.c` 의 'project text only' 하나입니다.
  - 그 밖에 두 BAD 줄은 수만 바뀌었습니다: 덮어쓰기 파일 수 40 → 41, PROVENANCE 더한 줄 55 → 56.
- **한계**: SPARC 사용자 스택 글은 원본 바이트로 쓴 것이라(D024) 표기(`SA`·`WINDOWSIZE` 사용, 문장 차례)는 증명되지 않습니다. m68k·x86 은 컴파일하지 않았고, 그 스테이지가 바뀌지 않았음은 관문으로 보였습니다.

## 889. M5-SPARC-72 — `ip_output` 의 SPARC 꼴: 단편화 고리 머리를 m68k 계획 459 꼴(`off = hlen;` / `for (off += len; …)`, D077)로 둔 탐침(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만)

### 889.1 사실(python·열람; `scratch/p889/facts1.py`·`_facts1.out`·`_sizes_ip_output.out`·`_sizes_kern_exit.out`·`_align_ipout.out`·`_side_ipout.out`·`_relocs2.out`)
- **고른 까닭**: 남은 12 가운데 m68k 덮어쓰기를 지닌 것은 `ip_output`·`kern_exit` 둘입니다. `kern_exit` 은 함수 아홉의 크기가 모두 원본과 같고, 다른 것은 `waitpgrp` 의 바이트뿐입니다(§842–§844 에서 풀지 못함). `ip_output` 은 함수 아홉 가운데 `_ip_output` 하나만 다릅니다(원본 1,948 B, 객체 1,920 B, +28 B = 7 낱말; 나머지 여덟은 크기가 같음, python).
- **소스**: SPARC 는 07 본 파일 `07_kernel/src/bsd/netinet/ip_output.c` 를 컴파일합니다(1,034 줄, SHA `6d81e977…`; PROVENANCE 1025 행 `nextmach`). 공통·SPARC 덮어쓰기는 없고, `m3p832-stage`·`m3p888-stage` 의 파일은 07 본 파일과 같습니다. `sparc`·`m68k`·`plan 88`·`plan 459` 글자는 없습니다.
  - 단편화 부분(293 행 `#if NeXT` – 374 행 `#else NeXT`, 컴파일되는 쪽)은 x86 원본 바이트로 쓴 글입니다(계획 175·383, D024).
  - 323–324 행은 `\tmhlen = sizeof (struct ip);` / `\tfor (off = hlen + len; off < ip->ip_len; off += len) {` 입니다. 같은 두 줄이 384–385 행(`#else NeXT` 쪽, 컴파일 안 됨)에도 있습니다(두 줄 시작 [323, 384], 고리 머리 [324, 385], python).
- **m68k 덮어쓰기**(계획 459, 1,040 줄, SHA `e43901ab…`, git 에서 바뀌지 않음; PROVENANCE 1089 행): 07 323–324 행을 `#if m68k` 팔 `\toff = hlen;` / `\tmhlen = sizeof (struct ip);` / `\tfor (off += len; off < ip->ip_len; off += len) {` 의 `#else` 쪽에 둡니다(표지 `plan 459 (m68k)` 3 줄; 323·327·330 행).
  - m68k 원본에서는 네 꼴이 모두 OBJECT_MATCH 였고, 그 넷이 이 고리 머리를 공통으로 지녔습니다. 사용자는 KL 을 골랐습니다(D077: 계획 175 의 MULTICAST 꼴은 그대로, 이 고리 머리만).
- **원본과 객체의 차이**(`_side_ipout.out`·`_align_ipout.out`; 정렬은 설명용이며 대응의 증명이 아님): 원본에서 관측한 것은 다음과 같습니다.
  - 넷째 인자 `flags` 를 들어오자마자 스택 `[%fp-0x4c]` 에 두고, 쓸 때마다 `ld [%fp-0x4c],%o5` 로 다시 읽습니다(정적 명령 자리로 저장 1·읽기 7, 마지막 읽기는 `bne` 의 지연 자리, python; 원본 `_ip_output` 487 명령, 객체 480). 객체는 `%i5` 에 둡니다.
  - 프레임이 8 B 큽니다(`save %sp,-0xb0`; 객체 −0xa8).
  - 남은 `%i5` 에 단편화 고리 앞에서 `mov 0xa,%i5`(고리 불변 상수 10)를 두고, 고리 안 체크섬 저장을 `stb [%l0+%i5]`·`add %l0,%i5,%o2` 로 합니다. 객체는 `add 0xa,%l1,%o3` 입니다.
  - 고리 변수 `off` 는 원본 `%i4`, 객체 `%l0` 입니다.
  - 곧 관측한 차이는 `flags` 의 스택 보관·다시 읽기, 상수 10 의 고리 밖 보관, 주소 계산, 레지스터 배정·명령 배치의 차이입니다. 고리 머리의 소스 꼴이 이 차이에 영향을 주었을 가능성을 시험합니다(m68k 에서 같은 꼴이 단편화 쪽 배정을 바꾼 선례, §459.6; SPARC 에서 pseudo·수명이 바뀐다는 것은 추측).
- **지금 SPARC 객체** `V815__`·`V832__L2_314__ip_output.o`(같은 SHA `3dd2b3ca…`): `__text` 5,044 B·`__data` 13 B, 지역 기호 없음, 외부 텍스트 9·COMMON 18·미정의 29. L1 `NOT_MATCH`(`__TEXT,__text`·`__DATA,__data` unverified; 텍스트 자리가 정해지지 않아 자료도 미검증).
- **원본** `sparc-095` [0xf0033480, 0xf0034850) = 5,072 B. 함수 아홉이 모두 기호를 지니고, `save` 자리와 같습니다.
- **컴파일 줄**: `m3p815-cc.cmd:467`(`-c`; 468 행 `-M`). 대조 `m3p832-cc/run.sh:412` 의 로그 `392.err` 는 0 B.
- **집계**: 182/25/2, 남은 12. LOCK 은 없습니다.

### 889.2 방법(새 작은 도구 `10_tools/reconstruction/m5_sparc_ipout.py`; 07 변경 없음)
1. **변형**(실행 전 고정, 하나): `g01`(1,040 줄).
   - 07 323–324 행을 `#if\tsparc\t/* plan 889 (SPARC) begin: first fragment offset set before the loop, the m68k plan 459 form (D077) */` / m68k 팔 세 줄 / `#else\t/* plan 889 (SPARC) end */` / 07 두 줄 / `#endif\t/* plan 889 (SPARC) */` 로 감쌉니다(m68k 덮어쓰기와 같은 자리, 같은 팔 글; 표지 글만 SPARC 로).
   - `edit(main, m68k)` 은 다음을 단정합니다.
     - m68k 덮어쓰기에서 `#if m68k` 팔과 표지를 떼면 07 본 파일입니다.
     - m68k 팔 세 줄이 SPARC 팔과 글자째 같습니다.
     - 입력 고정: 07 본 파일과 m68k 덮어쓰기의 전체 SHA, m68k 표지 줄 세 개의 원문, 팔 세 줄은 도구 안 상수(m68k 덮어쓰기 324–326 행과 글자째 같음을 단정; 같은 추출값끼리 맞대지 않음).
     - 앵커: 두 줄 시작이 [323, 384], 고리 머리가 [324, 385] 이고 바꾸는 것은 앞쪽(323–324 행)뿐, 줄 수, 끝 줄바꿈, 아키텍처·`plan 88` 글자 없음.
   - `unedit` 은 07 로 되돌리고, 편집은 줄 대응표를 냅니다.
2. **스테이지** `m5p889-stage` = `m3p888-stage` 사본 + `ip_output.c` 한 파일만.
3. **run** `m5p889-sparc-1`: `m3p815-cc.cmd:467` 에서 `-o` 만 `stage/P889__L2_314__ip_output.o`. 지문(`krsha256` 과 세 아키텍처의 `as`·`cc1obj`·`cpp`·`cpp-precomp`·`specs`)은 앞뒤를 뜨고 §888 의 지문과 같아야 합니다.
4. **판정**(미리 정함):
   - 관문: run 무결성, 종료 0, stderr 0 B(대조와 같음), `tools.actual` = `m3p832-cc`, 대조·이미지 SHA.
   - 기호 관문(대조와 이름으로): 텍스트 외부 9 이름·결합, 지역 없음, COMMON 18 이름·크기, 미정의 29 이름·결합이 같음, 절 둘, 중복 없음.
   - 지지: 사유 없는 OBJECT_MATCH(`__text` 5,072 B 가 0xf0033480, `__data` 13 B), 함수 아홉 크기가 원본 차례와 같음.
   - 지지 안 되면 아래 가까움 수치를 탐침과 대조에 대해 기록하고 다시 계획합니다.
   - **가까움 수치**(실행 전 고정; 대조 값도 같은 도구로 기록):
     - 주 수치 **D**: `_ip_output` 의 낱말열(객체는 `__text` 를 0xf0033480 에 두고 재배치를 풂: 외부 HI22/LO10·VANILLA 는 원본 기호 주소 + 더할 값, 지역 `__text` 는 0xf0033480 기준, 지역 `__data` 대상의 HI22/LO10 은 그 낱말 칸을 0 으로 가림; 원본은 이미지 낱말)을 다음처럼 낱말 단위 열쇠로 바꿉니다. 호출은 (`call`, 대상 기호 이름 — 객체는 재배치 기호 또는 객체 지역 함수 이름, 원본은 이미지 기호 이름, 없으면 `?`), 조건 분기는 (op2, cond, a; 대상 가림), 나머지는 풀린 32 비트 낱말 그대로입니다. 두 열쇠열을 `difflib.SequenceMatcher(autojunk=False)` 로 맞대어, 같지 않은 묶음의 원본 쪽·객체 쪽 낱말 수를 더합니다.
     - 동률 수치 **Lb**: 원본 함수 크기와의 차의 절댓값(대조 28 B).
     - 보조 관측(판정에 쓰지 않음): `save` 의 프레임 값, 원본 낱말 `ld [%fp-0x4c],%o5` 와 `mov 0xa,%i5` 가 그대로 나오는 수.
     - 한계: 지역 `__data` 가림은 객체 쪽만이라 그 낱말 수만큼 D 가 늘 수 있고, 모든 변형에서 같은 크기로 겹칩니다.
5. **m68k·x86 은 컴파일하지 않습니다.** 07 반영 꼴은 사용자 결정입니다.
6. **기록** `09_validation/reconstruction/m5-sparc-ipout-20261116.json`(두 번 돌려 같아야 함).
   - 합성 시험(`test_m5_sparc_ipout.py`):
     - 편집 자리·줄 수·표지·팔 글, `unedit`, 줄 대응표(둘레 줄, 그 뒤의 밀림, 384–385 행이 그대로 남음).
     - 거부: m68k 덮어쓰기의 팔 변조·표지 변조·팔 밖 변조(각각), 07 앵커 변조, 앞쪽 두 줄이 없는 글, 이미 편집한 글(재편집), 끝 줄바꿈 없음, 아키텍처 글자, 줄 더함.
     - 거부: 표지 글 변경·누락·떠도는 `#endif`. 팔 줄 변조는 `unedit` 이 07 을 돌려주므로 스테이지 글 전체 비교로 잡음.
     - 기호 관문 거부(텍스트 결합, 중복, 지역 생김, 외부 자료 기호 생김, COMMON 크기·결합, 미정의 더함·빠짐·결합, 다른 절·절 빠짐), `manifest_entry`(같은 경로가 둘이면 거부; 앞 도구의 것은 첫 항목만 봄).
     - 음성 사례는 사례마다 만든 뒤 바로 검사합니다.
   - 독립 검증 `scratch/p889/verify889.py`(프로젝트 도구를 들이지 않음):
     - 어느 결과든: 07·m68k 덮어쓰기 불변, 기록에 입력·스테이지·명령·도구 SHA, 스테이지 글 직접 구성(검증기 안에 따로 적은 글)과 스테이지 차이 하나, 명령·stderr·지문, 관문 결과가 기록과 같음.
     - 지지되지 않으면: 함수별 크기, D·Lb, 보조 관측을 독립 코드로 다시 재어 기록과 맞댑니다(대조 값도).
     - 지지되면: 엄격한 재배치 판독으로 두 절 전체가 원본과 같음, 외부 텍스트 기호 9 = 원본, 원본 `save` 자리 = 외부 아홉, 재배치 수(탐침 객체에서 셈).
     - 지지되면 자체 시험 열하나(§888 과 같은 종류). 외부 더할 값 버림은 탐침에 0 아닌 외부 HI22/LO10 더할 값이 있을 때만 씁니다. 없으면 '지역 HI22/LO10 더할 값을 버린 판독이 실패함' 시험으로 바꿉니다(낱말 바꿈 시험과 별개). `__data` 마지막 바이트 시험과 모든 재배치의 소비 검사는 그대로 둡니다.
     - 검증기·도구의 출력은 전체를 남깁니다.

### 889.3 하지 않는 것
- 07 변경, 공통·m68k 덮어쓰기 변경, 머리 변경, 다른 남은 객체(`kern_exit` 포함), m68k·x86 컴파일, 링크, 설치·부팅, 실기의 재시작·교체, 원본·참조 편집, 이전 기록·run 변경, 커밋

### 889.4 한계(미리 적음)
- 바이트가 같아도 원본 소스 표기는 증명되지 않습니다. 고리 머리 꼴은 m68k 에서도 바이트로 구별되지 않은 네 꼴의 공통 부분(D077)입니다. 레지스터 배정 차이는 작은 소스 차이로도 바뀌므로, 지지되지 않아도 이 꼴이 틀렸다는 증거는 아닙니다.

### 889.5 codex 검토와 재검증(작업 `kjprdc6an`, 2026-11-16)
내 오류(먼저):
1. 초안은 `flags` 를 "8 곳" 에서 다시 읽는다고 적었습니다. python 으로 세니 저장 1·읽기 7 이었습니다(codex 회신 전에 고침).
2. 초안은 차이를 "곧 레지스터 배정의 차이" 라고 단정했습니다. 정렬은 설명용이고(`m5_sparc_insn.py` 머리 설명), 관측한 것은 `flags` 의 스택 보관 등입니다. 원인은 시험할 가설로 낮췄습니다.
3. 초안은 "고리 머리가 07 에 두 번" 이라고만 적었습니다. 열어 보니 두 줄 앵커 전체가 두 번 나옵니다(시작 [323, 384]).
4. 초안은 지지되지 않을 때 쓸 가까움 수치를 정하지 않았습니다. m68k §459.1 처럼 실행 전에 정했습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 07 1,034 줄·`6d81e977`, m68k 1,040 줄·`e43901ab`·표지 323·327·330 행, 크기·기호 9/18/29, 컴파일 467·468 행, `run.sh:412`·`392.err` 0 B, 집계 182/25/2/12 | `_facts1.out`(python)·`_sizes_*.out`, 이번 python 출력(m68k 표지 자리) | ✅ |
| 두 줄 앵커가 [323, 384], 고리 머리가 [324, 385] | python 으로 07 에서 찾음 | ✅ 내 오류 3 |
| `flags` 저장 1·읽기 7 은 정적 자리 수이고, 마지막 읽기는 지연 자리 | otool 0xf0033bd4 `bne`·0xf0033bd8 `ld`(51696·51697 행)를 열어 봄. codex 가 든 51694 행은 0xf0033bcc 로 3 줄 어긋남 | ⚖️ 사실은 맞고 줄 번호가 틀림. 사실만 적음 |
| 프레임 −0xb0/−0xa8, `mov 0xa,%i5`, `off` `%i4`/`%l0` | otool 51227 행 `save %sp,0xffffff50`, `_side_ipout.out` 5·354·444 행 근방, python 으로 원본 `%i5` 줄 셋을 뽑음 | ✅ |
| "곧 레지스터 배정의 차이" 는 과한 단정, 정렬은 대응의 증명이 아님 | `m5_sparc_insn.py` 1–6 행 머리 설명("descriptive, not a proof of correspondence")을 열어 봄 | ✅ 내 오류 2 |
| m68k 459 꼴을 첫 후보로 삼을 근거가 충분, SPARC 에서 pseudo·수명이 바뀐다는 것은 추측 | 계획 459.6·459.8 을 열어 봄(L 이 단편화 쪽 배정을 원본과 같게, KL 은 OBJECT_MATCH) | ✅ 추측임을 계획에 적음 |
| GCC `global.c:414`·`:587`, `local-alloc.c:41` 이 배정 우선순위에 참조 수·수명을 씀 | 열지 않음. 판단의 근거로 쓰지 않음 | ⏭️ |
| 가까움 수치를 지금 고정하고, 레지스터 이름을 남기는 주 수치 D·동률 수치를 둘 것 | m68k §459.1(불일치 명령 수 먼저, 길이 다음)을 열어 봄. 기존 정렬은 바탕 명령으로만 맞대어 레지스터 차이를 가림(`m5_sparc_insn.py` `key_of`) | ✅ 내 오류 4. D 는 비트 수준으로 정의해, 도구와 검증기가 서로 다른 코드로 같은 수를 내게 함 |
| 팔 세 줄과 m68k 표지 원문을 따로 고정하고, 같은 추출값끼리 맞대지 말 것. 팔·표지·팔 밖 변조를 나눠 시험 | `m5_sparc_vmkern.py` 55–74 행 `strip_arms` 는 팔을 버리므로 팔 변조를 못 잡음 | ✅ 채택 |
| 기호 관문에서 빈 범주(외부 자료 기호, COMMON 결합, 다른 종류)도 시험 | `m5_sparc_kexec.py` `symbol_gate` 는 `data_ext`·`common`(결합 포함)·`other` 를 대조와 맞댐. 시험 사례만 없음 | ✅ 시험 사례를 더함 |
| `manifest_entry` 는 첫 항목을 돌려줘 중복을 놓침 | `m5_sparc_vmkern.py` 148–154 행을 열어 봄 | ✅ 이번 도구는 하나만 받음. 앞 도구는 이번 범위 밖이라 그대로 둠 |
| 백엔드 지문도 비교 | `run888.sh` 이 `krsha256` 과 세 아키텍처의 다섯 도구를 앞뒤로 뜨고 앞 계획 지문과 `cmp` | ✅ 계획에 명시 |
| 실패 경로도 D·관측을 독립 재계산, 기록에 입력·도구 SHA | 설계 | ✅ 채택 |
| 0 아닌 외부 더할 값이 없으면 '지역 더할 값 버림' 시험으로 | `_relocs2.out` 은 더할 값을 세지 않음. 탐침에서 셈 | ✅ 채택 |
| LOCK 은 없고 `LOCK.owner` 만 있음, 판정은 `LOCK` 경로 | `kr_run.py:287` 은 열지 않음. `ls 08_build/runs/LOCK` 이 없음을 확인 | ⚖️ 없음만 확인 |
#### 889.5.1 구현 중 고친 정의(탐침 컴파일 전, 2026-11-16)
- 내 오류: 계획의 D 는 호출 열쇠를 "대상 기호 이름" 하나로 정했습니다. 대조에 돌려 보니 원본은 한 주소에 이름이 둘인 기호(`_bzero`·`_blkclr`)를 정렬 첫 이름 `_blkclr` 로, 객체는 재배치 기호 `_bzero` 로 내어 같은 호출이 다르게 셈됐습니다. 그래서 호출 열쇠를 **대상 주소에 있는 이미지 기호 이름 전부의 정렬 묶음**으로 고쳤습니다. 객체 쪽은 재배치 기호(또는 객체 지역 함수 이름)를 이미지 주소로 바꿔 같은 묶음을 씁니다.
- 고친 뒤 대조의 호출 열쇠 묶음은 원본과 같습니다(25 개, python). 대조 값: **D 85**(고치기 전 87), **Lb 28**, 프레임 −168, `_ip_output` 안의 가린 지역 `__data` 낱말 0, 보조 관측(원본 낱말 `ld [%fp-0x4c],%o5`·`mov 0xa,%i5` 의 수) 0·0(원본 7·1).
- 탐침은 아직 컴파일하지 않았고, 이 정의로 탐침과 대조를 함께 셉니다.
- `m5_sparc_ipout.py` 의 `edit` 에서 결과에 `m68k` 글자가 없다고 단정한 것은 내 잘못입니다. 계획의 표지 글("the m68k plan 459 form")에 그 글자가 있으므로, 단정을 "`m68k` 글자는 첫 표지 줄에만" 으로 고쳤습니다.

### 889.6 결과(2026-11-16; 실기는 컴파일만; 07 불변, 커밋 안 함; 기록 `09_validation/reconstruction/m5-sparc-ipout-20261116.json`)
내 오류(먼저):
1. 가까움 수치의 호출 열쇠를 이름 하나로 정했다가, 대조에서 같은 호출이 다르게 셈되는 것을 보고 컴파일 전에 고쳤습니다(§889.5.1).
2. 도구의 `edit` 에 계획의 표지 글과 맞지 않는 단정을 넣었다가 고쳤습니다(§889.5.1).
3. 독립 검증기가 가린 지역 `__data` 낱말을 `__text` 전체에서 셌습니다. 도구와 기록은 `_ip_output` 안만 셉니다. 처음 실행에서 한 항목이 실패했고, 검증기를 함수 범위로 고쳤습니다(도구는 그대로).

- **구현**: 새 도구 `10_tools/reconstruction/m5_sparc_ipout.py`(`edit`·`unedit`·`symbol_gate`·`manifest_entry`(같은 경로 둘이면 거부)·`word_key`·`distance`·`closeness`·`stage`·`cmd`·`compare`)와 합성 시험 `test_m5_sparc_ipout.py`(5/5)를 두었습니다.
  - 스테이지는 `m5p889-stage`(1,040 줄)입니다.
  - run `m5p889-sparc-1`(`scratch/p889/run889.sh`)의 지문은 앞뒤가 같고 §888 과 같습니다. 상태 `00 0`, stderr 0 B 입니다.
- **판정**: 지지되지 않습니다(`supported` false; 관문은 모두 통과).
  - L1 은 `NOT_MATCH` 이고, 두 절 모두 unverified 입니다.
  - **탐침 객체는 STABS 밖에서 대조와 같습니다.** 절·바이트·재배치 항목·비 STABS 기호가 모두 같습니다.
  - 곧 SPARC 의 GCC 2.7 은 m68k 와 달리 고리 머리 L 꼴(`off = hlen;` / `for (off += len; …)`)을 07 꼴과 같은 코드로 냈습니다. m68k 에서 L 이 바꾼 배정(§459.6)은 SPARC 에서는 일어나지 않았습니다.
- **가까움**(미리 정한 수치, 대조도 같은 도구로):

| | D | Lb | 프레임 | 원본 낱말 `ld [%fp-0x4c],%o5` 수 | 원본 낱말 `mov 0xa,%i5` 수 |
|---|---|---|---|---|---|
| 원본 | 0 | 0 | −176 | 7 | 1 |
| 대조 | 85 | 28 | −168 | 0 | 0 |
| g01 | 85 | 28 | −168 | 0 | 0 |

- **재현과 검증**: `compare` 를 두 번 돌린 기록이 바이트까지 같습니다. 독립 검증 `scratch/p889/verify889.py`(프로젝트 도구를 들이지 않음) 9 항목이 모두 통과했습니다.
  - 07·m68k 덮어쓰기 불변.
  - 스테이지 글 직접 구성(팔 = m68k 덮어쓰기 324–326 행, `#else NeXT` 쪽 그대로).
  - 명령·stderr·지문.
  - 탐침 = 대조(STABS 밖).
  - 함수 크기(원본 `save` 낱말로 끊음).
  - D·Lb·프레임·보조 관측을 독립 코드로 다시 셈(호출 열쇠 25 개).
- **해석과 한계**: 이번 결과는 "L 꼴만으로는 SPARC 객체가 바뀌지 않는다" 는 것입니다. L 꼴이 원본 소스에 없다는 증거는 아닙니다(m68k 원본은 L 을 지님, D077). `flags` 를 스택에 두는 원본 배정의 원인은 아직 모릅니다. 07 은 바꾸지 않았고, 집계는 그대로입니다(182/25/2, 남은 12).
