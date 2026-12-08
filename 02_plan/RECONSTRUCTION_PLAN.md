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

## 보관된 세부 계획 색인 (§11–789, §791–982)

§11–244 는 절 번호·내용을 바꾸지 않고 `02_plan/plans/` 의 보관 파일 세 개로 옮겼다(2026-10-03, 사용자 결정 D026). §245–320 도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-245-320.md` 로 옮겼다(2026-10-05, 사용자 지시 “완료된 작업은 완료 문서로 분리”). 기존 인용 "RECONSTRUCTION_PLAN.md N"(N = 11–244)은 아래 색인의 보관 파일에서 같은 번호 절을 찾는다. §321–373 도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-321-373.md` 로 옮겼다(2026-10-07, 사용자 지시 “완료된 작업은 완료 문서로 분리해도 됩니다”; 이 묶음 안의 진단 메모 §341·365·369·371 도 함께 옮김 — 이어지는 진단은 §374). §374 부터는 이 파일 끝에 이어 쓴다. 옮김 검증: 보관 파일 본문을 이어 붙이면 원래 줄과 같음(Python, 아래 숫자). §374–408(x86 마무리, L2·L3)과 §409–436(m68k M0–M3)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-374-408.md`·`plans/RECONSTRUCTION_PLAN-409-436.md` 로 옮겼습니다(2026-10-09, 사용자 지시 “완료된 작업은 알맞게 정리”). 이 옮김의 검증(Python): 두 보관 파일의 본문 1162·1736 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 63 줄을 더한 것과 같습니다. §437 부터는 이 파일 끝에 이어 씁니다. §437–447·§449–457(m68k M3 끝·M5)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-437-457.md` 로 옮겼습니다(2026-10-15, 사용자 지시 “완료된 내용은 정리”). §448 은 멈춘 절(사용자 결정 대기)이라 본문에 남겼습니다. 이 옮김의 검증(Python): 보관 파일 본문 1348 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 21 줄을 더한 것과 같습니다(색인 제목·머리 문단 두 줄 고침 포함). §458 부터는 이 파일 끝에 이어 씁니다. §448·§458–469(m68k M5 의 `ns_timer`·`in_pcb`…`nfs`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-448-469.md` 로 옮겼습니다(2026-10-16, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 에서 완료된 내용은 정리합니다”). §448 은 §468·§469 로 끝나 함께 옮겼습니다. 이 옮김의 검증 숫자는 아래 python 검사로 냈습니다(보관 본문 1343 줄). §470 부터는 이 파일 끝에 이어 썼습니다. §470–482(m68k M5 의 남은 객체 조사와 `kern_exit`…`miniMon`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-470-482.md` 로 옮겼습니다(2026-10-23, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 이 옮김의 검증(python): 보관 본문 1707 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 13 줄과 "현재 상태와 다음 일" 절을 더한 것과 같습니다(색인 제목·머리 문단 고침 포함). §483 부터는 이 파일 끝에 이어 썼습니다. §483–494(m68k M5 마무리)와 §495–508(m68k M4 시작)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-483-494.md`·`plans/RECONSTRUCTION_PLAN-495-508.md` 로 옮겼습니다(2026-10-24, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 이 옮김의 검증(python): 두 보관 본문이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 26 줄을 더하고 "현재 상태와 다음 일" 절의 M4 항목을 새로 쓴 것과 같습니다(색인 제목·머리 문단 고침 포함). §509 부터는 이 파일 끝에 이어 씁니다. §509–523(m68k M4: `mem`·`libc.s`·`monitor.s`·`machargs`·`in_cksum`·`in_bootp`)과 §525–538(`autoconf`·`kern_machdep`·`kdp_machdep`·`clock`·`nextdbgasm`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-509-523.md`·`plans/RECONSTRUCTION_PLAN-525-538.md` 로 옮겼습니다(2026-10-26, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). §524(`np.c`)는 1997 `nextdev/dma.h` 배치에 대한 사용자 결정을 기다리는 멈춘 절이라 본문에 남겼습니다(§448 과 같은 처리). 이 옮김의 검증(python): 두 보관 본문 1069·604 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 29 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §539 부터는 이 파일 끝에 이어 씁니다. §524(`np.c` — §543–549 에서 끝남)·§539–549(`machine_clock`·1997 `dma.h`·`dma.c`·`np.c`)와 §550–566(사운드 `snd_rcv`…`snd_dspqueue`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-524-549.md`·`plans/RECONSTRUCTION_PLAN-550-566.md` 로 옮겼습니다(2026-10-30, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 진행 중인 §567–569(`fd_subr.c`)는 본문에 남겼습니다. 이 옮김의 검증(python): 두 보관 본문 509·686 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 29 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §567 부터는 이 파일 끝에 이어 썼습니다. §567–579(floppy `fd_subr`·`fd_io`·`fd_driver`·`fd_cmds`)·§580–600(`next/machdep.c` 와 전체 `mon/global.h`)·§601–614(행 300–302·263·314·313 의 작은 단위들)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-567-579.md`·`plans/RECONSTRUCTION_PLAN-580-600.md`·`plans/RECONSTRUCTION_PLAN-601-614.md` 로 옮겼습니다(2026-10-30, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”). 진행 중인 §615–616(`pagemove` 와 함수 표 나눔)은 본문에 남겼습니다. 이 옮김의 검증(python): 세 보관 본문 457·615·789 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 1861 줄을 빼고 색인 48 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §617 부터는 이 파일 끝에 이어 씁니다. §615–622(`pagemove`·함수 표 나눔·`trap.c` 첫 진단·1997 `struct pcb`)·§623–636(`pcb.c`·`trap.c`)·§637–642(64 비트 보조 함수·`kernel_pmon.c`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-615-622.md`·`plans/RECONSTRUCTION_PLAN-623-636.md`·`plans/RECONSTRUCTION_PLAN-637-642.md` 로 옮겼습니다(2026-10-31, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”). 진행 중인 절은 없습니다. 이 옮김의 검증(python): 세 보관 본문 456·529·289 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §615 앞의 빈 줄과 그 뒤 1276 줄을 빼고 색인 28 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜와 다음 후보 줄 날짜를 고친 것과 같습니다. §643 부터는 이 파일 끝에 이어 씁니다. §643–655(`snd_stream`·`snd_unix`·`st`·1997 `scsi_ctrl`·`sg`)·§656–674(`sf_access`·`sd`·`scsi`·`sc`·`zscom`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-643-655.md`·`plans/RECONSTRUCTION_PLAN-656-674.md` 로 옮겼습니다(2026-11-01, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”; §664·§671 은 절 제목이 없어 색인에 없고, §663·§670 안의 결과 절로 함께 옮겨짐). 진행 중인 절은 없습니다. 이 옮김의 검증(python): 두 보관 본문 616·744 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §643 앞의 빈 줄과 그 뒤 1361 줄을 빼고 색인 30 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜·다음 후보 줄·SPARC 줄을 고친 것과 같습니다. §675–689(m68k M4 의 `if_bus`·`km`·`od`·`pmap`·`ev`)와 §723–729(`ev_ioctl`·`if_en`·`ev_kbd`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-675-689.md`·`plans/RECONSTRUCTION_PLAN-723-729.md` 로 옮겼습니다(2026-11-03, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”; §680·§684 는 절 제목이 없어 색인에 없고, §679·§683 안의 결과 절로 함께 옮겨짐). §690–722(다른 세션의 `ev_mouse` 단위 진단)는 그 단위가 아직 받아들여지지 않아 본문에 남겼고, 이어지는 이 세션의 §730–733 도 본문에 있습니다(§448·§524·§567 과 같은 처리; §723–729 는 그 사이에 끼어 있어 따로 옮김). 이 옮김의 검증(python): 두 보관 본문 1223·763 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §675 앞의 빈 줄과 그 뒤 1223 줄, §723 앞의 빈 줄과 그 뒤 763 줄을 빼고 색인 20 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜와 받아들인 객체·다음 후보·이벤트 단위 줄을 고친 것과 같습니다. §734 부터는 이 파일 끝에 이어 씁니다. §690–789(이미 따로 보관한 §723–729 제외)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-690-722.md`·`plans/RECONSTRUCTION_PLAN-730-739.md`·`plans/RECONSTRUCTION_PLAN-740-754.md`·`plans/RECONSTRUCTION_PLAN-755-771.md`·`plans/RECONSTRUCTION_PLAN-772-777.md`·`plans/RECONSTRUCTION_PLAN-778-789.md` 로 옮겼습니다(2026-11-09, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §690–722 는 그 단위를 §736 에서 받아들였으므로 함께 옮겼습니다. §759·§780 은 절 제목이 없어 색인에 없고, §758·§779 안의 결과로 함께 옮겨졌습니다. 이 옮김의 검증(python): 여섯 보관 본문의 줄을 이어 붙이면 §690 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 8 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §690 앞의 빈 줄과 그 뒤 줄을 빼고 색인 줄을 더하고 색인 제목·이 문단을 고친 것과 같습니다. §790 부터는 이 파일 끝에 이어 씁니다. §791–908(SPARC M0·M2·M3·M5)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-791-795.md`·`plans/RECONSTRUCTION_PLAN-796-808.md`·`plans/RECONSTRUCTION_PLAN-809-817.md`·`plans/RECONSTRUCTION_PLAN-818-841.md`·`plans/RECONSTRUCTION_PLAN-842-865.md`·`plans/RECONSTRUCTION_PLAN-866-889.md`·`plans/RECONSTRUCTION_PLAN-890-908.md` 로 옮겼습니다(2026-11-16, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 일곱 보관 본문의 줄을 이어 붙이면 §791 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 6 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §791 앞의 빈 줄과 그 뒤 줄을 빼고 색인 118 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 다음 후보 줄을 고친 것과 같습니다. §909 부터는 이 파일 끝에 이어 씁니다. §909–924(SPARC M5 다섯째 묶음: `disk_label`·`if_vtrip`·`tty` 의 탐침과 반영(D228–D230), `kern_prot` 넷째–여섯째 탐침(D231 보류), 남은 범위 조사, M5 잔여 `kalloc`·`ns_timer` 의 탐침과 반영(D232·D233), `kern_xxx` 탐침(D234))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-909-924.md` 로 옮겼습니다(2026-11-17, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 진행 중인 §925(D234 반영, 독립 검증 남음)와 §790(SPARC 총괄 계획)은 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 2030 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §909 앞의 빈 줄과 그 뒤 2030 줄을 빼고 색인 16 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §925 와 그 뒤 절은 이 파일 끝에 이어 씁니다. §925–935(SPARC M5 잔여 `kern_xxx`·`vm_unix`·`mach_process` 의 탐침과 반영(D234–D236), M4 범위 조사(D237·D238), 첫 M4 단위 libc 문자열 함수 여섯의 탐침과 반영(D239–D242))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-925-935.md` 로 옮겼습니다(2026-11-22, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 1113 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §925 앞의 빈 줄과 그 뒤 1113 줄을 빼고 색인 11 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §936–943(SPARC M4 의 앞 구간: 64 비트 도우미의 탐침과 `dihelp.c` 반영(D243–D251), 앞 구간 꼬리 `sparclib.s` 의 탐침과 반영(D252–D254), 트랩 표·시작·창 처리 `locore.s` 의 탐침과 반영(D255·D256))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-936-943.md` 로 옮겼습니다(2026-11-23, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 919 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §936 앞의 빈 줄과 그 뒤 919 줄을 빼고 색인 8 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §944–954(SPARC M4 의 가운데 구간: 범위 조사(§944, D257), 어셈블리 덩어리 `midasm.s` 의 탐침과 반영(§945·§946, D258·D259), 작은 키 C 일곱의 탐침(§947, D260; §949, D263)과 `checksum_16`·`ufs_machdep` 반영(§948, D261·D262), `kern_machdep`·`vm_machdep`·`mem`·`cons` 반영(§950, D264), `in_cksum` 의 RTL 덤프 진단·제자리 탐침·반영(§951–§953, D265–D267), 남은 단위 조사(§954, D268))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-944-954.md` 로 옮겼습니다(2026-11-27, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 786 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §944 앞의 빈 줄과 그 뒤 786 줄을 빼고 색인 11 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §955–972(SPARC M4 가운데 구간 M4-c 의 이어짐: 객체 통째 적격 다섯의 07 글 그대로 탐침(§955, D269; 지지 안 됨), 작은 넷 `next_table`·`next_exception`·`APM`·`miniMonMachdep` 의 바이트 탐침과 반영(§956·§957, D270·D271), `unix_startup` 의 탐침과 반영(§958·§959, D272·D273), 어셈블리 조각 `EventShmemLock.s`·`zsasm.s` 의 탐침과 반영(§960·§961, D274·D275), 남은 M4-c 다시 살핌(§962, D276), `kern_softint` 묶음의 탐침과 `kern_softint.c`·`machdep.c` 반영(§963·§964, D277–D279), `in_cksum` 구간(행 sparc-283)의 탐침과 `intr_iom.c` 반영(§965·§966, D280–D283), zs 묶음의 단위·경계 사실과 E `espdma` 탐침·반영(§967·§968, D284–D286), ZC 의 자료 경계·바이트 탐침(§969, D287), `_zslevel6intr` RTL 진단(§970, D288), `register short v` 단위 경로 탐침(§971, D289), `zs_common.c` 반영(§972, D290))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-955-972.md` 로 옮겼습니다(2026-12-04, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 1390 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §955 앞의 빈 줄과 그 뒤 1390 줄을 빼고 색인 18 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §973–982(SPARC M4 가운데 구간 M4-c 의 이어짐: zs 묶음 ZA 의 바이트 탐침과 `zs_async.c` 반영(§973·§974, D293–D295), `scsi_control.c` 묶음의 나눔 조사(§975, D296), T·C 바이트 탐침과 `scsi_transport.c`·`scsi_control.c` 반영(§976·§977, D297–D299), SC 바이트 탐침(RTL 진단으로 뒤집은 if/else)과 S1 꼴 `scsi_config.c` 반영(§978·§979, D300–D303), R 바이트 탐침과 R1 꼴 `scsi_resource.c` 반영(§980·§981, D304·D305), S 바이트 탐침과 RTL 진단(함수 11/13 맞음, `_scsi_mname` 이 남아 D311 로 멈춤; §982, D306–D311))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-973-982.md` 로 옮겼습니다(2026-12-06, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 1155 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §973 앞의 빈 줄과 그 뒤 1155 줄을 빼고 색인 10 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §983 부터는 이 파일 끝에 이어 씁니다.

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

## 현재 상태와 다음 일 (2026-12-06)

- m68k 는 M7·M8 까지 끝났습니다. 지금의 07 로 한 번에 다시 만든 커널이 원본과 바이트 단위로 같고(§787, run `m7p787-cc1`·`m7p787-ln1`), QEMU 에서 Workspace 까지 부팅합니다(§788). 아래 2026-11-03 항목의 m68k 수치(M5 206/208, 코드 차이가 남은 객체 2 개, M4 67 개)는 그 시점의 기록이며, 지금은 M5 코드 검증 208/208, M4 76 개입니다.
- SPARC 는 §790 총괄 계획에 따라 M0·M2·M3 를 마치고, M5 는 보류 둘만 남기고 M4 를 진행 중입니다(§791–982 는 보관). M5 221 단위 집계는 OBJECT_MATCH 189 + CODE+BSS_INFERRED 28 + L1_RESOLVED_MATCH 2, 남은 2(`kern_prot`(D231 보류)·`ip_output`(보류))이고, M5 잔여 다섯 단위(§919)는 모두 받아들였습니다(`kalloc`·`ns_timer` 는 CODE+BSS_INFERRED §921·§923, `kern_xxx`·`vm_unix`·`mach_process` 는 OBJECT_MATCH §925·§928·§930). M4 는 §931 에서 범위를 정했고(M4 198,596 B, M6 219,116 B), 앞 구간 [0xf0002000, 0xf000885c) 의 원본 기호 82 를 모두 받아들였습니다(SPARC M4 장부 82, 모두 OBJECT_MATCH: libc 문자열 함수 6 §935(D239·D240·D242), 64 비트 도우미 14 `dihelp.c` §939(D251), 앞 구간 꼬리 30 `sparclib.s` §941(D254), 트랩 표·시작·창 처리 32 `locore.s` §943(D256)). 가운데 구간 M4-c(0xf0094288–0xf00c5f30, §944 에서 범위 조사)에서는 어셈블리 덩어리 224 `midasm.s` §946(D259)와 작은 키 C 일곱(`checksum_16`·`ufs_machdep` §948(D261·D262), `kern_machdep`·`vm_machdep`·`mem`·`cons` §950(D264), `in_cksum` §953(D267; §951 RTL 덤프 진단, §952 제자리 탐침))을 받아들여 SPARC M4 장부가 82 → 306 → 309 → 322 → 323 입니다(모두 OBJECT_MATCH). §954 조사에서 M4-c 의 키 있는 행 57(33,524 B)이 남았고, 객체 통째 탐침 적격 다섯(m68k `next_table`·`next_exception`·`APM`·`miniMonMachdep`, x86 `unix_startup`)을 찾았습니다. 이어 §955–972 에서 작은 넷 §957(D271)·`unix_startup` §959(D273)·`EventShmemLock.s`·`zsasm.s` §961(D275)·`kern_softint.c`·`machdep.c` §964(D278·D279; `machdep` 13 은 CODE+BSS_INFERRED)·`intr_iom.c` §966(D282·D283)·`espdma.c` §968(D286)·`zs_common.c` §972(D290; §970 RTL 진단으로 `register short v`)를 받아들여 SPARC M4 장부가 323 → 341 → 343 → 351 → 366 → 380 → 383 → 392(OBJECT_MATCH 379 + CODE+BSS_INFERRED 13)입니다. 이어 §973–982 에서 ZA `zs_async.c` §974(D294)·C·T `scsi_control.c`·`scsi_transport.c` §977(D298; §975 나눔 조사)·SC 의 S1 꼴 `scsi_config.c` §979(D302·D303; §978 RTL 진단으로 뒤집은 if/else)·R1 꼴 `scsi_resource.c` §981(D305; 12 이름 모두 CODE+BSS_INFERRED)를 받아들여 SPARC M4 장부가 392 → 413 → 418 → 422 → 434(OBJECT_MATCH 409 + CODE+BSS_INFERRED 25)입니다. §982 S(`scsi_control.c` 묶음 넷째 단위) 탐침은 함수 11/13 까지 맞추고 `_scsi_mname` 이 남아 D311 로 멈췄습니다(07·장부 불변). §973–§977 은 커밋했고(D295·D299), §978–§982 는 커밋하지 않았습니다. 다음 단위는 사용자 결정 대기이며, M9(L4 회귀 시험)는 보류입니다(D181).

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

## 983. M4-SPARC-53 — D313: ESP(`scsi_control.c` 묶음 앞쪽, §975.2 의 ESP)의 나눔 조사(읽기 전용, 2026-12-06; 07 불변, 실기 run 없음; §975 꼴)

### 983.1 사실(python; `scratch/p983/facts983.py` → `_facts.out`(함수마다 호출·`%hi`/`%lo` 자료 대상, D 기호·글·포인터 낱말·0 줄, 밖에서 들어오는 호출·자료 낱말, bss/공통), `facts983b.py` → `_factsb.out`(주소를 만드는 명령인지 가린 참조 목록, 상태 표 낱말, 함수 끝 두 낱말), `facts983c.py` → `_factsc.out`(글마다 처음 쓰는 함수의 차례, 함수마다 `save` 개수), `facts983d.py` → `_factsd.out`(D 앞 288 B, §962 기록의 항목·행))
- **구역**: 텍스트 E = [0xf00b374c, 0xf00b805c)(18,704 B), `__data` D = [0xf011e198, 0xf011f150)(4,024 B). §962 기록에서 E 의 항목은 58 개(크기 합 18,704 B, 모두 이름 있음·`save` 있음, 주인 행 sparc-356, 키 `unmapped`)이고, 이름 없는 항목은 E 안에 없습니다. 행 sparc-356 은 [0xf00b25d0, 0xf00b8454)(24,196 B) 로 E 앞의 `_obio_*` 등과 뒤의 SC(받아들인 `scsi_config.c`) 일부까지 걸칩니다.
- **함수**: 58 개 모두 외부 기호(`_esp_*`·`_espsvc`·`_esplog`·`_eprintf`)이고, 함수마다 `save` 가 정확히 하나이며 모두 `ret`·`restore` 꼴로 끝납니다(정적 함수나 이름 없는 함수의 단서 없음). E 밖에서 E 로 들어오는 직접 호출·분기는 없고, E 를 가리키는 자료 낱말은 `_esp_ops`+4·+8(`_esp_identify`·`_esp_attach`) 둘뿐입니다. E 안 텍스트에는 switch 표 낱말 58 개(232 B; `_esp_commoncap` 16·`_esp_handle_unknown` 8·`_esp_onebyte_msg` 21·`_esp_finish_select` 8·`_esp_hw_reset` 5)가 있고, E 는 바깥 함수 다섯(`_scsi_pollintr`·`_scsi_std_pktalloc`·`_scsi_std_pktfree`·`_scsi_std_dmaget`·`_scsi_std_dmafree`)의 주소를 만듭니다(호출이 아님; `scratch/p983/_check983codex.out`). 밖으로 나가는 호출은 `_scsi_mname`·`_scsi_chkdma`·`_scsi_config`·`_scsa_config`·`_scsi_cookie` 등 받아들인 SCSI 단위와 `_printf`·`_log`·`_sprintf`·`_us_spin`·`_timeout`·`_spln`/`_splr`·`.div`/`.udiv`/`.umul`/`.urem` 등입니다.
- **D 의 앞 [0, 280)**(`_factsd.out`): 0·4·8·12 `_esp_step567`·`_espconf`·`_espconf2`·`_espconf3`(값 0, 모두 외부), 16 `_esp_softc`(16–24 0), 24 비트 이름 글 → 64 `_esp_stat_bits`(24 를 가리킴), 72 글 → 112 `_esp_int_bits`, 120 글 → 180 `_dmaga_bits`, 184 `SCSI bus MESSAGE IN phase parity error\n` → 224 `_msginperr`, 228 `_esp_ops`(낱말 1, `_esp_identify`, `_esp_attach`, 그 뒤 0; 280 까지 52 B). 외부 자료 기호는 이 열 개뿐입니다.
- **D 의 나머지 [280, 4024)**: 이름 없는 글·포인터 낱말·표입니다.
  - 글은 모두 8 B 자리에서 시작합니다. NUL 뒤는 다음 8 B 자리까지 0 이거나, 4 B 자리에서 포인터 낱말·표가 바로 이어집니다(예: 328 의 글 뒤 348, 1872 의 글 뒤 1932, 3384 의 글 뒤 3396 표). 1488 은 빈 글("")이고 `_esp_handle_c_cmplt` 가 `_printf` 인수로 그 주소를 만듭니다. 그래서 0 채움으로는 객체 경계를 가릴 수 없습니다.
  - 글마다 처음으로 주소를 만드는 E 함수(텍스트 차례)를 보면, 글 자리 차례와 함수 차례가 어긋나는 곳은 하나입니다(3704 `DISCONNECT` 를 `_esp_attach` 의 `or` 하나가 만든다는 것; 아래 잡음으로 봄). 즉 `_esp_identify`(280·288)부터 `_esp_state_name`(3336–3384, 4016 `<BAD>`)까지, 쓰는 함수를 찾은 글은 함수 차례대로 놓입니다(§982 에서 본 "함수 본문 글은 펼친 차례" 와 같은 꼴). 동기 속도 글 셋(1808·1872·1936)과 그 포인터 낱말(1868·1932·2000)은 E 안에서 읽는 자리를 찾지 못했습니다(자리만 보고 `_esp_multibyte_msg` 의 것이라 하지 않습니다).
  - 포인터 낱말(글을 가리킴; D 의 포인터 낱말은 모두 47 개로, D 안을 가리키는 45 개와 E 를 가리키는 `_esp_ops` 의 둘): 320·348·368·388·408(`_esp_attach` 가 `ld` 로 읽음; 304·328·352·376·392 의 속성 이름 글), 1420(→1384), 1628(→1592), 1868·1932·2000(→1808·1872·1936, 동기 속도 글 셋), 2228(→2176).
  - 3396–3636: 8 B 짝 30 개(240 B; 짝마다 글 포인터 하나와 +4 의 바이트 값, 그 뒤 3 B 는 0; 값 1–11·26–31·33–45), 3636–3648 은 0. 3648–4010 은 그 표가 가리키는 상태 이름 글(표와 거꾸로 차례, 표의 대상 3648–4000)이고, 4016 `<BAD>` 와 3336–3384 의 글 다섯은 표에 없이 `_esp_state_name` 이 직접 씁니다. 4022–4024 는 0 채움, 4024 부터 SC 자료(`_scsi_ncmds_per_dev`).
- **잡음**: `%hi`/`%lo` 훑기는 레지스터를 다시 쓰는 자리에서 거짓 대상을 냅니다. 주소를 만드는 명령(`add`·`or`)인지, 메모리 명령인지, 산술 명령인지를 가려 보면, 글 한가운데를 가리키는 것(예: `_esp_reset` 의 800, `_esp_reconnect` 의 1824 저장, `_obio_match` 의 544)과 3680–3950 의 산술 즉시값은 모두 이런 잡음으로 봅니다. 이 가운데 넷은 풀이로 확인했습니다: `_esp_attach` 0xf00b3bd8 은 `ldub` 값에 `or %o0,16`, `_esp_reset` 0xf00b41dc/41ec 와 `_esp_reconnect` 0xf00b6e50 은 바로 앞에서 다시 계산한 %o2, `_obio_match` 0xf00b36ec 는 다른 길의 `sethi` 입니다. 반대로 `facts983b` 의 "잡음일 수 있음" 목록에는 진짜 참조(D+1488 빈 글, 320–408 등 포인터 낱말 `ld`)도 섞여 있어, 그 목록 자체는 판정이 아닙니다.
- **bss·공통**: E 가 쓰는 `__bss` 자리는 없습니다. `__common` 은 `_nesp`·`_esp_nhardints`·`_esp_nmultsvc`(E 만 씀; 링크된 이미지에서는 어느 원래 객체가 이 공통을 정의했는지와 선언 크기를 알 수 없음)와 `_iopbmap`·`_top_devinfo`·`_dk_busy`·`_dk_read`·`_dk_wds`·`_dk_xfer`(밖에서도 씀)입니다. `_cnt`+54 같은 이름은 공통 사이 주소의 잡음입니다.
- **SCCS 글**: D 안에 `@(#)` 는 없습니다(§962 의 SCCS 묶음 G9 `div.c` 구간 안, G9+8288 부터).

### 983.2 나눔 판단(단서; 원래 파일의 증명이 아님)과 다음 제안
- **바이트에서 ESP 를 더 나눌 결정적인 안쪽 경계를 찾지 못했습니다.** 자료 앞에 외부 기호가 정의 차례로 모여 있고, 그 뒤 글이 58 함수의 차례대로 끊김 없이 놓이며, 가운데에 외부 자료 기호·SCCS 글·이름 없는 함수가 없습니다. 텍스트에는 함수 범위 밖 낱말이 switch 표뿐이고, `_esp_ops` 의 두 함수에서 직접 호출과 함수 주소 만들기를 따라가면 58 함수에 모두 닿습니다(codex 의 흐름 분석; 저는 switch 표 수와 들어오는 호출·분기가 없음만 확인). 이것은 한 번역 단위와 맞는 꼴입니다. 다만 초기값 있는 외부 자료가 없는 객체 여럿이 링크 차례대로 이어져도 같은 꼴이 나오므로, 여럿일 가능성을 바이트가 배제하지는 않습니다. 어느 쪽이든 이미지 바이트는 같습니다.
- **제안(사용자 결정)**: ESP 전체를 한 단위(가칭 `esp.c`, 함수 58, 텍스트 18,704 B, 자료 4,024 B, 공통 셋 `_nesp`·`_esp_nhardints`·`_esp_nmultsvc`)로 바이트 탐침하는 것을 권합니다. M4 의 남은 텍스트 139,952 B(§931 범위의 M4 198,596 B − 장부 434 이름의 원본 크기 58,644 B) 가운데 13.4 % 입니다(§962 남은 항목에서 받아들인 구간을 빼는 셈으로는 139,304 B 이고, 그래도 13.4 %). 크기가 ZA(§973, 5,632 B)의 3 배를 넘어 되풀이가 길어질 수 있습니다. 그래서 탐침 절에서 함수별 맞음 수를 보며 여러 차례로 나누어 쓰는 방법(한 파일을 매번 통째로 컴파일)을 계획하고 codex 교차검토를 거칩니다. 경로·도구는 그 절에서 정합니다.
- **탐침의 뼈대**(다음 절에서 계획·교차검토): 원본 바이트에서 C 글을 쓰고(D024·D237), `m3p981-stage` 사본의 탐침 경로에서 컴파일만 합니다. 지지 조건은 텍스트 바이트·크기와 자료 바이트가 같고(객체 `__data` 는 4,022–4,024 B 를 허용: 끝 2 B 가 링크 맞춤일 수 있음, R 의 784/778 선례), 재배치가 원본 이웃과 맞으며(D 의 포인터 낱말 47 개, 텍스트 switch 표 58 낱말, 바깥 자료 `_scsi_options`·`_scsi_reset_delay`·`_scsi_capstrings`·`_state_bits`, 함수 주소 다섯), 뜻밖의 `__bss`·미정의 기호가 없는 것입니다. 공통 셋을 이 객체에서 정의할지는 재구성의 선택이며(원본에서 알 수 없음), 밖에서도 쓰는 공통은 외부 참조로 둡니다. 맞아도 원래 파일 나눔은 증명하지 않습니다.

### 983.3 하지 않는 것
- 07·`stage_sparc.py`·도구·기록은 바꾸지 않고, 실기 run 도 하지 않습니다(D313: 읽기 전용).
- SunOS 등 밖의 글은 보지 않습니다(D237). 단위 이름·경계는 위 바이트 단서에서만 나옵니다.
- 잡음으로 본 참조는 넷만 풀이로 확인했고, 나머지는 이 절에서 하나하나 풀지 않습니다(탐침 절에서 컴파일 결과와 맞대어 봄).

### 983.4 교차검토(codex, 983.1–983.3 코딩 전, 2026-12-06; gpt-6.1-sol, 읽기 전용) 판정
codex 주장 13 개를 하나씩 원본 바이트·python·풀이로 다시 보았습니다. 틀린 주장은 없었고, 제 글의 틀림 둘(글 뒤 0 채움, 빈 글 1488)과 과한 표현 하나를 고쳤습니다.
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. "나눌 단서 없음" 은 "결정적인 안쪽 경계를 찾지 못함" 으로 | 983.2 원문 대조 | ✅ 채택: 983.2 고침 |
| 2. 함수 58·외부·`save` 하나·`ret`/`restore`, 들어오는 호출·분기 없음, E 포인터는 `_esp_ops`+4·+8, §962 항목·행 | `verify983.py` # 1·# 4, `_check983codex.out`(밖에서 E 로 가는 분기 0) | ✅ 사실; 983.1 에 "분기" 보탬 |
| 3. D 앞 기호·포인터 64→24 등, `_esp_ops` 52 B, 뒤 포인터 낱말 열하나 | `verify983.py` # 2 | ✅ 사실 |
| 4. "NUL 뒤 다음 8 B 까지 0" 은 틀림(376 의 글 뒤 388, 1872 의 글 뒤 1932 포인터) | 첫 `verify983.py` 실행 BAD(328·376·1384·1592·1808·1872·2176·3384) | ✅ 채택(내 오류): 983.1 고침, 검증기 조건도 고침 |
| 5. D+1488 은 빈 글에 대한 진짜 참조(`_esp_handle_c_cmplt` 0xf00b5ccc `sethi` + 0xf00b5cdc `or %o0,872` → `_printf`) | `_check983codex.out` 풀이, D+1488 바이트 0 | ✅ 채택(내 오류: `_factsb.out` 에서 잡음 목록에 넣음): 983.1 고침 |
| 6. 동기 속도 글 셋 1808·1872·1936 은 쓰는 자리를 못 찾음, "153 글" 수에는 포인터 낱말 안 조각(411·2003)이 섞임 | `_factsc.out`(첫 사용자 없음 목록), 첫 `verify983` 의 411·2003 | ✅ 채택: 983.1 에 단서 보탬(153 은 문서에 쓰지 않았음) |
| 7. 네 잡음 판정은 맞음, 그러나 `facts983b` 목록은 판정이 아님 | `_check983codex.out` 풀이 넷 | ✅ 채택: 983.1 에 풀이 넷과 목록의 한계 적음 |
| 8. 상태 표 30 짝·값·대상·[3636,3648)·`<BAD>`·[4022,4024), `@(#)` 없음, G9+8288 | `verify983.py` # 2 | ✅ 사실 |
| 9. 텍스트의 범위 밖 낱말은 switch 표 58 개(232 B)뿐, `_esp_ops` 에서 58 함수 모두 닿음 | `_check983codex.out`(58 낱말·함수별 수 같음); 닿음 분석은 다시 하지 않음 | ⚖️ 부분: switch 표는 사실로 983.1 에 넣음, 닿음은 codex 분석으로 표시 |
| 10. 공통 셋의 정의 객체·크기는 이미지에서 알 수 없음 | 링크된 기호의 `n_value` 는 주소(`_factsb.out` 2–16 행) | ✅ 채택: 983.1·983.2 에 단서 |
| 11. 재배치·의존 목록 필요: D 포인터 47(45 + 2), switch 표, `_scsi_options` 등, 함수 주소 다섯 | python 47/45/2, `_check983codex.out` 함수 주소 다섯 | ✅ 채택: 983.2 탐침 뼈대에 넣음 |
| 12. 객체 `__data` 를 4,024 B 로 못박으면 맞는 탐침을 버릴 수 있음(R 784/778) | `m4_sparc_rdm.py` 5 행(원본 구간 784 B), `m4-sparc-rs-adopt-20261205.json` 250 행 `data_size` 778 | ✅ 채택: 4,022–4,024 B 허용으로 983.2 고침 |
| 13. `facts983b` 의 §962 셈은 키 오류(바른 셈은 `facts983d`), 139,952 의 셈법을 밝힐 것(다른 셈 139,304) | `_factsb.out`(entries 0) 대 `_factsd.out`; python 198,596 − 58,644 = 139,952, 차 648 | ✅ 채택: 983.2 에 셈법 둘을 적음 |

### 983.5 결과(2026-12-06; 07 불변, 실기 run 없음)
- **내 오류(먼저)**: (1) 983.1 초안에 "글 뒤는 다음 8 B 자리까지 0" 이라 적었으나, 4 B 자리의 포인터 낱말·표가 글 바로 뒤에 붙는 곳이 있습니다. 첫 `verify983` 실행의 BAD 와 codex 지적 4 가 같은 것을 가리켰습니다. (2) `_factsb.out` 에서 D+1488 을 잡음 목록에 넣었으나, 빈 글에 대한 진짜 참조입니다(codex 지적 5). (3) `facts983b.py` 의 §962 셈은 키 이름을 잘못 써서 빈 결과였습니다(바른 셈은 `facts983d.py`). (4) `facts983b.py` 첫 실행은 주소를 만드는 `or` 를 메모리 명령으로 셌습니다(고친 뒤 다시 돌림, 옛 출력 `_factsb.v1-wrong-or.out`). (5) 검증기를 처음 만들 때 읽기 부분을 한 줄 덜 옮겨 문법 오류가 났습니다(돌리기 전에 고침). 모두 983.1–983.2 와 검증기를 고쳤습니다.
- **나눔**: 바이트에서 ESP 를 더 나눌 결정적인 안쪽 경계를 찾지 못했습니다. ESP 는 함수 58(텍스트 18,704 B, switch 표 58 낱말 포함), 자료 4,024 B(외부 기호 열, 글·포인터 낱말·상태 표), 공통 셋으로, 한 번역 단위와 맞는 꼴입니다(여럿일 가능성은 배제 못함).
- **제안**: ESP 전체를 한 단위(가칭 `esp.c`)로 바이트 탐침하고, 크기 때문에 한 파일을 매번 통째로 컴파일하면서 함수별 맞음 수를 보며 여러 차례로 나누어 씁니다. 지지 조건과 재배치·의존 목록은 983.2 에 있습니다. 탐침 여부와 방법은 사용자 결정입니다.
- **검증**: 독립 검증 `scratch/p983/verify983.py`(프로젝트 도구 없이 원본 Mach-O 를 직접 읽음; 읽기 부분은 verify975 의 것을 옮김) **ALL OK 23 / 23**(`scratch/p983/verify983.out`). 앞 검증기 verify981 본문(D246; §982 는 검증기 없음) **OK 35 / 36**(`scratch/p983/verify981-body-post983.out`): BAD 는 07 의 git 상태 검사 하나로, §978–§982 커밋(`fede9898a`) 때문이며 돌리기 전에 예측했습니다(`scratch/p983/verify981-prediction.txt`).
- **다음**: ESP 탐침을 할지, 한다면 방법(한 번에 전부 또는 여러 차례로)은 사용자 결정입니다. §983 과 D312·D313 은 커밋하지 않았습니다.

## 984. M4-SPARC-54 — D314: ESP 의 바이트 탐침, 함수 묶음을 차례로 더해 가는 꼴(코딩 전 계획, 2026-12-06; 07 불변, 실기는 컴파일만; §982 꼴에 §983.2 의 조건)

### 984.1 사실(python; §983.1 의 사실을 그대로 쓰고, 묶음은 `scratch/p984/groups984.py` → `_groups.out`)
- ESP = 텍스트 [0xf00b374c, 0xf00b805c)(18,704 B, 함수 58), `__data` [0xf011e198, 0xf011f150)(4,024 B), 공통 셋, `__bss` 없음(§983.1).
- **앞에서부터 더하면 자료도 앞부분이 맞아야 함**: D 의 앞 [0, 280) 은 외부 자료 기호 열(정의 차례)이고, 그 뒤의 글·포인터 낱말·상태 표는 쓰는 함수의 텍스트 차례대로 놓입니다(§983.1). 그래서 텍스트 차례의 앞 함수 K 개만 쓴 파일을 컴파일하면 객체의 텍스트는 원본 E 의 앞부분, 자료는 원본 D 의 앞부분이 **되리라는 가설**을 세웁니다(함수 차례가 컴파일러의 자료 내보내기 차례를 정하지는 않으므로 바이트로 시험할 가설입니다; 984.4 의 1). `_groups.out` 의 data-reach 는 앞 함수들이 처음 쓰는 자료 끝의 누적 최댓값이라 만든 방식 때문에 줄지 않으며, 58 번째 `_esp_state_name` 에서 4,022 에 닿습니다.
- **묶음**(텍스트 차례, 함수 경계, 대략 18,704/8 B):

  | 묶음 | 함수(차례 번호) | 텍스트 B | 누적 B | 자료 끝(단서) |
  |---|---|---|---|---|
  | G1 | `_esp_identify` .. `_esp_abort`(0–3) | 2,436 | 2,436 | 625 |
  | G2 | `_esp_reset` .. `_esp_startcmd`(4–9) | 2,228 | 4,664 | 654 |
  | G3 | `_esp_link_start` .. `_esp_handle_unknown`(10–16) | 2,132 | 6,796 | 962 |
  | G4 | `_esp_handle_cmd_start` .. `_esp_handle_data_done`(17–23) | 2,640 | 9,436 | 1,448 |
  | G5 | `_esp_handle_c_cmplt` .. `_esp_onebyte_msg`(24–28) | 2,008 | 11,444 | 1,766 |
  | G6 | `_esp_twobyte_msg` .. `_esp_reconnect`(29–32) | 3,200 | 14,644 | 2,363 |
  | G7 | `_esp_istart` .. `_esp_abort_allcmds`(33–48) | 2,020 | 16,664 | 2,722 |
  | G8 | `_esp_internal_reset` .. `_esp_state_name`(49–57) | 2,040 | 18,704 | 4,022 |

  자료 끝은 §983 의 훑기(3396 이상을 가리키는 것은 `_esp_state_name` 밖에서 잡음으로 뺌)에서 나온 단서이고, 판정에는 쓰지 않습니다(판정은 아래처럼 원본 앞부분과 바이트로 맞댐). 첫 사용자를 찾지 못한 자료(포인터 낱말 304·324 등, 동기 글 1808/1872/1936, 상태 표 대상 글 3648–4000)는 이 단서에 들지 않습니다; 후보는 이것들을 원래 오프셋에 놓도록 쓰고, 빠지거나 자리가 밀리면 자료 앞부분 바이트 맞댐에서 드러납니다(984.4 의 12).
- **선례(§982 S, python 확인)**: 정적 초기값 표 `scsi_dtype_names` 는 소스에서 "Direct Access" … "Changer", "Communications" 차례인데(`scratch/p982/iter/p05/scsi_subr.c`), 자료에서는 "Communications"(48), "Changer"(64) … "Direct Access"(184) 로 **거꾸로** 놓였습니다(`m4_sparc_spm.py` `STRINGS`). 그래서 ESP 의 상태 표(3396–3636, 대상 글 3648–4000)와 포인터 낱말의 글은 함수 안 글과 따로, 이 선례의 차례를 후보로 시험합니다(984.4 의 11).
- 이웃(python 확인): 텍스트 앞 `_obio_match`(0xf00b3650, ESP 밖), 뒤 `_scsi_add_device`(0xf00b805c, §979 에서 받아들인 SC `scsi_config.c`); 자료 앞 `_hex_unit_devices`(0xf011e068) 구간의 끝 8 B `" %d %x\n\0"`, 뒤 `_scsi_ncmds_per_dev`(0xf011f150, SC 자료). D[4022, 4024) 는 0.

### 984.2 방법
- **새 도구** `10_tools/reconstruction/m4_sparc_espm.py` + `test_m4_sparc_espm.py`: `m4_sparc_spm.py` 를 바탕으로 새로 씁니다. 바뀌는 곳: 단위 하나 `esp`; 함수 58 표는 원본 기호에서 만들어 박아 둠; `__bss` 와 그 자리·대체 판정을 모두 뺌; `gates()`·`judge()` 의 함수 기대를 앞 K 개로 자름(정확한 범위 대응은 그대로); `data_check` 는 앞부분용으로 새로 씀(L 안에 든 글·재배치 칸만 보고, 원본 끝까지 0 인지는 K = 58 에서만); `MAX_ITER` = 40(984.4 의 9·10·17). 실행 `scratch/p984/run984.sh NN`(§982 의 `run982.sh` 꼴; 이름과 NN 검사 `0[1-9]|[1-3][0-9]|40` 를 바꿈).
- **되풀이** pNN(NN = 01–40; 한도 40 은 묶음 여덟과 묶음마다 몇 번의 고침을 셈한 값): 후보 `scratch/p984/iter/pNN/esp.c` 를 원본 바이트에서 씁니다(D024·D237; 구조체·필드·지역 이름은 가칭, 머리 파일 없이 파일 안 선언). `m3p981-stage` 사본의 `src/bsd/dev/sparc/esp.c` 에 넣고, §982 와 같은 줄(x86 G1X `machdep.c` 줄의 SPARC 판, 소스만 옮김)로 `-M` 과 컴파일만 합니다. run `m4p984-sparc-pNN`. 묶음 Gk 를 쓰는 동안 파일에는 G1..Gk 의 함수만 텍스트 차례대로 둡니다. 뒤 묶음의 함수는 정의하지 않고, 부르는 곳이 있으면 외부 기호로 남깁니다.
- **판정**(`compare`; L1 은 텍스트를 E0, 자료를 D0 에 놓고 비교):
  - 관문: MH_OBJECT·SPARC; 구역은 `__text` 와 보통 `__data` 둘뿐(`__bss`·`__cstring`·`__const` 가 나오면 실패); 텍스트 정의 = 원본의 앞 함수 K 개(1 ≤ K ≤ 58)가 원래 상대 자리에 모두 외부로, `__text` 크기 = 그 크기 합; `__data` 의 외부 정의 = 원본의 외부 자료 기호 열 개가 원래 오프셋에; 지역 자료 기호는 기록만 하되 이미지 이름이면 실패; 그 밖에는 외부 미정의(값 0)와 원본 이름의 COMMON 만; 외부 재배치가 지역 기호를 가리키지 않음; 맞춤; 이름 겹침 없음.
  - 자료: 객체 `__data` 길이를 L 이라 하면, 재배치 칸 밖의 바이트가 원본 D[0, L) 과 같고, `__data` 재배치는 원본 포인터 낱말 47 개 가운데 L 안에 드는 것과 같은 자리에 모두 VANILLA 4 B 이며, L1 의 `__DATA,__data` 에 바이트 차이·다른 참조·검증 못한 참조가 없고 참조 수가 재배치 수와 같아야 합니다. K = 58 이면 L 은 4,022 또는 4,024 이고 원본 [L, 4,024) 는 0 이어야 합니다(§983.4 지적 12).
  - 함수: K 개 모두 L1 에서 MATCH(바이트 차이·다른 참조·검증 못한 참조 없음). 바깥 함수·자료와 뒤 묶음 함수에 대한 참조는 외부 재배치로, L1 이 원본 이미지의 같은 이름 주소에 맞댑니다(`l1_sparc.py` `evaluate` 의 extern 길). switch 표 낱말은 `__text` 의 지역 VANILLA 재배치일 때 텍스트 자리로 맞대지고, SECTDIFF 꼴이면 L1 이 지원하지 않아 검증 못한 참조가 되어 실패합니다(984.4 의 7).
  - 더한 관문(984.4 의 6·13): 외부 미정의 기호는 모두 원본 이미지에 정의된 이름이어야 하고(목록은 기록), `__data` 와 `__text` 의 지역 재배치가 가리키는 값은 그 대상 구역의 객체 크기 안이어야 합니다(L1 의 지역 길은 대상이 구역 안인지 보지 않으므로).
  - `-M` 과 컴파일의 stderr 가 모두 비어야 합니다. 이것은 바이트 맞음과 따로 "stderr" 로 기록해, 진단 출력 때문에 실패한 것과 바이트가 다른 것을 구별합니다(984.4 의 16).
  - 상태: K = 58 에서 위가 모두 맞고 L1 이 OBJECT_MATCH 이면 "supported"; K < 58 에서 위가 모두 맞으면 "prefix K/58 supported"(지지가 아니라 진행 표시); 그 밖은 "not supported" 와 MATCH 함수 수.
- **원본 검사**(`original_ok`): 58 함수의 이름·주소·연속, E 앞 `_obio_match` 끝과 뒤 `_scsi_add_device` 시작, D 앞 8 B(앞 객체 글 끝)와 뒤 8 B(SC 자료), D 의 외부 기호 열, 포인터 낱말 47 개의 자리와 대상, `@(#)` 없음.
- **기록**: 되풀이마다 `scratch/p984/cmp-pNN-1.json`; 마지막(지지 또는 멈춤)에 `09_validation/reconstruction/m4-sparc-espm-984-<날짜>.json` 과 독립 검증 `scratch/p984/verify984.py`(앞 검증기 verify983 본문도 다시 돌림, D246). 07·`stage_sparc.py` 를 바꾸지 않으므로 회귀는 돌리지 않습니다.
- **멈출 때**: 한 묶음이 되풀이 여섯 번 안에 "prefix 지지" 에 닿지 않으면, §978·§982 꼴의 RTL 진단으로 갈지 사용자에게 여쭙니다. 묶음마다 여섯 번이 보장되지는 않습니다(8 × 6 = 48 > 40, python). 한도 40 이 먼저 닿을 것 같으면 그때도 여쭙니다(984.4 의 15).

### 984.3 하지 않는 것
- 07·`stage_sparc.py`·앞 기록은 바꾸지 않고, 링크·부팅은 하지 않습니다. 지지되어도 받아들임은 따로 결정합니다.
- SunOS 등 밖의 글은 보지 않습니다(D237). 파일 이름 `esp.c`·구조체·필드 이름은 가칭이고, 원래 파일 나눔·공통의 주인은 이 탐침이 정하지 않습니다.
- 앞 묶음이 맞은 뒤에도 뒤 묶음을 쓰면서 앞 함수 글을 바꾸게 되면, 그 되풀이에서 앞 함수도 다시 판정합니다(앞 묶음의 지지를 따로 고정하지 않음).

### 984.4 codex 교차검토 판정(gpt-6.1-sol, read-only, 2026-12-06; 17 개 모두 내가 다시 확인)
- **내 오류(먼저)**: (1) 984.1 초안에 data-reach 가 "줄지 않고 늘어난다" 고 적었으나, 스크립트가 누적 최댓값을 내므로 당연한 성질이었고, 앞부분 가정은 사실이 아니라 시험할 가설입니다(1). (2) 984.2 초안에 switch 표를 "L1 이 이름으로 맞댐" 이라 적었으나, 이름이 아니라 지역 재배치 꼴에 달렸습니다(7). (3) "실행 스크립트는 이름만 바꿈" 은 틀렸습니다: NN 검사도 바꿔야 합니다(17). 모두 984.1–984.2 를 고쳤습니다.

| # | codex 주장 | 내 검증 | 판정 |
|---|---|---|---|
| 1 | 앞부분 가정은 증명되지 않았고 data-reach 는 만든 방식 때문에 줄지 않음 | `scratch/p984/groups984.py:49` `reach = max(... if i <= idx ...)` | ✅ 채택(984.1 고침) |
| 2 | `_esp_ops` 의 함수 포인터는 `_esp_identify`·`_esp_attach` 둘뿐, 둘 다 G1 | python: D[0,280) 의 0xf0… 낱말 = 64/112/180/224(D 안) + 232 `_esp_identify` + 236 `_esp_attach` | ✅ 사실 |
| 3 | `reloc_mask` 는 type 0·4 B·non-pcrel·구역 안만 요구, 지역/외부를 가리지 않음 | `m4_sparc_spm.py:178-185` | ✅ 사실(2 때문에 ESP 에서는 쓰일 일 없음) |
| 4 | L1 은 외부 포인터를 원본 이름으로, 지역 포인터를 대상 구역 자리로 맞댐 | `l1_sparc.py:107-146` | ✅ 사실 |
| 5 | 아직 안 쓴 ESP 함수 호출은 외부 재배치와 원본 이름으로 맞대짐 | `l1_sparc.py:108-119`(`img.symbol(name)`), 137-142(WDISP) | ✅ 사실(984.2 에 적음) |
| 6 | 이름 관문은 그런 미정의를 막지 않지만, 쓰지 않는 미정의도 통과시키므로 허용 목록이 낫다 | `m4_sparc_spm.py` `gates`: `local_names_ok` 는 지역 정의만, `others_ok` 는 UNDF 이름을 보지 않음 | ⚖️ 부분 채택: 미정의는 원본 이미지에 정의된 이름이어야 한다는 관문만 더함(쓰는지 여부는 L1 참조로 이미 드러남) |
| 7 | 텍스트 지역 VANILLA switch 표는 지원, SECTDIFF 꼴은 지원 안 함(검증 못함) | `sparc_reloc.py:21` `UNSUPPORTED`, `l1_sparc.py:89-91·120-146` | ✅ 채택(984.2 고침) |
| 8 | L1 은 객체에 없는 원본 함수를 보지 않으므로 K < 58 에서도 OBJECT_MATCH 가 나옴 | `l1_sparc.py:244`(객체 구역 크기만 읽음), 299-336(객체 기호로 함수 범위) | ✅ 사실(K = 58 조건 유지) |
| 9 | spm 의 자료 검사는 앞부분에 그대로 못 씀(모든 글·끝까지 0·전체 재배치 요구) | `m4_sparc_spm.py:189-220` `data_check`/`data_check_s` | ✅ 채택(앞부분용으로 새로 씀) |
| 10 | `gates()`·`judge()` 도 전체 함수 목록을 요구하므로 K 로 잘라야 하고 bss 부분을 빼야 함 | `m4_sparc_spm.py:126-172`(`gates`), `226-261`(`judge`) | ✅ 채택 |
| 11 | 정적 초기값 표의 글이 거꾸로 놓인 선례(S) | `scratch/p982/iter/p05/scsi_subr.c:237-247`(Changer 다음 Communications), `m4_sparc_spm.py` `STRINGS`(48 Communications, 64 Changer, 184 Direct Access) | ✅ 채택(984.1 에 선례로 적음) |
| 12 | 첫 사용자 훑기는 자료 전체의 주인·자리를 정하지 않음; 첫 사용자 없는 자료의 배치 전략이 필요 | `scratch/p984/_groups.out` 끝 줄(첫 사용자 없는 오프셋 목록) | ✅ 채택(원래 오프셋에 놓도록 씀; 빠지면 바이트 맞댐이 잡음) |
| 13 | L1 지역 길은 대상이 구역 안인지 보지 않음 | `l1_sparc.py:120-146`(`V + add` 에 경계 검사 없음) | ✅ 채택(대상 크기 안 관문 더함) |
| 14 | 맞춤은 구역 시작의 맞춤이지 L 의 배수가 아님; E0 은 4 B 맞춤(8 B 아님), D0 은 8 B 맞춤(16 B 아님) | python: E0%8 = 4, E0%4 = 0, D0%8 = 0, D0%16 = 8; `m4_sparc_spm.py` `align_ok` | ✅ 사실(그대로 둠) |
| 15 | 8 × 6 = 48 > 40 이므로 묶음마다 여섯 번은 보장되지 않음 | python 48 | ✅ 채택(984.2 고침) |
| 16 | stderr 빈 것은 보수적 조건; 바이트 차이와 따로 기록하라 | `m4_sparc_spm.py` `judge`(`stderr_empty is True`) | ⚖️ 부분 채택: 조건은 그대로, 기록만 따로 |
| 17 | `run982.sh` 는 01–08 만 받으므로 이름만 바꿔서는 안 됨 | `scratch/p982/run982.sh:3` `0[1-8]`, `m4_sparc_spm.py:32` `MAX_ITER = 8` | ✅ 채택(984.2 고침) |

### 984.5 결과(중간, p18 까지; 되풀이 18/40)
- 묶음별 첫 되풀이: G1 p01–p06, G2 p07, G3 p13, G4 p16, G5 p17(파일 안 함수 이름은 python 으로 `scratch/p984/iter/pNN/esp.c` 에서 셈). 형식 지지("prefix K/58 supported")는 G1 의 p06(`_cmp-p06.out`, `prefix 4/58 supported`)뿐입니다. G2 는 변형 없는 K = 10 run 이 없어 형식 지지가 확인되지 않았습니다(p07·p11 은 `gate`). 다만 변형 없는 p16(K = 24)에서 G2 함수는 바이트·참조 차이가 없습니다(`_esp_reset` 은 자료 실패 탓에 DIFF 0 0 0).
- p18(본 함수 29 + 진단 변형): `scratch/p984/variants.py` 의 정규화 낱말 비교(호출 변위, `sethi` 즉치, 즉치 꼴 명령의 낮은 10 비트를 가림; 바이트·재배치 같음의 증거가 아님)에서 차이 0 인 함수 19, 차이가 switch 표 낱말뿐인 함수 2(`_esp_commoncap` 16, `_esp_handle_unknown` 8; `cmp-p18-1.json` 전체 비교에서 두 함수 모두 텍스트 바이트·참조 차이 0, 단 자료가 실패해 판정은 DIFF), 다른 함수 8(`scratch/p984/_var-p18.out`): `_esp_link_start` 2, `_esp_handle_cmd_done` 13, `_esp_handle_msg_out` 2, `_esp_handle_msg_out_done` 17, `_esp_handle_data_done` 209(변형 `char write` 꼴 38), `_esp_handle_c_cmplt` 91, `_esp_handle_msg_in_done` 2, `_esp_onebyte_msg` 99. 자료의 앞부분 [0, 1766) 은 포인터 낱말 밖에서 원본과 같습니다(p17 python 셈; 자료 전체는 변형의 정적 변수 때문에 더 길어 지지되지 않음).
- 멈춤(984.2): G3 는 p13–p18 여섯 번 안에 지지되지 않았습니다. `_esp_link_start` 의 두 낱말은 `esp_printstate(esp, "...")` 의 인수 적재 차례입니다. 원본은 `sethi`(두 번째 인수 상위부) → `or %g0,%o2,%o0` → `call` → `or`(지연 칸) 차례인데, 후보는 `or %g0,%o2,%o0` 가 먼저입니다. 이 탓에 분기 지연 칸도 다른 명령으로 채워집니다. 소스 꼴 셋(조건 뒤집기 v2, register 뺀 v3, 본문)으로는 바뀌지 않았습니다. G4 의 `cmd_done`(원본은 sethi 먼저, esp `%o2`·intr `%o1`)과 `msg_out` 도 같은 부류로 봅니다. 사용자 결정 D315 로 984.6 의 RTL 진단을 합니다.

### 984.6 RTL 진단 1 단계: 덤프 run d01(코딩 전 계획, 2026-12-06; D315; 07 불변, 실기는 컴파일만)
- **사실(이 세션, python·열람)**: 빌드 깃발은 `-O2`(`m4p984-sparc-p18.cmd`). 원본 ESP 텍스트에서 호출 앞 세 명령 안에 `sethi` 가 첫 인수 복사(`or %g0,%rN,%o0`)보다 먼저 오는 자리는 글자 그대로 훑으면 여섯입니다(`_dis_g1`–`_dis_g5`): `_esp_attach` 둘, `_esp_handle_cmd_done`, `_esp_handle_data`, `_esp_handle_data_done`, `_esp_handle_msg_in_done`. 이 훑기는 자료 흐름을 보지 않습니다. `_esp_handle_data` 의 앞 `sethi` 는 `%o4` 에 0x1000(마스크)이고 글 주소의 `sethi %o1` 은 `%o0` 복사 뒤입니다. `_esp_link_start` 는 상위부를 앞 분기의 지연 칸으로 올렸고, `_esp_handle_msg_out` 은 호출 네 명령 앞에 둡니다(창 밖). 이 가운데 `_esp_attach` 의 `esplog(esp, 3, "Bad clock frequency- setting 20mhz, asynchronous mode")` 자리(원본 0xf00b39d4: `sethi %o2` → `or %g0,%l2,%o0` → `or %g0,3,%o1` → `call` → `or %o2,…`)는 p18 후보에서도 원본과 같습니다(`_esp_attach` 낱말 차이 0). 반대로 `_esp_handle_unknown` 의 `esp_printstate(esp, "Unknown bus phase")` 는 원본도 후보도 `or %g0,%l0,%o0` 가 먼저입니다(맞음).
- **d01**: p18 글(`scratch/p984/iter/p18/esp.c`, sha256 d3956961…)을 스테이지 `m4p984-p18-stage`(목록 sha256 21abbd2e…) 그대로에서, p18 의 `-c` 컴파일 줄(명령 파일 `m4p984-sparc-p18.cmd` sha256 38489dcd… 의 `-o stage/P984p18__E__esp.o` 줄; 줄만은 줄바꿈 없이 sha256 f6c085d8…)에 §951 의 덤프 깃발 13 개(`-dr -dj -ds -dL -dt -df -dc -dS -dl -dg -dR -dJ -dd`, `m4_sparc_ckd.DFLAGS`)를 `-g` 앞에 더하고, 경로를 `@R/` 로 바꾼 한 줄 `RUNIN stage/d01 …` 로 다시 컴파일합니다(`-M` 줄 없음). run `m4p984-d01`. 실행은 `scratch/p984/run984d.sh d01`(`scratch/p982/run982d.sh` 바탕: 받는 값은 `d01` 하나, 스테이지 `m4p984-p18-stage`, run·산출물·collect 경로 `m4p982` → `m4p984`·`scratch/p984`, 지문 기준 m3p981 그대로; LOCK 은 스크립트가, gnfsd 는 실행 전 `pgrep` 으로 따로 확인).
- **같음 확인(덤프 읽기 전)**: d01 객체가 p18 객체(sha256 5475cacf…)와 머리(파일 형·CPU 형·부형·플래그)·코드(구역·바이트·재배치·비디버그 기호)가 같고, 디버그 기호는 소스 경로 한 줄만 달라야 합니다. 상태 `00 0`, stderr 0 B, 덤프 접미사 집합이 `PASSES` 13 개와 정확히 같고, `out/` 의 파일은 `d01/esp.o`·덤프 13·`_log/{00.err,00.out,status}`·`run.json` 뿐이어야 합니다(spmd `equiv_data` 는 이 목록을 정확히 보지 않으므로 새 도구에서 조임). 하나라도 어긋나면 덤프를 읽지 않고 멈춥니다.
- **읽을 함수와 질문**: `esp_link_start`·`esp_handle_cmd_done`·`esp_handle_msg_out`(부류), 대조 `esp_attach`(sethi 먼저인데 맞는 자리)·`esp_handle_unknown`(mov 먼저인데 맞는 자리). 패스마다 경계 레코드 차례, `(high:`/`lo_sum` 레코드, `.lreg`/`.greg` 레지스터 줄을 뽑습니다(§982 `m4_sparc_spmd` 의 `order`·`highs`·`reg_lines` 꼴). 보는 것: (1) 호출 인수의 하드 레지스터 적재가 `.rtl` 에서 어떤 차례·어떤 꼴(상위부가 의사인지 하드 레지스터인지)인가; (2) 그 차례가 어느 패스(`.sched`·`.sched2`·`.dbr` 등)에서 정해지거나 바뀌는가; (3) `esp_attach` 자리에서 상위부를 앞당긴 패스와 그 조건이 `esp_link_start` 와 어떻게 다른가. 바꾼 규칙과 조건은 덤프로 증명되지 않고(원본 컴파일의 RTL 은 없음), `.rtl` 에 이미 있는 차례는 더 거슬러 갈 수 없으므로, 덤프에서 본 사실과 해석을 나눠 적습니다. `esp_link_start` 는 호출 줄만이 아니라 앞 분기의 지연 칸(`.dbr` 의 sequence)도 봅니다. `cmd_done` 의 `%o1`/`%o2` 배정 바뀜은 명령 차례와 따로 다룹니다. 컴파일러 소스는 읽지 않습니다(D237).
- **도구**: 새 `10_tools/reconstruction/m4_sparc_espd.py` + `test_m4_sparc_espd.py`. `m4_sparc_spmd.py` 1 단계(`dump_line_s`·`base_check`·`compile_line`·`cmd_cmd`·`equiv_data`·`dumps_text`·`order`·`highs`·`reg_lines`)를 바탕으로, 단위 상수(REL `src/bsd/dev/sparc/esp.c`, OBJ `esp.o`, DUMP `esp.c.`, RID `m4p984-`, 함수 다섯, 기준 BASES d01 = p18 의 sha256 다섯)를 바꾸고, 함수는 import 해 전역을 바꾸지 않고 새 파일에 옮겨 적습니다(`function_text`·`stab_tuples`·`stabs_compare`·`header` 와 명령 분기 포함). 스테이지 검사는 `m4_sparc_spm` 대신 `m4_sparc_espm.stage_check('18')` 과 `m5_sparc_probe.walk` 를 맞댑니다. spmd·ckd·espm 은 바꾸지 않습니다.
- **기록**: `scratch/p984/equiv-d01.out`·`dumps-d01.out`; 마지막 기록 `09_validation/reconstruction/m4-sparc-espm-984-<날짜>.json` 에 d01 의 같음·덤프 요약을 넣습니다. d01 은 진단이라 되풀이 한도 40 에 세지 않고, 결과로 만든 소스 꼴 시험은 다음 pNN(한도에 셈)에서 합니다.
- **다음**: 덤프 사실을 984.8 에 적고, 그 사실에서 나온 소스 꼴 가설만 다음 pNN 변형으로 시험합니다. 가설이 나오지 않으면 멈추고 여쭙니다.

### 984.7 교차검토(codex, 984.6 코딩 전, 2026-12-06; gpt-6.1-sol, 읽기 전용) 판정
- **내 오류(먼저)**: (1) 984.5 초안의 "G1·G2 는 지지됐고" 는 틀렸습니다(형식 지지는 G1 p06 뿐). (2) 984.6 초안의 sha256 38489dcd… 는 컴파일 줄이 아니라 명령 파일 전체입니다. (3) "sethi 먼저 여섯 자리" 는 자료 흐름을 보지 않은 글자 훑기이고, `_esp_handle_data` 는 이 부류가 아닙니다. 모두 984.5–984.6 을 고쳤습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. `variants.py` 는 즉치 꼴 명령 모두의 낮은 10 비트·sethi·호출을 가리므로 "낱말이 모두 같음" 은 과함 | `scratch/p984/variants.py` 12–16 줄 `norm()` 열람(op 2/3 의 i 비트면 `x & ~0x3ff`) | ✅채택(984.5 고침) |
| 2. 형식 지지는 G1 p06 뿐, G2 는 확인 안 됨; `_esp_handle_unknown` 은 전체 비교에서 DIFF(자료 실패) | `_cmp-p06.out` 11 줄 `prefix 4/58 supported`, `_cmp-p07.out`·`_cmp-p11.out` `gate`; `summ.py cmp-p16-1.json`·`cmp-p18-1.json`(`_esp_identify`·`_esp_reset`·`_esp_handle_unknown` 등 DIFF 0 0 0) | ✅채택(984.5 고침) |
| 3. 묶음 첫 되풀이 p07·p13·p16·p17, p13–p18 여섯 번, 자료는 앞부분 주장 | 이 세션 python(pNN 의 함수 목록), p17 자료 python 셈 | ✅사실(앞부분이라고 고쳐 적음) |
| 4. sha256 넷 맞음, 단 38489dcd… 는 파일 전체; 줄은 f6c085d8…(줄바꿈 없이) | `sha256sum` 출력과 python `hashlib`(f6c085d8 / 1d613d23) | ✅채택 |
| 5. 컴파일 줄 꼴(-c·-g·-imacros 각 하나, -Isrc/ 11, -M 없음, 소스·출력) | 이 세션 python 셈(11 1 1 False `src/src/bsd/dev/sparc/esp.c`) | ✅사실 |
| 6. 여섯 자리의 주소 | `_dis_g1`/`_dis_g4`/`_dis_g5` 해당 줄(내 훑기 출력과 같음) | ✅사실 |
| 7. 여섯 자리는 같은 부류가 아님(`handle_data` 는 0x1000 마스크; link_start 는 지연 칸, msg_out 은 창 밖) | `_dis_g4.out` 300–316 줄(f00b56b0 `sethi %hi 0x1000` → `%o4`), 80–95 줄(f00b5330 sethi, call f00b5340), `sbs.py` p17 link_start 68 줄 | ✅채택(984.6 고침) |
| 8. attach 0xf00b39d4 = "Bad clock frequency…", unknown 은 mov 먼저 | 이 세션 python 으로 sethi/or 낱말 풀이(D+544 "Bad clock…", D+944 "Unknown bus phase", D+656 "Linked command…") | ✅사실 |
| 9. `dump_line_s` 단정은 그대로 통함; import 해 전역을 바꾸면 기본 인수 함정 | `m4_sparc_spmd.py` 46–73 줄 열람(`src_rel=REL` 기본값); 통함 여부는 새 시험에서 확인 | ⚖️부분(옮겨 적기로 함; 통함은 시험으로 확인할 일) |
| 10. `base_check` 는 SPM → espm 바꿈과 빠진 의존 함수가 필요 | `m4_sparc_spmd.py` 159–164 줄(`SPM.stage_check`), `m4_sparc_espm.py` 308–315 줄 | ✅채택(984.6 고침) |
| 11. 같음·stabs 비교는 알맞음, d01 stabs 는 컴파일 전 미확인 | `m4_sparc_spmd.py` 142–152·186–213 줄 열람 | ✅사실(단정은 약하게 하지 않음) |
| 12. `equiv_data` 는 덤프 13 개·다른 파일 없음을 정확히 보지 않음 | `m4_sparc_spmd.py` 198 줄(`startswith`), 207 줄(`_log/` 통째 제외); `m4p982-d01/out` 파일 목록(`find`) | ✅채택(정확한 목록으로 조임) |
| 13. 실행 스크립트 바꿈을 낱낱이 적고 gnfsd 는 따로 확인 | `scratch/p982/run982d.sh` 3·8·21 줄 열람 | ✅채택(984.6 고침) |
| 14. -dS·-dR·-dd 와 .sched·.sched2·.dbr 이 있음, link_start 는 앞 분기 지연 칸도 볼 것 | `m4_sparc_ckd.py` 26–27 줄(DFLAGS·PASSES) 열람 | ✅채택 |
| 15. 덤프는 후보 쪽의 첫 바뀜만 보여 줌; 대조의 호출 맥락이 다름; cmd_done 배정은 따로 | 판단형(원본 RTL 이 없다는 사실로 근거) | ✅채택(984.6 고침) |
| 16. 덤프 깃발의 코드 영향은 같음 관문으로 경험적으로 확인 | `m4p982-d01` 선례(같음 참)는 이전 기록; ESP 는 run 뒤에 확인 | ⚖️부분(관문 유지) |
| 17. 규칙 충돌 없음; 컴파일러 소스 금지를 명시할 것 | `AGENTS.md`, D237 행 | ✅채택(984.6 에 D237 명시) |

### 984.8 d01 결과(덤프에서 본 사실, 2026-12-06)
- **도구·run**: `10_tools/reconstruction/m4_sparc_espd.py`(254 줄, sha256 6b2a16b2…) + `test_m4_sparc_espd.py`(74 줄) 4 OK. `scratch/p984/run984d.sh`(sha256 720afaa4…; `run982d.sh` 와의 차이는 984.6 의 목록뿐, `diff` 로 확인). run `m4p984-d01`: 지문 앞뒤 같음(m3p981 과 같음), 상태 `00 0`, stderr 0 B. `equiv d01`(`scratch/p984/equiv-d01.out`): `ok` 참. 머리·코드 같음, 디버그 기호는 소스 경로 한 줄만 다름, 덤프 접미사 13 개가 정확히 맞음, 다른 파일 없음(파일 전체는 경로 때문에 다름). 덤프 읽기 `scratch/p984/dumps-d01.out` 29,023 줄.
- **`esp_link_start` 의 차례(패스별)**:
  - `.rtl`: 상위부 `r82 = high(LC19)`(insn 41)과 `r81 = lo_sum(r82)`(42)이 먼저 오고, 그다음 `%o0 = esp`(44), `%o1 = r81`(46), 호출 48 순입니다.
  - `.combine`: 42 가 46 에 합쳐집니다. 차례 41(high) → 44(mov) → 46(`%o1 = lo_sum`) → 48 은 원본 기계어의 차례와 같습니다.
  - `.sched`(첫 스케줄링): 44 → 41 → 46 → 48 로 바뀝니다. 기록(블록 4)은 거꾸로 채우는 차례로 "T-3: 44 (1) 46 (7f000001), now 46 44" → "T-4: 44 (1) 41 (7f000001), now 41 44" → "T-5: 44" 입니다. 46 을 놓은 뒤 그 입력을 만드는 41 에 `7f000001` 이 붙어 44 보다 먼저 뽑힙니다.
  - `.sched2`: 같은 차례(값은 모두 1, 같으면 지금 차례를 유지)입니다.
  - `.dbr`: 앞 분기 지연 칸이 표적 줄의 첫 명령 44 로 채워지고, 호출 지연 칸에는 46 이 들어갑니다. 이것이 후보 기계어입니다.
- **원본 기계어와 맞대기(해석)**: 원본은 분기 지연 칸이 `sethi`, 표적이 `mov → call → (지연) or` 입니다. 그러니 원본의 `.dbr` 직전 차례는 41 → 44 → 46 이었을 것이고, 첫 스케줄링이 `.combine` 차례를 바꾸지 않은 것과 맞습니다. `cmd_done` 도 같습니다. `.combine` 은 40 → 43 → 45 이고, `.sched` 기록 "T-4: 43 (1) 45 (7f000001)" → "T-5: 43 (1) 40 (7f000001)" 로 43 이 앞섭니다. 원본은 블록 안에서 `sethi` 가 먼저입니다. 다만 후보 `cmd_done` 은 esp 가 `%o1` 이어서 `.sched2` 이후에도 반의존 때문에 mov 가 먼저일 수밖에 없습니다(원본 esp `%o2`, intr `%o1`). `esp_handle_unknown` 은 원본·후보 모두 mov 먼저이고, 후보 `.sched` 도 같은 꼴(104 → 101 → 106)입니다.
- **대조 `esp_attach`**: 원본처럼 sethi 가 먼저인 까닭은 블록 안 차례가 아닙니다. `.sched` 는 423(mov) → 425 → 420(high) → 427 로 mov 가 먼저인데, `.dbr` 이 420 을 앞 분기(jump 417)의 지연 칸으로 옮깁니다(`esp.c.dbr` 1447–1460 줄, sequence 1247). 그래서 `link_start` 와 같은 원인의 대조가 되지 못합니다.
- **`7f000001` 이 붙는 조건(경험적으로만)**: 같은 `.sched` 기록 전체에서 호출 바로 뒤의 준비 목록을 python 으로 모았습니다. `%o0` 를 채우는 명령에는 한 번도 붙지 않았고, `%o1` 이상을 채우는 명령에는 붙은 곳(getcap·setcap·link_start·unknown·cmd_done·msg_out 등)과 안 붙은 곳(attach 429·674, data_done 82 등)이 섞여 있습니다. "지금 놓은 명령에서 죽는 레지스터를 만드는 명령" 이라는 가설은 기록 전체와 맞지 않습니다(붙음·죽음 936, 붙음·안 죽음 385, 안 붙음·죽음 569). 붙는 규칙은 덤프만으로 정해지지 않고, 컴파일러 소스는 보지 않습니다(D237).
- **결론(사실의 범위)**: 부류의 직접 원인은 후보 컴파일의 첫 스케줄링에서 상위부(41/40)가 `7f000001` 로 앞당겨지는 것입니다. 원본에서는 그렇지 않았다는 것은 기계어에서 되짚은 해석입니다. 원본 글이 어떤 꼴이어서 그렇게 됐는지는 이 덤프로 정해지지 않습니다. 984.6 의 "가설이 나오지 않으면 멈추고 여쭙니다" 에 따라 여쭙니다.

### 984.9 D316: 되풀이를 이어 가며 부류 변형을 함께 시험(2026-12-06)
- 984.2 의 방법(되풀이 pNN, 한도 40, 판정·기록) 그대로 p19 부터 이어 갑니다. 각 pNN 의 본 함수는 지금까지 고친 꼴을 담고, 진단 변형 `NAME_vK` 는 파일 끝에 둡니다(변형은 형식 판정을 부풀리므로 형식 상태는 변형 없는 run 에서만 읽음, 984.5). 부류 변형은 `link_start`·`cmd_done`·`msg_out` 의 글 꼴을 바꾼 것이고, 바꾼 꼴과 결과(정규화 낱말 비교 + 필요하면 `sbs.py`)를 984.10 에 되풀이마다 적습니다. 새 도구는 만들지 않습니다(`variants.py`·`sbs.py`·`odiff.py`·`summ.py` 는 scratch 의 보조 도구).
- 멈춤: 984.2 의 묶음별 여섯 번 규칙은 이 부류에는 D316 으로 적용하지 않고, 다른 차이에는 그대로 적용합니다. 한도 40 이 먼저 닿을 것 같으면 여쭙니다.

### 984.10 결과(p19–p29; 되풀이 29/40, 2026-12-06)
- **세는 법**: `scratch/p984/variants.py` 의 정규화 낱말 비교(984.7 의 1: 호출 변위·`sethi` 즉치·즉치 꼴 낮은 10 비트를 가림; 바이트 증거가 아님)를 본 함수(`_vK` 가 아닌 것)만 python 으로 셉니다(`scratch/p984/_var-pNN.out`). 형식 상태는 변형 없는 run 에서만 읽습니다(984.5).
- **되풀이별 바뀐 꼴(본 함수에 넣은 것만)**:
  - p19–p21: G6(`twobyte`·`multibyte`·`finish_select`·`reconnect`)을 더함. `multibyte` 는 조건 승수 매크로 `ESPMINF`, 쓰지 않는 정적 `sync1..3` 고르기(`.umul/.udiv/.urem` 사슬이 남음), `xx = 0` 을 `if (offset > 15)` 앞에, `sdtr0:` 을 `if (xx > 35)` 블록 안에 둠. `finish_select` 는 `goto step34`, `cnt -= 4 - x`. `msg_in_done` 는 `c = regs->r_fifo;` 를 상태 저장 앞에 둠.
  - p22: `esplog`·`esp_printstate` 를 void 로 선언(둘 다 `restore %g0,%g0,%g0` 로 끝남). 이것으로 984.5 의 부류 `link_start`·`handle_cmd_done`·`handle_msg_out` 이 차이 0 이 됐습니다(p21: 2·13·2 → p22: 0·0·0, `_var-p21.out`·`_var-p22.out`). 회귀는 없었습니다. G7 열여섯을 더했고 열이 첫 시도에 차이 0.
  - p23: `init_cmd` 는 `*sp->c_scbcur = 0`, `runpoll` 은 `timeout` 초기화를 `e_128++` 앞에, `watchsubr` 는 `sp != esp->e_slots[...]`, `msg_out_done` 은 `u_char phase`.
  - p24: G8 아홉을 더함(일곱이 첫 시도에 차이 0: `internal_reset`·`eprintf`·`stat_int_print`·`printstate`·`dump_cmd`·`dump_datasegs`·`state_name`). 상태 이름 표 30 항목은 원본 자료에서 읽은 값과 python 으로 맞댐. `abort_curcmd` 는 `if (esp->e_65 != 0) return (esp_abort_allcmds(esp)); return (-1);`(조건식 꼴도 차이 0).
  - p25–p26: `c_cmplt` 는 `if ((perr = esp->e_stat & 0x20) != 0)`, `onebyte` 는 default 를 `A || (B && C)` 꼴로 하고 `char garbled`, `hw_reset` 은 칩 식별 저장을 if/else 로, `esplog` 는 `buf[len++] = '\n'; buf[len] = 0;`.
  - p27–p28: `watch` 의 원본 앞부분(같은 `%l0` 시험 둘)은 루프 맨 위에 라벨이 있는 꼴(goto 시험 v19)로 재현됐고, 루프 본문 첫 줄 `if (esp == 0) break;` 를 둔 `for`(v21)와 goto 꼴(v22)이 모두 차이 0. 본 함수는 v21(`_var-p28.out`).
- **p29(변형 없음, 형식 run)**: 글 `scratch/p984/iter/p29/esp.c`(2,632 줄, sha256 bc1ac6c4…), run `m4p984-sparc-p29` 상태 `00 0`·`01 0`, stderr 0 B. `cmp-p29-1.json`: K = 58, MATCH 7, 상태 `gate`(not supported). 자료는 지지(길이 4,022, 재배치 자리 맞음, L1 자료 깨끗). 관문 실패는 `sections_ok`·`definitions_ok` 둘이고, 원인은 텍스트 크기입니다: 원본 앞 58 함수 합 18,704 B, 객체 18,692 B, 차이 12 B(python) = `handle_data_done` 2 낱말 + `reconnect` 1 낱말. 이 탓에 뒤 함수가 모두 밀려 L1 비교에서 DIFF 가 됩니다.
- **정규화 비교(p29)**: 58 가운데 차이 0 이 50. switch 표 낱말만 다른 것이 5(`commoncap` 16, `finish_select` 8, `handle_unknown` 8, `hw_reset` 5, `onebyte_msg` 21; 표 낱말은 정규화가 가리지 않음. p18 처럼 자리가 맞으면 L1 이 텍스트 자리로 맞댐, 984.5). 남은 차이 3:
  - `handle_data_done`(223/225 낱말, 38): 원본은 `if (write) amt -= fifo` 에서 `orcc %i2,%g0,%o2` 로 사본을 만들고, `e_49 != 0` 길(556)에서 `spurious` 시험을 건너뛰어 사본 `%o2` 로 `write` 를 시험합니다(760). 원본에는 `write` 시험 명령이 둘(756 `%i2`, 760 `%o2`)입니다. 시험한 꼴: `int`/`short`/`u_char write`, `spurious = 0` 의 자리 둘, `if (spurious == 0) if (write)`. 모두 재현되지 않았습니다.
  - `reconnect`(306/307 낱말, 267): 레지스터 배정이 다릅니다(원본 `regs` `%l3`·`target` `%l4`·`c` `%o2`·셈 고리 사본 `%o1`; 후보는 서로 바뀜). 시험한 꼴: 선언 차례·`regs` 초기화 꼴 넷(p22 v2·v3, p23 v2·v3), `tsp` 없앰, `if ((c ^= id) == 0)`. 모두 바뀌지 않거나 나빠졌습니다.
  - `reset_recovery`(71/71 낱말, 14): 명령 하나의 자리입니다. 원본은 `or %g0,4,%l3`(루프의 `c_reason = 4` 상수)을 `bleu` 지연 칸에 두고, 후보는 `or %g0,%l0,%o0` 을 둡니다. 시험한 꼴: slot 초기화 셋, 조건 꼴 둘(`!(a || b)`, switch), 지역 변수 `reason`. 모두 재현되지 않았습니다.
- **984.9 의 멈춤 규칙과 어긋난 점(내 오류)**: 984.9 는 부류 밖의 차이에 984.2 의 묶음별 여섯 번 규칙을 그대로 적용한다고 적었습니다. G6 은 p19–p24 여섯 번 안에 "prefix 지지" 에 닿지 않았는데(`reconnect`, 그리고 앞 묶음 `handle_data_done`), 그때 여쭙지 않고 p29 까지 이어 갔습니다. 여기서 멈추고 여쭙니다.

### 984.11 RTL 진단 2 단계: 덤프 run d02(코딩 전 계획, 2026-12-06; D317; 07 불변, 실기는 컴파일만)
- **사실(이 세션, python)**: p29 의 `-c` 줄은 p18 줄과 `pNN` 만 다릅니다(`diff`). 깃발 `-O2`·`-g`·`-c`·`-imacros` 각 하나, `-Isrc/` 11, `-M` 없음. 바탕 d02 = p29: 스테이지 `m4p984-p29-stage`(목록 sha256 2ada0870…), 명령 파일 `m4p984-sparc-p29.cmd`(sha256 4d19627d…; `-c` 줄만은 줄바꿈 없이 99dcf723…), 객체 `P984p29__E__esp.o`(6228cc59…), 글 `scratch/p984/iter/p29/esp.c`(bc1ac6c4…, 스테이지 안의 글과 같음).
- **d02**: 984.6 의 d01 과 같은 꼴입니다. p29 의 `-c` 줄에 덤프 깃발 13 개를 `-g` 앞에 더하고 경로를 `@R/` 로 바꾼 한 줄 `RUNIN stage/d02 …`(`-M` 줄 없음), run `m4p984-d02`. 실행 `scratch/p984/run984d2.sh d02`(`run984d.sh` 사본; 받는 값 `d02`, 스테이지 `m4p984-p29-stage` 만 바꿈; gnfsd 는 실행 전 `pgrep` 으로 따로 확인).
- **같음 확인(덤프 읽기 전)**: 984.6 과 같습니다. d02 객체가 p29 객체와 머리·코드가 같고, 디버그 기호는 소스 경로 한 줄만 다름. 상태 `00 0`, stderr 0 B, 덤프 접미사 13 개, `out/` 파일 목록이 정확해야 하고, 어긋나면 읽지 않고 멈춥니다.
- **도구**: 새 `10_tools/reconstruction/m4_sparc_espd2.py` + `test_m4_sparc_espd2.py`. `m4_sparc_espd.py` 를 옮겨 적고, 바꾸는 것은 `BASES`(d02 = p29 의 sha256 넷과 경로, `nn` '29', 출력 `stage/P984p29__E__esp.o`), `FUNCS`, 명령 파일 머리 줄·실패 글의 계획 번호(984.11, D317), 문서 글, 그리고 `reg_lines()` 가 `.greg` 의 `;; N regs to allocate: …` 줄(배정 차례)도 남기게 하는 것입니다(984.11a 의 1). 시험 `test_m4_sparc_espd2.py` 는 d02 의 줄·부정 사례(`P984p29__E__esp.o`)·상수·배정 차례 줄 보존을 보고, 컴파일 전에 돌려 모두 OK 여야 합니다. `m4_sparc_espd.py`·`run984d.sh` 는 바꾸지 않습니다(`run984d2.sh` 는 case 줄과 머리 글만 다름).
- **읽을 함수와 질문**(`FUNCS` = `esp_handle_data_done`·`esp_reconnect`·`esp_reset_recovery`, 대조 `esp_handle_c_cmplt`):
  - `handle_data_done`: (1) `.rtl` 에서 `write`(char)의 두 시험(`if (write) amt -= fifo` 와 `spurious == 0 && write`)이 `write` 의사를 바로 쓰는지, 확장한 새 의사를 쓰는지; (2) 원본의 `orcc %i2,%g0,%o2`(시험하며 사본) 같은 꼴이 후보 패스 어디에도 없는지, 있다면 어느 패스에서 사라지는지; (3) `.jump`·`.cse` 에서 `e_49 != 0` 길의 표적과 그 앞 라벨(CSE 블록 경계).
  - `reconnect`: `.lreg`·`.greg` 의 줄에서 `regs`·`target`·`c`·셈 고리 사본에 해당하는 의사의 쓰임 수·걸친 명령 수와 배정 차례; 원본 배정(`%l3`·`%l4`·`%o2`·`%o1`)과 바뀌려면 무엇이 달라야 하는지.
  - `reset_recovery`: `.loop` 에서 상수 4(`c_reason = 4`)의 옮김 자리; `.sched`·`.sched2` 차례; `.dbr` 에서 `bleu` 지연 칸이 어느 줄(뒤따름/표적)에서 채워졌는지.
  - 대조 `handle_c_cmplt`(맞은 함수): `if ((perr = esp->e_stat & 0x20) != 0)` 의 사본 꼴(`and` → 시험 → `or %o0,%l4`)이 어느 패스에서 생기는지. `data_done` 의 사본과 같은 기제인지 보기 위한 것입니다.
  - 덤프에서 본 사실과 해석을 나눠 적습니다. 원본 컴파일의 RTL 은 없으므로, 덤프는 후보 쪽의 변환만 보여 주고, 원본과 어디서 갈라졌는지는 원본 기계어에서 되짚은 해석입니다. `reconnect` 의 "무엇이 달라야 하는지" 도 가설이고 다음 pNN 시험으로만 확인됩니다. 컴파일러 소스는 읽지 않습니다(D237).
- **기록**: `scratch/p984/equiv-d02.out`·`dumps-d02.out`, 결과는 984.12 에 적습니다. 마지막 기록 `09_validation/reconstruction/m4-sparc-espm-984-<날짜>.json` 에 d02 의 입력·도구 sha256, 지문 앞뒤, 같음 결과, 덤프 13 개의 sha256, 시험 결과, 984.11a 판정을 넣습니다. d02 는 되풀이 한도에 세지 않습니다. 덤프에서 나온 가설만 p30 부터(남은 11 번) 변형으로 시험합니다.
- **멈출 때**: 같음 관문이 실패하거나, 덤프에서 세 함수 모두 시험할 가설이 나오지 않으면 멈추고 여쭙니다.

### 984.11a 교차검토(codex, 984.11 코딩 전, 2026-12-06; gpt-6.1-sol, 읽기 전용) 판정
- **내 오류(먼저)**: (1) 984.11 초안은 `reconnect` 의 "배정 차례" 를 읽겠다고 했으나 `reg_lines()` 는 `.greg` 의 `;; N regs to allocate:` 줄을 버립니다. (2) "덤프는 후보 쪽에서 원본과 갈라지는 패스만 보여 줌" 은 과한 말입니다. (3) 새 시험을 언제 돌리는지와 마지막 기록의 이름·내용을 적지 않았습니다. 모두 984.11 을 고쳤습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. `reg_lines()` 가 `.greg` 의 `regs to allocate` 줄을 버림 | d01 `esp.c.greg` 17967–17969 줄 열람(`;; 20 regs to allocate: 113 79 …`), 같은 파일 `grep -c` 34; `D.reg_lines(';; 3 regs to allocate: 76 77 (2) 80')` → `[]` | ✅채택(새 도구에서 남김) |
| 2. 해시 넷 앞자리 | 이 세션 python `hashlib`(2ada0870·4d19627d·6228cc59·bc1ac6c4) | ✅사실 |
| 3. p29 줄은 p18 줄과 pNN 만 다름, 줄 sha 99dcf723 | 이 세션 `diff` 와 python | ✅사실 |
| 4. 스테이지 글 = p29 글 | 이 세션 python(`stage src same True`) | ✅사실 |
| 5. `BASES` 전체를 바꾸면 충분 | `m4_sparc_espd.py` 147–170 줄 열람(`BASES[d]`·`b['nn']` 만 씀) | ✅사실 |
| 6. `ESPM.stage_check('29')` 동작 | `m4_sparc_espm.py` 308–315 줄 열람, 이 세션 실행 → `True` | ✅사실 |
| 7. 기본 인수 함정 없음 | `m4_sparc_espd.py` 36 줄 `src_rel=REL`(REL 그대로), `base=None` → 실행 때 `BASES` | ✅사실 |
| 8. 남은 d01/p18 글은 설명뿐(2·37·136·235 줄 등) | `grep -n "d01\|p18\|984\.6\|'18'"` 출력 | ✅채택(글도 바꿈) |
| 9. 스크립트는 case 줄만 실제로 바꾸면 됨(나머지는 `$D`·`$ST`) | `run984d.sh` 3·9·15·22 줄 열람 | ✅채택(머리 글도 바꿈) |
| 10. 접미사 13 개에 `.cse2` 포함 | `m4_sparc_ckd.py` 26–27 줄 열람 | ✅사실 |
| 11. `reg_lines()` 는 쓰임 수·걸친 명령·배정을 잡음(배정 차례는 아님) | d01 `esp.c.lreg` 21651 줄(`Register 68 used 30 times across 197 insns; …`), `esp.c.greg` 17996 줄(`;; Register dispositions:`) | ✅사실 |
| 12. 질문은 덤프 경계에서 볼 수 있음, 패스 안 변환은 정확히 못 짚을 수 있음 | 판단형; 984.8 d01 선례 | ⚖️부분(984.11 의 해석 경계로 받음) |
| 13. reconnect 의 반사실은 가설 | 판단형 | ✅채택(984.11 에 적음) |
| 14. "원본과 갈라지는 패스" 표현 고칠 것 | 984.11 해당 줄 열람 | ✅채택 |
| 15. 네 함수가 글에 한 번씩(1331·1944·2136·1428 줄) | `sed -n` 로 네 줄 열람, `grep -c "^NAME("` 각 1 | ✅사실 |
| 16. 덤프마다 머리 하나 단정은 그대로 둠 | `m4_sparc_espd.py` 65–71 줄 `function_text` 열람 | ✅채택 |
| 17. 시험의 부정 사례 `P984p18__E__esp.o` 를 p29 로 | `test_m4_sparc_espd.py` 56 줄 열람 | ✅채택 |
| 18. 기존 시험은 통과하나 새 도구는 검증 안 함 | 이 세션 실행 → `OK` | ✅채택(새 시험을 컴파일 전에 돌림) |
| 19. 같음 관문 유지, `equiv` 의 성공은 JSON 의 `ok` 로 판단 | `m4_sparc_espd.py` 198–236 줄 열람 | ✅채택 |
| 20. 규칙 충돌 없음 | `AGENTS.md`, D317 행 열람 | ✅사실(codex 동의는 근거 아님) |
| 21. 마지막 기록의 이름·내용을 적을 것 | 984.11 기록 줄, 984.6 기록 줄(1357) 열람 | ✅채택 |

### 984.12 d02 결과와 p30 가설(2026-12-06; D317; 07 불변)
- **run(사실)**: 새 시험 `test_m4_sparc_espd2.py` 5/5 OK 뒤 `run984d2.sh d02`. 지문 앞뒤 같음(m3p981 과 같음, post == pre), 상태 `00 0`, `equiv d02` 의 `ok` true(머리·코드 같음, 디버그 기호는 경로 한 줄만 다름, stderr 0 B, 덤프 13, 다른 파일 0) → `scratch/p984/equiv-d02.out`, `dumps-d02.out`(36,377 줄). 아래 사실은 `scratch/p984/d02_read.py` → `d02-facts.out` 과 `odiff.py`·`sbs.py` 출력에서 옮겼습니다. d02 는 되풀이에 세지 않습니다(29/40 그대로).
- **덤프 일반(사실, 해석 아님)**: `.lreg` 의 "used N times" 는 `.flow` 의 출현 수를 (고리 표지 깊이 + 1) 로 가중한 값과 네 함수 281 의사 가운데 278 에서 같습니다(다른 3 은 `handle_c_cmplt` 의 68·78·81 로 `.flow` 와 `.lreg` 사이에 수가 바뀐 것; 984.12a 1 에서 `reg/s` 를 빠뜨린 파서를 고쳐 다시 셈). reconnect `.greg` 의 `regs to allocate` 차례(30)는 floor_log2(n)·n/길이 내림차순과 같습니다. 컴파일러 소스는 읽지 않았고, 이 맞춤은 덤프에서 얻은 경험적 관계입니다.
- **reconnect(사실)**: 의사 `regs` 69(13 회, 186 명령, 0.2097, `%l4`), `target` 72(15 회 = 출현 11 + 고리 안 4, 163, 0.2761, `%l3`), `lun` 73(`%l2`), `c` 80(`%o1`), `msg` 81(`%o4`), `count` 82(`%o1`), `i` 83(`%o2`), 첫 색인 부호 확장 132 와 셈 고리 부호 확장 141(둘 다 `%o2`). 원본은 `regs` `%l3`·`target` `%l4`, `c`·`msg`·`count` 모두 `%o2`, 132 `%o3`, 141 `%o1`. 원본에만 있는 사본 둘: 184 `or %g0,%o0,%o2`(읽은 값 `%o0` 을 `e_84[0]` 에 쓰고 `msg` 로 옮김), 356 `or %g0,%o3,%o1`(132 → 141). 후보에만 있는 것: 68 `be,a` + 지연 칸 `or %g0,%l0,%o0`(원본은 `be` + `xor %o2,%o0,%o2`). 이로써 306 대 307 낱말이 맞습니다(+2 −1). 위치 수는 모두 함수 첫머리부터의 바이트 오프셋입니다. 후보 RTL 에도 132 → 141 사본이 `.cse2`·`.combine` 삽입 862 로 있고, 같은 굳은 레지스터를 받아 기계어에서 사라집니다.
- **reconnect(해석)**: 원본의 `c`·`msg`·`count` 가 한 변수였다면 `%o2` 를 받을 것이라는 예측입니다(지금 80·81·82 의 충돌 목록에는 굳은 9 가 없어 덤프만으로 서지 않음; `i`(83)는 9 와 부딪힘). 그렇게 되면 132 는 그 변수와 겹쳐 `%o3` 으로, 141 은 `%o1` 로 가서 이미 있는 사본 862 가 기계어로 남을 수 있습니다. 원본 레지스터에 후보의 의사 번호를 붙이는 것도 해석입니다. 184 의 사본은 `e_84[0]` 에 먼저 쓰고 변수로 옮기는 글 차례(`v = esp->e_84[0] = regs->r_fifo`)로 읽힙니다. `regs`/`target` 뒤바뀜: 길이를 그대로 두면 `target` 의 가중 출현 ≤ 11 이거나 `regs` ≥ 16 일 때 차례가 바뀝니다(python). 길이·충돌·선호도 바뀔 수 있으므로 이것이 필요조건은 아닙니다. 같은 기계어를 내면서 그렇게 되는 글 꼴은 덤프에서 찾지 못했습니다. 고리 표지를 없애면 `.loop` 의 94 → 869 옮김도 없어져 고리 모양이 바뀔 것이라는 것은 반사실 예측입니다.
- **reset_recovery(사실)**: 상수 4 는 `.loop` 에서 고리 앞(196)으로 옮겨지는데 그 자리가 `esp_internal_reset(esp, 16)` 호출 72 뒤입니다. `.sched2` 에서 196 은 72 에 `REG_DEP_ANTI` 로 묶입니다. 원본은 64 `bleu ->104` 의 지연 칸에 `or %g0,4,%l3` 를 둡니다. p24 v4(함수 첫머리 `register u_char reason = 4`)는 바이트 오프셋 12 에 `or %g0,4,%l4` 를 놓고 `npoll` 과 배정이 뒤바뀌었습니다.
- **reset_recovery(해석)**: 원본의 4 는 지연 칸 채우기 전에 분기 바로 앞 블록(bcopy 호출 뒤)이나 표적 줄 첫머리(`internal_reset(16)` 앞)에 있었다는 가설입니다(원본의 패스 기록은 없음). `REG_DEP_ANTI 72` 는 관찰한 차례 제약일 뿐 `%l3` 자료 의존을 뜻하지 않습니다. 따라서 한 번 대입하는 변수를 그 자리에서 4 로 두는 글이 후보입니다.
- **data_done(사실)**: 후보 `.cse` 는 두 시험의 확장값을 따로(159, 206) 두고, `.combine` 에서 두 시험은 각각 부호 확장 없는 비교 하나(313, 469)로 줄어듭니다. 원본은 496 `orcc %i2,%g0,%o2`(첫 시험이면서 사본) 뒤, `e_49 != 0` 길(556 `bne ->760`)이 760 `subcc %o2,0,%g0` 로 가서 `spurious` 시험 없이 `write` 만 봅니다. 가짜 블록 뒤 길은 752 `ba ->764` + 756 `subcc %i2,0,%g0` 로 같은 꼬리(764 `be ->780` … 772 `or %g0,1,%l7`)에 합류합니다. p26 v2(556 `bne ->736`)·v3(552 `bne ->732`)(`spurious = 0` 두 자리)에서도 이 분기는 `spurious` 재시험으로 갔습니다. v2 는 `e_94[target] == 0` 길에서 `spurious` 가 초기화되지 않는 글이었고 D1 에는 옮기지 않습니다.
- **data_done(해석)**: `e_49 != 0` 쪽에 따로 `write` 시험이 있는 글(`if (esp->e_49 == 0) { …; if (spurious == 0 && write) flush = 1; } else if (write) flush = 1;`)이면, 그 블록은 선행이 하나라 CSE 가 첫 시험의 확장값(`%o2`)을 다시 쓰고 두 `flush = 1` 꼬리가 교차 점프로 합쳐질 것이라는 가설입니다. D1 은 기존 `spurious = 0` 초기화를 그대로 둡니다.
- **p30 변형(되풀이 30/40, 한 run; p29 주 글 그대로 + 변형만)**: `D1` = data_done 위 해석의 글. `R1` = `msg = esp->e_84[0] = regs->r_fifo;` 만. `R2` = R1 + `msg` 를 `c` 로 합침. `R3` = R2 + `count` 도 `c`. `R4` = R3 + `i` 도 `c`. `R5` = R1 + `count` 만 `c`. `S1` = `register u_char reason;` 을 두고 bcopy 뒤·`if` 앞에 `reason = 4;`, 고리 안 `sp->c_reason = reason;`. `S2` = 같은 변수를 `if` 블록 밖, `esp_internal_reset(esp, 16);` 바로 앞에서 4 로. `S3` = S2 를 `int reason` 으로. 판정은 지금처럼 `variants.py`(정규화 비교) 뒤 맞은 꼴만 다음 주 글에 넣고, 형식 판정은 변형 없는 run 으로 합니다.
- **멈출 때**: p30 에서 세 함수 모두 줄지 않으면 p31 전에 멈추고 여쭙니다. `regs`/`target` 은 p30 에서 다른 변형이 우연히 바꾸지 않으면, 덤프로 근거를 세운 가설이 없는 채로 남는 차이로 적는 것을 제안합니다.

### 984.12a 교차검토(codex, p30 코딩 전, 2026-12-07; gpt-6.1-sol, 읽기 전용) 판정
- **내 오류(먼저)**: (1) `d02_read.py` 가 `reg/s` 를 빠뜨려 "273/281" 이라 적었습니다. 고친 뒤 278/281 입니다. (2) p26 v3 의 분기 위치를 v2 와 같은 556 이라 적었습니다. 실제는 552 `bne ->732` 입니다. (3) `sbs.py` 의 바이트 오프셋 12 를 "12 낱말" 이라 적었습니다. (4) 해석·예측(`%o2` 를 받음, 필요조건, 고리 표지 반사실, 원본 패스 위치)을 사실처럼 적었습니다. 모두 984.12 를 고쳤습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1–2. 파서가 `reg/s` 를 빠뜨림, 고치면 278/281 | `esp.c.flow` 34925 줄 `(insn 868 … (set (reg/s:SI 114)` 열람; `d02_read.py` 34 줄 정규식을 `reg(?:/[A-Za-z]+)*:` 로 고쳐 다시 실행 → 95/95·124/124·26/26·33/36, python 합 278 | ✅채택 |
| 3. 남은 3 은 c_cmplt 68·78·81 의 패스 사이 변화 | 고친 `d02-facts.out` 4 줄(`(68, [28, 28], 26), (78, [5, 5], 6), (81, [9, 9], 8)`) | ✅사실 |
| 4. p26 v3 은 552 `bne ->732` | `sbs.py … _esp_handle_data_done_v3 548 560` → `552 … bne ->732`, `556 … st %o0,[%l1+152]`; 728–740 → `732 sll %l4,24,%o0` | ✅채택 |
| 5. 12 는 바이트 오프셋 | `sbs.py` 의 `range(lo, hi, 4)` 와 `%4d` 출력(이 세션 열람) | ✅채택 |
| 6–7. reconnect 의사·배정·차례 맞춤 | 고친 `d02-facts.out` 5–15 줄 | ✅사실 |
| 8. 경계 11·16, 306+2−1=307 | 이 세션 python(`39/186, 45/163, 3*11/163, 4*16/186` → 0.2097·0.2761·0.2025·0.3441) | ✅사실 |
| 9. "≤ 11 또는 ≥ 16 이어야" 는 과함 | 판단형; 길이·충돌이 글에 따라 바뀜 | ✅채택(문구 고침) |
| 10. reconnect 차이와 낱말 셈 | 이 세션 `odiff.py … _esp_reconnect 3` 출력 | ✅사실 |
| 11. 원본의 132/141 대응은 해석 | 판단형 | ✅채택 |
| 12. 80·81·82 충돌에 굳은 9 없음, 83 은 있음 | 이 세션 greg 충돌 출력(`80 conflicts: … 0 8 14`, `83 conflicts: … 0 8 9`) | ✅채택(예측으로 고침) |
| 13. 132 → 141 사본이 `.cse2`·`.combine` 862 로 있음 | `esp.c.cse2` 26118 줄, `esp.c.combine` 26561 줄 `(insn 862 861 243 (set (reg:SI 141)` 열람 | ✅채택 |
| 14. 쓰기 먼저·사본 꼴은 R1 만의 꼴이 아님 | 판단형 | ⚖️부분(R1 은 시험할 한 꼴로 둠) |
| 15. 94 → 869 는 사실, 고리 표지 없앨 때는 반사실 | 이 세션 `.loop` 출력(869 `zero_extend … 80` 이 LOOP_BEG 67 앞) | ✅채택 |
| 16. 196 이 호출 72 뒤·고리 앞, sched2 `%l3`·`REG_DEP_ANTI 72` | `d02-facts.out` reset_recovery 줄 | ✅사실 |
| 17. `REG_DEP_ANTI` 는 `%l3` 자료 의존이 아님 | `esp.c.sched2` 45609·45619 줄(호출 72 의 쓰임은 `%o0`·`%o1`) | ✅채택 |
| 18. 원본 64 `bleu ->104`, 68 `or %g0,4,%l3` | 이 세션 `sbs.py … _esp_reset_recovery` | ✅사실 |
| 19. 원본 패스 위치는 가설 | 판단형 | ✅채택 |
| 20. "각 시험이 비교 하나" | `d02-facts.out` data_done combine 줄(313, 469 따로) | ✅채택 |
| 21. data_done 원본 위치·분기 | 이 세션 `sbs.py … _esp_handle_data_done 480 900` | ✅사실 |
| 22. D1 은 가설, 제 덤프로 확인해야 | 판단형 | ✅채택(시험은 정규화 비교로 판정) |
| 23–24. D1 은 기존 초기화를 두면 같음, p26 v2 는 초기화 안 된 길 | `gen_p26.py` 38 줄, p29 1341·1392·1410 줄; 이 세션 쓰임 줄 출력 | ✅채택 |
| 25–29. R1–R5 같은 동작 | 이 세션 `c`·`msg`·`count`·`i` 쓰임 줄(1961–1973·1977–1982·1993–2006·2055–2056, `bad:` 에서 안 씀) | ✅사실 |
| 30–32. S1–S3 같은 동작(S2 는 `if` 밖) | p29 2147–2159 줄 열람 | ✅채택(S2 문구 고침) |
| 33. 새 확장 없음 | `GCC27_COMPATIBILITY.md` 기준; 변형은 대입·선언만 | ✅사실 |
| 34. 시험이 컴파일 전에 돈 것은 equiv 기록이 증명하지 않음 | 시험 실행(5 OK)과 run 은 이 세션 명령 출력이 근거 | ⚖️부분(근거를 세션 출력으로 명시) |

### 984.13 p30 결과(되풀이 30/40, 2026-12-07)와 p31 계획
- **run(사실)**: `gen_p30.py`(p29 주 글 그대로 + 변형 9) → `m4p984-sparc-p30`, 상태 `00 0`·`01 0`, 지문 앞뒤 같음, `01.err` 0 B. 정규화 비교 `scratch/p984/_var-p30.out`.
  - `S1`(reset_recovery v1: `register u_char reason;`, bcopy 뒤 `reason = 4;`): 71 낱말, **차이 0**(`odiff` 71 낱말 같음). `S2`·`S3`(internal_reset(16) 앞): 차이 10.
  - `D1`(data_done v1, `} else if (write) flush = 1;`): **225 낱말(원본과 같음)**, 496 `orcc`·556 `bne ->760`·744–780 이 맞고 남은 차이는 끝머리 한 구역(정규화 차이 9 낱말): 원본 852 `bne ->888`(`spurious` 쪽을 끝 888 `or %g0,-1,%i0` 로) + 880 `ba ->892`/884 `or %g0,2,%i0`, 후보는 852 `be ->868` + `ba ->892`/`or %g0,-1,%i0` 을 앞에 둠. 이 끝머리 차이는 p29 에도 있던 것입니다.
  - `R1`·`R5`: 307 낱말, 차이 93. `R2`: 306, 253. `R3`(`c`·`msg`·`count` 합침)·`R4`(+`i`): **307 낱말, 차이 27, 모두 `%l3`↔`%l4`(`regs`/`target`)**. 184·356 의 사본과 68/72 의 `be` + 지연 칸 `xor` 는 맞았습니다(984.12 예측과 맞음; 60 의 `ldub` 은 `%l3`/`%l4` 만 다름).
- **해석**: 끝머리는 `if (spurious == 0) { if ((stat & 7) == 0 || (stat & 7) == 1) esp->e_65 = 9; return (2); } return (-1);` 꼴로 읽힙니다(같은 동작). `R3` 과 `R4` 는 정규화 낱말이 같고 날 낱말 차이 14 는 모두 재배치 필드(`call` 변위·`%lo` 값)이므로, 바꾸는 것이 적은 `R3` 을 고릅니다. `regs`/`target` 은 덤프에서 세운 가설이 없어 시험하지 않습니다.
- **p31(되풀이 31/40)**: 주 글 = p29 + `D1` + `R3` + `S1`. 변형 `D2` = 주 글 data_done 에 위 끝머리 꼴. 판정은 정규화 비교. **p32**: `D2` 가 맞으면 주 글에 넣어 변형 없는 형식 run. 남는 것이 `regs`/`target` 뿐이면 p32 뒤 멈추고 여쭙니다(그 경우도 형식 판정은 not supported). `D2` 가 맞지 않거나 p32 형식 판정에서 다른 차이가 나오면 그 자리에서 멈추고 여쭙니다. 변형 본문은 원래 함수 자리에 함수-지역 정적 자료(`rparerr`·`spurmsg`)와 함께 옮기고, 자료·재배치는 p32 의 변형 없는 run 으로 다시 판정합니다.

### 984.13a 교차검토(codex, p31 코딩 전, 2026-12-07; gpt-6.1-sol, 읽기 전용) 판정
- **내 오류(먼저)**: "`R3` 과 `R4` 는 같은 기계어" 는 정규화 비교에서만 맞습니다(날 낱말 14 차이). "끝머리 하나" 는 구역이고 낱말로는 9 입니다. "60–76 이 맞음" 은 60 의 레지스터 차이를 빠뜨렸습니다. p31/p32 실패 갈래의 멈춤을 적지 않았습니다. 모두 984.13 을 고쳤습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1–2. R3/R4 정규화 같음, 날 14 차이, 27 차이 모두 `%l3`↔`%l4` | 이 세션 python 비교(차이 오프셋 444…1212 14 곳), 그 낱말 나란히 출력(`call`·`or %o2,520`↔`712` 등 재배치 필드만); `odiff … _esp_reconnect_v3 2` 출력(모든 `r` 줄이 `%l3`/`%l4`) | ✅채택 |
| 3–4. S1 차이 0, S2·S3 10 | 이 세션 `odiff … _esp_reset_recovery_v1 0`(`= 71 words`), `_var-p30.out` | ✅사실 |
| 5–6. D1 225, 끝머리 9 낱말, 852–888 꼴 | 이 세션 `sbs … _esp_handle_data_done_v1 840 900` | ✅채택(문구) |
| 7. D1 496·556·744–780 맞음 | 이 세션 `odiff … _esp_handle_data_done_v1 0`(852 앞 `r`/`i`/`d` 없음) | ✅사실 |
| 8. D1 은 p29 끝머리 글 그대로 | p29 1420–1424 줄 열람(`if (spurious)` `return (-1);`) | ✅사실 |
| 9–10. R1·R5 307/93, R2 306/253 | `_var-p30.out` | ✅사실 |
| 11–12. 사본·지연 칸 맞음, 60 은 레지스터 차이 | `odiff … _esp_reconnect_v3` 의 `r 60 ldub [%l3+8],%o2 | ldub [%l4+8],%o2` | ✅채택 |
| 13–14. p31 본문 선택이 맞음, R3 은 차례 바꿈도 포함 | `gen_p30.py` 의 `E84` → `c = esp->e_84[0] = regs->r_fifo` | ✅사실 |
| 15–16. D1·D2 같은 동작 | p29 1416–1424 줄, 984.12a 23 | ✅사실 |
| 17. D2 의 기계어는 가설 | 판단형 | ✅채택 |
| 18–19. 본문은 제자리에 정적 자료와 함께, 자료는 다시 판정 | `gen_p30.py`(함수 전체 복제) | ✅채택(984.13 에 적음) |
| 20–21. 상태·stderr·지문 | 이 세션 run 출력(`00 0 01 0`, `post == pre`), `01.err` 0 B | ✅사실 |
| 22. p30 멈춤 조건 안 걸림(38→9, 267→27, 14→0) | `_var-p30.out` 과 p29 줄 | ✅사실 |
| 23. 실패 갈래 멈춤 규칙 없음 | 984.13 p31 줄 열람 | ✅채택 |
| 24. `regs`/`target` 이 남으면 not supported | `m4_sparc_espm.py` judge(984.10 기준과 같음) | ✅채택 |

### 984.14 p31·p32 결과(되풀이 32/40, 2026-12-07)
- **p31(사실)**: `gen_p31.py` 주 글 = p29 + D1 + R3 + S1(p29 대비 차이 줄 27, 셋의 변경뿐), 변형 `D2`. run `m4p984-sparc-p31` 상태 `00 0`·`01 0`, 지문 앞뒤 같음, `01.err` 0 B. 정규화 비교(`_var-p31.out`): data_done 225/9(끝머리), **`_v2` 0**, reconnect 307/27, reset_recovery 71/0.
- **p32(사실, 형식 판정)**: `gen_p32.py` = p31 주 글 + D2, 변형 없음(2,636 줄, sha256 6c05fd42…). run `m4p984-sparc-p32` 상태 `00 0`·`01 0`, 지문 같음. `m4_sparc_espm.py compare 32` → `scratch/p984/cmp-p32-1.json`: 텍스트 18,704 B(원본 크기와 같음, 자리 0xf00b374c), `__data` 4,022 B 바이트 차이 0·재배치 47 차이 0, 관문 모두 true, 함수 58 가운데 **MATCH 57**, 남은 하나 `_esp_reconnect`(텍스트 바이트 차이 44, 참조 차이 0). `odiff` 27 행이 모두 `%l3`↔`%l4` 맞바꿈으로 설명되고(설명 안 되는 행 0, 삽입·삭제 0; `_odiff-p32-reconnect.out`), 판정은 **not supported**(L1 NOT_MATCH: `__text`). 텍스트의 같은 바이트 18,660/18,704(99.765 %, python).
- **남은 차이**: reconnect 의 `regs`/`target` 레지스터 배정(984.12·984.12a). 덤프로 세운 가설은 없습니다. 984.13 멈춤 규칙에 따라 여기서 멈추고 여쭙니다. 07 불변, 커밋 없음.

### 984.15 RTL 진단 3 단계: 덤프 run d03(코딩 전 계획, 2026-12-07; D318; 07 불변, 실기는 컴파일만)
- **사실(이 세션, python)**: p32 의 `-c` 줄은 p29 줄과 `pNN` 만 다릅니다(`diff`). 바탕 d03 = p32: 스테이지 `m4p984-p32-stage`(목록 sha256 11a409f0…), 명령 파일 `m4p984-sparc-p32.cmd`(89224398…), 객체 `P984p32__E__esp.o`(08480de4…), 글 `scratch/p984/iter/p32/esp.c`(6c05fd42…, 스테이지 안의 글과 같음).
- **d03**: 984.11 의 d02 와 같은 꼴입니다(p32 `-c` 줄 + 덤프 깃발 13, `RUNIN stage/d03`, run `m4p984-d03`). 도구는 새 `m4_sparc_espd3.py` + `test_m4_sparc_espd3.py`(`m4_sparc_espd2.py` 를 옮겨 적고 `BASES`(d03 = p32 의 sha256 넷·경로, `nn` '32', 출력 `stage/P984p32__E__esp.o`), `FUNCS`, 계획 번호(984.15, D318)·문서 글, 그리고 `ok` 에 `run.json` 이 있는지를 더함(984.15a 29)). 시험은 모듈 이름·`d03`·`stage/d03`·`P984p32__E__esp.o`(부정 사례)·`FUNCS` 단정을 바꿉니다, 실행 `scratch/p984/run984d3.sh d03`(`run984d2.sh` 의 case 줄과 머리 글만 바꿈). 새 시험은 컴파일 전에 돌려 모두 OK 여야 하고, gnfsd 는 실행 전에 `pgrep` 으로 따로 확인합니다. 이전 도구·스크립트는 바꾸지 않습니다.
- **같음 확인**: 984.11 과 같습니다(머리·코드 같음, 디버그 기호는 경로 한 줄만, 상태 `00 0`, stderr 0 B, 덤프 13, 다른 파일 0; `equiv` JSON 의 `ok` 로 판단). 어긋나면 읽지 않고 멈춥니다.
- **읽을 함수와 질문**(`FUNCS` = `esp_reconnect`, 대조 `esp_handle_data_done`·`esp_reset_recovery`): reconnect 의 `.lreg`·`.greg` 에서 `regs`·`target` 의사의 가중 쓰임 수·길이·우선값·배정 차례·충돌, R3 로 합친 변수의 배정, 그리고 길이가 패스 사이에 바뀌는 것: `.flow` 가 직접 적는 "used N times across L insns"(d02: 69 = 225, 72 = 187)와 `.lreg` 의 값(186, 163)을 견주고, sched1 의 몫은 같은 UID 의 `.combine` 대 `.sched` 차례로 봅니다(`.combine` 이 사이에 있어 두 값의 차이가 sched1 만의 몫은 아님). 굳은 레지스터 충돌(d02 에서 69·72 같음: 0 2 8–15), 선호 줄, 간접 충돌(d02: 188 은 72 와만 부딪히고 굳은 20)을 d02 와 견줍니다. d03 의 의사 번호는 정의에서 다시 대응시킵니다(R3 로 변수가 합쳐짐). `.flow`·`.sched` 는 요약 도구가 주석 줄을 버리므로 원본 덤프 파일을 직접 읽습니다. 배정 차례(`.greg` 의 차례)와 우선값(경험적 맞춤)을 구별해 적습니다. 984.12 의 예측대로 두 의사의 수와 길이가 d02 와 같으면, 그렇게 기록하고 다른 경로(충돌·선호·굳은 레지스터 차례)를 덤프에서 찾습니다. 사실과 해석을 나눠 적고, 컴파일러 소스는 읽지 않습니다(D237).
- **기록**: `scratch/p984/equiv-d03.out`·`dumps-d03.out`, 결과는 984.16 에 적습니다. 마지막 기록 `09_validation/reconstruction/m4-sparc-espm-984-<날짜>.json` 에 d03 의 입력·도구 sha256, 지문 앞뒤, 같음 결과, 덤프 sha256, 시험 결과, 교차검토 판정을 넣습니다. d03 은 되풀이에 세지 않습니다(32/40).
- **멈출 때**: 같음 관문이 실패하거나, 덤프에서 `regs`/`target` 에 대해 시험할 가설이 나오지 않으면 멈추고 여쭙니다(그때는 남은 차이로 기록하는 것을 제안).

### 984.15a 교차검토(codex, 984.15 코딩 전, 2026-12-07; gpt-6.1-sol, 읽기 전용) 판정
- **내 오류(먼저)**: 984.15 초안은 길이 비교를 "`.flow` 에서 센 수명" 으로 적었으나 `.flow` 가 길이를 직접 적고, `.flow`→`.lreg` 차이는 sched1 만의 몫이 아닙니다. 시험의 바꿀 곳, gnfsd 확인, 기록 이름도 빠졌습니다. 984.15 를 고쳤습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 2–5. 줄 같음, 해시 넷, 스테이지 글 같음, `stage_check('32')` | 이 세션 python(해시 11a409f0·89224398·08480de4·6c05fd42, `stage src same True`), `diff` → same-modulo-NN, `stage_check('32')` → True | ✅사실 |
| 6. 세 함수 각 한 번 | 이 세션 `grep -c "^NAME("` 각 1 | ✅사실 |
| 7–9. 바꿀 곳은 `BASES`(전체 해시)·`FUNCS`·글 | `grep -n "d02\|p29\|984\.11\|D317\|'29'" m4_sparc_espd2.py` 출력(2·3·4·9·18·36·37·121·135·167·234 줄) | ✅채택 |
| 10–11. 시험의 바꿀 곳, 부정 사례 함정 | `grep -n … test_m4_sparc_espd2.py` 출력(7·39·40·41·43·46·54·56·58·70 줄) | ✅채택 |
| 12. 스크립트는 2·3 줄만 | `grep -n … run984d2.sh` 출력(2·3 줄) | ✅사실 |
| 13. `@R/src/src/…` 는 의도 | `m4_sparc_espd2.py` 의 `REL` 과 `-c` 처리(984.6 부터 같음) | ✅사실 |
| 14–15. d02 시험·같음 통과 | 이 세션 d02 실행 때 출력(5 OK, `ok` True) | ✅사실 |
| 16. 패스 차례에 `.combine` 이 `.flow` 와 `.sched` 사이 | `m4_sparc_ckd.py` 27 줄(이 세션 열람) | ✅사실 |
| 17. `.flow` 가 길이를 적음(69 = 225, 72 = 187) | `esp.c.flow` 33898·33904 줄 열람 | ✅채택 |
| 18–19. 차이는 sched1 만이 아님, UID 차례로 볼 것 | 판단형 + 16 | ✅채택 |
| 20. 첫·끝 출현 사이 길이는 배정기의 길이가 아님 | 판단형 | ✅채택(직접 세지 않음) |
| 21. 요약 도구는 주석 줄을 버림 | `esp.c.sched` 40249–40253 줄(`;; insn[  10]: priority = …`) 열람 | ✅채택(원본 파일을 읽음) |
| 22. 차례와 우선값을 구별 | 판단형 | ✅채택 |
| 23. 69·72 굳은 충돌 같음 | `esp.c.greg` 27990·27993 줄 열람(둘 다 `0 2 8 9 10 11 12 13 14 15`) | ✅사실 |
| 24. 69·72 선호 줄 없음(없다는 증명은 아님) | 같은 줄 앞뒤(27990 다음이 70 의 충돌) | ⚖️부분(기록만) |
| 25. 188 은 72 와만 부딪히고 굳은 20 | `esp.c.greg` 28017 줄(`188 conflicts: 68 70 71 72 73 74 181 187 188 …`), 28041 줄 `188 in 20` | ✅채택 |
| 26. 차례와 배정은 맞으나 찾는 차례 일반화는 가설 | 판단형 | ✅채택 |
| 27. d03 의사는 정의에서 다시 대응 | p32 1954 줄 선언이 바뀜 | ✅채택 |
| 28. `ok` 로 판단 | `m4_sparc_espd2.py` 234 줄 | ✅사실 |
| 29. `run.json` 있음을 요구하지 않음 | `m4_sparc_espd2.py` 195–201 줄 열람 | ✅채택(새 도구에서 요구) |
| 30. gnfsd 확인 | `run984d2.sh` 에 없음; 실행 전 `pgrep -c gnfsd` 를 따로 함 | ✅채택 |
| 31. 기록 이름 | 984.15 줄 | ✅채택 |
| 32. D318 과 맞음 | `DECISIONS.md` 322 줄 | ✅사실(codex 동의는 근거 아님) |

### 984.16 d03 결과(2026-12-07; D318; 되풀이 32/40 그대로, 07 불변)
- **run(사실)**: `test_m4_sparc_espd3.py` 5/5 OK, `pgrep -c gnfsd` 1, LOCK 없음 뒤 `run984d3.sh d03`. 지문 앞뒤 같음, 상태 `00 0`, `equiv d03` 의 `ok` true(머리·코드 같음, 디버그 기호 경로 한 줄만, stderr 0 B, 덤프 13, 다른 파일 0, `run.json` 있음) → `scratch/p984/equiv-d03.out`, `dumps-d03.out`(30,828 줄). 수치는 `scratch/p984/d03_read.py` → `d03-facts.out`.
- **reconnect(사실)**: d03 에서도 `regs` 69·`target` 72(정의에서 다시 대응). `.flow` 69 = 13 회/226 명령, 72 = 15/188; `.lreg` 69 = 13/187(0.2086), 72 = 15/164(0.2744); `.greg` 차례 28 개에서 72 가 19 번째, 69 가 23 번째, 굳은 19·20; 차례 맞춤 성립. 굳은 레지스터 충돌은 69·72 모두 `0 2 8–15`, 선호 줄 없음. 굳은 16–18 은 68·70·73, 20 은 69 와 72 하고만 부딪히는 186 이 함께 받음. d02 와 견주어 69·72 의 쓰임 수는 같고 길이는 1 씩 늚(R3 의 사본 때문으로 보임).
- **해석**: 길이를 그대로 두면 `target` 이 먼저 배정되지 않으려면 `.lreg` 길이 비 72/69 가 1.1538 을 넘어야 하는데 지금 0.8770 입니다(python). 69 만 살아 있는 구간(첫 블록에서 고리 앞까지, 고리 밖 꼬리)과 72 만 살아 있는 구간(proxy 길의 `regs->r_cmd = 0x12` 뒤)은 원본 기계어에서도 같은 자리에 있어, 같은 기계어를 내면서 이 비를 바꾸는 글 꼴을 덤프에서 찾지 못했습니다. 쓰임 수(고리 깊이 가중)도 원본 기계어가 고정합니다. 984.15 멈춤 규칙에 따라 멈추고 여쭙니다. 제안은 남은 차이로 기록하고 §984 를 닫는 것입니다.

### 984.17 닫음(2026-12-07; D319; 07 불변, 커밋 없음)
- **기록**: `09_validation/reconstruction/m4-sparc-espm-984-20261207.json`(sha256 6e49959d…; `scratch/p984/record984.py` 가 run 출력·비교 기록·같음 기록·시험에서 계산): run 35(상태 모두 0), 지문 쌍 모두 plan 981 과 같음, p32 형식 판정(not supported, MATCH 57/58, 텍스트 같은 바이트 99.765 %, `__data` 차이 0), 알려진 남은 차이(`_esp_reconnect` `%l3`↔`%l4`, 27 행, 설명 안 되는 행 0), d01·d02·d03 요약(도구·시험·스크립트·명령 sha256, 같음 `ok`, 덤프 13 개 sha256), 받아들인 글 꼴 넷(D1·R3·S1·D2), 교차검토 절.
- **검증**: `scratch/p984/verify984.py`(프로젝트 도구를 쓰지 않음; Mach-O 읽기는 verify983 의 것을 그대로 옮김) **30/30** → `scratch/p984/_verify984.out`. 텍스트는 재배치 필드를 가리고 텍스트 안 32 비트 낱말 58 개(switch 표)는 원본 값으로 풀어 비교: 다른 낱말 27 개가 모두 `_esp_reconnect` 안에 있고 `%l3`/`%l4` 를 맞바꾸면 같아짐, 다른 바이트 44. 첫 실행은 25/29 였고 원인은 내 검증기 오류 둘(switch 표 낱말을 명령 꼴로 가림, 바뀐 줄 수를 계산 없이 37 로 둠; 계산하면 27 + 5 + 6 = 38)로, 고친 판을 남기고 첫 판은 `verify984.v1.py` 로 보존했습니다. D246 에 따라 verify983 본문을 다시 돌려 21/23(실패 둘은 예측대로: D313 이 마지막 행이 아님, 새 도구·기록 파일) → `scratch/p984/_verify983-rerun.out`.
- **다음**: p32 글(`scratch/p984/iter/p32/esp.c`)의 07 반영 여부는 사용자 결정입니다(not supported 인 채 반영하려면 D-행 필요). §983·§984, D312–D319, 새 도구(`m4_sparc_espm.py`·`espd`·`espd2`·`espd3` 와 시험)는 커밋되지 않았습니다.

## 985. M4-SPARC-55 — D320: 남은 M4 다시 셈(`scsi_control` 묶음 제외; 코딩 전 계획, 2026-12-07; 읽기 전용, 07 불변, 실기 run 없음; §962 꼴)

### 985.1 사실(python; `scratch/p985/explore1.py` → `_explore1.out`, `explore2.py` → `_explore2.out`)
- **§962 기록**(`m4-sparc-m4cscope2-962-20261204.json`): 남은 `M4_C` 102 행·항목 711·155,480 B·이름 없음 93. 항목마다 `owner`·`bytes`·`names`·꼴·부름·`data_sccs`·`callers_exact` 가 있습니다(§944 의 단서를 옮긴 것).
- **§962 뒤 받아들임 기록 여덟**(§964 `ks`·§966 `ic`·§968 `ed`·§972 `zc`·§974 `za`·§977 `sc`·§979 `scc`·§981 `rs`)의 `summary.m4_ledger`: 이름 83(= 434 − 351; §974 21·§964 15·§966 14·§981 12·§972 9·§977 5·§979 4·§968 3), 이름 없는 항목 여섯(주소·크기: 0xf0099fc8 48, 0xf009921c 96, 0xf00b8244 528, 0xf00b8d20 168, 0xf00b8e1c 104, 0xf00b8e84 56). 이름 83 은 모두 §962 남은 항목 하나씩의 이름이고 일부만 받아들인 항목은 없으며, 이름 없는 여섯은 §962 의 이름 없는 항목 시작·크기와 같습니다(첫 셈).
- **남은 것**(첫 셈): 항목 622·139,304 B·이름 없음 87, 행 88. §983.2 의 "139,304 B" 와 같습니다.
  - `scsi_control` 묶음 [0xf00b374c, 0xf00b94bc) 안: 항목 71·20,132 B(이름 없음 0) = ESP 58·18,704 B(§984, 57/58 맞음, D319 로 닫음) + S 13·1,428 B(§982, 13 가운데 11 맞음, D311 로 멈춤). D320 에 따라 이번 셈의 후보에서 뺍니다.
  - 그 밖: 항목 551·119,172 B·이름 없음 87·행 87. 남은 항목끼리 끝 = 다음 시작으로 이어지는 덩어리는 20 개입니다. 가장 큰 것은 [0xf009a0b0, 0xf00a6f40) 52,880 B(196 항목), [0xf00aaf0c, 0xf00b1870) 26,980 B(151 항목)이고, 작은 쪽에는 sparc-354(`_cninit` 등 9 항목 1,916 B, 이름 없음 0), sparc-345(`_sendsig` 등 2 항목 1,156 B), sparc-362 남은 8 항목 396 B, 한 항목짜리 일곱이 있습니다.
- **SCCS 구간**: §962 의 13 구간 가운데 남은 항목이 참조하는 구간은 대부분 넓게 흩어져 있습니다(예: `mb_machdep.c` 구간 텍스트 범위 133,592 B, `fbutil.c` 구간 130,056 B). 이어지고 다른 항목이 같은 구간을 참조하지 않는 SCCS 묶음 후보는 §962 의 넷(`kern_softint`·`in_cksum`·`scsi_transport`·`scsi_control`)이 모두 다루어졌으므로, 이번에는 이어진 덩어리와 행을 단위 후보로 봅니다.
- **앞 검증기 기준점**(D246): verify984 본문. 이 절은 DECISIONS 에 D320 을 더했으므로 "D319 가 마지막 행" 검사 하나가 BAD 가 되리라 예측합니다(29 / 30). 그 밖의 입력(객체·기록·run·지문·계획 984 절·07 git 상태)은 바뀌지 않습니다.

### 985.2 방법(조사 스크립트 `scratch/p985/scope985.py`; 새 도구 없음, 07·10_tools 불변)
1. **입력 고정**: §962 기록·§944 기록·받아들임 기록 여덟·§984 기록·§982 진단 기록 넷(`m4-sparc-spmd-982-*`)·원본 SPARC 상의 SHA. 데이터 참조 주소는 §944 항목의 `refs` 를 그대로 씁니다(다시 해독하지 않음; §962.4 의 6).
2. **남은 장부**: §962 항목에서 받아들인 이름 83 의 항목과 이름 없는 여섯의 항목(주소 = 항목 시작, 크기 같음)을 뺍니다. 이름마다 항목 하나, 항목의 이름이 모두 받아들여졌는지, 이름 없는 주소가 이름 없는 항목인지 확인합니다(어긋나면 멈춤). 셈이 985.1 과 다르면 까닭을 적습니다.
3. **`scsi_control` 묶음**: [0xf00b374c, 0xf00b94bc) 의 남은 항목을 "시도했으나 받아들이지 않음" 으로 따로 적습니다(ESP: §984 기록의 `formal_p32`; S: §982 기록). 후보 셈에는 넣지 않습니다.
4. **이어진 덩어리**(그 밖의 남은 항목): 항목 끝 = 다음 항목 시작이면 같은 덩어리입니다. 덩어리마다 바이트·항목·이름 없음·행·키, 꼴 합(`save` 없음·특권·ASI·`unimp` 낱말·간접 호출·바깥 분기·이름 없는 대상 부름), 참조 구역 합(`__data`·`__common`·`__bss` 등)과 `data_sccs`, 그리고 양 끝 이웃(바로 앞 끝·바로 뒤 시작의 §944 항목: 받아들인 것이면 계획 번호, `M4_C` 가 아니면 §944 행의 `parts`·`classes`, 항목 없음이면 틈 크기)을 적습니다.
5. **부름**: §962 의 `callers_exact`(원본 텍스트 전체의 직접 `call` 낱말)를 써서 덩어리마다 안에서 오는 것·다른 남은 항목에서 오는 것·그 밖(받아들인 곳 등)을 셉니다. 덩어리에서 나가는 부름은 §944 `calls` 의 대상 구역(front·gap3·M5·M4_C 등)으로 셉니다.
6. **자료 단서**: 덩어리의 `__data` 참조 주소(§944 `refs` 가운데 원본 `__data` 안의 것)의 최소·최대와 SCCS 구간을 적고, 그 [최소, 최대] 안을 참조하는 §944 항목 가운데 덩어리 밖의 것(남은 것·받아들인 것·그 밖)을 셉니다. 이것은 자료를 나누어 가지는지의 단서이며 객체 경계의 증거가 아닙니다(§944 항목은 가운데 구간뿐).
7. **행 표**: §962.2 의 6 정의(이름 없는 항목 없음, 바깥 분기 없음, 부름 대상 이름이 모두 정해짐, `__data` 참조가 없거나 한 SCCS 구간 안; 간접 호출·`unimp` 낱말은 수를 적음)로 남은 행을 다시 가려 "작은 닫힌 행" 을 바이트 차례로 적습니다(§962 의 55 행 가운데 받아들여진 것이 빠짐).
8. **이름 없는 항목 87**: 바이트, 직접 부름 수, 부름이 모두 같은 덩어리 안인지(§962 꼴).
9. **제안**(사실에서만): 다음 탐침 후보 셋 안팎을 바이트·항목·이름 없음·닫힘·자료 단서로 보여 사용자 결정으로 여쭙니다.
10. **기록** `09_validation/reconstruction/m4-sparc-m4cscope3-985-20261207.json`(두 번 돌려 바이트째 같음; 계획·결정·스크립트 SHA·입력 SHA·한계). 스크립트와 검증기는 `python3 -B`. **독립 검증** `scratch/p985/verify985.py`(프로젝트 도구를 들여오지 않음): 기록 JSON 들을 따로 읽어 남은 장부·덩어리 경계·덩어리별 바이트·부름 셈을 다시 세고, 원본 Mach-O 를 직접 읽어 덩어리 양 끝 주소가 원본 텍스트 안의 기호 주소 또는 §944 항목 경계인지, 표본 덩어리 몇의 `__data` 참조 주소를 손으로 해독한 `sethi`/즉시값 낱말과 맞댑니다(표본 확인). 앞 검증기(D246) verify984 본문은 29 / 30 예측(985.1).

### 985.3 하지 않는 것
- 실기 run, 07·10_tools 변경, 받아들임, 커밋. `scsi_control` 묶음(ESP·S)을 다시 여는 일. §944 의 항목 경계·`refs` 를 다시 해독하는 일(단서 그대로 씀).

### 985.4 교차검토(codex, 985.1–985.3 코딩 전, 2026-12-07; gpt-6.1-sol, 읽기 전용) 판정
codex 의 주장을 python 으로 다시 셌습니다(`scratch/p985/check_codex1.py` → `_check_codex1.out`). 내 오류부터 적습니다.

내 오류: (1) 985.2 의 7 에 §962 의 닫힌 행 조건 가운데 특권·ASI 없음(`scope962.py:209` 의 `priv_asi == 0`)을 빠뜨렸습니다(지금 결과는 같으나 정의를 되돌림). (2) 985.1 에 "§962 의 55 행 가운데 받아들여진 것이 빠짐" 이라 적었으나, 다시 가리면 받아들인 6 행이 빠지고 새로 닫히는 행 둘(뺀 구간 안의 S 행 sparc-358, 밖의 sparc-362; 받아들인 항목이 빠져 SCCS 구간이 하나로 줄어듦, 예: sparc-362 `[1, 11, 12]` → `[12]`)이 생겨 51 행입니다(55 − 6 + 2). (3) 985.1 의 `mb_machdep.c` 구간 133,592 B 는 §962 때의 범위이고, 지금 남은 항목만으로 다시 재면 120,156 B 입니다. (4) 985.2 의 6 을 "자료를 나누어 가지는지" 라 적었으나, 재는 것은 범위 안 참조 후보일 뿐입니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 985.1 의 이름 83(계획별 수)·이름 없는 여섯·남은 622/139,304/87/88·안 71/20,132(ESP 58/18,704 + S 13/1,428)·밖 551/119,172/87/87 이 맞음 | `_explore1.out`·`_explore2.out`(내 python, 받아들임 기록·§962 기록을 직접 읽음) | ✅ 사실 |
| 2 | 덩어리 20, 가장 큰 둘·sparc-354/345/362·한 항목 일곱이 맞음; sparc-356 은 구간 안팎에 걸침 | `_explore2.out`; `_check_codex1.out` 7(sparc-356 안 58·밖 24) | ✅ 사실: 행 수는 안팎에서 겹쳐 셈(88 ≠ 1 + 87 이 아니라 sparc-356 이 양쪽) 을 985.5 에 적음 |
| 3 | 뺀 구간은 §975.2 의 ESP–T 범위와 같고, 구간 밖에 남은 G10 참조 항목 없음; 구간 안에 받아들인 것 25 항목·3,788 B 가 있어 받아들인 것을 먼저 빼야 함; §962 의 G10 참조 범위 [0xf00b4218, 0xf00b949c) 와 구별할 것 | `_check_codex1.out` 3(25·3,788, 밖 G10 참조 `[]`); §975.2 표(ESP 시작 0xf00b374c, T 끝 0xf00b94bc) 열람 | ✅ 채택: 스크립트는 받아들인 것을 먼저 빼고 구간을 적용; 두 범위를 구별해 적음 |
| 4 | 이어진 덩어리는 장부 조각일 뿐 단위의 증거가 약함(가장 큰 것은 받아들인 `_machine_table`(§957) 뒤·`ambiguous` `_setconf` 앞, 다음은 `_startup`(§959) 뒤·`_cnopen` 앞) | `_check_codex1.out` 4(이웃 이름·`part`·끝 = 시작 확인) | ✅ 채택: 덩어리를 "장부 조각" 으로 적고 이웃 표지를 남김; 이웃 계획 번호는 §962 의 받아들임 기록 일곱도 읽어 정함 |
| 5 | 6 은 범위 안 후보 참조를 셀 뿐(상수·휴리스틱 오류 섞임); 범위 안 참조와 같은 주소 참조를 둘 다 셀 것(sparc-354: 후보 21, [0xf011d028, 0xf0120e28], 범위 134·같은 주소 7); `mb_machdep` 지금 범위 120,156 B | `_check_codex1.out` 5(21·134·7·120,156 같음) | ✅ 채택(내 오류 3·4): 두 셈, 서로 다른 항목 수, 참조 없음은 `null` |
| 6 | 7 의 정의에 `priv_asi == 0` 이 빠짐; 다시 가리면 51 행(구간 밖 50), sparc-362 가 새로 닫힘 | `scope962.py:209` 열람; `_check_codex1.out` 6(51·50, 조건 넣어도 같은 집합, 새로 닫힘 sparc-358·sparc-362, 빠짐 6) | ✅ 채택(내 오류 1·2). 처음에 "codex 가 sparc-358 을 빠뜨림" 이라 적었으나, sparc-358 은 S 행(13 항목 모두 뺀 구간 안)이라 구간 밖의 새로 닫힌 행은 codex 말대로 sparc-362 하나입니다(내 오류 5, 985.5) |
| 7 | 검증기는 뺀 구간의 나눔·덩어리 덮음과 최대성·이웃 표지·6·7 의 셈도 다시 셀 것; 부름은 원본 텍스트 낱말을 다시 훑어 셀 것(저장된 `callers_exact` 를 모으는 것은 모음만 확인); 문자열 안 부름·들어옴/나감·부름 0 을 정할 것; 기호/경계 확인은 물려받은 경계와의 일관성일 뿐 | 권고(사실 주장은 `scope962.py:109` 의 원본 낱말 훑기 — 열어 확인) | ✅ 채택: 985.2 의 10 을 넓힘(아래) |
| 8 | verify984 본문은 D320 뒤 29 / 30(BAD 는 "D319 last" 하나) | `verify984.py:175–176` 열람(마지막 행 요구); codex 는 실제로 돌렸다고 하나 그 출력은 근거로 쓰지 않고 검증 단계에서 내가 돌림 | ⚖️ 부분 채택: 읽기로는 맞음, 실행 확인은 985.5 에서 |

**985.2 고침**(위 판정에 따라): 2·3 은 받아들인 것(§962 뒤 여덟)을 먼저 빼고 구간을 적용합니다. 4 의 덩어리는 "장부 조각" 으로 부르고, 받아들인 이웃은 §962 의 받아들임 기록 일곱과 새 여덟에서 계획 번호를 찾습니다. 6 은 덩어리의 `__data` 후보 주소(SCCS 13 구간의 합 [0xf00fe000, 0xf012f1f4) 안의 것; 검증기가 원본 `__data` 범위와 맞댐)의 수·최소·최대와, 덩어리 밖 §944 항목 가운데 (a) 그 범위 안을 참조하는 것 (b) 같은 주소를 참조하는 것의 서로 다른 항목 수를 적고, 참조가 없으면 `null` 로 둡니다. 7 은 §962 정의 그대로(`priv_asi == 0` 포함) 모든 남은 행을 다시 가립니다. 10 의 검증기는 남은 장부·구간 나눔(안 71·밖 551)·덩어리가 밖의 남은 항목을 빠짐없이 한 번씩 덮고 이웃 덩어리와 이어지지 않음·이웃 표지·6 의 두 셈·7 의 행 집합을 기록 JSON 들에서 다시 세고, 덩어리별 들어오는 직접 부름은 원본 텍스트 낱말을 다시 훑어 셉니다(op 1 대상이 항목 시작; 덩어리 안/밖, 원본 `__text` 안 낱말만; 부름 0 도 적음). 기호·경계 확인은 물려받은 경계와의 일관성 확인입니다.

### 985.5 결과(2026-12-07; 읽기 전용, 07·10_tools 불변, 실기 run 없음)
- **내 오류(먼저)**: (5) 985.4 의 6 에서 처음에 "codex 가 sparc-358 을 빠뜨림" 이라 적었으나 sparc-358 은 뺀 구간 안의 S 행이었습니다(고쳐 적음). (6) 조사 스크립트 첫 실행이 키가 `None` 인 항목에서 정렬 오류로 멈췄습니다(문자열로 바꿔 고침; 기록 전). (7) 검증기 첫 판은 뺀 구간 안의 남은 항목이 이웃인 경우(sparc-356 조각 뒤 = ESP 첫 항목 `_esp_identify`)를 BAD 로 보았고 옛 받아들임 기록에 `added` 가 없는 경우를 다루지 못했습니다(`verify985.v1.py` 보존). (8) 검증기 둘째 판의 손 해독기는 덮어쓴 레지스터의 `sethi` 값을 계속 써서 `_sendsig` 에서 주소 둘을 더 냈습니다(덮어씀을 지운 판에서 §944 와 같음; `verify985.v2.py` 보존). 모두 기록 전에 고쳤습니다.
- **조사**: `scratch/p985/scope985.py` 를 `python3 -B` 로 두 번 돌려 바이트째 같았고(`s1.json` = `s2.json`), 기록을 `09_validation/reconstruction/m4-sparc-m4cscope3-985-20261207.json`(952edb12)에 두었습니다.
- **남은 장부**: §962 의 711 항목에서 이름 83·이름 없는 6 의 89 항목(16,176 B)을 빼 **622 항목·139,304 B·이름 없음 87·88 행**입니다. 뺀 구간 [0xf00b374c, 0xf00b94bc)(§975.2 의 ESP–T 범위; §962 의 G10 참조 범위 [0xf00b4218, 0xf00b949c) 와 다름) 안은 71 항목·20,132 B(ESP 58·18,704 B, §984 not supported 57/58; S 13·1,428 B, §982 D311)이고 같은 구간의 §962 뒤 받아들인 것은 25 항목·3,788 B 입니다. 밖은 **551 항목·119,172 B·이름 없음 87·87 행**(sparc-356 은 안팎에 걸침)이고 장부 조각 20 개입니다.
- **작은 닫힌 행**(§962 정의, 특권·ASI 포함): 51 행(구간 밖 50 행 22,172 B). §962 의 55 에서 받아들인 6 행이 빠지고 sparc-358(구간 안 S)·sparc-362 가 새로 닫혔습니다.
- **다음 탐침 후보**(단서이며 원래 파일 경계의 증거가 아님):
  1. **sparc-362 의 남은 조각** [0xf00bb570, 0xf00bb6fc) 396 B, 함수 8(`_fbopen`·`_fbgetpage`·`_cg14_*`·`_sx_*`·`_s24_*` 의 identify/attach), 이름 없음 0, 닫힌 행. `__data` 후보 8 개가 [0xf011fc98, 0xf011fd58] 에 있고(`fbutil.c` SCCS 글 0xf011fc40 바로 뒤 구간), 조각 밖 §944 항목은 그 범위를 참조하지 않습니다(범위 0·같은 주소 0). 직접 부름은 없습니다(표·포인터로 불릴 것으로 보이나 확인 안 함). 앞은 받아들인 `_zszwrite`(§961), 뒤는 `ambiguous` `_kmopen` 입니다. 가장 작고 자료가 따로 떨어진 조각입니다.
  2. **sparc-345** [0xf00aa484, 0xf00aa908) 1,156 B, `_sendsig`·`_sigreturn`, 닫힌 행. `__data` 후보 둘(0xf011bff8, 0xf011c028; `trap.c` 구간), 밖의 참조 0. 앞은 받아들인 `_bfree`(§948), 뒤는 `_machine_exception`(§957). `__TEXT,__text` 참조 2(구조체 반환 등은 확인 안 함).
  3. **sparc-249·250 `kdp`** [0xf0094288, 0xf00947cc) 1,348 B, 항목 16(이름 없는 192 B 둘은 각각 같은 행 안 한 곳에서만 불림: static 도우미 단서), `__data` 후보 3(밖의 참조 0), 그 밖에 `__bss` 1·`__TEXT,__const` 2 참조. 가운데 구간의 첫 조각입니다.
  - 그 밖: sparc-354(`_cninit`·`_dma*` 9 항목 1,916 B)은 `__data` 후보 21 개의 범위를 밖의 134 항목이 참조하고 같은 주소도 7 항목이 참조해 자료가 섞였을 수 있습니다. 큰 조각 둘(52,880 B·26,980 B)은 여러 SCCS 구간을 참조합니다.
- **검증**: 독립 검증 `scratch/p985/verify985.py`(프로젝트 도구 없음; 읽기는 verify983 의 Mach-O 읽기를 옮김) **22 / 22**(`scratch/p985/_verify985.out`): 입력 해시, 남은 장부, 구간 나눔, 조각의 덮음·이어짐·최대성, 이웃 표지(받아들인 이름의 계획 번호 포함), 자료 셈 전부, 닫힌 행 집합, 이름 없는 항목, 조각별 직접 부름(원본 텍스트 낱말을 다시 훑음), 표본 둘(`_sendsig`·`_fbopen`)의 `__data` 주소 손 해독(표본 확인), 계획·결정·git. **앞 검증기**(D246) verify984 본문 **29 / 30**(`scratch/p985/_verify984-rerun.out`): BAD 는 예측한 "D319 마지막 행" 하나(D320 추가 때문).
- **다음**: 탐침 단위는 사용자 결정입니다. §985 와 D320 은 커밋하지 않았습니다.

## 986. M4-SPARC-56 — D321: fb 조각(sparc-362 의 남은 8 함수)의 바이트 탐침, 한 파일 꼴과 네 파일 꼴(코딩 전 계획, 2026-12-07; 07 불변, 실기는 컴파일만; §978·§984 꼴)

### 986.1 사실(python; `scratch/p986/facts986.py` → `_facts.out`, 공통 자리 `_factsb.out`, 풀이 `_dis.out`(`scratch/p963/dis963.py f00bb570 f00bb6fc`))
- **텍스트** [0xf00bb570, 0xf00bb6fc) 396 B, 이어져 있음: `_fbopen` 40, `_fbgetpage` 40, `_cg14_identify` 100, `_cg14_attach` 20, `_sx_identify` 68, `_sx_attach` 20, `_s24_identify` 80, `_s24_attach` 28(모두 외부 기호, 틀 −104 이고 `_fbgetpage` 만 −112). 앞은 받아들인 `_zszwrite`(0xf00bb564, §961), 뒤는 `ambiguous` `_kmopen`(0xf00bb6fc). 부르는 곳 `_pmap_getpte`·`_strcmp`(여섯 자리)·`_printf`·`_report_dev`, 공통 `_kernel_pmap`·`_ncg14`·`_cg14_devinfo`·`_sx_dip`·`_s24_devinfo_p`, `__data` 의 `_ns24`.
- **자료**(원본 `__data`, python으로 낱말·글을 읽음):
  - 0xf011fc40 `@(#)fbutil.c 1.1 88/09/20 SMI`(30 B) 뒤 0 두 B. 바로 앞 0xf011fc3c 는 0(앞 객체 `_zs_proto` 의 끝)입니다.
  - 0xf011fc60 `_cg14_ops`(외부): 낱말 1, `_cg14_identify`, `_cg14_attach` 를 가리키는 낱말 둘, 그 뒤 0 이 0xf011fc94 까지(52 B 구조체로 봄: 글이 8 B 자리에 놓이므로 0xf011fc98 에서 글 시작).
  - 0xf011fc98 `SUNW,cgfourteen`(16), 0xf011fca8 `cgfourteen`(11), 0xf011fcb8 `%s identified.\n`(16, 끝 0xf011fcc8).
  - 0xf011fcc8 `_sx_ops`(외부): 1, `_sx_identify`, `_sx_attach`, 0; 0xf011fd00 `SUNW,sx`(8), 0xf011fd08 `sx`(3), 0 다섯 B.
  - 0xf011fd10 `_ns24`(외부, 값 0), 0xf011fd14 `_s24_ops`(외부): 0, `_s24_identify`, `_s24_attach`, 0; 0xf011fd48 `SUNW,tcx`(9), 0xf011fd58 `tcx`(4, 끝 0xf011fd5c), 0 이 0xf011fd68 까지, 0xf011fd68 부터 다른 객체의 비트 자료(0xf011fe30 의 포인터가 가리킴).
  - 텍스트를 가리키는 낱말은 여섯 개(위 ops 의 +4·+8)이고 모두 이 조각의 함수를 가리킵니다. 자료 범위 안에 다른 이미지 기호는 없습니다.
- **나눔 단서**: (a) 자료가 드라이버마다 "외부 ops 표 → 그 드라이버의 글" 차례로 번갈아 놓입니다. 한 파일이어도 각 ops 표를 그 드라이버 함수들 바로 앞에 정의하면 같은 꼴이 나올 수 있어 이것만으로는 갈리지 않습니다. (b) 공통 자리는 0xf013f608 `_cg14_devinfo`, 0xf013f610 `_ncg14`, 0xf013f618 `_sx_dip`, 0xf013f620 `_s24_devinfo_p`(8 B 간격)입니다. §978 에서 한 객체의 공통은 ASCII 차례로 한 줄이었는데, 여기서는 `_sx_dip` 가 `_s24_devinfo_p` 보다 앞이라 한 객체의 ASCII 차례가 아닙니다(cg14 둘은 ASCII 차례). 공통의 할당 차례가 객체 차례를 따른다는 것은 앞선 관찰에서 나온 단서이며 증명이 아닙니다. 컴파일만 하는 탐침은 공통의 자리를 시험하지 못합니다.
- **기준점**: 07 은 §981 뒤 바뀌지 않았으므로 바탕은 §984 와 같은 `m3p981-stage`(manifest db0a5174…, §981 기록 85cfb324 의 입력)입니다. 지문 기준 `08_build/artifacts/m3p981/tools-post.txt`.

### 986.2 방법
1. **도구** `10_tools/reconstruction/m4_sparc_fbm.py` 와 시험 `test_m4_sparc_fbm.py` 를 새로 씁니다. §984 `m4_sparc_espm.py` 의 판정(재배치를 아는 자료 검사·대상 안쪽 검사·관문·L1)과 §978 `m4_sparc_sccm.py` 의 여러 단위 뼈대(단위마다 `-M`·컴파일 두 명령, EXPECT 하나)를 합칩니다. espm 의 "앞 K 함수" 되풀이는 쓰지 않고 단위마다 함수 전부를 요구합니다. 앞 도구는 바꾸지 않고, espm 과의 차이를 `scratch/p986/fbm-vs-espm.diff` 로 남겨 검토합니다.
   - run `m4p986-sparc-pNN`, 스테이지 `08_build/runs/tools/m4p986-pNN-stage`(바탕 사본에 파일 다섯을 더함), `MAX_ITER = 12`, 지문 `08_build/artifacts/m4p986/pNN-tools-{pre,post}.txt`.
   - **단위 다섯**(파일 이름은 가칭; 경로는 모두 `src/bsd/dev/sparc/`):
     - F1 `fball.c`: 8 함수 396 B, 자료 [0xf011fc40, +L), L 은 284–296(284 가 마지막 글의 끝, 나머지는 0), 외부 자료 `_cg14_ops` 32·`_sx_ops` 136·`_ns24` 208·`_s24_ops` 212, 포인터 낱말 36·40·140·144·216·220.
     - F4 네 파일: `fbutil.c`(`_fbopen`·`_fbgetpage` 80 B, 자료 [0xf011fc40, +L) L 30–32, 외부 자료 없음, 포인터 없음), `cg14.c`(120 B, 자료 [0xf011fc60, +104), `_cg14_ops` 0, 포인터 4·8), `sx.c`(88 B, 자료 [0xf011fcc8, +L) L 67–72, `_sx_ops` 0, 포인터 4·8), `s24.c`(108 B, 자료 [0xf011fd10, +L) L 76–88, `_ns24` 0·`_s24_ops` 4, 포인터 8·12).
     - 범위 밖 나머지 바이트는 원본에서 0 이어야 합니다(§984 의 끝 0 검사 꼴).
   - **판정**(단위마다, espm 꼴): 절은 정확히 `__text` 와 보통 `__data`; 텍스트 정의는 그 단위의 함수 전부가 원래 상대 자리에 외부로; 외부 자료 정의는 위 목록 그대로; 국소 자료 기호는 적되 이미지 이름이면 안 됨; `__data` 재배치는 정확히 위 포인터 낱말(모두 VANILLA, 잘림 없음); 나머지 기호는 원본에 정의된 이름의 외부 미정의(값 0) 또는 외부 COMMON; 외부 재배치가 국소를 가리키지 않음; 국소·흩어진 재배치 대상이 그 절 안; 고정 자리의 맞춤; 재배치 칸 밖의 자료 바이트 = 원본; L1(`__TEXT,__text`·`__DATA,__data` 를 원본 자리에) OBJECT_MATCH 이고 함수 모두 MATCH; `-M`·컴파일 stderr 빈 것. 꼴마다 "supported" 는 그 꼴의 단위가 모두 지지될 때입니다(F1 하나, F4 넷).
   - `original_ok`: 8 함수의 이름·자리·이어짐·외부, 양 이웃(`_zszwrite` 끝 = 0xf00bb570, `_kmopen` 시작 = 0xf00bb6fc), 자료의 외부 기호 넷의 자리, 글 여덟의 자리와 바이트, 텍스트 포인터 여섯, 자료 [0xf011fc5e, 0xf011fc60)·[0xf011fd5c, 0xf011fd68) 의 0, 앞 0xf011fc3c 의 0.
2. **후보 글**(`scratch/p986/iter/pNN/` 아래 파일 다섯)을 원본 바이트에서 씁니다(D024·D237; 참고 텍스트·SunOS 소스는 보지 않음). ops 구조체는 낱말 13 개(52 B; 첫 칸 int, 둘째·셋째 함수 포인터, 나머지 0)로 가칭 이름을 붙입니다. sccsid 는 이미지 바이트 그대로 `static char sccsid[]`. F1 은 F4 네 파일의 본문을 텍스트 차례로 이은 것을 python 단정으로 만듭니다(선언 머리는 한 번; 되풀이마다 단정). 외부 함수는 K&R 선언.
3. **되풀이**: 한 run 에 다섯 단위(명령 열, EXPECT 다섯). 비교를 두 번 해 바이트로 같아야 기록합니다. 두 꼴 가운데 하나라도 지지되면 그 run 에서 멈추고 결과를 여쭙니다(다른 꼴은 그 run 의 결과를 그대로 적음). 12 번에 닿거나, 같은 차이가 세 번 거듭 고쳐지지 않으면 멈추고 여쭙니다. 기록 `09_validation/reconstruction/m4-sparc-fbm-986-20261207.json`(마지막 되풀이).
4. **검증**: 독립 검증 `scratch/p986/verify986.py`(프로젝트 도구 없이 원본·객체 Mach-O 를 직접 읽음; 읽기는 verify984 의 것을 옮김): 단위마다 텍스트 낱말을 재배치 칸을 가려 맞대고, 자료를 재배치 칸 밖에서 맞대고, 포인터 재배치가 원래 함수를 가리키는지, 기호 목록을 봅니다. 앞 검증기(D246) verify985 본문 예측(검증기 189–195 행 열람): DECISIONS 에 D321 이 더해져 "D320 가 마지막 행" 검사가 BAD, 새 도구 두 파일이 `10_tools` 에 생겨 git 검사(07·10_tools 변경 = reboot.h 하나)가 BAD, 나머지 20 은 OK — **20 / 22**.

### 986.3 하지 않는 것
- 07 변경·받아들임(따로 사용자 결정), 링크·부팅, 커밋, M6(`_kmopen` 등).
- 원래 파일 나눔·공통의 주인을 정하는 것: F1·F4 가 둘 다 맞아도 이미지 바이트는 같습니다. 공통 자리는 단서로만 적습니다.
- 컴파일러 소스·SunOS 소스에 기댄 단정.

### 986.4 교차검토(codex, 986.1–986.3 코딩 전, 2026-12-07; gpt-6.1-sol, 읽기 전용) 판정
codex 의 주장을 파일을 열거나 python 으로 다시 확인했습니다(`scratch/p986/_calc.out`, 아래 명령 출력). 내 오류부터 적습니다.

내 오류: (1) 986.2 의 2 에 F1 을 "선언 머리는 한 번" 으로 F4 본문을 이은 것이라고만 적어, 초기값 있는 ops 정의를 머리로 올리면 자료 꼴이 깨진다는 점과, 그대로 이어도 원본 자리가 보장되지 않는다는 점을 적지 않았습니다(F1 에서 sx 글이 자리 203 에서 끝나 `int` 4 B 맞춤이면 `_ns24` 가 204, 원본은 208; python). (2) 986.1 (b) 의 공통 차례는 한 객체를 배제하지 않는다는 점을 더 분명히 적어야 했습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 텍스트 사실(크기·틀·외부·이웃·부름 자리) 맞음 | `_dis.out`(틀 −104, `_fbgetpage` −112), `_calc.out`(40·40·100·20·68·20·80·28, 합 396), `_facts.out` 기호 목록 | ✅ 사실 |
| 2 | 자료 사실(글 여덟의 자리·길이, ops 표, 텍스트 포인터 여섯, 0 자리) 맞음; 앞 0 이 `_zs_proto` 끝이라는 것과 뒤가 다른 객체라는 것은 해석 | `_facts.out` 덤프 줄 0xf011fc30–0xf011fe30 열람, `_calc.out` | ✅ 사실; ⚖️ "앞 객체의 끝"·"다른 객체" 는 해석으로 적음 |
| 3 | 공통 넷의 자리·8 B 간격, ASCII 차례 아님; 한 객체를 배제하지는 않음 | `_factsb.out`(0xf013f608–0xf013f620) | ✅ 채택(내 오류 2): 단서로만 둠(986.1 에 이미 "증명 아님" 이라 적었고, 판정에서 F1 을 버리지 않음) |
| 4 | 986.2 의 단위별 수(텍스트·자료 시작·허용 길이·외부 자료·포인터) 모두 맞음 | `_calc.out`(F1 32/136/208/212, 36…220, 284/296; fbutil 30/32; cg14 104; sx 67/72; s24 76/88, 8/12) | ✅ 사실 |
| 5 | 허용 길이는 받아들임 범위일 뿐 컴파일러 채움의 예측이 아님; 52 B 구조체는 8 B 글 맞춤과 맞음(0xf011fc94→fc98, fcfc→fd00, fd48) | `_calc.out` 의 "struct 52 ends" 줄 | ✅ 채택: 구조체 크기·맞춤은 가칭으로 두고 컴파일 결과로 정함 |
| 6 | F1 은 공유 형·선언만 한 번, 초기값 있는 ops 정의는 각 드라이버 본문 앞에 두어야 하고, 그래도 `_ns24` 가 204 에 놓일 수 있음(원본 208) | python: sx 글 끝 203, 4 B 맞춤 204, 8 B 맞춤 208; F4 의 단위 자료 시작 넷이 모두 8 의 배수(0xf011fc40·fc60·fcc8·fd10 % 8 = 0) | ✅ 채택(내 오류 1): F1 은 F4 네 파일의 본문(ops 정의 포함)을 텍스트 차례로 이은 것으로 정하고, 공유 형·외부 선언만 앞에 한 번 둡니다. F1 을 F4 와 따로 고쳐 맞추지 않습니다. F1 이 `_ns24` 자리 하나로만 어긋나면 그 사실(객체 경계의 단서)을 적습니다 |
| 7a | 다섯 단위·열 명령은 sccm 의 `commands_from` 고리로 됨 | `m4_sparc_sccm.py:92–113` 열람(단위마다 같은 단정·`dep_line`) | ✅ 채택 |
| 7b | collect 대응 `{1: …, 3: …}` 이 두 곳에 박혀 있어 `{2j+1}` 로 바꿔야 하고, 상태·stderr 짝도 `2j`·`2j+1` | `m4_sparc_sccm.py:332`·`:373–374` 열람 | ✅ 채택 |
| 7c | L1 은 자리 − 객체 절 주소로 원본 자리를 읽으므로 자료가 원본 구간 가운데서 시작해도 됨 | `l1_sparc.py:209–211`(`delta = placements − s['addr']`)·`:244`(`img.read(s['addr'] + delta, size)`) 열람 | ✅ 사실 |
| 7d | 멈춤 규칙은 한 꼴의 지지를 찾는 데는 맞으나 다른 꼴이 안 됨을 보이지는 못함; 지지는 F1 과 F4(넷 모두)로 따로 셈 | 986.2 의 1·3 글 | ✅ 채택: 따로 셈(이미 적음), "다른 꼴이 불가능" 이라 적지 않음 |
| 7e | 실행 스크립트의 되풀이 경계를 40 에서 12 로 | `run984.sh:3` 열람 | ✅ 채택 |
| 7f | 독립 검증기는 텍스트 재배치 값도 풀어 맞대야 함(칸을 가리기만 하면 참조가 확인되지 않음) | `scratch/p978/verify978.py` 의 `evaluate`(193 행)·274 행("every relocation field = original at the pinned places") 열람 | ✅ 채택: verify978 의 재배치 평가를 옮겨 씀 |
| 8 | verify985 본문 20 / 22 예측 맞음 | `verify985.py:189–195` 열람(986.2 의 4 에 이미 적음) | ✅ 사실; 실행은 결과 절에서 |

**986.2 고침**: 2 의 F1 은 "공유 형·외부 선언 한 번 + F4 네 파일의 본문(초기값 있는 정의 포함)을 텍스트 차례로" 이은 것을 python 단정으로 만듭니다. 1 의 collect 대응은 `{2j+1: EXPECT j}`, 상태·stderr 는 단위 j 의 `2j`·`2j+1`. 실행 스크립트 `scratch/p986/run986.sh` 는 run984.sh 의 사본에서 경로·이름과 경계(01–12)만 바꿉니다. 4 의 검증기는 verify978 의 재배치 평가로 텍스트 재배치 값을 원본 자리에서 풀어 맞댑니다.

### 986.5 결과(2026-12-07; 07 불변, 실기는 컴파일만, 되풀이 2 / 12)
- **내 오류(먼저)**: (3) 시험 `test_m4_sparc_fbm.py` 첫 판에 기대값 오류가 셋 있었습니다(F1 자료 38 B 의 포인터 낱말을 [36] 으로 적음 — 36 낱말은 38 B 에서 잘려 셈에 들지 않음; 정렬 시험에서 0xf00bb5c0 을 16 의 배수가 아닌 것으로 적음; 자료 100 B 를 관문 실패로 기대함 — cg14 는 104 고정이라 6 B 로 바꿈). 도구는 바꾸지 않고 시험만 고쳐 8 / 8 OK 입니다. (4) 986.2 의 4 에 검증기 읽기를 "verify984 의 것" 이라 적었으나, 986.4 7f 에 따라 verify978 의 Mach-O 읽기·재배치 평가를 그대로 옮겼습니다.
- **도구**: `10_tools/reconstruction/m4_sparc_fbm.py`(124d678a)·`test_m4_sparc_fbm.py`(846e7568, 8 / 8). espm 과의 차이 `scratch/p986/fbm-vs-espm.diff`(551 행). 실행 스크립트 `scratch/p986/run986.sh` 는 run984.sh 와 경로·이름·경계(01–12)·도구 이름만 다릅니다(diff 열람).
- **p01**(`scratch/p986/gen_p01.py`): fbutil·s24 지지, cg14·sx 관문(텍스트 116·92 B, 원본 120·88). cg14_identify 는 원본이 둘째 글 "SUNW,cgfourteen" 의 주소를 첫 부름 전에 %l0 에 두고, sx_identify 는 원본이 `return (식)` 이 아닌 꼴로 1·0 을 돌려줍니다(`scratch/p984/sbs.py` 맞댐). F1 은 관문(자료 정의 `_ns24` 204·`_s24_ops` 208).
- **p02**(`scratch/p986/gen_p02.py`; cg14_identify 에 둘째 글을 담는 지역 변수, sx_identify 를 `if (...) return (1); return (0);` 로; fbutil·s24 그대로): **F4 지지** — fbutil·cg14·sx·s24 넷 모두 L1 OBJECT_MATCH, 함수 2 / 2 씩 MATCH, 자료 검사·관문 통과, stderr 빈 것. **F1 은 관문**(not supported): 텍스트 바이트 차이 0, 재배치 37 가운데 2 가 다름(`_s24_identify` 의 `_ns24` 참조 348·356), 자료 284 B 가운데 바이트 4 가 다름(220–223 = 원본 `_s24_ops` 의 attach 포인터 낱말 0xf011fd1c), 재배치 6 가운데 2 가 다름. 차이는 모두 `_ns24`·`_s24_ops` 가 원본보다 4 B 낮게(204·208, 원본 208·212) 놓인 데서 나옵니다(986.4 의 6 에서 예측한 그대로). 비교 두 번 바이트째 같음(`cmp-p02-1.json` = `cmp-p02-2.json`).
- **기록**: `09_validation/reconstruction/m4-sparc-fbm-986-20261207.json`(2df37716) = p02 의 첫 비교 기록. 지문 p01·p02 의 pre = post = 계획 981 post.
- **해석(증거 아님)**: 같은 꼴의 글을 한 파일로 이으면 `_ns24` 가 4 B 맞춤에 놓여 원본 자리와 어긋나고, 네 파일로 나누면 단위 자료 시작이 각 객체의 8 B 맞춤에 놓여 원본과 맞습니다. 이는 원본이 s24 부분을 따로 컴파일했다는 단서이며, 다른 한 파일 꼴(예: 채움 변수)이 불가능하다는 증명은 아닙니다(986.3).
- **검증**: 독립 검증 `scratch/p986/verify986.py`(77a1c10c; 프로젝트 도구 없음) **47 / 47**(`scratch/p986/_verify986.out`): 기록·run·명령·지문·스테이지(912 + 5)·F1 구성, 원본 사실, F4 넷의 절·정의·국소 이름·나머지 기호, verify978 재배치 평가로 텍스트·자료 재배치 값과 칸 밖 바이트, F1 의 차이가 `_ns24` 참조 둘뿐인 것, 문서·git. 앞 검증기(D246) verify985 본문 **20 / 22**(`scratch/p985/_verify985-rerun986.out`): 예측대로 "D320 가 마지막 행"·git(새 도구 두 파일) 둘이 BAD.
- **다음**: F4 네 파일의 07 받아들임(SPARC 겹침 경로·머리 주석) 여부는 사용자 결정입니다. §985·§986 과 D320·D321 은 커밋하지 않았습니다.

## 987. M4-SPARC-57 — D322 반영: fb 조각의 F4 네 파일 `fbutil.c`·`cg14.c`·`sx.c`·`s24.c` 를 SPARC 덮어쓰기 새 파일로, 260 + 4 객체 전체 재컴파일(코딩 전 계획, 2026-12-07; 실기는 컴파일만, 07 본 트리 불변; §979·§981 꼴, 단위 넷)

### 987.1 사실(python; `scratch/p987/facts987.py` → `_facts.out`, 예측 셈 `scratch/p987/calc987.py` → `_calc.out`)
- **받아들일 글**(D322): §986 p02 의 F4 네 파일(`scratch/p986/iter/p02/`; 모두 ASCII, 줄 끝 공백 없음, 모드 664).
  - `fbutil.c` 03f49771(38 줄, 826 B), `cg14.c` dab9b1d6(47 줄, 991 B), `sx.c` ea807da8(42 줄, 874 B), `s24.c` c30a3a2a(44 줄, 935 B). 기록의 `source_sha256` 와 같습니다.
  - 탐침 객체(`08_build/runs/m4p986-sparc-p02/out/`; 모두 `__text`·`__data` 두 구역, `__bss` 없음):
    - `P986p02__U__fbutil.o` 014399e2: `__text` 80(재배치 5)·`__data` 30(0), stab 40, COMMON 없음.
    - `P986p02__C__cg14.o` e2ad1558: 120(25)·104(2), stab 48, COMMON `_cg14_devinfo`·`_ncg14`.
    - `P986p02__X__sx.o` 13cb461c: 88(14)·67(2), stab 36, COMMON `_sx_dip`.
    - `P986p02__S__s24.o` 7ac1c43a: 108(21)·76(2), stab 41, COMMON `_s24_devinfo_p`.
  - 탐침 로그(명령 02–09): `-M` stdout 41·37·33·35 B, 컴파일 stdout 0 B, stderr 여덟 모두 0 B.
  - 기록 `09_validation/reconstruction/m4-sparc-fbm-986-20261207.json`(2df37716; plan 986, decision `['D321']`, iteration p02; F4 넷 'supported', F1 'gate', forms F4 참, global_ok·run_ok 참). 탐침 명령 `08_build/runs/tools/m4p986-sparc-p02.cmd`(a70ae036), 지문 `08_build/artifacts/m4p986/p02-tools-post.txt`(999e6571 = m3p981 tools-post).
- **머리 주석**: 네 파일은 표시 줄 `/* end of the shared head */` 까지 같은 머리를 가집니다. 머리 주석은 "plan 986 probe candidate (authored, D024/D237)" 와 조각 전체의 구간(텍스트 [0xf00bb570, 0xf00bb6fc), 자료 [0xf011fc40, 0xf011fd5c)), 가칭 이름 표시입니다. 파일마다의 구간이 아니라 네 파일 전체의 구간이지만 틀린 값은 아닙니다. §979·§981 처럼 07 글은 p02 바이트 그대로 두고(객체·stab 줄 번호가 탐침과 같게 유지), 파일별 구간과 "probe candidate" 표현의 뜻은 PROVENANCE 에 적습니다.
- **파일별 원본 범위**(python):
  - `fbutil.c`: 텍스트 [0xf00bb570, 0xf00bb5c0) 80 B(`_fbopen`·`_fbgetpage`), 자료 0xf011fc40 30 B(sccsid 글; 원본 구간 32 B 의 남는 2 B 는 0, 다음 자료 0xf011fc60 의 8 B 맞춤으로 설명되는 단서).
  - `cg14.c`: 텍스트 [0xf00bb5c0, 0xf00bb638) 120 B, 자료 0xf011fc60 104 B(`_cg14_ops` 0, 포인터 낱말 4·8, 글 셋).
  - `sx.c`: 텍스트 [0xf00bb638, 0xf00bb690) 88 B, 자료 0xf011fcc8 67 B(`_sx_ops` 0, 포인터 4·8, 글 둘; 원본 구간 72 B 의 남는 5 B 는 0, 맞춤 단서).
  - `s24.c`: 텍스트 [0xf00bb690, 0xf00bb6fc) 108 B, 자료 0xf011fd10 76 B(`_ns24` 0·`_s24_ops` 4, 포인터 8·12, 글 둘; 그 뒤 [0xf011fd5c, 0xf011fd68) 12 B 는 원본에서 0).
  - 합: 텍스트 396 B, 객체 자료 277 B.
- **탐침 경로 = 받아들임 경로**: §986 은 네 파일을 `m3p981-stage` 사본의 `src/bsd/dev/sparc/<파일>` 에 두고 컴파일했습니다(`m4_sparc_fbm.U[u]['rel']`). F1 `fball.c` 는 받아들이지 않습니다(not supported).
- **07 자리**: `07_kernel/v183.34/sparc/src/bsd/dev/sparc/{fbutil,cg14,sx,s24}.c`. common 덮어쓰기·07 본 트리의 같은 경로는 모두 없습니다. 디렉터리에는 여덟 개(`EventShmemLock.s`·`espdma.c`·`scsi_config.c`·`scsi_control.c`·`scsi_resource.c`·`scsi_transport.c`·`zs_async.c`·`zs_common.c`)가 있습니다. 07 전체에서 이름(`fbopen`·`fbgetpage`·`cg14_*`·`ncg14`·`sx_identify`·`sx_attach`·`sx_ops`·`sx_dip`·`s24_*`·`ns24`·`fbdriver`·`fbutil`·`cgfourteen`)을 grep 하면 0 곳입니다. 후보 글은 머리 파일을 가져오지 않습니다.
- **바탕 run** `m3p981-cc`: RUN 518·EXPECT 260, 마지막 `V981__S4_028__scsi_resource.o`, cmd 6c98be5b, 주석 줄 1, 네 파일 이름 0 번. DONE `m3p981-cc 518`, FAILED 없음.
- **스테이지** `m3p981-stage`: 912, `replaced` 73·`added` 30, 사전 검사 3, manifest db0a5174(네 경로 없음). **관문** 78(모두 참, plan 981, 끝 `sparc979`).
- **`stage_sparc.py`** 4,001 줄(c832e32f), `SPARC_C` 69(끝 `scsi_resource.c` 981), 허용 계획 65 개(끝 974·977·979·981).
  - 바뀔 옛 줄 다섯: 345(`SPARC_C` 끝), 2410(`ts`), 2411(`pre`), 3796(관문 사슬 끝), 3984(허용 계획).
  - 더할 자리: 머리 설명 228 줄 뒤(§981 문단 끝), `SRS981` 2008 줄 뒤, `def cmd_cmd` 3658 줄 앞(`precheck_981` 뒤).
  - 시험 파일 4,263 줄, 시험 88(b0d68091).
- **문서**: PROVENANCE 1,367 행, MODIFICATIONS 902 줄, README 줄바꿈 60·항목 61(46 번째 항목 끝이 §981 문장 "`--plan 981` 부터 스테이징됩니다."). 셋 다 네 파일 이름 없음.
- **M4 장부** 434(OBJECT_MATCH 409·CODE_BSS_INFERRED 25; 기록 981 85cfb324, accepted 참).
- **아직 없는 것**: `m3p987-cc`·`m3p987-stage`·`08_build/artifacts/m3p987`·`08_build/runs/LOCK`·새 도구 `m4_sparc_fbadopt.py`. Git HEAD `da43718ec`.
- **앞 검증기 기준점**(D246): `scratch/p986/_verify986.out` 47 / 47.
- **예측 셈**(python):
  - 스테이지 916·`added` 34·사전 검사 12(파일 넷 × 3), 관문 79(새 `sparc981`).
  - RUN 526·EXPECT 264(새 줄 자리 518–525), 새 열쇠 S4_029(fbutil)·S4_030(cg14)·S4_031(sx)·S4_032(s24).
  - 장부 442 = OBJECT_MATCH 417 + CBI 25(이름 여덟 모두 OBJECT_MATCH; 이름 없는 정적 없음).
  - `SPARC_C` 73, 허용 계획 66, 시험 89, 회귀 105, PROVENANCE 1,371(네 행)·MODIFICATIONS 906(네 행).
  - README 앞 토큰 44(§981 의 42 + §981 새 둘)·새 토큰 다섯(새 경로 넷·`--plan 987`).

### 987.2 방법(§979·§981 꼴, 단위 넷; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_fbadopt.py`)
1. **07 기록**(`scratch/p987/write987.py`; 단정을 모두 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 넷 = p02 바이트 그대로(모드 644).
   - PROVENANCE 네 행(각 7 칸) `authored`: D024(참고 글 없음), SPARC 전용 새 파일, D237·D321·D322; 출처 칸 `(none; written from the original bytes)`; 구조체(`struct fbdriver` 13 낱말)·필드·변수·파일 이름은 가칭; 파일별 범위·기호(위 987.1); 머리 주석은 네 파일 공통이고 조각 전체 구간과 "plan 986 probe candidate" 를 적은 것(받아들인 뒤에도 바이트 그대로); 네 파일 나눔은 F1(한 파일)이 `_ns24`·`_s24_ops` 4 B 어긋남으로 맞지 않고 F4 가 맞은 결과에 기대며, 원래 파일 경계의 증명은 아님(다른 한 파일 꼴의 불가능은 보이지 않음); 공통 넷(`_ncg14`·`_cg14_devinfo`·`_sx_dip`·`_s24_devinfo_p`)은 잠정 정의로 두지만 주인은 정해지지 않음; 파일 SHA; 기록 둘(§986 기록·§987 기록).
   - MODIFICATIONS 네 행(`| 2026-12-07 | `, `plan 987 (D321, D322)`, 근거 칸 §986 기록).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 60 그대로; 새 경로 넷·`--plan 987` 각 한 번; 앞 토큰 44 개는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯):
   - 머리 설명 §987 문단, `SPARC_C` 네 항목(987).
   - 상수 `STAGE_981`·`STAGE_981_SHA`(db0a5174…)·`FB987 = {경로: SHA}`(넷).
   - `precheck_987`(`precheck_981` 꼴, 항목 4 × 3 = 12).
   - 사슬 `ts`·`pre`(맨 앞), 관문 `(981, STAGE_981)`(79, 새 `sparc981`, 조건 `PLAN >= 987`), 허용 계획 987.
   - 시험 `test_precheck_987`(88 → 89; `test_precheck_981` 를 옮겨 이름·상수를 바꾸고, 파일 넷과 사전 검사 12 를 보며, 변형 고정 글은 네 파일 가운데 한 곳에서만 한 번 나오는 줄을 python 으로 골라 씀).
   - 고치기 스크립트 `scratch/p987/edit_stage987.py` 는 difflib 로 바뀐 옛 줄이 [345, 2410, 2411, 3796, 3984] 임을 단정합니다.
3. **스테이지** `m3p987-stage` 예측 916·`replaced` 73·`added` 34, 사전 검사 12. **관문** 79.
4. **명령** `m3p987-cc`:
   - `m3p981-cc` 줄(`V981__` → `V987__`, 출력 낱말만) 다음에 §986 p02 의 F4 여덟 줄(fbutil·cg14·sx·s24 차례, 단위마다 `-M`·컴파일)을 붙입니다. `-M` 은 그대로이고, 컴파일 줄은 출력만 `P986p02__<열쇠>__<단위>.o` → `V987__S4_0NN__<단위>.o` 로 바꿉니다.
   - 탐침 줄은 `m4_sparc_fbm.commands('02')` 의 열 줄 가운데 F4 여덟 줄(명령 2–9)·EXPECT 넷(1–4)로 만들고, 얼린 `m4p986-sparc-p02.cmd` 와 같음을 단정합니다. RUN 526·EXPECT 264.
5. **실기** `scratch/p987/run987.sh`(`run981.sh` 꼴; 바꿀 자리 수는 줄마다 확인하고 단정). 돌리기 전 LOCK·gnfsd. 지문 기준 `08_build/artifacts/m4p986/p02-tools-post.txt`.
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-fb-adopt-20261207.json`). 새 도구는 `m4_sparc_sccadopt.py` 를 바탕으로 단위 넷·판정을 `m4_sparc_fbm` 것으로 씁니다. 차이는 `scratch/p987/fbadopt-vs-sccadopt.diff` 로 남기고 앞 도구는 바꾸지 않습니다.
   - 260 객체가 `m3p981-cc` 와 파일째 같고, 명령 0–517 의 상태·로그가 같아야 합니다.
   - 새 객체 넷(단위 j 의 명령 518 + 2j·519 + 2j, 탐침 로그 2 + 2j·3 + 2j):
     - 코드 뷰가 §986 p02 탐침 객체와 같아야 합니다(판정 조건; 파일째 같음과 stab 은 기록만).
     - `-M`·컴파일 로그가 탐침 로그와 바이트째 같고 stderr 는 비어야 합니다.
     - `m4_sparc_fbm` 의 `original_ok`·`gates`(재배치 대상 `reloc_targets` 포함)·`data_check`·L1(고정 자리 `want_places`)·`judge` 로 'supported'.
   - 07 파일(= p02 바이트), PROVENANCE 네 행·MODIFICATIONS 네 행, README 문장, D321·D322 행, 스테이지·관문을 봅니다.
   - **M4 장부** 434 → 442(이름 여덟 모두 OBJECT_MATCH; OBJECT_MATCH 417·CBI 25).
7. **시험·회귀·검증**
   - **시험** `test_m4_sparc_fbadopt.py`(§979 시험 꼴; 음성 사례 포함: 단위 차례, 탐침 줄 수, F1 줄이 섞인 경우, 출력 이름).
   - **회귀**: 104 + §981 반영 비교 = 105. `scratch/p981/regress.py` 를 `scratch/p987/regress.py` 로 옮기고 새 일 `('m4_sparc_rsadopt.py', 'compare', 981)`, 출력 `scratch/p987/re%d.json`, 기준 `scratch/p981/re%d.json`(새 일은 기록). plan 925 예외는 문서 넷이 §981 기준과 모두 다르고 지금 파일과 같아야 예측대로입니다(07 기록을 쓴 뒤 돌림). 도구 칸 차이는 `stage_sparc.py` 만 허용합니다. `ALL True 105` 가 아니면 종료 1 입니다.
   - **독립 검증** `scratch/p987/verify987.py`: verify986 의 Mach-O 읽기·재배치 평가(= verify978 것)를 옮기고 프로젝트 도구는 쓰지 않습니다. 반영 객체 넷의 텍스트·자료 재배치 값을 원본 자리에서 풀어 맞대고, 문서·스테이지·관문·명령·바탕 객체·로그·기록·장부를 봅니다.
   - **앞 검증기**(D246) verify986 본문 예측: "DECISIONS: one D321 row, last"(D322 가 더해짐)와 git 검사(07 에 새 파일 넷·문서 셋, 10_tools 에 `stage_sparc.py`·`test_stage_sparc.py` 변경과 새 파일 둘)만 BAD, **45 / 47**. 기록 986·`m3p981-stage` 는 바뀌지 않으므로 나머지는 참으로 남는다고 봅니다(실행으로 확인).

### 987.3 하지 않는 것
링크·부팅·커밋은 하지 않습니다. F1 꼴, 다른 조각, 앞 기록·도구·검증기, `m4_sparc_fbm.py` 는 건드리지 않습니다. p02 네 파일 글은 한 바이트도 바꾸지 않습니다. STATUS 는 보관·커밋 때 고칩니다.

### 987.4 교차검토(codex, 987.1–987.3 코딩 전, 2026-12-07; gpt-6.1-sol, 읽기 전용) 판정
codex 의 주장 60 개를 파일을 열거나 명령을 돌려 다시 확인했습니다. 내 오류부터 적습니다.

내 오류: (1) 987.2 의 6 에 "`m4_sparc_fbm` 의 `gates`·`data_check`·`judge` 로" 라고만 적어, §979 도구와 인자가 다른 점(이름 집합 둘과 재배치 대상, `judge` 의 단위 이름 자리, 함수 기록의 `data_sections`, `local_text` 없음, 탐침 로그 번호의 2 밀림)을 적지 않았습니다. (2) 987.1 의 "PROVENANCE 1,367 행" 은 머리 행을 포함한 물리 줄 수입니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | fbm `judge` 는 함수 기록의 `data_sections` 를 읽는데 §979 도구의 함수 기록에는 없음 | `m4_sparc_fbm.py:290`·`:490`, `m4_sparc_sccadopt.py:275` 열람 | ✅ 채택: fbm `compare_unit` 의 구역 번호→이름 변환을 옮김 |
| 2 | `gates(ob, syms, u, defined_names, image_names, targets)`; defined 는 SECT·ABS, targets 는 `reloc_targets(ob, raw)` | `m4_sparc_fbm.py:176`·`:480`·`:519`, `m4_sparc_sccadopt.py:247`(SECT 만) 열람 | ✅ 채택 |
| 3 | `judge` 의 차례는 단위 이름이 처음; §979 도구는 `functions` 뒤 | `m4_sparc_fbm.py:271`·`:498`, `m4_sparc_sccadopt.py:281` 열람 | ✅ 채택 |
| 4 | fbm 단위에는 `local_text` 가 없어 이름은 `funcs` 전부, 이름 없는 것은 빈 목록 | `grep -n local_text m4_sparc_fbm.py` 0 줄, `m4_sparc_sccadopt.py:283` 열람 | ✅ 채택 |
| 5–37 | 987.1 의 수·해시·경로·줄 번호와 예측(916·34·12·79·526·264·518–525·S4_029–032·442·73·66·89·105·토큰 44·5) 맞음 | 이 세션의 `_facts.out`·`_calc.out`(python 실행 출력), `stage_sparc.py` 228·345·2008·2410·2411·3656–3658·3796·3984 줄 `sed` 열람 | ✅ 사실; 30 의 "행" 은 물리 줄 수(내 오류 2) |
| 38 | 탐침 줄은 `runs[2:10]`·`exps[1:5]`, 얼린 명령 전체와 먼저 맞댐 | `m4_sparc_fbm.py:93–113`(단위 차례 fball 먼저) 열람 | ✅ 사실(987.2 의 4 와 같음) |
| 39 | §979 의 `adopt_lines` 고리는 여러 단위를 다루고, 남은 접두 단정은 `P986`·`V981__` 로 | `m4_sparc_sccadopt.py:90–108` 열람 | ✅ 채택 |
| 40 | 반영 518 + 2j 는 탐침 2 + 2j 에 대응; §979 의 `2*j` 를 `2 + 2*j` 로 | `m4_sparc_sccadopt.py:251`·`:257` 열람 | ✅ 채택(987.2 의 6 에 이미 적음; 코드에서 고침) |
| 41 | 자료 검사는 fbm `data_check(u, 자료, 재배치, O.img.read(data, dmax), L1 자료)`, 자리는 `want_places(u)` | `m4_sparc_fbm.py:242`·`:267`·`:494–497` 열람 | ✅ 채택 |
| 42 | `unit_ok`·장부는 §979 꼴(OBJECT_MATCH 더함); §981 의 장부는 CBI 를 더해 틀림 | `m4_sparc_sccadopt.py:111–125`, `m4_sparc_rsadopt.py:138–145` 열람 | ✅ 채택 |
| 43 | PROVENANCE 근거 칸은 `[REC986, REC987]` | `m4_sparc_sccadopt.py:300–303` 열람(§979 는 기록 셋) | ✅ 채택 |
| 44 | README 검사는 §981 구조 그대로, 앞말·토큰만 바꿈 | `m4_sparc_rsadopt.py:176–183` 열람 | ✅ 채택 |
| 45 | `precheck_981` 꼴은 사전 대상이라 넷이면 12 | `stage_sparc.py:3642–3656` 열람 | ✅ 사실 |
| 46 | 변형 고정 글로 `int\tncg14;\n`(cg14 25 줄, 공유 머리 밖) | `sed -n 25p cg14.c \| cat -A`, python: 네 파일에서 1·0·0·0 번 | ✅ 채택 |
| 47–49 | 회귀 105, 새 일 `rsadopt compare 981`(기준은 기록), plan 925 예외를 §981 기준으로, 929 예외·도구 칸 규칙 유지, `ALL True 105` | `scratch/p981/regress.py` 전체 열람(51·54·90·97·103·107·112 줄) | ✅ 사실 |
| 50 | 반영 run 은 보통 collect 로 충분(실패 꼴 대응 불필요) | `scratch/p981/run981.sh:22` 열람 | ✅ 사실 |
| 51 | `overlay_kind` 등은 경로마다 따로 봄; 한 계획에 한 파일이라는 가정 없음 | `stage_sparc.py:2346–2363` 열람(§977 은 두 파일) | ✅ 사실 |
| 52–53 | 공유 머리를 바이트 그대로 두는 것은 §979·§981 의 실제 선택과 같고, stab 줄 번호를 보존하는 이점이 있음(판정 조건은 코드 뷰) | 계획 979.1·981.1 의 머리 주석 문단, `m4_sparc_sccadopt.py:262` 열람 | ✅ 사실 |
| 54 | 지금(D322 를 더한 뒤) verify986 은 46 / 47("D321 last" 하나) | `verify986.py:249` 열람(D322 가 마지막 행) | ✅ 사실(논리); 결과 절에서 실행 |
| 55–57 | 반영 뒤 45 / 47(DECISIONS·git 둘), 계획·스테이지 검사는 남음 | `verify986.py:245–252` 열람 | ✅ 사실 |
| 58 | verify986 은 종료 상태로 실패를 알리지 않음; 개수·BAD 줄을 읽어야 함 | `verify986.py:14–16`·`:253` 열람 | ✅ 채택: 결과는 출력의 BAD 줄과 끝 셈으로 판정(새 verify987 도 같은 꼴이므로 같게 읽음) |
| 59–60 | D246 은 verify986 본문 한 번; 해석의 한계는 계획에 적힌 그대로 | `DECISIONS.md` D246 행, 987.2 의 1 | ✅ 사실 |

**987.2 고침**: 6 의 반영 도구는 fbm 의 판정을 이렇게 씁니다. `gates(ob, syms, u, defined_names(SECT·ABS), image_names, reloc_targets(ob, raw))`, 함수 기록에 `data_sections`, `data_check(u, …, O.img.read(U[u]['data'], U[u]['dmax']), L1 자료)`, `judge(u, run_ok, dep_ok, compiled, …)`. 이름은 단위 `funcs` 전부이고 이름 없는 것은 없습니다. 탐침 로그는 2 + 2j, 3 + 2j 입니다. 장부는 §979 꼴(OBJECT_MATCH), PROVENANCE 근거 칸은 §986·§987 기록 둘입니다. 2 의 시험 변형 글은 `int\tncg14;\n` 입니다.

### 987.5 결과(2026-12-07; 07 반영, D321·D322; 기록 `09_validation/reconstruction/m4-sparc-fb-adopt-20261207.json` b9977233)
- **내 오류(먼저)**: (3) 실행 스크립트 `run987.sh` 를 만드는 python 이 세 번 잘못된 단정으로 멈췄습니다(`m3p981` 개수 11 → 실제 12, 머리 설명 줄을 0 번째로 봄 → 1 번째, 바꾼 뒤 `m3p987` 개수 12 → 실제 13). 모두 파일을 쓰기 전에 멈췄고, 개수를 따로 세어 확인한 뒤 고쳐 썼습니다(run981.sh 와의 차이는 머리 설명·경로·지문 기준뿐, `diff` 열람).
- **07 기록**(`scratch/p987/write987.py`): 새 파일 넷 = p02 바이트 그대로(모드 644). PROVENANCE 1,367 → 1,371 줄(네 행), MODIFICATIONS 902 → 906(네 행), README 46 번째 항목에 한 문장(줄바꿈 60 그대로). 보존본 `scratch/p987/*.before987`.
- **`stage_sparc.py`** 4,001 → 4,029 줄(3d4a8594): 바뀐 옛 줄 다섯(345·2410·2411·3796·3984, `scratch/p987/edit_stage987.py` 가 difflib 로 단정), `SPARC_C` 73, `STAGE_981`·`STAGE_981_SHA`·`FB987`, `precheck_987`. 시험 88 → 89 OK(`test_precheck_987`, 변형 글 `int\tncg14;\n`; `scratch/p987/test_stage.out`).
- **스테이지·관문**: `m3p987-stage` 916·`replaced` 73·`added` 34·사전 검사 12/12(manifest 31266606). 관문 79 모두 참(새 `sparc981`).
- **도구** `10_tools/reconstruction/m4_sparc_fbadopt.py`(364 줄, 827b0a71; §979 도구와의 차이 `scratch/p987/fbadopt-vs-sccadopt.diff` 346 줄). 987.4 의 채택(fbm 인자·`data_sections`·탐침 로그 2 + 2j·§979 장부 꼴)을 반영했습니다. 시험 `test_m4_sparc_fbadopt.py` 8 OK(`scratch/p987/test_fbadopt.out`).
- **실기** `m3p987-cc`(`scratch/p987/run987.sh`, cmd 0cc3b691): RUN 526 모두 0, DONE 526, FAILED 없음. 지문 앞 = 뒤 = §986 p02 뒤.
- **반영 비교**: `compare` 두 번의 출력(`scratch/p987/cmp1.json` = `cmp2.json`, 출력 글도 같음)을 기록으로 옮겼습니다.
  - 받아들임 열쇠 10 개 모두 참, `accepted` 참. 260 객체가 `m3p981-cc` 와 파일째 같고, 명령 0–517 의 상태·로그가 같습니다.
  - 새 객체 넷(`V987__S4_029__fbutil.o`·`S4_030__cg14.o`·`S4_031__sx.o`·`S4_032__s24.o`): 모두 탐침 객체와 파일째 같고(stab 40·48·36·41 같음), 로그가 탐침 2–9 와 같고 stderr 빔, L1 OBJECT_MATCH, 함수 2 / 2 씩, 자료 검사 참, 'supported'.
  - **M4 장부 434 → 442**(OBJECT_MATCH 417·CODE_BSS_INFERRED 25; 이름 여덟 모두 OBJECT_MATCH).
- **회귀** `scratch/p987/regress.py` **ALL True 105**(약 2 분; `scratch/p987/regress.out`). 새 일 981 은 기록과 같고 도구 칸 차이는 `stage_sparc.py` 하나, plan 925 예외는 예측대로 문서 넷만 다릅니다.
- **독립 검증** `scratch/p987/verify987.py`(61ebbb88; 프로젝트 도구 없음) **58 / 58**(`scratch/p987/_verify987.out`): 기록·장부, 07 파일·문서 셋·DECISIONS·계획, 스테이지(912 + 4)·관문·지문·run 명령(바탕 줄은 출력 낱말만, 새 줄은 탐침 줄의 출력만 바뀜), 260 객체·로그, 원본 사실, 새 객체 넷의 구역·정의·재배치 평가·탐침 객체와의 구역 바이트·재배치 같음, git.
- **앞 검증기**(D246) verify986 본문 **45 / 47**(`scratch/p987/_verify986-after987.out`): BAD 는 987.2 에서 예측한 둘("D321 last"·git)뿐입니다.
- **남은 것**: 링크·부팅·커밋은 하지 않았습니다. §985–§987·D320–D322 는 커밋하지 않았습니다. 원래 파일 경계와 공통 넷의 주인은 정해지지 않았습니다. 다음 단위는 사용자 결정입니다(985.5 의 후보: sparc-345 `_sendsig`·`_sigreturn`, sparc-249·250 `kdp` 등).

## 988. M4-SPARC-58 — D323: sendsig 조각(sparc-345 `_sendsig`·`_sigreturn`)의 바이트 탐침(코딩 전 계획, 2026-12-07; 07 불변, 실기는 컴파일만; §986 꼴, 단위 하나)

### 988.1 사실(python; `scratch/p988/facts988.py` → `_facts.out`, 참조 `facts988b.py` → `_factsb.out`, 셈 `calc988.py` → `_calc.out`, 풀이 `_dis.out`(`scratch/p963/dis963.py f00aa484 f00aa908`))
- **텍스트** [0xf00aa484, 0xf00aa908) 1,156 B: `_sendsig` 788 B(틀 −144), `_sigreturn` 368 B(틀 −104), 둘 다 외부 기호이고 이어져 있습니다. 앞은 받아들인 `_bfree`(0xf00aa474, §948 의 x86 07 `ufs_machdep.c`), 뒤는 받아들인 `_machine_exception`(0xf00aa908, §957 `next_exception.c`). 그 사이에 다른 이미지 기호는 없습니다.
- **부르는 것**: `_flush_user_windows_to_stack`·`_setjmp`·`_printf`(두 번)·`_psignal`·`_bcopy`(두 자리)·`_flush_user_windows`·`_copyin`. 공통 `_active_threads`·`_active_u`, 텍스트 낱말 `_nwindows`(0xf000303c, locore). `_sendsig` 안에 `switch` 표 8 낱말(0xf00aa710, 신호 4–11; 4·7·8·10·11 은 같은 칸, 5·6·9 는 기본 칸)이 있습니다.
- **자료**: `_sendsig` 가 참조하는 글 둘이 trap.c SCCS 무리(§962 의 8 번, [0xf011b360, 0xf011c138))의 끝쪽에 있습니다.
  - 0xf011bff8 `sendsig: bad signal stack pid=%d, sig=%d\n`(42 B), 0 여섯 B, 0xf011c028 `sigsp = 0x%x, action = 0x%x, upc = 0x%x\n`(41 B, 끝 0xf011c051), 0 일곱 B, 0xf011c058 부터 받아들인 §959 `unix_startup.c` 의 자료(`_nbuf`).
  - 바로 앞(0xf011bfd8 의 글, 끝 0xf011bff5)은 `_do_unaligned` 가 참조합니다. 텍스트 차례(`_do_unaligned` … `_pagemove`(§950) · `_bfree`(§948) · `_sendsig`)와 자료 차례가 맞으며, 사이의 두 객체는 자료가 없는 것으로 봅니다(단서).
  - 이 구간 [0xf011bff8, 0xf011c058) 에 이미지 기호·텍스트를 가리키는 낱말은 없습니다. 참조 스캐너가 `_prom_get_stdin_unit`·`_prom_get_stdout_unit` 에서 0xf011c000·0xf011c02c 를 잡았으나, 풀이를 열어 보니 `call _path_to_devi` 뒤의 `ld [%o0+44]` 와 `subcc %o0,0` 이라 오탐입니다(진짜 참조는 0xf011c278 `_obp_romvec_version`).
  - 그래서 단위 자료는 [0xf011bff8, +L) 이고 L 은 89–96 입니다(89 = 둘째 글의 끝).
- **구조(바이트에서; `_calc.out`)**:
  - `current_thread()->pcb` 는 thread +40, `thread->recover` 는 +116(stage `kern/thread.h` 의 필드를 MACH_FIXPRI 로 셈한 자리와 맞음).
  - `USER_REGS` 는 pcb+0x234 이고, SDK `struct regs` 의 `r_psr` 0·`r_pc` 4·`r_npc` 8·`r_g1` 16·`r_o0` 44·`r_sp`(=`r_o6`) 68 과 맞습니다.
  - pcb 의 창 버퍼는 +16(64 B × 8), sp 버퍼는 +528(8 낱말), 창 수는 +560 입니다. 07 `machdep/sparc/thread.h` 의 pcb 는 앞 0x234 B 가 자리채움(plan 810)뿐입니다.
  - 신호 틀은 2,224 B = 창 64 + 낱말 넷(+64 신호 번호, +68 code, +72 scp, +76 쓰지 않음) + SDK `struct sigcontext` 2,144 B(+80)입니다. `sc_spbuf` 는 틀 +116, `sc_wbuf` 는 +240.
  - u 영역: utask +328 `uu_onstack`, +324 `uu_sigsp`, +312 `uu_sigonstack`, +64 `uu_signal[SIGILL]`; uthread +68 `uu_code`, +57 `uu_eosys`. proc +48 `p_pid`(short), +28·+32·+36 신호 가리개.
  - `_sigreturn` 의 가리개 상수는 0xfffefeff = ~(sigmask(SIGKILL)|sigmask(SIGSTOP)) 입니다(SIGCONT 없음; stage `kern_sig.c:113` 의 `cantmask` 와 다름). 사용자 주소 한계 비교는 `> 0xefffffff`(부호 없음), PSR 은 `PSR_ICC`(0x00f00000) 만 되돌림, 창 수 비교는 `nwindows` 와 부호 없는 `bcc` 입니다. `nwindows` 는 stage 머리 파일에 선언이 없습니다.
- **파일 단서**: x86 07 `machdep/i386/unix_signal.c` 에는 `sendsig`·`sigreturn`·`machine_exception` 이 함께 있고(x86 링크 차례도 `unix_signal.c` 다음 `unix_startup.c`), SPARC 에서 `_machine_exception` 은 §957 에서 `next_exception.c` 로 따로 받아들였습니다. 원래 나눔은 정해지지 않았으며, 이 탐침은 `_sendsig`·`_sigreturn` 두 함수만 다룹니다.
- **기준점**: 바탕은 `m3p987-stage`(manifest 31266606…, §987 기록 b9977233 의 입력)입니다. 지문 기준 `08_build/artifacts/m3p987/tools-post.txt`.

### 988.2 방법
1. **도구** `10_tools/reconstruction/m4_sparc_sgm.py` 와 시험 `test_m4_sparc_sgm.py` 를 새로 씁니다. §986 `m4_sparc_fbm.py` 를 단위 하나로 줄여 옮기고(F1 이음·꼴 묶음 없음), 차이를 `scratch/p988/sgm-vs-fbm.diff` 로 남겨 검토합니다. 앞 도구는 바꾸지 않습니다.
   - run `m4p988-sparc-pNN`, 스테이지 `08_build/runs/tools/m4p988-pNN-stage`(바탕 사본에 `src/machdep/sparc/unix_signal.c` 하나를 더함; 이름·자리는 가칭), `MAX_ITER = 12`, 지문 `08_build/artifacts/m4p988/pNN-tools-{pre,post}.txt`.
   - 컴파일 줄: fbm 과 같은 줄(x86 G1X 의 `machdep.c` 줄의 SPARC 꼴, 소스만 옮김), `-M` 과 컴파일 두 명령, EXPECT 하나.
   - **판정**(fbm 꼴):
     - 절은 정확히 `__text`(1,156 B) 와 보통 `__data`.
     - 텍스트 정의는 `_sendsig` 0·`_sigreturn` 788 이고 둘 다 외부. 외부 자료 정의는 없음, 국소 자료 기호는 적되 이미지 이름이면 안 됨.
     - `__data` 재배치 없음, 89 ≤ L ≤ 96, 바이트가 원본과 같음, 원본 나머지 [L, 96) 은 0.
     - 나머지 기호는 원본에 정의된 이름의 외부 미정의 또는 외부 COMMON. 외부 재배치가 국소를 가리키지 않고, 국소·흩어진 재배치 대상(switch 표 낱말 포함)은 그 절 안에 있음. 고정 자리의 맞춤.
     - L1(`__TEXT,__text` 0xf00aa484·`__DATA,__data` 0xf011bff8) OBJECT_MATCH 이고 두 함수 MATCH. `-M`·컴파일 stderr 는 빔.
   - `original_ok`: 두 함수의 이름·자리·이어짐·외부, 양 이웃(`_bfree` 0xf00aa474 가 앞의 유일한 기호, `_machine_exception` 이 0xf00aa908), 글 둘의 자리와 바이트, [0xf011c022, 0xf011c028)·[0xf011c051, 0xf011c058) 의 0, 자료 구간 안에 이미지 기호 없음, 텍스트·자료 절을 가리키는 낱말 없음.
2. **후보 글** `scratch/p988/iter/pNN/unix_signal.c` 는 원본 바이트에서 씁니다(D024·D237). x86 07 `unix_signal.c`(프로젝트 작성 글)의 짜임은 참고만 하고, SunOS 소스·컴파일러 소스는 보지 않습니다.
   - 머리 파일은 바꾸지 않습니다. pcb 앞부분(창 버퍼·sp 버퍼·창 수)과 신호 틀은 이 파일 안의 가칭 구조체로 적고, `current_thread()->pcb` 를 그 꼴로 바꿔 씁니다. `thread.h` 를 고치면 그 머리를 쓰는 다른 객체의 stab 이 바뀌기 때문입니다.
   - 외부 함수와 `nwindows` 는 K&R 선언으로 적습니다(`extern u_int nwindows;`, 부호 없음은 `bcc` 에서).
   - 바이트에서 읽은 짜임은 다음과 같습니다.
     - `setjmp` 가 있어 세 인자와 지역 넷(pcb, 틀, regs, oonstack)이 틀에 있습니다. `current_thread()` 는 매번 새로 읽습니다.
     - 나쁜 스택 처리는 if 몸통 안에 있습니다(`printf` 둘, `u_signal[SIGILL]`, 가리개 셋, `sig = sigmask(SIGILL)`, `psignal`, return).
     - 창 복사 고리는 sp 버퍼 대입이 `bcopy` 앞, 창 수가 0 이면 사용자 sp 의 창을 틀에 복사합니다. 그 뒤 `switch`, `scp`, `recover = 0`, `wbcnt = 0`, `r_sp`·`r_pc`·`r_npc = p + 4` 를 둡니다.
     - `_sigreturn` 은 `regs->r_o0` 을 sigcontext 로 보고 네 검사 뒤 `flush_user_windows()` 를 부릅니다. 창 고리는 미리 읽은 창 수 `j` 에 `i` 를 더해 씁니다.
3. **되풀이**: run 하나에 단위 하나. 비교를 두 번 해 바이트가 같아야 기록합니다. 지지되면 멈추고 결과를 여쭙니다. 12 번에 닿거나 같은 차이가 세 번 거듭 고쳐지지 않으면 멈추고 여쭙니다. 차이는 앞 진단 도구(`odiff` 꼴)로 보고, 필요하면 RTL 덤프 진단을 따로 계획합니다. 기록은 `09_validation/reconstruction/m4-sparc-sgm-988-20261207.json`(마지막 되풀이).
4. **검증**: 독립 검증 `scratch/p988/verify988.py` 를 둡니다. 프로젝트 도구 없이 원본·객체 Mach-O 를 직접 읽습니다(읽기는 verify986 의 것을 옮김).
   - 텍스트 낱말을 재배치 칸을 가려 맞대고, switch 표 재배치가 원래 칸을 가리키는지 봅니다.
   - 자료 바이트·0 나머지, 기호 목록을 봅니다.
   - 앞 검증기(D246) verify987 본문은 **56 / 58** 로 예측합니다. DECISIONS 에 D323 이 더해져 "D322 가 마지막 행" 검사(verify987 115 행)가 BAD, 새 도구 두 파일이 `10_tools` 에 생겨 git 검사(297 행)가 BAD 가 되기 때문입니다.

### 988.3 하지 않는 것
- 07 변경·받아들임(따로 사용자 결정), 링크·부팅, 커밋.
- `_machine_exception` 과의 파일 나눔·파일 이름을 정하는 것(가칭 `unix_signal.c`).
- `thread.h` 의 pcb 정의 변경(필요해지면 받아들임 때 따로 여쭘).
- SunOS·컴파일러 소스에 기댄 단정.

### 988.4 교차검토(codex, 988.1–988.3 코딩 전, 2026-12-07; gpt-6.1-sol, 읽기 전용) 판정
- **내 오류(먼저)**:
  - (1) 988.1 의 "0xf011bfd8 의 글, 끝 0xf011bff5" 는 NUL 자리입니다. 배타적 끝은 0xf011bff6 이고, 0xf011bff6–bff7 은 0 입니다(python). 둘째 sendsig 글의 "끝 0xf011c051" 은 배타적 끝이라 표기가 섞였습니다.
  - (2) 988.1 의 "텍스트를 가리키는 낱말 없음" 은 4 B 맞춘 낱말만 본 것입니다. 스캐너(`facts988b.py:42–44`)는 텍스트·자료만이 아니라 이미지의 모든 절을 가리키는지 봅니다.
  - (3) 988.2-2 의 짜임 설명이 줄임말이었습니다. `_sendsig` 의 성공 경로 앞머리 저장(`recover = &jb` 뒤 sc 의 onstack·mask·sp·pc·npc·psr·g1·o0·wbcnt 차례)과 `_sigreturn` 의 복원 저장(onstack·mask·sp·pc·npc·psr·g1·o0)을 빠뜨렸습니다.
  - (4) "`r_sp`·`r_pc`·`r_npc = p + 4`" 는 셋 모두 `p + 4` 로 읽힐 수 있습니다. 바르게는 sp = 틀, pc = p, npc = p + 4 입니다.
- **판정표**(주장 번호는 codex 회신 차례):

| # | codex 주장 | 내 검증 | 판정 |
|---|---|---|---|
| 1 | 앞 글 NUL 0xf011bff5, 배타 끝 0xf011bff6 | python: 길이 30, NUL 0xf011bff5, 끝 0xf011bff6, 사이 `000000` | ✅ 채택(내 오류 1) |
| 2 | 크기 788·368·1,156, 틀 144·104, 외부·이어짐 | `_calc.out:1`, `_dis.out` 첫 줄 `save` 둘, `_factsb.out` 기호 목록 | ✅ 사실 |
| 3 | 이웃 `_bfree`·`_machine_exception`, 소속은 재구성 결정 | `_factsb.out` 끝 줄, `next_exception.c:29` grep | ✅ 사실 |
| 4 | 부름 목록(printf·bcopy 두 번씩), 공통 둘, `_nwindows` 는 텍스트 낱말 | `_dis.out` call 아홉 자리 열람, `_facts.out` 공통 줄 | ✅ 사실 |
| 5 | switch 표: 4·7·8·10·11 → 0xf00aa730, 5·6·9 → 0xf00aa750 | `_dis.out` 0xf00aa6ec–0xf00aa754, `_calc.out` 표 줄 | ✅ 사실 |
| 6 | 글 둘의 길이·0 틈, L 89–96 | `_factsb.out` string 줄, gap words, `_calc.out:2` | ✅ 사실 |
| 7 | 자료 구간 검사는 맞춘 낱말, 모든 절을 봄 | `facts988b.py:42–44` 열람 | ✅ 채택(내 오류 2) |
| 8 | trap.c SCCS 구간, `_do_unaligned` 참조, 소유는 추론 | §962 기록 `sccs_groups[8]` 출력, `_factsb.out` | ✅ 사실(계획이 이미 단서로 적음) |
| 9 | `_prom_*` 둘은 오탐 | 0xf00affc8–0xf00b00b4 풀이 열람(이 세션) | ✅ 사실 |
| 10 | thread +40 pcb, +116 recover | `kern/thread.h:87–163` 열람, `_calc.out` | ✅ 사실 |
| 11 | USER_REGS 는 `int *` 라 `struct regs *` 로 바꿀 때 형 변환 필요 | stage `machdep/sparc/thread.h:60–65` 열람 | ✅ 채택(후보에 형 변환) |
| 12 | pcb 배치는 해석, `_nwindows` 초기값 8 | python 낱말 `00000008`, `locore.s:1089–1091` 열람 | ✅ 사실(가칭으로 적음) |
| 13 | 틀 셈 맞음, sigcontext 배열은 31 그대로, +76 쓰지 않음 | `_calc.out:3–4`, SDK `signal.h` 열람 | ✅ 사실 |
| 14 | u·proc 자리, +28·+32·+36 = sigmask·sigignore·sigcatch | `proc.h:321–328` 열람(p_sig, p_sigmask, p_sigignore, p_sigcatch 차례) | ✅ 사실 |
| 15 | 가리개·한계·PSR 상수, `cantmask` 를 쓰면 안 됨 | `_calc.out`, `kern_sig.c:109–113` 열람 | ✅ 사실 |
| 16 | x86 파일의 세 함수, G1X 364–367 의 unix_signal 다음 unix_startup, 핀 | `m3p809-g1x.cmd:364–367` grep, sha 출력(31266606·b9977233) | ✅ 사실 |
| 17 | 넘침 자리는 맞고 setjmp 탓은 추론 | `_dis.out` 0xf00aa488–0xf00aa510 | ⚖️ 부분: 관찰만 사실로, 까닭은 단서로 적음 |
| 18 | 다른 스택 고르기와 나쁜 조건을 뼈대에 분명히 | `_dis.out` 0xf00aa4b4–0xf00aa548 | ✅ 채택 |
| 19 | 나쁜 경로에서 `sig = sigmask(SIGILL)` 저장은 가리개 셋 뒤 | `_dis.out` 0xf00aa5c8–0xf00aa5d0 | ✅ 채택(p01 은 바이트 차례대로 씀) |
| 20 | 성공 경로 앞머리 저장 차례 | `_dis.out` 0xf00aa5e4–0xf00aa648 | ✅ 채택(내 오류 3) |
| 21 | 고리 읽기 맞음, signo 저장은 고리 뒤·창 0 복사 앞 | `_dis.out` 0xf00aa694–0xf00aa6c0 | ✅ 사실 |
| 22 | 끝 저장은 sp = 틀, pc = p, npc = p + 4 | `_dis.out` 0xf00aa778–0xf00aa78c | ✅ 채택(내 오류 4) |
| 23 | `_sigreturn` 의 네 검사 뒤에 flush, copyin 없이 직접 읽음 | `_dis.out` 0xf00aa7a8–0xf00aa7ec | ✅ 사실 |
| 24 | `_sigreturn` 복원 저장을 뼈대에 | `_dis.out` 0xf00aa7f0–0xf00aa864 | ✅ 채택(내 오류 3) |
| 25 | `j` 는 목적지 첨자에만 쓰고, 끝의 합은 `pcb` 를 다시 읽음 | `_dis.out` 0xf00aa888·0xf00aa8d8 | ✅ 채택 |
| 26 | 창이 많으면 wbcnt = 0 뒤에도 eosys 를 둠(일찍 돌아가지 않음) | `_dis.out` 0xf00aa8ec–0xf00aa8fc, `user.h:335–338` | ✅ 사실 |
| 27 | fbm 의 want_ptrs·gates·data_check 는 빈 목록으로 그대로 됨(89·96 통과, 88·97 실패) | 새 시험 `test_m4_sparc_sgm.py` 에 같은 경우를 넣어 직접 확인할 것 | ⚠️ 미확인 → 시험으로 확인 |
| 28 | 텍스트의 국소 VANILLA 표 재배치는 그대로 됨, 표는 data `ptrs` 에 넣지 않음 | `m4_sparc_fbm.py:141–173` 열람(이 세션) | ✅ 사실 |
| 29 | 대상 안쪽 검사만으로는 부족하나 L1 의 낱말 비교와 합치면 됨; 검증기에서 표 칸을 따로 확인 | fbm `gates`·`judge` 열람 | ✅ 채택(verify988 에서 표 여덟 칸을 원본 칸과 맞댐) |
| 30 | MH_OBJECT·빅엔디언·이름 유일·미정의 값 0·다른 절 정의 없음·`LIST_KEYS` 유지 | `m4_sparc_fbm.py:72,193–228` 열람 | ✅ 채택 |
| 31 | `judge` 는 단위 하나에 바꿀 것 없음 | `m4_sparc_fbm.py:271–299` 열람 | ✅ 사실 |
| 32 | FORMS 를 없애면 부르는 곳(`concat_f1`·`cand_texts_ok`·`forms_of`·출력 칸)도 없애야 함 | `m4_sparc_fbm.py` 열람(이 세션 전체) | ✅ 채택 |
| 33 | 핀·manifest 계획 번호·경로·도구 이름·`original_ok` 의 고정값을 바꿔야 함 | 같은 열람 | ✅ 채택 |
| 34 | 명령·run 장부는 단위 하나로 됨, `run_ok` 와 컴파일 성공을 나눠 둠 | `m4_sparc_fbm.py:93–117,394–432` 열람 | ✅ 사실 |
| 35 | verify987 은 지금 57/58(115 행만 BAD), 새 도구 뒤 56/58 | 지금 돌림: `scratch/p988/_verify987-now.out` 57/58, BAD 는 D322 행 하나 | ✅ 사실 |
| 36 | `machine/reg.h`·`sys/signal.h` 경로와 `KERNEL_PRIVATE`·`_NEXT_SOURCE` | stage `bsd/machine/reg.h`, `bsd/sparc/reg.h:9–16`, `sys/signal.h:32–35`, `bsd/machine/signal.h` 열람, 컴파일 줄의 -D | ✅ 사실 |
| 37 | `extern u_int nwindows;` 는 후보일 뿐, extern 유지 | `types.h:90`, `_dis.out` 0xf00aa868–0xf00aa878 | ✅ 사실 |
| 38 | 커널 `label_t`(두 낱말) 사용, `_setjmp` 은 두 낱말 저장 | python `_setjmp` = 0xf0096d54, 풀이 `st %o7,[%o0]`·`st %sp,[%o0+4]`, `label_t.h` 열람 | ✅ 채택 |
| 39 | `-traditional-cpp` 그대로, 빈 stderr 는 선언 검증이 아님 → 외부 함수는 K&R 선언 | 컴파일 줄 열람 | ✅ 채택(988.2 그대로) |

- **고친 것**(988.2 에 덧붙임, 코딩은 이것을 따름):
  - **도구**: fbm 에서 `FORMS`·`concat_f1`·`cand_texts_ok`·`forms_of` 와 꼴 칸을 없앱니다. 핀(바탕 `m3p987-stage`·`REC987`·지문 기준), manifest 계획 번호 988, 경로, 도구 이름, `original_ok` 의 고정값을 바꿉니다. `want_ptrs` 의 두 값 꼴과 `LIST_KEYS`·`judge`·`gates`·`data_check`·`reloc_targets` 는 그대로 둡니다. 시험에 L 88·89·96·97 과 빈 포인터 목록을 넣습니다(주장 27).
  - **`original_ok` 의 자료 낱말 검사**: "이미지의 어느 절도 가리키지 않는 맞춘 낱말"로 적습니다(주장 7).
  - **후보 뼈대**(바이트 차례, 주장 18–26):
    - `pcb = current_thread()->pcb;` 뒤에 flush 를 부르고, `oonstack = u.u_onstack;` 와 `regs = (struct regs *)USER_REGS(current_thread());` 를 둡니다.
    - 다른 스택은 `if (!u.u_onstack && (u.u_sigonstack & sigmask(sig))) { u.u_onstack = 1; fp = (틀 *)u.u_sigsp - 1; } else fp = (틀 *)regs->r_sp - 1;` 입니다.
    - `if (((int)fp & 7) || (u_int)fp > 0xefffffff || setjmp(&jb)) { … return; }` 의 몸통은 printf 둘, `u.u_signal[SIGILL] = SIG_DFL`, 가리개 셋(sigignore·sigcatch·sigmask), `sig = sigmask(SIGILL)`, `psignal(u.u_procp, SIGILL)` 차례입니다.
    - 성공 경로는 `current_thread()->recover = (vm_offset_t)&jb;` 와 sc 아홉 칸을 차례로 씁니다. 고리는 spbuf 대입 뒤 `bcopy` 입니다. 이어서 `fp->signo = sig;`, 창 수가 0 이면 사용자 sp 의 창을 복사, `switch`, `fp->scp = &fp->sc;`, `recover = 0`, `pcb->wbcnt = 0`, sp·pc·npc 를 둡니다.
    - `_sigreturn` 은 네 검사 뒤 `flush_user_windows()`, 복원 여덟을 차례로 둡니다. `if ((u_int)scp->sc_wbcnt` 이 `nwindows` 보다 작으면 `j = pcb->wbcnt;` 를 읽고 고리를 돈 뒤 `pcb->wbcnt += scp->sc_wbcnt;`, 아니면 `pcb->wbcnt = 0;` 입니다. 끝에 `u.u_eosys = JUSTRETURN;` 을 둡니다.
    - 형 변환 `(struct regs *)USER_REGS(…)` 를 쓰고 `label_t jb` 를 둡니다(주장 11·38).
  - **verify988**: switch 표 여덟 칸의 재배치가 원본 칸(0xf00aa730·0xf00aa750)을 가리키는지 따로 봅니다(주장 29).

### 988.5 결과(2026-12-07; 07 불변, 실기는 컴파일만, 되풀이 5 / 12; 기록 `09_validation/reconstruction/m4-sparc-sgm-988-20261207.json` c7b388e8)
- **내 오류(먼저)**: (5) verify988 의 "p05 와 p01 의 차이" 검사를 두 번 잘못 짰습니다.
  - 처음에는 difflib 가 두 문장의 자리 바꿈을 어느 줄의 옮김으로 나타낼지를 한쪽으로만 기대했습니다.
  - 고친 뒤에도 주석 안의 "register " 낱말까지 세었습니다.
  - 둘 다 줄 비교와 선언 줄만 세는 꼴로 고쳤습니다. 보존본은 `scratch/p988/verify988.py.bak-1` 입니다.
- **도구** `10_tools/reconstruction/m4_sparc_sgm.py`(381 줄, 5414ef5c), 시험 `test_m4_sparc_sgm.py` 7 OK(`scratch/p988/test_sgm.out`; L 88·97 거짓, 89·96 참, 원본 검사 참, 바꾼 원본 거짓).
  - 988.2 의 "fbm 을 옮겨 줄임" 대신, fbm 의 `gates`·`data_check`·`judge`·`want_places`·`reloc_targets` 를 단위 하나에 빌려 씁니다. 부를 때만 `FBM.U` 에 단위를 넣었다가 뺍니다. fbm 파일은 바뀌지 않았고, 시험이 넣고 뺌을 확인합니다.
  - fbm 과의 차이는 `scratch/p988/sgm-vs-fbm.diff`(468 줄)에 남겼습니다.
- **되풀이**(run 은 모두 RUN 2 줄이 0, 지문 앞 = 뒤 = §987 뒤):

| 되풀이 | 바꾼 것 | 결과 |
|---|---|---|
| p01 | 988.4 의 뼈대 그대로 | gate. 텍스트 1,140 B(원본 1,156). 틀 −136, 지역 변수 넷과 `i` 가 선언 차례로 fp−20 부터 4 B 씩. `_sigreturn` 92 낱말은 가린 비교로 모두 같음(자리만 밀림) |
| p02 | 빈칸 자리에 쓰지 않는 지역 변수 셋, `register int i` | 틀 −144·자리 −20/−28/−36/−44 맞음. 그러나 원본은 쓸 때마다 틀에서 다시 읽고(reload 꼴) p02 는 레지스터에 둠. 1,136 B |
| p03 | p01 에서 다섯 지역 변수를 `register` 로(빈칸 변수 없음) | 자리·고리(48 낱말) 맞음, 1,152 B. 앞머리 `u_onstack` 읽기가 한 번(원본 두 번) |
| p04 | p03 에서 `oonstack` 만 보통 변수로 | 1,156 B, `_sigreturn` MATCH. `_sendsig` 4 B(세 명령의 %o1·%o2 바뀜) |
| p05 | p04 에서 `regs = …` 를 `oonstack = …` 앞으로 | **supported** |

  - 읽음(해석): setjmp 를 부르는 함수에서 보통 지역 변수는 처음부터 틀에 놓입니다(p01 의 차례대로 4 B 씩). `register` 지역 변수 가운데 setjmp 를 가로질러 사는 것은 reload 의 8 B 칸(빅엔디안이라 +4 자리)에 놓여 쓸 때마다 다시 읽힙니다(p03–p05). 이것은 이 컴파일러에서 관찰한 꼴이며, 컴파일러 소스로 확인한 것은 아닙니다. p02 의 "쓰지 않는 변수" 가설은 p03 에서 버렸습니다.
- **p05 판정**(`compare` 두 번이 바이트로 같음: `scratch/p988/cmp-p05-1.json` = `-2.json`, 출력 글도 같음):
  - 전역 검사 다섯 참, run 참. 절은 `__text` 1,156·`__data` 89(재배치 0).
  - 텍스트 정의는 `_sendsig` 0·`_sigreturn` 788 이고 외부 자료 정의는 없습니다. 미정의는 `_active_threads`·`_active_u`·`_bcopy`·`_copyin`·`_flush_user_windows`·`_flush_user_windows_to_stack`·`_nwindows`·`_printf`·`_psignal`·`_setjmp`, COMMON 은 `_master_cpu`(stage `kern/cpu_number.h:61` 의 임시 정의(plan 400) 탓이며, 원본 이름이라 관문은 통과).
  - L1 OBJECT_MATCH, 두 함수 MATCH, 자료 검사 참, stderr 빔. 객체 81db34dd, 후보 `scratch/p988/iter/p05/unix_signal.c` 86f185db(162 줄).
- **독립 검증** `scratch/p988/verify988.py`(34f3f211; 프로젝트 도구 없음) **24 / 24**(`scratch/p988/_verify988.out`):
  - 기록, run p01–p05·지문, 스테이지(916 + 1), p05 와 p01 의 차이(선언 넷의 `register` 와 두 문장 차례뿐).
  - 원본: 함수·이웃·switch 표·자료 글·0 틈.
  - 객체: 절·정의·국소 이름·나머지 기호, 텍스트 재배치 평가·바깥 바이트 같음, switch 표의 국소 VANILLA 여덟이 원본 칸 0xf00aa730·0xf00aa750 을 가리킴, 자료 89 B 같음·나머지 0.
  - 문서, git.
- **앞 검증기**(D246) verify987 본문 **56 / 58**(`scratch/p988/_verify987-after988.out`): BAD 는 988.2-4 에서 예측한 둘(D322 가 마지막 행이 아님, git 의 새 도구 두 파일)뿐입니다.
- **남은 것**: 07 반영은 하지 않았습니다(사용자 결정). 반영 때 정할 일은 다음과 같습니다.
  - 파일 이름과 자리(가칭 `machdep/sparc/unix_signal.c`).
  - `_machine_exception` 과의 나눔.
  - 파일 안의 가칭 pcb·틀 구조체를 그대로 둘지, `thread.h` 를 고칠지(고치면 다른 객체의 stab 이 바뀜).
  - COMMON `_master_cpu` 가 이 객체에 생기는 점(전체 링크 차례에는 영향이 없을 수 있으나 따로 볼 것).
  - 커밋은 하지 않았습니다.

## 989. M4-SPARC-59 — D324 반영: sendsig 후보(§988 p05) `unix_signal.c` 를 SPARC 덮어쓰기 새 파일로, 264 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-07; 실기는 컴파일만, 07 본 트리 불변; §987 꼴, 단위 하나)

### 989.1 사실(python; `scratch/p989/facts989.py` → `_facts.out`, 예측 셈 `scratch/p989/calc989.py` → `_calc.out`)
- **받아들일 글**(D324): `scratch/p988/iter/p05/unix_signal.c` 86f185db(162 줄, 4,840 B, ASCII, 줄 끝 공백 없음, 모드 664). 기록의 `source_sha256` 와 같습니다.
  - 머리 주석은 "Written for this project from the original SPARC mach_kernel bytes (plan 988, D024, D237, D323)" 와 두 함수·자료 구간, 가칭 이름 표시입니다. §979·§981·§987 처럼 07 글은 p05 바이트 그대로 두고(객체·stab 줄 번호가 탐침과 같게 유지), 받아들인 사실은 PROVENANCE 에 적습니다.
  - 탐침 객체 `08_build/runs/m4p988-sparc-p05/out/P988p05__G__unix_signal.o` 81db34dd: `__text` 1,156(재배치 89)·`__data` 89(0), `__bss` 없음, stab 730, COMMON `_master_cpu`(크기 8).
  - 탐침 로그(명령 00–01): `-M` stdout 3,268 B, 컴파일 stdout 0 B, stderr 둘 다 0 B.
  - 기록 `09_validation/reconstruction/m4-sparc-sgm-988-20261207.json`(c7b388e8; plan 988, decision `['D323']`, iteration p05, 'supported'). 탐침 명령 `08_build/runs/tools/m4p988-sparc-p05.cmd`(bf6a5d4c), 지문 `08_build/artifacts/m4p988/p05-tools-post.txt`(= m3p987 tools-post).
- **원본 범위**: 텍스트 [0xf00aa484, 0xf00aa908) 1,156 B(`_sendsig` 788·`_sigreturn` 368), 자료 0xf011bff8 89 B(글 둘; 원본 [0xf011c051, 0xf011c058) 7 B 는 0).
- **탐침 경로 = 받아들임 경로**: §988 은 `m3p987-stage` 사본의 `src/machdep/sparc/unix_signal.c` 에 두고 컴파일했습니다(`m4_sparc_sgm.U['unix_signal']['rel']`).
- **07 자리**: `07_kernel/v183.34/sparc/src/machdep/sparc/unix_signal.c`.
  - common 덮어쓰기·07 본 트리의 같은 경로는 없습니다. 07 본 트리에는 x86 `07_kernel/src/machdep/i386/unix_signal.c` 만 있습니다(PROVENANCE 행 하나).
  - 디렉터리에는 열여덟 개가 있습니다(`APM.c`·`ast.h`·`intr_iom.c`·`kern_softint.c`·`locore.s`·`mach_param.h`·`machdep.c`·`machspl.h`·`midasm.s`·`miniMonMachdep.c`·`next_exception.c`·`next_table.c`·`pmap.h`·`thread.h`·`time_stamp.h`·`unix_startup.c`·`xpr.h`·`zsasm.s`).
  - SPARC·common 덮어쓰기에서 `p988_`·`sendsig`·`sigreturn` 을 grep 하면 주석 두 곳뿐입니다(`sparc/src/machdep/sparc/thread.h:4`, `sparc/src/bsd/sparc/reg.h:5`).
  - `m3p987-stage` 에서 `sendsig(`·`sigreturn(` 정의는 x86 `src/machdep/i386/unix_signal.c` 뿐이며, `m3p987-cc` 명령에는 `unix_signal` 이 0 번 나옵니다.
- **바탕 run** `m3p987-cc`: RUN 526·EXPECT 264, 마지막 `V987__S4_032__s24.o`, cmd 0cc3b691, 주석 줄 1. DONE `m3p987-cc 526`, FAILED 없음. 264 객체 가운데 112 개가 COMMON `_master_cpu` 를 가집니다(새 객체만의 일이 아님).
- **스테이지** `m3p987-stage`: 916, `replaced` 73·`added` 34, 사전 검사 12, manifest 31266606. **관문** 79(모두 참, plan 987, 끝 `sparc981`).
- **`stage_sparc.py`** 4,029 줄(3d4a8594), `SPARC_C` 73(끝 `s24.c` 987), 허용 계획 66 개(끝 979·981·987).
  - 바뀔 옛 줄 다섯: 352(`SPARC_C` 끝), 2420(`ts`), 2421(`pre`), 3824(관문 사슬 끝), 4012(허용 계획).
  - 더할 자리: 머리 설명 231 줄 뒤(§987 문단 끝), `FB987` 2018 줄 뒤, `def cmd_cmd` 3685 줄 앞(`precheck_987` 뒤).
  - 시험 파일 4,336 줄, 시험 89(dbe0234c).
- **문서**: PROVENANCE 1,371 행(48a4b818), MODIFICATIONS 906 줄(2c088638), README 줄바꿈 60·항목 61(5c5f6c51; 46 번째 항목 끝이 §987 문장 "`--plan 987` 부터 스테이징됩니다."). README 에 `unix_signal` 0 번.
- **M4 장부** 442(OBJECT_MATCH 417·CODE_BSS_INFERRED 25; 기록 987 b9977233, accepted 참).
- **아직 없는 것**: `m3p989-cc`·`m3p989-stage`·`08_build/artifacts/m3p989`·`08_build/runs/LOCK`·새 도구 `m4_sparc_sgadopt.py`. Git HEAD `da43718ec`.
- **앞 검증기 기준점**(D246): `scratch/p988/_verify988.out` 24 / 24.
- **예측 셈**(python):
  - 스테이지 917·`added` 35·사전 검사 3, 관문 80(새 `sparc987`).
  - RUN 528·EXPECT 265(새 줄 자리 526·527), 새 열쇠 S4_033.
  - 장부 444 = OBJECT_MATCH 419 + CBI 25(`_sendsig`·`_sigreturn` OBJECT_MATCH).
  - `SPARC_C` 74, 허용 계획 67, 시험 90, 회귀 106, PROVENANCE 1,372·MODIFICATIONS 907.
  - README 앞 토큰 49(§987 의 44 + §987 새 다섯)·새 토큰 둘(`sparc/src/machdep/sparc/unix_signal.c`·`--plan 989`).

### 989.2 방법(§987 꼴, 단위 하나; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_sgadopt.py`)
1. **07 기록**(`scratch/p989/write989.py`; 단정을 모두 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 = p05 바이트 그대로(모드 644).
   - PROVENANCE 한 행(7 칸) `authored`: D024(참고 글 없음; 07 x86 `unix_signal.c` 는 배열만 참고했다는 머리 주석의 말 그대로), SPARC 전용 새 파일, D237·D323·D324; 출처 칸 `(none; written from the original bytes)`; 파일 이름·자리, 파일 안의 가칭 구조체 `struct p988_pcb`·`struct p988_sigframe`·필드·변수 이름은 가칭이고 `thread.h` 의 자리표 pcb 는 바꾸지 않음; 범위(위 989.1); `_machine_exception`(§957 `next_exception.c`)과 같은 원본 파일이었는지는 정하지 않음; COMMON `_master_cpu` 는 stage `kern/cpu_number.h` 의 잠정 정의에서 옴; 파일 SHA; 기록 둘(§988 기록·§989 기록).
   - MODIFICATIONS 한 행(`| 2026-12-07 | `, `plan 989 (D323, D324)`, 근거 칸 §988 기록).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 60 그대로; 새 경로·`--plan 989` 각 한 번; 앞 토큰 49 개는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯):
   - 머리 설명 §989 문단, `SPARC_C` 한 항목(989).
   - 상수 `STAGE_987`·`STAGE_987_SHA`(31266606…)·`SG989 = {경로: SHA}`.
   - `precheck_989`(`precheck_987` 꼴, 항목 1 × 3 = 3).
   - 사슬 `ts`·`pre`(맨 앞), 관문 `(987, STAGE_987)`(80, 새 `sparc987`, 조건 `PLAN >= 989`), 허용 계획 989.
   - 시험 `test_precheck_989`(89 → 90; `test_precheck_987` 를 옮겨 이름·상수를 바꾸고, 파일 하나와 사전 검사 3 을 보며, 변형 고정 글은 그 파일에서 한 번만 나오는 줄을 python 으로 골라 씀).
   - 고치기 스크립트 `scratch/p989/edit_stage989.py` 는 difflib 로 바뀐 옛 줄이 [352, 2420, 2421, 3824, 4012] 임을 단정합니다.
3. **스테이지** `m3p989-stage` 예측 917·`replaced` 73·`added` 35, 사전 검사 3. 탐침 스테이지 `m4p988-p05-stage` 와 파일 목록·내용이 같아야 합니다(검증기에서 확인). **관문** 80.
4. **명령** `m3p989-cc`:
   - `m3p987-cc` 줄(`V987__` → `V989__`, 출력 낱말만) 다음에 §988 p05 의 두 줄(`-M`·컴파일)을 붙입니다. `-M` 은 그대로이고, 컴파일 줄은 출력만 `P988p05__G__unix_signal.o` → `V989__S4_033__unix_signal.o` 로 바꿉니다.
   - 탐침 줄은 `m4_sparc_sgm.commands('05')` 로 만들고, 얼린 `m4p988-sparc-p05.cmd` 와 같음을 단정합니다. RUN 528·EXPECT 265.
5. **실기** `scratch/p989/run989.sh`(`run987.sh` 꼴; 바꿀 자리 수는 줄마다 확인하고 단정). 돌리기 전 LOCK·gnfsd. 지문 기준 `08_build/artifacts/m4p988/p05-tools-post.txt`.
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-sg-adopt-20261207.json`). 새 도구는 `m4_sparc_fbadopt.py` 를 바탕으로 단위 하나·판정을 `m4_sparc_sgm` 것(`original_ok`·`gates`·`data_check`·`want_places`·`judge`; 재배치 대상은 `m4_sparc_fbm.reloc_targets`)으로 씁니다. 차이는 `scratch/p989/sgadopt-vs-fbadopt.diff` 로 남기고 앞 도구는 바꾸지 않습니다.
   - 264 객체가 `m3p987-cc` 와 파일째 같고, 명령 0–525 의 상태·로그가 같아야 합니다.
   - 새 객체(명령 526·527, 탐침 로그 00·01):
     - 코드 뷰가 §988 p05 탐침 객체와 같아야 합니다(판정 조건; 파일째 같음과 stab 은 기록만).
     - `-M`·컴파일 로그가 탐침 로그와 바이트째 같고 stderr 는 비어야 합니다.
     - `m4_sparc_sgm` 판정으로 'supported'.
   - 07 파일(= p05 바이트), PROVENANCE·MODIFICATIONS 행, README 문장, D323·D324 행, 스테이지·관문을 봅니다.
   - **M4 장부** 442 → 444(OBJECT_MATCH 419·CBI 25).
7. **시험·회귀·검증**
   - **시험** `test_m4_sparc_sgadopt.py`(§987 시험 꼴; 음성 사례: 탐침 줄 수, 다른 되풀이(p04) 줄, 출력 이름, 바탕 끝 이름).
   - **회귀**: 105 + §987 반영 비교 = 106. `scratch/p987/regress.py` 를 `scratch/p989/regress.py` 로 옮기고 새 일 `('m4_sparc_fbadopt.py', 'compare', 987)`, 출력 `scratch/p989/re%d.json`, 기준 `scratch/p987/re%d.json`(새 일은 기록). plan 925 예외는 문서 넷이 §987 기준과 모두 다르고 지금 파일과 같아야 예측대로입니다(07 기록을 쓴 뒤 돌림). 도구 칸 차이는 `stage_sparc.py` 만 허용합니다. `ALL True 106` 이 아니면 종료 1 입니다.
   - **독립 검증** `scratch/p989/verify989.py`: verify988 의 Mach-O 읽기·재배치 평가를 옮기고 프로젝트 도구는 쓰지 않습니다. 반영 객체의 텍스트 재배치 값을 원본 자리에서 풀어 맞대고(switch 표 여덟 칸 포함), 자료 89 B, 문서·스테이지(= 탐침 스테이지)·관문·명령·바탕 객체·로그·기록·장부를 봅니다.
   - **앞 검증기**(D246) verify988 본문 예측: "DECISIONS: one D323 row, last"(D324 가 더해짐), plan 검사는 그대로 참, git 검사(07 에 새 파일·문서 변경 그대로지만 새 파일 하나 더, 10_tools 에 새 도구 둘 더)가 BAD, **22 / 24**. 기록 988·탐침 run·`m3p987-stage` 는 바뀌지 않으므로 나머지는 참으로 남는다고 봅니다(실행으로 확인).

### 989.3 하지 않는 것
링크·부팅·커밋은 하지 않습니다. `thread.h`·`next_exception.c`·다른 SPARC 파일, 앞 기록·도구·검증기, `m4_sparc_sgm.py`·`m4_sparc_fbm.py` 는 건드리지 않습니다. p05 글은 한 바이트도 바꾸지 않습니다. `_machine_exception` 과의 파일 나눔은 정하지 않습니다. STATUS 는 보관·커밋 때 고칩니다.

### 989.4 교차검토(codex, 989.1–989.3 코딩 전, 2026-12-07; gpt-6.1-sol, 읽기 전용) 판정
- 회신은 주장 52 개였고, 모두 제가 이 세션에서 연 파일이나 돌린 명령으로 확인했습니다. 기각한 주장은 없습니다.
  - 사실 주장은 `scratch/p989/_facts.out`·`_calc.out` 과 맞댔습니다(제 실행).
  - 새 주장은 `scratch/p989/_codexcheck.out`(python)과 verify988 재실행 `scratch/p989/_verify988-now.out` 으로 확인했습니다.
- **내 오류(먼저)**:
  - (1) 989.1 의 "관문 79(… 끝 `sparc981`)" 는 모호합니다. `sparc981` 은 마지막 **SPARC** 관문이고, JSON 차례의 마지막은 `m68k848` 입니다(`_codexcheck.out`: 79, last m68k848, last sparc sparc981). 새 관문 `sparc987` 도 SPARC 사슬 끝에 붙습니다.
  - (2) 989.3 의 "앞 … 도구 … 는 건드리지 않습니다" 는 989.2-2 의 `stage_sparc.py`·`test_stage_sparc.py` 더하기와 글자 그대로 어긋납니다. 이 둘은 989.2-2 에 적은 더하기만 예외입니다.
  - (3) 앞 검증기 기준점: D324 를 적었으므로 verify988 은 지금 **23 / 24** 입니다(BAD 는 "D323 last" 하나; `_verify988-now.out`). 반영 뒤 예측 22 / 24(BAD: `verify988.py:234` D323 last, `:245` git)는 그대로입니다. `:232` plan 검사는 참으로 남습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1–19·21–28: 후보·탐침 객체·로그·기록·경로·디렉터리·grep·바탕 run·COMMON 112·스테이지·관문 79·도구·문서·장부·없는 것 | `_facts.out`(facts989.py 세 부분, 제 실행), `_codexcheck.out` | ✅ 사실 |
| 20: `sparc981` 은 마지막 SPARC 관문이고 JSON 끝은 `m68k848` | `_codexcheck.out` 첫 줄 | ✅ 채택: 내 오류 (1) |
| 29: verify988 지금 23 / 24(D324 가 마지막) | verify988 재실행 `_verify988-now.out`: BAD 하나, 23/24 | ✅ 채택: 내 오류 (3) |
| 30–35: 예측 917/35/3·관문 80·RUN 528/EXPECT 265·S4_033·장부 444·74/67/90/1,372/907·README 49 + 2 | `_calc.out`(calc989.py) | ✅ 사실 |
| 36–37: 쓰기·고치기 방법이 §987 안전장치를 잇는다 | `scratch/p987/write987.py`·`edit_stage987.py` 이 세션에서 열람 | ✅ 사실 |
| 38: sgm 의 `gates`·`data_check`·`judge`·`want_places` 는 단위 인수가 없으니 fbadopt 호출을 그대로 옮기면 틀림 | `m4_sparc_sgm.py:106–121` 열람(`_codexcheck.out` 38) | ✅ 채택: 새 도구는 sgm 의 인수 꼴로 부름 |
| 39: 함수 기록에 `data_sections` 를 남길 것 | `m4_sparc_fbadopt.py:285`, `m4_sparc_sgm.py` compare_unit 열람 | ✅ 채택 |
| 40: 탐침 로그 자리는 00·01(fbadopt 의 `PROBE_J` 는 1 부터) | `m4_sparc_fbadopt.py:45`·sgm `U` 단위 하나 열람 | ✅ 사실(989.2 그대로) |
| 41: 회귀 106 | `scratch/p987/regress.py` 열람(105 단정) | ✅ 사실 |
| 42: 회귀 스크립트의 p981 기준 두 곳(`:94` re925, `:105` ref_p)을 p987 로, 출력 `:86` 을 p989 로; 전체 치환은 안 됨 | `_codexcheck.out` 42–44 줄 | ✅ 채택: 자리마다 개수를 단정하며 바꿈 |
| 43–44: plan 925·929 예외와 도구 칸 규칙(932–934 는 없음) 유지 | `regress.py:56`·`:92`·`:99`·`:109` 열람 | ✅ 사실 |
| 45: 반영 뒤 verify988 22 / 24(`:234`·`:245`) | `verify988.py:232/234/245` 열람 | ✅ 사실(실행으로 다시 확인) |
| 46: verify988 은 종료 상태로 실패를 알리지 않음 | `verify988.py` 에 `sys.exit` 0 번, `:246` 은 셈 출력 | ✅ 사실: BAD 줄과 끝 셈으로 판정(§987.4 58 번과 같음) |
| 47: verify989 는 verify987 의 반영 검사(07 파일·PROVENANCE·MODIFICATIONS·README·스테이지·관문·명령·바탕·장부)를 이어야 함 | `scratch/p987/verify987.py:85–125` 이 세션에서 열람 | ✅ 채택: verify989 = verify987 의 반영 검사 + verify988 의 재배치 평가 |
| 48: 264 객체를 바꿀 경로 없음(실제 같음은 빌드 뒤 확인) | 바탕 명령 `unix_signal` 0 번(`_facts.out`) | ✅ 사실 |
| 49: 바탕 객체 어디에도 `_sendsig`·`_sigreturn` 정의 없음 | `_codexcheck.out` 49: 264 개 가운데 0 | ✅ 사실 |
| 50: 첫 계획 989 로 앞 계획 스테이지는 이 경로를 건너뜀 | `stage_sparc.py:2365`·`:3826–3828` 열람 | ✅ 사실(시험 `test_precheck_989` 로도 확인) |
| 51: 989.3 의 "도구 불변" 예외 | 계획 2038 줄 | ✅ 채택: 내 오류 (2) |
| 52: 989.3 의 나머지는 D324 와 맞음 | `02_plan/DECISIONS.md` D324 행(제가 씀) | ✅ 사실 |

### 989.5 결과(2026-12-07; 받아들임, 실기는 컴파일만; 기록 `09_validation/reconstruction/m4-sparc-sg-adopt-20261207.json` 5813c8f5)
- **내 오류(먼저)**: (4) `run989.sh` 를 `run987.sh` 에서 치환으로 만들 때, 머리 주석을 먼저 바꾼 뒤 `m3p987` → `m3p989` 를 일괄 바꾸어 "the 264 m3p987-cc objects" 가 "m3p989-cc" 로 잘못 바뀌었습니다. 주석 한 곳이고 명령에는 영향이 없으며, 실행 전에 고쳤습니다(개수 단정).
- **07**(`scratch/p989/write989.py`; 보존본 `scratch/p989/*.before989`):
  - `07_kernel/v183.34/sparc/src/machdep/sparc/unix_signal.c` = p05 바이트 그대로(86f185db, 모드 644).
  - PROVENANCE 1,372 행(4d259030), MODIFICATIONS 907 줄(69c6e99e), README 46 번째 항목 끝 한 문장(852d15e6, 줄바꿈 60).
- **도구**:
  - `stage_sparc.py` 4,054 줄(a23beb74): 바뀐 옛 줄은 [352, 2420, 2421, 3824, 4012] 다섯입니다(difflib 단정; 보존본 `scratch/p989/stage_sparc.before989.py`).
  - `test_stage_sparc.py` 4,409 줄(70141f10): 시험 90 OK(`scratch/p989/test_stage.out`).
  - 새 도구 `m4_sparc_sgadopt.py`(355 줄, 0a084d0b; fbadopt 와의 차이 `scratch/p989/sgadopt-vs-fbadopt.diff` 316 줄).
  - 시험 `test_m4_sparc_sgadopt.py`(f21ed2b4) 8 OK(`scratch/p989/test_sgadopt.out`; p04 줄, EXPECT 이름, 바탕 끝 이름, 탐침 줄 하나, 다른 원본 경로, P988 남음 음성 사례).
- **스테이지·관문**: `m3p989-stage` 917·`replaced` 73·`added` 35·사전 검사 3 / 3(manifest 3be92596; `scratch/p989/stage.out`). 탐침 스테이지 `m4p988-p05-stage` 와 917 파일이 모두 같습니다. 관문 80 모두 참(새 `sparc987`: 916 파일, 차이 없음).
- **실기** `scratch/p989/run989.sh`(`run989.out`): 지문 앞 = §988 p05 뒤, 917 입력·528 명령, 상태 0 이 아닌 줄 없음, 1,322 파일 게시, 뒤 = 앞.
- **반영 비교** 두 번(`scratch/p989/cmp1.json` = `cmp2.json`, 출력 글도 같음):
  - 열 받아들임 열쇠 모두 참, accepted.
  - 264 객체는 `m3p987-cc` 와 파일째 같고, 명령 0–525 의 로그·상태도 같습니다.
  - 새 객체 `V989__S4_033__unix_signal.o`(81db34dd)는 §988 p05 탐침 객체와 파일째 같습니다. stab 730 = 730, 로그 같음, L1 OBJECT_MATCH, 자료 검사 참, 'supported'.
  - **M4 장부 444 = OBJECT_MATCH 419 + CBI 25**(`_sendsig`·`_sigreturn` OBJECT_MATCH).
- **회귀** `scratch/p989/regress.py`(`regress.out`): **ALL True 106**.
  - plan 925 예외는 예측대로입니다(문서 넷의 입력 해시와 `expected`·`readme_ok` 만 기록과 다르고, §987 기준과는 문서 넷만 다르며 지금 파일과 같음).
  - 새 일 §987 반영 비교는 기록과 같고, 도구 칸 차이는 `stage_sparc.py` 뿐입니다.
- **독립 검증** `scratch/p989/verify989.py`(3468b647; 프로젝트 도구 없음) **33 / 33**(`scratch/p989/_verify989.out`):
  - 기록·장부, 07 파일·문서·결정·계획.
  - 스테이지(= 탐침 스테이지)·manifest·관문·지문·run·명령, 264 바탕 객체와 로그.
  - 원본(함수·이웃·switch 표·자료 글·0 틈).
  - 새 객체: 탐침 객체와 구역·바이트·재배치가 같음, 정의·COMMON `_master_cpu` 하나, 텍스트 재배치 평가와 바깥 바이트, switch 표 국소 VANILLA 여덟, 자료 89 B.
  - git.
- **앞 검증기**(D246) verify988 본문 **22 / 24**(`scratch/p989/_verify988-after989.out`): BAD 는 예측한 둘(D323 이 마지막 행이 아님, git 에 새 파일 셋)뿐입니다.
- **남은 것**: `_machine_exception` 과의 파일 나눔, 가칭 pcb·틀 구조체와 `thread.h` 의 관계는 열린 채입니다. 커밋은 하지 않았습니다(§985–§989, D320–D324 미커밋).

## 990. M4-SPARC-60 — D325: 남은 M4 다시 셈(§987·§989 받아들임까지; `scsi_control` 묶음 제외; 코딩 전 계획, 2026-12-07; 읽기 전용, 07·10_tools 불변, 실기 run 없음; §985 꼴)

### 990.1 사실(python; `scratch/p990/explore990.py` → `_explore.out`)
- **§985 기록**(`m4-sparc-m4cscope3-985-20261207.json` 952edb12): 남은 622 항목·139,304 B·이름 없음 87·88 행; 구간 밖 551·119,172 B·87·87 행; 조각 20, 작은 닫힌 행 51, 이름 없는 항목 87.
- **§985 뒤 받아들임 기록 둘**(모두 `accepted` 참, 이름 없는 항목 없음):
  - §987 `m4-sparc-fb-adopt-20261207.json`(b9977233): 이름 여덟(`_fbopen`·`_fbgetpage`·`_cg14_identify`·`_cg14_attach`·`_sx_identify`·`_sx_attach`·`_s24_identify`·`_s24_attach`).
  - §989 `m4-sparc-sg-adopt-20261207.json`(5813c8f5): 이름 둘(`_sendsig`·`_sigreturn`).
- 이름 열 개는 §962 남은 항목 열 개(1,552 B)에 하나씩 있고, 그 항목들의 이름은 모두 받아들여졌습니다. 행은 sparc-345·sparc-362 이고, 두 행 모두 남은 항목이 다 빠집니다. 열 항목은 §985 의 조각 둘([0xf00aa484, 0xf00aa908) 2 항목·1,156 B, [0xf00bb570, 0xf00bb6fc) 8 항목·396 B)을 통째로 이룹니다.
- **예측**(python):
  - 남은 612 항목·137,752 B·이름 없음 87·86 행.
  - 구간 밖 541·117,620 B·87·85 행, 조각 18.
  - 작은 닫힌 행 49(sparc-345·sparc-362 가 빠짐; 새로 닫히는 행은 없으리라 봄. 두 조각에 다른 행이 없으므로).
  - `scsi_control` 묶음 안은 §985 와 같음(71·20,132 B).
  - 이웃 표지는 두 조각에 닿은 조각에서 바뀔 수 있습니다(`remaining` → `accepted`).
- **앞 검증기 기준점**(D246): verify989 본문(`scratch/p989/_verify989.out` 33 / 33). D325 를 더했으므로 "D324 last" 하나만 BAD 가 되어 32 / 33 이리라 봅니다. 07·10_tools·기록·run 은 바뀌지 않습니다.

### 990.2 방법(조사 스크립트 `scratch/p990/scope990.py`; 새 도구 없음, 07·10_tools 불변)
1. `scratch/p985/scope985.py` 를 옮겨 바꿉니다.
   - 받아들임 기록 `NEW` 에 987·989 를 더하고, 계획 990·결정 D325·스크립트 이름을 바꿉니다.
   - 작은 닫힌 행의 변화는 §962 대비(그대로)와 함께 §985 기록 대비(`newly_closed`·`no_longer_listed`)도 적습니다.
   - 셈 방법·정의(§985.4 로 고친 2–8)는 바꾸지 않습니다. 차이는 `scratch/p990/scope990-vs-985.diff` 로 남깁니다.
2. 두 번 돌려 바이트째 같으면 기록 `09_validation/reconstruction/m4-sparc-m4cscope4-990-20261207.json` 에 둡니다.
3. **독립 검증** `scratch/p990/verify990.py`: `scratch/p985/verify985.py` 를 옮기고 셈·기록 이름·결정(D325)·계획 절(990)·예측 수를 바꿉니다(프로젝트 도구 없음). 받아들인 이름 93(83 + 10)·이름 없는 6, 남은 장부, 구간 나눔, 조각 덮음·이어짐·최대성, 이웃 표지, 자료 셈, 닫힌 행 집합, 이름 없는 항목, 조각별 직접 부름(원본 텍스트 낱말 다시 훑음), 표본 손 해독, 계획·결정·git 을 봅니다.
   - 표본 손 해독: §985 의 표본 둘(`_sendsig`·`_fbopen`)은 이번에 받아들여 빠지므로, 남은 조각에서 고릅니다. `__data` 후보가 있고 이름이 있는 남은 항목 가운데 주소가 가장 낮은 것과 가장 높은 것 둘을 python 으로 고릅니다.
   - §985 기록과의 대조: 남은 장부 = §985 남은 장부 − 열 항목, 조각 = §985 조각 − 둘(나머지 조각의 경계·항목은 같음)을 따로 확인합니다.
4. **제안**: 사실에서만 다음 탐침 후보 셋 안팎을 보여 사용자 결정으로 여쭙니다.
5. **앞 검증기**(D246) verify989 본문 32 / 33 예측.

### 990.3 하지 않는 것
실기 run, 07·10_tools 변경, 받아들임, 커밋은 하지 않습니다. `scsi_control` 묶음을 다시 열지 않고, §944 항목 경계·`refs` 도 다시 해독하지 않습니다. 앞 기록·스크립트·검증기는 바꾸지 않습니다.

### 990.4 교차검토(codex, 990.1–990.3 코딩 전, 2026-12-07; gpt-6.1-sol, 읽기 전용) 판정
- 회신은 주장 17 개였고, 모두 제가 연 파일이나 돌린 명령으로 확인했습니다. 기각한 주장은 없습니다.
  - 셈 주장은 교차검토 뒤 쓴 `scratch/p990/scope990.py` 의 출력(`s1.json`)과 §985 기록을 맞대어 확인했습니다(`scratch/p990/check_codex1.py` → `_check_codex1.out`).
  - 줄 번호 주장은 `scratch/p985/verify985.py` 를 열어 확인했습니다.
- **내 오류(먼저)**:
  - (1) 990.1 에 "이웃 표지는 바뀔 수 있음" 이라 적었으나, 남은 조각 18 의 이웃 표지는 하나도 바뀌지 않습니다. 빠진 두 조각 양옆이 이미 받아들인 것이나 다른 부류였기 때문입니다. 대신 조각 셋의 부름 분류가 바뀝니다(`other_remaining` → `elsewhere`; 0xf0097744 27→26, 0xf009a0b0 28→26, 0xf00aaf0c 89→88; `total`·`inside` 그대로). 이것은 예측하지 못했습니다.
  - (2) 990.2-3 의 검증기 계획은 verify985 를 옮기면 된다고 보았으나, verify985 의 부름 검사는 `total`·`inside` 만 보고(`verify985.py:156–161`) 닫힌 행 변화 객체도 일부만 봅니다. (1) 의 바뀐 칸을 놓치므로 네 분류와 두 변화 객체(§962 대비·§985 대비)를 모두 다시 세도록 넓힙니다.
  - (3) 990.3 의 "`refs` 를 다시 해독하지 않음" 은 990.2-3 의 표본 손 해독과 글자 그대로 어긋납니다. 물려받은 항목 경계와 `refs` 는 그대로 쓰고, 표본 둘의 원본 명령만 따로 해독해 맞댄다는 뜻입니다.

| # | codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|---|
| 1–2 | §985 기록·받아들임 기록 해시, 이름 열 개와 항목·행 | `_explore.out`(제 실행) | ✅ 사실 |
| 3–4 | 남은 612/137,752/87/86, 밖 541/117,620/87/85, 조각 18(빠진 둘은 §985 조각 둘 그대로, 나머지 경계 같음) | `s1.out`, `_check_codex1.out` 4 | ✅ 사실 |
| 5 | `scsi_control` 묶음 객체 전체가 §985 와 같음 | `_check_codex1.out` 5: True | ✅ 사실 |
| 6 | 닫힌 행 49, §985 대비 새로 닫힘 없음·빠짐 sparc-345·sparc-362; 49 가운데 구간 안 1 | `_check_codex1.out` 6 | ✅ 사실 |
| 7 | 남은 조각의 이웃 표지는 바뀌지 않음 | `_check_codex1.out`: 조각 칸 차이에 `before`·`after` 없음 | ✅ 채택: 내 오류 (1) |
| 8 | `NEW` 에 987·989 를 더해도 단정이 깨지지 않음 | scope990 실제 실행 rc 0 두 번(`s1.json` = `s2.json`) | ✅ 사실 |
| 9 | 새 기록 둘에 `unnamed: []` 이 있어 verify 의 `ml['unnamed']` 도 됨 | `_explore.out`: 987·989 `[]` | ✅ 사실 |
| 10 | 자료 셈은 남은 조각에서 바뀌지 않음 | `_check_codex1.out`: 칸 차이에 `data` 없음 | ✅ 사실 |
| 11 | §962 대비 변화는 55→49, 새로 닫힘 sparc-358, 빠짐 일곱; §985 대비와 구별해 둘 다 검증할 것 | `_check_codex1.out` 6/11 | ✅ 채택: 내 오류 (2) |
| 12 | 조각 셋의 `other_remaining`·`elsewhere` 가 바뀌고 verify985 는 그 칸을 보지 않음 | `_check_codex1.out` 칸 차이; `verify985.py:156–161` 열람 | ✅ 채택: 내 오류 (1)·(2) |
| 13 | §985 기록을 입력 해시에 넣을 것; 조각 경계의 원본 텍스트 확인을 이을 것 | scope990 에 `REC985` 를 넣음(diff); `verify985.py:99–109` 는 §944 경계와의 일관성만 봄 | ✅ 채택: verify990 은 조각 양 끝이 원본 `__text` 안이고 원본 기호 주소나 §944 항목 경계인지 봄 |
| 14 | verify985 의 바꿀 줄(2·5·53·58·62·75–76·80–82·86·89·93·140–141·184·191·193·195) | 그 줄들을 열어 봄 | ✅ 사실: 모두 바꿈. 계획 검사는 990.1–990.4, git 은 verify989 의 기대 목록 |
| 15 | 표본 규칙으로 `_kdp_panic`(0xf00946d8)·`_debugger_le_init`(0xf00c2eec)가 골라지고 해독기로 됨 | 제 python 선택(`_check_codex1.out` 15: 후보 235 가운데 처음·끝) | ✅ 사실(해독 일치는 verify990 실행으로 확인) |
| 16 | verify989 본문 32 / 33(BAD 는 D324 last 하나) | 제 실행 `scratch/p990/_verify989-now.out` | ✅ 사실 |
| 17 | 990.3 의 해독 표현이 모호함 | 계획 글 | ✅ 채택: 내 오류 (3) |

### 990.5 결과(2026-12-07; 읽기 전용, 07·10_tools 불변, 실기 run 없음; 기록 `09_validation/reconstruction/m4-sparc-m4cscope4-990-20261207.json` d31cb786)
- **조사**: `scratch/p990/scope990.py`(§985 스크립트와의 차이 `scope990-vs-985.diff` 41 줄)를 `python3 -B` 로 두 번 돌렸고, 결과가 바이트째 같았습니다(`s1.json` = `s2.json`).
- **남은 장부**: §962 의 711 항목에서 이름 93·이름 없는 6 의 99 항목(17,728 B)을 빼 **612 항목·137,752 B·이름 없음 87·86 행**입니다.
  - `scsi_control` 묶음 안은 §985 와 같습니다(71·20,132 B; 묶음 객체 전체가 같음).
  - 밖은 **541 항목·117,620 B·87·85 행**, 장부 조각 **18** 개입니다. §985 의 조각 20 에서 §987·§989 의 두 조각이 통째로 빠졌고, 나머지 조각의 경계·항목·자료 셈·이웃 표지는 같습니다.
  - 부름 분류는 조각 셋에서 바뀌었습니다(990.4 내 오류 (1)).
- **작은 닫힌 행**: 49 개(구간 밖 48). §985 대비 새로 닫힌 행은 없고, sparc-345·sparc-362 가 빠졌습니다.
- **독립 검증** `scratch/p990/verify990.py`(프로젝트 도구 없음) **26 / 26**(`scratch/p990/_verify990.out`):
  - 입력 해시·두 실행 같음, 받아들인 이름 93·이름 없는 6, 남은 장부.
  - 구간 나눔·묶음 객체 = §985, 조각 덮음·이어짐·최대성, §985 조각과의 대조.
  - 이웃 표지, 자료 셈, 닫힌 행과 두 변화 객체(§962·§985 대비), 이름 없는 항목.
  - 원본 텍스트를 다시 훑은 부름 네 분류, 그리고 §985 대비 바뀐 조각 셋.
  - 조각 양 끝의 원본 `__text`·기호/경계 확인, 표본 둘(`_kdp_panic`·`_debugger_le_init`)의 `__data` 주소 손 해독, 계획·결정·git.
- **앞 검증기**(D246) verify989 본문 **32 / 33**(`scratch/p990/_verify989-now.out`): BAD 는 예측한 "D324 last" 하나입니다.
- **다음 탐침 후보**(`scratch/p990/_candidates.out`; 장부 단서이며 원래 파일 경계의 증거가 아님):
  1. **le 조각**(sparc-396) [0xf00c2e6c, 0xf00c2f04) 152 B:
     - 이름 있는 항목 다섯(`_lebufidentify`·`_lebufattach`·`_ledmaidentify`·`_ledmaattach`·`_debugger_le_init`)이고, 작은 닫힌 행입니다.
     - `__data` 후보 셋은 [0xf01213f8, 0xf0121448] 에 있고, 조각 밖 §944 항목은 그 범위와 같은 주소를 하나도 참조하지 않습니다(0·0).
     - identify/attach 짝은 §986 fb 조각과 비슷한 꼴입니다.
     - 같은 장부 조각 끝에 이름 없는 `window-after-sparc-396` 두 항목(520 B·12 B, 각각 한 곳에서 불림)이 붙어 있습니다. 같은 파일인지는 모릅니다. 뒤 이웃은 M6 `_probeNativeDevices` 입니다.
  2. **kdp 조각**(sparc-249·250) [0xf0094288, 0xf00947cc) 1,348 B:
     - 항목 16 개, 그 가운데 이름 없는 192 B 둘은 각각 한 곳에서만 불립니다(static 도우미 단서).
     - `__data` 후보 셋은 [0xf0112880, 0xf0112898] 에 있고, 밖의 참조는 0·0 입니다. 그 밖에 `__bss` 1·`__common` 6·`__TEXT,__const` 2 참조가 있습니다.
     - 뒤 이웃은 받아들인 `_miniMonReboot` 입니다.
  3. **sparc-354**(`_cninit`·`_consconfig`·`_findcons`·`_set_keyclick`·`_dma*`) 1,916 B, 9 항목, 이름 없음 0:
     - `__data` 후보 21 개의 범위를 밖의 134 항목이 참조하고, 같은 주소도 7 항목이 참조합니다(자료가 섞였을 수 있음).
  - 그 밖:
    - M6(ObjC 드라이버) 사이에 낀 한 함수짜리 조각 여섯(`_TYPE5StealKeyEvent` 232 B·`_MouseIntHandler` 312 B·`_zsintr_ms` 52 B·`_my_audio_config` 28 B·`_checkSharedIrqLevels` 76 B·`_SPARCKernBusInterruptDispatch` 120 B)은 ObjC 파일의 일부일 수 있습니다.
    - 큰 조각 넷(52,880·26,980·11,368·5,956 B)은 여러 SCCS 구간을 참조합니다.
- **다음**: 탐침 단위는 사용자 결정입니다. §985–§990·D320–D325 는 커밋하지 않았습니다.

## 991. M4-SPARC-61 — D326: le 조각(sparc-396 다섯 함수)의 바이트 탐침, 한 파일·두 파일·세 파일 꼴(코딩 전 계획, 2026-12-07; 07 불변, 실기는 컴파일만; §986·§988 꼴)

### 991.1 사실(python; `scratch/p991/facts991.py` → `_facts.out`, 셈 `scratch/p991/calc991.py` → `_calc.out`)
- **텍스트** [0xf00c2e6c, 0xf00c2f04) 152 B, 외부 함수 다섯(모두 `O.single` 로 한 주소; 해독은 `_facts.out`):
  - `_lebufidentify` 36 B: `strcmp(name, "lebuffer")` 를 부르고 그 결과가 0 인지(`cmp %g0,%o0; subx %g0,-1,%i0`)를 돌려줍니다.
  - `_lebufattach` 28 B: `_report_dev(devi)`·`_attach_devs(devi)` 를 부르고, 돌려줄 값을 두지 않습니다(`restore` 만).
  - `_ledmaidentify` 36 B: "ledma" 와 같은 꼴입니다.
  - `_ledmaattach` 28 B: 같은 두 부름 뒤 1 을 돌려줍니다(`restore %g0,1,%o0`).
  - `_debugger_le_init` 24 B: `_ResetDebug` 에 1 을 씁니다(`%g3`·`%g2` 사용).
- **이웃**:
  - 앞은 받아들인 `_ev_try_lock`(§961, 0xf00c2e50, 28 B)입니다.
  - 뒤 [0xf00c2f04, 0xf00c3118) 는 이름 없는 `window-after-sparc-396` 두 항목(520 B 숫자 읽기 함수·12 B `return 1`)입니다. 각각 M6 `_probeNativeDevices`(+1112·+1312)에서만 불리므로 그 파일의 static 함수로 보고 **이번 탐침에서 뺍니다**.
  - 부름: 다섯 가운데 직접 불리는 것은 `_debugger_le_init`(`_kdp_intr_enbl+12`) 하나입니다. identify/attach 넷은 자료의 포인터 낱말로만 가리켜집니다.
- **자료** [0xf01213c0, 0xf0121450) 144 B(SCCS 구간 12 `fbutil.c` 안; 그 앞 0xf01213b8 까지는 SUNMouse 글, 0xf0121450 은 `_static_KERNBOOTSTRUCT`):
  - `_lebuf_ops` 0xf01213c0 = 14 낱말(1, `_lebufidentify`, `_lebufattach`, 0 × 11), 이어 +56 에 "lebuffer\0"(끝 0xf0121401), 0 일곱.
  - `_ledma_ops` 0xf0121408 = 14 낱말(1, `_ledmaidentify`, `_ledmaattach`, 0 × 11), +56 에 "ledma\0"(끝 0xf0121446), 0 둘.
  - `_ResetDebug` 0xf0121448 = 1(외부 자료 기호), 그 뒤 0 넷.
  - 0 이 아닌 낱말은 열하나뿐이고, 포인터 낱말은 텍스트를 가리키는 넷(0xf01213c4·c8, 0xf012140c·10)입니다.
  - 표가 §986 `struct fbdriver`(13 낱말, 글이 +52)와 달리 14 낱말(글이 +56)입니다.
- **한 객체 단서**(python): 한 객체 안이라면 `_ledma_ops`(4 B 맞춤)는 0xf0121404 에 와야 하는데, 원본은 0xf0121408 입니다. §986 에서 한 파일 꼴 F1 이 4 B 어긋난 것과 같은 꼴의 단서입니다. 다만 증거는 아니므로 탐침으로 봅니다.
- **`_ResetDebug` 의 자리**: 0xf0121448 은 "ledma\0" 뒤 4 B 맞춤 자리이면서 8 B 맞춤 자리이기도 합니다. 그래서 ledma 와 같은 객체(두 파일 꼴)인지, 따로 시작하는 객체(세 파일 꼴)인지를 바이트 배치만으로는 가를 수 없습니다. 원본에서 `_ResetDebug` 를 참조하는 곳은 `_debugger_le_init` 뿐입니다(§990 자료 셈 0·0).
- **바탕**: `m3p989-stage`(917, manifest 3be92596; §989 기록 5813c8f5 의 입력), 지문 `08_build/artifacts/m3p989/tools-post.txt`.
- **셈**(python; `_calc.out`):
  - 단위 텍스트는 lebuf 64 B, ledma 64 B, ledbg 24 B(ledma + ledbg 88 B)입니다.
  - 단위 자료(시작·내용·구간): lebuf 0xf01213c0·65·72, ledma(두 파일 꼴) 0xf0121408·68·72, ledma(세 파일 꼴) 0xf0121408·62·64, ledbg 0xf0121448·4·8, 한 파일 0xf01213c0·140·144.
- **앞 검증기 기준점**(D246): verify990 본문 26 / 26(`scratch/p990/_verify990.out`).

### 991.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_lem.py`; §988 `m4_sparc_sgm.py` 를 바탕으로 단위 여럿과 꼴을 두고, 판정은 `m4_sparc_fbm` 의 순수 함수를 빌려 씀)
1. **후보 글**(D024·D237, 원본 바이트에서만; 참고 글 없음; 머리 파일 없음): 공통 머리 `struct p991_devops`(가칭, 14 낱말: `int`, identify·attach 함수 포인터, `int[11]`)와 `struct dev_info;`. 꼴은 셋입니다.
   - **L1** `leall.c`: 다섯 함수 한 파일.
   - **L2** `lebuffer.c`(`lebuf_ops`, 두 함수) + `ledma.c`(`ledma_ops`, 두 함수, `int ResetDebug = 1;`, `debugger_le_init`).
   - **L3** `lebuffer.c` + `ledma3.c`(`ledma_ops`, 두 함수) + `ledebug.c`(`int ResetDebug = 1;`, `debugger_le_init`).
   - 글의 차례: 표 정의는 함수 앞에 두고(자료에서 표가 글보다 앞), `ResetDebug` 정의는 identify 뒤(자료에서 "ledma" 글 뒤)에 둡니다.
   - 함수 몸: identify 는 `return (strcmp(name, "…") == 0);`, `lebufattach` 는 두 부름만(돌려줄 값 없음), `ledmaattach` 는 두 부름 뒤 `return (1);`, `debugger_le_init` 는 `ResetDebug = 1;` 입니다.
   - 파일 이름·자리(`src/bsd/dev/sparc/`)·구조체·필드 이름은 가칭입니다.
2. **단위**(열쇠·텍스트·자료 시작·dmin–dmax·외부 자료 정의·포인터 낱말):
   - `leall` A: 다섯 함수, 0xf01213c0, 140–144, `_lebuf_ops` 0·`_ledma_ops` 72·`_ResetDebug` 136, 포인터 4·8·76·80.
   - `lebuf` B: 두 함수, 0xf01213c0, 65–72, `_lebuf_ops` 0, 포인터 4·8.
   - `ledma` D: 세 함수, 0xf0121408, 68–72, `_ledma_ops` 0·`_ResetDebug` 64, 포인터 4·8.
   - `ledma3` M: 두 함수, 0xf0121408, 62–64, `_ledma_ops` 0, 포인터 4·8.
   - `ledbg` G: 한 함수, 0xf0121448, 4–8, `_ResetDebug` 0, 포인터 없음.
   - 꼴: L1 = {leall}, L2 = {lebuf, ledma}, L3 = {lebuf, ledma3, ledbg}. 꼴은 모든 단위가 'supported' 이면 지지됩니다.
3. **도구**(`m4_sparc_sgm.py` 를 옮김; 차이는 `scratch/p991/lem-vs-sgm.diff`):
   - 바탕 `m3p989-stage`(pin 3be92596…; §989 기록의 입력과 같음을 단정), 지문 기준 `m3p989/tools-post.txt`, 앞 기록 §989(5813c8f5), MAX_ITER 12.
   - 단위마다 `-M`·컴파일 두 줄(G1X 줄에서 원본 경로만 바꿈), run `m4p991-sparc-pNN` 하나, 출력 `P991pNN__<열쇠>__<단위>.o`.
   - 판정: 단위마다 `FBM.U` 에 그 단위를 잠시 빌려 주고 `gates`·`data_check`·`want_places`·`judge`·`reloc_targets` 를 부릅니다(§988 `_FbmView` 를 단위 인수로 넓힘).
   - `original_ok`: 함수 다섯의 자리·연속·외부 이름만 [T0, T1) 에, `_ev_try_lock` 이 바로 앞, [T1, 0xf00c3118) 에 기호 없음. 자료 기호가 정확히 셋, 글 둘, 0 이 아닌 낱말 열하나(위 값), 구간 안의 맞춘 낱말 가운데 이미지 구역을 가리키는 것이 정확히 텍스트 포인터 넷, `_static_KERNBOOTSTRUCT` 가 D1.
   - 시험 `test_m4_sparc_lem.py`(순수 함수와 원본 검사; 음성 사례 포함).
4. **실기** `scratch/p991/run991.sh`(§988 `run988.sh` 꼴): 돌리기 전 LOCK·gnfsd 확인, 지문 앞뒤, 단위 다섯·RUN 10·EXPECT 5.
5. **되풀이**: 비교 결과가 'supported' 가 아니면 원본 해독(`_facts.out`)과 객체 해독을 맞대어 까닭을 적고 글을 고칩니다(최대 12; 되풀이마다 결과를 이 절에 적음). L1 은 위 단서대로 gate 로 떨어지리라 예측하나, 고치지 않고 그대로 기록합니다(§986 F1 과 같음). L2·L3 가 모두 지지되면 "바이트로 가르지 못함" 으로 적고 반영 꼴은 사용자 결정으로 둡니다.
6. **기록**: 지지된 되풀이의 비교를 두 번 돌려 바이트째 같으면 `09_validation/reconstruction/m4-sparc-lem-991-20261207.json` 에 둡니다.
7. **독립 검증** `scratch/p991/verify991.py`(verify988 의 Mach-O 읽기·재배치 평가를 옮김; 프로젝트 도구 없음): 기록·run·지문·스테이지(= 바탕 + 후보), 원본 검사, 단위마다 구역·정의·자료 재배치(포인터 낱말 넷이 원본 함수 주소로 풀림)·텍스트 재배치 평가·바깥 바이트·자료 바이트와 0 꼬리, 문서·git.
8. **앞 검증기**(D246) verify990 본문 예측: "D325 last"(D326 이 더해짐)와 git(10_tools 에 새 파일 둘)이 BAD, **24 / 26**.

### 991.3 하지 않는 것
07·`stage_sparc.py`·앞 기록·도구·검증기는 바꾸지 않고, 링크·부팅·받아들임·커밋도 하지 않습니다. 뒤의 이름 없는 두 항목(M6 쪽 static 으로 보이는 것)은 다루지 않습니다. 원래 파일 이름과 나눔, `_ResetDebug` 의 주인은 이 탐침으로 정하지 않습니다(L2·L3 를 가르는 바이트 증거가 없으면 그렇게 적음).

### 991.4 codex 교차검토(gpt-6.1-sol, 읽기 전용) 판정과 계획 고침
- **내 오류(먼저)**:
  - (1) 991.1 의 "표가 §986 `struct fbdriver`(13 낱말, 글이 +52)와 달리 14 낱말(글이 +56)" 은 틀렸습니다. fb 도 cg14·sx 는 글이 +56 이고 s24 만 +52 입니다(글이 8 B 맞춤에 놓임). 13 낱말 + 채움 4 B 도 같은 바이트를 내므로, 14 낱말은 증명되지 않습니다.
  - (2) 991.2 에 꼴 사이 글의 같음(기계 단정), 반환 형·앞 선언, 멈춤 규칙, verify991 이 L1 의 예측된 불일치를 다루는 법이 빠졌습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1–4 함수 크기·identify/attach/debugger 해독 맞음 | `_facts.out`·`_calc.out`(내 python; `facts991.py`·`calc991.py` 실행 출력) | ✅ 사실 |
| 3' 꾸밈 없는 `restore` 는 돌려줄 값을 두지 않았다는 것만 보이며, 원래 반환 형은 정하지 않음 | 해독 0xf00c2ea8 `restore`(`_facts.out`) | ✅ 채택: 형은 가칭(묵시 int)으로 적음 |
| 5–6 이웃·부름(`_kdp_intr_enbl+12`, `_probeNativeDevices+1112/+1312`), "static" 은 추론 | `_facts.out` callers 행 | ✅ 사실·채택(추론으로 적음; 991.1 에 "보고" 라 적었음) |
| 7–9 자료 기호 셋·글·`_static_KERNBOOTSTRUCT`·0 꼬리·0 아닌 낱말 열하나·포인터 넷 | `_facts.out`·`_calc.out`; `check_codex1.py` → `_check_codex1.out` c9 행(구간 안 이미지 구역을 가리키는 낱말 = 정확히 넷) | ✅ 사실 |
| 10 14 낱말은 증명되지 않음(13 낱말 + 채움도 같음; fb 선례) | `_check_codex1.out` c10: fb ops→글 56·56·52, cg14_ops 낱말 1·두 포인터·0 × 11 | ✅ 채택(내 오류 1): fb 와 같은 13 낱말 꼴을 후보로 씀 |
| 11 0xf0121404 대 0xf0121408 셈 맞음, 단서일 뿐 | `_check_codex1.out` c11: 4 B 맞춤 0xf0121404, 8 B 0xf0121408 | ✅ 사실 |
| 12 `_ResetDebug` 의 맞춤으로 가를 수 없음; 참조는 0xf00c2ef0/f8 하나 | `_check_codex1.out` c12: 4·8 B 맞춤 모두 0xf0121448; `_facts.out` 0xf00c2ef8 행; §990 기록 자료 셈 | ✅ 사실 |
| 13–14 단위 정의 다섯이 원본과 맞고, 길이 dmin..dmax 모두 꼬리 0·포인터 안 자름 | `_calc.out` 셈; 도구 시험에서 단위마다 dmin..dmax 를 `data_check` 로 다시 돌림(아래 고침 4) | ⚖️ 셈은 ✅; 전 길이 시험은 도구 시험으로 내가 다시 함 |
| 15 표 → 글 → `ResetDebug` 차례가 선례 깃발(`-fwritable-strings`)로 그럴듯함 | `m4p988-sparc-p05.cmd` 의 컴파일 줄에 `-fwritable-strings`·`-O2`·`-g`·`-fno-omit-frame-pointer`, `-W` 깃발 없음(grep) | ✅ 사실(그럴듯함일 뿐, 탐침이 판정) |
| 16 돌려줄 값 없는 `lebufattach` 는 그럴듯함; 반환 형·앞 선언을 정할 것 | `-W` 깃발 없음(위); §988 p05 의 묵시 int `sendsig` 에 `return;` 두 번(grep 2), 그 단위 stderr 빈 것(§988.5) | ✅ 채택: 고침 1 |
| 17 `_callout_init` 이 같은 여섯 명령 꼴 | 07 `machdep.c:179–183` 열람(`void callout_init() { callout_ready = 1; }`); `V989__S4_020__machdep.o` 0x2d4–0x2e8 해독: save·`sethi %g3`·`mov 1,%g2`·st·ret·restore | ✅ 사실 |
| 18 L1 은 `_ResetDebug` 도 어긋남(68·132·136 대 72·136·140) | `_check_codex1.out` c18 | ✅ 사실(L1 예측에 더함) |
| 19 `gates`·`data_check`·`want_places`·`judge`·`size_of`·`want_ptrs`·`reloc_targets` 는 `U` 만 읽음; 이름 겹침 없음 | `m4_sparc_fbm.py` grep(115–310 행의 전역 사용은 `U[u]` 121·126·183·246·268·285 와 `FORMS` 134·304 뿐) | ✅ 사실 |
| 20 `_unit`(`TEXT_PTRS`)·`concat_f1`·`forms_of`(`FORMS`)·`commands_from`(`out`) 은 빌리면 안 됨 | `m4_sparc_fbm.py:55–60`·`:70`·`:134`·`:304`·`:101`·`:111` grep | ✅ 채택: 도구 안에 따로 둠 |
| 21 sgm 의 감싸개·`compare_unit`·`S['supported']` 가 한 단위 가정 | `m4_sparc_sgm.py` 68–75(`_FbmView` 의 `UNIT`)·106–125·341 열람 | ✅ 채택: 단위 인수, 꼴 모음 |
| 22 바탕 917·manifest 3be92596…·기록 핀, 더하면 922 | `_check_codex1.out` c22(917, 같은 sha, walk = manifest, 기록 입력과 같음, 기록 5813c8f5, plan 989; 지문 999e6571 = 기록 입력); 922 = 917 + 단위 다섯 | ✅ 사실 |
| 23 verify990 지금 25 / 26(D325 last), 새 도구 뒤 24 / 26 | `python3 -B scratch/p990/verify990.py` → `scratch/p991/_verify990-now.out` 25/26, BAD 32 행 하나; git 검사는 10_tools 상태를 정확히 맞대므로(`verify990.py:221–226` 열람) 새 파일 둘로 BAD | ✅ 사실 |
| 24 꼴 사이 글의 같음을 기계로 단정할 것 | §986.2 고침(1691 행대) 열람 | ✅ 채택: 고침 2 |
| 25 멈춤 규칙과 verify991 의 L1 다루기 | 991.2-5·7 다시 읽음 | ✅ 채택: 고침 3·5 |

**991.2 고침**:
1. **공통 머리**: `struct dev_info;`, `struct p991_devops`(가칭; fb 와 같은 13 낱말: `int`, identify·attach 함수 포인터, `int[10]`)를 둡니다. 표 앞에 함수의 앞 선언(`int lebufidentify(), lebufattach();` 따위)을 둡니다. identify 넷의 형은 `int`, `lebufattach`·`ledmaattach` 는 묵시 int(K&R), `debugger_le_init` 는 묵시 int 로 돌려줄 값이 없습니다. 모두 가칭입니다. 머리 파일은 없습니다.
2. **꼴의 같음**: 몸 셋 B(lebuf), M(ledma 두 함수와 표), G(`int ResetDebug = 1;` 과 `debugger_le_init`)를 둡니다. 이것으로 다음을 짓고, 도구가 python 으로 단정합니다.
   - L3 = {머리 + B, 머리 + M, 머리 + G}
   - L2 = {머리 + B, 머리 + M + G}
   - L1 = {머리 + B + M + G}
   - 따라서 L2 `ledma.c` 의 `ResetDebug` 정의는 두 ledma 함수 뒤에 옵니다(991.2-1 의 "identify 뒤" 를 이것으로 바꿈). 되풀이에서 글을 고치면 세 꼴에 함께 적용됩니다.
3. **멈춤 규칙**: L2·L3 가 모두 지지되면 멈춥니다. 하나만 지지되고 다른 하나가 텍스트 MATCH 이면서 자료 배치로만 어긋나면, 까닭을 적고 멈춥니다. 둘 다 지지되지 않으면 12 회까지 되풀이하고, 가장 가까운 되풀이를 기록합니다. L1 은 고치지 않고 결과만 적습니다.
4. **시험**: 단위마다 dmin..dmax 의 모든 길이를 원본 바이트로 `data_check` 에 넣어 통과하는지 봅니다(codex 14 를 내가 다시 함). 이름 겹침 단정을 둡니다.
5. **verify991**:
   - 지지된 단위는 991.2-7 대로 모두 봅니다.
   - 지지되지 않은 단위(예측 L1)는 일치를 단정하지 않습니다. 대신 차이가 무엇인지(정의 자리·자료 길이·재배치 값) 독립으로 읽어 기록의 판정과 맞대기만 합니다.

### 991.5 결과(2026-12-07; 07 불변, 실기는 컴파일만, 되풀이 1 / 12)
- **내 오류(먼저)**:
  - (1) 14 낱말 주장(991.4 에 적음)입니다.
  - (2) 도구 생성기 `scratch/p991/gen_lem.py` 첫 판이 `original_ok` 를 바꾸며 `main` 앞까지 잘라 `compare_unit`·`cmd_compare` 를 지웠습니다. compare 에서 NameError 로 드러났고, 다음 함수까지만 바꾸도록 단정을 넣어 다시 만들었습니다(잘못된 판 `scratch/p991/m4_sparc_lem.py.bad-1`; stage·cmd 는 같은 코드라 그대로 둠).
  - (3) 시험 첫 판의 `dict(**{정수: …})` TypeError 를 고쳤습니다.
  - (4) L1 의 자료 배치 예측(나·codex 18: `_ResetDebug` 132, 끝 136)이 틀렸습니다. 실제는 128·132 입니다. `_ledma_ops`(68) 뒤 13 낱말이 끝나는 120 이 이미 8 B 맞춤이라, "ledma" 글이 +52 에 놓입니다.
  - (5) verify991 첫 실행이 53 / 55 였습니다. 원인은 내 검증기의 기대 목록 둘이 이름 차례로 정렬되지 않은 것입니다(값은 맞음). 두 줄만 고쳤습니다(백업 `verify991.py.bak-1`, 첫 출력 `_verify991.out.bak-1`).
- **도구**:
  - `10_tools/reconstruction/m4_sparc_lem.py`(2b50f9de, 429 행; sgm 과의 차이 `scratch/p991/lem-vs-sgm.diff` 307 행, 생성기 `gen_lem.py` 의 단정된 바꿈만 있음)
  - `test_m4_sparc_lem.py`(76632ad2, 160 행, 9 / 9; 단위마다 dmin−1..dmax+1 의 `data_check` 포함)
  - 실행 스크립트 `scratch/p991/run991.sh`: run988.sh 와 경로·이름·바탕(m3p989)·도구 이름만 다름(diff 열람)
- **p01**(`scratch/p991/gen_p01.py`; 머리 하나 + 몸 B·M·G, 991.4 고침 1·2 그대로):
  - run `m4p991-sparc-p01` 의 상태는 00–09 모두 0, stderr 열 개 모두 빈 것입니다.
  - **L2·L3 지지**: lebuf·ledma·ledma3·ledbg 넷이 모두 L1 OBJECT_MATCH 입니다. 함수는 2·3·2·1 개 모두 MATCH 이고, 자료 65·68·62·4 B 가 원본과 같고, 포인터 낱말이 원본 함수 주소로 풀립니다.
  - **L1 은 관문**: 텍스트 152 B 의 칸 밖 바이트 차이는 0 입니다. 다만 `_ledma_ops` 68·`_ResetDebug` 128(원본 72·136), 자료 132 B 이고, 다른 것은 LO10 두 칸(+80 "ledma", +140 `_ResetDebug`)과 자료 쪽뿐입니다.
  - 멈춤 규칙(991.4 고침 3)대로 p01 에서 멈췄습니다.
- **기록**: `09_validation/reconstruction/m4-sparc-lem-991-20261207.json`(eb77e2da)은 p01 첫 비교이고, 둘째 비교(`cmp-p01b.json`)와 바이트째 같습니다. 지문 p01 의 pre = post = 계획 989 post 입니다.
- **해석(증거 아님)**:
  - lebuffer 부분과 ledma 부분을 한 객체로 이으면 4 B 어긋나고, 나누면 맞습니다. §986 F1 과 같은 꼴로, 원본이 두 부분을 따로 컴파일했다는 단서입니다.
  - `_ResetDebug`·`debugger_le_init` 가 ledma 와 같은 파일인지(L2), 따로인지(L3)는 바이트로 가르지 못했습니다(991.1 예측대로).
  - 파일 이름·자리·구조체 이름은 가칭입니다.
- **검증**:
  - 독립 검증 `scratch/p991/verify991.py`(ef61095c; 프로젝트 도구 없음) **55 / 55**(`_verify991.out`). 기록·run·명령·지문·스테이지(917 + 5)·글 구성, 원본 사실, 지지된 넷의 절·정의·재배치 평가·자료 바이트와 0 꼬리를 봅니다. L1 의 차이는 독립으로 읽어 기록과 맞댑니다. 문서·git 도 봅니다.
  - 앞 검증기 verify990 본문 **24 / 26**(`_verify990-after991.out`; 예측대로 "D325 last" 와 git(새 도구 둘)만 BAD).
- **다음(사용자 결정)**:
  - 반영하려면 L2(두 파일)와 L3(세 파일) 가운데 꼴을 고르고, §987·§989 꼴의 반영 계획(07 SPARC 덧씌움, `stage_sparc.py` 항목, 전체 재컴파일·회귀)을 세워야 합니다.
  - 뒤의 이름 없는 두 항목(M6 쪽)은 이번 범위 밖입니다.
  - §985–§991 은 커밋 전입니다.

## 992. M4-SPARC-62 — D327 반영: le 조각 L2 꼴(§991 p01 `lebuffer.c`·`ledma.c`)을 SPARC 덮어쓰기 새 파일 둘로, 265 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-12-07; 실기는 컴파일만, 07 본 트리 불변; §987·§989 꼴)

### 992.1 사실(python; `scratch/p992/facts992.py` → `_facts.out`, 예측 셈 `scratch/p992/calc992.py` → `_calc.out`)
- **받아들일 글**(D327): `scratch/p991/iter/p01/lebuffer.c` ca552859(34 줄, 800 B)와 `ledma.c` 31a21008(42 줄, 872 B). 둘 다 ASCII, 줄 끝 공백 없음, 모드 644이고, 기록 991 의 `source_sha256` 와 같습니다.
  - 머리 주석은 두 파일이 같습니다(§991 의 공통 머리: 조각 전체 구간, 가칭 이름 표시). §987 처럼 07 글은 p01 바이트 그대로 둡니다.
  - 탐침 객체(`08_build/runs/m4p991-sparc-p01/out/`):
    - `P991p01__B__lebuf.o` ac878ae2: `__text` 64(재배치 7)·`__data` 65(2), stab 36, COMMON 없음.
    - `P991p01__D__ledma.o` fbb24c1a: `__text` 88(11)·`__data` 68(2), stab 41, COMMON 없음.
  - 탐침 로그: lebuf 는 명령 02(`-M` stdout 45 B)·03(0 B), ledma 는 04(39 B)·05(0 B), stderr 모두 0 B.
  - 기록 `m4-sparc-lem-991-20261207.json`(eb77e2da; plan 991, `['D326']`, p01, 꼴 L2·L3 참). 탐침 명령 `m4p991-sparc-p01.cmd`(ff9b7466), 지문 `08_build/artifacts/m4p991/p01-tools-post.txt`(= m3p989 tools-post 999e6571).
- **원본 범위**: lebuffer 텍스트 [0xf00c2e6c, 0xf00c2eac) 64 B·자료 0xf01213c0 65 B, ledma 텍스트 [0xf00c2eac, 0xf00c2f04) 88 B·자료 0xf0121408 68 B. 원본의 나머지 [+65, +72)·[+68, +72) 는 0 입니다.
- **탐침 경로 = 받아들임 경로**: `src/bsd/dev/sparc/lebuffer.c`·`ledma.c`(`m4_sparc_lem.U[...]['rel']`).
  - 탐침 스테이지에는 L1·L3 파일 셋이 더 있었지만, 각 단위의 `-M` 출력(로그 02·04)이 그 파일만 의존함을 보입니다(992.2-6 에서 로그 바이트 같음으로 확인).
- **07 자리**: `07_kernel/v183.34/sparc/src/bsd/dev/sparc/`(지금 열두 파일).
  - 같은 이름은 sparc·common 덮어쓰기와 07 본 트리 어디에도 없습니다.
  - `lebuf|ledma|ResetDebug|debugger_le_init|p991_` grep 은 07 SPARC·common 덮어쓰기와 `m3p989-stage` 모두에서 0 건입니다. PROVENANCE·README 에도 0 번입니다.
- **바탕 run** `m3p989-cc`: RUN 528·EXPECT 265, 마지막 `V989__S4_033__unix_signal.o`, cmd 1139f2eb, 주석 줄 1. DONE `m3p989-cc 528`, FAILED 없음.
- **스테이지** `m3p989-stage`: 917, `replaced` 73·`added` 35, 사전 검사 3, manifest 3be92596. **관문** 80(plan 989).
- **`stage_sparc.py`** 4,054 줄(a23beb74), `SPARC_C` 74(끝 `unix_signal.c` 989), 허용 계획 67.
  - 바뀔 옛 줄 다섯: 356(`SPARC_C` 끝), 2427(`ts`), 2428(`pre`), 3849(관문 사슬 끝), 4037(허용 계획).
  - 더할 자리: 머리 설명의 §989 문단 뒤, `SG989` 2025 줄 뒤, `precheck_989` 뒤 `def cmd_cmd` 3709 줄 앞.
  - 시험 파일 4,409 줄, 시험 90(70141f10).
- **문서**: PROVENANCE 1,372 행(4d259030), MODIFICATIONS 907 줄(69c6e99e), README 줄바꿈 60·항목 61(852d15e6; 46 번째 항목 끝이 §989 문장 "`--plan 989` 부터 스테이징됩니다.").
- **M4 장부** 444(OBJECT_MATCH 419·CBI 25; 기록 989 5813c8f5).
- **아직 없는 것**: `m3p992-cc`·`m3p992-stage`·`08_build/artifacts/m3p992`·LOCK·새 도구 `m4_sparc_leadopt.py`. Git HEAD `da43718ec`.
- **앞 검증기 기준점**(D246): `scratch/p991/_verify991.out` 55 / 55.
- **예측 셈**(python; `_calc.out`):
  - 스테이지 919·`added` 37·사전 검사 6, 관문 81(새 `sparc989`).
  - RUN 532·EXPECT 267(새 줄 자리 528–531), 새 열쇠 S4_034(lebuf)·S4_035(ledma).
  - 장부 449 = OBJECT_MATCH 424 + CBI 25(함수 다섯).
  - `SPARC_C` 76, 허용 계획 68, 시험 91, 회귀 107, PROVENANCE 1,374·MODIFICATIONS 909.
  - README 앞 토큰 51(§989 의 49 + §989 새 둘)·새 토큰 셋(두 경로·`--plan 992`).

### 992.2 방법(§987 꼴, 단위 둘; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_leadopt.py`)
1. **07 기록**(`scratch/p992/write992.py`; §987 `write987.py` 꼴, 단정을 모두 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 둘 = p01 바이트 그대로(모드 644).
   - PROVENANCE 두 행(7 칸) `authored`: D024(참고 글 없음), SPARC 전용 새 파일, D237·D326·D327; 출처 칸 `(none; written from the original bytes)`; 파일 이름·자리, 구조체 `struct p991_devops`·필드·변수 이름은 가칭; 범위(위 992.1); L2 와 L3 는 바이트로 가르지 못했고 L2 는 사용자 선택(D327)이며, `_ResetDebug`·`_debugger_le_init` 의 원래 주인은 정하지 않음; 한 파일 꼴 L1 은 맞지 않음(§991); 파일 SHA; 기록 둘(§991 기록·§992 기록).
   - MODIFICATIONS 두 행(`| 2026-12-07 | `, `plan 992 (D326, D327)`, 근거 칸 §991 기록).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 60 그대로; 새 경로 둘·`--plan 992` 각 한 번; 앞 토큰 51 개는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯):
   - 머리 설명 §992 문단, `SPARC_C` 두 항목(992).
   - 상수 `STAGE_989`·`STAGE_989_SHA`(3be92596…)·`LE992 = {경로: SHA}`.
   - `precheck_992`(`precheck_989` 꼴, 항목 2 × 3 = 6).
   - 사슬 `ts`·`pre`(맨 앞), 관문 `(989, STAGE_989)`(81, 새 `sparc989`, 조건 `PLAN >= 992`), 허용 계획 992.
   - 시험 `test_precheck_992`(90 → 91; `test_precheck_989` 를 옮겨 파일 둘과 사전 검사 6 을 봄).
   - 고치기 스크립트 `scratch/p992/edit_stage992.py` 는 difflib 로 바뀐 옛 줄이 [356, 2427, 2428, 3849, 4037] 임을 단정합니다.
3. **스테이지** `m3p992-stage` 예측 919·`replaced` 73·`added` 37, 사전 검사 6. 바탕 `m3p989-stage` 와 비교해 새 경로 둘만 더해지고 나머지는 같아야 합니다. **관문** 81.
4. **명령** `m3p992-cc`:
   - `m3p989-cc` 줄(`V989__` → `V992__`, 출력 낱말만) 다음에 §991 p01 의 lebuf·ledma 네 줄(탐침 명령 2–5: `-M` 그대로, 컴파일 줄은 출력만 `P991p01__B__lebuf.o` → `V992__S4_034__lebuf.o`, `P991p01__D__ledma.o` → `V992__S4_035__ledma.o`)을 붙입니다.
   - 탐침 줄은 `m4_sparc_lem.commands('01')` 로 만들고, 얼린 `m4p991-sparc-p01.cmd` 와 같음을 단정합니다. RUN 532·EXPECT 267.
5. **실기** `scratch/p992/run992.sh`(`run989.sh` 꼴; 바꿀 자리는 diff 로 확인). 돌리기 전 LOCK·gnfsd. 지문 기준 `08_build/artifacts/m4p991/p01-tools-post.txt`.
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-le-adopt-20261207.json`):
   - 새 도구는 `m4_sparc_fbadopt.py` 를 바탕으로 단위 둘(탐침 자리 `PROBE_J` lebuf 1·ledma 2)을 둡니다. 판정은 `m4_sparc_lem` 것(`original_ok`·`gates`·`data_check`·`want_places`·`judge`, 모두 단위 인수; 재배치 대상 `m4_sparc_fbm.reloc_targets`)이고, 기록 991 의 꼴 L2 가 참인지도 봅니다. 차이는 `scratch/p992/leadopt-vs-fbadopt.diff` 로 남기고 앞 도구는 바꾸지 않습니다.
   - 265 객체가 `m3p989-cc` 와 파일째 같고, 명령 0–527 의 상태·로그가 같아야 합니다.
   - 새 객체(명령 528–531, 탐침 로그 02–05):
     - 코드 뷰가 §991 p01 탐침 객체와 같아야 합니다(판정 조건; 파일째 같음과 stab 은 기록만).
     - `-M`·컴파일 로그가 탐침 로그와 바이트째 같고 stderr 는 비어야 합니다.
     - `m4_sparc_lem` 판정으로 'supported'.
   - 07 파일(= p01 바이트), PROVENANCE·MODIFICATIONS 행, README 문장, D326·D327 행, 스테이지·관문을 봅니다.
   - **M4 장부** 444 → 449(OBJECT_MATCH 424·CBI 25).
7. **시험·회귀·검증**
   - **시험** `test_m4_sparc_leadopt.py`(§987 시험 꼴; 음성 사례: 탐침 줄 수, L1·L3 단위 줄이 섞임, 출력 이름, 바탕 끝 이름).
   - **회귀**: 106 + §989 반영 비교 = 107. `scratch/p989/regress.py` 를 `scratch/p992/regress.py` 로 옮기고, 새 일 `('m4_sparc_sgadopt.py', 'compare', 989)`, 기준 `scratch/p989/re%d.json`. plan 925 예외는 §989 처럼(문서 넷이 §989 기준과 다르고 지금 파일과 같음) 둡니다. 도구 칸 차이는 `stage_sparc.py` 만 허용하고, `ALL True 107` 이 아니면 종료 1 입니다.
   - **독립 검증** `scratch/p992/verify992.py`: verify991 의 Mach-O 읽기·재배치 평가를 옮기고 프로젝트 도구는 쓰지 않습니다. 반영 객체 둘의 텍스트·자료 재배치 값을 원본 자리에서 풀어 맞대고, 문서·스테이지·관문·명령·바탕 객체·로그·기록·장부를 봅니다.
   - **앞 검증기**(D246) verify991 본문 예측: "DECISIONS: one D326 row, last"(D327 이 더해짐)와 git(07 에 새 파일 둘·문서, 10_tools 에 새 도구 둘·`stage_sparc.py` 변경 그대로)이 BAD, **53 / 55**. 기록 991·탐침 run·`m3p989-stage` 는 바뀌지 않으므로 나머지는 참으로 남는다고 봅니다(실행으로 확인).

### 992.3 하지 않는 것
링크·부팅·커밋은 하지 않습니다. 다른 SPARC 파일, 앞 기록·도구·검증기, `m4_sparc_lem.py`·`m4_sparc_fbm.py` 는 건드리지 않습니다. p01 글은 한 바이트도 바꾸지 않습니다. `ledma3.c`·`ledebug.c`·`leall.c` 는 07 에 두지 않습니다. 뒤의 이름 없는 두 항목은 다루지 않습니다.

### 992.4 교차검토(codex, 992.1–992.3 코딩 전, 2026-12-07; gpt-6.1-sol, 읽기 전용) 판정
- **내 오류(먼저)**:
  - (1) 992.2-6 의 "판정은 `m4_sparc_lem` 것(…, 모두 단위 인수)" 은 틀렸습니다. `original_ok(O)` 는 단위 인수가 없습니다(`m4_sparc_lem.py:293`).
  - (2) 앞 검증기 기준점의 지금 값은 D327 행이 더해져 이미 54 / 55 입니다(반영 뒤 예측 53 / 55 는 그대로).

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1–13 992.1 의 SHA·크기·탐침 객체·로그·바탕 run·스테이지·관문·줄 번호·개수·장부·없음 사실 | `python3 -B scratch/p992/facts992.py` → `scratch/p992/_facts.out`(내 실행 출력) | ✅ 사실 |
| 10' 머리 설명 삽입은 234 줄 뒤 | `stage_sparc.py:228–236` 열람: §989 문단 끝이 234 줄 "the plan 987 SPARC stage manifest." | ✅ 사실 |
| 14·16·17 예측 919/37/6/81, 장부 449, SPARC_C 76·허용 68·시험 91 이 선례 꼴과 맞음 | python: 기록 981/987/989 의 파일 912·916·917, added 30·34·35, 사전 검사 3·12·3, 관문 78·79·80, 장부 434·442·444; before987/before989/지금 `stage_sparc.py` 의 SPARC_C 69·73·74, 허용 65·66·67; 시험 88·89·90 | ✅ 사실 |
| 15 RUN 532·EXPECT 267·S4_034/035 | `_calc.out`; 바탕 cmd RUN 528·EXPECT 265(`_facts.out`) | ✅ 사실 |
| 18 README 토큰 51 + 3, 26 README 검사의 `' fb 조각('` 머리를 바꿀 것 | `m4_sparc_fbadopt.py:139` 열람(`tail.startswith(' fb 조각(')`); README index 45 끝 "`--plan 989` 부터 스테이징됩니다." | ✅ 채택: le 문장 머리로 |
| 19 탐침 RUN 0 기준 2–5, cmd 파일의 물리 줄 4–7, `PROBE_J` lebuf 1·ledma 2 | `grep -n "" m4p991-sparc-p01.cmd` 열람: 4–7 줄이 lebuffer -M/컴파일·ledma -M/컴파일 | ✅ 사실(992.2-4 의 "탐침 명령 2–5" 는 RUN 0 기준) |
| 20 `-M` 로그가 그 파일만 의존 | `out/_log/02.out` = "lebuffer.o: src/src/bsd/dev/sparc/lebuffer.c", `04.out` = "ledma.o: src/src/bsd/dev/sparc/ledma.c" | ✅ 사실 |
| 21 반영 객체의 같음은 결과로만 말할 수 있음 | 992.2-6 이 판정 조건으로 둠 | ✅ 사실(이미 그렇게 계획) |
| 22 `original_ok(O)` 만 단위 인수 없음 | `grep -n "^def " m4_sparc_lem.py`: 133 gates(u, …), 138 data_check(u, …), 143 judge(u, …), 148 want_places(u), 293 original_ok(O) | ✅ 채택(내 오류 1) |
| 23–25 fbadopt 에서 바꿀 것(FBM 단위 함수 → LEM, `reloc_targets` 는 FBM; `f4_lines` 는 10/5 줄 검사 뒤 `runs[2:6]`·`exps[1:3]`, P991·L1/L3 단위 줄 거부; 이름 다섯; 기록 989/991; D326/D327; 장부 주석) | `m4_sparc_fbadopt.py` 60–364 열람(이번 세션) | ✅ 채택 |
| 27 회귀 107, 새 일 `('m4_sparc_sgadopt.py', 'compare', 989)`; `scratch/p989/re989.json` 은 없으므로 기록으로 기준 | `ls scratch/p989/re989.json` 없음; `regress.py:55–57`(106 단정), `:116`(`len(res) == 106`); `regress.out` 끝 "ALL True 106" | ✅ 사실·채택 |
| 28 plan 925 예외: `regress.py:96` 의 특별 기준(`scratch/p987/re925.json`)도 `scratch/p989/re925.json` 으로; 107 줄 일반 기준도 | `grep -n` 96·107 줄 열람 | ✅ 채택 |
| 29 verify991 지금 54 / 55, 반영 뒤 53 / 55 | `python3 -B scratch/p991/verify991.py` → BAD 는 "D326 last" 하나, 54/55 | ✅ 사실(내 오류 2) |
| 30 PROVENANCE 에서 L2 는 D327 의 재구성 묶음이며 원래 주인은 정하지 않음, L1 은 "시험한 p01 L1 후보" 가 맞지 않음으로 | 991.5 다시 읽음 | ✅ 채택(낱말) |
| 31 README "46 번째 항목" = python index 45 | `write989.py` 의 `RL[45]` 열람 | ✅ 사실 |
| 32 run 스크립트 12 줄의 지문 기준을 바꿀 것 | `run989.sh:12` 열람(`m4p988/p05-tools-post.txt`) | ✅ 채택: `m4p991/p01-tools-post.txt` |

**992.2 고침**:
- 6 의 판정 함수는 `original_ok(O)` 와 단위 인수 함수 넷입니다.
- 4 의 탐침 줄은 RUN 0 기준 2–5(파일 물리 줄 4–7)입니다.
- 7 의 회귀는 96·107 줄 기준을 p989 로 옮깁니다.
- 실행 스크립트 12 줄의 지문 기준은 `m4p991/p01-tools-post.txt` 입니다.
- README 검사 머리는 le 문장으로 바꿉니다.

### 992.5 결과(2026-12-07; 받아들임, 실기는 컴파일만; 기록 `09_validation/reconstruction/m4-sparc-le-adopt-20261207.json` b8b066dd)
- **내 오류(먼저)**:
  - (1)·(2) 는 992.4 에 적었습니다.
  - (3) `scratch/p992/edit_stage992.py` 가 넣은 `test_precheck_992` 의 기대 목록 차례가 틀렸습니다(`ledma.c` 를 `lebuffer.c` 앞에 둠; 이름 차례는 lebuffer 가 앞). 시험이 실패해 드러났고, 시험 파일의 그 한 줄만 고쳤습니다(고치기 전 파일 `scratch/p992/test_stage_sparc.after992-bad1.py`). 고치기 스크립트는 쓴 그대로 둡니다.
  - (4) 실행 스크립트를 만드는 python 이 두 번 멈췄습니다. 한 번은 `08_build/artifacts/m3p989` 자리 수를 6 으로 셈(실제 8)해서, 한 번은 새 머리 줄이 바탕 run 이름 `m3p989-cc` 를 담는데 단정이 그것까지 막아서입니다. 두 번 모두 파일을 쓰기 전에 멈췄습니다.
- **07**(`scratch/p992/write992.py`):
  - `sparc/src/bsd/dev/sparc/lebuffer.c`(ca552859)·`ledma.c`(31a21008)는 p01 바이트 그대로이고 모드 644 입니다.
  - PROVENANCE 1,374 행(4cfed063), MODIFICATIONS 909 줄(000ecd65), README 46 번째 항목에 le 문장(291621ad, 줄바꿈 60)을 더했습니다. 보존본은 `scratch/p992/*.before992` 입니다.
- **`stage_sparc.py`**(`scratch/p992/edit_stage992.py`; 바뀐 옛 줄 [356, 2427, 2428, 3849, 4037] 단정):
  - `stage_sparc.py` 4,081 줄(e1eca901), `test_stage_sparc.py` 4,482 줄(f4d530e3), 시험 91 OK(`scratch/p992/test_stage.out`).
- **스테이지·관문**: `m3p992-stage` 919·`replaced` 73·`added` 37·사전 검사 6 / 6(`scratch/p992/stage.out`). 관문 81 모두 참(새 `sparc989`).
- **run** `m3p992-cc`(`scratch/p992/run992.sh`): RUN 532 상태 모두 0, 지문 pre = post = §991 p01 post.
- **반영 비교**(새 도구 `m4_sparc_leadopt.py` bf86471b 367 줄, fbadopt 와의 차이 `scratch/p992/leadopt-vs-fbadopt.diff` 310 줄, 생성기 `gen_leadopt.py`; 시험 `test_m4_sparc_leadopt.py` d4a62da8 8 OK):
  - 두 번 바이트째 같고, 열 개 받아들임 열쇠 모두 참, **accepted**.
  - 바탕 265 객체가 파일째 같고, 명령 0–527 의 상태·로그가 같습니다.
  - lebuf·ledma 는 둘 다 'supported' 로, L1 OBJECT_MATCH, 탐침 객체와 코드·파일이 같고(stab 36·41), 로그는 탐침 02–05 와 같습니다.
  - **M4 장부 449 = OBJECT_MATCH 424 + CBI 25**.
- **회귀** `scratch/p992/regress.py`: **ALL True 107**(새 일 989 는 기록과 같고 도구 차이는 `stage_sparc.py` 만; plan 925 예외는 예측대로).
- **독립 검증** `scratch/p992/verify992.py`(92a180e4) **40 / 40**(`_verify992.out`).
- **앞 검증기** verify991 본문 **53 / 55**(`scratch/p992/_verify991-after992.out`; 예측대로 "D326 last" 와 git 만 BAD).
- **열린 것**: `_ResetDebug`·`_debugger_le_init` 의 원래 주인(L2 대 L3), 가칭 이름, 뒤의 이름 없는 두 항목(M6 쪽). §985–§992·D320–D327 은 커밋 전입니다.

## 993. M4-SPARC-63 — D329: kdp 조각(sparc-249·250, `kdp_machdep` 꼴 16 항목)의 바이트 탐침, 한 파일 꼴(코딩 전 계획, 2026-12-07; 07 불변, 실기는 컴파일만; §980 `__bss` 판정 꼴에 `__TEXT,__const` 를 더함)

### 993.1 사실(python; `scratch/p993/facts993.py` → `_facts.out`, `facts993b.py` → `_factsb.out`, `facts993d.py` → `_factsd.out`, 셈 `calc993.py` → `_calc.out`)
- **텍스트** [0xf0094288, 0xf00947cc) 1,348 B, 항목 16(이름 있는 외부 14 는 모두 `O.single` 로 한 주소, 이름 없는 둘은 0xf009444c·0xf009450c 각 192 B; 크기 합 = 1,348):
  - `_kdp_printf` 136, `_kdp_exception` 176, `_kdp_exception_ack` 140, (이름 없음) 192, (이름 없음) 192, `_kdp_machine_read_regs` 84, `_kdp_machine_write_regs` 52, `_kdp_machine_hostinfo` 132, `_kdp_panic` 48, `_kdp_reboot` 32, `_kdp_intr_disbl` 28, `_kdp_intr_enbl` 44, `_kdp_en_send_pkt` 24, `_kdp_en_recv_pkt` 28, `_kdp_us_spin` 20, `_kdp_flush_cache` 20.
  - 앞은 `_vol_check_set_poll`(0xf0094270, 끝이 바로 T0), 뒤는 받아들인 `_miniMonReboot`(0xf00947cc, §957)입니다.
  - 부름(직접 call 낱말): 이름 있는 13 개는 `_kdp_packet`·`_kdp_raise_exception` 에서만 불리고, `_kdp_printf` 는 직접 부름이 없습니다. 이름 없는 둘은 각각 `_kdp_machine_read_regs`(0xf00945f0)·`_kdp_machine_write_regs`(0xf0094644)에서만 불립니다.
- **해독 요지**(`_facts.out`; 구조 대응은 Darwin 0.1 `machdep/ppc/kdp_machdep.c` 와 07 x86 `kdp_machdep.c` 를 구조 참고로만 읽은 것):
  - `_kdp_printf`: `prf(format, ap, 8, &p)`, `*p++ = 0`, 이어 `cnputc` 되풀이. 버퍼는 `__bss` 0xf0131268(이미지 기호 없음).
  - `_kdp_exception`: 국소 `%fp-24` 에 12 B `bcopy`, 머리 필드, `len` 에 12 를 쓰고 다시 28 을 씀, `n_exc_info` 1, `exc_info[0]` 네 낱말(마지막이 [%fp+0]), `bcopy(rq, pkt, len)`, `kdp+24` 에 1, `*remote_port = kdp+20`, `*len`. 틀 크기 120(국소 16 B; 국소 없는 함수 104, 8 B 국소 112).
  - `_kdp_exception_ack`: `len <= 7`(부호 없는 비교)이면 돌아감, 8 B `bcopy`, `is_reply` 가 0 이면 돌아감, `request` 가 13(`KDP_EXCEPTION`)도 11(`KDP_SUSPEND`)도 아니면 돌아감, 이어 `seq == kdp.exception_seq` 이거나 `request == 11` 이면 `exception_ack_needed = 0`, `exception_seq + 1`.
  - 이름 없는 둘: `memcpy(state, <__const 0xf00f4e68>, 76)` 뒤 `kdp.saved_state`(kdp+12) 와 `state` 사이에 19 낱말을 하나씩 옮깁니다(첫째는 saved → state, 둘째는 state → saved; 둘째도 먼저 `state` 를 0 상수로 덮음).
  - `_kdp_machine_read_regs`: 맛 1 → 첫째 static, 크기 76; 맛 2 → `memcpy(data, <__const 0xf00f4eb8>, 272)`, 크기 272; 그 밖 3. `_kdp_machine_write_regs`: 맛 1 → 둘째 static, 0; 맛 2 → 0; 그 밖 3.
  - `_kdp_machine_hostinfo`: `machine_info.max_cpus` 까지 `machine_slot[i]`(32 B) 가운데 `is_cpu` 인 것의 비트와 첫 `cpu_type`·`cpu_subtype`(Darwin ppc 와 같은 꼴).
  - `_kdp_panic`: `safe_prf("kdp panic: %s\n", msg)` 뒤 `boot(1, 12, "")`. `_kdp_reboot`: `boot(1, 4, "")`(`RB_BOOT`·`RB_NOSYNC`·`RB_HALT` 값은 07 `bsd/sys/reboot.h`).
  - `_kdp_intr_disbl`: `splusclock()` 뒤 `vac_flushall()`, 첫 값을 돌려줌. `_kdp_intr_enbl`: `en_reset(1)`, `debugger_le_init()`, `vac_flushall()`, `splx(s)`. 나머지는 `en_send_pkt`·`en_recv_pkt`·`us_spin`·`vac_flushall` 감싸개.
- **자료** `__data` [0xf0112880, 0xf01128a0) 32 B(SCCS 구간 2 안): "kdp panic: %s\n\0"(15 B) 뒤 +16·+24 에 빈 글 둘(각 1 B), 나머지 0, 기호 없음; 다음은 `_miniMonMDCommands`(0xf01128a0). 앞 객체의 글은 0xf011287a 에서 끝납니다. 객체 `__data` 는 25 B 로 예측합니다(8 B 맞춤 글 셋).
- **`__TEXT,__const`** [0xf00f4e68, 0xf00f4fc8) 352 B 모두 0, 기호 없음, 바로 앞·뒤 바이트는 0 아님; 76 B(+0)와 272 B(+80) 두 0 상수로 봅니다(`struct regs` 19 낱말 = 76, `struct fpu` = 272, SDK `mach/sparc/thread_status.h` 의 `SPARC_THREAD_STATE_REGS` 1·`SPARC_THREAD_STATE_FPU` 2).
- **`__bss`**: 0xf0131268 에서 512 B 로 봅니다. 앞 객체의 마지막 참조는 0xf0131264(`_vol_check_*`, 4 B, 틈 0), 다음 참조는 0xf0131468(`_clock_timer_init` 등) = 0xf0131268 + 512 입니다(엄격한 `sethi` 추적; 거친 추적의 0xf0131404 `_setconf` 는 분기 지연 칸의 `sethi` 로 생긴 거짓 짝임을 해독으로 확인). 그 사이 이미지 기호는 없습니다.
- **`__common` 참조**: `_kdp`(0xf013c400; +12 `saved_state`, +20 `exception_port`, +22 `exception_seq`, +24 `exception_ack_needed` — 07 `kern/kdp_internal.h` 의 차례와 맞음), `_machine_info`, `_machine_slot`.
- **바탕**: `m3p992-stage`(919, manifest 2a292e45…, §992 기록 b8b066dd 의 입력과 같음), 지문 `08_build/artifacts/m3p992/tools-post.txt`(999e6571, 기록 입력과 같음). 탐침 경로 `src/machdep/sparc/kdp_machdep.c` 는 바탕에 없습니다(바탕에는 `src/machdep/i386/kdp_machdep.c` 만).
- **이름**: `_kdp_getstate`·`_kdp_setstate`·`_rdpPrintfBuf` 는 이미지 이름이 아닙니다(가칭으로 쓸 수 있음).
- **앞 검증기 기준점**(D246): verify992 본문 지금 38 / 40(`scratch/p993/_verify992-now.out`; D329 가 더해져 "D327 last", 커밋 뒤라 git 이 BAD).

### 993.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_kdpm.py`; §980 `m4_sparc_rdm.py` 를 바탕으로 단위 하나, `__TEXT,__const` 를 더함)
1. **후보 글** `scratch/p993/iter/pNN/kdp_machdep.c`(꼴 K1, 한 파일; 원본 바이트에서 씀, D024·D237): 07 의 머리 파일(`kern/kdp_internal.h`·`mach/sparc/thread_status.h`·`mach/machine.h`·`sys/reboot.h` 등)을 쓰고, 함수 차례는 원본 차례, 이름 없는 둘은 가칭 static `kdp_getstate`·`kdp_setstate`(형 `struct sparc_thread_state_regs *`), `_kdp_printf` 의 버퍼는 함수 안 `static char rdpPrintfBuf[512]`(가칭). 첫 가설:
   - `kdp_exception` 의 국소는 `kdp_exception_t aligned_pkt;`(12 B; 틀 120 과 맞음; Darwin ppc 의 28 B 묶음은 틀 128 을 낼 것으로 봄), `hdr.len = sizeof (*rq)` 뒤 `+= n_exc_info * sizeof (kdp_exc_info_t)`.
   - `kdp_exception_ack` 은 위 해독의 두 조건을 C 조건 두 개로 씀.
   - 두 static 의 0 상수는 `*state = (struct sparc_thread_state_regs) { 0 };`, 맛 2 는 `(struct sparc_thread_state_fpu) { 0 }` 꼴(GNU 복합 리터럴; 07 x86 파일과 Darwin 이 같은 꼴을 쓰고, GCC 2.7 이 같은 상수를 하나로 묶는지는 바이트로 봄).
   - 파일 이름·자리·static·변수 이름은 가칭입니다. 글이 Darwin 글과 가까워지더라도 이 탐침은 scratch 에만 두며, 07 반영 때 고지를 따로 결정합니다(D329).
2. **단위** `kdp`(열쇠 K): 텍스트 16 항목(외부 14, 국소 2), `__data` 0xf0112880(길이 25–32 허용, 원본 나머지 0, 재배치 없음, 글 셋 0·16·24), `__TEXT,__const` 0xf00f4e68 352 B(재배치 없음, 원본과 같은 0), `__bss` 0xf0131268 512 B(국소 기호 하나, 이름은 `_rdpPrintfBuf` 또는 GCC 가 붙인 `_rdpPrintfBuf.N`), 자료 기호 없음.
3. **도구**(`m4_sparc_rdm.py` 를 옮겨 고침; 차이를 `scratch/p993/kdpm-vs-rdm.diff` 로 남김):
   - 바탕 `m3p992-stage`(pin 2a292e45…, §992 기록과 같음을 단정), 지문 기준 `m3p992/tools-post.txt`, 앞 기록 §992(b8b066dd), MAX_ITER 12.
   - `-M`·컴파일 두 줄(G1X `machdep.c` 줄에서 원본 경로만 바꿈), run `m4p993-sparc-pNN`, 출력 `P993pNN__K__kdp.o`.
   - 관문: MH_OBJECT·SPARC; 구역은 정확히 `__TEXT,__text` 1,348·`__TEXT,__const` 352·`__DATA,__data`(25–32, 보통 구역)·`__DATA,__bss` 512(zero-fill); 정의는 위와 같음; `__data`·`__const` 재배치 없음; 그 밖의 기호는 외부 미정의(값 0) 또는 원본 이름의 외부 COMMON; 국소 이름이 이미지 이름이 아님; 외부 재배치가 국소를 가리키지 않음; 고정 자리가 맞춤의 배수; 이름 겹침 없음.
   - 판정: l1_sparc 에 네 구역을 원본 자리에 고정(텍스트만 기호로 셈, §958 꼴)하고, `OBJECT_MATCH` 이면 'supported'; 함수가 모두 MATCH 이되 `_kdp_printf` 하나만 `MATCH_UNVERIFIED`(`__bss` 만 미검증)이고 이유가 정확히 `['__DATA,__bss: unverified']` 이면 'text, data and const supported, bss unverified'(§980 꼴); 그 밖은 'not supported'. `__data`·`__const` 는 재배치를 뺀 바이트가 원본과 같고 원본 구간의 나머지가 0 인지 따로 봅니다.
   - `original_ok`: 함수 16 의 자리·연속, [T0, T1) 안 기호가 정확히 외부 이름 14, 앞 `_vol_check_set_poll` 이 T0 에서 끝남, T1 에 `_miniMonReboot`; 자료 구간 안 기호 없음·글·나머지 0·D1 에 `_miniMonMDCommands`; `__const` 구간 모두 0·기호 없음·앞뒤 바이트 0 아님; `__bss` 구간 안 기호 없음.
   - 시험 `test_m4_sparc_kdpm.py`(순수 함수와 원본 검사; 음성 사례 포함).
4. **실기** `scratch/p993/run993.sh`(`run991.sh` 꼴): 돌리기 전 LOCK·gnfsd 확인, 지문 앞뒤, RUN 2·EXPECT 1.
5. **되풀이**: 'supported'(또는 bss 만 미검증)가 아니면 원본 해독과 객체 해독을 맞대어 까닭을 적고 글을 고칩니다(최대 12; 되풀이마다 이 절에 적음). 지지되면 멈춥니다.
6. **기록**: 지지된 되풀이의 비교를 두 번 돌려 바이트째 같으면 `09_validation/reconstruction/m4-sparc-kdpm-993-20261207.json` 에 둡니다.
7. **독립 검증** `scratch/p993/verify993.py`(verify992 의 Mach-O 읽기·재배치 평가를 옮김; 프로젝트 도구 없음): 기록·run·지문·스테이지(= 바탕 + 후보), 원본 검사, 구역·정의, 텍스트 재배치 평가(네 구역을 원본 자리에 둠; `__bss` 는 자리만 가정), `__data`·`__const` 바이트, `__bss` 크기·국소 기호, 결정·계획·git.
8. **앞 검증기**(D246) verify992 본문 예측: 지금과 같이 **38 / 40**("D327 last"·git BAD; git 은 새 도구 파일로 차이가 더 늘 뿐 한 검사).

### 993.3 하지 않는 것
07·`stage_sparc.py`·앞 기록·도구·검증기는 바꾸지 않고, 링크·부팅·받아들임·커밋도 하지 않습니다. 원래 파일 이름과 나눔(`_kdp_printf` 를 같은 파일로 둘지), static·버퍼 이름, Darwin 글과의 관계에 따른 고지는 이 탐침으로 정하지 않습니다. `__bss` 의 자리는 탐침에서 미검증으로 남을 수 있습니다(07 반영 때 §825·D188 꼴의 추론 여부를 따로 결정).

### 993.4 codex 교차검토(gpt-6.1-sol, 읽기 전용) 판정과 계획 고침
- **내 오류(먼저)**:
  - (1) 993.1 `__bss` 항목의 "엄격한 `sethi` 추적; 거친 추적의 0xf0131404 `_setconf` 는 … 거짓 짝" 은 틀렸습니다. 엄격한 추적(`_factsd.out`)도 그 짝을 찍습니다(분기 처리 뒤 지연 칸의 `sethi` 를 다시 잡음). 거짓 짝은 원본 해독으로만 확인했고, 추적기는 구간 안 참조가 없다는 증명이 아닙니다.
  - (2) 993.2-1 의 "Darwin ppc 의 28 B 묶음은 틀 128" 은 근거 없는 예측이었습니다. 이 조각의 틀(104·112·120)에 맞춘 모형 104 + 8 B 올림(n)으로는 28 B 가 136 이고, 12 B 와 16 B 가 모두 120 입니다. 그러므로 120 은 12 B 국소를 하나로 정하지 못합니다.
  - (3) 993.1 의 `_kdp_machine_read_regs` 에 맛 1·2 가 0 을 돌려준다는 것을, `_kdp_machine_hostinfo` 에 "`hostinfo->cpu_type` 이 0 일 때만 옮김(`cpus_mask` 만 지움)" 을 적지 않았습니다.
  - (4) 993.2-4 는 `run991.sh` 꼴이 gnfsd 를 확인한다고 적었으나, `run991.sh` 에는 gnfsd 검사가 없습니다(LOCK 만, 7 행).
  - (5) 993.2-3 에 l1 이 `__TEXT,__const` 를 이름 없는 "함수"(`<section start>`)로 판정 목록에 넣는다는 것과, 사용자 고정 `__bss` 는 늘 미검증이라 이 꼴로는 OBJECT_MATCH 가 나올 수 없다는 것을 적지 않았습니다(`l1_sparc.py` 240–242·292–325 행).

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1 틀 모형: 0·8·12·16·28 B → 104·112·120·120·136 | `check_codex1.py` → `_check_codex1.out` c1 | ✅ 채택(내 오류 2) |
| 2–7 사실 스크립트 다시 돌림이 같음, 크기 16 개·합 1,348, 이웃, 부름, `_kdp_printf`·`_kdp_exception` 해독 | 내 `_facts.out`·`_calc.out`(내가 돌린 출력)과 같은 값; `_vol_check_set_poll` 끝 = T0 은 `_calc.out` 과 `_facts.out` 첫 행 | ✅ 사실 |
| 8 12 B 국소면 마지막 낱말이 [%fp+0] 으로 넘침(-24+28 = 4) | c8 | ✅ 사실(가설로 적음) |
| 9 120 은 12 B 국소를 정하지 못함; 다른 꼴도 가능 | c1(12·16 B 모두 120) | ✅ 채택: 되풀이 후보에 16 B 꼴을 둠 |
| 9' NeXT 2.7.2 로컬 선택에 `function.c`·백엔드 없음 | c9/24: 매니페스트 7 행(libgcc2 용 14 파일), 로컬 트리에 `varasm.c`·`function.c` 없음 | ✅ 사실 |
| 10 ack 조건(13·11), 11 두 static 모두 먼저 0 상수 복사 | `_facts.out` 80–210 행대(내 해독), `_calc.out` 열거 값 | ✅ 사실 |
| 12 read_regs 맛 1·2 는 0 을 돌려줌 | `_facts.out` 0xf0094610–0xf0094614(`st %o0,[%i3]; clr %i0`) | ✅ 채택(내 오류 3) |
| 13 write_regs 는 `*size` 를 쓰지 않음 | `_facts.out` 0xf0094620–0xf0094650 | ✅ 사실 |
| 14 hostinfo 는 `cpu_type` 이 0 일 때만 옮김 | `_facts.out` 0xf009469c–0xf00946a4(`ld [%i0+4]; cmp 0; bne`) | ✅ 채택(내 오류 3) |
| 15–16 panic·reboot·intr 부름 | `_facts.out` 0xf00946d8–0xf00947c8 | ✅ 사실 |
| 17 kdp 오프셋 맞음; `_facts.out` 의 `_kdp+2` 같은 주석은 틀림 | c17: kdp+22−2 = 0xf013c414, +2 = 0xf013c418; 주석은 `sethi` 추적의 낡은 값 | ✅ 사실(주석을 증거로 쓰지 않음) |
| 18–19 자료 25 B 는 예측, 앞 글 끝 0xf011287a, SCCS 구간 2 | `_facts.out` 자료 행, `_calc.out` | ✅ 사실(SCCS 범위 값은 codex 가 §962 기록에서 읽은 것; 계획에는 "구간 2 안" 만 씀, §990 기록 `data_sccs` [2] 로 확인) |
| 20 `__const` 352 = 76 + 4 + 272 | `_calc.out` | ✅ 사실 |
| 21 `__bss` 512 는 그럴듯하나 증명 아님 | `_factsd.out`·`_calc.out`; 원본에 기호 없음 | ✅ 채택: 가설로 적음 |
| 22 `_setconf` 짝은 거짓 | c22: 0xf00a7060 `be 0xf00a7080`, 0xf00a707c `sethi` 는 0xf00a7078 `b 0xf00a7110` 의 지연 칸 | ✅ 사실 |
| 23 엄격한 추적도 그 짝을 찍음 | c23 True | ✅ 채택(내 오류 1) |
| 24 같은 꼴 구조 상수는 GCC 2.7.2.3 `varasm.c` 에서 묶임 | 로컬에 `varasm.c` 없음(c24); 외부 URL 은 열지 않음 | ⚖️ 미확인: 가정하지 않고 바이트로 봄(계획 그대로) |
| 25 NeXT `nextstep.h` 는 구조 상수를 `.const` 로 보냄, `-fwritable-strings` 는 STRING_CST 만 | c25: `nextstep.h` 475–477·624–639·657–672 열람 | ✅ 사실 |
| 26 함수 안 static 은 `_이름.N` 국소 `__bss` | c26: `V992__L2_341__miniMon.o` `__bss` 기호 `_buf.22`·`_mm_line`, 원본 글 `static char buf[512];` | ✅ 사실 |
| 27–28 바탕 핀·경로·컴파일 깃발 | `_calc.out` 11–19 행; §992 의 `m3p992-cc.cmd` ledma 줄에 `-fwritable-strings`·`-g`·`-O2`·`-fno-omit-frame-pointer`(앞서 grep) | ✅ 사실 |
| 29–30 `gates` 에 넷째 구역, `__bss` 재배치 0, 빈 글은 명시 | `m4_sparc_rdm.py` 145–190·130–142 행 열람 | ✅ 채택: 고침 2 |
| 31 고정한 보통 `__TEXT,__const` 는 l1 이 바이트로 비교 | `l1_sparc.py` 209–212·244–289 행 열람 | ✅ 사실 |
| 32 `__const` 가 `<section start>` 함수로 나옴 | `l1_sparc.py` 292–325 행 | ✅ 채택(내 오류 5) |
| 33 사용자 고정 `__bss` 는 미검증 → OBJECT_MATCH 불가 | `l1_sparc.py` 240–242·326–337 행 | ✅ 채택(내 오류 5): 기대 판정은 bss 만 미검증 |
| 34 `want_places`·`compare_unit`·`judge`·R0 제거 등 | `m4_sparc_rdm.py` 241–279 행 열람 | ✅ 채택(도구 작업 목록) |
| 35 verify992 의 짝 재배치 형을 검사하지 않음 | c35: `verify992.py:214` `pair = rl[i + 1] if t in (2, 3)` | ✅ 채택: verify993 에서 짝 형(HI22 뒤 PAIR) 단정 |
| 36 `run991.sh` 에 gnfsd 검사 없음 | c36: LOCK 7 행만, gnfsd 0 회 | ✅ 채택(내 오류 4) |
| 37 비교 출력 경로를 따로 | `m4_sparc_lem.py:363`(같은 단정) | ✅ 사실(선례대로 `cmp-pNN.json`·`cmp-pNNb.json`) |
| 38 verify992 예측 38 / 40 | 내 실행 `_verify992-now.out` 38/40 | ✅ 사실 |
| 39 검증기 종료 상태가 BAD 를 반영하지 않음 | c39: `verify992.py` 에 `sys.exit` 없음 | ✅ 채택: verify993 은 BAD 가 있으면 1 로 끝냄 |
| 40 993.3 의 한계 적절 | 993.3 다시 읽음 | ✅ 사실 |

**993.2 고침**:
1. **후보 글**: 첫 가설은 그대로 12 B 국소(`kdp_exception_t aligned_pkt;`)입니다. 틀 120 이 16 B 꼴(예: `kdp_exception_t aligned_pkt; unsigned pad;` 따위)과 가르지 못하므로, 텍스트가 어긋나면 되풀이 후보로 둡니다. 함수 몸은 위 해독(고친 3)대로입니다.
2. **관문**: 구역 넷(`__TEXT,__text` 1,348·`__TEXT,__const` 352 보통·`__DATA,__data` 25–32 보통·`__DATA,__bss` 512 zero-fill). 정의: 텍스트 16(외부 14·국소 2), `__bss` 국소 하나(`_rdpPrintfBuf` 또는 `_rdpPrintfBuf.<수>`, 오프셋 0), `__data`·`__const` 정의 없음. `__data`·`__const`·`__bss` 재배치 0. `__data` 는 글 셋(0 "kdp panic: %s\n\0", 16 "\0", 24 "\0")을 명시해 `data_check` 로, `__const` 는 같은 검사로 352 B 가 원본과 같은지 봅니다.
3. **판정**: 기대 판정은 'text, data and const supported, bss unverified' 입니다. 조건은 다음과 같습니다.
   - l1 이유가 정확히 `['__DATA,__bss: unverified']` 입니다.
   - `__TEXT,__text` 함수 16 이 자리·범위대로이고, `_kdp_printf` 만 `MATCH_UNVERIFIED`(`__bss` 만 미검증)이며 나머지는 MATCH 입니다.
   - `__TEXT,__const` 의 `<section start>` 항목은 MATCH 입니다.
   - 자료·상수 검사와 stderr 가 깨끗합니다.
   - 'supported' 는 l1 이 OBJECT_MATCH 일 때만 쓰며, 이 꼴로는 나오지 않으리라 예측합니다.
4. **실기**: `run993.sh` 는 `run991.sh` 꼴에 `pgrep -c gnfsd` ≥ 1 검사를 더합니다.
5. **verify993**: 짝 재배치의 형을 단정하고, BAD 가 하나라도 있으면 종료 상태 1 로 끝냅니다. `__bss` 는 512 B 자리 가정으로만 평가합니다.

### 993.5 결과(2026-12-07; p01 에서 기대 판정, 실기는 컴파일만, 07 불변; 기록 `09_validation/reconstruction/m4-sparc-kdpm-993-20261207.json` 1d7684c7)
- **내 오류(먼저)**:
  - (1)–(5) 는 993.4 에 적었습니다.
  - (6) verify993 첫 판의 `__bss` 재배치 검사 이름에 "HI22/LO10 짝과 ldsb 의 LO10" 이라는 꼴을 확인 없이 적었습니다(검사는 개수와 범위만 봄). 객체를 열어 보니 HI22 0x18·LO10 0x1c·LO10 0x48 이었고, 검사 이름과 조건을 이 세 항목(주소·형)으로 고쳐 다시 돌렸습니다(고치기 전 `scratch/p993/verify993.py.bak-1`).
  - (7) 시험의 `original_ok` 음성 사례 `BSS` 첫 값 (0xf0131000, 0x300)을 그 구간에 기호가 있는지 보지 않고 골랐습니다. 돌리기 전에 (0xf012f1f0, 16)으로 바꿨고, 이 값에서 `original_ok` 가 거짓이 됨을 시험이 보입니다.
  - (8) 도구 첫 판의 `gates()` 에 쓰지 않는 줄(`nrel`) 하나가 있어 컴파일 확인 전에 지웠습니다.
- **도구** `10_tools/reconstruction/m4_sparc_kdpm.py`(10816386, 517 줄; rdm 과의 차이 `scratch/p993/kdpm-vs-rdm.diff` 565 줄), 시험 `test_m4_sparc_kdpm.py`(3c22a18a, 153 줄) **8 OK**(`scratch/p993/test_kdpm.out`).
- **후보** `scratch/p993/iter/p01/kdp_machdep.c`(386c79e5, 288 줄): 993.4 고친 1 의 첫 가설(12 B 국소) 그대로, 함수 차례는 원본대로, 정적 둘은 가칭 `kdp_getstate`·`kdp_setstate`, 함수 안 `static char rdpPrintfBuf[512]`.
- **스테이지** `m4p993-p01-stage` 920(= 919 + 1). **run** `m4p993-sparc-p01`(`scratch/p993/run993.sh` c359d30d; LOCK 없음, gnfsd 1): RUN 2 상태 `00 0 01 0`, 지문 pre = post = m3p992 post. 되풀이는 p01 한 번입니다.
- **비교**(두 번, `cmp-p01.json` = `cmp-p01b.json` 바이트째 같음, 출력도 같음):
  - 전역 검사 다섯 참, run_ok 참, stderr 비어 있음, 관문 모두 참.
  - 구역: `__text` 1,348(재배치 87)·`__bss` 512·`__const` 352·`__data` 25, 뒤 셋 재배치 0.
  - `__bss` 정의 `_rdpPrintfBuf.24`(국소, 0). COMMON 은 `_master_cpu` 하나(`kern/cpu_number.h:61` 의 잠정 정의, 원본 이름).
  - l1 NOT_MATCH, 이유 정확히 `['__DATA,__bss: unverified']`. 텍스트 16 함수 중 `_kdp_printf` 만 MATCH_UNVERIFIED(바이트 0·참조 차이 0), 나머지 15 와 `__const` 의 `<section start>` 는 MATCH. `__data`·`__const` 검사 참. `__bss` 참조 3.
  - **판정 'text, data and const supported, bss unverified'**(예측대로; 'supported' 아님).
- **독립 검증** `scratch/p993/verify993.py`(77de8f71, 238 줄; 짝 형 단정, BAD 면 종료 1) **27 / 27**(`_verify993.out`, 종료 0).
- **앞 검증기** verify992 본문 **38 / 40**(`scratch/p993/_verify992-after993.out`; 예측대로 "D327 last" 와 git 만 BAD, git 출력에 kdpm 새 파일 둘이 더해짐).
- **열린 것**: `_kdp_printf` 가 같은 파일인지, `__bss` 512 B 범위(가정), 정적·버퍼·파일 이름(가칭), 07 반영 시 머리말(Darwin ppc 와 가까운 글이면 APSL 고지, D233 선례)과 `__bss` 추론 판정의 꼴(CBI 근거). 07 반영은 사용자 결정이 있어야 합니다. 커밋 전입니다.

## 994. M4-SPARC-64 — D330 반영: kdp 조각을 SPARC 덮어쓰기 새 파일 `kdp_machdep.c` 로, 고지를 붙인 p02 탐침 뒤 267 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-07; 실기는 컴파일만, 07 본 트리 불변; §981 꼴에 m68k plans 530–531 의 `darwin01+authored` 고지 꼴)

### 994.1 사실(python; `scratch/p994/facts994.py` → `_facts.out`, 예측 셈 `scratch/p994/calc994.py` → `_calc.out`)
- **탐침 글 p01** `scratch/p993/iter/p01/kdp_machdep.c`: 386c79e5, 288 줄, 6,521 B, ASCII, 줄 끝 공백 없음, 모드 664이고, 기록 993 의 `source_sha256` 와 같습니다.
  - 머리 주석은 1–9 줄이고 10 줄은 빈 줄, 11 줄부터 `#import` 입니다.
  - 탐침 객체 `08_build/runs/m4p993-sparc-p01/out/P993p01__K__kdp.o` 5234bb4f: `__text` 1,348(재배치 87)·`__bss` 512·`__const` 352·`__data` 25(뒤 셋 재배치 0), stab 777, COMMON `_master_cpu`(8).
  - 탐침 로그: `-M` stdout 2,768 B, 컴파일 stdout 0 B, stderr 둘 0 B. 탐침 명령 `m4p993-sparc-p01.cmd` 4e869f8c, 지문 p01 post = m3p992 post 999e6571.
  - 기록 `m4-sparc-kdpm-993-20261207.json` 1d7684c7(plan 993, `['D329']`, p01, 'text, data and const supported, bss unverified', supported 거짓).
- **Darwin 글과의 거리**(difflib 비율, 공백을 접은 비지 않은 줄; `_facts.out`):
  - ppc 와: `kdp_printf` 0.941, `kdp_exception` 0.852, `kdp_exception_ack` 0.769, `kdp_machine_hostinfo` 1.0, `kdp_reboot` 1.0, `kdp_us_spin` 1.0, `kdp_panic` 0.824, `kdp_machine_write_regs` 0.75, `kdp_intr_enbl` 0.769, `kdp_flush_cache` 0.727, `kdp_machine_read_regs` 0.652, `kdp_intr_disbl` 0.615.
  - 07 i386 과: `kdp_en_send_pkt`·`kdp_en_recv_pkt` 1.0(이 프로젝트의 D016 글, i386 275·282 줄, 파일 da5772be).
  - 정적 둘(`kdp_getstate`·`kdp_setstate`)은 ppc 에 짝이 없고 i386 과 0.15 입니다(바이트에서 씀).
  - 따라서 이 글은 Darwin 0.1 글에서 왔다고 보아야 합니다. AGENTS.md 에 따라 07 에는 고지와 출처 기록이 함께 가야 하고, D030 예외(Darwin kernel/machdep 밖의 Darwin 전용 파일)는 해당하지 않습니다.
- **ppc 파일** `01_resources/upstream/darwin01/kernel/machdep/ppc/kdp_machdep.c`(4ddef70f, 592 줄):
  - 1–23 줄 APSL 고지(줄 끝 공백 5·13·21 줄), 24 줄 빈 줄, 25–42 줄 Apple 1997·NeXT 1994 고지와 이력, 43 줄은 공백 한 칸.
  - m68k 07 파일의 1–23 줄은 이 1–23 줄과 같고, 25 줄은 `/* Modified 2026-10-26: see 07_kernel/MODIFICATIONS.md */` 입니다(plans 530–531 꼴).
  - 함수 자리(유형 줄–닫는 괄호): `kdp_printf` 83–101, `kdp_exception` 104–142, `kdp_exception_ack` 144–168, `kdp_machine_read_regs` 223–250, `kdp_machine_write_regs` 303–327, `kdp_machine_hostinfo` 329–350, `kdp_panic` 352–360, `kdp_reboot` 363–367, `kdp_intr_disbl` 369–373, `kdp_intr_enbl` 375–379, `kdp_us_spin` 381–385, `kdp_flush_cache` 399–404. 차례는 `kdp_printf` 가 맨 앞입니다(원본 SPARC 차례와 같음; `_kdp_printf` 가 같은 파일이라는 단서이지 증명은 아님).
- **`__bss`**(§825 `zerofill_sparc.analyse`, 탐침 객체, 읽기만):
  - 참조 3(HI22 지역 1·LO10 지역 2), 문제 없음, scattered 없음.
  - 후보 [0xf0131268, 0xf0131468), 검사 일곱 참, 음성 검사 잡힘(`__TEXT,__text` 28 의 LO10).
  - 앞 후보 32 개(§981 의 31 + §981 R1 [0xf013179c, 0xf0131808))와 겹침 없음, 결론 `reference-inferred`.
  - 이웃: 아래 `V815__L2_373__vol.o` [0xf0131250, 0xf0131268)(정확히 맞닿음; 텍스트 왼쪽 이웃 `_vol_check_set_poll` 도 vol), 위 `V964__S4_020__machdep.o` [0xf0131498, 0xf013149c).
  - 바탕 run `m3p992-cc` 에서 `__bss` 가 비지 않은 객체 32 개 = 앞 후보 32 개(빠짐·남음 없음).
- **07 자리**: `07_kernel/v183.34/sparc/src/machdep/sparc/kdp_machdep.c` 는 없고, common 덮어쓰기·07 본 트리의 `src/machdep/sparc/kdp_machdep.c` 도 없습니다. 디렉터리에는 19 개가 있습니다. `kdp_machdep|rdpPrintfBuf` grep 은 07 SPARC·common 덮어쓰기에서 0 건, `m3p992-stage/src/machdep/sparc` 에 kdp 파일 없음, README 에 `kdp` 0 번, PROVENANCE 의 kdp_machdep 행은 i386·m68k 둘뿐입니다.
- **바탕 run** `m3p992-cc`: RUN 532·EXPECT 267, 마지막 `V992__S4_035__ledma.o`, cmd 850fc7be, 주석 줄 1, `kdp_machdep` 0 번. DONE `m3p992-cc 532`, FAILED 없음.
- **스테이지** `m3p992-stage`: 919, `replaced` 73·`added` 37, 사전 검사 6, manifest 2a292e45. **관문** 81(plan 992).
- **`stage_sparc.py`** 4,081 줄(e1eca901), `SPARC_C` 76(끝 `ledma.c` 992), 허용 계획 68.
  - 바뀔 옛 줄 다섯: 361(`SPARC_C` 끝), 2436(`ts`), 2437(`pre`), 3876(관문 사슬 끝), 4064(허용 계획).
  - 더할 자리: 머리 설명 237 줄(§992 문단 끝) 뒤, `LE992` 끝 줄 뒤, `def cmd_cmd` 3735 줄 앞(`precheck_992` 뒤).
  - 시험 파일 4,482 줄(f4d530e3), 시험 91.
- **문서**: PROVENANCE 1,374 행(4cfed063), MODIFICATIONS 909 줄(000ecd65), README 줄바꿈 60·항목 61(291621ad; 46 번째 항목 끝이 §992 문장 "`--plan 992` 부터 스테이징됩니다.").
- **M4 장부** 449(OBJECT_MATCH 424·CBI 25; 기록 992 b8b066dd).
- **아직 없는 것**: `m3p994-cc`·`m3p994-stage`·`08_build/artifacts/m3p994`·LOCK·`scratch/p993/iter/p02`·`m4p993-sparc-p02`·새 도구 `m4_sparc_kdpadopt.py`·`06_reconstruction/evidence/sparc-kdp_machdep.diff`. Git HEAD `1711ef1c6`.
- **앞 검증기 기준점**(D246): `scratch/p993/_verify993.out` 27 / 27.
- **예측 셈**(python; `_calc.out`):
  - 스테이지 920·`added` 38·사전 검사 3, 관문 82(새 `sparc992`).
  - RUN 534·EXPECT 268(새 줄 자리 532–533), 새 열쇠 S4_036.
  - 장부 463 = OBJECT_MATCH 424 + CBI 39(외부 이름 14 모두 CBI, 이름 없는 정적 둘은 주소로).
  - `SPARC_C` 77, 허용 계획 69, 시험 92, 회귀 108, PROVENANCE 1,375·MODIFICATIONS 910.
  - README 앞 토큰 54(§992 의 51 + §992 새 셋, 지금 모두 한 번씩)·새 토큰 둘(새 경로·`--plan 994`, 지금 0 번).

### 994.2 방법(§981 꼴, 단위 하나; 고지 글은 먼저 p02 로 탐침; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_kdpadopt.py`)
1. **p02 글**(`scratch/p994/make_p02.py` → `scratch/p993/iter/p02/kdp_machdep.c`; 단정 먼저, 쓰기 마지막):
   - ppc 1–23 줄(줄 끝 공백 그대로), 빈 줄, `/* Modified 2026-12-07: see 07_kernel/MODIFICATIONS.md */`, 빈 줄, ppc 25–42 줄, 빈 줄, 새 SPARC 주석 블록, 그다음 p01 의 10–288 줄을 바이트 그대로 붙입니다.
   - 새 주석 블록은 p01 머리 주석을 바로잡아 씁니다. 원본 구간, 함수 몸이 원본 바이트와 맞는 곳에서 Darwin ppc 글과 07 i386 의 D016 감싸개를 따른다는 것, 정적 둘·SPARC 흐름(상태 복사, 플레이버, spl·캐시 호출)은 바이트에서 썼다는 것, 이름이 가칭이라는 것을 적습니다.
   - 단정: p02 의 끝 279 줄 = p01 의 10–288 줄, 고지 두 덩이 = ppc 의 해당 줄, ASCII.
2. **p02 탐침**(§993 도구를 바꾸지 않고 되풀이 02 로): `m4_sparc_kdpm.py stage 02`·`cmd 02`, `scratch/p993/run993.sh 02`(LOCK·gnfsd 검사), `compare 02` 두 번(`scratch/p994/cmp-p02.json`·`cmp-p02b.json`, 바이트째 같아야 함).
   - 기대: 판정 'text, data and const supported, bss unverified'(p01 과 같음). 코드 뷰(`m4_sparc_ckd.obj_view`)가 p01 탐침 객체와 같고, `-M` 로그 00 이 p01 것과 바이트째 같음(머리 주석만 바뀌므로 줄 번호가 담긴 stab 만 다를 것으로 예측).
   - 같으면 기록 `09_validation/reconstruction/m4-sparc-kdpm-993p02-20261207.json`(도구가 쓰는 plan 993·`['D329']`·p02 칸은 그대로 두고, D330 아래 돌렸음을 이 계획에 적음).
   - 다르면 멈추고 보고합니다(고지 글을 되풀이로 고치지 않음).
3. **07 기록**(`scratch/p994/write994.py`; 단정 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 = p02 바이트 그대로(모드 644).
   - PROVENANCE 한 행(7 칸) `darwin01+authored`:
     - 판: `kernel-1.tar.gz` sha256 0c19…; 감싸개 둘은 `07_kernel/src/machdep/i386/kdp_machdep.c`(이 프로젝트, D016, da5772be…, 275·282 줄); D024·D237·D329·D330.
     - 원래 경로: ppc 1–23(APSL 고지)·25–42(Apple/NeXT 고지)와 위 함수 자리(원본 바이트와 맞는 곳).
     - 고지 칸: `07_kernel/LICENSES/APSL-1.0.txt`; 파일에 APSL 고지와 Apple/NeXT 고지를 둠; 고지 판단은 사용자의 것.
     - 바뀐 것: 함수마다 출처(ppc·i386 D016·바이트), SPARC 쪽 차이(예외 국소 12 B, ack 의 `KDP_SUSPEND`, SPARC 플레이버, spl·`vac_flushall`·`en_reset`·`debugger_le_init`), 원본 범위, `__bss` CODE+BSS_INFERRED(참조 3, `reference-inferred`), COMMON `_master_cpu`, 이름·자리 가칭, `_kdp_printf` 소속 미정(ppc 단서), 파일 SHA.
     - 근거 칸: 기록 셋(§993 p01·§993 p02·§994).
   - MODIFICATIONS 한 행(`| 2026-12-07 | `, `plan 994 (D329, D330)`, 근거 칸 기록과 `06_reconstruction/evidence/sparc-kdp_machdep.diff`).
   - 근거 차이 `06_reconstruction/evidence/sparc-kdp_machdep.diff`: `diff -u` 로 ppc 파일 → 07 SPARC 파일(이름표는 두 경로, 시각 없음; x86-kdp_machdep.diff 처럼 Darwin 파일과 맞댐).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 60 그대로; 새 경로·`--plan 994` 각 한 번; 앞 토큰 54 개는 쓰지 않음).
4. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯):
   - 머리 설명 §994 문단, `SPARC_C` 한 항목(994).
   - 상수 `STAGE_992`·`STAGE_992_SHA`(2a292e45…)·`KDP994 = {경로: SHA}`.
   - `precheck_994`(`precheck_992` 꼴, 항목 1 × 3 = 3).
   - 사슬 `ts`·`pre`(맨 앞), 관문 `(992, STAGE_992)`(82, 새 `sparc992`, 조건 `PLAN >= 994`), 허용 계획 994.
   - 시험 `test_precheck_994`(91 → 92; `test_precheck_992` 를 옮겨 파일 하나와 사전 검사 3 을 봄, 변형 글은 07 글에서 한 번만 나오는 줄을 python 으로 골라 씀).
   - 고치기 스크립트 `scratch/p994/edit_stage994.py` 는 difflib 로 바뀐 옛 줄이 [361, 2436, 2437, 3876, 4064] 임을 단정합니다.
5. **스테이지** `m3p994-stage` 예측 920·`replaced` 73·`added` 38, 사전 검사 3. 바탕 `m3p992-stage` 와 비교해 새 경로 하나만 더해지고 나머지는 같아야 합니다. **관문** 82.
6. **명령** `m3p994-cc`:
   - `m3p992-cc` 줄(`V992__` → `V994__`, 출력 낱말만) 다음에 p02 탐침의 두 줄을 붙입니다. `-M` 은 그대로이고, 컴파일 줄은 출력만 `P993p02__K__kdp.o` → `V994__S4_036__kdp.o` 로 바꿉니다.
   - 탐침 줄은 `m4_sparc_kdpm.commands('02')` 로 만들고, 얼린 `m4p993-sparc-p02.cmd` 와 같음을 단정합니다. RUN 534·EXPECT 268.
7. **실기** `scratch/p994/run994.sh`(`run992.sh` 꼴에 `pgrep -c gnfsd` ≥ 1 검사를 더함; 바꿀 자리는 diff 로 확인). 지문 기준 `08_build/artifacts/m4p993/p02-tools-post.txt`.
8. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-kdp-adopt-20261207.json`):
   - 새 도구는 `m4_sparc_rsadopt.py`(단위 하나 + `__bss`)를 바탕으로 바탕 run·스테이지는 §992 것으로, 판정은 `m4_sparc_kdpm` 것(`original_ok`·`gates`·`data_check_k`·`const_check`·`want_places`·`judge`)으로 씁니다. 차이는 `scratch/p994/kdpadopt-vs-rsadopt.diff` 로 남기고 앞 도구는 바꾸지 않습니다.
   - 267 객체가 `m3p992-cc` 와 파일째 같고, 명령 0–531 의 상태·로그가 같아야 합니다.
   - 새 객체:
     - 코드 뷰가 p02 탐침 객체와 같고 p01 탐침 객체와도 같아야 합니다(판정 조건; 파일째 같음과 stab 은 기록만).
     - `-M`·컴파일 로그가 p02 탐침 로그 00·01 과 바이트째 같고 stderr 는 비어야 합니다.
     - kdpm 판정으로 'text, data and const supported, bss unverified'(`supported` 거짓·`bss_only_unverified` 참·`text_data_supported` 참).
     - `__bss` 는 `zerofill_sparc.analyse`(바꾸지 않음) → 앞 후보 32 와의 겹침(`m5_sparc_minimon.overlaps`) → `zerofill_sparc.conclude`. 후보 [0xf0131268, 0xf0131468), 검사 일곱 참, 음성 검사 잡힘, 겹침 없음, `reference-inferred` 가 모두 성립할 때만 CODE+BSS_INFERRED 입니다.
     - 바탕 run 에서 `__bss` 가 비지 않은 객체 32 개가 앞 후보 32 개와 같아야 합니다(`bss_set_ok`).
     - 단위 판정은 §981 의 K2 꼴(위 상태·bss 분류·코드·로그·상태 0)에 `const` 검사 참을 더합니다.
   - 07 파일(= p02 바이트), PROVENANCE·MODIFICATIONS 각 한 행, README 문장, D329·D330 행, 근거 차이 파일(지금 다시 만든 것과 같음), 스테이지·관문을 봅니다.
   - **M4 장부** 449 → 463(OBJECT_MATCH 424·CBI 39; 이름 없는 정적 둘 0xf009444c·0xf009450c 는 주소로 따로).
9. **시험·회귀·검증**
   - **시험** `test_m4_sparc_kdpadopt.py`(§981 시험 꼴; 음성 사례 포함, 특히 단위 판정의 조합과 `bss_classify`).
   - **회귀**: 107 + §992 반영 비교 = 108. `scratch/p992/regress.py` 를 `scratch/p994/regress.py` 로 옮기고, 새 일 `('m4_sparc_leadopt.py', 'compare', 992)`, 기준 `scratch/p992/re%d.json`(992 는 기록과 비교). plan 925 예외는 §992 처럼(문서 넷이 §992 기준과 다르고 지금 파일과 같음) 둡니다. 도구 칸 차이는 `stage_sparc.py` 만 허용하고, `ALL True 108` 이 아니면 종료 1 입니다.
   - **독립 검증** `scratch/p994/verify994.py`: verify993 의 Mach-O 읽기·재배치 평가를 옮기고 프로젝트 도구는 쓰지 않습니다. 반영 객체의 텍스트를 원본 자리에서 풀고, `__bss` 자리는 HI22/LO10 마다 d = 원본 값 − 객체 값으로 풀어 하나인지 봅니다. 문서·고지 줄(ppc 와 바이트 비교)·스테이지·관문·명령·바탕 객체·로그·기록·장부를 보고, BAD 가 있으면 종료 1 입니다.
   - **앞 검증기**(D246) verify993 본문 예측: "DECISIONS: one D329 row, last"(D330 이 더해짐)와 git(07 에 새 파일·문서, 10_tools 에 새 도구 둘·`stage_sparc.py` 변경)이 BAD, **25 / 27**. 기록 993·탐침 run p01·`m3p992-stage` 는 바뀌지 않으므로 나머지는 참으로 남는다고 봅니다(실행으로 확인).

### 994.3 하지 않는 것
링크·부팅·커밋은 하지 않습니다. p01·p02 의 함수 몸은 한 바이트도 바꾸지 않습니다. 앞 기록·도구·검증기(`m4_sparc_kdpm.py`·`m4_sparc_rsadopt.py`·`m4_sparc_leadopt.py`·`zerofill_sparc.py` 포함)는 바꾸지 않습니다. p02 가 p01 과 코드가 다르면 반영하지 않고 멈춥니다.

### 994.4 codex 교차검토(gpt-6.1-sol, 읽기 전용, 994.1–994.3 코딩 전) 판정과 계획 고침
**내 오류(먼저)**: (1) 994.1 에서 정적 둘이 "ppc 에 짝이 없다" 고 적었습니다. 이름이 같은 짝이 없을 뿐이고, ppc 에는 같은 꼴(0 복합 리터럴로 지운 뒤 필드 복사)의 `kdp_getintegerstate`(170–221)·`kdp_setintegerstate`(252–301)가 있습니다. ppc 의 set 쪽은 `*state` 를 지우지 않으며, SPARC 원본은 지웁니다(바이트). (2) 994.2-9 의 회귀 예외를 plan 925 만 적었는데, `scratch/p992/regress.py` 에는 plan 929 예외(103–108 줄)도 있습니다. (3) D330 을 이미 적었으므로 verify993 본문은 지금 26/27 입니다(아래 32).

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1–4, 6, 10–14 사실·SHA·수·줄 번호 | `facts994.py`·`calc994.py` 다시 돌려 `_facts.out`·`_calc.out` 과 `cmp` 같음(`_facts2.out`) | ✅사실 |
| 5 정적 둘의 ppc 짝 | ppc 170–200·252–264 줄 열람 | ✅채택(내 오류 1; PROVENANCE 에 두 함수의 자리를 꼴의 출처로 적음) |
| 7 독립 bss 풀이 [0xf0131268, 0xf0131468) | 내 `zerofill_sparc` 출력과 같은 범위이나 codex 의 독립 풀이 자체는 돌리지 않음 | ⚖️ verify994 에서 HI22/LO10 독립 풀이로 확인 |
| 8–9 검사 일곱·음성·겹침 없음·앞 후보 32 | `_facts.out`(내 실행) | ✅사실 |
| 15–17 RUN 534·EXPECT 268·532–533·장부 463·`V994__S4_036__kdp.o` | `_calc.out`, `m4_sparc_kdpm.py` `out()`(내가 쓴 줄) | ✅사실 |
| 18 스테이지 꼴은 선례와 같음 | `edit_stage992.py`(이 세션 열람) | ✅사실 |
| 19 새 도구의 고정값을 명시 | `m4_sparc_rsadopt.py:219-238` 열람 | ✅채택(아래 고침 2) |
| 20 kdpm 서명(단위 인수 없음, `const_ok`) | grep: `m4_sparc_kdpm.py:108,211,215`, `m4_sparc_rdm.py:145,241,245` | ✅채택 |
| 21 D329 상태 글은 `사용자 확정(권장안 위임)` | `m4_sparc_rsadopt.py:386-389`, DECISIONS 마지막 두 행 | ✅채택 |
| 22 p01 코드 같음을 따로 받아들임 조건으로, 음성 시험 | `m4_sparc_rsadopt.py:128-135` | ✅채택 |
| 23 PROVENANCE 검사를 새 꼴(`darwin01+authored`, 기록 셋)로, 고지 바이트·차이 파일 검사를 받아들임 열쇠로 | `m4_sparc_rsadopt.py:378-381` | ✅채택 |
| 24 회귀 출력 `scratch/p994/re%d.json`, 기준 둘을 `scratch/p992`, 929 예외 유지 | `scratch/p992/regress.py:90,98,103-109`(grep) | ✅채택(내 오류 2) |
| 25–26 고지 꼴과 ppc 1–23·25–42 | ppc 1–44 줄(`_facts.out` 의 24·43 줄 값), m68k 07 1–23 = ppc 1–23(`_facts.out`) | ✅사실 |
| 27–29 kdpm 되풀이 02 경로와 `-M` 명령 같음 | `m4_sparc_kdpm.py:72-101`(내가 쓴 줄), p01 `-M` 로그 내용(객체 이름·원본 경로만) | ✅사실(로그 같음은 실행으로 확인) |
| 30 줄 번호 의존 없음(`MACH_ASSERT` 0) | grep: p01 에 `__LINE__`·`assert` 없음, `generated/mach_assert.h:1` `#define MACH_ASSERT 0` | ✅사실 |
| 31 p02 기록의 물려받은 "structure only" 글 | `m4_sparc_kdpm.py:7,488` grep | ✅채택(반영 기록 `limits` 에 바로잡는 글) |
| 32 verify993 지금 26/27, 반영 뒤 25/27 | 내 실행 `scratch/p994/_verify993-now.out`(종료 1, D329 last 만 BAD) | ✅사실(내 오류 3) |
| 33 기존 파일 위험은 있는 경로 거부로 막힘 | `m4_sparc_kdpm.py` `assert not os.path.exists`(내가 쓴 줄), `run993.sh:10` | ✅사실 |

**994.2 고침**:
1. **PROVENANCE**: 원래 경로 칸에 ppc 170–221·252–301(정적 둘의 꼴)을 더하고, SPARC 필드와 set 쪽의 지우기는 바이트에서 왔다고 적습니다.
2. **새 도구 고정값**: 기록 993(p01)·p02 기록·p01/p02 탐침 객체·두 탐침 명령·지문 기준·기록 923·964·981(앞 후보)·기록 992(장부·바탕)를 SHA 로 고정합니다. p02 값은 p02 탐침이 성공한 뒤 넣습니다.
3. **판정 호출**은 kdpm 서명대로(`gates(ob, syms, original_names, image_names)`, `want_places()`, `judge(..., global_ok, data_ok, const_ok, stderr_empty, bss_relocs)`) 씁니다.
4. **`decision_ok`**: D329 `| D329 | 사용자 확정(권장안 위임) |` 와 D330 `| D330 | 사용자 확정 |` 이 각 한 번, D330 에 "kdp 07 반영 계획 (Recommended)" 이 있어야 합니다.
5. **`unit_ok`**: p02 코드 같음과 p01 코드 같음을 따로, 그리고 `const` 검사 참을 요구합니다. 시험에 각 음성 사례를 둡니다.
6. **받아들임 열쇠**에 `notice_ok`(07 1–23 줄 = ppc 1–23, 27–44 줄 = ppc 25–42, 25 줄 = Modified 줄)와 `evidence_diff_ok`(근거 차이 파일 = 지금 다시 만든 것)를 더합니다. `provenance_ok` 는 `darwin01+authored`·7 칸·파일 SHA·근거 기록 셋을 봅니다.
7. **회귀**: 출력 `scratch/p994/re%d.json`, 기준 `scratch/p992/re925.json`·`scratch/p992/re%d.json`, plan 929 예외는 그대로 둡니다.
8. **반영 기록 `limits`**: p02 기록이 물려받은 "read for structure only" 글은 §993 도구의 고정 글이고, D330 판단으로는 함수 몸이 Darwin ppc 글을 따른다고 적습니다.
9. **verify993 예측**은 그대로 25/27 입니다(지금 26/27).

### 994.5 결과(2026-12-07; 받아들임, 실기는 컴파일만; 기록 `09_validation/reconstruction/m4-sparc-kdp-adopt-20261207.json` 559d3c9a)
- **내 오류(먼저)**:
  - (1)–(3) 은 994.4 에 적었습니다.
  - (4) D330 행을 처음에 칸 넷(끝에 `| §994 |`)으로 적었습니다. 앞 행들은 칸 셋이라 바로 그 칸을 지웠습니다(보존본 `scratch/p994/DECISIONS.md.bak-d330`).
  - (5) `write994.py` 첫 실행이 PROVENANCE 글 안의 `"kdp panic: %s\n"` 와 `%` 서식이 부딪혀 멈췄습니다. 단정 단계라 아무것도 쓰지 않았고, `%%` 로 고쳐 다시 돌렸습니다.
  - (6) `run994.sh` 를 만드는 python 이 `scratch/p992` 를 한 번으로 셈(실제 두 번)해 쓰기 전에 멈췄습니다. 다시 만들 때 `m3p992` → `m3p994` 바꾸기가 머리 줄의 "267 m3p992-cc objects" 까지 바꿨고, 그 한 줄을 바로 되돌렸습니다(실행 전).
- **p02**(`scratch/p994/make_p02.py`): `scratch/p993/iter/p02/kdp_machdep.c` a4ca40f7(336 줄, 8,518 B, ASCII, 줄 끝 공백은 ppc 고지의 5·13·21 줄). 끝 279 줄 + 빈 줄 = p01 10–288 줄.
- **p02 탐침**(§993 도구 그대로; run `m4p993-sparc-p02`, 상태 `00 0 01 0`, 지문 pre = post = m3p992 post): 비교 두 번 바이트째 같음(`scratch/p994/cmp-p02.json` = `cmp-p02b.json`).
  - 판정 'text, data and const supported, bss unverified'(p01 과 같음).
  - 객체 b3d287e3, 코드 뷰 = p01 객체, 파일은 다름(stab 777 = 777 가운데 209 개 다름, 줄 번호). 로그 00·01 의 stdout·stderr 가 p01 과 바이트째 같습니다.
  - 기록 `09_validation/reconstruction/m4-sparc-kdpm-993p02-20261207.json` 4b6fe1a9.
- **07 기록**(`scratch/p994/write994.py`; 보존본 `scratch/p994/*.before994`):
  - 새 파일 `07_kernel/v183.34/sparc/src/machdep/sparc/kdp_machdep.c` = p02 바이트 그대로(a4ca40f7, 모드 644).
  - PROVENANCE 1,374 → 1,375(f8d61b7d; `darwin01+authored`), MODIFICATIONS 909 → 910(561216dc), README 46 번째 항목에 한 문장(a675033c, 줄바꿈 60).
  - 근거 차이 `06_reconstruction/evidence/sparc-kdp_machdep.diff`(b74d8ac7, 669 줄).
- **`stage_sparc.py`**(`scratch/p994/edit_stage994.py`; 바뀐 옛 줄 [361, 2436, 2437, 3876, 4064] 단정): 4,081 → 4,106 줄(bea3cb45), 시험 4,555 줄(4f7e0677) 92 OK(`scratch/p994/test_stage.out`).
- **스테이지·관문**: `m3p994-stage` 920·`replaced` 73·`added` 38·사전 검사 3/3(manifest beb1a839). 관문 82 모두 참(새 `sparc992`).
- **run** `m3p994-cc`(`scratch/p994/run994.sh` cde3f146, cmd 59a4b583): RUN 534 상태 모두 0, DONE 534, FAILED 없음, 지문 pre = post = p02 post.
- **반영 비교**(새 도구 `m4_sparc_kdpadopt.py` e8b773dc 458 줄, rsadopt 와의 차이 `scratch/p994/kdpadopt-vs-rsadopt.diff` 478 줄; 시험 `test_m4_sparc_kdpadopt.py` e6229a25 8 OK): 두 번 바이트째 같음(`scratch/p994/cmp1.json` = `cmp2.json`).
  - 받아들임 열쇠 13 개 모두 참, **accepted**.
  - 267 객체가 `m3p992-cc` 와 파일째 같고, 명령 0–531 의 상태·로그가 같습니다. `bss_set` 32 = 32.
  - 새 객체 `V994__S4_036__kdp.o` b3d287e3 = p02 탐침 객체(파일째), 코드 뷰 = p01, 로그 = p02 탐침, stderr 없음. 판정 'text, data and const supported, bss unverified', L1 이유 `__DATA,__bss: unverified` 하나, 자료·상수 검사 참.
  - `__bss` [0xf0131268, 0xf0131468), 참조 3(HI22 1·LO10 2), 검사 일곱 참, 음성 잡힘, 겹침 없음, `reference-inferred` → **CODE+BSS_INFERRED**.
  - **M4 장부 463 = OBJECT_MATCH 424 + CBI 39**(이름 14 개 CBI; 이름 없는 정적 0xf009444c·0xf009450c 는 주소로).
- **회귀** `scratch/p994/regress.py`(90aa7421): **ALL True 108**(새 일 992 는 기록과 같고 도구 차이는 `stage_sparc.py` 만; plan 925·929 예외는 예측대로).
- **독립 검증** `scratch/p994/verify994.py`(ee6f8ef8, 320 줄): **36 / 36**(`_verify994.out`). `__bss` 시작을 HI22/LO10 필드에서 따로 풀어 하나이고 B0 와 같음을 확인했습니다.
- **앞 검증기** verify993 본문 **25 / 27**(`scratch/p994/_verify993-after994.out`; 예측대로 "D329 last" 와 git 만 BAD).
- **열린 것**: `_kdp_printf` 소속(ppc 단서), `__bss` 범위(참조 추론), 정적·버퍼·파일 이름(가칭), COMMON `_master_cpu` 의 주인. §993–§994·D329–D330 은 커밋 전입니다(STATUS 는 커밋 때 고침).

## 995. M4-SPARC-65 — D332: sparc-354 조각(`_cninit`…`_dmaintr` 9 항목)의 바이트 탐침, 한 파일·두 파일·`cons.c` 덧붙임 꼴(코딩 전 계획, 2026-12-08; 07 불변, 실기는 컴파일만; §991 꼴)

### 995.1 사실(python; `scratch/p995/facts995.py` → `_facts.out`, `facts995b.py` → `_factsb.out`, `facts995c.py`, 셈 `calc995.py` → `_calc.out`)
- **텍스트** [0xf00b1c0c, 0xf00b2388) 1,916 B, 이름 있는 외부 항목 9 개, 이름 없는 항목 없음(크기 합 = 1,916):
  - 콘솔 쪽 [0xf00b1c0c, 0xf00b20d4) 1,224 B: `_cninit` 132, `_consconfig` 692, `_findcons` 260, `_set_keyclick` 140.
  - dma 쪽 [0xf00b20d4, 0xf00b2388) 692 B: `_dmaidentify` 60, `_dmaattach` 336, `_dma_alloc` 176, `_dma_free` 108, `_dmaintr` 12.
  - 앞은 받아들인 `cons.c`(§950, sparc-353; `_cnopen` 0xf00b1870 … `_cnputc` 0xf00b1bf0 28 B, 끝이 바로 0xf00b1c0c), 뒤는 받아들인 `mem.c` 의 `_mmread`(0xf00b2388).
  - 부름: `_cninit` ← `_configure+28`, `_consconfig` ← `_cninit`, `_set_keyclick` ← `_consconfig` 두 곳, `_findcons` 는 `_consconfig` 안의 `sethi/or` 주소(두 곳, `_walk_devs` 의 인자)로만, `_dma_alloc`·`_dma_free` ← `_esp_attach`, `_dmaidentify`·`_dmaattach` 는 `_dma_ops` 의 포인터 낱말로만, `_dmaintr` 는 `_dmaattach` 안의 주소(`_addintr` 인자)로만 가리켜집니다.
- **해독 요지**(`_facts.out`; 원본 바이트에서 읽음, 참조 글 없음):
  - `_cninit`: `cons_tp = &cons`; `kbddev`·`mousedev`·`fbdev` 에 −1(반낱말); `consconfig()`; `(rconsdev & 0x7f) != 2` 이면 `cons_tp = &zs_tty[rconsdev & 0x7f]`(136 B 원소) 뒤 `memcpy(&cons, cons_tp, 136)`; 끝에 `cons_tp->t_dev = rconsdev`(+0x38).
  - `_consconfig`: 국소 `char[256]`(%fp−0x118)과 12 B 묶음(%fp−0x18: int −1, 반낱말 −1, 포인터 0). prom 함수(`_prom_stdin_stdout_equivalence`·`_prom_get_stdin_dev_name`·`_prom_get_stdin_unit`·`_prom_get_stdin_subunit`·`_prom_stdin_is_keyboard`)와 `strcmp("zs", buf)` 로 `rconsdev` 또는 `kbddev` 에 `0x2600 | (unit*2 + ((*sub − 'a') & 1))` 를 둠; `rconsdev != 0` 이면 `kbddev = consdev = rconsdev`, `walk_devs(top_devinfo, findcons, &묶음)`, `options_devinfo = 묶음.options`, `set_keyclick(…)` 뒤 돌아감. 아니면 `kbddev != -1` 일 때 `zsgetspeed(kbddev)`, 같은 `walk_devs`·`set_keyclick`, 묶음의 keyboard 값으로 `mousedev`·`kbddev` 채움, `kbddev == -1` 이면 `panic("no keyboard found")`, `kbddevopen = 0`, `fbdev == -1` 이면 `fbdev = 묶음.fb`, 끝에 `rconsdev = consdev = (kbddev & 0xff) | 0xc00`.
  - `_findcons(devi, 묶음)`: 이름 "options" → `묶음.options = devi`; `devi+32 == 0` 이면 돌아감; `strncmp(name, "zs", 2) == 0` 이면 `getprop(devi+40, "keyboard", 0)` 이 0 이 아니거나 `getprop(devi+40, "flags", 0) & 0x100` 이면 `묶음.kbd = devi+44`; 아니면 정적 반낱말(0xf011d17a, 처음 −1)이 −1 이고 `prom_stdout_is_framebuffer()` 이면 `path_to_devi(prom_stdoutpath())` 가 0 이 아닐 때 `finddev(0x63, 그것)` 을 그 정적에 두고, 정적이 −1 이 아니면 `묶음.fb` 에 둠.
  - `_set_keyclick(devi)`: `devi == 0` 이면 돌아감; `len = getproplen(devi+40, s)` 가 0 이하이면 `printf("No \"%s\" property\n", s)`; 아니면 `p = getlongprop(devi+40, s)`, `p` 가 0 이 아니면 `strcmp(p, "true") == 0` 일 때 `keyclick = 1`, `kfree(p, len)`. 세 부름의 `s` 가 같은 주소(0xf011d1a8 "keyboard-click?" 하나)이므로 글에서는 변수 하나(`-fwritable-strings` 는 같은 글을 묶지 않음: "zs" 가 세 번 따로 있음).
  - dma 쪽: 받아들인 `espdma.c`(§968, 프로젝트 저작) 와 같은 꼴입니다. `_dmaidentify`(이름 "dma", `ndma_map++`), `_dmaattach`(정적 `char` 단위 0xf011d214, 글 넷 "dma%d: …"), `_dmaintr` `return 0`. 더해 `_dma_alloc(bustype, addr)`: `dma_map[0..ndma_map)` 가운데 `dm_alive` 이고 `dm_bustype == bustype` 이며 `dm_addr / 0x2000000 == addr / 0x2000000`(부호 있는 나눗셈) 인 첫 것의 `dm_alive = 0` 뒤 `dm_regs` 를 돌려줌(없으면 0). `_dma_free(regs)`: `dm_alive == 0` 이고 `dm_regs == regs` 인 첫 것의 `dm_alive = 1`.
- **자료** `__data` [0xf011d158, 0xf011d2a0) 328 B(SCCS 구간 9 안; 앞 `_nchrdev` 0xf011d154 4 B, 뒤 `_av_opstab` 0xf011d2a0):
  - 콘솔 쪽 [0xf011d158, 0xf011d1d5) 125 B(8 B 맞춤 자리까지 0 셋): "zs"·"zs"·"no keyboard found"·(정적 반낱말 0xf011d17a = −1)·"options"·"zs"·"keyboard"·"flags"·"keyboard-click?"·"No \"%s\" property\n"·"true". 기호 없음.
  - dma 쪽 [0xf011d1d8, 0xf011d2a0) 200 B: `_ndma_map` 0xf011d1d8 = 0, `_dma_ops` 0xf011d1dc = 13 낱말(1, `_dmaidentify`, `_dmaattach`, 0 × 10), +52 = 0xf011d210 "dma", (정적 `char` 0xf011d214 = 0), 글 넷(0xf011d218·240·258·280).
  - 0 아닌 낱말 61, 텍스트 포인터 낱말 둘(0xf011d1e0·e4). `_av_opstab`+0x3c(0xf011d2dc) 가 `_dma_ops` 를 가리킴(밖 참조).
  - 남의 자료: `_kbddev` 0xf0120e24·`_kbddevopen` 0xf0120e28(SCCS 구간 12, `_kbd_overflow_msg` 옆; 이 조각 밖 자료)는 외부 참조입니다.
- **`__common` 참조**: `_cons`·`_cons_tp`(받아들인 `cons.c` 의 정의), `_zs_tty`, `_mousedev`, `_fbdev`, `_rconsdev`, `_consdev`, `_top_devinfo`, `_options_devinfo`, `_keyclick`, `_dma_map`. `__bss`·`__const` 참조 없음.
- **파일 나눔 단서**: 콘솔 쪽 자료 끝(0xf011d1d5) 뒤 4 B 맞춤도 8 B 맞춤도 0xf011d1d8 이라 한 객체·두 객체를 바이트 배치로 가를 수 없습니다. 받아들인 `cons.o` 는 `__data` 가 없어(`__text` 924 B 만) 콘솔 쪽이 `cons.c` 끝에 붙은 꼴도 같은 배치입니다. 텍스트 절 맞춤은 4 B(0xf00b1c0c·0xf00b20d4 는 8 로 나눠 4). 참고로 받아들인 `mem.o` 의 `__data`("mmrw")는 0xf011dd18 에 있어, 자료 차례가 텍스트 차례와 같지 않습니다(자리 고정으로 봄).
- **이웃 글**: 받아들인 `espdma.c`·`zs_common.c`·`zs_async.c`(07 SPARC 덮어쓰기)가 `struct dev_info`(+12 이름, +32 driver, +40 `devi_nodeid`, +44 unit)·`struct dev_ops`(13 낱말)·`struct dma_map`(16 B)·`kbddev`/`rconsdev`(`dev_t`)·`kbddevopen`(int)·`zs_tty` 를 가칭으로 둡니다. 참조 트리(`01_resources`)에 `consconfig`·`set_keyclick`·`dmaidentify`·`ndma_map` 글은 없습니다(같은 이름 파일 `dma.c` 는 NeXT m68k·i386 것으로 다른 장치).
- **바탕**: `m3p994-stage`(920, manifest beb1a839…; §994 기록 559d3c9a 의 입력), 지문 `08_build/artifacts/m3p994/tools-post.txt`(999e6571).
- **앞 검증기 기준점**(D246): verify994 본문 지금 34 / 36(`scratch/p995/_verify994-now.out`; D331·D332 가 더해져 "D330 last", 커밋 뒤라 git 이 BAD).

### 995.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_cdm.py`; §991 `m4_sparc_lem.py` 를 바탕으로 단위·꼴을 바꿈, 판정은 `m4_sparc_fbm` 의 순수 함수를 빌려 씀)
1. **후보 글**(`scratch/p995/iter/pNN/`; 원본 바이트에서 씀, D024·D237): 머리 하나(가칭 구조 `struct dev_info`·`struct dev_ops`·`struct dma_map`, 외부 선언; 끝에 MARK)와 몸 둘(콘솔 C, dma D)로 만듭니다.
   - 단위: `consdma.c`(머리 + C + D; 꼴 C1), `consconf.c`(머리 + C; C2), `dma.c`(머리 + D; C2·C3), `consplus.c`(07 SPARC `machdep/i386/cons.c` 바이트 + 머리 + C; C3, 텍스트는 `_cnopen` 부터).
   - 경로(가칭): `src/bsd/dev/sparc/consdma.c`·`consconf.c`·`dma.c`, `src/machdep/i386/consplus.c`. 모두 바탕에 없는 새 경로입니다.
   - 첫 가설: dma 몸은 `espdma.c` 의 꼴(이름만 dma)에 `int ndma_map = 0;`, `dma_alloc`·`dma_free` 를 더함. 콘솔 몸은 위 해독대로, 묶음은 가칭 `struct consinfo { int ci_kbd; dev_t ci_fb; struct dev_info *ci_options; }`, `findcons` 의 정적은 함수 안 `static dev_t fbunit = -1;`(가칭), `set_keyclick` 은 `char *prop = "keyboard-click?";`.
2. **단위 판정**(§986 검사, `m4_sparc_fbm` 의 순수 함수에 단위를 빌려줌): 절은 정확히 `__text` 와 보통 `__data`; 텍스트 정의 = 단위 함수가 상대 자리에, 모두 외부; 외부 자료 정의 = 단위의 것 정확히(`_ndma_map` 0xf011d1d8·`_dma_ops` 0xf011d1dc, 콘솔 쪽은 없음); 국소 자료 기호는 기록하고 이미지 이름이 아님; `__data` 재배치 = 포인터 낱말 둘 정확히; 그 밖 기호는 원본 이름의 외부 미정의 또는 외부 COMMON; 고정 자리 맞춤; `__data` 길이 범위(콘솔 125–128, dma 200, 한 파일 328)와 원본 나머지 0, 재배치 밖 바이트가 원본과 같음; L1(`__TEXT,__text`·`__DATA,__data` 원본 자리) OBJECT_MATCH·함수 모두 MATCH; `-M`·컴파일 stderr 빈 것. 꼴은 단위가 모두 지지될 때 지지됩니다.
3. **도구**(`m4_sparc_lem.py` 를 옮겨 고침; 차이 `scratch/p995/cdm-vs-lem.diff`): 바탕 `m3p994-stage`(pin beb1a839…, §994 기록 입력과 같음을 단정), 지문 기준 `m3p994/tools-post.txt`, 앞 기록 §994(559d3c9a), MAX_ITER 12. 단위마다 `-M`·컴파일 두 줄(G1X `machdep.c` 줄에서 원본 경로만 바꿈), run `m4p995-sparc-pNN`, 출력 `P995pNN__<열쇠>__<단위>.o`. `compose` 는 C1 = 머리 + C + D, C2 = 머리 + C·머리 + D, C3 = 07 `cons.c` 바이트 + 머리 + C 를 단정합니다. `original_ok`: 함수 9(C3 는 `cons.c` 7 더함)의 자리·연속, [T0, T1) 안 기호가 정확히 외부 이름 9, `_cnputc` 끝 = T0, T1 에 `_mmread`; 자료 [D0, D1) 안 기호가 정확히 `_ndma_map`·`_dma_ops`, D0 앞 `_nchrdev`(4 B), D1 에 `_av_opstab`, 글 15 의 자리, 포인터 낱말 정확히 둘, 0 아닌 낱말 61 정확히. 시험 `test_m4_sparc_cdm.py`(순수 함수와 원본 검사, 음성 사례).
4. **실기** `scratch/p995/run995.sh`(`run993.sh` 꼴): 돌리기 전 LOCK·gnfsd 확인, 지문 앞뒤, RUN 8·EXPECT 4.
5. **되풀이**: 꼴 C2 가 지지되지 않으면 원본 해독과 객체 해독을 맞대어 까닭을 적고 몸을 고칩니다(최대 12; 되풀이마다 이 절에 적음). C2 가 지지되면 멈추고 C1·C3 의 결과를 그대로 적습니다.
6. **기록**: 마지막 되풀이의 비교를 두 번 돌려 바이트째 같으면 `09_validation/reconstruction/m4-sparc-cdm-995-20261208.json` 에 둡니다.
7. **독립 검증** `scratch/p995/verify995.py`(verify993 의 Mach-O 읽기·재배치 평가를 옮김; 프로젝트 도구 없음): 기록·run·지문·스테이지(= 바탕 + 후보 넷), 원본 검사, 단위마다 구역·정의, 텍스트 재배치 평가(텍스트·자료를 원본 자리에 둠), `__data` 바이트, 꼴 셋의 글 짜임, 결정·계획·git.
8. **앞 검증기**(D246) verify994 본문 예측: 지금과 같이 **34 / 36**("D330 last"·git BAD; git 은 새 파일로 차이가 늘 뿐 한 검사).

### 995.3 하지 않는 것
07·`stage_sparc.py`·앞 기록·도구·검증기는 바꾸지 않고, 링크·부팅·받아들임·커밋도 하지 않습니다. 원래 파일 이름과 나눔(꼴 C1·C2·C3 가운데 어느 것인지), 구조·필드·정적 이름은 이 탐침으로 정하지 않습니다(바이트로 가를 수 없으면 07 반영 때 사용자 결정). 참조 글(SunOS 등)은 쓰지 않으며 Linux 글은 보지 않습니다(D055).

### 995.4 codex 교차검토(gpt-6.1-sol, 읽기 전용, 995.1–995.3 코딩 전) 판정과 계획 고침
- **내 오류(먼저)**:
  - (1) 995.1 의 `_consconfig` 부단위 식에서 `prom_get_stdin_subunit()` 이 0 이거나 첫 바이트가 0 이면 더하는 값이 0 인 가드를 빠뜨렸습니다(`_facts.out` 0xf00b1d10 `be,a`, 0xf00b1d20 `be`).
  - (2) "묶음의 keyboard 값으로 `mousedev`·`kbddev` 채움" 은 각각 −1 일 때만이고 mouse 는 홀수(`*2 + 1`)·keyboard 는 짝수 minor 입니다(0xf00b1e9c `bne`, 0xf00b1ec4 `bne,a`).
  - (3) `facts995c.py` 의 객체 절 부분이 `hasattr(P, 'macho')` 로 `None` 만 찍어, 995.1 의 "`cons.o` 는 `__text` 만" 의 근거가 되지 못했습니다(제가 따로 읽은 출력은 남기지 않음). `facts995d.py` → `_factsd.out` 로 바로잡았습니다: `cons.o` `__text` 924 B(맞춤 2^2)만, `mem.o` `__text` 584·`__data` 5 B.
  - (4) 이웃 글의 +40 필드 이름은 `espdma.c:38` `devi_spare`, `zs_common.c:39` `devi_nodeid` 로 서로 다릅니다(995.1 은 같은 것처럼 적음).

| # | codex 주장 | 내 검증 | 판정 |
|---|---|---|---|
| 1 | dma 의 `/ 0x2000000` 은 부호 있는 나눗셈, `espdma.c` 의 `u_int dm_addr` 를 그대로 쓰면 다름 | `_facts.out` 0xf00b22bc `bl,a`·0xf00b22c8 `bge` 뒤 `sra 25`(음수 보정); `espdma.c:51`–55 `u_int dm_addr` | ✅ 채택: dma 몸의 구조는 int 꼴(또는 캐스트) |
| 2 | 부단위 가드 빠짐 | 위 내 오류 1 | ✅ 채택 |
| 3 | mouse/kbd 는 −1 일 때만 | 위 내 오류 2 | ✅ 채택 |
| 4 | `findcons`: "options" 는 저장 뒤 바로 돌아감, "zs" 인데 두 속성 검사가 모두 실패하면 돌아감(fb 쪽으로 가지 않음) | 0xf00b1f64 `b 0xf00b2040`(지연 칸 `st %i0,[%i1+8]`), 0xf00b1fcc `be 0xf00b2040` | ✅ 채택(995.1 의 "아니면" 은 "zs" 가 아닐 때를 뜻함을 글에서 분명히) |
| 5 | 0x7f·0x2600·0xc00·저장 차례 맞음; 형제 `ZSUNIT` 은 0x1f 라 다시 쓰지 말 것 | `zs_async.c:77` `((dev) & 0x1f)`; `_facts.out` 0xf00b1c48 `and 0x7f`, 0xf00b1f28–38 | ✅ 채택: 콘솔 몸은 0x7f 를 따로 둠 |
| 6 | 크기·자료 합·글 15·0 아닌 낱말 61 맞음 | `_calc.out` 1–35 그대로 | ✅ 사실 |
| 7 | 정적 둘은 바이트와 맞지만 범위·이름은 가설 | `_calc.out` 30–31 | ✅ 사실(995.3 이미 가칭) |
| 8 | `facts995c.py` 가 `None` 을 찍음 | 다시 돌려 "V994__S4_009__mem.o None" 확인 | ✅ 채택(내 오류 3) |
| 9 | "만 가리켜집니다" 는 직접 call·자료 낱말 훑기 범위를 넘음 | `facts995.py:49`–68 은 call 낱말과 `__data`/`__const` 낱말만 셈 | ✅ 채택: 995.1 의 부름 문장은 "직접 call 과 `__data`·`__const` 낱말에서 찾은 것" 으로 읽음 |
| 10 | 해독 주석 열의 `sethi` 추적은 레지스터 덮어쓰기를 따르지 않음 | `_facts.out` 0xf00b1c48–54 의 `and`·`cmp`·`sll` 에 COMMON 주석 | ✅ 사실: 주석 열은 증거로 쓰지 않음(995.1 의 COMMON 목록은 명령을 읽어 정함) |
| 11 | fbm 은 자료 정의 없는 단위·국소 정적·COMMON 을 받음; 포인터 낱말은 콘솔/C3 0, dma/C1 2 | `m4_sparc_fbm.py` 120–128(`size_of`·`want_ptrs`), 186–225, 242–268 열람; §967 기록의 국소 정적 단위도 함수 3 만 | ✅ 사실 |
| 12 | C3 는 함수 목록이 `_cnopen` 부터 11 개 | `fbm.py:267`–289 `want_places`·`judge` 가 `funcs[0]` 으로 정함 | ✅ 채택 |
| 13 | `lem.compose` 는 C3 에 맞지 않음 | `lem.py:158`–165 "every file starts with the head" | ✅ 채택(995.2 에 이미 적음; 07 `cons.c` 바이트를 pin) |
| 14 | "바이트로 가를 수 없음" 은 이름 | 자리 셈은 셋 모두를 허용할 뿐 | ✅ 채택: 995.1 문장은 "배치로 가를 수 없음" 으로 한정하고 결론은 탐침 뒤 |
| 15 | COMMON 크기는 fbm 이 보지 않음 | `fbm.py:221` 이름·종류만; `_factsd.out` 원본 간격(`_cons` 136, `_zs_tty` 544 = 4 × 136, 반낱말 넷 8, `_dma_map` 8) | ✅ 채택: 도구가 COMMON 크기를 기록하고 `0 < 크기 ≤ 원본 간격` 을 따로 검사(판정 관문은 그대로, 기록 열쇠 `commons_ok`) |
| 16 | `tty` 136·`t_dev` +0x38·`dev_t` short 는 머리와 맞음, 새 컴파일 확인은 없음 | manifest 2775–2776 `src/bsd/sys/tty.h` ← `07_kernel/nextdev/bsd/sys/tty.h`; `types.h:121` `typedef short dev_t` | ✅ 사실(바이트는 탐침으로) |
| 17 | `char *prop` 자동 변수가 맞고 정적 포인터는 자료를 더함 | `_facts.out` 0xf00b205c `or … %l0` 를 세 부름에 씀 | ✅ 사실 |
| 18 | verify995 는 `__data` 재배치를 따로 풀어야 함 | `verify993.py:210`–226 은 재배치 없는 자료만 | ✅ 채택: VANILLA 둘을 원본 자리로 풀어 값(`_dmaidentify`·`_dmaattach`) 비교, 나머지 바이트·꼬리 0 |
| 19 | 0 아닌 낱말은 수가 아니라 값으로 | `lem.py:307`–315 `NONZERO` 정확 비교 | ✅ 채택: `NONZERO` 61 낱말 값 지도, 정적 처음 값, C3 앞 `cons.c` 경계; 시험 음성 사례(포인터 바꿈, 정적 값, 꼬리 0 아님, C3 원점) |
| 20 | D246 예측 34/36 맞음 | 제 `_verify994-now.out` 도 34/36 | ✅ 사실 |
| 21 | +40 이름 다름; SCCS 구간 번호는 확인 못 함 | 위 내 오류 4; SCCS 번호는 §990 기록 `data_sccs` [9, 12] | ✅ 채택(이름은 `zs_common.c` 의 `devi_nodeid` 를 따름, 가칭) |

- **계획 고침**: 995.2 의 1(dma 는 int 꼴, 콘솔은 0x7f 를 따로)·3(`NONZERO` 값 지도, COMMON 크기 기록·검사, C3 함수 목록 11·07 `cons.c` pin)·7(자료 재배치 풀기) 을 위 판정대로 합니다. 앞 검증기 예측 34 / 36 은 그대로입니다.

### 995.5 결과(2026-12-08; p03 에서 네 단위·세 꼴 모두 지지, 07 불변, 실기는 컴파일만; 기록 `09_validation/reconstruction/m4-sparc-cdm-995-20261208.json` 35c14f99)
- **내 오류(먼저)**(995.4 의 넷에 이어):
  - (5) 새 도구의 COMMON 크기 검사(`commons_check`)를 995.1 의 이름 11 개로만 짰습니다. 그래서 p01 에서 `sys/tty.h:113` 의 잠정 정의(`_tthiwat`·`_ttlowat`·`_tthog`)가 COMMON 으로 남자 네 단위 모두 `commons_ok` 가 거짓이었습니다. 원본에서 이 셋은 `__data` 정의입니다(D136 꼴).
    - p01 뒤 도구와 시험을 고쳤습니다(보존본 `scratch/p995/*.bak-p01`). 이제 객체의 COMMON 이름마다 원본 기호가 있는 구역 안 다음 기호까지의 간격을 구하고, `0 < 크기 ≤ 간격` 을 봅니다.
    - 판정 관문은 바뀌지 않았고, p02·p03 비교는 고친 도구로 돌렸습니다.
  - (6) verify995 첫 실행 41/43 의 BAD 둘은 검증기의 잘못된 기대였습니다(보존본 `verify995.py.bak-1`).
    - p02→p03 의 두 줄 자리 바꿈을 difflib 은 `node` 줄의 이동으로 나타냅니다. 그래서 "p02 글에서 두 줄을 맞바꾼 것 = p03" 으로 고쳤습니다.
    - `-M` 명령의 stdout 은 의존 목록이라 비지 않습니다. 그래서 "stderr 8 개 빈 것, 컴파일 stdout 빈 것, `-M` stdout 은 `<객체>.o: src/src/<파일>` 로 시작" 으로 고쳤습니다.
- **도구**: `10_tools/reconstruction/m4_sparc_cdm.py`(6f024afd, 489 줄; `m4_sparc_lem.py` 와의 차이 `scratch/p995/cdm-vs-lem.diff` 377 줄).
  - 시험 `test_m4_sparc_cdm.py`(29ccb55e) 10 OK(`scratch/p995/test_cdm.out`).
  - 원본 검사는 `__data` [D0, D1) 를 글 15·정적 둘·낱말 둘·포인터 둘로 짠 기대 바이트 전체와 바이트째 비교합니다(995.4 의 19).
  - 후보 짜기 `scratch/p995/make_cand.py`(804429c2), 실기 `scratch/p995/run995.sh`(f3d99839).
- **되풀이** 3 / 12(run `m4p995-sparc-pNN` 모두 상태 0 여덟, 지문 pre = post = m3p994 post; 머리는 셋 모두 같음):
  - **p01**: 데이터는 네 단위 모두 원본과 같고, `_cninit`·`_findcons`·`_dmaidentify`·`_dmaattach`·`_dmaintr` 가 MATCH 였습니다. 다른 넷은 다음과 같습니다.
    - `_consconfig`: 원본은 `unit*2` 를 부단위 변수에 더해 두고(`add %l0,%o0,%l0`) 그 값에 0x2600 을 OR 합니다.
    - `_set_keyclick`: 글 주소 `sethi` 가 `devi == 0` 분기의 지연 칸에 있습니다(대입이 검사 뒤).
    - `_dma_alloc`·`_dma_free`: 고리 끝에서 포인터 증가가 `i` 증가보다 먼저입니다.
  - **p02**(`sub += unit * 2;` 두 곳, `prop` 대입을 검사 뒤로, `dp++, i++` 두 곳): dma 지지, `_consconfig` MATCH. `_set_keyclick` 은 `ld [%i0+0x28]`(node)과 `or …,%l0`(prop)의 차례 하나만 다릅니다.
  - **p03**(`node = …;` 를 `prop = …;` 앞으로): **네 단위 모두 'supported'**(L1 OBJECT_MATCH·이유 없음, 함수 모두 MATCH, 자료 검사 참, stderr 없음, `commons_ok` 참). **꼴 C1·C2·C3 모두 지지**됩니다.
  - 객체: `cdall` 11755b97(`__data` 328), `ccf` 5497135a(125), `dma` 28465a74(200), `cplus` de387352(125).
  - 국소 정적: `_fbunit.N` +0x22, `_dma_unit.N` +0x3c(한 파일 꼴에서는 +0xbc).
  - COMMON: `_dma_map` 8·`_cons` 136·`_cons_tp` 8·머리의 셋 64, 모두 원본 간격 안.
  - 비교 두 번 바이트째 같음(`scratch/p995/cmp-p03.json` = `cmp-p03b.json`, 출력도 같음).
- **후보 글**(`scratch/p995/iter/p03/`): `consconf.c` 5854af41, `dma.c` 0d3c06a6, `consdma.c` b8a5ce59, `consplus.c` e9e0da48(07 `cons.c` 040a57cb + 빈 줄 + 머리 + C).
- **독립 검증** `scratch/p995/verify995.py`(01cdf898, 319 줄; 프로젝트 도구 없음): **43 / 43**(`_verify995.out`).
  - 단위마다 텍스트 재배치 필드를 원본 자리에서 풀었습니다: `cdall` 176 = `ccf` 130 + `dma` 46, `cplus` 173.
  - `__data` 의 포인터 재배치 둘도 원본 자리에서 풀어 함수 주소와 같음을 확인했습니다.
  - 원본 자료 328 B 는 손으로 적은 기대 바이트와 같습니다.
- **앞 검증기**(D246) verify994 본문 **34 / 36**(`scratch/p995/_verify994-after995.out`; 예측대로 "D330 last" 와 git 만 BAD).
- **열린 것**:
  - 세 꼴 C1(한 파일)·C2(두 파일)·C3(콘솔 쪽을 `cons.c` 끝에) 은 바이트로 가를 수 없습니다. 07 반영 꼴은 사용자 결정입니다.
  - 파일·구조·필드·매크로·정적 이름, 경로는 가칭입니다. 머리의 가칭 구조는 `espdma.c`·`zs_common.c` 와 같은 꼴입니다(+40 은 `devi_nodeid`).
  - 07 은 바뀌지 않았고, §995·D332 는 커밋 전입니다.

## 996. M4-SPARC-64 — D333 반영: sparc-354 꼴 C2(§995 p03 `consconf.c`·`dma.c`)를 SPARC 덮어쓰기 새 파일 둘로, 268 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-12-08; 실기는 컴파일만, 07 본 트리 불변; §992 꼴)

### 996.1 사실(python; `scratch/p996/facts996.py` → `_facts.out`, 예측 셈 `scratch/p996/calc996.py` → `_calc.out`)
- **받아들일 글**(D333): `scratch/p995/iter/p03/consconf.c` 5854af41(206 줄, 5,344 B)와 `dma.c` 0d3c06a6(174 줄, 4,016 B).
  - 둘 다 ASCII, 줄 끝 공백 없음, 모드 664 이고, 기록 995 의 `source_sha256` 와 같습니다.
  - 공통 머리(§995 의 `head.txt`, `/* end of the shared head */` 줄까지)는 두 파일이 같습니다. 머리 주석은 "plan 995 byte probe of the sparc-354 fragment" 로 시작하고 가칭 이름을 밝힙니다. §992 처럼 07 글은 p03 바이트 그대로 둡니다.
  - 탐침 객체(`08_build/runs/m4p995-sparc-p03/out/`):
    - `P995p03__C__ccf.o` 5497135a: `__text` 1,224(재배치 229)·`__data` 125(0), stab 334, COMMON `_tthiwat`·`_ttlowat`·`_tthog`(각 64; `sys/tty.h:113` 의 잠정 정의, 원본에서는 `__data` 정의).
    - `P995p03__D__dma.o` 28465a74: `__text` 692(84)·`__data` 200(2), stab 305, COMMON `_dma_map`(8)과 위 셋.
  - 탐침 로그: ccf 는 명령 02(`-M` stdout 1,376 B)·03(0 B), dma 는 04(1,366 B)·05(0 B), stderr 모두 0 B. 명령 02–05 의 `-M`·`-c` 경로는 `src/src/bsd/dev/sparc/consconf.c`·`dma.c` 입니다.
  - 기록 `m4-sparc-cdm-995-20261208.json`(35c14f99; plan 995, `['D332']`, p03, 꼴 C1·C2·C3 참, 네 단위 supported). 탐침 명령 `m4p995-sparc-p03.cmd`(ccd5d415), 지문 `08_build/artifacts/m4p995/p03-tools-post.txt`(999e6571 = m3p994 tools-post).
- **원본 범위**: consconf 텍스트 [0xf00b1c0c, 0xf00b20d4) 1,224 B·자료 0xf011d158 125 B(원본 [+125, +128) 은 0), dma 텍스트 [0xf00b20d4, 0xf00b2388) 692 B·자료 0xf011d1d8 200 B.
- **탐침 경로 = 받아들임 경로**: `src/bsd/dev/sparc/consconf.c`·`dma.c`(`m4_sparc_cdm.U[...]['rel']`).
  - 탐침 스테이지에는 `consdma.c`·`consplus.c` 가 더 있었습니다. 그래도 각 단위의 `-M` 출력(로그 02·04)이 그 파일만 의존함을 보입니다(996.2-6 에서 로그 바이트 같음으로 확인).
- **07 자리**: `07_kernel/v183.34/sparc/src/bsd/dev/sparc/`(지금 열네 파일).
  - `consconf.c`·`dma.c` 는 sparc·common 덮어쓰기, 07 본 트리, `m3p994-stage` 어디에도 없습니다.
  - 이름 grep(`consconf|cninit|consconfig|findcons|set_keyclick|dmaidentify|dmaattach|dma_alloc|dma_free|dmaintr|ndma_map|dma_ops|keyboard-click`)은 07 SPARC 에서 `espdma.c`·`ledma.c` 둘, common 덮어쓰기에서 0 건입니다. 둘의 맞음은 `espdmaidentify`·`ledmaattach` 같은 부분 문자열입니다(아래 객체 검사로 확인).
  - PROVENANCE·MODIFICATIONS·README 에 `consconf` 0 번, `sparc/src/bsd/dev/sparc/dma` 0 번입니다.
- **바탕 객체의 이름**(`m3p994-cc` 268 객체의 기호표):
  - 아홉 함수 이름과 `_ndma_map`·`_dma_ops` 를 정의하는 객체는 없습니다.
  - `_dma_map` 은 `V994__S4_022__espdma.o` 의 COMMON(8)뿐이고, `_ndma_map` 은 그 객체가 참조만 합니다. 새 `dma.o` 가 `_ndma_map` 을 정의하고 `_dma_map` 을 같은 크기 COMMON 으로 두므로 링크 때 맞물리는 꼴입니다(링크는 하지 않음).
- **참고 글**(이 세션에서 다시 찾음, `gpl/linux` 제외):
  - `01_resources` 에서 `consconfig|set_keyclick|dmaidentify|ndma_map|keyboard-click|findcons` 는 0 건입니다. `dma_alloc(` 의 세 건(Darwin ppc `if_en.c`·`dbdma.c`·`dbdma.h`)은 모두 `dbdma_alloc` 의 부분 문자열입니다.
  - 같은 이름 파일 `dma.c`(Darwin i386 `machdep/i386/dma.c`, NeXTMach `nextdev/dma.c`·`stand/dma.c`, Darwin `libDriver/dma.c`)는 함수 이름부터 다른 장치(ISA DMA, NeXT 채널)입니다.
  - 같은 이름 함수는 Mach4 `kernel/device/cons.c:68` 의 `cninit()` 하나입니다. 그 몸은 `constab` 을 훑어 콘솔을 고르는 글로, 우리 `cninit`(`cons_tp`·`kbddev`·`consconfig()`·`zs_tty`)과는 이름만 같습니다.
  - 따라서 두 파일은 D024 의 `authored`(참고 글 없음)입니다. dma 쪽은 받아들인 `espdma.c`(§968, `authored`)와 같은 꼴입니다.
- **바탕 run** `m3p994-cc`: RUN 534·EXPECT 268, 마지막 `V994__S4_036__kdp.o`, cmd 59a4b583, 주석 줄 1. DONE `m3p994-cc 534`, FAILED 없음.
- **스테이지** `m3p994-stage`: 920, `replaced` 73·`added` 38, 사전 검사 3, manifest beb1a839, `test_stage` = `m3p992-stage`. **관문** 82(plan 994, `sparc992` 있음).
- **`stage_sparc.py`** 4,106 줄(bea3cb45), `SPARC_C` 77(끝 `kdp_machdep.c` 994), 허용 계획 69(끝 989·992·994).
  - 바뀔 옛 줄 다섯: 365(`SPARC_C` 끝), 2443(`ts`), 2444(`pre`), 3901(관문 사슬 끝), 4089(허용 계획).
  - 더할 자리: 머리 설명 240 줄(§994 문단 끝) 뒤, `KDP994` 2041 줄 뒤, `def cmd_cmd` 3759 줄 앞(`precheck_994` 뒤).
  - 시험 파일 4,555 줄(4f7e0677), 시험 92.
- **문서**: PROVENANCE 1,375 행(f8d61b7d), MODIFICATIONS 910 줄(561216dc), README 줄바꿈 60·항목 61(a675033c; 46 번째 항목 끝이 §994 문장 "`--plan 994` 부터 스테이징됩니다.").
- **M4 장부** 463(OBJECT_MATCH 424·CBI 39; 기록 994 559d3c9a).
- **아직 없는 것**: `m3p996-cc`·`m3p996-stage`·`08_build/artifacts/m3p996`·LOCK·새 도구 `m4_sparc_cdadopt.py`. Git HEAD `4f48e6443`.
- **앞 검증기 기준점**(D246): `scratch/p995/_verify995.out` 43 / 43(D333 행을 더하기 전).
- **예측 셈**(python; `_calc.out`):
  - 스테이지 922·`added` 40·사전 검사 6, 관문 83(새 `sparc994`).
  - RUN 538·EXPECT 270(새 줄 자리 534–537), 새 열쇠 S4_037(ccf)·S4_038(dma).
  - 장부 472 = OBJECT_MATCH 433 + CBI 39(함수 아홉).
  - `SPARC_C` 79, 허용 계획 70, 시험 93, 회귀 109, PROVENANCE 1,377·MODIFICATIONS 912.
  - README 앞 토큰 56(§994 의 54 + §994 새 둘, 지금 모두 한 번씩)·새 토큰 셋(두 경로·`--plan 996`, 지금 0 번).

### 996.2 방법(§992 꼴, 단위 둘; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_cdadopt.py`)
1. **07 기록**(`scratch/p996/write996.py`; §992 `write992.py` 꼴, 단정을 모두 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 둘 = p03 바이트 그대로(모드 644).
   - PROVENANCE 두 행(7 칸) `authored`:
     - 근거 칸: D024(참고 글 없음; 996.1 의 찾기), SPARC 전용 새 파일(07 본 파일 없음), D237·D332·D333. 출처 칸 `(none; written from the original bytes)`.
     - 고지 칸: 이 프로젝트 저작(D024, D027). 파일·구조·필드·매크로·정적 이름과 자리는 가칭입니다.
     - 바뀐 것 칸: 원본 범위(위 996.1), 함수 이름, §995 p03 OBJECT_MATCH, 공통 머리와 그 주석은 바이트 그대로 둠, C1·C2·C3 은 바이트로 가르지 못했고 C2 는 사용자 선택(D333), 원래 파일 경계는 증명되지 않음, dma 는 `espdma.c` 꼴, `cninit` 은 Mach4 `cons.c` 와 이름만 같음, 파일 SHA.
     - 기록 칸: 기록 둘(§995 기록·§996 기록).
   - MODIFICATIONS 두 행(`| 2026-12-08 | `, `plan 996 (D332, D333)`, 근거 칸 §995 기록).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 60 그대로; 새 경로 둘·`--plan 996` 각 한 번; 앞 토큰 56 개는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯):
   - 머리 설명 §996 문단, `SPARC_C` 두 항목(996).
   - 상수 `STAGE_994`·`STAGE_994_SHA`(beb1a839…)·`CD996 = {경로: SHA}`.
   - `precheck_996`(`precheck_994` 꼴, 항목 2 × 3 = 6).
   - 사슬 `ts`·`pre`(맨 앞), 관문 `(994, STAGE_994)`(83, 새 `sparc994`, 조건 `PLAN >= 996`), 허용 계획 996.
   - 시험 `test_precheck_996`(92 → 93; `test_precheck_994` 를 옮겨 파일 둘과 사전 검사 6 을 봄; 변형 글은 07 글에서 한 번만 나오는 줄을 python 으로 골라 씀).
   - 고치기 스크립트 `scratch/p996/edit_stage996.py` 는 difflib 로 바뀐 옛 줄이 [365, 2443, 2444, 3901, 4089] 임을 단정합니다.
3. **스테이지** `m3p996-stage` 예측 922·`replaced` 73·`added` 40, 사전 검사 6. 바탕 `m3p994-stage` 와 비교해 새 경로 둘만 더해지고 나머지는 같아야 합니다. **관문** 83.
4. **명령** `m3p996-cc`:
   - `m3p994-cc` 줄(`V994__` → `V996__`, 출력 낱말만) 다음에 §995 p03 의 ccf·dma 네 줄(탐침 명령 2–5: `-M` 그대로, 컴파일 줄은 출력만 `P995p03__C__ccf.o` → `V996__S4_037__ccf.o`, `P995p03__D__dma.o` → `V996__S4_038__dma.o`)을 붙입니다.
   - 탐침 줄은 `m4_sparc_cdm.commands('03')` 로 만들고, 얼린 `m4p995-sparc-p03.cmd` 와 같음을 단정합니다. RUN 538·EXPECT 270.
5. **실기** `scratch/p996/run996.sh`(`run994.sh` 꼴; 바꿀 자리는 diff 로 확인). 돌리기 전 LOCK·gnfsd. 지문 기준 `08_build/artifacts/m4p995/p03-tools-post.txt`.
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-cd-adopt-20261208.json`):
   - 새 도구는 `m4_sparc_leadopt.py` 를 바탕으로 단위 둘(탐침 자리 `PROBE_J` ccf 1·dma 2)을 둡니다. 판정은 `m4_sparc_cdm` 것(`original_ok`·`gates`·`data_check`·`want_places`·`judge`, 모두 단위 인수; 재배치 대상 `m4_sparc_fbm.reloc_targets`)이고, 기록 995 의 꼴 C2 가 참인지도 봅니다. COMMON 크기는 `m4_sparc_cdm.common_gaps`·`commons_check` 로 보고 단위 판정 조건에 넣습니다. 차이는 `scratch/p996/cdadopt-vs-leadopt.diff` 로 남기고 앞 도구는 바꾸지 않습니다.
   - 268 객체가 `m3p994-cc` 와 파일째 같고, 명령 0–533 의 상태·로그가 같아야 합니다.
   - 새 객체(명령 534–537, 탐침 로그 02–05):
     - 코드 뷰가 §995 p03 탐침 객체와 같아야 합니다(판정 조건; 파일째 같음과 stab 은 기록만).
     - `-M`·컴파일 로그가 탐침 로그와 바이트째 같고 stderr 는 비어야 합니다.
     - `m4_sparc_cdm` 판정으로 'supported'.
   - 07 파일(= p03 바이트), PROVENANCE·MODIFICATIONS 행, README 문장, D332·D333 행, 스테이지·관문을 봅니다.
   - **M4 장부** 463 → 472(OBJECT_MATCH 433·CBI 39).
7. **시험·회귀·검증**
   - **시험** `test_m4_sparc_cdadopt.py`(§992 시험 꼴; 음성 사례: 탐침 줄 수, cdall·cplus 단위 줄이 섞임, 출력 이름, 바탕 끝 이름, COMMON 조건).
   - **회귀**: 108 + §994 반영 비교 = 109. `scratch/p994/regress.py` 를 `scratch/p996/regress.py` 로 옮기고, 새 일 `('m4_sparc_kdpadopt.py', 'compare', 994)`, 기준 `scratch/p994/re%d.json`(994 는 기록과 비교). plan 925 예외는 §994 처럼(문서 넷이 §994 기준과 다르고 지금 파일과 같음) 둡니다. 도구 칸 차이는 `stage_sparc.py` 만 허용하고, `ALL True 109` 가 아니면 종료 1 입니다.
   - **독립 검증** `scratch/p996/verify996.py`: verify995 의 Mach-O 읽기·재배치 평가를 옮기고 프로젝트 도구는 쓰지 않습니다. 반영 객체 둘의 텍스트·자료 재배치 값을 원본 자리에서 풀어 맞대고, 문서·스테이지·관문·명령·바탕 객체·로그·기록·장부를 봅니다.
   - **앞 검증기**(D246) verify995 본문 예측: "DECISIONS: one D332 row, last"(D333 이 더해짐)와 git(07 에 새 파일 둘·문서, 10_tools 에 새 도구 둘·`stage_sparc.py` 변경)이 BAD, **41 / 43**. 기록 995·탐침 run p03·`m3p994-stage` 는 바뀌지 않으므로 나머지는 참으로 남는다고 봅니다(실행으로 확인).

### 996.3 하지 않는 것
링크·부팅·커밋은 하지 않습니다. 다른 SPARC 파일(받아들인 `cons.c`·`espdma.c` 포함), 앞 기록·도구·검증기, `m4_sparc_cdm.py`·`m4_sparc_fbm.py`·`m4_sparc_leadopt.py` 는 건드리지 않습니다. p03 글은 한 바이트도 바꾸지 않습니다. `consdma.c`·`consplus.c` 는 07 에 두지 않습니다.

### 996.4 codex 교차검토(gpt-6.1-sol, 읽기 전용, 996.1–996.3 코딩 전, 2026-12-08) 판정과 계획 고침
- **내 오류(먼저)**:
  - (1) 996.2-6 에 "판정은 `m4_sparc_cdm` 것(`original_ok`·… 모두 단위 인수)" 이라고 썼습니다. `original_ok` 는 원본 하나만 받습니다(`m4_sparc_cdm.py:350` `def original_ok(O):`). 같은 잘못을 §992.4 (1) 에서 이미 바로잡았는데 되풀이했습니다.
  - (2) 996.1 에서 `-M` 출력이 "그 파일만 의존" 한다고 썼습니다. 실제로는 제 C 파일 하나와 머리 파일 46 개입니다.
  - (3) 996.1 에서 `dma_alloc(` 를 "세 건" 이라 썼습니다. 실제로는 세 파일의 네 줄입니다.
- **판정표**(codex 주장마다 이 세션에서 연 것):

| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| `original_ok` 는 단위 인수를 받지 않음 | `m4_sparc_cdm.py:350` 을 열어 `def original_ok(O):` 확인 | ✅ 채택: `CDM.original_ok(O)` 를 한 번 부르고, 단위 인수 함수는 `gates`·`data_check`·`judge`·`want_places` 넷이라고 고침 |
| 의존 목록에는 머리 파일이 들어 있음 | 로그 02·04 를 python 으로 쪼갬. 02 `consconf.o:` 는 C 파일 `src/src/bsd/dev/sparc/consconf.c` 하나에 `.h` 46 개, 04 `dma.o:` 는 `dma.c` 하나에 `.h` 46 개이고, `consdma`·`consplus` 는 둘 다 0 | ✅ 채택: "제 C 파일 하나와 공유 머리 파일만(다른 탐침 C 파일 없음)" 으로 고침 |
| `dma_alloc(` 는 세 파일의 네 줄 | `if_en.c:324`·`325`(둘 다 `dbdma_alloc(` 부름), `dbdma.c:174`(정의 `dbdma_alloc(int count)`), `dbdma.h:247`(선언)을 엶. 앞 글자가 `b` 가 아닌 `dma_alloc(` 는 0 줄(grep rc 1) | ✅ 채택: "세 파일 네 줄, 모두 `dbdma_alloc`" 으로 고침. 결론(참고 글 없음)은 그대로 |

- codex 가 지적하지 않은 질문도 직접 확인했습니다. 지적이 없다는 것은 근거가 아닙니다.
  - 줄 번호 365·2443·2444·3901·4089·240·2041·3759: `facts996.py` 출력과 `sed -n 3740,3760p` 로 확인했습니다.
  - `m4_sparc_cdm` 의 단위 인수 함수 넷은 탐침 스테이지·되풀이에 기대지 않습니다. 함수 몸은 `_FbmView` 로 `U[u]` 만 빌려 `FBM` 함수를 부르고(`m4_sparc_cdm.py:163–181`), `common_gaps(O, names)`·`commons_check` 도 원본과 인수만 씁니다(`:328–348`).
  - 반면 `base_check`·`stage_check`·`cand_texts_ok`·`run_info` 는 탐침 stage·`m3p994` 기준에 묶여 있으므로 새 도구에서 부르지 않습니다.
- **계획 고침**:
  - 996.1 의 두 문장을 위처럼 읽습니다.
  - 996.2-6 의 판정은 `CDM.original_ok(O)`(한 번)와 단위 인수 넷 `gates`·`data_check`·`want_places`·`judge`, 그리고 `common_gaps`·`commons_check` 입니다.
  - 기록 995 의 꼴 C2 는 `forms['C2']` 가 참인지로 봅니다.

### 996.5 결과(2026-12-08; 받아들임 참, M4 장부 472, 회귀 109, verify996 35/35; 기록 `09_validation/reconstruction/m4-sparc-cd-adopt-20261208.json` 4d632301)
- **내 오류(먼저)**(996.4 의 셋에 이어):
  - (4) 새 도구 시험의 음성 사례 하나가 consconf 컴파일 줄 자리를 `pr[3]`(dma 컴파일 줄)으로 잘못 짚었습니다. 그래서 바꾸기가 일어나지 않아 첫 실행에서 실패했습니다. `pr[1]` 로 고치고, 바뀌었는지 단정하는 줄을 더했습니다(8 OK).
  - (5) `run996.sh` 를 sed 로 만들 때 `m3p994` 를 모두 바꿔, 2 줄 주석의 "268 m3p994-cc objects" 까지 m3p996 이 되었습니다. 돌리기 전에 그 주석만 바로잡았습니다(명령 줄에는 영향 없음).
  - (6) verify996 첫 실행 34/35 의 BAD 하나는 검증기의 잘못된 기대였습니다(보존본 `verify996.py.bak-1`). verify995 의 단위 경로(`bsd/dev/…`)에 붙이던 `src/src/` 를, 이미 `src/` 로 시작하는 `REL` 에 그대로 붙였습니다. `src/` 하나로 고쳤습니다.
- **07 기록**(`scratch/p996/write996.py` 73c9fd7d; 보존본 `scratch/p996/*.before996`):
  - 새 파일 `sparc/src/bsd/dev/sparc/consconf.c` 5854af41·`dma.c` 0d3c06a6(= p03 바이트, 모드 644).
  - PROVENANCE 1,377 행(aca8cf65; `authored` 두 행), MODIFICATIONS 912 줄(456cf67b), README 줄바꿈 60(1f4572c2; 46 번째 항목 끝 한 문장).
- **`stage_sparc.py`**(`scratch/p996/edit_stage996.py` 110c0f47): 4,133 줄(052a775c), 바뀐 옛 줄 [365, 2443, 2444, 3901, 4089].
  - 시험 4,628 줄(e87a31b3), 93 OK(`scratch/p996/test_stage.out`).
- **스테이지** `m3p996-stage`: 922·`replaced` 73·`added` 40·사전 검사 6/6, manifest 66d52a87. **관문** 83 모두 참(새 `sparc994`; gates.json 522c9cc6).
- **도구** `10_tools/reconstruction/m4_sparc_cdadopt.py`(99862c07, 372 줄; `scratch/p996/gen_cdadopt.py` 로 만듦, `m4_sparc_leadopt.py` 와의 차이 `cdadopt-vs-leadopt.diff` 381 줄). 시험 `test_m4_sparc_cdadopt.py`(315798c3) 8 OK.
- **실기** `m3p996-cc`(cmd b47b842f, RUN 538·EXPECT 270; `scratch/p996/run996.sh`): 상태 538 모두 0, 지문 pre = post = m4p995 p03 post(999e6571).
- **반영 비교** 두 번 바이트째 같음(`scratch/p996/cmp1.json` = `cmp2.json` = 기록). 받아들임 열쇠 열 모두 참, `accepted` 참.
  - 268 객체가 `m3p994-cc` 와 파일째 같고, 명령 0–533 의 상태·로그가 같습니다.
  - 새 객체 `V996__S4_037__ccf.o` 5497135a·`V996__S4_038__dma.o` 28465a74 는 §995 p03 탐침 객체와 **파일째 같습니다**(stab 334·305 도 같음). 로그 534–537 = 탐침 로그 02–05, stderr 없음.
  - 두 단위 모두 'supported'(L1 OBJECT_MATCH, 자료 검사 참), `commons_ok` 참(COMMON `_dma_map` 8 과 머리의 셋 64).
  - **M4 장부** 463 → **472**(OBJECT_MATCH 433·CBI 39).
- **회귀** `scratch/p996/regress.py`(f4c72b91): **ALL True 109**(`regress.out`; §994 반영 비교는 기록과 같고, 도구 칸 차이는 `stage_sparc.py` 뿐).
- **독립 검증** `scratch/p996/verify996.py`(c442a0ab, 337 줄; 프로젝트 도구 없음): **35 / 35**(`_verify996.out`).
  - 텍스트 재배치 필드를 원본 자리에서 풀었습니다(ccf 130, dma 46). dma 의 `__data` 포인터 둘도 풀어 원본 낱말과 같음을 확인했습니다.
  - 그 밖에 문서 접두·행, 스테이지·관문, 명령 짜임, 268 객체·로그, 새 객체 = 탐침 객체, 회귀, git 을 보았습니다.
- **앞 검증기**(D246) verify995 본문 **41 / 43**(`scratch/p996/_verify995-after996.out`; 예측대로 "D332 last" 와 git 만 BAD).
- **열린 것**:
  - 파일 나눔 C2 는 사용자 선택입니다(C1·C3 도 바이트로는 맞음). 원래 파일 경계와 이름은 가칭입니다.
  - 링크·부팅은 하지 않았습니다. §995–§996·D332–D333 은 커밋 전입니다.
