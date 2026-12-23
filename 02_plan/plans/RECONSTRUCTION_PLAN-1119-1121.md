# 커널 소스 복원 작업계획 — 보관 §1119–1121

`02_plan/RECONSTRUCTION_PLAN.md` 의 §1119–1121(끝난 §1100–§1118 의 보관(§1119), m68k `snd_server.c` 의 출처 문장(§1120), 문서 검토와 `.gitignore`(§1121))을 절 번호·내용 그대로 옮긴 보관본입니다(2026-12-23, D026 방식, D423). 본문은 `---` 아래부터입니다.

---

## 1119. 끝난 §1100–§1118 의 보관과 현재 상태 글 고침 (D419 의 14 회차, 코딩 전 계획, 2026-12-23; 07·도구 불변, 실기 실행·관문 없음)

### 1119.1 왜
- §1100–§1118 의 19 절이 모두 끝났음. 그 가운데 사용자 결정이 남은 것은 PR #2(§1103) 하나이고, 앞의 보관 절(§1082·§1089)처럼 "보관 §1103" 으로 가리키면 됨.

### 1119.2 할 일(§1105 와 같은 방식, `scratch/p1105/archive1105.py` 의 꼴)
1. §1100–§1118 을 글 그대로 `plans/RECONSTRUCTION_PLAN-1100-1118.md` 로 옮기고, 색인에 19 줄을 더함. §790(총괄)과 §1119 는 본문에 둠.
2. 색인 머리 `(§11–789, §791–1099)` 를 `§791–1118` 로 고치고, 색인 설명 문단의 끝 문장을 새 보관본에 맞게 고침.
3. "현재 상태와 다음 일" 의 결정 목록에서 절 번호를 "보관 §…" 으로 고치고, 끝난 고지 일은 한 줄로 줄임.
4. `HANDOFF.md`(로컬)를 §1119 까지로 고침.

### 1119.3 판정(미리 정함)
- 옮긴 절의 바이트가 앞과 같음. 고친 곳을 되돌리면 옮기기 전 파일과 같음(python).
- 색인 줄 = 19, 고리가 실제 파일을 가리킴. 결정 번호가 사라지지 않음. 추적되는 도구 가운데 계획서를 여는 것이 없음.
- D246: 앞 회차의 `verify1118` 을 §1118 앞의 커밋(`cc86066bb~1`)으로 돌림. 예상 21/21. 계획서의 자기 절을 찾는 옛 검증기(`verify1113` 등)는 BAD 가 됨(보관본에 있음).

### 1119.4 codex 교차검토(코딩 전, 물음 3)와 판정
내가 틀린 것(먼저): §1108 에서 m68k `snd_server.c` 의 함수 셋이 Darwin 0.1 `driverkit-1/libDriver/Kernel/snd_server.m` 과 거의 같고 머리 주석의 "no text of it is included" 가 재기와 맞지 않음을 찾았는데, §1109 에서 `video.c` 만 고치고 `snd_server.c` 를 빠뜨렸음(07 `snd_server.c` 83–85 줄, PROVENANCE 행 그대로). 또 m68k `dword.h` 의 공용체 이름(§1109 "사용자 결정 감")을 현재 상태 글의 결정 목록에 넣지 않았음.

| codex 주장 | 내가 연 곳 | 판정 |
|---|---|---|
| `snd_server.c` 는 §1108 에서 찾고 §1109 에서 고치지 않음 | 계획 §1108(이 파일 1681 줄), §1109(1692 줄), 07 `snd_server.c` 83–85 줄 | 사실. 07 을 바꾸려면 관문 사본이 필요하므로 결정 목록에 넣고 사용자에게 물음 |
| §1100 의 "D030 을 다시 볼지" 가 상태 글에 없음 | 1400 줄 | 채택: 목록에 넣음 |
| §1103 의 확인하지 않은 둘(`conv.c`, `--plan 2001`) | 1510 줄 | 채택: PR #2 항목에 적음 |
| `HOWTOCOMPILE.md` 186·222 줄이 보관될 절을 계획서로 가리킴 | 두 줄; 이미 보관된 §787·§1097 도 같은 꼴이고, 계획서의 색인이 절마다 파일을 가리킴 | 바꾸지 않음 |
| 첫 문장이 바이트 일치와 부팅을 섞음, x86 부팅은 PIC 12 B 를 고친 판 | 상태 글의 첫 줄과 표 | 채택: 첫 문장을 나눔 |
| 고지 수(36·43·6)가 문장만 고친 파일을 섞어 셈 | §1109·§1111·§1113 결과 | 채택: 상태 글에서는 수를 빼고 보관 절을 가리킴 |

