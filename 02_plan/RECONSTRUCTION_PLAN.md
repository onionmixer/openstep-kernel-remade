# 커널 소스 복원 작업계획

작성 2026-10-01(사용자 결정 D011·D012, 잠정 D013). 이 계획은 코딩 전 codex 교차검토를 거친다(맨 끝 판정표).
기존 [ROADMAP](ROADMAP.md)의 P0–P7 단계를 구체화한 실행 계획이다. 모든 계산은 Python 으로 한다.

## 1. 목표와 판정 수준

대상: `03_original/x86/binaries/mach_kernel` — NeXT Mach 4.2, mk-183.34.4, 1999-01-26, RELEASE_I386,
SHA-256 `33469393…`. SPARC·m68k 는 x86 이후(8 절).

복원 결과는 다섯 수준으로 판정한다. 높은 수준이 낮은 수준을 대신하지 않는다.

| 수준 | 판정 | 증거 |
|---|---|---|
| L0 컴파일 | 모든 번역 단위가 GCC 2.7 계열 NeXT 컴파일러로 컴파일된다 | 게스트(또는 실기)의 전체 빌드 로그·종료 코드·도구 해시 |
| L1 함수 대조 | 함수별 기계어 대조 분류: **일치**(바이트 동일 + 모든 참조의 대상·가산값·종류 일치) / **다름(검토 기록)** / **경계 미확정** / **미비교**. 바이트 수준 분류이며 동작 동등의 증명이 아니다 | 비교 도구 출력(JSON), 분모 = 원본 함수 목록 |
| L1d 데이터 대조 | 초기화 데이터·상수·문자열·함수 포인터 표를 심볼(또는 주소 대응) 단위로 대조 | 비교 도구 출력 |
| L2 링크 | Mach-O 커널로 링크된다. 섹션 크기·외부 심볼 집합을 원본과 비교 | 링크 로그, Python 비교 |
| L3 부팅 | QEMU i386 에서 `--snapshot` 으로 부팅(루트 마운트·init·Workspace), 그다음 실기 | 콘솔 로그, `hostinfo`, GDB |
| L4 회귀 | 파일·프로세스·IPC·드라이버 적재·네트워크 작업 | 시험 스크립트 결과 |

원본 전체와의 바이트 동일은 별도 목표다(D007). 함수 이름 일치나 빌드 성공으로 대신하지 않는다.
성공을 돌려주는 임시 stub 으로 L2·L3 을 통과시키지 않는다. 미해결 함수는 목록으로 남긴다.

## 2. 입력 — 확인한 사실 (2026-10-01, Python 계산)

원본 x86:
- 세그먼트 `__TEXT` 0x100000(892,928 B, `__text` 851,436 B), `__DATA` 0x1da000(122,880 B), `__OBJC` 0x1f8000(73,728 B), `__LINKEDIT`.
- 심볼 3,751 개, 그중 외부 text 심볼(type 0xf, section 1) 2,916 개.
- 분석 자료(FULL_ANALYSIS): Ghidra `full-pass5` 함수 4,761 개 + 분석 조각 492 개(assembly·pseudocode), 경고 884 개. IDA 디컴파일 성공 4,519, 실패 244.
- ObjC(`03_original/x86/inventory/objc.json`): 모듈 76, 클래스 118, 카테고리 40, 메서드 1,137. 모듈 소스 이름 76 개 = 절대 경로 19(driverkit 10, bsd 8, machdep 1) + 상대 이름 57(예: `Kernel/IOConfigTable.m`, `IODevice.m`).
- 원본 심볼 표에는 외부 심볼(type 0xf) 3,651 과 절대 심볼(0x3) 100 만 있고 **로컬 심볼이 없다**. 정적 함수·로컬 데이터로 가는 참조는 이름이 아니라 주소 대응으로 맞춰야 한다.

참고 코드(`01_resources/upstream/`, 모두 원본과 대조 전까지 후보):
- Darwin 0.1: `kernel/`(bsd, conf, driverkit, ipc, kern, kernserv, mach, machdep/{i386,ppc}, vm …, `conf/MASTER.i386`·`files.i386`·`Makefile.template`), `driverkit-1/`, `architecture/`. 라이선스 APSL.
- NeXTMach: `mk-108.1/`(NeXTSTEP 3 계열, next/nextdev 등 m68k 중심) 외 cdrom·kernload·msdos·perf·streams. 라이선스 불명(D013).
- Mach4: CMU 계열.
- 외부 text 심볼 2,916 개 이름과 참고 트리의 함수 정의 이름(정규식, `.h` 포함 — 거친 추정)의 일치: Darwin 0.1 1,887(64.7 %), NeXTMach 1,484(50.9 %), Mach4 743(25.5 %), 합집합 2,360(80.9 %), 어디에도 없음 556. **이름 일치는 후보일 뿐 대응이 아니다.**

도구·환경:
- i386·m68k VM 에 개발자 패키지 설치 완료. `/bin/cc` = NeXT `cc-744.13`, `/lib/{i386,m68k,sparc}/cc1obj` 에 `2.7.2.1` 문자열, `/usr/lib/migcom`, `/bin/make`·`/bin/gnumake`, `/usr/bin/kl_ld`, 헤더 `/NextDeveloper/Headers/{mach,bsd,driverkit,kernserv,architecture,objc,…}`. **실행 확인 전.**
- 시험: QEMU i386(원본은 PIC 수정본으로만 부팅, `hd()mach_kernel.183.34.4.pic`), m68k, SPARC(ESP 경합, `11_emulation/HANDOFF_SPARC_ESP.md`). i386 실기는 원본 커널 운용 중(D012).
- 디스크 조작: `nextufs`(커밋 `6ef2908`) + 검증 `compare_ufs_images.py`·`verify_i386_kernel_add.py`. 읽기 `installed_kernel_identity.py`.

## 3. 방법 — 같은 컴파일러로 맞춰 가는 복원

1. 함수마다 후보 소스를 고른다: Darwin 0.1(i386 머신 의존부·driverkit 이 있는 가장 가까운 계보) → NeXTMach → Mach4 → 없음. 선택 근거(이름, 호출하는 함수 집합, 참조 문자열·상수, 구조체 오프셋)를 기록한다.
2. 후보를 원본에 맞게 고친다. 고친 이유를 원본 바이트·역어셈블 근거와 함께 남긴다. 후보가 없으면 역어셈블·디컴파일을 근거로 새로 쓴다(디컴파일 출력은 가설).
3. 같은 컴파일러·같은 옵션으로 컴파일해 L1 비교를 한다. 차이는 원인(소스 차이 / 옵션 / 헤더·타입 / 인라인·레지스터 배정)으로 분류한다.
4. 채택 판정과 출처를 `06_reconstruction/functions.tsv`·`07_kernel/PROVENANCE.tsv` 에 쓴다.

## 4. 단계

### S0 운영 규칙 (이번에 반영)
- `AGENTS.md`·`FULL_ANALYSIS.md`·`DECISIONS.md` 범위 변경 완료. 라이선스: D013(잠정).
- 산출물 경로: 소스 `07_kernel/`, 판단 `06_reconstruction/`, 빌드 산출물 `08_build/artifacts/`, 검증 `09_validation/reconstruction/`, 도구 `10_tools/reconstruction/`.

### S1 툴체인 확정과 빌드 경로 (P3) — 첫 작업
1. i386 VM 에서 `cc -v`, `cc -arch i386 -v -c`, `as`·`ld`·`migcom` 버전, 각 파일 SHA-256 을 기록한다(`08_build/toolchains/`). 실기에 개발 도구가 있는지 사용자에게 확인한다.
2. probe: C(구조체 배치·정렬·비트필드·호출 규약), Objective-C(클래스·메서드 메타데이터 섹션), `.s`(전처리 포함), MIG(`.defs` → 생성 코드)를 컴파일해 목적 파일을 호스트로 꺼내 Python 으로 검사한다.
3. 빌드 왕복 경로(2026-10-01 사용자 결정): **i386 빌드는 OPENSTEP 실기, 결과물 시험은 QEMU.**
   - 실기는 이 저장소를 NFS 로 `/ndrv/openstep-kernel-remade` 에 마운트하고, 호스트는 `gcds`(`NeXT_DRIVER/bin/gcds`, `GCDS_CONF=etc/gcds.cnf`, 대상 `next`)로 실기 명령을 실행한다(R0–R4 에서 쓴 경로, `10_tools/runtime/build.sh` 가 실기 `cc -O` 로 빌드한 선례). 빌드 입력과 출력이 모두 저장소 안에 있으므로 VM 디스크 왕복이 필요 없다.
   - 3 분 넘는 빌드는 실기에서 `nohup` 으로 분리 실행하고 로그를 저장소에 쓴다. 실기 재부팅·`gcdsd`·`/ndrv` 재마운트는 사용자 몫.
   - 출력은 NFS 캐시·부분 쓰기를 막기 위해 실기에서 `sync` 뒤 SHA-256(또는 `cksum`)을 실기·호스트 양쪽에서 계산해 비교한다.
   - 실기 툴체인이 VM 과 같은지(`/bin/cc`·`/lib/i386/*`·`as`·`ld`·`migcom` 해시)를 먼저 기록한다. 다르면 둘 다 기록하고 기준 툴체인을 정한다.
   - 시험: 결과 커널을 `nextufs` 로 i386 VM 디스크에 새 이름으로 넣고(게이트 검증) `--snapshot` 으로 부팅. 실기 커널 교체 시험은 사용자가 복구 가능한 부트 항목으로 수행.
   - VM 빌드(`nextufs` 로 넣고 게스트에서 빌드)는 실기를 쓸 수 없을 때의 예비 경로로 둔다.
   - **빌드 절차 규약**(codex QR3 반영, 도구는 S1 에서 작성):
     1. 빌드마다 소스를 불변 스냅샷으로 복사한다(`08_build/runs/<id>/src/`, 파일별 SHA-256 manifest). 작업 중인 `07_kernel/` 을 직접 빌드하지 않는다.
     2. 실기에서 먼저 manifest 를 재계산해 입력을 확인한다(경로·파일 종류·심볼릭 링크 대상·모드, 대소문자 충돌 거부).
     3. 빈 출력 디렉터리(`08_build/runs/<id>/stage/`)에 **전체 재빌드**. `make` 의 시각 판단에 기대지 않는다.
     4. 환경 고정: `env -i` 에 가까운 최소 환경, 도구는 절대 경로(`/bin/cc` 등), include 순서 명시, `TZ`·로케일 고정, 사용한 헤더·라이브러리 해시 기록.
     5. 한 번에 한 빌드: 실행 디렉터리의 잠금 파일로 동시 빌드를 막는다(호스트·실기 양쪽에서 확인).
     6. 게시: 빌드 프로세스의 종료 코드 0 과 로그 끝 표시를 확인한 뒤, stage 의 manifest(SHA-256)를 실기에서 만들고 호스트에서 재계산해 같을 때만 `08_build/runs/<id>/out/` 로 옮긴다. 소비자는 `out/` 과 manifest 만 쓴다.
     7. 시험 식별: QEMU 시험은 빌드 manifest 의 커널 해시를 받아 디스크 삽입 게이트를 매개변수로 돌리고(지금 `verify_i386_kernel_add.py` 는 원본 이름·해시가 고정), 부팅한 디스크 이미지 해시와 `boot:` 에 입력한 파일 이름을 시험 기록에 남긴다.
4. 컴파일 옵션 찾기: 참고 소스와 이름·구조가 같은 **작은 C 함수 표본**(예: 10–20 개, 매크로·인라인 의존이 적은 것)을 여러 옵션 조합(`-O`, `-O2`, `-fno-builtin`, `-DKERNEL` 등)으로 컴파일해 L1 비교 점수를 Python 으로 매긴다. 원본 커널을 만든 컴파일러 버전이 `cc-744.13` 과 같은지는 모른다(1999 빌드). 점수가 낮으면 컴파일러 차이를 먼저 의심하고 기록한다.
5. L1 비교 도구(`10_tools/reconstruction/`). 재배치 필드를 **가리지 않고 풀어서** 비교한다(codex QR1 반영):
   - 함수 범위: Ghidra `full-pass5` 경계는 가설. 모든 진입점·도달 블록(떨어진 꼬리 포함)을 원본에서 확인하지 못한 함수는 "경계 미확정" 으로 두고 일치 판정하지 않는다. 정렬 채움으로 보이는 바이트도 도달 여부로 확인한다.
   - 참조: 목적 파일의 재배치(일반·scattered·`SECTDIFF`/`PAIR` 포함)를 해석해 대상 심볼(또는 섹션+오프셋)·가산값·종류·폭을 얻고, 원본의 같은 자리 값이 가리키는 대상(주소 → 심볼, 로컬은 이미 대응시킨 주소)과 비교한다. 지원하지 않는 재배치 형식은 거부한다.
   - 재배치 없는 PC 상대 분기·호출(같은 목적 파일 안 정적 함수·로컬 레이블)도 목적지를 풀어 대응 블록·함수와 비교한다.
   - `__text` 안의 점프 표·리터럴과 함수가 참조하는 표·상수는 비교 범위에 넣고 표의 목적지도 비교한다.
   - 도구 시험: 원본 자기 대조, 일부러 바꾼 입력(호출 대상 교체, 가산값 변경, 표 목적지 변경, 경계 절단)이 모두 "다름" 으로 나오는지.

### S2 계보·구성 지도 (P2)
1. 함수별 후보 대응표: 원본 함수(4,761 + 조각) × 참고 트리. 이름 외 근거(호출 집합·문자열·상수)로 점수. 결과는 `06_reconstruction/functions.tsv`.
2. 목적 파일 경계와 링크 순서 복원: 원본 `__text` 안 함수 주소 순서, 정적 심볼·ObjC 모듈 76 개의 이름과 위치로 원래 `.o` 묶음과 순서를 추정하고, Darwin 0.1 `conf/files.i386`·`Makefile.template` 과 대조한다. 섹션 크기·정렬 틈으로 검증한다.
3. 대응 없는 함수(이름 기준 556 + 정적 함수 + ObjC 메서드)를 서브시스템별로 센다.

### S3 헤더와 타입 (P2→P4)
- 커널 내부 헤더는 Darwin 0.1 에서 출발하고, 설치된 `/NextDeveloper/Headers` 와 원본에서 얻은 구조체 오프셋(`06_reconstruction/types.tsv`)으로 맞춘다. 구조체마다 크기·필드 오프셋을 probe 로 확인한다(S1-2 방식).
- ObjC 클래스는 원본 `__OBJC` 메타데이터(클래스 118, 인스턴스 변수, 메서드 형식 문자열)가 기준이다.

### S4 빌드 골격
- Darwin 0.1 `conf/` 방식(MASTER·files·Makefile.template)을 기준으로 i386 구성을 만든다. MIG 생성물은 게스트 `migcom` 으로 만든다.
- 링크 명령·세그먼트 주소(`__TEXT` 0x100000 등)·링크 순서(S2-2)를 원본과 맞춘다.

### S5 서브시스템 복원 (P4)
순서(ROADMAP 과 같음): 기반 헤더·타입 → 머신 의존부(locore, trap/interrupt, pmap, context, FPU, clock) → Mach 공통(스케줄러·잠금, IPC, VM) → BSD(syscall, VFS/UFS, 네트워크) → DriverKit·커널 서버 로더. 서브시스템마다 L0 전부, L1 분류 완료를 끝 조건으로 한다. 진행률은 **함수 수·바이트 수 두 분모**로 Python 집계한다.

### S6 링크·부팅·회귀 (P5)
- 첫 전체 링크 뒤 L2 비교. QEMU i386 부팅은 원본과 같은 PIC 결함 때문에 원본 그대로의 복원 커널은 IDE 가 잠긴다. 소스는 원본 동작을 유지하고, QEMU 시험용으로만 같은 12 바이트 수정을 적용한 변형을 따로 만든다(수정 적용 도구·해시 기록). 실기는 원래 동작으로 시험한다.
- 부팅은 항상 새 이름의 커널 파일 + `--snapshot`, 실기는 사용자가 복구 가능한 부트 항목으로.

### S7 이후 아키텍처
- SPARC·m68k 는 x86 의 공통부 결과를 쓰되 각자 원본(`03_original/{sparc,m68k}`)으로 L1 을 다시 한다. SPARC 시험은 ESP 경합 대응 뒤.

## 5. 기록 규칙

- 원본 사실 / 디컴파일 해석 / 참고 코드 후보 / 복원 구현 / 검증 결과를 파일과 열로 분리한다.
- 함수마다: 원본 주소 범위, 후보 출처(트리·경로·revision), 채택 근거, L1 분류, 남은 차이.
- 파일마다 `PROVENANCE.tsv`: 출처, revision/SHA-256, 원 경로, 라이선스, 변경 요약.
- NeXTMach 에서 옮긴 텍스트는 공개 커밋 금지(D013 결정 전).

## 6. 위험과 미지수

| 항목 | 영향 | 대응 |
|---|---|---|
| 원본을 만든 컴파일러 버전·옵션 불명 | L1 동일 비율이 낮을 수 있음 | S1-4 에서 먼저 측정. 낮으면 "다름(검토)" 분류로 진행하고 원인 기록 |
| 참고 코드와 원본 버전 차이(mk-108.1, Darwin 0.1 vs mk-183.34.4) | 잘못된 채택 | 함수마다 원본 바이트 근거, 이름 일치만으로 채택 금지 |
| ObjC 런타임·메타데이터 ABI | 링크·적재 실패 | 원본 `__OBJC` 와 섹션 단위 비교 |
| MIG·어셈블러·링커 버전 | 생성 코드 차이 | 게스트 도구로만 생성, 버전·해시 기록 |
| 게스트 빌드 왕복 비용 | 속도 | S1-3 에서 자동화 설계 |
| QEMU 결함(i386 PIC, SPARC ESP) | 시험 해석 오류 | 변형·한계 명시, 실기 병행 |
| 라이선스(D013) | 공개 불가 코드 | 출처 기록, 결정 전 미커밋 |

## 7. 첫 작업 묶음 (S1, 이 순서)

1. 왕복 경로 확인(codex QR2 반영, 경로는 S1-3 의 실기): 실기가 응답하는지(`gcds next`), `/ndrv` 마운트, 작은 소스를 실기에서 `cc -c` 해 저장소에 쓴 목적 파일의 해시를 실기·호스트에서 비교. 이 경로로 아래 2–4 를 한다. 실기가 없으면 VM 예비 경로.
2. VM 툴체인 기록과 probe(S1-1·2). 결과 `08_build/toolchains/`, `09_validation/reconstruction/toolchain/`.
3. L1·L1d 비교 도구 작성과 자기 시험(S1-5).
4. 컴파일 옵션 표본 시험(S1-4).
5. 최종 빌드 왕복 경로 결정·자동화(S1-3) — 사용자와 함께.
각 항목은 착수 전에 세부 계획을 이 문서에 덧붙이고 codex 교차검토를 받는다.

## 8. 사용자 결정 대기

- D013: NeXTMach 코드의 공개 커밋 여부, Darwin 0.1(APSL) 코드의 공개 조건.
- (결정됨) i386 빌드는 실기, 시험은 QEMU. 실기 `cc` 존재는 선례(`build.sh`)로 확인, 버전·해시는 S1 첫 항목에서 기록.
- L1 에서 "재배치 필드만 다름" 을 채택 기준으로 볼지, 그 이상 차이를 허용할 기준.

## 9. codex 교차검토 판정 (2026-10-01, gpt-6-astra)

표의 `RECONSTRUCTION_PLAN.md:N` 줄 번호는 검토 시점(이 절을 쓰기 전) 문서 기준이다.

| 주장(질문) | codex 지적 | 내 검증 | 결과 |
|---|---|---|---|
| QR1: 재배치 필드만 가린 함수 바이트 비교가 동작이 다른 함수를 "동일" 로 판정할 수 없다 | 거짓: 경계 절단, 재배치 대상·가산값 차이 은폐, scattered/SECTDIFF, 재배치 없는 PC 상대 호출, 점프 표·리터럴 제외, 데이터 의존 차이 | 인용 줄 `RECONSTRUCTION_PLAN.md:16`(L1 정의)·`:64`(가림 방식)·`FULL_ANALYSIS.md:40`(경계 검증 별도) 열어 확인. 원본에 로컬 심볼이 없음을 Python 으로 확인(0xf 3,651, 0x3 100) → 정적 호출은 재배치 없이 해결될 수 있어 지적이 성립 | ✅ 채택: L1 을 "재배치 해석 비교"로 바꾸고 L1d 추가, 경계 미확정 분류, 도구 시험 항목 추가. 동작 동등이 아님을 명시 |
| QR2: 첫 작업 묶음 앞에 막는 누락·순서 오류가 없다 | ① probe 가 왕복 경로를 필요로 하는데 경로 결정이 맨 뒤 ② "`.m` 19 개뿐" 은 틀림(모듈 이름 76 = 절대 19 + 상대 57) | ① 7 절 순서(`:113`)와 S1-2(`:58`) 확인 ② `objc.json:197` = `Kernel/IOConfigTable.m`, Python 재계산: 모듈 76, 절대 19, 상대 57 | ✅ 둘 다 채택: 임시 수동 경로를 첫 항목으로, 2 절 수정. ②는 내 오기였다 |
| QR3: 실기 빌드(NFS `/ndrv` + gcds) → QEMU 시험 경로에 재현성·무결성 틈이 없다 | 거짓: NFS 캐시·시각으로 인한 낡은 입력과 `make` 오판, 동시 편집·빌드 혼합, 불완전 게시, 고정되지 않은 환경(`cc` 를 PATH 로 찾음), 파일 이름 대소문자·모드 미검사, 빌드와 부팅 파일의 연결 부재 | 인용 줄 모두 열어 확인: `RECONSTRUCTION_PLAN.md:62–66,82,120`(수정 전), `build.sh:5`(`cc -O …` PATH 의존, 고정 출력 경로), `snapshot.sh:17`(출력 전 `sync`), `verify_i386_kernel_add.py:25`(이름 고정) | ✅ 6 건 채택: S1-3 에 빌드 절차 규약 추가 |

## 10. 진행 기록

- 2026-10-01 실기 준비: 실기는 기준 커널(mk-183.34.4, 1999-01-26)로 동작, `/ndrv` 는 이미 마운트(hard,intr,timeo=30,retrans=5,rw). 사용자 허락으로 `NeXT_DRIVER/tools/nx-daemon.sh start`(telnet) 로 `gcdsd` 기동, `gcds next` 로 명령 실행 확인.
- S1-1 툴체인 기록: 실기 `cc -v` = `NeXT Software, Inc. version cc-744.13, gcc version 2.7.2.1`, `cc1obj` = `GNU Obj-C version 2.7.2.1 (80386, BSD syntax)`, 전처리기 `NeXT DevKit-based CPP 4.0`. 드라이버 기본 옵션은 `-dynamic -fPIC`(사용자 코드용) — 커널용 옵션은 S1-4 에서 찾는다. 파일 사본과 출력: `08_build/toolchains/real-i386-20261001/`(무시됨), 해시 비교 `sha256-vs-vm.json`: `/bin/cc`·`as`·`ld`·`/lib/cpp`·`migcom`·`make`·`gnumake`·`mig`·`/lib/i386/{as,cc1obj,cc1objplus,cc1plus,cpp,cpp-precomp,specs}` 15 개 모두 **실기 = i386 VM**. 실기에는 `42JDeveloperPatch1`·`42JUserPatch1`·`OS42MachUserPatch4` 영수증이 있으나 이 15 개 파일은 VM(패치 없음)과 같다.
- 함정(재현됨): 실기에서 읽기 전용 모드(`r-xr-xr-x`, `r--r--r--`) 파일을 `cp -p` 로 `/ndrv` 에 복사하면 **빈 파일**이 생긴다(SHA-256 `e3b0c442…`). 쓰기 가능한 모드의 파일은 정상. `cat src > dst` 로 복사하면 정상. 빌드 절차 규약 6(게시)의 manifest 검사가 이런 빈 출력을 잡아야 한다.

## 보관된 세부 계획 색인 (§11–789, §791–1076)

§11–244 는 절 번호·내용을 바꾸지 않고 `02_plan/plans/` 의 보관 파일 세 개로 옮겼다(2026-10-03, 사용자 결정 D026). §245–320 도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-245-320.md` 로 옮겼다(2026-10-05, 사용자 지시 “완료된 작업은 완료 문서로 분리”). 기존 인용 "RECONSTRUCTION_PLAN.md N"(N = 11–244)은 아래 색인의 보관 파일에서 같은 번호 절을 찾는다. §321–373 도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-321-373.md` 로 옮겼다(2026-10-07, 사용자 지시 “완료된 작업은 완료 문서로 분리해도 됩니다”; 이 묶음 안의 진단 메모 §341·365·369·371 도 함께 옮김 — 이어지는 진단은 §374). §374 부터는 이 파일 끝에 이어 쓴다. 옮김 검증: 보관 파일 본문을 이어 붙이면 원래 줄과 같음(Python, 아래 숫자). §374–408(x86 마무리, L2·L3)과 §409–436(m68k M0–M3)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-374-408.md`·`plans/RECONSTRUCTION_PLAN-409-436.md` 로 옮겼습니다(2026-10-09, 사용자 지시 “완료된 작업은 알맞게 정리”). 이 옮김의 검증(Python): 두 보관 파일의 본문 1162·1736 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 63 줄을 더한 것과 같습니다. §437 부터는 이 파일 끝에 이어 씁니다. §437–447·§449–457(m68k M3 끝·M5)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-437-457.md` 로 옮겼습니다(2026-10-15, 사용자 지시 “완료된 내용은 정리”). §448 은 멈춘 절(사용자 결정 대기)이라 본문에 남겼습니다. 이 옮김의 검증(Python): 보관 파일 본문 1348 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 21 줄을 더한 것과 같습니다(색인 제목·머리 문단 두 줄 고침 포함). §458 부터는 이 파일 끝에 이어 씁니다. §448·§458–469(m68k M5 의 `ns_timer`·`in_pcb`…`nfs`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-448-469.md` 로 옮겼습니다(2026-10-16, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 에서 완료된 내용은 정리합니다”). §448 은 §468·§469 로 끝나 함께 옮겼습니다. 이 옮김의 검증 숫자는 아래 python 검사로 냈습니다(보관 본문 1343 줄). §470 부터는 이 파일 끝에 이어 썼습니다. §470–482(m68k M5 의 남은 객체 조사와 `kern_exit`…`miniMon`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-470-482.md` 로 옮겼습니다(2026-10-23, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 이 옮김의 검증(python): 보관 본문 1707 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 13 줄과 "현재 상태와 다음 일" 절을 더한 것과 같습니다(색인 제목·머리 문단 고침 포함). §483 부터는 이 파일 끝에 이어 썼습니다. §483–494(m68k M5 마무리)와 §495–508(m68k M4 시작)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-483-494.md`·`plans/RECONSTRUCTION_PLAN-495-508.md` 로 옮겼습니다(2026-10-24, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 이 옮김의 검증(python): 두 보관 본문이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 26 줄을 더하고 "현재 상태와 다음 일" 절의 M4 항목을 새로 쓴 것과 같습니다(색인 제목·머리 문단 고침 포함). §509 부터는 이 파일 끝에 이어 씁니다. §509–523(m68k M4: `mem`·`libc.s`·`monitor.s`·`machargs`·`in_cksum`·`in_bootp`)과 §525–538(`autoconf`·`kern_machdep`·`kdp_machdep`·`clock`·`nextdbgasm`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-509-523.md`·`plans/RECONSTRUCTION_PLAN-525-538.md` 로 옮겼습니다(2026-10-26, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). §524(`np.c`)는 1997 `nextdev/dma.h` 배치에 대한 사용자 결정을 기다리는 멈춘 절이라 본문에 남겼습니다(§448 과 같은 처리). 이 옮김의 검증(python): 두 보관 본문 1069·604 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 29 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §539 부터는 이 파일 끝에 이어 씁니다. §524(`np.c` — §543–549 에서 끝남)·§539–549(`machine_clock`·1997 `dma.h`·`dma.c`·`np.c`)와 §550–566(사운드 `snd_rcv`…`snd_dspqueue`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-524-549.md`·`plans/RECONSTRUCTION_PLAN-550-566.md` 로 옮겼습니다(2026-10-30, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 진행 중인 §567–569(`fd_subr.c`)는 본문에 남겼습니다. 이 옮김의 검증(python): 두 보관 본문 509·686 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 29 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §567 부터는 이 파일 끝에 이어 썼습니다. §567–579(floppy `fd_subr`·`fd_io`·`fd_driver`·`fd_cmds`)·§580–600(`next/machdep.c` 와 전체 `mon/global.h`)·§601–614(행 300–302·263·314·313 의 작은 단위들)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-567-579.md`·`plans/RECONSTRUCTION_PLAN-580-600.md`·`plans/RECONSTRUCTION_PLAN-601-614.md` 로 옮겼습니다(2026-10-30, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”). 진행 중인 §615–616(`pagemove` 와 함수 표 나눔)은 본문에 남겼습니다. 이 옮김의 검증(python): 세 보관 본문 457·615·789 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 1861 줄을 빼고 색인 48 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §617 부터는 이 파일 끝에 이어 씁니다. §615–622(`pagemove`·함수 표 나눔·`trap.c` 첫 진단·1997 `struct pcb`)·§623–636(`pcb.c`·`trap.c`)·§637–642(64 비트 보조 함수·`kernel_pmon.c`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-615-622.md`·`plans/RECONSTRUCTION_PLAN-623-636.md`·`plans/RECONSTRUCTION_PLAN-637-642.md` 로 옮겼습니다(2026-10-31, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”). 진행 중인 절은 없습니다. 이 옮김의 검증(python): 세 보관 본문 456·529·289 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §615 앞의 빈 줄과 그 뒤 1276 줄을 빼고 색인 28 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜와 다음 후보 줄 날짜를 고친 것과 같습니다. §643 부터는 이 파일 끝에 이어 씁니다. §643–655(`snd_stream`·`snd_unix`·`st`·1997 `scsi_ctrl`·`sg`)·§656–674(`sf_access`·`sd`·`scsi`·`sc`·`zscom`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-643-655.md`·`plans/RECONSTRUCTION_PLAN-656-674.md` 로 옮겼습니다(2026-11-01, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”; §664·§671 은 절 제목이 없어 색인에 없고, §663·§670 안의 결과 절로 함께 옮겨짐). 진행 중인 절은 없습니다. 이 옮김의 검증(python): 두 보관 본문 616·744 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §643 앞의 빈 줄과 그 뒤 1361 줄을 빼고 색인 30 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜·다음 후보 줄·SPARC 줄을 고친 것과 같습니다. §675–689(m68k M4 의 `if_bus`·`km`·`od`·`pmap`·`ev`)와 §723–729(`ev_ioctl`·`if_en`·`ev_kbd`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-675-689.md`·`plans/RECONSTRUCTION_PLAN-723-729.md` 로 옮겼습니다(2026-11-03, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”; §680·§684 는 절 제목이 없어 색인에 없고, §679·§683 안의 결과 절로 함께 옮겨짐). §690–722(다른 세션의 `ev_mouse` 단위 진단)는 그 단위가 아직 받아들여지지 않아 본문에 남겼고, 이어지는 이 세션의 §730–733 도 본문에 있습니다(§448·§524·§567 과 같은 처리; §723–729 는 그 사이에 끼어 있어 따로 옮김). 이 옮김의 검증(python): 두 보관 본문 1223·763 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §675 앞의 빈 줄과 그 뒤 1223 줄, §723 앞의 빈 줄과 그 뒤 763 줄을 빼고 색인 20 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜와 받아들인 객체·다음 후보·이벤트 단위 줄을 고친 것과 같습니다. §734 부터는 이 파일 끝에 이어 씁니다. §690–789(이미 따로 보관한 §723–729 제외)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-690-722.md`·`plans/RECONSTRUCTION_PLAN-730-739.md`·`plans/RECONSTRUCTION_PLAN-740-754.md`·`plans/RECONSTRUCTION_PLAN-755-771.md`·`plans/RECONSTRUCTION_PLAN-772-777.md`·`plans/RECONSTRUCTION_PLAN-778-789.md` 로 옮겼습니다(2026-11-09, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §690–722 는 그 단위를 §736 에서 받아들였으므로 함께 옮겼습니다. §759·§780 은 절 제목이 없어 색인에 없고, §758·§779 안의 결과로 함께 옮겨졌습니다. 이 옮김의 검증(python): 여섯 보관 본문의 줄을 이어 붙이면 §690 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 8 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §690 앞의 빈 줄과 그 뒤 줄을 빼고 색인 줄을 더하고 색인 제목·이 문단을 고친 것과 같습니다. §790 부터는 이 파일 끝에 이어 씁니다. §791–908(SPARC M0·M2·M3·M5)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-791-795.md`·`plans/RECONSTRUCTION_PLAN-796-808.md`·`plans/RECONSTRUCTION_PLAN-809-817.md`·`plans/RECONSTRUCTION_PLAN-818-841.md`·`plans/RECONSTRUCTION_PLAN-842-865.md`·`plans/RECONSTRUCTION_PLAN-866-889.md`·`plans/RECONSTRUCTION_PLAN-890-908.md` 로 옮겼습니다(2026-11-16, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 일곱 보관 본문의 줄을 이어 붙이면 §791 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 6 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §791 앞의 빈 줄과 그 뒤 줄을 빼고 색인 118 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 다음 후보 줄을 고친 것과 같습니다. §909 부터는 이 파일 끝에 이어 씁니다. §909–924(SPARC M5 다섯째 묶음: `disk_label`·`if_vtrip`·`tty` 의 탐침과 반영(D228–D230), `kern_prot` 넷째–여섯째 탐침(D231 보류), 남은 범위 조사, M5 잔여 `kalloc`·`ns_timer` 의 탐침과 반영(D232·D233), `kern_xxx` 탐침(D234))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-909-924.md` 로 옮겼습니다(2026-11-17, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 진행 중인 §925(D234 반영, 독립 검증 남음)와 §790(SPARC 총괄 계획)은 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 2030 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §909 앞의 빈 줄과 그 뒤 2030 줄을 빼고 색인 16 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §925 와 그 뒤 절은 이 파일 끝에 이어 씁니다. §925–935(SPARC M5 잔여 `kern_xxx`·`vm_unix`·`mach_process` 의 탐침과 반영(D234–D236), M4 범위 조사(D237·D238), 첫 M4 단위 libc 문자열 함수 여섯의 탐침과 반영(D239–D242))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-925-935.md` 로 옮겼습니다(2026-11-22, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 1113 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §925 앞의 빈 줄과 그 뒤 1113 줄을 빼고 색인 11 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §936–943(SPARC M4 의 앞 구간: 64 비트 도우미의 탐침과 `dihelp.c` 반영(D243–D251), 앞 구간 꼬리 `sparclib.s` 의 탐침과 반영(D252–D254), 트랩 표·시작·창 처리 `locore.s` 의 탐침과 반영(D255·D256))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-936-943.md` 로 옮겼습니다(2026-11-23, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 919 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §936 앞의 빈 줄과 그 뒤 919 줄을 빼고 색인 8 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §944–954(SPARC M4 의 가운데 구간: 범위 조사(§944, D257), 어셈블리 덩어리 `midasm.s` 의 탐침과 반영(§945·§946, D258·D259), 작은 키 C 일곱의 탐침(§947, D260; §949, D263)과 `checksum_16`·`ufs_machdep` 반영(§948, D261·D262), `kern_machdep`·`vm_machdep`·`mem`·`cons` 반영(§950, D264), `in_cksum` 의 RTL 덤프 진단·제자리 탐침·반영(§951–§953, D265–D267), 남은 단위 조사(§954, D268))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-944-954.md` 로 옮겼습니다(2026-11-27, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 786 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §944 앞의 빈 줄과 그 뒤 786 줄을 빼고 색인 11 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §955–972(SPARC M4 가운데 구간 M4-c 의 이어짐: 객체 통째 적격 다섯의 07 글 그대로 탐침(§955, D269; 지지 안 됨), 작은 넷 `next_table`·`next_exception`·`APM`·`miniMonMachdep` 의 바이트 탐침과 반영(§956·§957, D270·D271), `unix_startup` 의 탐침과 반영(§958·§959, D272·D273), 어셈블리 조각 `EventShmemLock.s`·`zsasm.s` 의 탐침과 반영(§960·§961, D274·D275), 남은 M4-c 다시 살핌(§962, D276), `kern_softint` 묶음의 탐침과 `kern_softint.c`·`machdep.c` 반영(§963·§964, D277–D279), `in_cksum` 구간(행 sparc-283)의 탐침과 `intr_iom.c` 반영(§965·§966, D280–D283), zs 묶음의 단위·경계 사실과 E `espdma` 탐침·반영(§967·§968, D284–D286), ZC 의 자료 경계·바이트 탐침(§969, D287), `_zslevel6intr` RTL 진단(§970, D288), `register short v` 단위 경로 탐침(§971, D289), `zs_common.c` 반영(§972, D290))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-955-972.md` 로 옮겼습니다(2026-12-04, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 1390 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §955 앞의 빈 줄과 그 뒤 1390 줄을 빼고 색인 18 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §973–982(SPARC M4 가운데 구간 M4-c 의 이어짐: zs 묶음 ZA 의 바이트 탐침과 `zs_async.c` 반영(§973·§974, D293–D295), `scsi_control.c` 묶음의 나눔 조사(§975, D296), T·C 바이트 탐침과 `scsi_transport.c`·`scsi_control.c` 반영(§976·§977, D297–D299), SC 바이트 탐침(RTL 진단으로 뒤집은 if/else)과 S1 꼴 `scsi_config.c` 반영(§978·§979, D300–D303), R 바이트 탐침과 R1 꼴 `scsi_resource.c` 반영(§980·§981, D304·D305), S 바이트 탐침과 RTL 진단(함수 11/13 맞음, `_scsi_mname` 이 남아 D311 로 멈춤; §982, D306–D311))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-973-982.md` 로 옮겼습니다(2026-12-06, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 1155 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §973 앞의 빈 줄과 그 뒤 1155 줄을 빼고 색인 10 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §983–990(SPARC M4 가운데 구간 M4-c 의 이어짐: ESP 나눔 조사와 바이트 탐침(p32 에서 닫음; §983·§984, D313–D319), 남은 M4 다시 셈(§985·§990, D320·D325), fb 조각의 탐침과 F4 네 파일 반영(§986·§987, D321·D322), sendsig 조각의 탐침과 `unix_signal.c` 반영(§988·§989, D323·D324))와 §991–1000(le 조각의 탐침과 `lebuffer.c`·`ledma.c` 반영(§991·§992, D326·D327), kdp 조각의 탐침과 `kdp_machdep.c` 반영(§993·§994, D329·D330), sparc-354 조각의 탐침과 `consconf.c`·`dma.c` 반영(§995·§996, D332·D333), 남은 M4 다시 셈(§997, D335), 마우스 조각에서 peek/poke 조각으로 바꿈(§998, D336·D337), peek/poke 조각의 탐침과 F4 네 파일 반영(§999·§1000, D337·D338))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-983-990.md`·`plans/RECONSTRUCTION_PLAN-991-1000.md` 로 옮겼습니다(2026-12-08, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 두 보관 본문 956·1231 줄의 줄을 이어 붙이면 §983 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 1 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §983 앞의 빈 줄과 그 뒤 줄을 빼고 색인 18 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §1001–1009(시계·복사 조각의 나눔 조사·탐침과 K2 꼴 `machine_clock.c`·`fault_copy.c` 반영(§1001–§1003, D339–D341), fillsysinfo·memerr·fpu 의 탐침과 FM_P 꼴 `fillsysinfo.c`·`fpu.c` 반영(§1004·§1005, D342·D343), 남은 M4 다시 셈(§1006, D344), pcb 의 탐침·RTL 진단과 `pcb.c` 반영(§1007–§1009, D345–D347))와 §1010–1021(trap/syscall 조각의 나눔 조사와 탐침(§1010·§1011, D348·D349), 남은 6 B 의 RTL 진단과 GCC 배정 모형(§1012–§1016, D350–D354), 세 단위 확인과 T1 꼴 `trap.c` 반영(§1017·§1018, D355·D356), SPARC `authored` 파일의 출처 재기와 고지·출처 고침, `dihelp.s`(§1019·§1020, D357·D358), 남은 M4 다시 셈과 조각 A 나눔 조사(§1021, D359))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-1001-1009.md`·`plans/RECONSTRUCTION_PLAN-1010-1021.md` 로 옮겼습니다(2026-12-18, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 두 보관 본문 947·1037 줄을 이어 붙이면 §1001 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 1 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §1001 앞의 빈 줄과 그 뒤 줄을 빼고 색인 21 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §1022–1032(조각 A 의 탐침과 다섯 파일 반영(§1022·§1023, D360·D361), 조각 B 의 나눔 조사(§1024, D362), P5·P6 의 탐침과 세 파일 반영(§1025·§1026, D363·D364), P3·P4·x3 의 탐침과 세 파일 반영(§1027·§1028, D365·D366), P2·x2 의 탐침과 두 파일 반영·`pmap.h`(§1029·§1030, D367·D368), P1·x1 pmap 본체의 탐침과 `pmap.c` 반영(§1031·§1032, D369·D370))와 §1033–1042([0xf00aaf0c, 0xf00b1870) 의 나눔 조사(§1033, D371), PROM 함수와 `_atou` 의 탐침과 `prom.c`·`atou.c` 반영(§1034·§1035, D372·D373), 장치 자동 구성의 탐침과 `autoconf.c` 반영(§1036·§1037, D374·D375), 부동소수점 에뮬레이터의 나눔 조사·탐침 둘과 `map_alloc.c`·`fpu_sim.c` 반영(§1038–§1041, D376–D379), 남은 작은 조각 12 개의 소속 조사(§1042, D380))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-1022-1032.md`·`plans/RECONSTRUCTION_PLAN-1033-1042.md` 로 옮겼습니다(2026-12-20, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 두 보관 본문 684·649 줄을 이어 붙이면 §1022 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 1 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §1022 앞의 빈 줄과 그 뒤 줄을 빼고 색인 21 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §1043–1057(SPARC 콘솔·이벤트 C 파일 셋의 탐침과 반영(§1043·§1044, D381·D382), M4 뒤의 남은 일 조사(§1045, D383), 자료 파일 열하나(§1046–§1049, D384–D387), M6 조사(§1050·§1053, D388·D391), ObjC 배치 도구와 락 셋(§1051·§1052, D389·D390), 락 뒤의 다섯(§1054·§1055, D392·D393), `IOTokenRing`·`SCSIDiskThread`(§1056·§1057, D394·D395))와 §1058–1067(연속 10회, 모두 D396: libDriver·objc-runtime 마흔넷의 탐침(§1058–§1061)과 SPARC 빌드 반영(§1062), 커널 `driverkit/`·`bsd/dev/`·`machdep/sparc/` 모듈 스물하나의 탐침(§1063–§1067))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-1043-1057.md`·`plans/RECONSTRUCTION_PLAN-1058-1067.md` 로 옮겼습니다(2026-12-22, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 두 보관 본문 903·383 줄을 이어 붙이면 §1043 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 1 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §1043 앞의 빈 줄과 그 뒤 줄을 빼고 색인 25 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §1068–1076(마지막 다섯 모듈의 탐침(§1068, D397), 상대 경로 모듈 셋의 반영(§1069, D398), `sparcfb` 의 탐침과 C 단위 셋의 반영(§1070·§1071, D399·D400), 절대 경로 ObjC 모듈 23 의 탐침과 반영으로 M6 73/73(§1072·§1073, D401·D402), 남은 것의 전체 조사와 `parsenum` 고지(§1074, D403), 자료 파일 다섯의 탐침(§1075, D404), `__IOCopyMemory`·`_objc_msgSend` 묶음의 탐침(§1076, D405))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-1068-1076.md` 로 옮겼습니다(2026-12-22, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 472 줄은 §1068 부터 파일 끝까지의 원래 줄과 같고, 남은 본문은 원래 파일에서 §1068 앞의 빈 줄과 그 뒤 줄을 빼고 색인 9 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 SPARC 줄을 고치고 그 아래에 다음 일 한 줄을 더한 것과 같습니다. §1077 부터는 이 파일 끝에 이어 씁니다.

- §11 S1-A 세부 계획 — 빌드 왕복과 툴체인 probe (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §12 S1-B 세부 계획 — L1·L1d 비교 도구 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §13 S1-C 세부 계획 — 컴파일 옵션 표본 시험 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §14 S1-D 세부 계획 — Objective-C 목적 파일 대조 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §15 S2-A 세부 계획 — 목적 파일 경계와 링크 순서 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §16 S2-B 세부 계획 — 함수 단위 후보 대응 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §17 S5-P1 세부 계획 — 첫 시범 파일 `memcmp.c` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §18 S5-P2 세부 계획 — `kern_machdep.c` 와 첫 헤더 환경 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §19 S5-P3 세부 계획 — "복원 수정" 규칙과 첫 적용 `kern_machdep.c` (코딩 전, 2026-10-01, **사용자 결정 대기**) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §20 S5-P4 세부 계획 — `pagesize.c` 와 Mach 커널 헤더 확장 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §21 S4-A 사전 조사 — 설정 옵션과 생성 헤더 (조사만, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §22 S4-A1 세부 계획 — 공통 Mach 헤더가 요구하는 설정 옵션 6 개와 생성 헤더 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §23 S4-A2 세부 계획 — 미정의로 남은 설정 옵션 9 개 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §24 S4-B 세부 계획 — 헤더 판 차이: 구조체 배치 복원, 시범 `struct vm_object` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §25 S4-B2 세부 계획 — `struct thread` 배치 복원 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §26 S2-C 세부 계획 — 후보 소스 선택: Darwin 0.1 대 NeXTMach (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §27 S2-D 세부 계획 — 정의 파서(조건부 함수 머리)·결정성 수정과 재실행 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §28 S5-P5 세부 계획 — `vm_pager.c`: Darwin 바탕 + NeXTMach 구조 복원 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §29 S5-P6 세부 계획 — `ipc/ipc_thread.c`(Darwin 단일 후보) 와 스테이징 개선 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §30 S5-P7 세부 계획 — libc `memcpy.c`·`memmove.c` 의 `bcopy` 위치 복원 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §31 S5-P8 세부 계획 — libc `memchr.c`(그대로)·`memset.c`(뒷부분 삭제) (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §32 S5-P9 세부 계획 — libc 두 번째 묶음 11 파일(`-O4 -funroll-all-loops`) (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §33 S5-P10 세부 계획 — `kern/timer.c`(옵션 `STAT_TIME`·`NCPUS` 확정 시험) (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §34 S4-C 조사와 S5-P11 세부 계획 — BSD 헤더 공백의 범위, `kern/mach_factor.c` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §35 S5-P12 세부 계획 — `ipc/ipc_table.c`(데이터 값 복원) (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §36 S1-E 세부 계획 — `__common`(zero-fill) 의 심볼별 검증 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §37 S5-P13 세부 계획 — `kern/host.c`(`MACH_HOST` 확정 시험) (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §38 S5-P14 세부 계획 — `kern/priority.c` `_thread_quantum_update` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §39 S5-P15 세부 계획 — `vm/vm_init.c` `_vm_mem_init` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §40 S4-C 사실 조사(2026-10-01) — 결정 없음, 기록만 → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §41 S5-P16 세부 계획 — machdep/i386 작은 세 파일 `bios.c`, `checksum_16.c`, `ldt.c` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §42 S5-P17 세부 계획 — `machdep/i386/gdt.c`, `idt.c` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §43 S5-P18 세부 계획 — `machdep/i386/dma_buf.c`, `dbl_fault.c` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §44 S5-P19 세부 계획 — `vm/vm_mem_region.c` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §45 S5-P20 세부 계획 — `kern/thread_swap.c` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §46 S1-F 세부 계획 — 정적 zero-fill 의 참조 기반 배치 판정, 참조 없는 영역의 등급 처리; S5-P21 `intr.c` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §47 S5-P22 세부 계획 — IPC 네 파일 `ipc_space.c`, `ipc_hash.c`, `ipc_pset.c` (+ `ipc_object.h`), `ipc_sched.c` 보류 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §48 새 코드 작성 규칙(D016)과 첫 적용 — `kern/time_stamp.c`, `kern/ipc_sched.c` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §49 S5-P24 세부 계획 — 일괄 진단 결과, `kern/lock.c`·`ipc/ipc_splay.c` 확정 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §50 S4-B3 세부 계획 — `struct task` 배치 복원(24 절 방법) (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §51 S5-P25 세부 계획 — `kernserv/kern_notify.c` 를 P 로 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §52 S5-P26 세부 계획 — `ipc/ipc_marequest.c` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §53 S5-P27 세부 계획 — `ipc/ipc_object.c` + `ipc_entry.h`·`ipc_port.h` 원형 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §54 S5-P28 세부 계획 — `ipc/ipc_entry.c` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §55 S5-P29 세부 계획 — `ipc/ipc_port.c` + `ipc_port.h`·`ipc_kmsg.h` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §56 S5-P30 세부 계획 — `ipc/ipc_notify.c`·`mach/notify.h` 를 Mach4 판으로 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §57 S5-P31 세부 계획 — `ipc/ipc_right.c` = Mach4 판 + Darwin 의 `ipc_hash_delete` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §58 S5-P32 세부 계획 — `ipc/mach_port.c` + `mach/port.h` + 옵션 `MACH_OLD_VM_COPY` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §59 S5-P33 세부 계획 — `ipc/mach_debug.c` = Darwin 판 + 크기 변수 0 초기화 4 곳(작성, D016) (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §60 S5-P34 세부 계획 — `kern/ipc_tt.c` = Darwin 판에서 `retrieve_task_self`·`retrieve_thread_self` 삭제 (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §61 S5-P35 세부 계획 — `kern/kalloc.c` = Darwin 판 + NeXTMach malloc 계열 + 작성 3 곳(D016) (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §62 S5-P36 세부 계획 — `kern/ipc_xxx.c` = Darwin 판에서 나중 추가분 제거 + `suser()` (코딩 전, 2026-10-01) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §63 S5-P37 세부 계획 — `vm/vm_user.c` = Darwin 판에서 `vm_reallocate`·`vm_wire` 삭제 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §64 S5-P38 세부 계획 — `machdep/i386/pc_support/PCinit.c`·`machdep/i386/fault_copy.c` 를 Darwin 판 그대로 채택 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §65 S5-P39 세부 계획 — `kern/processor.c` 를 Darwin 판 그대로 채택(36.1 common 절차) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §66 S5-P40 세부 계획 — `machdep/i386/pc_support/PCresume.c` 를 Darwin 판 그대로 채택(등급 P) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §67 S5-P41 세부 계획 — 옵션 `MACH_KDB`·`NORMA_ETHER` 추가와 `kern/machine.c` 원문 채택 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §68 S5-P42 세부 계획 — `machdep/i386/miniMonMachdep.c` 를 Darwin 판 그대로 채택(등급 P) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §69 S5-P43 세부 계획 — `pc_support/PCemulateREAL.c`·`PCemulatePROT.c` 를 Darwin 판 그대로 채택 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §70 S5-P44 세부 계획 — `machdep/i386/dma.c` 를 Darwin 판 그대로 채택(등급 P) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §71 S5-P45 세부 계획 — `l1_compare.py` 의 크기 0 섹션 처리 수정 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §72 S5-P46 세부 계획 — 기록 정합성 점검, `07_kernel/README.md` 정정, 64 객체 최종 회귀 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §73 S5-P47 세부 계획 — D018(S4-C 안 B) 1 단계: 실기 헤더 확인·기록과 스테이징 루트 추가(선택 플래그) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §74 S5-P48 세부 계획 — `vm/vm_synchronize.c` 채택과 첫 NeXT 헤더 채택(D018) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §75 S5-P49 세부 계획 — `kern/timer.c`(A)·`machdep/i386/vm_machdep.c`(P) 를 Darwin 판 그대로 채택(`--nextdev`) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §76 S5-P50 세부 계획 — 옵션 `PC_SUPPORT`·`FP_EMUL`·`MACH_NBC` 추가, 67 객체 회귀, `machdep/i386/catch.c` 채택 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §77 S5-P51 세부 계획 — `machdep/i386/fp_support.c` 채택(등급 P)과 `FP_EMUL=0` 확정 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §78 S5-P52 세부 계획 — 첫 BSD 쪽 일괄 진단과 `bsd/libkern/strtol.c` 채택 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §79 S5-P53 세부 계획 — BSD 쪽 기준 판 조사: 구조체 비교 도구(NeXT SDK·NeXTMach·Darwin) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §80 S5-P54 세부 계획 — `machdep/i386/kdp_machdep.c` = Darwin 판 + 래퍼 2 개 작성(D016) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §81 S5-P55 세부 계획 — 옵션 `UXPR`·`XPR_DEBUG` 추가, Darwin `driverkit-1` 헤더 루트 추가, 70 객체 회귀 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §82 S5-P56 세부 계획 — `driverkit/ddm.c` 채택(등급 P) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §83 S5-P57 세부 계획 — D020(BSD 기준 = NeXTMach) 적용 1 단계: `stage_headers.py --bsd-next` (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §84 S5-P58 세부 계획 — D019 를 `zerofill_check.py` 에 반영하고 `kern/kalloc.c`(61 절 보류분) 채택 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §85 S5-P59 세부 계획 — `vm/vm_object.c` 진단(옵션 `NORMA_VM`·`MACH_PAGEMAP` 헤더) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §86 S5-P60 세부 계획 — MIG 생성 헤더 `mach/memory_object_user.h`·`mach/memory_object_default.h` 를 게스트 `mig` 로 만들고 vm_object 재진단 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §87 S5-P61 세부 계획 — SDK 판 `.defs` + `mig -newipc` 로 MIG 헤더 생성, vm_object 탐침 2 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §88 S5-P62 세부 계획 — vm_object.c 복원 수정(탐침 3) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §89 S5-P63 세부 계획 — vm_object 탐침 4: `vm_object_deactivate_pages` NeXTMach 본문, `vm_object_name` 작성 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §90 S5-P64 세부 계획 — `vm/vm_object.c` 채택 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §91 S5-P65 세부 계획 — vm/ 미채택 7 파일 일괄 진단(채택 없음) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §92 S5-P66 세부 계획 — `vm/vm_policy.c` 채택(Darwin 그대로) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §93 S5-P67 세부 계획 — `vm/vm_fault.c` 탐침(복원 수정 1 곳) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §94 S5-P68 세부 계획 — `vm/vm_fault.c` 채택 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §95 S5-P69 세부 계획 — `vm/vm_resident.c` 탐침(복원 수정 2 곳) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §96 S5-P70 세부 계획 — vm_resident 탐침 2 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §97 S5-P71 세부 계획 — `vm/vm_resident.c` 채택 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §98 S5-P72 세부 계획 — `vm/vm_pageout.c` 탐침 1: `vm_pageout()` (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §99 S5-P73 세부 계획 — `vm_pageout_scan` (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-011-099.md](plans/RECONSTRUCTION_PLAN-011-099.md)
- §100 S5-P74 세부 계획 — vm_pageout 탐침 4 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §101 S5-P75 세부 계획 — `vm/vm_pageout.c` 채택 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §102 S5-P76 세부 계획 — vm_kern 판단 보류, kern/ 미채택 파일 일괄 진단(채택 없음) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §103 S5-P77 세부 계획 — `kern/syscall_sw.c` 탐침(트랩 표 4 항목) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §104 S5-P78 세부 계획 — `kern/syscall_sw.c` 채택 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §105 S5-P79 세부 계획 — `kern/task.c` 탐침 1 (u-area 복원) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §106 S5-P80 세부 계획 — `kern/task.c` 채택 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §107 S5-P81 세부 계획 — `kern/mach_header.c` 탐침 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §108 S5-P82 세부 계획 — `l1_compare.py --define-symbol` (링커 정의 심볼) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §109 S5-P83 세부 계획 — `kern/mach_header.c` 채택 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §110 S5-P84 세부 계획 — `kern/mach_init.c` 탐침 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §111 S5-P85 세부 계획 — `kern/mach_init.c` 채택(MACH_NET·SDK version.h 포함) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §112 S5-P86 세부 계획 — 옵션 `MACH_DEBUG`·`HW_FOOTPRINT`·`NORMA_IPC` 진단 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §113 S5-P87 세부 계획 — `kern/kernel_stack.c` 탐침(스택 크기) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §114 S5-P88 세부 계획 — `kern/kernel_stack.c` 채택(MACH_DEBUG·KERNSTACK_SIZE) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §115 S5-P89 세부 계획 — thread·sched_prim 진단 2 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §116 S5-P90 세부 계획 — thread.c·sched_prim.c 탐침 1 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §117 S5-P91 세부 계획 — thread·sched_prim 탐침 2 (SIMPLE_CLOCK 0 + NeXTMach 줄) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §118 S5-P92 세부 계획 — thread 탐침 3 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §119 S5-P93 세부 계획 — `kern/thread.c` 채택 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §120 S5-P94 세부 계획 — sched_prim 탐침 2 (Mach4 타이머 형태) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §121 탐침 3 편집(스테이징만, D014 R1·R2, Mach4 출처) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §122 탐침 4 편집(스테이징만) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §123 통제 탐침 (스테이징 = 탐침 4 + S10) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §124 S5-P98 세부 계획 — `-g` 회귀와 thread_select 변형 2 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §125 S5-P99 세부 계획 — `kern/sched_prim.c` 채택과 표준 플래그에 `-g` 반영 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §126 S5-P100 세부 계획 — `-g` + 현재 config 로 미채택 후보 일괄 재진단(채택 없음) (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §127 S5-P101 세부 계획 — vm_map 탐침 1 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §128 vm_map 탐침 2 편집(스테이징만, NeXTMach D013/D014) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §129 S5-P103 세부 계획 — `vm/vm_map.c` 채택 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §130 현황과 사용자 판단 요청 (2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §131 S5-P104 세부 계획 — D021(BSD 헤더 묶음 교체) 1 단계: 설계와 실현성 진단 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §132 S5-P106 세부 계획 — D021 2 단계: 실패 3 원인 수정과 잠정 정의 처리 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §133 S5-P107 세부 계획 — D021 3 단계: 07 반영(BSD 헤더 묶음 교체)과 최종 플래그 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §134 S5-P108 세부 계획 — D022(비-BSD 헤더 SDK 교체, Mach 내부는 Mach4 기본 참고) 1 단계 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §135 S5-P109 세부 계획 — D022 SDK 63 개 07 반영 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §136 S5-P110 세부 계획 — D023: 공개판 7 개의 비공개 분기 작성 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §137 S5-P111 세부 계획 — Mach4 기본 참고로 미복원 Mach 객체 후보 진단 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §138 S5-P112 세부 계획 — queue(A 후보)·syscall_subr(Darwin + NeXTMach `map_fd`) 채택 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §139 S5-P113 세부 계획 — NeXTMach `kern/mfs_prim.c` 복원 (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §140 S5-P114 세부 계획 — NeXTMach 후보 일괄 진단 (BSD 계층 포함, 코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §141 S5-P115 세부 계획 — 근접 4 객체(af·netbuf·rpc_prot·rpc_callmsg)와 `-DINET`, 작성판 `rpc/types.h` (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §142 S5-P116 — 진단 9 결과와 3 객체 채택(140.4 와 같은 절차, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §144 S5-P118 — SDK 에 없는 i386 BSD 비공개 헤더 (2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §145 S5-P119 세부 계획 — `bsd/kern_time.c` 복원 (D024, 코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §146 S5-P120 — `bsd/kern_subr.c`(2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §148 S5-P122 — `bsd/subr_xxx.c` (2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §149 S5-P123 세부 계획 — 명령행 `-DMACH` (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §150 S5-P124 세부 계획 — 명령행 `-DMULTICAST` 와 `net/raw_cb.c` (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §151 S5-P125 세부 계획 — `netinet/tcp_timer.c` (D024, 코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §152 S5-P126 세부 계획 — `netinet/tcp_debug.c` (D024, 코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §153 S5-P127 세부 계획 초안 — `net/netif.c` (D024, 코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §154 S5-P128 세부 계획 — `net/netisr.c` (D024, 코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §155 S5-P129 세부 계획 — 명령행 `-DPOSIX_KERN` 과 `kern/sys_socket.c` (코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §156 S5-P130 세부 계획 초안 — `bsd/kern/tty_tty.c` (D024, `-DPOSIX_KERN` 전제, 코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §157 S5-P131 세부 계획 — `bsd/kern/vfs_pathname.c` (D024, 코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §158 S5-P132 세부 계획 — `bsd/rpc/auth_kern.c` (D024, 코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §159 S5-P133 세부 계획 — `bsd/kern/vfs_vnode.c` (D024, 코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §160 S5-P134 세부 계획 — `bsd/kern/vfs_io.c` (D024, 코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §161 S5-P135 세부 계획 — `bsd/kern/uipc_usrreq.c` (D024, 코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §162 S5-P136 세부 계획 — `bsd/kern/uipc_mbuf.c` (D024, 코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §163 S5-P137 세부 계획 — `netinet/tcp_usrreq.c` (D024, 코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §164 S5-P138 세부 계획 — `bsd/kern/vfs.c` (D024, 코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §165 S5-P139 세부 계획 — `netinet/tcp_subr.c` (D024, 4.3-Reno 형태, 코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §166 S5-P140 세부 계획 — `netinet/in_pcb.c` (D024, 4.3-Reno + MULTICAST 1.0 형태, 코딩 전, 2026-10-02) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §167 사용자 공간 libsys(libc·cthreads) 분석 준비 — 원본 수집 계획 (2026-10-02, 사용자 지시) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §168 S5-P141 세부 계획 — `netinet/raw_ip.c` (D024, MULTICAST 1.0 형태, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §169 S5-P142 세부 계획 — `netinet/udp_usrreq.c` (D024, 4.3-Reno + MULTICAST 1.0 형태, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §170 S5-P143 세부 계획 — `netinet/ip_icmp.c` (D024, Reno + MULTICAST 1.0 + NeXT 형태, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §171 S5-P144 세부 계획 — `netinet/in.c` (D024, MULTICAST 1.0 + NeXT 형태, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §172 S5-P145 세부 계획 — `net/if.c` (D024, Reno + MULTICAST 1.0 + NeXT 형태, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §173 S5-P146 세부 계획 — `netinet/if_ether.c` (D024, NeXTMach + MULTICAST 1.0 + NeXT 정렬 복사 형태, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §174 S5-P147 세부 계획 — `netinet/tcp_output.c` (D024, 4.3-Reno + MULTICAST 1.0 형태, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §175 S5-P148 세부 계획 — `netinet/ip_output.c` (D024, MULTICAST 1.x(4.3, mbuf 보관) + NeXT netbuf 형태, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §176 S5-P149 세부 계획 — `net/if_venip.c` (D024, NeXT MULTICAST 형태, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §177 S5-P150 세부 계획 — `bsd/vfs_lookup.c` (D024, NeXT POSIX 경로 처리, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §178 S5-P151 세부 계획 — `ufs/ufs_bmap.c` (D024, NeXT i386 빅엔디언 UFS 간접 블록, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §179 S5-P152 세부 계획 — `bsd/vfs_syscalls.c` (D024, NeXT POSIX 형태, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §180 S5-P153 세부 계획 — `bsd/uipc_syscalls.c` (D024, NeXT u_ofile 등록·POSIX pipe 형태, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §181 S5-P154 세부 계획 — `bsd/subr_log.c` (D024, NeXT callout·스레드 select 형태, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §182 S5-P155 세부 계획 — `bsd/sys_generic.c` (D024, NeXT continuation select·스레드 캐시 형태, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §183 S5-P156 세부 계획 — `bsd/tty_subr.c` (D024, 4.3-Reno 꼴 quote 비트 cblock, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §184 S5-P157 세부 계획 — `bsd/vfs_dnlc.c` (D024, 인라인 큐 조작·NeXT 심볼릭 링크 캐시 수정, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §185 S5-P158 세부 계획 — `nfs/nfs_xdr.c` (D024, 정적 XDR 보조 루틴, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §186 S5-P159 세부 계획 — `nfs/nfs_subr.c` (D024, 정적 보조 함수·NeXT 수정, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §187 S5-P160 세부 계획 — `bsd/uipc_socket2.c` (D024, 스레드 select 캐시, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §188 S5-P161 세부 계획 — `specfs/fifo_vnodeops.c` (D024, 스레드 select 캐시·vn_devblocksize, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §189 S5-P162 세부 계획 — `bsd/kern/tty_pty.c` (D024, pty 표 지연 할당·스레드 select 캐시·POSIX, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §190 S5-P163 세부 계획 — `bsd/rpc/pmap_kgetport.c`·`bsd/rpc/pmap_prot.c` (커널용 `rpc/pmap_prot.h`, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §191 S5-P164 세부 계획 — `bsd/rpc/clnt_kudp.c` (D024, cred 참조 계수·getthetime, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §192 S5-P165 세부 계획 — `bsd/rpc/svc.c` (커널용 `rpc/svc.h`, 기록 객체 6 개 회귀 확인, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §193 S5-P166 세부 계획 — `bsd/nfs/nfs_common.c` (D024, NFSTSIZE·-1 uid/gid, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §194 S5-P167 세부 계획 — `bsd/kern/vfs_xxx.c` (D024, ustat 블록 단위 상수, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §195 S5-P168 세부 계획 — `bsd/kern/kern_xxx.c` (D024, RB_COMMAND·command 초기화, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §196 S5-P169 세부 계획 — `bsd/kern/mach_signal.c` (thread 의 uthread 필드 이름, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §197 S5-P170 세부 계획 — `bsd/kern/mach_process.c` (import 경로·`_uthread`, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §198 S5-P171 세부 계획 — `kern/ast.c` (D024, NeXTMach 기준 + Mach 3 식 ast_on, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §199 S5-P172 세부 계획 — `bsd/nfs/nfs_client.c` (D024, flag 인자·getthetime·NBC 크기, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-100-199.md](plans/RECONSTRUCTION_PLAN-100-199.md)
- §200 S5-P173 세부 계획 — `bsd/kern/kern_mman.c` (import·vm_map_entry 필드 이름, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §201 S5-P174 세부 계획 — `bsd/kern/kern_resource.c` (import·사용자 스택 주소, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §202 S5-P175 세부 계획 — `bsd/kern/kern_fork.c` (D024, POSIX 프로세스·u 영역 zone, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §203 S5-P176 세부 계획 — `bsd/kern/cmu_syscalls.c` (D024, table() 의 NeXT 변경, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §204 S5-P177 세부 계획 — `bsd/kern/kern_descrip.c` (D024, FPINPROGRESS 예약·재검사·POSIX 잠금, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §205 S5-P178 세부 계획 — `bsd/kern/kern_synch.c` (D024, continuation sleep, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §206 S5-P179 세부 계획 — `bsd/ufs/ufs_dsort.c` (고전 disksort·thread NULL 검사, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §207 S5-P180 세부 계획 — `bsd/ufs/ufs_subr.c` (bufstats 가변 배열·update getthetime, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §208 S5-P181 세부 계획 — `bsd/vfs/vfs_bio.c` (D024, vn_devblocksize·brelvp_wakeup·btrash, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §209 S5-P182 세부 계획 — `bsd/kern/uipc_socket.c` (mach/exception.h·POSIX EAGAIN·selthreadclear, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §210 보류 메모 — `bsd/kern/kern_exec.c` (분석만, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §211 S5-P185 세부 계획 — `bsd/kern/kern_proc.c` (D024, POSIX 프로세스 그룹·세션·posix_proc, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §212 S5-P186 세부 계획 — `bsd/kern/kern_prot.c` (D024, *_from_thread·POSIX setuid/setgid·setsid/setpgid, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §213 S5-P187 세부 계획 — `bsd/kern/kern_exit.c` (D024, continuation wait·waitpgrp·POSIX 세션, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §214 S5-P190 세부 계획 — `bsd/ufs/ufs_alloc.c` (D024, 실린더 그룹 byte swap·btodb 2 인자, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §215 S5-P191 세부 계획 — `bsd/ufs/ufs_inode.c` (D024, inode byte swap·inode_cache_clear·btodb 2 인자, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §216 S5-P194 세부 계획 — `bsd/ufs/ufs_vfsops.c` (D024, superblock byte swap·장치 블록 크기, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §217 S5-P195 세부 계획 — `bsd/ufs/ufs_vnodeops.c` (D024, 장치 블록 크기·POSIX·디렉터리 byte swap, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §218 S5-P196 세부 계획 — `bsd/ufs/ufs_dir.c` (D024, 디렉터리 블록 byte swap, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §219 S5-P197 세부 계획 — `uxkern/ux_exception.c` (D024 전면 작성, Mach 3 호환 포트 API, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §220 S5-P198 세부 계획 — `bsd/kern/subr_prf.c` (D024, stdarg·vlog·_printf, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §221 S5-P199 세부 계획 — `vm/vm_unix.c` (D024, Mach 3 u 영역·gc_control, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §222 S5-P202 세부 계획 — `bsd/specfs/spec_vfsops.c` (NeXTMach 원문 그대로, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §223 S5-P201 세부 계획 — `bsd/specfs/spec_vnodeops.c` (D024, set_blocksize·s_size 블록 크기·getthetime, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §224 S5-P203 세부 계획 — `bsd/specfs/spec_subr.c` (D024, set_blocksize, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §225 S5-P204 세부 계획 — `bsd/netinet/ip_input.c` (D024, MULTICAST·bootp.h·icmp_error 5 인자, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §226 S5-P206 세부 계획 — `rpc/bootparam_xdr.c`·`rpc/mountxdr.c`·`net/if_loop.c` (D024, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §227 S5-P207 세부 계획 — `next/ufs_machdep.c`·`next/dkbad.c` (NeXTMach 그대로, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §228 S5-P208 세부 계획 — physio·physstrat 객체 `bsd/kern/kern_physio.c` (NeXTMach 두 파일 조합, D024, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §229 S5-P212 세부 계획 — boot·unmount_all·kill_tasks·proc_shutdown·fd_shutdown 객체 `bsd/kern/kern_shutdown.c` (NeXTMach 두 파일 조합 + 작성, D024, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §230 S5-P214 세부 계획 — core() 객체 `bsd/kern/kern_core.c` (NeXTMach kern_sig.c 의 core + 작성, D024, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §231 S5-P215 세부 계획 — kern_sig 본체 `bsd/kern/kern_sig.c` (NeXTMach + POSIX·4.2 작성, D024, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §232 S5-P216 세부 계획 — `bsd/kern/init_main.c` (NeXTMach + main·init_task·lightning_bolt 작성, D024, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §233 S5-P218 세부 계획 — `bsd/kern/kern_clock.c` (NeXTMach + 4.2 작성, D024, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §234 S5-P219 세부 계획 — 나노초 타이머 객체 `kern/ns_timer.c` (전면 작성, D024, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §235 S5-P220 세부 계획 — `kern/mach_clock.c` (Mach4 + 4.2 작성, D024, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §236 S5-P221 세부 계획 — `rpc/pmap_krmt.c` (NeXTMach, pmap_krmtcall 제거, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §237 S5-P222 세부 계획 — uname 객체 `bsd/kern/kern_uname.c` (전면 작성, D024, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §238 S5-P223 세부 계획 — `kern/power.c` (전면 작성, D024, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §239 S5-P224 세부 계획 — `kern/miniMon.c` (전면 작성, D024, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §240 S5-P225 세부 계획 — i386 시스템 시계 `machdep/i386/machine_clock.c` (전면 작성, D024, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §241 S5-P226 세부 계획 — i386 `machdep/i386/machdep.c` (작성 + NeXTMach addupc, D024, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §242 S5-P227 세부 계획 — `vm/vnode_pager.c` (NeXTMach 원문 + 작성, D024, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §243 S5-P228 세부 계획 — `vm/vm_kern.c` (NeXTMach 원문 + Mach4 copyinmap + 작성, D024, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §244 S5-P229 세부 계획 — i386 `machdep/i386/io_prim.c` (전면 작성, D024, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-200-244.md](plans/RECONSTRUCTION_PLAN-200-244.md)
- §245 S5-P230 세부 계획 — `bsd/kern/tty.c` (NeXTMach 원문 + POSIX termios 작성, D024, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §246 S5-P231 세부 계획 — i386 `bsd/dev/i386/mem.c`(/dev/mem·kmem·null; 전면 작성, D024, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §247 S5-P232 세부 계획 — i386 `machdep/i386/in_cksum.c` (전면 작성, D024·D027, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §248 S5-P233 세부 계획 — i386 `machdep/i386/i386_init.c` (전면 작성 + getargs 계열, D024, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §249 S5-P234 세부 계획 — i386 `machdep/i386/pc_support/PCtimers.c` (전면 작성, D024·D027, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §250 S5-P235 세부 계획 — `bsd/netinet/ip_mroute.c` 멀티캐스트 라우팅 없는 판(스텁 3 개, 전면 작성, D024, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §251 S5-P236 세부 계획 — `bsd/netinet/igmp.c` (MULTICAST 1.x 꼴, 전면 작성, D024, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §252 S5-P237 세부 계획 — i386 `machdep/i386/pc_support/PCexception.c` (전면 작성, D024·D027, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §253 S5-P238 — machine_clock.c 재시도(plan 240 작업본 it8, 2026-10-03) — 보류 유지 → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §254 S5-P239 세부 계획 — i386 `machdep/i386/APM_i386.c` (전원 관리 PM*, 전면 작성, D024·D027, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §255 S5-P240 세부 계획 — i386 `machdep/i386/bios_asm.s`(`__bios32`, 첫 어셈블리 소스, 전면 작성, D024·D027, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §256 S5-P241 세부 계획 — `kern/callout.c`(callout 계열 14 기호, 전면 작성, D024·D027, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §257 S5-P242 세부 계획 — `kern/kdp.c`(원격 디버거 프로토콜 + UDP, 전면 작성, D024·D027, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §258 S5-P243 세부 계획 — i386 `machdep/i386/unix_signal.c` (sendsig·sigreturn·machine_exception, 작성 + NeXTMach 신호 로직, D024·D013, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §259 S5-P244 세부 계획 — i386 `machdep/i386/unix_startup.c` (startup_early·startup, 전면 작성, D024·D027, Darwin 은 구조만, 코딩 전, 2026-10-03) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §260 S5-P246 세부 계획 — `kern/mach_fat.c`(fatfile_getarch, 전면 작성, D024·D027, Darwin 은 구조만, 코딩 전, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §261 S5-P247 세부 계획 — `kern/mach_net.c`(IP 데이터그램의 Mach 메시지 전달, 전면 작성, D024·D027, Darwin 은 구조만, 코딩 전, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §262 S5-P248 세부 계획 — `kern/mach_loader.c`(Mach-O 적재, 전면 작성, D024·D027, Darwin 은 구조만, 코딩 전, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §263 S5-P249 세부 계획 — `kern/exception.c`(Mach4 원문 + 바이트가 요구하는 수정) 와 `ipc/ipc_mqueue.h` 원형 복원(코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §264 S5-P250 세부 계획 — `kern/ipc_kobject.c`(Mach4 원문 + 바이트가 요구하는 수정, 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §265 S5-P251 세부 계획 — `kern/ipc_mig.c`(Mach4 원문 + 구 IPC 진입점 작성) 와 `ipc/ipc_kmsg.h` 원형 2 개 복원(코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §266 S5-P252 세부 계획 — `ipc/ipc_mqueue.c`(Mach4 원문 + 바이트가 요구하는 수정, 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §267 S5-P253 세부 계획 — `ipc/ipc_init.c`(Mach4 원문 + 바이트가 요구하는 수정, 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §268 S5-P254 세부 계획 — `ipc/mach_msg.c`(Mach4 원문 + 바이트가 요구하는 수정) 와 `ipc/ipc_kmsg.h` 원형 2 개 복원(코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §269 S5-P256 세부 계획 — `ipc/ipc_kmsg.c`(Mach4 원문 + MACH_OLD_VM_COPY 등 바이트가 요구하는 수정) 와 `ipc/ipc_kmsg.h` ipc_kmsg_copyout_body 원형 복원(코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §270 S5-P260 세부 계획 — `bsd/kern/qsort.c`(참조 원문 없음, 원본 바이트로 작성 D024; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §271 S5-P261 세부 계획 — `bsd/ufs/ufs_byte_order.c`(참조 원문 없음, 원본 바이트로 작성 D024; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §272 S5-P262 세부 계획 — `machdep/i386/sys_machdep.c`(NeXTMach next/sys_machdep.c + resuba; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §273 S5-P263 세부 계획 — `machdep/i386/trap.c`(원본 바이트로 작성 D024, Darwin 구조·NeXTMach u 영역 관용구) 와 Darwin `machdep/i386/machdep_call.h` 채택(코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §274 S5-P264 세부 계획 — `machdep/i386/pcb.c`(D024·D027: 바이트가 요구하는 문장 = Darwin 0.1 pcb.c 의 문장; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §275 진행 메모 — `machdep/i386/pmap.c`(D029: Darwin 0.1 바탕 + 수정; 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §276 S5-P266 세부 계획 — `machdep/i386/cons.c`(NeXTMach next/cons.c + POSIX 제어 터미널 작성; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §277 S5-P267 세부 계획 — `machdep/i386/rtc.c`(Mach4 i386at/rtc.c 바탕 + 원본 바이트 수정; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §278 S5-P268 세부 계획 — `machdep/i386/kdasm.s`(Mach4 i386at/kdasm.S 바탕; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §279 S5-P269 세부 계획 — `bsd/nfs/nfs_server.c`(NeXTMach nfs/nfs_server.c 바탕; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §280 S5-P270 세부 계획 — 확정 P 객체 `bsd/nfs/nfs_subr.c` 의 끝 보완: rlock_timeout(작성; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §281 S5-P271 세부 계획 — `bsd/nfs/nfs_vfsops.c`(NeXTMach nfs/nfs_vfsops.c 바탕 + 원본 바이트 수정; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §282 S5-P272 세부 계획 — `bsd/nfs/nfs_vnodeops.c`(NeXTMach nfs/nfs_vnodeops.c 바탕 + 원본 바이트 수정; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §283 S5-P273 세부 계획 — `machdep/i386/ev.c`(이벤트 드라이버 기계 의존부, 원본 바이트에서 작성 D024·D027; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §284 S5-P274 세부 계획 — `driverkit/memcpy.c`(_IOCopyMemory, 원본 바이트에서 작성 D024·D027; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §285 S5-P275 세부 계획 — `driverkit/label_subr.c`(checksum16·check_label, 원본 바이트에서 작성 D024·D027, libDriver 빌드 플래그; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §286 S5-P276 세부 계획 — `driverkit/disk_label.c` + 작성 헤더 `driverkit/diskstruct.h`(원본 바이트에서 작성 D024·D027, libDriver 빌드 플래그; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §287 S5-P277 세부 계획 — `driverkit/audio_mulaw.c`(원본 바이트·데이터에서 작성 D024·D027, libDriver 빌드 플래그; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §288 S5-P278 세부 계획 — `driverkit/audio_peak.c`(원본 바이트에서 작성 D024·D027·D030, libDriver 빌드 플래그; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §289 S5-P279 세부 계획 — `driverkit/audio_mix.c`(원본 바이트에서 작성 D024·D027·D030, libDriver 빌드 플래그; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §290 S5-P280 세부 계획 — `driverkit/snd_reply.c`(원본 바이트에서 작성 D024·D027·D030) + `driverkit/snd_msgs.h`(NeXTMach nextdev/snd_msgs.h 바탕 + 수정); 코딩 전 — 스크래치 진단만, 2026-10-04 → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §291 S5-P281 세부 계획 — `bsd/kern/kern_exec.c`(NeXTMach bsd/kern_exec.c 바탕 + 원본 바이트 수정·작성; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §292 S5-P282 세부 계획 — `machdep/i386/start.s`(Darwin 0.1 원문 바탕, D029; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §293 S5-P283 세부 계획 — `driverkit/IOMallocLow.c`·`driverkit/machdepFuncs.c`(원본 바이트에서 작성 D024·D027·D030; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §294 S5-P284 세부 계획 — `driverkit/generalFuncs.c`(원본 바이트에서 작성 D024·D027·D030; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §295 S5-P285 진단 — `bsd/ufs/ufs_lockf.c`(lf_lockctl, 원본 바이트에서 작성 D024; 스크래치 진단만, 2026-10-04) — 보류 → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §296 S5-P286 진단 — 첫 ObjC 객체 `NXSpinLock.m`(libDriver Kernel/NXSpinLock.m; 스크래치 진단만, 2026-10-04) — 모듈 이름 방식 결정 대기 → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §297 S5-P287 세부 계획 — ObjC 빌드 경로(D031 “빌드 디렉터리 재현”)와 첫 객체 `NXSpinLock.m`(코딩 전, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §298 S5-P288 세부 계획 — `libDriver/Kernel/NXConditionLock.m`·`NXLock.m`(D024·D027·D030·D031; 코딩 전 — 스크래치 진단만, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §299 S5-P289 세부 계획 — `libDriver/Kernel/generalFuncsPrivate.m`(D024·D027·D030·D031) + l1_compare 의 메서드 없는 ObjC 모듈 처리(코딩 전, 2026-10-04) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §300 S5-P290 세부 계획 — libDriver ObjC 분류(진단)와 `Kernel/IONetbufQueue.m`·`Kernel/kernelDiskMethods.m`(D024·D027·D030·D031; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §301 S5-P291 세부 계획 — `Kernel/IOBufDevice.m`·`Kernel/IOEventSource.m`·`Kernel/KeyMap.m`(A)·`i386/IOVPCodeDisplay.m`(P)(D024·D027·D030·D031; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §302 S5-P292 세부 계획 — zerofill_check 의 ObjC 참조 섹션 배치(`--place-from-l1`)와 `i386/IOVPCodeDisplay.m`(P)(코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §303 S5-P293 세부 계획 — 커널 BSD 비공개 머리 6 개(작성, D030) + `Kernel/IOTokenRing.m`·`IODisplay.m`·`EventDriver.m`·`EventInput.m`·`EventIO.m`(D024·D027·D030·D031; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §304 S5-P294 세부 계획 — 절대 모듈 이름 빌드(D033, kr_run `ABSROOT`)와 첫 객체들(코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §305 S5-P295 세부 계획 — `src/driverkit/KernBus.m`(P)·`src/driverkit/KernDevice.m`(A)(D024·D027·D030·D033; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §306 S5-P296 세부 계획 — `src/driverkit/KernBusMemory.m`·`KernDeviceDescription.m`(D024·D027·D030·D033; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §307 S5-P297 세부 계획 — `libDriver/Kernel/SCSIGeneric.m`(D024·D027·D030·D031) + 객체별 빌드 정의 `-DMACH_USER_API`(코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §308 S5-P298 세부 계획 — `libDriver/IODirectDevice.m`(D024·D027·D030·D031; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §309 S5-P299 세부 계획 — `libDriver/IODeviceDescription.m`(D024·D027·D030·D031; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §310 S5-P300 세부 계획 — `libDriver/Kernel/IOEthernetDebugger.m` + 머리 `driverkit/IOEthernetPrivate.h`(D024·D027·D030·D031; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §311 S5-P301 세부 계획 — `libDriver/IOLogicalDisk.m` + 머리 `driverkit/SCSIDisk.h`(D024·D027·D030·D031; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §312 S5-P302 세부 계획 — `libDriver/Kernel/SCSIDiskPrivate.m` + 머리 `driverkit/SCSIDiskPrivate.h`·`SCSIDiskTypes.h`·`SCSIDiskThread.h`(D024·D027·D030·D031; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §313 S5-P303 진단 — `libDriver/IODisk.m`(결정 대기, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §314 S5-P304 세부 계획 — `libDriver/Kernel/SCSIDisk.m` + `nextdev_private/driverkit/SCSIDisk.h` 수정(D024·D027·D030·D031; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §315 S5-P305 — libDriver 객체별 빌드 꼴 `-DMACH_USER_API -UKERNEL_PRIVATE`(plan 307 확장; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §316 S5-P306 세부 계획 — `libDriver/IODiskPartition.m`(D024·D027·D030·D031·D032, plan 315 꼴; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §317 S5-P307 세부 계획 — `libDriver/volCheck.m`(D024·D027·D030·D031·D032, plan 315 꼴; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §318 S5-P308 세부 계획 — `libDriver/Kernel/SCSIDiskThread.m` + 머리 `driverkit/SCSIStructInlines.h`(D024·D027·D030·D031; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §319 S5-P309 세부 계획 — `libDriver/Kernel/IONetwork.m` 작성(D024·D027·D031; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §320 S5-P310 세부 계획 — `libDriver/Kernel/IOSCSIController.m`(D024·D027·D030·D031, plan 315 꼴; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-245-320.md](plans/RECONSTRUCTION_PLAN-245-320.md)
- §321 S5-P311 세부 계획 — `libDriver/IODevice.m`(D024·D027·D030·D031, plan 315 꼴; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §322 S5-P312 세부 계획 — `libDriver/Kernel/IOEthernet.m` 작성(D024·D027·D030·D031; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §323 S5-P313 세부 계획 — `libDriver/Kernel/IOConfigTable.m`(D024·D027·D030·D031·D035; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §324 S5-P314 세부 계획 — 커널 트리 `machdep/i386/swapgeneric.m`(D024·D027·D033·D035; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §325 S5-P315 세부 계획 — 커널 트리 `driverkit/i386/autoconf_i386.m`(D024·D027·D030·D033·D035; 코딩 전, 2026-10-05) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §326 S5-P316 세부 계획 — 커널 트리 `bsd/dev/i386/km.m`(D013·D024·D029·D033·D035·D037; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §327 S5-P317 세부 계획 — 커널 트리 `bsd/dev/i386/kmDevice.m`(D024·D027·D030·D032·D033·D035; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §328 S5-P318 세부 계획 — 커널 트리 `bsd/dev/SCSIDiskKern.m`(D024·D027·D030·D033; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §329 S5-P319 세부 계획 — 커널 트리 `bsd/dev/SCSIGenericKern.m`(D024·D027·D030·D033; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §330 S5-P320 세부 계획 — 커널 트리 `bsd/dev/i386/EventSrcPCKeyboard.m`(D024·D027·D030·D032·D033; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §331 S5-P321 세부 계획 — 커널 트리 `bsd/dev/i386/PCPointer.m`(D024·D027·D030·D033; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §332 S5-P322 세부 계획 — 커널 트리 `driverkit/autoconfCommon.m`(D024·D027·D030·D033; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §333 S5-P323 세부 계획 — 커널 트리 `driverkit/driverServerXXX.m`(D024·D027·D030·D033, D035 와 같은 지역 정의; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §334 S5-P324 세부 계획 — 커널 트리 `bsd/dev/vol.c`(D013·D029·D036·D038; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §335 S5-P325 세부 계획 — `dev/busvar.h` 를 NeXTMach 판으로(D039) + autoconfCommon 마무리(plan 332; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §336 S5-P326 세부 계획 — 커널 트리 `bsd/dev/i386/kmGraphics.m`(D024·D027·D030·D032·D033·D040; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §337 S5-P327 세부 계획 — 커널 트리 `bsd/dev/i386/BasicConsole.c`(D024·D027·D030·D035; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §338 S5-P328 세부 계획 — 커널 트리 `bsd/dev/i386/VGAConsole.c`(D024·D027·D030·D032, ohlfs12.h 는 D013·D021·D039 방식; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §339 S5-P329 세부 계획 — zerofill_check `--place-from-l1` 이 L1d 추정 배치를 받도록(D041) + kmGraphics 기록(plan 336; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §340 S5-P330 세부 계획 — 커널 트리 `bsd/dev/i386/kmLocalized.c`(D024·D027·D030; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §341 진행 메모 — 커널 트리 `bsd/dev/i386/FBConsole.c`(진단만, 07 아님; 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §342 S5-P331 세부 계획 — libDriver 오디오 9 모듈(`Kernel/IOAudio.m` 외 8; D024·D027·D030·D031·D032·D042·D043; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §343 S5-P332 세부 계획 — libDriver MIG 생성 C 3 개(EventServer.c·audioServer.c·audioReplyUser.c; D030·D017; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §344 S5-P333 세부 계획 — 커널 트리 `driverkit/driverServerServer.c`(MIG 생성, driverServer.defs 4.2 판; D024·D030·D017; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §345 S5-P334 세부 계획 — libDriver 버스·디스플레이 5 모듈(`eisa/IOEISADirectDevice.m`·`eisa/IOEISADeviceDescription.m`·`pcmcia/IOPCMCIADeviceDescription.m`·`pcmcia/IOPCMCIATuple.m`·`Kernel/IOSVGADisplay.m`) + 쓰는 Darwin·SDK 머리 채택(D024·D027·D030·D031; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §346 S5-P335 세부 계획 — 기록된 객체가 Darwin 대체 경로로 읽는 나머지 머리 25 개를 07 에 둠(자기 완결; D013·D021·D030; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §347 S5-P336 세부 계획 — libDriver `Kernel/IOFrameBufferDisplay.m`(D024·D027·D030·D031·D032; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §348 S5-P337 세부 계획 — 커널 MIG 서버 4 개(`mach/exc_server.c`·`mach_host_server.c`·`mach_port_server.c`·`mach_server.c`; 4.2 SDK .defs; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §349 S5-P338 세부 계획 — 커널 MIG 서버 `mach_debug/mach_debug_server.c`(처음 제안은 Darwin 0.1 판 — 아래 “349 수정 계획”(Mach4 바탕)으로 대체됨; D013·D022·D024; 코딩 전, 2026-10-06) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §350 S5-P339 세부 계획 — 커널 `kern/zalloc.c`(Mach4 바탕, D044·D022·D024; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §351 S5-P340 세부 계획 — 커널 MIG 출력 `kernserv/kern_server_handler.c`·`kern_server_reply_user.c`(4.2 SDK .defs; D022; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §352 S5-P341 세부 계획 — 커널 `kernserv/kern_server.c`(NeXTMach 바탕, D024·D013·D022; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §353·354 진단 메모(코딩 전, 2026-10-07) — `bsd/netinet/tcp_input.c`, `bsd/specfs/spec_vnodeops.c` → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §356 S5-P342 세부 계획 — 커널 ObjC 런타임 9 모듈(`objc/*.m`, `except.c`; D045·D046·D047·D030·D022; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §357 S5-P343 세부 계획 — 도구 `10_tools/reconstruction/stage_headers.py`: `components/` 의 Darwin 대응을 architecture·driverkit-1 로 한정(D046 참고 트리 objc-1 배제; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §358 S5-P344 세부 계획 — ObjC 런타임 클래스 모듈 `List.m`·`Protocol.m`(D047·D030; plan 356 과 같은 꼴; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §359 S5-P345 세부 계획 — ObjC 런타임 `HashTable.m`(D049 별도 디렉터리; D047·D030; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §360 S5-P346 세부 계획 — ObjC 런타임 남은 조각 `objc-globaltext.m`·`objc-msg.s`·zone 층(D047·D030·D024; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §361 S5-P347 세부 계획 — Mach 사용자 API 스텁 14 개(`mach/<routine>.c`, `mig -i`, `<routine>_EXTERNAL`; 4.2 SDK mach.defs; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §362 S5-P348 세부 계획 — libgcc `__muldi3`·`__udivdi3`(D050 참고 원문 확보; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §363 S5-P349 세부 계획 — `bsd/dev/i386/EventShmemLock.s`(+`.h`)·`bsd/dev/i386/kbd_entries.m`(D030·D032; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §364 S5-P350 세부 계획 — `machdep/i386/locore.s`(D029; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §365 진단 메모 — `machdep/i386/machine_clock.c` 남은 3 B(plan 240.1 이어서; 07 손대지 않음, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §366 S5-P351 세부 계획 — `bsd/netinet/in_bootp.c`(NeXTMach 바탕 + 작성, D013·D022·D024·D027; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §367 진단 메모 — `bsd/ufs/ufs_lockf.c`(plan 295 이어서, D052 Net/2 원문 확보 뒤; 07 손대지 않음) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §368 S5-P352 세부 계획 — `bsd/netinet/tcp_input.c`(4.3BSD-Net/2 바탕, D048·D013·D024; plan 353 이어서; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §369 진단 메모 — `bsd/dev/i386/FBConsole.c`(plan 341 이어서; 07 손대지 않음, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §370 S5-P353 세부 계획 — `bsd/specfs/spec_vnodeops.c`·`bsd/ufs/ufs_dir.c` 남은 레지스터 차이 해결(plan 354·355 이어서; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §371 진단 메모 — plan 370 방법(암시적 int ↔ void 반환형)을 남은 차이에 적용(07 손대지 않음, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §372 S5-P354 세부 계획 — `bsd/ufs/ufs_lockf.c`(Net/2 바탕 D052 + 작성 D024; plan 295·367 이어서; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §373 S5-P355 세부 계획 — `machdep/i386/pmap.c`(D029: Darwin 0.1 바탕 + 수정; plan 275 이어서; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-321-373.md](plans/RECONSTRUCTION_PLAN-321-373.md)
- §374 진단 메모 — plan 373 뒤 남은 레지스터·식 차이(07 손대지 않음, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §375 S5-P356 세부 계획 — `driverkit/libDriver/Kernel/devswAndVfssw.m`(D030 작성, Darwin 0.1 과 거의 같음; plan 364 조사 메모 이어서; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §376 S5-P357 세부 계획 — `driverkit/objc_support.m`(D054 ④, D030 꼴 작성; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §377 진단 메모 — `bsd/net/if_vtrip.c`(D054 ②, 이름 추정; 07 손대지 않음, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §378 진단 메모 — `bsd/swapfs/swapfs.c`(D054 ①, 이름 추정; 07 손대지 않음, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §379 S5-P358 세부 계획 — 커널 `bsd/dev/i386/FBConsole.c`(D024·D030, Darwin 0.1 바탕; plan 341·369·374 진단 이어서; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §380 진단 메모 — plan 379 뒤 남은 레지스터 차이(swapfs·vtrip·ip_output; 07 손대지 않음, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §381 S5-P359 세부 계획 — `bsd/net/if_vtrip.c`(D054 ②, 이름 추정, D024 작성) + `nextdev_private/bsd/net/tokensr.h` 4.2 꼴(plan 377·380 이어서; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §382 진단 메모 — `machdep/i386/machine_clock.c`(plan 365·380 이어서; 07 손대지 않음, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §383 S5-P360 세부 계획 — `bsd/netinet/ip_output.c` 루프 체크섬 저장(plan 175.1·380 이어서; D024 작성; 코딩 전, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §384 진단 메모 — plan 383 뒤 남은 둘(swapfs_mount·machine_clock; 07 손대지 않음, 2026-10-07) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §385 진단 메모 — 일치 객체를 증거로 쓰는 관용구 탐색과 machine_clock 의 RTL 추적(07 손대지 않음, 2026-10-07 밤) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §386 진단 메모 — machine_clock clock_timer_init: 원본 바이트를 내는 구조를 찾음, 남은 것은 레지스터 순서(07 손대지 않음, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §387 계획 — 잔여 둘의 다음 탐색(codex 영어 질의 kgmj50qsl·k6t2bclxs 취합; 코딩 전, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §388 S5-P361 세부 계획 — `bsd/swapfs/swapfs.c`(D054 ①, 이름 추정, D024 작성) 07 배치(plan 378·387 이어서; 코딩 전, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §389 진단 메모 — machine_clock clock_timer_init 잔여 1 바이트(복사 레지스터) 재탐색(07 손대지 않음, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §390 S5-P362 세부 계획 — `machdep/i386/machine_clock.c`(plan 240 작성, D024) 07 배치(plan 386·389 이어서; 코딩 전, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §391 진단 메모 — 마지막 미기록 구간 [0x15a628, 0x15a67c) 84 B(D054 ③; 사용자 지시로 다룸; 07 손대지 않음, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §392 S5-P363 세부 계획 — D056: [0x15a628, 0x15a67c) 84 B 를 07 `kern/ipc_xxx.c` 끝에 붙여 ipc_xxx 객체를 [0x15a39c, 0x15a67c) 로 다시 기록(코딩 전, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §393 S6-1 세부 계획 — L2 링크(사용자 지시 2026-10-08 "L2 링크 작업을 진행합니다"; 코딩 전) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §394 S6-2 세부 계획 — D057: 현재 07 로 전체 재빌드(L0)와 객체별 L1 재판정, 링크 입력 확정(코딩 전, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §395 S6-3 세부 계획 — L0 자족 빌드의 남은 틈 둘: SDK `mach-o/fat.h` 들이기, `PCKeymap.c` 작성본 선택(plan 394 항목 18; 코딩 전, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §396 S6-4 세부 계획 — L2-A: 링크 입력의 빈 곳 찾기(원본 절별 배정·기호 대조; 빌드 없음, 코딩 전, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §397 S6-5 세부 계획 — L2-B: 링크 입력의 빈 곳 메우기(구간별 출처 정하기, 링커 규칙 탐침, 데이터만 있는 객체 작성; 코딩 전, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §398 S6-6 세부 계획 — L2-B 07 반영: 데이터만 있는 객체 17 과 기존 객체 8 고침(plan 397·D058; 코딩 전, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §399 S6-7 세부 계획 — L2 시험 링크(진단; 실제 `__common` 배치를 얻어 B5 를 정하기 위함, 07 변경 없음; 코딩 전, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §400 S6-8 세부 계획 — B5: 원본 공통 기호 25 개의 정의(07 고침; plan 399 항목 7·D059; 코딩 전, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §401 S6-9 세부 계획 — B5b: 공통 기호 어긋남 5 개 고침(plan 399 항목 9; 코딩 전, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §402 S6-10 세부 계획 — L2 링크 마무리: `strip -x` 단계와 도구 등록(코딩 전, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §403 진단 메모 — L3(부팅) 확인 방법 조사(07·기록 변경 없음, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §404 S6-11 세부 계획 — D061: 이번에 넣은 Darwin·Mach4 줄에 고지 붙이기(주석·기록만; 코딩 전, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §405 S7-1 세부 계획 — L3 준비: 07 에서 만든 커널로 QEMU(i386) 부팅 시험 준비(부팅은 하지 않음; 코딩 전, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §406 S7-2 세부 계획 — L3 부팅 시험(QEMU i386; 사용자 시작 확인 뒤 실행, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §407 S7-3 세부 계획 — 기록 공백 보완: `Event.defs`·`audio.defs` 의 PROVENANCE·MODIFICATIONS 행(기록만, 07 코드·빌드 변경 없음; 코딩 전, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §408 S7-4 세부 계획 — x86 기록 마무리: 등급 P 70 객체의 링크 배치 증명과 재판정 규칙, `STATUS.md` 갱신(07·빌드 변경 없음; 코딩 전, 2026-10-08) → [plans/RECONSTRUCTION_PLAN-374-408.md](plans/RECONSTRUCTION_PLAN-374-408.md)
- §409 M0-1 세부 계획 — m68k·SPARC 사전 측정: 실기 교차 도구 확인과 1997 i386 빌드 동일성 측정(07·x86 기록·도구 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §410 M1 세부 계획 — D065: i386 mk-183.34 조각 보관과 판 차이 후보 12 객체의 원인 확인(07·x86 표 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §411 M0-5 세부 계획 — m68k 용 도구 확장 1: 빅엔디언 재배치 읽기(`macho_obj.py`)와 m68k L1 비교(`l1_compare.py`)(07 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §412 M0-3 세부 계획 — m68k ABI 탐침: C·Objective-C·어셈블리·MIG 를 `cc-744.13 -arch m68k` 로 컴파일하고 목적 파일 검사(07·기존 탐침·도구 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §413 M0-2 세부 계획 — m68k: `cc-744.13` 과 1997 원본 m68k 컴파일러의 코드 동일성 측정(07·x86 표·기존 도구 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §414 M0-2 후속 — §413 의 m68k 차이 원인 분리: 플래그 격자, 머리 구조 차이, 명령 수준 분류(07·x86 표·기존 도구 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §415 M2-1 세부 계획 — m68k 원본 `__TEXT,__text` 의 객체 후보 지도: 외부 기호를 x86 재빌드 객체에 대응(07·기존 도구·표 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §416 M2-2 세부 계획 — m68k `__text` 구간 경계: 이름 없는 함수 진입점과 참조로 정적 함수를 객체에 귀속(07·기존 도구·표 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §417 M2-3 세부 계획 — 자료 절 표로만 쓰이는 정적 함수의 귀속과 미결정 경계 재판정(07·기존 도구·표 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §418 M2-4 세부 계획 — 자료 절이 링크 순서를 따른다는 관찰로 코드 참조 자료 항목의 소유를 넓히고 미결정 경계 재판정(07·기존 도구·표 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §419 M2-5 세부 계획 — m68k 자료 절(`__data`·`__const`) 객체 지도, `__cstring`·`__bss`·`__common` 관찰(07·기존 도구·표 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §420 M2-6 세부 계획 — m68k 전용(대응 없는) `__text` 구간을 NeXTMach 소스 파일 후보로 나누기(07·기존 도구·표 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §421 M2-7 세부 계획 — 갈라진 x86 객체 13 과 이웃 흡수 후보 16 을 NeXTMach 파일 단위로 다시 묶기(07·기존 도구·표 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §422 M2-8 세부 계획 — m68k 원본 안의 libcc 구성원 후보를 L1 로 판정(07·기존 도구·표 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §423 M2-9 세부 계획 — m68k 객체 후보 목록 통합과 분모(07·기존 도구·표 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §424 M2-10 세부 계획 — m68k 함수 목록과 분모: 진입점마다 도달 분석으로 함수 범위 확인(07·기존 도구·표 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §425 M3-1 세부 계획 — m68k 구성 가설 `DRIVERKIT 0`(→ `MACH_SLOCKS 0`)을 재컴파일로 시험(07·기존 표 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §426 M3-2 세부 계획 — m68k `machparam.h` 가 인라인 spl 을 가져왔다는 가설을 재컴파일로 시험(07·기존 표 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §427 M3-3 세부 계획 — m68k 구성 가설 `GDB 1` 을 재컴파일로 시험(07·기존 표 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §428 M3-4 세부 계획 — 46 객체 중 남은 4 NOT_MATCH 의 명령 수준 진단(07·기존 표 변경 없음; 진단만, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §429 M3-5 세부 계획 — 지금까지의 m68k 구성으로 이름 대응 공통부 208 객체를 컴파일·대조(07·기존 표 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §430 M3-6 세부 계획 — m68k `machdep` 머리를 시험 스테이징에 두고 공통부 120 객체를 컴파일·대조(07 변경 없음; 측정만, 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §431 M3-7 세부 계획 — §430 의 깨끗한 집합 중 다른 27 객체(외부 구간 41)의 명령 수준 진단(07 변경 없음; 진단만, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §432 M3-8 세부 계획 — m68k 구성 `MACHINE_AST`(pcb +0x54 비트 0x10)와 `SIMPLE_CLOCK 1` 을 시험 스테이징에서 재컴파일로 시험(07 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §433 M3-9 세부 계획 — m68k 구성·머리 후보를 D068 의 덮어쓰기 트리 `07_kernel/v183.34/m68k/` 에 넣고 같은 결과를 재현(x86 트리 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §434 M3-10 세부 계획 — m68k 생성물(구성 머리·MIG 출력)의 재생성 명령과 해시(07 코드 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §435 M3-11 세부 계획 — D070: `subr_kudp`·`if_venip` 의 m68k 판이 `<machine/spl.h>` 를 가져오게 해 인라인 spl 회복(x86 트리 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §436 M3-12 세부 계획 — §435 뒤 깨끗한 NOT_MATCH 중 원인을 아직 진단하지 않은 객체의 명령 수준 진단(07 변경 없음; 진단만, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-409-436.md](plans/RECONSTRUCTION_PLAN-409-436.md)
- §437 M3-13 세부 계획 — m68k `_panic` 의 ROM Monitor 줄을 덮어쓰기 소스로 시험(x86 트리 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §438 M3-14 세부 계획 — m68k 구성 값 전체 재확인과 `KERNOBJC 0` 시험(x86 트리 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §439 M3-15 세부 계획 — 다시 만든 m68k 객체로 §418 의 미결정 경계 판정(07 변경 없음; 표는 새 판으로; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §440 M3-16 세부 계획 — 경계 규칙 4(a 쪽 끝 함수 + b 쪽 첫 바이트의 맞닿음)로 k=130 다시 판정(사용자 지시 "진행합니다"; 07 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §441 M3-17 세부 계획 — m68k `need_ast` 의 정의 자리와 `_hardclock` 의 `_clock_value` 경로(조사·결정 대기; 07 변경 없음, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §442 M3-18 세부 계획 — m68k 커널 비공개 레지스터 색인(`PC`·`SP`·`PS`·`R0`·`R1`)과 남은 컴파일 실패 3 개(조사·결정 대기; 07 변경 없음, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §443 M3-19 세부 계획 — M3 끝 조건 점검: 덮어쓰기 구조체 오프셋 탐침과 근거 집계(07 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §444 M5-1 세부 계획 — m68k `mach_process.c`·`kern_exec.c` 의 PC 쓰기를 SDK `PCH`/`PCL` 로 작성(D024; x86 트리 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §445 M5-2 세부 계획 — m68k PMON 1: `kern_exec` 의 `pmonlogexec` 호출(D024; x86 트리 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §446 M5-3 세부 계획 — m68k PMON 2: `vm_fault` 의 사건 마스크 누적과 `pmonlogevent`(D024; x86 트리 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §447 M5-4 세부 계획 — m68k PMON 2b: `vm_pageout_scan` 의 두 기록 자리(D024; x86 트리 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §448 M5-5 세부 계획 — m68k `ns_timer.c`: `ns_div`·`ns_div_val` 의 68020 나눗셈 판(D024; x86 트리 변경 없음; 코딩 전, 2026-10-09) → [plans/RECONSTRUCTION_PLAN-448-469.md](plans/RECONSTRUCTION_PLAN-448-469.md)
- §449 M5-6 세부 계획 — m68k `ufs_vnodeops`·`ufs_inode` 에서 i386 바이트 교환 빼기(NeXTMach 꼴 복원; x86 트리 변경 없음; 코딩 전, 2026-10-10) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §450 M5-7 세부 계획 — m68k `ufs_vfsops`: i386 바이트 교환 7 문장 빼기와 `mountfs` 프레임 자리 메움 크기(x86 트리 변경 없음; 코딩 전, 2026-10-10) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §451 M5-8 세부 계획 — m68k `ufs_dir`: 디렉터리 바이트 교환을 매크로로 지우고 NeXTMach `brelse()` 되살리기(x86 트리 변경 없음; 코딩 전, 2026-10-10) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §452 M5-9 세부 계획 — m68k `ufs_alloc`: 실린더 그룹 바이트 교환과 `blkpref` 의 큰 끝 읽기를 빼고 NeXTMach 검사 꼴 되살리기(x86 트리 변경 없음; 코딩 전, 2026-10-10) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §453 M5-10 세부 계획 — m68k `kern_shutdown`: `boot()` 의 `us_spin` 을 SDK `DELAY` 로(x86 트리 변경 없음; 코딩 전, 2026-10-15) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §454 M5-11 세부 계획 — m68k `init_main`: Objective-C·`kmEnableAnimation`·`autoconf`·`setconf` 빼기, `ns_timer_init`·`softint_th` 스레드 넣기(x86 트리 변경 없음; 코딩 전, 2026-10-15) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §455 M5-12 세부 계획 — m68k `kern_clock`: `hardclock` 의 `SIMPLE_CLOCK` 블록(`clock_value`·`last_hardclock`·64 비트 나눗셈, `tick` → `myticks`)(x86 트리 변경 없음; 코딩 전, 2026-10-15) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §456 M5-13 세부 계획 — m68k `kern_uname`: `machine` 필드를 `machine_type` 점프 표로(x86 트리 변경 없음; 코딩 전, 2026-10-15) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §457 M5-14 세부 계획 — m68k `ufs_dsort`: 고전 `disksort` 빼기와 NeXTMach `spldma()` 되살리기(x86 트리 변경 없음; 코딩 전, 2026-10-15) → [plans/RECONSTRUCTION_PLAN-437-457.md](plans/RECONSTRUCTION_PLAN-437-457.md)
- §458 M5-15 세부 계획 — m68k `in_pcb`: MULTICAST 블록의 `ifp` 꼴(작성 블록의 소스 꼴)과 범용 변형 시험 도구(x86 트리 변경 없음; 코딩 전, 2026-10-15) → [plans/RECONSTRUCTION_PLAN-448-469.md](plans/RECONSTRUCTION_PLAN-448-469.md)
- §459 M5-16 세부 계획 — m68k `ip_output`: 레지스터 배정 차이의 소스 꼴 찾기(변형 시험; x86 트리 변경 없음; 코딩 전, 2026-10-15) → [plans/RECONSTRUCTION_PLAN-448-469.md](plans/RECONSTRUCTION_PLAN-448-469.md)
- §460 M5-17 세부 계획 — m68k `vm_kern`: `kmem_alloc_prim` 의 넷째 인자 `find_space`(x86 트리 변경 없음; 코딩 전, 2026-10-16) → [plans/RECONSTRUCTION_PLAN-448-469.md](plans/RECONSTRUCTION_PLAN-448-469.md)
- §461 M5-18 세부 계획 — m68k `ip_icmp`: `icmp_sendMaskPacket` 의 마스크 대입·시험 꼴(x86 트리 변경 없음; 코딩 전, 2026-10-16) → [plans/RECONSTRUCTION_PLAN-448-469.md](plans/RECONSTRUCTION_PLAN-448-469.md)
- §462 M5-19 세부 계획 — m68k `vfs_dnlc`: 큐 도우미 넷을 `static inline` 으로(x86 트리 변경 없음; 코딩 전, 2026-10-16) → [plans/RECONSTRUCTION_PLAN-448-469.md](plans/RECONSTRUCTION_PLAN-448-469.md)
- §463 M5-20 세부 계획 — m68k `tcp_input`: `ti_len` 의 `htons` 재대입과 `tcp_mss` 의 `offer` 비교 꼴(x86 트리 변경 없음; 코딩 전, 2026-10-16) → [plans/RECONSTRUCTION_PLAN-448-469.md](plans/RECONSTRUCTION_PLAN-448-469.md)
- §464 M5-21 세부 계획 — 코드가 맞은 m68k 16 객체의 bss 자리: `zerofill_check.py` 를 m68k 로 넓혀 "reference-inferred" 판정(07 변경 없음; 코딩 전, 2026-10-16) → [plans/RECONSTRUCTION_PLAN-448-469.md](plans/RECONSTRUCTION_PLAN-448-469.md)
- §465 M5-22 세부 계획 — 코드 차이가 작은 m68k 4 객체(`kern_fork`·`kalloc`·`vm_pager`·`nfs_client`)의 소스 꼴 변형 시험(07 변경 없음; 코딩 전, 2026-10-16) → [plans/RECONSTRUCTION_PLAN-448-469.md](plans/RECONSTRUCTION_PLAN-448-469.md)
- §466 M5-23 세부 계획 — m68k `kdp`: `kdp_regions` 응답의 영역 상수(07 변경은 m68k 덮어쓰기; 코딩 전, 2026-10-16) → [plans/RECONSTRUCTION_PLAN-448-469.md](plans/RECONSTRUCTION_PLAN-448-469.md)
- §467 M5-24 세부 계획 — m68k `nfs_subr`(함수 순서)·`nfs_vfsops`(쓰이지 않는 static `hostpath`): -O2/-O3 출력 차이(코딩 전, 2026-10-16) → [plans/RECONSTRUCTION_PLAN-448-469.md](plans/RECONSTRUCTION_PLAN-448-469.md)
- §468 M5-25 세부 계획 — m68k `ns_timer`: 콜아웃 큐 작성(사용자 선택 "(나)", §448.2; 코딩 전, 2026-10-16) → [plans/RECONSTRUCTION_PLAN-448-469.md](plans/RECONSTRUCTION_PLAN-448-469.md)
- §469 M5-26 세부 계획 — m68k `ns_timer` 남은 여섯 함수: `sched_usec_elapsed`(나눗셈)·`microtime`·`microboot`·`us_timeout`·`us_abstimeout`·`us_untimeout`(코딩 전, 2026-10-16) → [plans/RECONSTRUCTION_PLAN-448-469.md](plans/RECONSTRUCTION_PLAN-448-469.md)
- §470 M5-27 세부 계획 — 코드 차이가 남은 m68k 19 객체의 현재 상태 조사(survey; 07 변경 없음; 코딩 전, 2026-10-16) → [plans/RECONSTRUCTION_PLAN-470-482.md](plans/RECONSTRUCTION_PLAN-470-482.md)
- §471 M5-28 세부 계획 — m68k `kern_exit`(`od_unlock_check`)·`kern_proc`(`alloc_posix_proc`)·`kalloc`(`realloc` 비교 꼴)(코딩 전, 2026-10-16) → [plans/RECONSTRUCTION_PLAN-470-482.md](plans/RECONSTRUCTION_PLAN-470-482.md)
- §472 M5-29 세부 계획 — m68k `mfs_prim`(`mfs_map_size` 의 double 계산)·`cmu_syscalls`(`table` 의 스택 정리 자리)(코딩 전, 2026-10-16) → [plans/RECONSTRUCTION_PLAN-470-482.md](plans/RECONSTRUCTION_PLAN-470-482.md)
- §473 M5-30 세부 계획 — m68k `time_stamp`(`event_set_ts`)·`mach_clock`(`time_of_boot`·`service_timer` 자리)(코딩 전, 2026-10-16) → [plans/RECONSTRUCTION_PLAN-470-482.md](plans/RECONSTRUCTION_PLAN-470-482.md)
- §474 M5-31 세부 계획 — m68k `igmp`: `IGMP_RANDOM_DELAY` 덧셈 순서와 `igmp_fasttimo` 의 멀티캐스트 순회 함수(코딩 전, 2026-10-16) → [plans/RECONSTRUCTION_PLAN-470-482.md](plans/RECONSTRUCTION_PLAN-470-482.md)
- §475 M5-32 세부 계획 — m68k `kern_fork`(`switch_unix_context` 의 주소 묶음)·`nfs_client`(`nfs_attrcache_va` 의 레지스터) 2 차 변형 시험(07 변경 없음; 코딩 전, 2026-10-16) → [plans/RECONSTRUCTION_PLAN-470-482.md](plans/RECONSTRUCTION_PLAN-470-482.md)
- §476 M5-33 세부 계획 — m68k `ipc_mig` `msg_rpc` 의 레지스터 배정(`map` 이 a5 에 있는가)(07 변경 없음; 코딩 전, 2026-10-17) → [plans/RECONSTRUCTION_PLAN-470-482.md](plans/RECONSTRUCTION_PLAN-470-482.md)
- §477 M5-34 세부 계획 — m68k `nfs_client` `nfs_attrcache_va` 의 반환형(`void`)(07 변경 없음; 코딩 전, 2026-10-17) → [plans/RECONSTRUCTION_PLAN-470-482.md](plans/RECONSTRUCTION_PLAN-470-482.md)
- §478 M5-35 세부 계획 — m68k `ufs_subr` `bufstats` 의 `counts` 크기(상수 대 가변 길이 배열)(07 변경 없음; 코딩 전, 2026-10-23) → [plans/RECONSTRUCTION_PLAN-470-482.md](plans/RECONSTRUCTION_PLAN-470-482.md)
- §479 M5-36 세부 계획 — m68k `mach_net` `netipc_listen` 의 최적화 해제(`#pragma CC_OPT_OFF`)(07 변경 없음; 코딩 전, 2026-10-23) → [plans/RECONSTRUCTION_PLAN-470-482.md](plans/RECONSTRUCTION_PLAN-470-482.md)
- §480 M5-37 세부 계획 — m68k `netif`: 정적 함수 자리·`if_ioctl` 의 `if_control` 직접 호출·`if_attach` 의 hostid 블록(07 변경 없음; 코딩 전, 2026-10-23) → [plans/RECONSTRUCTION_PLAN-470-482.md](plans/RECONSTRUCTION_PLAN-470-482.md)
- §481 M5-38 세부 계획 — m68k `miniMon`: 디버거 잠금 호출·`mm_getline` 자리·명령 고리 꼴(07 변경 없음; 코딩 전, 2026-10-23) → [plans/RECONSTRUCTION_PLAN-470-482.md](plans/RECONSTRUCTION_PLAN-470-482.md)
- §482 M5-39 세부 계획 — m68k `miniMon` `safe_prf` 의 레지스터 하나(d1/d0) 진단 변형(07 변경 없음; 코딩 전, 2026-10-23) → [plans/RECONSTRUCTION_PLAN-470-482.md](plans/RECONSTRUCTION_PLAN-470-482.md)
- §483 M5-40 세부 계획 — m68k `kdp_udp`: `kdp_handler`·`kdp_connection_wait`·`kdp_send_exception` 를 인라인하지 않는 꼴(07 변경 없음; 코딩 전, 2026-10-23) → [plans/RECONSTRUCTION_PLAN-483-494.md](plans/RECONSTRUCTION_PLAN-483-494.md)
- §484 M5-41 세부 계획 — m68k `callout`: 인라인하지 않는 도우미 셋의 자리와 `callout_thread` 의 자리(07 변경 없음; 코딩 전, 2026-10-23) → [plans/RECONSTRUCTION_PLAN-483-494.md](plans/RECONSTRUCTION_PLAN-483-494.md)
- §485 M5-42 세부 계획 — m68k `callout` 남은 둘: `calloutEntryRemove` 의 꼬리 합치기와 경고 없는 `callout_wakeup` 인라인(07 변경 없음; 코딩 전, 2026-10-23) → [plans/RECONSTRUCTION_PLAN-483-494.md](plans/RECONSTRUCTION_PLAN-483-494.md)
- §486 M5-43 세부 계획 — m68k `tty`: `ttyblkin` 의 문자 인자 꼴과 `ttread` 의 `TS_TBLOCK` 시험 꼴(07 변경 없음; 코딩 전, 2026-10-23) → [plans/RECONSTRUCTION_PLAN-483-494.md](plans/RECONSTRUCTION_PLAN-483-494.md)
- §487 M5-44 세부 계획 — m68k `tty` `ttread`: `ttbreakc` 의 0 확장 꼴과 `timing` 의 레지스터 배정(07 변경 없음; 코딩 전, 2026-10-23) → [plans/RECONSTRUCTION_PLAN-483-494.md](plans/RECONSTRUCTION_PLAN-483-494.md)
- §488 M5-45 세부 계획 — m68k `tty`: `0377` 비교의 부호 없는 꼴(07 변경 없음; 코딩 전, 2026-10-23) → [plans/RECONSTRUCTION_PLAN-483-494.md](plans/RECONSTRUCTION_PLAN-483-494.md)
- §489 M5-46 세부 계획 — m68k `nfs_client` `nfs_attrcache_va`: `void` 로 선언된 `bcopy` 의 명시 호출(07 변경 없음; 코딩 전, 2026-10-23) → [plans/RECONSTRUCTION_PLAN-483-494.md](plans/RECONSTRUCTION_PLAN-483-494.md)
- §490 M5-47 세부 계획 — m68k `swapfs` 1 차 진단: `static inline` 열 개를 일반 `static` 으로(07 변경 없음; 코딩 전, 2026-10-23) → [plans/RECONSTRUCTION_PLAN-483-494.md](plans/RECONSTRUCTION_PLAN-483-494.md)
- §491 M5-48 세부 계획 — m68k `swapfs` 구조 맞추기: 함수 순서·`inline`·새 정적 함수 둘·매개변수 순서·비교 꼴(07 변경 없음; 코딩 전, 2026-10-23) → [plans/RECONSTRUCTION_PLAN-483-494.md](plans/RECONSTRUCTION_PLAN-483-494.md)
- §492 M5-49 세부 계획 — m68k `swapfs` 남은 넷(`alloc` 인자 꼴·`pagein` 꼬리·`unlock`·`setsysent`) 진단(07 변경 없음; 코딩 전, 2026-10-23) → [plans/RECONSTRUCTION_PLAN-483-494.md](plans/RECONSTRUCTION_PLAN-483-494.md)
- §493 M5-50 세부 계획 — m68k `swapfs`: `pagein` 의 `#if m68k` 꼴, `unlock` 의 다른 꼴, 합친 꼴(07 변경 없음; 코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-483-494.md](plans/RECONSTRUCTION_PLAN-483-494.md)
- §494 M5-51 D102 구현 계획 — m68k `swapfs` 부분 개선(07 본 파일 `swapfs.c` + x86 전체 재빌드 s6ll; 코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-483-494.md](plans/RECONSTRUCTION_PLAN-483-494.md)
- §495 M4-1 세부 계획 — m68k 머신 의존부 목록화와 작업 순서(07 변경 없음; 코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-495-508.md](plans/RECONSTRUCTION_PLAN-495-508.md)
- §496 M4-2 세부 계획 — m68k 전용 C 파일의 컴파일 경로 진단(작은 `next/` 넷; 07 변경 없음; 코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-495-508.md](plans/RECONSTRUCTION_PLAN-495-508.md)
- §497 M4-3 D103 구현 계획 — 07 `src/machdep/m68k` 의 첫 세 파일(`checksum_16.c`·`dkbad.c`·`ufs_machdep.c`; 코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-495-508.md](plans/RECONSTRUCTION_PLAN-495-508.md)
- §498 M4-4 세부 계획 — 남은 첫 대상 C 15 개의 머리 공백표와 M5 객체 꼬리 확인(진단; 07·도구 동작 변경 없음; 코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-495-508.md](plans/RECONSTRUCTION_PLAN-495-508.md)
- §499 M4-5 세부 계획 — 07 에 같은 이름 소스가 있는 넷(`mem`·`cons`·`vm_unix`·`in_bootp`)의 m68k 컴파일 진단(07 변경 없음; 코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-495-508.md](plans/RECONSTRUCTION_PLAN-495-508.md)
- §500 M4-6 세부 계획 — `vm_unix` 를 07 변경 없이 m68k M4 확정 객체로 받아들이고 M4 상태표를 만듦(코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-495-508.md](plans/RECONSTRUCTION_PLAN-495-508.md)
- §501 M4-7 세부 계획 — `cons` 의 `_cnopen` 차이 진단: 비 POSIX 갈래의 `SCTTY` 설정(07 변경 없음; 코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-495-508.md](plans/RECONSTRUCTION_PLAN-495-508.md)
- §502 M4-8 구현 계획 — 07 `src/machdep/m68k/cons.c`(x86 `cons.c` + 작성 한 줄; D103·D024; 코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-495-508.md](plans/RECONSTRUCTION_PLAN-495-508.md)
- §503 M4-9 세부 계획 — 머리 공급 방식 진단(`bus`·`nbic`·`next_table`; 07 변경 없음; 코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-495-508.md](plans/RECONSTRUCTION_PLAN-495-508.md)
- §504 M4-10 구현 계획 — 07 `src/machdep/m68k/bus.c`(NeXTMach `nextdev/bus.c` + include 한 줄 고침; D103·D104; 코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-495-508.md](plans/RECONSTRUCTION_PLAN-495-508.md)
- §505 M4-11 세부 계획 — `nbic` 의 1997 년 꼴 진단(`nbic_bus_enable` 작성 + `nbic_configure` 고침; 07 변경 없음; 코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-495-508.md](plans/RECONSTRUCTION_PLAN-495-508.md)
- §506 M4-12 D105 구현 계획 — 07 `src/machdep/m68k/nbic.c` 와 `07_kernel/nextmach/next/bmap.h`(코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-495-508.md](plans/RECONSTRUCTION_PLAN-495-508.md)
- §507 M4-13 세부 계획 — `next_table` 의 1997 년 꼴 진단(07 변경 없음; 코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-495-508.md](plans/RECONSTRUCTION_PLAN-495-508.md)
- §508 M4-14 D106 구현 계획 — 07 `src/machdep/m68k/next_table.c`(코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-495-508.md](plans/RECONSTRUCTION_PLAN-495-508.md)
- §509 M4-15 세부 계획 — `mem` 의 1997 년 꼴 진단(07 변경 없음; 코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-509-523.md](plans/RECONSTRUCTION_PLAN-509-523.md)
- §510 M4-16 D107 확인과 구현 계획 — 07 `src/machdep/m68k/mem.c` 와 NeXTMach 머리 둘(코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-509-523.md](plans/RECONSTRUCTION_PLAN-509-523.md)
- §511 M4-17 세부 계획 — 어셈블리 경로 첫 시험: NeXTMach `next/libc.s` 한 객체(07 변경 없음; 도구 확장; 코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-509-523.md](plans/RECONSTRUCTION_PLAN-509-523.md)
- §512 M4-18 D108 확인과 구현 계획 — 07 `src/machdep/m68k/libc.s` 와 `07_kernel/nextmach/next/cframe.h`(코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-509-523.md](plans/RECONSTRUCTION_PLAN-509-523.md)
- §513 M4-19 세부 계획 — 어셈블리 둘째 단위 `nextdev/monitor.s` 진단(07 변경 없음; 코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-509-523.md](plans/RECONSTRUCTION_PLAN-509-523.md)
- §514 M4-20 D109 확인과 구현 계획 — 07 `src/machdep/m68k/monitor.s` 와 NeXTMach 머리 둘(코딩 전, 2026-10-24) → [plans/RECONSTRUCTION_PLAN-509-523.md](plans/RECONSTRUCTION_PLAN-509-523.md)
- §515 M4-21 세부 계획 — `next/machargs.c` 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-509-523.md](plans/RECONSTRUCTION_PLAN-509-523.md)
- §516 M4-22 세부 계획 — `getargs` 의 1997 덩이를 넣은 변형 D 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-509-523.md](plans/RECONSTRUCTION_PLAN-509-523.md)
- §517 M4-23 D110 구현 계획 — 07 `src/machdep/m68k/machargs.c`, m68k 구성 머리 다섯, NeXTMach `next/event_meter.h`(코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-509-523.md](plans/RECONSTRUCTION_PLAN-509-523.md)
- §518 M4-24 세부 계획 — `in_cksum`(C)과 `oc_cksum`(어셈블리) 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-509-523.md](plans/RECONSTRUCTION_PLAN-509-523.md)
- §519 M4-25 세부 계획 — 사용자 꼴(한 파일 + 최상위 `asm`, 프로토타입) 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-509-523.md](plans/RECONSTRUCTION_PLAN-509-523.md)
- §520 M4-26 D111 구현 계획 — 07 `src/machdep/m68k/in_cksum.c`(코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-509-523.md](plans/RECONSTRUCTION_PLAN-509-523.md)
- §521 M4-27 세부 계획 — `nextif/in_bootp.c` 의 NeXTMach 판 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-509-523.md](plans/RECONSTRUCTION_PLAN-509-523.md)
- §522 M4-28 세부 계획 — 조합 변형 M 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-509-523.md](plans/RECONSTRUCTION_PLAN-509-523.md)
- §523 M4-29 D112 구현 계획 — 07 `src/machdep/m68k/in_bootp.c`(코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-509-523.md](plans/RECONSTRUCTION_PLAN-509-523.md)
- §524 M4-30 세부 계획 — `nextdev/np.c` 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-524-549.md](plans/RECONSTRUCTION_PLAN-524-549.md)
- §525 M4-31 세부 계획 — `next/autoconf.c` 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-525-538.md](plans/RECONSTRUCTION_PLAN-525-538.md)
- §526 M4-32 D113 구현 계획 — 07 `src/machdep/m68k/autoconf.c` 와 NeXTMach 머리 셋, 별도 분류(코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-525-538.md](plans/RECONSTRUCTION_PLAN-525-538.md)
- §527 M4-33 세부 계획 — `next/kern_machdep.c` 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-525-538.md](plans/RECONSTRUCTION_PLAN-525-538.md)
- §528 M4-34 세부 계획 — `kern_machdep` 의 다른 꼴 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-525-538.md](plans/RECONSTRUCTION_PLAN-525-538.md)
- §529 M4-35 D114 구현 계획 — 07 `src/machdep/m68k/kern_machdep.c`(코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-525-538.md](plans/RECONSTRUCTION_PLAN-525-538.md)
- §530 M4-36 세부 계획 — 행 274 `kdp_machdep` 자리 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-525-538.md](plans/RECONSTRUCTION_PLAN-525-538.md)
- §531 M4-37 D115 구현 계획 — 07 `src/machdep/m68k/kdp_machdep.c`(코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-525-538.md](plans/RECONSTRUCTION_PLAN-525-538.md)
- §532 M4-38 세부 계획 — `next/clock.c` 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-525-538.md](plans/RECONSTRUCTION_PLAN-525-538.md)
- §533 M4-39 세부 계획 — `clock.c` 변형 D 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-525-538.md](plans/RECONSTRUCTION_PLAN-525-538.md)
- §534 M4-40 세부 계획 — `rtc_tick` 비교 꼴 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-525-538.md](plans/RECONSTRUCTION_PLAN-525-538.md)
- §535 M4-41 D116 구현 계획 — 07 `src/machdep/m68k/clock.c`, 머리 셋, SDK `video.h` 스테이징(코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-525-538.md](plans/RECONSTRUCTION_PLAN-525-538.md)
- §536 M4-42 세부 계획 — `next/nextdbgasm.s` 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-525-538.md](plans/RECONSTRUCTION_PLAN-525-538.md)
- §537 M4-43 세부 계획 — 행 일부를 덮는 명시 구간(도구 확장)과 `nextdbgasm.s` 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-525-538.md](plans/RECONSTRUCTION_PLAN-525-538.md)
- §538 M4-44 D117 구현 계획 — 07 `src/machdep/m68k/nextdbgasm.s`(코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-525-538.md](plans/RECONSTRUCTION_PLAN-525-538.md)
- §539 M4-45 세부 계획 — m68k 시계·타이머 단위(행 267–269) 첫 작성본 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-524-549.md](plans/RECONSTRUCTION_PLAN-524-549.md)
- §540 M4-46 세부 계획 — `clock_value` 의 64 비트 조립 꼴 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-524-549.md](plans/RECONSTRUCTION_PLAN-524-549.md)
- §541 M4-47 세부 계획 — `clock_value` 의 `switch` 꼴 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-524-549.md](plans/RECONSTRUCTION_PLAN-524-549.md)
- §542 M4-48 D118 구현 계획 — 07 `src/machdep/m68k/machine_clock.c`(코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-524-549.md](plans/RECONSTRUCTION_PLAN-524-549.md)
- §543 M4-49 세부 계획 — 1997 m68k `nextdev/dma.h` 의 `struct dma_chan` 배치 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-524-549.md](plans/RECONSTRUCTION_PLAN-524-549.md)
- §544 M4-50 D119 구현 계획 — 07 `07_kernel/nextmach/nextdev/dma.h`(1997 배치; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-524-549.md](plans/RECONSTRUCTION_PLAN-524-549.md)
- §545 M4-51 세부 계획 — m68k `dma.c`(행 212) 첫 작성본 진단(07 변경 없음; 코딩 전, 2026-10-26) → [plans/RECONSTRUCTION_PLAN-524-549.md](plans/RECONSTRUCTION_PLAN-524-549.md)
- §546 M4-52 세부 계획 — `dma_intr` 의 죽은 검사 꼴 진단(07 변경 없음; 코딩 전, 2026-10-29) → [plans/RECONSTRUCTION_PLAN-524-549.md](plans/RECONSTRUCTION_PLAN-524-549.md)
- §547 M4-53 D120 구현 계획 — 07 `src/machdep/m68k/dma.c` 와 07 `nextdev/dma.h` 의 1997 값(코딩 전, 2026-10-29) → [plans/RECONSTRUCTION_PLAN-524-549.md](plans/RECONSTRUCTION_PLAN-524-549.md)
- §548 M4-54 세부 계획 — `np.c`(행 233) 남은 다섯 함수와 머리 꼴 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-524-549.md](plans/RECONSTRUCTION_PLAN-524-549.md)
- §549 M4-55 D121 구현 계획 — 07 `src/machdep/m68k/np.c`, 머리 둘, 구성 `NNP`(코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-524-549.md](plans/RECONSTRUCTION_PLAN-524-549.md)
- §550 M4-56 세부 계획 — `snd_rcv.c`(행 247) 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-550-566.md](plans/RECONSTRUCTION_PLAN-550-566.md)
- §551 M4-57 D122 구현 계획 — 07 `src/machdep/m68k/snd_rcv.c`, 사운드 머리 둘, 구성 `NSOUND`(코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-550-566.md](plans/RECONSTRUCTION_PLAN-550-566.md)
- §552 M4-58 세부 계획 — `snd_reply.c`(행 248) 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-550-566.md](plans/RECONSTRUCTION_PLAN-550-566.md)
- §553 M4-59 세부 계획 — 1997 m68k `snd_var_t` 배치 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-550-566.md](plans/RECONSTRUCTION_PLAN-550-566.md)
- §554 M4-60 D123 구현 계획 — 07 `src/machdep/m68k/snd_reply.c`, 1997 `snd_var.h`, x86 07 `snd_msgs.h` 원형 + x86 전체 재빌드(코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-550-566.md](plans/RECONSTRUCTION_PLAN-550-566.md)
- §555 M4-61 세부 계획 — m68k `snd_device.c`(행 242) 첫 작성본 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-550-566.md](plans/RECONSTRUCTION_PLAN-550-566.md)
- §556 M4-62 구현 계획 — 07 `src/machdep/m68k/snd_device.c`, `nextmach/nextdev/snd_snd.h`(코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-550-566.md](plans/RECONSTRUCTION_PLAN-550-566.md)
- §557 M4-63 세부 계획 — m68k `snd_dspcmd.c`(행 243) NeXTMach 글 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-550-566.md](plans/RECONSTRUCTION_PLAN-550-566.md)
- §558 M4-64 세부 계획 — `snd_dspcmd.c` 1997 꼴 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-550-566.md](plans/RECONSTRUCTION_PLAN-550-566.md)
- §559 M4-65 구현 계획 — 07 `snd_dspcmd.c`, x86 07 `snd_msgs.h` 1997 `snd_stream_msg_t`, `dsp.h` 구성 + x86 재빌드, `snd_rcv`·`snd_reply` 재수락(코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-550-566.md](plans/RECONSTRUCTION_PLAN-550-566.md)
- §560 M4-66 구현 계획 — `snd_device` 를 §559 머리로 다시 받아들임(코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-550-566.md](plans/RECONSTRUCTION_PLAN-550-566.md)
- §561 M4-67 세부 계획 — m68k `snd_dspdev.c`(행 244 나머지) NeXTMach 글 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-550-566.md](plans/RECONSTRUCTION_PLAN-550-566.md)
- §562 M4-68 세부 계획 — `snd_dspdev.c` 1997 꼴 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-550-566.md](plans/RECONSTRUCTION_PLAN-550-566.md)
- §563 M4-69 D126 구현 계획 — 07 `src/machdep/m68k/snd_dspdev.c`(코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-550-566.md](plans/RECONSTRUCTION_PLAN-550-566.md)
- §564 M4-70 세부 계획 — m68k `snd_dspqueue.c`(행 245 나머지) NeXTMach 글 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-550-566.md](plans/RECONSTRUCTION_PLAN-550-566.md)
- §565 M4-71 세부 계획 — `snd_dspqueue.c` 1997 꼴 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-550-566.md](plans/RECONSTRUCTION_PLAN-550-566.md)
- §566 M4-72 D127 구현 계획 — 07 `src/machdep/m68k/snd_dspqueue.c`(CODE+BSS_INFERRED; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-550-566.md](plans/RECONSTRUCTION_PLAN-550-566.md)
- §567 M4-73 세부 계획 — m68k `fd_subr.c`(행 222) NeXTMach 글 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-567-579.md](plans/RECONSTRUCTION_PLAN-567-579.md)
- §568 M4-74 세부 계획 — `fd_subr.c` 1997 꼴 진단과 `struct fd_controller` 오프셋 표(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-567-579.md](plans/RECONSTRUCTION_PLAN-567-579.md)
- §569 M4-75 세부 계획 — Darwin 0.1 `fd_extern.h` 로 `fd_subr` 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-567-579.md](plans/RECONSTRUCTION_PLAN-567-579.md)
- §570 M4-76 D128 구현 계획 — 07 `src/machdep/m68k/fd_subr.c`, floppy·pmon 머리 여덟, 구성 `fd.h`(CODE+BSS_INFERRED; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-567-579.md](plans/RECONSTRUCTION_PLAN-567-579.md)
- §571 M4-77 세부 계획 — m68k `fd_io.c`(행 221) NeXTMach 글 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-567-579.md](plans/RECONSTRUCTION_PLAN-567-579.md)
- §572 M4-78 세부 계획 — `fd_io.c` 1997 꼴 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-567-579.md](plans/RECONSTRUCTION_PLAN-567-579.md)
- §573 M4-79 D129 구현 계획 — 07 `src/machdep/m68k/fd_io.c`, `nextmach/nextdev/odreg.h`, 구성 `sc.h`(OBJECT_MATCH; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-567-579.md](plans/RECONSTRUCTION_PLAN-567-579.md)
- §574 M4-80 세부 계획 — m68k `fd_driver.c`(행 220) 첫 작성본 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-567-579.md](plans/RECONSTRUCTION_PLAN-567-579.md)
- §575 M4-81 세부 계획 — m68k `fd_driver.c` 1997 꼴 진단 B(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-567-579.md](plans/RECONSTRUCTION_PLAN-567-579.md)
- §576 M4-82 D130 구현 계획 — 07 `src/machdep/m68k/fd_driver.c`(OBJECT_MATCH; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-567-579.md](plans/RECONSTRUCTION_PLAN-567-579.md)
- §577 M4-83 세부 계획 — m68k `fd_cmds.c`(행 219, 명시 구간) 첫 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-567-579.md](plans/RECONSTRUCTION_PLAN-567-579.md)
- §578 M4-84 세부 계획 — m68k `fd_cmds.c` 1997 꼴 진단 B(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-567-579.md](plans/RECONSTRUCTION_PLAN-567-579.md)
- §579 M4-85 D131 구현 계획 — 07 `src/machdep/m68k/fd_cmds.c`(명시 구간, OBJECT_MATCH; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-567-579.md](plans/RECONSTRUCTION_PLAN-567-579.md)
- §580 M4-86 세부 계획 — m68k `next/machdep.c`(행 294–299, 명시 구간) 첫 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §581 M4-87 세부 계획 — 전체 `mon/global.h` 공급 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §582 M4-88 세부 계획 — 전체 `mon/global.h` 닫힘 두 꼴 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §583 M4-89 D132 구현 계획 — 07 전체 `mon/global.h` 와 닫힘 머리, 스테이징의 overlay 뺌, `clock` 재수락(코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §584 M4-90 세부 계획 — `next/machdep.c` 진단 A2(바탕 plan 583; 07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §585 M4-91 D133 구현 계획 — 07 `mon/global.h` 에서 `tftp.h` 를 뺌, `clock` 재수락(코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §586 M4-92 세부 계획 — `next/machdep.c` 진단 A2 를 plan 585 바탕으로 다시(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §587 M4-93 세부 계획 — `machdep.c` 작은 함수 다섯의 1997 꼴 진단 B1(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §588 M4-94 세부 계획 — `machdep.c` softint/callout 묶음의 1997 꼴 진단 B2(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §589 M4-95 세부 계획 — `softint_run` 비교 차례 진단 B3(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §590 M4-96 세부 계획 — `machdep.c` `nmi` 의 1997 꼴 진단 B4(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §591 M4-97 세부 계획 — `nmi` 의 남은 두 차이 진단 B5(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §592 M4-98 세부 계획 — `nmi` 기준 주소 계산 위치 진단 B6(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §593 M4-99 세부 계획 — `nmi` 명령 차례 진단 B7(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §594 M4-100 세부 계획 — `machdep.c` `mini_mon` 의 1997 꼴 진단 B8(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §595 M4-101 세부 계획 — `machdep.c` `startup_early` 의 1997 꼴 진단 B9(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §596 M4-102 세부 계획 — `startup_early` 의 `nbuf` 기본값 꼴 진단 B10(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §597 M4-103 세부 계획 — `machdep.c` `startup` 의 1997 꼴 진단 B11(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §598 M4-104 세부 계획 — `machdep.c` 함수 밖 맞추기 진단 B12(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §599 M4-105 세부 계획 — 결정한 꼴·이름의 진단 B13(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §600 M4-106 D134 구현 계획 — 07 `src/machdep/m68k/machdep.c`, `nextmach/next/scb.h`(명시 구간, OBJECT_MATCH; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-580-600.md](plans/RECONSTRUCTION_PLAN-580-600.md)
- §601 M4-107 세부 계획 — m68k `miniMonMachdep`(행 300)과 `next_exception`(행 301) 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-601-614.md](plans/RECONSTRUCTION_PLAN-601-614.md)
- §602 M4-108 D135 구현 계획 — 07 `src/machdep/m68k/miniMonMachdep.c`, `src/machdep/m68k/next_exception.c`(행 300·301, OBJECT_MATCH; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-601-614.md](plans/RECONSTRUCTION_PLAN-601-614.md)
- §603 M4-109 세부 계획 — m68k `PM*` 전원 관리 빈 함수(행 263) 진단(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-601-614.md](plans/RECONSTRUCTION_PLAN-601-614.md)
- §604 M4-110 D136 구현 계획 — 07 `src/machdep/m68k/APM.c`(행 263, OBJECT_MATCH; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-601-614.md](plans/RECONSTRUCTION_PLAN-601-614.md)
- §605 M4-111 세부 계획 — m68k `m68k_init`(행 302, NeXTMach `next/next_init.c`) 첫 진단 A1(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-601-614.md](plans/RECONSTRUCTION_PLAN-601-614.md)
- §606 M4-112 세부 계획 — `m68k_init` 의 1997 꼴 진단 B1(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-601-614.md](plans/RECONSTRUCTION_PLAN-601-614.md)
- §607 M4-113 세부 계획 — `m68k_init` 의 남은 세 차이 진단 B2(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-601-614.md](plans/RECONSTRUCTION_PLAN-601-614.md)
- §608 M4-114 세부 계획 — `mon_rev` 주소 꼴 진단 B3(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-601-614.md](plans/RECONSTRUCTION_PLAN-601-614.md)
- §609 M4-115 D137 구현 계획 — 07 `src/machdep/m68k/m68k_init.c`(행 302, CODE+BSS_INFERRED; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-601-614.md](plans/RECONSTRUCTION_PLAN-601-614.md)
- §610 M4-116 세부 계획 — m68k `swapgeneric`(행 314, NeXTMach `next/swapgeneric.c`) 첫 진단 A1(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-601-614.md](plans/RECONSTRUCTION_PLAN-601-614.md)
- §611 M4-117 세부 계획 — `swapgeneric` B2 와 funcbytes 의 `__cstring` scattered 재배치(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-601-614.md](plans/RECONSTRUCTION_PLAN-601-614.md)
- §612 M4-118 D138 구현 계획 — 07 `src/machdep/m68k/swapgeneric.c`, 구성 `sd.h`·`rd.h`(행 314, CODE+BSS_INFERRED; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-601-614.md](plans/RECONSTRUCTION_PLAN-601-614.md)
- §613 M4-119 세부 계획 — m68k `md_*` 끄기 고리 셋(행 313) 진단 A1(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-601-614.md](plans/RECONSTRUCTION_PLAN-601-614.md)
- §614 M4-120 D139 구현 계획 — 07 `src/machdep/m68k/shutdown.c`(행 313, OBJECT_MATCH; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-601-614.md](plans/RECONSTRUCTION_PLAN-601-614.md)
- §615 M4-121 다음 단위 후보 검토(07·도구·표 변경 없음; 2026-10-30) → [plans/RECONSTRUCTION_PLAN-615-622.md](plans/RECONSTRUCTION_PLAN-615-622.md)
- §616 M4-122 세부 계획 — 함수 표 `m68k-functions.tsv` 의 `_pagemove` 항목 나눔(도구·표 변경; 07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-615-622.md](plans/RECONSTRUCTION_PLAN-615-622.md)
- §617 M4-123 세부 계획 — m68k `pagemove`(행 323 일부, NeXTMach `next/vm_machdep.c`) 진단 A1(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-615-622.md](plans/RECONSTRUCTION_PLAN-615-622.md)
- §618 M4-124 D141 구현 계획 — 07 `src/machdep/m68k/vm_machdep.c`(행 323 일부, OBJECT_MATCH; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-615-622.md](plans/RECONSTRUCTION_PLAN-615-622.md)
- §619 M4-125 세부 계획 — m68k `trap.c`(행 315–320) 조사와 첫 진단 N1(07 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-615-622.md](plans/RECONSTRUCTION_PLAN-615-622.md)
- §620 M4-126 세부 계획 — 1997 m68k `struct pcb` 배치 조사(07·도구·표 변경 없음; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-615-622.md](plans/RECONSTRUCTION_PLAN-615-622.md)
- §621 M4-127 세부 계획 — 공유 m68k `struct pcb` 를 1997 배치로 넓힘(공유 머리 변경; 코딩 전, 2026-10-30) → [plans/RECONSTRUCTION_PLAN-615-622.md](plans/RECONSTRUCTION_PLAN-615-622.md)
- §622 M4-128 D142 구현 계획 — 07 공유 머리 `v183.34/m68k/src/machdep/m68k/thread.h` 의 `struct pcb` 를 1997 배치로(코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-615-622.md](plans/RECONSTRUCTION_PLAN-615-622.md)
- §623 M4-129 세부 계획 — m68k `pcb.c`(행 308–309) 첫 진단 A1(07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-623-636.md](plans/RECONSTRUCTION_PLAN-623-636.md)
- §624 M4-130 세부 계획 — `pcb.c` B1 진단(세 함수의 글 꼴; 07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-623-636.md](plans/RECONSTRUCTION_PLAN-623-636.md)
- §625 M4-131 세부 계획 — `thread_user_state` C 진단(지역 변수 형; 07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-623-636.md](plans/RECONSTRUCTION_PLAN-623-636.md)
- §626 M4-132 세부 계획 — `thread_user_state` D 진단(글 꼴 여러 개를 한 run 에; 07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-623-636.md](plans/RECONSTRUCTION_PLAN-623-636.md)
- §627 M4-133 D143 구현 계획 — 07 `src/machdep/m68k/pcb.c`(행 308–309, OBJECT_MATCH; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-623-636.md](plans/RECONSTRUCTION_PLAN-623-636.md)
- §628 M4-134 세부 계획 — m68k `trap.c`(행 315–320) 진단 A1(07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-623-636.md](plans/RECONSTRUCTION_PLAN-623-636.md)
- §629 M4-135 세부 계획 — `trap.c` B 진단(다섯 함수의 글 꼴; 07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-623-636.md](plans/RECONSTRUCTION_PLAN-623-636.md)
- §630 M4-136 세부 계획 — `trap.c` C 진단(`unix_syscall`·`check_for_ast`·`bmap_parity_error` 변형; 07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-623-636.md](plans/RECONSTRUCTION_PLAN-623-636.md)
- §631 M4-137 세부 계획 — `bmap_parity_error` D 진단(07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-623-636.md](plans/RECONSTRUCTION_PLAN-623-636.md)
- §632 M4-138 세부 계획 — `bmap_parity_error` E 진단(나눗셈 레지스터; 07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-623-636.md](plans/RECONSTRUCTION_PLAN-623-636.md)
- §633 M4-139 세부 계획 — `bmap_parity_error` F 진단(변수 하나를 두 값에; 07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-623-636.md](plans/RECONSTRUCTION_PLAN-623-636.md)
- §634 M4-140 세부 계획 — `bmap_parity_error` G 진단(오프셋 형; 07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-623-636.md](plans/RECONSTRUCTION_PLAN-623-636.md)
- §635 M4-141 세부 계획 — `trap()` 진단 A(07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-623-636.md](plans/RECONSTRUCTION_PLAN-623-636.md)
- §636 M4-142 D144 구현 계획 — 07 `src/machdep/m68k/trap.c`(행 315–320, OBJECT_MATCH; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-623-636.md](plans/RECONSTRUCTION_PLAN-623-636.md)
- §637 M4-143 세부 계획 — 64 비트 정수 보조 함수 진단 D1(행 264·291·322; 07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-637-642.md](plans/RECONSTRUCTION_PLAN-637-642.md)
- §638 M4-144 세부 계획 — `__bdiv` 진단 E(두 자리 피제수; 07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-637-642.md](plans/RECONSTRUCTION_PLAN-637-642.md)
- §639 M4-145 D145 구현 계획 — 07 64 비트 정수 보조 함수 여섯 파일과 공용 머리(행 264·291·322, OBJECT_MATCH; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-637-642.md](plans/RECONSTRUCTION_PLAN-637-642.md)
- §640 M4-146 세부 계획 — 행 276 PMON 함수(`kernel_pmon.c`) 진단 A–D(07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-637-642.md](plans/RECONSTRUCTION_PLAN-637-642.md)
- §641 M4-147 세부 계획 — 행 276 꼬리 고리 진단 H1–H3(07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-637-642.md](plans/RECONSTRUCTION_PLAN-637-642.md)
- §642 M4-148 D146 구현 계획 — 07 `src/machdep/m68k/kernel_pmon.c`(행 276, OBJECT_MATCH; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-637-642.md](plans/RECONSTRUCTION_PLAN-637-642.md)
- §643 M4-149 세부 계획 — m68k `snd_stream.c`(행 252 일부) NeXTMach 글 진단 A(07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-643-655.md](plans/RECONSTRUCTION_PLAN-643-655.md)
- §644 M4-150 D147 구현 계획 — 07 `src/machdep/m68k/snd_stream.c`(명시 구간 [0x4087272, 0x408833a), OBJECT_MATCH; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-643-655.md](plans/RECONSTRUCTION_PLAN-643-655.md)
- §645 M4-151 세부 계획 — m68k `snd_unix.c`(행 253 일부) 진단 A·AF·T·P·B·C(07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-643-655.md](plans/RECONSTRUCTION_PLAN-643-655.md)
- §646 M4-152 D148 구현 계획 — 07 `src/machdep/m68k/snd_unix.c`(명시 구간 [0x408833a, 0x408844e), OBJECT_MATCH; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-643-655.md](plans/RECONSTRUCTION_PLAN-643-655.md)
- §647 M4-153 세부 계획 — m68k `st.c`(행 254 일부) NeXTMach 글 진단 A(07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-643-655.md](plans/RECONSTRUCTION_PLAN-643-655.md)
- §648 M4-154 세부 계획 — 1997 m68k `struct scsi_ctrl` 배치 조사(07·도구·표 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-643-655.md](plans/RECONSTRUCTION_PLAN-643-655.md)
- §649 M4-155 D149 구현 계획 — 공유 07 머리 `nextmach/nextdev/scsivar.h` 의 `struct scsi_ctrl` 를 1997 배치로(코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-643-655.md](plans/RECONSTRUCTION_PLAN-643-655.md)
- §650 M4-156 세부 계획 — m68k `st.c` 진단 A1(1997 `scsi_ctrl` 위; 07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-643-655.md](plans/RECONSTRUCTION_PLAN-643-655.md)
- §651 M4-157 세부 계획 — `st.c` 진단 B(1997 꼴 넷; 07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-643-655.md](plans/RECONSTRUCTION_PLAN-643-655.md)
- §652 M4-158 D150 구현 계획 — 07 `src/machdep/m68k/st.c`, NeXTMach 머리 셋, 구성 `st.h`(명시 구간 [0x408844e, 0x4089786), OBJECT_MATCH; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-643-655.md](plans/RECONSTRUCTION_PLAN-643-655.md)
- §653 M4-159 세부 계획 — m68k `sg.c`(행 241, 행 240 일부) 진단 A1·B·B7(07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-643-655.md](plans/RECONSTRUCTION_PLAN-643-655.md)
- §654 M4-160 세부 계획 — `sg.c` 진단 C1·C3(풀어 주기 비교 꼴; 07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-643-655.md](plans/RECONSTRUCTION_PLAN-643-655.md)
- §655 M4-161 D151 구현 계획 — 07 `src/machdep/m68k/sg.c`, `sgvar.h` 사본, 구성 `sg.h`(명시 구간 [0x407f612, 0x407ff14), OBJECT_MATCH; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-643-655.md](plans/RECONSTRUCTION_PLAN-643-655.md)
- §656 M4-162 세부 계획 — m68k `sf_access.c`(행 240 일부) 진단 A1·A2(07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-656-674.md](plans/RECONSTRUCTION_PLAN-656-674.md)
- §657 M4-163 D152 구현 계획 — 07 `src/machdep/m68k/sf_access.c`(명시 구간 [0x407f3c4, 0x407f612), 부분 행 240, OBJECT_MATCH; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-656-674.md](plans/RECONSTRUCTION_PLAN-656-674.md)
- §658 M4-164 세부 계획 — m68k `sd.c`(행 238·239, 행 237·240 일부) 진단 A1(07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-656-674.md](plans/RECONSTRUCTION_PLAN-656-674.md)
- §659 M4-165 조사 결과와 세부 계획 — `sd.c` 진단 B(1997 바뀜 열하나; 07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-656-674.md](plans/RECONSTRUCTION_PLAN-656-674.md)
- §660 M4-166 세부 계획 — `sd.c` 진단 C1–C3(갈래 차례 둘과 지역 변수; 07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-656-674.md](plans/RECONSTRUCTION_PLAN-656-674.md)
- §661 M4-167 세부 계획 — `sd.c` 진단 D1·D2(`sdgetlabel` 의 `sddp` 선언 자리; 07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-656-674.md](plans/RECONSTRUCTION_PLAN-656-674.md)
- §662 M4-168 사용자 결정(D153 으로 적을 것)과 세부 계획 — `sd.c` 진단 E(공유 `scsireg.h` 의 1997 `inquiry_reply`; 07 변경 없음; 코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-656-674.md](plans/RECONSTRUCTION_PLAN-656-674.md)
- §663 M4-169 D153 구현 계획 — 공유 07 `scsireg.h` 1997 `inquiry_reply`, `st.c` 한 줄, `sd.c`·`sdvar.h` 사본, `autoconf`·`st`·`sg` 다시 받아들이기(코딩 전, 2026-10-31) → [plans/RECONSTRUCTION_PLAN-656-674.md](plans/RECONSTRUCTION_PLAN-656-674.md)
- §665 M4-170 세부 계획 — m68k `scsi.c`(행 237 일부) 진단 A1(07 변경 없음; 코딩 전, 2026-11-01) → [plans/RECONSTRUCTION_PLAN-656-674.md](plans/RECONSTRUCTION_PLAN-656-674.md)
- §666 M4-171 세부 계획 — `scsi.c` 진단 B(정렬 검사문 없음; 07 변경 없음; 코딩 전, 2026-11-01) → [plans/RECONSTRUCTION_PLAN-656-674.md](plans/RECONSTRUCTION_PLAN-656-674.md)
- §667 M4-172 D154 구현 계획 — 07 `src/machdep/m68k/scsi.c`(명시 구간 [0x407bd9c, 0x407c574), 부분 행 237, CODE+BSS_INFERRED; 코딩 전, 2026-11-01) → [plans/RECONSTRUCTION_PLAN-656-674.md](plans/RECONSTRUCTION_PLAN-656-674.md)
- §668 M4-173 세부 계획 — m68k `sc.c`(행 235·236·237 일부) 진단 A1(07 변경 없음; 코딩 전, 2026-11-01) → [plans/RECONSTRUCTION_PLAN-656-674.md](plans/RECONSTRUCTION_PLAN-656-674.md)
- §669 M4-174 조사 결과와 세부 계획 — `sc.c` 진단 B(1997 바뀜; 07 변경 없음; 코딩 전, 2026-11-01) → [plans/RECONSTRUCTION_PLAN-656-674.md](plans/RECONSTRUCTION_PLAN-656-674.md)
- §670 M4-175 D155 구현 계획 — 공유 07 `scvar.h`(1997 `scsi_5390_ctrl`), 07 `sc.c`, `sd`·`st`·`sg`·`scsi`(와 기록을 함께 쓰는 `autoconf`) 다시 받아들이기(코딩 전, 2026-11-01) → [plans/RECONSTRUCTION_PLAN-656-674.md](plans/RECONSTRUCTION_PLAN-656-674.md)
- §672 M4-176 세부 계획 — m68k `zscom.c`(행 258·259 일부) 진단 A1(07 변경 없음; 코딩 전, 2026-11-01) → [plans/RECONSTRUCTION_PLAN-656-674.md](plans/RECONSTRUCTION_PLAN-656-674.md)
- §673 M4-177 세부 계획 — `zscom.c` 진단 B(1997 바뀜 둘; 07 변경 없음; 코딩 전, 2026-11-01) → [plans/RECONSTRUCTION_PLAN-656-674.md](plans/RECONSTRUCTION_PLAN-656-674.md)
- §674 M4-178 D156 구현 계획 — 07 `src/machdep/m68k/zscom.c`, 07 `zscom.h`·`zs85C30.h`, 구성 `zs NZS 2`(코딩 전, 2026-11-01) → [plans/RECONSTRUCTION_PLAN-656-674.md](plans/RECONSTRUCTION_PLAN-656-674.md)
- §675 M4-179 세부 계획 — m68k `if_bus.c`(행 258·259·260 일부) 진단 A1(07 변경 없음; 코딩 전, 2026-11-01) → [plans/RECONSTRUCTION_PLAN-675-689.md](plans/RECONSTRUCTION_PLAN-675-689.md)
- §676 M4-180 D157 구현 계획 — 07 `src/machdep/m68k/if_bus.c`, 07 `nextmach/nextif/if_bus.h`(코딩 전, 2026-11-01) → [plans/RECONSTRUCTION_PLAN-675-689.md](plans/RECONSTRUCTION_PLAN-675-689.md)
- §677 M4-181 세부 계획 — m68k `km.c`(행 223–226) 진단 A1(07 변경 없음; 코딩 전, 2026-11-01) → [plans/RECONSTRUCTION_PLAN-675-689.md](plans/RECONSTRUCTION_PLAN-675-689.md)
- §678 M4-182 조사 결과와 세부 계획 — `km.c` 진단 B(1997 바뀜; 07 변경 없음; 코딩 전, 2026-11-01) → [plans/RECONSTRUCTION_PLAN-675-689.md](plans/RECONSTRUCTION_PLAN-675-689.md)
- §679 M4-183 D158 구현 계획 — 07 `src/machdep/m68k/km.c`, 07 머리 여섯, 공유 07 `kmreg.h` 의 ioctl 이름, `clock`·`machdep`·`m68k_init`·`zscom` 다시 받아들이기(코딩 전, 2026-11-01) → [plans/RECONSTRUCTION_PLAN-675-689.md](plans/RECONSTRUCTION_PLAN-675-689.md)
- §681 M4-184 세부 계획 — m68k `od.c`(행 234, 행 235·236 일부) 진단 A1(07 변경 없음; 코딩 전, 2026-11-01) → [plans/RECONSTRUCTION_PLAN-675-689.md](plans/RECONSTRUCTION_PLAN-675-689.md)
- §682 M4-185 조사 결과와 세부 계획 — `od.c` 진단 B(1997 바뀜; 07 변경 없음; 코딩 전, 2026-11-01) → [plans/RECONSTRUCTION_PLAN-675-689.md](plans/RECONSTRUCTION_PLAN-675-689.md)
- §683 M4-186 D159 구현 계획 — 07 `src/machdep/m68k/od.c`, 07 `odvar.h`·`canon.h`, 구성 `NOD 2`·`NOC 1`, `machargs`·`swapgeneric` 다시 받아들이기(코딩 전, 2026-11-01) → [plans/RECONSTRUCTION_PLAN-675-689.md](plans/RECONSTRUCTION_PLAN-675-689.md)
- §685 M4-187 세부 계획 — m68k `pmap.c`(행 310–312) 진단 A1(07 변경 없음; 코딩 전, 2026-11-02) → [plans/RECONSTRUCTION_PLAN-675-689.md](plans/RECONSTRUCTION_PLAN-675-689.md)
- §686 M4-188 조사 결과와 세부 계획 — `pmap.c` 진단 B(1997 바뀜; 07 변경 없음; 코딩 전, 2026-11-02) → [plans/RECONSTRUCTION_PLAN-675-689.md](plans/RECONSTRUCTION_PLAN-675-689.md)
- §687 M4-189 D160 구현 계획 — 07 `src/machdep/m68k/pmap.c`(행 310–312; 코딩 전, 2026-11-02) → [plans/RECONSTRUCTION_PLAN-675-689.md](plans/RECONSTRUCTION_PLAN-675-689.md)
- §688 M4-190 세부 계획 — m68k `ev.c`(행 213) 진단 A(07 변경 없음; 코딩 전, 2026-11-02) → [plans/RECONSTRUCTION_PLAN-675-689.md](plans/RECONSTRUCTION_PLAN-675-689.md)
- §689 M4-191 D161 구현 계획 — 07 `src/machdep/m68k/ev.c`(행 213; 코딩 전, 2026-11-02) → [plans/RECONSTRUCTION_PLAN-675-689.md](plans/RECONSTRUCTION_PLAN-675-689.md)
- §690 M4 다음 단위 조사 계획 — `ev_mouse.c` 경계와 진단 설계 (07 변경 없음) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §691 `evsetup_screens` 단독 진단 계획 (코딩 전, 07 변경 없음) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §692 이벤트 SDK m68k ABI 조사 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §693 `evsetup_screens` 진단 B·C 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §694 `evsetup_screens` 진단 D 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §695 `evsetup_screens` 진단 E·F 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §696 `ev_mouse` 기다림 커서 함수 셋의 진단 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §697 이름 없는 기다림 프레임 보조 함수 진단 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §698 `TermMouse`·`ResetMouse` 진단 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §699 `StartCursor` 단독 진단 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §700 이름 없는 화면 선택 보조 함수 진단 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §701 `ev_unregister_screen` 진단 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §702 `ev_register_screen` 단독 진단 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §703 `InitMouseVars` 단독 진단 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §704 `InitMouse` 단독 진단 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §705 `InitMouse` 진단 B 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §706 `mouse_motion` 단독 진단 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §707 `process_mouse_event` 단독 진단 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §708 `process_mouse_event` 진단 B 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §709 `MoveTheCursor` 단독 진단 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §710 `MoveTheCursor` 화면 bounds 포인터 진단 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §711 `MoveTheCursor` 바이트 단위 화면 주소 진단 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §712 `MoveTheCursor` 위치 비교 피연산자 진단 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §713 `MoveTheCursor` 위치 값 보관 진단 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §714 `MoveTheCursor` 원본 귀속 근거 조사 계획 (분석 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §715 `m68k-217` 단위 통합 준비 감사 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §716 `evsetup_screens` 주소 산술·레지스터 수명 진단 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §717 이벤트 익명 자료의 원본 바이트·참조 범위 감사 (분석 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §718 `m68k-217` 번역 단위 통합 진단 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §719 길이가 다른 `evsetup_screens` 후보의 참조 대조 계획 (분석 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §720 이벤트 익명 자료의 TU-local 배치 가설 진단 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §721 익명 자료의 개별 TU-local 영향 분리 진단 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §722 배율 초기 자료 분리 정의 진단 계획 (코딩 전) → [plans/RECONSTRUCTION_PLAN-690-722.md](plans/RECONSTRUCTION_PLAN-690-722.md)
- §723 M4-192 세부 계획 — m68k `ev_ioctl.c`(행 214 와 그 뒤 띠)·`ev_kbd.c`(행 215) 진단 A1 (07 변경 없음; 코딩 전, 2026-11-02) → [plans/RECONSTRUCTION_PLAN-723-729.md](plans/RECONSTRUCTION_PLAN-723-729.md)
- §724 M4-193 D162 구현 계획 — 07 `src/machdep/m68k/ev_ioctl.c`, 07 `nextdev/bsd/dev/m68k/evsio.h`(실기 사본; 코딩 전, 2026-11-02) → [plans/RECONSTRUCTION_PLAN-723-729.md](plans/RECONSTRUCTION_PLAN-723-729.md)
- §725 M4-194 세부 계획 — m68k `if_en.c`(행 260 나머지) 진단 A1 (07 변경 없음; 코딩 전, 2026-11-02) → [plans/RECONSTRUCTION_PLAN-723-729.md](plans/RECONSTRUCTION_PLAN-723-729.md)
- §726 M4-194 구현 계획 — m68k `if_en.c`: 세 함수를 파일 범위 `asm` 으로 (코딩 전; 2026-11-02) → [plans/RECONSTRUCTION_PLAN-723-729.md](plans/RECONSTRUCTION_PLAN-723-729.md)
- §727 M4-194 D163 구현 계획 — 07 `src/machdep/m68k/if_en.c`, 07 `nextmach/nextif/if_enreg.h`(코딩 전, 2026-11-02) → [plans/RECONSTRUCTION_PLAN-723-729.md](plans/RECONSTRUCTION_PLAN-723-729.md)
- §728 M4-195 세부 계획 — m68k `ev_kbd.c`(행 215) `DoModCalc` 의 d0/d1 3 B: 컴파일러 레지스터 선택 진단 (07 변경 없음; 코딩 전, 2026-11-02) → [plans/RECONSTRUCTION_PLAN-723-729.md](plans/RECONSTRUCTION_PLAN-723-729.md)
- §729 M4-196 D164 구현 계획 — 07 `src/machdep/m68k/ev_kbd.c`(행 215 부분; 코딩 전, 2026-11-03) → [plans/RECONSTRUCTION_PLAN-723-729.md](plans/RECONSTRUCTION_PLAN-723-729.md)
- §730 M4-197 세부 계획 — m68k `ev_mouse` 단위의 `evsetup_screens` 2 B: 컴파일러 중간 표현으로 `lea` 와 `addal` 가르기 (07 변경 없음; 코딩 전, 2026-11-03) → [plans/RECONSTRUCTION_PLAN-730-739.md](plans/RECONSTRUCTION_PLAN-730-739.md)
- §731 M4-198 세부 계획 — m68k `ev_mouse`(행 217) 익명 자료를 번역 단위 안의 별개 `static` 으로 두는 통합 진단 E (07 변경 없음; 코딩 전, 2026-11-03) → [plans/RECONSTRUCTION_PLAN-730-739.md](plans/RECONSTRUCTION_PLAN-730-739.md)
- §732 M4-199 세부 계획 — m68k `MoveTheCursor`(행 216, 536 B) 의 남은 차이를 컴파일러 중간 표현으로 가르기 (07 변경 없음; 코딩 전, 2026-11-03) → [plans/RECONSTRUCTION_PLAN-730-739.md](plans/RECONSTRUCTION_PLAN-730-739.md)
- §733 M4-200 세부 계획 — `MoveTheCursor` (가): `combine` 의 LOG_LINKS 시도 순서와 기저 적재의 위치 (07 변경 없음; 코딩 전, 2026-11-03) → [plans/RECONSTRUCTION_PLAN-730-739.md](plans/RECONSTRUCTION_PLAN-730-739.md)
- §734 M4-201 세부 계획 — m68k `ev_mouse` 단위의 `evdispatch`(296 B)·`evretry`(66 B) 단독 진단 (07 변경 없음; 코딩 전, 2026-11-05) → [plans/RECONSTRUCTION_PLAN-730-739.md](plans/RECONSTRUCTION_PLAN-730-739.md)
- §735 M4-202 세부 계획 — m68k `ev_mouse` 단위의 통합 TU I2: 14 함수 + `evdispatch`·`evretry` + 이름 없는 보조 함수 둘 = 18 함수 (07 변경 없음; 코딩 전, 2026-11-05) → [plans/RECONSTRUCTION_PLAN-730-739.md](plans/RECONSTRUCTION_PLAN-730-739.md)
- §736 M4-203 구현 계획 — 07 `src/machdep/m68k/ev_mouse.c`(명시 구간 [0x4069eb8, 0x406aa70) 3000 B, 함수 18, 행 216·217·218 + 부분 행 219; 코딩 전, 2026-11-05) → [plans/RECONSTRUCTION_PLAN-730-739.md](plans/RECONSTRUCTION_PLAN-730-739.md)
- §737 M4-204 조사 계획 — m68k `nextdbg.c`(행 304·305 와 행 306 앞부분, [0x4095460, 0x4096700) 4768 B, 함수 18) (07 변경 없음; 코딩 전, 2026-11-05) → [plans/RECONSTRUCTION_PLAN-730-739.md](plans/RECONSTRUCTION_PLAN-730-739.md)
- §738 M4-205 세부 계획 — m68k `nextdbg` 단위의 `dbg_process`(0x4095a66, 1810 B) 진단 (07 변경 없음; 코딩 전, 2026-11-06) → [plans/RECONSTRUCTION_PLAN-730-739.md](plans/RECONSTRUCTION_PLAN-730-739.md)
- §739 M4-206 구현 계획 — 07 `src/machdep/m68k/nextdbg.c`(명시 구간 [0x4095460, 0x4096700) 4768 B, 함수 18, 행 304·305 + 부분 행 306; 코딩 전, 2026-11-06) → [plans/RECONSTRUCTION_PLAN-730-739.md](plans/RECONSTRUCTION_PLAN-730-739.md)
- §740 M4-207 조사 계획 — m68k `locore.s`([0x4000310, 0x4002284) 8052 B, 행 001–006)의 경계·자료·NeXTMach 대응과 첫 어셈블 진단 (07 변경 없음; 코딩 전, 2026-11-06) → [plans/RECONSTRUCTION_PLAN-740-754.md](plans/RECONSTRUCTION_PLAN-740-754.md)
- §741 M4-208 조사 계획 — `locore.s` 의 `assym` 상수 73 개가 1997 판에서 갖는 값(두 방법의 교차; 07 변경 없음; 코딩 전, 2026-11-06) → [plans/RECONSTRUCTION_PLAN-740-754.md](plans/RECONSTRUCTION_PLAN-740-754.md)
- §742 m68k `locore` 단위의 자료(`.data`)와 `_scb` 조사 (조사·진단만; 07 변경 없음; 2026-11-06) → [plans/RECONSTRUCTION_PLAN-740-754.md](plans/RECONSTRUCTION_PLAN-740-754.md)
- §743 m68k `locore` 미해결 상수 6 개(`FSIZE`·`AST_SCHED_BIT`·`TRACE_AST_BIT`·`TRACE_USER_BIT`·`UTHREAD`·`UTASK`)를 원본 바이트로 정하기 (조사·진단만; 07 변경 없음; 2026-11-06) → [plans/RECONSTRUCTION_PLAN-740-754.md](plans/RECONSTRUCTION_PLAN-740-754.md)
- §744 m68k `locore.s` 구현 1단계 — 후보 소스 생성기·자료 블록·소형 함수 6 개 (scratch 후보만; 07 변경 없음; 2026-11-06) → [plans/RECONSTRUCTION_PLAN-740-754.md](plans/RECONSTRUCTION_PLAN-740-754.md)
- §745 m68k `locore.s` 구현 2단계 — `std_trap`·`ipl1`–`ipl7` 과 `INTRARG`·`INTRSCAN`·`INTRPOLL` 1997 꼴 (scratch 후보만; 07 변경 없음; 2026-11-06) → [plans/RECONSTRUCTION_PLAN-740-754.md](plans/RECONSTRUCTION_PLAN-740-754.md)
- §746 m68k `locore.s` 구현 3a 단계 — `trap3`·`trap4` (scratch 후보만; 07 변경 없음; 2026-11-06) → [plans/RECONSTRUCTION_PLAN-740-754.md](plans/RECONSTRUCTION_PLAN-740-754.md)
- §747 m68k `locore.s` 구현 3b 단계 — `addrerr` (scratch 후보만; 07 변경 없음; 2026-11-06) → [plans/RECONSTRUCTION_PLAN-740-754.md](plans/RECONSTRUCTION_PLAN-740-754.md)
- §748 m68k `locore.s` 구현 3c 단계 — `buserr`(+ `trap`·`intr_rtn`·`softint_rtn` 구간) (scratch 후보만; 07 변경 없음; 2026-11-06) → [plans/RECONSTRUCTION_PLAN-740-754.md](plans/RECONSTRUCTION_PLAN-740-754.md)
- §749 m68k `locore.s` 구현 4 단계 — `entry`(`_intstacks` 항목)와 그 뒤 NeXTMach 전용 `_start_init`·`_thread_bootstrap` 삭제 (scratch 후보만; 07 변경 없음; 2026-11-06) → [plans/RECONSTRUCTION_PLAN-740-754.md](plans/RECONSTRUCTION_PLAN-740-754.md)
- §750 m68k `locore.s` 구현 5 단계 — `switch_context` 계열 7 항목과 NeXTMach 전용 `TRAP` 처리기 18 개 삭제 (scratch 후보만; 07 변경 없음; 2026-11-06) → [plans/RECONSTRUCTION_PLAN-740-754.md](plans/RECONSTRUCTION_PLAN-740-754.md)
- §751 m68k `locore.s` 구현 6 단계 — 남은 텍스트 7 항목 `_tlb_update_read`·`_tlb_update_write`·`__move_space`·`_move_space_fault`·`_probe_rl`·`_cache_push`(+`trap2` 조각)·`_mon_exit` (scratch 후보만; 07 변경 없음; 2026-11-06) → [plans/RECONSTRUCTION_PLAN-740-754.md](plans/RECONSTRUCTION_PLAN-740-754.md)
- §752 m68k `locore.s` 구현 7 단계 — NeXTMach 전용 `trap0`·`syscall_*` 삭제와 단위 전체 대조 (scratch 후보만; 07 변경 없음; 2026-11-06) → [plans/RECONSTRUCTION_PLAN-740-754.md](plans/RECONSTRUCTION_PLAN-740-754.md)
- §753 m68k `locore.s` 07 반영 1 — 포함 헤더를 07 스테이징 꼴로 바꾼 후보 C10 과 확인 run (scratch 후보만; 07 변경 없음; 2026-11-06) → [plans/RECONSTRUCTION_PLAN-740-754.md](plans/RECONSTRUCTION_PLAN-740-754.md)
- §754 M4-208 구현 계획 — 07 `src/machdep/m68k/locore.s`(단위 [0x4000310, 0x4002284) 8052 B + 자료 464 B, 행 m68k-001–006; 코딩 전, 2026-11-06) → [plans/RECONSTRUCTION_PLAN-740-754.md](plans/RECONSTRUCTION_PLAN-740-754.md)
- §755 M4-209 구현 계획 — m68k `snd_link.c`(명시 구간 [0x40842fe, 0x408503e) 3392 B + `__cstring` 81 B + `__data` 8 B + `__bss` 228 B, 부분 행 m68k-246; 코딩 전, 2026-11-06) → [plans/RECONSTRUCTION_PLAN-755-771.md](plans/RECONSTRUCTION_PLAN-755-771.md)
- §756 M4-210 구현 계획 — 07 `src/machdep/m68k/snd_link.c`와 새 머리 `nextdev/snd_audio.h`(명시 구간 [0x40842fe, 0x408503e) 3392 B + `__cstring` 81 B + `__data` 8 B + 정적 bss 228 B, 부분 행 m68k-246; 코딩 전, 2026-11-06) → [plans/RECONSTRUCTION_PLAN-755-771.md](plans/RECONSTRUCTION_PLAN-755-771.md)
- §757 M4-211 진단 계획 — m68k `snd_server.c`(명시 구간 [0x4085920, 0x4087272) 6482 B + `__cstring` 416 B + `__data` 92 B + COMMON `snd_var`, 행 m68k-249·250·251 + 부분 행 m68k-252; 코딩 전, 2026-11-06) → [plans/RECONSTRUCTION_PLAN-755-771.md](plans/RECONSTRUCTION_PLAN-755-771.md)
- §758 M4-212 구현 계획 — 07 `snd_server.c` 반영과 `snd_audio.h` 정정, `snd_link` 재수락(계획 758)·`snd_server` 수락(계획 759) (코딩 전, 2026-11-06) → [plans/RECONSTRUCTION_PLAN-755-771.md](plans/RECONSTRUCTION_PLAN-755-771.md)
- §760 M4-213 진단 계획 — m68k `video.c`(명시 구간 [0x4089786, 0x408b300) 7034 B + `__const` 16 B + `__data` 316 B + 정적 bss, 부분 행 m68k-255·256; 코딩 전, 2026-11-06) → [plans/RECONSTRUCTION_PLAN-755-771.md](plans/RECONSTRUCTION_PLAN-755-771.md)
- §761 M4-214 구현 계획 — 07 `src/machdep/m68k/video.c` 반영과 수락(명시 구간 [0x4089786, 0x408b300) 7034 B + `__const` 16 B + `__data` 316 B + 정적 bss 32 B, 부분 행 m68k-255·256, CODE+BSS_INFERRED; 코딩 전, 2026-11-07) → [plans/RECONSTRUCTION_PLAN-755-771.md](plans/RECONSTRUCTION_PLAN-755-771.md)
- §762 M4-215 진단 계획 — m68k `zs.c`(명시 구간 [0x408b300, 0x408d706) 9222 B + `__cstring` 6 곳 + `__data` 112 B + 정적 bss, 행 m68k-257 + 부분 행 m68k-256; 코딩 전, 2026-11-07) → [plans/RECONSTRUCTION_PLAN-755-771.md](plans/RECONSTRUCTION_PLAN-755-771.md)
- §763 M4-216 구현 계획 — 07 `src/machdep/m68k/zs.c` 반영과 수락(명시 구간 [0x408b300, 0x408d706) 9222 B + `__cstring` 154 B + `__data` 112 B + 정적 bss 1012 B 추정, 행 m68k-257 + 부분 행 m68k-256, CODE+BSS_INFERRED; 코딩 전, 2026-11-07) → [plans/RECONSTRUCTION_PLAN-755-771.md](plans/RECONSTRUCTION_PLAN-755-771.md)
- §764 M4-217 진단·구현 계획 — m68k `tty_pty.c` 꼬리 `pts_process_putc`·`ptsputc`(명시 구간 [0x4010140, 0x40111f8) 4280 B = 기존 `tty_pty` 3936 B + 꼬리 344 B, 행 m68k-036; `__data` 4 B + 정적 bss 704 B; 07 변경 전, 2026-11-07) → [plans/RECONSTRUCTION_PLAN-755-771.md](plans/RECONSTRUCTION_PLAN-755-771.md)
- §765 M4-218 진단 계획 — m68k ADB 구역(명시 구간 [0x4064216, 0x4065bbc) 6566 B + `__cstring` 286 B + `__data` 48 B + `__const` 표 + 정적 bss 192 B, 행 m68k-209; 소스 없음: 바이트로 작성; 코딩 전, 2026-11-07) → [plans/RECONSTRUCTION_PLAN-755-771.md](plans/RECONSTRUCTION_PLAN-755-771.md)
- §766 M4-218 구현 계획 — 07 `src/machdep/m68k/adb.c` + `adb.h` 반영과 수락(명시 구간 [0x4064216, 0x4065bbc) 6566 B + `__cstring` 286 B + `__data` 48 B + `__const` 128 B + 정적 bss 192 B 추정, 행 m68k-209, CODE+BSS_INFERRED; 코딩 전, 2026-11-07) → [plans/RECONSTRUCTION_PLAN-755-771.md](plans/RECONSTRUCTION_PLAN-755-771.md)
- §767 M4-219 진단 계획 — m68k FPSP 구역(명시 구간 [0x409ab9c, 0x40a5510) 43380 B, 행 m68k-324–370(최소 바이트 23956); 참고 글 NeXTMach `fpsp/*.sa`; 진단만, 07 불변; 코딩 전, 2026-11-08) → [plans/RECONSTRUCTION_PLAN-755-771.md](plans/RECONSTRUCTION_PLAN-755-771.md)
- §768 M4-219 구현 계획 1단계 — m68k FPSP 하이브리드(명시 구간 [0x409ab9c, 0x40a5510) 43380 B, 항목 196): 바이트 기준선 B0 와 NeXTMach 치환 H1; 진단·후보 작성만, 07 불변; 코딩 전, 2026-11-08) → [plans/RECONSTRUCTION_PLAN-755-771.md](plans/RECONSTRUCTION_PLAN-755-771.md)
- §769 M4-219 구현 계획 2단계 — H1: B0 의 `.word`·덤프를 NeXTMach 줄로 치환(소스 단위·레이블·반복 방식); scratch 후보만, 07 불변; 코딩 전, 2026-11-08) → [plans/RECONSTRUCTION_PLAN-755-771.md](plans/RECONSTRUCTION_PLAN-755-771.md)
- §770 M4-219 구현 계획 3단계 — 07 `src/machdep/m68k/fpsp.s` + `fpsp.h` 반영과 수락(명시 구간 [0x409ab9c, 0x40a5510) 43380 B, 함수 표 항목 196, 완전히 덮이는 행 m68k-325–370(46), 부분 행 m68k-323·324, `OBJECT_MATCH` 예정; 코딩 전, 2026-11-08) → [plans/RECONSTRUCTION_PLAN-755-771.md](plans/RECONSTRUCTION_PLAN-755-771.md)
- §771 M4-219 H1 개선 계획 — 번역 불가 182 줄(1142 B)을 목표 레이블을 원본 바이트에서 읽어 채택(H1b; scratch 후보만, 07 불변; 코딩 전, 2026-11-08) → [plans/RECONSTRUCTION_PLAN-755-771.md](plans/RECONSTRUCTION_PLAN-755-771.md)
- §772 남은 M4 점검 — 행 단위·바이트 단위로 다시 센 결과 (조사만, 2026-11-08; 07·상태표 불변, 커밋 안 함) → [plans/RECONSTRUCTION_PLAN-772-777.md](plans/RECONSTRUCTION_PLAN-772-777.md)
- §773 남은 `__data` 7784 B 검증 계획 — 1 단계는 진단만 (사용자 결정 "가", 코딩 전, 2026-11-08; 07·상태표 불변) → [plans/RECONSTRUCTION_PLAN-772-777.md](plans/RECONSTRUCTION_PLAN-772-777.md)
- §774 m68k 자료 구간 수락 경로 — 단위 10 개(4076 B)의 07 반영·수락 계획 (코딩 전, 2026-11-08) → [plans/RECONSTRUCTION_PLAN-772-777.md](plans/RECONSTRUCTION_PLAN-772-777.md)
- §775 디스크 정리 — 중복 스테이지 디렉터리 3848 개 삭제 (사용자 지시 "디스크 정리 진행", 2026-11-08) → [plans/RECONSTRUCTION_PLAN-772-777.md](plans/RECONSTRUCTION_PLAN-772-777.md)
- §776 남은 `__data` 3700 B (`vers`·`ioconf`·`conf`) — 1 단계는 진단만 (코딩 전, 2026-11-08; 07·상태표·도구 불변) → [plans/RECONSTRUCTION_PLAN-772-777.md](plans/RECONSTRUCTION_PLAN-772-777.md)
- §777 `conf`·`ioconf`·`vers` 3664 B 의 07 반영·수락 결과 (사용자 결정 D177 "세 단위 모두", 2026-11-08; 커밋 안 함) → [plans/RECONSTRUCTION_PLAN-772-777.md](plans/RECONSTRUCTION_PLAN-772-777.md)
- §778 M6(DriverKit·ObjC) 확인과 M7(링크) 계획 (사용자 지시 "M6(DriverKit·ObjC)과 M7(링크).", 코딩 전, 2026-11-08; 07·상태표·도구·실기 불변) → [plans/RECONSTRUCTION_PLAN-778-789.md](plans/RECONSTRUCTION_PLAN-778-789.md)
- §779 D178 의 07 반영 — `__common` 선언·`fpsp` 칸·재수락·회귀 (코딩 전 계획, 2026-11-09) → [plans/RECONSTRUCTION_PLAN-778-789.md](plans/RECONSTRUCTION_PLAN-778-789.md)
- §781 `__data` 지표 갱신과 R 3·D 2 의 재현 — 계획 779–780 뒤 (코딩 전 계획, 2026-11-09) → [plans/RECONSTRUCTION_PLAN-778-789.md](plans/RECONSTRUCTION_PLAN-778-789.md)
- §782 M7 수집 링크 — 받아들인 객체만으로 (코딩 전 계획, 2026-11-09) → [plans/RECONSTRUCTION_PLAN-778-789.md](plans/RECONSTRUCTION_PLAN-778-789.md)
- §783 남은 텍스트 6 B — `swapfs_unlock` 진단(새 근거) / `nfs_attrcache_va` 는 보류 (코딩 전 계획, 2026-11-09) → [plans/RECONSTRUCTION_PLAN-778-789.md](plans/RECONSTRUCTION_PLAN-778-789.md)
- §784 D179 — `swapfs` m68k 오버레이(F2), M5 재수락·회귀, M7 수집 링크 다시 (코딩 전 계획, 2026-11-09) → [plans/RECONSTRUCTION_PLAN-778-789.md](plans/RECONSTRUCTION_PLAN-778-789.md)
- §785 `nfs_attrcache_va` 다시 조사 — 컴파일 옵션 진단 (코딩 전 계획, 2026-11-09; 07·상태표 불변) → [plans/RECONSTRUCTION_PLAN-778-789.md](plans/RECONSTRUCTION_PLAN-778-789.md)
- §786 D180 — `nfs_client` m68k 오버레이(T1), M5 재수락·회귀, M7 수집 링크 다시 (코딩 전 계획, 2026-11-09) → [plans/RECONSTRUCTION_PLAN-778-789.md](plans/RECONSTRUCTION_PLAN-778-789.md)
- §787 M7 전체 재빌드 — 지금의 07 로 296 객체를 한 run 에서 다시 컴파일하고 링크 (코딩 전 계획, 2026-11-09; 07·상태표 불변) → [plans/RECONSTRUCTION_PLAN-778-789.md](plans/RECONSTRUCTION_PLAN-778-789.md)
- §788 M8 L3 — 다시 만든 m68k 커널의 QEMU 부팅 시험 (코딩 전 계획, 2026-11-09; 07·상태표 불변) → [plans/RECONSTRUCTION_PLAN-778-789.md](plans/RECONSTRUCTION_PLAN-778-789.md)
- §789 m68k 결과의 문서 반영과 push 준비 (코딩 전 계획, 2026-11-09) → [plans/RECONSTRUCTION_PLAN-778-789.md](plans/RECONSTRUCTION_PLAN-778-789.md)
- §791 M0-SPARC-1 — SPARC 재배치 형식과 L1 비교 도구 (코딩 전 계획, 2026-11-09; 07 불변) → [plans/RECONSTRUCTION_PLAN-791-795.md](plans/RECONSTRUCTION_PLAN-791-795.md)
- §792 M0-SPARC-2 — SDK 사본, 도구 지문, ABI 탐침 (코딩 전 계획, 2026-11-12; 07 불변) → [plans/RECONSTRUCTION_PLAN-791-795.md](plans/RECONSTRUCTION_PLAN-791-795.md)
- §793 M0-SPARC-3 — 컴파일 옵션 측정 (코딩 전 계획, 2026-11-12; 07·공유 도구 불변) → [plans/RECONSTRUCTION_PLAN-791-795.md](plans/RECONSTRUCTION_PLAN-791-795.md)
- §794 M0-SPARC-4 — 옵션과 관계된 남은 차이 가르기 (코딩 전 계획, 2026-11-12; 07·공유 도구 불변) → [plans/RECONSTRUCTION_PLAN-791-795.md](plans/RECONSTRUCTION_PLAN-791-795.md)
- §795 M0-SPARC-5 — SPARC ObjC 메타데이터 읽기 (코딩 전 계획, 2026-11-12; 07·공유 도구 불변) → [plans/RECONSTRUCTION_PLAN-791-795.md](plans/RECONSTRUCTION_PLAN-791-795.md)
- §796 M2-SPARC-1 — SPARC 원본 `__TEXT,__text` 의 객체 후보 지도: 외부 기호·ObjC IMP 를 x86·m68k 재빌드 객체에 대응 (코딩 전 계획, 2026-11-13; 07·기존 도구·표 변경 없음) → [plans/RECONSTRUCTION_PLAN-796-808.md](plans/RECONSTRUCTION_PLAN-796-808.md)
- §797 M2-SPARC-2 — SPARC `__text` 구간 경계: 이름 없는 함수 진입점과 코드 참조로 정적 함수를 객체에 귀속 (코딩 전 계획, 2026-11-13; 07·기존 도구·표 변경 없음) → [plans/RECONSTRUCTION_PLAN-796-808.md](plans/RECONSTRUCTION_PLAN-796-808.md)
- §798 M2-SPARC-3 — 자료 절 표로만 쓰이는 정적 함수의 귀속과 미결정 경계 재판정 (코딩 전 계획, 2026-11-13; 07·기존 도구·표 변경 없음) → [plans/RECONSTRUCTION_PLAN-796-808.md](plans/RECONSTRUCTION_PLAN-796-808.md)
- §799 M2-SPARC-4 — 자료 절이 링크 순서를 따른다는 관찰로 코드 참조 자료 항목의 소유를 넓히고 미결정 경계 재판정 (코딩 전 계획, 2026-11-13; 07·기존 도구·표 변경 없음) → [plans/RECONSTRUCTION_PLAN-796-808.md](plans/RECONSTRUCTION_PLAN-796-808.md)
- §800 M2-SPARC-5 — SPARC 자료 절(`__data`·`__const`) 객체 지도, `__cstring`·`__bss`·`__common` 관찰 (코딩 전 계획, 2026-11-13; 07·기존 도구·표 변경 없음) → [plans/RECONSTRUCTION_PLAN-796-808.md](plans/RECONSTRUCTION_PLAN-796-808.md)
- §801 M2-SPARC-6 — SPARC 원본 `__text` 의 libc·millicode·64 비트 도움 함수를 보관된 SPARC 라이브러리 바이너리와 바이트 대조 (코딩 전 계획, 2026-11-13; 07·기존 도구·표 변경 없음) → [plans/RECONSTRUCTION_PLAN-796-808.md](plans/RECONSTRUCTION_PLAN-796-808.md)
- §802 M2-SPARC-7 — `System.sparc` 와 바이트가 같은 구간으로 미결정 `__text` 경계 재판정 (코딩 전 계획, 2026-11-13; 07·기존 도구·표 변경 없음) → [plans/RECONSTRUCTION_PLAN-796-808.md](plans/RECONSTRUCTION_PLAN-796-808.md)
- §803 M2-SPARC-8 — SPARC 객체 후보 목록 통합과 분모 (코딩 전 계획, 2026-11-13; 07·기존 도구·표 변경 없음) → [plans/RECONSTRUCTION_PLAN-796-808.md](plans/RECONSTRUCTION_PLAN-796-808.md)
- §804 M2-SPARC-9 — SPARC 함수 목록과 분모: 진입점마다 도달 분석으로 함수 범위 확인 (코딩 전 계획, 2026-11-13; 07·기존 도구·표 변경 없음) → [plans/RECONSTRUCTION_PLAN-796-808.md](plans/RECONSTRUCTION_PLAN-796-808.md)
- §805 M2-SPARC-10 — 자료 절 포인터로만 들어가는 코드의 진입점 보충과 함수 판정 재실행 (코딩 전 계획, 2026-11-13; 07·기존 도구·표 변경 없음) → [plans/RECONSTRUCTION_PLAN-796-808.md](plans/RECONSTRUCTION_PLAN-796-808.md)
- §806 M2-SPARC-11 — 코드 포인터 대상 15 의 쓰임 분류, `__text` 안 문자열 리터럴과 호출 인자로 넘겨지는 코드 시작의 보충 (코딩 전 계획, 2026-11-13; 07·기존 표 변경 없음) → [plans/RECONSTRUCTION_PLAN-796-808.md](plans/RECONSTRUCTION_PLAN-796-808.md)
- §807 M2-SPARC-12 — `call` 슬롯의 `add 즉치,%o7,%o7`(복귀 자리 옮김)을 흐름 모형에 넣고 함수 판정 재실행 (코딩 전 계획, 2026-11-13; 07·기존 도구·표 변경 없음) → [plans/RECONSTRUCTION_PLAN-796-808.md](plans/RECONSTRUCTION_PLAN-796-808.md)
- §808 M2-SPARC-13 — SPARC M2 마감 점검: 함수 판정을 객체 목록에 잇고 끝 조건을 항목별로 대조 (코딩 전 계획, 2026-11-13; 07·기존 도구·표 변경 없음) → [plans/RECONSTRUCTION_PLAN-796-808.md](plans/RECONSTRUCTION_PLAN-796-808.md)
- §809 M3-SPARC-1 — 지금의 07 과 SPARC 구성으로 이름 대응 공통부 C 227 객체를 컴파일·대조 (코딩 전 계획, 2026-11-13; 07·기존 표 변경 없음, 측정만) → [plans/RECONSTRUCTION_PLAN-809-817.md](plans/RECONSTRUCTION_PLAN-809-817.md)
- §810 M3-SPARC-2 — SPARC `machdep` 시험 머리를 시험 스테이지에만 두고 §809 의 실패 154 객체를 다시 컴파일·대조 (코딩 전 계획, 2026-11-13; 07 변경 없음, 측정만) → [plans/RECONSTRUCTION_PLAN-809-817.md](plans/RECONSTRUCTION_PLAN-809-817.md)
- §811 M3-SPARC-3 — §810 의 SPARC 시험 머리를 D068 덮어쓰기 트리 `07_kernel/v183.34/sparc/` 에 넣고 같은 결과를 재현 (코딩 전 계획, 2026-11-13; x86·m68k 트리 변경 없음) → [plans/RECONSTRUCTION_PLAN-809-817.md](plans/RECONSTRUCTION_PLAN-809-817.md)
- §812 M3-SPARC-4 — SPARC 생성물: 07 MIG 출력의 `-arch sparc` 재생성 대조와 구성 머리 목록(코딩 전 계획, 2026-11-13; 07 변경 없음, 측정만) → [plans/RECONSTRUCTION_PLAN-809-817.md](plans/RECONSTRUCTION_PLAN-809-817.md)
- §813 M3-SPARC-5 — `SIMPLE_CLOCK 1` 을 SPARC 시험 스테이지에서 재컴파일로 시험(코딩 전 계획, 2026-11-13; 07 변경 없음, 측정만) → [plans/RECONSTRUCTION_PLAN-809-817.md](plans/RECONSTRUCTION_PLAN-809-817.md)
- §814 M3-SPARC-6 — `struct _thread_call` 의 64 비트 `deadline`(SPARC 에서 8 바이트 정렬)을 시험 스테이지에서 재컴파일로 시험(코딩 전 계획, 2026-11-13; 07 변경 없음, 측정만) → [plans/RECONSTRUCTION_PLAN-809-817.md](plans/RECONSTRUCTION_PLAN-809-817.md)
- §815 M3-SPARC-7 — `SIMPLE_CLOCK 1`(§813)과 64 비트 `deadline`(§814)을 07 SPARC 덮어쓰기에 넣고 재현(코딩 전 계획, 2026-11-13; x86·m68k 트리 변경 없음) → [plans/RECONSTRUCTION_PLAN-809-817.md](plans/RECONSTRUCTION_PLAN-809-817.md)
- §816 M3-SPARC-8 — SPARC 가 물려받은 x86 구성 값 53 행의 목록화(코딩 전 계획, 2026-11-13; 07 변경 없음, 읽기 전용 표) → [plans/RECONSTRUCTION_PLAN-809-817.md](plans/RECONSTRUCTION_PLAN-809-817.md)
- §817 M3-SPARC-9 — M3 끝 조건 점검: SPARC 구조체 오프셋 탐침과 근거 집계(코딩 전 계획, 2026-11-13; 07 변경 없음) → [plans/RECONSTRUCTION_PLAN-809-817.md](plans/RECONSTRUCTION_PLAN-809-817.md)
- §818 M5-SPARC-1 — NOT_MATCH 66 객체의 차원별 분류 목록(코딩 전 계획, 2026-11-13; 07 변경 없음, 로컬 측정만, 실기 안 씀) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §819 M5-SPARC-2 — SPARC 해독기(필드 추출 + otool 꼴 글)를 만들고 원본 전체로 검증(코딩 전 계획, 2026-11-13; 07 변경 없음, 로컬만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §820 M5-SPARC-3 — 원시 바이트가 다른 70 함수의 명령 수준 서술 분류(코딩 전 계획, 2026-11-13; 07 변경 없음, 로컬만, 실기 안 씀) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §821 M5-SPARC-4 — G0·G1 14 함수 차이의 소스 가설을 SPARC·m68k 탐침 컴파일로 시험(코딩 전 계획, 2026-11-13; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §822 M5-SPARC-5 — §821 공유 후보 7 표기를 183.34 공통 덮어쓰기에 넣고 SPARC·m68k 로 재컴파일해 확인(코딩 전 계획, 2026-11-14; D186, 07 덮어쓰기 변경, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §823 M5-SPARC-6 — 함수 단위 L1 의 "자기 `__text` 다른 함수 참조" 거짓 차이를 부분 보정한 함수 판정표와 §821 V2 재판정(코딩 전 계획, 2026-11-14; 07·`l1_sparc.py` 변경 없음, 로컬만, 실기 안 씀) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §824 M5-SPARC-7 — §821 V2(`tty.c`)를 183.34 공통 덮어쓰기에 넣고 재컴파일로 확인(코딩 전 계획, 2026-11-14; D187, 07 덮어쓰기 변경, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §825 M5-SPARC-8 — bss 만 미검증인 SPARC 21 객체의 bss 자리를 참조로 추론해 판정(코딩 전 계획, 2026-11-14; 07·공유 도구 변경 없음, 로컬만, 실기 안 씀) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §826 M5-SPARC-9 — L1 이 결론을 못 낸 두 경우(모호한 데이터 배치, 짝 없는 리터럴 HI22)를 증거로 마저 판정(코딩 전 계획, 2026-11-14; 07·`l1_sparc.py` 변경 없음, 로컬만, 실기 안 씀) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §827 M5-SPARC-10 — `netbuf` `nb_free_wrapper` 의 `m_freem` 변형을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §828 M5-SPARC-11 — D190: `netbuf.c` 를 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-14; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §829 M5-SPARC-12 — 작은 차이 객체 둘(`vm_pager`·`if_venip`)의 소스 변형을 세 아키텍처 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §830 M5-SPARC-13 — D191: `if_venip.c` 183 행을 183.34 공통 덮어쓰기와 m68k 덮어쓰기에 반영(코딩 전 계획, 2026-11-14; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §831 M5-SPARC-14 — D192: `vm_pager` NeXTMach 본문의 머리 영향 측정(SPARC·m68k 전체 재컴파일, 코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §832 M5-SPARC-15 — D193: `vm_pager` NeXTMach 본문을 183.34 공통 덮어쓰기(네 파일)와 m68k 덮어쓰기에 반영(코딩 전 계획, 2026-11-14; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §833 M5-SPARC-16 — `vm_mem_region` `vm_alloc_from_regions` 의 SPARC 꼴을 원본 바이트로 써서 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §834 M5-SPARC-17 — D194: `vm_mem_region.c` 를 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-14; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §835 M5-SPARC-18 — `mach_loader` `get_macho_vnode` 의 `error` 초기화 변형을 세 아키텍처 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §836 M5-SPARC-19 — `tcp_output` 의 Net/2 `opt` 포인터 꼴을 세 아키텍처 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §837 M5-SPARC-20 — D195: `tcp_output.c` 의 Net/2 `opt` 포인터 꼴을 183.34 공통 덮어쓰기에 반영(코딩 전 계획, 2026-11-14; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §838 M5-SPARC-21 — `kern_uname` `uname` 의 SPARC 기계 이름 꼴을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §839 M5-SPARC-22 — D197: `kern_uname.c` 를 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-14; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §840 M5-SPARC-23 — `ufs_dsort` 의 고전 `disksort` 가 SPARC 원본에 없음을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §841 M5-SPARC-24 — D198: `ufs_dsort.c` 의 고전 `disksort` 빼기를 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-14; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-818-841.md](plans/RECONSTRUCTION_PLAN-818-841.md)
- §842 M5-SPARC-25 — `kern_exit` `waitpgrp` 의 레지스터 배정 차이를 세 아키텍처 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §843 M5-SPARC-26 — `ipc_kmsg` `ipc_kmsg_copyin` 의 명령 차례 차이를 세 아키텍처 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §844 M5-SPARC-27 — D199: `kern_exit`·`ipc_kmsg` 의 SPARC 남은 차이를 옵션 진단 컴파일로 살핌(코딩 전 계획, 2026-11-14; 07·옵션 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §845 M5-SPARC-28 — `miniMon` 의 `safe_prf` 끝 NUL 쓰기와 `miniMonLoop` 의 빈 루프를 세 아키텍처 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §846 M5-SPARC-29 — D200: `miniMon.c` 의 SPARC 꼴을 SPARC 덮어쓰기로 07 에 반영하고 `__bss` 자리를 판정(코딩 전 계획, 2026-11-14; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §847 M5-SPARC-30 — `spec_vnodeops` `spec_open` 의 VBLK 갈래 꼴을 세 아키텍처 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §848 M5-SPARC-31 — D201: `spec_vnodeops.c` 의 `spec_open` VBLK 꼴을 183.34 공통 덮어쓰기에 반영(코딩 전 계획, 2026-11-14; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §849 M5-SPARC-32 — `xdr_mem` 의 SPARC 정렬 검사 꼴을 원본 바이트로 작성해 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §850 M5-SPARC-33 — D202: `xdr_mem.c` 의 SPARC 정렬 검사를 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-14; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §851 M5-SPARC-34 — `nfs_vnodeops` `nfs_pagein` 의 직접 읽기 갈래가 SPARC 원본에 없음을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §852 M5-SPARC-35 — `nfs_vnodeops` `rwvp` 486 행 비교 차례를 세 아키텍처 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §853 M5-SPARC-36 — D203: `nfs_vnodeops.c` 의 SPARC 꼴(§851 `n03`)을 SPARC 덮어쓰기로 07 에 반영하고 `__bss` 자리를 판정(코딩 전 계획, 2026-11-14; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §854 M5-SPARC-37 — `vfs_bio` 의 직접 읽기 함수 넷이 SPARC 원본에 없음을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-14; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §855 M5-SPARC-38 — D204: `vfs_bio.c` 의 SPARC 꼴(§854 `v01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-14; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §856 M5-SPARC-39 — `ufs_vnodeops` 의 i386 바이트 교환(`rwip`)과 `ufs_pagein` 직접 읽기 갈래가 SPARC 원본에 없음을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §857 M5-SPARC-40 — D205: `ufs_vnodeops.c` 의 SPARC 꼴(§856 `u02`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §858 M5-SPARC-41 — `ufs_dir` 의 i386 디렉터리 바이트 교환(계획 355·370)이 SPARC 원본에 없음을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §859 M5-SPARC-42 — D206: `ufs_dir.c` 의 SPARC 꼴(§858 `d01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §860 M5-SPARC-43 — `ufs_inode` 의 i386 아이노드 바이트 교환(계획 215)이 SPARC 원본에 없음을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §861 M5-SPARC-44 — D207: `ufs_inode.c` 의 SPARC 꼴(§860 `i02`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §862 M5-SPARC-45 — `ufs_alloc` 의 i386 실린더 그룹 바이트 교환·`blkpref` 의 큰 끝 읽기(계획 214)가 SPARC 원본에 없음을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §863 M5-SPARC-46 — D208: `ufs_alloc.c` 의 SPARC 꼴(§862 `a01`)을 SPARC 덮어쓰기로 07 에 반영하고 명시 상수 배치로 OBJECT_MATCH 에 셈(코딩 전 계획, 2026-11-15; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §864 M5-SPARC-47 — `ufs_vfsops` 의 i386 슈퍼블록 바이트 교환(계획 216)이 SPARC 원본에 없음을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §865 M5-SPARC-48 — D209: `ufs_vfsops.c` 의 SPARC 꼴(§864 `v01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-842-865.md](plans/RECONSTRUCTION_PLAN-842-865.md)
- §866 M5-SPARC-49 — `tcp_input` 의 TCP 머리 필드 변환이 SPARC 원본에서는 자기 대입(NeXTMach 꼴)임을 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §867 M5-SPARC-50 — D210: `tcp_input.c` 의 SPARC 꼴(§866 `s01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §868 M5-SPARC-51 — `init_main` 의 SPARC 꼴: `classHandler` 를 `main` 앞에 정의하고 `pfind(1)` 뒤에 `kmDisableAnimation()` 을 부름(SPARC 탐침; 코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §869 M5-SPARC-52 — `init_main` 해시 지우기 루프의 소스 꼴(연쇄 대입) SPARC 탐침(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §870 M5-SPARC-53 — D212: `init_main.c` 의 SPARC 꼴(§868 `r01` + §869 `s01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §871 M5-SPARC-54 — `kern_clock` 의 SPARC 꼴: `hardclock` 의 `SIMPLE_CLOCK` 경과 시간(m68k 계획 455 꼴, 나눗셈은 C 의 64 비트 나눗셈) SPARC 탐침(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §872 M5-SPARC-55 — D213: `kern_clock.c` 의 SPARC 꼴(§871 `c01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §873 M5-SPARC-56 — `vfs_dnlc` 의 SPARC 꼴: 큐 도우미 넷을 `static inline`(m68k 계획 462·§794 의 1997 꼴) SPARC 탐침(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §874 M5-SPARC-57 — D214: `vfs_dnlc.c` 의 SPARC 꼴(§873 `d01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §875 M5-SPARC-58 — `vm_resident` 의 SPARC 꼴: `vm_page_startup` 이 `round_page(virtual_avail)` 을 돌려줌(SPARC 탐침; 코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §876 M5-SPARC-59 — D215: `vm_resident.c` 의 SPARC 꼴(§875 `r01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §877 M5-SPARC-60 — `kern_prot` 의 SPARC 꼴: `_setuid`·`_setgid` 의 `suser()` 갈래 차례(SPARC 탐침; 코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §878 M5-SPARC-61 — `kern_prot` 의 SPARC 꼴 둘째: 검사를 `if (uid == ruid || uid == svuid) ; else 오류` 로(SPARC 탐침; 코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §879 M5-SPARC-62 — `xdr_mbuf` 의 SPARC 정렬 검사 꼴(§849 `xdr_mem` `t01` 과 같은 꼴)을 원본 바이트로 작성해 SPARC 탐침으로 확인(코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §880 M5-SPARC-63 — D216: `xdr_mbuf.c` 의 SPARC 꼴(§879 `t01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-15; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §881 M5-SPARC-64 — `mach_clock` 의 SPARC 꼴: `time_of_boot` 와 그 갱신 두 줄이 없음(m68k 계획 473 꼴, SPARC 탐침; 코딩 전 계획, 2026-11-15; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §882 M5-SPARC-65 — D217: `mach_clock.c` 의 SPARC 꼴(§881 `d01`)을 SPARC 덮어쓰기로 07 에 반영하고 `__bss` 를 §825 방법으로 추론해 CODE+BSS_INFERRED 로 셈(코딩 전 계획, 2026-11-16; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §883 M5-SPARC-66 — `kern_proc` 의 SPARC 꼴: `alloc_posix_proc` 이 상수 틀 복사 대신 `memset` 뒤 `p_pid` 저장(m68k 계획 471 과 같은 자리; SPARC 탐침 세 변형; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §884 M5-SPARC-67 — D218: `kern_proc.c` 의 SPARC 꼴(§883 `c02`)을 SPARC 덮어쓰기로 07 에 반영하고 `__bss` 를 §825 방법으로 추론해 CODE+BSS_INFERRED 로 셈(코딩 전 계획, 2026-11-16; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §885 M5-SPARC-68 — `vm_kern` 의 SPARC 꼴: `kmem_alloc_prim` 의 넷째 인자 `find_space`(m68k 계획 460 꼴)와 `kmem_mb_alloc` 의 `mb_map` 하나 검사(swapfs 없음)(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §886 M5-SPARC-69 — D219: `vm_kern.c` 의 SPARC 꼴(§885 `d01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-16; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §887 M5-SPARC-70 — `kern_exec` 의 SPARC 꼴: `execve` 의 SPARC 사용자 스택 꾸리기(8 바이트 맞춤 `SA()`, 창 저장 영역 `WINDOWSIZE`, `unixproc` 안의 dyld 낱말, `PC`·`nPC`)를 원본 바이트로 작성(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §888 M5-SPARC-71 — D220: `kern_exec.c` 의 SPARC 꼴(§887 `e01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-16; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §889 M5-SPARC-72 — `ip_output` 의 SPARC 꼴: 단편화 고리 머리를 m68k 계획 459 꼴(`off = hlen;` / `for (off += len; …)`, D077)로 둔 탐침(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-866-889.md](plans/RECONSTRUCTION_PLAN-866-889.md)
- §890 M5-SPARC-73 — `ip_output` 2차 탐침: 선언부의 차례·`register` 만 바꾼 변형 열(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §891 M5-SPARC-74 — `ip_output` 3차 탐침: 단편화 고리의 체크섬 저장 꼴(계획 383 묶음)을 바꾼 변형 열(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §892 M5-SPARC-75 — `vnode_pager` 의 SPARC 꼴: `vnode_pager_truncate` 의 `swapfs_enabled` 검사가 없는 꼴(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §893 M5-SPARC-76 — D221: `vnode_pager.c` 의 SPARC 꼴(§892 `s01`)을 SPARC 덮어쓰기(공통 파일을 가림)로 07 에 반영하고 `__bss` 를 §825 방법으로 추론(코딩 전 계획, 2026-11-16; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §894 M5-SPARC-77 — `kern_fork` 의 SPARC 꼴: `insert_posix_proc` 실패 때 `mpid++` 뒤 `retry` 로 가는 꼴(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §895 M5-SPARC-78 — `kern_fork` 의 SPARC 꼴 2: §894 `f01` 에 더해 `newproc` 이 `alloc_posix_proc()` 를 먼저 부르는 꼴(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §896 M5-SPARC-79 — D222: `kern_fork.c` 의 SPARC 꼴(§895 `g01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-16; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §897 M5-SPARC-80 — `ufs_lockf` 의 SPARC 꼴: `lf_get_svnode` 가 앞으로 옮긴 그림자 vnode 를 그 자리에서 잇는 꼴(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §898 M5-SPARC-81 — `ufs_lockf` 의 SPARC 꼴 2: `lf_get_svnode` 가 새 그림자 vnode 를 다른 변수에 받는 꼴(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §899 M5-SPARC-82 — D223: `ufs_lockf.c` 의 SPARC 꼴(§898 `n01`)을 SPARC 덮어쓰기로 07 에 반영(코딩 전 계획, 2026-11-16; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §900 M5-SPARC-83 — `vfs` 의 SPARC 꼴: `smount` 이 VROOT 검사를 NeXTMach 꼴로 한 뒤 접근 검사 조건을 따로 다시 시험하는 꼴(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §901 M5-SPARC-84 — D224: `vfs.c` 의 SPARC 꼴(§900 `v01`)을 SPARC 덮어쓰기로 07 에 반영하고 `__bss` 를 §825 방법으로 추론(코딩 전 계획, 2026-11-16; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §902 M5-SPARC-85 — `kern_prot` 의 SPARC 꼴 셋째: §877 `r01` 위에 선언·연쇄 대입 차례를 바꾼 꼴(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §903 M5-SPARC-86 — `mach_loader` `get_macho_vnode` 의 두 성공 출구 꼴을 세 아키텍처 탐침으로 확인(코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §904 M5-SPARC-87 — D225 반영: `mach_loader.c` SPARC 덮어쓰기(§903 `d02`), 한 번 컴파일(코딩 전 계획, 2026-11-16; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §905 M5-SPARC-88 — `ipc_kmsg` `ipc_kmsg_copyin`: Mach4 의 죽은 `use_page_lists`·`steal_pages` 계산을 남긴 꼴을 세 아키텍처 탐침으로 확인(코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §906 M5-SPARC-89 — D226 반영: `ipc_kmsg.c` SPARC 덮어쓰기(§905 `e01`), 한 번 컴파일(코딩 전 계획, 2026-11-16; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §907 M5-SPARC-90 — `kern_exit` `waitpgrp`: `register int f` 꼴을 세 아키텍처 탐침으로 확인(코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §908 M5-SPARC-91 — D227 반영: `kern_exit.c` SPARC 덮어쓰기(공통 덮어쓰기를 가림, §907 `f01` 두 줄 꼴), 한 번 컴파일(코딩 전 계획, 2026-11-16; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-890-908.md](plans/RECONSTRUCTION_PLAN-890-908.md)
- §909 M5-SPARC-92 — `disk_label` 의 SPARC 꼴: 바이트 교환 도우미 대신 Darwin 0.1 ppc 꼴의 바이트 복사(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-909-924.md](plans/RECONSTRUCTION_PLAN-909-924.md)
- §910 M5-SPARC-93 — D228 반영: `disk_label.c` SPARC 덮어쓰기(§909 `b01`, D030 꼴), 한 번 컴파일(코딩 전 계획, 2026-11-16; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-909-924.md](plans/RECONSTRUCTION_PLAN-909-924.md)
- §911 M5-SPARC-94 — `if_vtrip` 의 SPARC 꼴: 함수 정의 차례와 `vtrip_attach` 두 곳(SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-909-924.md](plans/RECONSTRUCTION_PLAN-909-924.md)
- §912 M5-SPARC-95 — D229 반영: `if_vtrip.c` SPARC 덮어쓰기(§911 `t01`), 한 번 컴파일(코딩 전 계획, 2026-11-16; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-909-924.md](plans/RECONSTRUCTION_PLAN-909-924.md)
- §913 M5-SPARC-96 — `tty` 의 SPARC 꼴: 특수 문자 비교를 부호 없는 바이트로(`CCEQ`·1068·1121 행; SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-909-924.md](plans/RECONSTRUCTION_PLAN-909-924.md)
- §914 M5-SPARC-97 — `tty` 남은 세 차이(`ttcooked` 의 `notspecial`, `ttread` 의 남은 시간 변수, `ttwrite` 의 `ttyoutput` 고리; SPARC 탐침, §913 `c01` 위; 코딩 전 계획, 2026-11-16; 07·공통 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-909-924.md](plans/RECONSTRUCTION_PLAN-909-924.md)
- §915 M5-SPARC-98 — D230 반영: `tty.c` SPARC 덮어쓰기(§914 `e01`, 공통 파일을 가림), 한 번 컴파일, `__bss` 는 §825 방법(코딩 전 계획, 2026-11-16; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-909-924.md](plans/RECONSTRUCTION_PLAN-909-924.md)
- §916 M5-SPARC-99 — `kern_prot` 의 SPARC 꼴 넷째: 저장값의 수명(검사 뒤에 생기는 저장값) 가설을 §877 `r01` 위에서 탐침(코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-909-924.md](plans/RECONSTRUCTION_PLAN-909-924.md)
- §917 M5-SPARC-100 — `kern_prot` 의 SPARC 꼴 다섯째: 검사값과 저장값을 한 변수 `uid` 에(검사 앞 확장값, 검사 뒤 원값; SPARC 탐침; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-909-924.md](plans/RECONSTRUCTION_PLAN-909-924.md)
- §918 M5-SPARC-101 — `kern_prot` 후보 꼴의 x86·m68k 영향: 세 아키텍처 탐침(같은 소스 가정으로 탐색 범위 좁힘; 코딩 전 계획, 2026-11-16; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-909-924.md](plans/RECONSTRUCTION_PLAN-909-924.md)
- §919 M5-SPARC-102 — SPARC 남은 범위 확정: 공통부 221 이 덮지 않는 `__text` 434,084 B 를 M5 잔여·M4·M6 으로 나눔(조사 절; 코딩 전 계획, 2026-11-16; 07 변경 없음, 로컬만, 실기 안 씀) → [plans/RECONSTRUCTION_PLAN-909-924.md](plans/RECONSTRUCTION_PLAN-909-924.md)
- §920 M5-SPARC-103 — M5 잔여 첫째 `kalloc`: `caddr_t` 미선언을 푸는 세 꼴의 SPARC 탐침(코딩 전 계획, 2026-11-17; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-909-924.md](plans/RECONSTRUCTION_PLAN-909-924.md)
- §921 M5-SPARC-104 — D232 반영: `kalloc.c` SPARC 덮어쓰기(§920 `a01`), 한 번 컴파일, `__bss` 는 §825 방법(D188 단일 참조)(코딩 전 계획, 2026-11-17; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-909-924.md](plans/RECONSTRUCTION_PLAN-909-924.md)
- §922 M5-SPARC-104 — M5 잔여 둘째 `ns_timer`: i386 `divl` 인라인 asm 을 C 64비트 나눗셈으로 바꾸는 세 꼴의 SPARC 탐침(코딩 전 계획, 2026-11-17; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-909-924.md](plans/RECONSTRUCTION_PLAN-909-924.md)
- §923 M5-SPARC-105 — D233 반영: `ns_timer.c` SPARC 덮어쓰기(§922 `a01` + APSL 고지 묶음), 한 번 컴파일, `__bss` 는 §825 방법(코딩 전 계획, 2026-11-17; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-909-924.md](plans/RECONSTRUCTION_PLAN-909-924.md)
- §924 M5-SPARC-106 — M5 잔여 셋째 `kern_xxx`: `RB_COMMAND` 미선언을 푸는 두 꼴의 SPARC 탐침과 머리 꼴의 영향 측정(코딩 전 계획, 2026-11-17; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-909-924.md](plans/RECONSTRUCTION_PLAN-909-924.md)
- §925 M5-SPARC-107 — D234 반영: `bsd/sparc/reboot.h` SPARC 머리 덮어쓰기(§924 `k01`), 223 + `kern_xxx` 전체 재컴파일(코딩 전 계획, 2026-11-17; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-925-935.md](plans/RECONSTRUCTION_PLAN-925-935.md)
- §926 M5-SPARC-108 — M5 잔여 넷째 `vm_unix`: 07 글 그대로의 첫 SPARC 컴파일과 판정, 전처리 매크로 진단(코딩 전 계획, 2026-11-18; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-925-935.md](plans/RECONSTRUCTION_PLAN-925-935.md)
- §927 M5-SPARC-109 — `vm_unix` 의 `_procdup` SPARC 꼴 탐침: `#if sparc` 팔로 `flush_user_windows_to_stack()`(코딩 전 계획, 2026-11-20; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-925-935.md](plans/RECONSTRUCTION_PLAN-925-935.md)
- §928 M5-SPARC-110 — D235 반영: `vm_unix.c` SPARC 덮어쓰기(§927 `p01`), 225 객체 전체 재컴파일(코딩 전 계획, 2026-11-20; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-925-935.md](plans/RECONSTRUCTION_PLAN-925-935.md)
- §929 M5-SPARC-111 — `mach_process` 의 SPARC 꼴 탐침: `#if sparc` 빈 팔로 PC·`PSL_T` 쓰기를 뺀 두 꼴(코딩 전 계획, 2026-11-20; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-925-935.md](plans/RECONSTRUCTION_PLAN-925-935.md)
- §930 M5-SPARC-112 — D236 반영: `mach_process.c` SPARC 덮어쓰기(§929 `q01`), 226 객체 전체 재컴파일(코딩 전 계획, 2026-11-21; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-925-935.md](plans/RECONSTRUCTION_PLAN-925-935.md)
- §931 M4-SPARC-1 — SPARC 기계 의존부(M4)·DriverKit/ObjC(M6) 범위 조사와 차례 계획(코딩 전 계획, 2026-11-21; 조사만, 07·도구 불변, 실기 없음) → [plans/RECONSTRUCTION_PLAN-925-935.md](plans/RECONSTRUCTION_PLAN-925-935.md)
- §932 M4-SPARC-2 — D238 첫 단위 libc 문자열 함수 여섯의 탐침: x86 07 C 를 SPARC 로 두 깃발 묶음에서 컴파일(코딩 전 계획, 2026-11-21; 07 변경 없음, 스테이지 그대로, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-925-935.md](plans/RECONSTRUCTION_PLAN-925-935.md)
- §933 M4-SPARC-3 — libc 남은 넷(`index`·`strchr`·`strrchr`·`memchr`)의 SPARC 꼴 탐침: char 자르기 두 꼴과 원본 바이트에서 쓴 `memchr`(코딩 전 계획, 2026-11-21; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-925-935.md](plans/RECONSTRUCTION_PLAN-925-935.md)
- §934 M4-SPARC-4 — `strncat` 의 Sun SCCS `__data` 탐침(D241)(코딩 전 계획, 2026-11-22; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-925-935.md](plans/RECONSTRUCTION_PLAN-925-935.md)
- §935 M4-SPARC-5 — D239·D240·D242 반영: libc SPARC 덮어쓰기 다섯, 226 + 6 객체 전체 재컴파일(코딩 전 계획, 2026-11-22; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-925-935.md](plans/RECONSTRUCTION_PLAN-925-935.md)
- §936 M4-SPARC-6 — D243·D244·D245: 64 비트 도우미 열넷의 SPARC 탐침 — NeXT GCC 2.7.2 `libgcc2.c` 묶음(깃발 둘 `g`·`n`)과 07 m68k C 다섯(`m`)을 한 run 에서(코딩 전 계획, 2026-11-22; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-936-943.md](plans/RECONSTRUCTION_PLAN-936-943.md)
- §937 M4-SPARC-7 — D248: 나누기 넷과 `__lshldi3` 의 비인라인 꼴 SPARC 탐침(코딩 전 계획, 2026-11-22; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-936-943.md](plans/RECONSTRUCTION_PLAN-936-943.md)
- §938 M4-SPARC-8 — D247·D249·D250: 64 비트 도우미 열넷의 프로젝트 저작 C 한 파일 탐침(코딩 전 계획, 2026-11-22; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-936-943.md](plans/RECONSTRUCTION_PLAN-936-943.md)
- §939 M4-SPARC-9 — D251 반영: 64 비트 도우미 저작 C `dihelp.c` 를 SPARC 덮어쓰기로, 226 + 6 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-11-22; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-936-943.md](plans/RECONSTRUCTION_PLAN-936-943.md)
- §940 M4-SPARC-10 — D252·D253: 앞 구간 꼬리(기호 30, 10,516 B)를 원본 바이트에서 쓴 어셈블리 한 파일로 SPARC 탐침(코딩 전 계획, 2026-11-23; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-936-943.md](plans/RECONSTRUCTION_PLAN-936-943.md)
- §941 M4-SPARC-11 — D254 반영: 앞 구간 꼬리 어셈블리 `sparclib.s` 를 SPARC 덮어쓰기로, 233 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-11-23; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-936-943.md](plans/RECONSTRUCTION_PLAN-936-943.md)
- §942 M4-SPARC-12 — D255: 트랩 표·시작·창 처리(앞 구간 머리, 12,872 B)를 원본 바이트에서 만든 어셈블리 한 파일로 SPARC 탐침(코딩 전 계획, 2026-11-23; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-936-943.md](plans/RECONSTRUCTION_PLAN-936-943.md)
- §943 M4-SPARC-13 — D256 반영: 앞 구간 머리 어셈블리 `locore.s` 를 SPARC 덮어쓰기로, 234 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-11-23; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-936-943.md](plans/RECONSTRUCTION_PLAN-936-943.md)
- §944 M4-SPARC-14 — 가운데 구간(M4-c) 범위 조사와 단위 차례(코딩 전 계획, 2026-11-26; D257; 조사만, 07·도구 불변, 실기 없음) → [plans/RECONSTRUCTION_PLAN-944-954.md](plans/RECONSTRUCTION_PLAN-944-954.md)
- §945 M4-SPARC-15 — D258: 가운데 구간의 어셈블리 덩어리(11,684 B)를 원본 바이트에서 만든 어셈블리 한 파일로 SPARC 탐침(코딩 전 계획, 2026-11-26; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-944-954.md](plans/RECONSTRUCTION_PLAN-944-954.md)
- §946 M4-SPARC-16 — D259 반영: 가운데 구간 어셈블리 덩어리 `midasm.s` 를 SPARC 덮어쓰기로, 235 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-11-27; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-944-954.md](plans/RECONSTRUCTION_PLAN-944-954.md)
- §947 M4-SPARC-17 — D260: 가운데 구간의 작은 키 C 일곱 단위를 07 의 x86·m68k 파일 그대로 SPARC 로 컴파일하는 탐침(코딩 전 계획, 2026-11-27; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-944-954.md](plans/RECONSTRUCTION_PLAN-944-954.md)
- §948 M4-SPARC-18 — D261 반영: `checksum_16`·`ufs_machdep`(NeXTMach 글)을 SPARC 커널 컴파일에 넣고, 236 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-11-27; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-944-954.md](plans/RECONSTRUCTION_PLAN-944-954.md)
- §949 M4-SPARC-19 — D263: 남은 작은 키 C 다섯(`kern_machdep`·`vm_machdep`·`in_cksum`·`mem`·`cons`)의 바이트 탐침(코딩 전 계획, 2026-11-27; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-944-954.md](plans/RECONSTRUCTION_PLAN-944-954.md)
- §950 M4-SPARC-20 — D264 반영: `kern_machdep`·`vm_machdep`·`mem`·`cons` 를 같은 경로 SPARC 덮어쓰기로, 238 + 4 객체 전체 재컴파일(코딩 전 계획, 2026-11-27; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-944-954.md](plans/RECONSTRUCTION_PLAN-944-954.md)
- §951 M4-SPARC-21 — D265 `in_cksum` 진단: RTL 덤프와 한 run 여러 변형(코딩 전 계획, 2026-11-27; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-944-954.md](plans/RECONSTRUCTION_PLAN-944-954.md)
- §952 M4-SPARC-22 — D266 `in_cksum` v10 제자리 탐침(코딩 전 계획, 2026-11-27; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-944-954.md](plans/RECONSTRUCTION_PLAN-944-954.md)
- §953 M4-SPARC-23 — D267 반영: 주석을 고친 `in_cksum` v10 을 같은 경로 SPARC 덮어쓰기로, 242 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-11-27; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-944-954.md](plans/RECONSTRUCTION_PLAN-944-954.md)
- §954 M4-SPARC-24 — D268 M4-c 남은 단위 범위 조사(코딩 전 계획, 2026-11-27; 분석만, 07 불변, 실기 run 없음) → [plans/RECONSTRUCTION_PLAN-944-954.md](plans/RECONSTRUCTION_PLAN-944-954.md)
- §955 M4-SPARC-25 — D269: §954 의 객체 통째 탐침 적격 다섯을 07 글 그대로 SPARC 로 컴파일하는 탐침(코딩 전 계획, 2026-11-27; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §956 M4-SPARC-26 — D270: 작은 넷(`next_table`·`next_exception`·`APM`·`miniMonMachdep`)의 바이트 탐침(코딩 전 계획, 2026-11-27; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §957 M4-SPARC-27 — D271 반영: 작은 넷을 SPARC 덮어쓰기 새 파일 `machdep/sparc/<단위>.c` 로, 243 + 4 객체 전체 재컴파일(코딩 전 계획, 2026-11-27; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §958 M4-SPARC-28 — D272: `unix_startup` 의 바이트 탐침(코딩 전 계획, 2026-11-27; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §959 M4-SPARC-29 — D273 반영: `unix_startup` 을 SPARC 덮어쓰기 새 파일 `machdep/sparc/unix_startup.c` 로, 247 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-03; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §960 M4-SPARC-30 — D274: M4-c3 의 작은 어셈블리 조각 둘(`ev_lock` 60 B, `zs` 조각 160 B)을 원본 바이트에서 생성한 어셈블리로 바이트 탐침(코딩 전 계획, 2026-12-03; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §961 M4-SPARC-31 — D275 반영: `EventShmemLock.s`·`zsasm.s` 를 SPARC 덮어쓰기 새 파일로, 248 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-12-03; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §962 M4-SPARC-32 — D276 남은 M4-c 다시 살핌(코딩 전 계획, 2026-12-04; 분석만, 07 불변, 실기 run 없음) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §963 M4-SPARC-33 — D277: `kern_softint` 묶음의 바이트 탐침(코딩 전 계획, 2026-12-04; 07 변경 없음, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §964 M4-SPARC-34 — D278 반영: `kern_softint.c`·`machdep.c` 를 SPARC 덮어쓰기 새 파일로, 250 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-12-04; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §965 SPARC M4: `in_cksum` 구간(행 sparc-283) 바이트 탐침(D280, 2026-12-04) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §966 M4-SPARC-36 — D282·D283 반영: `intr_iom.c` 를 SPARC 덮어쓰기 새 파일로, 252 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-04; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §967 M4-SPARC-37 — D284: zs 묶음(`scsi_transport.c` 구간)의 단위·경계 사실(코딩 전, 2026-12-04; 07 불변, 실기 run 없음) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §968 M4-SPARC-38 — D286 반영: `espdma.c` 를 SPARC 덮어쓰기 새 파일로, 253 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-04; 실기는 컴파일만, 07 본 트리 불변) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §969 M4-SPARC-39 — D285: ZC(`zs` 공통 쪽)의 자료 경계 사실(코딩 전, 2026-12-04; 07 불변, 실기 run 없음) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §970 M4-SPARC-40 — D288: ZC `_zslevel6intr` 세 낱말의 RTL 진단과 변형 탐침(코딩 전 계획, 2026-12-04; 07 불변, 실기는 컴파일만; §951 꼴) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §971 M4-SPARC-41 — D289: ZC `register short v` 꼴의 단위 경로 탐침(코딩 전 계획, 2026-12-04; 07 불변, 실기는 컴파일만; §952 꼴) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §972 M4-SPARC-42 — D290 반영: `zs_common.c` 를 SPARC 덮어쓰기 새 파일로, 254 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-04; 실기는 컴파일만, 07 본 트리 불변; §968 꼴) → [plans/RECONSTRUCTION_PLAN-955-972.md](plans/RECONSTRUCTION_PLAN-955-972.md)
- §973 M4-SPARC-43 — D293: ZA(zs 묶음의 비동기 줄 쪽)의 바이트 탐침(코딩 전 계획, 2026-12-04; 07 불변, 실기는 컴파일만; §969 꼴) → [plans/RECONSTRUCTION_PLAN-973-982.md](plans/RECONSTRUCTION_PLAN-973-982.md)
- §974 M4-SPARC-44 — D294 반영: `zs_async.c` 를 SPARC 덮어쓰기 새 파일로, 255 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-04; 실기는 컴파일만, 07 본 트리 불변; §972 꼴) → [plans/RECONSTRUCTION_PLAN-973-982.md](plans/RECONSTRUCTION_PLAN-973-982.md)
- §975 M4-SPARC-45 — D296: `scsi_control.c` 묶음(§962 G10)의 단위·경계 조사와 첫 단위 고르기(읽기 전용, 2026-12-04; 07 불변, 실기 run 없음; §967.1 꼴) → [plans/RECONSTRUCTION_PLAN-973-982.md](plans/RECONSTRUCTION_PLAN-973-982.md)
- §976 M4-SPARC-46 — D297: T(`scsi_transport.c`)·C(`scsi_control.c`) 바이트 탐침(코딩 전 계획, 2026-12-04; 07 불변, 실기는 컴파일만; §963 꼴) → [plans/RECONSTRUCTION_PLAN-973-982.md](plans/RECONSTRUCTION_PLAN-973-982.md)
- §977 M4-SPARC-47 — D298 반영: `scsi_control.c`·`scsi_transport.c` 를 SPARC 덮어쓰기 새 파일로, 256 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-12-04; 실기는 컴파일만, 07 본 트리 불변; §974·§964 꼴) → [plans/RECONSTRUCTION_PLAN-973-982.md](plans/RECONSTRUCTION_PLAN-973-982.md)
- §978 M4-SPARC-48 — D300: SC(`scsi_control.c` 묶음 맨 앞, `_scsi_slave` 포함 꼴·뺀 꼴)의 바이트 탐침(코딩 전 계획, 2026-12-05; 07 불변, 실기는 컴파일만; §976·§973 꼴) → [plans/RECONSTRUCTION_PLAN-973-982.md](plans/RECONSTRUCTION_PLAN-973-982.md)
- §979 M4-SPARC-49 — D302·D303 반영: SC 의 S1 꼴 `scsi_config.c` 를 SPARC 덮어쓰기 새 파일로, 258 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-05; 실기는 컴파일만, 07 본 트리 불변; §977 꼴) → [plans/RECONSTRUCTION_PLAN-973-982.md](plans/RECONSTRUCTION_PLAN-973-982.md)
- §980 M4-SPARC-50 — D304: R(/D)(`scsi_control.c` 묶음의 셋째 단위, `_scsi_chkdma` 를 넣은 꼴·뺀 꼴)의 바이트 탐침(코딩 전 계획, 2026-12-05; 07 불변, 실기는 컴파일만; §978 꼴에 §963 의 `__bss` 판정) → [plans/RECONSTRUCTION_PLAN-973-982.md](plans/RECONSTRUCTION_PLAN-973-982.md)
- §981 M4-SPARC-51 — D305 반영: R 의 R1 꼴 `scsi_resource.c` 를 SPARC 덮어쓰기 새 파일로, 259 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-05; 실기는 컴파일만, 07 본 트리 불변; §979 꼴에 §964 의 `__bss` 추론) → [plans/RECONSTRUCTION_PLAN-973-982.md](plans/RECONSTRUCTION_PLAN-973-982.md)
- §982 M4-SPARC-52 — D306: S(`scsi_control.c` 묶음의 넷째 단위)의 바이트 탐침(코딩 전 계획, 2026-12-05; 07 불변, 실기는 컴파일만; §980 꼴) → [plans/RECONSTRUCTION_PLAN-973-982.md](plans/RECONSTRUCTION_PLAN-973-982.md)
- §983 M4-SPARC-53 — D313: ESP(`scsi_control.c` 묶음 앞쪽, §975.2 의 ESP)의 나눔 조사(읽기 전용, 2026-12-06; 07 불변, 실기 run 없음; §975 꼴) → [plans/RECONSTRUCTION_PLAN-983-990.md](plans/RECONSTRUCTION_PLAN-983-990.md)
- §984 M4-SPARC-54 — D314: ESP 의 바이트 탐침, 함수 묶음을 차례로 더해 가는 꼴(코딩 전 계획, 2026-12-06; 07 불변, 실기는 컴파일만; §982 꼴에 §983.2 의 조건) → [plans/RECONSTRUCTION_PLAN-983-990.md](plans/RECONSTRUCTION_PLAN-983-990.md)
- §985 M4-SPARC-55 — D320: 남은 M4 다시 셈(`scsi_control` 묶음 제외; 코딩 전 계획, 2026-12-07; 읽기 전용, 07 불변, 실기 run 없음; §962 꼴) → [plans/RECONSTRUCTION_PLAN-983-990.md](plans/RECONSTRUCTION_PLAN-983-990.md)
- §986 M4-SPARC-56 — D321: fb 조각(sparc-362 의 남은 8 함수)의 바이트 탐침, 한 파일 꼴과 네 파일 꼴(코딩 전 계획, 2026-12-07; 07 불변, 실기는 컴파일만; §978·§984 꼴) → [plans/RECONSTRUCTION_PLAN-983-990.md](plans/RECONSTRUCTION_PLAN-983-990.md)
- §987 M4-SPARC-57 — D322 반영: fb 조각의 F4 네 파일 `fbutil.c`·`cg14.c`·`sx.c`·`s24.c` 를 SPARC 덮어쓰기 새 파일로, 260 + 4 객체 전체 재컴파일(코딩 전 계획, 2026-12-07; 실기는 컴파일만, 07 본 트리 불변; §979·§981 꼴, 단위 넷) → [plans/RECONSTRUCTION_PLAN-983-990.md](plans/RECONSTRUCTION_PLAN-983-990.md)
- §988 M4-SPARC-58 — D323: sendsig 조각(sparc-345 `_sendsig`·`_sigreturn`)의 바이트 탐침(코딩 전 계획, 2026-12-07; 07 불변, 실기는 컴파일만; §986 꼴, 단위 하나) → [plans/RECONSTRUCTION_PLAN-983-990.md](plans/RECONSTRUCTION_PLAN-983-990.md)
- §989 M4-SPARC-59 — D324 반영: sendsig 후보(§988 p05) `unix_signal.c` 를 SPARC 덮어쓰기 새 파일로, 264 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-07; 실기는 컴파일만, 07 본 트리 불변; §987 꼴, 단위 하나) → [plans/RECONSTRUCTION_PLAN-983-990.md](plans/RECONSTRUCTION_PLAN-983-990.md)
- §990 M4-SPARC-60 — D325: 남은 M4 다시 셈(§987·§989 받아들임까지; `scsi_control` 묶음 제외; 코딩 전 계획, 2026-12-07; 읽기 전용, 07·10_tools 불변, 실기 run 없음; §985 꼴) → [plans/RECONSTRUCTION_PLAN-983-990.md](plans/RECONSTRUCTION_PLAN-983-990.md)
- §991 M4-SPARC-61 — D326: le 조각(sparc-396 다섯 함수)의 바이트 탐침, 한 파일·두 파일·세 파일 꼴(코딩 전 계획, 2026-12-07; 07 불변, 실기는 컴파일만; §986·§988 꼴) → [plans/RECONSTRUCTION_PLAN-991-1000.md](plans/RECONSTRUCTION_PLAN-991-1000.md)
- §992 M4-SPARC-62 — D327 반영: le 조각 L2 꼴(§991 p01 `lebuffer.c`·`ledma.c`)을 SPARC 덮어쓰기 새 파일 둘로, 265 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-12-07; 실기는 컴파일만, 07 본 트리 불변; §987·§989 꼴) → [plans/RECONSTRUCTION_PLAN-991-1000.md](plans/RECONSTRUCTION_PLAN-991-1000.md)
- §993 M4-SPARC-63 — D329: kdp 조각(sparc-249·250, `kdp_machdep` 꼴 16 항목)의 바이트 탐침, 한 파일 꼴(코딩 전 계획, 2026-12-07; 07 불변, 실기는 컴파일만; §980 `__bss` 판정 꼴에 `__TEXT,__const` 를 더함) → [plans/RECONSTRUCTION_PLAN-991-1000.md](plans/RECONSTRUCTION_PLAN-991-1000.md)
- §994 M4-SPARC-64 — D330 반영: kdp 조각을 SPARC 덮어쓰기 새 파일 `kdp_machdep.c` 로, 고지를 붙인 p02 탐침 뒤 267 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-07; 실기는 컴파일만, 07 본 트리 불변; §981 꼴에 m68k plans 530–531 의 `darwin01+authored` 고지 꼴) → [plans/RECONSTRUCTION_PLAN-991-1000.md](plans/RECONSTRUCTION_PLAN-991-1000.md)
- §995 M4-SPARC-65 — D332: sparc-354 조각(`_cninit`…`_dmaintr` 9 항목)의 바이트 탐침, 한 파일·두 파일·`cons.c` 덧붙임 꼴(코딩 전 계획, 2026-12-08; 07 불변, 실기는 컴파일만; §991 꼴) → [plans/RECONSTRUCTION_PLAN-991-1000.md](plans/RECONSTRUCTION_PLAN-991-1000.md)
- §996 M4-SPARC-66 — D333 반영: sparc-354 꼴 C2(§995 p03 `consconf.c`·`dma.c`)를 SPARC 덮어쓰기 새 파일 둘로, 268 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-12-08; 실기는 컴파일만, 07 본 트리 불변; §992 꼴) → [plans/RECONSTRUCTION_PLAN-991-1000.md](plans/RECONSTRUCTION_PLAN-991-1000.md)
- §997 M4-SPARC-67 — D335: 남은 M4 다시 셈(§992·§994·§996 받아들임까지; `scsi_control` 묶음 제외; 코딩 전 계획, 2026-12-08; 읽기 전용, 07·10_tools 불변, 실기 run 없음; §990 꼴) → [plans/RECONSTRUCTION_PLAN-991-1000.md](plans/RECONSTRUCTION_PLAN-991-1000.md)
- §998 M4-SPARC-68 — D336: sparc-394 마우스 조각(`_sunmouse_init`…`_mstrynextbaudrate` 10 항목)의 바이트 탐침(코딩 전 계획, 2026-12-08; 07 불변, 실기는 컴파일만) — 계획 전 사실에서 단위 문제 발견, 사용자 결정 대기 → [plans/RECONSTRUCTION_PLAN-991-1000.md](plans/RECONSTRUCTION_PLAN-991-1000.md)
- §999 M4-SPARC-69 — D337: sparc-356 peek/poke 조각(`_peek`…`_obio_match` 24 항목)의 바이트 탐침, 네 단위와 합친 꼴 셋(코딩 전 계획, 2026-12-08; 07 불변, 실기는 컴파일만; §980 `__bss` 판정에 §995 꼴 단위·꼴을 더함) → [plans/RECONSTRUCTION_PLAN-991-1000.md](plans/RECONSTRUCTION_PLAN-991-1000.md)
- §1000 M4-SPARC-70 — D338 반영: peek/poke 조각 꼴 F4(§999 p03 `peekpoke.c`·`memlist.c`·`devpath.c`·`obio.c`)를 SPARC 덮어쓰기 새 파일 넷으로, 270 + 4 객체 전체 재컴파일(코딩 전 계획, 2026-12-08; 실기는 컴파일만, 07 본 트리 불변; §996 꼴에 §994 의 `__bss` 분류) → [plans/RECONSTRUCTION_PLAN-991-1000.md](plans/RECONSTRUCTION_PLAN-991-1000.md)
- §1001 M4-SPARC-71 — D339: 시계·복사 조각(행 sparc-272–281)의 나눔 조사(읽기 전용, 2026-12-11; 07 불변, 실기 run 없음; §983 꼴) → [plans/RECONSTRUCTION_PLAN-1001-1009.md](plans/RECONSTRUCTION_PLAN-1001-1009.md)
- §1002 M4-SPARC-72 — D340: 시계·복사 두 단위의 바이트 탐침(2026-12-11; 07 불변, 실기는 컴파일만; §999 꼴) → [plans/RECONSTRUCTION_PLAN-1001-1009.md](plans/RECONSTRUCTION_PLAN-1001-1009.md)
- §1003 M4-SPARC-73 — D341 반영: 시계·복사 꼴 K2(§1002 p07 `machine_clock.c`·`fault_copy.c`)를 SPARC 덮어쓰기 새 파일 둘로, 고지·머리 주석을 고친 글을 먼저 탐침한 뒤 274 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-12-11; 실기는 컴파일만, 07 본 트리 불변; §1000 꼴에 §994 의 Darwin 고지 꼴) → [plans/RECONSTRUCTION_PLAN-1001-1009.md](plans/RECONSTRUCTION_PLAN-1001-1009.md)
- §1004 M4-SPARC-74 — D342: fillsysinfo·memerr·fpu 부분의 바이트 탐침(2026-12-11; 컴파일만, 07 불변) → [plans/RECONSTRUCTION_PLAN-1001-1009.md](plans/RECONSTRUCTION_PLAN-1001-1009.md)
- §1005 M4-SPARC-75 — D343 반영: fillsysinfo·memerr·fpu 꼴 FM_P(§1004 p04)를 SPARC 덮어쓰기 새 파일 `fillsysinfo.c`·`fpu.c` 둘로, 머리 주석을 고친 글을 먼저 탐침한 뒤 276 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-12-12; 실기는 컴파일만; §1003 꼴) → [plans/RECONSTRUCTION_PLAN-1001-1009.md](plans/RECONSTRUCTION_PLAN-1001-1009.md)
- §1006 M4-SPARC-76 — D344: 남은 M4 다시 셈(§1000·§1003·§1005 받아들임까지; `scsi_control` 묶음 제외; 코딩 전 계획, 2026-12-12; 읽기 전용, 07·10_tools 불변, 실기 run 없음; §997 꼴) → [plans/RECONSTRUCTION_PLAN-1001-1009.md](plans/RECONSTRUCTION_PLAN-1001-1009.md)
- §1007 M4-SPARC-77 — D345: pcb 단위(행 sparc-296–303)의 바이트 탐침(2026-12-13; 컴파일만, 07 불변; §1004 꼴) → [plans/RECONSTRUCTION_PLAN-1001-1009.md](plans/RECONSTRUCTION_PLAN-1001-1009.md)
- §1008 M4-SPARC-78 — D346: pcb `_set_thread_state` 의 RTL 덤프 진단(코딩 전 계획, 2026-12-13; 07 불변, 실기는 컴파일만; §951 꼴) → [plans/RECONSTRUCTION_PLAN-1001-1009.md](plans/RECONSTRUCTION_PLAN-1001-1009.md)
- §1009 M4-SPARC-79 — D347 반영: pcb 단위(§1007 p06, 꼴 P1)를 SPARC 덮어쓰기 새 파일 `pcb.c` 로, 머리 주석을 고친 글을 먼저 탐침한 뒤 278 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-18; 실기는 컴파일만; §1005 꼴) → [plans/RECONSTRUCTION_PLAN-1001-1009.md](plans/RECONSTRUCTION_PLAN-1001-1009.md)
- §1010 M4-SPARC-80 — D348: trap/syscall 조각(§1006 조각 1, 행 sparc-334–342)의 나눔 조사(읽기 전용, 2026-12-18; 07·10_tools 불변, 실기 run 없음; §1001 꼴) → [plans/RECONSTRUCTION_PLAN-1010-1021.md](plans/RECONSTRUCTION_PLAN-1010-1021.md)
- §1011 M4-SPARC-81 — D349: trap/syscall 조각 1 의 바이트 탐침, 꼴 T1·T2(2026-12-18; 컴파일만, 07 불변; §1004·§1007 꼴) → [plans/RECONSTRUCTION_PLAN-1010-1021.md](plans/RECONSTRUCTION_PLAN-1010-1021.md)
- §1012 M4-SPARC-82 — D350: trap p05 의 RTL 덤프 진단, `_fix_addr`·`_simulate_unimp` 즉치 블록의 레지스터 배정(코딩 전 계획, 2026-12-18; 07 불변, 실기는 컴파일만; §1008 꼴) → [plans/RECONSTRUCTION_PLAN-1010-1021.md](plans/RECONSTRUCTION_PLAN-1010-1021.md)
- §1013 M4-SPARC-83 — D351: GCC 지역 배정 규칙을 원문에서 읽고 trap 남은 6 B 의 변형 탐침(코딩 전 계획, 2026-12-18; 07 불변, 실기는 읽기와 컴파일만) → [plans/RECONSTRUCTION_PLAN-1010-1021.md](plans/RECONSTRUCTION_PLAN-1010-1021.md)
- §1014 M4-SPARC-84 — D352: 전역 배정 모형과 trap 남은 6 B 의 전역 배정 가설 셈(코딩 전 계획, 2026-12-18; 07 불변, 실기 쓰지 않음) → [plans/RECONSTRUCTION_PLAN-1010-1021.md](plans/RECONSTRUCTION_PLAN-1010-1021.md)
- §1015 M4-SPARC-85 — D353: `simulate_unimp` 시프트 임시값을 전역 값으로 만드는 소스 꼴 후보를 모형으로 고르기(코딩 전 계획, 2026-12-18; 07 불변, 가 단계는 실기 쓰지 않음) → [plans/RECONSTRUCTION_PLAN-1010-1021.md](plans/RECONSTRUCTION_PLAN-1010-1021.md)
- §1016 M4-SPARC-86 — D354: trap 즉치 블록의 임시값을 "흔적 없이 전역" 으로 만드는 소스 꼴(코딩 전 계획, 2026-12-18; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1010-1021.md](plans/RECONSTRUCTION_PLAN-1010-1021.md)
- §1017 M4-SPARC-87 — D355: trap 조각 §1011 되풀이 p06(세 단위, 실제 경로)(코딩 전 계획, 2026-12-18; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1010-1021.md](plans/RECONSTRUCTION_PLAN-1010-1021.md)
- §1018 M4-SPARC-88 — D356: trap 조각 1(§1017 p06, 꼴 T1)을 SPARC 덮어쓰기 새 파일 `trap.c` 로 반영, 고지를 붙인 글을 먼저 탐침한 뒤 279 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-18; 실기는 컴파일만; §1009 꼴) → [plans/RECONSTRUCTION_PLAN-1010-1021.md](plans/RECONSTRUCTION_PLAN-1010-1021.md)
- §1019 SPARC `authored` 파일의 출처 재기 — 읽기만(2026-12-18, D357) → [plans/RECONSTRUCTION_PLAN-1010-1021.md](plans/RECONSTRUCTION_PLAN-1010-1021.md)
- §1020 고지와 출처 고치기 — 참조 글을 따른 파일에 원래 고지를 넣고, `dihelp.c` 를 바이트에서 만든 `dihelp.s` 로 바꿈(코딩 전 계획, 2026-12-18, D358) → [plans/RECONSTRUCTION_PLAN-1010-1021.md](plans/RECONSTRUCTION_PLAN-1010-1021.md)
- §1021 M4-SPARC-89 — D359: 남은 M4 다시 셈(§1009·§1018 받아들임까지)과 다음 조각 A(행 sparc-294·295)의 나눔 조사(코딩 전 계획, 2026-12-18; 읽기 전용, 07·10_tools 불변, 실기 run 없음; §1006·§1010 꼴) → [plans/RECONSTRUCTION_PLAN-1010-1021.md](plans/RECONSTRUCTION_PLAN-1010-1021.md)
- §1022 M4-SPARC-90 — D360: 조각 A [0xf009a0b0, 0xf009b9d8) 6,440 B 의 바이트 탐침(코딩 전 계획, 2026-12-18; 07 불변, 실기 컴파일만) → [plans/RECONSTRUCTION_PLAN-1022-1032.md](plans/RECONSTRUCTION_PLAN-1022-1032.md)
- §1023 M4-SPARC-91 — D361: 조각 A(§1022 p04)를 SPARC 덮어쓰기 새 파일 다섯으로 07 에 반영(코딩 전 계획, 2026-12-18; 실기는 컴파일만; §1005·§1018 꼴) → [plans/RECONSTRUCTION_PLAN-1022-1032.md](plans/RECONSTRUCTION_PLAN-1022-1032.md)
- §1024 M4-SPARC-92 — D362: 조각 B [0xf009c0a8, 0xf00a6f40)(pmap 등 44,696 B)의 나눔 조사(코딩 전 계획, 2026-12-18; 읽기 전용, 07·10_tools 불변, 실기 run 없음; §1010·§1021 꼴) → [plans/RECONSTRUCTION_PLAN-1022-1032.md](plans/RECONSTRUCTION_PLAN-1022-1032.md)
- §1025 M4-SPARC-93 — D363: 조각 B 의 P5·P6 [0xf00a5308, 0xf00a6e5c) 6,996 B 의 바이트 탐침(코딩 전 계획, 2026-12-18; 07 불변, 실기 컴파일만; §1022 꼴) → [plans/RECONSTRUCTION_PLAN-1022-1032.md](plans/RECONSTRUCTION_PLAN-1022-1032.md)
- §1026 M4-SPARC-94 — D364: §1025 p05 의 세 몸(시계·비동기 오류·p4m35)을 SPARC 덮어쓰기 새 파일 셋으로 07 에 반영(코딩 전 계획, 2026-12-19; 실기는 컴파일만; §1023 꼴) → [plans/RECONSTRUCTION_PLAN-1022-1032.md](plans/RECONSTRUCTION_PLAN-1022-1032.md)
- §1027 M4-SPARC-95 — D365: 조각 B 의 P3·P4·x3 [0xf00a32fc, 0xf00a5308) 8,204 B 의 바이트 탐침(코딩 전 계획, 2026-12-19; 07 불변, 실기 컴파일만; §1025 꼴) → [plans/RECONSTRUCTION_PLAN-1022-1032.md](plans/RECONSTRUCTION_PLAN-1022-1032.md)
- §1028 M4-SPARC-96 — D366: §1027 p07 의 세 몸(기계 시작·SRMMU 시작·자원 지도)을 SPARC 덮어쓰기 새 파일 셋으로 07 에 반영(코딩 전 계획, 2026-12-19; 실기는 컴파일만; §1026 꼴) → [plans/RECONSTRUCTION_PLAN-1022-1032.md](plans/RECONSTRUCTION_PLAN-1022-1032.md)
- §1029 M4-SPARC-97 — D367: 조각 B 의 P2·x2 [0xf00a14a8, 0xf00a32fc) 7,764 B 의 바이트 탐침(코딩 전 계획, 2026-12-19; 07 불변, 실기 컴파일만; §1027 꼴) → [plans/RECONSTRUCTION_PLAN-1022-1032.md](plans/RECONSTRUCTION_PLAN-1022-1032.md)
- §1030 M4-SPARC-98 — D368: §1029 p06 의 두 글(SRMMU 관리·잠금)을 SPARC 덮어쓰기 새 파일 둘로 07 에 반영하고 `pmap.h` 를 온전히 함(코딩 전 계획, 2026-12-19; 실기는 컴파일만; §1028 꼴) → [plans/RECONSTRUCTION_PLAN-1022-1032.md](plans/RECONSTRUCTION_PLAN-1022-1032.md)
- §1031 M4-SPARC-99 — D369: 조각 B 의 P1·x1 [0xf009c0a8, 0xf00a14a8) 21,504 B(pmap 본체)의 바이트 탐침(코딩 전 계획, 2026-12-19; 07 불변, 실기 컴파일만; §1029 꼴) → [plans/RECONSTRUCTION_PLAN-1022-1032.md](plans/RECONSTRUCTION_PLAN-1022-1032.md)
- §1032 M4-SPARC-100 — D370: §1031 p04 의 pmap 본체를 SPARC 덮어쓰기 새 파일 `pmap.c` 하나로 07 에 반영하고 `pmap_srmmu.c` 의 네 함수를 값 인자로 맞춤(코딩 전 계획, 2026-12-19; 실기는 컴파일만; §1030 꼴) → [plans/RECONSTRUCTION_PLAN-1022-1032.md](plans/RECONSTRUCTION_PLAN-1022-1032.md)
- §1033 M4-SPARC-101 — D371: [0xf00aaf0c, 0xf00b1870) 26,980 B(부동소수점 에뮬레이터·PROM·장치 자동 구성)의 나눔 조사(2026-12-19; 읽기 전용, 07·10_tools 불변, 실기 run 없음; §1024 꼴) → [plans/RECONSTRUCTION_PLAN-1033-1042.md](plans/RECONSTRUCTION_PLAN-1033-1042.md)
- §1034 M4-SPARC-102 — D372: PROM 호출 함수 R 과 `_atou` [0xf00aed50, 0xf00b060c) 6,332 B 의 바이트 탐침(코딩 전 계획, 2026-12-20; 07 불변, 실기 컴파일만; §1031 꼴) → [plans/RECONSTRUCTION_PLAN-1033-1042.md](plans/RECONSTRUCTION_PLAN-1033-1042.md)
- §1035 M4-SPARC-103 — D373: §1034 p02 의 PROM 함수와 `_atou` 를 SPARC 덮어쓰기 새 파일 `prom.c`·`atou.c` 로 07 에 반영(코딩 전 계획, 2026-12-20; 실기는 컴파일만; §1028 꼴) → [plans/RECONSTRUCTION_PLAN-1033-1042.md](plans/RECONSTRUCTION_PLAN-1033-1042.md)
- §1036 M4-SPARC-104 — D374: 장치 자동 구성 묶음 C [0xf00b060c, 0xf00b1870) 4,708 B, 42 함수의 바이트 탐침(코딩 전 계획, 2026-12-20; 07 불변, 실기 컴파일만; §1034 꼴) → [plans/RECONSTRUCTION_PLAN-1033-1042.md](plans/RECONSTRUCTION_PLAN-1033-1042.md)
- §1037 M4-SPARC-105 — D375: §1036 p02 의 장치 자동 구성 42 함수를 SPARC 덮어쓰기 새 파일 `autoconf.c` 하나로 07 에 반영(코딩 전 계획, 2026-12-20; 실기는 컴파일만; §1035 꼴) → [plans/RECONSTRUCTION_PLAN-1033-1042.md](plans/RECONSTRUCTION_PLAN-1033-1042.md)
- §1038 M4-SPARC-106 — D376: 부동소수점 에뮬레이터 묶음 F 와 `_map_alloc`·`_map_free` [0xf00aaf0c, 0xf00aed50) 15,940 B 의 나눔 조사(2026-12-20; 읽기 전용, 07·10_tools 불변, 실기 run 없음; §1033 꼴) → [plans/RECONSTRUCTION_PLAN-1033-1042.md](plans/RECONSTRUCTION_PLAN-1033-1042.md)
- §1039 M4-SPARC-107 — D377: 커널 지도 주소 얻기 A 와 부동소수점 싸기·풀기·도우미 F2(29 함수, 6,396 B)의 바이트 탐침(코딩 전 계획, 2026-12-20; 07 불변, 실기 컴파일만; §1036 꼴) → [plans/RECONSTRUCTION_PLAN-1033-1042.md](plans/RECONSTRUCTION_PLAN-1033-1042.md)
- §1040 M4-SPARC-108 — D378: 부동소수점 에뮬레이터의 셈과 명령 풀이 F1 [0xf00ab068, 0xf00ad5b0) 9,544 B, 14 함수의 바이트 탐침(코딩 전 계획, 2026-12-20; 07 불변, 실기 컴파일만; §1039 꼴) → [plans/RECONSTRUCTION_PLAN-1033-1042.md](plans/RECONSTRUCTION_PLAN-1033-1042.md)
- §1041 M4-SPARC-109 — D379: §1039·§1040 p02 의 43 함수(커널 지도 주소 얻기·부동소수점 에뮬레이터)를 SPARC 덮어쓰기 새 파일 `map_alloc.c`·`fpu_sim.c` 로 07 에 반영(코딩 전 계획, 2026-12-20; 실기는 컴파일만; §1037 꼴) → [plans/RECONSTRUCTION_PLAN-1033-1042.md](plans/RECONSTRUCTION_PLAN-1033-1042.md)
- §1042 M4-SPARC-110 — D380: `scsi_control` 밖에 남은 M4 조각 12 개(12,772 B·80 항목)의 소속 조사(2026-12-20; 읽기 전용, 07·10_tools 불변, 실기 run 없음; §1038 꼴) → [plans/RECONSTRUCTION_PLAN-1033-1042.md](plans/RECONSTRUCTION_PLAN-1033-1042.md)
- §1043 M4-SPARC-111 — D381: ObjC 조각 41 항목을 M6 목록으로 옮김 + C 파일 셋 [0xf00bdce4, 0xf00bf194) 5,296 B·39 항목(`BasicConsole.c`·`FBConsole.c`·`ev.c`)의 바이트 탐침(코딩 전 계획, 2026-12-21; 07 불변, 실기 컴파일만; §1040 꼴) → [plans/RECONSTRUCTION_PLAN-1043-1057.md](plans/RECONSTRUCTION_PLAN-1043-1057.md)
- §1044 M4-SPARC-112 — D382: §1043 p02 의 39 함수(PROM 콘솔·프레임 버퍼 콘솔·이벤트 드라이버 지원)를 SPARC 덮어쓰기 새 파일 `BasicConsole.c`·`FBConsole.c`·`ev.c` 로 07 에 반영(코딩 전 계획, 2026-12-21; 실기는 컴파일만; §1041 꼴) → [plans/RECONSTRUCTION_PLAN-1043-1057.md](plans/RECONSTRUCTION_PLAN-1043-1057.md)
- §1045 SPARC-REST-1 — D383: M4 뒤 SPARC 의 남은 일 전체 조사(텍스트 덮음, ObjC 모듈, 링크에 모자란 이름, 자료)(코딩 전 계획, 2026-12-21; 읽기 전용, 07·도구 불변, 실기 없음) → [plans/RECONSTRUCTION_PLAN-1043-1057.md](plans/RECONSTRUCTION_PLAN-1043-1057.md)
- §1046 M5-SPARC-DATA-1 — D384: 기계에 매이지 않는 자료 파일 열하나의 첫 SPARC 컴파일과 원본 자료 견줌(코딩 전 계획, 2026-12-21; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1043-1057.md](plans/RECONSTRUCTION_PLAN-1043-1057.md)
- §1047 M5-SPARC-DATA-2 — D385: §1046 에서 supported 인 자료 파일 일곱을 SPARC 빌드에 반영(코딩 전 계획, 2026-12-21; 07·스테이지 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1043-1057.md](plans/RECONSTRUCTION_PLAN-1043-1057.md)
- §1048 M5-SPARC-DATA-3 — D386: 남은 자료 파일 넷의 SPARC 꼴 바이트 시험(코딩 전 계획, 2026-12-21; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1043-1057.md](plans/RECONSTRUCTION_PLAN-1043-1057.md)
- §1049 M5-SPARC-DATA-4 — D387: §1048 의 SPARC 꼴 넷을 07 에 반영(코딩 전 계획, 2026-12-21; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1043-1057.md](plans/RECONSTRUCTION_PLAN-1043-1057.md)
- §1050 SPARC-M6-0 — D388: M6(ObjC·DriverKit)을 시작하기 전의 읽기 전용 조사(코딩 전 계획, 2026-12-21; 07·도구 불변, 컴파일 없음) → [plans/RECONSTRUCTION_PLAN-1043-1057.md](plans/RECONSTRUCTION_PLAN-1043-1057.md)
- §1051 SPARC-M6-1 — D389: SPARC ObjC 배치 도구와 첫 탐침(`NXSpinLock`·`NXConditionLock`·`NXLock`)(코딩 전 계획, 2026-12-21; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1043-1057.md](plans/RECONSTRUCTION_PLAN-1043-1057.md)
- §1052 SPARC-M6-2 — D390: §1051 의 락 셋을 SPARC 빌드에 넣기(`-O2`; 코딩 전 계획, 2026-12-21; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1043-1057.md](plans/RECONSTRUCTION_PLAN-1043-1057.md)
- §1053 SPARC-M6-3 — D391: 다음 M6 묶음을 고르는 읽기 전용 조사(코딩 전 계획, 2026-12-21; 07·도구 불변, 실기 없음) → [plans/RECONSTRUCTION_PLAN-1043-1057.md](plans/RECONSTRUCTION_PLAN-1043-1057.md)
- §1054 SPARC-M6-4 — D392: 락 셋 바로 뒤 다섯 행의 SPARC 탐침(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1043-1057.md](plans/RECONSTRUCTION_PLAN-1043-1057.md)
- §1055 SPARC-M6-5 — D393: §1054 의 다섯을 `-O3` 로 SPARC 빌드에 반영, `IONetwork.m` 콜백 고침, 락 셋도 `-O3`(코딩 전 계획, 2026-12-22; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1043-1057.md](plans/RECONSTRUCTION_PLAN-1043-1057.md)
- §1056 SPARC-M6-6 — D394: `IOTokenRing.m`·`SCSIDiskThread.m` 의 SPARC 탐침(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1043-1057.md](plans/RECONSTRUCTION_PLAN-1043-1057.md)
- §1057 SPARC-M6-7 — D395: §1056 의 `IOTokenRing.m`·`SCSIDiskThread.m` 을 `-O3` 로 SPARC 빌드에 반영(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1043-1057.md](plans/RECONSTRUCTION_PLAN-1043-1057.md)
- §1058 SPARC-M6-8 — D396: `IODisplay`·`EventDriver`·`EventIO`·`IOEventSource`·`KeyMap` 의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 1회; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1058-1067.md](plans/RECONSTRUCTION_PLAN-1058-1067.md)
- §1059 SPARC-M6-9 — D396: libDriver 의 남은 파일 가운데 오디오를 뺀 열다섯의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 2회; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1058-1067.md](plans/RECONSTRUCTION_PLAN-1058-1067.md)
- §1060 SPARC-M6-10 — D396: 오디오 파일 아홉의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 3회; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1058-1067.md](plans/RECONSTRUCTION_PLAN-1058-1067.md)
- §1061 SPARC-M6-11 — D396: objc-runtime 열넷의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 4회; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1058-1067.md](plans/RECONSTRUCTION_PLAN-1058-1067.md)
- §1062 SPARC-M6-12 — D396: §1058–§1061 의 마흔넷을 SPARC 빌드에 반영(코딩 전 계획, 2026-12-22; 연속 10회의 5회; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1058-1067.md](plans/RECONSTRUCTION_PLAN-1058-1067.md)
- §1063 SPARC-M6-13 — D396: 커널 `driverkit/`·`bsd/dev/` 의 절대 경로 모듈 열둘의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 6회; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1058-1067.md](plans/RECONSTRUCTION_PLAN-1058-1067.md)
- §1064 SPARC-M6-14 — D396: `driverServerServer`(SPARC MIG 판)와 `sparc/` 상대 경로 모듈 둘의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 7회; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1058-1067.md](plans/RECONSTRUCTION_PLAN-1058-1067.md)
- §1065 SPARC-M6-15 — D396: `bsd/dev/sparc/` 의 이벤트 원천 셋의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 8회; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1058-1067.md](plans/RECONSTRUCTION_PLAN-1058-1067.md)
- §1066 SPARC-M6-16 — D396: `driverkit/sparc/` 의 세 모듈의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 9회; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1058-1067.md](plans/RECONSTRUCTION_PLAN-1058-1067.md)
- §1067 SPARC-M6-17 — D396: `swapgeneric`·`kmGraphics` 의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 10회; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1058-1067.md](plans/RECONSTRUCTION_PLAN-1058-1067.md)
- §1068 SPARC-M6-18 — D397: 탐침 전인 다섯 모듈(`km`·`kmDevice`·`TYPE5Keyboard`·`SUNMouse`·`SPARCFrameBufferDisplay`)의 SPARC 탐침(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1068-1076.md](plans/RECONSTRUCTION_PLAN-1068-1076.md)
- §1069 SPARC-M6-19 — D398: 상대 경로 모듈 셋(`IOSPARCDirectDevice`·`IOSPARCDeviceDescription`·`SPARCFrameBufferDisplay`)을 SPARC 빌드에 반영(코딩 전 계획, 2026-12-22; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1068-1076.md](plans/RECONSTRUCTION_PLAN-1068-1076.md)
- §1070 SPARC-M6-20 — D399: 행 461 의 `sparcfb` C 함수 탐침 → [plans/RECONSTRUCTION_PLAN-1068-1076.md](plans/RECONSTRUCTION_PLAN-1068-1076.md)
- §1071 SPARC-M6-21 — D400: 모듈 기록 없는 C 단위 셋(`sparcfb`·`driverServerServer`·`objc_support`)을 SPARC 빌드에 반영(코딩 전 계획, 2026-12-22; 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1068-1076.md](plans/RECONSTRUCTION_PLAN-1068-1076.md)
- §1072 SPARC-M6-22 — D401: 절대 경로 ObjC 모듈 23 을 실기의 접두 링크로 컴파일하는 탐침(코딩 전 계획, 2026-12-22; 07 불변, 컴파일만) → [plans/RECONSTRUCTION_PLAN-1068-1076.md](plans/RECONSTRUCTION_PLAN-1068-1076.md)
- §1073 SPARC M6: 절대 경로 ObjC 모듈 23 의 반영(D402, 코딩 전 2026-12-22) → [plans/RECONSTRUCTION_PLAN-1068-1076.md](plans/RECONSTRUCTION_PLAN-1068-1076.md)
- §1074 SPARC-REST-2 — D403: ObjC 모듈 73/73 뒤에 SPARC 에 남은 것의 전체 조사 + `KernDeviceDescription.m` 의 BSD 고지(코딩 전 계획, 2026-12-22; 조사는 읽기 전용, 고지는 주석만) → [plans/RECONSTRUCTION_PLAN-1068-1076.md](plans/RECONSTRUCTION_PLAN-1068-1076.md)
- §1075 SPARC-M6-DATA-1 — D404: 자료 파일 다섯(`libDriver` 의 `dma.c`·`SCSIGlobals.m`·`vers.c`, `objc-runtime` 의 `objc-globaldata.m`·`objc_vers.c`)의 SPARC 탐침(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1068-1076.md](plans/RECONSTRUCTION_PLAN-1068-1076.md)
- §1076 SPARC-M6-ASM-1 — D405: `__IOCopyMemory` 와 `_objc_msgSend` 묶음의 SPARC 탐침(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만) → [plans/RECONSTRUCTION_PLAN-1068-1076.md](plans/RECONSTRUCTION_PLAN-1068-1076.md)

## 현재 상태와 다음 일 (2026-12-22)

- m68k 는 M7·M8 까지 끝났습니다. 지금의 07 로 한 번에 다시 만든 커널이 원본과 바이트 단위로 같고(§787, run `m7p787-cc1`·`m7p787-ln1`), QEMU 에서 Workspace 까지 부팅합니다(§788). 아래 2026-11-03 항목의 m68k 수치(M5 206/208, 코드 차이가 남은 객체 2 개, M4 67 개)는 그 시점의 기록이며, 지금은 M5 코드 검증 208/208, M4 76 개입니다.
- SPARC 는 §790 총괄 계획에 따라 M0·M2·M3 를 마치고, M5 는 보류 둘만 남기고 M4 는 멈춰 둔 `scsi_control` 묶음만 남기고 M6 의 ObjC 모듈 73 을 모두 받아들였습니다(§1073; §791–1076 은 보관). M5 221 단위 집계는 OBJECT_MATCH 189 + CODE+BSS_INFERRED 28 + L1_RESOLVED_MATCH 2, 남은 2(`kern_prot`(D231 보류)·`ip_output`(보류))이고, M5 잔여 다섯 단위(§919)는 모두 받아들였습니다(`kalloc`·`ns_timer` 는 CODE+BSS_INFERRED §921·§923, `kern_xxx`·`vm_unix`·`mach_process` 는 OBJECT_MATCH §925·§928·§930). M4 는 §931 에서 범위를 정했고(M4 198,596 B, M6 219,116 B), 앞 구간 [0xf0002000, 0xf000885c) 의 원본 기호 82 를 모두 받아들였습니다(SPARC M4 장부 82, 모두 OBJECT_MATCH: libc 문자열 함수 6 §935(D239·D240·D242), 64 비트 도우미 14 `dihelp.c` §939(D251; §1020 에서 `dihelp.s` 로 바꿈, D358), 앞 구간 꼬리 30 `sparclib.s` §941(D254), 트랩 표·시작·창 처리 32 `locore.s` §943(D256)). 가운데 구간 M4-c(0xf0094288–0xf00c5f30, §944 에서 범위 조사)에서는 어셈블리 덩어리 224 `midasm.s` §946(D259)와 작은 키 C 일곱(`checksum_16`·`ufs_machdep` §948(D261·D262), `kern_machdep`·`vm_machdep`·`mem`·`cons` §950(D264), `in_cksum` §953(D267; §951 RTL 덤프 진단, §952 제자리 탐침))을 받아들여 SPARC M4 장부가 82 → 306 → 309 → 322 → 323 입니다(모두 OBJECT_MATCH). §954 조사에서 M4-c 의 키 있는 행 57(33,524 B)이 남았고, 객체 통째 탐침 적격 다섯(m68k `next_table`·`next_exception`·`APM`·`miniMonMachdep`, x86 `unix_startup`)을 찾았습니다. 이어 §955–972 에서 작은 넷 §957(D271)·`unix_startup` §959(D273)·`EventShmemLock.s`·`zsasm.s` §961(D275)·`kern_softint.c`·`machdep.c` §964(D278·D279; `machdep` 13 은 CODE+BSS_INFERRED)·`intr_iom.c` §966(D282·D283)·`espdma.c` §968(D286)·`zs_common.c` §972(D290; §970 RTL 진단으로 `register short v`)를 받아들여 SPARC M4 장부가 323 → 341 → 343 → 351 → 366 → 380 → 383 → 392(OBJECT_MATCH 379 + CODE+BSS_INFERRED 13)입니다. 이어 §973–982 에서 ZA `zs_async.c` §974(D294)·C·T `scsi_control.c`·`scsi_transport.c` §977(D298; §975 나눔 조사)·SC 의 S1 꼴 `scsi_config.c` §979(D302·D303; §978 RTL 진단으로 뒤집은 if/else)·R1 꼴 `scsi_resource.c` §981(D305; 12 이름 모두 CODE+BSS_INFERRED)를 받아들여 SPARC M4 장부가 392 → 413 → 418 → 422 → 434(OBJECT_MATCH 409 + CODE+BSS_INFERRED 25)입니다. §982 S(`scsi_control.c` 묶음 넷째 단위) 탐침은 함수 11/13 까지 맞추고 `_scsi_mname` 이 남아 D311 로 멈췄고, 이어진 §983–§984 의 ESP 나눔 조사와 바이트 탐침도 p32(MATCH 57/58, `_esp_reconnect` 의 레지스터 배정이 남음)에서 닫았습니다(D319; 07·장부 불변). 이어 §985–1000 에서 fb 네 파일 `fbutil.c`·`cg14.c`·`sx.c`·`s24.c` §987(D322)·`unix_signal.c` §989(D324)·le 두 파일 `lebuffer.c`·`ledma.c` §992(D327)·`kdp_machdep.c` §994(D330; Darwin 0.1 ppc 고지, 14 이름 CODE+BSS_INFERRED)·`consconf.c`·`dma.c` §996(D333)·peek/poke 네 파일 `peekpoke.c`·`memlist.c`·`devpath.c`·`obio.c` §1000(D338; `peekpoke`·`memlist` 의 8 이름 CODE+BSS_INFERRED)를 받아들여 SPARC M4 장부가 434 → 442 → 444 → 449 → 463 → 472 → 491(OBJECT_MATCH 444 + CODE+BSS_INFERRED 47)입니다. §997 다시 셈에서 남은 M4 는 582 항목·134,336 B(§1000 받아들임 전)였고, 마우스 조각(sparc-394)은 ObjC `bsd/dev/sparc/SUNMouse.m` 과 한 컴파일 단위라 peek/poke 조각으로 바꾸었습니다(§998, D337). 이어 §1001–1021 에서 시계·복사 `machine_clock.c`·`fault_copy.c` §1003(D341; `machine_clock` 14 이름 CODE+BSS_INFERRED)·`fillsysinfo.c`·`fpu.c` §1005(D343)·`pcb.c` §1009(D347; §1008 RTL 진단으로 volatile 읽기)·`trap.c` §1018(D356; §1012–§1016 의 배정 모형으로 남은 6 B 를 풂)를 받아들여 SPARC M4 장부가 491 → 514 → 528 → 552 → 570(OBJECT_MATCH 509 + CODE+BSS_INFERRED 61)입니다. §1019–§1020 에서 참조 글을 따른 파일 23 개에 원래 고지를 넣고 `dihelp.c` 를 `dihelp.s` 로 바꾸었습니다(D357·D358; 코드 불변). §1021 다시 셈에서 남은 M4 는 473 항목·110,792 B 였습니다(D359). 이어 §1022–1042 에서 조각 A 다섯 파일 §1023(D361)·조각 B 의 여덟 파일과 pmap 본체 `pmap.c` §1026·§1028·§1030·§1032(D364·D366·D368·D370)·`prom.c`·`atou.c` §1035(D373)·`autoconf.c` §1037(D375)·`map_alloc.c`·`fpu_sim.c` §1041(D379)를 받아들여 SPARC M4 장부가 570 → 596 → 624 → 652 → 676 → 734 → 799 → 835 → 865(OBJECT_MATCH 729 + CODE+BSS_INFERRED 136)입니다. 남은 M4 는 151 항목·32,904 B 이고, 멈춰 둔 `scsi_control` 묶음 71 항목·20,132 B 를 뺀 작은 조각 12 개의 소속을 §1042 에서 조사했습니다(D380): 41 항목·7,476 B 는 ObjC 파일 여섯의 일부(M6), 39 항목·5,296 B 는 C 파일 셋(`BasicConsole.c`·`FBConsole.c`·`ev.c`)입니다. 이어 §1043–1067 에서 그 C 파일 셋을 §1044(D382)에서 받아들여 SPARC M4 장부가 871(OBJECT_MATCH 735 + CODE+BSS_INFERRED 136)이고, 자료 파일 열하나를 §1047·§1049(D385·D387)에서 넣었습니다. §1067 때 M6 은 ObjC 모듈 73 가운데 47 을 받아들였고(OBJECT_MATCH 24, L1_RESOLVED_MATCH 15, CODE+BSS_INFERRED 2, L1_RESOLVED+BSS_INFERRED 6; §1062 까지), 남은 26 가운데 21 은 탐침이 지지되었으나 아직 07 에 없으며(§1063–§1067; 절대 경로 모듈은 실기의 SPARC 접두 링크가 필요함), 5(`km`·`kmDevice`·`TYPE5Keyboard`·`SUNMouse`·`SPARCFrameBufferDisplay`)는 탐침 전입니다. 이어 §1068–1073 에서 남은 26 을 모두 탐침하고 받아들여 ObjC 모듈 73/73 이고, 모듈 기록 없는 C 단위 셋(`sparcfb`·`driverServerServer`·`objc_support`)도 넣었습니다(실행 `m3p1073-cc`, 객체 396, 정의 없는 이름 99). §1074 에서 아직 비어 있는 원본 구간 28 을 찾았고, §1075·§1076 에서 그 가운데 일곱(자료 파일 다섯, `__IOCopyMemory`, `_objc_msgSend` 묶음)의 탐침이 모두 OBJECT_MATCH 입니다(아직 07 에 없음). §1021 까지는 커밋·푸시했고, §1022–§1076 과 이 보관은 커밋했으며 푸시하지 않았습니다. 다음 단위는 사용자 결정 대기이며, M9(L4 회귀 시험)는 보류입니다(D181).
- SPARC 의 다음 일(사용자 결정): ① 맞은 일곱 단위를 07 과 SPARC 빌드에 반영(목록은 보관 §1076.7), ② SPARC 자료 구간과 COMMON 88·`_clk_intr`, 이름 없는 구간의 임자, 보류·멈춘 단위(`kern_prot`·`ip_output`·`scsi_control` 묶음)(표와 제안은 보관 §1074.7), ③ 그 뒤 M7 링크(§790).

### 2026-11-03 기록

- x86: 07 소스로 다시 만든 커널이 원본과 바이트 단위로 같습니다. x86 이 쓰는 07 파일을 고칠 때마다 x86 전체 재빌드·링크 `cmp` 로 다시 확인합니다(마지막 s6ln·`s6p559-ln1`, §559: x86 07 `driverkit/snd_msgs.h` 의 `snd_stream_msg_t` 두 필드). x86 이 읽지 않는 07 추가(§497 의 `src/machdep/m68k`)는 x86gate 와 `m4_x86_inputs.py`(forms·명령·소스 목록)로 x86 입력이 그대로임을 확인합니다.
- m68k M5(공통부 208 객체): 206 개(99.0%)가 코드 검증되었습니다. OBJECT_MATCH 177, 명시 배치 `ufs_alloc` 1, "코드 검증 + bss 추정" 28 입니다(§488.5).
- 코드 차이가 남은 m68k 객체는 2 개입니다. 차이 내용은 §470.2 의 표(보관본)에 있습니다.
  - `nfs_client`: 레지스터 하나(d0/d1). §465·§475·§477·§489 의 꼴(§489 에서 `bcopy` 선언·명시 호출·문장 식·내장 함수까지)로 풀리지 않아 새 근거가 생길 때까지 미룹니다.
  - `swapfs`: §490–494 에서 부분 개선을 07 에 넣었습니다(D102). 숫자를 가린 실기 목록에서 29 함수 가운데 28 개가 원본과 같고, `swapfs_unlock` 만 둘째 마스크의 레지스터(3 B)가 다릅니다. L1 은 `__TEXT,__text: fail` 이므로 집계는 그대로입니다. 시도한 꼴은 §493 에 있습니다(`kdp_udp` 는 §483, `callout` 은 §484–485, `tty` 는 §486–488 에서 해결).
- 남은 객체에서 자주 나온 원인(§479–488; `tty` 에서는 부호 있는 바이트 상수 비교의 즉시값 `ffff`/`00ff` 와 `(u_char)` 0 확장 꼴도 나옴): x86 `-O3` 와 m68k `-O2` 의 정적 함수 출력 순서·인라인 차이, x86 바이트로 정해지지 않던 m68k 전용 줄(`#if i386`·`#if m68k`), 선언 형(`void`/`int`)이 바꾸는 레지스터, `#pragma CC_OPT_OFF`.
- m68k M4(머신 의존부): 목록 `06_reconstruction/m68k-m4-inventory.tsv`(§495; 188 행, 묶음 A–I)와 받아들인 객체 표 `06_reconstruction/m68k-m4-status.tsv`(§500, 도구 `m4_m68k_status.py`)가 기준입니다.
  - 받아들인 객체 67 개(OBJECT_MATCH 51, 코드 검증 + bss 자리 reference-inferred 16 — 상태 도구 `code_bss_inferred`; 2026-11-05 §736 기준. §670 앞까지 이 줄의 9 는 고치지 않은 옛 수였고, §683 뒤에도 이 줄은 60 으로 남아 있었음): `vm_unix`(07 공통 소스 그대로, §500), `checksum_16`·`dkbad`·`ufs_machdep`(§497), `cons`(§502), `bus`(§504), `nbic`(§506), `next_table`(§508), `mem`(§510), 어셈블리 `libc.s`(§512; 1194 B, 행 277–290)·`monitor.s`(§514), `machargs`(§517; 행 292–293, 1298 B + 표 660 B), `in_cksum`(§520; 행 272–273, C `in_cksum` + 파일 범위 asm `oc_cksum`, 394 B), `in_bootp`(§523; 행 261–262, NeXTMach 바탕 + x86 판 함수 넷의 바뀜, 3820 B), `autoconf`(§526; 행 210, 1904 B, 정적 bss 4 B 때문에 별도 분류 `CODE+BSS_INFERRED`), `kern_machdep`(§529; 행 275, 84 B, 본문은 원본 바이트로 씀), `kdp_machdep`(§531; 행 274, 빈 함수 13 개 104 B, i386 판 머리·시그니처), `clock`(§535; 행 266, 3394 B + 자료 72 B, NeXTMach 바탕 + 새 `rtc_tick`), `nextdbgasm`(§538; [0x4096700, 0x40967be) 190 B, 행 307 + 행 306 일부, 정적 bss 8 B 로 별도 분류), `machine_clock`(§542; 행 267–269, 1566 B + `__const` 48 B, 원본 바이트로 쓴 15 함수, 정적 bss 24 B 로 별도 분류), `dma`(§547; 행 212, 5310 B, NeXTMach 바탕 + 원본 바이트로 쓴 1997 본문 12 함수, 정적 bss 8 B 로 별도 분류), `np`(§549; 행 233, 9116 B, NeXTMach + 1997 바뀜 다섯 함수, 경고 4 줄은 known_warnings), `snd_rcv`(§551; 행 247, 24 B, NeXTMach 그대로, 생성 `sound.h`·사운드 머리 사본; §554 에서 1997 사운드 머리로 다시 받아들임), `snd_reply`(§554; 행 248, 2250 B, NeXTMach + 원본 바이트로 쓴 `ret_samples` 셋째 인수·새 `ret_formats`, 1997 `snd_var_t`(§553)·x86 07 `snd_msgs.h` 공유, `kfree` 경고 known_warnings), `snd_device`(§556; 행 242, 1602 B, NeXTMach + 원본 바이트로 쓴 1997 본문(`mon_rev` 볼륨 갈래, 외부 `snd_dev_intr`, DMA 함수 없음), NeXTMach `snd_snd.h` 사본, 정적 bss 20 B 로 별도 분류; §560 에서 새 머리로 다시 받아들임), `snd_dspcmd`(§559; [0x4080556, 0x408103e) 2792 B, 행 243 + 행 244 일부, NeXTMach + `dma_in` 세 줄, 1997 `snd_stream_msg_t`(x86 07 `snd_msgs.h` 두 필드)와 생성 `dsp.h`(`NDSP 1`)), `snd_dspdev`(§563; [0x408103e, 0x4082764) 5926 B, 행 244·245 일부, NeXTMach + 원본 바이트로 쓴 아홉 함수의 1997 꼴, 작성 이름 `DSP_SCR2_TXDEN`), `snd_dspqueue`(§566; [0x4082764, 0x40842fe) 7066 B, 행 245·246 일부, NeXTMach + 원본 바이트로 쓴 1997 바뀜(`xmit`·`task_space`·ISR 다시 읽기 등), bss 16 B 로 별도 분류), `fd_subr`(§570; 행 222, 6728 B, NeXTMach + 원본 바이트로 쓴 1997 바뀜(`fd_setbratio`·`volume_check`), 1997 `struct fd_controller`(`sczfst` 없음)를 담은 07 `fd_vars.h`, Darwin 0.1 `fd_extern.h`, pmon 머리 셋, 생성 `fd.h`(`NFD`·`NFC` 1); bss 4 B 로 별도 분류), `fd_io`(§573; 행 221, 4442 B, NeXTMach + 원본 바이트로 쓴 1997 바뀜(`fc_probe` 의 `slot_id_bmap`, `fc_intr` 의 FIFO 고리), NeXTMach `odreg.h` 사본, 생성 `sc.h`(`NSC 1` hypothesis)), `fd_driver`(§576; 행 220, 4118 B, NeXTMach + 바이트로 쓴 새 `fdsize` 와 1997 바뀜 여섯 함수(`fdioctl` 의 새 `DKIOC*` 갈래·`FDIOCREQ` 맞춘 버퍼 등)), `fd_cmds`(§579; 명시 구간 [0x406aa70, 0x406b546) 2774 B, 행 219 는 부분 행, NeXTMach + 1997 `fc_send_cmd`·`fc_dma_init`, `dma_bytes_moved` 없음), `machdep`(§600; 명시 구간 [0x40936a4, 0x4094a7c) 5080 B, 행 294–299 + 자료 16 B, NeXTMach `next/machdep.c` + 원본 바이트로 쓴 1997 바뀜(열두 함수, 새 `kernel_thread_noblock`·`callout_dispatch`·`callout_remove`, 다섯 함수 지움), 전체 `mon/global.h`(D132·D133)와 NeXTMach `next/scb.h` 사본, `thread_sleep` 경고는 known_warnings), `miniMonMachdep`(§602; 행 300, 54 B + 자료 12 B, D115 꼴의 빈 함수 여섯과 끝 항목 하나뿐인 명령 표), `next_exception`(§602; 행 301, 76 B, NeXTMach 그대로), `APM`(§604; 행 263, 118 B, Darwin 0.1 `ppc/APM.c` 그대로, 공유 머리의 COMMON `_master_cpu` 는 D136 으로 통과), `m68k_init`(§609; 행 302, 1774 B + 자료 44 B, NeXTMach `next_init.c` 의 `NeXT_init` 을 원본 바이트로 다시 쓴 1997 판, bss 8 B 로 별도 분류), `swapgeneric`(§612; 행 314, 1332 B + 자료 50 B, NeXTMach + 바이트로 정한 1997 바뀜, 생성 `sd.h`(NSD 7 hypothesis)·`rd.h`(NRD 0); bss 4 B 로 별도 분류), `shutdown`(§614; 행 313, 202 B, NeXTMach `boot()` 뒷부분을 바이트 차례로 나눈 `md_*` 셋), `vm_machdep`(§618; 명시 구간 [0x409aaf6, 0x409ab9c) 166 B, 부분 행 323·324, NeXTMach `pagemove` 그대로 + `m68k_page_size`, 함수 표 나눔 D140), `pcb`(§627; 행 308–309, 1634 B, x86 07 틀 + NeXTMach `setstatus`/`getstatus` + 원본 바이트로 쓴 몸통, D143), `trap`(§636; 행 315–320, 4610 B + 자료 170 B, NeXTMach `trap()` 등 + x86 07 틀 + 원본 바이트로 쓴 1997 몸통, 정적 표 `exframesize`, D144), 64 비트 정수 보조 함수 여섯 `ashldi3`·`bdiv`·`lshldi3`·`lshrdi3`·`udivdi3`·`umoddi3`(§637–639; 정확한 행 264·291·322 를 함수마다 한 파일로 나눔 1248 B, 원본 바이트만으로 씀, 공용 머리 `machdep/m68k/dword.h`, D145), `kernel_pmon`(§640–642; 행 276, 566 B + 자료 20 B, NeXTMach `next/kernel_pmon.c` + 원본 바이트로 쓴 `pmonlog*` 넷과 1997 자료, `pmon_flags[40]`, D146), `snd_stream`(§643–644; 명시 구간 [0x4087272, 0x408833a) 4296 B + 문자열 32 B, 부분 행 252·253, NeXTMach `nextdev/snd_stream.c` + 원본 바이트로 쓴 1997 바뀜 셋(`callout_dispatch`, `snd_deactivate_pages` 의 `SND_DIRTY_KEEP` 표지, `vm_fault` 다섯째 인자), D147), `snd_unix`(§645–646; 명시 구간 [0x408833a, 0x408844e) 276 B, 부분 행 253·254, NeXTMach `nextdev/snd_unix.c` + `thread_start` 두 인자·`port_deallocate` IPC 공간, D148), `st`(§647–652; 명시 구간 [0x408844e, 0x4089786) 4920 B + 자료 26 B, 부분 행 253–255, NeXTMach `nextdev/st.c` + 1997 바뀜(판 번호 출력·개수 표·`kmem_alloc_wired`·SIL), NeXTMach 머리 셋 사본, 생성 `st.h` NST 2, D150), `sg`(§653–655; 명시 구간 [0x407f612, 0x407ff14) 2306 B + 자료 26 B, 행 241 + 부분 행 240, NeXTMach `nextdev/sg.c` + 1997 바뀜(`sgopen` `EBUSY`, `sc_lunmask` 개수 놓아 주기·세기, get-autosense, `kmem_alloc_wired`), `sgvar.h` 사본(`SG_UNIT` 밀지 않음), 생성 `sg.h` NSG 4, D151), `sf_access`(§656–657; 명시 구간 [0x407f3c4, 0x407f612) 590 B + 문자열 38 B, 부분 행 240(`sg` 와 나눔), NeXTMach `nextdev/sf_access.c` 그대로 + include 한 줄, D152), `sd`(§658–664; 명시 구간 [0x407c574, 0x407f3c4) 11856 B + 자료 42 B, 행 238·239 + 부분 행 237·240, NeXTMach `nextdev/sd.c` + 원본 바이트로 쓴 1997 바뀜(새 `sdsize`·inquiry 검사·CD-ROM·EROFS·`DKIOCBLKSIZE` 등), `sdvar.h` 사본(`sdv_dlp_alloc`), 공유 `scsireg.h` 의 1997 `inquiry_reply`, 정적 bss 158 B 로 별도 분류, D153 — 이 머리 바꿈으로 `autoconf`·`st`(한 줄 고침)·`sg` 를 §663–664 에서 다시 받아들임), `scsi`(§665–667; 명시 구간 [0x407bd9c, 0x407c574) 2008 B, 부분 행 237, NeXTMach `nextdev/scsi.c` + 2 차원 `sc_lunmask` 바뀜, `scsi_pollcmd`·정렬 검사 없음, 정적 bss 20 B 로 별도 분류, D154), `sc`(§668–671; 명시 구간 [0x407aae0, 0x407bd9c) 4796 B + 자료 62 B, 부분 행 235–237, NeXTMach `nextdev/sc.c` + 원본 바이트로 쓴 1997 바뀜(제어 바이트·313 칩 클록과 비우기·정렬 거부 없음 등), 공유 07 `scvar.h` 의 1997 `scsi_5390_ctrl`(`s5c_dmastatus` 없음, 592 B), 정적 bss 8 B 로 별도 분류, D155 — 이 머리 바꿈으로 `sd`·`st`·`sg`·`scsi`(와 기록을 함께 쓰는 `autoconf`)를 §670–671 에서 다시 받아들임), `zscom`(§672–674; 명시 구간 [0x408d706, 0x408d9aa) 676 B + 자료 28 B, 부분 행 258·259, NeXTMach `nextdev/zscom.c` + 원본 바이트로 쓴 1997 바뀜 둘(`zsrelease` 레지스터 1 쓰기, `zsintsetup` 클록 선택), 1997 SDK `architecture/m68k/zsreg.h`·실기 `zs85C30.h` 사본, 생성 `zs.h` NZS 2 hypothesis, D156), `if_bus`(§675–676; 명시 구간 [0x408d9aa, 0x408db8a) 480 B + 자료 16 B, 부분 행 258–260, NeXTMach `nextif/if_bus.c` + 1997 바뀜 둘(`enbuf_get` 바깥 이름, `if_rbusget` 인수 셋), `if_bus.h` 사본, D157), `km`(§677–680; 정확한 행 223–226 12646 B + 자료 1816 B, NeXTMach `nextdev/km.c` + 원본 바이트로 쓴 1997 바뀜 스무 함수와 새 `kmgetc_silent`·`km_reset`, 1997 SDK m68k event/evio, 공유 07 `kmreg.h` 에 ioctl 이름 — 그래서 `clock`·`machdep`·`zscom`·`m68k_init` 를 §679–680 에서 다시 받아들임, D158), `od`(§681–683; 명시 구간 [0x4074a6c, 0x407aae0) 24692 B, 정확한 행 234 + 부분 행 235·236, NeXTMach `nextdev/od.c` + 원본 바이트로 쓴 1997 바뀜, 구성 `NOD 2`·`NOC 1` 로 `machargs`·`swapgeneric` 재수락, CODE+BSS_INFERRED, D159), `pmap`(§685–687; 정확한 행 310–312, 8858 B + 자료 20 B, NeXTMach `next/pmap.c` + `m68k_` 이름 + 원본 바이트로 쓴 1997 바뀜(인수 다섯의 `pmap_bootstrap` 등), 기계 의존 pmap 꼴은 파일 안(공유 머리는 guard 로 건너뜀), OBJECT_MATCH, D160), `ev`(§688–689; 정확한 행 213, 3650 B + 자료 36 B, NeXTMach `nextdev/ev.c` + 원본 바이트로 쓴 1997 바뀜(공유 메모리 설정을 `evmmap` 으로, 새 `ev_m_intr`·`ev_k_intr`, 보조 함수 `static inline` 등), 1997 SDK `evio.h`, ev 변수 30 개는 파일 안 `extern`, 정적 bss 88 B 로 CODE+BSS_INFERRED, D161), `ev_ioctl`(§723–724; 명시 구간 [0x4068710, 0x4068fa2) 2194 B, 행 214 + 부분 행 215, NeXTMach `nextdev/ev_ioctl.c` + 원본 바이트로 쓴 1997 바뀜(`EVIOSSCR`, 새 `EVSIO*` 여섯, 정적 `evsio_info`·`evsio_defaults`), 실기 m68k `evsio.h` 의 07 로컬 사본, OBJECT_MATCH, D162), `if_en`(§725–727; 명시 구간 [0x408db8a, 0x408fd9e) 8724 B, 함수 26 개, 부분 행 259·260, NeXTMach `nextif/if_en.c` + 원본 바이트로 쓴 1997 바뀜(새 정적 `en_getreg`·`en_putreg`·`en_regok` 등)이고 `en_tx_dmaintr`·`en_recv`·`en_send` 셋은 파일 범위 `asm`(사용자 선택), NeXTMach `if_enreg.h` 사본, 정적 bss 20 B 로 CODE+BSS_INFERRED 26/26, D163), `ev_kbd`(§723·§728–729; 명시 구간 [0x4068fa2, 0x4069eb8) 3862 B, 함수 23 개, 부분 행 215, NeXTMach `nextdev/ev_kbd.c` + 원본 바이트로 쓴 1997 바뀜, `ev_vars.h` 선언 아홉 줄은 파일 안 블록, `LLEventPost` 는 일부러 선언하지 않음(암묵 `int` 호출이 `d0` 을 드러내 임시값이 `d1` 로 감 — §728), OBJECT_MATCH 23/23, D164), `ev_mouse`(§690–736; 명시 구간 [0x4069eb8, 0x406aa70) 3000 B, 함수 18 개, 행 216·217·218 덮음·219 부분, NeXTMach `nextdev/ev_mouse.c` + 원본 바이트로 쓴 열두 함수와 새 함수 여섯(`MoveTheCursor`·`evsetup_screens`·`evdispatch`·`evretry`·정적 `ev_wait_frame`·`ev_point_to_screen`), 세 `init*` 정적은 NeXTMach 이름, `struct mouse`·`ev_vars.h` 이름은 파일 안 블록, `__data` 44 B + 정적 bss 8 B [0x40b4fb2, 0x40b4fba) 로 CODE+BSS_INFERRED 18/18, D165). §559 에서 `snd_reply`·`snd_rcv` 도 새 머리로 다시 받아들임. §495 덮은 행 91/188(부분 행 219·237·240·244·245·246·306·323·324 는 따로 셈 — 행 244·245 는 `snd_dspcmd`·`snd_dspdev`·`snd_dspqueue` 로 다 덮이지만 `exact` 0 인 부분 행은 덮은 행으로 세지 않음; 정확한 행 264·291·322 는 조각이 빈틈없이 덮어 `rows_tiled` 로 셈, §639), 행 최소 바이트 합 131430 B = M4 최소 바이트의 60.88%, 받아들인 객체 바이트 188236 B 입니다.
  - 정한 것: D103(m68k 전용 C 는 07 `src/machdep/m68k/`), D104(include 는 OPENSTEP 경로·아키텍처 머리는 `<m68k/…>`, NeXTMach 전용 머리는 `07_kernel/nextmach/` 에 두고 m68k 스테이징 `M4HEADERS` 로 넣음, §506), D105(`nbic`), D106(`next_table`), D107(`mem`: 파일 안 매크로 이름, NeXTMach 머리 `next/mmu.h`·고친 `nextdev/snd_dspreg.h`), D108(어셈블리: `-DASSEMBLER`, `cframe.h` 는 NeXTMach 사본, `gdb.h` 는 `-imacros` 경유), D109(`monitor.s`: NeXTMach `next/cpu.h` 는 어셈블리 전용으로 `<next/cpu.h>`, `spl.h` 는 SDK), D110(`machargs`: m68k 구성 `NOD 1`·`SHOW_SPACE`·`MACH_LDEBUG`·`MALLOCDEBUG`·`EVENTMETER` 0 생성 머리, `next/event_meter.h` 사본, 새 `extern` 은 `extern int`, C 는 SDK `<m68k/cpu.h>` + 파일 안 `P_DSP`·`slot_id_bmap`), D111(`in_cksum`: 한 파일 + 파일 범위 asm `oc_cksum`, 프로토타입 선언), D112(`in_bootp`: NeXTMach 바탕 m68k 파일), D113(`autoconf`: NeXTMach 머리 사본 `next/autoconf.h`·`nextdev/scsireg.h`·`nextdev/scsivar.h`, `next/cpu.h` 이름은 파일 안, 정적 bss 객체의 별도 분류), D114(`kern_machdep`: ANSI 정의, 지역 `ms`, `grade` 낱낱 if), D115(`kdp_machdep`: i386 판 APSL 머리·시그니처 + 빈 몸통), D116(`clock`: NeXTMach `next/clock.h`·`mon/nvram.h` 사본, SDK `dev/m68k/video.h`(`M4HEADERS` 의 `07_kernel/nextdev` 뿌리), cpu·scr 이름은 파일 안), D117(`nextdbgasm`: 행 일부를 덮는 명시 구간 `partial`, 새 정적 `dbgsavesp`), D118(`machine_clock`: 파일 이름, `us_timer_int`·정적 이름). 참고 머리에 이름이 없는 값은 D105·D106 에서는 숫자로, D107 에서는 파일 안 매크로로 썼습니다(사용자 선택).
  - 주의: NeXTMach `next/cpu.h`·`next/scr.h` 를 그대로 들이면 원본에 없는 COMMON(`_disk_chip`·`_scr1`)이 생깁니다(§505·§507). 컴파일 줄은 `machdep/i386/dkbad.c` 의 x86 줄에 §429 치환을 한 틀을 빌려 씁니다(§496·§503).
  - 다음 후보(2026-11-01): `next/machdep.c` 는 §600, 행 300·301 은 §602, 행 263(`PM*`)은 §604, 행 302(`m68k_init`)는 §609, 행 314(`swapgeneric`)는 §612, 행 313(`md_*` 끄기 고리)는 §614 에서 받아들였습니다; `pagemove`(행 323 일부, 명시 구간)는 §618 에서 받아들였습니다(D140·D141); 공유 m68k `struct pcb` 를 1997 배치(416 B, NeXTMach 이름)로 넓혔습니다(§620–622, D142; M5·M4 비 STABS 바이트 그대로); `pcb.c`(행 308–309)는 §627 에서 받아들였습니다(D143); 64 비트 정수 보조 함수(행 264·291·322)는 §639 에서 받아들였습니다(D145); 1997 `trap.c`(행 315–320)는 §636 에서 받아들였습니다(D144); 행 276(`kernel_pmon.c`)은 §642 에서 받아들였습니다(D146); `snd_stream`(행 252·253 일부)은 §644, `snd_unix`(행 253·254 일부)는 §646 에서 받아들였습니다(D147·D148); 1997 `struct scsi_ctrl`(공유 `nextmach/nextdev/scsivar.h`, 8×8 표)을 §648 에서 조사해 §649 에서 넣고 상태 도구의 머리 검사를 의존 머리로 좁혔습니다(D149; `autoconf` 재수락); floppy 묶음은 코드 행이 끝남(`fd_global` 은 자료만); 0x406a992–0x406aa70 의 이벤트 코드(`_evretry` 등). 사운드는 `snd_link`(행 246 나머지 [0x40842fe, 0x408503e) 3392 B — 1997 판이 libDriver 오디오 고리 `___NXAudio*` 를 통해 부르는 꼴이라 미룸, §567)·`snd_server`(행 250·251, `_snd_server_loop` 0x40859d6 앞의 정적부터 0x4087272 까지로 보임)가 남았습니다. `st.c` 는 §652, `sg.c` 는 §655, `sf_access.c` 는 §657, `sd.c` 는 §664, `scsi.c` 는 §667, `sc.c` 는 §671, `zscom.c` 는 §674, `if_bus.c` 는 §676, `km.c` 는 §679 에서 받아들였습니다(D150–D158; 행 240 은 정확한 행이 아니라 덮은 행으로 세지 않음). SCSI 묶음(`sc`·`scsi`·`sd`·`st`·`sg`·`sf_access`)은 코드가 끝남. `ev_ioctl.c` 는 §724(D162), `if_en.c` 는 §727(D163), `ev_kbd.c` 는 §729(D164), `ev_mouse.c`(행 216–218)는 §736(D165) 에서 받아들였습니다. 다음 후보(2026-11-05): `zs.c`(행 256; 그 뒤 행 257 의 `_zstrygetc` 는 NeXTMach 에 없는 이름), `nextdbg.c`(행 305)(§685 의 후보 표; `km.c` 는 §679, `od.c` 는 §683, `pmap.c` 는 §687, `ev.c` 는 §689 에서 받아들임). 그 밖: 행 305 와 행 306 의 나머지(`nextdbg.c`, `_SENDEXC`·`_inet_aton`), `tty_pty` 꼬리 `_ptsputc`(`m68k-036`, x86 공유 파일). `nextdev/dma.h` 를 쓰는 드라이버는 1997 `struct dma_chan` 배치를 담은 07 `07_kernel/nextmach/nextdev/dma.h`(§543–544, D119)를 씁니다. 함수별 비교 방법은 §521·§532.2(보관본), 받아들인 객체가 쓰는 07 머리를 그 자리 고치면 그 객체를 새 머리로 다시 받아들입니다(§554.3, 보관본).
  - 다른 세션의 이벤트 조사 §690–722(2026-11-02; 진단만, 이 세션은 읽기만 하고 재검증하지 않았음): 대상 `m68k-217` [0x406a0d0, 0x406a86a) 1946 B, 함수 13. 임시 주소 앵커 조건의 단독 진단에서 12/13 이 바이트·참조 관문을 통과했으나 `_evsetup_screens` 는 원본 148 B 대 진단 146 B(원본 indexed `lea`, 진단 `addal`)로 일치하지 않고, 익명 자료(0x40b1260–0x40b127b 초기 28 B, 0x40b4fb6 bss)의 소유·이름·크기와 미배정 행 216(`MoveTheCursor`)의 귀속은 미정입니다. §722(배율 자료 분리 정의 E/F)는 실기 run `m4p722-p1` 이 DONE·collect 까지 끝난 뒤 중단됐고(run ID 재사용 금지) 정식 검사 기록 `m4-m68k-p722-checks-20261102.json` 이 없습니다. 이 구간에서 07·상태표·DECISIONS·PROVENANCE·MODIFICATIONS 는 바뀌지 않았고(2026-11-02 시점에 이 세션이 상태 도구로 확인: 객체 63, 87/188, 128264 B), 결정 번호는 D161 이 마지막이었습니다(그 뒤 D162–D164 는 §724·§727·§729). 행 214–215 `ev_ioctl.c`·`ev_kbd.c` 구간 [0x4068710, 0x4069eb8) 6056 B, 27 항목(이름 있는 `evioctl`·`evsioctl` 과 이름 없는 둘, `ev_kbd` 23 항목 가운데 이름 21)은 연속이고 §690–722 가 건드리지 않았습니다(python). 다른 세션은 교차검토에 Codex 서브 에이전트 `gpt-6.1-terra` 를 썼고, 이 세션의 규칙(`mcp__codex__codex`, `gpt-6.1-sol`)은 그대로입니다.
  - 이 세션의 `ev_mouse` 단위 진단 §730–733(2026-11-03; 07·상태표 변경 없음, 결정 번호 D164 그대로): `evsetup_screens` 는 정수 덧셈을 오프셋 먼저로 쓰는 표기(`(EvScreen *)(screenIndex * sizeof (EvScreen) + (int)evScreen)`)로 원본 148 B 와 같아졌고(§730), 익명 자료를 번역 단위 안의 별개 `static` 으로 두면(정의 순서가 배치를 정함) 13/13 과 `__data` 가 같아졌으며(§731), `MoveTheCursor` 536 B 는 `(void)&p;`·검사 뒤 `es = evScreen;`·오프셋 먼저 덧셈·`volatile` 없는 `int` 비교의 네 표기로 같아졌습니다(§732–733 의 H4). 합친 번역 단위 I1 은 14/14 같고 `__text` 2482 B([0x4069eb8, 0x406a86a)) · `__data` 28 B 같음 · `__bss` 4 B 입니다. `evdispatch`(0x406a86a, 296 B)·`evretry`(0x406a992, 66 B)는 §734 에서 단독 진단으로 2/2 SAME 이 되었고(2026-11-05; 핵심은 네 함수 포인터 호출이 같은 하나의 지역 변수를 쓰는 것, 표 16 B 는 `__data`, 정적 4 B 는 `__bss`), 단위의 나머지는 이름 없는 보조 함수 둘(0x406a9d4 56 B·0x406aa0c 100 B; §697·§700 에서 단독 진단)의 통합 편입과 통합 TU 18 함수 일치입니다. 통합 TU 18/18 은 §735, 07 구현·수락은 §736(D165; 2026-11-05)입니다. `ev.c` 가 `extern` 으로만 쓰는 ev 변수 30 개와 이 파일이 쓰는 ev 변수들의 COMMON 정의 자리는 M7 의무로 남습니다.
  - 함수별 비교 도구 `m68k_funcbytes.py`(§521–522)는 받아들인 객체 일곱에서 모두 같음을 내도록 검증했습니다.
  - M7 링크 의무: `slot_id`·`machine_type`·`dma_chip` 등 COMMON 정의를 낼 객체, 머리의 임시 정의와 다른 객체의 `__data` 정의의 합침(§506·§508), m68k `.s` 의 `-DASSEMBLER`(§512), `next/cpu.h` 는 어셈블리 전용(§514), `_kdb_ipaddr`·`_scc_buffer`(형 모름)의 정의 객체(§517), `autoconf` 의 정적 bss 배치와 `_intr_mask`·`_intrmask` 정의 객체(§526), `_intrstat`·`_scr2`·`_timer_*`·`_new_clock_chip` 의 정의 객체(§535).
  - m68k 생성 머리(`07_kernel/v183.34/m68k/generated/`)는 모든 m68k 스테이징에 들어가므로, 바꿀 때는 M5 205 줄을 이전 스테이징과 새 스테이징에서 컴파일해 객체마다 비교합니다(§517).
  - 어셈블리 경로(묶음 A)는 §511–512 에서 세웠습니다. probe 도구는 경계가 정확하지 않은 행이 섞인 구간을 근거와 함께 명시 구간으로 받습니다(§511).
- SPARC: 재구성은 시작하지 않았습니다. SS-20 VM(`11_emulation/scripts/vm-sparc20.sh`)은 실제 Sun PROM 으로 Workspace 까지 부팅하고 개발자 CD 설치까지 마쳤습니다(`02_plan/EMULATION_PLATFORM_PLAN.md` 의 SS-20 절·"SS-20 에 개발자 CD 설치"; 2026-11-01 정리 때 고침 — 이전 글 "sparcstep 포크 진행 중, S1 미완" 은 낡은 글이었음).

## 790. SPARC 커널 재구성 총괄 계획 (코딩 전, 2026-11-09; 07·도구 불변, 조사만)
사용자 지시("sparc 커널 작업을 위한 계획부터 수립합니다.")에 따릅니다. 이 절은 전체 방향과 결정 요청만 다룹니다. 단계별 세부 계획은 각각 별도 절로 세우고, 코딩 전에 codex 검토를 받습니다. 표준 문서(`02_plan/MULTIARCH_RECONSTRUCTION_STANDARD.md`)의 M0–M9 를 따릅니다.

### 790.1 확인한 사실(이번 세션, python·실기 읽기)
| 항목 | 값 |
|---|---|
| 원본 | `03_original/sparc/binaries/mach_kernel`, 1,441,656 B, SHA-256 `287ababa…`, mk-183.34, RELEASE_SPARC, 빅엔디언, cputype 14 |
| 구성 | `__TEXT` 0xf0000000; `__text` 993,944 B(정렬 4,096 B), `__const` 23,124, `__cstring` 12,064, `__data` 201,204, `__bss` 19,192, `__common` 48,912, `__OBJC` 20 절 72,260 B; 기호 4,531(절 정의 외부 4,436, 절대 외부 95); `__text` 시작 0xf0002000; `__PAGEZERO` 8,192 |
| 이름 비교 | `__text` 외부 기호 3,268 가운데 x86 의 정의 이름 전체에 있음 2,479, m68k 의 정의 이름 전체에 있음 2,060, 둘 다 없음 760(`.div`·`.mul`·`.rem`·`.stret*`, `__fp_*`, `__ip_*`, `window_overflow` 등). 이름 일치는 후보일 뿐입니다 |
| ObjC 모듈 | `.m` 모듈 이름 73 개, 그 가운데 23 개가 절대 경로(`/private/Net/seaport/release/.sources/Sources6/mk_proj/mk-183.34/…`; `bsd/dev/sparc/*` 8, `driverkit/sparc/*` 3, `machdep/sparc/swapgeneric.m` 등). `__OBJC` 는 x86 과 절 이름 순서가 같습니다 |
| 컴파일러 | 실기 `cc -arch sparc` = `cc-744.13`, GCC 2.7.2.1; `/lib/sparc/{as,cc1obj,cpp,cpp-precomp,specs}` 있음(해시 `m0-toolchain-cross-20261009.json`) |
| SDK | 실기 `/NextDeveloper/Headers` 에 `architecture/sparc`·`bsd/sparc`·`mach/sparc` 등 있음 |
| 참고 코드 | `01_resources/upstream` 에 이름에 sparc 가 든 NeXT 머신 의존부 파일은 없습니다(`find -iname '*sparc*'` 은 `darwin01/objc/objc-msg-sparc.s` 하나뿐; 머리 미러 92 개 말고; 파일 이름 기준의 판정이며, 공통 파일 안의 조각까지 없다는 뜻은 아닙니다). 머신 의존부는 원본 바이트에서 작성하는 것(D024)이 기본입니다 |
| 재배치 | SDK `mach-o/sparc/reloc.h`: VANILLA, PAIR, HI22, LO10, WDISP22, WDISP30, SECTDIFF, HI22_SECTDIFF, LO10_SECTDIFF, PB_LA_PTR. HI22·LO10 은 각각 뒤에 자기 PAIR 항목을 가지며, 서로 짝을 이루는 것이 아닙니다 |
| millicode | `.div`·`.udiv`·`.mul`·`.rem`·`.stret*` 는 원본 `__text`(0xf0006600 부근)에 있습니다. 실기 `/lib/libcc.a` 의 SPARC 구성원은 `.udiv`·`.umul` 을 **미정의**로 참조할 뿐 정의하지 않습니다(`nm -arch sparc`). 출처는 M2 에서 판정합니다. `.stret4`·`.stret8` 은 같은 주소입니다 |
| 도구 | `macho_obj.reloc_types`·`l1_compare` 는 SPARC 를 거부합니다(§411). `objc_meta.py` 는 i386 전용이고(`:27` `require_i386`), `l2_compare.py` 등 L2 도구는 리틀엔디언 고정입니다(`:32`). 이름에 `m68k` 가 든 파이썬 도구는 47 개입니다 |
| 시험 환경 | `vm-sparc20.sh`(SS-20, 실제 OBP 2.22, `sparcstep` 빌드): Workspace 부팅과 개발자 CD 설치 완료(D181). 디스크 `openstep42-sparc-ss20.raw` 의 `/mach_kernel` 은 원본과 같은 해시입니다(python) |

### 790.2 m68k 에서 확인된 것 가운데 옮길 것
- 실제 순서는 M0 → M2 → M3 → M5(공통부를 먼저 맞춤) → M4 → M7 이었고, 표준 문서의 M4·M5 순서는 엄격하지 않습니다. 공통부 객체가 맞으면 머리·구성 오류가 빨리 드러납니다.
- 최종 관문은 "지금의 07 로 한 번에 재빌드해 원본과 파일째 같음"(§787)입니다. 처음부터 이 형태를 끝 조건으로 둡니다.
- COMMON 첫 언급 규칙, 데이터 단위 배치, `__data` 소유 추정의 도구(§778 계열)는 형식만 바꿔 쓸 수 있습니다. 숫자를 가린 설명용 목록은 `andi` 즉시값 차이의 진단을 흐렸으므로(§783; L1 자체는 모든 바이트 차이를 잡았음), 진단도 숫자를 가리지 않은 목록과 L1 을 기준으로 합니다.
- 대상 컴파일러의 RTL 덤프를 보는 진단이 레지스터 배정 문제의 실마리를 주었습니다(§785; 공개 GCC 소스는 NeXT 컴파일러의 증명이 아니고, 맞는 꼴도 원본 소스의 증명이 아닙니다). 소스 꼴 시도만 반복하지 않습니다.

### 790.3 단계와 끝 조건
1. **M0-SPARC 도구·툴체인**
   - SPARC 재배치: 790.1 의 열 형식과 각 PAIR 의 뜻(HI22·LO10 은 보완 비트, SECTDIFF 계열은 뺄 기호 값)을 SDK 머리와 실기 `otool`, 실기 링커 탐침으로 정합니다. 독립 도구 대조와 일부러 망가뜨린 입력 시험을 둡니다.
   - `__OBJC` 메타데이터 읽기(`objc_meta` 의 빅엔디언·SPARC)는 M2 의 모듈 표에 필요하므로 M0 에서 합니다. L2 비교·배치 도구도 SPARC 로 넓힙니다.
   - ABI 탐침(C·ObjC·어셈블리·MIG), 1997 컴파일러 동일성 측정(M0-2), SDK 사본과 지문 고정.
   - 끝 조건: SPARC 객체를 L1 로 비교할 수 있음, x86·m68k 회귀 통과(공유 도구 변경 때).
2. **M2 목록화**: 객체 경계(지역 기호 없음; 정렬 채움·참조·ObjC 모듈 표), 함수 분모(지연 슬롯·취소 분기·`restore`·잎 함수·간접 점프·별칭을 고려한 도달 분석), 링크 순서, 자료 절 배정, `__text` 안의 점프 표·리터럴 소유, millicode 의 출처.
3. **M3 머리·타입·구성(M5 의 선행 관문)**: 커널 `machdep/machine/*.h`, 구조체 배치, 구성 값, include 대응이 먼저 쓸 수 있어야 공통부를 컴파일할 수 있습니다(m68k §429–430). `v183.34/sparc/` 덮어쓰기(D068, 찾는 순서 sparc → common → 본 파일), 구성 옵션(`DRIVERKIT 1` 등은 원본 바이트로 확인), 빌드 옵션(`-O2`/`-O3` 등 측정), MIG 재생성.
4. **M5 공통부**: x86 07 소스와 m68k 덮어쓰기(1997 판 차이 후보)를 후보로 L1 판정.
5. **M4 머신 의존부**: `src/machdep/sparc`·`bsd/dev/sparc`·`driverkit/sparc`. 참고 코드가 없어 양이 가장 큽니다(`locore`·트랩·창 처리, `pmap`, FP 시뮬레이터 `__fp_*`, 곱셈·나눗셈 `.div` 계열은 `libcc` 구성원인지 먼저 판정).
6. **M6 DriverKit·ObjC**: 사용자 지시(2026-11-09, "ObjC 객체는 intel 버전을 응용해서 사용해도 될겁니다. 바닥부터 만들 필요는 없을거에요."): x86 07 의 ObjC·DriverKit 소스를 후보로 응용합니다. 채택은 다른 소스처럼 SPARC 원본 바이트로만 합니다. 절대 경로 모듈 이름은 x86 의 `ABSROOT` 방식을 쓸 수 있지만, 실기에 SPARC 의 접두(`/private/Net/seaport/release/.sources/Sources6/mk_proj/mk-183.34`)로 된 별도 심볼릭 링크가 필요합니다(사용자 작업).
7. **M7 링크**: `ld` 옵션·`-lcc`·`__OBJC` 절 순서·`__text` 4,096 B 정렬·세그먼트 채움·COMMON 정렬과 순서·`strip` 꼴을 원본에서 정함(m68k 의 형식을 그대로 옮기지 않습니다). 끝 조건은 §787 과 같은 한 번에 재빌드 + 파일째 비교.
8. **M8 L3(QEMU)**: SS-20, 시험 디스크 사본·새 이름·`--snapshot`. 원본이 VM 설치본과 같으면 m68k 와 같은 뜻의 절차 확인입니다.
9. **M9**: 미리 계획하지 않습니다. D181 은 m68k 에 대한 결정이며, SPARC 도 결과가 원본과 파일째 같으면 같은 이유가 적용되는지 그때 정합니다.

### 790.4 사용자 결정 요청
- **S1 도구 방식**: (가) SPARC 전용 도구(재배치·비교·작업 흐름)를 새로 두고, 필요한 m68k 도구만 골라 복사하며, 공유 파일 수정은 최소로 하고 x86·m68k 동작 회귀로 확인(권장: 끝난 m68k 도구와 그 기록을 건드리지 않음) (나) 기존 도구를 하나로 합쳐 아키텍처 인자화.
- **S2 머신 의존부 참고**: (가) 원본 바이트에서 작성, D024(권장; 막히면 그때 다시 묻기) (나) 처음부터 외부 BSD 계열 SPARC 코드를 확보. Linux 는 어느 쪽이든 제외(D055).
- **S3 M4·M5 순서**: (가) m68k 처럼 M5 먼저(권장) (나) 표준 문서대로 M4 먼저.
- **S4 L3 기준 기종**: (가) SS-20(권장) (나) SS-5.

### 790.5 위험
- 원본 빌드 경로 절대 경로 ObjC 모듈(`mk-183.34/…`)과 STABS 이외의 경로 의존.
- `sparcstep` 의 ESP 지연은 경합을 줄일 뿐입니다(D181); 시험 중 멈춤은 그때 조사합니다.
- x86 은 mk-183.34.4 이므로 공통부 후보도 판 차이가 있습니다(§410 의 9 객체 목록과 m68k 의 덮어쓰기가 출발점).
- 디스크 여유 13 GB 입니다. 스테이지 사본은 m68k 때처럼 관리합니다(§775).

### 790.6 첫 작업(결정 뒤, 별도 계획)
§791 M0-SPARC-1: SPARC 재배치 형식 조사와 `macho_obj`·`l1_compare` 확장 계획. 코딩 전에 codex 검토를 받습니다.

### 790.7 하지 않는 것
이 절에서는 07·도구·VM 을 바꾸지 않습니다. 커밋하지 않습니다.

#### 790.8 codex 검토 판정표(작업 `ky5eypszm`)
내가 틀렸던 것(먼저): ① "외부 4,436" 은 절 정의 외부 기호 수입니다(절대 외부 95 별도). ② 재배치 설명에서 HI22 와 LO10 을 서로의 짝으로 적었습니다. 각각 자기 PAIR 를 가집니다. ③ S1 의 이유를 "도구 해시 재검증 보존" 으로 적었으나, 공유 파일을 고치면 기록 재검증은 통과해도 동작이 바뀔 수 있어 근거가 약합니다. ④ ObjC 도구를 M6 일로 미뤘으나 M2 에 필요합니다. ⑤ `ABSROOT` 를 그대로 쓸 수 있다고 적었으나 접두가 다릅니다. ⑥ §783·§785 의 교훈을 넓게 적었습니다.

| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 외부 4,436·절대 95 | 내 python: `type` 0xf 4,436, 0x3 95 | ✅ 정정 |
| 이름 비교 수치는 범위 표시 필요 | 내 python 은 x86·m68k 의 전체 정의 이름 대비 | ✅ 문구 정정 |
| `m68k` 도구 44 개 | 내 python: 이름에 `m68k` 47, 시험 파일 빼면 46 | ⚖️ 수치 내 값으로 |
| 참고 코드 없음은 파일 이름 기준 | `find -iname` 결과; 범위를 문구에 적음 | ✅ |
| 재배치 열 형식, 각각 PAIR | `sparc/reloc.h:17–30` 열람 | ✅ 정정 |
| PAIR 의 내용(보완 비트, 뺄 기호 값) | 머리 주석 `SECTDIFF` 줄만 확인, 나머지는 재현 안 함; M0 에서 정한다고만 적음 | ⚖️ 조사 항목으로 |
| 공유 변경은 동작 회귀 필요, SPARC 전용 우선 | `m4_m68k_data.py:389–390` 열람(도구 자기 해시) | ✅ S1 이유 고침 |
| `objc_meta`·L2 도구가 x86 고정, M2 에 필요 | `objc_meta.py:27`, `l2_compare.py:32` 열람 | ✅ M0 으로 옮김 |
| 모듈 73·절대 23, 접두 | 내 python 정규식(23)과 `.m` 73, 접두는 출력에서 확인 | ✅ |
| `ABSROOT` 는 접두가 달라 별도 링크 필요 | `HOWTOCOMPILE.md` 1 절 예외 문단 열람 | ✅ |
| M5 앞에 M3 관문을 명시 | §429–430 기록(표준 문서 12 절 요약) | ✅ 반영 |
| 지연 슬롯 등 경계 세부 | 설계 보강 | ✅ 반영 |
| SDK 프레임 수치(64·68·92·96 B) | 재현 안 함; ABI 탐침에서 정할 항목이므로 문서에 옮기지 않음 | ⏭️ |
| `.div` 등은 libcc 에 정의 없음 | 실기 `nm -arch sparc /lib/libcc.a`: `.udiv`·`.umul` 은 `U` 만 | ✅ 표에 적음 |
| `.stret4`·`.stret8` 같은 주소 | `symbols.tsv` 내 python | ✅ |
| `__text` 0xf0002000·정렬 4096 | `macho.json` 내 python | ✅ |
| `v183.34/sparc` 은 D068 | `DECISIONS.md:72` 열람 | ✅ 문구 반영 |
| D181 은 m68k 에 대한 결정 | `DECISIONS.md` D181 열람 | ✅ 정정 |
| SS-20 `/mach_kernel` 해시 | 내 python(`ik.UFS`) | ✅ |
| §783·§785 교훈을 좁힐 것 | 해당 절 내용(§783.1, §785.8) | ✅ 정정 |

## 1077. SPARC-M6-23 — D407: 탐침이 맞은 일곱 단위(자료 파일 다섯, `memcpy`, `objc_msg`)를 07 과 SPARC 빌드에 반영(코딩 전 계획, 2026-12-22; 실기는 컴파일만)

### 1077.1 사실(python; `scratch/p1077/sim.py`)
- 탐침 §1075(기록 `m6-sparc-data-1075-20261222.json`)와 §1076(`m6-sparc-asm-1076-20261222.json`)의 일곱 단위를 `m3p1073-cc` 의 객체 396 에 더하면: 두 번 정의되는 이름 0, 겹침 0, 새 COMMON 이름 0(`_master_cpu` 는 이미 있고 크기 8 로 같음), 정의 없는 이름 99 → 81(해소 18, 새로 0), COMMON 을 빼면 264 → 246(해소 18, 새로 0).
- `m3p1073-stage` 에서 달라지는 파일 9: 더하는 것 7(`libDriver/dma.c`, `libDriver/Kernel/SCSIGlobals.m`, `libDriver/vers.c`, `objc-runtime/{objc-globaldata.m, objc_vers.c, objc-msg.s, objc-msg-sparc.s}`), 바뀌는 것 2(`driverkit/memcpy.c`: x86 글 → SPARC 글; `driverkit/KernDeviceDescription.m`: §1074 의 고지 주석).
- `KernDeviceDescription` 객체는 디버그 줄 번호만 달라지고(§1074), 컴파일 경고 셋의 줄 번호도 같이 밀림(머리 +2, 고지 +33).
- 기준 명령 파일 `m3p1073-cc.cmd` 의 첫 줄은 `ABSROOT sparc` 이고 이번 새 단위에는 절대 경로가 없음. 지금 도구는 새 단위만 보고 이 줄을 넣으므로 그대로 쓰면 빠짐.

### 1077.2 07 의 변경
1. SPARC 오버레이 새 파일 넷 `07_kernel/v183.34/sparc/src/{driverkit/memcpy.c, driverkit/libDriver/vers.c, objc-runtime/objc_vers.c, objc-runtime/objc-msg-sparc.s}`: 탐침 글 바이트 그대로. 07 의 다른 파일은 그대로이므로 x86·m68k 입력은 달라지지 않음(관문이 확인).
2. PROVENANCE 새 행 4, MODIFICATIONS 새 행 4. `memcpy.c`·`objc-msg-sparc.s` 는 "nearly the same as Darwin 0.1 …"(D030·D047, 라이선스 판단 D017), `vers.c`·`objc_vers.c` 는 생성기 출력 꼴(D024).

### 1077.3 탐침·도구·실행
1. 07 의 글로 탐침을 다시 함(`1077-p01`, 바탕 `m3p1073-stage`, 단위 7 + `KernDeviceDescription`): 상태가 §1075·§1076 과 같고 객체도 실행 폴더 이름 밖에서 같아야 함. `KernDeviceDescription` 은 새 글의 탐침(앞 등급과 같아야 함).
2. `stage_sparc.py --plan 1077`: 표 `stage_sparc_add/1077.json`(07 의 글 다섯; `KernDeviceDescription.m` 은 §1073 표의 것을 바꿈), 오버레이 넷 등록, `precheck_1077`, 관문 `sparc1073`(되돌린 나무 `pre1077_tree.py` 안의 `pre1074_tree.py` 에서 §1073 스테이지를 다시 만들어 같음을 봄).
3. `m6_sparc_adopt.py`(앞 설정의 결과는 그대로여야 함):
   (가) 종류 `data`·`asm`: 행·글이 없는 판정도 받음. 등급은 `OBJECT_MATCH`; 자리를 내용으로 정한 `libDriver_vers` 는 `OBJECT_MATCH (place by content)` 로 따로 셈.
   (나) `data` 단위: 설정 `rest`(§1074 의 조사 기록)로, 구간이 그 기록의 열린 구간이고 기록의 객체가 기준 실행의 객체와 같으며 새 자료 자리끼리 겹치지 않음을 봄.
   (다) `ABSROOT` 줄과 표지 검사: 새 단위뿐 아니라 기준 줄에 `@ABS/` 가 있어도 넣음.
   (라) 앞 객체의 로그가 달라도 되는 곳은 `debug_only` 객체의 줄뿐이고, 그 로그는 탐침의 것과 같아야 함(이미 보는 조건).
4. 실행 `m3p1077-cc` = `m3p1073-cc` 의 790 줄 + 새 14 줄, 객체 403.

### 1077.4 받아들임 조건과 예측
§1073 과 같음. 스테이지 1171 파일, 사전 검사 36, 관문 107. 앞 객체 396: 395 는 실행 폴더 이름 밖에서 같고 `KernDeviceDescription` 은 디버그 기록만 다름. 새 일곱은 탐침 객체와 같음. 이름 셈은 1077.1 과 같음. `__bss` 객체 60 그대로. 앞 반영 비교(§1073)를 되돌린 나무에서 다시 돌려 도구 해시 밖이 같음. 검증 `verify1077.py`(도구 없이)와 `verify1076.py`(예측 BAD: 도구 해시는 `m6_sparc_set.py` 를 고치지 않으므로 그대로, 07 과 계획 절, git 의 2 줄 → 12/14).

### 1077.5 하지 않는 것
링크, 푸시, 이름 없는 구간, 앞 기록 변경.

### 1077.6 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 5)와 제 확인
| 주장 | 제가 연 곳 | 판정 |
|---|---|---|
| `data` 단위는 비교의 `row` 등에서 KeyError, `__TEXT,__text` 자리도 없고, 겹침 검사가 그 자리를 수로 읽으며, `(place by content)` 는 등급표에 없음; `asm` 은 그대로 됨 | `m6_sparc_adopt.py` 의 `v.update(…)`·`v['text']`·`t = sorted(…)`·`GRADE`; `m6_sparc_set.py` `judge_data`(그 열쇠들이 없음)·`judge`(`asm` 은 `row`·`rule_*` 를 넣고 돌아감) | 채택(1077.3 (가)) |
| `ABSROOT` 는 명령 만들기와 `run_ok` 앞의 두 곳만 고치면 됨 | 같은 파일 `cmd_cmd`·`cmd_compare`; `kr_run.py` 97–99·158–162(표지는 명령 수에 안 들어감); 기준 파일에 `@ABS/` 줄 46(python) | 채택(1077.3 (다)) |
| 로그 조건 `not logs_differ` 가 거부함; 컴파일 줄의 번호 하나만, 탐침 확인 뒤에 허용할 것 | `S['cohort_ok']`; `logs_differ` 는 명령 번호의 목록 | 채택: `-M` 줄의 로그는 계속 같아야 함 |
| 그보다 앞에서 막힘: 찾기가 `-o @R/stage/` 만 보는데 이 단위는 `-o stage/` | `debug_only` 갈래의 `endswith`; 기준 명령 757 이 `-o stage/V1073__M6__KernDeviceDescription.o`, 756 이 그 `-M` 줄 | **제 계획에 빠져 있던 것**, 채택: 두 꼴, 줄은 하나, 바로 앞이 그 `-M` 줄 |
| 스테이지: `memcpy.c`·`objc-msg-sparc.s`·`KernDeviceDescription.m` 을 막는 단언은 없고 허용 목록과 §1073 사전 검사만 새로 필요; 되돌림 순서 맞음 | `stage_sparc.py` `overlay_kind`·`cmd_stage`(뒤 표가 이김)·`precheck_1073`·`cmd_gates`; 바탕 `m3p809-stage` 에 `memcpy.c` 가 있음(바뀐 것으로 셈) | 채택 |
| `rest` 를 자료 단위에 필수로 하고 결론에 넣을 것; 탐침의 새 판정을 고정된 기록의 전체와 견줄 것 | `load()`(선택 열쇠), `probe_ok`(해시와 상태만 봄) | 채택: 기록 전체 비교는 `probe_ok` 안에 넣음(기록의 꼴은 그대로) |

### 1077.7 결과(2026-12-22) — 일곱 모두 반영
- 탐침 `m6p1077-sparc-p01`(기록 `09_validation/reconstruction/m6-sparc-g17-1077-20261222.json`, SHA-256 88ea3d72…): 일곱의 판정이 §1075·§1076 과 글자까지 같음; `KernDeviceDescription` 은 경고 줄 번호만 다름(+2, +2, +35).
- 스테이지 `m3p1077-stage` 1171 파일(사전 검사 36/36, 탐침 스테이지와 같음), 관문 107 모두 참(새 `sparc1073`).
- 실기 `m3p1077-cc`: 명령 804 모두 상태 0, 앞뒤 도구 지문 같음. 앞 객체 396 가운데 383 은 같은 바이트, 12 은 실행 폴더 이름만, 하나(`KernDeviceDescription`)는 디버그 줄 번호만 다름. 로그는 그 컴파일 줄 하나만 다르고 탐침의 것과 같음.
- 반영 기록 `09_validation/reconstruction/m6-sparc-g17-adopt-1077-20261222.json`(SHA-256 81c2d8ec…, 두 번 같음): OBJECT_MATCH 6, OBJECT_MATCH (place by content) 1(`libDriver_vers`); 텍스트 968 바이트, 자료 854 바이트. 정의 없는 이름 99 → 81, COMMON 을 빼면 264 → 246, 원본에만 있는 이름 232 → 210, 새로 생긴 것 0. ObjC 모듈은 그대로 73/73.
- 제 잘못: 새 조건 "탐침의 새 판정 = 고정된 기록 전체"를 처음에 모든 계획에 걸어 §1062 반영을 거부하게 만들었음(§1058 의 기록은 옛 꼴: 함수 항목과 `rule_k`). §1077 부터만 걸도록 고친 뒤 §1062·§1069·§1071·§1073 을 다시 비교해 도구 해시 밖이 모두 같음을 확인함.
- 시험 출력 51 모두 통과. 검증 `verify1077.py`(도구 없이) 18/18, `verify1076.py` 12/14(예측한 2: 계획·07 줄과 git 줄).
- 남은 것: 이름 없는 구간(0xf00f9214 의 868 바이트, 0xf00f9c5c 의 1,028 바이트 등), SPARC 자료 51,136·95·2,680 바이트, `_clk_intr`, 멈춘 단위(`kern_prot`, `ip_output`, `scsi_control` 묶음). 링크·부팅은 하지 않음.

## 1078. SPARC-M6-DATA-3 — D408: 이름 없는 `__const` 868 바이트(0xf00f9214)의 임자(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만)

### 1078.1 사실(python; `scratch/p1078/{facts,order,refs}.py`)
- 구간 [0xf00f9214, 0xf00f9578): 0 네 바이트, `EventSrcPCKeyboard` 의 `__const`(자판 표 `PCDefaultKeymap`, 858 바이트, 0xf00f8e90)와 바이트째 같은 것(0xf00f9218), 0 여섯 바이트. 앞은 `EventSrcPCPointer` 의 `__const` 끝, 뒤는 `IOEthernet` 의 `__const` 시작.
- 자리가 있는 `__const` 를 가진 객체 43 은 `__const` 순서와 `__text` 순서가 한 번도 어긋나지 않음. 여기서 임자는 링크 순서로 `EventSrcPCPointer` 와 `IOEthernet` 사이의 객체일 것으로 추론함. 그 사이에서 아는 객체 가운데 `__const` 를 가진 것은 없음.
- 구간에 원본 이름이 없고, 놓인 절도 없으며, 어느 객체에도 속하지 않은 텍스트(30,116 바이트)에 이 쪽(page)을 만드는 `sethi` 가 없고, 텍스트 밖 어디에도 이 구간의 주소 값이 없음. 즉 이 구간을 가리키는 참조를 찾지 못함(계산해서 만드는 주소는 이 훑기로 못 봄); "쓰이지 않는 사본" 은 추론임.
- x86 에도 같은 꼴이 있음: 자판 표 882 바이트의 둘째 사본 0x1d58e4(plan 397). 거기서는 D058 로 `PCinit.c` 가 `PCKeymap.c` 를 들이게 했음.
- **Darwin 0.1 `kernel/conf/files.i386` 65–70 행의 차례는 `EventSrcPCKeyboard.m`, `EventSrcPCPointer.m`, `PCKeymap.c`, `PCPointer.m`, `EventShmemLock.s`, `kbd_entries.m`** 임. `PCKeymap.c` 는 `EventSrcPCKeyboard.m` 이 들이는 동시에 그 자체로도 컴파일되는 파일이고, i386 차례로는 이 구간에 놓임(`files.ppc` 90 행의 `PPCKeymap.c` 도 같음). 원본 SPARC 의 files 는 없으므로 이것은 참고 글의 증거이고 원본의 사실은 아님.
- **제 앞 잘못**: plan 397 은 `files.i386` 의 68–72 행만 들고 67 행의 `PCKeymap.c` 를 빠뜨렸음. 그래서 D058 의 물음에 이 선택지가 없었음. x86 은 이번에 고치지 않고 1078.5 로 남김.

### 1078.2 가설과 글
- 가설: 임자는 `bsd/dev/sparc/PCKeymap.c` 를 그대로 컴파일한 객체임. 글은 이미 있는 `07_kernel/nextdev_private/bsd/dev/sparc/PCKeymap.c`(§1065·§1073; 로컬 머리, 스테이지에 이미 있음)이고 한 글자도 고치지 않음.
- 대조(바이트가 다른 임자를 막는지): `PCPointer.m`, `TYPE5Keyboard.m`, `SUNMouse.m` 의 마지막 `#import` 뒤에 `#import <bsd/dev/sparc/PCKeymap.c>` 를 넣은 셋. 판정용이고 07 에 넣지 않음.

### 1078.3 도구(`m6_sparc_set.py`, 앞 판정은 그대로여야 함)
1. `data` 단위의 `place_by` 에 `copy` 를 더함(codex 검토 뒤 고침): `copy_of` = 받아들인 객체의 절 하나의 원본 범위. 객체의 절은 그 범위와 길이와 내용이 똑같고, 원본 절에서 그 내용이 있는 곳은 그 범위와 구간 안의 하나뿐이며, 밖으로 나가는 이름과 재배치가 없어야 함. 구간 조건(시작을 정렬로 올린 자리, 앞뒤가 0, 각각 8 바이트 미만, 구간 안에 이름 없음)은 그대로. 상태는 `OBJECT_MATCH (copy, place by the open range)` 로 따로 셈.
2. `data` 단위에 디렉터리 없는 명령(`RUN`)도 받음: 원천 경로를 `judge()` 와 같은 식으로 셈함.
3. 명령은 x86 표에 행이 없으므로 `like`: 같은 디렉터리의 C 파일 `FBConsole` 의 줄.

### 1078.4 실행과 예측
- `1078-p01`: 바탕 `m3p1077-stage` 그대로(파일 0), 단위 `PCKeymap` 하나. 예측: `__const` 858 바이트, 정렬 8, 다른 절·이름·재배치 없음, 자리 0xf00f9218. 쓰이지 않는 `static const` 를 이 컴파일러가 내보낸다는 것이 이 탐침의 핵심임(안 내보내면 가설은 틀림).
- `1078-p02`: 대조 셋. 예측: x86 의 plan 397 처럼 `PCPointer` 는 다른 절이 달라져 안 맞고, `TYPE5Keyboard`·`SUNMouse` 는 `__const` 의 자리 말고는 맞음(바이트만으로는 못 가름).
- 시험 전부, 앞 탐침 1073·1075·1076·1077 의 재판정(도구 해시 밖 같음), `verify1078.py`(도구 없이), `verify1077.py`(예측 BAD: 도구 해시, 계획·결정 줄, git 줄).

### 1078.5 하지 않는 것
07·SPARC 빌드 반영, x86 의 `PCinit.c`(D058) 고침, 링크, 푸시. 반영과 x86 은 결과를 보고 사용자에게 물음.

### 1078.6 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 5)와 제 확인
| 주장 | 제가 연 곳 | 판정 |
|---|---|---|
| `files.i386` 에 `PCKeymap.c` 가 두 파일 사이에 따로 있음; "그러므로"·"바로 이 구간" 은 증거보다 셈; 다른 파일이 직접이나 간접으로 들인 경우를 못 막음 | `files.i386` 60–74, `files.ppc` 84–94(출력) | 채택: 1078.1 의 말을 추론으로 고침. 다른 임자는 1078.2 의 대조로 봄 |
| `judge_data` 의 원천 경로 줄이 디렉터리 없는 명령에서 멈춤; `len(by) != 1` 이 사본을 거부; 상태 이름 없음; `like`·빈 파일 표는 됨 | `m6_sparc_set.py` 596·623·660, `lines()` 를 실제로 돌려 `RUN` 줄을 얻음 | 채택 |
| 처음 조건은 0 을 앞뒤로 더 가진 객체(868 바이트)를 통과시킴 | python: 868 바이트는 원본에 한 곳뿐이나, 앞의 0 넷이나 뒤의 0 다섯까지 더한 것은 두 곳에 있음 | **제 조건의 구멍**, 채택: 길이까지 받아들인 절과 같아야 하는 `copy_of` 로 바꿈 |
| 참조 훑기는 꼴을 정한 것만 보며 계산된 주소는 못 봄 | `refs.py`·`facts.py`(제가 쓴 것) | 채택: 말을 고침. 받아들인 객체의 재배치는 모두 자기 절이나 이름으로 풀리고, 구간에는 둘 다 없음 |
| 대조 셋은 `__const` 의 자리 없음으로 `not supported`; 다른 절의 차이는 따로 까닭이 붙음; 화면은 14 개까지만 보임 | `l1_sparc.py` 226–241·326–336, `compare` 의 `[:14]` | 채택: 기록 JSON 의 까닭 전체로 판정 |

### 1078.7 결과(2026-12-22) — 따로 컴파일한 `PCKeymap.c` 가 구간을 채움
- `1078-p01`(실행 `m6p1078-sparc-p01`, 기록 `09_validation/reconstruction/m6-sparc-keymap-1078-20261222.json`, SHA-256 35f4ac43…): 한 글자도 고치지 않은 `PCKeymap.c` 의 객체는 `__const` 858 바이트 하나뿐임(정렬 8, 재배치·밖으로 나가는 이름 없음). 0xf00f9218 에 놓이고, 앞의 0 넷은 정렬, 뒤의 0 여섯은 다음 객체의 정렬로 설명됨. 상태 `OBJECT_MATCH (copy, place by the open range)`.
- `1078-p02`(대조, 기록 `09_validation/reconstruction/m6-sparc-keymap-control-1078-20261222.json`, SHA-256 8a05306a…): `PCPointer.m`·`TYPE5Keyboard.m`·`SUNMouse.m` 에 같은 파일을 들여도 셋 모두 `__const` 의 자리가 없다는 것 말고는 맞음. **`PCPointer` 가 안 맞을 것이라는 예측은 틀림**(x86 에서만 그러함). 따라서 임자는 바이트만으로 정해지지 않음.
- 임자 판단(추론): `PCKeymap.c` 자신. 근거는 (1) Darwin 0.1 `files.i386` 67 행의 차례가 이 자리와 같음, (2) 글을 고칠 필요가 없음(다른 임자는 Darwin·NeXTMach 글에서 찾지 못한 `#import` 를 더해야 함), (3) x86 원본에도 같은 차례의 자리에 쓰이지 않는 사본이 있어 한 설명으로 둘이 풀림.
- 도구: `place_by` `copy`, 디렉터리 없는 명령의 `data` 단위; 시험 `test_copy`. 앞 탐침 1073·1075·1076·1077 의 재판정은 도구 해시 말고 같음. 시험 출력 51 모두 통과. `verify1078.py`(도구 없이) 14/14, `verify1077.py` 15/18(예측한 셋: 도구 해시, 계획·결정 줄, git 줄).
- **x86 에 주는 뜻**: D058 로 `PCinit.c` 에 넣은 `#import <bsd/dev/i386/PCKeymap.c>` 는 바이트는 맞지만 파일의 짜임으로는 틀렸을 가능성이 큼. `PCinit.c` 는 Darwin 원문 그대로일 때 텍스트가 원본과 맞았음(plan 64). x86 의 `PCKeymap.c` 를 따로 컴파일하는 것은 아직 해 보지 않음.

**다음 제안(사용자 결정)**
1. (권함) SPARC 빌드에 `PCKeymap` 단위를 더함(07 의 새 글 없음; `m6_sparc_adopt.py` 가 새 상태를 알게 함).
2. x86: `PCinit.c` 를 Darwin 원문으로 되돌리고 `PCKeymap.c` 를 따로 컴파일해 전체 링크가 원본과 바이트째 같은지 확인(D058 을 바꾸는 일이라 사용자 결정).
3. 이름 없는 표 1,028 바이트(0xf00f9c5c, SPARC 에만).

## 1079. SPARC-M6-24 — D409: `PCKeymap.c` 단위를 SPARC 빌드에 더함(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만)

### 1079.1 사실
- 단위와 글: §1078 의 `PCKeymap`(명세 `1078-p01.json`, 기록 `m6-sparc-keymap-1078-20261222.json`). 원천 `src/bsd/dev/sparc/PCKeymap.c` 는 `m3p1077-stage` 에 이미 있음(§1073 표).
- 커밋 `5ae799fd4` 뒤로 `stage_sparc.py` 는 그대로이고, 07 은 `708c8d33c`(§1077) 뒤로 그대로임. §1077 반영 기록의 입력 해시(스테이지·관문 포함)는 모두 지금 디스크와 같음(python). 그러므로 새 스테이지와 새 관문(사본 1.3 GB)은 같은 것을 다시 만드는 일일 뿐임.
- 객체에 밖으로 나가는 이름·COMMON·`__bss` 가 없으므로 이름 셈은 그대로(81, 246).

### 1079.2 도구(`m6_sparc_adopt.py`; 앞 설정의 결과는 그대로여야 함)
1. **앞 반영과 같은 스테이지**: 설정의 `stage` 가 기준의 `stage` 와 같을 때만. 이때 `new_gate` 는 null 이어야 하고, 스테이지 매니페스트와 관문 파일의 해시가 앞 반영 기록의 입력에 적힌 것과 같아야 하며, 스테이지의 실제 내용 = 매니페스트 = 탐침 스테이지여야 함. 아니면 지금 조건 그대로.
2. **`rest`**: 조사 기록(§1074)은 `m3p1073-cc` 의 객체 것이고 이번 기준은 `m3p1077-cc` 임. 앞 반영 기록이 같은 조사 기록(같은 해시)을 쓰고 받아들여졌을 때, 그 기록을 거쳐 쓰는 것을 허용함. 새 단위는 앞 반영의 단위들과도 겹치지 않아야 함.
3. `place_by` `copy`: `copy_of` 가 조사 기록에서 어느 한 객체의 같은 절의 자리와 길이와 똑같아야 함(그 객체 이름을 기록).
4. 등급 `OBJECT_MATCH (copy, place by the open range)` 를 따로 셈. 상태 글에 쉼표가 있으므로 `split(',')` 앞에 통째로 찾음.

### 1079.3 실행과 예측
- 실행 `m3p1079-cc`(접두 `V1079__`) = `m3p1077-cc` 의 804 줄 + 새 2 줄, 객체 404. 앞 객체 403 은 실행 폴더 이름 밖에서 모두 같음(로그도), 새 객체는 탐침과 같음. 이름 셈 81·246 그대로, `__bss` 객체 60 그대로, ObjC 모듈 73/73 그대로. 열린 구간은 조사의 28 가운데 20 이 남음(§1077 의 7, 이번 1).
- 스테이지가 지금 07 에서 나오는지 다시 확인: `stage_sparc.py --plan 1077 stage` 를 `scratch/p1079/` 에 만들어 매니페스트가 같음을 보고 지움(제가 만든 것).
- 시험 전부, 반영 1062·1069·1071·1073·1077 의 재비교(도구 해시 밖 같음), `verify1079.py`(도구 없이), `verify1078.py`(예측 BAD: 계획·결정 줄, git 줄).

### 1079.4 하지 않는 것
07 의 글·머리말·PROVENANCE 변경, x86 의 D058, 링크, 푸시.

### 1079.5 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 4)와 제 확인
| 주장 | 제가 연 곳 | 판정 |
|---|---|---|
| 앞 기록의 입력에는 스테이지와 관문이 둘씩 있어, 해시가 거기 있다는 것만으로는 틀린 짝이 통과함; 앞 기록의 `stage` 와 같아야 함 | 1077 기록의 `inputs`(python 출력: `m3p1077`·`m3p1073` 둘 다), `stage` | **제 조건의 구멍**, 채택: 설정 = 기준 = 앞 기록의 스테이지, 관문의 `plan` = 앞 기록의 `plan` |
| 새 스테이지를 가정하는 곳: `m['plan']`, 부모 스테이지, `chg`, 관문 경로와 이름 집합; 지문은 새것을 그대로 봄 | `cmd_compare` 의 `stage_ok`·`gp`·`gates_ok` | 채택 |
| `rest` 를 거쳐 쓰는 논리는 맞으나, 기준 실행의 지금 객체가 앞 기록의 것인지도 보아야 함 | `m5_sparc_vuadopt.py` `output_manifest_ok`; 앞 기록 입력에 `output.manifest`·`run.cmd` 있음 | 채택: 새 항목 `base_ok` |
| 상태를 쉼표에서 자르는 곳은 둘; 자료 단위만 있는 설정의 합계는 그대로 됨 | `GRADE.get(…split…)` 와 `debug_only` 줄 | 채택 |
| `copy_of` 의 임자는 하나여야 하고, `modules_before` 는 앞 기록과 같아야 함 | `judge_data`(임자를 모름), 합계 줄 | 채택 |
| 단위가 정확히 `1078-p01` 의 것인지 조건에 넣을 것 | `units()`: 설정이 명세와 기록 해시를 고정함 | 부분 채택: 도구의 조건으로 넣지 않고 `verify1079.py` 가 봄 |

### 1079.6 결과(2026-12-22) — `PCKeymap` 이 SPARC 빌드에 들어감(객체 404)
- 실행 `m3p1079-cc`: 806 줄 모두 상태 0, 객체 404, 지문은 §1018 과 같음. 기록 `09_validation/reconstruction/m6-sparc-g18-adopt-1079-20261222.json`(SHA-256 d2b771a3…, 두 번 같음), 받아들임. 등급 `OBJECT_MATCH (copy, place by the open range)` 1(자료 858 바이트, 텍스트 0).
- 앞 객체 403: 391 은 바이트까지 같고, 나머지 12 은 실행 폴더 이름 밖에서 같음. 로그도 같음. 이름 81·246·아무도 안 가진 이름 210, `__bss` 60, ObjC 73/73 은 그대로.
- 조사(§1074)의 열린 구간 28 가운데 여덟을 채워 20 이 남음.
- 새 스테이지·새 관문은 만들지 않음. `stage_sparc.py --plan 1077` 을 지금 다시 돌린 것이 `m3p1077-stage` 와 매니페스트까지 같음(1171 파일; 만든 것은 지움).
- 앞 반영 1062·1069·1071·1073·1077 의 재비교: 도구 해시 밖 같음. 시험 출력 51 모두 통과. 처음에는 새 시험 `test_same_stage` 가 실패함: §1073 의 관문을 준 설정을 `base_ok` 가 막는다고 적었으나 실제로 막는 것은 `gates_ok` 임(관문의 `plan`). 설정은 처음부터 거부됐고, 시험의 기대를 고침(도구는 그대로).
- `verify1079.py`(도구 없이) 18/18, `verify1078.py` 12/14(예측한 둘: 계획·결정 줄, git 줄).
- 임자가 `PCKeymap.c` 자신이라는 것은 여전히 추론임(1078.7). 링크·부팅은 하지 않음.

**다음 제안(사용자 결정)**
1. x86 의 D058 바로잡기(1078.7 의 제안 2): 먼저 탐침만(07 을 고치지 않고 `PCinit.c` 의 Darwin 글과 따로 컴파일한 `PCKeymap.c` 로 전체 링크가 원본과 같은지).
2. 이름 없는 표 1,028 바이트(0xf00f9c5c).
3. 남은 SPARC 자료(`__data` 51,136·2,680·1,294·95 바이트)와 멈춘 단위.

## 1080. x86 — D410: 키맵 둘째 사본의 임자를 `PCKeymap.c` 로 두는 배치의 시험 링크(코딩 전 계획, 2026-12-22; 07 불변, 부팅 없음)

### 1080.1 사실(스크립트 `scratch/p1080/facts.py` 와 그 자리의 python)
- 원본 x86 `__const` 안의 키맵 882 바이트는 두 곳: 0x1d554a(`EventSrcPCKeyboard`), 0x1d58e4. 그 사이에는 `EventSrcPCPointer` 의 40 바이트(0x1d58bc)만 있고, 뒤는 `PCexception` 의 4 바이트임.
- 지금 07 은 `PCinit.c:43` 의 `#import <bsd/dev/i386/PCKeymap.c>`(D058, §398)로 이것을 만듦. 그 한 줄 말고 `PCinit.c` 는 Darwin 0.1 원문(SHA-256 3cded095…)과 같음.
- 링크 순서에서 `EventSrcPCPointer` 와 `PCinit` 사이의 객체 셋(`PCPointer`·`EventShmemLock`·`kbd_entries`)에는 `__const` 가 없음. 그러므로 사본을 `EventSrcPCPointer` 뒤, `PCexception` 앞 어디에 두든 링크 결과는 같을 것이고, **이 시험은 배치가 가능하다는 것만 보이며 임자를 가르지 못함.**
- 임자를 가르는 근거는 SPARC 원본임: 같은 꼴의 사본이 있으나(§1078), `PCinit.c`·`PCexception.c` 등 `pc_support` 의 바깥 이름과 `kbd_entries.m` 의 바깥 이름 넷은 SPARC 원본 기호표에 하나도 없음. 두 커널에 다 있는 `PCPointer.m` 은 x86 에서 맞지 않음(§397: `__class_names` 115 → 81). `EventShmemLock.s` 는 어셈블리이고 참고 글에 그런 자료가 없음. `EventSrcPCPointer.m` 이 자기 `__const` 뒤에 붙였을 가능성은 SPARC 바이트로 배제됨: SPARC 의 표는 정렬 8 이므로 같은 절이면 0xf00f91ec 에서 시작할 수 없고(8 로 나눈 나머지 4), 표가 40 바이트 바로 뒤 0xf00f9214 에 와야 하나 실제로는 0xf00f9218 임. 한 임자로 둘을 설명하는 것은 `files.i386:67` 의 `PCKeymap.c` 뿐임(두 커널의 임자가 다를 가능성은 바이트로 배제하지 못함).
- §397 은 `files.i386` 을 68–72 행만 인용해 이 선택지를 빠뜨림(제 잘못, §1078 에서 찾음).
- 기준: x86 전체 재빌드 `s6ln`(2026-10-30, 402 객체)의 링크 `s6p559-ln1` 의 `mach_kernel` = 원본. 그 뒤 07 의 x86 글은 주석·고지와 공유 파일이 바뀌었으므로(§1020·§1062·§1073·§1074) **이 시험은 지금 07 전체의 재빌드 확인이 아님**. 그것은 07 을 고칠 때 함.

### 1080.2 컴파일(실행 `m6p1080-x86-a`)
- 스테이지 = `s6ln-g1a-stage` 의 사본에서 `src/machdep/i386/pc_support/PCinit.c` 하나를 Darwin 원문으로 바꿈. `src/bsd/dev/i386/PCKeymap.c`(07 의 글)는 이미 있음.
- 명령 넷: `PCinit.c` 는 `s6ln-g1a.cmd` 의 그 두 줄 그대로(출력 이름만), `PCKeymap.c` 는 같은 폴더의 C 파일 `FBConsole.c` 의 두 줄에서 파일 이름만 바꿈.
- 예측: `PCinit.o` 는 받아들인 객체와 `__const` 882 바이트가 없는 것 말고는 절·바이트·재배치·디버그 아닌 기호가 같음. `PCKeymap.o` 는 `__const` 882 바이트(정렬 1) 하나, 재배치와 바깥 이름 없음, 원본과 같음.

### 1080.3 링크(실행 `m6p1080-x86-ln1`)
명령은 `s6p559-ln1.cmd` 의 것 그대로. 객체는 `s6ln` 의 것이고 `PCinit.o` 만 새것. 한 실행에서 커널 셋을 만듦(`libDriver_kern.o`·`libkobjc.o` 는 함께 씀):
1. **split**: `PCKeymap.o` 를 `EventSrcPCPointer` 바로 뒤(`files.i386:67`)에 넣은 403 객체 → `strip -x` → 원본과 `cmp`. 예측: 같음.
2. **base**(대조): `s6ln` 의 402 객체 그대로 → 예측: `s6p559-ln1` 의 `mach_kernel.sys`·`mach_kernel` 과 같음(오늘의 실기와 링커가 그때와 같음).
3. **none**(음성 대조): 새 `PCinit.o` 만 쓰고 `PCKeymap.o` 는 뺀 402 객체 → 예측: 원본과 다르고, `__const` 에 표가 한 번만 있음. `split` 과 `none` 의 명령은 `PCKeymap.o` 하나만 달라야 함.

### 1080.4 도구와 검증
- `10_tools/reconstruction/x86_keymap_split.py`(새것; `compile`·`link`·`compare RECORD`)와 시험. 기존 도구·기록은 고치지 않음.
- `split` 과 `base` 의 `mach_kernel.sys`(strip 전)도 견줌: 메모리에 올라가는 절의 주소와 바이트, 바깥 이름과 값이 같아야 함. 디버그 아닌 지역 이름은 `PCKeymap.o` 가 가져오는 것만 더 있어야 하고, 기호 차례·문자열 표는 다를 수 있으므로 적기만 함(codex 검토 뒤 고침).
- `verify1080.py`(도구 없이), `verify1079.py`(예측 BAD: 계획·결정 줄, git 줄), 시험 전부. 지문은 §1018 과 같아야 함.

### 1080.5 하지 않는 것
07 의 변경, 커널 교체·부팅, 푸시. 결과가 예측대로면 07 반영(`PCinit.c` 를 Darwin 원문으로, `PCKeymap` 을 x86 단위로, `l2_link.py` 의 `AFTER`·빌드 표·`objects_data.tsv`·출처 문서, 지금 07 로 x86 전체 재빌드와 링크 `cmp`)을 따로 물음.

### 1080.6 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 4)와 제 확인
| 주장 | 제가 연 곳 | 판정 |
|---|---|---|
| 링크는 자리만 확인하고 임자는 못 가림 | 0x1d58e4 앞뒤 객체의 `__const`(facts.py) | 채택(1080.1 에 이미 적음) |
| 빠뜨린 후보: `EventSrcPCPointer.m` 이 자기 `__const` 뒤에 붙인 경우 | 객체의 정렬(`V1079__M6__EventSrcPCPointer.o` 4, `PCKeymap.o` 8), 주소 나머지(python) | **제가 빠뜨림**, 채택하되 SPARC 바이트로 배제됨: 1080.1 에 적음 |
| `EventShmemLock.s` 는 어셈블리라도 `__const` 를 낼 수 있음 | 07 의 그 파일은 `__const` 없음(facts.py) | 부분 채택: 바이트로는 배제 못 함, 참고 글에 근거 없음 |
| `kr_run.py` 가 이 명령들을 받음; 줄 길이는 앞 링크가 8,518 자 | `parse_cmdfile`·`ALLOWED_TOOLS`(41–49·100–160), 줄 길이(python) | 채택 |
| `FBConsole.c` 의 줄을 쓰는 것은 시험으로 정당함(보통 C 파일은 같은 규칙) | `Makefile.template` 290–305 | 채택 |
| 대조가 뜻을 가지려면 `base` 가 저장된 두 파일을 다시 내고, `split`·`none` 의 인자가 `PCKeymap.o` 만 다르고, `none` 에서 표가 없어진 것을 볼 것 | 1080.3 | 채택: 조건에 넣음 |
| strip 전 비교에서 "디버그 기록뿐" 은 너무 셈(지역 이름, 기호 차례, 문자열 표) | `PCinit.o` 의 지역 이름 `_PCDefaultKeymap`(python) | **제 예측이 셌음**, 채택: 1080.4 고침 |

### 1080.7 결과(2026-12-22) — `PCinit.c` 를 Darwin 원문 그대로 두고 `PCKeymap.c` 를 따로 두어도 커널이 원본과 바이트째 같음
기록 `09_validation/reconstruction/x86-keymap-split-1080-20261222.json`(SHA-256 df30f863…, 두 번 같음), 도구 `x86_keymap_split.py`.
- 컴파일 `m6p1080-x86-a`: 새 `PCinit.o` 는 받아들인 객체에서 `__const` 882 바이트를 뺀 것과 절·재배치·바깥 이름이 같음. `PCinit.c` 의 경고는 받아들인 객체의 것과 줄 번호만 다름(`#import` 한 줄이 빠짐). `PCKeymap.o` 는 `__const` 882 바이트(정렬 1) 하나뿐이고 원본의 두 곳과 같음.
- 링크 `m6p1080-x86-ln1`(여덟 명령 모두 상태 0):
| 커널 | 객체 | `__const` | 표의 수 | 결과 |
|---|---|---|---|---|
| `split` | 403(새 `PCinit.o`, `PCKeymap.o` 는 `EventSrcPCPointer` 뒤) | 22,772 | 2 | **원본과 `cmp` 같음**(33469393…) |
| `base` | `s6ln` 402 | 22,772 | 2 | `s6p559-ln1` 의 두 파일과 같음, 원본과 같음 |
| `none` | 402(새 `PCinit.o`, `PCKeymap.o` 없음) | 21,888 | 1 | 원본과 다름 |
- strip 전: `split` 과 `base` 는 메모리에 올라가는 절, 바깥 이름, 디버그 아닌 지역 이름이 모두 같고 디버그 기록만 22 개 많음.
- 검증: `verify1080.py`(도구 없이) 18/18, `verify1079.py` 16/18(예측한 둘: 계획·결정 줄, git 줄), 시험 출력 52 모두 통과, 지문은 §1018 과 같음.
- **뜻**: 배치가 가능함이 확인됨. 임자는 이 바이트로 정해지지 않으며, `PCKeymap.c` 라는 판단은 1080.1 의 SPARC 근거와 `files.i386:67` 에 따른 추론임. D058 이 고른 `PCinit.c` 는 SPARC 에 없는 파일이고 Darwin 글에도 그 `#import` 가 없으므로, 근거는 `PCKeymap.c` 쪽이 강함.
- 한계: 객체는 `s6ln`(2026-10-30)의 것임. 지금 07 전체의 x86 재빌드 확인은 하지 않음.

**다음 제안(사용자 결정)**
1. (권함) 07 반영: `PCinit.c` 를 Darwin 원문으로 되돌림, `PCKeymap.c` 를 x86 단위로 더함(글은 이미 07 의 로컬 파일), 빌드 표·`l2_link.py` 의 `AFTER`·`objects_data.tsv`·PROVENANCE·MODIFICATIONS 갱신, D058 의 키맵 부분 바꿈. 이때 **지금 07 로 x86 전체 재빌드와 링크 `cmp`** 를 하면 §1020 부터 열려 있던 확인도 닫힘.
2. 이름 없는 SPARC 표 1,028 바이트(0xf00f9c5c).
3. 남은 SPARC 자료와 멈춘 단위.

## 1081. x86 — D411: `PCinit.c` 를 Darwin 원문으로, `PCKeymap.c` 를 따로 컴파일하는 x86 단위로; 지금 07 로 x86 전체 재빌드(코딩 전 계획, 2026-12-22; 부팅·푸시 없음)

### 1081.1 사실
- 근거와 시험 링크는 §1080. `PCinit.c` 는 §398 의 `#import` 한 줄 말고 Darwin 0.1 과 같음. `PCKeymap.c` 의 글은 이미 `07_kernel/nextdev_private/bsd/dev/i386/`(git 밖, D032)에 있고, `stage_headers.py` 는 그것을 주 원천으로도 받음(시험: 59 파일, 못 찾은 것 0).
- 빌드 표 `06_reconstruction/l2_build_forms-s6p398.tsv` 의 해시는 SPARC 도구가 씀(`m6_sparc_lkp.py:19`, `stage_sparc.py`) → 그대로 두고 새 표를 만듦.
- `l2_rebuild.py` 의 행 53(`PCinit`)의 기준선(§394)은 원문 그대로일 때의 것임. 지금의 기대(`l2_expect-s6p398.json` 의 53)는 §398 의 변화였으므로 새 기대에서는 뺌.
- `l2_link.py` 는 원천이 `07_kernel/src/` 아래라고 보고, 텍스트 없는 객체가 `AFTER` 17 과 정확히 같다고 요구함 → 고쳐야 함.
- 마지막 전체 재빌드 `s6ln`(2026-10-30) 뒤로 x86 이 쓰는 07 파일이 바뀜: §1020 의 고지, §1054·§1062·§1073·§1074 의 공유 `.m`. 객체의 코드가 같음은 파일마다 확인했으나 전체 링크는 아직 안 함.
- `src/machdep/i386/pc_support/PCinit.c` 는 SPARC·m68k 스테이지에도 복사되어 있음(컴파일은 안 됨). 다음 SPARC 스테이지에서 바뀐 파일로 나타남.

### 1081.2 07
1. `src/machdep/i386/pc_support/PCinit.c` = Darwin 0.1 원문(SHA-256 3cded095…).
2. PROVENANCE 두 행을 고침(`PCinit.c`: 원문 그대로; `PCKeymap.c`: 따로 컴파일도 됨), MODIFICATIONS 에 두 행을 더함(앞 행은 지우지 않음).

### 1081.3 도구와 표
1. `l2_forms_p1081.py`(새것) → `l2_build_forms-p1081.tsv`(앞 402 행 그대로 + 행 403 `x86-PCKeymap`, 꼴은 `x86-FBConsole`)와 `l2_expect-p1081.json`(53 을 빼고 403 을 더함: OBJECT_MATCH, `__const` 0x1d58e4).
2. `l2_link.py`: 원천이 `07_kernel/nextdev_private/` 아래여도 됨; `PCKeymap.c` 가 있으면 `AFTER` 에 `EventSrcPCPointer.m` 뒤로 더함. 앞 결과는 그대로여야 함: `s6ln` 으로 다시 만든 명령과 목록이 `s6p559-ln1` 의 것과 RID 말고 같아야 함.
3. `pre1081_tree.py`·`pre1081.json`: 이번 07 변경을 되돌린 나무(앞 계획의 시험·관문용). `test_m6_sparc_adopt.py` 의 `test_pre1077` 은 그 나무에서만 돌게 함.
4. `objects_data.tsv` 에 `x86-PCKeymap`(18 행), 증거 `x86-PCKeymap.md`, `README.md`·`HOWTOCOMPILE.md`·`STATUS.md` 의 수(402 → 403, 17 → 18)와 표 이름.

### 1081.4 재빌드와 링크(실기)
- 접두 `s6lo`(일곱 묶음), 새 표와 기대. 예측: 403 객체 모두 기준선 또는 기대와 같고, `cc -M` 의존은 모두 07 에서 옴.
- `l2_prefix_diff.py` 는 행 수가 다르면 못 쓸 수 있으므로, 행 1–402 를 `s6ln` 의 객체와 견줌(검증기 안): 디버그 기록 밖에서 다른 것은 `PCinit` 하나(그 `__const` 가 없어짐).
- 링크 `s6p1081-ln1` → `strip -x` → 원본과 `cmp`. 예측: 같음. 다르면 07 을 되돌리고 멈춤.

### 1081.5 검증
`verify1081.py`(도구 없이), `verify1080.py`(예측 BAD: 07 이 바뀐 것에 걸리는 두 줄(컴파일 입력, 07 불변), 계획·결정 줄, git 줄), 시험 전부(앞 시험은 `pre1081` 나무에서).

### 1081.6 하지 않는 것
커널 교체·부팅·푸시, SPARC·m68k 스테이지 갱신, D058 의 다른 조각.

### 1081.7 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 4)와 제 확인
| 주장 | 제가 연 곳 | 판정 |
|---|---|---|
| 행 403 은 됨: `-c` 는 `src/src/bsd/dev/i386/PCKeymap.c` 로 써야 하고, 출처 열만 로컬 경로; 기대와 자리 지정이 꼭 있어야 함 | `l2_rebuild.py` `logical_source`·`cmd_check`, 만든 행(출력) | 채택(그렇게 만듦) |
| 53 을 빼면 원문 때의 기준선과 견줌 | 기준선 `053-…`: OBJECT_MATCH, `__text` 1365 만(python) | 채택 |
| `l2_link.py` 는 경로 앞부분, 자료 객체 목록, 기록하는 목록의 세 곳을 고쳐야 하고, 옛 목록은 그대로여야 함 | 그 세 줄; `s6ln` 으로 다시 만든 명령·목록 = `s6p559-ln1`(python) | 채택, 확인함 |
| 문서의 수: README 402·17, HOWTOCOMPILE 표 이름·402·G1 312·`LDOBJS` 303, STATUS 404 → 405 | 그 줄들(출력) | 채택 |
| `check` 는 07 밖 의존을 적기만 하고 `load` 는 보지 않음; 402 행 묶음도 통과함; L1 은 있는 절만 봄(절이 없어도 맞다고 할 수 있음) | `l2_rebuild.py` 끝, `l2_link.py` `load`, `l1_compare.py` 의 판정 고리 | 채택: `verify1081.py` 가 행 403 개·의존 목록 빔·행 403 의 절과 바이트·새 실행의 해시를 따로 봄 |
| `libcc.a` 는 실행 때 해시를 안 봄 | `kr_run.py` 의 도구 목록 | 채택(한계로 적음; 결과가 원본과 같으면 충분함) |
| 앞 계획의 관문은 `pre1081` 나무 안에서 시작해야 함(시험만 감싸면 모자람) | `stage_sparc.py` `cmd_gates` 의 `pre1077`·`pre1074` 사슬 | 채택: 다음 스테이지 계획이 `cmd_gates` 앞에 더할 일로 적음. 이번에는 관문을 돌리지 않음(스테이지를 만들지 않음) |

### 1081.8 결과(2026-12-22) — 지금 07 전체로 다시 만든 x86 커널이 원본과 바이트째 같음
- **링크 `s6p1081-ln1` 의 `mach_kernel` = 원본**(`cmp`, SHA-256 33469393…, 1,117,920 B; 바깥 기호 3,751, 공통 기호 417). 비교 기록 `09_validation/reconstruction/s6-l2-link-s6p1081-ln1.json`(SHA-256 52de6310…).
- 재빌드 `s6lo` 일곱 묶음: 명령 806 개 모두 상태 0, 403 객체 가운데 378 은 기준선과, 25 는 기대와 같음. `cc -M` 의존은 모두 07 에서 옴. 실기 도구 지문은 앞뒤 같음.
- `s6ln`(2026-10-30)과 견줌(행 1–402): 370 은 바이트째 같고, 32 가 다름. 그 가운데 31 은 디버그 기록만 다르고, 실제로 다른 것은 `PCinit`(`__const` 882 바이트가 없어짐) 하나임(예측대로). **§1020 부터 열려 있던 "지금 07 로 x86 전체 재빌드" 확인을 닫음.**
- 07: `PCinit.c` 는 다시 Darwin 0.1 원문. `PCKeymap.c` 는 글 그대로 두고 따로 컴파일도 함. 객체 표 합 405(`objects_data.tsv` 18).
- 옛 링크 목록(`s6p559-ln1`)은 고친 `l2_link.py` 로도 똑같이 나옴.
- 검증: 시험 54 모두 OK; `verify1080.py` 14/18(1081.5 에 예측한 네 줄).
- 한계: 임자가 `PCKeymap.c` 라는 것은 추론임(두 배치 모두 원본과 같음). `libcc.a` 는 실행 때 해시를 보지 않음. 새 커널로 부팅하지 않음(파일이 원본과 같음).
- 다음 SPARC 스테이지 계획에서 할 일: `stage_sparc.py` `cmd_gates` 의 앞에 `pre1081` 나무를 넣음; 스테이지의 `PCinit.c` 가 바뀐 파일로 나타남(SPARC 는 컴파일하지 않음).

**다음 제안(사용자 결정)**
1. (권함) 이름 없는 SPARC 표 1,028 바이트(0xf00f9c5c)의 임자 찾기(읽기만).
2. 남은 SPARC 자료(`__data`)와 멈춘 단위(`kern_prot`, `ip_output`, `scsi_control` 묶음).
3. 푸시.

## 1082. SPARC — D412: 이름 없는 표 1,028 바이트(0xf00f9c5c)의 임자(코딩 전 계획, 2026-12-22; 읽기만)

### 1082.1 사실(python; `scratch/p1082/{facts,f2,f3,f4,refs,ix2}.py`)
- **내 누락**: §1070.1 은 `01_resources` 의 `.c`·`.h`·`.m` 만 찾아 "`sparcfb` 의 글이 없음" 이라 적음. `darwin01/driverkit-1/driverkit/.index.store`(262,144 B, SHA-256 2aa27605…; Project Builder 의 낱말 색인)는 보지 않았음.
- 구간은 0 네 바이트 + 32 비트 낱말 256 개로 읽힘. 0xf00f9c60 부터 항목 i 는 v = max(0, i−16) 의 `00vvvvvv` 이고, 마지막 바이트만 v 17–31 에서 2(v−16), v ≤ 16 에서 0. 끝은 `00efefef`(0xf00fa05c). 0 아닌 서로 다른 값 239.
- 앞 이웃: `audioReplyUser.o` 의 `__const` 가 0xf00f9c5c 에서 끝남. 뒤 이웃: `sparcfb.o` 의 `__const`(정렬 8, 36 B)가 0xf00fa060 에서 시작. 링크 차례에서 그 사이의 두 모듈(`IOSPARCDirectDevice`, `IOSPARCDeviceDescription`)에는 `__const` 가 없음.
- 정렬: SPARC 의 `int` 배열은 정렬 4 이므로, 따로 된 객체라면 0xf00f9c5c 에 놓였을 것임(내용은 0xf00f9c60 부터임). `sparcfb.o` 의 절은 `char` 배열 때문에 정렬 8 이고, 표가 그 절의 맨 앞이면 0xf00f9c60 에 놓이고 뒤의 색 표가 0xf00fa060 에 옴: 둘 다 맞음.
- 표를 가리키는 명령(`sethi 0xf00f9c00` 을 쓰는 곳 전부)과 자료 낱말은 없음. 바깥 이름도 없음 → 파일 안의 `static` 으로 보임.
- 같은 표는 원본 커널 가운데 SPARC 의 것과 `os42j` 의 universal 에만 있음. 글로 된 참고 자료에는 없음.
- 색인: 낱말마다 파일 번호가 붙음. 해독을 Darwin 에 실제로 있는 머리글 108 개로 재면 낱말 10,726 가운데 10,552 가 그 파일에 있음(번호를 하나 어긋나게 하면 약 28 %). **표의 0 아닌 값 239 개가 모두 `sparc/sparcfb.h` 와 `hppa/hpfb.h`(둘 다 배포본에 없음)의 낱말**이고, 표에 없는 `0xf0f0f0`…`0xfefefe` 는 없음. `sparcfb.h` 의 낱말에는 `sparcfb.o` 의 함수 이름과 그 몸통의 낱말(`kmem_alloc`, `prom_getproplen`, `for`, `return`)도 있음.

### 1082.2 할 일
1. 새 스크립트 `scratch/p1082/owner1082.py` → 기록 `09_validation/reconstruction/sparc-const-table-1082-20261222.json`(두 번, 바이트째 같음). 담는 것: 표의 꼴과 해시, 이웃과 정렬 셈, 참조 전수, 후보마다의 판정, 색인의 해독 검사(대조 포함)와 239 값의 파일 번호, 한계.
2. `verify1082.py`(그 스크립트의 코드를 쓰지 않음; 색인은 다른 방법으로 읽음), 앞 검증기 `verify1081.py`(예측 BAD: 계획·결정 줄, git 줄).
3. 결과 절, STATUS, 로컬 커밋.

### 1082.3 판정 기준
- "`sparcfb.o` 의 `__const` 앞부분" 으로 적으려면: 이웃·정렬이 맞고, 다른 후보가 정렬이나 차례로 배제되고, 참조가 없음이 전수로 확인되어야 함. 색인은 원천 글이 머리글 `sparc/sparcfb.h` 에 있었다는 별도의 근거로만 씀(색인은 낱말의 모음이며 차례·개수·이름을 말하지 않음; 색인을 만든 나무가 4.2 커널의 나무와 같다는 보장도 없음).
- 컴파일로 확인하기 전에는 추론으로 적음.

### 1082.4 하지 않는 것
07 변경(표를 `sparcfb.c` 에 넣는 일, 파일 이름·지역 이름 고치기), 실기 컴파일, 색인의 낱말을 이름으로 쓰는 일(사용자 결정), 푸시.

### 1082.5 codex 교차검토(gpt-6.2-sol·medium, 읽기 전용, 물음 4)와 제 확인
내 쪽 잘못: (1) §1070.1 의 찾기가 `.c`·`.h`·`.m` 에 그쳤음. (2) 1082.1 이 `sparcfb.h` 의 낱말로 든 `for` 는 그 파일의 번호가 없음(나머지 넷은 맞음). (3) 기록 스크립트와 계획을 codex 회신 전에 써 두었음(회신 뒤 기록의 내용은 바꿀 것이 없었고, 아래처럼 뜻풀이만 낮춤).

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 정렬 4 인 256 낱말 객체는 0xf00f9c5c 에 놓여 마지막 `00efefef` 를 놓침 | 기록의 `fit`; 원본에서 `int` 네 낱말 배열이 0xf00fa06c(8 로 나눈 나머지 4)에 있음 | ✅ |
| 정렬 8 인 객체라면(텍스트가 없어도) 따로 있어도 맞음; 정렬만으로 임자가 정해지지 않음 | 기록의 `own_object_align_8_or_more` 가 맞음 | ✅ 채택: 정렬은 `int` 표만 가진 별도 객체를 배제할 뿐이라고 적음 |
| `char` 배열이 정렬 8 의 까닭이라고 단정할 수 없음 | 원본에서 `int` 배열이 0xf00fa07c 에서 끝나고 다음 `char` 배열은 0xf00fa080 에 있음; 참고 GCC 2.7.2 `config/sparc/sparc.h:428,437-440`(`char` 배열을 64 비트로 맞춤) | ⚖️ 근거를 더해 유지(cc-744.13 의 정확한 소스라고는 하지 않음) |
| 참조는 찾지 못함; 0xf00d0620 의 0xf00fa05f 는 `ldub [%fp+0x5f],%i0`; 메모리를 거치거나 부름을 넘는 계산은 모름 | 그 낱말을 풂(op 3, op3 1, rs1 30, 0x5f; 앞 명령은 `_objc_msgSend` 부름); 두 방법의 훑기 0 | ✅ 채택: "참조를 찾지 못함" 으로 적음 |
| `static` 은 추론임 | 바깥 이름이 없다는 것만 사실 | ✅ 채택 |
| 239 값이 모두 두 파일 번호를 가짐; 셋(`0x101000`, `0x232323`, `0x545454`)은 다른 파일에도 있음 | 세 낱말의 번호를 바이트에서 읽음(0x60, 0x4f, 0x4b 가 더 있음) | ✅ |
| 색인은 차례·개수·선언, 4.2 커널 원천 나무에 있었음을 말하지 않음 | 1082.3 에 이미 적음 | ✅ 표현을 맞춤 |

### 1082.6 결과(2026-12-22) — 표는 `sparcfb.o` 의 `__const` 맨 앞으로 보이며, 글은 머리글 `sparc/sparcfb.h` 에서 온 것으로 추정됨
기록 `09_validation/reconstruction/sparc-const-table-1082-20261222.json`(SHA-256 2824b3f7…, 두 번 같음). 확정이 아니라 추론임.
- **표**: 0xf00f9c60 부터 32 비트 낱말 256 개(1,024 B). 앞의 4 바이트(0xf00f9c5c)는 정렬 채움으로 설명됨. 앞에서 "1,028 바이트 표" 라 부른 것을 바로잡음.
- **임자**: `sparcfb.o` 의 `__const` 앞에 이 표를 두면 시작 0xf00f9c60 과 뒤의 색 표 0xf00fa060 이 둘 다 맞음. `int` 표만 가진 별도 객체는 0xf00f9c5c 에 놓이므로 맞지 않음. 정렬 8 인 별도 객체는 바이트로 배제되지 않음.
- **글의 출처**: Darwin `driverkit-1` 의 색인 `.index.store` 에서 표의 0 아닌 값 239 개가 모두 배포되지 않은 두 머리글 `sparc/sparcfb.h`·`hppa/hpfb.h` 의 낱말임. `sparcfb.o` 의 바깥 함수 16 가운데 15 의 이름도 `sparc/sparcfb.h` 의 낱말이고, `static`·`return`·`kmem_alloc` 같은 몸통의 낱말도 있음 → 원래의 함수 글은 이 머리글 안에 있었고, 그것을 들인 파일에서 컴파일된 것으로 보임. 나머지 하나 `Sparc_Framebuffer_Map` 은 이 머리글의 낱말이 아님.
- **07 에 주는 뜻**: `sparcfb.c` 의 "참고 글이 없음" 은 글이 없다는 뜻으로는 맞으나, 낱말 색인이 있음. 파일 이름과 지역 이름이 임시라는 표시는 그대로 맞음.
- 표를 가리키는 참조는 찾지 못함. 쓰이지 않는 `static const` 표가 남는 것은 `PCKeymap` 에서 이미 봄(§1078).
- 검증 `verify1082.py`(스크립트를 쓰지 않음).

**다음 제안(사용자 결정)**
1. (권함) §1083: 07 은 바꾸지 않고, `sparcfb.c` 의 사본 앞에 표를 `static const unsigned int` 로 넣어 실기에서 SPARC 로 컴파일만 해, `__const` 1,060 B 가 0xf00f9c60 에서 원본과 같은지 탐침으로 확인.
2. 색인의 낱말을 07 의 임시 이름을 고치는 데 써도 되는지(APSL 배포물에 든 색인; D017·D030 의 판단).
3. 남은 SPARC 자료(`__data`)와 멈춘 단위.
4. 푸시.

## 1083. SPARC-M6-DATA-4 — D413(연속 10 회의 1): 회색 표를 `sparcfb.c` 앞에 두는 컴파일 탐침(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만)

### 1083.1 가설과 글
- 가설(§1082): 0xf00f9c60 의 낱말 256 개는 `sparcfb.o` 의 `__const` 맨 앞임.
- `1083-p01`: 07 의 `sparcfb.c` 사본에서 첫 함수보다 앞(전역 변수 앞)에 `static const unsigned int` 표 하나를 더함(이름은 임시). 다른 줄은 그대로.
- `1083-p02`(대조, 07 에 넣지 않음): (가) 같은 표를 `sparcfb.c` 의 끝에 둠; (나) 같은 표를 앞 이웃 `IOSPARCDeviceDescription.m` 에 둠.

### 1083.2 실행과 예측
- 바탕 `m3p1077-stage`, 도구 `m6_sparc_set.py` 는 고치지 않음. 명령 줄은 §1070 의 것.
- `p01`: `__const` 1,060 B(정렬 8), 자리 0xf00f9c60, 안 쓰는 `static const` 가 그대로 나옴. 글·`__data`·문자열·참조·`__bss` 는 §1071 의 객체와 같음. 상태는 §1070 과 같은 "text+data supported (rule F), bss unverified".
- `p02`: (가) 표가 색 표 뒤에 놓여 바이트가 맞지 않음; (나) `__const` 1,024 B 가 정렬 4 라서 앞 객체의 끝 0xf00f9c5c 에 놓이게 되고 원본과 맞지 않음. (나)가 정렬 8 로 나오면 §1082 의 배제가 틀린 것임.
- 끝: `p01` 이 맞으면 다음 회(§1084)에 07 반영과 SPARC 빌드 갱신을 계획함.

### 1083.3 검증
기록 두 개(각각 두 번, 바이트째 같음), `verify1083.py`(도구 없이), `verify1082.py`(예측 BAD: 계획·결정 줄, git 줄). 도구가 바뀌지 않으므로 앞 탐침의 재판정은 하지 않음. 시험은 사양 폴더를 읽는 `test_m6_sparc_set.py` 와 `test_m6_sparc_adopt.py` 를 돌림.

### 1083.4 하지 않는 것
07 변경, 색인의 낱말을 이름으로 쓰기, 링크, 푸시.

### 1083.5 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 3)와 제 확인
| 주장 | 제가 연 곳 | 판정 |
|---|---|---|
| 참조로 절의 자리가 정해지면 `__const` 전체 1,060 B 를 견줌(참조 없는 표도) | `l1_sparc.py:213-219`(자리), `281-289`(절 크기 전체의 바이트) | ✅ |
| 참조 없는 `__const` 는 자리 `null` 과 "unverified" 로 적히고 멈추지 않음; 정렬은 객체에서 읽어야 함 | `l1_sparc.py:227-238`; 기록의 `placements`; 검증기가 객체에서 읽음 | ✅ |
| 세 글의 표가 원본의 256 낱말과 같음 | `verify1083.py` 가 글에서 낱말을 뽑아 원본과 견줌 | ✅ |

### 1083.6 결과(2026-12-22) — 표를 `sparcfb.c` 앞에 두면 `__const` 1,060 바이트가 원본과 같음
- `1083-p01`(실행 `m6p1083-sparc-p01`, 기록 `09_validation/reconstruction/m6-sparc-graytable-1083-20261222.json`, SHA-256 95930528…): `__const` 1,060 B(정렬 8)가 0xf00f9c60 에서 원본과 바이트째 같음. 안 쓰는 `static const` 가 그대로 나옴. 글·`__data`·문자열·참조는 받아들인 객체와 같고, 상태도 §1070 과 같음(`__bss` 미확인).
- `1083-p02`(대조, 기록 `09_validation/reconstruction/m6-sparc-graytable-control-1083-20261222.json`, SHA-256 fb7d41d1…): 표를 파일 끝에 두면 색 표 뒤에 놓여 맞지 않음. `IOSPARCDeviceDescription.m` 에 두면 `__const` 가 정렬 4 라서 0xf00f9c5c 에 놓이게 되고 원본과 다름. §1082 의 정렬 배제가 이 컴파일러에서 확인됨.
- 남은 불확실: 정렬 8 인 별도 객체는 바이트로 배제되지 않음. 표의 이름은 임시임.
- `verify1083.py` 21/21, `verify1082.py` 13/15(예측한 둘).
- **반영은 미룸**: 반영하면 스테이지·관문을 새로 만들어야 하고(약 1.3 GB, 남은 공간 3.9 GB) `pre1081` 나무도 넣어야 하므로, 이어지는 자료 탐침과 묶어 한 번에 함.

## 1084. SPARC-M6-DATA-5 — D413(연속 10 회의 2): 드라이버 구성표와 자판 표 2,680 B 의 컴파일 탐침(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만)

### 1084.1 원본에서 읽은 것
- 빈 구간 `__data` [0xf011d2a0, 0xf011dd18) 2,680 B 는 `dma.o` 자료 끝과 `mem.o` 자료 시작 사이임. 두 객체의 글은 맞붙어 있으므로(0xf00b2388) 이 구간의 객체에는 글이 없음.
- `_av_opstab`(0xf011d2a0): {0, 드라이버 표} 열하나, 88 B. **끝 항목이 없음**: 바로 뒤 `_scsi_conf`(24 B, 모두 0)의 둘째 낱말이 `init_opslist()` 를 멈춤.
- 0xf011d310 부터 이름 없는 `u_short` 128 개짜리 표 일곱, 0xf011da10 의 표 묶음 44 B, `_keytables`(포인터 하나), `_keystringtab`(10 B 열여섯), `_kb_compose_table`(3 B 112 개), `_kb_fltaccent_table`(4 B 52 개), `_kb_numlock_table`(글자 18, 뒤는 0). 뒤의 네 표를 쓰는 명령은 찾지 못함.
- 같은 이름의 참고 글 없음(`01_resources/upstream` 의 글 파일 전체에서 이름 여섯을 찾음; linux·gpl 경로는 열지 않음).

### 1084.2 탐침과 예측
- `p01`: 새 파일 둘. `src/machdep/sparc/ioconf.c`(앞 112 B)와 `src/bsd/dev/sparc/keytables.c`(뒤 2,568 B). 값은 `scratch/p1084/mk.py` 가 원본 바이트에서 만들고 글은 이 프로젝트가 씀. 바탕 `m3p1077-stage`, 도구 `m6_sparc_set.py`(고치지 않음, `data` 종류), 명령 줄은 x86 `ioconf` 와 `FBConsole` 의 것. 예측: 둘 다 OBJECT_MATCH, 정렬 8, 경고 없음.
- `p02`(대조): 같은 글을 `keytables.c` 하나에 다 넣음. 예측: 이것도 맞음. 그러면 **파일을 나눈 자리는 바이트로 정해지지 않고**, 나눔은 이름과 쓰임에 따른 임시 선택임.

### 1084.3 검증과 하지 않는 것
기록 두 개(각각 두 번), `verify1084.py`(도구 없이), `verify1083.py`(예측 BAD: 계획·결정 줄, git 줄), 시험 둘. 07 변경·링크·부팅·푸시 없음.

### 1084.4 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 3)와 제 확인
| 주장 | 제가 확인한 방법 | 판정 |
|---|---|---|
| `init_opslist()` 는 `_scsi_conf` 의 둘째 낱말(0)에서 멈춤; 표 안에 끝 항목이 없음 | `autoconf.c:376-377` 의 고리, `verify1084.py` 가 원본 바이트와 기호 주소로 다시 셈 | ✅ |
| `keytables.c` 의 값이 2,562 B 로 원본과 같고 뒤 6 B 는 0 | 컴파일된 객체를 `verify1084.py` 가 손으로 링크해 견줌 | ✅ |
| `judge_data()` 에서 바이트가 아닌 까닭으로 막힐 검사는 없음 | 실제 판정: 이유 없음 | ✅ |

### 1084.5 결과(2026-12-22) — 셋 다 OBJECT_MATCH
- `1084-p01`(실행 `m6p1084-sparc-p01`, 기록 `09_validation/reconstruction/m6-sparc-ioconf-keytables-1084-20261222.json`, SHA-256 551f20e2…): `ioconf` 112 B(재배치 11)와 `keytables` 2,562 B(재배치 8)가 원본과 바이트째 같고, 바깥 이름 일곱이 모두 제자리임. 경고 없음.
- `1084-p02`(대조, 기록 `09_validation/reconstruction/m6-sparc-ioconf-keytables-control-1084-20261222.json`, SHA-256 9cb832d9…): 한 파일로 써도 2,674 B 가 같음 → **두 파일로 나눈 자리는 바이트로 정해지지 않은 임시 선택임**.
- **제 잘못**: 처음에 `av_opstab` 에 끝 항목이 있다고 보고 글을 만들려 했음. 만들개의 단정이 멈춰 원본 배치를 다시 읽고 고침(컴파일 전).
- 남은 불확실: 파일 이름, 구조체 이름, 지역 이름, 0xf011da38 의 낱말 0x801 의 뜻, `_kb_numlock_table` 의 끝에 0 이 하나 있었는지.
- `verify1084.py` 13/13, `verify1083.py` 19/21(예측한 둘). 07 반영은 §1083 의 표와 함께 뒤 회에 함.

## 1085. SPARC-M6-DATA-6 — D413(연속 10 회의 3): `locore.s` 와 `midasm.s` 의 자료(51,098 B + 84 B, `__bss` 4 B)의 컴파일 탐침(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만)

### 1085.1 원본에서 읽은 것
- **맨 앞 `__data` [0xf00fe000, 0xf010a7a0)**: 다음 것(0xf010a7a0)은 글이 바로 뒤인 `strncat.o` 의 SCCS 글임. `locore.o` 는 글도 맨 앞임. 0 아닌 것: `_active_pcb`(→ `_kernel_pcb`), `_bad_fault_at`(0xdeadbeef), `_int_vector` 낱말 32(모두 `locore.s` 안의 명령을 가리킴), `_intrnames` 글자열, `_eintrnames`("level zero interrupt!").
- **`__bss` 맨 앞 4 B**: `_clk_intr`(원본 `__bss` 의 하나뿐인 이름). 부르는 객체는 `locore.o` 뿐임.
- **`__data` [0xf01128b1, 0xf0112910)**: 이름 열여섯(`_fpu_exists`, `_fpu_version`, `_v_*` 열넷). 벡터 열넷은 모두 `midasm.o` 만 쓰고, 글 순서로 앞뒤 자료 객체 사이에 `midasm.o` 가 있음. 이름 앞 16 B(0xf01128b8~)는 0 이고 아무것도 가리키지 않음: `midasm.o` 의 것이라는 것은 이웃 객체의 끝에서 이끈 추론임(앞 객체 `miniMonMachdep.o` 의 것일 수도 있음).

### 1085.2 글, 도구, 예측
- `scratch/p1085/mk.py` 가 두 파일의 끝에 자료를 더하고 `locore.s` 에 벡터가 가리키는 자리의 지역 이름표만 더함. 명령 줄은 지금의 SPARC 빌드(`m3p1079-cc`)와 같음.
- 도구 `m6_sparc_set.py` 의 `asm` 종류에 `data`·`bss`(빈 구간의 처음과 끝)를 더함: 정렬한 시작, 앞뒤 8 B 미만이 0, 구간의 바깥 이름이 모두 같음, `__bss` 는 뒤에 남는 것이 없음, 재배치는 보통 32 비트뿐. 적지 않은 단위의 판정은 그대로여야 함.
- 예측: 두 단위 모두 자료가 원본과 같고, 글은 받아들인 객체와 바이트째 같음. `midasm` 은 OBJECT_MATCH. `locore` 는 `__bss` 가 있어 "bss unverified" 꼴의 상태가 됨(이름으로 자리만 확인됨).

### 1085.3 검증과 하지 않는 것
기록(두 번), `verify1085.py`(도구 없이), `verify1084.py`(예측 BAD: 07·도구 불변 줄, 시험 줄, 계획·결정 줄 없음, git 줄), 도구가 바뀌므로 앞 기록(`1072`~`1084`)의 재판정(도구 해시 밖 같음)과 시험에 나쁜 경우를 더함. 07 변경·링크·부팅·푸시 없음.

### 1085.4 codex 교차검토(실기 실행 전, gpt-6.2-sol·medium, 읽기 전용, 물음 3)와 제 확인
| 주장 | 제가 확인한 방법 | 판정 |
|---|---|---|
| 새 검사대로면 두 단위가 `asm: names of the row` 에 걸림(글 구간의 이름 검사가 자료 절의 이름까지 셈) | `asm_checks()` 의 그 줄을 열어 봄: 절을 가리지 않음 | ✅ 고침: `data`·`bss` 로 적은 절의 이름은 뺌 |
| `__bss` 는 크기 1~3 도 통과함 | 범위 조건을 읽음 | ✅ 고침: 뒤에 남는 것이 없어야 함(시험에 크기 3 의 경우) |
| `data`·`bss` 를 안 적은 단위의 판정은 앞과 같음 | 앞 기록 아홉(`1070-p06`~`1078-p02`)을 다시 판정해 도구 해시 밖 같음 | ✅ |
| 벡터 32 개·글자열 193 개·51,098 B 가 원본과 같음 | `verify1085.py` 가 컴파일된 객체를 손으로 링크해 견줌 | ✅ |

### 1085.5 결과(2026-12-22) — 두 파일의 자료가 원본과 같음
- `1085-p01`(실행 `m6p1085-sparc-p01`, 기록 `09_validation/reconstruction/m6-sparc-asm-data-1085-20261222.json`, SHA-256 a0c72019…):
  - `locore`: `__data` 51,098 B(재배치 33)가 0xf00fe000 에서 원본과 바이트째 같음. `_clk_intr` 는 `__bss` 의 제자리(0xf012f1f8). 상태 "text+data supported, bss unverified"(`__bss` 는 내용이 없으므로 자리와 크기만 봄).
  - `midasm`: `__data` 84 B(재배치 14)가 0xf01128b8 에서 원본과 같음. OBJECT_MATCH.
  - 두 파일의 글은 받아들인 객체와 같음(재배치 자리 밖의 바이트와 재배치 자리가 같고, 링크한 값은 원본과 같음).
- 가장 큰 빈 자료 구간(51,136 B 가운데 `strncat.o` 의 32 B 를 뺀 전부)의 임자가 정해짐. `_clk_intr` 의 임자도 `locore.s` 임.
- **제 잘못**: 검사 둘을 잘못 씀(위 표); 단위 이름 `locore` 가 x86 표의 이름과 겹친 것을 미리 보지 않음; 명령 줄에 `-I` 하나가 남아 있던 것을 실행 전에 고침; `scratch/m6v.py` 가 조건 분기 재배치를 몰랐음.
- 남은 불확실: `midasm` 자료 맨 앞의 0 16 B 의 임자(앞 객체일 수 있음), 원래 글에서 자료가 놓인 차례와 정렬 지시, `_mon_clock14_vec` 뒤 4 B 의 뜻.
- `verify1085.py` 22/22, `verify1084.py` 는 예측한 줄만 BAD. 시험 25 + 23(건너뜀 5).
- 다음(§1086): §1083~§1085 의 다섯 파일(`sparcfb.c`, `ioconf.c`, `keytables.c`, `locore.s`, `midasm.s`)을 07 과 SPARC 빌드에 반영.

## 1086. SPARC-M6-24 — D413(연속 10 회의 4): §1083~§1085 의 다섯 파일을 07 과 SPARC 빌드에 반영(코딩 전 계획, 2026-12-22; 실기는 컴파일만)

### 1086.1 사실(python; `scratch/p1086/sim.py`)
- 바탕 `m3p1079-cc` 의 객체 404 에서 셋(`locore`, `midasm`, `sparcfb`)을 자료가 붙은 것으로 바꾸고 둘(`ioconf`, `keytables`)을 더하면: 객체 406, 두 번 정의되는 이름 0, 새 COMMON 0, 정의 없는 이름 81 → 56(해소 26, 새로 `_esp_ops` 하나; 멈춘 `scsi_control` 묶음의 것), COMMON 을 빼면 545 → 520 은 기준이 다른 셈이므로 반영 도구의 셈으로 246 → 221 을 예측함. `__bss` 객체 60 → 61(`locore` 의 `_clk_intr`).
- `m3p1077-stage` 에서 달라지는 파일: 바뀌는 것 셋(`locore.s`, `midasm.s`, `sparcfb.c`), 더하는 것 둘. x86 파일 `PCinit.c` 는 얼려 둔 바탕 스테이지에서 오므로 §1081 의 고침이 들어오지 않음(SPARC 에서 컴파일하지 않음; 처음에 바뀐다고 잘못 적은 것을 고침). 1173 파일.

### 1086.2 07 의 변경
1. 탐침 글 바이트 그대로: `v183.34/sparc/src/machdep/sparc/{locore.s, midasm.s}`, `src/driverkit/libDriver/sparc/sparcfb.c` 를 바꾸고, `v183.34/sparc/src/machdep/sparc/ioconf.c`, `v183.34/sparc/src/bsd/dev/sparc/keytables.c` 를 새로 둠.
2. PROVENANCE 행 셋을 고치고 둘을 더함, MODIFICATIONS 행 다섯을 더함. x86·m68k 가 읽는 파일은 없음(관문이 확인).

### 1086.3 도구
1. `pre1086_tree.py`·`pre1086.json`: 07 과 두 문서를 §1086 앞으로 되돌린 나무. 그 안에서 `pre1081_tree.py`, `pre1077_tree.py` … 를 차례로 씀.
2. `stage_sparc.py --plan 1086`: 표 `stage_sparc_add/1086.json`(`sparcfb.c`), 오버레이 둘 등록, `precheck_1086`(더함 둘, 바뀜 셋, 나머지 그대로), 관문 `sparc1077`(되돌린 나무 `pre1086` → `pre1081` 에서 §1077 스테이지를 다시 만들어 같음을 봄).
3. `m6_sparc_adopt.py`(앞 설정의 결과는 그대로여야 함):
   (가) 설정 `grown` {바탕 객체: 탐침 단위}: 바탕 명령 줄은 그대로 두고, 새 객체가 탐침 객체와 같으며, 탐침 판정을 이 실행에서 다시 함. 바탕 객체와 견주어 모든 절이 있고, 크기가 같은 절은 재배치 자리·종류와 그 밖의 바이트가 같고, 자란 절은 옛 내용이 그 끝에 그대로 있고(재배치 없음), 바깥 이름은 줄지 않아야 함. 텍스트 자리는 옛 것과 같음.
   (나) `rest_through`: 조사(§1074) 뒤의 반영 기록들(§1077, §1079). 그 새 단위들도 자리를 차지한 것으로 셈.
   (다) 새 자료 단위들의 구간이 이어져 조사의 열린 구간 하나를 꼭 채우면 받음(`ioconf` 와 `keytables`). 자란 절의 새 부분은 열린 구간 하나의 안에 있고 다른 것과 겹치지 않아야 함.
   (라) 자란 객체의 `__bss`: 앞에 있었으면 자리·크기가 앞 기록과 같고, 새것이면 원본 이름으로 자리가 정해지고 조사의 열린 `__bss` 구간과 같아야 함. 등급은 "bss placed by its symbol" 로 따로 적음.
4. 실행 `m3p1086-cc` = `m3p1079-cc` 의 줄 + 새 4 줄, 객체 406.

### 1086.4 받아들임 조건과 예측
탐침 `1086-p01`(07 의 글, 다섯 단위)의 판정이 §1083~§1085 와 같음. 앞 객체 404 가운데 401 은 실행 폴더 이름 밖에서 같고 셋은 `grown`. 앞 반영(§1077, §1079)을 되돌린 나무에서 다시 비교해 도구 해시 밖이 같음. 검증 `verify1086.py`(도구 없이)와 `verify1085.py`(예측 BAD: 07·도구 줄, 글 견줌 두 줄, git 줄). 모든 시험.

### 1086.5 하지 않는 것
링크, 푸시, 글을 더 고치는 일, 앞 기록 변경.

### 1086.6 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 4)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 되돌린 나무를 겹쳐(`pre1086` → `pre1081`) §1077 스테이지를 다시 만들어 견주는 차례가 맞고 겹침 때문에 깨지는 검사는 없음 | 관문을 실제로 돌림: `sparc1077` 파일 1171, 다른 열쇠 0; 관문 108 모두 참 | ✅ |
| 바탕 이름 셈은 지금 실행의 자리에서 읽으므로 자란 객체가 "앞" 에 이미 들어감 | `m6_sparc_adopt.py` 의 `DA.cohort(old)` 는 `rd` 의 파일을 읽음 | ✅ 채택: 자란 셋은 바탕 실행의 객체로 셈 |
| 자란 단위는 `skip` 이라 새 단위 고리에서 다시 판정되지 않음; `__bss` 차이 검사는 `locore` 를 따로 세지 않으면 떨어짐 | `units()` 는 `skip` 을 뺌; `len(now) - len(was) == len(found)` | ✅ 채택: `grown_judge` 가 바탕 명령의 차례로 따로 판정하고 `grown_bss` 를 셈 |
| 재배치 자리와 종류만 같으면 대상이나 더하는 수가 바뀌어도 모름; `sparcfb` 의 36 B 는 1,024 B 뒤로 밀림 | `growth` 는 재배치 칸의 값을 가리고 봄 | ⚖️ 사실임. 다만 (가) 에 이미 있는 "탐침 판정을 이 실행에서 다시 함" 이 모든 참조를 원본의 값과 견줌. 검증기에도 `sparcfb` 의 모든 참조와 다섯 자료 절의 손 링크를 넣음 |
| 조사의 해시 견줌은 `V1073__` 이름에만 맞음; 두 반영 기록의 사슬과 두 기록의 자리를 모두 넣어야 함 | `rest_check` 의 원래 가지는 이름과 해시를 그대로 견줌 | ✅ 채택: `rest_through` 가 기록마다 앞 기록의 해시·받아들임·같은 조사를 보고 객체 수 404 를 맞춤 |

### 1086.7 결과(2026-12-22) — 다섯 파일이 07 과 SPARC 빌드에 들어감
- 탐침 `1086-p01`(07 의 글; 실행 `m6p1086-sparc-p01`, 기록 `09_validation/reconstruction/m6-sparc-g5-1086-20261222.json`, e3d392ce…): 다섯 단위의 판정이 §1083~§1085 와 같음.
- 스테이지 `m3p1086-stage`: 1173 파일(더함 둘, 바뀜 셋). 관문 108 모두 참(x86·m68k 스테이지는 그대로).
- 실행 `m3p1086-cc`: 명령 810 모두 상태 0, 객체 406. 앞 객체 404 가운데 401 은 실행 폴더 이름 밖에서 같음(바이트까지 같은 것 389), 셋은 `grown`.
- 반영 기록 `09_validation/reconstruction/m6-sparc-g5-adopt-1086-20261222.json`(25e19f16…, 두 번 같음): 받아들임. `ioconf`·`keytables`·`midasm` OBJECT_MATCH, `locore` "OBJECT_MATCH, bss placed by its symbol"(`__bss` 는 내용이 없어 자리와 크기만 봄), `sparcfb` 의 등급은 앞과 같음. 더해진 자료 `__data` 53,856 B(새 파일 2,674 + 자란 것 51,182), `__const` 1,024 B, `__bss` 4 B.
- 이름: 정의 없는 것 81 → 56, COMMON 을 정의로 치지 않으면 246 → 221. 새로 생긴 것은 `_esp_ops` 하나(멈춘 `scsi_control` 묶음). 예측과 같음.
- 덮음(§1074 의 조사에 세 반영을 더한 셈; 놓인 것의 비율이며 링크 결과가 아님): `__text` 97.07 %, `__const` 95.52 → 99.97 %, `__data` 70.46 → 97.24 %, 셋을 합쳐 92.64 → 97.15 %. 남은 것은 `__text` 29,148 B, `__data` 5,557 B, `__const` 7 B.
- 앞 반영 여섯(§1062, §1069, §1071, §1073, §1077, §1079)을 되돌린 나무에서 지금 도구로 다시 비교: 도구 해시 밖은 모두 같음.
- 검증 `verify1086.py` 28/28, `verify1085.py` 18/22(예측한 네 줄). 시험 출력 56 모두 OK.
- **제 잘못**: 계획에 `PCinit.c` 도 바뀐다고 적음(얼려 둔 바탕에서 오므로 바뀌지 않음; 스테이지 검사가 잡음). 설정에 §1079 기록의 파일 이름을 틀리게 적음. 시험 스크립트의 수와 파일 이름을 잘못 고쳐 두 시험이 처음에 돌지 않음(고쳐서 다시 돌림).
- 남은 불확실은 §1083.6~§1085.5 의 것 그대로(두 새 파일의 경계, 0 16 B 의 임자, 이름 모두 가칭).
- 다음(§1087): 남은 `__text` 29,148 B(`kern_prot`, `ip_output`, `scsi_control` 묶음)와 `__data` 5,557 B 를 어떤 차례로 볼지 정하고 가장 작은 것부터.

## 1087. SPARC-M5-R1 — D413(연속 10 회의 5): 보류한 `kern_prot` 의 `_setuid`·`_setgid` 를 "갈래마다 저장값을 대입" 하는 꼴로 탐침(코딩 전 계획, 2026-12-22; 07 변경 없음, 실기는 컴파일만)

### 1087.1 사실(열람; `scratch/p902/_setuid_orig.out`·`_setgid_orig.out`, §877·§878·§902·§916~§918)
- D231 로 보류한 까닭: SPARC 객체에서 두 함수만 원본보다 짧음(07 의 글로 각 −8 B, 가장 가까운 꼴로 각 −4 B). 나머지 스물다섯 함수는 원본과 같음. D231 은 "뒤에 다시 봄" 임.
- 원본 `__setuid` 에서 저장값 복사 `mov %l0,%l1` 은 세 곳: `suser()` 참 갈래의 본문(+0x6c, 지연 슬롯이 아님), 첫 비교 `be,a` 의 슬롯(+0x84), 마지막 `b` 의 슬롯(+0xa0). 합류점(+0xb0)에는 없음. `_setgid` 도 같은 꼴.
- §916·§917 의 변형은 모두 저장값을 합류한 **뒤** 한 번 대입했음. 그 꼴이라면 합류점에 복사가 남거나, `suser()` 갈래의 `b` 슬롯(이미 `mov %l2,%l3` 이 있음)과 부딪힘. 갈래마다 대입하는 꼴은 한 번도 시험하지 않음.
- 읽기(가설): `suser()` 참 갈래와 "같으면" 갈래가 저마다 저장값 = 원값을 대입하고, 오류는 마지막 `else`. 그러면 둘째 비교가 `bne 오류` + `b 합류` 가 되고, 첫 비교의 목표가 그 대입이므로 `be,a` 슬롯에 복사가 들어감.
- §918: 앞의 네 꼴은 x86·m68k 원본과 맞지 않았음. 원본 SPARC 는 `suser()` 참 갈래가 먼저 놓이므로 이 꼴들도 SPARC 만의 글일 것으로 봄(확인은 이 절의 끝에서).

### 1087.2 변형(실행 전 고정; `scratch/p1087/arms.py`; 두 함수 같은 꼴; 뜻은 07 과 같음)
모두 `register int nuid`(`ngid`)에 요청 값을 한 번 받고, `suser()` 참 갈래를 먼저 둠.
| 이름 | 검사하는 값 | `suser()` 갈래 | 나머지 |
|---|---|---|---|
| a01 | `(uid_t)nuid` | `ruid = svuid = uid = nuid;` | `else if (같음 || 같음) uid = nuid; else 오류` |
| a02 | 〃 | `svuid = nuid; uid = nuid; ruid = svuid;` | 〃 |
| a03 | 〃 | `ruid = svuid = nuid; uid = nuid;` | 〃 |
| a04 | 〃 | a01 과 같음 | `else { if (다름 && 다름) 오류; uid = nuid; }`(갈래 꼴의 진단) |
| a05 | `uid`(`px` 뒤에 `uid = (uid_t)nuid`) | a01 과 같음 | a01 과 같음 |
| a06 | 〃 | a03 과 같음 | a01 과 같음 |
| a07 | 〃 | a03 과 같음 | `else if (같음) uid = nuid; else if (같음) uid = nuid; else 오류`(codex 제안) |

### 1087.3 방법
- 도구 `m6_sparc_set.py` 그대로. 바탕 `m3p1086-stage`, 더하는 파일 `src/bsd/kern/kp01.c`…`kp07.c`(탐침 스테이지에만), 단위 일곱(kind plain, 행 `sparc-040`, like `kern_prot`)과 대조로 07 의 글 `kp00.c`. 사양 `1087-p01.json`, 실행 `m6p1087-sparc-p01`.
- 대조 `kp00` 은 `m3p1086-cc` 의 `kern_prot.o` 와 절·재배치·STABS 밖 기호가 같아야 함.
- 받아들임(탐침): 단위의 판정이 OBJECT_MATCH(글 3,944 B, 함수 27, `__data` 4 B). 아닌 변형은 두 함수의 크기와 다른 낱말을 적음.
- 둘 이상이 맞으면 모두 적고, 글자 그대로의 원래 소스는 정해지지 않는다고 적음.
- 하나도 맞지 않으면 가장 가까운 것의 차이를 보고 `p02` 를 새로 정함(변형을 먼저 적고 실행; 이 절에서 많아야 두 번 더).
- 맞은 꼴은 x86·m68k 에서도 컴파일해(뒤의 실행; 실기, 컴파일만) 원본과 같은지 봄: 같으면 공유 후보, 다르면 SPARC 만의 글.

### 1087.4 하지 않는 것
07 반영(다음 절), `ip_output`, 링크, 푸시.

### 1087.5 첫 실행 `p01` 과 둘째 변형(실행 전 고정)
- **제 잘못**: 사양에 `-O3` → `-O2` 교체를 빠뜨려 대조까지 4,068 B 가 됨(이 객체의 받아들인 SPARC 줄은 `-O2`). 두 함수는 대조가 `-O2` 객체와 바이트까지 같으므로 두 함수의 비교에는 쓰고, 객체 판정에는 쓰지 않음. `p02` 부터 고침.
- `a01`~`a04` 는 같은 코드(각 272·260 B). 갈래의 차례와 레지스터 수가 원본과 같아졌고, 남은 차이는 저장값의 복사가 원값과 한 레지스터로 합쳐져 없는 것과 두 레지스터(`%l0`·`%l1`)가 바뀐 것뿐임. `a05` 는 저장값이 다른 레지스터(`%l4`), `a06`·`a07` 은 갈래 차례까지 다름.
- 읽기: 원본은 저장값이 원값이 아니라 **검사용 확장값**과 한 레지스터(`%l1`)임. 검사값과 저장값이 한 `int` 변수이고(확장값도 원값도 온 낱말로 듦) 갈래마다 원값을 다시 넣으면 이렇게 됨.
- 둘째 변형: `register int uid`(`gid`), `px` 뒤에 `uid = (uid_t)nuid;`, 검사는 `uid`.

| 이름 | `suser()` 갈래 | 나머지 |
|---|---|---|
| b01 | `svuid = nuid; uid = nuid; ruid = svuid;` | `else if (같음 || 같음) uid = nuid; else 오류` |
| b02 | `ruid = svuid = uid = nuid;` | 〃 |
| b03 | `ruid = svuid = nuid; uid = nuid;` | 〃 |
| b04 | b03 과 같음 | `else { if (다름 && 다름) 오류; uid = nuid; }` |
| b05 | `ruid = svuid = nuid;` | `else if (다름 && 다름) 오류`, 합류 뒤 `uid = nuid;` 한 번(앞 절들의 꼴에 `int` 만 더한 진단) |

### 1087.6 둘째 실행 `p02` 와 셋째 변형(실행 전 고정)
- `b01`: `__setgid` 272 B, 재배치 칸 밖의 낱말이 모두 원본과 같음. `__setuid` 는 갈래 부분이 모두 같고, 뒤의 `u.u_procp->p_uid = u.u_uid = uid;` 에서 `uid_t` 로 바꾼 중간값의 복사 하나(+4 B)만 남음. `b02` 는 `suser()` 갈래의 두 명령 차례가 바뀜. `b03`~`b05` 는 각 −4·−8 B.
- 셋째 변형: `b01` 의 `__setuid` 에서 그 저장만 바꿈. `b11` 두 문장(`u_uid` 먼저), `b12` 두 문장(`p_uid` 먼저), `b13` `(uid_t)uid` 를 적은 연쇄(진단), `b14` 연쇄의 차례를 바꿈. `_setgid` 는 넷 모두 `b01` 그대로.

### 1087.7 셋째 실행 `p03` 과 넷째 변형(실행 전 고정)
- `b11`~`b14` 는 모두 `__setuid` 288 B. `int` 값을 반 낱말로 두 번 저장하면 어느 차례로 적어도 줄인 값의 복사가 남음. `_setgid` 는 넷 모두 원본과 같음(저장이 하나뿐이므로).
- **한도를 늘림**: 1087.3 에서 "많아야 두 번 더" 라 했으나, `__setgid` 가 이미 같고 `__setuid` 의 차이가 명령 하나로 좁혀졌으며 그 까닭이 설명되므로 한 번 더 실행함.
- 읽기: 두 저장이 `%l1` 을 바로 쓰는 것은 `uid_t` 변수의 저장임. 갈래에서 쓴 `int` 값을 합류 뒤에 `uid_t uid` 로 한 번 받으면, 두 값의 수명이 겹치지 않아 같은 레지스터를 쓰고 복사는 사라짐.
- 넷째 변형(두 함수 같은 꼴): `b01` 의 `int` 변수를 `cuid`(`cgid`)로 두고, `uid = cuid;` 를 `c01` 오류 검사 바로 뒤, `c02` `u.u_error = 0;` 뒤, `c03` 저장 바로 앞에 둠.

### 1087.8 넷째 실행 `p04` 와 다섯째 변형(실행 전 고정)
- `c01`·`c02` 는 288·276 B, `c03` 은 `b01` 과 같은 코드. 받은 값의 대입을 명령 재배치가 저장 바로 앞으로 옮겨 `%o0` 에 둠. 이 길은 닫음.
- 새 읽기: 원본의 합류 블록에서는 `%l0` 이 `u` 의 바탕 주소임(블록 안 값이라 먼저 배정됨). 합류 뒤에도 사는 저장값은 그래서 `%l0` 을 못 씀. `a01` 은 확장값이 원값보다 먼저 배정되어 `%l0` 을 받고, 원값과 저장값이 `%l1` 에서 합쳐져 복사가 사라졌음. 원값이 먼저 `%l0` 을 받으면 확장값은 `%l1`, 저장값도 (`%l0` 이 막혀) `%l1` 이 되어 원본과 같아짐.
- 배정 차례는 참조 수와 수명이 정함(§1014 의 읽기). 원값의 참조를 하나 늘리는 자연스러운 꼴은 `else if` 를 둘로 나누는 것(codex 의 제안을 `(uid_t)nuid` 검사와 묶음)임. 나뉜 두 대입은 뒤에서 하나로 합쳐짐.
- **예측**: `d01` 의 두 함수가 원본과 같음. `uid` 는 07 처럼 `uid_t`.
- 다섯째 변형: `d01` `suser()` 갈래 `svuid = nuid; uid = nuid; ruid = svuid;`, `d02` `ruid = svuid = uid = nuid;`, `d03` `ruid = svuid = nuid; uid = nuid;`. 나머지는 모두 `else if (같음) uid = nuid; else if (같음) uid = nuid; else 오류`. 한도를 한 번 더 늘림(1087.7 의 까닭과 같음); 이것도 맞지 않으면 이 절을 닫음.

### 1087.9 결과(2026-12-22) — `_setgid` 는 원본과 같은 꼴을 찾음, `_setuid` 는 아직
- **제 잘못**: (1) `p01` 사양의 `-O3`(위). (2) `d01` 의 예측이 틀림: 나눈 두 대입은 레지스터 배정보다 앞에서 합쳐져 `d01`~`d03` 이 `a01` 과 같은 코드임. (3) 계획의 한도(두 번 더)를 두 번 늘림.

| 꼴 | `__setuid`(원본 284) | `__setgid`(원본 272) |
|---|---|---|
| 07(대조) | 272 | 260 |
| a01~a04, d01~d03 (`uid_t` 저장값, 갈래마다 대입) | 272 | 260 |
| b01, b11~b14, c03 (`int` 하나로 검사·저장) | 288, 저장 앞까지 같음 | **272, 재배치 칸 밖 낱말 모두 같음** |
| b02 | 288 | 272, 두 명령의 차례가 다름 |
| b03~b05 | 280 | 264 |
| c01·c02 | 288 | 276 |

- §918 까지의 결론("같은 방식으로 더 찾는 가치는 낮음")은 저장값을 합류 뒤에 두는 꼴에만 맞았음. 갈래마다 대입하는 꼴은 원본의 갈래 배치를 그대로 냄.
- 남은 것은 `_setuid` 의 저장 두 개뿐임. `int` 변수로는 두 번 저장할 때 복사가 하나 남고, `uid_t` 변수로는 원값과 합쳐짐.
- codex 의 답(코딩 전, 물음 4)과 제 확인:

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 복사 자리와 합류점에 없음 | `_setuid_orig.out`·`_setgid_orig.out` 의 여섯 주소 | ✅ |
| a01~a06 은 뜻이 같음 | `arms.py` 의 차이 글, `uid_t` 는 부호 있는 `short`(§917.5) | ✅ |
| `else if` 를 둘로 나눈 꼴을 더할 것 | `a07`·`d01`~`d03` 으로 실행: 원본과 다름 | ⚖️ 시험했으나 맞지 않음 |
| 한 사양에 같은 행의 단위 일곱이 됨; 이름 `kern_prot` 는 안 됨 | `lines()`·`row_range()` 를 읽음; 다섯 번 실행함 | ✅ |

- 기록(모두 두 번 같음): `09_validation/reconstruction/m5-sparc-kprot-1087-p01-20261222.json`(9640827c), `09_validation/reconstruction/m5-sparc-kprot-1087-p02-20261222.json`(6c2bfdb2), `09_validation/reconstruction/m5-sparc-kprot-1087-p03-20261222.json`(4651e46e), `09_validation/reconstruction/m5-sparc-kprot-1087-p04-20261222.json`(8d48d243), `09_validation/reconstruction/m5-sparc-kprot-1087-p05-20261222.json`(f5096ae2).
- 검증 `verify1087.py` 30/30. 07 과 도구는 그대로. 객체 전체로 맞은 것은 없으므로 등급은 바뀌지 않음(`kern_prot` 은 보류 그대로).
- 다음(§1088): 변형을 더 짐작하지 않고, 실기의 `cc1` 덤프(`.lreg`·`.greg`)로 `a01`·`b01` 의 배정 차례와 참조 수를 읽은 뒤 `_setuid` 의 꼴을 정함.

## 1088. SPARC-M5-R2 — D413(연속 10 회의 6): `_setuid` 의 남은 4 B 를 `cc1` 덤프로 읽고 꼴을 정함(코딩 전 계획, 2026-12-22; 07 변경 없음, 실기는 컴파일만)

### 1088.1 진단(먼저; 짐작을 늘리지 않음)
- 실행 `m5p1088-d01`: `m6p1087-p02-stage` 의 `kp06.c`(= `a01`)와 `kp01.c`(= `b01`)를 §951 처럼 덤프 옵션(`-dc -dS -dl -dg -dR -dJ`)만 더해 다시 컴파일. 코드는 덤프 없는 객체와 같아야 함(절·재배치).
- 읽을 것: `__setuid`·`__setgid` 의 의사 레지스터마다 참조 수·수명·호출 횟수(`.lreg`), 배정 차례·충돌·선호·받은 레지스터(`.greg`), 저장 두 개의 줄인 값이 어느 패스에서 생기는지(`.combine`).
- 덤프의 사실만 적고, 컴파일러 안의 까닭은 §1014 에서 읽은 규칙(배정 차례 = 참조 수와 수명)으로 셈해 맞는 것만 씀.

### 1088.2 덤프의 사실(실행 `m5p1088-d01`, `m5p1088-d02`)
- `a01`(`uid_t` 저장값)의 `.lreg`: 확장값 88 은 참조 4·수명 15, 원값 75 는 참조 4·수명 21 이라 88 이 먼저 배정되어 `%l0` 을 받음(§1087.8 의 읽기가 맞음). 그러나 `suser()` 갈래의 `uid = nuid` 는 `uid = svuid`(73)로 바뀌어 있음. 원본의 그 자리는 `mov %l0,%l1`(원값)이므로, 저장값이 `uid_t` 이면 원본의 명령이 나오지 않음. 저장값은 온 낱말(`int`)이어야 함.
- `b01`(`int` 하나)의 갈래 부분은 원본과 같음. 연쇄 대입 `p_uid = u_uid = uid` 는 (덤프는 같은 코드가 나온 `b13` 의 것) 처음(`.rtl`)부터 줄인 값의 임시 레지스터(130)를 만들고, 쓰임이 둘이라 합쳐지지 않음.
- `b11`(두 문장)은 임시값이 없음: 두 저장이 모두 `(subreg:HI (reg:SI 72))`. 남은 4 B 는 첫 저장 뒤에 `active_u` 의 포인터를 다시 읽는 명령임. 원본은 포인터 셋(`ld`)을 먼저 읽고 두 번 저장함.
- 결론: 두 포인터(`u_cred`, `u_procp`)를 저장 앞에 받아 두는 꼴이면 둘 다 풀림.

### 1088.3 변형(실행 전 고정; `b01` 의 `_setuid` 에서 그 저장만; `_setgid` 는 `b01` 그대로)
| 이름 | 글 |
|---|---|
| e01 | `cr = u.u_cred; p = u.u_procp; cr->cr_uid = uid; p->p_uid = uid;` |
| e02 | `p` 를 먼저 읽고 `cr`; 저장은 같음 |
| e03 | `p = u.u_procp; u.u_uid = uid; p->p_uid = uid;` |
| e04 | `cr = u.u_cred; u.u_procp->p_uid = uid; cr->cr_uid = uid;`(저장 차례의 진단) |
| e05 | `ut = u.utask;` 를 받고 e01 의 차례(codex 제안) |
- 바탕·도구·대조는 1087.3 과 같음. 사양 `1088-p01`, 실행 `m6p1088-sparc-p01`. 받아들임: 단위 판정 OBJECT_MATCH.
- 맞으면 x86·m68k 에서도 컴파일해 원본과 같은지 봄(공유 후보인지).

### 1088.4 codex 교차검토(변형 실행 전, gpt-6.2-sol·medium, 읽기 전용, 물음 3)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 임시값 130 은 준 덤프에서는 `b13` 의 것 | `d13/kp13.c.rtl` 의 insn 182·184·186; `b01` 과 `b13` 의 두 함수가 같은 바이트(1087 의 `cmpf.py`) | ✅ 제 글을 고침 |
| `a01` 의 72 는 73 을 받음; `b11` 은 바로 저장하고 포인터를 다시 읽음 | `kp06.c.lreg` insn 78, `kp11.c.combine` insn 176·183·185 | ✅ |
| `u.u_uid` 는 `u.utask->uu_cred->cr_uid` | `user.h:364,385,386` | ✅ |
| `e01` 이 가장 유력; `ut = u.utask` 꼴을 더할 것 | 실행: `e01`·`e02`·`e03`·`e05` 가 모두 같은 코드 | ⚖️ 맞았으나 `e01` 만은 아님 |

### 1088.5 결과(2026-12-22) — `kern_prot` 의 SPARC 객체가 원본과 같음
- 사양 `1088-p01`, 실행 `m6p1088-sparc-p01`, 기록 `09_validation/reconstruction/m5-sparc-kprot-1088-20261222.json`(f4703d00…, 두 번 같음): `e01`·`e02`·`e03`·`e05` 가 **OBJECT_MATCH**(글 3,944 B 가 0xf000ed4c 에, 함수 27 모두 MATCH). `e04` 는 저장 차례 때문에 다름. 대조는 3,920 B.
- 받아들인 까닭 둘: (1) 검사값과 저장값이 `int` 변수 하나이고 갈래마다 원값을 다시 넣음(§1087), (2) `u_procp`(또는 `u_cred`)의 포인터를 저장 앞에 받아 둠.
- 맞는 꼴이 넷이므로 원래 소스의 글자는 정해지지 않음. 변수 이름도 가칭.
- x86·m68k(실행 `m5p1088-x86`, `m5p1088-m68k`): 07 의 글은 참조 객체와 같고, `e03` 은 `__setuid`/`__setgid` 가 x86 232/220 → 260/244, m68k 232/222 → 244/234 로 길어짐. 이 꼴은 SPARC 만의 글로 둠.
- **제 잘못**: m68k 명령 파일의 자리를 확인하지 않고 만들어 첫 준비가 멈춤(컴파일 전; 실행 이름은 쓰이지 않았음).
- 검증 `verify1088.py` 29/29. `verify1087.py` 28/30: git 줄(예측)과 "도구 불변" 줄(예측하지 못함: §1087 의 사양 파일이 그 뒤에 커밋되어 `10_tools` 에 차이로 보임; 도구 자체는 그대로).
- D231 의 보류 둘 가운데 하나가 풀림. 07 은 아직 그대로이고, 다음(§1089)에 SPARC 덮어쓰기 파일로 반영함(고르는 꼴은 가장 짧은 `e03`).

## 1089. SPARC-M5-R3 — `ip_output`: 체크섬 자리의 오프셋을 고리 앞에서 변수에 둔 꼴(탐침; 07 변경 없음, 2026-12-22, D413 의 7회차)

### 1089.1 사실
- 차례 바꿈: §1088.5 는 `kern_prot` 의 07 반영을 §1089 로 적었으나, 전체 빌드와 관문 사본이 1 GB 를 넘고 남은 자리가 3.1 GB 이므로 `ip_output` 탐침을 먼저 하고 반영은 묶어서 함.
- 남은 것은 `_ip_output` 하나(원본 1,948 B at 0xf0033480, 객체 1,920 B); 나머지 여덟 함수는 크기가 같음. §889–§891 의 변형 21 개는 모두 대조와 같은 코드였음.
- 원본의 고리 안 체크섬 저장: `stb %o2,[%l0+%i5]`(+0x704), `add %l0,%i5,%o2`(+0x70c), `stb %o3,[%o2+1]`(+0x710). 상수 10 은 `mov 0xa,%i5`(+0x594)로, 첫 조각의 `if (error)` 분기의 지연 자리에 있음.
- 그 자리는 고리 진입 검사(`cmp`/`bge`, +0x5a4–0x5a8)보다 **앞**임. 컴파일러가 고리 밖으로 옮긴 상수(`mov %l5,%i3`, IP_MF)는 진입 검사 **뒤**(+0x5b0)에 있음. 그러므로 10 은 소스에서 고리 앞에 대입한 변수로 읽힘(추론).
- 첫 조각은 `[%l0+0xa]`·`[%l0+0xb]` 로 상수가 접혀 있음.
- 같은 읽기가 x86 의 `mov eax,map; add eax,0xa`(§383, 접히지 않은 합)도 설명함: 상수만 지니는 변수가 레지스터를 못 받으면 상수로 바뀜(추론).

### 1089.2 변형(실행 전 고정; `scratch/p1089/ipo.py`)
고리 안의 §383 묶음을 `map[sumoff] = …[0]; map[sumoff + 1] = …[1];` 로 바꾸고 `int sumoff;` 를 NeXT 선언 묶음 끝에 둠(이름은 가칭).
| 이름 | `sumoff = 10` 의 자리 |
|---|---|
| o01 | 고리 앞, `mhlen = …` 바로 앞 |
| o02 | `mhlen = …` 와 `for` 사이 |
| o03 | o01 + m68k 의 고리 머리(§459, `off = hlen;` / `off += len`) |
| o04 | o01, 저장은 `cp = map + sumoff; cp[0]; cp[1]` |
| o05 | 첫 조각의 두 저장 앞; 두 곳 모두 `sumoff` 로 저장 |
| o06 | 선언에서 초기화; 두 곳 모두 `sumoff` 로 저장 |
| o07 | 고리 안 묶음의 `int sumoff = 10;`(codex 제안; 진단) |
- 바탕 `m3p1086-stage`, 행 `sparc-095`, 대조 `main`. 받아들임: 단위 판정 OBJECT_MATCH(글 5,072 B 와 자료 13 B).
- 같은 글을 x86·m68k 로도 컴파일해 받아들인 객체와 견줌(공유 글이 될 수 있는지). 맞는 꼴이 없으면 낱말 차이를 읽고 다시 계획함.

### 1089.3 1차 결과와 2차 변형(실행 전 고정)
- 1차(`1089-p01`): 가설이 맞는 쪽. SPARC 는 `o05` 가 1,948 B 이고 다른 낱말이 하나(+0x70c). `o04` 는 x86 과 m68k 에서 받아들인 객체와 같음 — m68k 전용 고리 머리(§459, D077)와 §383 의 꼴이 없이도.
- 2차는 둘을 합침: 대입 자리(첫 조각 저장 앞 / 뒤 / `bcopy` 앞) × 첫 조각의 저장(`map[sumoff]` / `cp` / 상수) × 고리의 저장(`cp = map + sumoff` / `&map[sumoff]` / `*cp++` / `map[sumoff]`). `q01`–`q08`, 글은 `scratch/p1089/ipo.py` 의 `Q`. `cp` 는 함수 첫머리에 선언.
- 바라는 결과: 세 아키텍처 모두에서 원본과 같은 글 하나.

### 1089.4 codex 교차검토(실행 전, gpt-6.2-sol·medium, 읽기 전용, 물음 3)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 고리 앞 대입이 증거에 가장 맞음 | 원본 +0x594 와 +0x5a8·+0x5b0(`win.py` 로 읽음), 뒤이은 실행 결과 | ✅ |
| `o01`–`o06` 은 뜻이 같음(다음 바퀴가 `map` 을 읽기 전에 씀) | 07 글 323–374 행과 `done`/`bad` 뒤에 `map` 읽기 없음 | ✅ |
| `o01` 이 먼저, `o02` 도 같음 | 실행: 둘은 같은 코드이나 1,952 B 라 원본과 다름. 맞은 것은 첫 조각에서도 쓰는 쪽(`o05`)에서 나옴 | ❌ |
| 고리 안 `int sumoff = 10;` 을 더할 것 | `o07`: 1,916 B, 다름 | ⚖️ 시험은 했으나 맞지 않음 |

### 1089.5 결과(2026-12-22) — 한 글이 세 아키텍처에서 원본과 같음
- 기록 `09_validation/reconstruction/m5-sparc-ipout-1089-p01-20261222.json`(f729fc79…), `09_validation/reconstruction/m5-sparc-ipout-1089-p02-20261222.json`(b625c310…); 각각 두 번 같음. 실행 `m6p1089-sparc-p01/p02`, `m5p1089-p01/p02-x86/-m68k`.

| 글 | 첫 조각 / 고리 | SPARC | x86 | m68k |
|---|---|---|---|---|
| q01, q04, q08 | `map[sumoff]` / `cp` | OBJECT_MATCH | 다름 | 같음 |
| **q02** | `cp = map + sumoff` / 같은 세 줄 | OBJECT_MATCH | 같음 | 같음 |
| q03, q06 | `map[10]` / `cp = map + sumoff` | OBJECT_MATCH | 같음 | 같음 |
| o04 | `map[10]` / `cp`, 대입은 고리 바로 앞 | 다름(1,952 B) | 같음 | 같음 |
| 그 밖(o01–o03, o05–o07, q05, q07) | | 다름 | 다름 | 다름 |
- "같음" 은 받아들인 객체(`s6ln-g1a`, `m7p787-cc1`)의 절·재배치와 같다는 뜻.
- SPARC: 글 5,072 B 가 0xf0033480 에, 자료 13 B, 함수 아홉 모두 MATCH. §889–§891 에서 남겨 둔 `flags` 의 스택 자리도 함께 풀림(레지스터 하나를 이 변수가 차지함).
- 세 글(q02·q03·q06)은 원본 바이트로 갈리지 않음. 첫 조각과 고리가 같은 세 줄인 **q02** 를 고름. 변수 이름과 `10` 의 적는 꼴은 가칭.
- 이 글이면 §383 의 꼴(x86)과 m68k 덮어쓰기(§459, D077)가 필요 없어짐. 그러나 D077 은 사용자가 확정한 선택이므로 공유 파일과 m68k 덮어쓰기는 **건드리지 않고**, SPARC 덮어쓰기로만 반영한 뒤 합칠지 사용자에게 물음.
- 07 은 이번에 바꾸지 않음. 다음(§1090)에 `kern_prot`(§1088 e03)과 `ip_output`(q02)을 함께 반영함.
- 검증 `verify1089.py` 41/41(처음에는 32 비트 재배치를 다루지 않아 멈췄고, 그 종류를 풀어 견주도록 고침). `verify1088.py` 27/29: git 줄과 "도구 불변" 줄(예측).

## 1090. SPARC-M5-R4 — D413(연속 10 회의 8): `kern_prot`(§1088)과 `ip_output`(§1089)을 SPARC 덮어쓰기로 반영(코딩 전 계획, 2026-12-22; 실기는 컴파일만)

### 1090.1 사실
- 두 객체는 이미 SPARC 빌드에 있으나(`V1086__L2_153__kern_prot.o`, `V1086__L2_314__ip_output.o`) 글이 원본과 달라 자리를 얻지 못한 보류였음(D231 과 §891 뒤). 조사(§1074)의 열린 구간 둘(0xf000ed4c–0xf000fcb4, 0xf0033480–0xf0034850)이 그 자리임. `ip_output` 의 자료 13 B 는 원본 0xf010c870.
- 두 파일의 07 글은 x86·m68k 도 읽음. `kern_prot` 의 새 꼴은 x86·m68k 에서 달라지고(§1088.5), `ip_output` 의 새 꼴은 셋 다 같으나 m68k 의 꼴은 사용자 결정(D077)임. 그러므로 둘 다 SPARC 덮어쓰기 파일로 둠(D190·D210·D227 과 같은 자리).

### 1090.2 07 의 변경
1. 새 파일 `v183.34/sparc/src/bsd/kern/kern_prot.c`, `v183.34/sparc/src/bsd/netinet/ip_output.c` = 07 의 글 + `#if sparc` 팔(표지 `plan 1090 (SPARC)`), 07 줄은 `#else` 에 그대로(팔을 떼면 07 의 글). 고지는 07 파일의 것 그대로.
2. PROVENANCE 두 행, MODIFICATIONS 두 행, `06_reconstruction/evidence/sparc-{kern_prot,ip_output}.diff`. 07 의 다른 파일은 그대로.

### 1090.3 도구
1. `pre1090_tree.py`·`pre1090.json`: 새 파일 둘과 네 행을 뺀 나무.
2. `stage_sparc.py --plan 1090`: 덮어쓰기 둘 등록, `precheck_1090`(더함 0, 바뀜 2, 나머지 그대로), 관문 `sparc1086`.
3. `m6_sparc_adopt.py`(앞 설정의 결과는 그대로여야 함):
   (가) 설정 `replaced` {바탕 객체: 탐침 단위}: 바탕 명령 줄은 그대로이고, 바탕 객체의 `__text` 는 원본에 자리가 없었어야 함(보류). 새 객체는 탐침 객체와 같고, 탐침 판정을 이 실행에서 다시 해 OBJECT_MATCH 이며, 정의·미정의·COMMON 이름이 바탕 객체와 같고, `__bss` 가 없어야 함. 로그는 그 컴파일의 경고 줄 번호만 달라질 수 있고 탐침의 로그와 같아야 함.
   (나) 새로 자리를 얻은 절(바탕 객체에서 자리가 없던 것)은 조사의 열린 구간 안에 있고 겹치지 않아야 함.
   (다) `rest_through` 와 `bss_known` 이 §1086 의 기록(자란 객체)도 읽음.
4. 실행 `m3p1090-cc` = `m3p1086-cc` 의 줄 그대로(새 줄 없음), 객체 406.

### 1090.4 받아들임 조건과 예측
탐침 `1090-p01`(07 에 들어간 글)이 둘 다 OBJECT_MATCH. 앞 객체 406 가운데 404 는 실행 폴더 이름 밖에서 같고 둘은 `replaced`. 이름 셈(56, 221)과 `__bss` 객체 61 은 그대로. 남는 `__text` 는 29,148 → 20,132 B. 앞 반영 일곱(§1062 ~ §1086)을 되돌린 나무에서 다시 비교해 도구 해시 밖이 같음. 검증 `verify1090.py`(도구 없이)와 `verify1089.py`(예측 BAD: 07·도구 줄, git 줄). 모든 시험.

### 1090.5 하지 않는 것
링크, 푸시, 07 의 공유 파일과 m68k 덮어쓰기 변경(합칠지는 사용자에게 물음).

### 1090.6 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 4)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 바뀐 객체를 따로 세고, 이름 셈의 "앞" 은 옛 객체로, 새로 놓인 절(자료 포함)은 모두 `rest_check` 로 | `cmd_compare` 의 `cohort_ok`·`d1`·`rest` 줄 | ✅ 채택 |
| `rest_through` 는 새 단위와 자란 절의 합과 정확히 같아야 하고 객체 수는 새 단위만 더할 것 | §1086 기록의 `rest.units` 6 = 단위 2 + 자란 절 4 | ✅ 채택(`span_names`; 자리와 크기도 견줌) |
| `known_bss` 는 "placed by its symbol" 인 자란 객체의 자리를 읽을 것 | 기록의 `locore` 자리 0xf012f1f8, 4 B; 셈 61 | ✅ 채택 |
| 옛 자리가 없다는 것만으로는 보류였다는 증거가 약함; 이름 수가 아니라 객체의 이름, 로그의 글도 견줄 것 | 조사(§1074)의 두 객체: L1 NOT_MATCH 이고 `__text` 에 자리 없음 | ✅ 채택(`held_in`, `names_of`, `warnings_only`; 음성 시험 포함) |

### 1090.7 결과(2026-12-22) — 보류 둘이 풀려 SPARC 빌드에 들어감
- 탐침 `1090-p01`(07 에 들어간 글; `09_validation/reconstruction/m5-sparc-held-1090-p01-20261222.json`, abe30c34…): 둘 다 OBJECT_MATCH.
- 스테이지 `m3p1090-stage` 1173 파일(더함 0, 바뀜 2). 관문 109 모두 참.
- 실행 `m3p1090-cc`: 명령 810 모두 상태 0, 객체 406. 404 는 앞과 같음(바이트까지 392), 둘은 `replaced`.
- 반영 기록 `09_validation/reconstruction/m5-sparc-adopt-1090-20261222.json`(b28ae4a3…, 두 번 같음): 받아들임. 새로 놓인 것 `__text` 9,016 B, `__data` 13 B. 이름 셈 56·221 과 `__bss` 객체 61 은 그대로.
- 덮음(놓인 것의 비율이며 링크 결과가 아님): `__text` 97.07 → 97.97 %, `__data` 97.24 → 97.24 %, 셋을 합쳐 97.15 → 97.89 %. 남은 `__text` 20,132 B 는 모두 멈춘 `scsi_control` 묶음(D311·D319).
- 앞 반영 일곱(§1062 ~ §1086)을 되돌린 나무에서 지금 도구로 다시 비교: 도구 해시 밖은 모두 같음. 시험 출력 58 모두 OK.
- 검증 `verify1090.py` 20/20(재배치를 손으로 풀어 원본과 견줌; 도구를 부르지 않음), `verify1089.py` 39/41(예측한 두 줄).
- **제 잘못**: 새 판정 함수가 `-M` 줄이 언제나 컴파일 줄 앞에 있다고 가정함(L2 줄은 뒤에 있음). 시험이 잡았고, 두 차례를 모두 받게 고친 뒤 시험과 앞 반영의 비교를 모두 그 도구로 돌림.
- 사용자에게 물을 것: `ip_output` 의 이 글은 x86·m68k 에서도 받아들인 객체와 같으므로(§1089.5), 공유 파일을 이 글로 바꾸고 m68k·SPARC 덮어쓰기 둘을 없앨지(D077 의 변경).

## 1091. SPARC-M4-S-R2: 멈춘 `scsi_subr` 의 마지막 함수 `scsi_mname` 을 다시 봄 (D413 의 열 번 가운데 아홉째)

### 1091.1 사실
- 원본 구간 [0xf00b8f08, 0xf00b949c) 1,428 B, 함수 13. §982 에서 11 이 맞았고, `rname` 은 조건을 뒤집은 꼴로 맞음. `mname` 만 남아 D311 로 멈춤.
- 원본의 `mname` 은 코드가 표 → `IDENTIFY` → sprintf 차례이고 자료의 글도 `"IDENTIFY"`(0xf011f988) 가 `"<unknown msg 0x%x>"`(0xf011f998) 보다 앞. 레지스터는 갈래마다 `return` 하는 꼴(`sethi …,%i0`).
- §982 의 글은 셋 가운데 하나씩 어긋남: 갈래마다 `return` 하면 `IDENTIFY` 블록이 뒤로 옮겨지고(p02), 조건을 뒤집으면 코드는 같지만 글의 차례가 반대이고(v11), 변수나 삼항으로 받으면 블록은 그대로지만 레지스터가 다름(p05, v22, v31; 객체를 다시 풀어 확인).

### 1091.2 가설(공개 GCC 2.7.2.3 의 사본 `scratch/p725/gccsrc/`; NeXT 컴파일러와 같다는 증거는 아님)
- 블록을 맞바꾸는 곳은 `jump.c:1790`–`1900` 의 규칙으로 보임. 이 규칙은 둘째 차례부터 돌고, 조건 점프가 가리키는 꼬리표의 쓰임이 정확히 하나일 때만(`:1824`) 바꿈.
- 그러므로 첫 점프 최적화 때 sprintf 블록의 꼬리표를 **두 점프**가 쓰면 옮겨지지 않음. 그 가운데 하나가 뒤의 CSE 에서 없어지면 마지막 코드에는 비교가 하나만 남음.
- 이미 아는 사실을 다시 묻는 조건이 그런 점프임. 예: 앞에서 `msg <= 17` 이면 돌아갔으므로 `else if (msg > 17 && (msg & 0x98) == 0x80)` 의 앞 조건은 언제나 참.
- 예측: 이 꼴(a01)과 두 조건의 차례를 바꾼 꼴(a02)이 원본과 같음.

### 1091.3 방법
- 글은 `scratch/p982/iter/v11/scsi_subr.c` 의 `mname` 몸만 바꾼 것(`rname` 은 v11 의 꼴 그대로). 변형: a00 v11 그대로(대조), a01, a02, a03 파일 범위의 `static char[]` 에 "IDENTIFY" 를 두고 조건을 뒤집은 꼴, a04 `(msg & 0x80) && !(msg & 0x18)`, a05·a06 `switch (msg & 0x98)`(밖에 sprintf / `default`), a07 마지막 갈래를 `else if (msg > 17)` 로 둔 꼴, a08 `do { … } while (0)` 안의 sprintf, a09 `"IDENTIFY"` 를 맨 위에서 변수에 둔 꼴, a10 `(msg & 0x80) && (msg & 0x98) == 0x80`.
- 스테이지 하나(`m3p1090-stage` 에 파일을 더함), 실행 하나 `m6p1091-sparc-p01`(컴파일만). 판정은 `m6_sparc_set.py`(원본에서 자리를 얻어 텍스트·자료·재배치를 견줌; 줄 sparc-358, 시작 0xf00b8f08).
- 컴파일 깃발은 받아들인 `scsi_transport.c`(§1090 의 줄)와 같은 것.
- 07 은 바꾸지 않음. 맞는 꼴이 나와도 07 반영은 다음 절에서 따로.

### 1091.4 하지 않는 것
- SunOS 의 글은 보지 않음(D237). 맞은 꼴도 "원래 글" 이라는 증거가 아니라 글 후보임.
- `esp` 구간(18,704 B, D319)은 이번에 다루지 않음.

### 1091.5 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 4)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 꼬리표의 쓰임이 둘이면 맞바꾸지 않고, 조건이 맞으면 CSE 가 겹친 비교를 없앨 수 있음. 마지막 `return` 의 점프가 뒤에도 남아 있으면 나중 차례에 바뀔 수 있음 | `jump.c:1824`, `cse.c:5410`–`5431`, `:8092`–`8118` 을 열어 봄. 마지막 결과는 컴파일로만 정함 | ✅ 가설과 같음 |
| `u_char` 라는 것만으로 비교가 없어지지 않음 | 0 ~ 255 이므로 두 쪽 모두 있음 | ✅ |
| 다른 후보: 파일 범위의 배열, `switch`, 나눈 비트 조건 | 계획의 a03, a05, a04 와 같음 | ✅ 새 후보 없음 |
| 줄보다 앞에서 끝나는 객체도 판정할 수 있음 | `m6_sparc_set.py` 의 `row_range` 와 `judge`; 줄 sparc-358 은 [0xf00b86a0, 0xf00b973c) | ✅ |

### 1091.6 결과(2026-12-22) — 1,428 B 가 원본과 같은 글을 찾음
- 실행 `m6p1091-sparc-p01`: 명령 22 모두 상태 0. 기록 `09_validation/reconstruction/m4-sparc-scsisubr-1091-p01-20261222.json`(516b724a…, 두 번 같음).
- **a01, a02, a03, a07 이 원본과 같음**: `__text` 1,428 B 는 0xf00b8f08, `__data` 1,245 B 는 0xf011f4e8, `__bss` 64 B 는 0xf0131808. 판정은 "text+data supported, bss unverified"(이름 없는 `__bss` 는 바이트로 확인할 것이 없음).
- a00(v11 그대로)은 §982 처럼 글의 차례만 다름. a04, a05, a06, a08, a10 은 `mname` 이 다름(블록이 옮겨짐). a09 는 텍스트의 크기부터 다름.
- 예측(a01, a02)이 맞았음. a03 과 a07 은 예측하지 않은 맞은 꼴임. 네 꼴은 바이트로 구별되지 않으므로 어느 것이 원래 글인지는 알 수 없음.
- 고를 꼴의 권장: a01. 파일에 새 이름을 더하지 않고 §982 의 p02 에 조건 하나만 더한 꼴임. 07 반영은 다음 빌드에서 `esp` 의 결과와 함께.
- 이로써 0xf011f4e8 의 자료 1,245 B 와 `__bss` 64 B 도 임자가 정해짐(§1074 의 "이름 없는" 구간 1,294 B 와 64 B).
- 검증 `verify1091.py`: 재배치를 손으로 풀어 텍스트와 자료를 원본과 견줌. 18/18. `verify1090.py` 19/20(예측한 git 줄).

## 1092. SPARC-M4-ESP-R2: 멈춘 `esp` 의 마지막 함수 `esp_reconnect` 를 다시 봄 (D413 의 열 번 가운데 열째)

### 1092.1 사실
- 바탕은 §984 의 p32 글(`scratch/p984/iter/p32/esp.c`, 6c05fd42…): 텍스트 18,704 B, 자료 4,022 B, 함수 58 가운데 57 이 원본과 같음. 남은 하나 `esp_reconnect` 는 `regs` 와 `target` 의 레지스터(`%l3`↔`%l4`)만 맞바뀜(D319).
- 덤프 `m4p984-d03` 을 다시 읽음(python): 배정 차례의 우선값은 `target`(72) 15 회/164 = 0.2744, 고리 안의 `&proxy` 사본(186) 3 회/11 = 0.2727, `regs`(69) 13 회/187 = 0.2086. 72 는 69 와 186 둘 다와 충돌하고, 69 와 186 은 서로 충돌하지 않음.
- 원본에서도 고리 안의 그 사본은 `%l3`(708 `mov %l1,%l3`)이고 `regs` 와 같은 레지스터임.

### 1092.2 가설과 내 앞 판단의 고침
- §984.16 은 "`target` 이 먼저 배정되지 않으려면 `regs` 가 앞서야 한다(길이 비 1.1538)" 고 보았음. **빠뜨린 길이 있었음**: 186 이 72 보다 먼저면 186 이 `%l3` 을 받고, 72 는 `%l4` 로 밀리고, 69 는 72 와만 부딪히므로 `%l3` 을 받음. 원본의 배정과 같음.
- 두 값의 차이는 아주 작음: 72 의 길이가 166 이상(0.27108)이거나 186 의 길이가 10 이하(0.3)이면 됨. 165 는 같은 값이고, 그때는 번호가 작은 72 가 먼저일 것으로 봄.
- 그러므로 `target` 이 살아 있는 구간의 명령이 둘 느는 글(마지막 코드는 같고 배정 때만 길이가 다른 글)을 찾음.

### 1092.3 방법
- 변형은 p32 의 `esp_reconnect` 안만 바꿈: r01 `c` 를 먼저 읽고 `e_84[0]` 에 넣음, r02 고리 안의 `tsp` 변수 없음, r06 "succeeded"/"failed" 를 변수에 받음, r13 `slot` 을 두 문장으로, r16 셈을 `i` 로, r17 `osp = 0; if (sp) osp = sp;`, r23 `e_slots[slot] = &proxy`, r28 두 부름에 `&proxy`, r29 r23 과 r28 을 함께, r30 `lun` 을 `slot` 에 바로 더함, r31 `target` 을 `ap.a_target` 에 넣는 자리를 앞으로.
- 스테이지 하나에 모두 더하고 한 실행 `m6p1092-sparc-p01` 에서 컴파일. 명령마다 `.lreg`·`.greg` 덤프(`-dl -dg`)를 함께 받아 길이와 배정을 읽음(객체는 덤프 깃발로 바뀌지 않음; §984.11 에서 확인).
- 판정: 객체를 원본과 견줌(텍스트의 낱말, 손으로 푼 재배치). 받아들일 만한 꼴이 나오면 덤프 깃발 없는 실행으로 `m6_sparc_set.py` 판정을 따로 함.
- 07 은 바꾸지 않음.

### 1092.4 하지 않는 것
- SunOS 의 글은 보지 않음(D237). 뜻 없는 문장(쓰지 않는 값)을 넣어 길이만 맞추는 글은 받아들이지 않음.

### 1092.5 p01 의 결과와 p02 의 계획(코딩 전)
- p01(`m6p1092-sparc-p01`, 명령 12, 상태 0): 열둘 모두 `target` 이 먼저(길이 163 또는 164). 예측한 길이의 변화가 없었음.
- `.lreg` 의 명령을 하나씩 세면 `target` 이 살아 있는 구간은 176 가운데 살아 있지 않은 두 블록(6 + 6)을 뺀 164 로, 컴파일러의 값과 같음.
- 원본 88 의 `clr %l4` 는 `if (c == 0) goto bad` 의 지연 칸에 있음. `target = 0` 이 이 `if` 보다 **앞**에 있으면 지연 칸은 똑같이 채워지면서 배정 때의 길이는 비교와 분기만큼 늘어남. **예측**: 길이 166 이상, 186 이 먼저, 원본과 같음.
- p02 변형: t1 `c ^= id;` 바로 뒤에 `target = 0;` 과 `for (; …)`, t2 `c ^= id;` 바로 앞, t3 `if ((c & id) == 0)` 의 앞, t4 `for` 는 그대로 두고 앞에도 `target = 0;`, a1 `scsi_cookie` 의 값을 변수에 받음, a2 a1 과 t1.
- 빨리 돌도록 줄인 글(머리의 선언과 `esp_reconnect` 만)로 컴파일함. 대조 r00 이 온전한 글의 `esp_reconnect` 와 같은 낱말을 내야 함. 맞은 꼴은 온전한 글로 다시 컴파일함.

### 1092.6 codex 교차검토(p01 전, gpt-6.2-sol·medium, 읽기 전용, 물음 3)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 186 이 먼저면 186·69 는 19, 72 는 20 이고 74, 179, 71, 175 는 그대로 | `.greg` 의 충돌 줄(69, 72, 186)을 열어 봄; p02 의 `.greg` 에서 그대로 나옴 | ✅ |
| 72 의 길이 166 이상 또는 186 의 길이 10 이하. 165 는 번호가 작은 72 가 먼저 | python 으로 우선값을 다시 계산: 164·165·166 에서 0.27439·0.27273·0.27108, 186 은 11·10 에서 0.27273·0.3 | ✅ |
| 바꿀 만한 글: `e_slots[slot] = &proxy`, 로그 인자를 변수로, FIFO 를 나눠 읽기 | r23, r06, r01 로 시험함: 셋 모두 `target` 이 먼저(길이 164, 163, 163) | ❌ 효과 없음 |

### 1092.7 결과(2026-12-22) — `esp` 18,704 B 가 원본과 같은 글을 찾음
- p02(`m6p1092-sparc-p02`, 줄인 글, 명령 7, 상태 0): 대조 r00 은 다른 낱말 27. **t1, t2, t4 는 0**. 길이 167·168·167, 배정은 186 → `%l3`, `target` → `%l4`, `regs` → `%l3`. t3 은 1,232 B 로 다름. a1 은 효과 없음.
- p03(`m6p1092-sparc-p03`, 온전한 글, 덤프 없음, 명령 6, 상태 0): t1, t2, t4 모두 **OBJECT_MATCH**(COMMON 자리는 미확인). `__text` 18,704 B 는 0xf00b374c. 기록 `09_validation/reconstruction/m4-sparc-esp-1092-p03-20261222.json`(37380974…, 두 번 같음).
- p32 와의 차이는 두 줄: `target = 0;` 을 `c ^= id;` 뒤로 올리고 `for` 의 첫 칸을 비움(t1).
- 세 꼴은 바이트로 구별되지 않음. 권장은 t1(가장 적게 바꾸고 `target = 0` 을 두 번 쓰지 않음).
- **제 앞 판단의 잘못(§984.16)**: 두 의사만 견주어 "같은 기계어를 내면서 비를 바꾸는 글 꼴이 없다" 고 적었음. 셋째 의사(186)를 넣어 보지 않았고, 0.2727 과 0.2744 가 이웃한다는 것도 적지 않았음.
- §1091 과 합치면 멈춰 있던 `scsi_control` 묶음 20,132 B 모두에 원본과 같은 글이 있음(07 반영은 아직).
- 다음(§1093, 사용자에게 물음): `esp.c`(t1)와 `scsi_subr.c`(a01)를 SPARC 덮어쓰기로 07 에 넣고 빌드·관문·판정. 새 관문의 사본은 약 1.4 GB 이므로 먼저 옛 사본의 정리가 필요함.
- 검증 `verify1092.py` 13/13: 재배치 729 개를 손으로 풀어 텍스트와 자료를 원본과 견줌. `verify1091.py` 16/18(예측한 두 줄).

## 1093. SPARC-M4-S-A — D414: `esp.c`(§1092)와 `scsi_subr.c`(§1091)를 07 과 SPARC 빌드에 반영(코딩 전 계획, 2026-12-23; 실기는 컴파일만)

### 1093.1 사실(python; `scratch/p1093/sim.py`)
- 조사(§1074)의 열린 `__text` 구간 가운데 남은 둘이 꼭 이 두 글의 자리임: 0xf00b374c–0xf00b805c(18,704 B), 0xf00b8f08–0xf00b949c(1,428 B). 자료 4,022 B 는 0xf011e198, 1,245 B 는 0xf011f4e8 이고 둘 다 열린 `__data` 구간 안에 있음. `scsi_subr` 의 `__bss` 64 B 는 0xf0131808 의 열린 구간과 크기가 같음.
- 바탕 `m3p1090-cc` 의 객체 406 에 둘을 더하면: 408, 두 번 정의되는 이름 0, 정의 없는 이름 56 → 53(해소 `_esp_ops`, `_makecom_g0`, `_scsi_poll`; 새 이름 0), COMMON 을 정의로 치지 않으면 221 → 221(해소 3, 새로 `_dk_read`, `_dk_wds`, `_dk_xfer`: COMMON 으로만 있는 이름), 새 COMMON `_esp_nhardints`, `_esp_nmultsvc`, `_nesp`. `__bss` 객체 61 → 62.

### 1093.2 07 의 변경
1. 새 파일 `v183.34/sparc/src/bsd/dev/sparc/esp.c` = §1092 의 t1, `scsi_subr.c` = §1091 의 a01, 바이트 그대로. 파일 이름, 구조체·필드·정적 이름은 가칭(머리말에 있음).
2. PROVENANCE 두 행(authored, D024·D237; 참고 글 없음), MODIFICATIONS 두 행. 07 의 다른 파일은 그대로. 글이 같은 바이트를 주는 꼴이 여럿임(`esp` 는 t1·t2·t4, `scsi_subr` 는 a01·a02·a03·a07)을 행에 적음.

### 1093.3 도구
1. `pre1093_tree.py`·`pre1093.json`: 새 파일 둘과 네 행을 뺀 나무.
2. `stage_sparc.py --plan 1093`: 덮어쓰기 둘 등록, `precheck_1093`(더함 2, 바뀜 0, 나머지 그대로), 관문 `sparc1090`.
3. `m6_sparc_adopt.py` 는 고치지 않음. 새 단위 둘(`row`·`start`·`like`)과 `rest_through`(§1090 의 `replaced` 포함)는 이미 읽음. 시험만 더함.
4. 실행 `m3p1093-cc` = `m3p1090-cc` 의 줄 + 새 4 줄, 객체 408.

### 1093.4 받아들임 조건과 예측
탐침 `1093-p01`(07 에 들어간 글, 07 의 이름)의 판정이 §1091·§1092 와 같음. 반영에서 `esp` 는 OBJECT_MATCH, `scsi_subr` 는 CODE+BSS_INFERRED(`__bss` 의 자리는 참조로 추론). 앞 객체 406 은 실행 폴더 이름 밖에서 같음. 앞 반영 여덟(§1062 ~ §1090)을 되돌린 나무에서 다시 비교해 도구 해시 밖이 같음. 남는 `__text` 는 0 B. 검증 `verify1093.py`(도구 없이)와 `verify1092.py`(예측 BAD: 07·도구 줄, git 줄). 모든 시험.

### 1093.5 하지 않는 것
링크, 푸시, 글을 더 고치는 일, 남은 작은 자료(`__data` 와 `__const` 7 B)의 조사.

### 1093.6 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 3)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| `m6_sparc_adopt.py` 는 고칠 것이 없음; §1090 기록을 `rest_through` 끝에 더하면 객체 수가 406 으로 맞음 | 도구를 그대로 두고 반영을 돌림: `rest_ok` 참, 시험 `test_rest_1093`(음성 시험 9) | ✅ 채택 |
| `bss_known` 은 그대로(§1090 기록은 `__bss` 를 더하지 않음) | `known_bss` 의 수 61 = 바탕의 `__bss` 객체 61(시험 `test_lines_1093`, 기록의 `bss_set`) | ✅ 채택 |
| 상태 글 둘은 쉼표 앞만 읽혀 OBJECT_MATCH 와 CODE+BSS_INFERRED 가 됨 | `grade_key` 와 기록의 등급 | ✅ |
| 새 덮어쓰기 `.c` 는 `SPARC_C` 표 하나에만 등록하면 됨; 그 밖에는 사전 검사, 견줄 스테이지, 관문, 허락 목록 | 스테이지 1175 파일(더함 2), 관문 110 모두 참 | ✅ 채택 |

### 1093.7 결과(2026-12-23) — SPARC 의 `__text` 가 모두 덮임
- 탐침 `1093-p01`(07 에 들어간 글; `09_validation/reconstruction/m4-sparc-scsi-1093-p01-20261223.json`, 9983a148…): 두 단위의 판정이 §1091·§1092 와 같음.
- 스테이지 `m3p1093-stage` 1175 파일(더함 2, 바뀜 0). 관문 110 모두 참.
- 실행 `m3p1093-cc`: 명령 814 모두 상태 0, 객체 408. 앞 객체 406 은 모두 앞과 같음(바이트까지 394, 12 는 실행 폴더 이름만 다름).
- 반영 기록 `09_validation/reconstruction/m4-sparc-adopt-1093-20261223.json`(63c5c7ad…, 두 번 같음): 받아들임. `esp` OBJECT_MATCH(COMMON 셋의 배치는 확인 안 됨), `scsi_subr` CODE+BSS_INFERRED(`__bss` 64 B 의 자리 0xf0131808 은 참조로 추론). 이름 셈은 예측과 같음(56 → 53, 221 → 221).
- 덮음(놓인 것의 비율이며 링크 결과가 아님): `__text` 97.97 → 100 %(993,944 B), `__const` 99.97 %, `__data` 97.24 → 99.86 %, 셋을 합쳐 97.89 → 99.98 %. 남은 것은 `__data` 277 B 와 `__const` 7 B.
- 앞 반영 여덟(§1062 ~ §1090)을 되돌린 나무에서 지금 도구로 다시 비교: 도구 해시 밖은 모두 같음. 시험 출력 60 모두 OK.
- 검증 `verify1093.py` 23/23(재배치 832 개를 손으로 풀어 두 객체의 텍스트와 자료를 원본과 견줌; 도구를 부르지 않음), `verify1092.py` 10/13: 예측한 두 줄(07·도구, git)과, 예측에서 빠뜨린 한 줄("D413 이 마지막 결정"; D414 를 더했으므로).
- 한계: `__text` 100 % 는 컴파일한 객체가 원본의 자리와 같다는 뜻이며, 등급에는 규칙 F·J·K 와 `__bss` 추론이 들어 있음(D189 대로 따로 셈). 링크(M7)와 부팅(M8)은 시작하지 않음. 두 새 파일의 글이 원래 소스였다는 증거는 없음.
- 디스크 정리(D414): `08_build/artifacts/m3p1073`·`m3p1077`·`m3p1086` 의 `gates/` 에서 사본 363 폴더(스테이지 321, 나무 42)를 지움. 스테이지는 매니페스트가 `m3p1090` 의 것과 같고, 나무의 내용은 남긴 곳이나 git 에 있음. `gates.json`·매니페스트와 자기 번호의 나무 등 6,693 파일은 SHA 그대로. 옮긴 채로 시험과 검증기 17 의 출력이 옮기기 전과 같음을 보고 지움.

## 1094. SPARC M7 링크 준비 조사 — 정의 없는 이름 53, 공용 변수 배치, 링크 순서 (코딩 전, 2026-12-23; 읽기만, 07·도구·실기 불변)

### 1094.1 목적과 범위
- 사용자 승인 "진행하세요"(D415): 원본과 지금 객체(`m3p1093-cc`, 408)를 읽기만 하여, 링크를 시작하기 전에 정해야 할 것을 표로 만듦. 07 변경, 실기 작업, 링크는 하지 않음.
- 산출: 조사 기록 `09_validation/reconstruction/m7-sparc-survey-1094-20261223.json` 과 이 절. 도구는 새 파일 하나 `10_tools/reconstruction/m7_sparc_survey.py`(읽기 전용).

### 1094.2 미리 본 사실(scratch/p1094)
- 원본: `__common` [0xf0133cf0, +48912), 이름 552(같은 주소 없음), 이름순 증가 구간 93. 정의도 COMMON 도 없는 이름 53 = 절대 기호 2(`_DVMA` 0xfff00000, `__mh_execute_header`) + 원본 `__common` 의 이름 51. `__common` 이름 가운데 지금 객체에 COMMON 이 없는 것은 85 이므로, 객체가 아예 언급하지 않는 이름이 34.
- 원본의 링크 모양: `__text` 정렬 2^12, `__data`·`__common` 정렬 2^4, `__PAGEZERO` 0x2000, `__LINKEDIT` 있음, 명령 7, `LC_UNIXTHREAD` 진입 0xf0002000. m68k(§787)의 `-segalign 4 -noseglinkedit` 와 다르므로 그대로 옮기지 않음.

### 1094.3 하는 일
1. **이름**: 53 과 언급 없는 34 각각에 원본 주소, 다음 이름까지의 간격(크기의 위 한계), 참조하는 객체, 원본에서 이웃한 이름, 참고 나무(Darwin 0.1, NeXTMach, Mach4)와 07 에서 같은 이름의 선언을 적음. 임자 객체는 순서 규칙이 정하는 만큼만 적고, 하나로 안 정해지면 후보를 모두 적음.
2. **공용 변수 규칙**: §778.7 ⓓ(링크 순서, 객체 안 `nlist` 순서에서 처음 언급한 순서; 같은 이름은 최대 크기; 정의가 이김)를 408 객체로 계산해 원본 주소와 견줌. 정렬 상한은 4·8·16·32 와 상한 없음을 이웃 쌍으로 시험. 어긋난 곳마다 어떤 객체의 어떤 언급이 모자라거나 남는지 적음.
3. **링크 순서**: 객체의 `__text` 주소순을 뼈대로 하고 `__const`·`__data`·`__bss` 주소가 같은 순서인지 시험. 텍스트가 없는 객체는 가능한 자리의 범위를 적음.
4. **합치는 절**: `__cstring` 과 `__OBJC` 의 문자열·포인터 절을 "처음 나온 순서로 하나씩" 규칙으로 합쳐 원본 바이트와 견줌. 나머지 `__OBJC` 절은 이어 붙인 크기와 원본 크기를 견줌.
5. **기호표**: 원본의 외부 기호와 객체의 외부 정의를 이름·절로 견줌(남는 것, 모자란 것).
6. **남은 바이트**: `__data` 277 B, `__const` 7 B, `__bss` 의 임자 없는 구간을 이웃 객체, 참조하는 코드와 함께 적음.

### 1094.4 끝 조건과 하지 않는 것
- 위 여섯 표가 도구 하나에서 두 번 같은 결과로 나오고, 도구를 쓰지 않는 검증기로 주요 수를 다시 셈. 규칙이 맞지 않는 곳은 "안 맞음" 으로 남기며 맞추려고 규칙을 덧붙이지 않음.
- m68k 규칙은 가설로만 씀. SPARC 의 `ld` 동작(정렬 상한, `__LINKEDIT`, `__text` 정렬의 원인)은 이 조사로 확정하지 않으며, 다음 계획의 실기 탐침으로 넘김.
- 크기는 원본에 적혀 있지 않으므로 간격에서 나온 값은 범위로만 적음.

### 1094.5 도구와 확인 방법
- `10_tools/reconstruction/m7_sparc_survey.py`(새 파일, 읽기 전용): 객체의 `__text` 자리순만으로 링크 순서를 정하고, 배치·합치는 절·재배치를 계산해 원본 바이트와 견줌. `ld` 는 부르지 않음. 시험 `test_m7_sparc_survey.py` 9(두 객체를 바꾼 순서, 묶음이나 60 B 를 뺀 경우가 어긋남으로 드러나는지 포함).
- 검증 `scratch/p1094/verify1094.py`: 도구를 부르지 않고 같은 계산을 따로 구현.

### 1094.6 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 4)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 자리 기록: `__text` 389/389, `__data` 254/260, `__const` 47/48, `__bss` 62/62; `__text` 없는 객체 19 | `scratch/p1094/chk.py` 가 같은 수를 내고, 기록된 자리의 바이트와 외부 기호가 모두 원본과 같음 | ✅ |
| 자리가 없던 7 구간의 주소 | 도구가 링크 순서만으로 계산한 주소 7 개와 같음(`places_not_recorded`) | ✅ |
| 정렬 상한별 어긋남 47·47·0·49·75(455 쌍) | `scratch/p1094/comm.py`, 도구, 검증기가 같은 수 | ✅ |
| `m7_m68k_link.py` 는 재배치 형식·상한·입력 집합 때문에 그대로 못 씀 | 새 도구를 따로 만듦. 적힌 행 번호는 열어 보지 않음 | ⚖️ 방향만 채택 |
| 순서 시험과 주소 시험을 나눌 것 | 순서는 언급된 518 개로, 정렬은 이웃 455 쌍으로 따로 셈. 크기를 간격에서 얻은 배치는 조건부로 적음 | ✅ 채택 |
| `__text` 없는 객체의 자리가 하나가 아닐 수 있음 | 다른 자리 66 가지를 모두 시험: `param` 의 두 자리만 결과가 달라지고 나빠짐. `libDriver_dma` 의 자리는 `__cstring` 순서가 정함 | ✅ 채택 |
| 재배치가 있는 언급을 "남는 언급" 으로 빼지 말 것 | 규칙을 "언급은 더할 수만 있음" 으로 둠 | ✅ 채택 |
| 포인터 절은 가리키는 문자열로 견줄 것 | 그렇게 구현. 이것으로 두 묶음의 거꾸로 된 순서를 찾음 | ✅ 채택 |
| 절대 기호 2 는 간격으로 크기를 말할 수 없음 | 원본 종류 `N_ABS` 확인, 표에 간격 없음 | ✅ 채택 |

### 1094.7 결과(2026-12-23) — 지금 객체로 원본의 모든 절 내용이 나옴(계산, 링크 아님)
- 기록 `09_validation/reconstruction/m7-sparc-survey-1094-20261223.json`(a91832d9…, 두 번 같음).
- **절**: 내용이 있는 24 절 1,302,596 B 가 모두 원본과 같음(다른 바이트 0; 재배치 56,105). 절의 시작과 끝, `__bss` 의 범위, 외부 정의 3,977 개의 값도 같음. 객체에만 있는 외부 이름은 0.
- **링크 순서**: `__text`·`__const`·`__data`·`__bss` 가 한 순서를 따름(뒤바뀜 0).
- **정정**: §1093.7 이 "남은 것" 으로 적은 `__data` 277 B 와 `__const` 7 B 는 새로 만들 것이 아님. 이미 있는 객체 7 개의 자리 모르던 조각(232 B 와 4 B; `strncat`·`mach_msg`·`fpu_sim`·`scsi_control`·`scsi_transport`·`fbutil`·`ufs_alloc`)과 정렬 채움(45 B 와 3 B)임.
- **미리 묶은 두 덩어리**(추론): `IODevice` … `SPARCFrameBufferDisplay`(객체 59)와 `HashTable_class` … `objc_sel`(16). 두 덩어리 안에서만 셀렉터·클래스 참조가 거꾸로 놓이고, 첫 덩어리의 `__data` 가 8 B 경계에서 시작함. `ld -r` 로 먼저 합쳤다고 보면 모두 설명됨. 참조가 없는 경계 객체가 어느 쪽인지는 정해지지 않음.
- **공용 변수**: 처음 언급한 순서 규칙과 정렬 상한 16 이 맞음(m68k 는 4). 552 이름이 모두 원본 주소에 놓이려면 언급 45 개가 더 있어야 함:

| 이름 | 언급해야 하는 객체(후보) |
|---|---|
| `_flush_cnt`, `_flush_rate`, `_flush_sum` | `cmu_syscalls` |
| `_fptraprp` | `vol`, `kdp`, `miniMonMachdep`, `APM` |
| `_fp_accrued_exceptions` 와 `_level15_spurious` … `_xlvl9_spurious`(32) | `fpu`, `in_cksum` |
| `_options_devinfo` | `autoconf`, `conf` |
| `_consdev`, `_fbdev`, `_mousedev`, `_rconsdev` | `conf`, `cons`(위 줄보다 뒤) |
| `_nscsi_devices`, `_sd_root` | `esp` |
| `_nzs` | `scsi_control` … `zs_async`(6) |
| `_type5kbd_owner` | `kmDevice` … `PCPointer`(9) |

- **정의가 없는 이름 53** = `__mh_execute_header`(링커가 만드는 이름으로 봄), `_DVMA`(절대 0xfff00000), 원본 `__common` 의 이름 51. 여기에 아무 객체도 언급하지 않는 34 를 더한 85 이름은 크기를 내는 선언이 필요함. 간격으로 본 위 한계는 대부분 8 B 이고, 큰 것은 `_mem_region` 1792, `_boot_file` 72, `_flush_*` 32·32·24.
- **`__bss`**: [0xf0132f3d, 0xf0132f7c) 63 B 를 아무도 참조하지 않음(4 B 정렬이면 60 B). 임자는 `kmGraphics` 다음부터 `PCPointer` 까지의 객체 가운데 하나.
- 링크 모양의 숫자(페이지 0x2000, `__text` 정렬 2^12, `__data` 정렬 2^4, `__LINKEDIT` 있음)의 원인은 조사하지 않음.
- 검증 `verify1094.py` 17/17.
- 내 잘못: 처음에 §1093 의 남은 바이트를 새 자료로 여긴 것; 시험 하나의 기대값을 잘못 적은 것(도구가 거부하는 것이 맞음).
- 한계: 원본의 `__common` 주소를 재배치 계산에 씀(추가 언급을 넣은 배치가 같은 주소를 내는 것은 따로 확인). 실제 `ld` 의 동작, 머리, 기호표, 원래의 링크 명령은 확인하지 않음. 추가 언급과 묶음은 원본에서 거꾸로 얻은 추론임.
- 다음 후보: (가) 실기 `ld` 로 지금 객체와 시험용 선언 객체를 링크하는 탐침(07 불변), (나) 85 이름의 선언과 `_DVMA`, 60 B 를 07 의 어느 머리·소스에 둘지 정하기.

## 1095. SPARC M7 링크 탐침 — 실기 `ld` 로 지금 객체와 시험용 선언 객체를 링크 (코딩 전, 2026-12-23; 07 불변, 커널 설치·재부팅 없음)

### 1095.1 목적과 범위
- 사용자 승인 "진행하세요"(D416). §1094 가 계산으로 얻은 규칙이 실기 `/bin/ld`(cctools-209.4)에서도 맞는지, 원본 파일의 모양(머리, 적재 명령, 정렬, 기호표)을 내는 옵션이 무엇인지 확인함.
- 시험용 객체는 진단용이며 07 에 넣지 않음. 결과가 원본과 같아져도 M7 완료가 아님(07 의 소스에서 나온 것이 아니므로).

### 1095.2 미리 본 사실
- x86 에서 바이트까지 같았던 링크(`s6p559-ln1`)는 `ld -r` 로 `libDriver_kern.o` 와 `libkobjc.o` 를 먼저 만들었음. Darwin 0.1 `kernel/conf/Makefile.i386:69`·`objc/Makefile.postamble:152`·`driverkit-1/libDriver/Makefile:631` 도 같은 꼴. §1094 의 두 묶음과 맞는 정황.
- 원본의 기호 4531 은 모두 외부 기호이고 이름순, `n_desc` 는 모두 0, 문자열표는 기호 순서대로 빈틈없이 이어짐. 머리 뒤 [2192, 8192) 는 모두 0.

### 1095.3 입력
- 객체 408(`m3p1093-cc`, 기록의 SHA-256 그대로), §1094 기록의 링크 순서.
- 시험용 어셈블리(이 계획에서 작성, `as -arch sparc`):
  - `x_flush`: `_flush_cnt` 32, `_flush_rate` 32, `_flush_sum` 24. 이름이 `cmu_syscalls` 의 이름 사이에 들어가야 하므로 `ld -r cmu_syscalls.o x_flush.o` 로 합친 객체를 `cmu_syscalls` 자리에 둠.
  - 따로 끼워 넣는 선언 객체: `x_fptraprp`(`APM` 뒤), `x_spurious`(`_fp_accrued_exceptions` 와 `_level15_spurious` … `_xlvl9_spurious`, `in_cksum` 뒤), `x_options`(`autoconf` 뒤), `x_consdev`(4 이름, `conf` 뒤), `x_scsi`(`_nscsi_devices`·`_sd_root`, `esp` 뒤), `x_nzs`(`zs_async` 앞), `x_type5`(`PCPointer` 앞).
  - `x_bss`: 참조 없는 `__bss` 60 B(정렬 4), `PCPointer` 앞.
  - `x_rest`: 순서는 이미 맞고 크기만 없는 이름들의 `.comm` 과 `_DVMA = 0xfff00000`. 링크 끝.
  - 크기는 §1094 의 간격(다음 이름까지)이며 추정임.
- 묶음: `ld -r` 로 `libDriver_kern.o`(59)와 `libkobjc.o`(16).

### 1095.4 명령(한 실행 `m7p1095-ln1`)
1. 어셈블, `ld -r` 셋.
2. 링크 변형(모두 `-arch sparc -static -e _start -segaddr __TEXT 0xf0000000`): A 옵션 더 없음; B `-sectalign __TEXT __text 1000`; C B 와 `-sectalign __DATA __data 10`; D B 에서 묶음을 쓰지 않고 객체를 그대로 나열(대조군); E B 에서 시험용 선언의 자리를 모두 링크 끝으로 옮김(순서 규칙의 대조군).
3. 각 결과에 `strip -x`.
- 실패할 수 있는 처음 쓰는 꼴이므로 상태는 `_log/status` 로 읽음. 한 변형이 실패해도 다른 변형은 판정함.

### 1095.5 예측과 판정
- 예측: B 또는 C 의 내용 있는 24 절과 `__common` 주소가 원본과 같음. A 는 `__text` 가 0xf0002000 이 아닌 곳에서 시작함. D 는 `__message_refs`·`__cls_refs`·`__data` 에서, E 는 `__common` 에서 어긋남.
- 견줌은 층별: 머리와 적재 명령, 절마다 바이트, 외부 기호의 이름·종류·값, 문자열표, 파일 전체의 SHA-256. 다르면 첫 자리와 그 임자 객체를 적음.
- 새 도구 `10_tools/reconstruction/m7_sparc_link.py`(`stage`·`cmd`·`compare`)와 시험. 도구를 쓰지 않는 검증기로 다시 견줌.
- 도구 지문은 실행 앞뒤로 남기고 §1018 의 지문과 같음을 봄(`ld`·`as`·`strip` 은 `kr_run` 이 해시함).
- 하지 않는 것: 07 변경, 커널 설치, 부팅, 선언의 소스 자리 결정.

### 1095.6 codex 교차검토(실행 전, gpt-6.2-sol·medium, 읽기 전용, 물음 4)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 끼워 넣은 선언의 자리로 552 이름이 모두 원본 순서(묶음을 쓰든 안 쓰든) | 실제 링크 인자 나열로 따로 계산: 어긋남 0·0, 대조군 E 는 513 | ✅ |
| 빈 `__text` 의 정렬은 조립 결과를 봐야 함 | 링크 결과의 절 시작·끝이 모두 원본과 같음 | ✅ 결과로 확인 |
| 입력의 최대 정렬은 `__text` 2^2, `__data` 2^3 이므로 C 가 기준 | 객체 전수: 2, 3 | ✅ 채택 |
| D·E 는 맞는 쪽(B 또는 C)의 옵션을 쓸 것; E 는 `cmu_syscalls` 원래 객체를 그 자리에 둘 것 | D·E 를 C 의 옵션으로 바꿈(1095.4 의 "B 에서" 를 대신함). E 는 초안이 이미 그 꼴 | ✅ 채택 |
| `_DVMA` 를 외부 절대 기호로 | 초안에 `.globl` 이 있음; 결과의 기호 종류가 원본과 같음 | ✅ |
| 실패한 명령이 있으면 `collect` 가 거부함 | `kr_run.py` 의 상태 검사를 열어 확인. 그때 `stage/` 를 해시로 확인해 읽도록 함(이번에는 쓰이지 않음) | ✅ 채택 |
| SPARC 어셈블러 뒷단도 지문에 넣을 것 | 지문 파일에 `/lib/sparc/as` 가 이미 있음 | ✅ 변경 없음 |

### 1095.7 결과(2026-12-23) — 시험용 선언을 더한 링크가 원본 파일과 같음
- 실행 `m7p1095-ln1`: 명령 23 모두 상태 0, 진단문 없음, 도구 지문은 앞뒤와 §1093 이 같음. 기록 `09_validation/reconstruction/m7-sparc-p1095-link-20261223.json`(c2d2d9fb…, 두 번 같음).

| 링크 | 옵션·순서 | 원본과의 차이 |
|---|---|---|
| A | 옵션 더 없음 | `__text` 가 0xf0000bf0 에서 시작, 파일 8192 B 짧음 |
| B | `-sectalign __TEXT __text 1000` | 1 B: 머리의 `__data` 정렬 필드(2^3, 원본 2^4) |
| **C** | B 와 `-sectalign __DATA __data 10` | **없음. 파일 1,441,656 B 가 같고 SHA-256 `287ababa…`** |
| D | C, 묶음 없이 | `__text` 4236, `__data` 817, `__message_refs` 854, `__cls_refs` 20 B(§1094 의 모형이 낸 수와 같음) |
| E | C, 선언을 끝으로 | `__common` 552 가운데 38 만 제자리, `__text` 6118 B |

- 뜻: 객체 408, §1094 의 링크 순서, 두 묶음의 `ld -r`, 처음 언급한 순서 규칙이 실기 `ld` 에서 맞음. 머리·적재 명령·`__LINKEDIT`·기호표·문자열표도 `strip -x` 뒤 같음. 이 객체들로 원본 파일을 얻는 데 필요한 링커 규칙은 모두 확인됨(두 정렬의 원래 출처는 모름).
- **아직 07 로 만든 커널이 아님**: 시험용 객체 10 개(크기 있는 이름 86 의 `.comm`, `_DVMA`, `__bss` 60 B)가 들어감. 이것을 07 의 선언으로 바꾸고 한 번에 다시 컴파일·링크해 같아져야 M7 이 끝남.
- 한계: 파일이 같다는 것은 원래의 링크 명령이나 소스가 같다는 증거가 아님. `-sectalign` 두 개는 원래 옵션이었을 수도 있고, `locore.s` 같은 어셈블리의 `.align` 에서 왔을 수도 있음(지금 07 의 SPARC `.s` 에는 `.align 2`·`3` 만 있음). 이름의 크기는 간격이라 위 한계임.
- 검증 `verify1095.py` 15/15, 시험 14 OK.
- 내 잘못: 1095.4 에서 대조군 D·E 의 바탕을 B 로 적음(C 가 맞음). 도구 초안을 codex 회신 전에 씀(실행은 회신을 확인한 뒤에 함).
- 다음 후보(§1096): 85 이름의 선언, `_DVMA`, 60 B, 두 정렬을 07 의 어디에 둘지 근거를 모아 표로 만들고, 사용자 결정 뒤 07 반영과 전체 재빌드·링크. 그 뒤 M8(QEMU 부팅).

## 1096. SPARC M7 — 시험용 선언을 대신할 07 의 자리 조사와 탐침 (코딩 전 계획, 2026-12-23; 07 불변, 실기는 컴파일과 링크만)

### 1096.1 목적과 범위
- 사용자 승인 "신중하게 진행하세요. 연속 10회차 진행합니다."(D417): §1096 을 1 회로 하여 §1105 까지 이어서 진행. D413 과 같은 범위로 봄(회마다 계획 → codex → 작업 → 검증 → 로컬 커밋; 푸시·커널 교체·재부팅·라이선스 판단·큰 자료 지우기는 하지 않고 물음).
- 이 절: §1095 의 시험용 객체 10 을 07 의 선언으로 바꿀 때의 자리를 정할 근거를 모으고, 07 파일의 사본에 선언을 넣어 컴파일·링크한 파일이 원본과 같은지 봄. 07 은 바꾸지 않음.

### 1096.2 사실(python)
- 지금 객체의 COMMON 크기는 모두 8 의 배수(487/487, 가장 작은 것 8): 이 컴파일러는 크기를 8 로 올려 냄. 간격 8 은 1–8 B 변수를 뜻하므로 `int`·포인터와 맞음.
- `_cnt`, `_rate`, `_sum`, `_total` 과 `_flush_*` 는 모두 `cmu_syscalls` 에서 처음 나옴. 이 파일만 `<sys/vmmeter.h>` 를 읽고, 그 머리는 `struct vmmeter cnt, rate, sum;` 을 정의함. `midasm.s` 는 `_flush_cnt` 의 +0 … +20 여섯 칸을 하나씩 올림(24 B; `_flush_sum` 뒤의 간격 24 와 같음).
- `_mem_region` 1792 = 28(`struct mem_region`) × 64. 07 의 `srmmu_init.c` 가 이미 64 를 한계로 씀. `_boot_file` 72: `NBOOTFILE + 1` = 65 를 올린 값(x86 `i386_init.c:98` 과 같은 꼴).
- 언급이 모자라는 이름은 후보 가운데 바로 앞 이름의 객체에서 이름순이 이어짐: `kmDevice`(`_glLanguage`, `_prettyp`, `_type5kbd_owner`), `esp`(`_nesp`, `_nscsi_devices`, `_sd_root`), `autoconf`(`_dkn`, `_options_devinfo`), `zs_async`(`_nzs`, `_zsaline`).
- 참조 없는 `__bss` 60 B: SPARC 객체의 형 가운데 크기가 57–63 인 것은 `TYPE5Keyboard.m` 의 `struct zsline`(60) 하나(후보 9 객체에서). 우연일 수 있어 근거로 쓰지 않음.
- SPARC 의 트랩 표(`_scb`)는 4096 경계에 있어야 하는 하드웨어 제약이 있으므로 `__text` 정렬 2^12 는 `locore.s` 의 `.align 12` 로도 설명됨.

### 1096.3 두 가지 배치
| 이름 | A(권장안) | B(대안) |
|---|---|---|
| `_flush_cnt`·`_rate`·`_sum` | SPARC 덮어쓰기 `bsd/sys/vmmeter.h`(NeXTMach 글 = SDK 글) 끝의 `#ifdef sparc` | 같음 |
| `_fptraprp` | `kdp_machdep.c` | `miniMonMachdep.c` |
| `_fp_accrued_exceptions`, `*_spurious` 모두 | `fpu.c` | 같음 |
| `_options_devinfo` | `autoconf.c` | `conf.c` |
| `_consdev`·`_fbdev`·`_mousedev`·`_rconsdev` | `conf.c` | `cons.c`(SPARC 만) |
| `_nscsi_devices`·`_sd_root` | `esp.c` | 같음 |
| `_nzs` | `zs_async.c` | `scsi_transport.c` |
| `_type5kbd_owner` | `kmDevice.m` | `EventSrcPCKeyboard.m` |
| `_boot_file`·`_mem_region`·`_num_regions`·`_mem_size`·`_virtual_avail`·`_virtual_end`·`_etext`·`_vac_mode`·`_utimersp` | `sparc_init.c` | 같음 |
| `_contexts`·`_econtig` / `_kernel_pmap` / `_keyclick` | `srmmu_init.c` / `pmap.c` / `consconf.c` | 같음 |
| `_DVMA` | `locore.s` 의 절대 기호 | 같음 |
| `__bss` 60 B | `BasicConsole.c` 의 정적 배열 | `FBConsole.c` 의 정적 배열 |
| 정렬 2^12, 2^4 | `locore.s` 의 `.align 12`, `.align 4` | `ld` 의 `-sectalign` 두 개 |

### 1096.4 하는 일과 예측
1. 스테이지 `m3p1093-stage` 의 사본에서 위 파일들만 고치고(고친 줄은 선언과 정렬뿐), 고친 것만 `m3p1093-cc` 와 같은 명령으로 컴파일. 나머지는 `m3p1093-cc` 의 객체.
2. 링크 순서는 §1094, 묶음은 §1095 와 같고 시험용 객체는 하나도 넣지 않음.
3. 예측: 고친 객체는 COMMON·정의 안 된 이름·정렬·60 B 밖의 절 내용과 재배치가 그대로. A 와 B 의 링크가 둘 다 원본과 같음(바이트로 구별되지 않음).
4. 결과를 표로 적고 어느 배치로 할지는 사용자에게 물음.

### 1096.5 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 4)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| A·B 모두 552 이름이 원본 순서 | 두 링크 결과에서 552 이름이 모두 원본 주소 | ✅ 결과로 확인 |
| `*_spurious` 는 59 개이고 28 은 `locore.o` 에서 처음 나옴 | 원본 이름 59 = 도구의 목록(시험). 28 이라는 수는 세지 않음 | ✅ / ⏭️ 28 |
| 선언 형: `boot_file[NBOOTFILE + 1]`, `u_int *utimersp`, `u_int mem_size` 등 | 고친 파일의 `extern` 줄 형을 그대로 씀. 두 배치 모두 컴파일됨 | ✅ |
| `utimersp` 의 형이 파일마다 다름(`caddr_t`, `u_int *`) | 07 의 `fillsysinfo.c`·`fpu.c`·`sparc_init.c` 를 열어 확인. 원래부터 있던 것이고 코드는 원본과 같으므로 고치지 않음 | ✅ 사실, 변경 없음 |
| `cons.c` 는 x86 과 함께 쓰는 파일이라 SPARC 조건이 필요 | 컴파일 명령의 입력이 `machdep/i386/cons.c` 임을 확인. A 는 이 파일을 건드리지 않음 | ✅ |
| `sparc_init.c`·`srmmu_init.c`·`pmap.c`·`consconf.c` 는 코드가 바뀔 수 있음 | 네 객체의 절 바이트와 이름별 재배치가 모두 그대로 | ❌ 바뀌지 않음 |
| `locore.s` 의 자료 정렬을 올리면 객체 안의 자료 시작이 0x3248 → 0x3250 으로 옮겨질 수 있음 | 검증기가 29 워드의 +8 을 찾음. 처음에 "절 바이트가 같다" 고 적은 제 글이 틀렸음 | ✅ |
| 안 쓰는 정적 배열이 꼭 60 B 를 내는지 볼 것 | 두 배치에서 `__bss` 60 B, 정렬 2^2 | ✅ |
| `locore.s` 의 `.align` 두 개로 `-sectalign` 없이 충분할 것 | A 의 머리·절 정렬이 원본과 같음 | ✅ |

### 1096.6 결과(2026-12-23) — 시험용 객체 없이도 원본 파일과 같음; 두 배치는 구별되지 않음
- 기록 `09_validation/reconstruction/m7-sparc-p1096-decl-20261223.json`(532ac0e8…, 두 번 같음). A = 실행 `m7p1096-ln3`, B = `m7p1096-ln5`. 둘 다 명령 18 모두 상태 0, `strip -x` 한 파일이 원본과 같음(`287ababa…`).
- 다시 컴파일한 14 객체: B 의 14 와 A 의 13 은 절의 바이트가 `m3p1093-cc` 와 같음. A 의 `locore` 는 `__data` 의 정렬이 2^4 가 되면서 객체 안의 자료 시작이 0x3248 → 0x3250 으로 옮겨져 29 워드(`__text` 28, `__data` 1)가 +8 이 됨(재배치되는 값이므로 링크 뒤에는 같음). 그 밖에 달라진 것은 이름의 종류(정의 안 됨 → COMMON)와 새 이름, 60 B 의 `__bss`, A 의 `locore` 정렬.
- **원본 바이트가 정하는 것**: `_flush_*` 의 자리(`cmu_syscalls` 가 읽는 머리 또는 그 파일), `_fp_accrued_exceptions` 와 `*_spurious` 31 의 자리(`fpu` 또는 `in_cksum`), `_nscsi_devices`·`_sd_root` 의 자리(`esp`), 순서와 크기의 위 한계.
- **정하지 않는 것**: 나머지 이름의 파일, 60 B 의 임자와 뜻, 정렬이 소스에서 왔는지 링크 옵션에서 왔는지, 변수의 정확한 형과 부호.
- A 를 권하는 까닭: 바로 앞 이름의 객체에서 이름순이 이어지는 파일이고, x86 과 함께 쓰는 `cons.c` 를 건드리지 않으며, 트랩 표의 4096 경계 제약이 소스에 드러남.
- 내 잘못: 처음에 다시 컴파일한 객체의 바이트가 모두 같다고 적음(위의 29 워드를 놓침; 검증기가 잡음). 스테이지에 소스 전부와 객체를 함께 넣어 실기의 명령줄 한도를 넘김(`m7p1096-ln1`, 컴파일 전에 멈춤). 그 뒤 컴파일하지 않는 `.c` 를 빼면서 `EventSrcPCKeyboard.m` 이 읽는 `PCKeymap.c` 도 뺌(`m7p1096-ln4`, B 의 컴파일 실패). 두 실행은 결과로 쓰지 않음. `ln2` 는 실행하지 않음. A 의 스테이지는 `PCKeymap.c` 가 빠진 채이나 A 의 14 파일은 그것을 읽지 않음.
- 검증 `verify1096.py` 18/18, 시험 18 OK.
- 사용자에게 물을 것: 07 에 A 와 B 가운데 어느 배치로 넣을지.

## 1097. SPARC M7 — D418: B 배치를 07 에 반영하고, 07 에서 한 번에 컴파일·링크 (코딩 전 계획, 2026-12-23; 커널 설치·재부팅 없음)

### 1097.1 결정과 정정
- 사용자가 1096.3 의 두 배치 가운데 **B 배치**를 고름(D418).
- 정정: 1096.3 과 질문에 "B 는 x86 과 함께 쓰는 `cons.c` 에 SPARC 조건이 들어간다" 고 적은 것은 틀림. SPARC 의 `cons.c` 는 §950(D263, D264)부터 전용 덮어쓰기 `v183.34/sparc/src/machdep/i386/cons.c` 이므로 B 도 SPARC 파일만 바꿈.

### 1097.2 07 의 변경(글은 §1096 의 B 스테이지와 바이트까지 같게)
1. 바뀌는 SPARC 덮어쓰기 13: `machdep/sparc/` 의 `locore.s`(`_DVMA` 두 줄뿐), `miniMonMachdep.c`, `sparc_init.c`, `srmmu_init.c`, `pmap.c`, `fpu.c`; `machdep/i386/cons.c`; `bsd/dev/sparc/` 의 `conf.c`, `consconf.c`, `esp.c`, `scsi_transport.c`, `EventSrcPCKeyboard.m`, `FBConsole.c`.
2. 새 SPARC 덮어쓰기 머리 하나: `bsd/sys/vmmeter.h` = NeXTMach mk-108.1 `sys/vmmeter.h`(SDK 의 것과 바이트가 같음, 원래 고지 유지) + 끝쪽의 `#ifdef sparc` 블록(작성). 다른 아키텍처의 빌드에는 들어가지 않음.
3. PROVENANCE 바뀐 행 13·새 행 1, MODIFICATIONS 새 행 14.

### 1097.3 도구
1. `pre1097_tree.py`·`pre1097.json`: 위 변경을 되돌린 나무(§1086 의 꼴: 바뀐 파일은 줄 단위로 되돌리고 앞뒤 해시 고정).
2. `stage_sparc.py --plan 1097`: `vmmeter.h` 를 `OVLFROM` 에 등록, `precheck_1097`(바뀐 14 — 그 가운데 `vmmeter.h` 만 출처도 바뀜 — 나머지 1161 그대로, 더함 0), 관문 `sparc1093`.
3. 새 도구 `m7_sparc_build.py`: 명령 파일(`m3p1093-cc` 의 줄을 접두어만 바꾸고, 묶음 둘·링크·`strip` 을 이어 한 실행으로)과 비교.
4. 링크 옵션은 B: `-arch sparc -static -e _start -segaddr __TEXT 0xf0000000 -sectalign __TEXT __text 1000 -sectalign __DATA __data 10`.

### 1097.4 받아들임 조건과 예측
- 실행 `m3p1097-cc`: 한 실행에서 07 의 스테이지로 408 객체를 모두 다시 컴파일하고 링크한 파일이 원본과 같음 → **M7 끝**.
- 408 가운데 394 는 `m3p1093-cc` 와 같음(실행 폴더 이름 밖), 14 는 §1096 의 B 객체와 같음.
- 관문 모두 참, 앞 계획의 시험은 되돌린 나무에서 모두 OK. x86·m68k 의 07 파일은 하나도 바뀌지 않으므로 그 빌드는 다시 하지 않음(git 으로 확인).
- 검증 `verify1097.py`, 앞 검증기 `verify1096.py`(예측 BAD: `07 unchanged`, git 줄; D417 줄은 그대로 참).

### 1097.5 하지 않는 것
- 선언의 원래 자리·형·뜻을 증명했다고 적지 않음. x86·m68k 의 소스 변경, 실기에 커널 설치, 푸시.

### 1097.6 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 3)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| `vmmeter.h` 를 `OVLFROM` 에 1097 로 등록하면 앞 계획에서는 건너뜀; 13 파일의 등록은 그대로 | 시험 `test_precheck_1097`(811·1093 은 skip, 1097 은 header), 사전 검사 56/56 | ✅ 채택 |
| 1175 경로, 바뀐 14, 그대로 1161, 더함 0 | `precheck_1097` 이 같은 수를 강제 | ✅ |
| `test_precheck_1073` 의 `v > 925` 가 새 등록을 거부함 | 그 줄을 열어 확인, `925 < v <= 1073` 으로 고침 | ✅ 채택 |
| 지금의 07 글을 읽는 앞 계획의 시험들은 되돌린 나무에서만 통과 | 앞 시험은 모두 관문이 만든 나무에서 돌림. 적힌 행 번호는 하나하나 열어 보지 않음 | ⚖️ 방향만 채택 |
| 명령 818, 한 실행에 들어감 | 명령 파일 818, 실행의 상태 줄 818 | ✅ |
| `DONE`·`EXPECT` 만으로는 모자람: 상태 줄의 순서, 새 객체가 한 번씩 링크됨, 원본과의 비교를 따로 볼 것 | 도구의 받아들임 조건과 `verify1097.py` 에 넣음 | ✅ 채택 |

### 1097.7 결과(2026-12-23) — **SPARC M7 끝: 07 에서 한 번에 만든 커널이 원본과 바이트까지 같음**
- 실행 `m3p1097-cc`(스테이지 `m3p1097-stage` 1175 파일): 명령 818 모두 상태 0. 07 에서 408 객체를 모두 다시 컴파일하고 `ld -r` 두 번, `ld`, `strip -x` 를 한 실행에서 함. 결과 1,441,656 B 가 `03_original/sparc/binaries/mach_kernel` 과 같음(SHA-256 `287ababa…`).
- 기록 `09_validation/reconstruction/m7-sparc-p1097-build-20261223.json`(6ca421ec…, 두 번 같음): 받아들임. 객체 394 는 `m3p1093-cc` 와, 14 는 §1096 의 B 객체와 같음(절·재배치·외부 이름).
- 07: SPARC 덮어쓰기 13 이 바뀌고 `bsd/sys/vmmeter.h` 하나가 새로 들어감. PROVENANCE 바뀐 행 13·새 행 1, MODIFICATIONS 새 행 14. x86·m68k 가 쓰는 파일은 바뀌지 않음.
- 관문 111 모두 참. 시험 출력 65 모두 OK(그 가운데 9 는 나무에 맞지 않는 항목 8 개씩을 건너뜀; §1093 과 같은 수). 검증 `verify1097.py` 15/15(처음에 한 줄이 틀림: 검증기가 `@R/stage/` 꼴의 출력 경로를 몰랐음). `verify1096.py` 는 예측한 두 줄(07, git)만 BAD.
- 앞 반영 여덟을 다시 비교하는 일은 하지 않음: `m6_sparc_adopt.py` 와 그 입력이 바뀌지 않았고, 이번에는 커널 파일 전체를 견줌.
- 한계: 파일이 같다는 것은 원래 소스나 링크 명령이 같다는 증거가 아님. 자리가 정해지지 않은 여섯 파일의 선언과 60 B 의 정적 배열(임자·형·뜻 모름)은 1096.3 의 B 를 고른 것임. 실기의 컴파일러는 이름이 같은 다른 판이며(지문 기록), 시각·호스트 이름은 원본의 `vers` 문자열을 그대로 소스에 둔 것임. QEMU 부팅(M8)은 §1098.
- 내 잘못: 사용자에게 드린 B 의 설명이 틀렸음(1097.1). 빌드의 첫 시도는 스테이지 이름을 빠뜨려 시작되지 않음(실행 번호는 쓰이지 않음). 새 도구가 잘못된 접두어를 거부하지 않는 것을 시험이 찾아 고침.

## 1098. SPARC M8 L3 — 07 에서 만든 SPARC 커널의 QEMU 부팅 시험(D417 의 3 회차; 07 은 바꾸지 않음)

### 1098.1 사실(확인함)
- 시험할 커널: `08_build/runs/m3p1097-cc/out/k.kernel`(1,441,656 B, SHA-256 `287ababa…`). 시험 디스크의 바탕 `09_validation/images/sparc/openstep42-sparc-ss20.raw`(1024 MiB, SHA-256 `1cd6b27b…`, `nextufs fsck -n` 다섯 단계 경고 없음, 33529 파일)의 `/mach_kernel`(inode 17025, 0444, nlink 2)도 같은 바이트임. 그래서 부팅 결과는 원본 커널과 구별되지 않고, 소스에 대한 새 증거가 아님. 보이는 것은 새 이름으로 넣은 파일이 부트 프로그램·커널·사용자 공간까지 이어진다는 것과 절차임(§788 과 같음).
- 부트 프로그램 `/usr/standalone/sparc/boot`(66,200 B, `OPENSTEP boot v40.13.1`): `boot: ` 에서 10 초를 기다리며, 디스크의 `BootHelp.txt` 가 적은 꼴은 `[kernel] [-v] [-s] [-a] [options]`. 없는 파일에는 `Can't find %s` 문자열이 있음(동작은 실행으로 판정).
- `vm-sparc20.sh boot --disk RAW --snapshot --vnc SOCK`: SS-20, OBP 2.22, 디스크와 NVRAM 에 쓰지 않음. NVRAM 은 입력 없이 디스크로 부팅하도록 되어 있음(2026-10-25 기록). QEMU 실행 중 없음. 저장 공간 여유 11,660 MB.
- `-display none` 은 부트 프로그램을 멈추게 하므로 VNC 를 씀.

### 1098.2 준비(QEMU 없이; 어긋나면 멈춤)
1. 커널 사본 `09_validation/images/sparc/kernels/mach_kernel.l2`(무시 대상), SHA-256 대조.
2. 시험 디스크 `09_validation/images/sparc/openstep42-sparc-ss20.l2test.raw` = 바탕의 사본(이름이 비어 있음을 확인, 같은 SHA-256, 바탕과 다른 inode).
3. 사본에만 `nextufs mkfile --from-file … /mach_kernel.l2` 와 `--chmod … 0444`, 이어서 `fsck -n`(다섯 단계와 요약 줄이 있고 경고가 없으며 파일 수가 하나 늘어남).
4. 읽기 전용 확인(`installed_kernel_identity.py` 의 읽기 코드): 새 파일은 일반 파일·0444·0/0·1,441,656 B·같은 SHA-256, `/mach_kernel` 불변. 바탕의 SHA-256 불변.

### 1098.3 부팅(매번 새 QEMU, 시험 디스크 + `--snapshot`; 임시 덮개는 `TMPDIR` 로 저장소의 scratch 에)
- 드라이버 `scratch/p1098/ss20.py`(QMP): `send-key`·`screendump`(PNG)·`query-status`·`memsave`·`stop`·`quit` 만 씀. 화면은 제가 PNG 를 읽어 판단함.
- P(관찰): 입력 없이 부팅해 화면을 1 초마다 남기고, `boot:` 가 나오는 때와 모양을 얻음. 뒤의 실행은 그 모양이 나타난 다음에 글자를 넣음.
- R0(대조): `nosuchkern -v -s`. 커널이 뜨지 않아야 함. 시간 제한 3 분.
- R1(단일 사용자): `mach_kernel.l2 -v -s`. 시간 제한 10 분. `hostinfo`, `ls -l /mach_kernel.l2`.
- R1 의 셸에서 QMP `memsave` 로 `__TEXT`(0xf0000000)를 읽어 파일과 비교함. 커널이 자기 코드를 고칠 수 있으므로 다른 바이트의 자리만 기록하고 판정에는 쓰지 않음.
- R2(다중 사용자): `mach_kernel.l2 -v`. 시간 제한 15 분. 로그인 창 또는 Workspace.
- 끝: `stop`·`quit`, 프로세스 종료, 시험 디스크·바탕·NVRAM 의 SHA-256 불변.

### 1098.4 판정(미리 정함)
- L3(QEMU) 충족 = R0 에서 커널이 뜨지 않고, R1 이 `NeXT Mach 4.2: … RELEASE_SPARC` 판 문자열로 단일 사용자 셸에 이르러 `hostinfo` 가 같은 문자열을 내며, 해시가 모두 그대로임. R2 는 이른 단계를 기록함.
- R1·R2 가 패닉하거나 멈추면 화면을 남기고, 같은 시험을 `/mach_kernel` 로 돌려 비교함. 기능은 고치지 않음.
- 한계: QEMU 만이고 실기는 아님.

### 1098.5 codex 교차검토(부팅 전, gpt-6.2-sol·medium, 읽기 전용, 물음 5)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 첫 낱말이 커널 이름, 나머지는 인자; 없는 이름이면 `Can't find …` 뒤 `boot:` 로 돌아오고 시간 제한이 없어짐 | 문자열 둘이 있음을 확인. 기계어 주소는 따라가 보지 않음; 동작은 R0·R1 로 판정 | ⚖️ 실행으로 판정 |
| VNC 만으로 `send-key` 가 Sun 키보드에 감; 대기열이 차면 조용히 버려지므로 한 글자씩 보낼 것 | `escc.c:218–223`(256 칸이 차면 버림), `ui/input.c:46–50` 열람. 도구는 한 글자씩 보냄 | ✅ |
| `memsave` 는 `0xf0000000`, 크기 `0xfe000`(파일의 `__TEXT`) | Mach-O 머리에서 두 값 확인; `physmem-qmp-cmds.c` 의 읽기 경로 열람. 접근 비트가 바뀔 수 있다는 말은 확인하지 않음 | ✅ 값만 |
| `TMPDIR` 를 따르고 `-snapshot` 은 모든 `-drive` 에 걸림 | `block.c:851–872`, `vl.c:718–723`, `blockdev.c:577` 열람; 끝에 해시로 다시 확인 | ✅ |
| 거짓 통과: 글자가 안 들어가도 R0 은 시간 초과로 통과할 수 있음; 두 커널이 같은 바이트라 셸·`hostinfo`·메모리 비교로는 어느 파일인지 알 수 없음 | 1098.1·1098.4 와 맞음 | ✅ 채택(아래) |

**고친 판정(R0·R1 실행 전에 적음)**: R0 은 `Can't find nosuchkern` 과 새 `boot:` 가 화면에 있어야 통과. R1·R2 는 넣은 글줄 `mach_kernel.l2 …` 와 부트 프로그램의 `Loading …`(이름이 나오면 그 이름)이 화면에 남은 것을 먼저 확인함. 비교에 더해, 같은 이름을 쓰는 커널이 없을 때 실패한다는 것(R0)이 이름이 쓰인다는 근거임.

### 1098.6 결과(2026-12-23) — **SPARC M8 L3(QEMU) 충족**
- 준비: 시험 디스크 `openstep42-sparc-ss20.l2test.raw` 에 `/mach_kernel.l2`(inode 73, 0444, 1,441,656 B, SHA-256 `287ababa…`)를 넣음. `fsck -n` 은 33529 파일에서 33530 파일로, 다섯 단계 경고 없음.
- R0 `nosuchkern -v -s`: `Can't find nosuchkern` 뒤 새 `boot:`. 커널은 뜨지 않음 → 이름이 실제로 쓰임.
- R1 `mach_kernel.l2 -v -s`: 판 문자열 `NeXT Mach 4.2: Sun Apr 27 14:33:09 PDT 1997; root(rcbuilder):Objects/mk-183.34.obj~4/RELEASE_SPARC`, 약 45 초에 단일 사용자 셸. `hostinfo` 가 같은 문자열(448.00 MB, 태스크 10, 스레드 26). 게스트의 `cmp /mach_kernel.l2 /mach_kernel` 은 출력 없음.
- R2 `mach_kernel.l2 -v`: 장치 설정 뒤 약 15 초마다 빈 줄을 내며 기다림(`rc.net` 의 `en0` 주소 자동 설정). 341 초에 `c` 를 넣었으나 그대로였고, 354 초에 Ctrl+C 를 넣자 이어져 20 초 안에 로그인 창. 로그인은 하지 않음.
- 메모리의 `__TEXT` 0xfe000 B 가운데 다른 낱말은 14: 트랩 표의 0 번·0xff 번 칸, `mon_breakpoint_vec`, `_romp`, `_bootops`. 실행 중에 채우는 자리로 보이며 판정에는 쓰지 않음.
- 끝: 바탕 디스크 `1cd6b27b…`, 시험 디스크 `5476a06b…`, NVRAM `a5acd937…` 모두 처음과 같음. 임시 덮개 남지 않음.
- 기록 `09_validation/reconstruction/m8-sparc-p1098-boot-20261223.json`(01afe794…), 화면은 무시 대상 `09_validation/images/sparc/logs/l3-boot-20261223/`. 검증 `verify1098.py` 10/10.
- 한계: QEMU 만이고 실기는 없음. 커널이 설치본과 같은 바이트이므로 소스에 대한 새 증거가 아님. R2 의 대기를 설치본 `/mach_kernel` 로 다시 재지는 않음(같은 바이트이고, 멈춤이 아니라 네트워크 대기였음). 2026-10-25 의 부팅은 입력 없이 Workspace 까지 갔는데, 이번에는 왜 대기했는지는 확인하지 않음(그 뒤 디스크에 개발자 CD 를 설치했음).
- 틀린 예측: 고친 판정에서 기대한 `Loading <이름>` 은 나오지 않음(부트 프로그램은 `Loading OPENSTEP` 만 찍음). 이름의 근거는 화면에 남은 입력 줄과 R0 임. 드라이버에 `&` 키가 빠져 R1 의 명령 하나가 중간에서 끊겼고, `cmp` 까지만 실행함.

## 1099. SPARC M7·M8 결과의 문서 반영과 빌드 입력의 출처 확인(D417 의 4 회차; 07 불변, push 없음)

### 1099.1 사실(확인함)
- `README.md:43` 은 SPARC 재구성이 시작되지 않았다고 적혀 있음. `HOWTOCOMPILE.md`·`HOWTOUSE.md` 에는 SPARC 절이 없음. 전체 빌드의 명령 파일은 무시 대상 `08_build/runs/tools/m3p1097-cc.cmd` 에만 있음(m68k 는 `06_reconstruction/m68k-l2-*.cmd` 로 추적함, §789).
- 스테이지 `m3p1097-stage` 1175 파일 가운데 57 은 출처가 07 이 아님: 실기 SDK 의 `/NextDeveloper/Headers/**/sparc/` 44(로컬 사본 `08_build/artifacts/m0p792/sdk-sparc`), `darwin01` 13.
- 실행 `m3p1097-cc` 의 `cc -M` 406 줄이 적은 스테이지 파일은 936. 그 가운데 07 이 아닌 것은 SDK 의 SPARC 머리 32 이고, `darwin01` 13 은 하나도 읽지 않음.
- `kern/kalloc.c`·`kern/ns_timer.c` 두 컴파일에는 `cc -M` 줄이 없어 이 확인에서 빠짐.
- **내 잘못**: 1097.7 과 STATUS 에 "07 에서 만든" 이라고만 적었음. 정확히는 "07(로컬 전용 `nextdev`·`nextdev_private` 포함)과 실기 SDK 의 SPARC 머리 사본에서" 임. m68k(§787)도 같은 방식이었음(`sdk-m68k`).

### 1099.2 할 일
1. 실기에서 전체를 다시 빌드함(`m7p1099-min`): `m3p1097-stage` 에서 07 밖의 출처이면서 `cc -M` 목록에 없는 25 파일(`darwin01` 13, SDK 12)을 **뺀** 1150 파일의 스테이지와, 접두어까지 같은 명령 818. 없는 파일은 읽을 수 없으므로, 결과가 원본과 같으면 25 파일은 필요 없는 것임.
2. 새 도구 `10_tools/reconstruction/m7_sparc_inputs.py`(`stage`, `compare`): 뺀 스테이지를 만들고, 실행 결과를 비교해 기록 `m7-sparc-p1099-inputs-20261223.json` 을 냄. 받아들임 = 명령 818 의 상태가 모두 0, 커널이 원본과 같음, 07 밖의 입력은 SDK 의 SPARC 머리 32 뿐이고 그 SHA-256 이 `sdk-sparc` 사본과 같음, 32 는 모두 목록에 있음(하나라도 읽는 컴파일이 있음).
3. `06_reconstruction/sparc-l2.cmd` = `m3p1097-cc.cmd` 의 사본(바이트 그대로; 주소·계정·홈 경로가 없는지 먼저 봄).
4. 문서: `README.md`(현재 상태에 SPARC 절, 날짜), `HOWTOCOMPILE.md` 11 절, `HOWTOUSE.md` 7 절, `06_reconstruction/README.md`, `11_emulation/README.md`(부팅 확인 한 줄), STATUS(정확한 표현과 SPARC 절의 "까지 했고" 줄 뒤의 지금 상태).
5. 문서에 적은 절차는 실제로 확인함: 새 디렉터리에 `stage_sparc.py --plan 1097 stage` 를 돌려 목록이 `m3p1097-stage` 와 같은지, `kr_run.py` 가 명령 파일을 읽는지, 문서의 경로·해시·수가 맞는지 python 으로 대조.

### 1099.3 하지 않는 것
- 07 과 앞 기록은 고치지 않음. SDK 머리를 07 로 옮기지 않음(D017·D018: 로컬 전용, 자리만 다름). 공개 화면 그림은 새로 넣지 않음. push 없음.

### 1099.4 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 4)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| `-c` 408, `cc -M` 406, 빠진 것은 `kalloc.c`·`ns_timer.c`; 짝의 옵션은 모두 같음 | python 으로 같은 수, 옵션 차이 0 | ✅ |
| `cc -M` 은 `-imacros` 의 머리를 빠뜨리므로 충분하지 않음 | 같은 때 따로 확인: 목록에 있는 `meta_features.h` 가 259 컴파일뿐이고, 그것이 부르는 `cpus.h` 등이 목록에 없음 | ✅ 채택: 처음 계획(두 파일의 `cc -M` 만 더 돌림)을 버리고 25 파일을 뺀 전체 빌드로 바꿈 |
| 스테이징이 필요로 하는 무시 대상: `m3p809-stage` 와 목록, `m3p1093-stage` 의 목록, `nextdev`·`nextdev_private`; `m3p809-stage` 를 다시 만들려면 `m0p792/sdk-sparc` | 새 디렉터리에 스테이지를 만들어 목록이 같음을 확인. 코드 줄은 하나하나 열지 않음 | ⚖️ 문서에는 앞의 넷과 `sdk-sparc` 를 적음 |
| 낡은 문장: `README.md:43`, `HOWTOCOMPILE.md` 제목·머리, `HOWTOUSE.md` 머리, `06_reconstruction/README.md`, STATUS 의 "M5 진행 중" | `README.md:43`·`STATUS.md:34` 를 열어 확인, 나머지는 grep 으로 SPARC 언급이 없음을 확인 | ✅ 채택 |

### 1099.5 결과(2026-12-23)
- 실행 `m7p1099-min`(스테이지 `m7p1099-stage` 1150 파일, 명령 파일은 `m3p1097-cc` 와 같음): 명령 818 모두 상태 0, 커널이 원본과 같음(SHA-256 `287ababa…`). 뺀 25 파일(`darwin01` 13, SDK 12)은 필요 없음.
- 그래서 SPARC 커널의 입력은 07 의 1118 파일(로컬 전용 `nextdev`·`nextdev_private` 포함)과 실기 SDK 의 SPARC 머리 32 뿐임. 32 는 `sdk-sparc` 사본과 같음.
- 기록 `09_validation/reconstruction/m7-sparc-p1099-inputs-20261223.json`(0bdacb87…, 두 번 같음): 받아들임. 시험 4 개 OK.
- 추적하는 명령 파일 `06_reconstruction/sparc-l2.cmd`(명령 818)와 문서 여섯(README, HOWTOCOMPILE 11 절, HOWTOUSE 7 절, `06_reconstruction/README.md`, `11_emulation/README.md`, STATUS)을 고침. HOWTOCOMPILE 의 스테이징은 새 디렉터리에서 돌려 목록이 같음을 확인함.
- 스테이지의 07 파일 1118 가운데 1115 는 지금의 07 과 같음. 나머지 셋(`machdep/i386/unix_startup.c`, `unix_signal.c`, `pc_support/PCinit.c`)은 얼린 바탕 스테이지에 남은 옛 글임. x86 전용이라 어느 명령에도, 어느 의존 목록에도 없으므로 결과와 무관함. §1097 의 검증은 `v183.34` 아래만 보아 이것을 말하지 않았음.
- 검증 `verify1099.py` 14/14(처음 12/14: 위의 셋과, 실행 중에만 있는 `ABSROOT` 링크를 문서 경로로 검사한 것). `verify1098.py` 는 예측한 git 줄만 BAD.
- 내 잘못: 1097.7 의 "07 에서 만든" 은 SDK 머리 32 를 빠뜨린 표현이었음(STATUS 에서 고침; 1097.7 은 기록이라 그대로 둠). 처음 계획의 `cc -M` 만으로는 증명이 되지 않았음. 도구의 첫 판은 입력 목록에서 `run.cmd`·`run.sh` 를 거르지 않아 맞는 결과를 거부했음(고침).
- 한계: 공개 저장소만으로는 빌드를 재현할 수 없음. 바탕 스테이지와 SDK 머리 사본은 라이선스를 정하지 않아 로컬에만 있음(D017, x86·m68k 와 같음).

## 1100. SPARC 밖 `authored` 행의 출처 재기 — 읽기만(D417 의 5 회차; 07·PROVENANCE·MODIFICATIONS 불변)

### 1100.1 목적과 사실(python)
- §1019 는 SPARC 의 `authored` 53 파일만 재었고, SPARC 밖은 "재지 않음" 으로 남김. 지금 `07_kernel/PROVENANCE.tsv` 의 `authored` 372 행 가운데 `v183.34/sparc` 가 84, 그 밖이 **288** 임(그때의 274 에서 늘었음). 파일은 모두 있음: `.h` 141, `.m` 86, `.c` 53, `.s` 4, `.defs` 4.
- 288 가운데 237 행은 이미 "nearly the same as Darwin 0.1 …"(D030)이라고 적음. 나머지 **51** 행은 그런 말이 없음("no reference text" 또는 "structure only" 가 많음). 85 행은 공개하지 않는 `nextdev_private` 임.
- 고칠 것이 나오면 이 회차에서 고치지 않음. 고지와 출처 종류는 규칙(D013·D017·D030)이 있는 것과 사용자 결정이 필요한 것으로 나누어 다음 회차에 넘김.

### 1100.2 방법(재기 전에 고정)
1. 도구는 §1019 의 `scratch/p1019/scan1019.py`(82112b68…)·`lex1019.py`(95595823…)를 바꾸지 않고 씀. 참조 나무와 금지 경로(D055: Mach4 의 `gpl`·`linux`)도 같음. **문턱도 §1019.4 그대로**: 100 토큰 이상 0.45, 40–99 0.60, 40 미만 0.75, 그리고 24 토큰 이상 같은 줄.
2. 07 안의 파일은 참조로 세지 않고(자기 자신과 파생본이 들어 있음), `01_resources/upstream` 의 여섯 나무만 봄.
3. 주석은 따로 봄: 이어진 낱말 8 개 이상이 참조의 주석과 같은 곳(주석은 원본 바이트에 없으므로 가장 뚜렷한 표시).
4. 파일마다 세 가지로 나눔: **적힘**(가장 닮은 글의 파일 이름이 그 행이나 파일 머리에 있음), **안 적힘**(문턱을 넘었는데 없음), **근거 없음**(문턱을 넘지 않음).
5. "안 적힘" 은 모두 제가 두 글을 열어 읽고 §1019 의 기호로 나눔: N·F(바이트나 부르는 꼴이 정하는 짧은 겹침)·P(일부)·S(표현을 따름). SDK 머리와 같은 글(선언이 SDK 에서 온 것)은 F 로 두고 그렇게 적음. 지역 변수 이름과 주석이 같은지를 먼저 봄.

### 1100.3 산출물과 검증
- 기록 `09_validation/reconstruction/m9-provscan-1100-20261223.json`: 파일:줄, 길이, 점수, 판단만(참조 글은 넣지 않음).
- `verify1100.py`: 따로 짠 낱말 나누기로 288 을 다시 훑어(12 토큰 조각의 겹침), "근거 없음" 으로 둔 파일 가운데 겹침이 큰 것이 없는지, 인용한 줄이 실제로 겹치는지, git 상태가 그대로인지 봄.
- 한계: 글이 같다는 측정일 뿐이고, 누가 어떻게 옮겼는지나 라이선스 판단은 아님(D017). 40 토큰 미만 함수는 놓칠 수 있음. 가진 참조 나무 밖의 글(SunOS, NeXT 비공개 소스 등)과는 견주지 못함.

### 1100.4 codex 교차검토(재기 전, gpt-6.2-sol·medium, 읽기 전용, 물음 3)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 도구의 `refs()` 는 기본으로 07 을 참조에 넣어 자기 자신과 맞음; 문턱과 주석 비교는 도구에 없음 | `lex1019.py` 의 `refs(with07=True)` 열람 | ✅ 채택: `scan1100.py` 가 `refs(False)` 로 부르고, 문턱은 `cls.py`, 주석은 `sh1100.py` 에서 함 |
| 머리 파일은 24 토큰 줄만 잼; SDK 를 셋째 비교로 둘 것 | 같은 생각(1100.2) | ✅ 채택: 12 토큰 조각에서 SDK 머리에도 있는 것을 뺌 |
| 주석이 같은 것이 뚜렷한 표시 | 그런 말이 없는 45 파일에서는 `machdep/m68k/ioconf.c` 의 두 조각(설정 도구가 찍는 꼴)뿐. "거의 같음" 을 적은 파일에서는 많음(1100.5) | ✅ 재었음 |
| 참조 글을 따른다고 보는 열 파일 | 아홉은 측정에서도 문턱을 넘고, `diskstruct.h`·`NSPanel.h` 는 같은 이름·값을 이미 적고 있음. 판단은 두 글을 열어 제가 함 | ⚖️ 여덟은 S, 둘은 D |

### 1100.5 결과(2026-12-23)
- 재기: 288 파일, 함수 2,230, 참조 4,707 파일. 기록 `09_validation/reconstruction/m9-provscan-1100-20261223.json`(285dd511…), 검증 `verify1100.py` 9/9(다른 낱말 나누기; 처음에 12 토큰 함수 하나가 우연한 닮음으로 걸려 기록에서 뺌).
- "거의 같음" 을 적은 파일(행·머리·MODIFICATIONS 가운데 어디든) 243. `kern/ns_timer.c` 는 다른 파일의 행에 이름이 나와 잘못 세어진 것이고(아래 S), 나머지는 가장 닮은 글의 이름을 적고 있거나, 글꼴 자료이거나, 닮은 글이 없음.
- 그런 말이 없는 45 가운데 문턱을 넘지 않은 것 23. 나머지는 함께 읽고 나눔(기록에는 이미 적힌 것 5 를 더해 28 파일): **S 15, P 4, D 5, F 4**.
- **S(지역 변수 이름과 차례까지 참조를 따름)**:
  - Darwin 0.1 을 따름, 행에 "닮을 수 있음"(D027)을 적음 9: `kern/kdp_udp.c`, `kern/mach_fat.c`, `bsd/netinet/igmp.c`, `machdep/i386/in_cksum.c`(D027 은 이 파일의 결정), `machdep/m68k/in_cksum.c`(앞 파일에서 옴), `machdep/i386/APM_i386.c`, `pc_support/PCexception.c`, `pc_support/PCtimers.c`, `machdep/i386/bios_asm.s`. 다만 "structure only" 라는 말은 측정과 맞지 않음(D030 은 이 말을 쓰지 않기로 함).
  - Darwin 0.1 을 따르는데 **그렇게 적지 않음 3**: `kern/power.c`, `kern/ns_timer.c`(머리에 "no reference … text was copied"), `machdep/i386/io_prim.c`.
  - GCC 2.7.2 `libgcc2.c` 와 같은 꼴 3: `machdep/m68k/ashldi3.c`·`lshldi3.c`·`lshrdi3.c`. 지역·멤버 이름(`uu`, `w`, `bm`, `carries`, `s.low`)과 차례가 같음. 머리는 "GNU 글을 들이지도 견주지도 않았음"(D145)이라고 적음. 07 에 GNU 글을 두지 않는다는 D247 과 맞지 않을 수 있음. SPARC 의 같은 일(`dihelp.c`)은 D358 에서 바이트로 만든 `.s` 로 바꾸었음.
- **P(일부)**: `kern/callout.c`, `machdep/i386/machine_clock.c`(`us_spin_calibrate`), `bsd/dev/i386/conf.c`, `bsd/ufs/ufs_byte_order.c`.
- **D030 파일의 주석**: "거의 같음" 을 적은 파일 가운데 155(공개 100)는 이어진 낱말 8 개 이상의 주석이 참조와 같고, 57(공개 46)은 주석 조각의 절반 넘게가 같음(예: `libDriver/Kernel/EventDriver.m`, `libDriver/IODiskPartition.m`, `objc-runtime/NXString.h`). 주석은 원본 바이트에 없음. D030 은 "글이 거의 같음" 을 알고 내린 사용자 결정이지만, 주석까지 같다는 수는 그때 보고하지 않았음. 결정을 다시 볼지는 사용자 몫임.
- 이 15 파일은 Darwin `kernel/` 에 대응 파일이 있으므로(m68k 셋은 GCC) D030 의 예외가 아님. AGENTS.md 는 Darwin(APSL) 글을 고지와 함께만 커밋하도록 함. 이 파일들은 이미 공개되어 있음. **고칠지와 어떻게 고칠지는 사용자 결정**(D017): 이 회차에서는 고치지 않음.
- 한계: 1100.3 과 같음. 바이트가 정하는 글(특히 어셈블리와 짧은 함수)과 옮긴 글을 완전히 가를 수는 없음.

## 1101. m68k — 지금의 07 로 296 객체를 다시 컴파일하고 링크해 원본과 견줌 (D417 의 6 회차, 코딩 전 계획, 2026-12-23; 07 불변, 실기는 컴파일·링크만)

### 1101.1 왜
- m68k 의 마지막 링크는 §787(2026-11-09)임. 그 뒤 296 객체의 전체 컴파일은 §848(`m4p848-cc`)까지 했고 링크는 하지 않았음.
- §787 의 스테이지와 지금의 07 은 24 파일이 다름(python): `v183.34/common` 에서 오는 것 10(§822–§848; `.c` 8, `.h` 2), m68k 덮어쓰기 7(그 가운데 다섯은 코드 줄이 바뀜: `vm_pager`·`if_venip`·`kern_exit`·`subr_prf`·`kern_clock`), 07 본 파일 7(§1020 의 고지, §1081 의 `PCinit.c`). 이 가운데 m68k 가 컴파일하는 것은 17.
- x86 은 §1081 뒤로 `07_kernel/src` 가운데 SPARC 파일 하나만 바뀌었으므로(`git diff`) 다시 하지 않음.

### 1101.2 할 일
1. 스테이지 `m3p1101-m68k-stage`: `stage_m68k.py --plan 848`(등록된 가장 뒤 번호)으로 만들고, 고정된 바탕에 옛 글로 남은 일곱(`mach_loader.c`·`miniMon.c`·`if_vtrip.c`·x86 넷)을 지금의 07 로 바꿈. 단정: 07 에서 온 모든 파일의 해시가 지금의 07 과 같고, 찾는 순서(m68k → common → 본 파일, D068)를 어긴 파일이 없음. 도구는 고치지 않음.
2. 컴파일 `m7p1101-m68k-cc`: §787 의 명령 296 줄 그대로(소스 이름·옵션·순서), 스테이지만 바뀜.
3. 링크 `m7p1101-m68k-ln`: §787 의 링크 도구 그대로(배치·순서·모든 단정), 입력만 새 객체.
4. 새 ID, 새 폴더만 씀. 실기의 커널·부팅·데몬은 건드리지 않음.

### 1101.3 판정(미리 정함)
1. 명령 296 과 2 가 모두 상태 0, 입력·도구 해시 같음. 실기 `/lib/m68k` 다섯 파일의 해시가 앞뒤로 `m0p413/tools-post.txt` 와 같음.
2. 296 객체는 `m7p787-cc1` 의 같은 객체와 디버그 기록(STABS)을 빼고 같음(절의 바이트, 재배치, 기호). 자기 글과 읽는 머리(`vm/vm_pager.h`·`vm/vnode_pager.h`)가 모두 바뀌지 않은 객체는 파일째 같음. 머리만 바뀐 객체는 디버그 기록이 다를 수 있음.
3. strip 한 `mach_kernel` 이 원본과 파일째 같음(832,196 B, SHA-256 `dff6c51c…`).
4. 어긋나면 멈추고 원인을 찾음. 07 을 이 회차에서 고치지 않음.

### 1101.4 codex 교차검토(실행 전, gpt-6.2-sol·medium, 읽기 전용, 물음 3)와 제 확인
내가 틀렸던 것(먼저): ① `common` 에서 오는 파일의 수(12 → 10, python). ② 판정 2 가 머리만 바뀐 객체를 생각하지 않았음. ③ 진행 중에 "m68k 는 파일별 탐침만 거쳤다" 고 말했으나 §848 까지 296 객체를 모두 다시 컴파일했음.

| codex 주장 | 제가 연 곳 | 판정 |
|---|---|---|
| 스테이지는 지금의 07 과 같음. 예외는 `mon/global.h` 하나(D132: m68k 덮어쓰기 대신 `07_kernel/nextmach/mon/global.h`) | manifest 4790–4791, `stage_m68k.py` 216 | 채택: 정해진 예외 |
| 바꾸기는 manifest 의 파일만 보므로 07 에 새로 생긴 파일은 못 봄 | `git diff --diff-filter=ADR`(§787 뒤): 새 파일은 `libDriver/sparc/` 넷뿐, m68k 가 읽지 않음 | 채택, 해당 없음 |
| 디버그 기록만 다르면 링크 도구의 단정에 걸리지 않음; 길이가 4 바이트가 아닌 재배치면 도구의 한계로 멈출 수 있음 | `build_ln.py` 의 `relocation length` 단정 | 채택: 그 단정에 걸리면 도구의 한계인지 먼저 봄 |
| 링크 도구의 "차이 0" 예측은 재배치가 §787 과 같다는 증명이 아님 | 같은 곳 | 채택: 판정은 `cmp` 와 객체 견줌으로만 함 |
| `.c` 가 그대로여도 머리가 바뀌면 다를 수 있음(`vm_init.c` 가 `vnode_pager.h` 를 읽음) | `vm_init.c:50`, 두 머리의 `diff`(`void` → `boolean_t`) | 채택: 판정 2 를 고침 |
| 줄이 밀리면 `__LINE__` 이 바뀔 수 있으나 `MACH_ASSERT=0` 이라 `ASSERT` 는 비어 있음 | `generated/mach_assert.h`, `kern/assert.h` 45–66; `__LINE__` 을 쓰는 스테이지 파일은 머리 둘뿐(grep) | 채택 |

### 1101.5 결과(2026-12-23) — 지금의 07 로 만든 m68k 커널이 원본과 바이트째 같음
- `m7p1101-m68k-cc`(296)·`m7p1101-m68k-ln`(2): 모두 상태 0. **`mach_kernel` = 원본**(`cmp`, 832,196 B, SHA-256 `dff6c51c…`).
- 296 객체 가운데 279 는 §787 과 파일째 같고, 글이 바뀐 17 은 디버그 기록만 다름. 머리만 바뀐 객체에서 달라진 것은 없음.
- 실기 도구 지문은 네 번 모두 같음. 기록 `09_validation/reconstruction/m7-m68k-p1101-build-20261223.json`(85e94a42…), 검증 `verify1101.py` 13/13.
- 이로써 세 아키텍처 모두 지금의 07 로 원본과 같은 커널이 됨: x86 §1081(그 뒤 x86 이 읽는 07 은 그대로), SPARC §1097, m68k §1101.
- 찾은 결함(다음 회차에서 고침): `HOWTOCOMPILE.md` 10 절의 `--plan 786` 은 `common` 과 그 뒤의 07 글을 빼고 스테이지를 만듦. `--plan 848` 도 고정된 바탕의 옛 글 7 을 남김. 결과 커널은 어느 쪽도 같지만 "지금의 07" 이라는 말과 맞지 않음.
- 한계: 받아들인 명령 줄을 그대로 씀(커널 Makefile 이 아님). 다시 부팅하지 않음(파일이 원본과 같음).

## 1102. 스테이지가 지금의 07 과 같은지 보는 도구와 m68k 빌드 안내 고침 (D417 의 7 회차, 코딩 전 계획, 2026-12-23; 07 불변, 실기 실행 없음)

### 1102.1 왜
- 고정된 바탕 스테이지에 옛 글이 남는 일이 두 번 있었음(§1099 SPARC 셋, §1101 m68k 일곱). 두 번 다 결과에는 영향이 없었지만, 있었어도 도구가 알려 주지 않았을 것임.
- `HOWTOCOMPILE.md` 10 절은 `--plan 786` 으로 스테이지를 만들라고 하여 `v183.34/common` 과 그 뒤의 07 글이 빠짐.

### 1102.2 할 일
1. 새 도구 `10_tools/reconstruction/stage_current.py`(이미 있는 도구는 고치지 않음):
   - `check ARCH STAGE`: manifest 의 해시와 디스크가 같은지, 07 에서 온 파일이 지금의 07 과 같은지, 찾는 순서(`v183.34/ARCH` → `common` → 본 파일)로 다른 파일이 뽑혀야 하는 자리가 있는지를 말하고, 하나라도 있으면 상태 1.
   - `refresh ARCH STAGE NEW_STAGE`: 새 폴더에 사본을 만들어 옛 글만 지금의 07 로 바꾸고, 새 manifest 에 해시와 바꾼 목록을 적음(쓴 스테이지는 바꾸지 않음; 1102.4). 찾는 순서가 다른 자리는 바꾸지 않고 멈춤.
   - 정해진 예외는 도구 안의 표로 둠: m68k `src/mon/global.h`(D132).
2. 시험 `test_stage_current.py`: 임시 나무로 같음·옛 글·순서 어긋남·예외·디스크 변조.
3. `HOWTOCOMPILE.md` 10 절: `--plan 848` 뒤에 `refresh` 와 `check` 를 넣고, §1101 의 실행을 근거로 더함.

### 1102.3 판정(미리 정함)
1. 새로 만든 스테이지(`--plan 848` + `refresh`)의 나무가 §1101 에서 원본과 같은 커널을 낸 스테이지와 파일마다 같음. 그러므로 실기에서 다시 만들지 않음.
2. `check` 가 `m3p1101-m68k-stage` 에서 0, `m4p786-base-stage` 에서 1(옛 글과 순서 어긋남), SPARC `m3p1097-stage` 에서 1(§1099 의 셋).
3. 앞 도구와 07 은 그대로.

### 1102.4 codex 교차검토(코딩 전, gpt-6.2-sol·medium, 읽기 전용, 물음 3)와 제 확인
| codex 주장 | 제가 연 곳 | 판정 |
|---|---|---|
| 찾는 순서의 예외는 m68k `mon/global.h` 하나; SPARC 은 없음, 옛 글 셋 | 두 manifest 를 python 으로 견줌(같은 결과) | 채택 |
| `src/bsd/nextdev/snd_msgs.h` 는 07 의 다른 자리에서 옴(D123); 같은 길의 후보가 없으므로 적힌 출처를 그대로 둠 | `stage_m68k.py` 168 | 채택: 후보가 없으면 적힌 출처를 씀 |
| 쓴 스테이지를 제자리에서 바꾸면 `test_stage_sparc.py` 5907 의 검사와 §1101 의 기록이 깨짐 | 그 줄들, `verify1101.py` 의 기록 해시 | 채택: `refresh` 는 새 폴더에만 씀 |
| 10 절에 `common` 과 "새 이름이어야 함" 이 빠짐; 명령 파일 둘은 §1101 의 `RUN` 줄과 같음 | `cmp`(두 파일 모두 같음) | 채택 |

### 1102.5 결과(2026-12-23)
- `stage_current.py`(시험 7 OK). `--plan 848` + `refresh` 로 만든 나무가 §1101 의 스테이지와 파일마다 같음(`diff -r`). 따라서 안내의 절차는 원본과 같은 커널을 낸 입력을 만듦.
- `check`: `m3p1101-m68k-stage` 0; `m4p786-base-stage` 25(옛 글 15, 순서 10; 옛 안내대로 만들면 `common` 10 이 빠짐); SPARC `m3p1097-stage` 3(§1099 에 적은, 컴파일되지 않는 x86 파일).
- `HOWTOCOMPILE.md` 10 절을 고침. 검증 `verify1102.py`. 실기 실행 없음, 07 불변.
- 한계: 07 에 새로 생긴 파일은 스테이지에 그 길이 없으면 알려 주지 않음. x86 의 스테이지는 `l2_rebuild.py` 가 07 에서 바로 만들므로 넣지 않음.

## 1103. PR #2(m68k FPSP) 검토 — 읽기와 시험 링크만 (D417 의 8 회차, 코딩 전 계획, 2026-12-23; 병합·댓글·07 변경 없음)

### 1103.1 왜
- 2026-12-17 사용자 결정: SPARC 의 분석과 정리가 끝난 뒤 검토. SPARC 은 M7·M8 까지 끝났고 문서에도 적었음(§1097–§1099).
- PR(커밋 `48593b99d`, 98 파일)은 m68k FPSP 구역(43,380 B)을 지금의 혼성 `fpsp.s`(NeXTMach 줄 + 바이트에서 쓴 줄, D174) 대신 "legacy NS 3.x codebase" 의 Motorola `.sa` 41 개로 만듦. 전체 링크는 하지 않았다고 적음.

### 1103.2 할 일
1. PR 의 내용은 `scratch/p1103/` 의 따로 만든 저장소에만 받음. 본 저장소의 git 과 07 은 건드리지 않음. PR 의 도구(`gen_fpsp.py`, `conv.c`)는 실행하지 않음.
2. 사실 확인: 출처의 말, 고지, NeXTMach 판과의 차이, PROVENANCE 의 해시, 결정 번호와 계획 번호의 겹침, 지금의 main 과의 충돌.
3. 시험 링크: §1101 의 스테이지에서 `fpsp.s`·`fpsp.h` 를 빼고 PR 의 `generated/fpsp/` 42 파일을 넣어 PR 의 명령 파일로 컴파일하고 §1101 의 링크 줄로 링크. 실기는 컴파일·링크만.
4. 결과와 사용자가 정할 것을 적음. GitHub 에는 아무것도 쓰지 않음.

### 1103.3 판정(미리 정함)
- 시험 커널이 원본(`dff6c51c…`)과 같으면 "PR 의 기술 주장이 맞음", 다르면 다른 자리를 적음. 어느 쪽이든 받을지는 D174·출처·라이선스에 대한 사용자 결정임.

### 1103.4 codex 교차검토(시험 빌드 전, gpt-6.2-sol·medium, 읽기 전용, 물음 3)와 제 확인
| codex 주장 | 제가 연 곳 | 판정 |
|---|---|---|
| main 과 부딪히는 파일 다섯(DECISIONS·계획서·MODIFICATIONS·PROVENANCE·HOWTOCOMPILE); 도구 둘과 명령 파일은 그대로 들어감 | `git apply --check`(같은 다섯) | 채택 |
| D347 은 main 에서 SPARC §1009 의 결정으로 쓰고 있음; §2001 은 비어 있음 | `DECISIONS.md` 351 | 채택 |
| 시험이 공정함(FPSP 밖의 295 줄이 같음); 생성기와 PR 의 `--plan 2001` 은 따로 확인해야 함 | 명령 견줌(python): 다른 줄 42, 빠진 줄은 `fpsp.s` 하나 | 채택, 한계로 적음 |
| "세 줄 고침" 은 세 곳 네 줄임; `#if NeXT` 갈래에 기댐 | `skeleton.sa` 526·565·575·601, `skeleton.s` 472–488 | 채택. 결과 바이트가 원본과 같으므로 갈래는 맞게 골라졌음 |
| 출처(보관본이나 판)와 에뮬레이터 기록은 글쓴이만 댈 수 있음 | 근거 문서(어디서 얻었는지 없음) | 채택 |

### 1103.5 결과(2026-12-23)
- **PR 의 기술 주장은 맞음**: PR 의 생성 파일로 컴파일·링크한 `mach_kernel` 이 원본과 바이트째 같음(`cmp`, `dff6c51c…`). `M4_fpsp.o` 는 92,588 B, SHA-256 `f453b249…` 로 PR 에 적힌 값과 같고, 다른 295 객체는 §1101 과 파일째 같음. 명령 337 + 2 모두 상태 0. 기록 `09_validation/reconstruction/m7-m68k-p1103-pr2-20261223.json`(f91f1028…).
- 좋은 점: 지금의 혼성 `fpsp.s` 는 `.word` 줄 2,397 개가 든 바이트에서 쓴 글이고, PR 은 이름과 주석이 있는 원문과 Makefile 의 순서임.
- **그대로 병합할 수 없는 까닭**:
  1. D174(사용자 확정)는 "나중 판 Motorola 소스를 가져오지 않음, 외부 반입 없음" 임. PR 의 `.sa` 는 3.x 판(1990-12 ~ 1991-07)으로, NeXTMach 의 1.x 판(1990-10)보다 뒤의 것임. 같은 이름의 39 파일이 모두 다르고 다섯(`bugfix`·`round`·`scale`·`sgetem`·`smovecr`)은 NeXTMach 에 없음.
  2. 출처가 "the legacy NS 3.x codebase" 라고만 적혀 있음. 저장소·보관본·판이 없음. 공개된 적이 없는 소스일 수 있음.
  3. `.sa` 는 모두 Motorola 의 "UNPUBLISHED PROPRIETARY SOURCE CODE" 고지를 가짐(지금 쓰는 NeXTMach 줄도 같은 고지). `conv.c` 와 `Makefile` 에는 고지가 없음. 라이선스 판단은 사용자 몫(D017).
  4. D347 을 "사용자 확정" 으로 적었으나 이 저장소의 사용자가 한 결정이 아니고, 번호도 이미 쓰고 있음.
  5. main 과 다섯 파일이 부딪힘. `HOWTOCOMPILE.md` 10 절은 §1102 에서 바뀌었음.
- 본 저장소에는 PR 커밋이 로컬 참조 `refs/pr/2` 로 전부터 있음(어느 가지에도 없음, 푸시되지 않음). 이번에 받은 것은 `scratch/p1103/repo` 뿐임.
- 확인하지 않은 것: `conv.c` 로 `.sa` 에서 `.s` 가 나오는지, PR 의 `stage_m68k.py --plan 2001`.
- **사용자가 정할 것**: D174 를 바꾸어 받을지, 출처를 먼저 물을지, 정중히 사양할지. 병합·댓글은 하지 않았음. 댓글의 영문 초안은 `scratch/p1103/reply-draft.md`.

## 1104. §1100 에서 찾은 파일의 고지 초안과 m68k 시프트 셋의 `.s` 초안 — 결정 준비 (D417 의 9 회차, 코딩 전 계획, 2026-12-23; 07 불변)

### 1104.1 왜
- §1100: 고지 없이 참조 글을 따르는 파일이 S 15(Darwin 12, GCC 꼴 3), P 4. AGENTS.md 는 Darwin 글을 고지와 함께만 커밋하게 하고, D247 은 GNU 글을 07 에 두지 않게 함. 고칠지는 사용자 결정(D017)이므로 07 은 고치지 않고, 결정하면 바로 넣을 수 있는 글과 증거를 `scratch/p1104/` 에 만듦.

### 1104.2 할 일
1. Darwin 을 따르는 16 파일(S 12, P 4)의 초안: §1020 의 꼴 그대로. 참조 파일의 고지 주석을 바이트 그대로 머리에 두고, `/* Modified 2026-12-23: see 07_kernel/MODIFICATIONS.md */`, 그 뒤 설명 주석에서 사실과 다른 말("structure only", "no reference text was copied" 따위)을 어느 함수가 어느 파일을 따르는지로 바꿈. 파생 사본(`ns_timer.c` 의 m68k·SPARC, `callout.c` 의 common, `conf.c` 의 SPARC)도 같은 덩어리(1104.4 에서 고침).
2. `ashldi3`·`lshldi3`·`lshrdi3`: 원본 바이트에서 만든 m68k `.s` 초안(D358 의 `dihelp.s` 와 같은 길). GCC 글도 지금의 `.c` 도 보지 않고 바이트만 풂.
3. 실기 컴파일만: 초안을 넣은 x86 줄과 m68k 줄, `.s` 셋. m68k 는 링크까지 해서 원본과 견줌.

### 1104.3 판정(미리 정함)
1. 초안의 코드 토큰이 지금 글과 같음(주석만 다름). 고지 덩어리가 참조 파일의 줄과 바이트째 같음.
2. x86·m68k 의 객체가 디버그 기록을 빼고 지금과 같음. `.s` 셋의 `__text` 가 원본의 76 바이트씩과 같음. m68k 커널 = 원본.
3. 07·PROVENANCE·MODIFICATIONS 는 그대로. 초안은 커밋하지 않음(기록과 도구만).

### 1104.4 codex 교차검토(초안 전, gpt-6.2-sol·medium, 읽기 전용, 물음 2)와 제 확인
내가 틀렸던 것(먼저): SPARC `in_cksum.c` 를 파생 사본으로 적었으나 SPARC 바이트에서 따로 쓴 글임. SPARC `conf.c` 는 빠뜨렸음.

| codex 주장 | 제가 연 곳 | 판정 |
|---|---|---|
| Darwin `kdp_udp.c` 75 줄의 SCCS 주석(SMI·UCB)도 고지와 함께 남길 것 | 그 줄 | 채택 |
| `ufs_byte_order.c` 는 UFS 파일의 고지만; Libc `hash.c` 는 우연한 닮음 | §1100 의 함수 짝(`swap_header`) | 채택 |
| `conf.c` 는 Darwin 의 i386 `conf.c` 25–37 을 쓸 것(§1100 의 측정은 ppc 를 꼽음) | 그 줄들, 07 머리가 i386 파일을 적음 | 채택 |
| SPARC `conf.c` 는 x86 표에서 왔으므로 같은 고지가 필요; SPARC `in_cksum.c`·`machine_clock.c` 는 아님 | SPARC `conf.c` 머리, PROVENANCE 의 `in_cksum.c` 행 | 채택 |
| 07 에 넣을 때 `check_derived` 때문에 본 파일과 사본을 함께 고쳐야 하고, `stage_sparc.py` 의 못박은 SHA 와 앞 관문은 되돌린 나무(§1020 선례)가 필요 | 반영 계획에서 다시 확인할 일 | ⏭️ 이번에는 넣지 않음, 반영 계획의 일로 적음 |

### 1104.5 결과(2026-12-23) — 07 은 그대로
- 고지 초안 20(본 파일 16, 사본 4; `scratch/p1104/new/`): 주석 밖의 낱말이 모두 지금과 같고, 고지는 참조 파일의 줄 그대로임. 설명 주석은 어느 함수가 어느 파일을 따르는지로 바꿈.
- `ashldi3.s`·`lshldi3.s`·`lshrdi3.s` 초안: 원본 바이트에서 만듦. `__text` 가 원본 76 바이트씩과 같음.
- 실기 컴파일: x86 15, m68k 10, SPARC 7 객체가 모두 지금 객체와 절·재배치·기호가 같음(디버그 기록만 다름). 초안으로 링크한 m68k 커널 = 원본(`m7p1104-m68k-ln`). 기록 `09_validation/reconstruction/m9-notices-draft-1104-20261223.json`(5c9bd9cc…), 검증 `verify1104.py`.
- **사용자가 정할 것**: ① Darwin 을 따르는 16 파일(과 사본 4)에 고지를 넣고 출처를 고칠지(§1020 과 같은 길; P 넷은 빼는 길도 있음) ② m68k 시프트 셋을 `.s` 로 바꿀지(D247·D358 과 같은 길; D145 를 대신함). 정하시면 별도 계획에서 07·PROVENANCE·MODIFICATIONS 와 앞 관문을 고치고, 세 커널을 모두 다시 링크해 확인함.
- 한계: x86 과 SPARC 은 링크하지 않음. 공개된 git 이력에는 고지 없는 글이 남아 있음.
