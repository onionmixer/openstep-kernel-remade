# 에뮬레이터 플랫폼 계획 (i386·SPARC·m68k)

구성 정본: [`11_emulation/QEMU_VM_CONFIGURATIONS.md`](../11_emulation/QEMU_VM_CONFIGURATIONS.md). 이 문서는 목적, 배치, 규칙, 남은 일을 적는다.

## 목적과 범위

세 아키텍처의 OPENSTEP 4.2 커널을 QEMU 에서 돌리고 GDB 로 디버깅할 수 있게 한다. 원본 커널을 에뮬레이터에서 돌린 결과를 커널 분석 증거로 쓰는 일과 복원 커널의 빌드·부팅은 각각 별도 계획이 필요하다(`AGENTS.md`).

## 배치

| 경로 | 추적 | 내용 |
|---|---|---|
| `11_emulation/` | README·구성 문서·MANIFEST·`scripts/` 만 | qemu-NeXT, Previous, 빌드, 펌웨어, 호스트 설정, 기록 |
| `12_archive/openstep-iso-remade/` | 없음(README 만) | 폐지된 작업공간 `openstep-iso-remade` 의 기록 전부. 커널 분석 증거가 아니다 |
| `09_validation/images/<arch>/` | 없음 | VM 디스크 |

분류 이유: `01_resources` 는 커널 분석에서 참고가 금지된 외부 소스 자리이고, `08_build/toolchains` 는 복원 커널용 GCC 2.7 자리이며, `10_tools` 는 이 저장소가 소유한 분석 도구 자리다. 외부 git 저장소와 그 빌드·펌웨어는 성격이 달라 독립 최상위로 둔다. 이 저장소는 public 이라, 중첩 저장소·ROM·설치 디스크·비공개 기록은 git 에서 뺀다.

## 규칙

- `11_emulation/qemu-NeXT` 의 커밋되지 않은 작업 트리 수정은 다른 곳에 작업 트리로 존재하지 않는다. `checkout`·`reset`·`stash`·`clean` 을 하지 않고, 그 안에서 `configure` 하지 않는다.
- 세 VM 은 `build/qemu-NeXT-lab/` 의 바이너리 하나씩만 쓴다(2026-09-30 의 규칙. 지금 SPARC 스크립트 `vm-sparc20.sh` 는 `build/qemu-sparcstep/` 을, `vm-sparc.sh` 는 기본으로 그것을 쓰고 `--lab`·`--qemu62` 로 다른 빌드를 고름, `11_emulation/README.md`). 다시 빌드하면 해시가 바뀌므로 `vm-m68k.sh` 의 해시와 구성 문서 표를 함께 고친다.
- 외부 매체 경로는 `11_emulation/site.conf` 에만 둔다. OPENSTEP_BOOTCD 처럼 위치가 바뀔 수 있는 프로젝트는 이름·크기·해시로만 식별한다.
- 실행 스크립트의 기준은 실제로 설치를 완주한 실행의 인자다.
- 계산은 Python, 설계 변경은 계획 → codex 교차검토 → 재검증 → 코딩 순서.

## 상태 (2026-12-23)

| 머신 | 상태 |
|---|---|
| Intel | 설치 완료. 복원 x86 커널(+ QEMU 용 12 B PIC 수정)이 Workspace 까지 부팅(계획 406) |
| m68k | 설치 완료. 복원 m68k 커널이 로그인 뒤 Workspace 까지 부팅(계획 788) |
| SPARC | 설치 완료. SPARCstation 20(실 Sun PROM OBP 2.22, `vm-sparc20.sh`)에서 Workspace 까지 부팅하고 개발자 CD 를 설치(2026-10-25, 아래 "SS-20 에 개발자 CD 설치"). 복원 SPARC 커널이 다중 사용자 로그인 창까지 부팅(계획 1098) |

남은 일: 아래 2026-09-30 목록의 1–3 은 끝났습니다(설치 커널 대조는 `11_emulation/QEMU_VM_CONFIGURATIONS.md` 4 절). 4(ELF 기호 파일)와 5(머신별 GDB 초기화 파일)는 아직 하지 않았습니다.

## 상태 (2026-09-30, 그때의 기록)

| 머신 | 상태 |
|---|---|
| Intel | 설치 완료 |
| m68k | 설치 완료 |
| SPARC | 설치 준비 완료 |

## 남은 일 (2026-09-30, 그때의 기록)

1. m68k 설치를 마친다(1단계 뒤 `vm-m68k.sh boot` 로 2단계).
2. SPARC 설치(`vm-sparc.sh install`, `boot cdrom`). GTK 화면에서 설치가 끝까지 되는지 확인한다.
3. 세 설치가 끝난 뒤, 각 설치 디스크의 `/mach_kernel` 을 꺼내 해시와 버전을 대조한다.
4. GDB 용 커널 심볼 파일: 이 GDB 는 Mach-O 를 읽지 못하므로 `03_original/<arch>/inventory` 의 심볼을 아키텍처별 ELF 심볼 파일로 만든다.
5. 머신별 GDB 초기화 파일(아키텍처, SPARC·m68k 의 `set endian big`, 접속 명령).

## SPARC 준비 검토와 계획 (2026-09-30, 코딩 전)

**현상**: `vm-sparc.sh install`(QEMU 11.0.90, GTK, HDD 포함)에서 `boot cdrom` 뒤 두 번 모두 같은 치명 오류로 끝났다. 첫 폴트는 커널 `_kernel_trap`(0xf00a8554) 진입, 트랩 9(`data_access_exception`)였다. 그 처리 중 `_printf` 안에서 트랩 0x29(`data_access_error`)가 겹쳐 QEMU 가 error state 로 종료했다.

**참고 문서**: hifialex, "Installing NeXTSTEP 3.3 (SPARC) in QEMU on Linux"(원문 사본 `11_emulation/records/ref-hifialex-nextstep33-sparc/`). NeXTSTEP 3.3·SS-5 기준이라 OPENSTEP 4.2·SS-20 에 그대로 옮기지 않는다.

| 항목 | 문서 | 우리 | 판단 |
|---|---|---|---|
| QEMU 버전 | 8.x 이후 sun4m ESP-SCSI/DMA 회귀(QEMU issue 2620, 2674)로 설치 중 멈춤. 7.2.x 사용 | 11.0.90. 확인된 성공은 6.2(직렬 콘솔, HDD 없음)뿐 | **의심 1순위** |
| 화면 깊이 | 24 비트에서 커널 panic, `-g 1024x768x8` | sun4m 기본값이 8 비트(`hw/sparc/sun4m.c` 892–894 행, `graphic_depth` 초기값 0) | 차이 없음 |
| 콘솔 | GTK 기본 화면 | 성공한 측정은 `-nographic`, 실패는 GTK | 가능성 있음 |
| 호스트 CPU 고정 | `taskset -c 0`: 다중 코어에서 디스크 I/O 경쟁으로 멈춤 | 없음 | 추가 |
| RTC | `-rtc base=utc,clock=host` | 없음 | 추가 |
| 디스크 형식 | qcow2 + 단계별 스냅샷 | raw | qcow2 로 전환(디스크가 아직 비어 있음) |
| 캐시 | `cache=writethrough` | 기본값 | 추가 |
| SCSI ID | 디스크 3, CD 6 | 같음 | 차이 없음 |
| 기계·PROM | SS-5 + `ss5.bin` | SS-20 + OBP 2.22 (6.2 에서 CD 부팅 확인) | 유지 |
| 설치 뒤 | fstab `sd0a`→`sd1a`, hostconfig 정적 값, resolv.conf `10.0.2.3`, lookupd 순서, NetInfo `/machines/broadcasthost` 의 `serves` 삭제 | 해당 없음(설치 전) | 설치 뒤 확인 목록. NetInfo 항목은 m68k 의 부모 바인드 대기에도 대안 |

**계획 — 한 번에 하나씩 바꾸는 부팅 시험**(모두 CD 읽기 전용, `-snapshot`, 설치 언어 선택 `--->` 도달 여부로 판정)
- S1: QEMU 6.2, `-nographic`, CD 만 — 기록된 성공 조건 재현.
- S2: QEMU 11.0.90, `-nographic`, CD 만 — 버전만 바꿈.
- S3: QEMU 11.0.90, GTK, CD 만 — 콘솔만 바꿈.
- S4: 통과한 조합 + HDD.
- 그 결과로 SPARC 용 QEMU 와 콘솔을 정하고, `vm-sparc.sh` 에 `taskset -c 0`, `-rtc base=utc,clock=host`, `cache=writethrough`, qcow2 디스크를 반영한다. 11.0.90 이 실패하면 SPARC 는 검증된 6.2(보관 바이너리) 또는 문서가 권하는 7.2 를 쓴다.

**codex 교차검토 항목**
- QS1: 이 QEMU 소스에서 sun4m 기본 화면 깊이가 8 비트이고, SS-20 의 기본 NIC 모델이 lance 인가.
- QS1 판정(codex gpt-6-astra, 원문 재확인): ✅. `sun4m.c` 1110 행 `default_display = "tcx"`, 886–893 행 기본 1024×768×8, 303 행 `qemu_find_nic_info("lance", true, NULL)`, `vl.c` 1446–1451 행 기본 `-net nic -net user`, 빌드의 `config-host.h` 에 `CONFIG_SLIRP` 있음. 화면 깊이와 NIC 은 문서 구성과 차이가 없다.

**사용자 지시(2026-09-30): 기계 차이일 수 있으니 문서의 펌웨어로 문서의 하드웨어 설정부터 시도한다.**
- `ss5.bin` 확보: 문서 링크 `https://vtda.org/bits/ROMs/Sun/ss5.bin`, 262,144 바이트, SHA-256 `e7f40845504c65f4011278aa3e97a9810aa36775e6c199b715839fbc25eec45e` (`11_emulation/firmware/sun-ss5-ss5.bin`).
- 시험 A: 문서 명령 그대로(`taskset -c 0`, `-M SS-5 -m 64 -bios ss5.bin`, `-rtc base=utc,clock=host`, 디스크 unit 3·CD unit 6 `cache=writethrough`, `-net nic,model=lance -net user`, `-display default -g 1024x768x8`). 바꾸는 것은 ISO(`os42j.iso`)와 QEMU(11.0.90, 기계 차이만 떼어 보려고)뿐. 디스크는 `-snapshot`.
- 시험 B(A 에서 CD 를 못 읽을 때만): CD 를 512 바이트 블록 `scsi-cd` 로.
- codex 확인 QS2: 이 QEMU 에서 문서 명령의 `-drive ...,bus=0,unit=N`(if 생략)이 SS-5 의 SCSI 에 붙는가, SS-5 의 기본 CPU·최대 메모리, `-g 1024x768x8` 이 받아들여지는가.
- QS2 판정(codex, 원문 재확인): ✅. `if=` 생략 드라이브는 SCSI(`sun4m.c` 1108), SS-5 기본 CPU `Fujitsu-MB86904`(1147)·최대 256 MiB(1142), `scsi-cd` 기본 블록 2048 이고 `physical_block_size` 가 있으면 그 값(`scsi-disk.c` 2640–2654).

**QEMU 이슈 2620·2674 (원문 `11_emulation/records/ref-qemu-issues/`)**
- 2620 "Freezes when installing NeXTSTEP 3.3 or OPENSTEP 4.2 RISC version in qemu-system-sparc"(열림). 2024-11-13 댓글: `-M SS-5 -bios ss5-170.bin`(실제 Sun PROM)에서 우리와 같은 `Trap 0x29 (Data Access Error) while interrupts disabled, Error state`(PC `f0002198`). 같은 댓글에서 실제 PROM 없이 기본 OpenBIOS + `scsi-cd,...,physical_block_size=512` + `-vga cg3 -g 1024x768x8` + `taskset -c 1` 로 NeXTSTEP 3.3 설치가 진행됨. 
- 2674 "NextSTEP 3.3 for Sparc graphical glitches"(열림): 설치 뒤 TCX 화면 깨짐(창을 오른쪽으로 옮길 때). 2026-01-07 댓글(2989568921): `-M SS-20` + 실제 PROM `ss20-2.25.bin` + `TI SuperSparc 50`(CG14 패치 트리)에서도 같은 `Trap 0x29` 치명 오류.
- QS3 판정(codex): 2620 인용 셋은 원문과 일치. 2026-01 댓글을 2620 으로 적은 것은 내 오류였고 실제로는 2674 의 댓글이다(원문 재확인).
- 판단: 크래시는 기계(SS-5/SS-20)보다 **최신 QEMU + 실제 Sun PROM** 조합과 관련이 커 보인다. 실제 PROM 으로 성공한 기록은 QEMU 7.2(hifialex)와 6.2(우리 측정)뿐이다. 따라서 시험 A(11.0.90 + SS-5 + `ss5.bin`)는 같은 오류가 날 가능성이 높다.

**시험 계획 (각각 `taskset -c 0`, CD 읽기 전용, 디스크 `-snapshot`, 설치 언어 선택 `--->` 도달로 판정)**
- P1: QEMU 11.0.90, `-M SS-5`, 기본 OpenBIOS, CD `scsi-cd` 512 바이트, `-vga cg3 -g 1024x768x8` — 이슈의 우회가 OPENSTEP 4.2 에도 통하는가.
- P2: QEMU 6.2(보관), `-M SS-5 -bios ss5.bin`, 문서 명령 그대로 — 문서 하드웨어가 옛 QEMU 에서 되는가.
- P3: QEMU 6.2, `-M SS-20` + OBP 2.22 + HDD, CD 512 바이트 — 언어 선택까지 간 조합으로 설치가 되는가.
- codex 확인 QS3: 위 이슈 인용(명령, 오류, 결과)이 저장한 원문과 일치하는가.

