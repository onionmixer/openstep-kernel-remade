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

## 보관된 세부 계획 색인 (§11–789, §791–1000)

§11–244 는 절 번호·내용을 바꾸지 않고 `02_plan/plans/` 의 보관 파일 세 개로 옮겼다(2026-10-03, 사용자 결정 D026). §245–320 도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-245-320.md` 로 옮겼다(2026-10-05, 사용자 지시 “완료된 작업은 완료 문서로 분리”). 기존 인용 "RECONSTRUCTION_PLAN.md N"(N = 11–244)은 아래 색인의 보관 파일에서 같은 번호 절을 찾는다. §321–373 도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-321-373.md` 로 옮겼다(2026-10-07, 사용자 지시 “완료된 작업은 완료 문서로 분리해도 됩니다”; 이 묶음 안의 진단 메모 §341·365·369·371 도 함께 옮김 — 이어지는 진단은 §374). §374 부터는 이 파일 끝에 이어 쓴다. 옮김 검증: 보관 파일 본문을 이어 붙이면 원래 줄과 같음(Python, 아래 숫자). §374–408(x86 마무리, L2·L3)과 §409–436(m68k M0–M3)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-374-408.md`·`plans/RECONSTRUCTION_PLAN-409-436.md` 로 옮겼습니다(2026-10-09, 사용자 지시 “완료된 작업은 알맞게 정리”). 이 옮김의 검증(Python): 두 보관 파일의 본문 1162·1736 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 63 줄을 더한 것과 같습니다. §437 부터는 이 파일 끝에 이어 씁니다. §437–447·§449–457(m68k M3 끝·M5)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-437-457.md` 로 옮겼습니다(2026-10-15, 사용자 지시 “완료된 내용은 정리”). §448 은 멈춘 절(사용자 결정 대기)이라 본문에 남겼습니다. 이 옮김의 검증(Python): 보관 파일 본문 1348 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 21 줄을 더한 것과 같습니다(색인 제목·머리 문단 두 줄 고침 포함). §458 부터는 이 파일 끝에 이어 씁니다. §448·§458–469(m68k M5 의 `ns_timer`·`in_pcb`…`nfs`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-448-469.md` 로 옮겼습니다(2026-10-16, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 에서 완료된 내용은 정리합니다”). §448 은 §468·§469 로 끝나 함께 옮겼습니다. 이 옮김의 검증 숫자는 아래 python 검사로 냈습니다(보관 본문 1343 줄). §470 부터는 이 파일 끝에 이어 썼습니다. §470–482(m68k M5 의 남은 객체 조사와 `kern_exit`…`miniMon`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-470-482.md` 로 옮겼습니다(2026-10-23, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 이 옮김의 검증(python): 보관 본문 1707 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 13 줄과 "현재 상태와 다음 일" 절을 더한 것과 같습니다(색인 제목·머리 문단 고침 포함). §483 부터는 이 파일 끝에 이어 썼습니다. §483–494(m68k M5 마무리)와 §495–508(m68k M4 시작)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-483-494.md`·`plans/RECONSTRUCTION_PLAN-495-508.md` 로 옮겼습니다(2026-10-24, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 이 옮김의 검증(python): 두 보관 본문이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 26 줄을 더하고 "현재 상태와 다음 일" 절의 M4 항목을 새로 쓴 것과 같습니다(색인 제목·머리 문단 고침 포함). §509 부터는 이 파일 끝에 이어 씁니다. §509–523(m68k M4: `mem`·`libc.s`·`monitor.s`·`machargs`·`in_cksum`·`in_bootp`)과 §525–538(`autoconf`·`kern_machdep`·`kdp_machdep`·`clock`·`nextdbgasm`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-509-523.md`·`plans/RECONSTRUCTION_PLAN-525-538.md` 로 옮겼습니다(2026-10-26, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). §524(`np.c`)는 1997 `nextdev/dma.h` 배치에 대한 사용자 결정을 기다리는 멈춘 절이라 본문에 남겼습니다(§448 과 같은 처리). 이 옮김의 검증(python): 두 보관 본문 1069·604 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 29 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §539 부터는 이 파일 끝에 이어 씁니다. §524(`np.c` — §543–549 에서 끝남)·§539–549(`machine_clock`·1997 `dma.h`·`dma.c`·`np.c`)와 §550–566(사운드 `snd_rcv`…`snd_dspqueue`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-524-549.md`·`plans/RECONSTRUCTION_PLAN-550-566.md` 로 옮겼습니다(2026-10-30, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리”). 진행 중인 §567–569(`fd_subr.c`)는 본문에 남겼습니다. 이 옮김의 검증(python): 두 보관 본문 509·686 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 줄들을 빼고 색인 29 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §567 부터는 이 파일 끝에 이어 썼습니다. §567–579(floppy `fd_subr`·`fd_io`·`fd_driver`·`fd_cmds`)·§580–600(`next/machdep.c` 와 전체 `mon/global.h`)·§601–614(행 300–302·263·314·313 의 작은 단위들)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-567-579.md`·`plans/RECONSTRUCTION_PLAN-580-600.md`·`plans/RECONSTRUCTION_PLAN-601-614.md` 로 옮겼습니다(2026-10-30, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”). 진행 중인 §615–616(`pagemove` 와 함수 표 나눔)은 본문에 남겼습니다. 이 옮김의 검증(python): 세 보관 본문 457·615·789 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 그 1861 줄을 빼고 색인 48 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 다음 후보 줄을 고친 것과 같습니다. §617 부터는 이 파일 끝에 이어 씁니다. §615–622(`pagemove`·함수 표 나눔·`trap.c` 첫 진단·1997 `struct pcb`)·§623–636(`pcb.c`·`trap.c`)·§637–642(64 비트 보조 함수·`kernel_pmon.c`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-615-622.md`·`plans/RECONSTRUCTION_PLAN-623-636.md`·`plans/RECONSTRUCTION_PLAN-637-642.md` 로 옮겼습니다(2026-10-31, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”). 진행 중인 절은 없습니다. 이 옮김의 검증(python): 세 보관 본문 456·529·289 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §615 앞의 빈 줄과 그 뒤 1276 줄을 빼고 색인 28 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜와 다음 후보 줄 날짜를 고친 것과 같습니다. §643 부터는 이 파일 끝에 이어 씁니다. §643–655(`snd_stream`·`snd_unix`·`st`·1997 `scsi_ctrl`·`sg`)·§656–674(`sf_access`·`sd`·`scsi`·`sc`·`zscom`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-643-655.md`·`plans/RECONSTRUCTION_PLAN-656-674.md` 로 옮겼습니다(2026-11-01, 사용자 지시 “02_plan/RECONSTRUCTION_PLAN.md 문서를 알맞게 정리해주세요.”; §664·§671 은 절 제목이 없어 색인에 없고, §663·§670 안의 결과 절로 함께 옮겨짐). 진행 중인 절은 없습니다. 이 옮김의 검증(python): 두 보관 본문 616·744 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §643 앞의 빈 줄과 그 뒤 1361 줄을 빼고 색인 30 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜·다음 후보 줄·SPARC 줄을 고친 것과 같습니다. §675–689(m68k M4 의 `if_bus`·`km`·`od`·`pmap`·`ev`)와 §723–729(`ev_ioctl`·`if_en`·`ev_kbd`)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-675-689.md`·`plans/RECONSTRUCTION_PLAN-723-729.md` 로 옮겼습니다(2026-11-03, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”; §680·§684 는 절 제목이 없어 색인에 없고, §679·§683 안의 결과 절로 함께 옮겨짐). §690–722(다른 세션의 `ev_mouse` 단위 진단)는 그 단위가 아직 받아들여지지 않아 본문에 남겼고, 이어지는 이 세션의 §730–733 도 본문에 있습니다(§448·§524·§567 과 같은 처리; §723–729 는 그 사이에 끼어 있어 따로 옮김). 이 옮김의 검증(python): 두 보관 본문 1223·763 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §675 앞의 빈 줄과 그 뒤 1223 줄, §723 앞의 빈 줄과 그 뒤 763 줄을 빼고 색인 20 줄을 더하고 색인 제목·머리 문단·"현재 상태와 다음 일" 의 제목 날짜와 받아들인 객체·다음 후보·이벤트 단위 줄을 고친 것과 같습니다. §734 부터는 이 파일 끝에 이어 씁니다. §690–789(이미 따로 보관한 §723–729 제외)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-690-722.md`·`plans/RECONSTRUCTION_PLAN-730-739.md`·`plans/RECONSTRUCTION_PLAN-740-754.md`·`plans/RECONSTRUCTION_PLAN-755-771.md`·`plans/RECONSTRUCTION_PLAN-772-777.md`·`plans/RECONSTRUCTION_PLAN-778-789.md` 로 옮겼습니다(2026-11-09, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §690–722 는 그 단위를 §736 에서 받아들였으므로 함께 옮겼습니다. §759·§780 은 절 제목이 없어 색인에 없고, §758·§779 안의 결과로 함께 옮겨졌습니다. 이 옮김의 검증(python): 여섯 보관 본문의 줄을 이어 붙이면 §690 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 8 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §690 앞의 빈 줄과 그 뒤 줄을 빼고 색인 줄을 더하고 색인 제목·이 문단을 고친 것과 같습니다. §790 부터는 이 파일 끝에 이어 씁니다. §791–908(SPARC M0·M2·M3·M5)도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-791-795.md`·`plans/RECONSTRUCTION_PLAN-796-808.md`·`plans/RECONSTRUCTION_PLAN-809-817.md`·`plans/RECONSTRUCTION_PLAN-818-841.md`·`plans/RECONSTRUCTION_PLAN-842-865.md`·`plans/RECONSTRUCTION_PLAN-866-889.md`·`plans/RECONSTRUCTION_PLAN-890-908.md` 로 옮겼습니다(2026-11-16, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 일곱 보관 본문의 줄을 이어 붙이면 §791 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 6 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §791 앞의 빈 줄과 그 뒤 줄을 빼고 색인 118 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 다음 후보 줄을 고친 것과 같습니다. §909 부터는 이 파일 끝에 이어 씁니다. §909–924(SPARC M5 다섯째 묶음: `disk_label`·`if_vtrip`·`tty` 의 탐침과 반영(D228–D230), `kern_prot` 넷째–여섯째 탐침(D231 보류), 남은 범위 조사, M5 잔여 `kalloc`·`ns_timer` 의 탐침과 반영(D232·D233), `kern_xxx` 탐침(D234))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-909-924.md` 로 옮겼습니다(2026-11-17, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). 진행 중인 §925(D234 반영, 독립 검증 남음)와 §790(SPARC 총괄 계획)은 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 2030 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §909 앞의 빈 줄과 그 뒤 2030 줄을 빼고 색인 16 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §925 와 그 뒤 절은 이 파일 끝에 이어 씁니다. §925–935(SPARC M5 잔여 `kern_xxx`·`vm_unix`·`mach_process` 의 탐침과 반영(D234–D236), M4 범위 조사(D237·D238), 첫 M4 단위 libc 문자열 함수 여섯의 탐침과 반영(D239–D242))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-925-935.md` 로 옮겼습니다(2026-11-22, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 1113 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §925 앞의 빈 줄과 그 뒤 1113 줄을 빼고 색인 11 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §936–943(SPARC M4 의 앞 구간: 64 비트 도우미의 탐침과 `dihelp.c` 반영(D243–D251), 앞 구간 꼬리 `sparclib.s` 의 탐침과 반영(D252–D254), 트랩 표·시작·창 처리 `locore.s` 의 탐침과 반영(D255·D256))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-936-943.md` 로 옮겼습니다(2026-11-23, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 919 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §936 앞의 빈 줄과 그 뒤 919 줄을 빼고 색인 8 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §944–954(SPARC M4 의 가운데 구간: 범위 조사(§944, D257), 어셈블리 덩어리 `midasm.s` 의 탐침과 반영(§945·§946, D258·D259), 작은 키 C 일곱의 탐침(§947, D260; §949, D263)과 `checksum_16`·`ufs_machdep` 반영(§948, D261·D262), `kern_machdep`·`vm_machdep`·`mem`·`cons` 반영(§950, D264), `in_cksum` 의 RTL 덤프 진단·제자리 탐침·반영(§951–§953, D265–D267), 남은 단위 조사(§954, D268))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-944-954.md` 로 옮겼습니다(2026-11-27, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 786 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §944 앞의 빈 줄과 그 뒤 786 줄을 빼고 색인 11 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §955–972(SPARC M4 가운데 구간 M4-c 의 이어짐: 객체 통째 적격 다섯의 07 글 그대로 탐침(§955, D269; 지지 안 됨), 작은 넷 `next_table`·`next_exception`·`APM`·`miniMonMachdep` 의 바이트 탐침과 반영(§956·§957, D270·D271), `unix_startup` 의 탐침과 반영(§958·§959, D272·D273), 어셈블리 조각 `EventShmemLock.s`·`zsasm.s` 의 탐침과 반영(§960·§961, D274·D275), 남은 M4-c 다시 살핌(§962, D276), `kern_softint` 묶음의 탐침과 `kern_softint.c`·`machdep.c` 반영(§963·§964, D277–D279), `in_cksum` 구간(행 sparc-283)의 탐침과 `intr_iom.c` 반영(§965·§966, D280–D283), zs 묶음의 단위·경계 사실과 E `espdma` 탐침·반영(§967·§968, D284–D286), ZC 의 자료 경계·바이트 탐침(§969, D287), `_zslevel6intr` RTL 진단(§970, D288), `register short v` 단위 경로 탐침(§971, D289), `zs_common.c` 반영(§972, D290))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-955-972.md` 로 옮겼습니다(2026-12-04, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 1390 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §955 앞의 빈 줄과 그 뒤 1390 줄을 빼고 색인 18 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §973–982(SPARC M4 가운데 구간 M4-c 의 이어짐: zs 묶음 ZA 의 바이트 탐침과 `zs_async.c` 반영(§973·§974, D293–D295), `scsi_control.c` 묶음의 나눔 조사(§975, D296), T·C 바이트 탐침과 `scsi_transport.c`·`scsi_control.c` 반영(§976·§977, D297–D299), SC 바이트 탐침(RTL 진단으로 뒤집은 if/else)과 S1 꼴 `scsi_config.c` 반영(§978·§979, D300–D303), R 바이트 탐침과 R1 꼴 `scsi_resource.c` 반영(§980·§981, D304·D305), S 바이트 탐침과 RTL 진단(함수 11/13 맞음, `_scsi_mname` 이 남아 D311 로 멈춤; §982, D306–D311))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-973-982.md` 로 옮겼습니다(2026-12-06, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 보관 본문 1155 줄이 원래 줄과 같고, 남은 본문은 원래 파일에서 §973 앞의 빈 줄과 그 뒤 1155 줄을 빼고 색인 10 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §983–990(SPARC M4 가운데 구간 M4-c 의 이어짐: ESP 나눔 조사와 바이트 탐침(p32 에서 닫음; §983·§984, D313–D319), 남은 M4 다시 셈(§985·§990, D320·D325), fb 조각의 탐침과 F4 네 파일 반영(§986·§987, D321·D322), sendsig 조각의 탐침과 `unix_signal.c` 반영(§988·§989, D323·D324))와 §991–1000(le 조각의 탐침과 `lebuffer.c`·`ledma.c` 반영(§991·§992, D326·D327), kdp 조각의 탐침과 `kdp_machdep.c` 반영(§993·§994, D329·D330), sparc-354 조각의 탐침과 `consconf.c`·`dma.c` 반영(§995·§996, D332·D333), 남은 M4 다시 셈(§997, D335), 마우스 조각에서 peek/poke 조각으로 바꿈(§998, D336·D337), peek/poke 조각의 탐침과 F4 네 파일 반영(§999·§1000, D337·D338))도 같은 방식으로 `plans/RECONSTRUCTION_PLAN-983-990.md`·`plans/RECONSTRUCTION_PLAN-991-1000.md` 로 옮겼습니다(2026-12-08, 사용자 지시 “RECONSTRUCTION_PLAN.md 문서에서 진행이 완료된 내용은 기존의 규칙처럼 정리해주세요.”). §790(SPARC 총괄 계획)은 지금도 따르는 계획이라 본문에 남겼습니다. 이 옮김의 검증(python): 두 보관 본문 956·1231 줄의 줄을 이어 붙이면 §983 부터 파일 끝까지의 원래 줄에서 묶음 사이의 빈 줄 1 개를 뺀 것과 같고, 남은 본문은 원래 파일에서 §983 앞의 빈 줄과 그 뒤 줄을 빼고 색인 18 줄을 더하고 색인 제목·이 문단·"현재 상태와 다음 일" 의 제목 날짜와 SPARC 줄을 고친 것과 같습니다. §1001 부터는 이 파일 끝에 이어 씁니다.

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

## 현재 상태와 다음 일 (2026-12-08)

- m68k 는 M7·M8 까지 끝났습니다. 지금의 07 로 한 번에 다시 만든 커널이 원본과 바이트 단위로 같고(§787, run `m7p787-cc1`·`m7p787-ln1`), QEMU 에서 Workspace 까지 부팅합니다(§788). 아래 2026-11-03 항목의 m68k 수치(M5 206/208, 코드 차이가 남은 객체 2 개, M4 67 개)는 그 시점의 기록이며, 지금은 M5 코드 검증 208/208, M4 76 개입니다.
- SPARC 는 §790 총괄 계획에 따라 M0·M2·M3 를 마치고, M5 는 보류 둘만 남기고 M4 를 진행 중입니다(§791–1000 은 보관). M5 221 단위 집계는 OBJECT_MATCH 189 + CODE+BSS_INFERRED 28 + L1_RESOLVED_MATCH 2, 남은 2(`kern_prot`(D231 보류)·`ip_output`(보류))이고, M5 잔여 다섯 단위(§919)는 모두 받아들였습니다(`kalloc`·`ns_timer` 는 CODE+BSS_INFERRED §921·§923, `kern_xxx`·`vm_unix`·`mach_process` 는 OBJECT_MATCH §925·§928·§930). M4 는 §931 에서 범위를 정했고(M4 198,596 B, M6 219,116 B), 앞 구간 [0xf0002000, 0xf000885c) 의 원본 기호 82 를 모두 받아들였습니다(SPARC M4 장부 82, 모두 OBJECT_MATCH: libc 문자열 함수 6 §935(D239·D240·D242), 64 비트 도우미 14 `dihelp.c` §939(D251), 앞 구간 꼬리 30 `sparclib.s` §941(D254), 트랩 표·시작·창 처리 32 `locore.s` §943(D256)). 가운데 구간 M4-c(0xf0094288–0xf00c5f30, §944 에서 범위 조사)에서는 어셈블리 덩어리 224 `midasm.s` §946(D259)와 작은 키 C 일곱(`checksum_16`·`ufs_machdep` §948(D261·D262), `kern_machdep`·`vm_machdep`·`mem`·`cons` §950(D264), `in_cksum` §953(D267; §951 RTL 덤프 진단, §952 제자리 탐침))을 받아들여 SPARC M4 장부가 82 → 306 → 309 → 322 → 323 입니다(모두 OBJECT_MATCH). §954 조사에서 M4-c 의 키 있는 행 57(33,524 B)이 남았고, 객체 통째 탐침 적격 다섯(m68k `next_table`·`next_exception`·`APM`·`miniMonMachdep`, x86 `unix_startup`)을 찾았습니다. 이어 §955–972 에서 작은 넷 §957(D271)·`unix_startup` §959(D273)·`EventShmemLock.s`·`zsasm.s` §961(D275)·`kern_softint.c`·`machdep.c` §964(D278·D279; `machdep` 13 은 CODE+BSS_INFERRED)·`intr_iom.c` §966(D282·D283)·`espdma.c` §968(D286)·`zs_common.c` §972(D290; §970 RTL 진단으로 `register short v`)를 받아들여 SPARC M4 장부가 323 → 341 → 343 → 351 → 366 → 380 → 383 → 392(OBJECT_MATCH 379 + CODE+BSS_INFERRED 13)입니다. 이어 §973–982 에서 ZA `zs_async.c` §974(D294)·C·T `scsi_control.c`·`scsi_transport.c` §977(D298; §975 나눔 조사)·SC 의 S1 꼴 `scsi_config.c` §979(D302·D303; §978 RTL 진단으로 뒤집은 if/else)·R1 꼴 `scsi_resource.c` §981(D305; 12 이름 모두 CODE+BSS_INFERRED)를 받아들여 SPARC M4 장부가 392 → 413 → 418 → 422 → 434(OBJECT_MATCH 409 + CODE+BSS_INFERRED 25)입니다. §982 S(`scsi_control.c` 묶음 넷째 단위) 탐침은 함수 11/13 까지 맞추고 `_scsi_mname` 이 남아 D311 로 멈췄고, 이어진 §983–§984 의 ESP 나눔 조사와 바이트 탐침도 p32(MATCH 57/58, `_esp_reconnect` 의 레지스터 배정이 남음)에서 닫았습니다(D319; 07·장부 불변). 이어 §985–1000 에서 fb 네 파일 `fbutil.c`·`cg14.c`·`sx.c`·`s24.c` §987(D322)·`unix_signal.c` §989(D324)·le 두 파일 `lebuffer.c`·`ledma.c` §992(D327)·`kdp_machdep.c` §994(D330; Darwin 0.1 ppc 고지, 14 이름 CODE+BSS_INFERRED)·`consconf.c`·`dma.c` §996(D333)·peek/poke 네 파일 `peekpoke.c`·`memlist.c`·`devpath.c`·`obio.c` §1000(D338; `peekpoke`·`memlist` 의 8 이름 CODE+BSS_INFERRED)를 받아들여 SPARC M4 장부가 434 → 442 → 444 → 449 → 463 → 472 → 491(OBJECT_MATCH 444 + CODE+BSS_INFERRED 47)입니다. §997 다시 셈에서 남은 M4 는 582 항목·134,336 B(§1000 받아들임 전)였고, 마우스 조각(sparc-394)은 ObjC `bsd/dev/sparc/SUNMouse.m` 과 한 컴파일 단위라 peek/poke 조각으로 바꾸었습니다(§998, D337). §983–§996 은 커밋했고(D320·D328·D331·D334), §997–§1000 은 커밋하지 않았습니다. 다음 단위는 사용자 결정 대기이며, M9(L4 회귀 시험)는 보류입니다(D181).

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

## 2001. m68k FPSP — D347: legacy NS 3.x 원본 파일과 원래 빌드 절차(2026-12-15)

계획 번호 2001 은 이 포크의 작업이 위 흐름의 번호와 겹치지 않도록 띄운 번호입니다. 근거 기록은 `06_reconstruction/evidence/m68k-fpsp-legacy.md` 입니다.

### 2001.1 사실
- 원본 m68k 커널의 FPSP 영역은 [0x409ab9c, 0x40a5510) `__text` 43380 B 와 `__data` 36 B(0x40b30ec)입니다. 지금까지는 계획 767–771 의 혼성 `fpsp.s` 가 이 영역을 맡았습니다. 그 내용은 NeXTMach 줄 51.05 %, 바이트에서 쓴 코드와 `.word` 48.95 % 입니다.
- legacy NS 3.x 코드베이스의 `mk/machdep/m68k/fpsp/` 에는 Motorola `.sa` 41 개(Makefile `SA`), `fpsp.sa`, `conv.c`, `Makefile` 이 있습니다.
  - 이것을 그 Makefile 그대로 빌드하면 `__text` 43444 B 가 됩니다.
  - 4.2 와 다른 곳은 `skeleton.sa` 하나뿐입니다. 4.2 는 로컬 `copyout`/`copyin` 사본 없이 커널의 `_copyout`/`_copyin` 을 부릅니다.
  - 이 세 줄을 고치면 `__text` 43380 B·`__data` 36 B 가 되고, 원본과 재배치 자리 밖 차이가 0 입니다.

### 2001.2 방법
- **원본 파일**: `07_kernel/legacynext/mk/machdep/m68k/fpsp/` 에 44 파일을 그대로 둡니다. 고친 것은 `skeleton.sa` 의 `plan 2001` 표시 세 곳뿐입니다.
- **생성**: `10_tools/reconstruction/gen_fpsp.py` 가 다음을 합니다.
  - 호스트에서 `conv.c` 를 고치지 않고 빌드합니다(`conv_shim.c`: 겹치는 `strcpy`).
  - `07_kernel/v183.34/m68k/generated/fpsp/<m>.s` 와 `fpsp.h` 를 씁니다. `--check` 로 비교합니다.
- **스테이지**: `stage_m68k.py --plan 2001` 입니다.
  - `M4FILES[2001]` 에서 `fpsp.s` 를 뺍니다.
  - `M4HEADERS[2001]` 에서 07 `fpsp.h` 를 뺍니다.
  - `OVLFROMDIR` 로 `generated/fpsp/` 를 2001 부터 올립니다.
  - `EXCEPTS[2001]` 은 848 과 같습니다.
  - 2001 미만 계획의 스테이지는 바뀌지 않습니다(`m4p786-base-stage` 관문 포함).
- **빌드 명령**: `06_reconstruction/m68k-l2-compile.cmd` 의 `fpsp.s` 한 줄을 다음으로 바꿉니다.
  - `RUNIN stage/fpsp /bin/cc -arch m68k -c -g @R/src/generated/fpsp/<m>.s -o <m>.o` 41 줄
  - `RUNIN stage/fpsp /bin/ld -arch m68k -r <TRANS> -o @R/stage/M4_fpsp.o` 1 줄

  FPSP Makefile 의 `.sa.o` 와 `fpsp.o` 규칙을 그대로 옮긴 것입니다. 출력 이름 `M4_fpsp.o` 와 링크 명령 파일은 그대로입니다.

### 2001.3 결과
- OPENSTEP 4.2 m68k(에뮬레이터, `cc-744.13`)에서 위 명령으로 `M4_fpsp.o`(SHA-256 `f453b249…`)를 만들었습니다.
  - Makefile 빌드 결과와 같은 바이트입니다.
  - 4.2 m68k 커널과 4.2 Patch 4 m68k 커널의 FPSP 영역에 견주면 재배치 자리를 가린 차이가 0 입니다.
  - 외부 기호 6 개가 원본 주소로 풀립니다(`fpsp_done` 0x400221e 등).
- 하지 않은 것: 전체 m68k 링크(§10 의 로컬 전용 입력 필요)는 돌리지 않았습니다. 빌드 호스트에서 `--plan 2001` 스테이지로 HOWTOCOMPILE §10 을 돌려 `dff6c51c…` 와 같은지 확인해야 합니다.
