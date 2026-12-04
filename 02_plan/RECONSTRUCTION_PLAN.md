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

## 보관된 세부 계획 색인 (§11–789, §791–972)

§11–244 는 절 번호·내용을 바꾸지 않고 `02_plan/plans/` 의 보관 파일 세 개로 옮겼다(2026-10-03, 사용자 결정 D026). §245–320 도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-245-320.md` 로 옮겼다(2026-10-05, 사용자 지시 “완료된 작업은 완료 문서로 분리”). 기존 인용 "RECONSTRUCTION_PLAN.md N"(N = 11–244)은 아래 색인의 보관 파일에서 같은 번호 절을 찾는다. §321–373 도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-321-373.md` 로 옮겼다(2026-10-07, 사용자 지시 “완료된 작업은 완료 문서로 분리해도 됩니다”; 이 묶음 안의 진단 메모 §341·365·369·371 도 함께 옮김 — 이어지는 진단은 §374). §374 부터는 이 파일 끝에 이어 쓴다. 옮김 검증: 보관 파일 본문을 이어 붙이면 원래 줄과 같음(Python, 아래 숫자). §374–408(x86 마무리, L2·L3)과 §409–436(m68k M0–M3)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-374-408.md`·`plans/RECONSTRUCTION_PLAN-409-436.md` 로 옮겼습니다(2026-10-09, 사용자 지시 “완료된 작업은 알맞게 정리”). 이 옮김의 검증(Python): 두 보관 파일의 본문 1162·1736 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 63 줄을 더한 것과 같습니다. §437 부터는 이 파일 끝에 이어 씁니다. §437–447·§449–457(m68k M3 끝·M5)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-437-457.md` 로 옮겼습니다(2026-10-15, 사용자 지시 “완료된 내용은 정리”). §448 은 멈춘 절(사용자 결정 대기)이라 본문에 남겼습니다. 이 옮김의 검증(Python): 보관 파일 본문 1348 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 21 줄을 더한 것과 같습니다(색인 제목·머리 문단 두 줄 고침 포함). §458 부터는 이 파일 끝에 이어 씁니다. §448·§458–469(m68k M5 의 `ns_timer`·`in_pcb`…`nfs`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-448-469.md` 로 옮겼습니다(2026-10-16, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 에서 완료된 내용은 정리합니다”). §448 은 §468·§469 로 끝나 함께 옮겼습니다. 이 옮김의 검증 숫자는 아래 python 검사로 냈습니다(보관 본문 1343 줄). §470 부터는 이 파일 끝에 이어 썼습니다. §470–482(m68k M5 의 남은 객체 조사와 `kern_exit`…`miniMon`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-470-482.md` 로 옮겼습니다(2026-10-23, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 이 옮김의 검증(python): 보관 본문 1707 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 13 줄과 "현재 상태와 다음 일" 절을 더한 것과 같습니다(색인 제목·머리 문단 고침 포함). §483 부터는 이 파일 끝에 이어 썼습니다. §483–494(m68k M5 마무리)와 §495–508(m68k M4 시작)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-483-494.md`·`plans/RECONSTRUCTION_PLAN-495-508.md` 로 옮겼습니다(2026-10-24, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 이 옮김의 검증(python): 두 보관 본문이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 26 줄을 더하고 "현재 상태와 다음 일" 절의 M4 항목을 새로 쓴 것과 같습니다(색인 제목·머리 문단 고침 포함). §509 부터는 이 파일 끝에 이어 씁니다. §509–523(m68k M4: `mem`·`libc.s`·`monitor.s`·`machargs`·`in_cksum`·`in_bootp`)과 §525–538(`autoconf`·`kern_machdep`·`kdp_machdep`·`clock`·`nextdbgasm`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-509-523.md`·`plans/RECONSTRUCTION_PLAN-525-538.md` 로 옮겼습니다(2026-10-26, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). §524(`np.c`)는 1997 `nextdev/dma.h` 배치에 대한 사용자 결정을 기다리는 멈춘 절이라 본문에 남겼습니다(§448 과 같은 처리). 이 옮김의 검증(python): 두 보관 본문 1069·604 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 29 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §539 부터는 이 파일 끝에 이어 씁니다. §524(`np.c` — §543–549 에서 끝남)·§539–549(`machine_clock`·1997 `dma.h`·`dma.c`·`np.c`)와 §550–566(사운드 `snd_rcv`…`snd_dspqueue`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-524-549.md`·`plans/RECONSTRUCTION_PLAN-550-566.md` 로 옮겼습니다(2026-10-30, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 진행 중인 §567–569(`fd_subr.c`)는 본문에 남겼습니다. 이 옮김의 검증(python): 두 보관 본문 509·686 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 29 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §567 부터는 이 파일 끝에 이어 썼습니다. §567–579(floppy `fd_subr`·`fd_io`·`fd_driver`·`fd_cmds`)·§580–600(`next/machdep.c` 와 전체 `mon/global.h`)·§601–614(행 300–302·263·314·313 의 작은 단위들)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-567-579.md`·`plans/RECONSTRUCTION_PLAN-580-600.md`·`plans/RECONSTRUCTION_PLAN-601-614.md` 로 옮겼습니다(2026-10-30, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”). 진행 중인 §615–616(`pagemove` 와 함수 표 나눔)은 본문에 남겼습니다. 이 옮김의 검증(python): 세 보관 본문 457·615·789 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 1861 줄을 빼고 색인 48 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §617 부터는 이 파일 끝에 이어 씁니다. §615–622(`pagemove`·함수 표 나눔·`trap.c` 첫 진단·1997 `struct pcb`)·§623–636(`pcb.c`·`trap.c`)·§637–642(64 비트 보조 함수·`kernel_pmon.c`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-615-622.md`·`plans/RECONSTRUCTION_PLAN-623-636.md`·`plans/RECONSTRUCTION_PLAN-637-642.md` 로 옮겼습니다(2026-10-31, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”). 진행 중인 절은 없습니다. 이 옮김의 검증(python): 세 보관 본문 456·529·289 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §615 앞의 빈 줄과 그 뒤 1276 줄을 빼고 색인 28 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜와 다음 후보 줄 날짜를 고친 것과 같습니다. §643 부터는 이 파일 끝에 이어 씁니다. §643–655(`snd_stream`·`snd_unix`·`st`·1997 `scsi_ctrl`·`sg`)·§656–674(`sf_access`·`sd`·`scsi`·`sc`·`zscom`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-643-655.md`·`plans/RECONSTRUCTION_PLAN-656-674.md` 로 옮겼습니다(2026-11-01, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”; §664·§671 은 절 제목이 없어 색인에 없고, §663·§670 안의 결과 절로 함께 옮겨짐). 진행 중인 절은 없습니다. 이 옮김의 검증(python): 두 보관 본문 616·744 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §643 앞의 빈 줄과 그 뒤 1361 줄을 빼고 색인 30 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜·다음 후보 줄·SPARC 줄을 고친 것과 같습니다. §675–689(m68k M4 의 `if_bus`·`km`·`od`·`pmap`·`ev`)와 §723–729(`ev_ioctl`·`if_en`·`ev_kbd`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-675-689.md`·`plans/RECONSTRUCTION_PLAN-723-729.md` 로 옮겼습니다(2026-11-03, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”; §680·§684 는 절 제목이 없어 색인에 없고, §679·§683 안의 결과 절로 함께 옮겨짐). §690–722(다른 세션의 `ev_mouse` 단위 진단)는 그 단위가 아직 받아들여지지 않아 본문에 남겼고, 이어지는 이 세션의 §730–733 도 본문에 있습니다(§448·§524·§567 과 같은 처리; §723–729 는 그 사이에 끼어 있어 따로 옮김). 이 옮김의 검증(python): 두 보관 본문 1223·763 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §675 앞의 빈 줄과 그 뒤 1223 줄, §723 앞의 빈 줄과 그 뒤 763 줄을 빼고 색인 20 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜와 받아들인 객체·다음 후보·이벤트 단위 줄을 고친 것과 같습니다. §734 부터는 이 파일 끝에 이어 씁니다. §690–789(이미 따로 보관한 §723–729 제외)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-690-722.md`·`plans/RECONSTRUCTION_PLAN-730-739.md`·`plans/RECONSTRUCTION_PLAN-740-754.md`·`plans/RECONSTRUCTION_PLAN-755-771.md`·`plans/RECONSTRUCTION_PLAN-772-777.md`·`plans/RECONSTRUCTION_PLAN-778-789.md` 로 옮겼습니다(2026-11-09, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §690–722 는 그 단위를 §736 에서 받아들였으므로 함께 옮겼습니다. §759·§780 은 절 제목이 없어 색인에 없고, §758·§779 안의 결과로 함께 옮겨졌습니다. 이 옮김의 검증(python): 여섯 보관 본문의 줄을 이어 붙이면 §690 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 8 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §690 앞의 빈 줄과 그 뒤 줄을 빼고 색인 줄을 더하고 색인 제목·이 문단을 고친 것과 같습니다. §790 부터는 이 파일 끝에 이어 씁니다. §791–908(SPARC M0·M2·M3·M5)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-791-795.md`·`plans/RECONSTRUCTION_PLAN-796-808.md`·`plans/RECONSTRUCTION_PLAN-809-817.md`·`plans/RECONSTRUCTION_PLAN-818-841.md`·`plans/RECONSTRUCTION_PLAN-842-865.md`·`plans/RECONSTRUCTION_PLAN-866-889.md`·`plans/RECONSTRUCTION_PLAN-890-908.md` 로 옮겼습니다(2026-11-16, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 일곱 보관 본문의 줄을 이어 붙이면 §791 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 6 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §791 앞의 빈 줄과 그 뒤 줄을 빼고 색인 118 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 다음 후보 줄을 고친 것과 같습니다. §909 부터는 이 파일 끝에 이어 씁니다. §909–924(SPARC M5 다섯째 묶음: `disk_label`·`if_vtrip`·`tty` 의 탐침과 반영(D228–D230), `kern_prot` 넷째–여섯째 탐침(D231 보류), 남은 범위 조사, M5 잔여 `kalloc`·`ns_timer` 의 탐침과 반영(D232·D233), `kern_xxx` 탐침(D234))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-909-924.md` 로 옮겼습니다(2026-11-17, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 진행 중인 §925(D234 반영, 독립 검증 남음)와 §790(SPARC 총괄 계획)은 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 2030 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §909 앞의 빈 줄과 그 뒤 2030 줄을 빼고 색인 16 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §925 와 그 뒤 절은 이 파일 끝에 이어 씁니다. §925–935(SPARC M5 잔여 `kern_xxx`·`vm_unix`·`mach_process` 의 탐침과 반영(D234–D236), M4 범위 조사(D237·D238), 첫 M4 단위 libc 문자열 함수 여섯의 탐침과 반영(D239–D242))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-925-935.md` 로 옮겼습니다(2026-11-22, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 1113 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §925 앞의 빈 줄과 그 뒤 1113 줄을 빼고 색인 11 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §936–943(SPARC M4 의 앞 구간: 64 비트 도우미의 탐침과 `dihelp.c` 반영(D243–D251), 앞 구간 꼬리 `sparclib.s` 의 탐침과 반영(D252–D254), 트랩 표·시작·창 처리 `locore.s` 의 탐침과 반영(D255·D256))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-936-943.md` 로 옮겼습니다(2026-11-23, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 919 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §936 앞의 빈 줄과 그 뒤 919 줄을 빼고 색인 8 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §944–954(SPARC M4 의 가운데 구간: 범위 조사(§944, D257), 어셈블리 덩어리 `midasm.s` 의 탐침과 반영(§945·§946, D258·D259), 작은 키 C 일곱의 탐침(§947, D260; §949, D263)과 `checksum_16`·`ufs_machdep` 반영(§948, D261·D262), `kern_machdep`·`vm_machdep`·`mem`·`cons` 반영(§950, D264), `in_cksum` 의 RTL 덤프 진단·제자리 탐침·반영(§951–§953, D265–D267), 남은 단위 조사(§954, D268))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-944-954.md` 로 옮겼습니다(2026-11-27, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 786 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §944 앞의 빈 줄과 그 뒤 786 줄을 빼고 색인 11 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §955–972(SPARC M4 가운데 구간 M4-c 의 이어짐: 객체 통째 적격 다섯의 07 글 그대로 탐침(§955, D269; 지지 안 됨), 작은 넷 `next_table`·`next_exception`·`APM`·`miniMonMachdep` 의 바이트 탐침과 반영(§956·§957, D270·D271), `unix_startup` 의 탐침과 반영(§958·§959, D272·D273), 어셈블리 조각 `EventShmemLock.s`·`zsasm.s` 의 탐침과 반영(§960·§961, D274·D275), 남은 M4-c 다시 살핌(§962, D276), `kern_softint` 묶음의 탐침과 `kern_softint.c`·`machdep.c` 반영(§963·§964, D277–D279), `in_cksum` 구간(행 sparc-283)의 탐침과 `intr_iom.c` 반영(§965·§966, D280–D283), zs 묶음의 단위·경계 사실과 E `espdma` 탐침·반영(§967·§968, D284–D286), ZC 의 자료 경계·바이트 탐침(§969, D287), `_zslevel6intr` RTL 진단(§970, D288), `register short v` 단위 경로 탐침(§971, D289), `zs_common.c` 반영(§972, D290))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-955-972.md` 로 옮겼습니다(2026-12-04, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 1390 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §955 앞의 빈 줄과 그 뒤 1390 줄을 빼고 색인 18 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §973 부터는 이 파일 끝에 이어 씁니다.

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

## 현재 상태와 다음 일 (2026-12-04)

- m68k 는 M7·M8 까지 끝났습니다. 지금의 07 로 한 번에 다시 만든 커널이 원본과 바이트 단위로 같고(§787, run `m7p787-cc1`·`m7p787-ln1`), QEMU 에서 Workspace 까지 부팅합니다(§788). 아래 2026-11-03 항목의 m68k 수치(M5 206/208, 코드 차이가 남은 객체 2 개, M4 67 개)는 그 시점의 기록이며, 지금은 M5 코드 검증 208/208, M4 76 개입니다.
- SPARC 는 §790 총괄 계획에 따라 M0·M2·M3 를 마치고, M5 는 보류 둘만 남기고 M4 를 진행 중입니다(§791–972 는 보관). M5 221 단위 집계는 OBJECT_MATCH 189 + CODE+BSS_INFERRED 28 + L1_RESOLVED_MATCH 2, 남은 2(`kern_prot`(D231 보류)·`ip_output`(보류))이고, M5 잔여 다섯 단위(§919)는 모두 받아들였습니다(`kalloc`·`ns_timer` 는 CODE+BSS_INFERRED §921·§923, `kern_xxx`·`vm_unix`·`mach_process` 는 OBJECT_MATCH §925·§928·§930). M4 는 §931 에서 범위를 정했고(M4 198,596 B, M6 219,116 B), 앞 구간 [0xf0002000, 0xf000885c) 의 원본 기호 82 를 모두 받아들였습니다(SPARC M4 장부 82, 모두 OBJECT_MATCH: libc 문자열 함수 6 §935(D239·D240·D242), 64 비트 도우미 14 `dihelp.c` §939(D251), 앞 구간 꼬리 30 `sparclib.s` §941(D254), 트랩 표·시작·창 처리 32 `locore.s` §943(D256)). 가운데 구간 M4-c(0xf0094288–0xf00c5f30, §944 에서 범위 조사)에서는 어셈블리 덩어리 224 `midasm.s` §946(D259)와 작은 키 C 일곱(`checksum_16`·`ufs_machdep` §948(D261·D262), `kern_machdep`·`vm_machdep`·`mem`·`cons` §950(D264), `in_cksum` §953(D267; §951 RTL 덤프 진단, §952 제자리 탐침))을 받아들여 SPARC M4 장부가 82 → 306 → 309 → 322 → 323 입니다(모두 OBJECT_MATCH). §954 조사에서 M4-c 의 키 있는 행 57(33,524 B)이 남았고, 객체 통째 탐침 적격 다섯(m68k `next_table`·`next_exception`·`APM`·`miniMonMachdep`, x86 `unix_startup`)을 찾았습니다. 이어 §955–972 에서 작은 넷 §957(D271)·`unix_startup` §959(D273)·`EventShmemLock.s`·`zsasm.s` §961(D275)·`kern_softint.c`·`machdep.c` §964(D278·D279; `machdep` 13 은 CODE+BSS_INFERRED)·`intr_iom.c` §966(D282·D283)·`espdma.c` §968(D286)·`zs_common.c` §972(D290; §970 RTL 진단으로 `register short v`)를 받아들여 SPARC M4 장부가 323 → 341 → 343 → 351 → 366 → 380 → 383 → 392(OBJECT_MATCH 379 + CODE+BSS_INFERRED 13)입니다. 다음은 D285 차례대로 zs 묶음의 남은 단위 ZA 이며, M9(L4 회귀 시험)는 보류입니다(D181).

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

## 973. M4-SPARC-43 — D293: ZA(zs 묶음의 비동기 줄 쪽)의 바이트 탐침(코딩 전 계획, 2026-12-04; 07 불변, 실기는 컴파일만; §969 꼴)

### 973.1 사실(python; `scratch/p973/facts973.py` → `_facts.out`(§967 의 것을 구역만 바꿔 씀), `facts973b.py` → `_factsb.out`(더 엄격한 참조 훑기), `_calc.out`, 풀이 `_dis.out`(`scratch/p963/dis963.py`))
- **텍스트**: [0xf00b9654, 0xf00bac54) 5,632 B, 함수 21, 이어져 있고 모두 외부 이름입니다. 앞은 E 의 끝 `_espdmaintr`(0xf00b9648, 12 B; 끝 = 0xf00b9654), 뒤는 ZC 의 첫 함수 `_zsidentify`. ZC(2,172 B)의 2.59 배입니다.
  - `_zsa_attach` 84, `_zsgetspeed` 148, `_zsopen` 772, `_zsclose` 348, `_zsread` 80, `_zswrite` 80, `_zsselect` 48, `_zsioctl` 696, `_dmtozs` 60, `_zstodm` 60, `_zsparam` 836, `_zsstart` 392, `_zsstop` 84, `_zsmctl` 192, `_zsa_txint` 144, `_zsa_xsint` 184, `_zsa_rxint` 252, `_zsa_srint` 120, `_zsa_softint` 40, `_zspoll` 184, `_zsa_process` 828.
  - 밖에서 부르는 곳: `_consconfig` → `_zsgetspeed`, `_kbdopen`·`_msopen` → `_zsopen`.
- **참조**(엄격한 훑기: sethi 레지스터를 같은 레지스터 기준의 즉시값 load/store·add/or 가 쓸 때만 세고, 그 사이 레지스터가 덮이면 버림; 앞 훑기(`_facts.out`)의 `__bss`·`_a_flts+…`·`_scsi_capstrings+…` 따위는 `sll`·`and` 의 즉시값을 잘못 센 것): 공통 `_zs_tty`(544 B = 136 × 4)·`_zsaline`(1,136 B = 284 × 4)·`_zssoftCAR`·`_zssoftpend`·`_rconsdev`·`_active_u`·`_lbolt`; 자료 `_linesw`·`_kbddev`·`_kbddevopen`·`_ttlowat`; ZA 자료 `_zs_speeds`·`_zsticks`·`_zsops_async`(와 그 +24 = G11 320); 텍스트 주소 `_zspoll`·`_zsstart`·`_ttrstrt`(timeout 인수). `__bss` 참조는 없습니다.
- **자료**(G11 = 0xf011f9c8; P4 의 ZA 쪽): 0xf011facc(G11 260)부터 64 B([260, 324)) 또는 68 B([260, 328)) — 324 의 0 낱말은 ZA 의 쓰지 않는 정적 변수인지 ZC 의 8 B 맞춤 틈인지 바이트로 갈리지 않습니다(§969).
  - `_zs_speeds` 0(16 개 반낱말: 0, 0x0bfe, 0x07fe, 0x0572, 0x0478, 0x03fe, 0x02fe, 0x01fe, 0x00fe, 0x007e, 0x0053, 0x003e, 0x001e, 0x000e, 0x0006, 0x0002), `_zsticks` 32(값 3), `_zsops_async` 36(포인터 여섯 → `_zsa_attach`·`_zsa_txint`·`_zsa_xsint`·`_zsa_rxint`·`_zsa_srint`·`_zsa_softint`), 60 은 기호 없는 낱말 값 1(`_zsopen` 만 읽고 0 을 씀: "처음 한 번" 깃발), 64 는 0.
  - 문자열은 없습니다. 앞(G11 256)은 E 자료의 끝, 뒤(G11 328)는 ZC 의 국소 낱말(0)과 `_zs_ops`(1)입니다.
- **공통 배치**(§967): 줄 1 `_nzs`·`_zsaline`·`_zssoftCAR`·`_zssoftpend` 은 ZA 가 새로 두는 자리, `_zs_tty` 는 앞 객체가 둔 자리입니다(링크 차례의 일이며 이 탐침의 관문은 아닙니다).
- **바탕**: 지금의 SPARC 스테이지는 `m3p972-stage`(manifest 2b9b3191, §972 기록의 입력과 같음), 기록 `m4-sparc-zc-adopt-20261204.json`(8f2635b3), 지문 기준 `08_build/artifacts/m3p972/tools-post.txt`.

### 973.2 방법(§969 꼴)
1. **도구** `10_tools/reconstruction/m4_sparc_zam.py` 를 `m4_sparc_zcm.py`(바꾸지 않음)에서 `scratch/p973/derive_zam.py` 의 개수 단정 치환으로 만듭니다. 시험 `test_m4_sparc_zam.py`(§969 의 시험 꼴, 음성 시험 포함).
   - 바탕 `m3p972-stage`·SHA(§972 기록의 입력으로 단정), 기록 972(8f2635b3), 지문 기준 m3p972, 되풀이 한도 `MAX_ITER = 8`, 이웃 (`_espdmaintr` 0xf00b9648 12)·(`_zsidentify` 0xf00bac54), 경로 `src/bsd/dev/sparc/zs_async.c`(임시 이름), 키 `A1`, 함수 21(위 표), `LOCAL_TEXT = []`.
   - 자료: `DATA = 0xf011facc`, 원본 구간 68 B, 객체 `__data` 는 64 또는 68 B(`DATA_LEN = (64, 68)`; 68 보다 짧으면 남은 원본 바이트가 0 이어야 함 — §965 의 `data_check` 그대로), 외부 정의 셋(`_zs_speeds` 0·`_zsticks` 32·`_zsops_async` 36), 국소 정의 하나(60, 4 B, 원본 값 1), 문자열 0, `__data` 재배치 주소 정확히 [36, 40, 44, 48, 52, 56](대상 여섯), 앞 8 B(G11 252–260)·뒤 8 B(G11 328–336) 고정. ZC 의 `"zs"`·끝 낱말 0·정확한 크기 단정은 ZA 판(`data_check_a`)으로 바꿉니다.
   - 컴파일 줄: §969 와 같은 x86 G1X `machdep.c` 줄의 SPARC 판(소스만 옮김; `-M` 과 컴파일 둘, run `m4p973-sparc-pNN`). 판정은 §969 그대로(관문, 고정 자리의 L1, 재배치를 아는 자료 검사, stderr 빈 것).
2. **후보 글** `scratch/p973/iter/pNN/zs_async.c` 를 원본 바이트에서 씁니다(D024·D237; SunOS 소스는 보지 않음, 참고 텍스트 없음). 구조체·필드·매크로 이름은 임시이며 ZC 의 `struct zscom`·`struct zsops` 등은 같은 배치로 이 파일 안에 다시 둡니다(07 머리 파일은 만들지 않음). `struct tty` 는 스테이지의 머리를 씁니다(배치는 컴파일 결과로 확인).
3. **되풀이**: 한 run 에 후보 하나, 비교 두 번이 바이트로 같아야 기록. 지지(OBJECT_MATCH, 함수 21 모두 MATCH, 자료 검사 참, stderr 빈 것)되거나 8 번에 닿으면 멈추고 결과를 적습니다. 기록 `09_validation/reconstruction/m4-sparc-zam-973-20261204.json`(마지막 되풀이), 되풀이마다 `scratch/p973/cmp-pNN-{1,2}.json`.
4. **검증**: 독립 검증 `scratch/p973/verify973.py`(§969 검증기 꼴, 프로젝트 도구 없이 원본·객체를 직접 읽고 재배치를 풀어 고정 자리에서 맞댐). 앞 검증기(D246) verify972 본문 예측: 이 절은 07·문서·`stage_sparc.py` 를 바꾸지 않으므로 ALL OK 33 / 33.

### 973.3 하지 않는 것
- 07 변경·받아들임(따로 사용자 결정), 링크·부팅, 커밋, M6.
- 324 낱말의 주인(ZA 68 B 꼴 대 ZC 맞춤 틈)을 단정하는 것: 탐침은 64·68 둘 다 받습니다.
- 컴파일러 소스에 기댄 단정, SunOS 소스.

### 973.4 교차검토(codex, 973.1–973.3 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. 텍스트 사실(범위, 함수 21 의 이름·주소·크기, 이어짐, 이웃, 모두 외부) 맞음 | 내 `_calc.out`(python: 합 5,632, 이어짐 참, 끝 0xf00bac54, 모두 ext, `_espdmaintr` 끝 = ZA 시작) | ✅사실 |
| 2. 자료 사실 맞음; 앞 8 B `73746572730a0000`, 뒤 8 B `0000000000000001`; 320·324 에 기호 없음 | 내 python(`OrigImg`): G11 252–260 = `73746572730a0000`, 328–336 = `0000000000000001`, [256, 340) 의 기호는 260·292·296·332 뿐 | ✅채택: BEFORE·AFTER 를 이 값으로 둡니다 |
| 3. 참조 이름은 맞으나 훑기는 어림셈; "`__bss` 참조 없음" 은 "이 구역에서 찾은 주소 참조가 없음" 으로 좁힐 것; 공통 크기는 다음 기호까지의 거리 | `_factsb.out` 과 `facts973b.py` 를 다시 읽음(분기·호출을 가로질러 상태를 이어감) | ✅채택: 973.1 의 그 말은 이 뜻으로 읽습니다(관문은 이 목록을 단정하지 않음) |
| 4. `facts973b.py` 는 빠짐없는 목록이 아님; 직접 호출 외부(`_timeout`·`_splzs`·`_zszread`·`_zsopinit` 등)는 따로; 관문은 원본 이름의 COMMON 과 값 0 의 외부 미정의만 받음 | `_facts.out` 의 "calls out"; `m4_sparc_zcm.py` 의 `others_ok`(원본 이름의 COMMON·값 0 UNDF) | ✅사실(행동 바뀜 없음) |
| 5·6. 바꿀 상수·함수 목록(바탕·SHA 2b9b3191…·지문·기록 972·이웃·경로·키·함수·자료·문자열 0·`ZS_STRING` 없앰·국소 60 값 1·재배치·앞뒤·이름 함수·`base_check` 의 계획 972·manifest 973·`original_facts`·`data_check_a`·`previous_ok`·결정 D293·한계 글) | `m4_sparc_zcm.py` 전체를 이 세션에서 읽음; SHA 는 내 `_calc.out` | ✅채택: 파생 스크립트가 이 목록을 개수 단정으로 바꿉니다 |
| 7. `DATA_LEN = (64, 68)` 을 지금 꼴로 두면 65·66·67 도 통과; 크기는 집합 {64, 68} 로; 후보의 정확한 크기·끝 낱말 0 단정은 없앨 것(64 B 후보의 끝은 `00000001`) | `m4_sparc_zcm.py` 126 행(`DATA_LEN[0] <= size <= DATA_LEN[1]`), 182 행(`len(db) <= len(orig)`), 199 행(정확한 크기) | ✅채택: `DATA_SIZES = (64, 68)` 집합 판정, 원본 구간 68 B·남은 꼬리 0 검사·재배치 주소 정확 판정은 그대로 둡니다 |
| 8. 64 B·4 B 맞춤이 자연스러움(0xf011facc 는 4 의 배수, 8 의 배수 아님); 그러나 "국소 정의 정확히 하나" 는 64 에 둘째 정적을 둔 68 B 후보를 막음 | python: 0xf011facc % 8 = 4; `m4_sparc_zcm.py` 147 행 | ✅채택: 국소 정의는 크기 64 이면 [60], 68 이면 [60, 64](64 는 원본에서 0·기호 없음) 만 받습니다. 어느 쪽이 지지돼도 324 의 주인은 정해지지 않습니다 |
| 9. 시험은 구조째 고칠 것(맞춤 기본 2, 64/68 통과·65–67 거절, 가짜 미정의 `_zsops_async` 는 ZA 에서 정의가 되니 바꿀 것, 고정 기호 번호 대신 이름으로 찾기) | `test_m4_sparc_zcm.py` 전체를 읽음(`dalign=3`, `s[9]`, `_zsops_async` UNDF) | ✅채택: `test_m4_sparc_zam.py` 는 새로 씁니다 |
| 10. `struct tty` 136 B(`t_oproc` 36·`t_addr` 52·`t_dev` 56·`t_state` 64·`t_line` 71); ZC 의 필드 폭(`char zs_flags`) 유지; 첫 열림 깃발은 1 로 초기화; 한도 8 은 탐색 한도일 뿐 | 스테이지 `bsd/sys/tty.h` 48 행부터 읽음; `zsa_attach` 풀이(`st %i0,[%g3+52]`, `sth …,[%g3+56]`)와 맞음. 136 은 컴파일로 확인할 일 | ⚖️부분채택: 배치는 탐침 컴파일로 확인합니다(지금은 단정하지 않음) |

### 973.5 결과(2026-12-04; 07 불변, 탐침 지지)
- **내 잘못**: (a) `scratch/p973/derive_zam.py` 의 남김 검사가 새 도구 머리 설명의 이웃 주석(`plan 972 zs_common.c`)까지 막았습니다. 그 한 곳만 개수 1 로 단정하도록 고쳐 다시 돌렸습니다(첫 실행은 쓰기 전에 멈춤). (b) 실기 전에 호스트 cpp 로 머리 파일 문법만 미리 보려 했으나 NeXT 시스템 머리(`ARCH_INCLUDE`)가 없어 그만두었고, 그 과정에서 띄운 파일 찾기(`find /`)는 곧 멈췄습니다(출력 파일 `hostcpp.out` 은 지움; 판정에 쓰지 않음). (c) 계획 973.2 의 "되풀이마다 비교 두 번" 을 p01–p04 는 p05 뒤에 몰아서 했습니다(두 번째 비교 모두 첫 번째와 바이트로 같음). (d) `verify973.py` 첫 실행이 따옴표 하나로 구문 오류였고, 결과가 나오기 전에 고쳤습니다.
- **도구**: `10_tools/reconstruction/m4_sparc_zam.py`(472 줄; `m4_sparc_zcm.py` 는 바꾸지 않음, = §969 기록의 SHA), 시험 `test_m4_sparc_zam.py` 9 OK(`scratch/p973/test_zam.out`; 크기 집합 {64, 68}·국소 [60]/[60, 64]·dalign 3·재배치 주소 음성 시험 포함). 실행 `scratch/p973/run973.sh`(§969 의 것에서 개수 단정 치환).
- **되풀이 5 번**(한도 8; `scratch/p973/iter.tsv`, 비교 `cmp-pNN-{1,2}.json` 모두 쌍끼리 바이트로 같음):
  - p01(81cdc8ff): 첫 컴파일에서 stderr 없음, 텍스트 5,620 B(−12), 21 함수 가운데 18 개 크기 같음.
  - p02(42b170a6): zsopen(`t_ospeed = t_ispeed = …` 연쇄 대입), zsioctl(두 번째 switch 에서 'z' ioctl 셋을 맨 앞 case 로), zsstart(`za_ocnt0 = za_ocnt = cc`), zsstop(조건 반전), zsa_process(`c` 에 먼저 담아 `l_rint` 호출), zsparam(옛 속도·되풀이 셈·새 속도를 int 하나로) → 5,628 B, zsparam 만 −4.
  - p03(69418320): zsparam 의 wr1·wr3 를 `u_char` 에서 `int` 로(상수만 대입되어 마스크가 없고 복사만 남는 꼴) → 5,632 B, 20 함수 MATCH, zsparam 8 B(수신 FIFO 를 세 번 버리는 읽기의 대상 레지스터).
  - p04(be37f8b3): 그 읽기를 대입 없는 식 문장으로 → 같은 8 B(되돌림).
  - p05(c9b71ded): 받는 변수를 `register u_char c` 로 → **supported**: L1 OBJECT_MATCH(이유 없음), 21 함수 모두 MATCH, `__data` 64 B(외부 셋 0·32·36, 국소 `_zsfirst` 60 값 1, 재배치 VANILLA 여섯 36–56, 덮지 않은 원본 [64, 68) = 0), stderr 둘 다 빈 것.
- **324 낱말**: ZA 객체 `__data` 는 64 B·맞춤 2², §972 의 ZC 객체(`V972__S4_023__zs_common.o`) `__data` 는 맞춤 2³ 입니다. ZA 끝 0xf011fb0c 는 8 의 배수가 아니므로 ZC 가 0xf011fb10 에서 시작하려면 4 B 틈이 생깁니다(python). 원본의 0 낱말과 맞는 설명이지만 링크 차례의 증명은 아닙니다.
- **기록**: `09_validation/reconstruction/m4-sparc-zam-973-20261204.json`(ff709729, = `cmp-p05-1.json`).
- **검증**: 독립 검증 `scratch/p973/verify973.py`(§969 검증기의 Mach-O 읽기·재배치 평가를 그대로 옮김): **ALL OK 33 / 33**(`scratch/p973/verify973.out`). 앞 검증기(D246) verify972 본문: **ALL OK 33 / 33**(`scratch/p973/verify972-body.out`; 973.2 예측대로).
- **한계**: 컴파일만(링크·부팅 없음), 탐침 스테이지에서만; 07 은 바뀌지 않았습니다(`git status 07_kernel` = 로컬 reboot.h 뿐). 파일·구조체·필드·매크로·국소 이름은 임시입니다. 지지된 탐침은 받아들임이 아닙니다.
- **다음**: 07 반영(§972 꼴: `zs_async.c` SPARC 덧씌움, `stage_sparc.py` 의 고정·사전검사, 반영 비교, M4 장부 392 → 413 예정)은 사용자 결정 뒤 따로 계획합니다.

## 974. M4-SPARC-44 — D294 반영: `zs_async.c` 를 SPARC 덮어쓰기 새 파일로, 255 + 1 객체 전체 재컴파일(코딩 전 계획, 2026-12-04; 실기는 컴파일만, 07 본 트리 불변; §972 꼴)

### 974.1 사실(python; `scratch/p974/_facts.out`, 스크립트 `scratch/p974/facts974.py` = §972 의 것을 ZA 이름·바탕 972·기록 973 으로 고쳐 씀; 예측 셈 `scratch/p974/_calc.out`)
- **받아들일 글**: §973 p05 `scratch/p973/iter/p05/zs_async.c`(c9b71ded, 808 줄, ASCII, 모드 664). 탐침 객체 `08_build/runs/m4p973-sparc-p05/out/P973p05__A1__zs_async.o`(642bf036; stab 836; `__text` 5632·`__data` 64; 재배치 311·6). 탐침 로그: `-M` stdout 1555 B, 컴파일 stdout 0 B, stderr 둘 0 B. 기록 `m4-sparc-zam-973-20261204.json`(ff709729 = `cmp-p05-1.json` = `cmp-p05-2.json`; plan 973, decision `['D285', 'D293']`, iteration p05, `run` 키 없음, supported). 탐침 명령 `08_build/runs/tools/m4p973-sparc-p05.cmd`(902828b9), 지문 `08_build/artifacts/m4p973/p05-tools-post.txt`(999e6571; 둘 다 기록 입력과 같음).
- **탐침 경로 = 받아들임 경로**: §973 은 글을 `m3p972-stage` 사본의 `src/bsd/dev/sparc/zs_async.c` 에 두고 컴파일했습니다(`m4_sparc_zam.REL`). 그래서 반영 run 의 `-M` 줄은 탐침과 같고, 컴파일 줄은 출력 이름만 다를 것입니다(§972 와 같은 꼴).
- **07 자리**: `07_kernel/v183.34/sparc/src/bsd/dev/sparc/zs_async.c`, common 덮어쓰기·07 본 트리의 같은 경로 모두 없음. 디렉터리에는 `EventShmemLock.s`·`espdma.c`·`zs_common.c` 가 있고 셋 모두 추적됨(§972 커밋 뒤). 그래서 새 파일은 `git status` 에 `??` 로 보일 것입니다.
- **바탕 run** `m3p972-cc`: RUN 508·EXPECT 255, 마지막 `V972__S4_023__zs_common.o`, cmd 1842e72e, 주석 줄 1, `zs_async` 0 번, S4 열쇠 23 개(끝 S4_023); DONE `m3p972-cc 508`.
- **스테이지** `m3p972-stage`: 907, `replaced` 73·`added` 25, 사전 검사 3, manifest 2b9b3191(`zs_async` 없음). **관문** 74(모두 참, plan 972).
- **`stage_sparc.py`** 3899 줄(bbe2538f), `SPARC_C` 64(마지막 `zs_common.c` 972), 허용 계획 61 개(끝 964·966·968·972). 바뀔 옛 줄 다섯: 328(`SPARC_C` 끝), 2380(`ts`), 2381(`pre`), 3694(관문 사슬 끝), 3882(허용 계획). 더할 자리: 머리 설명 216 줄 뒤, `ZC972` 1978 줄 뒤, `def cmd_cmd` 3560 줄 앞. 시험 파일 3967 줄, 시험 84(4eb3a2ca).
- **문서**: PROVENANCE 1362 행, MODIFICATIONS 897 줄, README 줄바꿈 60·항목 61(46 번째 항목 끝 `` `--plan 972` 부터 스테이징됩니다. ``); 셋 모두 `zs_async` 없음.
- **M4 장부** 392(OBJECT_MATCH 379·CODE_BSS_INFERRED 13; 기록 972 8f2635b3). `m3p974-cc`·`m3p974-stage`·`08_build/artifacts/m3p974`·`m3p974-cc.cmd`·`08_build/runs/LOCK` 은 없습니다. Git HEAD `e0c141b69`.
- **앞 검증기 기준점**(D246): `scratch/p973/verify973.out`(6ef8c006), ALL OK 33 / 33. verify973 에는 앞 검증기 절이 없으므로 본문 = 파일 전체입니다.
- **예측 셈**(python): 스테이지 908·`added` 26, 관문 75, RUN 510·EXPECT 256(새 줄 자리 508·509), 장부 413(OBJECT_MATCH 400·CBI 13), `SPARC_C` 65, 허용 계획 62, 시험 85, 회귀 101, PROVENANCE 1363·MODIFICATIONS 898, README 앞 토큰 35.

### 974.2 방법(§972 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_zaadopt.py`, `m4_sparc_zcadopt.py` 에서 `scratch/p974/derive_zaadopt.py` 로 만듦)
1. **07 기록**(`scratch/p974/write974.py`; 단정 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 = p05 글에서 머리 주석 8–11 줄(네 줄)만 아래 네 줄로 바꾼 것(줄 수 808 그대로, 다른 줄 바이트째 같음, 10 B 늘어남, 새 줄 최대 71 자; SHA efc01ded…; 모드 644):
     ` * plans 973-974 (authored, D024/D237, D293-D294): written from the` / ` * original OPENSTEP 4.2 SPARC kernel text [0xf00b9654, 0xf00bac54) and` / ` * its data [0xf011facc, 0xf011fb0c).  The structure, field, macro and` / ` * static names are provisional (the original keeps no local names).`
   - 자료 끝을 0xf011fb10 에서 0xf011fb0c 로 고치는 까닭: §973 에서 객체 `__data` 는 64 B 이고(0xf011facc + 64 = 0xf011fb0c, python), 나머지 4 B 0 낱말은 ZC 의 8 B 맞춤 틈으로 설명되었습니다(973.5). 탐침 글의 0xf011fb10 은 68 B 가정 때의 값입니다.
   - 주석 줄만 바뀌고 줄 수가 같으므로 객체의 코드는 탐침과 같을 것으로 예상합니다(반영 비교로 확인; 예상일 뿐).
   - PROVENANCE 한 행(7 칸) `authored`: D024, SPARC 전용 새 파일, D237·D285·D293·D294; 출처 칸 `(none; written from the original bytes)`; 가칭 이름들과 `__data` 60 의 가칭 국소 정적(값 1); `_zs_speeds`·`_zsticks`·`_zsops_async` 초기값은 원본 `__data` 바이트(D237); 범위(텍스트 [0xf00b9654, 0xf00bac54) 5632 B 의 이름 21, `__data` 0xf011facc 64 B); 324 낱말은 ZC 맞춤 틈으로 설명될 뿐 증명이 아님; 단위 ZA 는 단서이지 원래 파일 경계의 증명이 아님(D287 나눔 P4); 파일 SHA; 기록 둘(§973·§974).
   - MODIFICATIONS 한 행(`| 2026-12-04 | `, `plan 974 (D294)`, 근거 칸 §973 기록).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 60 그대로; 새 경로·`--plan 974` 각 한 번; 앞 토큰 35 개(§972 의 33 + `zs_common.c` 경로·`--plan 972`)는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯): 머리 설명 §974 문단, `SPARC_C` 한 항목(`'src/bsd/dev/sparc/zs_async.c': 974`), 상수 `STAGE_972`·`STAGE_972_SHA`(2b9b3191…)·`ZA974 = {경로: SHA}`, `precheck_974`(`precheck_972` 꼴, 3), 사슬 `ts`·`pre`, 관문 `(972, STAGE_972)`(75, 새 `sparc972`, 조건 `PLAN >= 974`), 허용 계획 974. 시험 `test_precheck_974`(84 → 85; 변형 고정 글은 ZA 글 안에 한 번 있는 줄을 python 으로 골라 씀). 고치기 스크립트 `scratch/p974/edit_stage974.py` 는 difflib 로 바뀐 옛 줄이 [328, 2380, 2381, 3694, 3882] 임을 단정합니다.
3. **스테이지** `m3p974-stage` 예측 908·`replaced` 73·`added` 26, 사전 검사 3. **관문** 75.
4. **명령** `m3p974-cc`: `m3p972-cc` 줄(`V972__` → `V974__`, 출력 낱말만) 다음에 §973 p05 두 줄(`-M` 그대로, 컴파일 줄 출력만 `P973p05__A1__zs_async.o` → `V974__S4_024__zs_async.o`). 탐침 두 줄은 `m4_sparc_zam.commands('05')` 로 만들고, 얼린 `m4p973-sparc-p05.cmd` 와 같음을 단정합니다. RUN 510·EXPECT 256.
5. **실기** `scratch/p974/run974.sh`(§972 꼴; 바꿀 자리 수는 python 으로 셈하고 단정). 돌리기 전 LOCK·gnfsd. 지문 기준 `08_build/artifacts/m4p973/p05-tools-post.txt`.
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-za-adopt-20261204.json`):
   - 255 객체가 `m3p972-cc` 와 파일째 같고, 명령 0–507 의 상태·로그가 같음.
   - 새 객체: 코드 뷰가 §973 p05 탐침 객체와 같음(판정 조건; 파일째 같음과 stab 은 기록만), `-M`·컴파일 로그가 탐침과 바이트째 같고 stderr 빈 것, `m4_sparc_zam` 의 `original_facts`·`gates`·`data_check_a`·L1(고정 자리)·`judge` 로 `supported`.
   - 07 파일(= p05 글 + 머리 네 줄), PROVENANCE·MODIFICATIONS·README·D293·D294 행, 스테이지·관문.
   - **M4 장부** 392 → 413(이름 21 모두 OBJECT_MATCH; OBJECT_MATCH 400·CBI 13).
7. **시험** `test_m4_sparc_zaadopt.py`(§972 의 꼴; `overlay_from_probe` 의 머리 틀림·머리 밖 바뀜 음성 시험 포함). **회귀** 100 + §972 반영 비교 = 101(`scratch/p972/regress.py` → `scratch/p974/regress.py`, 새 일 `('m4_sparc_zcadopt.py', 'compare', 972)`, 기준 `scratch/p972/re%d.json`, plan 925 기준 `scratch/p972/re925.json`, 도구 칸 차이는 `stage_sparc.py` 만 허용, `ALL True 101` 아니면 종료 1). **독립 검증** `scratch/p974/verify974.py`(§972 검증기 꼴, 프로젝트 도구 없음; 새 객체 재배치를 직접 풀어 고정 자리에서 원본과 같음: 텍스트 원시 311·자료 6).
   - **앞 검증기**(D246) verify973 본문(= 전체) 예측: "git status of 07 = only the local reboot.h …" 와 "07: no zs_async file anywhere …" 둘만 BAD, `FAILURES 31 / 33`. 기록 973 의 도구 목록에는 `stage_sparc.py` 가 없으므로 도구 SHA 검사는 참으로 남는다고 봅니다(실행으로 확인).

### 974.3 하지 않는 것
링크·부팅은 하지 않습니다. 커밋은 하지 않습니다. 다른 단위와 앞 기록·도구·검증기는 건드리지 않습니다. 탐침 글의 코드 줄은 바꾸지 않습니다(머리 주석 네 줄만).

### 974.4 교차검토(codex, 974.1–974.3 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. 974.1 의 사실·수·줄 번호(328·2380·2381·3694·3882, 216·1978·3560)·해시가 모두 맞음(3–18) | 내 `scratch/p974/_facts.out` 의 같은 줄과 대조(codex 는 같은 스크립트를 다시 돌림) | ✅사실 |
| 2. 예측 수(908·26·75·510/256·413 = 400 + 13·65·62·85·101·1363·898·토큰 35)와 07 글(8–11 줄, 808 줄, +10 B, efc01ded…)이 맞음; 자료 끝 0xf011fb0c 는 64 B `__data` 와 맞고, ZC `__data` 맞춤 2³ 이라 4 B 틈(19–22) | 내 `scratch/p974/_calc.out`(같은 수·SHA) | ✅사실. 맞춤 틈은 원본 소유의 가설로 남깁니다(974.2 와 같음) |
| 3. 반영 도구는 탐침 API 를 반복 번호로: `PROBE_NN = '05'` 와 `ZAM.cand/out/rid/commands(PROBE_NN)`(23) | `m4_sparc_zam.py` 69–74·241–243 을 엶 | ✅채택 |
| 4. 기록 술어는 새로 씀: 기록 973 에 `run` 키·unit `probe_supported` 가 없고 decision 은 목록(24) | python: `'run' in r` False, `'probe_supported' in unit` False(`_codexcheck.out`) | ✅채택: plan 973·decision `['D285', 'D293']`·iteration p05·`summary.status`·unit status/supported·global_ok·stderr_empty 로 봅니다 |
| 5. 기록 의존은 기록 972(바탕)·973(탐침) 둘로 줄이고, 결정 술어는 D293·D294(25) | 974.2 와 대조 | ✅채택 |
| 6. `overlay_from_probe` 는 `L[7:11]`, 나눔 809, 바뀐 자리 [7, 8, 9, 10](26) | python: 나눔 809 | ✅채택 |
| 7. 바탕 `m3p972-cc`/`V972__`/(508, 255)/`V972__S4_023__zs_common.o`, 새 `V974__S4_024__zs_async.o`; `BASE_LAST` 의 `zs_common` 은 정당한 쓰임이라 남김 검사에서 빼야 함(27) | `_facts.out`; §972.5 (a) 의 내 잘못과 같은 꼴 | ✅채택: 남김 검사는 `BASE_LAST` 한 줄을 셈에서 뺍니다 |
| 8. 스테이지·관문 비교 바탕을 972 로; `(73, 26)`, 새 `sparc972`, 진단 이름 `differ_from_972`(28) | 974.2·`m4_sparc_zcadopt.py` 193–209 | ✅채택 |
| 9. `ZAM.original_facts` 는 4 짝을 돌려주고 원본 자료는 68 B(자르지 말 것)(29) | python: 길이 4, ok True, 정의 셋, 문자열 [], 68 | ✅채택 |
| 10. `ZAM.gates`·`want_places`·`data_check_a` 를 씀(30–31) | `m4_sparc_zam.py` 117–215 를 엶 | ✅채택 |
| 11. `judge` 인자 열은 ZCM·ZAM 이 같음(32) | python AST: 같음, 인자 10 | ✅사실 |
| 12. 장부는 `ZAM.FUNCS` 21 이름, `unnamed == []`, 바탕 392(33) | `m4_sparc_zam.py` 35–41(`LOCAL_TEXT = []`) | ✅채택 |
| 13. 문서 술어·입력·도구 목록을 새로(34) | 974.2 | ✅채택 |
| 14. 시험 변형: ZA 에 `register short v` 0 번, `register u_char c` 3 번, `zsa_process(za)\n` 1 번(35) | python: 0·3·1 | ✅채택: 머리 밖 변형은 한 번 있는 글로, 스테이지 시험의 고정 글은 `zsa_process(za)\n` |
| 15. 머리 밖 변형 시험은 `assertNotEqual`(거부가 아님)이고 전체 SHA 고정은 전역 술어 몫(36) | `test_m4_sparc_zcadopt.py` 43–57 을 엶 | ✅사실: 그 꼴을 지킵니다 |
| 16. 새 등록은 앞 계획에서 `skip`, 974 에서 `sparc_c`(37) | `stage_sparc.py` 2325–2329 를 엶(`plan < SPARC_C[rel]` 이면 skip) | ✅사실 |
| 17. verify973 본문은 07 검사 둘(28·29 번째)만 BAD, `FAILURES 31 / 33`; 나머지 31 개는 그대로(38–71) | 내 974.2 예측과 같음; 검사 3 은 기록 973 도구·입력에 바뀔 파일이 없어서 | ⏭: 실행으로 확인 |
| 18. 회귀 101 개, `scratch/p972/re972.json` 이 없으므로 plan 972 일은 기록을 기준으로 씀(72) | python: 파일 없음; `scratch/p972/regress.py` 95–96 을 엶 | ✅사실 |
| 19. plan 925·929 예외가 그대로 성립(73–74) | 925 는 DOC4 넷이 모두 바뀌어야 함: DECISIONS(D293·D294)·PROVENANCE·MODIFICATIONS·README 모두 이 절에서 바뀜 | ⏭: 회귀 실행으로 확인 |
| 20. ZA 문장을 46 번째 항목에 이어 써도 앞 반영 비교의 README·PROVENANCE·MODIFICATIONS 술어는 참(75–77) | `m4_sparc_edadopt.py` 116–123 과 `scratch/p972/regress.out` 100 행(§972 가 같은 항목에 이어 쓴 뒤 §968 비교 통과) | ✅사실(앞 사례); 이번 것은 회귀로 확인 |
| 21. 기록 972 입력에 살아 있는 문서가 없음(`README.md.before972` 만)(78) | python: 문서 입력 [], `README.md.before972` 있음 | ✅사실 |
| 22. 독립 검증: 원본 구간 68 B 와 객체 64 B 를 따로, 텍스트 원시 311 = 평가 205 + PAIR 106, 자료 VANILLA 6(79) | python: 형 {5: 99, 3: 56, 1: 106, 2: 50}, 합 311 | ✅채택: verify974 는 원시·평가 수를 따로 단정합니다(974.2 의 "원시 311" 에 더함) |
| 23. 구현물과 받아들임 결과는 아직 검증 안 됨(80) | — | ⏭: 구현 뒤 확인 |

### 974.5 결과(2026-12-04; 07 반영, D294)
- **내 잘못**: (a) `scratch/p974/derive_zaadopt.py` 첫 세 실행이 쓰기 전 단정에서 멈췄습니다: `STAGE_968` 개수를 6 으로 잘못 셌고(앞 블록 치환 뒤 실제 5), 남김 검사가 장부 바탕 `before = json.load(open(REC968[0]))` 와 지문 `fp = [... FP972]` 의 치환 누락을 잡았습니다(둘 다 더해 고침; 남김 낱말이 든 원본 줄을 모두 뽑아 치환 목록과 맞댄 뒤 다시 돌림). (b) `run974.sh` 를 만들 때 주석 치환이 `m3p972-cc` 를 새로 넣어 `m3p972` 개수가 14 가 되었습니다(쓰기 전 멈춤; 치환 차례를 바꿔 고침). (c) `scratch/p974/derive_verify974.py` 의 남김 검사가 정당한 `m3p972/gates` 경로와 허용 계획 열 `'968, 972, 974), PLAN'` 을 두 번 막았습니다(쓰기 전 멈춤; 검사 낱말을 좁히고 그 한 문자열만 뺌). 어느 경우에도 파일은 잘못 쓰이지 않았습니다.
- **07**: 새 파일 `07_kernel/v183.34/sparc/src/bsd/dev/sparc/zs_async.c`(efc01ded, 808 줄, 644) = §973 p05 글(c9b71ded)에서 머리 주석 8–11 줄만 바꾼 것(자료 끝 0xf011fb0c). PROVENANCE 1362 → 1363, MODIFICATIONS 897 → 898, README 항목 46 에 한 문장(`--plan 974`). 쓰기 도구 `scratch/p974/write974.py`, 사본 `scratch/p974/*.before974`.
- **`stage_sparc.py`** 3899 → 3924 줄(바뀐 옛 줄 다섯 328·2380·2381·3694·3882, `scratch/p974/edit_stage974.py` 가 difflib 로 단정), `SPARC_C` 65, `STAGE_972`·`STAGE_972_SHA`·`ZA974`(07 글 SHA efc01ded 고정), `precheck_974`(항목 셋). 시험 84 → 85 OK(`test_precheck_974`, 변형 고정 글 `zsa_process(za)\n`; `scratch/p974/test_stage_sparc.out`).
- **스테이지** `m3p974-stage`: 파일 908, 바뀜 73, 더함 26, 사전검사 3/3; 관문 75 모두 참(새 `sparc972`; `08_build/artifacts/m3p974/gates/gates.json`).
- **반영 비교**(새 도구 `m4_sparc_zaadopt.py`, `m4_sparc_zcadopt.py` 에서 `scratch/p974/derive_zaadopt.py` 로 만듦; 시험 6 OK(`scratch/p974/test_zaadopt.out`, 머리 밖 변형은 `zsa_process(za)\n`; 시험 코드에서 물려받은 닫지 않은 파일 ResourceWarning 이 나오며 §972 시험도 지금 돌리면 같은 경고를 냄)): run `m3p974-cc`(RUN 510, EXPECT 256, 상태 모두 0, 지문 앞뒤 = §973 p05; `scratch/p974/run974.out`) 에서 받아들임 열쇠 열 모두 참. 앞 객체 255 개가 m3p972-cc 와 파일로 같고 명령 0–507 의 상태·기록도 같습니다. 새 객체 `V974__S4_024__zs_async.o` 는 §973 p05 탐침 객체와 파일째 같고(642bf036; 디버그 항목 836 = 836), L1 OBJECT_MATCH(이유 없음), 자료 검사 참(64 B, 재배치 36–56, 덮지 않은 원본 4 B = 0). 비교 두 번이 바이트로 같습니다(`scratch/p974/cmp1.json` = `cmp2.json`).
- **기록**: `09_validation/reconstruction/m4-sparc-za-adopt-20261204.json`(703fa135, = cmp1). **M4 장부 392 → 413**(OBJECT_MATCH 400 + CODE_BSS_INFERRED 13; ZA 이름 21).
- **회귀**: `scratch/p974/regress.py` **ALL True 101**(§972 반영 비교 하나 더함; plan 925 예외는 예측대로 문서 넷만 다름; 도구 칸 차이는 `stage_sparc.py` 만; `scratch/p974/regress.out`). 974.4 표 19·20 행을 이 실행으로 확인했습니다.
- **검증**: 독립 검증 `scratch/p974/verify974.py`(verify972 에서 `scratch/p974/derive_verify974.py` 로 만들고 원본 자료 검사는 verify973 것을 옮김): **ALL OK 33 / 33**(`scratch/p974/verify974.out`; 재배치 텍스트 원시 311 = 평가 205 + PAIR 106, 자료 6; 디버그 항목은 기록만). 앞 검증기(D246) verify973 본문: **FAILURES 31 / 33**(`scratch/p974/verify973-after974.out`) — BAD 는 "git status of 07 …" 와 "07: no zs_async file …" 둘뿐이며, 974.2 의 예측대로입니다(974.4 표 17 행).
- **다음**: §962 조사의 남은 M4-c(`scsi_control` 구간 21,124 B 등) 또는 M6 은 사용자 결정 뒤입니다. §973·§974 는 커밋하지 않았습니다.

## 975. M4-SPARC-45 — D296: `scsi_control.c` 묶음(§962 G10)의 단위·경계 조사와 첫 단위 고르기(읽기 전용, 2026-12-04; 07 불변, 실기 run 없음; §967.1 꼴)

### 975.1 사실(python; `scratch/p975/facts975.py` → `_facts.out`(§967 의 것을 구역 A 와 G10 으로만 바꿔 씀), `facts975b.py` → `_factsb.out`(§949 해독기로 함수마다 `%hi`/`%lo` 짝), `facts975c.py` → `_factsc.out`(자료 기호·문자열·0 줄), `facts975d.py` → `_factsd.out`(G10 낱말·호출자), `units975.py` → `_units.out`, 셈 `_calc.out`, `_scdata.out`, `_sccspos.out`, 풀이 `_dis_small.out`(`scratch/p949/dis.py`))
- **구역**: §962 의 G10 묶음 텍스트 [0xf00b4218, 0xf00b949c)(21,124 B)는 `_esp_commoncap` 에서 시작합니다. 그 까닭은 외부 기호 `_scsi_capstrings`(G10+516) 참조이고, 그 앞 `_esp_*`(0xf00b374c 부터)도 같은 G9 꼬리 자료를 참조합니다. 그래서 구역을 [0xf00b25d0, 0xf00b94bc)(행 sparc-356 시작 .. 받아들인 `espdma.c`; 28,396 B, 함수 기호 111)로 넓혀 보았습니다.
- **G10 자료** [0xf011f1b0, 0xf011f9c8)(2,072 B; 아래 수는 G10 안 오프셋):
  - 0–36 `@(#)scsi_control.c 1.2 89/03/24 SMI`(36 B, NUL 포함), 36–40 은 0.
  - 40 `_sense_keys`(외부; 포인터 23 개 40–132, 가리키는 글 136–484 는 표와 거꾸로 차례), 488–511 비트 이름 글(`\020\005STS\004XFER\003CMD\002SEL\001ARB`, NUL 포함 23 B), 511 은 0, 512 `_state_bits`(외부; 488 을 가리킴), 516 `_scsi_capstrings`(외부; 포인터 9 개 516–552, 552–560 은 0, 글 560–680 거꾸로). 516 은 8 의 배수가 아닙니다.
  - 680·720 `scsi_resalloc: …` 글 둘(`_scsi_resalloc`), 756 낱말 0(`_scsi_std_pktalloc`·`_scsi_std_pktfree`), 760 `No space for scsi command structures`(`_scsi_rinit`), 800 `scsi_std_pktalloc`(`_scsi_std_pktalloc`), 818–824 은 0.
  - 824 낱말 0x3c(= 60; `_scsi_poll` 만 참조), 828 이름 없는 포인터 표 10 개(장치 형식 이름; `_scsi_dname`), 1068 표 21 개(`_scsi_rname`), 1456 표 18 개(`_scsi_mname`), 1892 표 4 개(이를 읽는 텍스트 참조를 찾지 못함; `_scsi_mname` 은 1456 표·2008 `IDENTIFY`·`__bss` 버퍼만 씀), 2048 `<undecoded cmd 0x%x>`(`_scsi_cmd_decode`), 2069–2072 은 0. G10 의 포인터 낱말은 모두 86 개입니다.
  - G10 끝(= G11+0)은 `@(#)scsi_transport.c 1.2 89/03/24 SMI`(38 B, NUL 포함), 그 뒤 2 B 0, G11+40 부터는 §968 에서 받아들인 `espdma` 자료입니다.
- **G10 앞(G9 꼬리)**: G10-96(0xf011f150) `_scsi_ncmds_per_dev` = 3, -92 `_scsi_reset_delay` = 0x1e8480(= 2,000,000), -88 `_scsi_options` = 0x78(= 120), -84..-80 은 0, -80·-56·-32 에 `_scsi_config` 의 printf 글 셋(`%s%d: illegal SCSI bus\n`·`make device %s%d\n`·`%s%d at %s%d target %d lun %d\n`), 마지막 글 끝 다음 1 B 0. 그 앞 -104 은 `<BAD>`(`_esp_state_name` 쪽 글) 다음 2 B 0입니다. `_esp_*` 자료는 G9+8288(0xf011e198, `_esp_step567`)부터 G10-96 앞까지입니다(4,024 B).
- **텍스트 쪽 참조**(§949 해독기로 함수마다; 레지스터를 다시 쓰는 자리의 잡음이 있음, 예: `_zs_tty+416`·`_esp_ops+3461` 같은 이름은 기호 사이 주소):
  - `_scsi_add_device`·`_scsa_config`·`_scsi_config`(기호 크기 안에 이름 없는 정적 0xf00b8244(528 B)가 있고, 이것을 `_scsi_add_device`·`_scsi_config` 가 직접 부름): 공통(`_scsibuscookies`·`_scsibusctlrs`·`_scsi_spl`·`_scsa_Transport`·`_nscsi_devices`·`_scsi_ncmds`·`_sd_root`), G9 `_scsi_conf`, 그리고 G10-96..0.
  - `_scsi_slave`(0xf00b8454, 588 B): `__data` 참조 없음(공통 `_iopbmap` 등), `_scsi_resalloc`·`_scsi_poll`·`_makecom_g0` 등을 부름.
  - `_scsi_ifgetcap`·`_scsi_ifsetcap`·`_scsi_abort`·`_scsi_reset`(0xf00b86a0–0xf00b872c, 140 B): 자료 참조·직접 호출 없음, 모두 첫 인수의 첫 낱말이 가리키는 표의 함수 포인터(오프셋 16·20·12·8)로 간접 호출. 직접 부르는 곳도 없습니다.
  - `_scsi_resalloc` .. `_scsi_std_dmafree`(이름 없는 0xf00b8d20·0xf00b8e1c·0xf00b8e84 포함): G10 680–824 와 `__bss` 의 이름 없는 자리 여럿.
  - `_scsi_chkdma`(0xf00b8ebc, 76 B): 자료 참조 없음. `_scsi_poll`: G10 824 와 `_pkt_transport` 호출. `_scsi_dname`..`_scsi_cmd_decode`: G10 828–2072 와 같은 `__bss` 자리 하나.
  - `_pkt_transport`(0xf00b949c, 32 B): 자료 참조·직접 호출 없음. 첫 인수 +4 의 낱말이 가리키는 표의 +4 함수 포인터로 간접 호출하고, 지연 칸은 `nop` 입니다. 부르는 곳은 `_scsi_poll` 하나. `_scsi_cookie`·`_scsi_pollintr` 는 `save`·`ret`·`restore` 세 낱말 빈 함수이고, `_scsi_cookie` 는 `_esp_reconnect` 가 부릅니다.
  - 이름 없는 0xf00b8d20(168 B)은 직접 호출도 그 주소를 담은 `__data` 낱말도 없습니다(§962 항목 목록의 단서일 뿐 함수 시작인지 모름).
- **SCCS 글의 자리**(실측, `m3p974-cc` 의 객체): `__data` 에 `@(#)` 가 든 받아들인 객체 셋(`strncat`·`in_cksum`·`kern_softint`, 모두 OBJECT_MATCH)은 모두 그 글이 `__data` 0 에서 시작하고, `strncat` 은 `__data` 크기가 글 끝(31 B, 채움 없음)입니다. 맞춤은 셋 모두 3(8 B).
- **맞춤**: G10-96·G10·G10+40·G10+824·G11 은 모두 8 의 배수이고, 각 바로 앞은 0 채움입니다(G10-98..-96 2 B, G10-1..0 1 B, 36..40 4 B, 818..824 6 B, 2069..2072 3 B). `_scsi_capstrings`(포인터 배열)가 516 이므로 이 컴파일러가 포인터 배열을 8 로 맞추지는 않는 것으로 보입니다(컴파일로 확인하지 않음). 그러면 36–40 의 4 B 는 `scsi_control.c` 객체의 끝(36)과 다음 객체의 시작(40)으로 설명됩니다(단서; 같은 객체 안의 채움을 배제하지는 못함).

### 975.2 나눔(단서; 원래 파일의 증명이 아님)과 첫 단위 제안
| 단위 | 텍스트 | `__data` | 경계 단서 |
|---|---|---|---|
| ESP | [0xf00b374c, 0xf00b805c) 18,704 B, 함수 기호 58 | [0xf011e198, 0xf011f150) 4,024 B | 앞 `_obio_*` 는 G9 `_hex_unit_devices` 쪽, 자료 끝 `<BAD>` 뒤 2 B 0. 이 절에서 더 나누지 않음 |
| SC | [0xf00b805c, 0xf00b86a0) 1,604 B(`_scsi_slave` 를 빼면 [.., 0xf00b8454) 1,016 B) | [0xf011f150, 0xf011f1b0) 96 B | 자료 시작 8 맞춤·앞 채움 2 B; `_scsi_config` 의 글 셋과 `_scsi_options` 등 |
| C | [0xf00b86a0, 0xf00b872c) 140 B, 함수 넷(`_scsi_slave` 588 B 가 여기 들 수도 있음) | [G10, G10+36) 36 B(SCCS 글만) | SCCS 글이 자료 0(실측 셋과 같은 꼴); 36–40 채움; 함수 넷은 자료 참조 없음 |
| D/R | R: [0xf00b872c, 0xf00b8ebc) 1,936 B(`_scsi_chkdma` 를 넣으면 [.., 0xf00b8f08) 2,012 B), 함수 기호 11 + 이름 없는 셋 | [G10+40, G10+824) 784 B | `_sense_keys`·`_state_bits`·`_scsi_capstrings`(40–680)는 텍스트 없는 객체 D 일 수도, R 의 앞일 수도 있음; R 의 글은 680–818 |
| S | [0xf00b8ebc, 0xf00b949c) 1,504 B(`_scsi_poll` 부터면 1,428 B) | [G10+824, G11) 1,248 B | 824 낱말은 `_scsi_poll` 만, 828– 표·글은 `_scsi_dname`..`_scsi_cmd_decode` |
| T | [0xf00b949c, 0xf00b94bc) 32 B, `_pkt_transport` 하나 | [G11, G11+38) 38 B(SCCS 글만) | 앞: `_scsi_cmd_decode` 가 G10+2048(< G11) 참조; 뒤: 받아들인 `espdma` 텍스트·자료(G11+40) |
- **경계 단서가 가장 강한 단위**는 T 입니다: 텍스트 오른쪽과 자료 뒤는 받아들인 `espdma`(그 경계도 §967 기록이 밝히듯 증명이 아니라 단서), 왼쪽은 SCCS 글이 객체 자료 0 에 놓인다는 실측(셋)과 `_scsi_cmd_decode` 가 G10+2048(< G11)을 참조한다는 사실에서 나온 단서입니다. `_pkt_transport` 가 앞 함수들과 한 객체일 가능성을 바이트가 배제하지는 않습니다. C 는 오른쪽(R 의 글이 680 부터)과 자료(36–40 채움)는 단서가 있으나, 왼쪽은 `_scsi_slave` 가 SC 끝인지 C 앞인지 바이트로 갈리지 않습니다(`_scsi_slave` 는 `__data` 참조가 없음). 어느 쪽이든 이미지 바이트는 같습니다.
- **T·C 의 성질**: 두 단위 모두 직접 호출·자료 참조·`__bss`·공통이 없어 재배치가 없을 것으로 봅니다(텍스트 172 B, 자료 74 B; python). 자료는 SCCS 글 하나씩입니다.
- **제안(사용자 결정)**: 첫 바이트 탐침은 **T 와 C 를 함께**(두 객체, §956 처럼 한 run) 하는 것을 권합니다. T 만 하는 것이 가장 확실하나 32 B 하나에 탐침·반영 두 절을 쓰는 셈입니다. 그다음은 SC(`_scsi_slave` 의 자리를 탐침으로 정함), 그 뒤 R/D·S 의 나눔(자료 40–824 가 한 객체인지)을 탐침으로 가르고, ESP(18,704 B)는 마지막입니다.
- **탐침의 뼈대**(다음 절에서 계획·교차검토): 원본 바이트에서 C 글(함수 넷, 가칭 구조체·ops 표 오프셋 8·12·16·20)과 T 글(함수 하나, 오프셋 4·4)을 쓰고(D024·D237), SCCS 글은 이미지 바이트 그대로 `static char sccsid[]` 로 둡니다. `m3p974-stage` 사본의 탐침 경로에서 컴파일만 하고, 원본 구간과 텍스트·자료를 맞댑니다. 지지 조건에 바이트·크기 같음과 함께 재배치 0 개, 뜻밖의 미정의·`__bss`·공통 기호 없음을 넣습니다. 맞아도 원래 파일 나눔·SCCS 글의 주인을 증명하지는 않습니다. 경로·파일 이름은 그 절에서 정합니다.

### 975.3 하지 않는 것
- 07·`stage_sparc.py`·도구·기록은 바꾸지 않고, 실기 run 도 하지 않습니다(D296: 읽기 전용).
- SunOS 등 밖의 글은 보지 않습니다. 단위 이름·경계는 위 바이트 단서에서만 나오며 원래 파일 경계의 증명이 아닙니다.
- ESP 안쪽은 나누지 않습니다.

### 975.4 교차검토(codex, 975.1–975.3 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
codex 주장 20 개를 하나씩 원문·python 으로 다시 보았습니다. 틀린 주장은 없었고, 제 글의 틀림 하나(1892 표의 주인)와 과한 표현 둘을 고쳤습니다.
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 1. 1892 표 4 개를 `_scsi_mname` 이 읽는다는 것은 근거 없음 | `scratch/p975/_dis_mname.out`(0xf00b93d8–0xf00b9434 풀이): 1456 표·2008·`__bss`+8 만; `_factsb.out` 에 G10 1892–1908 참조 0 줄 | ✅ 채택(내 오류): 975.1 고침. 제 표의 1624 는 잡음 |
| 2. "T 의 양 끝이 바이트로 닫힘" 은 과함 | `m4-sparc-ed-adopt-20261204.json` 58 행 `limits`("not a proven original object boundary") 열람; SCCS 0 자리는 실측 셋뿐 | ✅ 채택: 975.2 를 "단서가 가장 강한 단위" 로 고침 |
| 3. 비트 글은 [488, 511), 23 B, 511 은 채움 | 이미지 바이트 읽기 → `\x10\x05STS…ARB\x00\x00`, python 길이 23·끝 511 | ✅ 채택: 975.1 고침 |
| 4. C 자료 [0,36) 는 그럴듯한 가설일 뿐, 같은 객체 안 채움을 배제 못함 | 975.1 원문(이미 "단서") 대조 | ⚖️ 부분: 배제 못함을 덧붙임 |
| 5. `_scsi_slave` 588 B, `__data` 참조 없음, 맞아도 원래 소속은 못 정함 | `_units.out`(SLAVE 588), `_factsb.out` 0xf00b8454 블록(공통만) | ✅ 사실(이미 975.2 에 있음); "탐침으로 정함" 은 이미지 동일성만 뜻하므로 그대로 둠 |
| 6. 스크립트 다섯이 저장 출력을 그대로 재현 | 이 절의 출력은 각 스크립트 한 번 실행 결과; 재현은 verify975 가 따로 맞댐 | ⏭️(행동 무관; 독립 검증은 975.5) |
| 7. 구역 21,124 B·28,396 B·함수 111, `_esp_commoncap` → G10+516 | `_facts.out` 1 행, `_calc.out`, `_factsb.out` G10 516 줄 | ✅ 사실 |
| 8. G10 2,072 B, SCCS 36 B + 0 4 B; G11 SCCS 38 B + 0 2 B | `_units.out` 12 행(gap), `_factsd.out` G11+36..40 `49000000` | ✅ 사실 |
| 9. `_sense_keys` 23 개·글 [136,484), `_state_bits`→488, capstrings 9 개·[552,560) 0·글 [560,680) | `_calc.out` 포인터 줄(40–128 23 개, 512–548 10 개 = 1 + 9), `_factsd.out` 552·556 0 | ✅ 사실 |
| 10. 표 828/10·1068/21·1456/18·1892/4, 포인터 86 | `_calc.out` 포인터 줄 | ✅ 사실 |
| 11. 글 680·720·760·800·2048, 756 = 0, 824 = 0x3c, 824 는 `_scsi_poll` 만 | `_factsc.out` 글 줄, `_factsd.out` 756·824, `_factsb.out` G10 824 줄 | ✅ 사실 |
| 12. G9 꼬리 3·2,000,000·120, 글 -80·-56·-32, `<BAD>` -104, ESP 자료 G9+8288·4,024 B | `_scdata.out`, `_calc.out`(python 2000000·120·8288), `_units.out` | ✅ 사실 |
| 13. 채움 2·1·4·6·3 B, 경계 모두 8 의 배수 | `_units.out` 12–13 행, `_factsc.out` 글 끝(-1·2069) | ✅ 사실 |
| 14. 975.2 표의 구간·크기 모두 맞음 | `_units.out`, `_calc.out`(1,936·2,012·1,504·1,428·784·1,248) | ✅ 사실 |
| 15. 0xf00b8244 528 B·호출자 둘, 0xf00b8d20 168 B 호출자·자료 낱말 없음 | `_factsd.out` 호출자 줄, 962 기록 between 목록 528·168 | ✅ 사실 |
| 16. SCCS 0 자리 실측 셋(31,31,3)·(76,49,3)·(83,54,3) | `_sccspos.out` | ✅ 사실; 원래 경계의 증명은 아님(975.2 에 적음) |
| 17. T·C 는 호출·분기·주소 `sethi` 없음, ops 오프셋 16/20/12/8·4/4, `nop` 지연 칸, 172/74 B; 생성 객체 재배치는 컴파일 뒤 확인 필요 | `_dis_small.out`, `_calc.out` | ✅ 채택: 탐침 지지 조건에 재배치 0 개를 넣음(975.2) |
| 18. 들어오는 직접 호출은 `_scsi_poll`→`_pkt_transport` 하나, 두 구간·SCCS 를 가리키는 낱말 없음 | `_factsd.out` 호출자 줄, `_factse.out`(함수 주소 낱말 0, 자료 낱말 0) | ✅ 사실 |
| 19. G10[0,36)·G11[0,40) 로 가는 진짜 `%hi/%lo` 없음(G11 쪽 겹침 셋은 낡은 레지스터) | `_factse.out`: 제 훑기는 `_espdmaidentify` 의 둘(G11+16)만, §967.1 이 잡음(실제 96)으로 판정·E 객체 OBJECT_MATCH | ⚖️ 부분: 결론 같음, 개수는 훑기 창 차이(codex 셋, 저 둘) |
| 20. T+C 컴파일·비교는 안전, 바이트·크기·재배치 0·뜻밖 기호 없음을 요구; 맞아도 원래 나눔은 증명 못함 | 위 1–19 | ✅ 채택(975.2 탐침 뼈대에 넣음) |

### 975.5 결과(2026-12-04; 07 불변, 실기 run 없음)
- **내 오류(먼저)**: (1) 975.1 초안에서 1892 표 4 개를 `_scsi_mname` 이 읽는다고 적었습니다. 풀이로 보니 `_scsi_mname` 은 1456 표·2008 `IDENTIFY`·`__bss` 버퍼만 쓰고, 1892 표를 읽는 텍스트는 찾지 못했습니다(codex 지적 1, 975.4). (2) 비트 이름 글 끝을 "510" 으로 적었으나 NUL 포함 [488, 511) 23 B 입니다. (3) T 를 "양 끝이 바이트로 닫힌" 단위라고 적은 것은 과했습니다(이웃 `espdma` 경계도 단서). 셋 모두 975.1·975.2 를 고쳤습니다. (4) 독립 검증기의 채움 검사를 처음에 "채움 앞 바이트가 0 이 아님" 으로 써서 BAD 가 났습니다. 채움 앞은 각 글의 NUL 이므로 조건을 "NUL 바로 뒤부터 경계까지 0, NUL 앞 바이트는 0 아님" 으로 고쳐 다시 돌렸습니다(사실은 바뀌지 않음). (5) 문서 갱신 뒤 다시 돌릴 때, 옛 표현("양 끝이 …")이 문서 어디에도 없어야 한다는 검사가 이 절의 내 오류 문장(3)에 걸려 BAD 가 났습니다. 검사를 975.2 절 안으로 좁혔습니다(문서는 그대로).
- **나눔**(975.2 표, 단서): ESP 18,704 B / 4,024 B, SC 1,604 B / 96 B, C 140 B / 36 B, R(/D) 1,936 B / 784 B, S 1,504 B / 1,248 B, T 32 B / 38 B. `_scsi_slave`(SC 끝 또는 C 앞)·`_scsi_chkdma`(R 끝 또는 S 앞)·자료 40–680(텍스트 없는 D 또는 R 앞)은 바이트로 갈리지 않습니다.
- **첫 단위 제안**: T(`_pkt_transport` + `scsi_transport.c` SCCS 글)와 C(`_scsi_ifgetcap`·`_scsi_ifsetcap`·`_scsi_abort`·`_scsi_reset` + `scsi_control.c` SCCS 글)를 한 탐침 run 에서 함께. 두 단위 모두 직접 호출·자료 참조·`__bss`·공통이 없고, 텍스트 172 B·자료 74 B 입니다. 지지 조건에 재배치 0 개와 뜻밖의 기호 없음을 넣습니다. 맞아도 원래 파일 나눔·SCCS 글의 주인은 증명하지 않습니다.
- **검증**: 독립 검증 `scratch/p975/verify975.py`(프로젝트 도구 없이 원본·객체 Mach-O 를 직접 읽음; 읽기 부분은 verify974 의 것을 그대로 옮김) **ALL OK 21 / 21**(`scratch/p975/verify975.out`). 앞 검증기 verify974 본문(D246) **ALL OK 33 / 33**(`scratch/p975/verify974-body-post975.out`, 예측대로).
- **다음**: 탐침을 할지, 한다면 T+C 함께인지 T 만인지는 사용자 결정입니다.

## 976. M4-SPARC-46 — D297: T(`scsi_transport.c`)·C(`scsi_control.c`) 바이트 탐침(코딩 전 계획, 2026-12-04; 07 불변, 실기는 컴파일만; §963 꼴)

### 976.1 사실(python; `scratch/p976/_facts.out`, §975.1 의 사실을 그대로 씀)
- **C**: 텍스트 [0xf00b86a0, 0xf00b872c) 140 B, 외부 함수 넷 `_scsi_ifgetcap`(36)·`_scsi_ifsetcap`(40)·`_scsi_abort`(32)·`_scsi_reset`(32), 이어 붙음. 앞 이웃 `_scsi_slave`(0xf00b8454 + 588 = 0xf00b86a0), 뒤 이웃 `_scsi_resalloc`(0xf00b872c). `__data` 0xf011f1b0(G10): SCCS 글 36 B(NUL 포함) + 0 4 B, 그 뒤 G10+40 은 `_sense_keys`(첫 낱말 0xf011f380). 앞 8 B 는 `_scsi_config` 의 글 끝(`756e2025640a0000`).
- **T**: 텍스트 [0xf00b949c, 0xf00b94bc) 32 B, 외부 함수 `_pkt_transport` 하나. 앞 이웃 `_scsi_cmd_decode`(0xf00b9434 + 104 = 0xf00b949c), 뒤 이웃 `_espdmaidentify`(0xf00b94bc, §968 받아들임). `__data` 0xf011f9c8(G11): SCCS 글 38 B + 0 2 B, 그 뒤 G11+40 은 `_espdma_ops`(`00000001 f00b94bc`). 앞 8 B 는 `<undecoded cmd 0x%x>` 끝과 0 3 B(`7825783e00000000`).
- 두 단위 모두 직접 호출·분기·주소 `sethi` 가 없고(§975 verify975 검사 13·14), 들어오는 직접 호출은 `_scsi_poll`→`_pkt_transport` 하나이고 두 구간의 함수 주소를 담은 낱말은 없습니다(검사 15). G10 [0, 40) 로 가는 `%hi`/`%lo` 짝은 없고(검사 16), SCCS 두 구간을 가리키는 `__data` 낱말도 없습니다(`scratch/p975/_factse.out`).
- **SCCS 의 꼴**: 받아들인 `kern_softint.c`·`strncat.c` 는 파일 범위 `static char sccsid[] = "…";` 로 쓰고, 객체에서 국소 정의 `_sccsid`(`__data` 0)가 됩니다. §963 K1 의 컴파일 stderr 는 비어 있었습니다(쓰이지 않는 정적이 경고를 내지 않음; 기록 `m4-sparc-ksm-963-20261204.json`).
- **바탕**: `m3p974-stage`(908 파일, manifest 247cad62…, 기록 974(703fa135)의 `inputs` 에 고정), 도구 지문 `08_build/artifacts/m3p974/tools-post.txt`(999e6571), G1X cmd `m3p809-g1x.cmd`(deaee386…). 두 경로 `src/bsd/dev/sparc/scsi_control.c`·`scsi_transport.c` 는 바탕 스테이지·07(sparc·common·본 트리)에 없고, `01_resources`·`03_original`·`07_kernel` 에 같은 이름 파일도 없습니다. `m4p976` run·스테이지는 없고 `08_build/runs/LOCK` 도 없습니다.

### 976.2 방법(새 도구 `10_tools/reconstruction/m4_sparc_scm.py` + `test_m4_sparc_scm.py`, `m4_sparc_ksm.py` 를 바탕으로 새로 씀(바뀌는 곳이 함수 여러 개 전체라 단정 치환 대신, ksm 과의 차이를 `scratch/p976/scm-vs-ksm.diff` 로 남겨 검토); 앞 도구는 바꾸지 않음)
1. **후보 p01**(`scratch/p976/iter/p01/scsi_control.c`·`scsi_transport.c`, 프로젝트 글, D024·D237). 파일 이름은 각 SCCS 글이 적은 이름을 따릅니다(가칭). 머리에 "plan 976 (authored, D024/D237): 원본 텍스트·자료 구간에서 씀, 구조체·필드 이름은 가칭" 을 적습니다. 헤더는 들여오지 않습니다.
   - C: `static char sccsid[] = "@(#)scsi_control.c 1.2 89/03/24 SMI";`, 가칭 `struct scsi_ops`(함수 포인터 여섯, +8·+12·+16·+20 을 씀)와 첫 낱말이 그 포인터인 `struct scsi_address`. `scsi_ifgetcap(ap, cap, whom)` = `return (*ap->a_ops->getcap)(ap, cap, whom);`, `scsi_ifsetcap(ap, cap, value, whom)`(+20, 인수 넷), `scsi_abort(ap, pkt)`(+12), `scsi_reset(ap, level)`(+8). 모두 `int` 를 돌려줍니다(`restore %g0,%o0,%o0`).
   - T: `static char sccsid[] = "@(#)scsi_transport.c 1.2 89/03/24 SMI";`, 가칭 `struct scsi_pkt`(+4 가 표 포인터)와 그 표(+4 가 함수 포인터). `pkt_transport(pkt)` = `return (*pkt->p_ops->transport)(pkt);`.
2. **스테이지** `08_build/runs/tools/m4p976-pNN-stage` = `m3p974-stage`(manifest SHA 를 기록 974 에서 확인) + 후보 둘을 `src/bsd/dev/sparc/` 에. **명령** `m4p976-sparc-pNN`: x86 G1X `machdep.c` 줄의 SPARC 줄(§947 꼴)에서 소스만 옮긴 `-M`·컴파일 둘씩, RUN 4·EXPECT 2, 출력 `P976pNN__C1__scsi_control.o`·`P976pNN__T1__scsi_transport.o`. 실기 스크립트 `scratch/p976/run976.sh` 는 `run973.sh` 꼴(LOCK 확인, 지문 앞·뒤, `kr_run.py` prepare/launch/wait/collect).
3. **판정**(단위마다, 두 번 같음): ksm 의 관문·자료 검사·L1(`__text` 를 첫 함수 주소, `__data` 를 G10/G11 에 고정)에 다음을 더합니다(§967.3·§965.6·D297).
   - 절은 정확히 `__text`(140/32)와 보통 `__data`(36/38), `__bss` 없음. 텍스트 정의 = 원래 이름(외부)과 상대 자리, 자료 정의 = `[('_sccsid', 'SECT', '__data', False, 0)]` 하나.
   - **재배치 0 개**(모든 절), **미정의·공통 기호 0 개**, 국소 이름이 이미지 이름이 아님, 절 맞춤이 고정 주소를 나눔.
   - 자료: 객체 `__data` = 원본 구간의 앞부분, SCCS 글이 0 에, 덮이지 않은 끝(4/2 B)은 0.
   - `-M`·컴파일 stderr 가 모두 비어 있음.
   - 지지 = 위 모두 + 함수 모두 MATCH(바이트·참조 차이 0) + L1 OBJECT_MATCH(이유 없음). 전역 검사: 이미지 SHA, 스테이지, 지문 앞 = 뒤 = 바탕, 원본 사실(함수 주소·이웃·자료 앞뒤 8 B·SCCS 글·구간 안 기호 없음), 기록 974 SHA.
   - **ksm 에서 바꿀 점**(976.4): 이웃은 단위마다 한 쌍(C: `_scsi_slave` 588 / `_scsi_resalloc`, T: `_scsi_cmd_decode` 104 / `_espdmaidentify`)이고 `original_ok` 의 두 단위 이어짐·자료 이어짐 단정은 뺍니다(C·T 는 떨어져 있음). `bss` 갈래는 뺍니다. 자료 검사의 `ok` 에 덮이지 않은 끝이 0 임을 넣습니다(ksm 은 진단으로만 적음). `others_ok` 는 비-SECT 기호가 하나도 없음으로 바꿉니다(ksm 은 미정의·원래 이름 공통을 허용). 목록 진단(`undefined`·`commons`)은 `gate_ok` 에서 뺍니다. stderr 는 잘라 적되 판정은 파일 전체가 비었는지로 합니다. `BASE_SHA` 가 기록 974 의 `inputs` 고정값과 같음을 단정합니다(zam 의 `base_sha` 꼴). 맞춤 검사는 실제 절 맞춤 지수로 봅니다(T 텍스트 0xf00b949c 는 8 의 배수가 아님).
4. **되풀이**: 맞지 않은 단위만 고쳐 다음 pNN(최대 8). `scratch/p976/iter.tsv` 에 반복·단위·SHA·결과·고친 점을 적습니다. 맞은 단위는 같은 글로 다시 넣습니다.
5. **기록** `09_validation/reconstruction/m4-sparc-scm-976-20261204.json`(마지막 반복; 비교 두 번, 바이트째 같음). **독립 검증** `scratch/p976/verify976.py`(프로젝트 도구 없이 원본·객체 Mach-O 를 읽음). 앞 검증기 verify975 본문(D246) 예측: 상태 검사 하나(`07, 10_tools, 09_validation … unchanged`; 커밋하지 않은 새 도구·시험·기록 때문. 그 검사의 run 이름은 `m4p975`·`m3p975` 뿐이라 `m4p976` run 은 원인이 아님)만 BAD → `FAILURES 20 / 21`(통과 수).

### 976.3 하지 않는 것
- 07·`stage_sparc.py`·앞 도구·앞 기록은 바꾸지 않습니다. 탐침 지지는 받아들임이 아닙니다(받아들임은 사용자 결정 뒤 따로).
- SunOS 등 밖의 글을 보지 않습니다. 맞아도 원래 파일 나눔·`_scsi_slave` 의 소속·SCCS 글의 주인은 증명되지 않습니다.

### 976.4 교차검토(codex, 976.1–976.3 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
틀린 사실 주장은 없었고, 제 예측 문장 하나(verify975 BAD 의 원인)가 틀렸습니다. 도구 설계 지적은 모두 확인해 받아들였습니다.
| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| verify975 의 상태 검사는 run 이름 `m4p975`·`m3p975` 만 보므로 `m4p976` run 은 BAD 의 원인이 아님 | `scratch/p975/verify975.py` 195–197 행 열람 | ✅ 채택(내 오류): 976.2 의 5 고침 |
| 976.1 의 주소·크기·이웃·앞뒤 바이트·manifest 고정·지문·G1X·경로 없음 모두 맞음 | `scratch/p976/_facts.out`(python 출력) 대조 | ✅ 사실 |
| ksm `data_check` 의 `ok` 는 덮이지 않은 끝이 0 인지 요구하지 않음 | 합성 입력 `data_check('x', b'ab\0', b'ab\0\x07')` → `ok True, uncovered_zero False` | ✅ 채택: `ok` 에 넣음 |
| ksm `others_ok` 는 미정의·원래 이름 공통을 허용 | 같은 식을 합성 기호로 평가 → True | ✅ 채택: 비-SECT 기호 0 개로 |
| `gate_ok` 가 빈 `undefined` 목록을 거짓으로 봄 | `K.gate_ok({'a': True, 'undefined': []})` → False | ✅ 채택: 목록 진단은 `gate_ok` 에서 뺌 |
| ksm 은 stderr 를 잘라 적고 판정에 쓰지 않음; 전체 파일로 비었는지 봐야 함 | `m4_sparc_ksm.py` 315–316 행(`[:3000]`), `judge` 에 stderr 인수 없음 | ✅ 채택 |
| ksm `NEIGHBOURS` 는 한 쌍, `original_ok` 가 두 단위 이어짐(+40)·자료 이어짐을 단정; C·T 는 떨어져 있음 | `m4_sparc_ksm.py` 29·291–306 행 열람, 텍스트 0xf00b86a0–0xf00b872c 와 0xf00b949c | ✅ 채택: 단위마다 이웃 한 쌍 |
| `BASE_SHA` 와 기록 974 `inputs` 의 관계 단정이 ksm 에 없음 | ksm 191–196 행(SHA 비교만), zam 246–250 행(`base_sha`) | ✅ 채택 |
| T 텍스트는 8 의 배수가 아님; 맞춤은 실제 지수로 | python `0xf00b949c % 8 = 4`, `% 4 = 0` | ✅ 사실; zam 의 `align_ok` 가 실제 지수를 씀 → 그대로 씀 |
| 재배치는 `ob['sections']` 의 `relocs`(`nreloc`)로 셀 수 있음 | `macho_obj.py` 76 행(`relocs=relocs(...)`) | ✅ 사실 |
| `_sccsid` 튜플은 절 상대 값 `('_sccsid', 'SECT', '__data', False, 0)` | `m5_sparc_vmkern.py` 137–145 행(`obj_symbols`), 기록 963 K1 `symbols` | ✅ 사실 |
| C 인수 3/4/2/2·오프셋 16/20/12/8, T +4/+4·`nop`, `int` 는 후보일 뿐 | `scratch/p975/_dis_small.out` | ✅ 사실(형은 증명 아님, 976.3 의 범위) |
| `commands_from`·`collect_ok` 사상 `{1: C, 3: T}`·`run_info` 는 그대로 맞음 | `m4_sparc_ksm.py` 74–93·239–247 행 | ✅ 사실(시험으로 다시 확인) |

### 976.5 결과(2026-12-04; 07 불변, 탐침 지지; 기록 `09_validation/reconstruction/m4-sparc-scm-976-20261204.json`, SHA 32e988eb)
- **내 오류(먼저)**: (1) 976.2 의 verify975 예측에서 BAD 의 원인에 `m4p976` run 을 넣었으나, 그 검사는 `m4p975`·`m3p975` 만 봅니다(codex 지적, 976.4 에서 고침). (2) 시험을 처음 쓸 때 두 기대가 틀렸습니다: NUL 을 뺀 SCCS 글은 그 뒤가 모두 0 이라 원본 검사가 참이 되므로 음성 사례가 아니었고(글자를 바꾼 사례로 고침), C 자료 주소 0xf011f1b0 은 16 의 배수라 맞춤 지수 4 도 통과가 맞습니다(지수 5 로 고치고, T 쪽 지수 4 음성 사례를 더함). (3) 독립 검증기에서 객체 안 `_sccsid` 의 값을 텍스트 크기(140)로 가정했으나, `__data` 는 8 맞춤으로 144 에서 시작합니다. 조건을 "`__data` 주소 = 텍스트 크기를 8 로 올린 값, `_sccsid` = 그 주소" 로 고쳐 다시 돌렸습니다. 셋 모두 도구·판정에는 영향이 없습니다.
- **도구**: `10_tools/reconstruction/m4_sparc_scm.py`(ksm 바탕으로 새로 씀, 차이 `scratch/p976/scm-vs-ksm.diff` 442 줄) + `test_m4_sparc_scm.py`(시험 7 개, OK; `scratch/p976/test_scm.out`). 976.4 의 채택 넷이 들어 있습니다(단위별 이웃, 덮이지 않은 끝 0 을 `ok` 에, 비-SECT 기호 0 개, stderr 전체 파일, `BASE_SHA` 와 기록 974 고정값).
- **후보 p01**(첫 반복): `scratch/p976/iter/p01/scsi_control.c`(48 줄, 9f81a06d)·`scsi_transport.c`(29 줄, f6dfdf12). 976.2 의 꼴 그대로(가칭 `struct scsi_ops`·`scsi_address`·`scsi_tran`·`scsi_pkt`, `int` 반환, 헤더 없음).
- **실기**: run `m4p976-sparc-p01`(입력 910 파일, 명령 4), status 모두 0, 지문 앞 = 뒤 = m3p974(`scratch/p976/run976-p01.out`).
- **판정**(`compare` 두 번, 바이트째 같음): 두 단위 모두 **supported**. C: `__text` 140·`__data` 36, 함수 넷 MATCH, L1 OBJECT_MATCH, 자료 ok(덮이지 않은 4 B 0), 재배치 0, 기호는 함수 넷 + 국소 `_sccsid` 뿐, stderr 0 B(객체 673a504b). T: `__text` 32·`__data` 38, `_pkt_transport` MATCH, OBJECT_MATCH, 자료 ok(2 B 0), 재배치 0, stderr 0 B(객체 ba952205). 반복 표 `scratch/p976/iter.tsv`.
- **한계**: C·T 의 단위(§975.2)는 텍스트 참조·SCCS 글 자리·맞춤에서 나온 단서이고 원래 파일의 증명이 아닙니다. `_scsi_slave` 의 소속은 정해지지 않았고, 구조체·필드 이름과 `int` 반환은 가칭입니다. 탐침 지지는 받아들임이 아닙니다.
- **검증**: 독립 검증 `scratch/p976/verify976.py`(프로젝트 도구 없이 원본·객체 Mach-O 를 직접 읽음; 재배치가 없으므로 텍스트·자료 바이트를 원본과 그대로 맞댐) **ALL OK 18 / 18**(`scratch/p976/verify976.out`). 앞 검증기 verify975 본문(D246) **FAILURES 20 / 21**(`scratch/p976/verify975-body-post976.out`; 상태 검사 하나만 BAD, 976.4 로 고친 예측대로).
- **다음**: C·T 를 07 에 받아들일지(§974 꼴: SPARC 덮어쓰기 새 파일 둘 `sparc/src/bsd/dev/sparc/scsi_control.c`·`scsi_transport.c`, PROVENANCE·MODIFICATIONS·README, `stage_sparc.py` 계획 977 항목, 앞 객체 전부 다시 컴파일과 동일성, 회귀)는 사용자 결정입니다. 받아들이면 M4 장부는 413 → 418(함수 다섯)으로 예상합니다.

## 977. M4-SPARC-47 — D298 반영: `scsi_control.c`·`scsi_transport.c` 를 SPARC 덮어쓰기 새 파일로, 256 + 2 객체 전체 재컴파일(코딩 전 계획, 2026-12-04; 실기는 컴파일만, 07 본 트리 불변; §974·§964 꼴)

### 977.1 사실(python; `scratch/p977/facts977.py` → `_facts.out`(§974 의 것을 C·T 이름·바탕 974·기록 976 으로 고쳐 씀), 예측 셈 `scratch/p977/calc977.py` → `_calc.out`)
- **받아들일 글**: §976 p01 두 개입니다. 둘 다 ASCII, 줄 끝 공백 없음, 모드 664.
  - C `scratch/p976/iter/p01/scsi_control.c`(9f81a06d, 48 줄, 1,123 B), 탐침 객체 `08_build/runs/m4p976-sparc-p01/out/P976p01__C1__scsi_control.o`(673a504b; stab 49; `__text` 140·`__data` 36; 재배치 0·0). 탐침 로그 `-M` stdout 53 B, 컴파일 stdout 0 B, stderr 둘 0 B.
  - T `scratch/p976/iter/p01/scsi_transport.c`(f6dfdf12, 29 줄, 705 B), 탐침 객체 `P976p01__T1__scsi_transport.o`(ba952205; stab 28; `__text` 32·`__data` 38; 재배치 0·0). 탐침 로그 `-M` stdout 57 B, 나머지 0 B.
  - 기록 `09_validation/reconstruction/m4-sparc-scm-976-20261204.json`(32e988eb = `cmp-p01-1.json` = `cmp-p01-2.json`; plan 976, decision `['D296', 'D297']`, iteration p01, supported, global_ok·run_ok 참). 탐침 명령 `08_build/runs/tools/m4p976-sparc-p01.cmd`(c07e4d1c), 지문 `08_build/artifacts/m4p976/p01-tools-post.txt`(999e6571; 둘 다 기록 입력과 같고, 지문은 m3p974 tools-post 와 같음).
- **머리 주석**: 두 글의 4–8 줄은 "plan 976 (authored, D024/D237)" 과 텍스트·자료 범위입니다. 자료 끝 0xf011f1d4·0xf011f9ee 는 객체 `__data` 36·38 B 와 맞습니다(python: 0xf011f1b0 + 36, 0xf011f9c8 + 38). 그래서 §974 처럼 머리를 고칠 까닭이 없고, 07 글은 p01 바이트 그대로 둡니다(§964 K1 꼴).
- **탐침 경로 = 받아들임 경로**: §976 은 글을 `m3p974-stage` 사본의 `src/bsd/dev/sparc/` 에 두고 컴파일했습니다(`m4_sparc_scm.U[..]['rel']`). 그래서 반영 run 의 `-M` 줄은 탐침과 같고, 컴파일 줄은 출력 이름만 다를 것입니다.
- **07 자리**: `07_kernel/v183.34/sparc/src/bsd/dev/sparc/scsi_control.c`·`scsi_transport.c`, common 덮어쓰기·07 본 트리의 같은 경로 모두 없음. 디렉터리에는 `EventShmemLock.s`·`espdma.c`·`zs_async.c`·`zs_common.c` 가 있고 넷 모두 추적됩니다. 07 안에서 다섯 함수 이름이나 두 파일 이름이 나오는 파일은 `PROVENANCE.tsv` 하나이고, 그 자리는 `espdma.c` 행의 설명("the espdma part of the scsi_transport.c SCCS interval")입니다(행 첫 칸이 아님).
- **바탕 run** `m3p974-cc`: RUN 510·EXPECT 256, 마지막 `V974__S4_024__zs_async.o`, cmd 9f74e224, 주석 줄 1, `scsi_`·`pkt_` 0 번, S4 열쇠 24 개(끝 S4_024); DONE `m3p974-cc 510`, FAILED 없음.
- **스테이지** `m3p974-stage`: 908, `replaced` 73·`added` 26, 사전 검사 3, manifest 247cad62(`scsi` 경로 없음). **관문** 75(모두 참, plan 974, `sparc974` 없음).
- **`stage_sparc.py`** 3924 줄(18a9f752), `SPARC_C` 65(마지막 `zs_async.c` 974), 허용 계획 62 개(끝 966·968·972·974). 바뀔 옛 줄 다섯: 332(`SPARC_C` 끝), 2387(`ts`), 2388(`pre`), 3719(관문 사슬 끝), 3907(허용 계획). 더할 자리: 머리 설명 219 줄 뒤, `ZA974` 1985 줄 뒤, `def cmd_cmd` 3584 줄 앞. 시험 파일 4040 줄, 시험 85(e059f533; `test_precheck_974` 는 `for k in ks` 꼴이라 파일 둘로 넓히기 쉬움).
- **문서**: PROVENANCE 1363 행, MODIFICATIONS 898 줄, README 줄바꿈 60·항목 61(46 번째 항목 끝 `` `--plan 974` 부터 스테이징됩니다. ``); MODIFICATIONS·README 에 두 파일 이름 없음.
- **M4 장부** 413(OBJECT_MATCH 400·CODE_BSS_INFERRED 13; 기록 974 703fa135, accepted 참). `m3p977-cc`·`m3p977-stage`·`08_build/artifacts/m3p977`·`m3p977-cc.cmd`·`08_build/runs/LOCK`·새 도구와 기록 이름은 없습니다. Git HEAD `71e001f95`.
- **앞 검증기 기준점**(D246): `scratch/p976/verify976.out`(128e336a), ALL OK 18 / 18. verify976 에는 앞 검증기 절이 없으므로 본문 = 파일 전체입니다. §974 회귀는 105 개 출력 파일 기준 약 2 분이었습니다(python, 파일 시각).
- **예측 셈**(python): 스테이지 910·`added` 28·사전 검사 6, 관문 76, RUN 514·EXPECT 258(새 줄 자리 510–513), 새 열쇠 S4_025(C)·S4_026(T), 장부 418(OBJECT_MATCH 405·CBI 13), `SPARC_C` 67, 허용 계획 63, 시험 86, 회귀 102, PROVENANCE 1365·MODIFICATIONS 900, README 앞 토큰 37·새 토큰 3.

### 977.2 방법(§974 꼴, 단위 둘은 §964 꼴; 반영 비교는 새 도구 `10_tools/reconstruction/m4_sparc_scadopt.py`)
1. **07 기록**(`scratch/p977/write977.py`; 단정을 모두 먼저, 보존본 다음, 쓰기 마지막):
   - 새 파일 둘 = p01 바이트 그대로(모드 644).
   - PROVENANCE 두 행(7 칸) `authored`: D024(참고 글 없음), SPARC 전용 새 파일, D237·D296·D297·D298; 출처 칸 `(none; written from the original bytes)`; sccsid 글은 원본 `__data` 바이트(D237, §934 꼴); 구조체·필드 이름과 `int` 반환은 가칭; 범위·기호(C: 텍스트 [0xf00b86a0, 0xf00b872c) 140 B 의 넷, `__data` 0xf011f1b0 36 B; T: [0xf00b949c, 0xf00b94bc) 32 B 의 하나, `__data` 0xf011f9c8 38 B); 단위 C·T 는 §975.2 의 단서이지 원래 파일 경계의 증명이 아니고 `_scsi_slave` 의 소속은 정해지지 않음; 파일 SHA; 기록 둘(§976·§977).
   - MODIFICATIONS 두 행(`| 2026-12-04 | `, `plan 977 (D298)`, 근거 칸 §976 기록).
   - README 46 번째 항목 끝에 한 문장(줄바꿈 60 그대로; 새 경로 둘·`--plan 977` 각 한 번; 앞 토큰 37 개(§974 의 35 + `zs_async.c` 경로·`--plan 974`)는 쓰지 않음).
2. **`stage_sparc.py`**(더하기만; 바뀐 옛 줄 다섯): 머리 설명 §977 문단, `SPARC_C` 두 항목(977), 상수 `STAGE_974`·`STAGE_974_SHA`(247cad62…)·`SC977 = {경로: SHA}`(둘), `precheck_977`(`precheck_974` 꼴, 항목 2 × 3 = 6), 사슬 `ts`·`pre`(맨 앞), 관문 `(974, STAGE_974)`(76, 새 `sparc974`, 조건 `PLAN >= 977`), 허용 계획 977. 시험 `test_precheck_977`(85 → 86; `test_precheck_974` 를 옮겨 이름·상수를 바꾸고, 사전 검사 6, 변형 고정 글은 두 파일에서 각각 한 번 있는 줄 `return (*ap->a_ops->getcap)(ap, cap, whom);\n`·`return (*pkt->p_tran->transport)(pkt);\n` 을 python 으로 확인해 씀). 고치기 스크립트 `scratch/p977/edit_stage977.py` 는 difflib 로 바뀐 옛 줄이 [332, 2387, 2388, 3719, 3907] 임을 단정합니다.
3. **스테이지** `m3p977-stage` 예측 910·`replaced` 73·`added` 28, 사전 검사 6. **관문** 76.
4. **명령** `m3p977-cc`: `m3p974-cc` 줄(`V974__` → `V977__`, 출력 낱말만) 다음에 §976 p01 네 줄(`-M` 그대로, 컴파일 줄 출력만 `P976p01__C1__scsi_control.o` → `V977__S4_025__scsi_control.o`, `P976p01__T1__scsi_transport.o` → `V977__S4_026__scsi_transport.o`). 탐침 네 줄은 `m4_sparc_scm.commands('01')` 로 만들고 얼린 `m4p976-sparc-p01.cmd` 와 같음을 단정합니다. RUN 514·EXPECT 258.
5. **실기** `scratch/p977/run977.sh`(`run974.sh` 꼴; 바꿀 자리 수는 python 으로 셈하고 단정). 돌리기 전 LOCK·gnfsd. 지문 기준 `08_build/artifacts/m4p976/p01-tools-post.txt`.
6. **반영 비교**(두 번 같음; 기록 `09_validation/reconstruction/m4-sparc-sc-adopt-20261204.json`). 새 도구는 `m4_sparc_zaadopt.py` 를 바탕으로 단위 둘 고리(`m4_sparc_ksadopt.py` 꼴)를 넣어 새로 씁니다(바뀌는 곳이 많아 단정 치환 대신, 차이를 `scratch/p977/scadopt-vs-zaadopt.diff` 로 남겨 검토; 앞 도구는 바꾸지 않음).
   - 256 객체가 `m3p974-cc` 와 파일째 같고, 명령 0–509 의 상태·로그가 같음.
   - 새 객체 둘: 각각 코드 뷰가 §976 p01 탐침 객체와 같음(판정 조건; 파일째 같음과 stab 은 기록만), `-M`·컴파일 로그가 탐침 로그(C 는 탐침 00·01, T 는 02·03)와 바이트째 같고 stderr 빈 것, `m4_sparc_scm` 의 `original_ok`·`gates`(이미지 이름)·`data_check`·L1(고정 자리)·`judge` 로 `supported`.
   - 07 파일 둘(= p01 바이트), PROVENANCE·MODIFICATIONS 각 두 행, README 문장, D296·D297·D298 행, 스테이지·관문.
   - **M4 장부** 413 → 418(이름 다섯 모두 OBJECT_MATCH; OBJECT_MATCH 405·CBI 13).
7. **시험** `test_m4_sparc_scadopt.py`(§974 시험 꼴; `adopt_lines`·`readme_sentence_ok`·`unit_ok`·`ledger` 의 음성 사례 포함). **회귀** 101 + §974 반영 비교 = 102(`scratch/p974/regress.py` → `scratch/p977/regress.py`, 새 일 `('m4_sparc_zaadopt.py', 'compare', 974)`, 기준 `scratch/p974/re%d.json`, plan 925 기준 `scratch/p974/re925.json`, 도구 칸 차이는 `stage_sparc.py` 만 허용, `ALL True 102` 아니면 종료 1). **독립 검증** `scratch/p977/verify977.py`(verify974 꼴, 프로젝트 도구 없음; 새 객체는 재배치가 없으므로 텍스트·자료 바이트를 원본과 그대로 맞댐).
   - **앞 검증기**(D246) verify976 본문(= 전체) 예측: 상태 검사 "07 unchanged … 10_tools: only the new scm tool and test; 09_validation: only the new record" 하나만 BAD, `FAILURES 17 / 18`. 기록 976 의 도구 목록에는 `stage_sparc.py` 가 없고 입력 파일도 바뀌지 않으므로 SHA 검사는 참으로 남는다고 봅니다(실행으로 확인).

### 977.3 하지 않는 것
링크·부팅은 하지 않습니다. 커밋은 하지 않습니다. 다른 단위(SC·R/D·S·ESP)와 앞 기록·도구·검증기는 건드리지 않습니다. p01 글은 한 바이트도 바꾸지 않습니다.

### 977.4 교차검토(codex, 977.1–977.3 코딩 전, 2026-12-04; gpt-6.1-sol, 읽기 전용) 판정
codex 는 다섯 항목 모두 "문제 없음" 으로 답했습니다. 아래 표는 그 주장들을 제가 직접 열거나 python 으로 다시 확인한 것입니다(codex 의 동의는 근거로 쓰지 않음).

| codex 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| 977.1 사실(SHA·줄 번호 332/2387/2388/3719/3907/219/1985/3584, 시험 85, PROVENANCE 1363, MODIFICATIONS 898, README 꼬리)이 맞음 | 같은 값은 제 `facts977.py` 실행(`_facts.out`)에서 나온 것이며, 줄 번호는 그 스크립트가 `stage_sparc.py` 를 줄마다 찾아 얻은 값 | ✅ 사실(제 출력과 같음) |
| 예측 수(910/28/6, 76, 514/258, S4_025/026, 418 = 405 + 13 등)가 도구 꼴과 맞음 | `scratch/p977/calc977.py` → `_calc.out`; `precheck_974` 가 파일마다 셋을 내는 것은 `stage_sparc.py` 3577–3580 에서, 관문 사슬 꼴은 3719–3723 에서 열어 확인 | ✅ 사실 |
| 반영 로그 자리 C 510/511 ↔ 탐침 0/1, T 512/513 ↔ 2/3(`ksadopt` 의 `k = n + 2*j` 꼴) | `m4_sparc_ksadopt.py` 305–313 을 열어 확인; 탐침 로그 00.out 53 B(C)·02.out 57 B(T)는 `_facts.out` | ✅ 사실 → 977.2 6 그대로 |
| `scm.judge` 는 `unit` 다음 `global_ok`, 끝이 `data_ok, stderr_empty`; `original_ok(O)` 는 두 단위를 함께 보는 참/거짓 하나 | `m4_sparc_scm.py` 161·297 줄을 grep 으로 확인 | ✅ 사실 → 새 도구의 전역 검사에 `original_ok` 를 한 번 넣음 |
| D296·D297·D298 행이 있음 | `DECISIONS.md` 300–302 줄을 열어 확인 | ✅ 사실 |
| verify976 본문 예측 `FAILURES 17 / 18`(상태 검사 173–176 만 BAD) | 그 줄을 열어 확인; `check(` 15 개 중 객체 절의 셋이 단위 둘로 돌아 18; 기록 976 의 입력 13·도구 10 과 이 계획이 바꿀 파일 7 개의 교집합이 빈 것을 python 으로 확인 | ✅ 사실(실행으로 다시 확인할 것) |
| 앞 회귀(§974 반영 비교 포함)가 문서 덧붙임 뒤에도 통과(`readme_sentence_ok` 는 같은 항목 뒤 덧붙임 허용, provenance 는 자기 행만) | `m4_sparc_zaadopt.py` 133–140(꼬리 시작·토큰 수)과 296–300(첫 칸 = OVL 행)을 열어 확인. 제 새 문장은 `` `zs_async.c` `` 경로와 `` `--plan 974` `` 를 쓰지 않으므로 토큰 수가 그대로 | ✅ 사실(회귀 실행으로 확인할 것). codex 의 메모리 모의 실행 결과는 근거로 쓰지 않음 |

### 977.5 결과(2026-12-04; 07 반영, D298)
- **내 오류(먼저)**: `scratch/p977/run977.sh` 를 만들 때 단정이 두 번 멈췄습니다. 새 머리 줄 자체에 바탕 run 이름 `m3p974-cc` 가 들어 있다는 것을 셈에 넣지 않아 기대 개수가 틀렸고, 그대로 전역 치환했다면 그 이름까지 `m3p977` 로 바뀔 뻔했습니다. 머리 줄과 지문 줄을 자리표로 막고 전역 치환한 뒤 되돌리는 차례로 바꾸고, 개수는 python 으로 계산해 단정했습니다. 두 번 모두 파일을 쓰기 전에 멈췄습니다.
- **07**: 새 파일 `07_kernel/v183.34/sparc/src/bsd/dev/sparc/scsi_control.c`(9f81a06d, 48 줄)·`scsi_transport.c`(f6dfdf12, 29 줄), 모드 644, = §976 p01 바이트 그대로. PROVENANCE 1363 → 1365, MODIFICATIONS 898 → 900, README 항목 46 에 한 문장(`--plan 977`). 쓰기 도구 `scratch/p977/write977.py`, 사본 `scratch/p977/*.before977`.
- **`stage_sparc.py`** 3924 → 3951 줄(바뀐 옛 줄 다섯 332·2387·2388·3719·3907, `scratch/p977/edit_stage977.py` 가 difflib 로 단정), `SPARC_C` 67, `STAGE_974`·`STAGE_974_SHA`·`SC977`(07 글 SHA 둘 고정), `precheck_977`(항목 여섯). 시험 85 → 86 OK(`test_precheck_977`; 두 파일 각각의 한 바이트 변형과 빠짐을 음성 사례로 더함; `scratch/p977/test_stage_sparc.out`).
- **스테이지** `m3p977-stage`: 파일 910, 바뀜 73, 더함 28, 사전검사 6/6; 관문 76 모두 참(새 `sparc974`; `08_build/artifacts/m3p977/gates/gates.json`).
- **반영 비교**(새 도구 `m4_sparc_scadopt.py`; zaadopt 와의 차이 `scratch/p977/scadopt-vs-zaadopt.diff` 468 줄; 시험 6 OK `scratch/p977/test_scadopt.out`): run `m3p977-cc`(RUN 514, EXPECT 258, 상태 모두 0, 지문 앞뒤 = §976 p01; `scratch/p977/run977.out`)에서 받아들임 열쇠 열 모두 참. 앞 객체 256 개가 `m3p974-cc` 와 파일째 같고 명령 0–509 의 상태·로그도 같습니다. 새 객체 `V977__S4_025__scsi_control.o`·`V977__S4_026__scsi_transport.o` 는 각각 §976 p01 탐침 객체와 파일째 같고(디버그 항목 49 = 49, 28 = 28), L1 OBJECT_MATCH(이유 없음), 자료 검사 참. 비교 두 번이 바이트로 같습니다(`scratch/p977/cmp1.json` = `cmp2.json`).
- **기록**: `09_validation/reconstruction/m4-sparc-sc-adopt-20261204.json`(f367fadb, = cmp1). **M4 장부 413 → 418**(OBJECT_MATCH 405 + CODE_BSS_INFERRED 13; 이름 다섯).
- **회귀**: `scratch/p977/regress.py` **ALL True 102**(§974 반영 비교 하나 더함; plan 925 예외는 예측대로 문서 넷만 다름; 도구 칸 차이는 `stage_sparc.py` 만; 약 1 분; `scratch/p977/regress.out`). 977.4 표의 회귀 행을 이 실행으로 확인했습니다.
- **검증**: 독립 검증 `scratch/p977/verify977.py`(verify974 의 Mach-O 읽기만 옮김, 프로젝트 도구 없음; 재배치가 없어 텍스트·자료 바이트를 원본과 그대로 맞댐) **ALL OK 28 / 28**(`scratch/p977/verify977.out`). 앞 검증기(D246) verify976 본문: **FAILURES 17 / 18**(`scratch/p977/verify976-after977.out`) — BAD 는 상태 검사 하나뿐이며 977.2 의 예측대로입니다.
- **다음**: `scsi_control.c` 묶음의 남은 단위(SC: `_scsi_slave` 자리 포함 1,604 B, R/D, S, ESP)나 §962 의 다른 M4-c, M6 은 사용자 결정 뒤입니다. §975–§977 은 커밋하지 않았습니다.
