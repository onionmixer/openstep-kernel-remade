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

## 보관된 세부 계획 색인 (§11–789, §791–1042)

§11–244 는 절 번호·내용을 바꾸지 않고 `02_plan/plans/` 의 보관 파일 세 개로 옮겼다(2026-10-03, 사용자 결정 D026). §245–320 도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-245-320.md` 로 옮겼다(2026-10-05, 사용자 지시 “완료된 작업은 완료 문서로 분리”). 기존 인용 "RECONSTRUCTION_PLAN.md N"(N = 11–244)은 아래 색인의 보관 파일에서 같은 번호 절을 찾는다. §321–373 도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-321-373.md` 로 옮겼다(2026-10-07, 사용자 지시 “완료된 작업은 완료 문서로 분리해도 됩니다”; 이 묶음 안의 진단 메모 §341·365·369·371 도 함께 옮김 — 이어지는 진단은 §374). §374 부터는 이 파일 끝에 이어 쓴다. 옮김 검증: 보관 파일 본문을 이어 붙이면 원래 줄과 같음(Python, 아래 숫자). §374–408(x86 마무리, L2·L3)과 §409–436(m68k M0–M3)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-374-408.md`·`plans/RECONSTRUCTION_PLAN-409-436.md` 로 옮겼습니다(2026-10-09, 사용자 지시 “완료된 작업은 알맞게 정리”). 이 옮김의 검증(Python): 두 보관 파일의 본문 1162·1736 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 63 줄을 더한 것과 같습니다. §437 부터는 이 파일 끝에 이어 씁니다. §437–447·§449–457(m68k M3 끝·M5)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-437-457.md` 로 옮겼습니다(2026-10-15, 사용자 지시 “완료된 내용은 정리”). §448 은 멈춘 절(사용자 결정 대기)이라 본문에 남겼습니다. 이 옮김의 검증(Python): 보관 파일 본문 1348 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 21 줄을 더한 것과 같습니다(색인 제목·머리 문단 두 줄 고침 포함). §458 부터는 이 파일 끝에 이어 씁니다. §448·§458–469(m68k M5 의 `ns_timer`·`in_pcb`…`nfs`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-448-469.md` 로 옮겼습니다(2026-10-16, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 에서 완료된 내용은 정리합니다”). §448 은 §468·§469 로 끝나 함께 옮겼습니다. 이 옮김의 검증 숫자는 아래 python 검사로 냈습니다(보관 본문 1343 줄). §470 부터는 이 파일 끝에 이어 썼습니다. §470–482(m68k M5 의 남은 객체 조사와 `kern_exit`…`miniMon`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-470-482.md` 로 옮겼습니다(2026-10-23, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 이 옮김의 검증(python): 보관 본문 1707 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 13 줄과 "현재 상태와 다음 일" 절을 더한 것과 같습니다(색인 제목·머리 문단 고침 포함). §483 부터는 이 파일 끝에 이어 썼습니다. §483–494(m68k M5 마무리)와 §495–508(m68k M4 시작)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-483-494.md`·`plans/RECONSTRUCTION_PLAN-495-508.md` 로 옮겼습니다(2026-10-24, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 이 옮김의 검증(python): 두 보관 본문이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 26 줄을 더하고 "현재 상태와 다음 일" 절의 M4 항목을 새로 쓴 것과 같습니다(색인 제목·머리 문단 고침 포함). §509 부터는 이 파일 끝에 이어 씁니다. §509–523(m68k M4: `mem`·`libc.s`·`monitor.s`·`machargs`·`in_cksum`·`in_bootp`)과 §525–538(`autoconf`·`kern_machdep`·`kdp_machdep`·`clock`·`nextdbgasm`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-509-523.md`·`plans/RECONSTRUCTION_PLAN-525-538.md` 로 옮겼습니다(2026-10-26, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). §524(`np.c`)는 1997 `nextdev/dma.h` 배치에 대한 사용자 결정을 기다리는 멈춘 절이라 본문에 남겼습니다(§448 과 같은 처리). 이 옮김의 검증(python): 두 보관 본문 1069·604 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 29 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §539 부터는 이 파일 끝에 이어 씁니다. §524(`np.c` — §543–549 에서 끝남)·§539–549(`machine_clock`·1997 `dma.h`·`dma.c`·`np.c`)와 §550–566(사운드 `snd_rcv`…`snd_dspqueue`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-524-549.md`·`plans/RECONSTRUCTION_PLAN-550-566.md` 로 옮겼습니다(2026-10-30, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 진행 중인 §567–569(`fd_subr.c`)는 본문에 남겼습니다. 이 옮김의 검증(python): 두 보관 본문 509·686 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 29 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §567 부터는 이 파일 끝에 이어 썼습니다. §567–579(floppy `fd_subr`·`fd_io`·`fd_driver`·`fd_cmds`)·§580–600(`next/machdep.c` 와 전체 `mon/global.h`)·§601–614(행 300–302·263·314·313 의 작은 단위들)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-567-579.md`·`plans/RECONSTRUCTION_PLAN-580-600.md`·`plans/RECONSTRUCTION_PLAN-601-614.md` 로 옮겼습니다(2026-10-30, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”). 진행 중인 §615–616(`pagemove` 와 함수 표 나눔)은 본문에 남겼습니다. 이 옮김의 검증(python): 세 보관 본문 457·615·789 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 1861 줄을 빼고 색인 48 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §617 부터는 이 파일 끝에 이어 씁니다. §615–622(`pagemove`·함수 표 나눔·`trap.c` 첫 진단·1997 `struct pcb`)·§623–636(`pcb.c`·`trap.c`)·§637–642(64 비트 보조 함수·`kernel_pmon.c`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-615-622.md`·`plans/RECONSTRUCTION_PLAN-623-636.md`·`plans/RECONSTRUCTION_PLAN-637-642.md` 로 옮겼습니다(2026-10-31, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”). 진행 중인 절은 없습니다. 이 옮김의 검증(python): 세 보관 본문 456·529·289 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §615 앞의 빈 줄과 그 뒤 1276 줄을 빼고 색인 28 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜와 다음 후보 줄 날짜를 고친 것과 같습니다. §643 부터는 이 파일 끝에 이어 씁니다. §643–655(`snd_stream`·`snd_unix`·`st`·1997 `scsi_ctrl`·`sg`)·§656–674(`sf_access`·`sd`·`scsi`·`sc`·`zscom`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-643-655.md`·`plans/RECONSTRUCTION_PLAN-656-674.md` 로 옮겼습니다(2026-11-01, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”; §664·§671 은 절 제목이 없어 색인에 없고, §663·§670 안의 결과 절로 함께 옮겨짐). 진행 중인 절은 없습니다. 이 옮김의 검증(python): 두 보관 본문 616·744 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §643 앞의 빈 줄과 그 뒤 1361 줄을 빼고 색인 30 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜·다음 후보 줄·SPARC 줄을 고친 것과 같습니다. §675–689(m68k M4 의 `if_bus`·`km`·`od`·`pmap`·`ev`)와 §723–729(`ev_ioctl`·`if_en`·`ev_kbd`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-675-689.md`·`plans/RECONSTRUCTION_PLAN-723-729.md` 로 옮겼습니다(2026-11-03, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”; §680·§684 는 절 제목이 없어 색인에 없고, §679·§683 안의 결과 절로 함께 옮겨짐). §690–722(다른 세션의 `ev_mouse` 단위 진단)는 그 단위가 아직 받아들여지지 않아 본문에 남겼고, 이어지는 이 세션의 §730–733 도 본문에 있습니다(§448·§524·§567 과 같은 처리; §723–729 는 그 사이에 끼어 있어 따로 옮김). 이 옮김의 검증(python): 두 보관 본문 1223·763 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §675 앞의 빈 줄과 그 뒤 1223 줄, §723 앞의 빈 줄과 그 뒤 763 줄을 빼고 색인 20 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜와 받아들인 객체·다음 후보·이벤트 단위 줄을 고친 것과 같습니다. §734 부터는 이 파일 끝에 이어 씁니다. §690–789(이미 따로 보관한 §723–729 제외)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-690-722.md`·`plans/RECONSTRUCTION_PLAN-730-739.md`·`plans/RECONSTRUCTION_PLAN-740-754.md`·`plans/RECONSTRUCTION_PLAN-755-771.md`·`plans/RECONSTRUCTION_PLAN-772-777.md`·`plans/RECONSTRUCTION_PLAN-778-789.md` 로 옮겼습니다(2026-11-09, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §690–722 는 그 단위를 §736 에서 받아들였으므로 함께 옮겼습니다. §759·§780 은 절 제목이 없어 색인에 없고, §758·§779 안의 결과로 함께 옮겨졌습니다. 이 옮김의 검증(python): 여섯 보관 본문의 줄을 이어 붙이면 §690 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 8 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §690 앞의 빈 줄과 그 뒤 줄을 빼고 색인 줄을 더하고 색인 제목·이 문단을 고친 것과 같습니다. §790 부터는 이 파일 끝에 이어 씁니다. §791–908(SPARC M0·M2·M3·M5)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-791-795.md`·`plans/RECONSTRUCTION_PLAN-796-808.md`·`plans/RECONSTRUCTION_PLAN-809-817.md`·`plans/RECONSTRUCTION_PLAN-818-841.md`·`plans/RECONSTRUCTION_PLAN-842-865.md`·`plans/RECONSTRUCTION_PLAN-866-889.md`·`plans/RECONSTRUCTION_PLAN-890-908.md` 로 옮겼습니다(2026-11-16, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 일곱 보관 본문의 줄을 이어 붙이면 §791 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 6 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §791 앞의 빈 줄과 그 뒤 줄을 빼고 색인 118 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 다음 후보 줄을 고친 것과 같습니다. §909 부터는 이 파일 끝에 이어 씁니다. §909–924(SPARC M5 다섯째 묶음: `disk_label`·`if_vtrip`·`tty` 의 탐침과 반영(D228–D230), `kern_prot` 넷째–여섯째 탐침(D231 보류), 남은 범위 조사, M5 잔여 `kalloc`·`ns_timer` 의 탐침과 반영(D232·D233), `kern_xxx` 탐침(D234))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-909-924.md` 로 옮겼습니다(2026-11-17, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 진행 중인 §925(D234 반영, 독립 검증 남음)와 §790(SPARC 총괄 계획)은 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 2030 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §909 앞의 빈 줄과 그 뒤 2030 줄을 빼고 색인 16 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §925 와 그 뒤 절은 이 파일 끝에 이어 씁니다. §925–935(SPARC M5 잔여 `kern_xxx`·`vm_unix`·`mach_process` 의 탐침과 반영(D234–D236), M4 범위 조사(D237·D238), 첫 M4 단위 libc 문자열 함수 여섯의 탐침과 반영(D239–D242))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-925-935.md` 로 옮겼습니다(2026-11-22, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 1113 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §925 앞의 빈 줄과 그 뒤 1113 줄을 빼고 색인 11 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §936–943(SPARC M4 의 앞 구간: 64 비트 도우미의 탐침과 `dihelp.c` 반영(D243–D251), 앞 구간 꼬리 `sparclib.s` 의 탐침과 반영(D252–D254), 트랩 표·시작·창 처리 `locore.s` 의 탐침과 반영(D255·D256))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-936-943.md` 로 옮겼습니다(2026-11-23, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 919 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §936 앞의 빈 줄과 그 뒤 919 줄을 빼고 색인 8 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §944–954(SPARC M4 의 가운데 구간: 범위 조사(§944, D257), 어셈블리 덩어리 `midasm.s` 의 탐침과 반영(§945·§946, D258·D259), 작은 키 C 일곱의 탐침(§947, D260; §949, D263)과 `checksum_16`·`ufs_machdep` 반영(§948, D261·D262), `kern_machdep`·`vm_machdep`·`mem`·`cons` 반영(§950, D264), `in_cksum` 의 RTL 덤프 진단·제자리 탐침·반영(§951–§953, D265–D267), 남은 단위 조사(§954, D268))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-944-954.md` 로 옮겼습니다(2026-11-27, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 786 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §944 앞의 빈 줄과 그 뒤 786 줄을 빼고 색인 11 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §955–972(SPARC M4 가운데 구간 M4-c 의 이어짐: 객체 통째 적격 다섯의 07 글 그대로 탐침(§955, D269; 지지 안 됨), 작은 넷 `next_table`·`next_exception`·`APM`·`miniMonMachdep` 의 바이트 탐침과 반영(§956·§957, D270·D271), `unix_startup` 의 탐침과 반영(§958·§959, D272·D273), 어셈블리 조각 `EventShmemLock.s`·`zsasm.s` 의 탐침과 반영(§960·§961, D274·D275), 남은 M4-c 다시 살핌(§962, D276), `kern_softint` 묶음의 탐침과 `kern_softint.c`·`machdep.c` 반영(§963·§964, D277–D279), `in_cksum` 구간(행 sparc-283)의 탐침과 `intr_iom.c` 반영(§965·§966, D280–D283), zs 묶음의 단위·경계 사실과 E `espdma` 탐침·반영(§967·§968, D284–D286), ZC 의 자료 경계·바이트 탐침(§969, D287), `_zslevel6intr` RTL 진단(§970, D288), `register short v` 단위 경로 탐침(§971, D289), `zs_common.c` 반영(§972, D290))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-955-972.md` 로 옮겼습니다(2026-12-04, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 1390 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §955 앞의 빈 줄과 그 뒤 1390 줄을 빼고 색인 18 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §973–982(SPARC M4 가운데 구간 M4-c 의 이어짐: zs 묶음 ZA 의 바이트 탐침과 `zs_async.c` 반영(§973·§974, D293–D295), `scsi_control.c` 묶음의 나눔 조사(§975, D296), T·C 바이트 탐침과 `scsi_transport.c`·`scsi_control.c` 반영(§976·§977, D297–D299), SC 바이트 탐침(RTL 진단으로 뒤집은 if/else)과 S1 꼴 `scsi_config.c` 반영(§978·§979, D300–D303), R 바이트 탐침과 R1 꼴 `scsi_resource.c` 반영(§980·§981, D304·D305), S 바이트 탐침과 RTL 진단(함수 11/13 맞음, `_scsi_mname` 이 남아 D311 로 멈춤; §982, D306–D311))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-973-982.md` 로 옮겼습니다(2026-12-06, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 1155 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §973 앞의 빈 줄과 그 뒤 1155 줄을 빼고 색인 10 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §983–990(SPARC M4 가운데 구간 M4-c 의 이어짐: ESP 나눔 조사와 바이트 탐침(p32 에서 닫음; §983·§984, D313–D319), 남은 M4 다시 셈(§985·§990, D320·D325), fb 조각의 탐침과 F4 네 파일 반영(§986·§987, D321·D322), sendsig 조각의 탐침과 `unix_signal.c` 반영(§988·§989, D323·D324))와 §991–1000(le 조각의 탐침과 `lebuffer.c`·`ledma.c` 반영(§991·§992, D326·D327), kdp 조각의 탐침과 `kdp_machdep.c` 반영(§993·§994, D329·D330), sparc-354 조각의 탐침과 `consconf.c`·`dma.c` 반영(§995·§996, D332·D333), 남은 M4 다시 셈(§997, D335), 마우스 조각에서 peek/poke 조각으로 바꿈(§998, D336·D337), peek/poke 조각의 탐침과 F4 네 파일 반영(§999·§1000, D337·D338))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-983-990.md`·`plans/RECONSTRUCTION_PLAN-991-1000.md` 로 옮겼습니다(2026-12-08, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 두 보관 본문 956·1231 줄의 줄을 이어 붙이면 §983 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 1 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §983 앞의 빈 줄과 그 뒤 줄을 빼고 색인 18 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §1001–1009(시계·복사 조각의 나눔 조사·탐침과 K2 꼴 `machine_clock.c`·`fault_copy.c` 반영(§1001–§1003, D339–D341), fillsysinfo·memerr·fpu 의 탐침과 FM_P 꼴 `fillsysinfo.c`·`fpu.c` 반영(§1004·§1005, D342·D343), 남은 M4 다시 셈(§1006, D344), pcb 의 탐침·RTL 진단과 `pcb.c` 반영(§1007–§1009, D345–D347))와 §1010–1021(trap/syscall 조각의 나눔 조사와 탐침(§1010·§1011, D348·D349), 남은 6 B 의 RTL 진단과 GCC 배정 모형(§1012–§1016, D350–D354), 세 단위 확인과 T1 꼴 `trap.c` 반영(§1017·§1018, D355·D356), SPARC `authored` 파일의 출처 재기와 고지·출처 고침, `dihelp.s`(§1019·§1020, D357·D358), 남은 M4 다시 셈과 조각 A 나눔 조사(§1021, D359))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-1001-1009.md`·`plans/RECONSTRUCTION_PLAN-1010-1021.md` 로 옮겼습니다(2026-12-18, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 두 보관 본문 947·1037 줄을 이어 붙이면 §1001 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 1 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §1001 앞의 빈 줄과 그 뒤 줄을 빼고 색인 21 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §1022–1032(조각 A 의 탐침과 다섯 파일 반영(§1022·§1023, D360·D361), 조각 B 의 나눔 조사(§1024, D362), P5·P6 의 탐침과 세 파일 반영(§1025·§1026, D363·D364), P3·P4·x3 의 탐침과 세 파일 반영(§1027·§1028, D365·D366), P2·x2 의 탐침과 두 파일 반영·`pmap.h`(§1029·§1030, D367·D368), P1·x1 pmap 본체의 탐침과 `pmap.c` 반영(§1031·§1032, D369·D370))와 §1033–1042([0xf00aaf0c, 0xf00b1870) 의 나눔 조사(§1033, D371), PROM 함수와 `_atou` 의 탐침과 `prom.c`·`atou.c` 반영(§1034·§1035, D372·D373), 장치 자동 구성의 탐침과 `autoconf.c` 반영(§1036·§1037, D374·D375), 부동소수점 에뮬레이터의 나눔 조사·탐침 둘과 `map_alloc.c`·`fpu_sim.c` 반영(§1038–§1041, D376–D379), 남은 작은 조각 12 개의 소속 조사(§1042, D380))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-1022-1032.md`·`plans/RECONSTRUCTION_PLAN-1033-1042.md` 로 옮겼습니다(2026-12-20, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 두 보관 본문 684·649 줄을 이어 붙이면 §1022 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 1 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §1022 앞의 빈 줄과 그 뒤 줄을 빼고 색인 21 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §1043 부터는 이 파일 끝에 이어 씁니다.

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

## 현재 상태와 다음 일 (2026-12-20)

- m68k 는 M7·M8 까지 끝났습니다. 지금의 07 로 한 번에 다시 만든 커널이 원본과 바이트 단위로 같고(§787, run `m7p787-cc1`·`m7p787-ln1`), QEMU 에서 Workspace 까지 부팅합니다(§788). 아래 2026-11-03 항목의 m68k 수치(M5 206/208, 코드 차이가 남은 객체 2 개, M4 67 개)는 그 시점의 기록이며, 지금은 M5 코드 검증 208/208, M4 76 개입니다.
- SPARC 는 §790 총괄 계획에 따라 M0·M2·M3 를 마치고, M5 는 보류 둘만 남기고 M4 를 진행 중입니다(§791–1042 는 보관). M5 221 단위 집계는 OBJECT_MATCH 189 + CODE+BSS_INFERRED 28 + L1_RESOLVED_MATCH 2, 남은 2(`kern_prot`(D231 보류)·`ip_output`(보류))이고, M5 잔여 다섯 단위(§919)는 모두 받아들였습니다(`kalloc`·`ns_timer` 는 CODE+BSS_INFERRED §921·§923, `kern_xxx`·`vm_unix`·`mach_process` 는 OBJECT_MATCH §925·§928·§930). M4 는 §931 에서 범위를 정했고(M4 198,596 B, M6 219,116 B), 앞 구간 [0xf0002000, 0xf000885c) 의 원본 기호 82 를 모두 받아들였습니다(SPARC M4 장부 82, 모두 OBJECT_MATCH: libc 문자열 함수 6 §935(D239·D240·D242), 64 비트 도우미 14 `dihelp.c` §939(D251; §1020 에서 `dihelp.s` 로 바꿈, D358), 앞 구간 꼬리 30 `sparclib.s` §941(D254), 트랩 표·시작·창 처리 32 `locore.s` §943(D256)). 가운데 구간 M4-c(0xf0094288–0xf00c5f30, §944 에서 범위 조사)에서는 어셈블리 덩어리 224 `midasm.s` §946(D259)와 작은 키 C 일곱(`checksum_16`·`ufs_machdep` §948(D261·D262), `kern_machdep`·`vm_machdep`·`mem`·`cons` §950(D264), `in_cksum` §953(D267; §951 RTL 덤프 진단, §952 제자리 탐침))을 받아들여 SPARC M4 장부가 82 → 306 → 309 → 322 → 323 입니다(모두 OBJECT_MATCH). §954 조사에서 M4-c 의 키 있는 행 57(33,524 B)이 남았고, 객체 통째 탐침 적격 다섯(m68k `next_table`·`next_exception`·`APM`·`miniMonMachdep`, x86 `unix_startup`)을 찾았습니다. 이어 §955–972 에서 작은 넷 §957(D271)·`unix_startup` §959(D273)·`EventShmemLock.s`·`zsasm.s` §961(D275)·`kern_softint.c`·`machdep.c` §964(D278·D279; `machdep` 13 은 CODE+BSS_INFERRED)·`intr_iom.c` §966(D282·D283)·`espdma.c` §968(D286)·`zs_common.c` §972(D290; §970 RTL 진단으로 `register short v`)를 받아들여 SPARC M4 장부가 323 → 341 → 343 → 351 → 366 → 380 → 383 → 392(OBJECT_MATCH 379 + CODE+BSS_INFERRED 13)입니다. 이어 §973–982 에서 ZA `zs_async.c` §974(D294)·C·T `scsi_control.c`·`scsi_transport.c` §977(D298; §975 나눔 조사)·SC 의 S1 꼴 `scsi_config.c` §979(D302·D303; §978 RTL 진단으로 뒤집은 if/else)·R1 꼴 `scsi_resource.c` §981(D305; 12 이름 모두 CODE+BSS_INFERRED)를 받아들여 SPARC M4 장부가 392 → 413 → 418 → 422 → 434(OBJECT_MATCH 409 + CODE+BSS_INFERRED 25)입니다. §982 S(`scsi_control.c` 묶음 넷째 단위) 탐침은 함수 11/13 까지 맞추고 `_scsi_mname` 이 남아 D311 로 멈췄고, 이어진 §983–§984 의 ESP 나눔 조사와 바이트 탐침도 p32(MATCH 57/58, `_esp_reconnect` 의 레지스터 배정이 남음)에서 닫았습니다(D319; 07·장부 불변). 이어 §985–1000 에서 fb 네 파일 `fbutil.c`·`cg14.c`·`sx.c`·`s24.c` §987(D322)·`unix_signal.c` §989(D324)·le 두 파일 `lebuffer.c`·`ledma.c` §992(D327)·`kdp_machdep.c` §994(D330; Darwin 0.1 ppc 고지, 14 이름 CODE+BSS_INFERRED)·`consconf.c`·`dma.c` §996(D333)·peek/poke 네 파일 `peekpoke.c`·`memlist.c`·`devpath.c`·`obio.c` §1000(D338; `peekpoke`·`memlist` 의 8 이름 CODE+BSS_INFERRED)를 받아들여 SPARC M4 장부가 434 → 442 → 444 → 449 → 463 → 472 → 491(OBJECT_MATCH 444 + CODE+BSS_INFERRED 47)입니다. §997 다시 셈에서 남은 M4 는 582 항목·134,336 B(§1000 받아들임 전)였고, 마우스 조각(sparc-394)은 ObjC `bsd/dev/sparc/SUNMouse.m` 과 한 컴파일 단위라 peek/poke 조각으로 바꾸었습니다(§998, D337). 이어 §1001–1021 에서 시계·복사 `machine_clock.c`·`fault_copy.c` §1003(D341; `machine_clock` 14 이름 CODE+BSS_INFERRED)·`fillsysinfo.c`·`fpu.c` §1005(D343)·`pcb.c` §1009(D347; §1008 RTL 진단으로 volatile 읽기)·`trap.c` §1018(D356; §1012–§1016 의 배정 모형으로 남은 6 B 를 풂)를 받아들여 SPARC M4 장부가 491 → 514 → 528 → 552 → 570(OBJECT_MATCH 509 + CODE+BSS_INFERRED 61)입니다. §1019–§1020 에서 참조 글을 따른 파일 23 개에 원래 고지를 넣고 `dihelp.c` 를 `dihelp.s` 로 바꾸었습니다(D357·D358; 코드 불변). §1021 다시 셈에서 남은 M4 는 473 항목·110,792 B 였습니다(D359). 이어 §1022–1042 에서 조각 A 다섯 파일 §1023(D361)·조각 B 의 여덟 파일과 pmap 본체 `pmap.c` §1026·§1028·§1030·§1032(D364·D366·D368·D370)·`prom.c`·`atou.c` §1035(D373)·`autoconf.c` §1037(D375)·`map_alloc.c`·`fpu_sim.c` §1041(D379)를 받아들여 SPARC M4 장부가 570 → 596 → 624 → 652 → 676 → 734 → 799 → 835 → 865(OBJECT_MATCH 729 + CODE+BSS_INFERRED 136)입니다. 남은 M4 는 151 항목·32,904 B 이고, 멈춰 둔 `scsi_control` 묶음 71 항목·20,132 B 를 뺀 작은 조각 12 개의 소속을 §1042 에서 조사했습니다(D380): 41 항목·7,476 B 는 ObjC 파일 여섯의 일부(M6), 39 항목·5,296 B 는 C 파일 셋(`BasicConsole.c`·`FBConsole.c`·`ev.c`)입니다. §1021 까지는 커밋·푸시했고, §1022–§1041 은 커밋했으며(푸시하지 않음), §1042 와 이 보관은 커밋하지 않았습니다. 다음 단위는 사용자 결정 대기이며, M9(L4 회귀 시험)는 보류입니다(D181).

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

## 1043. M4-SPARC-111 — D381: ObjC 조각 41 항목을 M6 목록으로 옮김 + C 파일 셋 [0xf00bdce4, 0xf00bf194) 5,296 B·39 항목(`BasicConsole.c`·`FBConsole.c`·`ev.c`)의 바이트 탐침(코딩 전 계획, 2026-12-21; 07 불변, 실기 컴파일만; §1040 꼴)

### 1043.1 사실(python; `scratch/p1043/facts1043.py` → `_facts.out`; 훑기는 §1024 의 `flow.py`)
- **목록 옮김**: §1042 의 열한 조각(41 항목·7,476 B; ObjC 파일 여섯의 일부)을 M4 의 남은 목록에서 빼고 M6 목록에 넣습니다. 사용자가 확정했습니다(D381). M4 에 남는 것은 110 항목·25,428 B(이번 39 항목·5,296 B 와 멈춰 둔 `scsi_control` 71 항목·20,132 B)입니다. M4 장부(865)는 받아들인 함수만 세므로 그대로입니다.
- **네 덩이**(이어져 있음)

| 덩이 | 텍스트 | B | 항목(이름 없음) | 자료 |
|---|---|---|---|---|
| S(열린 일곱) | [0xf00bdce4, 0xf00bddac) | 200 | 7(6) | 없음 |
| B(`BasicConsole.c`) | [0xf00bddac, 0xf00bdef0) | 324 | 5(4) | 없음 |
| F(`FBConsole.c`) | [0xf00bdef0, 0xf00befbc) | 4,300 | 23(22) | [0xf0120550, 0xf0120a48) 1,272 B: `_ohlfs12` 1,152, 글 셋 +1152·+1192·+1232(내용의 끝 1,269) |
| E(`ev.c`) | [0xf00befbc, 0xf00bf194) | 472 | 4(1) | [0xf0120a48, 0xf0120ae8) 160 B: 낱말 셋(글 둘을 가리키는 포인터와 0), 글 넷 +16·+40·+64·+112 |

- `__bss`·공통 기호 없음. `unimp` 없음. 갈래표는 0xf00be15c 안의 둘(45 + 10 낱말, 함수 안 +300·+924).
- **주소의 아래 부분을 넣는 명령**(덩이 첫머리부터): S 없음, B 넷, F 열넷, E 열셋. F 의 둘(0xf00bed28·0xf00bed64)은 흐름을 따라야 보이고(`sethi` 가 갈래의 지연 칸에 있음), 줄 차례로 훑으면 거짓 짝이 하나 생깁니다(0xf00bed4c). `_facts.out` 의 `LO` 줄은 상수와 거짓 짝이 섞여 있어 쓰지 않고, 자리는 `_check1043codex.out` 의 것입니다.
- F 의 0xf01203d0 은 `ohlfs12 − 32 × 12` 입니다(자료 첫머리보다 384 B 앞을 가리킴). 오브젝트 안의 재배치는 자료 절 밖을 가리키게 되므로 "행선지가 제 절 안" 관문(`targets_inside`)에 걸립니다. 이 한 곳만 미리 예외로 못박습니다.
- **구조체**: `IOConsoleInfo` 32 B 는 07 의 `bsd/dev/i386/ConsoleSupport.h` 와 같은 칸입니다. FB 의 `priv` 84 B: 화면 너비 0·높이 4, 모드 8, 창의 원점 12·16, 줄의 글자 수 20·화소 24, 열의 글자 수 28·화소 32, 커서 줄 36·칸 40, 색 다섯 44–60, 제목 있음 64, ANSI 상태 68·칸 셋 72–74·포인터 76, 저장한 네모 80. 너비와 높이는 부호 없는 나눗셈과 비교(`srl`, `bgu`)로 쓰입니다.
- **그림 호출**(가칭의 형): `_sparcfbFillRect(0, &r, 색)`, `_sparcfbInvertRect(0, &r)`, `_sparcfbDrawRect(0, &r, 1 또는 2, 자료)`, `_sparcfbMoveRect(0, &r, x, y)`, `_sparcfbSaveRect(0, &r)`, `_sparcfbRestoreRect(0, 저장)`, `_sparcfbClearDisplay(0, 색)`, `_sparcfbRestoreMode(0)`. `r` 은 16 비트 넷(x, y, 너비, 높이)입니다. `_sparcfbs[0]` 이 가리키는 구조체의 +40·+44 가 화면 너비와 높이입니다(1043.5 에서 바로잡음: `_sparcfbs` 는 68 B 구조체들을 가리키는 포인터 하나).
- **Darwin 0.1 `bsd/dev/i386/FBConsole.c` 와 다른 점**(원본에서 봄): `FBPutC` 첫머리에 그래픽 모드 검사 없음; `m` 은 한 번에 2 를 뺌; 값 4 의 글자(`eot`)에서 커서가 한 칸 감(Darwin 은 `del`); 올리기는 네모(x, y+12, 너비, 높이−12)를 (x, y)로 옮긴 뒤 칸을 0 으로, 줄을 하나 빼고 줄 끝까지 지움; `SetTitle` 은 앞뒤 색을 바꾸는 대신 다 쓴 뒤 네모를 뒤집음; `Init` 은 화소 깊이를 가리지 않고 색 다섯이 정해져 있음(0x666666·0xffffff·0·0x666666·0x999999), 경고 창은 320 × 200, 글 창은 640 × 480; `DrawRect`·`EraseRect` 는 그리며 1132 × 832 를 가운데에 놓음.
- **B 의 크기 함수**: 0xfeffe000 의 +22 가 19 일 때만 +80(열)·+81(줄)을 읽음. 이 주소는 받아들인 `fillsysinfo.c` 의 표에 `"eeprom"` 으로 있습니다. 이름은 가칭입니다.

### 1043.2 방법
1. 새 도구 `10_tools/reconstruction/m4_sparc_bcm.py`: `m4_sparc_fpar.py` 에서 단언 치환으로 만듭니다(앞 도구 불변). 자료의 재배치 검사는 `m4_sparc_acfm.py` 의 것을 유닛마다 쓰도록 합니다. 바탕 스테이지 `m3p1041-stage`(951 파일, 4e0d73dd, §1041 기록 f386f5f6 에 고정).
2. 유닛 다섯, 실기 run 하나 `m4p1043-sparc-pNN`(명령 열), 앞뒤 도구 지문, 최대 30 번. 진단 run 은 따로 세고 후보로 쓰지 않습니다.

| 유닛(가칭 파일) | 글 | 자리 |
|---|---|---|
| `BasicConsoleJ` | 머리 + S + B | [0xf00bdce4, 0xf00bdef0) 524 B·12 |
| `ConMisc` | 머리 + S | S |
| `BasicConsole` | 머리 + B | B |
| `FBConsole` | 제 글 | F |
| `ev` | 제 글 | E |

3. 꼴: J = `BasicConsoleJ`·`FBConsole`·`ev`, K = `ConMisc`·`BasicConsole`·`FBConsole`·`ev`. S 가 `kmGraphics.m` 의 끝이라는 꼴은 ObjC 파일이라 여기서 시험할 수 없습니다. S 는 밖을 부르지도 가리키지도 않으므로 두 꼴이 함께 맞을 것으로 봅니다(그러면 바이트로 가를 수 없음).
4. 관문은 §1040 의 것에서 다음만 바뀝니다: 유닛마다 갈래표·밖의 이름·LO10 자리를 정확히, 공통 기호 없음; 자료의 이름은 F 의 `_ohlfs12` 하나, 지역 자료 기호는 E 의 +0 하나; 포인터 낱말은 E 의 둘만(+0 → +40, +4 → +16; 4 바이트, 같은 절 안의 지역 재배치), F 는 0 개; 글의 자리(글꼴 1,152 B 안은 글 찾기에서 뺌: 거기서 거짓 첫머리 14 가 나옴); `targets_inside` 의 예외는 유닛 `FBConsole` 의 +508(HI22)·+512(LO10) 두 재배치이고 절은 `__DATA,__data`, 행선지는 그 첫머리 − 384 일 때만.
   - 원본 검사는 지연 칸과 무효 비트를 지키는 길 따라가기로 참조를 모으고, 제 텍스트·제 자료·글꼴 −384 를 뺀 나머지가 밖의 이름과 정확히 같은지 봅니다. EEPROM 의 고정 주소 셋은 따로 봅니다. 함수 이름은 유닛 사이에서 겹치지 않게 가칭을 둡니다.
5. 판정: `__bss` 가 없으므로 `supported`(OBJECT_MATCH)만 합격입니다. 유닛마다 따로 판정합니다.
6. 글: F 는 07 의 x86 `FBConsole.c`(Darwin 0.1 과 거의 같음, D030)의 함수 차례와 주석 없는 뼈대를 따르고 다른 곳은 바이트에서 씁니다. E 는 07 의 x86 `ev.c` 를 따르고 `_createEventShmem` 은 바이트에서 씁니다. S 와 B 는 바이트에서 씁니다(D024). 헤더는 스테이지에 있는 `bsd/dev/i386/ConsoleSupport.h`·`FBConsPriv.h`·`ohlfs12.h` 를 읽기만 합니다(SPARC 쪽 헤더를 둘지는 받아들일 때 정함).
7. 출처 재기: 지지된 글을 §1019 의 도구로 참조 파일 모두와 견줍니다.
8. 시험 `test_m4_sparc_bcm.py`, 비교 두 번, 독립 검증 `scratch/p1043/verify1043.py`, 앞 검증기는 `verify1042_archived.py` 하나(D246). **예측 BAD 둘**(22/24): "plan … D380 last", "git …".

### 1043.3 하지 않는 것
07·앞 도구·앞 기록 변경, 받아들임, 링크·부팅, 푸시는 하지 않습니다. ObjC 조각의 글은 쓰지 않습니다(M6). `scsi_control` 은 멈춘 그대로입니다(D311·D319). SunOS·gpl·linux 글은 열지 않습니다.

### 1043.4 codex 교차검토와 판정(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 9; 확인은 `scratch/p1043/check1043codex.py` → `_check1043codex.out` 과 `scratch/p1042/_piece3.out`)
| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 네 덩이·자료·목록 셈이 맞음 | 내 python: 항목 39, 크기와 자료 끝 같음 | ✅ |
| LO10 자리: B 252·264·288·300, F 열넷, E 열셋; 줄 차례로 놓치는 것은 둘 | 제 길 따라가기(지연 칸·무효 비트·부름의 레지스터 버림)로 같은 자리와 행선지 | ✅ |
| `_facts.out` 의 `LO` 줄은 예상 목록으로 쓸 수 없음 | 상수와 거짓 짝이 섞여 있음; E 의 둘은 제 스크립트가 `nop`(`sethi 0,%g0`)을 짝의 앞부분으로 본 잘못 | ✅ **제 잘못**; 쓰지 않음 |
| `FBPutC` 의 네 차이와 두 표, 부호 | 표 45·10 낱말, `ldub`/`sll`·`sra`, `bge`·`bl` | ✅ 올리기의 차례를 고쳐 적음 |
| `SetTitle`·`InitWindow` 의 네모 인자와 차례는 x86 글과 같고, 다른 것은 뒤집기·저장 | 명령을 줄마다 읽음; 컴파일로 다시 봄 | ⚖️ **제가 놓침**: `InitWindow` 안쪽 윗선의 색이 다름(1043.5) |
| `Init` 은 앞의 모드가 경고가 아닐 때만 화면을 지움, 모드 2 는 그냥 끝남 | 0xf00bec08 +112–+168 | ✅ |
| x 의 자르기는 16 비트에서(0xfffc), 너비는 32 비트에서(−4) | 낱말 0x1300003f·0x921263fc, 0x960afffc | ✅ |
| 크기 함수는 부호 있게 읽어 부호 없는 16 비트로 견줌 | 0xf00bddf8 +32–+60 | ✅ |
| `createEventShmem` 의 인자와 돌려주는 값; 실패 때 잡은 메모리를 돌려주지 않음 | 0xf00beff8 전체 | ✅(원본의 이상한 점으로 적어 둠) |
| `targets_inside` 는 글꼴 참조의 HI22·LO10 두 재배치 모두 예외가 있어야 함; L1 은 절의 이동량으로 셈해 문제없음 | `m4_sparc_fbm.py:141-173`, `l1_sparc.py:135-176` | ✅ 채택: 자리 둘을 못박음 |
| `original_ok` 는 줄 차례 훑기라 고쳐야 함; 제 자료와 글꼴 −384 는 밖의 이름에서 뺌 | `m4_sparc_fpar.py` 의 해당 함수 | ✅ 채택 |
| ACFM 의 포인터 검사는 `C_PTRS` 고정이고 밖의 기호도 받아들임 | `m4_sparc_acfm.py` 의 `data_relocs_check` 마지막 줄 | ✅ 채택: 유닛마다, 지역만 |
| 글꼴 안에서 거짓 글 첫머리 14 | python: 14(+12 부터) | ✅ 채택 |
| J 안에서 B 의 자리는 452·464·488·500 | python: +200 | ✅ |
| "색이 하나뿐" 은 모호함 | 글을 다시 읽음 | ✅ 고침 |

### 1043.5 실행(2026-12-21)
- 도구 `m4_sparc_bcm.py`(`scratch/p1043/make_bcm.py` 가 만듦)와 시험 13/13. 원본 검사 참.
- **p01**: `BasicConsole` 5/5, `FBConsole` 은 23 가운데 13 이 제자리에서 같음. `ev` 는 `sys/types.h` 가 빠져 컴파일되지 않음. 일곱 함수(S)는 2/7.
- **관문을 p01 뒤에 하나 고침**(codex 는 보지 않음): `ev` 가 읽어야 하는 커널 헤더 `kern/cpu_number.h` 가 `master_cpu` 를 공통 기호(8 B)로 정의합니다. 유닛 `ev` 에서만 이 하나를 허락하고, 원본에서 이 기호가 `__common` 에 있음을 원본 검사에 넣었습니다(D136 과 같은 생각). 다른 유닛에는 공통 기호가 없어야 합니다.
- **진단 run 다섯**(`m4p1043-diag-s1`·`s2`·`f1`–`f3`)으로 찾은 꼴:
  - `is_upper`·`is_lower`: 비교를 그대로 돌려주지 않고 `if` 와 `return` 둘. `get_number`: `for` 고리에서 `n * 10 + (*s - '0')`.
  - `Restore`: `!=` 를 먼저 봄. `Erase`: y 를 먼저 셈. `SetTitle`: 저장한 원점의 선언 자리.
  - 네모의 네 칸은 모두 부호 없는 16 비트(x 의 자르기가 0xfffc).
  - `Init`: `_sparcfbs` 를 선언에서 한 번 읽어 변수에 둠. `_sparcfbClearDisplay` 가 번호에 68 을 곱하므로 `_sparcfbs` 는 68 B 구조체들을 가리키는 포인터입니다(계획의 "포인터 배열" 꼴 적기를 바로잡음).
  - `InitWindow`: 프레임이 8 B 더 큼(쓰이지 않는 지역 변수로 맞춤). 안쪽 윗선을 앞 색으로 그림(x86 글은 바탕 색). 1043.4 에서 "인자가 x86 과 같음" 이라고 확인한 것은 이 색을 놓친 것입니다.
- **p02**: 다섯 유닛 모두 합격. 비교 두 번이 바이트째 같음.

### 1043.6 결과
| 유닛 | 텍스트 | 함수 | 자료 | 판정 |
|---|---|---|---|---|
| `BasicConsoleJ`(S + B) | 524 B 같음 | 12/12 | 없음 | `supported`(OBJECT_MATCH) |
| `ConMisc`(S) | 200 B 같음 | 7/7 | 없음 | `supported`(OBJECT_MATCH) |
| `BasicConsole`(B) | 324 B 같음 | 5/5 | 없음 | `supported`(OBJECT_MATCH) |
| `FBConsole`(F) | 4,300 B 같음(갈래표 55 낱말) | 23/23 | 1,269 B 같음 + 끝 0 셋 | `supported`(OBJECT_MATCH) |
| `ev`(E) | 472 B 같음 | 4/4 | 160 B 같음 | `supported`(OBJECT_MATCH) |

- 꼴 J(일곱 함수와 `BasicConsole` 이 한 파일)와 꼴 K(두 파일) 모두 맞습니다. **일곱 함수가 어느 파일의 것인지는 바이트로 정해지지 않습니다.** 앞의 ObjC 파일 `kmGraphics.m` 의 끝이라는 꼴은 시험하지 않았습니다.
- **바이트로 정해지지 않는 글**: `is_upper` 꼴 셋, `get_number` 의 더하는 차례, `SetTitle` 의 선언 자리, `Init` 에서 포인터를 넣는 자리, `InitWindow` 의 쓰이지 않는 8 B 가 무엇이었는지, 두 콘솔 파일이 `driverkit/generalFuncs.h` 를 읽었는지(읽으면 공통 기호 `master_cpu` 가 생김; 후보는 세 함수를 직접 선언함).
- **출처**(§1019 도구, 참조 6,001 파일): `FBConsole.c` 는 Darwin 0.1 `bsd/dev/i386/FBConsole.c` 와 가깝고(`SetTitle` 0.915, `FBPutC` 0.881, `InitWindow` 0.856; 이어 같은 곳 가장 긴 것 261 낱개), `ev.c` 는 Darwin 0.1 `bsd/dev/ev.c` 와 가깝습니다(`destroyEventShmem` 0.997, `createEventShmem` 0.766; 118 낱개). 둘 다 D030 이 말하는 파일이므로 고지 없이 "nearly the same as Darwin 0.1 …" 을 머리에 적었습니다. `BasicConsole.c` 는 100 낱개 이상인 함수 가운데 가까운 것이 없습니다.
- 기록 `09_validation/reconstruction/m4-sparc-fbconsole-1043-20261221.json`(638367af; 두 번 만들어 같음; M6 으로 옮긴 열한 조각의 목록도 들어 있음). 독립 검증 `scratch/p1043/verify1043.py` 40/40, `verify1042_archived.py` 22/24(예측한 둘).
- **원본의 이상한 점**(그대로 둠): `InitWindow` 안쪽 윗선의 색; `createEventShmem` 은 `vm_map_find` 가 실패하면 잡은 커널 메모리를 돌려주지 않음; 크기 함수는 고정 주소 0xfeffe000 을 읽음.
- 07 은 바꾸지 않았고 받아들인 것은 없습니다. M4 장부는 865 그대로이고, 남은 것은 110 항목·25,428 B(M6 으로 옮긴 41 항목·7,476 B 를 뺀 수)입니다.
- **다음 제안(사용자 결정)**: §1044 = 세 파일(39 함수, 5,296 B)을 07 에 반영. 장부는 이름 있는 여섯이 더해져 871 이 되고 `scsi_control` 71 항목·20,132 B(D311·D319 로 멈춤)만 남습니다. 정할 것: 일곱 함수를 `BasicConsole.c` 에 함께 둘지(권함: 꼴 J — 근거 없는 파일 이름을 하나 덜 만듦) 따로 둘지.

## 1044. M4-SPARC-112 — D382: §1043 p02 의 39 함수(PROM 콘솔·프레임 버퍼 콘솔·이벤트 드라이버 지원)를 SPARC 덮어쓰기 새 파일 `BasicConsole.c`·`FBConsole.c`·`ev.c` 로 07 에 반영(코딩 전 계획, 2026-12-21; 실기는 컴파일만; §1041 꼴)

### 1044.1 사실(python; `scratch/p1044/facts1044.py` → `_facts.out`)
- 새 파일 셋(D382, 꼴 J)

| 파일(`07_kernel/v183.34/sparc/` 아래) | 텍스트 | 함수(이름 있음) | 자료 |
|---|---|---|---|
| `src/bsd/dev/sparc/BasicConsole.c` | [0xf00bdce4, 0xf00bdef0) 524 B | 12(2) | 없음 |
| `src/bsd/dev/sparc/FBConsole.c` | [0xf00bdef0, 0xf00befbc) 4,300 B(갈래표 55 낱말) | 23(1) | [0xf0120550, 0xf0120a48), 내용 1,269 B |
| `src/machdep/sparc/ev.c` | [0xf00befbc, 0xf00bf194) 472 B | 4(3) | [0xf0120a48, 0xf0120ae8) 160 B |

- 세 경로는 07 의 SPARC 덮어쓰기와 바탕 스테이지에서 비어 있습니다(x86 것은 `i386/` 아래에 따로 있음). 파일 이름은 x86 의 이름을 따른 가칭입니다.
- 바탕: `m3p1041-cc`(596 RUN·299 EXPECT, 마지막 `V1041__S4_067__fpu_sim.o`, cmd 25ff4bca), `m3p1041-stage`(951·replaced 73·added 69, 4e0d73dd), 관문 97, `SPARC_C` 109, `stage_sparc.py` 737493d3, 그 시험 9d9b49dc, PROVENANCE 1,406(ddf86d73)·MODIFICATIONS 967(c1c4be38) 줄, README e7a6cabb, `__bss` 가 있는 객체 39, §1041 기록 f386f5f6, §1043 기록 638367af.
- 새 외부 정의 일곱: `_BasicAllocateConsole`·`_FPMsg`, `_FBAllocateConsole`·`_ohlfs12`(자료), `_createEventShmem`·`_defaultEventSources`·`_destroyEventShmem`. 바탕 299 객체의 정의·공통 기호와 겹치지 않고, 바탕에서 이 이름을 찾는 객체도 없습니다(풀리는 이름 0). 원본에서 부르는 곳은 아홉입니다: `_BasicAllocateConsole` 0xf00bc1e4(`_kminit`)·0xf00bd620(`_DoAlert`), `_FBAllocateConsole` 0xf00bc6c4·0xf00bcd00·0xf00bd470·0xf00bd6b8, `_createEventShmem` 0xf00d2ae4, `_destroyEventShmem` 0xf00d2c38, `_defaultEventSources` 0xf00d4308. `_FPMsg` 는 부르는 곳이 없습니다. 이 자리들이 M6 의 ObjC 파일이라는 것은 추정이고 여기서 정하지 않습니다.
- 밖에서 쓰는 이름은 5·15·17 이고, 이 가운데 **열하나는 바탕에 정의가 없습니다**(링크할 때의 일감): `FBConsole` 의 `_sparcfbs` 와 `_sparcfbClearDisplay`·`DrawRect`·`FillRect`·`InvertRect`·`MoveRect`·`RestoreMode`·`RestoreRect`·`SaveRect`(아홉), `ev` 의 `_IOGetKernPort`·`_kernel_pmap`(둘). 원본에서 `_kernel_pmap` 은 공통 기호 자리(0xf013c100)에, 나머지는 텍스트나 자료에 있습니다. `_kernel_map`·`_page_mask`·`_page_shift` 는 바탕에서 공통 기호로만 있습니다.
- `ev.o` 는 공통 기호 `_master_cpu`(8 B) 하나를 가집니다(§1043.5). 바탕의 123 객체가 같은 크기로 이미 가지고 있습니다.
- **원천과 고지**
  - `FBConsole.c`·`ev.c` 는 D030 이 말하는 Darwin 에만 있는 파일의 SPARC 쪽이고 글이 Darwin 0.1 과 거의 같습니다(§1043.6). 고지 없이 "authored" 로 두고 파일 머리·PROVENANCE·MODIFICATIONS 에 "nearly the same as Darwin 0.1 …" 과 큰 차이를 적습니다. 차례와 짜임은 07 의 x86 `FBConsole.c`·`ev.c` 를 따랐으므로(§1043.2) 그것도 적습니다. `ev.c` 의 다른 점은 `shmem_pfn`, 쪽을 넣는 고리 대신 `vm_object_special`, `IOLog` 대신 `printf` 입니다. NeXTMach `nextdev/ev.c` 는 `evmmap` 을 쓰는 옛 이벤트 드라이버로 다른 파일입니다(D030 이 `bsd/dev/ev.c` 를 이름으로 듦).
  - `BasicConsole.c` 는 "authored"(D024)입니다. **1043.6 에서 빠뜨린 것**: "100 낱개 이상인 함수 가운데 가까운 것이 없다" 만 적었으나, 짧은 `get_number`(71 낱개)는 Mach4 `i386/kernel/i386at/kd.c` `kd_atoi`(1701–1716 줄)와 0.647 로 가장 가깝습니다(§1043 기록에는 있음). 하는 일도 같습니다(숫자가 없으면 −1 을 넣고, 쓴 글자 수를 돌려줌). `is_upper`·`is_lower` 도 같은 파일의 `kd_isupper`·`kd_islower`(2155–2169 줄)와 0.706 으로 가장 가깝고 하는 일이 같습니다(`scratch/p1044/kd1044.py`: 참조 6,001 파일을 모두 맞대어 봄). §1043 의 재기는 짧은 함수의 후보를 먼저 거르기 때문에 이 둘을 놓쳤습니다. p02 머리말의 "no reference text has these functions" 는 틀린 말이라 n01 에서 고칩니다.
  - 이 세 함수의 글은 바이트와 컴파일 변형(`v1.py`·`v3.py`, 01:28–01:29)으로 썼고 참조 파일과 견준 것(`sim/scan.json`, 01:31)은 그 뒤입니다. 이름과 글이 달라 고지를 넣지 않고, 같은 일을 하는 함수가 거기 있다는 것을 머리말과 행에 적습니다. 고지를 넣을지는 사용자 판단입니다(D017).
- 일곱 함수(con_null0–con_null2)로 가는 부름·주소 낱말·`sethi` 로 만든 주소는 원본 텍스트와 자료에서 찾지 못했습니다(python 훑기). 어느 파일의 것인지는 바이트로 정해지지 않고, `BasicConsole.c` 에 두는 것은 사용자 선택입니다(D382).
- 새 파일은 x86 쪽 머리 파일 `bsd/dev/i386/ConsoleSupport.h`·`FBConsPriv.h`·`ohlfs12.h` 를 §1043 때 그대로 읽습니다. SPARC 쪽 경로를 새로 만들 근거가 없어 두고, 근거 노트에 적습니다.

### 1044.2 방법
1. **n01 글**(`scratch/p1044/make_n01.py`): `BasicConsole.c` = 제 머리말 + p02 `H.body` 의 첫 `#import` 부터 + `S.body` + `B.body`; `FBConsole.c`·`ev.c` = 제 머리말 + `F.body`·`E.body` 의 첫 `#import` 부터(모두 바이트 그대로). 고치는 데 세 번(n01–n03)까지만 씁니다.
2. **글 탐침(07 을 고치기 전)**: 스테이지 `m4p1044-nNN-stage`(m3p1041-stage + 세 파일), run `m4p1044-sparc-nNN`(p02 run 의 J·F·E 여섯 줄, 나가는 이름과 `BasicConsole` 의 원본 경로만 바꿈: p02 의 유닛 파일 이름은 `BasicConsoleJ.c`). 관문·자료 검사·`judge` 는 `m4_sparc_bcm.py` 의 것을 그대로 쓰되, §1041 도구에 없는 `pointer_fields_ok` 를 함께 봅니다. 탐침 유닛 이름 `BasicConsoleJ` 와 파일 이름 `BasicConsole` 은 표 하나로만 잇습니다(같은 모듈에 5 함수만의 유닛 `BasicConsole` 이 따로 있어 잘못 고르면 다른 것이 통과함). 셋 다 `supported`(OBJECT_MATCH)여야 하고, p02 객체와 디버그 기호 말고는 모두 같아야 합니다(기호의 차례도). 절의 집합은 유닛마다 정확히, 공통 기호는 `ev` 의 `_master_cpu` 8 B 하나뿐, `__bss` 없음.
3. **07 기록**(`scratch/p1044/write1044.py`): 파일 셋(644), PROVENANCE 세 행, MODIFICATIONS 세 행, README 46 번 항목 끝 한두 문장, 새 근거 노트 `06_reconstruction/evidence/sparc-BasicConsole-FBConsole-ev.md`. 앞 노트·앞 파일은 고치지 않습니다.
4. **되돌린 나무**: 새 도구 `pre1044_tree.py`·`pre1044.json` 이 새 파일 셋과 문서의 §1044 행·문장만 뺍니다. 그 안에서 `pre1041_tree.py` 를 그대로 돌립니다.
5. **`stage_sparc.py`**: `--plan 1044`(`SPARC_C` 셋, `PS1044`, `STAGE_1041`, `precheck_1044`). 관문은 먼저 `pre1044_tree.py` 나무로 옮겨 `sparc1041` 을 만들고 그 안에서 앞의 것을 그대로 만듭니다. 시험 `test_precheck_1044`.
6. **전체 재컴파일** `m3p1044-cc`: 바탕 596 줄(접두 `V1044__`) + 탐침 여섯 줄(나가는 이름 S4_068 `BasicConsole.o`, S4_069 `FBConsole.o`, S4_070 `ev.o`), `m3p1044-stage` 에서. 바탕 299 객체와 로그 596 개는 파일째 같아야 합니다.
7. **반영 비교**(새 도구 `m4_sparc_bcadopt.py compare`, 두 번 같음): §1041 의 조건에서 기호 검사만 바뀝니다 — 새 정의는 정확히 위 일곱, 새 공통 기호는 정확히 `ev` 의 `_master_cpu` 8 B(바탕에도 공통 기호로, 같은 크기로, 있고 정의는 없음; `ev.o` 안에 이 기호를 가리키는 재배치 없음), 풀리는 이름 없음, 정의가 없는 밖의 이름은 정확히 위 열하나.
8. **시험·회귀·검증**: 새 도구 시험, stage 시험, 회귀 123 + §1044 만 되돌린 나무에서 `fpadopt compare` = 124, 독립 검증 `scratch/p1044/verify1044.py`, 앞 검증기 `verify1043.py`.

### 1044.3 예측
- 스테이지 954·replaced 73·added 72. 관문 98. RUN 602·EXPECT 302. `SPARC_C` 112. PROVENANCE 1,409·MODIFICATIONS 970 줄. `__bss` 객체 39.
- M4 장부 865 → **871** = OBJECT_MATCH 735(+6) + CBI 136. 이름 없는 static 함수 33 과 자료 `_ohlfs12` 는 세지 않습니다. 남은 M4 71 항목·20,132 B(`scsi_control` 묶음뿐).
- `verify1043.py`: BAD 는 "plan … D381 last" 와 "git …" 둘, 38/40.

### 1044.4 하지 않는 것
링크·부팅·커밋·푸시. 앞 도구·기록·근거 노트 변경(`stage_sparc.py` 와 그 시험에 새 계획을 더하는 것은 예외). 몸의 코드 변경(원본의 이상한 점도 그대로). SPARC 쪽 머리 파일 만들기, `sparcfb` 글, ObjC 파일(M6), `scsi_control`. x86 전체 재빌드. SunOS·Linux·gpl 글을 보는 일(D237·D055).

### 1044.5 codex 교차검토(코딩 전, 2026-12-21, 읽기 전용, 물음 9)와 제 확인
확인 도구: `scratch/p1044/check1044codex.py` → `_check1044codex.out`, `kd1044.py`.

| codex 주장 | 제 확인 | 판정 |
|---|---|---|
| 1. 1044.1·1044.3 의 수가 모두 맞음 | `_facts.out` 과 계획을 만든 스크립트의 python 단언 | ✅ |
| 2. 새 정의 일곱, 겹침·풀림 없음, 정의 없는 이름 열하나, 공통 기호로만 있는 것 셋 | `facts1044.py`(객체 299 를 읽음) | ✅ |
| 3. 머리말의 주소·이상한 점은 맞음; "프레임 버퍼 콘솔이 있기 전에 쓰임" 은 확인되지 않은 추정 | `BasicInit` 세 낱말, `InitWindow` 의 프레임 120 B 에서 −24…−17 만 쓰임, 0xfeffe000 두 곳; 쓰는 때는 확인한 적이 없음 | ✅ 그 구절을 뺌 |
| 4. `ev.c` 의 "except" 는 모자람: `vm_object_special` 과 `printf`; x86 글을 바탕으로 쓴 것을 적을 것 | Darwin `bsd/dev/ev.c` 60–197 줄(`IOLog` 셋), §1043.2 의 6 | ✅ 머리말과 1044.1 을 고침 |
| 4-2. Darwin 의 `DrawRect`·`EraseRect` 는 바로 돌아감 | 1158·1283 줄의 `return -1;` | ✅ |
| 4-3. `kd_isupper`·`kd_islower` 0.706, `kd_atoi` 0.647; §1043 의 재기는 앞의 둘을 놓침 | `kd1044.py` 로 6,001 파일을 다시 잼: 같은 값 | ✅ **§1043 기록의 빈틈**; 1044.1 에 적음 |
| 4-4. `kd_atoi` 가 −1 을 돌려준다는 말은 틀림 | 계획 문장은 "−1, 쓴 글자 수를 돌려줌" 이라 모호함 | ⚖️ 문장을 고침 |
| 5. 공통 기호 예외는 옳음(헤더 61 줄, 원본의 다음 기호까지 8 B, `ev.o` 안의 쓰임 없음); 쓰임 없음을 조건으로 | 세 가지를 확인: 0xf01340c8, 다음 `_nswbuf` 0xf01340d0; 재배치 0 | ✅ 조건으로 넣음 |
| 6. `BasicConsoleJ`/`BasicConsole` 을 섞을 위험, `pointer_fields_ok` 빠짐, `ev` 자료 재배치 둘 | `m4_sparc_bcm.py` 의 `UNITS`·`compare_unit`, `m4_sparc_fpadopt.py` 의 `evaluate` | ✅(포인터 검사는 codex 답 전에 저도 찾음) |
| 7. 앞 관문은 그대로 돎; 앞 토큰·꼬리표를 다시 적지 말 것 | `stage_sparc.py` 388–420 줄; 실행은 시험·관문에서 확인 | ✅ |
| 8. `verify1043.py` 는 지금 38/40 이고 나머지 검사는 바뀌지 않는 파일만 읽음 | 돌려서 봄: BAD 는 그 둘 | ✅ |
| 9. 쓰는 쪽이 M6 이라는 말은 추정 | 원본에서 부르는 곳 아홉을 찾아 적음 | ✅ 고침 |
| 9-2. `judge` 에 실행 조건을 `True` 로 넘기고 나머지를 보지 않음 | `run_ok`·`commands_ok` 는 `global_ok` 로 들어가 거짓이면 `invalid` 가 됨 | ❌ 빈틈 아님 |
| 9-3. 의존 파일 검사가 스테이지 밖으로 나가는 경로를 가르지 않음 | `dep_ok_text`: `normpath` 뒤에 앞머리를 자르므로 `src/../x` 는 걸러지지 않고 다른 경로로 읽힘 | ⚖️ 새 도구에서 `normpath` 가 `src/` 안인지도 봄 |

### 1044.6 결과(2026-12-21) — **받아들임: M4 장부 865 → 871(OBJECT_MATCH 735 + CBI 136)**
- 07: 새 파일 셋 `sparc/src/bsd/dev/sparc/BasicConsole.c`(53973d20, 175 줄), `sparc/src/bsd/dev/sparc/FBConsole.c`(4c43f94f, 796 줄), `sparc/src/machdep/sparc/ev.c`(13ae12a1, 144 줄). 컴파일한 글은 첫 판 n01 하나입니다.
- 글 탐침(07 을 고치기 전, run `m4p1044-sparc-n01`, 기록 `09_validation/reconstruction/m4-sparc-bconn-1044-20261221.json`, ab8d940e)과 반영 run(`m3p1044-cc`, 기록 `09_validation/reconstruction/m4-sparc-bcon-adopt-20261221.json`, b511212e): 두 run 의 새 객체는 파일째 같고, 비교는 각각 두 번 같음.
  - 12·23·4 함수 모두 MATCH, 자료(1,269 B·160 B)와 포인터 낱말도 같음: 셋 다 OBJECT_MATCH.
  - §1043 p02 객체와 디버그 기호 말고 모두 같음(기호의 차례도 같음).
  - 앞의 299 객체와 로그 596 개는 파일째 같음.
- 기호 검사(객체 302): 새 정의 일곱은 한 번씩만 있고 앞 객체가 찾던 것은 없음. 정의가 없는 밖의 이름은 계획한 열하나 그대로(링크할 때의 일감). 새 공통 기호는 `ev.o` 의 `_master_cpu` 8 B 하나이며 가리키는 재배치가 없음.
- 스테이지 954·73·72, 관문 98 모두 참, RUN 602·EXPECT 302, PROVENANCE 1,409·MODIFICATIONS 970 줄, `__bss` 객체 39: 모두 예측대로.
- 되돌린 나무: 새 파일 셋만 빠지고, 커밋된 07 파일은 모두 HEAD(0d855a9fa)와 같음. 그 안의 여섯 나무는 §1041 때의 것과 07 이 파일째 같음. 회귀 124(115 + 뒤의 비교 아홉) 모두 같음(도구 해시는 `stage_sparc.py` 만 다름). 시험 모두 통과(새 도구 14).
- 독립 검증 `scratch/p1044/verify1044.py` 53/53(문서를 쓰기 전 51/53: 문서와 git 검사 둘), 앞 검증기 `verify1043.py` 38/40(예측한 둘만 BAD).
- 남은 M4: **71 항목·20,132 B**, 모두 `scsi_control` 묶음입니다(D319·D311 로 멈춤). 그 밖의 M4 텍스트는 모두 받아들였습니다(ObjC 쪽은 M6).
- **내 잘못과 고침**: (1) §1043 p02 의 머리말에 "이 함수들이 있는 참조 글은 없다" 고 적었으나 `is_upper`·`is_lower`·`get_number` 와 같은 일을 하는 함수가 Mach4 `kd.c` 에 있습니다(1044.1). §1043 의 출처 재기는 짧은 둘을 놓쳤고, `get_number` 는 기록에 있었으나 1043.6 에 적지 않았습니다. n01 의 머리말과 행에 적었습니다. (2) `verify1044.py` 첫 판은 부르는 곳이 없는 `_FPMsg` 를 조회할 때 생긴 빈 항목을 부름으로 세어 거짓 BAD 하나를 냈습니다. 검증기만 고쳤습니다.
- **정해지지 않은 것**: `kd.c` 의 고지를 넣을지(사용자, D017), 일곱 함수의 소속, x86 쪽 머리 파일 경로, 파일·구조체·칸·static 함수 이름(가칭). 링크·부팅은 하지 않았습니다.
- **다음 제안(사용자 결정)**: §1045 = SPARC 의 남은 범위를 다시 세는 읽기 전용 조사(M6 의 ObjC 파일 목록과 크기, 링크 전에 정의가 있어야 하는 이름, 멈춰 둔 `scsi_control`·`kern_prot`·`ip_output`)로 다음 차례를 정함.

## 1045. SPARC-REST-1 — D383: M4 뒤 SPARC 의 남은 일 전체 조사(텍스트 덮음, ObjC 모듈, 링크에 모자란 이름, 자료)(코딩 전 계획, 2026-12-21; 읽기 전용, 07·도구 불변, 실기 없음)

### 1045.1 사실(python 미리 셈; `scratch/p1045/facts1045.py`·`cover1045.py`·`objc1045.py`·`link1045.py` → `_place.json`·`_cover.out`·`_objc.out`·`_link.out`)
- **텍스트 덮음**: run `m3p1044-cc` 의 객체 302 개를 원본 기호로 놓으면(`l1_sparc.placements_from_image`) 300 개가 놓이고 원본 `__text` 993,944 B 가운데 **728,052 B(73.25 %)** 를 겹침 없이 덮습니다. `l1_sparc` 로 DIFF 인 함수는 없습니다. 객체 판정 253 OBJECT_MATCH·49 NOT_MATCH 이고, NOT_MATCH 의 까닭은 모두 "unverified"(`__bss`·`__const` 나 재배치 확인 못 함)뿐이며 "다름" 은 없습니다(받아들인 등급 CBI·L1_RESOLVED 는 앞 기록이 정합니다). 놓이지 않은 둘은 보류한 M5 `kern_prot`(3,920 B)·`ip_output`(5,044 B)입니다.
- **구멍 11 개, 265,892 B**:

| 구멍 | 범위 | B | 무엇 |
|---|---|---|---|
| 0 | [0xf000ed4c, 0xf000fcb4) | 3,944 | 보류 M5 `kern_prot`(D231) |
| 1 | [0xf0033480, 0xf0034850) | 5,072 | 보류 M5 `ip_output` |
| 2 | [0xf008c328, 0xf00936ac) | 29,572 | M6: `driverkit/*.m`(KernLock … KernStringList, autoconfCommon, driverServerXXX), `SCSIDiskKern.m`·`SCSIGenericKern.m` |
| 3 | [0xf00a6e5c, 0xf00a7620) | 1,988 | M6: `machdep/sparc/swapgeneric.m` |
| 4 | [0xf00b374c, 0xf00b805c) | 18,704 | 멈춘 M4 `scsi_control` ESP(D319) |
| 5 | [0xf00b8f08, 0xf00b949c) | 1,428 | 멈춘 M4 `scsi_control` S(D311) |
| 6 | [0xf00bb6fc, 0xf00bdce4) | 9,704 | M6: `km.m`·`kmDevice.m`·`kmGraphics.m` |
| 7 | [0xf00bf194, 0xf00c2e30) | 15,516 | M6: `EventSrcPCKeyboard.m`·`EventSrcPCPointer.m`·`PCPointer.m`·`TYPE5Keyboard.m`·`SUNMouse.m` |
| 8 | [0xf00c2f04, 0xf00c5f30) | 12,332 | M6: `autoconf_sparc.m`·`SPARCKernBus.m`·`SPARCKernDeviceDescription.m`·`IODevice.m`·`IOConfigTable.m` |
| 9 | [0xf00c625c, 0xf00e03f0) | 106,900 | M6: libDriver 37 모듈(IODisk … snd_server) |
| 10 | [0xf00e4e24, 0xf00f3b60) | 60,732 | M6: `sparc/IOSPARC*`·`SPARCFrameBufferDisplay.m` 와 ObjC 런타임 |

  - 보류 9,016 B 는 §931 의 `held_bytes` 와 같고, `scsi_control` 20,132 B 는 §1021 기록과 같습니다. M6 일곱 구멍 236,744 B = §931 M6 219,116 + 모호 10,152 + §1043 에서 옮긴 7,476 이고, §931 의 항목으로 1,604 개(= 1,526 + 37 + 41)입니다.
- **ObjC 모듈 73 개**(`objc_meta_sparc.py`): 메서드가 있는 모듈 56 개의 IMP 범위는 모듈 표 차례와 같은 차례로 놓이고 서로 겹치지 않으며, IMP 1,051 개가 모두 M6 구멍 안에 있습니다. 메서드가 없는 모듈 17 개(`autoconfCommon`·`driverServerXXX`·`SCSIDiskKern`·`SCSIGenericKern`·`swapgeneric`·`km`·`autoconf_sparc`·`volCheck`·`generalFuncsPrivate`·`EventIO`·`audio_kern_server`·`audio_server`·`snd_server`·`maptable`·`objc-class`·`objc-load`·`objc-runtime`)는 이웃 모듈 사이에 있다고만 말할 수 있습니다.
  - 07 의 x86 글: 같은 이름 파일이 있는 모듈 65, 비슷한 이름만 있는 것 3(`autoconf_sparc.m`~`autoconf_i386.m`, `IOSPARCDirectDevice.m`~`IOEISADirectDevice.m`, `IOSPARCDeviceDescription.m`~`IOEISADeviceDescription.m`), 없는 것 5(`TYPE5Keyboard.m`·`SUNMouse.m`·`SPARCKernBus.m`·`SPARCKernDeviceDescription.m`·`SPARCFrameBufferDisplay.m`).
  - 구멍 안에는 모듈 표에 없는 M2 키도 있습니다(예: 구멍 10 의 `objc-runtime/hashtable.m` 39 항목, `_sparcfb*`·`_cg14ConfigDisplay` 같은 C 이름). 어느 파일인지는 이 조사에서 정하지 않습니다.
- **링크에 모자란 이름**: 302 객체가 찾는 이름 2,184 개 가운데, 어느 객체도 정의하지 않고 공통 기호도 아닌 것 217 개:
  - 텍스트 103 개(구멍 2: 4, 3: 4, 5: 2, 6: 15, 7: 4, 9: 53, 10: 21) — 모두 M6 구멍과 멈춘 `scsi_control` 안.
  - **자료 112 개**: 원본 `__data` 57, `__common` 54, `__bss` 1. 이 가운데 x86 의 C 객체(run `s6ln-g1a`)에서 정의를 찾은 것은 `conf.o`(`_bdevsw`·`_cdevsw`·`_nblkdev`·`_nchrdev`), `param.o`, `init_sysent.o`, `vers.o`, `vfs_conf.o`, `ioconf.o`, `tty_conf.o`, `in_proto.o`, `uipc_proto.o`, `ufs_tables.o`, `counters.o`, `i386_init.o`·`pmap.o`(공통 기호) 등입니다. **텍스트가 없는 자료 파일은 지금까지의 텍스트 장부(M5·M4)에 들지 않아 SPARC 에서 한 번도 컴파일하지 않았습니다.** (정확히는 "찾은 기록에서 컴파일한 흔적이 없음": `08_build/runs/*/run.cmd` 가운데 `sparc` 가 든 594 개에서 위 열한 파일 이름을 찾지 못함, python.) `s6ln-g1a` 는 예전 x86 링크 run 이며 이름 대응에만 씁니다. 나머지(`_v_*` 벡터 13, `_level*_spurious` 등 공통 기호, `_sparcfbs`, `_scsi_conf` 등)는 x86 에 정의가 없습니다.
  - 절대 기호 둘(`_DVMA`·`__mh_execute_header`)은 링커나 링크 옵션이 대는 것으로 봅니다(판정은 M7).
- **자료 절**: 객체 302 개의 크기 합(놓인 것)은 `__data` 72,399(72,154), `__TEXT,__const` 2,718(2,714), `__TEXT,__cstring` 277(0), `__bss` 9,202(9,202)이고, 원본은 각각 201,204, 23,124, 12,064, 19,192, `__common` 48,912 입니다. 놓인 것끼리 겹침은 없습니다. 남은 자료의 주인은 이 조사에서 정하지 않습니다(M6·자료 파일·보류).

### 1045.2 방법(조사만; 새 조사 스크립트 `scratch/p1045/survey1045.py`, 프로젝트 도구는 고치지 않음)
1. **기록** `09_validation/reconstruction/sparc-rest-1045-20261221.json`(두 번 만들어 바이트째 같음; 시간·경로에 기대는 값 없음):
   - 객체마다: 이름, 해시, 절 크기, 기호로 정한 자리, `l1_sparc` 객체 판정과 까닭, 텍스트 함수 판정 수.
   - 텍스트 덮음: 놓인 범위(겹침 검사), 구멍(범위·바이트·원본 기호 이름·§931 항목 수·M2 키 셈), 구멍의 갈래(보류 M5 / 멈춘 M4 / M6)는 미리 고정한 규칙: 놓이지 않은 객체 `kern_prot`·`ip_output` 의 기호가 있는 구멍은 보류 M5, §1021 기록의 `scsi_control_group.interval` 안의 구멍은 멈춘 M4, 나머지는 M6. 갈래마다 합이 위 셈과 같은지.
   - ObjC 모듈마다: 차례, 이름(접두를 뗀 것), 클래스·카테고리·메서드 수, IMP 범위, 구멍 번호, 07 의 x86 후보 파일(같은 경로·같은 이름 / 비슷한 이름 / 없음; 비슷한 이름은 위 셋만 손으로 고정한 표). 구멍마다 IMP 범위 사이의 틈과 그 안의 원본 기호·M2 키.
   - 링크에 모자란 이름 217 개: 원본 절·주소·구멍, 찾는 객체 수, x86 C 객체(`s6ln-g1a` 312 개) 가운데 정의하는 것(이름 대응일 뿐 증거 아님).
   - 자료 절 셈(위 표).
   - 입력 해시(원본, run 의 `run.cmd` 와 객체 302, §931·§1021·§1043 기록, `s6ln-g1a` 객체 목록 해시, M2 TSV), 쓴 프로젝트 도구 해시(`l1_sparc.py`·`l1_compare.py`·`macho_obj.py`·`sparc_reloc.py`·`objc_meta_sparc.py`).
2. **독립 검증** `scratch/p1045/verify1045.py`(프로젝트 도구 없이; Mach-O 읽기는 `scratch/p1012/verify1012.py` 의 함수를 ast 로): 객체를 원본 기호로 스스로 놓고, 재배치 자리 밖의 텍스트 바이트가 원본과 같은지 보아 덮음·구멍·합을 다시 셉니다. `__OBJC` 의 모듈·symtab·클래스·카테고리·메서드 목록을 스스로 걸어 IMP 범위와 차례를 다시 셉니다. 기호 표를 스스로 읽어 모자란 이름 217 과 그 절을 다시 셉니다. 기록과 맞댑니다.
3. **차례 제안**(기록과 1045.6 에 적고, 사용자 결정으로 정함). 지금 생각하는 것:
   - (가) **자료 파일**: x86 07 의 `conf.c`·`param.c`·`init_sysent.c`·`vers.c`·`vfs_conf.c`·`ioconf.c`·`tty_conf.c`·`in_proto.c`·`uipc_proto.c`·`ufs_tables.c`·`counters.c` 등을 SPARC 로 컴파일해 원본 `__data` 와 견주는 탐침(M5 꼴, 실기는 컴파일만). SPARC 에만 있는 자료(`_v_*`·`_level*_spurious` 등)는 그다음.
   - (나) **M6 첫 단위**: x86 글이 모두 있는 구멍 2(`driverkit/*.m`, 29,572 B) 또는 ObjC 런타임(구멍 10 의 뒤쪽).
   - (다) 멈춘 것(`kern_prot`·`ip_output`·`scsi_control`)을 다시 엶.

### 1045.3 예측
기록과 검증기의 값이 1045.1 과 같습니다: 놓인 객체 300, 덮음 728,052 B, 구멍 11·265,892 B(보류 9,016 / 멈춘 M4 20,132 / M6 236,744), 모듈 73(메서드 있음 56, IMP 1,051), x86 후보 65·3·5, 모자란 이름 217(텍스트 103, 자료 112, 절대 2). `verify1044.py` 는 "plan 1044.1-1044.6 … D382 last" 와 "git …" 두 줄이 BAD(51/53)일 것입니다.

### 1045.4 하지 않는 것
07·도구·앞 기록 변경, 컴파일·실기·링크, 파일 경계·주인 판정, M6 글 쓰기, 커밋.

### 1045.5 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 7)와 제 확인
내 쪽 잘못: 1045.1 초안에 "메서드가 있는 모듈 57" 로 적었으나 56 입니다(메서드 없는 모듈 17; codex 전에 python 으로 고침). "한 번도 컴파일하지 않았다" 는 찾은 기록 범위를 넘는 말이라 고쳤습니다.

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| `placements_from_image` 는 남는 차이 하나만 있으면 정적 기호 하나로도 자리를 정하고, 원본 기호의 절을 따지지 않으며, 같은 주소의 중복 이름은 하나로 봄 | `l1_compare.py:467-479`(절 검사 없음), `Image.symbol` 은 값 집합이 하나일 때만 돌려줌(같은 파일 `symbol`). 원본에 두 번 나오는 이름은 0(python). 외부 텍스트 기호가 둘 미만인 객체 63 | ✅ 채택: 객체마다 자리의 근거(기호 수·`given by symbol`/추론), 원본 기호가 `__text` 에 있는지, 범위가 `__text` 안인지, 재배치 밖 비트가 모두 같은지를 기록 |
| 구분 규칙은 이 원본에서는 되지만 모호한 경우의 결과가 따로 있어야 함; §1021 봉투 23,920 B 가운데 구멍 20,132·덮인 것 3,788 | python: 0xf00b94bc − 0xf00b374c = 23,920, 23,920 − 20,132 = 3,788 | ✅ 채택: 반열린 구간, 경계를 넘는 구멍·갈래가 섞인 구멍·기호 없는 구멍을 따로 표시; M6 는 "M6 로 남긴 몫"(주인 미정)으로 적음 |
| 카테고리는 선언한 모듈의 symtab 에서 오므로 귀속이 맞음; IMP 최소·최대는 입구일 뿐 끝·사이 바이트·메서드 없는 모듈의 자리를 정하지 않음; 순수 C 는 모듈 항목이 없을 수 있음 | `objc_meta_sparc.py:149-193`(카테고리마다 그 모듈 이름); 클래스·카테고리 키 중복 0, 다른 모듈의 클래스에 붙은 카테고리 9(`kmDevice(KmGraphics)`, `IOEthernet(EthernetDebugger)` 등) | ✅ 채택: 모듈 번호와 정의 주소를 열쇠로 쓰고, "IMP 입구 범위" 로만 적음 |
| `link1045.py:12` 는 SECT·COMMON 밖의 모든 것을 요청으로 셈(ABS·INDR 포함) | 그 줄 확인. 302 객체의 외부 기호 종류는 UNDF·SECT·COMMON 뿐, private extern 0(python) | ⚖️ 결과는 그대로, 고침은 채택: UNDF(값 0)·COMMON·SECT 를 따로 고르고 다른 종류가 있으면 멈춤 |
| 원본 분류는 `n_sect` 로, 주소는 맞대기로; 열린 이름마다 미정의 항목을 가리키는 재배치가 있음 | python: 217 모두 외부 재배치가 가리킴; 원본 기호는 SECT 4,436·ABS 95 | ✅ 채택 |
| 594 run 검색은 codex 가 확인 안 함; "한 번도" 는 과함 | 제가 돌린 검색(594 개, 맞는 것 0) | ⚖️ 문구만 채택(위). 다른 기록(보관 run 등)은 이 조사 밖 |
| 검증기는 기록을 읽기 전에 스스로 셈해야 함; 302·300·728,052·265,892, 모듈 73·56·1,051 을 다시 얻음 | 1045.1 의 제 값과 같음 | ✅ 채택(검증기 차례). codex 의 수는 근거로 쓰지 않음 |
| 다음 단위는 의존 근거로 고르고, x86 이름이 같다는 것만으로는 근거가 아님 | 설계 의견 | ✅ 채택: 1045.2 의 3 을 "제안 후보" 로만 둠 |

방법 보탬(위 채택분): 1045.2 의 1 에 객체 자리 근거·`__text` 안 검사·재배치 밖 비트 검사, 구멍 표시(경계 넘음·섞임·기호 없음), 모듈 열쇠, 기호 종류 검사, 재배치로 가리키는지를 넣습니다.

### 1045.6 결과(2026-12-21)
- 기록 `09_validation/reconstruction/sparc-rest-1045-20261221.json`(b5e39722; `survey1045.py` 를 두 번 돌려 바이트째 같음), 독립 검증 `scratch/p1045/verify1045.py` 14/14(문서를 쓰기 전 12/14: 계획 절과 git 검사 둘), 앞 검증기 `verify1044.py` 51/53(예측한 둘).
- 1045.1 의 수가 모두 그대로 나왔습니다: 놓인 객체 300(원본 기호와의 차이가 하나이고, 재배치 자리 밖의 비트가 모두 같음), 덮음 728,052 B(73.25 %), 구멍 11·265,892 B = 보류 M5 9,016 + 멈춘 M4 20,132 + M6 몫 236,744(§931 항목 1,604). `scsi_control` 구간을 넘는 구멍이나 갈래가 섞인 구멍은 없습니다. ObjC 모듈 73(메서드 있음 56, 메서드 1,051, 다른 모듈의 클래스에 붙은 카테고리 9), x86 후보 65·3·5, 링크에 모자란 이름 217(텍스트 103, 자료 112, 절대 2; 모두 재배치가 가리킴).
- M6 구멍 안을 메서드 입구 범위로 나눈 틈 62 개를 기록에 적었습니다. 큰 틈은 구멍 2 끝 13,372 B(`_dev_server_init` 등, M2 키 `driverServerServer.c`·`SCSIDiskKern.m`·`SCSIGenericKern.m`), 구멍 9 끝 11,220 B(audio 서버), 구멍 10 의 7,108 B(`_sparcfbConfigDisplay`·`_cg14ConfigDisplay` 등, M2 키 없음)입니다. 메서드 없는 모듈과 모듈 항목이 없는 C 파일의 경계는 정하지 않았습니다.
- **자료 이름 112** 를 x86 C 객체의 정의로 묶으면: `param` 6, `counters` 5, `conf` 4, `ufs_tables` 3, `vfs_conf` 3, `in_proto` 2, `tty_conf` 2, `init_sysent` 2, `ioconf` 1, `uipc_proto` 1, `vers` 1(합 30, 기계에 매이지 않는 자료 파일 열하나), `i386_init` 6·`pmap` 1(x86 기계 의존부), x86 에 정의가 없는 것 75(`_v_*` 벡터, `_level*_spurious`, `_sparcfbs` 등; 주인 미정).
- **내 잘못**: 검증기 첫 판에 "보류 둘은 닻 기호가 없어 놓이지 않는다" 고 예측했으나, 실제로는 기호가 주는 차이가 셋·둘로 갈려 놓이지 않습니다(두 객체는 원본과 길이가 다름). 검증기의 예측만 고쳤습니다. 계획 초안의 "메서드 있는 모듈 57" 과 "한 번도 컴파일하지 않음" 도 고쳤습니다(1045.5).
- **다음 제안(사용자 결정)**:
  - (가, 권함) §1046: 기계에 매이지 않는 자료 파일 열하나(`conf`·`param`·`init_sysent`·`vers`·`vfs_conf`·`ioconf`·`tty_conf`·`in_proto`·`uipc_proto`·`ufs_tables`·`counters`)를 x86 07 글 그대로 SPARC 로 컴파일해 원본 `__data` 와 견주는 바이트 탐침(07 불변, 실기는 컴파일만). 먼저 이름마다 원본 자리와 크기, 자료 순서로 짐작되는 이웃을 셉니다. `conf.c`·`ioconf.c` 는 장치 표라 SPARC 꼴이 따로 있을 가능성이 큽니다.
  - (나) M6 첫 단위: 구멍 2 의 `driverkit/*.m`(x86 같은 이름 글이 모두 있음, 29,572 B) 또는 ObjC 런타임(구멍 10 뒤쪽). ObjC 컴파일과 절대 경로 모듈 이름(§790.3 의 6, 실기의 심볼릭 링크는 사용자 작업)이 먼저 필요합니다.
  - (다) 멈춘 것(`kern_prot`·`ip_output`·`scsi_control`)은 새 근거가 생길 때까지 그대로 둠.

## 1046. M5-SPARC-DATA-1 — D384: 기계에 매이지 않는 자료 파일 열하나의 첫 SPARC 컴파일과 원본 자료 견줌(코딩 전 계획, 2026-12-21; 07 불변, 실기는 컴파일만)

### 1046.1 사실(python; `scratch/p1046/facts1046.py` → `_facts.out`, §1045 기록)
- §1045 의 링크에 모자란 자료 이름 112 가운데 30 은 x86 C 객체(`s6ln-g1a`) 열하나가 정의합니다. 이 열하나의 x86 07 글은 바탕 스테이지 `08_build/runs/tools/m3p1044-stage` 에 이미 있습니다(`src/` 아래 같은 경로; 그 스테이지의 다른 파일과 함께 07 에서 옮겨진 것). 컴파일 명령만 없었습니다.
- 원본에서의 자리(이름이 원본 `__data` 에 있음; 크기는 다음 기호까지):

| 파일(07 `src/` 아래) | x86 `__data` | 원본의 외부 이름(주소, 다음 기호까지) |
|---|---|---|
| `bsd/kern/init_sysent.c` | 1,476 | `_sysent` 0xf010a808 1,472, `_nsysent` 0xf010adc8 8 |
| `bsd/kern/tty_conf.c` | 484 | `_linesw` 0xf010b8cc 480, `_nldisp` 0xf010baac 124 |
| `bsd/kern/uipc_proto.c` | 181 | `_unixsw` 0xf010bb28 144, `_unixdomain` 0xf010bbb8 200 |
| `bsd/vfs/vfs_conf.c` | 184 | `_vfssw` 0xf010bfd8 180, `_vfsNVFS` 0xf010c08c 4 |
| `bsd/netinet/in_proto.c` | 377 | `_inetsw` 0xf010c5a0 336, `_inetdomain` 0xf010c6f0 216 |
| `bsd/ufs/ufs_tables.c` | 620 | `_around` 0xf010ee20 … `_fragtbl` 0xf010f068(다섯) |
| `conf/param.c` | 236 | `_bsd_copyright` 0xf010f2b8 … `_fifoinfo` 0xf010f394(열넷) |
| `kern/counters.c` | 20 | `_c_thread_invoke_hits` 0xf010f8a8 … `_c_thread_handoff_misses` 0xf010f8b8(다섯) |
| `bsd/dev/i386/conf.c` | 2,476 | `_bdevsw` 0xf011c7ac 576, `_nblkdev`, `_cdevsw` 0xf011c9f0 1,892, `_nchrdev` |
| `conf/ioconf.c` | 24 | `_pseudo_inits` 0xf012eaec 532 |
| `conf/vers.c` | 110 | `_version_major` 0xf012f180 … `_version` 0xf012f190(`__data` 끝까지 100) |

  - 각 파일의 첫 원본 이름은 x86 L2 번호 차례(386 `init_sysent` … 397 `vers`)와 같은 차례로 놓입니다(`conf` 포함).
  - `conf.c` 의 네 이름 간격은 x86 객체와 원본에서 같습니다(0·576·580·2,472). `ioconf.c` 의 x86 표 24 B 는 원본 `_pseudo_inits` 앞 24 B(32, `_pty_init`, 1, `_venip_config`, 0, 0)와 같고, 원본의 532 B 간격 안 나머지의 주인은 모릅니다. `vers.c` 는 판 글이 다릅니다(원본 `RELEASE_SPARC`, 1997-04-27; 07 은 x86 판). 이 셋도 x86 글 그대로 컴파일해 결과를 기록합니다.
  - x86 에서 공통 기호인 이름 몇은 원본에서 `__data` 에 있습니다(`_nbuf`·`_bufpages`·`_tthiwat`·`_tthog`·`_ttlowat`·`_nmbclusters`). 원본에 초깃값이 있는 자리라는 뜻일 뿐, 어느 파일이 정의하는지는 정하지 않습니다.
- 컴파일 명령: x86 `m3p809-g1x.cmd` 의 각 파일 줄을 `m4_sparc_mdc.sparc_x_line` 으로 바꾼 SPARC 줄(`-g -O2 -fno-omit-frame-pointer`, M5 객체와 같은 꼴)과 `m3_sparc_wide.dep_line` 의 `-M` 줄.

### 1046.2 방법
1. 새 도구 `10_tools/reconstruction/m5_sparc_dfp.py`(이름은 비어 있음을 확인) 와 시험:
   - `cmd`: 열하나의 `-M`·컴파일 줄 22 와 `EXPECT` 11(나가는 이름 `D1046d01__<파일>.o`)을 `08_build/runs/tools/m5p1046-sparc-d01.cmd` 에(이미 있으면 멈춤). x86 명령 파일의 해시를 고정.
   - `compare RECORD`: 객체마다 `l1_sparc` 로 원본 기호 자리에 놓고 견줌. 판정 `supported` 는 다음을 모두 만족할 때만: 상태 0·오류 출력 없음; 텍스트·`__const` 없음; 자료가 기호로 한 자리에 놓이고 그 범위가 원본 `__DATA,__data` 안; `l1_sparc` OBJECT_MATCH; 객체 자료 범위 안의 원본 외부 기호가 정확히 객체가 정의하는 외부 이름; 밖의 이름(미정의)과 공통 기호 이름이 모두 원본에 한 번씩 있음. 범위 끝부터 다음 원본 기호까지가 0 인지는 진단으로만 적습니다(원본에서 `_nldisp` 바로 뒤에 다른 파일의 문자열 `mbinit` 이 있음). 못 미치면 까닭을 적고 `not supported`. 같은 run 을 두 번 견주어 같아야 합니다.
   - 진단(판정 아님): 자료 바이트가 다른 자리 수, 처음 다른 자리, 객체·원본 자료 크기, 범위 끝 뒤의 바이트, 공통 기호와 원본에서의 자리·간격(공통 기호의 크기·정렬·주인은 검증하지 않음).
2. 실기 run `m5p1046-sparc-d01`, 스테이지는 `m3p1044-stage` 그대로(`ST=` 로 줌). 도구 지문을 run 앞뒤로 재고 plan 1018 지문과 같아야 합니다(`scratch/p1046/run1046.sh`, §1044 의 것에서 경로만 바꿈).
3. 기록 `09_validation/reconstruction/m5-sparc-datafiles-1046-20261221.json`. 독립 검증 `scratch/p1046/verify1046.py`(프로젝트 도구 없이 객체를 원본 기호로 놓고, 재배치 자리 밖 자료 바이트를 견주며, 같은 객체 안을 가리키는 재배치와 외부 이름 재배치의 값도 스스로 셈하고, 범위 안 원본 기호를 셈), 앞 검증기 `verify1045.py`.
4. 고쳐 보는 일은 이 절에서 하지 않습니다(첫 컴파일 그대로의 결과만). 맞는 파일의 반영과 맞지 않는 파일의 진단은 다음 절에서 사용자 결정으로.

### 1046.3 예측(실행 전)
- 22 명령 상태 0. `vers` 는 `not supported`(판 글이 다름). 나머지 열은 미리 말할 근거가 약합니다(예측하지 않음). 참고: 표 크기가 같은 것은 `init_sysent`(1,472)·`vfs_conf`(180)·`conf`(이름 간격 같음)이고, `in_proto` 는 x86 377 B 에 원본 두 이름의 간격 합 552 B 입니다(간격에는 문자열이 들어 있을 수 있음).
- `verify1045.py`: "plan 1045 … D383 last" 와 "git …" 두 줄 BAD(12/14).

### 1046.4 하지 않는 것
07·앞 도구·앞 기록 변경, 링크, 글 고치기, SPARC 꼴 `conf.c`·`ioconf.c`·`vers.c` 쓰기, x86 에 정의가 없는 자료 이름 75(다음 조사), 커밋.

### 1046.5 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 6)와 제 확인
내 쪽 잘못: `conf`·`ioconf` 를 "크기부터 SPARC 꼴이 따로 있다" 고 예측했으나 근거가 없었습니다(아래). `_version` 의 크기 104 는 `__bss` 의 다음 기호까지 잰 값이었습니다(`facts1046.py` 가 절을 섞어 잼). "x86 공통 기호가 원본 `__data` 에 있으면 다른 파일이 정의한다" 도 지나친 말이었습니다.

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 스테이지의 열한 파일은 07 과 같고 직접 읽는 머리 파일이 모두 스테이지에 있음 | python: 열하나 모두 해시가 같고, `#include`·`#import` 가 모두 찾아짐(사이 단계의 머리는 `-M` 출력으로 봄) | ✅ 채택(사실) |
| `sparc_x_line` 은 `i386`→`sparc`, `-O3`→`-O2` 만 바꾸고 파일별 옵션을 잃지 않음 | 제가 열하나에 돌린 결과, 뒤쪽이 `-g -O2 -fno-omit-frame-pointer` 로 M5 줄(`mach_factor.c`)과 같음 | ✅ 채택 |
| 범위 끝부터 다음 기호까지 0 은 판정으로 쓸 수 없음: `_nldisp` 뒤에 `mbinit\0`, `_nchrdev` 뒤에 `zs\0` | python: 0xf010bab0 에 `mbinit\0\0mget`, 0xf011d158 에 `zs\0…zs` | ✅ 채택: 진단으로 내림, 범위가 `__data` 안인지는 판정에 넣음 |
| `l1_sparc` 는 재배치 밖 비트와 VANILLA 값, 같은 절 안 포인터를 봄; 공통 기호는 주소로만 풀려 크기·정렬·주인은 미검증 | `l1_sparc.py:107-146`(평가), `l1_compare.py:49-84`(기호 찾기)을 앞 절들에서 써 온 그대로 | ⚖️ 채택: 공통 기호의 크기·정렬·주인을 "검증하지 않음" 으로 기록 |
| 검증기가 재배치 값도 보아야 판정 전체를 검증함 | 설계 의견 | ✅ 채택(1046.2 의 3) |
| 도메인 이름 문자열은 원본에서 각 도메인 기호 32 B 뒤에 있음(`unix` 0xf010bbd8, `internet` 0xf010c710) | python: 두 자리의 바이트와 `dom_name` 포인터 값이 그 주소 | ✅ 사실(기록만) |
| `conf` 네 이름 간격이 x86 과 같고, `ioconf` 앞 24 B 가 x86 표와 같아 둘의 "안 맞음" 예측은 근거가 없음 | python: 간격 0·576·580·2,472 둘 다; 원본 (32, 0xf001b1c0=`_pty_init`, 1, 0xf002a900=`_venip_config`, 0, 0) | ✅ 채택: 예측을 거둠 |
| `_version` 은 `__data` 끝까지 100 B | python: `__data` 끝 0xf012f1f4 − 0xf012f190 = 100 | ✅ 채택 |
| x86 공통 기호 63 항목·32 이름; 원본 `__data` 에 있다는 것이 다른 파일의 정의를 증명하지 않음 | 수는 기록에서 다시 셀 것(⏭️, 판정에 쓰지 않음); 문장은 고침 | ⚖️ 문장만 채택 |
| 각 파일의 첫 원본 이름이 x86 L2 차례와 같음(`conf` 포함) | `_facts.out` 주소: a808 < b8cc < bb28 < bfd8 < c5a0 < ee20 < f2b8 < f8a8 < c7ac(0xf011…) < eaec(0xf012…) < f180 | ✅ 채택 |

### 1046.6 결과(2026-12-21)
- 실행 `m5p1046-sparc-d01`: 명령 22 개 모두 상태 0, 오류 출력 없음; 도구 지문은 실행 앞뒤가 같고 §1018 과 같음. 기록 `09_validation/reconstruction/m5-sparc-datafiles-1046-20261221.json`(a27614ca; `compare` 를 두 번 돌려 바이트째 같음). 독립 검증 `scratch/p1046/verify1046.py` 13/13(문서를 쓰기 전 11/13: 계획 절과 git 검사 둘), 앞 검증기 `verify1045.py` 12/14(예측한 둘). 도구 시험 `test_m5_sparc_dfp.py` 7 개 통과.
- **supported 7**: `tty_conf`·`uipc_proto`·`in_proto`·`ufs_tables`·`param`·`counters`·`ioconf`(객체 `__data` 합 1,942 B). x86 07 글 그대로 SPARC 원본 `__data` 와 같습니다(재배치 밖 바이트, 재배치 값, 범위 안 외부 이름).
- **not supported 4**(차이는 모두 SPARC 판의 내용 차이):
  - `init_sysent`: 0 번 항목만 다릅니다. 원본은 `{1, 0, _indir}`, 07 은 `{0, 0, _nosys}`(+1 의 `sy_narg` 바이트와 +4 의 재배치). 나머지 1,472 B 는 같습니다.
  - `conf`: +88 의 낱말(객체 0, 원본 `_nodev`), +1216..+1236 의 재배치 여섯, +2252..+2280 의 재배치 여덟(원본은 `_zsopen`·`_zsclose`·`_zsread`·`_zswrite`·`_zsioctl`·`_nulldev`·`_nulldev`·`_zsselect`). 이름 넷의 간격은 같습니다.
  - `vers`: 판 글이 다릅니다(원본 `RELEASE_SPARC`, 1997-04-27). 객체 117 B 는 원본 `__data` 끝(100 B 남음)을 넘습니다.
  - `vfs_conf`: 기호가 주는 자리가 둘로 갈리고, `_swapfs_vfsops` 가 원본에 없습니다(SPARC 의 `vfssw` 는 다른 꼴).
- 진단(판정 아님): 범위 뒤 바이트는 `init_sysent`·`ufs_tables`·`param` 에서 0 이고, 나머지는 다른 단위의 문자열로 시작합니다(`mbinit`·`icmp_error`·`exception` 등). 공통 기호는 모두 원본에 한 번씩 있고(크기·정렬·주인은 검증하지 않음), `_nbuf`·`_bufpages`·`_tthiwat`·`_tthog`·`_ttlowat`·`_nmbclusters` 는 원본 `__data` 에 있습니다.
- 예측과 견줌: `vers` 는 예측대로 not supported. 나머지는 예측하지 않았습니다.
- **내 잘못**: 도구 첫 판은 바이트 차이 진단을 `l1_sparc` 의 함수 목록에서 모았는데, 자료만 있는 객체에서는 그 목록이 비어 `init_sysent`·`conf` 의 바이트 차이를 0 으로 적었습니다. 검증기의 두 예측이 그 값을 따랐다가 BAD 가 났습니다. 도구를 절 항목에서 읽도록 고치고 기록을 다시 만들었으며(판정은 그대로), 검증기 예측은 원본 사실로 고쳤습니다(첫 판 `verify1046.py.first`).
- **다음 제안(사용자 결정)**:
  - (가, 권함) §1047: supported 일곱을 SPARC 빌드 목록에 넣는 반영(07 글은 바꾸지 않음; 장부와 링크 이름 수가 줄어듦).
  - (나) not supported 넷의 SPARC 꼴을 바이트로 시험(`init_sysent` 0 번 항목, `vfs_conf` 표, `vers` 판 글, `conf` 장치 표). 원본 바이트로만 정하고 SunOS 글은 쓰지 않습니다(D237).

## 1047. M5-SPARC-DATA-2 — D385: §1046 에서 supported 인 자료 파일 일곱을 SPARC 빌드에 반영(코딩 전 계획, 2026-12-21; 07·스테이지 불변, 실기는 컴파일만)

### 1047.1 사실(python; `scratch/p1047/facts1047.py` → `_facts.out`)
- 일곱 파일(`bsd/kern/tty_conf.c`·`bsd/kern/uipc_proto.c`·`bsd/netinet/in_proto.c`·`bsd/ufs/ufs_tables.c`·`conf/param.c`·`kern/counters.c`·`conf/ioconf.c`)은 07 본 트리의 x86 글 그대로이고, 스테이지 `m3p1044-stage` 에 이미 있습니다(§1046.5). 그래서 07 도 스테이지도 바꾸지 않습니다.
- 지금의 SPARC 실행 `m3p1044-cc`: EXPECT 302, RUN 602(`-M` 300 + 컴파일 302; `-M` 이 없는 둘은 `kern/kalloc.c`·`kern/ns_timer.c` 의 컴파일), 상태 602 줄 모두 0. 그 302 객체 안에서 두 번 정의된 외부 이름은 없습니다.
- 일곱 객체(§1046 실행 `m5p1046-sparc-d01`)는 `__data` 만 있습니다(484·181·377·620·236·20·24 B). 정의하는 외부 이름 31 개는 302 객체의 정의와 겹치지 않고, 일곱 사이에서도 겹치지 않습니다.
- 공통 기호의 엇갈림(링크에서 정의 쪽으로 풀림): 일곱의 공통 기호 가운데 `_bufpages`·`_nbuf`·`_tthiwat`·`_tthog`·`_ttlowat` 은 302 객체가 정의하고, 302 객체의 공통 기호 가운데 `_fifoinfo`·`_ncallout`·`_ncsize`·`_ndquot`·`_nmbclusters` 는 일곱이 정의합니다.
- "객체가 부르지만 어느 객체도 정의하지 않는 이름": 공통 기호도 정의로 치면 217 → 197(20 줄어듦, §1045 의 217 과 같은 셈), 공통 기호를 정의로 치지 않으면 370 → 351(19 줄어듦). 둘 다 새로 생기는 이름은 없습니다. 일곱이 새로 주는 공통 기호는 `_callout`·`_cfree`·`_domains`·`_file` 입니다. 두 무리에 함께 있는 공통 기호 27 개는 크기가 같습니다.
- `-M` 출력은 소스 이름에서 만든 대상(`tty_conf.o:`)을 쓰므로, 출력 이름을 바꾸어도 기록은 같아야 합니다.

### 1047.2 방법
1. 새 도구 `10_tools/reconstruction/m5_sparc_dfadopt.py`(+ `test_m5_sparc_dfadopt.py`; 이름이 비어 있음을 확인함):
   - `cmd`: 실행 `m3p1047-cc` = `m3p1044-cc` 의 줄(출력 접두 `V1044__` → `V1047__` 만) + §1046 의 일곱 단위 줄(출력 `D1046d01__<u>.o` → `V1047__L2_3NN__<u>.o`, NN 은 x86 L2 번호 387·388·390·391·392·393·396; x86 L2 차례). EXPECT 309, RUN 616. 스테이지는 `m3p1044-stage`(매니페스트 해시 고정, 바뀌지 않았음을 확인).
   - `compare RECORD`: 받아들이는 조건(모두): 실행 616 줄 상태 0, 오류 출력은 `m3p1044-cc`·§1046 과 같음; 도구 지문이 실행 앞뒤와 §1018 과 같음; 앞 302 객체와 그 기록이 `m3p1044-cc` 와 파일째 같음; 일곱 객체와 기록이 §1046 의 객체·기록과 파일째 같음; 일곱이 `m5_sparc_dfp.judge` 로 다시 supported; §1046 기록(a27614ca)의 판정이 그 일곱에 supported; 309 객체에서 두 번 정의된 외부 이름 없음; 부르지만 정의 없는 이름 217 → 197 과 370 → 351(빠지는 20·19 개 이름을 고정), 새 이름 없음; 두 무리에 같이 있는 공통 기호의 크기가 같음(링크 뒤의 자리·정렬은 검증하지 않음); `__bss` 있는 객체 39 개가 그대로이고 일곱에는 없음; 스테이지의 경로·해시가 고정 매니페스트와 같고 실행 뿌리의 `src` 가 그 목록과 같음; RUN·EXPECT 목록이 차례까지 정해진 것과 같음(앞 302 의 차례 그대로, 일곱은 L2 차례로 뒤에); 표준 출력·오류 출력을 명령마다 견줌(앞 302 에는 오류 출력이 있는 명령 58 개); 07 이 바뀌지 않음.
   - 장부: M4 장부 871(OM 735 + CBI 136)은 그대로. 새 무리 "M5 자료 파일" = 열하나 가운데 OBJECT_MATCH 7, 남음 4(`init_sysent`·`vfs_conf`·`conf`·`vers`). 221 셈(남음 2)과 이미 다 받아들인 잔여 다섯 단위 무리는 그대로.
   - §1046 기록은 SHA-256 전체를 고정합니다.
2. 실기 실행 `m3p1047-cc`(스크립트 `scratch/p1047/run1047.sh`, `ST=08_build/runs/tools/m3p1044-stage`), 결과 기록 `09_validation/reconstruction/m5-sparc-datafiles-adopt-20261221.json`(compare 두 번, 바이트째 같아야 함).
3. 독립 검증 `scratch/p1047/verify1047.py`(프로젝트 도구 없이 객체 파일·이름을 스스로 셈) + 앞 검증기 `verify1046.py`(예측한 BAD: D384 마지막, git → 11/13).
4. 회귀: 07·스테이지·기존 도구가 바뀌지 않으므로 앞 절 기록은 영향을 받지 않습니다. 다만 앞 기록은 앞 기록·게이트·실행 산출·문서 줄도 읽으므로, 확인으로 §1044 반영 비교(`m4_sparc_bcadopt.py compare`)를 지금 트리에서 다시 돌려 저장된 기록 전체와 같은지 보고(도구 해시도 같아야 함), 도구 시험(`scratch/p1044/tests.sh` 의 묶음 + 새 시험 둘)을 돌립니다.

### 1047.3 예측(실행 전)
- 616 줄 상태 0, 302 객체와 일곱 객체가 모두 파일째 같고, 받아들여짐(accepted). 부르지만 정의 없는 이름 197(공통 기호 제외 셈은 351). 받아들임은 컴파일까지의 반영이며, 링크 뒤의 이름 풀림·배치·공통 기호 자리·부팅은 검증하지 않습니다.

### 1047.4 하지 않는 것
- 07·스테이지·PROVENANCE·MODIFICATIONS·README 는 바꾸지 않습니다(일곱은 이미 07 본 트리의 x86 파일이고, SPARC 빌드는 sparc → common → 07 순으로 고름). not supported 넷의 SPARC 꼴은 다루지 않습니다. 링크·부팅은 하지 않습니다.

### 1047.5 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 6)와 제 확인
내 쪽 잘못: `-M` 이 없는 두 명령을 어셈블리라고 적었으나 `kalloc.c`·`ns_timer.c` 의 C 컴파일이었습니다. 이름 셈을 공통 기호를 뺀 것(370)만 적어 §1045 의 217 과 다른 셈이라고 했으나, 공통 기호를 정의로 치면 같은 217 입니다.

| codex 주장 | 내 확인(`scratch/p1047/check1047codex.py` → `_check1047codex.out`) | 판정 |
|---|---|---|
| 302/602, 두 번 정의 없음, 31 이름, 공통 기호 엇갈림이 맞음 | `facts1047.py` 출력과 같은 값 | ✅ 사실 |
| `-M` 없는 둘은 `kalloc.c`·`ns_timer.c` | python: `compile without -M: ['src/src/kern/kalloc.c', 'src/src/kern/ns_timer.c']` | ✅ 채택(문장 고침) |
| 공통 기호를 정의로 치면 217 → 197, 20 줄고 새 것 없음; 일곱이 `_cfree`·`_domains` 를 공통 기호로 줌 | python: 217 → 197, 빠지는 20 이름, 새 0; 일곱이 새로 주는 공통 기호는 `_callout`·`_cfree`·`_domains`·`_file`(넷; 부르던 이름은 `_cfree`·`_domains`) | ⚖️ 수는 채택, 공통 기호는 넷으로 적음 |
| 일곱 객체에는 소스 상대 경로가 STABS 에 있고 옛 출력 이름은 없음; `-M` 대상은 소스 이름 | python: 일곱 모두 `D1046d01` 없음, `src/src/` 있음; §1046 `_log/02.out` 첫 줄 `tty_conf.o:` | ✅ 사실(파일째 같음은 판정 조건으로 둠) |
| 스테이지 경로·해시, 실행 뿌리 `src`, RUN·EXPECT 차례, 명령마다 출력 견줌을 판정에 넣을 것; 앞 302 에 오류 출력이 있음 | python: 오류 출력이 있는 명령 58 개 | ✅ 채택 |
| 함께 있는 공통 기호 27 개의 크기가 같음; `__bss` 객체 39 | python: 27, 다른 것 없음; 39 | ✅ 채택(기록, 링크 뒤 자리는 미검증) |
| 회귀 주장은 앞 기록의 모든 입력으로 좁혀야 함; §1044 다시 돌림은 기록 전체로 견줄 것 | `m4_sparc_bcadopt.py` 의 `cmd_compare` 가 기록·게이트·문서 줄을 읽음(이 세션에서 읽은 본문) | ✅ 채택 |
| 장부를 따로 무리로 적고, "잔여 5" 는 이미 다 받아들인 무리임을 밝힐 것; §1046 기록 해시 전체를 고정 | 계획 1186 행: "M5 221 단위 집계는 … 남은 2(`kern_prot`·`ip_output`)이고, M5 잔여 다섯 단위(§919)는 모두 받아들였습니다"; §1046 기록 해시 `a27614ca…` | ✅ 채택 |
| 받아들임은 컴파일까지로 한정 | 설계 의견 | ✅ 채택(1047.3) |

### 1047.6 결과(2026-12-21)
- 실행 `m3p1047-cc`(스테이지 `m3p1044-stage`): 명령 616 개 모두 상태 0, 도구 지문은 실행 앞뒤가 같고 §1018 과 같음. 기록 `09_validation/reconstruction/m5-sparc-datafiles-adopt-20261221.json`(634a7729; `compare` 를 두 번 돌려 바이트째 같음), **accepted**.
- 앞 302 객체와 602 명령의 기록은 `m3p1044-cc` 와 파일째 같고, 일곱 객체와 그 기록은 §1046 과 파일째 같으며 다시 supported 입니다. 309 객체에서 두 번 정의된 이름은 없고, `__bss` 가 있는 객체는 39 개 그대로입니다.
- 부르지만 정의가 없는 이름: 217 → 197(공통 기호를 정의로 침; §1045 의 217 과 같은 셈), 370 → 351(치지 않음). 새로 생긴 이름은 없습니다.
- 장부: M4 장부 871(OM 735 + CBI 136)은 그대로입니다. 새 무리 "M5 자료 파일"은 열하나 가운데 OBJECT_MATCH 7, 남음 4(`conf`·`init_sysent`·`vers`·`vfs_conf`)입니다. 07·스테이지는 바뀌지 않았습니다.
- 검증: 독립 검증 `scratch/p1047/verify1047.py` 16/16(문서를 쓰기 전 14/16: 계획 절과 git 검사 둘), 앞 검증기 `verify1046.py` 11/13(예측한 둘: D384 마지막, git). 회귀: §1044 반영 비교를 지금 트리에서 다시 돌린 기록이 저장된 기록과 도구 칸까지 같음. 도구 시험 12 묶음(지금 트리의 `stage_sparc` 1044 검사, M4 도구 10, 새 도구 2) 모두 통과.
- **내 잘못**: 검증기 첫 판에 변수 이름을 겹쳐 쓴 것과 `struct` 를 가져오지 않은 것, 두 번 실행 오류가 났습니다. 검증기만 고쳤고 판정 조건은 바꾸지 않았습니다.
- **다음 제안(사용자 결정)**:
  - (가, 권함) §1048: not supported 넷의 SPARC 꼴을 원본 바이트로 시험(`vers` 판 글, `init_sysent` 0 번 항목, `vfs_conf` 표, `conf` 장치 표; 작은 것부터). SPARC 덮어쓰기 파일이 되며, SunOS 글은 쓰지 않습니다(D237).
  - (나) M6 첫 단위(ObjC).

## 1048. M5-SPARC-DATA-3 — D386: 남은 자료 파일 넷의 SPARC 꼴 바이트 시험(코딩 전 계획, 2026-12-21; 07 불변, 실기는 컴파일만)

### 1048.1 사실(python; `scratch/p1048/dump1048.py` → `_dump.out`, `conf1048.py` → `_conf.out`; §1046 객체와 원본)
- `vers`: 원본 `__data` [0xf012f180, 0xf012f1f4) 116 B = `_version_major` 4, `_version_minor` 2, `_version_variant` "" (+8), 0 채움, `_version` (+16) 100 B 글 `NeXT Mach 4.2: Sun Apr 27 14:33:09 PDT 1997; root(rcbuilder):Objects/mk-183.34.obj~4/RELEASE_SPARC\n`(원본에 한 번). 07 x86 글은 101 B.
- `init_sysent`: 원본 0 번 항목 = `{1, 0, _indir}`(07: `syss(nosys,0)` = `{0, 0, _nosys}`). 나머지 1,468 B(1 번부터 183 번 항목과 `_nsysent`)는 같음(§1046). `_indir` 는 이미 반영한 SPARC `machdep/sparc/trap.c` 의 `indir()` 입니다.
- `vfs_conf`: 원본 `_vfssw` 20 항목 가운데 6 번이 `{0, 0}`(07: `"swapfs", &swapfs_vfsops`). 문자열은 +160 `spec`, +168 `nfs`, +176 `4.3`, `_vfsNVFS`(+180) = `&vfssw[20]`. 원본에 `_swapfs_vfsops` 가 없습니다.
- `conf`(07 `bsd/dev/i386/conf.c`, 프로젝트 작성 D024): 다른 자리는 셋뿐입니다(§1046 진단, 바이트 4 + 재배치 14).
  - 블록 3 번: 원본 `{nodev, nodev, nodev, nodev, nodev, 0}`(07: `NO_BDEVICE`, 다섯째 칸이 0).
  - 문자 14 번: 원본 `{sdopen, sdclose, sdread, sdwrite, sdioctl, nulldev, seltrue, 0, 0, 0, 0}` — 07 의 `nodev`(여섯째) 하나가 없는 꼴로 뒤가 당겨짐.
  - 문자 38 번: 원본 `{zsopen, zsclose, zsread, zswrite, zsioctl, nulldev, nulldev, zsselect, nodev, nodev, nodev}`(07: `NO_CDEVICE`). `zs*` 는 반영한 SPARC `zs` 파일들의 함수입니다.
- 같은 이름 참고: NeXTMach `mk-108.1/bsd/init_sysent.c`·Darwin `bsd/kern/init_sysent.c` 모두 0 번이 `syss(nosys,0)`; NeXTMach `bsd/vfs_conf.c` 는 6 번이 비어 있음(07 의 swapfs 는 plan 397 x86 판). m68k 덮어쓰기 `v183.34/m68k/src/bsd/kern/init_sysent.c`(계획 774)는 `#if !m68k /* plan 774 (m68k) */ … #else … #endif` 꼴입니다.

### 1048.2 글(p01; `scratch/p1048/iter/p01/src/…`, 07 은 바꾸지 않음)
1. `conf/vers.c`(SPARC 덮어쓰기 자리 `v183.34/sparc/src/conf/vers.c`): 07 글의 꼴 그대로, 머리 주석의 범위를 SPARC 로, 판 글을 원본 글로.
2. `bsd/kern/init_sysent.c`(덮어쓰기 자리 `v183.34/sparc/src/bsd/kern/init_sysent.c`): 07 글 + m68k 꼴의 표시 줄(`plan 1048 (SPARC)`): `int indir();` 선언을 `#if sparc` 안에(파일의 다른 선언과 같은 `int` 꼴; `trap.c` 의 정의는 `void indir()` 이며 이 어긋남은 기록함), 0 번 항목을 `#if !sparc … #else syss(indir,1), … #endif`.
3. `bsd/vfs/vfs_conf.c`(덮어쓰기 자리 `v183.34/sparc/src/bsd/vfs/vfs_conf.c`): 07 글 + 같은 꼴의 표시: `swapfs_vfsops` 선언과 6 번 항목을 `#if !sparc` 안에 두고, `#else` 에 `(char *)0, (struct vfsops *)0,`.
4. `bsd/dev/sparc/conf.c`(새 SPARC 파일, D024 프로젝트 작성): 07 x86 `conf.c` 글에서 머리 주석을 SPARC 범위 [0xf011c7ac, 0xf011d158) 로, 블록 3 번·문자 14 번·문자 38 번을 원본대로, `zs` 함수 선언을 더함.
- 바이트로 정할 수 없는 것(표시 꼴, 선언을 지우느냐 남기느냐, 파일 자리·이름)은 위처럼 m68k·SPARC 앞 절의 꼴을 따르고, 결과에 "바이트로 정하지 않음"으로 적습니다.

### 1048.3 방법
1. 새 도구 `10_tools/reconstruction/m5_sparc_dfsp.py`(+ `test_m5_sparc_dfsp.py`; 이름이 비어 있음을 확인함):
   - `stage`: 시험 스테이지 `08_build/runs/tools/m5p1048-p01-stage` = `m3p1044-stage` 복사 + 글 넷(셋은 같은 자리를 바꾸고, `conf.c` 는 더함; 매니페스트에 바꾼·더한 것을 적음).
   - `cmd`: x86 G1X 줄(`m4_sparc_mdc.sparc_x_line`, `m3_sparc_wide.dep_line`)로 단위마다 `-M` 과 컴파일 둘, 모두 8 줄; `conf` 는 소스 이름만 `src/src/bsd/dev/sparc/conf.c` 로 바꿈. 출력 `P1048p01__<u>.o`, 실행 `m5p1048-sparc-p01`.
   - `compare RECORD`: 단위마다 `m5_sparc_dfp.judge`(§1046 과 같은 판정: 상태 0·오류 없음, `__data` 만, 기호로 놓이고 원본 `__data` 안, l1 OBJECT_MATCH, 범위 안 외부 이름이 정확히 자기 것, 미정의·공통 이름이 원본에 한 번씩) + 객체 `__data` 크기가 원본 범위와 같음(`vers` 116, `init_sysent` 1,476, `vfs_conf` 184, `conf` 2,476) + 글이 07 과 다른 줄 목록(표시 줄만인지) + 새 미정의 이름(`_indir`·`_zs*`)이 원본에 있음. 기호가 주는 자리가 하나라는 판정이 곧 정의 이름마다 원본과 같은 오프셋이라는 뜻입니다.
2. 실기 실행(`scratch/p1048/run1048.sh`, `ST=08_build/runs/tools/m5p1048-p01-stage`), 기록 `09_validation/reconstruction/m5-sparc-datafiles-forms-1048-20261221.json`(컴파일은 한 번, `compare` 를 두 번 돌려 바이트째 같아야 함).
3. 독립 검증 `scratch/p1048/verify1048.py` + 앞 검증기 `verify1047.py`(예측한 BAD: D385 마지막, git → 14/16).

### 1048.4 예측(실행 전)
- 8 명령 상태 0, 넷 모두 supported(§1046 에서 다른 자리가 위의 것뿐이었음). 틀릴 수 있는 곳: `vfs_conf` 의 문자열 차례, `conf` 14 번 항목의 꼴.

### 1048.5 하지 않는 것
- 07 에 넣지 않습니다(반영은 다음 절, 사용자 결정). SunOS 글은 보지도 쓰지도 않습니다(D237). 링크·부팅은 하지 않습니다.

### 1048.6 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 7)와 제 확인
내 쪽 잘못: `init_sysent` 의 같은 부분을 1,472 B 라고 적었으나, 0 번 항목(8 B)을 뺀 1,468 B 입니다(1,472 B 는 표 전체).

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 넷의 사실(`vers` 116 B·글 100 B, `sysent[0]`, `vfssw[6]`·문자열 자리·`_vfsNVFS`, `conf` 세 항목)이 맞고, `conf` 에는 다른 차이가 없음 | `_dump.out`·`_conf.out`(이 세션에서 만든 출력)과 §1046 진단(`conf` 바이트 4·재배치 14, `init_sysent` 1·1) | ✅ 사실 |
| `init_sysent` 의 같은 부분은 1,468 B | python: 1476 − 8 = 1468, 항목 184 | ✅ 채택(고침) |
| `cdevsw[14]` 는 초기값 일곱 개로 `d_stop`=`nulldev`, `d_reset`=`seltrue`; 열한 개를 다 쓴 꼴도 같은 바이트 | `conf.h` 의 `struct cdevsw` 필드 차례(이 세션에서 읽음: open, close, read, write, ioctl, stop, reset, select, mmap, getc, putc) | ✅ 사실: 꼴은 바이트로 정하지 않음(p01 은 일곱 개 꼴) |
| `NO_BDEVICE` 는 `{nodev ×4, 0, 0}`, 원본 3 번은 `d_psize` 가 `nodev` | `conf.h` 의 정의(이 세션에서 읽음) | ✅ 사실 |
| `sparc` 는 정의됨(`specs-sparc` 의 `-Dsparc`, 앞 SPARC 덮어쓰기의 `#if sparc`) | `specs-sparc` 38 행에 `-Dsparc`; `ufs_dir.c` 78 행 `#ifndef sparc`, 94 행 `#if sparc` | ✅ 사실 |
| `indir` 는 `void` 이므로 `extern void indir();` 와 명시 변환을 쓸 것 | `trap.c` 992–993 행 `void` / `indir()`. 그러나 `init_sysent.c` 의 선언은 모두 `int f();` 꼴이고, 변환을 넣으면 원본에 근거 없는 글이 늘어남; 바이트는 같음 | ⚖️ 사실만 채택: `int indir();` 로 두고 어긋남을 기록 |
| `vfs_conf` 에서 `swapfs` 를 빼면 문자열이 +160/+168/+176 에 올 것(예측, 미확인) | §1046 객체의 차례 `swapfs`·`spec`·`nfs`·`4.3`(codex 출력; 실행 결과로 확인할 것) | ⏭️ 실행으로 확인 |
| `conf.c` 를 옮겨도 `<sys/…>` 만 읽으므로 괜찮음; 두 `-M` 목록을 견줄 것 | `conf.c` 10–15 행이 모두 `#import <sys/…>`(이 세션에서 읽음) | ✅ 채택: `-M` 목록 비교를 진단에 넣음 |
| 판정에 정확한 `__data` 크기를 넣을 것; 반복 확인이 무엇인지 밝힐 것 | 설계 의견 | ✅ 채택(1048.3) |
| 반영 때 고지·출처 기록을 할 것 | 반영 절의 일 | ⏭️ 다음 절 |

### 1048.7 결과(2026-12-21)
- 글 p01(도구 `10_tools/reconstruction/m5_sparc_dfsp.py texts 01` 이 07 글에서 정해진 고침만으로 만듦), 시험 스테이지 `m5p1048-p01-stage`(955 파일: `m3p1044-stage` + 바꾼 셋 + 더한 `bsd/dev/sparc/conf.c`), 실행 `m5p1048-sparc-p01`: 명령 8 개 상태 0, 오류 출력 없음, 도구 지문은 실행 앞뒤가 같고 §1018 과 같음.
- 기록 `09_validation/reconstruction/m5-sparc-datafiles-forms-1048-20261221.json`(9b7fbd3c; `compare` 를 두 번 돌려 바이트째 같음): **넷 모두 supported**(첫 시도). `__data` 크기 `vers` 116·`init_sysent` 1,476·`vfs_conf` 184·`conf` 2,476 이 원본 범위와 같고, 바이트·재배치 차이 0, 자리는 원본 기호(0xf012f180·0xf010a808·0xf010bfd8·0xf011c7ac). `vfs_conf` 의 문자열은 예측대로 +160/+168/+176 에 옵니다.
- 글이 07 과 다른 곳: `init_sysent` 표시 줄 7 줄 더함(지운 줄 없음), `vfs_conf` 6 줄 더함(지운 줄 없음), `conf` 는 머리 주석·세 항목·`zs` 선언. `conf` 의 `-M` 목록은 §1046 과 소스 이름 하나만 다름(50 항목).
- 바이트로 정하지 않은 것: 표시 꼴(`#if !sparc … #else … #endif`), `swapfs_vfsops` 선언을 남긴 것, `conf.c` 의 자리·이름, `cdevsw[14]` 의 일곱 개 꼴, `int indir();` 선언(정의는 `void`).
- 검증: 독립 검증 `scratch/p1048/verify1048.py` 11/11(문서를 쓰기 전 9/11: 계획 절과 git 검사 둘), 앞 검증기 `verify1047.py` 14/16(예측한 둘: D385 마지막, git). 도구 시험 `test_m5_sparc_dfsp.py` 5·`test_m5_sparc_dfp.py` 7·`test_m5_sparc_dfadopt.py` 5 통과.
- **내 잘못**: 검증기 첫 판의 `conf` 글 검사가 줄 집합으로 견주면서 다른 항목에도 남는 줄(`nodev, nodev, nodev`)을 "지워진 줄"로 기대해 BAD 가 났습니다. 기대값만 고쳤습니다.
- **다음 제안(사용자 결정)**: §1049 반영 — 07 에 SPARC 덮어쓰기 셋(`v183.34/sparc/src/conf/vers.c`, `…/bsd/kern/init_sysent.c`, `…/bsd/vfs/vfs_conf.c`)과 새 파일 `…/bsd/dev/sparc/conf.c` 를 넣고(`stage_sparc.py` 에 더함, `init_sysent`·`vfs_conf` 는 07 본 파일의 NeXTMach 고지를 그대로 둠, `PROVENANCE.tsv`·`MODIFICATIONS.md` 기록), 실행 = `m3p1047-cc` 의 줄 + 넷. 그러면 M5 자료 파일 열하나가 모두 끝납니다.

## 1049. M5-SPARC-DATA-4 — D387: §1048 의 SPARC 꼴 넷을 07 에 반영(코딩 전 계획, 2026-12-21; 실기는 컴파일만)

### 1049.1 사실(python; `scratch/p1049/facts1049.py` → `_facts.out`)
- §1048 p01 글 넷(SHA-256): `conf/vers.c` 796001f9…, `bsd/kern/init_sysent.c` 48eca40a…, `bsd/vfs/vfs_conf.c` c2dcedf7…, `bsd/dev/sparc/conf.c` b4c1e69e…; 넷 모두 supported(기록 9b7fbd3c).
- 07 에 이 이름의 SPARC·common 덮어쓰기는 없습니다(07 본 파일 `src/conf/vers.c`·`src/bsd/kern/init_sysent.c`·`src/bsd/vfs/vfs_conf.c` 를 SPARC 에서 가림). `bsd/dev/sparc/conf.c` 는 새 파일입니다(x86 `bsd/dev/i386/conf.c` 는 SPARC 에서 컴파일하지 않음).
- `m3p1047-cc` 309 객체 + 넷: 두 번 정의된 이름 없음, 넷이 정의하는 외부 이름 12 개는 309 와 겹치지 않음. 부르지만 정의 없는 이름 197 → 202(공통 기호를 정의로 침; 빠짐 10 = `_sysent`·`_bdevsw` 등, 새로 15 = `conf` 가 부르는 `_km*` 5·`_sd*` 7·`_sg*` 3; 아직 정의가 없는 이름이며 어느 M6 파일 몫인지는 확인하지 않음), 공통 기호 제외 셈 351 → 357. 함께 있는 공통 기호 13 개는 크기가 같음.

### 1049.2 07 에 넣는 것(§1044 의 꼴)
1. 파일 넷(§1048 p01 글 그대로, 바이트째): `07_kernel/v183.34/sparc/src/conf/vers.c`, `…/sparc/src/bsd/kern/init_sysent.c`, `…/sparc/src/bsd/vfs/vfs_conf.c`(07 본 파일의 글과 고지를 그대로 두고 `plan 1048 (SPARC)` 표시가 붙은 SPARC 갈래와 선언을 더한 덮어쓰기), `…/sparc/src/bsd/dev/sparc/conf.c`(새 SPARC 파일). 표시 줄의 계획 번호는 꼴을 찾은 §1048 그대로 둡니다.
2. `07_kernel/PROVENANCE.tsv` 4 행(표 `plan 1049 (D387)`): `init_sysent` 는 07 본 파일 행과 같은 `nextmach+darwin01`(CMU·Apple APSL·UC 고지는 파일 안), `vfs_conf` 는 `nextmach`(이력과 출처 줄은 파일 안), `vers`·`conf` 는 authored(D024; `vers` 는 newvers 꼴의 SPARC 생성 결과를 원본 바이트로 재구성, `conf` 는 프로젝트가 쓴 x86 07 파일에서 만듦, 다른 참고 글 없음). 표시 줄의 번호를 1048 로 둔 것(계획 977 처럼 시험 글을 바이트째 둠; 계획 921 은 번호를 바꿨음)을 MODIFICATIONS 에 적음. `07_kernel/MODIFICATIONS.md` 4 행. `07_kernel/v183.34/README.md` 46 행 끝에 한 문장. 근거 노트 `06_reconstruction/evidence/sparc-datafiles.md`(§1046–§1049 요약; `int indir();` 와 `void indir()` 의 어긋남, `conf` 가 부르는 정의 없는 이름 15 를 적음). 새 행에는 `plan 1044 (D382)` 표를 쓰지 않음(§1044 검사가 그 수를 셈).

### 1049.3 도구
1. `10_tools/reconstruction/stage_sparc.py --plan 1049`: `SPARC_C` 에 넷(1049), `PS1049`(글 해시 고정), `STAGE_1044`(+ 매니페스트 해시), `precheck_1049`(스테이지 = `m3p1044-stage` 의 경로 + `conf.c`; 내용이 다른 것은 바꾼 셋뿐; 넷이 고정 해시이고 SPARC 덮어쓰기에서 옴; `init_sysent`·`vfs_conf` 는 `m5_sparc_dfsp.make(07 본 파일)` 과 같음), 관문에 `sparc1044`(되돌린 나무에서 `--plan 1044` 스테이지를 다시 만들어 `m3p1044-stage` 매니페스트와 견줌). `PLAN < 1049` 의 동작은 바꾸지 않습니다.
2. 새 `pre1049_tree.py` + `pre1049.json`(§1044 의 `pre1044_tree.py` 꼴: 넷과 그 행·문장을 빼고 세 문서의 이전 해시를 확인).
3. 새 반영 도구 `m5_sparc_dfsadopt.py`(+시험; 이름 비어 있음 확인): `cmd` = 실행 `m3p1049-cc` = `m3p1047-cc` 의 줄(접두 `V1047__` → `V1049__`) + §1048 p01 의 8 줄(출력 `P1048p01__<u>.o` → `V1049__L2_<x86 번호>__<u>.o`; `conf` 는 395). `compare` 의 받아들임 조건: 스테이지 955 파일·매니페스트·precheck; 관문 99 = §1044 관문 이름 98 + `sparc1044`, 모두 참; 도구 지문이 실행 앞뒤와 §1018 과 같음; §1047·§1048 기록의 SHA-256 전체 고정; 실행 무결성(RUN 624·EXPECT 313, 차례); 앞 309 객체와 기록이 `m3p1047-cc` 와 파일째 같음; 넷이 p01 객체·기록과 파일째 같고 `m5_sparc_dfp.judge` + 크기로 다시 supported; 두 번 정의 없음; 정의 없는 이름 197 → 202·351 → 357(목록 고정); 함께 있는 공통 기호의 크기가 같음; `__bss` 가 있는 객체 집합이 39 개 그대로(이름까지); 07 의 넷이 p01 글과 같고, 07 본 파일·다른 덮어쓰기는 그대로; 문서 행이 정해진 것과 같음.
4. 장부: M4 871 그대로, M5 자료 파일 OBJECT_MATCH 11, 남음 0.

### 1049.4 회귀와 검증
1. 되돌린 나무 `scratch/p1049/tree1049`(`pre1049_tree.py`): 그 07 이 HEAD `576c18b2f` 의 07 과 파일째 같은지(+ 로컬 `reboot.h`) 확인. 그 안에서 §1044 반영 비교(도구 해시는 `stage_sparc.py` 만 달라야 함)와 앞 회귀(§1044 의 `jobs1.sh` 묶음: 1041·1037·1035·1032·1030 비교, recheck, regress 115 + 9)를 다시 만들어 돌림. 지금 트리에서 §1047 반영 비교를 다시 돌려 기록과 같은지(§1046·§1048 시험 비교는 07 문서를 읽지 않으므로 지금 트리에서 다시 돌려 기록과 도구 칸 밖이 같은지만 봄).
2. 도구 시험: `stage_sparc` 의 1049 precheck(지금 트리)와 1044 precheck(되돌린 나무), 지금 트리에서 `--plan 1044` 스테이지 매니페스트가 `m3p1044-stage` 와 같은지, M4 도구 10, M5 자료 도구 4. 되돌린 나무 시험(`scratch/p1044/tests.sh` 의 꼴).
3. 독립 검증 `scratch/p1049/verify1049.py` + 앞 검증기 `verify1048.py`(예측한 BAD: 07 덮어쓰기 없음 검사, D386 마지막, git → 8/11).

### 1049.5 예측
- 616 + 8 = 624 명령 상태 0, 앞 309 와 넷이 파일째 같고 받아들여짐. 회귀는 모두 같음.

### 1049.6 하지 않는 것
- `init_sysent.c`·`vfs_conf.c` 의 고지와 글은 07 본 파일 그대로(표시 줄만 더함). M6 의 `km`·`sd`·`sg` 함수는 다루지 않습니다. 링크·부팅은 하지 않습니다.

### 1049.7 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 6)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| `SPARC_C` 에 `src/…` 와 첫 계획 1049 로 넣으면 `overlay_kind` 가 그 전에는 건너뛰고 `cmd_stage` 가 바꾸거나 더함; PLAN 목록·시험 스테이지·precheck 고르기·관문·머리글을 고칠 것 | `stage_sparc.py` 2546 행 `overlay_kind`(이 세션에서 본문을 읽음: `rel in SPARC_C` 이고 `plan < SPARC_C[rel]` 이면 skip), 2580 행 `cmd_stage`(있으면 replaced, 없으면 added) | ✅ 채택 |
| §1044 비교는 도구 해시가 달라짐(`stage_sparc.py`); 새 행에 1044 표를 쓰지 말 것 | `m4_sparc_bcadopt.py` 의 `provenance_ok`(표 수를 셈)·`readme_ok`(61 줄, 46 행 앞부분) 본문을 이 세션에서 읽음 | ✅ 채택 |
| §1046–§1048 비교는 지금 트리에서 돌려도 됨(07 문서를 읽지 않음) | `m5_sparc_dfadopt.py`(일곱의 덮어쓰기만 봄)·`m5_sparc_dfp.py`·`m5_sparc_dfsp.py` 는 제가 이번 세션에 쓴 도구로, 문서를 읽지 않음 | ✅ 채택 |
| 표시 번호: 계획 921 은 번호를 바꿨고(`ka_number_back`), 계획 977 은 시험 글을 바이트째 둠 | `stage_sparc.py` 의 `precheck_921`(이 세션에서 읽음: plan number set back), `MODIFICATIONS.md` 899–900 행 "the plan 976 p01 text byte for byte" | ✅ 사실: 1048 로 두고 기록 |
| `init_sysent` 출처는 `nextmach+darwin01`(APSL 포함), `vfs_conf` 는 `nextmach` | `PROVENANCE.tsv` 1029·1032 행; 07 `init_sysent.c` 3·32–38·61 행(CMU·Apple APSL·UC) | ✅ 채택(문장 고침) |
| 이름 수 197 − 10 + 15 = 202, 351 − 9 + 15 = 357; 차이는 `_rootfs` | `_facts.out`(이 세션의 출력) | ✅ 사실 |
| 15 이름의 M6 몫은 확인하지 않았음 | 사실(제가 셈하지 않음) | ✅ 채택(문장 고침) |
| 합계: 관문 99, 스테이지 955, RUN 624, EXPECT 313; 관문 이름 집합·도구 지문·기록 해시·공통 기호 크기·`__bss` 집합을 판정에 넣을 것 | python 이 아닌 셈은 하지 않음: 954 + 1, 616 + 8, 309 + 4 는 아래 도구가 다시 셈 | ✅ 채택(1049.3) |
| 근거 노트에 `indir` 어긋남을 남길 것 | §1048 기록의 limits 문장 | ✅ 채택 |

### 1049.8 결과(2026-12-21) — **받아들임: M5 자료 파일 11/11 OBJECT_MATCH(남음 0), M4 장부 871 그대로**
- 07: SPARC 덮어쓰기 셋 `sparc/src/conf/vers.c`(796001f9), `sparc/src/bsd/kern/init_sysent.c`(48eca40a), `sparc/src/bsd/vfs/vfs_conf.c`(c2dcedf7)와 새 파일 `sparc/src/bsd/dev/sparc/conf.c`(b4c1e69e) = §1048 p01 글 바이트째. PROVENANCE 1,413 줄·MODIFICATIONS 974 줄(각 4 행 더함), README 46 행에 한 문장, 근거 노트 `06_reconstruction/evidence/sparc-datafiles.md`.
- 스테이지 `m3p1049-stage` 955 파일·replaced 76·added 73·사전 검사 16/16(= §1048 p01 시험 스테이지와 파일째 같음), 관문 99 모두 참(`sparc1044`: 되돌린 나무의 `--plan 1044` 스테이지 = `m3p1044-stage`).
- 실행 `m3p1049-cc`: RUN 624·EXPECT 313, 상태 모두 0, 오류 출력 없음, 도구 지문 앞뒤 = §1018. 기록 `09_validation/reconstruction/m5-sparc-datafiles-forms-adopt-20261221.json`(80159a00; `compare` 두 번 바이트째 같음): 앞 309 객체와 로그는 `m3p1047-cc` 와, 넷은 §1048 p01 객체·로그와 파일째 같고 다시 supported(크기 116·1,476·184·2,476). 두 번 정의 없음, 정의 없는 이름 197 → 202·351 → 357(목록 그대로), 공통 기호 크기 같음, `__bss` 객체 39 그대로, 문서 검사 참.
- 회귀(되돌린 나무 `scratch/p1049/tree1049` 와 그 안의 여덟 나무; 07 이 §1044 때의 나무와 파일째 같음): 124(115 + §1030·1032·1035·1037·1041·1044 반영 비교와 recheck 넷) 모두 기록과 같음(도구 해시는 `stage_sparc.py` 만 다름), 지금 트리의 §1046·§1047·§1048 비교 셋도 도구 칸까지 기록과 같음. 시험 출력 30 개 모두 통과(새 도구 6).
- 독립 검증 `scratch/p1049/verify1049.py` 23/23(첫 실행 22/23: 아래 (3)), 앞 검증기 `verify1048.py` 8/11(예측한 셋만 BAD: "07 덮어쓰기에 넷 없음", D386 마지막, git).
- **내 잘못과 고침**: (1) 계획 1049.1 에 15 이름을 "모두 M6 ObjC 몫" 이라 적었으나 확인하지 않은 말이었습니다(codex 지적, 고침). (2) §1044 의 `stage_tests.py` 를 베끼면서 건너뛸 시험 수 6 을 7 로 고치지 않아 첫 시험 실행에서 그 파일 하나가 단정으로 멈췄습니다. 수만 고쳐 다시 돌렸고 101 시험 통과. (3) 검증기 첫 판이 "모든 stderr 가 빔" 을 기대했으나 앞 309 객체 가운데 58 개 명령은 `m3p1047-cc` 때와 같은 경고를 냅니다(바이트째 같음). 기대값을 "앞 309 는 `m3p1047-cc` 와 같고 넷은 빔" 으로 고쳤습니다.
- **정해지지 않은 것**: 표시 꼴, `int indir();` 선언, `conf.c` 의 자리·이름, `cdevsw[14]` 일곱 개 꼴(바이트로 정하지 않음, §1048). 링크·부팅은 하지 않았습니다.
- **다음 제안(사용자 결정)**: SPARC 의 남은 일은 M6(ObjC, 236,744 B)와 멈춘 `scsi_control`·`kern_prot`·`ip_output` 입니다. §1050 = M6 을 시작하기 전의 읽기 전용 조사(ObjC 파일 목록과 크기, 컴파일러 `cc1obj` 확인, 첫 단위 후보)를 제안합니다.

## 1050. SPARC-M6-0 — D388: M6(ObjC·DriverKit)을 시작하기 전의 읽기 전용 조사(코딩 전 계획, 2026-12-21; 07·도구 불변, 컴파일 없음)

### 1050.1 사실(python; `scratch/p1050/mods1050.py`·`map1050.py` → `_sparc_modules.json`·`_map.json`)
- SPARC 원본의 ObjC 모듈 73 개(`objc_meta_sparc`): 이름이 절대 경로인 것 23(접두 `/private/Net/seaport/release/.sources/Sources6/mk_proj/mk-183.34/`: `driverkit` 9, `driverkit/sparc` 3, `bsd/dev` 2, `bsd/dev/sparc` 8, `machdep/sparc` 1), 상대 이름 50(`Kernel/…` 32, 디렉터리 없는 이름 15, `sparc/…` 3).
- x86 원본 모듈 76 개(절대 19, 접두 `/BinarySourceCache_Mario1A/mk/mk-183.34.4/`)와 x86 컴파일 꼴(`06_reconstruction/l2_build_forms-s6p398.tsv` 의 `.m` 85 행: `RUNIN src/src/driverkit/libDriver` 51, `src/src/objc-runtime` 12, `…/objc-runtime/HashTable` 1, 절대 경로 `@ABS/` 19, 그 밖 2). x86 모듈 76 개는 모두 이 표의 `-c` 인자로 이름이 같습니다.
- SPARC 모듈과 x86 모듈 이름(절대 접두를 바꿔 맞댐)의 대응: **같은 이름이 있는 것 58**(상대 47 = libDriver 39 + objc-runtime 8, 절대 11 = `driverkit/*.m` 9 + `bsd/dev/SCSIDiskKern.m`·`SCSIGenericKern.m`), **x86 에 같은 이름(접두를 바꾼 이름) 모듈이 없는 것 15**(그 가운데 7 은 x86 의 `bsd/dev/i386/`·`machdep/i386/` 에 같은 파일 이름 모듈이 있음: `swapgeneric`·`km`·`kmDevice`·`kmGraphics`·`EventSrcPCKeyboard`·`EventSrcPCPointer`·`PCPointer`, 같은 글인지는 미정; 절대 12: `machdep/sparc/swapgeneric.m`, `bsd/dev/sparc/` 의 `km`·`kmDevice`·`kmGraphics`·`EventSrcPCKeyboard`·`EventSrcPCPointer`·`PCPointer`·`TYPE5Keyboard`·`SUNMouse`, `driverkit/sparc/` 의 `autoconf_sparc`·`SPARCKernBus`·`SPARCKernDeviceDescription`; 상대 3: `sparc/IOSPARCDirectDevice.m`·`sparc/IOSPARCDeviceDescription.m`·`sparc/SPARCFrameBufferDisplay.m`).
- 실기(읽기만 하는 `ls`, 2026-12-21): x86 의 링크 `/BinarySourceCache_Mario1A/mk/mk-183.34.4 -> /ndrv/openstep-kernel-remade/08_build/runs/ABSROOT` 는 있고, SPARC 접두는 `/private/Net/seaport` 부터 없습니다(`/private/Net` 은 root 소유 디렉터리). D033 은 x86 에 대해 "실기에 그 절대 경로를 링크로 만들어" 재현한다고 정했습니다(`#line` 은 쓰지 않음). `kr_run.py` 의 `@ABS/` 는 x86 접두 하나로 고정입니다(`ABS_PATH`, 계획 304). 모듈 이름은 컴파일러가 보는 파일 이름에서 옵니다: x86 계획 296 의 `s5p286-e1` 은 cc 인자를 그대로 두고 글 맨 앞에 `# 1 "Kernel/NXSpinLock.m"` 한 줄만 넣어 모듈 이름이 원본과 같아졌고, 계획 297 은 `RUNIN src/src/driverkit/libDriver` 와 상대 `-c Kernel/NXSpinLock.m` 으로 `#line` 없이 같게 했습니다(x86 의 첫 ObjC 단위도 `NXSpinLock.m`).
- 도구: `l1_sparc.py` 에는 ObjC 배치가 없습니다(x86 `l1_compare.py` 는 `--place-from-objc` 로 메서드 입구와 `objc_place.py` 를 써서 `__text`·`__OBJC` 절을 놓음; `objc_place.py`·`objc_meta.py` 는 i386 전용). SPARC ObjC 탐침(§793)은 `cc1obj` 로 컴파일되었고 절 21 개 이름이 i386 과 같습니다.

### 1050.2 방법(조사만; 새 조사 스크립트 `scratch/p1050/survey1050.py`, 프로젝트 도구는 고치지 않음)
1. **기록** `09_validation/reconstruction/sparc-m6-survey-1050-20261221.json`(두 번 만들어 바이트째 같음; x86 대응은 x86 원본 모듈이면서 x86 표의 `-c` 이름인 것만): 모듈마다 차례·이름·절대 여부·갈래(abs-x86 / abs-sparc / rel-x86 / rel-sparc)·x86 대응(모듈 이름, 07 소스 경로, x86 컴파일 꼴의 `RUNIN` 디렉터리·등급)·§1045 기록의 구멍·클래스·카테고리·메서드 수·메서드 입구 범위; x86 대응 07 소스마다 i386 에 매인 머리(`i386`·`machdep/i386` 등이 든 `#include` 줄)와 `#if`/`#ifdef` 의 `i386` 줄 수(준비 정도를 보는 셈일 뿐, 판정 아님); SPARC 실기 SDK 사본의 `driverkit/sparc` 머리 셋이 07 쪽에 있는지.
2. **도구 공백 목록**(기록과 1050.6 에 적음): (가) `l1_sparc` 의 ObjC 배치(메서드 입구·`__OBJC` 기록 짝짓기; `objc_place` 는 i386 전용이고 symtab 의 클래스·카테고리 수를 작은 엔디언 낱말의 아래·위 16 비트로 읽으므로 빅엔디언에서는 순서까지 고쳐야 함; 모듈 안에서의 클래스·카테고리 짝짓기, 다른 모듈의 클래스에 붙은 카테고리 9, 프로토콜 기록, 메서드 없는 모듈 17 의 닻(기호·재배치)), 원본의 `__OBJC` 절 차례·정렬과 선택자·문자열의 합침(`__cstring`·`__meth_var_names`)은 원본에서 셈(합침 규칙 판정은 M7), (나) 절대 모듈 23 을 위한 SPARC 접두(`kr_run` 의 `@ABS` 에 SPARC 접두를 고를 길과 실기의 링크 — 링크는 사용자 작업), (다) SPARC `.m` 컴파일 꼴(x86 꼴 + `sparc_x_line`; `-O` 수준은 탐침으로 정함).
3. **독립 검증** `scratch/p1050/verify1050.py`(프로젝트 도구 없이): SPARC·x86 원본의 `__OBJC,__module_info`·symtab 을 스스로 걸어 모듈 이름과 클래스·카테고리 수를 다시 얻고, 기록이 §1045 기록에서 옮긴 칸(구멍·메서드 입구)은 §1045 기록(해시 고정)과 같은지 보고, 메서드 없는 모듈은 경계 "미정" 으로 적혔는지 보고, i386 머리 셈은 스스로 다시 세고, 갈래와 수를 다시 셉니다; x86 표의 `-c` 인자를 스스로 읽어 대응을 다시 셉니다; 기록과 맞댑니다.
4. **차례 제안**(사용자 결정): 실기 링크 없이 할 수 있는 상대 이름 47 가운데 작은 것부터(예: `Kernel/NXSpinLock.m`·`NXConditionLock.m`·`NXLock.m`, x86 등급 A, 메서드 4·8·4, 메서드 입구 폭 228·424·200 B — 입구의 폭일 뿐 객체 크기는 아님; 배치는 메서드들이 한 차이로 모이는지와 입구 밖 도우미까지 절 전체를 봄) — 그 앞에 도구 (가)를 계획합니다.

### 1050.3 예측
기록과 검증기 값이 1050.1 과 같습니다(73 = 23 + 50; 58 + 15; x86 76·19). `verify1049.py` 는 "07: against HEAD 576c18b2f …"(HEAD 가 바뀜), "D387 last"(1049.1–1049.8 검사 줄), git 세 줄이 BAD(20/23).

### 1050.4 하지 않는 것
07·도구·앞 기록 변경, 컴파일·링크, 실기의 링크 만들기(사용자 작업), ObjC 글 쓰기, 커밋.

### 1050.5 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 5)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 73·23·50·접두별 수, 58·15 가 저장된 입력과 맞음 | `mods1050.py`·`map1050.py` 출력(이 세션) | ✅ 사실(제 셈) |
| `map1050.py` 는 x86 표 행을 x86 원본 모듈인지와 따로 찾음; 둘 다 요구할 것 | python: 행은 있으나 x86 모듈이 아닌 것 0, 반대 0 | ⚖️ 결과는 같음, 조사 스크립트는 둘 다 요구하도록(채택) |
| "SPARC 에만 있음" 은 과함; 7 개는 x86 `i386/` 에 같은 파일 이름 | python: x86 모듈 `bsd/dev/i386/{EventSrcPCKeyboard,EventSrcPCPointer,PCPointer,km,kmDevice,kmGraphics}.m`, `machdep/i386/swapgeneric.m` | ✅ 채택(문구 고침) |
| 모듈 이름의 출처는 확인 안 함 | 저장소 근거: 보관 `RECONSTRUCTION_PLAN-245-320.md` 1416 행(`s5p286-e1`, 줄 표지 한 줄로 이름이 같아짐), 1452 행(`s5p287-it1`, `RUNIN` + 상대 `-c`) | ✅ 제가 근거를 찾아 적음(1050.1) |
| `objc_place` 는 클래스·카테고리 수를 작은 엔디언 낱말로 읽음 등 끝 순서만의 일이 아님; 모듈 안 짝짓기·프로토콜·메서드 없는 모듈의 닻·절 차례·정렬·합침 | `objc_place.py` 72–73 행(`ncls_ncat & 0xffff`, `>> 16`) 열람; 카테고리 9·메서드 없는 모듈 17 은 §1045 기록 | ✅ 채택(1050.2 의 2) |
| 셋은 첫 단위로 합당; 입구 폭 NXLock 200·NXSpinLock 228·NXConditionLock 424 B, 입구 폭은 크기가 아님 | python(§1045 기록): 200·228·424 | ✅ 채택(1050.2 의 4) |
| `verify1049` 예측은 HEAD 검사까지 셋이 BAD(20/23) | `verify1049.py` 의 HEAD 검사(`git rev-parse` = 576c18b2f) 열람; 지금 HEAD 709952a2b | ✅ 채택(1050.3) |
| 검증기가 기록의 모든 칸을 다시 확인해야 함; 메서드 없는 모듈은 경계 미정으로 | 설계 의견 | ✅ 채택(1050.2 의 3) |

### 1050.6 결과(2026-12-21, 읽기 전용)
- 기록 `09_validation/reconstruction/sparc-m6-survey-1050-20261221.json`(fb138664; `survey1050.py` 를 두 번 돌려 바이트째 같음). 1050.1 의 수가 모두 그대로 나왔습니다: 모듈 73 = 절대 23 + 상대 50, 갈래 abs-x86 11·abs-none 12·rel-x86 47·rel-none 3, x86 모듈 76(절대 19)·`.m` 표 85 행, 메서드 없는 모듈 17(경계 미정).
- x86 대응 07 소스 58 개는 모두 07 에 있습니다. 직접 `i386` 머리를 부르는 것은 넷(`driverkit/driverServerXXX.m`, libDriver `IODiskPartition.m`·`Kernel/AudioStream.m`·`Kernel/IOAudio.m`)입니다(간접으로 부르는 머리는 세지 않음).
- SDK 의 `driverkit/sparc` 머리 셋(`IOSPARCDeviceDescription.h`·`directDevice.h`·`driverTypes.h`)은 SPARC 스테이지(`components/driverkit-1/driverkit/sparc/`)에 바이트째 있습니다.
- 첫 단위 후보 `Kernel/NXSpinLock.m`·`NXConditionLock.m`·`NXLock.m`: 상대 이름, x86 등급 A, `RUNIN src/src/driverkit/libDriver`, 메서드 4·8·4, 구멍 9, 07 글에 `i386` 머리·조건 없음.
- 도구 공백(기록 `tool_gaps`): (가) `l1_sparc` 의 ObjC 배치(빅엔디언 `__OBJC` 기록 짝짓기, 다른 모듈의 클래스에 붙은 카테고리, 프로토콜, 메서드 없는 모듈의 닻), (나) 원본 `__OBJC` 절 차례·정렬과 선택자·문자열 합침 셈, (다) `kr_run` 의 SPARC 접두와 실기 링크(사용자 작업, 절대 모듈 23 에만 필요), (라) SPARC `.m` 컴파일 꼴.
- 검증: 독립 검증 `scratch/p1050/verify1050.py` 12/12(문서를 쓰기 전 10/12: 계획 절과 git 검사 둘, 예측대로), 앞 검증기 `verify1049.py` 20/23(예측한 셋: HEAD 검사, D387 마지막, git).
- **내 잘못**: (1) 계획 초안에 15 개를 "SPARC 에만 있는 것" 이라 적었으나, 7 개는 x86 의 `i386/` 에 같은 파일 이름 모듈이 있습니다(codex 지적, 고침). (2) `verify1049` 예측을 21/23 으로 적었으나 HEAD 가 바뀌어 HEAD 검사도 BAD 입니다(20/23, codex 지적, 고침). (3) D388 행을 쓸 때 줄바꿈 대신 글자 `\n` 이 들어가 끝의 두 글자만 고쳤습니다.
- **다음 제안(사용자 결정)**: §1051 = 도구 (가)·(라): `l1_sparc` 의 ObjC 배치(x86 `objc_place`·`placements_from_methods` 를 SPARC 로 옮김, 새 파일로 두고 x86 도구는 그대로)와 SPARC `.m` 컴파일 꼴을 계획하고, 셋(`NXSpinLock`·`NXConditionLock`·`NXLock`)을 07 의 x86 글 그대로 SPARC 로 컴파일하는 탐침으로 시험(07 불변, 실기는 컴파일만). 절대 모듈 23 을 위한 실기 링크는 그보다 뒤에 따로 여쭙겠습니다.

## 1051. SPARC-M6-1 — D389: SPARC ObjC 배치 도구와 첫 탐침(`NXSpinLock`·`NXConditionLock`·`NXLock`)(코딩 전 계획, 2026-12-21; 07 불변, 실기는 컴파일만)

### 1051.1 사실
- x86 의 ObjC L1(`l1_compare.py --place-from-objc`)은 두 갈래로 놓습니다: `placements_from_methods`(객체의 `-[Class(Cat) sel]` 기호를 원본 메타데이터의 IMP 와 `(owner, category, kind, selector)` 로 짝지어 한 차이일 때 `__text` 를 놓음; 엔디언에 매이지 않음, `macho_obj` 만 씀)와 `objc_place.placements`(객체의 module → symtab → class/metaclass/ivars/method list, category → method list 를 원본 기록과 짝지어 `__OBJC` 절마다 한 차이일 때 놓음; i386 전용, symtab 의 클래스·카테고리 수를 작은 엔디언 낱말의 아래·위 16 비트로 읽음, `objc_place.py` 72–73 행).
- `objc_meta_sparc.Meta.read()` 의 클래스 기록에는 `isa`·`ivars`·`methods`·`meta_methods` 가, 카테고리 기록에는 메서드 목록 포인터가 없습니다(x86 `objc_meta.py` 76–87 행에는 있음). `objc_meta_sparc.py` 를 고치면 §1045·§1050 기록의 도구 해시 검사가 깨지므로 고치지 않습니다.
- `l1_sparc.compare(img, obj, placements, by_symbol)` 는 주어진 절 자리에서 재배치 추론으로 나머지 절을 놓고, 문자열·리터럴 포인터 절(`S_CSTRING`·`S_4BYTE`·`S_8BYTE`·`S_LITPTR`)은 내용으로 확인합니다. ObjC 갈래는 없습니다.
- x86 선례(보관 `RECONSTRUCTION_PLAN-245-320.md` 1452 행 `NXSpinLock` 의 `RUNIN` 결과, 1460–1461 행 나머지 둘의 진단과 방법, `l2_build_forms-s6p398.tsv` 213–215 행의 등급 A): 셋은 `RUNIN src/src/driverkit/libDriver`, libDriver 꼴(`-fwritable-strings` 없음, `-g -O3 -fno-omit-frame-pointer`), `-c Kernel/<이름>.m` 으로 07 글 그대로 OBJECT_MATCH(등급 A). 07 글은 Darwin 본문 + D030 머리 주석이고, 부르는 머리는 `machkit/NXLock.h`·`kernserv/lock.h`(`NXConditionLock` 은 `kern/sched_prim.h` 도)입니다. 셋 다 `i386` 머리·조건이 없습니다(§1050).
- SPARC 스테이지 `m3p1049-stage` 에는 이 머리들(`nextdev/machkit/NXLock.h`, `src/kernserv/lock.h`, `src/kern/sched_prim.h`, `nextdev/objc/*.h`)이 있고 libDriver 글은 `.c` 셋뿐입니다(락 셋 없음). SPARC 커널 C 꼴은 x86 꼴의 `-O3` 를 `-O2` 로 바꾼 것입니다(D183, `m4_sparc_mdc.sparc_x_line`).
- 원본의 `__OBJC` 절 형식(python): `__message_refs`·`__cls_refs` 는 리터럴 포인터(5), `__class_names`·`__meth_var_names`·`__meth_var_types` 는 문자열(2), 나머지는 보통(0). 셋의 클래스·메타클래스는 프로토콜 목록을 가리키는데 그 목록은 `__cat_cls_meth` 절에 있습니다(0xf0140100·0xf014010c·0xf0140118). 원본에는 밖의 절대 기호 `.objc_class_name_NXSpinLock` 등 셋이 값 0 으로 있습니다.
- 원본(§1045 기록): 셋은 구멍 9 에 있고 메서드 4·8·4, 입구 폭 228·424·200 B, 모듈 이름 `Kernel/NXSpinLock.m`·`Kernel/NXConditionLock.m`·`Kernel/NXLock.m`.

### 1051.2 도구(새 파일만; 앞 도구는 고치지 않음)
1. **`10_tools/reconstruction/objc_sparc_place.py`**(+시험): 
   - `image_records(img)`: `objc_meta_sparc.Meta(img).read()` 에 더해, 원본의 클래스마다 `isa`·`ivars`·인스턴스 메서드 목록·메타클래스 메서드 목록, 카테고리마다 두 메서드 목록 포인터를 빅엔디언으로 다시 읽음(모듈 이름을 열쇠에 넣음).
   - `pairs(objpath, recs)`: 객체의 `__OBJC` 기록을 빅엔디언으로 걷고(symtab 의 수는 `>2H`), 클래스·카테고리는 **같은 모듈 안에서만** 원본과 짝지음. 클래스·메타클래스의 프로토콜 목록과 그 프로토콜 기록·메서드 설명 목록도 짝지음. 짝이 없거나 둘 이상이면 이유와 함께 거절.
   - `placements(objpath, recs)`: 절마다 차이가 하나일 때만 자리를 줌(x86 과 같은 규칙).
   - `compare(img, objpath)`: 원본 기호 자리(`placements_from_image`) + 메서드 자리(`l1_compare.placements_from_methods`, 원본 메서드는 `objc_meta_sparc`; 결과가 `__TEXT,__text` 이고 객체의 메서드 집합이 그 모듈의 원본 메서드 집합과 같아야 함) + 기록 자리 → `l1_sparc.compare(…, by_symbol=…)`(이름 붙인 인자). 자리가 서로 다르면 거절. 결과에 갈래별 정보를 붙임.
   - 시험: 탐침 객체로 OBJECT_MATCH, 망가뜨린 사본(메서드 바이트, `__class` 의 한 낱말, 모듈 이름, 재배치 자리의 값, 리터럴 칸)은 DIFF/거절, 모듈이 다른 클래스로는 짝짓지 않음, 작은 엔디언 객체는 거절.
2. **`10_tools/reconstruction/m6_sparc_lkp.py`**(+시험; §1048 `m5_sparc_dfsp.py` 꼴): `stage`(= `m3p1049-stage` + 07 의 세 `.m` 을 `src/driverkit/libDriver/Kernel/` 에 바이트째), `cmd`, `compare`.
   - 명령: x86 표(`l2_build_forms-s6p398.tsv`)의 세 행 `argv` 에서 `-arch i386` → `-arch sparc`, 출력 이름만 바꿈, `RUNIN src/src/driverkit/libDriver`. 최적화는 **`-O2`(SPARC 커널 꼴, D183)와 `-O3`(x86 libDriver 꼴) 둘 다** 컴파일해 어느 쪽이 맞는지 봄(6 객체). 각 객체에 `-M` 줄도 둠(머리 출처 확인).
   - 판정(객체마다): 빅엔디언 SPARC `MH_OBJECT`; 명령 성공·오류 출력 없음; `-M` 의 머리가 모두 스테이지 매니페스트에 있음; 모듈 이름과 클래스·카테고리 집합이 원본 모듈과 같음; 메서드(선택자·형식)가 원본 모듈과 같음; 각 `__OBJC` 절의 크기가 짝지은 기록에 맞음; `__bss`·COMMON 이 있으면 따로 적음; `objc_sparc_place.compare` 가 OBJECT_MATCH(`object_reasons` 없음; `__text` 는 메서드로 한 차이, `__OBJC` 기록 절은 기록으로, 나머지는 추론·내용 확인); 객체가 절에 정의하는 밖의 이름이 원본에 한 번씩 있고 놓인 주소가 같음; `.objc_class_name_*` 절대 기호는 객체와 원본 모두 값 0 인지 따로 봄; 부르는 이름과 밖의 재배치 대상이 원본에 있음. supported = 이 모두.
3. 실행 `m6p1051-sparc-p01`(지문 앞뒤 = §1018; 한 변형이라도 실패하면 `collect` 가 전체를 거절하므로 그때는 다시 계획), 기록 `09_validation/reconstruction/m6-sparc-locks-1051-20261221.json`(같은 실행 결과로 `compare` 를 두 번 돌려 바이트째 같음).

### 1051.3 예측
- x86 과 같은 글·꼴이므로 셋 모두 어느 한 최적화 수준에서 supported 일 것이라는 가설입니다(어느 쪽인지는 예측하지 않음). 맞지 않으면 그 차이를 기록하고 07 은 그대로 둡니다.
- 도구 시험 통과, 앞 도구 해시 불변.

### 1051.4 검증
- 독립 검증 `scratch/p1051/verify1051.py`(프로젝트 도구 없이): 객체의 `__OBJC` 기록과 원본 기록을 스스로 걸어 짝짓고, 메서드 기호로 `__text` 자리를 스스로 정하고, 재배치 자리 밖의 바이트를 스스로 맞대고, 재배치 자리의 값도 스스로 다시 셈(밖 기호·지역 절, 리터럴 칸은 가리키는 내용으로), 모듈 이름을 봄. 앞 검증기 `verify1050.py`(예측한 BAD: "D388 last" 를 포함한 계획 줄, git → 10/12).

### 1051.5 하지 않는 것
07 반영(supported 이면 다음 계획에서 사용자 결정), 절대 경로 모듈, 실기 링크, 앞 도구 수정, 커밋.

### 1051.6 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 5)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| `placements_from_methods` 는 그대로 쓸 수 있으나 원본 메서드를 모듈로 좁히지 않음; 결과 절과 메서드 집합을 확인할 것 | `l1_compare.py` 437–464 행(이 세션에서 읽음: 열쇠 `(owner, category, kind, selector)`, 모듈 없음) | ✅ 채택(1051.2 의 1) |
| 원본 `__OBJC` 절 형식: 5 = `__message_refs`·`__cls_refs`, 2 = 이름 셋, 0 = 나머지 | python(`macho_obj`, 이 세션) 같은 값 | ✅ 사실(1051.1) |
| 클래스·메타클래스의 프로토콜 목록이 `__cat_cls_meth` 에 있어 그 사슬을 걸어야 함 | python: 셋의 +36 낱말 0xf0140100·0xf014010c·0xf0140118, 자리 `__cat_cls_meth` | ✅ 채택(1051.1·1051.2) |
| `compare` 의 넷째 자리 인자는 `ranges`; `by_symbol=` 로 줄 것 | `l1_sparc.py` 202 행 `def compare(img, objpath, placements, ranges=None, by_symbol=())` | ✅ 채택 |
| 원본에 `.objc_class_name_*` 밖 절대 기호가 값 0 으로 있음 | python: 셋 모두 `ABS`, 값 0, 밖 | ✅ 채택(판정에 따로 넣음) |
| 판정 보강: MH_OBJECT·빅엔디언, 정의 집합, 선택자·형식, 기록 크기, 밖 이름의 주소, 재배치 대상; 검증기는 재배치 자리 값도 다시 셈 | 설계 의견; `l1_sparc` 의 빈 `object_reasons` 가 리터럴 절의 참조되지 않은 내용을 보지 않는다는 말은 `l1_sparc.py` 231–235 행(리터럴은 참조로만 확인)과 맞음 | ✅ 채택(1051.2·1051.4) |
| `-M` 은 `RUNIN` 에서도 되고 `EXPECT` 는 기본 이름 | `kr_run.py` 108–128 행(이 세션에서 읽음: `RUNIN` 은 낱말 규칙만 같음); 명령 파일은 만든 뒤 `kr_run.parse_cmdfile` 로 확인 | ⚖️ 만든 뒤 제가 확인 |
| 인용 고침: `objc_meta.py` 76–87, 보관 1452 은 `NXSpinLock` 만, 나머지 둘은 1460–1461 과 표 213–215 | 그 줄들을 열어 봄 | ✅ 채택(고침) |
| "두 번 같음" 은 같은 실행 결과로 `compare` 를 두 번이라는 뜻을 적을 것 | 제 뜻이 그것 | ✅ 채택(문구) |

### 1051.7 결과(2026-12-21)
- 실행 `m6p1051-sparc-p01`(스테이지 `m6p1051-p01-stage` 958 = `m3p1049-stage` 955 + 07 의 세 `.m` 바이트째): 명령 12(`RUNIN`, `-M` 6 + 컴파일 6) 모두 상태 0, 오류 출력 모두 빈 것, 지문 앞 = 뒤 = §1018 기준.
- 기록 `09_validation/reconstruction/m6-sparc-locks-1051-20261221.json`(95600a84; 같은 실행 결과로 `compare` 를 두 번 돌려 바이트째 같음). **셋 × `-O2`·`-O3` 여섯 객체 모두 supported**: `objc_sparc_place.compare` OBJECT_MATCH(이유 없음), 메서드 4·8·4 모두 MATCH, 기록 짝 10, `__OBJC` 보통 절 아홉 + `__text` 를 놓음, 리터럴 절 다섯은 참조로 내용 확인; 모듈 이름 `Kernel/<이름>.m`; 머리(`-M`) 34·40·34 개 모두 스테이지 안; 클래스 이름 표지 `.objc_class_name_<이름>` 은 객체·원본 모두 값 0 의 밖 절대 기호; 부르는 이름 8·16·10 이 원본에 한 번씩, 밖 재배치 대상은 그 부분집합; zero-fill·COMMON 없음; 절에 정의한 밖 이름은 없음(그 검사는 빈 것).
- **`-O2` 와 `-O3` 의 절 바이트는 셋 모두 같습니다**(다른 것은 디버그 기호 차례뿐). 따라서 바이트는 최적화 수준을 가르지 못합니다.
- 원본 자리(python): `__text` 가 `0xf00c9ca4`(252 B)·`0xf00c9da0`(512 B)·`0xf00c9fa0`(224 B) 로 `NXSpinLock` → `NXConditionLock` → `NXLock` 차례로 이어집니다.
- 도구: 새 `objc_sparc_place.py`(+시험 10 OK)·`m6_sparc_lkp.py`(+시험 6 OK). 앞 도구(`objc_place`·`objc_meta`·`objc_meta_sparc`·`l1_sparc`·`l1_compare`·`sparc_reloc`·`macho_obj`·`kr_run`·`m5_sparc_probe`)는 HEAD 와 같습니다. 07 불변.
- 확인한 사실: §1050 이 쓴 x86 원본 `03_original/x86/binaries/mach_kernel` 은 x86 재구성 도구(`l2_*.py`)가 쓰는 원본이고(모듈 접두 `mk-183.34.4`), `03_original/x86-mk-183.34/` 는 계획 410 의 4.2J 설치 조각이라 다른 파일입니다. §1050 은 맞는 쪽을 썼습니다.
- 검증: 독립 검증 `scratch/p1051/verify1051.py`(프로젝트 도구 없이 Mach-O·재배치를 스스로 읽어 객체마다 재배치 49·76·51 개를 다시 셈) 14/14(문서 전 12/14: 계획 절과 git, 예측대로). 망가뜨린 사본 둘(메서드 바이트, 메타클래스 이름 칸)은 그 검증이 잡음(임시 폴더는 지움). 앞 검증기 `verify1050.py` 예측 10/12(“D388 last” 가 든 계획 검사와 git).
- **내 잘못**: (1) 실기 실행 스크립트를 처음 부를 때 스테이지 이름(`ST`)을 빠뜨려 "NO STAGE" 로 멈췄습니다(실행 전에 멈춰 실행 번호는 쓰이지 않음). (2) `verify1051` 의 시험 검사가 "파일 끝이 OK" 를 요구해, 표준 출력이 뒤에 붙은 `_t_lkp.out` 에서 BAD 가 났습니다(시험은 통과; 검사를 "Ran N tests 다음 줄 OK, FAILED 없음" 으로 고침). (3) `test_m6_sparc_lkp` 에 자기 자신과 견주는 뜻 없는 단언을 한 줄 썼다가 돌리기 전에 지웠습니다. (4) `m4_sparc_ntadopt.integrity` 가 `RUN` 줄만 세어 `RUNIN` 실행에 맞지 않는 것을 쓰기 전에 보고, 같은 검사를 `RUNIN` 도 세도록 새 도구 안에 두었습니다.
- **다음 제안(사용자 결정)**: §1052 = 셋을 SPARC 빌드에 넣기(07 글은 x86 것 그대로라 07 의 글은 바꾸지 않고, `stage_sparc` 와 SPARC 컴파일 줄에 `RUNIN src/src/driverkit/libDriver` 꼴을 더함). 바이트가 최적화 수준을 가르지 못하므로 `-O2`(SPARC 커널 규칙 D183)와 `-O3`(x86 libDriver 꼴) 가운데 고르는 것은 사용자 결정입니다.

## 1052. SPARC-M6-2 — D390: §1051 의 락 셋을 SPARC 빌드에 넣기(`-O2`; 코딩 전 계획, 2026-12-21; 07 불변, 실기는 컴파일만)

### 1052.1 사실(python; `scratch/p1052/facts1052.py` → `_facts.out`)
- 07 의 `src/driverkit/libDriver/Kernel/NXSpinLock.m`(2803b299…)·`NXConditionLock.m`(14c148b6…)·`NXLock.m`(cb6a86ff…)는 x86 글 그대로이고, §1051 에서 그대로 SPARC 로 컴파일해 OBJECT_MATCH 였습니다(기록 95600a84). 07 의 `common`·`sparc` 덮어쓰기에 이 경로는 없습니다.
- SPARC 스테이지는 `BASE`(x86 G1X 묶음 스테이지 `m3p809-stage`) 위에 07 의 `common`·`sparc` 덮어쓰기를 얹어 만듭니다(`stage_sparc.cmd_stage`, `overlay_kind`). 07 본 트리의 파일을 더할 길은 없고, `m3p1049-stage`(955 파일, 매니페스트 376445e3…)의 libDriver 글은 `.c` 셋뿐입니다.
- 지금의 SPARC 실행 `m3p1049-cc`(명령 파일 76040b75…): RUN 624·RUNIN 0·EXPECT 313. x86 L2 번호(`06_reconstruction/sparc-text-objects.tsv`)는 `NXSpinLock` 212·`NXConditionLock` 213·`NXLock` 214.
- 313 객체 + §1051 의 `-O2` 객체 셋: 두 번 정의된 이름 없음; 셋이 정의하는 밖 이름은 `.objc_class_name_<이름>` 셋(절대 기호)뿐이고 313 과 겹치지 않음; 정의 없는 이름 202 → 206(공통 기호를 정의로 침), 357 → 361(치지 않음), 빠지는 이름 없음, 새 이름 넷 `.objc_class_name_Object`·`.objc_class_name_Protocol`·`_objc_msgSend`·`_objc_msgSendSuper`(M6 의 ObjC 실행 환경 몫으로 보이나 확인은 하지 않음); 셋에 공통 기호·`__bss` 없음, `__bss` 객체 39 그대로; 313 가운데 셋의 이름을 부르는 객체 없음.
- §1051 객체에는 실행 경로가 들어 있지 않습니다(디버그 기호의 원천 이름은 `Kernel/<이름>.m`). 실행 번호가 들어가는 것은 `-M` 출력(`-I@R/…` 의 절대 경로)뿐입니다. **(틀림 — 1052.7 의 내 잘못 (1): `NXSpinLock` 3·`NXConditionLock` 5 개의 디버그 기호 이름에 `@R/src/src/mach/sparc/simple_lock.h` 의 절대 경로가 들어 있음)**
- 관문 묶음(§1049): 약 1.5 분, 약 1 GB(`08_build/artifacts/m3p1049/gates`). `/mnt/USERS` 여유 4.5 GB.

### 1052.2 도구
1. `10_tools/reconstruction/stage_sparc.py --plan 1052`:
   - 새 표 `MAIN_07 = {경로: 첫 계획}`: 07 본 트리 파일을 SPARC 스테이지에 더함(`07_kernel/<경로>` 를 바이트째 복사; 첫 계획으로 먼저 거르고, 그 경로가 스테이지에 없어야 하고 `common`·`sparc` 덮어쓰기 뿌리에도(건너뛸 파일이라도) 없어야 함; 디스크·매니페스트 대조 전에 넣고 added 로 셈 — added 는 x86 BASE 에 대한 누적이라 73 → 76, replaced 76 그대로). 첫 항목 셋(1052). `PLAN < 1052` 의 동작은 바꾸지 않음.
   - `PS1052`(세 글 해시 고정), `STAGE_1049`(+ 매니페스트 해시), `precheck_1052`(스테이지 = `m3p1049-stage` 의 경로 + 셋; 다른 파일 내용은 모두 같음(경로 집합과 물려받은 항목은 단언); 파일마다 더해짐·고정 해시·출처 `07_kernel/<경로>` 이고 07 본 파일과 바이트째 같음·덮어쓰기 없음의 네 항목 → 12 항목), 고르기 줄 `ts`·`pre`, PLAN 목록, 머리글.
   - 관문 `sparc1049`: 지금 트리에서 `--plan 1049` 스테이지를 다시 만들어 `m3p1049-stage` 매니페스트와 견줌(07 이 §1049 뒤로 바뀌지 않았으므로 되돌린 나무가 필요 없음). 다른 관문보다 먼저(되돌린 나무로 옮기기 전에, 작업 폴더는 처음 cwd 기준 절대 경로로, 스테이지는 하위 프로세스로) 돌림. 관문 100 = §1049 의 99 + `sparc1049`.
   - 시험 `test_precheck_1052`(`test_precheck_1049` 꼴; 한 바이트 바꿈·출처·빠짐·다른 파일·더 있는 파일·빠진 파일·고정 매니페스트를 거절).
2. 새 반영 도구 `m6_sparc_lkadopt.py`(+시험; 이름 비어 있음 확인):
   - `cmd`: 실행 `m3p1052-cc` = `m3p1049-cc` 의 RUN 624 줄(출력 접두 `V1049__` → `V1052__` 만) + §1051 `m6p1051-sparc-p01.cmd` 의 `-O2` `RUNIN` 6 줄(출력 `P1051p01__<u>_O2.o` → `V1052__L2_<212·213·214>__<u>.o` 만). EXPECT 316. 스테이지 `m3p1052-stage`.
   - `compare RECORD` 의 받아들임 조건(모두): 세 07 글이 고정 해시이고 `PS1052`·`MAIN_07` 과 맞고 덮어쓰기 없음; §1051 기록·두 명령 파일(`m3p1049-cc.cmd`·`m6p1051-sparc-p01.cmd`)·원본 SPARC 커널이 고정(SHA-256 전체)이고 여섯 모두 supported; 도구 지문이 실행 앞뒤와 §1018 과 같음; 스테이지 매니페스트(958 파일·replaced 76·added 76·precheck 12 모두 참, 시험 스테이지 `m3p1049-stage` 고정)와 그 내용이 §1051 시험 스테이지 `m6p1051-p01-stage` 와 파일째 같음; 관문 100 = §1049 관문 이름 + `sparc1049`, 모두 참; 실행 무결성(RUNIN 도 셈; 명령 630·EXPECT 316, 상태 줄이 00…629 차례 그대로); 앞 313 객체와 로그가 `m3p1049-cc` 와 파일째 같음; 셋의 객체가 §1051 `-O2` 객체와 파일째 같고(기록의 해시), 오류 출력은 비고, `-M` 출력은 실행 폴더 접두 전체를 바꾸면 §1051 과 같고 대상 이름·첫 원천 이름이 맞고 그 머리가 모두 스테이지 안에 있음; 셋이 `objc_sparc_place.compare` 로 다시 OBJECT_MATCH, 모듈 이름이 원본과 같음; 두 번 정의 없음, 정의 없는 이름 202 → 206·357 → 361(새 넷, 빠짐 없음, 목록 고정), 셋에 공통 기호 없음; `__bss` 객체 39 가 이름까지 그대로; 07 문서(PROVENANCE·MODIFICATIONS·README)가 §1049 기록의 해시와 같음.
   - 장부: M4 871·M5 그대로. 새 무리 "M6 ObjC 모듈": 73 가운데 OBJECT_MATCH 3(`Kernel/NXSpinLock.m`·`Kernel/NXConditionLock.m`·`Kernel/NXLock.m`), 남음 70.
3. 실기 실행 `m3p1052-cc`(스크립트 `scratch/p1052/run1052.sh` = §1051 꼴, `ST=08_build/runs/tools/m3p1052-stage`, 지문 `08_build/artifacts/m6p1052/full-tools-*.txt`), 기록 `09_validation/reconstruction/m6-sparc-locks-adopt-1052-20261221.json`(`compare` 두 번, 바이트째 같음).

### 1052.3 회귀와 검증
1. 07 이 바뀌지 않으므로 앞 기록의 대상(07 글·문서)은 그대로입니다. 바뀌는 것은 `stage_sparc.py` 하나이므로: (가) 관문 100(앞 계획들의 스테이지를 새 `stage_sparc.py` 로 다시 만들어 견줌)이 모두 참, (나) 지금 트리에서 §1049 반영 비교(`m5_sparc_dfsadopt.py compare`)를 다시 돌려 기록(80159a00)과 도구 칸의 `stage_sparc.py` 해시 밖이 같음, (다) `test_stage_sparc.py` 전부와 새 도구 시험·§1051 도구 시험. **(고침 — 1052.7 의 내 잘못 (2): 옛 시험은 지금 트리에서 통과할 수 없으므로 §1049 꼴의 되돌린 나무에서 돌림)**
2. 독립 검증 `scratch/p1052/verify1052.py`(프로젝트 도구 없이; 객체 파일·이름·스테이지 파일을 스스로 셈) + 앞 검증기 `verify1051.py`(예측한 BAD: 계획 검사 줄(D389 마지막이 아님), git → 12/14).

### 1052.4 예측
- 630 명령 상태 0, 앞 313 과 셋이 파일째 같고 받아들여짐. 관문 100 모두 참. §1049 비교 다시 돌림은 `stage_sparc.py` 해시만 다름.

### 1052.5 하지 않는 것
07 글·문서 변경(셋은 이미 07 본 트리의 x86 파일), 절대 경로 모듈·실기 링크, 다른 ObjC 모듈, 링크·부팅, 커밋. 최적화 수준은 바이트가 가르지 못하므로 사용자 결정(D390)으로 `-O2` 를 씁니다.

### 1052.6 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 5)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| `MAIN_07` 복사는 덮어쓰기 고리 뒤면 안전; 첫 계획으로 먼저 거르고, 덮어쓰기 뿌리에 있으면(건너뛸 것이라도) 거절; added 는 BASE 누적이라 73 → 76 | `stage_sparc.py` 2595–2625 행 `cmd_stage`(이 세션에서 읽음: 덮어쓰기 고리 뒤에 디스크·매니페스트 대조), `m5_sparc_dfsadopt.py` 41 행 `STAGE_N = (955, 76, 73, 16)` | ✅ 채택(1052.2) |
| 07 은 §1049 도구 커밋 `613164778` 뒤로 바뀌지 않음; 관문 99 + `sparc1049` = 100; 새 관문은 첫 chdir 전에 | `git diff 613164778 HEAD -- 07_kernel` 0 줄; `08_build/artifacts/m3p1049/gates/gates.json` plan 1049·99 개·모두 참; `cmd_gates` 4313–4321 행(1049 블록이 먼저 chdir) | ✅ 채택 |
| `RUN`·`RUNIN` 은 한 목록에 차례대로 들고 로그·상태 번호를 함께 씀 → 새 줄은 624–629 | `kr_run.py` 108–128 행(`runs.append(['RUNIN', d] + words[2:])`), 246–252 행(`n = '%02d' % i`, 같은 상태 파일) | ✅ 채택(상태 줄 차례 검사) |
| `NT.runs_of` 는 `RUNIN` 을 빼므로 §1051 꼴 무결성을 쓸 것; `-M` 은 실행 폴더 접두 전체를 바꿔 견줄 것 | §1051 에서 같은 것을 보고 `m6_sparc_lkp.integrity` 를 둠(이 세션); `_log/00.out` 의 접두 `/ndrv/openstep-kernel-remade/08_build/runs/m6p1051-sparc-p01/src/`(이 세션에서 봄) | ✅ 채택 |
| 회귀는 관문·§1049 비교·시험이면 충분; §1051 기록의 도구 칸에는 `stage_sparc.py` 가 없음 | §1051 `compare` 의 `tools` 목록(이 세션에서 씀: `stage_sparc.py` 없음) | ✅ 사실 |
| 수(958·76·76·630·316·70)가 맞음; `__bss` 는 이름까지, 두 명령 파일·원본 고정, 스테이지 지도를 §1051 시험 스테이지와 견줄 것 | 수는 아래 도구가 python 으로 다시 셈; 지도 견줌은 1052.2 에 이미 있고 고정 항목을 더함 | ✅ 채택 |
| `verify1051` 12/14 예측 | 계획 검사(D389 마지막)·git 둘이 BAD 가 됨(검증기 본문을 이 세션에서 씀) | ✅ 사실 |

### 1052.7 결과(2026-12-21)
- 스테이지 `m3p1052-stage`(`stage_sparc.py --plan 1052`): 958 파일·replaced 76·added 76·precheck 12/12 모두 참, 매니페스트 112116c6; 내용이 §1051 시험 스테이지 `m6p1051-p01-stage` 와 파일째 같음. `stage_sparc.py` abe5086e·`test_stage_sparc.py` e1f4ae04(HEAD 에 견주어 바뀐 줄은 `ts`·`pre` 고르기 줄과 PLAN 목록 셋뿐, 나머지는 더한 줄).
- 관문 `08_build/artifacts/m3p1052/gates`(약 51 초, 약 1 GB; gates.json 26d427ec): 100 모두 참 = §1049 의 99 + `sparc1049`(지금 트리에서 다시 만든 `--plan 1049` 스테이지 955 파일, 매니페스트가 `m3p1049-stage` 와 파일째 같음). §1049 관문과 값이 다른 것은 `g1` 의 `stage` 칸(그 관문이 만드는 스테이지 이름 `m3p1049-g1x-stage` → `m3p1052-g1x-stage`)뿐.
- 실행 `m3p1052-cc`(명령 파일 5e32a2c4 = RUN 624 + RUNIN 6, EXPECT 316; `m6_sparc_lkadopt.py cmd`): 630 명령 모두 상태 0, 지문 앞 = 뒤 = §1018 기준.
- 기록 `09_validation/reconstruction/m6-sparc-locks-adopt-1052-20261221.json`(2e6c81e3; `compare` 를 두 번(a3·a4) 돌려 바이트째 같음) **받아들임**: 앞 313 객체와 로그가 `m3p1049-cc` 와 파일째 같음; 셋이 `objc_sparc_place.compare` 로 OBJECT_MATCH(메서드 4·8·4 모두 MATCH, 모듈 이름 `Kernel/<이름>.m`), 머리 34·40·34 모두 스테이지 안, `-M` 출력은 실행 폴더 접두를 바꾸면 §1051 과 같음, 오류 출력 빈 것; 셋의 객체(a1f2f69b·71fbb746·433f595e)는 §1051 `-O2` 객체와 머리·절(바이트·재배치)·기호 칸 모두 같고, 다른 것은 디버그 기호 이름 속 실행 폴더(3·5·0 개)뿐(`NXLock` 은 파일째 같음); 두 번 정의 없음, 정의 없는 이름 202 → 206·357 → 361(새 넷 그대로, 빠짐 없음); `__bss` 객체 39 이름까지 그대로; 07 문서가 §1049 기록 해시와 같음.
- 장부: M4 871(OM 735 + CBI 136)·M5 그대로. **M6 ObjC 모듈: 73 가운데 OBJECT_MATCH 3(`Kernel/NXSpinLock.m`·`Kernel/NXConditionLock.m`·`Kernel/NXLock.m`), 남음 70.** 07 불변.
- 도구: 새 `m6_sparc_lkadopt.py`(092f579b) + `test_m6_sparc_lkadopt.py`(2c4aed5b, 시험 5 OK). 앞 도구는 HEAD 와 같음.
- 회귀: (가) 관문 100 모두 참; (나) 지금 트리에서 §1049 반영 비교 `m5_sparc_dfsadopt.py compare` 를 다시 돌려 기록(80159a00)과 견줌 → 다른 칸은 `tools` 의 `stage_sparc.py` 해시 하나뿐(예측대로); (다) 되돌린 나무 아홉(`scratch/p1052/make_trees.sh`; 07 은 §1049 의 같은 나무와 파일째 같음)에서 시험 출력 34 개 모두 OK(`scratch/p1052/tests.sh` → `_tests.out`; 나무 1020 의 `test_stage_sparc` 101(앞 계획 precheck 여덟을 뺌), 각 계획 나무의 precheck 시험 1030·1032·1035·1037·1041·1044·1049·1052, M4·M5 도구 시험, §1051 도구 시험 둘, 새 도구 시험).
- 검증: 독립 검증 `scratch/p1052/verify1052.py`(프로젝트 도구 없이; Mach-O 는 `verify1051` 의 MO 를 ast 로 가져와 날 nlist 까지 견줌, 이름은 316 객체를 스스로 셈) 문서 전 13/15(계획 절과 git, 예측대로) → 문서 뒤 15/15 예측. 앞 검증기 `verify1051.py` 예측 12/14(계획 검사(D389 마지막 아님)와 git).
- **내 잘못**: (1) 1052.1 의 "§1051 객체에는 실행 경로가 없다" 는 틀렸습니다. `src/mach/sparc/simple_lock.h` 를 `-I@R/…` 절대 경로로 찾아 그 디버그 기호 이름에 실행 폴더가 들어갑니다(`NXSpinLock` 3·`NXConditionLock` 5·`NXLock` 0 개). 그래서 첫 `compare`(a1·a2, 기록 아님)는 "§1051 객체와 파일째 같음" 조건에서 둘이 떨어져 받아들이지 않았고, 그 조건을 "머리·절·모든 기호 칸이 같고 기호 이름 속 실행 폴더만 다름(그 수도 같음)" 으로 고쳤습니다(고치기 전 도구는 `scratch/p1052/m6_sparc_lkadopt.py.v1`). 절 바이트는 처음부터 같았습니다. (2) 1052.3 (다) 에 "`test_stage_sparc.py` 전부를 지금 트리에서" 라고 썼으나, 옛 시험 15 개는 07 이 뒤에 바뀌어(§1020 주의문 등) 지금 트리에서는 통과할 수 없습니다(그 출력은 `_t_stage-livetree-wrongmethod.out` 으로 남김). §1049 꼴의 되돌린 나무에서 돌렸습니다. (3) 디스크 여유가 4.5 GB → 2.9 GB 로 줄었습니다(관문 약 1 GB, 되돌린 나무 약 230 MB).
- **다음 제안(사용자 결정)**: M6 의 다음 묶음을 고르는 읽기 전용 조사(남은 상대 이름 ObjC 모듈 47 = x86 짝 있음 44 + 없음 3; 짝 있는 것부터), 또는 절대 경로 이름 모듈 23 을 위한 실기 링크(사용자 작업). 오래된 관문 폴더 `m3p1041`·`m3p1044`(각 약 1 GB) 정리는 사용자 확인 뒤에.

## 1053. SPARC-M6-3 — D391: 다음 M6 묶음을 고르는 읽기 전용 조사(코딩 전 계획, 2026-12-21; 07·도구 불변, 실기 없음)

### 1053.1 사실(python; `scratch/p1053/facts1053.py` → `_facts.out`)
- §1045 기록의 M6 구멍 일곱(2·3·6·7·8·9·10)에 §931 항목 1,604 개가 들고, 항목의 `bytes`(다음 항목까지의 채움 포함) 합은 236,744 B 로 구멍 합과 같습니다(`gap` 칸까지 더한 첫 셈 241,210 은 두 번 센 잘못). 항목의 M2 객체 행(`owner`)은 122 개.
- §1052 로 놓인 락 셋은 행 `sparc-414`·`415`·`416` 입니다. 그 바로 뒤 다섯 행 `sparc-417`(`Kernel/generalFuncsPrivate.m`, 1,032 B)·`418`(`IOBufDevice.m`, 504 B)·`419`(`IONetwork.m`, 920 B)·`420`(`IONetbufQueue.m`, 368 B)·`421`(`devswAndVfssw.m`, 1,548 B)는 이어진 [0xf00ca080, 0xf00cb194) 4,372 B 이고, 키는 행마다 07 libDriver 파일 하나. 항목은 `sparc-417` 의 `_IOVmTaskForBuf`(0xf00ca358, unconfirmed) 하나 밖이 confirmed 입니다(**고침 — 처음에 "항목 모두 confirmed" 로 쓴 것은 제 잘못; codex 지적 1053.7**).
- 다섯의 x86 표 줄(`l2_build_forms-s6p398.tsv`)은 `NXLock.m` 줄과 출력 이름 밖이 같습니다(더한 `-D`/`-U` 없음, RUNIN `src/src/driverkit/libDriver`). x86 등급: 넷 A, `generalFuncsPrivate` P(계획 398 때의 등급이며 지금 x86 커널은 원본과 바이트째 같음). 07 글에 `i386`·`ppc`·`hppa`·`sparc`·`m68k`·`EISA`·`PCI` 가 든 전처리 줄 없음. 07 의 `common`·`sparc` 덮어쓰기에 이 경로들은 없음.
- ObjC 모듈 차례는 x86 과 SPARC 가 같습니다(`NXLock` → `generalFuncsPrivate` → `IOBufDevice` → `IONetwork` → `IONetbufQueue` → `IOEthernet`). `devswAndVfssw.m` 은 두 커널 모두 모듈 기록이 없습니다(`@implementation` 없음). `generalFuncsPrivate.m` 은 모듈 기록이 있으나 클래스·메서드가 없습니다(C 함수 19 항목, 이름 있는 것 18).
- **머리 파일(1053.7 에서 확인)**: 다섯의 직접 `#import` 을 SPARC 컴파일 줄(`m3p1052-cc.cmd` 631 행)의 `-I` 뿌리로 `m3p1052-stage` 에서 찾으면 `driverkit/kernelDriver.h`·`driverkit/IOBufDevice.h`·`driverkit/IONetwork.h`·`driverkit/IONetbufQueue.h` 넷이 없습니다(`devswAndVfssw.m` 의 직접 머리는 모두 있음). 넷은 07 의 SDK 머리(`07_kernel/nextdev/driverkit/`, `IOBufDevice.h` 는 `nextdev_private/driverkit/`; 둘 다 git 밖)에 있고, x86 L2 스테이지(`08_build/runs/s6l4-g2ba/src/components/driverkit-1/driverkit/`)에는 들어 있었습니다. SPARC 스테이지의 `components/driverkit-1/driverkit/` 은 x86 G1X 바탕이 쓴 머리만 가집니다.
- **판정 도구(1053.7 에서 확인)**: 메서드가 0 인 모듈(`generalFuncsPrivate.m`)은 `l1_compare.placements_from_methods` 가 `placed=False` 를 돌려(`l1_compare.py` 459 행) `objc_sparc_place.compare` 가 NOT_MATCH 를 냅니다. 이런 모듈과 모듈 기록이 없는 파일(`devswAndVfssw.m`)은 `l1_sparc` 기호 배치(+ 모듈 기록 따로 확인)가 필요합니다.
- 뒤의 행들은 x86 줄에 `-DMACH_USER_API`·`-UKERNEL_PRIVATE` 가 더해지거나(예: `IOEthernet`·`IOSCSIController`·오디오 무리) 07 글에 아키텍처 전처리 줄이 있습니다(예: `IODirectDevice`·`IODiskPartition`·`IOEthernetDebugger`·`AudioChannel`).

### 1053.2 조사(새 스크립트 `scratch/p1053/survey1053.py`; 프로젝트 도구는 쓰기만)
- 입력 고정(SHA-256): 원본 SPARC·x86 커널, §931·§1045·§1050·§1052 기록, x86 표, `m3p1052-stage` 매니페스트.
- M6 구멍의 M2 행마다: 구멍 번호, 첫 항목·끝(바이트 합), 항목 수·verdict 셈, 키 셈, 이름 없는 항목 수, 메서드 이름(`-[`·`+[`) 항목 수와 그 밖 항목 수; 키가 07 의 `.m`/`.c` 하나면 그 파일의 존재·줄 수·SHA, 덮어쓰기 유무, 아키텍처 전처리 줄(위 낱말, 전처리 줄만), x86 표 줄의 등급·RUNIN·`NXLock` 줄과의 깃발 차이; 원본 ObjC 모듈(이름·차례·클래스·범주·메서드, 범주가 다른 모듈의 클래스인지); 놓인 객체(§1052 실행의 316)와 겹침 없음.
- 직접 머리 찾기: 07 글의 `#import`/`#include` 를 SPARC 컴파일 줄의 `-I` 뿌리(`@R/src/` = 스테이지 뿌리; 따옴표 꼴은 파일의 폴더 먼저)로 `m3p1052-stage` 에서 찾고, 없는 것은 07 `nextdev`·`nextdev_private` 에 같은 상대 경로가 있는지 적음(전이 닫힘은 셈하지 않음 — 탐침의 `-M` 이 정함).
- 판정 갈래: 원본 모듈의 메서드가 있으면 `objc_sparc_place`, 메서드 0 의 모듈이나 모듈 없음은 `l1_sparc` 기호 배치(도구 공백으로 적음).
- 고정 규칙(돌리기 전) — 등급: **R0** = 키가 `driverkit/libDriver/` 의 07 파일 하나, 깃발 차이 없음, 아키텍처 줄 없음, 덮어쓰기 없음, 직접 머리 모두 스테이지에 있음; **R1** = R0 에서 직접 머리만 빠졌고 빠진 것이 모두 07 `nextdev`·`nextdev_private` 에 있음(스테이지에 SDK 머리를 더하는 일이 필요); **B** = 그 밖(까닭을 적음). unconfirmed 항목 수는 등급을 바꾸지 않고 따로 적음(탐침이 정함). R0·R1 행이 이어진 묶음(원본 차례, 사이에 다른 행 없음)을 바이트와 함께 셈.
- 기록 `09_validation/reconstruction/sparc-m6-survey2-1053-20261221.json`(이름 비어 있음 확인).

### 1053.3 예측
- 122 행, 1,604 항목, 236,744 B. 락 셋 바로 뒤 다섯 행(4,372 B)은 `devswAndVfssw` 가 R0, 넷이 R1 로 한 묶음(R0·R1). 그 밖의 묶음도 나올 수 있음(예: `IODisplay`·`IOEventSource`).

### 1053.4 검증
- 독립 검증 `scratch/p1053/verify1053.py`(프로젝트 도구 없이 §931 항목·x86 표·07 글을 스스로 읽어 셈; 기록의 수와 묶음을 다시 얻음) + 앞 검증기 `verify1052.py`(예측한 BAD: 계획 검사 줄(D390 마지막 아님)·HEAD 대조 줄(§1052 가 커밋됨)·git → 12/15).

### 1053.5 하지 않는 것
컴파일·실기·07 변경·도구 변경·커밋. 행의 끝은 §931 항목에서 온 것이며 객체의 길이를 증명하지 않습니다(탐침이 정함).

### 1053.6 다음 제안(조사 뒤)
§1054 = 고른 묶음(예측대로면 다섯)을 07 글 그대로 `-O2` 로 SPARC 컴파일하는 탐침(§1051 꼴; R1 은 탐침 스테이지에 07 SDK 머리를 더함; ObjC 는 `objc_sparc_place`, 메서드 0·모듈 없음은 `l1_sparc` 기호 배치).

### 1053.7 codex 교차검토(코딩 전, 2026-12-21; gpt-6.2-sol·medium, 읽기 전용, 물음 5)와 제 확인

| codex 주장 | 내 확인 | 판정 |
|---|---|---|
| 항목 `bytes` 는 다음 항목까지(§919 틈 끝에서 자름)의 길이라 합이 236,744; `gap` 은 §919 틈 다섯의 번호(0–4)라 더하면 뜻 없음 | `scratch/p931/scope.py` 45–70 행(`gi` = 틈 번호, `b = min(end, GAPS[g][1])`); python: `gap` 값 집합 {0,1,2,3,4}, `bytes` 합 236,744 = 구멍 합 | ✅ 채택(1053.1 에 적음) |
| `sparc-417`…`421` 은 [0xf00ca080, 0xf00cb194) 에 이어지고 사이에 다른 행 없음; `sparc-417` 에 unconfirmed 하나(`_IOVmTaskForBuf` 0xf00ca358) | python 으로 다섯 행의 항목과 verdict 를 셈(unconfirmed 는 그 하나, 나머지 넷은 없음); 범위 합 4,372 | ✅ 채택(제 잘못을 1053.1 에서 고침) |
| 다섯의 x86 줄은 `NXLock.m` 줄과 입력·출력 밖이 같음; `generalFuncsPrivate` 의 뒤 x86 명령(`s6l4-g2ba/run.cmd` 65 행)도 같음 | python: 다섯 모두 파일 이름을 바꾸면 줄이 같음(RUNIN 같음); `s6l4-g2ba/run.cmd` 65 행을 열어 출력 밖이 TSV 줄과 같음(`-O3`). §404 링크 입력과 바이트째 같다는 부분은 확인하지 않음(계획에 쓰지 않음) | ⚖️ 부분 채택 |
| 넷의 직접 머리 `driverkit/kernelDriver.h`·`IOBufDevice.h`·`IONetwork.h`·`IONetbufQueue.h` 가 SPARC 스테이지에 없음; `devswAndVfssw.m` 의 직접 머리는 있음 | `m3p1052-cc.cmd` 631 행의 `-I` 뿌리; 스테이지에서 `find` 로 넷 없음, `driverkit/devsw.h`·`machkit/NXLock.h` 있음; 넷은 `07_kernel/nextdev(_private)/driverkit/` 와 `s6l4-g2ba/src/components/driverkit-1/driverkit/` 에 있음 | ✅ 채택(규칙에 머리 찾기와 R1 등급을 더함) |
| 메서드 0 모듈은 지금의 `objc_sparc_place.compare` 로 NOT_MATCH | `objc_sparc_place.py` 243–270 행(`if not minfo['placed']` → NOT_MATCH), `l1_compare.py` 457–464 행(`if n and …` 일 때만 `placed=True`) | ✅ 채택(판정 갈래를 더함) |
| `kern/sched.h` 는 스테이지에서 찾아지고 `machine/sched_param.h` 는 `STAT_TIME=1` 로 꺼진 갈래 | 확인하지 않음(직접 머리만 셈하는 조사에 쓰지 않고, 전이 닫힘은 탐침이 정함) | ⏭️ |
| `verify1052` 는 지금 12/15(HEAD 대조·D390 마지막·git) | 검사 15 개 가운데 HEAD·D390·git 상태를 보는 셋이 BAD 가 될 것을 검증기 본문(23–123 행)에서 확인; 실행은 조사 뒤 제가 다시 함 | ⚖️(실행 결과는 1053 결과에 적음) |

### 1053.8 결과(2026-12-21)
- 기록 `09_validation/reconstruction/sparc-m6-survey2-1053-20261221.json`(4de7a03d; `survey1053.py` 를 두 번 돌려 바이트째 같음). 실기·컴파일 없음, 07·도구 불변.
- M6 구멍 일곱: 행 122·항목 1,604·236,744 B(구멍 합과 같음). 등급: placed 3(988 B, §1052 의 락 셋)·**R0 1(1,548 B)·R1 11(28,184 B)**·B 107(206,024 B). B 의 까닭(행마다 여럿일 수 있음): 키가 07 파일 하나가 아님 46, x86 줄이 `NXLock.m` 과 다름 51, `driverkit/libDriver/` 밖 35, 아키텍처 줄 32, 빠진 머리가 07 SDK 머리에도 없음 2(`IODeviceDescription.m`: `driverkit/KernBus.h`·`KernDeviceDescription.h`, `EventInput.m`: `machdep/m88k/xpr.h`·`mon/mon_service.h`).
- R0·R1 이 이어진 묶음 다섯(합 29,732 B = R0 + R1): `IODisplay`+`EventDriver` 11,560 B; `EventIO`+`IOEventSource`+`KeyMap` 5,996 B; `SCSIDiskThread` 4,388 B(unconfirmed 1); **락 셋 바로 뒤 다섯 행 [0xf00ca080, 0xf00cb194) 4,372 B**(`generalFuncsPrivate`·`IOBufDevice`·`IONetwork`·`IONetbufQueue` R1, `devswAndVfssw` R0; unconfirmed 1 = `_IOVmTaskForBuf`); `IOTokenRing` 3,416 B. 예측대로입니다.
- 주의: `EventDriver`·`EventIO` 가 찾지 못한 머리에 `bsd/dev/machine/ev_private.h` 가 있습니다. `machine/` 경로의 SDK 머리는 아키텍처를 고르는 길이라 SPARC 에서 무엇이 되는지는 이 조사로 정하지 않았습니다.
- 판정 갈래: 다섯 가운데 `IOBufDevice`·`IONetwork`·`IONetbufQueue` 는 `objc_sparc_place`, `generalFuncsPrivate`(모듈 기록 있음·메서드 0)·`devswAndVfssw`(모듈 기록 없음)는 `l1_sparc` 기호 배치 + 모듈 기록 확인이 필요합니다(도구 공백).
- 검증: 독립 검증 `scratch/p1053/verify1053.py`(프로젝트 도구 없이 §931 항목·x86 표·07 글·스테이지를 스스로 읽어 122 행의 등급을 제 규칙으로 다시 셈) 문서 전 6/8(계획 절과 git, 예측대로) → 문서 뒤 8/8 예측. 앞 검증기 `verify1052.py` 12/15(예측한 셋: HEAD 대조·D390 마지막·git).
- **내 잘못**: (1) 1053.1 에 다섯 행의 항목이 "모두 confirmed" 라고 썼으나 `sparc-417` 에 unconfirmed 하나가 있습니다(codex 지적, 고침). (2) 첫 셈 스크립트가 `bytes` 에 `gap`(틈 번호)을 더해 241,210 으로 두 번 셌습니다(계획 전에 알아채 고침). (3) 조사 스크립트의 까닭 이름 정리가 숫자를 모두 바꿔 "x86" 이 "xN" 으로 나왔습니다. 기록을 쓰기 전에 고쳤습니다(고치기 전 스크립트 `survey1053.py.v1`).
- **다음 제안(사용자 결정)**: §1054 = 락 셋 바로 뒤 다섯 행(4,372 B)을 07 글 그대로 `-O2` 로 SPARC 컴파일하는 탐침입니다. 탐침 스테이지에 07 SDK 머리 넷(`driverkit/kernelDriver.h`·`IONetwork.h`·`IONetbufQueue.h` 는 `07_kernel/nextdev/`, `IOBufDevice.h` 는 `nextdev_private/`)을 x86 L2 스테이지처럼 `components/driverkit-1/driverkit/` 에 더하고, 전이 머리는 `-M` 으로 확인합니다. 판정은 ObjC 셋 `objc_sparc_place`, 둘은 `l1_sparc` 기호 배치 + 모듈 기록 확인(새 탐침 도구 안).

## 1054. SPARC-M6-4 — D392: 락 셋 바로 뒤 다섯 행의 SPARC 탐침(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만)

### 1054.1 사실(python; `scratch/p1054/facts1054.py` → `_facts.out`)
- 대상(§1053 기록 4de7a03d): `sparc-417` `Kernel/generalFuncsPrivate.m`(0xf00ca080, 1,032 B)·`418` `IOBufDevice.m`(0xf00ca488, 504 B)·`419` `IONetwork.m`(0xf00ca680, 920 B)·`420` `IONetbufQueue.m`(0xf00caa18, 368 B)·`421` `devswAndVfssw.m`(0xf00cab88, 1,548 B). 07 글(07 본 트리, 덮어쓰기 없음)의 SHA: `d5516f77`·`8c666f49`·`ab43fab3`·`43bac88b`·`eb248702`.
- x86 실행 `s6l4-g2ba` 가 다섯을 컴파일했고(입력 목록의 다섯 `.m` 이 07 과 SHA 같음), 그 `-M` 출력(`out/_log` 62·10·40·06·60)의 머리를 `m3p1052-stage` 와 견주면 **없는 것은 열 개**뿐입니다: 다섯 `.m` 과 머리 다섯 `components/driverkit-1/driverkit/kernelDriver.h`(`generalFuncsPrivate`)·`IOBufDevice.h`·`IODirectDevice.h`(둘 다 `IOBufDevice`)·`IONetwork.h`·`IONetbufQueue.h`. 열 개 모두 x86 스테이지 파일과 07 파일(`07_kernel/nextdev/driverkit/`, `IOBufDevice.h` 는 `nextdev_private/driverkit/`, `.m` 은 `07_kernel/src/…`)의 바이트가 같습니다. 둘 다 git 밖이고 출처는 `07_kernel/PROVENANCE.tsv` 에 있습니다(SDK 사본·D030 authored).
- 스테이지에 있는 머리 가운데 x86 과 바이트가 다른 것은 SPARC 의 `machine/` 머리 등입니다(`generalFuncsPrivate` 7, `IOBufDevice` 6, 셋 0). x86 의 머리 닫힘은 i386 꼴이므로 SPARC 의 실제 닫힘은 탐침의 `-M` 이 정합니다.
- x86 표 줄(`l2_build_forms-s6p398.tsv`): 다섯 모두 `/bin/cc -arch i386 ` 으로 시작하고 ` -c Kernel/<이름>.m -o @R/stage/F__<이름>.o` 로 끝나며 `-O3` 하나, `-fwritable-strings` 없음. 등급 A 넷, `generalFuncsPrivate` P(계획 398 때).
- x86 객체: `IONetwork`·`IONetbufQueue` 는 `__text` 와 ObjC 절만, `IOBufDevice` 는 그 밖에 `__cstring` 25 B 와 COMMON `_master_cpu`(§1054.6 의 codex 지적; 처음 글은 `__cstring` 을 빠뜨렸음); `devswAndVfssw` 는 `__text` 1,093·`__data` 68 B 와 버퍼 COMMON 열; `generalFuncsPrivate` 는 `__text` 844·`__cstring` 25·`__bss` 16 B 와 COMMON 열셋(`_IOTask`·`_IOTask_kern` 과 버퍼 이름들), ObjC 절은 모듈·기호·문자열·참조뿐(클래스 없음).
- 판정 도구(§1053.7): `objc_sparc_place.compare` 는 메서드 0 의 모듈에 NOT_MATCH 를 냅니다. 앞 도구는 고치지 않습니다.

### 1054.2 도구(새 파일 `10_tools/reconstruction/m6_sparc_g2p.py` + 시험; 이름 비어 있음 확인)
- `stage NN`: `m3p1052-stage`(매니페스트 112116c6 고정) 사본 + 위 열 개(07 파일을 바이트째; 머리는 논리 경로 `components/driverkit-1/driverkit/<이름>`; 각 파일의 SHA 를 x86 `s6l4-g2ba` 입력 목록의 같은 경로 값과 견줘 고정). 968 파일. 스테이지 `08_build/runs/tools/m6p1054-pNN-stage`.
- `cmd NN`: 단위마다 `-M` 한 줄 + 컴파일 한 줄(`RUNIN src/src/driverkit/libDriver`; x86 표 줄에서 `-arch i386` → `-arch sparc`, `-O3` → `-O2`(D390), 출력 이름만 바꿈). 명령 10·EXPECT 5. 실행 `m6p1054-sparc-pNN`.
- `compare NN RECORD`: 단위마다
  - 무결성(`RUNIN` 도 셈; 상태 줄 차례), 오류 출력 빈 것, `-M` 의 머리가 모두 스테이지 안, 더한 머리 다섯 가운데 실제로 쓰인 것과 쓰이지 않은 것.
  - ObjC 셋: `objc_sparc_place.compare` → OBJECT_MATCH, 모듈 이름이 원본과 같음.
  - `generalFuncsPrivate`(원본 모듈 0xf01512f4, 클래스·범주·메서드 0): `objc_sparc_place.compare` 를 그대로 쓰고(기록 자리·기호 자리·충돌 검사·`by_symbol` 이 그 안에 있음), 그 이유 가운데 `methods: not placed` 한 줄만, 원본 모듈의 메서드가 0 이고 객체에 메서드 기호가 없을 때에 한해 빼고 봄. 기록 오류·자리 충돌·다른 이유는 그대로 실패. 모듈 이름은 `Kernel/generalFuncsPrivate.m` 이어야 함.
  - `devswAndVfssw`(원본 모듈 기록 없음): `l1_sparc.placements_from_image` + `l1_sparc.compare`(기호 배치, `by_symbol`). 비지 않은 `__OBJC` 절이 하나라도 있으면 OBJECT_MATCH 가 될 수 없음(빈 절은 진단으로만 적음).
  - 모든 단위: UNDF·COMMON 이름은 원본에 한 번씩 있어야 함(§1046 `m5_sparc_dfp` 꼴). COMMON 의 크기·정렬·주인과, 기호로만 놓인 `__bss`(`l1_sparc` 의 `placement-only`)는 확인하지 못한 것으로 따로 적음. 그래서 COMMON 이 있는 단위의 판정은 "OBJECT_MATCH(COMMON 할당은 확인 못 함)" 이고, `__bss` 가 있는 `generalFuncsPrivate` 는 "text+data supported, bss unverified" 꼴.
  - `__text` 자리가 위 행의 시작과 같음(다섯이 원본 차례대로 이어짐).
  - 판정: OBJECT_MATCH, 또는 "text+data supported, bss unverified"(§1002 꼴), 그 밖은 not supported 와 까닭.
- 실행 스크립트 `scratch/p1054/run1054.sh`(§1052 꼴, `ST=`), 지문 `08_build/artifacts/m6p1054/pNN-tools-{pre,post}.txt` = §1018 기준.
- 기록 `09_validation/reconstruction/m6-sparc-g2-1054-20261222.json`(`compare` 두 번, 바이트째 같음).

### 1054.3 예측
- 다섯 모두 컴파일되고(머리 다섯을 더하면 SPARC 닫힘도 스테이지 안), ObjC 셋 OBJECT_MATCH, `devswAndVfssw` OBJECT_MATCH, `generalFuncsPrivate` 는 text(+ObjC 기록) 맞고 `__bss` 확인 불가. 맞지 않으면 그 까닭을 다음 반복(p02…)의 근거로 씀.

### 1054.4 검증
- 독립 검증 `scratch/p1054/verify1054.py`(프로젝트 도구 없이 스테이지·명령·객체·재배치를 스스로 읽음) + 앞 검증기 `verify1053.py`(예측한 BAD: 계획 검사(D391 마지막 아님)·git → 6/8).

### 1054.6 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 1 머리 다섯의 x86 출처가 계획과 같고(`IOBufDevice.h` 만 `nextdev_private`), x86 스테이지는 `mach_set=sdk`·`prefer_07`, `public_sdk` 없음 | `08_build/runs/tools/s6l4-g2ba-stage.manifest.json` 을 python 으로 읽음: 다섯 줄의 출처 `07_kernel/nextdev/driverkit/…`(넷)·`07_kernel/nextdev_private/driverkit/IOBufDevice.h`, `mach_set sdk`·`prefer_07 True`·`public_sdk None`; `l2_rebuild.py:42`(STAGE_OPTS)·`:73-75`(public_sdk → G5); 바이트는 `_facts.out`(x86 입력 목록 SHA 와 07 같음 True ×5) | ✅ |
| 2 `IODirectDevice.h`→`IODevice.h`→`driverTypes.h`→`machine/driverTypes.h` 가 `ARCH_INCLUDE` 로 `sparc/driverTypes.h` 에 감; 전체 SPARC 닫힘은 확인 안 함 | `07_kernel/nextdev/driverkit/IODirectDevice.h:10`, 스테이지 `IODevice.h:10-17`, `machine/driverTypes.h:6-8` 을 열었고 `ls` 로 `sparc/driverTypes.h`·`directDevice.h` 있음, 머리 다섯에 `machine/`·`i386` 이 없음(grep 0 줄) | ✅ — 닫힘은 탐침의 `-M` 이 정함(계획 그대로) |
| 3 메서드 0 모듈의 예외는 타당; `pairs()` 는 클래스 전에 모듈·symtab 을 짝지움; 기록 오류·충돌은 실패로 둘 것 | `objc_sparc_place.py:157-169`(module·symtab pair, `ncls+ncat` 0 이면 빈 차례)·`:245-266`(충돌·`by_symbol`·`methods: not placed`); 원본 모듈 기록을 `image_records` 로 읽음: `Kernel/generalFuncsPrivate.m` 0xf01512f4, 0/0/0 | ✅ 채택 — 판정을 `objc_sparc_place.compare` 그대로 + 한 이유만 빼는 꼴로 고침 |
| 4 x86 `devswAndVfssw.o` 는 `__text` 1,093·`__data` 68 B 뿐; 원본에 그 모듈 기록 없음; 비지 않은 ObjC 절은 막음 | python `macho_obj.parse`: `{'__text': 1093, '__data': 68}`; `image_records`: 모듈 73 가운데 `devsw` 든 이름 0 | ✅ 채택 |
| 5 §1046 은 UNDF·COMMON 이름이 원본에 한 번씩인지만 보았고 크기·정렬·주인은 확인 안 함; `l1_sparc` 는 기호로 놓인 zero-fill 을 통과로 침 | `m5_sparc_dfp.py:123-127`·`:159`(limits 글), `l1_sparc.py:240-242`(`placement-only`)·`:333`(통과 상태) | ✅ 채택 — 이름 검사와 "COMMON 할당은 확인 못 함" 단서를 더함 |
| 6 다섯 행의 시작·크기, 958+10=968, 명령 10·EXPECT 5 는 맞음; x86 `IOBufDevice` 에 `__cstring` 25 B 가 빠짐 | `06_reconstruction/sparc-objects.tsv:420-424` 를 열어 시작·끝·크기 1032/504/920/368/1548 확인, python 으로 `m3p1052-stage.manifest.json` 파일 958; `macho_obj.parse`: `IOBufDevice` `__cstring` 25, `generalFuncsPrivate` `__cstring` 25·`__bss` 16 | ✅ — 제 1054.1 글을 고침 |

### 1054.7 p01(`-O2`) 결과와 p02 의 근거
- p01: 다섯 모두 컴파일(상태 0, 무결성 전부 참). `IONetbufQueue` OBJECT_MATCH, `IOBufDevice` OBJECT_MATCH(COMMON 할당 확인 못 함), 나머지 셋 not supported. 1054.3 의 예측은 셋에서 틀렸습니다.
- 원본 바이트의 `call` 대상(python): `_IOConvertPort` 는 `IOGetKernPort`·`IOTaskGetPort` 가 아니라 `__io_get_kern_port`(0xf00ca2d0)·`__io_task_get_port`(0xf00ca330)를 바로 부름. `_IOAddToBdevsw`(232 B)·`_IOAddToCdevsw`(256 B)는 `At` 함수를 부르지 않고 그 몸통의 `memcmp` 둘을 가짐(`-O2` 객체의 `_IOAddToBdevsw` 는 52 B). 자동 펼치기, 곧 `-O3` 의 꼴이며 x86 libDriver 의 수준과 같습니다.
- `IONetwork` 는 크기 920 B 가 같으나 `static` 함수 넷이 원본에서는 메서드 앞(0xf00ca680), 객체에서는 뒤.
- p02: 같은 글·같은 머리, 수준만 `-O3`. D390 이 락 셋에 고른 `-O2` 는 바이트로 정해지지 않은 값이었으므로(§1051: 두 수준의 절 바이트 같음) p02 가 맞으면 그 선택을 다시 물어야 합니다.

### 1054.5 하지 않는 것
07 변경·SPARC 빌드 반영(§1052 꼴은 다음 절)·다른 묶음·링크·부팅·커밋. 앞 도구(`objc_sparc_place` 등)는 고치지 않습니다.

### 1054.8 결과(2026-12-22)
- 기록 `09_validation/reconstruction/m6-sparc-g2-1054-20261222.json`(e0316502; `compare` 두 번 바이트째 같음, 실행 `m6p1054-sparc-p05`)와 x86 대조 `m6-sparc-g2-x86-1054-20261222.json`(427a57eb, 실행 `m6p1054-x86-net03`). 지문은 모든 실행에서 앞뒤가 같음.

| 반복 | 수준·글 | generalFuncsPrivate | IOBufDevice | IONetwork | IONetbufQueue | devswAndVfssw |
|---|---|---|---|---|---|---|
| p01 | `-O2`, 07 글 | 다름 | 맞음 | 다름 | 맞음 | 다름 |
| p02 | `-O3`, 07 글 | 맞음(bss 확인 못 함) | 맞음 | 콜백 넷 다름 | 맞음 | 맞음 |
| p03·p04 | `-O3`, 콜백 `if/else`·`?:` | 맞음(bss 확인 못 함) | 맞음 | 콜백 넷 다름 | 맞음 | 맞음 |
| p05 | `-O3`, 콜백 `if (!device) return -1;` 먼저 | text+data supported, bss unverified | OBJECT_MATCH(COMMON 할당 확인 못 함) | OBJECT_MATCH | OBJECT_MATCH | OBJECT_MATCH(COMMON 할당 확인 못 함) |

- **수준**: `generalFuncsPrivate`·`devswAndVfssw`·`IONetwork` 는 `-O2` 로는 맞지 않고 `-O3` 로 맞습니다. `IOBufDevice`·`IONetbufQueue` 와 §1051 의 락 셋은 두 수준에서 절 바이트가 같아 정해지지 않습니다. 그래서 D390 의 락 셋 `-O2` 는 바이트와 어긋나지는 않지만, 같은 libDriver 의 근거로는 `-O3` 가 자연스럽습니다(반영 절에서 사용자 결정).
- **`IONetwork.m` 콜백**: 원본 SPARC 는 `be` 로 갈라져 메시지 보내기를 먼저 둡니다. 진단 실행 `m6p1054-{sparc,x86}-net02` 의 다섯 꼴 가운데 부정 조건을 먼저 쓴 둘(`neg`, `else` 를 붙인 `negelse`)만 SPARC OBJECT_MATCH 이고 x86 객체도 그대로입니다. 둘은 바이트로 가를 수 없어 바꿀 것이 적은 `neg` 를 골랐습니다. x86 바이트만으로는 07 의 지금 글과 `neg` 도 갈리지 않습니다. 07 은 이 절에서 바꾸지 않았습니다.
- 확인하지 못한 것: `generalFuncsPrivate` 의 `__bss`, COMMON 의 크기·정렬·주인.
- 검증: `scratch/p1054/verify1054.py` 16/16(도구 없이 재배치까지 다시 읽음; `-O2` 와 07 꼴·`if/else`·`?:` 는 맞지 않는 음성 대조), 앞 검증기 `verify1053.py` 6/8(예측대로 D391 마지막·git). 단위 시험 6 개 OK.
- 제 잘못: (1) 1054.3 의 예측이 셋에서 틀림(수준을 `-O2` 로 둔 탓). (2) 사실 스크립트의 경로 변환을 처음에 잘못 써서 고침. (3) 스테이지 이름을 주지 않아 첫 실행이 시작 전에 멈춤(실행 ID 는 쓰이지 않음).

### 1054.9 다음 제안(§1055)
다섯을 SPARC 빌드에 `-O3` 로 반영. `IONetwork.m` 의 콜백 넷은 07 본문을 `neg` 꼴로 바꿈(x86 객체는 같음; m68k 원본 커널에는 `IONetwork` 기호도 `driverkit` 문자열도 없고 링크 `m7p787-ln1` 의 입력에도 없어 대상 아님). 락 셋도 `-O3` 로 맞출지 함께 결정.

## 1055. SPARC-M6-5 — D393: §1054 의 다섯을 `-O3` 로 SPARC 빌드에 반영, `IONetwork.m` 콜백 고침, 락 셋도 `-O3`(코딩 전 계획, 2026-12-22; 실기는 컴파일만)

### 1055.1 사실(python; `scratch/p1055/facts1055.py`·`bss1055.py` → `_facts.out`·`_bss.out`)
- 실행 `m3p1052-cc`(명령 파일 5e32a2c4…): RUN 624 + RUNIN 6, EXPECT 316. 그 객체 316 + §1054 p05 객체 다섯: 두 번 정의 없음, 다섯이 정의하는 밖 이름 31 은 앞과 겹치지 않음. 정의 없는 이름 206 → 215·361 → 370(각각 `_IOGetKernPort` 하나가 풀리고 `.objc_class_name_IODirectDevice` 와 `__io_*` 아홉이 새로 생김). 다섯의 COMMON 13 이름은 앞 객체와 크기가 모두 같고 `_IOTask`·`_IOTask_kern` 둘만 새 이름.
- `generalFuncsPrivate` 의 `__bss` 16 B: `zerofill_sparc.analyse` 로 참조 17(LO10 9·HI22 8)이 자리를 `[0xf01330b4, 0xf01330c4)` 하나로 정함. 검사 일곱 모두 참, 앞 39 자리와 겹침 없음, 음성 대조 걸림 → `reference-inferred`(CBI, §1035 꼴).
- 락 셋의 `-O3` 객체(§1051 p01)는 `-O2` 와 절(바이트·재배치)과 비디버그 기호의 모임이 같음. 비디버그 기호의 차례와 디버그 기호의 내용은 다름(처음 글 "디버그 기호의 차례만" 은 틀렸음, §1055.6).
- `IONetwork.m` 의 `neg` 글은 x86 에서 받아들인 객체와 절·재배치·비디버그 기호가 같음(기록 427a57eb). m68k 커널에는 이 파일이 없음(§1054.9).
- 07 문서가 바뀌므로 앞 계획의 나무 도구(`pre1049_tree.py`, 문서 해시 고정)는 §1055 앞 상태로 되돌린 나무에서 돌려야 함.

### 1055.2 07 의 변경
1. `07_kernel/src/driverkit/libDriver/Kernel/IONetwork.m`: 콜백 넷의 `if (device) return A; return B;` → `if (!device) return B; return A;`(§1054 p05 글과 바이트째 같음). 머리 글은 그대로(파일 자체가 authored). 덮어쓰기가 아니라 본 파일을 고침: x86 객체가 같아 한 글로 두 아키텍처를 만족하므로.
2. `PROVENANCE.tsv` 그 행의 파일 SHA 와 한 구절, `MODIFICATIONS.md` 새 행 하나, `06_reconstruction/evidence/x86-IONetwork.md` 끝에 §1055 문단(새 SHA; `.diff` 는 계획 319 의 글 그대로임을 적음). 다른 넷과 머리 다섯은 07 에 이미 있는 그대로.

### 1055.3 도구
1. `stage_sparc.py --plan 1055`: 새 표 `ADD_07 = {스테이지 경로: (07 원천, 첫 계획)}` 에 열 개(다섯 `.m`, SDK 머리 넷 `07_kernel/nextdev/driverkit/`, `IOBufDevice.h` 는 `nextdev_private/`). `MAIN_07` 은 고치지 않음(§1052 도구·시험이 그 값을 고정). `PS1055` 해시 고정, `STAGE_1052` 고정, `precheck_1055`(스테이지 = `m3p1052-stage` + 열; 파일마다 더해짐·고정 해시·출처와 바이트·덮어쓰기 없음 → 40 항목), 관문 `sparc1052`(되돌린 나무에서 `--plan 1052` 스테이지 = `m3p1052-stage`), 앞 관문들은 그 나무 안에서. 관문 101. 파일 968, replaced 76, added 86. 시험 `test_precheck_1055`.
2. `pre1055_tree.py`(+`pre1055.json`): `pre1049_tree.py` 꼴로 07·도구 사본을 만들고 `IONetwork.m`·`PROVENANCE.tsv`·`MODIFICATIONS.md` 를 §1055 앞 바이트로 되돌림(고정 해시로 확인).
3. 반영 도구 `m6_sparc_g2adopt.py`(+시험): 실행 `m3p1055-cc` = `m3p1052-cc` 의 줄(접두 `V1052__` → `V1055__`; 락 셋의 여섯 줄은 `m6p1051-sparc-p01.cmd` 의 `-O3` 줄로, 번호 624–629 그대로) + `m6p1054-sparc-p05.cmd` 의 열 줄(출력 `V1055__L2_<359·217·241·215·310>__<이름>.o`). 명령 640·EXPECT 321.
   받아들임 조건: 고정 입력(원본, 세 명령 파일, 기록 §1051·§1052·§1054 둘); 지문; 스테이지 = §1054 p05 시험 스테이지와 파일째 같음; 관문 101 모두 참; 무결성(상태 차례 포함)·명령 목록; 앞 313 객체와 로그가 `m3p1052-cc` 와 파일째 같음; 락 셋 = §1051 `-O3` 객체(`canon`)이고 절이 `m3p1052-cc` 와 같음; 다섯 = §1054 p05 객체(`canon`, 기록의 해시)이고 `-M` 도 실행 폴더를 바꾸면 같음; ObjC 여섯은 다시 `objc_sparc_place.compare` OBJECT_MATCH; `generalFuncsPrivate` 는 `__bss` 추론이 위와 같음(CBI); 이름 셈 위와 같음; COMMON 크기 충돌 없음; `__bss` 객체 39 → 40; 07 `IONetwork.m` = p05 글 = x86 대조 실행이 컴파일한 글; 문서 행.
   장부: M4·M5 그대로. M6 ObjC 모듈 73 가운데 3 → 7(OBJECT_MATCH 6 + CBI 1), 모듈 기록 없는 파일 `devswAndVfssw.m` 하나 OBJECT_MATCH. M6 바이트 988 + 4,372 = 5,360 B.
4. 실행 `m3p1055-cc`(스크립트 §1054 꼴), 기록 `09_validation/reconstruction/m6-sparc-g2-adopt-1055-20261222.json`(두 번, 바이트째 같음).

### 1055.4 회귀와 검증
- 관문 101; `pre1055` 나무 안에서 §1052 반영 비교를 다시 돌려 기록(2e6c81e3)과 `stage_sparc.py` 해시 밖이 같음; 시험: `scratch/p1052/tests.sh` 꼴(되돌린 나무는 `pre1055` 나무에서 차례로 만듦) + 새 시험 둘. 독립 검증 `verify1055.py` + 앞 검증기 `verify1054.py`(예측 BAD 넷: `IONetwork` 글 대조(07 이 이미 바뀜), 스테이지의 07 대조(`IONetwork.m` 예외가 없어짐), 계획 검사(D392 마지막), git → 12/16; `git diff 07_kernel` 검사도 커밋 전에는 BAD → 11/16).
### 1055.5 하지 않는 것
다른 묶음, 링크·부팅, 푸시, 앞 기록·앞 도구의 변경, x86 전체 재빌드(열린 항목으로 남음; `IONetwork` 객체만 확인).

### 1055.6 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 1 `ADD_07` 을 따로 두면 `MAIN_07` 단언이 지켜짐; 복사는 덮어쓰기 뒤·디스크 대조 앞, 고르기 줄은 1055 를 앞에; 968/76/86/40; p05 의 `IONetwork.m` 출처 칸은 `net_text('neg')` 라 바이트로 견줄 것 | `cmd_stage` 의 MAIN_07 블록·`precheck_1052`·`test_precheck_1052`(`MAIN_07` 값 {1052})·`m6_sparc_lkadopt.py` `texts_ok` 를 이 세션에서 읽음; `m6_sparc_g2p.manifest` 의 FORM 줄 | ✅ 채택 |
| 2 작업 폴더를 절대 경로로, 되돌린 나무의 스크립트를 상대 경로로 부름; 100 + 1 = 101 | `cmd_gates` 1049 블록의 꼴; `m3p1052/gates/gates.json` 100 개(python) | ✅ 채택 |
| 3 옛 SHA 를 고정한 곳: PROVENANCE 795·evidence md 3·x86 묶음 매니페스트; §1054 도구의 `added_sha`·`net_text` 와 그 시험은 고친 07 에서 실패; x86 관문은 옛 매니페스트와 같아야 함 | `stage_m68k.py:761-785`(07 로 다시 만들어 `m == n` 단언), `stage_sparc.py` 1020 블록 뒤 x86gate 는 되돌린 나무 안에서 돎; `l2_rebuild.py:264-278`; `m6_sparc_g2p.py` 의 `assert all(sha(ADDED[k]) == h …)` | ✅ — §1054 시험은 `pre1055` 나무에서 돌림. x86 의 옛 묶음 기록은 옛 글의 기록으로 둠(새 글의 x86 증거는 427a57eb) |
| 4 줄 번호 624–629, §1051 `-O3` 줄 2·3·6·7·10·11, 640·321; 락 셋은 비디버그 기호 차례·디버그 기호 내용도 다름 | python 으로 같은 번호를 얻음; `canon` 비교: 비디버그 차례 False·모임 True, 디버그 모임 False | ✅ — 1055.1 의 글을 고침 |
| 5 CBI 는 앞 규칙과 맞음; 장부 7/73·5,360 B; `verify1054` 11/16(커밋 전)·12/16(커밋 뒤) | `m4_sparc_pradopt.bss_judge`; `_bss.out` 결론 `reference-inferred`; `verify1054.py` 88·92·109·110·113 행 | ✅ |

### 1055.7 결과(2026-12-22)
- 07: `IONetwork.m`(88cbf154, §1054 p05 글과 바이트째 같음), PROVENANCE 한 행·MODIFICATIONS 새 행·`x86-IONetwork.md` 문단.
- 스테이지 `m3p1055-stage`: 968 파일·replaced 76·added 86·사전 검사 40/40, 매니페스트 afb19bfa. 관문 `08_build/artifacts/m3p1055/gates` 101 모두 참(gates.json 1cb62ec1; 2 분 14 초).
- 실행 `m3p1055-cc`(명령 파일 9b687f11): 640 명령 상태 0, 객체 321, 지문 앞 = 뒤 = §1018.
- 기록 `09_validation/reconstruction/m6-sparc-g2-adopt-1055-20261222.json`(aa74a7b9; 두 번 바이트째 같음) **받아들임**: 앞 313 객체·로그 그대로; 락 셋 `-O3` OBJECT_MATCH, 절은 `-O2` 때와 같음; `IOBufDevice`·`IONetwork`·`IONetbufQueue`·`devswAndVfssw` OBJECT_MATCH; `generalFuncsPrivate` CODE+BSS_INFERRED(`__bss` [0xf01330b4, 0xf01330c4), 아래 이웃은 `generalFuncs.o`); 정의 없는 이름 206 → 215·361 → 370; `__bss` 객체 39 → 40.
- 장부: **M6 ObjC 모듈 73 가운데 7(OBJECT_MATCH 6 + CBI 1), 남음 66**; 모듈 기록 없는 `devswAndVfssw.m` OBJECT_MATCH; M6 바이트 5,360. M4 871·M5 그대로.
- 회귀: §1052 비교를 `pre1055` 나무에서 다시 돌려 `stage_sparc.py` 해시만 다름; 시험 출력 37 개 모두 OK(`scratch/p1055/tests.sh`).
- 검증: `scratch/p1055/verify1055.py`(도구 없이) 19/19; 앞 검증기 `verify1054.py` 11/16(커밋 전, 예측대로).
- 제 잘못: (1) 1055.1 의 락 셋 기호 설명(§1055.6 의 4). (2) 07 문서 해시를 보는 앞 시험 둘(`test_m5_sparc_dfsadopt`·`test_m6_sparc_lkadopt`)을 처음에 지금 트리에서 돌려 실패함(출력은 `_t_*-livetree-wrongmethod.log`); 까닭을 확인하고 `pre1055` 나무에서 통과함. (3) 검증기 첫 판은 앞 624 줄에 `-O3` 가 없다고 잘못 가정해 18/19 였음(§1052 때부터 driverkit C 파일 등 20 줄이 `-O3`); 앞 줄이 §1052 와 같은지로 고침.
- 열린 것: COMMON 할당, 링크 때의 이름·절 차례, x86 전체 재빌드(`IONetwork.m` 이 바뀌어 §1020 때부터의 이 항목에 하나 더해짐).
- 다음 제안(사용자 결정): 남은 R1 묶음 `SCSIDiskThread.m` 4,388 B·`IOTokenRing.m` 3,416 B(다른 것에 기대지 않음), 또는 `EventIO`+`IOEventSource`+`KeyMap` 5,996 B·`IODisplay`+`EventDriver` 11,560 B(`ev_private.h` 를 거침).

## 1056. SPARC-M6-6 — D394: `IOTokenRing.m`·`SCSIDiskThread.m` 의 SPARC 탐침(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만)

### 1056.1 사실(python; `scratch/p1056/facts1056.py` → `_facts.out`)
- 대상(§1053 기록): `sparc-426` `Kernel/IOTokenRing.m`([0xf00cc28c, 0xf00ccfe4) 3,416 B, 항목 30 모두 확인됨, 이름 없는 첫 함수 하나; 모듈 클래스 2·범주 1·메서드 29), `sparc-431` `Kernel/SCSIDiskThread.m`([0xf00cf178, 0xf00d029c) 4,388 B, 항목 9 가운데 8 확인됨; 모듈 클래스 0·범주 1·메서드 7). 07 글 SHA `3f6f7595`·`c46e6228`, 덮어쓰기 없음, 둘 다 x86 등급 A, x86 명령 줄은 락과 같은 꼴(`-O3`).
- x86 실행 `s6l4-g2aa`·`s6l4-g5a` 의 `-M` 머리(145·146)를 `m3p1055-stage` 와 견주면 없는 것은 열다섯(`.m` 둘, 머리 13; 모두 07 파일과 x86 바이트가 같음), 바이트가 다른 것은 `machine/mach_param.h`·`machine/time_stamp.h`(SPARC 덮어쓰기)와 **`src/kernserv/queue.h`**(`SCSIDiskThread` 만).
- `kernserv/queue.h`: x86 `SCSIDiskThread` 는 `--public-sdk kernserv/queue.h` 로 SDK 글 그대로(`07_kernel/nextdev/`)를 읽어야 맞았고(계획 293·318), SPARC 스테이지에는 커널용 가지를 넣은 `nextdev_private` 글이 있음(`KERNEL_PRIVATE` 면 `kern/queue.h` 를 읽음).
- x86 객체에 `__bss` 는 없고 COMMON 은 16·13 이름(머리의 버퍼·tty·net 이름들).

### 1056.2 도구(새 `10_tools/reconstruction/m6_sparc_g3p.py` + 시험)
- `stage NN`: `m3p1055-stage`(매니페스트 afb19bfa 고정) 사본 + 열다섯 + `public_sdk/kernserv/queue.h`(= `07_kernel/nextdev/kernserv/queue.h`) → 984 파일. 스테이지의 `src/kernserv/queue.h` 는 그대로 둠.
- `cmd NN`: 셋(각 `-M`·컴파일, x86 줄에서 `-arch sparc` 와 출력 이름만 바꿈, 수준 `-O3`): `IOTokenRing`, `SCSIDiskThread` 공개 글(`pub`: 맨 앞 `-I` 로 `-I@R/src/public_sdk` 하나를 더해 x86 의 g5a 묶음과 같은 머리를 읽게 함), `SCSIDiskThread` 커널용 글(`prv`: 더하지 않음, 진단). 명령 6·EXPECT 3. 실행 `m6p1056-sparc-pNN`.
- `compare NN RECORD`: §1054 도구의 `judge`·`grade` 를 그 모듈의 따로 읽은 사본에 이 계획의 단위 표를 넣어 그대로 씀(앞 도구는 고치지 않음). `SCSIDiskThread` 는 범주만 있어 클래스 표지 검사는 하지 않음(종류 `objccat`). 모듈 이름·행 시작·원본 이름 한 번씩·재배치·COMMON 단서는 §1054 와 같음.

### 1056.3 예측
`IOTokenRing` 과 `SCSIDiskThread` `pub` 이 OBJECT_MATCH(COMMON 할당 확인 못 함). `prv` 는 `sdThreadDequeue` 쪽이 다를 것(x86 의 진단). 맞지 않으면 원본 명령어와 견줘 다음 반복의 근거로 씀; 글을 바꿀 때는 x86 객체가 그대로인지 함께 봄.

### 1056.4 검증
독립 검증 `scratch/p1056/verify1056.py` + 앞 검증기 `verify1055.py`(예측 BAD 둘: D393 마지막·git → 17/19).

### 1056.5 하지 않는 것
07 변경, SPARC 빌드 반영(다음 절; `queue.h` 를 빌드 스테이지에서 어떻게 줄지는 그때 정함), 다른 묶음, 링크·부팅, 푸시.

### 1056.6 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 1 `-I@R/src/public_sdk` 를 맨 앞에 두면 g5a 와 같은 머리; `scsireg.h:28` 이 `<kernserv/queue.h>`, `SCSIDiskPrivate.h:19` 가 `<kern/queue.h>`; 따옴표 꼴 없음 | g5a 스테이지와 `07_kernel/nextdev/kernserv/queue.h` SHA 449d846d 같음; 두 줄을 grep 으로 봄; x86 `-M`(`_log/02.out`)에 `src/kernserv/queue.h`·`src/kern/queue.h` 둘뿐 | ✅ |
| 2 SPARC 판이 빠진 머리는 보이지 않음; 배치가 `__BIG_ENDIAN__`·`__NATURAL_ALIGNMENT__` 에 달림; 정의 여부는 확인 안 함 | `scsireg.h:55·83·84`, `SCSIStructInlines.h:95-100`, `tokendefs.h:48` 을 grep 으로 봄 | ✅ — 정의 여부는 컴파일과 바이트가 가름(둘 다 없으면 구조체 칸이 없음) |
| 3 따로 읽은 사본으로 `judge` 재사용 가능; 두 SCSI 줄은 `u` 는 같고 `n`·`out` 이 달라야 함; `added_headers_used` 는 `queue.h` 를 거르므로 `deps` 로 볼 것 | `m6_sparc_g2p.py` 의 `judge`(로그 2n·2n+1, `out(nn, u)`, `HDR` 거름)를 이 세션에서 씀 | ✅ 채택 |
| 4 984·6·3, 두 행의 범위, `verify1055` 17/19 | 968+13+2+1=984(python 단언으로 다시 셈), §1053 기록의 두 행; `verify1055.py` 를 돌려 17/19(D393 마지막·git) | ✅ |

### 1056.7 첫 실행 `m6p1056-sparc-p01` 과 판정 보완(도구를 고치기 전 계획)
- 실행: 6 명령 상태 0, stderr 없음, 지문 앞 = 뒤 = §1018. 첫 판정(`scratch/p1056/c1.json`)은 셋 다 "not supported" 로, 1056.3 의 OBJECT_MATCH 예측이 틀림.
- `IOTokenRing`·`SCSIDiskThread` `pub`: 바이트 차이 0, 참조 다름 0, 절 자리·모듈·이름 검사 통과. 남은 사유는 L1 의 "literal without a joined HI22/LO10" 뿐(1 곳·9 곳). `prv` 는 `_sdThreadDequeue` 가 달라 길이부터 틀림(예측대로; 공개 글이 필요함).
- 그 열 곳(`scratch/p1056/flow1056.py` → `_flow.out`)은 모두 분기 지연 슬롯의 `sethi` 사본. 분기를 따라가면 그 레지스터를 읽는 LO10 이 있고, 재배치의 (절, 전체 값 V)가 HI22 와 같으며, 원본의 두 칸을 합친 주소의 내용이 객체 글자와 같음(열 곳 모두).
- §826 의 규칙 B 는 열 가운데 여섯을 풂. 넷(0x704·0x540·0x538·0x274)은 같은 V 의 LO10 을 L1 `join_low` 가 상위 비트만 같은 더 가까운 다른 HI22 와 짝지어 "두 재배치 모두 같은 V" 인 증인이 없음.
- **규칙 C(보완)**: 짝 없는 리터럴 HI22 x(절 T, 값 V, 원본 칸 h)는 다음이 모두 참이면 확인된 것으로 봄. (1) x 는 scattered 가 아님. (2) `__text` 에 같은 (T, V)의 LO10 이 하나 이상 있고 모두 scattered 가 아님. (3) 그 LO10 **모두**에 대해 `U = h<<10 | 원본 LO10 칸` 이 같은 한 주소. (4) `lit_check(T, V, U)` 가 `equal`. x 의 원본 칸 자체로 U 를 만들므로 h 가 틀리면 (4)가 걸림.
- 도구: `m6_sparc_g3p.py` 에 `resolve` 를 더함(앞 도구 불변). `judge` 의 사유가 L1 `__text` 의 미확인 둘과 `MATCH_UNVERIFIED` 함수뿐이고, 그 함수들의 미확인이 모두 위 사유이며 함수의 다른 절 상태가 모두 `ok`·`literal` 이고, 짝 없는 것의 수가 L1 의 미확인 수와 같고 LO10 은 없고, 하나하나가 규칙 B 또는 C 로 풀릴 때만 상태를 **`L1_RESOLVED_MATCH`**(D189 대로 OBJECT_MATCH 와 따로 셈)로 함. `__bss` 가 있거나 다른 사유가 하나라도 있으면 풀지 않음. 처음 판정과 사유는 기록에 그대로 남김. 시험: 칸을 하나 바꾸면(h+1) 규칙 C 가 거부, V 가 다른 LO10 만 있으면 거부, scattered 거부, 다른 사유가 있으면 풀지 않음.
- 독립 검증기는 규칙이 아니라 **분기를 따라간 흐름**으로 열 곳을 다시 봄.

### 1056.8 codex 검토(1056.7)의 판정과 고친 규칙
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 규칙 C 는 일반으로는 건전하지 않음: 증인 LO10 이 x 의 결과를 실제로 읽는 명령이라는 조건이 없어, 다른 곳의 같은 V LO10 으로 통과할 수 있음 | 1056.7 의 (2)가 "`__text` 에 같은 (T, V)의 LO10" 이라고만 적음; `l1_sparc.py` `join_low` 는 상위 비트·레지스터·가장 가까운 앞만 봄(이 세션에서 읽음) | ✅ — **규칙 C 를 버림**. 1056.7 의 "h 가 틀리면 (4)가 걸림" 도 틀린 말(내 잘못) |
| 열 곳은 모두 실제 소비자까지 맞음(U 일곱 값) | `flow1056.py` 의 출력과 같음 | ✅ |
| 승격 조건은 거르기 전의 L1 사유 그대로, 모든 함수의 `data_sections`·`refs_unverified`, 빈 `__bss` 를 볼 것; `queue.h` 검사 뒤에 | `m6_sparc_g2p.py` 의 `grade` 는 L1 사유 일부를 거름; `l1_sparc.py` 의 `placement-only` 줄을 봄 | ✅ 채택 |

- **규칙 F(흐름)**: 짝 없는 리터럴 HI22 x(절 T, 값 V, 레지스터 rd, 원본 칸 h; scattered 아님)는 분기(`Bicc`)의 지연 슬롯에 있어야 하고, 거기서 갈 수 있는 모든 갈래를 따라가 rd 가 다시 쓰일 때까지 **rd 를 읽는 모든 명령**이 (T, V)를 가진 scattered 아닌 LO10 이어야 함. 그런 소비자가 하나 이상 있고, 소비자마다 `h<<10 | 원본 LO10 칸` 이 같은 한 주소 U 이고 `lit_check` 가 `equal`. 해독하지 못한 명령, 소비자를 만나기 전의 `call`, 걸음 한도는 거부. 남는 한계: 같은 내용이 두 주소에 있으면 구별하지 못함(L1 의 모든 리터럴 검사와 같음).
- 규칙 B 에도 같은 이론상 약점이 있으므로 여기서는 쓰지 않고 열 곳 모두 규칙 F 로 봄. §826 의 `audio_mix`(D189)도 규칙 F 로 한 번 더 봄(진단, 앞 기록 불변).

### 1056.9 결과(2026-12-22; 07 불변, 실기는 컴파일만)
- 실행 `m6p1056-sparc-p01`(스테이지 984 파일, 명령 6, 객체 3), 기록 `09_validation/reconstruction/m6-sparc-g3-1056-20261222.json`(dc6f7224; 두 번 바이트째 같음; 첫 판정과 사유, 규칙 F 의 소비자·U 를 함께 적음).
- **`IOTokenRing`·`SCSIDiskThread`(공개 `kernserv/queue.h`) 둘 다 `L1_RESOLVED_MATCH`**(07 글 그대로, `-O3`; COMMON 할당 확인 못 함). 코드·데이터 바이트 차이 0, 참조 다름 0; L1 이 못 이은 열 곳은 규칙 F 로 확인(모두 소비자 하나씩).
- `SCSIDiskThread` 커널용 `queue.h`: 지원되지 않음(`_sdThreadDequeue` 부터 다름). SPARC 원본도 x86 처럼 이 파일은 공개 SDK 글로 컴파일되었음을 뒷받침함.
- 진단: §826 의 `audio_mix` 다섯 곳도 규칙 F 를 통과(D189 의 분류 그대로).
- 제 잘못: (1) OBJECT_MATCH 예측(1056.3)이 L1 의 한계를 넣지 않아 틀림. (2) 규칙 C(1056.7)는 건전하지 않아 버림(codex 반례).
- 규칙 F 의 한계: 같은 내용의 두 주소를 구별하지 못함; 소비자를 지난 뒤의 `call` 에서 갈래를 끝냄(그 뒤 레지스터의 쓰임은 보지 않음).
- 검증: `scratch/p1056/verify1056.py`(프로젝트 도구 없이; 리터럴은 두 객체의 모든 HI22·LO10 을 (절, V)로 묶어 원본 칸이 한 주소로 모이고 내용이 같은지로 봄 — 1056.7 의 "흐름으로" 보다 넓은 검사; 흐름은 `flow1056.py`).
- 다음 제안(사용자 결정) §1057: 둘을 SPARC 빌드에 반영(`public_sdk/kernserv/queue.h` 를 빌드 스테이지에 두고 `SCSIDiskThread` 줄에만 `-I` 를 더함; 07 글은 그대로), 장부에는 `L1_RESOLVED_MATCH` 로 따로 셈.

## 1057. SPARC-M6-7 — D395: §1056 의 `IOTokenRing.m`·`SCSIDiskThread.m` 을 `-O3` 로 SPARC 빌드에 반영(코딩 전 계획, 2026-12-22; 07 불변, 실기는 컴파일만)

### 1057.1 사실(python; `scratch/p1057/facts1057.py` → `_facts.out`)
- `m3p1055-cc`(명령 파일 9b687f11, 640 줄·객체 321)에 §1056 p01 의 두 객체를 더하면: 두 번 정의 없음; 둘이 정의하는 밖 이름 다섯(`.objc_class_name_IOTokenRing`·`.objc_class_name_DriverCmdtr`, 범주 표지 둘, `_sdIoThread`)은 앞과 겹치지 않음; 정의 없는 이름 215 → 221·370 → 376(풀린 것 없음, 새 여섯 `.objc_class_name_SCSIDisk`·`_IOSCSIOpcodeStrings`·`_IOSCSISenseStrings`·`_IOScStatusStrings`·`_volCheckEjecting`·`_volCheckRequest`); COMMON 16 이름은 크기가 모두 같고 새 이름 없음; `__bss` 객체 40 그대로.
- 열여섯 파일(§1056 의 `ADDED`)은 `m3p1055-stage` 에 없는 경로이고 모두 07 에 있음. 07 은 §1055 뒤로 바뀌지 않았고 이 절에서도 바꾸지 않음.
- `test_precheck_1055` 와 `m6_sparc_g2adopt.py` 의 `texts_ok` 는 `ADD_07` 이 열 개뿐임을 고정함.

### 1057.2 도구
1. `stage_sparc.py --plan 1057`: `ADD_07` 은 그대로 두고 새 표 `ADD_1057`(열여섯: `.m` 둘, 머리 13, `public_sdk/kernserv/queue.h` ← `07_kernel/nextdev/kernserv/queue.h`)를 더함. 스테이지의 `src/kernserv/queue.h`(커널용 글)는 그대로. `PS1057` 해시, `STAGE_1055` 고정(afb19bfa), `precheck_1057`(스테이지 = `m3p1055-stage` + 열여섯; 파일마다 넷 → 64 항목), 관문 `sparc1055`(07 이 같으므로 이 트리에서 `--plan 1055` 스테이지 = `m3p1055-stage`; `pre1055` 나무로 가기 전). 관문 102. 파일 984, replaced 76, added 102. 시험 `test_precheck_1057`.
2. 반영 도구 `m6_sparc_g3adopt.py`(+시험): 실행 `m3p1057-cc` = `m3p1055-cc` 의 640 줄(접두 `V1055__` → `V1057__`) + `m6p1056-sparc-p01.cmd` 의 앞 네 줄(출력 `V1057__L2_224__IOTokenRing.o`·`V1057__L2_240__SCSIDiskThread.o`; 뒤 둘에 `-I@R/src/public_sdk`). 명령 644·EXPECT 323.
   받아들임 조건: 고정 입력·지문·무결성·명령 목록; 스테이지 = §1056 p01 스테이지와 파일째 같음; 관문 102 모두 참; 앞 313 객체와 로그가 `m3p1055-cc` 와 바이트째 같고, ObjC 등 여덟은 실행 폴더 이름만 바꾸면 같음(`canon`, `-M` 포함); 둘은 §1056 `IOTokenRing`·`SCSIDiskThread_pub` 객체와 같고(`canon`, 기록의 해시) 이 실행에서 다시 판정해 `L1_RESOLVED_MATCH`(규칙 F 의 1·9 곳 모두 참, 첫 판정 보존), `-M` 의 `queue.h` 는 `SCSIDiskThread` 만 공개 글이고 나머지 줄 어디에도 `public_sdk` 가 없음; 이름 셈 위와 같음; `__bss` 객체 40 그대로.
   장부: M4·M5 그대로. **M6 ObjC 모듈 73 가운데 7 → 9(OBJECT_MATCH 6 + CBI 1 + L1_RESOLVED_MATCH 2, 따로 셈), 남음 64**. M6 바이트 5,360 + 7,804 = 13,164(python 단언).
3. 실행(§1056 스크립트 꼴), 기록 `09_validation/reconstruction/m6-sparc-g3-adopt-1057-20261222.json`(두 번 바이트째 같음).

### 1057.3 회귀와 검증
관문 102; §1055 반영 비교를 이 트리에서 다시 돌려 기록(aa74a7b9)과 `stage_sparc.py` 해시 밖이 같음; `scratch/p1055/tests.sh` 의 37 + 새 시험 셋(`test_precheck_1057`, `test_m6_sparc_g3adopt`, `test_m6_sparc_g3p`), 되돌린 나무는 새로 만듦. 독립 검증 `verify1057.py` + 앞 검증기 `verify1056.py`(예측 BAD 둘: D394 마지막·git → 14/16).

### 1057.4 하지 않는 것
07 변경, 다른 묶음, 링크·부팅, 푸시, 앞 기록·앞 도구의 변경(`stage_sparc.py`·`test_stage_sparc.py` 에 더하기는 함).

### 1057.5 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 1 `ADD_1057` 을 따로 두고 복사 고리·고르기 두 줄·관문·PLAN 목록만 고치면 앞 시험·도구가 그대로 돎; `public_sdk/` 경로를 막는 곳 없음 | `cmd_stage` 의 `ADD_07` 고리와 `test_precheck_1055`(`{v[1]} == {1055}`)·`m6_sparc_g2adopt.py` `texts_ok` 를 이 세션에서 읽음; `src/` 단언은 `MAIN_07` 고리에만 있음 | ✅ |
| 2 1055 스테이지는 `pre1055_tree.make` 와 `chdir` 앞에서, 작업 폴더는 절대 경로; 관문 101 + 1 = 102 | `cmd_gates` 의 1055·1052 블록을 읽음; 실제 수는 실행 뒤 도구가 단언 | ✅ |
| 3 로그 번호는 `%02d` 라 640–643 도 읽힘; `man` 은 스테이지 경로로 된 사전; `queue.h` 는 `deps` 로 | `m6_sparc_g2p.py` `judge` 의 로그 줄·`deps` 를 읽음 | ✅ |
| 4 수는 모두 맞음; 13,164 에는 모듈이 아닌 `devswAndVfssw.m` 1,548 이 들어 있음; 기호 이름은 `.objc_class_name_DriverCmdtr` | `_facts.out`; §1055.7 의 5,360 도 같은 셈법 | ✅ — 1057.1 의 이름을 고침 |
| 5 §1055 비교는 `stage_sparc.py` 해시만 달라질 것 | 실행으로 확인할 것(회귀 항목) | ⏭️ 결과 절에 적음 |

### 1057.6 결과(2026-12-22; 07 불변)
- 스테이지 `m3p1057-stage`: 984 파일·replaced 76·added 102·사전 검사 64/64, 매니페스트 3c27e288. 관문 `08_build/artifacts/m3p1057/gates` 102 모두 참(gates.json 8b38f21b).
- 실행 `m3p1057-cc`(명령 파일 1a037af8): 644 명령 상태 0, 객체 323, 지문 앞 = 뒤 = §1018.
- 기록 `09_validation/reconstruction/m6-sparc-g3-adopt-1057-20261222.json`(bbd1920a; 두 번 바이트째 같음) **받아들임**: 앞 313 객체·로그 그대로, 여덟은 실행 폴더 이름만 다름; `IOTokenRing`·`SCSIDiskThread` 는 §1056 객체와 같고 이 실행에서 다시 판정해도 `L1_RESOLVED_MATCH`(규칙 F 1·9 곳); 정의 없는 이름 215 → 221·370 → 376; `__bss` 객체 40 그대로.
- 장부: **M6 ObjC 모듈 73 가운데 9(OBJECT_MATCH 6 + CBI 1 + L1_RESOLVED_MATCH 2), 남음 64**; M6 바이트 13,164(모듈 기록 없는 `devswAndVfssw.m` 포함). M4 871·M5 그대로.
- 회귀: §1055 비교를 다시 돌려 `stage_sparc.py` 해시만 다름; 시험 출력 40 개 모두 OK(`scratch/p1057/tests.sh`).
- 검증: `scratch/p1057/verify1057.py`(도구 없이) 22/22, 앞 검증기 `verify1056.py` 14/16(커밋 전, 예측대로).
- 제 잘못: 첫 실행에서 `ST=` 를 빠뜨려 시작 전에 멈춤(§1054 와 같은 실수; 실행 번호는 쓰이지 않음).
- 열린 것: COMMON 할당, 링크 때의 이름·절 차례, x86 전체 재빌드(§1020·§1055 의 항목).
- 다음 제안(사용자 결정) §1058: `EventIO`+`IOEventSource`+`KeyMap` 5,996 B 의 `-O3` 탐침(`ev_private.h` 를 거침), 그 뒤 `IODisplay`+`EventDriver` 11,560 B.

## 1058. SPARC-M6-8 — D396: `IODisplay`·`EventDriver`·`EventIO`·`IOEventSource`·`KeyMap` 의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 1회; 07 불변, 실기는 컴파일만)

### 1058.1 사실(python; `scratch/p1058/facts1058.py` → `_facts.out`)
- 대상(§1053 기록, 항목 모두 확인됨): `sparc-433` `IODisplay.m` 492 B(메서드 11), `sparc-434` `EventDriver.m` 11,068 B(메서드 37, 이름 없는 함수 1), `sparc-436` `EventIO.m` 800 B(모듈 기록 있음·메서드 0, C 함수 10), `sparc-437` `IOEventSource.m` 716 B(메서드 8), `sparc-438` `KeyMap.m` 4,480 B(메서드 12); 합 17,556 B. x86 실행 `s6l4-g2ba`, 명령 줄은 모두 `-O3`. x86 객체에 `__bss` 없음.
- `m3p1057-stage` 에 없는 것(x86 `-M` 기준) 14: `.m` 다섯, 07 머리 `driverkit/IODisplay.h`·`IODisplayPrivate.h`·`EventDriver.h`·`EventInput.h`·`KeyMap.h`, `bsd/dev/machine/ev_private.h`·`machine/event.h`, i386 의 `ev_private.h`·`event.h`. 다른 바이트의 머리 일곱은 모두 SPARC(또는 common) 덮어쓰기.
- SPARC 에서 달라지는 곳: `machine/ev_private.h`(07 authored, Darwin 0.1 과 거의 같음)는 `__ppc__`·`__i386__` 만 알고 나머지는 `#error`; `IODisplayPrivate.h` 는 `sparc` 이면 `<bsd/dev/sparc/ConsoleSupport.h>` 를 읽는데 그런 파일이 없음(§1043 의 SPARC `FBConsole.c`·`BasicConsole.c` 는 `<bsd/dev/i386/ConsoleSupport.h>` 를 직접 읽음); `machine/event.h`(SDK)는 `ARCH_INCLUDE` 로 고르고 `src/bsd/dev/sparc/event.h`(SDK)는 스테이지에 있음. 참조 나무에 SPARC 용 `ev_private.h` 는 없음(Darwin 은 i386·ppc 둘이고 둘은 가드 이름만 다름).

### 1058.2 시험 글(07 밖, `scratch/p1058/texts/pNN/`)
p01: `machine/ev_private.h` = 07 글 + `#elif defined (__sparc__)` 갈래; `sparc/ev_private.h` = 07 i386 글에서 가드 이름만 `_SPARC_DEV_EV_PRIVATE_`; `sparc/ConsoleSupport.h` = 07 i386 글. 머리 주석은 새로 씀(D030/D032 의 형제 파일과 같은 처지). 상수(대기 커서 시간·밝기 등)가 SPARC 에서 다르면 원본 바이트로만 고침.

### 1058.3 도구(새 `10_tools/reconstruction/m6_sparc_set.py` + 시험; 앞 도구 불변)
연속 진행을 위해 명세(JSON, `10_tools/reconstruction/m6_sparc_specs/<계획>-<반복>.json`)를 읽는 공용 탐침 도구.
- 명세: 바탕 스테이지와 매니페스트 해시, 더할 파일 {스테이지 경로: [원천, SHA]}(바탕에 있는 경로는 `replace` 로 밝힌 것만 바꿈), 단위(이름, 행, 종류, 모듈 이름, 줄의 변형: 맨 앞 `-I` 추가).
- `stage`·`cmd`: §1056 도구와 같은 규칙(명령 줄은 x86 표의 줄에서 `-arch` 와 출력 이름만 바꿈; `-M` 과 컴파일 둘씩).
- `compare`: §1054 `judge` 의 검사(머리·stderr·`-M` 의 목표와 스테이지 안 경로·모듈 이름·행 시작과 끝·절이 원본 절 안·밖 이름 한 번씩·클래스 표지·COMMON·메서드 배치)를 단위의 폴더와 모듈 이름을 받도록 옮겨 적고, `m6_sparc_g2p.grade` 와 §1056 의 규칙 F(`flow`·`rule_f`·`open_items`)를 그대로 불러 씀. 규칙 F 의 조건은 §1056.8 과 같고, `objc0`(메서드 없는 모듈)의 "methods: not placed" 만 `grade` 와 같이 뺌. `__bss` 가 있는 단위는 자리만 적고 bss 미확인으로 둠.
- 회귀: 이 도구로 §1056 의 두 단위와 §1054 의 다섯 단위를 다시 판정해 기록과 같은 상태가 나오는지 봄(시험).

### 1058.4 예측
`IODisplay`·`IOEventSource`·`KeyMap` 은 OBJECT_MATCH 나 L1_RESOLVED_MATCH. `EventDriver`·`EventIO` 는 `ev_private.h` 의 SPARC 상수나 `EventDriver.m` 의 아키텍처 차이로 첫 반복에서 다를 수 있음. 그러면 원본 명령어를 근거로 글을 고쳐 다시 돌리고, 글을 바꿀 때는 x86 객체가 그대로인지 봄.

### 1058.5 검증
독립 검증 `scratch/p1058/verify1058.py` + 앞 검증기 `verify1057.py`(예측 BAD 둘: D395 마지막·git → 20/22).

### 1058.6 하지 않는 것
07 변경, SPARC 빌드 반영(다음 회), 링크·부팅, 푸시.

### 1058.7 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 1 `__sparc__`·`sparc` 모두 정의됨; `machine/event.h` 는 `sparc/event.h` 를 고름; **`IODisplay.m` 이 읽는 `driverTypesPrivate.h` 가 `driverkit/sparc/driverTypesPrivate.h` 를 고르는데 스테이지에 없음** | `m0p792-abi2/out/_log/31.err` 의 `-Dsparc … -D__sparc__`(같은 줄에 `__BIG_ENDIAN__`·`__NATURAL_ALIGNMENT__` 도 있음); `machine/driverTypesPrivate.h` 의 `ARCH_INCLUDE` 줄과 스테이지 `sparc/` 폴더의 세 파일을 봄; `IODisplay.m:15` | ✅ — 시험 글에 최소 꼴(`driverTypes.h` 를 읽기만 함)을 더함. 1058.1 의 목록이 x86 `-M` 만 봐서 놓친 것은 제 잘못 |
| 2 원본 `EventDriver` 의 커서 100·클릭 30/3·밝기 16·대기 커서 상수·메시지 버퍼 512/5,120 은 i386 글과 맞음 | 직접 해독하지 않음; 컴파일한 객체와 원본의 바이트 비교가 정함 | ⏭️ |
| 3 `objc0` 는 규칙 F 의 조건에서도 `grade` 와 같이 거른 사유를 써야 함; `__data` 는 한 자리로 놓이고 바이트가 맞아야 함 | `m6_sparc_g3p.eligible` 이 거르기 전 사유와 견주는 것을 내가 씀 | ✅ 채택 |
| 4 행·합·14 | `_facts.out`·§1053 기록 | ✅ |

### 1058.8 첫 실행 `m6p1058-sparc-p01` 과 규칙 F 의 보완(고치기 전 계획)
- 실행 10 명령 상태 0, 지문 앞 = 뒤 = §1018. 다섯 모두 바이트·참조 차이 0. `IODisplay`·`EventIO`·`IOEventSource` OBJECT_MATCH, `KeyMap` L1_RESOLVED_MATCH. `EventDriver`(11,068 B)는 경고 두 개가 x86 때(`s6l4-g2ba` 의 `_log/19.err`)와 바이트째 같아 명세의 `warnings` 로 정확히 같은 글만 허용함. 남은 것은 짝 없는 HI22 다섯 가운데 셋을 규칙 F 가 못 풂.
- 셋(`scratch/show_sparc.py` 로 봄): 0x26d4·0x22b4 는 한 갈래가 `ret; restore`(81c7e008 81e80000)로 끝나 "해독하지 못한 명령"; 0x1524 는 소비자가 분기 쪽(0x157c)에 있고 떨어지는 쪽은 `call _objc_getClass` 가 먼저.
- **보완(규칙 F2, `m6_sparc_set.py` 안의 새 `flow`; §1056 도구는 그대로)**:
  1. 떨어진 갈래가 `ret`(0x81c7e008)와 그 지연 슬롯의 `restore`(op 2, op3 0x3d)로 끝나면: `restore` 가 rd 를 읽으면 그것도 "읽는 명령"(LO10 이 아니므로 뒤에서 거부됨); 아니면 rd 가 `%o0–%o7`·`%l0–%l7`(8–23)일 때만 죽은 것으로 보고 갈래를 끝냄(창이 버려짐). `%i`·`%g` 는 거부.
  2. `call` 과 그 지연 슬롯을 지난 뒤: rd 가 부르는 쪽이 지키지 않는 레지스터(`%g1–%g4`·`%o0–%o5`·`%o7`)면 갈래를 끝냄(소비자를 만났는지와 무관); `%l`·`%i`(16–31)면 `call` 다음 다음 명령에서 **계속 따라감**(앞 규칙은 소비자를 지나면 여기서 멈춰 뒤의 소비자를 놓칠 수 있었음 — 내 규칙의 허점); 그 밖(`%g5–%g7`·`%sp`)은 거부.
  3. 소비자가 하나 이상이어야 하는 조건, 모든 소비자가 같은 (절, V)·같은 U·같은 내용이라는 조건은 그대로.
- 건전함: x 는 명령 하나이고 원본과 객체에서 재배치 칸 밖이 같음. 소비자 하나가 확인되면 원본의 h 는 hi22(U) 이고, 다른 갈래에서 값이 `call` 의 쓰이지 않는 인수로 넘어가더라도 두 쪽의 값이 같음. 따라간 모든 갈래의 소비자가 V 를 확인하므로 다른 V 의 소비자는 남지 않음.
- 회귀: 앞에서 규칙 F 로 푼 곳(§1056 의 열 곳, `audio_mix` 다섯, `KeyMap` 넷)이 같은 소비자로 풀리는지 시험에 넣음.

### 1058.9 규칙 F2 의 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 1 호출된 잎 함수가 `%o1` 을 그대로 두면 `call` 뒤의 다른 LO10 독자를 놓침 → 일반 규칙으로는 불건전 | 이론상 맞음. `call` 에서 갈래를 끝내지 않고 뒤까지 따라가도록 바꿈: 다시 쓰이기 전의 LO10 독자는 거부, `%o0`·`%o1` 의 다른 독자(돌려받는 값)만 허용 | ✅ 채택(1058.8 의 2 를 고침) |
| 1 독자가 레지스터를 LO10 의 주소로 쓰는지(저장할 값이 아닌지) 봐야 함 | §1056 `flow`·`rule_f` 는 "그 자리에 LO10 이 있음" 만 봄 — 코드를 읽어 확인 | ✅ `address_reader` 추가 |
| 1 분기 앞의 다른 제어 이동(fbcc·cbcc·jmpl 등)도 거부 | §1056 코드는 Bicc·call 만 봄 | ✅ `leaves` |
| 1 `call; restore` 꼬리 부름, 지연 슬롯 안의 제어 이동 거부 | `regs` 가 해독하지 않으므로 거부됨; 제어 이동은 따로 거부 | ✅ |
| 2 `ret; restore` 뒤 `%o`·`%l` 은 죽음; `%l`·`%i` 는 `call` 을 넘어 살고 `%g1–4`·`%o0–5`·`%o7` 은 아님 | `next-gcc-2.7.2/config/sparc/sparc.h` 의 `CALL_USED_REGISTERS` 첫 두 줄(1)과 16–29(0) | ✅ |
| 3 세 자리의 독자 0x2700·0x2300·0x157c | `scratch/show_sparc.py` 출력, 규칙 F2 의 결과와 같음 | ✅ |
| 4 구조체를 돌려주는 `call` 은 `call+8` 이 `unimp`; 거부 | `m0p792-abi2/out/sparc_O_c_call.s` 의 `unimp 8` | ✅ |

### 1058.10 결과(2026-12-22; 07 불변)
- 스테이지 `m6p1058-p01-stage`(999 파일 = 984 + 15), 실행 `m6p1058-sparc-p01`(10 명령 상태 0, 지문 앞 = 뒤 = §1018), 기록 `09_validation/reconstruction/m6-sparc-g4-1058-20261222.json`(82d02af1). **다섯 모두 첫 반복에서 지지됨**: `IODisplay`·`EventIO`·`IOEventSource` OBJECT_MATCH, `EventDriver`(다섯 자리)·`KeyMap`(네 자리) L1_RESOLVED_MATCH(규칙 F2). `KeyMap` 밖의 넷은 COMMON 할당 미확인. 합 17,556 B.
- 새 SPARC 글 셋(`sparc/ev_private.h`·`sparc/ConsoleSupport.h`·`machine/ev_private.h` 의 갈래)은 i386 글 그대로로 맞음. `sparc/driverTypesPrivate.h` 는 선언이 없는 최소 꼴; 원본의 선언은 바이트로 알 수 없음.
- 도구 `m6_sparc_set.py`(명세 방식)와 시험 8: §1054 의 다섯·§1056 의 셋을 다시 판정해 기록과 같고, 규칙 F2 가 §1056 의 자리들과 §826 `audio_mix` 다섯에서 앞 규칙과 같은 결과.
- 검증: `scratch/p1058/verify1058.py`(도구 없이; 공용 `scratch/m6v.py`) 21/21, `verify1057.py` 20/22(예측대로).
- 제 잘못: 1058.1 이 x86 `-M` 만 보아 `sparc/driverTypesPrivate.h` 를 빠뜨림(codex 가 찾음); 규칙 F2 의 첫 초안이 `call` 뒤 독자를 놓칠 수 있었음.
- 반영은 디스크(회당 약 1.4 GB)를 아끼려고 몇 묶음을 모아 한 번에 합니다.

## 1059. SPARC-M6-9 — D396: libDriver 의 남은 파일 가운데 오디오를 뺀 열다섯의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 2회; 07 불변, 실기는 컴파일만)

### 1059.1 사실(python; `scratch/closure.py` → `scratch/p1059/cl.json`, `scratch/mkspec.py`)
- 대상(행의 범위 합 43,840 B): `kernelDiskMethods`(428)·`IOConfigTable`(405)·`IODisk`(408)·`IOLogicalDisk`(409)·`IODiskPartition`(410)·`volCheck`(411, 메서드 없는 모듈)·`IODevice`(404)·`IODeviceDescription`(412)·`IODirectDevice`(413)·`IOEthernet`(422)·`IOSCSIController`(427)·`SCSIDisk`(429)·`SCSIDiskPrivate`(430)·`SCSIGeneric`(432)·`EventInput`(435).
- 의존 파일은 호스트 전처리기를 SPARC 정의(`m0p792-abi2` 의 cc 기록)로 돌려 끝까지 좇음(분석용, 판정에 쓰지 않음; §1058 에서 x86 `-M` 만 보아 놓친 것의 대책). 바탕 `m6p1058-p01-stage` 에 더할 것 40(소스 15, 머리 25), 모두 07 글. 풀리지 않는 이름 0.
- 명령 줄은 x86 표의 줄 그대로에서 `-arch`·출력 이름만 바꿈(`-DMACH_USER_API`·`-UKERNEL_PRIVATE` 도 x86 대로).
- SPARC 갈래가 있는 곳: `IODirectDevice.m` 의 `#elif sparc`. `IODiskPartition.m`·`IOConfigTable.m`·`volCheck.m`·`SCSIDiskPrivate.m` 은 `i386` 조건만 있어 SPARC 에서는 그 밖의 갈래.

### 1059.2 방법
명세 `10_tools/reconstruction/m6_sparc_specs/1059-pNN.json`, 도구는 §1058 의 `m6_sparc_set.py` 그대로. p01 은 07 글을 바꾸지 않음. 다른 단위만 원본 명령어를 근거로 글을 고쳐(07 밖 `scratch/p1059/texts/`) 다음 반복에서 그 단위만 다시 컴파일함. 고친 글이 조건(`#if sparc`) 밖에 있으면 x86 객체가 그대로인지 반영 전에 봄. x86 과 같은 경고만 명세에 적음.

### 1059.3 예측
i386 조건이 없는 `kernelDiskMethods`·`IODisk`·`IOLogicalDisk`·`IODeviceDescription`·`IOEthernet`·`IOSCSIController`·`SCSIGeneric`·`EventInput`·`IODevice` 는 대부분 첫 반복에 맞고, `IOConfigTable`·`IODirectDevice`·`IODiskPartition`·`volCheck`·`SCSIDisk`·`SCSIDiskPrivate` 에서 다른 곳이 나올 수 있음.

### 1059.4 검증과 하지 않는 것
`scratch/p1059/verify1059.py`(공용 `scratch/m6v.py`) + `verify1058.py`. 07 변경, 빌드 반영, 푸시는 하지 않음.

### 1059.5 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 1 여섯 파일의 SPARC 갈래(`nil` 반환, `initSPARC`, 첫 라벨 0, 꺼내기 5 등)가 원본과 맞음 | 따로 해독하지 않음; p01 의 바이트 비교에서 `IOConfigTable`·`IODiskPartition`·`IODirectDevice`·`volCheck`·`SCSIDisk` 는 맞음. `SCSIDiskPrivate` 는 codex 가 보지 않은 `initResources` 에서 다름 | ⚖️ |
| 2 SPARC 판 머리가 따로 필요한 증거 없음 | p01 이 모두 컴파일됨; 다만 1059.6 의 스레드 수 | ⚖️ |
| 3 **`sparc-412`·`413` 의 시작은 표에 범위로만 있는데 도구가 하한과 정확히 같아야 한다고 봄** | `sparc-objects.tsv` 의 두 행(0xf00c8aa8–0xf00c8c58, 0xf00c911c–0xf00c9318), 원본 0xf00c8c58·0xf00c9318 이 `save` 로 시작 | ✅ 도구가 하한–상한 안인지를 보도록 고침(정확히 알려진 행은 그대로) |
| 3 `volCheck` 는 `objc0`, `__bss` 는 미확인으로 남음 | p01 결과 "text+data supported (rule F), bss unverified" | ✅ |

### 1059.6 p01 의 결과와 다른 곳
- 실행 `m6p1059-sparc-p01`: 30 명령 상태 0. 경고는 네 단위가 x86(`s6ln-g2ba`)과 줄째 같음. `SCSIDisk` 는 여섯 줄이 더 있음: SPARC 에서 `SCSIStructInlines.h:168`·`209` 의 자연 정렬 갈래가 `prototypes.h` 보다 먼저 `bcopy` 를 부르기 때문(글은 07 그대로) → 그 줄들을 명세에 적어 허용.
- 바이트가 다른 함수 셋:
  1. `-[IODisk setLogicalDisk:]`(0xf00c6744): 원본은 `_nextLogicalDisk` 가 0 일 때만 저장. Darwin 0.1 `IODisk.m` 의 `#else GROK_APPLE` 글과 같음; `|| (diskId == nil)` 은 x86 에만 있음(§313).
  2. `-[SCSIDisk(Private) initResources]`: 원본은 `cmp %l4, 0; ble` 로 스레드 하나(x86 은 여섯). Darwin 의 `initResources` 가 `#if defined(i386) || defined(hppa)` MAX, 아니면 `NUM_SD_THREADS_MIN`(1). 원본의 `_thread` 는 `[6^v]` 라 배열 크기는 그대로.
  3. `-[IOEthernet performLoopback:]`(0xf00cb8ec): 길이에 14 를 더하는 명령이 `if (nb)` 뒤에 있음.
- `IODevice`(둘)·`IOSCSIController`·`EventInput` 의 "refs differ" 여섯 쌍은 바이트가 같고, L1 의 짝짓기가 원인: `join_low` 는 LO10 을 바로 앞의 같은 레지스터 HI22 가운데 위 22 비트가 같은 것과 짝짓는데, 재배치 항목이 가진 전체 값 V 가 다름(예: 0x98c 의 LO10 V=0x1dfc 를 0x960 의 HI22 V=0x1df8 과 짝지음; 진짜 짝은 분기 지연 슬롯의 V=0x1dfc). 객체에서는 두 값의 위 비트가 같아 드러나지 않고, 원본에서는 두 글자가 1 KB 경계의 양쪽에 있어 다르게 보임.

### 1059.7 규칙 J(짝짓기 잘못; 코딩 전 계획)
L1 이 "differs" 로 적은 리터럴 HI22/LO10 이 모두 다음을 만족할 때만 그 "differs" 를 없는 것으로 봄:
1. 그 자리들이 정확히 `join_low` 의 쌍 가운데 내용이 다른 쌍의 lo·hi 자리들이고, 그런 쌍은 모두 lo 의 전체 (절, V) 와 hi 의 전체 (절, V) 가 다름(흩어진 재배치 없음).
2. 그런 쌍의 lo 는 규칙 F2 로 풀린(ok) 짝 없는 HI22 의 소비자에 들어 있음(F2 가 같은 V·같은 U·같은 내용·레지스터 흐름을 확인).
3. 그런 쌍의 hi 는 (절, V) 가 같은 lo 와의 다른 쌍이 하나 이상 있고 그 내용이 같음.
그 밖의 참조(밖 이름·절 참조)의 "differs" 가 하나라도 있으면 적용하지 않음. 뒤는 규칙 F2 와 같은 길로 등급을 매기며 이름은 `L1_RESOLVED_MATCH`(OBJECT_MATCH 로 세지 않음).

### 1059.8 규칙 J 의 codex 교차검토 판정과 규칙 K(코딩 전 계획)
- codex: 규칙 J 의 조건 3("같은 V 의 다른 쌍이 하나 있음")만으로는, 잘못 짝지어진 HI22 가 먹이는 **다른** LO10 의 진짜 차이를 가릴 수 있음(글자 셋·블록 다섯의 반례). 내 검증: `join_low` 가 글자 차례로만 짝짓는 것을 코드에서 확인, 반례는 이론상 성립(그런 객체는 HI22 와 LO10 의 V 가 다른 쌍을 실제로 이루어야 하므로 GCC 가 만들지는 않음) → ✅ 채택: 조건 3 을 "그 HI22 자신도 다음 명령부터 규칙 F2 의 흐름 추적으로 모든 소비자가 확인될 것, 그리고 문제의 lo 가 그 소비자에 없을 것" 으로 바꿈.
- p02 에서 `EventInput` 만 남음: `-detachEventSources` 의 LO10(0xb28)이 `mov %l0, %l2` 로 복사된 HI22 값(0xa90)을 `%l2` 로 읽어 L1 이 짝을 못 찾음.
- **규칙 K(짝 없는 LO10)**: 짝 없는 리터럴 LO10 L 마다, 전체 (절, V) 가 같고 흩어지지 않은 HI22 h 가 있어 다음이 성립하면 확인된 것으로 봄. h 는 제어 이동의 지연 슬롯 밖에 있고, h 의 값을 담은 레지스터 **집합**을 모든 갈래로 좇음: `or %g0, r, r2`(mov) 이면 r2 를 더하고, 다시 쓰이면 뺌. 집합의 레지스터는 `%l`·`%i`(16–29)만 허용(그 밖으로 복사되면 거부; 그래서 `call` 을 넘어 살아 있음). `ret; restore` 에서는 `%l` 만 버려지고, 집합에 `%i` 가 있거나 `restore` 가 읽으면 거부. `mov` 가 아닌 모든 독자는 그 레지스터를 LO10 의 주소로 쓰는 명령이어야 하고, 규칙 F 와 같이 모두 같은 (절, V)·같은 U·같은 내용이어야 하며, L 이 그 가운데 있어야 함.
- codex 판정(규칙 K): L 에 닿는 **모든** 길에서 그 레지스터가 h 의 값이어야 함(다른 갈래가 `%l2` 에 다른 값을 넣을 수 있음) → ✅ 채택: h 에서 앞으로만 좇지 않고, L 을 담은 함수의 입구(`save`)에서 모든 갈래를 걸으며 집합을 지니고, L 에 닿았을 때 주소 레지스터가 집합에 없는 길이 하나라도 있으면 거부.
- 규칙 F2·J·K 를 지난 단위의 등급 이름은 모두 `L1_RESOLVED_MATCH`(D189 대로 따로 셈).

### 1059.9 결과(2026-12-22; 07 불변)
- p02(`m6p1059-p02-stage` 1,039 파일, 실행 `m6p1059-sparc-p02` 30 명령 상태 0, 지문 앞 = 뒤 = §1018)에서 **열다섯 모두 지지됨**. 기록 `09_validation/reconstruction/m6-sparc-g5-1059-20261222.json`(ca3b60f5).
  - OBJECT_MATCH 여덟: `kernelDiskMethods`·`IOConfigTable`·`IODisk`·`IOLogicalDisk`·`IODeviceDescription`·`SCSIDisk`·`SCSIDiskPrivate`·`SCSIGeneric`.
  - L1_RESOLVED_MATCH 넷: `IODiskPartition`·`IODirectDevice`·`IOSCSIController`·`EventInput`(`EventInput` 은 규칙 F2·J·K 모두 씀).
  - 텍스트·자료 지지, `__bss` 미확인 셋: `volCheck`·`IODevice`·`IOEthernet`(반영 때 CBI 로 판정).
- 고친 글 셋(07 밖 `scratch/p1059/texts/p02/`): 1059.6 의 셋. `IOEthernet.m` 의 것은 조건 없이 고쳐 x86 객체가 그대로인지 반영 전에 보아야 함(다르면 `#if sparc`).
- 행 경계: 세 파일이 빈틈없이 이어짐: `volCheck` 끝 = `IODeviceDescription` 시작 0xf00c8c58, 그 끝 = `IODirectDevice` 시작 0xf00c91b4(codex 가 말한 0xf00c9318 은 첫 함수가 아님).
- 도구: `m6_sparc_set.py` 에 행 범위, 경고 줄의 실행 폴더 이름(`@R`), 규칙 J·K; 시험 11. 바뀐 도구로 §1058 을 다시 판정해 다섯 상태가 같음.
- 검증: `scratch/p1059/verify1059.py` 52/52, `verify1058.py` 19/21(커밋 전; 도구 해시와 git, 도구를 고친 까닭).
- 제 잘못: §1058 의 판정 도구가 행 시작을 하한으로만 보았고, 규칙 J·K 의 초안이 각각 불건전했음(codex 가 찾음).

## 1060. SPARC-M6-10 — D396: 오디오 파일 아홉의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 3회; 07 불변, 실기는 컴파일만)

### 1060.1 사실
- 대상: `IOAudio`(440)·`AudioChannel`(441)·`AudioStream`(442)·`InputStream`(443)·`OutputStream`(444)·`AudioCommand`(445)·`audio_kern_server`(446)·`audio_server`(447)·`snd_server`(448). 명령 줄은 x86 표대로(`-DMACH_USER_API`), 의존 파일은 `scratch/closure.py` 로 좇음(풀리지 않는 이름 0), 바탕은 `m6p1059-p02-stage`.
- SPARC 에서 갈라지는 곳: `IOAudio.m:14-21` 은 ppc·i386 밖이면 `#error` → 시험 글에 `#elif defined (sparc)` / `#import "kernserv/sparc/spl.h"`(SDK 머리, 스테이지에 있음) 갈래만 더함. `AudioStream.m` 이 직접 읽는 `kernserv/i386/us_timer.h` 는 `sparc/` 판과 바이트째 같음(`diff`). `AudioChannel.m` 은 `sparc` 갈래(밖 변수 여섯 `AudioIn_*`·`AudioOut_*`, `vac_flush`)를 이미 가짐. `AudioStream.m:414` 의 짝수 맞춤은 `sparc || hppa`.

### 1060.2 방법과 예측
도구·규칙은 §1059 와 같음(명세 `1060-pNN.json`). 첫 반복에 `InputStream`·`OutputStream`·`AudioCommand`·`audio_kern_server`·`audio_server`·`snd_server` 는 맞을 것으로, `AudioChannel`·`AudioStream`·`IOAudio` 는 갈래 때문에 다를 수 있다고 봄. 다른 곳은 원본 명령어로만 고침.

### 1060.3 검증과 하지 않는 것
`scratch/p1060/verify1060.py` + `verify1059.py`. 07 변경·반영·푸시 없음.

### 1060.4 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| `AudioChannel` 의 DMA 변수·`vac_flush`, `AudioStream` 의 짝수 맞춤이 원본과 맞음 | p04 의 바이트 비교: 두 파일 텍스트 차이 0 | ✅ |
| **`AudioStream` 의 `clearForMix:` 조건이 원본과 반대** | 07 글 그대로 컴파일한 객체가 4,604 B 모두 원본과 같음 | ❌ 틀림 |
| `IOAudio` 의 `getHandler:` 는 SPARC 갈래와 맞음, 앞쪽 `#error` 말고는 다른 곳을 말하지 않음 | `getHandler:` 는 맞음. 그러나 `_setParameter:toInt:forObject:` 에 다른 곳이 있었음(1060.5) | ⚖️ |

### 1060.5 결과(2026-12-22; 07 불변)
- 반복 넷(p01–p04), 실행마다 명령 상태 0, 지문 앞 = 뒤 = §1018. 기록 `09_validation/reconstruction/m6-sparc-g6-1060-20261222.json`(046b5cdf; p04, 단위 10).
- 앞 회에서 남겨 둔 `IOEthernetDebugger.m`(행 423–425; 424 는 `_en_reset`)을 p04 에 더함: 07 글의 `sparc` 갈래 그대로 맞음.
- OBJECT_MATCH 넷: `InputStream`·`AudioCommand`·`audio_server`·`snd_server`. L1_RESOLVED_MATCH 셋: `AudioChannel`·`AudioStream`·`OutputStream`. 텍스트·자료 지지, `__bss` 미확인 셋: `IOAudio`·`audio_kern_server`·`IOEthernetDebugger`.
- 다른 곳과 고침:
  1. `IOAudio`·`AudioChannel`·`AudioStream`·`InputStream`·`OutputStream` 은 큐 매크로가 공개 SDK 의 `kernserv/queue.h` 꼴(§1056 의 `SCSIDiskThread` 와 같음) → 맨 앞 `-I@R/src/public_sdk`.
  2. `IOAudio.m`: `kernserv/sparc/spl.h` 갈래, 그리고 `_setParameter:toInt:forObject:` 의 입력 쪽 `case NX_SoundDeviceInputGainRight` 이 SPARC 원본에는 없음(점프 표의 그 칸 0xf00d8c40 이 기본 갈래 0xf00d9048) → `#if !sparc`. 시험 글 `scratch/p1060/texts/p04/`.
  3. `IOAudio` 의 첫 정적 함수(112 B)가 주인 없던 행 `sparc-439` 이므로 시작은 0xf00d6a84(`KeyMap` 의 끝).
- `IOAudio` 의 경고 넷: 앞 둘은 x86 과 같고(줄 번호만 다름) 뒤 둘은 `sparc` 갈래의 `getHandler:` 대입.
- 도구: `row_from`(이어진 앞 행부터 시작하는 파일). 바뀐 도구로 §1058·§1059 를 다시 판정해 상태가 같음.
- 검증: `scratch/p1060/verify1060.py` 37/37, 앞 `verify1059.py` 는 1059 의 커밋 전 상태를 보므로 도구 해시와 git 두 줄만 BAD.
- 제 잘못: p03 의 주석에 점프 표 주소를 눈대중으로 잘못 적음(python 으로 다시 구해 고침).

## 1061. SPARC-M6-11 — D396: objc-runtime 열넷의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 4회; 07 불변, 실기는 컴파일만)

### 1061.1 사실
- 대상: 행 463–474·476·477 = `HashTable`·`List`·`Object`·`Protocol`·`except`·`hashtable`·`maptable`·`objc-class`·`objc-errors`·`objc-globaltext`·`objc-zone`·`objc-load`·`objc-runtime`·`objc-sel`. 어셈블리 `objc-msg.s`(475)와 자료만 있는 `objc-globaldata`·`objc_vers` 는 뺌. 원본 모듈 기록이 있는 것 여덟(그 가운데 넷은 메서드 0 → `objc0`), 없는 것 여섯(`plain`).
- 명령 줄은 x86 표대로 `-O`(libDriver 와 달리 `-O3` 가 아님). SPARC 에서 수준이 다른지는 바이트로 봄.
- 의존 파일은 `scratch/closure.py` 로 좇음(풀리지 않는 이름 0), 바탕 `m6p1060-p04-stage`.
- SPARC 에서 갈라질 수 있는 곳: `objc-config.h:19`(hppa·i386·m68k 만), `objc-class.m:1465-` 의 스레드 상태(hppa·i386·m68k 만), `objc-private.h:130`, `except.c`(hppa), `objc-runtime.m:914`(m68k).

### 1061.2 방법, 예측, 검증
도구·규칙은 앞 회와 같음(명세 `1061-pNN.json`). 예측: 작은 것은 첫 반복에 맞고, `objc-class`·`objc-runtime`·`except` 는 갈래 때문에 다를 수 있음. 검증 `scratch/p1061/verify1061.py` + `verify1060.py`. 07 변경·반영·푸시 없음.

### 1061.3 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| SPARC 커널은 스레드 상태 갈래가 필요 없음(`OBJC_COLLECTING_CACHE` 꺼짐), `except.c` 는 잠금 초기값 0·아래로 자라는 스택 갈래, `objc-runtime.m:914` 의 C 글은 꺼 둠 | p03 에서 세 파일이 07 글 그대로 원본과 같음 | ✅ |
| (말하지 않음) 컴파일 선택지의 차이 | p02 에서 드러남(1061.4) | 놓침 |

### 1061.4 결과(2026-12-22; 07 불변)
- p01 은 컴파일은 되었으나 `HashTable.o` 와 `hashtable.o` 가 대소문자만 달라 수집되지 않음(실행 `m6p1061-sparc-p01` 은 쓰지 않음; 도구가 이런 명세를 거부하도록 함). p02(x86 줄 그대로)는 둘만 맞음: 원본의 잎 함수가 `save` 없이 `retl` 로 끝남.
- **SPARC 의 objc-runtime 은 `-O` 이고 `-fno-omit-frame-pointer` 가 없음**: 그 선택지만 뺀 p03 에서 열넷 모두 지지됨. libDriver(`-O3 -fno-omit-frame-pointer`)·커널 C(D183)와 다른 선택지이며, 근거는 열네 파일의 바이트.
- 기록 `09_validation/reconstruction/m6-sparc-g7-1061-20261222.json`(c3d92cff): OBJECT_MATCH 아홉(`Object`·`Protocol`·`except`·`hashtable`·`objc-errors`·`objc-globaltext`·`objc-zone`·`objc-load`·`objc-sel`), L1_RESOLVED_MATCH 넷(`HashTable`·`List`·`maptable`·`objc-class`), bss 미확인 하나(`objc-runtime`). 글은 모두 07 그대로.
- 행 경계: 열네 파일이 0xf00ea1dc 부터 행 477 의 끝까지 이어지고 빈 곳은 `objc-msg.s`(행 475)뿐.
- 경고: `except`·`objc-class` 는 x86 과 같음; `hashtable` 은 x86 의 한 줄(544)이 SPARC 에서 없음.
- 검증: `scratch/p1061/verify1061.py` 50/50. 바뀐 도구(`out`·`drop`)로 §1058–§1060 을 다시 판정해 상태가 같음; 시험 13.

## 1062. SPARC-M6-12 — D396: §1058–§1061 의 마흔넷을 SPARC 빌드에 반영(코딩 전 계획, 2026-12-22; 연속 10회의 5회; 실기는 컴파일만)

### 1062.1 사실(python; `scratch/p1062/facts1062.py` → `_facts.out`)
- 단위: §1058 다섯 + §1059 열다섯 + §1060 열 + §1061 열넷 = 44. 앞 탐침의 상태: OBJECT_MATCH 24, L1_RESOLVED_MATCH 13, `__bss` 미확인 7.
- `m3p1057-cc` 의 객체 323 + 44: 두 번 정의 없음, 겹치는 정의 없음; 정의 없는 이름 221 → 172·376 → 327(풀린 것 70, 새로 생긴 것 21); COMMON 크기 충돌 없음, 새 이름 `__NXUncaughtExceptionHandler` 하나.
- 스테이지: `m3p1057-stage` 984 + 새 파일 123 = 1107, 앞 파일은 그대로. 123 의 원천: 07 에 이미 있는 것 115, 시험 글 여덟(고친 `.m` 넷, SPARC 전용 머리 넷).
- `__bss` 추론(`zerofill_sparc.analyse`): `volCheck` [0xf01330a0,0xf01330b4), `IODevice` [0xf0133030,0xf0133050), `IOEthernetDebugger` [0xf01330c8,0xf01330d8), `IOAudio` [0xf01330d8,0xf01330e0), `audio_kern_server` [0xf01330e0,0xf01330e4), `objc_runtime` [0xf0133ce8,0xf0133cf0) 여섯은 하나로 정해짐(검사 모두 참, 음성 대조 걸림). `IOEthernet`(4 B)은 도구가 `__text` 자리를 이름으로 얻지 못해 멈춤 → 탐침 판정의 자리(ObjC 기록에서 얻은 것)를 주어 같은 분석을 함. 예측: `generalFuncsPrivate` 의 끝 0xf01330c4 와 `IOEthernetDebugger` 의 앞 0xf01330c8 사이의 4 B.

### 1062.2 x86 확인(07 을 고치기 전)
고칠 `.m` 넷을 x86 줄(`s6ln-g2ba` 의 셋, `s6ln-g5a` 의 `IOAudio`)로 컴파일해, 받아들인 x86 객체와 절 머리·바이트·재배치·비디버그 기호가 같은지 봄(§1054 의 `IONetwork` 와 같은 견줌). 실행 `m6p1062-x86-a`·`-b`, 스테이지는 그 두 스테이지의 사본에서 글만 바꾼 것. 다르면 그 글을 `#if sparc` 로 감쌈.

### 1062.3 07 의 변경
1. `IODisk.m`·`Kernel/SCSIDiskPrivate.m`·`Kernel/IOEthernet.m`·`Kernel/IOAudio.m` = 탐침 글과 바이트째 같게. PROVENANCE 네 행(해시와 한 구절), MODIFICATIONS 네 행, `06_reconstruction/evidence/x86-*.md` 넷에 문단.
2. SPARC 전용 머리 넷은 `07_kernel/nextdev_private/`(git 밖)의 새 경로: `bsd/dev/sparc/ev_private.h`, `bsd/dev/sparc/ConsoleSupport.h`, `bsd/dev/sparc/machine/ev_private.h`(x86 스테이지가 읽는 `bsd/dev/machine/ev_private.h` 는 고치지 않음), `driverkit/sparc/driverTypesPrivate.h`. PROVENANCE·MODIFICATIONS 행 넷씩. 앞 셋은 Darwin 0.1 의 i386 글과 거의 같음을 적음(D030).

### 1062.4 도구
1. `stage_sparc.py --plan 1062`: 더할 파일은 표 파일 `stage_sparc_add/1062.json`({스테이지 경로: [07 원천, SHA]} 123 행)로 읽음. 고정 매니페스트 `m3p1057-stage`(3c27e288), `precheck_1062`(앞 파일 그대로 + 123, 파일마다 넷 → 492 항목). 관문 `sparc1057`(되돌린 나무에서 `--plan 1057` 스테이지) → 103.
2. `pre1062_tree.py` + `pre1062.json`: 07 의 여섯 글(`.m` 넷, 문서 둘)을 앞 바이트로 되돌리고 새 머리 넷을 뺌.
3. 반영 도구 `m6_sparc_adopt.py`(설정 파일 `m6_sparc_specs/1062-adopt.json`; 다음 반영에도 씀): 실행 `m3p1062-cc` = `m3p1057-cc` 의 644 줄(접두만 바꿈) + 명세 넷의 88 줄(출력 `V1062__M6__<이름>.o`). 명령 732·EXPECT 367.
   받아들임 조건: 고정 입력·기록·지문·무결성·명령 목록; 스테이지 = `m6p1061-p02-stage` 와 파일째 같음; 관문; 앞 323 객체가 `m3p1057-cc` 와 같음(폴더 이름이 든 ObjC 객체는 `canon`)과 로그; 44 는 탐침 객체와 `canon` 이 같고 이 실행에서 `m6_sparc_set.judge` 로 다시 판정해 앞 기록과 같음; bss 일곱은 `reference-inferred` 이고 알려진 자리와 서로 겹치지 않음 → CBI; 이름 셈 위와 같음; `__bss` 객체 40 → 47.
   장부: M6 ObjC 모듈 9/73 + 이번 모듈(모듈 기록 있는 파일만), 등급 따로 셈.

### 1062.5 회귀와 검증
관문 103; 앞 반영 비교(§1057)를 되돌린 나무에서 다시 돌려 도구 해시 밖이 같음; 시험(앞 40 + 새 둘). 검증 `scratch/p1062/verify1062.py` + `verify1061.py`. 푸시·링크·부팅 없음.

### 1062.6 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 1 07 의 글이 바뀌면 x86 관문과 `pre1055_tree` 의 문서 해시가 깨지고, 여섯 글을 되돌리고 새 머리 넷을 뺀 나무 안에서 돌리면 충분 | 관문 103 이 그 나무에서 모두 참; `verify1062.py` 가 나무의 여섯 글을 커밋 58f289be4 의 글과 견줌 | ✅ |
| 2 `sparc1057` 블록은 1057 블록 앞, 나무로 들어간 뒤 | `cmd_gates` 의 1055·1057 블록을 읽음; 실행 결과 참 | ✅ |
| 3 §1061 p02 와 p03 은 스테이지가 같아 선택지 차이를 스테이지로 못 잡음; 단위마다 실행·출력 이름·객체 해시를 견주고, 대소문자만 다른 출력 이름을 막고, bss 는 새 객체에서 음성 대조까지 다시, `IOEthernet` 의 자리는 ObjC 판정에서 | 명세·기록의 해시를 설정에 고정하고 `same_as`·`probe_ok`·`units` 의 소문자 검사·`infer` 로 넣음 | ✅ 채택 |

### 1062.7 결과(2026-12-22)
- **x86 확인에서 `IOEthernet.m` 의 탐침 글이 x86 바이트를 바꿈**(`__text` 크기는 같고 차례가 다름). 두 아키텍처를 함께 만족하는 한 글을 셋(`arg`·`argrev`·`inarg`) 시험했으나 없음 → `#if sparc` 로 나눔. 그 글로 SPARC 탐침을 다시 하고(`1062-p01`, 기록 `m6-sparc-g5b-1062-20261222.json` 75358958, 상태는 §1059 와 같음) x86 객체 넷이 모두 그대로임을 기록(`m6-sparc-x86-1062-20261222.json` 885735d9).
- 07: `.m` 넷, PROVENANCE 여덟 행·MODIFICATIONS 여덟 행·근거 문서 넷의 문단; SPARC 머리 넷은 `nextdev_private/`(로컬).
- 스테이지 `m3p1062-stage` 1107 파일·사전 검사 492/492·매니페스트 fe90aa7c; 관문 103 모두 참. 실행 `m3p1062-cc`: 732 명령 상태 0, 객체 367, 지문 앞 = 뒤 = §1018.
- 기록 `09_validation/reconstruction/m6-sparc-g47-adopt-1062-20261222.json`(b5d8b21a; 두 번 바이트째 같음) **받아들임**: 앞 323 객체는 319 가 바이트째, 4 가 실행 폴더 이름 밖에서 같음; 마흔넷 = OBJECT_MATCH 24, L1_RESOLVED_MATCH 13, CODE+BSS_INFERRED 1(`IOEthernetDebugger`), L1_RESOLVED+BSS_INFERRED 6(`volCheck`·`IODevice`·`IOEthernet`·`IOAudio`·`audio_kern_server`·`objc-runtime`).
- `IOEthernet` 의 `__bss` 는 예측대로 [0xf01330c4,0xf01330c8). `generalFuncsPrivate` 의 끝부터 `audio_kern_server` 까지 자리 넷이 텍스트 차례대로 빈틈없이 이어짐.
- 장부: **M6 ObjC 모듈 73 가운데 47(OBJECT_MATCH 24, L1_RESOLVED_MATCH 15, CBI 2, L1_RESOLVED+BSS_INFERRED 6), 남음 26**; 모듈 기록 없는 파일 여섯 OBJECT_MATCH; M6 바이트 13,164 + 138,484 = 151,648. M4·M5 그대로.
- 회귀: §1057 비교를 되돌린 나무에서 다시 돌려 `stage_sparc.py` 해시만 다름; 시험 출력 43 개 OK.
- 검증: `scratch/p1062/verify1062.py`(도구 없이) 23/23.
- 제 잘못: (1) 실행을 118 초 제한 안에서 기다리다 끊어, 남은 단계(기다림·수집·지문)를 `finish.sh` 로 이어 함(실기 실행은 영향 없음). (2) 첫 SPARC 꼴 시험은 입력 파일이 많아 실기 인수 한도에 걸림(`m6p1062-sparc-eth`, 쓰지 않음).
- 열린 것: COMMON 할당, 링크 때의 이름·절 차례, x86 전체 재빌드(글 넷이 더해짐; 객체 넷만 확인).

## 1063. SPARC-M6-13 — D396: 커널 `driverkit/`·`bsd/dev/` 의 절대 경로 모듈 열둘의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 6회; 07 불변, 실기는 컴파일만)

### 1063.1 사실
- 대상 행 231–243·245–247: `objc_support`·`autoconfCommon`·`KernLock`·`KernBus`·`KernBusMemory`·`KernBusInterrupt`·`KernDevice`·`KernDeviceDescription`·`KernStringList`·`driverServerXXX`·`SCSIDiskKern`·`SCSIGenericKern`. 행 241·243(주인 없음)의 기호(`_kern_IOMapLockShmem`·`_kern_IOUnMapLockShmem`·`_kern_IOMapSparcDeviceMemory`·`_kern_IOGetDeviceConfig`)는 07 `driverServerXXX.m` 의 `sparc` 갈래에 있음 → 이 파일은 행 240–243.
- `driverServerServer.c`(행 244)는 MIG 산출물이고 07 의 것은 `-arch i386` 으로 만든 것 → SPARC 는 `-arch sparc` 로 다시 만들어야 함. 이 절의 뒤 반복 또는 다음 회.
- 원본 모듈 이름은 절대 경로(`/private/Net/seaport/release/.sources/Sources6/mk_proj/mk-183.34/driverkit/…`). x86 은 실기의 심볼릭 링크로 재현했고(D033; `#line` 은 쓰지 않음) SPARC 접두의 링크는 사용자 작업(§1050).

### 1063.2 방법
- 스테이지 파일은 07 글 **끝에** `# <줄> "<원본 모듈 이름>"` 한 줄만 더한 탐침 글: 모듈 이름은 파일을 다 읽은 때의 이름에서 오므로(계획 296 의 진단) 앞쪽의 따옴표 include·경고·디버그 줄은 그대로. **탐침에만 쓰고 07 에는 넣지 않음**; 반영은 링크가 생긴 뒤 그 줄 없이 다시 컴파일해 판정함.
- `m6_sparc_set.py`: x86 표의 `@ABS/` 는 스테이지의 `src/src/` 로 바꿈. 선택지는 x86 표대로 `-O3 -fwritable-strings`(다르면 바이트로 정함).
- 바탕 `m3p1062-stage`, 의존 파일은 `closure.py`(풀리지 않는 이름 0). 글이 다르면 원본 바이트가 요구하는 만큼만 `scratch/p1063/texts/pNN/` 에서 고침.
- 검증 `verify1063.py` + `verify1062.py`.

### 1063.3 codex 교차검토(읽기 전용) 판정
순서를 어김(내 잘못): 첫 질문이 넓어 시간 초과가 났고, 좁힌 질문의 회신을 받기 전에 p01 을 컴파일함. p02 부터는 회신 뒤임.

| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| `kern_IOMapLockShmem`·`kern_IOUnMapLockShmem`·`kern_IOMapDeviceMemory`·`kern_IOMapSparcDeviceMemory` 는 07 의 sparc 갈래와 실행상 차이 없음 | p05 의 객체가 네 함수에서 원본 바이트와 같음 | ✅ |
| space ID 비트에 관한 주석이 식과 다름 | `driverServerXXX.m` 의 식 `phys & 0x0f`, 원본 0xf0090f94 `and %i2, 0xf`; 주석만 다르고 바이트에 영향 없음 | ✅(고치지 않음) |
| `kern_IOGetDeviceConfig` 는 비교하지 않음 | sparc 갈래에 있고(파일의 820 행 뒤) p05 에서 원본과 같음 | ⏭️ |

### 1063.4 결과(2026-12-22; 07 불변)
- p01 은 `cache_spec_t` 가, p02 는 `IOSPARCInterruptList` 등이 SPARC 에 선언되지 않아 일부가 컴파일되지 않음(두 실행은 수집되지 않아 쓰지 않음). p03 부터 모두 컴파일됨.
- **수준은 `-O2`**: x86 표의 `-O3` 로는(p03) 아홉이 다름(정적 함수·앞선 함수가 인라인됨). `-O2` 로(p04) 열이 지지됨. libDriver 의 `-O3`, objc-runtime 의 `-O` 와 다름. `-O` 는 해 보지 않음.
- 원본 바이트가 요구한 글의 차이 넷(p05; 07 에는 아직 넣지 않음):
  1. `machdep/sparc/pmap.h` 에 `cache_spec_t`(0·1·2; 원본 0xf0090958–0xf0090964 이 넘기는 값, 이름은 i386 과 같은 Darwin 의 것).
  2. `driverkit/sparc/driverTypesPrivate.h` 에 `IO_NUM_SPARC_INTERRUPTS` 128·`IO_NUM_SPARC_MEMORY_RANGES` 16(원본 0xf0091014·0xf009109c 의 비교값)과 두 배열형. 이름은 07 글이 쓰는 것.
  3. `driverServerXXX.m`: EISA 함수 다섯(`_kern_IOGetEISADeviceConfig` … `_kern_dev_map_port_com`)이 SPARC 원본에도 있음(0xf009053c–0xf009093c, 1,024 B) → `#ifdef i386` 를 `#if defined(i386) || defined(sparc)` 로.
  4. `SCSIDiskKern.m`: `sdread`·`sdwrite` 의 `sll` 자리가 `SCSIDisk_dev` 의 요소가 구조체일 때만 원본과 같음(꼴 여섯을 따로 비교, 실행 `m6p1063-sparc-sd`). 머리글에 이미 있는 `SCSIDisk_dev_t`(`struct buf *physbuf`)를 씀. x86 객체가 그대로인지는 반영할 때 확인해야 함.
- 기록 `09_validation/reconstruction/m6-sparc-g8-1063-20261222.json`(0e45279f): OBJECT_MATCH 다섯(`objc_support`·`KernLock`·`KernBusInterrupt`·`KernStringList`·`driverServerXXX`), L1_RESOLVED_MATCH 셋(`KernBusMemory`·`KernDevice`·`KernDeviceDescription`), bss 미확인 넷(`autoconfCommon`; 규칙 F `KernBus`·`SCSIDiskKern`·`SCSIGenericKern`). 25,952 B.
- 행 경계: 열이 0xf008c328 부터 0xf0091118 까지 이어짐 → `driverServerServer` 는 [0xf0091118, 0xf0091f3c); 뒤의 둘은 0xf00936ac 까지.
- 경고: 네 파일의 줄이 x86 과 접두만 다르고 같음.
- 도구 `m6_sparc_set.py`: `@ABS/`, `swap`(선택지 바꿈), `class`(파일 이름과 다른 클래스의 표지; `KernBusMemory` 의 첫 판정은 이 가정이 틀려 거부된 것). 시험 14. §1058–§1062 의 다섯 명세를 다시 판정해 상태가 같음.
- 한계: 탐침 글은 모듈 이름을 끝줄로 맞춤. 반영은 SPARC 접두의 링크(사용자 작업)가 생긴 뒤이며 원장은 그대로 47/73.
- 검증: `scratch/p1063/verify1063.py` 47/47. 앞 검증기 `verify1062.py` 20/23: 두 기록의 도구 해시(바뀐 `m6_sparc_set.py` 하나)와 커밋 뒤의 git 상태.

## 1064. SPARC-M6-14 — D396: `driverServerServer`(SPARC MIG 판)와 `sparc/` 상대 경로 모듈 둘의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 7회; 07 불변, 실기는 컴파일만)

### 1064.1 사실
- 행 244 `driverServerServer`: §1063 의 경계로 [0xf0091118, 0xf0091f3c). 원본의 루틴 표 0xf0112304 는 39칸, 채워진 것은 2718–2727·2730–2738 로 `driverServer.defs` 의 `sparc` 갈래와 같음. SPARC MIG 산출물은 §812 의 실행 `m3p812-mig4` 에 이미 있음(`-arch sparc`, 선택지는 x86 산출물과 같음) → 실기에서 다시 만들지 않음. 이 글은 `IOSPARCMemoryRange` 형이 필요함.
- 행 459 `sparc/IOSPARCDirectDevice.m`(56 B): 범주 둘. `SPARCPrivate` = `initSPARC`(`IOMalloc(4)`, 첫 낱말에 3)·`freeSPARC`(`IOFree(…, 4)`), 둘 다 self 를 돌려줌; `IOSPARCDirectDevice` 는 메서드 없음. 3 은 07 `IODirectDevicePrivate.h` 의 열거 `SPARC`.
- 행 460 `sparc/IOSPARCDeviceDescription.m`(32 B): 클래스 `IOSPARCDeviceDescription : IODeviceDescription`, `getDeviceInfo`(+0x24 를 읽음)·`setDeviceInfo:`(+0x24 에 씀, self). 선언은 SDK `driverkit/sparc/IOSPARCDeviceDescription.h` 와 같음(+0x20 `_sparc_private`, +0x24 `_device_info`).
- 참조: 같은 모양의 Darwin 0.1 `libDriver/ppc/IOPPCDirectDevice.m`. SPARC 판은 참조 나무에 없음.

### 1064.2 방법
- 글: MIG 산출물은 그대로. 두 `.m` 은 원본 바이트와 SDK 선언에서 새로 적음(D024/D030; 첫째는 Darwin 의 PPC 판과 거의 같다고 머리에 적음). `scratch/p1064/texts/p01/` 에만 둠. `driverTypesPrivate.h` 에 `IOSPARCMemoryRange` 를 더함.
- 명령 줄: `driverServerServer` 는 x86 줄의 `-O3` 을 `-O2` 로(§1063). 두 모듈은 x86 행이 없으므로 같은 폴더 계열의 `IODirectDevice` 줄(`-O3`)에서 이름만 바꿈(도구에 `like` 칸).
- 예측: 셋 다 첫 반복에 지지됨. 검증 `verify1064.py` + `verify1063.py`.

### 1064.3 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| MIG 산출물의 `_X_IOGetDeviceConfig`·`_X_IOMapSparcDeviceMemory`·`driverServer_server` 는 원본과 구조 차이 없음 | p01 의 객체가 원본 바이트와 같음 | ✅ |
| 형 셋(`IOSPARCMemoryRange`·`IOSPARCInterruptList`·`IOSPARCMemoryMap`)이 07 의 머리글에 없고, 계획은 하나만 더하므로 부족함 | 07 의 머리글에는 셋 다 없음(맞음). 배열형 둘은 §1063 의 탐침 글과 바탕 스테이지 `m6p1063-p05-stage` 에 이미 있음(`scratch/p1063/texts/p03/…/driverTypesPrivate.h`) → 더할 것은 하나 | ⚖️ |

### 1064.4 결과(2026-12-22; 07 불변)
- 예측대로 첫 반복 p01 에서 셋 다 OBJECT_MATCH: `driverServerServer`(글 3,620 B·자료 344 B, 0xf0091118), `IOSPARCDirectDevice`(56 B), `IOSPARCDeviceDescription`(32 B). 기록 `09_validation/reconstruction/m6-sparc-g9-1064-20261222.json`(d152a485).
- 행 231–247 은 §1063 과 합해 0xf008c328 부터 0xf00936ac 까지 빈 곳 없이 이어짐.
- 경고: `driverServerServer` 의 `convert_port_to_dev` 넷(x86 산출물과 같은 종류), `IOSPARCDeviceDescription` 의 "method definition … not found" 아홉과 "incomplete implementation"(SDK 머리글이 선언한 메서드를 원본도 구현하지 않음: 원본 메서드 목록은 둘뿐). 명세에 줄 그대로 적음.
- 수준: `driverServerServer` 는 `-O2`, 두 모듈은 libDriver 와 같은 `-O3`. 두 모듈은 부를 곳이 없는 작은 함수라 수준을 가르는 증거는 아님.
- 도구: `like`(x86 행이 없는 단위가 다른 단위의 줄을 빌림). 시험 15. §1058–§1063 의 여섯 명세를 다시 판정해 상태가 같음.
- `driverServerServer` 와 §1063 의 `objc_support` 는 모듈 기록이 없어 링크 없이도 반영할 수 있음. 반영은 `SPARCFrameBufferDisplay` 와 함께 다음 반영 회에서.
- 검증: `scratch/p1064/verify1064.py` 20/20(처음 18/20: 독립 검증기가 `표 - 2700×4` 꼴 참조의 자리를 32비트로 접지 않은 것과, 외부 참조가 없는 파일을 거부한 것; 검증기 쪽을 고침). 앞 검증기 `verify1063.py` 45/47: 바뀐 도구의 해시와 커밋 뒤의 git 상태.

## 1065. SPARC-M6-15 — D396: `bsd/dev/sparc/` 의 이벤트 원천 셋의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 8회; 07 불변, 실기는 컴파일만)

### 1065.1 사실
- 대상: 행 381 `EventSrcPCKeyboard`(4,060 B), 382 `EventSrcPCPointer`(2,136 B), 383–385 `PCPointer`(532 B, 0xf00c09c8–0xf00c0bdc). 07 에 같은 이름의 i386 글이 있음(D030/D032). 원본 모듈 이름은 절대 경로 `…/bsd/dev/sparc/<이름>.m` → §1063 의 끝줄 방식.
- 원본 ObjC 기록(`scratch/objcdump.py`)의 차이:
  - `EventSrcPCKeyboard`: 메서드 27 과 필드가 i386 과 같은 차례.
  - `EventSrcPCPointer`(396 B): 필드 `deviceLock`·`pointerDevice`·`lastPointerEvent`(unsigned)·`resolution`·`buttonMode`·`pointerScaling`. i386 의 `lastTimestamp`·`resScaling`·`dxRemainder`·`dyRemainder`·`inverted` 와 `setResolution:`·`setInverted:` 이 없음.
  - `PCPointer`(300 B): 필드 `target` 하나, `getIntValues`·`setIntValues`·`getInverted` 없음. `probe:` 가 `sprintf`·`setName:` 을 부름(i386 글에는 주석으로 남아 있음).
  - 이벤트 구조의 비트는 `b6 b1 b1 b8 b8`(i386 글은 `b1 b1 b6 b8 b8`).
- 바이트에서 읽은 `EventSrcPCPointer` 의 다른 본문:
  - `dispatchPointerEvent:`: 0x1000000 비트 → `EV_LB`(4), 0x2000000 비트 → `EV_RB`(1). `time = timeStamp >> 24`; `dt` 는 `lastPointerEvent` 가 0 이면 2, 아니면 `time - lastPointerEvent`. `dt <= 1` 이고 정적 정수(0xf0120cc8)가 0 이 아니면 그것을 0 으로 하고 잠금을 풀고 돌아감; 아니면 1 을 더함. 그 뒤 `scalePointerInX:…`, `lastPointerEvent = time`, 단추 처리는 i386 과 같음.
  - `scalePointerInX:…`: `dt == 0` 이면 2. `velocity = delta * 62 / (res * dt)`. 첫 문턱을 넘을 때만 표를 찾아 `*dxp = dx * scale`, `*dyp = dy * scale`.

### 1065.2 방법
- 글: i386 글에서 원본이 요구하는 차이만 고친 SPARC 판(`scratch/p1065/texts/pNN/src/bsd/dev/sparc/`)과 SPARC 머리글(`nextdev_private/bsd/dev/sparc/` 에 놓일 것). 명령 줄은 x86 행의 줄에서 폴더 이름만 바꿈(`like` 의 확장), 수준은 §1063 처럼 `-O2` 에서 시작.
- 예측: `PCPointer` 는 첫 반복에 맞음, `EventSrcPCPointer`·`EventSrcPCKeyboard` 는 몇 번 고쳐야 함.
- 검증 `verify1065.py` + `verify1064.py`.

### 1065.3 codex 교차검토(코딩 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| `over:` 는 `dt`, `lastPointerEvent` 가 0 이면 2; `time` 은 첫 이벤트에서도 `timeStamp >> 24` 의 아래 낱말 | 1065.1 의 해석과 같고, 그 해석으로 적은 p02 의 객체가 원본 바이트와 같음 | ✅ |
| 배율은 부호 없는 나눗셈이고 첫 문턱과 같으면 배율을 하지 않음 | 같은 까닭 | ✅ |

### 1065.4 결과(2026-12-22; 07 불변)
- p01: `PCPointer` 지지. `EventSrcPCPointer` 는 메서드 하나(배율을 변수에 담지 않고 표를 두 번 읽음), `EventSrcPCKeyboard` 는 키 코드·기본 키맵·`_wserver_on` 만 다름.
- p02: 셋 다 지지. 기록 `09_validation/reconstruction/m6-sparc-g10-1065-20261222.json`(9a691271): L1_RESOLVED_MATCH 둘(`EventSrcPCKeyboard` 4,060 B·`EventSrcPCPointer` 2,136 B), `PCPointer`(532 B) 는 bss 미확인.
- `EventSrcPCKeyboard` 의 SPARC 차이: 키 코드 0x63·0x6e shift, 0x4c control, 0x13 alt, 0x78·0x7a command; 이름 `TYPE5Keyboard0`; 전역 `_wserver_on`(0xf0120aec, `__data`)을 `becomeOwner:` 에서 1, `relinquishOwnership:` 에서 0 으로 함.
- 기본 키맵: 원본 0xf00f8e90 의 858 B 를 i386 키맵 파일의 형식대로 푼 것(키 128, 특수 키 9; 풀어서 858 B 가 정확히 끝남)을 C 로 씀(`scratch/p1065/mk2.py`). 원본 파일 이름은 모름.
- 새로 적은 글: `bsd/dev/sparc/` 의 `.m` 셋·`PCKeymap.c`·머리글 셋(`PCPointer.h`·`PCPointerDefs.h`·`EventSrcPCPointer.h`). `EventSrcPCKeyboard.h`·`PCKeyboardDefs.h`·`kbd_entries.h` 는 i386 것을 그대로 씀(필드가 같음).
- 수준은 `-O2`(§1063 과 같음; 다른 수준은 해 보지 않음). 경고는 `EventSrcPCKeyboard` 의 열 줄로 x86 과 접두만 다름.
- 도구: `source`(같은 이름의 SPARC 파일). 시험 16. §1058–§1064 의 일곱 명세를 다시 판정해 상태가 같음.
- 반영은 SPARC 접두의 링크 뒤.
- 검증: `scratch/p1065/verify1065.py` 20/20. 앞 검증기 `verify1064.py` 18/20: 바뀐 도구의 해시와 커밋 뒤의 git 상태.

## 1066. SPARC-M6-16 — D396: `driverkit/sparc/` 의 세 모듈의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 9회; 07 불변, 실기는 컴파일만)

### 1066.1 사실
- 대상: 0xf00c2f04–0xf00c4620 의 연속 5,916 B. `autoconf_sparc`(행 397–398, 3,460 B), `SPARCKernBus`(행 399–402, 1,792 B), `SPARCKernDeviceDescription`(행 403, 664 B). 바로 앞 0xf00c2eec–0xf00c2f04 는 이미 반영한 `ledma.c` 의 `_debugger_le_init`.
- 대응 글: `autoconf_i386.m`(07, D030), Darwin 의 `autoconf_ppc.m`(`Dynamic` 키·`autoConfigTables`·내장 버스), `PPCKernBus.m`. `SPARCKernDeviceDescription` 에 대응하는 글은 없음.
- `autoconf_sparc` 가 i386 과 다른 점(바이트): 수를 읽는 함수(`KernDeviceDescription.m` 의 `parsenum` 과 같은 모양), 언제나 1 을 돌려주는 판 검사, 버스 이름은 `Bus Type` + `KernBus`, `Dynamic`·`Prom Name`·`Instance` 키, `findDeviceinfoForDevice(이름, 번호)` 와 `addDeviceInfo:`·`setDeviceInfo:`, `my_audio_config`.
- `__data` 0xf0121450–0xf012e578 의 53,544 B 는 `_static_KERNBOOTSTRUCT`: Darwin 의 `machdep/ppc/kernBootStruct.h` 와 필드 자리가 거의 같고(0xa4 에 낱말 하나가 더 있음), 0x1128 에 기본 설정표 11 개(2,228 B). 어느 파일의 것인지는 바이트로 정할 수 없음; Darwin 의 `autoconf_ppc.m` 이 내장 설정표를 같은 파일에 두므로 `autoconf_sparc.m` 에 둠.

### 1066.2 방법
- 글과 머리글은 `scratch/p1066/texts/pNN/`, 수준은 §1063·§1065 와 같은 `-O2`, 모듈 이름은 끝줄 방식. `SPARCKernBus`·`SPARCKernDeviceDescription` 은 x86 행이 없으므로 `KernBus` 의 줄을 `like` 로 씀.
- 예측: `SPARCKernDeviceDescription` 이 먼저 맞고, `autoconf_sparc` 는 몇 번 고쳐야 함.
- 검증 `verify1066.py` + `verify1065.py`.

### 1066.3 codex 교차검토(컴파일 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| `checkSharedIrqLevels` 의 증가는 바이트 단위 | 0xf00c3f98 의 `ldub`·`stb`; 글의 형이 `unsigned char *` | ✅(글과 같음) |
| `_deviceHandler` 는 첫 잠금 호출의 지연 슬롯에서 읽고, 목록 포인터는 개수가 0 이어도 읽음 | 0xf00c4310 의 명령 차례; 글이 그렇게 적힘 | ✅(글과 같음) |
| `isIRQ` 는 이른 반환 뒤에 다시 불림 | 0xf00c43ac 의 두 번째 `call local` | ✅(글과 같음) |

세 해석이 틀렸다는 지적은 없었고, 두 모듈은 첫 반복에 원본과 같음.

### 1066.4 결과(2026-12-22; 07 불변)
- p01: `SPARCKernBus`·`SPARCKernDeviceDescription` 지지, `autoconf_sparc` 는 `_configureDriver` 만 다름. p02: 선언 차례. p03: 내 오독을 고침(`Prom Name` 이 없으면 pseudo 로 봄; 분기의 목적지가 `mov 1`). 남은 차이는 레지스터 둘의 맞바꿈.
- 진단 실행 `m6p1066-sparc-d01`·`d02`(`-dl`): 두 변수의 우선순위가 1904 대 1898. 조건문을 `if … else if …` 로 나눈 두 형식(w1·w2)이 모두 같은 바이트; w1 을 고름. 어느 형식이 원래 글인지는 정할 수 없음.
- p04: 셋 다 지지. 기록 `09_validation/reconstruction/m6-sparc-g11-1066-20261222.json`(4b1a65a5): `autoconf_sparc` L1_RESOLVED_MATCH(3,460 B, `__data` 54,565 B), `SPARCKernBus` 는 bss 4 B 미확인(1,792 B), `SPARCKernDeviceDescription` OBJECT_MATCH(664 B).
- 새 머리글: `driverkit/sparc/SPARCKernBus.h`·`SPARCKernDeviceDescription.h`·`machdep/sparc/kernBootStruct.h`(필드 이름 일부는 잠정). 이미 반영한 `sparc_init.c` 는 같은 자료를 `struct kernboot` 로 봄(그대로 둠).
- `static_KERNBOOTSTRUCT` 의 53,544 B 는 원본 바이트와 같으나, 이 파일이 그것을 정의한다는 것은 확인되지 않음(1066.1).
- `parsenum` 은 `KernDeviceDescription.m` 의 글 그대로이고 BSD 의 `strtoul` 에서 온 것; 반영할 때 고지를 판단해야 함(D017, 사용자).
- 수준은 `-O2`(다른 수준은 해 보지 않음). 경고는 `autoconf_sparc` 의 두 줄(`parsenum` 의 `const`).
- 도구: `like` 가 폴더 이름이 있는 줄도 받음. 시험 17. 앞의 여덟 명세를 다시 판정해 상태가 같음.
- 반영은 SPARC 접두의 링크 뒤.
- 검증: `scratch/p1066/verify1066.py` 20/20. 앞 검증기 `verify1065.py` 18/20: 바뀐 도구의 해시와 커밋 뒤의 git 상태.

## 1067. SPARC-M6-17 — D396: `swapgeneric`·`kmGraphics` 의 SPARC 탐침(코딩 전 계획, 2026-12-22; 연속 10회의 10회; 07 불변, 실기는 컴파일만)

### 1067.1 사실
- `swapgeneric`: 행 333 은 `_setconf`(0xf00a6f40)부터지만 파일은 앞 행의 `_getDefaultRoot`(0xf00a6e5c)부터임: 그 문자열 `getDefaultRoot: invalid boot struct`(0xf011b130)가 이 파일의 `__data` 안(표 `genericconf` 0xf011b108 의 바로 뒤, `setconf` 의 문자열 앞)에 있음. 0xf00a6e5c–0xf00a7620, 1,988 B.
- i386 글(07, Darwin 의 글과 고지)과 다른 점: 부팅 구조의 검사와 SCSI 디스크 찾기가 `getDefaultRoot()` 에 있음; 표는 `sd`·`en` 둘; `name[3]` 이 `*` 이면 `name[4]` 를 씀; 찾지 못했을 때의 문구; 마지막 `printf` 없음; `initrootnet` 이 `gc` 가 네트워크가 아니면 표를 훑어 `path_findnodebyname` 을 부르고 그 값을 쓰지 않음.
- `kmGraphics`: 0xf00bd880–0xf00bdce4, 1,124 B. i386 글과 다른 점: `kmLocalizeString` 없음; 패널 자리 410·328(1120×832 화면의 가운데는 404·328).
- **§1066 의 내 잘못**: `getDefaultRoot` 는 0xa4 를 `KERNBOOTMAGIC` 과 견주고 0xaf(0xac 의 아래 바이트)를 씀 → `magicCookie` 는 0xa4, `rootdev` 는 0xac(i386 과 같음)이고, `kernBootStruct.h` 의 0xa4·0xa8 필드 이름이 바뀌어 있음. 바이트에는 영향 없음. 초기값은 0xa4 가 3, 0xa8 이 `KERNBOOTMAGIC`.

### 1067.2 방법
- 글은 `scratch/p1067/texts/pNN/`, 수준 `-O2`, 끝줄 방식. 고친 머리글로 `autoconf_sparc` 도 다시 컴파일해 상태가 그대로인지 봄.
- 회차 뒤의 정리: 끝난 계획 §1043–§1067 의 보관, HANDOFF·메모리 갱신.
- 검증 `verify1067.py` + `verify1066.py`.

### 1067.3 codex 교차검토(컴파일 전, 읽기 전용) 판정
| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 두 메서드의 값을 8 비트로 줄여 견주고, 바깥 조건도 줄인 값을 씀; 첫 찾기가 실패하면 `%l2` 를 초기화 없이 읽음 | 0xf00a6e5c 의 `and …, 0xff` 와 되돌이 조건; 글이 `unsigned char` 변수이고 초기화가 없음 | ✅(글과 같음) |
| 표를 훑은 뒤 `cp` 는 끝 항목이고 그 빈 이름의 첫 바이트를 읽음 | 0xf00a7470 의 고리 뒤 `ldub [%o0]`; 글이 같은 동작 | ✅(원본의 결함을 그대로 둠) |

### 1067.4 결과(2026-12-22; 07 불변)
- p01: 다른 것은 `setconf` 의 `root on` 문구 자리(물어본 이름에도 찍음)와 `kmGraphics` 의 곱셈 순서뿐. p02: 둘 다 지지.
- 기록 `09_validation/reconstruction/m6-sparc-g12-1067-20261222.json`(ad123104): `swapgeneric` 1,988 B(bss 4 B 미확인), `kmGraphics` 1,124 B 와 `__const` 16,020 B(패널 그림과 글꼴은 i386 머리글 그대로; bss 3,781 B 미확인), `autoconf_sparc` 는 고친 머리글로도 L1_RESOLVED_MATCH.
- `swapgeneric` 의 글은 i386 글에서 고친 것이라 그 고지(APSL·NeXT)를 그대로 둠. `kmGraphics` 의 가로 자리 410 은 1120 화면의 가운데에 6 을 더한 것으로 적음(잠정).
- 원본의 결함 셋을 그대로 옮김: `getDefaultRoot` 가 지역 배열의 주소를 돌려줌(경고 한 줄), 초기화하지 않은 값을 문구에 찍음, `initrootnet` 이 찾은 결과를 쓰지 않음.
- 도구: `start`(첫 행의 안에서 파일이 시작하는 정확한 자리). 시험 18. 앞의 아홉 명세를 다시 판정해 상태가 같음.
- **M6 의 남은 모듈 26 가운데 21 은 탐침이 지지됨(반영은 링크 뒤; 상대 경로 둘은 링크 없이 가능), 5 는 탐침 전**: `km`·`kmDevice`·`TYPE5Keyboard`·`SUNMouse`·`SPARCFrameBufferDisplay`.
- 검증: `scratch/p1067/verify1067.py` 22/22(첫 실행 21/22 는 검증 도우미가 행 안에서 시작하는 파일을 몰랐던 것). 앞 검증기 `verify1066.py` 18/20: 바뀐 도구의 해시와 커밋 뒤의 git 상태.