**P1–P3 결과 (2026-09-30, `11_emulation/records/sparc-p-tests-20260930/`)**: 세 조합 모두 `boot:` 뒤 설치 언어 선택 `--->` 에 도달했다(직렬 콘솔, 디스크 `-snapshot`, 시험 전후 디스크 해시 동일). P1 = QEMU 11.0.90 + SS-5 + OpenBIOS + CD 512 바이트 + cg3, P2 = QEMU 6.2 + SS-5 + `ss5.bin`, P3 = QEMU 6.2 + SS-20 + OBP 2.22 + CD 512 바이트. 실패한 조합은 QEMU 11.0.90 + 실제 PROM(OBP 2.22) 이었다. 설치 완주는 아직 확인하지 않았다.
- 제안: 설치는 P1 구성(세 VM 이 같은 빌드). 멈추면 P2. `vm-sparc.sh` 변경 전 codex 교차검토.

**`vm-sparc.sh` 변경 계획 (사용자 승인 2026-09-30, 코딩 전)**
- `taskset -c 0` 으로 실행. `-M SS-5 -m 64`, `-bios` 없음(OpenBIOS), `-vga cg3 -g 1024x768x8`, `-rtc base=utc,clock=host`.
- CD: `-device scsi-cd,channel=0,scsi-id=6,drive=cd,logical_block_size=512,physical_block_size=512`, 읽기 전용.
- HDD: SCSI 3, qcow2 `09_validation/images/sparc/openstep42-sparc-hdd.qcow2`(1 GiB), `cache=writethrough`. 전부 0 인 raw 디스크는 지운다. `vm-common.sh` 의 디스크 경로 함수가 확장자를 받게 한다.
- `install` 은 `-boot d`, `boot` 는 `-boot c`. 기본 NIC(lance, user) 유지.
- codex 확인 QS4: 이 QEMU 에서 (a) SS-5 의 `-vga cg3` 가 1024×768×8 을 받아들이는가, (b) `-boot c`/`-boot d` 가 OpenBIOS 에 어떤 방식으로 전달되는가(fw_cfg).
- QS4 판정(codex, 원문 재확인): ✅. cg3 1024×768×8 허용(`sun4m.c` 899–915), 기본 펌웨어 `openbios-sparc32`(80, 688), `-boot` 첫 글자가 fw_cfg `FW_CFG_BOOT_DEVICE` 로 전달(1087).
- 결과: `vm-sparc.sh` 를 위 구성으로 바꿨다. `vm-sparc.sh install --snapshot --serial` 이 설치 언어 선택에 도달했고, QEMU 는 호스트 코어 0 에 묶였으며, qcow2 디스크는 바뀌지 않았다(`11_emulation/records/sparc-vm-script-check-20260930/`). 빈 raw 디스크는 전부 0 임을 확인하고 지웠다.

**정정 (사용자 지적 2026-09-30)**: 설치 언어 선택은 실패한 조합에서도 정상이었다. 크래시는 그 뒤 설치 단계에서 났다. P1–P3 의 판정 기준(언어 선택 도달)은 문제를 가리지 못한다.

**재시험 계획 (코딩 전)**
- 판정 지점을 설치기 뒤로 옮긴다. 직렬 콘솔에서 `--->` 가 나올 때마다 직전 화면을 기록하고 `1` 을 보낸다(언어, 설치 준비, 대상 디스크). 디스크 준비와 1단계 파일 복사까지 진행한다. 끝 조건: QEMU 치명 오류, panic, 1단계 완료 문구, 30 분 초과, 모르는 프롬프트.
- 순서: F0 = 실패했던 조합(QEMU 11.0.90 + SS-20 + OBP 2.22 + CD 512 + HDD)을 직렬 콘솔로 재현해 죽는 단계를 잡는다. 그다음 P1(QEMU 11 + SS-5 + OpenBIOS), P2(6.2 + SS-5 + `ss5.bin`), P3(6.2 + SS-20 + OBP 2.22)가 그 단계를 넘는지 본다.
- 모두 `taskset -c 0`, 디스크 `-snapshot`, ISO 읽기 전용.
- codex 확인 QS5: `-snapshot` 과 `readonly=on` 조건에서 설치기가 디스크를 포맷·복사해도 qcow2·raw 원본 파일과 ISO 가 바뀌지 않는가(QEMU 소스 기준).

**SPARC 설치 뒤 부팅 (2026-09-30, 코딩 전)**
- 1단계 설치(SS-5, OpenBIOS, 디스크 SCSI 3) 완료, qcow2 스냅샷 `phase1-done`. `vm-sparc.sh boot`(`-boot c`, 디스크 SCSI 3)에서 OpenBIOS 가 `Trying disk:a... / Trying disk... / No valid state has been set by load or init-program` 으로 부팅하지 못했다.
- 참고(QEMU 이슈 2620, randrianasulu 2024-11-13): 설치는 디스크 `bus=0,unit=3`(댓글 2207999780), 설치 뒤는 `-M SS-5 -hda <disk>`(= SCSI 0)로 데스크톱까지 부팅(댓글 2208081370). hifialex: 실제 PROM 으로 SCSI 3 부팅 시 fstab `sd0a`→`sd1a` 수정 필요.
- 변경: `vm-sparc.sh boot` 는 디스크를 SCSI 0 에 붙인다(`install` 은 SCSI 3 유지). CD 는 SCSI 6 에 유지(2단계가 CD 를 읽는다).
- codex 확인 QS6: 이 QEMU 의 SS-5 에서 `-hda` 가 SCSI bus 0 unit 0 으로 붙는 것과 `-device scsi-hd,scsi-id=0` 이 같은 위치인가.
- 결과: 디스크를 SCSI 0 에 두자 OpenBIOS 가 설치본에서 부팅해 2단계가 진행됐다.
- 이어서 `No Display drivers loaded!` 반복. 참고 자료대로 설치 뒤에는 `-vga cg3` 를 쓰지 않는다: 이슈 2620 은 설치에만 cg3, 설치 뒤는 `-vga` 없는 `-hda` 부팅(기본 TCX), hifialex 도 기본 TCX `-g 1024x768x8`. 변경: `vm-sparc.sh boot` 는 기본 TCX 1024×768×8(`-vga` 없음), `install` 은 cg3 유지. TCX 기본값은 QS1 에서 확인됨.

**SPARC 설치를 QEMU 6.2 로 (사용자 결정 2026-09-30, 코딩 전)**
- 2단계 멈춤(원인 추적 메모 `11_emulation/SPARC_INSTALL_HANG_NOTES.md`)의 우회로, SPARC 설치만 QEMU 6.2(Ubuntu `1:6.2+dfsg-2ubuntu6.31`)로 한다. 비교가 깨끗하도록 바꾸는 것은 QEMU 바이너리 하나다.
- 바이너리를 `11_emulation/qemu-6.2-ubuntu/qemu-system-sparc` 로 복사하고 SHA-256 `1760627d…e7ea3` 로 고정. 데이터 파일(OpenBIOS·TCX·cg3 FCode)은 호스트 `qemu-system-data 6.2` 의 `/usr/share/qemu`.
- `vm-sparc.sh --qemu62`: 같은 구성(SS-5, OpenBIOS, install=SCSI 3·cg3, boot=SCSI 0·TCX, CD 512, `taskset -c 0`, RTC)을 6.2 로 실행.
- 디스크: 현재(11 에서 멈춘) 상태를 스냅샷 `phase2-hang-q11` 로 남기고 `phase1-done` 으로 되돌려 2단계를 6.2 로 다시 한다.
- 확인: qcow2 헤더 incompatible features 가 0 이어야 6.2 가 연다(Python 으로 헤더 직접 읽기). codex 확인 QS7: 11.0.90 `qemu-img` 가 만든 이 qcow2 가 기능 비트 측면에서 6.2 에 호환되는가.
- 검증(2026-09-30): QS7 codex 인용 줄(`block/qcow2.h:255–264`, `qcow2.c:3804–3842`, `:1383–1387`, `:520–523`, `qcow2-snapshot.c:169–173`, `qcow2-cluster.c:1052–1054`)을 직접 열어 확인 → ✅. 실측: 11.0.90 `qemu-img` 로 만든 빈 qcow2 를 6.2 가 열고 CD 로 커널 a.out 적재까지 진행. 실제 디스크 `-snapshot` 부팅에서 6.2 로 2단계 복사 화면 도달. `phase2-hang-q11` 스냅샷 후 `phase1-done` 으로 되돌림, `qemu-img check` 오류 없음.
- 결과(2026-09-30): 6.2 로 2단계 설치 완주, 기본 설정 후 종료 → 스냅샷 `install-done`. 11.0.90 `-snapshot` 부팅에서 Workspace 도달(느림), GDB `target remote` 로 pc·psr·sp 읽기 확인. 세 머신 설치 완료 → 다음은 설치된 `/mach_kernel` 추출·해시·버전 대조.

## 설치된 커널 대조 계획 (2026-09-30, 코딩 전)

목적: 세 VM 디스크에 설치된 커널 파일이 분석 기준(`03_original/<arch>/binaries/mach_kernel`)과 같은 바이트인지 확인한다. 플랫폼 준비 검사다. 에뮬레이터 실행 결과를 커널 의미의 증거로 쓰지 않는다. 디스크는 읽기만 한다.

입력(사실 확인 끝):
- i386 `openstep42-i386-hdd.raw`, m68k `openstep42-m68k-hdd.raw` 는 그대로 읽는다. SPARC 는 qcow2 를 `qemu-img convert -O raw` 로 scratch 에 푼다. 스냅샷 `install-done` 을 `-l` 로 따로 풀어 현재 층과 해시가 같은지 확인한다.
- 세 디스크 모두 NeXT 라벨 `dlV3`: secsize 1024, front 160, 파티션 0 base 0, 4.3BSD, bsize/fsize 8192/1024 → UFS 시작 = (160+0)×1024 = 163840. 슈퍼블록 매직 `0x00011954` 는 세 디스크 모두 **big-endian**(i386 포함), 첫 위치가 163840 으로 라벨 계산과 같다.
- 라벨 체크섬은 라벨 사본의 `label_blkno`(0x04) 를 0 으로 놓고 계산할 때 모든 사본에서 저장값과 같다. SPARC 는 블록 0·15 사본이 없다(블록 0 은 0 으로 채워짐). i386 은 MBR 파티션 항목이 모두 0 이다.
- m68k 라벨의 부팅 커널 이름은 `sdmach`, i386·SPARC 는 `mach_kernel`. 그래서 루트의 커널 후보(`mach_kernel`, `sdmach`, `odmach`, 이름에 mach·kernel 이 든 정규 파일)를 모두 뽑는다.

방법:
1. 도구 `10_tools/runtime/installed_kernel_identity.py`(새로 작성, 읽기 전용): 라벨 파싱·체크섬, 라벨 계산 UFS 시작과 매직 첫 위치 일치 검사, UFS1 big-endian 읽기(직접·1·2·3단 간접 블록, 빈 블록 0 채움, 마지막 블록은 크기만큼), 루트 목록, 커널 후보 추출, Fat(`CAFEBABE`) 이면 슬라이스별 분리, 모든 해시·크기·차이는 Python.
2. 읽기 검증 두 가지: (a) 같은 코드로 `os42j.iso`(UFS 시작 163840)의 `/mach_kernel` 을 읽어 provenance SHA-256 `f3b57f87…` 와 같아야 한다. (b) 추출한 각 파일을 OPENSTEP_BOOTCD 의 기존 `ufsread.py cat` 결과와 바이트 비교한다(독립 구현 교차 확인). 둘 중 하나라도 어긋나면 결과를 쓰지 않는다.
3. 대조: 각 후보의 SHA-256 을 `03_original` 기준과 비교. 버전 문자열은 바이트에서 `NeXT Mach ` 로 시작하는 NUL 종료 문자열을 뽑는다. i386 은 추가로 `os42j.iso` Fat 의 i386 슬라이스(인덱스 1)와 OPENSTEP_BOOTCD 부팅 ISO 의 `/mach_kernel` 과도 비교한다(설치 매체가 이 ISO 다).
4. 다르면: 바이트 차이 개수·구간을 Python 으로 세고, Mach-O load command 로 각 구간이 속한 세그먼트·섹션을 적는다. 해석(패치 성격 등)은 가설로만 적는다.

산출:
- 추출 파일: `09_validation/images/<arch>/extracted/`(무시됨, 원본 저작물).
- 보고: `09_validation/runtime/installed-kernel-identity-20260930.json` 과 요약 md. 해시·크기·버전 문자열·비교 결과·확립하지 않는 것.

확립하지 않는 것: 실행 중인 커널 이미지가 파일과 같다는 것, 런타임 동작.

codex 교차검토 (QK1, gpt-6-astra: "검증 (a)+(b) 로 잘못된 추출을 잡기에 충분한가") 판정:

| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| ISO 의 UFS 는 bsize/fsize 8192/2048, 디스크는 8192/1024 라 (a) 는 fsize 1024 경로를 시험하지 않는다 | Python 으로 ISO 슈퍼블록 @163840+8192 를 읽음: bsize 8192, fsize 2048, nindir 2048 | ✅ 채택 |
| 직접+1단 간접 용량 16,875,520 B 라 커널 크기에 2단 간접은 필요 없다 | Python: 12×8192 + 2048×8192 = 16875520 | ✅ |
| (b) 는 독립이 아니다: provenance 의 ISO 추출도 같은 OPENSTEP_BOOTCD 리더를 썼다 | `provenance.json:54` `cd_structure_tooling` 확인 | ✅ 채택: (b) 는 보조 교차 확인으로만 쓰고, 독립 근거로 아래 할당 검사를 더한다 |
| ufsread 는 0 인 간접 포인터가 논리 위치를 차지하지 않아 뒤 데이터가 밀릴 수 있다 | `ufsread.py:67–68`(`frag == 0` 이면 아무것도 넣지 않고 return), `:80–89`(ib[0] 다음 바로 ib[1]) 확인 | ✅ 채택: 새 도구는 논리 블록 번호로 주소를 구하고, 구멍(0 포인터)이 있으면 추출을 멈춘다 |
| 이름 첫 일치만 쓰고 symlink 를 풀지 않는다 | `ufsread.py:155–167` lookup, `:233–234` symlink 분기가 `pass` 확인. codex 는 `:232` 라 했으나 그 줄은 `readfile` 호출(한 줄 차이) | ⚖️ 채택(줄번호는 내 확인값): 루트 이름 중복이면 멈춤, 모드 확인, symlink 는 대상 기록, 하드 링크는 inode 번호로 묶음 |
| 삭제된 디렉터리 항목·할당 상태를 검사하지 않는다 | ufsread 전체에 cylinder group 읽기 없음(`cg` grep: `cgstart` 계산뿐) | ✅ 채택: inode 의 iused 비트, 데이터·간접 프래그먼트의 free 비트(할당됨)를 cg 맵으로 확인 |
| 슈퍼블록 첫 매직만으로는 부족 | 라벨 계산 163840 = 매직 첫 위치는 이미 확인. 백업 슈퍼블록·파티션 경계는 미확인 | ✅ 채택: cg0 백업 슈퍼블록 기하 필드 일치, fs 크기 ≤ 파티션 크기 |
| (추가, 내 판단) 파일 끝 프래그먼트 | codex 제안 반영 | `di_blocks`(512 B 단위)가 데이터+간접 프래그먼트 수에서 계산한 값과 같아야 한다 |

결과 (2026-10-01, `09_validation/runtime/installed-kernel-identity-20261001.json`):
- SPARC: 설치된 `/mach_kernel` = `03_original/sparc` (SHA-256 `287ababa…`, mk-183.34 RELEASE_SPARC 1997-04-27). 변환한 raw 는 스냅샷 `install-done` 과 같은 해시.
- m68k: 디스크에 `/mach_kernel` 이 없다. `/sdmach`·`/odmach`·`/private/tftpboot/mach` 가 한 inode(nlink 3)이고 `03_original/m68k` (`dff6c51c…`, RELEASE_M68K)와 같다. 라벨의 부팅 커널도 `sdmach`.
- i386: 설치된 `/mach_kernel`(`/private/tftpboot/mach_kernel` 과 같은 inode) = OPENSTEP_BOOTCD 설치 CD 의 i386 슬라이스 = `os42j.iso` i386 슬라이스(mk-183.34, 1997-04-27)에 12 바이트 PIC 패치. `patch_kernel_pic.py` 의 PATCHES 를 원본 슬라이스에 적용하면(헤더의 __TEXT vmaddr 0x100000, fileoff 0) 설치본과 같다. **`03_original/x86`(mk-183.34.4, 1999-01-26, 1,117,920 B)와는 다른 빌드다.** 실기(R0–R4)는 기준 커널을 돌리지만 i386 VM 은 아니다.
- 읽기 검증: `os42j.iso` 컨테이너 SHA-256 이 provenance 와 같음, 추출 파일 전부 `ufsread.py` 와 바이트 동일, 세 디스크 전체 디렉터리 14,628 개 파싱 오류 0, 커널 inode 의 이름 수 = nlink.
- 바이트에서 확인한 형식 사실(계획 때 가정과 달랐던 것): cylinder group 은 고정 배치(cg_magic @980, inode 맵 @724, free 맵 @984, 네 이미지 1,153 개 cg 에서 맵 popcount = cg_cs), 디렉터리 블록 1024 B, `fs_fsbtodb` 0 이라 `di_blocks` 는 프래그먼트 수, 부팅 CD 는 라벨 UFS(3016704) 앞에 다른 UFS(231424, El Torito 플로피로 보임)가 있어 CD 참조에는 "첫 매직 = 라벨 시작" 검사를 쓰지 않는다.
- 남은 결정(사용자): i386 VM 에서 기준 커널(mk-183.34.4)로 디버깅하려면 그 커널을 VM 디스크에 넣는 별도 계획이 필요하다.

## i386 VM 에 분석 기준 커널 추가 계획 (2026-10-01, 사용자 승인 "신중하게 진행", 코딩 전)

목표: i386 VM 디스크에 `03_original/x86/binaries/mach_kernel`(mk-183.34.4, SHA-256 `33469393…`)을 **바이트 그대로** 새 이름 `/mach_kernel.183.34.4` 로 넣는다. 기존 `/mach_kernel`(1997 + PIC 수정)은 그대로 두어 되돌아갈 길로 쓴다. 부팅 프롬프트에서 `hd()mach_kernel.183.34.4` 로 고른다(디스크의 `/usr/standalone/i386/BootHelp.txt`: `<<device>kernel> <arguments>`, 예 `hd(1,b)mach_kernel`).

사전 사실(바이트로 확인):
- 오프라인 쓰기 도구 `ufswrite.py`(OPENSTEP_BOOTCD)는 쓰지 않는다. free 비트맵 위치를 `cgstart`(회전 오프셋 포함) 기준으로 계산하는데, 전체 트리가 참조하는 프래그먼트 중 free 로 표시된 수를 세면 `cgbase`(`frag % fpg`) 기준이 os42j.iso·i386 디스크 모두 0, `cgstart` 기준은 i386 디스크 700 이다. i386 디스크는 64 개 cg 중 60 개가 회전돼 있어 그 도구는 사용 중 블록을 할당할 수 있다.
  - 부수 발견: 그 도구로 고친 `os42j_boot.iso` 는 중복 참조 0, 참조 중인데 free 표시 171 프래그먼트(EIDE_reloc 42×2 등). 원본 os42j.iso 는 0. 읽기 전용 매체라 설치 결과에는 영향이 없었다(i386 디스크 0).
- 대신 **게스트가 직접 복사**한다: 설치된 시스템에 `/usr/filesystems/CDROM.fs`(이름 "CDROM (ISO 9660)", `CDROM_reloc` 에 Rock Ridge 코드)가 있다. 할당·회계는 게스트 파일시스템 코드가 한다.
- 기준 커널 `_intr_handler`(0x18c85c)에도 PIC 수정 대상과 같은 코드가 있다: IRQ15 에서 슬레이브 ISR 만 보고 스퓨리어스면 EOI 없이 `jmp 0x18c9d0`(0x18c89f–0x18c8a5). 즉 **수정하지 않은 기준 커널은 QEMU 에서 IDE 인터럽트가 영구히 잠길 수 있다**(OPENSTEP_BOOTCD `06_analysis/01_pic_interrupt_bug.md` 의 관측 경로). 이번 단계는 원본 그대로 넣고, 잠김이 실제로 보이면 수정본을 별도 파일로 둘지 사용자 결정으로 넘긴다.
- 크기 1,117,920 B = 블록 137 개(1 단 간접 필요), 루트 파일시스템 여유는 충분.

절차:
1. 백업: 디스크를 `09_validation/images/i386/openstep42-i386-hdd.before-kernel-add.raw` 로 복사, 두 파일 SHA-256 일치 확인(`be4c7679…` 이어야 한다, 04절 대조 때 값).
2. 전달 ISO: `genisoimage -R -V XFER` 로 `09_validation/images/i386/xfer-mk-183.34.4.iso`(무시됨)에 `mach_kernel.183.34.4` 하나. `isoinfo -R -x` 로 되읽어 SHA-256 이 기준과 같아야 한다.
3. `vm-i386.sh boot --cd FILE`: `boot` 모드에서 IDE 2 의 CD 를 FILE 로 바꾼다(다른 구성 그대로). `--` 뒤에 IDE 장치를 넣지 않는 규칙 유지.
4. 사용자(게스트 안): 로그인 → Terminal 에서 root(`su`) → CD 가 마운트된 경로 확인(`df`) →
   `cp /XFER/mach_kernel.183.34.4 /mach_kernel.183.34.4` → `chmod 444 /mach_kernel.183.34.4` → `cmp` 로 CD 원본과 비교 → `sync` → 전원 끄기.
5. 호스트 검증(읽기 전용): `installed_kernel_identity.py` 로 새 파일 SHA-256 = 기준, 기존 `/mach_kernel` 해시 불변(`00e49892…`), 모든 cg 맵 = cg_cs, 전체 트리 참조 프래그먼트 중 free 표시 0·중복 0.
6. 사용자: `vm-i386.sh boot-nocd` → `boot:` 에서 `hd()mach_kernel.183.34.4 -v` → `hostinfo` 가 `mk-183.34.4 … 1999` 인지 확인. 그 뒤 나(GDB): 사용자가 알려 준 뒤에만 붙여 PC 가 커널 범위인지 확인.

되돌리기: 백업 raw 를 제자리로 복사(해시 확인). 기존 커널 파일은 건드리지 않으므로 `boot:` 에서 Enter 만 치면 지금과 같은 부팅이다.

codex 교차검토 (QK2, gpt-6-astra: "1–6 단계로 VM 이 부팅 불가·조용한 손상이 될 수 없고 잘못된 복사는 부팅 전에 잡힌다") 판정:

| codex 주장 | 내 검증 | 결과 |
|---|---|---|
| 5 단계 검사가 6 단계 전에 강제되지 않는다. 도구는 차이를 출력만 하고 실패로 끝나지 않으며 새 경로의 존재를 요구하지 않는다 | `installed_kernel_identity.py:526`(비교 루프), `:559`(출력만) 확인. 종료 코드는 구조 오류일 때만 0 이 아니다 | ✅ 채택: 기대 해시를 받아 하나라도 다르면 0 이 아닌 코드로 끝나는 검증 도구를 따로 두고, 통과해야만 6 단계 |
| 도구는 약속한 파일시스템 전체 검사를 하지 않는다(루트 후보만, cg 는 필요할 때만, 소유권 추적 없음) | `:441` `extract_image` 는 루트만, `:197` `cg()` 는 요청된 cg 만, `:279` 는 할당 비트만 확인. 전체 감사는 이번 세션에 임시 스크립트로만 했다 | ✅ 채택: 전체 트리 감사(중복 참조 0, 참조 중인데 free 0, 모든 cg 맵 = cg_cs, 도달 inode 의 iused)를 도구 함수로 넣는다 |
| `sync → 전원 끄기` 가 불충분 | 계획 4 단계 문구 확인 | ✅ 채택: Workspace 의 Power Off 로 정상 종료하고 `It's safe to turn off` 화면 뒤에만 QEMU 종료. 비정상 종료면 기존 커널로 부팅해 복구 후 다시 검증 |
| 정확한 복사여도 6 단계에서 IDE 잠김이 날 수 있으니 첫 부팅은 `--snapshot` | 계획의 PIC 항목(`:180`)과 `vm-common.sh:62` 확인 | ✅ 채택: 첫 기준 커널 부팅은 `boot-nocd --snapshot` |
| `--cd` 는 `boot` 에만, IDE 인덱스 유지 | `vm-common.sh:20` 옵션 파서, `vm-i386.sh:15,21` 확인 | ✅ 채택 |
| 백업·복원은 QEMU 가 꺼진 상태여야 한다 | — | ✅ 채택(사실상 기존 규칙, 명시) |
| Rock Ridge·부트 선택기 문제는 근거 없음 | — | ⏭️ 해당 없음. 대신 ISO 를 `isoinfo -R` 로 되읽어 확인하고, 게스트에서 `cmp` |

진행 (2026-10-01): 백업 `openstep42-i386-hdd.before-kernel-add.raw` = 원래 디스크(`be4c7679…`). 전달 ISO 를 `isoinfo -R -x` 로 되읽어 기준과 같음. 사용자가 게스트에서 `cp`·`cmp` 후 종료. 게이트 `verify_i386_kernel_add.py` 통과(`09_validation/runtime/i386-kernel-add-verify-20261001.json`): 감사 오류 0, `/mach_kernel.183.34.4` (inode 364, 0444, 1,117,920 B) = 기준, `/mach_kernel` 불변. 참조 프래그먼트 +1110 = 커널 1104(데이터 137 + 간접 1 블록 × 8) + 기타 6, inode +2. 다음: `boot-nocd --snapshot` 으로 첫 부팅.

첫 부팅 결과 (2026-10-01, `boot-nocd --snapshot`, `hd()mach_kernel.183.34.4 -v`): 커널은 지정한 파일로 올라왔다. 부팅 중 `hc0: interrupt timeout, cmd: 0xc4`(READ MULTIPLE, status 0x58 = DRDY|DSC|DRQ) → 재시도 → `hc0: interrupt timeout, cmd: 0xec` → `hc0: ATA drive 0 is not present.` 로 멈춤(사용자 화면 `report_001.png`). QMP `info pic`(읽기 전용):
```
pic1: irr=40 imr=2f isr=00 hprio=0 irq_base=48 rr_sel=1 elcr=0c fnm=0
pic0: irr=04 imr=b8 isr=04 hprio=0 irq_base=40 rr_sel=1 elcr=00 fnm=0
```
슬레이브에 IRQ14 대기(irr 0x40, 마스크 열림), 마스터는 cascade 대기(irr 0x04, 마스크 열림)인데 마스터 ISR 비트 2(0x04)가 남아 전달되지 못한다. PIC 결함 분석 문서의 잠김 상태와 같은 모양(그 문서는 IRQ15, 여기는 IRQ14). 즉 원본 기준 커널은 이 QEMU 에서 IDE 가 잠긴다. 디스크는 `-snapshot` 이라 기록되지 않았다.

## UFS 쓰기 도구 검토 (2026-10-01)

