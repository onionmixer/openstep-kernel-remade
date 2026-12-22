# x86 `PCKeymap.c` 데이터만 있는 목적 파일 — `x86-PCKeymap` (plan 1081, D411, 2026-12-22)

원본: `03_original/x86/binaries/mach_kernel` SHA-256 `33469393c0843fc741942c3ae9d91d838467d72abd647dcf2e5bf499a3f14890`. 이 객체는 `__text` 가 없습니다.

- 원본 절: `__TEXT,__const`=0x1d58e4+882. 같은 882 바이트가 원본에 두 번 있습니다: 0x1d554a(`EventSrcPCKeyboard.m` 이 `#import` 한 것)와 0x1d58e4(이 객체). 둘째 것을 가리키는 참조는 없습니다.
- 07 파일: `07_kernel/nextdev_private/bsd/dev/i386/PCKeymap.c`(SHA-256 `613e80cf1036325aa57925cda6ef396282d6904a0ae387d16813fefa6bae08a9`, git 밖). 글은 Darwin 0.1 `bsd/dev/i386/PCKeymap.c` 와 거의 같습니다(D030, D032).
- 링크 자리: `EventSrcPCPointer.m` 뒤, `PCPointer.m` 앞(Darwin 0.1 `conf/files.i386:66-68`; 67 행이 `PCKeymap.c`).
- 앞 배치(D058, plan 398): `PCinit.c` 에 `#import` 한 줄. plan 1081 에서 뺐고 `PCinit.c` 는 다시 Darwin 0.1 원문입니다. 앞 diff `x86-PCinit.diff` 는 기록으로 남깁니다.
- **임자는 추론입니다.** 두 배치 모두 원본과 같은 커널을 만듭니다(plan 1080). 근거는 SPARC 원본(같은 사본이 있으나 `pc_support`·`kbd_entries.m` 의 바깥 이름이 없음; plan 1078)과 `files.i386:67` 입니다.
- 최종: 지금 07 에서 재빌드 `s6lo-g1a`(행 403, `06_reconstruction/l2_build_forms-p1081.tsv`), L1 `09_validation/reconstruction/s6lo-g1a-l1-403.json` **OBJECT_MATCH**, `cc -M` 의존 모두 07. 링크 `s6p1081-ln1` = 원본(`cmp`).
