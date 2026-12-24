#!/usr/bin/env python3
"""stage_sparc.py -- plan 811 (M3-SPARC-3, D068): SPARC staging from the 07 overlay trees and the reproduction of
the plan 810 test results.

  python3 10_tools/reconstruction/stage_sparc.py stage STAGE_DIR
  python3 10_tools/reconstruction/stage_sparc.py cmd {cc,d1} OUT.cmd
  python3 10_tools/reconstruction/stage_sparc.py diag RUN_ID STAGE_DIR OUT.json
  python3 10_tools/reconstruction/stage_sparc.py gates WORKDIR
  python3 10_tools/reconstruction/stage_sparc.py compare RUN_ID STAGE_DIR DIAG.json GATES.json WORKDIR OUT.json
  stage and gates take an optional leading --plan N (811 when absent; 815; 822): plan 815 also stages the overlay files
  registered in OVLFROM (generated/simple_clock.h, src/kern/thread_call_private.h) and checks the stage against the
  plan 814 test stage m3p814-stage instead; cmd, diag and compare are plan 811 only.
  Plan 822 (D186) also stages the seven .c files of the 183.34 common overlay (common_18334.COMMON, checked with
  stage_m68k.check_derived against COMMON_MARKERS) and checks the stage against m3p815-stage (precheck_822); its gates
  add fresh plan 811/815 SPARC stages, the plan 822 m68k stage and the plan 821 variant files.
  Plan 824 (D187) adds tty.c (first plan 824 in common_18334.COMMON); precheck_824 checks the stage against m3p822-stage;
  its gates also reproduce the plan 822 SPARC and m68k stages exactly and check the plan 824 m68k stage.
  Plan 828 (D190) stages the SPARC overlay .c files registered in SPARC_C (src/bsd/net/netbuf.c, first plan 828; any
  other .c in the SPARC overlay is still refused); precheck_828 checks the stage against m3p824-stage; its gates also
  reproduce the plan 824 SPARC and m68k stages exactly.
  Plan 830 (D191) stages the common if_venip.c (first plan 830 in common_18334.COMMON); precheck_830 checks the stage
  against m3p828-stage; its gates also reproduce the plan 828 SPARC stage exactly and check the plan 830 m68k stage
  (the m68k copy of if_venip.c carries the same lines).
  Plan 832 (D193) stages the four common vm files (two of them headers: common files may be .c or .h from plan 832 on);
  precheck_832 checks the stage against m3p830-stage; its gates also reproduce the plan 830 SPARC and m68k stages exactly
  and check the plan 832 m68k stage.
  Plan 834 (D194) stages the SPARC overlay src/vm/vm_mem_region.c (SPARC_C, first plan 834); precheck_834 checks the stage
  against m3p832-stage; its gates also reproduce the plan 832 SPARC and m68k stages exactly.
  Plan 837 (D195, D196) stages the common tcp_output.c (10 code lines + the Net/2 notice begin/end block); precheck_837
  checks the stage against m3p834-stage; its gates also reproduce the plan 834 SPARC stage and check the plan 837 m68k stage.
  Plan 839 (D197) stages the SPARC overlay src/bsd/kern/kern_uname.c (SPARC_C, first plan 839; lines 51-76 replaced by
  one marked line); precheck_839 checks the stage against m3p837-stage; its gates also reproduce the plan 837 SPARC and
  m68k stages exactly.
  Plan 841 (D198) stages the SPARC overlay src/bsd/ufs/ufs_dsort.c (SPARC_C, first plan 841; the classic disksort, lines
  55-134 of the 07 file, between two marked lines #ifndef sparc / #endif); precheck_841 checks the stage against
  m3p839-stage; its gates also reproduce the plan 839 SPARC stage exactly.
  Plan 846 (D200) stages the SPARC overlay src/kern/miniMon.c (SPARC_C, first plan 846; lines 159-160 and 217 of the 07
  file replaced, two of them marked plan 846 (SPARC)); precheck_846 checks the stage against m3p841-stage; its gates also
  reproduce the plan 841 SPARC stage manifest exactly.
  Plan 848 (D201) stages the common spec_vnodeops.c (first plan 848 in common_18334.COMMON; the spec_open VBLK case of plan
  847 s01); precheck_848 checks the stage against m3p846-stage; its gates also reproduce the plan 846 SPARC stage manifest
  and check the plan 848 m68k stage against m4p837-stage.
  Plan 850 (D202) stages the SPARC overlay src/bsd/rpc/xdr_mem.c (SPARC_C, first plan 850; the alignment checks of plan 849
  t01, 10 lines marked plan 850 (SPARC)); precheck_850 checks the stage against m3p848-stage; its gates also reproduce the
  plan 848 SPARC stage manifest.
  Plan 853 (D203) stages the SPARC overlay src/bsd/nfs/nfs_vnodeops.c (SPARC_C, first plan 853; plan 851 n03: nfs_pagein
  without the breadDirect branch and line 486 in the _rwvp comparison order, 20 lines marked plan 853 (SPARC));
  precheck_853 checks the stage against m3p850-stage; its gates also reproduce the plan 850 SPARC stage manifest.
  Plan 855 (D204) stages the SPARC overlay src/bsd/vfs/vfs_bio.c (SPARC_C, first plan 855; lines 160-320 of the 07 file, the
  direct-read functions of plan 854, between two marked lines #ifndef sparc / #endif); precheck_855 checks the stage against
  m3p853-stage; its gates also reproduce the plan 853 SPARC stage manifest.
  Plan 857 (D205) stages the SPARC overlay src/bsd/ufs/ufs_vnodeops.c (SPARC_C, first plan 857; plan 856 u02: rwip without
  the i386 directory byte swap, ufs_pagein without the breadDirect branch, 26 lines marked plan 857 (SPARC)); precheck_857
  checks the stage against m3p855-stage; its gates also reproduce the plan 855 SPARC stage manifest.
  Plan 859 (D206) stages the SPARC overlay src/bsd/ufs/ufs_dir.c (SPARC_C, first plan 859; plan 858 d01, the plan 451 m68k
  form for sparc: 7 lines marked plan 859 (SPARC) after lines 77 and 91); precheck_859 checks the stage against m3p857-stage;
  its gates also reproduce the plan 857 SPARC stage manifest.
  Plan 861 (D207) stages the SPARC overlay src/bsd/ufs/ufs_inode.c (SPARC_C, first plan 861; plan 860 i02: the plan 449 m68k
  structure assignments and the NeXTMach uid/gid assignments for sparc, 13 lines marked plan 861 (SPARC)); precheck_861
  checks the stage against m3p859-stage; its gates also reproduce the plan 859 SPARC stage manifest.
  Plan 863 (D208) stages the SPARC overlay src/bsd/ufs/ufs_alloc.c (SPARC_C, first plan 863; plan 862 a01: the 64 marked
  lines of the plan 452 m68k overlay for sparc, marker plan 863 (SPARC)); precheck_863 checks the stage against
  m3p861-stage; its gates also reproduce the plan 861 SPARC stage manifest.
  Plan 865 (D209) stages the SPARC overlay src/bsd/ufs/ufs_vfsops.c (SPARC_C, first plan 865; plan 864 v01: the seven plan
  216 byte swap groups under #ifndef sparc, 14 lines marked plan 865 (SPARC)); precheck_865 checks the stage against
  m3p863-stage; its gates also reproduce the plan 863 SPARC stage manifest.
  Plan 867 (D210, D211) stages the SPARC overlay src/bsd/netinet/tcp_input.c (SPARC_C, first plan 867; plan 866 s01: 07 lines
  302-305 under #else of an #if sparc arm with the NeXTMach mk-108.1 tcp_input.c:281-284 self-assignments, 3 lines marked
  plan 867 (SPARC)); precheck_867 checks the stage against m3p865-stage; its gates also reproduce the plan 865 SPARC stage
  manifest.
  Plan 870 (D212) stages the SPARC overlay src/bsd/kern/init_main.c (SPARC_C, first plan 870; plans 868 r01 + 869 s01:
  classHandler defined before main, kmDisableAnimation() after pfind(1), the chained-assignment hash clearing loop; 9 marker
  lines plan 870 (SPARC)); precheck_870 checks the stage against m3p867-stage; its gates also reproduce the plan 867 SPARC
  stage manifest.
  Plan 872 (D213) stages the SPARC overlay src/bsd/kern/kern_clock.c (SPARC_C, first plan 872), which shadows the 183.34
  common overlay file (OVL order common, sparc: the later file replaces the earlier, D068; the manifest lists the path twice
  in replaced, as the m68k stages do); plan 871 c01: the common overlay with the five m68k plan 455 SIMPLE_CLOCK blocks, the
  m68k ns_div_val left out and myticks = delta_hardclock / 1000; markers plan 872 (SPARC) / plan 872 (Darwin); precheck_872
  checks the stage against m3p870-stage; its gates also reproduce the plan 870 SPARC stage manifest.
  Plan 874 (D214) stages the SPARC overlay src/bsd/kern/vfs_dnlc.c (SPARC_C, first plan 874; plan 873 d01: the four queue
  helpers static inline under #if sparc, the m68k plan 462 groups, 12 marker lines plan 874 (SPARC)); precheck_874 checks the
  stage against m3p872-stage; its gates also reproduce the plan 872 SPARC stage manifest.
  Plan 876 (D215) stages the SPARC overlay src/vm/vm_resident.c (SPARC_C, first plan 876; plan 875 r01: vm_page_startup
  returns round_page(virtual_avail) under #if sparc, the 07 return(vavail) under #else, 3 marker lines plan 876 (SPARC));
  precheck_876 checks the stage against m3p874-stage; its gates also reproduce the plan 874 SPARC stage manifest.
  Plan 880 (D216) stages the SPARC overlay src/bsd/rpc/xdr_mbuf.c (SPARC_C, first plan 880; plan 879 t01: the plan 850
  xdr_mem alignment checks in xdrmbuf_getlong / putlong / inline, 10 lines marked plan 880 (SPARC)); precheck_880 checks the
  stage against m3p876-stage; its gates also reproduce the plan 876 SPARC stage manifest.
  Plan 882 (D217) stages the SPARC overlay src/kern/mach_clock.c (SPARC_C, first plan 882; plan 881 d01: time_of_boot and its
  two adjustments under #ifndef sparc, the m68k plan 473 groups, 6 marker lines plan 882 (SPARC)); precheck_882 checks the
  stage against m3p880-stage; its gates also reproduce the plan 880 SPARC stage manifest.
  Plan 884 (D218) stages the SPARC overlay src/bsd/kern/kern_proc.c (SPARC_C, first plan 884; plan 883 c02: no constant
  template, alloc_posix_proc memset then p_pid under #if sparc, the m68k plan 471 places, 5 marker lines plan 884 (SPARC));
  precheck_884 checks the stage against m3p882-stage; its gates also reproduce the plan 882 SPARC stage manifest.
  Plan 886 (D219) stages the SPARC overlay src/vm/vm_kern.c (SPARC_C, first plan 886; plan 885 d01: the m68k plan 460 groups
  with only their marker lines changed, made from the pinned m68k overlay text, and the kmem_mb_alloc mb_map-only group;
  marker plan 886 (SPARC)); precheck_886 checks the stage against m3p884-stage; its gates also reproduce the plan 884 SPARC
  stage manifest.
  Plan 888 (D220) stages the SPARC overlay src/bsd/kern/kern_exec.c (SPARC_C, first plan 888; plan 887 e01: the SDK header
  architecture/sparc/asm_linkage.h imported under #if sparc, the execve unixproc group with SA()/WINDOWSIZE and the dyld word,
  PC and nPC, written from the original bytes (D024); 8 marker lines plan 888 (SPARC)); precheck_888 checks the stage against
  m3p886-stage; its gates also reproduce the plan 886 SPARC stage manifest.
  Plan 893 (D221) stages the SPARC overlay src/vm/vnode_pager.c (SPARC_C, first plan 893), which shadows the 183.34 common
  overlay file (plan 892 s01: line 1123 of the common file, the swapfs_enabled test, under #else of an #if sparc arm; 3 marker
  lines plan 893 (SPARC)); precheck_893 checks the stage against m3p888-stage; its gates also reproduce the plan 888 SPARC stage
  manifest.
  Plan 896 (D222) stages the SPARC overlay src/bsd/kern/kern_fork.c (SPARC_C, first plan 896; plan 895 g01: newproc calls
  alloc_posix_proc() into pp before it reads u.u_procp, and cloneproc increments mpid and branches to retry when
  insert_posix_proc fails, both under #if sparc, written from the original bytes (D024); 6 marker lines plan 896 (SPARC));
  precheck_896 checks the stage against m3p893-stage; its gates also reproduce the plan 893 SPARC stage manifest.
  Plan 899 (D223) stages the SPARC overlay src/bsd/ufs/ufs_lockf.c (SPARC_C, first plan 899; plan 898 n01: the body of
  lf_get_svnode under #if sparc, comparing vp first, linking the moved shadow vnode in place and taking the new one in its own
  variable nsvp, written from the original bytes (D024); 3 marker lines plan 899 (SPARC)); precheck_899 checks the stage
  against m3p896-stage; its gates also reproduce the plan 896 SPARC stage manifest.
  Plan 901 (D224) stages the SPARC overlay src/bsd/kern/vfs.c (SPARC_C, first plan 901; plan 900 v01: in smount the VROOT test of
  NeXTMach mk-108.1/bsd/vfs.c:144-148 and then a separate access-check condition, under #if sparc; 3 marker lines plan 901
  (SPARC)); precheck_901 checks the stage against m3p899-stage; its gates also reproduce the plan 899 SPARC stage manifest.
  Plan 904 (D225) stages the SPARC overlay src/kern/mach_loader.c (SPARC_C, first plan 904; plan 903 d02: in get_macho_vnode
  error = LOAD_SUCCESS before lookupname and each branch ends with its own *vpp = vp; return(error), under #if sparc, project-
  authored text (D024, D027); 5 marker lines plan 904 (SPARC)); precheck_904 checks the stage against m3p901-stage; its gates
  also reproduce the plan 901 SPARC stage manifest.
  Plan 906 (D226) stages the SPARC overlay src/ipc/ipc_kmsg.c (SPARC_C, first plan 906; plan 905 e01: in ipc_kmsg_copyin the
  Mach4 use_page_lists / steal_pages declaration and computations without the plan 269 #if !MACH_OLD_VM_COPY, under #if sparc
  (the 07 lines under #else); 6 marker lines plan 906 (SPARC)); precheck_906 checks the stage against m3p904-stage; its gates
  also reproduce the plan 904 SPARC stage manifest.
  Plan 908 (D227) stages the SPARC overlay src/bsd/kern/kern_exit.c (SPARC_C, first plan 908), which shadows the 183.34 common
  overlay file (plan 907 f01 in the D227 two-line form: in waitpgrp line 616 int f, status; under #else of an #if sparc arm
  register int f; / int status;; 3 marker lines plan 908 (SPARC)); precheck_908 checks the stage against m3p906-stage; its
  gates also reproduce the plan 906 SPARC stage manifest.
  Plan 910 (D228) stages the SPARC overlay src/driverkit/disk_label.c (SPARC_C, first plan 910; plan 909 b01: the four byte
  helpers as byte copies, nearly the same as Darwin 0.1 driverkit-1/libDriver/ppc/disk_label.c (D030), under #if sparc, and a
  comment-only #if sparc head arm with that D030 note; 5 marker lines plan 910 (SPARC)); precheck_910 checks the stage against
  m3p908-stage; its gates also reproduce the plan 908 SPARC stage manifest.
  Plan 912 (D229) stages the SPARC overlay src/bsd/net/if_vtrip.c (SPARC_C, first plan 912; plan 911 t01: vtrip_control and
  vtrip_getbuf defined before vtrip_input, in vtrip_attach unit != vp->vunit and the vmtu choice as if/else, all under #if
  sparc (the 07 lines under #else); 11 marker lines plan 912 (SPARC)); precheck_912 checks the stage against m3p910-stage; its
  gates also reproduce the plan 910 SPARC stage manifest.
  Plan 915 (D230) stages the SPARC overlay src/bsd/kern/tty.c (SPARC_C, first plan 915), which shadows the 183.34 common
  overlay file (plan 914 e01: CCEQ on unsigned bytes, ttyinput/ttyblkin as CCEQ(tp->t_startc, tp->t_stopc), the ttcooked
  notspecial lines in place with no label, the ttread remaining time in its own variable, the NeXTMach ttwrite while line, all
  under #if sparc (the common lines under #else); 21 marker lines plan 915 (SPARC)); precheck_915 checks the stage against
  m3p912-stage; its gates also reproduce the plan 912 SPARC stage manifest.
  Plan 921 (D232) stages the SPARC overlay src/kern/kalloc.c (SPARC_C, first plan 921; plan 920 a01: an #if sparc arm with
  #import <sys/types.h> (NeXTMach mk-108.1 kern/kalloc.c:31) before the first #include, as the SDK mach/sparc/vm_param.h does not
  declare caddr_t; 2 marker lines plan 921 (SPARC)); precheck_921 checks the stage against m3p915-stage; its gates also reproduce
  the plan 915 SPARC stage manifest.
  Plan 923 (D233) stages the SPARC overlay src/kern/ns_timer.c (SPARC_C, first plan 923; plan 922 a01: #if sparc arms for ns_div
  in the Darwin 0.1 machdep/ppc/longlong.h llp_div_l copy form, ns_div_val as ll_div_l and the ns_sleep priority
  CALLOUT_PRI_SOFTINT1 (Darwin 0.1 kern/ns_timer.c:110), the 07 lines under #else, and a notice block after line 7 with the APSL
  and NeXT notices of the two Darwin files; 18 markers plan 923 on 17 lines); precheck_923 checks the stage against
  m3p921-stage; its gates also reproduce the plan 921 SPARC stage manifest.
  Plan 925 (D234) stages the SPARC overlay header src/bsd/sparc/reboot.h (OVLFROM, first plan 925; plan 924 k01: the SDK copy
  lines 1-21, a KERNEL_PRIVATE block with RB_COMMAND 0x00100000 (the plan 132 form of bsd/i386/reboot.h; value from the SPARC
  original 0xf0013a78) and the SDK lines 22-23; one marker plan 925 (SPARC)); it replaces the SDK copy of the base stage;
  precheck_925 checks the stage against m3p923-stage; its gates also reproduce the plan 923 SPARC stage manifest.
  Plan 928 (D235) stages the SPARC overlay src/vm/vm_unix.c (SPARC_C, first plan 928; plan 927 p01: an #if sparc arm after
  line 318 (the last declaration of procdup) calling flush_user_windows_to_stack(), as the SPARC original _procdup does first
  (0xf008a084); authored from the bytes (D024); 2 marker lines plan 928 (SPARC)); precheck_928 checks the stage against
  m3p925-stage; its gates also reproduce the plan 925 SPARC stage manifest.
  Plan 930 (D236) stages the SPARC overlay src/bsd/kern/mach_process.c (SPARC_C, first plan 930; plan 929 q01: the PC write
  (07 lines 169-170) and the PSL_T write (188-189) on the #else side of empty #if sparc arms, as the SPARC original _ptrace
  never loads uap->addr and has no PT_STEP test (0xf0013acc-0xf0013d2c); authored from the bytes (D024); 6 marker lines plan 930
  (SPARC)); precheck_930 checks the stage against m3p928-stage; its gates also reproduce the plan 928 SPARC stage manifest.
  Plan 935 (D239, D240, D242) stages the five SPARC overlays src/machdep/i386/libc/{index,strchr,strrchr,memchr,strncat}.c (SPARC_C,
  first plan 935; plan 933 v2: index, strchr and strrchr keep the int parameter and narrow it into a local char c (the SPARC
  original's sll/sra 24), memchr's x86 asm body replaced by a C body authored from the original bytes; plan 934 s01: strncat with
  the static char sccsid[] of the original __data string at 0xf010a7a0; authored from the bytes (D024); one marker line plan 935
  (SPARC) each); precheck_935 checks the stage against m3p930-stage; its gates also reproduce the plan 930 SPARC stage manifest.
  Plan 939 (D247, D249, D250, D251) stages the new SPARC-only file src/machdep/i386/libc/dihelp.c (SPARC_C, first plan 939; no 07
  main file, so it is added, not replaced): the fourteen 64-bit helpers and their 256-byte table as one project-authored C file
  written from the original bytes (plan 938 p06, byte for byte; no marker line, as a marker would move its line numbers);
  precheck_939 checks the stage against m3p935-stage; its gates also reproduce the plan 935 SPARC stage manifest.
  Plan 941 (D252, D253, D254) stages the new SPARC-only assembly file src/machdep/i386/libc/sparclib.s (SPARC_C, first plan 941; the
  only registered .s; no 07 main file, so it is added): the front-range tail [0xf0005f48, 0xf000885c) and its 16-byte __data item as
  assembly generated from the original bytes (plan 940 p01, byte for byte); an unregistered .s is refused like an unregistered .c;
  precheck_941 checks the stage against m3p939-stage; its gates also reproduce the plan 939 SPARC stage manifest.
  Plan 943 (D255, D256) stages the new SPARC-only assembly file src/machdep/sparc/locore.s (SPARC_C, first plan 943; the second
  registered .s, which overlay_kind also returns as 'sparc_c'; no 07 main file, so it is added): the kernel front [0xf0002000,
  0xf0005248) (trap table, start, trap and window handling) as assembly generated from the original bytes (plan 942 p02, byte for
  byte); precheck_943 checks the stage against m3p941-stage; its gates also reproduce the plan 941 SPARC stage manifest.
  Plan 946 (D258, D259) stages the new SPARC-only assembly file src/machdep/sparc/midasm.s (SPARC_C, first plan 946; the third
  registered .s; no 07 main file, so it is added): the middle-range assembly block [0xf0094940, 0xf00976e4) (context save and load,
  bcopy and bzero, FPU, spl, setjmp and longjmp, MMU and physical access, window overflow and underflow) as assembly generated from
  the original bytes (plan 945 p01, byte for byte; the file name is the project's choice); precheck_946 checks the stage against
  m3p943-stage; its gates also reproduce the plan 943 SPARC stage manifest.
  Plan 948 (D261, D262) stages the same-path SPARC overlay src/machdep/i386/checksum_16.c (SPARC_C, first plan 948; it replaces the x86
  07 main file in the SPARC stage): the m68k 07 file (NeXTMach mk-108.1 next/checksum_16.c) byte for byte; ufs_machdep keeps the 07 main
  file (no overlay); precheck_948 checks the stage against m3p946-stage; its gates also reproduce the plan 946 SPARC stage manifest.
  Plan 950 (D263, D264) stages four same-path SPARC overlays src/machdep/i386/{kern_machdep,vm_machdep,mem,cons}.c (SPARC_C, first plan 950;
  they replace the x86 07 main files in the SPARC stage): the plan 949 candidates byte for byte (kern_machdep and vm_machdep written from the
  original bytes, mem and cons the 07 x86 text adjusted to the original bytes); precheck_950 checks the stage against m3p948-stage; its
  gates also reproduce the plan 948 SPARC stage manifest.
  Plan 953 (D265, D266, D267) stages the same-path SPARC overlay src/machdep/i386/in_cksum.c (SPARC_C, first plan 953; it replaces the x86
  07 main file in the SPARC stage): text written from the original bytes (the plan 951 variant v10, probed at its real path in plan 952,
  with two comment lines changed); precheck_953 checks the stage against m3p950-stage; its gates also reproduce the plan 950 SPARC stage manifest.
  Plan 957 (D270, D271) stages four new SPARC overlay files src/machdep/sparc/{next_table,next_exception,APM,miniMonMachdep}.c (SPARC_C, first
  plan 957; added paths): the plan 956 p01 texts byte for byte (07 x86 and m68k text adjusted to the original bytes); precheck_957 checks the
  stage against m3p953-stage; its gates also reproduce the plan 953 SPARC stage manifest.
  Plan 959 (D272, D273) stages the new SPARC overlay file src/machdep/sparc/unix_startup.c (SPARC_C, first plan 959; an added path): the
  plan 958 p01 text byte for byte (startup_early written from the original bytes, startup the 07 x86 body adjusted to them); precheck_959
  checks the stage against m3p957-stage; its gates also reproduce the plan 957 SPARC stage manifest.
  Plan 961 (D274, D275) stages two new SPARC overlay assembly files src/bsd/dev/sparc/EventShmemLock.s and src/machdep/sparc/zsasm.s (SPARC_C,
  first plan 961; added paths): the plan 960 p01 texts byte for byte (generated from the original bytes); precheck_961 checks the stage
  against m3p959-stage; its gates also reproduce the plan 959 SPARC stage manifest.
  Plan 964 (D277, D278, D279) stages two new SPARC overlay files src/machdep/sparc/kern_softint.c and src/machdep/sparc/machdep.c (SPARC_C,
  first plan 964; added paths): the plan 963 p02 texts (machdep.c with the trailing blanks of four notice lines restored, D279);
  precheck_964 checks the stage against m3p961-stage; its gates also reproduce the plan 961 SPARC stage manifest.
  Plan 966 (D282, D283) stages one new SPARC overlay file src/machdep/sparc/intr_iom.c (SPARC_C, first plan 966; added path): the plan 965
  p09 text byte for byte (written from the original bytes); precheck_966 checks the stage against m3p964-stage; its gates also reproduce
  the plan 964 SPARC stage manifest.
  Plan 968 (D286) stages one new SPARC overlay file src/bsd/dev/sparc/espdma.c (SPARC_C, first plan 968; added path): the plan 967 p01 text
  byte for byte (written from the original bytes); precheck_968 checks the stage against m3p966-stage; its gates also reproduce the plan
  966 SPARC stage manifest.
  Plan 972 (D290) stages one new SPARC overlay file src/bsd/dev/sparc/zs_common.c (SPARC_C, first plan 972; added path): the plan 971 text
  with only its header-comment lines 6-9 reworded (written from the original bytes); precheck_972 checks the stage against m3p968-stage;
  its gates also reproduce the plan 968 SPARC stage manifest.
  Plan 974 (D294) stages one new SPARC overlay file src/bsd/dev/sparc/zs_async.c (SPARC_C, first plan 974; added path): the plan 973 p05
  text with only its header-comment lines 8-11 reworded (written from the original bytes); precheck_974 checks the stage against
  m3p972-stage; its gates also reproduce the plan 972 SPARC stage manifest.
  Plan 977 (D298) stages two new SPARC overlay files src/bsd/dev/sparc/scsi_control.c and scsi_transport.c (SPARC_C, first plan 977; added
  paths): the plan 976 p01 texts byte for byte (written from the original bytes); precheck_977 checks the stage against m3p974-stage; its
  gates also reproduce the plan 974 SPARC stage manifest.
  Plan 979 (D302, D303) stages the new SPARC overlay file src/bsd/dev/sparc/scsi_config.c (SPARC_C, first plan 979; added path): the plan
  978 p04 S1 text byte for byte (written from the original bytes); precheck_979 checks the stage against m3p977-stage; its gates also
  reproduce the plan 977 SPARC stage manifest.
  Plan 981 (D304, D305) stages the new SPARC overlay file src/bsd/dev/sparc/scsi_resource.c (SPARC_C, first plan 981; added path): the
  plan 980 p03 R1 text byte for byte (written from the original bytes); precheck_981 checks the stage against m3p979-stage; its gates also
  reproduce the plan 979 SPARC stage manifest.
  Plan 987 (D321, D322) stages the four new SPARC overlay files src/bsd/dev/sparc/fbutil.c, cg14.c, sx.c and s24.c (SPARC_C, first plan 987;
  added paths): the plan 986 p02 F4 texts byte for byte (written from the original bytes); precheck_987 checks the stage against
  m3p981-stage; its gates also reproduce the plan 981 SPARC stage manifest.
  Plan 989 (D323, D324) stages the new SPARC overlay file src/machdep/sparc/unix_signal.c (SPARC_C, first plan 989; added path): the plan
  988 p05 text byte for byte (written from the original bytes); precheck_989 checks the stage against m3p987-stage; its gates also reproduce
  the plan 987 SPARC stage manifest.
  Plan 992 (D326, D327) stages the two new SPARC overlay files src/bsd/dev/sparc/lebuffer.c and ledma.c (SPARC_C, first plan 992; added
  paths): the plan 991 p01 L2 texts byte for byte (written from the original bytes); precheck_992 checks the stage against m3p989-stage; its
  gates also reproduce the plan 989 SPARC stage manifest.
  Plan 994 (D329, D330) stages the new SPARC overlay file src/machdep/sparc/kdp_machdep.c (SPARC_C, first plan 994; added path): the plan
  993 p02 text byte for byte (Darwin 0.1 ppc notices and functions where the original bytes agree, the rest written from the bytes);
  precheck_994 checks the stage against m3p992-stage; its gates also reproduce the plan 992 SPARC stage manifest.
  Plan 996 (D332, D333) stages the new SPARC overlay files src/bsd/dev/sparc/consconf.c and dma.c (SPARC_C, first plan 996; added paths):
  the plan 995 p03 C2 texts byte for byte (written from the original bytes); precheck_996 checks the stage against m3p994-stage; its gates
  also reproduce the plan 994 SPARC stage manifest.
  Plan 1000 (D337, D338) stages the new SPARC overlay files src/bsd/dev/sparc/peekpoke.c, memlist.c, devpath.c and obio.c (SPARC_C, first
  plan 1000; added paths): the plan 999 p03 F4 texts byte for byte (written from the original bytes); precheck_1000 checks the stage against
  m3p996-stage; its gates also reproduce the plan 996 SPARC stage manifest.
  Plan 1003 (D340, D341) stages the new SPARC overlay files src/machdep/sparc/machine_clock.c and fault_copy.c (SPARC_C, first plan 1003;
  added paths): the plan 1003 n01 texts byte for byte (the plan 1002 p07 K2 texts with corrected comments; fault_copy.c carries the Darwin
  0.1 ppc notices); precheck_1003 checks the stage against m3p1000-stage; its gates also reproduce the plan 1000 SPARC stage manifest.
  Plan 1005 (D342, D343) stages the new SPARC overlay files src/machdep/sparc/fillsysinfo.c and fpu.c (SPARC_C, first plan 1005; added
  paths): the plan 1005 n01 texts byte for byte (the plan 1004 p04 FM_P unit texts with corrected comments; written from the original
  bytes); precheck_1005 checks the stage against m3p1003-stage; its gates also reproduce the plan 1003 SPARC stage manifest.
  Plan 1009 (D345, D346, D347) stages the new SPARC overlay file src/machdep/sparc/pcb.c (SPARC_C, first plan 1009; added path): the plan
  1009 n01 text byte for byte (the plan 1007 p06 unit text with corrected comments; written from the original bytes); precheck_1009 checks
  the stage against m3p1005-stage; its gates also reproduce the plan 1005 SPARC stage manifest.
  Plan 1018 (D349, D355, D356) stages the new SPARC overlay file src/machdep/sparc/trap.c (SPARC_C, first plan 1018; added path): the plan
  1018 n01 text byte for byte (the plan 1011 p06 unit text, form T1, with the Darwin, NeXT and NeXTMach notices); precheck_1018 checks the
  stage against m3p1009-stage; its gates also reproduce the plan 1009 SPARC stage manifest.
  Plan 1020 (D358) stages the eleven SPARC overlay files with the notices of their reference files (comments only) and src/machdep/i386/libc/
  dihelp.s (generated from the original bytes) in place of dihelp.c; precheck_1020 checks the stage against m3p1018-stage.  The stages and gates
  of earlier plans need the earlier texts: from plan 1020 on the gates run inside the restored tree of pre1020_tree.py.

stage    08_build/runs/tools/m3p809-stage (manifest-checked) + 07_kernel/v183.34/common + 07_kernel/v183.34/sparc, in this
         order (a later file replaces an earlier one; D068: sparc, then common, then the 07 main tree).  Overlay paths are
         stage paths (generated/..., src/...); no .c file.  Checks against the plan 810 test stage m3p810-stage-1: the
         same path set, the differing files are exactly the overlay files, and the overlay headers are token-equal to the
         test headers (comments and include-guard lines removed; xpr.h: the Darwin block equals Darwin 0.1
         machdep/i386/xpr.h:45-98); every dispatcher includes the same machdep/sparc file as the test branch.
         Plan 815: the stage equals m3p814-stage except src/kern/thread_call_private.h, whose marked line reverted gives
         the 07 main file byte for byte and whose tokens equal the plan 814 test file; generated/simple_clock.h equals the
         test file byte for byte.
cmd      cc: the m3p810-cc run.cmd with the output prefix W810__ -> S811__ only; d1: the six failed plan 810 commands.
diag     an unpublished run (every consumed log hash-checked against output.manifest): first errors per object.
gates    local regression gates: stage_m68k.py --plan 786 x86gate (s6ln-g*), stage_m68k.py --plan 786 stage (manifest equal
         to m4p786-base-stage), l2_rebuild.py prepare G1 (manifest and command file equal to m3p809-g1x).
compare  per object against the m3p810-cc object: canon (m3_m68k_diag) and obj_sig without the STABS count
         (l2_prefix_diff) equal; L1 verdict, function verdict counts, symbol lists and evidence-site values equal to the
         plan 810 record; -M dependencies inside the new manifest; the plan 809 objects read no changed file.
  Plan 1023 (D361) stages the five new SPARC overlay files of fragment A (SPARC_C, first plan 1023; added paths): src/machdep/sparc/ipltospl.c,
  mb_machdep.c, module.c, swift.c and vik.c, the plan 1023 n01 texts; precheck_1023 checks the stage against m3p1020-stage.  Its gates
  reproduce the plan 1020 SPARC stage in the real tree, before they enter the restored tree, because that tree has the texts before plan 1020.
  Plan 1026 (D364) stages three more new SPARC overlay files (SPARC_C, first plan 1026; added paths): src/machdep/sparc/clock.c, async_fault.c
  and p4m35_memerr.c, the plan 1026 n01 texts; precheck_1026 checks the stage against m3p1023-stage.  Its gates reproduce the plan 1023 SPARC
  stage in the real tree too.
  Plan 1028 (D366) stages three more new SPARC overlay files (SPARC_C, first plan 1028; added paths): src/machdep/sparc/sparc_init.c, srmmu_init.c
  and rmap.c, the plan 1028 n01 texts; precheck_1028 checks the stage against m3p1026-stage.  Its gates reproduce the plan 1026 SPARC stage in the
  real tree too.
  Plan 1030 (D368) stages two more new SPARC overlay files (SPARC_C, first plan 1030; added paths): src/machdep/sparc/pmap_srmmu.c and
  simple_lock.c, the plan 1030 n01 texts, and the changed overlay header src/machdep/sparc/pmap.h; precheck_1030 checks the stage against
  m3p1028-stage.  The stages of earlier plans need the earlier pmap.h: the gates of plan 1030 run in the tree that pre1030_tree.py makes.
  Plan 1032 (D370) stages one more new SPARC overlay file (SPARC_C, first plan 1032; added path): src/machdep/sparc/pmap.c, the plan 1032 n01
  text, and the changed pmap_srmmu.c (four functions take a structure by value); precheck_1032 checks the stage against m3p1030-stage.  The
  plan 1030 stage needs the earlier pmap_srmmu.c: the gates of plan 1032 make it in the tree of pre1032_tree.py, and inside that tree the tree of pre1030_tree.py.
  Plan 1035 (D373) stages two more new SPARC overlay files (SPARC_C, first plan 1035; added paths): src/machdep/sparc/prom.c and atou.c, the
  plan 1035 n01 texts; precheck_1035 checks the stage against m3p1032-stage.  pre1032_tree.py checks the documents of plan 1032: the gates of
  plan 1035 run in the tree of pre1035_tree.py, which takes the plan 1035 rows out, and make the plan 1032 stage there.
  Plan 1037 (D375) stages one more new SPARC overlay file (SPARC_C, first plan 1037; added path): src/machdep/sparc/autoconf.c, the plan 1037
  n01 text; precheck_1037 checks the stage against m3p1035-stage.  pre1035_tree.py checks the documents of plan 1035: the gates of plan 1037
  run in the tree of pre1037_tree.py, which takes the plan 1037 rows out, and make the plan 1035 stage there.
  Plan 1041 (D379) stages two more new SPARC overlay files (SPARC_C, first plan 1041; added paths): src/machdep/sparc/map_alloc.c and
  src/machdep/sparc/fpu_sim.c, the plan 1041 n01 texts; precheck_1041 checks the stage against m3p1037-stage.  pre1037_tree.py checks the
  documents of plan 1037: the gates of plan 1041 run in the tree of pre1041_tree.py, which takes the plan 1041 rows out, and make the plan
  1037 stage there.
  Plan 1044 (D382) stages three more new SPARC overlay files (SPARC_C, first plan 1044; added paths): src/bsd/dev/sparc/BasicConsole.c,
  src/bsd/dev/sparc/FBConsole.c and src/machdep/sparc/ev.c, the plan 1044 n01 texts; precheck_1044 checks the stage against m3p1041-stage.
  pre1041_tree.py checks the documents of plan 1041: the gates of plan 1044 run in the tree of pre1044_tree.py, which takes the plan 1044
  rows out, and make the plan 1041 stage there.
  Plan 1049 (D387) stages four SPARC overlay files (SPARC_C, first plan 1049), the plan 1048 p01 texts byte for byte: src/conf/vers.c,
  src/bsd/kern/init_sysent.c and src/bsd/vfs/vfs_conf.c shadow the 07 main files (replaced paths; the last two are the 07 main files with
  marked lines plan 1048 (SPARC)), src/bsd/dev/sparc/conf.c is new (added path); precheck_1049 checks the stage against m3p1044-stage.
  pre1044_tree.py checks the documents of plan 1044: the gates of plan 1049 run in the tree of pre1049_tree.py, which takes the plan 1049
  files and rows out, and make the plan 1044 stage there.
  Plan 1052 (D390) adds three 07 main-tree files to the SPARC stage unchanged (MAIN_07, first plan 1052; added paths, 07_kernel/<path>
  byte for byte, never under an overlay root): src/driverkit/libDriver/Kernel/NXSpinLock.m, NXConditionLock.m and NXLock.m (plan 1051 probe);
  precheck_1052 checks the stage against m3p1049-stage.  07 is unchanged since plan 1049, so the gate sparc1049 makes the plan 1049 stage
  in this tree, before the gates that run in restored trees.
  Plan 1055 (D393) adds ten 07 files unchanged (ADD_07: stage path -> 07 file, first plan 1055): five libDriver files (generalFuncsPrivate.m,
  IOBufDevice.m, IONetwork.m, IONetbufQueue.m, devswAndVfssw.m; plan 1054 probe) and the five driverkit headers they need (nextdev, nextdev_private).
  precheck_1055 checks the stage against m3p1052-stage.  The plan changed IONetwork.m and two documents of 07: the gates of the earlier plans
  run in the tree of pre1055_tree.py, first sparc1052 (the plan 1052 stage made there).
  Plan 1057 (D395) adds sixteen 07 files unchanged (ADD_1057, a table of its own: the tools and tests of plan 1055 pin ADD_07): IOTokenRing.m and
  SCSIDiskThread.m (plan 1056 probe), 13 headers and the SDK text of kernserv/queue.h at public_sdk/kernserv/queue.h, which only the SCSIDiskThread
  lines search (src/kernserv/queue.h stays the kernel text).  precheck_1057 checks the stage against m3p1055-stage; 07 is unchanged since plan 1055,
  so the gate sparc1055 makes the plan 1055 stage in this tree.
  Plan 1062 (D396) adds the 123 files of the probes of plans 1058-1062 (44 sources and their headers), read from the table file
  stage_sparc_add/1062.json (stage path -> 07 file, SHA-256).  precheck_1062 checks the stage against m3p1057-stage.  The plan changed four libDriver
  files and two documents of 07 and added four local headers: the gates of the earlier plans run in the tree of pre1062_tree.py, first sparc1057.
  Plan 1069 (D398) adds the three sources of src/driverkit/libDriver/sparc and two headers already in 07 (stage_sparc_add/1069.json).  precheck_1069
  checks the stage against m3p1062-stage; the gates of the earlier plans run in the tree of pre1069_tree.py, first sparc1062.
  Plan 1071 (D400) adds sparcfb.c and the SPARC MIG output driverServerServer.c (SPARC overlay, SPARC_C) and stages the local header
  driverkit/sparc/driverTypesPrivate.h with its two counts (stage_sparc_add/1071.json, over its plan 1062 entry).  precheck_1071 checks the stage
  against m3p1069-stage; the gates of the earlier plans run in the tree of pre1071_tree.py, first sparc1069.
  Plan 1073 (D402) adds the 23 modules with an absolute name: 36 files of stage_sparc_add/1073.json, 12 .m files (SPARC_C) and three headers
  (OVLFROM) of the SPARC overlay, and changes the overlay header src/machdep/sparc/pmap.h.  An overlay .m that is not registered is refused.
  precheck_1073 checks the stage against m3p1071-stage; the gates of the earlier plans run in the tree of pre1073_tree.py, first sparc1071.
  Plan 1077 (D407) adds seven files (the data files, memcpy.c and the message dispatch: four of stage_sparc_add/1077.json, three of the SPARC overlay)
  and changes memcpy.c (now the SPARC overlay file) and KernDeviceDescription.m (its plan 1074 notice; over its plan 1073 entry).  precheck_1077 checks the
  stage against m3p1073-stage; the gates of the earlier plans run in the tree of pre1077_tree.py and then pre1074_tree.py, first sparc1073.
  Plan 1086 (D413) adds ioconf.c and keytables.c (SPARC overlay) and changes locore.s, midasm.s and sparcfb.c (their data added; stage_sparc_add/1086.json over
  its plan 1071 entry).  PCinit.c stays that of the frozen base stage (x86, not compiled here; plan 1081 changed the 07 file only).  precheck_1086 checks the stage against m3p1077-stage; the gates of the
  earlier plans run in the tree of pre1086_tree.py and then pre1081_tree.py, first sparc1077.
  Plan 1090 (D413) changes kern_prot.c and ip_output.c (now the SPARC overlay files; both were held).  precheck_1090 checks the stage against m3p1086-stage;
  the gates of the earlier plans run in the tree of pre1090_tree.py, first sparc1086.
  Plan 1093 (D414) adds esp.c and scsi_subr.c (SPARC overlay, new files).  precheck_1093 checks the stage against m3p1090-stage; the gates of the earlier
  plans run in the tree of pre1093_tree.py, first sparc1090.
  Plan 1097 (D418) changes 13 overlay files (declarations, _DVMA) and stages the SPARC overlay header src/bsd/sys/vmmeter.h over the SDK copy (OVLFROM).
  precheck_1097 checks the stage against m3p1093-stage; the gates of the earlier plans run in the tree of pre1097_tree.py, first sparc1093.
  Plan 1106 (D419) puts notices into three overlay files (comments only); precheck_1106 checks the stage against m3p1097-stage; the gates of the earlier
  plans run in the tree of pre1106_tree.py, first sparc1097.  The other files of plan 1106 come from the frozen base: run stage_current.py refresh after it.
  Plan 1109 (D419) puts notices into six overlay files (comments only); precheck_1109 checks the stage against m3p1106-base-stage; the gates of the
  earlier plans run in the tree of pre1109_tree.py, first sparc1106.  Run stage_current.py refresh after it, as for plan 1106.
  Plan 1111 (D419) does the same for eight overlay files (six SPARC, two common); precheck_1111 checks against m3p1109-base-stage, gate sparc1109.
  Plan 1113 (D419) changes 07 main files only; precheck_1113 checks that the stage equals m3p1111-base-stage, gate sparc1111.
  Plan 1118 (D419) changes 07 main files and one SPARC overlay file (a statement); precheck_1118 checks against m3p1113-base-stage, gate sparc1113.
  Plan 1120 (D419, D421) changes one m68k 07 main file (a statement); precheck_1120 checks that the stage equals m3p1118-base-stage, gate sparc1118.
  Plan 1123 (D424) removes the ip_output.c overlay (one text in the 07 main file) and changes BasicConsole.c (notices); precheck_1123 checks against m3p1120-base-stage, gate sparc1120.
  Plan 1126 (D425) puts the Darwin 0.1 notices into 46 main files (38 of them in the stage from today's 07); precheck_1126 checks against m3p1123-base-stage, gate sparc1123.
  Plan 1127 (D426) puts the Darwin 0.1 notices into four SPARC overlay files; precheck_1127 checks against m3p1126-base-stage, gate sparc1126.
  Plan 1128 (D427) changes the m68k FPSP only; precheck_1128 wants the entries of m3p1127-base-stage, gate sparc1127.
  Plan 1131 (D430) puts the Darwin 0.1 notices into 81 files of nextdev_private; precheck_1131 checks against m3p1128-base-stage, gate sparc1128.
  Plan 1132 (D431) puts the Darwin 0.1 notices into SUNMouse.h; precheck_1132 checks against m3p1131-base-stage, gate sparc1131.
"""
import sys, os, re, json, shutil, subprocess, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_sparc as L
import m0_sparc_opt as P
import m3_sparc_wide as W
import m3_sparc_machdep as M
import m3_m68k_diag as D
import l2_prefix_diff as PD
import common_18334 as C18                       # plan 822 (D186)

BASE = W.STAGE                                     # 08_build/runs/tools/m3p809-stage
OVL = ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc']
TEST_STAGE = '08_build/runs/tools/m3p810-stage-1'
REF_RUN, REF_DIAG = 'm3p810-cc', 'm3p810-d1'
REF_DIAG_JSON = '08_build/artifacts/m3p810/diag-d1.json'
REF_REC = '09_validation/reconstruction/m3-sparc-machdep-20261113.json'
DARWIN_XPR = '01_resources/upstream/darwin01/kernel/machdep/i386/xpr.h'
OLD, NEW = 'W810__', 'S811__'
PLAN = 811
OVLFROM = {'generated/simple_clock.h': 815, 'src/kern/thread_call_private.h': 815,   # plan 815: overlay files and their first plan
           'src/bsd/sparc/reboot.h': 925,                # plan 925 (D234): the SPARC header with RB_COMMAND (replaces the SDK copy)
           'src/driverkit/sparc/SPARCKernBus.h': 1073,
           'src/driverkit/sparc/SPARCKernDeviceDescription.h': 1073,
           'src/machdep/sparc/kernBootStruct.h': 1073,    # plan 1073 (D402)
           'src/bsd/sys/vmmeter.h': 1097}                 # plan 1097 (D418): the flush counters (replaces the SDK copy)
TEST_STAGE_815 = '08_build/runs/tools/m3p814-stage'
TCP = 'src/kern/thread_call_private.h'
TCP_OLD = '    tvalspec_t\t\tdeadline;'
TCP_NEW = '    unsigned long long\tdeadline;\t/* plan 815 (SPARC): 64-bit, 8-byte aligned (plan 814) */'
STAGE_815 = '08_build/runs/tools/m3p815-stage'          # plan 822: the stage the plan 822 stage is checked against
STAGE_822 = '08_build/runs/tools/m3p822-stage'          # plan 824: the stage the plan 824 stage is checked against
STAGE_824 = '08_build/runs/tools/m3p824-stage'          # plan 828: the stage the plan 828 stage is checked against
SPARC_C = {'src/bsd/net/netbuf.c': 828,                 # plan 828 (D190): SPARC overlay .c files and their first plan
           'src/vm/vm_mem_region.c': 834,               # plan 834 (D194)
           'src/bsd/kern/kern_uname.c': 839,            # plan 839 (D197)
           'src/bsd/ufs/ufs_dsort.c': 841,              # plan 841 (D198)
           'src/kern/miniMon.c': 846,                   # plan 846 (D200)
           'src/bsd/rpc/xdr_mem.c': 850,                # plan 850 (D202)
           'src/bsd/nfs/nfs_vnodeops.c': 853,           # plan 853 (D203)
           'src/bsd/vfs/vfs_bio.c': 855,                # plan 855 (D204)
           'src/bsd/ufs/ufs_vnodeops.c': 857,           # plan 857 (D205)
           'src/bsd/ufs/ufs_dir.c': 859,                # plan 859 (D206)
           'src/bsd/ufs/ufs_inode.c': 861,              # plan 861 (D207)
           'src/bsd/ufs/ufs_alloc.c': 863,              # plan 863 (D208)
           'src/bsd/ufs/ufs_vfsops.c': 865,             # plan 865 (D209)
           'src/bsd/netinet/tcp_input.c': 867,          # plan 867 (D210)
           'src/bsd/kern/init_main.c': 870,             # plan 870 (D212)
           'src/bsd/kern/kern_clock.c': 872,            # plan 872 (D213); shadows the common overlay file
           'src/bsd/kern/vfs_dnlc.c': 874,              # plan 874 (D214)
           'src/vm/vm_resident.c': 876,                 # plan 876 (D215)
           'src/bsd/rpc/xdr_mbuf.c': 880,               # plan 880 (D216)
           'src/kern/mach_clock.c': 882,                # plan 882 (D217)
           'src/bsd/kern/kern_proc.c': 884,             # plan 884 (D218)
           'src/vm/vm_kern.c': 886,                     # plan 886 (D219)
           'src/bsd/kern/kern_exec.c': 888,             # plan 888 (D220)
           'src/vm/vnode_pager.c': 893,                 # plan 893 (D221); shadows the common overlay file
           'src/bsd/kern/kern_fork.c': 896,             # plan 896 (D222)
           'src/bsd/ufs/ufs_lockf.c': 899,              # plan 899 (D223)
           'src/bsd/kern/vfs.c': 901,                   # plan 901 (D224)
           'src/kern/mach_loader.c': 904,               # plan 904 (D225)
           'src/ipc/ipc_kmsg.c': 906,                   # plan 906 (D226)
           'src/bsd/kern/kern_exit.c': 908,             # plan 908 (D227); shadows the common overlay file
           'src/driverkit/disk_label.c': 910,           # plan 910 (D228)
           'src/driverkit/driverServerServer.c': 1071,  # plan 1071 (D400); the MIG output with -arch sparc (run m3p812-mig4)
           'src/bsd/net/if_vtrip.c': 912,               # plan 912 (D229)
           'src/bsd/kern/tty.c': 915,                   # plan 915 (D230); shadows the common overlay file
           'src/kern/kalloc.c': 921,                    # plan 921 (D232); an M5 residue unit (not one of the 221)
           'src/kern/ns_timer.c': 923,                  # plan 923 (D233); an M5 residue unit (not one of the 221)
           'src/vm/vm_unix.c': 928,                     # plan 928 (D235); an M5 residue unit (not one of the 221)
           'src/bsd/kern/mach_process.c': 930,          # plan 930 (D236); an M5 residue unit (not one of the 221)
           'src/machdep/i386/libc/index.c': 935,        # plan 935 (D239, D240); M4 libc (plan 933 v2)
           'src/machdep/i386/libc/strchr.c': 935,       # plan 935 (D239, D240); M4 libc (plan 933 v2)
           'src/machdep/i386/libc/strrchr.c': 935,      # plan 935 (D239, D240); M4 libc (plan 933 v2)
           'src/machdep/i386/libc/memchr.c': 935,       # plan 935 (D239, D240); M4 libc (plan 933 v2, body from the bytes)
           'src/machdep/i386/libc/strncat.c': 935,      # plan 935 (D241, D242); M4 libc (plan 934 s01, the SCCS array)
           'src/machdep/i386/libc/dihelp.c': 939,       # plan 939 (D247, D249-D251); M4 64-bit helpers, new file (plan 938 p06)
           'src/machdep/i386/libc/sparclib.s': 941,     # plan 941 (D252-D254); M4 front-range tail, new assembly file (plan 940 p01)
           'src/machdep/sparc/locore.s': 943,           # plan 943 (D255, D256); M4 kernel front, new assembly file (plan 942 p02)
           'src/machdep/sparc/midasm.s': 946,           # plan 946 (D258, D259); M4 middle-range assembly block, new assembly file (plan 945 p01)
           'src/machdep/i386/checksum_16.c': 948,       # plan 948 (D261, D262); M4 middle range, same-path overlay with the m68k NeXTMach text (plan 947)
           'src/machdep/i386/kern_machdep.c': 950,      # plan 950 (D263, D264); same-path overlays, the plan 949 candidates
           'src/machdep/i386/vm_machdep.c': 950,
           'src/machdep/i386/mem.c': 950,
           'src/machdep/i386/cons.c': 950,
           'src/machdep/i386/in_cksum.c': 953,         # plan 953 (D265-D267); same-path overlay, the plan 951 v10 text with two comment lines changed
           'src/machdep/sparc/next_table.c': 957,      # plan 957 (D270, D271); new SPARC overlay files, the plan 956 p01 texts
           'src/machdep/sparc/next_exception.c': 957,
           'src/machdep/sparc/APM.c': 957,
           'src/machdep/sparc/miniMonMachdep.c': 957,
           'src/machdep/sparc/unix_startup.c': 959,     # plan 959 (D272, D273); new SPARC overlay file, the plan 958 p01 text
           'src/bsd/dev/sparc/EventShmemLock.s': 961,   # plan 961 (D274, D275); new SPARC overlay assembly file, the plan 960 p01 text
           'src/machdep/sparc/zsasm.s': 961,            # plan 961 (D274, D275); new SPARC overlay assembly file, the plan 960 p01 text
           'src/machdep/sparc/kern_softint.c': 964,     # plan 964 (D277, D278); new SPARC overlay file, the plan 963 p02 text
           'src/machdep/sparc/machdep.c': 964,          # plan 964 (D277-D279); new SPARC overlay file, the plan 963 p02 text, notice blanks restored
           'src/machdep/sparc/intr_iom.c': 966,         # plan 966 (D282, D283); new SPARC overlay file, the plan 965 p09 text
           'src/bsd/dev/sparc/espdma.c': 968,           # plan 968 (D286); new SPARC overlay file, the plan 967 p01 text
           'src/bsd/dev/sparc/zs_common.c': 972,        # plan 972 (D290); new SPARC overlay file, the plan 971 text (header lines 6-9 reworded)
           'src/bsd/dev/sparc/zs_async.c': 974,         # plan 974 (D294); new SPARC overlay file, the plan 973 p05 text (header lines 8-11 reworded)
           'src/bsd/dev/sparc/scsi_control.c': 977,     # plan 977 (D298); new SPARC overlay file, the plan 976 p01 text
           'src/bsd/dev/sparc/scsi_transport.c': 977,   # plan 977 (D298); new SPARC overlay file, the plan 976 p01 text
           'src/bsd/dev/sparc/scsi_config.c': 979,      # plan 979 (D302, D303); new SPARC overlay file, the plan 978 p04 S1 text
           'src/bsd/dev/sparc/scsi_resource.c': 981,    # plan 981 (D304, D305); new SPARC overlay file, the plan 980 p03 R1 text
           'src/bsd/dev/sparc/fbutil.c': 987,           # plan 987 (D321, D322); new SPARC overlay files, the plan 986 p02 F4 texts
           'src/bsd/dev/sparc/cg14.c': 987,
           'src/bsd/dev/sparc/sx.c': 987,
           'src/bsd/dev/sparc/s24.c': 987,
           'src/machdep/sparc/unix_signal.c': 989,       # plan 989 (D323, D324); new SPARC overlay file, the plan 988 p05 text
           'src/bsd/dev/sparc/lebuffer.c': 992,          # plan 992 (D326, D327); new SPARC overlay files, the plan 991 p01 L2 texts
           'src/bsd/dev/sparc/ledma.c': 992,
           'src/machdep/sparc/kdp_machdep.c': 994,       # plan 994 (D329, D330); new SPARC overlay file, the plan 993 p02 text
           'src/bsd/dev/sparc/consconf.c': 996,          # plan 996 (D332, D333); new SPARC overlay files, the plan 995 p03 C2 texts
           'src/bsd/dev/sparc/dma.c': 996,
           'src/bsd/dev/sparc/peekpoke.c': 1000,         # plan 1000 (D337, D338); new SPARC overlay files, the plan 999 p03 F4 texts
           'src/bsd/dev/sparc/memlist.c': 1000,
           'src/bsd/dev/sparc/devpath.c': 1000,
           'src/bsd/dev/sparc/obio.c': 1000,
           'src/machdep/sparc/machine_clock.c': 1003,    # plan 1003 (D340, D341); new SPARC overlay files, the plan 1003 n01 texts
           'src/machdep/sparc/fault_copy.c': 1003,
           'src/machdep/sparc/fillsysinfo.c': 1005,    # plan 1005 (D342, D343); new SPARC overlay files, the plan 1005 n01 texts
           'src/machdep/sparc/fpu.c': 1005,
           'src/machdep/sparc/pcb.c': 1009,    # plan 1009 (D345, D346, D347); new SPARC overlay file, the plan 1009 n01 text
           'src/machdep/sparc/trap.c': 1018,    # plan 1018 (D349, D355, D356); new SPARC overlay file, the plan 1018 n01 text
           'src/machdep/i386/libc/dihelp.s': 1020,    # plan 1020 (D358); generated from the original bytes, replaces dihelp.c
           'src/machdep/sparc/ipltospl.c': 1023,    # plan 1023 (D361); new SPARC overlay files, the plan 1023 n01 texts
           'src/machdep/sparc/mb_machdep.c': 1023,
           'src/machdep/sparc/module.c': 1023,
           'src/machdep/sparc/swift.c': 1023,
           'src/machdep/sparc/vik.c': 1023,    # plan 1023 (D361); new SPARC overlay files, the plan 1023 n01 texts
           'src/machdep/sparc/clock.c': 1026,    # plan 1026 (D364); new SPARC overlay files, the plan 1026 n01 texts
           'src/machdep/sparc/async_fault.c': 1026,
           'src/machdep/sparc/p4m35_memerr.c': 1026,    # plan 1026 (D364); new SPARC overlay files, the plan 1026 n01 texts
           'src/machdep/sparc/sparc_init.c': 1028,    # plan 1028 (D366); new SPARC overlay files, the plan 1028 n01 texts
           'src/machdep/sparc/srmmu_init.c': 1028,
           'src/machdep/sparc/rmap.c': 1028,    # plan 1028 (D366); new SPARC overlay files, the plan 1028 n01 texts
           'src/machdep/sparc/pmap_srmmu.c': 1030,    # plan 1030 (D368); new SPARC overlay files, the plan 1030 n01 texts
           'src/machdep/sparc/simple_lock.c': 1030,    # plan 1030 (D368); new SPARC overlay files, the plan 1030 n01 texts
           'src/machdep/sparc/pmap.c': 1032,    # plan 1032 (D370); new SPARC overlay file, the plan 1032 n01 text
           'src/machdep/sparc/atou.c': 1035,    # plan 1035 (D373); new SPARC overlay files, the plan 1035 n01 texts
           'src/machdep/sparc/prom.c': 1035,
           'src/machdep/sparc/autoconf.c': 1037,    # plan 1037 (D375); new SPARC overlay file, the plan 1037 n01 text
           'src/machdep/sparc/map_alloc.c': 1041,    # plan 1041 (D379); new SPARC overlay files, the plan 1041 n01 texts
           'src/machdep/sparc/fpu_sim.c': 1041,
           'src/bsd/dev/sparc/BasicConsole.c': 1044,    # plan 1044 (D382); new SPARC overlay files, the plan 1044 n01 texts
           'src/bsd/dev/sparc/FBConsole.c': 1044,
           'src/machdep/sparc/ev.c': 1044,
           'src/conf/vers.c': 1049,    # plan 1049 (D387); SPARC overlay files, the plan 1048 p01 texts
           'src/bsd/kern/init_sysent.c': 1049,
           'src/bsd/vfs/vfs_conf.c': 1049,
           'src/bsd/dev/sparc/conf.c': 1049,
           'src/bsd/dev/sparc/EventSrcPCKeyboard.m': 1073,
           'src/bsd/dev/sparc/EventSrcPCPointer.m': 1073,
           'src/bsd/dev/sparc/PCPointer.m': 1073,
           'src/bsd/dev/sparc/SUNMouse.m': 1073,
           'src/bsd/dev/sparc/TYPE5Keyboard.m': 1073,
           'src/bsd/dev/sparc/km.m': 1073,
           'src/bsd/dev/sparc/kmDevice.m': 1073,
           'src/bsd/dev/sparc/kmGraphics.m': 1073,
           'src/driverkit/sparc/SPARCKernBus.m': 1073,
           'src/driverkit/sparc/SPARCKernDeviceDescription.m': 1073,
           'src/driverkit/sparc/autoconf_sparc.m': 1073,
           'src/machdep/sparc/swapgeneric.m': 1073,    # plan 1073 (D402): the SPARC ObjC modules
           'src/driverkit/libDriver/vers.c': 1077,
           'src/driverkit/memcpy.c': 1077,
           'src/objc-runtime/objc-msg-sparc.s': 1077,
           'src/objc-runtime/objc_vers.c': 1077,    # plan 1077 (D407)
           'src/bsd/dev/sparc/keytables.c': 1086,
           'src/machdep/sparc/ioconf.c': 1086,      # plan 1086 (D413)
           'src/bsd/kern/kern_prot.c': 1090,
           'src/bsd/netinet/ip_output.c': 1090,     # plan 1090 (D413)
           'src/bsd/dev/sparc/esp.c': 1093,
           'src/bsd/dev/sparc/scsi_subr.c': 1093}   # plan 1093 (D414)
MAIN_07 = {'src/driverkit/libDriver/Kernel/NXSpinLock.m': 1052,       # plan 1052 (D390): 07 main-tree files added to the SPARC stage unchanged
           'src/driverkit/libDriver/Kernel/NXConditionLock.m': 1052,  # (07_kernel/<path> byte for byte) and their first plan
           'src/driverkit/libDriver/Kernel/NXLock.m': 1052}
ADD_07 = {                                               # plan 1055 (D393): stage path -> (07 file copied byte for byte, first plan)
    'components/driverkit-1/driverkit/IOBufDevice.h': ('07_kernel/nextdev_private/driverkit/IOBufDevice.h', 1055),
    'components/driverkit-1/driverkit/IODirectDevice.h': ('07_kernel/nextdev/driverkit/IODirectDevice.h', 1055),
    'components/driverkit-1/driverkit/IONetbufQueue.h': ('07_kernel/nextdev/driverkit/IONetbufQueue.h', 1055),
    'components/driverkit-1/driverkit/IONetwork.h': ('07_kernel/nextdev/driverkit/IONetwork.h', 1055),
    'components/driverkit-1/driverkit/kernelDriver.h': ('07_kernel/nextdev/driverkit/kernelDriver.h', 1055),
    'src/driverkit/libDriver/Kernel/IOBufDevice.m': ('07_kernel/src/driverkit/libDriver/Kernel/IOBufDevice.m', 1055),
    'src/driverkit/libDriver/Kernel/IONetbufQueue.m': ('07_kernel/src/driverkit/libDriver/Kernel/IONetbufQueue.m', 1055),
    'src/driverkit/libDriver/Kernel/IONetwork.m': ('07_kernel/src/driverkit/libDriver/Kernel/IONetwork.m', 1055),
    'src/driverkit/libDriver/Kernel/devswAndVfssw.m': ('07_kernel/src/driverkit/libDriver/Kernel/devswAndVfssw.m', 1055),
    'src/driverkit/libDriver/Kernel/generalFuncsPrivate.m': ('07_kernel/src/driverkit/libDriver/Kernel/generalFuncsPrivate.m', 1055),
}
ADD_1057 = {                                             # plan 1057 (D395): stage path -> (07 file copied byte for byte, first plan)
    'components/driverkit-1/driverkit/IODisk.h': ('07_kernel/nextdev/driverkit/IODisk.h', 1057),
    'components/driverkit-1/driverkit/IOTokenRing.h': ('07_kernel/nextdev/driverkit/IOTokenRing.h', 1057),
    'components/driverkit-1/driverkit/SCSIDisk.h': ('07_kernel/nextdev_private/driverkit/SCSIDisk.h', 1057),
    'components/driverkit-1/driverkit/SCSIDiskPrivate.h': ('07_kernel/nextdev_private/driverkit/SCSIDiskPrivate.h', 1057),
    'components/driverkit-1/driverkit/SCSIDiskThread.h': ('07_kernel/nextdev_private/driverkit/SCSIDiskThread.h', 1057),
    'components/driverkit-1/driverkit/SCSIDiskTypes.h': ('07_kernel/nextdev_private/driverkit/SCSIDiskTypes.h', 1057),
    'components/driverkit-1/driverkit/SCSIStructInlines.h': ('07_kernel/nextdev_private/driverkit/SCSIStructInlines.h', 1057),
    'components/driverkit-1/driverkit/align.h': ('07_kernel/nextdev/driverkit/align.h', 1057),
    'components/driverkit-1/driverkit/interruptMsg.h': ('07_kernel/nextdev/driverkit/interruptMsg.h', 1057),
    'components/driverkit-1/driverkit/kernelDiskMethods.h': ('07_kernel/nextdev/driverkit/kernelDiskMethods.h', 1057),
    'components/driverkit-1/driverkit/scsiTypes.h': ('07_kernel/nextdev/driverkit/scsiTypes.h', 1057),
    'components/driverkit-1/driverkit/volCheck.h': ('07_kernel/nextdev_private/driverkit/volCheck.h', 1057),
    'public_sdk/kernserv/queue.h': ('07_kernel/nextdev/kernserv/queue.h', 1057),
    'src/bsd/dev/scsireg.h': ('07_kernel/nextdev/bsd/dev/scsireg.h', 1057),
    'src/driverkit/libDriver/Kernel/IOTokenRing.m': ('07_kernel/src/driverkit/libDriver/Kernel/IOTokenRing.m', 1057),
    'src/driverkit/libDriver/Kernel/SCSIDiskThread.m': ('07_kernel/src/driverkit/libDriver/Kernel/SCSIDiskThread.m', 1057),
}
def add_table(plan):
    """stage_sparc_add/<plan>.json: stage path -> (07 file copied byte for byte, first plan, pinned SHA-256)"""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stage_sparc_add', '%d.json' % plan)) as f:
        return {k: (v[0], plan, v[1]) for k, v in json.load(f).items()}


ADD_1062 = add_table(1062)                               # plan 1062 (D396): the files of the probes of plans 1058-1062
ADD_1069 = add_table(1069)                               # plan 1069 (D398): the three relative-path SPARC modules of libDriver and two headers
ADD_1071 = add_table(1071)                               # plan 1071 (D400): sparcfb.c and the changed local header (its plan 1062 entry is replaced)
ADD_1073 = add_table(1073)                               # plan 1073 (D402): the files of the 23 absolute-path modules that are not in the overlay
ADD_1077 = add_table(1077)                               # plan 1077 (D407): four files already in 07 and the changed KernDeviceDescription.m (its plan 1073 entry is replaced)
ADD_1086 = add_table(1086)                               # plan 1086 (D413): sparcfb.c with its first table (its plan 1071 entry is replaced)
NB = 'src/bsd/net/netbuf.c'
NB_OLD = '\tm_free(m);'
NB_NEW = ('\tm_freem(m);\t/* plan 828 (SPARC): the SPARC original _nb_free_wrapper calls _m_freem (plan 827); '
          'm68k and x86 mk-183.34 call _m_free */')
NB_PROBE = '08_build/runs/tools/m5p827-stage'           # plan 828: the plan 827 variant stage
STAGE_828 = '08_build/runs/tools/m3p828-stage'          # plan 830: the stage the plan 830 stage is checked against
PROBE_829 = '08_build/runs/tools/m5p829-%s/w03/src'     # plan 830: the plan 829 w03 stage copies (arch)
IV = 'src/bsd/net/if_venip.c'
STAGE_830 = '08_build/runs/tools/m3p830-stage'          # plan 832: the stage the plan 832 stage is checked against
VMI = '08_build/runs/tools/m5p831-%s-stage'             # plan 832: the plan 831 impact stages (arch)
VM4 = ['src/vm/vm_pager.c', 'src/vm/vm_pager.h', 'src/vm/vnode_pager.c', 'src/vm/vnode_pager.h']
STAGE_832 = '08_build/runs/tools/m3p832-stage'          # plan 834: the stage the plan 834 stage is checked against
VMR = 'src/vm/vm_mem_region.c'
VMR_PROBE = '08_build/runs/tools/m5p833-stage'          # plan 834: the plan 833 probe stage
VMR_M, VMR_M833 = '\t/* plan 834 (SPARC) */', '\t/* plan 833 (SPARC) */'
STAGE_834 = '08_build/runs/tools/m3p834-stage'          # plan 837: the stage the plan 837 stage is checked against
TO = 'src/bsd/netinet/tcp_output.c'
TO_PROBE = '08_build/runs/tools/m5p836-%s/y01/src'      # plan 837: the plan 836 y01 stage copies (arch)
NET2_TO = '01_resources/upstream/net2/sys/netinet/tcp_output.c'
STAGE_837 = '08_build/runs/tools/m3p837-stage'          # plan 839: the stage the plan 839 stage is checked against
UN = 'src/bsd/kern/kern_uname.c'
UN_PROBE = '08_build/runs/tools/m5p838-stage'           # plan 839: the plan 838 probe stage
UN_LINE = b'\tu.u_error = copyoutstr("Unknown", uap->name->machine, SYS_NMLN, &len);\t/* plan 839 (SPARC) */'
STAGE_839 = '08_build/runs/tools/m3p839-stage'          # plan 841: the stage the plan 841 stage is checked against
DS = 'src/bsd/ufs/ufs_dsort.c'
DS_PROBE = '08_build/runs/tools/m5p840-stage'           # plan 841: the plan 840 probe stage
DS_OPEN = b'#ifndef\tsparc\t/* plan 841 (SPARC): no classic disksort in the SPARC original (plan 840) */'
DS_CLOSE = b'#endif\t/* plan 841 (SPARC) */'
DS_OPEN840 = b'#ifndef\tsparc\t/* plan 840 (SPARC): no classic disksort in the SPARC original */'
DS_CLOSE840 = b'#endif\t/* plan 840 (SPARC) */'


STAGE_841 = '08_build/runs/tools/m3p841-stage'          # plan 846: the stage the plan 846 stage is checked against
MM = 'src/kern/miniMon.c'
MM_PROBE = '08_build/runs/tools/m5p845-sparc/u03/src'   # plan 846: the plan 845 u03 probe stage
MM_LINES = {158: b'\t\t/* plan 846 (SPARC): no empty loop here in the SPARC original (plan 845); */',
            159: b'\t\t/* the removed do { } while (0) is the x86 and m68k form (plan 239.1) */',
            216: b"\t*p++ = '\\0';\t/* plan 846 (SPARC): the SPARC original _safe_prf (plan 845) */"}
MM_U03 = {158: b'', 159: b'', 216: b"\t*p++ = '\\0';"}
STAGE_846 = '08_build/runs/tools/m3p846-stage'          # plan 848: the stage the plan 848 stage is checked against
SV = 'src/bsd/specfs/spec_vnodeops.c'
SV_PROBE = '08_build/runs/tools/m5p847-%s/s01/src'      # plan 848: the plan 847 s01 stage copies (arch)
SV_PROBE_LINE = '\t\t/* plan 847 probe */'            # the line-count padding of s01 (line 247), not adopted


STAGE_848 = '08_build/runs/tools/m3p848-stage'          # plan 850: the stage the plan 850 stage is checked against
XM = 'src/bsd/rpc/xdr_mem.c'
XM_PROBE = '08_build/runs/tools/m5p849-t01'             # plan 850: the plan 849 t01 probe stage
XM_M = '\t/* plan 850 (SPARC) */'
XM_GETL = '\t*lp = (long)ntohl((u_long)(*((long *)(xdrs->x_private))));'
XM_PUTL = '\t*(long *)xdrs->x_private = (long)htonl((u_long)(*lp));'
XM_INL = '\tif (xdrs->x_handy >= len) {'


STAGE_850 = '08_build/runs/tools/m3p850-stage'          # plan 853: the stage the plan 853 stage is checked against
NV = 'src/bsd/nfs/nfs_vnodeops.c'
NV_PROBE = '08_build/runs/tools/m5p851-n03'             # plan 853: the plan 851 n03 probe stage
NV_M = '\t/* plan 853 (SPARC) */'
NV_HEAD = '\t\tif (size == page_size && p_offset == 0 && on == 0) {'
NV_ELSE = '\t\t} else {\t\t\t/* read through buffer cache */'
NV_INCORE = '\t\t\tif (incore(mapped_vp,mapped_bn)) {'
NV_LASTR = '\t\t\tif ((rp->r_lastr + 1) == lbn) {'
NV_BRELSE = '\t\t\tbrelse(bp);'
NV_RW_OLD = '\t\t\t\tif (vp->vm_info->vnode_size < rp->r_size)'
NV_RW_NEW = '\t\t\t\tif (rp->r_size > vp->vm_info->vnode_size)' + NV_M
NV_NOTE = '\t\t/* plan 853 (SPARC): the buffer-cache read only, no breadDirect branch (plan 851) */'
NV_NOTE851 = '\t\t/* plan 851 (SPARC): the buffer-cache read only, no breadDirect branch */'


STAGE_853 = '08_build/runs/tools/m3p853-stage'          # plan 855: the stage the plan 855 stage is checked against
VB = 'src/bsd/vfs/vfs_bio.c'
VB_PROBE = '08_build/runs/tools/m5p854-stage'           # plan 855: the plan 854 probe stage
VB_OPEN = b'#ifndef\tsparc\t/* plan 855 (SPARC): no direct-read functions in the SPARC original (plan 854) */'
VB_CLOSE = b'#endif\t/* plan 855 (SPARC) */'
VB_OPEN854 = b'#ifndef\tsparc\t/* plan 854 (SPARC): no direct-read functions in the SPARC original */'
VB_CLOSE854 = b'#endif\t/* plan 854 (SPARC) */'


STAGE_855 = '08_build/runs/tools/m3p855-stage'          # plan 857: the stage the plan 857 stage is checked against
UV = 'src/bsd/ufs/ufs_vnodeops.c'
UV_PROBE = '08_build/runs/tools/m5p856-u02'             # plan 857: the plan 856 u02 probe stage
UV_M = '\t/* plan 857 (SPARC) */'
UV_GUARD = '#ifndef\tsparc\t/* plan 857 (SPARC): i386 directory byte swap (plan 217) not in the SPARC original (plan 856) */'
UV_ENDG = '#endif' + UV_M
UV_NOTE = '\t\t/* plan 857 (SPARC): the buffer-cache read only, no breadDirect branch (plan 856) */'
UV_GUARD856 = '#ifndef\tsparc\t/* plan 856 (SPARC): i386 directory byte swap (plan 217) not in the SPARC original */'
UV_ENDG856 = '#endif\t/* plan 856 (SPARC) */'
UV_NOTE856 = '\t\t/* plan 856 (SPARC): the buffer-cache read only, no breadDirect branch */'
UV_IF_IN = '\t\tif ((ip->i_mode & IFMT) == IFDIR)\t/* plan 217 (original 0x144138) */'
UV_SW_IN = '\t\t\tbyte_swap_dir_block_in(bp->b_un.b_addr, bp->b_bcount);'
UV_UIO = '\t\tu.u_error = uiomove(bp->b_un.b_addr+on, n, rw, uio);'
UV_IF_OUT = '\t\tif ((ip->i_mode & IFMT) == IFDIR)\t/* plan 217 (original 0x144173) */'
UV_SW_OUT = '\t\t\tbyte_swap_dir_block_out(bp);'
UV_HEAD = '\t\tif (size == page_size && p_offset == 0 && on == 0) {'
UV_ELSE = '\t\t} else {'
UV_LASTR = '\t\t\tif ((ip->i_lastr + 1) == lbn)'
UV_BRELSE = '\t\t\tbrelse(bp);'


STAGE_857 = '08_build/runs/tools/m3p857-stage'          # plan 859: the stage the plan 859 stage is checked against
UD = 'src/bsd/ufs/ufs_dir.c'
UD_PROBE = '08_build/runs/tools/m5p858-stage'           # plan 859: the plan 858 probe stage
UD_M = b'\t/* plan 859 (SPARC) */'
UD_A = [b'#ifndef\tsparc\t/* plan 859 (SPARC): i386 directory byte swap helper (plan 355) not in the SPARC original (plan 858) */']
UD_B = [b'#endif' + UD_M, b'#if\tsparc\t/* plan 859 (SPARC): no directory byte swap; NeXTMach brelse() at the plan 355 call sites */',
        b'#define\tbrelse_and_swap(bp)\t\tbrelse(bp)' + UD_M, b'#define\tbyte_swap_dir_block_out(bp)' + UD_M,
        b'#define\tbyte_swap_dir_block_in(addr, n)' + UD_M, b'#endif' + UD_M]
UD_A858 = [b'#ifndef\tsparc\t/* plan 858 (SPARC): i386 directory byte swap helper (plan 355) not in the SPARC original */']
UD_B858 = [b'#endif\t/* plan 858 (SPARC) */', b'#if\tsparc\t/* plan 858 (SPARC): no directory byte swap; NeXTMach brelse() at the plan 355 call sites */',
           b'#define\tbrelse_and_swap(bp)\t\tbrelse(bp)\t/* plan 858 (SPARC) */', b'#define\tbyte_swap_dir_block_out(bp)\t/* plan 858 (SPARC) */',
           b'#define\tbyte_swap_dir_block_in(addr, n)\t/* plan 858 (SPARC) */', b'#endif\t/* plan 858 (SPARC) */']


STAGE_859 = '08_build/runs/tools/m3p859-stage'          # plan 861: the stage the plan 861 stage is checked against
UI = 'src/bsd/ufs/ufs_inode.c'
UI_PROBE = '08_build/runs/tools/m5p860-i02'             # plan 861: the plan 860 i02 probe stage


def _ui_lines(n):
    """the 13 inserted lines (in order) with the marker of plan n."""
    m = '\t/* plan %d (SPARC) */' % n
    s = '#if\tsparc\t/* plan %d (SPARC): NeXTMach ufs_inode.c structure assignment (original _memcpy, 0x80) */' % n
    u = '#if\tsparc\t/* plan %d (SPARC): NeXTMach ufs_inode.c uid/gid assignment (original lduh) */' % n
    return [s, '\tip->i_ic = dp->di_ic;' + m, '#else' + m, '#endif' + m,
            s, '\t\tdp->di_ic = ip->i_ic;' + m, '#else' + m, '#endif' + m,
            u, '\t\t\t dp->di_uid = ip->i_ruid;' + m, '\t\t\t dp->di_gid = ip->i_rgid;' + m, '#else' + m, '#endif' + m]


UI_LINES, UI_LINES860 = _ui_lines(861), _ui_lines(860)
UI_POS = [471, 472, 473, 475, 650, 651, 652, 654, 661, 662, 663, 664, 667]   # 1-based lines of the overlay
UI_ANCH = {471: '\tbyte_swap_inode_in(dp, ip);\t/* plan 215 (original 0x140b29) */',
           646: '\t\tbyte_swap_inode_out(ip, dp);\t/* plan 215 (original 0x140fc7) */',
           653: '\t\t\t dp->di_uid = NXSwapHostLongToBig(ip->i_ruid);', 654: '\t\t\t dp->di_gid = NXSwapHostLongToBig(ip->i_rgid);'}


STAGE_861 = '08_build/runs/tools/m3p861-stage'          # plan 863: the stage the plan 863 stage is checked against
UA = 'src/bsd/ufs/ufs_alloc.c'
UA_M68K = '07_kernel/v183.34/m68k/' + UA                 # plan 863: the plan 452 m68k overlay the SPARC lines are made from
UA_M68K_SHA = 'a115a0d2d70119d5066454a05196cbbd50ce43aa5c1043bcd0687dd2af161375'
UA_PROBE = '08_build/runs/tools/m5p862-stage'           # plan 863: the plan 862 probe stage


STAGE_863 = '08_build/runs/tools/m3p863-stage'          # plan 865: the stage the plan 865 stage is checked against
UF = 'src/bsd/ufs/ufs_vfsops.c'
UF_PROBE = '08_build/runs/tools/m5p864-stage'           # plan 865: the plan 864 probe stage
UF_GROUPS = [(257, 258), (308, 308), (329, 329), (337, 337), (416, 416), (691, 691), (715, 715)]   # 07 lines, 1-based inclusive
UF_ANCH = {257: '\t\t\t\tfsp = tp->b_un.b_fs;\t/* plan 216 (original 0x1433d4) */', 258: '\t\t\t\tbyte_swap_superblock(fsp);',
           308: '\tbyte_swap_superblock(fsp);\t/* plan 216 (original 0x1433a0) */', 329: '\t\tbyte_swap_superblock(fsp);\t/* plan 216 (original 0x143427) */',
           337: '\t\tbyte_swap_superblock(fsp);\t/* plan 216 (original 0x143469) */',
           416: '\t\tbyte_swap_ints(space, size / sizeof (int));\t/* plan 216 (original 0x1435d7) */',
           691: '\tbyte_swap_superblock(bp->b_un.b_fs);', 715: '\t\tbyte_swap_ints(bp->b_un.b_addr, size / sizeof (int));\t/* plan 216 (original 0x143b3a) */'}
UF_POS = [257, 260, 310, 312, 333, 335, 343, 345, 424, 426, 701, 703, 727, 729]   # 1-based lines of the overlay


def ufsvfsops_build(main_text, n):
    """plan 865: the overlay text with marker plan n (SPARC) made from the 07 main file text: each of the seven swap groups
    between the guard and its endif (the guard text of plan 864 with only the plan number); every anchor is checked."""
    L = main_text.split('\n')
    assert all(L[k - 1] == v for k, v in UF_ANCH.items()) and sum('byte_swap' in l for l in L) == 7, 'anchors'
    g = '#ifndef\tsparc\t/* plan %d (SPARC): i386 byte swap (plan 216) not in the SPARC original */' % n
    e = '#endif\t/* plan %d (SPARC) */' % n
    for a, b in reversed(UF_GROUPS):
        L = L[:a - 1] + [g] + L[a - 1:b] + [e] + L[b:]
    return '\n'.join(L)


def ufsvfsops_restore(overlay, main):
    """plan 865: the 07 main file (bytes) when the overlay is exactly ufsvfsops_build(main, 865); otherwise None."""
    try:
        built = ufsvfsops_build(main.decode('latin1'), 865).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


STAGE_865 = '08_build/runs/tools/m3p865-stage'          # plan 867: the stage the plan 867 stage is checked against
TI = 'src/bsd/netinet/tcp_input.c'
TI_PROBE = '08_build/runs/tools/m5p866-stage'           # plan 867: the plan 866 probe stage
TI_ANCH = {301: '\t */', 302: '\tNTOHL(ti->ti_seq);', 303: '\tNTOHL(ti->ti_ack);', 304: '\tNTOHS(ti->ti_win);', 305: '\tNTOHS(ti->ti_urp);'}
TI_ARM = ['\tti->ti_seq = ntohl(ti->ti_seq);', '\tti->ti_ack = ntohl(ti->ti_ack);', '\tti->ti_win = ntohs(ti->ti_win);',
          '\tti->ti_urp = ntohs(ti->ti_urp);']        # NeXTMach mk-108.1/netinet/tcp_input.c:281-284
TI_POS = [302, 307, 312]                                # 1-based lines of the overlay holding the markers


def tcpin_build(main_text, n):
    """plan 867: the overlay text with marker plan n (SPARC) made from the 07 main file text: 07 lines 302-305 under #else of
    the #if sparc arm TI_ARM (the marker texts of plan 866 with only the plan number); every anchor is checked."""
    L = main_text.split('\n')
    assert len(L) == 1510 and L[-1] == '' and all(L[k - 1] == v for k, v in TI_ANCH.items()), 'anchors'
    assert sum('NTOH' in l for l in L) == 5 and 'plan 86' not in main_text and 'sparc' not in main_text, 'anchors'
    m = ['#if\tsparc\t/* plan %d (SPARC) begin: host-format conversion as assignments (as NeXTMach mk-108.1/netinet/tcp_input.c:281-284) */' % n,
         '#else\t/* plan %d (SPARC) end */' % n, '#endif\t/* plan %d (SPARC) */' % n]
    return '\n'.join(L[:301] + [m[0]] + TI_ARM + [m[1]] + L[301:305] + [m[2]] + L[305:])


def tcpin_restore(overlay, main):
    """plan 867: the 07 main file (bytes) when the overlay is exactly tcpin_build(main, 867); otherwise None."""
    try:
        built = tcpin_build(main.decode('latin1'), 867).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


STAGE_867 = '08_build/runs/tools/m3p867-stage'          # plan 870: the stage the plan 870 stage is checked against
IM = 'src/bsd/kern/init_main.c'
IM_PROBE = '08_build/runs/tools/m5p869-stage-s01'       # plan 870: the frozen plan 869 s01 probe stage
IM_ANCH = {217: 'void task_name(s)', 225: '}', 226: '', 251: '\tstatic int\tclassHandler();', 292: '\tfor (i = 0; i < 64; i++) {',
           293: '\t\tpgrphash[i] = 0;', 294: '\t\tposix_proc_hash[i] = 0;', 295: '\t}', 407: '\tinit_proc = pfind(1);\t\t\t/* now that it is set */',
           539: '/*', 540: ' * plan 232 (authored, D024; original 0x10307c, no symbol): the', 543: 'static int', 544: 'classHandler()', 545: '{',
           546: '\treturn (0);', 547: '}'}
IM_LOOP = '\t\tposix_proc_hash[i] = (struct posix_proc *)(pgrphash[i] = 0);'   # plan 869 s01 (D212)
IM_POS68 = [227, 233, 419, 421, 553, 563]               # 1-based overlay lines of the plan 868 markers
IM_POS69 = [300, 302, 305]                              # 1-based overlay lines of the plan 869 markers


def initmain_build(main_text, n68, n69):
    """plan 870: the overlay text made from the 07 main file text, with the plan 868 r01 markers numbered n68 and the plan
    869 s01 loop markers numbered n69 (the marker texts of the probes with only the plan numbers); every anchor is checked."""
    L = main_text.split('\n')
    assert len(L) == 548 and L[-1] == '' and all(L[k - 1] == v for k, v in IM_ANCH.items()), 'anchors'
    assert 'sparc' not in main_text and 'plan 86' not in main_text and 'plan 87' not in main_text and sum('classHandler' in l for l in L) == 3, 'anchors'
    e68, e69 = '#endif\t/* plan %d (SPARC) */' % n68, '#endif\t/* plan %d (SPARC) */' % n69
    N = L[:538] + ['#ifndef\tsparc\t/* plan %d (SPARC): defined before main */' % n68] + L[538:547] + [e68] + L[547:]
    N = N[:407] + ['#if\tsparc\t/* plan %d (SPARC): original _main calls _kmDisableAnimation after _pfind (D024) */' % n68, '\tkmDisableAnimation();', e68] + N[407:]
    N = (N[:292] + ['#if\tsparc\t/* plan %d (SPARC) begin: hash clearing as in the SPARC original */' % n69, IM_LOOP, '#else\t/* plan %d (SPARC) end */' % n69]
         + N[292:294] + [e69] + N[294:])
    N = (N[:226] + ['#if\tsparc\t/* plan %d (SPARC): classHandler defined before main (SPARC original order) */' % n68]
         + ['static int', 'classHandler()', '{', '\treturn (0);', '}'] + [e68] + N[226:])
    assert len(N) == 564
    return '\n'.join(N)


def initmain_restore(overlay, main):
    """plan 870: the 07 main file (bytes) when the overlay is exactly initmain_build(main, 870, 870); otherwise None."""
    try:
        built = initmain_build(main.decode('latin1'), 870, 870).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def initmain_number_back(overlay):
    """plan 870: the overlay with the marker number set back per place (868 at IM_POS68, 869 at IM_POS69); None when the
    plan 870 markers are not exactly at those nine places."""
    L = overlay.split(b'\n')
    if [i + 1 for i, l in enumerate(L) if b'plan 870 (SPARC)' in l] != sorted(IM_POS68 + IM_POS69):
        return None
    for k in IM_POS68:
        L[k - 1] = L[k - 1].replace(b'plan 870 (SPARC)', b'plan 868 (SPARC)')
    for k in IM_POS69:
        L[k - 1] = L[k - 1].replace(b'plan 870 (SPARC)', b'plan 869 (SPARC)')
    return b'\n'.join(L)


STAGE_870 = '08_build/runs/tools/m3p870-stage'          # plan 872: the stage the plan 872 stage is checked against
KC = 'src/bsd/kern/kern_clock.c'
KC_PROBE = '08_build/runs/tools/m5p871-stage'           # plan 872: the frozen plan 871 probe stage
KC_COMMON = '07_kernel/v183.34/common/' + KC
KC_M68K = '07_kernel/v183.34/m68k/' + KC
KC_COMMON_SHA = '495aeed8b527c974bfd531baf6fbc84b132c4b230715b96744dacb7f4be0269b'   # plan 872: pinned (uncommitted earlier work)
KC_M68K_SHA = '60cfda845ba1bc944aee62e6ca878aabb5e91389fc608855be6d39d1b84e51e0'     # plan 872: pinned (uncommitted earlier work)
KC_BLOCKS = [(6, 7, 35), (99, 129, 159), (114, 175, 180), (116, 183, 188), (169, 242, 244)]   # (common line after, m68k first, last)
KC_POS = [7, 9, 35, 129, 133, 149, 154, 157, 161, 162, 216, 218]   # 1-based overlay lines holding a marker (line 7 holds two)


def kclock_build(common_text, m68k_text, n):
    """plan 872: the overlay text with markers plan n made from the pinned common and m68k overlay texts: the m68k overlay is
    the common overlay plus the five plan 455 blocks; the blocks are put back with only the plan 871.2 changes."""
    import hashlib
    assert hashlib.sha256(common_text.encode('latin1')).hexdigest() == KC_COMMON_SHA, 'common overlay changed'
    assert hashlib.sha256(m68k_text.encode('latin1')).hexdigest() == KC_M68K_SHA, 'm68k overlay changed'
    C, M = common_text.split('\n'), m68k_text.split('\n')
    assert len(C) == 352 and len(M) == 427 and 'plan 87' not in common_text
    blocks = [M[a - 1:b] for _, a, b in KC_BLOCKS]
    reb = list(C)
    for (after, a, b), bl in reversed(list(zip(KC_BLOCKS, blocks))):
        reb = reb[:after] + bl + reb[after:]
    assert reb == M, 'the m68k overlay is not the common overlay with the five blocks'
    assert blocks[3][3] == '\tmyticks = ns_div_val(delta_hardclock, 1000);' and blocks[1][4] == '' and blocks[1][-2] == ''
    r = lambda l: l.replace('plan 455 (m68k)', 'plan %d (SPARC)' % n).replace('plan 455 (Darwin)', 'plan %d (Darwin)' % n)
    new = [[r(l) for l in blocks[0]],
           ['#if\tSIMPLE_CLOCK\t/* plan %d (SPARC) begin: hardclock elapsed time (original _hardclock 0xf0009d8c; the plan 455 m68k form, D024) */' % n,
            blocks[1][1], blocks[1][2], 'ns_time_t\tlast_hardclock[NCPUS];\t/* original __common 0xf0134a28; as Darwin 0.1 kern_clock.c */', r(blocks[1][-1])],
           [r(l) for l in blocks[2]],
           ['#if\tSIMPLE_CLOCK\t/* plan %d (SPARC) begin: time since the previous hardclock, in microseconds (original 0xf0009d98-0xf0009dd0) */' % n,
            blocks[3][1], blocks[3][2], '\tmyticks = delta_hardclock / 1000;', r(blocks[3][4]), r(blocks[3][5])],
           [r(l) for l in blocks[4]]]
    assert [len(x) for x in new] == [29, 5, 6, 6, 3]
    assert not [l for x in new for l in x if any(f in l for f in ('plan 455 (m68k)', 'plan 455 (Darwin)', 'ns_div_val', 'divul', 'asm(', '0x40'))]
    N = list(C)
    for (after, a, b), bl in reversed(list(zip(KC_BLOCKS, new))):
        N = N[:after] + bl + N[after:]
    assert len(N) == 401
    return '\n'.join(N)


def kclock_restore(overlay, common, m68k):
    """plan 872: the common overlay file (bytes) when the overlay is exactly kclock_build(common, m68k, 872); otherwise None."""
    try:
        built = kclock_build(common.decode('latin1'), m68k.decode('latin1'), 872).encode('latin1')
    except AssertionError:
        return None
    return common if overlay == built else None


def kclock_number_back(overlay):
    """plan 872: the overlay with plan 872 ( set back to plan 871 (; None unless the markers are on exactly the KC_POS lines
    (13 occurrences) and no plan 871 text is present."""
    L = overlay.split(b'\n')
    if [i + 1 for i, l in enumerate(L) if b'plan 872 (' in l] != KC_POS or overlay.count(b'plan 872 (') != 13 or b'plan 871' in overlay:
        return None
    return overlay.replace(b'plan 872 (', b'plan 871 (')


STAGE_872 = '08_build/runs/tools/m3p872-stage'          # plan 874: the stage the plan 874 stage is checked against
VD = 'src/bsd/kern/vfs_dnlc.c'
VD_PROBE = '08_build/runs/tools/m5p873-stage'           # plan 874: the frozen plan 873 probe stage
VD_STATIC = [55, 71, 82, 92]                            # 07 lines holding 'static' before the four queue helpers
VD_HELPERS = {56: 'insque2(ncp2, ncp1)', 72: 'remque2(ncp)', 83: 'nc_insque(e, p)', 93: 'nc_remque(e)'}
VD_POS = [55, 57, 59, 75, 77, 79, 90, 92, 94, 104, 106, 108]   # 1-based overlay lines of the markers


def vfsdnlc_build(main_text, n):
    """plan 874: the overlay text with marker plan n (SPARC) made from the 07 main file text: each VD_STATIC 'static' under
    #else of an #if sparc arm holding 'static inline' (the marker texts of plan 873 with only the plan number)."""
    L = main_text.split('\n')
    assert len(L) == 507 and L[-1] == '' and all(L[k - 1] == 'static' for k in VD_STATIC) and all(L[k - 1] == v for k, v in VD_HELPERS.items()), 'anchors'
    assert 'm68k' not in main_text and 'sparc' not in main_text and 'plan 87' not in main_text, 'anchors'
    m = ('#if\tsparc\t/* plan %d (SPARC) begin: queue helper inlined in the SPARC original (-O2) */' % n, '#else\t/* plan %d (SPARC) end */' % n,
         '#endif\t/* plan %d (SPARC) */' % n)
    for k in reversed(VD_STATIC):
        L = L[:k - 1] + [m[0], 'static inline', m[1], 'static', m[2]] + L[k:]
    assert len(L) == 523
    return '\n'.join(L)


def vfsdnlc_restore(overlay, main):
    """plan 874: the 07 main file (bytes) when the overlay is exactly vfsdnlc_build(main, 874); otherwise None."""
    try:
        built = vfsdnlc_build(main.decode('latin1'), 874).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def vfsdnlc_number_back(overlay):
    """plan 874: the overlay with plan 874 (SPARC) set back to plan 873 (SPARC); None unless the markers are on exactly the
    VD_POS lines (12 occurrences) and no plan 873 text is present."""
    L = overlay.split(b'\n')
    if [i + 1 for i, l in enumerate(L) if b'plan 874 (' in l] != VD_POS or overlay.count(b'plan 874 (') != 12 or b'plan 873' in overlay:
        return None
    return overlay.replace(b'plan 874 (SPARC)', b'plan 873 (SPARC)')


STAGE_874 = '08_build/runs/tools/m3p874-stage'          # plan 876: the stage the plan 876 stage is checked against
VR = 'src/vm/vm_resident.c'
VR_PROBE = '08_build/runs/tools/m5p875-stage'           # plan 876: the frozen plan 875 probe stage
VR_ANCHORS = {276: '\textern vm_offset_t\tvirtual_avail;', 422: '\tsimple_lock_init(&vm_pages_needed_lock);',
              424: '/* Reconstructed from the original binary (no reference source), 2026-10-02: see 07_kernel/MODIFICATIONS.md */',
              425: '\treturn(vavail);', 426: '}'}
VR_POS = [425, 427, 429]                                # 1-based overlay lines of the markers


def vmres_build(main_text, n):
    """plan 876: the overlay text with marker plan n (SPARC) made from the 07 main file text: line 425 return(vavail) under
    #else of an #if sparc arm returning round_page(virtual_avail) (the marker texts of plan 875 with only the plan number)."""
    L = main_text.split('\n')
    assert len(L) == 966 and L[-1] == '' and all(L[k - 1] == v for k, v in VR_ANCHORS.items()), 'anchors'
    assert 'm68k' not in main_text and 'sparc' not in main_text and 'plan 87' not in main_text, 'anchors'
    assert sum('virtual_avail' in l for l in L) == 1 and sum('return(vavail)' in l for l in L) == 1, 'anchors'
    L = L[:424] + ['#if\tsparc\t/* plan %d (SPARC): the SPARC original returns round_page(virtual_avail) (D024) */' % n,
                   '\treturn(round_page(virtual_avail));', '#else\t/* plan %d (SPARC) */' % n, L[424], '#endif\t/* plan %d (SPARC) */' % n] + L[425:]
    assert len(L) == 970
    return '\n'.join(L)


def vmres_restore(overlay, main):
    """plan 876: the 07 main file (bytes) when the overlay is exactly vmres_build(main, 876); otherwise None."""
    try:
        built = vmres_build(main.decode('latin1'), 876).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def vmres_number_back(overlay):
    """plan 876: the overlay with plan 876 (SPARC) set back to plan 875 (SPARC); None unless the markers are on exactly the
    VR_POS lines (3 occurrences) and no plan 875 text is present."""
    L = overlay.split(b'\n')
    if [i + 1 for i, l in enumerate(L) if b'plan 876 (' in l] != VR_POS or overlay.count(b'plan 876 (') != 3 or b'plan 875' in overlay:
        return None
    return overlay.replace(b'plan 876 (SPARC)', b'plan 875 (SPARC)')


STAGE_876 = '08_build/runs/tools/m3p876-stage'          # plan 880: the stage the plan 880 stage is checked against
XB = 'src/bsd/rpc/xdr_mbuf.c'
XB_PROBE = '08_build/runs/tools/m5p879-stage'           # plan 880: the frozen plan 879 probe stage
XB_GETL = '\t*lp = ntohl(*((long *)(xdrs->x_private)));'
XB_PUTL = '\t*(long *)xdrs->x_private = htonl(*lp);'
XB_INL = '\tif (xdrs->x_handy >= len) {'
XB_POS = [95, 96, 97, 98, 125, 126, 127, 128, 302, 303]   # 1-based overlay lines of the markers


def xdrmbuf_build(main_text, n):
    """plan 880: the overlay text with marker plan n (SPARC) made from the 07 main file text (the plan 850 xdrmem_build form):
    lines 95 and 122 become the alignment check, the bcopy branch, else and the 07 line indented once more; two lines after
    line 295 (every new or re-indented line marked)."""
    L = main_text.split('\n')
    assert len(L) == 302 and L[-1] == '' and (L[94], L[121], L[294]) == (XB_GETL, XB_PUTL, XB_INL), 'anchors'
    assert L.count(XB_GETL) == L.count(XB_PUTL) == L.count(XB_INL) == 1, 'anchors'
    assert 'm68k' not in main_text and 'sparc' not in main_text and 'plan 87' not in main_text and 'plan 88' not in main_text, 'anchors'
    m = '\t/* plan %d (SPARC) */' % n
    chk = '\tif (((int)xdrs->x_private & 3) || ((int)lp & 3))' + m
    g = [chk, '\t\tbcopy(xdrs->x_private, (caddr_t)lp, sizeof(long));' + m, '\telse' + m, '\t' + XB_GETL + m]
    p = [chk, '\t\tbcopy((caddr_t)lp, xdrs->x_private, sizeof(long));' + m, '\telse' + m, '\t' + XB_PUTL + m]
    i = ['\t\tif ((int)xdrs->x_private & 3)' + m, '\t\t\treturn (0);' + m]
    N = L[:94] + g + L[95:121] + p + L[122:295] + i + L[295:]
    assert len(N) == 310 and [k + 1 for k, l in enumerate(N) if ('plan %d (' % n) in l] == XB_POS
    return '\n'.join(N)


def xdrmbuf_restore(overlay, main):
    """plan 880: the 07 main file (bytes) when the overlay is exactly xdrmbuf_build(main, 880); otherwise None."""
    try:
        built = xdrmbuf_build(main.decode('latin1'), 880).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def xdrmbuf_number_back(overlay):
    """plan 880: the overlay with plan 880 (SPARC) set back to plan 879 (SPARC); None unless the markers are on exactly the
    XB_POS lines (10 occurrences) and no plan 879 text is present."""
    L = overlay.split(b'\n')
    if [i + 1 for i, l in enumerate(L) if b'plan 880 (' in l] != XB_POS or overlay.count(b'plan 880 (') != 10 or b'plan 879' in overlay:
        return None
    return overlay.replace(b'plan 880 (SPARC)', b'plan 879 (SPARC)')


STAGE_880 = '08_build/runs/tools/m3p880-stage'          # plan 882: the stage the plan 882 stage is checked against
MC = 'src/kern/mach_clock.c'
MC_PROBE = '08_build/runs/tools/m5p881-stage'           # plan 882: the frozen plan 881 probe stage
MC_ANCHOR = {63: 'unsigned long long\ttime_of_boot;\t/* plan 235: adjusted with timedelta */',
             182: '\t\t    time_of_boot -= tickdelta * 1000;\t/* plan 235 */', 187: '\t\t    time_of_boot += tickdelta * 1000;\t/* plan 235 */'}
MC_POS = [63, 65, 184, 186, 191, 193]                   # 1-based overlay lines of the markers


def mclock_build(main_text, n):
    """plan 882: the overlay text with marker plan n (SPARC) made from the 07 main file text: each MC_ANCHOR line between
    #ifndef sparc and #endif (the plan 881 marker texts with only the plan number; the groups of the m68k plan 473 overlay)."""
    L = main_text.split('\n')
    assert len(L) == 383 and L[-1] == '' and all(L[k - 1] == v for k, v in MC_ANCHOR.items()), 'anchors'
    assert sum('time_of_boot' in l for l in L) == 3 and 'sparc' not in main_text and 'plan 88' not in main_text, 'anchors'
    m0 = '#ifndef\tsparc\t/* plan %d (SPARC): no _time_of_boot in the SPARC original */' % n
    m1 = '#endif\t/* plan %d (SPARC) */' % n
    for k in (187, 182, 63):
        L = L[:k - 1] + [m0, L[k - 1], m1] + L[k:]
    assert len(L) == 389 and [i + 1 for i, l in enumerate(L) if ('plan %d (' % n) in l] == MC_POS
    return '\n'.join(L)


def mclock_restore(overlay, main):
    """plan 882: the 07 main file (bytes) when the overlay is exactly mclock_build(main, 882); otherwise None."""
    try:
        built = mclock_build(main.decode('latin1'), 882).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def mclock_number_back(overlay):
    """plan 882: the overlay with plan 882 (SPARC) set back to plan 881 (SPARC); None unless the markers are on exactly the
    MC_POS lines (6 occurrences) and no plan 881 text is present."""
    L = overlay.split(b'\n')
    if [i + 1 for i, l in enumerate(L) if b'plan 882 (' in l] != MC_POS or overlay.count(b'plan 882 (') != 6 or b'plan 881' in overlay:
        return None
    return overlay.replace(b'plan 882 (SPARC)', b'plan 881 (SPARC)')


STAGE_882 = '08_build/runs/tools/m3p882-stage'          # plan 884: the stage the plan 884 stage is checked against
KP = 'src/bsd/kern/kern_proc.c'
KP_PROBE = '08_build/runs/tools/m5p883-c02'             # plan 884: the frozen plan 883 c02 probe stage
KP_ZERO = 'static const struct posix_proc posix_proc_zero = { 0 };'   # 07 line 411
KP_COPY = '\t*px = posix_proc_zero;'                    # 07 line 419
KP_ARM = ['\tmemset((caddr_t)px, 0, sizeof (struct posix_proc));', '\tpx->p_pid = 0;']
KP_POS = [411, 413, 421, 424, 426]                      # 1-based overlay lines of the markers


def kproc_build(main_text, n):
    """plan 884: the overlay text with marker plan n (SPARC) made from the 07 main file text: line 411 under #ifndef sparc,
    line 419 under #else of an #if sparc arm holding KP_ARM (the plan 883 c02 marker texts with only the plan number; the
    places of the m68k plan 471 overlay)."""
    L = main_text.split('\n')
    assert len(L) == 515 and L[-1] == '' and L[410] == KP_ZERO and L[418] == KP_COPY and sum('posix_proc_zero' in l for l in L) == 2, 'anchors'
    assert 'm68k' not in main_text and 'sparc' not in main_text and 'plan 88' not in main_text, 'anchors'
    m = ('#ifndef\tsparc\t/* plan %d (SPARC): the SPARC original has no constant template */' % n, '#endif\t/* plan %d (SPARC) */' % n,
         '#if\tsparc\t/* plan %d (SPARC) begin: original _alloc_posix_proc 0xf000eb8c: memset, then p_pid (authored, D024) */' % n,
         '#else\t/* plan %d (SPARC) end */' % n, '#endif\t/* plan %d (SPARC) */' % n)
    N = L[:410] + [m[0], L[410], m[1]] + L[411:418] + [m[2]] + KP_ARM + [m[3], L[418], m[4]] + L[419:]
    assert len(N) == 522 and [i + 1 for i, l in enumerate(N) if ('plan %d (' % n) in l] == KP_POS
    return '\n'.join(N)


def kproc_restore(overlay, main):
    """plan 884: the 07 main file (bytes) when the overlay is exactly kproc_build(main, 884); otherwise None."""
    try:
        built = kproc_build(main.decode('latin1'), 884).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def kproc_number_back(overlay):
    """plan 884: the overlay with plan 884 (SPARC) set back to plan 883 (SPARC); None unless the markers are on exactly the
    KP_POS lines (5 occurrences) and no plan 883 text is present."""
    L = overlay.split(b'\n')
    if [i + 1 for i, l in enumerate(L) if b'plan 884 (' in l] != KP_POS or overlay.count(b'plan 884 (') != 5 or b'plan 883' in overlay:
        return None
    return overlay.replace(b'plan 884 (SPARC)', b'plan 883 (SPARC)')


STAGE_884 = '08_build/runs/tools/m3p884-stage'          # plan 886: the stage the plan 886 stage is checked against
VK = 'src/vm/vm_kern.c'
VK_PROBE = '08_build/runs/tools/m5p885-stage'           # plan 886: the frozen plan 885 probe stage
VK_MAIN_SHA = '93b00d970ac543b52c5bf3def8b8ebea810c077a3b3738a04cfa16af0173a99d'    # plan 886: pinned 07 main file
VK_M68K_SHA = '357a8177421bfc4cb4653d7885f01f95cf415bc564f024e69792b82f8560fbb6'    # plan 886: pinned m68k overlay (tracked, unchanged)
VK_M68K = '07_kernel/v183.34/m68k/' + VK
VK_M68K_TAG = 'plan 460 (m68k)'
VK_MB_OLD = '\tif (map != mb_map && map != swapfs_bit_map && map != swapfs_rem_map)'


def vk_strip(lines, arch, tag):
    """plan 886: lines without the #if arch arms and the tag marker lines (a tag line outside #if/#else/#endif must be in an
    arm)."""
    out, mode = [], None
    for l in lines:
        if tag in l:
            if l.startswith('#if\t' + arch):
                assert mode is None, 'nested'
                mode = 'arm'
            elif l.startswith('#else'):
                assert mode == 'arm', 'else'
                mode = 'keep'
            elif l.startswith('#endif'):
                assert mode in ('arm', 'keep'), 'endif'
                mode = None
            else:
                assert mode == 'arm', 'marked line outside an arm'
            continue
        if mode != 'arm':
            out.append(l)
    assert mode is None, 'open arm'
    return out


def vmkern_build(main_text, m68k_text, n):
    """plan 886: the overlay text with marker plan n (SPARC): the m68k overlay (pinned) with only its plan 460 marker lines
    changed to SPARC, and the kmem_mb_alloc group (#if sparc: if (map != mb_map)) at 07 line 511."""
    import hashlib
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == VK_MAIN_SHA, 'pinned 07 main file'
    assert hashlib.sha256(m68k_text.encode('latin1')).hexdigest() == VK_M68K_SHA, 'pinned m68k overlay'
    L, K = main_text.split('\n'), m68k_text.split('\n')
    assert len(L) == 709 and len(K) == 739 and L[510] == VK_MB_OLD and L.count(VK_MB_OLD) == 1 and vk_strip(K, 'm68k', VK_M68K_TAG) == L, 'anchors'
    assert 'sparc' not in main_text and 'plan 88' not in m68k_text, 'anchors'
    tag = 'plan %d (SPARC)' % n
    N = [(l.replace('#if\tm68k', '#if\tsparc').replace(VK_M68K_TAG, tag).replace('the m68k original', 'the SPARC original') if VK_M68K_TAG in l else l) for l in K]
    assert N.count(VK_MB_OLD) == 1
    i = N.index(VK_MB_OLD)
    N = N[:i] + ['#if\tsparc\t/* %s: the SPARC original checks mb_map only, as NeXTMach mk-108.1/vm/vm_kern.c:454 (no swapfs) */' % tag,
                 '\tif (map != mb_map)', '#else\t/* %s */' % tag, VK_MB_OLD, '#endif\t/* %s */' % tag] + N[i + 1:]
    assert len(N) == 743 and not [l for l in N if 'm68k' in l] and vk_strip(N, 'sparc', tag) == L
    return '\n'.join(N)


def vmkern_restore(overlay, main, m68k):
    """plan 886: the 07 main file (bytes) when the overlay is exactly vmkern_build(main, m68k, 886); otherwise None."""
    try:
        built = vmkern_build(main.decode('latin1'), m68k.decode('latin1'), 886).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


VK_NLINES = 24                                           # plan 886: lines holding the marker (21 of plan 460 + 3 of the mb group)


def vmkern_number_back(overlay):
    """plan 886: the overlay with plan 886 (SPARC) set back to plan 885 (SPARC); None unless exactly VK_NLINES lines hold the
    marker once each and no plan 885 text is present."""
    L = overlay.split(b'\n')
    if sum(b'plan 886 (' in l for l in L) != VK_NLINES or overlay.count(b'plan 886 (') != VK_NLINES or b'plan 885' in overlay:
        return None
    return overlay.replace(b'plan 886 (SPARC)', b'plan 885 (SPARC)')


STAGE_886 = '08_build/runs/tools/m3p886-stage'          # plan 888: the stage the plan 888 stage is checked against
KX = 'src/bsd/kern/kern_exec.c'
KX_PROBE = '08_build/runs/tools/m5p887-stage'           # plan 888: the frozen plan 887 probe stage
KX_MAIN_SHA = 'ce1846035203799622ccbdbfa42ab1e257afcfbca0a29d7700b68c759461b210'    # plan 888: pinned 07 main file
KX_POS = [35, 37, 446, 459, 465, 493, 496, 505]         # plan 888: 1-based overlay lines of the markers
KX_STACK = ['\tif (load_result.unixproc) {',
            '\t\tif (load_result.dynlinker) {',
            '\t\t\tap = ucp - SA(nc + na*NBPW + 5*NBPW);',
            '\t\t\t(void) suword((caddr_t)ap, load_result.mach_header);',
            '\t\t\tu.u_ar0[SP] = ap - WINDOWSIZE;',
            '\t\t\tap += NBPW;',
            '\t\t} else {',
            '\t\t\tap = ucp - SA(nc + na*NBPW + 4*NBPW);',
            '\t\t\tu.u_ar0[SP] = ap - WINDOWSIZE;',
            '\t\t}',
            '\t\tucp = ap + na*NBPW + 3*NBPW;',
            '\t\t(void) suword((caddr_t)ap, na-ne);']
KX_PC = ['\tu.u_ar0[PC] = load_result.entry_point;', '\tu.u_ar0[nPC] = load_result.entry_point + 4;']


def kexec_build(main_text, n):
    """plan 888: the overlay text with marker plan n (SPARC) made from the pinned 07 main file text (the plan 887 e01 marker
    texts with only the plan number): after line 34 the SDK header asm_linkage.h under #if sparc; over lines 443-447 an #if
    sparc arm KX_STACK (07 lines under #else); over lines 475-482 an #if sparc arm KX_PC (07 lines under #else)."""
    import hashlib
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == KX_MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == 724 and L[-1] == '' and L[33] == '#import <machine/reg.h>' and L[441].startswith('\tucp = utask->uu_procp->user_stack;'), 'anchors'
    assert L[442] == '\tif (load_result.unixproc) {' and L[446] == '\t\t(void) suword((caddr_t)ap, na-ne);' and L[447] == '\t\tnc = 0;', 'anchors'
    assert L[473] == '\t}' and L[474].startswith('\tif (load_result.dynlinker) {') and L[481] == '\tu.u_ar0[PC] = load_result.entry_point;\t/* plan 291 */', 'anchors'
    assert 'm68k' not in main_text and 'sparc' not in main_text and 'plan 88' not in main_text, 'anchors'
    tag = 'plan %d (SPARC)' % n
    els, end = '#else\t/* %s */' % tag, '#endif\t/* %s */' % tag
    N = (L[:34] + ['#if\tsparc\t/* %s: SA() and WINDOWSIZE of the SDK header */' % tag, '#import <architecture/sparc/asm_linkage.h>', end]
         + L[34:442]
         + ['#if\tsparc\t/* %s: the SPARC original rounds the argument area with SA(), puts SP a window save area below it and '
            'writes the dyld word inside the unixproc group */' % tag] + KX_STACK + [els] + L[442:447] + [end]
         + L[447:474]
         + ['#if\tsparc\t/* %s: the SPARC original sets PC and nPC; the dyld word is written above */' % tag] + KX_PC + [els] + L[474:482] + [end]
         + L[482:])
    assert len(N) == 747 and [i + 1 for i, l in enumerate(N) if ('plan %d (' % n) in l] == KX_POS and not [l for l in N if 'm68k' in l]
    assert vk_strip(N, 'sparc', tag) == L
    return '\n'.join(N)


def kexec_restore(overlay, main):
    """plan 888: the 07 main file (bytes) when the overlay is exactly kexec_build(main, 888); otherwise None."""
    try:
        built = kexec_build(main.decode('latin1'), 888).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def kexec_number_back(overlay):
    """plan 888: the overlay with plan 888 (SPARC) set back to plan 887 (SPARC); None unless the markers are on exactly the
    KX_POS lines (8 occurrences) and no plan 887 text is present."""
    L = overlay.split(b'\n')
    if [i + 1 for i, l in enumerate(L) if b'plan 888 (' in l] != KX_POS or overlay.count(b'plan 888 (') != 8 or b'plan 887' in overlay:
        return None
    return overlay.replace(b'plan 888 (SPARC)', b'plan 887 (SPARC)')


STAGE_888 = '08_build/runs/tools/m3p888-stage'          # plan 893: the stage the plan 893 stage is checked against
VP = 'src/vm/vnode_pager.c'
VP_PROBE = '08_build/runs/tools/m5p892-stage'           # plan 893: the frozen plan 892 probe stage
VP_COMMON = '07_kernel/v183.34/common/' + VP
VP_COMMON_SHA = 'f803f98cedaccda0c24e49e1a4ef9a89ca80181f770d0198e10c37e515e80292'   # plan 893: pinned (uncommitted earlier work, plan 832)
VP_POS = [1123, 1125, 1127]                             # plan 893: 1-based overlay lines of the markers
VP_OLD = '\tif (mapEntry.offset < pf->pf_hipage || swapfs_enabled)'


def vnpager_build(common_text, n):
    """plan 893: the overlay text with marker plan n (SPARC) made from the pinned common overlay text: line 1123 under #else
    of an #if sparc arm without the swapfs_enabled test (the plan 892 s01 marker texts with only the plan number)."""
    import hashlib
    assert hashlib.sha256(common_text.encode('latin1')).hexdigest() == VP_COMMON_SHA, 'pinned common overlay'
    L = common_text.split('\n')
    assert len(L) == 1330 and L[-1] == '' and L[1122] == VP_OLD and L.count(VP_OLD) == 1, 'anchors'
    assert L[162] == 'extern int\tswapfs_enabled;\t\t/* plan 242 */' and L[1187] == '#if\t!m68k && !sparc\t/* plan 832 (183.34) */', 'anchors'
    assert [i + 1 for i, l in enumerate(L) if 'sparc' in l or 'm68k' in l] == [1188] and 'plan 89' not in common_text, 'anchors'
    tag = 'plan %d (SPARC)' % n
    N = (L[:1122] + ['#if\tsparc\t/* %s: the SPARC original has no swapfs_enabled test (no swapfs symbol or object in the SPARC original) */' % tag,
                     '\tif (mapEntry.offset < pf->pf_hipage)', '#else\t/* %s */' % tag, VP_OLD, '#endif\t/* %s */' % tag] + L[1123:])
    assert len(N) == 1334 and [i + 1 for i, l in enumerate(N) if ('plan %d (' % n) in l] == VP_POS
    assert vk_strip(N, 'sparc', tag) == L
    return '\n'.join(N)


def vnpager_restore(overlay, common):
    """plan 893: the common overlay file (bytes) when the overlay is exactly vnpager_build(common, 893); otherwise None."""
    try:
        built = vnpager_build(common.decode('latin1'), 893).encode('latin1')
    except AssertionError:
        return None
    return common if overlay == built else None


def vnpager_number_back(overlay):
    """plan 893: the overlay with plan 893 (SPARC) set back to plan 892 (SPARC); None unless the markers are on exactly the
    VP_POS lines (3 occurrences) and no plan 892 text is present."""
    L = overlay.split(b'\n')
    if [i + 1 for i, l in enumerate(L) if b'plan 893 (' in l] != VP_POS or overlay.count(b'plan 893 (') != 3 or b'plan 892' in overlay:
        return None
    return overlay.replace(b'plan 893 (SPARC)', b'plan 892 (SPARC)')


STAGE_893 = '08_build/runs/tools/m3p893-stage'          # plan 896: the stage the plan 896 stage is checked against
KF = 'src/bsd/kern/kern_fork.c'
KF_PROBE = '08_build/runs/tools/m5p895-g01-stage'       # plan 896: the frozen plan 895 g01 probe stage
KF_MAIN_SHA = 'a7ecd42c2ea19ceb93548f3b1d7cabd10ee07c163987348542df510b77905ecb'    # plan 896: pinned 07 main file
KF_POS = [196, 201, 203, 277, 282, 285]                 # plan 896: 1-based overlay lines of the markers
KF_NEWPROC = ['\tstruct posix_proc *pp;', '', '\tpp = alloc_posix_proc();', '\treturn (cloneproc(u.u_procp, isvfork, pp));']
KF_GOTO = ['\tif (!insert_posix_proc(pp, mpid)) {', '\t\tmpid++;', '\t\tgoto retry;', '\t}']


def kfork_build(main_text, n):
    """plan 896: the overlay text with marker plan n (SPARC) made from the pinned 07 main file text (the plan 895 g01 marker
    texts with only the plan number): over line 196 an #if sparc arm KF_NEWPROC, over lines 270-271 an #if sparc arm KF_GOTO
    (07 lines under #else)."""
    import hashlib
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == KF_MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == 525 and L[-1] == '' and L[191] == 'thread_t newproc(isvfork)' and L[194] == '#if\tPOSIX_KERN', 'anchors'
    assert L[195] == '\treturn (cloneproc(u.u_procp, isvfork, alloc_posix_proc()));\t/* plan 202 */' and L[196] == '#else\tPOSIX_KERN', 'anchors'
    assert L[232] == 'newpid:' and L[267] == '#if\tPOSIX_KERN' and L[269] == '\tif (!insert_posix_proc(pp, mpid))' and L[270] == '\t\tgoto newpid;', 'anchors'
    assert L[271] == '#endif\tPOSIX_KERN' and [i + 1 for i, l in enumerate(L) if 'newpid' in l] == [233, 271], 'anchors'
    assert [i + 1 for i, l in enumerate(L) if 'alloc_posix_proc' in l] == [92, 117, 196] and [i + 1 for i, l in enumerate(L) if 'm68k' in l] == [516], 'anchors'
    assert 'sparc' not in main_text and 'plan 89' not in main_text, 'anchors'
    tag = 'plan %d (SPARC)' % n
    els, end = '#else\t/* %s */' % tag, '#endif\t/* %s */' % tag
    N = (L[:195] + ['#if\tsparc\t/* %s: the SPARC original calls alloc_posix_proc before it reads u.u_procp */' % tag] + KF_NEWPROC
         + [els, L[195], end] + L[196:269]
         + ['#if\tsparc\t/* %s: the SPARC original increments mpid here and branches to retry (no branch back to newpid) */' % tag] + KF_GOTO
         + [els] + L[269:271] + [end] + L[271:])
    assert len(N) == 539 and [i + 1 for i, l in enumerate(N) if ('plan %d (' % n) in l] == KF_POS and [l for l in N if 'm68k' in l] == [L[515]]
    assert vk_strip(N, 'sparc', tag) == L
    return '\n'.join(N)


def kfork_restore(overlay, main):
    """plan 896: the 07 main file (bytes) when the overlay is exactly kfork_build(main, 896); otherwise None."""
    try:
        built = kfork_build(main.decode('latin1'), 896).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def kfork_number_back(overlay):
    """plan 896: the overlay with plan 896 (SPARC) set back to plan 895 (SPARC); None unless the markers are on exactly the
    KF_POS lines (6 occurrences) and no plan 895 text is present."""
    L = overlay.split(b'\n')
    if [i + 1 for i, l in enumerate(L) if b'plan 896 (' in l] != KF_POS or overlay.count(b'plan 896 (') != 6 or b'plan 895' in overlay:
        return None
    return overlay.replace(b'plan 896 (SPARC)', b'plan 895 (SPARC)')


STAGE_896 = '08_build/runs/tools/m3p896-stage'          # plan 899: the stage the plan 899 stage is checked against
LK = 'src/bsd/ufs/ufs_lockf.c'
LK_PROBE = '08_build/runs/tools/m5p898-n01-stage'       # plan 899: the frozen plan 898 n01 probe stage
LK_MAIN_SHA = '1f5346c1becf7cb753fd5a92ac102f3db0f792404bd84c84a125927dc80d9e1c'    # plan 899: pinned 07 main file
LK_POS = [133, 157, 180]                                 # plan 899: 1-based overlay lines of the markers
LK_ARM = ['\tregister struct lf_svnode **hp, **svpp, *svp, *nsvp;', '',
          '\thp = &lf_svnode_hash[LF_SVNODE_HASH((int)vp)];', '\tfor (svpp = hp; *svpp; svpp = &svp->lf_next) {', '\t\tsvp = *svpp;',
          '\t\tif (vp == svp->lf_vnodep) {', '\t\t\tif (svpp == hp)', '\t\t\t\tgoto out;', '\t\t\t*svpp = svp->lf_next;\t/* move it to the front */',
          '\t\t\tsvp->lf_next = *hp;', '\t\t\t*hp = svp;', '\t\t\tgoto out;', '\t\t}', '\t}',
          '\tnsvp = (struct lf_svnode *)kalloc(sizeof (struct lf_svnode));', '\tnsvp->lf_vnodep = vp;', '\tnsvp->lf_lockfp = NOLOCKF;',
          '\tnsvp->lf_refcnt = 0;', '\tvp->v_count++;', '\tnsvp->lf_next = *hp;', '\t*hp = nsvp;', 'out:', '\treturn (*hp);']


def lockf_build(main_text, n):
    """plan 899: the overlay text with marker plan n (SPARC) made from the pinned 07 main file text (the plan 898 n01 marker
    texts with only the plan number): over lines 133-154 (the body of lf_get_svnode) an #if sparc arm LK_ARM (07 lines under #else)."""
    import hashlib
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == LK_MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == 660 and L[-1] == '' and L[128] == 'static struct lf_svnode *' and L[129] == 'lf_get_svnode(vp)', 'anchors'
    assert L[132] == '\tregister struct lf_svnode **hp, **svpp, *svp;' and L[137] == '\t\tif (svp->lf_vnodep == vp) {' and L[141] == '\t\t\tgoto link;', 'anchors'
    assert L[144] == '\tsvp = (struct lf_svnode *)kalloc(sizeof (struct lf_svnode));' and L[149] == 'link:' and L[152:155] == ['out:', '\treturn (*hp);', '}'], 'anchors'
    assert [i + 1 for i, l in enumerate(L) if re.match(r'^\w+:', l) or 'goto ' in l] == [140, 142, 150, 153], 'anchors'
    assert 'sparc' not in main_text and 'm68k' not in main_text and 'plan 89' not in main_text, 'anchors'
    tag = 'plan %d (SPARC)' % n
    N = (L[:132] + ['#if\tsparc\t/* %s: the SPARC original compares vp first, links the moved shadow vnode in place and takes the new one in '
                    'its own variable */' % tag] + LK_ARM + ['#else\t/* %s */' % tag] + L[132:154] + ['#endif\t/* %s */' % tag] + L[154:])
    assert len(N) == 686 and [i + 1 for i, l in enumerate(N) if ('plan %d (' % n) in l] == LK_POS and not [l for l in N if 'm68k' in l]
    assert vk_strip(N, 'sparc', tag) == L
    return '\n'.join(N)


def lockf_restore(overlay, main):
    """plan 899: the 07 main file (bytes) when the overlay is exactly lockf_build(main, 899); otherwise None."""
    try:
        built = lockf_build(main.decode('latin1'), 899).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def lockf_number_back(overlay):
    """plan 899: the overlay with plan 899 (SPARC) set back to plan 898 (SPARC); None unless the markers are on exactly the
    LK_POS lines (3 occurrences) and no plan 898 text is present."""
    L = overlay.split(b'\n')
    if [i + 1 for i, l in enumerate(L) if b'plan 899 (' in l] != LK_POS or overlay.count(b'plan 899 (') != 3 or b'plan 898' in overlay:
        return None
    return overlay.replace(b'plan 899 (SPARC)', b'plan 898 (SPARC)')


STAGE_899 = '08_build/runs/tools/m3p899-stage'          # plan 901: the stage the plan 901 stage is checked against
VF = 'src/bsd/kern/vfs.c'
VF_PROBE = '08_build/runs/tools/m5p900-v01-stage'       # plan 901: the frozen plan 900 v01 probe stage
VF_MAIN_SHA = '7afe6b73f9ca3d4c4c52c908e9525d3da29f0c8fe39ab41f6b6f80c012287980'    # plan 901: pinned 07 main file
VF_NEXTMACH = '01_resources/upstream/nextmach/mk-108.1/bsd/vfs.c'
VF_POS = [145, 159, 174]                                 # plan 901: 1-based overlay lines of the markers
VF_FIRST = ['\t\tif ((vp->v_flag & VROOT) && !(uap->flags & M_REMOUNT)) {', '\t\t\tVN_RELE(vp);', '\t\t\tu.u_error = EBUSY;', '\t\t\treturn;', '\t\t}']
VF_COND = '\t\tif (!(vp->v_flag & VROOT) || !(uap->flags & M_REMOUNT)) {'


def vfs_build(main_text, nextmach_text, n):
    """plan 901: the overlay text with marker plan n (SPARC) made from the pinned 07 main file text (the plan 900 v01 marker texts
    with only the plan number): over lines 145-158 an #if sparc arm: NeXTMach mk-108.1/bsd/vfs.c:144-148, VF_COND and 07 lines
    152-158 (07 lines under #else)."""
    import hashlib
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == VF_MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == 1075 and L[-1] == '' and L[143] == '\t\t */' and L[158] == '\t} else {', 'anchors'
    assert L[144] == '\t\tif (vp->v_flag & VROOT) {\t/* plan 164 (authored; original bytes) */' and L[150] == '\t\t} else {', 'anchors'
    assert L[151] == '\t\t\terror = VOP_ACCESS(vp, VWRITE, u.u_cred);' and L[157] == '\t\t}' and L.count(L[144]) == 1, 'anchors'
    assert 'sparc' not in main_text and 'm68k' not in main_text and 'plan 90' not in main_text and 'plan 89' not in main_text, 'anchors'
    assert nextmach_text.split('\n')[143:148] == VF_FIRST, 'NeXTMach 144-148'
    tag = 'plan %d (SPARC)' % n
    N = (L[:144] + ['#if\tsparc\t/* %s: the SPARC original does the NeXTMach VROOT test, then tests again whether the access check is needed */' % tag]
         + VF_FIRST + [VF_COND] + L[151:158] + ['#else\t/* %s */' % tag] + L[144:158] + ['#endif\t/* %s */' % tag] + L[158:])
    assert len(N) == 1091 and [i + 1 for i, l in enumerate(N) if ('plan %d (' % n) in l] == VF_POS and not [l for l in N if 'm68k' in l]
    assert vk_strip(N, 'sparc', tag) == L
    return '\n'.join(N)


def vfs_restore(overlay, main, nextmach):
    """plan 901: the 07 main file (bytes) when the overlay is exactly vfs_build(main, nextmach, 901); otherwise None."""
    try:
        built = vfs_build(main.decode('latin1'), nextmach.decode('latin1'), 901).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def vfs_number_back(overlay):
    """plan 901: the overlay with plan 901 (SPARC) set back to plan 900 (SPARC); None unless the markers are on exactly the
    VF_POS lines (3 occurrences) and no plan 900 text is present."""
    L = overlay.split(b'\n')
    if [i + 1 for i, l in enumerate(L) if b'plan 901 (' in l] != VF_POS or overlay.count(b'plan 901 (') != 3 or b'plan 900' in overlay:
        return None
    return overlay.replace(b'plan 901 (SPARC)', b'plan 900 (SPARC)')


STAGE_901 = '08_build/runs/tools/m3p901-stage'          # plan 904: the stage the plan 904 stage is checked against
ML = 'src/kern/mach_loader.c'
ML_PROBE = '08_build/runs/tools/m5p903-sparc/d02/src'   # plan 904: the frozen plan 903 d02 probe stage (no arms)
ML_MAIN_SHA = 'a44b9004769ef0691c373f94f3d3f8a7177239806a4b5f5491d4e3f3daec5fb0'    # plan 904: pinned 07 main file
ML_POS = [725, 727, 771, 784, 796]                       # plan 904: 1-based overlay lines of the markers
ML_LK = '\tif (lookupname(path, UIO_SYSSPACE, FOLLOW_LINK,'
ML_OLD = ['\t\t*mach_header = header.mach_header;', '\t\t*file_offset = fat_arch.offset;', '\t\t*macho_size = fat_arch.size;', '\t} else {',
          '\t\t*mach_header = header.mach_header;', '\t\t*file_offset = 0;', '\t\t*macho_size = vp->vm_info->vnode_size;', '\t}', '',
          '\t*vpp = vp;', '\treturn(LOAD_SUCCESS);']
ML_NEW = ['\t\t*mach_header = header.mach_header;', '\t\t*file_offset = fat_arch.offset;', '\t\t*macho_size = fat_arch.size;', '\t\t*vpp = vp;',
          '\t\treturn(error);', '\t} else {', '\t\t*mach_header = header.mach_header;', '\t\t*file_offset = 0;',
          '\t\t*macho_size = vp->vm_info->vnode_size;', '\t\t*vpp = vp;', '\t\treturn(error);', '\t}']


def ml_marks(n):
    """plan 904: the five marker lines with plan n (SPARC), in overlay order."""
    tag = 'plan %d (SPARC)' % n
    return ['#if\tsparc\t/* %s: the SPARC original initializes error (clr %%l1) */' % tag, '#endif\t/* %s */' % tag,
            '#if\tsparc\t/* %s: the SPARC original ends each branch with its own *vpp = vp; return(error) */' % tag,
            '#else\t/* %s */' % tag, '#endif\t/* %s */' % tag]


def ml_build(main_text, n):
    """plan 904: the overlay text with marker plan n (SPARC) made from the pinned 07 main file text: an #if sparc arm (no #else)
    with error = LOAD_SUCCESS; before line 725, and over lines 768-778 an #if sparc arm with the plan 903 d02 lines (07 lines
    under #else)."""
    import hashlib
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == ML_MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == 784 and L[-1] == '' and L[718] == '\tint\t\t\terror;' and L[724] == ML_LK and L[767:778] == ML_OLD and L[779] == 'bad:', 'anchors'
    assert L.count(ML_LK) == 1 and sum(L[i:i + 11] == ML_OLD for i in range(len(L))) == 1, 'anchors'
    assert 'sparc' not in main_text and 'm68k' not in main_text and 'plan 90' not in main_text, 'anchors'
    m = ml_marks(n)
    N = L[:724] + [m[0], '\terror = LOAD_SUCCESS;', m[1]] + L[724:767] + [m[2]] + ML_NEW + [m[3]] + L[767:778] + [m[4]] + L[778:]
    assert len(N) == 802 and [i + 1 for i, l in enumerate(N) if ('plan %d (' % n) in l] == ML_POS and not [l for l in N if 'm68k' in l]
    assert vk_strip(N, 'sparc', 'plan %d (SPARC)' % n) == L
    return '\n'.join(N)


def ml_restore(overlay, main):
    """plan 904: the 07 main file (bytes) when the overlay is exactly ml_build(main, 904); otherwise None."""
    try:
        built = ml_build(main.decode('latin1'), 904).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def ml_sparc_view(overlay):
    """plan 904: the SPARC side of the overlay (the arms kept, the #else side and the five marker lines dropped); None unless
    the five marker lines are exactly ml_marks(904) on the ML_POS lines and no other line holds plan 904."""
    L = overlay.split(b'\n')
    if ([i + 1 for i, l in enumerate(L) if b'plan 904 (' in l] != ML_POS or overlay.count(b'plan 904 (') != 5
            or [L[k - 1] for k in ML_POS] != [x.encode('latin1') for x in ml_marks(904)]):
        return None
    mode, out = None, []
    for i, l in enumerate(L, 1):
        if i in ML_POS:
            mode = {725: 'arm', 727: None, 771: 'arm', 784: 'else', 796: None}[i]
            continue
        if mode != 'else':
            out.append(l)
    return b'\n'.join(out)


STAGE_904 = '08_build/runs/tools/m3p904-stage'          # plan 906: the stage the plan 906 stage is checked against
KM = 'src/ipc/ipc_kmsg.c'
KM_PROBE = '08_build/runs/tools/m5p905-sparc/e01/src'   # plan 906: the frozen plan 905 e01 probe stage (no new SPARC arms)
KM_MAIN_SHA = 'a6fa1bf8c3792761978d6f5c34cd6d50d61e63dd576a8e4320106a8eabd616d2'    # plan 906: pinned 07 main file
KM_POS = [1435, 1437, 1441, 1455, 1458, 1463]            # plan 906: 1-based overlay lines of the markers
KM_IF269 = '#if\t!MACH_OLD_VM_COPY\t/* plan 269 */'
KM_DECL = '\tboolean_t use_page_lists, steal_pages;'
KM_UL = '\tuse_page_lists = ipc_kobject_vm_page_list(ip_kotype((ipc_port_t)dest));'
KM_SP = '\tsteal_pages = ipc_kobject_vm_page_steal(ip_kotype((ipc_port_t)dest));'


def km_marks(n):
    """plan 906: the six marker lines with plan n (SPARC), in overlay order."""
    tag = 'plan %d (SPARC)' % n
    i = '#if\tsparc\t/* %s: D226 candidate (plan 905 e01): the Mach4 use_page_lists / steal_pages lines kept (dead with MACH_OLD_VM_COPY 1) */' % tag
    return [i, '#else\t/* %s */' % tag, '#endif\t/* %s */' % tag, i, '#else\t/* %s */' % tag, '#endif\t/* %s */' % tag]


def km_build(main_text, n):
    """plan 906: the overlay text with marker plan n (SPARC) made from the pinned 07 main file text: over lines 1435-1437 and
    1451-1454 (the plan 269 #if !MACH_OLD_VM_COPY groups of ipc_kmsg_copyin) an #if sparc arm with the Mach4 lines without
    the directives (07 lines under #else)."""
    import hashlib
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == KM_MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == 3660 and L[-1] == '' and L[1433] == '\tboolean_t complex;' and L[1434:1437] == [KM_IF269, KM_DECL, '#endif'], 'anchors'
    assert L[1448] == '\tdest = (ipc_object_t) kmsg->ikm_header.msgh_remote_port;' and L[1450:1454] == [KM_IF269, KM_UL, KM_SP, '#endif'], 'anchors'
    assert 'sparc' not in main_text and 'plan 90' not in main_text, 'anchors'
    m = km_marks(n)
    N = L[:1434] + [m[0], KM_DECL, m[1]] + L[1434:1437] + [m[2]] + L[1437:1450] + [m[3], KM_UL, KM_SP, m[4]] + L[1450:1454] + [m[5]] + L[1454:]
    assert len(N) == 3669 and [i + 1 for i, l in enumerate(N) if ('plan %d (' % n) in l] == KM_POS
    assert vk_strip(N, 'sparc', 'plan %d (SPARC)' % n) == L
    return '\n'.join(N)


def km_restore(overlay, main):
    """plan 906: the 07 main file (bytes) when the overlay is exactly km_build(main, 906); otherwise None."""
    try:
        built = km_build(main.decode('latin1'), 906).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def km_sparc_view(overlay):
    """plan 906: the SPARC side of the overlay (the arms kept, the #else side and the six marker lines dropped); None unless
    the six marker lines are exactly km_marks(906) on the KM_POS lines and no other line holds plan 906."""
    L = overlay.split(b'\n')
    if ([i + 1 for i, l in enumerate(L) if b'plan 906 (' in l] != KM_POS or overlay.count(b'plan 906 (') != 6
            or [L[k - 1] for k in KM_POS] != [x.encode('latin1') for x in km_marks(906)]):
        return None
    mode, out = None, []
    for i, l in enumerate(L, 1):
        if i in KM_POS:
            mode = {1435: 'arm', 1437: 'else', 1441: None, 1455: 'arm', 1458: 'else', 1463: None}[i]
            continue
        if mode != 'else':
            out.append(l)
    return b'\n'.join(out)


STAGE_906 = '08_build/runs/tools/m3p906-stage'          # plan 908: the stage the plan 908 stage is checked against
KE = 'src/bsd/kern/kern_exit.c'
KE_PROBE = '08_build/runs/tools/m5p907-sparc/f01/src'   # plan 908: the frozen plan 907 f01 probe stage (one-line form)
KE_COMMON = '07_kernel/v183.34/common/' + KE
KE_COMMON_SHA = 'b82c106bb47bb8847b7ed4aded0fdc3a8143b1047bad29aa9ae2560153adfe6f'   # plan 908: pinned (uncommitted earlier work, plan 822)
KE_POS = [616, 619, 621]                                 # plan 908: 1-based overlay lines of the markers
KE_OLD = '\tint f, status;'
KE_NEW = ['\tregister int f;', '\tint status;']
KE_PROBE_LINE = '\tregister int f; int status;'


def ke_marks(n):
    """plan 908: the three marker lines with plan n (SPARC), in overlay order."""
    tag = 'plan %d (SPARC)' % n
    return ['#if\tsparc\t/* %s: D227 candidate (plan 907 f01): f declared register */' % tag, '#else\t/* %s */' % tag, '#endif\t/* %s */' % tag]


def ke_build(common_text, n):
    """plan 908: the overlay text with marker plan n (SPARC) made from the pinned common overlay text: line 616 of waitpgrp
    under #else of an #if sparc arm with register int f; / int status;."""
    import hashlib
    assert hashlib.sha256(common_text.encode('latin1')).hexdigest() == KE_COMMON_SHA, 'pinned common overlay'
    L = common_text.split('\n')
    assert len(L) == 756 and L[-1] == '' and L[606] == 'waitpgrp()' and L[615] == KE_OLD and L.count(KE_OLD) == 1, 'anchors'
    assert [i + 1 for i, l in enumerate(L) if 'sparc' in l or 'm68k' in l] == [733] and 'plan 90' not in common_text, 'anchors'
    m = ke_marks(n)
    N = L[:615] + [m[0]] + KE_NEW + [m[1], KE_OLD, m[2]] + L[616:]
    assert len(N) == 761 and [i + 1 for i, l in enumerate(N) if ('plan %d (' % n) in l] == KE_POS
    assert vk_strip(N, 'sparc', 'plan %d (SPARC)' % n) == L
    return '\n'.join(N)


def ke_restore(overlay, common):
    """plan 908: the common overlay file (bytes) when the overlay is exactly ke_build(common, 908); otherwise None."""
    try:
        built = ke_build(common.decode('latin1'), 908).encode('latin1')
    except AssertionError:
        return None
    return common if overlay == built else None


def ke_sparc_view(overlay):
    """plan 908: the SPARC side of the overlay (the arm kept, the #else side and the three marker lines dropped); None unless
    the three marker lines are exactly ke_marks(908) on the KE_POS lines and no other line holds plan 908."""
    L = overlay.split(b'\n')
    if ([i + 1 for i, l in enumerate(L) if b'plan 908 (' in l] != KE_POS or overlay.count(b'plan 908 (') != 3
            or [L[k - 1] for k in KE_POS] != [x.encode('latin1') for x in ke_marks(908)]):
        return None
    mode, out = None, []
    for i, l in enumerate(L, 1):
        if i in KE_POS:
            mode = {616: 'arm', 619: 'else', 621: None}[i]
            continue
        if mode != 'else':
            out.append(l)
    return b'\n'.join(out)


def ke_probe_split(probe):
    """plan 908: the plan 907 f01 probe stage file with its line 616 (exactly KE_PROBE_LINE) split into KE_NEW; None otherwise."""
    L = probe.split(b'\n')
    if len(L) != 756 or L[615] != KE_PROBE_LINE.encode('latin1') or L.count(KE_PROBE_LINE.encode('latin1')) != 1:
        return None
    return b'\n'.join(L[:615] + [x.encode('latin1') for x in KE_NEW] + L[616:])


STAGE_908 = '08_build/runs/tools/m3p908-stage'          # plan 910: the stage the plan 910 stage is checked against
DL = 'src/driverkit/disk_label.c'
DL_PROBE = '08_build/runs/tools/m5p909-b01-stage'       # plan 910: the frozen plan 909 b01 probe stage (plan 909 arm)
DL_MAIN_SHA = '09ec0f0e9a1dd64fb08f741aedf67aebc86535de5439ce0559c5aac4d15de42b'    # plan 910: pinned 07 main file
DL_POS = [11, 17, 30, 63, 92]                            # plan 910: 1-based overlay lines of the markers
DL_ARM = ['static __inline__ void get_short(const char *src, char *dest)', '{', '\tdest[0] = src[0];', '\tdest[1] = src[1];', '}', '',
          'static __inline__ void get_word(const char *src, char *dest)', '{', '\tdest[0] = src[0];', '\tdest[1] = src[1];', '\tdest[2] = src[2];',
          '\tdest[3] = src[3];', '}', '', 'static __inline__ void put_char(const char *src, char *dest)', '{', '\t*dest = *src;', '}', '',
          'static __inline__ void put_short(const char *src, char *dest)', '{', '\tdest[0] = src[0];', '\tdest[1] = src[1];', '}', '',
          'static __inline__ void put_word(const char *src, char *dest)', '{', '\tdest[0] = src[0];', '\tdest[1] = src[1];', '\tdest[2] = src[2];',
          '\tdest[3] = src[3];', '}']
DL_NOTE = ['/*', ' * SPARC (plan 910, D228): the byte helpers under #if sparc below are nearly the',
           ' * same as Darwin 0.1 driverkit-1/libDriver/ppc/disk_label.c (byte copies, no',
           ' * swap), every instruction checked against the SPARC original bytes (plan 909).', ' */']


def dl_head(n):
    """plan 910: the seven lines of the comment-only head arm with marker plan n (SPARC)."""
    tag = 'plan %d (SPARC)' % n
    return ['#if\tsparc\t/* %s: the file head note for the SPARC arm below (D030) */' % tag] + DL_NOTE + ['#endif\t/* %s */' % tag]


def dl_marks(n):
    """plan 910: the three marker lines of the helper arm with plan n (SPARC) (the plan 909 b01 marker texts)."""
    tag = 'plan %d (SPARC)' % n
    return ['#if\tsparc\t/* %s: the SPARC original copies the packed fields byte by byte (no swap; Darwin 0.1 ppc form) */' % tag,
            '#else\t/* %s */' % tag, '#endif\t/* %s */' % tag]


def dl_build(main_text, n):
    """plan 910: the overlay text with marker plan n (SPARC) made from the pinned 07 main file text: the head arm after line 10
    and, over lines 23-50, the plan 909 b01 helper arm (07 lines under #else)."""
    import hashlib
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == DL_MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == 231 and L[-1] == '' and L[9] == ' */' and L[10] == '' and L[21] == '' and L[49] == '}' and L[50] == '', 'anchors'
    assert L[22] == 'static __inline__ void get_short(const char *src, char *dest)' and L[45] == 'static __inline__ void put_word(const char *src, char *dest)', 'anchors'
    assert 'sparc' not in main_text and 'plan 90' not in main_text and 'plan 91' not in main_text, 'anchors'
    m = dl_marks(n)
    N = L[:10] + dl_head(n) + L[10:22] + [m[0]] + DL_ARM + [m[1]] + L[22:50] + [m[2]] + L[50:]
    assert len(N) == 273 and [i + 1 for i, l in enumerate(N) if ('plan %d (' % n) in l] == DL_POS
    assert vk_strip(N, 'sparc', 'plan %d (SPARC)' % n) == L
    return '\n'.join(N)


def dl_restore(overlay, main):
    """plan 910: the 07 main file (bytes) when the overlay is exactly dl_build(main, 910); otherwise None."""
    try:
        built = dl_build(main.decode('latin1'), 910).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def dl_number_back(overlay):
    """plan 910: the overlay with its head arm removed and plan 910 (SPARC) set back to plan 909 (SPARC); None unless the five
    markers are on exactly the DL_POS lines and the seven head-arm lines are exactly dl_head(910).  The plan 909 check comes
    after the head arm is removed (its note mentions plan 909)."""
    L = overlay.split(b'\n')
    if [i + 1 for i, l in enumerate(L) if b'plan 910 (' in l] != DL_POS or overlay.count(b'plan 910 (') != 5:
        return None
    if L[10:17] != [x.encode('latin1') for x in dl_head(910)] or [L[k - 1] for k in DL_POS[2:]] != [x.encode('latin1') for x in dl_marks(910)]:
        return None
    rest = b'\n'.join(L[:10] + L[17:])
    if b'plan 909' in rest:
        return None
    return rest.replace(b'plan 910 (SPARC)', b'plan 909 (SPARC)')


STAGE_910 = '08_build/runs/tools/m3p910-stage'          # plan 912: the stage the plan 912 stage is checked against
VT = 'src/bsd/net/if_vtrip.c'
VT_PROBE = '08_build/runs/tools/m5p911-t01-stage'       # plan 912: the frozen plan 911 t01 probe stage
VT_MAIN_SHA = 'a860dd46c9c12406b2f723be4e7889b80e45a58f6e5b5aef73a0e46fca1e0d5a'    # plan 912: pinned 07 main file
VT_POS = [162, 216, 299, 301, 303, 308, 313, 315, 353, 354, 408]    # plan 912: 1-based overlay lines of the markers
VT_CMP = ('\tif (vp->vunit != unit) {', '\tif (unit != vp->vunit) {')
VT_MTU_OLD = '\tvmtu = vp->vmtu ? vp->vmtu : vtrip_mtu;'
VT_MTU = ['\tif (vp->vmtu)', '\t\tvmtu = vp->vmtu;', '\telse', '\t\tvmtu = vtrip_mtu;']


def vt_marks(n):
    """plan 912: the eleven marker lines with plan n (SPARC), in overlay order (the plan 911 t01 marker texts)."""
    tag = 'plan %d (SPARC)' % n
    E, F = '#else\t/* %s */' % tag, '#endif\t/* %s */' % tag
    return ['#if\tsparc\t/* %s: the SPARC original defines vtrip_control and vtrip_getbuf before vtrip_input */' % tag, F,
            '#if\tsparc\t/* %s: the SPARC original compares unit first */' % tag, E, F,
            '#if\tsparc\t/* %s: the SPARC original chooses vmtu with an if/else */' % tag, E, F,
            '#if\tsparc\t/* %s: vtrip_control and vtrip_getbuf are defined before vtrip_input */' % tag, E, F]


def vt_build(main_text, n):
    """plan 912: the overlay text with marker plan n (SPARC) made from the pinned 07 main file text: 07 lines 288-339 (the
    vtrip_control and vtrip_getbuf definitions) and a blank line in an #if sparc arm before line 162; the old place (lines
    287-339) under #else of an empty #if sparc arm; line 244 and line 249 under #else of #if sparc arms (plan 911 t01)."""
    import hashlib
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == VT_MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == 420 and L[-1] == '' and 'sparc' not in main_text and 'plan 91' not in main_text, 'anchors'
    assert L[160] == '' and L[161] == 'static int' and L[162] == 'vtrip_input(' and L[243] == VT_CMP[0] and L[248] == VT_MTU_OLD, 'anchors'
    assert L.count(VT_CMP[0]) == 1 and L.count(VT_MTU_OLD) == 1, 'anchors'
    assert L[286] == '' and L[287] == 'static int' and L[288] == 'vtrip_control(' and L[322] == 'vtrip_getbuf(' and L[338] == '}' and L[339] == '', 'anchors'
    m = vt_marks(n)
    N = (L[:161] + [m[0]] + L[287:339] + ['', m[1]] + L[161:243] + [m[2], VT_CMP[1], m[3], VT_CMP[0], m[4]] + L[244:248]
         + [m[5]] + VT_MTU + [m[6], VT_MTU_OLD, m[7]] + L[249:286] + [m[8], m[9]] + L[286:339] + [m[10]] + L[339:])
    assert len(N) == 489 and [i + 1 for i, l in enumerate(N) if ('plan %d (' % n) in l] == VT_POS and [N[k - 1] for k in VT_POS] == m
    assert vk_strip(N, 'sparc', 'plan %d (SPARC)' % n) == L
    return '\n'.join(N)


def vt_restore(overlay, main):
    """plan 912: the 07 main file (bytes) when the overlay is exactly vt_build(main, 912); otherwise None."""
    try:
        built = vt_build(main.decode('latin1'), 912).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def vt_number_back(overlay):
    """plan 912: the overlay with plan 912 (SPARC) set back to plan 911 (SPARC); None unless the eleven markers are exactly
    vt_marks(912) on the VT_POS lines, no other line holds plan 912 and no text holds plan 911."""
    L = overlay.split(b'\n')
    if ([i + 1 for i, l in enumerate(L) if b'plan 912 (' in l] != VT_POS or overlay.count(b'plan 912 (') != 11
            or [L[k - 1] for k in VT_POS] != [x.encode('latin1') for x in vt_marks(912)] or b'plan 911' in overlay):
        return None
    return overlay.replace(b'plan 912 (SPARC)', b'plan 911 (SPARC)')


STAGE_912 = '08_build/runs/tools/m3p912-stage'          # plan 915: the stage the plan 915 stage is checked against
TT = 'src/bsd/kern/tty.c'
TT_PROBE = '08_build/runs/tools/m5p914-e01-stage'       # plan 915: the frozen plan 914 e01 probe stage
TT_COMMON = '07_kernel/v183.34/common/' + TT
TT_COMMON_SHA = 'e4c9199d865b3f72c2a64744cca4df991aed8693d895a85802794a4163ce79c3'   # plan 915: pinned common overlay file (plan 824)
TT_POS = [975, 977, 979, 1072, 1074, 1076, 1129, 1131, 1133, 1206, 1212, 1214, 1302, 1303, 1305, 1712, 1764, 1812, 2039, 2041, 2043]
TT_CCEQ = ('#define\tCCEQ(v, c)\t((u_char)(c) != 0377 && (char)(c) == (char)(v))', '#define\tCCEQ(v, c)\t((u_char)(c) != 0377 && (u_char)(c) == (u_char)(v))')
TT_STOP = ('\t\t     ((u_char)tp->t_stopc != 0377 && tp->t_startc == tp->t_stopc)))\t/* plan 488 (D101): unsigned test */', '\t\t     CCEQ(tp->t_startc, tp->t_stopc)))')
TT_NOTSP = ('\t\tgoto notspecial;', ['\t{', '\t\tif (t_flags&(RAW|CBREAK))', '\t\t\tgoto cbreak;', '\t\tgoto putit;', '\t}'])
TT_WRITE = ('\t\t\t\tif (ttyoutput(c, tp) >= 0) {\t/* plan 245 */', '\t\t\t\twhile ((c = ttyoutput(c, tp)) >= 0) {')   # the second: NeXTMach mk-108.1 bsd/tty.c:1630


def tt_marks(n):
    """plan 915: the 21 marker lines with plan n (SPARC), in overlay order (the plan 914 e01 marker texts)."""
    tag = 'plan %d (SPARC)' % n
    E, F = '#else\t/* %s */' % tag, '#endif\t/* %s */' % tag
    I = lambda s: '#if\tsparc\t/* %s: %s */' % (tag, s)
    s = I('the SPARC original tests t_stopc first, unsigned')
    return ([I('the SPARC original compares the special characters as unsigned bytes'), E, F, s, E, F, s, E, F,
             I('the SPARC original has the notspecial lines here'), E, F, I('no notspecial label in the SPARC original'), E, F,
             I('the SPARC original keeps the remaining time in its own variable'), E, F,
             I('the SPARC original assigns the ttyoutput result to c'), E, F])


def tt_read_arm(blk):
    """plan 915: the SPARC text of common lines 1689-1735 (blk, 47 lines): the remaining time in slp, line 1707 as c_cc > lastcc."""
    assert len(blk) == 47 and blk[1] == '\t\tregister int time = np->t_time;' and blk[18] == '\t\t\t} else if (lastcc < tp->t_rawq.c_cc)'
    assert blk[24] == blk[38] == '\t\t\t\ttime -= (now.tv_sec - start.tv_sec) * 1000000 +' and blk[25] == blk[39] == '\t\t\t\t    (now.tv_usec - start.tv_usec);'
    assert blk[17] == blk[33] == '\t\t\t\tgetthetime(&start);' and blk[42] == '\t\tif (time <= 0)' and blk[44] == '\t\ttime = (time * hz + 999999) / 1000000;'
    assert blk[46] == '\t\ttimeout(wakeup, (caddr_t)qp, time);'
    out = []
    for i, l in enumerate(blk, 1689):
        if i == 1690:
            out += [l, '\t\tint slp;']
        elif i in (1706, 1722):
            out += [l, '\t\t\t\tslp = time;']
        elif i == 1707:
            out += ['\t\t\t} else if (tp->t_rawq.c_cc > lastcc) {', '\t\t\t\tgetthetime(&start);', '\t\t\t\tslp = time;', '\t\t\t} else {']
        elif i in (1708, 1709):
            continue
        elif i in (1713, 1727):
            out.append('\t\t\t\tslp = time - ((now.tv_sec - start.tv_sec) * 1000000 +')
        elif i in (1714, 1728):
            out.append('\t\t\t\t    (now.tv_usec - start.tv_usec));')
        elif i == 1731:
            out.append('\t\tif (slp <= 0)')
        elif i == 1733:
            out.append('\t\tslp = (slp * hz + 999999) / 1000000;')
        elif i == 1735:
            out.append('\t\ttimeout(wakeup, (caddr_t)qp, slp);')
        else:
            out.append(l)
    assert len(out) == 51
    return out


def tt_build(common_text, n):
    """plan 915: the overlay text with marker plan n (SPARC) made from the pinned common overlay text (plan 914 e01)."""
    import hashlib
    assert hashlib.sha256(common_text.encode('latin1')).hexdigest() == TT_COMMON_SHA, 'pinned common overlay'
    L = common_text.split('\n')
    assert len(L) == 2763 and L[-1] == '' and 'plan 91' not in common_text, 'anchors'
    assert L[974] == TT_CCEQ[0] and L.count(TT_CCEQ[0]) == 1 and [i + 1 for i, l in enumerate(L) if l == TT_STOP[0]] == [1068, 1121], 'anchors'
    assert L[1193] == TT_NOTSP[0] and L.count(TT_NOTSP[0]) == 1 and L[1281] == 'notspecial:' and L.count('notspecial:') == 1, 'anchors'
    assert L[1961] == TT_WRITE[0] and L.count(TT_WRITE[0]) == 1 and L[1688] == '\t\tregister int min = np->t_min;' and L[1735] == '\t} else {', 'anchors'
    assert not any(l.startswith('#') for l in L[1688:1735]), 'anchors'
    m = tt_marks(n)
    N = (L[:974] + [m[0], TT_CCEQ[1], m[1], TT_CCEQ[0], m[2]] + L[975:1067] + [m[3], TT_STOP[1], m[4], TT_STOP[0], m[5]] + L[1068:1120]
         + [m[6], TT_STOP[1], m[7], TT_STOP[0], m[8]] + L[1121:1193] + [m[9]] + TT_NOTSP[1] + [m[10], TT_NOTSP[0], m[11]] + L[1194:1281]
         + [m[12], m[13], 'notspecial:', m[14]] + L[1282:1688] + [m[15]] + tt_read_arm(L[1688:1735]) + [m[16]] + L[1688:1735] + [m[17]]
         + L[1735:1961] + [m[18], TT_WRITE[1], m[19], TT_WRITE[0], m[20]] + L[1962:])
    assert len(N) == 2844 and [i + 1 for i, l in enumerate(N) if ('plan %d (' % n) in l] == TT_POS and [N[k - 1] for k in TT_POS] == m
    assert vk_strip(N, 'sparc', 'plan %d (SPARC)' % n) == L
    return '\n'.join(N)


def tt_restore(overlay, common):
    """plan 915: the common overlay file (bytes) when the overlay is exactly tt_build(common, 915); otherwise None."""
    try:
        built = tt_build(common.decode('latin1'), 915).encode('latin1')
    except AssertionError:
        return None
    return common if overlay == built else None


def tt_number_back(overlay):
    """plan 915: the overlay with plan 915 (SPARC) set back to plan 914 (SPARC); None unless the 21 markers are exactly
    tt_marks(915) on the TT_POS lines, no other line holds plan 915 and no text holds plan 914."""
    L = overlay.split(b'\n')
    if ([i + 1 for i, l in enumerate(L) if b'plan 915 (' in l] != TT_POS or overlay.count(b'plan 915 (') != 21
            or [L[k - 1] for k in TT_POS] != [x.encode('latin1') for x in tt_marks(915)] or b'plan 914' in overlay):
        return None
    return overlay.replace(b'plan 915 (SPARC)', b'plan 914 (SPARC)')


STAGE_915 = '08_build/runs/tools/m3p915-stage'          # plan 921: the stage the plan 921 stage is checked against
KA = 'src/kern/kalloc.c'
KA_PROBE = '08_build/runs/tools/m5p920-a01-stage'       # plan 921: the frozen plan 920 a01 probe stage
KA_MAIN_SHA = '086899b824f6e0ab642686800334a0fee60203ce4780cde121bc904ccc940f60'    # plan 921: pinned 07 main file
KA_POS = [61, 63]                                       # plan 921: 1-based overlay lines of the markers
KA_ANCHOR = '#include <mach/machine/vm_types.h>'
KA_IMPORT = '#import <sys/types.h>'


def ka_marks(n):
    """plan 921: the two marker lines with plan n (SPARC), in overlay order (the plan 920 a01 marker texts)."""
    tag = 'plan %d (SPARC)' % n
    return ['#if\tsparc\t/* %s: the SPARC original has caddr_t from <sys/types.h> (NeXTMach mk-108.1 kern/kalloc.c:31) */' % tag,
            '#endif\t/* %s */' % tag]


def ka_build(main_text, n):
    """plan 921: the overlay text with marker plan n (SPARC) made from the pinned 07 main file text: an #if sparc arm holding
    #import <sys/types.h> (no #else) before line 61, the first #include (plan 920 a01)."""
    import hashlib
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == KA_MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == 335 and L[-1] == '' and 'sparc' not in main_text and 'plan 92' not in main_text, 'anchors'
    assert L[60] == KA_ANCHOR and L.count(KA_ANCHOR) == 1 and not any(l.startswith(('#include', '#import')) for l in L[:60]), 'anchors'
    m = ka_marks(n)
    N = L[:60] + [m[0], KA_IMPORT, m[1]] + L[60:]
    assert len(N) == 338 and [i + 1 for i, l in enumerate(N) if ('plan %d (' % n) in l] == KA_POS and [N[k - 1] for k in KA_POS] == m
    assert vk_strip(N, 'sparc', 'plan %d (SPARC)' % n) == L
    return '\n'.join(N)


def ka_restore(overlay, main):
    """plan 921: the 07 main file (bytes) when the overlay is exactly ka_build(main, 921); otherwise None."""
    try:
        built = ka_build(main.decode('latin1'), 921).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def ka_number_back(overlay):
    """plan 921: the overlay with plan 921 (SPARC) set back to plan 920 (SPARC); None unless the two markers are exactly
    ka_marks(921) on the KA_POS lines, no other line holds plan 921 and no text holds plan 920."""
    L = overlay.split(b'\n')
    if ([i + 1 for i, l in enumerate(L) if b'plan 921 (' in l] != KA_POS or overlay.count(b'plan 921 (') != 2
            or [L[k - 1] for k in KA_POS] != [x.encode('latin1') for x in ka_marks(921)] or b'plan 920' in overlay):
        return None
    return overlay.replace(b'plan 921 (SPARC)', b'plan 920 (SPARC)')


STAGE_921 = '08_build/runs/tools/m3p921-stage'          # plan 923: the stage the plan 923 stage is checked against
NT = 'src/kern/ns_timer.c'
NT_PROBE = '08_build/runs/tools/m5p922-a01-stage'       # plan 923: the frozen plan 922 a01 probe stage
NT_MAIN_SHA = 'b91a413306aa9c82a07cf2bb23a43d27a900d62f0195db398756a3b27e337303'    # plan 923: pinned 07 main file
NT_LL = '01_resources/upstream/darwin01/kernel/machdep/ppc/longlong.h'
NT_LL_SHA = '06368b06969eca23c60ac2a1187dd7ee76253a7a4830247441e1fc5297a24a38'
NT_DN = '01_resources/upstream/darwin01/kernel/kern/ns_timer.c'
NT_DN_SHA = '66f75824d357cd8c0d913e48b934f5c8bd9edb6a3daa3ad2e128e59b8a673ea9'
NT_NOTICE = (8, 46)                                     # plan 923: 1-based first and last overlay lines of the notice block
NT_POS = [8, 10, 46, 70, 77, 79, 80, 82, 104, 146, 147, 148, 150, 193, 199, 201, 221]   # line 8 holds two markers
NT_DIV, NT_VAL, NT_PRI = (31, 51), (136, 154), 93       # plan 923: 07 lines of ns_div, ns_div_val and the ns_sleep line


def nt_notice(n):
    """plan 923: the notice block (39 lines) for the lines marked plan n (Darwin): the APSL notice of Darwin 0.1
    machdep/ppc/longlong.h:1-23, its NeXT line 28 and the NeXT notice of kern/ns_timer.c:25,27-29, read from the two files."""
    import hashlib
    ll, dn = open(NT_LL, 'rb').read(), open(NT_DN, 'rb').read()
    assert hashlib.sha256(ll).hexdigest() == NT_LL_SHA and hashlib.sha256(dn).hexdigest() == NT_DN_SHA, 'pinned Darwin files'
    ll, dn = ll.decode('latin1').split('\n'), dn.decode('latin1').split('\n')
    assert ll[0] == '/*' and ll[22] == ' */' and ll[27] == ' * Copyright (c) 1992-1993 NeXT, Inc.', 'longlong.h anchors'
    assert dn[:23] == ll[:23] and dn[24].startswith('/*\t@(#)ns_timer.c') and dn[27] == ' * Copyright (c) 1992 NeXT, Inc.', 'ns_timer.c anchors'
    B = (['/* plan %d (SPARC) begin: notice for the lines marked "plan %d (Darwin)" (D061 precedent) */' % (n, n),
          '/*',
          ' * The lines marked "plan %d (Darwin)" follow Darwin 0.1 (kernel-1)' % n,
          ' * kernel/machdep/ppc/longlong.h:46,48,49,57 and kernel/kern/ns_timer.c:110,',
          ' * whose notices are:',
          ' */'] + ll[:23]
         + ['/*', ' * kernel/machdep/ppc/longlong.h:28:', ll[27], ' */', '/* kernel/kern/ns_timer.c:25,27-29: */', dn[24], dn[26], dn[27], dn[28],
            '/* plan %d (SPARC) end */' % n])
    assert len(B) == NT_NOTICE[1] - NT_NOTICE[0] + 1
    return B


def nt_arms(n):
    """plan 923: the arm lines with marker plan n: (#if, else, endif) per group and the Darwin lines (the plan 922 a01 texts)."""
    t, d = 'plan %d (SPARC)' % n, 'plan %d (Darwin)' % n
    return dict(if_div='#if\tsparc\t/* %s: the SPARC original divides with __udivdi3 and __umoddi3 */' % t,
                if_val='#if\tsparc\t/* %s: the SPARC original divides with __udivdi3 */' % t,
                if_pri='#if\tsparc\t/* %s: CALLOUT_PRI_SOFTINT1 (the SPARC original passes 1) */' % t,
                els='#else\t/* %s */' % t, end='#endif\t/* %s */' % t,
                div=['\tunsigned long long\tcopy = *ll;\t/* %s: Darwin 0.1 machdep/ppc/longlong.h:46 */' % d,
                     '',
                     '\t*ll = copy / divisor;\t/* %s: longlong.h:48 */' % d,
                     '\t*remain = (unsigned int) (copy % divisor);\t/* ' + d + ': longlong.h:49 */'],
                val='\treturn (unsigned int) (ll / divisor);\t/* %s: Darwin 0.1 machdep/ppc/longlong.h:57 */' % d,
                pri='\tns_timeout((func)wakeup, &delay, delay, CALLOUT_PRI_SOFTINT1);\t/* %s: Darwin 0.1 kern/ns_timer.c:110 */' % d)


def nt_marks(n):
    """plan 923: the 17 marker lines with plan n, in overlay order."""
    B, a = nt_notice(n), nt_arms(n)
    return ([B[0], B[2], B[-1], a['if_div'], a['div'][0], a['div'][2], a['div'][3], a['els'], a['end'],
             a['if_pri'], a['pri'], a['els'], a['end'], a['if_val'], a['val'], a['els'], a['end']])


def nt_build(main_text, n):
    """plan 923 (D233): the overlay text with marker plan n made from the pinned 07 main file text: #if sparc arms for ns_div
    (Darwin 0.1 llp_div_l copy form), ns_div_val (ll_div_l) and the ns_sleep priority (Darwin kern/ns_timer.c:110), the 07 lines
    under #else (plan 922 a01), and the notice block after line 7."""
    import hashlib
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == NT_MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == 246 and L[-1] == '' and 'sparc' not in main_text and 'plan 92' not in main_text and L[6] == ' */' and L[7] == '', 'anchors'
    anchor = {31: 'static inline void', 32: 'ns_div(ll, divisor, remain)', 36: '{', 51: '}', 136: 'static inline unsigned int',
              137: 'ns_div_val(ll, divisor)', 140: '{', 154: '}', 93: '\tns_timeout((func)wakeup, &delay, delay, 0);'}
    assert all(L[k - 1] == v for k, v in anchor.items()) and L.count(anchor[NT_PRI]) == 1, 'anchors'
    a = nt_arms(n)
    groups = [(NT_VAL[0], NT_VAL[1] - NT_VAL[0] + 1, [a['if_val']] + L[NT_VAL[0] - 1:140] + [a['val'], '}', a['els']] + L[NT_VAL[0] - 1:NT_VAL[1]] + [a['end']]),
              (NT_PRI, 1, [a['if_pri'], a['pri'], a['els'], L[NT_PRI - 1], a['end']]),
              (NT_DIV[0], NT_DIV[1] - NT_DIV[0] + 1, [a['if_div']] + L[NT_DIV[0] - 1:36] + a['div'] + ['}', a['els']] + L[NT_DIV[0] - 1:NT_DIV[1]] + [a['end']])]
    A = list(L)
    for k, c, new in groups:                      # highest first
        A = A[:k - 1] + new + A[k - 1 + c:]
    assert vk_strip(A, 'sparc', 'plan %d (SPARC)' % n) == L
    B = nt_notice(n)
    N = A[:7] + B + A[7:]
    assert len(N) == 313 and N[NT_NOTICE[0] - 1:NT_NOTICE[1]] == B
    assert [i + 1 for i, l in enumerate(N) if ('plan %d (' % n) in l] == NT_POS and [N[k - 1] for k in NT_POS] == nt_marks(n)
    assert '\n'.join(N).count('plan %d (' % n) == 18
    return '\n'.join(N)


def nt_restore(overlay, main):
    """plan 923: the 07 main file (bytes) when the overlay is exactly nt_build(main, 923); otherwise None."""
    try:
        built = nt_build(main.decode('latin1'), 923).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def nt_number_back(overlay):
    """plan 923: the overlay without its notice block and with plan 923 ( set back to plan 922 (; None unless lines 8-46 are
    exactly nt_notice(923), the 17 marker lines are exactly nt_marks(923) on the NT_POS lines (18 occurrences) and no text
    holds plan 922."""
    L = overlay.split(b'\n')
    B = [x.encode('latin1') for x in nt_notice(923)]
    if (L[NT_NOTICE[0] - 1:NT_NOTICE[1]] != B or [i + 1 for i, l in enumerate(L) if b'plan 923 (' in l] != NT_POS
            or overlay.count(b'plan 923 (') != 18 or [L[k - 1] for k in NT_POS] != [x.encode('latin1') for x in nt_marks(923)]
            or b'plan 922' in overlay):
        return None
    return b'\n'.join(L[:NT_NOTICE[0] - 1] + L[NT_NOTICE[1]:]).replace(b'plan 923 (', b'plan 922 (')


STAGE_923 = '08_build/runs/tools/m3p923-stage'          # plan 925: the stage the plan 925 stage is checked against
STAGE_923_SHA = '58b50f2e1668c73c83bb021d0b92b1ef00e8d5982592a3bf7b6b55bd347cfa78'    # plan 925: its pinned manifest
RB = 'src/bsd/sparc/reboot.h'                            # plan 925 (D234): a SPARC overlay header (OVLFROM, not SPARC_C)
RB_SDK_SHA = '8bb7e436e790f835a653862a6a2c77d1ee0a6e5f6abd28d565268685bb90db71'       # the SDK copy (empty publicly)
RB_PROBE = '08_build/runs/tools/m5p924-k01-stage'       # plan 925: the frozen plan 924 k01 probe stage
RB_PROBE_SHA = 'cb95f4209c4658cf31becc9ea6f0121b4835c18a926b4f810649f54396f9c2e4'     # its bsd/sparc/reboot.h


def rb_block(n):
    """plan 925: the KERNEL_PRIVATE block (10 lines) of the plan 924 k01 form with marker plan n (SPARC)."""
    return ['#ifdef\tKERNEL_PRIVATE',
            '',
            '/*',
            ' * Authored for the reconstruction (plan %d (SPARC); the plan 132 form of bsd/i386/reboot.h): the OPENSTEP 4.2' % n,
            ' * SDK copy above is the public form of this header.  Only flags whose value is proven by the original kernel',
            ' * bytes are restored here.',
            ' */',
            '#define RB_COMMAND\t0x00100000\t/* new boot command specified (name: SDK m68k reboot.h:23; SPARC original 0xf0013a78) */',
            '',
            '#endif\t/* KERNEL_PRIVATE */']


def rb_build(sdk_text, n):
    """plan 925 (D234): the SPARC overlay bsd/sparc/reboot.h: the pinned SDK copy lines 1-21, rb_block(n), the SDK lines 22-23."""
    import hashlib
    assert hashlib.sha256(sdk_text.encode('latin1')).hexdigest() == RB_SDK_SHA, 'pinned SDK copy'
    S = sdk_text.split('\n')
    assert len(S) == 24 and S[-1] == '' and S[18] == ' * Empty file (publicly)' and S[20] == ' ' and S[21] == '' \
        and S[22] == '#endif\t_BSD_SPARC_REBOOT_H_', 'anchors'
    assert 'KERNEL_PRIVATE' not in sdk_text and '#define RB_' not in sdk_text and 'plan ' not in sdk_text, 'anchors'
    t = '\n'.join(S[:21] + rb_block(n) + S[21:])
    assert t.count('plan %d (SPARC)' % n) == 1 and 'RB_NOFP' not in t and t.count('\n') == 33
    return t


def rb_restore(overlay, sdk):
    """plan 925: the SDK copy (bytes) when the overlay is exactly rb_build(sdk, 925); otherwise None."""
    try:
        built = rb_build(sdk.decode('latin1'), 925).encode('latin1')
    except AssertionError:
        return None
    return sdk if overlay == built else None


def rb_number_back(overlay, sdk):
    """plan 925: the overlay with plan 925 ( set back to plan 924 (; None unless the overlay is exactly rb_build(sdk, 925)."""
    if rb_restore(overlay, sdk) is None or b'plan 924' in overlay:
        return None
    return overlay.replace(b'plan 925 (', b'plan 924 (')


STAGE_925 = '08_build/runs/tools/m3p925-stage'          # plan 928: the stage the plan 928 stage is checked against
STAGE_925_SHA = '10d7eee0d84c825520af796aea8de21d27814f4487839ef9c193e120660f5053'    # plan 928: its pinned manifest
VU = 'src/vm/vm_unix.c'
VU_PROBE = '08_build/runs/tools/m5p927-p01-stage'       # plan 928: the frozen plan 927 p01 probe stage
VU_PROBE_SHA = 'd8af9f6ef0af7aa05309f6097e5074024f5b8d96fbc3952053eb05b3333915a2'     # its src/vm/vm_unix.c
VU_MAIN_SHA = '69ee5717ad60c57bc26fa35e8126dd289f745fc14bb4b2f47f49b0774af79594'    # plan 928: pinned 07 main file (724 lines)
VU_POS = [319, 321]                                     # plan 928: 1-based overlay lines of the markers
VU_PROC = 'thread_t procdup(child, parent)'             # line 312
VU_ANCHOR = '\tboolean_t\tinherit = TRUE;\t/* plan 221.1: variant l1 (s5p199-v2) */'      # line 318, the last declaration
VU_CALL = '\tflush_user_windows_to_stack();'


def vu_marks(n):
    """plan 928: the two marker lines with plan n (SPARC), in overlay order (the plan 927 p01 marker texts)."""
    tag = 'plan %d (SPARC)' % n
    return ['#if\tsparc\t/* %s: the SPARC original _procdup calls _flush_user_windows_to_stack first (0xf008a084); authored from '
            'the bytes (D024) */' % tag,
            '#endif\t/* %s */' % tag]


def vu_build(main_text, n):
    """plan 928: the overlay text with marker plan n (SPARC) made from the pinned 07 main file text: an #if sparc arm holding
    flush_user_windows_to_stack(); (no #else) after line 318, the last declaration of procdup (plan 927 p01)."""
    import hashlib
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == VU_MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == 725 and L[-1] == '' and 'sparc' not in main_text and 'plan 92' not in main_text, 'anchors'
    assert 'flush_user_windows' not in main_text and main_text.count(VU_PROC) == 1, 'anchors'
    assert L[311] == VU_PROC and L[317] == VU_ANCHOR and L[318] == '', 'anchors'
    m = vu_marks(n)
    N = L[:318] + [m[0], VU_CALL, m[1]] + L[318:]
    assert len(N) == 728 and [i + 1 for i, l in enumerate(N) if ('plan %d (' % n) in l] == VU_POS and [N[k - 1] for k in VU_POS] == m
    assert vk_strip(N, 'sparc', 'plan %d (SPARC)' % n) == L
    return '\n'.join(N)


def vu_restore(overlay, main):
    """plan 928: the 07 main file (bytes) when the overlay is exactly vu_build(main, 928); otherwise None."""
    try:
        built = vu_build(main.decode('latin1'), 928).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def vu_number_back(overlay):
    """plan 928: the overlay with plan 928 (SPARC) set back to plan 927 (SPARC); None unless the two markers are exactly
    vu_marks(928) on the VU_POS lines, no other line holds plan 928 and no text holds plan 927."""
    L = overlay.split(b'\n')
    if ([i + 1 for i, l in enumerate(L) if b'plan 928 (' in l] != VU_POS or overlay.count(b'plan 928 (') != 2
            or [L[k - 1] for k in VU_POS] != [x.encode('latin1') for x in vu_marks(928)] or b'plan 927' in overlay):
        return None
    return overlay.replace(b'plan 928 (SPARC)', b'plan 927 (SPARC)')


STAGE_928 = '08_build/runs/tools/m3p928-stage'          # plan 930: the stage the plan 930 stage is checked against
STAGE_928_SHA = 'e5c6bbb898b8f8f70dd4c34e01048eefa6746fd1e5bbfbcf1b958dbe205e29a3'    # plan 930: its pinned manifest
MP = 'src/bsd/kern/mach_process.c'
MP_PROBE = '08_build/runs/tools/m5p929-q01-stage'       # plan 930: the frozen plan 929 q01 probe stage
MP_PROBE_SHA = '218c9e4f3dd55f4f82ed2930076f8983c4a4eb8164673efa1be6344559a0f9e7'     # its src/bsd/kern/mach_process.c
MP_MAIN_SHA = 'a176c5d44c5feb386cecbc9e31e34eebb6020ba2a1202680ad7b0bb808b8b0ed'    # plan 930: pinned 07 main file (202 lines)
MP_POS = [169, 170, 173, 191, 192, 195]                 # plan 930: 1-based overlay lines of the markers
MP_ANCHORS = {163: '\t\tthread = (thread_t) queue_first(&task->thread_list);', 164: '#if\tNeXT', 168: '#endif\tNeXT',
              169: '\t\tif ((int)uap->addr != 1)', 170: '\t\t\tlocr0[PC] = (int)uap->addr;', 171: '\t\tif ((unsigned)uap->data > NSIG)',
              187: '', 188: '\t\tif (uap->req == PT_STEP) ', 189: '\t\t\tlocr0[PS] |= PSL_T;', 190: '\tresume:'}


def mp_marks(n):
    """plan 930: the six marker lines with plan n (SPARC), in overlay order (the plan 929 q01 marker texts)."""
    tag = 'plan %d (SPARC)' % n
    return ['#if\tsparc\t/* %s: the SPARC original _ptrace never reads uap->addr (no PC write; 0xf0013acc-0xf0013d2c); authored from '
            'the bytes (D024) */' % tag,
            '#else\t/* %s */' % tag,
            '#endif\t/* %s */' % tag,
            '#if\tsparc\t/* %s: no PSL_T on SPARC (the SDK sparc psl.h has none); the original has no PT_STEP test here; authored from '
            'the bytes (D024) */' % tag,
            '#else\t/* %s */' % tag,
            '#endif\t/* %s */' % tag]


def mp_build(main_text, n):
    """plan 930: the overlay text with marker plan n (SPARC) made from the pinned 07 main file text: 07 lines 169-170 (the PC write)
    and 188-189 (the PSL_T write) on the #else side of empty #if sparc arms (plan 929 q01)."""
    import hashlib
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MP_MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == 203 and L[-1] == '' and 'sparc' not in main_text and 'plan 92' not in main_text and 'plan 93' not in main_text, 'anchors'
    assert all(L[k - 1] == v for k, v in MP_ANCHORS.items()) and main_text.count('PSL_T') == 1 and main_text.count('locr0[PC]') == 1, 'anchors'
    m = mp_marks(n)
    N = L[:168] + m[0:2] + L[168:170] + [m[2]] + L[170:187] + m[3:5] + L[187:189] + [m[5]] + L[189:]
    assert len(N) == 209 and [i + 1 for i, l in enumerate(N) if ('plan %d (' % n) in l] == MP_POS and [N[k - 1] for k in MP_POS] == m
    assert vk_strip(N, 'sparc', 'plan %d (SPARC)' % n) == L
    return '\n'.join(N)


def mp_restore(overlay, main):
    """plan 930: the 07 main file (bytes) when the overlay is exactly mp_build(main, 930); otherwise None."""
    try:
        built = mp_build(main.decode('latin1'), 930).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def mp_number_back(overlay):
    """plan 930: the overlay with plan 930 (SPARC) set back to plan 929 (SPARC); None unless the six markers are exactly
    mp_marks(930) on the MP_POS lines, no other line holds plan 930 and no text holds plan 929."""
    L = overlay.split(b'\n')
    if ([i + 1 for i, l in enumerate(L) if b'plan 930 (' in l] != MP_POS or overlay.count(b'plan 930 (') != 6
            or [L[k - 1] for k in MP_POS] != [x.encode('latin1') for x in mp_marks(930)] or b'plan 929' in overlay):
        return None
    return overlay.replace(b'plan 930 (SPARC)', b'plan 929 (SPARC)')


STAGE_930 = '08_build/runs/tools/m3p930-stage'          # plan 935: the stage the plan 935 stage is checked against
STAGE_930_SHA = 'd8dbc661dc6a67e076683395dce0455ac61e7811ded9f753c01b61dfc56c044b'    # plan 935: its pinned manifest
STAGE_935 = '08_build/runs/tools/m3p935-stage'          # plan 939: the stage the plan 939 stage is checked against
STAGE_935_SHA = 'f90f31b1bc09aa83fc79d5c5256bd916dd4abb071a53eb100b4ac37dce2cf238'    # plan 939: its pinned manifest
DIHELP = 'src/machdep/i386/libc/dihelp.c'                # plan 939: the new SPARC-only file
DIHELP_PROBE = '08_build/runs/tools/m4p938-p06-stage'    # plan 939: the frozen plan 938 p06 probe stage
DIHELP_SHA = '776a1bcd88beda99588dbd4b218520cfc562bb5d98114d5a0d985923764ca8bd'      # plan 939: its pinned file
STAGE_939 = '08_build/runs/tools/m3p939-stage'          # plan 941: the stage the plan 941 stage is checked against
STAGE_939_SHA = '481d925b518ac8b611ed60008a4ecebce30490922feb4f21c62649acb9bf10b0'    # plan 941: its pinned manifest
SPARCLIB = 'src/machdep/i386/libc/sparclib.s'            # plan 941: the new SPARC-only assembly file
SPARCLIB_PROBE = '08_build/runs/tools/m4p940-p01-stage'  # plan 941: the frozen plan 940 p01 probe stage
SPARCLIB_SHA = 'cb7adc150a5d04088b03e11fab6527f6a92db70e2de66ef843b62cf72ca1da2e'     # plan 941: its pinned file
STAGE_941 = '08_build/runs/tools/m3p941-stage'          # plan 943: the stage the plan 943 stage is checked against
STAGE_941_SHA = 'ea4401a9bb88fc4b03ed4ac4005913bdb4583f0af087ee2c3d854d74237f68e3'    # plan 943: its pinned manifest
LOCORE = 'src/machdep/sparc/locore.s'                   # plan 943: the new SPARC-only assembly file
LOCORE_PROBE = '08_build/runs/tools/m4p942-p02-stage'   # plan 943: the frozen plan 942 p02 probe stage
LOCORE_SHA = '66a7728c06779a8909872f85cd6118ad57d0ebd830c8c0e25ff3d054148276a1'       # plan 943: its pinned file
STAGE_943 = '08_build/runs/tools/m3p943-stage'          # plan 946: the stage the plan 946 stage is checked against
STAGE_943_SHA = '7fea3abdef87326dd7743dadc1273b1a3c1fee933d2bcc6116aa424ff671d177'    # plan 946: its pinned manifest
MIDASM = 'src/machdep/sparc/midasm.s'                   # plan 946: the new SPARC-only assembly file
MIDASM_PROBE = '08_build/runs/tools/m4p945-p01-stage'   # plan 946: the frozen plan 945 p01 probe stage
MIDASM_SHA = '0cbdb76c5f61807be8818db5ef748d7f7d7f187113df6e3887c205dd5c4d0444'       # plan 946: its pinned file
STAGE_946 = '08_build/runs/tools/m3p946-stage'          # plan 948: the stage the plan 948 stage is checked against
STAGE_946_SHA = '48e79644fa66fb5faba0082b87c21aac896a0306fd3b49186d898f9d7262c197'    # plan 948: its pinned manifest
CKSUM = 'src/machdep/i386/checksum_16.c'                # plan 948: the same-path overlay (the m68k NeXTMach text)
CKSUM_SHA = 'dbc35e13e0242f890742187d645be1cb8f285bb50892f2c48b77a46ac18c4259'        # plan 948: = 07_kernel/src/machdep/m68k/checksum_16.c
UFS = 'src/machdep/i386/ufs_machdep.c'                  # plan 948: the 07 main file, compiled unchanged for SPARC
UFS_SHA = 'd0558fcb6cf811cb09180a225bbf599bc0961b3638611e3c70fac7ad39637e1f'          # plan 948: its pinned file
STAGE_948 = '08_build/runs/tools/m3p948-stage'          # plan 950: the stage the plan 950 stage is checked against
STAGE_948_SHA = 'b1bd5e6b77dc9c0847e77319e55e424a70c16f7264cee088c903a031eb559abf'    # plan 950: its pinned manifest
MD4 = {'src/machdep/i386/kern_machdep.c': '4a78481b65a9ece28b43e1e69d8b7862cb8f925f0e46cff66376c90c0c0558ed',    # plan 950: the plan 949 candidates (p01 = p08), pinned
       'src/machdep/i386/vm_machdep.c': '79f9e53eafe81d81117ad2dabbf673d5eedc12db79d0337fcd5af4267ca70fc2',
       'src/machdep/i386/mem.c': '0ca4ed61c275edf5629d9540268ca57be611277afbd8d85c595271464fbc452f',
       'src/machdep/i386/cons.c': '040a57cb98e2c2e37311603e9c1072a0a900277d2d66e77bab7c485ce18c62ca'}
MD4_PROBE = '08_build/runs/tools/m4p949-p08-stage'      # plan 950: the frozen plan 949 p08 probe stage
STAGE_950 = '08_build/runs/tools/m3p950-stage'          # plan 953: the stage the plan 953 stage is checked against
STAGE_950_SHA = '0d9a72c9ec890930e18c40582d0aeec63a0a480118a0211f8f8946f7ba909925'    # plan 953: its pinned manifest
CK953 = {'src/machdep/i386/in_cksum.c': '5e47fd3c9d11522e736e2ca041c1eb1c99d5e0f0da48cd96a939bb24deb89182'}    # plan 953: the adopted text, pinned
STAGE_953 = '08_build/runs/tools/m3p953-stage'          # plan 957: the stage the plan 957 stage is checked against
STAGE_953_SHA = '8e36817ad80ef0f858fdf7e33f6a26fffe2eed80d005e015ba30d099b738c8db'    # plan 957: its pinned manifest
SM957 = {'src/machdep/sparc/next_table.c': '726ec30d7280c30cb9cbf31fbe7cdab03a75963af1d3257f917305d924a95698',
         'src/machdep/sparc/next_exception.c': '1c83509b18bd066b1c11f5043e3ecacaa488e5191a745687528e4ccb6421f554',
         'src/machdep/sparc/APM.c': 'b7ebc9b334fce845af1cf1f80fc8a6f35d39d1262e6d850f97e6fda101605dd4',
         'src/machdep/sparc/miniMonMachdep.c': '582e2d36d241f4fb6966cf151506bdff7a17d93a273ab5b1d3ab1adf31f2a759'}    # plan 957: the four added texts, pinned
STAGE_957 = '08_build/runs/tools/m3p957-stage'          # plan 959: the stage the plan 959 stage is checked against
STAGE_957_SHA = '77051edf3d63276904d03f8e49b0ac55f1854564d6e76ee26d3d5b6efb16c0da'    # plan 959: its pinned manifest
US959 = {'src/machdep/sparc/unix_startup.c': 'dfb6cea48b10b6719dcf3ff5437c0e60eb476c75b7aa167fe56ade2d6be9c2de'}    # plan 959: the added text, pinned
STAGE_959 = '08_build/runs/tools/m3p959-stage'          # plan 961: the stage the plan 961 stage is checked against
STAGE_959_SHA = 'f92f8460b42f16320f5adb5ae2f32600c382c21d8274b2b5c24a7262d20535f7'    # plan 961: its pinned manifest
C3961 = {'src/bsd/dev/sparc/EventShmemLock.s': '122bf0d9f4d4e6a25471f99e287efbab2628a9ef14cdb626f2ef25c8b09f1510',
         'src/machdep/sparc/zsasm.s': 'bcbb0a1804f5b65e033e47ecf73f4b01bc374014c724479528916859c398de72'}    # plan 961: the two added texts, pinned
STAGE_961 = '08_build/runs/tools/m3p961-stage'          # plan 964: the stage the plan 964 stage is checked against
STAGE_961_SHA = 'c3eebf3b61432a8ebdc3abd5ac923b19846fcb4fc006b51ba382fb955ed127b5'    # plan 964: its pinned manifest
KS964 = {'src/machdep/sparc/kern_softint.c': 'd522f97d70c885e5f5bd4a8235e099e11f6123b904dbb85d2d87763e249bb4c4',
         'src/machdep/sparc/machdep.c': 'a94475ce0e4652f6f63120fae341664a9d8ba0a5424be78c2febe9a956684720'}    # plan 964: the two added texts, pinned
STAGE_964 = '08_build/runs/tools/m3p964-stage'          # plan 966: the stage the plan 966 stage is checked against
STAGE_964_SHA = '36381fed11117d16369620646df3f7ed73db3d78051843aa6c88013381a50410'    # plan 966: its pinned manifest
IC966 = {'src/machdep/sparc/intr_iom.c': '5dee57b498c5f1008604a24f8bc3b9d45c9a7479084129779fb49766d27c558a'}    # plan 966: the added text, pinned
STAGE_966 = '08_build/runs/tools/m3p966-stage'          # plan 968: the stage the plan 968 stage is checked against
STAGE_966_SHA = '887b7ec7e4860467ca54cac53945c555304a18961567da6fa9d59b3af978c82b'    # plan 968: its pinned manifest
ED968 = {'src/bsd/dev/sparc/espdma.c': '0d9a92fca22a436ceb9d6c156ecbafead626661dc934edb151435bb186847797'}    # plan 968: the added text, pinned
STAGE_968 = '08_build/runs/tools/m3p968-stage'          # plan 972: the stage the plan 972 stage is checked against
STAGE_968_SHA = 'a86ec0ab5ebc3cd7e46f80eda4fd50641de74bdd186fcb391ce7833d6d3b05fd'    # plan 972: its pinned manifest
ZC972 = {'src/bsd/dev/sparc/zs_common.c': '6a646d0a95bd50de722e8fd708ef5967a4d55fefb7e1e4cbb37db9f47eb97233'}    # plan 972: the added text, pinned
STAGE_972 = '08_build/runs/tools/m3p972-stage'          # plan 974: the stage the plan 974 stage is checked against
STAGE_972_SHA = '2b9b3191bddff64dcd229f021924c2406cd3543d00fdea1dfa2e4e7b907ca5d5'    # plan 974: its pinned manifest
ZA974 = {'src/bsd/dev/sparc/zs_async.c': 'efc01ded86137ec8ccc62fdcd06a009322e69fc69fcdaf1eac6aac4d1d7e9d10'}    # plan 974: the added text, pinned
STAGE_974 = '08_build/runs/tools/m3p974-stage'          # plan 977: the stage the plan 977 stage is checked against
STAGE_974_SHA = '247cad62e656e01c8ac87db0fc602c1bbd9ecce3870f7bc485ffe6c69c61dc6c'    # plan 977: its pinned manifest
SC977 = {'src/bsd/dev/sparc/scsi_control.c': '9f81a06dc4cb5fafde3417e6b3fd13ff9f2a7a93948ec93d8d56927a66eb2d7a',
         'src/bsd/dev/sparc/scsi_transport.c': 'f6dfdf12255cce5b2d98e2f339bf924e7bb27c19c59a04897d300e97a0899994'}    # plan 977: the added texts, pinned
STAGE_977 = '08_build/runs/tools/m3p977-stage'          # plan 979: the stage the plan 979 stage is checked against
STAGE_977_SHA = '76849c38c86679f998cce6689a521dca6634d645ad2179d6c649ded89b9c409d'    # plan 979: its pinned manifest
SCC979 = {'src/bsd/dev/sparc/scsi_config.c': 'e290b60e8ec5978c54da4afdbd1d9906bc63bce4dce1ec4694d989ab939e9158'}    # plan 979: the added text, pinned
STAGE_979 = '08_build/runs/tools/m3p979-stage'          # plan 981: the stage the plan 981 stage is checked against
STAGE_979_SHA = 'd9bfa8f0dc4a188891222290f1b013b5b4d2f9b72e09bdc87f37072898d6a9bf'    # plan 981: its pinned manifest
SRS981 = {'src/bsd/dev/sparc/scsi_resource.c': '9fd5b4b0367f201eea62e68f90f1854fdb7643d8facca1d00e8aa16bfaf187d2'}    # plan 981: the added text, pinned
STAGE_981 = '08_build/runs/tools/m3p981-stage'          # plan 987: the stage the plan 987 stage is checked against
STAGE_981_SHA = 'db0a5174681ea29fd8c6d9528d387b94552bcd42e44a14e4567de34773759a77'    # plan 987: its pinned manifest
FB987 = {'src/bsd/dev/sparc/fbutil.c': '03f497715b7091d12a4c4da12af089f2c27ed732bc1f784339ac93ecf22b3da8', 'src/bsd/dev/sparc/cg14.c': 'dab9b1d697c85e765e71e9e38614ff6b8cda005b7f1c9b102bd971e03a5323bd', 'src/bsd/dev/sparc/sx.c': 'ea807da8bc3e5036ece51b56b31e464e346cd4984983b724be4fc508678a963d', 'src/bsd/dev/sparc/s24.c': 'c30a3a2ae616512425654414f796915b9957eb58b4f907e0d1196672a86d5833'}    # plan 987: the added texts, pinned
STAGE_987 = '08_build/runs/tools/m3p987-stage'          # plan 989: the stage the plan 989 stage is checked against
STAGE_987_SHA = '31266606f375ba3f20605febebf5d1bf7c38a9d78427a015c212d4a026dd7485'    # plan 989: its pinned manifest
SG989 = {'src/machdep/sparc/unix_signal.c': '86f185db8b952dec3b25e172506f66b3dfb77c4dbd899b9642d92c3d41e30dbd'}    # plan 989: the added text, pinned
STAGE_989 = '08_build/runs/tools/m3p989-stage'          # plan 992: the stage the plan 992 stage is checked against
STAGE_989_SHA = '3be925969c689279b7e9a29a6e64dec5643c8544dcb424cbf4cf7168ce34b47e'    # plan 992: its pinned manifest
LE992 = {'src/bsd/dev/sparc/lebuffer.c': 'ca552859ea8ad7b873d9a9ae9ace1c8edbfa2ff89462f21fa1ef317c8cc67b94',
         'src/bsd/dev/sparc/ledma.c': '31a2100863bf5974aac4982645a337c35cdcd86ef51bb6a7d9593ae320512764'}    # plan 992: the added texts, pinned
STAGE_992 = '08_build/runs/tools/m3p992-stage'          # plan 994: the stage the plan 994 stage is checked against
STAGE_992_SHA = '2a292e456a3f570b97f522aa78fe3af4729f05474eb5c6a0c6fd5b5ce0829883'    # plan 994: its pinned manifest
KDP994 = {'src/machdep/sparc/kdp_machdep.c': 'a4ca40f7772602586bd27f298499dd6305c76785aa4c1ae13b7845ddadfcd778'}    # plan 994: the added text, pinned
STAGE_994 = '08_build/runs/tools/m3p994-stage'          # plan 996: the stage the plan 996 stage is checked against
STAGE_994_SHA = 'beb1a83983888ab2b8bab8e29b32ef144fd09f32a665c7fe7af36e6ce5b856a1'    # plan 996: its pinned manifest
CD996 = {'src/bsd/dev/sparc/consconf.c': '5854af41b7b2e87b94108f89df6d87659fe68d1ac6cc213bd386192ea9916be1',
         'src/bsd/dev/sparc/dma.c': '0d3c06a67b00542e78d4f0ff736c17238f5dae7874e6ccd82bc60e19d28f0586'}    # plan 996: the added texts, pinned
STAGE_996 = '08_build/runs/tools/m3p996-stage'          # plan 1000: the stage the plan 1000 stage is checked against
STAGE_996_SHA = '66d52a8747c85c81bd0f4563a13e169f615b70c346f2ba87a0686f26591a5caf'    # plan 1000: its pinned manifest
PP1000 = {'src/bsd/dev/sparc/devpath.c': '7d8c025841ea11d89bd108591370ab969d9ab0052b240d9ded08a77eb9d4aa0a',
          'src/bsd/dev/sparc/memlist.c': 'b03bb0f12453afcf31c8085e63828182502ee763f6072ab955fde3b37fa3721e',
          'src/bsd/dev/sparc/obio.c': '78f283ee57b237346d9daac58d2e092b2f9e44a65348eb4a5c083394cb2445cf',
          'src/bsd/dev/sparc/peekpoke.c': '0b5513041245248b3d7bac330d43d885a5511eb0da71fd1c12d8a75c684404e7'}    # plan 1000: the added texts, pinned
STAGE_1000 = '08_build/runs/tools/m3p1000-stage'        # plan 1003: the stage the plan 1003 stage is checked against
STAGE_1000_SHA = 'fe592d4156546c6c7d266d6d5ead003c7b9005096f37f466fb2acf774d4fc0c8'    # plan 1003: its pinned manifest
CC1003 = {'src/machdep/sparc/fault_copy.c': '6f73b9943bdbf4c3a64ec5c502049f6cd8cac3d209190a454ebef4e6ec9307ed',
          'src/machdep/sparc/machine_clock.c': '06606bbe1811b9a81373a6af102e66e25542e3242c3a028b3fc137528d795c1a'}    # plan 1003: the added texts, pinned
STAGE_1003 = '08_build/runs/tools/m3p1003-stage'        # plan 1005: the stage the plan 1005 stage is checked against
STAGE_1003_SHA = '52c23bdfbb590d879a1d91bf2822f503207b8b9119b62a4d4108db9a14c7c23a'    # plan 1005: its pinned manifest
FS1005 = {'src/machdep/sparc/fillsysinfo.c': 'f40810ff06205bcab842fa615732c0cd4b9f5683e387ff70a5d50783f6a00139',
          'src/machdep/sparc/fpu.c': 'c64b66541a433e7584de5788249d59afa944a1ccaa8a79af513d41a295dc09a7'}    # plan 1005: the added texts, pinned
STAGE_1005 = '08_build/runs/tools/m3p1005-stage'        # plan 1009: the stage the plan 1009 stage is checked against
STAGE_1005_SHA = '345b3c2b950c24e7e9688af33b2d66010e5ce5d722a6a82b644930606bb6291c'    # plan 1009: its pinned manifest
PCB1009 = {'src/machdep/sparc/pcb.c': '42aab3f058492298e48500eac07fd7ba0abc2525688f5c29bb021f5f8e71e314'}    # plan 1009: the added text, pinned
STAGE_1009 = '08_build/runs/tools/m3p1009-stage'        # plan 1018: the stage the plan 1018 stage is checked against
STAGE_1009_SHA = '3229f6c6d0060f41dd5137c9970e1a6cfa0981b52f18a8d191c6c47630e3ff15'    # plan 1018: its pinned manifest
TRAP1018 = {'src/machdep/sparc/trap.c': 'b4651351ad15674229c1e808730356521f2033fac60216966a46a46ed243a21f'}    # plan 1018: the added text, pinned
STAGE_1018 = '08_build/runs/tools/m3p1018-stage'        # plan 1020: the stage the plan 1020 stage is checked against
STAGE_1018_SHA = '2a6052fadb25f09ee491810f9d4cfc0fa034cf1753058aa871ad92ff46c3612d'    # plan 1020: its pinned manifest
DIHELPS1020 = {'src/machdep/i386/libc/dihelp.s': 'cd393bd26e7005eb9a039d907a0a9f129af84eaa973f8417819cf82444663051'}    # plan 1020: the added text, pinned
STAGE_1020 = '08_build/runs/tools/m3p1020-stage'        # plan 1023: the stage the plan 1023 stage is checked against
STAGE_1020_SHA = '3e1e7d3d691ebff859fc82357635ee02ccf064647bf6494ace4f45f830685dbe'    # plan 1023: its pinned manifest
FA1023 = {'src/machdep/sparc/ipltospl.c': 'b8924b8024ef8186c9339850f4d0d963e59a941bc8458b97a7d7ee6aa36a537b',
          'src/machdep/sparc/mb_machdep.c': '40b84e12a394fc85e2e3518f7ebadc6aed172afbc9ee8881ec5198985e5abc6d',
          'src/machdep/sparc/module.c': 'a80cd6fadb5668dc52b92a26d334feaa34c9fa90eb6ea28bfe795549955998fa',
          'src/machdep/sparc/swift.c': '79f12cf8e280e6bff5b110715786777a93b5fb08fa7a42fa7efa0d69332a1f14',
          'src/machdep/sparc/vik.c': '1912883c4bcf90f393c4df3f70acbed983fe20b69ee4a3b4c341e7e3f5e7c42c'}    # plan 1023: the added texts, pinned
STAGE_1023 = '08_build/runs/tools/m3p1023-stage'        # plan 1026: the stage the plan 1026 stage is checked against
STAGE_1023_SHA = '97a670ee84d471ccafef3238854080d86bea89c549f7db6d5d4174aac0a72134'    # plan 1026: its pinned manifest
CL1026 = {'src/machdep/sparc/clock.c': '5d91f674196e12ba3ef6a4753a162789e020281c2bb36466603bacf70bb49fc3',
          'src/machdep/sparc/async_fault.c': 'e692ed3ec27073129f27b914fd373c6a598184411f2f52da33cec231733add17',
          'src/machdep/sparc/p4m35_memerr.c': 'a90b6d4031cdc87dcc02cb1f5bc6ac7a34460b23197a0a101633aa3da447c54b'}    # plan 1026: the added texts, pinned
STAGE_1026 = '08_build/runs/tools/m3p1026-stage'        # plan 1028: the stage the plan 1028 stage is checked against
STAGE_1026_SHA = '31323e831f1187e02d72e0801fea079f2a6bcd670328a6fb078164ee97116448'    # plan 1028: its pinned manifest
SR1028 = {'src/machdep/sparc/sparc_init.c': '2c358fead26a6185ee588b48c9a7a000b4c45371e66e6c58b0f2b19da456dbd4',
          'src/machdep/sparc/srmmu_init.c': 'd84c4b11b1901f997013e922b388115fa74dc2c55f1a4a47022a49fa0315112d',
          'src/machdep/sparc/rmap.c': 'd9e3a7b7471913abadfb1744e595e49803501674523f88c8fc8551094f112696'}    # plan 1028: the added texts, pinned
STAGE_1028 = '08_build/runs/tools/m3p1028-stage'        # plan 1030: the stage the plan 1030 stage is checked against
STAGE_1028_SHA = '292313e6b7e48196b90a9cd39aae9cf0ee3d0ce260898728c8b8e876cbea1094'    # plan 1030: its pinned manifest
PS1030 = {'src/machdep/sparc/pmap_srmmu.c': '29c8ad0f9aa17dca6ec1b7dbdf997a88ad0ff65b43804b0fc6a0f5f008bf7804',
          'src/machdep/sparc/simple_lock.c': '20007759a19d70306be9d96b830310cac006d850d1f3d1da0fbf1b6bb2bed165'}    # plan 1030: the added texts, pinned
PMAP1030 = {'src/machdep/sparc/pmap.h': '12c6f8190d74943bf7a1983c3e1071f1e420a5fed8b0ece5e79b857fe098afc0'}    # plan 1030: the changed header, pinned
STAGE_1030 = '08_build/runs/tools/m3p1030-stage'        # plan 1032: the stage the plan 1032 stage is checked against
STAGE_1030_SHA = '98169144346a2b50f1d89ce69cc3888fd45d6e329b7182e3cf5ebd3eff49fb2a'    # plan 1032: its pinned manifest
PS1032 = {'src/machdep/sparc/pmap.c': '30bd8af6294fab39433c3fde1ddc11d1aa8baac9f53354e746975de6ffdeb2ee',    # plan 1032: the added text and the changed one, pinned
          'src/machdep/sparc/pmap_srmmu.c': '7072cd055a3c30b74b5d0cdf4a2ec5d0185d0d18750796628ad4a430813b580b'}
STAGE_1032 = '08_build/runs/tools/m3p1032-stage'        # plan 1035: the stage the plan 1035 stage is checked against
STAGE_1032_SHA = '1b8d0abf16413e99a492bffdb87bffeca35418d372a2e2704067900cdc2dd615'    # plan 1035: its pinned manifest
PS1035 = {'src/machdep/sparc/atou.c': '7116395b899f0089cb134f5719cae59a2347d350869f93eb195d25b9376dd54d',    # plan 1035: the two added texts, pinned
          'src/machdep/sparc/prom.c': 'd8e5a188cb542708a59841fc3941f30de284495f790a1aba8eb01250173c8fca'}
STAGE_1035 = '08_build/runs/tools/m3p1035-stage'        # plan 1037: the stage the plan 1037 stage is checked against
STAGE_1035_SHA = '1a6c817b5ff6015621e78c429a2d75b511c72f6380d6f4645212f8ddfbd4b55b'    # plan 1037: its pinned manifest
PS1037 = {'src/machdep/sparc/autoconf.c': '6b5b7834260d9d2b9e1f93dd1857888bef6964ff97e3bf3a02e05721d372f46a'}    # plan 1037: the added text, pinned
STAGE_1037 = '08_build/runs/tools/m3p1037-stage'        # plan 1041: the stage the plan 1041 stage is checked against
STAGE_1037_SHA = '1c0c6247876357f0403c9c2cd92ad63db20d2ab28acecffb441f206f58fb86f7'    # plan 1041: its pinned manifest
PS1041 = {'src/machdep/sparc/fpu_sim.c': 'ba3acb50b86ab6146a77900f61bc485ea14a0db976d54d5b5fde9e3bfb0f711c',    # plan 1041: the added texts, pinned
          'src/machdep/sparc/map_alloc.c': 'afcb5ae17e78395dd15bae33958a4c4ad405f339e86ac890ac25a85c98c703e7'}
STAGE_1041 = '08_build/runs/tools/m3p1041-stage'        # plan 1044: the stage the plan 1044 stage is checked against
STAGE_1041_SHA = '4e0d73dda492cb2d1538f1b9ae0cf0ee2d91bb77158264f6025d6c3b099464f0'    # plan 1044: its pinned manifest
PS1044 = {'src/bsd/dev/sparc/BasicConsole.c': '53973d20ab397a6507ccfb699598d4595a5ddcf842742b328edcb9615f77b10d',    # plan 1044: the added texts, pinned
          'src/bsd/dev/sparc/FBConsole.c': '4c43f94f95cd39b8a5d31dd31c356db90243b52754c68055c552c129ab9005cb',
          'src/machdep/sparc/ev.c': '13ae12a17f66ee9433d02dd01c8b46e14546e10d83180a56a381f99479a841bf'}
STAGE_1044 = '08_build/runs/tools/m3p1044-stage'        # plan 1049: the stage the plan 1049 stage is checked against
STAGE_1044_SHA = 'ef294c1c149a0c2d9806afb05d3f18c156dc1be3d9a5675b7aac9ee3dcabde6d'    # plan 1049: its pinned manifest
PS1049 = {'src/conf/vers.c': '796001f91e41d4e066e548c05bedc59fab450fd0bda88a16f55c9be7fe273bcb',    # plan 1049: the four texts, pinned
          'src/bsd/kern/init_sysent.c': '48eca40a9eacd32198e2a0443c17e1a070a5f1615b13c516db80f2205097229b',
          'src/bsd/vfs/vfs_conf.c': 'c2dcedf7f50c1080fcf5acc2e6b10d45d8dbab983bee0b2f184d55acb04b4445',
          'src/bsd/dev/sparc/conf.c': 'b4c1e69e515f088fc4e75d9bbf2bc02c52c058dba41cb7e84c0934259102534e'}
STAGE_1049 = '08_build/runs/tools/m3p1049-stage'        # plan 1052: the stage the plan 1052 stage is checked against
STAGE_1049_SHA = '376445e3908850561a5d35fce3f5bcfa2fc03a7d838e84bf891fe991f60b33f4'    # plan 1052: its pinned manifest
PS1052 = {'src/driverkit/libDriver/Kernel/NXSpinLock.m': '2803b299d84462cfffc37da16ecca103d93fa5a1beca762f4f9a1958748cf243',    # plan 1052: the three 07 main files, pinned
          'src/driverkit/libDriver/Kernel/NXConditionLock.m': '14c148b6ad45a19a59a1ecbcbc6db7bce9d0f7c5904693256a898d57e1816d56',
          'src/driverkit/libDriver/Kernel/NXLock.m': 'cb6a86ffdb661d49cc11362a1e40fd43f6569c8065d0cff9e87576674a88aebe'}
STAGE_1052 = '08_build/runs/tools/m3p1052-stage'        # plan 1055: the stage the plan 1055 stage is checked against
STAGE_1052_SHA = '112116c64e42fb1db48326eda47c8ea7db7efcba9d7a9d7ce633270e9dfe2849'    # plan 1055: its pinned manifest
PS1055 = {                                               # plan 1055: the ten added files, pinned
    'components/driverkit-1/driverkit/IOBufDevice.h': '50ff42aa2dde57acaa5792bdfd2ee900595c58a8cdadf48de015baef6f0201db',
    'components/driverkit-1/driverkit/IODirectDevice.h': 'b1ee095829dc51bde598fcc62d4ade57fcdbfa06470dc21d6edf537010a4a7f7',
    'components/driverkit-1/driverkit/IONetbufQueue.h': '3633202e8c45d25c7d346a109c0be045f400db6fb1bb78e580a243000309306b',
    'components/driverkit-1/driverkit/IONetwork.h': '85dac70b161c289886aa1d8e0d97e71b12ee47cafdb3304d7bd6e7a7faf9145b',
    'components/driverkit-1/driverkit/kernelDriver.h': '4308796207f1541b0fafb74557f66c828fdd2f9789c537cc1924bc6fab700963',
    'src/driverkit/libDriver/Kernel/IOBufDevice.m': '8c666f499f8a05e6de4f334a8c0bedc5919527e142c89e8195e1ffe39caeacf2',
    'src/driverkit/libDriver/Kernel/IONetbufQueue.m': '43bac88b289d56cff8cdcb12002ef12eed9ba2824acf67ecc56619ece00bc64c',
    'src/driverkit/libDriver/Kernel/IONetwork.m': '88cbf154665c072c7d3ba3696f6482b7bddc4414e74829518bd1c0e83f26c636',
    'src/driverkit/libDriver/Kernel/devswAndVfssw.m': 'eb24870273afd8589081414af9ec711f4691b05ae73a60c993c11c2d4c6d2a61',
    'src/driverkit/libDriver/Kernel/generalFuncsPrivate.m': 'd5516f7782cf07f4da1947577ca37920a18110912e2683ea2e465cae37574a6e',
}
STAGE_1055 = '08_build/runs/tools/m3p1055-stage'        # plan 1057: the stage the plan 1057 stage is checked against
STAGE_1055_SHA = 'afb19bfab7f256306209af50acacf9e5d5bcce4058dd5d7003679f8b3c743163'    # plan 1057: its pinned manifest
PS1057 = {                                               # plan 1057: the sixteen added files, pinned
    'components/driverkit-1/driverkit/IODisk.h': '9a524a6cb042ac4763a553c503c6059749c196989453d3cb6dcd2126d1dcf9b5',
    'components/driverkit-1/driverkit/IOTokenRing.h': '8288e1e4a7851a15c8b0b330b612588c7ee3a24190e0f571796bcb019495dd1e',
    'components/driverkit-1/driverkit/SCSIDisk.h': 'b7bb28f7cb783592106d92c17f89ecf760b0b5742d89482eddbec29527217710',
    'components/driverkit-1/driverkit/SCSIDiskPrivate.h': '02045318d442cd3b57ee21831c9fdf6af2f569d6a4fc2643115d2d555fe8494b',
    'components/driverkit-1/driverkit/SCSIDiskThread.h': 'bc95128ea7ded042ca6a4a472ec8dd8e96233bc3f13147fa25eca7b30d4093e1',
    'components/driverkit-1/driverkit/SCSIDiskTypes.h': '62841cb33900d593f158c89c27d44c222df9c274d0ff14845fa8a5235a3f2aea',
    'components/driverkit-1/driverkit/SCSIStructInlines.h': '8952a1660faa6d37013a26257d1c1ce59e1e798f814f6f633f056a41f8141794',
    'components/driverkit-1/driverkit/align.h': '0552e846a3fe7375e8adb6a82a54419d8296b752b2e9daef50b8f6ac587d8554',
    'components/driverkit-1/driverkit/interruptMsg.h': 'b6397085a4e49aec8a45e4e0b5f21e54c32a08b967ff2f46d8453a20c061edf2',
    'components/driverkit-1/driverkit/kernelDiskMethods.h': '1d0fd6023f8491a3030124771cc15856ee50937d375a170fe19c9aaab75af92f',
    'components/driverkit-1/driverkit/scsiTypes.h': 'da8655261c1652d3da903a33d0583131e34310e6aead82689c22c804d8db57fb',
    'components/driverkit-1/driverkit/volCheck.h': '26ff40de2f8980fff250202dfc37d8796bbb07284509b438703969f9a03fe37c',
    'public_sdk/kernserv/queue.h': '449d846dc7c8051cd98707efeed36110b30c22866c0568e264aedebf2f13ae32',
    'src/bsd/dev/scsireg.h': 'da63c5cdd4bfb4785e6c674d86b6a3b74c7c24140f113f088eeb18c133549675',
    'src/driverkit/libDriver/Kernel/IOTokenRing.m': '3f6f7595658d0297894dbe485d5225cd14d41302f396c27f2f334d46d83cf29f',
    'src/driverkit/libDriver/Kernel/SCSIDiskThread.m': 'c46e622860f01d1feb43c93b1a61a337bd65c581a555bbf923734de1b9c41dc3',
}
STAGE_1057 = '08_build/runs/tools/m3p1057-stage'        # plan 1062: the stage the plan 1062 stage is checked against
STAGE_1057_SHA = '3c27e288086f8794fea96d5d6bed3ca575d1f7fbf5d9acbd42a6e24c576cda29'    # plan 1062: its pinned manifest
STAGE_1062 = '08_build/runs/tools/m3p1062-stage'        # plan 1069: the stage the plan 1069 stage is checked against
STAGE_1062_SHA = 'fe90aa7c280e4452347f82cc177ecc2df97fdad33d58e35556dbf3cc31911a66'    # plan 1069: its pinned manifest
STAGE_1069 = '08_build/runs/tools/m3p1069-stage'        # plan 1071: the stage the plan 1071 stage is checked against
STAGE_1069_SHA = '7a2913ee142a25d938ae826485c917059aefb933625ffa5e96d1a3092ca665c3'    # plan 1071: its pinned manifest
STAGE_1071 = '08_build/runs/tools/m3p1071-stage'        # plan 1073: the stage the plan 1073 stage is checked against
STAGE_1071_SHA = '01b88c74e9f8ab354d7632c3f23a3b198143499de73dde8f07c0fe1182992337'    # plan 1073: its pinned manifest
STAGE_1073 = '08_build/runs/tools/m3p1073-stage'        # plan 1077: the stage the plan 1077 stage is checked against
STAGE_1073_SHA = 'fc2e5a1247f255c12bec98c37fcfc504cec03291d8490f461386ba9304a198d1'    # plan 1077: its pinned manifest
STAGE_1077 = '08_build/runs/tools/m3p1077-stage'        # plan 1086: the stage the plan 1086 stage is checked against
STAGE_1077_SHA = '79c2bb56f821d5869100955bf4be3235601cf2c0fe119cee02aceba18855fa8b'    # plan 1086: its pinned manifest
STAGE_1086 = '08_build/runs/tools/m3p1086-stage'        # plan 1090: the stage the plan 1090 stage is checked against
STAGE_1086_SHA = '7b52c4b7696936bc6e9c3e1a41fa2f06b69feeaee9953adcb5c318ceef9522d0'    # plan 1090: its pinned manifest
STAGE_1090 = '08_build/runs/tools/m3p1090-stage'        # plan 1093: the stage the plan 1093 stage is checked against
STAGE_1090_SHA = '78416e52b91485673ef5fbd978221fcf18d5c6bf12b3fc85e71948a1ed4f59b8'    # plan 1093: its pinned manifest
STAGE_1093 = '08_build/runs/tools/m3p1093-stage'        # plan 1097: the stage the plan 1097 stage is checked against
STAGE_1093_SHA = '5b33de4ead3ac68162ffdb4a160172cf3b8d28e8d3749d6addb59585b2711f2b'    # plan 1097: its pinned manifest
STAGE_1097 = '08_build/runs/tools/m3p1097-stage'        # plan 1106: the stage the plan 1106 stage is checked against
STAGE_1097_SHA = 'efccb6fc4690bc8e1a1f79b49a6a54bac4325dd08edb29b2535aacc1ea10c935'    # plan 1106: its pinned manifest
STAGE_1106 = '08_build/runs/tools/m3p1106-base-stage'   # plan 1109: the stage (before refresh) the plan 1109 stage is checked against
STAGE_1106_SHA = '6afd3af28fc4e754afce07b72db5522b99b9a796e0db1dc02e5ae8a4e2ab6917'    # plan 1109: its pinned manifest
STAGE_1109 = '08_build/runs/tools/m3p1109-base-stage'   # plan 1111: the stage (before refresh) the plan 1111 stage is checked against
STAGE_1109_SHA = 'f30bab5cb4ab509435c8e04aa136353dd087c546fbe8a5f24c390c363218265d'    # plan 1111: its pinned manifest
STAGE_1111 = '08_build/runs/tools/m3p1111-base-stage'   # plan 1113: the stage (before refresh) the plan 1113 stage is checked against
STAGE_1111_SHA = '5e918eaf40e7b8d82ab1f8d198521330034b3cba4eb1dc24ce6844cf223ebb27'    # plan 1113: its pinned manifest
STAGE_1113 = '08_build/runs/tools/m3p1113-base-stage'   # plan 1118: the stage (before refresh) the plan 1118 stage is checked against
STAGE_1113_SHA = '2ac4c89ffaaefa358f948de389c6e8ae566adb691d1f9d7fb376aaf2e1a5c9b1'    # plan 1118: its pinned manifest
STAGE_1118 = '08_build/runs/tools/m3p1118-base-stage'   # plan 1120: the stage (before refresh) the plan 1120 stage is checked against
STAGE_1118_SHA = '92dcbce3388d2f606e4f1dfdba48371fa69e3e819e3dfc5f57b22de6143e0e10'    # plan 1120: its pinned manifest
STAGE_1120 = '08_build/runs/tools/m3p1120-base-stage'   # plan 1123: the stage (before refresh) the plan 1123 stage is checked against
STAGE_1120_SHA = 'd3ec7555ed43b2387209141e591f314b6d360a6a90d255c11fa87431ee50b5dd'    # plan 1123: its pinned manifest
STAGE_1123 = '08_build/runs/tools/m3p1123-base-stage'   # plan 1126: the stage (before refresh) the plan 1126 stage is checked against
STAGE_1123_SHA = '7dacc225568ca6c0663e8980c01620fb6e8e12a6a3d34fb2d0c326b11db23ff9'    # plan 1126: its pinned manifest
STAGE_1126 = '08_build/runs/tools/m3p1126-base-stage'   # plan 1127: the stage (before refresh) the plan 1127 stage is checked against
STAGE_1126_SHA = 'd2d00533297455b9b91d1ec7829b0bbda9f6c638023eb0097deed6143f17b28a'    # plan 1127: its pinned manifest
STAGE_1127 = '08_build/runs/tools/m3p1127-base-stage'   # plan 1128: the stage (before refresh) the plan 1128 stage is checked against
STAGE_1127_SHA = '1cd1f278af27cb5073776b50ac018f12eda842fd36d86c1e4cb740b5cf3480ec'    # plan 1128: its pinned manifest
STAGE_1128 = '08_build/runs/tools/m3p1128-base-stage'   # plan 1131: the stage (before refresh) the plan 1131 stage is checked against
STAGE_1128_SHA = 'a9727a6811b82e68809fb5fd4cfb914e18f94f112132f22dee3c02a0f13e50f2'    # plan 1131: its pinned manifest
STAGE_1131 = '08_build/runs/tools/m3p1131-base-stage'   # plan 1132: the stage (before refresh) the plan 1132 stage is checked against
STAGE_1131_SHA = '3c8af8fd5a5a6c04f82f16fc6d893fd1f6e9fcb4f4cce80db79e47620677988e'    # plan 1132: its pinned manifest
DSS_1071 = ('src/driverkit/driverServerServer.c', '07_kernel/v183.34/sparc/src/driverkit/driverServerServer.c',
            '8c8765876a4980657ad26c459d8187ac88e98414f8f014fe0851abad5b9250bc')    # plan 1071: the SPARC MIG output
NOTICE1020 = {                                          # plan 1020 (D358): the texts with notices, pinned (code tokens as in m3p1018-stage)
    'src/bsd/dev/sparc/zs_async.c': '9ce3f37cd35505cdb5296cb73fcf966d0f80e7f9c418d5e6a1ef1af0bfdfc21e',
    'src/bsd/kern/kern_exec.c': '367f9e48bc91f42dc07cde0c32d614edb9e7b59279f0018ab0c0379916d2fb25',
    'src/bsd/kern/kern_proc.c': '209e8e0588492ae7b2c41e5c7cb05955313088ac9922c0f34c032f7221878b30',
    'src/bsd/net/if_vtrip.c': '5104b7066a47a2cf07462f8798f638d1e489a399cf158ddff57ac2662d5db0d2',
    'src/kern/mach_loader.c': 'f0aae23752a72164a6637045f856d097ab0c768aa83201dd68d11b6ba5b7e948',
    'src/kern/miniMon.c': 'a75882b608e1ff4322184dea664d70c498b5ff3d50c6060c20cf61f950c1bd2c',
    'src/machdep/i386/mem.c': '6669e4f0d0364b0a943bf889a3bfd3919dd93833e3c09be0dd01e4f995b2a4d3',
    'src/machdep/sparc/pcb.c': '708a7d1c2a5b172b3ef7281879b856235145f83f713344f4b2b4ce7b4332fb7f',
    'src/machdep/sparc/unix_signal.c': '362344a49bc2f2b1ec88cad91114ee6b2a6b8920a94d6ea9de37994466b2b8db',
    'src/machdep/sparc/unix_startup.c': '0a140708497e86a46df5b4156ba97e58e078d5a7487b7f12633515bb730f8d43',
    'src/vm/vnode_pager.c': 'ce3463300c97187a570f86eed37ec12c01f8f62123f335d68b32620f9b62705e',
}
LIBC_DIR = 'src/machdep/i386/libc/'
# plan 935: per file the pinned 07 main file (SHA, lines), the frozen probe stage, its file SHA, the probe plan number, the marker line
LIBC = {'index': ('edcc1e23e58d421d3de5d60345d83f5290af16aa094356e552702441899603d2', 46, '08_build/runs/tools/m4p933-v2-stage',
                  '4503d294c6a3cf11c9a8cd84bc98dd23a25841e4c367640f16169e7d175480d1', 933, 41),
        'strchr': ('f3b7ee0f41fd81a13b4f919eec5308a8a762baf6ae2a6d983bb0104346be05eb', 46, '08_build/runs/tools/m4p933-v2-stage',
                   'e173de748743a91c9b598a8c63a98929f45ccd9cb3cd1b22fa12f611d505495b', 933, 41),
        'strrchr': ('285b129f749a3f5d6e18819f1b249898951e79011fb9d3ec524411132c2a2533', 49, '08_build/runs/tools/m4p933-v2-stage',
                    '5f0f97c361ea3add0ff29740cc0e9d562ee1a5ddd26da4579a14f7515bddc878', 933, 42),
        'memchr': ('c4b34403ee290a90ffa67019ec3b4e9faa0241b0a5c85bd3d9bec810b6110932', 54, '08_build/runs/tools/m4p933-v2-stage',
                   '74ff72c6c52640ad53d0597217ee475cc1e0fb485461dffab57817ad12d0a681', 933, 38),
        'strncat': ('fca3c8b0285cd08ffb9cc35dafbb23951c00d976b5620d370d4f8a8d6af0fee5', 55, '08_build/runs/tools/m4p934-s01-stage',
                    'd101f443c989604ec26ae0f3c41029cea6578795f03308db9545494d1c2ebb59', 934, 38)}
LIBC_MEMCHR_SIG = 'void *memchr(const void *str, int sm, unsigned long n)'
LIBC_SCCS = '@(#)strncat.c 1.5 88/02/08 SMI'


def libc_build(stem, main_text, n):
    """plan 935: the SPARC overlay text of a libc file with marker plan n (SPARC), made from the pinned 07 main file text: plan 933 v2
    (index, strchr, strrchr: a local char c = ch; memchr: the C body authored from the original bytes) or plan 934 s01 (strncat: the
    static char sccsid[] line)."""
    import hashlib
    assert stem in LIBC, 'not a plan 935 libc overlay'
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == LIBC[stem][0] and main_text.count('\n') == LIBC[stem][1], 'pinned 07 main file'
    assert 'plan 93' not in main_text and 'sparc' not in main_text, 'anchors'
    tag = 'plan %d (SPARC)' % n
    if stem in ('index', 'strchr', 'strrchr'):
        sig = ('char *%s(char *str, int ch)\n{\n' % stem) if stem != 'strrchr' else 'char *\nstrrchr(const char *str, int ch)\n{\n'
        assert main_text.count(sig) == 1 and main_text.count('if (str[0] == ch)') == 1, 'anchors'
        line = '    char c = ch;\t/* %s: the SPARC original narrows ch to char (sll/sra 24); authored from the bytes (D024) */\n' % tag
        t = main_text.replace(sig, sig + line + ('\n' if stem != 'strrchr' else ''), 1).replace('if (str[0] == ch)', 'if (str[0] == c)', 1)
    elif stem == 'memchr':
        assert main_text.count(LIBC_MEMCHR_SIG) == 1 and main_text.rstrip().endswith('return res;\n}'), 'anchors'
        a = main_text.index(LIBC_MEMCHR_SIG)
        body = ['{', '    const char *p = str;', '    char c = sm;', '    int i = n;', '', '    while (--i >= 0)', '\tif (*p++ == c)',
                '\t    return (void *) (p - 1);', '    return (void *) 0;', '}', '']
        t = (main_text[:a] + LIBC_MEMCHR_SIG + '\t/* %s: the x86 asm body replaced; authored from the SPARC original bytes (D024) */\n' % tag
             + '\n'.join(body))
    else:
        assert stem == 'strncat'
        anchor = ' */\n\n\nchar *\nstrncat('
        assert main_text.count(anchor) == 1 and 'sccsid' not in main_text, 'anchors'
        line = 'static char sccsid[] = "%s";\t/* %s: the SPARC original\'s __data string at 0xf010a7a0 (bytes, D024/D241) */' % (LIBC_SCCS, tag)
        t = main_text.replace(anchor, ' */\n\n' + line + '\n\nchar *\nstrncat(', 1)
    assert t.count(tag) == 1 and [i + 1 for i, l in enumerate(t.split('\n')) if tag in l] == [LIBC[stem][5]]
    return t


def libc_restore(stem, overlay, main):
    """plan 935: the 07 main file (bytes) when the overlay is exactly libc_build(stem, main, 935); otherwise None."""
    try:
        built = libc_build(stem, main.decode('latin1'), 935).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def libc_number_back(stem, overlay):
    """plan 935: the overlay with plan 935 (SPARC) set back to the probe plan (933 or 934); None unless the one marker is on the
    pinned line, no other text holds plan 935 and no text holds plan 933 or plan 934."""
    L = overlay.split(b'\n')
    if ([i + 1 for i, l in enumerate(L) if b'plan 935 (' in l] != [LIBC[stem][5]] or overlay.count(b'plan 935') != 1
            or b'plan 933' in overlay or b'plan 934' in overlay):
        return None
    return overlay.replace(b'plan 935 (SPARC)', b'plan %d (SPARC)' % LIBC[stem][4])


def ufsalloc_build(main_text, m68k_text, n):
    """plan 863: the SPARC overlay text with marker plan n (SPARC), made from the plan 452 m68k overlay: its unmarked lines
    must be the 07 main file; in its 64 marked lines only the directives (#ifndef/#if m68k -> sparc), the marker and the
    words 'the m68k original' / 'on m68k' change; no 'm68k' may remain."""
    L, O = main_text.split('\n'), m68k_text.split('\n')
    mark = 'plan 452 (m68k)'
    mk = [i for i, l in enumerate(O) if mark in l]
    assert len(mk) == 64 and [l for i, l in enumerate(O) if i not in set(mk)] == L, 'the m68k overlay is not 07 + 64 marked lines'
    subs = [('#ifndef\tm68k', '#ifndef\tsparc'), ('#if\tm68k', '#if\tsparc'), (mark, 'plan %d (SPARC)' % n), ('the m68k original', 'the SPARC original'),
            ('on m68k', 'on SPARC')]
    out = list(O)
    for i in mk:
        l = O[i]
        for a, b in subs:
            l = l.replace(a, b)
        out[i] = l
    assert not any('m68k' in l for l in out) and sum(('plan %d (SPARC)' % n) in l for l in out) == 64
    for a, b in subs[:2]:
        assert sum(O[i].startswith(a) for i in mk) == sum(out[i].startswith(b) for i in mk) > 0, a
    assert all(not l.startswith('#if') or l.startswith(('#ifndef\tsparc', '#if\tsparc')) for l in (out[i] for i in mk))
    return '\n'.join(out)


def ufsalloc_restore(overlay, main, m68k):
    """plan 863: the 07 main file (bytes) when the overlay is exactly ufsalloc_build(main, m68k, 863); otherwise None."""
    try:
        built = ufsalloc_build(main.decode('latin1'), m68k.decode('latin1'), 863).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def ufsinode_build(main_text):
    """plan 861: the overlay text made from the 07 main file text: UI_LINES inserted around lines 471, 646 and 653-654 of
    the 07 file (the plan 860 i02 form with the plan 861 marker); every anchor is checked."""
    L = main_text.split('\n')
    assert all(L[k - 1] == v for k, v in UI_ANCH.items()) and sum('byte_swap_inode' in l for l in L) == 2, 'anchors'
    I = UI_LINES
    L = L[:652] + I[8:12] + L[652:654] + I[12:13] + L[654:]
    L = L[:645] + I[4:7] + [L[645]] + I[7:8] + L[646:]
    L = L[:470] + I[0:3] + [L[470]] + I[3:4] + L[471:]
    return '\n'.join(L)


def ufsinode_restore(overlay, main):
    """plan 861: the 07 main file (bytes) when the overlay is exactly ufsinode_build(main); otherwise None."""
    try:
        built = ufsinode_build(main.decode('latin1')).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def ufsinode_probe_form(text):
    """plan 861: the overlay text with its 13 marked lines replaced whole by the plan 860 lines."""
    L = text.split('\n')
    assert [L[k - 1] for k in UI_POS] == UI_LINES
    for k, v in zip(UI_POS, UI_LINES860):
        L[k - 1] = v
    return '\n'.join(L)


def ufsdir_restore(overlay, main):
    """plan 859: the 07 main file when the overlay is exactly main with UD_A after main line 77 and UD_B after main line 91
    (whole lines, bytes; no other line carries the plan 859 marker); otherwise None."""
    m = main.split(b'\n')
    o = overlay.split(b'\n')
    if overlay.count(b'plan 859 (SPARC)') != 7 or len(o) != len(m) + 7:
        return None
    if o[77:78] != UD_A or o[92:98] != UD_B or o[:77] + o[78:92] + o[98:] != m:
        return None
    return b'\n'.join(o[:77] + o[78:92] + o[98:])


def ufsdir_probe_form(overlay):
    """plan 859: the overlay (bytes) with its seven marked lines replaced whole by the plan 858 lines."""
    o = overlay.split(b'\n')
    assert o[77:78] == UD_A and o[92:98] == UD_B
    return b'\n'.join(o[:77] + UD_A858 + o[78:92] + UD_B858 + o[98:])


def ufsvn_build(main_text):
    """plan 857: the overlay text made from the 07 main file text: lines 399-400 and 402-403 (rwip byte swap) each between
    UV_GUARD and UV_ENDG; lines 1640-1690 (both ufs_pagein branches) become UV_NOTE and lines 1665-1689 one tab less
    indented, every non-blank one with the UV_M suffix (07 line numbers, the later range first)."""
    L = main_text.split('\n')
    assert (L[398], L[399], L[400], L[401], L[402]) == (UV_IF_IN, UV_SW_IN, UV_UIO, UV_IF_OUT, UV_SW_OUT), 'rwip anchors'
    assert (L[1639], L[1662], L[1664], L[1688], L[1689]) == (UV_HEAD, UV_ELSE, UV_LASTR, UV_BRELSE, '\t\t}'), 'pagein anchors'
    assert L.count(UV_HEAD) == 1 and sum('byte_swap_dir_block' in l for l in L) == 2 and sum('breadDirect' in l for l in L) == 2
    body = [l[1:] if l.startswith('\t') else l for l in L[1664:1689]]
    body = [l + UV_M if l.strip() else l for l in body]
    L = L[:1639] + [UV_NOTE] + body + L[1690:]
    return '\n'.join(L[:398] + [UV_GUARD] + L[398:400] + [UV_ENDG] + [L[400]] + [UV_GUARD] + L[401:403] + [UV_ENDG] + L[403:])


def ufsvn_restore(overlay, main):
    """plan 857: the 07 main file (bytes) when the overlay is exactly ufsvn_build(main); otherwise None."""
    try:
        built = ufsvn_build(main.decode('latin1')).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def ufsvn_probe_form(text):
    """plan 857: the overlay text in the plan 856 u02 form: the guard, endif and note lines replaced whole by the plan 856
    lines first, then the exact UV_M suffix removed (the other order leaves the endif lines wrong)."""
    sw = {UV_GUARD: UV_GUARD856, UV_ENDG: UV_ENDG856, UV_NOTE: UV_NOTE856}
    return tail_off('\n'.join(sw.get(l, l) for l in text.split('\n')), UV_M)


def vfsbio_restore(overlay, main):
    """plan 855: the 07 main file when the overlay is exactly main with VB_OPEN after main line 159 and VB_CLOSE after
    main line 320 (whole lines, bytes; no other line carries the plan 855 marker); otherwise None."""
    m = main.split(b'\n')
    o = overlay.split(b'\n')
    if overlay.count(b'plan 855 (SPARC)') != 2 or len(o) != len(m) + 2:
        return None
    if o[159] != VB_OPEN or o[321] != VB_CLOSE or o[:159] + o[160:321] + o[322:] != m:
        return None
    return b'\n'.join(o[:159] + o[160:321] + o[322:])


def nfsvn_build(main_text):
    """plan 853: the overlay text made from the 07 main file text: line 486 in the _rwvp comparison order; lines 2227-2284
    (both nfs_pagein branches) become one note line and lines 2263-2283 one tab less indented (every non-blank changed line
    marked; blank lines as in plan 851 n03)."""
    L = main_text.split('\n')
    assert (L[2226], L[2255], L[2257], L[2262], L[2282], L[2283]) == (NV_HEAD, NV_ELSE, NV_INCORE, NV_LASTR, NV_BRELSE, '\t\t}'), 'anchors'
    assert L[2225] == '\t\terror = 0;' and L.count(NV_HEAD) == 1 and L.count(NV_ELSE) == 1 and L.count(NV_INCORE) == 1
    assert L[485] == NV_RW_OLD and L.count(NV_RW_OLD) == 1, L[485]
    body = [l[1:] if l.startswith('\t') else l for l in L[2262:2283]]                  # lines 2263-2283
    body = [l + NV_M if l.strip() else l for l in body]
    out = L[:2226] + [NV_NOTE] + body + L[2284:]
    out[485] = NV_RW_NEW
    return '\n'.join(out)


def nfsvn_restore(overlay, main):
    """plan 853: the 07 main file (bytes) when the overlay is exactly nfsvn_build(main); otherwise None."""
    try:
        built = nfsvn_build(main.decode('latin1')).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def xdrmem_build(main_text):
    """plan 850: the overlay text made from the 07 main file text: lines 80 and 93 become the alignment check, the bcopy
    branch, else and the 07 line indented once more; two lines after line 156 (every changed line marked)."""
    L = main_text.split('\n')
    assert (L[79], L[92], L[155]) == (XM_GETL, XM_PUTL, XM_INL) and L.count(XM_GETL) == L.count(XM_PUTL) == L.count(XM_INL) == 1
    chk = '\tif (((int)xdrs->x_private & 3) || ((int)lp & 3))' + XM_M
    g = [chk, '\t\tbcopy(xdrs->x_private, (caddr_t)lp, sizeof(long));' + XM_M, '\telse' + XM_M, '\t' + XM_GETL + XM_M]
    p = [chk, '\t\tbcopy((caddr_t)lp, xdrs->x_private, sizeof(long));' + XM_M, '\telse' + XM_M, '\t' + XM_PUTL + XM_M]
    i = [XM_INL, '\t\tif ((int)xdrs->x_private & 3)' + XM_M, '\t\t\treturn (0);' + XM_M]
    return '\n'.join(L[:79] + g + L[80:92] + p + L[93:155] + i + L[156:])


def xdrmem_restore(overlay, main):
    """plan 850: the 07 main file (bytes) when the overlay is exactly xdrmem_build(main); otherwise None."""
    try:
        built = xdrmem_build(main.decode('latin1')).encode('latin1')
    except AssertionError:
        return None
    return main if overlay == built else None


def tail_off(text, mark):
    """plan 850: text with the exact line-end suffix mark removed from every line (no other normalisation)."""
    return '\n'.join(l[:-len(mark)] if l.endswith(mark) else l for l in text.split('\n'))


def specvn_view_expected(arch):
    """plan 848: the plan 847 s01 file of arch without its padding line 247 (the 183.34 side expected from view())."""
    s = open(os.path.join(SV_PROBE % arch, SV), encoding='latin1').read().split('\n')
    assert s[246] == SV_PROBE_LINE and s.count(SV_PROBE_LINE) == 1
    return '\n'.join(s[:246] + s[247:])


def minimon_restore(overlay, main):
    """plan 846: the 07 main file when the overlay is exactly main with lines 159, 160 and 217 replaced by MM_LINES (whole
    lines, bytes; the plan 846 marker on exactly two lines); otherwise None."""
    m = main.split(b'\n')
    o = overlay.split(b'\n')
    if overlay.count(b'plan 846 (SPARC)') != 2 or len(o) != len(m):
        return None
    if any(o[k] != v for k, v in MM_LINES.items()):
        return None
    if any(o[k] != m[k] for k in range(len(m)) if k not in MM_LINES):
        return None
    return b'\n'.join(m[k] if k in MM_LINES else o[k] for k in range(len(o)))


def dsort_restore(overlay, main):
    """plan 841: the 07 main file when the overlay is exactly main with DS_OPEN before main line 55 and DS_CLOSE after
    main line 134 (whole lines, bytes; no other line carries the plan 841 marker); otherwise None."""
    m = main.split(b'\n')
    o = overlay.split(b'\n')
    if overlay.count(b'plan 841 (SPARC)') != 2 or len(o) != len(m) + 2:
        return None
    if o[54] != DS_OPEN or o[135] != DS_CLOSE or o[:54] + o[55:135] + o[136:] != m:
        return None
    return b'\n'.join(o[:54] + o[55:135] + o[136:])


def uname_restore(overlay, main):
    """plan 839: the overlay with its one marked line replaced by main lines 51-76 (bytes); None when the overlay is not
    exactly main with those lines replaced by UN_LINE."""
    m = main.split(b'\n')
    o = overlay.split(b'\n')
    if o.count(UN_LINE) != 1 or overlay.count(b'plan 839 (SPARC)') != 1 or o != m[:50] + [UN_LINE] + m[76:]:
        return None
    return b'\n'.join(o[:50] + m[50:76] + o[51:])


def with_net2_notice(probe_text):
    """plan 837: the plan 836 y01 file with the Net/2 notice (its lines 1-34) after line 19 (the 183.34 side expected)."""
    p = probe_text.split('\n')
    n = open(NET2_TO, encoding='latin1').read().split('\n')[:34]
    assert p[18] == ' */' and n[0] == '/*' and n[33] == ' */'
    return '\n'.join(p[:19] + n + p[19:])
PROBE_821 = '08_build/runs/tools/m5p821-%s/%s/src'      # plan 822: plan 821 variant stage copies (arch, vid)
VID_821 = {'V1': 'v01', 'V3': 'v03', 'V4': 'v04', 'V5': 'v05', 'V6': 'v06', 'V8a': 'v09', 'V9.4': 'v15', 'V2': 'v02'}
sha = P.sha


# ---- pure parts (tested by test_stage_sparc.py) ----
def strip_comments(text):
    """C comments and // comments removed (no string literals in these headers)."""
    text = re.sub(r'/\*.*?\*/', ' ', text, flags=re.S)
    return re.sub(r'//[^\n]*', '', text)


def tokens(text):
    """preprocessing tokens with include-guard lines dropped: '#ifndef _X_', '#define _X_ [1]' of the first
    #ifndef and the last #endif of the file when that #ifndef opens a guard."""
    ls = [l.strip() for l in strip_comments(text).split('\n')]
    ls = [l for l in ls if l]
    if len(ls) >= 3:
        m = re.match(r'#\s*ifndef\s+(_\w+_)$', ls[0])
        n = re.match(r'#\s*define\s+(_\w+_)(\s+1)?$', ls[1])
        if m and n and m.group(1) == n.group(1) and re.match(r'#\s*endif$', ls[-1]):
            ls = ls[2:-1]
    out = []
    for l in ls:
        out += re.findall(r'[A-Za-z_]\w*|0x[0-9a-fA-F]+|\d+|"[^"]*"|<[^>\s]*>|##|#|\\|\S', l)
    return out


def darwin_block(text):
    """lines between '/* (Darwin) begin: ... */' and '/* (Darwin) end */'."""
    ls = text.split('\n')
    a = [i for i, l in enumerate(ls) if l.startswith('/* (Darwin) begin:')]
    b = [i for i, l in enumerate(ls) if l == '/* (Darwin) end */']
    assert len(a) == 1 and len(b) == 1 and a[0] < b[0]
    return ls[a[0] + 1:b[0]]


def sparc_include(text):
    inc = re.findall(r'^#include "machdep/sparc/(\w+)\.h"', text, re.M)
    assert len(inc) == 1, inc
    return inc[0]


def rename_line(line):
    assert line.count(OLD) <= 1, line
    return line.replace(OLD, NEW)


# ---- file parts ----
def overlay_kind(rel, common, plan):
    """plan 828: 'skip', 'common' (a 183.34 common .c), 'sparc_c' (a registered SPARC overlay .c) or 'header' for an
    overlay path; eligibility is decided before the .c ban, an unregistered .c is refused."""
    assert not common or rel in C18.COMMON, ('common overlay file not registered in common_18334.COMMON', rel)   # plan 832: as stage_m68k
    if common and rel in C18.COMMON:                  # plan 822 (D186): eligibility before the .c rule
        if plan < C18.COMMON[rel][2]:                 # plan 824: the file's first plan
            return 'skip'
        assert rel.startswith('src/') and (rel.endswith('.c') or (plan >= 832 and rel.endswith('.h'))), rel   # plan 832: or .h
        return 'common'
    if not common and rel in SPARC_C:                 # plan 828 (D190)
        if plan < SPARC_C[rel]:
            return 'skip'
        assert rel.startswith('src/') and (rel.endswith('.c') or (SPARC_C[rel] >= 941 and rel.endswith('.s')) or (SPARC_C[rel] >= 1073 and rel.endswith('.m'))), rel   # plan 941: or .s; plan 1073: or .m
        return 'sparc_c'
    assert rel.startswith(('generated/', 'src/')) and not rel.endswith(('.c', '.s', '.m')), rel           # plan 941: no unregistered .s; plan 1073: nor .m
    if plan < OVLFROM.get(rel, 811):                  # plan 815: files of a later plan are not staged
        return 'skip'
    return 'header'


def overlay_files(root):
    if not os.path.isdir(root):
        return []
    out = []
    for r, ds, fs in os.walk(root):
        ds.sort()
        for f in sorted(fs):
            p = os.path.join(r, f)
            rel = os.path.relpath(p, root)
            assert not os.path.islink(p), p
            out.append((rel, p))
    return out


def cmd_stage(stage):
    bm = json.load(open(BASE + '.manifest.json'))
    for e in bm['files']:
        assert sha(os.path.join(BASE, e[0])) == e[2], e[0]
    assert not os.path.exists(stage), stage
    shutil.copytree(BASE, stage, symlinks=True)
    ent = collections.OrderedDict((e[0], list(e[:3])) for e in bm['files'])
    replaced, added = [], []
    for root in OVL:
        common = root.endswith('/common')
        for rel, src in overlay_files(root):
            kind = overlay_kind(rel, common, PLAN)           # plan 828: one rule for all overlay paths
            if kind == 'skip':
                continue
            if kind == 'common':
                import stage_m68k
                stage_m68k.check_derived(rel, src, C18.COMMON_MARKERS)
            q = os.path.join(stage, rel)
            (replaced if os.path.exists(q) else added).append(rel)
            if os.path.exists(q):
                os.chmod(q, 0o644)
                os.remove(q)
            os.makedirs(os.path.dirname(q), exist_ok=True)
            shutil.copyfile(src, q)
            ent[rel] = [rel, src, sha(q)]
    for rel in sorted(k for k, v in MAIN_07.items() if PLAN >= v):   # plan 1052 (D390): 07 main-tree files, unchanged
        src = os.path.join('07_kernel', rel)
        q = os.path.join(stage, rel)
        assert rel.startswith('src/') and rel not in ent and not os.path.exists(q), rel
        assert not any(os.path.exists(os.path.join(root, rel)) for root in OVL), rel
        os.makedirs(os.path.dirname(q), exist_ok=True)
        shutil.copyfile(src, q)
        added.append(rel)
        ent[rel] = [rel, src, sha(q)]
    more = {k: v for t in (ADD_07, ADD_1057, ADD_1062, ADD_1069, ADD_1071, ADD_1073, ADD_1077, ADD_1086) for k, v in t.items() if PLAN >= v[1]}   # a later table wins
    for rel in sorted(more):                                # plans 1055 (D393), 1057 (D395), 1062 (D396), 1069 (D398), 1071 (D400), 1073 (D402), 1077 (D407) and 1086 (D413): more 07 files, unchanged
        src = more[rel][0]
        q = os.path.join(stage, rel)
        assert rel not in ent and not os.path.exists(q) and not any(os.path.exists(os.path.join(root, rel)) for root in OVL), rel
        os.makedirs(os.path.dirname(q), exist_ok=True)
        shutil.copyfile(src, q)
        added.append(rel)
        ent[rel] = [rel, src, sha(q)]
    on_disk = sorted(os.path.relpath(os.path.join(r, f), stage) for r, _, fs in os.walk(stage) for f in fs)
    assert on_disk == sorted(ent), 'stage content differs from manifest'
    for e in ent.values():
        assert sha(os.path.join(stage, e[0])) == e[2], e[0]
    if PLAN >= 815:
        ts = STAGE_1131 if PLAN >= 1132 else STAGE_1128 if PLAN >= 1131 else STAGE_1127 if PLAN >= 1128 else STAGE_1126 if PLAN >= 1127 else STAGE_1123 if PLAN >= 1126 else STAGE_1120 if PLAN >= 1123 else STAGE_1118 if PLAN >= 1120 else STAGE_1113 if PLAN >= 1118 else STAGE_1111 if PLAN >= 1113 else STAGE_1109 if PLAN >= 1111 else STAGE_1106 if PLAN >= 1109 else STAGE_1097 if PLAN >= 1106 else STAGE_1093 if PLAN >= 1097 else STAGE_1090 if PLAN >= 1093 else STAGE_1086 if PLAN >= 1090 else STAGE_1077 if PLAN >= 1086 else STAGE_1073 if PLAN >= 1077 else STAGE_1071 if PLAN >= 1073 else STAGE_1069 if PLAN >= 1071 else STAGE_1062 if PLAN >= 1069 else STAGE_1057 if PLAN >= 1062 else STAGE_1055 if PLAN >= 1057 else STAGE_1052 if PLAN >= 1055 else STAGE_1049 if PLAN >= 1052 else STAGE_1044 if PLAN >= 1049 else STAGE_1041 if PLAN >= 1044 else STAGE_1037 if PLAN >= 1041 else STAGE_1035 if PLAN >= 1037 else STAGE_1032 if PLAN >= 1035 else STAGE_1030 if PLAN >= 1032 else STAGE_1028 if PLAN >= 1030 else STAGE_1026 if PLAN >= 1028 else STAGE_1023 if PLAN >= 1026 else STAGE_1020 if PLAN >= 1023 else STAGE_1018 if PLAN >= 1020 else STAGE_1009 if PLAN >= 1018 else STAGE_1005 if PLAN >= 1009 else STAGE_1003 if PLAN >= 1005 else STAGE_1000 if PLAN >= 1003 else STAGE_996 if PLAN >= 1000 else STAGE_994 if PLAN >= 996 else STAGE_992 if PLAN >= 994 else STAGE_989 if PLAN >= 992 else STAGE_987 if PLAN >= 989 else STAGE_981 if PLAN >= 987 else STAGE_979 if PLAN >= 981 else STAGE_977 if PLAN >= 979 else STAGE_974 if PLAN >= 977 else STAGE_972 if PLAN >= 974 else STAGE_968 if PLAN >= 972 else STAGE_966 if PLAN >= 968 else STAGE_964 if PLAN >= 966 else STAGE_961 if PLAN >= 964 else STAGE_959 if PLAN >= 961 else STAGE_957 if PLAN >= 959 else STAGE_953 if PLAN >= 957 else STAGE_950 if PLAN >= 953 else STAGE_948 if PLAN >= 950 else STAGE_946 if PLAN >= 948 else STAGE_943 if PLAN >= 946 else STAGE_941 if PLAN >= 943 else STAGE_939 if PLAN >= 941 else STAGE_935 if PLAN >= 939 else STAGE_930 if PLAN >= 935 else STAGE_928 if PLAN >= 930 else STAGE_925 if PLAN >= 928 else STAGE_923 if PLAN >= 925 else STAGE_921 if PLAN >= 923 else STAGE_915 if PLAN >= 921 else STAGE_912 if PLAN >= 915 else STAGE_910 if PLAN >= 912 else STAGE_908 if PLAN >= 910 else STAGE_906 if PLAN >= 908 else STAGE_904 if PLAN >= 906 else STAGE_901 if PLAN >= 904 else STAGE_899 if PLAN >= 901 else STAGE_896 if PLAN >= 899 else STAGE_893 if PLAN >= 896 else STAGE_888 if PLAN >= 893 else STAGE_886 if PLAN >= 888 else STAGE_884 if PLAN >= 886 else STAGE_882 if PLAN >= 884 else STAGE_880 if PLAN >= 882 else STAGE_876 if PLAN >= 880 else STAGE_874 if PLAN >= 876 else STAGE_872 if PLAN >= 874 else STAGE_870 if PLAN >= 872 else STAGE_867 if PLAN >= 870 else STAGE_865 if PLAN >= 867 else STAGE_863 if PLAN >= 865 else STAGE_861 if PLAN >= 863 else STAGE_859 if PLAN >= 861 else STAGE_857 if PLAN >= 859 else STAGE_855 if PLAN >= 857 else STAGE_853 if PLAN >= 855 else STAGE_850 if PLAN >= 853 else STAGE_848 if PLAN >= 850 else STAGE_846 if PLAN >= 848 else STAGE_841 if PLAN >= 846 else STAGE_839 if PLAN >= 841 else STAGE_837 if PLAN >= 839 else STAGE_834 if PLAN >= 837 else STAGE_832 if PLAN >= 834 else STAGE_830 if PLAN >= 832 else (STAGE_828 if PLAN >= 830 else (STAGE_824 if PLAN >= 828 else (STAGE_822 if PLAN >= 824 else (STAGE_815 if PLAN >= 822 else TEST_STAGE_815))))
        pre = (precheck_1132(stage, ent) if PLAN >= 1132 else precheck_1131(stage, ent) if PLAN >= 1131 else precheck_1128(stage, ent) if PLAN >= 1128 else precheck_1127(stage, ent) if PLAN >= 1127 else precheck_1126(stage, ent) if PLAN >= 1126 else precheck_1123(stage, ent) if PLAN >= 1123 else precheck_1120(stage, ent) if PLAN >= 1120 else precheck_1118(stage, ent) if PLAN >= 1118 else precheck_1113(stage, ent) if PLAN >= 1113 else precheck_1111(stage, ent) if PLAN >= 1111 else precheck_1109(stage, ent) if PLAN >= 1109 else precheck_1106(stage, ent) if PLAN >= 1106 else precheck_1097(stage, ent) if PLAN >= 1097 else precheck_1093(stage, ent) if PLAN >= 1093 else precheck_1090(stage, ent) if PLAN >= 1090 else precheck_1086(stage, ent) if PLAN >= 1086 else precheck_1077(stage, ent) if PLAN >= 1077 else precheck_1073(stage, ent) if PLAN >= 1073 else precheck_1071(stage, ent) if PLAN >= 1071 else precheck_1069(stage, ent) if PLAN >= 1069 else precheck_1062(stage, ent) if PLAN >= 1062 else precheck_1057(stage, ent) if PLAN >= 1057 else precheck_1055(stage, ent) if PLAN >= 1055 else precheck_1052(stage, ent) if PLAN >= 1052 else precheck_1049(stage, ent) if PLAN >= 1049 else precheck_1044(stage, ent) if PLAN >= 1044 else precheck_1041(stage, ent) if PLAN >= 1041 else precheck_1037(stage, ent) if PLAN >= 1037 else precheck_1035(stage, ent) if PLAN >= 1035 else precheck_1032(stage, ent) if PLAN >= 1032 else precheck_1030(stage, ent) if PLAN >= 1030 else precheck_1028(stage, ent) if PLAN >= 1028 else precheck_1026(stage, ent) if PLAN >= 1026 else precheck_1023(stage, ent) if PLAN >= 1023 else precheck_1020(stage, ent) if PLAN >= 1020 else precheck_1018(stage, ent) if PLAN >= 1018 else precheck_1009(stage, ent) if PLAN >= 1009 else precheck_1005(stage, ent) if PLAN >= 1005 else precheck_1003(stage, ent) if PLAN >= 1003 else precheck_1000(stage, ent) if PLAN >= 1000 else precheck_996(stage, ent) if PLAN >= 996 else precheck_994(stage, ent) if PLAN >= 994 else precheck_992(stage, ent) if PLAN >= 992 else precheck_989(stage, ent) if PLAN >= 989 else precheck_987(stage, ent) if PLAN >= 987 else precheck_981(stage, ent) if PLAN >= 981 else precheck_979(stage, ent) if PLAN >= 979 else precheck_977(stage, ent) if PLAN >= 977 else precheck_974(stage, ent) if PLAN >= 974 else precheck_972(stage, ent) if PLAN >= 972 else precheck_968(stage, ent) if PLAN >= 968 else precheck_966(stage, ent) if PLAN >= 966 else precheck_964(stage, ent) if PLAN >= 964 else precheck_961(stage, ent) if PLAN >= 961 else precheck_959(stage, ent) if PLAN >= 959 else precheck_957(stage, ent) if PLAN >= 957 else precheck_953(stage, ent) if PLAN >= 953 else precheck_950(stage, ent) if PLAN >= 950 else precheck_948(stage, ent) if PLAN >= 948 else precheck_946(stage, ent) if PLAN >= 946 else precheck_943(stage, ent) if PLAN >= 943 else precheck_941(stage, ent) if PLAN >= 941 else precheck_939(stage, ent) if PLAN >= 939 else precheck_935(stage, ent) if PLAN >= 935 else precheck_930(stage, ent) if PLAN >= 930 else precheck_928(stage, ent) if PLAN >= 928 else precheck_925(stage, ent) if PLAN >= 925 else precheck_923(stage, ent) if PLAN >= 923 else precheck_921(stage, ent) if PLAN >= 921 else precheck_915(stage, ent) if PLAN >= 915 else precheck_912(stage, ent) if PLAN >= 912 else precheck_910(stage, ent) if PLAN >= 910 else precheck_908(stage, ent) if PLAN >= 908 else precheck_906(stage, ent) if PLAN >= 906 else precheck_904(stage, ent) if PLAN >= 904 else precheck_901(stage, ent) if PLAN >= 901 else precheck_899(stage, ent) if PLAN >= 899 else precheck_896(stage, ent) if PLAN >= 896 else precheck_893(stage, ent) if PLAN >= 893 else precheck_888(stage, ent) if PLAN >= 888 else precheck_886(stage, ent) if PLAN >= 886 else precheck_884(stage, ent) if PLAN >= 884 else precheck_882(stage, ent) if PLAN >= 882 else precheck_880(stage, ent) if PLAN >= 880 else precheck_876(stage, ent) if PLAN >= 876 else precheck_874(stage, ent) if PLAN >= 874 else precheck_872(stage, ent) if PLAN >= 872 else precheck_870(stage, ent) if PLAN >= 870 else precheck_867(stage, ent) if PLAN >= 867 else precheck_865(stage, ent) if PLAN >= 865 else precheck_863(stage, ent) if PLAN >= 863 else precheck_861(stage, ent) if PLAN >= 861 else precheck_859(stage, ent) if PLAN >= 859 else precheck_857(stage, ent) if PLAN >= 857 else precheck_855(stage, ent) if PLAN >= 855 else precheck_853(stage, ent) if PLAN >= 853 else precheck_850(stage, ent) if PLAN >= 850 else precheck_848(stage, ent) if PLAN >= 848 else precheck_846(stage, ent) if PLAN >= 846 else precheck_841(stage, ent) if PLAN >= 841 else precheck_839(stage, ent) if PLAN >= 839 else precheck_837(stage, ent) if PLAN >= 837 else precheck_834(stage, ent) if PLAN >= 834 else precheck_832(stage, ent) if PLAN >= 832 else precheck_830(stage, ent) if PLAN >= 830 else precheck_828(stage, ent) if PLAN >= 828 else
               precheck_824(stage, ent) if PLAN >= 824 else precheck_822(stage, ent) if PLAN >= 822 else precheck_815(stage, ent))
        man = dict(plan=PLAN, base=BASE, base_manifest_sha256=sha(BASE + '.manifest.json'), overlays=OVL,
                   replaced=replaced, added=added, test_stage=ts, test_stage_manifest_sha256=sha(ts + '.manifest.json'),
                   precheck=pre, files=list(ent.values()))
        json.dump(man, open(stage + '.manifest.json', 'w'), indent=1)
        print('stage', stage, 'files', len(ent), 'replaced', len(replaced), 'added', len(added), 'precheck', sum(x['ok'] for x in pre), '/', len(pre))
        return
    # checks against the plan 810 test stage
    tm = {e[0]: e[2] for e in json.load(open(TEST_STAGE + '.manifest.json'))['files']}
    assert set(tm) == set(ent), (sorted(set(tm) ^ set(ent)))[:5]
    ovl = sorted(replaced + added)
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == ovl, (differ, ovl)
    pre = []
    for rel in ovl:
        a, b = open(os.path.join(stage, rel)).read(), open(os.path.join(TEST_STAGE, rel)).read()
        if rel.startswith('src/machdep/machine/'):
            ok = sparc_include(a) == os.path.basename(rel)[:-2] and \
                '#elif defined (__sparc__)\t/* plan 810 test stage */\n#include "machdep/sparc/%s"\n' % os.path.basename(rel) in b
            kind = 'dispatch: same machdep/sparc file'
        elif rel == 'src/machdep/sparc/xpr.h':
            blk = darwin_block(a)
            dar = open(DARWIN_XPR).read().split('\n')
            ok = blk == dar[44:98] and b == open(DARWIN_XPR).read() and tokens(a) == tokens('\n'.join(blk))
            kind = 'Darwin block = machdep/i386/xpr.h:45-98, test file = Darwin file'
        else:
            ok = tokens(a) == tokens(b)
            kind = 'tokens equal (comments, guards removed)'
        pre.append(dict(file=rel, check=kind, ok=ok))
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    man = dict(plan=811, base=BASE, base_manifest_sha256=sha(BASE + '.manifest.json'), overlays=OVL,
               replaced=replaced, added=added, test_stage=TEST_STAGE, test_stage_manifest_sha256=sha(TEST_STAGE + '.manifest.json'),
               precheck=pre, files=list(ent.values()))
    json.dump(man, open(stage + '.manifest.json', 'w'), indent=1)
    print('stage', stage, 'files', len(ent), 'replaced', len(replaced), 'added', len(added), 'precheck', sum(x['ok'] for x in pre), '/', len(pre))


def precheck_815(stage, ent):
    """plan 815: the stage against the plan 814 test stage."""
    tm = {e[0]: e[2] for e in json.load(open(TEST_STAGE_815 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [TCP], differ
    a = open(os.path.join(stage, TCP)).read()
    main = open(os.path.join('07_kernel', TCP)).read()
    test = open(os.path.join(TEST_STAGE_815, TCP)).read()
    pre = [dict(file=TCP, check='marked line reverted = 07 main file', ok=a.count(TCP_NEW) == 1 and a.replace(TCP_NEW, TCP_OLD) == main),
           dict(file=TCP, check='tokens equal to the plan 814 test file', ok=tokens(a) == tokens(test)),
           dict(file='generated/simple_clock.h', check='bytes equal to the plan 814 test file',
                ok=ent['generated/simple_clock.h'][2] == tm['generated/simple_clock.h'] and ent['generated/simple_clock.h'][1].startswith('07_kernel/v183.34/sparc/'))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_822(stage, ent):
    """plan 822 (D186): the stage against m3p815-stage: the same paths, content differs in exactly the seven common
    files; each of them without its plan 822 lines is the 07 main file byte for byte, and its 183.34 side is the plan 821
    SPARC variant file character for character."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_815 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == sorted(C18.files_of(822)), differ
    pre = []
    for rel in differ:
        t = open(os.path.join(stage, rel), encoding='latin1').read()
        main = open(os.path.join('07_kernel', rel), encoding='latin1').read()
        probe = open(os.path.join(PROBE_821 % ('sparc', VID_821[C18.COMMON[rel][0]]), rel), encoding='latin1').read()
        pre.append(dict(file=rel, check='without plan 822 lines = 07 main file', ok=C18.strip(t) == main))
        pre.append(dict(file=rel, check='183.34 side = plan 821 SPARC variant file', ok=C18.view(t) == probe))
        pre.append(dict(file=rel, check='origin is the common overlay', ok=ent[rel][1] == os.path.join('07_kernel/v183.34/common', rel)))
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_824(stage, ent):
    """plan 824 (D187): the stage against m3p822-stage: the same paths, content differs in tty.c only; without its
    183.34 lines it is the 07 main file, and its 183.34 side is the plan 821 V2 SPARC variant file."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_822 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == sorted(C18.files_of(824)), differ
    pre = []
    for rel in differ:
        t = open(os.path.join(stage, rel), encoding='latin1').read()
        main = open(os.path.join('07_kernel', rel), encoding='latin1').read()
        probe = open(os.path.join(PROBE_821 % ('sparc', VID_821[C18.COMMON[rel][0]]), rel), encoding='latin1').read()
        pre.append(dict(file=rel, check='without 183.34 lines = 07 main file', ok=C18.strip(t) == main))
        pre.append(dict(file=rel, check='183.34 side = plan 821 SPARC variant file', ok=C18.view(t) == probe))
        pre.append(dict(file=rel, check='origin is the common overlay', ok=ent[rel][1] == os.path.join('07_kernel/v183.34/common', rel)))
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_828(stage, ent):
    """plan 828 (D190): the stage against m3p824-stage: the same paths, content differs in netbuf.c only; it holds the
    marked line once, reverted it is the 07 main file byte for byte, without the TAB + comment tail it is the plan 827
    variant file byte for byte, and it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_824 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [NB], differ
    t = open(os.path.join(stage, NB), 'rb').read()
    new, old, bare = NB_NEW.encode(), NB_OLD.encode(), NB_NEW.split('\t/*')[0].encode()
    pre = [dict(file=NB, check='one marked line', ok=t.count(new) == 1 and t.split(b'\n').count(new) == 1),
           dict(file=NB, check='marked line reverted = 07 main file', ok=t.replace(new, old) == open(os.path.join('07_kernel', NB), 'rb').read()),
           dict(file=NB, check='TAB + comment tail removed = plan 827 variant file', ok=t.replace(new, bare) == open(os.path.join(NB_PROBE, NB), 'rb').read()),
           dict(file=NB, check='origin is the SPARC overlay', ok=ent[NB][1] == os.path.join('07_kernel/v183.34/sparc', NB))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_830(stage, ent):
    """plan 830 (D191): the stage against m3p828-stage: the same paths, content differs in if_venip.c only; without its
    183.34 lines it is the 07 main file, its 183.34 side is the plan 829 w03 SPARC stage file, and it comes from the common
    overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_828 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == sorted(C18.files_of(830)) == [IV], differ
    t = open(os.path.join(stage, IV), encoding='latin1').read()
    pre = [dict(file=IV, check='without 183.34 lines = 07 main file', ok=C18.strip(t) == open(os.path.join('07_kernel', IV), encoding='latin1').read()),
           dict(file=IV, check='183.34 side = plan 829 w03 SPARC stage file', ok=C18.view(t) == open(os.path.join(PROBE_829 % 'sparc', IV), encoding='latin1').read()),
           dict(file=IV, check='origin is the common overlay', ok=ent[IV][1] == os.path.join('07_kernel/v183.34/common', IV))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_832(stage, ent):
    """plan 832 (D193): the stage against m3p830-stage: the same paths, content differs in the four vm files only; each
    without its 183.34 lines is the 07 main file, its 183.34 side is the plan 831 SPARC impact stage file, and it comes from
    the common overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_830 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == sorted(C18.files_of(832)) == VM4, differ
    pre = []
    for rel in differ:
        t = open(os.path.join(stage, rel), encoding='latin1').read()
        pre.append(dict(file=rel, check='without 183.34 lines = 07 main file', ok=C18.strip(t) == open(os.path.join('07_kernel', rel), encoding='latin1').read()))
        pre.append(dict(file=rel, check='183.34 side = plan 831 SPARC impact stage file', ok=C18.view(t) == open(os.path.join(VMI % 'sparc', rel), encoding='latin1').read()))
        pre.append(dict(file=rel, check='origin is the common overlay', ok=ent[rel][1] == os.path.join('07_kernel/v183.34/common', rel)))
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_834(stage, ent):
    """plan 834 (D194): the stage against m3p832-stage: the same paths, content differs in vm_mem_region.c only; it holds
    exactly 10 marked lines, without them it is the 07 main file byte for byte, with the marker text of plan 833 it is the
    plan 833 probe stage file byte for byte, and it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_832 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [VMR], differ
    t = open(os.path.join(stage, VMR), 'rb').read().decode('latin1')
    ls = t.split('\n')
    pre = [dict(file=VMR, check='10 marked lines', ok=sum(1 for l in ls if l.endswith(VMR_M)) == 10 == t.count(VMR_M)),
           dict(file=VMR, check='marked lines removed = 07 main file', ok='\n'.join(l for l in ls if not l.endswith(VMR_M)) == open(os.path.join('07_kernel', VMR), 'rb').read().decode('latin1')),
           dict(file=VMR, check='plan 833 marker text = plan 833 probe stage file', ok=t.replace(VMR_M, VMR_M833) == open(os.path.join(VMR_PROBE, VMR), 'rb').read().decode('latin1')),
           dict(file=VMR, check='origin is the SPARC overlay', ok=ent[VMR][1] == os.path.join('07_kernel/v183.34/sparc', VMR))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_837(stage, ent):
    """plan 837 (D195, D196): the stage against m3p834-stage: the same paths, content differs in tcp_output.c only; without
    its 183.34 lines (the notice block included) it is the 07 main file, its 183.34 side is the plan 836 y01 SPARC stage file
    with the Net/2 notice after line 19, and it comes from the common overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_834 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == sorted(C18.files_of(837)) == [TO], differ
    t = open(os.path.join(stage, TO), encoding='latin1').read()
    pre = [dict(file=TO, check='without 183.34 lines = 07 main file', ok=C18.strip(t) == open(os.path.join('07_kernel', TO), encoding='latin1').read()),
           dict(file=TO, check='183.34 side = plan 836 y01 SPARC stage file + the Net/2 notice', ok=C18.view(t) == with_net2_notice(open(os.path.join(TO_PROBE % 'sparc', TO), encoding='latin1').read())),
           dict(file=TO, check='origin is the common overlay', ok=ent[TO][1] == os.path.join('07_kernel/v183.34/common', TO))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_839(stage, ent):
    """plan 839 (D197): the stage against m3p837-stage: the same paths, content differs in kern_uname.c only; it is the 07
    main file with lines 51-76 replaced by the one marked line (restored, the 07 main file byte for byte), with the plan
    838 marker text it is the plan 838 probe stage file byte for byte, and it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_837 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [UN], differ
    t = open(os.path.join(stage, UN), 'rb').read()
    main = open(os.path.join('07_kernel', UN), 'rb').read()
    pre = [dict(file=UN, check='marked line restored = 07 main file', ok=uname_restore(t, main) == main),
           dict(file=UN, check='plan 838 marker text = plan 838 probe stage file', ok=t.replace(b'plan 839 (SPARC)', b'plan 838 (SPARC)') == open(os.path.join(UN_PROBE, UN), 'rb').read()),
           dict(file=UN, check='origin is the SPARC overlay', ok=ent[UN][1] == os.path.join('07_kernel/v183.34/sparc', UN))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_841(stage, ent):
    """plan 841 (D198): the stage against m3p839-stage: the same paths, content differs in ufs_dsort.c only; without its
    two marked lines it is the 07 main file byte for byte (dsort_restore), with the plan 840 marker lines in their place
    it is the plan 840 probe stage file byte for byte, and it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_839 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [DS], differ
    t = open(os.path.join(stage, DS), 'rb').read()
    main = open(os.path.join('07_kernel', DS), 'rb').read()
    o = t.split(b'\n')
    swapped = b'\n'.join(o[:54] + [DS_OPEN840] + o[55:135] + [DS_CLOSE840] + o[136:]) if len(o) > 136 else None
    pre = [dict(file=DS, check='marked lines removed = 07 main file', ok=dsort_restore(t, main) == main),
           dict(file=DS, check='plan 840 marker lines in their place = plan 840 probe stage file', ok=swapped == open(os.path.join(DS_PROBE, DS), 'rb').read()),
           dict(file=DS, check='origin is the SPARC overlay', ok=ent[DS][1] == os.path.join('07_kernel/v183.34/sparc', DS))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_846(stage, ent):
    """plan 846 (D200): the stage against m3p841-stage: the same paths, content differs in miniMon.c only; restored it is the
    07 main file byte for byte (minimon_restore), with lines 159, 160 and 217 normalised it is the plan 845 u03 probe stage
    file byte for byte, and it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_841 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [MM], differ
    t = open(os.path.join(stage, MM), 'rb').read()
    main = open(os.path.join('07_kernel', MM), 'rb').read()
    o = t.split(b'\n')
    norm = b'\n'.join(MM_U03.get(k, o[k]) for k in range(len(o)))
    pre = [dict(file=MM, check='marked lines restored = 07 main file', ok=minimon_restore(t, main) == main),
           dict(file=MM, check='lines 159, 160, 217 normalised = plan 845 u03 probe stage file', ok=norm == open(os.path.join(MM_PROBE, MM), 'rb').read()),
           dict(file=MM, check='origin is the SPARC overlay', ok=ent[MM][1] == os.path.join('07_kernel/v183.34/sparc', MM))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_848(stage, ent):
    """plan 848 (D201): the stage against m3p846-stage: the same paths, content differs in spec_vnodeops.c only; without its
    183.34 lines it is the 07 main file, its 183.34 side is the plan 847 s01 SPARC stage file without the padding line, and it
    comes from the common overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_846 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == sorted(C18.files_of(848)) == [SV], differ
    t = open(os.path.join(stage, SV), encoding='latin1').read()
    pre = [dict(file=SV, check='without 183.34 lines = 07 main file', ok=C18.strip(t) == open(os.path.join('07_kernel', SV), encoding='latin1').read()),
           dict(file=SV, check='183.34 side = plan 847 s01 SPARC stage file without its padding line', ok=C18.view(t) == specvn_view_expected('sparc')),
           dict(file=SV, check='origin is the common overlay', ok=ent[SV][1] == os.path.join('07_kernel/v183.34/common', SV))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_850(stage, ent):
    """plan 850 (D202): the stage against m3p848-stage: the same paths, content differs in xdr_mem.c only; it is exactly
    xdrmem_build(07 main file), with its plan 850 suffixes removed it equals the plan 849 t01 stage file with its plan 849
    suffixes removed, and it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_848 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [XM], differ
    t = open(os.path.join(stage, XM), 'rb').read()
    main = open(os.path.join('07_kernel', XM), 'rb').read()
    probe = open(os.path.join(XM_PROBE, XM), encoding='latin1').read()
    pre = [dict(file=XM, check='= xdrmem_build(07 main file); restored = 07 main file', ok=xdrmem_restore(t, main) == main),
           dict(file=XM, check='plan 850 suffixes removed = plan 849 t01 stage file with its suffixes removed',
                ok=tail_off(t.decode('latin1'), XM_M) == tail_off(probe, '\t/* plan 849 (SPARC) */')),
           dict(file=XM, check='origin is the SPARC overlay', ok=ent[XM][1] == os.path.join('07_kernel/v183.34/sparc', XM))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_853(stage, ent):
    """plan 853 (D203): the stage against m3p850-stage: the same paths, content differs in nfs_vnodeops.c only; it is
    exactly nfsvn_build(07 main file), with its plan 853 suffixes removed and the note line of plan 851 in place of its note
    line it equals the plan 851 n03 stage file with its plan 851 suffixes removed, and it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_850 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [NV], differ
    t = open(os.path.join(stage, NV), 'rb').read()
    main = open(os.path.join('07_kernel', NV), 'rb').read()
    probe = open(os.path.join(NV_PROBE, NV), encoding='latin1').read()
    u = tail_off(t.decode('latin1'), NV_M).split('\n')
    ok_note = u[2226] == NV_NOTE and u.count(NV_NOTE) == 1
    u[2226] = NV_NOTE851
    pre = [dict(file=NV, check='= nfsvn_build(07 main file); restored = 07 main file', ok=nfsvn_restore(t, main) == main),
           dict(file=NV, check='plan 853 suffixes removed, line 2227 the plan 851 note = plan 851 n03 stage file with its suffixes removed',
                ok=ok_note and '\n'.join(u) == tail_off(probe, '\t/* plan 851 (SPARC) */')),
           dict(file=NV, check='origin is the SPARC overlay', ok=ent[NV][1] == os.path.join('07_kernel/v183.34/sparc', NV))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_855(stage, ent):
    """plan 855 (D204): the stage against m3p853-stage: the same paths, content differs in vfs_bio.c only; without its two
    marked lines it is the 07 main file byte for byte (vfsbio_restore), with the plan 854 marker lines in their place it is
    the plan 854 probe stage file byte for byte, and it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_853 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [VB], differ
    t = open(os.path.join(stage, VB), 'rb').read()
    main = open(os.path.join('07_kernel', VB), 'rb').read()
    o = t.split(b'\n')
    swapped = b'\n'.join(o[:159] + [VB_OPEN854] + o[160:321] + [VB_CLOSE854] + o[322:]) if len(o) > 322 else None
    pre = [dict(file=VB, check='marked lines removed = 07 main file', ok=vfsbio_restore(t, main) == main),
           dict(file=VB, check='plan 854 marker lines in their place = plan 854 probe stage file', ok=swapped == open(os.path.join(VB_PROBE, VB), 'rb').read()),
           dict(file=VB, check='origin is the SPARC overlay', ok=ent[VB][1] == os.path.join('07_kernel/v183.34/sparc', VB))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_857(stage, ent):
    """plan 857 (D205): the stage against m3p855-stage: the same paths, content differs in ufs_vnodeops.c only; it is exactly
    ufsvn_build(07 main file), in the plan 856 u02 form (ufsvn_probe_form) it equals the u02 probe stage file, and it comes
    from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_855 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [UV], differ
    t = open(os.path.join(stage, UV), 'rb').read()
    main = open(os.path.join('07_kernel', UV), 'rb').read()
    u = t.decode('latin1').split('\n')
    pos_ok = ([i + 1 for i, l in enumerate(u) if l == UV_GUARD] == [399, 404] and [i + 1 for i, l in enumerate(u) if l == UV_ENDG] == [402, 407]
              and [i + 1 for i, l in enumerate(u) if l == UV_NOTE] == [1644] and sum('plan 857 (SPARC)' in l for l in u) == 26)
    pre = [dict(file=UV, check='= ufsvn_build(07 main file); restored = 07 main file; marker positions', ok=ufsvn_restore(t, main) == main and pos_ok),
           dict(file=UV, check='in the plan 856 u02 form = plan 856 u02 probe stage file',
                ok=ufsvn_probe_form(t.decode('latin1')) == open(os.path.join(UV_PROBE, UV), encoding='latin1').read()),
           dict(file=UV, check='origin is the SPARC overlay', ok=ent[UV][1] == os.path.join('07_kernel/v183.34/sparc', UV))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_859(stage, ent):
    """plan 859 (D206): the stage against m3p857-stage: the same paths, content differs in ufs_dir.c only; without its seven
    marked lines it is the 07 main file byte for byte (ufsdir_restore), with the plan 858 lines in their place it is the plan
    858 probe stage file byte for byte, and it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_857 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [UD], differ
    t = open(os.path.join(stage, UD), 'rb').read()
    main = open(os.path.join('07_kernel', UD), 'rb').read()
    ok_r = ufsdir_restore(t, main) == main
    pre = [dict(file=UD, check='marked lines removed = 07 main file', ok=ok_r),
           dict(file=UD, check='plan 858 lines in their place = plan 858 probe stage file',
                ok=ok_r and ufsdir_probe_form(t) == open(os.path.join(UD_PROBE, UD), 'rb').read()),
           dict(file=UD, check='origin is the SPARC overlay', ok=ent[UD][1] == os.path.join('07_kernel/v183.34/sparc', UD))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_861(stage, ent):
    """plan 861 (D207): the stage against m3p859-stage: the same paths, content differs in ufs_inode.c only; it is exactly
    ufsinode_build(07 main file) with the 13 marked lines at UI_POS, in the plan 860 form it equals the i02 probe stage file,
    and it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_859 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [UI], differ
    t = open(os.path.join(stage, UI), 'rb').read()
    main = open(os.path.join('07_kernel', UI), 'rb').read()
    u = t.decode('latin1').split('\n')
    pos_ok = [i + 1 for i, l in enumerate(u) if 'plan 861 (SPARC)' in l] == UI_POS
    pre = [dict(file=UI, check='= ufsinode_build(07 main file); restored = 07 main file; marker positions', ok=ufsinode_restore(t, main) == main and pos_ok),
           dict(file=UI, check='in the plan 860 form = plan 860 i02 probe stage file',
                ok=pos_ok and ufsinode_probe_form(t.decode('latin1')) == open(os.path.join(UI_PROBE, UI), encoding='latin1').read()),
           dict(file=UI, check='origin is the SPARC overlay', ok=ent[UI][1] == os.path.join('07_kernel/v183.34/sparc', UI))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_863(stage, ent):
    """plan 863 (D208): the stage against m3p861-stage: the same paths, content differs in ufs_alloc.c only; the consumed
    m68k overlay has the recorded SHA; the file is exactly ufsalloc_build(07, m68k, 863); with only its marker number set
    back to 862 it is the frozen plan 862 probe stage file byte for byte; it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_861 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [UA], differ
    t = open(os.path.join(stage, UA), 'rb').read()
    main = open(os.path.join('07_kernel', UA), 'rb').read()
    m68k = open(UA_M68K, 'rb').read()
    m_ok = sha(UA_M68K) == UA_M68K_SHA
    probe = open(os.path.join(UA_PROBE, UA), 'rb').read()
    pre = [dict(file=UA, check='m68k overlay SHA as recorded; = ufsalloc_build(07, m68k, 863); restored = 07 main file',
                ok=m_ok and ufsalloc_restore(t, main, m68k) == main),
           dict(file=UA, check='marker number set back to 862 = the frozen plan 862 probe stage file',
                ok=t.count(b'plan 863 (SPARC)') == 64 and t.replace(b'plan 863 (SPARC)', b'plan 862 (SPARC)') == probe),
           dict(file=UA, check='origin is the SPARC overlay', ok=ent[UA][1] == os.path.join('07_kernel/v183.34/sparc', UA))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_865(stage, ent):
    """plan 865 (D209): the stage against m3p863-stage: the same paths, content differs in ufs_vfsops.c only; it is exactly
    ufsvfsops_build(07 main file, 865) with the 14 marked lines at UF_POS; with only its plan number set back to 864 it is the
    frozen plan 864 probe stage file byte for byte; it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_863 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [UF], differ
    t = open(os.path.join(stage, UF), 'rb').read()
    main = open(os.path.join('07_kernel', UF), 'rb').read()
    pos_ok = [i + 1 for i, l in enumerate(t.split(b'\n')) if b'plan 865 (SPARC)' in l] == UF_POS
    pre = [dict(file=UF, check='= ufsvfsops_build(07 main file, 865); restored = 07 main file; marker positions', ok=ufsvfsops_restore(t, main) == main and pos_ok),
           dict(file=UF, check='plan number set back to 864 = the frozen plan 864 probe stage file',
                ok=pos_ok and t.replace(b'plan 865 (SPARC)', b'plan 864 (SPARC)') == open(os.path.join(UF_PROBE, UF), 'rb').read()),
           dict(file=UF, check='origin is the SPARC overlay', ok=ent[UF][1] == os.path.join('07_kernel/v183.34/sparc', UF))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_867(stage, ent):
    """plan 867 (D210): the stage against m3p865-stage: the same paths, content differs in tcp_input.c only; it is exactly
    tcpin_build(07 main file, 867) with the 3 marked lines at TI_POS; with only its plan number set back to 866 it is the
    frozen plan 866 probe stage file byte for byte; it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_865 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [TI], differ
    t = open(os.path.join(stage, TI), 'rb').read()
    main = open(os.path.join('07_kernel', TI), 'rb').read()
    pos_ok = [i + 1 for i, l in enumerate(t.split(b'\n')) if b'plan 867 (SPARC)' in l] == TI_POS
    pre = [dict(file=TI, check='= tcpin_build(07 main file, 867); restored = 07 main file; marker positions', ok=tcpin_restore(t, main) == main and pos_ok),
           dict(file=TI, check='plan number set back to 866 = the frozen plan 866 probe stage file',
                ok=pos_ok and t.replace(b'plan 867 (SPARC)', b'plan 866 (SPARC)') == open(os.path.join(TI_PROBE, TI), 'rb').read()),
           dict(file=TI, check='origin is the SPARC overlay', ok=ent[TI][1] == os.path.join('07_kernel/v183.34/sparc', TI))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_870(stage, ent):
    """plan 870 (D212): the stage against m3p867-stage: the same paths, content differs in init_main.c only; it is exactly
    initmain_build(07 main file, 870, 870) with the 9 marked lines at IM_POS68 + IM_POS69; with the plan number set back per
    place (868 / 869) it is the frozen plan 869 s01 probe stage file byte for byte; it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_867 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [IM], differ
    t = open(os.path.join(stage, IM), 'rb').read()
    main = open(os.path.join('07_kernel', IM), 'rb').read()
    back = initmain_number_back(t)
    pre = [dict(file=IM, check='= initmain_build(07 main file, 870, 870); restored = 07 main file; marker positions',
                ok=initmain_restore(t, main) == main and back is not None),
           dict(file=IM, check='plan numbers set back to 868 / 869 per place = the frozen plan 869 s01 probe stage file',
                ok=back is not None and back == open(os.path.join(IM_PROBE, IM), 'rb').read()),
           dict(file=IM, check='origin is the SPARC overlay', ok=ent[IM][1] == os.path.join('07_kernel/v183.34/sparc', IM))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_872(stage, ent):
    """plan 872 (D213): the stage against m3p870-stage: the same paths, content differs in kern_clock.c only; it is exactly
    kclock_build(common, m68k, 872) from the pinned common and m68k overlays; with the plan number set back it is the frozen
    plan 871 probe stage file byte for byte; it comes from the SPARC overlay (which shadows the common overlay file)."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_870 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [KC], differ
    t = open(os.path.join(stage, KC), 'rb').read()
    common, m68k = open(KC_COMMON, 'rb').read(), open(KC_M68K, 'rb').read()
    back = kclock_number_back(t)
    pre = [dict(file=KC, check='= kclock_build(common, m68k, 872) (pinned SHAs); restored = the common overlay file; marker positions',
                ok=kclock_restore(t, common, m68k) == common and back is not None),
           dict(file=KC, check='plan number set back to 871 = the frozen plan 871 probe stage file',
                ok=back is not None and back == open(os.path.join(KC_PROBE, KC), 'rb').read()),
           dict(file=KC, check='origin is the SPARC overlay', ok=ent[KC][1] == os.path.join('07_kernel/v183.34/sparc', KC))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_874(stage, ent):
    """plan 874 (D214): the stage against m3p872-stage: the same paths, content differs in vfs_dnlc.c only; it is exactly
    vfsdnlc_build(07 main file, 874); with the plan number set back it is the frozen plan 873 probe stage file byte for byte;
    it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_872 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [VD], differ
    t = open(os.path.join(stage, VD), 'rb').read()
    main = open(os.path.join('07_kernel', VD), 'rb').read()
    back = vfsdnlc_number_back(t)
    pre = [dict(file=VD, check='= vfsdnlc_build(07 main file, 874); restored = 07 main file; marker positions', ok=vfsdnlc_restore(t, main) == main and back is not None),
           dict(file=VD, check='plan number set back to 873 = the frozen plan 873 probe stage file',
                ok=back is not None and back == open(os.path.join(VD_PROBE, VD), 'rb').read()),
           dict(file=VD, check='origin is the SPARC overlay', ok=ent[VD][1] == os.path.join('07_kernel/v183.34/sparc', VD))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_876(stage, ent):
    """plan 876 (D215): the stage against m3p874-stage: the same paths, content differs in vm_resident.c only; it is exactly
    vmres_build(07 main file, 876); with the plan number set back it is the frozen plan 875 probe stage file byte for byte;
    it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_874 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [VR], differ
    t = open(os.path.join(stage, VR), 'rb').read()
    main = open(os.path.join('07_kernel', VR), 'rb').read()
    back = vmres_number_back(t)
    pre = [dict(file=VR, check='= vmres_build(07 main file, 876); restored = 07 main file; marker positions', ok=vmres_restore(t, main) == main and back is not None),
           dict(file=VR, check='plan number set back to 875 = the frozen plan 875 probe stage file',
                ok=back is not None and back == open(os.path.join(VR_PROBE, VR), 'rb').read()),
           dict(file=VR, check='origin is the SPARC overlay', ok=ent[VR][1] == os.path.join('07_kernel/v183.34/sparc', VR))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_880(stage, ent):
    """plan 880 (D216): the stage against m3p876-stage: the same paths, content differs in xdr_mbuf.c only; it is exactly
    xdrmbuf_build(07 main file, 880); with the plan number set back it is the frozen plan 879 probe stage file byte for byte;
    it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_876 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [XB], differ
    t = open(os.path.join(stage, XB), 'rb').read()
    main = open(os.path.join('07_kernel', XB), 'rb').read()
    back = xdrmbuf_number_back(t)
    pre = [dict(file=XB, check='= xdrmbuf_build(07 main file, 880); restored = 07 main file; marker positions', ok=xdrmbuf_restore(t, main) == main and back is not None),
           dict(file=XB, check='plan number set back to 879 = the frozen plan 879 probe stage file',
                ok=back is not None and back == open(os.path.join(XB_PROBE, XB), 'rb').read()),
           dict(file=XB, check='origin is the SPARC overlay', ok=ent[XB][1] == os.path.join('07_kernel/v183.34/sparc', XB))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_882(stage, ent):
    """plan 882 (D217): the stage against m3p880-stage: the same paths, content differs in mach_clock.c only; it is exactly
    mclock_build(07 main file, 882); with the plan number set back it is the frozen plan 881 probe stage file byte for byte;
    it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_880 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [MC], differ
    t = open(os.path.join(stage, MC), 'rb').read()
    main = open(os.path.join('07_kernel', MC), 'rb').read()
    back = mclock_number_back(t)
    pre = [dict(file=MC, check='= mclock_build(07 main file, 882); restored = 07 main file; marker positions', ok=mclock_restore(t, main) == main and back is not None),
           dict(file=MC, check='plan number set back to 881 = the frozen plan 881 probe stage file',
                ok=back is not None and back == open(os.path.join(MC_PROBE, MC), 'rb').read()),
           dict(file=MC, check='origin is the SPARC overlay', ok=ent[MC][1] == os.path.join('07_kernel/v183.34/sparc', MC))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_884(stage, ent):
    """plan 884 (D218): the stage against m3p882-stage: the same paths, content differs in kern_proc.c only; it is exactly
    kproc_build(07 main file, 884); with the plan number set back it is the frozen plan 883 c02 probe stage file byte for
    byte; it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_882 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [KP], differ
    t = open(os.path.join(stage, KP), 'rb').read()
    main = open(os.path.join('07_kernel', KP), 'rb').read()
    back = kproc_number_back(t)
    pre = [dict(file=KP, check='= kproc_build(07 main file, 884); restored = 07 main file; marker positions', ok=kproc_restore(t, main) == main and back is not None),
           dict(file=KP, check='plan number set back to 883 = the frozen plan 883 c02 probe stage file',
                ok=back is not None and back == open(os.path.join(KP_PROBE, KP), 'rb').read()),
           dict(file=KP, check='origin is the SPARC overlay', ok=ent[KP][1] == os.path.join('07_kernel/v183.34/sparc', KP))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_886(stage, ent):
    """plan 886 (D219): the stage against m3p884-stage: the same paths, content differs in vm_kern.c only; it is exactly
    vmkern_build(07 main file, pinned m68k overlay, 886); with the plan number set back it is the frozen plan 885 probe stage
    file byte for byte; it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_884 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [VK], differ
    t = open(os.path.join(stage, VK), 'rb').read()
    main = open(os.path.join('07_kernel', VK), 'rb').read()
    m68k = open(VK_M68K, 'rb').read()
    back = vmkern_number_back(t)
    pre = [dict(file=VK, check='= vmkern_build(07 main file, pinned m68k overlay, 886); restored = 07 main file; marker count', ok=vmkern_restore(t, main, m68k) == main and back is not None),
           dict(file=VK, check='plan number set back to 885 = the frozen plan 885 probe stage file',
                ok=back is not None and back == open(os.path.join(VK_PROBE, VK), 'rb').read()),
           dict(file=VK, check='origin is the SPARC overlay', ok=ent[VK][1] == os.path.join('07_kernel/v183.34/sparc', VK))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_888(stage, ent):
    """plan 888 (D220): the stage against m3p886-stage: the same paths, content differs in kern_exec.c only; it is exactly
    kexec_build(07 main file, 888); with the plan number set back it is the frozen plan 887 probe stage file byte for byte;
    it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_886 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [KX], differ
    t = open(os.path.join(stage, KX), 'rb').read()
    main = open(os.path.join('07_kernel', KX), 'rb').read()
    back = kexec_number_back(t)
    pre = [dict(file=KX, check='= kexec_build(07 main file, 888); restored = 07 main file; marker positions', ok=kexec_restore(t, main) == main and back is not None),
           dict(file=KX, check='plan number set back to 887 = the frozen plan 887 probe stage file',
                ok=back is not None and back == open(os.path.join(KX_PROBE, KX), 'rb').read()),
           dict(file=KX, check='origin is the SPARC overlay', ok=ent[KX][1] == os.path.join('07_kernel/v183.34/sparc', KX))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_893(stage, ent):
    """plan 893 (D221): the stage against m3p888-stage: the same paths, content differs in vnode_pager.c only; it is exactly
    vnpager_build(the pinned common overlay, 893); with the plan number set back it is the frozen plan 892 probe stage file byte
    for byte; it comes from the SPARC overlay (which shadows the common overlay file)."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_888 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [VP], differ
    t = open(os.path.join(stage, VP), 'rb').read()
    common = open(VP_COMMON, 'rb').read()
    back = vnpager_number_back(t)
    pre = [dict(file=VP, check='= vnpager_build(common, 893) (pinned SHA); restored = the common overlay file; marker positions',
                ok=vnpager_restore(t, common) == common and back is not None),
           dict(file=VP, check='plan number set back to 892 = the frozen plan 892 probe stage file',
                ok=back is not None and back == open(os.path.join(VP_PROBE, VP), 'rb').read()),
           dict(file=VP, check='origin is the SPARC overlay', ok=ent[VP][1] == os.path.join('07_kernel/v183.34/sparc', VP))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_896(stage, ent):
    """plan 896 (D222): the stage against m3p893-stage: the same paths, content differs in kern_fork.c only; it is exactly
    kfork_build(07 main file, 896); with the plan number set back it is the frozen plan 895 g01 probe stage file byte for byte;
    it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_893 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [KF], differ
    t = open(os.path.join(stage, KF), 'rb').read()
    main = open(os.path.join('07_kernel', KF), 'rb').read()
    back = kfork_number_back(t)
    pre = [dict(file=KF, check='= kfork_build(07 main file, 896); restored = 07 main file; marker positions', ok=kfork_restore(t, main) == main and back is not None),
           dict(file=KF, check='plan number set back to 895 = the frozen plan 895 g01 probe stage file',
                ok=back is not None and back == open(os.path.join(KF_PROBE, KF), 'rb').read()),
           dict(file=KF, check='origin is the SPARC overlay', ok=ent[KF][1] == os.path.join('07_kernel/v183.34/sparc', KF))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_899(stage, ent):
    """plan 899 (D223): the stage against m3p896-stage: the same paths, content differs in ufs_lockf.c only; it is exactly
    lockf_build(07 main file, 899); with the plan number set back it is the frozen plan 898 n01 probe stage file byte for byte;
    it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_896 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [LK], differ
    t = open(os.path.join(stage, LK), 'rb').read()
    main = open(os.path.join('07_kernel', LK), 'rb').read()
    back = lockf_number_back(t)
    pre = [dict(file=LK, check='= lockf_build(07 main file, 899); restored = 07 main file; marker positions', ok=lockf_restore(t, main) == main and back is not None),
           dict(file=LK, check='plan number set back to 898 = the frozen plan 898 n01 probe stage file',
                ok=back is not None and back == open(os.path.join(LK_PROBE, LK), 'rb').read()),
           dict(file=LK, check='origin is the SPARC overlay', ok=ent[LK][1] == os.path.join('07_kernel/v183.34/sparc', LK))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_901(stage, ent):
    """plan 901 (D224): the stage against m3p899-stage: the same paths, content differs in vfs.c only; it is exactly
    vfs_build(07 main file, NeXTMach, 901); with the plan number set back it is the frozen plan 900 v01 probe stage file byte for
    byte; it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_899 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [VF], differ
    t = open(os.path.join(stage, VF), 'rb').read()
    main = open(os.path.join('07_kernel', VF), 'rb').read()
    nm = open(VF_NEXTMACH, 'rb').read()
    back = vfs_number_back(t)
    pre = [dict(file=VF, check='= vfs_build(07 main file, NeXTMach, 901); restored = 07 main file; marker positions', ok=vfs_restore(t, main, nm) == main and back is not None),
           dict(file=VF, check='plan number set back to 900 = the frozen plan 900 v01 probe stage file',
                ok=back is not None and back == open(os.path.join(VF_PROBE, VF), 'rb').read()),
           dict(file=VF, check='origin is the SPARC overlay', ok=ent[VF][1] == os.path.join('07_kernel/v183.34/sparc', VF))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_904(stage, ent):
    """plan 904 (D225): the stage against m3p901-stage: the same paths, content differs in mach_loader.c only; it is exactly
    ml_build(07 main file, 904); its SPARC side is the frozen plan 903 d02 probe stage file byte for byte (that probe had no
    arms); it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_901 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [ML], differ
    t = open(os.path.join(stage, ML), 'rb').read()
    main = open(os.path.join('07_kernel', ML), 'rb').read()
    view = ml_sparc_view(t)
    pre = [dict(file=ML, check='= ml_build(07 main file, 904); restored = 07 main file; marker positions', ok=ml_restore(t, main) == main and view is not None),
           dict(file=ML, check='SPARC side = the frozen plan 903 d02 probe stage file',
                ok=view is not None and view == open(os.path.join(ML_PROBE, ML), 'rb').read()),
           dict(file=ML, check='origin is the SPARC overlay', ok=ent[ML][1] == os.path.join('07_kernel/v183.34/sparc', ML))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_906(stage, ent):
    """plan 906 (D226): the stage against m3p904-stage: the same paths, content differs in ipc_kmsg.c only; it is exactly
    km_build(07 main file, 906); its SPARC side is the frozen plan 905 e01 probe stage file byte for byte; it comes from the
    SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_904 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [KM], differ
    t = open(os.path.join(stage, KM), 'rb').read()
    main = open(os.path.join('07_kernel', KM), 'rb').read()
    view = km_sparc_view(t)
    pre = [dict(file=KM, check='= km_build(07 main file, 906); restored = 07 main file; marker positions', ok=km_restore(t, main) == main and view is not None),
           dict(file=KM, check='SPARC side = the frozen plan 905 e01 probe stage file',
                ok=view is not None and view == open(os.path.join(KM_PROBE, KM), 'rb').read()),
           dict(file=KM, check='origin is the SPARC overlay', ok=ent[KM][1] == os.path.join('07_kernel/v183.34/sparc', KM))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_908(stage, ent):
    """plan 908 (D227): the stage against m3p906-stage: the same paths, content differs in kern_exit.c only; it is exactly
    ke_build(the pinned common overlay, 908); its SPARC side is the frozen plan 907 f01 probe stage file with line 616 split
    into the D227 two-line form; it comes from the SPARC overlay (which shadows the common overlay file)."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_906 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [KE], differ
    t = open(os.path.join(stage, KE), 'rb').read()
    common = open(KE_COMMON, 'rb').read()
    view = ke_sparc_view(t)
    split = ke_probe_split(open(os.path.join(KE_PROBE, KE), 'rb').read())
    pre = [dict(file=KE, check='= ke_build(common, 908) (pinned SHA); restored = the common overlay file; marker positions',
                ok=ke_restore(t, common) == common and view is not None),
           dict(file=KE, check='SPARC side = the frozen plan 907 f01 probe stage file with line 616 split (D227 two-line form)',
                ok=view is not None and split is not None and view == split),
           dict(file=KE, check='origin is the SPARC overlay', ok=ent[KE][1] == os.path.join('07_kernel/v183.34/sparc', KE))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_910(stage, ent):
    """plan 910 (D228): the stage against m3p908-stage: the same paths, content differs in disk_label.c only; it is exactly
    dl_build(07 main file, 910); with the head arm removed and the plan number set back it is the frozen plan 909 b01 probe
    stage file byte for byte; it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_908 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [DL], differ
    t = open(os.path.join(stage, DL), 'rb').read()
    main = open(os.path.join('07_kernel', DL), 'rb').read()
    back = dl_number_back(t)
    pre = [dict(file=DL, check='= dl_build(07 main file, 910); restored = 07 main file; marker positions', ok=dl_restore(t, main) == main and back is not None),
           dict(file=DL, check='head arm removed and plan number set back to 909 = the frozen plan 909 b01 probe stage file',
                ok=back is not None and back == open(os.path.join(DL_PROBE, DL), 'rb').read()),
           dict(file=DL, check='origin is the SPARC overlay', ok=ent[DL][1] == os.path.join('07_kernel/v183.34/sparc', DL))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_912(stage, ent):
    """plan 912 (D229): the stage against m3p910-stage: the same paths, content differs in if_vtrip.c only; it is exactly
    vt_build(07 main file, 912); with the plan number set back it is the frozen plan 911 t01 probe stage file byte for byte;
    it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_910 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [VT], differ
    t = open(os.path.join(stage, VT), 'rb').read()
    main = open(os.path.join('07_kernel', VT), 'rb').read()
    back = vt_number_back(t)
    pre = [dict(file=VT, check='= vt_build(07 main file, 912); restored = 07 main file; marker positions and texts', ok=vt_restore(t, main) == main and back is not None),
           dict(file=VT, check='plan number set back to 911 = the frozen plan 911 t01 probe stage file',
                ok=back is not None and back == open(os.path.join(VT_PROBE, VT), 'rb').read()),
           dict(file=VT, check='origin is the SPARC overlay', ok=ent[VT][1] == os.path.join('07_kernel/v183.34/sparc', VT))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_915(stage, ent):
    """plan 915 (D230): the stage against m3p912-stage: the same paths, content differs in tty.c only; it is exactly
    tt_build(the pinned common overlay, 915); with the plan number set back it is the frozen plan 914 e01 probe stage file byte
    for byte; it comes from the SPARC overlay (which shadows the common overlay file)."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_912 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [TT], differ
    t = open(os.path.join(stage, TT), 'rb').read()
    common = open(TT_COMMON, 'rb').read()
    back = tt_number_back(t)
    pre = [dict(file=TT, check='= tt_build(common, 915) (pinned SHA); restored = the common overlay file; marker positions and texts',
                ok=tt_restore(t, common) == common and back is not None),
           dict(file=TT, check='plan number set back to 914 = the frozen plan 914 e01 probe stage file',
                ok=back is not None and back == open(os.path.join(TT_PROBE, TT), 'rb').read()),
           dict(file=TT, check='origin is the SPARC overlay', ok=ent[TT][1] == os.path.join('07_kernel/v183.34/sparc', TT))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_921(stage, ent):
    """plan 921 (D232): the stage against m3p915-stage: the same paths, content differs in kalloc.c only; it is exactly
    ka_build(07 main file, 921); with the plan number set back it is the frozen plan 920 a01 probe stage file byte for byte;
    it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_915 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [KA], differ
    t = open(os.path.join(stage, KA), 'rb').read()
    main = open(os.path.join('07_kernel', KA), 'rb').read()
    back = ka_number_back(t)
    pre = [dict(file=KA, check='= ka_build(07 main file, 921); restored = 07 main file; marker positions and texts', ok=ka_restore(t, main) == main and back is not None),
           dict(file=KA, check='plan number set back to 920 = the frozen plan 920 a01 probe stage file',
                ok=back is not None and back == open(os.path.join(KA_PROBE, KA), 'rb').read()),
           dict(file=KA, check='origin is the SPARC overlay', ok=ent[KA][1] == os.path.join('07_kernel/v183.34/sparc', KA))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_923(stage, ent):
    """plan 923 (D233): the stage against m3p921-stage: the same paths, content differs in ns_timer.c only; it is exactly
    nt_build(07 main file, 923); without its notice block and with the plan number set back it is the frozen plan 922 a01 probe
    stage file byte for byte; it comes from the SPARC overlay."""
    tm = {e[0]: e[2] for e in json.load(open(STAGE_921 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [NT], differ
    t = open(os.path.join(stage, NT), 'rb').read()
    main = open(os.path.join('07_kernel', NT), 'rb').read()
    back = nt_number_back(t)
    pre = [dict(file=NT, check='= nt_build(07 main file, 923); restored = 07 main file; notice block, marker positions and texts', ok=nt_restore(t, main) == main and back is not None),
           dict(file=NT, check='notice block removed and plan number set back to 922 = the frozen plan 922 a01 probe stage file',
                ok=back is not None and back == open(os.path.join(NT_PROBE, NT), 'rb').read()),
           dict(file=NT, check='origin is the SPARC overlay', ok=ent[NT][1] == os.path.join('07_kernel/v183.34/sparc', NT))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_925(stage, ent):
    """plan 925 (D234): the stage against m3p923-stage (pinned manifest): the same paths, content differs in bsd/sparc/reboot.h
    only; it is exactly rb_build(the base file = the SDK copy, 925); with the plan number set back it is the frozen plan 924 k01
    probe stage file (pinned) byte for byte; it comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_923 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_923_SHA, 'pinned m3p923 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_923 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [RB], differ
    t = open(os.path.join(stage, RB), 'rb').read()
    base = open(os.path.join(STAGE_923, RB), 'rb').read()
    probe = open(os.path.join(RB_PROBE, RB), 'rb').read()
    back = rb_number_back(t, base)
    pre = [dict(file=RB, check='= rb_build(the m3p923-stage file = the SDK copy, 925); restored = that file', ok=rb_restore(t, base) == base
                and hashlib.sha256(base).hexdigest() == tm[RB] == RB_SDK_SHA),
           dict(file=RB, check='plan number set back to 924 = the frozen plan 924 k01 probe stage file (pinned)',
                ok=back is not None and back == probe and hashlib.sha256(probe).hexdigest() == RB_PROBE_SHA),
           dict(file=RB, check='origin is the SPARC overlay', ok=ent[RB][1] == os.path.join('07_kernel/v183.34/sparc', RB))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_928(stage, ent):
    """plan 928 (D235): the stage against m3p925-stage (pinned manifest): the same paths, content differs in vm_unix.c only; it is
    exactly vu_build(07 main file, 928); with the plan number set back it is the frozen plan 927 p01 probe stage file (pinned)
    byte for byte; it comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_925 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_925_SHA, 'pinned m3p925 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_925 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [VU], differ
    t = open(os.path.join(stage, VU), 'rb').read()
    main = open(os.path.join('07_kernel', VU), 'rb').read()
    probe = open(os.path.join(VU_PROBE, VU), 'rb').read()
    back = vu_number_back(t)
    pre = [dict(file=VU, check='= vu_build(07 main file, 928); restored = 07 main file; marker positions and texts', ok=vu_restore(t, main) == main and back is not None),
           dict(file=VU, check='plan number set back to 927 = the frozen plan 927 p01 probe stage file (pinned)',
                ok=back is not None and back == probe and hashlib.sha256(probe).hexdigest() == VU_PROBE_SHA),
           dict(file=VU, check='origin is the SPARC overlay', ok=ent[VU][1] == os.path.join('07_kernel/v183.34/sparc', VU))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_930(stage, ent):
    """plan 930 (D236): the stage against m3p928-stage (pinned manifest): the same paths, content differs in mach_process.c only; it
    is exactly mp_build(07 main file, 930); with the plan number set back it is the frozen plan 929 q01 probe stage file (pinned)
    byte for byte; it comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_928 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_928_SHA, 'pinned m3p928 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_928 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == [MP], differ
    t = open(os.path.join(stage, MP), 'rb').read()
    main = open(os.path.join('07_kernel', MP), 'rb').read()
    probe = open(os.path.join(MP_PROBE, MP), 'rb').read()
    back = mp_number_back(t)
    pre = [dict(file=MP, check='= mp_build(07 main file, 930); restored = 07 main file; marker positions and texts', ok=mp_restore(t, main) == main and back is not None),
           dict(file=MP, check='plan number set back to 929 = the frozen plan 929 q01 probe stage file (pinned)',
                ok=back is not None and back == probe and hashlib.sha256(probe).hexdigest() == MP_PROBE_SHA),
           dict(file=MP, check='origin is the SPARC overlay', ok=ent[MP][1] == os.path.join('07_kernel/v183.34/sparc', MP))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_935(stage, ent):
    """plan 935 (D239, D240, D242): the stage against m3p930-stage (pinned manifest): the same paths, content differs in the five libc
    files only; each is exactly libc_build(stem, 07 main file, 935); with the plan number set back it is its frozen probe stage file
    (plan 933 v2 or plan 934 s01, pinned) byte for byte; each comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_930 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_930_SHA, 'pinned m3p930 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_930 + '.manifest.json'))['files']}
    assert set(tm) == set(ent), sorted(set(tm) ^ set(ent))[:5]
    files = sorted(LIBC_DIR + s_ + '.c' for s_ in LIBC)
    differ = sorted(k for k in ent if ent[k][2] != tm[k])
    assert differ == files, differ
    r1, r2, r3 = [], [], []
    for s_ in sorted(LIBC):
        rel = LIBC_DIR + s_ + '.c'
        t = open(os.path.join(stage, rel), 'rb').read()
        main = open(os.path.join('07_kernel', rel), 'rb').read()
        probe = open(os.path.join(LIBC[s_][2], rel), 'rb').read()
        back = libc_number_back(s_, t)
        r1.append(libc_restore(s_, t, main) == main and back is not None)
        r2.append(back is not None and back == probe and hashlib.sha256(probe).hexdigest() == LIBC[s_][3])
        r3.append(ent[rel][1] == os.path.join('07_kernel/v183.34/sparc', rel))
    who = LIBC_DIR + '{' + ','.join(sorted(LIBC)) + '}.c'
    pre = [dict(file=who, check='= libc_build(stem, 07 main file, 935); restored = 07 main file; marker position and text', ok=all(r1)),
           dict(file=who, check='plan number set back = the frozen probe stage file (plan 933 v2, plan 934 s01; pinned)', ok=all(r2)),
           dict(file=who, check='origin is the SPARC overlay', ok=all(r3))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_939(stage, ent):
    """plan 939 (D247, D249, D250, D251): the stage against m3p935-stage (pinned manifest): its paths plus src/machdep/i386/libc/dihelp.c
    (added), no other file differs; dihelp.c is the frozen plan 938 p06 probe stage file byte for byte (pinned); it comes from the SPARC
    overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_935 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_935_SHA, 'pinned m3p935 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_935 + '.manifest.json'))['files']}
    assert DIHELP not in tm and set(ent) == set(tm) | {DIHELP}, sorted(set(ent) ^ (set(tm) | {DIHELP}))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    t = open(os.path.join(stage, DIHELP), 'rb').read()
    probe = open(os.path.join(DIHELP_PROBE, DIHELP), 'rb').read()
    pre = [dict(file=DIHELP, check='added to the m3p935-stage paths; no other file differs', ok=True),
           dict(file=DIHELP, check='= the frozen plan 938 p06 probe stage file (pinned)',
                ok=t == probe and hashlib.sha256(probe).hexdigest() == DIHELP_SHA and ent[DIHELP][2] == DIHELP_SHA),
           dict(file=DIHELP, check='origin is the SPARC overlay', ok=ent[DIHELP][1] == os.path.join('07_kernel/v183.34/sparc', DIHELP))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_941(stage, ent):
    """plan 941 (D252, D253, D254): the stage against m3p939-stage (pinned manifest): its paths plus src/machdep/i386/libc/sparclib.s
    (added), no other file differs; sparclib.s is the frozen plan 940 p01 probe stage file byte for byte (pinned); it comes from the SPARC
    overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_939 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_939_SHA, 'pinned m3p939 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_939 + '.manifest.json'))['files']}
    assert SPARCLIB not in tm and set(ent) == set(tm) | {SPARCLIB}, sorted(set(ent) ^ (set(tm) | {SPARCLIB}))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    t = open(os.path.join(stage, SPARCLIB), 'rb').read()
    probe = open(os.path.join(SPARCLIB_PROBE, SPARCLIB), 'rb').read()
    pre = [dict(file=SPARCLIB, check='added to the m3p939-stage paths; no other file differs', ok=True),
           dict(file=SPARCLIB, check='= the frozen plan 940 p01 probe stage file (pinned)',
                ok=t == probe and hashlib.sha256(probe).hexdigest() == SPARCLIB_SHA and ent[SPARCLIB][2] == SPARCLIB_SHA),
           dict(file=SPARCLIB, check='origin is the SPARC overlay', ok=ent[SPARCLIB][1] == os.path.join('07_kernel/v183.34/sparc', SPARCLIB))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_943(stage, ent):
    """plan 943 (D255, D256): the stage against m3p941-stage (pinned manifest): its paths plus src/machdep/sparc/locore.s (added), no
    other file differs; locore.s is the frozen plan 942 p02 probe stage file byte for byte (pinned); it comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_941 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_941_SHA, 'pinned m3p941 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_941 + '.manifest.json'))['files']}
    assert LOCORE not in tm and set(ent) == set(tm) | {LOCORE}, sorted(set(ent) ^ (set(tm) | {LOCORE}))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    t = open(os.path.join(stage, LOCORE), 'rb').read()
    probe = open(os.path.join(LOCORE_PROBE, LOCORE), 'rb').read()
    pre = [dict(file=LOCORE, check='added to the m3p941-stage paths; no other file differs', ok=True),
           dict(file=LOCORE, check='= the frozen plan 942 p02 probe stage file (pinned)',
                ok=t == probe and hashlib.sha256(probe).hexdigest() == LOCORE_SHA and ent[LOCORE][2] == LOCORE_SHA),
           dict(file=LOCORE, check='origin is the SPARC overlay', ok=ent[LOCORE][1] == os.path.join('07_kernel/v183.34/sparc', LOCORE))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_946(stage, ent):
    """plan 946 (D258, D259): the stage against m3p943-stage (pinned manifest): its paths plus src/machdep/sparc/midasm.s (added), no
    other file differs; midasm.s is the frozen plan 945 p01 probe stage file byte for byte (pinned); it comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_943 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_943_SHA, 'pinned m3p943 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_943 + '.manifest.json'))['files']}
    assert MIDASM not in tm and set(ent) == set(tm) | {MIDASM}, sorted(set(ent) ^ (set(tm) | {MIDASM}))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    t = open(os.path.join(stage, MIDASM), 'rb').read()
    probe = open(os.path.join(MIDASM_PROBE, MIDASM), 'rb').read()
    pre = [dict(file=MIDASM, check='added to the m3p943-stage paths; no other file differs', ok=True),
           dict(file=MIDASM, check='= the frozen plan 945 p01 probe stage file (pinned)',
                ok=t == probe and hashlib.sha256(probe).hexdigest() == MIDASM_SHA and ent[MIDASM][2] == MIDASM_SHA),
           dict(file=MIDASM, check='origin is the SPARC overlay', ok=ent[MIDASM][1] == os.path.join('07_kernel/v183.34/sparc', MIDASM))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_948(stage, ent):
    """plan 948 (D261, D262): the stage against m3p946-stage (pinned manifest): the same paths; only src/machdep/i386/checksum_16.c differs
    (replaced), = the m68k 07 file byte for byte (pinned), from the SPARC overlay; src/machdep/i386/ufs_machdep.c is the 07 main file (pinned)."""
    import hashlib
    assert hashlib.sha256(open(STAGE_946 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_946_SHA, 'pinned m3p946 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_946 + '.manifest.json'))['files']}
    assert set(ent) == set(tm), sorted(set(ent) ^ set(tm))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [CKSUM], differ
    t = open(os.path.join(stage, CKSUM), 'rb').read()
    m = open('07_kernel/src/machdep/m68k/checksum_16.c', 'rb').read()
    pre = [dict(file=CKSUM, check='the only path that differs from m3p946-stage', ok=True),
           dict(file=CKSUM, check='= the m68k 07 file byte for byte (pinned)', ok=t == m and hashlib.sha256(m).hexdigest() == CKSUM_SHA and ent[CKSUM][2] == CKSUM_SHA),
           dict(file=CKSUM, check='origin is the SPARC overlay', ok=ent[CKSUM][1] == os.path.join('07_kernel/v183.34/sparc', CKSUM)),
           dict(file=UFS, check='the 07 main file (pinned), unchanged', ok=ent[UFS][1] == os.path.join('07_kernel', UFS) and ent[UFS][2] == UFS_SHA == tm[UFS])]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_950(stage, ent):
    """plan 950 (D263, D264): the stage against m3p948-stage (pinned manifest): the same paths; exactly the four MD4 files differ (replaced),
    each = its pinned plan 949 candidate (= the frozen p08 probe stage file), from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_948 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_948_SHA, 'pinned m3p948 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_948 + '.manifest.json'))['files']}
    assert set(ent) == set(tm), sorted(set(ent) ^ set(tm))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == sorted(MD4), differ
    pre = [dict(file=k, check='= the pinned plan 949 candidate (the p08 probe stage file)', ok=open(os.path.join(stage, k), 'rb').read() == open(os.path.join(MD4_PROBE, k), 'rb').read()
                and hashlib.sha256(open(os.path.join(MD4_PROBE, k), 'rb').read()).hexdigest() == h == ent[k][2]) for k, h in sorted(MD4.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(MD4)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_953(stage, ent):
    """plan 953 (D265-D267): the stage against m3p950-stage (pinned manifest): the same paths; exactly the CK953 file differs (replaced), its bytes
    = the pinned SHA, from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_950 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_950_SHA, 'pinned m3p950 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_950 + '.manifest.json'))['files']}
    assert set(ent) == set(tm), sorted(set(ent) ^ set(tm))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == sorted(CK953), differ
    pre = [dict(file=k, check='= the pinned plan 953 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2]) for k, h in sorted(CK953.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(CK953)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_957(stage, ent):
    """plan 957 (D270, D271): the stage against m3p953-stage (pinned manifest): its paths plus the four SM957 files (added, none in the base),
    no old file differs; each added file's bytes = its pinned SHA = its manifest SHA; each comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_953 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_953_SHA, 'pinned m3p953 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_953 + '.manifest.json'))['files']}
    assert not (set(SM957) & set(tm)) and set(ent) == set(tm) | set(SM957), sorted(set(ent) ^ (set(tm) | set(SM957)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p953-stage paths; no other file differs', ok=True) for k in sorted(SM957)]
    pre += [dict(file=k, check='= the pinned plan 957 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(SM957.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(SM957)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre

def precheck_959(stage, ent):
    """plan 959 (D272, D273): the stage against m3p957-stage (pinned manifest): its paths plus the US959 file (added, not in the base), no old
    file differs; the added file's bytes = its pinned SHA = its manifest SHA; it comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_957 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_957_SHA, 'pinned m3p957 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_957 + '.manifest.json'))['files']}
    assert not (set(US959) & set(tm)) and set(ent) == set(tm) | set(US959), sorted(set(ent) ^ (set(tm) | set(US959)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p957-stage paths; no other file differs', ok=True) for k in sorted(US959)]
    pre += [dict(file=k, check='= the pinned plan 959 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(US959.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(US959)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre

def precheck_961(stage, ent):
    """plan 961 (D274, D275): the stage against m3p959-stage (pinned manifest): its paths plus the C3961 files (added, not in the base), no old
    file differs; the added files' bytes = their pinned SHA = their manifest SHA; they come from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_959 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_959_SHA, 'pinned m3p959 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_959 + '.manifest.json'))['files']}
    assert not (set(C3961) & set(tm)) and set(ent) == set(tm) | set(C3961), sorted(set(ent) ^ (set(tm) | set(C3961)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p959-stage paths; no other file differs', ok=True) for k in sorted(C3961)]
    pre += [dict(file=k, check='= the pinned plan 961 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(C3961.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(C3961)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_964(stage, ent):
    """plan 964 (D277, D278, D279): the stage against m3p961-stage (pinned manifest): its paths plus the KS964 files (added, not in the base), no
    old file differs; the added files' bytes = their pinned SHA = their manifest SHA; they come from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_961 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_961_SHA, 'pinned m3p961 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_961 + '.manifest.json'))['files']}
    assert not (set(KS964) & set(tm)) and set(ent) == set(tm) | set(KS964), sorted(set(ent) ^ (set(tm) | set(KS964)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p961-stage paths; no other file differs', ok=True) for k in sorted(KS964)]
    pre += [dict(file=k, check='= the pinned plan 964 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(KS964.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(KS964)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_966(stage, ent):
    """plan 966 (D282, D283): the stage against m3p964-stage (pinned manifest): its paths plus the IC966 file (added, not in the base), no old
    file differs; the added file's bytes = its pinned SHA = its manifest SHA; it comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_964 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_964_SHA, 'pinned m3p964 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_964 + '.manifest.json'))['files']}
    assert not (set(IC966) & set(tm)) and set(ent) == set(tm) | set(IC966), sorted(set(ent) ^ (set(tm) | set(IC966)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p964-stage paths; no other file differs', ok=True) for k in sorted(IC966)]
    pre += [dict(file=k, check='= the pinned plan 966 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(IC966.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(IC966)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre



def precheck_968(stage, ent):
    """plan 968 (D286): the stage against m3p966-stage (pinned manifest): its paths plus the ED968 file (added, not in the base), no old file
    differs; the added file's bytes = its pinned SHA = its manifest SHA; it comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_966 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_966_SHA, 'pinned m3p966 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_966 + '.manifest.json'))['files']}
    assert not (set(ED968) & set(tm)) and set(ent) == set(tm) | set(ED968), sorted(set(ent) ^ (set(tm) | set(ED968)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p966-stage paths; no other file differs', ok=True) for k in sorted(ED968)]
    pre += [dict(file=k, check='= the pinned plan 968 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(ED968.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(ED968)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_972(stage, ent):
    """plan 972 (D290): the stage against m3p968-stage (pinned manifest): its paths plus the ZC972 file (added, not in the base), no old file
    differs; the added file's bytes = its pinned SHA = its manifest SHA; it comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_968 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_968_SHA, 'pinned m3p968 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_968 + '.manifest.json'))['files']}
    assert not (set(ZC972) & set(tm)) and set(ent) == set(tm) | set(ZC972), sorted(set(ent) ^ (set(tm) | set(ZC972)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p968-stage paths; no other file differs', ok=True) for k in sorted(ZC972)]
    pre += [dict(file=k, check='= the pinned plan 972 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(ZC972.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(ZC972)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_974(stage, ent):
    """plan 974 (D294): the stage against m3p972-stage (pinned manifest): its paths plus the ZA974 file (added, not in the base), no old file
    differs; the added file's bytes = its pinned SHA = its manifest SHA; it comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_972 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_972_SHA, 'pinned m3p972 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_972 + '.manifest.json'))['files']}
    assert not (set(ZA974) & set(tm)) and set(ent) == set(tm) | set(ZA974), sorted(set(ent) ^ (set(tm) | set(ZA974)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p972-stage paths; no other file differs', ok=True) for k in sorted(ZA974)]
    pre += [dict(file=k, check='= the pinned plan 974 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(ZA974.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(ZA974)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_977(stage, ent):
    """plan 977 (D298): the stage against m3p974-stage (pinned manifest): its paths plus the two SC977 files (added, not in the base), no old
    file differs; each added file's bytes = its pinned SHA = its manifest SHA; each comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_974 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_974_SHA, 'pinned m3p974 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_974 + '.manifest.json'))['files']}
    assert not (set(SC977) & set(tm)) and set(ent) == set(tm) | set(SC977), sorted(set(ent) ^ (set(tm) | set(SC977)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p974-stage paths; no other file differs', ok=True) for k in sorted(SC977)]
    pre += [dict(file=k, check='= the pinned plan 977 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(SC977.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(SC977)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_979(stage, ent):
    """plan 979 (D302, D303): the stage against m3p977-stage (pinned manifest): its paths plus the SCC979 file (added, not in the base), no
    old file differs; the added file's bytes = its pinned SHA = its manifest SHA; it comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_977 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_977_SHA, 'pinned m3p977 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_977 + '.manifest.json'))['files']}
    assert not (set(SCC979) & set(tm)) and set(ent) == set(tm) | set(SCC979), sorted(set(ent) ^ (set(tm) | set(SCC979)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p977-stage paths; no other file differs', ok=True) for k in sorted(SCC979)]
    pre += [dict(file=k, check='= the pinned plan 979 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(SCC979.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(SCC979)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_981(stage, ent):
    """plan 981 (D304, D305): the stage against m3p979-stage (pinned manifest): its paths plus the SRS981 file (added, not in the base), no
    old file differs; the added file's bytes = its pinned SHA = its manifest SHA; it comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_979 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_979_SHA, 'pinned m3p979 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_979 + '.manifest.json'))['files']}
    assert not (set(SRS981) & set(tm)) and set(ent) == set(tm) | set(SRS981), sorted(set(ent) ^ (set(tm) | set(SRS981)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p979-stage paths; no other file differs', ok=True) for k in sorted(SRS981)]
    pre += [dict(file=k, check='= the pinned plan 981 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(SRS981.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(SRS981)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_987(stage, ent):
    """plan 987 (D321, D322): the stage against m3p981-stage (pinned manifest): its paths plus the four FB987 files (added, not in the base),
    no old file differs; each added file's bytes = its pinned SHA = its manifest SHA; each comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_981 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_981_SHA, 'pinned m3p981 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_981 + '.manifest.json'))['files']}
    assert not (set(FB987) & set(tm)) and set(ent) == set(tm) | set(FB987), sorted(set(ent) ^ (set(tm) | set(FB987)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p981-stage paths; no other file differs', ok=True) for k in sorted(FB987)]
    pre += [dict(file=k, check='= the pinned plan 987 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(FB987.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(FB987)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_989(stage, ent):
    """plan 989 (D323, D324): the stage against m3p987-stage (pinned manifest): its paths plus the SG989 file (added, not in the base), no old
    file differs; the added file's bytes = its pinned SHA = its manifest SHA; it comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_987 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_987_SHA, 'pinned m3p987 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_987 + '.manifest.json'))['files']}
    assert not (set(SG989) & set(tm)) and set(ent) == set(tm) | set(SG989), sorted(set(ent) ^ (set(tm) | set(SG989)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p987-stage paths; no other file differs', ok=True) for k in sorted(SG989)]
    pre += [dict(file=k, check='= the pinned plan 989 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(SG989.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(SG989)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_992(stage, ent):
    """plan 992 (D326, D327): the stage against m3p989-stage (pinned manifest): its paths plus the LE992 files (added, not in the base), no old
    file differs; each added file's bytes = its pinned SHA = its manifest SHA; they come from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_989 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_989_SHA, 'pinned m3p989 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_989 + '.manifest.json'))['files']}
    assert not (set(LE992) & set(tm)) and set(ent) == set(tm) | set(LE992), sorted(set(ent) ^ (set(tm) | set(LE992)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p989-stage paths; no other file differs', ok=True) for k in sorted(LE992)]
    pre += [dict(file=k, check='= the pinned plan 992 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(LE992.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(LE992)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_994(stage, ent):
    """plan 994 (D329, D330): the stage against m3p992-stage (pinned manifest): its paths plus the KDP994 file (added, not in the base), no old
    file differs; the added file's bytes = its pinned SHA = its manifest SHA; it comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_992 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_992_SHA, 'pinned m3p992 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_992 + '.manifest.json'))['files']}
    assert not (set(KDP994) & set(tm)) and set(ent) == set(tm) | set(KDP994), sorted(set(ent) ^ (set(tm) | set(KDP994)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p992-stage paths; no other file differs', ok=True) for k in sorted(KDP994)]
    pre += [dict(file=k, check='= the pinned plan 994 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(KDP994.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(KDP994)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_996(stage, ent):
    """plan 996 (D332, D333): the stage against m3p994-stage (pinned manifest): its paths plus the CD996 files (added, not in the base), no old
    file differs; the added files' bytes = their pinned SHA = their manifest SHA; they come from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_994 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_994_SHA, 'pinned m3p994 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_994 + '.manifest.json'))['files']}
    assert not (set(CD996) & set(tm)) and set(ent) == set(tm) | set(CD996), sorted(set(ent) ^ (set(tm) | set(CD996)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p994-stage paths; no other file differs', ok=True) for k in sorted(CD996)]
    pre += [dict(file=k, check='= the pinned plan 996 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(CD996.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(CD996)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1000(stage, ent):
    """plan 1000 (D337, D338): the stage against m3p996-stage (pinned manifest): its paths plus the PP1000 files (added, not in the base), no
    old file differs; the added files' bytes = their pinned SHA = their manifest SHA; they come from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_996 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_996_SHA, 'pinned m3p996 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_996 + '.manifest.json'))['files']}
    assert not (set(PP1000) & set(tm)) and set(ent) == set(tm) | set(PP1000), sorted(set(ent) ^ (set(tm) | set(PP1000)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p996-stage paths; no other file differs', ok=True) for k in sorted(PP1000)]
    pre += [dict(file=k, check='= the pinned plan 1000 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(PP1000.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(PP1000)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1003(stage, ent):
    """plan 1003 (D340, D341): the stage against m3p1000-stage (pinned manifest): its paths plus the CC1003 files (added, not in the base), no
    old file differs; the added files' bytes = their pinned SHA = their manifest SHA; they come from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_1000 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1000_SHA, 'pinned m3p1000 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_1000 + '.manifest.json'))['files']}
    assert not (set(CC1003) & set(tm)) and set(ent) == set(tm) | set(CC1003), sorted(set(ent) ^ (set(tm) | set(CC1003)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p1000-stage paths; no other file differs', ok=True) for k in sorted(CC1003)]
    pre += [dict(file=k, check='= the pinned plan 1003 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(CC1003.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(CC1003)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1005(stage, ent):
    """plan 1005 (D342, D343): the stage against m3p1003-stage (pinned manifest): its paths plus the FS1005 files (added, not in the base), no
    old file differs; the added files' bytes = their pinned SHA = their manifest SHA; they come from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_1003 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1003_SHA, 'pinned m3p1003 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_1003 + '.manifest.json'))['files']}
    assert not (set(FS1005) & set(tm)) and set(ent) == set(tm) | set(FS1005), sorted(set(ent) ^ (set(tm) | set(FS1005)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p1003-stage paths; no other file differs', ok=True) for k in sorted(FS1005)]
    pre += [dict(file=k, check='= the pinned plan 1005 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(FS1005.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(FS1005)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre

def precheck_1009(stage, ent):
    """plan 1009 (D345, D346, D347): the stage against m3p1005-stage (pinned manifest): its paths plus the PCB1009 file (added, not in the
    base), no old file differs; the added file's bytes = its pinned SHA = its manifest SHA; it comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_1005 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1005_SHA, 'pinned m3p1005 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_1005 + '.manifest.json'))['files']}
    assert not (set(PCB1009) & set(tm)) and set(ent) == set(tm) | set(PCB1009), sorted(set(ent) ^ (set(tm) | set(PCB1009)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p1005-stage paths; no other file differs', ok=True) for k in sorted(PCB1009)]
    pre += [dict(file=k, check='= the pinned plan 1009 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(PCB1009.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(PCB1009)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre

def precheck_1018(stage, ent):
    """plan 1018 (D349, D355, D356): the stage against m3p1009-stage (pinned manifest): its paths plus the TRAP1018 file (added, not in the
    base), no old file differs; the added file's bytes = its pinned SHA = its manifest SHA; it comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_1009 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1009_SHA, 'pinned m3p1009 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_1009 + '.manifest.json'))['files']}
    assert not (set(TRAP1018) & set(tm)) and set(ent) == set(tm) | set(TRAP1018), sorted(set(ent) ^ (set(tm) | set(TRAP1018)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p1009-stage paths; no other file differs', ok=True) for k in sorted(TRAP1018)]
    pre += [dict(file=k, check='= the pinned plan 1018 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(TRAP1018.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(TRAP1018)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1020(stage, ent):
    """plan 1020 (D358): the stage against m3p1018-stage (pinned manifest): its paths without dihelp.c and with dihelp.s; exactly the NOTICE1020
    files differ; they and dihelp.s have their pinned bytes and come from the SPARC overlay; a changed file has the code tokens of its
    m3p1018-stage text (comments and white space removed)."""
    import hashlib
    assert hashlib.sha256(open(STAGE_1018 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1018_SHA, 'pinned m3p1018 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_1018 + '.manifest.json'))['files']}
    want = (set(tm) - {DIHELP}) | set(DIHELPS1020)
    assert DIHELP in tm and not (set(DIHELPS1020) & set(tm)) and set(ent) == want, sorted(set(ent) ^ want)[:5]
    differ = sorted(k for k in tm if k != DIHELP and ent[k][2] != tm[k])
    assert differ == sorted(NOTICE1020), sorted(set(differ) ^ set(NOTICE1020))[:5]
    pins = dict(NOTICE1020, **DIHELPS1020)
    rd = lambda r, k: open(os.path.join(r, k), encoding='latin1').read()
    pre = [dict(file=k, check='= the pinned plan 1020 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
           for k, h in sorted(pins.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(pins)]
    pre += [dict(file=k, check='code tokens = the m3p1018-stage text', ok=tokens(rd(stage, k)) == tokens(rd(STAGE_1018, k))) for k in sorted(NOTICE1020)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1023(stage, ent):
    """plan 1023 (D361): the stage against m3p1020-stage (pinned manifest): its paths plus the FA1023 files (added, not in the base), no
    old file differs; the added files' bytes = their pinned SHA = their manifest SHA; they come from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_1020 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1020_SHA, 'pinned m3p1020 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_1020 + '.manifest.json'))['files']}
    assert not (set(FA1023) & set(tm)) and set(ent) == set(tm) | set(FA1023), sorted(set(ent) ^ (set(tm) | set(FA1023)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p1020-stage paths; no other file differs', ok=True) for k in sorted(FA1023)]
    pre += [dict(file=k, check='= the pinned plan 1023 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(FA1023.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(FA1023)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1026(stage, ent):
    """plan 1026 (D364): the stage against m3p1023-stage (pinned manifest): its paths plus the CL1026 files (added, not in the base), no
    old file differs; the added files' bytes = their pinned SHA = their manifest SHA; they come from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_1023 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1023_SHA, 'pinned m3p1023 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_1023 + '.manifest.json'))['files']}
    assert not (set(CL1026) & set(tm)) and set(ent) == set(tm) | set(CL1026), sorted(set(ent) ^ (set(tm) | set(CL1026)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p1023-stage paths; no other file differs', ok=True) for k in sorted(CL1026)]
    pre += [dict(file=k, check='= the pinned plan 1026 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(CL1026.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(CL1026)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1028(stage, ent):
    """plan 1028 (D366): the stage against m3p1026-stage (pinned manifest): its paths plus the SR1028 files (added, not in the base), no
    old file differs; the added files' bytes = their pinned SHA = their manifest SHA; they come from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_1026 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1026_SHA, 'pinned m3p1026 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_1026 + '.manifest.json'))['files']}
    assert not (set(SR1028) & set(tm)) and set(ent) == set(tm) | set(SR1028), sorted(set(ent) ^ (set(tm) | set(SR1028)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ
    pre = [dict(file=k, check='added to the m3p1026-stage paths; no other file differs', ok=True) for k in sorted(SR1028)]
    pre += [dict(file=k, check='= the pinned plan 1028 text', ok=hashlib.sha256(open(os.path.join(stage, k), 'rb').read()).hexdigest() == h == ent[k][2])
            for k, h in sorted(SR1028.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(SR1028)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1030(stage, ent):
    """plan 1030 (D368): the stage against m3p1028-stage (pinned manifest): its paths plus the PS1030 files (added, not in the base); of the old
    files exactly pmap.h differs; the three have their pinned bytes and come from the SPARC overlay; pmap.h turned back with pre1030.json is the old one."""
    import hashlib
    import pre1030_tree
    assert hashlib.sha256(open(STAGE_1028 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1028_SHA, 'pinned m3p1028 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_1028 + '.manifest.json'))['files']}
    assert not (set(PS1030) & set(tm)) and set(ent) == set(tm) | set(PS1030), sorted(set(ent) ^ (set(tm) | set(PS1030)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == sorted(PMAP1030), sorted(set(differ) ^ set(PMAP1030))[:5]
    rd = lambda r, k: open(os.path.join(r, k), 'rb').read()
    pins, (pm,) = dict(PS1030, **PMAP1030), PMAP1030
    pre = [dict(file=k, check='added to the m3p1028-stage paths; only pmap.h of the old files differs', ok=True) for k in sorted(PS1030)]
    pre += [dict(file=k, check='= the pinned plan 1030 text', ok=hashlib.sha256(rd(stage, k)).hexdigest() == h == ent[k][2]) for k, h in sorted(pins.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(pins)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    tab = json.load(open(pre1030_tree.TABLE, encoding='utf-8'))['files'][pre1030_tree.PMAP]
    pre += [dict(file=pm, check='turned back = the m3p1028-stage text', ok=pre1030_tree.restore_text(rd(stage, pm), tab) == rd(STAGE_1028, pm))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1032(stage, ent):
    """plan 1032 (D370): the stage against m3p1030-stage (pinned manifest): its paths plus pmap.c (added, not in the base); of the old files exactly
    pmap_srmmu.c differs; both have their pinned bytes and come from the SPARC overlay; pmap_srmmu.c turned back with pre1032.json is the old one."""
    import hashlib
    import pre1032_tree
    assert hashlib.sha256(open(STAGE_1030 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1030_SHA, 'pinned m3p1030 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_1030 + '.manifest.json'))['files']}
    new, old = sorted(PS1032)
    assert new not in tm and old in tm and set(ent) == set(tm) | {new}, sorted(set(ent) ^ (set(tm) | {new}))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [old], sorted(set(differ) ^ {old})[:5]
    rd = lambda r, k: open(os.path.join(r, k), 'rb').read()
    pre = [dict(file=new, check='added to the m3p1030-stage paths; only pmap_srmmu.c of the old files differs', ok=True)]
    pre += [dict(file=k, check='= the pinned plan 1032 text', ok=hashlib.sha256(rd(stage, k)).hexdigest() == h == ent[k][2]) for k, h in sorted(PS1032.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(PS1032)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    tab = json.load(open(pre1032_tree.TABLE, encoding='utf-8'))['files'][pre1032_tree.SRMMU]
    pre += [dict(file=old, check='turned back = the m3p1030-stage text', ok=pre1032_tree.restore_text(rd(stage, old), tab) == rd(STAGE_1030, old))]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1035(stage, ent):
    """plan 1035 (D373): the stage against m3p1032-stage (pinned manifest): its paths plus prom.c and atou.c (added, not in the base); no old file
    differs; both have their pinned bytes and come from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_1032 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1032_SHA, 'pinned m3p1032 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_1032 + '.manifest.json'))['files']}
    new = sorted(PS1035)
    assert not set(new) & set(tm) and set(ent) == set(tm) | set(new), sorted(set(ent) ^ (set(tm) | set(new)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ[:5]
    rd = lambda k: open(os.path.join(stage, k), 'rb').read()
    pre = [dict(file=k, check='added to the m3p1032-stage paths; no old file differs', ok=True) for k in new]
    pre += [dict(file=k, check='= the pinned plan 1035 text', ok=hashlib.sha256(rd(k)).hexdigest() == h == ent[k][2]) for k, h in sorted(PS1035.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in new]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1037(stage, ent):
    """plan 1037 (D375): the stage against m3p1035-stage (pinned manifest): its paths plus autoconf.c (added, not in the base); no old file differs;
    it has its pinned bytes and comes from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_1035 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1035_SHA, 'pinned m3p1035 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_1035 + '.manifest.json'))['files']}
    new = sorted(PS1037)
    assert not set(new) & set(tm) and set(ent) == set(tm) | set(new), sorted(set(ent) ^ (set(tm) | set(new)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ[:5]
    rd = lambda k: open(os.path.join(stage, k), 'rb').read()
    pre = [dict(file=k, check='added to the m3p1035-stage paths; no old file differs', ok=True) for k in new]
    pre += [dict(file=k, check='= the pinned plan 1037 text', ok=hashlib.sha256(rd(k)).hexdigest() == h == ent[k][2]) for k, h in sorted(PS1037.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in new]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1041(stage, ent):
    """plan 1041 (D379): the stage against m3p1037-stage (pinned manifest): its paths plus map_alloc.c and fpu_sim.c (added, not in the base); no old
    file differs; both have their pinned bytes and come from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_1037 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1037_SHA, 'pinned m3p1037 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_1037 + '.manifest.json'))['files']}
    new = sorted(PS1041)
    assert not set(new) & set(tm) and set(ent) == set(tm) | set(new), sorted(set(ent) ^ (set(tm) | set(new)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ[:5]
    rd = lambda k: open(os.path.join(stage, k), 'rb').read()
    pre = [dict(file=k, check='added to the m3p1037-stage paths; no old file differs', ok=True) for k in new]
    pre += [dict(file=k, check='= the pinned plan 1041 text', ok=hashlib.sha256(rd(k)).hexdigest() == h == ent[k][2]) for k, h in sorted(PS1041.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in new]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1044(stage, ent):
    """plan 1044 (D382): the stage against m3p1041-stage (pinned manifest): its paths plus BasicConsole.c, FBConsole.c and ev.c of SPARC (added, not in
    the base); no old file differs; they have their pinned bytes and come from the SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_1041 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1041_SHA, 'pinned m3p1041 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_1041 + '.manifest.json'))['files']}
    new = sorted(PS1044)
    assert not set(new) & set(tm) and set(ent) == set(tm) | set(new), sorted(set(ent) ^ (set(tm) | set(new)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == [], differ[:5]
    rd = lambda k: open(os.path.join(stage, k), 'rb').read()
    pre = [dict(file=k, check='added to the m3p1041-stage paths; no old file differs', ok=True) for k in new]
    pre += [dict(file=k, check='= the pinned plan 1044 text', ok=hashlib.sha256(rd(k)).hexdigest() == h == ent[k][2]) for k, h in sorted(PS1044.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in new]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1049(stage, ent):
    """plan 1049 (D387): the stage against m3p1044-stage (pinned manifest): its paths plus bsd/dev/sparc/conf.c (added); the content differs in conf/vers.c,
    bsd/kern/init_sysent.c and bsd/vfs/vfs_conf.c only (replaced); the four have their pinned bytes (the plan 1048 p01 texts), come from the SPARC
    overlay and are m5_sparc_dfsp.make of the 07 file each is made from."""
    import hashlib
    import m5_sparc_dfsp
    assert hashlib.sha256(open(STAGE_1044 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1044_SHA, 'pinned m3p1044 manifest'
    tm = {e[0]: e[2] for e in json.load(open(STAGE_1044 + '.manifest.json'))['files']}
    new, old = sorted(k for k in PS1049 if k not in tm), sorted(k for k in PS1049 if k in tm)
    assert new == ['src/bsd/dev/sparc/conf.c'] and set(ent) == set(tm) | set(new), sorted(set(ent) ^ (set(tm) | set(new)))[:5]
    differ = sorted(k for k in tm if ent[k][2] != tm[k])
    assert differ == old, differ[:5]
    rd = lambda k: open(os.path.join(stage, k), 'rb').read()
    unit = {m5_sparc_dfsp.UNITS[u]: u for u in m5_sparc_dfsp.UNITS}
    pre = [dict(file=k, check='added to the m3p1044-stage paths', ok=True) for k in new]
    pre += [dict(file=k, check='replaced in the m3p1044-stage paths; no other old file differs', ok=True) for k in old]
    pre += [dict(file=k, check='= the pinned plan 1049 text', ok=hashlib.sha256(rd(k)).hexdigest() == h == ent[k][2]) for k, h in sorted(PS1049.items())]
    pre += [dict(file=k, check='origin is the SPARC overlay', ok=ent[k][1] == os.path.join('07_kernel/v183.34/sparc', k)) for k in sorted(PS1049)]
    pre += [dict(file=k, check='= m5_sparc_dfsp.make of its 07 file', ok=rd(k).decode('latin1') == m5_sparc_dfsp.make(unit[k], open(m5_sparc_dfsp.FROM07[unit[k]], 'rb').read().decode('latin1')))
            for k in sorted(PS1049)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1052(stage, ent):
    """plan 1052 (D390): the stage against m3p1049-stage (pinned manifest): its entries unchanged plus the three MAIN_07 files of plan 1052
    (added); each of the three has its pinned bytes, comes from its 07 main file byte for byte and has no common or SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_1049 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1049_SHA, 'pinned m3p1049 manifest'
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1049 + '.manifest.json'))['files']}
    new = sorted(k for k, v in MAIN_07.items() if v == 1052)
    assert new == sorted(PS1052) and not set(new) & set(tb), new
    assert set(ent) == set(tb) | set(new), sorted(set(ent) ^ (set(tb) | set(new)))[:5]
    bad = [k for k in sorted(tb) if list(ent[k]) != tb[k]]
    assert not bad, bad[:5]
    rd = lambda p: open(p, 'rb').read()
    pre = [dict(file=k, check='added to the m3p1049-stage paths', ok=True) for k in new]
    pre += [dict(file=k, check='= the pinned plan 1052 text', ok=hashlib.sha256(rd(os.path.join(stage, k))).hexdigest() == PS1052[k] == ent[k][2]) for k in new]
    pre += [dict(file=k, check='origin is the 07 main file, byte for byte', ok=ent[k][1] == os.path.join('07_kernel', k) and rd(os.path.join(stage, k)) == rd(os.path.join('07_kernel', k)))
            for k in new]
    pre += [dict(file=k, check='no common or SPARC overlay of it', ok=not any(os.path.exists(os.path.join(r, k)) for r in OVL)) for k in new]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1055(stage, ent):
    """plan 1055 (D393): the stage against m3p1052-stage (pinned manifest): its entries unchanged plus the ten ADD_07 files of plan 1055 (added);
    each has its pinned bytes, comes from its 07 file byte for byte and has no common or SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_1052 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1052_SHA, 'pinned m3p1052 manifest'
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1052 + '.manifest.json'))['files']}
    new = sorted(k for k, v in ADD_07.items() if v[1] == 1055)
    assert new == sorted(PS1055) and not set(new) & set(tb), new
    assert set(ent) == set(tb) | set(new), sorted(set(ent) ^ (set(tb) | set(new)))[:5]
    bad = [k for k in sorted(tb) if list(ent[k]) != tb[k]]
    assert not bad, bad[:5]
    rd = lambda p: open(p, 'rb').read()
    pre = [dict(file=k, check='added to the m3p1052-stage paths', ok=True) for k in new]
    pre += [dict(file=k, check='= the pinned plan 1055 text', ok=hashlib.sha256(rd(os.path.join(stage, k))).hexdigest() == PS1055[k] == ent[k][2]) for k in new]
    pre += [dict(file=k, check='origin is its 07 file, byte for byte', ok=ent[k][1] == ADD_07[k][0] and rd(os.path.join(stage, k)) == rd(ADD_07[k][0])) for k in new]
    pre += [dict(file=k, check='no common or SPARC overlay of it', ok=not any(os.path.exists(os.path.join(r, k)) for r in OVL)) for k in new]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1057(stage, ent):
    """plan 1057 (D395): the stage against m3p1055-stage (pinned manifest): its entries unchanged plus the sixteen ADD_1057 files (added);
    each has its pinned bytes, comes from its 07 file byte for byte and has no common or SPARC overlay."""
    import hashlib
    assert hashlib.sha256(open(STAGE_1055 + '.manifest.json', 'rb').read()).hexdigest() == STAGE_1055_SHA, 'pinned m3p1055 manifest'
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1055 + '.manifest.json'))['files']}
    new = sorted(k for k, v in ADD_1057.items() if v[1] == 1057)
    assert new == sorted(PS1057) and not set(new) & set(tb), new
    assert set(ent) == set(tb) | set(new), sorted(set(ent) ^ (set(tb) | set(new)))[:5]
    bad = [k for k in sorted(tb) if list(ent[k]) != tb[k]]
    assert not bad, bad[:5]
    rd = lambda p: open(p, 'rb').read()
    pre = [dict(file=k, check='added to the m3p1055-stage paths', ok=True) for k in new]
    pre += [dict(file=k, check='= the pinned plan 1057 text', ok=hashlib.sha256(rd(os.path.join(stage, k))).hexdigest() == PS1057[k] == ent[k][2]) for k in new]
    pre += [dict(file=k, check='origin is its 07 file, byte for byte', ok=ent[k][1] == ADD_1057[k][0] and rd(os.path.join(stage, k)) == rd(ADD_1057[k][0])) for k in new]
    pre += [dict(file=k, check='no common or SPARC overlay of it', ok=not any(os.path.exists(os.path.join(r, k)) for r in OVL)) for k in new]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_table(stage, ent, plan, table, base, base_sha):
    """the stage against an earlier stage (pinned manifest): its entries unchanged plus the files of the table (added);
    each has its pinned bytes, comes from its 07 file byte for byte and has no common or SPARC overlay."""
    name = os.path.basename(base)
    assert sha(base + '.manifest.json') == base_sha, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(base + '.manifest.json'))['files']}
    new = sorted(table)
    assert not set(new) & set(tb), 'already in ' + name
    assert set(ent) == set(tb) | set(new), sorted(set(ent) ^ (set(tb) | set(new)))[:5]
    bad = [k for k in sorted(tb) if list(ent[k]) != tb[k]]
    assert not bad, bad[:5]
    rd = lambda p: open(p, 'rb').read()
    pre = [dict(file=k, check='added to the %s paths' % name, ok=table[k][1] == plan) for k in new]
    pre += [dict(file=k, check='= the pinned plan %d text' % plan, ok=sha(os.path.join(stage, k)) == table[k][2] == ent[k][2]) for k in new]
    pre += [dict(file=k, check='origin is its 07 file, byte for byte', ok=ent[k][1] == table[k][0] and rd(os.path.join(stage, k)) == rd(table[k][0])) for k in new]
    pre += [dict(file=k, check='no common or SPARC overlay of it', ok=not any(os.path.exists(os.path.join(r, k)) for r in OVL)) for k in new]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1062(stage, ent):
    """plan 1062 (D396): the stage against m3p1057-stage plus the 123 files of stage_sparc_add/1062.json."""
    return precheck_table(stage, ent, 1062, ADD_1062, STAGE_1057, STAGE_1057_SHA)


def precheck_1069(stage, ent):
    """plan 1069 (D398): the stage against m3p1062-stage plus the five files of stage_sparc_add/1069.json."""
    return precheck_table(stage, ent, 1069, ADD_1069, STAGE_1062, STAGE_1062_SHA)


def want_1118():
    """stage path -> (SHA-256, overlay file) of the plan 1118 texts that come from an overlay of the SPARC stage (pre1118.json)"""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pre1118.json'), encoding='utf-8') as f:
        T = json.load(f)
    want = {c['file'][len(r) + 1:]: (c['after'], c['file']) for c in T['changed'] for r in OVL if c['file'].startswith(r + '/')}
    assert sorted(want) == ['src/driverkit/sparc/SPARCKernDeviceDescription.m']
    return want


def precheck_1118(stage, ent):
    """plan 1118 (D419): the stage against m3p1113-base-stage: no path added, exactly one overlay file changed (a statement, comments only), every other entry unchanged."""
    name = os.path.basename(STAGE_1113)
    assert sha(STAGE_1113 + '.manifest.json') == STAGE_1113_SHA, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1113 + '.manifest.json'))['files']}
    want = want_1118()
    assert set(ent) == set(tb), sorted(set(ent) ^ set(tb))[:5]
    assert sorted(k for k in tb if list(ent[k]) != tb[k]) == sorted(want), 'changed paths'
    pre = [dict(file=k, check='its bytes differ from %s, its origin does not' % name, ok=ent[k][2] != tb[k][2] and ent[k][1] == tb[k][1] == want[k][1]) for k in sorted(want)]
    pre += [dict(file=k, check='= the pinned plan 1118 text', ok=sha(os.path.join(stage, k)) == want[k][0] == ent[k][2] == sha(want[k][1])) for k in sorted(want)]
    pre += [dict(file=k, check='code tokens as in %s' % name, ok=tokens(open(os.path.join(stage, k)).read()) == tokens(open(os.path.join(STAGE_1113, k)).read())) for k in sorted(want)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def want_1132():
    """stage path -> (origin, SHA-256) of the entries plan 1132 changes: nextdev_private/bsd/dev/sparc/SUNMouse.h (pre1132.json), by the origin of the entry
    (the stage path has another directory), that the stage takes from today's 07 (a file of the frozen base keeps its text until stage_current.py refresh)"""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pre1132.json'), encoding='utf-8') as f:
        T = json.load(f)
    after = {c['file']: c['after'] for c in T['changed'] if c['file'].startswith('07_kernel/nextdev_private/')}
    assert len(after) == 1 and len(T['changed']) == 2
    fz = {e[0] for e in json.load(open(BASE + '.manifest.json'))['files']}
    want = {e[0]: (e[1], after[e[1]]) for e in json.load(open(STAGE_1131 + '.manifest.json'))['files'] if e[1] in after and e[0] not in fz}
    assert len(want) == 1
    return want


def precheck_1132(stage, ent):
    """plan 1132 (D431): the stage against m3p1131-base-stage: no path added, exactly the one entry of want_1132 changed (comments only), every other entry unchanged."""
    name = os.path.basename(STAGE_1131)
    assert sha(STAGE_1131 + '.manifest.json') == STAGE_1131_SHA, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1131 + '.manifest.json'))['files']}
    want = want_1132()
    assert set(ent) == set(tb), sorted(set(ent) ^ set(tb))[:5]
    assert sorted(k for k in tb if list(ent[k]) != tb[k]) == sorted(want), 'changed paths'
    line = re.compile(r'^// \tCopyright \(c\) 1992 NeXT Computer, Inc\.  All rights reserved\. $', re.M)   # the NeXT line is a // comment, as in the Darwin file
    rd = lambda p: line.sub('', open(p, encoding='latin1').read())
    pre = [dict(file=k, check='origin and SHA-256 as pinned; the bytes are those of the stage; code tokens as in %s' % name,
                ok=tuple(ent[k][1:3]) == want[k] and sha(os.path.join(stage, k)) == want[k][1] and tokens(rd(os.path.join(stage, k))) == tokens(rd(os.path.join(STAGE_1131, k)))) for k in sorted(want)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def want_1131():
    """stage path -> (origin, SHA-256) of the entries plan 1131 changes: the nextdev_private files of pre1131.json, by the origin of the entry
    (the stage path has another directory), that the stage takes from today's 07 (a file of the frozen base keeps its text until stage_current.py refresh)"""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pre1131.json'), encoding='utf-8') as f:
        T = json.load(f)
    after = {c['file']: c['after'] for c in T['changed'] if c['file'].startswith('07_kernel/nextdev_private/')}
    assert len(after) == 81 and len(T['changed']) == 82
    fz = {e[0] for e in json.load(open(BASE + '.manifest.json'))['files']}
    want = {e[0]: (e[1], after[e[1]]) for e in json.load(open(STAGE_1128 + '.manifest.json'))['files'] if e[1] in after and e[0] not in fz}
    assert len(want) == 44
    return want


def precheck_1131(stage, ent):
    """plan 1131 (D430): the stage against m3p1128-base-stage: no path added, exactly the 44 entries of want_1131 changed (comments only), every other entry unchanged."""
    name = os.path.basename(STAGE_1128)
    assert sha(STAGE_1128 + '.manifest.json') == STAGE_1128_SHA, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1128 + '.manifest.json'))['files']}
    want = want_1131()
    assert set(ent) == set(tb), sorted(set(ent) ^ set(tb))[:5]
    assert sorted(k for k in tb if list(ent[k]) != tb[k]) == sorted(want), 'changed paths'
    line = re.compile(r'^// \tCopyright \(c\) 1992 NeXT Computer, Inc\.  All rights reserved\. $', re.M)   # three files have the NeXT line as a // comment
    rd = lambda p: line.sub('', open(p, encoding='latin1').read())
    pre = [dict(file=k, check='origin and SHA-256 as pinned; the bytes are those of the stage; code tokens as in %s' % name,
                ok=tuple(ent[k][1:3]) == want[k] and sha(os.path.join(stage, k)) == want[k][1] and tokens(rd(os.path.join(stage, k))) == tokens(rd(os.path.join(STAGE_1128, k)))) for k in sorted(want)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1128(stage, ent):
    """plan 1128 (D427): the m68k FPSP of pull request 2; the SPARC stage is m3p1127-base-stage, entry for entry."""
    name = os.path.basename(STAGE_1127)
    assert sha(STAGE_1127 + '.manifest.json') == STAGE_1127_SHA, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1127 + '.manifest.json'))['files']}
    assert set(ent) == set(tb), sorted(set(ent) ^ set(tb))[:5]
    assert [k for k in sorted(tb) if list(ent[k]) != tb[k]] == [], 'changed paths'
    assert all(sha(os.path.join(stage, k)) == tb[k][2] for k in tb), 'stage content'
    return [dict(file='(all)', check='%d entries as in %s' % (len(tb), name), ok=True)]


def want_1127():
    """stage path -> (origin, SHA-256) of the four SPARC overlay files plan 1127 changes (pre1127.json)"""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pre1127.json'), encoding='utf-8') as f:
        T = json.load(f)
    want = {c['file'][len(r) + 1:]: (c['file'], c['after']) for c in T['changed'] for r in OVL if c['file'].startswith(r + '/')}
    assert len(want) == len(T['changed']) == 4
    return want


def precheck_1127(stage, ent):
    """plan 1127 (D426): the stage against m3p1126-base-stage: no path added, exactly the four entries of want_1127 changed (comments only), every other entry unchanged."""
    name = os.path.basename(STAGE_1126)
    assert sha(STAGE_1126 + '.manifest.json') == STAGE_1126_SHA, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1126 + '.manifest.json'))['files']}
    want = want_1127()
    assert set(ent) == set(tb), sorted(set(ent) ^ set(tb))[:5]
    assert sorted(k for k in tb if list(ent[k]) != tb[k]) == sorted(want), 'changed paths'
    rd = lambda p: open(p, encoding='latin1').read()
    pre = [dict(file=k, check='origin and SHA-256 as pinned; the bytes are those of the stage; code tokens as in %s' % name,
                ok=tuple(ent[k][1:3]) == want[k] and sha(os.path.join(stage, k)) == want[k][1] and tokens(rd(os.path.join(stage, k))) == tokens(rd(os.path.join(STAGE_1126, k)))) for k in sorted(want)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def want_1126():
    """stage path -> (origin, SHA-256) of the entries plan 1126 changes: the 07 main files of pre1126.json that the stage takes from today's 07
    (a file of the frozen base keeps its text until stage_current.py refresh)"""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pre1126.json'), encoding='utf-8') as f:
        T = json.load(f)
    tb = {e[0] for e in json.load(open(STAGE_1123 + '.manifest.json'))['files']}
    fz = {e[0] for e in json.load(open(BASE + '.manifest.json'))['files']}
    want = {c['file'][len('07_kernel/'):]: (c['file'], c['after']) for c in T['changed']}
    assert len(want) == 46 and not any(os.path.exists(os.path.join(r, k)) for r in OVL for k in want)
    want = {k: v for k, v in want.items() if k in tb and k not in fz}
    assert len(want) == 38
    return want


def precheck_1126(stage, ent):
    """plan 1126 (D425): the stage against m3p1123-base-stage: no path added, exactly the 38 entries of want_1126 changed (comments only), every other entry unchanged."""
    name = os.path.basename(STAGE_1123)
    assert sha(STAGE_1123 + '.manifest.json') == STAGE_1123_SHA, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1123 + '.manifest.json'))['files']}
    want = want_1126()
    assert set(ent) == set(tb), sorted(set(ent) ^ set(tb))[:5]
    assert sorted(k for k in tb if list(ent[k]) != tb[k]) == sorted(want), 'changed paths'
    rd = lambda p: open(p, encoding='latin1').read()
    pre = [dict(file=k, check='origin and SHA-256 as pinned; the bytes are those of the stage; code tokens as in %s' % name,
                ok=tuple(ent[k][1:3]) == want[k] and sha(os.path.join(stage, k)) == want[k][1] and tokens(rd(os.path.join(stage, k))) == tokens(rd(os.path.join(STAGE_1123, k)))) for k in sorted(want)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def want_1123():
    """stage path -> (origin, SHA-256) of the two entries plan 1123 changes: BasicConsole.c is the overlay text (pre1123.json); ip_output.c has no overlay
    any more, so it is the 07 main file's entry of the frozen base (stage_current.py refresh then puts today's text in)"""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pre1123.json'), encoding='utf-8') as f:
        T = json.load(f)
    want = {c['file'][len(r) + 1:]: (c['file'], c['after']) for c in T['changed'] for r in OVL if c['file'].startswith(r + '/')}
    assert sorted(want) == ['src/bsd/dev/sparc/BasicConsole.c']
    ip = 'src/bsd/netinet/ip_output.c'
    base = [e for e in json.load(open(BASE + '.manifest.json'))['files'] if e[0] == ip]
    assert len(base) == 1 and base[0][1] == '07_kernel/' + ip and not any(os.path.exists(os.path.join(r, ip)) for r in OVL)
    want[ip] = tuple(base[0][1:3])
    return want


def precheck_1123(stage, ent):
    """plan 1123 (D424): the stage against m3p1120-base-stage: no path added, exactly two entries changed (want_1123), every other entry unchanged."""
    name = os.path.basename(STAGE_1120)
    assert sha(STAGE_1120 + '.manifest.json') == STAGE_1120_SHA, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1120 + '.manifest.json'))['files']}
    want = want_1123()
    assert set(ent) == set(tb), sorted(set(ent) ^ set(tb))[:5]
    assert sorted(k for k in tb if list(ent[k]) != tb[k]) == sorted(want), 'changed paths'
    pre = [dict(file=k, check='origin and SHA-256 as pinned; the bytes are those of the stage', ok=tuple(ent[k][1:3]) == want[k] and sha(os.path.join(stage, k)) == want[k][1]) for k in sorted(want)]
    bc = 'src/bsd/dev/sparc/BasicConsole.c'
    pre.append(dict(file=bc, check='code tokens as in %s' % name, ok=tokens(open(os.path.join(stage, bc)).read()) == tokens(open(os.path.join(STAGE_1120, bc)).read())))
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1120(stage, ent):
    """plan 1120 (D419): the stage against m3p1118-base-stage: plan 1120 changed one 07 main file only (m68k, comments), so every entry is unchanged."""
    assert sha(STAGE_1118 + '.manifest.json') == STAGE_1118_SHA, 'pinned %s manifest' % os.path.basename(STAGE_1118)
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1118 + '.manifest.json'))['files']}
    assert set(ent) == set(tb), sorted(set(ent) ^ set(tb))[:5]
    assert not [k for k in tb if list(ent[k]) != tb[k]], 'changed paths'
    return [dict(file='*', check='every entry as in %s' % os.path.basename(STAGE_1118), ok=True)]


def precheck_1113(stage, ent):
    """plan 1113 (D419): the stage against m3p1111-base-stage: plan 1113 changed 07 main files only (comments), so every entry is unchanged."""
    assert sha(STAGE_1111 + '.manifest.json') == STAGE_1111_SHA, 'pinned %s manifest' % os.path.basename(STAGE_1111)
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1111 + '.manifest.json'))['files']}
    assert set(ent) == set(tb), sorted(set(ent) ^ set(tb))[:5]
    assert not [k for k in tb if list(ent[k]) != tb[k]], 'changed paths'
    return [dict(file='*', check='every entry as in %s' % os.path.basename(STAGE_1111), ok=True)]


def want_1111():
    """stage path -> (SHA-256, overlay file) of the plan 1111 texts that come from an overlay of the SPARC stage (pre1111.json)"""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pre1111.json'), encoding='utf-8') as f:
        T = json.load(f)
    want = {c['file'][len(r) + 1:]: (c['after'], c['file']) for c in T['changed'] for r in OVL if c['file'].startswith(r + '/')}
    assert sorted(want) == ['src/bsd/kern/subr_prf.c', 'src/bsd/netinet/ip_output.c', 'src/bsd/netinet/tcp_output.c', 'src/driverkit/sparc/SPARCKernBus.m', 'src/ipc/ipc_kmsg.c', 'src/kern/mach_clock.c', 'src/vm/vm_kern.c', 'src/vm/vm_resident.c']
    return want


def precheck_1111(stage, ent):
    """plan 1111 (D419): the stage against m3p1109-base-stage: no path added, exactly eight overlay files changed (notices, comments only), every other entry unchanged."""
    name = os.path.basename(STAGE_1109)
    assert sha(STAGE_1109 + '.manifest.json') == STAGE_1109_SHA, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1109 + '.manifest.json'))['files']}
    want = want_1111()
    assert set(ent) == set(tb), sorted(set(ent) ^ set(tb))[:5]
    assert sorted(k for k in tb if list(ent[k]) != tb[k]) == sorted(want), 'changed paths'
    pre = [dict(file=k, check='its bytes differ from %s, its origin does not' % name, ok=ent[k][2] != tb[k][2] and ent[k][1] == tb[k][1] == want[k][1]) for k in sorted(want)]
    pre += [dict(file=k, check='= the pinned plan 1111 text', ok=sha(os.path.join(stage, k)) == want[k][0] == ent[k][2] == sha(want[k][1])) for k in sorted(want)]
    pre += [dict(file=k, check='code tokens as in %s' % name, ok=tokens(open(os.path.join(stage, k)).read()) == tokens(open(os.path.join(STAGE_1109, k)).read())) for k in sorted(want)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def want_1109():
    """stage path -> (SHA-256, overlay file) of the plan 1109 texts that come from an overlay of the SPARC stage (pre1109.json)"""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pre1109.json'), encoding='utf-8') as f:
        T = json.load(f)
    want = {c['file'][len(r) + 1:]: (c['after'], c['file']) for c in T['changed'] for r in OVL if c['file'].startswith(r + '/')}
    assert sorted(want) == ['src/bsd/kern/init_sysent.c', 'src/bsd/kern/kern_clock.c', 'src/bsd/kern/kern_fork.c', 'src/bsd/netinet/tcp_input.c', 'src/machdep/sparc/machdep.c', 'src/machdep/sparc/trap.c']
    return want


def precheck_1109(stage, ent):
    """plan 1109 (D419): the stage against m3p1106-base-stage: no path added, exactly six overlay files changed (notices, comments only), every other entry unchanged."""
    name = os.path.basename(STAGE_1106)
    assert sha(STAGE_1106 + '.manifest.json') == STAGE_1106_SHA, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1106 + '.manifest.json'))['files']}
    want = want_1109()
    assert set(ent) == set(tb), sorted(set(ent) ^ set(tb))[:5]
    assert sorted(k for k in tb if list(ent[k]) != tb[k]) == sorted(want), 'changed paths'
    pre = [dict(file=k, check='its bytes differ from %s, its origin does not' % name, ok=ent[k][2] != tb[k][2] and ent[k][1] == tb[k][1] == want[k][1]) for k in sorted(want)]
    pre += [dict(file=k, check='= the pinned plan 1109 text', ok=sha(os.path.join(stage, k)) == want[k][0] == ent[k][2] == sha(want[k][1])) for k in sorted(want)]
    pre += [dict(file=k, check='code tokens as in %s' % name, ok=tokens(open(os.path.join(stage, k)).read()) == tokens(open(os.path.join(STAGE_1106, k)).read())) for k in sorted(want)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def want_1106():
    """stage path -> (SHA-256, overlay file) of the plan 1106 texts that come from an overlay of the SPARC stage (pre1106.json)"""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pre1106.json'), encoding='utf-8') as f:
        T = json.load(f)
    want = {c['file'][len(r) + 1:]: (c['after'], c['file']) for c in T['changed'] for r in OVL if c['file'].startswith(r + '/')}
    assert sorted(want) == ['src/bsd/dev/sparc/conf.c', 'src/kern/callout.c', 'src/kern/ns_timer.c']
    return want


def precheck_1106(stage, ent):
    """plan 1106 (D419): the stage against m3p1097-stage: no path added, exactly three overlay files changed (notices, comments only), every other entry unchanged."""
    name = os.path.basename(STAGE_1097)
    assert sha(STAGE_1097 + '.manifest.json') == STAGE_1097_SHA, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1097 + '.manifest.json'))['files']}
    want = want_1106()
    assert set(ent) == set(tb), sorted(set(ent) ^ set(tb))[:5]
    assert sorted(k for k in tb if list(ent[k]) != tb[k]) == sorted(want), 'changed paths'
    pre = [dict(file=k, check='its bytes differ from %s, its origin does not' % name, ok=ent[k][2] != tb[k][2] and ent[k][1] == tb[k][1] == want[k][1]) for k in sorted(want)]
    pre += [dict(file=k, check='= the pinned plan 1106 text', ok=sha(os.path.join(stage, k)) == want[k][0] == ent[k][2] == sha(want[k][1])) for k in sorted(want)]
    pre += [dict(file=k, check='code tokens as in %s' % name, ok=tokens(open(os.path.join(stage, k)).read()) == tokens(open(os.path.join(STAGE_1097, k)).read())) for k in sorted(want)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def want_1097():
    """stage path -> SHA-256 of its plan 1097 text (pre1097.json: the 13 changed files; the new header by its row)"""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pre1097.json'), encoding='utf-8') as f:
        T = json.load(f)
    want = {c['file'][len(OVL[1]) + 1:]: c['after'] for c in T['changed']}
    want.update({p[len(OVL[1]) + 1:]: re.search(r'file SHA-256 ([0-9a-f]{64})', [r for r in T['provenance_rows'] if r.startswith(p + '\t')][0]).group(1) for p in T['files']})
    assert len(want) == 14
    return want


def precheck_1097(stage, ent):
    """plan 1097 (D418): the stage against m3p1093-stage: no path added, exactly 14 changed (13 overlay files in their bytes, vmmeter.h also in its origin), every other entry unchanged."""
    name = os.path.basename(STAGE_1093)
    assert sha(STAGE_1093 + '.manifest.json') == STAGE_1093_SHA, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1093 + '.manifest.json'))['files']}
    want, vm = want_1097(), 'src/bsd/sys/vmmeter.h'
    assert set(ent) == set(tb), sorted(set(ent) ^ set(tb))[:5]
    assert sorted(k for k in tb if list(ent[k]) != tb[k]) == sorted(want), 'changed paths'
    rd = lambda p: open(p, 'rb').read()
    pre = [dict(file=k, check='its bytes differ from %s; its origin differs for vmmeter.h only' % name, ok=ent[k][2] != tb[k][2] and (ent[k][1] != tb[k][1]) == (k == vm)) for k in sorted(want)]
    pre += [dict(file=k, check='= the pinned plan 1097 text', ok=sha(os.path.join(stage, k)) == want[k] == ent[k][2]) for k in sorted(want)]
    pre += [dict(file=k, check='origin is its overlay file, byte for byte', ok=ent[k][1] == OVL[1] + '/' + k and rd(os.path.join(stage, k)) == rd(OVL[1] + '/' + k)) for k in sorted(want)]
    pre += [dict(file=k, check='overlays of it: the SPARC one', ok=[r for r in OVL if os.path.exists(os.path.join(r, k))] == [OVL[1]]) for k in sorted(want)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1093(stage, ent):
    """plan 1093 (D414): the stage against m3p1090-stage: exactly two paths added (esp.c and scsi_subr.c, SPARC overlay files without a main file), every other entry unchanged."""
    name = os.path.basename(STAGE_1090)
    assert sha(STAGE_1090 + '.manifest.json') == STAGE_1090_SHA, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1090 + '.manifest.json'))['files']}
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm6_sparc_specs', '1093-p01.json')) as f:
        want = json.load(f)['files']
    ov = sorted(k for k, v in SPARC_C.items() if v == 1093)
    assert ov == sorted(want) == ['src/bsd/dev/sparc/esp.c', 'src/bsd/dev/sparc/scsi_subr.c'] and all(want[k][0] == OVL[1] + '/' + k for k in ov)
    assert not set(tb) - set(ent) and sorted(set(ent) - set(tb)) == ov, sorted(set(ent) ^ set(tb))[:5]
    assert [k for k in tb if list(ent[k]) != tb[k]] == [], 'changed paths'
    rd = lambda p: open(p, 'rb').read()
    pre = [dict(file=k, check='absent from %s and without a 07 main file' % name, ok=k not in tb and not os.path.lexists(os.path.join(STAGE_1090, k)) and not os.path.lexists('07_kernel/' + k)) for k in ov]
    pre += [dict(file=k, check='= the pinned plan 1093 text', ok=sha(os.path.join(stage, k)) == want[k][1] == ent[k][2]) for k in ov]
    pre += [dict(file=k, check='origin is its overlay file, byte for byte', ok=ent[k][1] == want[k][0] and rd(os.path.join(stage, k)) == rd(want[k][0])) for k in ov]
    pre += [dict(file=k, check='overlays of it: the SPARC one', ok=[r for r in OVL if os.path.exists(os.path.join(r, k))] == [OVL[1]]) for k in ov]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1090(stage, ent):
    """plan 1090 (D413): the stage against m3p1086-stage: no path added, exactly two changed (kern_prot.c and ip_output.c, now the overlay files), every other entry unchanged."""
    name = os.path.basename(STAGE_1086)
    assert sha(STAGE_1086 + '.manifest.json') == STAGE_1086_SHA, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1086 + '.manifest.json'))['files']}
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm6_sparc_specs', '1090-p01.json')) as f:
        want = json.load(f)['files']
    ov = sorted(k for k, v in SPARC_C.items() if v == 1090)
    assert ov == sorted(want) == ['src/bsd/kern/kern_prot.c', 'src/bsd/netinet/ip_output.c'] and all(want[k][0] == OVL[1] + '/' + k for k in ov)
    assert set(ent) == set(tb), sorted(set(ent) ^ set(tb))[:5]
    assert sorted(k for k in tb if list(ent[k]) != tb[k]) == ov, 'changed paths'
    rd = lambda p: open(p, 'rb').read()
    pre = [dict(file=k, check='its bytes and its origin differ from %s, where it is the 07 main file' % name, ok=ent[k][2] != tb[k][2] and tb[k][1] == '07_kernel/' + k) for k in ov]
    pre += [dict(file=k, check='= the pinned plan 1090 text', ok=sha(os.path.join(stage, k)) == want[k][1] == ent[k][2]) for k in ov]
    pre += [dict(file=k, check='origin is its overlay file, byte for byte', ok=ent[k][1] == want[k][0] and rd(os.path.join(stage, k)) == rd(want[k][0])) for k in ov]
    pre += [dict(file=k, check='overlays of it: the SPARC one', ok=[r for r in OVL if os.path.exists(os.path.join(r, k))] == [OVL[1]]) for k in ov]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def want_1086():
    """stage path -> (07 file, pinned SHA-256) of plan 1086: the table and the overlay files (the hashes are those of the probe specification)."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm6_sparc_specs', '1086-p01.json')) as f:
        F = json.load(f)['files']
    ov = sorted([k for k, v in SPARC_C.items() if v == 1086] + [LOCORE, MIDASM])
    want = dict({k: (v[0], v[2]) for k, v in ADD_1086.items()}, **{k: (OVL[1] + '/' + k, F[k][1]) for k in ov})
    assert {k: list(v) for k, v in want.items()} == F and not set(ov) & set(ADD_1086) and (len(want), len(ov)) == (5, 4)
    return want, ov


def precheck_1086(stage, ent):
    """plan 1086 (D413): the stage against m3p1077-stage: two paths added, exactly three changed in their bytes only (locore.s, midasm.s and sparcfb.c), every other entry unchanged."""
    name = os.path.basename(STAGE_1077)
    assert sha(STAGE_1077 + '.manifest.json') == STAGE_1077_SHA, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1077 + '.manifest.json'))['files']}
    want, ov = want_1086()
    new, changed = sorted(set(want) - set(tb)), sorted(set(want) & set(tb))
    assert (new, changed) == (['src/bsd/dev/sparc/keytables.c', 'src/machdep/sparc/ioconf.c'], sorted([LOCORE, MIDASM, 'src/driverkit/libDriver/sparc/sparcfb.c']))
    assert set(ent) == set(tb) | set(new), sorted(set(ent) ^ (set(tb) | set(new)))[:5]
    assert sorted(k for k in tb if list(ent[k]) != tb[k]) == changed, 'changed paths'
    rd = lambda p: open(p, 'rb').read()
    pre = [dict(file=k, check='added to the %s paths' % name, ok=k not in tb) for k in new]
    pre += [dict(file=k, check='its bytes differ from %s, its origin does not' % name, ok=ent[k][2] != tb[k][2] and ent[k][1] == tb[k][1]) for k in changed]
    pre += [dict(file=k, check='= the pinned plan 1086 text', ok=sha(os.path.join(stage, k)) == want[k][1] == ent[k][2]) for k in sorted(want)]
    pre += [dict(file=k, check='origin is its 07 file, byte for byte', ok=ent[k][1] == want[k][0] and rd(os.path.join(stage, k)) == rd(want[k][0])) for k in sorted(want)]
    pre += [dict(file=k, check='overlays of it: the SPARC one for an overlay file, else none',
                 ok=[r for r in OVL if os.path.exists(os.path.join(r, k))] == ([OVL[1]] if k in ov else [])) for k in sorted(want)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def want_1077():
    """stage path -> (07 file, pinned SHA-256) of plan 1077: the table and the overlay files (their hashes are those of the probe specification)."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm6_sparc_specs', '1077-p01.json')) as f:
        F = json.load(f)['files']
    ov = sorted(k for k, v in SPARC_C.items() if v == 1077)
    want = dict({k: (v[0], v[2]) for k, v in ADD_1077.items()}, **{k: (OVL[1] + '/' + k, F[k][1]) for k in ov})
    assert {k: list(v) for k, v in want.items()} == F and not set(ov) & set(ADD_1077) and (len(want), len(ov)) == (9, 4)
    return want, ov


def precheck_1077(stage, ent):
    """plan 1077 (D407): the stage against m3p1073-stage: seven paths added, exactly two changed (memcpy.c, now the overlay file, and the bytes of
    KernDeviceDescription.m), every other entry unchanged."""
    name = os.path.basename(STAGE_1073)
    assert sha(STAGE_1073 + '.manifest.json') == STAGE_1073_SHA, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1073 + '.manifest.json'))['files']}
    want, ov = want_1077()
    new, changed = sorted(set(want) - set(tb)), sorted(set(want) & set(tb))
    assert (len(new), changed) == (7, ['src/driverkit/KernDeviceDescription.m', 'src/driverkit/memcpy.c'])
    assert set(ent) == set(tb) | set(new), sorted(set(ent) ^ (set(tb) | set(new)))[:5]
    assert sorted(k for k in tb if list(ent[k]) != tb[k]) == changed, 'changed paths'
    rd = lambda p: open(p, 'rb').read()
    pre = [dict(file=k, check='added to the %s paths' % name, ok=k not in tb) for k in new]
    pre += [dict(file=k, check='its bytes differ from %s; its origin differs for the overlay file only' % name, ok=ent[k][2] != tb[k][2] and (ent[k][1] != tb[k][1]) == (k in ov)) for k in changed]
    pre += [dict(file=k, check='= the pinned plan 1077 text', ok=sha(os.path.join(stage, k)) == want[k][1] == ent[k][2]) for k in sorted(want)]
    pre += [dict(file=k, check='origin is its 07 file, byte for byte', ok=ent[k][1] == want[k][0] and rd(os.path.join(stage, k)) == rd(want[k][0])) for k in sorted(want)]
    pre += [dict(file=k, check='overlays of it: the SPARC one for an overlay file, else none',
                 ok=[r for r in OVL if os.path.exists(os.path.join(r, k))] == ([OVL[1]] if k in ov else [])) for k in sorted(want)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def want_1073():
    """stage path -> (07 file, pinned SHA-256) of plan 1073: the table and the overlay files (their hashes are those of the probe specification)."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm6_sparc_specs', '1073-p01.json')) as f:
        F = json.load(f)['files']
    ov = sorted([k for k, v in list(SPARC_C.items()) + list(OVLFROM.items()) if v == 1073] + ['src/machdep/sparc/pmap.h'])
    want = dict({k: (v[0], v[2]) for k, v in ADD_1073.items()}, **{k: (OVL[1] + '/' + k, F[k][1]) for k in ov})
    assert {k: list(v) for k, v in want.items()} == F and not set(ov) & set(ADD_1073) and len(want) == 52
    return want, ov


def precheck_1073(stage, ent):
    """plan 1073 (D402): the stage against m3p1071-stage: 51 paths added, exactly one changed (the overlay header pmap.h), every other entry unchanged."""
    name = os.path.basename(STAGE_1071)
    assert sha(STAGE_1071 + '.manifest.json') == STAGE_1071_SHA, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1071 + '.manifest.json'))['files']}
    want, ov = want_1073()
    new, changed = sorted(set(want) - set(tb)), sorted(set(want) & set(tb))
    assert (len(new), changed) == (51, ['src/machdep/sparc/pmap.h'])
    assert set(ent) == set(tb) | set(new), sorted(set(ent) ^ (set(tb) | set(new)))[:5]
    assert sorted(k for k in tb if list(ent[k]) != tb[k]) == changed, 'changed paths'
    rd = lambda p: open(p, 'rb').read()
    pre = [dict(file=k, check='added to the %s paths' % name, ok=k not in tb) for k in new]
    pre += [dict(file=k, check='its bytes differ from %s, its origin does not' % name, ok=ent[k][2] != tb[k][2] and ent[k][1] == tb[k][1]) for k in changed]
    pre += [dict(file=k, check='= the pinned plan 1073 text', ok=sha(os.path.join(stage, k)) == want[k][1] == ent[k][2]) for k in sorted(want)]
    pre += [dict(file=k, check='origin is its 07 file, byte for byte', ok=ent[k][1] == want[k][0] and rd(os.path.join(stage, k)) == rd(want[k][0])) for k in sorted(want)]
    pre += [dict(file=k, check='overlays of it: the SPARC one for an overlay file, else none',
                 ok=[r for r in OVL if os.path.exists(os.path.join(r, k))] == ([OVL[1]] if k in ov else [])) for k in sorted(want)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def precheck_1071(stage, ent):
    """plan 1071 (D400): the stage against m3p1069-stage: one path added (sparcfb.c), exactly two changed (the local header and the SPARC
    MIG output, which is now a SPARC overlay), every other entry unchanged."""
    name = os.path.basename(STAGE_1069)
    assert sha(STAGE_1069 + '.manifest.json') == STAGE_1069_SHA, 'pinned %s manifest' % name
    tb = {e[0]: list(e[:3]) for e in json.load(open(STAGE_1069 + '.manifest.json'))['files']}
    want = dict({k: (v[0], v[2]) for k, v in ADD_1071.items()}, **{DSS_1071[0]: DSS_1071[1:]})
    new, changed = sorted(set(want) - set(tb)), sorted(set(want) & set(tb))
    assert (len(new), len(changed), len(want)) == (1, 2, 3) and set(ADD_1071) & set(tb) == set(ADD_1071) & set(ADD_1062)
    assert set(ent) == set(tb) | set(new), sorted(set(ent) ^ (set(tb) | set(new)))[:5]
    assert sorted(k for k in tb if list(ent[k]) != tb[k]) == changed, 'changed paths'
    rd = lambda p: open(p, 'rb').read()
    pre = [dict(file=k, check='added to the %s paths' % name, ok=ADD_1071[k][1] == 1071) for k in new]
    pre += [dict(file=k, check='its bytes and its origin differ from %s, or its bytes only (the header)' % name, ok=ent[k][2] != tb[k][2] and (ent[k][1] != tb[k][1]) == (k == DSS_1071[0])) for k in changed]
    pre += [dict(file=k, check='= the pinned plan 1071 text', ok=sha(os.path.join(stage, k)) == want[k][1] == ent[k][2]) for k in sorted(want)]
    pre += [dict(file=k, check='origin is its 07 file, byte for byte', ok=ent[k][1] == want[k][0] and rd(os.path.join(stage, k)) == rd(want[k][0])) for k in sorted(want)]
    pre += [dict(file=k, check='overlays of it: the SPARC one for the MIG output, else none',
                 ok=[r for r in OVL if os.path.exists(os.path.join(r, k))] == ([OVL[1]] if k == DSS_1071[0] else [])) for k in sorted(want)]
    assert all(x['ok'] for x in pre), [x for x in pre if not x['ok']]
    return pre


def cmd_cmd(which, out):
    if which == 'cc':
        src = open(os.path.join('08_build/runs', REF_RUN, 'run.cmd')).read().splitlines()
        body = [l for l in src if l.startswith(('RUN ', 'EXPECT '))]
        assert len([l for l in body if l.startswith('RUN ')]) == 296
        Ls = [rename_line(l) for l in body]
        assert sum(l.count(NEW) for l in Ls) == 2 * 148
    else:
        Dj = json.load(open(REF_DIAG_JSON))
        bad = {r['output'] for r in Dj['rows'] if r['rc']}
        assert len(bad) == 6
        src = [l for l in open(os.path.join('08_build/runs', REF_DIAG, 'run.cmd')).read().splitlines() if l.startswith('RUN ')]
        sel = [l for l in src if l.split()[-1] in bad]
        assert len(sel) == 6
        Ls = [rename_line(l) for l in sel] + ['EXPECT ' + rename_line(l.split()[-1])[len('stage/'):] for l in sel]
    head = '# plan 811 %s: %s commands with the output prefix %s -> %s (stage_sparc.py cmd)' % (which, REF_RUN if which == 'cc' else REF_DIAG, OLD, NEW)
    open(out, 'w').write('\n'.join([head] + Ls) + '\n')
    print('lines', len(Ls))


def check_run_inputs(rid, stage):
    rdir = os.path.join('08_build/runs', rid)
    for f in ('DONE', 'output.manifest', 'input.expected', 'input.actual', 'tools.expected', 'tools.actual', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), f
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read(), 'inputs differ'
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read(), 'tools differ'
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == os.path.normpath(stage)
    return rdir


def cmd_diag(rid, stage, outj):
    rdir = check_run_inputs(rid, stage)
    assert not os.path.exists(os.path.join(rdir, 'out')), 'run was published'
    man = W.read_manifest(rdir)
    runs = [l for l in open(os.path.join(rdir, 'run.cmd')).read().splitlines() if l.startswith('RUN ')]
    status = [l.split() for l in W.checked_log(rdir, man, 'status').splitlines()]
    assert len(status) == len(runs)
    ref = {r['output'][len('stage/' + OLD):]: r for r in json.load(open(REF_DIAG_JSON))['rows'] if r['rc']}
    rows = []
    for (k, rc), l in zip(status, runs):
        out = l.split()[-1]
        err = W.checked_log(rdir, man, '%s.err' % k)
        errs = [e for e in err.splitlines() if W.classify_error(e)]
        r0 = ref[out[len('stage/' + NEW):]]
        rows.append(dict(output=out, rc=int(rc), first_error=errs[0] if errs else None, ref_first_error=r0['first_error'],
                         same_first_error=bool(errs) and errs[0] == r0['first_error'], error_lines=errs,
                         same_error_lines=errs == r0['error_lines']))
    S = dict(commands=len(rows), failed=sum(1 for r in rows if r['rc']), same_first_error=sum(1 for r in rows if r['same_first_error']),
             same_error_lines=sum(1 for r in rows if r['same_error_lines']))
    json.dump(dict(plan=811, run=rid, stage=stage, manifest_sha256=sha(os.path.join(rdir, 'output.manifest')), summary=S, rows=rows),
              open(outj, 'w'), indent=1)
    print(json.dumps(S))


def cmd_gates(workdir):
    assert not os.path.exists(workdir), workdir
    os.makedirs(workdir)
    G = {}
    if PLAN >= 1132:                                        # plan 1132 (D431): 07_kernel before the texts of plan 1132 (pre1132_tree.py)
        import pre1132_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1132_tree.make(os.path.join(workdir, 'pre1132-tree')))
        st = os.path.join(workdir, 'sparc-1131')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1131', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1131 + '.manifest.json'))
        G['sparc1131'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1131:                                        # plan 1131 (D430): 07_kernel before the texts of plan 1131 (pre1131_tree.py)
        import pre1131_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1131_tree.make(os.path.join(workdir, 'pre1131-tree')))
        st = os.path.join(workdir, 'sparc-1128')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1128', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1128 + '.manifest.json'))
        G['sparc1128'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1128:                                        # plan 1128 (D427): 07_kernel before the texts of plan 1128 (pre1128_tree.py)
        import pre1128_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1128_tree.make(os.path.join(workdir, 'pre1128-tree')))
        st = os.path.join(workdir, 'sparc-1127')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1127', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1127 + '.manifest.json'))
        G['sparc1127'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1127:                                        # plan 1127 (D426): 07_kernel before the texts of plan 1127 (pre1127_tree.py)
        import pre1127_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1127_tree.make(os.path.join(workdir, 'pre1127-tree')))
        st = os.path.join(workdir, 'sparc-1126')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1126', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1126 + '.manifest.json'))
        G['sparc1126'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1126:                                        # plan 1126 (D425): 07_kernel before the texts of plan 1126 (pre1126_tree.py)
        import pre1126_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1126_tree.make(os.path.join(workdir, 'pre1126-tree')))
        st = os.path.join(workdir, 'sparc-1123')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1123', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1123 + '.manifest.json'))
        G['sparc1123'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1123:                                        # plan 1123 (D424): 07_kernel before the texts of plan 1123 (pre1123_tree.py)
        import pre1123_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1123_tree.make(os.path.join(workdir, 'pre1123-tree')))
        st = os.path.join(workdir, 'sparc-1120')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1120', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1120 + '.manifest.json'))
        G['sparc1120'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1120:                                        # plan 1120 (D419): 07_kernel without the statement of plan 1120 (pre1120_tree.py)
        import pre1120_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1120_tree.make(os.path.join(workdir, 'pre1120-tree')))
        st = os.path.join(workdir, 'sparc-1118')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1118', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1118 + '.manifest.json'))
        G['sparc1118'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1118:                                        # plan 1118 (D419): 07_kernel without the notices of plan 1118 (pre1118_tree.py)
        import pre1118_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1118_tree.make(os.path.join(workdir, 'pre1118-tree')))
        st = os.path.join(workdir, 'sparc-1113')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1113', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1113 + '.manifest.json'))
        G['sparc1113'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1113:                                        # plan 1113 (D419): 07_kernel without the notices of plan 1113 (pre1113_tree.py)
        import pre1113_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1113_tree.make(os.path.join(workdir, 'pre1113-tree')))
        st = os.path.join(workdir, 'sparc-1111')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1111', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1111 + '.manifest.json'))
        G['sparc1111'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1111:                                        # plan 1111 (D419): 07_kernel without the notices of plan 1111 (pre1111_tree.py)
        import pre1111_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1111_tree.make(os.path.join(workdir, 'pre1111-tree')))
        st = os.path.join(workdir, 'sparc-1109')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1109', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1109 + '.manifest.json'))
        G['sparc1109'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1109:                                        # plan 1109 (D419): 07_kernel without the notices of plan 1109 (pre1109_tree.py)
        import pre1109_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1109_tree.make(os.path.join(workdir, 'pre1109-tree')))
        st = os.path.join(workdir, 'sparc-1106')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1106', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1106 + '.manifest.json'))
        G['sparc1106'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1106:                                        # plan 1106 (D419): 07_kernel without the notices and with the .c shift helpers (pre1106_tree.py)
        import pre1106_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1106_tree.make(os.path.join(workdir, 'pre1106-tree')))
        st = os.path.join(workdir, 'sparc-1097')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1097', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1097 + '.manifest.json'))
        G['sparc1097'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1097:                                        # plan 1097 (D418): 07_kernel without the declarations and vmmeter.h (pre1097_tree.py)
        import pre1097_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1097_tree.make(os.path.join(workdir, 'pre1097-tree')))
        st = os.path.join(workdir, 'sparc-1093')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1093', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1093 + '.manifest.json'))
        G['sparc1093'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1093:                                        # plan 1093 (D414): 07_kernel without its two new files and rows (pre1093_tree.py)
        import pre1093_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1093_tree.make(os.path.join(workdir, 'pre1093-tree')))
        st = os.path.join(workdir, 'sparc-1090')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1090', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1090 + '.manifest.json'))
        G['sparc1090'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1090:                                        # plan 1090 (D413): 07_kernel without its two new files and rows (pre1090_tree.py)
        import pre1090_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1090_tree.make(os.path.join(workdir, 'pre1090-tree')))
        st = os.path.join(workdir, 'sparc-1086')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1086', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1086 + '.manifest.json'))
        G['sparc1086'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1086:                                        # plan 1086 (D413): 07_kernel as before (pre1086_tree.py), then as before plan 1081 (pre1081_tree.py)
        import pre1086_tree
        import pre1081_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1086_tree.make(os.path.join(workdir, 'pre1086-tree')))
        os.chdir(pre1081_tree.make(os.path.join(workdir, 'pre1081-tree')))
        st = os.path.join(workdir, 'sparc-1077')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1077', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1077 + '.manifest.json'))
        G['sparc1077'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1077:                                        # plan 1077 (D407): 07_kernel without its four new files and rows (pre1077_tree.py), then as before plan 1074 (pre1074_tree.py)
        import pre1077_tree
        import pre1074_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1077_tree.make(os.path.join(workdir, 'pre1077-tree')))
        os.chdir(pre1074_tree.make(os.path.join(workdir, 'pre1074-tree')))
        st = os.path.join(workdir, 'sparc-1073')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1073', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1073 + '.manifest.json'))
        G['sparc1073'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1073:                                        # plan 1073 (D402): 07_kernel without its 26 new files, three files and the documents as before, see pre1073_tree.py
        import pre1073_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1073_tree.make(os.path.join(workdir, 'pre1073-tree')))
        st = os.path.join(workdir, 'sparc-1071')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1071', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1071 + '.manifest.json'))
        G['sparc1071'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1071:                                        # plan 1071 (D400): 07_kernel without its two new files, the header as before, see pre1071_tree.py
        import pre1071_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1071_tree.make(os.path.join(workdir, 'pre1071-tree')))
        st = os.path.join(workdir, 'sparc-1069')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1069', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1069 + '.manifest.json'))
        G['sparc1069'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1069:                                        # plan 1069 (D398): 07_kernel without the three new files, see pre1069_tree.py
        import pre1069_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1069_tree.make(os.path.join(workdir, 'pre1069-tree')))
        st = os.path.join(workdir, 'sparc-1062')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1062', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1062 + '.manifest.json'))
        G['sparc1062'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1062:                                        # plan 1062 (D396): the earlier libDriver files and documents of 07_kernel, see pre1062_tree.py
        import pre1062_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1062_tree.make(os.path.join(workdir, 'pre1062-tree')))
        st = os.path.join(workdir, 'sparc-1057')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1057', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1057 + '.manifest.json'))
        G['sparc1057'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1057:                                        # plan 1057 (D395): 07 unchanged since plan 1055; the plan 1055 stage made in this tree
        workdir = os.path.abspath(workdir)
        st = os.path.join(workdir, 'sparc-1055')
        subprocess.run([sys.executable, os.path.abspath(__file__), '--plan', '1055', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1055 + '.manifest.json'))
        G['sparc1055'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1055:                                        # plan 1055 (D393): the earlier IONetwork.m and documents of 07_kernel, see pre1055_tree.py
        import pre1055_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1055_tree.make(os.path.join(workdir, 'pre1055-tree')))
        st = os.path.join(workdir, 'sparc-1052')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1052', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1052 + '.manifest.json'))
        G['sparc1052'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1052:                                        # plan 1052 (D390): 07 unchanged since plan 1049; the plan 1049 stage made in this tree
        workdir = os.path.abspath(workdir)
        st = os.path.join(workdir, 'sparc-1049')
        subprocess.run([sys.executable, os.path.abspath(__file__), '--plan', '1049', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1049 + '.manifest.json'))
        G['sparc1049'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1049:                                        # plan 1049 (D387): pre1044_tree.py needs the documents of plan 1044, see pre1049_tree.py
        import pre1049_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1049_tree.make(os.path.join(workdir, 'pre1049-tree')))
        st = os.path.join(workdir, 'sparc-1044')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1044', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1044 + '.manifest.json'))
        G['sparc1044'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1044:                                        # plan 1044 (D382): pre1041_tree.py needs the documents of plan 1041, see pre1044_tree.py
        import pre1044_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1044_tree.make(os.path.join(workdir, 'pre1044-tree')))
        st = os.path.join(workdir, 'sparc-1041')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1041', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1041 + '.manifest.json'))
        G['sparc1041'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1041:                                        # plan 1041 (D379): pre1037_tree.py needs the documents of plan 1037, see pre1041_tree.py
        import pre1041_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1041_tree.make(os.path.join(workdir, 'pre1041-tree')))
        st = os.path.join(workdir, 'sparc-1037')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1037', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1037 + '.manifest.json'))
        G['sparc1037'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1037:                                        # plan 1037 (D375): pre1035_tree.py needs the documents of plan 1035, see pre1037_tree.py
        import pre1037_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1037_tree.make(os.path.join(workdir, 'pre1037-tree')))
        st = os.path.join(workdir, 'sparc-1035')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1035', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1035 + '.manifest.json'))
        G['sparc1035'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1035:                                        # plan 1035 (D373): pre1032_tree.py needs the documents of plan 1032, see pre1035_tree.py
        import pre1035_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1035_tree.make(os.path.join(workdir, 'pre1035-tree')))
        st = os.path.join(workdir, 'sparc-1032')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1032', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1032 + '.manifest.json'))
        G['sparc1032'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1032:                                        # plan 1032 (D370): the plan 1030 stage needs the earlier pmap_srmmu.c, see pre1032_tree.py
        import pre1032_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1032_tree.make(os.path.join(workdir, 'pre1032-tree')))
        st = os.path.join(workdir, 'sparc-1030')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1030', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1030 + '.manifest.json'))
        G['sparc1030'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1030:                                        # plan 1030 (D368): the earlier pmap.h for every earlier stage, see pre1030_tree.py
        import pre1030_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1030_tree.make(os.path.join(workdir, 'pre1030-tree')))
    if PLAN >= 1023:                                        # plan 1023 (D361): the plan 1020 stage needs the present texts, so before the restored tree
        st = os.path.join(os.path.abspath(workdir), 'sparc-1020')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1020', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1020 + '.manifest.json'))
        G['sparc1020'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1026:                                        # plan 1026 (D364): the plan 1023 stage likewise
        st = os.path.join(os.path.abspath(workdir), 'sparc-1023')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1023', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1023 + '.manifest.json'))
        G['sparc1023'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1028:                                        # plan 1028 (D366): the plan 1026 stage likewise
        st = os.path.join(os.path.abspath(workdir), 'sparc-1026')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1026', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1026 + '.manifest.json'))
        G['sparc1026'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1030:                                        # plan 1030 (D368): the plan 1028 stage likewise, in the restored tree
        st = os.path.join(os.path.abspath(workdir), 'sparc-1028')
        subprocess.run([sys.executable, '10_tools/reconstruction/stage_sparc.py', '--plan', '1028', 'stage', st], check=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL)
        a, b = json.load(open(st + '.manifest.json')), json.load(open(STAGE_1028 + '.manifest.json'))
        G['sparc1028'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
    if PLAN >= 1020:                                        # plan 1020 (D358): the earlier texts of 07_kernel, see pre1020_tree.py
        import pre1020_tree
        workdir = os.path.abspath(workdir)
        os.chdir(pre1020_tree.make(os.path.join(workdir, 'pre1020-tree')))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    here = '10_tools/reconstruction/'
    subprocess.run([sys.executable, here + 'stage_m68k.py', '--plan', '786', 'x86gate', os.path.join(workdir, 'x86gate')], check=True, env=env,
                   stdout=subprocess.DEVNULL)
    xg = json.load(open(os.path.join(workdir, 'x86gate', 'x86gate.json')))
    G['x86'] = dict(stages=[dict(stage=r['stage'], same=r['same'], v183_paths=r['v183_paths']) for r in xg['stages']],
                    ok=len(xg['stages']) == 7 and all(r['same'] and not r['v183_paths'] for r in xg['stages']))
    ms = os.path.join(workdir, 'm68k-stage')
    subprocess.run([sys.executable, here + 'stage_m68k.py', '--plan', '786', 'stage', ms], check=True, env=env, stdout=subprocess.DEVNULL)
    a, b = json.load(open(ms + '.manifest.json')), json.load(open('08_build/runs/tools/m4p786-base-stage.manifest.json'))
    G['m68k'] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)),
                     sparc_paths=sum(1 for e in a['files'] if 'v183.34/sparc' in e[1]), ok=(a == b))
    rid = 'm3p%d-g1x' % PLAN                                # plan 815: one G1 stage per plan
    env2 = dict(env, L2_FORMS='06_reconstruction/l2_build_forms-s6p398.tsv', L2_EXPECT='06_reconstruction/l2_expect-s6p398.json')
    subprocess.run([sys.executable, here + 'l2_rebuild.py', 'prepare', 'G1', rid], check=True, env=env2, stdout=subprocess.DEVNULL)
    a = json.load(open('08_build/runs/tools/%s-stage.manifest.json' % rid))
    b = json.load(open('08_build/runs/tools/m3p809-g1x-stage.manifest.json'))
    ca = open('08_build/runs/tools/%s.cmd' % rid).read().replace(rid, 'RID')
    cb = open('08_build/runs/tools/m3p809-g1x.cmd').read().replace('m3p809-g1x', 'RID')
    G['g1'] = dict(stage='08_build/runs/tools/%s-stage' % rid, files=len(a['files']), manifest_equal=(a == b), cmd_equal=(ca == cb), ok=(a == b and ca == cb))
    if PLAN >= 822:                                         # plan 822 (D186)
        for n, ref in ((811, '08_build/runs/tools/m3p811-stage'), (815, STAGE_815)) + (((822, STAGE_822),) if PLAN >= 824 else ()) \
                + (((824, STAGE_824),) if PLAN >= 828 else ()) + (((828, STAGE_828),) if PLAN >= 830 else ()) \
                + (((830, STAGE_830),) if PLAN >= 832 else ()) + (((832, STAGE_832),) if PLAN >= 834 else ()) \
                + (((834, STAGE_834),) if PLAN >= 837 else ()) + (((837, STAGE_837),) if PLAN >= 839 else ()) \
                + (((839, STAGE_839),) if PLAN >= 841 else ()) \
                + (((841, STAGE_841),) if PLAN >= 846 else ()) \
                + (((846, STAGE_846),) if PLAN >= 848 else ()) \
                + (((848, STAGE_848),) if PLAN >= 850 else ()) \
                + (((850, STAGE_850),) if PLAN >= 853 else ()) \
                + (((853, STAGE_853),) if PLAN >= 855 else ()) \
                + (((855, STAGE_855),) if PLAN >= 857 else ()) \
                + (((857, STAGE_857),) if PLAN >= 859 else ()) \
                + (((859, STAGE_859),) if PLAN >= 861 else ()) \
                + (((861, STAGE_861),) if PLAN >= 863 else ()) \
                + (((863, STAGE_863),) if PLAN >= 865 else ()) \
                + (((865, STAGE_865),) if PLAN >= 867 else ()) \
                + (((867, STAGE_867),) if PLAN >= 870 else ()) \
                + (((870, STAGE_870),) if PLAN >= 872 else ()) \
                + (((872, STAGE_872),) if PLAN >= 874 else ()) \
                + (((874, STAGE_874),) if PLAN >= 876 else ()) \
                + (((876, STAGE_876),) if PLAN >= 880 else ()) \
                + (((880, STAGE_880),) if PLAN >= 882 else ()) \
                + (((882, STAGE_882),) if PLAN >= 884 else ()) \
                + (((884, STAGE_884),) if PLAN >= 886 else ()) \
                + (((886, STAGE_886),) if PLAN >= 888 else ()) \
                + (((888, STAGE_888),) if PLAN >= 893 else ()) \
                + (((893, STAGE_893),) if PLAN >= 896 else ()) \
                + (((896, STAGE_896),) if PLAN >= 899 else ()) \
                + (((899, STAGE_899),) if PLAN >= 901 else ()) \
                + (((901, STAGE_901),) if PLAN >= 904 else ()) \
                + (((904, STAGE_904),) if PLAN >= 906 else ()) \
                + (((906, STAGE_906),) if PLAN >= 908 else ()) \
                + (((908, STAGE_908),) if PLAN >= 910 else ()) \
                + (((910, STAGE_910),) if PLAN >= 912 else ()) \
                + (((912, STAGE_912),) if PLAN >= 915 else ()) \
                + (((915, STAGE_915),) if PLAN >= 921 else ()) \
                + (((921, STAGE_921),) if PLAN >= 923 else ()) \
                + (((923, STAGE_923),) if PLAN >= 925 else ()) \
                + (((925, STAGE_925),) if PLAN >= 928 else ()) \
                + (((928, STAGE_928),) if PLAN >= 930 else ()) \
                + (((930, STAGE_930),) if PLAN >= 935 else ()) \
                + (((935, STAGE_935),) if PLAN >= 939 else ()) \
                + (((939, STAGE_939),) if PLAN >= 941 else ()) \
                + (((941, STAGE_941),) if PLAN >= 943 else ()) \
                + (((943, STAGE_943),) if PLAN >= 946 else ()) \
                + (((946, STAGE_946),) if PLAN >= 948 else ()) \
                + (((948, STAGE_948),) if PLAN >= 950 else ()) \
                + (((950, STAGE_950),) if PLAN >= 953 else ()) \
                + (((953, STAGE_953),) if PLAN >= 957 else ()) \
                + (((957, STAGE_957),) if PLAN >= 959 else ()) \
                + (((959, STAGE_959),) if PLAN >= 961 else ()) \
                + (((961, STAGE_961),) if PLAN >= 964 else ()) \
                + (((964, STAGE_964),) if PLAN >= 966 else ()) \
                + (((966, STAGE_966),) if PLAN >= 968 else ()) \
                + (((968, STAGE_968),) if PLAN >= 972 else ()) \
                + (((972, STAGE_972),) if PLAN >= 974 else ()) \
                + (((974, STAGE_974),) if PLAN >= 977 else ()) \
                + (((977, STAGE_977),) if PLAN >= 979 else ()) \
                + (((979, STAGE_979),) if PLAN >= 981 else ()) \
                + (((981, STAGE_981),) if PLAN >= 987 else ()) \
                + (((987, STAGE_987),) if PLAN >= 989 else ()) \
                + (((989, STAGE_989),) if PLAN >= 992 else ()) \
                + (((992, STAGE_992),) if PLAN >= 994 else ()) \
                + (((994, STAGE_994),) if PLAN >= 996 else ()) \
                + (((996, STAGE_996),) if PLAN >= 1000 else ()) \
                + (((1000, STAGE_1000),) if PLAN >= 1003 else ()) \
                + (((1003, STAGE_1003),) if PLAN >= 1005 else ()) \
                + (((1005, STAGE_1005),) if PLAN >= 1009 else ()) \
                + (((1009, STAGE_1009),) if PLAN >= 1018 else ()) \
                + (((1018, STAGE_1018),) if PLAN >= 1020 else ()):   # plans 828-1020: earlier SPARC stages too
            st = os.path.join(workdir, 'sparc-%d' % n)
            subprocess.run([sys.executable, here + 'stage_sparc.py', '--plan', str(n), 'stage', st], check=True, env=env, stdout=subprocess.DEVNULL)
            a, b = json.load(open(st + '.manifest.json')), json.load(open(ref + '.manifest.json'))
            G['sparc%d' % n] = dict(files=len(a['files']), keys_differ=sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), ok=(a == b))
        ms2 = os.path.join(workdir, 'm68k-stage-822')
        subprocess.run([sys.executable, here + 'stage_m68k.py', '--plan', '822', 'stage', ms2], check=True, env=env, stdout=subprocess.DEVNULL)
        a = {e[0]: e for e in json.load(open(ms2 + '.manifest.json'))['files']}
        b = {e[0]: e for e in json.load(open('08_build/runs/tools/m4p786-base-stage.manifest.json'))['files']}
        diff = sorted(k for k in a if k in b and a[k][2] != b[k][2])
        views = {k: C18.view(open(os.path.join(ms2, k), encoding='latin1').read()) ==
                 open(os.path.join(PROBE_821 % ('m68k', VID_821[C18.COMMON[k][0]]), k), encoding='latin1').read() for k in diff if k in C18.COMMON}
        G['m68k822'] = dict(paths_equal=(set(a) == set(b)), differ=diff, origins={k: a[k][1] for k in diff}, views=views,
                            ok=(set(a) == set(b) and diff == sorted(C18.files_of(822)) and all(views.values()) and len(views) == 7))
        if PLAN >= 824:                                     # plan 824 (D187)
            G['m68k822_manifest'] = dict(ok=json.load(open(ms2 + '.manifest.json')) == json.load(open('08_build/runs/tools/m4p822-stage.manifest.json')))
            ms3 = os.path.join(workdir, 'm68k-stage-824')
            subprocess.run([sys.executable, here + 'stage_m68k.py', '--plan', '824', 'stage', ms3], check=True, env=env, stdout=subprocess.DEVNULL)
            a = {e[0]: e for e in json.load(open(ms3 + '.manifest.json'))['files']}
            b = {e[0]: e for e in json.load(open('08_build/runs/tools/m4p822-stage.manifest.json'))['files']}
            diff = sorted(k for k in a if k in b and a[k][2] != b[k][2])
            views = {k: C18.view(open(os.path.join(ms3, k), encoding='latin1').read()) ==
                     open(os.path.join(PROBE_821 % ('m68k', VID_821[C18.COMMON[k][0]]), k), encoding='latin1').read() for k in diff if k in C18.COMMON}
            G['m68k824'] = dict(paths_equal=(set(a) == set(b)), differ=diff, origins={k: a[k][1] for k in diff}, views=views,
                                ok=(set(a) == set(b) and diff == sorted(C18.files_of(824)) and all(views.values()) and len(views) == 1))
            if PLAN >= 828:                                 # plan 828 (D190): the plan 824 m68k stage exactly
                G['m68k824_manifest'] = dict(ok=json.load(open(ms3 + '.manifest.json')) == json.load(open('08_build/runs/tools/m4p824-stage.manifest.json')))
            if PLAN >= 830:                                 # plan 830 (D191): the m68k stage with the if_venip.c lines
                ms4 = os.path.join(workdir, 'm68k-stage-830')
                subprocess.run([sys.executable, here + 'stage_m68k.py', '--plan', '830', 'stage', ms4], check=True, env=env, stdout=subprocess.DEVNULL)
                a = {e[0]: e for e in json.load(open(ms4 + '.manifest.json'))['files']}
                b = {e[0]: e for e in json.load(open('08_build/runs/tools/m4p824-stage.manifest.json'))['files']}
                diff = sorted(k for k in a if k in b and a[k][2] != b[k][2])
                t = open(os.path.join(ms4, IV), encoding='latin1').read()
                chk = dict(view=C18.view(t) == open(os.path.join(PROBE_829 % 'm68k', IV), encoding='latin1').read(),
                           strip824=C18.strip(t, 824) == open(os.path.join('08_build/runs/tools/m4p824-stage', IV), encoding='latin1').read(),
                           origin=a[IV][1] == os.path.join('07_kernel/v183.34/m68k', IV))
                G['m68k830'] = dict(paths_equal=(set(a) == set(b)), differ=diff, checks=chk,
                                    ok=(set(a) == set(b) and diff == [IV] and all(chk.values())))
                if PLAN >= 832:                             # plan 832 (D193): the plan 830 m68k stage exactly, the plan 832 m68k stage
                    G['m68k830_manifest'] = dict(ok=json.load(open(ms4 + '.manifest.json')) == json.load(open('08_build/runs/tools/m4p830-stage.manifest.json')))
                    ms5 = os.path.join(workdir, 'm68k-stage-832')
                    subprocess.run([sys.executable, here + 'stage_m68k.py', '--plan', '832', 'stage', ms5], check=True, env=env, stdout=subprocess.DEVNULL)
                    a = {e[0]: e for e in json.load(open(ms5 + '.manifest.json'))['files']}
                    b = {e[0]: e for e in json.load(open('08_build/runs/tools/m4p830-stage.manifest.json'))['files']}
                    diff = sorted(k for k in a if k in b and a[k][2] != b[k][2])
                    chk = {}
                    for rel in VM4:
                        t = open(os.path.join(ms5, rel), encoding='latin1').read()
                        chk[rel + ': view'] = C18.view(t) == open(os.path.join(VMI % 'm68k', rel), encoding='latin1').read()
                        own = '07_kernel/v183.34/m68k/' if rel in C18.M68K else '07_kernel/v183.34/common/'
                        chk[rel + ': origin'] = a[rel][1] == own + rel
                        if rel in C18.M68K:
                            chk[rel + ': strip830'] = C18.strip(t, 830) == open(os.path.join('08_build/runs/tools/m4p830-stage', rel), encoding='latin1').read()
                    G['m68k832'] = dict(paths_equal=(set(a) == set(b)), differ=diff, checks=chk,
                                        ok=(set(a) == set(b) and diff == VM4 and all(chk.values())))
                    if PLAN >= 834:                         # plan 834 (D194): the plan 832 m68k stage exactly
                        G['m68k832_manifest'] = dict(ok=json.load(open(ms5 + '.manifest.json')) == json.load(open('08_build/runs/tools/m4p832-stage.manifest.json')))
                    if PLAN >= 837:                         # plan 837 (D195, D196): the m68k stage with the common tcp_output.c
                        ms6 = os.path.join(workdir, 'm68k-stage-837')
                        subprocess.run([sys.executable, here + 'stage_m68k.py', '--plan', '837', 'stage', ms6], check=True, env=env, stdout=subprocess.DEVNULL)
                        a = {e[0]: e for e in json.load(open(ms6 + '.manifest.json'))['files']}
                        b = {e[0]: e for e in json.load(open('08_build/runs/tools/m4p832-stage.manifest.json'))['files']}
                        diff = sorted(k for k in a if k in b and a[k][2] != b[k][2])
                        t = open(os.path.join(ms6, TO), encoding='latin1').read()
                        chk = dict(view=C18.view(t) == with_net2_notice(open(os.path.join(TO_PROBE % 'm68k', TO), encoding='latin1').read()),
                                   strip832=C18.strip(t, 832) == open(os.path.join('08_build/runs/tools/m4p832-stage', TO), encoding='latin1').read(),
                                   origin=a[TO][1] == os.path.join('07_kernel/v183.34/common', TO))
                        G['m68k837'] = dict(paths_equal=(set(a) == set(b)), differ=diff, checks=chk,
                                            ok=(set(a) == set(b) and diff == [TO] and all(chk.values())))
                        if PLAN >= 839:                     # plan 839 (D197): the plan 837 m68k stage exactly
                            G['m68k837_manifest'] = dict(ok=json.load(open(ms6 + '.manifest.json')) == json.load(open('08_build/runs/tools/m4p837-stage.manifest.json')))
                        if PLAN >= 848:                     # plan 848 (D201): the m68k stage with the common spec_vnodeops.c
                            ms7 = os.path.join(workdir, 'm68k-stage-848')
                            subprocess.run([sys.executable, here + 'stage_m68k.py', '--plan', '848', 'stage', ms7], check=True, env=env, stdout=subprocess.DEVNULL)
                            a = {e[0]: e for e in json.load(open(ms7 + '.manifest.json'))['files']}
                            b = {e[0]: e for e in json.load(open('08_build/runs/tools/m4p837-stage.manifest.json'))['files']}
                            diff = sorted(k for k in a if k in b and a[k][2] != b[k][2])
                            t = open(os.path.join(ms7, SV), encoding='latin1').read()
                            chk = dict(view=C18.view(t) == specvn_view_expected('m68k'),
                                       strip837=C18.strip(t, 837) == open(os.path.join('08_build/runs/tools/m4p837-stage', SV), encoding='latin1').read(),
                                       origin=a[SV][1] == os.path.join('07_kernel/v183.34/common', SV))
                            G['m68k848'] = dict(paths_equal=(set(a) == set(b)), differ=diff, checks=chk,
                                                ok=(set(a) == set(b) and diff == [SV] and all(chk.values())))
    json.dump(dict(plan=PLAN, gates=G, stage_m68k_sha256=sha(here + 'stage_m68k.py'), stage_headers_sha256=sha(here + 'stage_headers.py'),
                   l2_rebuild_sha256=sha(here + 'l2_rebuild.py')), open(os.path.join(workdir, 'gates.json'), 'w'), indent=1)
    print(json.dumps({k: v['ok'] for k, v in G.items()}))
    assert all(v['ok'] for v in G.values())


def sig(p):
    s = PD.obj_sig(p)
    s.pop('stabs')
    return s


def cmd_compare(rid, stage, dj, gj, workdir, outj):
    rdir = check_run_inputs(rid, stage)
    out_dir = os.path.join(rdir, 'out')
    assert os.path.isdir(out_dir), 'run not published'
    want = open(os.path.join('08_build/runs', rid, 'run.cmd')).read().splitlines()
    ref_lines = [l for l in open(os.path.join('08_build/runs', REF_RUN, 'run.cmd')).read().splitlines() if l.startswith(('RUN ', 'EXPECT '))]
    assert [l for l in want if l.startswith(('RUN ', 'EXPECT '))] == [rename_line(l) for l in ref_lines], 'run.cmd is not the renamed plan 810 command list'
    sm = json.load(open(stage + '.manifest.json'))
    stage_files = {e[0]: e for e in sm['files']}
    base = {e[0]: e[2] for e in json.load(open(BASE + '.manifest.json'))['files']}
    delta = sorted(k for k, e in stage_files.items() if base.get(k) != e[2])
    ref = {r['output'][len(OLD):]: r for r in json.load(open(REF_REC))['rows']}
    ref_sites = collections.defaultdict(dict)
    for s in json.load(open(REF_REC))['summary']['evidence_sites']:
        ref_sites[s['object'][len(OLD):]][s['function']] = s['object_value']
    img = P.Img()
    org = M.Orig(img)
    spc = M.original_names()
    os.makedirs(workdir, exist_ok=True)
    lines = [l for l in want if l.startswith('RUN ')]
    rows = []
    for i, l in enumerate(lines):
        w = l.split()
        if '-M' in w:
            continue
        out = w[-1][len('stage/'):]
        key = out[len(NEW):]
        r0 = ref[key]
        p, q = os.path.join(out_dir, out), os.path.join('08_build/runs', REF_RUN, 'out', OLD + key)
        rel = M.deps_of(out_dir, lines, i, w[w.index('-c') + 1])
        assert all(r in stage_files for r in rel), [r for r in rel if r not in stage_files][:3]
        d = L.compare(img.img, p, L.placements_from_image(img.img, p), None, set(L.placements_from_image(img.img, p)))
        funcs = dict(collections.Counter(f['verdict'] for f in d['functions'] if f['section'] == P.TEXT))
        _, ext_def, und = M.obj_symbols(p)
        sites = {}
        data = open(p, 'rb').read()
        ob = macho_obj.parse(data)
        ts = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')]
        if ts:
            for nms, lo, hi in M.obj_functions(ob, ts[0]):
                nm = [x for x in nms if img.img.symbol(x) is not None]
                if nm and nm[0] in M.SITES:
                    words, oc = M.obj_calls(ob, ts[0], lo, hi, data)
                    sites[nm[0]] = M.site_values(words, oc)[M.SITES[nm[0]]]
        row = dict(output=out, sha256=sha(p), ref_sha256=sha(q), byte_identical=sha(p) == sha(q),
                   canon_equal=D.canon(p) == D.canon(q), sig_equal=sig(p) == sig(q),
                   verdict=d['object_verdict'], ref_verdict=r0['verdict'], functions=funcs, ref_functions=r0['functions'],
                   undefined_not_in_original=[x for x in und if x not in spc], defined_not_in_original=[x for x in ext_def if x not in spc],
                   sites=sites, ref_sites=ref_sites.get(key, {}),
                   overlay_deps=sorted(r for r in rel if stage_files[r][1].startswith('07_kernel/v183.34/sparc/')),
                   test_header_deps=sorted(r for r in r0['plan810_files']))
        row['same_as_810'] = (row['canon_equal'] and row['sig_equal'] and row['verdict'] == r0['verdict'] and funcs == r0['functions']
                              and row['undefined_not_in_original'] == r0['undefined_not_in_original']
                              and row['defined_not_in_original'] == r0['defined_not_in_original'] and sites == row['ref_sites']
                              and row['overlay_deps'] == row['test_header_deps'])
        rows.append(row)
    Dg = json.load(open(dj))
    G = json.load(open(gj))
    # the plan 809 objects against the actual delta of this stage
    pub = os.path.join('08_build/runs', M.PUB809)
    l73 = [l for l in open(os.path.join(pub, 'run.cmd')).read().splitlines() if l.startswith('RUN ')]
    hits, k73 = [], 0
    for i, l in enumerate(l73):
        w = l.split()
        if '-M' in w:
            continue
        k73 += 1
        hits += [(w[-1], r) for r in M.deps_of(os.path.join(pub, 'out'), l73, i, w[w.index('-c') + 1]) if r in set(delta)]
    S = dict(objects=len(rows), same_as_810=sum(r['same_as_810'] for r in rows), canon_equal=sum(r['canon_equal'] for r in rows),
             sig_equal=sum(r['sig_equal'] for r in rows), byte_identical=sum(r['byte_identical'] for r in rows),
             object_match=sum(r['verdict'] == 'OBJECT_MATCH' for r in rows),
             sites=sum(len(r['sites']) for r in rows), sites_equal=sum(1 for r in rows for k in r['sites'] if r['sites'][k] == r['ref_sites'].get(k)),
             diag=Dg['summary'], gates={k: v['ok'] for k, v in G['gates'].items()},
             plan809_objects=dict(objects=k73, delta_files=len(delta), hits=hits), stage_delta=delta)
    here = os.path.dirname(os.path.abspath(__file__))
    tools = {os.path.relpath(os.path.join(here, x)): sha(os.path.join(here, x))
             for x in ('stage_sparc.py', 'm3_sparc_machdep.py', 'm3_sparc_wide.py', 'm0_sparc_opt.py', 'l1_sparc.py', 'sparc_reloc.py',
                       'macho_obj.py', 'm3_m68k_diag.py', 'l2_prefix_diff.py')}
    json.dump(dict(plan=811, run=rid, diag_run=Dg['run'], stage=stage, stage_manifest_sha256=sha(stage + '.manifest.json'),
                   overlay={e[0]: [e[1], e[2]] for e in sm['files'] if e[1].startswith('07_kernel/v183.34/')},
                   gates=G, summary=S, rows=rows, tools=tools, image=dict(path=P.IMG, sha256=P.IMG_SHA)), open(outj, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k != 'stage_delta'}, indent=1))
    assert S['same_as_810'] == len(rows) == 148 and not hits and all(S['gates'].values())
    assert Dg['summary']['failed'] == 6 and Dg['summary']['same_error_lines'] == 6


def main():
    global PLAN
    a = sys.argv[1:]
    if a[:1] == ['--plan']:
        PLAN = int(a[1])
        a = a[2:]
        assert PLAN in (811, 815, 822, 824, 828, 830, 832, 834, 837, 839, 841, 846, 848, 850, 853, 855, 857, 859, 861, 863, 865, 867, 870, 872, 874, 876, 880, 882, 884, 886, 888, 893, 896, 899, 901, 904, 906, 908, 910, 912, 915, 921, 923, 925, 928, 930, 935, 939, 941, 943, 946, 948, 950, 953, 957, 959, 961, 964, 966, 968, 972, 974, 977, 979, 981, 987, 989, 992, 994, 996, 1000, 1003, 1005, 1009, 1018, 1020, 1023, 1026, 1028, 1030, 1032, 1035, 1037, 1041, 1044, 1049, 1052, 1055, 1057, 1062, 1069, 1071, 1073, 1077, 1086, 1090, 1093, 1097, 1106, 1109, 1111, 1113, 1118, 1120, 1123, 1126, 1127, 1128, 1131, 1132), PLAN
        assert a and a[0] in ('stage', 'gates'), 'only stage and gates take --plan'
    if a and a[0] == 'stage':
        cmd_stage(a[1])
    elif a and a[0] == 'cmd':
        cmd_cmd(a[1], a[2])
    elif a and a[0] == 'diag':
        cmd_diag(a[1], a[2], a[3])
    elif a and a[0] == 'gates':
        cmd_gates(a[1])
    elif a and a[0] == 'compare':
        cmd_compare(*a[1:7])
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