OPENSTEP_BOOTCD 도구의 결함(이미지 바이트로 확인): ① `ufswrite.py`·`ufsfsck.py` free 비트맵 위치를 `cgstart` 기준으로 계산(올바른 `cgbase` 기준이면 참조 중 free 0, 도구 기준 i386 700) ② `ufs_cg.py` cg 를 2048 B 만 읽음(i386 cg 크기 3072, free 맵 끝 3000) ③ `ufswrite.py` uid/gid 를 112/116 에 씀(실제 4/6: `/me` inode 에 uid·gid 20) ④ 직접 블록 뒤 마지막 블록을 프래그먼트로 할당 ⑤ `ufsread.py` 0 간접 포인터에서 논리 위치 밀림.

`ostrich/nextufs`(MIT 표기, 커밋 `6ef2908` 2026-04-28, C 약 2.3 만 줄) 검토, scratch 복사본에서만 실행:
- 라벨 사본 위치(7680 간격 4 벌), cg 배치 상수(@724/@980/@984), cg 크기(슈퍼블록 `cg_size`), 프래그먼트 → `cg×fpg + local`(cgbase) 모두 측정과 같다. 간접 블록 3 단, `mkfile --from-file`, chmod/chown 지원.
- `info` 가 세 디스크의 라벨(7680/0/15360)·slice 163840 을 맞게 찾는다. `fsck -n` 세 디스크 모두 이상 없음, i386 `26928 files, 232867 used` = 우리 감사 inode 26928·참조 232867.
- `mkfile --from-file` 로 PIC 수정본(12 B, SHA-256 `304cb696…`)을 i386 복사본에 넣음: 우리 감사 오류 0, fsck 이상 없음, 내용 해시 일치, 배치 = 게스트 `cp` 결과와 같은 1104 프래그먼트(데이터 137 + 간접 1 블록), uid/gid @4/6 = 0, 참조 +1104. 바뀐 영역은 cg 0 데이터·헤더/맵·inode 블록과 1 차 슈퍼블록뿐, front porch(라벨·부트) 불변.
- fsck 가 cg 5 의 `cg_b[0][0]` 을 1 늘린 손상을 `SUMMARY INFORMATION BAD` 로 잡는다. 단 `-n` 에서도 종료 코드 0 → 출력으로 판정해야 한다.
- 주의: fsck 코드는 4.3BSD fsck 구조(`pass5`, `<ufs/fs.h>`)인데 원 저작권 표기가 없다. 코드를 이 저장소에 들여오지 않고 고정 커밋을 빌드해 도구로만 쓰거나 참고만 한다.

## i386 디스크에 PIC 수정본 기준 커널 넣기 (2026-10-01, 사용자 결정: nextufs 사용, 코딩 전)

- 도구: `ostrich/nextufs` 커밋 `6ef2908` 을 `11_emulation/nextufs/`(무시됨)에 두고 빌드. 이 저장소에는 코드를 넣지 않는다. 실행 파일 SHA-256 을 MANIFEST 에 기록.
- 커널 파일: `10_tools/runtime/make_i386_pic_kernel.py` 가 `03_original/x86` 에서 만든다. 원래 바이트(VA 0x18c88e `7d0f`, 0x18c89f `ff05187a1f00e926010000 9090`)를 확인한 뒤에만 바꾸고(`7d13`, `b062e620e928010000 90909090`), 결과가 12 바이트 차이·SHA-256 `304cb696…` 이어야 쓴다. 출력은 `09_validation/images/i386/kernels/`(무시됨).
- 쓰기 전: QEMU i386 가 꺼져 있음(`/proc` 명령줄로 확인), 실제 디스크 SHA-256 = scratch 시험에 쓴 사본의 원본, 백업 `openstep42-i386-hdd.before-pic-add.raw`(해시 일치).
- 쓰기: `nextufs mkfile --from-file DISK /mach_kernel.183.34.4.pic FILE` → `--chmod ... 0444`.
- 쓴 뒤 게이트(모두 통과해야 부팅): `verify_i386_kernel_add.py` 에 `.pic` 항목 추가(해시 = 생성 결과), 전체 감사 오류 0, 기존 두 커널 해시 불변, `nextufs fsck -n` 출력에 5 단계 뒤 경고 줄이 없음(종료 코드는 믿지 않음), 바뀐 영역이 front porch 밖.
- 부팅: `boot-nocd --snapshot` 에서 `hd()mach_kernel.183.34.4.pic -v`. 이상 없으면 스냅샷 없이 쓰는 부팅은 사용자 확인 뒤.

codex 교차검토 (QK3: "쓴 뒤 게이트가 nextufs 가 낼 수 있는 손상을 모두 잡는다") → ✅ 채택 3 건(`verify_i386_kernel_add.py:43,47,55` 확인): 다른 파일 내용·이름·권한 변화와 free 공간 바이트 변화를 게이트가 못 본다. 대응 `10_tools/runtime/compare_ufs_images.py`: 전체 트리(경로·inode·mode·uid·gid·nlink·크기·내용 해시) 전후 비교 + 바뀐 1 KiB 프래그먼트가 허용 영역(새 파일·부모 디렉터리 블록, cg 블록, 1 차 슈퍼블록, 실린더 요약, 해당 inode 레코드) 안인지 검사. 시험: 정상 쌍 통과, 다른 파일 1 바이트 변경·free 공간 1 바이트 변경 모두 실패로 잡음.

실행 (2026-10-01): 백업 `openstep42-i386-hdd.before-pic-add.raw` = 디스크 = scratch 시험 원본(`73b8a60e…`). `nextufs mkfile --from-file` + `--chmod 0444` → `nextufs fsck -n` 5 단계 뒤 경고 없음(`09_validation/runtime/i386-pic-add-nextufs-fsck-20261001.txt`), 게이트 통과(`i386-pic-add-verify-20261001.json`), 전후 비교 통과(`i386-pic-add-compare-20261001.json`: 슈퍼블록 1, cg 2, inode 블록 2, 실린더 요약 1, 파일·디렉터리 데이터 1090 KiB). 다음: `boot-nocd --snapshot` 에서 `hd()mach_kernel.183.34.4.pic -v`.

PIC 수정본 부팅 관찰 (2026-10-01, `boot-nocd --snapshot`, `hd()mach_kernel.183.34.4.pic -v`): IDE 잠김 없이 로그인·Workspace 까지 뜸(느림). Workspace 대기 중 GDB 로 PC 30 표본(붙였다 떼기, 표본마다 VM 이 잠깐 멈춤): 커널 모드 29·사용자 1, 그중 `_idle_thread_continue` 21, `__TEXT` 밖 커널 모드 0x6000 대 6, `_flt_page` 1, `_splhigh` 1. 같은 때 호스트 QEMU CPU 80–93 %. idle 루프(0x164684–)는 실행 큐를 확인하며 돌고 `_PMSetCpuState`(0x187460, 안에 `hlt` @0x1874e4)를 부른다. 해석(가설): 게스트는 계산이 아니라 무언가를 기다려 느리다. 부팅 로그의 `Setting hostname to -AUTOMATIC-`·nmserver 재초기화와 NIC 없는 구성으로 보아 이름 서비스 시간 초과가 후보(m68k 에서 정적 hostconfig 로 사라진 대기와 같은 종류). 확인은 정적 hostconfig 로 바꾼 뒤 비교.
- 사용자 확인(2026-10-01): 이 부팅에서 `hostinfo` 가 커널 이름과 `PST 1999` 를 보여 준다 → 실행 중인 커널은 mk-183.34.4 빌드(PIC 수정본). 12 바이트 차이는 `_intr_handler` 의 스퓨리어스 분기뿐.

## 개발자 패키지 설치 (2026-10-01)

- 준비: 세 스크립트에 `boot --cd ISO|KEY`(공통 파서, `site.conf` 키 `OS42_DEV_ISO` = os42jdev.iso). 설치 전 백업: SPARC 스냅샷 `before-devtools`, i386·m68k `*.before-devtools.raw`(해시 일치).
- SPARC(QEMU 6.2): ProfileLibs 설치 뒤 GNUSource 를 여는 중 멈춤. 원인 분석은 `11_emulation/SPARC_INSTALL_HANG_NOTES.md` "재현과 원인"(NXConditionLock 경합, ESP 완료 인터럽트 경로). 대응 결정 대기, 디스크는 멈춘 상태 그대로.
- m68k: 사용자 설치 완료. 디스크 읽기 확인: 영수증 DeveloperTools·DeveloperLibs·DeveloperDoc·GNUSource·ProfileLibs, `nextufs fsck -n` 5 단계 뒤 경고 없음(33278 files, 506581 used). `/bin/cc` 는 NeXT `cc-744.13` 드라이버. `/lib/{i386,m68k,sparc}/` 에 `as`·`cc1obj`·`cc1objplus`·`cc1plus`·`cpp`·`cpp-precomp`·`specs` 가 있고 `cc1obj`·`cc1plus` 에 문자열 `2.7.2.1` — **GCC 2.7.2.1 기반 NeXT 컴파일러가 세 아키텍처 백엔드를 모두 갖는다**(실행 확인 전, 바이트의 문자열 관찰). `/usr/lib/migcom` 있음. 남은 공간 약 493 MB.
- i386: 사용자 설치 완료(기존 1997+PIC 커널로 부팅). 디스크 읽기 확인: 영수증 5 개, `nextufs fsck -n` 경고 없음(37675 files, 521511 used), 세 커널 해시 불변(`00e49892…`, `33469393…`, `304cb696…`). `/lib/{i386,m68k,sparc}/cc1obj` SHA-256 앞 16 자리가 m68k 디스크와 같다(`33044bea…`, `694cec5b…`, `ed859c51…`) → 두 설치의 컴파일러 백엔드 파일이 같다. `/bin/cc`·`/bin/as`·`/bin/ld` 크기도 m68k 와 같고 `/usr/lib/migcom` 은 크기가 다르다(i386 91236, m68k 91256).
- SPARC ESP 경합 대응(QEMU 수정)은 사용자 지시로 별도 인계 문서 `11_emulation/HANDOFF_SPARC_ESP.md`(git 무시, 로컬) 에 정리했다. 증거 `11_emulation/records/sparc-devtools-hang-20261001/`.

## SPARC 에뮬레이터를 `jadenekotenshi/qemu` `sparcstep` 으로 바꾸는 계획 (2026-10-23, 사용자 지시, 코딩 전)

사용자 지시(2026-10-23): `https://github.com/jadenekotenshi/qemu` 의 `sparcstep` 브랜치가 지금 SPARC 를 가장 안정적으로 돌린다고 증명된 브랜치이니, 우리 SPARC 환경을 이것으로 바꿔 씁니다.

확인한 사실(복제본을 직접 읽음):
- 원격 `sparcstep` HEAD 는 `a6abc3b5b0fe47da87ee5ab45bcaa156f4223f2b` 입니다(`git ls-remote`). 같은 저장소에 `master`·`sparcstep-fixes` 도 있습니다.
- 복제본: `11_emulation/qemu-sparcstep/`(브랜치 하나, `--filter=blob:none`, 약 333 MiB). 루트 `.gitignore` 의 `/11_emulation/*` 로 무시됩니다. `VERSION` 은 11.1.50 이고, 작업 트리는 깨끗합니다(`git status --porcelain` 0 줄).
- 첫 부모 줄기에서 포크 작성자의 고유 커밋은 62 개(2026-09-29 ~ 2026-10-15)입니다. 병합은 QEMU master 병합 넷과 `esp-irq-delay` 병합(`3d06a3ed53`) 하나입니다.
- OPENSTEP 과 직접 관련된 것:
  - `76e654f1e7`·`d6f66cf2d2`: `sparc32-espdma` 의 `esp-irq-delay-ns` 속성. 기본값은 500 µs(`76e654f1e7`) → 10 µs(`3adaf796c5`) → 200 µs(`d6f66cf2d2`)로 바뀌었고, 지금은 200 µs 입니다. `hw/dma/sparc32_dma.c` 의 주석은 OPENSTEP 4.2 SPARC 커널이 잠금을 놓기 직전에 인터럽트 레벨을 낮춰, 이미 걸려 있는 SCSI 인터럽트가 교착을 낸다고 설명합니다. 커밋 설명에는 10 µs 에서 6 회 중 3 회 멈춤, 100·200 µs 에서 8 회 중 0 회라고 적혀 있습니다(포크 작성자의 측정이며 이 저장소에서 잰 것은 아닙니다).
  - 이것은 `11_emulation/SPARC_INSTALL_HANG_NOTES.md` 의 선택지 1(ESP 완료 인터럽트 지연)과 같은 방향이고, `HANDOFF_SPARC_ESP.md` 가 계획하던 대응입니다.
  - 그 밖에 `hw/sparc/sun4m.c`(이름 없는 SBus 노드, `intr`), `hw/scsi/scsi-disk.c`(MODE SENSE page 0), `hw/display/tcx.c`(THC 주소) 등에 OPENSTEP 을 위한 수정이 있습니다.
- OpenBIOS(`pc-bios/openbios-sparc32`)는 qemu-NeXT 와 SHA-256 이 같습니다(`bf6e231e…`).
- 서브프로젝트 고정 판: `keycodemapdb`·`berkeley-softfloat-3`·`berkeley-testfloat-3`·`dtc` 는 qemu-NeXT 의 것과 같은 revision 입니다. `slirp` 는 다릅니다(포크는 upstream libslirp `26be815b…`, qemu-NeXT 는 NeXT BOOTP 용 `blanham/libslirp ff3ef960…`).
- 남은 디스크 공간은 약 14 GB 입니다.
- SPARC 디스크(`09_validation/images/sparc/openstep42-sparc-hdd.qcow2`)의 맨 위 상태는 2026-10-01 개발자 패키지 설치 중 멈춘 상태입니다. 내부 스냅샷은 `phase1-done`·`phase2-before-tcx`·`phase2-hang-q11`·`install-done`·`before-devtools` 다섯입니다.