### 1119.5 결과(2026-12-23)
- §1100–§1118(707 줄)을 `plans/RECONSTRUCTION_PLAN-1100-1118.md` 로 옮김. 되돌려 붙이면 옮기기 전 파일과 같음(python). 색인 19 줄. 계획서 2,098 → 1,412 줄(이 절의 결과를 더하기 전).
- "현재 상태와 다음 일" 을 고침: 첫 문장을 바이트 일치와 부팅으로 나누고, 결정 목록을 일곱으로(`snd_server.c`, PR #2 의 확인하지 않은 둘, D030 주석, `dword.h` 를 더함).
- 계획서 본문에서 자기 절을 찾는 옛 검증기(`verify1106`–`verify1118` 가운데 그런 것)는 이제 그 줄이 BAD 가 됨(보관본에 있음).
- 다음: `snd_server.c` 의 문장과 `kd.c` 의 고지는 07 을 바꾸므로 관문 사본이 필요함 → 사용자에게 물음. 그 밖에 07 을 바꾸지 않고 할 일이 남았는지 보고, 없으면 멈추고 보고함.

## 1120. m68k `snd_server.c` 의 출처 문장을 D030 꼴로 (D419 의 15 회차, D421, 코딩 전 계획, 2026-12-23; 실기는 컴파일·링크만)

### 1120.1 고칠 것(주석과 두 문서뿐)
- 07 `src/machdep/m68k/snd_server.c` 81–85 줄: "(no text of it is included; the forms are nearly the same as that file's)" 를 "세 함수의 글이 Darwin 0.1 `driverkit-1/libDriver/Kernel/snd_server.m` 과 거의 같음(plan 1108, D030; 고지는 넣지 않음, D170)" 으로. 줄 수는 그대로 둠(다섯 줄).
  - 근거: m68k 함수 표(§1114·§1115, 자리로 이은 재기)에서 `snd_get_stream_formats` 0.877(`snd_server.m:513`), `snd_nx_encoding` 1.000(`:60`), `snd_set_stream_format` 0.881(`:73`).
- PROVENANCE `snd_server.c` 행: 판 칸의 "(D170: no text included)", 고지 칸의 "was a structure reference only, its text is not in the file" 를 같은 뜻으로 고치고, 경로 칸에 세 함수와 Darwin 줄을 더함(§1109 의 `video.c` 꼴). 출처 칸은 `nextmach+authored` 그대로(D030·D170: Darwin 고지 없음).
- PROVENANCE `video.c` 행(파일은 그대로): 경로 칸은 §1109 에서 "nearly the same as Darwin 0.1 … IOFramebuffer.m" 이라 고쳤는데 고지 칸 끝에 "no Darwin text" 가 남아 있음. 같은 뜻으로 고침. 이것도 §1109 에서 빠뜨린 것임.
- m68k `tty_pty.c`·`zs.c` 행의 "no Darwin text" 는 맞음: 자리로 이은 함수 표에서 Darwin 이 가장 가까운 함수가 없음(§1108 의 `tty_pty.c` 165 낱개는 이름으로 이은 옛 재기).
- MODIFICATIONS 새 행 1(`snd_server.c`).

### 1120.2 도구·빌드·판정(§1113·§1118 과 같은 절차)
- `pre1120.json`·`pre1120_tree.py`. `snd_server.c` 는 m68k 스테이지에만 들어감 → `precheck_1120` 은 SPARC 스테이지가 `m3p1118-base-stage` 와 한 줄도 다르지 않음을 봄(§1113 의 꼴). 관문 `sparc1118` 은 되돌린 나무에서. m68k `M4FILES[1120]`·`EXCEPTS[1120]`.
- 빌드: x86 `s6lu-*`·`s6p1120-ln1`, m68k `m7p1120-m68k-cc`·`-ln`, SPARC `m3p1120-cc`. **세 커널이 원본과 같아야 함.** 줄 수가 같으므로 §1118 의 객체와 견주면 `snd_server` 객체까지 같을 것으로 봄(실행 이름이 들어가는 객체는 예외).
- 관문(약 1.6 GB, 남은 디스크 9.4 GB)과 시험(72 = 71 + `stage1120`).
- 검증 `verify1120.py`. D246: 앞 회차의 검증기 `verify1119` 는 계획서와 git 상태를 보므로 BAD 가 나올 것(예: "git: only the expected files"). `verify1118 cc86066bb~1` 은 "no other 07 file changed", "17 rows changed", "9 rows added", "stage = today", "build guide names plan 1118" 이 BAD 가 될 것.
- 더함(1120.3 에서): `06_reconstruction/README.md` 47 줄은 받아들인 뒤 바뀐 m68k 장부 파일로 §1106 의 넷만 적음. python 으로 장부의 기록 54 개를 지금 07 과 견주니 11 파일이 다름: §1106 의 넷과 §1109 의 일곱(`bdiv.c`·`machine_clock.c`·`shutdown.c`·`trap.c`·`udivdi3.c`·`umoddi3.c`·`video.c`; git 기록 abb2f4f03). 여기에 §1109 의 일곱과 §1120 의 `snd_server.c` 를 더하고, 옛 증거 노트 `evidence/m68k-snd_server.md`·`evidence/m68k-video.md` 3 줄의 "No Darwin text" 는 그때의 기록이며 `notices-1109.md`·`notices-1120.md` 가 고친다고 적음. 옛 노트와 옛 MODIFICATIONS 행은 고치지 않음(옛 기록은 그대로, §1106 의 선례).
- 새 MODIFICATIONS 행에 2026-11-06 행의 "no text or notice carried" 를 이 행이 고친다고 적음.

### 1120.3 codex 교차검토(코딩 전)와 판정
내 잘못: §1118 때 사용자의 승인("네")을 결정 표에 적지 않았음 → D420 으로 적음. `video.c` 증거 노트 3 줄의 "No Darwin text" 는 §1109 에서도 빠뜨린 것임(codex 는 `snd_server` 쪽만 짚었고, 제가 같은 검사로 찾음).

| codex 주장 | 제가 연 곳 | 판정 |
|---|---|---|
| D421 은 D170 의 결과 문장만 바꾸고 결정(고지 없음)은 그대로임 | `DECISIONS.md` D030·D170·D421 줄 | 사실, 계획 그대로 |
| MODIFICATIONS 2026-11-06 행에 "no text or notice carried" | python: 769 번째 줄에서 그 문구를 찾음 | 채택: 새 행이 고친다고 적음(옛 행은 그대로) |
| 증거 노트 `m68k-snd_server.md` 3 줄에 "No Darwin text" | 그 파일 3 줄 | 일부 채택: 노트는 고치지 않고 README·새 노트에 적음. 같은 문구가 `m68k-video.md` 3 줄에도 있음(python) |
| 옛 diff 는 옛 주석을 담음 | 바꾸지 않을 기록 | 사실, 바꿀 것 없음 |
| `snd_audio.h` 17–20 줄은 머리의 상수 이름 이야기라 고칠 것 없음 | 그 줄들 | 사실, 바꿀 것 없음 |
| 그 밖에 Darwin 글을 부정하면서 Darwin 이 0.6 이상으로 가장 가까운 함수가 있는 행은 없음 | python: PROVENANCE 에서 Darwin 을 부정하는 행 5(`in_bootp.c`·`snd_server.c`·`video.c`·`zs.c`·m68k `tty_pty.c`)과 m68k·SPARC 함수 표를 이음 → 해당은 `snd_server.c`·`video.c` 뿐. 07 파일 머리는 `git grep` 으로 `snd_server.c:84` 하나 | 사실 |
| 두 스테이지에 m68k `snd_server.c` 가 없음 | python: x86 일곱과 SPARC 둘의 manifest | 사실 |
| `m4_m68k_status.py` 가 기록의 `source_sha256` 으로 글을 묶음 | 그 도구 181–186 줄(`assert sha(src) == r['source_sha256']`); 관문·시험 목록에 이 도구 없음 | 사실: 장부는 받아들인 때의 기록, README 에 적음(§1106 선례) |


### 1120.4 결과(2026-12-23)
- 07 `snd_server.c` 83–85 줄의 주석만 바꿈(줄 수·코드 토큰 같음). PROVENANCE 2 행(`snd_server.c`·`video.c`), MODIFICATIONS 새 행 1, `06_reconstruction/README.md` 47 줄.
- **세 커널 모두 원본과 바이트째 같음**(x86 `s6p1120-ln1`, m68k `m7p1120-m68k-ln`, SPARC `m3p1120-cc`). §1118 의 객체와 견주어 m68k 296 객체는 모두 같은 파일(`snd_server` 포함, 예상대로), 디버그 기록만 다른 객체가 SPARC 14 · x86 15(실행 이름), 그 밖에 다른 것은 0. 커널을 설치하거나 부팅하지 않음.
- 관문 117 모두 참(`sparc1118` 더함), 시험 72 모두 통과. 기록 `09_validation/reconstruction/m9-notices-1120-20261223.json`, 근거 노트 `06_reconstruction/evidence/notices-1120.md`. 빌드 안내(`HOWTOCOMPILE.md`)의 run 이름과 `--plan` 을 1120 으로.
- 내 잘못: 시험 스크립트를 §1118 것에서 베낄 때 앞 시험 수(24 → 25)를 고치지 않아 `stage` 시험이 처음 한 번 `AssertionError: 25` 로 멈춤. 수를 고쳐 다시 돌려 101 시험 통과.
- 검증: `verify1120` 22/22(제 검증기가 처음에 한글 문서를 latin1 로 읽어 빌드 안내 검사가 BAD 였음; utf-8 로 고쳐 통과). D246: `verify1119` 11/14 — BAD 는 "git: only the expected files", "the snd_server.c statement the status names is in 07 as said"(이번에 바꾼 문장 그 자체), "the copy before = HEAD plus … 1119 only"(§1119 를 커밋한 뒤라 HEAD 에 1119 가 있음); 뒤의 둘은 1120.2 에서 "등" 으로만 적고 이름을 대지 않았음. `verify1118 cc86066bb~1` 15/21 — 예상한 다섯에 더해 "changed rows keep the old text … as a prefix" 가 BAD(두 행의 칸을 다시 씀). 모두 이번 변경으로 설명됨.
- 디스크: 관문 뒤 6.7 GB.

### 1120.5 다음
- 사용자 지시(D422): 모든 문서를 검토해 틀리거나 지금 상태와 맞지 않는 곳을 고치고, 그 뒤 `.gitignore` 를 신중히 처리함 → §1121.

## 1121. 문서 검토와 `.gitignore` (D422, D419 의 16 회차, 코딩 전 계획, 2026-12-23; 07·도구·커널 불변)

### 1121.1 작업 목록(`scratch/p1121/tasks.md`)
0 §1120 마치기(끝남). 1 뿌리 문서(README·HOWTOUSE·HOWTOCOMPILE). 2 `02_plan` 문서. 3 폴더 README(01·03·04·05·06·07). 4 08·09·10. 5 11·12. 6 다시 검사와 커밋. 7 HANDOFF(로컬). 8 `.gitignore`.
고치지 않는 것: 날짜가 박힌 기록(06 증거 노트, 09 보고, `02_plan/plans/` 보관본, MODIFICATIONS 의 옛 행, STATUS 의 "이전 기록" 절), `AGENTS.md`(사용자 지시문; 낡은 곳이 있으면 물음).

### 1121.2 찾은 것과 고칠 것(문서 20, 스크립트 `scratch/p1121/docfix1121.py`, 바꿀 원문이 꼭 한 번 있어야 씀)
- 보관본으로 옮겨진 절을 `RECONSTRUCTION_PLAN.md` 의 절이라 적은 곳 10 줄(python 으로 찾음: HOWTOUSE 7, HOWTOCOMPILE 7·186·222, STATUS 7·24, 03 userland 3, GCC27 5·6·17) → 보관 파일 이름을 적거나 STATUS 머리에 "끝난 절은 `02_plan/plans/`" 안내.
- README: 출처 목록에 Net/2 가 없음(PROVENANCE 의 `net2` 행 11, LICENSE 에는 있음); 도구 줄이 `stage_headers.py` 만 적음.
- HOWTOCOMPILE: x86 의 마지막 전체 재빌드가 `s6p1081-ln1` 으로 적힘 → `s6p1120-ln1`.
- STATUS: PROVENANCE "레코드 1,047" → 1,480; 제목 "다른 아키텍처" 아래가 SPARC 완료와 공통 출처 고침인데 제목이 그것을 말하지 않음.
- ROADMAP: P0–P7 표에 지금 상태가 없음; "이번 실행에서는 구현하지 않았다" 가 낡음; 도구 경로 확정이 적히지 않음.
- EMULATION_PLATFORM_PLAN: "상태 (2026-09-30)" 와 "남은 일" 이 낡음(설치·대조 끝, 4·5 는 아직); "세 VM 은 qemu-NeXT-lab" 규칙에 SPARC 의 `qemu-sparcstep` 이 빠짐.
- MULTIARCH_STATIC_ANALYSIS·BINARY_ONLY_CONTRACT_ANALYSIS: 2026-09 의 분석 문서라는 안내가 없음(범위 밖 문장이 지금 복원과 어긋나 보임).
- GCC27_COMPATIBILITY: "전체 커널 컴파일·링크는 아직" 이 낡음, SPARC probe(§792) 줄이 없음.
- 06 README: 파일 13 개 설명 없음(l2 꼴 표 셋·기대 둘, struct_layouts 셋, source_choice, m68k M4 표 둘, 함수-소스 표 둘). 07 README: 산출물 자리 틀림. v183.34 README: SPARC 덮어쓰기의 지금 내용(160 파일)이 없음. 08 README: "빌드 명령 미확정". 09 README: `reconstruction/`·`runtime/` 설명 없음. 10 README: `reconstruction/`·`runtime/`·2026-09 감사 도구 설명 없음.
- 11 README: 추적하는 `scripts/build-qemu-sparcstep.sh` 와 로컬 `qemu-sparcstep/` 이 표에 없음. VM 구성 4 절·SPARC 멈춤 메모: 그 뒤 상태 없음. 12 README: 옮겨 간 `openstep-iso-remade/` 를 여기 있다고 설명.
- 확인만 하고 그대로 둠: FULL_ANALYSIS, RUNTIME_OBSERVATION_PLAN, SOURCES, 04·05 README, LICENSE, `report_001.png`(EMULATION_PLATFORM_PLAN 208 줄이 증거로 가리킴).
- 새 문장의 사실은 원문을 열어 맞춤: D048·D052(Net/2), D183, §792 기록의 gate 모두 참, `v183.34` 추적 파일 sparc 160·m68k 75·common 15, `sparc/` 하위 수, 도구 이름 10 개 존재, 감사 도구 124 개 중 113 개가 `multiarch-input-20260921` 에 씀, SS-20 준비 2026-10-24·부팅 2026-10-25(VM 구성 2a 절), 옮김 2026-10-16(로컬 MOVED 메모), 08 의 `runs/REGISTRY`·SDK 사본 두 자리·도구 해시 두 자리. 확인되지 않은 두 가지("2026-10-23 부터", "개발자 CD 까지")는 뺌.

### 1121.3 `.gitignore`(추적을 풀거나 지우지 않음)
- 지금: 추적 파일 가운데 무시 규칙에 걸리는 것 0(`git ls-files -i -c --exclude-standard`). 추적 밖으로 보이는 것은 `07_kernel/v183.34/sparc/src/bsd/sparc/reboot.h` 하나.
- G1: `reboot.h` 를 SDK 사본 절에 적음. D292 는 "`.gitignore` 의 SDK 사본 규칙대로 커밋하지 않음" 이라 정했으나 그 규칙(`/07_kernel/nextdev/` 등)이 이 경로를 덮지 않아 계속 추적 밖으로 보였음.
- G2: `.pytest_cache/` 를 적음. 지금은 pytest 가 만든 안쪽 `.gitignore`(`*`)에만 기대고 있음(뿌리와 `10_tools/reconstruction/`).
- 하지 않음: 날짜 기록 속 호스트 경로(사용자 계정 이름 포함, 이미 공개된 기록 다수)와 `12_archive/README.md` 의 옛 경로는 기록이므로 그대로 두고 사용자에게 알림.

### 1121.4 검증(`scratch/p1121/verify1121.py`)과 D246
- 바뀐 파일이 위 20 문서 + `.gitignore` + 계획 문서뿐; 각 문서는 바꾼 곳 밖이 그대로; 보관 절 참조 검사(위 python)가 0; 새 문장이 가리키는 경로가 모두 있음; `reboot.h` 가 무시되고 추적 파일 중 무시되는 것 0; 개인 정보 없음.
- D246: `verify1120 92acb7d47~1` 은 21/22 일 것 — "06 README: only line 47 grew" 가 BAD(이번에 06 README 에 다섯 줄을 더함). "build guide" 검사는 `--plan 1120 stage` 둘과 run 이름을 보므로 통과할 것.

### 1121.5 codex 교차검토(코딩 전)와 판정
내 잘못: 1121.2 에서 "개발자 CD 까지" 를 확인되지 않았다며 뺐으나 사실이었음 — `EMULATION_PLATFORM_PLAN.md` 544 줄 "SS-20 에 개발자 CD 설치 (2026-10-25)" 에 있는데 VM 구성 문서만 보고 판단함. 09 README 에 "계획 번호는 파일 안의 `plan`" 이라 썼으나 L1 객체·묶음 기록에는 그 열쇠가 없음(python). x86 문장 "07 을 고칠 때마다 한 전체 재빌드" 는 지나침(§1080 155 줄: `s6p559-ln1` 뒤 07 이 바뀐 채 옛 객체로 시험한 일이 있음).

| codex 주장 | 제가 연 곳 | 판정 |
|---|---|---|
| x86 "고칠 때마다" 는 지나침 | 보관본 1077-1099 의 155 줄 | 채택: "그 뒤의 전체 재빌드도" 로, 1120 절을 적음 |
| GCC27 의 "07 의 모든 소스" 는 지나침; SPARC 408 은 컴파일 객체; D183 은 C 기본 옵션 | D183 행; §1120 기록의 객체 410 = 408 + `ld -r` 둘 | 채택 |
| Net/2 문장의 결정은 D196 이 맞고 열 이름은 `source_id` | D048·D052·D196 행; PROVENANCE 머리 | 채택 |
| "색인이 모든 절의 파일을 알려 줌" 은 지나침(§790·§1119–§1121 은 본문) | 계획서의 `## N.` 머리 목록 | 채택: "보관된 절" 로 |
| struct 표의 열은 표마다 다르고 `task.tsv` 는 계획 50 | 세 표의 머리 줄; 보관본 011-099 의 "## 50. S4-B3 … `struct task` 배치 복원(24 절 방법)" 이 `task.tsv` 를 만듦 | 채택 |
| L1 기록에 `plan` 이 없음 | python: `s6lu-g1a-l1-001.json`·`s6-l1-G1-s6lu-g1a.json` 에 없음 | 채택 |
| `tools-pre.txt` 처럼 앞붙이 없는 이름도 있음 | `ls 08_build/artifacts/m0p413` | 채택 |
| 113 은 "가리킴" 이지 "씀" 이 아님 | 제 python 은 문자열 포함만 셈 | 채택 |
| 멈춤 메모: 문제 2 는 해석이 있음 | 메모 35–58 줄 | 채택: 두 문제를 따로 적음 |
| `vm-sparc.sh` 는 기본만 sparcstep(`--lab`·`--qemu62`) | 그 스크립트 10–25 줄 | 채택 |
| "never modified" 는 확인할 수 없음 | `build-qemu-sparcstep.sh` 16–24 줄(고정 commit·깨끗한 나무 검사) | 채택: 스크립트가 검사하는 것만 적음 |
| SS-20 기본 디스크 해시 `a4c2d63f…` 가 낡음 | python: 지금 디스크 SHA-256 `1cd6b27b…`; EMULATION 계획 569·573 줄 | 채택: 지금 해시를 덧붙임(옛 값은 그때 기록으로 둠) |
| README "original compiler" | 보관본 1077-1099 1055 줄("이름이 같은 다른 판") | 채택 |
| README·HOWTOUSE 의 PIC 없는 판 IDE 잠김은 단정임 | EMULATION 208 줄: 원본 183.34.4 를 이 QEMU 로 부팅해 hc0 에서 멈춤을 봄; 복원 커널은 같은 바이트 | 기각: 원본 관찰과 바이트 동일에서 나온 문장이고 대조 부팅을 안 했다는 것도 이미 적혀 있음 |
| HOWTOUSE 의 "이미 있으면 멈춥니다" 는 틀림 | 123·152 줄: `cp` 만 건너뛰고 다음 줄은 실행됨 | 채택: 주석을 고침 |
| HOWTOCOMPILE 1–9 절이 x86 임을 밝힐 것 | 8 줄 | 채택(한 문장) |
| `RID=<…>` 는 셸 오류 | 107 줄 등 | 기각: 자리 표시이며 문서 전체의 약속 |
| GCC27 17 줄의 플래그는 x86 | 그 줄은 "가설(2026-10-02)" 로 날짜가 박힌 기록 | 기각(바꾸지 않음) |
| 07 README: 플래그는 x86, 객체 표는 x86, `src/bsd/` 에 `strtol.c` 만 있다는 것은 틀림 | `git ls-files 07_kernel/src/bsd`: 144 파일, 머리 0 | 채택 |
| STATUS 에 SPARC 의 남은 항목이 없음 | STATUS 20·31 줄은 x86·m68k 만 | 채택 |
| STATUS 의 "아래 줄" 표현 | 같은 절 아래에 그 줄이 있음 | 기각 |
| ROADMAP P7 의 조건문 | 24 줄 | 채택: "(처음 계획: …)" |
| 11 README 의 추적 목록에 `SPARC_INSTALL_HANG_NOTES.md` 가 없음; `vm-sparc.sh` 옵션; SS-20 기본 디스크 이름 | `.gitignore` 59 줄; 스크립트 머리; README 85 줄 | 채택 |
| G1·G2 는 더하기만 하는 규칙이고 추적 파일에 걸리지 않음 | 1121.3 의 `git ls-files -i -c` 0 | 사실(적용 뒤 검증기로 다시 봄) |

### 1121.6 결과(2026-12-23)
- 문서 20 을 고침(바꾼 곳 밖은 그대로; `scratch/p1121/docfix1121.py`, 백업 `scratch/p1121/bak/`). `.gitignore` 에 규칙 둘(G1 `reboot.h`, G2 `.pytest_cache/`)을 더함. 추적을 풀거나 지운 파일 없음. 07·도구·커널은 바뀌지 않음(빌드·관문 없음).
- 검증: `verify1121` 13/13(제 검증기의 두 검사가 처음에 BAD: `git check-ignore -q` 에 경로 둘을 줌, 경로 검사의 바탕 폴더 목록이 모자람; 고쳐 통과). D246: `verify1120 92acb7d47~1` 21/22, BAD 는 예측한 "06 README: only line 47 grew" 하나.
- 사용자에게 알릴 것: 날짜가 박힌 추적 기록 다수와 `12_archive/README.md` 에 호스트 절대 경로(계정 이름 포함)가 있음 — 기록이므로 고치지 않음.
