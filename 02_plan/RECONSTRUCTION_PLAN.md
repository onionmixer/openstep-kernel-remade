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

## 보관된 세부 계획 색인 (§11–789, §791–924)

§11–244 는 절 번호·내용을 바꾸지 않고 `02_plan/plans/` 의 보관 파일 세 개로 옮겼다(2026-10-03, 사용자 결정 D026). §245–320 도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-245-320.md` 로 옮겼다(2026-10-05, 사용자 지시 “완료된 작업은 완료 문서로 분리”). 기존 인용 "RECONSTRUCTION_PLAN.md N"(N = 11–244)은 아래 색인의 보관 파일에서 같은 번호 절을 찾는다. §321–373 도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-321-373.md` 로 옮겼다(2026-10-07, 사용자 지시 “완료된 작업은 완료 문서로 분리해도 됩니다”; 이 묶음 안의 진단 메모 §341·365·369·371 도 함께 옮김 — 이어지는 진단은 §374). §374 부터는 이 파일 끝에 이어 쓴다. 옮김 검증: 보관 파일 본문을 이어 붙이면 원래 줄과 같음(Python, 아래 숫자). §374–408(x86 마무리, L2·L3)과 §409–436(m68k M0–M3)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-374-408.md`·`plans/RECONSTRUCTION_PLAN-409-436.md` 로 옮겼습니다(2026-10-09, 사용자 지시 “완료된 작업은 알맞게 정리”). 이 옮김의 검증(Python): 두 보관 파일의 본문 1162·1736 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 63 줄을 더한 것과 같습니다. §437 부터는 이 파일 끝에 이어 씁니다. §437–447·§449–457(m68k M3 끝·M5)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-437-457.md` 로 옮겼습니다(2026-10-15, 사용자 지시 “완료된 내용은 정리”). §448 은 멈춘 절(사용자 결정 대기)이라 본문에 남겼습니다. 이 옮김의 검증(Python): 보관 파일 본문 1348 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 21 줄을 더한 것과 같습니다(색인 제목·머리 문단 두 줄 고침 포함). §458 부터는 이 파일 끝에 이어 씁니다. §448·§458–469(m68k M5 의 `ns_timer`·`in_pcb`…`nfs`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-448-469.md` 로 옮겼습니다(2026-10-16, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 에서 완료된 내용은 정리합니다”). §448 은 §468·§469 로 끝나 함께 옮겼습니다. 이 옮김의 검증 숫자는 아래 python 검사로 냈습니다(보관 본문 1343 줄). §470 부터는 이 파일 끝에 이어 썼습니다. §470–482(m68k M5 의 남은 객체 조사와 `kern_exit`…`miniMon`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-470-482.md` 로 옮겼습니다(2026-10-23, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 이 옮김의 검증(python): 보관 본문 1707 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 13 줄과 "현재 상태와 다음 일" 절을 더한 것과 같습니다(색인 제목·머리 문단 고침 포함). §483 부터는 이 파일 끝에 이어 썼습니다. §483–494(m68k M5 마무리)와 §495–508(m68k M4 시작)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-483-494.md`·`plans/RECONSTRUCTION_PLAN-495-508.md` 로 옮겼습니다(2026-10-24, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 이 옮김의 검증(python): 두 보관 본문이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 26 줄을 더하고 "현재 상태와 다음 일" 절의 M4 항목을 새로 쓴 것과 같습니다(색인 제목·머리 문단 고침 포함). §509 부터는 이 파일 끝에 이어 씁니다. §509–523(m68k M4: `mem`·`libc.s`·`monitor.s`·`machargs`·`in_cksum`·`in_bootp`)과 §525–538(`autoconf`·`kern_machdep`·`kdp_machdep`·`clock`·`nextdbgasm`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-509-523.md`·`plans/RECONSTRUCTION_PLAN-525-538.md` 로 옮겼습니다(2026-10-26, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). §524(`np.c`)는 1997 `nextdev/dma.h` 배치에 대한 사용자 결정을 기다리는 멈춘 절이라 본문에 남겼습니다(§448 과 같은 처리). 이 옮김의 검증(python): 두 보관 본문 1069·604 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 29 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §539 부터는 이 파일 끝에 이어 씁니다. §524(`np.c` — §543–549 에서 끝남)·§539–549(`machine_clock`·1997 `dma.h`·`dma.c`·`np.c`)와 §550–566(사운드 `snd_rcv`…`snd_dspqueue`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-524-549.md`·`plans/RECONSTRUCTION_PLAN-550-566.md` 로 옮겼습니다(2026-10-30, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 진행 중인 §567–569(`fd_subr.c`)는 본문에 남겼습니다. 이 옮김의 검증(python): 두 보관 본문 509·686 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 29 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §567 부터는 이 파일 끝에 이어 썼습니다. §567–579(floppy `fd_subr`·`fd_io`·`fd_driver`·`fd_cmds`)·§580–600(`next/machdep.c` 와 전체 `mon/global.h`)·§601–614(행 300–302·263·314·313 의 작은 단위들)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-567-579.md`·`plans/RECONSTRUCTION_PLAN-580-600.md`·`plans/RECONSTRUCTION_PLAN-601-614.md` 로 옮겼습니다(2026-10-30, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”). 진행 중인 §615–616(`pagemove` 와 함수 표 나눔)은 본문에 남겼습니다. 이 옮김의 검증(python): 세 보관 본문 457·615·789 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 1861 줄을 빼고 색인 48 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §617 부터는 이 파일 끝에 이어 씁니다. §615–622(`pagemove`·함수 표 나눔·`trap.c` 첫 진단·1997 `struct pcb`)·§623–636(`pcb.c`·`trap.c`)·§637–642(64 비트 보조 함수·`kernel_pmon.c`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-615-622.md`·`plans/RECONSTRUCTION_PLAN-623-636.md`·`plans/RECONSTRUCTION_PLAN-637-642.md` 로 옮겼습니다(2026-10-31, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”). 진행 중인 절은 없습니다. 이 옮김의 검증(python): 세 보관 본문 456·529·289 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §615 앞의 빈 줄과 그 뒤 1276 줄을 빼고 색인 28 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜와 다음 후보 줄 날짜를 고친 것과 같습니다. §643 부터는 이 파일 끝에 이어 씁니다. §643–655(`snd_stream`·`snd_unix`·`st`·1997 `scsi_ctrl`·`sg`)·§656–674(`sf_access`·`sd`·`scsi`·`sc`·`zscom`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-643-655.md`·`plans/RECONSTRUCTION_PLAN-656-674.md` 로 옮겼습니다(2026-11-01, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”; §664·§671 은 절 제목이 없어 색인에 없고, §663·§670 안의 결과 절로 함께 옮겨짐). 진행 중인 절은 없습니다. 이 옮김의 검증(python): 두 보관 본문 616·744 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §643 앞의 빈 줄과 그 뒤 1361 줄을 빼고 색인 30 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜·다음 후보 줄·SPARC 줄을 고친 것과 같습니다. §675–689(m68k M4 의 `if_bus`·`km`·`od`·`pmap`·`ev`)와 §723–729(`ev_ioctl`·`if_en`·`ev_kbd`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-675-689.md`·`plans/RECONSTRUCTION_PLAN-723-729.md` 로 옮겼습니다(2026-11-03, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”; §680·§684 는 절 제목이 없어 색인에 없고, §679·§683 안의 결과 절로 함께 옮겨짐). §690–722(다른 세션의 `ev_mouse` 단위 진단)는 그 단위가 아직 받아들여지지 않아 본문에 남겼고, 이어지는 이 세션의 §730–733 도 본문에 있습니다(§448·§524·§567 과 같은 처리; §723–729 는 그 사이에 끼어 있어 따로 옮김). 이 옮김의 검증(python): 두 보관 본문 1223·763 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §675 앞의 빈 줄과 그 뒤 1223 줄, §723 앞의 빈 줄과 그 뒤 763 줄을 빼고 색인 20 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜와 받아들인 객체·다음 후보·이벤트 단위 줄을 고친 것과 같습니다. §734 부터는 이 파일 끝에 이어 씁니다. §690–789(이미 따로 보관한 §723–729 제외)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-690-722.md`·`plans/RECONSTRUCTION_PLAN-730-739.md`·`plans/RECONSTRUCTION_PLAN-740-754.md`·`plans/RECONSTRUCTION_PLAN-755-771.md`·`plans/RECONSTRUCTION_PLAN-772-777.md`·`plans/RECONSTRUCTION_PLAN-778-789.md` 로 옮겼습니다(2026-11-09, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §690–722 는 그 단위를 §736 에서 받아들였으므로 함께 옮겼습니다. §759·§780 은 절 제목이 없어 색인에 없고, §758·§779 안의 결과로 함께 옮겨졌습니다. 이 옮김의 검증(python): 여섯 보관 본문의 줄을 이어 붙이면 §690 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 8 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §690 앞의 빈 줄과 그 뒤 줄을 빼고 색인 줄을 더하고 색인 제목·이 문단을 고친 것과 같습니다. §790 부터는 이 파일 끝에 이어 씁니다. §791–908(SPARC M0·M2·M3·M5)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-791-795.md`·`plans/RECONSTRUCTION_PLAN-796-808.md`·`plans/RECONSTRUCTION_PLAN-809-817.md`·`plans/RECONSTRUCTION_PLAN-818-841.md`·`plans/RECONSTRUCTION_PLAN-842-865.md`·`plans/RECONSTRUCTION_PLAN-866-889.md`·`plans/RECONSTRUCTION_PLAN-890-908.md` 로 옮겼습니다(2026-11-16, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 일곱 보관 본문의 줄을 이어 붙이면 §791 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 6 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §791 앞의 빈 줄과 그 뒤 줄을 빼고 색인 118 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 다음 후보 줄을 고친 것과 같습니다. §909 부터는 이 파일 끝에 이어 씁니다. §909–924(SPARC M5 다섯째 묶음: `disk_label`·`if_vtrip`·`tty` 의 탐침과 반영(D228–D230), `kern_prot` 넷째–여섯째 탐침(D231 보류), 남은 범위 조사, M5 잔여 `kalloc`·`ns_timer` 의 탐침과 반영(D232·D233), `kern_xxx` 탐침(D234))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-909-924.md` 로 옮겼습니다(2026-11-17, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 진행 중인 §925(D234 반영, 독립 검증 남음)와 §790(SPARC 총괄 계획)은 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 2030 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §909 앞의 빈 줄과 그 뒤 2030 줄을 빼고 색인 16 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §925 와 그 뒤 절은 이 파일 끝에 이어 씁니다.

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

## 현재 상태와 다음 일 (2026-11-17)

- m68k 는 M7·M8 까지 끝났습니다. 지금의 07 로 한 번에 다시 만든 커널이 원본과 바이트 단위로 같고(§787, run `m7p787-cc1`·`m7p787-ln1`), QEMU 에서 Workspace 까지 부팅합니다(§788). 아래 2026-11-03 항목의 m68k 수치(M5 206/208, 코드 차이가 남은 객체 2 개, M4 67 개)는 그 시점의 기록이며, 지금은 M5 코드 검증 208/208, M4 76 개입니다.
- SPARC 는 §790 총괄 계획에 따라 M0·M2·M3 를 마치고 M5 를 진행 중입니다(§791–924 는 보관). 221 단위 집계는 OBJECT_MATCH 189 + CODE+BSS_INFERRED 28 + L1_RESOLVED_MATCH 2, 남은 2(`kern_prot`(D231 보류)·`ip_output`(보류))입니다(§923 뒤). M5 잔여 다섯 단위(§919) 가운데 `kalloc`·`ns_timer` 는 CODE+BSS_INFERRED(§921·§923)이고, `kern_xxx` 는 §925 에서 반영 중입니다(D234; 반영 비교는 OBJECT_MATCH, 독립 검증 남음). 다음은 `mach_process`·`vm_unix`, 그 뒤 M4 이며, M9(L4 회귀 시험)는 보류입니다(D181).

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

## 925. M5-SPARC-107 — D234 반영: `bsd/sparc/reboot.h` SPARC 머리 덮어쓰기(§924 `k01`), 223 + `kern_xxx` 전체 재컴파일(코딩 전 계획, 2026-11-17; 실기는 컴파일만, 07 본 트리 불변)

### 925.1 사실(python; `scratch/p925/_facts.out`, `_latest.out`)
- **D234**: 머리 꼴(`k01`)을 SPARC 덮어쓰기 `07_kernel/v183.34/sparc/src/bsd/sparc/reboot.h` 에 두고, `stage_sparc.py` `OVLFROM` 에 등록합니다. `kern_xxx.c` 는 07 그대로입니다.
- **덮어쓰기 글**: §924 `k01` 스테이지 파일(33 줄, SHA `cb95f420…`)에서 표지 `plan 924 (SPARC)` 하나(25 행, 묶음의 설명 주석)를 `plan 925 (SPARC)` 로 바꾼 글입니다. 33 줄, SHA `167a527d…` 이고, SDK 사본(23 줄, `8bb7e436…`)과의 차이는 +10/−0(22–31 행 묶음)입니다. 번호를 924 로 되돌리면 `k01` 파일과 같습니다. 바뀐 줄은 주석 하나이고 줄 수·줄 위치는 그대로입니다.
- **스테이징**: 머리 파일은 `SPARC_C` 가 아니라 `overlay_kind` 의 'header' 갈래로 들어갑니다(`stage_sparc.py:1940–1943`). 첫 계획을 `OVLFROM` 에 적지 않으면 기본값 811 이 되어 앞 계획 스테이지마다 들어갑니다. 바탕 `m3p809-stage` 에 SDK 사본이 있으므로 `replaced` 에 들어갑니다(반영 뒤 891 경로, `replaced` 60·`added` 9 예상).
- 덮어쓰기 트리를 걷는 도구는 `stage_sparc.py` 뿐이고(전수 검색), 트리를 걷는 옛 검증기는 `verify811` 입니다.
- **바탕 스테이지** `m3p923-stage`: 매니페스트 SHA `58b50f2e…`, 파일 891, `replaced` 59·`added` 9. 관문 기록 `m3p923/gates/gates.json` 은 56 개이고 `sparc923` 은 없습니다.
- **지금 상태의 재현**(`_latest.py`): `m3p815-cc`…`m3p923-cc` 반영 run 42 개를 계획 차례로 겹친 단위별 가장 새 객체 223 개가 §924 대조 `c00`(지금 스테이지에서 새로 컴파일) 객체와 모두 파일째 같습니다. §924 `k01` 의 223 객체도 `c00` 과 파일째 같았습니다.
- §924 기록 SHA `74f3f195…`, `k01` `kern_xxx` 객체 SHA `b59966b8…`. §923 반영 기록의 221 집계 189/28/2/2, 잔여 장부(미컴파일 3, CBI 2). 지문 기준 `m5p924/tools-post.txt`(`999e6571…`).
- **앞 검증기**: 앞 결과 파일을 덮어쓰는 것은 `verify921`·`verify923`·`verify924` 셋입니다(`after.out` 전수 검색). 셋의 지금 출력(22·24·26 개)을 `scratch/p925/p921-sweep`·`p923-sweep`·`p924-sweep` 에 바이트째 보존했습니다. `verify924` 의 앞 검증기 묶음은 25 개(811, 893–923)입니다. 계획 811–924 의 검증기 파일 전부가 아니라, §923·§924 가 써 온 그 묶음입니다.
- **반영 뒤 예상**(술어를 읽어 예측; 실행으로 확인함): `verify811` 79 → 80 검사, BAD 28 그대로(새 파일은 '프로젝트 글만' 통과). `verify923` 18/18 → 15/18(PROVENANCE `:407` 의 '뒤 한 행', MODIFICATIONS·README `:421`·`:424`, 앞 검증기 `:474` 의 811 기대). `verify924` 15/15 → 12/15(덮어쓰기 없음 `:108`, 도구 `:406`, 앞 검증기 `:420`). 그 밖은 결과 줄이 그대로입니다.

### 925.2 방법(§921·§923 꼴 + 전체 재컴파일)
1. **덮어쓰기 파일**: `stage_sparc.rb_build(SDK 사본, 925)` 로 만듭니다. 차이 `06_reconstruction/evidence/sparc-reboot_h.diff`(SDK 사본 → 덮어쓰기, difflib, +10/−0).
2. **`stage_sparc.py`**:
   - `OVLFROM['src/bsd/sparc/reboot.h'] = 925`; 상수 `STAGE_923`·`STAGE_923_SHA`(`58b50f2e…`)·`RB`·`RB_SDK_SHA`·`RB_PROBE`(`m5p924-k01-stage`)·`RB_PROBE_SHA`(`cb95f420…`).
   - `rb_build(sdk_text, n)`: SDK SHA·23 줄·앵커(19 행 `Empty file (publicly)`, 21–23 행)를 단정하고 1–21 행 + 묶음 10 줄(표지 `plan n (SPARC)` 하나, `RB_COMMAND 0x00100000` 만, `RB_NOFP` 없음) + 22–23 행.
   - `rb_restore(text, sdk)`: `text == rb_build(sdk, 925)` 일 때만 SDK 사본을 돌려줍니다(묶음의 자리·글·표지 하나를 모두 요구).
   - `rb_number_back(text)`: `text == rb_build(SDK, 925)` 를 요구하고 `plan 925 (` → `plan 924 (`.
   - `precheck_925`: `m3p923-stage` 매니페스트 SHA 고정, 같은 경로, 내용은 `RB` 만 다름; 그 파일 = `rb_build(바탕 파일, 925)`, 되돌리면 바탕 파일(= SDK SHA); 번호 되돌림 = `k01` 파일(SHA 고정); 출처는 SPARC 덮어쓰기.
   - `ts`·`pre` 사슬 맨 앞에 `PLAN >= 925`; 관문에 `(923, STAGE_923)`(계획 828–925); 허용 계획에 925; 문서 문단.
3. **시험** `test_stage_sparc.py`: 묶음 안 한 글자·표지 빠짐·'plan 924' 남음·`RB_NOFP` 더함·SDK 사본 바뀜 음성; 앞 계획(811–923)은 이 파일을 'skip', 925 는 'header'; `precheck_925` 양성·음성(다른 파일 바뀜, 출처 다름, 얼린 탐침 바뀜, 바탕 매니페스트 바뀜).
4. **스테이지** `m3p925-stage`, **관문** `08_build/artifacts/m3p925/gates/gates.json`: 이름 집합 = §923 의 56 개 + `sparc923`, 모두 참.
5. **명령** `m3p925-cc`: §924 `k01` 명령의 출력 앞머리 `P924k01__` 를 `V925__` 로만 바꿉니다. RUN 446(컴파일 224 = 223 + `kern_xxx`, `-M` 222 = §815 의 221 + `kern_xxx`; `kalloc`·`ns_timer` 는 `-M` 없음), EXPECT 224. 도구가 토큰 같음을 단정합니다.
6. **실기** `scratch/p925/run925.sh`(§924 꼴): LOCK 확인, 지문 앞 = `m5p924/tools-post.txt`, run, 지문 뒤 = 앞.
7. **반영 비교** `m5_sparc_kxxx.py adopt-cmd`·`adopt-compare`(§924 상수·동작은 그대로):
   - 전역(07·SDK·이미지 SHA, 덮어쓰기 SHA = `rb_build` 글, 지문), run 무결성(§924 의 검사 + 상태 색인·rc·출력 매니페스트), 스테이지 매니페스트(`plan` 925, 사전 검사 셋 참, `replaced` 에 `RB` 한 번, 출처), 관문 이름 집합·모두 참.
   - **기준 둘**(열쇠 집합 223 이 같아야 함): (a) §924 `c00`; (b) 단위별 가장 새 반영 객체 — 반영 run 42 개의 이름 목록을 도구 상수로 고정하고(DONE·FAILED 없음·게시 확인, 한 run 안 열쇠 중복 거부), 단위마다 run·경로·SHA 를 기록합니다.
   - 223 객체가 두 기준과 짝마다 파일째 같고, 공유 명령 0–443 의 상태·`.err`·`.out` 이 `c00` 과 같아야 합니다.
   - `kern_xxx`: §924 판정 함수(`judge`·`symbol_gate`)로 '지지'; `-M` 출력에 `src/src/bsd/sparc/reboot.h`; §924 `k01` 객체와 **파일째 같음을 요구**합니다(다르면 멈추고 차이를 밝힘; canon·sig 같음은 따로 적음).
   - 221 집계: 221 객체가 가장 새 반영 객체와 파일째 같으므로 §923 기록의 집계가 그대로입니다(189/28/2/2, 분모 221 그대로). 잔여 장부(따로): `kern_xxx` OBJECT_MATCH, `kalloc`·`ns_timer` CBI, `mach_process`·`vm_unix` 미컴파일.
   - 문서: PROVENANCE 1 행(7 칸; 종류 `nextdev-os42+authored`; 출처 SPARC SDK `/NextDeveloper/Headers/bsd/sparc/reboot.h` SHA `8bb7e436…`(`s4c-nextdev-headers-20261002.json`); 고지 'license TBD (D017); no notice present in the SDK file'; 바뀜 칸에 D234·묶음·값의 원본 근거(0xf0013a78)·이름 근거(SDK m68k `reboot.h:23`)·차이 파일·파일 SHA; 증거 칸에 §924·§925 기록), MODIFICATIONS 1 행, README 46 행 끝에 한 문장. 도구가 행 내용을 단정합니다.
   - 기록 `09_validation/reconstruction/m5-sparc-kxxx-adopt-20261117.json`(두 번 같음): 입력 해시(명령·run 매니페스트·지문·관문·기준 목록과 단위별 대응·§924 기록), 두 비교, `kern_xxx` 판정, 문서 검사, 도구 해시.
8. **시험** `test_m5_sparc_kxxx.py` 에 더함: 기준 목록(빠진 run, 목록 밖 run, 열쇠 중복·빠짐), 명령 대응(접두 틀림), 상태 rc·색인 중복, 로그 다름, 출력 매니페스트 항목 틀림, 관문 이름 빠짐·거짓, PROVENANCE 칸 틀림, 파일째 같음과 canon·sig 같음의 구별.
9. **회귀** `scratch/p925/regress.py`: §923 의 75 개 + `m5_sparc_nstimer.py adopt-compare`(923) + `m5_sparc_kxxx.py compare`(924) = 77 개. 출력은 새 자리(`scratch/p925/re*.json`, 미리 있으면 거부), rc 0 필수, 도구 칸 밖이 기록과 같아야 합니다. 도구 칸은 §923 회귀 출력(`scratch/p923/re*.json`; 새 두 개는 기록)과 비교해 달라진 이름이 `stage_sparc.py`·`m5_sparc_kxxx.py` 안이어야 합니다.
10. **독립 검증** `scratch/p925/verify925.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음):
    - 07 본 트리·`nextdev_private`·SDK 사본 불변, 덮어쓰기를 SDK 사본에서 스스로 구성(= `k01` 파일, 번호만), 차이 파일 재생성.
    - 스테이지(= `m3p923-stage` 에서 그 파일만, 매니페스트 숫자), 관문 이름 집합, 지문, run 무결성, 명령 줄을 스스로 만듦(§924 `k01` 줄에서 이름만).
    - 223 짝(§924 `c00` 과 스스로 고른 가장 새 반영 객체)과 로그. `kern_xxx` 객체는 절 집합·기호·원본 자리·재배치 모두 소비·`__text` 전 낱말을 스스로 풀어 지지를 스스로 정하고, `k01` 객체와 파일째 같음을 봅니다. 자체 시험을 둡니다.
    - 집계·잔여, PROVENANCE·MODIFICATIONS·README·D234 행, 기록 재현, 도구(바뀐 것은 `stage_sparc.py`·`m5_sparc_kxxx.py`·그 시험 둘만).
    - 앞 검증기: `verify924` 하나를 돌립니다(그 안에서 앞 25 개가 돎). 돈 뒤 `scratch/p921`·`p923`·`p924` 의 새 출력을 `scratch/p925/sweep-after/` 로 옮겨 두고, 보존한 925 전 출력과 검사 줄마다(상태와 검사 이름) 맞댑니다. 바뀌어도 되는 것은 925.1 의 예상 목록뿐입니다(811 의 새 OK 한 줄과 수, 923 의 셋, 924 의 셋). 정보 줄의 차이는 적습니다.

### 925.3 하지 않는 것
- 07 본 트리·`nextdev_private/`·SDK 사본·공통·m68k 덮어쓰기 변경, `kern_xxx.c` 덮어쓰기, x86·m68k 컴파일, 링크, 커밋, `mach_process`·`vm_unix`.
- 앞 검증기·앞 기록은 고치지 않고, 시간 의존 검사의 결과를 적습니다.

### 925.4 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. 명령 수 설명을 "223 객체의 컴파일·`-M` 444" 로 적었습니다. python 으로 세니 컴파일 224·`-M` 222(`kalloc`·`ns_timer` 는 `-M` 없음)입니다. 고쳤습니다.
2. "`verify924` 하나로 앞 검증기를 모두 대신한다" 고 적었습니다. 그것은 그 25 개 묶음일 뿐입니다. 또 `verify921`·`923`·`924` 가 앞 출력을 덮어쓰므로 기준이 움직입니다. 925 전 출력을 셋 모두 보존하고, 맞대는 기준을 그 보존본으로 고정했습니다.
3. `kern_xxx` 를 `k01` 과 "파일째 또는 canon·sig 같음" 으로 받을 생각이었습니다. canon·sig 는 STABS 를 빼므로, 파일째 같음을 요구로 바꿨습니다.
4. `_latest.py` 를 기준으로 그대로 쓰려 했습니다. run 상한·목록·DONE 확인·중복 거부가 없어, 반영 run 자신이 기준이 될 수 있습니다. 도구 상수로 고정합니다.
5. 관문을 '57 개 모두 참' 으로 적었습니다. 이름 집합(§923 56 + `sparc923`)으로 바꿨습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 925.1 의 SHA·줄 수·+10/−0·25 행·번호 되돌림 | 내 python(`_facts.out`) | ✅ 사실(같은 값) |
| 명령은 컴파일 224·`-M` 222 | python: `m5p924-sparc-k01.cmd` RUN 446, ` -c ` 224, ` -M ` 222 | ✅ 내 오류 1 |
| `verify923` 은 407·421·424·474 행으로 15/18 | `verify923.py` 의 네 줄 열람(뒤 한 행 `count('\n') == 1`, README `endswith`, EXPECT 811 `SOME BAD 79`) | ✅ 사실(예상에 적음, 실행으로 확인) |
| `verify924` 는 108·406·420 행으로 12/15 | `verify924.py` 세 줄 열람 | ✅ 사실 |
| `verify811` 은 80 검사·BAD 28 | `verify811.py:14–55` 열람(새 파일은 '프로젝트 글만' 검사로 감; 머리에 Apple·Carnegie·Darwin 글 없음) | ✅ 사실(내 예상과 같음) |
| 앞 출력을 덮어쓰는 검증기 셋, 기준이 움직임 | `after.out` 전수 grep(921·923·924 만) | ✅ 내 오류 2, 셋 보존 |
| `verify924` 의 앞 비교는 약함(끝 줄·90 자) | `verify924.py:411–420` 열람 | ✅ 반영(검사 줄마다 비교) |
| `_latest.py` 는 상한·목록·검사 없음 | `_latest.py:4–19` 열람 | ✅ 내 오류 4 |
| canon·sig 는 STABS 를 뺌 | `m5_sparc_probe.py:264–273` 열람(앞 절에서) | ✅ 내 오류 3 |
| 관문은 이름 집합으로 | python: §923 관문 56, `sparc921` 있음·`sparc923` 없음 | ✅ 내 오류 5 |
| `OVLFROM` 등록이 앞 스테이지를 지킴, 'replaced' | `stage_sparc.py:1940–1943`·`1977–1984` 열람 | ✅ 사실; 관문(앞 스테이지 재현)으로 실행 확인 |
| 트리를 걷는 다른 도구 없음 | 내 전수 grep(`v183.34/sparc` 또는 `stage_sparc` 를 쓰는 도구 47 개 가운데 덮어쓰기 트리를 걷는 것은 `stage_sparc` 뿐, 나머지는 파일 경로만) | ✅ 사실 |
| 사전 검사에 바이트 계약·SHA 고정 | 설계 | ✅ 반영 |
| 비교기 음성 시험·기록 꼴·PROVENANCE 칸을 구체로 | 설계; PROVENANCE 250·1265 행 열람 | ✅ 반영 |
| 회귀: 새 자리, rc 필수, 도구 차이 허용 목록 | `scratch/p923/regress.py:14–22` 열람(있는 출력을 읽고 `tools` 를 통째로 뺌) | ✅ 반영 |
| 바뀐 줄은 주석 하나라 객체 차이의 이유 없음; 같음은 측정할 것 | 내 python(줄 수·자리 같음) | ✅ 사실; 파일째 같음을 요구 |
| 실행 시간 '약 3 시간'·'반' 은 기록 없음 | 실행 중 `ps` 경과(2:26 에 마지막 하나 남음)로 본 값, 기록은 없음 | ⚖️ 추정으로만 적음 |

### 925.5 결과(2026-11-18; 실기는 컴파일만, 07 본 트리 불변)
내 오류(먼저):
1. 코딩 전 오류 다섯은 925.4 에 적었습니다(명령 수 설명, `verify924` 하나로 모두 대신한다는 말과 움직이는 기준, canon·sig 로 받으려던 것, 고정하지 않은 가장 새 객체 목록, 관문 수만 센 것).
2. 코딩 중: 새 시험 `test_reboot_restore` 가 `re` 를 들이지 않아 첫 실행이 오류 하나로 끝났습니다(`test_stage_sparc.out.run1`, 63/64). 시험 글만 고쳤습니다.
3. 실기 스크립트를 §924 스크립트에서 바꿔 만들려다, 내 단정(`'p924/'` 없음)이 지문 기준 경로 `m5p924/tools-post.txt` 와 부딪혀 멈췄습니다. 파일은 쓰지 않았고, 스크립트를 따로 썼습니다.
4. 독립 검증 첫 실행은 사용자 요청(PC 재부팅)으로 중단했습니다(출력 0 B, `verify925.out.run1`).
5. 그 뒤 §909–924 를 보관 파일로 옮기자(2026-11-17, 사용자 지시) 계획 앞머리 검사가 맞지 않게 되어, 제 계획 검사와 앞 검증기 기대를 그에 맞게 고쳤습니다(`verify925.py.run1` → 현재).
   - 그래서 925.1 의 예상(923 15/18, 924 12/15)은 각각 계획 검사 하나가 더 거짓이 되어 923 14/18, 924 11/15 가 됩니다.
6. 둘째 실행(`verify925.out.run2`, 16/17)에서 제 허용 규칙이 너무 좁았습니다. `plan:` 이름의 검사만 허용했는데, 보관 옮김의 연쇄가 네 곳 더 있었습니다.
   - 919: 기록과 계획을 한 줄에 묶은 검사. 기록 부분은 python 으로 따로 셈해 참이었습니다.
   - 912·915·921: 안에서 돌린 앞 검증기의 결과 수를 고정한 검사. 바뀐 결과는 911(12/14→11/14)·912(17/18→15/18)·913(10/11→9/11)·914(10/12→9/12) 이고, 이들의 뒤집힘은 모두 계획 검사이거나 그 연쇄입니다.
   - 이 두 경우를 근거와 함께 명시적으로 허용하도록 고쳤습니다. 둘째 실행의 출력으로 미리 돌려 보았고, 음성 시험 둘(916 의 계획 밖 검사 뒤집기, 921 의 인용 결과 바꾸기)도 잡았습니다. 그 뒤 셋째 실행이 17/17 입니다.

- **덮어쓰기** `07_kernel/v183.34/sparc/src/bsd/sparc/reboot.h`(33 줄, SHA `167a527d…`): SDK 사본 1–21·22–23 행 + `KERNEL_PRIVATE` 묶음 10 줄(표지 `plan 925 (SPARC)` 하나, `RB_COMMAND 0x00100000`). 차이 `06_reconstruction/evidence/sparc-reboot_h.diff`(+10/−0). PROVENANCE 1 행(`nextdev-os42+authored`), MODIFICATIONS 1 행, README 46 행 한 문장.
- **도구**:
  - `stage_sparc.py` 에 `OVLFROM` 등록(925), `rb_build`·`rb_restore`·`rb_number_back`·`precheck_925`, `--plan 925` 를 더했습니다. 시험 64/64 입니다.
  - `m5_sparc_kxxx.py` 에 `adopt-cmd`·`adopt-compare`(고정한 반영 run 42 개, `accept925`)를 더했습니다. 시험 11/11 입니다.
- **스테이지** `m3p925-stage`: 891 경로, `replaced` 60(새 머리 한 번)·`added` 9, 사전 검사 3/3. **관문** 57 개(§923 의 56 + `sparc923`) 모두 참.
- **run** `m3p925-cc`: 446 명령 모두 0, 게시. 지문은 앞뒤가 같고 §924 뒤와 같습니다.
- **판정**(기록 `09_validation/reconstruction/m5-sparc-kxxx-adopt-20261117.json`, SHA `8976bf8d…`, 두 번 돌려 바이트째 같음): `expected` 참.
  - `kern_xxx`: 사유 없는 `OBJECT_MATCH`(584 B, 0xf0013884, 함수 일곱 `MATCH`), §924 `k01` 객체와 파일째 같음. 분류 OBJECT_MATCH.
  - 223 객체(221 + `kalloc`·`ns_timer`): §924 `c00` 과, 그리고 고정한 반영 run 42 개의 가장 새 객체와 모두 파일째 같습니다. 공유 명령 0–443 의 상태·로그도 `c00` 과 같습니다.
  - 221 집계 189/28/2/2 그대로(분모 221). M5 잔여 장부: OBJECT_MATCH 1(`kern_xxx`), CBI 2(`kalloc`·`ns_timer`), 미컴파일 2(`mach_process`·`vm_unix`).
- **회귀** `scratch/p925/regress.py` 77 개 모두 도구 칸 밖에서 기록과 같습니다. 도구 칸의 차이는 `stage_sparc.py`(35)·`m5_sparc_kxxx.py`(1) 뿐입니다.
- **독립 검증** `scratch/p925/verify925.py`(출력 `verify925.out`) **17/17**(셋째 실행):
  - 07·`nextdev_private`·SDK 사본 불변, 덮어쓰기와 차이 파일을 스스로 다시 만들었습니다.
  - 스테이지·관문 이름 집합·지문·명령 줄·run 무결성을 보았고, 223 짝과 가장 새 반영 객체를 스스로 골라 맞댔습니다.
  - `kern_xxx` 를 엄격히 풀어 지지를 스스로 정했고, 자체 시험을 했습니다.
  - 기록·문서·도구·계획을 확인했습니다.
  - 앞 검증기: `verify924` 를 돌리고, 그 25 개의 출력을 925 전 보존본과 검사 줄마다 맞댔습니다. `verify924` 는 FAILURES 11/15(덮어쓰기 없음·도구·앞 검증기·계획), 811 은 SOME BAD 80(BAD 28, 새 머리는 '프로젝트 글만' 통과), 923 은 FAILURES 14/18(PROVENANCE·MODIFICATIONS/README·앞 검증기·계획)입니다. 나머지는 보관 옮김으로 생긴 계획 검사와 그 연쇄만 바뀌었습니다(911–922). 새 출력은 `scratch/p925/sweep-after/` 에 두었습니다.
- **한계**:
  - SPARC 컴파일만 했습니다. 링크·부팅과 x86·m68k 컴파일은 하지 않았습니다.
  - 머리의 원래 자리와 철자는 바이트로 가려지지 않습니다.
  - 앞 검증기의 시간 의존 검사(811 의 수, 923·924, 보관 옮김으로 거짓이 된 계획 검사)는 고치지 않았습니다.
- **다음**: M5 잔여의 남은 둘 `mach_process`(`PSL_T`, 기계 의존)·`vm_unix`(첫 컴파일), 그 뒤 M4.

## 926. M5-SPARC-108 — M5 잔여 넷째 `vm_unix`: 07 글 그대로의 첫 SPARC 컴파일과 판정, 전처리 매크로 진단(코딩 전 계획, 2026-11-18; 07 변경 없음, 실기는 컴파일만)

### 926.1 사실(python·열람; `scratch/p926/_facts.out`, `_facts1.out`, `_facts2.out`)
- **차례**: M5 잔여의 남은 둘 가운데 `vm_unix` 를 먼저 합니다. 07 글을 고치지 않고 맞을 수 있는 단위이고, `mach_process` 는 SPARC 에 없는 `PSL_T`(단일 걸음 비트) 때문에 기계 의존 코드를 원본 바이트로 써야 할 수 있어 위험이 더 큽니다.
- **07** `07_kernel/src/vm/vm_unix.c`: 724 줄, SHA `69ee5717…`, PROVENANCE 575 행(NeXTMach `mk-108.1/vm/vm_unix.c`, plan 221 작성 줄). 공통·SPARC·m68k 덮어쓰기는 없습니다. 지금 스테이지 `m3p925-stage`(매니페스트 SHA `10d7eee0…`)의 파일은 07 과 같습니다.
- **SPARC 에서 컴파일된 적이 없습니다**. §809 의 대상 고르기 `m3_sparc_wide.targets()`(`m3_sparc_wide.py:82–85`)는 `sparc-text-objects.tsv` 에서 x86 분류가 `contiguous` 인 행만 받는데, `vm_unix` 는 `split` 입니다(162 행). 그 바탕에는 M2 행 227 의 x86 `machdep/i386/fault_copy.c` 와의 충돌이 있습니다. `m3p815-cc.cmd`·§811 진단 줄에도 없습니다. G1X 에는 `-M`·`-c` 줄이 하나씩 있습니다.
- **원본 행**: 0xf0089dc8–0xf008a708(2,368 B), 함수 24 개(`save` 경계 = 기호): `_useracc` 80 · `_vslock` 64 · `_vsunlock` 204 · `_subyte` 40 · `_suibyte` 40 · `_fubyte` 44 · `_fuibyte` 44 · `_suword` 40 · `_fuword` 44 · `_suiword` 40 · `_fuiword` 44 · `_swapon` 12 · `_procdup` 364 · `_chgprot` 76 · `_unix_pid` 64 · `_task_by_unix_pid` 200 · `_task_by_pid` 96 · `_vm_object_special` 236 · `_device_pagein` 24 · `_device_pageout` 24 · `_device_dealloc` 56 · `_fake_u` 244 · `_gc_init` 28 · `_gc_control` 260. 바로 뒤 0xf008a708 은 `_vm_user_init` 입니다.
- **함수 열은 m68k 와 같고 x86 과 다릅니다**: m68k `M4_vm_unix.o`(`__text` 2,078 B, `__cstring` 137 B)는 같은 24 이름·같은 차례입니다. x86 `L2_160__vm_unix.o`(`__text` 1,976 B, `__data` 137 B)는 `_subyte`…`_fuiword` 여덟이 없는 16 개입니다.
  - 07 의 그 여덟은 235 행 `#if defined(sun) || BALANCE || defined(i386)` 의 `#else` 쪽(237–305 행)에 있습니다. `sun`·`i386` 이 정의되지 않고 `BALANCE` 가 거짓이면 07 글 그대로 여덟이 들어갑니다(예측; 객체와 전처리 진단으로 확인).
  - 그 밖에 값이 객체를 바꾸는 조건: `NeXT`(212·336·348·388 행), `MACH_XP`(463–629 행; 스테이지 `generated/mach_xp.h` 는 0), 그 안의 `sun`(552 행), `lint`(228 행), `MACH_SLOCKS`(= `NCPUS > 1 || MACH_LDEBUG || DRIVERKIT`, `kern/lock.h:66`; 스테이지 `DRIVERKIT 1`).
- **기호**(`_facts2.py`): 미정의는 x86·m68k 각 42, 공통 40. m68k 에만 `_copyin`·`_copyout`(여덟 함수가 부름), x86 에만 `_splsched`·`_splx`(`fake_u` 670·674 행이 부름; SPARC SDK `kernserv/sparc/spl.h:27·50` 도 함수로 선언, SPARC `machspl.h` 는 형만 줌). COMMON 은 x86 14·m68k 15, 공통 13(같은 크기). x86 에만 `_gc_lock`(688 행 `decl_simple_lock_data`; `MACH_SLOCKS` 참이면 생김), m68k 에만 `_pv_head_table`·`_pv_list_zone`(m68k 덮어쓰기 `machdep/m68k/pmap.h:59–60` 에만 정의, SPARC `pmap.h` 에는 없음). 자료·지역 텍스트 기호는 없습니다.
- **stderr**: x86(`s6ln-g1a` `319.err`)·m68k(`m7p787-cc1` `86.err`) 모두 154 B 로 바이트째 같습니다(함수 문맥 줄 + 627 행 `kfree` 경고 줄).
- **`-E -dM` 선례**: `s5p2-pre-2` 의 i386 `-traditional-cpp -E -dM src/probe/empty.c` 가 상태 0 으로 매크로를 냈습니다. 이번에는 `vm_unix.c` 전체를 전처리하므로 출력은 컴파일러 미리 정의가 아니라 파일 끝의 매크로 상태입니다(파일 안 `#undef u_comm`…`u_cru` 649–679 행의 아홉 포함).
- 바탕은 `m3p925-stage` 그대로이고(새 스테이지 없음), 지문 기준은 `m3p925/tools-post.txt` 입니다.

### 926.2 방법(새 도구 `10_tools/reconstruction/m5_sparc_vmunix.py`; §924 `m5_sparc_kxxx.py` 꼴; 앞 도구는 고치지 않음)
1. **명령**(도구가 221 줄 재현과 G1X 줄을 단정):
   - `m5p926-sparc-a00`: `vm_unix` 의 `-M` 줄(`dep_line`)과 컴파일 줄(`sparc_line(G1X 줄, False, 'stage/P926a00__L2_160__vm_unix.o')`), EXPECT 하나.
   - `m5p926-sparc-dm`(진단, 따로 run, EXPECT 없음): 같은 깃발의 `-E -dM src/src/vm/vm_unix.c`(출력 `00.out`).
2. **실기** `scratch/p926/run926.sh`(§925 꼴): LOCK 확인, 지문 앞 = `m3p925/tools-post.txt`, run `a00` → `dm`, 지문 뒤 = 앞.
   - `a00` 의 collect 가 실패하면, 그 실패가 컴파일 줄(색인 01) 하나의 종료 값과 빠진 EXPECT 뿐일 때만 계속합니다(컴파일 실패로 적음). 그 밖의 collect 실패는 멈춥니다.
   - `dm` 의 collect 실패도 명령 00 의 종료 값 하나뿐일 때만 계속합니다(진단 실패로 적음). 어느 경우에도 뒤 지문은 받습니다.
3. **판정**(`compare`):
   - 전역: 07·이미지 SHA, 바탕 스테이지 매니페스트 SHA·파일 = 07, 지문.
   - run 무결성(§924 의 검사: 입력·도구·준비 원본·정규 파일·DONE·FAILED·run 줄·상태 색인·출력 매니페스트), 게시 여부와 로그 자리.
   - 진단 기대(실행 비교와 따로 적음): 컴파일 stderr = x86 `319.err` 바이트째(예측), `-M` 의 stderr 0 B·출력에 `src/src/vm/vm_unix.c`.
   - 기호(정확한 기대): 외부 텍스트 24 = 원본 이름, 자리 = 원본 오프셋. 외부 미정의(값 0)는 정확히 44(공통 40 + `_copyin`·`_copyout`·`_splsched`·`_splx`)이고, 그 밖에는 외부 미정의 점 이름 다섯(§920.6)만 허용합니다. COMMON(외부)은 정확히 14(공통 13 + `_gc_lock`), 크기는 x86 크기의 8 올림(§920.6; 4→8, 272·192·8 그대로). `_pv_head_table`·`_pv_list_zone`, 자료·ABS·지역 텍스트·지역 미정의는 없어야 하고, 중복도 없어야 합니다. 어긋나면 그 이름을 적고 '무효'(관문)로 둡니다.
   - 절: 판정에 앞서 절 목록을 읽습니다.
     - `__TEXT,__text` 2,368 B 와 `__DATA,__data` 만이면(빈 절 없음) 지지 판정으로 갑니다.
     - `__DATA,__bss` 가 더 있으면 '`__bss` 갈래' 입니다. 이 갈래도 같은 기호·자리·바이트·참조 검사를 다 하고, L1 사유가 `__DATA,__bss: unverified` 하나뿐이면 '텍스트·데이터 지지, `__bss` 미검증' 으로 적고 멈춥니다(§825 방법은 다음 절).
   - 지지: L1 사유 없는 `OBJECT_MATCH`, 배치 `__text` 0xf0089dc8, 함수 열 24 의 이름·차례·범위 = 원본 `save` 경계, 모두 `MATCH`·바이트·참조 차이 0·미검증 0.
   - 지지되지 않으면 `func_report` 로 함수별 차이를 적습니다.
   - `dm` 진단: 출력 전체의 SHA 를 두고, `sun`·`sparc`·`__sparc__`·`i386`·`BALANCE`·`NeXT`·`__ARCHITECTURE__`·`MACH_XP`·`lint`·`MACH_SLOCKS`·`NCPUS`·`MACH_LDEBUG`·`DRIVERKIT` 의 정의 줄을 뽑고, 없는 이름도 적습니다.
   - 지지되면 M5 잔여 장부에서 `vm_unix` 를 OBJECT_MATCH 로 셉니다. 07 글 그대로라 덮어쓰기가 필요 없고(D064 는 원본이 요구하는 소스 차이에만 덮어쓰기를 둠), 기존 출처 기록을 그대로 씁니다. 221 집계는 그대로입니다.
4. **기록** `09_validation/reconstruction/m5-sparc-vmunix-926-20261118.json`(두 번 만들어 바이트째 같음): 입력·도구 해시, 두 run 의 상태·게시 자리·매니페스트·로그 해시, 원본 행, 참조 객체와 stderr 해시, 기호 대조, 판정, `dm` 출력 해시와 뽑은 정의, 잔여 장부.
5. **합성 시험** `test_m5_sparc_vmunix.py`: 명령(221 줄 재현, `-M`·`-dM` 줄 꼴), 기호 관문(필수 미정의·COMMON 빠짐, `pv_*` 있음, 점 이름 밖 미정의, COMMON 크기 틀림, 종류·결합 틀림, 지역 텍스트, 자료 기호, 중복), 절 목록(빈 절, `__bss` 갈래에 닿음과 그 갈래에서도 다른 검사가 걸림), 판정(자리·범위·차례 틀림, 미검증 참조, 지지·bss 만 미검증·지지 안 됨·무효), collect 실패 분류(컴파일 실패만 허용, 기반 실패 거부), `-dM` 뽑기(없는 이름 포함).
6. **독립 검증** `scratch/p926/verify926.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음):
   - 명령 줄을 G1X 줄과 §925 줄에서 스스로 만들고, run 무결성·지문·stderr 를 봅니다.
   - 원본 행(`save` 24, 이름 자리)과 객체의 절·기호(x86·m68k 는 스스로 읽음)를 보고, 기호 기대를 스스로 정합니다.
   - 지지되면 `__text`·`__data` 전부를 재배치를 엄격히 풀어 원본과 맞댑니다. 절 사이 참조도 풀고, `__data` 의 채움과 끝 조각 바이트까지 봅니다. 자료 기준은 원본의 HI22/LO10 짝에서 하나로 추론합니다.
   - 자체 시험(`__text`·`__data` 의 비트 하나, 재배치 하나), 기록·결론, 07·앞 도구 불변, 계획.
   - 앞 검증기: `verify925` 하나를 돌립니다(그 안에서 `verify924` → 앞 25). 돌리기 전에 `scratch/p921`·`p923`·`p924`·`p925` 의 지금 묶음 출력과 `verify925.out` 을 `scratch/p926/p925-sweep/` 에 해시와 함께 얼려 둡니다. 이 절은 앞 도구·07·문서를 바꾸지 않으므로 `verify925` 는 17/17 이고, 새 묶음 출력이 얼린 출력과 검사 줄마다(상태와 검사 줄) 같아야 합니다. 걸린 시간은 기록하지 않고 결과만 둡니다.

### 926.3 하지 않는 것
- 07·SDK 사본·덮어쓰기 트리·`stage_sparc.py`·앞 도구 변경, x86·m68k 컴파일, 링크, 커밋, `mach_process`.
- `__bss` 가 나오면 이 절에서 추론하지 않습니다.

### 926.4 교차검토(codex, 코딩 전) 판정
내 오류(먼저):
1. 기호 관문에서 한쪽 참조에만 있는 이름을 '있어도 없어도 됨' 으로 두었습니다. `_copyin`·`_copyout` 은 여덟 함수가, `_splsched`·`_splx` 는 `fake_u` 가 부르고, `_gc_lock` 은 `DRIVERKIT 1` 로 생기며, `pv_*` 는 m68k 머리에서만 옵니다. 정확한 기대(미정의 44, COMMON 14, `pv_*` 없음)로 바꿨습니다.
2. `__bss` 를 절 목록에서 막아 놓고 '`__bss` 만 미검증' 갈래를 따로 두어, 그 갈래에 닿을 수 없었습니다. 절 목록을 먼저 읽고 갈래를 나누도록 고쳤습니다.
3. 컴파일되지 않은 까닭을 M2 행 227 의 충돌로 적었습니다. 실제 고르기는 `sparc-text-objects.tsv` 의 x86 분류 `split` 을 봅니다(`m3_sparc_wide.py:82–85`, 162 행).
4. 여덟 함수가 들어가는 조건을 `sun` 하나로 적었습니다. `i386` 이 정의되지 않고 `BALANCE` 가 거짓이어야 합니다. 또 그 밖의 조건(`NeXT`·`MACH_XP`·`lint`·`MACH_SLOCKS`)을 적지 않았습니다.
5. `_facts.out` 뒷부분(기호 대조)을 대화 안의 python 으로만 만들었습니다. `_facts2.py` 로 남겼습니다.
6. 실기 스크립트에 컴파일 실패 갈래가 없어, 실패하면 뒤 지문을 받지 못했습니다. 실패 분류를 좁게 정했습니다.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 926.1 의 크기·`save` 24·함수 열·기호 수(42/40, 14/15/13) | 내 python(`_facts1.out`, `_facts2.out`) | ✅ 사실(같은 값) |
| 고르기는 `split` 분류를 봄 | `m3_sparc_wide.py:82–85`, `sparc-text-objects.tsv:162`(`split`) 열람 | ✅ 내 오류 3 |
| 여덟 함수 조건에 `i386`·`BALANCE` 도 필요 | `vm_unix.c:235` 열람 | ✅ 내 오류 4 |
| 다른 조건(`NeXT`·`MACH_XP`·`sun` 552·`lint`)도 객체를 바꿈 | `vm_unix.c` 의 `#if` 목록(grep), 스테이지 `mach_xp.h`(`MACH_XP 0`) | ✅ 반영(뽑을 이름에 더함) |
| `_copyin`·`_copyout` 은 필수 | `vm_unix.c:237–305` 열람 | ✅ 내 오류 1 |
| `_splsched`·`_splx` 는 SPARC 에서도 함수 | SDK `kernserv/sparc/spl.h:27·50`, SPARC `machspl.h` 열람, `vm_unix.c:670·674` | ✅ 사실 |
| `_gc_lock` 은 필수(`DRIVERKIT 1` → `MACH_SLOCKS`) | `kern/lock.h:66·81–96` 열람, 스테이지 `generated/driverkit.h`(`DRIVERKIT 1`) | ✅ 내 오류 1 |
| `pv_*` 는 m68k 머리에만 | grep: m68k `pmap.h:59–60` 만, SPARC 덮어쓰기·스테이지에 없음 | ✅ 내 오류 1 |
| `__bss` 갈래에 닿을 수 없음 | 내 초안 3 항 열람 | ✅ 내 오류 2 |
| `-dM` 은 파일 끝 매크로 상태; 선례 있음 | `s5p2-pre-2/run.cmd:6` 열람(`-E -dM src/probe/empty.c`), `vm_unix.c:649–679` `#undef` 아홉(grep -n) | ✅ 반영(뜻을 적음) |
| collect 는 0 아닌 명령 하나에도 실패, 진단은 따로 run | `kr_run.py:326–329·346–349`(§924 에서 열람) | ✅ 사실; 2 항에 실패 분류 |
| stderr 같음은 예측, 실행 비교와 따로 적을 것 | 설계 | ✅ 반영 |
| COMMON 8 올림·공통 40 은 규칙일 뿐 법칙 아님 | §920.6(보관본) 의 예외 둘 | ✅ 반영(어긋나면 이름을 적고 무효) |
| 덮어쓰기·결정 없이 잔여 장부에 셈 | `DECISIONS.md` D064(원본이 요구하는 차이만 덮어쓰기) | ⚖️ 받아들임(07 글 그대로이므로); 보고에 적음 |
| 독립 검증은 `__data` 와 절 사이 참조를 풀어야 함 | `verify924.py:257–305`(`__text` 만) 열람 | ✅ 반영 |
| 앞 묶음 출력을 얼려 둘 것 | `scratch/p926/p925-sweep` 없음(ls) | ✅ 반영 |
| `_facts.out` 12–17 행을 낸 스크립트가 없음 | `_facts.py` 열람(끝이 m68k 로그) | ✅ 내 오류 5 |
| 걸린 시간을 약속하지 말 것 | 설계 | ✅ 반영 |

### 926.5 실행 전 고침(코딩 중, 2026-11-18)
내 오류(먼저): 진단 run `dm` 을 EXPECT 없이, 출력은 `00.out` 으로 계획했습니다. `kr_run` 은 명령 파일마다 RUN 과 EXPECT 를 하나 이상 요구하므로(`kr_run.py:147–148`), 그대로는 준비 단계에서 거부됩니다.
- 고침: `-E -dM src/src/vm/vm_unix.c -o stage/P926dm__vm_unix.dm` 로 파일에 쓰고, 그 파일을 EXPECT 로 둡니다(`.o` 가 아니라 Mach-O 검사는 없음, 비어 있으면 안 됨).
- collect 실패는 명령 00 의 종료 값과 그 EXPECT 의 빠짐 두 줄뿐일 때만 진단 실패로 적습니다. 판정과 무관한 진단이라는 점은 그대로입니다.

### 926.6 첫 실기 실행의 중단과 재개 준비(2026-11-18–19)
- 2026-11-18 의 첫 `run926.sh` 는 앞 지문 단계에서 `gcds: next: CWD /ndrv failed` 로 멈췄습니다. 컴파일 run 은 준비도 하지 않았습니다.
  - 증거: `08_build/artifacts/m5p926/tools-pre.txt.failed-ndrv`(이름을 바꿔 보존), `scratch/p926/run926.out.run1`.
- 원인은 실기가 아니라 호스트의 gnfsd 였습니다. 호스트 재부팅 뒤 다시 뜬 gnfsd 가, 실기의 옛 핸들 요청 때문에 내보낸 트리 전체(약 580 만 항목)를 제곱 비용으로 훑느라 몇 시간 요청을 받지 못했습니다(CPU 100 %, UDP 2049 대기열이 쌓임).
  - 고치기 계획을 `GrandCrossDevServer/nfsd/PLAN_handle_rebuild_fix.md` 로 따로 썼고(사용자 요청), 2026-11-19 그쪽에서 단계 1·2 가 들어갔습니다.
  - 그쪽 기록(§12–13): 훑기 약 20–25 초, 훑는 중에도 새 핸들에 답함, 실기는 재마운트 없이 되살아남.
- 2026-11-19 확인(읽기만 함): gnfsd 는 대기 상태(대기열 0), 실기 gcdsd 응답, 실기에서 `/ndrv/openstep-kernel-remade` 가 보임, LOCK 없음. 호스트 디스크 남은 공간 3.3 GB.
- 이 절의 명령·도구·시험·기준(`scratch/p926/p925-sweep/`)은 그대로이고, 같은 `run926.sh` 를 처음부터 다시 돌립니다.

### 926.7 진단 run 의 고침(실행 뒤, 비교 전; 2026-11-19)
내 오류(먼저): 926.5 에서 `-E -dM … -o stage/P926dm__vm_unix.dm` 가 파일에 쓴다고 보았습니다. 실기의 NeXT `cc` 는 `-E` 일 때 `-o` 를 따르지 않고 표준 출력으로 냈습니다.
- 사실(run `m5p926-sparc-dm`):
  - 상태는 `00 0` 이고, `stage/_log/00.out` 이 61,935 B(`#define` 1,576 줄), `00.err` 는 0 B 입니다. stage 에 `.dm` 파일은 없습니다.
  - collect 는 'EXPECT … missing' 한 줄로 실패했습니다(종료 값 줄은 없음). 그래서 게시되지 않았고, 스크립트는 뒤 지문 앞에서 멈췄습니다.
  - 실기가 낸 `output.manifest` 의 세 줄(`00.err`·`00.out`·`status`)이 호스트 파일의 SHA·크기와 같습니다(python).
- 뒤 지문은 같은 명령으로 따로 받았습니다(`m5p926/tools-post.txt`). 앞 = 뒤 = `m3p925/tools-post.txt` 입니다.
- 컴파일 run `m5p926-sparc-a00` 은 두 명령 모두 0 이고 게시되었습니다. 판정 부분은 바꾸지 않습니다.
- 고침(진단 부분만; 판정·기호·절 규칙은 그대로):
  - `dm` 의 출력은 `stage/_log/00.out`(게시되지 않은 자리)에서 읽습니다. 실기 `output.manifest` 의 SHA·크기와 맞을 때만 씁니다.
  - `dm` run 의 실패 꼴은 '상태 `00 0` 이고, collect 의 실패가 그 EXPECT 의 빠짐 한 줄뿐' 으로 정하고 적습니다. 그 밖의 무결성 검사(입력·도구·run 줄·상태 색인)는 그대로입니다.
  - 기록에는 이 사실과 실기 `output.manifest` 해시를 둡니다.
  - 명령 파일·run 은 다시 만들지 않습니다.
- codex 검토(고치기 전)에서 받아들인 것:
  - 내 오류(둘째): 실패 분류의 정규식이 `EXPECT stage/…` 을 찾는데, `kr_run` 은 `EXPECT <이름> missing…` 으로 냅니다(`kr_run.py:340–345`; EXPECT 는 stage 안의 상대 이름). 그래서 `a00` 의 컴파일 실패도 잡지 못했을 것이고, 시험도 같은 틀린 꼴을 썼습니다. 이 도구의 정규식을 실제 꼴로 고칩니다.
    같은 잠재 결함이 §924 `m5_sparc_kxxx.py:68` 과 `m5_sparc_kfork.py:56` 에도 있습니다. 실제로 쓰인 적이 없고(scratch 의 run 출력에 컴파일 실패를 넘긴 기록 없음), 앞 도구는 고치지 않는 규칙대로 그대로 두고 여기 적습니다.
  - 게시되지 않은 run 에는 지금 해시 검사가 없습니다(`run_info` 의 `if pub:`). `dm` 에는 stage 파일 집합 = 실기 `output.manifest`, 줄마다 SHA·크기 같음, 중복 없음을 검사합니다.
  - 실기 `output.manifest` 자체는 따로 인증되지 않습니다(보통의 collect 와 같은 한계). 그 SHA(`00d87ce6…`)와 collect 출력 `scratch/p926/collect-dm.out` 의 SHA 를 기록합니다.
  - `nohup.log` 는 stage 밖이라 해시 목록에 없고, 두 run 모두 0 B 입니다(적음).
  - 뒤 지문은 `run926.sh` 와 같은 `gcds` 명령을 손으로 한 번 더 보내 받았습니다(이 절이 그 기록).
  - `-o` 를 따르지 않은 것은 이 호출에서 본 사실로 적습니다.
  - `a00` 의 판정 경로(컴파일 갈래, 기호·절·바이트·참조 관문, `judge`, 전역 검사, 잔여 장부)는 바꾸지 않습니다.

### 926.8 결과(2026-11-19; 07 변경 없음, 실기는 컴파일만)
내 오류(먼저):
1. 미리 정한 기호 기대(미정의 44)를 x86·m68k 객체만으로 세웠습니다. SPARC 원본도 `_memcpy`(`_fake_u`)·`_simple_lock_try`(`_fake_u`·`_gc_control`)를 부르는데, 이 둘을 빠뜨렸습니다(`scratch/p926/_orig_calls.out`). 그래서 이 탐침의 상태가 '무효' 로 찍혔습니다. 규칙은 실행 뒤에 바꾸지 않고, 고친 기대는 다음 절의 계획에 미리 넣습니다.
2. 진단 run 의 `-o` 와 실패 분류 정규식은 926.7 에 적었습니다(코딩 전 오류 여섯은 926.4, 실행 전 고침은 926.5).

- **실기**(`scratch/p926/run926.sh`, 출력 `run926.out`; 첫 실행은 926.6):
  - `m5p926-sparc-a00` 은 `-M`·컴파일 두 명령 모두 0 이고 게시되었습니다.
  - `m5p926-sparc-dm` 은 0 으로 끝났으나 `-dM` 이 표준 출력으로 나가 collect 가 거부했습니다(926.7). 로그는 실기 해시 목록과 같습니다.
  - 지문은 앞 = 뒤 = §925 뒤입니다(뒤 지문은 926.7 대로 따로 받음).
- **판정**(기록 `09_validation/reconstruction/m5-sparc-vmunix-926-20261118.json`, SHA `0a6b29ad…`, 두 번 돌려 바이트째 같음): **무효**(미리 정한 기호 관문), 그리고 그와 별개로 **지지 안 됨**.
  - 절은 `__text` 2,360 B·`__data` 142 B 입니다. 원본은 `__text` 2,368 B 이고, L1 은 배치를 찾지 못했습니다(`__text`·`__data` 미검증).
  - 함수 24 개의 이름·차례는 원본과 같고, **23 개가 `MATCH`** 입니다(`func_report`).
  - 다른 것은 `_procdup` 하나로, 356 B(원본 364 B, −8 B)입니다. 그 뒤 함수는 모두 8 B 앞당겨졌을 뿐입니다.
  - 원본 `_procdup` 은 맨 먼저 `_flush_user_windows_to_stack` 을 부릅니다. 07 글(그리고 새 객체)에는 그 호출이 없습니다. 원본 호출 열의 나머지는 별칭(`_bzero`=`_blkclr`)을 빼면 같은 차례입니다. `call`+지연 슬롯 8 B 가 크기 차이와 맞으나, 이것이 유일한 원인인지는 다음 탐침에서 정합니다(가설).
  - 기호: 미정의는 새 객체 46. 기대 밖으로 `_memcpy`·`_simple_lock_try` 가 더 있고(둘 다 원본도 부름), 빠진 것은 없습니다. COMMON 14 는 기대와 같습니다.
  - stderr 는 x86 과 바이트째 같고(627 행 `kfree` 경고), `-M` 출력은 비어 있지 않고 stderr 0 B 입니다.
  - 전처리(`-dM`, 파일 끝 상태): `sparc`·`__sparc__`·`NeXT` 1, `__ARCHITECTURE__ "sparc"`, `MACH_XP 0`, `NCPUS 1`, `DRIVERKIT 1`. `sun`·`i386`·`BALANCE`·`lint`·`MACH_LDEBUG` 는 정의되지 않습니다. 그래서 여덟 함수가 예측대로 들어갔습니다.
  - M5 잔여 장부: `vm_unix` 는 아직 받아들이지 않았습니다(OBJECT_MATCH 1·CBI 2·미컴파일 1·이 탐침 1). 221 집계는 그대로입니다.
- **도구**: `10_tools/reconstruction/m5_sparc_vmunix.py` 와 `test_m5_sparc_vmunix.py`(6 시험 통과, 926.7 의 검사 포함)를 두었습니다. 앞 도구는 고치지 않았습니다(§925 기록의 도구 SHA 와 같음). 그래서 회귀는 돌리지 않았습니다.
- **독립 검증** `scratch/p926/verify926.py`(출력 `verify926.out`) **ALL OK 12 / 12**(첫 실행, 출력 SHA `db850a20…`):
  - 07·스테이지 불변, 명령 줄을 §815 `vm_object.c` 줄의 깃발에서 스스로 만듦, 두 run 의 무결성(게시되지 않은 `dm` 은 실기 해시 목록과 대조), 지문.
  - 원본 행(`save` 24)과 원본의 부름 대상을 스스로 풀었고, 객체에서 `_procdup` 만 −8 B 이며 나머지 23 함수가 재배치 칸 밖에서 원본과 낱말째 같음을 보았습니다.
  - `-dM` 정의를 스스로 뽑았고, 기록·자체 시험·도구·계획을 확인했습니다.
  - 앞 검증기: `verify925` 를 돌려 17/17 이고, 검사 상태가 얼려 둔 §926 이전 출력과 같습니다. 얼려 둔 사본 98 개는 그 목록(`MANIFEST.json`)과 같습니다. 그 아래 앞 검증기 출력 97 개도 검사 상태와 마지막 줄이 얼려 둔 사본과 같습니다.
- **한계**: SPARC 컴파일만 했습니다. `_procdup` 차이의 원인은 가설입니다. 기호 관문은 x86·m68k 바탕이라 SPARC 에만 있는 부름을 빠뜨릴 수 있습니다(이번에 그렇게 됨).
- **다음**: §927 에서 `_procdup` 의 SPARC 꼴을 탐침합니다. 07 의 `procdup` 맨 앞에 `#if sparc` 팔로 `flush_user_windows_to_stack()` 를 두는 꼴입니다(원본 바이트에서 작성, D024). 기호 기대에는 원본이 부르는 `_memcpy`·`_simple_lock_try` 와 `_flush_user_windows_to_stack` 을 미리 넣습니다.

## 927. M5-SPARC-109 — `vm_unix` 의 `_procdup` SPARC 꼴 탐침: `#if sparc` 팔로 `flush_user_windows_to_stack()`(코딩 전 계획, 2026-11-20; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만)

### 927.1 사실(python; `scratch/p927/_facts.out`, `_facts1.out`, `_facts2.out`, `_scan.out`, `_callers.out`)
- **§926 결과**: 07 글 그대로의 `vm_unix` 객체(run `m5p926-sparc-a00`, 객체 SHA `28a82851…`)는 함수 24 개 가운데 23 이 `MATCH` 이고 `_procdup` 만 356 B(원본 364 B)였습니다. 판정은 미리 정한 기호 관문 탓에 '무효' 이고, 그와 별개로 '지지 안 됨' 입니다.
- **`_procdup` 대조**(`_facts1.py`):
  - 원본 `_procdup` 은 0xf008a080 에서 시작하고(행 안 오프셋 696), 91 낱말입니다. 새 객체는 89 낱말입니다.
  - 원본 둘째 낱말 `0x40006eed` 는 `call 0xf00a5c38`(`_flush_user_windows_to_stack`)이고, 셋째 낱말 `0x01000000` 은 `nop` 입니다.
  - 원본에서 이 두 낱말을 뺀 89 낱말은 새 객체와 같습니다. 재배치 없는 낱말은 낱말째 같고, 재배치 20 낱말은 고정 비트(WDISP30 위 2 비트, HI22 위 10 비트, LO10 위 22 비트)가 같습니다. 분기 변위는 상대값이라 두 낱말이 앞에 들어가도 그대로입니다.
  - 원본 호출 열(§926 `_orig_calls.out`)은 맨 앞 `_flush_user_windows_to_stack` 을 빼면 새 객체 열과 같고, 다른 것은 별칭(`_bzero`=`_blkclr`, 같은 주소 0xf0094e58)뿐입니다.
- **`__data`**(`_facts2.py`): 새 객체 `__data` 142 B(재배치 0)는 원본 0xf0111df8 부터의 142 B 와 바이트째 같습니다(차이 0). 0xf0111df8 은 원본 `_procdup` 이 첫 문자열에 쓰는 주소이고, 객체의 첫 문자열은 `__data` 시작(0x938 = 텍스트 끝)에 있습니다. 두 쪽 모두 둘째 문자열과의 간격은 0x30 입니다.
- **글의 근거**(`_scan.py`, 바이트 검색, 파일 11,850 개): `01_resources`·`07_kernel`·SDK 사본 `08_build/artifacts/m0p792/sdk-sparc`·`06_reconstruction`·`12_archive` 에서 `flush_user_windows` 는 06 의 함수 표 넷(`sparc-functions*.tsv`, 원본 기호 목록에서 온 것)에만 있습니다. 참조 소스·SDK 머리 어디에도 선언·호출이 없습니다. 읽지 못한 넷은 끊긴 링크 셋과 링크 고리 하나입니다(`_scan.out` 의 `ERR`).
  - 그래서 호출 줄은 원본 바이트에서 작성합니다(D024). 이름은 원본 기호표의 `_flush_user_windows_to_stack` 입니다.
- **원본에서 이 함수를 부르는 곳**(`_callers.py`, `__text` 의 모든 `call`): 일곱입니다. `_procdup`(+4), `_fp_is_disabled`(+132), `_pcb_synch`(+24), `_do_unaligned`(+352), `_simulate_unimp`(+32), `_fix_addr`(+72), `_sendsig`(+28). `_procdup` 밖은 모두 기계 의존부(M4)이고, 그 SPARC 글은 07 에 없습니다(i386 에는 `sendsig`·`pcb_synch` 가 있음: `07_kernel/src/machdep/i386/unix_signal.c:37`, `pcb.c:1258`). 이 목록은 직접 `call` 만 셉니다(간접 부름은 세지 않음).
- **07 `vm_unix.c`**: 724 줄, SHA `69ee5717…`. `procdup` 은 312 행이고, 선언은 315–318 행(318 행 `boolean_t inherit = TRUE;`), 319 행이 빈 줄, 320 행부터 문장입니다. 파일에 `sparc` 글자는 없습니다.
- **경고**: SPARC 컴파일 줄의 깃발에 `-W` 가 없습니다(`m5p926-sparc-a00/run.cmd`). 그래서 선언 없이 불러도 경고가 늘지 않을 것으로 봅니다(예측; stderr 로 확인). 다만 세 줄을 넣으면 기존 `kfree` 경고의 줄이 627 → 630 으로 옮겨집니다(`_codex_chk.py`, `strip_arms` 줄 대응).
- **다른 파일 영향**: 바탕 스테이지에서 `vm_unix.c` 를 글로 들이는 `.c`·`.h`·`.s` 는 없습니다(`_facts2.py`). 그래서 이 탐침은 `vm_unix` 객체 하나만 바꿉니다.
- **앞 검증기 기준**: `verify926` 의 출력 하나와 그 sweep 출력 98 개, 모두 99 개를 `scratch/p927/p926-sweep/` 에 얼렸습니다(`MANIFEST.json` 은 따로, SHA `44e70170…`).
- **지문 기준**: `08_build/artifacts/m5p926/tools-post.txt`(SHA `999e6571…`; §926 앞·뒤와 §925 뒤가 같은 SHA).

### 927.2 방법(새 도구 `10_tools/reconstruction/m5_sparc_procdup.py`; §926 도구를 들여 쓰되 고치지 않음)
1. **탐침 스테이지** `08_build/runs/tools/m5p927-p01-stage`: `m3p925-stage` 를 복사하고 `src/vm/vm_unix.c` 하나만 바꿉니다.
   - 318 행 뒤(선언 끝, 빈 줄 앞)에 세 줄을 넣습니다.
     ```
     #if	sparc	/* plan 927 (SPARC): the SPARC original _procdup calls _flush_user_windows_to_stack first (0xf008a084); authored from the bytes (D024) */
     	flush_user_windows_to_stack();
     #endif	/* plan 927 (SPARC) */
     ```
   - 도구가 단정합니다: 07 SHA·줄 수, 앵커(312 행, 318 행, 319 행 빈 줄), `strip_arms` 로 팔을 걷으면 07 글과 바이트째 같음, 스테이지에서 바뀐 파일은 이것 하나, 스테이지 매니페스트(`.manifest.json`).
   - 선언은 넣지 않습니다(바이트가 요구하지 않음; 반환값을 쓰지 않으므로 암묵 선언과 같은 부름).
2. **명령** `m5p927-sparc-p01`: §926 `a00` 과 같은 `-M` 줄과 컴파일 줄이고, 출력 이름만 `P927p01__L2_160__vm_unix.o` 입니다. 도구는 §926 `commands()` 의 줄에서 출력 이름만 바꾼 것과 같음을 단정합니다. EXPECT 하나.
3. **실기** `scratch/p927/run927.sh`(§926 꼴; 바탕은 탐침 스테이지): LOCK 확인, 지문 앞 = `08_build/artifacts/m5p926/tools-post.txt`(SHA `999e6571…`), run `p01`, 지문 뒤 = 앞. collect 출력은 `scratch/p927/collect-p01.out` 에 둡니다. collect 실패는 컴파일 줄(색인 01)의 종료 값과 빠진 EXPECT 뿐일 때만 계속합니다(컴파일 실패로 적음).
4. **판정**(`compare`):
   - 전역: 07·이미지 SHA, 바탕 스테이지 매니페스트·파일 = 07, 탐침 스테이지 = 바탕 + 바뀐 파일 하나(그 SHA), 참조 객체·stderr SHA, 지문.
   - run 무결성: §926 `run_info` 와 같은 검사를 새 도구 안에 run 이름·준비 원본(= 탐침 스테이지)을 명시해 둡니다(§926 의 것은 모듈의 `RID`·`BASE` 에 묶여 있어 그대로 쓸 수 없음). 바탕 검사는 §926 `base_check()` 를 그대로 씁니다.
   - 컴파일 실패 갈래: 게시되지 않은 스테이지 파일을 실기 `output.manifest` 와 맞대고(§926 `manifest_ok`), 저장한 collect 출력이 컴파일 줄 실패 꼴인지 봅니다.
   - 기호(정확한 기대, 실행 전에 고정): 외부 텍스트 24 = 원본 이름·오프셋. 외부 미정의의 필수 이름은 47 입니다: §926 기대 44 + `_memcpy`·`_simple_lock_try`(원본 `_fake_u`·`_gc_control` 이 부름, §926.8) + `_flush_user_windows_to_stack`(`_facts3.out`). 그 밖에는 점 이름 다섯만 허용합니다(그래서 총수는 47 보다 클 수 있음). COMMON 은 §926 기대 14 그대로입니다. `pv_*`·자료 기호·지역 텍스트·중복 없음.
   - 절·지지·`__bss` 갈래·`func_report`: §926 `section_kind`·`judge` 를 그대로 씁니다(지지 = 사유 없는 `OBJECT_MATCH`, `__text` 0xf0089dc8, 함수 24 의 이름·범위 = 원본 `save` 경계, 모두 `MATCH`).
   - 그 위에 이 절의 관문을 더합니다: `__DATA,__data` 는 142 B 이고 배치는 0xf0111df8 이어야 합니다(`judge` 는 크기와 배치 값을 묻지 않음). 어긋나면 지지로 적지 않습니다.
   - 진단 기대(판정과 따로): 컴파일 stderr = x86 `319.err` 의 줄 번호를 `strip_arms` 줄 대응으로 옮긴 것(627 → 630)과 바이트째 같음, `-M` stderr 0 B.
   - 대조: §926 객체와 새 객체의 `__text` 차이가 `_procdup` 의 두 낱말 삽입뿐인지도 적습니다. 재배치 낱말은 자리가 옮겨지면 값이 바뀌므로(예: 724 의 외부 `call` `0x7fffff4b` → 732 에서 `0x7fffff49`, `__data` 를 가리키는 LO10 `0x90122138` → `…140` 예상), 고정 비트와 풀어 낸 대상(기호·절·덧셈값, PAIR 포함)으로 맞댑니다.
   - 잔여 장부: 지지되어도 `vm_unix` 는 '탐침 지지' 로만 적고 받아들이지 않습니다(§926 도구의 `supported` → `OBJECT_MATCH` 식은 쓰지 않음). 받아들임(SPARC 덮어쓰기)은 사용자 결정 뒤 다음 절입니다.
5. **기록** `09_validation/reconstruction/m5-sparc-procdup-927-20261120.json`(두 번 만들어 바이트째 같음).
6. **합성 시험** `test_m5_sparc_procdup.py`: 스테이지 글(앵커 틀림·두 번 넣음·팔 밖 표시 줄은 실패, 걷으면 07), 명령(출력 이름만 다름), 기호 관문(47 가운데 하나 빠짐, `_flush_user_windows_to_stack` 없음, 점 이름 밖 미정의, COMMON 틀림), `__data` 크기·배치 관문, stderr 줄 옮김, collect 실패 꼴.
7. **독립 검증** `scratch/p927/verify927.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음):
   - 07·스테이지(바뀐 파일 하나, 팔을 걷으면 07)·명령 줄(스스로 만듦)·run 무결성·지문.
   - 지지되면 `__text` 2,368 B 와 `__data` 142 B 전부를 재배치를 풀어 원본(0xf0089dc8, 0xf0111df8)과 맞댑니다. 재배치 낱말은 가리지 않고, 외부 기호는 원본 기호표의 주소로, 절 안 대상은 배치 주소로 값을 셈해 원본 낱말과 같아야 합니다(§926 검증기는 재배치 칸을 가렸음).
   - 자체 시험: 재배치 없는 낱말의 비트 하나, 그리고 재배치 대상 하나를 바꾸면(예: 외부 기호 주소 +4, LO10 덧셈값 +4) 잡히는지.
   - 기록·자체 시험·도구 불변(§926 기록의 도구 SHA)·계획.
   - 앞 검증기: `verify926` 을 돌려 12/12 와 검사 상태가 얼린 출력과 같음, 그 sweep 출력 98 개가 얼린 사본과 검사 상태·마지막 줄이 같음.

### 927.3 하지 않는 것
- 07 본 트리와 덮어쓰기를 바꾸지 않습니다(탐침 스테이지만). 지지되어도 받아들이는 것은 사용자 결정(D 번호) 뒤입니다.
- 앞 도구를 고치지 않습니다. 둘째 꼴(선언을 둔 꼴 등)은 바이트가 가르지 못하므로 만들지 않습니다.
- `mach_process`·M4 는 이 절에서 하지 않습니다.
- 다음 받아들임 절에서 `vm_unix.c` SPARC 덮어쓰기를 두면 `verify926` 의 '`vm_unix.c` 덮어쓰기 없음' 검사는 실패합니다(`scratch/p926/verify926.py:104–108`). 그 절은 이 실패를 미리 이름 붙인 허용으로 적고, 얼린 검증기는 고치지 않습니다(§925 의 연쇄 허용 꼴).

### 927.4 교차검토(codex, 코딩 전) 판정
codex(gpt-6.1-sol, 읽기 전용)의 지적 12 건을 하나씩 열거나 다시 셈해 판정했습니다(`scratch/p927/_codex_chk.py`·`.out`, `_facts3.out`). 내 초안의 오류부터 적습니다.

내 오류:
1. 초안은 stderr 를 x86 과 "바이트째 같음" 으로 예측했습니다. 세 줄을 넣으면 `kfree` 경고가 630 행이 되므로 틀렸습니다.
2. 초안은 §926/§927 객체 대조를 "앞 696 B 같음, 뒤 8 B 밀림" 으로만 적었습니다. 재배치 낱말은 자리에 따라 값이 바뀌므로, 날 바이트로 맞대면 맞는 결과도 틀리게 나옵니다.
3. 초안은 `judge` 를 그대로 쓰면 된다고 보았습니다. 그러나 `judge` 는 `__data` 크기와 배치 값을 묻지 않습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | §926 `run_info` 는 `RID`·`BASE` 에 묶여 그대로 못 씀 | `m5_sparc_vmunix.py:236–250` 열람: `DONE_id` 는 `RID % i`, `prepare_src == BASE`, `cmd_file` 은 `RID` | ✅ 채택: 새 도구에 run 이름·준비 원본을 명시한 같은 검사 |
| 2 | stderr 의 `kfree` 줄이 627 → 630 | `_codex_chk.py`: 팔을 넣은 글에서 07 627 행이 630 행, `strip_arms` 줄 대응 630; `319.err:2` 열람 | ✅ 채택(내 오류 1) |
| 3 | 재배치 낱말은 자리가 옮겨지면 값이 바뀜 | `_codex_chk.py`: 724 의 `0x7fffff4b`(WDISP30, −724 B), 732 예상 `0x7fffff49`; LO10 `0x90122138`(748) | ✅ 채택(내 오류 2). 바뀐 값은 예측이며 실행 뒤 확인 |
| 4 | 두 낱말·89 낱말·마스크 사실이 맞음 | `_facts1.out` 를 다시 봄(재배치 20, 나머지 69 같음) | ✅ 사실 확인(행동 변화 없음) |
| 5 | `__data` 142 B·문자열 간격·호출 열이 맞음 | `_facts2.out`, §926 `_orig_calls.out` 를 다시 봄 | ✅ 사실 확인 |
| 6 | 팔 글을 `strip_arms` 가 07 로 돌려줌, 727 줄, C89 에 맞음 | `_codex_chk.py`: strip == 07 `True`, 727 줄; 07 315–318 행이 선언, 320 행부터 문장 | ✅ 사실 확인 |
| 7 | 직접 `call` 만 셈; i386 에는 `sendsig`·`pcb_synch` 글이 있음 | `unix_signal.c:37` `sendsig(p, sig, mask)`, `pcb.c:1258` `pcb_synch(` 열람 | ⚖️ 부분채택: 문구를 "SPARC 글은 07 에 없음, 직접 `call` 만" 으로 고침 |
| 8 | 47 은 필수 이름이고, 점 이름이 더 있으면 총수는 다름 | `_facts3.out`: §926 객체 미정의 46 = 기대 44 + `_memcpy`·`_simple_lock_try`, COMMON 14 같음, 다른 종류 없음 | ⚖️ 부분채택: 문구만 고침(초안도 점 이름을 허용했음) |
| 9 | `judge` 는 `__data` 크기·배치를 묻지 않음; §926 검증기는 재배치 칸을 가림 | `m5_sparc_vmunix.py:95–128`(`is not None` 만), `test_m5_sparc_vmunix.py:33`(배치 `0xf0112000` 로 지지), `verify926.py:199–211` 의 `mask` 열람 | ✅ 채택(내 오류 3): `__data` 142 B·0xf0111df8 관문, 검증기는 재배치 값을 셈하고 재배치 쪽 음성 시험을 둠 |
| 10 | 컴파일 실패 갈래에서 스테이지 매니페스트를 보지 않음 | `m5_sparc_vmunix.py:255–265`·`295–299` 열람. 다만 `kr_run.py:330–349` 의 collect 는 실패 전에 스테이지와 매니페스트를 맞대어 어긋나면 줄을 더하고, `collect_fail_ok` 는 그런 줄이 있으면 거부함 | ⚖️ 부분채택: 간접으로는 이미 막혀 있으나, 기록에서 직접 보이도록 `manifest_ok` 와 저장한 collect 출력 검사를 더함 |
| 11 | 얼린 기준 99 개 + `MANIFEST.json`; 지문 경로와 SHA 를 고정 | `sha256sum`: `m5p926/tools-pre.txt`·`tools-post.txt`·`m3p925/tools-post.txt` 모두 `999e6571…`; 목록 99 개 가운데 sweep 98, 목록 SHA `44e70170…` | ✅ 채택: 지문 경로·SHA 를 적고, 셈 문구를 고침 |
| 12 | 다음 덮어쓰기는 `verify926` 의 "덮어쓰기 없음" 검사를 깸; §926 장부 식을 쓰지 말 것 | `verify926.py:104–108`(`v183.34/{common,sparc,m68k}/src/vm/vm_unix.c` 없음 검사), `m5_sparc_vmunix.py:354–357` 열람 | ✅ 채택: 927.3 에 적고, 장부는 '탐침 지지' 로만 |

### 927.5 결과(2026-11-20; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만)
내 오류(먼저): 코딩 전 초안의 오류 셋(stderr 줄 옮김, 재배치 낱말의 날 대조, `judge` 가 `__data` 크기·배치를 묻지 않음)은 927.4 에 적고 고친 뒤 코딩했습니다. 코딩·실행 중 새 오류는 없었습니다. 독립 검증에서도 새 오류는 나오지 않았습니다.
- **도구**: `10_tools/reconstruction/m5_sparc_procdup.py` 와 `test_m5_sparc_procdup.py`(7 시험 통과, `scratch/p927/test_procdup.out`)를 두었습니다. §926 도구는 가져다 쓰기만 하고 고치지 않았습니다(§926 기록의 도구 SHA 와 같음). 그래서 회귀는 돌리지 않았습니다.
- **탐침 스테이지** `08_build/runs/tools/m5p927-p01-stage`(+ `.manifest.json`): `m3p925-stage` 에서 `src/vm/vm_unix.c` 하나만 다릅니다. 318 행 뒤에 927.2 의 세 줄이 들어갔고(727 줄), 팔을 걷으면 07 과 바이트째 같습니다.
- **실기**(`scratch/p927/run927.sh`, 출력 `run927.out`): `m5p927-sparc-p01` 은 `-M`·컴파일 두 명령 모두 0 이고 게시되었습니다. 지문은 앞 = 뒤 = §926 뒤(`999e6571…`)입니다.
- **판정**(기록 `09_validation/reconstruction/m5-sparc-procdup-927-20261120.json`, SHA `7eb704fd…`, 두 번 돌려 바이트째 같음): **지지**.
  - L1 은 사유 없는 `OBJECT_MATCH` 이고, 배치는 `__text` 0xf0089dc8·`__data` 0xf0111df8 입니다.
  - 절은 `__text` 2,368 B·`__data` 142 B 로 원본 크기와 같습니다. 함수 24 개는 이름·차례·범위가 원본 `save` 경계와 같고, 모두 `MATCH` 입니다(바이트·참조 차이 0, 미검증 0).
  - 기호 관문 통과: 필수 미정의 47 이 모두 있고, 그 밖의 미정의는 없습니다. COMMON 14 는 기대와 같고, 다른 종류의 기호는 없습니다.
  - `__data` 관문(142 B, 0xf0111df8) 통과.
  - §926 객체와의 대조(재배치 정규화): 차이는 `_procdup` 의 `save` 뒤 두 낱말(`call _flush_user_windows_to_stack`·`nop`) 삽입뿐입니다. 나머지 낱말과 재배치 대상은 삽입만큼 옮긴 것과 같고, `__data` 는 바이트째 같습니다.
  - stderr 는 x86 `319.err` 의 627 행을 630 행으로 옮긴 것과 바이트째 같습니다. 선언 없는 부름으로 늘어난 경고는 없습니다. `-M` stderr 는 0 B 입니다.
  - M5 잔여 장부: `vm_unix` 는 '탐침 지지, 받아들이지 않음' 입니다(OBJECT_MATCH 1·CBI 2·미컴파일 1·탐침 지지 1). 221 집계는 그대로입니다.
- **독립 검증** `scratch/p927/verify927.py`(출력 `verify927.out`) **ALL OK 14 / 14**(출력 SHA `678f9f8b…`):
  - 07·두 스테이지(바뀐 파일 하나, 팔 세 줄, 걷으면 07)를 보았습니다. 명령 줄은 §815 `vm_object.c` 줄의 깃발에서 스스로 만들었고, run 무결성·지문·stderr 줄 옮김을 확인했습니다.
  - 객체의 절·기호를 스스로 읽었습니다. 필수 미정의 47 은 x86·m68k 에서 스스로 셈했습니다.
  - **재배치를 가리지 않고 모두 풀었습니다.** 외부 기호는 원본 기호표의 주소로, 지역 참조는 배치로 셈해 `__text` 592 낱말 전부가 원본 낱말과 같습니다. `__data` 142 B 는 원본 0xf0111df8 과 같습니다.
  - `_procdup` +4 는 링크 뒤 `0x40006eed`(대상 0xf00a5c38)이고, 그다음이 `nop` 입니다.
  - 자체 시험: 재배치 없는 낱말의 비트 하나, 외부 부름 대상 +4, 지역 LO10 덧셈값 +4 가 모두 잡혔습니다.
  - 기록·도구·시험 출력·계획도 확인했습니다.
  - 앞 검증기: `verify926` 이 ALL OK 12 / 12 이고 검사 상태가 얼려 둔 §927 전 출력과 같습니다. 얼린 사본 99 개가 매니페스트와 맞고, 다시 돌린 앞 검증기 출력 98 개가 얼린 사본과 검사 상태·마지막 줄이 같습니다.
- **한계**: SPARC 컴파일만 했습니다(링크·부팅 없음). 호출 줄의 글(선언 여부, `#if sparc` 꼴)은 바이트가 정하지 못하며, 원본 바이트에서 작성한 것입니다(D024). 아직 07 에 반영하지 않았습니다.
- **사용자 결정 D235**(2026-11-20): "p01, SPARC 덮어쓰기 (Recommended)" — `07_kernel/v183.34/sparc/src/vm/vm_unix.c`(= 07 + p01 팔).
- **다음**: 받아들임 §928 에서 다음을 합니다.
  - `stage_sparc.py` 의 `SPARC_C` 등록과 스테이지 관문을 둡니다.
  - 출처(PROVENANCE·MODIFICATIONS)를 적습니다.
  - 전체 재컴파일로 다른 객체가 그대로인지 확인합니다.
  - `verify926` 의 '덮어쓰기 없음' 검사 실패는 이름 붙인 허용으로 적습니다(927.3).
  - 그 뒤 `mach_process`, 그다음 M4 입니다.

## 928. M5-SPARC-110 — D235 반영: `vm_unix.c` SPARC 덮어쓰기(§927 `p01`), 225 객체 전체 재컴파일(코딩 전 계획, 2026-11-20; 실기는 컴파일만, 07 본 트리 불변)

### 928.1 사실(python; `scratch/p928/_facts.out`, `_vsurvey.out`, `_pred.out`, `_sweep_pred.out`)
- **D235**: `p01` 꼴을 SPARC 덮어쓰기 `07_kernel/v183.34/sparc/src/vm/vm_unix.c` 에 둡니다. 07 본 파일·x86·m68k 는 그대로입니다.
- **덮어쓰기 글**: §927 탐침 파일(`m5p927-p01-stage/src/vm/vm_unix.c`, 727 줄, SHA `d8af9f6e…`)에서 표지 `plan 927 (SPARC)` 둘(319·321 행)을 `plan 928 (SPARC)` 로 바꾼 글입니다. 727 줄, SHA `405daeae…` 이고, 07(724 줄, `69ee5717…`)과의 차이는 +3/−0 입니다. 번호를 927 로 되돌리면 탐침 파일과 같습니다. 바뀐 것은 주석 안 글자뿐이고 줄 수·줄 자리는 그대로입니다.
- **고지**: 07 `vm_unix.c` 에는 CMU 고지(`Carnegie` 30 번)가 있고, `Apple`·Darwin 표지는 없습니다. 팔 세 줄은 작성 줄(D024)이고, 참조 글이 없습니다(§927.1).
- **지금 상태**: SPARC 덮어쓰기 파일 54, `SPARC_C` 35(마지막 923), `OVLFROM` 3(마지막 925). 스테이지 `m3p925-stage`(매니페스트 `10d7eee0…`, 파일 891, `replaced` 60·`added` 9, 사전 검사 3), 관문 57(`m3p925/gates/gates.json`). 덮어쓰기 `vm_unix.c` 와 차이 파일 `sparc-vm_unix.diff` 는 아직 없습니다.
- **§925 전체 run** `m3p925-cc`: RUN 446(컴파일 224, `-M` 222), EXPECT 224, 게시 객체 224. 이 224 가 223 단위 + `kern_xxx` 의 가장 새 반영 객체입니다(§925 결과). `vm_unix` 줄은 없습니다.
- **§927 탐침 객체** `m5p927-sparc-p01/out/P927p01__L2_160__vm_unix.o`: 사유 없는 OBJECT_MATCH(기록 `m5-sparc-procdup-927-20261120.json`, `7eb704fd…`).
- **기록 꼴의 선례**: §921 `kalloc`(07 + 팔 3 줄, PROVENANCE 종류는 07 행과 같음, MODIFICATIONS 끝 한 행, README 46 행 끝 한 문장), §925(전체 재컴파일 비교).
- **얼린 기준** `scratch/p928/p927-sweep/`(§927.5 기록 뒤, 2026-11-20): `verify927.out`(ALL OK 14 / 14) + `scratch/p927/sweep-after/` 99 개 = 100 파일, `MANIFEST.json` SHA `6fd384ab…`. 예측은 이 기준에서 `_sweep_pred.py` 가 만든 `sweep_pred.json`(`0e73b4ca…`)입니다: 그대로 93, 811 꼴 4, 뒤집힘 3.
- **앞 검증기**(술어를 읽어 예측; `_vsurvey.out`, `_v811refs.out`, `_pred.out`; 지금 상태는 얼린 기준에서 확인):
  - `verify811`: 덮어쓰기 파일마다 PROVENANCE·MODIFICATIONS 행 하나와 SHA 를 요구하고, Darwin 표지가 없는 파일에는 "project text only"(`Apple`·`Carnegie` 없음)를 요구합니다(`verify811.py:13–21`·`:54–55`). 끝 줄의 수는 검사 수입니다(`:109`). 새 파일은 CMU 고지가 있으므로 검사 하나(BAD)가 늘어 `SOME BAD 80` → `SOME BAD 81`, BAD 28 → 29 로 예측합니다(§921 `kalloc` 과 같은 꼴). 이 출력은 사슬 안에서 네 번 다시 만들어집니다(`verify921`·`923`·`924`·`925` 의 sweep; `verify926.py:285–292` 가 살아 있는 파일을 읽음). 넷 모두 같은 꼴로 바뀝니다. 더해지는 줄은 `BAD 07_kernel/v183.34/sparc/src/vm/vm_unix.c: project text only` 이고, 그 줄을 빼면 상태 열은 그대로입니다. `verify811.py:26` 의 'lines added' 숫자는 글만 바뀝니다.
  - `verify925`: 도구 검사(`:375–379`; `:379` 의 기록 도구에 `stage_sparc.py`)와 앞 검증기 검사(`:453–458`; `:436–440` 의 811 특례가 `SOME BAD 80`·BAD 28 을 못 박음)가 거짓이 되어 17/17 → 15/17 로 예측합니다. README 검사(`:344–350`)는 46 행이 보존본 46 행으로 **시작함**(`startswith`)과 그 뒤 글을 묻고 줄 수 61(분할)을 묻으므로, 46 행 끝에 문장을 더해도 참으로 남습니다. MODIFICATIONS·DECISIONS 부분도 '보존본 접두 + 그 뒤 첫 행' 꼴이라 그대로입니다.
  - `verify926`: '덮어쓰기 없음'(`:104–108`), 도구(`:259–262`, §925 기록 도구의 `stage_sparc.py`), 앞 검증기(`verify925` 상태가 얼린 것과 다름)가 거짓이 되어 12/12 → 9/12 로 예측합니다.
  - `verify927`: '덮어쓰기 없음'(`verify927.py:106–110`)과 앞 검증기(`verify926` 이 바뀜)가 거짓이 되어 14/14 → 12/14 로 예측합니다. 도구 검사(`verify927.py:304–308`)는 §926·§927 기록 도구에 `stage_sparc.py` 가 없어 그대로입니다.
  - `verify924`: 도구 검사(`:404–406`)와 앞 검증기 검사(`:419–420`)는 §925 뒤로 이미 거짓이라, 상태 열은 그대로로 예측합니다(`FAILURES 11 / 15`). 그 밖의 검증기(893–923)는 문서 검사가 '보존본 접두 + 그 뒤 첫 행' 꼴이거나 이미 거짓이고, `git status 07_kernel/src` 는 그대로라 상태 열이 그대로로 예측합니다. 다만 `verify811` 을 숫자로 맞대는 `verify921`(`:407`·`:419`)·`verify923`(`:459`·`:472`)은 이미 거짓입니다(얼린 기준에서 확인). 지금 OK 인 README 검사(901·904·906·908·910·915 와 899)는 "60 줄, 바뀐 줄은 그 diff 이름을 지닌 한 줄" 꼴이라(예 `verify901.py:517–521`), 46 행만 고치고 줄 수를 지키면 그대로입니다. `verify923` 의 도구 검사(`:454–457`)는 `stage_sparc.py` 가 §921 기록과 **다름**을 묻으므로 그대로입니다. `verify925` 의 무리 검사는 run 을 `815 <= n <= 923` 으로 고르므로(`:187`) `m3p928-cc` 의 영향을 받지 않습니다. 앞 검증기 가운데 덮어쓰기 디렉터리를 훑는 것은 `verify811`(`:14`) 하나이고, 나머지 `walk` 는 저마다의 스테이지만 훑습니다. 앞 도구 가운데 `stage_sparc` 를 들이는 것은 `m5_sparc_kxxx.py:600` 하나이고 `rb_build`·`rb_number_back` 만 부릅니다(고치지 않음).
- **회귀의 시간 의존 기록**: §925 반영 비교(`m5_sparc_kxxx.py adopt-compare`)는 PROVENANCE·MODIFICATIONS·README·DECISIONS 의 해시를 입력에 적고(`:716–719` 의 `files`), `readme_ok` 는 46 행이 `reboot.h` 문장으로 **끝나야**(`endswith`) 참입니다(`:708`). `readme_ok` 는 `ACCEPT_KEYS`(`:563–564`)에 있으므로 `expected` 도 거짓이 됩니다. DECISIONS 는 §927.5 에서 D235 를 이미 붙였으므로 그때부터 다릅니다. 그래서 이 일은 기록과 그 네 입력 해시·`readme_ok`·`expected` 만 다를 것으로 예측합니다. §921·§923 반영 비교는 §925 의 문서 변경 뒤에도 기록과 같았고(`scratch/p925/regress.out`), §926·§927 비교는 고정된 입력(07 본 파일·스테이지·run)만 적습니다(`m5_sparc_vmunix.py:360–362`, `m5_sparc_procdup.py:332–334`).

### 928.2 방법(§921 꼴의 덮어쓰기 + §925 꼴의 전체 재컴파일; 반영 비교는 새 도구)
1. **07 기록**(D235 범위; PROVENANCE·MODIFICATIONS·README·DECISIONS 는 고치기 전에 `scratch/p928/*.before928` 로 보존):
   - 새 파일 `07_kernel/v183.34/sparc/src/vm/vm_unix.c` = `vu_build(07 본 글, 928)`. 차이 `06_reconstruction/evidence/sparc-vm_unix.diff`(07 → 덮어쓰기, difflib, +3/−0).
   - PROVENANCE 끝 한 행(일곱 칸):
     - 종류 `nextmach`(07 행과 같음).
     - 판: NeXTMach URL·커밋, 'through 07_kernel/src/vm/vm_unix.c (SHA-256 …)'.
     - 원 경로 `mk-108.1/vm/vm_unix.c`.
     - 고지 칸: 07 행 글 + 'the SPARC arm (plan 928) is authored (D024)'.
     - 바뀜 칸은 '2026-11-20 plan 928 (D235): …' 로 시작합니다. 팔의 자리, 원본 근거 0xf008a084, 참조 글 없음, §927 `p01`, 차이 파일을 적고, 'file SHA-256 …' 으로 끝납니다.
     - 증거 칸: 계획 927·928, §927 기록, 반영 기록.
   - MODIFICATIONS 끝 한 행, `v183.34/README.md` 46 행 끝 한 문장(줄 수 그대로, 다른 줄은 바꾸지 않음). DECISIONS 의 D235 행은 §927.5 에서 이미 붙였으므로 이 절은 DECISIONS 를 고치지 않습니다.
2. **`stage_sparc.py`**:
   - 등록: `SPARC_C['src/vm/vm_unix.c'] = 928`, 허용 계획에 928, 머리 설명에 Plan 928 문단.
   - 상수: `STAGE_925`·`STAGE_925_SHA`(`10d7eee0…`), `VU`, `VU_PROBE`(`m5p927-p01-stage`), `VU_PROBE_SHA`, `VU_MAIN_SHA`, `VU_POS = [319, 321]`.
   - `vu_marks(n)`·`vu_build(main_text, n)`: 07 SHA·724 줄·앵커(312·318·319 행)를 단정하고 318 행 뒤에 팔 세 줄을 넣습니다. `vk_strip` 으로 걷으면 07 이어야 합니다.
   - `vu_restore`(= `vu_build(main, 928)` 일 때만 07 본 글)와 `vu_number_back`(표지 둘의 자리·글이 정확하고 `plan 927` 글이 없을 때만 928 → 927).
   - `precheck_928`, 세 항목:
     - `m3p925-stage`(매니페스트 SHA 고정)와 경로가 같고, 내용은 `vm_unix.c` 만 다릅니다.
     - 그 파일은 다시 만든 글과 같고, 복원과 표지가 맞습니다.
     - 되돌린 글은 §927 탐침 파일(SHA 고정)과 바이트째 같고, 출처는 SPARC 덮어쓰기입니다.
   - 사슬: 선택 사슬 둘 맨 앞에 `PLAN >= 928`, 관문 사슬에 `(925, STAGE_925) if PLAN >= 928`(관문 58, 새 이름 `sparc925`).
   - 시험(`test_stage_sparc.py`, §921 꼴): 표지 빈칸·지시문 바꿈·표지 더함·`plan 927` 글 끼움·팔 본문 바꿈 음성; 앞 계획에서 `skip`, 928 에서 `sparc_c`(`overlay_kind`, `stage_sparc.py:1991–1995`); `precheck_928` 양성·음성(다른 파일 바뀜, 출처 다름, 얼린 탐침 파일 바뀜, 바탕 매니페스트 바뀜).
3. **스테이지** `m3p928-stage`, **관문** `08_build/artifacts/m3p928/gates/gates.json`: 이름 집합 = §925 의 57 + `sparc925`, 모두 참.
4. **명령** `m3p928-cc`(새 도구가 만듦): `m3p925-cc.cmd` 의 RUN·EXPECT 446·224 줄에서 출력 앞머리 `V925__` 만 `V928__` 로 바꾸고, 그 뒤에 §927 `p01` 의 `vm_unix` `-M`·컴파일 줄(출력 `P927p01__` → `V928__`)을 붙입니다. RUN 448(컴파일 225, `-M` 223), EXPECT 225. 도구가 토큰 같음을 단정합니다. `m3p925-cc.cmd` 의 `V925__` 는 449 번(컴파일 224 + EXPECT 224 + 머리 주석 1)이며, 주석 줄은 새로 씁니다. `vm_unix` 의 `-M` 줄은 그대로, 컴파일 출력과 EXPECT 만 `V928__` 이고, 새 명령 번호는 446·447 입니다. 상태는 448 줄이 차례대로 모두 0 이어야 합니다.
5. **실기** `scratch/p928/run928.sh`(§925 꼴): LOCK 확인, 지문 앞 = `08_build/artifacts/m5p927/tools-post.txt`(SHA `999e6571…`), run, 지문 뒤 = 앞.
6. **반영 비교** 새 도구 `10_tools/reconstruction/m5_sparc_vuadopt.py` `cmd`·`compare`(§926·§927 도구를 들이되 고치지 않음):
   - 전역: 07·이미지 SHA, 덮어쓰기 SHA = `vu_build` 글, 지문, 스테이지 매니페스트(`plan` 928, `base` = `m3p809-stage` 와 그 매니페스트 SHA, `overlays` 둘, `test_stage` = `m3p925-stage` 와 그 매니페스트 SHA `10d7eee0…`, 사전 검사 셋 참, `replaced` 61·`added` 9 — `vm_unix.c` 는 바탕 `m3p809-stage` 에 있으므로 `replaced`(`stage_sparc.py:2034`), `replaced` 안에 한 번, 출처 SPARC 덮어쓰기), 관문 이름 집합·모두 참.
   - run 무결성(§925 의 검사 + 상태 색인·rc·출력 매니페스트).
   - **224 객체**: `m3p925-cc` 의 같은 단위 객체와 짝마다 파일째 같아야 합니다. 공유 명령 0–445 의 상태·`.err`·`.out` 도 `m3p925-cc` 와 같아야 합니다.
   - **`vm_unix`**: §927 판정 함수(`symbol_gate`·`data_gate`·§926 `judge`)로 '지지'; §927 `p01` 객체와 **파일째 같음**을 요구합니다(다르면 멈추고 차이를 밝힘); stderr·`-M` 출력이 §927 run 과 같음.
   - 221 집계: §925 반영 기록의 집계 그대로(189/28/2/2). 잔여 장부: `kern_xxx`·`vm_unix` OBJECT_MATCH, `kalloc`·`ns_timer` CBI, `mach_process` 미컴파일.
   - 문서 검사(시간 무관 꼴): PROVENANCE·MODIFICATIONS 는 보존본이 접두이고 그 뒤 첫 행이 이 절의 행(한 번). README 는 줄 수 61(분할)이 보존본과 같고, 바뀐 줄은 46 행 하나이며, 그 행은 보존본 46 행으로 시작하고 그 뒤 글에 덮어쓰기 경로·차이 파일·`--plan 928` 이 있음(`verify925.py:344–350` 꼴). DECISIONS 는 이 절에서 고치지 않으므로, §927.5 보존본(`scratch/p927/DECISIONS-before-d235.md`)이 접두이고 그 뒤가 정확히 D235 행 하나임을 봅니다.
   - 기록 `09_validation/reconstruction/m5-sparc-vmunix-adopt-20261120.json`(두 번 같음).
7. **시험** `test_m5_sparc_vuadopt.py`: 명령 대응(접두 틀림·`vm_unix` 줄 틀림), 상태 rc·색인, 로그 다름, 출력 매니페스트, 관문 이름 빠짐·거짓, PROVENANCE 칸 틀림, 파일째 같음 요구.
8. **회귀** `scratch/p928/regress.py`(`scratch/p925/regress.py` 꼴): §925 의 77 + §925 반영 비교 + §926 비교 + §927 비교 = 80. 출력은 새 자리(`scratch/p928/re*.json`), rc 0 필수, 도구 칸 밖(중첩 `plan903`·`plan905`·`plan907` 의 도구 칸도 뺌)이 기록과 같아야 합니다. 도구 칸 차이는 `scratch/p925/re<plan>.json`(77 개; 없으면 기록)을 바탕으로 셈하고 `stage_sparc.py` 하나만 허용합니다(기록과 바로 맞대면 예컨대 §924 기록의 `m5_sparc_kxxx.py` 처럼 이미 다른 것이 있음). 예외는 §925 반영 비교 하나입니다. 이 일은 기록과의 차이가 정확히 928.1 의 예측(네 문서 입력 해시·`readme_ok`·`expected`)이어야 합니다(잎 경로 집합을 python 으로 셈).
9. **독립 검증** `scratch/p928/verify928.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음):
   - 07 본 트리 불변, 덮어쓰기를 07 에서 스스로 구성(= 탐침 파일, 번호만), 차이 파일 재생성.
   - 스테이지(= `m3p925-stage` 에서 그 파일만), 관문 이름 집합, 지문, run 무결성, 명령 줄을 스스로 만듦.
   - 224 짝과 공유 로그. `vm_unix` 객체는 §927 검증기 꼴로 재배치를 모두 풀어 `__text`·`__data` 전부를 원본과 맞대고, `p01` 객체와 파일째 같음을 봅니다. 자체 시험을 둡니다.
   - 집계·잔여, 07 기록·D235 행, 기록 재현, 도구(바뀐 것은 `stage_sparc.py`·그 시험 둘뿐, 새 도구·시험 있음).
   - 앞 검증기: `verify927` 하나를 돌립니다(그 안에서 926 → 925 → 924 → 25 개가 돎, 약 3 시간 반). 돈 뒤 `verify927` 의 출력과 `scratch/p927/sweep-after/` 의 출력 99 개를, 얼린 기준 `scratch/p928/p927-sweep/`(MANIFEST SHA 고정)에서 **검증기 안에서 스스로 다시 만든** 예측과 맞댑니다(`sweep_pred.json` 은 대조용으로만 읽음): 93 개는 상태 열·끝 줄이 같음; v811 넷은 정확히 그 BAD 한 줄이 더해지고 그 줄을 빼면 상태 열이 같으며 끝 줄 `SOME BAD 81`; `verify925` 는 도구·앞 검증기 둘만 FAIL(`FAILURES 15 / 17`); `verify926` 은 '07…'·도구·앞 검증기 셋만 FAIL(`FAILURES 9 / 12`); `verify927` 은 '07…'·앞 검증기 둘만 FAIL(`FAILURES 12 / 14`). 그 밖의 뒤집힘이나 줄 수 차이는 실패로 둡니다.

### 928.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, x86·m68k 컴파일, 링크, 커밋, `mach_process`.
- 앞 도구(§926·§927 도구 포함)·앞 기록·앞 검증기는 고치지 않습니다. `stage_sparc.py` 와 그 시험만 고칩니다.

### 928.4 codex 교차검토(코딩 전, 2026-11-20; gpt-6.1-sol, 읽기 전용) 판정
내 오류(먼저, 회신 전 자체 확인): 초안의 `verify925` 예측 14/17 은 틀렸습니다(README 검사 `:344–350` 은 46 행의 `startswith` 라 참으로 남음; 15/17). 인용 줄을 고치다 맞던 줄(`m5_sparc_kxxx.py:708`, `verify925.py:436–439`)을 틀리게 바꿨다가 python 대조로 되돌렸습니다. 회신 뒤 내 오류: 시험 계획의 `c`(실제 이름 `sparc_c`), 문서 검사를 네 문서에 같은 꼴로 적은 것, 회귀 도구 차이의 바탕을 적지 않은 것.

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1 예측 뒤집힘이 완전·정확(93/4/3), 다만 정적 감사 | 얼린 기준의 OK 검사 가운데 문서·도구·덮어쓰기 관련 153 줄을 뽑아(`_pred.out`) 술어를 열어 봄; 덮어쓰기 디렉터리 `walk` 는 `verify811.py:14` 하나 | ⚖️ 사실관계 맞음. 완전성의 증명은 실행뿐이므로 `verify928` 이 예측 밖 뒤집힘을 실패로 둠(928.2 의 9) |
| 2 811 은 BAD 한 줄 더함, `SOME BAD 81`; 글은 `(54)`→`(55)`, lines added 69→70·74→75 | 얼린 v811 넷에 `BAD 16 overlay files (54)` 4 번(grep), `verify811.py:15`·`:26`·`:55`·`:109` 열람 | ✅ 채택: 글만 바뀌는 줄을 비교에서 상태·첫 낱말로만 봄(928.1) |
| 2 다른 중첩 실행(`verify893.py:389` 등)도 811 을 돌림 | `verify888.py:503–505`·`893:389–391`·`896:500–502`·`899:517–519`·`901:535–537` 열람: 모두 `INFO … not judged` | ✅ 사실. 판정에 안 쓰이므로 상태 열 불변 |
| 3 `verify925` 는 도구·앞 검증기 둘만 잃어 15/17 | `verify925.py:375–379`·`:436–440`·`:344–350` 열람 | ✅ (내 자체 수정과 같음) |
| 4 `verify926` 9/12, `verify927` 12/14 | `verify926.py:104–108`·`:259–262`, `verify927.py:106–110`·`:304–308`; 926·927 기록 도구 목록에 `stage_sparc.py` 없음(python) | ✅ |
| 5 나머지 문서·도구 술어는 그대로(923 은 '다름'을 물음) | `verify901.py:517–521`, `verify923.py:454–457` 열람; 얼린 기준에서 921·923 README·922 도구·924 도구/앞 검증기 FAIL 확인 | ✅ |
| 6 새 run·스테이지·관문·기록·차이·도구를 훑는 검증기 없음(925 는 815–923) | `verify925.py:187`; 893–927 의 `walk` 는 저마다의 스테이지(grep) | ✅ 다만 893 아래 중첩 출력(888·886 등)은 얼린 100 개에 없음 — 부모 검사 상태로만 드러남(한계로 적음) |
| 7 다른 79 일은 도구 칸 밖이 같음 | §925 회귀 77 통과(`scratch/p925/regress.out`), 926·927 은 고정 입력(`m5_sparc_vmunix.py:360–362`, `m5_sparc_procdup.py:332–334`) | ⚖️ 근거는 맞음; 확정은 회귀 실행으로 |
| 8 925 반영 비교의 차이는 네 입력 해시·`readme_ok`·`expected`; `provenance_ok`·`modifications_ok`·`decision_ok` 은 참 | `m5_sparc_kxxx.py:701–712` 열람(자기 행만 고름, D234 셈), `:716–719`, `:563–564` | ✅ |
| 9 도구 차이는 최신 회귀 출력과 맞대야 함 | `scratch/p925/regress.py:26–35`(바탕 `p923/re*.json` 또는 기록), `scratch/p925/re*.json` 81 개, `re924.json` 있음 | ✅ 채택: 928.2 의 8 고침 |
| 10 `replaced` 61·`added` 9 맞음; 매니페스트 칸 전부 검사 | `m3p925-stage.manifest.json` python(60·9, 칸 이름), `stage_sparc.py:186`·`:2023–2034`·`:2049–2051` | ✅ 채택: 928.2 의 6 전역 검사에 칸 더함 |
| 11 시험의 `c` 는 `sparc_c`; 복원·탐침 같음을 필수로 | `stage_sparc.py:1991–1995`, `test_stage_sparc.py:2255–2271` 열람 | ✅ 채택(내 오기) |
| 12 448 RUN(225/223), EXPECT 225, 새 번호 446·447 | `m3p925-cc.cmd`·`m5p927-sparc-p01.cmd` python: 446/224/222/224, `V925__` 449, p01 줄 둘·EXPECT 하나 | ✅ 채택: 주석 줄 1 을 적음 |
| 13 문서 검사를 네 문서에 같은 꼴로 쓸 수 없음 | README 46 행 수정이면 파일 접두가 깨짐, DECISIONS 는 이 절에서 안 바뀜(§927.5 에서 D235) | ✅ 채택: 928.2 의 6 고침 |
| 14 실행하지 않음(읽기 전용) | — | ⏭️ 행동 바뀌지 않음 |

### 928.5 결과(2026-11-20; D235 반영: SPARC 덮어쓰기 `vm_unix.c`, 225 객체 전체 재컴파일; 실기는 컴파일만, 07 본 트리 불변)
내 오류(먼저): 계획 단계의 오류(초안의 `verify925` 예측 14/17, 인용 줄을 고치다 맞던 줄까지 바꿈, codex 가 잡은 `c`·문서 검사 꼴·회귀 바탕)는 928.4 에 적고 코딩 전에 고쳤습니다. 코딩·실행 중 오류는 넷이고, 모두 기록 전에 고쳤습니다.
1. `test_m5_sparc_vuadopt.py` 첫 글에, `adopt_lines` 가 묻지 않는 깃발 바꿈(`-O3`)을 음성 경우로 넣었습니다. 실행 전에 `p01_lines`(얼린 §927 명령 파일과 같음) 시험으로 바꿨습니다.
2. `regress.py` 가 §925 의 `jobs` 를 `literal_eval` 로 읽으려 했으나, 목록 둘을 더한 식이라 읽히지 않았습니다. 그 식 하나만 빈 이름공간에서 계산하도록 고쳤습니다.
3. 새 시험 둘을 저장소 뿌리에서 모듈 이름으로 불러 `ModuleNotFoundError` 가 났습니다. 도구 디렉터리에서 다시 돌렸습니다(통과).
4. `verify928` 시운전에서 도구 검사가 FAIL 이었습니다. 지운 줄을 `strip()[:28]` 로 잘라 맞댔는데, 첫 줄의 28번째 글자가 공백이었습니다. 검증기의 오류이므로 접두 비교로 고쳤고, 시운전은 18/18 이 되었습니다.
- **07 기록**(D235; 고치기 전 보존본 `scratch/p928/*.before928`, 쓴 스크립트 `scratch/p928/write928.py`):
  - 새 파일 `07_kernel/v183.34/sparc/src/vm/vm_unix.c`(727 줄, SHA `405daeae…`): 07 본 파일의 318 행 뒤에 927.2 의 세 줄을 표지 `plan 928 (SPARC)` 로 둔 것입니다. 번호를 927 로 되돌리면 §927 탐침 파일(`d8af9f6e…`)과 바이트째 같습니다.
  - 차이 `06_reconstruction/evidence/sparc-vm_unix.diff`(+3/−0).
  - PROVENANCE 끝 한 행(1333 → 1334 줄; 종류 `nextmach`, 07 행과 같음), MODIFICATIONS 끝 한 행(868 → 869 줄), `v183.34/README.md` 46 행 끝 한 문장(60 줄 그대로). DECISIONS 는 고치지 않았습니다(D235 는 §927.5).
- **도구**:
  - `stage_sparc.py`(3230 → 3313 줄): `SPARC_C['src/vm/vm_unix.c'] = 928`(36 항목), 상수 `STAGE_925`·`STAGE_925_SHA`·`VU*`, `vu_marks`·`vu_build`·`vu_restore`·`vu_number_back`·`precheck_928`, 사슬 둘의 `PLAN >= 928`, 관문 사슬 `(925, STAGE_925)`, 허용 계획 928, 머리 설명 한 문단을 더했습니다. 번호 927 로 만든 글은 §927 `edit_p01` 과 같습니다.
  - `test_stage_sparc.py`: `test_vmunix_restore`·`test_precheck_928` 을 더했습니다. 66 시험 모두 통과입니다(`scratch/p928/test_stage_sparc.out`).
  - 새 도구 `m5_sparc_vuadopt.py`(`cmd`·`compare`)와 `test_m5_sparc_vuadopt.py`(6 시험 통과, `scratch/p928/test_vuadopt.out`). §926·§927 도구는 가져다 쓰기만 했습니다. 문서 검사는 이 절의 행만 읽으므로, 뒤에 행이나 문장이 더해져도 참으로 남습니다(§925 도구의 `endswith` 꼴을 따르지 않음).
- **스테이지** `08_build/runs/tools/m3p928-stage`(매니페스트 `e5c6bbb8…`): 파일 891, `replaced` 61·`added` 9, 사전 검사 3/3. `m3p925-stage` 와는 `vm_unix.c` 하나만 다르고, 그 출처는 SPARC 덮어쓰기입니다.
- **관문** `08_build/artifacts/m3p928/gates/gates.json`(`f6fb0744…`): 58 개 모두 참입니다. 새 이름은 `sparc925` 하나이고, `m3p925-stage` 매니페스트를 재현합니다. 그 밖의 항목은 §925 와 같습니다(`g1` 은 계획 번호가 든 스테이지 이름만 다름).
- **실기**(`scratch/p928/run928.sh`, 출력 `run928.out`): `m3p928-cc` 448 명령이 모두 0 이고 게시되었습니다(1122 파일). 지문은 앞 = 뒤 = §927 뒤(`999e6571…`)입니다. 실행 전 호스트 gnfsd 는 CPU 0.0 %, UDP 2049 Recv-Q 0 이었습니다.
- **판정**(기록 `09_validation/reconstruction/m5-sparc-vmunix-adopt-20261120.json`, SHA `0a7db6d9…`, 두 번 돌려 바이트째 같음): **받아들임**.
  - `vm_unix`: 사유 없는 `OBJECT_MATCH`(`__text` 0xf0089dc8·`__data` 0xf0111df8), 함수 24 모두 `MATCH`, 기호 관문(필수 미정의 47)·`__data` 관문 통과. §927 `p01` 객체와 파일째 같고, `-M` 출력과 컴파일 stderr 도 §927 run 과 같습니다.
  - 224 객체(221 + `kalloc`·`ns_timer`·`kern_xxx`)는 `m3p925-cc` 와 짝마다 파일째 같습니다. 공유 명령 0–445 의 상태와 `.err`·`.out` 도 같습니다.
  - 221 집계는 그대로 189/28/2/2 입니다. M5 잔여 장부는 OBJECT_MATCH 2(`kern_xxx`·`vm_unix`)·CODE+BSS_INFERRED 2(`kalloc`·`ns_timer`)·미컴파일 1(`mach_process`)입니다.
- **회귀**(`scratch/p928/regress.py`, 출력 `regress.out`): 80 일 모두 OK 입니다. 도구 칸 차이는 `stage_sparc.py` 하나뿐입니다. §925 반영 비교는 예측대로 여섯 잎(PROVENANCE·MODIFICATIONS·README·DECISIONS 의 입력 해시, `readme_ok`, `expected`)만 기록과 다릅니다.
- **독립 검증** `scratch/p928/verify928.py`(출력 `verify928.out`): **ALL OK 19/19**(출력 SHA `58ed4dbe…`, 약 3 시간 반):
  - 덮어쓰기를 07 에서 스스로 만들고, 차이 파일을 다시 만들었습니다. 스테이지·관문·명령 줄도 스스로 맞댔습니다.
  - run 무결성과 지문, 224 짝과 공유 로그를 확인했습니다. `vm_unix` 객체는 재배치를 모두 풀어 `__text` 592 낱말과 `__data` 142 B 가 원본과 같음을 다시 보았습니다(자체 시험 포함).
  - 기록·07 기록 넷·도구(지운 줄은 다섯 사슬·목록 줄뿐, 시험 파일은 더하기만)·계획·회귀를 확인했습니다.
  - 앞 검증기: `verify927` 하나를 돌렸습니다(사슬 전체). 얼린 §928 전 사본 100 개(매니페스트 `6fd384ab…`)가 맞았고, 그에서 세운 예측대로였습니다. 93 출력은 검사 상태·이름·끝 줄이 같습니다. 811 출력 넷은 `vm_unix` 의 "project text only" BAD 한 줄만 더해 `SOME BAD 81`·`BAD 29` 입니다. 뒤집힘은 셋뿐입니다: `verify925` FAILURES 15/17(도구·앞 검증기), `verify926` 9/12(덮어쓰기 없음·도구·앞 검증기), `verify927` 12/14(덮어쓰기 없음·앞 검증기). 모두 이 절이 바꾼 것을 물은 검사이며, 계획 때의 예측 파일(`0e73b4ca…`)과 같은 세 갈래입니다. 실행 뒤 사본은 `scratch/p928/sweep-after/`(100 개)에 있습니다.
- **한계**: SPARC 컴파일만 했습니다(링크·부팅 없음). 호출 줄의 글(선언 여부, `#if sparc` 꼴)은 바이트가 정하지 못하며, 원본 바이트에서 작성한 것입니다(D024).
- **다음**: M5 잔여의 마지막 미컴파일 단위 `mach_process`(`PSL_T`, 기계 의존), 그 뒤 M4 입니다. 보류 둘(`kern_prot`·`ip_output`)은 그대로입니다.

## 929. M5-SPARC-111 — `mach_process` 의 SPARC 꼴 탐침: `#if sparc` 빈 팔로 PC·`PSL_T` 쓰기를 뺀 두 꼴(코딩 전 계획, 2026-11-20; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만)

### 929.1 사실(python·열람; `scratch/p929/_facts.out`, `_facts1.out`–`_facts4.out`, `_scan.out`, `_globscan.out`, `_cand.out`)
- **차례**: M5 잔여 다섯 가운데 넷이 끝났고(§921·§923·§925·§928), 남은 미컴파일 단위가 `mach_process` 하나입니다.
- **첫 컴파일 오류**(§811 진단 run `m3p811-d1`, `stage/_log/01.err`): `mach_process.c:189: 'PSL_T' undeclared` 하나뿐입니다(상태 1). `PC`·`PS` 는 SDK `architecture/sparc/reg.h` 에 있어(`PC (1)`, `PS PSR (0)`) 오류가 나지 않았습니다.
- **`PSL_T`**(`_scan.py`, 바이트 검색): SPARC SDK 사본(`08_build/artifacts/m0p792/sdk-sparc`, 45 파일)과 스테이지 `m3p928-stage` 의 SPARC 머리 어디에도 없습니다. 스테이지에서 이 이름을 가진 것은 `mach_process.c` 와 i386 `bsd/i386/psl.h` 뿐입니다. SPARC `psl.h` 는 PSR 비트만 정의합니다(단일 걸음 비트 없음).
- **07** `07_kernel/src/bsd/kern/mach_process.c`: 202 줄, SHA `a176c5d4…`, PROVENANCE 535 행(NeXTMach `mk-108.1/bsd/mach_process.c`, plan 197 작성 줄). 공통·SPARC 덮어쓰기는 없습니다. m68k 덮어쓰기(209 줄, `08f1cdcb…`, §444 `PCH`/`PCL`)는 `strip_arms(…, 'm68k', 'plan 444 (m68k)')` 로 07 과 같습니다. 스테이지 `m3p928-stage`(매니페스트 `e5c6bbb8…`)의 파일은 07 과 같습니다. 스테이지에서 이 파일을 글로 들이는 것은 없습니다.
  - PT_STEP/PT_CONTINUE 갈래: 163 행 `thread = …`, 164–168 행 `#if NeXT` `locr0 = thread->_uthread->uu_ar0;`, 169–170 행 `if ((int)uap->addr != 1) locr0[PC] = (int)uap->addr;`, 171 행 NSIG 검사, 174–186 행 `uu_cursig`, 188–189 행 `if (uap->req == PT_STEP) locr0[PS] |= PSL_T;`, 190 행 `resume:`.
- **원본 행**(`_facts.py`·`_facts1.py`): `_ptrace` 0xf0013acc–0xf0013d2c, 608 B(152 낱말), 함수 하나(`save` 하나, 끝 `ret`·`restore`). 앞 기호 0xf0013a54(`_reboot`, `kern_xxx`), 뒤 기호 0xf0013d2c(`_thread_psignal`). 부름 넷 `_pfind`·`_psignal`·`_clear_wait`·`_task_resume`. 자료 참조는 `_active_u`(0xf0133dd8, 원본 `__common`)와 상수 `0x1ef8`(`threadmask`)뿐입니다.
- **원본 PT_STEP/PT_CONTINUE 갈래**(`_facts4.py`, 모든 메모리 명령):
  - `uap`(`%l0`)는 +0·+4·+12 만 읽습니다. **`uap->addr`(+8) 읽기가 함수 어디에도 없습니다.** 그래서 PC 쓰기(169–170 행)는 SPARC 원본에 없습니다.
  - 0xf0013c7c 부터 `resume` 까지 `thread->_uthread`(thread+0x84)를 두 번 읽고, 그 포인터는 +0x48 바이트 쓰기 둘(`uu_cursig = 0`, `= uap->data`)에만 씁니다. 그 포인터로 낱말을 읽지 않습니다(`uu_ar0` 읽기 없음). PT_STEP(9) 재검사와 PS 쓰기도 없습니다.
  - 첫 `_uthread` 읽기(0xf0013c8c)는 NSIG 검사 `bgu`(0x18800023, 지움 비트 0)의 지연 칸에 있습니다. 비교 뒤, 분기가 어느 쪽으로 가든 실행됩니다. 곧 `if` 몸 안의 읽기가 아니라 조건 없는 읽기입니다.
- **참조 객체**: x86 `s6ln-g1a/out/L2_140__mach_process.o`(`ba60c6e6…`, `__text` 539 B 하나, 색인 278·279 의 stderr 0 B), m68k `m7p787-cc1/out/R_mach_process.o`(`ab83789a…`, `__text` 498 B 하나, 색인 294 의 stderr 0 B).
  - 외부 텍스트는 둘 다 `_ptrace` 0 하나입니다. 외부 미정의는 둘 다 `_active_u`·`_clear_wait`·`_pfind`·`_psignal`·`_task_resume` 다섯입니다.
  - COMMON: x86 `____xxx_state` 4·`_master_cpu` 4, m68k `_master_cpu` 4·`_pv_head_table`·`_pv_list_zone`(m68k `pmap.h` 덮어쓰기, §926.1). `m3p928-cc` SPARC 객체 225 개에 `____xxx_state` 는 없고, `_master_cpu` 는 107 개에서 모두 8 B 입니다(`_facts2.out`).
- **명령 줄**: G1X(`m3p809-g1x.cmd`)에 `mach_process.c` 줄이 있고, `m3_sparc_wide.sparc_line(…, False, 출력)` 은 §811 d1 줄과 출력 이름 말고 같습니다(깃발 `-g -O2 -fno-omit-frame-pointer`, D183). `m3p928-cc.cmd` 에는 없습니다.
- **후보 글**(`_cand.py`, scratch 에서만 만듦): 두 후보 모두 208 줄이고, 표지 줄 여섯, `strip_arms(…, 'sparc', 'plan 929 (SPARC)')` 로 07 과 바이트째 같습니다. 07 171 행은 174 행, 190 행은 196 행으로 옮겨집니다.
- **빈 `#if sparc` 팔 + `#else` 꼴의 선례**: SPARC 덮어쓰기 `bsd/kern/tty.c` 1302 행(§915)과 `bsd/net/if_vtrip.c` 353 행(§912).
- **지문 기준**: `08_build/artifacts/m3p928/tools-post.txt`(SHA `999e6571…`; §928 앞·뒤와 §927 뒤가 같음). `m3p928-cc` 의 `tools.actual` 은 `m3p832-cc/tools.actual` 과 같습니다.
- **앞 검증기 기준**: `verify928.out`(ALL OK 19/19, `58ed4dbe…`)과 그 sweep 출력 100 개(`scratch/p928/sweep-after/`)입니다. 156 개 검증기 스크립트에서 공용 디렉터리를 훑는 곳 12 군데(`_globscan.out`)는 `m5-sparc-*-adopt-2026111[45].json`·`m3p(815–923)-cc` 꼴만 고르므로, 이 절의 새 이름(`m5p929-*`, `m5-sparc-ptrace-929-20261120.json`)에 걸리지 않습니다.

### 929.2 방법(새 도구 `10_tools/reconstruction/m5_sparc_ptrace.py`; §926·§927 도구를 들여 쓰되 고치지 않음)
1. **후보 둘**(표지 `plan 929 (SPARC)`, D024; 실행 전 고정):
   - `q01`: 169–170 행을 빈 `#if\tsparc` 팔의 `#else` 쪽에 두고, 188–189 행도 같게 둡니다. `locr0` 대입(164–168 행)은 그대로입니다.
     ```
     #if	sparc	/* plan 929 (SPARC): the SPARC original _ptrace never reads uap->addr (no PC write; 0xf0013acc-0xf0013d2c); authored from the bytes (D024) */
     #else	/* plan 929 (SPARC) */
     		if ((int)uap->addr != 1)
     			locr0[PC] = (int)uap->addr;
     #endif	/* plan 929 (SPARC) */
     …
     #if	sparc	/* plan 929 (SPARC): no PSL_T on SPARC (the SDK sparc psl.h has none); the original has no PT_STEP test here; authored from the bytes (D024) */
     #else	/* plan 929 (SPARC) */
     		if (uap->req == PT_STEP)
     			locr0[PS] |= PSL_T;
     #endif	/* plan 929 (SPARC) */
     ```
   - `q02`: 첫 팔이 164–170 행(`locr0` 대입까지)을 감쌉니다. 둘째 팔은 `q01` 과 같습니다.
   - 예측(판정 기준 아님): `q01` 은 `locr0` 대입이 죽은 읽기라 지워지고, `_uthread` 읽기는 NSIG 검사 앞에 남아 원본과 같을 것으로 봅니다. `q02` 는 첫 `_uthread` 읽기가 `if` 안으로 들어가 자리가 달라질 수 있습니다. 둘 다 지지되면 바이트가 가르지 못하는 것이고, 반영 꼴은 사용자가 정합니다.
2. **탐침 스테이지** `08_build/runs/tools/m5p929-q01-stage`·`-q02-stage`: `m3p928-stage` 를 매니페스트와 맞댄 뒤 복사하고 `src/bsd/kern/mach_process.c` 하나만 바꿉니다. 도구가 단정합니다: 07 SHA·줄 수, 앵커(163·164·168·169·170·171·187·188·189·190 행), 팔을 걷으면 07, 바뀐 파일이 이것 하나, 매니페스트(`.manifest.json`).
3. **도구의 순수 부분**: §926 의 `section_kind`·`judge`·`expected_symbols`·`symbol_gate` 는 `vm_unix` 의 크기·`__data`·함수 열·기준 셈에 묶여 있어 쓰지 않고(`V.section_kind([('__TEXT','__text',608)])` = `'other'`, `V.expected_symbols` 는 셈 단정에 걸림), 이 단위의 것을 새로 둡니다. `dep_line`·`sparc_line`·`manifest_ok`·`collect_fail_ok`·`status_ok`·`section_names`·`obj_symbols`·`strip_arms` 는 그대로 씁니다.
4. **명령** `m5p929-sparc-q01`·`-q02`(run 둘, 각 RUN 둘): `-M` 줄(`m3_sparc_wide.dep_line`)과 컴파일 줄(`sparc_line(G1X 줄, False, 'stage/P929qNN__L2_140__mach_process.o')`), EXPECT 하나. 도구는 §926 `commands()` 를 불러 221 줄 재현 단정만 거치고(돌려받은 `vm_unix` 줄은 버림), 컴파일 줄이 §811 d1 줄과 출력 이름 말고 같음을 단정합니다.
5. **실기** `scratch/p929/run929.sh`(§927 꼴): gnfsd CPU·Recv-Q 확인, LOCK 없음, 지문 앞 = `m3p928/tools-post.txt`, run `q01` → `q02`, 지문 뒤 = 앞. collect 출력은 `scratch/p929/collect-qNN.out`. collect 실패는 컴파일 줄(색인 01)의 종료 값과 빠진 EXPECT 뿐일 때만 계속합니다(컴파일 실패로 적음).
6. **판정**(`compare`, 후보마다):
   - 전역: 07(202 줄·SHA)·이미지 SHA, 바탕 스테이지 = 매니페스트, 탐침 스테이지 = 바탕 + 바뀐 파일 하나, 참조 객체 SHA, 지문 앞 = 뒤 = 기준.
   - run 무결성: §927 `run_info` 와 같은 검사(run 이름·준비 원본 = 그 후보 스테이지 명시). 컴파일 실패 갈래는 §927 처럼 스테이지 매니페스트와 저장한 collect 출력을 봅니다.
   - 절: 정확히 `__TEXT,__text` 608 B 하나(빈 절도 안 됨).
   - 기호(정확한 기대, 실행 전 고정; STABS 는 `obj_symbols` 가 뺌): 외부 텍스트 = `_ptrace` 0 하나. 외부 미정의 = x86 ∩ m68k 다섯(`_active_u`·`_clear_wait`·`_pfind`·`_psignal`·`_task_resume`), 더해진 것은 점 이름 다섯(`.div`·`.rem`·`.udiv`·`.umul`·`.urem`)만 허용. COMMON = x86 ∩ m68k 를 8 로 올린 것(`_master_cpu` 8) 정확히. `____xxx_state`·`_pv_*`·자료·ABS·지역 텍스트·지역 미정의 없음, 중복 없음.
   - 지지: 배치 `__text` 0xf0013acc, 함수 하나 `_ptrace`, 범위 [0, 608], L1 사유 없는 `OBJECT_MATCH`, `MATCH`, 바이트·참조 차이 0, 미검증 0.
   - 지지되지 않으면 `func_report` 를 적습니다. 컴파일 실패 후보는 객체·기호·L1·`func_report` 를 건너뛰고 '컴파일 실패' 로만 적습니다.
   - 진단 기대(판정과 따로): 컴파일 stderr 0 B(x86·m68k 0 B), `-M` stderr 0 B, `-M` 출력에 소스가 있음.
   - 두 후보 객체의 파일째 같음을 적습니다.
   - 잔여 장부: 지지되어도 `mach_process` 는 '탐침 지지, 받아들이지 않음' 입니다. 받아들임(SPARC 덮어쓰기)은 사용자 결정(D236) 뒤 다음 절입니다.
7. **기록** `09_validation/reconstruction/m5-sparc-ptrace-929-20261120.json`(두 번 만들어 바이트째 같음). 입력 해시(바탕·후보 매니페스트, 후보 파일, 07, m68k 덮어쓰기, 참조 객체·stderr, G1X·815·d1 명령 파일, 도구 명령 파일·`run.cmd`·`output.manifest`, 지문), 컴파일 실패 후보의 저장한 collect 출력)와 도구 SHA(새 도구와 들인 모듈)를 둡니다.
8. **합성 시험** `test_m5_sparc_ptrace.py`:
   - 후보 글: 시험 안에서 따로 만든 글과 같음, 걷으면 07; 음성: 앵커 틀림, 07 SHA 틀림, 팔 밖 표지 줄.
   - 명령: 출력 이름만 다름, d1 줄과 같음.
   - 기호 관문: 다섯 가운데 하나 빠짐, 점 이름 밖 미정의, `____xxx_state`·`_pv_head_table` COMMON, `_master_cpu` 4 B, 지역 텍스트, 중복.
   - 절 관문: `__data` 더함, 빈 절, 크기 틀림. 판정 갈래(배치 틀림, 함수 이름·범위 틀림, 미검증 참조). collect 실패 꼴.
9. **독립 검증** `scratch/p929/verify929.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음):
   - 07·m68k 덮어쓰기·덮어쓰기 없음, 두 스테이지(바뀐 파일 하나, 글을 스스로 만들고 걷으면 07), 명령 줄(d1 줄에서 스스로), run 무결성·지문.
   - 객체의 절·기호를 스스로 읽고, 다섯·COMMON 기대를 x86·m68k 객체에서 스스로 셈합니다.
   - 지지된 후보는 `__text` 608 B 전부를 재배치를 풀어 원본과 맞댑니다(§927 검증기 꼴: 외부 기호는 원본 기호표 주소, 지역은 배치). 자체 시험: 재배치 없는 낱말의 비트 하나, 외부 부름 대상 +4, `_active_u` LO10 덧셈값 +4(0x1dc → 0x1e0, HI22 그대로), HI22 는 올림이 생기는 +0x224(0x3c04cf → 0x3c04d0). §927 의 지역 LO10 시험은 이 객체에 지역 재배치가 없을 수 있어 쓰지 않습니다(있으면 더함).
   - 컴파일 실패 후보는 객체를 열지 않고, 실패 꼴(상태·스테이지 매니페스트·collect 출력)만 봅니다. §927 검증기는 게시를 전제하므로 그대로 옮기지 않습니다.
   - 기록·자체 시험·도구 불변(§926·§927·§928 기록의 도구 SHA)·새 도구와 시험 출력·계획 접두.
   - 앞 검증기: `verify928` 을 돌려(사슬 전체, 약 3 시간 반) 출력이 얼린 `verify928.out` 과 검사 상태·이름·끝 줄이 같고, sweep 출력 100 개도 얼린 사본(`scratch/p929/p928-sweep/`, `MANIFEST.json`)과 같아야 합니다. 얼린 사본은 사슬을 돌리기 전에 만듭니다(사슬이 sweep 디렉터리를 다시 씀). 이 절은 07·앞 도구·덮어쓰기를 바꾸지 않으므로 뒤집힘 0 을 예측합니다(정적 근거: 계획 검사는 모두 접두 꼴, HANDOFF·STATUS·`10_tools` 목록 검사 없음, 공용 디렉터리 훑기 12 곳은 새 이름에 안 걸림). 지금 FAIL 인 검사는 FAIL 로 남아야 하고, 하나라도 상태가 다르면 실패로 둡니다.

### 929.3 하지 않는 것
- 07 본 트리·덮어쓰기·`stage_sparc.py`·앞 도구를 바꾸지 않습니다(탐침 스테이지만). 지지되어도 받아들이는 것은 사용자 결정 뒤입니다.
- 셋째 꼴(예: `#ifdef`·`#if !sparc` 철자, 주석 위치)은 바이트가 가르지 못하므로 만들지 않습니다. 원본에 PC 쓰기가 없다는 것은 바이트(+8 읽기 없음)가 정하므로, PC 쓰기를 남긴 꼴도 만들지 않습니다.
- x86·m68k 컴파일, 링크, 커밋, M4 는 하지 않습니다. 회귀는 앞 도구를 고치지 않으므로 돌리지 않습니다(§927 꼴).

### 929.4 교차검토(codex, 코딩 전, 2026-11-20; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 8 건을 하나씩 열거나 다시 셈해 판정했습니다(`scratch/p929/_codex_chk.py`·`.out`, `_selfchk.out`). 내 초안의 오류부터 적습니다.

내 오류:
1. 초안은 첫 `_uthread` 읽기를 "검사보다 앞서" 읽는다고 적었습니다. 지연 칸의 명령은 비교 뒤에 실행되므로 틀린 서술입니다. "조건 없이 읽는다" 는 결론은 그대로이고, 문구를 고쳤습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | §926 `section_kind`·`judge`·`expected_symbols` 는 `vm_unix` 에 묶여 못 씀 | `_codex_chk.py`: `V.section_kind([('__TEXT','__text',608)])` = `other`, `V.expected_symbols([], [])` 는 `reference counts` 단정 실패; `m5_sparc_vmunix.py:61–128` 열람 | ✅ 채택: 929.2 의 3 을 더해 새로 둠 |
| 2 | 컴파일 실패 갈래를 끝까지 나눠야 함; §927 검증기는 게시를 전제; collect 출력을 기록 입력에 | `verify927.py:156–160`(상태 `00 0`·`01 0` 을 바로 단정), `m5_sparc_procdup.py:335–336`(실패 때 `COLLECT` 를 입력에 더함) 열람 | ✅ 채택: 판정·기록·검증기에 실패 갈래를 적음 |
| 3 | §927 자체 시험의 지역 LO10 이 없을 수 있음; `_active_u+4` 에 +4 는 LO10 만 바꿈 | `verify927.py:276–287` 열람(`not r['ext']` LO10 을 고름); python: 0xf0133ddc → HI22 0x3c04cf·LO10 0x1dc, +4 → 0x1e0(HI22 같음), +0x224 → HI22 0x3c04d0 | ✅ 채택: 자체 시험을 외부 LO10 +4 와 올림 생기는 HI22 +0x224 로 |
| 4 | 바이트 주장은 맞음, 다만 지연 칸은 비교 뒤 실행 | `_facts4.out`(`%l0` 은 +0·+4·+12, `_uthread` 포인터는 +72 바이트 쓰기만); python: 0x18800023 지움 비트 0·조건 12(`gu`) | ✅ 채택(내 오류 1) |
| 5 | 두 후보는 전처리 구조에 문제 없음, 걷으면 07; 컴파일은 안 해 봄 | `_cand.out`(둘 다 strip == 07, 208 줄, 171 → 174·190 → 196); `strip_arms` 는 표지 없는 줄을 남김(`m5_sparc_vmkern.py:51–74`) | ✅ 사실 확인(실제 컴파일은 실기에서) |
| 6 | 기호 관문은 STABS 를 뺀다고 적을 것; 한 절 관문은 지지를 거부할 뿐 | `m5_sparc_vmkern.py:137–145`(`if y['stab']: continue`) 열람 | ✅ 채택: 문구에 적음 |
| 7 | `V.commands()` 를 단정용으로만 쓰는 것과 `dep_line` 은 맞음 | `_codex_chk.py`: `V.commands()` 성공, `dep_line` 은 `-c`·`-o 출력` 을 빼고 `-M` 을 더한 것만 다름, 소스 있음 | ✅ 사실 확인: 돌려받은 줄은 버린다고 적음 |
| 8 | 뒤집힘 0 은 정적 근거일 뿐; 얼리기는 사슬 전에; 지금 FAIL 은 FAIL 로 | `_selfchk.out`: 사슬 검증기의 계획 검사는 모두 `startswith` 꼴(`verify911.py:424–427`·`verify923.py:478–480`·`verify924.py:421–423`·`verify927.py:309–312`·`verify928.py:442–447`), HANDOFF·STATUS 검사 없음; `_globscan.out` 12 곳 | ⚖️ 부분채택: 이미 계획한 꼴이지만 근거와 FAIL 유지를 문구에 적음 |

### 929.5 결과(2026-11-20; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만)
내 오류(먼저): 계획 단계의 오류(지연 칸 서술)는 929.4 에 적고 코딩 전에 고쳤습니다. 코딩·실행 중 오류는 넷이고, 모두 기록 전에 고쳤습니다.
1. 시험 첫 글의 검사 하나가 뜻과 달랐습니다. "표지 없는 `#if sparc` 줄이 없다" 를 물으려 했는데, 표지 글자만 지운 글에서 `#if sparc` 를 찾게 썼습니다. 모든 `sparc` 줄이 표지 줄인지 묻는 꼴로 고쳤습니다.
2. 같은 시험에서 비교할 글을 22 자로 잘랐는데 21 자가 맞았습니다(§928 오류 4 와 같은 종류). 접두 비교로 고쳤습니다.
3. **도구의 판정 이름**: 첫 비교에서 `q02` 가 '`invalid`' 로 적혔습니다. §926 `judge` 꼴을 따라 "텍스트 크기만 다름" 을 '절 꼴이 이상함' 과 같은 무효로 묶었기 때문입니다. run 은 온전하고 객체가 다를 뿐이므로, `section_kind` 에 `'text size'`(`__text` 하나, 크기만 다름)를 두고 그 경우를 '지지 안 됨' 으로 적게 고쳤습니다. 시험을 더했고, 첫 비교 출력은 `scratch/p929/cmp-v1/` 에, 고치기 전 도구·시험은 `scratch/p929/*.v1` 에 남겼습니다. 다시 돌린 기록이 첫 출력과 다른 곳은 `q02` 의 `gates_ok`·`section_kind`·`status` 와 도구 SHA 넷뿐입니다.
4. 검증기를 짜 맞출 때 `verify927.py` 줄 색인 단정을 하나 틀리게 적어(84 행을 0 기준 84 로) 첫 실행이 단정에서 멈췄습니다. 단정을 고쳤고, 옮긴 줄(5–85 행)은 그대로입니다.
- **도구**: `10_tools/reconstruction/m5_sparc_ptrace.py`(`stage`·`cmd`·`collect-fail-ok`·`compare`)와 `test_m5_sparc_ptrace.py`(5 시험 통과, `scratch/p929/test_ptrace.out`). §926 도구의 순수 부분(`up8`·`status_ok`·`manifest_ok`·`collect_fail_ok`·`section_names`·`commands` 의 재현 단정)만 가져다 쓰고, 앞 도구는 고치지 않았습니다. 그래서 회귀는 돌리지 않았습니다.
- **탐침 스테이지** `08_build/runs/tools/m5p929-q01-stage`·`-q02-stage`(+ `.manifest.json`): `m3p928-stage` 에서 `src/bsd/kern/mach_process.c` 하나만 다릅니다(208 줄, q01 `218c9e4f…`, q02 `a0618510…`). 팔을 걷으면 07 과 바이트째 같습니다.
- **실기**(`scratch/p929/run929.sh`, 출력 `run929.out`): `m5p929-sparc-q01`·`-q02` 모두 `-M`·컴파일 두 명령이 0 이고 게시되었습니다. 지문은 앞 = 뒤 = §928 뒤(`999e6571…`)입니다. 실행 전 호스트 gnfsd 는 CPU 0.0 %, UDP 2049 Recv-Q 0 이었습니다.
- **판정**(기록 `09_validation/reconstruction/m5-sparc-ptrace-929-20261120.json`, SHA `2720e543…`, 두 번 돌려 바이트째 같음):
  - **`q01` 지지**: L1 은 사유 없는 `OBJECT_MATCH` 이고, `__text` 608 B 하나가 0xf0013acc 에 놓입니다. `_ptrace` [0, 608] 은 `MATCH`(바이트·참조 차이 0, 미검증 0)입니다. 기호 관문 통과(외부 텍스트 `_ptrace` 하나, 미정의 다섯, COMMON `_master_cpu` 8, 그 밖 없음). 컴파일·`-M` stderr 는 0 B 입니다.
  - **`q02` 지지 안 됨**: `__text` 612 B(4 B 큼), L1 `NOT_MATCH`(참조 차이 4), `func_report` 는 `size-differs`. 기호 관문은 통과했습니다.
  - 진단(`scratch/p929/_q02diff.py`·`.out`, 판정과 따로): 두 객체는 앞 20 낱말과 뒤 8 낱말이 같습니다. `q02` 에서는 NSIG 검사 `bgu` 의 지연 칸에 `_uthread` 읽기 대신 `thread` 읽기가 들어가고, `uu_cursig = 0` 의 `_uthread` 읽기와 `clrb` 가 `if` 안의 두 명령이 되어 한 낱말이 늡니다. 곧 바이트는 `locr0` 대입 줄(조건 없는 `_uthread` 읽기, `uu_ar0` 읽기는 죽은 읽기로 지워짐)을 요구합니다. 929.2 의 예측과 같습니다.
  - M5 잔여 장부: `mach_process` 는 '탐침 지지(q01), 받아들이지 않음' 입니다(OBJECT_MATCH 2·CBI 2·탐침 지지 1). 221 집계는 그대로입니다.
- **독립 검증** `scratch/p929/verify929.py`(출력 `verify929.out`): **ALL OK 19/19**(출력 SHA `e6e1f8b8…`, 앞 검증기 사슬 포함):
  - 07·m68k 덮어쓰기·덮어쓰기 없음을 보았습니다. 두 스테이지의 글은 내용으로 줄을 찾아 스스로 만들었고, 걷으면 07 입니다. 명령 줄은 §811 d1 줄에서 스스로 만들었습니다. run 무결성·지문·stderr 0 B 도 확인했습니다.
  - 원본 행: `_ptrace` 가 [0xf0013acc, +608) 의 유일한 외부 텍스트 이름이고, `save` 는 시작에 하나, `uap->addr`(`[%l0+8]`) 읽기는 없습니다.
  - 두 객체의 절·기호를 스스로 읽었고, 미정의 다섯·COMMON 은 x86·m68k 객체에서 스스로 셈했습니다.
  - **재배치를 가리지 않고 모두 풀었습니다.** `q01` 의 `__text` 152 낱말 전부가 원본 낱말과 같습니다(재배치 20, 모두 외부: HI22 11·LO10 5·WDISP30 4). `q02` 는 612 B 라 맞을 수 없고, 기록의 지지 여부가 이 판단과 같습니다.
  - 자체 시험: 재배치 없는 낱말의 비트 하나, 외부 부름 대상 +4, `_active_u+4` LO10 덧셈값 +4(0x1dc → 0x1e0), HI22 덧셈값 +0x224(0x3c04cf → 0x3c04d0)가 모두 잡혔습니다.
  - 기록·도구 불변(§926·§927·§928 기록의 도구 SHA)·시험 출력·계획 접두도 확인했습니다.
  - 앞 검증기: `verify928` 하나를 돌렸습니다(사슬 전체). 돌리기 전에 얼린 사본 101 개(매니페스트 `d338da75…`)가 맞았고, `verify928` 은 ALL OK 19/19 로 검사 상태가 얼린 출력과 같습니다. sweep 출력 100 개도 FAIL 인 검사까지 검사 상태·끝 줄이 얼린 사본과 같습니다(예측한 뒤집힘 0 과 같음). 실행 뒤 사본은 `scratch/p929/sweep-after/`(101 개)에 있습니다.
- **한계**: SPARC 컴파일만 했습니다(링크·부팅 없음). 팔의 꼴(`#if sparc` 빈 팔 + `#else`, 주석)은 바이트가 정하지 못하며, 원본 바이트에서 작성한 것입니다(D024). 아직 07 에 반영하지 않았습니다.
- **사용자 결정 D236**(2026-11-21): "q01, SPARC 덮어쓰기 (Recommended)" — `07_kernel/v183.34/sparc/src/bsd/kern/mach_process.c`(= 07 + q01 팔, 208 줄).
- **다음**: 받아들임 §930 에서 다음을 합니다.
  - `stage_sparc.py` 의 `SPARC_C` 등록과 스테이지 관문을 둡니다(§928 꼴).
  - 출처(PROVENANCE·MODIFICATIONS·README)를 적습니다.
  - 전체 재컴파일(225 + `mach_process` = 226 객체)로 다른 225 객체가 파일째 그대로인지 확인합니다.
  - `verify929` 의 '공통·SPARC 덮어쓰기 없음' 검사는 덮어쓰기를 두면 실패하므로, 그 절에서 이름 붙인 허용으로 적습니다(얼린 검증기는 고치지 않음).
  - 그 뒤 M5 는 보류 둘(`kern_prot`·`ip_output`)만 남고, 다음은 M4 입니다.

## 930. M5-SPARC-112 — D236 반영: `mach_process.c` SPARC 덮어쓰기(§929 `q01`), 226 객체 전체 재컴파일(코딩 전 계획, 2026-11-21; 실기는 컴파일만, 07 본 트리 불변)

### 930.1 사실(python; `scratch/p930/_facts.out`, `_pred.out`)
- **D236**: `q01` 꼴을 SPARC 덮어쓰기 `07_kernel/v183.34/sparc/src/bsd/kern/mach_process.c` 에 둡니다. 07 본 파일·x86·m68k(§444 m68k 덮어쓰기)는 그대로입니다.
- **덮어쓰기 글**: §929 탐침 파일(`m5p929-q01-stage/src/bsd/kern/mach_process.c`, 208 줄, `218c9e4f…`)의 표지 `plan 929 (SPARC)` 여섯(169·170·173·191·192·195 행)을 `plan 930 (SPARC)` 로 바꾼 글입니다. 208 줄, SHA `124683f2…`, 07(202 줄, `a176c5d4…`)과의 차이는 +6/−0 입니다. 번호를 929 로 되돌리면 탐침 파일과 같습니다. 탐침 파일에는 다른 `plan 929` 글과 `plan 930` 글이 없습니다.
- **고지**: 07 `mach_process.c` 에는 CMU 고지(`Carnegie` 8 번)와 Berkeley 고지(`Regents` 1 번)가 있고, `Apple`·`APPLE` 은 없습니다. 팔 여섯 줄은 작성 줄(D024)입니다.
- **지금 상태**:
  - SPARC 덮어쓰기 파일 55, `SPARC_C` 36(마지막 928), `OVLFROM` 3.
  - 스테이지 `m3p928-stage`(매니페스트 `e5c6bbb8…`, 파일 891, `replaced` 61·`added` 9, 사전 검사 3, `test_stage` = `m3p925-stage`)에서 `mach_process.c` 는 07 본 파일이고, 바탕 `m3p809-stage` 에 있습니다. 그래서 덮어쓰기는 `replaced` 에 들어가 62·9 가 될 것입니다.
  - 관문 58(`m3p928/gates/gates.json`, 모두 참, `sparc928` 없음).
  - 덮어쓰기 파일과 차이 파일 `sparc-mach_process.diff` 는 아직 없습니다. DECISIONS 에는 D236 행이 이미 있습니다(§929.5, 240 줄).
- **§928 전체 run** `m3p928-cc`: RUN 448(컴파일 225, `-M` 223), EXPECT 225, 상태 448 모두 0. `V928__` 는 452 번(컴파일 225 + EXPECT 225 + 머리 주석 2)이고, `mach_process` 줄은 없습니다.
- **§929 탐침**: `m5p929-sparc-q01.cmd` 는 RUN 2·EXPECT 1(`P929q01__L2_140__mach_process.o`)이고, 객체는 사유 없는 OBJECT_MATCH 입니다(기록 `m5-sparc-ptrace-929-20261120.json`, `2720e543…`).
- **PROVENANCE**: 1334 줄. 07 행은 일곱 칸이고, 종류 `nextmach`, 판 NeXTMach URL·커밋 `f6bdb9c3…`, 원 경로 `mk-108.1/bsd/mach_process.c`, 고지 칸 "notices in the file (D013; license judgement is the user's); authored lines (D024)" 입니다. MODIFICATIONS 869 줄, README 60 줄(46 행 15,700 자, `mach_process` 글자 없음).
- **얼린 기준** `scratch/p930/p929-sweep/`(§929 검증기 출력 뒤, §929.5 문서 변경 전): `verify929.out`(ALL OK 19/19) + `scratch/p929/sweep-after/` 101 개 = 102 파일, 매니페스트 `scratch/p930/p929-sweep.MANIFEST.json`(`03f71fe8…`). 그 뒤 §929.5 에서 계획·DECISIONS(D236)·HANDOFF·STATUS 가 바뀌었고, 예측은 이 변경까지 포함합니다.
- **앞 검증기 예측**(술어를 읽어 세움; 지금 OK 인 관련 검사 190 종류는 `_pred.out`):
  - `verify811`(출력 넷): 덮어쓰기 파일마다 PROVENANCE 일곱 칸 한 행·파일 SHA·MODIFICATIONS 한 행을 요구하고, Darwin 표지가 없는 파일에는 "project text only"(`Apple`·`Carnegie` 없음)를 요구합니다(`verify811.py:14–21`·`:54–55`). 새 파일은 CMU 고지가 있으므로 `BAD 07_kernel/v183.34/sparc/src/bsd/kern/mach_process.c: project text only` 한 줄이 파일 차례대로 더해지고, 끝 줄은 `SOME BAD 81` → `SOME BAD 82` 입니다. 개수 글(`16 overlay files (56)`·'lines added')은 글만 바뀝니다.
  - `verify928`: 앞 검증기 검사(`verify928.py:494` 줄의 검사)가 811 출력을 `SOME BAD 81` 로 못 박으므로 거짓이 됩니다. 도구 검사(`:428–440`)는 §925 판 `stage_sparc.py` 에서 지워진 줄이 정확히 다섯(차례와 머리 글 고정)인지 묻습니다. 이 절은 §928 이 더한 줄만 고치므로 참으로 남을 것으로 봅니다. 다만 difflib 정렬에 기대므로, 고친 뒤 같은 셈을 scratch 에서 돌려 확인합니다(사본 모의: 지운 줄 다섯·머리 글 그대로, `_sim.out`). 기록 검사(`:372–385`)는 '기록의 도구 SHA = 지금 파일' 을 묻고 §928 기록 도구에 `stage_sparc.py` 가 있으므로 거짓이 됩니다. 그래서 19/19 → 17/19(기록·앞 검증기)로 예측합니다.
  - `verify929`: '07 … 공통·SPARC 덮어쓰기 없음'(`verify929.py:102`), 도구(`:370`; §928 기록 도구에 `stage_sparc.py`), 앞 검증기(`verify928` 이 바뀜)가 거짓이 되어 19/19 → 16/19 로 예측합니다.
  - 그 밖의 96 출력은 상태 열·끝 줄이 그대로로 예측합니다. `verify925` 의 도구·앞 검증기, `verify926` 의 '07…'·도구·앞 검증기, `verify927` 의 '07…'·앞 검증기 검사는 §928 뒤로 이미 거짓입니다(얼린 출력에서 확인). `verify927` 의 도구 검사는 참이고, §926·§927 기록 도구에 `stage_sparc.py` 가 없으므로 참으로 남습니다(`verify927.py:304–308`). §928 의 `stage_sparc.py` SHA 나 §928 기록을 참조하는 검증기는 `verify928`·`verify929` 둘뿐입니다(전수 grep). 문서 검사는 '보존본 접두 + 그 뒤 첫 행' 꼴이거나, README 는 "61 분할 줄, 46 행만 바뀜" 꼴입니다. 둘 다 §928 의 같은 종류 덧붙임에서 뒤집히지 않았습니다. 공용 디렉터리 훑기 12 곳(§929.1)은 새 이름(`m3p930-*`, `m5-sparc-ptrace-adopt-20261121.json`)에 걸리지 않습니다.
- **회귀의 시간 의존 기록**:
  - §928 반영 비교(`m5_sparc_vuadopt.py compare`)의 문서 검사는 이 절의 행만 읽습니다. 다만 `readme_ok` 는 README 전체에서 `sparc/src/vm/vm_unix.c` 가 한 번이기를 요구하므로(`m5_sparc_vuadopt.py:121`), 새 README 문장에는 그 글자를 넣지 않습니다. MODIFICATIONS 도 `vm_unix` 경로 수를 셉니다(`:293`). 입력 해시에는 문서가 없습니다(`:304–307`). 그래서 기록과 같을 것으로 예측합니다.
  - §929 비교(`m5_sparc_ptrace.py compare`)는 전역 조건에 '공통·SPARC 덮어쓰기 없음'(`no_sparc_overlay`)을 둡니다. 그래서 덮어쓰기를 두면 `global_ok` 가 거짓이 되고, 판정이 '무효' 로 바뀝니다. 실제 도구를 메모리 안에서 돌린 모의(`scratch/p930/_sim929.py`·`.out`; 덮어쓰기 경로에서만 `os.path.exists` 를 참으로)에서 바뀌는 잎은 19 개입니다: `summary` 의 `no_sparc_overlay`·`global_ok`·`expected`; `q01` 의 `status`·`gates_ok`·`supported` 와 새 `func_report._ptrace` 일곱 잎(크기·범위 608, `same`, `MATCH`, 차이 0); `q02` 의 `status`·`gates_ok`(`q02.supported` 는 원래 거짓이라 그대로); 잔여 장부의 `units.mach_process`·`supported_candidates` 와 `counts` 의 열쇠 둘. 이것은 이름 붙인 허용이며, 회귀 스크립트가 이 19 경로와 값을 맞댑니다.
  - §925 반영 비교의 여섯 잎 예외(§928.1)는 그대로입니다.

### 930.2 방법(§928 꼴; 반영 비교는 새 도구)
1. **07 기록**(D236 범위; PROVENANCE·MODIFICATIONS·README 는 고치기 전에 `scratch/p930/*.before930` 로 보존; DECISIONS 는 이 절에서 고치지 않음):
   - 새 파일 `07_kernel/v183.34/sparc/src/bsd/kern/mach_process.c` = `mp_build(07 본 글, 930)`. 차이 `06_reconstruction/evidence/sparc-mach_process.diff`(07 → 덮어쓰기, difflib, +6/−0).
   - PROVENANCE 끝 한 행(일곱 칸):
     - 종류 `nextmach`, 판 'NeXTMach URL 커밋, through 07_kernel/src/bsd/kern/mach_process.c (SHA-256 …); D013, D024, D236', 원 경로 `mk-108.1/bsd/mach_process.c`.
     - 고지 칸: 07 행 글 + 'the SPARC arms (plan 930) are authored from the original bytes (D024), no reference text'.
     - 바뀜 칸은 '2026-11-21 plan 930 (D236): …' 로 시작합니다. 팔 둘의 자리, 원본 근거(0xf0013acc–0xf0013d2c 는 `uap->addr` 를 읽지 않고 PT_STEP 재검사가 없음, SDK `psl.h` 에 `PSL_T` 없음), 참조 글 없음, §929 `q01`(`q02` 는 612 B 로 지지 안 됨), 차이 파일을 적고, 'file SHA-256 …' 으로 끝납니다.
     - 증거 칸: §929 기록, 반영 기록.
   - MODIFICATIONS 끝 한 행(덮어쓰기 경로를 백틱으로 한 번), `v183.34/README.md` 46 행 끝 한 문장(줄 수 그대로; `sparc/src/vm/vm_unix.c` 글자 없음; x86 은 07 본 파일, m68k 는 §444 덮어쓰기를 쓴다고 적음).
2. **`stage_sparc.py`**(§928 이 더한 줄만 고치고, §925 판에 있던 줄은 더 고치지 않음):
   - 등록: `SPARC_C['src/bsd/kern/mach_process.c'] = 930`(37 항목), 허용 계획에 930, 머리 설명에 Plan 930 문단.
   - 상수: `STAGE_928`·`STAGE_928_SHA`(`e5c6bbb8…`), `MP`, `MP_PROBE`(`m5p929-q01-stage`), `MP_PROBE_SHA`(`218c9e4f…`), `MP_MAIN_SHA`(`a176c5d4…`), `MP_POS = [169, 170, 173, 191, 192, 195]`.
   - `mp_marks(n)`·`mp_build(main_text, n)`: 07 SHA·202 줄·앵커(163·164·168·169·170·171·187·188·189·190 행)를 단정하고, 169–170 행과 188–189 행을 빈 팔의 `#else` 쪽에 둡니다. `vk_strip` 으로 걷으면 07 이어야 합니다.
   - `mp_restore`(= `mp_build(main, 930)` 일 때만 07 본 글)와 `mp_number_back`(표지 여섯의 자리·글이 정확하고 `plan 929` 글이 없을 때만 930 → 929).
   - `precheck_930`, 세 항목: `m3p928-stage`(매니페스트 SHA 고정)와 경로가 같고 내용은 `mach_process.c` 만 다름; 그 파일 = 다시 만든 글, 복원·표지 맞음; 되돌린 글 = §929 `q01` 탐침 파일(SHA 고정), 출처는 SPARC 덮어쓰기.
   - 사슬: 선택 사슬 둘 맨 앞에 `PLAN >= 930`, 관문 사슬에 `(928, STAGE_928) if PLAN >= 930`(관문 59, 새 이름 `sparc928`).
   - 시험(`test_stage_sparc.py`, §928 꼴): `test_mach_process_restore`·`test_precheck_930`. 표지 빈칸·지시문 바꿈·표지 더함·`plan 929` 글 끼움·`#else` 쪽 글 바꿈 음성; 앞 계획에서 `skip`, 930 에서 `sparc_c`; `precheck_930` 양성·음성(다른 파일 바뀜, 출처 다름, 얼린 탐침 파일 바뀜, 바탕 매니페스트 바뀜).
   - 고친 뒤 scratch 에서 `verify928` 도구 검사와 같은 셈(§925 판과의 difflib 지운 줄 다섯·머리 글, 시험 파일은 더하기만)을 돌려 그대로인지 확인합니다.
3. **스테이지** `m3p930-stage`, **관문** `08_build/artifacts/m3p930/gates/gates.json`: 이름 집합 = §928 의 58 + `sparc928`, 모두 참.
4. **명령** `m3p930-cc`(새 도구가 만듦): `m3p928-cc.cmd` 의 RUN·EXPECT 448·225 줄에서 출력 앞머리 `V928__` 만 `V930__` 로 바꾸고, 그 뒤에 §929 `q01` 의 `-M`·컴파일 줄(출력 `P929q01__` → `V930__`)을 붙입니다. RUN 450(컴파일 226, `-M` 224), EXPECT 226, 새 명령 번호 448·449. 도구가 토큰 같음을 단정하고, 주석 줄은 새로 씁니다(바탕의 `V928__` 452 번은 몸 450 + 주석 2). 상태는 450 줄이 차례대로 모두 0 이어야 합니다.
5. **실기** `scratch/p930/run930.sh`(§928 꼴): gnfsd 확인, LOCK 확인, 지문 앞 = `08_build/artifacts/m5p929/tools-post.txt`(`999e6571…`), run, 지문 뒤 = 앞.
6. **반영 비교** 새 도구 `10_tools/reconstruction/m5_sparc_mpadopt.py` `cmd`·`compare`(§928·§929 도구를 들이되 고치지 않음):
   - 전역: 07·이미지 SHA, 덮어쓰기 SHA = `mp_build` 글(복원·번호 되돌림 포함), 지문, 기록(§929·§928 반영·`q01` 객체) SHA.
   - 스테이지 매니페스트: `plan` 930, `base` = `m3p809-stage` 와 그 SHA, `overlays` 둘, `test_stage` = `m3p928-stage` 와 `e5c6bbb8…`, 사전 검사 셋 참, `replaced` 62·`added` 9, `replaced` 안에 한 번, 출처 SPARC 덮어쓰기, `m3p928-stage` 와 `mach_process.c` 만 다름.
   - 관문 이름 집합·모두 참. run 무결성(§928 의 검사).
   - **225 객체**: `m3p928-cc` 의 같은 단위 객체와 짝마다 파일째 같고, 공유 명령 0–447 의 상태·`.err`·`.out` 도 같아야 합니다.
   - **`mach_process`**: §929 판정 함수(`section_kind`·`symbol_gate`·`judge`)로 '지지'; §929 `q01` 객체와 **파일째 같음**(다르면 멈추고 차이를 밝힘); `-M` 출력·stderr 가 §929 `q01` run 과 같음.
   - 221 집계: §928 반영 기록의 집계 그대로(189/28/2/2). 잔여 장부: `kern_xxx`·`vm_unix`·`mach_process` OBJECT_MATCH, `kalloc`·`ns_timer` CBI(다섯 모두 받아들임).
   - 문서 검사(시간 무관, 이 절의 행만): PROVENANCE 의 덮어쓰기 행 = 이 행 하나; MODIFICATIONS 의 덮어쓰기 경로 한 번 + 이 행; README 61 분할 줄, 46 행에 이 문장 한 번, 덮어쓰기 경로 한 번; DECISIONS 의 D236 행 하나(사용자 확정, 덮어쓰기 경로, 선택 글); 차이 파일 재생성·+6/−0.
   - 기록 `09_validation/reconstruction/m5-sparc-ptrace-adopt-20261121.json`(두 번 같음).
7. **시험** `test_m5_sparc_mpadopt.py`(§928 꼴): 명령 대응(접두 틀림·`q01` 줄 틀림·차례 바뀜·EXPECT 빠짐), 상태 rc·색인, 출력 매니페스트, 관문 이름 빠짐·더함·거짓, README 문장 자리, 받아들임 조건(파일째 같음 요구).
8. **회귀** `scratch/p930/regress.py`(§928 꼴): §928 의 80 + §928 반영 비교 + §929 비교 = 82. 출력은 새 자리(`scratch/p930/re*.json`), rc 0 필수, 도구 칸 밖이 기록과 같아야 합니다. 도구 칸 차이는 `scratch/p928/re<plan>.json`(80 개; 없으면 기록)을 바탕으로 셈하고 `stage_sparc.py` 하나만 허용합니다. 예외 둘:
   - §925 반영 비교: §928 과 같은 여섯 잎.
   - §929 비교: 바뀌는 잎이 930.1 의 19 경로와 같고, 새 값이 모의 출력(`_sim929.out`)과 같아야 합니다(`no_sparc_overlay`·`global_ok`·`expected` 거짓, 두 `status` '`invalid`', `q01.func_report._ptrace` 는 `MATCH`).
9. **독립 검증** `scratch/p930/verify930.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음):
   - 07 본 트리 불변, 덮어쓰기를 07 에서 스스로 구성(= 탐침 파일, 번호만), 차이 파일 재생성.
   - 스테이지(= `m3p928-stage` 에서 그 파일만), 관문 이름 집합, 지문, run 무결성, 명령 줄을 스스로 만듦.
   - 225 짝과 공유 로그. `mach_process` 객체는 §929 검증기 꼴로 재배치를 모두 풀어 `__text` 152 낱말을 원본과 맞대고, `q01` 객체와 파일째 같음을 봅니다. 자체 시험을 둡니다.
   - 집계·잔여, 07 기록·D236 행, 기록 재현, 도구(바뀐 것은 `stage_sparc.py`·그 시험 둘뿐, 새 도구·시험 있음), 회귀 출력, 계획 접두.
   - 앞 검증기: `verify929` 하나를 돌립니다(사슬 전체). 돈 뒤 그 출력과 sweep 출력 101 개를, 얼린 기준(매니페스트 SHA 고정)에서 **검증기 안에서 스스로 다시 만든** 예측과 맞댑니다: 96 개는 상태 열·끝 줄이 같음; 811 넷은 정확히 그 BAD 한 줄이 더해지고 끝 줄 `SOME BAD 82`; `verify928` 은 기록·앞 검증기 둘만 FAIL(`FAILURES 17 / 19`); `verify929` 는 '07…'·도구·앞 검증기 셋만 FAIL(`FAILURES 16 / 19`). 그 밖의 뒤집힘이나 줄 수 차이는 실패로 둡니다.

### 930.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, DECISIONS 변경, x86·m68k 컴파일, 링크, 커밋, 보류 둘(`kern_prot`·`ip_output`), M4.
- 앞 도구(§928·§929 도구 포함)·앞 기록·앞 검증기는 고치지 않습니다. `stage_sparc.py` 와 그 시험만 고칩니다.

### 930.4 교차검토(codex, 코딩 전, 2026-11-21; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 6 건을 하나씩 열거나 다시 셈해 판정했습니다(`scratch/p930/_sim.py`·`.out`, `_sim929.py`·`.out`; 인용 줄은 열어 봄). 내 초안의 오류부터 적습니다.

내 오류:
1. `verify928` 을 18/19 로 예측했습니다. 기록 검사도 기록의 도구 SHA(`stage_sparc.py` 포함)를 묻으므로 17/19 가 맞습니다.
2. "`verify925`·`926`·`927` 의 도구 검사는 이미 거짓" 이라고 적었습니다. `verify927` 의 도구 검사는 참이고 참으로 남습니다.
3. §929 비교의 바뀌는 잎에 "두 후보의 `supported`" 를 넣었습니다. `q02.supported` 는 원래 거짓이라 바뀌지 않습니다. 모의로 19 잎을 셈해 고쳤습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | `verify928` 은 기록 검사도 거짓, 17/19; `verify929` 16/19, 811 넷 `SOME BAD 82`; `verify927` 도구 검사는 지금 참 | `verify928.py:372–385` 열람(`rec['tools']` 를 모두 지금 파일과 맞댐); 얼린 `verify927` 출력의 도구 줄 OK, `verify927.py:304–308` 열람; 전수 grep: `ca02c750`·§928 기록을 쓰는 검증기는 `verify928`·`verify929` 뿐 | ✅ 채택(내 오류 1·2) |
| 2 | 지운 줄 다섯은 그대로일 수 있으나 일반 보장은 아님; 구현 뒤 다시 셈하고, 시험은 더하기만 | 사본 모의(`_sim.out`): §925 판 대비 지운 줄 5·머리 글 일치, §928 판 대비 지운 줄은 고치려던 다섯뿐; `verify928.py:436` 열람(`not [l for l in tdiff if l[0] == '-']`) | ✅ 채택: 930.2 의 2 에 구현 뒤 셈과 시험 더하기만을 적음 |
| 3 | §929 비교의 바뀌는 잎 19, `q02.supported` 는 그대로 | `_sim929.py`(실제 도구, 덮어쓰기 경로에서만 `os.path.exists` 참) → 19 잎, `q02.supported` 없음 | ✅ 채택(내 오류 3) |
| 4 | 명령 450/226/224, EXPECT 226, 새 번호 448–449, 주석 따로 | `_facts.out`: `V928__` 452 = 몸 450 + 주석 2; §928 `adopt_lines` 꼴(`m5_sparc_vuadopt.py:88–100`) 열람 | ✅ 사실 확인(실제 셈은 도구 단정으로) |
| 5 | `replaced` 62·`added` 9 | `stage_sparc.py:2094` 열람(`(replaced if os.path.exists(q) else added)`), `_facts.out`: 바탕 `m3p809-stage` 에 `mach_process.c` 있음, §928 61·9 | ✅ 사실 확인 |
| 6 | 그 밖의 누락 없음; 초안 네 곳 고칠 것 | 초안 19·24·60·66 행 근처를 고침(위 오류 셋) | ✅ 채택 |

### 930.5 결과(2026-11-21; D236 반영: SPARC 덮어쓰기 `mach_process.c`, 226 객체 전체 재컴파일; 실기는 컴파일만, 07 본 트리 불변)
내 오류(먼저): 계획 단계의 오류 셋(`verify928` 예측 18/19, `verify927` 도구 검사 서술, §929 비교의 바뀌는 잎에 `q02.supported` 를 넣음)은 930.4 에 적고 코딩 전에 고쳤습니다. 코딩·실행 중 오류는 넷이고, 모두 실행·기록 전에 고쳤습니다.
1. `stage_sparc.py` 편집 스크립트(`scratch/p930/edit_stage.py`) 첫 글의 SHA 단정이 파일의 SHA 를 자기 자신과 맞대어 아무것도 묻지 않았습니다. 적용 전에 §928 기록의 SHA(`ca02c750…`) 전체 값으로 고쳤습니다.
2. 실기 스크립트를 §928 것에서 일괄 바꾸기로 만들 때 머리 주석의 "225 `m3p928-cc` objects" 가 `m3p930-cc` 로 바뀌었습니다. 실행 전에 주석을 바로잡았습니다(명령에는 영향 없음).
3. 회귀 스크립트에서 (가) 마지막 단정을 너무 넓게 써 작업 목록 파일 이름(`scratch/p925/regress.py`)에도 걸렸고, (나) §929 비교의 예측 잎 경로를 `_sim929.out` 글에서 공백·`/` 로 잘라 읽게 썼습니다. 열쇠 `probe invalid/invalid` 에 둘 다 들어 있어 잘못 읽힙니다. 실행 전에 (가) 단정을 바탕 출력 경로로 좁히고, (나) 기록과 모의 JSON 의 잎 차이를 스크립트 안에서 셈하도록(19 단정) 고쳤습니다.
4. 그 확인 중에 빠른 점검 한 줄을 잘못 짜 이름 오류로 멈췄습니다. 파일은 쓰지 않았고, 바로 뒤 직접 셈으로 19 잎을 확인했습니다.
- **07 기록**(D236; 고치기 전 보존본 `scratch/p930/*.before930`, 쓴 스크립트 `scratch/p930/write930.py`):
  - 새 파일 `07_kernel/v183.34/sparc/src/bsd/kern/mach_process.c`(208 줄, SHA `124683f2…`): 07 본 파일의 PC 쓰기(169–170 행)와 `PSL_T` 쓰기(188–189 행)를 빈 `#if sparc` 팔의 `#else` 쪽에 둔 것으로, 표지 `plan 930 (SPARC)` 여섯 줄입니다. 번호를 929 로 되돌리면 §929 `q01` 탐침 파일(`218c9e4f…`)과 바이트째 같습니다.
  - 차이 `06_reconstruction/evidence/sparc-mach_process.diff`(+6/−0, `bd3f1651…`).
  - PROVENANCE 끝 한 행(1334 → 1335 줄; 종류 `nextmach`, 07 행과 같음), MODIFICATIONS 끝 한 행(869 → 870 줄), `v183.34/README.md` 46 행 끝 한 문장(60 줄 그대로; `vm_unix` 경로는 여전히 한 번). DECISIONS 는 고치지 않았습니다(D236 은 §929.5).
- **도구**:
  - `stage_sparc.py`(3313 → 3400 줄): `SPARC_C['src/bsd/kern/mach_process.c'] = 930`(37 항목), 상수 `STAGE_928`·`STAGE_928_SHA`·`MP*`, `mp_marks`·`mp_build`·`mp_restore`·`mp_number_back`·`precheck_930`, 선택 사슬 둘의 `PLAN >= 930`, 관문 사슬 `(928, STAGE_928)`, 허용 계획 930, 머리 설명 한 문단. 편집은 먼저 scratch 사본에 적용해 모의했고(`_sim.out`), 실제 파일은 그 사본과 바이트째 같습니다. §928 판 대비 지운 줄은 §928 줄 다섯뿐이고, §925 판 대비 지운 줄도 `verify928` 이 묻는 다섯 그대로입니다(`_v928tools.out`).
  - `test_stage_sparc.py`: `test_mach_process_restore`·`test_precheck_930` 을 더했습니다(지운 줄 0). 68 시험 모두 통과입니다(`scratch/p930/test_stage_sparc.out`).
  - 새 도구 `m5_sparc_mpadopt.py`(`cmd`·`compare`)와 `test_m5_sparc_mpadopt.py`(6 시험 통과, `scratch/p930/test_mpadopt.out`). §926·§928·§929 도구는 가져다 쓰기만 했습니다.
- **스테이지** `08_build/runs/tools/m3p930-stage`(매니페스트 `d8dbc661…`): 파일 891, `replaced` 62·`added` 9, 사전 검사 3/3. `m3p928-stage` 와는 `mach_process.c` 하나만 다르고, 그 출처는 SPARC 덮어쓰기입니다.
- **관문** `08_build/artifacts/m3p930/gates/gates.json`(`99605de7…`): 59 개 모두 참입니다. 새 이름은 `sparc928` 하나이고 `m3p928-stage` 매니페스트를 재현합니다. 그 밖의 항목은 §928 과 같습니다(`g1` 은 스테이지 이름만 다름).
- **실기**(`scratch/p930/run930.sh`, 출력 `run930.out`): `m3p930-cc` 450 명령이 모두 0 이고 게시되었습니다(1127 파일). 지문은 앞 = 뒤 = §929 뒤(`999e6571…`)입니다. 실행 전 호스트 gnfsd 는 CPU 0.0 %, UDP 2049 Recv-Q 0 이었습니다.
- **판정**(기록 `09_validation/reconstruction/m5-sparc-ptrace-adopt-20261121.json`, SHA `925be63c…`, 두 번 돌려 바이트째 같음): **받아들임**.
  - `mach_process`: 사유 없는 `OBJECT_MATCH`(`__text` 608 B, 0xf0013acc), `_ptrace` `MATCH`, 기호 관문 통과. §929 `q01` 객체(`4feb6de6…`)와 파일째 같고, `-M` 출력과 stderr(0 B)도 `q01` run 과 같습니다.
  - 225 객체(221 + `kalloc`·`ns_timer`·`kern_xxx`·`vm_unix`)는 `m3p928-cc` 와 짝마다 파일째 같습니다. 공유 명령 0–447 의 상태와 `.err`·`.out` 도 같습니다.
  - 221 집계는 그대로 189/28/2/2 입니다. **M5 잔여 다섯을 모두 받아들였습니다**: OBJECT_MATCH 3(`kern_xxx`·`vm_unix`·`mach_process`), CODE+BSS_INFERRED 2(`kalloc`·`ns_timer`).
- **회귀**(`scratch/p930/regress.py`, 출력 `regress.out`): 82 일 모두 OK 입니다. 도구 칸 차이는 `stage_sparc.py` 하나뿐입니다. §928 반영 비교는 도구 칸 밖이 기록과 같습니다. 이름 붙인 예외 둘도 예측대로입니다. §925 반영 비교는 여섯 잎만 다르고, §929 비교는 덮어쓰기가 생겨 '무효' 가 된 19 잎만 다르며 그 값은 메모리 모의(`_sim929.json`)와 같습니다.
- **독립 검증** `scratch/p930/verify930.py`(출력 `verify930.out`): **ALL OK 18/18**(출력 SHA `30d61615…`, 앞 검증기 사슬 포함, 약 3 시간 반):
  - 덮어쓰기를 07 에서 내용으로 스스로 만들고(번호 929 로 만든 글 = 탐침 파일), 차이 파일을 다시 만들었습니다. 스테이지·관문·명령 줄도 스스로 맞댔습니다.
  - run 무결성과 지문, 225 짝과 공유 로그를 확인했습니다. `mach_process` 객체는 재배치 20 개(모두 외부)를 모두 풀어 `__text` 152 낱말이 원본과 같음을 다시 보았습니다(자체 시험 포함).
  - 기록·07 기록 넷·도구(§928 판 대비 지운 줄은 다섯, §925 판 대비도 다섯; 시험 파일은 더하기만)·계획·회귀를 확인했습니다.
  - 앞 검증기: `verify929` 하나를 돌렸습니다(사슬 전체). 돌리기 전에 얼린 사본 102 개(매니페스트 `03f71fe8…`)가 맞았고, 그에서 검증기 안에서 세운 예측과 정확히 같았습니다. 96 출력은 검사 상태·이름·끝 줄이 같습니다. 811 출력 넷은 `mach_process` 의 "project text only" BAD 한 줄만 더해 `SOME BAD 82`·`BAD 30` 입니다. 뒤집힘은 둘뿐입니다: `verify928` FAILURES 17/19(기록·앞 검증기), `verify929` FAILURES 16/19(덮어쓰기 없음·도구·앞 검증기). 모두 이 절이 바꾼 것(덮어쓰기, `stage_sparc.py`)을 묻는 검사이고, 930.4 에서 고친 예측과 같습니다. 실행 뒤 사본은 `scratch/p930/sweep-after/`(102 개)에 있습니다.
- **한계**: SPARC 컴파일만 했습니다(링크·부팅 없음). 팔의 꼴(`#if sparc` 빈 팔 + `#else`, 주석)은 바이트가 정하지 못하며, 원본 바이트에서 작성한 것입니다(D024).
- **다음**: M5 는 보류 둘(`kern_prot` D231·`ip_output`)만 남습니다. 다음은 M4(기계 의존부: 시작·`locore` 구간부터)이고, 그 첫 절은 범위 조사와 차례 계획입니다.

## 931. M4-SPARC-1 — SPARC 기계 의존부(M4)·DriverKit/ObjC(M6) 범위 조사와 차례 계획(코딩 전 계획, 2026-11-21; 조사만, 07·도구 불변, 실기 없음)

### 931.1 사실(python; `scratch/p931/_gaps.out`, `_gap1.out`, `_strings.out`, `_strings2.out`, `_sccs.out`, `_sccs_owner.out`, `_prelim.out`)
- **M5 끝 뒤의 남은 텍스트**: 원본 `__text` 993,944 B 가운데 받아들인 바이트가 557,064 B(56.0 %), 보류 둘(`kern_prot`·`ip_output`)과 그 꼬리가 9,016 B, §919 의 M4·M6 빈 구간 다섯이 427,864 B 입니다(§929 진척 셈, `scratch/p929/_progress.out`).
  - 앞 구간 0xf0002000–0xf000885c(26,716 B): 트랩 표·시작(`_scb`·`_start`), 트랩·창 처리(`sys_trap`·`sys_rtt`·`_flush_windows` 등), libc 문자열 함수, 64 비트 도우미(`__lshldi3` 등), millicode(`.mul`·`.udiv`·`.div` 등). M2 행 30(후보 25·미배정 5), 입구 83(함수 76·자료 이름 6·트랩 표 1).
  - 0xf008c328–0xf00936ac(29,572 B): DriverKit(`driverkit/*.m`, `driverServerServer.c`). M2 행 17.
  - 0xf0094288–0xf00c5f30(203,944 B): 기계 의존 C(`pmap`·`pcb`·`intr`·`machine_clock`·`machdep`·`trap` 등의 x86/m68k 대응 키)와 SPARC ObjC 장치 모듈(`bsd/dev/sparc/kmDevice.m` 등 ObjC 행 17)이 섞임. M2 행 157(후보 106·미배정 51), 함수 입구 1,181.
  - 0xf00c625c–0xf00e03f0(106,900 B): `driverkit/libDriver/*`. M2 행 42.
  - 0xf00e4e24–0xf00f3b60(60,732 B): SPARC DriverKit ObjC(`sparc/IOSPARCDirectDevice.m` 등)와 ObjC 런타임. M2 행 19.
- **어림 분류**(`_prelim.py`, 행 단위라 경계가 겹침; 정확한 셈은 931.2 의 기록): M4 행 157(약 194,460–206,392 B, 함수 1,040), M6 행 108(약 224,192–235,292 B, 함수 1,542).
- **참조 글**: `01_resources` 에 SPARC 커널 기계 의존부 소스는 없습니다(디렉터리·파일 이름 검색). 있는 것은 SPARC SDK 머리 사본(`08_build/artifacts/m0p792/sdk-sparc`, 45 파일)과 Darwin `objc/objc-msg-sparc.s`(M6 런타임 후보)뿐입니다. 4.4BSD-Lite 사본은 `sys/vm` 다섯 파일뿐입니다.
- **원본의 출처 흔적**:
  - ObjC 모듈 표의 절대 경로(`__OBJC,__class_names`): `machdep/sparc/swapgeneric.m`, `bsd/dev/sparc/{km,kmDevice,kmGraphics,EventSrcPCKeyboard,EventSrcPCPointer,PCPointer,SUNMouse,TYPE5Keyboard}.m`, `driverkit/sparc/{SPARCKernBus,SPARCKernDeviceDescription,autoconf_sparc}.m` 등 23 개(접두 `/private/Net/seaport/release/.sources/Sources6/mk_proj/mk-183.34/`). 상대 이름 50 개는 libDriver·ObjC 런타임 모듈입니다(파일 이름꼴 문자열 84 = 절대 23 + `__OBJC` 상대 50 + `__data` 의 SCCS C 이름 11).
  - SCCS 문자열 14 개(`_sccs.out`; `__DATA,__data` 12·`__TEXT,__const` 2): **Sun Microsystems 출처 10 개** — `strncat.c 1.5 88/02/08 SMI`, `fillsysinfo.c 1.60 94/01/03 SMI`, `in_cksum.c 5.9 89/08/31 Copyr 1983 Sun Micro`, `kern_softint.c 1.10 91/06/28 Copyr 1985 Sun Micro`, `mb_machdep.c 1.37 93/08/04 SMI`, `clock.c 2.19 93/06/25 SMI`, `div.c 1.11 92/07/21 SMI`, `scsi_control.c 1.2 89/03/24 SMI`, `scsi_transport.c 1.2 89/03/24 SMI`, `fbutil.c 1.1 88/09/20 SMI`. 그 밖에 `trap.c 2.69 93/06/30`(표지 없음), 버클리 고지 1(이상 `__data`), libDriver·objc 빌드 표지 2(`__TEXT,__const`).
  - Sun 출처 열과 `trap.c` 는 `__data` 의 기계 의존부 자리(M2 자료 지도의 `locore`·`pmap`·`trap`·`conf`·`kmDevice` 이웃, `_sccs_owner.out`)에 있습니다. 자료 지도의 주인은 토큰 근거이지 바이트 소유가 아니므로, 파일→텍스트 범위는 이 절에서 정하지 않습니다.
  - 곧 SPARC M4 의 상당 부분은 Sun(SunOS/Solaris) 소스 계보로 보입니다. SCCS 문자열은 귀속의 단서일 뿐, 파일→텍스트 범위나 적용 라이선스를 정하지 않습니다. 그 글은 우리에게 없고, 받을 수 있는 공개 사본도 확인하지 않았습니다. D013 의 허용은 NeXTMach 글에 대한 것이며 Sun 글에 대한 것이 아닙니다.
- **라이브러리와 같은 코드**(M2 `sparc-libs-compare.tsv`, §801): 399 항목 가운데 `System.sparc` 와 바이트째 같은 것(EQUAL) 40(합 7,652 B), 앞 구간에서 13(`_memcmp`·`_memset`·`_memcpy`·`_strlen`·`_strcpy`·`_strncpy`·`_strcmp`·`_strncmp`·`_bcmp`·`_ffs`·`_abs`·`.udiv`·`.urem`). 원본에만 있는 것(IMAGE_ONLY) 13(`.mul`·`.stret*`·`__ip_*`·`multiply_check` 등).
- **기대는 관계**(원본 바이트의 직접 `call`, `_codex_chk.out`): `__ffsdi2` → `_ffs`; `.udiv`·`.urem` 은 몸을 함께 쓰는 입구 조각입니다(§801). 콘솔 출력은 `_cnputc` → `_kmputc` → `_objc_msgSend` 로, M6(ObjC `km`) 없이는 부팅 시험에 이르지 못합니다(정적 부름; 모든 부팅 경로의 실행을 뜻하지는 않음).
- **libcc 구성원**(§801, `sparc-libs-compare.tsv` 의 `libcc_l1_a`·`_b`, `_libcc.out`): 앞 구간의 64 비트 도우미 가운데 `__ffsdi2` 만 실기 `libcc.a` SPARC 구성원과 L1 OBJECT_MATCH 이고, 나머지 열셋은 NOT_MATCH(또는 같은 이름 구성원 없음)입니다. 곧 `__ffsdi2` 는 x86 D051 처럼 링크가 대는 쪽 후보이고, 나머지는 커널 글이 필요합니다(m68k D145 와 같은 처지).
- **millicode**(M0, §790.1 표): `.div`·`.udiv`·`.mul`·`.rem`·`.stret*` 는 원본 `__text` 에 있고, 실기 `/lib/libcc.a` 의 SPARC 구성원은 `.udiv`·`.umul` 을 미정의로 참조할 뿐 정의하지 않습니다. 그래서 커널 글로 만들어야 할 대상입니다(출처는 판정하지 않음).
- **선례**: m68k M4 는 첫 절(§495) 뒤에 머리가 단순한 C(`checksum_16`·`dkbad`·`ufs_machdep`, §497)부터 했고, 어셈블리는 그 뒤(`libc.s`, §511)였습니다. 다만 m68k 는 NeXTMach 의 m68k 글이 있었습니다. m68k 64 비트 도우미는 참고 글 없이 원본 바이트만으로 썼습니다(D145).
- **07 의 후보 글**: 앞 구간 후보 키의 x86 `machdep/i386/libc/*.c` 와 m68k `machdep/m68k/*di3.c`·`libc.s` 는 07 에 있습니다(`_gap1.out`). 이들은 SPARC 꼴이 아닐 수 있으며, M5 처럼 후보로만 씁니다.

### 931.2 방법(조사만; 새 조사 스크립트 `scratch/p931/scope.py`, 프로젝트 도구는 고치지 않음)
1. **기록** `09_validation/reconstruction/m4-sparc-scope-931-20261121.json`(두 번 만들어 바이트째 같음):
   - 다섯 빈 구간의 M2 행마다: id·종류·경계(아래·위)·바이트(최소·최대)·키·함수 이름, 라이브러리 비교 갈래(EQUAL/DIFFERS/CALL_NAMES/IMAGE_ONLY), ObjC 모듈 행이면 그 경로.
   - **세는 단위**: M2 함수표(`sparc-functions.tsv`)의 입구 가운데 주소가 다섯 빈 구간(명시한 [시작, 끝) 다섯) 안에 있는 것. 구간 [입구, 끝) 은 표를 만든 도구가 끝을 '다음 입구' 로 정하므로(`m2_sparc_functions.py:228`) 빈틈없이 이어집니다. 그래서 바이트 셈은 범위 장부일 뿐 코드 덮음의 증거가 아닙니다. 구간은 빈 구간 끝에서 자르고, 같은 바이트를 두 번 세지 않습니다(입구 주소는 하나씩, 별칭은 이름으로만 둠).
   - **분류 규칙(실행 전 고정)**: 입구의 주인 행 키를 `|` 갈래마다 나눠, 갈래가 `objc:`·`driverkit/`·`objc-runtime/` 으로 시작하거나 `.m` 으로 끝나면 M6, 그 밖의 소스 경로면 M4 로 봅니다. 갈래가 한 갈래로 모이면 그 분류, 둘로 갈리면 '모호' 로 따로 셉니다(차례로 고르지 않음). 키가 `unmapped` 이거나 주인이 `window-after-*`(33 입구)이면 자리 기본값(구간 1·3 은 M4, 2·4·5 는 M6)을 주고 '자리 기본' 으로 표시합니다. 경계 없는 자료 주인 행 20 은 자리를 정하지 않고 텍스트 셈에서 뺍니다. 보류 둘과 그 꼬리, 받아들인 객체는 다섯 구간 밖이라 셈에 들지 않습니다.
   - 입구 종류(함수·자료 이름·트랩 표)와 `confirmed`/`unconfirmed` 를 따로 셉니다(`confirmed` 도 §804 의 고정 입구·흐름 모형 아래의 판정임).
   - 앞 구간의 잎 함수마다 직접 `call` 대상(원본 바이트)을 적어, 단위의 기대는 닫힘을 셉니다.
   - 출처 흔적: SCCS 14(주소·절·글·자료 지도 앞뒤 주인), ObjC 모듈 경로(절대 23·상대), 그 모듈 행의 텍스트 범위(§919 기록).
   - 07 후보: 행 키의 x86·m68k·덮어쓰기 파일이 07 에 있는지.
   - 입력 해시(원본, §919 기록, M2 TSV 넷, 스크립트).
2. **독립 검증** `scratch/p931/verify931.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음): 원본 Mach-O 를 스스로 읽어 절·문자열·SCCS·ObjC 경로를 다시 셈하고, TSV 를 스스로 읽어 분류·바이트·함수 수를 다시 셉니다. 기록과 맞대고, 빈 구간 다섯의 합 427,864 B 와 §919 기록을 맞댑니다.
3. **차례 제안**(기록에 적고, 사용자 결정으로 정함):
   - **M4-a(먼저, 권장)**: 앞 구간의 잎 코드 — libc 문자열 함수·64 비트 도우미·millicode. 작고 기대는 닫힘이 짧아(기록에 적음) L1 로 하나씩 맞출 수 있습니다. `System.sparc` 와 같은 13 은 어셈블리 글을 원본 바이트에서 작성(D024)하고, 다른 것은 x86 C·m68k C 를 후보로 탐침합니다.
   - **M4-b**: 트랩 표·시작·트랩/창 처리(`sparc-000`·`sparc-001`, 0xf0002000–0xf0005248, 12,872 B). 어셈블리를 원본 바이트에서 작성합니다.
   - **M4-c**: 가운데 구간의 기계 의존 C. x86/m68k 대응 키가 있는 것(`pmap`·`pcb`·`machdep`·`intr`·`machine_clock` 등)부터, 그다음 Sun 계보 파일(`trap.c`·`clock.c`·`mb_machdep.c`·`fillsysinfo.c`·`kern_softint.c`·`in_cksum.c`·`div.c`·`fbutil.c`·`scsi_*` 등).
   - M6 은 M4 뒤(§790.3 의 6, x86 ObjC 응용). 다만 콘솔(`km`, ObjC)은 부팅 시험 전에 있어야 하므로, M7·M8 앞의 이정표로 둡니다.
4. **사용자 결정 요청**(이 절 끝):
   - D237 — Sun 계보로 보이는 SPARC 기계 의존부의 글 근거(기본 방침; 단위마다 다르게 할 일이 생기면 그때 따로 결정):
     - (가) 원본 바이트에서 작성(D024; m68k D145 선례). 파일 이름은 원본 흔적(SCCS·ObjC 경로)을 따르고, 출처 칸에 '계보 단서: 원본 SCCS …(Sun), 참조 글 없음, 원본 바이트에서 작성' 을 적음 — 권장.
     - (나) 공개 사본(예: 4.4BSD-Lite `sys/sparc`, OpenSolaris)의 수집을 검토함(새 자료 수집과 라이선스 판단은 사용자, 채택은 원본 바이트로만).
     - (다) Sun 계보로 보이는 파일은 보류하고 나머지 M4 부터.
   - D238 — M4 의 첫 단위(구체 함수와 기대는 닫힘은 기록에서 셈):
     - (가) 64 비트 도우미 묶음(`__negdi2`·`__lshldi3`·`__lshrdi3`·`__ashldi3`·`__ashrdi3`·`__muldi3`·`__udivmoddi4`·`__divdi3`·`__moddi3`·`__umoddi3`·`__udivdi3`·`__cmpdi2`·`__ucmpdi2` 열셋; m68k D145 꼴, 07 의 m68k C 다섯이 후보; `__ffsdi2` 는 libcc 구성원 후보라 뺌) — 권장.
     - (나) x86 libc C 후보가 있는 문자열 함수(`_index`·`_strcat`·`_strrchr`·`_strchr`·`_memchr`·`_strncat`).
     - (다) `System.sparc` 와 같은 어셈블리 13(millicode 조각 포함).
     - (라) 트랩 표·시작(`sparc-000`·`sparc-001`).

### 931.3 하지 않는 것
- 07·덮어쓰기·도구 변경, 컴파일·실기, 새 자료 수집, 커밋. 파일→텍스트 범위 판정(자료 지도 주인은 근거로만 적음). 라이선스 판단(사용자).

### 931.4 교차검토(codex, 코딩 전, 2026-11-21; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 5 건을 하나씩 열거나 다시 셈해 판정했습니다(`scratch/p931/_codex_chk.py`·`.out`, `_libcc.out`). 내 초안의 오류부터 적습니다.

내 오류:
1. 라이브러리 비교표를 400 항목으로 적었습니다. 자료 행은 399 입니다.
2. 앞 구간 '함수 입구 83' 은 함수 76·자료 이름 6·트랩 표 1 입니다.
3. SCCS 14 를 모두 `__data` 에 있는 듯 적었습니다. 둘(libDriver·objc 빌드 표지)은 `__TEXT,__const` 입니다.
4. 예비 분류(`_prelim.py`)는 행 경계로 골라, 주인이 `window-after-*` 인 입구 33 을 빠뜨렸고, 경계가 구간에 걸친 `sparc-029`(첫 함수는 구간 끝 0xf000885c)의 세 함수를 넣었습니다. 기록은 입구 주소로 고르도록 931.2 를 고쳤습니다.
5. 첫 단위 후보 (가)에 `__ffsdi2` 를 넣었습니다. libcc 구성원과 OBJECT_MATCH 이므로 링크 쪽 후보로 뺐습니다(codex 가 아니라 이 판정 중 내 확인에서 나옴).

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 수치 대부분 재현; 비교표 399 행, 입구 83 = 함수 76·자료 6·트랩 표 1, SCCS 둘은 `__const` | `_codex_chk.out`(399; `cls` 셈 76/6/1), `_sccs.out` 열람(`__DATA,__data` 12·`__TEXT,__const` 2) | ✅ 채택(내 오류 1–3) |
| 2 | 행 경계가 아니라 입구 주소로 고르고, `window-after-*` 33 을 다루고, `|` 갈래를 나누고, 경계 없는 자료 행 20 은 뺄 것 | `_codex_chk.out`: 빈 구간 안 입구 2,612 가운데 `window-after` 주인 33; `_gap1.out` 의 `sparc-029` 경계와 `sparc-functions.tsv` 의 `_rpause` 입구 0xf000885c; `_prelim.out` 의 빈 경계 칸 20 | ✅ 채택(내 오류 4): 931.2 의 세는 단위·분류 규칙을 다시 씀 |
| 3 | 함수 구간 끝 = 다음 입구라 빈틈 0 은 만듦새의 결과; 범위 장부일 뿐 | `m2_sparc_functions.py:228` 열람(`ends = {e: (E[k + 1] …)}`), `_codex_chk.out`: 5,077 입구 모두 끝 = 다음 입구, 빈 끝 0 | ✅ 채택: 931.2 에 적음 |
| 4 | 차례 비교에 기대는 관계가 빠짐(`__ffsdi2`→`_ffs`, `.udiv`·`.urem` 조각, 콘솔 → ObjC), m68k 는 단순 C 부터, M0 millicode 사실을 옮길 것 | `_codex_chk.out`(`__ffsdi2` → `_ffs` ×2, `_cnputc` → `_kmputc` → `_objc_msgSend`); §495–§511 색인(계획 641–657 행), §790.1 millicode 행(계획 1105 행 근처) 열람 | ✅ 채택: 931.1 에 기대는 관계·millicode·선례, 931.2 에 콘솔 이정표 |
| 5 | D237 은 방침과 차례가 섞임; D238 은 구체 단위로; SCCS 는 단서일 뿐; D013 은 Sun 글에 미치지 않음; D145 선례 | `DECISIONS.md:28`(D024)·`:149`(D145) 열람 | ✅ 채택: D237 을 기본 방침으로, D238 을 구체 함수 묶음으로 다시 씀; 사실 문장 둘을 931.1 에 넣음 |

### 931.5 결과(2026-11-21; 조사만, 07·도구 불변, 실기 없음)
내 오류(먼저): 계획 단계의 오류 다섯(비교표 행 수, 입구 종류, SCCS 절, 예비 분류의 고르기, `__ffsdi2` 를 첫 단위 후보에 넣음)은 931.4 에 적고 코딩 전에 고쳤습니다. 코딩·실행 중 오류는 하나였습니다. 독립 검증기 초안의 자체 시험 식에 늘 참인 군더더기 식 둘을 넣었고, 실행 전에 지워 실제 비교만 남겼습니다.
- **기록** `09_validation/reconstruction/m4-sparc-scope-931-20261121.json`(SHA `2f64660b…`, 조사 스크립트 `scratch/p931/scope.py`, 두 번 돌려 바이트째 같음):
  - 원본 `__text` 993,944 B = 받아들임 557,064 + 보류 9,016 + 빈 구간 다섯 427,864 B.
  - 빈 구간 안의 입구 2,612(구간을 빈틈없이 덮음; 표의 끝이 '다음 입구' 라 만듦새의 결과): **M4 198,596 B(입구 1,049)**, **M6 219,116 B(입구 1,526)**, **모호 10,152 B(입구 37)**. 자리 기본값을 받은 입구 847(그 가운데 주인이 `window-after-*` 인 것 33).
  - 구간별: 앞 구간 26,716 B 는 모두 M4, 가운데 구간 203,944 B 는 M4 171,880·M6 27,476·모호 4,588, 나머지 셋은 M6(둘째 구간에 모호 5,564).
  - 모호 행 여섯(`sparc-246`·`247`·`333`·`363`·`365`·`374`)은 x86 키가 ObjC(`.m`), m68k 키가 C 인 것들입니다(`SCSIDiskKern|sd`·`SCSIGenericKern|sg`·`swapgeneric`·`km`·`kmDevice|km`). 원본 ObjC 모듈 표에 `machdep/sparc/swapgeneric.m`·`bsd/dev/sparc/km.m`·`kmDevice.m` 이 있으므로 SPARC 에서는 ObjC(M6)로 보입니다. 다만 규칙을 실행 전에 고정했으므로 기록에는 '모호' 로 두고, 그 단위의 절에서 정합니다.
  - 출처 흔적: SCCS 14(Sun 10), ObjC 모듈 이름(절대 23·상대 50), 앞 구간 함수마다의 직접 부름, 07 후보 파일, 라이브러리 비교(399 행, EQUAL 40·7,652 B, 앞 구간 13; libcc 구성원 OBJECT_MATCH 는 `__ffsdi2` 하나).
- **독립 검증** `scratch/p931/verify931.py`(출력 `verify931.out`): **ALL OK 9/9**. 원본 Mach-O·TSV 를 스스로 읽고 분류 규칙을 따로 짜서 바이트·입구·모호 행을 다시 셈했고, SCCS·ObjC 이름·부름(`__ffsdi2`→`_ffs`, `_cnputc`→`_kmputc`→`_objc_msgSend`)·라이브러리 셈을 다시 보았습니다. 자체 시험(자리 기본값을 뒤집으면 셈이 달라짐), 07·§930 도구·덮어쓰기 불변, 계획 접두도 확인했습니다. 07·도구를 바꾸지 않았으므로 앞 검증기 사슬은 돌리지 않았습니다(§919 조사 절의 선례).
- **사용자 결정 D237**(2026-11-21): "원본 바이트에서 작성 (Recommended)" — Sun 계보로 보이는 SPARC 기계 의존부는 원본 바이트에서 작성합니다(D024; D145 선례). 파일 이름은 원본 흔적(SCCS·ObjC 경로)을 따르고, 출처 칸에 '계보 단서: 원본 SCCS …(Sun), 참조 글 없음, 원본 바이트에서 작성' 을 적습니다. 라이선스 판단은 사용자 몫입니다. 단위마다 다른 근거가 필요하면 그때 따로 결정합니다.
- **사용자 결정 D238**(2026-11-21): "libc 문자열 함수 6" — M4 의 첫 단위는 `_index`·`_strcat`·`_strrchr`·`_strchr`·`_memchr`·`_strncat`(앞 구간 0xf0005248–0xf0005f48 안의 여섯 행, x86 07 `machdep/i386/libc/*.c` 가 후보; `System.sparc` 와는 바이트가 다름).
- **한계**: 범위 장부일 뿐 경계·바이트 같음의 판정이 아닙니다. 분류는 M2 키나 자리에서 온 것이고, SCCS 는 귀속의 단서입니다. 공개 사본의 유무·라이선스는 확인하지 않았습니다.
- **다음**: §932 에서 D238 의 여섯을 탐침합니다. x86 07 C 를 SPARC 로 그대로 컴파일해 L1 판정을 먼저 보고(M5 꼴), 맞지 않는 것은 원본 바이트에서 차이를 진단합니다.

## 932. M4-SPARC-2 — D238 첫 단위 libc 문자열 함수 여섯의 탐침: x86 07 C 를 SPARC 로 두 깃발 묶음에서 컴파일(코딩 전 계획, 2026-11-21; 07 변경 없음, 스테이지 그대로, 실기는 컴파일만)

### 932.1 사실(python; `scratch/p932/_facts.out`, `_facts2.out`)
- **원본 여섯**(원본 기호표, 다음 기호까지; 모두 `save %sp,-0x68,%sp`(`0x9de3bf98`)로 시작하는 프레임 있는 잎 함수, `call`·`sethi` 없음):
  - `_index` 0xf0005248 48 B → `_strcat` 0xf0005278 80 B → `_strrchr` 0xf00052c8 52 B → `_strchr` 0xf00052fc 48 B(다음 `__negdi2`).
  - `_memchr` 0xf0005ea4 68 B → `_strncat` 0xf0005ee8 96 B(다음 `_abs`).
  - 원본에는 STABS 가 없습니다(디버그 기호 0). 그래서 소스 경로는 바이트로 알 수 없습니다.
- **`strncat` 의 자료**: 원본 `__data` 0xf010a7a0 에 Sun SCCS 문자열 `@(#)strncat.c 1.5 88/02/08 SMI`(30 자, NUL 은 0xf010a7be)가 있고, 그 뒤는 0xf010a7d2 까지 0, 0xf010a7d3 은 `0x04` 입니다(`init_main` 자료 지도 첫 표지 0xf010a7d0). 문자열의 이름은 출처 단서일 뿐 원본 객체의 자료 경계를 정하지 않습니다. x86 `strncat.c` 에는 이 문자열이 없습니다. 그래서 텍스트가 맞더라도 원본 `strncat` 객체의 `__data` 는 이 탐침으로 덮이지 않습니다(바이트 근거만 적고, 객체 범위는 정하지 않음).
- **07 후보**: `07_kernel/src/machdep/i386/libc/{index,strcat,strrchr,strchr,memchr,strncat}.c`(46·50·49·46·54·55 줄; 모두 Darwin 0.1 원문 그대로, APSL, PROVENANCE 71–82 행 근처, NeXT 1991–92 Bruce Martin, "tuned for the i486"). 예측(판정 기준 아님): `index.c`·`strchr.c`·`strrchr.c` 는 `int ch` 를 그대로 맞대는데, 원본 셋은 `%i1` 을 `sll 24`·`sra 24` 로 char 로 자릅니다(`_codex_chk.out`; `_index`·`_strchr` 는 첫·둘째 낱말, `_strrchr` 는 둘째·셋째). 그래서 셋은 맞지 않을 것으로 봅니다. 원본 `_index` 와 `_strchr` 은 48 B 가 바이트째 같습니다. `memchr.c` 는 i386 인라인 어셈블리(`repne; scasb`, 45 행)라 SPARC 컴파일이 실패할 것으로 봅니다. `strcat`·`strncat` 은 명령 열이 C 와 어긋나지 않아 맞을 수 있습니다. 여섯 모두 반환 지연 칸에서 끝나 다음 기호까지 채움이 없습니다.
- **스테이지**: `m3p930-stage`(매니페스트 `d8dbc661…`)에 여섯 파일이 07 그대로 있습니다. `m3p930-cc.cmd` 에는 이 줄이 없습니다(221 대상 고르기 밖).
- **깃발**: G1X(`m3p809-g1x.cmd`)의 x86 줄은 커널 C 와 머리·정의가 같고 최적화 묶음만 `-g -O4 -fno-omit-frame-pointer -funroll-all-loops` 입니다(`memchr` 만 `-funroll-all-loops` 없음). `m3_sparc_wide.sparc_line` 은 커널 묶음(`-g -O3 -fno-omit-frame-pointer`)이 있는 줄만 받으므로 이 줄에는 쓸 수 없습니다(단정 실패 확인). SPARC 커널 C 의 깃발은 D183 `-g -O2 -fno-omit-frame-pointer` 이고, 그 범위는 C 파일이지만 libc 는 측정한 적이 없습니다.

### 932.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_libc.py`; 앞 도구는 고치지 않음)
1. **명령**(run 둘, 스테이지 `m3p930-stage` 그대로):
   - `k`(커널 깃발): x86 G1X 줄에서 `-arch i386` → `-arch sparc`, 최적화 묶음 → `-g -O2 -fno-omit-frame-pointer`.
   - `x`(x86 libc 깃발): `-arch` 만 바꾸고 최적화 묶음은 x86 그대로.
   - 각 run 은 여섯 파일의 `-M` 줄(`m3_sparc_wide.dep_line`)과 컴파일 줄, 모두 RUN 12·EXPECT 6. 출력 이름 `P932k__L2_019__index.o` 꼴(x86 열쇠). 도구는 x86 줄과 토큰이 arch·최적화 묶음·출력 이름 말고 같음을 단정합니다.
2. **실기** `scratch/p932/run932.sh`(§929 꼴): gnfsd·LOCK 확인, 지문 앞 = `08_build/artifacts/m3p930/tools-post.txt`(`999e6571…`), run `k` → `x`, 지문 뒤 = 앞.
   - `kr_run` collect 는 한 명령이라도 실패하면 run 전체를 게시하지 않습니다(`kr_run.py:328–349`). `memchr` 실패가 예측되므로, 도구는 게시되지 않은 run 도 다룹니다: 스테이지 파일 전체를 실기 `output.manifest` 와 맞대고(§926 `manifest_ok`), 객체는 `stage/` 에서 읽고, 실패는 컴파일 줄(홀수 색인)의 종료 값과 그 출력의 빠진 EXPECT 만 허용합니다(`-M` 줄 실패는 거부). collect 출력은 `scratch/p932/collect-{k,x}.out` 에 둡니다.
3. **판정**(`compare`, 객체마다; 실행 전 고정):
   - 절: 정확히 `__TEXT,__text` 하나, 크기 = 원본 크기.
   - 기호: 외부 텍스트 = 그 이름 하나가 0 에; 미정의·COMMON·자료·지역 텍스트 없음(점 이름도 허용하지 않음; 원본에 `call` 이 없음).
   - 지지: L1 배치는 이름으로 정해지지만(`l1_compare.py:467–479`, 바이트 찾기 아님) 도구가 원본 주소를 따로 고정해 넘기고, 돌려받은 배치와 함수 `image_range` 가 그 주소·크기와 같음을 단정합니다. 사유 없는 `OBJECT_MATCH`, 함수 하나 `MATCH`(바이트·참조 차이 0, 미검증 0).
   - 관문은 빠짐없이: `MH_OBJECT`, 절은 `__TEXT,__text` 하나뿐(빈 절·`__cstring` 도 거부; L1 은 리터럴 절 내용을 묻지 않음, `l1_sparc.py:232`), 비 STABS 기호는 그 이름 하나뿐(ABS·간접·중복·지역 거부).
   - 크기만 다름은 '지지 안 됨', 절·기호 관문 실패는 '무효', 컴파일 실패는 따로 셉니다(§929 의 고친 꼴). 지지되지 않으면 `func_report` 를 적습니다.
   - `strncat` 은 텍스트가 지지되어도 '텍스트 지지, `__data` SCCS 미포함' 으로 적습니다.
   - 진단: 두 깃발 묶음의 객체가 파일째 같은지, stderr·`-M` 출력.
   - 07·스테이지·이미지·지문·참조 객체(x86 G1 객체 여섯) SHA, run 무결성(§929 의 검사).
4. **기록** `09_validation/reconstruction/m4-sparc-libc-932-20261121.json`(두 번 같음). 지지·받아들임은 따로입니다. 받아들임(어디에 둘지, SCCS 자료)은 다음 절과 사용자 결정입니다.
5. **합성 시험** `test_m4_sparc_libc.py`: 줄 만들기(토큰 차이·`memchr` 의 묶음), 절·기호 관문(빈 절·`__cstring`·지역·ABS·중복), 판정 갈래(크기만 다름·무효·컴파일 실패·지지), 섞인 성공(일부 컴파일 실패)의 collect 꼴과 `-M` 실패 거부, 배치·이름·범위 틀림, 낱말 하나 바뀜, `strncat` 표시.
6. **독립 검증** `scratch/p932/verify932.py`(프로젝트 도구를 들이지 않음): 07·스테이지·명령 줄(스스로 만듦)·run 무결성·지문, 객체 절·기호, 지지된 객체는 낱말 하나하나 원본과 맞댐(재배치가 있으면 모두 풀어 맞댐), 자체 시험, 기록·도구 불변(§928–§930 기록 도구)·계획 접두. 앞 검증기: 돌리기 전에 `verify931.out`, `verify930.out` 과 `scratch/p930/sweep-after/` 102 개를 얼립니다(`verify930` 이 sweep 사본을 다시 씀, `verify930.py:459` 근처). 그 뒤 `verify931`(빠름)과 `verify930`(사슬 전체)을 돌려, 검사 이름·상태·끝 줄·종료 값이 얼린 것과 같아야 합니다(지금 FAIL 은 FAIL 로). 이 절은 07·앞 도구를 바꾸지 않고, 새 이름(`m4p932-*`, `m4-sparc-libc-932-20261121.json`)은 앞 검증기의 훑기(`m3p…-cc`, `*-adopt-2026111[45].json`)에 걸리지 않으므로 뒤집힘 0 을 예측합니다.

### 932.3 하지 않는 것
- 07·덮어쓰기·`stage_sparc.py`·앞 도구 변경, 받아들임, 소스 작성(차이 진단은 다음 절), 커밋.

### 932.4 교차검토(codex, 코딩 전, 2026-11-21; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 5 건을 하나씩 열거나 다시 셈해 판정했습니다(python 셈 출력 `scratch/p932/_codex_chk.out`; 인용 줄은 열어 봄). 내 초안의 오류부터 적습니다.

내 오류:
1. SCCS 문자열 뒤의 0 이 "0xf010a7d3 까지" 라고 적었습니다. 0xf010a7d3 은 `0x04` 이고, 0 은 0xf010a7d2 까지입니다.
2. char 자르기를 `index` 하나로만 적었습니다. `strchr`·`strrchr` 도 같습니다.
3. 컴파일 실패를 §929 처럼 "그 명령의 종료 값과 빠진 EXPECT 뿐" 으로 적었습니다. 한 run 에 여섯 객체가 있으면 하나만 실패해도 run 전체가 게시되지 않으므로, 게시되지 않은 run 의 섞인 성공을 다룰 꼴이 필요했습니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 사실은 대체로 맞음; 0xf010a7d3 = `0x04`; `index`·`strchr`·`strrchr` 셋 모두 char 로 자름; `memchr.c` 는 i386 인라인 asm; `strcat`·`strncat` 은 맞을 수 있음 | `_codex_chk.out`(0xf010a7be·0xf010a7d2 = 0, 0xf010a7d3 = 4; 세 함수의 `0xb32e6018`·`0xb33e6018`; `_index` = `_strchr` 바이트), `memchr.c:45` 열람(`asm("	repne; scasb`), `F00052C8.asm` 열람 | ✅ 채택(내 오류 1·2): 예측으로 적음 |
| 2 | 줄 바꿈은 맞음; 배치는 이름 차이로 정해지므로 바이트 찾기 문제 아님; 주소를 따로 고정해 넘기고 돌려받은 배치·범위를 단정할 것 | `l1_compare.py:467–479` 열람(`img.symbol(y['name'])` − 객체 기호 값); `_facts2.out` 의 G1X 줄 토큰 차이(소스·출력, `memchr` 의 `-funroll-all-loops`) | ✅ 채택 |
| 3 | 절·기호 관문을 빠짐없이(빈 절·`__cstring`·ABS·간접·중복·지역 거부, `MH_OBJECT`); 다음 기호까지 거리에 채움이 들 수 있으나 여섯은 채움 없음 | `l1_sparc.py:228–236` 열람(리터럴 절은 내용 확인 없이 받음), `m5_sparc_probe.py:289` 의 `extent`, `F00052C8.asm`·`F00052FC.asm` 끝(`ret`/`restore`) 열람 | ✅ 채택 |
| 4 | 앞 검증기 방침은 맞음; 돌리기 전에 얼릴 것(`verify930` 이 sweep 을 다시 씀); 새 이름은 훑기에 안 걸림 | `verify930.py:455–460` 열람(`scratch/p930/sweep-after` 에 다시 씀), `verify925.py:187` 의 `m3p(\d+)-cc$` | ✅ 채택: 얼림을 932.2 의 6 에 적음 |
| 5 | §929 와 달리 한 run 에 여러 객체라, 한 컴파일 실패로 run 전체가 게시되지 않음; 섞인 성공·`-M` 실패 거부·배치/바이트 틀림 시험을 둘 것 | `kr_run.py:328–349` 열람(`need(rc == '0', …)` 뒤 실패면 게시 안 함) | ✅ 채택(내 오류 3): 932.2 의 2·5 를 고침 |

### 932.5 결과(2026-11-21; 07 변경 없음, 스테이지 그대로, 실기는 컴파일만)
내 오류(먼저): 계획 단계의 오류 셋(0 바이트 끝 주소, char 자르기를 `index` 하나로만 적음, 한 run 의 섞인 성공을 다룰 꼴이 없었음)은 932.4 에 적고 코딩 전에 고쳤습니다. 코딩·실행 중 오류는 둘이고, 모두 기록 전에 고쳤습니다.
1. 합성 시험 한 줄이 파이썬 오류였습니다(`dict(**{정수: …})` 는 문자열 열쇠만 받음). 시험의 사전을 바로 썼습니다.
2. 독립 검증기의 도구 검사가 §928 기록의 도구 SHA 와 맞대어 시운전에서 FAIL 이었습니다. 그 기록의 `stage_sparc.py` 는 §930 에서 바뀐 것이 맞으므로 검증기의 오류이고, 가장 새 기록(§929·§930)의 도구로 묻도록 고쳤습니다(시운전 10/10).
- **도구**: `10_tools/reconstruction/m4_sparc_libc.py`(`cmd`·`collect-ok`·`compare`)와 `test_m4_sparc_libc.py`(5 시험 통과, `scratch/p932/test_libc.out`). 앞 도구는 고치지 않았으므로 회귀는 돌리지 않았습니다.
- **실기**(`scratch/p932/run932.sh`, 출력 `run932.out`): run `m4p932-sparc-k`·`-x` 각 12 명령. 두 run 모두 09 번(`memchr` 컴파일)만 1 이고 나머지는 0 이라 게시되지 않았습니다. collect 출력은 그 실패 하나뿐이고(`collect-{k,x}.out`), 스테이지 파일은 실기 `output.manifest` 와 같습니다. `memchr.c` 의 stderr 는 i386 레지스터(`eax`·`edi`·`ecx`)를 모른다는 것입니다. 지문은 앞 = 뒤 = §930 뒤(`999e6571…`)입니다.
- **판정**(기록 `09_validation/reconstruction/m4-sparc-libc-932-20261121.json`, SHA `8f7085ac…`, 두 번 돌려 바이트째 같음):
  - **커널 깃발 `k`(D183 `-g -O2 -fno-omit-frame-pointer`)**: `strcat` **지지**(사유 없는 OBJECT_MATCH, 80 B), `strncat` **텍스트 지지**(96 B; 원본 `__data` 의 Sun SCCS 문자열은 이 객체에 없음), `index`·`strchr`·`strrchr` 지지 안 됨(40·40·44 B, 원본 48·48·52 B), `memchr` 컴파일 실패.
  - **x86 libc 깃발 `x`(`-O4 -funroll-all-loops`)**: 지지 없음(`strcat` 320 B·`strncat` 312 B 등 펼친 꼴). 곧 SPARC 의 이 libc 객체들은 커널 C 깃발로 컴파일된 것으로 보입니다.
  - 진단(`scratch/p932/_diag.py`·`.out`, 판정과 따로): `index`·`strchr`·`strrchr` 의 `k` 객체는 원본에서 `sll %i1,24,%i1`·`sra %i1,24,%i1` 두 낱말을 빼면 낱말째 같습니다. 곧 차이는 `ch` 를 char 로 자르는 것 하나뿐입니다.
- **독립 검증** `scratch/p932/verify932.py`(출력 `verify932.out`): **ALL OK 11/11**(출력 SHA `85e0f22b…`, 앞 검증기 사슬 포함, 약 3 시간 반):
  - 스테이지·07, 명령 줄(G1X 줄에서 스스로), run 둘의 무결성(게시 안 됨·09 만 실패·스테이지 = 매니페스트·collect 꼴·stderr), 지문.
  - 원본 여섯의 자리·크기, 객체를 스스로 읽어 낱말째 맞댐(재배치 없음): `k` 의 `strcat`·`strncat` 은 원본과 같고, `index`·`strchr`·`strrchr` 는 두 자르기 낱말만 빠졌으며, `x` 객체는 하나도 원본과 같지 않습니다. 자체 시험(비트 하나 뒤집기).
  - 기록·도구 불변(§929·§930 기록)·시험 출력·계획 접두.
  - 앞 검증기: 돌리기 전에 얼린 사본 104 개(`verify931.out`·`verify930.out`·sweep 102, 매니페스트 `ac9198cb…`)가 맞았고, `verify931`(ALL OK 9/9)과 `verify930`(ALL OK 18/18, 그 안에서 사슬 전체)이 종료 값 0, 얼린 것과 같은 검사 상태·이름(첫 토큰)·끝 줄이었습니다. `verify930` 이 다시 쓴 sweep 출력 102 개도 FAIL 인 검사까지 같습니다(예측한 뒤집힘 0). 실행 뒤 사본은 `scratch/p932/sweep-after/`(104 개)에 있습니다.
- **한계**: SPARC 컴파일만 했습니다(링크·부팅 없음). 후보는 x86 07 의 Darwin 글이며, SPARC 원본의 소스 경로·파일 이름은 바이트로 알 수 없습니다(STABS 없음). 받아들이지 않았습니다.
- **다음**(제안, 사용자 결정): §933 에서 남은 넷을 탐침합니다. `index`·`strchr`·`strrchr` 는 `ch` 를 char 로 받는 꼴(예: 매개변수를 `char` 로, 또는 비교 앞 변환)을 후보로 하고(D024), `memchr` 은 원본 바이트에서 C 를 작성합니다. 그 뒤 받아들임에서 SPARC 쪽 파일 자리(경로는 바이트가 정하지 못함)와 `strncat` 의 SCCS 자료를 정합니다.

## 933. M4-SPARC-3 — libc 남은 넷(`index`·`strchr`·`strrchr`·`memchr`)의 SPARC 꼴 탐침: char 자르기 두 꼴과 원본 바이트에서 쓴 `memchr`(코딩 전 계획, 2026-11-21; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만)

### 933.1 사실(python·열람; §932 기록 `m4-sparc-libc-932-20261121.json`, `scratch/p932/_diag.out`, `scratch/p933/_cand.out`)
- **§932 결과**(커널 깃발 D183): `strcat` 지지, `strncat` 텍스트 지지(SCCS `__data` 미포함), `index`·`strchr`·`strrchr` 는 원본에서 `sll %i1,24,%i1`·`sra %i1,24,%i1` 두 낱말을 빼면 객체와 낱말째 같음(`_diag.out`), `memchr` 은 i386 인라인 asm 이라 컴파일 실패. x86 libc 깃발로는 지지 없음.
- **원본 `_memchr`**(0xf0005ea4, 68 B, `F0005EA4.asm`): `save` 뒤 `inccc -1,%i2` 와 `bneg`(지움 비트 0; 0 이면 끝), 그 지연 칸의 `sll %i1,24,%g2` 와 이어지는 `sra %g2,24,%g3`(char 로 자름), 고리는 `ldsb [%i0]` 를 맞대고 같으면 `inc %i0`(지연 칸) 뒤 `inc -1,%i0` 로 되돌려 반환, 다르면 `inccc -1,%i2`·`bpos,a`(지움 비트 1: 분기할 때만 지연 칸의 `ldsb` 실행)로 되돌아감, 끝은 `mov 0,%i0`. 곧 `int i = n; while (--i >= 0) if (*p++ == c) return p - 1;` 꼴(부호 있는 char)로 읽힙니다. x86 `memchr.c` 의 몸(asm)은 쓸 수 없으므로 몸을 원본 바이트에서 작성합니다(D024, D237).
- **원본 `_index`·`_strchr`**(각 48 B)은 바이트째 같고, `_strrchr`(52 B)는 `mov 0,%g3` 다음에 같은 자르기 두 낱말이 있습니다.
- **후보 글**(scratch 에서만 만든 초안: v1·v2 는 `scratch/p933/_cand.py`, v3 는 교차검토 뒤 같은 디렉터리에 따로 만듦; 탐침에 쓰는 글은 새 도구가 07 에서 다시 만듦; 07 고지 머리 그대로, 표지 `plan 933 (SPARC)`):
  - `v1`(char 매개변수): `index`·`strchr`·`strrchr` 의 `int ch` 를 `char ch` 로(+1/−1 줄); `memchr` 은 `char c` 매개변수와 위 몸(+7/−14).
  - `v2`(int 매개변수 + 지역 char): `char c = ch;` 를 더하고 비교를 `c` 로(+2–3/−1); `memchr` 은 `int sm` 그대로에 `char c = sm;`(+8/−14).
  - `v3`(int 매개변수 + 대입 자르기): `ch = (char) ch;`(`memchr` 은 `sm = (char) sm;`)을 첫 문장으로 더하고 비교는 그대로.
  - 꼴들이 같은 명령을 내면 바이트가 가르지 못하는 것이고, 반영 꼴은 사용자가 정합니다(같으면 `int` 꼴 서명을 지키는 v2·v3 가 libc 서명과 맞음). `-g` 의 디버그 자료 때문에 객체 파일이 달라도 `__text` 는 같을 수 있으므로, 꼴 비교는 `__text` 낱말로 따로 합니다.
  - `memchr` 의 몸은 `n` 을 부호 있는 `int` 로 줄여 세므로, 모든 `n` 에 대한 이식 가능한 같음을 주장하지 않습니다(바이트 맞춤만 주장).
- **경로**: 원본에 STABS 가 없어 SPARC 의 소스 경로는 알 수 없습니다. 이 탐침은 07 의 i386 경로 파일을 탐침 스테이지에서만 바꿉니다. 받아들일 때의 자리(같은 경로의 SPARC 덮어쓰기 또는 다른 경로)는 다음 절의 사용자 결정입니다. 07 본 파일은 x86 바이트 같음을 위해 바꾸지 않습니다.

### 933.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_libc2.py`; §932 도구의 순수 부분 `sparc_libc_line`·`gates`·`judge`·`collect_ok` 를 들여 쓰되 고치지 않음)
1. **탐침 스테이지** `08_build/runs/tools/m4p933-v1-stage`·`-v2-stage`·`-v3-stage`(셋은 따로 복사, 쓰기 파일 공유 없음, 있으면 덮어쓰지 않음): `m3p930-stage`(매니페스트 `d8dbc661…`)를 매니페스트와 맞댄 뒤 복사하고 네 파일만 바꿉니다. 도구가 단정합니다: 07 SHA·줄 수·앵커(서명 줄·비교 줄·`memchr` 의 서명 줄부터 끝까지), 바뀐 파일이 그 넷뿐, 표지 줄 수, 매니페스트.
2. **명령** `m4p933-sparc-v1`·`-v2`·`-v3`(run 셋, 각 run 의 준비 원본은 그 꼴의 스테이지): 네 파일 차례로 `-M` 줄과 컴파일 줄(커널 깃발 `k`; §932 `sparc_libc_line(x86 줄, 'k', 출력)`), RUN 8·EXPECT 4, 출력 `P933v1__L2_019__index.o` 꼴. 도구가 §932 `k` 줄과 출력 이름 말고 같음을 단정합니다.
3. **실기** `scratch/p933/run933.sh`(§932 꼴): gnfsd·LOCK, 지문 앞 = `08_build/artifacts/m4p932/tools-post.txt`(`999e6571…`), run `v1` → `v2` → `v3`, 지문 뒤 = 앞. 컴파일 실패가 섞이면 §932 의 `collect_ok` 꼴만 허용합니다.
4. **판정**(객체마다, §932 의 `gates`·`judge` 그대로; 배치는 원본 주소로 고정해 넘기고 돌려받은 배치·범위를 단정): 절은 `__TEXT,__text` 하나·원본 크기, 기호는 그 이름 하나, 사유 없는 `OBJECT_MATCH`, 함수 `MATCH`. §932 의 run·매니페스트·`-M` 검사를 모두 물려받습니다. 진단: 꼴 사이의 `__text` 낱말 같음(파일째 같음은 따로), stderr·`-M` 출력.
5. **기록** `09_validation/reconstruction/m4-sparc-libc-933-20261121.json`(두 번 같음; 후보 글·스테이지 매니페스트·들인 도구의 해시 포함). 받아들이지 않습니다.
6. **합성 시험** `test_m4_sparc_libc2.py`: 후보 글(시험 안에서 따로 만든 글과 같음; 앵커 틀림·07 SHA 틀림 거부), 스테이지 바뀐 파일 넷, 명령(§932 줄과 출력 이름만 다름).
7. **독립 검증** `scratch/p933/verify933.py`(프로젝트 도구를 들이지 않음): 스테이지 둘(글을 스스로 만듦, 바뀐 파일 넷), 명령 줄(스스로), run 무결성·지문, 객체를 낱말째 원본과 맞댐(재배치가 있으면 모두 풀어), 자체 시험, 기록·도구 불변(§930·§932 기록)·계획 접두. 앞 검증기: `verify932` 가 끝난 뒤(그 출력·종료 값 확인) 그 출력과 sweep 사본을 얼리고(`verify932` 가 sweep 을 다시 씀, `verify932.py:230` 근처), `verify932`(그 안에서 `verify931`·`verify930` 사슬)를 다시 돌려 검사 줄 전체·끝 줄·종료 값이 얼린 것과 같아야 합니다(§932 까지는 상태와 이름 첫 토큰만 맞댔음). 07·앞 도구 불변이라 뒤집힘 0 을 예측합니다.

### 933.3 하지 않는 것
- 07 본 트리·덮어쓰기·앞 도구 변경, 받아들임과 파일 자리 결정, `strncat` 의 SCCS 자료, 커밋.

### 933.4 교차검토(codex, 코딩 전, 2026-11-21; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 4 건을 하나씩 열거나 다시 셈해 판정했습니다(인용 줄은 열어 봄; 분기 낱말의 비트는 python 으로 셈). 내 초안의 오류부터 적습니다.

내 오류:
1. 원본 `_memchr` 의 `bneg` 지연 칸에 `sll`·`sra` 둘이 있다고 적었습니다. 지연 칸은 `sll` 하나이고 `sra` 는 그다음 명령입니다.

| # | codex 주장 | 내 검증 방법 | 판정 |
|---|---|---|---|
| 1 | 두 꼴 모두 그럴듯하나 컴파일만이 정함; 지연 칸은 `sll` 하나, `bpos,a` 는 분기할 때만 `ldsb`; `ch = (char)ch` 꼴도 볼 만함; 부호 있는 셈 고리가 맞을 듯 | `F0005EA4.asm:2–5·12–14` 열람; python: `0x0c80000c` 지움 0·조건 6(`neg`), `0x3cbffffa` 지움 1·조건 14(`pos`) | ✅ 채택(내 오류 1): 사실 문구를 고치고 v3 를 더함 |
| 2 | 후보 글은 구조상 바름, 고지 보존; `memchr.c` 는 `return res; }` 로 끝나 잃는 줄 없음; v2 는 `int` 서명을 지킴 | `memchr.c` 끝 세 줄 열람; `_cand.out`(+/− 줄 수) | ✅ 사실 확인: 꼴이 같으면 `int` 서명 꼴이 libc 서명과 맞는다는 점을 적음 |
| 3 | 스테이지는 따로 복사·덮어쓰기 거부·꼴마다 준비 원본; §932 검사 물려받기; 후보·스테이지·도구 해시 기록; `__text` 를 객체 해시와 따로 비교; `verify932` 가 끝난 뒤 얼리고 검사 이름 전체를 맞댈 것 | `verify932.out` 이 아직 0 B(17:17 시작, 실행 중), `verify932.py:228`(상태와 이름 첫 토큰만), `:230–232`(sweep 다시 씀) 열람 | ✅ 채택: 933.2 의 1·2·4·5·7 을 고침 |
| 4 | 받아들임의 자리를 다음 절로 미룬 것은 맞음; 그때 자리·스테이지 대응·출처·회귀를 정할 것 | 933.1 의 경로 항목, §932 결과(STABS 없음) | ✅ 사실 확인(행동 변화 없음) |

### 933.5 결과(2026-11-21; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만)
내 오류(먼저): 계획 단계의 오류(지연 칸 서술)는 933.4 에 적고 코딩 전에 고쳤습니다. 코딩 중 오류는 둘이었고, 모두 실행 전에 고쳤습니다.
1. 도구의 `edit()` 에 늘 참인 단정 한 줄(`… or True`)을 남겼습니다. 지웠습니다.
2. `strrchr` 의 v3 는 `ch = (char) ch;` 를 `{` 바로 뒤, 곧 선언 `char *save = …;` 앞에 넣게 썼습니다. C89(GCC 2.7)는 문장 뒤의 선언을 받지 않으므로 선언 뒤로 옮겼습니다(scratch 초안의 v3 에도 같은 잘못이 있었음). 합성 시험에 선언 차례 검사를 넣었습니다.
- **도구**: `10_tools/reconstruction/m4_sparc_libc2.py`(`stage`·`cmd`·`collect-ok`·`compare`)와 `test_m4_sparc_libc2.py`(3 시험 통과, `scratch/p933/test_libc2.out`). §932 도구의 순수 부분은 들여 쓰기만 했습니다.
- **탐침 스테이지** `08_build/runs/tools/m4p933-v1-stage`·`-v2-stage`·`-v3-stage`(+ 매니페스트): `m3p930-stage` 에서 네 파일만 다릅니다. 각 파일에 표지 `plan 933 (SPARC)` 하나.
- **실기**(`scratch/p933/run933.sh`, 출력 `run933.out`): run `m4p933-sparc-v1`·`-v2`·`-v3` 각 8 명령 모두 0, 게시. stderr 는 모두 0 B. 지문은 앞 = 뒤 = §932 뒤(`999e6571…`).
- **판정**(기록 `09_validation/reconstruction/m4-sparc-libc-933-20261121.json`, SHA `b91c0fd3…`, 두 번 돌려 바이트째 같음):
  - `index`·`strchr`·`strrchr`: **세 꼴 모두 지지**(사유 없는 OBJECT_MATCH; 48·48·52 B). 세 꼴의 `__text` 가 같아 바이트로는 꼴을 가를 수 없습니다.
  - `memchr`: **v1·v2 지지**(68 B, 둘의 `__text` 같음), v3(`sm = (char) sm;`)은 같은 크기에 12 B 가 달라 지지 안 됨. 원본 바이트에서 쓴 몸(`int i = n; while (--i >= 0) if (*p++ == c) return (void *) (p - 1);`)이 원본과 맞았습니다.
  - §932 와 합치면 D238 의 여섯 모두 텍스트가 원본과 맞는 글이 있습니다: `strcat`(07 그대로), `strncat`(07 그대로; SCCS `__data` 는 남음), `index`·`strchr`·`strrchr`(char 자르기), `memchr`(원본 바이트에서 쓴 몸).
- **독립 검증** `scratch/p933/verify933.py`(출력 `verify933.out`) **ALL OK 9/9**(출력 SHA `ce0a88ae…`, 앞 검증기 사슬 포함, 약 3 시간 40 분):
  - 07·바탕 스테이지, 세 탐침 스테이지(후보 글을 줄 단위로 스스로 만듦), 명령 줄(§932 `k` 줄에서 스스로), run 무결성·지문.
  - 객체를 스스로 읽어 낱말째 원본과 맞댐(재배치 없음)과 꼴 사이의 `__text` 같음, 자체 시험(비트 하나).
  - 기록·도구 불변(§930·§932 기록)·시험 출력·계획 접두.
  - 앞 검증기: 돌리기 전에 얼린 사본 105 개(`verify932.out`·`p932-sweep-after` 104, 매니페스트 `68e7f12b…`)가 맞았고, `verify932` 가 종료 값 0, ALL OK 11/11, 검사 줄 전체가 얼린 것과 같았습니다. `verify932` 가 다시 쓴 sweep 출력 104 개(`verify931`·`verify930`·그 아래 102)도 FAIL 인 검사까지 검사 줄 전체와 끝 줄이 같습니다(예측한 뒤집힘 0). 실행 뒤 사본은 `scratch/p933/sweep-after/`(105 개)에 있습니다.
- **한계**: SPARC 컴파일만 했습니다(링크·부팅 없음). 꼴의 철자(매개변수 꼴인지 지역 변수 꼴인지, 주석)는 바이트가 정하지 못합니다. `memchr` 의 몸은 `n` 을 부호 있는 `int` 로 셉니다(바이트 맞춤만 주장). SPARC 원본의 소스 경로는 알 수 없습니다(STABS 없음). 받아들이지 않았습니다.
- **다음**(제안, 사용자 결정): §934 받아들임. 그 전에 세 가지를 정합니다. (1) `index`·`strchr`·`strrchr`·`memchr` 의 꼴(v1·v2; `memchr` 은 v3 제외), (2) SPARC 쪽 파일 자리(바이트가 경로를 정하지 못함), (3) `strncat` 의 Sun SCCS `__data` 문자열을 다룰지와 그 방법.

## 934. M4-SPARC-4 — `strncat` 의 Sun SCCS `__data` 탐침(D241)(코딩 전 계획, 2026-11-22; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만)

### 934.1 사실(python; `scratch/p934/_facts.out`·`_facts2.out`·`_facts3.out`·`_facts4.out`·`_facts5.out`)
- **원본 문자열**: `@(#)strncat.c 1.5 88/02/08 SMI`(30 자, NUL 포함 31 B)는 이미지 전체에서 한 번만 나오며, `__DATA,__data` 0xf010a7a0(16 의 배수)에 있습니다. NUL 은 0xf010a7be, 0xf010a7bf 도 0 입니다.
- **뒤 경계**(후보 제약; 원본에서 증명된 객체 경계는 아님): 0xf010a7c0 은 코드가 가리키는 자료 항목의 시작입니다(기호 없음; M2 기록에서 주인 `null`·사유 `neighbour absent or pending`). M2 자료 차례 기록(`m2-sparc-data-order-20261113.json`)에서 이 주소를 가리키는 코드가 0xf0006fb4·0xf00070dc·0xf00070f4·0xf0007144·0xf000720c 에 있고, 앞의 넷은 `strncat`(텍스트 15 번 객체, 0xf0005ee8–0xf0005f48) 뒤의 20 번 객체 안(0xf00063e4 이상, 20/21 경계의 아래 끝 0xf00071dc 미만)에 있고, 0xf000720c 는 20/21 경계 미결 구간 [0xf00071dc, 0xf00072a0) 안이라 20 번 또는 21 번(`memcpy.c`) 객체입니다. 어느 쪽이든 `strncat` 뒤입니다. [0xf010a300, 0xf010a7c0) 를 가리키는 코드 참조는 기록에 없습니다. `strncat` 텍스트는 아무 자료도 가리키지 않으므로, 이 항목을 `strncat` 객체의 것으로 볼 근거는 없습니다. 그래서 탐침의 `__data` 가 [0xf010a7a0, 0xf010a7c0) 32 B 안에 드는 것을 판정 제약으로 둡니다(강한 정황이며 증명은 아님). 자료 차례는 텍스트 차례와 어긋나지 않습니다.
- **앞쪽**: 0xf010a784(`_eintrnames`)부터 `level zero interrupt!` 가 0xf010a799 의 NUL 까지 있고, 0xf010a79a–0xf010a79f 는 0 입니다. 이 구간을 가리키는 코드 참조는 기록에 없어 앞 자료의 주인은 정하지 않습니다(이 탐침과 무관).
- **꼴**: `__data` 를 낱말 단위로 훑어 0xf010a7a0 을 담은 낱말이 없습니다. 이는 문자 배열 꼴을 지지하지만 모든 포인터 꼴을 배제하는 증명은 아닙니다. 원본의 `@(#)` 문자열 14 개(`__data` 12: Sun 표지 10·표지 없는 `trap.c`·Regents 저작권; `__const` 2: 판 문자열) 모두 `__data` 에 가리키는 맞춘 낱말이 없습니다(`_facts5.out`).
- **기호**: 원본에는 비 STABS 기호 4,531 개가 모두 외부 기호이고, 지역 기호와 STABS 는 0 입니다. 그래서 기호가 없다는 사실로는 `static` 인지 가릴 수 없습니다. 다만 외부 기호에 `sccsid` 가 든 이름이 없으므로 같은 이름의 전역 변수는 아닙니다. 이름과 `static` 은 바이트가 정하지 못합니다.
- **§932 `k` 객체**(`P932k__L2_016__strncat.o`): 절은 `__TEXT,__text` 96 B 하나, 기호는 `_strncat` 하나, OBJECT_MATCH 였습니다. 컴파일 줄에는 `-fwritable-strings` 가 있습니다(후보의 초기값은 문자열 리터럴이지만 배열을 초기화할 뿐 따로 된 문자열 상수를 만들지 않을 것으로 보나, 남는지·어느 절로 가는지·덧채움·기호 철자와 함께 탐침이 정합니다).
- **07 `strncat.c`**: SHA `fca3c8b0…`(55 줄), 탐침 바탕 `m3p930-stage` 의 같은 파일과 같습니다. NeXT 머리 주석 `*/` 뒤에 빈 줄 둘, 그다음 `char *` 와 `strncat(` 입니다(이 꼴이 한 번).

### 934.2 후보와 방법(새 도구 `10_tools/reconstruction/m4_sparc_sccs.py`; §932·§933 도구는 들여 쓰기만 하고 고치지 않음)
- **후보 s01**(하나): 07 `strncat.c` 의 머리 주석 뒤 빈 줄 둘 사이에 한 줄을 넣습니다.
  `static char sccsid[] = "@(#)strncat.c 1.5 88/02/08 SMI";\t/* plan 934 (SPARC): the SPARC original's __data string at 0xf010a7a0 (bytes, D024/D241) */`
  곧 `*/\n\n\nchar *\nstrncat(` 를 `*/\n\n` + 그 줄 + `\n\nchar *\nstrncat(` 로 바꿉니다(+1 줄, 56 줄). 문자열 내용만 원본 바이트이고, 이름 `sccsid`·`static`·자리·꾸밈(`#ifndef lint` 같은 가드)은 바이트가 정하지 못하는 선택입니다. 포인터 꼴(`char *`)은 934.1 에서 가리키는 낱말이 없으므로 후보에서 뺍니다(배제의 증명은 아님). `const` 꼴은 `__const` 로 갈 것이므로 원본의 `__data` 와 맞지 않을 것으로 보아 뺍니다(탐침하지 않음).
- **탐침 스테이지**: `08_build/runs/tools/m4p934-s01-stage` = `m3p930-stage`(매니페스트 SHA `d8dbc661…`) 사본에서 `src/machdep/i386/libc/strncat.c` 하나만 후보 글로 바꿉니다(+ 매니페스트 `plan=934`, 바뀐 파일 하나와 앞뒤 SHA).
- **명령**: §932 `k` 의 `strncat` 두 줄(-M, 컴파일)에서 출력 접두 `P932k__` 를 `P934s01__` 로만 바꾼 것(2 RUN, 1 EXPECT). run `m4p934-sparc-s01`, 명령 파일 `08_build/runs/tools/m4p934-sparc-s01.cmd`.
- **실기**: `scratch/p934/run934.sh`(§933 꼴): LOCK 없음 확인, 지문 앞(`08_build/artifacts/m4p934/tools-pre.txt`) = §933 뒤(`999e6571…`), prepare·launch·wait·collect, 지문 뒤 = 앞. 돌리기 전에 호스트 gnfsd CPU·Recv-Q 를 봅니다.
- **비교**: `compare` 를 두 번 돌려 바이트째 같은 기록 `09_validation/reconstruction/m4-sparc-sccs-934-20261122.json` 을 씁니다. 기록에는 후보·스테이지·입력·들여 쓴 도구의 SHA 를 담고, 도구는 있는 산출물(스테이지·명령 파일·기록)을 덮어쓰지 않습니다.

### 934.3 판정(미리 정함)
- **전역**(모두 참이어야 판정 유효): 이미지 SHA; 바탕 스테이지 = 매니페스트; 탐침 스테이지 = 바탕에서 `strncat.c` 하나만 다르고 그 파일 = 도구가 07 에서 다시 만든 후보; 지문 앞 = 뒤 = §933 뒤; 원본 `_strncat` 은 0xf0005ee8 하나에 크기 96; 문자열이 이미지에 한 번, 0xf010a7a0 에 있고 0xf010a7bf 는 0; M2 자료 차례 기록 SHA 고정과 그 기록에서 0xf010a7c0 의 참조 다섯; §932 `k` 객체 SHA 가 §932 기록과 같음.
- **run**: §933 과 같은 run 검사(FAILED 없음, DONE, 입력, 도구, prepare 원천 = 탐침 스테이지, 일반 파일만, run.cmd = 명령 파일, 상태 줄, -M 줄 0). 게시되었으면 output.manifest 검사, 게시되지 않았으면 §933 의 예외(컴파일 줄만 실패, 스테이지 = output.manifest, collect 꼴 `collect_ok`)를 그대로 둡니다. 이 예외에 들면 `compile failed`, 들지 않으면 `invalid` 입니다. 더해서 run 이 복사한 소스 트리가 탐침 스테이지와 같아야 합니다(`input.expected` 의 `src/` 줄 전체의 SHA·크기 = 탐침 스테이지를 지금 훑은 것; 기존 검사는 `prepare.json` 의 경로 이름만 봄). stderr 는 기록만 합니다(관문 아님).
- **관문**(§932 의 `gates`·`judge` 는 텍스트 하나뿐인 객체를 요구하므로 쓰지 않고 새로 둠): MH_OBJECT; 절의 모임(차례는 기록만, 관문 아님) = {`__TEXT,__text` 96, `__DATA,__data` N}, N 은 31 또는 32; 비 STABS 기호(`obj_symbols` 꼴, 값은 절 기준) = {(`_strncat`, SECT, `__text`, 외부, 0), (`_sccsid`, SECT, `__data`, 지역, 0)}. 관문이 어긋나면 `invalid` 로 적고(실제 절·기호·크기는 그대로 기록; 배열이 빠진 객체도 뜻있는 음성 결과) 다시 계획합니다(판정을 고치지 않음).
- **L1**(자리 {`__TEXT,__text`: 0xf0005ee8 (기호로), `__DATA,__data`: 0xf010a7a0 (주어짐)}): OBJECT_MATCH·사유 없음; 자리 = 준 자리; 함수는 `_strncat` 하나, [0, 96), 이미지 [0xf0005ee8, 0xf0005f48), MATCH, 다른 바이트 0, 참조 다름·미확인 0; `__data` 절은 `placement` = `given by user`, `byte_differences` 0, `references` 0(함수 쪽 필드는 `refs`·`refs_unverified` 목록).
- **구멍**: 0xf010a7a0 + N ≤ 0xf010a7c0.
- **텍스트**: 탐침 객체의 `__text` 바이트 = §932 `k` 객체의 `__text` 바이트(텍스트가 바뀌지 않음).
- **이름 자리**: 이름으로 얻은 자리 = {`__TEXT,__text`: 0xf0005ee8} 뿐(`_sccsid` 는 원본에 없음).
- 위가 모두 참이면 `supported (text and __data)`, 관문은 맞는데 L1·구멍·텍스트 가운데 하나라도 어긋나면 `not supported`, run·전역·관문 실패는 `invalid`, 컴파일 실패는 `compile failed` 입니다.

### 934.4 검증·한계·다음
- **시험**(`test_m4_sparc_sccs.py`, 합성): 후보 글을 줄 단위로 스스로 만들어 도구와 맞댐(07 SHA 어긋남·표지 둘은 단정 실패), 명령 줄 = §932 `k` 줄의 접두만 바꾼 것, 판정 함수의 음성 경우(크기 33, 기호 외부, 텍스트 다름, `__data` 바이트 다름).
- **독립 검증기** `scratch/p934/verify934.py`(프로젝트 import 없음, 시각 무관): 07·스테이지, 명령 줄, run 무결성·지문, 원본 사실(문자열 자리·구멍·참조), 객체를 스스로 읽어 `__text` 낱말(재배치 없음)과 `__data` 바이트를 원본과 맞댐, 자체 시험(비트 하나), 기록 = 두 비교·도구 불변·시험 출력·계획 접두. 앞 검증기: `verify933` 이 쓴 출력과 sweep 사본을 돌리기 전에 얼리고 `verify933` 을 다시 돌려, 검사 줄 전체·끝 줄·종료 값이 얼린 것과 같아야 합니다.
- **한계**: SPARC 컴파일만(링크·부팅 없음). `__data` 자리는 문자열이 있는 곳을 준 것이라, 이 판정은 그 자리에서의 내용·크기·구멍의 맞음이지 자리나 원본 문자열이 `strncat` 번역 단위의 것임을 따로 증명한 것이 아닙니다(차례가 어긋나지 않음과 파일 이름이 든 문자열은 934.1 의 정황). 이름·`static`·가드·주석은 바이트가 정하지 못합니다. Sun 문자열을 소스에 넣는 라이선스 판단은 사용자 몫입니다(D241). 받아들이지 않습니다.
- **다음**: §935 받아들임(D239 꼴 v2·D240 같은 경로 SPARC 덮어쓰기 넷, 그리고 이 탐침 결과에 따른 `strncat` 의 사용자 결정).

### 934.5 codex 교차검토(코딩 전, gpt-6.1-sol, 읽기 전용) 판정
내 오류(먼저): codex 에 보내기 전 python 으로 다시 세어 초안의 둘을 고쳤습니다(`@(#)` 문자열 13 → 14; 0xf010a7c0 참조 다섯이 모두 20 번 객체라 쓴 것 → 넷은 20 번, 0xf000720c 는 20/21 경계 미결 구간). 첫 초안은 `scratch/p934/sec934_draft.v0.txt`. codex 지적으로 드러난 내 오류는 아래 2·5·6·7·8 입니다(뒤 경계를 사실로 씀, 포인터 꼴 배제를 단정함, `compile failed` 에 닿을 수 없는 판정 차례, run 복사 트리의 결속 누락, "문자열 상수가 아님" 서술).

| # | codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|---|
| 1 | 934.1 의 산술·사실 오류 없음 | 내 python(`_facts.out`·`_facts2.out`·`_facts5.out`: 길이 30·31 B, 0xf010a7bf, 0x20, 96 B, 07 SHA `fca3c8b0`·55 줄·삽입 자리 한 번) | ✅ 사실(행동 변화 없음) |
| 2 | 0xf010a7c0 은 객체 경계의 증명이 아님(기록 주인 `null`) | `m2-sparc-data-order-20261113.json` 의 0xf010a7c0 항목 열람: `owner: null`, `reason: neighbour absent or pending`, `names: []` | ⚖️ 부분 채택: 사실. 단 `strncat` 텍스트에 자료 참조가 없어 강한 정황임을 적고, 구멍을 후보 제약으로 둠 |
| 3 | 절 차례는 근거 없는 예측 | 차례를 정하는 원본 바이트가 없음(객체 절 차례는 원본 이미지에 남지 않음) | ✅ 채택: 절은 모임으로 맞대고 차례는 기록만 |
| 4 | 필드 이름(절 `references`, 함수 `refs`·`refs_unverified` 목록), §932 `gates`·`judge` 는 텍스트만 요구 | `l1_sparc.py` 의 `compare` 열람(절 `ent.update(… references=len(refs) …)`, 함수 dict `refs=len(rr)`, `refs_unverified=[…]`, 끝의 `result['placements']` 는 모든 절 열쇠), `m4_sparc_libc.py` `gates` 의 `sections_ok == [('__TEXT','__text',size)]` | ✅ 채택: 필드 이름을 바로 적고 새 관문을 둠 |
| 5 | 포인터 없음은 배열 꼴을 지지할 뿐 배제의 증명은 아님 | `_facts.py`(낱말 맞춤 없이 모든 오프셋)와 `_facts2.py`(맞춘 낱말) 의 검색 범위가 `__data` 뿐임을 열람 | ⚖️ 부분 채택: 서술을 낮춤(후보는 그대로 하나) |
| 6 | run 실패가 먼저라 `compile failed` 에 닿을 수 없음 | `m4_sparc_libc2.py` `run_info` 열람: 게시 안 된 run 은 `stage_manifest`·`failure_shape` 로 다룸 | ✅ 채택: §933 예외를 그대로 둠 |
| 7 | run 이 복사한 소스 트리가 탐침 스테이지와 맞대지지 않음 | `kr_run.py` 열람: `copytree(src, rdir/src)` 뒤 `input.expected` 는 복사본에서 만듦; `run_info` 의 `prepare_src` 는 경로 이름만 봄 | ✅ 채택: `input.expected` 의 `src/` 줄 = 탐침 스테이지를 지금 훑은 것 |
| 8 | 초기값은 문자열 리터럴임; 빠짐·다른 절은 탐침이 정할 위험; 관문 실패여도 실제 꼴을 기록 | C 문법상 `char a[] = "…"` 의 초기값은 문자열 리터럴(내 서술이 틀림) | ✅ 채택: 서술을 고치고 실제 절·기호·크기를 늘 기록 |

### 934.6 결과(2026-11-22; 07 변경 없음, 탐침 스테이지만, 실기는 컴파일만)
내 오류(먼저): 계획 단계의 오류(초안의 사실 둘, codex 지적으로 드러난 다섯)는 934.5 에 적고 코딩 전에 고쳤습니다. 코딩 중 오류는 셋이었고, 모두 실행이나 기록 전에 고쳤습니다.
1. 실기 스크립트를 §933 것에서 만들며 `m4p933` 을 한꺼번에 `m4p934` 로 바꿔, 앞 지문 비교의 대상(§933 뒤 `m4p933/tools-post.txt`)까지 바뀌었습니다. 실행 전에 그 줄만 되돌렸습니다(§933 스크립트와의 diff 로 확인).
2. 독립 검증기의 명령 검사에서 `SRC` 가 이미 `src/` 로 시작하는데 `src/src/` 를 붙여, 시운전에서 그 검사가 FAIL 이었습니다. 명령 줄은 맞았고(다른 세 조건 참) 검증기의 오류라 고쳤습니다(시운전 8/8).
3. 검증기를 짤 때 `verify927` 의 5–85 행 끝을 `return out` 으로 단정했으나 85 행은 빈 줄이었습니다(짜기가 멈춤). 단정을 고쳤습니다.
- **도구**: `10_tools/reconstruction/m4_sparc_sccs.py`(`stage`·`cmd`·`collect-ok`·`compare`)와 `test_m4_sparc_sccs.py`(5 시험 통과, `scratch/p934/test_sccs.out`). §932·§933 도구는 들여 쓰기만 했습니다.
- **탐침 스테이지** `08_build/runs/tools/m4p934-s01-stage`(+ 매니페스트 `56a7a569…`): `m3p930-stage` 에서 `strncat.c` 하나만 다르고(`d101f443…`, 56 줄), 표지 `plan 934 (SPARC)` 하나.
- **실기**(`scratch/p934/run934.sh`, 출력 `run934.out`): run `m4p934-sparc-s01` 2 명령 모두 0, 게시. stderr 는 둘 다 0 B. 지문은 앞 = 뒤 = §933 뒤(`999e6571…`).
- **판정**(기록 `09_validation/reconstruction/m4-sparc-sccs-934-20261122.json`, SHA `b3322cdc…`, 두 번 돌려 바이트째 같음): **`supported (text and __data)`**.
  - 객체 절은 `__TEXT,__text` 96 B 와 `__DATA,__data` 31 B(차례도 이대로), 기호는 `_strncat`(외부)와 `_sccsid`(지역) 둘, 재배치 없음.
  - L1(`__text` 는 기호로 0xf0005ee8, `__data` 는 0xf010a7a0 에 줌): OBJECT_MATCH·사유 없음, `_strncat` MATCH, `__data` 다른 바이트 0. 이름으로 얻은 자리는 `__text` 뿐.
  - `__text` 는 §932 `k` 객체와 바이트째 같고(문자열 배열이 텍스트를 바꾸지 않음), `__data` 31 B 는 원본 0xf010a7a0 의 문자열과 NUL 그대로이며 구멍 [0xf010a7a0, 0xf010a7c0) 안입니다.
  - 곧 GCC 2.7(커널 깃발 `-O2`)은 쓰지 않는 `static char` 배열을 버리지 않고 `__data` 에 덧채움 없이 31 B 로 냈습니다.
- **독립 검증** `scratch/p934/verify934.py`(출력 `verify934.out`) **ALL OK 9/9**(출력 SHA `cf713ec8…`, 앞 검증기 사슬 포함, 약 3 시간 50 분):
  - 07·바탕 스테이지·탐침 스테이지(후보 글을 줄 단위로 스스로 만듦), 명령 줄(§932 `k` 줄에서 스스로), run 무결성(복사된 소스 트리 = 탐침 스테이지)·지문.
  - 원본 사실(문자열 한 번·자리·NUL 뒤 0·가리키는 낱말 없음·지역 기호와 STABS 없음·M2 기록의 참조), 객체를 스스로 읽어 `__text` 낱말과 `__data` 바이트를 원본과 맞댐, `__text` = §932 객체, 자체 시험(비트 하나).
  - 기록·도구 불변(§932·§933 기록)·시험 출력·계획 접두.
  - 앞 검증기: 돌리기 전에 얼린 사본 106 개(`verify933.out`·`p933-sweep-after` 105, 매니페스트 `daec5f01…`)가 맞았고, `verify933` 이 종료 값 0, ALL OK 9/9, 검사 줄 전체가 얼린 것과 같았습니다. `verify933` 이 다시 쓴 sweep 출력 105 개(`verify932`·그 아래 104)도 FAIL 인 검사까지 검사 줄 전체와 끝 줄이 같습니다(예측한 뒤집힘 0). 실행 뒤 사본은 `scratch/p934/sweep-after/`(106 개)에 있습니다.
- **한계**: SPARC 컴파일만 했습니다(링크·부팅 없음). `__data` 자리는 문자열이 있는 곳을 준 것이라, 이 판정은 그 자리에서의 내용·크기·구멍의 맞음이지 자리나 문자열이 `strncat` 번역 단위의 것임을 따로 증명한 것이 아닙니다(차례가 어긋나지 않음과 파일 이름은 정황). 이름 `sccsid`·`static`·자리·가드·주석은 바이트가 정하지 못합니다. Sun 문자열을 소스에 넣는 라이선스 판단은 사용자 몫입니다(D241). 받아들이지 않았습니다.
- **다음**(제안, 사용자 결정): §935 받아들임. D239(꼴 v2)·D240(같은 경로 SPARC 덮어쓰기 넷)에 더해, `strncat` 을 이 꼴로 SPARC 덮어쓰기할지(Sun SCCS 문자열을 소스에 넣음), 아니면 07 그대로 두고 `__data` 31 B 를 남은 항목으로 둘지를 정합니다.

## 935. M4-SPARC-5 — D239·D240·D242 반영: libc SPARC 덮어쓰기 다섯, 226 + 6 객체 전체 재컴파일(코딩 전 계획, 2026-11-22; 실기는 컴파일만, 07 본 트리 불변)

### 935.1 사실(python; `scratch/p935/_facts1.out`·`_facts2.out`·`_pred.out`·`_pred_by.out`·`_grep65.out`·`_exec2.out`·`_readme_pred.out`)
- **결정**: D239(꼴 v2: `int` 서명 + 지역 `char`), D240(같은 경로 SPARC 덮어쓰기 넷), D242(`strncat` s01 꼴 SPARC 덮어쓰기). `strcat` 은 07 본 파일 그대로 맞으므로 덮어쓰지 않습니다(§932). 07 본 파일·x86 은 그대로입니다.
- **덮어쓰기 글**(`_facts2.out`): §933 `v2`(넷)·§934 `s01`(`strncat`) 탐침 파일의 표지 `plan 933 (SPARC)`·`plan 934 (SPARC)`(파일마다 하나)를 `plan 935 (SPARC)` 로 바꾼 글입니다. 번호를 되돌리면 탐침 스테이지 파일과 바이트째 같습니다(도구가 07 에서 다시 만든 탐침 글 = 탐침 스테이지 파일, 확인함).

  | 파일 | 07(줄, SHA) | 덮어쓰기(줄, SHA) | 차이 |
  |---|---|---|---|
  | `index.c` | 46, `edcc1e23` | 48, `d3e6f2c3` | +3/−1 |
  | `strchr.c` | 46, `f3b7ee0f` | 48, `e3f8d154` | +3/−1 |
  | `strrchr.c` | 49, `285b129f` | 50, `462fbcba` | +2/−1 |
  | `memchr.c` | 54, `c4b34403` | 48, `4d8a89bb` | +8/−14 |
  | `strncat.c` | 55, `fca3c8b0` | 56, `b775a000` | +1/−0 |

  다섯 모두 Darwin APSL 고지(`@APPLE_LICENSE_HEADER_END@`)를 지니고 Darwin 표지 줄(`\t/* (Darwin) */`)은 없습니다.
- **지금 상태**(`_facts1.out`): SPARC 덮어쓰기 파일 55(`sparc/src`; `v811` 은 `07_kernel/v183.34/sparc` 전체 56 을 셈), libc 덮어쓰기 없음. 스테이지 `m3p930-stage`(매니페스트 `d8dbc661…`, 파일 891, `replaced` 62·`added` 9)의 libc 파일 17 은 바탕 `m3p809-stage` 의 것이라, 덮어쓰기 다섯은 `replaced` 에 들어가 67·9 가 될 것입니다. 관문 59(`sparc928` 까지). `SPARC_C` 37(마지막 930).
- **전체 run**: `m3p930-cc` 는 RUN 450·EXPECT 226 이고 libc 줄은 0 입니다. 곧 SPARC M4 객체를 컴파일하는 전체 run 은 아직 없습니다. 이 절에서 처음으로 `m3p930-cc` 뒤에 libc 여섯의 줄(§932 `k` 줄)을 붙여, 이후 M7 의 한 번 재빌드로 이어지게 합니다.
- **탐침 객체**(SHA 는 각 기록과 같음, `_facts2.out`): `index` `b441f3ab`·`strrchr` `d2123efd`·`strchr` `7418314f`·`memchr` `defdd9f4`(§933 `v2`, 게시됨), `strncat` `592316f2`(§934 `s01`, 게시됨), `strcat` `00b4ee96`(§932 `k`, 게시 안 된 run 의 스테이지; 매니페스트로 검사).
- **PROVENANCE**: 1335 줄. 07 libc 행은 일곱 칸, 종류 `darwin01`, 판 `kernel-1.tar.gz sha256 0c19349b…`, 원 경로 `darwin01/kernel/machdep/i386/libc/<파일>`, 고지 칸 `07_kernel/LICENSES/APSL-1.0.txt`, 바뀜 칸 'none (verbatim; …)'. MODIFICATIONS 870 줄, README 61 분할 줄(46 행 16,186 자).
- **앞 검증기 예측**(`_pred.py`: 가장 새 사슬 출력 107 개의 OK 검사 가운데 바뀌는 것에 닿을 만한 225 종류; `_grep65.out`: 사슬에서 실행되는 스크립트 65 개의 술어):
  - 지금 `stage_sparc.py` SHA(`82182127…`)를 지닌 기록은 §930 반영 기록 하나이고, 그것을 읽는 검증기는 `verify930`(기록 검사)·`verify931`('바뀌지 않음')·`verify932`(도구)·`verify933`(도구) 넷뿐입니다(전수). 이 넷이 거짓이 됩니다.
  - `verify928`·`verify930` 의 도구 검사는 §925·§928 판과 견주어 difflib 으로 지운 줄이 정확히 그 다섯인지를 묻습니다(`verify928.py:418–437`, `verify930.py:410–432`). 이 절이 고치는 줄은 모두 §930 이 더하거나 바꾼 줄이라 참으로 남을 것으로 봅니다. 다만 정렬에 기대므로 고친 뒤 scratch 에서 같은 셈을 돌려 확인합니다. 시험 파일은 더하기만 합니다.
  - `v811`(출력 넷, 같은 글): 'BAD 16 overlay files (56)' → '(61)', 'BAD … PROVENANCE.tsv: … lines added 71' → 76, 'OK … MODIFICATIONS.md: … lines added 76' → 81, 'BAD <덮어쓰기>: project text only' 다섯이 파일 차례대로 더해짐(50 → 55; APSL 고지의 `Apple`), 끝 줄 'SOME BAD 82' → 'SOME BAD 87'. git status 줄은 `?? 07_kernel/v183.34/sparc/` 가 통째로 추적되지 않아 그대로이고(`git ls-files` 0), 새 경로는 무시되지 않습니다(`git check-ignore` 0).
  - 사슬 검사: `verify930`(§929 아래 출력의 자기 예측, `v811` 넷이 다름)·`verify932`·`verify933`·`verify934` 의 '앞 검증기' 검사가 거짓이 됩니다.
  - 그래서 끝 줄은 `verify930` 16/18, `verify931` 8/9, `verify932` 9/11, `verify933` 7/9, `verify934` 8/9, `v811` 넷 `SOME BAD 87` 로 예측합니다.
  - `verify924`(`verify924.py:408–419`)는 새 `v811` 출력을 `scratch/p923/v811-after.out`(사슬에서 그 뒤에 도는 `verify923` 이 다시 씀)과 맞대므로, §935 뒤 **첫 실행에서만** 이미 FAIL 인 '앞 검증기' 줄의 꼬리가 `[]` → `['811']` 이 됩니다(끝 줄 `FAILURES 11 / 15` 그대로; 다음 실행부터는 다시 `[]`).
  - 그 밖의 97 출력(107 − `v811` 4 − 새 검증기 5 − `verify924` 1, python)은 검사 줄(OK/FAIL/BAD 로 시작) 전체와 끝 줄이 그대로입니다. 검사 줄이 아닌 INFO·사전 출력 줄(예: `verify893.py:390` 의 `v811` 셈, `verify924`·`925` 의 끝 줄 사전)은 바뀔 수 있으며 맞대지 않습니다.
  - 근거: README 검사는 46 행만 바뀌고 줄 수가 같기를 묻는 꼴입니다(`verify899.py:496`·`verify901.py:520`: 바뀐 줄 = 그 diff 이름이 든 줄, 모든 문장이 46 행에 있음). 또는 46 행의 꼬리에서 자기 문장·경로를 찾는 꼴입니다(`verify925`·`928`·`930`; `verify930` 은 `vm_unix` 경로 1 번, `m5_sparc_mpadopt` 는 `mach_process` 경로 1 번). `verify921`·`923`(46 행이 자기 문장으로 끝남)·`verify896`·`912`·`923`(보존본 뒤 정확히 한 줄)은 이미 거짓입니다. PROVENANCE·MODIFICATIONS 검사는 '보존본 접두 + 그 뒤 첫 행' 꼴입니다. 공용 디렉터리 훑기는 `verify925` 의 `m3p(\d+)-cc` 하나이고 815–923 으로 묶여 있어 `m3p935-cc` 에 걸리지 않습니다.

### 935.2 방법(§930 꼴; 반영 비교는 새 도구)
1. **07 기록**(`scratch/p935/write935.py`; PROVENANCE·MODIFICATIONS·README 는 고치기 전 `scratch/p935/*.before935`; DECISIONS 는 고치지 않음, D239·D240·D242 는 있음):
   - 새 파일 다섯 `07_kernel/v183.34/sparc/src/machdep/i386/libc/{index,strchr,strrchr,memchr,strncat}.c` = `libc_build(stem, 07 본 글, 935)`. 차이 `06_reconstruction/evidence/sparc-<stem>.diff` 다섯(07 → 덮어쓰기, difflib).
   - PROVENANCE 끝 다섯 행(일곱 칸): 종류 `darwin01`, 판 '07 행 판, through 07_kernel/src/machdep/i386/libc/<파일> (SHA-256 …); D024, D237, D239, D240'(`strncat` 은 'D024, D237, D241, D242'), 원 경로·고지 칸은 07 행 그대로, 바뀜 칸은 '2026-11-22 plan 935 (…): …' 로 시작해 자르기 꼴·`memchr` 몸·SCCS 문자열의 근거와 탐침(§933 `v2`·§934 `s01`)을 적고 'diff …; file SHA-256 …' 로 끝남, 증거 칸은 탐침 기록과 반영 기록. `strncat` 행에는 Sun SCCS 문자열의 출처(원본 `__data` 0xf010a7a0)와 'licence judgement is the user's (D242)' 를 적습니다.
   - MODIFICATIONS 끝 다섯 행(덮어쓰기 경로를 백틱으로 한 번씩), `v183.34/README.md` 46 행 끝 한 문장(61 분할 줄 그대로; 기존 덮어쓰기 경로 글자 없음; 차이 다섯 이름과 `--plan 935`).
2. **`stage_sparc.py`**(§930 이 더한 줄만 고침):
   - 등록: `SPARC_C` 에 다섯(`src/machdep/i386/libc/<파일>`: 935; 42 항목), 허용 계획 935, 머리 설명 Plan 935 문단.
   - 상수: `STAGE_930`·`STAGE_930_SHA`(`d8dbc661…`), `LIBC`(파일마다 07 SHA·줄 수, 탐침 스테이지 `m4p933-v2-stage`·`m4p934-s01-stage`, 탐침 파일 SHA, 옛 표지).
   - `libc_build(stem, main_text, n)`: 07 SHA 를 단정하고 v2·s01 꼴을 줄 단위로 만듦(앵커 한 번씩 단정), 표지는 `plan n (SPARC)` 하나. `libc_restore(stem, overlay, main)`(= `libc_build(stem, main, 935)` 일 때만 07 본 글), `libc_number_back(stem, overlay)`(표지 하나의 자리·글이 정확하고 `plan 933`·`plan 934` 글이 없을 때만 935 → 933 또는 934).
   - `precheck_935`, 세 항목: `m3p930-stage`(매니페스트 SHA 고정)와 경로가 같고 내용은 다섯만 다름; 다섯 파일 = 다시 만든 글·복원 맞음; 되돌린 글 = 탐침 스테이지 파일(SHA 고정), 출처는 SPARC 덮어쓰기.
   - 사슬: 선택 사슬 둘 맨 앞에 `PLAN >= 935`, 관문 사슬에 `(930, STAGE_930) if PLAN >= 935`(관문 60, 새 이름 `sparc930`).
   - 시험(`test_stage_sparc.py`, 더하기만): `test_libc_restore`(표지 빈칸·표지 더함·옛 번호 글 끼움·몸 바꿈 음성; 앞 계획 `skip`, 935 `sparc_c`)·`test_precheck_935`(양성·음성: 다른 파일 바뀜, 출처 다름, 탐침 파일 바뀜, 바탕 매니페스트 바뀜). 68 → 70 시험.
   - 고친 뒤 scratch 에서 `verify928`·`verify930` 의 도구 셈(지운 줄 다섯·머리 글, 시험은 더하기만)을 돌려 그대로인지 확인합니다(`_vtools.out`).
3. **스테이지** `m3p935-stage`(`stage_sparc.py --plan 935 stage`), **관문** `08_build/artifacts/m3p935/gates/gates.json`(`--plan 935 gates`): 이름 집합 = §930 의 59 + `sparc930`, 모두 참.
4. **명령** `m3p935-cc`(새 도구): `m3p930-cc.cmd` 의 RUN 450·EXPECT 226 에서 출력 앞머리 `V930__` 만 `V935__` 로 바꾸고, 그 뒤에 §932 `k` 의 libc 여섯 `-M`·컴파일 줄(출력 `P932k__` → `V935__`, 차례 `index`·`strcat`·`strrchr`·`strchr`·`memchr`·`strncat`)과 EXPECT 여섯을 붙입니다. RUN 462(컴파일 232, `-M` 230), EXPECT 232, 새 명령 번호 450–461. 도구가 토큰 같음을 단정하고 주석 줄은 새로 씁니다.
5. **실기** `scratch/p935/run935.sh`(§930 꼴): gnfsd·LOCK 확인, 지문 앞 = §934 뒤(`08_build/artifacts/m4p934/tools-post.txt`, `999e6571…`), run, 지문 뒤 = 앞. 상태 462 줄이 차례대로 모두 0 이어야 합니다.
6. **반영 비교** 새 도구 `10_tools/reconstruction/m4_sparc_libcadopt.py` `cmd`·`compare`(§930·§932–§934 도구를 들이되 고치지 않음):
   - 전역: 07·이미지 SHA, 덮어쓰기 다섯 = `libc_build` 글(복원·번호 되돌림 = 탐침 파일), 지문, 기록(§930 반영·§932·§933·§934) SHA, 탐침 객체 여섯 SHA = 기록.
   - 스테이지 매니페스트: `plan` 935, `base` `m3p809-stage` 와 `base_manifest_sha256` = 고정 SHA = 바탕 매니페스트의 실제 SHA, `overlays` 둘, `test_stage` `m3p930-stage`·`d8dbc661…`, 사전 검사 셋 참, `replaced` 67·`added` 9, 다섯이 `replaced` 에 한 번씩·출처 SPARC 덮어쓰기, `m3p930-stage` 와 다섯만 다름.
   - 관문 이름 집합·모두 참. run 무결성(§930 검사).
   - **226 객체**: `m3p930-cc` 의 같은 단위 객체와 짝마다 파일째 같고, 공유 명령 0–449 의 상태·`.err`·`.out` 도 같아야 합니다.
   - **libc 여섯**: 각 탐침 객체와 **파일째 같음**(다르면 멈추고 차이를 밝힘)과 `-M`·컴파일 줄의 `.out`·`.err` 가 탐침 run 의 것과 같음. 판정은 §932 의 `gates`·`judge`(다섯, 텍스트만)와 §934 의 `gates`·`judge`(`strncat`, `__data` 0xf010a7a0 을 줌)로 '지지'.
   - 집계: M5 는 §930 기록 그대로(221 의 189/28/2/2, 잔여 다섯 받아들임). M4 장부를 처음 둠: 받아들임 여섯(`index`·`strcat`·`strrchr`·`strchr`·`memchr`·`strncat`, 모두 OBJECT_MATCH; `strncat` 은 `__data` 포함).
   - 문서 검사(시간 무관, 이 절의 행만): PROVENANCE 덮어쓰기 행 = 다섯 행 각 하나; MODIFICATIONS 경로 한 번씩 + 이 행; README 61 분할 줄, 46 행에 이 문장 한 번, 새 경로 각 한 번; D239·D240·D242 행 각 하나; 차이 파일 재생성·줄 수.
   - 기록 `09_validation/reconstruction/m4-sparc-libc-adopt-20261122.json`(두 번 같음).
7. **시험** `test_m4_sparc_libcadopt.py`: 명령 대응(접두 틀림·libc 줄 틀림·차례 바뀜·EXPECT 빠짐), 상태 rc·색인, 출력 매니페스트, 관문 이름 빠짐·더함·거짓, README 문장 자리, 받아들임 조건(파일째 같음 요구).
8. **회귀** `scratch/p935/regress.py`: §930 의 82 + §930 반영 비교(930) + §932·§933·§934 비교 = 86. 출력은 `scratch/p935/re*.json`, rc 0 필수, 도구 칸 밖이 기록과 같아야 합니다. 도구 칸 차이는 §930 회귀 출력(`scratch/p930/re<plan>.json`; 새 넷은 기록)을 바탕으로 셈하고 `stage_sparc.py` 하나만 허용합니다(§932–§934 는 도구 칸까지 같아야 함). 예외 둘은 §930 과 같습니다(기록과 견준 잎: §925 반영 비교 여섯, §929 비교 19). §929 출력은 §930 회귀 출력(`scratch/p930/re929.json`)과 도구 칸 밖이 같아야 합니다. §925 출력은 §930 회귀 출력과 견주어 문서 해시 네 잎(`inputs` 의 DECISIONS·MODIFICATIONS·PROVENANCE·README; DECISIONS 는 이미 다름)만 다르고 그 값은 지금 파일의 해시이며, `readme_ok`·`expected` 는 거짓 그대로여야 합니다.
9. **독립 검증** `scratch/p935/verify935.py`(프로젝트 도구를 들이지 않고, 시간에 기대지 않음):
   - 07 본 트리 불변, 덮어쓰기 다섯을 07 에서 스스로 구성(번호만 다른 탐침 파일), 차이 파일 재생성.
   - 스테이지(= `m3p930-stage` 에서 다섯만), 관문 이름 집합, 지문, run 무결성(복사된 소스 트리 = 스테이지), 명령 줄을 스스로 만듦.
   - 226 짝과 공유 로그. libc 여섯 객체는 스스로 읽어 `__text` 낱말(재배치 없음)과 `strncat` 의 `__data` 31 B 를 원본과 맞대고, 탐침 객체와 파일째 같음을 봅니다. 자체 시험을 둡니다.
   - 07 기록·D 행, 기록 재현, 도구(바뀐 것은 `stage_sparc.py`·그 시험뿐, 새 도구·시험 있음), 회귀 출력, 계획 접두.
   - 앞 검증기: `verify934.out` 과 `scratch/p934/sweep-after/` 106 개를 돌리기 전에 얼리고 `verify934` 를 다시 돌립니다(사슬 전체). 그 출력과 sweep 출력을 얼린 것에서 **검증기 안에서 스스로 만든** 예측과 맞댑니다: 97 개는 검사 줄 전체와 끝 줄이 같음; `verify924` 는 '앞 검증기' 줄의 꼬리만 `[]` 또는 `['811']`(첫 실행) 이고 나머지 검사 줄·끝 줄은 같음; `v811` 넷은 935.1 의 세 줄 글 바뀜 + BAD 다섯이 파일 차례대로 더해지고 끝 줄 `SOME BAD 87`; `verify930`·`931`·`932`·`933`·`934` 는 935.1 의 검사만 FAIL(그 줄의 이름 글은 같고 꼬리 정보만 다를 수 있음)이고 끝 줄이 예측대로. 그 밖의 뒤집힘이나 줄 수 차이는 실패로 둡니다.

### 935.3 하지 않는 것
- 07 본 트리·공통·m68k 덮어쓰기 변경, DECISIONS 변경, x86·m68k 컴파일, 링크, 커밋, 보류 둘(`kern_prot`·`ip_output`), 다른 M4 단위.
- 앞 도구(§930·§932–§934 도구 포함)·앞 기록·앞 검증기는 고치지 않습니다. `stage_sparc.py` 와 그 시험만 고칩니다.

### 935.4 교차검토(codex, 코딩 전, 2026-11-22; gpt-6.1-sol, 읽기 전용) 판정
codex 의 지적 7 건을 하나씩 열거나 다시 셈해 판정했습니다. 내 초안의 오류부터 적습니다.

내 오류:
1. "그 밖의 101 출력" 은 python 으로 세지 않은 수였습니다. 107 − 4 − 5 = 98 이고, `verify924` 를 빼면 97 입니다(python).
2. `verify924` 의 이미 FAIL 인 '앞 검증기' 줄 꼬리가 첫 실행에서 바뀌는 것을 빠뜨렸습니다.
3. 회귀에서 §925 예외 출력이 §930 회귀 출력과 도구 칸 밖이 같아야 한다고 썼습니다. 그 출력은 문서 전체의 해시를 담으므로 같을 수 없습니다(DECISIONS 는 이미 다름).
4. 스테이지 매니페스트 검사에 `base_manifest_sha256` 을 빠뜨렸습니다(`m5_sparc_mpadopt.py:203` 꼴).

| # | codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|---|
| 1 | `verify924` 의 '앞 검증기' 줄 꼬리가 첫 실행에서 `[]` → `['811']`, 끝 줄 그대로 | `verify924.py:408–419` 열람: `v811` 새 출력을 `scratch/p923/v811-after.out` 과 FAIL/BAD 줄·끝 줄로 맞대고, `v923` 은 목록 끝에서 돌아 그 파일들을 다시 씀; 지금 출력 16 행 `FAIL earlier verifiers: … []`, 끝 줄 `FAILURES 11 / 15` | ✅ 채택(내 오류 2): 935.1·935.2 의 9 에 상태 의존 예측을 적음 |
| 2 | 101 이 아니라 97(+`verify924` 1); 맞대는 것은 검사 줄과 끝 줄, INFO·사전 줄은 바뀜 | python: 출력 107, `v811` 4, 새 검증기 5, `verify924` 1 → 97; `verify893.py:386–391`(INFO 줄), `verify924` 15 행(사전 출력) 열람 | ✅ 채택(내 오류 1) |
| 3 | 상태 뒤집힘·`v811` 수는 맞음 | 935.1 의 술어 열람(앞의 `_grep65.out`·`verify811.py:14–55`); codex 의 메모리 모의는 근거로 쓰지 않음, 검증기가 실제 출력으로 맞댐 | ✅ 사실 확인(행동 변화 없음) |
| 4 | `verify928`·`930` 도구 검사는 편집이 지운 줄 다섯의 차례·머리 글을 지키면 참; 옛 줄을 재배치·삭제하지 말 것 | `verify928.py:418–437`·`verify930.py:410–432` 열람(차례대로 `zip`, `len(rem) == 5`, 시험은 `-` 줄 없음) | ✅ 채택: 935.2 의 2 에 고친 뒤 scratch 셈(차례 포함)을 이미 둠, 옛 줄을 옮기지 않음을 지킴 |
| 5 | 명령 462/232/230/232, 번호 450–461; 객체 안 경로는 상대 경로라 파일째 같음에 장애 없음 | `strings` 로 탐침 객체 셋을 봄: `src/src/machdep/i386/libc/<파일>.c` 뿐, run·출력 이름 없음 | ✅ 사실 확인(실제 셈은 도구 단정으로; 다르면 멈춤 규칙 유지) |
| 6 | §925 예외 출력은 §930 회귀 출력과 문서 해시 네 잎이 다름 | python: `scratch/p930/re925.json` 의 `inputs` 에서 DECISIONS 는 지금 해시와 다르고(`ce41023a` ≠ `cfbc3ffa`), 나머지 셋은 지금 같음(이 절에서 바뀜); `readme_ok`·`expected` 거짓 | ✅ 채택(내 오류 3): 935.2 의 8 을 고침 |
| 7 | `base_manifest_sha256` 검사를 명시할 것 | `m5_sparc_mpadopt.py:196–205` 열람(203 행: `m['base_manifest_sha256'] == STAGE_809_SHA == sha(STAGE_809 + '.manifest.json')`) | ✅ 채택(내 오류 4) |

### 935.5 결과(2026-11-22; D239·D240·D242 반영: libc SPARC 덮어쓰기 다섯, 226 + 6 객체 전체 재컴파일; 실기는 컴파일만, 07 본 트리 불변)
내 오류(먼저): 계획 단계의 오류 넷은 935.4 에 적고 코딩 전에 고쳤습니다. 코딩·실행 중 오류는 넷이었고, 모두 기록 전에 고쳤습니다.
1. 순서: 계획 935.2 는 07 기록(1)이 스테이지(3)보다 먼저인데, 덮어쓰기를 쓰기 전에 스테이지를 만들었습니다. `precheck_935` 가 '다른 파일 0' 으로 막았고, 남은 부분 스테이지는 지우지 않고 `scratch/p935/failed-stage-order`(+ `.out`)로 옮겼습니다. 그 뒤 계획 순서대로 다시 했습니다.
2. 반영 도구 `m4_sparc_libcadopt.py` 의 스테이지 검사에서 매니페스트 경로의 `src/` 를 잘라, 검사가 늘 거짓이 되게 썼습니다. 실행 전에 고쳤습니다.
3. 같은 도구의 README 검사가 46 행 꼬리 **전체**의 SHA 를 요구해, 뒤 계획이 문장을 덧붙이면 깨지게(시간 의존) 썼습니다. 이 절 문장의 길이(820 자)와 SHA 로 꼬리 앞부분만 맞대게 고쳤습니다(§930 도구의 '뒤 문장 허용' 꼴).
4. 같은 도구의 명령 대응이 libc 줄의 차례 바뀜을 잡지 못했습니다(합성 시험이 잡음). 짝마다 컴파일 줄의 출력 = 같은 차례의 EXPECT 이름, `-M` 줄 = 그 컴파일 줄의 `-M` 꼴임을 단정하게 고쳤습니다.
- **07 기록**(D239·D240·D242; 고치기 전 보존본 `scratch/p935/*.before935`, 쓴 스크립트 `scratch/p935/write935.py`):
  - 새 파일 다섯 `07_kernel/v183.34/sparc/src/machdep/i386/libc/{index,strchr,strrchr,memchr,strncat}.c`(SHA `d3e6f2c3`·`e3f8d154`·`462fbcba`·`4d8a89bb`·`b775a000`): §933 `v2`·§934 `s01` 탐침 파일의 표지 번호만 935 로 바꾼 글이고, 번호를 되돌리면 탐침 스테이지 파일과 바이트째 같습니다. APSL 고지를 지닙니다.
  - 차이 다섯 `06_reconstruction/evidence/sparc-{index,strchr,strrchr,memchr,strncat}.diff`(+3/−1, +3/−1, +2/−1, +8/−14, +1/−0).
  - PROVENANCE 끝 다섯 행(1335 → 1340 줄; 종류 `darwin01`, `strncat` 행에 Sun SCCS 문자열의 출처와 라이선스 판단은 사용자 몫(D242)), MODIFICATIONS 끝 다섯 행(870 → 875 줄), `v183.34/README.md` 46 행 끝 한 문장(61 분할 줄 그대로; 앞 덮어쓰기 경로 글자 없음). DECISIONS 는 고치지 않았습니다.
- **도구**:
  - `stage_sparc.py`(3400 → 3508 줄): `SPARC_C` 다섯(935; 42 항목), `STAGE_930`·`STAGE_930_SHA`·`LIBC*`, `libc_build`·`libc_restore`·`libc_number_back`·`precheck_935`, 선택 사슬 둘의 `PLAN >= 935`, 관문 사슬 `(930, STAGE_930)`, 허용 계획 935, 머리 설명 한 문단. 편집은 먼저 scratch 사본에 적용해 `verify928`·`verify930` 의 도구 셈을 모의했고(`_vtools_sim.out`: 두 셈 참, §930 판 대비 지운 줄은 예정한 다섯), 실제 파일은 그 사본과 바이트째 같습니다(편집 스크립트 `scratch/p935/edit_stage.py`).
  - `test_stage_sparc.py`: `test_libc_restore`·`test_precheck_935` 를 더했습니다(지운 줄 0). 70 시험 모두 통과(`scratch/p935/test_stage_sparc.out`).
  - 새 도구 `m4_sparc_libcadopt.py`(`cmd`·`compare`)와 `test_m4_sparc_libcadopt.py`(6 시험 통과, `scratch/p935/test_libcadopt.out`). §930·§932–§934 도구는 가져다 쓰기만 했습니다.
- **스테이지** `08_build/runs/tools/m3p935-stage`(매니페스트 `f90f31b1…`): 파일 891, `replaced` 67·`added` 9, 사전 검사 3/3. `m3p930-stage` 와는 libc 다섯만 다르고 출처는 SPARC 덮어쓰기입니다.
- **관문** `08_build/artifacts/m3p935/gates/gates.json`(`07f6b684…`): 60 개 모두 참. 새 이름은 `sparc930` 하나(`m3p930-stage` 매니페스트 재현), 그 밖은 §930 과 같습니다(`g1` 은 스테이지 이름만 다름).
- **실기**(`scratch/p935/run935.sh`, 출력 `run935.out`): `m3p935-cc` 462 명령 모두 0, 게시(1157 파일). 지문 앞 = 뒤 = §934 뒤(`999e6571…`). 실행 전 호스트 gnfsd CPU 0.0 %, UDP 2049 Recv-Q 0.
- **판정**(기록 `09_validation/reconstruction/m4-sparc-libc-adopt-20261122.json`, SHA `9f8aec40…`, 두 번 돌려 바이트째 같음): **받아들임**.
  - 226 객체는 `m3p930-cc` 와 짝마다 파일째 같고, 공유 명령 0–449 의 상태·`.err`·`.out` 도 같습니다.
  - libc 여섯(`index`·`strcat`·`strrchr`·`strchr`·`memchr`·`strncat`): 각 탐침 객체와 파일째 같고(§933 `v2`·§932 `k`·§934 `s01`), `-M`·컴파일 로그도 탐침 run 과 같습니다(stderr 0 B). 판정은 다섯이 사유 없는 OBJECT_MATCH, `strncat` 은 `supported (text and __data)`(`__data` 31 B 포함). **SPARC M4 장부를 처음 둠: 받아들임 6(모두 OBJECT_MATCH)**.
  - M5 는 그대로: 221 집계 189/28/2/2, 잔여 다섯 받아들임(§930 기록에서; 객체가 파일째 같음).
- **회귀**(`scratch/p935/regress.py`, 출력 `regress.out`): 86 일 모두 OK. 도구 칸 차이는 `stage_sparc.py` 하나뿐(§932–§934 는 도구 칸까지 같음). 예외 둘도 예측대로: §925 반영 비교는 기록 대비 여섯 잎, §930 출력 대비 문서 해시 네 잎(지금 파일의 해시)만 다르고, §929 비교는 §930 출력과 도구 칸 밖이 같습니다.
- **독립 검증** `scratch/p935/verify935.py`(출력 `verify935.out`) **ALL OK 13 / 13**(07:12–10:50, 3 시간 38 분; 출력 SHA `49d88290…`, 검증기 SHA `79c34ee9…`):
  - 07·덮어쓰기 다섯(스스로 구성, 번호 되돌림 = 탐침 파일)·차이 재생성, 스테이지·관문, 명령 줄(스스로 만듦), run 무결성(복사된 소스 트리 = 스테이지)·지문.
  - 226 짝과 공유 로그, libc 여섯 객체를 스스로 읽어 `__text` 낱말·`strncat` `__data` 31 B 를 원본과 맞댐, 탐침 객체와 파일째 같음·로그 같음, 자체 시험(비트 하나).
  - 기록 재현, 07 문서·D 행, 도구(바뀐 것은 `stage_sparc.py`·그 시험뿐)·시험 출력·회귀 출력, 계획 접두.
  - 앞 검증기: 돌리기 전에 얼린 사본 107(매니페스트 `35326d60…`)이 맞고, `verify934` 를 다시 돌렸습니다(사슬 전체; 반환 1, `FAILURES 8 / 9`). 107 출력 가운데 97 은 검사 줄과 끝 줄이 얼린 것과 같고, `v811` 넷은 스스로 만든 예측(덮어쓰기 61·PROVENANCE 76·MODIFICATIONS 81 줄 더함, 'project text only' BAD 다섯이 파일 차례대로, `SOME BAD 87`)과 같으며, `verify930`–`verify934` 다섯은 예측한 검사만 FAIL(16/18·8/9·9/11·7/9·8/9), `verify924` 는 앞 검증기 줄의 꼬리만 `['811']` 로 다릅니다(예측 `[]` 또는 `['811']`). 새 출력은 `scratch/p935/sweep-after`(107)에 두었습니다.
- **한계**: SPARC 컴파일만 했습니다(링크·부팅 없음). 꼴의 철자(지역 변수 꼴·`sccsid` 이름·`static`·주석)는 바이트가 정하지 못하며, 고른 꼴은 사용자 결정(D239·D242)입니다. `strncat` 의 `__data` 자리는 문자열 자리를 준 것입니다(§934). SPARC 원본의 소스 경로는 알 수 없습니다(STABS 없음; 같은 경로 덮어쓰기는 D240).
- **다음**(제안, 사용자 결정): M4 의 다음 단위를 정합니다(§931 의 후보: 64 비트 도우미 13 등). M5 에는 보류 둘(`kern_prot`·`ip_output`)이 남습니다.