방법:
1. 소스: `11_emulation/qemu-sparcstep/` 을 고치지 않고, 그 안에서 `configure` 하지 않습니다. HEAD `a6abc3b5…` 와 깨끗한 작업 트리를 빌드 전후에 확인합니다.
2. 서브프로젝트: `keycodemapdb`·`berkeley-softfloat-3`·`berkeley-testfloat-3` 은 qemu-NeXT 의 사본을 복사합니다. 복사 전에 revision 이 wrap 의 값과 같고, softfloat·testfloat 의 `packagefiles` 가 같음을 확인합니다. 이 디렉터리들은 포크의 `subprojects/.gitignore` 에 있어 작업 트리를 더럽히지 않습니다. 다르면 복사하지 않고 meson 내려받기를 허용합니다(고정 revision).
3. 빌드: 새 스크립트 `11_emulation/scripts/build-qemu-sparcstep.sh` 를 만듭니다.
   - out-of-tree `11_emulation/build/qemu-sparcstep/` 에서 빌드합니다.
   - 옵션: `--target-list=sparc-softmmu --enable-gtk --enable-slirp --disable-docs --disable-werror --disable-download --disable-fdt --disable-rust`. slirp 는 시스템 libslirp 를 씁니다(SPARC 은 NeXT BOOTP 가 아니라 hostconfig 정적 값).
   - 대상은 `qemu-system-sparc`·`qemu-img` 만입니다. 끝에 SHA-256 과 `--version` 을 출력합니다.
   - 기존 `build/qemu-NeXT-lab/` 와 `build-qemu.sh` 는 그대로 둡니다(i386·m68k 영향 없음).
4. 실행 스크립트 `vm-sparc.sh`:
   - 기본 실행 파일을 `build/qemu-sparcstep/qemu-system-sparc` 로 바꾸고, SHA-256 을 고정해 확인합니다(`vm-m68k.sh` 와 같은 방식).
   - 이전 빌드는 `--lab`(11.0.90), Ubuntu 6.2 는 `--qemu62` 로 남깁니다.
   - 기계 구성(SS-5, 64 MB, OpenBIOS, cg3/TCX, SCSI ID, `taskset -c 0`, RTC)은 바꾸지 않습니다. 에뮬레이터 하나만 바꿔야 결과의 원인을 가를 수 있습니다. `esp-irq-delay-ns` 는 포크 기본값(200 µs)을 씁니다.
5. 시험(원래 디스크는 쓰지 않음):
   - 디스크 사본을 scratchpad 에 만들고 `before-devtools` 스냅샷으로 되돌립니다(원본과 사본의 해시를 기록).
   - S1(자동): 사본을 `vm-sparc.sh boot --snapshot` 으로 머리 없이(`-display vnc=unix:…`, §2 주의대로) 5 회 부팅합니다. QMP `screendump` 로 화면을 받습니다. **통과 조건(미리 정함): 5 회 모두 10 분 안에 로그인 창 또는 Workspace 가 보이고, QEMU 가 살아 있음.**
   - S2(사람 조작): 멈춤을 냈던 부하(개발자 CD `--cd OS42_DEV_ISO` 에서 ProfileLibs·GNUSource 설치)를 사본에서 사용자가 해 봅니다. 결과는 기록만 합니다.
6. 기록: `MANIFEST.json`(qemu_sparcstep 항목: remote·branch·head·빌드 옵션·SHA-256), `11_emulation/README.md` 표, `QEMU_VM_CONFIGURATIONS.md` §0.1·§2, `SPARC_INSTALL_HANG_NOTES.md` "현재 우회", DECISIONS(사용자 지시), 이 절의 결과.
7. 되돌리기: 이전 두 실행 파일과 스크립트 옵션이 남으므로, `vm-sparc.sh --lab` 또는 `--qemu62` 로 언제든 돌아갈 수 있습니다.

### 교차검토(codex `gpt-6.1-sol`) 판정과 계획 수정

| 검토 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| configure 는 tooling 묶음(pip ≥ 23.2.1, wheel ≥ 0.41.2)을 무조건 확인하는데 시스템 Python 은 pip 22.0.2·wheel 0.37.1 이라 실패함 | 포크 `pythondeps.toml` 38–45 행, `configure` 986 행 부근, `python3 -m pip --version`, `import wheel`; 이 호스트의 Python 은 3.10 하나뿐; qemu-NeXT 의 요구는 pip ≥ 20.3.4·wheel ≥ 0.34.2 라 이전 빌드는 통과 | ✅ 아래 수정 1 |
| 옵션 이름은 유효하고, sparc 는 FDT 가 필요 없음 | `scripts/meson-buildoptions.sh` grep, `configs/targets/sparc-softmmu.mak` 에 `TARGET_NEED_FDT` 없음, `meson.build` 3347 행 | ✅ |
| 서브프로젝트 셋을 복사하면 됨(이미 풀린 `meson.build` 를 그대로 받음) | revision·packagefiles 비교(위 사실) | ✅ 복사 뒤 configure 로 다시 확인 |
| `vm_disk()` 는 SPARC 의 `--disk` 를 거부하므로 S1 이 사본을 고를 수 없음 | `vm-common.sh` 71–86 행 | ✅ 아래 수정 2 |
| `vm-sparc.sh` 는 늘 `-display gtk` 를 주고, `-display vnc=…` 는 원격 접속만 더할 뿐 GTK 를 끄지 않음 | `vm-sparc.sh` 41 행, 포크 `system/vl.c` 1135–1147 행(`display_remote++` 뒤 return) | ✅ 아래 수정 3 |
| SS-5 기본 CPU·TCX·cg3·`1024x768x8`·CD 블록 크기 속성은 그대로 지원 | 포크 `sun4m.c`, `scsi-disk.c` | ✅ 인자 그대로 |
| 기본 NIC 는 그대로이나 SS-5 에 `sun-bpp` 가 생기고(`sun4m.c:1343`), CS4231 이 실제 DMA 를 하며, LEDMA 기준 주소 레지스터의 초기값이 바뀜(`sparc32_dma.c:252–260`) → 인자를 그대로 두어도 ESP 수정만 따로 가를 수는 없음 | 해당 줄을 읽음 | ✅ 이번 목적은 "검증된 브랜치를 쓰는 것"이므로 받아들이고, 게스트의 장치 인식을 기록함 |
| 사본은 내부 스냅샷째 복사하고 오프라인으로 `before-devtools` 를 적용한 뒤 `-snapshot` 으로 띄우면 됨 | `qemu-img snapshot -l -U`(다섯 스냅샷) | ✅ |
| VNC 용 `keymaps/en-us` 는 빌드에 생긴다는 보장이 없음 | 포크 `pc-bios/keymaps/meson.build` 43 행(`native_qemu_keymap` 이 있을 때만) | ✅ 빌드 뒤 확인, 없으면 §2 의 `-L` 우회 |
| 화면과 살아 있는 프로세스만으로는 멈춘 Workspace 도 통과함 → 게스트 응답 확인이 필요하고, S1 은 부팅 수용 시험일 뿐 안정성 주장은 S2 반복이 필요함 | `SPARC_INSTALL_HANG_NOTES.md`(멈춤 때도 QEMU 는 running) | ✅ 아래 수정 4 |
| 기본값 변천(500 → 10 → 200 µs), 병합 다섯, 333 MiB | `git show` 세 커밋, `git log --merges` | ✅ 위 사실을 고침 |
| 컴파일러·Python·Meson 판, 확정 옵션, 공유 라이브러리, 펌웨어·keymap 해시를 기록할 것; 포크는 GPLv2 | 포크 `LICENSE` | ✅ 기록에 더함. 포크는 무시 대상이라 커밋하지 않음 |

계획 수정(실행 전 고정):
1. Python: `/usr/bin/python3.10` 으로 전용 venv `11_emulation/build/py-sparcstep/` 를 만들고 PyPI 에서 `pip==24.3.1`·`wheel==0.45.1` 만 받습니다(받은 파일 이름·해시를 기록). configure 에 `--python=11_emulation/build/py-sparcstep/bin/python3` 을 줍니다.
2. `vm-common.sh` 의 `--disk`: 지금(i386 raw)에 더해 SPARC `boot` 에서도 받습니다. 조건은 `--snapshot` 필수, 읽을 수 있는 qcow2(머리 `QFI\xfb`)입니다. 원래 디스크는 쓰지 않습니다.
3. `vm-sparc.sh`:
   - `--vnc SOCK` 를 더합니다. 이때 화면 인자는 `-display vnc=unix:SOCK -monitor none` 이고 GTK 는 쓰지 않습니다.
   - `--lab` 과 `--qemu62` 는 함께 쓸 수 없습니다.
   - 되돌리기 예: `vm-sparc.sh boot --lab`.
4. S1 통과 조건(미리 정함): 5 회 모두 10 분 안에 로그인 창이 보이고, QMP `send-key` 로 글자 하나를 넣은 뒤의 화면이 넣기 전과 달라야 합니다(게스트가 입력에 응답함). 매 회 QMP `quit` 로 끝냅니다. 화면(PNG)·`query-status` 를 `11_emulation/records/sparcstep-s1-20261023/` 에 남깁니다. S1 은 부팅 수용 시험입니다. 안정성은 S2 를 사용자가 되풀이한 결과로만 말합니다.
5. 빌드 기록: gcc·Python·Meson 판, `meson introspect --buildoptions` 의 주요 값, `ldd` 공유 라이브러리, OpenBIOS·keymap 해시, 빌드 디렉터리 크기를 `MANIFEST.json` 과 구성 문서에 남깁니다.

### 중간 결과(2026-10-23) — S1 은 아직 통과하지 못함

빌드:
- configure 는 Python ≥ 3.12 도 요구했습니다(계획에 없던 조건). 시스템 Python 은 3.10 뿐이라, uv 가 설치한 CPython 3.12.12(`~/.local/share/uv/python/cpython-3.12.12-linux-x86_64-gnu`, 실행 파일 SHA-256 `4304de9f…`)로 전용 venv `11_emulation/build/py-sparcstep/` 를 만들고 `pip==24.3.1`·`wheel==0.45.1`·`setuptools==75.8.0` 을 받았습니다(`build-qemu-sparcstep.sh` 가 해시를 확인).
- `11_emulation/build/qemu-sparcstep/`(233 MiB): `qemu-system-sparc` SHA-256 `d64a3948524cda028a29f5177420b8910ae988e46abccaaf97bbcb3fca7259d1`, `qemu-img` `20b1e17c…`, 판 `11.1.50 (v11.1.0-2482-ga6abc3b5b0)`. gcc 12.3.0, Meson 1.12.0, 시스템 libslirp 4.6.1. 빌드 전후 포크 HEAD·작업 트리는 그대로입니다.
- `en-us` keymap 은 빌드에 생기지 않아(qemu-keymap 없음), 호스트 `qemu-system-data` 의 `keymaps/en-us`(SHA-256 `52cf4c52…`)만 담은 `build/sparcstep-keymaps/` 를 `--vnc` 일 때 `-L` 로 줍니다.
- 스크립트: `vm-sparc.sh` 기본 = sparcstep(해시 고정), `--lab`·`--qemu62`(서로 배타), `--vnc SOCK`; `vm-common.sh` 의 `--disk` 가 SPARC `boot` 의 qcow2 를 받습니다(`--snapshot` 필수).

S1 시험에서 본 것(디스크 사본, `before-devtools`; 원래 디스크의 SHA-256 은 시험 전후 `625c6284…` 로 같음):
1. **부트로더 자동 시작의 예외**: `boot:` 가 찍히는 순간 OpenBIOS 의 예외 고리(PC 0x6658, `%l1` = 0x8a1bc, `%g1` = 0x21)로 떨어집니다. 0x8a1bc 는 부트로더의 `ld [%g1 + 0x1d0], %o1`(`%g1` = `[%fp-76]`)입니다. sparcstep·lab 모두 같고, GTK(실제 화면·Xvfb)·VNC 모두 같습니다. QEMU 6.2 도 같은 화면에서 멈췄습니다. §2 의 "`-display none` 에서만 멈춘다" 는 기록과 다릅니다.
   - `boot:` 전에 Return 이 들어와 있으면 예외 없이 커널로 넘어갑니다. 그래서 시험 도구는 8 초부터 커널에 들어갈 때까지 0.5 초마다 Return 을 넣습니다(보통 2 회).
2. **sparcstep 에서 커널 부팅**: 장치 등록(esp0, ledma0, tcx0, zs0/1, sd0, sd1 CD, TYPE5Keyboard0), `/dev/rsd0a: file system clean`, "Configuring SS5 Audio"(SunAudio) 까지 갑니다. lab 빌드에서 나오던 `sd0: Illegal request; FATAL. … op:Mode Sense` 가 sparcstep 에서는 없습니다.
3. **로그인 전 대기**: "Setting tape block size for /dev/nrst1" 뒤 `◆` 줄이 약 15 초마다 계속 찍히고 로그인 창으로 가지 않습니다(10 분 상한까지). 일본어판(os42j)의 콘솔 메시지가 `◆` 로 보이는 것으로 추정합니다. 콘솔은 입력을 받습니다(`a`·`c` 가 찍힘). §2 의 "NetInfo 부모 검색에서 `c`" 를 넣어도 넘어가지 않았습니다. lab 빌드는 150 초에 아직 그 앞 단계였습니다(비교 미완).
- 판정: 미리 정한 S1 통과 조건(5 회 모두 로그인 창)은 아직 시험하지 못했습니다. 3 은 에뮬레이터가 아니라 설치된 게스트의 설정(네트워크·NetInfo) 문제일 가능성이 크지만 확인하지 않았습니다.

## SPARCstation 20(실 Sun PROM) 실행 준비 계획 (2026-10-24, 사용자 지시, 코딩 전)

