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

## 보관된 세부 계획 색인 (§11–789, §791–1021)

§11–244 는 절 번호·내용을 바꾸지 않고 `02_plan/plans/` 의 보관 파일 세 개로 옮겼다(2026-10-03, 사용자 결정 D026). §245–320 도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-245-320.md` 로 옮겼다(2026-10-05, 사용자 지시 “완료된 작업은 완료 문서로 분리”). 기존 인용 "RECONSTRUCTION_PLAN.md N"(N = 11–244)은 아래 색인의 보관 파일에서 같은 번호 절을 찾는다. §321–373 도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-321-373.md` 로 옮겼다(2026-10-07, 사용자 지시 “완료된 작업은 완료 문서로 분리해도 됩니다”; 이 묶음 안의 진단 메모 §341·365·369·371 도 함께 옮김 — 이어지는 진단은 §374). §374 부터는 이 파일 끝에 이어 쓴다. 옮김 검증: 보관 파일 본문을 이어 붙이면 원래 줄과 같음(Python, 아래 숫자). §374–408(x86 마무리, L2·L3)과 §409–436(m68k M0–M3)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-374-408.md`·`plans/RECONSTRUCTION_PLAN-409-436.md` 로 옮겼습니다(2026-10-09, 사용자 지시 “완료된 작업은 알맞게 정리”). 이 옮김의 검증(Python): 두 보관 파일의 본문 1162·1736 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 63 줄을 더한 것과 같습니다. §437 부터는 이 파일 끝에 이어 씁니다. §437–447·§449–457(m68k M3 끝·M5)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-437-457.md` 로 옮겼습니다(2026-10-15, 사용자 지시 “완료된 내용은 정리”). §448 은 멈춘 절(사용자 결정 대기)이라 본문에 남겼습니다. 이 옮김의 검증(Python): 보관 파일 본문 1348 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 21 줄을 더한 것과 같습니다(색인 제목·머리 문단 두 줄 고침 포함). §458 부터는 이 파일 끝에 이어 씁니다. §448·§458–469(m68k M5 의 `ns_timer`·`in_pcb`…`nfs`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-448-469.md` 로 옮겼습니다(2026-10-16, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 에서 완료된 내용은 정리합니다”). §448 은 §468·§469 로 끝나 함께 옮겼습니다. 이 옮김의 검증 숫자는 아래 python 검사로 냈습니다(보관 본문 1343 줄). §470 부터는 이 파일 끝에 이어 썼습니다. §470–482(m68k M5 의 남은 객체 조사와 `kern_exit`…`miniMon`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-470-482.md` 로 옮겼습니다(2026-10-23, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 이 옮김의 검증(python): 보관 본문 1707 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 13 줄과 "현재 상태와 다음 일" 절을 더한 것과 같습니다(색인 제목·머리 문단 고침 포함). §483 부터는 이 파일 끝에 이어 썼습니다. §483–494(m68k M5 마무리)와 §495–508(m68k M4 시작)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-483-494.md`·`plans/RECONSTRUCTION_PLAN-495-508.md` 로 옮겼습니다(2026-10-24, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 이 옮김의 검증(python): 두 보관 본문이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 26 줄을 더하고 "현재 상태와 다음 일" 절의 M4 항목을 새로 쓴 것과 같습니다(색인 제목·머리 문단 고침 포함). §509 부터는 이 파일 끝에 이어 씁니다. §509–523(m68k M4: `mem`·`libc.s`·`monitor.s`·`machargs`·`in_cksum`·`in_bootp`)과 §525–538(`autoconf`·`kern_machdep`·`kdp_machdep`·`clock`·`nextdbgasm`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-509-523.md`·`plans/RECONSTRUCTION_PLAN-525-538.md` 로 옮겼습니다(2026-10-26, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). §524(`np.c`)는 1997 `nextdev/dma.h` 배치에 대한 사용자 결정을 기다리는 멈춘 절이라 본문에 남겼습니다(§448 과 같은 처리). 이 옮김의 검증(python): 두 보관 본문 1069·604 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 29 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §539 부터는 이 파일 끝에 이어 씁니다. §524(`np.c` — §543–549 에서 끝남)·§539–549(`machine_clock`·1997 `dma.h`·`dma.c`·`np.c`)와 §550–566(사운드 `snd_rcv`…`snd_dspqueue`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-524-549.md`·`plans/RECONSTRUCTION_PLAN-550-566.md` 로 옮겼습니다(2026-10-30, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 진행 중인 §567–569(`fd_subr.c`)는 본문에 남겼습니다. 이 옮김의 검증(python): 두 보관 본문 509·686 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 29 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §567 부터는 이 파일 끝에 이어 썼습니다. §567–579(floppy `fd_subr`·`fd_io`·`fd_driver`·`fd_cmds`)·§580–600(`next/machdep.c` 와 전체 `mon/global.h`)·§601–614(행 300–302·263·314·313 의 작은 단위들)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-567-579.md`·`plans/RECONSTRUCTION_PLAN-580-600.md`·`plans/RECONSTRUCTION_PLAN-601-614.md` 로 옮겼습니다(2026-10-30, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”). 진행 중인 §615–616(`pagemove` 와 함수 표 나눔)은 본문에 남겼습니다. 이 옮김의 검증(python): 세 보관 본문 457·615·789 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 1861 줄을 빼고 색인 48 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §617 부터는 이 파일 끝에 이어 씁니다. §615–622(`pagemove`·함수 표 나눔·`trap.c` 첫 진단·1997 `struct pcb`)·§623–636(`pcb.c`·`trap.c`)·§637–642(64 비트 보조 함수·`kernel_pmon.c`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-615-622.md`·`plans/RECONSTRUCTION_PLAN-623-636.md`·`plans/RECONSTRUCTION_PLAN-637-642.md` 로 옮겼습니다(2026-10-31, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”). 진행 중인 절은 없습니다. 이 옮김의 검증(python): 세 보관 본문 456·529·289 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §615 앞의 빈 줄과 그 뒤 1276 줄을 빼고 색인 28 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜와 다음 후보 줄 날짜를 고친 것과 같습니다. §643 부터는 이 파일 끝에 이어 씁니다. §643–655(`snd_stream`·`snd_unix`·`st`·1997 `scsi_ctrl`·`sg`)·§656–674(`sf_access`·`sd`·`scsi`·`sc`·`zscom`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-643-655.md`·`plans/RECONSTRUCTION_PLAN-656-674.md` 로 옮겼습니다(2026-11-01, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”; §664·§671 은 절 제목이 없어 색인에 없고, §663·§670 안의 결과 절로 함께 옮겨짐). 진행 중인 절은 없습니다. 이 옮김의 검증(python): 두 보관 본문 616·744 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §643 앞의 빈 줄과 그 뒤 1361 줄을 빼고 색인 30 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜·다음 후보 줄·SPARC 줄을 고친 것과 같습니다. §675–689(m68k M4 의 `if_bus`·`km`·`od`·`pmap`·`ev`)와 §723–729(`ev_ioctl`·`if_en`·`ev_kbd`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-675-689.md`·`plans/RECONSTRUCTION_PLAN-723-729.md` 로 옮겼습니다(2026-11-03, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”; §680·§684 는 절 제목이 없어 색인에 없고, §679·§683 안의 결과 절로 함께 옮겨짐). §690–722(다른 세션의 `ev_mouse` 단위 진단)는 그 단위가 아직 받아들여지지 않아 본문에 남겼고, 이어지는 이 세션의 §730–733 도 본문에 있습니다(§448·§524·§567 과 같은 처리; §723–729 는 그 사이에 끼어 있어 따로 옮김). 이 옮김의 검증(python): 두 보관 본문 1223·763 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §675 앞의 빈 줄과 그 뒤 1223 줄, §723 앞의 빈 줄과 그 뒤 763 줄을 빼고 색인 20 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜와 받아들인 객체·다음 후보·이벤트 단위 줄을 고친 것과 같습니다. §734 부터는 이 파일 끝에 이어 씁니다. §690–789(이미 따로 보관한 §723–729 제외)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-690-722.md`·`plans/RECONSTRUCTION_PLAN-730-739.md`·`plans/RECONSTRUCTION_PLAN-740-754.md`·`plans/RECONSTRUCTION_PLAN-755-771.md`·`plans/RECONSTRUCTION_PLAN-772-777.md`·`plans/RECONSTRUCTION_PLAN-778-789.md` 로 옮겼습니다(2026-11-09, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §690–722 는 그 단위를 §736 에서 받아들였으므로 함께 옮겼습니다. §759·§780 은 절 제목이 없어 색인에 없고, §758·§779 안의 결과로 함께 옮겨졌습니다. 이 옮김의 검증(python): 여섯 보관 본문의 줄을 이어 붙이면 §690 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 8 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §690 앞의 빈 줄과 그 뒤 줄을 빼고 색인 줄을 더하고 색인 제목·이 문단을 고친 것과 같습니다. §790 부터는 이 파일 끝에 이어 씁니다. §791–908(SPARC M0·M2·M3·M5)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-791-795.md`·`plans/RECONSTRUCTION_PLAN-796-808.md`·`plans/RECONSTRUCTION_PLAN-809-817.md`·`plans/RECONSTRUCTION_PLAN-818-841.md`·`plans/RECONSTRUCTION_PLAN-842-865.md`·`plans/RECONSTRUCTION_PLAN-866-889.md`·`plans/RECONSTRUCTION_PLAN-890-908.md` 로 옮겼습니다(2026-11-16, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 일곱 보관 본문의 줄을 이어 붙이면 §791 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 6 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §791 앞의 빈 줄과 그 뒤 줄을 빼고 색인 118 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 다음 후보 줄을 고친 것과 같습니다. §909 부터는 이 파일 끝에 이어 씁니다. §909–924(SPARC M5 다섯째 묶음: `disk_label`·`if_vtrip`·`tty` 의 탐침과 반영(D228–D230), `kern_prot` 넷째–여섯째 탐침(D231 보류), 남은 범위 조사, M5 잔여 `kalloc`·`ns_timer` 의 탐침과 반영(D232·D233), `kern_xxx` 탐침(D234))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-909-924.md` 로 옮겼습니다(2026-11-17, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 진행 중인 §925(D234 반영, 독립 검증 남음)와 §790(SPARC 총괄 계획)은 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 2030 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §909 앞의 빈 줄과 그 뒤 2030 줄을 빼고 색인 16 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §925 와 그 뒤 절은 이 파일 끝에 이어 씁니다. §925–935(SPARC M5 잔여 `kern_xxx`·`vm_unix`·`mach_process` 의 탐침과 반영(D234–D236), M4 범위 조사(D237·D238), 첫 M4 단위 libc 문자열 함수 여섯의 탐침과 반영(D239–D242))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-925-935.md` 로 옮겼습니다(2026-11-22, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 1113 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §925 앞의 빈 줄과 그 뒤 1113 줄을 빼고 색인 11 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §936–943(SPARC M4 의 앞 구간: 64 비트 도우미의 탐침과 `dihelp.c` 반영(D243–D251), 앞 구간 꼬리 `sparclib.s` 의 탐침과 반영(D252–D254), 트랩 표·시작·창 처리 `locore.s` 의 탐침과 반영(D255·D256))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-936-943.md` 로 옮겼습니다(2026-11-23, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 919 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §936 앞의 빈 줄과 그 뒤 919 줄을 빼고 색인 8 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §944–954(SPARC M4 의 가운데 구간: 범위 조사(§944, D257), 어셈블리 덩어리 `midasm.s` 의 탐침과 반영(§945·§946, D258·D259), 작은 키 C 일곱의 탐침(§947, D260; §949, D263)과 `checksum_16`·`ufs_machdep` 반영(§948, D261·D262), `kern_machdep`·`vm_machdep`·`mem`·`cons` 반영(§950, D264), `in_cksum` 의 RTL 덤프 진단·제자리 탐침·반영(§951–§953, D265–D267), 남은 단위 조사(§954, D268))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-944-954.md` 로 옮겼습니다(2026-11-27, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 786 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §944 앞의 빈 줄과 그 뒤 786 줄을 빼고 색인 11 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §955–972(SPARC M4 가운데 구간 M4-c 의 이어짐: 객체 통째 적격 다섯의 07 글 그대로 탐침(§955, D269; 지지 안 됨), 작은 넷 `next_table`·`next_exception`·`APM`·`miniMonMachdep` 의 바이트 탐침과 반영(§956·§957, D270·D271), `unix_startup` 의 탐침과 반영(§958·§959, D272·D273), 어셈블리 조각 `EventShmemLock.s`·`zsasm.s` 의 탐침과 반영(§960·§961, D274·D275), 남은 M4-c 다시 살핌(§962, D276), `kern_softint` 묶음의 탐침과 `kern_softint.c`·`machdep.c` 반영(§963·§964, D277–D279), `in_cksum` 구간(행 sparc-283)의 탐침과 `intr_iom.c` 반영(§965·§966, D280–D283), zs 묶음의 단위·경계 사실과 E `espdma` 탐침·반영(§967·§968, D284–D286), ZC 의 자료 경계·바이트 탐침(§969, D287), `_zslevel6intr` RTL 진단(§970, D288), `register short v` 단위 경로 탐침(§971, D289), `zs_common.c` 반영(§972, D290))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-955-972.md` 로 옮겼습니다(2026-12-04, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 1390 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §955 앞의 빈 줄과 그 뒤 1390 줄을 빼고 색인 18 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §973–982(SPARC M4 가운데 구간 M4-c 의 이어짐: zs 묶음 ZA 의 바이트 탐침과 `zs_async.c` 반영(§973·§974, D293–D295), `scsi_control.c` 묶음의 나눔 조사(§975, D296), T·C 바이트 탐침과 `scsi_transport.c`·`scsi_control.c` 반영(§976·§977, D297–D299), SC 바이트 탐침(RTL 진단으로 뒤집은 if/else)과 S1 꼴 `scsi_config.c` 반영(§978·§979, D300–D303), R 바이트 탐침과 R1 꼴 `scsi_resource.c` 반영(§980·§981, D304·D305), S 바이트 탐침과 RTL 진단(함수 11/13 맞음, `_scsi_mname` 이 남아 D311 로 멈춤; §982, D306–D311))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-973-982.md` 로 옮겼습니다(2026-12-06, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 1155 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §973 앞의 빈 줄과 그 뒤 1155 줄을 빼고 색인 10 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §983–990(SPARC M4 가운데 구간 M4-c 의 이어짐: ESP 나눔 조사와 바이트 탐침(p32 에서 닫음; §983·§984, D313–D319), 남은 M4 다시 셈(§985·§990, D320·D325), fb 조각의 탐침과 F4 네 파일 반영(§986·§987, D321·D322), sendsig 조각의 탐침과 `unix_signal.c` 반영(§988·§989, D323·D324))와 §991–1000(le 조각의 탐침과 `lebuffer.c`·`ledma.c` 반영(§991·§992, D326·D327), kdp 조각의 탐침과 `kdp_machdep.c` 반영(§993·§994, D329·D330), sparc-354 조각의 탐침과 `consconf.c`·`dma.c` 반영(§995·§996, D332·D333), 남은 M4 다시 셈(§997, D335), 마우스 조각에서 peek/poke 조각으로 바꿈(§998, D336·D337), peek/poke 조각의 탐침과 F4 네 파일 반영(§999·§1000, D337·D338))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-983-990.md`·`plans/RECONSTRUCTION_PLAN-991-1000.md` 로 옮겼습니다(2026-12-08, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 두 보관 본문 956·1231 줄의 줄을 이어 붙이면 §983 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 1 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §983 앞의 빈 줄과 그 뒤 줄을 빼고 색인 18 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §1001–1009(시계·복사 조각의 나눔 조사·탐침과 K2 꼴 `machine_clock.c`·`fault_copy.c` 반영(§1001–§1003, D339–D341), fillsysinfo·memerr·fpu 의 탐침과 FM_P 꼴 `fillsysinfo.c`·`fpu.c` 반영(§1004·§1005, D342·D343), 남은 M4 다시 셈(§1006, D344), pcb 의 탐침·RTL 진단과 `pcb.c` 반영(§1007–§1009, D345–D347))와 §1010–1021(trap/syscall 조각의 나눔 조사와 탐침(§1010·§1011, D348·D349), 남은 6 B 의 RTL 진단과 GCC 배정 모형(§1012–§1016, D350–D354), 세 단위 확인과 T1 꼴 `trap.c` 반영(§1017·§1018, D355·D356), SPARC `authored` 파일의 출처 재기와 고지·출처 고침, `dihelp.s`(§1019·§1020, D357·D358), 남은 M4 다시 셈과 조각 A 나눔 조사(§1021, D359))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-1001-1009.md`·`plans/RECONSTRUCTION_PLAN-1010-1021.md` 로 옮겼습니다(2026-12-18, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 두 보관 본문 947·1037 줄을 이어 붙이면 §1001 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 1 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §1001 앞의 빈 줄과 그 뒤 줄을 빼고 색인 21 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §1022 부터는 이 파일 끝에 이어 씁니다.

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

## 현재 상태와 다음 일 (2026-12-18)

- m68k 는 M7·M8 까지 끝났습니다. 지금의 07 로 한 번에 다시 만든 커널이 원본과 바이트 단위로 같고(§787, run `m7p787-cc1`·`m7p787-ln1`), QEMU 에서 Workspace 까지 부팅합니다(§788). 아래 2026-11-03 항목의 m68k 수치(M5 206/208, 코드 차이가 남은 객체 2 개, M4 67 개)는 그 시점의 기록이며, 지금은 M5 코드 검증 208/208, M4 76 개입니다.
- SPARC 는 §790 총괄 계획에 따라 M0·M2·M3 를 마치고, M5 는 보류 둘만 남기고 M4 를 진행 중입니다(§791–1021 은 보관). M5 221 단위 집계는 OBJECT_MATCH 189 + CODE+BSS_INFERRED 28 + L1_RESOLVED_MATCH 2, 남은 2(`kern_prot`(D231 보류)·`ip_output`(보류))이고, M5 잔여 다섯 단위(§919)는 모두 받아들였습니다(`kalloc`·`ns_timer` 는 CODE+BSS_INFERRED §921·§923, `kern_xxx`·`vm_unix`·`mach_process` 는 OBJECT_MATCH §925·§928·§930). M4 는 §931 에서 범위를 정했고(M4 198,596 B, M6 219,116 B), 앞 구간 [0xf0002000, 0xf000885c) 의 원본 기호 82 를 모두 받아들였습니다(SPARC M4 장부 82, 모두 OBJECT_MATCH: libc 문자열 함수 6 §935(D239·D240·D242), 64 비트 도우미 14 `dihelp.c` §939(D251; §1020 에서 `dihelp.s` 로 바꿈, D358), 앞 구간 꼬리 30 `sparclib.s` §941(D254), 트랩 표·시작·창 처리 32 `locore.s` §943(D256)). 가운데 구간 M4-c(0xf0094288–0xf00c5f30, §944 에서 범위 조사)에서는 어셈블리 덩어리 224 `midasm.s` §946(D259)와 작은 키 C 일곱(`checksum_16`·`ufs_machdep` §948(D261·D262), `kern_machdep`·`vm_machdep`·`mem`·`cons` §950(D264), `in_cksum` §953(D267; §951 RTL 덤프 진단, §952 제자리 탐침))을 받아들여 SPARC M4 장부가 82 → 306 → 309 → 322 → 323 입니다(모두 OBJECT_MATCH). §954 조사에서 M4-c 의 키 있는 행 57(33,524 B)이 남았고, 객체 통째 탐침 적격 다섯(m68k `next_table`·`next_exception`·`APM`·`miniMonMachdep`, x86 `unix_startup`)을 찾았습니다. 이어 §955–972 에서 작은 넷 §957(D271)·`unix_startup` §959(D273)·`EventShmemLock.s`·`zsasm.s` §961(D275)·`kern_softint.c`·`machdep.c` §964(D278·D279; `machdep` 13 은 CODE+BSS_INFERRED)·`intr_iom.c` §966(D282·D283)·`espdma.c` §968(D286)·`zs_common.c` §972(D290; §970 RTL 진단으로 `register short v`)를 받아들여 SPARC M4 장부가 323 → 341 → 343 → 351 → 366 → 380 → 383 → 392(OBJECT_MATCH 379 + CODE+BSS_INFERRED 13)입니다. 이어 §973–982 에서 ZA `zs_async.c` §974(D294)·C·T `scsi_control.c`·`scsi_transport.c` §977(D298; §975 나눔 조사)·SC 의 S1 꼴 `scsi_config.c` §979(D302·D303; §978 RTL 진단으로 뒤집은 if/else)·R1 꼴 `scsi_resource.c` §981(D305; 12 이름 모두 CODE+BSS_INFERRED)를 받아들여 SPARC M4 장부가 392 → 413 → 418 → 422 → 434(OBJECT_MATCH 409 + CODE+BSS_INFERRED 25)입니다. §982 S(`scsi_control.c` 묶음 넷째 단위) 탐침은 함수 11/13 까지 맞추고 `_scsi_mname` 이 남아 D311 로 멈췄고, 이어진 §983–§984 의 ESP 나눔 조사와 바이트 탐침도 p32(MATCH 57/58, `_esp_reconnect` 의 레지스터 배정이 남음)에서 닫았습니다(D319; 07·장부 불변). 이어 §985–1000 에서 fb 네 파일 `fbutil.c`·`cg14.c`·`sx.c`·`s24.c` §987(D322)·`unix_signal.c` §989(D324)·le 두 파일 `lebuffer.c`·`ledma.c` §992(D327)·`kdp_machdep.c` §994(D330; Darwin 0.1 ppc 고지, 14 이름 CODE+BSS_INFERRED)·`consconf.c`·`dma.c` §996(D333)·peek/poke 네 파일 `peekpoke.c`·`memlist.c`·`devpath.c`·`obio.c` §1000(D338; `peekpoke`·`memlist` 의 8 이름 CODE+BSS_INFERRED)를 받아들여 SPARC M4 장부가 434 → 442 → 444 → 449 → 463 → 472 → 491(OBJECT_MATCH 444 + CODE+BSS_INFERRED 47)입니다. §997 다시 셈에서 남은 M4 는 582 항목·134,336 B(§1000 받아들임 전)였고, 마우스 조각(sparc-394)은 ObjC `bsd/dev/sparc/SUNMouse.m` 과 한 컴파일 단위라 peek/poke 조각으로 바꾸었습니다(§998, D337). 이어 §1001–1021 에서 시계·복사 `machine_clock.c`·`fault_copy.c` §1003(D341; `machine_clock` 14 이름 CODE+BSS_INFERRED)·`fillsysinfo.c`·`fpu.c` §1005(D343)·`pcb.c` §1009(D347; §1008 RTL 진단으로 volatile 읽기)·`trap.c` §1018(D356; §1012–§1016 의 배정 모형으로 남은 6 B 를 풂)를 받아들여 SPARC M4 장부가 491 → 514 → 528 → 552 → 570(OBJECT_MATCH 509 + CODE+BSS_INFERRED 61)입니다. §1019–§1020 에서 참조 글을 따른 파일 23 개에 원래 고지를 넣고 `dihelp.c` 를 `dihelp.s` 로 바꾸었습니다(D357·D358; 코드 불변). §1021 다시 셈에서 남은 M4 는 473 항목·110,792 B 이고, 다음 후보는 조각 A [0xf009a0b0, 0xf009b9d8) 6,440 B 입니다(D359). §1008 까지는 커밋·푸시했고, §1009–§1021 과 이 보관은 2026-12-18 에 커밋했습니다. 다음 단위는 사용자 결정 대기이며, M9(L4 회귀 시험)는 보류입니다(D181).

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

## 1022. M4-SPARC-90 — D360: 조각 A [0xf009a0b0, 0xf009b9d8) 6,440 B 의 바이트 탐침(코딩 전 계획, 2026-12-18; 07 불변, 실기 컴파일만)

### 1022.1 사실(python; `scratch/p1022/dis1022.py` → `_dis.out`, `data1022.py` → `_data.out`, `facts1022.py`, `gen1022.py` → `_gen.out`, `calc1022.py` → `_calc.out`)
- **제 잘못**: §1021 은 M 의 `__bss` 를 [0xf013153c, 0xf013155c) 32 B 로 적었습니다. 0xf009a388 이 0xf013149c 부터 16 B 짜리 열 칸을 잇는 것을 빠뜨렸습니다(+408·+444 의 주소 계산). 맞는 값은 **[0xf013149c, 0xf013155c) 192 B** = 열 칸 160 + 묶음 20 + 낱말 셋 12 입니다. 앞의 0xf0131498 은 `_callout_*`, 뒤의 0xf013155c 는 `_sparc_init` 이 씁니다. 이 구간의 이름 있는 기호는 없으므로 파일 안 static 입니다.
- 텍스트 다섯 단위: I 20, M 1,472, O 880, S 1,520, V 2,548 B. 이름 없는 셋(0xf009a388·0xf009a4d4·0xf009a5bc)은 M 의 static 함수입니다.
- `__data`(단위 시작에서의 자리): M 은 글 여섯(끝 196/200), O 는 포인터 38 + 글 + `_module_info` 네 포인터 + `_module_info_size`(704, 남는 틈 없음), S 는 `_swift_kdnc`·`_swift_kdnx`·이름 없는 낱말·`_swift` + 글(끝 362/368), V 는 여섯 이름 + 이름 없는 낱말 둘 + 글 + `_mod_err_type` 여덟 포인터와 그 글(끝 1,026/1,032). 포인터 낱말은 O 42, V 8 뿐입니다.
- 텍스트 안 switch 표: 세 `*_print_sfsr` 의 +56 에 각 29 낱말, 모두 87.
- **바이트로 가를 수 있는 나눔 둘**(맞춤): M 의 글 끝 뒤 4 맞춤 자리는 0xf011729c 인데 `_v_mmu_getcr` 은 0xf01172a0 에, S 의 글 끝 뒤는 0xf01176cc 인데 `_viking` 은 0xf01176d0 에 있습니다. 한 파일이면 4 B 앞에 놓일 것이므로 M+O, S+V 는 맞지 않을 것으로 **예측**합니다. I+M 과 O+S 는 틈이 없어 둘 다 맞을 것으로 예측합니다(바이트로 못 가름).
- 참조 글: `_swab` 의 Darwin `Libc/string.subproj/swab.c` 는 짜임이 다릅니다(8 개씩 펼침). 원본은 `(n + 1) >> 1` 번 도는 짧은 고리라 바이트에서 씁니다. `_ipltospl` 은 07 i386 `intr.c` 에 같은 이름이 있으나 식이 다릅니다. SCCS 글이 가리키는 Sun 글은 보지 않습니다(D237).
- `_mb_mapfree` 의 고리 앞에 쓰이지 않는 `sethi %hi(0xf0119000),%l0` 하나가 남아 있습니다. 같은 일을 하는 두 갈래가 컴파일 뒤쪽에서 합쳐지며 조건의 읽기만 지워진 자취로 보지만 확인한 것은 아닙니다. 이 글의 꼴은 시도로 정합니다.
- `_swift_vac_init`·`_vik_module_wkaround`·`_mb_mapalloc` 은 낱말 하나를 [%fp-12] 에도 저장합니다(메모리에 놓인 공용체로 보고 시도).

### 1022.2 방법
1. 새 도구 `10_tools/reconstruction/m4_sparc_fam.py`: §1011 `m4_sparc_trm.py`(switch 표·자료 관문)에 §999 `m4_sparc_ppm.py` 의 `__bss` 관문과 "text and data supported, bss unverified" 판정을 더합니다. 바탕 스테이지 `m3p1020-stage`(932 파일, 3e1e7d3d, 기록 `notices-1020` 에 고정). 앞 도구는 고치지 않습니다.
2. 후보: 공통 머리 하나(형과 extern 선언만)와 몸 다섯 I·M·O·S·V. 단위 아홉을 이어 붙여 만듭니다: 다섯 몸 하나씩, I+M, M+O, O+S, S+V. 파일 자리는 `src/machdep/sparc/`, 이름은 가칭(`ipltospl`, `mb_machdep`(SCCS 글의 이름), `module_srmmu`, `swift`, `vik`, 합친 꼴 넷).
3. 실기 run `m4p1022-sparc-pNN`(단위마다 -M 과 컴파일, 18 명령), 앞뒤 도구 지문(기준 `m3p1018/tools-post.txt`), 최대 20 번.
4. 판정(단위마다): 절은 그 단위의 것만; 텍스트 정의의 자리와 안팎; 자료 정의의 자리·이름·안팎; 이름 없는 static 자료는 정한 자리에서 이름은 안 봄; 자료 재배치는 정한 포인터 낱말에만; 글 시작 자리; switch 표 낱말마다 재배치 하나; `__bss` 크기 192 와 static 다섯; 공통 기호는 원본에 이름이 있는 것만(자료를 정의할 자리가 조각 밖인 이름은 extern 으로만 선언); 바깥 재배치가 파일 안 기호를 가리키지 않음; 맞춤; 자료 길이; `-M` 과 컴파일 stderr 빈 것; l1_sparc(텍스트·자료·bss 자리 고정). M 이 든 단위는 `__bss` 내용이 0 이라 비교할 수 없으므로 "text and data supported, bss unverified" 가 최선입니다.
5. 꼴: F5(다섯), IM(I+M, O, S, V), MO(I, M+O, S, V), OS(I, M, O+S, V), SV(I, M, O, S+V). 각 꼴은 그 단위가 모두 지지될 때 지지입니다. F5 지지가 목표이고, 예측은 IM·OS 지지, MO·SV 불지지입니다. 예측이 틀리면 그대로 적습니다. 두 꼴이 다 맞으면 나눔은 사용자 선택으로 남깁니다.
6. 시험 `test_m4_sparc_fam.py`, 독립 검증 `scratch/p1022/verify1022.py`(프로젝트 도구 없이 원본·객체를 해독해 텍스트·자료·재배치 대상·bss 참조를 다시 비교), 앞 검증기는 `verify1021_archived.py`(예측 BAD: D359 마지막, 10_tools 상태 등; 돌리기 전에 적음).

### 1022.3 하지 않는 것
07 변경, 받아들임, 커밋, 링크, 부팅은 하지 않습니다. `_swab` 만 따로 선 꼴, `_module_info` 만의 자료 객체, 셋 이상 합친 꼴은 보지 않고 열린 것으로 남깁니다.

### 1022.4 codex 교차검토 판정(2026-12-18, 코딩 전; gpt-6.2-sol·medium, 읽기 전용; 원본 바이트로 다시 확인, `scratch/p1022/check1022codex.py` → `_check1022codex.out`)
| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 1. `__bss` 192 B 가 맞고 다른 `__bss` 는 없음; `__common` 의 이름 일곱(`_mbutlmap`·`_dvmamap`·`_bigsbusmap`·`_vac_mode`·`_kernel_pmap`·`_etext`·`_active_threads`)을 읽거나 씀 | `%hi/%lo` 짝을 모두 풀어 구간별로 모음. 다른 값은 비교 상수의 가짜 | ✅ extern 으로만 선언 |
| 2. 자료 자리·포인터 수·끝, switch 표 셋이 맞음 | `jmpl` 을 모두 나눔: 부름 셋, 표 점프 셋, 나머지는 복귀; 표 낱말 29×3 = 87 | ✅ |
| 3. 맞춤 셈은 맞고 결론은 글 차례 조건이 붙음 | `_calc.out` | ✅ 예측으로만 둠 |
| 4. 죽은 `sethi` 는 `_vac`·`_cache`·`_iom` 을 가리지 못함; 두 갈래가 같은 부름인 꼴을 제안 | 0xf009a2dc 뒤 `%l0` 은 쓰이지 않고 0xf009a334 에서 다시 쓰임 | ✅ 시도로 정함 |
| 5. `ldub [%fp-12]` 는 첫 바이트; volatile 바이트 공용체를 제안 | `_dis.out` 의 두 짝 | ⚖️ 첫 바이트는 맞음. volatile 은 시도 뒤에만 정함(비트 자리 공용체를 먼저 봄) |
| 6a. 공통 기호 허용 목록이 잘못된 임시 정의를 받아 줌 | `m4_sparc_trm.py` 의 `others_ok` 를 읽음 | ✅ 공통 기호는 0 개여야 함 |
| 6b. 이름 없는 자료 낱말과 `__bss` 다섯의 자리를 관문에 넣을 것 | `m4_sparc_ppm.py` 의 `bss_ok` 는 이름과 범위만 봄 | ✅ 자료 0x8(S)·0x18·0x1c(V)·0(M 의 SCCS), `__bss` 0·0xa0·0xb4·0xb8·0xbc 를 정확히 |
| 6c. 표 낱말에 겹치는 다른 종류 재배치를 볼 것 | `jt_check` 는 VANILLA 만 셈 | ✅ 더함 |
| 6d. 원본 사전 확인·명령 상태·앞 검증기 예측을 명시할 것 | 도구의 `original_ok`·`run_info`·`judge` 가 함 | ✅ 조각 A 의 값으로 다시 씀 |

### 1022.5 결과(2026-12-18; 기록 `09_validation/reconstruction/m4-sparc-fam-1022-20261218.json`, 실기 run `m4p1022-sparc-p01`–`p04`)
- **네 번째 글 p04 에서 조각 A 의 29 함수·6,440 B 가 원본과 같습니다.** I·O·S·V 는 지지(OBJECT_MATCH), M 은 "text and data supported, bss unverified" 입니다(`__bss` 192 B 는 0 으로 채워지는 자리라 내용을 비교할 수 없음. 텍스트 안의 bss 참조 46 개의 주소는 모두 맞음).
- 꼴: **F5·IM·OS 지지, MO·SV 불지지** — 1022.2 의 예측과 같습니다. M+O 는 `_v_mmu_getcr` 이, S+V 는 `_viking` 이 원래 자리보다 4 B 앞에 놓입니다. 이 글 차례에서의 결과입니다. `ipltospl` 이 `mb_machdep` 과 한 파일인지, `module` 과 `swift` 가 한 파일인지는 바이트로 가를 수 없습니다.
- 되풀이(단위 다섯의 맞은 함수 수): p01 10/29, p02 27/29, p03 28/29, p04 29/29. 바꾼 것:
| 자리 | 맞은 꼴 |
|---|---|
| `_mb_mapalloc`, `_swift_vac_init`, `_vik_module_wkaround` 의 [%fp-12] | 공용체가 아니라 보통 지역 변수의 주소로 읽기(`*(int *)&a`, 비트 자리 구조체 포인터) |
| `_swift_vac_init` 의 명령 차례 | 표 항목을 낱말이 아니라 구조체 포인터로 읽고 씀(`pte->pte_int`) |
| `_vik_module_identify` | 첫 조건이면 `r = 1`, 아니면 `else` 안에서 `r = 0` 뒤에 두 번째 조건이 맞을 때 `r = 1`(§1023.5 에서 정정; 처음에는 "`r = 0` 을 먼저 두고" 로 잘못 적음) |
| `_vik_vac_init` 의 끝 | `(vik_rev_level == 3 && enable_sm_wa) \|\| require_sm_wa`. 바이트를 읽을 때 제가 괄호를 잘못 묶었습니다 |
| `_module_setup`, `_get_vik_rev_level`, `_mbq_store`, 대입 사슬 둘 | 문장 차례 |
| `_mb_mapfree` 의 죽은 `sethi` | `if (vac) X; else X;` 로 p01 부터 나옴. 변수가 `_vac` 인지는 바이트가 말하지 않음(`_cache`·`_iom` 도 같은 `%hi`) |
- **관문을 결과를 본 뒤 고쳤습니다.** 1022.4 6a 는 공통 기호를 0 개로 정했는데, 쓰는 머리 파일(`sys/buf.h` 등)이 임시 정의 열한 개를 만듭니다. 이 열한 이름만 허용하도록 바꾸었습니다(`HEADER_COMMONS`). 이미 받아들인 `intr_iom.c` 의 객체에도 같은 이름이 들어 있습니다. 검증기는 어느 재배치도 이 기호들을 쓰지 않음을 확인합니다. p01 은 새 관문으로 다시 비교했고 처음 비교도 기록에 남겼습니다.
- 출처 재기(§1019 의 도구, 참조 파일 6,001 개): 24 토큰 이상 같은 이음 0. 40 토큰 이상의 함수는 모두 "고쳐 쓴 글" 하위 5 % 점보다 낮습니다. 40 토큰 미만의 셋(매크로를 함수로 잘못 읽은 것 하나, `_mbq_run`, `_vik_mmu_log_module_err`)은 그 점보다 높지만 무관한 짧은 함수의 95 % 점 0.725 아래입니다. 참조 글을 따른 흔적은 없습니다.
- 확인: 시험 `test_m4_sparc_fam.py` 10 개 통과, p04 비교 세 번 같은 해시, 독립 검증 `verify1022.py` 44/44, 앞 검증기 `verify1021_archived.py` 33/35(돌리기 전에 적은 BAD 둘과 같음: D359 마지막, HEAD).
- `verify1022.py` 의 첫 초안은 유사도 검사를 모든 함수에 걸어 BAD 였습니다. 짧은 함수에는 맞지 않는 기준이라 위의 두 점으로 바꾸었습니다(초안 `scratch/p1022/verify1022.draft`).
- 07 은 고치지 않았고 받아들인 것도 없습니다. 다음 후보는 07 반영(§1023)이며, 파일 나눔은 사용자 결정입니다.

## 1023. M4-SPARC-91 — D361: 조각 A(§1022 p04)를 SPARC 덮어쓰기 새 파일 다섯으로 07 에 반영(코딩 전 계획, 2026-12-18; 실기는 컴파일만; §1005·§1018 꼴)

### 1023.1 사실(python; `scratch/p1023/facts1023.py` → `_facts.out`)
- 파일(D361, 사용자 확정 F5): `src/machdep/sparc/` 의 `ipltospl.c`(1 함수)·`mb_machdep.c`(7)·`module.c`(6)·`swift.c`(6)·`vik.c`(9). `mb_machdep.c` 만 원본의 SCCS 글에서 온 이름이고 넷은 가칭입니다. 07 의 세 자리(본·common·sparc)에 같은 파일이 없습니다. 이 나눔은 사용자 선택이고 바이트가 정한 것이 아닙니다(IM·OS 도 맞음).
- 바탕: `m3p1020-cc2`(558 RUN·280 EXPECT, 마지막 `V1020__S4_048__trap.o`, cmd 90133b75), `m3p1020-stage`(932·replaced 73·added 50, 3e1e7d3d), 관문 89, `SPARC_C` 90, `stage_sparc.py` bd034bcb, PROVENANCE 1,387·MODIFICATIONS 946 줄.
- 새 외부 정의 76 개는 바탕 280 객체의 정의와 겹치지 않습니다.
- `__bss`(p04 `mb_machdep` 객체): `zerofill_sparc.analyse` 후보 [0xf013149c, 0xf013155c), 참조 46, 문제 0, 일곱 검사 참, 음성 검사 잡힘, 앞선 후보 36 과 겹침 없음, 결론 reference-inferred. 바로 앞은 `machdep` 의 [0xf0131498, 0xf013149c). 바탕의 `__bss` 있는 객체 36 = 앞선 후보 36.
- 참조 글: §1022.5 의 출처 재기에서 이어진 글이 없었으므로 다섯 모두 `authored` 로 적고 참조 고지는 넣지 않습니다.

### 1023.2 방법
1. **n01 글**(`scratch/p1023/make_n01.py`): p04 의 공통 머리를 파일마다 쓰는 선언만 남겨 나눕니다. 몸(`*.body`)의 코드 토큰은 p04 와 같아야 합니다. 머리 주석에 텍스트·자료 구간, D024·D237, 이름이 가칭임, 나눔이 사용자 선택임을 적습니다. 고치는 데 세 번(n01–n03)까지만 씁니다.
2. **글 탐침**: 새 도구 `m4_sparc_faadopt.py` 의 `probe-*`. 스테이지 `m4p1023-nNN-stage`(m3p1020-stage + 다섯), run `m4p1023-sparc-nNN`(RUN 10·EXPECT 5). 판정은 `m4_sparc_fam.py` 의 관문·자료 검사·`judge` 그대로. 조건: I·O·S·V `supported`(OBJECT_MATCH), M "text and data supported, bss unverified", stderr 빔, 상태 0. p04 와는 섹션 바이트·재배치(이름으로)·공통 기호 밖의 기호가 같아야 합니다. 쓰지 않는 머리 파일을 빼므로 공통 기호는 줄 수 있고(늘면 안 됨), 텍스트가 쓰지 않아야 합니다.
3. **07 기록**(`scratch/p1023/write1023.py`, 단정 → 보존본 → 쓰기): 새 파일 다섯(= 통과한 글, 644), PROVENANCE 다섯 행(`authored`), MODIFICATIONS 다섯 행, README 46 번 항목 끝 한 문장, 근거 노트 `06_reconstruction/evidence/sparc-mb_machdep_module.md`.
4. **`stage_sparc.py`**: `--plan 1023`(`SPARC_C` 다섯, `FA1023`, `STAGE_1020`, `precheck_1023`, 허용 계획). 관문에 `sparc1020` 을 더합니다. **되돌린 나무에는 §1020 의 글이 없으므로 `sparc1020` 은 되돌린 나무로 들어가기 전에 실제 나무에서 만듭니다.** 시험 `test_precheck_1023` 은 `test_stage_sparc.py` 에 더합니다(되돌린 나무에서도 통과해야 함).
5. **전체 재컴파일** `m3p1023-cc`: `m3p1020-cc2` 줄(접두만 바꿈) + 통과한 글의 열 줄(출력 이름만 바꿈; 열쇠 S4_049–S4_053), `m3p1023-stage` 에서.
6. **반영 비교**(`m4_sparc_faadopt.py compare`, 두 번 같음): 바탕 280 객체 파일째 같음·로그 같음·`__bss` 집합 36 + 새것 하나, 새 다섯은 글 탐침 객체와 코드 보기·로그가 같고 2 의 판정, M 의 `__bss` 분류 reference-inferred → CODE+BSS_INFERRED, 문서 행. 하나라도 거짓이면 받아들이지 않습니다.
7. **시험·회귀·검증**: 새 도구 시험, 회귀 115(되돌린 나무) + `m4_sparc_ntadopt.py compare`(실제 나무) = 116, 독립 검증 `scratch/p1023/verify1023.py`, 앞 검증기 `verify1022.py`(예측을 먼저 적음).

### 1023.3 예측
- 스테이지 937·replaced 73·added 55. 관문 90. RUN 568·EXPECT 285. M4 장부 570 → **596** = OBJECT_MATCH 531(+22) + CBI 65(+4); 이름 없는 셋은 주소로 따로 적습니다. PROVENANCE 1,392·MODIFICATIONS 951·`SPARC_C` 95.
- verify1022: BAD 는 "plan 1022 … D360 last" 와 git 경로·07 검사 둘(42/44).

### 1023.4 하지 않는 것
- 링크·부팅·커밋·푸시. 앞 도구·기록 변경(`stage_sparc.py` 와 그 시험에 새 계획을 더하는 것은 예외). p04 의 코드 변경. x86 전체 재빌드(따로 남은 일; 이번에는 x86 이 쓰는 파일을 고치지 않습니다).
- SunOS·Linux 글을 보는 일(D237·D055).

### 1023.5 codex 교차검토(코딩 전, 2026-12-18, 읽기 전용 27 항목)와 제 확인
확인 도구: `scratch/p1023/check1023codex.py` → `_check1023codex.out`, 그리고 적은 파일을 직접 열어 봄.

| codex 주장 | 제 확인 | 판정 |
|---|---|---|
| 9·10. 새 PROVENANCE·MODIFICATIONS 행이 되돌린 나무에 그대로 남으면 회귀 925 가 실패함 | `pre1020_tree.py` 의 복원을 지금 파일에 돌린 해시 = p1020·p1018 의 925 입력; 행 하나를 더하면 달라짐. `scratch/p1020/regress.py` 의 925 예외는 DECISIONS·README 차이만 허용 | ✅ 회귀는 1023 의 행·파일·README 문장까지 되돌린 나무에서 돌립니다(새 도우미는 `scratch/p1023/`, 앞 도구는 그대로) |
| 7·8. `sparc1020` 은 실제 나무에서 먼저; 새 계획의 두 갈래(`ts`·`pre`) 필요 | `stage_sparc.py` 의 `cmd_gates`(되돌린 나무로 들어가는 줄), `overlay_kind`, `cmd_stage` | ✅ 계획대로 |
| 11. `m4_sparc_ntadopt.py` 는 실제 나무에서 같은 결과가 나옴 | 비교 조건을 읽음: 행은 "plan 1020 (D358)" 표시만 보고 README 는 안 봄 | ✅ 실행 결과는 1023.6 에 적음 |
| 13. 새 stage 시험은 되돌린 나무에 다섯 파일이 없으면 못 돎 | `pre1020_tree.make` 는 다섯 파일을 그대로 복사함 | ⚖️ stage 시험은 1023 을 되돌리지 않은 나무에서 돌리므로 고정 사본은 쓰지 않음 |
| 14–19. 파일마다 남길 선언 목록 | p04 의 머리와 몸의 이름을 python 으로 대조, 스테이지의 `buf.h`·`thread.h`·`task.h`·`vm_map.h`·`pmap.h` 를 열어 봄 | ✅ 목록은 제 대조로 정하고, 맞는지는 실기 컴파일로 판정 |
| 16·20. `struct map` 의 둘째 칸은 `intr_iom.c` 에서 `char *m_name`; `fix_addr` 는 `trap.c` 에서 인자 하나인데 V 는 둘을 넘김 | `intr_iom.c` 의 구조체, `trap.c` 의 `fix_addr(rp)` | ✅ 바이트가 맞은 글이므로 코드는 그대로 두고 근거 노트에 적음 |
| 21. 공통 기호는 정확히 같은 기록이 빠지는 것만 허용할 것 | 다섯 객체의 공통 기호 11 개는 기록까지 서로 같고 재배치가 쓰지 않음 | ✅ 비교에 넣음(늘거나 크기가 바뀌면 거짓, 쓰이면 거짓) |
| 22. 머리 값·재배치(짝 포함)·BSS 크기까지 비교하고 거짓 사례를 시험할 것 | `m4_sparc_ckd.obj_view` 는 절·재배치·기호를 보나 파일 머리는 안 봄 | ✅ 머리 값을 더하고 바이트·재배치·BSS 크기·공통 기호를 바꾼 시험을 둠 |
| 23. `-M` 출력은 p04 와 다를 수 있음; 반영 run 과 글 탐침은 같아야 함 | 쓰는 머리 파일이 줄어듦 | ✅ |
| 24·25. `__bss` 분류 절차는 맞음; `no_known_overlap` 은 늘 참이므로 겹침은 `MM.overlaps` 로 볼 것 | `zerofill_sparc.py` 의 그 줄, `facts1023.py` 출력 | ✅ 겹침 목록이 빈 것을 따로 조건으로 둠 |
| 26. §1022.5 의 `_vik_module_identify` 설명이 p04 와 다름 | `V.body` 70–85 | ✅ **제 잘못**, 위 표를 고침 |
| 26. 출처 재기는 정해진 파일에 대한 것; MODIFICATIONS 에 원본 주소를 적을 것(D024) | D024 행 | ✅ |
| 27. 몸은 토큰이 아니라 바이트로 같게; n03 뒤에도 안 되면 멈춤 | — | ✅ 받아들임 |
| 1–6. 수와 예측(937·90·568·285·596·1,392·951·95·42/44) | `_facts.out` | ✅ 실행 뒤 다시 셈 |

### 1023.6 결과(2026-12-18): **받아들임**
- **글**: n01 한 번에 통과했습니다(`scratch/p1023/iter/n01/`). 머리를 나눈 다섯 파일이 §1022 p04 객체와 파일 머리 값·절·재배치·기호까지 같고, 쓰이지 않던 공통 기호만 줄었습니다(`mb_machdep` 1, `vik` 10, 나머지 셋 11).
- **07**: `sparc/src/machdep/sparc/` 에 `ipltospl.c`·`mb_machdep.c`·`module.c`·`swift.c`·`vik.c`. PROVENANCE 1,392·MODIFICATIONS 951 줄, README 46 번 항목 한 문장, 근거 노트 `06_reconstruction/evidence/sparc-mb_machdep_module.md`.
- **스테이지·관문**: 937·replaced 73·added 55, 관문 90 모두 참(`sparc1020` 은 실제 나무에서 확인).
- **전체 재컴파일** `m3p1023-cc`: RUN 568·EXPECT 285, 상태 모두 0. 앞 객체 280 과 로그 558 이 바이트까지 같고, 새 다섯은 글 탐침 객체와 파일째 같습니다.
- **`mb_machdep` 의 `__bss`**: 후보 [0xf013149c, 0xf013155c), 참조 46, 앞선 후보 36 과 겹침 없음, reference-inferred → CODE+BSS_INFERRED. 내용은 비교할 수 없습니다.
- **M4 장부 570 → 596** = OBJECT_MATCH 531 + CODE+BSS_INFERRED 65. 이름 없는 셋(0xf009a388·0xf009a4d4·0xf009a5bc)은 주소로 따로 적었습니다. 받아들인 뒤 남은 M4 는 444 항목·104,352 B(조각 13 과 `scsi_control` 묶음)입니다.
- **제 잘못**: 비교 도구의 첫 판이 §1022 기록 안에서 객체 해시를 바로 찾아 "기록 확인" 이 거짓으로 나왔습니다(객체 해시는 그 기록이 고정한 비교 출력 안에 있음). 두 단계로 확인하게 고쳤고 다른 조건은 바꾸지 않았습니다. 첫 출력은 `scratch/p1023/_fan-first-attempt.json` 에 남겼습니다.
- 기록: `m4-sparc-fan-1023-20261218.json`(글 탐침), `m4-sparc-fa-adopt-20261218.json`(반영; 비교 두 번 같음).

### 1023.7 검증
- 시험: stage 99(되돌린 나무), 고지 8, 조각 A 탐침 10, 새 도구 7 모두 통과.
- 회귀: 115/115(§1020·§1023 을 되돌린 나무), `m4_sparc_ntadopt.py compare` 는 실제 나무에서 `stage_sparc.py` 해시만 빼고 기록과 같음.
- 독립 검증 `scratch/p1023/verify1023.py` 44/44. 앞 검증기 `verify1022.py` 42/44(BAD 둘은 1023.3 의 예측대로).
  - 검증기 첫 실행은 절의 자리 필드 이름을 잘못 적어(`offset`, 맞는 것은 `off`) 중간에 멈췄습니다. 이름을 고치고 재배치 비교를 하나 더 넣었으며, 조건을 늦추지는 않았습니다.
- 하지 않은 것: 링크·부팅, 커밋, x86 전체 재빌드(§1020 뒤의 남은 일).

## 1024. M4-SPARC-92 — D362: 조각 B [0xf009c0a8, 0xf00a6f40)(pmap 등 44,696 B)의 나눔 조사(코딩 전 계획, 2026-12-18; 읽기 전용, 07·10_tools 불변, 실기 run 없음; §1010·§1021 꼴)

### 1024.1 사실(python; `scratch/p1024/facts1024.py`·`facts1024b.py`·`common1024.py`·`comrule1024.py`·`units1024.py`·`refs1024.py`·`split1024.py` → `_*.out`)
- **조각 B**: 텍스트 44,696 B, 143 항목(이름 없음 4: 0xf00a3740·0xf00a377c·0xf00a379c·0xf00a3804, 부르는 곳은 `_sparc_init` 하나), 이어져 있음. 앞은 받아들인 `pcb.c`, 뒤는 ambiguous `_setconf`(0xf00a6f40)입니다. 남은 M4 텍스트 104,352 B 의 42.83 %. 특권 명령·ASI·`unimp` 는 없습니다(§1021 기록).
- **훑기를 바꿈**: 앞 조사들의 직선 훑기는 분기 지연 슬롯의 `sethi` 를 놓쳤습니다(§1010 의 한계). 이번에는 분기·지연 슬롯·annul 을 따라가며 레지스터 상수를 좇는 훑기(`flow.py`)를 씁니다. 갈래에서 값이 다르면 모름으로 둡니다. 텍스트 안의 갈래표(`_getargs` 의 0xf00a38f8, 19 낱말·목적지 여섯)와 구조체를 돌려주는 부름의 `unimp` 낱말도 따릅니다(codex 뒤에 고침). 메모리에 넣었다 읽은 주소와 인자로 넘긴 주소는 따라가지 않고, 레지스터를 더한 색인 접근은 바탕 주소만 남깁니다. 텍스트 전체를 같은 훑기로 돌렸고 실패는 없습니다.
- **`__data`**: [0xf0117b08, 0xf011b100) 13,816 B 가 B 의 자료이고, 뒤 [0xf011b100, 0xf011b360) 608 B 는 `_getDefaultRoot` 와 밖의 `_setconf`·`_initrootnet`·`_getfsname` 이 함께 씁니다. SCCS 글은 안에 하나뿐입니다: 0xf01198d0 `@(#)clock.c 2.19 93/06/25 SMI`.
- **`__bss`**: `_sparc_init` 만 쓰는 0xf013155c 한 낱말. 바로 뒤 0xf0131560 은 `_setconf`·`_initrootnet` 이 씁니다.
- **COMMON**: [0xf013de08, 0xf013ec90) 안에서 이름의 ASCII 차례가 다섯 번 새로 시작합니다.
  - 시험(`_comrule.out`): 받아들인 객체에서 새 COMMON 을 둘 이상 들여온 객체 62 개 가운데 42 개는 그 이름들이 이웃해 오름차순이고, 10 개는 오름차순이지만 사이에 다른 이름이 끼고, 10 개는 오름차순이 아닙니다. 예외는 앞 객체가 먼저 들여온 이름을 우리 글이 `extern` 으로 두었거나 아직 없는 객체가 있을 때 생긴다고 봅니다(추정; 하나하나 풀지 않음). M4 쪽의 바로 앞 네 객체(0xf0099020 부터 pcb 까지; pcb 는 이름 하나뿐)는 모두 오름차순입니다. 이 시험은 "새로 시작하면 파일 경계" 가 얼마나 맞는지를 잰 것이 아닙니다. 그래서 새로 시작하는 자리는 파일 경계의 **단서**로만 씁니다.

### 1024.2 나눔 판단(단서; 원래 파일의 증명이 아님)
단서 넷을 겹쳐 봅니다: (가) 이름 없는 글을 쓰는 함수의 구간, (나) 8 의 배수에서 시작하는 변수 묶음(그 앞은 앞 함수의 글), (다) COMMON 차례가 새로 시작하는 자리, (라) SCCS 글.

| 단위 | 텍스트 | B | 항목 | `__data` | B | COMMON | B |
|---|---|---|---|---|---|---|---|
| P1 `_pmap_allocate_mapping`…`_pmap_print_info` | [0xf009c0a8, 0xf00a1178) | 20,688 | 52 | [0xf0117b08, 0xf0118d78) `_level3_only`… | 4,720 | 0xf013de08 `_active_pmap`…`_wmap1` 22 | 568 |
| x1 `_pmap_attribute`…`_del_any_pool` | [0xf00a1178, 0xf00a14a8) | 816 | 6 | 없음 | | P1 것을 씀 | |
| P2 `_vm_to_srmmu_prot`…`_garbage_collect` | [0xf00a14a8, 0xf00a32a0) | 7,672 | 20 | [0xf0118d78, 0xf0119268) `_pmap_func_info0`… | 1,264 | 0xf013e040 `_kernel_pmap_store`…`_lru_context` 11 | 208 |
| x2 `_simple_lock_init`…`_print_debug_msg` | [0xf00a32a0, 0xf00a32fc) | 92 | 4 | 없음 | | 없음 | |
| P3 `_bootflags`…`_setcpudelay` | [0xf00a32fc, 0xf00a3e40) | 2,884 | 11 | [0xf0119268, 0xf0119380) `_kernargs`… + `__bss` 4 | 280 | 0xf013e110 `_a_head`…`_vac_pglines` 9 | 72 |
| P4 `_srmmu_init`…`_copy_page_tables` | [0xf00a3e40, 0xf00a4de4) | 4,004 | 16 | [0xf0119380, 0xf01198d0) `_old_memlist`…(x3 의 글 포함) | 1,360 | 0xf013e158 `_Nel1ptbls`…`_pcontexts` 11 | 1,288 |
| x3 `_rminit`…`_rm_avail` | [0xf00a4de4, 0xf00a5308) | 1,316 | 5 | P4 구간의 끝 [0xf0119858, 0xf01198d0) | | 없음 | |
| P5 `_startrtclock`…`_get_tod` | [0xf00a5308, 0xf00a5b08) | 2,048 | 4 | [0xf01198d0, 0xf0119940) SCCS `clock.c` | 112 | 0xf013e660 `_clk14_lim` | 16 |
| P6 `_init_mon_clock`…`_p4m35_parerr_recover` | [0xf00a5b08, 0xf00a6e5c) | 4,948 | 24 | [0xf0119940, 0xf011b100) `_mon_clock_on`… | 6,080 | 0xf013e670 `_a_flts`·`_sys_fatal_flt` 2 | 1,560 |
| P7 `_getDefaultRoot` | [0xf00a6e5c, 0xf00a6f40) | 228 | 1 | [0xf011b100, 0xf011b360) `_boottype`…(`_setconf` 와 같이) | 608 | | |

- **겹치는 근거**: 일곱 자료 묶음의 이름 없는 글에서 찾은 사용자는 묶음마다 한 구간 안에 있고, 구간끼리 겹치지 않습니다(항목 번호 1–51, 58–74, 82–86, 93–112, 114, 123–140, 142; 구간 안의 모든 함수가 글을 쓰는 것은 아니고, 직접 만든 주소만 셈). 이름 있는 변수는 구간을 넘어 쓰입니다(`_pmap_print_info` 가 P2 묶음의 첫 네 변수를, `_bootflags`·`_getargs` 가 P7 묶음의 `_boothowto` 를 씀). 자료 시작 일곱 자리는 모두 8 의 배수이고, COMMON 이 새로 시작하는 자리도 같은 순서로 하나씩 맞습니다.
- **P5 와 P6 의 경계**: `_clk_state` 는 값이 든 13 낱말이고 그 뒤 0xf011993c 의 0 한 낱말은 쓰는 곳을 찾지 못했습니다(맞춤 틈으로도, 56 B 변수의 끝으로도 설명됨). `_mon_clock_on`(0xf0119940, 바이트로 읽고 씀) 4 바이트 뒤에 `_nofault`(0xf0119944)가 있습니다. 받아들인 객체의 글 1,022 개는 모두 절 안에서 8 의 배수에 있고, 글이 든 `__data` 145 개는 모두 맞춤 2^3 입니다(글 없는 절은 2^2 27 개, 2^3 12 개; `_check1024codex.out`). `_nofault` 뒤 첫 글은 0xf0119958 로 20 바이트 떨어져 있으므로, **글을 가진 객체가 `_nofault` 에서 시작할 수는 없습니다**. 그래서 감시 시계 함수 셋을 비동기 오류 쪽과 한 객체로 봅니다. 남는 다른 꼴은 `_nofault`…`_log_ce_error` 다섯 낱말만 가진(글 없는) 객체가 따로 있는 경우이고, 이때는 `_mon_clock_on` 이 clock.c 나 따로 선 객체의 것일 수 있습니다. COMMON 이 `_clk14_lim` 다음에 `_a_flts` 로 새로 시작하는 것은 파일이 갈린다는 단서일 뿐, 감시 시계 함수가 어느 쪽인지는 말해 주지 않습니다.
- **열린 것**: x1(P1 인지 P2 인지; 안에서 갈릴 수도 있고, 그 자리로는 `_add_pool` 0xf00a13bc 앞이 있음), x2(P2 인지 P3 인지, 따로인지; 몸이 빈 `_print_debug_msg` 는 `_sparc_init` 만 부르므로 0xf00a32f0 도 경계 후보), x3(P4 의 끝인지 따로 선 자원 지도 파일인지), P6 안이 하나인지(뒤쪽 `_p4m35_memerr_init`…624 B 를 떼면 자료는 0xf011aec8 부터 568 B; `_write_scb_int`·`_flush_user_windows_to_stack`·`_process_aflt` 앞도 후보), COMMON 의 `_top_devinfo`(0xf013ec88, B 안의 사용자 없음; 주인은 열림). 원본 기호표는 이름순이고 지역 기호·stab·재배치가 없어 파일 차례의 단서를 주지 않습니다.
- **P7** 은 ambiguous 로 빼 둔 `_setconf`·`_gets`·`_getfsname`·`_initrootnet` 과 같은 객체로 보입니다([0xf00a6e5c, 0xf00a7620) 1,988 B). 탐침할 때 함께 다룹니다.
- **참조 글**(이름만 셈; gpl·linux 경로는 열지 않음): P1 의 이름 40 개가 Darwin 0.1 i386 `pmap.c`(07 i386 `pmap.c` 와 같은 이름)에 있으나, 41 개 가운데 차례까지 맞는 것은 21 개입니다. m68k·NeXTMach `pmap.c` 는 29, Mach4 25, Darwin ppc 27. P3 의 `getargs`·`isargsep`·`argstrcpy`·`getval` 은 i386 `i386_init.c`·NeXTMach `machargs.c` 와 이름·차례가 같습니다. P2 의 이름은 어느 글에도 없습니다. 글이 실제로 닮았는지는 탐침 때 재고, 닮으면 고지를 남깁니다(§1018 의 교훈).

### 1024.3 방법
1. `facts1024.py`(훑기)부터 `split1024.py` 까지 두 번 돌려 바이트째 같으면 기록 `09_validation/reconstruction/m4-sparc-fragb-split-1024-20261218.json` 에 둡니다.
2. 독립 검증 `scratch/p1024/verify1024.py`(`flow.py` 와 프로젝트 도구를 쓰지 않음): 항목 이어짐·크기 합, 자료 시작의 8 맞춤과 앞 바이트, COMMON 차례, SCCS 글, 이름 없는 글의 사용자 구간, `__bss` 사용자, 이름 없는 넷의 부르는 곳, `_getargs` 갈래표를 원본에서 다시 셉니다. 주소 찾기는 앞으로 좇는 훑기와 달리 쓰는 자리에서 거꾸로 거슬러 가는 방식이며, B 안의 자료·`__bss`·COMMON 참조를 두 방식으로 맞댑니다.
3. 앞 검증기(D246)는 verify1023 하나만, 예측을 먼저 적고 돌립니다.
(정정: `_p4m35_memerr_init` 이 쓰는 자료는 0xf011aec8 이 아니라 0xf011aea8 부터 600 B 이고, `_clk_state` 뒤의 낱말 12 는 따로인 달 길이 표입니다 — §1025.5.)
4. 다음 제안(사용자 결정): **P5 와 P6 의 바이트 탐침(§1025)**. 이어진 28 항목, 텍스트 6,996 B, `__data` 6,192 B 입니다. 자료의 두 끝이 분명하고(SCCS 글과 `_boottype`), 특권 명령이 없습니다. pmap 은 `_pmap_change_prot` 하나만 부르므로(`_set_tod`·`_get_tod`·`_write_scb_int`) 미정의 기호로 두면 됩니다. 두 파일 꼴과, P6 을 `_p4m35_memerr_init`(자료 0xf011aec8)에서 나눈 꼴을 함께 봅니다. 함께 다룰 것: `_get_tod` 의 구조체 반환(`jmp %i7+12`), `_init_mon_clock` 의 벡터 복사, 어셈블리 도우미 부름. COMMON 의 놓음은 링크의 일이라 객체 비교로는 나눔을 가리지 못합니다. 둘 다 맞으면 나눔은 사용자 결정입니다. 그 다음 P3·P4·x3, P2, 마지막에 가장 큰 P1 을 권합니다.

### 1024.4 하지 않는 것
실기 run, 07·10_tools·앞 기록 변경, 받아들임, 커밋은 하지 않습니다. SunOS 글은 보지 않습니다(D237). 다른 조각과 `scsi_control` 묶음은 다시 보지 않습니다.

### 1024.5 codex 교차검토 판정(2026-12-18; gpt-6.2-sol·medium, 읽기 전용; 주장마다 원본 바이트로 다시 확인, `scratch/p1024/check1024codex.py` → `_check1024codex.out`)
| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 1. `_getargs` 의 갈래표를 따르지 않아 `_boothowto` 참조를 놓침 | 표 19 낱말·목적지 여섯, 0xf00a3944–0xf00a397c 의 여섯 명령을 읽음; 고친 뒤 참조 여섯이 새로 나옴 | ✅ 훑기를 고침 |
| 2a. `_get_tod` 는 구조체를 돌려주어 부른 쪽이 `unimp 8` 을 건너뜀 | 0xf00978b8 `00000008`, 0xf00a5b00 `jmpl %i7+12` | ✅ 고침 |
| 2b. 색인 접근은 바탕 주소만 나옴; 지연 슬롯이면서 분기 목적지인 명령을 한데 다룸 | 0xf00a5a58 의 `ld [%o2+%g2]` 를 읽음; 독립 훑기(거꾸로)와 B 안의 참조가 모두 같음 | ✅ 한계로 적음. 빠진 참조는 없음 |
| 3. 표의 수가 맞음 | `_split.out`, verify1024 | ✅ 바꿀 것 없음 |
| 4. "구간에서만 쓰임" 은 찾은 사용자의 구간이라고 적을 것; `_pmap_print_info` 가 P2 의 변수를 씀 | `_factsb.out` 의 0xf0118d78–0xf0118d84 사용자 | ✅ 표현 고침 |
| 5a. `_mon_clock_on` 은 바이트 변수, `_clk_state` 의 크기는 정해지지 않음 | 접근 다섯이 모두 `ldsb`·`stb`; 0xf011993c 의 참조 없음 | ✅ 적음 |
| 5b. 맞춤 2^2 인 절이 `_nofault` 에서 시작할 수 있음 | 보존 객체 184 개의 `__data`: 글 1,022 개가 모두 8 의 배수, 2^2 절 27 개에는 글이 없음 | ⚖️ 글을 가진 객체로는 안 됨. 글 없는 변수만의 객체로는 남으므로 그 꼴을 적음 |
| 6a. 42·10·10 으로 나눠 적고, 시험이 경계를 맞히는 비율은 아니라고 할 것 | `_comrule.out` | ✅ 고침 |
| 6b. `_top_devinfo` 는 0xf013ec88 이며 주인을 정할 수 없음 | 기호표를 읽음 | ✅ 주소와 기록의 P6 묶음을 고침 |
| 7. 기호표·재배치에 파일 단서 없음; x1·x2·P6 안의 다른 경계 후보; P6 뒤쪽 자료는 0xf011aec8 부터 568 B | 기호 4,531 개 모두 외부, 적재 명령에 `LC_DYSYMTAB` 없음, 568 을 다시 셈, `_print_debug_msg` 세 명령을 읽음 | ✅ 열린 것에 더함 |
| 8a. "pmap 에 기대지 않음" 은 틀림 | 밖 부름 목록: `_pmap_change_prot` 를 세 함수가 부름 | ✅ 고침 |
| 8b. 훑기부터 다시 돌려 재현을 보고, 입력 해시를 남길 것; verify1024 가 없음 | 훑기 출력의 차례가 실행마다 달랐음을 찾아 고침; 기록의 입력에 더함. 검증기는 검토 때 쓰는 중이었음 | ✅ 받음 |
- 제 잘못: 갈래표를 따르지 않은 것, pmap 에 기대지 않는다고 적은 것, `_top_devinfo` 의 주소, 글 구간을 넘치게 적은 것. 검증기도 처음에는 `ba,a` 뒤 명령을 지연 슬롯으로 잘못 보아 15 곳이 달랐고, 원본 명령을 읽어 검증기를 고쳤습니다.

### 1024.6 결과(2026-12-18; 읽기 전용, 07·10_tools 불변, 실기 run 없음, 커밋 안 함)
- 기록 `09_validation/reconstruction/m4-sparc-fragb-split-1024-20261218.json`(8ec16b0e), 훑기부터 두 번 돌려 바이트째 같음. 독립 검증 `verify1024.py` 22/22(두 방식의 참조 1,403 개가 모두 같음). 앞 검증기 verify1023 은 42/44 이고, BAD 둘은 예측한 것(D361 마지막, git 경로·HEAD)입니다.
- **나눔**: 일곱 묶음 P1–P7 로 봅니다. P1 20,688 B, P2 7,672 B, P3 2,884 B, P4 4,004 B, P5 2,048 B, P6 4,948 B, P7 은 머리 228 B 만 B 안에 있습니다. 어느 쪽인지 열린 텍스트는 x1 816 B·x2 92 B·x3 1,316 B 입니다. 모두 단서이며 원래 파일의 증명이 아닙니다.
- **다음 제안(사용자 결정)**: P5 와 P6 의 바이트 탐침(§1025; 28 항목, 텍스트 6,996 B, `__data` 6,192 B).

## 1025. M4-SPARC-93 — D363: 조각 B 의 P5·P6 [0xf00a5308, 0xf00a6e5c) 6,996 B 의 바이트 탐침(코딩 전 계획, 2026-12-18; 07 불변, 실기 컴파일만; §1022 꼴)

### 1025.1 사실(python; `scratch/p1025/dis1025.py` → `_dis.out`, `gen1025.py` → `_gen.out`, `facts1025.py` → `_facts.out`)
- 함수 28, 모두 이름이 있습니다. 몸 셋으로 봅니다: **C** 시계(`_startrtclock`–`_get_tod`, 4 함수 2,048 B, `__data` [0xf01198d0, 0xf0119940) 112 B, SCCS 글 `clock.c 2.19`), **E** 감시 시계와 비동기 오류(`_init_mon_clock`–`_fix_nc_ecc`, 19 함수 4,324 B, `__data` [0xf0119940, 0xf011aea8) 5,480 B), **P** `_p4m35_*`(5 함수 624 B, `__data` [0xf011aea8, 0xf011b100) 600 B). `__bss` 없음, switch 표 없음.
- 단위 사이: E 가 C 의 `_set_clk_mode` 를 부를 뿐이고, P 는 C·E 와 직접 주고받는 호출·자료 참조가 없습니다(함수 포인터를 거친 부름은 이 조사 밖).
- C 의 `__data`: SCCS 글, "startrtclock", `_clk10_limit`(+48)·`_clk14_config`(+52)·`_clk_state`(+56, 낱말 하나 0x80080), 그 뒤 +60 에 이름 없는 달 길이 표(초 단위 낱말 12, 2 월 28 일). 명령은 표를 `_clk_state` 자리에서 달 번호(1–12)로 읽습니다. 곧 `표[달 - 1]` 꼴이고, 표는 이름 없는 static 으로 봅니다(선언 방식은 시도로 정함). §1024 는 이 표를 `_clk_state` 의 일부로 적었습니다. **제 해석의 잘못**이며 여기서 바로잡습니다.
- **C 와 E 의 나눔**: 달 표가 12 낱말이면 자료 끝은 +108 이고, 한 파일이면 바로 뒤의 바이트 변수 `_mon_clock_on` 이 0xf011993c 에 놓입니다(컴파일러가 선언 차례로 틈 없이 내보낸다는 전제). 원본은 0xf0119940 이므로 C+E 는 4 B 어긋날 것으로 **예측**합니다. 표가 13 낱말(끝 0)이면 112 로 끝나 가를 수 없습니다.
- E 의 `__data`: `_mon_clock_on`(바이트)과 낱말 다섯, 글 12 무리, `_nameof_siz`·`_nameof_ssiz`(각 포인터 8), `_ecc_syndrome_tab`(256 바이트), `_mem_ce_simm`(3,072 B 모두 0; 12 B 짜리 256 칸). `_nofault` 는 0xf0119944 로 8 맞춤이 아니므로, 글을 가진 객체가 거기서 시작할 수는 없습니다.
- P 의 `__data`: 글 17 개와 +412 의 이름 없는 무늬 표(0 아닌 낱말 19 뒤 0). 표 다음 글이 +496 이라 표가 20 낱말인지 21 낱말인지는 바이트로 못 가릅니다.
- 공통 기호 셋 `_clk14_lim`(16 B 안쪽)·`_a_flts`(CPU 마다 24 B 짜리 64 칸 1,536 B; 다음 기호까지가 CPU 하나치)·`_sys_fatal_flt`(24 B, 다음 기호 `_top_devinfo`)은 차례로 놓여 있고, 첫째는 C 만, 나머지는 E 만 씁니다.
- `_get_tod` 는 8 B 구조체를 돌려줍니다(`jmp %i7+12`, 숨은 주소 [%fp+64]). 이미 받아들인 `machine_clock.c` 가 `struct timeval get_tod(void)` 로 부릅니다. SCCS 글이 가리키는 Sun 글은 보지 않습니다(D237).

### 1025.2 방법
1. 새 도구 `10_tools/reconstruction/m4_sparc_clm.py`: §1022 `m4_sparc_fam.py` 에서 단언 치환으로 만듭니다(앞 도구는 그대로). 바탕 스테이지 `m3p1023-stage`(937 파일, 97a670ee, §1023 기록 b2bde6d4 에 고정).
2. 후보: 공통 머리 하나(형·매크로·extern 선언만)와 몸 C·E·P. 단위 다섯: C, E, P, C+E, E+P. 파일 자리는 `src/machdep/sparc/`, 이름은 가칭(`clock`(SCCS 글의 이름), `async_fault`, `p4m35_memerr`, `clock_fault`, `fault_p4m35`).
3. 실기 run `m4p1025-sparc-pNN`(단위마다 -M 과 컴파일, 명령 10), 앞뒤 도구 지문, 최대 20 번. 07 과 커밋은 건드리지 않습니다.
4. 관문은 §1022.2 의 것에 다음을 더합니다: **제 공통 기호**(C: `_clk14_lim`; E: `_a_flts`·`_sys_fatal_flt`)는 그 단위에 정확히 그 이름과 크기로만 있을 것(빠져도 불합격), 머리 파일의 공통 기호는 정한 목록만, 이름 없는 자료는 C +0(SCCS)·+60(달 표), P +412(무늬 표)에만 있을 것, C 의 자료는 적어도 108 B 일 것, **원본의 `%hi` 가 커널 이미지 안을 가리키는 명령마다 HI22 재배치가, 단위 밖을 부르는 call 마다 재배치가 있을 것**, 텍스트에 낱말(VANILLA) 재배치와 같은 자리의 겹친 재배치가 없을 것. 공통 기호로 둘지 extern 으로 둘지는 바이트가 정하지 않으므로 이 글의 선택입니다(`pcb_zone` 과 같음).
5. 꼴: F3(C | E | P), CE(C+E | P), EP(C | E+P). 예측: **F3·EP 지지, CE 불지지**(`_mon_clock_on` 이 4 B 앞). 두 꼴이 다 맞으면 파일 나눔은 사용자 결정입니다.
6. 출처 재기: 지지된 글을 §1019 의 도구로 참조 파일 모두와 견줍니다.
7. 시험 `test_m4_sparc_clm.py`, 독립 검증 `scratch/p1025/verify1025.py`(프로젝트 도구 없이 다시 해독), 앞 검증기는 `verify1024.py` 하나. 그 예측 BAD 는 돌리기 전에 적습니다.

### 1025.3 하지 않는 것
07 변경, 받아들임, 커밋, 링크, 부팅은 하지 않습니다. 감시 시계 세 함수·`_write_scb_int`·`_flush_user_windows_to_stack`·`_process_aflt` 둘레의 더 잘게 나눈 꼴과 달 표 13 낱말 꼴은 열린 것으로 남깁니다.

### 1025.4 codex 교차검토 판정(2026-12-18, 코딩 전; gpt-6.2-sol·medium, 읽기 전용; 원본 바이트와 도구 코드로 다시 확인, `scratch/p1025/check1025codex.py` → `_check1025codex.out`)
| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 1a. 달 표는 `표[달-1]` 이 좋은 첫 후보지만 선언 방식은 증명되지 않음 | `_set_tod+164,+204`, `_get_tod+480,+492` 를 읽음 | ✅ 1025.1 에 덧붙임 |
| 1b. C+E 4 B 예측은 틈 없이 내보낸다는 전제 | 자리 계산은 `_facts.out` | ✅ 전제를 적음 |
| 1c. E·P 무관은 직접 참조에 한함; P 의 `_memerr_disable`·`_memerr_init` 은 표를 거쳐 점프 | 0xf0097144 의 낱말 여덟을 읽음 | ✅ 범위를 적음 |
| 1d. 0xf013ec88 은 `_top_devinfo`; `_a_flts` 는 CPU 마다 64 칸 | 기호표, `_handle_aflt+80`–`+112` | ✅ **제 `facts1025.py` 의 이름이 틀렸음**(`_options`). 고치고 다시 돌림 |
| 1e. `_nofault` 자리 논거는 8 맞춤 객체에만 | 계획 글이 이미 "글을 가진 객체" 로 한정 | ⏭️ 바꿀 것 없음 |
| 2. 함수별 C 꼴(해 비교는 부호 없음, 달은 하위 16 비트, 초를 먼저 읽고 읽기 비트를 씀, `cpuid` 세 번 읽음, MOD 마지막 길은 둘째 칸에 1, 크기 표의 자리, NULL 이어도 찾기로 이어짐, `_p4m35_parerr_recover` 는 값을 정하지 않음) | 해당 명령을 풀어 확인 | ✅ 첫 글의 출발점. 맞고 틀림은 비교로 정함 |
| 3-1. 공통 기호는 이름 허용만으로 모자람 | `m4_sparc_fam.py` 의 `others_ok`·`LIST_KEYS` 를 읽음 | ✅ 이름·크기 필수 |
| 3-2. 재배치가 빠진 하드코딩 주소도 L1 을 지날 수 있음 | `l1_sparc.py` 는 있는 재배치만 가리고 나머지는 바이트로 견줌 | ✅ `%hi`·call 관문을 더함 |
| 3-3. 포인터 16 개의 목적지를 정확히 볼 것 | L1 이 자료 재배치마다 원본 값과 견주고 `refs_differ == 0` 을 요구함 | ⚖️ 이미 있음. C 의 최소 길이 108 만 받음 |
| 3-4. 잘못된 객체가 비교 전체를 멈출 수 있음; `-M` 출력 확인 | `compare_unit` 의 `[0]` 을 읽음 | ⚖️ 멈추면 합격이 나오지 않으므로 도구는 그대로 둠. `-M` 은 검증기에서 봄 |
| 4. 꼴의 합격식은 맞음; C+E+P 는 시험하지 않음 | 1025.2 의 5 | ✅ 열린 것으로 남김 |

### 1025.5 결과(2026-12-18; 기록 `09_validation/reconstruction/m4-sparc-clm-1025-20261218.json`)
- **p05 에서 28 함수가 모두 원본과 같습니다**(텍스트 6,996 B, `__data` 6,192 B). 홀로 선 C·E·P 와 E+P 는 OBJECT_MATCH(지지), C+E 는 예측대로 불지지(`_mon_clock_on` 이 0xf011993c, 원본보다 4 B 앞)입니다. 곧 꼴 **F3·EP 지지, CE 불지지**이며, F3 과 EP 사이는 바이트가 정하지 못합니다. 최종 비교를 세 번 돌려 해시가 같습니다(e9463f7e).
- 반복: p01 다섯 모두 컴파일 실패(`simple_lock_try` 선언 충돌) → p02 1/4·3/19·2/5 → p03 C 4/4·P 5/5 → p04 E 10/19 → p05 19/19. 진단 run 여섯(`m4p1025-diag-01`–`06`; 05 는 제 변형의 문법 잘못으로 컴파일 실패, 06 이 고친 것).
- 마지막 둘: `_handle_aflt` 는 줄 번호 변수가 `unsigned short`, `_init_mon_clock` 은 부르는 `set_clk_mode` 의 선언이 값 돌려주는 꼴(`int`)이어야 같아집니다. `void` 로 선언하면 앞 명령의 차례가 바뀝니다. 정의 쪽은 두 선언 모두 같은 바이트입니다.
- 원본 글에 대해 알게 된 것: 장치 레지스터는 volatile 이 아닌 접근으로 읽고 쓰며, `flush_user_windows_to_stack` 도 값 없이 돌아오는 `int` 함수 꼴입니다.
- **제 잘못과 정정**: ① 자료 경계를 0xf011aec8 로 잡은 것이 틀렸습니다. 0xf011aea8 의 글 "parity checking disabled" 를 `_p4m35_memerr_init` 이 쓰므로 E 는 5,480 B, P 는 600 B 입니다(§1024 의 568 B, 이 절의 처음 수, 도구의 첫 판이 모두 틀렸음). 도구를 고치고 p02 를 다시 견주었습니다. 처음 도구와 처음 비교는 기록에 남겼습니다. 1025.1·1025.2 의 수는 고쳐 썼습니다. ② §1024 가 `_clk_state` 의 일부로 본 낱말 12 는 따로인 달 길이 표입니다.
- 출처 재기(§1019 의 도구, 참조 파일 6,001 개): 24 토큰 이상 같은 이음 0. 40 토큰 이상의 함수는 모두 "고쳐 쓴 글" 하위 5 % 점보다 낮습니다. 40 토큰 미만에서 무관 함수 95 % 점(0.725)을 넘는 것은 `p4m35_memerr_init`(토큰 16, 0.756) 하나입니다. 상대는 Mach4 i386 의 매크로 `fpu_save_context` 이며, 같은 것은 `if (변수) 함수(); else 함수();` 라는 꼴뿐이라 옮긴 글로 보지 않습니다.
- 시험 10/10. 독립 검증 `scratch/p1025/verify1025.py` 39/39(처음 36/39: 둘은 검증기의 잘못, 하나는 이 절이 아직 없었던 것).
- 앞 검증기 `verify1024.py` 의 예측 BAD(돌리기 전에 적음): 둘 — D362 가 마지막이 아님, 10_tools 에 새 파일 둘. 실행 결과는 HANDOFF 에 적습니다.
- 열린 것: 파일 나눔(F3 이냐 EP 냐), 달 표 13 낱말 꼴의 C+E, C+E+P 와 더 잘게 나눈 꼴, 이름·형·필드는 가칭, 공통 기호 셋을 공통으로 둘지 extern 으로 둘지. 07 불변, 받아들임·링크·부팅·커밋 없음.
- **다음 제안(사용자 결정)**: 이 몸들을 07 에 받아들이기(§1026). 파일 나눔을 함께 정해야 합니다. 자료로 가를 수 없으므로, 기능이 다르고 서로 직접 부르지 않는 E 와 P 를 나누는 F3(세 파일)을 권합니다.

## 1026. M4-SPARC-94 — D364: §1025 p05 의 세 몸(시계·비동기 오류·p4m35)을 SPARC 덮어쓰기 새 파일 셋으로 07 에 반영(코딩 전 계획, 2026-12-19; 실기는 컴파일만; §1023 꼴)

### 1026.1 사실(python; `scratch/p1026/facts1026.py` → `_facts.out`)
- 파일(D364, 사용자 확정 F3): `src/machdep/sparc/` 의 `clock.c`(4 함수)·`async_fault.c`(19)·`p4m35_memerr.c`(5). `clock.c` 만 원본의 SCCS 글에서 온 이름이고 둘은 가칭입니다. 07 의 세 자리에 같은 파일이 없습니다.
- 바탕: `m3p1023-cc`(568 RUN·285 EXPECT, 마지막 `V1023__S4_053__vik.o`, cmd 561f14b2), `m3p1023-stage`(937·replaced 73·added 55, 97a670ee), 관문 90, `SPARC_C` 95, `stage_sparc.py` ac912863, PROVENANCE 1,392·MODIFICATIONS 951 줄.
- 새 외부 이름은 `_master_cpu` 를 빼고 44 개(함수 28, 자료 13, 공통 기호 3)이며 바탕 285 객체의 정의·공통 기호와 겹치지 않습니다. 셋 다 `__bss` 가 없습니다. 바탕의 객체 열이 새 이름 열넷을 씁니다.
- 다른 파일의 선언과 다른 곳(바이트가 맞은 글이므로 코드는 그대로 두고 근거 노트에 적음): `flush_user_windows_to_stack` 은 여기서 `int`, 부르는 파일들은 `void`; `nofault` 는 여기서 `int`, `peekpoke.c` 와 그 형제들은 `label_t *`. 또 `set_clk_mode`·`flush_user_windows_to_stack`·`fix_nc_ecc`·`p4m35_parerr_recover` 는 `int` 이면서 값을 정하지 않고 끝나는 길이 있고, `p4m35_ebe_handler` 는 마지막 것의 값을 -1 과 견줍니다(원본 바이트 그대로).
- 참조 글: §1025.5 의 출처 재기에서 이어진 글이 없었으므로 셋 모두 `authored` 로 적고 참조 고지는 넣지 않습니다.

### 1026.2 방법
1. **n01 글**(`scratch/p1026/make_n01.py`): p05 의 공통 머리를 파일마다 쓰는 선언만 남겨 나눕니다. 몸은 p05 와 바이트까지 같되, 뜻이 안 통하는 `init_mon_clock` 주석 한 줄만 줄 수를 지켜 바로잡습니다(코드 글자는 그대로). 고치는 데 세 번(n01–n03)까지만 씁니다.
2. **글 탐침**: 새 도구 `m4_sparc_clmadopt.py` 의 `probe-*`. 스테이지 `m4p1026-nNN-stage`(m3p1023-stage + 셋), run `m4p1026-sparc-nNN`(RUN 6·EXPECT 3). 판정은 `m4_sparc_clm.py` 의 관문·자료 검사·`judge` 그대로이고 셋 모두 `supported`(OBJECT_MATCH), stderr 빔, 상태 0 이어야 합니다. p05 와는 머리 값·절 바이트·재배치·기호가 같고, 공통 기호는 `_master_cpu` 하나만 줄 수 있으며, 제 공통 기호 셋(16·1,536·24 B)은 그대로 있어야 합니다. 재배치가 쓰는 공통 기호는 제 것뿐이어야 하고, 재배치는 기호 이름과 짝(PAIR) 값까지 차례대로 견줍니다. p05 는 §1025 기록 → 비교 출력 → 객체 해시로 묶습니다.
3. **07 기록**(`scratch/p1026/write1026.py`): 새 파일 셋(= 통과한 글, 644), PROVENANCE 셋 행(`authored`), MODIFICATIONS 셋 행, README 46 번 항목 끝 한 문장, 근거 노트 `06_reconstruction/evidence/sparc-clock_async_fault.md`.
4. **`stage_sparc.py`**: `--plan 1026`(`SPARC_C` 셋, `CL1026`, `STAGE_1023`, `precheck_1026`). 관문에 `sparc1023` 을 더하며, `sparc1020` 처럼 되돌린 나무에 들어가기 전에 실제 나무에서 만듭니다. 시험 `test_precheck_1026`.
5. **전체 재컴파일** `m3p1026-cc`: `m3p1023-cc` 줄(접두만 바꿈) + 통과한 글의 여섯 줄(출력 이름만 바꿈; 열쇠 S4_054–S4_056), `m3p1026-stage` 에서.
6. **반영 비교**(`m4_sparc_clmadopt.py compare`, 두 번 같음): 바탕 285 객체와 로그 568 이 같음, `__bss` 있는 객체 집합 37 이 그대로, 새 셋은 글 탐침 객체·로그와 같고 2 의 판정, 문서 행. 하나라도 거짓이면 받아들이지 않습니다.
7. **시험·회귀·검증**: 새 도구 시험, 회귀 115(§1020·§1026·§1023 을 이 차례로 되돌린 나무; stage 시험은 §1020 만 되돌린 나무) + 실제 나무에서 `m4_sparc_ntadopt.py`·`m4_sparc_faadopt.py` 의 `compare` = 117, 독립 검증 `scratch/p1026/verify1026.py`, 앞 검증기 `verify1025.py`.

### 1026.3 예측
- 스테이지 940·replaced 73·added 58. 관문 91. RUN 574·EXPECT 288. M4 장부 596 → **624** = OBJECT_MATCH 559(+28) + CBI 65. PROVENANCE 1,395·MODIFICATIONS 954·`SPARC_C` 98.
- `verify1025.py`: BAD 는 "D363 last" 와 "git … none of the five units in 07" 둘(37/39).

### 1026.4 하지 않는 것
- 링크·부팅·커밋·푸시. 앞 도구·기록 변경(`stage_sparc.py` 와 그 시험에 새 계획을 더하는 것은 예외). p05 의 코드 변경. 다른 파일의 선언 맞추기. x86 전체 재빌드(따로 남은 일).
- SunOS·Linux 글을 보는 일(D237·D055).

### 1026.5 codex 교차검토(코딩 전, 2026-12-19, 읽기 전용, 물음 8)와 제 확인
확인 도구: `scratch/p1026/check1026codex.py` → `_check1026codex.out`, `decl1026.py`, 그리고 적은 파일을 직접 열어 봄.

| codex 주장 | 제 확인 | 판정 |
|---|---|---|
| 1. 예측 수는 모두 맞으나 "객체 열셋" 은 열이고 이름은 14 | `_facts.out` 을 python 으로 다시 셈: 10·14 | ✅ **제 잘못**, 1026.1 을 고침 |
| 2. 파일마다 남길 선언: C 는 `time.h`·`spl.h`, P 는 가져오는 머리 파일 없음, E 는 다섯 가지만 | `decl1026.py` 의 목록과 같음(C 의 `cpu` 는 필드 이름). `spl.h` 22–40, `time.h` 48, `param.h` 106, `exception.h` 68, `mach_types.h` 170, `lock.h` 104 를 열어 봄 | ⚖️ 목록은 받아들임. E 는 이름을 직접 쓰는 `kern/thread.h`·`sys/signal.h` 도 남깁니다. 맞는지는 실기 컴파일로 판정 |
| 3. 공통 기호는 객체마다 기록째 견주고 `_master_cpu` 만 빠질 수 있음; `same_but_commons` 는 제 공통 기호를 못 다룸 | 세 객체의 공통 기호와 그것을 쓰는 재배치를 셈: `_clk14_lim`·`_a_flts`·`_sys_fatal_flt` 만 쓰임 | ✅ 새 비교 함수를 만들고 앞 도구는 그대로 |
| 4. `ntadopt`·`faadopt` 의 비교는 실제 나무에서 `stage_sparc.py` 해시만 빼고 같음(새 행에 옛 경로·`plan 1020 (D358)`·`--plan 1023` 을 쓰지 않으면) | `readme_ok`·`provenance_ok`·`modifications_ok` 를 읽음 | ✅ 07 기록을 쓸 때 단정으로 확인 |
| 5. 첫 계획 1026 으로 등록하면 1020·1023 스테이지는 그대로; 시험의 고정 수는 깨지지 않음 | `overlay_kind`, `test_precheck_1023` 의 `<= 1023` 거름 | ✅ 관문과 시험으로 확인 |
| 6. 되돌리는 차례: 1020 → 1026 → 1023; 925 의 예외는 그대로; 출력 자리는 새로 | `pre1020_tree.make`, `tree1023.py` 의 해시 단정 | ✅ 새 도우미 `scratch/p1026/tree1026.py` |
| 7. 다른 충돌 없음; `p4m35_parerr_recover` 는 값 없는 `int` 인데 -1 과 견줌 | `P.body`, `midasm.s` 3260·3305 | ✅ 근거 노트에 적음 |
| 8. 사실 스크립트의 "다른 단위가 정의함" 은 바탕만 셈; 기록의 고리를 끝까지 묶을 것; 주석 바꿈을 못박을 것; 링크하지 않았음을 적을 것 | E 가 쓰는 `_set_clk_mode` 는 C 가 정의함(다시 셈) | ✅ 받아들임(`_facts.out` 의 그 칸은 쓰지 않음) |

### 1026.6 결과(2026-12-19): **받아들임**
- **글**: n01 한 번에 통과했습니다(`scratch/p1026/iter/n01/`). 머리를 나눈 세 파일이 §1025 p05 객체와 머리 값·절·재배치·기호까지 같고, 쓰이지 않는 공통 기호 `_master_cpu` 만 `clock`·`p4m35_memerr` 에서 빠졌습니다.
- **07**: `sparc/src/machdep/sparc/` 에 `clock.c`·`async_fault.c`·`p4m35_memerr.c`. PROVENANCE 1,395·MODIFICATIONS 954 줄, README 46 번 항목 한 문장, 근거 노트 `06_reconstruction/evidence/sparc-clock_async_fault.md`.
- **스테이지·관문**: 940·replaced 73·added 58, 관문 91 모두 참(`sparc1020`·`sparc1023` 은 실제 나무에서 확인).
- **전체 재컴파일** `m3p1026-cc2`: RUN 574·EXPECT 288, 상태 모두 0. 앞 객체 285 와 로그 568 이 바이트까지 같고, 새 셋은 글 탐침 객체와 파일째 같습니다. `__bss` 가 있는 객체 37 은 그대로입니다.
- **M4 장부 596 → 624** = OBJECT_MATCH 559 + CODE+BSS_INFERRED 65. 남은 M4 는 416 항목·97,356 B 입니다(조각 B 는 37,700 B 가 남음).
- **제 잘못**: ① 1026.1 의 "객체 열셋" 은 열이었습니다(codex 가 찾음). ② 실기 run 을 준비할 때 스테이지 자리를 빠뜨리는 같은 실수를 두 번 해서 run 이름 `m4p1026-sparc-n01`·`m3p1026-cc` 를 컴파일 없이 써 버렸습니다. 이름은 다시 쓰지 않는 규칙이라 `…-n01b`·`…-cc2` 로 돌렸고, 실행 스크립트가 이름을 쓰기 전에 스테이지를 확인하게 고쳤습니다. run 이름을 바꾸며 도구가 달라졌으므로 글 탐침 기록은 다시 만들었습니다(판정은 같음).
- 기록: `m4-sparc-clmn-1026-20261219.json`(글 탐침), `m4-sparc-clm-adopt-20261219.json`(반영; 비교 두 번 같음).

### 1026.7 검증
- 시험: stage 100(§1020 을 되돌린 나무), 고지 8, 탐침 도구 10·10, 반영 도구 7·7 모두 통과.
- 회귀: 115/115(§1020·§1026·§1023 을 되돌린 나무). `m4_sparc_ntadopt.py`·`m4_sparc_faadopt.py` 의 `compare` 는 실제 나무에서 `stage_sparc.py` 해시만 빼고 기록과 같음. 모두 117.
- 독립 검증 `scratch/p1026/verify1026.py` 47/47. 앞 검증기 `verify1025.py` 37/39(BAD 둘은 1026.3 의 예측대로).
- 하지 않은 것: 링크·부팅, 커밋·푸시, x86 전체 재빌드(§1020 뒤의 남은 일).
- **다음 제안(사용자 결정)**: 조각 B 의 남은 부분 가운데 §1024 의 P4(`_srmmu_init`–`_copy_page_tables`) 앞뒤의 작은 묶음부터 바이트 탐침(§1027), 또는 §1022–§1026 의 커밋·푸시.

## 1027. M4-SPARC-95 — D365: 조각 B 의 P3·P4·x3 [0xf00a32fc, 0xf00a5308) 8,204 B 의 바이트 탐침(코딩 전 계획, 2026-12-19; 07 불변, 실기 컴파일만; §1025 꼴)

### 1027.1 사실(python; `scratch/p1027/dis1027.py` → `_dis.out`, `gen1027.py` → `_gen.out`, `facts1027.py` → `_facts.out`, `facts1027b.py` → `_factsb.out`)
- 이어진 32 함수(이름 없음 4), 텍스트 8,204 B, `__data` [0xf0119268, 0xf01198d0) 1,640 B. 특권 명령은 없고, 낮은 수준의 일은 모두 밖의 함수를 부릅니다. 몸 셋으로 봅니다:
  - **P** `_bootflags`–`_setcpudelay`: 2,884 B, 11 함수(이름 없는 0xf00a3740·0xf00a377c·0xf00a379c·0xf00a3804 는 `_sparc_init` 만 부르므로 static 으로 봄), `__data` 280 B, `__bss` 0xf013155c 4 B(`_kernargs` 의 "maxmem" 이 가리키고 `_sparc_init` 이 씀).
  - **M** `_srmmu_init`–`_copy_page_tables`: 4,004 B, 16 함수, `__data` 1,240 B.
  - **R** `_rminit`–`_rm_avail`(자원 지도): 1,316 B, 5 함수, `__data` 120 B(글 여섯).
- switch 표 하나: `_getargs`+180, 19 낱말('a'–'s'), 갈래는 a·s·d·f·h 다섯. 나머지는 +316.
- `_kernargs` 는 `nbuf`·`rootdev`·`maxmem`·`fat` 네 짝과 끝 짝(0, 0)입니다. 이름 글은 표 뒤에 거꾸로 놓여 있습니다.
- 자료에서 이름 없는 것: M +1068 의 한 낱말(0; `_insert_in_mem_regions` 만 씀, 다음에 채울 칸의 포인터로 보임). 바로 앞 글은 +1062 에서 끝나므로 +1064 의 0 낱말이 하나 남습니다. 쓰는 곳은 찾지 못했습니다. 같은 함수에 쓰이지 않는 static 이 하나 더 있는 꼴로 **추정**하고 시도로 정합니다.
- 공통 기호: P 쪽 아홉(`_a_head`…`_vac_pglines`, 모두 간격 8), M 쪽 열하나(`_Nel1ptbls`…`_pcontexts`; `_memlists` 만 간격 1,200 = 24 B 짜리 50 칸, 마지막 `_pcontexts` 의 간격 16 은 다음 기호가 16 맞춤이라 생긴 것으로 봄). 쓰는 글이 없는 것이 일곱입니다: `_ctxtab_align`·`_Nel1ptbls`·`_Nl1ptbls`·`_cur_l2p`·`_el2ptbls`·`_l2ptbl_addr`·`_l2ptbls`. 원본에 있으려면 어느 객체인가 정의해야 하므로 놓인 차례에 따라 P(첫째)와 M(나머지)에 둡니다. 어느 파일이 정의했는지는 바이트가 정하지 않습니다.
- 원본의 특이한 점(그대로 둠): `_pac_flush` 는 되풀이하면서도 늘 처음 주소로 `_mmu_probe` 를 부릅니다. `_sparc_init` 에는 모듈 수만큼 도는 빈 반복이 있고, 0xf00a3804 는 `mod_info` 의 첫 낱말을 읽고 쓰지 않습니다. `_check_boot_version` 은 `_panic` 뒤에 값을 정하지 않습니다.
- **출처**: `getargs`·`isargsep`·`argstrcpy`·`getval` 은 07 i386 `i386_init.c`(NeXTMach mk-108.1 `next/machargs.c` 에서 온 글, D013)와 같은 흐름이고, 원본과의 차이는 'h' 갈래와 자료 자리입니다. 이 넷은 그 글에서 시작하고 NeXTMach 고지를 답니다. `rm*` 다섯은 이름과 글로 보아 Berkeley·Sun 계열의 자원 지도이지만, 저장소의 참조에는 그 글이 없고(이름으로 찾음; gpl·linux 경로 제외) SunOS 글은 보지 않으므로(D237) 원본 바이트에서 씁니다. 나머지도 원본 바이트에서 씁니다(D024). Darwin i386 `i386_init.c` 의 `zero_fill_data`·`mem_region` 주석은 닮음을 탐침 뒤에 잽니다.

### 1027.2 방법
1. 새 도구 `10_tools/reconstruction/m4_sparc_srm.py`: §1025 `m4_sparc_clm.py` 에서 단언 치환으로 만듭니다(앞 도구 불변). 바탕 스테이지 `m3p1026-stage`(940 파일, 31323e83, §1026 기록 2f9863a7 에 고정).
2. 후보: 공통 머리 하나와 몸 P·M·R. 단위 다섯: P, M, R, P+M, M+R. 자리 `src/machdep/sparc/`, 이름은 가칭(`sparc_init`, `srmmu_init`, `rmap`, `init_srmmu`, `srmmu_rmap`).
3. 실기 run `m4p1027-sparc-pNN`(명령 10), 앞뒤 도구 지문, 최대 20 번. 진단 run 은 따로 세고 후보로 쓰지 않습니다.
4. 관문은 §1025 의 것에서 다음만 바뀝니다: switch 표 19 낱말에는 `__text` 안을 가리키는 낱말 재배치가 꼭 하나씩 있고 다른 자리에는 없을 것; P 의 `__bss` 는 4 B·지역 하나·쓰는 함수 `_sparc_init` 하나; 이름 없는 함수 넷은 static; 제 공통 기호 스무 개는 이름과 크기가 정해진 대로(크기는 다음 기호까지의 간격, `_pcontexts` 는 8) 모두 있을 것; 이름 없는 자료는 M +1064·+1068 만.
5. 판정: M·R 은 `supported`(OBJECT_MATCH)만, P 와 P+M 은 `__bss` 가 있으므로 "text and data supported, bss unverified" 까지 합격으로 봅니다(§1022 의 M 과 같음).
6. 꼴: F3(P | M | R), PM(P+M | R), MR(P | M+R). 예측: **셋 다 지지**. P 의 자료는 279 B 에서 끝나고 M 의 첫 낱말이 280, M 의 끝이 1,240, R 의 첫 글이 8 맞춤 1,240 이라 이어 붙여도 자리가 같습니다. 그러면 파일 나눔은 사용자 결정입니다.
7. 출처 재기: 지지된 글을 §1019 의 도구로 참조 파일 모두와 견줍니다.
8. 시험 `test_m4_sparc_srm.py`, 비교 두 번, 독립 검증 `scratch/p1027/verify1027.py`, 앞 검증기는 `verify1026.py` 하나(예측을 먼저 적음).

### 1027.3 하지 않는 것
07·앞 도구·앞 기록 변경, 받아들임, 링크·부팅, 커밋은 하지 않습니다. x1·x2·P1·P2·P7 은 다루지 않습니다. SunOS·gpl·linux 글은 열지 않습니다.

### 1027.4 codex 교차검토 판정(2026-12-19; gpt-6.2-sol·medium, 읽기 전용; 주장마다 원본 바이트로 다시 확인, `scratch/p1027/check1027codex.py` → `_check1027codex.out`)
| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 1a. 크기·갈래표·`_kernargs`·공통 기호 수는 맞음 | `_factsb.out`, `_gen.out` | ✅ 바꿀 것 없음 |
| 1b. `maxmem` 은 `_getargs` 가 표를 거쳐서도 씀(+544–556); 직접 참조 목록에는 없음 | `_getargs+544`·`+556` 을 풀어 읽음; 0xf013155c 를 담은 자료 낱말은 0xf011927c 하나 | ✅ 적음 |
| 1c. M+1064 가 쓰이지 않는 static 인지 틈인지는 정할 수 없음 | +1062 에서 글이 끝나고 +1064·+1068 이 0 | ✅ 추정으로 둔 그대로 |
| 1d. 간격은 선언 크기나 주인 파일을 확정하지 않음 | 1027.1 에 주인은 적었고 크기는 빠짐 | ✅ 크기도 추정임을 여기 적음 |
| 1e. 이름 없는 넷을 부르는 곳은 `_sparc_init` +4·+76·+136·+932 뿐 | 텍스트 전체의 call 과 자료의 포인터 낱말을 셈 | ✅ |
| 2. 세 꼴의 합격은 객체로 확인해야 함 | 1027.2 의 6 은 예측으로 적혀 있음 | ✅ 바꿀 것 없음 |
| 3a. `_setcpudelay` 의 비교·나눗셈 부호, 감소 자리 | `_dis.out` 의 해당 명령 | ✅ 첫 글의 출발점 |
| 3b. `_vm_alloc_from_regions` 의 둘째 인자 0x1000 은 맞춤 | `_vm_alloc_from_regions`+100–108 이 `%i1` 을 씀 | ✅ |
| 3c. `_srmmu_init` +936 의 크기는 **24** × 칸 수 | +916–928 을 계산: `((n*4)+n)*8` = 40 n, 나누는 수도 40(+868) | ❌ 틀림. 40 을 씀 |
| 3d. 나머지 할당 다섯의 크기·맞춤, 64 비트 셈, `_is_cacheable` 끝, `fp-12` 바이트, `_pac_flush`, `_rmget`·`_rmfree` 의 흐름 | `_dis.out` 을 다시 읽음; 문맥 표 크기 12 × `nctxs` 를 계산 | ✅ |
| 4a. 갈래표 관문과 `text_refs_check` 가 서로 부딪침 | `m4_sparc_clm.py` 의 `text_refs_check` 가 VANILLA 를 모두 거부 | ✅ 표 낱말만 허용하고 밖의 것은 거부 |
| 4b. `%lo` 재배치 누락은 따로 잡지 않음 | L1 은 있는 재배치만 견줌 | ✅ 독립 검증기에서 원본의 주소 만드는 명령마다 재배치가 있는지 봄 |
| 4c. static 이름이 다르면 잘못 거부함 | 이름은 이 글이 정함 | ⚖️ 관문의 이름도 우리 글의 것이라 문제없음 |
| 4d. `__bss` 규칙은 자료의 포인터(`_kernargs`+20)를 보지 않음 | `judge`·`gates` 를 읽음 | ✅ 그 재배치가 `__bss` 를 가리키는지 보는 관문을 더함 |
| 4e. `original_ok` 의 전제 다섯을 바꿔야 함 | 해당 함수를 읽음 | ✅ 새로 씀 |
| 5. AGENTS.md 와 어긋남 없음; 받아들일 때 함수별 출처를 적을 것 | 1027.1 의 출처 항목 | ✅ 받아들이는 절에서 지킴 |

### 1027.5 도구 규칙 하나를 고침(p07 을 본 뒤)

- p07 에서 F3·PM 은 모든 검사를 통과했으나 MR 은 자료의 `content` 검사만 거짓이었습니다. 이 검사는 "문자열은 0 바이트 바로 뒤나 재배치 칸 바로 뒤에서 시작한다" 는 규칙(1004.4)인데, M+R 에서는 R 의 첫 문자열(오프셋 1,240)이 M 의 마지막 자료 `_srmmu_perms` 의 끝 바이트 0x38 바로 뒤에 놓입니다. 자료 1,358 B 는 원본과 한 바이트도 다르지 않습니다(Python 대조). 규칙이 이름 있는 자료 바로 뒤의 문자열을 생각하지 못한 것이므로, 글이 아니라 도구의 잘못입니다.
- 고치는 것: 몸과 몸의 경계(그 유닛에서 다음 몸의 자료가 시작하는 자리)에서 시작하는 문자열은 허용합니다. 그 밖의 자리는 전과 같습니다. 바이트 대조(`masked_prefix`)·재배치·크기·L1 검사는 그대로입니다. 이 변경으로 결과가 바뀌는 것은 MR 하나뿐이어야 하고, 시험에 "경계가 아닌 자리는 계속 거부" 를 넣습니다.
- 결과를 본 뒤에 규칙을 고친 것이므로 그대로 적어 둡니다. 기록은 고친 도구로 다시 만듭니다.

### 1027.6 결과(2026-12-19; 기록 `09_validation/reconstruction/m4-sparc-srm-1027-20261219.json`, f500f365)

- **p07 에서 32 함수가 모두 원본과 같습니다**(텍스트 8,204 B, `__data` 1,637 B 와 그 뒤의 0 바이트들). 다섯 유닛이 모두 통과해 꼴 **F3·PM·MR 을 모두 지지**합니다. P 가 든 두 유닛(`sparc_init`, `init_srmmu`)은 `__bss` 4 B(`_maxmem`)의 자리를 추론으로 두었으므로 "텍스트·자료 지지, bss 미확인" 이고, 나머지 셋은 OBJECT_MATCH 입니다. 파일 나눔은 바이트가 정하지 못합니다(예측대로). 최종 비교를 세 번 돌려 해시가 같습니다(84018295).
- 반복(함수 일치 P/M/R): p01 0/11·컴파일 실패·2/5 → p02 0/11·0/16·2/5 → p03 같은 수(자리 이동 때문에 낮게 보임) → p04 3/11·0/16·2/5 → p05 11/11·0/16·5/5 → p06 11/11·15/16·5/5 → p07 11/11·16/16·5/5. 진단 run 아홉(`m4p1027-diag-*`; 둘은 컴파일러 덤프).
- 원본 글에 대해 알게 된 것:
  - `_srmmu_init` 은 표 **여섯** 개를 부트 프로그램에서 받습니다. 할당·검사 셋·`econtig` 늘리기가 한 덩어리로 `do { } while (0)` 안에 있어야 바이트가 같습니다. 이 컴파일러의 공통식 제거는 반복문 끝에서 멈추기 때문입니다. 그래서 매크로로 썼습니다(이름 `TABLE_ALLOC` 은 가칭). 매크로가 아니라 직접 쓴 `do while` 일 수도 있습니다.
  - 정렬 값은 `MAX` 식으로, 페이지 표 항목은 비트 필드 공용체로 읽습니다. 지역 포인터(`kb`, `mi`)를 거치는 곳이 둘 있습니다.
  - `_setup_slot` 에 남은 `mi_type` 읽기는 값이 셋 이상 떨어진 `switch` 의 흔적으로, 모든 갈래가 같은 하위 종류(0)를 씁니다. 어떤 값들이었는지는 알 수 없어 1·3·5 를 자리 채움으로 적고 주석에 밝혔습니다. 시험한 20 변형 가운데 같아진 것은 이런 꼴 셋입니다. Darwin 0.1 i386 의 `machine_configure` 도 같은 자리에 `switch` 가 있습니다.
  - M 자료의 이름 없는 낱말 둘 가운데 +1068 은 `_insert_in_mem_regions` 의 정적 변수이고, +1064 는 쓰는 코드가 없어 "쓰이지 않는 정적 변수" 로 두었습니다(추측).
- **제 잘못과 정정**: ① `_is_cacheable` 의 첫 분기를 거꾸로 읽었습니다. `va >= econtig` 이면 바로 0 을 돌려줍니다(p06 에서 분기 한 낱말 차이로 드러남). ② 작업 메모에서 표 할당을 일곱으로 세었으나 여섯입니다. ③ 도구 규칙 잘못은 1027.5 에 있습니다. 또 원본 구간이 짧게 들어오면 도구가 거절하지 않고 멈추는 것을 시험이 찾아내어, 거절하도록 고쳤습니다.
- 출처 재기(§1019 의 도구, 참조 파일 6,001 개):
  - `getargs` 0.948, `isargsep`·`argstrcpy`·`getval` 1.000: NeXTMach mk-108.1 `next/machargs.c` 를 따른 글입니다(계획대로).
  - **새로 나온 것**: `clear_bss` 0.762(토큰 64, 상대 Darwin 0.1 `machdep/i386/i386_init.c:208` `zero_fill_data`), `setup_slot` 0.623(토큰 77, 같은 파일 `:320` `machine_configure`)은 "고쳐 쓴 글" 하위 5 % 점(0.600)보다 높습니다. 원본 바이트를 보고 썼으나 결과가 Darwin 글과 가까우므로, 받아들일 때 고지를 어떻게 할지 정해야 합니다(§1020 의 규칙이면 Darwin 고지를 넣음).
  - 40 토큰 미만의 짧은 함수 넷(`bootflags`·`setup_modfunc`·`text_end`·`va_to_pfn`)은 짧은 글의 낮은 기준(0.412)만 넘고 0.725 아래입니다. 나머지 함수는 모두 기준 아래입니다.
  - `rm*` 다섯은 참조 트리에 정의가 없습니다(부르는 곳과 선언만 있음; 이름으로 전수 검색). 바이트에서 썼습니다. 인자 이름 등은 널리 알려진 BSD 자원 지도의 말투와 비슷하지만, 견줄 글이 없어 재지 못했습니다.
- 시험 12/12. 독립 검증 `scratch/p1027/verify1027.py` 43/43(처음 42/43: 이 절이 아직 없었던 것). 원본의 주소 만드는 명령(윗부분 `sethi`, 아랫부분, 밖으로 나가는 부름)이 모두 재배치로 되어 있는지도 따로 확인했습니다.
- 앞 검증기 `verify1026.py` 의 예측 BAD(돌리기 전에 적음): 둘 — D364 가 마지막이 아님, git 경로 집합(§1026 은 커밋됨, 새 도구·기록이 생김). 실행 결과는 HANDOFF 에 적습니다.
- 열린 것: 파일 나눔(F3·PM·MR), `clear_bss`·`setup_slot` 의 고지, P+M+R 한 파일과 더 잘게 나눈 꼴은 시험 안 함, 공통 기호 스물(일곱은 쓰는 글 없음)을 공통으로 둘지 extern 으로 둘지, 이름·형·필드는 가칭. 07 불변, 받아들임·링크·부팅·커밋 없음.
- **다음 제안(사용자 결정)**: 이 몸들을 07 에 받아들이기(§1028). 바이트가 나눔을 정하지 못하므로, 하는 일이 다른 셋(기계 시작, SRMMU 시작, 자원 지도)을 따로 두는 F3 을 권합니다.

## 1028. M4-SPARC-96 — D366: §1027 p07 의 세 몸(기계 시작·SRMMU 시작·자원 지도)을 SPARC 덮어쓰기 새 파일 셋으로 07 에 반영(코딩 전 계획, 2026-12-19; 실기는 컴파일만; §1026 꼴)

### 1028.1 사실(python; `scratch/p1028/facts1028.py` → `_facts.out`, `decl1028.py`)
- 파일(D366, 사용자 확정 F3): `src/machdep/sparc/` 의 `sparc_init.c`(11 함수, 이름 없는 넷 포함)·`srmmu_init.c`(16)·`rmap.c`(5). 파일 이름 셋 모두 가칭입니다. 07 의 세 자리에 같은 파일이 없습니다.
- 바탕: `m3p1026-cc2`(574 RUN·288 EXPECT, 마지막 `V1026__S4_056__p4m35_memerr.o`, cmd fda03037), `m3p1026-stage`(940·replaced 73·added 58, 31323e83), 관문 91, `SPARC_C` 98, `stage_sparc.py` 9b612b38, 그 시험 9612e932, PROVENANCE 1,395(c8360eb3)·MODIFICATIONS 954(ff4c0686) 줄, README 091bd97a.
- 새 외부 이름은 `_master_cpu` 를 빼고 95 개이며 바탕 288 객체의 정의·공통 기호와 겹치지 않습니다.
- `__bss`: `sparc_init` 만 4 B(`maxmem`, 0xf013155c). 쓰는 곳은 `_sparc_init` 의 명령 다섯(HI22 하나, LO10 넷)과 `_kernargs`+20 의 포인터 낱말입니다. 앞에서 쓴 추론 도구 `zerofill_sparc.py` 는 명령의 두 종류만 받으므로 이 포인터 낱말을 "unsupported VANILLA" 로 거절합니다. 앞의 37 구간 가운데 자료의 포인터가 `__bss` 를 가리킨 예는 없었습니다.
- 다른 파일의 선언과 다른 곳(바이트가 맞은 글이므로 코드는 그대로 두고 근거 노트에 적음): `shm_alignment` 는 여기서 `int`, `intr_iom.c` 는 `u_int`; `rmalloc` 은 여기서 `u_int`, `scsi_config.c` 는 `long`; `rmfree` 는 여기서 `void`, `scsi_config.c` 는 `int`; `etext` 는 여기서 `char *`, `fault_copy.c` 는 `vm_offset_t`, `swift.c` 는 `u_int`; `struct map` 의 두 칸은 여기와 `mb_machdep.c` 가 `int`, `intr_iom.c` 는 둘 다 포인터이고 `m_addr` 는 여기서 `u_int`, `intr_iom.c` 는 `int`; `vac_mode` 는 여기서 `int`, `swift.c`·`vik.c` 는 `char *`; `utimersp` 는 여기서 `u_int *`, `fillsysinfo.c`·`fpu.c` 는 `caddr_t`; `ioptes` 는 여기서 `u_int`, `intr_iom.c` 는 `struct iopte *`; `mod_info` 는 여기와 `fillsysinfo.c`·`intr_iom.c` 가 `struct modinfo`, `vik.c`·`async_fault.c` 는 `int []`. `intr_iom.c` 는 `rmalloc`·`rmget`·`rminit` 을, `mb_machdep.c` 는 `rmfree` 를 선언 없이 부릅니다.
- 출처(§1027.6 의 재기): `getargs`·`isargsep`·`argstrcpy`·`getval`(과 `struct kernargs`·`NUM`·`STR`)은 NeXTMach mk-108.1 `next/machargs.c` 를 따름. `clear_bss`·`setup_slot` 은 Darwin 0.1 `machdep/i386/i386_init.c` 의 `zero_fill_data`(208–225)·`machine_configure`(320–362)와 가깝습니다. NeXTMach 를 따르는 네 함수는 그 파일의 456–622 와도 가깝고, 칸이 둘인 `kernargs` 표와 첫 세 항목·`NBOOTFILE` 은 NeXTMach(칸 셋)보다 그 파일(61–74)에 가깝습니다. `srmmu_init.c` 와 `rmap.c` 는 이어진 글이 없어 `authored` 입니다.
- HANDOFF 의 잘못 하나를 찾았습니다: 조각 B 의 남은 끝 [0xf00a6e5c, 0xf00a6f40) 228 B 를 "x3" 이라고 적었으나 P7 의 머리입니다. x3 은 `rm*` 다섯(이번의 `rmap.c`)입니다. 바이트 수는 맞습니다. 1028.6 을 쓸 때 고칩니다.

### 1028.2 방법
1. **n01 글**(`scratch/p1028/make_n01.py`): p07 의 공통 머리를 파일마다 쓰는 선언·매크로·구조체만 남겨 나눕니다. 몸은 p07 과 바이트까지 같습니다. 고치는 데 세 번(n01–n03)까지만 씁니다. `sparc_init.c` 의 머리말은 07 `trap.c` 의 꼴을 따릅니다: Darwin 파일의 1–23 줄(APSL)과 `Modified 2026-12-19` 줄, 25–34 줄(NeXT 1992–1994 고지와 HISTORY)을 글자 그대로, NeXTMach 고지 줄, 그 다음에 어느 함수가 어느 글과 가까운지를 적은 이 프로젝트의 설명.
2. **글 탐침**: 새 도구 `m4_sparc_srmadopt.py` 의 `probe-*`. 스테이지 `m4p1028-nNN-stage`(m3p1026-stage + 셋), run `m4p1028-sparc-nNN`(RUN 6·EXPECT 3). 판정은 `m4_sparc_srm.py` 의 관문·자료 검사·`judge` 그대로이고 `srmmu_init`·`rmap` 은 `supported`(OBJECT_MATCH), `sparc_init` 은 "text and data supported, bss unverified" 이어야 합니다. p07 객체와 머리 값·절·재배치·기호가 같고, 빠질 수 있는 공통 기호는 `_master_cpu` 하나뿐이며, 제 공통 기호 스물(9·11·0)은 크기까지 그대로 있어야 합니다. §1026 과 달리 제 공통 기호 가운데 일곱은 쓰는 재배치가 없으므로(`sparc_init` 의 `_ctxtab_align`, `srmmu_init` 의 `_Nel1ptbls`·`_Nl1ptbls`·`_cur_l2p`·`_el2ptbls`·`_l2ptbl_addr`·`_l2ptbls`), "재배치가 쓰는 공통 기호" 는 p07 객체의 것과 같고 제 것에서 파일마다 정해진 이 이름들만 뺀 것과 같아야 합니다.
3. **`__bss` 추론**(`sparc_init` 만): `zerofill_sparc.py` 의 명령 재배치 풀이(HI22·LO10 으로 자리를 하나로 정함, 음성 검사 포함)와 점검을 그대로 쓰고, 포인터 낱말은 따로 봅니다. 그 도구가 낸 문제 목록이 정확히 그 포인터 하나뿐이고, 그 재배치가 하나뿐이고 지역·비 scattered·비 pcrel·4 바이트이며 `__bss` 절을 가리키고, 객체의 낱말이 `__bss` 의 시작이며, 원본 0xf011927c 의 낱말이 풀이로 나온 자리와 같아야 합니다. 앞 도구는 고치지 않습니다. 포인터 낱말은 원본 주소를 그대로 담으므로 명령보다 약한 증거가 아니지만, 앞에 없던 규칙이므로 기록에 따로 적습니다. 앞 구간 37 개와 겹치지 않아야 하고 등급은 CODE+BSS_INFERRED 입니다.
4. **07 기록**(`scratch/p1028/write1028.py`): 새 파일 셋(= 통과한 글, 644), PROVENANCE 셋 행(`sparc_init.c` 는 `authored+nextmach+darwin01`, 둘은 `authored`), MODIFICATIONS 셋 행, README 46 번 항목 끝 한 문장, 근거 노트 `06_reconstruction/evidence/sparc-sparc_init_srmmu_rmap.md`.
5. **`stage_sparc.py`**: `--plan 1028`(`SPARC_C` 셋, `SR1028`, `STAGE_1026`, `precheck_1028`). 관문에 `sparc1026` 을 더하고 실제 나무에서 만듭니다. 시험 `test_precheck_1028`.
6. **전체 재컴파일** `m3p1028-cc`: `m3p1026-cc2` 줄(접두만 바꿈) + 통과한 글의 여섯 줄(열쇠 S4_057–S4_059), `m3p1028-stage` 에서.
7. **반영 비교**(`m4_sparc_srmadopt.py compare`, 두 번 같음): 바탕 288 객체와 로그 574 가 같음, `__bss` 있는 객체 집합은 37 에 `sparc_init` 하나만 더해짐, 새 셋은 글 탐침 객체·로그와 같고 2·3 의 판정, 문서 행, 고지 글. 하나라도 거짓이면 받아들이지 않습니다.
8. **시험·회귀·검증**: 새 도구 시험, 회귀 115(§1020·§1028·§1026·§1023 을 이 차례로 되돌린 나무; stage 시험은 §1020 만 되돌린 나무) + 실제 나무에서 `m4_sparc_ntadopt.py`·`m4_sparc_faadopt.py`·`m4_sparc_clmadopt.py` 의 `compare` = 118, 독립 검증 `scratch/p1028/verify1028.py`, 앞 검증기 `verify1027.py`.

### 1028.3 예측
- 스테이지 943·replaced 73·added 61. 관문 92. RUN 580·EXPECT 291. M4 장부 624 → **652** = OBJECT_MATCH 580(+21) + CBI 72(+7; 이름 없는 넷은 장부에 세지 않고 따로 적음, §1023 과 같음). PROVENANCE 1,398·MODIFICATIONS 957·`SPARC_C` 101. 남은 M4 388 항목·89,152 B, 조각 B 는 29,496 B.
- `verify1027.py`: BAD 는 "plan … D365 last" 와 "git … none of the five units in 07" 둘(41/43).

### 1028.4 하지 않는 것
- 링크·부팅·커밋·푸시. 앞 도구·기록 변경(`stage_sparc.py` 와 그 시험에 새 계획을 더하는 것은 예외). p07 의 코드 변경. 다른 파일의 선언 맞추기. x86 전체 재빌드.
- SunOS·Linux 글을 보는 일(D237·D055).

### 1028.5 codex 교차검토(코딩 전, 2026-12-19, 읽기 전용, 물음 8)와 제 확인
확인 도구: `scratch/p1028/check1028codex.py` → `_check1028codex.out`, `scratch/p1028/check1028.py`(codex 회신 전에 따로 만든 것).

| codex 주장 | 제 확인 | 판정 |
|---|---|---|
| 1. 1028.1·1028.3 의 수가 모두 맞음 | `_facts.out`: 95 이름, 충돌 0, 624+21+7, 388·89,152·29,496 | ✅ |
| 2. 파일마다 남길 선언과 머리 파일; `bootmem`·`kernboot` 는 불완전 태그로 두어도 됨; 제 변수의 `extern` 은 필요 없음 | `decl1028.py` 의 목록과 같음. `mach_header.h` 39·40·44·52·63·64, `param.h` 193, `pmap.h` 134·136 을 열어 봄 | ⚖️ 선언 목록은 받아들임. 머리 파일은 이름을 직접 쓰는 것을 남김: `sparc_init.c` 에서 `sys/param.h` 만 빼고, `srmmu_init.c` 는 `mach_types.h`·`param.h`·`vm_page.h`·`pmap.h`, `rmap.c` 는 `sys/types.h`. 맞는지는 실기 컴파일과 p07 과의 비교로 판정 |
| 3. 추론 도구가 거절하는 까닭은 포인터 하나뿐이고, 그것만 넘기면 자리가 [0xf013155c, 0xf0131560) 하나로 정해짐; 재배치의 성질과 유일함도 못박을 것 | 다시 풂: `0xf013155c unique`, 음성 검사 `LO10 residues differ`, 겹침 0/37, 재배치 {지역, 길이 2, 절 3 = `__bss`}, 객체 낱말 0xc60 = 절 시작, 원본 낱말 f013155c | ✅ 1028.2 의 3 에 더함 |
| 4. 쓰는 재배치가 없는 제 공통 기호는 파일마다 정확히 1·6·0 | 세 객체의 재배치를 모두 셈 | ✅ 이름까지 못박음 |
| 5. 앞 비교 셋은 README 46 번의 앞 낱말들, `plan 1020 (D358)`, 옛 경로를 새 글에 쓰지 않으면 그대로 | `readme_ok`·`provenance_ok`·`modifications_ok` 를 읽음; 지금 낱말 80+4 개가 모두 한 번씩 | ✅ 07 기록을 쓸 때 단정하고, 끝에 실제 비교로 확인 |
| 6. 고지 둘이면 됨; `Modified` 줄은 APSL 과 NeXT 고지 사이; 칸 둘짜리 `kernargs` 표와 `NBOOTFILE` 은 Darwin 쪽이 더 가까움 | Darwin `i386_init.c` 58–75, NeXTMach `machargs.c` 89–92, `trap.c` 1–41 을 열어 봄 | ✅ **계획에서 빠뜨린 것**. 1028.1·1028.2 를 고침 |
| 7. 선언 차이의 목록이 다 차지 않음(`struct map` 첫째 칸, `m_addr`, `vac_mode`, `utimersp`, `mod_info`, 선언 없는 부름) | 적힌 줄을 모두 열어 봄. `ioptes` 하나를 더 찾음 | ✅ 1028.1 을 고침 |
| 8. 사실 스크립트가 거절 뒤에 없는 열쇠를 읽어 멈춤; 출처는 리비전·경로·줄을 함수마다 적을 것 | 그 오류를 이미 보았음(`KeyError: 'candidate'`) | ✅ 스크립트를 고치고, 출처 행은 줄 번호까지 적음 |

### 1028.6 결과(2026-12-19): **받아들임**
- **글**: n01 한 번에 컴파일되었고 세 파일 모두 원본과 맞았습니다(`scratch/p1028/iter/n01/`). 쓰이지 않는 공통 기호 `_master_cpu` 는 `rmap` 에서만 빠졌습니다.
- **규칙 하나를 결과를 본 뒤 바꿨습니다.** 1028.2 는 p07 객체와 기호가 모두 같아야 한다고 적었는데, `srmmu_init` 의 함수 안 정적 변수 둘의 지역 이름이 `_next.95`·`_unused.94` 에서 `_next.37`·`_unused.36` 으로 바뀌어 처음 판정은 "불지지" 였습니다(`scratch/p1028/n1-before-amend.json`). 뒤의 수는 컴파일러가 앞선 선언의 수로 매기는 번호이고, 머리를 줄였으므로 달라집니다. 주소·바이트·재배치는 같고 원본의 그 자리에는 이름이 없습니다. 그래서 p07 과 견줄 때만, `__data` 안의 외부가 아닌 기호에서 이 번호를 떼고 봅니다. 원본과의 비교, 글 탐침과 전체 run 사이의 비교는 그대로 엄격합니다. 이름·값·절·외부 여부가 다르면 거절하는 시험을 더했습니다. 원본과의 판정은 바꾸기 전에도 세 파일 모두 같았습니다.
- **07**: `sparc/src/machdep/sparc/` 에 `sparc_init.c`(`authored+nextmach+darwin01`, 고지 셋: APSL, NeXT 1992–1994, NeXTMach)·`srmmu_init.c`·`rmap.c`(둘은 `authored`). PROVENANCE 1,398·MODIFICATIONS 957 줄, README 46 번 항목 한 문장, 근거 노트 `06_reconstruction/evidence/sparc-sparc_init_srmmu_rmap.md`.
- **스테이지·관문**: 943·replaced 73·added 61(manifest 292313e6), 관문 92 모두 참(`sparc1020`·`sparc1023`·`sparc1026` 은 실제 나무에서 확인).
- **전체 재컴파일** `m3p1028-cc`: RUN 580·EXPECT 291, 상태 모두 0. 앞 객체 288 과 로그 574 가 바이트까지 같고, 새 셋은 글 탐침 객체와 파일째 같습니다.
- **`__bss`**: `sparc_init` 의 4 B(`maxmem`)는 [0xf013155c, 0xf0131560) 하나로 정해졌고 `_kernargs`+20 의 낱말도 그 자리를 가리킵니다. 앞 구간 37 과 겹치지 않습니다. 내용은 0 채움이라 비교할 수 없으므로 CODE+BSS_INFERRED 입니다. `__bss` 가 있는 객체는 38 개가 되었습니다.
- **M4 장부 624 → 652** = OBJECT_MATCH 580 + CODE+BSS_INFERRED 72. 이름 없는 함수 넷은 장부에 세지 않고 따로 적었습니다. 남은 M4 는 388 항목·89,152 B, 조각 B 는 29,496 B([0xf009c0a8, 0xf00a32fc) 29,268 B 와 P7 의 머리 228 B)입니다.
- **제 잘못**: ① 1028.1 에서 다른 파일과 선언이 다른 곳 여럿과, 칸 둘짜리 `kernargs` 표·`NBOOTFILE` 이 Darwin 쪽에 가깝다는 것을 빠뜨렸습니다(codex 가 찾음). ② 위의 비교 규칙을 계획할 때 컴파일러의 번호를 생각하지 못했습니다. ③ HANDOFF 에서 P7 의 머리를 x3 이라고 적었습니다(고침). ④ 독립 검증기의 첫 실행에서 `_pcontexts` 의 간격 식이 틀려 BAD 하나가 났습니다(§1027 에 적은 16 맞춤; 식을 고침).
- 기록: `m4-sparc-srmn-1028-20261219.json`(글 탐침), `m4-sparc-srm-adopt-20261219.json`(반영; 비교 두 번 같음).

### 1028.7 검증
- 시험: stage 101(§1020 을 되돌린 나무), 고지 8, 탐침 도구 10·10·12, 반영 도구 7·7·10 모두 통과.
- 회귀: 115/115(§1020·§1028·§1026·§1023 을 되돌린 나무). `m4_sparc_ntadopt.py`·`m4_sparc_faadopt.py`·`m4_sparc_clmadopt.py` 의 `compare` 는 실제 나무에서 `stage_sparc.py` 해시만 빼고 기록과 같음. 모두 118.
- 독립 검증 `scratch/p1028/verify1028.py` 52/52. 앞 검증기 `verify1027.py` 41/43(BAD 둘은 1028.3 의 예측대로).
- 하지 않은 것: 링크·부팅, 커밋·푸시, x86 전체 재빌드(§1020 뒤의 남은 일).
- **다음 제안(사용자 결정)**: §1027·§1028 의 커밋, 그 뒤 조각 B 의 P2(`_vm_to_srmmu_prot`…`_garbage_collect`, 7,672 B)와 x2(92 B)의 바이트 탐침(§1029).

## 1029. M4-SPARC-97 — D367: 조각 B 의 P2·x2 [0xf00a14a8, 0xf00a32fc) 7,764 B 의 바이트 탐침(코딩 전 계획, 2026-12-19; 07 불변, 실기 컴파일만; §1027 꼴)

### 1029.1 사실(python; `scratch/p1029/dis1029.py` → `_dis.out`, `gen1029.py` → `_gen.out`, `facts1029.py` → `_facts.out`, `facts1029b.py` → `_factsb.out`, P1 은 `dis_p1.py` → `_dis_p1.out`)
- 이어진 24 함수(모두 이름 있음), 텍스트 7,764 B, `__data` [0xf0118d78, 0xf0119268) 1,264 B. `__bss`·갈래표·구간 안을 가리키는 낱말·`unimp`·특권 명령은 없습니다. 몸 둘로 봅니다:
  - **S** `_vm_to_srmmu_prot`–`_garbage_collect`: 7,672 B, 20 함수, 자료 전부.
  - **L** `_simple_lock_init`·`_simple_lock`·`_simple_unlock`·`_print_debug_msg`: 92 B, 4 함수, 자료 없음.
- **L 의 실마리**: 07 의 `mach/sparc/simple_lock.h`(NeXT 1994)는 `DEFINE_SIMPLE_LOCK_PRIMS` 를 정의하고 포함하면 이 세 함수를 바로 이 차례의 보통 함수로 만듭니다. `_print_debug_msg` 는 빈 함수입니다.
- S 의 자료: 0 인 낱말 일곱(`_pmap_func_info0`·`_pmap_func_info1`·`_pmap_var_info`·`_pmap_opt_info`·`_vm_first_phys`·`_vm_last_phys`·`_pmap_initialized`), 이름 없는 8 낱말 표 둘(+28, +60; `_vm_to_srmmu_prot`), 글 하나(+96), 8 낱말 표(+128; `_srmmu_to_vm_prot`), 글들. `gen1029.py` 의 글 목록에는 +160 의 `set_invalidpte: va not aligned\n` 이 빠집니다(앞 표의 끝 바이트가 0 이 아님). 실제 글은 28 개이고, +92 낱말(0)은 둘째 표(+60…+91)와 글(+96) 사이의 8 바이트 맞춤 빈칸입니다(1029.4 에서 고침). 마지막 글은 +1,260 에서 끝납니다.
- 공통 기호 열하나: `_kernel_pmap_store` 40 B(`_pmap_create` 가 `blkclr(…, 40)`; 다음 기호까지 48 은 16 맞춤), `_kernel_reg_entry` 84 → 88 B(`blkclr(…, 84)`), 나머지 아홉은 8 간격. `_lru_context` 는 두 낱말입니다. `_kernel_seg_tables_end` 는 이 구간에 쓰는 글이 없습니다. 어느 파일이 정의했는지는 바이트가 정하지 않습니다.
- 구조체(바이트가 정한 자리; 이름은 가칭):
  - 표 설명자: +0 표, +4 pool, +8 pmap, +13 단계(1·2·3; 바이트), +14 번호(바이트), +15 유효한 수(바이트), +16 고정(wired) 비트맵, 그 뒤 매핑 비트맵. 단계 2·3 은 비트맵이 두 낱말씩(+16, +24)이고 +32 부모, +36 가상 주소로 모두 40 B. 단계 1 은 여덟 낱말씩(+16, +48)이고 모두 84 B. 변수 이름 `_wmap0`·`_wmap1`·`_mmap0`·`_mmap1` 이 `_init_kernel_page_tables` 에서 만든 두 비트맵을 받습니다.
  - pool 32 B: +0 `pg_desc`, +4 물리 주소, +8 가상 주소, +12·+16 앞뒤 고리, +20 다음, +24 설명자들, +28 모두·+30 빈 수(반 낱말). 머리는 {next, prev, count} 12 B.
  - `pg_desc` 20 B: +0 next, +4 pmap, +8 윗 24 비트가 가상 쪽 번호, +12 pool. 문맥 12 B: {next, prev, pmap}. 쓰레기 12 B: {next, prev, pools}.
  - pmap 40 B: +0 지역 표 설명자, +4·+8 마지막으로 찾은 단계 2·3 설명자, +12·+16 그 주소(4,095 = 없음), +20 문맥, +24 잠금, +28 참조 수, +32·+36 통계.
  - `_pmap_info` 는 264 B: +0…+8 반 낱말 다섯, +12 부터 낱말. `_pmap_print_info` 의 글이 이름을 알려 줍니다(`tksegtbls`, `nksegtbls_inuse`, `nuregtbls_allocd` 등과, +192…+256 의 부른 횟수 = 함수 이름).
- 가상 주소 인자는 [%fp+72] 에 저장되고 첫 바이트·반 낱말·낱말로 다시 읽습니다. 페이지 표 항목은 [%fp−12] 의 지역 변수이고 비트 자리를 씁니다(§1027 에서처럼 비트 필드 공용체로 보임).
- 머리 파일의 문제: 07 의 `machdep/sparc/pmap.h` 는 `struct pmap` 앞 32 B 를 자리만 채운 것입니다. 이 몸은 그 칸들을 씁니다. 탐침에서는 공통 머리가 그 파일의 포함 방지 이름을 먼저 정의하고 온전한 구조체를 스스로 적습니다. 07 의 머리 파일을 고칠지는 받아들일 때의 일입니다(P1 도 같은 구조체를 씀).
- **출처**: S 의 함수 이름은 참조 트리(gpl·linux 경로 제외) 어느 글에도 없습니다. 다만 `vm_first_phys`·`vm_last_phys`·`pmap_initialized`·`kernel_pmap_store`·`pg_desc` 는 Darwin 0.1 i386 `pmap_private.h` 에도 있는 이름입니다. 원본 바이트에서 쓰고(D024), 지지된 뒤에 닮음을 잽니다. L 은 위의 머리 파일에서 옵니다.
- 원본의 특이한 점(그대로 둠): 글의 오타 `virutal`·`pamp`; `_set_invalidptp` 의 빈 항목; `_pmap_alloc_seg_entry` 는 빈 자리를 못 찾으면 반복 끝에서 그대로 돌아감; 비트맵의 단계 3 번호는 짝수만 씀(`& 30`).

### 1029.2 방법
1. 새 도구 `10_tools/reconstruction/m4_sparc_spt.py`: `m4_sparc_srm.py` 에서 단언 치환으로 만듭니다(앞 도구 불변). 바탕 스테이지 `m3p1028-stage`(943 파일, 292313e6, §1028 기록 8a488db5 에 고정).
2. 후보: 공통 머리 하나와 몸 S·L. 유닛 넷: `pmap_srmmu`(S), `lock_text`(L; 세 함수를 글로 적음), `pmap_srmmu_lock`(S+L), `simple_lock`(H; 제 머리만 가진 짧은 파일로 `DEFINE_SIMPLE_LOCK_PRIMS` 를 정의하고 머리 파일을 포함한 뒤 빈 함수를 둠). 자리 `src/machdep/sparc/`, 파일 이름은 가칭.
3. 실기 run `m4p1029-sparc-pNN`(명령 8), 앞뒤 도구 지문, 최대 20 번. 진단 run 은 따로 세고 후보로 쓰지 않습니다.
4. 관문은 §1027 의 것에서 다음만 바뀝니다: 갈래표·`__bss`·이름 없는 함수 없음(있으면 거부); 이름 없는 자료는 +28·+60·+128 의 표 셋(여기에 지역 기호가 있거나, 기호가 없어도 됨)만; 표 바로 뒤의 글 시작(+160)은 허용하되 그 밖은 전과 같음; 제 공통 기호 열하나는 이름과 크기가 정해진 대로(40·88·8×9) 모두 있을 것; 자료가 없는 L·H 는 `__data` 구획이 없어야 함(1029.4).
5. 판정: 모두 `supported`(OBJECT_MATCH)만 합격.
6. 꼴: F2(S | H), F2t(S | L), J(S+L). 예측: **셋 다 지지**(L 에는 자료가 없고 모든 함수가 4 바이트 맞춤이라 이어 붙여도 같음). 그러면 나눔은 바이트가 정하지 못합니다. `_print_debug_msg` 가 잠금 파일의 것인지도 정하지 못합니다.
7. 출처 재기: 지지된 글을 §1019 의 도구로 참조 파일 모두와 견줍니다.
8. 시험 `test_m4_sparc_spt.py`, 비교 두 번, 독립 검증 `scratch/p1029/verify1029.py`, 앞 검증기는 `verify1028.py` 하나. **예측 BAD 둘**(50/52): "plan 1028 … D366 last" 와 git 경로 집합(§1028 은 커밋됨, 새 도구·기록이 생김).

### 1029.3 하지 않는 것
07·앞 도구·앞 기록 변경, 받아들임, 링크·부팅, 커밋은 하지 않습니다. P1·x1·P7 은 다루지 않습니다(P1 은 부르는 쪽의 인자를 보려고 읽기만 함). SunOS·gpl·linux 글은 열지 않습니다.

### 1029.4 codex 교차검토(읽기 전용, 코딩 전)와 판정 — 근거는 모두 `scratch/p1029/check1029codex.py` 의 출력이나 다시 연 원문
| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| +92 는 둘째 표의 마지막 낱말이고 값은 7 | 표는 +60…+91, 마지막 칸은 **+88** = 7, +92 = 0(글 앞의 맞춤 빈칸) | ❌ codex 도 틀림. 다만 **내 계획의 "+92 = 여덟째 칸(0)" 도 틀려** 고침 |
| 표 값 {−1,0,1,1,4,2,3,3}, {−1,6,7,7,6,6,7,7}, {1,3,5,7,4,1,5,7} | 바이트에서 같은 값 | ✅ |
| 글 28 개, +160 이 `string_starts` 에서 빠짐, 끝 NUL 은 +1,259, 그 뒤 0 넷, 포인터 낱말 없음 | 27 + 1 = 28, 앞 바이트 = 7, NUL 1,259, 꼬리 0 넷, 없음 | ✅ +160 을 명시해 검사 |
| 공통 기호의 이어진 간격(48·88·8)은 오브젝트 크기를 증명하지 않음 | 맞음. 40·84 는 지우는 길이에서, 88 은 앞 장들의 8 맞춤에서 옴 | ✅ 기록의 한계에 적음 |
| 설명자 +12 와 단계 1 설명자 +80 은 읽고 쓰는 곳이 없음 | P1·P2 의 명령을 읽음: 없음 | ✅ 자리만 둠 |
| `_set_pte` 는 유효 수를 한 번 올리고, 바퀴마다 pfn 을 1 올림 | +172…188, +328…356 | ✅ |
| `_set_pte_modref` 의 네 경우와 반환 0·1·2 | +176, +204…304 | ✅ |
| 비트맵 만들기 64 바퀴의 결과는 넷 모두 0x55555555, 낱말은 va 의 비트 17 이 고름 | 파이썬으로 같은 계산: 0x55555555, 비트 17 | ✅ |
| 두 할당 함수의 다시 시도 고리, `_pmap_alloc_seg_entry` 는 빈자리가 없으면 훑던 포인터를 돌려줌 | +92…96, +308…324 | ✅ |
| 되돌림은 semi-active 수가 10(단계 1)·100(나머지)보다 클 때만 | `ble` 앞의 10, 100 | ✅ |
| `_garbage_collect` 는 `zfree(pool)` **뒤에** 그 pool 의 +24·+20 을 다시 읽음 | +204 호출, +212·+216 읽기 | ✅ 원본의 순서 그대로 둠 |
| `kern/lock.h` 의 빈 매크로가 S+L 에 끼어들 수 있음; `DEFINE_SIMPLE_LOCK_PRIMS` 가 첫 포함보다 앞이어야 함 | `NCPUS` 1, `kern/lock.h` 를 봄; `async_fault.c` 도 같은 까닭으로 `#undef` 함 | ✅ L 글 앞에서 `#undef`; `_simple_lock_try` 재배치는 관문이 이미 요구 |
| 도구: 갈래표·`__bss`·자료 없음·표·H 의 머리 | 해당 함수를 읽음 | ✅ `original_ok`·`string_starts`·`data_check`·`gates`·`unit_text`·`manifest_of`·`cmd_compare` 고침, `OK_STATUS` 는 `supported` 만 |
| 크기 0 인 `__data` 를 허용하려면 네 곳을 맞춰야 함 | §1011 부터 자료 없는 유닛은 구획 자체가 없음 | ✅ 허용하지 않음(구획이 없어야 함) |
| `verify1028.py` 의 예측 BAD 는 정확히 둘 | 검사 줄을 읽음 | ✅ 돌려서 확인할 것 |

**읽으며 더한 실마리**: P1 의 `_pmap_destroy`(+68…100)·`_pmap_activate` 에는 `_simple_lock` 이 펼쳐져 들어가 있습니다. 머리 파일은 `DEFINE_SIMPLE_LOCK_PRIMS` 가 없을 때만 `static __inline__` 이므로, L 이 이 머리 파일에서 나왔다면 L 은 P1 과 다른 파일입니다. S 에는 잠금을 잡는 곳이 없고 잠금 칸에 0 만 넣으므로 S 가 어느 쪽인지는 정해지지 않습니다.

### 1029.5 결과(2026-12-19) — **p06: 네 유닛 모두 `supported`(OBJECT_MATCH), 24 함수 전부 일치. 꼴 F2·F2t·J 모두 지지**
- 기록 `09_validation/reconstruction/m4-sparc-spt-1029-20261219.json`(92054100), run `m4p1029-sparc-p06`, 글 `scratch/p1029/iter/p06/parts/{head.c,S.body,L.body,H.body}`. 비교 세 번 같은 결과. 시험 `test_m4_sparc_spt.py` 11/11, 독립 검증 `scratch/p1029/verify1029.py`.
- **나눔은 바이트가 정하지 못합니다.** 예측대로 셋 다 지지됩니다. 1029.4 끝의 실마리는 "L 이 잠금 머리 파일에서 왔다면 P1 과는 다른 파일"까지만 말합니다.
- 반복 여섯: p01–p03 은 일부 유닛이 컴파일되지 않았고(머리 파일 차례, 형 이름, 머리 파일의 인라인 잠금 함수), p04 는 S 20 함수 중 2, p05 는 16, p06 은 20 이 일치했습니다. 진단 run 21 개(하나는 글 잘못으로 실패)는 후보로 쓰지 않았습니다.
- 바이트가 정한 글의 꼴:
  - `_set_pte`: 지역 항목은 통째로도, 비트 필드로도 쓰는 공용체입니다. 첫 인자는 "첫 낱말이 설명자인 구조체"를 가리켜야 맞습니다(포인터의 포인터로 쓰면 낱말 넷의 순서가 다름). 형제 함수 셋은 어느 쪽이든 맞아 같은 형으로 적었습니다.
  - `_pmap_alloc_context`: 목록 앞에 넣는 일의 앞 절반이 두 갈래에 각각 있고 컴파일러가 합쳤습니다. 뒤 절반은 갈래 뒤의 `do { } while (0)` 입니다.
  - `_pmap_dealloc_reg_entry`: 유효 수를 두 번 읽습니다(volatile 읽기). `_set_ptp`·`_set_invalidptp`: 단계로 고른 마스크를 한 번 씌웁니다. 두 할당 함수의 찾기 고리는 pool 고리와 같은 변수를 씁니다.
- **출처**: 참조 6,001 파일과 견주어 S 의 함수는 어느 것도 옮긴 글의 수준이 아닙니다(40 토큰 이상 최고 0.578). 24 토큰 이상 같은 줄도 없습니다. L 의 `simple_lock`(22 토큰, 0.97)은 NeXT 의 `simple_lock.h` 와 같은 글입니다. H 는 07 의 머리 파일을 포함할 뿐 옮긴 글이 없습니다.
- **내 잘못과 고침**: (1) 1029.1 의 "+92 = 여덟째 칸"(1029.4 에서 고침). (2) 새 도구를 처음에 `m4_sparc_spm.py` 로 만들었는데 **§982 의 도구 이름이었습니다.** 작업 트리에서 그 도구와 시험을 덮어썼고, 커밋 전에 찾아 둘 다 마지막 커밋의 내용으로 되돌렸습니다(§982 기록의 해시와 같고 시험 8/8). 새 도구는 `m4_sparc_spt.py` 로 바꾸고 비교 여섯을 모두 다시 돌려 같은 결과를 확인했습니다. 앞으로 새 파일은 `git ls-files` 로 이름이 비었는지 먼저 봅니다.
- **받아들일 때 정할 것**: 나눔(F2·F2t·J), 07 `machdep/sparc/pmap.h` 의 자리만 채운 `struct pmap` 을 온전히 하는 일(P1 도 같은 구조체를 씀), 공통 기호 열하나를 어느 파일이 정의하는지. 07·장부는 그대로입니다(652).

## 1030. M4-SPARC-98 — D368: §1029 p06 의 두 글(SRMMU 관리·잠금)을 SPARC 덮어쓰기 새 파일 둘로 07 에 반영하고 `pmap.h` 를 온전히 함(코딩 전 계획, 2026-12-19; 실기는 컴파일만; §1028 꼴)

### 1030.1 사실(python; `scratch/p1030/facts1030.py` → `_facts.out`)
- 파일(D368, F2): `src/machdep/sparc/` 의 `pmap_srmmu.c`(S, 20 함수, 텍스트 [0xf00a14a8, 0xf00a32a0) 7,672 B, 자료 [0xf0118d78, 0xf0119268), 제 공통 기호 열하나)와 `simple_lock.c`(H, 4 함수, [0xf00a32a0, 0xf00a32fc) 92 B, 자료 없음). 이름 둘 모두 가칭입니다. 07 과 저장소 어디에도 같은 이름의 파일이 없습니다.
- 바탕: `m3p1028-cc`(580 RUN·291 EXPECT, 마지막 `V1028__S4_059__rmap.o`, cmd b94a039d), `m3p1028-stage`(943·replaced 73·added 61, 292313e6), 관문 92, `SPARC_C` 101, `stage_sparc.py` a8d586cd, 그 시험 96cd004a, PROVENANCE 1,398(86827992)·MODIFICATIONS 957(5a22459a) 줄, README 8adf76b0, `pmap.h` c93118c3.
- 새 외부 이름은 `_master_cpu` 를 빼고 42(함수 24·자료 7·공통 11)이며 바탕 291 객체의 정의·공통 기호와 겹치지 않습니다. 지금 이 이름들을 쓰는 객체: `srmmu_init.o`(함수 셋과 공통 기호 여덟), `sparc_init.o`(`_print_debug_msg`), `vm_mem_region.o`(`_pmap_initialized`).
- **`pmap.h`(07 에 이미 있는 파일을 고침)**: 지금은 앞 32 B 가 자리만 채운 배열이고 크기를 모른다고 적혀 있습니다. §1029 가 여덟 칸과 크기 40 B 를 바이트에서 정했습니다. 이 파일을 읽는 객체는 **138 개**입니다: 바탕 run 의 `-M` 출력 289 개 가운데 136 개와, `-M` 줄이 없는 `kalloc.o`·`ns_timer.o`(1030.5 에서 고침). 138 객체의 디버그 기호에는 모두 `pmap_p810_pad` 가 있고 다른 객체에는 없습니다. 거기 적힌 크기는 이미 40 B(자리 32 + 통계 8)이므로 **크기는 바뀌지 않습니다.** 구조체가 바뀌면 그 객체들의 디버그 기호(-g)가 달라지고, 함수 안 정적 변수의 지역 이름에 붙는 번호(`_next.95` 꼴)도 달라질 수 있습니다(1028.6). 그런 이름은 바탕 객체 48 개에 449 개이며 `__data`·`__const`·`__bss` 에 있습니다. 같은 이름이 번호만 달리 한 객체에 여럿 있는 일도 있습니다(MIG 가 만든 9 객체). 링크 때 빠지는 것은 디버그 기호뿐이므로 나머지가 같으면 커널은 같습니다.
- 이 바꿈은 앞 계획의 스테이지를 지금의 07 로는 다시 만들 수 없게 합니다(§1020 과 같은 일). `stage_sparc.py` 의 관문 `sparc1020`·`sparc1023`·`sparc1026` 은 §1030 을 되돌린 나무에서 만들어야 합니다.
- 잠금 머리 파일 `mach/sparc/simple_lock.h`(5e00b3d9)는 **07 에 없고** 스테이지가 실기의 `/NextDeveloper/Headers` 에서 가져옵니다(D021 의 SDK 머리). 1029.1 과 1029.5 에 "07 의 머리 파일" 이라고 적은 것은 잘못입니다. 새 `simple_lock.c` 는 그 글을 옮기지 않고 포함만 합니다.
- 다른 파일의 선언과 다른 곳(바이트가 맞은 글이므로 그대로 두고 근거 노트에 적음): `srmmu_init.c` 는 같은 변수들을 `u_int` 로 선언합니다(`kernel_seg_entries`·`kernel_seg_entries_end` 는 여기서 `struct segdesc *`, `kernel_seg_pools` 는 `struct pool *`); `pmap_info` 는 거기서 `struct pmapinfo`(20 B 만 적음), 여기서 `struct pmap_info`(264 B); `vm_mem_region.c` 는 `pmap_initialized` 를 `boolean_t` 로 봅니다.

### 1030.2 방법
1. **n01 글**(`scratch/p1030/make_n01.py`): `pmap_srmmu.c` = 제 머리말 + p06 공통 머리에서 쓰는 선언만 + S 몸(바이트 그대로). 탐침용 장치(`_MACHDEP_SPARC_PMAP_H_` 미리 정의, `hdr_simple_lock*`, `#undef simple_lock*`, 제 `struct pmap`)는 빠지고 구조체는 `vm/pmap.h` 를 거쳐 새 `pmap.h` 에서 옵니다. `simple_lock.c` = 새 머리말 + H 의 코드 그대로. `pmap.h` = 지금 글에서 설명 글과 자리 배열 줄만 바꿈: `struct regdesc`·`segdesc`·`context` 의 앞선 태그 선언과 여덟 칸(p06 과 같은 이름과 형). Darwin 표시 줄과 고지 둘은 그대로입니다. 고치는 데 세 번(n01–n03)까지만 씁니다.
2. **글 탐침 = 전체 run 을 07 을 고치기 전에 한 번**: 스테이지 `m4p1030-nNN-stage`(m3p1028-stage 에서 `pmap.h` 를 바꾸고 둘을 더함), run `m4p1030-sparc-nNN`(바탕 580 줄 + 네 줄 = RUN 584·EXPECT 293). 전체가 2 분 안쪽이므로 표본 대신 모두 봅니다.
   - 새 둘: `m4_sparc_spt.py` 의 관문·자료 검사·`judge` 로 `supported`, p06 객체와 머리 값·절·재배치·기호가 같고(번호는 떼고), 빠질 수 있는 공통 기호는 `_master_cpu` 하나, 제 공통 기호 열하나는 크기까지 그대로, 쓰는 재배치가 없는 것은 `_kernel_seg_tables_end` 하나.
   - `pmap.h` 를 읽지 않는 153 객체: 파일째 바탕과 같음. 로그 580 개 모두 같음.
   - `pmap.h` 를 읽는 138 객체: Mach-O 머리 값, 모든 절(이름·크기·주소·맞춤·속성·바이트·재배치의 차례와 내용), 디버그가 아닌 기호(공통 기호 포함)가 바탕과 같음. 기호는 (이름, 형, 절, desc, 값)의 모음(겹침 수 포함)으로 견주고 차례가 다르면 따로 적으며, 재배치가 가리키는 바깥 기호는 번호가 아니라 이름으로 견주고, 외부가 아니며 `__data`·`__const`·`__bss` 에 있는 기호만 끝의 `.수` 를 떼고 봅니다(주소는 그대로 견주므로 같은 이름이 여럿이어도 됨). 이 밖의 차이는 하나도 허용하지 않습니다.
   - 읽는 객체의 집합은 디버그 기호로 정합니다: 바탕에서 `pmap_p810_pad` 가 있는 138 과 새 run 에서 `pm_region` 으로 시작하는 40 B 의 `struct pmap` 이 있는 것이 같고(새 `pmap_srmmu.o` 는 따로), `-M` 출력의 136 은 그 안에 듭니다. 디버그 기호가 달라진 객체의 수와 달라진 글은 세어 기록하고 판정에는 쓰지 않습니다.
3. **07 기록**(`scratch/p1030/write1030.py`): 새 파일 둘(644), `pmap.h`, PROVENANCE 두 행 더함 + `pmap.h` 행의 글·해시 고침, MODIFICATIONS 세 행 더함(`pmap.h` 의 바뀜 포함), README 46 번 항목 끝 한 문장, 근거 노트 `06_reconstruction/evidence/sparc-pmap_srmmu_simple_lock.md`. 새 둘의 출처는 `authored`(1029.5 의 재기). 고지를 새로 넣을 것은 없습니다: H 는 NeXT 머리 파일을 포함할 뿐이고 그 글은 공개하지 않습니다. 다만 잠금 함수 셋의 코드가 그 머리 파일(경로·해시)에서 온다는 것을 PROVENANCE 와 머리말에 적습니다.
4. **되돌린 나무**: 새 도구 `pre1030_tree.py` 와 `pre1030.json`(옛 `pmap.h` 의 바뀐 줄, 옛 PROVENANCE 행, 앞뒤 해시). 결과의 `07_kernel` 이 §1030 전과 모든 파일에서 같아야 합니다(마지막 커밋과 견줌). `pre1020_tree.py` 는 고치지 않고 그 나무 안에서 그대로 돕니다.
5. **`stage_sparc.py`**: `--plan 1030`(`SPARC_C` 둘, `PS1030`, `STAGE_1028`, `precheck_1030`: 다른 파일은 `pmap.h` 하나, 더한 파일 둘, 해시·출처). 관문은 먼저 `pre1030_tree.py` 나무로 옮겨 가서 앞의 것을 모두 그대로 만들고 `sparc1028` 을 더합니다. 시험 `test_precheck_1030`.
6. **전체 재컴파일** `m3p1030-cc`: 2 와 같은 584 줄(접두 `V1030__`, 열쇠 S4_060·S4_061), 정식 `m3p1030-stage` 에서.
7. **반영 비교**(새 도구 `m4_sparc_sptadopt.py compare`, 두 번 같음): 정식 스테이지와 탐침 스테이지의 내용이 같음, 두 run 의 293 객체와 로그 584 이 바이트까지 같음, 2 의 판정 모두, 문서 행, `__bss` 있는 객체 집합 38 그대로, 관문. 하나라도 거짓이면 받아들이지 않습니다.
8. **시험·회귀·검증**: 새 도구 시험, stage 시험(§1030·§1020 을 되돌린 나무), 회귀 115(§1030 을 되돌린 뒤 `tree1028.py` 를 그대로; 출력 자리는 새로) + §1030 만 되돌린 나무에서 `ntadopt`·`faadopt`·`clmadopt`·`srmadopt` 의 `compare` = 119, 독립 검증 `scratch/p1030/verify1030.py`, 앞 검증기 `verify1029.py`.

### 1030.3 예측
- 스테이지 945·replaced 73·added 63. 관문 93. RUN 584·EXPECT 293. `SPARC_C` 103. PROVENANCE 1,400·MODIFICATIONS 960 줄. M4 장부 652 → **676** = OBJECT_MATCH 604(+24) + CBI 72. 남은 M4 364 항목·81,388 B, 조각 B 는 21,732 B(P1·x1 과 P7 의 머리).
- 138 객체는 디버그 기호 말고는 같음(크기와 `stats` 의 자리가 그대로이고 나머지 칸을 쓰는 글이 없음). 예측일 뿐이고 2 의 비교로 정합니다.
- `verify1029.py`: BAD 는 "plan … D367 last" 와 "git …" 둘(커밋됨, 새 경로).

### 1030.4 하지 않는 것
- 링크·부팅·커밋·푸시. 앞 도구·기록 변경(`stage_sparc.py` 와 그 시험에 새 계획을 더하는 것은 예외). S·H 의 코드 변경. 다른 파일의 선언 맞추기. 잠금 칸을 `simple_lock_data_t` 로 하는 일(p06 이 맞은 형은 `int`; P1 을 쓸 때 다시 볼 것). P1·x1·P7. x86 전체 재빌드.
- SunOS·Linux 글을 보는 일(D237·D055).

### 1030.5 codex 교차검토(코딩 전, 2026-12-19, 읽기 전용, 물음 8)와 제 확인
확인 도구: `scratch/p1030/check1030codex.py`(객체의 기호·명령 줄·머리 파일), 스테이지 전체를 훑은 이름 찾기, 원문 다시 열기.

| codex 주장 | 제 확인 | 판정 |
|---|---|---|
| 1. 수는 맞음. 다만 읽는 객체는 136 이 아니라 138: `kalloc.o`·`ns_timer.o` 는 `-M` 줄이 없어 빠짐 | 모든 객체의 디버그 기호에서 `pmap_p810_pad` 를 셈: 138, 그 가운데 `-M` 에 없는 것이 바로 그 둘 | ✅ **계획의 잘못**. 138·153 으로 고침 |
| 1-2. 그 둘의 `-M` 줄을 더해 586 줄로 할 것 | 디버그 기호가 같은 것을 알려 주고, 줄을 더하면 앞 run 의 줄과 달라짐 | ❌ 줄은 더하지 않음(584). 집합은 디버그 기호로 정함 |
| 2. 머리에서 남길 것과 버릴 것; `kernel_map`·`page_size`·`page_mask` 의 선언은 겹침; 머리 파일은 처음엔 그대로 | `vm_kern.h`·`vm_param.h` 의 같은 선언, `decl1030.py` 의 목록(안 쓰는 것은 탐침 장치뿐) | ✅ 세 선언을 뺌 |
| 2-2. 잠금 머리는 `mach/sparc/vm_types.h:113` 을 거쳐도 들어오고, `DRIVERKIT` 때문에 `MACH_SLOCKS` 가 켜져 `kern/lock.h` 의 빈 매크로는 쓰이지 않음 | 세 파일을 열어 봄 | ✅ 1029.4 의 "빈 매크로가 끼어들 수 있음" 은 이 설정에서는 일어나지 않음. 글에는 영향 없음 |
| 3. `struct pmap` 은 이미 40 B; 이름이 겹치는 곳은 없음(`rpc/pmap_prot.h` 의 `struct pmap` 은 `KERNEL` 이면 빠짐) | 138 객체 모두 `s40`; 스테이지의 .c·.h·.s·.m 전체에서 태그·칸·매크로 이름을 찾음: `i386/pmap.c` 의 `sizeof` 뿐; `pmap_prot.h` 63–77 | ✅ **계획의 "크기 변화" 는 잘못**. 고침 |
| 4. `strict_view`·`view_no_serial` 은 그대로 쓸 수 없음(공통 기호를 빼고, `__data` 만, 같은 이름 둘이면 멈춤); 차례는 따로 적을 것; 명령은 모두 `LC_SEGMENT`+`LC_SYMTAB` | `m4_sparc_ckd.py` 71–82, `m4_sparc_srmadopt.py` 의 단언, 같은 이름이 여럿인 객체 9 | ✅ 새 규칙을 새 도구에 씀 |
| 5. 관문: 작업 폴더를 절대 경로로 한 뒤 옮길 것; 출처 경로는 저장소 기준이라 그대로; `reboot.h` 는 커밋에 없으니 되돌린 나무의 견줌에서 따로 볼 것 | `cmd_gates`·`cmd_stage`·`pre1020_tree.make` 를 읽음 | ✅ 받아들임. 모듈 캐시 걱정은 실제 파일과 사본이 같은 글이라 영향 없음 |
| 6. `ntadopt` 은 스테이지 목록의 07 파일을 지금 파일과 다시 견주므로 실제 나무에서는 실패함; 회귀 출력 자리는 이미 차 있음 | `m4_sparc_ntadopt.py` 의 `stage_ok` 줄, `scratch/p1028/regress/` | ✅ 넷 모두 §1030 만 되돌린 나무에서; 출력은 `scratch/p1030/regress/` |
| 7. `verify1029.py` 의 BAD 는 정확히 둘 | 직접 돌림: 34/36, "D367 last" 와 "git" | ✅ |
| 8. `authored` 가 맞음; 잠금 함수 셋이 NeXT 머리 파일에서 온다는 것을 경로·해시로 적을 것; `pmap.h` 의 설명과 행 | `simple_lock.h` 1–68, PROVENANCE 1277 행 | ✅ 위 3 에 더함 |

### 1030.6 결과(2026-12-19): **받아들임**
- **글**: n01 한 번에 컴파일되었고 두 파일 모두 원본과 맞았습니다(`scratch/p1030/iter/n01/`). 디버그 기호를 뺀 모든 것이 §1029 p06 의 객체와 같습니다(공통 기호 포함).
- **07**: `sparc/src/machdep/sparc/` 에 `pmap_srmmu.c`(20 함수, 7,672 B, 자료 1,260 B)·`simple_lock.c`(4 함수, 92 B)를 더했습니다(둘 다 `authored`, OBJECT_MATCH). `pmap.h` 의 `struct pmap` 은 자리만 채운 배열 대신 실제 칸으로 적었습니다. 크기는 전과 같이 40 B 이고, 원본의 `_pmap_init`(zinit 의 크기)·`_pmap_create`(지우는 크기)도 40 입니다. PROVENANCE 1,400·MODIFICATIONS 960 줄, README 46 번 항목 한 문장, 근거 노트 `06_reconstruction/evidence/sparc-pmap_srmmu_simple_lock.md`.
- **`pmap.h` 를 바꾼 영향**(앞 객체 291 을 모두 다시 컴파일해 견줌): `struct pmap` 을 읽는 138 은 디버그 기호만 달라졌고 머리 낱말·구역 바이트·재배치·나머지 기호와 그 차례가 같습니다. 나머지 153 과 앞 로그 580 은 바이트까지 같습니다.
- **스테이지·관문**: 945·replaced 73·added 63(manifest 98169144), 관문 93 모두 참(`sparc1020`·`sparc1023`·`sparc1026`·`sparc1028` 은 §1030 을 되돌린 나무에서).
- **전체 재컴파일** `m3p1030-cc`: RUN 584·EXPECT 293, 상태 모두 0. 글 탐침 run `m4p1030-sparc-n01` 과 `run.json`(run 이름·시각·스테이지 경로)만 다르고 나머지는 파일째 같습니다.
- **M4 장부 652 → 676** = OBJECT_MATCH 604 + CODE+BSS_INFERRED 72. 남은 M4 는 364 항목·81,388 B, 조각 B 는 21,732 B(P1+x1 21,504 B 와 P7 의 머리 228 B)입니다.
- **도구의 조건 둘을 결과를 본 뒤 고쳤습니다.** 첫 판정은 "받아들이지 않음" 이었고, 거짓인 것은 `texts_ok`·`runs_equal` 과 그에 딸린 `units_ok` 였습니다. 객체를 원본·p06·앞 run 과 견주는 검사는 그때도 모두 참이었고 결과가 같습니다(`scratch/p1030/before-amend/`). ① `pmap.h` 의 권한을 644 로 요구했는데 이 파일은 전부터 664 입니다(새 파일 둘에만 644 를 요구). ② 두 run 의 출력이 모두 같아야 한다고 했는데 `run.json` 은 run 이름과 시각을 담아 늘 다릅니다(이 파일만 빼고, 다른 파일이 하나라도 다르면 거절).
- 시험을 쓰면서 규칙 하나를 더 좁혔습니다: 지역 정적 이름의 번호를 떼고 견줄 때, 번호가 있던 이름과 없던 이름을 같다고 보지 않게 했습니다. 판정은 그대로입니다.
- **제 잘못**: ① 1030.5 에 적은 계획의 잘못 셋(읽는 객체 수, "크기 변화", 잠금 머리의 자리). ② 위 조건 둘. ③ 첫 전체 실행에서 스테이지 경로를 빠뜨려 멈췄습니다(run 이름은 쓰이지 않음). ④ 독립 검증기의 첫 실행에서 `pmap.h` 검사의 칸 수를 8 로 잘못 적어 BAD 하나가 났습니다(칸은 아홉: 4 B 여덟과 8 B 하나; 검사를 고침).
- 기록: `m4-sparc-sptn-1030-20261219.json`(글 탐침, 582bfd57), `m4-sparc-spt-adopt-20261219.json`(반영, 199518ff); 둘 다 비교 두 번 같음.

### 1030.7 검증
- 시험: stage 101(§1030·§1020 을 되돌린 나무)과 1(실제 나무), 고지 8, 탐침 도구 12·11, 반영 도구 7·7·10·12 모두 통과.
- 회귀: 115/115(§1030·§1020·§1028·§1026·§1023 을 되돌린 나무). `ntadopt`·`faadopt`·`clmadopt`·`srmadopt` 의 `compare` 는 §1030 만 되돌린 나무에서 `stage_sparc.py` 해시만 빼고 기록과 같음. 모두 119. 되돌린 나무의 07 은 커밋 486c8e5f6 의 1,019 파일과 같습니다.
- 독립 검증 `scratch/p1030/verify1030.py` 41/41. 앞 검증기 `verify1029.py` 34/36(BAD 둘은 예측대로: D367 마지막, git 경로).
- 하지 않은 것: 링크·부팅, 커밋·푸시, x86 전체 재빌드(§1020 뒤의 남은 일).
- **다음 제안(사용자 결정)**: §1030 의 커밋, 그 뒤 조각 B 의 마지막 큰 묶음 P1+x1(pmap, 21,504 B)의 바이트 탐침(§1031).

## 1031. M4-SPARC-99 — D369: 조각 B 의 P1·x1 [0xf009c0a8, 0xf00a14a8) 21,504 B(pmap 본체)의 바이트 탐침(코딩 전 계획, 2026-12-19; 07 불변, 실기 컴파일만; §1029 꼴)

### 1031.1 사실(python; `scratch/p1031/facts1031.py` → `_facts.out`, `facts1031b.py` → `_factsb.out`, `gen1031.py` → `_gen.out`, 명령은 `scratch/p1029/dis_p1.py` → `_dis.out`)
- 이어진 58 함수(모두 이름 있음, 모두 외부), 5,376 명령, 텍스트 21,504 B, `__data` [0xf0117b08, 0xf0118d78) 4,720 B. `__bss`·갈래표·포인터 낱말·`unimp`·특권 명령은 없습니다. 몸 둘로 봅니다(§1024):
  - **P** `_pmap_allocate_mapping`–`_pmap_print_info`: 20,688 B, 52 함수, 자료 전부.
  - **X** `_pmap_attribute`·`_get_context`·`_pmap_vacflush`·`_add_pool`·`_del_first_pool`·`_del_any_pool`: 816 B, 6 함수, 자료 없음.
- 자료: `_level3_only`(0 인 낱말)와 글 164 개뿐입니다(마지막 글은 +4,719 에서 끝남). 글의 차례는 함수의 차례와 같습니다.
- **`_pmap_print_info`(5,592 B)**: 앞은 `pmap_var_info` 일 때의 `printf` 19 개, 그 뒤 25 명령짜리 똑같은 꼴이 51 번 되풀이됩니다(주소 칸을 가리면 한 가지뿐). 글이 두 벌이고 기계어의 `printf` 호출은 하나입니다(두 갈래가 호출에서 합쳐짐; 1031.4): 수가 0 이고 `pmap_func_info0` 이면 0 을, 수가 0 이 아니고 `pmap_func_info1` 이면 그 수를 찍습니다. 매크로 하나로 봅니다. `_pmap_page_table_entry`·`_pmap_activate` 뒤에는 `pmap_opt_info` 일 때 둘을 더 찍습니다. 이 글들이 `struct pmap_info` 의 +48…+256 칸 이름을 모두 정합니다(+76 은 `pmap_page_table_entry_act`, +152 는 `pmap_activate_act`).
- 공통 기호 22(모두 이 구간이 쓰거나 §1030 의 `pmap_srmmu.c` 가 씀): `_pmap_info` 264, `_tmp_maps` 64(60 B 를 8 로 올림), 머리 여덟(`_kseg_active` 등) 16, 나머지는 8(원본의 다음 기호까지 16 인 `_garbage_zone`·`_pg_desc_tbl` 은 다음 것이 16 맞춤이라 그럼). 어느 파일이 정의했는지는 바이트가 정하지 않습니다.
- 구조체는 §1030 의 것 그대로입니다. 새로 정해진 것:
  - `pg_desc` +16 은 낱말이 아니라 **바이트**입니다(비트 0 바뀜, 비트 1 읽음). 앞 12 B 는 `pv_entry`(12 B; `_pmap_init` 의 zinit 12)와 같은 꼴입니다: +0 next, +4 pmap, +8 윗 24 비트 = 가상 쪽 번호.
  - `tmp_maps` 는 12 B 짜리 다섯: {표 설명자, 가상 주소, 잠금}. `_pmap_copy_page` 는 0·1 번(잠금은 1 번), `_pmap_zero_page` 는 2 번, `_copy_to_phys` 는 3 번, `_copy_from_phys` 는 4 번.
  - `_pmap_init` 의 zinit: pmap 40 B(1,000×16), pv_entry 12 B(120,000 = 윗 낱말과 192), pool 32 B(4,000×16), garbage 12 B(1,500×16).
- 잠금은 `mach/sparc/simple_lock.h` 의 `static __inline__` 함수가 펼쳐진 꼴입니다(잠금 칸을 다시 읽는 안쪽 고리와 `_simple_lock_try`). 07 의 `struct pmap` 의 잠금 칸은 `int` 이므로 탐침에서는 형을 바꾸어 부릅니다.
- 원본의 특이한 점(그대로 둠): `_pmap_change_prot` 은 항목이 유효하지 않으면 잠금을 풀지 않음(spl 은 되돌림); `_pmap_expand` 는 `pte in l1` 의 `panic` 뒤에는 빈 항목의 갈래로 이어지고, `pte in l2` 뒤와, 단계 2 만 달라고 한 보통의 출구(+376)에서는 spl 을 되돌리지 않고 나감(1031.4); `_pmap_remove` 는 이어진 쪽을 한 항목으로 보고 `pv` 를 쪽마다 지움; `_pmap_check_page_attrib` 의 단계 3 이 아닌 경우의 `panic`.
- `_pmap_page_protect` 의 switch 꼴(1·5 는 복사 때 쓰기, 7 은 아무것도 안 함, 그 밖은 모두 지움)과 빈 함수 넷(`_pmap_deactivate`·`_pmap_copy`·`_pmap_update`·`_pmap_pageable`)은 Mach 의 여느 pmap 과 같은 짜임입니다. **이름 40 개는 Darwin 0.1 i386 `pmap.c` 에도 있습니다**(§1024). 글은 원본 바이트에서 쓰고, 지지된 뒤에 §1019 의 도구로 참조 글 모두와의 닮음을 재어 고지가 필요한지를 사용자에게 여쭙니다.

### 1031.2 방법
1. 새 도구 `10_tools/reconstruction/m4_sparc_pmap.py`: `m4_sparc_spt.py` 에서 단언 치환으로 만듭니다(앞 도구 불변). 바탕 스테이지 `m3p1030-stage`(945 파일, 98169144, §1030 기록 199518ff 에 고정).
2. 후보: 공통 머리 하나와 몸 P·X. 유닛 셋: `pmap`(P)·`pmap_pool`(X)·`pmap_whole`(P+X). 자리 `src/machdep/sparc/`, 파일 이름은 가칭. 머리의 구조체는 07 `pmap_srmmu.c` 의 것을 그대로 옮기고(이름이 같은 칸은 같은 이름), 새로 안 칸만 더합니다.
3. 실기 run `m4p1031-sparc-pNN`(명령 6), 앞뒤 도구 지문, 최대 30 번. 여러 함수의 여러 꼴을 한 번에 견주는 진단 run(§1029 의 `diagm.py` 꼴)은 따로 세고 후보로 쓰지 않습니다.
4. 관문은 §1029 의 것에서 다음만 바뀝니다: 이름 없는 자료 없음; 자료 정의는 `_level3_only` 하나; 제 공통 기호 22 개의 이름과 크기.
5. 판정: 모두 `supported`(OBJECT_MATCH)만 합격. 다 맞지 않으면 맞은 함수의 수와 남은 차이를 그대로 적고, 안 맞는 글을 지지됨으로 적지 않습니다.
6. 꼴: F2(P | X), J(P+X). 예측: **둘 다 지지**(X 에 자료가 없고 모든 함수가 4 바이트 맞춤). X 가 §1030 의 `pmap_srmmu.c` 앞에 붙어 있었을 가능성도 같은 까닭으로 바이트가 가리지 못할 것이나, 이번에는 시험하지 않습니다.
7. 시험 `test_m4_sparc_pmap.py`, 비교 두 번, 독립 검증 `scratch/p1031/verify1031.py`, 앞 검증기는 `verify1030.py` 하나. **예측 BAD 둘**(39/41): "plan 1030.1-1030.7 once; D368 last" 와 git 경로 집합(§1030 은 커밋됨, 새 도구·기록이 생김).

### 1031.3 하지 않는 것
07·앞 도구·앞 기록 변경, 받아들임, 링크·부팅, 푸시는 하지 않습니다. P7 은 다루지 않습니다. SunOS·gpl·linux 글은 열지 않습니다. 참조 pmap 글은 지지되기 전에는 베끼지 않습니다.

### 1031.4 codex 교차검토(코딩 전, 2026-12-19, 읽기 전용, 물음 8)와 제 확인 — 근거는 `scratch/p1031/check1031codex.py` → `_check1031codex.out`(원본 명령 낱말과 스테이지 파일)
| codex 주장 | 제 확인 | 판정 |
|---|---|---|
| 1. 되풀이되는 25 명령 꼴마다 `printf` 호출은 하나(글은 두 벌) | 호출 74 = 19+51+4, +372…+471 에는 +464 하나 | ✅ **계획의 잘못**. 고침 |
| 1-2. `_pmap_expand` 는 단계 2 를 달라고 한 보통의 출구에서도 spl 을 되돌리지 않음 | +376 `be ->696` 이 +688 의 `_spln` 을 건너뜀 | ✅ **계획에서 빠짐**. 더함 |
| 1-3. `_pmap_change_prot` 은 찾은 결과가 0 인지 보지 않음 | +96–108 | ✅ |
| 1-4. 수·크기·자료·공통 기호·구조체는 맞음; 공통 기호의 크기와 누구 것인지는 가정 | `_factsb.out`, 기호 간격 | ✅ 이미 그렇게 적음 |
| 2. 함수 아홉의 흐름(캐시가 맞으면 단계를 보지 않고 돌아감; `_pmap_enter_dev` 의 되돌아가는 곳 셋; `_pmap_move_page` 는 지운 뒤에 항목을 다시 읽음 등) | 해당 명령을 다시 읽음; +700 의 `b ->116` 은 +112 의 명령을 지연 슬롯으로 옮긴 것이라 실제 자리는 112 와 같음(두 낱말이 같음) | ✅ 첫 후보의 꼴로 씀. 맞는지는 컴파일로 정함 |
| 3. 고리의 모양은 `duplicate_loop_exit_test`·`scan_loop` 에서 옴 | GCC 글은 다시 열지 않음. 결과를 컴파일해 보면 드러남 | ⏭ 근거로 쓰지 않음 |
| 4. `_pmap_remove` 의 8 바이트 간격은 레지스터가 모자라 내보낸 자리이며 64 비트 변수나 `register` 의 증거가 아님; 주소를 쓰는 것은 −16 하나 | 자리 −12·−16·−20…−52, `add %fp,-16` 하나뿐 | ✅ 자리는 확인. 까닭은 컴파일로 봄 |
| 5. `VA(va)` 비트 필드로 충분; `_pmap_expand` 의 단계 2 번호는 레지스터에서 계산 | `_pmap_expand` +380–392 | ✅ |
| 6. 잠금: 머리의 `locked` 는 `volatile`; `int` 칸은 형을 바꾸고 `tmp_maps` 의 칸은 `simple_lock_data_t` 로 | `simple_lock.h` 20–30·42–67, 1030.5 의 확인 | ✅ |
| 7. 선언: `physmax` `u_int`, `physmaxpfn` `int`(견줌은 부호 없음), `vm_alloc_from_regions` 는 머리 파일에 단수형만 있음 | `srmmu_init.c` 97–137, `vm/pmap.h` 213–219, `vm_mem_region.c` 45–113; 원본의 견줌은 모두 `bcc` | ✅ |
| 8. `_master_cpu` 는 이름뿐 아니라 크기도 볼 것; X 는 텍스트만; 옛 계획 번호·함수 수·표 검사를 바꿀 것; 예측한 BAD 는 이름으로 볼 것 | 도구의 `others_ok` 는 이름만 봄; §1030 의 객체에서 크기는 모두 8 | ✅ 새 도구는 크기 8 도 봄 |
| 8-2. 오류 글이 있으면 바이트가 같아도 떨어지니 따로 적을 것 | `summ` 이 STDERR 를 따로 찍음 | ✅ 이미 그러함 |

### 1031.5 관문 고침(결과를 본 뒤의 변경임을 밝힘)

p04 에서 58 함수와 `__data` 는 모두 맞았고 `text_refs_ok` 만 거짓이었습니다. 걸린 낱말은 하나, 텍스트 자리 592(`0xf009c2f8`, `_pmap_bootstrap`+428) 의 `sethi %hi(0xf0000000),%o0` 입니다.
- 관문은 "커널 상 범위 [0xf0000000, 0xf0160000) 에 드는 `sethi` 값은 모두 주소" 로 봅니다. 여기서는 값이 범위의 첫 값과 같은 상수 `VM_MIN_KERNEL_ADDRESS`(`mach/sparc/vm_param.h:50`) 입니다.
- 원본의 근거: 바로 다음 명령이 그 레지스터를 그대로 저장하는 `st %o0,[%i2]` 이고 하위 부분(`or`·`%lo`) 이 없음; 옆의 `sethi 0xff000000` 도 같은 꼴(`VM_MAX_KERNEL_ADDRESS`); 가장 낮은 구획은 0xf0002000. 그 주소에는 절대 기호 `__mh_execute_header` 가 하나 있으나, 기호의 주소라면 하위 부분 명령이 붙습니다(`scratch/p1031/const592b.py`).
- 고침: 도구에 `CONST_SETHI = {0xf009c2f8: 0xf0000000}` 을 두고 그 낱말만 "재배치가 **없어야** 함" 으로 바꿉니다. `original_ok` 가 위 근거를 원본 바이트로 다시 확인합니다. 다른 낱말의 규칙은 그대로입니다. p04 는 다시 컴파일하지 않고 같은 출력으로 비교만 다시 합니다(이전 비교는 `cmp/p04-before5.json`).

### 1031.6 결과(2026-12-19) — **p04: 세 유닛 모두 `supported`(OBJECT_MATCH), 58 함수 전부 일치. 꼴 F2·J 모두 지지**
- 기록 `09_validation/reconstruction/m4-sparc-pmap-1031-20261219.json`(3e6003a8), run `m4p1031-sparc-p04`, 글 `scratch/p1031/iter/p04/parts/{head.c,P.body,X.body}`. 비교 두 번 같은 결과. 시험 `test_m4_sparc_pmap.py` 11/11, 독립 검증 `scratch/p1031/verify1031.py`.
- **나눔은 바이트가 정하지 못합니다.** 나눈 꼴(F2: `pmap` + `pmap_pool`)과 합친 꼴(J) 둘 다 지지됩니다.
- 반복 넷(한도 30): 자리와 무관하게 견준 함수 수는 p01 40, p02 49, p03 50, p04 58. 진단 run 11 개(하나는 글 잘못으로 컴파일 실패)는 후보로 쓰지 않았습니다.
- 바이트가 정한 글의 꼴:
  - `_pmap_map`: **끝 주소를 돌려줍니다**(`return (end)`). 원본에서 `end` 가 처음부터 반환 레지스터에 있는 까닭이며, 이것 없이 시험한 꼴은 모두 레지스터가 달랐습니다. 07 에서 보이는 호출 자리는 값을 쓰지 않습니다.
  - 설명자를 담은 작은 구조체를 **값으로** 넘깁니다. 받는 쪽 넷(07 `pmap_srmmu.c` 의 `_set_pte`·`_update_pte`·`_set_invalidpte`·`_set_pte_modref`)은 지금 포인터로 적혀 있으나, 값으로 받고 필드를 바로 쓰면 텍스트와 재배치가 똑같습니다(진단 `byval3`; 지역 포인터를 두면 함수마다 4 B 늘어남).
  - `_is_ptes_contiguous` 는 `||` 셋인 조건 하나, `_pmap_getpte`·`_pmap_move_page` 는 옮긴 뒤 한 번 더 마스크, `_pmap_enter_dev` 는 옛 항목의 쪽 번호를 먼저 읽음, `_pmap_page_table_entry` 는 단계마다 표·번호 변수 한 쌍, `_pmap_copy_on_write` 는 검사가 끝에 있는 `goto` 고리, `_pmap_activate` 는 `kernel_privilege`(76) 를 씀.
- **출처**: 참조 6,001 파일과 견주어 P 의 짧은 함수들이 Darwin 0.1 `machdep/i386/pmap.c` 의 옮긴 글 수준입니다(`_pmap_page_protect` 0.912, `_pmap_enter_shared_range` 0.83, `_pmap_extract` 0.779, `_pmap_enter_range` 0.74, `_pmap_destroy` 0.695; `_pmap_reference` 는 ppc 쪽 0.671). 24 토큰 이상 같은 줄도 있습니다(Darwin i386, NeXTMach `next/pmap.c`). `_pmap_collect`(0.634) 의 짝은 무관한 파일입니다. 큰 SRMMU 함수는 어느 참조와도 가깝지 않습니다. **받아들일 때 이 파일에는 원천 고지가 필요합니다.**
- **내 잘못과 고침**: (1) 관문을 결과를 본 뒤 고쳤습니다(1031.5; 낱말 하나, 원본 근거 있음). (2) 값 전달 진단의 첫 run 은 이름이 겹쳐 컴파일되지 않았습니다. (3) 독립 검증의 첫 실행은 무조건 분기 뒤에도 레지스터 값을 이어 가 하위 부분 두 자리(`_pmap_remove_all`+532, +544)를 잘못 짚었습니다. 원본 명령을 보고 검증기를 고쳤습니다. 같은 검증기의 "그 낱말에 재배치 없음" 검사도 짝(PAIR) 항목의 값을 자리로 세어 고쳤습니다(이제 34/34). 앞 검증기 `verify1030.py` 는 예측한 둘만 BAD(39/41)입니다.
- **받아들일 때 정할 것**: 나눔(F2·J), 구조체 인자의 형을 값으로 통일할지, 원천 고지, 공통 기호 22 개를 어느 파일이 정의하는지. 07·장부는 그대로입니다(676).

## 1032. M4-SPARC-100 — D370: §1031 p04 의 pmap 본체를 SPARC 덮어쓰기 새 파일 `pmap.c` 하나로 07 에 반영하고 `pmap_srmmu.c` 의 네 함수를 값 인자로 맞춤(코딩 전 계획, 2026-12-19; 실기는 컴파일만; §1030 꼴)

### 1032.1 사실(python; `scratch/p1032/facts1032.py` → `_facts.out`)
- 새 파일(D370, J): `src/machdep/sparc/pmap.c`, 58 함수, 텍스트 [0xf009c0a8, 0xf00a14a8) 21,504 B, 자료 [0xf0117b08, 0xf0118d78) 4,720 B(`_level3_only` 와 글줄 164), 제 공통 기호 22. 07 과 바탕 스테이지에 `machdep/sparc/pmap.c` 는 없습니다(다른 구조의 `i386`·`m68k`·`ppc` 것만 있음). 파일 이름은 가칭입니다.
- 바탕: `m3p1030-cc`(584 RUN·293 EXPECT, 마지막 `V1030__S4_061__simple_lock.o`, cmd d71e6fe2), `m3p1030-stage`(945·replaced 73·added 63, 98169144), 관문 93, `SPARC_C` 103, `stage_sparc.py` 8e673eeb, 그 시험 c4a015d1, PROVENANCE 1,400(dd337030)·MODIFICATIONS 960(044cdebe) 줄, README 6bdff6e3, `pmap_srmmu.c` 29c8ad0f.
- 새 외부 이름은 `_master_cpu` 를 빼고 81(함수 58·자료 1·공통 22)이며 바탕 293 객체의 정의·공통 기호와 겹치지 않습니다. 제 공통 기호 22 는 모두 이 글 안에서 쓰입니다. 이 글이 부르지만 지금 어느 객체도 정의하지 않는 이름은 `_contexts`·`_econtig`·`_kernel_pmap` 셋입니다(원본에는 있음; 링크할 때의 남은 일).
- **`pmap_srmmu.c`(07 에 이미 있는 파일을 고침)**: 부르는 쪽(새 `pmap.c`)은 설명자 구조체를 값으로 넘깁니다. 진단 `byval3`(1031.6)에서 네 함수가 값으로 받고 필드를 바로 쓰는 글은 텍스트·재배치가 지금과 같았습니다. 바뀌는 객체는 `pmap_srmmu.o` 하나이고 디버그 기호만 달라질 것으로 봅니다.
- 이 바꿈은 §1030 의 스테이지를 지금의 07 로는 다시 만들 수 없게 합니다(§1030 이 `pmap.h` 로 한 것과 같은 일).
- 머리 `vm/pmap.h:136` 은 `#if OLD_VM_CODE` 갈래에서 `vm_offset_t pmap_map()` 을 선언합니다(이 빌드의 `generated/old_vm_code.h` 는 1). 1031.6 의 "끝 주소를 돌려줌" 과 맞습니다.
- **원천**(1031.6 의 재기를 원문과 나란히 봄): `_pmap_page_protect`·`_pmap_enter_shared_range`·`_pmap_extract`·`_pmap_clear_modify`·`_pmap_clear_reference`·`_pmap_enter`·`_pmap_destroy`·`_pmap_reference`·`_pmap_allocate_mapping` 이 Darwin 0.1 `machdep/i386/pmap.c` 의 같은 이름 함수와 가깝고, `_pmap_enter_range` 는 그 `pmap_enter_shared_range` 의 고리와 가깝습니다. 측정 기준에는 못 미치지만 글을 나란히 보면 부분이 닮은 함수가 다섯 더 있습니다(1032.5): `_pmap_attribute`·`_pmap_check_page_attrib`·`_pmap_remove_all`·`_pmap_is_modified`·`_pmap_is_referenced`. `_pmap_reference` 는 ppc 쪽(0.671)이 i386 쪽(0.652)보다 조금 높게 나왔으나 두 글의 이 함수는 같은 꼴이므로 i386 하나로 적습니다. `_pmap_page_protect` 는 NeXTMach `next/pmap.c` 의 것(0.895)과도 거의 같습니다. Darwin i386 파일의 고지는 APSL(1–23 줄)과 NeXT 1992(25–34 줄)입니다.
- 다른 파일의 선언과 다른 곳(바이트가 맞은 글이므로 그대로 두고 근거 노트에 적음): `srmmu_init.c` 의 `struct pmapinfo`(20 B)와 `u_int context_table`, `swift.c` 의 `struct ptinfo *pmap_page_table_entry()`; `trap.c` 는 `pmap_getpte` 의 셋째 인자로 `u_int` 의 주소를 줌(여기서는 `struct ptentry *`; 선언 `void` 는 같음); `pmap_srmmu.c` 의 `struct pgdesc` 는 첫 세 칸을 펼쳐 적고(여기서는 `struct pv_entry`) `struct pmap_info` 의 0x30–0xbf 는 `pi_calls0[36]` 임(여기서는 이름 서른여섯). 두 글의 구조체 크기는 모두 같습니다(`pgdesc` 20, `pmap_info` 264 등; 디버그 기호에서 읽음).

### 1032.2 방법
1. **n01 글**(`scratch/p1032/make_n01.py`): `pmap.c` = Darwin 고지 둘(원문 그대로) + `Modified` 줄 + 제 머리말(가까운 함수 이름을 적음) + p04 공통 머리에서 쓰는 선언만 + P 몸 + X 몸(바이트 그대로). `pmap_srmmu.c` = 지금 글에서 네 함수의 인자와 그 쓰임, 구조체 위 설명, 머리말 한 문단만 바꿈(코드 줄은 `byval3` 의 글과 같아야 함). 고치는 데 세 번(n01–n03)까지만 씁니다.
2. **글 탐침 = 전체 run 을 07 을 고치기 전에 한 번**: 스테이지 `m4p1032-nNN-stage`(m3p1030-stage 에서 `pmap_srmmu.c` 를 바꾸고 `pmap.c` 를 더함), run `m4p1032-sparc-nNN`(바탕 584 줄 + 두 줄 = RUN 586·EXPECT 294).
   - 새 객체: `m4_sparc_pmap.py` 의 관문·자료 검사·`judge` 를 `pmap_whole` 규격으로 돌려 `supported`, p04 의 `pmap_whole` 객체와 머리 값·절·재배치·기호가 같음(번호는 떼고), 빠질 수 있는 공통 기호는 `_master_cpu` 하나, 제 공통 기호 22 는 크기까지 그대로.
   - `pmap_srmmu.o`: 바탕 객체와 디버그 기호 말고는 모두 같음(§1030 의 `code_view`), 그리고 §1029 규격으로도 `supported`.
   - 나머지 292 객체는 파일째, 로그 584 개는 모두 바탕과 같음.
3. **07 기록**(`scratch/p1032/write1032.py`): `pmap.c`(644), `pmap_srmmu.c`, PROVENANCE 한 행 더함(`authored+darwin01`) + `pmap_srmmu.c` 행의 글·해시 고침, MODIFICATIONS 두 행, README 46 번 항목 끝 한 문장, 새 근거 노트 `06_reconstruction/evidence/sparc-pmap.md`. 앞 노트(`sparc-pmap_srmmu_simple_lock.md`)는 §1030 기록이 해시로 묶고 있으므로 **고치지 않습니다**(1032.5).
4. **되돌린 나무**: 새 도구 `pre1032_tree.py`·`pre1032.json`. 결과의 `07_kernel` 은 커밋 ffb8972bd 가 담은 1,021 파일과 모두 같아야 하고, 커밋에 없는 파일(`reboot.h` 와 공개하지 않는 머리 파일들)은 지금 나무의 것과 같아야 합니다. `pre1030_tree.py` 는 고치지 않고 그 나무 안에서 그대로 돕니다.
5. **`stage_sparc.py`**: `--plan 1032`(`SPARC_C` 하나, `PS1032`, `STAGE_1030`, `precheck_1032`). 관문은 먼저 `pre1032_tree.py` 나무로 옮겨 `sparc1030` 을 만들고, 그 안에서 `pre1030_tree.py` 나무로 옮겨 앞의 것을 그대로 만듭니다. 시험 `test_precheck_1032`.
6. **전체 재컴파일** `m3p1032-cc`: 2 와 같은 줄(접두 `V1032__`, 열쇠 S4_062), 정식 `m3p1032-stage` 에서.
7. **반영 비교**(새 도구 `m4_sparc_pmadopt.py compare`, 두 번 같음): 두 스테이지와 두 run 이 같음(`run.json` 만 다름), 2 의 판정 모두, 문서 행, `__bss` 객체 집합 38 그대로, 관문. 하나라도 거짓이면 받아들이지 않습니다.
8. **시험·회귀·검증**: 새 도구 시험, stage 시험, 회귀 119 + §1032 만 되돌린 나무에서 `sptadopt` 의 `compare` = 120, 독립 검증 `scratch/p1032/verify1032.py`, 앞 검증기 `verify1031.py`.

### 1032.3 예측
- 스테이지 946·replaced 73·added 64. 관문 94. RUN 586·EXPECT 294. `SPARC_C` 104. PROVENANCE 1401·MODIFICATIONS 962 줄. M4 장부 676 → **734** = OBJECT_MATCH 662(+58) + CBI 72. 남은 M4 306 항목·59,884 B, 조각 B 는 228 B(P7 의 머리).
- `verify1031.py`: BAD 는 "plan … D369 last" 와 "git …" 둘(커밋됨, 새 경로). `pmap.c` 는 1031 의 "none of the three units in 07" 검사의 이름 `pmap.c` 와 같으므로 git 검사가 이 까닭으로도 거짓이 됩니다.

### 1032.4 하지 않는 것
- 링크·부팅·커밋·푸시. 앞 도구·기록 변경(`stage_sparc.py` 와 그 시험에 새 계획을 더하는 것은 예외). P·X 몸의 코드 변경. 두 파일이 함께 쓰는 구조체를 새 머리 파일로 옮기는 일(정해 주는 바이트가 없음). 다른 파일의 선언 맞추기. P7. x86 전체 재빌드.
- SunOS·Linux 글을 보는 일(D237·D055).

### 1032.5 codex 교차검토(코딩 전, 2026-12-19, 읽기 전용, 물음 8)와 제 확인
확인 도구: `scratch/p1032/check1032codex.py`(→ `_check1032codex.out`), `decl1032.py`, 함수 본문 나란히 보기, 원문 다시 열기.

| codex 주장 | 제 확인 | 판정 |
|---|---|---|
| 1. 수는 모두 맞음; 장부는 기록과 맞은 범위에서 다시 셀 것 | `_facts.out`; 새 도구는 판정된 함수 이름에서 장부를 셈(§1030 과 같음) | ✅ |
| 2. 안 쓰는 매크로 넷, 앞선 태그 선언 둘, `page_size`·`page_mask` 를 뺄 것; 정의가 먼저 나오는 선언 일곱(`pmap_info`·`pg_desc_tbl`·`context_table`·`del_first_pool`·`add_pool`·`del_any_pool`·`check_pmap`)도 군더더기; `vm/pmap.h` 와 부딪치는 형은 없음 | `decl1032.py` 의 넷; 정의와 첫 쓰임의 줄을 셈(일곱 모두 정의가 먼저); `vm_param.h:138-139` | ✅ 모두 뺌. 맞는지는 컴파일과 p04 객체 비교로 정함 |
| 3. 포인터로 부르는 다른 곳은 없음 | 스테이지 전체에서 네 이름이 나오는 파일은 `pmap_srmmu.c` 뿐; `byval3` 의 두 객체와 §1030 객체가 디버그 기호 말고 같음(직접 견줌) | ✅ |
| 3-2. 부르는 쪽에 네 함수의 선언을 더하면 컴파일러가 인자 차이를 잡음 | 이 파일의 옛 꼴 선언 `void f();` 은 인자를 검사하지 않음 | ❌ 더하지 않음 |
| 4. 관문 차례는 됨; 되돌린 나무를 커밋과 "모든 파일에서 같음" 으로 보면 안 됨(`reboot.h` 가 커밋에 없음) | 07 의 1,435 파일 가운데 커밋에 든 것은 1,021 | ✅ **계획의 잘못**. 위 4 를 고침 |
| 5. §1030 의 `compare`·`Documents` 시험·`test_precheck_1030` 은 §1032 만 되돌린 나무에서; 근거 노트는 링크로 실제 파일을 읽으므로 앞 노트의 해시를 지킬 것 | `m4_sparc_sptadopt.py` 441–453: 노트의 해시를 기록에 넣고 옛 `pmap_srmmu.c` 해시가 노트에 있는지 봄 | ✅ **계획의 잘못**. 앞 노트는 고치지 않음 |
| 6. i386 파일의 고지 둘이 맞음; `_pmap_is_modified`·`_pmap_is_referenced`·`_pmap_check_page_attrib`·`_pmap_remove_all` 도 견준 것을 적을 것 | 본문을 나란히 봄: 흐름이 닮음(측정값 0.535–0.584, 기준 아래) | ✅ 머리말과 근거 노트에 적음 |
| 6-2. `_pmap_attribute` 는 ppc `pmap.c` 를 가까이 따르고 그 파일에는 다른 고지(Utah·CMU)가 있음 | 같은 함수가 i386 에도 있고 이어진 같은 토큰(17·11·8)이 두 글에서 같음. 어느 쪽이 가까운지는 재는 법에 따라 갈림: 세 측정 평균은 ppc 0.549·i386 0.481, 토큰 차례 비율은 ppc 0.476·i386 0.536 | ⚖️ 닮은 것은 사실. 같은 문장이 i386 에도 있으므로 i386 의 고지만 넣고 ppc 쪽 측정값을 근거 노트에 적음(라이선스 판단은 사용자) |
| 6-3. NeXTMach 의 `pmap_page_protect` 도 적을 것 | 0.895; Darwin i386 0.912 와 같은 글 | ✅ 근거 노트에 나란한 근거로 적음 |
| 7. `verify1031.py` 의 BAD 는 둘 | 직접 돌림: 32/34, 그 둘 | ✅ |
| 8. 파일끼리 다른 구조체 선언을 적고 크기를 확인할 것; `trap.c` 의 예는 선언이 아니라 인자의 형임 | 디버그 기호의 크기 아홉이 같음; `trap.c:342,1126` | ✅ **계획의 잘못**. 1032.1 을 고침 |
| 8-2. 의존 출력은 상태만이 아니라 내용도 볼 것, `__bss` 는 집합으로, 공통 기호는 `_master_cpu` 만 허용 | §1030 도구의 `dep_ok_text`·`bss_objects`·`same_as_p06` 이 이미 그러함 | ✅ 그대로 이어 씀 |

### 1032.6 결과(2026-12-19) — **받아들임: M4 장부 676 → 734(OBJECT_MATCH 662 + CBI 72)**
- 07: 새 파일 `sparc/src/machdep/sparc/pmap.c`(30bd8af6, 2,017 줄), 고친 파일 `pmap_srmmu.c`(7072cd05). 글은 첫 판 n01 그대로입니다.
- 글 탐침(07 을 고치기 전, run `m4p1032-sparc-n01`, 기록 `09_validation/reconstruction/m4-sparc-pman-1032-20261219.json`, 6681f970) 과 반영 run(`m3p1032-cc`, 기록 `09_validation/reconstruction/m4-sparc-pmap-adopt-20261219.json`, da431b17): 두 run 의 파일은 `run.json` 말고 모두 같고, 비교는 각각 두 번 같음.
  - `pmap.o`: 58 함수·자료 모두 일치(OBJECT_MATCH), p04 객체와 디버그 기호 말고 모두 같음(기호 차례와 공통 기호 23 포함; 머리에서 뺀 선언은 객체를 바꾸지 않음).
  - `pmap_srmmu.o`: 디버그 기호만 달라짐(1466 → 1459 개). 다시 OBJECT_MATCH.
  - 나머지 292 객체와 로그 584 개는 파일째 같음.
- 스테이지 946·73·64, 관문 94 모두 참, RUN 586·EXPECT 294, PROVENANCE 1,401·MODIFICATIONS 962 줄: 모두 예측대로.
- 되돌린 나무: 커밋 ffb8972bd 의 1,021 파일과 같고, 커밋에 없는 414 파일은 지금과 같음. 회귀 120(115 + 앞 비교 다섯) 모두 같음(도구 해시는 `stage_sparc.py` 만 다름). 시험 모두 통과(새 도구 10, stage 101+1+1).
- 독립 검증 `scratch/p1032/verify1032.py` 37/37, 앞 검증기 `verify1031.py` 32/34(예측한 둘만 BAD).
- 남은 M4: 306 항목·59,884 B. 조각 B 는 P7 의 228 B 만 남았습니다.
- **내 잘못과 고침**: (1) 계획 세 곳이 틀려 codex 교차검토 뒤 고쳤습니다(1032.5: 되돌린 나무의 비교 기준, 앞 근거 노트를 고치려던 것, `trap.c` 예). (2) `_pmap_attribute` 가 i386 글에 더 가깝다고 적었으나 재는 법에 따라 갈려 고쳤습니다. (3) 전체 run 의 첫 명령에 스테이지 경로를 빠뜨려 실기에서 시작되기 전에 멈췄습니다(run 번호는 쓰이지 않음). 새 시험의 입력 둘도 원문과 달라 고쳤습니다.
- **정해지지 않은 것**: 한 파일인지 두 파일인지(사용자 선택으로 하나), 공통 기호 22 개의 정의 자리, 이름들(가칭), 라이선스 판단(사용자). 정의가 아직 없는 이름 `_contexts`·`_econtig`·`_kernel_pmap` 은 링크할 때의 일입니다. 링크·부팅은 하지 않았습니다.

## 1033. M4-SPARC-101 — D371: [0xf00aaf0c, 0xf00b1870) 26,980 B(부동소수점 에뮬레이터·PROM·장치 자동 구성)의 나눔 조사(2026-12-19; 읽기 전용, 07·10_tools 불변, 실기 run 없음; §1024 꼴)

### 1033.1 사실(python; `scratch/p1033/facts1033.py`·`facts1033b.py`·`units1033.py`·`common1033.py`·`refs1033.py`·`split1033.py` → `_*.out`; 훑기는 `scratch/p1024/flow.py` 그대로)
- **구간**: 텍스트 26,980 B, 151 항목(이름 없음 20), 이어져 있음. 앞은 받아들인 `unix_startup.c` 의 `_startup`, 뒤는 받아들인 `_cnopen` 입니다. 남은 M4 텍스트 59,884 B 의 45.05 %.
- **훑기**: 텍스트 전체를 훑었고 실패는 없습니다. 특권 명령·ASI·`unimp` 는 없습니다(§1021 기록). 텍스트 안 갈래표를 쓰는 항목은 14 개, 레지스터를 거친 부름은 48 곳입니다.
- **`__data`**: [0xf011c138, 0xf011c7ac) 1,652 B 가 이 구간의 것입니다. 앞은 `unix_startup.c` 의 끝, 뒤 0xf011c7ac 는 `_bdevsw` 입니다. SCCS 글은 맨 앞 0xf011c138 의 `@(#)div.c 1.11 92/07/21 SMI` 하나이고, 이것을 쓰는 명령은 없습니다.
- **`__bss`**: PROM 함수 넷이 각자 혼자 쓰는 다섯 변수 [0xf0131564, 0xf013178c) 552 B. 바로 앞은 `_setconf`·`_initrootnet` 의 것, 뒤는 `_peek` 쪽의 것입니다.
- **COMMON**: `_dk_ivec`·`_dk_read`·`_dkn`(0xf013eca0–0xf013ee20)이 `unix_startup.c` 의 `_buffer_map` 바로 뒤에 있습니다. `_dk_ivec`·`_dkn` 은 `_newdk`·`_remdk` 만 쓰고, `_dk_read` 는 `_esp_ustart` 도 씁니다. 뒤의 `_options_devinfo` 는 `_consconfig` 만 씁니다(이 구간의 사용자는 찾지 못함). 어느 객체가 이 이름들을 먼저 정의했는지는 열려 있습니다.
- **참조 글**(파일 6,123 개에서 이름만 셈; gpl·linux 경로는 열지 않음): 같은 이름은 NeXTMach·07 m68k `autoconf.c` 의 `configure`·`swapconf` 둘뿐입니다(`mkswapconf.c` 의 `swapconf` 도 있음).

### 1033.2 나눔 판단(단서; 원래 파일의 증명이 아님)
| 단위 | 텍스트 | B | 항목 | `__data` | 내용 |
|---|---|---|---|---|---|
| A | [0xf00aaf0c, 0xf00ab068) | 348 | 2 | 없음 | `_map_alloc`·`_map_free`; `vm_map` 함수를 부름 |
| F | [0xf00ab068, 0xf00aed50) | 15,592 | 41 | [0xf011c138, 0xf011c158) 32 | `U_f00ab068`…`_read_iureg` |
| R | [0xf00aed50, 0xf00b0574) | 6,180 | 65 | [0xf011c158, 0xf011c3d0) 632 | `_prom_alloc`…`_prom_panic` |
| x1 | [0xf00b0574, 0xf00b060c) | 152 | 1 | 없음 | `_atou`; 열림(R 의 끝인지 C 의 머리인지) |
| C | [0xf00b060c, 0xf00b1870) | 4,708 | 42 | [0xf011c3d0, 0xf011c7ac) 988 | `_configure`…`_findDeviceinfoForDevice` |

- **근거**: 자료 세 묶음의 순서가 텍스트 순서와 같고, 묶음마다 쓰는 함수가 한 구간 안에 있습니다(R 은 43–107, C 는 111–150 번 항목). C 의 자료 가운데 밖의 명령이 직접 쓰는 것은 `_splvm_val`(`_splvm`) 하나이고, 밖의 표 `_av_opstab`(0xf011d2a4·0xf011d2ac·0xf011d2b4)이 `_obio_ops`·`_iommu_ops`·`_sbus_ops` 를 가리킵니다. 모두 이름 있는 기호라 구간을 넓히지 않습니다. 세 시작 자리는 모두 8 의 배수입니다.
- **한 파일로 묶이는 구간**: 원본 기호표에는 외부 기호만 있습니다. 이름 없는 함수와 변수를 `static` 으로 보고, 객체마다 텍스트가 이어져 있다고 보면(보통의 컴파일 결과라는 전제) 그것을 쓰는 함수와 같은 파일에 있어야 합니다. 그 전제에서 이어지는 구간은 일곱입니다.

| 구간 | B | 항목 | 함수 |
|---|---|---|---|
| [0xf00ab068, 0xf00ab644) | 1,500 | 4 | `U_f00ab068`…`__fp_sub` |
| [0xf00ac318, 0xf00acb40) | 2,088 | 3 | `U_f00ac318`…`_fp_emulator` |
| [0xf00acb40, 0xf00ad034) | 1,268 | 3 | `U_f00acb40`…`__fp_iu_simulator` |
| [0xf00ad5b0, 0xf00ae25c) | 3,244 | 7 | `U_f00ad5b0`…`__fp_pack` |
| [0xf00ae27c, 0xf00ae780) | 1,284 | 5 | `U_f00ae27c`…`__fp_unpack` |
| [0xf00b045c, 0xf00b0540) | 228 | 2 | `U_f00b045c`…`_prom_parentnode` |
| [0xf00b0638, 0xf00b0cc0) | 1,672 | 16 | `_sbus_config`…`_attach_devs` |

- **F 의 안**: 위 구간 다섯과, 서로 묶이지 않은 `__fp_compare`·`__fp_div`·`__fp_sqrt`·`__fp_mul`·`__fp_pack_word`·`__fp_unpack_word`·읽기 쓰기 도우미로 나뉠 수 있습니다. SCCS 글의 이름이 `div.c` 이므로 `__fp_div` 가 그 파일에 있었다고 봅니다(추정; 글과 함수를 잇는 바이트는 없음). 나머지 파일의 이름과 경계는 바이트에 없습니다.
- **R 의 안**: `_prom_alloc`…`_prom_writestr` 61 함수의 이름(`_prom_` 을 뺀 것)에서 가장 긴 오름차순 부분열(사이를 건너뛰어도 됨)은 30 개이고, 잇달아 오르는 것은 가장 길어야 10 개입니다. 같은 이름을 2,000 번 섞으면 부분열의 가운데값 13, 가장 큰 값 18 입니다. 차례가 우연이 아니라는 단서입니다. 작은 파일들이 이름 차례로 링크된 것인지, 한 파일 안에서 그렇게 적은 것인지는 가리지 못합니다. `_obp_romvec_version` 이 `_prom_getidprom` 과 `_prom_init` 의 글 사이에 놓인 것은 두 꼴과 모두 맞습니다(첫값은 −1 이고 `_prom_init` 이 씁니다).
- **C 의 안**: `_dev_opslist`(0xf011c3d0)·`_svimap`·`_SPLMB`·`_splvm_val` 이 4 바이트 맞춤으로 잇달아 있고 그 뒤 글이 이어지므로 첫머리는 한 파일로 봅니다. `_report_dev`·`_adddma` 가 이 표들을 쓰므로 C 전체가 한 파일일 때 가장 간단합니다(추정).
- **열린 것**: A 가 따로 선 파일인지 앞 `unix_startup.c` 의 끝인지; x1; F 와 R 을 몇 파일로 볼지; C 안의 경계. 부르는 곳이 없는 이름 없는 함수 `U_f00b0aa8`(92 B)은 위 표의 마지막 구간 안에 있어 C 로 둡니다.

### 1033.3 방법
1. 훑기부터 두 번 돌려 기록이 바이트째 같으면 `09_validation/reconstruction/m4-sparc-fragc-split-1033-20261219.json` 에 둡니다.
2. 독립 검증 `scratch/p1033/verify1033.py`(`flow.py` 와 프로젝트 도구를 쓰지 않음): 항목의 이어짐과 크기, 자료 묶음의 사용자, `__bss` 사용자, 이름 없는 함수의 부르는 곳과 강제 구간, SCCS 글, 이름 차례를 원본에서 다시 셉니다. 주소는 쓰는 자리에서 거꾸로 거슬러 찾아 훑기와 맞댑니다.
3. 앞 검증기(D246)는 `verify1032.py` 하나만, 예측을 먼저 적고 돌립니다.
4. 다음 제안(사용자 결정): **R 과 x1 의 바이트 탐침(§1034)**. 66 함수, 텍스트 6,332 B, `__data` 632 B, `__bss` 552 B 입니다. 함수가 작고 자료의 두 끝이 분명합니다. 살필 것: `_prom_printf` 의 가변 인자와 갈래표, 0xf0003030 의 `_romp` 를 거친 부름, `_atou`(부르는 곳은 `_obio_match` 둘뿐)를 따로 견주기. 정적 문자 배열이 4 바이트 자리에 있는 것은 받아들인 객체의 `__bss`(`miniMon`·`kalloc`·`kdp` 는 맞춤 2^0)와 맞으므로 걸림돌이 아닙니다. 그 다음 C(4,708 B), 마지막에 A 와 F(15,940 B)를 권합니다. F 는 자료가 없고 정수 계산이 긴 함수가 많아 가장 어렵다고 봅니다(추정).

### 1033.4 하지 않는 것
실기 run, 07·10_tools·앞 기록 변경, 받아들임, 커밋은 하지 않습니다. SunOS 글은 보지 않습니다(D237). 리눅스 코드는 열지 않습니다(D055).

### 1033.5 codex 교차검토 판정(2026-12-20; gpt-6.2-sol·medium, 읽기 전용; 주장마다 원본 바이트로 다시 확인, `scratch/p1033/check1033codex.py` → `_check1033codex.out`)
| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 1a. 텍스트 경계와 151 항목이 맞음; 자료·`__bss` 의 끝이 맞음 | `save` 자리와 항목 시작이 같음(verify1033); 0xf00a7030·0xf00af118·0xf00b25ec 의 명령을 읽음 | ✅ 바꿀 것 없음 |
| 1b. 색인 접근은 바탕 주소만 나오고 넘긴 주소는 따라가지 않음 | 0xf00b0f6c `ld [%o0+%l2]`, 0xf00af258 `_prom_getprop` 에 버퍼를 넘김 | ✅ "직접 쓰는 곳" 으로 읽도록 한계에 둠 |
| 2. 일곱 구간은 다시 나오지만 "보통의 객체" 라는 전제가 있는 조건부 결론 | 기호표는 외부 기호뿐; 부름 다섯과 0xf011c45c 를 읽는 둘을 확인 | ✅ 전제를 적음 |
| 3. `U_f00b0aa8` 을 부르거나 가리키는 곳 없음 | 텍스트 전체의 부름·분기 0, 파일 안의 낱말 0 | ✅ 바꿀 것 없음(셈으로 만든 주소는 배제하지 못함) |
| 4a. SCCS 글과 `__fp_div` 를 잇는 바이트가 없음 | 글의 사용자 0 | ✅ 표현 고침 |
| 4b. 30 은 부분열이고 잇달아 오르는 것은 10 개; 한 파일 안의 차례와 가리지 못함 | 다시 세어 10 | ✅ 고침 |
| 4c. `_av_opstab` 이 C 의 표 셋을 가리키는 것을 빠뜨림 | 0xf011d2a4·0xf011d2ac·0xf011d2b4 를 읽고, 밖에서 들어오는 포인터를 모두 셈(셋뿐) | ✅ 글과 기록에 더함 |
| 5. COMMON 의 사용자는 맞으나 정의한 객체는 알 수 없음 | 명령 여덟을 읽음 | ✅ 열림으로 적음 |
| 6. R 과 x1 의 탐침은 알맞음; 정적 배열의 맞춤, `_romp`, 가변 인자를 살필 것 | `_prom_printf` 첫 여덟 명령과 갈래표를 읽음; 받아들인 객체의 `__bss` 맞춤을 잼 | ✅ 받음. 맞춤은 걸림돌이 아님을 적음 |

### 1033.6 결과(2026-12-20; 읽기 전용, 07·10_tools 불변, 실기 run 없음, 커밋 안 함)
- 기록 `09_validation/reconstruction/m4-sparc-fragc-split-1033-20261219.json`(7db07214), 두 번 만들어 바이트째 같음. 독립 검증 `verify1033.py` 24/24(두 방식의 참조 192 개가 모두 같음). 앞 검증기 `verify1032.py` 는 35/37 이고, BAD 둘은 예측한 것(D370 마지막, git 경로)입니다.
- **나눔**: A 348 B, F 15,592 B, R 6,180 B, C 4,708 B 네 묶음과 열린 x1 152 B 로 봅니다. 자료는 F 32 B, R 632 B(`__bss` 552 B), C 988 B 입니다. 모두 단서이며 원래 파일의 증명이 아닙니다.
- **내 잘못과 고침**: (1) 이름 차례를 "30 개까지 이어진다" 고 적었으나 30 은 사이를 건너뛴 부분열이고 잇달아 오르는 것은 10 개입니다. (2) C 의 표 셋을 밖에서 가리키는 `_av_opstab` 을 빠뜨렸습니다. (3) "반드시 한 파일" 이라고 전제 없이 적었습니다. 모두 codex 교차검토 뒤 원본으로 확인하고 고쳤습니다.
- **다음 제안(사용자 결정)**: R 과 x1 의 바이트 탐침(§1034; 66 함수, 텍스트 6,332 B, `__data` 632 B, `__bss` 552 B).

## 1034. M4-SPARC-102 — D372: PROM 호출 함수 R 과 `_atou` [0xf00aed50, 0xf00b060c) 6,332 B 의 바이트 탐침(코딩 전 계획, 2026-12-20; 07 불변, 실기 컴파일만; §1031 꼴)

### 1034.1 사실(python; `scratch/p1034/dis1034.py` → `_dis.out`, `gen1034.py` → `_gen.out`, `facts1034.py` → `_facts.out`)
- 이어진 66 함수, 1,583 낱말(갈래표 99 낱말 포함), 텍스트 6,332 B. 몸 둘로 봅니다(§1033):
  - **R** `_prom_alloc`–`_prom_panic`: 6,180 B, 65 함수. 이름 없는 것은 0xf00b045c 하나(132 B; `_prom_parentnode` 와 자기 자신이 부름, static 으로 봄).
  - **U** `_atou`: 152 B, 1 함수, 자료 없음.
- **`__data`** [0xf011c158, 0xf011c3d0) 632 B: 이름 있는 것은 `_obp_romvec_version`(+288, 첫값 −1) 하나, 나머지는 글 31 개(한 글자 글 넷 +520·+528·+536·+544 포함). 마지막 글은 +628 에서 끝납니다. 포인터 낱말은 없습니다.
- **`__bss`** [0xf0131564, 0xf013178c) 552 B: +0 낱말과 +4 의 32 B(`_prom_getidprom`), +36 의 256 B(`_prom_stdinpath`), +292 낱말(`_prom_rootnode`), +296 의 256 B(`_prom_stdoutpath`). 함수 안의 static 으로 봅니다.
- **갈래표 넷**: `_prom_printf`+164 84 낱말('%'–'x'), `_prom_get_stdin_unit`+124·`_prom_get_stdout_unit`+124·`_prom_get_stdin_subunit`+112 각 5 낱말(0–4). `_prom_get_stdout_unit` 의 0 은 기본 갈래와 같은 곳(−1)으로 갑니다. 갈래가 넷뿐인 `_prom_get_stdout_subunit`(1·3 은 "a", 2·4 는 "b")은 표 없이 견줌으로 되어 있으므로, 표가 있는 쪽에는 0 이 따로 적혀 있었다고 봅니다.
- **`_romp`**(0xf0003030, `locore.s`)가 가리키는 부트 프로그램의 표: 쓰는 칸은 +0·+4·+28·+36·+40·+68·+72·+76·+88·+92·+96·+100·+108·+112·+116·+120·+124·+128·+136–+188·+264–+276. +28 은 함수 여섯의 표(+0 다음, +4 자식, +8 길이, +12 읽기, +16 쓰기, +20 다음 이름). 07 과 SDK 머리 파일에 이 구조가 없으므로 후보의 머리에 **쓰는 칸만** 적고 이름은 가칭입니다.
- `struct dev_info` 의 +12(이름)·+44(번호)는 받아들인 `obio.c` 의 것과 같습니다.
- 밖으로 부르는 것: `_path_to_devi` 7, `_panic` 5, `_strncpy` 3, `_strcmp`·`_montrap`·`_strrchr` 2, `_flush_windows`·`_bcopy`·`_get_part_from_path`·`.urem`·`.udiv` 1.
- 프레임이 104 가 아닌 것: `_prom_devicetype` 232(버퍼 128 B), `_prom_getnode_byname` 360(256 B), `_prom_printn` 144(40 B 로 봄), `_prom_mayget`·`_prom_mayput` 112(한 바이트 −9), `_prom_printf` 128(가변 인자 다섯을 저장).
- 원본의 특이한 점(그대로 둠): `_prom_writestr` 은 다시 쓸 때 글의 주소를 옮기지 않음; `_prom_get_stdout_unit`·`_prom_get_stdout_subunit` 은 출력 쪽(+76)이 아니라 입력 쪽(+72)의 칸을 읽음; `_prom_init` 은 인자를 쓰지 않음; `_prom_findnode_byname` 은 `_panic`, `_prom_findnode_bydevtype` 은 `_prom_panic` 을 부름.
- **출처**: `_prom_printf`·`_prom_printn` 은 BSD `prf`·`printn`(07 `bsd/kern/subr_prf.c`, NeXTMach `bsd/subr_prf.c`·`stand/prf.c`)과 흐름이 같습니다('c' 의 24 에서 8 씩 내려가는 고리, 16·10·8 의 갈래, `"0123456789abcdef"[n % b]`). 이 둘은 그 글의 꼴에서 시작하고, 받아들일 때 고지가 필요하다고 봅니다. 나머지는 원본 바이트에서 씁니다(D024). SunOS 글은 보지 않습니다(D237).

### 1034.2 방법
1. 새 도구 `10_tools/reconstruction/m4_sparc_promm.py`: `m4_sparc_pmap.py` 에서 단언 치환으로 만듭니다(앞 도구 불변). 바탕 스테이지 `m3p1032-stage`(946 파일, 1b8d0abf, §1032 기록 da431b17 에 고정).
2. 후보: 공통 머리 하나와 몸 R·U. 유닛 셋: `prom`(R)·`atou`(U)·`prom_atou`(R+U). 자리 `src/machdep/sparc/`, 파일 이름은 가칭.
3. 실기 run `m4p1034-sparc-pNN`(명령 6), 앞뒤 도구 지문, 최대 30 번. 진단 run 은 따로 세고 후보로 쓰지 않습니다.
4. 관문은 §1031 의 것에서 다음만 바뀝니다: 갈래표 99 낱말의 재배치 검사를 켬; `__bss` 552 B 는 지역 다섯 [0, 4, 36, 292, 296] 과 쓰는 함수 넷; 자료의 포인터가 `__bss` 를 가리키는 일은 없음; 제 공통 기호와 머리 파일의 공통 기호 없음; 상수 예외 없음.
5. 판정: U 는 `supported`(OBJECT_MATCH)만, R 과 R+U 는 `__bss` 가 있으므로 "text and data supported, bss unverified" 까지 합격으로 봅니다(§1027 의 P 와 같음).
6. 꼴: F2(R | U), J(R+U). 예측: **둘 다 지지**(U 에 자료가 없음). R 을 더 잘게 나눈 꼴은 시험하지 않습니다. `__data` 는 글마다 8 맞춤이고 `__bss` 의 자리도 모두 4 의 배수라, 함수 하나씩 나누어도 자리가 같을 것이기 때문입니다(추정). 묶이는 것은 0xf00b045c 와 `_prom_parentnode` 뿐입니다.
7. 출처 재기: 지지된 글을 §1019 의 도구로 참조 파일 모두와 견줍니다.
8. 시험 `test_m4_sparc_promm.py`, 비교 두 번, 독립 검증 `scratch/p1034/verify1034.py`, 앞 검증기는 `verify1033.py` 하나. **예측 BAD 둘**(22/24): "D371 last, once" 와 git 경로 집합(§1033 은 커밋됨, 새 도구·기록이 생김).

### 1034.3 하지 않는 것
07·앞 도구·앞 기록 변경, 받아들임, 링크·부팅, 커밋, 푸시는 하지 않습니다. A·F·C 묶음은 다루지 않습니다. SunOS·gpl·linux 글은 열지 않습니다.

### 1034.4 codex 교차검토와 판정(코딩 전; 주장마다 원본 바이트로 다시 확인, `scratch/p1034/check1034codex.py`)
| codex 주장 | 확인 | 판정 |
|---|---|---|
| 66 항목·1,583 낱말·표 99 낱말, 표 밖에는 텍스트 주소 낱말 없음 | 낱말을 모두 훑음: 같음 | 채택 |
| 자료: 포인터 낱말 없음, 첫값 ffffffff, 끝 +628, 한 글자 글 넷 | 같음 | 채택 |
| `_facts.out` 의 `_prom_open`·`_prom_close` +48 은 `_romp` 칸(0xf0003030)을 다시 읽는 것이고, `_prom_init` 의 +0 은 빠졌음 | 낱말 0xf00af6a4·0xf00af6c8·0xf00aee40·0xf00aee4c, 0xf00af1e4: 맞음. §1034.1 의 칸 목록은 이미 그렇게 적혀 있었음(훑은 출력만 틀림) | 채택 |
| 부호: `len <= 0` 은 부호 있음, 127·254·32 는 부호 없음, `_prom_writestr` 부호 없음, 길이 견줌 `<= 2` 부호 있음 | 갈래 명령 12 곳: 같음 | 채택 |
| **`_prom_printf` 의 'c' 는 24·16·8 만 내고 0 은 내지 않음** | +600 은 8 을 빼고 +604 는 `bpos`(N == 0)이므로 0 에서도 돌아감: 24·16·8·0 네 번 | **기각**(BSD 글과 같은 `i >= 0`) |
| `_prom_get_stdout_unit` 의 `case 0` 을 따로 둠: 고르는 값에서 1 을 빼지 않고 표의 첫 낱말이 0 의 자리임 | 0xf00b00d4 부근의 여섯 낱말: 빼기 없음 | 채택 |
| GCC 의 표 기준이 다섯 | 저장소의 참조에는 `stmt.c` 가 없어 확인하지 못함. 컴파일로 봄 | 미확인 |
| 도구: 한 글자 글 때문에 `string_starts` 의 아래 한도를 1 로, 첫값 검사, 포인터 검사 빼기, 유닛마다 합격 기준, 표 낱말의 행선지를 원본에서도 견줌 | 도구를 읽음: 맞음. `OK_STATUS` 가 그대로면 R 은 합격할 수 없음 | 채택 |
| 예측 BAD 둘이 맞음 | 직접 돌림: 22/24, 같은 두 줄 | 채택 |

고친 것: (가) `string_starts` 는 한 글자부터, (나) `OK_STATUS` 는 유닛마다(U 는 `supported` 만, R·R+U 는 bss 만 미확인인 것까지), (다) 원본 검사에 표 넷의 행선지(제 함수 안)와 `__bss` 다섯 자리의 쓰는 함수를 넣음, (라) 포인터 검사는 자료의 재배치가 하나도 없음을 보는 것으로 바꿈. 재배치의 행선지는 L1 비교가 봅니다.

### 1034.5 실행(2026-12-20)
- 도구 `m4_sparc_promm.py`(`scratch/p1034/make_promm.py` 가 만듦)와 시험 10/10. 원본 검사 참.
- **p01**: 함수 45 개가 자리를 빼면 원본과 같고, 넷은 제 갈래표 낱말(자리가 밀린 값)만 다름. U 는 첫 번에 `supported`. 자료는 `_obp_romvec_version` 을 맨 앞에 정의해서 밀렸음(원본은 `_prom_getidprom` 과 `_prom_init` 사이).
- **진단 run 하나**(`m4p1034-diag-forms1`, 변형 27): 남은 함수마다 맞는 꼴을 찾음.
  - 노드 번호를 0 과 −1 에 견주는 세 함수(`_prom_findnode_byname`·`_prom_findnode_bydevtype`·`_prom_parentnode`)는 **부호 없는** 형. `int` 로 쓰면 컴파일러가 두 견줌을 하나로 합침.
  - `_prom_alloc`·`_prom_bootargs`·`_prom_bootpath`·`_prom_map`·`_prom_close`·`_prom_getphandle`·`_prom_seek`·`_prom_get_boot_dev_part`: 판 0 의 경우를 먼저 적음(`if`·`switch`·`?:` 가 같은 코드).
  - 이름을 옮기는 세 함수: `buf[len - 1]` 이 아니라 `*(buf + len - 1)`.
  - `_prom_rootnode`: 대입의 값을 그대로 돌려줌. `_prom_getnode_byname`·`_prom_get_boot_dev_unit` 은 조건의 방향.
- **p02**: 세 유닛 모두 합격. 비교 두 번이 같음.

### 1034.6 결과
| 유닛 | 텍스트 | 함수 | 자료 | `__bss` | 판정 |
|---|---|---|---|---|---|
| `prom`(R) | 6,180 B 같음 | 65/65 | 628 B 같음 + 0 네 바이트 | 552 B, 지역 다섯 | 텍스트와 자료 지지, bss 내용 미확인 |
| `atou`(U) | 152 B 같음 | 1/1 | 없음 | 없음 | `supported`(OBJECT_MATCH) |
| `prom_atou`(R+U) | 6,332 B 같음 | 66/66 | R 과 같음 | R 과 같음 | 텍스트와 자료 지지, bss 내용 미확인 |

- 꼴 F2(R | U)와 J(R+U) **둘 다 지지**(예측대로). 바이트로는 가려지지 않습니다. `_atou` 를 부르는 곳은 장치 자동 구성(C)의 `_obio_match` 뿐이므로 제 파일로 두는 것이 자연스럽다고 보지만 추정입니다. R 을 더 잘게 나눈 꼴은 시험하지 않았습니다.
- `__bss` 의 자리·크기·지역 다섯·쓰는 함수 넷은 맞추었고, 내용(0)은 이 비교의 범위 밖입니다. 받아들이면 등급은 CODE+BSS_INFERRED 가 됩니다(D221·D224 의 꼴).
- **출처**(§1019 도구, 참조 6,001 파일): `_prom_printn` 은 NeXTMach `stand/prf.c` `printn` 과 0.846, `_prom_strcmp` 는 NeXTMach `stand/sys.c` `strcmp` 와 0.889 로 고쳐 쓴 글의 수준입니다. `_prom_printf` 는 0.466 으로 낮게 나오지만 BSD `prf` 의 글에서 시작했으므로 출처로 적어야 합니다. 나머지 걸린 것은 `_prom_get_path_option`(53 낱개, 0.649)과 40 낱개보다 짧은 함수들이며 서로 관계없는 함수와의 우연으로 봅니다. 받아들일 때 BSD·CMU 고지를 넣어야 합니다.
- 기록 `09_validation/reconstruction/m4-sparc-prom-1034-20261220.json`(9aa002b0; 두 번 만들어 같음). 독립 검증 `scratch/p1034/verify1034.py` 38/38, `verify1033.py` 22/24(예측한 둘).
- 검증기의 잘못 하나를 고쳤습니다: 원본을 한 줄로 훑어 건너뛰는 지연 칸을 실행된 것으로 보았음(BAD 둘). 갈래를 따라가게 고친 뒤 훑은 아래 절반 주소 138 곳이 오브젝트의 재배치 138 곳과 같음.
- 07 은 바꾸지 않았고 받아들인 것은 없습니다. M4 장부는 734 그대로입니다.
- 열린 것: 파일 나눔, 고지, 이름과 형(모두 가칭), 07 의 다른 파일들은 `prom_alloc`·`prom_map` 을 `int` 로 선언함(코드에는 차이 없음).

## 1035. M4-SPARC-103 — D373: §1034 p02 의 PROM 함수와 `_atou` 를 SPARC 덮어쓰기 새 파일 `prom.c`·`atou.c` 로 07 에 반영(코딩 전 계획, 2026-12-20; 실기는 컴파일만; §1028 꼴)

### 1035.1 사실(python; `scratch/p1035/facts1035.py` → `_facts.out`, `bss1035.py`)
- 새 파일 둘(D373, F2): `src/machdep/sparc/prom.c`(R, 65 함수, 텍스트 [0xf00aed50, 0xf00b0574) 6,180 B, 자료 [0xf011c158, 0xf011c3d0) 632 B(객체는 628 B, 남는 4 B 는 원본에서 0), `__bss` [0xf0131564, 0xf013178c) 552 B)와 `src/machdep/sparc/atou.c`(U, 1 함수, [0xf00b0574, 0xf00b060c) 152 B). 두 이름은 07 과 바탕 스테이지에서 비어 있습니다. 파일 이름은 가칭입니다.
- 바탕: `m3p1032-cc`(586 RUN·294 EXPECT, 마지막 `V1032__S4_062__pmap.o`, cmd 6128e96a), `m3p1032-stage`(946·replaced 73·added 64, 1b8d0abf), 관문 94, `SPARC_C` 104, `stage_sparc.py` 0db09de4, 그 시험 113f18ac, PROVENANCE 1,401(77c77d1f)·MODIFICATIONS 962(4076a969) 줄, README e9b2e03d, `__bss` 가 있는 객체 38.
- 새 외부 이름 66(함수 65: 이름 있는 R 64 + `_atou`, 자료 `_obp_romvec_version`)은 바탕 294 객체의 정의·공통 기호와 겹치지 않습니다. `prom.c` 가 밖으로 부르는 이름 12 는 모두 바탕에 정의가 있습니다(새 미정의 이름 없음). 공통 기호는 없습니다. 바탕 객체가 쓰던 이름 21 이 이번에 정의를 얻습니다.
- **`__bss`**: `zerofill_sparc.py` 가 참조 17(HI22 7·LO10 10)로 자리를 하나로 풉니다: [0xf0131564, 0xf013178c). 검사 일곱 참, 부정 검사가 잡아냄, 앞선 38 구간과 겹치지 않음(아래 이웃 `sparc_init` 은 0xf0131560 에서 끝나고 위 이웃 `peekpoke` 는 0xf013178c 에서 시작). §1028 과 달리 도구가 다루지 못하는 자료 포인터가 없으므로 예외를 두지 않습니다.
- **원천과 고지**: `_prom_printf`·`_prom_printn` 은 NeXTMach mk-108.1 `stand/prf.c` 의 `prf`(74–236)·`printn`(251–269)에서 왔고, 견준 파일 가운데 이 파일이 가장 가깝습니다(0.465·0.846). 이 파일의 고지는 CMU 1986(2–37 줄, HISTORY 포함)과 BSD(40–46 줄)입니다. `_prom_strcmp` 는 `stand/sys.c` 의 `strcmp`(721–730, 0.889)와 가깝고, 그 파일의 고지는 BSD(1–7 줄)와 "Added C versions of strcmp and strcpy" 라고 적은 HISTORY(9–16 줄)입니다. `_prom_printf` 의 한 자리 폭('2'–'9')과 `_prom_printn` 의 `width` 는 참조 어디에도 없어 원본 바이트에서 쓴 것입니다(`bsd/subr_prf.c` 의 폭 처리는 다른 꼴: 여러 자리, 채움 글자 둘). 나머지 62 함수와 `_atou` 는 원본 바이트에서 썼습니다(D024).
- 다른 07 파일의 선언과 다른 곳: `peekpoke.c`·`memlist.c`·`devpath.c`·`obio.c` 는 `prom_alloc` 을, `fillsysinfo.c`·`fpu.c` 는 `prom_map` 을 `int` 로 선언함(여기서는 `caddr_t`); `zs_async.c` 는 `prom_enter_mon`, `module.c` 는 `prom_exit_to_mon`, `async_fault.c` 는 `prom_stopcpu` 를 `void` 로 선언함. `fillsysinfo.c`·`fpu.c`·`module.c` 는 `prom_printf` 를 인자 꼴 없이 `int prom_printf()` 로 선언함. 부르는 쪽 객체는 입력이 그대로라 바뀌지 않습니다. 링크한 뒤의 동작은 보지 않습니다. 근거 노트에 적고 고치지 않습니다.

### 1035.2 방법
1. **n01 글**(`scratch/p1035/make_n01.py`): `prom.c` = `stand/prf.c` 고지 둘과 `stand/sys.c` 고지·HISTORY(주석 덩이를 원문 바이트 그대로; `#if CMU`·`#endif` 줄은 넣지 않음) + `Modified` 줄 + 제 머리말 + p02 공통 머리에서 이 파일이 쓰는 선언만 + R 몸(바이트 그대로). `atou.c` = 제 머리말 + `#import <sys/types.h>` + U 몸(바이트 그대로), 고지 없음. 고치는 데 세 번(n01–n03)까지만 씁니다.
   - 머리에서 빼는 것: 정의가 첫 쓰임보다 먼저 나오는 함수의 선언과, 아무도 쓰지 않는 선언. 남기는 것: 정의보다 먼저 쓰는 함수와 밖의 이름.
2. **글 탐침(07 을 고치기 전)**: 스테이지 `m4p1035-nNN-stage`(m3p1032-stage + 두 파일), run `m4p1035-sparc-nNN`(p02 의 `prom`·`atou` 네 줄, 나가는 이름만 바꿈). 앞의 07 파일을 고치지 않으므로 전체 컴파일은 반영 run 에서 한 번만 합니다(§1028 과 같음).
   - 관문·자료 검사·`judge` 는 `m4_sparc_promm.py` 의 **함수**를 그대로 씀(그 도구의 `compare` 명령은 §1034 의 경로에 묶여 있어 쓰지 않음). `atou` 는 `supported`, `prom` 은 "text and data supported, bss unverified" 여야 합니다.
   - p02 객체와 **디버그 기호 말고는** 머리 값·절·바이트·재배치·기호가 같아야 합니다(`m4_sparc_sptadopt.py` 의 `same_code`; 고지와 선언이 달라져 디버그 기호와 의존 목록은 달라질 수 있음). 함수 안 static 의 이름 뒤 번호(`_path.42` 등)는 앞에 나온 선언의 수에 따라 바뀌므로 떼고 견줍니다. `path` 가 둘이므로 이름만이 아니라 (이름, 값)으로 견주고, 떼는 것은 외부가 아닌 `__bss` 기호 다섯뿐입니다.
   - `__bss` 추론: `zerofill_sparc.analyse` + 앞선 38 구간과의 겹침 + §1034 의 자리와 같음.
3. **07 기록**(`scratch/p1035/write1035.py`): 두 파일(644), PROVENANCE 두 행 더함(`prom.c` 는 `authored+nextmach`, `atou.c` 는 `authored`), MODIFICATIONS 두 행, README 46 번 항목 끝 한 문장, 새 근거 노트 `06_reconstruction/evidence/sparc-prom_atou.md`. 앞 노트·앞 파일은 고치지 않습니다.
4. **되돌린 나무**: `pre1032_tree.py` 는 §1032 직전 문서의 해시를 확인하므로 §1035 행이 들어간 나무에서는 돌지 않습니다. 새 도구 `pre1035_tree.py`·`pre1035.json` 이 새 파일 둘과 문서의 §1035 행·문장만 뺍니다(앞 문서의 해시로 확인). 그 나무 안에서 `pre1032_tree.py` 를 그대로 돌립니다.
5. **`stage_sparc.py`**: `--plan 1035`(`SPARC_C` 둘, `PS1035`, `STAGE_1032`, `precheck_1035`: 바탕 스테이지에 두 파일만 더해지고 나머지는 같음). 관문은 먼저 `pre1035_tree.py` 나무로 옮겨 `sparc1032` 를 만들고 그 안에서 앞의 것을 그대로 만듭니다. 시험 `test_precheck_1035`.
6. **전체 재컴파일** `m3p1035-cc`: 바탕 586 줄(접두 `V1035__`) + 탐침 네 줄(나가는 이름 S4_063 `prom.o`·S4_064 `atou.o`), 정식 `m3p1035-stage` 에서. 바탕 294 객체와 로그 586 개는 파일째 같아야 합니다.
7. **반영 비교**(새 도구 `m4_sparc_pradopt.py compare`, 두 번 같음): 두 새 객체가 탐침 객체와 같고 2 의 판정을 다시 통과, `__bss` 객체 집합은 `prom` 하나만 늘어남, 고지·문서 행·관문. 하나라도 거짓이면 받아들이지 않습니다.
8. **시험·회귀·검증**: 새 도구 시험, stage 시험, 회귀 120 + §1035 만 되돌린 나무에서 `pmadopt compare` = 121, 독립 검증 `scratch/p1035/verify1035.py`, 앞 검증기 `verify1034.py`.

### 1035.3 예측
- 스테이지 948·replaced 73·added 66. 관문 95. RUN 590·EXPECT 296. `SPARC_C` 106. PROVENANCE 1403·MODIFICATIONS 964 줄. `__bss` 객체 39.
- M4 장부 734 → **799** = OBJECT_MATCH 663(+1 `_atou`) + CBI 136(+64). 이름 없는 0xf00b045c 는 세지 않습니다(§1023·§1028 과 같음). 남은 M4 **236 항목**(이름 없는 것까지 셈)·53,552 B; 앞 절들의 388·364·306 은 4 씩 많은 잘못이고 맞는 값은 384·360·302 임(1035.5).
- `verify1034.py`: BAD 는 "plan … D372 last" 와 "git …"(§1034 가 커밋되어 그 경로가 상태에서 빠졌고, 두 파일이 07 에 생김) 둘, 36/38.

### 1035.4 하지 않는 것
- 링크·부팅·커밋·푸시. 앞 도구·기록·근거 노트 변경(`stage_sparc.py` 와 그 시험에 새 계획을 더하는 것은 예외). R·U 몸의 코드 변경(원본의 특이한 점도 그대로). 다른 파일의 선언 맞추기. C·A·F 묶음. x86 전체 재빌드.
- SunOS·Linux·gpl 글을 보는 일(D237·D055).

### 1035.5 codex 교차검토(코딩 전, 2026-12-20, 읽기 전용, 물음 9)와 제 확인
확인 도구: `scratch/p1035/check1035codex.py`, `decl1035.py`, `facts1035.py`, `plan1035b.py`(남은 항목을 §1021 기록에서 다시 셈), 원문 다시 열기.

| codex 주장 | 제 확인 | 판정 |
|---|---|---|
| 1. 수(run·스테이지·관문·행·장부·`__bss`)는 맞음 | `_facts.out` 과 같음 | ✅ |
| 1-2. 남은 항목은 이름 없는 것까지 세면 240, 아니면 241; 어느 셈인지 적을 것 | §1021 기록은 이름 없는 74 를 넣어 473(402 + 71)을 셈. §1023 은 29 를 뺐는데(444) §1028 은 이름 없는 넷을 빼지 않고 28 만 뺐음. 바르게 빼면 384·360·302, 이번 뒤 236 | ⚖️ 셈법이 섞인 것은 맞으나 240 도 241 도 아님. **제 앞 계획의 잘못**(§1028 부터 4 가 많음; 바이트는 맞음). 앞 절과 기록은 그대로 두고 여기서 바로잡음 |
| 2. 빼도 되는 선언: 정의가 먼저인 아홉과 쓰지 않는 여덟(`prom_bootparam` 의 이른 쓰임은 구조체 이름) | `decl1035.py`: 같음(9 + 8). 남는 선언은 22 | ✅ |
| 2-2. `strrchr`·`strncpy`·`path_to_devi` 의 포인터 형, `prom_printf(char *, ...)`, `void panic()` 은 남길 것 | 모두 남는 22 에 들어 있음 | ✅ |
| 3. 고지의 줄 2–37·40–46, 1–7·9–16 이 맞음 | 주석의 시작과 끝을 python 으로 확인. 첫 판은 하나씩 어긋나게 적혀 있어 맡기기 전에 고쳤음 | ✅ |
| 3-2. 인쇄 함수는 참조 파일 가운데 `stand/prf.c` 에 가장 가깝고, 07 의 `subr_prf.c` 는 `_prom_printf` 에서 0.466 | `scan.json`: 0.465(stand)·0.437·0.435, 07 것 0.466; `_prom_printn` 0.846 대 0.757 | ✅ 근거 노트에 나란한 측정값을 적음 |
| 3-3. BSD 쪽의 폭·채움도 닮은 점으로 적을 것 | `bsd/subr_prf.c`: 여러 자리 폭, 공백이나 0 을 따로 출력. 여기는 한 자리, 버퍼에 0 을 채움 | ⚖️ 다른 꼴이므로 원천이 아님. 노트에 한 줄 |
| 3-4. `_atou` 는 Darwin `miniMonMachdep.c` 의 `xx`·`xtoi` 와 같은 셈 | 원문을 봄: 16진 글자를 바꾸는 식이 같고 짜임은 다름(0.570, 이어진 같은 토큰 10) | ⚖️ 원천으로 보지 않고 노트에 적음 |
| 4. `__bss` 추론은 예외 없이 됨; `zerofill_sparc.py` 의 `no_known_overlap` 은 늘 참이므로 겹침은 따로 볼 것 | 도구의 그 줄을 봄: 맞음. 따로 견준 38 구간과 겹침 없음 | ✅ |
| 5. 번호를 떼는 기호는 다섯뿐; 형·절·값까지 견줄 것; 디버그 기호와 의존 목록은 달라질 수 있음 | 기호 다섯을 직접 읽음; `same_code` 가 그 항목을 모두 견줌. 뗀 수가 다섯인지도 봄 | ✅ 1035.2 를 고침 |
| 6. `pre1032_tree.py` 는 §1035 문서에서 멈춤; 새 도구로 되돌리면 충분 | 세 문서에 덧붙여 봄: 지금은 해시가 맞고 덧붙이면 틀림 | ✅ |
| 6-2. `test_m4_sparc_pmadopt` 의 되돌리기 시험은 새 나무에서; `test_precheck_1030`·`sptadopt` 는 그 안의 `pre1032` 나무에서 | 시험이 실제 문서를 읽는 것을 확인 | ✅ |
| 7. README 46 번 항목에 덧붙여도 앞 검사는 맞지만 `` `--plan 1032` `` 를 다시 적으면 깨짐 | 메모리에서 둘 다 돌려 봄: 같음 | ✅ 문장에 앞 계획의 토큰을 쓰지 않음 |
| 7-2. "32 비트에서 코드는 같다" 는 너무 강함; `prom_printf()` 선언도 적을 것 | 선언 세 곳을 봄 | ✅ 1035.1 을 고침 |
| 8. `verify1034.py` 는 이미 그 둘만 BAD, 36/38 | 직접 돌림: 같음 | ✅ |
| 9. 632 와 628 을 가려 적을 것; 도구의 명령이 아니라 함수를 씀; "커밋됨" 이 어느 절인지 | 원문 확인 | ✅ 세 곳을 고침 |

### 1035.6 결과(2026-12-20) — **받아들임: M4 장부 734 → 799(OBJECT_MATCH 663 + CBI 136)**
- 07: 새 파일 둘, `sparc/src/machdep/sparc/prom.c`(d8e5a188, 1,130 줄)와 `atou.c`(7116395b, 36 줄). 글은 첫 판 n01 그대로입니다.
- 글 탐침(07 을 고치기 전, run `m4p1035-sparc-n01`, 기록 `09_validation/reconstruction/m4-sparc-promn-1035-20261220.json`, 6f6bfb62)과 반영 run(`m3p1035-cc`, 기록 `09_validation/reconstruction/m4-sparc-prom-adopt-20261220.json`, e661c87e): 두 run 의 새 객체 둘은 파일째 같고, 비교는 각각 두 번 같음.
  - `prom.o`: 65 함수(MATCH 61 + `__bss` 변수를 쓰는 넷은 MATCH_UNVERIFIED; 넷도 바이트 차이는 0)와 자료 628 B 가 원본과 같음. `__bss` 552 B 는 자리와 크기가 참조 17 로 하나로 정해지고 내용은 이 비교의 범위 밖이므로 CODE+BSS_INFERRED.
  - `atou.o`: OBJECT_MATCH.
  - 둘 다 §1034 p02 객체와 디버그 기호 말고 같음(함수 안 static 다섯의 이름 뒤 번호는 떼고 견줌). 고지와 선언을 바꾼 것은 코드에 영향이 없습니다.
  - 앞의 294 객체와 로그 586 개는 파일째 같음.
- 스테이지 948·73·66, 관문 95 모두 참, RUN 590·EXPECT 296, PROVENANCE 1,403·MODIFICATIONS 964 줄, `__bss` 객체 39: 모두 예측대로.
- 되돌린 나무: 두 파일만 빠지고, 커밋된 07 파일은 모두 HEAD(213f383aa)와 같음. 그 안에서 만든 §1032 나무는 §1032 때의 나무와 파일째 같음. 회귀 121(115 + 앞 비교 여섯) 모두 같음(도구 해시는 `stage_sparc.py` 만 다름). 시험 모두 통과(새 도구 11, stage 101 + 1 + 1 + 1).
- 독립 검증 `scratch/p1035/verify1035.py` 48/48, 앞 검증기 `verify1034.py` 36/38(예측한 둘만 BAD).
- 남은 M4: **236 항목·53,552 B**(검증기가 §1021 기록과 원본의 이름에서 따로 다시 셈). 이 가운데 [0xf00aaf0c, 0xf00b1870) 은 20,648 B(A 348, F 15,592, C 4,708).
- **내 잘못과 고침**: (1) §1028 부터 남은 항목을 4 씩 많게 적었습니다(1035.3·1035.5). (2) 계획 첫 판의 고지 줄 번호가 하나씩 어긋났고 codex 에 맡기기 전에 고쳤습니다. (3) 글 탐침 run 의 첫 명령에 `ST=` 를 빠뜨려 시작되기 전에 멈췄습니다(§1032 와 같은 잘못; run 번호는 쓰이지 않음). (4) 근거 기록 첫 글에 "닮은 글이 없다"고 적었으나, 짧은 부름 함수들은 관계없는 함수와도 높게 재어지므로 07 에 쓰기 전에 사실대로 고쳤습니다. (5) stage 시험을 처음에 되돌린 나무가 아닌 실제 나무에서 돌려 15 개가 실패했습니다. §1032 와 같이 `pre1020_tree.py` 나무에서 돌리면 101 개가 모두 통과합니다.
- **정해지지 않은 것**: 파일 나눔(사용자 선택으로 둘; 한 파일도 맞음), `__bss` 의 내용, 구조체·칸·파일 이름(가칭), 다른 파일의 선언과 형이 다른 곳(1035.1), 라이선스 판단(사용자). 링크·부팅은 하지 않았습니다.

## 1036. M4-SPARC-104 — D374: 장치 자동 구성 묶음 C [0xf00b060c, 0xf00b1870) 4,708 B, 42 함수의 바이트 탐침(코딩 전 계획, 2026-12-20; 07 불변, 실기 컴파일만; §1034 꼴)

### 1036.1 사실(python; `scratch/p1036/dis1036.py`·`gen1036.py`·`facts1036.py`·`refs1036.py` → `_*.out`)
- 이어진 42 함수, 1,177 낱말, 텍스트 4,708 B. 갈래표와 `unimp` 는 없습니다. 이름 없는 것은 여섯: 0xf00b07e4(512 B), 0xf00b09e4(72), 0xf00b0a2c(68), 0xf00b0a70(56), 0xf00b0aa8(92; 부르는 곳 없음), 0xf00b0b04(80). 모두 static 으로 봅니다. 쓰이지 않는 static 도 텍스트에 남는지는 컴파일로 봅니다.
- **`__data`** [0xf011c3d0, 0xf011c7ac) 988 B, 끝까지 씁니다. 이름 있는 것 아홉: `_dev_opslist` +0, `_svimap` +4(int 16 개), `_SPLMB` +68(5), `_splvm_val` +72(0xa00), `_obio_ops` +280·`_iommu_ops` +344·`_sbus_ops` +408(각 13 낱말: 판 1, identify, attach, 나머지 0), `_ukbuf` +584("space #"), `_devdesc_found` +984. 이름 없는 변수 둘: +140(+80 의 경고 글을 가리키는 포인터), +168(낱말 0, `"zs"` 일 때 쓰고 하나 늘림). 글은 44 개와 빈 글 하나(+736, `_remdk` 가 씀).
- 포인터 낱말 일곱: +140, +284·+288, +348·+352, +412·+416. 밖에서 이 자료를 가리키는 것은 `_av_opstab` 의 셋뿐(§1033).
- 글 +624 `"obmem"` 은 쓰는 명령이 없습니다. `_decode_address` 에서 공간 0 과 14 가 같은 곳으로 가므로, 0 의 갈래가 이 글을 넣은 뒤 `break` 없이 14 로 떨어지는 글로 봅니다(추정; 자료에 글이 남아야 하므로 컴파일로 확인됨).
- 이 구간이 쓰는 `__bss` 는 없습니다. **정의가 없는 공통 기호 넷**: `_top_devinfo`(0xf013ec88), `_dk_ivec`(0xf013eca0, 다음 기호까지 256 B = 8 B × 32), `_dk_read`(0xf013eda0, 128 B = 4 B × 32), `_dkn`(0xf013ee20). 앞의 전체 run 296 객체 어디에도 정의가 없습니다. `_newdk` 는 31 까지만 받습니다. 또 `_dk_bps`·`_dk_seek`·`_dk_time`·`_dk_wds`·`_dk_xfer` 는 받아들인 `init_main.o` 에서 16 B(4 칸; 원본 `_dk_ndrive` 도 4)인데 원본의 간격은 128 B(32 칸)입니다. `_dk_mspw` 만 16 B 입니다. 32 칸으로 적은 다른 객체가 있었다는 뜻이고, 이 다섯을 모두 쓰는 `_remdk` 가 있는 이 구간이 후보입니다. 이 탐침은 앞의 넷과 이 다섯, 모두 아홉을 이 파일의 공통 기호로 적습니다(D221 꼴의 추정; 어느 객체가 정의했는지는 바이트로 정해지지 않음. `_top_devinfo` 는 `_buffer_map` 보다 앞에 있고 나머지 셋은 뒤에 있음).
- 밖의 이름: 부르는 것 21 가지와 자료 21 가지(아래 공통 기호 포함). 앞 run 에 정의도 공통 기호도 없는 것은 위의 넷과 `_map_alloc`(묶음 A), `_cdevsw`·`_nchrdev`·`_av_opstab`·`_pseudo_inits`(구성 파일), `_kernel_pmap` 입니다.
- `struct dev_info` 는 **56 B** 입니다(`_kalloc(56)`): 07 의 다른 파일에 있는 48 B 뒤에 +48 범위의 수와 +52 범위의 포인터가 더 있습니다. `struct dev_ops` 의 +12 는 `open` 함수입니다(`_finddev` 가 `_cdevsw` 의 첫 낱말과 견줌). `struct idprom`·`struct regspec`·`struct rangespec` 은 받아들인 `fillsysinfo.c` 의 것과 같습니다.
- 프레임이 104 가 아닌 것: `_getprop`·`_map_regs` 112, `_idprom`·`_setcputype`·`_machineid` 136(32 B 구조).
- 원본의 특이한 점(그대로 둠): `_finddev` 는 종류가 'b' 이면 늘 −1; `_idprom` 은 검사합이 틀려도 계속함; `_apply_range_to_reg`·`_apply_range_to_range` 는 맞는 범위가 없으면 경고한 뒤 포인터를 옮기지 않아, 남은 횟수 동안 같은 것을 다시 봄; `_unmap_regs` 는 `_map_alloc` 으로 얻은 것을 `_kfree` 로 돌려줌.
- **출처**: 이름이 같은 참조 글은 NeXTMach `next/autoconf.c` 의 `configure`·`swapconf` 와 `pseudo_inits` 를 도는 고리뿐입니다(6,088 파일에서 이름만 셈; gpl·linux 경로는 열지 않음). `swapconf` 의 몸은 `dumplo = 0;` 하나로 같고, `configure` 와 고리는 다릅니다(원본은 수만큼 부르고 차례를 넘김). 나머지는 원본 바이트에서 씁니다(D024). SunOS 글은 보지 않습니다(D237).

### 1036.2 방법
1. 새 도구 `10_tools/reconstruction/m4_sparc_acfm.py`: `m4_sparc_promm.py` 에서 단언 치환으로 만듭니다(앞 도구 불변). 바탕 스테이지 `m3p1035-stage`(948 파일, 1a6c817b, §1035 기록 e661c87e 에 고정).
2. 후보: 머리(형·선언)와 몸 C 하나. 유닛 하나 `autoconf`(`src/machdep/sparc/autoconf.c`; 가칭). 꼴은 F1 하나입니다. 더 나눈 꼴은 시험하지 않습니다(글이 모두 8 맞춤이라 나눔을 가리지 못함; 첫머리의 변수 넷과 static 함수들이 [0xf00b0638, 0xf00b0cc0) 을 묶는 것은 §1033).
3. 실기 run `m4p1036-sparc-pNN`(명령 2), 앞뒤 도구 지문, 최대 30 번. 진단 run 은 따로 세고 후보로 쓰지 않습니다.
4. 관문은 §1034 의 것에서 다음만 바뀝니다: 갈래표와 `__bss` 없음; 자료의 재배치는 정확히 일곱 자리이고 L1 비교가 행선지를 봄; 지역 자료 기호는 +140·+168 둘; 제 공통 기호 아홉과 크기(`_top_devinfo`·`_dkn` 8(4 B 변수를 컴파일러가 8 로 올림; 1036.5), `_dk_ivec` 256, `_dk_read` 와 다섯 배열 128); 원본 검사에 변수의 첫값과 포인터의 행선지, 빈 글 +736, 쓰이지 않는 글 +624.
5. 판정: `__bss` 가 없으므로 `supported`(OBJECT_MATCH)만 합격입니다.
6. 출처 재기: 지지된 글을 §1019 의 도구로 참조 파일 모두와 견줍니다.
7. 시험 `test_m4_sparc_acfm.py`, 비교 두 번, 독립 검증 `scratch/p1036/verify1036.py`, 앞 검증기는 `verify1035.py` 하나. **예측 BAD 셋**(45/48): "D373 last", git 경로 집합, 되돌린 나무(HEAD 의 07 에 §1035 의 두 파일이 들어감).

### 1036.3 하지 않는 것
07·앞 도구·앞 기록 변경, 받아들임, 링크·부팅, 커밋, 푸시는 하지 않습니다. A·F 묶음은 다루지 않습니다. 다른 07 파일의 `struct dev_info` 를 56 B 로 고치는 일은 하지 않습니다(받아들일 때의 열린 것으로 적음). SunOS·gpl·linux 글은 열지 않습니다.

### 1036.4 codex 교차검토와 판정(코딩 전; 주장마다 원본 바이트와 파일로 다시 확인, `scratch/p1036/check1036codex.py`·`own1036.py`)
| codex 주장 | 확인 | 판정 |
|---|---|---|
| 1. 42 항목·여섯·988 B·아홉과 둘·포인터 일곱·글 44 와 빈 글; `_gen.out` 의 +74 는 낱말 0xa00 을 글로 잘못 본 것 | 제 셈과 같음 | ✅ 도구는 변수 자리를 글에서 뺌 |
| 2. 공통 기호 넷은 정의가 없음; 그 밖에 정의가 없는 이름 여섯 | 같음 | ✅ |
| 2-2. `_dk_bps` 는 앞 run 에서 16 B 인데 여기서는 디스크 번호로 씀 | `init_main.o` 의 다섯 모두 16, 원본 간격 128, `_dk_ndrive` 4, `_dk_mspw` 16 | ✅ 뜻을 더 봄: 32 칸으로 적은 다른 객체가 있음. 다섯을 후보의 공통 기호에 넣음 |
| 3. `_decode_address`: 같은 비교는 모두 부호 없음; "obmem" 을 넣고 떨어지는 꼴은 첫 탐침으로 알맞음 | +88·+176 `bgu`, +80·+96·+116 `be` | ✅ |
| 3-2. `_bustype`: 부호 있는 오른쪽 옮김 20·16 뒤 부호 없는 견줌 | `sra` 둘, `bgu`·`bcs` 넷 | ✅ |
| 4. 두 범위 함수: 맞는 때만 포인터를 옮기고, 맞지 않으면 같은 것을 다시 봄 | 옮기는 명령은 맞는 갈래에만 있음(+144·+152, +148) | ✅ 1036.1 의 "다음을 봄" 을 고침 |
| 5. 0xf00b07e4: "intr" 먼저, 그 다음 "interrupts", 끝은 함께 씀; 범위 꼬리의 갈래 | 갈래 명령 19 곳의 행선지를 봄 | ✅ 글의 겹침은 컴파일로 봄 |
| 6. 형과 부호(`_finddev` 는 16 비트로 자름, `_sbusslot` 은 부호 없음 등) | `sll`·`sll`·`sra`, `sth`, `ldsb`, `bcc`·`bleu`·`bcs` | ✅ |
| 7. 도구: 자료 재배치 검사, 지역 자료 자리를 정확히, +72 를 글에서 빼기, +736 과 +624 를 따로 봄, 상수 둘 {0xf00b103c, 0xf00b105c}, 꼴 하나 | 도구를 읽음; 상수 둘의 낱말 0x113c3fff·0x113c0000. 앞의 것은 이미지 범위 밖이라 지금 검사에는 걸리지 않으나 함께 적음 | ✅ |
| 8. `verify1035.py` 45/48, 그 셋 | 직접 돌림: 같음 | ✅ |
| 9. 자료 이름은 18 이 아니라 21; `__bss` 와 이름·형의 표현 | `_facts.out` 24 줄 가운데 이름 21 | ✅ **제 셈이 틀림**; 고침 |

### 1036.5 실행(2026-12-20)
- 도구 `m4_sparc_acfm.py`(`scratch/p1036/make_acfm.py` 가 만듦)와 시험 11/11. 원본 검사 참.
- **p01**: 함수 42 가운데 30 이 자리를 빼면 원본과 같고, 자료 988 B 의 내용이 모두 같음.
- **결과를 본 뒤 고친 관문 하나**: 공통 기호 `_top_devinfo`·`_dkn` 을 4 B 로 적었으나 컴파일러는 공통 기호를 8 의 배수로 올립니다(§922 에서 이미 안 사실인데 제가 빠뜨림). 8 로 고친 도구로 p01 을 다시 비교해도 판정(`gate`)은 같습니다. p01 의 앞 비교도 남겼습니다.
- **진단 run 다섯**(`m4p1036-diag-f1`–`f5`): 남은 열두 함수마다 맞는 꼴을 찾음.
  - `_getprop`·`_setcputype`: 다른 값보다 작은 `case` 하나가 기본 갈래로 감(`case -1` 로 적음; 값은 바이트로 정해지지 않음).
  - `_bustype`: `page >> 20` 을 CPU 를 가리기 전에 셈. `_machineid`: 변수에 두 번에 나누어 넣고 둘째는 더하기.
  - `_decode_address`: `ukbuf[6]` 에 먼저 쓰고 이름을 정함. `_remdk`: 여섯 칸을 한 줄의 이은 대입으로 지움. `_slaveslot`: `1 << slot` 을 변수에 둠.
  - `_map_regs`: 오프셋·더한 길이·공간을 제 변수에 두고, 돌려주는 주소는 `map_alloc` 이 준 값의 변수와 다른 변수.
  - `_fill_devinfo`(가칭)는 `strcmp` 의 인자 차례, `_init_opslist`(가칭)·`_attach_devs`·`_finddev` 는 반복 변수의 꼴.
- **p02**: 합격. 비교 두 번이 같음.

### 1036.6 결과
| 유닛 | 텍스트 | 함수 | 자료 | `__bss` | 판정 |
|---|---|---|---|---|---|
| `autoconf`(C) | 4,708 B 같음 | 42/42 | 988 B 같음(재배치 일곱) | 없음 | `supported`(OBJECT_MATCH) |

- 한 파일 꼴만 시험했습니다. 원본이 한 파일이었다는 증명은 아닙니다.
- **출처**(§1019 도구, 참조 6,001 파일): 100 낱개 이상인 함수 가운데 참조 글과 가까운 것은 없고, 24 낱개 넘게 이어 같은 곳도 없습니다. 40–99 낱개에서 걸린 여섯(`_sbus_config`·`_find_devops`·`_have_slave`·`_pseudoconfig`·`_sbusslot`·`_find_slave_devinfo`; 0.608–0.739)은 관계없는 짧은 목록 훑기 함수와의 우연으로 봅니다. `_swapconf` 의 한 문장 `dumplo = 0;` 은 NeXTMach `next/autoconf.c` 에도 있습니다.
- 기록 `09_validation/reconstruction/m4-sparc-autoconf-1036-20261220.json`(40ab1d68; 두 번 만들어 같음). 독립 검증 `scratch/p1036/verify1036.py` 27/27, `verify1035.py` 45/48(예측한 셋).
- 07 은 바꾸지 않았고 받아들인 것은 없습니다. M4 장부는 799 그대로입니다. 받아들이면 835 이고 남는 M4 는 194 항목·48,844 B 입니다.
- **원본의 이상한 점**(그대로 둠): `_map_regs` 는 오프셋을 더하지 않은 크기로 쪽 수를 셈; `_unmap_regs` 는 `pmap_remove` 의 셋째 인자로 오프셋을 넘김; 두 범위 함수는 맞는 범위가 없는 항목에서 앞으로 나가지 않음; 0xf00b0aa8 은 아무도 부르지 않음.
- **열린 것**: 공통 기호 아홉의 임자(디스크 통계 배열 다섯은 받아들인 `init_main.o` 에서 16 B, 원본은 128 B), 다른 07 파일의 `struct dev_info`(48 B; 원본은 56 B 를 잡음)와 이 구간 함수들의 선언, 파일 나눔, 이름과 형(모두 가칭).

## 1037. M4-SPARC-105 — D375: §1036 p02 의 장치 자동 구성 42 함수를 SPARC 덮어쓰기 새 파일 `autoconf.c` 하나로 07 에 반영(코딩 전 계획, 2026-12-20; 실기는 컴파일만; §1035 꼴)

### 1037.1 사실(python; `scratch/p1037/facts1037.py` → `_facts.out`, `decl1037.py`, `iface1037.py` → `_iface.out`)
- 새 파일 하나(D375): `src/machdep/sparc/autoconf.c`(42 함수, 텍스트 [0xf00b060c, 0xf00b1870) 4,708 B, 자료 [0xf011c3d0, 0xf011c7ac) 988 B, `__bss` 없음, 공통 기호 아홉). 이 경로는 07 과 바탕 스테이지에서 비어 있습니다. 이름은 m68k 의 같은 구실 파일 `machdep/m68k/autoconf.c` 를 따른 가칭입니다.
- 바탕: `m3p1035-cc`(590 RUN·296 EXPECT, 마지막 `V1035__S4_064__atou.o`, cmd 51f19b02), `m3p1035-stage`(948·replaced 73·added 66, 1a6c817b), 관문 95, `SPARC_C` 106, `stage_sparc.py` 0349e59c, 그 시험 52fa47ba, PROVENANCE 1,403(e106feb5)·MODIFICATIONS 964(419df8d4) 줄, README 75edbc4e, `__bss` 가 있는 객체 39.
- 새 외부 정의 45(함수 36, 자료 9)는 바탕 296 객체의 정의·공통 기호와 겹치지 않습니다. 공통 기호 아홉 가운데 다섯(`_dk_bps`·`_dk_seek`·`_dk_time`·`_dk_wds`·`_dk_xfer`)은 `init_main.o` 에도 공통 기호로 있고 거기서는 16 B, 여기서는 128 B 입니다(원본에서 다음 기호까지 128 B). 공통 기호끼리이므로 링크 때 큰 쪽이 됩니다(링크는 이번에 하지 않음). 나머지 넷은 정의가 없던 이름입니다.
- 밖에서 쓰는 이름 33 가운데 바탕에 정의도 공통 기호도 없는 것 여섯: `_av_opstab`·`_cdevsw`·`_nchrdev`·`_pseudo_inits`(구성 파일), `_map_alloc`(묶음 A), `_kernel_pmap`. 아직 남은 링크 의무로 적습니다(새 정의나 새 이름이 아님). `_dk_time` 은 앞에도 공통 기호가 있었으므로 새로 풀린 이름이 아닙니다. `init_main.c`·`kern_clock.c` 는 앞의 네 칸만 씁니다(`DK_NDRIVE` 4).
- **원천과 고지**: `swapconf` 의 문장 하나 `dumplo = 0;` 이 NeXTMach mk-108.1 `next/autoconf.c` 409–415 줄과 같고, `configure` 와 `dkn`(45 줄의 공통 기호 `int dkn;`)은 이름이 같고, `pseudoconfig` 는 `bus_find`(119–120 줄)처럼 `pseudo_inits` 를 돕니다(꼴은 다름: 여기는 `ps_count` 로 끝나고 차례를 넘겨 여러 번 부름; 칸 이름 `ps_count`·`ps_func` 는 NeXTMach `src/config/mkioconf.c` 495–497 줄의 것). 그래서 이 파일의 NeXT 고지(1–18 줄, HISTORY 포함)를 넣습니다(D013; §1035 에서 `prom_strcmp` 에 고지를 넣은 것과 같은 기준; 판단은 사용자, D017). 나머지는 원본 바이트에서 썼습니다(D024). 100 낱개 이상 함수 가운데 참조 글과 가까운 것은 없습니다(§1036.6).
- 다른 07 파일의 선언과 다른 곳: `apply_range_to_range`·`apply_range_to_reg` 는 `fillsysinfo.c`·`fpu.c` 가, `attach_devs` 는 `dma.c`·`espdma.c` 가, `walk_devs`·`walk_layer` 는 `devpath.c`·`memlist.c`·`obio.c`·`peekpoke.c` 가 `int` 로 선언함(여기서는 `void`; `walk_devs` 는 `consconf.c` 도 `void`). `attach_devs` 는 `lebuffer.c`·`ledma.c`, `configure` 는 `unix_startup.c`, `setcputype` 은 `sparc_init.c`, `report_dev` 는 `s24.c`·`lebuffer.c`·`ledma.c` 가 선언 없이(곧 `int` 로) 부릅니다. `walk_devs`·`walk_layer` 에 넘기는 함수는 `devpath.c` 에서 구조체 포인터를, `consconf.c` 에서 `int` 를 돌려주는데 여기서는 `void (*)()` 로 부릅니다. 돌려준 값은 어디서도 쓰지 않습니다. `struct dev_info` 는 여기서 56 B 이고 다른 파일 아홉은 앞의 48 B 만, 여섯은 이름만 적었습니다. 그 파일들은 이 구조체를 할당하거나 배열로 쓰지 않으므로(`zs_common.c` 의 것은 포인터의 배열) 칸의 자리는 같습니다. 근거 노트에 적고 고치지 않습니다.

### 1037.2 방법
1. **n01 글**(`scratch/p1037/make_n01.py`): 고지(원문 바이트 그대로) + `Modified` 줄 + 제 머리말 + p02 공통 머리의 형·매크로·선언·공통 기호(밖의 이름은 모두 쓰임; 칸 몇은 직접 쓰이지 않으나 배치에 필요; 바이트 그대로) + C 몸(바이트 그대로). 고치는 데 세 번(n01–n03)까지만 씁니다.
2. **글 탐침(07 을 고치기 전)**: 스테이지 `m4p1037-nNN-stage`(m3p1035-stage + 한 파일), run `m4p1037-sparc-nNN`(p02 의 두 줄, 나가는 이름만 바꿈). 관문·자료 검사·`judge` 는 `m4_sparc_acfm.py` 의 함수를 그대로 씁니다. `supported`(OBJECT_MATCH)여야 하고, p02 객체와 디버그 기호 말고는 머리 값·절·바이트·재배치·기호(공통 기호 포함)가 같아야 합니다(`m4_sparc_sptadopt.py` 의 `same_code`; 떼는 번호는 두 쪽 모두 0 이어야 함). 공통 기호는 정확히 아홉과 그 크기여야 하고 `__bss` 절이 없어야 합니다.
3. **07 기록**(`scratch/p1037/write1037.py`): 파일(644), PROVENANCE 한 행(`authored+nextmach`), MODIFICATIONS 한 행, README 46 번 항목 끝 한두 문장, 새 근거 노트 `06_reconstruction/evidence/sparc-autoconf.md`. 앞 노트·앞 파일은 고치지 않습니다.
4. **되돌린 나무**: 새 도구 `pre1037_tree.py`·`pre1037.json` 이 새 파일과 문서의 §1037 행·문장만 뺍니다(앞 문서의 해시로 확인). 그 나무 안에서 `pre1035_tree.py` 를 그대로 돌립니다.
5. **`stage_sparc.py`**: `--plan 1037`(`SPARC_C` 하나, `PS1037`, `STAGE_1035`, `precheck_1037` 세 항목). 관문은 먼저 `pre1037_tree.py` 나무로 옮겨 `sparc1035` 를 만들고 그 안에서 앞의 것을 그대로 만듭니다. 시험 `test_precheck_1037`.
6. **전체 재컴파일** `m3p1037-cc`: 바탕 590 줄(접두 `V1037__`) + 탐침 두 줄(나가는 이름 S4_065 `autoconf.o`), 정식 `m3p1037-stage` 에서. 바탕 296 객체와 로그 590 개는 파일째 같아야 합니다.
7. **반영 비교**(새 도구 `m4_sparc_acadopt.py compare`, 두 번 같음): 새 객체가 탐침 객체와 같고 2 의 판정을 다시 통과, `__bss` 객체 집합은 그대로 39, 고지·문서 행·관문. 하나라도 거짓이면 받아들이지 않습니다.
8. **시험·회귀·검증**: 새 도구 시험, stage 시험, 회귀 121 + §1037 만 되돌린 나무에서 `pradopt compare` = 122, 독립 검증 `scratch/p1037/verify1037.py`, 앞 검증기 `verify1036.py`.

### 1037.3 예측
- 스테이지 949·replaced 73·added 67. 관문 96. RUN 592·EXPECT 297. `SPARC_C` 107. PROVENANCE 1,404·MODIFICATIONS 965 줄. `__bss` 객체 39.
- M4 장부 799 → **835** = OBJECT_MATCH 699(+36) + CBI 136. 이름 없는 여섯은 세지 않습니다. 남은 M4 194 항목(이름 없는 것까지)·48,844 B.
- `verify1036.py`: BAD 는 "plan … D374 last" 와 "git …" 둘, 25/27.

### 1037.4 하지 않는 것
링크·부팅·커밋·푸시. 앞 도구·기록·근거 노트 변경(`stage_sparc.py` 와 그 시험에 새 계획을 더하는 것은 예외). 몸의 코드 변경(원본의 특이한 점도 그대로). 다른 파일의 선언이나 `struct dev_info` 맞추기. 구성 파일·A·F 묶음. x86 전체 재빌드. SunOS·Linux·gpl 글을 보는 일(D237·D055).

### 1037.5 codex 교차검토(코딩 전, 2026-12-20, 읽기 전용, 물음 9)와 제 확인
확인 도구: `scratch/p1037/check1037.py`(codex 답을 받기 전의 제 확인), `check1037codex.py` → `_check1037codex.out`.

| codex 주장 | 제 확인 | 판정 |
|---|---|---|
| 1. 1037.1·1037.3 의 수는 모두 맞음 | `_facts.out` 과 같음 | ✅ |
| 2. 머리말: `kfree()` 가 `map_alloc()` 이 준 것을 받는다는 말은 오프셋이 0 이 아니면 틀림 | n01 854–858 줄: `kfree(addr, size)`, `addr` 는 오프셋이 붙은 채 | ✅ **제 글이 틀림**; 머리말을 고침 |
| 2-2. "쓰는 부분만 선언" 은 지나친 말 | `struct dev_info` 를 적은 다른 15 파일: 아홉은 48 B 까지 전부, 여섯은 이름만 | ✅ 고침 |
| 3. `dkn` 은 36 이 아니라 45 줄 | 원문을 엶(codex 답을 받기 전에 제 확인에서도 나옴) | ✅ **제 줄 번호가 틀림**; 고침 |
| 3-2. `pseudoconfig` 는 `bus_find` 119–120 줄과 `mkioconf.c` 495–497 줄의 같은 표를 도므로 적을 것 | 원문을 엶: 끝내는 조건과 부르는 꼴은 다름, 칸 이름은 같음 | ✅ 머리말과 노트에 적음 |
| 4. 아홉 이름의 정의는 296 객체 가운데 `init_main.o` 의 16 B 공통 기호 다섯뿐; `sys/dk.h` 는 네 칸; 큰 쪽이 남는 것은 링크 때의 예상 | 객체 296 을 읽음; `sys/dk.h` 47–58 줄, `kern_clock.c` 268 줄 | ✅ |
| 5. 선언 목록에 `lebuffer.c`·`ledma.c`(`attach_devs`), `unix_startup.c`(`configure`), `sparc_init.c`(`setcputype`)의 선언 없는 부름과, 넘기는 함수의 형을 더할 것 | 부르는 곳을 모두 찾음; `report_dev` 도 같음(`s24.c` 등) | ✅ 1037.1 을 고침 |
| 6. 도구: 공통 기호 아홉을 정확히, 번호 0, `__bss` 집합 앞뒤 같음, 고지 끝줄의 빈칸, README 에 앞 계획의 토큰을 다시 적지 않기 | 앞 도구의 `notices()` 는 `\n */` 로 끝나야 하므로 이 고지를 거절함; p02 에서 뗀 번호 0 | ✅ |
| 7. `pre1035_tree.py` 는 그 나무에서 그대로 돎; 나무마다 돌릴 시험 | 새 도구의 시험과 관문에서 실제로 돌려 확인 | ✅ |
| 8. `verify1036.py` 25/27 | 검사 둘의 글을 봄(D374 last, git) | ✅ |
| 9. 미리 검사 항목은 셋; "모두 쓰인다"는 지나친 말; `pmap_remove` 의 셋째 인자는 끝 주소이므로 실행 때의 문제 | `decl1037.py`; `pmap.c` 825 줄 | ✅ 고침. 원본이 그러하므로 글은 그대로 둠 |

### 1037.6 결과(2026-12-20) — **받아들임: M4 장부 799 → 835(OBJECT_MATCH 699 + CBI 136)**
- 07: 새 파일 하나 `sparc/src/machdep/sparc/autoconf.c`(6b5b7834, 917 줄). 컴파일한 글은 첫 판 n01 하나입니다.
- 글 탐침(07 을 고치기 전, run `m4p1037-sparc-n01`, 기록 `09_validation/reconstruction/m4-sparc-autoconfn-1037-20261220.json`, 5682ea5c)과 반영 run(`m3p1037-cc`, 기록 `09_validation/reconstruction/m4-sparc-autoconf-adopt-20261220.json`, 084ec59e): 두 run 의 새 객체는 파일째 같고, 비교는 각각 두 번 같음.
  - 42 함수 모두 MATCH, 자료 988 B 같음, 공통 기호 아홉과 크기가 정확하고 `__bss` 는 없음: OBJECT_MATCH.
  - §1036 p02 객체와 디버그 기호 말고 모두 같음(기호의 차례도 같음).
  - 앞의 296 객체와 로그 590 개는 파일째 같음.
- 스테이지 949·73·67, 관문 96 모두 참, RUN 592·EXPECT 297, PROVENANCE 1,404·MODIFICATIONS 965 줄, `__bss` 객체 39: 모두 예측대로.
- 되돌린 나무: 새 파일만 빠지고, 커밋된 07 파일은 모두 HEAD(36b3ba48a)와 같음. 그 안의 §1035·§1032·§1030·§1028 나무는 §1035 때의 것과 07 이 파일째 같음. 회귀 122(115 + 뒤의 비교 일곱) 모두 같음(도구 해시는 `stage_sparc.py` 만 다름). 시험 모두 통과(새 도구 10, stage 101 + 1 넷).
- 독립 검증 `scratch/p1037/verify1037.py` 45/45, 앞 검증기 `verify1036.py` 25/27(예측한 둘만 BAD).
- 남은 M4: **194 항목·48,844 B**(검증기가 §1021 기록과 원본의 이름에서 따로 다시 셈). 이 가운데 [0xf00aaf0c, 0xf00b1870) 은 15,940 B(A 348, F 15,592).
- **내 잘못과 고침**: (1) 계획 첫 판에 NeXTMach `dkn` 의 줄을 36 으로 적었습니다(맞는 값 45). (2) 글의 머리말에 `unmap_regs` 가 `map_alloc` 이 준 것을 `kfree` 에 넘긴다고 적었으나, 오프셋이 붙은 주소를 넘깁니다. 컴파일하기 전에 고쳤습니다. (3) 전체 run 의 첫 명령에 `ST=` 를 빠뜨려 시작되기 전에 멈췄습니다(§1032·§1035 와 같은 잘못; run 번호는 쓰이지 않음).
- **정해지지 않은 것**: 공통 기호 아홉의 임자(디스크 통계 배열 다섯은 `init_main.o` 에 16 B 공통 기호로도 있음; 링크 때 큰 쪽이 남는지는 보지 않음), 파일 나눔(한 파일 꼴만 시험), 다른 파일의 선언과 형이 다른 곳(1037.1), 아직 정의가 없는 바깥 이름 여섯, 구조체·칸·파일 이름(가칭), 라이선스 판단(사용자). 링크·부팅은 하지 않았습니다.

## 1038. M4-SPARC-106 — D376: 부동소수점 에뮬레이터 묶음 F 와 `_map_alloc`·`_map_free` [0xf00aaf0c, 0xf00aed50) 15,940 B 의 나눔 조사(2026-12-20; 읽기 전용, 07·10_tools 불변, 실기 run 없음; §1033 꼴)

### 1038.1 사실(python; `scratch/p1038/dis1038.py`·`facts1038.py`·`layout1038.py`·`refs1038.py`·`own1038.py` → `_*.out`; 훑기는 `scratch/p1024/flow.py` 그대로)
- **구간**: 43 항목(이름 없음 13), 모두 `save` 로 시작합니다. A [0xf00aaf0c, 0xf00ab068) 348 B·2, F [0xf00ab068, 0xf00aed50) 15,592 B·41. 남은 M4 48,844 B 의 32.63 %.
- **자료**: 두 묶음 모두 자기 자료를 쓰는 명령이 없습니다. F 의 것은 `__data` 맨 앞의 SCCS 글 32 B(`@(#)div.c 1.11 92/07/21 SMI`)뿐이고 사용자가 없습니다. `__bss`·COMMON 도 없습니다. A 는 `_page_mask`·`_kernel_map`·`_kernel_object` 를 읽습니다.
- **밖에서 들어오는 곳**: `_fpu_simulator`(`_fp_runq` 하나), `_fp_emulator`(`_fp_is_disabled` 하나), `_map_alloc`(`_map_regs` 하나, `_s24ConfigDisplay` 둘). `_map_free` 를 부르는 곳은 없습니다.
- **밖으로 나가는 부름**: F 는 `_fuword`·`_fubyte`·`_suword` 셋뿐. 함수 주소는 `_fpu_simulator` 가 `midasm.s` 의 `__fp_read_pfreg`·`__fp_write_pfreg` 를, `_fp_emulator` 가 F 안의 `__fp_read_vfreg`·`__fp_write_vfreg` 를 상태 구조체에 적습니다. 레지스터를 거친 부름 15 곳은 모두 이 두 칸을 부릅니다(20 이 아홉, 24 가 여섯).
- **갈래표**: 텍스트 안 갈래표 10 개(칸 수 53·16·8 과 6 이 일곱).
- **공통 구조체 셋**(칸은 바이트에서, 이름은 가칭)
  - 상태 구조체: 받아들인 `fpu.c` 의 `struct fsi_fpstate` 48 B 와 같은 것입니다. 쓰는 칸은 0(FSR 23–27 비트), 4(30–31), 8(28–29), 12(지금 예외), 16(레지스터 배열), 20·24(읽기·쓰기 함수), 28(FTT_IEEE 때의 부호 1543–1547), 32(주소), 40(읽기 1·쓰기 2)입니다. 36 과 44 는 F 가 건드리지 않습니다.
  - 풀어 놓은 수: 36 B. 0 부호, 4 갈래(0 영, 1 영이 아닌 유한, 2 무한, 4 조용한 NaN, 5 신호 NaN), 8 지수, 12–24 가수 네 낱말, 28 반올림 자리, 32 남은 자리.
  - 정밀도 값 0 정수, 1 단정밀, 2 배정밀, 3 확장.
- **꼴의 단서**
  - 단정밀·배정밀·확장의 첫 낱말은 구조체를 값으로 넘깁니다: 부르는 쪽이 스택에 한 벌 더 적고 그 주소를 넘깁니다(`__fp_pack` 에서 `_unpacksingle`·`_unpackdouble`, `__fp_unpack` 에서 셋). 명령 낱말도 그렇습니다: `_fp_emulator`(0xf00acaac·0xf00acb20)와 `__fp_iu_simulator`(0xf00ad010·0xf00ad020)가 부를 때마다 한 벌 더 적어 주소를 넘깁니다. 모두 "값으로 넘긴 구조체" 와 맞는 꼴이지만, 소스의 적는 법은 바이트만으로 정해지지 않습니다.
  - `U_f00ad810`·`U_f00adabc`·`U_f00add98` 은 나가는 첫 낱말의 부호·지수·가수를 비트 필드로 씁니다(확장의 가수 윗부분은 `sth` 16 비트).
  - 갈래를 견줄 때 부호 있는 비교(`bge`·`bg`)와 `switch` 의 부호 없는 비교(`bgu`)가 섞여 있어, 열거형을 `int` 로 바꾸어 견주는 꼴을 살펴야 합니다.
  - `__fp_div` 는 거의 같은 고리 넷, `__fp_sqrt` 도 넷, `__fp_mul` 도 넷(앞 셋은 낱말이 0 이면 건너뜀)을 펼쳐 놓은 글입니다.
- **A 와 참조 글**: `_map_alloc` 의 뒤쪽은 NeXTMach `vm/vm_kern.c:115` 의 `kmem_alloc` 과 같은 차례입니다(`vm_map_find(…, 0, 0, &addr, size, TRUE)` → 주소 − `VM_MIN_KERNEL_ADDRESS` → `vm_object_reference(kernel_object)` → 잠금 → `vm_map_delete` → `vm_map_insert` → 풀기). 07 의 SPARC `vm_kern.c` 173–178 줄에도 같은 글이 있습니다. 받아들일 때 CMU 고지를 넣을 대상입니다. 가운데의 맞춤 처리(84–176)는 참조 글에 없고, `_vm_map_remove` 와 두 번째 `_vm_map_find` 의 첫 인자로 `kernel_map` 이 아니라 `_kernel_object` 를 넘깁니다(원본 그대로 둘 것). **(§1039 에서 고침: 틀림. 100 의 `be,a` 는 건너뛰지 않을 때 지연 칸 104 를 무효로 하므로 두 부름 모두 `kernel_map` 을 받습니다.)**
- **참조 글의 이름**(6,102 파일, 낱말로 찾음; gpl·linux 경로와 GNU 고지 파일 24 는 열거나 세지 않음): 이름 30 개 가운데 나오는 것은 `map_alloc`·`fp_emulator`·`fpu_simulator` 셋이고, 모두 우리가 쓴 07 파일의 선언과 부름입니다. F 의 참조 글은 찾지 못했습니다. SunOS 글은 보지 않습니다(D237).

### 1038.2 나눔 판단(단서; 원래 파일의 증명이 아님)
| 묶음 | 텍스트 | B | 항목 | 내용 |
|---|---|---|---|---|
| A | [0xf00aaf0c, 0xf00ab068) | 348 | 2 | 커널 지도 주소 얻기·돌려주기; 다른 묶음과 부름이 없음 |
| F1 | [0xf00ab068, 0xf00ad5b0) | 9,544 | 14 | 덧셈·뺄셈·견주기·나눗셈·제곱근·명령 풀이·정수 명령·곱셈 |
| F2 | [0xf00ad5b0, 0xf00aed50) | 6,048 | 27 | 싸기·풀기·레지스터와 기억 읽기 쓰기·여러 낱말 도우미 |

- §1033 의 묶이는 구간 다섯(9,384 B)은 그대로이고, F1 과 F2 의 경계 0xf00ad5b0 은 어느 구간도 자르지 않습니다.
- F1 과 F2 는 원래 파일의 경계가 아니라 **탐침의 순서를 위한 나눔**입니다. F 안의 부름은 F1 → F2 129, F1 안 16, F2 안 59 이고 **F2 → F1 은 없습니다**.
- `div.c` 글은 F1 의 `__fp_div` 와 함께 둡니다(추정; 잇는 바이트 없음).

### 1038.3 방법
1. 기록 `09_validation/reconstruction/m4-sparc-fpsim-split-1038-20261220.json` 을 두 번 만들어 바이트째 같음을 봅니다.
2. 독립 검증 `scratch/p1038/verify1038.py`(`flow.py` 와 프로젝트 도구를 쓰지 않음): 항목·부름·갈래표·구조체 칸·자료·이름 찾기를 원본에서 다시 셉니다.
3. 앞 검증기(D246)는 `verify1037.py` 하나만, 예측을 먼저 적고 돌립니다.
4. 다음 제안(사용자 결정): **§1039 = A 와 F2 의 바이트 탐침**(29 함수, 6,396 B). 도우미와 구조체 셋을 먼저 굳히면 F1 이 그 위에 섭니다. 그 다음 §1040 = F1(14 함수, 9,544 B). 둘 다 맞으면 한꺼번에 07 에 반영합니다. 다 받아들이면 남은 M4 는 151 항목·32,904 B 입니다.

### 1038.4 하지 않는 것
실기 run, 07·10_tools·앞 기록 변경, 받아들임은 하지 않습니다. SunOS 글(D237)과 리눅스 코드(D055)는 보지 않습니다.

### 1038.5 codex 교차검토 판정(2026-12-20; gpt-6.2-sol·medium, 읽기 전용, 물음 8; 주장마다 원본 바이트로 다시 확인, `scratch/p1038/check1038codex.py` → `_check1038codex.out`)
| codex 주장 | 내 검증 | 판정 |
|---|---|---|
| 1. 항목·크기·밖의 부름이 맞음; 레지스터 부름은 칸 20 이 아홉, 24 가 여섯 | 부름 여덟 자리의 명령 낱말을 풀어 봄; 부름 15 곳을 함수마다 셈(8+1, 5+1) | ✅ 나누어 적음 |
| 2. 상태 구조체의 칸과 뜻, 부호 1543–1547 이 맞음 | `U_f00ac318` 1452–1612 를 읽음; verify1038 이 부호와 비트의 짝을 따로 확인 | ✅ 바꿀 것 없음 |
| 3. 갈래 1 은 비정규 수를 고른 것도 포함; 4 조용한·5 신호 NaN | `_unpacksingle` 56–236 을 읽음(비정규도 1 을 적고 `_fpu_normalize` 를 부름; 5 일 때만 예외 4) | ✅ 고침 |
| 4. 값으로 넘기는 꼴이 명령 낱말에도 넷 더 있음; 소스의 적는 법은 열림 | 아홉 자리의 앞 명령을 읽음 | ✅ **내가 빠뜨림**, 더함 |
| 5. "F1 → F2 쪽으로만" 은 틀림: 안쪽 부름도 있음 | 다시 세어 129·16·59·0 | ✅ **내 표현이 틀림**, 고침 |
| 6. `_map_alloc` 의 견줌이 맞음; 두 번째 `_vm_map_find` 는 마지막 인자가 0; 같은 차례가 곧 유래의 증명은 아님 | 84–176 과 216–240 을 읽음; 잠금 매크로(`07_kernel/src/vm/vm_map.h:368`–371)의 `timestamp++` 도 바이트와 맞음 | ✅ 받음. 고지는 증명이 아니라 같은 글을 따르기 때문에 넣습니다(라이선스 판단은 사용자) |
| 7. 갈래표 10 개·119 낱말; 고리는 셋 모두 넷; 곱셈만 앞 셋을 건너뛸 수 있음 | 뒤로 가는 분기와 곱셈의 `be` 를 모두 뽑음 | ✅ 바꿀 것 없음 |
| 8. 다음 탐침에서 살필 것 | 아래 1038.6 에 옮긴 것만 명령을 읽어 확인 | ✅ 받음 |

### 1038.6 결과(2026-12-20; 읽기 전용, 07·10_tools 불변, 실기 run 없음)
- 기록 `09_validation/reconstruction/m4-sparc-fpsim-split-1038-20261220.json`(81c366ab), 두 번 만들어 바이트째 같음. 독립 검증 `verify1038.py` 25/25. 앞 검증기 `verify1037.py` 는 42/45 이고, BAD 셋은 예측한 것(되돌린 나무와 HEAD 의 견줌 — `autoconf.c` 가 이제 HEAD 에 있음, D375 마지막, git 경로)입니다.
- **나눔**: A 348 B·2, F1 9,544 B·14, F2 6,048 B·27. F1 과 F2 는 탐침의 순서를 위한 것이며 원래 파일의 경계가 아닙니다. 원래 몇 파일이었는지는 바이트로 정해지지 않습니다.
- **내 잘못과 고침**: (1) F 의 부름이 "F1 → F2 쪽으로만" 간다고 적었으나 각 묶음 안의 부름도 있습니다. 맞는 사실은 F2 → F1 이 없다는 것입니다. (2) 값으로 넘기는 꼴에서 명령 낱말 넷을 빠뜨렸습니다. (3) `_map_alloc` 의 맞춤 처리 자리를 64 부터라고 적었으나 84 부터입니다(codex 가 아니라 다시 읽다가 찾음). (4) 이름 찾기 스크립트에 이름 수를 29 로 적었다가 30 으로 고쳤습니다(확인 줄이 멈춰 세웠고 결과에는 영향 없음). (5) 검증기의 검사 수를 돌리기 전에 26 으로 적었다가 실제 값 25 로 고쳤습니다.
- **다음 제안(사용자 결정)**: §1039 = A 와 F2 의 바이트 탐침(29 함수, 6,396 B; 07 불변). 살필 것:
  - `_map_alloc` 이 `kernel_map` 자리에 `_kernel_object` 를 넘기는 두 곳과, `_vm_map_remove` 의 결과를 보지 않는 것은 원본 그대로 둡니다. **(§1039 에서 고침: 틀림. 100 의 `be,a` 는 건너뛰지 않을 때 지연 칸 104 를 무효로 하므로 앞의 두 곳은 `kernel_map` 을 받습니다.)**
  - `_fpu_rightshift` 는 113 보다 크게 옮길 때 가수가 모두 0 이면 갈래만 0 으로 하고 반올림·남은 자리를 건드리지 않습니다. 0 이하이면 아무것도 하지 않습니다.
  - `__fp_read_word` 는 −1 을 읽으면 `_fubyte` 로 오류와 가릅니다. `_read_iureg` 는 0xf0000000 보다 큰 주소만 바로 읽습니다(부호 없는 비교, 같으면 바로 읽지 않음).
  - 싸는 함수 셋의 비트 필드와 `sth`, 부호 있는 갈래 비교와 부호 없는 `switch`, 칸 36·44 는 이름 없이 둡니다.

## 1039. M4-SPARC-107 — D377: 커널 지도 주소 얻기 A 와 부동소수점 싸기·풀기·도우미 F2(29 함수, 6,396 B)의 바이트 탐침(코딩 전 계획, 2026-12-20; 07 불변, 실기 컴파일만; §1036 꼴)

### 1039.1 사실(python; `scratch/p1039/facts1039.py` → `_facts.out`; 풀어 쓴 명령은 `scratch/p1038/_dis.out`, 뜻은 §1038)
- **A** [0xf00aaf0c, 0xf00ab068) 348 B, `_map_alloc`(296, 프레임 112)·`_map_free`(52). **F2** [0xf00ad5b0, 0xf00aed50) 6,048 B, 27 함수. 둘은 이어져 있지 않습니다(사이가 F1 9,544 B).
- 이름 없는 것 여덟(모두 F2 안에서만 부름): 0xf00ad5b0(72 B), 0xf00ad5f8(288), 0xf00ad718(248), 0xf00ad810(684), 0xf00adabc(732), 0xf00add98(600), 0xf00ae27c(108), 0xf00ae504(284). static 으로 봅니다.
- 자료·`__bss`·제 공통 기호는 없습니다. 갈래표는 넷, 각 6 칸(24 낱말): 0xf00ad718 +40, 0xf00ad810·0xf00adabc·0xf00add98 +68. `unimp` 는 없습니다.
- 밖의 이름: 부르는 것 열(`_lock_done`·`_lock_write`·`_vm_map_delete`·`_vm_map_find`·`_vm_map_insert`·`_vm_map_remove`·`_vm_object_reference` 는 A, `_fubyte`·`_fuword`·`_suword` 는 F2)은 앞 run 에 정의가 있고, 읽는 것 셋(`_kernel_map`·`_kernel_object`·`_page_mask`)은 앞 run 의 공통 기호입니다.
- 이미지 범위 안의 **상수**로 쓰는 `sethi` 는 하나: `_read_iureg` +88(0xf00aed20)의 0xf0000000. 나머지 범위 안 `sethi` 는 갈래표의 시작 넷과 A 의 전역 셋입니다.
- 이름 있는 21 개는 앞 run 의 다른 객체와 겹치지 않습니다.

### 1039.2 방법
1. 새 도구 `10_tools/reconstruction/m4_sparc_fpum.py`: `m4_sparc_acfm.py` 에서 단언 치환으로 만듭니다(앞 도구 불변). 바탕 스테이지 `m3p1037-stage`(949 파일, 1c0c6247, §1037 기록 084ec59e 에 고정).
2. 유닛 둘(파일 이름은 가칭): `map_alloc.c`(A; 제 머리, 헤더는 `mach/vm_param.h`·`vm/vm_kern.h` — 이 줄기는 `kern/cpu_number.h` 를 부르지 않아 공통 기호 `_master_cpu` 가 생기지 않음), `fpu_unpack.c`(F2; 제 머리에 형 — 상태 구조체 48 B, 풀어 놓은 수 36 B, 단·배·확장의 첫 낱말 비트 필드). 명령은 유닛마다 `-M` 과 `-c` 하나씩, 모두 4 줄. 꼴은 `AF2` = {둘 모두} 하나입니다.
3. 글은 원본 바이트에서 씁니다(D024). `_map_alloc` 의 뒤쪽은 07 의 `vm_kern.c` `kmem_alloc_prim`(125 줄부터; 같은 차례는 173–178 줄)과 같은 차례이므로 그 매크로(`round_page`·`trunc_page`·`vm_map_lock`·`vm_map_unlock`·`VM_MIN_KERNEL_ADDRESS`)를 씁니다. `kernel_object` 를 지도 자리에 넘기는 두 곳은 원본 그대로 둡니다(이 전제는 틀렸음; 1039.5).
4. 실기 run `m4p1039-sparc-pNN`, 앞뒤 도구 지문, 최대 30 번. 진단 run 은 따로 세고 후보로 쓰지 않습니다.
5. 관문: §1036 의 것에서 갈래표 검사(§1034 의 것)를 살리고 자료·`__bss`·지역 자료 기호는 없어야 합니다. 원본 검사에 갈래표 24 낱말의 행선지(갈래마다 정확히), 여덟 static 을 부르는 곳과 횟수, 그 자리에 원본 기호가 없음을 넣습니다. 두 구간은 따로 봅니다. 더하는 관문: 정의되지 않은 이름이 유닛마다 정확히 정한 것(A 10, F2 3)이고 공통 기호는 하나도 없음; 주소를 만드는 아래쪽 16 자리(`LO10`)가 정확히 원본의 자리; 자료 구역이 없음.
6. 판정: 두 유닛 모두 `supported`(OBJECT_MATCH)만 합격입니다.
7. 출처 재기: 지지된 글을 §1019 의 도구로 참조 파일 모두와 견줍니다(gpl·linux 경로 제외).
8. 시험 `test_m4_sparc_fpum.py`, 비교 두 번, 독립 검증 `scratch/p1039/verify1039.py`, 앞 검증기는 `verify1038.py` 하나. **예측 BAD 셋**(도구를 더한 뒤 22/25): "D376 last", git 경로, "07_kernel and 10_tools as in HEAD"(도구 둘이 늘어남).

### 1039.3 하지 않는 것
07·앞 도구·앞 기록 변경, 받아들임, 링크·부팅, 커밋, 푸시는 하지 않습니다. F1 은 §1040 입니다. SunOS·gpl·linux 글은 열지 않습니다(D237·D055).

### 1039.4 codex 교차검토와 판정(코딩 전; gpt-6.2-sol·medium, 읽기 전용, 물음 9; 주장마다 원본 바이트와 파일로 다시 확인, `scratch/p1039/check1039codex.py` → `_check1039codex.out`)
| codex 주장 | 확인 | 판정 |
|---|---|---|
| 1. `_map_alloc` 의 부름 여덟과 인자, 매크로가 맞음(codex 도 저도 +112·+160 의 첫 인자를 `kernel_object` 로 잘못 봄; 1039.5); `vm_kern.h`·`vm_param.h` 만 쓰면 `_master_cpu` 가 없음 | 68·112·140·144·160·204·232 를 읽음; run m3p1037-cc 의 `-M` 출력 229(vm_map.c)에 `cpu_number.h` 없음, 337(vm_kern.c)에 있음 | ✅ 머리에 반영 |
| 2. 반올림 둘의 뜻(방향 0–3, 자리올림, 짝수 맞춤); 방향 3 이 앞 함수는 부호 그대로, 뒤 함수는 0 이 아님 | 12–68, 12–276 을 읽음 | ✅ |
| 3. 정수 싸기의 표와 비교의 부호 | 표 24 낱말을 모두 풀어 같음 | ✅ |
| 4. 싸는 셋의 표와 순서; 배정밀만 비정규에서 지수 0 을 한 번 더 씀 | 배정밀 388·392 에 같은 가리개가 다시 나옴, 단정밀 368–384 에는 없음 | ✅ 글에 반영 |
| 4-2. 확장의 유한 포화 경로는 넷째 낱말을 건드리지 않음 | 512 의 −1 이 520 의 `b ->588` 로 가서 588 `st %o0,[%i5]` 로 쓰임 | ❌ **틀림** |
| 5. `__fp_pack`: 확장 정밀에서 옮김 수는 늘 49, 지수 보정만 49 또는 49−t; 값 넘기기는 꼴일 뿐 정해지지 않음 | 384–448 을 읽음 | ✅ 원본 그대로 둠 |
| 6·7. 푸는 함수와 도우미의 뜻 | 제가 따로 읽은 것과 같음(표본 39 명령을 다시 풂) | ✅ |
| 8. 자료가 없는 유닛은 지금 관문(`data_relocs_check`)에서 늘 떨어짐; 표는 행선지를 정확히; 정의되지 않은 이름·공통 기호는 유닛마다 정확히; `LO10` 자리도 볼 것 | 도구를 읽음: 자료 구역이 하나가 아니면 거짓을 돌려줌 | ✅ 관문에 더함(1039.2-5) |
| 8-2. `verify1038.py` 는 지금 git 경로와 D376 마지막만 BAD, 도구를 더하면 셋 | 커밋 뒤 직접 돌린 값 24/25(git 경로), D377 을 더했으므로 하나 더 | ✅ 예측에 "도구를 더한 뒤" 를 적음 |
| 9. 같은 차례는 `kmem_alloc` 이 아니라 `kmem_alloc_prim` 안에 있음; 상수 `sethi` 의 표현; `trunc_page`; 꼴 이름 F1 이 묶음 F1 과 헷갈림 | 07 과 스테이지의 `vm_kern.c` 125·174 줄을 봄 | ✅ **제 표현이 틀림**; 고침 |

### 1039.5 실행(2026-12-20)
- 도구 `m4_sparc_fpum.py`(`scratch/p1039/make_fpum.py` 가 만듦)와 시험 10/10. 원본 검사 참.
- **p01**: 함수 29 가운데 19 가 자리를 빼면 원본과 같음(그 셋은 자리 값이 든 갈래표 낱말만 다름. 처음에 이 셋을 빼고 16 으로 잘못 세어 고침).
- **진단 run 넷**(`m4p1039-diag-d01`–`d04`): 남은 열마다 맞는 꼴을 찾음.
  - `_map_alloc`: **제가 §1038 부터 잘못 읽은 곳을 찾음.** +112 `_vm_map_remove` 와 +160 `_vm_map_find` 의 첫 인자는 `kernel_map` 입니다. 100 의 `be,a` 는 건너뛰지 않을 때 지연 칸(104, `_kernel_object` 의 `sethi`)을 무효로 하므로 `%l2` 는 36 에서 넣은 `_kernel_map` 쪽 그대로입니다. 두 기호는 주소의 아래 10 비트가 같아(832) 명령만 보면 가려지지 않습니다. `kernel_map` 으로 고치자 레지스터 나눔까지 같아졌습니다. codex 도 같은 잘못을 했습니다. `addr + (align - 1)` 의 묶음도 글에 남습니다.
  - 0xf00ad5b0: 결과를 변수 하나에 넣고 끝에서 돌려줌. 0xf00ad5f8: 지수를 먼저 올리고 첫 낱말을 적음. 0xf00ad718: 적은 값을 다시 읽어 부호를 바꿈.
  - `__fp_pack`: 지수 보정을 0 이상인 갈래부터 적음. `_unpacksingle`·`_unpackdouble`: 아랫부분을 `(가수 & 가리개) << n` 으로 적음. 0xf00ae504: 낱말을 셋째·둘째·넷째 차례로 `|` 하고 첫 가수 낱말을 제 변수에 둠.
  - `_fpu_rightshift`: n 비트 가리개를 먼저 만들고 네 낱말을 제 변수에 둠. `_read_iureg`: 레지스터 자리를 포인터 변수에 넣고, 창 포인터는 받은 인자를 그대로 옮겨 씀.
- **p02**: 합격. 비교 두 번이 같음.
- **결과를 본 뒤 더한 원본 검사 하나**: 상수 `sethi` 의 자리(시험이 빠진 것을 잡음). 더한 도구로 p01·p02 를 다시 비교해도 판정은 같고, 앞 비교도 남겼습니다.

### 1039.6 결과
| 유닛 | 텍스트 | 함수 | 자료·`__bss`·공통 기호 | 판정 |
|---|---|---|---|---|
| `map_alloc`(A) | 348 B 같음 | 2/2 | 없음 | `supported`(OBJECT_MATCH) |
| `fpu_unpack`(F2) | 6,048 B 같음(갈래표 24 낱말) | 27/27 | 없음 | `supported`(OBJECT_MATCH) |

- 두 유닛은 §1038 의 묶음이며 원래 파일의 증명이 아닙니다. F1 과 F2 가 한 파일인지는 F1 을 탐침한 뒤에도 바이트로 정해지지 않을 수 있습니다.
- **출처**(§1019 도구, 참조 6,001 파일): 100 낱개 이상인 함수 가운데 참조 글과 가까운 것은 없고, 24 낱개 넘게 이어 같은 곳도 없습니다. 다만 `_map_alloc` 은 NeXTMach `vm/vm_kern.c` `kmem_alloc` 과 차례가 같고 `_map_free` 는 같은 파일 219 줄 `kmem_free` 의 한 문장과 같으므로, 받아들일 때 CMU 고지를 넣습니다. 40–99 낱개에서 걸린 셋(0xf00ad5b0·`_fpu_error_nan`·`_fpu_cmpli`; 0.617–0.657)은 관계없는 짧은 함수와의 우연으로 봅니다.
- 기록 `09_validation/reconstruction/m4-sparc-fpunpack-1039-20261220.json`(66245537; 두 번 만들어 같음). 독립 검증 `scratch/p1039/verify1039.py` 23/23, `verify1038.py` 22/25(예측한 셋).
- 07 은 바꾸지 않았고 받아들인 것은 없습니다. M4 장부는 835 그대로입니다. 이 둘만 받아들이면 864 이고 남는 M4 는 165 항목·42,448 B, F1 까지 받아들이면 878 이고 151 항목·32,904 B 입니다.
- **원본의 이상한 점**(그대로 둠): `__fp_pack` 은 확장 정밀에서 지수가 아주 작을 때 지수를 49−t 만큼 고치면서 가수는 늘 49 만 옮김; `_map_alloc` 은 `vm_map_remove`·`vm_map_delete`·`vm_map_insert` 의 결과를 보지 않음.
- **다음 제안(사용자 결정)**: §1040 = F1 [0xf00ab068, 0xf00ad5b0) 9,544 B, 14 함수의 바이트 탐침(형과 도우미 선언은 이 절의 p02 에서 가져옴). 맞으면 A·F1·F2 를 함께 반영.

## 1040. M4-SPARC-108 — D378: 부동소수점 에뮬레이터의 셈과 명령 풀이 F1 [0xf00ab068, 0xf00ad5b0) 9,544 B, 14 함수의 바이트 탐침(코딩 전 계획, 2026-12-20; 07 불변, 실기 컴파일만; §1039 꼴)

### 1040.1 사실(python; `scratch/p1040/facts1040.py` → `_facts.out`; 풀어 쓴 명령은 `scratch/p1038/_dis.out`)
- 14 함수, 모두 이어져 있고 `save` 로 시작합니다. 이름 없는 것 다섯(static 으로 봄): 0xf00ab068(432 B, 같은 부호의 더하기), 0xf00ab218(916, 다른 부호), 0xf00ac318(1,616, 부동소수점 명령 풀이), 0xf00acb40(496, 부동소수점 분기), 0xf00acd30(668, 부동소수점 읽기·쓰기).
- 프레임: 104 여섯, 120 넷, 112 둘, 136 하나(`__fp_sqrt`: 낱말 넷 배열 둘), 232 하나(0xf00ac318: 풀어 놓은 수 셋과 낱말 하나).
- 갈래표 여섯, 95 낱말: `__fp_div` +240(6), `__fp_sqrt` +112(6), 0xf00ac318 +108(53), 0xf00acb40 +64(16), 0xf00acd30 +236(8), `__fp_mul` +172(6).
- 밖으로 나가는 부름은 F2 의 열다섯(모두 §1039 p02 의 글에 있음)뿐이고, 함수 주소로 쓰는 것은 `midasm.s` 의 `__fp_read_pfreg`·`__fp_write_pfreg`(`_fpu_simulator`)와 F2 의 `__fp_read_vfreg`·`__fp_write_vfreg`(`_fp_emulator`)입니다. 그러므로 F1 만의 유닛에서 정의되지 않은 이름은 정확히 19 개입니다.
- 이미지 범위 안의 `sethi` 는 갈래표 여섯과 위의 함수 주소 넷뿐이고 상수로 쓰는 것은 없습니다. 아래쪽 10 비트 자리도 그 다음 명령 열입니다.
- `__bss`·공통 기호·`unimp` 는 없습니다. 자료는 [0xf011c138, 0xf011c158) 32 B 로 보는 SCCS 글(28 B 와 0 넉 낱 바이트) 하나입니다. 쓰는 명령이 없어 F1 의 것이라는 바이트의 증거는 없고, 자료의 차례와 글 안의 이름 `div.c` 로 보는 추정입니다(§1033·§1038).
- 이름 있는 9 개는 앞 run 의 다른 객체와 겹치지 않습니다.

### 1040.2 방법
1. 새 도구 `10_tools/reconstruction/m4_sparc_fpar.py`: `m4_sparc_fpum.py` 에서 단언 치환으로 만듭니다(앞 도구 불변). 바탕 스테이지는 그대로 `m3p1037-stage`(1c0c6247).
2. 글의 부분 셋: `H`(머리: 형·매크로·extern 선언), `B1`(F1 의 14 함수와 SCCS 글), `B2`(F2 의 27 함수: §1039 p02 `G.body` 의 함수 글 그대로, 도구가 바이트로 견줌). 유닛 둘(이름은 가칭):
   - `fpu_arith.c` = H + B1 (9,544 B, `__data` 28–32 B)
   - `fpu_sim.c` = H + B1 + B2 ([0xf00ab068, 0xf00aed50) 15,592 B, 같은 자료) — F1 과 F2 가 한 파일이어도 맞는지 보는 꼴. 정의되지 않은 이름은 `_fubyte`·`_fuword`·`_suword`·`__fp_read_pfreg`·`__fp_write_pfreg` 다섯.
3. 글은 원본 바이트에서 씁니다(D024·D237). 값은 흐름을 따라 읽습니다(§1039 의 교훈: `be,a` 같은 무효 분기의 지연 칸). 머리의 상태·수·첫 낱말 구조체는 §1039 p02 의 것을 그대로 쓰고, 명령 낱말과 FSR 의 비트 필드를 더합니다.
4. 실기 run `m4p1040-sparc-pNN`(유닛마다 `-M` 과 `-c`, 4 줄), 앞뒤 도구 지문, 최대 30 번. 진단 run 은 따로 세고 후보로 쓰지 않습니다.
5. 관문: §1039 의 것에 자료(28–32 B 의 글, 재배치 없음, 지역 기호 하나, 남는 자리는 0)를 되살립니다. 원본 검사: 갈래표(꼴 F1 은 95 낱말, 꼴 F 는 F2 의 24 를 더한 119)의 행선지, static(다섯, 꼴 F 는 열셋)을 부르는 곳과 횟수(서로 다른 주소로 한 번씩만 셈), 유닛마다 정의되지 않은 이름과 아래쪽 자리, `_read_iureg` 의 상수 하나, 한 유닛의 컴파일 실패가 다른 유닛의 판정을 막지 않음, 그 자리에 기호 없음, SCCS 글과 앞뒤 바이트.
6. 판정: `fpu_arith` 가 `supported`(OBJECT_MATCH)이면 합격입니다(꼴 F1). `fpu_sim`(꼴 F)은 함께 적지만 합격의 조건이 아닙니다. 둘 다 맞으면 파일 나눔은 바이트로 정해지지 않는다고 적습니다.
7. 출처 재기(§1019 도구), 시험 `test_m4_sparc_fpar.py`, 비교 두 번, 독립 검증 `scratch/p1040/verify1040.py`, 앞 검증기는 `verify1039.py` 하나. **예측 BAD 둘**(21/23): "D377 last" 가 든 문서 검사와 git 경로.

### 1040.3 하지 않는 것
07·앞 도구·앞 기록 변경, 받아들임, 링크·부팅, 커밋, 푸시는 하지 않습니다. SunOS·gpl·linux 글은 열지 않습니다(D237·D055).

### 1040.4 codex 교차검토와 판정(코딩 전; gpt-6.2-sol·medium, 읽기 전용, 물음 10; 주장마다 원본 바이트로 다시 확인, `scratch/p1040/check1040codex.py` → `_check1040codex.out`; 부름이 없거나 대신할 수 있는 함수는 지연 칸과 무효 비트를 지키는 작은 SPARC 풀이기로 직접 돌림)
| codex 주장 | 확인 | 판정 |
|---|---|---|
| 1·2·5·8. 더하기 둘·제곱근·곱셈을 읽은 것이 맞음 | 따로 읽은 것과 같음; 바이트의 판정은 컴파일로 함 | ✅ |
| 3. 견주기에서 뒤집는 것은 부호가 같을 때뿐, 다른 부호는 바로 돌아감; 무한끼리는 지수를 보지 않음 | `__fp_compare` 를 부호·갈래·지수·가수의 짝 512 가지로 돌려 제 풀이와 모두 같음 | ✅ 제 물음의 글이 짧았음 |
| 4. 나머지가 0 이면 반올림·남은 자리를 모두 지움; NaN 은 갈래가 큰 쪽, 같으면 `px` | 1384·1392 의 `clr` 둘, 76–188 을 읽음 | ✅ |
| 6. 모르는 명령은 FSR 을 쓰지 않고 3 을 돌려줌; 1560 의 0 은 닿지 않는 글 | 1412·1416 의 낱말과 `*pfsr` 저장 둘(1564·1600)을 봄; 앞에서 다섯 비트가 0 이 아님을 봄 | ✅ 그대로 둠 |
| 7. 분기 조건 16 가지의 `fcc` 집합 | 16×4 가지를 돌림: 4 는 {1}, 6 은 {2}, 7 은 {3}, 12 는 {0,2,3}, 14 는 {0,1,3}, 15 는 {0,1,2} | ❌ **여섯 곳이 틀림**(4·6·7 과 12·14·15 가 뒤바뀜); 나머지는 맞음 |
| 7-2. `_fp_emulator` 의 검사는 21–23 비트이고 op2 칸(22–24)이 아님 | 336 의 명령은 `sra 21` | ✅ 원본의 이상한 점으로 적음 |
| 9. 명령 낱말만 한 벌의 주소로 받고, FSR 은 포인터 | 세 함수의 첫 `ld` 를 읽음 | ✅ |
| 10. 꼴 F 는 표 119 낱말·static 13; 부르는 횟수는 서로 다른 주소로 셀 것; 선택 유닛의 실패가 F1 을 막지 않을 것; 예측 21/23 | 95+24, 5+8 을 셈; `LO10` 자리는 다시 세어 열 곳 | ✅ 1040.2-5 에 더함 |

### 1040.5 실행(2026-12-20)
- 도구 `m4_sparc_fpar.py`(`scratch/p1040/make_fpar.py` 가 만듦)와 시험 11/11. 원본 검사 참.
- **p01**: F1 의 14 함수 가운데 9 가 자리를 빼면 원본과 같음(갈래표의 자리 값은 견주지 않음).
- **진단 run 셋**(`m4p1040-diag-d01`–`d03`): 남은 다섯의 맞는 꼴을 찾음.
  - 0xf00ab218(다른 부호의 더하기): 결과의 첫 가수 낱말을 가리키는 포인터를 갈래보다 먼저 변수에 넣음. 반올림·보호·남은 자리로 만드는 빌림을 자리올림 변수에 먼저 넣음.
  - `__fp_compare`: 음수일 때 결과를 뒤집는 곳을 `switch` 로 적음. `__fp_div`: 갈래를 견줄 때 둘째 수를 먼저 적음, 뒤의 세 고리는 32 에서 0 까지 `while (i--)`. `__fp_sqrt`: 가수의 포인터를 지수의 홀짝을 보기 전에 넣음.
  - `_fp_emulator`: 되풀이를 `goto` 로 적음(`while`·`for` 로 적으면 컴파일러가 상수를 고리 밖으로 옮겨 원본과 달라짐). 다음 주소를 인자 `pc` 에 다시 넣어 씀.
- **p02**: 두 꼴 모두 합격. 비교 두 번이 바이트째 같음.

### 1040.6 결과
| 꼴 | 유닛 | 텍스트 | 함수 | 자료 | 판정 |
|---|---|---|---|---|---|
| F1 | `fpu_arith` | 9,544 B 같음(갈래표 95 낱말) | 14/14 | SCCS 글 28 B 같음 | `supported`(OBJECT_MATCH) |
| F | `fpu_sim`(F1 + F2) | 15,592 B 같음(갈래표 119 낱말) | 41/41 | 같음 | `supported`(OBJECT_MATCH) |

- 따라서 부동소수점 에뮬레이터 41 함수가 한 파일이어도, F1 과 F2 두 파일이어도 바이트는 같습니다. **파일 나눔은 바이트로 정해지지 않습니다.** 다른 나눔은 시험하지 않았습니다.
- **바이트로 정해지지 않는 글**: 0xf00ab218 의 빌림 변수(세 비트의 `|` 를 담는지, 그 검사 결과를 담는지), `__fp_compare` 의 `switch` 두 꼴, `__fp_div` 의 내려 세는 고리 세 꼴.
- **출처**(§1019 도구, 참조 6,001 파일): 100 낱개 이상인 함수 가운데 참조 글과 가까운 것이 없고, 24 낱개 넘게 이어 같은 곳도 없습니다. 짧은 둘(`_fpu_simulator` 0.601·42 낱개, `__fp_iu_simulator` 0.738·53 낱개)은 관계없는 짧은 함수와의 우연으로 봅니다. 이 재기로 보아 넣을 고지는 없습니다.
- 기록 `09_validation/reconstruction/m4-sparc-fparith-1040-20261220.json`(6fb9be7e; 두 번 만들어 같음). 독립 검증 `scratch/p1040/verify1040.py` 26/26, `verify1039.py` 21/23(예측한 둘).
- **원본의 이상한 점**(그대로 둠)
  - `_fp_emulator` 는 다음 명령이 부동소수점 분기인지 볼 때 명령의 21–23 비트를 6 과 견줍니다. op2 칸은 22–24 비트이므로 부동소수점 분기(그 자리 값 4 나 5)는 이 검사에 걸리지 않습니다. 그래서 분기는 첫 명령일 때만 흉내 냅니다.
  - `_fp_emulator` 는 부동소수점 명령이 트랩을 돌려줄 때도 FSR 을 적고 pc·npc 를 옮깁니다.
  - `__fp_div` 는 나머지가 나누는 수 이상일 때만 반올림 자리를 1 로 하고, 아니면 첫 수에서 베낀 값이 남습니다. `__fp_sqrt` 는 받은 수의 가수를 그 자리에서 바꿉니다.
  - 0xf00ac318 의 +1560(트랩 부호에 0 을 적음)은 닿지 않습니다.
- 07 은 바꾸지 않았고 받아들인 것은 없습니다. M4 장부는 835 그대로입니다.
- **다음 제안(사용자 결정)**: §1041 = A(§1039)·F1·F2 의 43 함수(15,940 B)를 07 에 반영. 장부는 878 이 되고 151 항목·32,904 B 가 남습니다. 정할 것: 에뮬레이터를 한 파일로 할지(권함: 한 파일, 꼴 F — static 과 형을 나누지 않아도 되고 SCCS 글의 주인을 더 추정하지 않아도 됨) 둘로 할지. `map_alloc.c` 에는 NeXTMach `vm/vm_kern.c` 의 CMU 고지를 넣습니다.

## 1041. M4-SPARC-109 — D379: §1039·§1040 p02 의 43 함수(커널 지도 주소 얻기·부동소수점 에뮬레이터)를 SPARC 덮어쓰기 새 파일 `map_alloc.c`·`fpu_sim.c` 로 07 에 반영(코딩 전 계획, 2026-12-20; 실기는 컴파일만; §1037 꼴)

### 1041.1 사실(python; `scratch/p1041/facts1041.py` → `_facts.out`)
- **앞 계획의 잘못 고침**: 1039.6·1040.6 과 §1040 보고에 장부가 878(A+F2 만이면 864)이 된다고 적은 것은 틀립니다. 장부는 원본에 이름이 있는 함수만 세므로(§1037 과 같음) 이름 없는 static 열셋은 들어가지 않습니다. 43 함수 가운데 이름 있는 것은 30(A 2, 에뮬레이터 28)이고 835 + 30 = **865** 입니다(A+F2 만이면 856). 남는 151 항목·32,904 B 는 이름 없는 것까지 센 수로 맞습니다.
- 새 파일 둘(D379): `src/machdep/sparc/map_alloc.c`(2 함수, 텍스트 [0xf00aaf0c, 0xf00ab068) 348 B, 자료 없음), `src/machdep/sparc/fpu_sim.c`(41 함수, 텍스트 [0xf00ab068, 0xf00aed50) 15,592 B, 자료 [0xf011c138, 0xf011c158) 의 SCCS 글 28 B, 갈래표 119 낱말). 둘 다 `__bss`·공통 기호 없음. 경로는 07 과 바탕 스테이지에서 비어 있습니다. 이름은 가칭입니다(탐침 유닛의 이름 그대로).
- 바탕: `m3p1037-cc`(592 RUN·297 EXPECT, 마지막 `V1037__S4_065__autoconf.o`, cmd cc9988fa), `m3p1037-stage`(949·replaced 73·added 67, 1c0c6247), 관문 96, `SPARC_C` 107, `stage_sparc.py` 9e4b9054, 그 시험 befc1583, PROVENANCE 1,404(d78fe099)·MODIFICATIONS 965(f157f1b9) 줄, README 4355f1af, `__bss` 가 있는 객체 39.
- 새 외부 정의 30 은 바탕 297 객체의 정의·공통 기호와 겹치지 않습니다. 밖에서 쓰는 이름(10, 5)은 모두 바탕에 정의나 공통 기호가 있습니다. 바탕에서 정의가 없던 이름 셋이 풀립니다: `_map_alloc`(`autoconf.o`), `_fp_emulator`·`_fpu_simulator`(`fpu.o`).
- **원천과 고지**: `map_alloc` 은 NeXTMach mk-108.1 `vm/vm_kern.c` `kmem_alloc`(115–205 줄 가운데 115–153)의 차례를 `kernel_map` 만으로 따르고, `map_free` 는 `kmem_free`(214–225 줄)의 한 문장과 같습니다(§1039 재기에서 0.932; Darwin 0.1 `vm/vm_kern.c` 에도 같은 함수). 그래서 이 파일의 CMU 고지(1–64 줄, HISTORY 포함)를 `map_alloc.c` 에 넣습니다(D013; 판단은 사용자, D017). `fpu_sim.c` 는 100 낱개 이상 함수 가운데 참조 글과 가까운 것이 없어 고지 없이 "authored"(D024)입니다(1039.6·1040.6).
- 다른 07 파일의 선언과 다른 곳: `fpu.c` 는 같은 구조체를 다른 칸 이름으로 적습니다(`struct fsi_fpstate` 48 B = 여기 `struct fsi_state`, `struct fpctx` 의 앞 132 B = `struct fsi_fpctx`, `struct fsi_regs` = `struct fsi_iregs`). 칸의 자리는 같으나 이름의 뜻이 어긋납니다: 거기 `fs_addr`(28) 는 여기 `fs_w7`(트랩 부호), 거기 `fs_pc`(32) 는 여기 `fs_addr` 입니다. `fp_emulator` 의 넷째 인자는 거기서 `int` 식을 넘기고 여기서 `int *` 로 받으며, `fpu_simulator` 의 셋째 인자는 거기서 `int *`, 여기서 `struct fsi_fsr *` 입니다. `autoconf.c` 는 `map_alloc` 을 `caddr_t` 로 선언해 부르고 여기서는 `vm_offset_t` 입니다. `fillsysinfo.c` 는 에뮬레이터 둘을 선언만 합니다. 근거 노트에 적고 고치지 않습니다.

### 1041.2 방법
1. **n01 글**(`scratch/p1041/make_n01.py`): `map_alloc.c` = 고지(원문 바이트 그대로) + `Modified` 줄 + 제 머리말 + p02 `A.body` 의 첫 `#import` 부터(바이트 그대로). `fpu_sim.c` = 제 머리말 + p02 `H.body` 의 첫 `#import` 부터 + `B1.body` + `B2.body`(바이트 그대로). 고치는 데 세 번(n01–n03)까지만 씁니다.
2. **글 탐침(07 을 고치기 전)**: 스테이지 `m4p1041-nNN-stage`(m3p1037-stage + 두 파일), run `m4p1041-sparc-nNN`(p02 두 run 의 네 줄, 나가는 이름만 바꿈). 관문·자료 검사·`judge` 는 `map_alloc` 은 `m4_sparc_fpum.py`, `fpu_sim` 은 `m4_sparc_fpar.py` 의 함수를 그대로 씁니다. 둘 다 `supported`(OBJECT_MATCH)여야 하고, p02 객체와 디버그 기호 말고는 모두 같아야 합니다(`same_code`; 떼는 번호는 두 쪽 모두 0, 기호의 차례도 같아야 함). 절은 정확히 `map_alloc` 은 `__text` 하나, `fpu_sim` 은 `__text`·`__data` 둘이고 공통 기호는 없어야 합니다.
3. **07 기록**(`scratch/p1041/write1041.py`): 파일 둘(644), PROVENANCE 두 행(`authored+nextmach`, `authored`), MODIFICATIONS 두 행, README 46 번 항목 끝 한두 문장, 새 근거 노트 `06_reconstruction/evidence/sparc-fpu_sim-map_alloc.md`. 앞 노트·앞 파일은 고치지 않습니다.
4. **되돌린 나무**: 새 도구 `pre1041_tree.py`·`pre1041.json` 이 새 파일 둘과 문서의 §1041 행·문장만 뺍니다(앞 문서의 해시로 확인). 그 나무 안에서 `pre1037_tree.py` 를 그대로 돌립니다.
5. **`stage_sparc.py`**: `--plan 1041`(`SPARC_C` 둘, `PS1041`, `STAGE_1037`, `precheck_1041` 여섯 항목). 관문은 먼저 `pre1041_tree.py` 나무로 옮겨 `sparc1037` 을 만들고 그 안에서 앞의 것을 그대로 만듭니다. 시험 `test_precheck_1041`.
6. **전체 재컴파일** `m3p1041-cc`: 바탕 592 줄(접두 `V1041__`) + 탐침 네 줄(나가는 이름 S4_066 `map_alloc.o`, S4_067 `fpu_sim.o`), 정식 `m3p1041-stage` 에서. 바탕 297 객체와 로그 592 개는 파일째 같아야 합니다.
7. **반영 비교**(새 도구 `m4_sparc_fpadopt.py compare`, 두 번 같음): 새 객체가 탐침 객체와 같고 2 의 판정을 다시 통과, `__bss` 객체 집합은 그대로 39, 고지·문서 행·관문, 그리고 기호 검사(새 컴파일의 객체 299 개에서: 새 정의 30 이 다른 객체의 정의·공통·절대 기호와 겹치지 않음, 풀리는 바탕 이름은 정확히 셋, 밖의 이름 15 는 모두 정의나 공통 기호가 있음). 하나라도 거짓이면 받아들이지 않습니다.
8. **시험·회귀·검증**: 새 도구 시험, stage 시험, 회귀 122 + §1041 만 되돌린 나무에서 `acadopt compare` = 123, 독립 검증 `scratch/p1041/verify1041.py`, 앞 검증기 `verify1040.py`.

### 1041.3 예측
- 스테이지 951·replaced 73·added 69. 관문 97. RUN 596·EXPECT 299. `SPARC_C` 109. PROVENANCE 1,406·MODIFICATIONS 967 줄. `__bss` 객체 39.
- M4 장부 835 → **865** = OBJECT_MATCH 729(+30) + CBI 136. 이름 없는 열셋은 세지 않습니다. 남은 M4 151 항목(이름 없는 것까지)·32,904 B.
- `verify1040.py`: BAD 는 "plan … D378 last" 와 "git …" 둘, 24/26.

### 1041.4 하지 않는 것
링크·부팅·커밋·푸시. 앞 도구·기록·근거 노트 변경(`stage_sparc.py` 와 그 시험에 새 계획을 더하는 것은 예외). 몸의 코드 변경(원본의 이상한 점도 그대로). `fpu.c` 의 구조체와 맞추기나 공용 머리 파일 만들기. P7·작은 조각들·`scsi_control`. x86 전체 재빌드. SunOS·Linux·gpl 글을 보는 일(D237·D055).

### 1041.5 codex 교차검토(코딩 전, 2026-12-20, 읽기 전용, 물음 9)와 제 확인
확인 도구: `scratch/p1041/check1041.py`(codex 답을 받기 전의 제 확인), `check1041codex.py`.

| codex 주장 | 제 확인 | 판정 |
|---|---|---|
| 1. 1041.1·1041.3 의 수는 모두 맞음(장부 865, A+F2 만이면 856) | `_facts.out`; python 으로 다시 셈 | ✅ |
| 2. 머리말: `map_alloc` 은 넣기가 아니라 잠금 풀기까지 같음, 찾기를 0 에서 시작함 | n01 글; `vm_kern.c` 115–153 줄; `_dis.out` 18–76 줄(취소된 지연 칸 때문에 두 부름 모두 `kernel_map`) | ✅ 고침 |
| 2-2. `_fp_sqrt` 는 양의 유한수일 때만 제자리에서 바꿈; `_fp_pack` 은 확장 정밀로 반올림할 때만; 트랩 때 FSR·pc 를 적는 것은 부동소수점 연산 명령일 때; 분기는 "한 부름의 첫 명령" | 글의 갈래를 다시 읽음 | ✅ 고침 |
| 2-3. SCCS 글을 쓰는 명령이 없다는 말은 이 함수들 안으로 좁힐 것 | `verify1040.py` 의 훑기 범위가 이 텍스트뿐임 | ✅ 고침 |
| 3. 고지 1–64 줄은 온전함; 줄 범위 맞음; 0.932 는 Darwin `kmem_free` 와의 값 | 세 파일을 엶; §1039 기록 | ✅ |
| 4. `fs_addr` 이름이 두 파일에서 다른 칸을 가리킴; `fpu_simulator` 셋째 인자와 `map_alloc` 의 형도 다름; `trap.c` 는 이 30 이름을 쓰지 않음 | `check1041.py`(codex 답을 받기 전에 `trap.c` 의 잘못은 저도 찾음), `fpu.c` 210–211·297–320·345·362 줄, `autoconf.c` 155 줄 | ✅ **제 글이 틀림**(`trap.c`); 1041.1 과 머리말을 고침 |
| 5. 겹침 없음, 이름 셋이 풀림, 밖의 이름 15 는 모두 있음(그 가운데 셋은 공통 기호뿐) | 객체 297 을 읽음 | ✅ |
| 6. 유닛마다 제 탐침 모듈의 함수를 쓸 것; p02 명령은 각 run 의 첫째 쌍과 둘째 쌍; 기록 둘을 따로 고정; 절의 집합을 확인(자료 절이 둘이어도 없는 것으로 읽힘); 기호 차례는 조건이 아님 | `commands('02')` 의 줄을 봄; 템플릿의 `evaluate` 와 `same_code` 를 읽음 | ✅ 차례와 절의 집합을 조건으로 넣음 |
| 7. 앞 나무 도구는 그대로 돎; README 에 앞 계획의 토큰을, 표의 행에 앞 계획의 꼬리표를 다시 적지 말 것 | 토큰 98 개가 지금 한 번씩 있음을 셈 | ✅(실행은 시험·관문에서 확인) |
| 8. `verify1040.py` 24/26 | 돌려서 봄 | ✅ |
| 9. 1037.6 의 "[0xf00aaf0c, 0xf00b1870) 은 15,940 B" 는 틀린 구간 | 그 문장은 "남은 M4 가운데 이 구간의 것"을 세므로 이미 넣은 부분은 빠짐 | ❌ 고칠 것 없음 |
| 9-2. 기호 겹침 검사를 새로 컴파일한 객체에서 반영 조건으로 | 앞 계획에서는 사실 조사에만 있었음 | ✅ 조건으로 넣음 |

### 1041.6 결과(2026-12-20) — **받아들임: M4 장부 835 → 865(OBJECT_MATCH 729 + CBI 136)**
- 07: 새 파일 둘 `sparc/src/machdep/sparc/map_alloc.c`(afcb5ae1, 128 줄)와 `fpu_sim.c`(ba3acb50, 2097 줄). 컴파일한 글은 첫 판 n01 하나입니다.
- 글 탐침(07 을 고치기 전, run `m4p1041-sparc-n01`, 기록 `09_validation/reconstruction/m4-sparc-fpsimn-1041-20261220.json`, 3c8394f6)과 반영 run(`m3p1041-cc`, 기록 `09_validation/reconstruction/m4-sparc-fpsim-adopt-20261220.json`, f386f5f6): 두 run 의 새 객체는 파일째 같고, 비교는 각각 두 번 같음.
  - 2 함수·41 함수 모두 MATCH, 자료(SCCS 글 28 B)도 같음, 공통 기호와 `__bss` 없음: 둘 다 OBJECT_MATCH.
  - §1039·§1040 p02 객체와 디버그 기호 말고 모두 같음(기호의 차례도 같음).
  - 앞의 297 객체와 로그 592 개는 파일째 같음.
- 기호 검사(객체 299): 새 정의 30 은 한 번씩만 있고, 바탕에서 정의가 없던 `_map_alloc`·`_fp_emulator`·`_fpu_simulator` 셋이 풀렸으며, 밖의 이름 15 는 모두 있음(`_kernel_map`·`_kernel_object`·`_page_mask` 는 공통 기호로만).
- 스테이지 951·73·69, 관문 97 모두 참, RUN 596·EXPECT 299, PROVENANCE 1,406·MODIFICATIONS 967 줄, `__bss` 객체 39: 모두 예측대로.
- 되돌린 나무: 새 파일 둘만 빠지고, 커밋된 07 파일은 모두 HEAD(406176e67)와 같음. 그 안의 §1037·§1035·§1032·§1030·§1028 나무는 §1037 때의 것과 07 이 파일째 같음. 회귀 123(115 + 뒤의 비교 여덟) 모두 같음(도구 해시는 `stage_sparc.py` 만 다름). 시험 모두 통과(새 도구 12, stage 101 + 1 다섯).
- 독립 검증 `scratch/p1041/verify1041.py` 46/46(문서를 쓰기 전 44/46: 문서와 git 검사 둘), 앞 검증기 `verify1040.py` 24/26(예측한 둘만 BAD).
- 남은 M4: **151 항목·32,904 B**(검증기가 §1021 기록과 원본의 이름에서 따로 다시 셈). [0xf00aaf0c, 0xf00b1870) 은 모두 끝났습니다. 남은 것은 P7 228 B, 작은 조각들 12,544 B, `scsi_control` 묶음 20,132 B(D319·D311 로 멈춤)입니다.
- **내 잘못과 고침**: (1) 1039.6·1040.6 과 보고의 장부 수 878·864 는 이름 없는 static 열셋을 잘못 더한 것입니다(맞는 값 865·856; 1041.1). (2) 계획 첫 판에 `trap.c` 가 이 이름들을 선언한다고 적었으나 쓰지 않습니다. (3) `stage_sparc.py` 의 시험을 고치는 스크립트가 파일 끝줄을 잘못 바꾸는 것을 `--dry` 에서 찾아 쓰기 전에 고쳤습니다.
- **정해지지 않은 것**: 파일 나눔(에뮬레이터 한 파일은 사용자 선택이고, F1 만의 파일과 F2 만의 파일도 각각 원본과 같음), `fpu.c` 와 다른 구조체 칸 이름·선언(1041.1), 구조체·칸·static 함수·파일 이름(가칭), 라이선스 판단(사용자). 링크·부팅은 하지 않았습니다.