사용자 지시: "qemu-sparc 을 실행한 argument 는 다음과 같습니다. 참고해서 qemu-sparc 구동시에 사용될 수 있도록 미리 준비해주세요." 받은 명령의 뜻은 다음과 같습니다.
- 기종·자원: `-M SS-20 -smp 1 -m 448`, 실 Sun PROM `-bios ss20_v2.25.rom`
- 화면: `-display sdl`, `-vga cg14 -g 1152x900x24`
- 디스크: raw `os42j-sparc.img` 를 SCSI 3 에(`vendor="SUN"`, `product="SUN2.1G"`, `removable=off`, `dpofua=off`)
- NVRAM: `nvram-sparc.bin` 을 `-drive if=mtd`
- 네트워크: `lance` NIC, MAC `08:00:20:C0:FF:EE`, user net
- 빈 CD 드라이브를 SCSI 6 에

확인한 사실(이번 세션):
- 세 파일(`ss20_v2.25.rom`·`os42j-sparc.img`·`nvram-sparc.bin`)은 이 호스트의 루트 파일 시스템, 작업 영역, 홈 디렉터리에서 찾지 못했습니다(이름 검색 0). `11_emulation/firmware/` 의 SS-20 PROM 은 2.22 입니다. PATH 에는 `qemu-system-sparc` 가 없습니다.
- 세 빌드 가운데 `cg14` 를 가진 것은 sparcstep(`build/qemu-sparcstep`, 11.1.50, SHA-256 `d64a3948…`, `vm-sparc.sh` 의 고정값과 같음)뿐입니다. lab(11.0.90)·Ubuntu 6.2 는 `tcx`·`cg3` 만 있습니다.
- sparcstep 은 SS-20·`sdl`·`lance`·`scsi-hd` 의 `vendor`·`product`·`removable`·`dpofua` 를 받습니다.
- sparcstep `hw/sparc/sun4m.c:1239` 는 `drive_get(IF_MTD, 0, 0)` 을 m48t08 NVRAM 에 붙입니다. `:699–722` 는 SS-20 PROM 2.25 의 1920x1080 선택을 고치는 처리입니다.
- `hw/rtc/m48t59.c:579–586` 은 NVRAM 파일 길이가 장치 크기와 다르면 파일 길이를 바꿉니다(쓰기). `-snapshot` 이면 모든 드라이브(NVRAM 포함)의 쓰기가 임시 파일로 갑니다.
- 기존 `vm-sparc.sh` 는 SS-5·OpenBIOS·저장소 qcow2 디스크 VM 입니다. `vm-common.sh` 는 "VM 하나에 스크립트 하나" 꼴입니다.

방법:
1. 새 실행 스크립트 `11_emulation/scripts/vm-sparc20.sh`(git 추적). 받은 명령을 그대로 만들되, 이 저장소의 규칙을 더합니다.
   - QEMU 는 sparcstep 고정 빌드(해시 확인).
   - 매체는 `site.conf` 의 새 키 `SS20_PROM`·`SS20_DISK`·`SS20_NVRAM` 에서 받습니다(위치는 커밋하지 않음). MAC 은 `SS20_MAC`(없으면 받은 값)입니다.
   - 실행 전에 PROM·디스크·NVRAM 의 크기와 SHA-256 을 찍습니다(기록용; 값은 고정하지 않음).
   - 디스크가 qcow2 이면 멈춥니다(raw 만).
   - `boot` 한 모드입니다.
     - 선택: `--snapshot`(디스크·NVRAM 모두 쓰지 않음), `--cd ISO|KEY`(빈 CD 자리에 넣음), `--disk RAW`(`--snapshot` 과 함께만; 재조립 커널을 넣은 시험 디스크 사본), `--gdb-wait`, `--vnc SOCK`(SDL 대신; `vm-sparc.sh` 와 같은 keymap 처리), `-- QEMU args`
     - 기본 화면은 `sdl` 이고 모니터는 이 터미널입니다.
   - QMP·GDB 소켓은 `vm_sockets sparc20`(`/tmp/kr-sparc20-*.sock`)이고, 다른 VM 과 겹치지 않습니다.
   - 호스트 코어 고정(`taskset -c 0`)은 `vm-sparc.sh` 와 같게 기본으로 둡니다(ESP 경합 기록, `SPARC_INSTALL_HANG_NOTES.md`). 받은 명령과 같게 하려면 `--no-pin` 을 씁니다.
2. `scripts/site.conf.example` 에 키 넷과 설명을 더합니다. 이 호스트의 `site.conf`(무시됨)에는 빈 키를 덧붙입니다. 경로는 사용자가 채웁니다.
3. `README.md` 의 Run 절과 `QEMU_VM_CONFIGURATIONS.md` 에 SS-20 구성을 적습니다.
4. 확인(실제 매체 없이):
   - `bash -n`
   - scratchpad 에 스크립트 사본·가짜 `site.conf`·빈 raw 디스크(qemu-img)·0 으로 채운 8 KiB NVRAM·`firmware/` 의 SS-20 PROM 2.22 를 두고, `-S`(멈춘 채) + `--vnc` 로 띄웁니다. QMP 로 `query-status`·장치 목록(`info qtree` 의 cg14·lance·scsi-hd·scsi-cd)을 확인한 뒤 끝냅니다.
   - `--snapshot` 이면 가짜 디스크·NVRAM 의 해시가 그대로임을 확인합니다.
   - 저장소의 실제 SPARC 디스크·매체는 건드리지 않습니다.

하지 않는 것: PROM 2.25 의 입수·저장소 반입(사용자 파일), 실제 부팅 시험(매체가 이 호스트에 없음; 사용자가 경로를 채운 뒤).

### 교차검토(codex `gpt-6.1-sol`) 판정과 계획 수정

제 오류: "NVRAM 파일 길이가 장치 크기와 다르면 파일 길이를 바꿈" 은 틀렸습니다. `m48t59.c:578–592` 는 **빈** 파일만 장치 크기(m48t08, 8192 B)로 늘리고, 비어 있지 않은데 크기가 다르면 "NVRAM backing file must be … bytes" 로 멈춥니다.

| 검토 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| `cg14` 는 세 빌드 가운데 sparcstep 에만 있음; `IF_MTD` NVRAM | 이번 세션 `-vga help`·`sun4m.c:1239` | ✅ |
| PROM 2.25 처리는 cg14 1920x1080 에만 쓰이고 1152x900 에는 해당 없음 | `sun4m.c:699–722` 읽음 | ✅ 계획 문구를 한정 |
| NVRAM 크기 처리 | `m48t59.c:578–592` 읽음 | ✅ 제 오류 |
| 실행 때마다 NVRAM ID PROM(0x1fd8–)을 MAC·기종 값으로 다시 쓰고, 설정이 없는 NVRAM 이면 기본값 전체를 씀; `-S` 로도 일어남 | `sun4m.c:148–190` 읽음 | ✅ 문서에 적음 |
| `-snapshot` 은 받은 `-drive` 들(mtd 포함)의 쓰기를 임시로 돌림(드라이브가 `snapshot=off` 이면 예외) | 설계(스크립트는 `snapshot=off` 를 쓰지 않음) | ✅ |
| `-bios` 는 주어진 경로를 먼저 그대로 읽음 → 절대 경로로 줄 것 | `util/datadir.c:33–40` 읽음 | ✅ |
| 448 MiB 는 SS-20 상한 0xf00000000 안; `-smp 1` 은 CPU 1 개(최대 4) | `sun4m.c` ss20 hwdef(이번 세션) | ✅ PROM 의 메모리 검사는 미확인 |
| `cg14` 는 깊이 속성이 없어 `x24` 가 화소 모드를 고정하지 않음 | `cg14.c:670–673` 속성 목록 | ✅ 문서에 적음 |
| `-net nic,…,netdev=` 꼴은 그대로 됨; `vendor="SUN"` 의 따옴표는 셸에서 사라지므로 값에 따옴표를 넣지 않음; 경로의 쉼표는 `,,` 로 | QEMU 옵션 규칙 | ✅ |
| 빈 CD 는 `file=` 없이 됨; `vm_cd` 는 `--cd` 가 있을 때만 부를 것(없으면 기본 ISO 를 요구); 기존 스크립트의 512 B CD 블록·RTC·boot 순서·cache 설정을 들여오지 않음 | `vm-common.sh:46–52`(이번 세션 읽음) | ✅ |
| `vm_disk` 는 이 VM 에 맞지 않음 → 디스크 선택·검사(정규 파일, 0 아님, 512 배수, qcow2 아님)를 스크립트가 직접 | `vm-common.sh:76–99` | ✅ |
| `--vnc`·`--no-pin` 은 스크립트가 직접 해석, `--serial` 은 거부; `SS20_MAC` 은 `vm_media` 로 읽지 못함(파일 검사) | `vm-common.sh:13–42` | ✅ |
| `taskset` 은 관례이지 해결책이 아님(고정해도 멈춘 기록 있음) | `SPARC_INSTALL_HANG_NOTES.md`(미재확인) | ⚖️ 기본 유지, 문서에 "관례" 로 적음 |
| 시험은 분리한 사본 트리·가짜 설정·버릴 매체·시험 전용 소켓 이름으로; `-S` 로도 NVRAM 은 쓰이므로 NVRAM 해시 비교가 snapshot 보호를 시험함; 디스크는 일부러 쓴 뒤 해시 비교; `query-block` 으로 선택 파일·빈 CD·덮개 확인; 상태는 `running:false` | 설계 | ✅ |

설계 수정(코딩 전 고정):
- `SS20_NVRAM` 은 정규 파일이고 크기 0 또는 8192 B 여야 합니다. `--snapshot` 이 없으면 쓰기 가능해야 합니다.
- 실행 때 NVRAM 이 쓰인다는 것(ID PROM 다시 씀, 빈 NVRAM 은 기본값)을 배너와 문서에 적습니다.
- 경로는 절대 경로로 바꾸고, `-drive` 값의 쉼표는 `,,` 로 바꿉니다. 실제 실행 명령 전체를 찍습니다.
- 시험(`scratchpad` 사본 트리, 소켓 이름 `sparc20test`):
  - 부정 시험: 키 없음, qcow2 디스크, 512 배수 아님, NVRAM 크기 틀림, `--disk` 를 `--snapshot` 없이, `--serial`
  - 긍정 시험(`--snapshot --vnc … -- -S`): QMP `query-status`(`running` false), `query-block`(disk0·mtd·cd0), `info qtree`(cg14·lance·scsi-hd vendor/product·scsi-cd); `qemu-io disk0 "write 0 512"` 로 디스크에 쓴 뒤 끝내고 가짜 디스크·NVRAM 해시가 그대로인지
  - 대조: `--snapshot` 없이 같은 시험을 하면 가짜 NVRAM 이 바뀌는지(문서화한 동작의 확인)

### 결과(2026-10-24) — 준비 완료, 실제 매체로의 부팅은 시험 전

- `11_emulation/scripts/vm-sparc20.sh`(새 파일, 실행 권한은 `vm-sparc.sh` 와 같음). `bash -n` 통과.
- `scripts/site.conf.example` 에 `SS20_PROM`·`SS20_DISK`·`SS20_NVRAM`·`SS20_MAC` 와 설명을 더했습니다.
- 이 호스트의 `site.conf`(git 제외)에는 빈 키 넷만 덧붙였고, 기존 값은 그대로입니다(덧붙이기 전 사본은 scratchpad).
- `README.md`(배치 표·Run·설명 한 덩이)와 `QEMU_VM_CONFIGURATIONS.md`(0.2 표 한 줄, 새 절 "2a. SPARC — SPARCstation 20")를 고쳤습니다.
- 시험(scratchpad 사본 트리, 소켓 `sparc20test`, 버릴 매체: 64 MiB raw 디스크, 0 으로 찬 8192 B NVRAM, `firmware/` SS-20 PROM 2.22 사본, 실제 저장소 이미지·소켓은 쓰지 않음):
  - 부정 시험 8 개가 모두 정한 오류로 멈춤:
    - 모드 없음, `--serial`
    - `--disk` 를 `--snapshot` 없이
    - qcow2 디스크, 512 배수가 아닌 디스크
    - NVRAM 크기 100 B
    - `SS20_PROM` 키 없음
    - 틀린 MAC
  - 긍정 시험(`--snapshot --vnc … -- -S`):
    - QMP `query-status` 는 `running` false(`prelaunch`)
    - `query-block`: `disk0`·`mtd0` 은 임시 qcow2 덮개 아래 원래 raw 파일, `cd0` 은 빈 채
    - `info qtree`: `cg14`·`lance`·`scsi-hd`(`vendor "SUN"`·`product "SUN2.1G"`·SCSI 3)·`scsi-cd`(SCSI 6)·`sysbus-m48t08`
    - `qemu-io disk0` 로 0x5a 를 512 B 쓰고 같은 무늬로 읽으면 통과, 0 으로 읽으면 "Pattern verification failed"(쓰기가 실제로 됨)
    - 끝낸 뒤 가짜 디스크·NVRAM 해시가 그대로이고, 소켓 파일이 남지 않음
  - 대조(`--snapshot` 없이): 같은 시험 뒤 디스크와 NVRAM 파일이 둘 다 바뀜(문서에 적은 동작과 같음).
- 시험하지 않은 것:
  - SDL 창(이 시험은 VNC)
  - 사용자 PROM 2.25 의 실행
  - 설치 디스크로의 부팅·로그인
  - 이 호스트에는 세 파일이 없습니다. 사용자가 `site.conf` 에 경로를 채운 뒤 `bash 11_emulation/scripts/vm-sparc20.sh boot --snapshot` 으로 먼저 확인합니다.

## SS-20 첫 부팅 관찰과 CG14 화면 드라이버 설정 계획 (2026-10-25, 코딩 전)

사용자 지시: PROM 2.22 로 부팅하고, 부팅을 확인한 뒤 `vm-sparc20.sh` 의 기본값을 성공한 값으로 채웁니다. 화면 문제는 "호스트에서 nextufs 로 고침"(사용자 선택), 디스크 바탕은 내부 스냅샷 `before-devtools`(사용자 선택, 2026-10-25).

관찰(2026-10-24, `vm-sparc20.sh boot --snapshot`, PROM 2.22, 디스크 = qcow2 맨 위 층을 raw 로 바꾼 것 `8c5a1cc9…`, 빈 NVRAM):
- OBP 2.22 가 cg14 에서 뜹니다(448 MB, MAC 8:0:20:c0:ff:ee). `probe-scsi` 는 Target 3 `SUN SUN2.1G`, Target 6 QEMU CD-ROM 을 보입니다.
- 빈 NVRAM 은 기본값으로 채워져 `diag-switch?` 가 true 이고, 그래서 네트워크 부팅을 시도합니다. 세션마다 `setenv diag-switch? false` 와 `boot disk` 로 디스크 부팅했습니다(`--snapshot` 이라 NVRAM 은 남지 않음).
- 커널은 "Starting OPENSTEP" 까지 갑니다. 첫 부팅은 파일 시스템 검사 뒤 다시 시작했고, 둘째 부팅은 "Configuring Network" 뒤 WindowServer 가 `InitDrivers: Help! No Display drivers loaded!` 를 되풀이했습니다.

원인(디스크를 nextufs 로 읽어 확인):
- `/NextLibrary/Devices`(= `/private/Drivers/sparc`, 같은 inode 18816)의 `System.config/Instance0.table`(266 B): `"Boot Drivers" = "S24FrameBuffer SunLe SCSAController TYPE5Keyboard";`, `"Active Drivers" = "SUNMouse SunAudio";`. 설치는 SS-5·TCX 에서 했으므로 화면 드라이버는 S24FrameBuffer(`"Prom Name" = "SUNW,tcx"`) 하나뿐입니다.
- `CG14FrameBuffer.config` 는 있습니다(`CG14FrameBuffer_reloc`, `Default.table` 366 B, `Display.modes`, `English.lproj`). `Default.table` 의 `"Prom Name" = "cgfourteen"` 은 OBP 의 cg14 장치 이름과 같습니다. 그러나 `Instance0.table` 이 없고 Boot Drivers 에도 없습니다.
- 비교: `S24FrameBuffer.config/Instance0.table`(308 B, 0644 root/0)은 그 `Default.table`(308 B, 0444)과 같은 키·값을 순서만 바꿔 담고 있습니다.
- 디스크 상태: 맨 위 층은 2026-10-01 개발자 패키지 설치 중 멈춘 상태라 `nextufs fsck -n` 이 고아 파일 9 개, 길이 0 디렉터리(`/NextLibrary/Receipts/ProfileLibs.pkg`), 블록 수·링크 수·비트맵 오류를 냅니다(종료 코드 8). 스냅샷 `before-devtools`(= `install-done`, raw SHA-256 `6d9bb001…`)는 경고가 없습니다(22781 files, 225815 used). System.config 내용은 두 상태가 같습니다.

계획:
1. 바탕 디스크: 지금의 `09_validation/images/sparc/openstep42-sparc-ss20.raw`(맨 위 층, `8c5a1cc9…`; qcow2 에서 언제든 다시 만들 수 있음)를 지우고, `qemu-img convert -U -f qcow2 -O raw -l snapshot.name=before-devtools` 로 같은 이름에 다시 만듭니다. 조건: SHA-256 `6d9bb001…`, `nextufs fsck -n` 경고 없음. qcow2(`625c6284…`)는 바뀌지 않아야 합니다.
2. 쓸 내용(scratchpad 의 호스트 파일, Python 으로 만들고 바이트를 확인):
   - `System.config/Instance0.table`: 원래 266 B 에서 Boot Drivers 줄만 `"Boot Drivers" = "S24FrameBuffer CG14FrameBuffer SunLe SCSAController TYPE5Keyboard";` 로 바꿉니다(S24 는 남겨 TCX 기계에서도 같은 디스크가 쓰이게 함). 다른 바이트는 그대로입니다.
   - `CG14FrameBuffer.config/Instance0.table`: 같은 디렉터리의 `Default.table` 366 B 를 바이트 그대로 씁니다.
3. 쓰기(QEMU 가 꺼져 있음을 확인한 뒤, 디스크 사본이 아닌 SS20_DISK 에):
   - `nextufs mkfile --overwrite DISK /NextLibrary/Devices/System.config/Instance0.table "<내용>"`(인자 하나로 전달; NUL 없음)
   - `nextufs mkfile --from-file DISK /NextLibrary/Devices/CG14FrameBuffer.config/Instance0.table HOSTFILE` (새 파일은 0644, uid 0, gid 0 = S24 의 Instance0.table 과 같음)
4. 쓴 뒤 게이트(모두 통과해야 부팅):
   - `nextufs fsck -n` 5 단계 뒤 경고 줄 없음(종료 코드가 아니라 출력으로 판정), 파일 수 22782.
   - 두 파일을 nextufs 로 찾아 inode 의 블록에서 다시 읽은 바이트 = 2 의 바이트. 모드·uid·gid·nlink 확인.
   - 바탕(1 의 raw 와 해시가 같은 scratchpad 사본)과 1 KiB 단위로 비교해, 바뀐 조각마다 이름을 붙입니다(슈퍼블록, cg 헤더, cs 요약, inode 조각, 디렉터리 조각, 두 파일의 데이터 조각). 이름이 붙지 않는 조각이 하나라도 있으면 실패입니다. inode 조각은 128 B 칸 단위로 보고, 두 파일의 inode 와 그 디렉터리(`CG14FrameBuffer.config`) inode 밖의 칸이 바뀌면 실패입니다.
5. 부팅 시험(`vm-sparc20.sh boot --snapshot`, SDL 화면 + QMP): `setenv diag-switch? false` → `boot disk`. 통과 조건(미리 정함): 15 분 안에 로그인 창 또는 Workspace 화면에 도달하고, 그동안 `No Display drivers loaded!` 가 나오지 않음. QMP `screendump` 로 남깁니다.
6. NVRAM: 5 가 통과하면 `--snapshot` 없이 띄워 OBP `ok` 에서 `setenv diag-switch? false` 만 하고(`printenv` 로 확인) OS 를 부팅하지 않은 채 QEMU 를 끝냅니다. 조건: 디스크 SHA-256 불변, NVRAM 8192 B. 이어서 `--snapshot` 부팅이 사람 입력 없이 디스크로 자동 부팅하는지 확인합니다.
7. `vm-sparc20.sh` 기본값: `site.conf` 에 키가 없거나 비어 있으면 성공한 매체의 저장소 상대 경로를 씁니다(`11_emulation/firmware/sun-ss20-obp-2.22-SunOBP2-22_535-1377-07.ROM`, `09_validation/images/sparc/openstep42-sparc-ss20.raw`, `09_validation/images/sparc/nvram-ss20.bin`). 저장소 밖 경로·계정은 적지 않습니다. `site.conf.example`·README·`QEMU_VM_CONFIGURATIONS.md` 를 맞춥니다.

하지 않는 것: qcow2 와 그 내부 스냅샷 변경, 게스트 안 Configure.app 사용, 드라이버 바이너리·`Display.modes` 변경, `diag-switch?` 이외 NVRAM 설정.

### 교차검토(codex `gpt-6.1-sol`) 판정과 계획 수정

제 오류:
- 위 원인 절의 `CG14FrameBuffer.config` 목록은 잘린 출력에서 옮긴 것입니다. 디렉터리 조각 전체(1024 B)를 읽은 결과 항목은 `English.lproj`·`CG14FrameBuffer_reloc`·`Default.table`·`Display.modes`·`CG14FrameBuffer`·`Japanese.lproj`·`Swedish.lproj`·`Spanish.lproj`·`Italian.lproj`·`German.lproj`·`French.lproj` 이고, `Instance0.table` 은 없습니다(전체 읽기로 확인). 마지막 항목의 남는 칸은 728 B 이고, 새 이름에 필요한 칸은 24 B 라 디렉터리가 커지지 않습니다.
- 계획 3 의 "새 파일은 gid 0" 은 틀렸습니다. 새 파일의 gid 는 부모 디렉터리의 gid 를 받습니다(`nextufs/src/mutate/mutate.c:100–109`). 여기서는 부모 gid 가 0 이라 결과는 같습니다.

| 검토 주장 | 내 검증 방법 | 결과 |
|---|---|---|
| inode 는 0 으로 채운 128 B 에 아는 필드만 써서 다시 씀(시각의 여분 칸·끝 여분 칸은 0 이 됨) → inode 칸은 필드 단위로 비교해야 함 | `nextufs/src/core/layout.c:222–250` 읽음 | ✅ 게이트에 반영 |
| 요약 갱신은 주 슈퍼블록(`slice+0x2000`)과 cs 요약 항목만 고침; 예비 슈퍼블록은 바뀌지 않아야 함 | `layout.c:253–295` 읽음 | ✅ 예비 슈퍼블록·라벨·부트 영역은 바이트 불변을 요구 |
| cg 에서 바뀔 수 있는 것: inode·조각 비트맵, `cg_cs`, `cg_frsum`, 블록 표, `cg_time`, `cg_irotor`(그리고 할당 경로의 rotor) | `alloc.c:23–90` 읽음(inode 할당: 비트, `cg_irotor`, `cg_cs`, `cg_time`) | ⚖️ cg 는 fsck 5 단계가 inode 에서 다시 계산해 비교하므로, 게이트는 비트맵 차이가 기대한 비트(새 inode, 새 조각, 풀린 옛 조각)와 정확히 같은지만 더 봅니다 |
| `--overwrite` 는 새 저장소를 잡고 같은 inode 를 쓴 뒤 옛 저장소를 풂; 세 시각이 바뀜 | `mutate.c:227–252`, `624–680` 읽음 | ✅ |
| 새 파일 gid 는 부모에서 받음 | `mutate.c:100–109` 읽음 | ✅ 제 오류(위) |
| 도구는 트랜잭션이 아님 → 실패하면 바탕에서 다시 만들 것 | `mutate.c:235–251`(inode 를 쓴 뒤 옛 저장소를 풂) | ✅ 규칙으로 추가 |
| 디렉터리 남는 칸이 충분해야 함 | 위 디렉터리 조각 전체 읽기(Python) | ✅ 728 B ≥ 24 B |
| 6 단계는 `--snapshot` 없이 디스크를 쓰기 가능하게 엶 → OBP 에서 멈춰도 쓰기를 막지 못함; 드라이브 단위 `snapshot=on` 이 있음 | `vm-sparc20.sh:62–64,84`, `qemu-sparcstep/blockdev.c:517,576–578` 읽음 | ✅ 6 단계를 고침 |
| 빈 NVRAM 은 QEMU 가 기본 영역 전체를 쓰고, 설정이 있으면 ID PROM(0x1fd8–)만 다시 씀 | `sun4m.c:148–190` 읽음 | ✅ NVRAM 은 전후 바이트를 모두 보관 |
| ID PROM 형식: type 1, 기종 바이트, MAC, 날짜, hostid = MAC 뒤 3 바이트, 앞 15 바이트 XOR | `include/hw/nvram/sun_nvram.h:6–35`, `sun4m.c:1638`(SS-20 `nvram_machine_id = 0x72`) 읽음 | ✅ 검사 추가 |
| NVRAM 파일 쓰기 실패는 `error_report` 만 하고 계속함 | `hw/rtc/m48t59.c:348–356` 읽음 | ✅ stderr 를 보관해 검사 |
| QEMU 정지 확인을 1 단계 앞으로 | 계획 1·3 의 순서 | ✅ |
| 7 단계: `vm_media` 는 키가 없거나 비면 종료하므로 그 뒤에 기본값을 둘 수 없음 | `vm-common.sh:33–41` 읽음 | ✅ SS-20 전용 해석 함수(빈 값이면 `$repo_dir` 기준 기본값, 값이 있는데 읽을 수 없으면 오류) |
| Instance0 를 여는 근거는 Darwin(i386 시대) DriverKit 이지 OPENSTEP SPARC 의 증거가 아님 | `01_resources/upstream/darwin01/driverkit-1/libDriver/User/IOConfigTable.m:149–151`(`Instance%d`), `notes/lono_driver_config:34–45`(Boot Drivers 는 인스턴스 0) 읽음 | ✅ 이 수정은 시험할 가설로 둠 |
| S24 를 남기면 TCX 에서도 쓸 수 있다는 것은 근거 없음 | 시험하지 않음 | ✅ 주장을 지움(S24 는 원래 값이라 남길 뿐) |
| 데이터 할당은 통째로 빈 블록을 씀(조각만 남으면 ENOSPC) | ⏭️ 빈 블록 97904 개라 영향 없음 | ⏭️ |

수정한 계획(앞 계획의 해당 단계를 대신함):
- 1 단계 앞: `pgrep -af qemu-system-sparc` 로 SS-20 QEMU 가 없음을 확인한 뒤 바탕을 만듭니다.
- 4 단계 게이트(바탕 사본과 비교, Python):
  - 바뀐 1 KiB 조각은 다음에만 있어야 합니다: 주 슈퍼블록, cs 요약의 해당 cg 항목, 해당 cg 블록, 세 inode(System.config 의 `Instance0.table` 194897, 새 inode, `CG14FrameBuffer.config` 25536)가 든 inode 조각, 디렉터리 조각 116744, 두 파일의 새 데이터 조각. 예비 슈퍼블록, 라벨, 부트 영역, 그 밖의 모든 바이트는 그대로여야 합니다.
  - inode 칸: 194897 은 size·db·blocks·세 시각만, 25536 은 mtime·ctime(과 atime)만, 새 inode 는 바탕에서 비어 있던 칸이어야 하고 mode 0100644·nlink 1·uid 0·gid(부모 = 0)·size·db·blocks 를 봅니다. 다른 칸은 바이트 불변입니다.
  - 새 데이터 조각은 바탕에서 비어 있던 조각(cg 비트맵)이고, 내용 뒤는 조각 끝까지 0 입니다.
  - 비트맵 차이는 새 inode 비트 1 개 설정, 새 조각 설정, 옛 조각 891152 해제와 정확히 같아야 합니다.
  - 디렉터리 조각: 기존 항목의 이름·inode 는 그대로이고, `French.lproj` 의 reclen 이 줄고 그 뒤에 `Instance0.table` 항목이 생깁니다.
  - `nextufs fsck -n` 은 전체 출력을 보관하고, 5 단계 뒤 요약 줄(`22782 files`)까지 나오며 경고 줄이 없어야 합니다.
  - 어느 명령이든 실패하면 이어서 고치지 않고 1 단계부터 다시 합니다.
- 6 단계: 스크립트를 거치지 않고 같은 구성의 QEMU 명령을 한 번 직접 실행합니다. 디스크 드라이브에만 `snapshot=on` 을 주고 NVRAM 은 그대로 씁니다. OBP 에서 `setenv diag-switch? false` 를 한 뒤 끝냅니다. 그다음 확인할 것:
  - 디스크 SHA-256 불변
  - NVRAM 8192 B, 실행 전후 바이트 보관
  - ID PROM: type 1, 기종 0x72, MAC 08:00:20:c0:ff:ee, hostid = c0:ff:ee, XOR 검사 일치
  - stderr 에 NVRAM 쓰기 오류 없음
  - 새 QEMU 에서 `printenv` 로 `diag-switch?`·`auto-boot?`·`boot-device`·`boot-file` 과 `devalias disk` 를 봅니다. 자동 부팅은 이 값들과 `--snapshot` 부팅 관찰로 판정합니다.

### 실행 결과 (2026-10-25)

- 1 단계: SS-20 QEMU 가 없음을 확인했습니다. 옛 raw(`8c5a1cc9…`, qcow2 맨 위 층)를 지우고 `before-devtools` 에서 다시 만들었습니다. 결과는 `6d9bb001…` 이고, `nextufs fsck -n` 경고가 없습니다(22781 files). qcow2 는 `625c6284…` 그대로입니다.
- 2·3 단계: 두 명령 모두 종료 코드 0 이었습니다.
  - `System.config/Instance0.table`: 266 B 에서 282 B 로 바뀌었습니다. 내용 SHA-256 `146b0e89…` 이고, `diff` 로 보면 Boot Drivers 줄만 다릅니다.
  - `CG14FrameBuffer.config/Instance0.table`: inode 25563, 366 B, SHA-256 `94671b57…`(= `Default.table`)
  - 디스크 SHA-256 은 `a4c2d63f…` 입니다.
- 4 단계 게이트(`ufsgate.py`, scratchpad): 통과했습니다.
  - 바뀐 조각 11 개가 모두 허용 목록 안에 있습니다: 주 슈퍼블록 8, cs 요약 88·94, cg 57·435 블록, inode 조각 3 개, 디렉터리 116744, 새 데이터 891176·116928.
  - 슈퍼블록에서는 `fs_time` 과 cstotal 바이트만 바뀌었습니다.
  - 비트맵은 기대한 대로 바뀌었습니다(새 inode, 새 조각 둘, 옛 조각 891152 해제).
  - inode 칸은 허용한 필드만 바뀌었고, 새 데이터 조각의 끝은 0 입니다.
  - `fsck -n` 은 경고 없이 22782 files 입니다.
  - 게이트 첫 실행은 `blocks` 2 건으로 실패했습니다. 원인은 게이트가 `di_blocks` 를 512 B 단위로 계산한 제 오류였습니다. 이 파일 시스템은 1024 B 단위(`fsbtodb` 0, `DEV_BSIZE` 1024)이고, 바탕 디스크의 한 조각짜리 파일 4 개도 1 입니다. 단위만 고쳐 다시 돌렸고, 다른 기준은 바꾸지 않았습니다.
- 5 단계 부팅(`vm-sparc20.sh boot --snapshot`, SDL):
  - 빈 NVRAM 이라 OBP 가 "Incorrect configuration checksum" 을 내고 기본값을 씁니다(`diag-switch?` true, 네트워크 부팅).
  - Stop-A 를 누르고 `setenv diag-switch? false` 를 했습니다. 이때 본 값은 `auto-boot?` true, `boot-device` `disk net`, `boot-file` 빈 값, `devalias disk` = `/iommu/sbus/espdma@f,400000/esp@f,800000/sd@3,0` 입니다.
  - `boot disk` 를 넣었습니다(00:27:50).
  - 커널 메시지: `/dev/rsd0a: file system clean: skipping check` → 장치 설정 → 00:31:00 화면에서 Workspace(File Viewer, Dock, 1152x900)
  - 그동안 받은 화면에 `No Display drivers loaded!` 는 없었습니다.
  - 미리 정한 통과 조건(15 분 안에 로그인 창 또는 Workspace)을 충족했습니다. 사용자도 화면이 뜬 것을 확인했습니다.
- 5 단계 끝: OPENSTEP 의 power off 뒤에도 QEMU 는 끝나지 않아 QMP `quit` 로 끝냈습니다. 디스크 `a4c2d63f…` 와 NVRAM 0 B 는 그대로였습니다.
- 6 단계(스크립트 밖 한 번의 실행, 명령은 scratchpad `ss20nvram/run.sh`):
  - 디스크 드라이브에 `snapshot=on` 을 주었습니다. QMP `query-block` 에서 `disk0` 은 `/var/tmp` 의 임시 qcow2 덮개 아래 raw 이고, `mtd0` 은 NVRAM 파일에 직접 붙어 있었습니다.
  - QEMU 가 빈 파일을 8192 B 로 늘렸고, OBP 는 다시 "Incorrect configuration checksum" 으로 기본값을 썼습니다.
  - Stop-A 를 누르고 `setenv diag-switch? false` 를 했습니다. `printenv` 결과는 `diag-switch?` false, `auto-boot?` true, `boot-device` `disk net`, `boot-file` 빈 값, `devalias disk` sd@3,0 입니다. 이어서 QMP `quit` 로 끝냈습니다.
  - 결과:
    - 디스크 SHA-256 `a4c2d63f…` 불변, 임시 덮개 남지 않음, QEMU stderr 비어 있음
    - NVRAM 8192 B, SHA-256 `9cad19fe…`, 전후 사본은 scratchpad
    - ID PROM `0172080020c0ffee00000000c0ffee5b`: type 1, 기종 0x72, MAC 08:00:20:c0:ff:ee, hostid c0ffee, XOR 5b 일치
    - 설정 영역에 OBP 문자열(`disk net`, `keyboard`, `screen`, `9600,8,n,1,-`)이 있음
  - 확인: 새 프로세스 `vm-sparc20.sh boot --snapshot` 은 입력 없이 디스크로 자동 부팅해 "Starting OPENSTEP" 그래픽 화면으로 갔습니다(사용자도 확인).
- 7 단계: `vm-sparc20.sh` 에 `ss20_media KEY DEFAULT` 를 두었습니다.
  - `site.conf` 값이 없거나 비면 `$repo_dir` 기준 기본값(PROM 2.22, `openstep42-sparc-ss20.raw`, `nvram-ss20.bin`)을 씁니다.
  - 값이 있는데 읽을 수 없으면 키 이름과 함께 멈춥니다.
  - `site.conf` 가 없을 때 `set -e` 로 끝나지 않도록 `site_value` 가 0 을 돌려주게 했습니다.
  - 시험(scratchpad 사본 트리, 소켓 `sparc20test`, `--snapshot --vnc … -- -S`):
    - ① 키가 있으면 그 경로를 씀
    - ② 키가 비면 기본 경로
    - ③ `site.conf` 가 없으면 기본 경로
    - ④ 읽을 수 없는 키 값이면 `SS20_DISK: cannot read …` 로 rc 1
    - ⑤ 기본 NVRAM 이 없으면 `SS20_NVRAM: cannot read …` 로 rc 1
    - ①–③ 은 QMP `prelaunch` 를 확인한 뒤 끝냈고, 가짜 매체의 해시는 그대로입니다.
  - `QEMU_VM_CONFIGURATIONS.md` 2a 절, `README.md`, `site.conf.example` 을 맞췄습니다.

## SS-20 에 개발자 CD 설치 (2026-10-25, 사용자 지시)

사용자 지시: "현재 상태의 qemu-sparc 에 os42jdev.iso 를 설치하겠습니다. 설치는 제가 qemu 내에서 수동으로 진행하겠습니다. 그 결과물을 새로운 qemu-sparc 의 snapshot 으로 쓰겠습니다."

- 설치 전 상태:
  - 디스크 SHA-256 `f55b31ce…`(수정 시각 00:44). 위 결과의 `a4c2d63f…` 와 다릅니다. 그 뒤 `--snapshot` 없는 부팅이 한 번 있었던 것으로 보입니다(NVRAM 수정 시각 00:43, NVRAM 해시 `9cad19fe…` 는 같음). `nextufs fsck -n` 경고 없음, 22782 files.
  - CD: `os42jdev.iso`(470542336 B, MD5 `d683fbfa…`), `site.conf` 의 `OS42_DEV_ISO` 와 바이트가 같습니다.
- 방법:
  1. QEMU 가 없음을 확인한 뒤 설치 전 디스크와 NVRAM 을 `09_validation/images/sparc/openstep42-sparc-ss20.base-cg14.raw`, `nvram-ss20.base-cg14.bin` 으로 복사합니다(git 무시, 해시 확인).
  2. `vm-sparc20.sh boot --cd OS42_DEV_ISO`(`--snapshot` 없음)로 띄웁니다. 설치와 종료는 사용자가 합니다.
  3. 끝난 뒤 `nextufs fsck -n` 과 영수증(`/NextLibrary/Receipts`)을 확인합니다. 그 상태를 `openstep42-sparc-ss20.devtools.raw`, `nvram-ss20.devtools.bin` 으로 복사해 고정합니다(해시 기록). 작업 디스크(`openstep42-sparc-ss20.raw`)는 설치 뒤 상태로 둡니다.
- 위험: SS-5·QEMU 6.2 에서는 개발자 패키지 설치가 멈췄습니다(ESP 경합, `SPARC_INSTALL_HANG_NOTES.md`). 멈추면 1 의 사본으로 되돌립니다.

### 결과 (2026-10-25)

- 설치 전 백업: `openstep42-sparc-ss20.base-cg14.raw`(`f55b31ce…`)와 `nvram-ss20.base-cg14.bin`(`9cad19fe…`) 모두 해시 일치. 실행 중인 QEMU 명령줄(`/proc/<pid>/cmdline`)에 `-snapshot` 이 없고, CD 가 `os42jdev.iso` 임을 확인했습니다.
- 사용자가 설치한 뒤 OPENSTEP 에서 power off 를 했고, QEMU 는 그 뒤에도 떠 있었습니다. 종료 상태는 다음으로 확인했습니다.
  - 화면: "System shutdown. It's safe to turn off the computer."
  - CPU(HMP `info registers`): pc `0xf009a038` = `_system_power_down+0x10`(심볼은 `03_original/sparc/inventory/symbols.tsv`), `%i7` = `0xf009a058` = `_md_do_shutdown+0x14`
  - HMP `x /i`:
    - `_system_power_down` 은 `0xf0099fc8`(`_halt_cpu+0x2c`)를 문자열 `0xf01171a0` = "System shutdown.\n It's safe to turn off the computer.\n" 로 부른 뒤, `b,a 0xf009a038` 로 제자리에서 돕니다.
    - `_md_do_shutdown` 은 `howto & 0x10000` 이면 이 함수를 부릅니다.
    - 커널이 일부러 머무는 마지막 상태입니다(이 기계에는 소프트웨어 전원 끄기가 없음).
  - 디스크 슈퍼블록(`slice+0x2000`, `fs.h` 의 NeXT `fs_state` = 0xd1): `fs_state` 1(`FS_STATE_CLEAN`), `fs_fmod` 0, `fs_time` 01:40:37
  - `nextufs fsck -n`: 경고 없음, 33529 files, 511658 used
  - QMP `quit` 전후 디스크 SHA-256 이 `1cd6b27b…` 로 같음
- 참고: 설치 전 백업 `base-cg14` 의 `fs_state` 는 2(`FS_STATE_DIRTY`)입니다. 00:43–00:44 의 `--snapshot` 없는 실행이 깨끗하게 내려가지 않은 상태로 보입니다(구조는 fsck 경고 없음). 이 사본으로 부팅하면 부팅 때 fsck 가 돕니다.
- 영수증 `/NextLibrary/Receipts`: `DeveloperTools.pkg`·`DeveloperLibs.pkg`·`DeveloperDoc.pkg`·`GNUSource.pkg`·`ProfileLibs.pkg` 가 생겼습니다(기존 영수증 14 개는 그대로). SS-5·QEMU 6.2 에서 멈췄던 설치가 sparcstep·SS-20 에서는 끝났습니다.
- NVRAM: `9cad19fe…` 에서 `a5acd937…` 로 바뀌었습니다. 다른 바이트는 5 개뿐입니다(0x1ce3 `00→14`, 0x1ce8–0x1ceb `00000000→ffffffff`, ID PROM 앞 영역). 무엇이 왜 썼는지는 확인하지 않았습니다.
- 새 snapshot(읽기 전용, git 무시): `openstep42-sparc-ss20.devtools.raw`(`1cd6b27b…`), `nvram-ss20.devtools.bin`(`a5acd937…`). 작업 디스크 `openstep42-sparc-ss20.raw` 는 같은 상태입니다. `base-cg14` 두 사본도 읽기 전용으로 바꿨습니다.
