! midasm.s -- the assembly block of the SPARC middle range [0xf0094940, 0xf00976e4): context save and load, bcopy and bzero,
! hardware block copy, FPU handling, spl, setjmp and longjmp, MMU and physical access, window overflow and underflow: a
! reconstruction generated from the original SPARC mach_kernel bytes by 10_tools/reconstruction/m4_sparc_midasm.py (plan 945,
! D024, D237, D258); project text, not recovered original source.  Canonical instruction forms; L<address> labels name the
! original addresses; five text strings and four zero words are data.
	.text
	.align 2
	.globl _save_context
	.globl _save_fpu_context
	.globl _load_context
	.globl _call_continuation
	.globl _bcopy
	.globl _ovbcopy
	.globl _blkclr
	.globl _bzero
	.globl _hwbcopy
	.globl _hwbzero
	.globl _syncfpu
	.globl _fpu_probe
	.globl _fp_exception
	.globl _fp_enable
	.globl _fp_dumpregs
	.globl __fp_read_pfreg
	.globl __fp_write_pfreg
	.globl __fp_write_pfsr
	.globl _fp_disabled
	.globl _mmu_getcr
	.globl _mmu_getctp
	.globl _mmu_getctx
	.globl _mmu_probe
	.globl _mmu_setcr
	.globl _mmu_setctp
	.globl _mmu_setctx
	.globl _mmu_flushall
	.globl _mmu_flushctx
	.globl _mmu_flushrgn
	.globl _mmu_flushseg
	.globl _mmu_flushpage
	.globl _mmu_flushpagectx
	.globl _mmu_getsyncflt
	.globl _mmu_getasyncflt
	.globl _mmu_chk_wdreset
	.globl _mmu_log_module_err
	.globl _mmu_print_sfsr
	.globl _mmu_sys_ovf
	.globl _mmu_sys_unf
	.globl _mmu_wo
	.globl _mmu_wu
	.globl _mmu_writepte
	.globl _mmu_writeptp
	.globl _module_wkaround
	.globl _vac_noop
	.globl _vac_inoop
	.globl _vac_init
	.globl _cache_sync
	.globl _vac_flushall
	.globl _vac_usrflush
	.globl _vac_ctxflush
	.globl _vac_rgnflush
	.globl _vac_segflush
	.globl _vac_pageflush
	.globl _vac_pagectxflush
	.globl _vac_flush
	.globl _cache_on
	.globl _vac_parity_chk_dis
	.globl _pac_pageflush
	.globl _srmmu_mmu_getcr
	.globl _srmmu_mmu_getctp
	.globl _srmmu_mmu_getctx
	.globl _srmmu_mmu_probe
	.globl _srmmu_mmu_setcr
	.globl _srmmu_mmu_setctp
	.globl _srmmu_mmu_setctx
	.globl _srmmu_mmu_flushall
	.globl _srmmu_mmu_flushctx
	.globl _srmmu_mmu_flushrgn
	.globl _srmmu_mmu_flushseg
	.globl _srmmu_mmu_flushpage
	.globl _srmmu_mmu_flushpagectx
	.globl _srmmu_mmu_getsyncflt
	.globl _srmmu_mmu_getasyncflt
	.globl _srmmu_mmu_chk_wdreset
	.globl _srmmu_mmu_sys_ovf
	.globl _srmmu_mmu_sys_unf
	.globl _srmmu_mmu_wo
	.globl _srmmu_mmu_wu
	.globl _swift_vac_init_asm
	.globl _swift_cache_on
	.globl _swift_vac_flushall
	.globl _swift_vac_flush
	.globl _swift_vac_usrflush
	.globl _swift_vac_ctxflush
	.globl _swift_vac_rgnflush
	.globl _swift_vac_segflush
	.globl _swift_vac_pageflush
	.globl _swift_vac_pagectxflush
	.globl _swift_mmu_getsyncflt
	.globl _swift_mmu_chk_wdreset
	.globl _swift_mmu_getasyncflt
	.globl _swift_pte_rmw
	.globl _swift_getversion
	.globl _vik_mmu_getasyncflt
	.globl _vik_mmu_chk_wdreset
	.globl _probe_pte_0
	.globl _probe_1
	.globl _probe_2
	.globl _probe_3
	.globl _bpt_reg
	.globl _vik_pte_rmw
	.globl _vik_vac_init_asm
	.globl _vik_mxcc_init_asm
	.globl _vik_cache_on
	.globl _mxcc_vac_parity_chk_dis
	.globl _vik_mmu_flushctx
	.globl _vik_mmu_flushrgn
	.globl _vik_mmu_flushseg
	.globl _vik_mmu_flushpage
	.globl _vik_mmu_flushpagectx
	.globl _vik_1137125_wa
	.globl _vik_pac_pageflush
	.globl _vik_mxcc_pageflush
	.globl _ocsum
	.globl window_overflow
	.globl wo_chk_flt
	.globl _spl8
	.globl _spl7
	.globl _splaudio
	.globl _splzs
	.globl _spl6
	.globl _splhigh
	.globl _splsched
	.globl _splusclock
	.globl _spl5
	.globl _splbio
	.globl _splclock
	.globl _spldevice
	.globl _splimp
	.globl _spltty
	.globl _spl4
	.globl _spl3
	.globl _spl2
	.globl _spl1
	.globl _splnet
	.globl _splsoftclock
	.globl _spl0
	.globl _splvm
	.globl _splr
	.globl _spln
	.globl _splx
	.globl _curipl
	.globl _setjmp
	.globl _longjmp
	.globl _usec_delay
	.globl _movtuc
	.globl _caller
	.globl _callee
	.globl _gettbr
	.globl _getvbr
	.globl _getpsr
	.globl _getsp
	.globl __insque
	.globl __remque
	.globl _servicing_interrupt
	.globl _siron
	.globl _ldstub
	.globl _swapl
	.globl _tas
	.globl _tac
	.globl _stackpointer
	.globl _framepointer
	.globl _simple_lock_try
	.globl _getidprom
	.globl _set_intmask
	.globl _set_intreg
	.globl _take_interrupt_target
	.globl _getprocessorid
	.globl _bad_cpuid
	.globl _chk_cpuid
	.globl _ldphys
	.globl _stphys
	.globl _swphys
	.globl _iommu_set_ctl
	.globl _iommu_set_base
	.globl _iommu_flush_all
	.globl _iommu_addr_flush
	.globl _get_sfsr
	.globl _get_sysctl
	.globl _set_sysctl
	.globl _set_diagled
	.globl _get_diagmesg
	.globl _set_diagmesg
	.globl _enable_dvma
	.globl _disable_dvma
	.globl _l15_async_fault
	.globl _ebe_handler
	.globl _memerr_init
	.globl _memerr_disable
	.globl _flush_writebuffers
	.globl _flush_poke_writebuffers
	.globl _flush_writebuffers_to
	.globl _init_all_fsr
	.globl _p4m50_sys_setfunc
	.globl _p4m50_set_diagled
	.globl _p4m50_init_all_fsr
	.globl _p4m690_sys_setfunc
	.globl _sun4m_memerr_disable
	.globl _sun4m_get_sysctl
	.globl _sun4m_set_sysctl
	.globl _sun4m_set_diagled
	.globl _sun4m_get_diagmesg
	.globl _sun4m_set_diagmesg
	.globl _sun4m_enable_dvma
	.globl _sun4m_disable_dvma
	.globl _sun4m_flush_writebuffers
	.globl _sun4m_flush_poke_writebuffers
	.globl _sun4m_init_all_fsr
	.globl _p4m35_sys_setfunc
	.globl _p4m35_get_sysctl
	.globl _p4m35_set_sysctl
	.globl _p4m35_enable_dvma
	.globl _p4m35_disable_dvma
	.globl _p4m35_memerr_init_asm
	.globl _p4m35_memerr_disable_asm
	.globl _p4m35_init_all_fsr
	.globl _p4m35_stub
	.globl _get_efsr_vaddr
	.globl _get_efar0_vaddr
	.globl _get_efar1_vaddr
	.globl _SMbuf_syncmode
	.globl window_underflow
	.globl wu_chk_flt
_save_context:
	save %sp,-96,%sp	! f0094940 9de3bfa0
	rd %psr,%l0	! f0094944 a1480000
	call _flush_windows	! f0094948 7ffdc154
	nop	! f009494c 01000000
	ld [%i0+40],%l3	! f0094950 e6062028
	st %l0,[%l3+8]	! f0094954 e024e008
	st %i7,[%l3+0]	! f0094958 fe24e000
	st %fp,[%l3+4]	! f009495c fc24e004
	sethi %hi(0x1000),%l4	! f0094960 29000004
	andcc %l4,%l0,%g0	! f0094964 808d0010
	be Lf00949dc	! f0094968 0280001d
	nop	! f009496c 01000000
	ld [%l3+644],%l2	! f0094970 e404e284
	st %fsr,[%l2+128]	! f0094974 c12ca080
	std %f0,[%l2+0]	! f0094978 c13ca000
	std %f2,[%l2+8]	! f009497c c53ca008
	std %f4,[%l2+16]	! f0094980 c93ca010
	std %f6,[%l2+24]	! f0094984 cd3ca018
	std %f8,[%l2+32]	! f0094988 d13ca020
	std %f10,[%l2+40]	! f009498c d53ca028
	std %f12,[%l2+48]	! f0094990 d93ca030
	std %f14,[%l2+56]	! f0094994 dd3ca038
	std %f16,[%l2+64]	! f0094998 e13ca040
	std %f18,[%l2+72]	! f009499c e53ca048
	std %f20,[%l2+80]	! f00949a0 e93ca050
	std %f22,[%l2+88]	! f00949a4 ed3ca058
	std %f24,[%l2+96]	! f00949a8 f13ca060
	std %f26,[%l2+104]	! f00949ac f53ca068
	std %f28,[%l2+112]	! f00949b0 f93ca070
	std %f30,[%l2+120]	! f00949b4 fd3ca078
	rd %psr,%l0	! f00949b8 a1480000
	andn %l0,%l4,%l0	! f00949bc a02c0014
	wr %l0,%g0,%psr	! f00949c0 818c0000
	nop	! f00949c4 01000000
	nop	! f00949c8 01000000
	nop	! f00949cc 01000000
	ld [%l3+564],%l1	! f00949d0 e204e234
	andn %l1,%l4,%l1	! f00949d4 a22c4014
	st %l1,[%l3+564]	! f00949d8 e224e234
Lf00949dc:
	or %g0,%g0,%i0	! f00949dc b0100000
	jmpl %i7+8,%g0	! f00949e0 81c7e008
	restore %g0,%g0,%g0	! f00949e4 81e80000
_save_fpu_context:
	save %sp,-96,%sp	! f00949e8 9de3bfa0
	rd %psr,%l0	! f00949ec a1480000
	ld [%i0+40],%l3	! f00949f0 e6062028
	sethi %hi(0x1000),%l4	! f00949f4 29000004
	andcc %l4,%l0,%g0	! f00949f8 808d0010
	be Lf0094a70	! f00949fc 0280001d
	nop	! f0094a00 01000000
	ld [%l3+644],%l2	! f0094a04 e404e284
	st %fsr,[%l2+128]	! f0094a08 c12ca080
	std %f0,[%l2+0]	! f0094a0c c13ca000
	std %f2,[%l2+8]	! f0094a10 c53ca008
	std %f4,[%l2+16]	! f0094a14 c93ca010
	std %f6,[%l2+24]	! f0094a18 cd3ca018
	std %f8,[%l2+32]	! f0094a1c d13ca020
	std %f10,[%l2+40]	! f0094a20 d53ca028
	std %f12,[%l2+48]	! f0094a24 d93ca030
	std %f14,[%l2+56]	! f0094a28 dd3ca038
	std %f16,[%l2+64]	! f0094a2c e13ca040
	std %f18,[%l2+72]	! f0094a30 e53ca048
	std %f20,[%l2+80]	! f0094a34 e93ca050
	std %f22,[%l2+88]	! f0094a38 ed3ca058
	std %f24,[%l2+96]	! f0094a3c f13ca060
	std %f26,[%l2+104]	! f0094a40 f53ca068
	std %f28,[%l2+112]	! f0094a44 f93ca070
	std %f30,[%l2+120]	! f0094a48 fd3ca078
	rd %psr,%l0	! f0094a4c a1480000
	andn %l0,%l4,%l0	! f0094a50 a02c0014
	wr %l0,%g0,%psr	! f0094a54 818c0000
	nop	! f0094a58 01000000
	nop	! f0094a5c 01000000
	nop	! f0094a60 01000000
	ld [%l3+564],%l1	! f0094a64 e204e234
	andn %l1,%l4,%l1	! f0094a68 a22c4014
	st %l1,[%l3+564]	! f0094a6c e224e234
Lf0094a70:
	jmpl %i7+8,%g0	! f0094a70 81c7e008
	restore %g0,%g0,%g0	! f0094a74 81e80000
_load_context:
	save %sp,-96,%sp	! f0094a78 9de3bfa0
	rd %psr,%l0	! f0094a7c a1480000
	or %l0,3840,%l1	! f0094a80 a2142f00
	wr %l1,%g0,%psr	! f0094a84 818c4000
	nop	! f0094a88 01000000
	nop	! f0094a8c 01000000
	nop	! f0094a90 01000000
	call _reset_windows	! f0094a94 7ffdc10e
	nop	! f0094a98 01000000
	ld [%i0+40],%i0	! f0094a9c f0062028
	ld [%i0+0],%i7	! f0094aa0 fe062000
	ld [%i0+4],%fp	! f0094aa4 fc062004
	sub %fp,96,%sp	! f0094aa8 9c27a060
	rd %psr,%l0	! f0094aac a1480000
	andn %l0,3840,%l0	! f0094ab0 a02c2f00
	ld [%i0+8],%l1	! f0094ab4 e2062008
	sethi %hi(0x1000),%l4	! f0094ab8 29000004
	andn %l0,%l4,%l0	! f0094abc a02c0014
	and %l1,3840,%l1	! f0094ac0 a20c6f00
	or %l0,%l1,%l0	! f0094ac4 a0140011
	wr %l0,%g0,%psr	! f0094ac8 818c0000
	nop	! f0094acc 01000000
	nop	! f0094ad0 01000000
	nop	! f0094ad4 01000000
	or %g0,%i1,%i0	! f0094ad8 b0100019
	jmpl %i7+8,%g0	! f0094adc 81c7e008
	restore %g0,%g0,%g0	! f0094ae0 81e80000
_call_continuation:
	call _flush_user_windows	! f0094ae4 7ffdc106
	nop	! f0094ae8 01000000
	call _reset_windows	! f0094aec 7ffdc0f8
	nop	! f0094af0 01000000
	or %g0,%g0,%fp	! f0094af4 bc100000
	sethi %hi(_active_pcb),%l0	! f0094af8 213c0428
	or %l0,%lo(_active_pcb),%l0	! f0094afc a0142024
	ld [%l0+%g0],%l0	! f0094b00 e0040000
	jmpl %o0+%g0,%o7	! f0094b04 9fc20000
	ld [%l0+672],%sp	! f0094b08 dc0422a0
	.long 0x0	! f0094b0c zero word
_bcopy:
Lf0094b10:
	subcc %o2,9,%g0	! f0094b10 80a2a009
	ble Lf0094c9c	! f0094b14 04800062
	andcc %o0,3,%o5	! f0094b18 9a8a2003
	be Lf0094b68	! f0094b1c 02800013
	subcc %o5,2,%g0	! f0094b20 80a36002
	be Lf0094b4c	! f0094b24 0280000a
	subcc %o5,3,%g0	! f0094b28 80a36003
	ldub [%o0+%g0],%o3	! f0094b2c d60a0000
	add %o0,1,%o0	! f0094b30 90022001
	stb %o3,[%o1+%g0]	! f0094b34 d62a4000
	add %o1,1,%o1	! f0094b38 92026001
	bne Lf0094b4c	! f0094b3c 12800004
	sub %o2,1,%o2	! f0094b40 9422a001
	ba Lf0094b6c	! f0094b44 1080000a
	andcc %o1,3,%o5	! f0094b48 9a8a6003
Lf0094b4c:
	lduh [%o0+%g0],%o3	! f0094b4c d6120000
	add %o0,2,%o0	! f0094b50 90022002
	srl %o3,8,%o4	! f0094b54 9932e008
	stb %o4,[%o1+%g0]	! f0094b58 d82a4000
	stb %o3,[%o1+1]	! f0094b5c d62a6001
	add %o1,2,%o1	! f0094b60 92026002
	sub %o2,2,%o2	! f0094b64 9422a002
Lf0094b68:
	andcc %o1,3,%o5	! f0094b68 9a8a6003
Lf0094b6c:
	be Lf0094c5c	! f0094b6c 0280003c
	subcc %o5,2,%g0	! f0094b70 80a36002
	be Lf0094c10	! f0094b74 02800027
	subcc %o5,3,%g0	! f0094b78 80a36003
	ld [%o0+%g0],%o4	! f0094b7c d8020000
	add %o0,4,%o0	! f0094b80 90022004
	srl %o4,24,%o5	! f0094b84 9b332018
	stb %o5,[%o1+%g0]	! f0094b88 da2a4000
	bne Lf0094bcc	! f0094b8c 12800010
	add %o1,1,%o1	! f0094b90 92026001
	sub %o2,1,%o2	! f0094b94 9422a001
	andn %o2,3,%o3	! f0094b98 962aa003
	sub %o0,%o1,%o0	! f0094b9c 90220009
Lf0094ba0:
	sll %o4,8,%g1	! f0094ba0 832b2008
	ld [%o0+%o1],%o4	! f0094ba4 d8020009
	subcc %o3,4,%o3	! f0094ba8 96a2e004
	srl %o4,24,%o5	! f0094bac 9b332018
	or %o5,%g1,%g1	! f0094bb0 82134001
	st %g1,[%o1+%g0]	! f0094bb4 c2224000
	bne Lf0094ba0	! f0094bb8 12bffffa
	add %o1,4,%o1	! f0094bbc 92026004
	sub %o0,3,%o0	! f0094bc0 90222003
	ba Lf0094cac	! f0094bc4 1080003a
	and %o2,3,%o2	! f0094bc8 940aa003
Lf0094bcc:
	srl %o4,8,%o5	! f0094bcc 9b332008
	sth %o5,[%o1+%g0]	! f0094bd0 da324000
	add %o1,2,%o1	! f0094bd4 92026002
	sub %o2,3,%o2	! f0094bd8 9422a003
	andn %o2,3,%o3	! f0094bdc 962aa003
	sub %o0,%o1,%o0	! f0094be0 90220009
Lf0094be4:
	sll %o4,24,%g1	! f0094be4 832b2018
	ld [%o0+%o1],%o4	! f0094be8 d8020009
	subcc %o3,4,%o3	! f0094bec 96a2e004
	srl %o4,8,%o5	! f0094bf0 9b332008
	or %o5,%g1,%g1	! f0094bf4 82134001
	st %g1,[%o1+%g0]	! f0094bf8 c2224000
	bne Lf0094be4	! f0094bfc 12bffffa
	add %o1,4,%o1	! f0094c00 92026004
	sub %o0,1,%o0	! f0094c04 90222001
	ba Lf0094cac	! f0094c08 10800029
	and %o2,3,%o2	! f0094c0c 940aa003
Lf0094c10:
	ld [%o0+%g0],%o4	! f0094c10 d8020000
	add %o0,4,%o0	! f0094c14 90022004
	srl %o4,16,%o5	! f0094c18 9b332010
	sth %o5,[%o1+%g0]	! f0094c1c da324000
	add %o1,2,%o1	! f0094c20 92026002
	sub %o2,2,%o2	! f0094c24 9422a002
	andn %o2,3,%o3	! f0094c28 962aa003
	sub %o0,%o1,%o0	! f0094c2c 90220009
Lf0094c30:
	sll %o4,16,%g1	! f0094c30 832b2010
	ld [%o0+%o1],%o4	! f0094c34 d8020009
	subcc %o3,4,%o3	! f0094c38 96a2e004
	srl %o4,16,%o5	! f0094c3c 9b332010
	or %o5,%g1,%g1	! f0094c40 82134001
	st %g1,[%o1+%g0]	! f0094c44 c2224000
	bne Lf0094c30	! f0094c48 12bffffa
	add %o1,4,%o1	! f0094c4c 92026004
	sub %o0,2,%o0	! f0094c50 90222002
	ba Lf0094cac	! f0094c54 10800016
	and %o2,3,%o2	! f0094c58 940aa003
Lf0094c5c:
	subcc %o2,512,%g0	! f0094c5c 80a2a200
	bl Lf0094c78	! f0094c60 06800006
	andcc %o0,7,%g0	! f0094c64 808a2007
	bne Lf0094c78	! f0094c68 12800004
	andcc %o1,7,%g0	! f0094c6c 808a6007
	be,a Lf0094cc0	! f0094c70 22800014
	or %g0,256,%o3	! f0094c74 96102100
Lf0094c78:
	sub %o0,%o1,%o0	! f0094c78 90220009
	andn %o2,3,%o3	! f0094c7c 962aa003
Lf0094c80:
	ld [%o0+%o1],%o4	! f0094c80 d8020009
	subcc %o3,4,%o3	! f0094c84 96a2e004
	st %o4,[%o1+%g0]	! f0094c88 d8224000
	bg Lf0094c80	! f0094c8c 14bffffd
	add %o1,4,%o1	! f0094c90 92026004
	ba Lf0094cac	! f0094c94 10800006
	and %o2,3,%o2	! f0094c98 940aa003
Lf0094c9c:
	ba Lf0094cac	! f0094c9c 10800004
	sub %o0,%o1,%o0	! f0094ca0 90220009
Lf0094ca4:
	stb %o4,[%o1+%g0]	! f0094ca4 d82a4000
	add %o1,1,%o1	! f0094ca8 92026001
Lf0094cac:
	subcc %o2,1,%o2	! f0094cac 94a2a001
	bge,a Lf0094ca4	! f0094cb0 36bffffd
	ldub [%o0+%o1],%o4	! f0094cb4 d80a0009
	jmpl %o7+8,%g0	! f0094cb8 81c3e008
	or %g0,0,%o0	! f0094cbc 90102000
Lf0094cc0:
	save %sp,-96,%sp	! f0094cc0 9de3bfa0
Lf0094cc4:
	ldd [%i0+248],%l0	! f0094cc4 e01e20f8
	ldd [%i0+240],%l2	! f0094cc8 e41e20f0
	ldd [%i0+232],%l4	! f0094ccc e81e20e8
	ldd [%i0+224],%l6	! f0094cd0 ec1e20e0
	std %l0,[%i1+248]	! f0094cd4 e03e60f8
	std %l2,[%i1+240]	! f0094cd8 e43e60f0
	std %l4,[%i1+232]	! f0094cdc e83e60e8
	std %l6,[%i1+224]	! f0094ce0 ec3e60e0
	ldd [%i0+216],%l0	! f0094ce4 e01e20d8
	ldd [%i0+208],%l2	! f0094ce8 e41e20d0
	ldd [%i0+200],%l4	! f0094cec e81e20c8
	ldd [%i0+192],%l6	! f0094cf0 ec1e20c0
	std %l0,[%i1+216]	! f0094cf4 e03e60d8
	std %l2,[%i1+208]	! f0094cf8 e43e60d0
	std %l4,[%i1+200]	! f0094cfc e83e60c8
	std %l6,[%i1+192]	! f0094d00 ec3e60c0
	ldd [%i0+184],%l0	! f0094d04 e01e20b8
	ldd [%i0+176],%l2	! f0094d08 e41e20b0
	ldd [%i0+168],%l4	! f0094d0c e81e20a8
	ldd [%i0+160],%l6	! f0094d10 ec1e20a0
	std %l0,[%i1+184]	! f0094d14 e03e60b8
	std %l2,[%i1+176]	! f0094d18 e43e60b0
	std %l4,[%i1+168]	! f0094d1c e83e60a8
	std %l6,[%i1+160]	! f0094d20 ec3e60a0
	ldd [%i0+152],%l0	! f0094d24 e01e2098
	ldd [%i0+144],%l2	! f0094d28 e41e2090
	ldd [%i0+136],%l4	! f0094d2c e81e2088
	ldd [%i0+128],%l6	! f0094d30 ec1e2080
	std %l0,[%i1+152]	! f0094d34 e03e6098
	std %l2,[%i1+144]	! f0094d38 e43e6090
	std %l4,[%i1+136]	! f0094d3c e83e6088
	std %l6,[%i1+128]	! f0094d40 ec3e6080
	ldd [%i0+120],%l0	! f0094d44 e01e2078
	ldd [%i0+112],%l2	! f0094d48 e41e2070
	ldd [%i0+104],%l4	! f0094d4c e81e2068
	ldd [%i0+96],%l6	! f0094d50 ec1e2060
	std %l0,[%i1+120]	! f0094d54 e03e6078
	std %l2,[%i1+112]	! f0094d58 e43e6070
	std %l4,[%i1+104]	! f0094d5c e83e6068
	std %l6,[%i1+96]	! f0094d60 ec3e6060
	ldd [%i0+88],%l0	! f0094d64 e01e2058
	ldd [%i0+80],%l2	! f0094d68 e41e2050
	ldd [%i0+72],%l4	! f0094d6c e81e2048
	ldd [%i0+64],%l6	! f0094d70 ec1e2040
	std %l0,[%i1+88]	! f0094d74 e03e6058
	std %l2,[%i1+80]	! f0094d78 e43e6050
	std %l4,[%i1+72]	! f0094d7c e83e6048
	std %l6,[%i1+64]	! f0094d80 ec3e6040
	ldd [%i0+56],%l0	! f0094d84 e01e2038
	ldd [%i0+48],%l2	! f0094d88 e41e2030
	ldd [%i0+40],%l4	! f0094d8c e81e2028
	ldd [%i0+32],%l6	! f0094d90 ec1e2020
	std %l0,[%i1+56]	! f0094d94 e03e6038
	std %l2,[%i1+48]	! f0094d98 e43e6030
	std %l4,[%i1+40]	! f0094d9c e83e6028
	std %l6,[%i1+32]	! f0094da0 ec3e6020
	ldd [%i0+24],%l0	! f0094da4 e01e2018
	ldd [%i0+16],%l2	! f0094da8 e41e2010
	ldd [%i0+8],%l4	! f0094dac e81e2008
	ldd [%i0+%g0],%l6	! f0094db0 ec1e0000
	std %l0,[%i1+24]	! f0094db4 e03e6018
	std %l2,[%i1+16]	! f0094db8 e43e6010
	std %l4,[%i1+8]	! f0094dbc e83e6008
	std %l6,[%i1+%g0]	! f0094dc0 ec3e4000
	sub %i2,%i3,%i2	! f0094dc4 b426801b
	add %i0,%i3,%i0	! f0094dc8 b006001b
	subcc %i2,256,%g0	! f0094dcc 80a6a100
	bge Lf0094cc4	! f0094dd0 16bfffbd
	add %i1,%i3,%i1	! f0094dd4 b206401b
	restore %g0,%g0,%g0	! f0094dd8 81e80000
	subcc %o2,9,%g0	! f0094ddc 80a2a009
	ble Lf0094cac	! f0094de0 04bfffb3
	sub %o0,%o1,%o0	! f0094de4 90220009
	ba Lf0094c80	! f0094de8 10bfffa6
	andn %o2,3,%o3	! f0094dec 962aa003
_ovbcopy:
	orcc %o2,%g0,%g0	! f0094df0 80928000
	bg,a Lf0094e04	! f0094df4 34800004
	subcc %o0,%o1,%o3	! f0094df8 96a20009
	jmpl %o7+8,%g0	! f0094dfc 81c3e008
	nop	! f0094e00 01000000
Lf0094e04:
	bneg,a Lf0094e0c	! f0094e04 2c800002
	sub %g0,%o3,%o3	! f0094e08 9620000b
Lf0094e0c:
	subcc %o2,%o3,%g0	! f0094e0c 80a2800b
	ble Lf0094b10	! f0094e10 04bfff40
	subcc %o0,%o1,%g0	! f0094e14 80a20009
	bcs Lf0094e40	! f0094e18 0a80000a
	nop	! f0094e1c 01000000
Lf0094e20:
	ldub [%o0+%g0],%o3	! f0094e20 d60a0000
	add %o0,1,%o0	! f0094e24 90022001
	stb %o3,[%o1+%g0]	! f0094e28 d62a4000
	subcc %o2,1,%o2	! f0094e2c 94a2a001
	bg Lf0094e20	! f0094e30 14bffffc
	add %o1,1,%o1	! f0094e34 92026001
	jmpl %o7+8,%g0	! f0094e38 81c3e008
	nop	! f0094e3c 01000000
Lf0094e40:
	subcc %o2,1,%o2	! f0094e40 94a2a001
	ldub [%o0+%o2],%o3	! f0094e44 d60a000a
	bg Lf0094e40	! f0094e48 14bffffe
	stb %o3,[%o1+%o2]	! f0094e4c d62a400a
	jmpl %o7+8,%g0	! f0094e50 81c3e008
	nop	! f0094e54 01000000
_blkclr:
_bzero:
	save %sp,-96,%sp	! f0094e58 9de3bfa0
	or %g0,0,%i2	! f0094e5c b4102000
	subcc %i1,15,%g0	! f0094e60 80a6600f
	bl Lf0094f60	! f0094e64 0680003f
	nop	! f0094e68 01000000
	andcc %i0,3,%g0	! f0094e6c 808e2003
	be Lf0094e8c	! f0094e70 02800007
	or %g0,256,%i3	! f0094e74 b6102100
Lf0094e78:
	stb %g0,[%i0+%g0]	! f0094e78 c02e0000
	add %i0,1,%i0	! f0094e7c b0062001
	andcc %i0,3,%g0	! f0094e80 808e2003
	bne Lf0094e78	! f0094e84 12bffffd
	sub %i1,1,%i1	! f0094e88 b2266001
Lf0094e8c:
	andcc %i0,7,%g0	! f0094e8c 808e2007
	be Lf0094f2c	! f0094e90 02800027
	or %g0,%g0,%g1	! f0094e94 82100000
	st %g0,[%i0+%g0]	! f0094e98 c0260000
	sub %i1,4,%i1	! f0094e9c b2266004
	ba Lf0094f2c	! f0094ea0 10800023
	add %i0,4,%i0	! f0094ea4 b0062004
Lf0094ea8:
	std %g0,[%i0+240]	! f0094ea8 c03e20f0
	std %g0,[%i0+232]	! f0094eac c03e20e8
	std %g0,[%i0+224]	! f0094eb0 c03e20e0
	std %g0,[%i0+216]	! f0094eb4 c03e20d8
	std %g0,[%i0+208]	! f0094eb8 c03e20d0
	std %g0,[%i0+200]	! f0094ebc c03e20c8
	std %g0,[%i0+192]	! f0094ec0 c03e20c0
	std %g0,[%i0+184]	! f0094ec4 c03e20b8
	std %g0,[%i0+176]	! f0094ec8 c03e20b0
	std %g0,[%i0+168]	! f0094ecc c03e20a8
	std %g0,[%i0+160]	! f0094ed0 c03e20a0
	std %g0,[%i0+152]	! f0094ed4 c03e2098
	std %g0,[%i0+144]	! f0094ed8 c03e2090
	std %g0,[%i0+136]	! f0094edc c03e2088
	std %g0,[%i0+128]	! f0094ee0 c03e2080
	std %g0,[%i0+120]	! f0094ee4 c03e2078
	std %g0,[%i0+112]	! f0094ee8 c03e2070
	std %g0,[%i0+104]	! f0094eec c03e2068
	std %g0,[%i0+96]	! f0094ef0 c03e2060
	std %g0,[%i0+88]	! f0094ef4 c03e2058
	std %g0,[%i0+80]	! f0094ef8 c03e2050
	std %g0,[%i0+72]	! f0094efc c03e2048
	std %g0,[%i0+64]	! f0094f00 c03e2040
	std %g0,[%i0+56]	! f0094f04 c03e2038
	std %g0,[%i0+48]	! f0094f08 c03e2030
	std %g0,[%i0+40]	! f0094f0c c03e2028
	std %g0,[%i0+32]	! f0094f10 c03e2020
	std %g0,[%i0+24]	! f0094f14 c03e2018
	std %g0,[%i0+16]	! f0094f18 c03e2010
	std %g0,[%i0+8]	! f0094f1c c03e2008
	std %g0,[%i0+0]	! f0094f20 c03e2000
Lf0094f24:
	add %i0,%i3,%i0	! f0094f24 b006001b
	sub %i1,%i3,%i1	! f0094f28 b226401b
Lf0094f2c:
	subcc %i1,256,%g0	! f0094f2c 80a66100
	bge,a Lf0094ea8	! f0094f30 36bfffde
	std %g0,[%i0+248]	! f0094f34 c03e20f8
	subcc %i1,7,%g0	! f0094f38 80a66007
	ble Lf0094f60	! f0094f3c 04800009
	andn %i1,7,%i3	! f0094f40 b62e6007
	srl %i3,1,%i2	! f0094f44 b536e001
	sethi %hi(Lf0094f24),%i4	! f0094f48 393c0253
	or %i4,%lo(Lf0094f24),%i4	! f0094f4c b8172324
	sub %i4,%i2,%i4	! f0094f50 b827001a
	jmpl %i4+%g0,%g0	! f0094f54 81c70000
	nop	! f0094f58 01000000
Lf0094f5c:
	add %i0,1,%i0	! f0094f5c b0062001
Lf0094f60:
	subcc %i1,1,%i1	! f0094f60 b2a66001
	bge,a Lf0094f5c	! f0094f64 36bffffe
	stb %g0,[%i0+%g0]	! f0094f68 c02e0000
	jmpl %i7+8,%g0	! f0094f6c 81c7e008
	restore %g1,0,%o0	! f0094f70 91e86000
_hwbcopy:
	sethi %hi(_bcopy_res),%o5	! f0094f74 1b3c0464
	ldstub [%o5+%lo(_bcopy_res)],%o4	! f0094f78 d86b6300
	orcc %o4,%g0,%g0	! f0094f7c 80930000
	bne Lf0094ffc	! f0094f80 1280001f
	sethi %hi(_page_size),%o5	! f0094f84 1b3c0447
	ld [%o5+%lo(_page_size)],%o4	! f0094f88 d803613c
	sethi %hi(0x1c00000),%o5	! f0094f8c 1b007000
	or %o5,256,%o5	! f0094f90 9a136100
	sethi %hi(0x1c00000),%g1	! f0094f94 03007000
	or %g1,512,%g1	! f0094f98 82106200
Lf0094f9c:
	stda %o0,[%o5+%g0]2	! f0094f9c d0bb4040
	stda %o2,[%g1+%g0]2	! f0094fa0 d4b84040
	add %o1,32,%o1	! f0094fa4 92026020
	subcc %o4,32,%o4	! f0094fa8 98a32020
	bne Lf0094f9c	! f0094fac 12bffffc
	add %o3,32,%o3	! f0094fb0 9602e020
	sethi %hi(0x1c00c00),%o5	! f0094fb4 1b007003
	or %o5,512,%o5	! f0094fb8 9a136200
	ldda [%o5+%g0]2,%o0	! f0094fbc d09b4040
	sethi %hi(0x4000000),%o2	! f0094fc0 15010000
	andcc %o2,%o0,%g0	! f0094fc4 808a8008
	be Lf0094fe0	! f0094fc8 02800006
	sethi %hi(_bcopy_res),%o5	! f0094fcc 1b3c0464
	sethi %hi(0x2000000),%o2	! f0094fd0 15008000
	andcc %o2,%o0,%g0	! f0094fd4 808a8008
	bne,a Lf0094fec	! f0094fd8 32800005
	nop	! f0094fdc 01000000
Lf0094fe0:
	st %g0,[%o5+%lo(_bcopy_res)]	! f0094fe0 c0236300
	jmpl %o7+8,%g0	! f0094fe4 81c3e008
	or %g0,0,%o0	! f0094fe8 90102000
Lf0094fec:
	sethi %hi(Lf0095004),%o0	! f0094fec 113c0254
	or %o0,%lo(Lf0095004),%o0	! f0094ff0 90122004
	call _panic	! f0094ff4 7ffe005f
	nop	! f0094ff8 01000000
Lf0094ffc:
	jmpl %o7+8,%g0	! f0094ffc 81c3e008
	or %g0,1,%o0	! f0095000 90102001
Lf0095004:
	.ascii "hw bcopy stream operation failed; using sw bcopy"	! f0095004 string
	.byte 0
	.byte 0
	.byte 0
	.byte 0
	.long 0x0	! f0095038 zero word
	.long 0x0	! f009503c zero word
_hwbzero:
	sethi %hi(_bcopy_res),%o5	! f0095040 1b3c0464
	ldstub [%o5+%lo(_bcopy_res)],%o4	! f0095044 d86b6300
	orcc %o4,%g0,%g0	! f0095048 80930000
	bne Lf00950c4	! f009504c 1280001e
	sethi %hi(_page_size),%o5	! f0095050 1b3c0447
	ld [%o5+%lo(_page_size)],%o4	! f0095054 d803613c
	sethi %hi(0x1c00000),%o5	! f0095058 1b007000
	or %o5,256,%o5	! f009505c 9a136100
	sethi %hi(0x1c00000),%g1	! f0095060 03007000
	or %g1,512,%g1	! f0095064 82106200
	stda %o2,[%o5+%g0]2	! f0095068 d4bb4040
Lf009506c:
	stda %o0,[%g1+%g0]2	! f009506c d0b84040
	subcc %o4,32,%o4	! f0095070 98a32020
	bne Lf009506c	! f0095074 12bffffe
	add %o1,32,%o1	! f0095078 92026020
	sethi %hi(0x1c00c00),%o5	! f009507c 1b007003
	or %o5,512,%o5	! f0095080 9a136200
	ldda [%o5+%g0]2,%o0	! f0095084 d09b4040
	sethi %hi(0x4000000),%o2	! f0095088 15010000
	andcc %o2,%o0,%g0	! f009508c 808a8008
	be Lf00950a8	! f0095090 02800006
	sethi %hi(_bcopy_res),%o5	! f0095094 1b3c0464
	sethi %hi(0x2000000),%o2	! f0095098 15008000
	andcc %o2,%o0,%g0	! f009509c 808a8008
	bne,a Lf00950b4	! f00950a0 32800005
	nop	! f00950a4 01000000
Lf00950a8:
	st %g0,[%o5+%lo(_bcopy_res)]	! f00950a8 c0236300
	jmpl %o7+8,%g0	! f00950ac 81c3e008
	or %g0,0,%o0	! f00950b0 90102000
Lf00950b4:
	sethi %hi(Lf00950cc),%o0	! f00950b4 113c0254
	or %o0,%lo(Lf00950cc),%o0	! f00950b8 901220cc
	call _panic	! f00950bc 7ffe002d
	nop	! f00950c0 01000000
Lf00950c4:
	jmpl %o7+8,%g0	! f00950c4 81c3e008
	or %g0,1,%o0	! f00950c8 90102001
Lf00950cc:
	.ascii "hw bzero stream operation failed; using sw bzero"	! f00950cc string
	.byte 0
	.byte 0
	.byte 0
	.byte 0
_syncfpu:
	rd %psr,%o5	! f0095100 9b480000
	sethi %hi(0x1000),%o4	! f0095104 19000004
	andcc %o4,%o5,%g0	! f0095108 808b000d
	be Lf009512c	! f009510c 02800008
	sethi %hi(_fptraprp),%o5	! f0095110 1b3c04f6
	ld [%o5+%lo(_fptraprp)],%o3	! f0095114 d60361d0
	st %o0,[%o5+%lo(_fptraprp)]	! f0095118 d02361d0
	sethi %hi(_fpu_exists+4),%o4	! f009511c 193c044a
	st %fsr,[%o4+%lo(_fpu_exists+4)]	! f0095120 c12b20cc
	jmpl %o7+8,%g0	! f0095124 81c3e008
	st %o3,[%o5+%lo(_fptraprp)]	! f0095128 d62361d0
Lf009512c:
	jmpl %o7+8,%g0	! f009512c 81c3e008
_fpu_probe:
	sethi %hi(0x1000),%g1	! f0095130 03000004
	rd %psr,%g2	! f0095134 85480000
	or %g1,%g2,%g3	! f0095138 86104002
	wr %g3,%g0,%psr	! f009513c 8188c000
	nop	! f0095140 01000000
	nop	! f0095144 01000000
	sethi %hi(_zeros),%g3	! f0095148 073c000c
Lf009514c:
	ld [%g3+%lo(_zeros)],%fsr	! f009514c c108e000
	sethi %hi(_fpu_exists),%g3	! f0095150 073c044a
	ld [%g3+%lo(_fpu_exists)],%g3	! f0095154 c600e0c8
	or %g0,7,%g1	! f0095158 82102007
	orcc %g3,%g0,%g0	! f009515c 8090c000
	be Lf0095180	! f0095160 02800008
	sethi %hi(_fpu_version),%g3	! f0095164 073c044a
	sethi %hi(_fpu_exists+4),%g1	! f0095168 033c044a
	st %fsr,[%g1+%lo(_fpu_exists+4)]	! f009516c c12860cc
	ld [%g1+%lo(_fpu_exists+4)],%g1	! f0095170 c20060cc
	sethi %hi(0xe0000),%o0	! f0095174 11000380
	and %g1,%o0,%g1	! f0095178 82084008
	srl %g1,17,%g1	! f009517c 83306011
Lf0095180:
	st %g1,[%g3+%lo(_fpu_version)]	! f0095180 c220e0d0
	jmpl %o7+8,%g0	! f0095184 81c3e008
	wr %g2,%g0,%psr	! f0095188 81888000
_fp_exception:
	sethi %hi(_fp_ctxp),%l5	! f009518c 2b3c044d
	ld [%l5+%lo(_fp_ctxp)],%l5	! f0095190 ea056078
	or %g0,%l5,%g4	! f0095194 88100015
	st %fsr,[%l5+128]	! f0095198 c12d6080
	ld [%l5+128],%g1	! f009519c c2056080
	sethi %hi(0x1c000),%l4	! f00951a0 29000070
	and %g1,%l4,%g1	! f00951a4 82084014
	srl %g1,14,%l4	! f00951a8 a930600e
	or %g0,%g0,%g2	! f00951ac 84100000
	sethi %hi(0x2000),%g3	! f00951b0 07000008
	add %l5,144,%l3	! f00951b4 a6056090
Lf00951b8:
	ld [%l5+128],%g1	! f00951b8 c2056080
	andcc %g3,%g1,%g0	! f00951bc 8088c001
	be Lf00951e0	! f00951c0 02800008
	ld [%l3+%g2],%g0	! f00951c4 c004c002
	std %fq,[%l3+%g2]	! f00951c8 c134c002
	nop	! f00951cc 01000000
	nop	! f00951d0 01000000
	add %g2,8,%g2	! f00951d4 8400a008
	ba Lf00951b8	! f00951d8 10bffff8
	st %fsr,[%l5+128]	! f00951dc c12d6080
Lf00951e0:
	wr %l0,32,%psr	! f00951e0 818c2020
	subcc %l4,4,%g0	! f00951e4 80a52004
	bl,a Lf0095200	! f00951e8 26800006
	or %g0,144,%l4	! f00951ec a8102090
	sethi %hi(Lf0095508),%o0	! f00951f0 113c0255
	or %o0,%lo(Lf0095508),%o0	! f00951f4 90122108
	call _panic	! f00951f8 7ffdffde
	or %g0,%l4,%o1	! f00951fc 92100014
Lf0095200:
	srl %g2,3,%l6	! f0095200 ad30a003
	st %l6,[%l5+140]	! f0095204 ec25608c
	call _fp_runq	! f0095208 40000eea
	add %sp,92,%o0	! f009520c 9003a05c
	ld [%l5+128],%o0	! f0095210 d0056080
	sethi %hi(0x1e000),%o1	! f0095214 13000078
	andn %o0,%o1,%o0	! f0095218 902a0009
	st %o0,[%l5+128]	! f009521c d0256080
	ba sys_rtt	! f0095220 10bdb8a0
	ld [%l5+128],%fsr	! f0095224 c10d6080
_fp_enable:
	rd %psr,%o1	! f0095228 93480000
	sethi %hi(0x1000),%o2	! f009522c 15000004
	or %o1,%o2,%o3	! f0095230 9612400a
	wr %o3,%g0,%psr	! f0095234 818ac000
	nop	! f0095238 01000000
	nop	! f009523c 01000000
	nop	! f0095240 01000000
	ldd [%o0+0],%f0	! f0095244 c11a2000
	ldd [%o0+8],%f2	! f0095248 c51a2008
	ldd [%o0+16],%f4	! f009524c c91a2010
	ldd [%o0+24],%f6	! f0095250 cd1a2018
	ldd [%o0+32],%f8	! f0095254 d11a2020
	ldd [%o0+40],%f10	! f0095258 d51a2028
	ldd [%o0+48],%f12	! f009525c d91a2030
	ldd [%o0+56],%f14	! f0095260 dd1a2038
	ldd [%o0+64],%f16	! f0095264 e11a2040
	ldd [%o0+72],%f18	! f0095268 e51a2048
	ldd [%o0+80],%f20	! f009526c e91a2050
	ldd [%o0+88],%f22	! f0095270 ed1a2058
	ldd [%o0+96],%f24	! f0095274 f11a2060
	ldd [%o0+104],%f26	! f0095278 f51a2068
	ldd [%o0+112],%f28	! f009527c f91a2070
	ldd [%o0+120],%f30	! f0095280 fd1a2078
	jmpl %o7+8,%g0	! f0095284 81c3e008
	ld [%o0+128],%fsr	! f0095288 c10a2080
_fp_dumpregs:
	st %fsr,[%o0+128]	! f009528c c12a2080
	std %f0,[%o0+0]	! f0095290 c13a2000
	std %f2,[%o0+8]	! f0095294 c53a2008
	std %f4,[%o0+16]	! f0095298 c93a2010
	std %f6,[%o0+24]	! f009529c cd3a2018
	std %f8,[%o0+32]	! f00952a0 d13a2020
	std %f10,[%o0+40]	! f00952a4 d53a2028
	std %f12,[%o0+48]	! f00952a8 d93a2030
	std %f14,[%o0+56]	! f00952ac dd3a2038
	std %f16,[%o0+64]	! f00952b0 e13a2040
	std %f18,[%o0+72]	! f00952b4 e53a2048
	std %f20,[%o0+80]	! f00952b8 e93a2050
	std %f22,[%o0+88]	! f00952bc ed3a2058
	std %f24,[%o0+96]	! f00952c0 f13a2060
	std %f26,[%o0+104]	! f00952c4 f53a2068
	std %f28,[%o0+112]	! f00952c8 f93a2070
	std %f30,[%o0+120]	! f00952cc fd3a2078
	jmpl %o7+8,%g0	! f00952d0 81c3e008
	nop	! f00952d4 01000000
__fp_read_pfreg:
	sll %o1,3,%o1	! f00952d8 932a6003
	sethi %hi(Lf0095300),%g1	! f00952dc 033c0254
	or %g1,%lo(Lf0095300),%g1	! f00952e0 82106300
	jmpl %g1+%o1,%g0	! f00952e4 81c04009
	nop	! f00952e8 01000000
__fp_write_pfreg:
	sll %o1,3,%o1	! f00952ec 932a6003
	sethi %hi(Lf0095400),%g1	! f00952f0 033c0255
	or %g1,%lo(Lf0095400),%g1	! f00952f4 82106000
	jmpl %g1+%o1,%g0	! f00952f8 81c04009
	nop	! f00952fc 01000000
Lf0095300:
	jmpl %o7+8,%g0	! f0095300 81c3e008
	st %f0,[%o0+%g0]	! f0095304 c1220000
	jmpl %o7+8,%g0	! f0095308 81c3e008
	st %f1,[%o0+%g0]	! f009530c c3220000
	jmpl %o7+8,%g0	! f0095310 81c3e008
	st %f2,[%o0+%g0]	! f0095314 c5220000
	jmpl %o7+8,%g0	! f0095318 81c3e008
	st %f3,[%o0+%g0]	! f009531c c7220000
	jmpl %o7+8,%g0	! f0095320 81c3e008
	st %f4,[%o0+%g0]	! f0095324 c9220000
	jmpl %o7+8,%g0	! f0095328 81c3e008
	st %f5,[%o0+%g0]	! f009532c cb220000
	jmpl %o7+8,%g0	! f0095330 81c3e008
	st %f6,[%o0+%g0]	! f0095334 cd220000
	jmpl %o7+8,%g0	! f0095338 81c3e008
	st %f7,[%o0+%g0]	! f009533c cf220000
	jmpl %o7+8,%g0	! f0095340 81c3e008
	st %f8,[%o0+%g0]	! f0095344 d1220000
	jmpl %o7+8,%g0	! f0095348 81c3e008
	st %f9,[%o0+%g0]	! f009534c d3220000
	jmpl %o7+8,%g0	! f0095350 81c3e008
	st %f10,[%o0+%g0]	! f0095354 d5220000
	jmpl %o7+8,%g0	! f0095358 81c3e008
	st %f11,[%o0+%g0]	! f009535c d7220000
	jmpl %o7+8,%g0	! f0095360 81c3e008
	st %f12,[%o0+%g0]	! f0095364 d9220000
	jmpl %o7+8,%g0	! f0095368 81c3e008
	st %f13,[%o0+%g0]	! f009536c db220000
	jmpl %o7+8,%g0	! f0095370 81c3e008
	st %f14,[%o0+%g0]	! f0095374 dd220000
	jmpl %o7+8,%g0	! f0095378 81c3e008
	st %f15,[%o0+%g0]	! f009537c df220000
	jmpl %o7+8,%g0	! f0095380 81c3e008
	st %f16,[%o0+%g0]	! f0095384 e1220000
	jmpl %o7+8,%g0	! f0095388 81c3e008
	st %f17,[%o0+%g0]	! f009538c e3220000
	jmpl %o7+8,%g0	! f0095390 81c3e008
	st %f18,[%o0+%g0]	! f0095394 e5220000
	jmpl %o7+8,%g0	! f0095398 81c3e008
	st %f19,[%o0+%g0]	! f009539c e7220000
	jmpl %o7+8,%g0	! f00953a0 81c3e008
	st %f20,[%o0+%g0]	! f00953a4 e9220000
	jmpl %o7+8,%g0	! f00953a8 81c3e008
	st %f21,[%o0+%g0]	! f00953ac eb220000
	jmpl %o7+8,%g0	! f00953b0 81c3e008
	st %f22,[%o0+%g0]	! f00953b4 ed220000
	jmpl %o7+8,%g0	! f00953b8 81c3e008
	st %f23,[%o0+%g0]	! f00953bc ef220000
	jmpl %o7+8,%g0	! f00953c0 81c3e008
	st %f24,[%o0+%g0]	! f00953c4 f1220000
	jmpl %o7+8,%g0	! f00953c8 81c3e008
	st %f25,[%o0+%g0]	! f00953cc f3220000
	jmpl %o7+8,%g0	! f00953d0 81c3e008
	st %f26,[%o0+%g0]	! f00953d4 f5220000
	jmpl %o7+8,%g0	! f00953d8 81c3e008
	st %f27,[%o0+%g0]	! f00953dc f7220000
	jmpl %o7+8,%g0	! f00953e0 81c3e008
	st %f28,[%o0+%g0]	! f00953e4 f9220000
	jmpl %o7+8,%g0	! f00953e8 81c3e008
	st %f29,[%o0+%g0]	! f00953ec fb220000
	jmpl %o7+8,%g0	! f00953f0 81c3e008
	st %f30,[%o0+%g0]	! f00953f4 fd220000
	jmpl %o7+8,%g0	! f00953f8 81c3e008
	st %f31,[%o0+%g0]	! f00953fc ff220000
Lf0095400:
	jmpl %o7+8,%g0	! f0095400 81c3e008
	ld [%o0+%g0],%f0	! f0095404 c1020000
	jmpl %o7+8,%g0	! f0095408 81c3e008
	ld [%o0+%g0],%f1	! f009540c c3020000
	jmpl %o7+8,%g0	! f0095410 81c3e008
	ld [%o0+%g0],%f2	! f0095414 c5020000
	jmpl %o7+8,%g0	! f0095418 81c3e008
	ld [%o0+%g0],%f3	! f009541c c7020000
	jmpl %o7+8,%g0	! f0095420 81c3e008
	ld [%o0+%g0],%f4	! f0095424 c9020000
	jmpl %o7+8,%g0	! f0095428 81c3e008
	ld [%o0+%g0],%f5	! f009542c cb020000
	jmpl %o7+8,%g0	! f0095430 81c3e008
	ld [%o0+%g0],%f6	! f0095434 cd020000
	jmpl %o7+8,%g0	! f0095438 81c3e008
	ld [%o0+%g0],%f7	! f009543c cf020000
	jmpl %o7+8,%g0	! f0095440 81c3e008
	ld [%o0+%g0],%f8	! f0095444 d1020000
	jmpl %o7+8,%g0	! f0095448 81c3e008
	ld [%o0+%g0],%f9	! f009544c d3020000
	jmpl %o7+8,%g0	! f0095450 81c3e008
	ld [%o0+%g0],%f10	! f0095454 d5020000
	jmpl %o7+8,%g0	! f0095458 81c3e008
	ld [%o0+%g0],%f11	! f009545c d7020000
	jmpl %o7+8,%g0	! f0095460 81c3e008
	ld [%o0+%g0],%f12	! f0095464 d9020000
	jmpl %o7+8,%g0	! f0095468 81c3e008
	ld [%o0+%g0],%f13	! f009546c db020000
	jmpl %o7+8,%g0	! f0095470 81c3e008
	ld [%o0+%g0],%f14	! f0095474 dd020000
	jmpl %o7+8,%g0	! f0095478 81c3e008
	ld [%o0+%g0],%f15	! f009547c df020000
	jmpl %o7+8,%g0	! f0095480 81c3e008
	ld [%o0+%g0],%f16	! f0095484 e1020000
	jmpl %o7+8,%g0	! f0095488 81c3e008
	ld [%o0+%g0],%f17	! f009548c e3020000
	jmpl %o7+8,%g0	! f0095490 81c3e008
	ld [%o0+%g0],%f18	! f0095494 e5020000
	jmpl %o7+8,%g0	! f0095498 81c3e008
	ld [%o0+%g0],%f19	! f009549c e7020000
	jmpl %o7+8,%g0	! f00954a0 81c3e008
	ld [%o0+%g0],%f20	! f00954a4 e9020000
	jmpl %o7+8,%g0	! f00954a8 81c3e008
	ld [%o0+%g0],%f21	! f00954ac eb020000
	jmpl %o7+8,%g0	! f00954b0 81c3e008
	ld [%o0+%g0],%f22	! f00954b4 ed020000
	jmpl %o7+8,%g0	! f00954b8 81c3e008
	ld [%o0+%g0],%f23	! f00954bc ef020000
	jmpl %o7+8,%g0	! f00954c0 81c3e008
	ld [%o0+%g0],%f24	! f00954c4 f1020000
	jmpl %o7+8,%g0	! f00954c8 81c3e008
	ld [%o0+%g0],%f25	! f00954cc f3020000
	jmpl %o7+8,%g0	! f00954d0 81c3e008
	ld [%o0+%g0],%f26	! f00954d4 f5020000
	jmpl %o7+8,%g0	! f00954d8 81c3e008
	ld [%o0+%g0],%f27	! f00954dc f7020000
	jmpl %o7+8,%g0	! f00954e0 81c3e008
	ld [%o0+%g0],%f28	! f00954e4 f9020000
	jmpl %o7+8,%g0	! f00954e8 81c3e008
	ld [%o0+%g0],%f29	! f00954ec fb020000
	jmpl %o7+8,%g0	! f00954f0 81c3e008
	ld [%o0+%g0],%f30	! f00954f4 fd020000
	jmpl %o7+8,%g0	! f00954f8 81c3e008
	ld [%o0+%g0],%f31	! f00954fc ff020000
__fp_write_pfsr:
	jmpl %o7+8,%g0	! f0095500 81c3e008
	ld [%o0+%g0],%fsr	! f0095504 c10a0000
Lf0095508:
	.ascii "unexpected floating point exception %x\n"	! f0095508 string
	.byte 0
	.ascii "fp exception with empty queue, fsr 0x%x\n"	! f0095530 string
	.byte 0
	.ascii "fp_disabled: no FPU but not fpu_probe"	! f0095559 string
	.byte 0
	.byte 0
_fp_disabled:
	wr %l0,32,%psr	! f0095580 818c2020
	sethi %hi(Lf009514c),%l7	! f0095584 2f3c0254
	or %l7,%lo(Lf009514c),%l7	! f0095588 ae15e14c
	subcc %l1,%l7,%g0	! f009558c 80a44017
	bne Lf00955c0	! f0095590 1280000c
	sethi %hi(0x1000),%l5	! f0095594 2b000004
	sethi %hi(_fpu_exists),%l6	! f0095598 2d3c044a
	st %g0,[%l6+%lo(_fpu_exists)]	! f009559c c025a0c8
	ld [%sp+92],%l6	! f00955a0 ec03a05c
	andn %l6,%l5,%l6	! f00955a4 ac2d8015
	st %l6,[%sp+92]	! f00955a8 ec23a05c
	ld [%sp+100],%l6	! f00955ac ec03a064
	st %l6,[%sp+96]	! f00955b0 ec23a060
	add %l6,4,%l6	! f00955b4 ac05a004
	ba sys_rtt	! f00955b8 10bdb7ba
	st %l6,[%sp+100]	! f00955bc ec23a064
Lf00955c0:
	sethi %hi(_active_pcb),%l7	! f00955c0 2f3c0428
	or %l7,%lo(_active_pcb),%l7	! f00955c4 ae15e024
	ld [%l7+%g0],%l7	! f00955c8 ee05c000
	call _fp_is_disabled	! f00955cc 40000dc8
	add %l7,564,%o0	! f00955d0 9005e234
	ba sys_rtt	! f00955d4 10bdb7b3
	nop	! f00955d8 01000000
_mmu_getcr:
	sethi %hi(_v_mmu_getcr),%o5	! f00955dc 1b3c045c
	ld [%o5+%lo(_v_mmu_getcr)],%o5	! f00955e0 da0362a0
	jmpl %o5+%g0,%g0	! f00955e4 81c34000
	nop	! f00955e8 01000000
_mmu_getctp:
	sethi %hi(_v_mmu_getctp),%o5	! f00955ec 1b3c045c
	ld [%o5+%lo(_v_mmu_getctp)],%o5	! f00955f0 da0362a4
	jmpl %o5+%g0,%g0	! f00955f4 81c34000
	nop	! f00955f8 01000000
_mmu_getctx:
	sethi %hi(_v_mmu_getctx),%o5	! f00955fc 1b3c045c
	ld [%o5+%lo(_v_mmu_getctx)],%o5	! f0095600 da0362a8
	jmpl %o5+%g0,%g0	! f0095604 81c34000
	nop	! f0095608 01000000
_mmu_probe:
	sethi %hi(_v_mmu_probe),%o5	! f009560c 1b3c045c
	ld [%o5+%lo(_v_mmu_probe)],%o5	! f0095610 da0362ac
	jmpl %o5+%g0,%g0	! f0095614 81c34000
	nop	! f0095618 01000000
_mmu_setcr:
	sethi %hi(_v_mmu_setcr),%o5	! f009561c 1b3c045c
	ld [%o5+%lo(_v_mmu_setcr)],%o5	! f0095620 da0362b0
	jmpl %o5+%g0,%g0	! f0095624 81c34000
	nop	! f0095628 01000000
_mmu_setctp:
	sethi %hi(_v_mmu_setctp),%o5	! f009562c 1b3c045c
	ld [%o5+%lo(_v_mmu_setctp)],%o5	! f0095630 da0362b4
	jmpl %o5+%g0,%g0	! f0095634 81c34000
	nop	! f0095638 01000000
_mmu_setctx:
	sethi %hi(_v_mmu_setctx),%o5	! f009563c 1b3c045c
	ld [%o5+%lo(_v_mmu_setctx)],%o5	! f0095640 da0362b8
	jmpl %o5+%g0,%g0	! f0095644 81c34000
	nop	! f0095648 01000000
_mmu_flushall:
	sethi %hi(_v_mmu_flushall),%o5	! f009564c 1b3c045c
	ld [%o5+%lo(_v_mmu_flushall)],%o5	! f0095650 da0362bc
	jmpl %o5+%g0,%g0	! f0095654 81c34000
	nop	! f0095658 01000000
_mmu_flushctx:
	sethi %hi(_contexts),%o1	! f009565c 133c04f6
	ld [%o1+%lo(_contexts)],%o1	! f0095660 d20261d8
	sll %o0,2,%o2	! f0095664 952a2002
	add %o1,%o2,%o1	! f0095668 9202400a
	ld [%o1+%g0],%o1	! f009566c d2024000
	and %o1,3,%o1	! f0095670 920a6003
	subcc %o1,1,%g0	! f0095674 80a26001
	be Lf0095688	! f0095678 02800004
	or %g0,%o0,%o1	! f009567c 92100008
	jmpl %o7+8,%g0	! f0095680 81c3e008
	nop	! f0095684 01000000
Lf0095688:
	sethi %hi(_v_mmu_flushctx),%o5	! f0095688 1b3c045c
	ld [%o5+%lo(_v_mmu_flushctx)],%o5	! f009568c da0362c0
	jmpl %o5+%g0,%g0	! f0095690 81c34000
	nop	! f0095694 01000000
_mmu_flushrgn:
	srl %o0,24,%o0	! f0095698 91322018
	sll %o0,24,%o0	! f009569c 912a2018
	sethi %hi(_v_mmu_flushrgn),%o5	! f00956a0 1b3c045c
	ld [%o5+%lo(_v_mmu_flushrgn)],%o5	! f00956a4 da0362c4
	jmpl %o5+%g0,%g0	! f00956a8 81c34000
	nop	! f00956ac 01000000
_mmu_flushseg:
	srl %o0,18,%o0	! f00956b0 91322012
	sll %o0,18,%o0	! f00956b4 912a2012
	sethi %hi(_v_mmu_flushseg),%o5	! f00956b8 1b3c045c
	ld [%o5+%lo(_v_mmu_flushseg)],%o5	! f00956bc da0362c8
	jmpl %o5+%g0,%g0	! f00956c0 81c34000
	nop	! f00956c4 01000000
_mmu_flushpage:
	srl %o0,12,%o0	! f00956c8 9132200c
	sll %o0,12,%o0	! f00956cc 912a200c
	sethi %hi(_v_mmu_flushpage),%o5	! f00956d0 1b3c045c
	ld [%o5+%lo(_v_mmu_flushpage)],%o5	! f00956d4 da0362cc
	jmpl %o5+%g0,%g0	! f00956d8 81c34000
	nop	! f00956dc 01000000
_mmu_flushpagectx:
	srl %o0,12,%o0	! f00956e0 9132200c
	sll %o0,12,%o0	! f00956e4 912a200c
	sethi %hi(_v_mmu_flushpagectx),%o5	! f00956e8 1b3c045c
	ld [%o5+%lo(_v_mmu_flushpagectx)],%o5	! f00956ec da0362d0
	jmpl %o5+%g0,%g0	! f00956f0 81c34000
	nop	! f00956f4 01000000
_mmu_getsyncflt:
	sethi %hi(_v_mmu_getsyncflt),%g7	! f00956f8 0f3c045c
	ld [%g7+%lo(_v_mmu_getsyncflt)],%g7	! f00956fc ce01e2d4
	jmpl %g7+%g0,%g0	! f0095700 81c1c000
	nop	! f0095704 01000000
_mmu_getasyncflt:
	sethi %hi(_v_mmu_getasyncflt),%o5	! f0095708 1b3c045c
	ld [%o5+%lo(_v_mmu_getasyncflt)],%o5	! f009570c da0362d8
	jmpl %o5+%g0,%g0	! f0095710 81c34000
	nop	! f0095714 01000000
_mmu_chk_wdreset:
	sethi %hi(_v_mmu_chk_wdreset),%o5	! f0095718 1b3c045c
	ld [%o5+%lo(_v_mmu_chk_wdreset)],%o5	! f009571c da0362dc
	jmpl %o5+%g0,%g0	! f0095720 81c34000
	nop	! f0095724 01000000
_mmu_log_module_err:
	sethi %hi(_v_mmu_log_module_err),%o5	! f0095728 1b3c045c
	ld [%o5+%lo(_v_mmu_log_module_err)],%o5	! f009572c da0362f0
	jmpl %o5+%g0,%g0	! f0095730 81c34000
	nop	! f0095734 01000000
_mmu_print_sfsr:
	sethi %hi(_v_mmu_print_sfsr),%o5	! f0095738 1b3c045c
	ld [%o5+%lo(_v_mmu_print_sfsr)],%o5	! f009573c da0362f4
	jmpl %o5+%g0,%g0	! f0095740 81c34000
	nop	! f0095744 01000000
_mmu_sys_ovf:
	sethi %hi(_v_mmu_sys_ovf),%g1	! f0095748 033c045c
	ld [%g1+%lo(_v_mmu_sys_ovf)],%g1	! f009574c c20062e0
	jmpl %g1+%g0,%g0	! f0095750 81c04000
	nop	! f0095754 01000000
_mmu_sys_unf:
	sethi %hi(_v_mmu_sys_unf),%g1	! f0095758 033c045c
	ld [%g1+%lo(_v_mmu_sys_unf)],%g1	! f009575c c20062e4
	jmpl %g1+%g0,%g0	! f0095760 81c04000
	nop	! f0095764 01000000
_mmu_wo:
	sethi %hi(_v_mmu_wo),%g1	! f0095768 033c045c
	ld [%g1+%lo(_v_mmu_wo)],%g1	! f009576c c20062e8
	jmpl %g1+%g0,%g0	! f0095770 81c04000
	nop	! f0095774 01000000
_mmu_wu:
	sethi %hi(_v_mmu_wu),%l4	! f0095778 293c045c
	ld [%l4+%lo(_v_mmu_wu)],%l4	! f009577c e80522ec
	jmpl %l4+%g0,%g0	! f0095780 81c50000
	nop	! f0095784 01000000
_mmu_writepte:
	sethi %hi(_v_mmu_writepte),%g1	! f0095788 033c045c
	ld [%g1+%lo(_v_mmu_writepte)],%g1	! f009578c c20062f8
	jmpl %g1+%g0,%g0	! f0095790 81c04000
	nop	! f0095794 01000000
_mmu_writeptp:
	sethi %hi(_v_mmu_writeptp),%g1	! f0095798 033c045c
	ld [%g1+%lo(_v_mmu_writeptp)],%g1	! f009579c c20062fc
	jmpl %g1+%g0,%g0	! f00957a0 81c04000
	nop	! f00957a4 01000000
_module_wkaround:
	sethi %hi(_v_module_wkaround),%g1	! f00957a8 033c045c
	ld [%g1+%lo(_v_module_wkaround)],%g1	! f00957ac c2006300
	jmpl %g1+%g0,%g0	! f00957b0 81c04000
	nop	! f00957b4 01000000
_vac_noop:
Lf00957b8:
	jmpl %o7+8,%g0	! f00957b8 81c3e008
	nop	! f00957bc 01000000
_vac_inoop:
Lf00957c0:
	jmpl %o7+8,%g0	! f00957c0 81c3e008
	or %g0,%g0,%o0	! f00957c4 90100000
_vac_init:
	sethi %hi(_v_vac_init),%g1	! f00957c8 033c045c
	ld [%g1+%lo(_v_vac_init)],%g1	! f00957cc c2006304
	jmpl %g1+%g0,%g0	! f00957d0 81c04000
	nop	! f00957d4 01000000
_cache_sync:
	sethi %hi(_v_cache_sync),%o5	! f00957d8 1b3c045c
	ld [%o5+%lo(_v_cache_sync)],%o5	! f00957dc da03632c
	jmpl %o5+%g0,%g0	! f00957e0 81c34000
	nop	! f00957e4 01000000
_vac_flushall:
	sethi %hi(_vac),%g1	! f00957e8 033c0464
	ld [%g1+%lo(_vac)],%g1	! f00957ec c2006334
	orcc %g1,%g0,%g0	! f00957f0 80904000
	be Lf00957b8	! f00957f4 02bffff1
	nop	! f00957f8 01000000
	sethi %hi(_v_vac_flushall),%g1	! f00957fc 033c045c
	ld [%g1+%lo(_v_vac_flushall)],%g1	! f0095800 c2006308
	jmpl %g1+%g0,%g0	! f0095804 81c04000
	nop	! f0095808 01000000
_vac_usrflush:
	sethi %hi(_vac),%g1	! f009580c 033c0464
	ld [%g1+%lo(_vac)],%g1	! f0095810 c2006334
	orcc %g1,%g0,%g0	! f0095814 80904000
	be Lf00957b8	! f0095818 02bfffe8
	nop	! f009581c 01000000
	sethi %hi(_flush_cnt),%o5	! f0095820 1b3c04d0
	or %o5,%lo(_flush_cnt),%o5	! f0095824 9a136060
	ld [%o5+16],%g1	! f0095828 c2036010
	add %g1,1,%g1	! f009582c 82006001
	st %g1,[%o5+16]	! f0095830 c2236010
	sethi %hi(_v_vac_usrflush),%g1	! f0095834 033c045c
	ld [%g1+%lo(_v_vac_usrflush)],%g1	! f0095838 c200630c
	jmpl %g1+%g0,%g0	! f009583c 81c04000
	nop	! f0095840 01000000
_vac_ctxflush:
	sethi %hi(_vac),%g1	! f0095844 033c0464
	ld [%g1+%lo(_vac)],%g1	! f0095848 c2006334
	orcc %g1,%g0,%g0	! f009584c 80904000
	be Lf00957b8	! f0095850 02bfffda
	nop	! f0095854 01000000
	sethi %hi(_contexts),%o1	! f0095858 133c04f6
	ld [%o1+%lo(_contexts)],%o1	! f009585c d20261d8
	sll %o0,2,%o2	! f0095860 952a2002
	add %o1,%o2,%o1	! f0095864 9202400a
	ld [%o1+%g0],%o1	! f0095868 d2024000
	and %o1,3,%o1	! f009586c 920a6003
	subcc %o1,1,%g0	! f0095870 80a26001
	bne Lf00957b8	! f0095874 12bfffd1
	nop	! f0095878 01000000
	sethi %hi(_flush_cnt),%o5	! f009587c 1b3c04d0
	or %o5,%lo(_flush_cnt),%o5	! f0095880 9a136060
	ld [%o5+0],%g1	! f0095884 c2036000
	add %g1,1,%g1	! f0095888 82006001
	st %g1,[%o5+0]	! f009588c c2236000
	or %g0,%o0,%o2	! f0095890 94100008
	sethi %hi(_v_vac_ctxflush),%g1	! f0095894 033c045c
	ld [%g1+%lo(_v_vac_ctxflush)],%g1	! f0095898 c2006310
	jmpl %g1+%g0,%g0	! f009589c 81c04000
	nop	! f00958a0 01000000
_vac_rgnflush:
	sethi %hi(_vac),%g1	! f00958a4 033c0464
	ld [%g1+%lo(_vac)],%g1	! f00958a8 c2006334
	orcc %g1,%g0,%g0	! f00958ac 80904000
	be Lf00957b8	! f00958b0 02bfffc2
	nop	! f00958b4 01000000
	sethi %hi(_flush_cnt),%o5	! f00958b8 1b3c04d0
	or %o5,%lo(_flush_cnt),%o5	! f00958bc 9a136060
	ld [%o5+20],%g1	! f00958c0 c2036014
	add %g1,1,%g1	! f00958c4 82006001
	st %g1,[%o5+20]	! f00958c8 c2236014
	srl %o0,24,%o0	! f00958cc 91322018
	sll %o0,24,%o0	! f00958d0 912a2018
	or %g0,%o1,%o2	! f00958d4 94100009
	sethi %hi(_v_vac_rgnflush),%g1	! f00958d8 033c045c
	ld [%g1+%lo(_v_vac_rgnflush)],%g1	! f00958dc c2006314
	jmpl %g1+%g0,%g0	! f00958e0 81c04000
	nop	! f00958e4 01000000
_vac_segflush:
	sethi %hi(_vac),%g1	! f00958e8 033c0464
	ld [%g1+%lo(_vac)],%g1	! f00958ec c2006334
	orcc %g1,%g0,%g0	! f00958f0 80904000
	be Lf00957b8	! f00958f4 02bfffb1
	nop	! f00958f8 01000000
	sethi %hi(_flush_cnt),%o5	! f00958fc 1b3c04d0
	or %o5,%lo(_flush_cnt),%o5	! f0095900 9a136060
	ld [%o5+4],%g1	! f0095904 c2036004
	add %g1,1,%g1	! f0095908 82006001
	st %g1,[%o5+4]	! f009590c c2236004
	or %g0,%o1,%o2	! f0095910 94100009
	sethi %hi(_v_vac_segflush),%g1	! f0095914 033c045c
	ld [%g1+%lo(_v_vac_segflush)],%g1	! f0095918 c2006318
	jmpl %g1+%g0,%g0	! f009591c 81c04000
	nop	! f0095920 01000000
_vac_pageflush:
	sethi %hi(_vac),%g1	! f0095924 033c0464
	ld [%g1+%lo(_vac)],%g1	! f0095928 c2006334
	orcc %g1,%g0,%g0	! f009592c 80904000
	be Lf00957b8	! f0095930 02bfffa2
	nop	! f0095934 01000000
	sethi %hi(_flush_cnt),%g1	! f0095938 033c04d0
	or %g1,%lo(_flush_cnt),%g1	! f009593c 82106060
	ld [%g1+8],%o5	! f0095940 da006008
	add %o5,1,%o5	! f0095944 9a036001
	st %o5,[%g1+8]	! f0095948 da206008
	srl %o0,12,%o0	! f009594c 9132200c
	sll %o0,12,%o0	! f0095950 912a200c
	sethi %hi(_v_vac_pageflush),%g1	! f0095954 033c045c
	ld [%g1+%lo(_v_vac_pageflush)],%g1	! f0095958 c200631c
	jmpl %g1+%g0,%g0	! f009595c 81c04000
	nop	! f0095960 01000000
_vac_pagectxflush:
	sethi %hi(_vac),%g1	! f0095964 033c0464
	ld [%g1+%lo(_vac)],%g1	! f0095968 c2006334
	orcc %g1,%g0,%g0	! f009596c 80904000
	be Lf00957b8	! f0095970 02bfff92
	nop	! f0095974 01000000
	sethi %hi(_flush_cnt),%g1	! f0095978 033c04d0
	or %g1,%lo(_flush_cnt),%g1	! f009597c 82106060
	ld [%g1+8],%o5	! f0095980 da006008
	add %o5,1,%o5	! f0095984 9a036001
	st %o5,[%g1+8]	! f0095988 da206008
	or %g0,%o1,%o2	! f009598c 94100009
	srl %o0,12,%o0	! f0095990 9132200c
	sll %o0,12,%o0	! f0095994 912a200c
	sethi %hi(_v_vac_pagectxflush),%g1	! f0095998 033c045c
	ld [%g1+%lo(_v_vac_pagectxflush)],%g1	! f009599c c2006320
	jmpl %g1+%g0,%g0	! f00959a0 81c04000
	nop	! f00959a4 01000000
_vac_flush:
	sethi %hi(_vac),%g1	! f00959a8 033c0464
	ld [%g1+%lo(_vac)],%g1	! f00959ac c2006334
	orcc %g1,%g0,%g0	! f00959b0 80904000
	be Lf00957b8	! f00959b4 02bfff81
	nop	! f00959b8 01000000
	sethi %hi(_flush_cnt),%g1	! f00959bc 033c04d0
	or %g1,%lo(_flush_cnt),%g1	! f00959c0 82106060
	ld [%g1+12],%o5	! f00959c4 da00600c
	add %o5,1,%o5	! f00959c8 9a036001
	st %o5,[%g1+12]	! f00959cc da20600c
	sethi %hi(_v_vac_flush),%g1	! f00959d0 033c045c
	ld [%g1+%lo(_v_vac_flush)],%g1	! f00959d4 c2006324
	jmpl %g1+%g0,%g0	! f00959d8 81c04000
	nop	! f00959dc 01000000
_cache_on:
	sethi %hi(_v_cache_on),%g1	! f00959e0 033c045c
	ld [%g1+%lo(_v_cache_on)],%g1	! f00959e4 c2006328
	jmpl %g1+%g0,%g0	! f00959e8 81c04000
	nop	! f00959ec 01000000
_vac_parity_chk_dis:
	sethi %hi(_vac),%g1	! f00959f0 033c0464
	ld [%g1+%lo(_vac)],%g1	! f00959f4 c2006334
	orcc %g1,%g0,%g0	! f00959f8 80904000
	be Lf00957c0	! f00959fc 02bfff71
	nop	! f0095a00 01000000
	sethi %hi(_v_vac_parity_chk_dis),%o5	! f0095a04 1b3c045c
	ld [%o5+%lo(_v_vac_parity_chk_dis)],%o5	! f0095a08 da036330
	jmpl %o5+%g0,%g0	! f0095a0c 81c34000
	nop	! f0095a10 01000000
_pac_pageflush:
	sethi %hi(_v_pac_pageflush),%g1	! f0095a14 033c045c
	ld [%g1+%lo(_v_pac_pageflush)],%g1	! f0095a18 c2006334
	jmpl %g1+%g0,%g0	! f0095a1c 81c04000
	nop	! f0095a20 01000000
_srmmu_mmu_getcr:
	or %g0,0,%o1	! f0095a24 92102000
	jmpl %o7+8,%g0	! f0095a28 81c3e008
	lda [%o1+%g0]4,%o0	! f0095a2c d0824080
_srmmu_mmu_getctp:
	or %g0,256,%o1	! f0095a30 92102100
	jmpl %o7+8,%g0	! f0095a34 81c3e008
	lda [%o1+%g0]4,%o0	! f0095a38 d0824080
_srmmu_mmu_getctx:
	or %g0,512,%o1	! f0095a3c 92102200
	jmpl %o7+8,%g0	! f0095a40 81c3e008
	lda [%o1+%g0]4,%o0	! f0095a44 d0824080
_srmmu_mmu_probe:
	and %o0,-4096,%o2	! f0095a48 940a3000
	or %o2,1024,%o3	! f0095a4c 9612a400
	lda [%o3+%g0]3,%o0	! f0095a50 d082c060
	subcc %o0,0,%g0	! f0095a54 80a22000
	be Lf0095ab4	! f0095a58 02800017
	or %o2,512,%o3	! f0095a5c 9612a200
	lda [%o3+%g0]3,%o0	! f0095a60 d082c060
	and %o0,3,%o3	! f0095a64 960a2003
	subcc %o3,2,%g0	! f0095a68 80a2e002
	bne Lf0095a84	! f0095a6c 12800006
	srl %o2,12,%o3	! f0095a70 9732a00c
	and %o3,4095,%o3	! f0095a74 960aefff
	sll %o3,8,%o3	! f0095a78 972ae008
	ba Lf0095ab4	! f0095a7c 1080000e
	add %o0,%o3,%o0	! f0095a80 9002000b
Lf0095a84:
	or %o2,256,%o3	! f0095a84 9612a100
	lda [%o3+%g0]3,%o0	! f0095a88 d082c060
	and %o0,3,%o3	! f0095a8c 960a2003
	subcc %o3,2,%g0	! f0095a90 80a2e002
	bne Lf0095aac	! f0095a94 12800006
	srl %o2,12,%o3	! f0095a98 9732a00c
	and %o3,63,%o3	! f0095a9c 960ae03f
	sll %o3,8,%o3	! f0095aa0 972ae008
	ba Lf0095ab4	! f0095aa4 10800004
	add %o0,%o3,%o0	! f0095aa8 9002000b
Lf0095aac:
	or %o2,0,%o3	! f0095aac 9612a000
	lda [%o3+%g0]3,%o0	! f0095ab0 d082c060
Lf0095ab4:
	jmpl %o7+8,%g0	! f0095ab4 81c3e008
	nop	! f0095ab8 01000000
_srmmu_mmu_setcr:
	or %g0,0,%o1	! f0095abc 92102000
	jmpl %o7+8,%g0	! f0095ac0 81c3e008
	sta %o0,[%o1+%g0]4	! f0095ac4 d0a24080
_srmmu_mmu_setctp:
	or %g0,256,%o1	! f0095ac8 92102100
	jmpl %o7+8,%g0	! f0095acc 81c3e008
	sta %o0,[%o1+%g0]4	! f0095ad0 d0a24080
_srmmu_mmu_setctx:
	or %g0,512,%o5	! f0095ad4 9a102200
	jmpl %o7+8,%g0	! f0095ad8 81c3e008
	sta %o0,[%o5+%g0]4	! f0095adc d0a34080
_srmmu_mmu_flushall:
	or %g0,1024,%o0	! f0095ae0 90102400
	or %g0,512,%o4	! f0095ae4 98102200
	jmpl %o7+8,%g0	! f0095ae8 81c3e008
	sta %g0,[%o0+%g0]3	! f0095aec c0a20060
_srmmu_mmu_flushctx:
	or %g0,768,%o0	! f0095af0 90102300
	rd %psr,%o5	! f0095af4 9b480000
	andn %o5,32,%o4	! f0095af8 982b6020
	wr %o4,%g0,%psr	! f0095afc 818b0000
	nop	! f0095b00 01000000
	nop	! f0095b04 01000000
	or %g0,256,%o4	! f0095b08 98102100
	lda [%o4+%g0]4,%o4	! f0095b0c d8830080
	sll %o1,2,%o2	! f0095b10 952a6002
	sll %o4,4,%o4	! f0095b14 992b2004
	add %o4,%o2,%o4	! f0095b18 9803000a
	lda [%o4+%g0]32,%o4	! f0095b1c d8830400
	and %o4,3,%o4	! f0095b20 980b2003
	subcc %o4,1,%g0	! f0095b24 80a32001
	or %g0,512,%o4	! f0095b28 98102200
	bne Lf0095b38	! f0095b2c 12800003
	lda [%o4+%g0]4,%o2	! f0095b30 d4830080
	sta %o1,[%o4+%g0]4	! f0095b34 d2a30080
Lf0095b38:
	sta %g0,[%o0+%g0]3	! f0095b38 c0a20060
	sta %o2,[%o4+%g0]4	! f0095b3c d4a30080
	wr %o5,%g0,%psr	! f0095b40 818b4000
	nop	! f0095b44 01000000
	jmpl %o7+8,%g0	! f0095b48 81c3e008
	nop	! f0095b4c 01000000
_srmmu_mmu_flushrgn:
	ba Lf0095b64	! f0095b50 10800005
	or %o0,512,%o0	! f0095b54 90122200
_srmmu_mmu_flushseg:
	ba Lf0095b64	! f0095b58 10800003
	or %o0,256,%o0	! f0095b5c 90122100
_srmmu_mmu_flushpage:
	or %o0,0,%o0	! f0095b60 90122000
Lf0095b64:
	sta %g0,[%o0+%g0]3	! f0095b64 c0a20060
	jmpl %o7+8,%g0	! f0095b68 81c3e008
	nop	! f0095b6c 01000000
_srmmu_mmu_flushpagectx:
	or %o0,0,%o0	! f0095b70 90122000
	rd %psr,%o5	! f0095b74 9b480000
	andn %o5,32,%o4	! f0095b78 982b6020
	wr %o4,%g0,%psr	! f0095b7c 818b0000
	nop	! f0095b80 01000000
	nop	! f0095b84 01000000
	or %g0,256,%o4	! f0095b88 98102100
	lda [%o4+%g0]4,%o4	! f0095b8c d8830080
	sll %o1,2,%o2	! f0095b90 952a6002
	sll %o4,4,%o4	! f0095b94 992b2004
	add %o4,%o2,%o4	! f0095b98 9803000a
	lda [%o4+%g0]32,%o4	! f0095b9c d8830400
	and %o4,3,%o4	! f0095ba0 980b2003
	subcc %o4,1,%g0	! f0095ba4 80a32001
	or %g0,512,%o4	! f0095ba8 98102200
	bne Lf0095bb8	! f0095bac 12800003
	lda [%o4+%g0]4,%o2	! f0095bb0 d4830080
	sta %o1,[%o4+%g0]4	! f0095bb4 d2a30080
Lf0095bb8:
	sta %g0,[%o0+%g0]3	! f0095bb8 c0a20060
	sta %o2,[%o4+%g0]4	! f0095bbc d4a30080
	wr %o5,%g0,%psr	! f0095bc0 818b4000
	nop	! f0095bc4 01000000
	jmpl %o7+8,%g0	! f0095bc8 81c3e008
	nop	! f0095bcc 01000000
_srmmu_mmu_getsyncflt:
	or %g0,1024,%g7	! f0095bd0 8e102400
	lda [%g7+%g0]4,%g7	! f0095bd4 ce81c080
	or %g0,768,%g6	! f0095bd8 8c102300
	jmpl %o7+8,%g0	! f0095bdc 81c3e008
	lda [%g6+%g0]4,%g6	! f0095be0 cc818080
_srmmu_mmu_getasyncflt:
	or %g0,1536,%o1	! f0095be4 92102600
	lda [%o1+%g0]4,%o1	! f0095be8 d2824080
	st %o1,[%o0+4]	! f0095bec d2222004
	or %g0,1280,%o1	! f0095bf0 92102500
	lda [%o1+%g0]4,%o1	! f0095bf4 d2824080
	st %o1,[%o0+%g0]	! f0095bf8 d2220000
	or %g0,-1,%o1	! f0095bfc 92103fff
	jmpl %o7+8,%g0	! f0095c00 81c3e008
	st %o1,[%o0+8]	! f0095c04 d2222008
_srmmu_mmu_chk_wdreset:
	or %g0,1792,%o1	! f0095c08 92102700
	lda [%o1+%g0]4,%o0	! f0095c0c d0824080
	jmpl %o7+8,%g0	! f0095c10 81c3e008
	and %o0,4,%o0	! f0095c14 900a2004
_srmmu_mmu_sys_ovf:
	or %g0,768,%g1	! f0095c18 82102300
	lda [%g1+%g0]4,%g0	! f0095c1c c0804080
	or %g0,0,%g2	! f0095c20 84102000
	lda [%g2+%g0]4,%g1	! f0095c24 c2808080
	or %g1,2,%g1	! f0095c28 82106002
	sta %g1,[%g2+%g0]4	! f0095c2c c2a08080
	std %l0,[%sp+0]	! f0095c30 e03ba000
	std %l2,[%sp+8]	! f0095c34 e43ba008
	std %l4,[%sp+16]	! f0095c38 e83ba010
	std %l6,[%sp+24]	! f0095c3c ec3ba018
	std %i0,[%sp+32]	! f0095c40 f03ba020
	std %i2,[%sp+40]	! f0095c44 f43ba028
	std %i4,[%sp+48]	! f0095c48 f83ba030
	std %fp,[%sp+56]	! f0095c4c fc3ba038
	andn %g1,2,%g1	! f0095c50 82286002
	sta %g1,[%g2+%g0]4	! f0095c54 c2a08080
	or %g0,1024,%g2	! f0095c58 84102400
	lda [%g2+%g0]4,%g2	! f0095c5c c4808080
	or %g0,768,%g1	! f0095c60 82102300
	lda [%g1+%g0]4,%g1	! f0095c64 c2804080
	ba,a st_chk_flt	! f0095c68 30bdb5f3
_srmmu_mmu_sys_unf:
	or %g0,768,%g1	! f0095c6c 82102300
	lda [%g1+%g0]4,%g0	! f0095c70 c0804080
	or %g0,0,%g2	! f0095c74 84102000
	lda [%g2+%g0]4,%g1	! f0095c78 c2808080
	or %g1,2,%g1	! f0095c7c 82106002
	sta %g1,[%g2+%g0]4	! f0095c80 c2a08080
	restore %g0,%g0,%g0	! f0095c84 81e80000
	ldd [%sp+0],%l0	! f0095c88 e01ba000
	ldd [%sp+8],%l2	! f0095c8c e41ba008
	ldd [%sp+16],%l4	! f0095c90 e81ba010
	ldd [%sp+24],%l6	! f0095c94 ec1ba018
	ldd [%sp+32],%i0	! f0095c98 f01ba020
	ldd [%sp+40],%i2	! f0095c9c f41ba028
	ldd [%sp+48],%i4	! f0095ca0 f81ba030
	ldd [%sp+56],%fp	! f0095ca4 fc1ba038
	save %g0,%g0,%g0	! f0095ca8 81e00000
	andn %g1,2,%g1	! f0095cac 82286002
	sta %g1,[%g2+%g0]4	! f0095cb0 c2a08080
	or %g0,1024,%g2	! f0095cb4 84102400
	lda [%g2+%g0]4,%g2	! f0095cb8 c4808080
	or %g0,768,%g1	! f0095cbc 82102300
	lda [%g1+%g0]4,%g1	! f0095cc0 c2804080
	ba,a sr_chk_flt	! f0095cc4 30bdb647
_srmmu_mmu_wo:
	or %g0,768,%g1	! f0095cc8 82102300
	lda [%g1+%g0]4,%g0	! f0095ccc c0804080
	or %g0,0,%g2	! f0095cd0 84102000
	lda [%g2+%g0]4,%g1	! f0095cd4 c2808080
	or %g1,2,%g1	! f0095cd8 82106002
	sta %g1,[%g2+%g0]4	! f0095cdc c2a08080
	std %l0,[%sp+0]	! f0095ce0 e03ba000
	std %l2,[%sp+8]	! f0095ce4 e43ba008
	std %l4,[%sp+16]	! f0095ce8 e83ba010
	std %l6,[%sp+24]	! f0095cec ec3ba018
	std %i0,[%sp+32]	! f0095cf0 f03ba020
	std %i2,[%sp+40]	! f0095cf4 f43ba028
	std %i4,[%sp+48]	! f0095cf8 f83ba030
	std %fp,[%sp+56]	! f0095cfc fc3ba038
	andn %g1,2,%g1	! f0095d00 82286002
	sta %g1,[%g2+%g0]4	! f0095d04 c2a08080
	or %g0,1024,%g2	! f0095d08 84102400
	lda [%g2+%g0]4,%g2	! f0095d0c c4808080
	or %g0,768,%g1	! f0095d10 82102300
	lda [%g1+%g0]4,%g1	! f0095d14 c2804080
	ba,a Lf00968b8	! f0095d18 308002e8
_srmmu_mmu_wu:
	or %g0,768,%l5	! f0095d1c aa102300
	lda [%l5+%g0]4,%g0	! f0095d20 c0854080
	or %g0,0,%l5	! f0095d24 aa102000
	lda [%l5+%g0]4,%l4	! f0095d28 e8854080
	or %l4,2,%l4	! f0095d2c a8152002
	sta %l4,[%l5+%g0]4	! f0095d30 e8a54080
	ldd [%sp+0],%l0	! f0095d34 e01ba000
	ldd [%sp+8],%l2	! f0095d38 e41ba008
	ldd [%sp+16],%l4	! f0095d3c e81ba010
	ldd [%sp+24],%l6	! f0095d40 ec1ba018
	ldd [%sp+32],%i0	! f0095d44 f01ba020
	ldd [%sp+40],%i2	! f0095d48 f41ba028
	ldd [%sp+48],%i4	! f0095d4c f81ba030
	ldd [%sp+56],%fp	! f0095d50 fc1ba038
	save %g0,%g0,%g0	! f0095d54 81e00000
	save %g0,%g0,%g0	! f0095d58 81e00000
	or %g0,0,%l5	! f0095d5c aa102000
	lda [%l5+%g0]4,%l4	! f0095d60 e8854080
	andn %l4,2,%l4	! f0095d64 a82d2002
	sta %l4,[%l5+%g0]4	! f0095d68 e8a54080
	or %g0,1024,%l5	! f0095d6c aa102400
	lda [%l5+%g0]4,%l5	! f0095d70 ea854080
	or %g0,768,%l4	! f0095d74 a8102300
	lda [%l4+%g0]4,%l4	! f0095d78 e8850080
	ba Lf00975e4	! f0095d7c 1080061a
	nop	! f0095d80 01000000
_swift_vac_init_asm:
	sethi %hi(0x4000),%o1	! f0095d84 13000010
Lf0095d88:
	subcc %o1,16,%o1	! f0095d88 92a26010
	sta %g0,[%o1+%g0]12	! f0095d8c c0a24180
	bne Lf0095d88	! f0095d90 12bffffe
	sta %g0,[%o1+%g0]14	! f0095d94 c0a241c0
	jmpl %o7+8,%g0	! f0095d98 81c3e008
	nop	! f0095d9c 01000000
_swift_cache_on:
	sethi %hi(_use_ic),%o3	! f0095da0 173c0464
	ld [%o3+%lo(_use_ic)],%o3	! f0095da4 d602e2e0
	orcc %o3,%g0,%g0	! f0095da8 8092c000
	be Lf0095db8	! f0095dac 02800003
	or %g0,%g0,%o2	! f0095db0 94100000
	or %o2,512,%o2	! f0095db4 9412a200
Lf0095db8:
	sethi %hi(_use_dc),%o3	! f0095db8 173c0464
	ld [%o3+%lo(_use_dc)],%o3	! f0095dbc d602e2e4
	orcc %o3,%g0,%g0	! f0095dc0 8092c000
	be Lf0095dd0	! f0095dc4 02800003
	nop	! f0095dc8 01000000
	or %o2,256,%o2	! f0095dcc 9412a100
Lf0095dd0:
	or %g0,0,%o0	! f0095dd0 90102000
	lda [%o0+%g0]4,%o1	! f0095dd4 d2820080
	andn %o1,768,%o1	! f0095dd8 922a6300
	or %o1,%o2,%o1	! f0095ddc 9212400a
	jmpl %o7+8,%g0	! f0095de0 81c3e008
	sta %o1,[%o0+%g0]4	! f0095de4 d2a20080
_swift_vac_flushall:
	sethi %hi(0x4000),%o1	! f0095de8 13000010
Lf0095dec:
	subcc %o1,16,%o1	! f0095dec 92a26010
	sta %g0,[%o1+%g0]12	! f0095df0 c0a24180
	bne Lf0095dec	! f0095df4 12bffffe
	sta %g0,[%o1+%g0]14	! f0095df8 c0a241c0
	jmpl %o7+8,%g0	! f0095dfc 81c3e008
	nop	! f0095e00 01000000
_swift_vac_flush:
	and %o0,15,%g5	! f0095e04 8a0a200f
	sub %o0,%g5,%o0	! f0095e08 90220005
	add %o1,%g5,%o1	! f0095e0c 92024005
Lf0095e10:
	subcc %o1,16,%o1	! f0095e10 92a26010
	sta %g0,[%o0+%g0]16	! f0095e14 c0a20200
	bcc Lf0095e10	! f0095e18 1abffffe
	add %o0,16,%o0	! f0095e1c 90022010
	jmpl %o7+8,%g0	! f0095e20 81c3e008
	nop	! f0095e24 01000000
_swift_vac_usrflush:
	or %g0,2048,%o1	! f0095e28 92102800
	or %g0,%g0,%o0	! f0095e2c 90100000
	add %o0,%o1,%o2	! f0095e30 94020009
	add %o2,%o1,%o3	! f0095e34 96028009
	add %o3,%o1,%o4	! f0095e38 9802c009
	add %o4,%o1,%o5	! f0095e3c 9a030009
	add %o5,16,%o5	! f0095e40 9a036010
	add %o5,%o1,%g3	! f0095e44 86034009
	add %g3,%o1,%g4	! f0095e48 8800c009
	add %g4,%o1,%g5	! f0095e4c 8a010009
Lf0095e50:
	subcc %o1,32,%o1	! f0095e50 92a26020
	sta %g0,[%o0+%g0]20	! f0095e54 c0a20280
	sta %g0,[%o0+%o2]20	! f0095e58 c0a2028a
	sta %g0,[%o0+%o3]20	! f0095e5c c0a2028b
	sta %g0,[%o0+%o4]20	! f0095e60 c0a2028c
	sta %g0,[%o0+%o5]20	! f0095e64 c0a2028d
	sta %g0,[%o0+%g3]20	! f0095e68 c0a20283
	sta %g0,[%o0+%g4]20	! f0095e6c c0a20284
	sta %g0,[%o0+%g5]20	! f0095e70 c0a20285
	bne Lf0095e50	! f0095e74 12bffff7
	add %o0,32,%o0	! f0095e78 90022020
	jmpl %o7+8,%g0	! f0095e7c 81c3e008
	nop	! f0095e80 01000000
_swift_vac_ctxflush:
	rd %psr,%g2	! f0095e84 85480000
	andn %g2,32,%g5	! f0095e88 8a28a020
	wr %g5,%g0,%psr	! f0095e8c 81894000
	nop	! f0095e90 01000000
	nop	! f0095e94 01000000
	or %g0,256,%g5	! f0095e98 8a102100
	lda [%g5+%g0]4,%g5	! f0095e9c ca814080
	sll %o2,2,%g1	! f0095ea0 832aa002
	sll %g5,4,%g5	! f0095ea4 8b296004
	add %g5,%g1,%g5	! f0095ea8 8a014001
	lda [%g5+%g0]32,%g5	! f0095eac ca814400
	and %g5,3,%g5	! f0095eb0 8a096003
	subcc %g5,1,%g0	! f0095eb4 80a16001
	or %g0,512,%g5	! f0095eb8 8a102200
	bne Lf0095ec8	! f0095ebc 12800003
	lda [%g5+%g0]4,%g1	! f0095ec0 c2814080
	sta %o2,[%g5+%g0]4	! f0095ec4 d4a14080
Lf0095ec8:
	or %g0,2048,%o1	! f0095ec8 92102800
	or %g0,%g0,%o0	! f0095ecc 90100000
	add %o0,%o1,%o2	! f0095ed0 94020009
	add %o2,%o1,%o3	! f0095ed4 96028009
	add %o3,%o1,%o4	! f0095ed8 9802c009
	add %o4,%o1,%o5	! f0095edc 9a030009
	add %o5,16,%o5	! f0095ee0 9a036010
	add %o5,%o1,%g3	! f0095ee4 86034009
	add %g3,%o1,%g4	! f0095ee8 8800c009
	add %g4,%o1,%g5	! f0095eec 8a010009
Lf0095ef0:
	subcc %o1,32,%o1	! f0095ef0 92a26020
	sta %g0,[%o0+%g0]19	! f0095ef4 c0a20260
	sta %g0,[%o0+%o2]19	! f0095ef8 c0a2026a
	sta %g0,[%o0+%o3]19	! f0095efc c0a2026b
	sta %g0,[%o0+%o4]19	! f0095f00 c0a2026c
	sta %g0,[%o0+%o5]19	! f0095f04 c0a2026d
	sta %g0,[%o0+%g3]19	! f0095f08 c0a20263
	sta %g0,[%o0+%g4]19	! f0095f0c c0a20264
	sta %g0,[%o0+%g5]19	! f0095f10 c0a20265
	bne Lf0095ef0	! f0095f14 12bffff7
	add %o0,32,%o0	! f0095f18 90022020
	or %g0,512,%g5	! f0095f1c 8a102200
	sta %g1,[%g5+%g0]4	! f0095f20 c2a14080
	wr %g2,%g0,%psr	! f0095f24 81888000
	nop	! f0095f28 01000000
	nop	! f0095f2c 01000000
	jmpl %o7+8,%g0	! f0095f30 81c3e008
	nop	! f0095f34 01000000
_swift_vac_rgnflush:
	rd %psr,%g2	! f0095f38 85480000
	andn %g2,32,%g5	! f0095f3c 8a28a020
	wr %g5,%g0,%psr	! f0095f40 81894000
	nop	! f0095f44 01000000
	nop	! f0095f48 01000000
	or %g0,256,%g5	! f0095f4c 8a102100
	lda [%g5+%g0]4,%g5	! f0095f50 ca814080
	sll %o2,2,%g1	! f0095f54 832aa002
	sll %g5,4,%g5	! f0095f58 8b296004
	add %g5,%g1,%g5	! f0095f5c 8a014001
	lda [%g5+%g0]32,%g5	! f0095f60 ca814400
	and %g5,3,%g5	! f0095f64 8a096003
	subcc %g5,1,%g0	! f0095f68 80a16001
	or %g0,512,%g5	! f0095f6c 8a102200
	bne Lf0095f7c	! f0095f70 12800003
	lda [%g5+%g0]4,%g1	! f0095f74 c2814080
	sta %o2,[%g5+%g0]4	! f0095f78 d4a14080
Lf0095f7c:
	or %g0,2048,%o1	! f0095f7c 92102800
	or %g0,%o1,%o2	! f0095f80 94100009
	add %o2,%o1,%o3	! f0095f84 96028009
	add %o3,%o1,%o4	! f0095f88 9802c009
	add %o4,%o1,%o5	! f0095f8c 9a030009
	add %o5,16,%o5	! f0095f90 9a036010
	add %o5,%o1,%g3	! f0095f94 86034009
	add %g3,%o1,%g4	! f0095f98 8800c009
	add %g4,%o1,%g5	! f0095f9c 8a010009
Lf0095fa0:
	subcc %o1,32,%o1	! f0095fa0 92a26020
	sta %g0,[%o0+%g0]18	! f0095fa4 c0a20240
	sta %g0,[%o0+%o2]18	! f0095fa8 c0a2024a
	sta %g0,[%o0+%o3]18	! f0095fac c0a2024b
	sta %g0,[%o0+%o4]18	! f0095fb0 c0a2024c
	sta %g0,[%o0+%o5]18	! f0095fb4 c0a2024d
	sta %g0,[%o0+%g3]18	! f0095fb8 c0a20243
	sta %g0,[%o0+%g4]18	! f0095fbc c0a20244
	sta %g0,[%o0+%g5]18	! f0095fc0 c0a20245
	bne Lf0095fa0	! f0095fc4 12bffff7
	add %o0,32,%o0	! f0095fc8 90022020
	or %g0,512,%g5	! f0095fcc 8a102200
	sta %g1,[%g5+%g0]4	! f0095fd0 c2a14080
	wr %g2,%g0,%psr	! f0095fd4 81888000
	nop	! f0095fd8 01000000
	nop	! f0095fdc 01000000
	jmpl %o7+8,%g0	! f0095fe0 81c3e008
	nop	! f0095fe4 01000000
_swift_vac_segflush:
	rd %psr,%g2	! f0095fe8 85480000
	andn %g2,32,%g5	! f0095fec 8a28a020
	wr %g5,%g0,%psr	! f0095ff0 81894000
	nop	! f0095ff4 01000000
	nop	! f0095ff8 01000000
	or %g0,256,%g5	! f0095ffc 8a102100
	lda [%g5+%g0]4,%g5	! f0096000 ca814080
	sll %o2,2,%g1	! f0096004 832aa002
	sll %g5,4,%g5	! f0096008 8b296004
	add %g5,%g1,%g5	! f009600c 8a014001
	lda [%g5+%g0]32,%g5	! f0096010 ca814400
	and %g5,3,%g5	! f0096014 8a096003
	subcc %g5,1,%g0	! f0096018 80a16001
	or %g0,512,%g5	! f009601c 8a102200
	bne Lf009602c	! f0096020 12800003
	lda [%g5+%g0]4,%g1	! f0096024 c2814080
	sta %o2,[%g5+%g0]4	! f0096028 d4a14080
Lf009602c:
	or %g0,2048,%o1	! f009602c 92102800
	or %g0,%o1,%o2	! f0096030 94100009
	add %o2,%o1,%o3	! f0096034 96028009
	add %o3,%o1,%o4	! f0096038 9802c009
	add %o4,%o1,%o5	! f009603c 9a030009
	add %o5,16,%o5	! f0096040 9a036010
	add %o5,%o1,%g3	! f0096044 86034009
	add %g3,%o1,%g4	! f0096048 8800c009
	add %g4,%o1,%g5	! f009604c 8a010009
Lf0096050:
	subcc %o1,32,%o1	! f0096050 92a26020
	sta %g0,[%o0+%g0]17	! f0096054 c0a20220
	sta %g0,[%o0+%o2]17	! f0096058 c0a2022a
	sta %g0,[%o0+%o3]17	! f009605c c0a2022b
	sta %g0,[%o0+%o4]17	! f0096060 c0a2022c
	sta %g0,[%o0+%o5]17	! f0096064 c0a2022d
	sta %g0,[%o0+%g3]17	! f0096068 c0a20223
	sta %g0,[%o0+%g4]17	! f009606c c0a20224
	sta %g0,[%o0+%g5]17	! f0096070 c0a20225
	bne Lf0096050	! f0096074 12bffff7
	add %o0,32,%o0	! f0096078 90022020
	or %g0,512,%g5	! f009607c 8a102200
	sta %g1,[%g5+%g0]4	! f0096080 c2a14080
	wr %g2,%g0,%psr	! f0096084 81888000
	nop	! f0096088 01000000
	nop	! f009608c 01000000
	jmpl %o7+8,%g0	! f0096090 81c3e008
	nop	! f0096094 01000000
_swift_vac_pageflush:
	or %g0,512,%o1	! f0096098 92102200
	or %g0,%o1,%o2	! f009609c 94100009
	add %o2,%o1,%o3	! f00960a0 96028009
	add %o3,%o1,%o4	! f00960a4 9802c009
	add %o4,%o1,%o5	! f00960a8 9a030009
	add %o5,%o1,%g3	! f00960ac 86034009
	add %g3,%o1,%g4	! f00960b0 8800c009
	add %g4,%o1,%g5	! f00960b4 8a010009
Lf00960b8:
	subcc %o1,16,%o1	! f00960b8 92a26010
	sta %g0,[%o0+%g0]16	! f00960bc c0a20200
	sta %g0,[%o0+%o2]16	! f00960c0 c0a2020a
	sta %g0,[%o0+%o3]16	! f00960c4 c0a2020b
	sta %g0,[%o0+%o4]16	! f00960c8 c0a2020c
	sta %g0,[%o0+%o5]16	! f00960cc c0a2020d
	sta %g0,[%o0+%g3]16	! f00960d0 c0a20203
	sta %g0,[%o0+%g4]16	! f00960d4 c0a20204
	sta %g0,[%o0+%g5]16	! f00960d8 c0a20205
	bne Lf00960b8	! f00960dc 12bffff7
	add %o0,16,%o0	! f00960e0 90022010
	jmpl %o7+8,%g0	! f00960e4 81c3e008
	nop	! f00960e8 01000000
_swift_vac_pagectxflush:
	rd %psr,%g2	! f00960ec 85480000
	andn %g2,32,%g5	! f00960f0 8a28a020
	wr %g5,%g0,%psr	! f00960f4 81894000
	nop	! f00960f8 01000000
	nop	! f00960fc 01000000
	or %g0,256,%g5	! f0096100 8a102100
	lda [%g5+%g0]4,%g5	! f0096104 ca814080
	sll %o2,2,%g1	! f0096108 832aa002
	sll %g5,4,%g5	! f009610c 8b296004
	add %g5,%g1,%g5	! f0096110 8a014001
	lda [%g5+%g0]32,%g5	! f0096114 ca814400
	and %g5,3,%g5	! f0096118 8a096003
	subcc %g5,1,%g0	! f009611c 80a16001
	or %g0,512,%g5	! f0096120 8a102200
	bne Lf0096130	! f0096124 12800003
	lda [%g5+%g0]4,%g1	! f0096128 c2814080
	sta %o2,[%g5+%g0]4	! f009612c d4a14080
Lf0096130:
	or %g0,512,%o1	! f0096130 92102200
	or %g0,%o1,%o2	! f0096134 94100009
	add %o2,%o1,%o3	! f0096138 96028009
	add %o3,%o1,%o4	! f009613c 9802c009
	add %o4,%o1,%o5	! f0096140 9a030009
	add %o5,%o1,%g3	! f0096144 86034009
	add %g3,%o1,%g4	! f0096148 8800c009
	add %g4,%o1,%g5	! f009614c 8a010009
Lf0096150:
	subcc %o1,16,%o1	! f0096150 92a26010
	sta %g0,[%o0+%g0]16	! f0096154 c0a20200
	sta %g0,[%o0+%o2]16	! f0096158 c0a2020a
	sta %g0,[%o0+%o3]16	! f009615c c0a2020b
	sta %g0,[%o0+%o4]16	! f0096160 c0a2020c
	sta %g0,[%o0+%o5]16	! f0096164 c0a2020d
	sta %g0,[%o0+%g3]16	! f0096168 c0a20203
	sta %g0,[%o0+%g4]16	! f009616c c0a20204
	sta %g0,[%o0+%g5]16	! f0096170 c0a20205
	bne Lf0096150	! f0096174 12bffff7
	add %o0,16,%o0	! f0096178 90022010
	or %g0,512,%g5	! f009617c 8a102200
	sta %g1,[%g5+%g0]4	! f0096180 c2a14080
	wr %g2,%g0,%psr	! f0096184 81888000
	nop	! f0096188 01000000
	nop	! f009618c 01000000
	jmpl %o7+8,%g0	! f0096190 81c3e008
	nop	! f0096194 01000000
_swift_mmu_getsyncflt:
	or %g0,%l1,%g7	! f0096198 8e100011
	and %l4,15,%g6	! f009619c 8c0d200f
	subcc %g6,1,%g0	! f00961a0 80a1a001
	be Lf00961b4	! f00961a4 02800004
	nop	! f00961a8 01000000
	or %g0,1024,%g7	! f00961ac 8e102400
	lda [%g7+%g0]4,%g7	! f00961b0 ce81c080
Lf00961b4:
	or %g0,768,%g6	! f00961b4 8c102300
	jmpl %o7+8,%g0	! f00961b8 81c3e008
	lda [%g6+%g0]4,%g6	! f00961bc cc818080
_swift_mmu_chk_wdreset:
	sethi %hi(0x71f00000),%o1	! f00961c0 131c7c00
	lda [%o1+%g0]32,%o0	! f00961c4 d0824400
	jmpl %o7+8,%g0	! f00961c8 81c3e008
	and %o0,16,%o0	! f00961cc 900a2010
_swift_mmu_getasyncflt:
	sub %g0,1,%o1	! f00961d0 92202001
	jmpl %o7+8,%g0	! f00961d4 81c3e008
	st %o1,[%o0+%g0]	! f00961d8 d2220000
_swift_pte_rmw:
	rd %psr,%g2	! f00961dc 85480000
	andn %g2,32,%g1	! f00961e0 8228a020
	wr %g1,%g0,%psr	! f00961e4 81884000
	nop	! f00961e8 01000000
	nop	! f00961ec 01000000
	nop	! f00961f0 01000000
	ld [%o0+%g0],%o5	! f00961f4 da020000
	andn %o5,%o1,%o5	! f00961f8 9a2b4009
	or %o5,%o2,%o5	! f00961fc 9a13400a
	swap [%o0+%g0],%o5	! f0096200 da7a0000
	wr %g2,%g0,%psr	! f0096204 81888000
	nop	! f0096208 01000000
	nop	! f009620c 01000000
	nop	! f0096210 01000000
	jmpl %o7+8,%g0	! f0096214 81c3e008
	or %g0,%o5,%o0	! f0096218 9010000d
_swift_getversion:
	sethi %hi(0x10003000),%o1	! f009621c 1304000c
	or %o1,24,%o1	! f0096220 92126018
	jmpl %o7+8,%g0	! f0096224 81c3e008
	lda [%o1+%g0]32,%o0	! f0096228 d0824400
_vik_mmu_getasyncflt:
	or %g0,1024,%o1	! f009622c 92102400
	lda [%o1+%g0]4,%o1	! f0096230 d2824080
	st %o1,[%o0+4]	! f0096234 d2222004
	or %g0,768,%o1	! f0096238 92102300
	lda [%o1+%g0]4,%o1	! f009623c d2824080
	st %o1,[%o0+%g0]	! f0096240 d2220000
	sethi %hi(_mod_info),%o1	! f0096244 133c044a
	ld [%o1+%lo(_mod_info)],%o1	! f0096248 d2026264
	subcc %o1,64,%g0	! f009624c 80a26040
	be Lf0096278	! f0096250 0280000a
	or %g0,-1,%o4	! f0096254 98103fff
	sethi %hi(0x1c00c00),%o1	! f0096258 13007003
	or %o1,512,%o1	! f009625c 92126200
	ldda [%o1+%g0]2,%o2	! f0096260 d49a4040
	st %o2,[%o0+12]	! f0096264 d422200c
	or %g0,%o3,%o4	! f0096268 9810000b
	sub %g0,1,%o2	! f009626c 94202001
	sub %g0,1,%o3	! f0096270 96202001
	stda %o2,[%o1+%g0]2	! f0096274 d4ba4040
Lf0096278:
	jmpl %o7+8,%g0	! f0096278 81c3e008
	st %o4,[%o0+8]	! f009627c d8222008
_vik_mmu_chk_wdreset:
	or %g0,768,%o0	! f0096280 90102300
	lda [%o0+%g0]4,%o0	! f0096284 d0820080
	sethi %hi(0x20000),%o1	! f0096288 13000080
	jmpl %o7+8,%g0	! f009628c 81c3e008
	and %o0,%o1,%o0	! f0096290 900a0009
_probe_pte_0:
	or %g0,4095,%o1	! f0096294 92102fff
	andn %o0,%o1,%o0	! f0096298 902a0009
	jmpl %o7+8,%g0	! f009629c 81c3e008
	lda [%o0+%g0]3,%o0	! f00962a0 d0820060
_probe_1:
	or %g0,4095,%o1	! f00962a4 92102fff
	andn %o0,%o1,%o0	! f00962a8 902a0009
	or %g0,256,%o1	! f00962ac 92102100
	or %o0,%o1,%o0	! f00962b0 90120009
	jmpl %o7+8,%g0	! f00962b4 81c3e008
	lda [%o0+%g0]3,%o0	! f00962b8 d0820060
_probe_2:
	or %g0,4095,%o1	! f00962bc 92102fff
	andn %o0,%o1,%o0	! f00962c0 902a0009
	or %g0,512,%o1	! f00962c4 92102200
	or %o0,%o1,%o0	! f00962c8 90120009
	jmpl %o7+8,%g0	! f00962cc 81c3e008
	lda [%o0+%g0]3,%o0	! f00962d0 d0820060
_probe_3:
	or %g0,4095,%o1	! f00962d4 92102fff
	andn %o0,%o1,%o0	! f00962d8 902a0009
	or %g0,768,%o1	! f00962dc 92102300
	or %o0,%o1,%o0	! f00962e0 90120009
	jmpl %o7+8,%g0	! f00962e4 81c3e008
	lda [%o0+%g0]3,%o0	! f00962e8 d0820060
_bpt_reg:
	lda [%g0+%g0]76,%o2	! f00962ec d4800980
	or %o0,%o2,%o0	! f00962f0 9012000a
	andn %o0,%o1,%o0	! f00962f4 902a0009
	jmpl %o7+8,%g0	! f00962f8 81c3e008
	sta %o0,[%g0+%g0]76	! f00962fc d0a00980
_vik_pte_rmw:
	rd %psr,%g2	! f0096300 85480000
	andn %g2,32,%g1	! f0096304 8228a020
	wr %g1,%g0,%psr	! f0096308 81884000
	nop	! f009630c 01000000
	nop	! f0096310 01000000
	nop	! f0096314 01000000
	ld [%o0+%g0],%o5	! f0096318 da020000
	andn %o5,%o1,%o5	! f009631c 9a2b4009
	or %o5,%o2,%o5	! f0096320 9a13400a
	swap [%o0+%g0],%o5	! f0096324 da7a0000
	wr %g2,%g0,%psr	! f0096328 81888000
	nop	! f009632c 01000000
	jmpl %o7+8,%g0	! f0096330 81c3e008
	or %g0,%o5,%o0	! f0096334 9010000d
_vik_vac_init_asm:
	or %g0,0,%o5	! f0096338 9a102000
	lda [%o5+%g0]4,%o4	! f009633c d8834080
	andn %o4,%o0,%o4	! f0096340 982b0008
	or %o4,%o1,%o4	! f0096344 98130009
	sta %o4,[%o5+%g0]4	! f0096348 d8a34080
	jmpl %o7+8,%g0	! f009634c 81c3e008
	nop	! f0096350 01000000
_vik_mxcc_init_asm:
	sethi %hi(0x1c00c00),%o4	! f0096354 19007003
	or %o4,512,%o4	! f0096358 98132200
	sub %g0,1,%o2	! f009635c 94202001
	sub %g0,1,%o3	! f0096360 96202001
	stda %o2,[%o4+%g0]2	! f0096364 d4bb0040
	sethi %hi(0x1c00800),%o4	! f0096368 19007002
	or %o4,516,%o4	! f009636c 98132204
	lda [%o4+%g0]2,%o5	! f0096370 da830040
	andn %o5,%o0,%o5	! f0096374 9a2b4008
	or %o5,%o1,%o5	! f0096378 9a134009
	sta %o5,[%o4+%g0]2	! f009637c daa30040
	jmpl %o7+8,%g0	! f0096380 81c3e008
	nop	! f0096384 01000000
_vik_cache_on:
	sethi %hi(0x4400),%o2	! f0096388 15000011
	or %o2,768,%o2	! f009638c 9412a300
	or %g0,0,%o0	! f0096390 90102000
	lda [%o0+%g0]4,%o1	! f0096394 d2820080
	andcc %o1,2048,%g0	! f0096398 808a6800
	bne Lf00963ac	! f009639c 12800004
	nop	! f00963a0 01000000
	sethi %hi(0x54400),%o2	! f00963a4 15000151
	or %o2,768,%o2	! f00963a8 9412a300
Lf00963ac:
	or %o1,%o2,%o1	! f00963ac 9212400a
	sta %o1,[%o0+%g0]4	! f00963b0 d2a20080
	jmpl %o7+8,%g0	! f00963b4 81c3e008
	nop	! f00963b8 01000000
_mxcc_vac_parity_chk_dis:
	sethi %hi(0x2000),%o3	! f00963bc 17000008
	andcc %o3,%o0,%g0	! f00963c0 808ac008
	bne Lf00963ec	! f00963c4 1280000a
	sethi %hi(0x4000),%o4	! f00963c8 19000010
	andcc %o4,%o0,%g0	! f00963cc 808b0008
	bne Lf00963ec	! f00963d0 12800007
	sethi %hi(0x8000000),%o5	! f00963d4 1b020000
	andcc %o5,%o1,%g0	! f00963d8 808b4009
	bne Lf00963ec	! f00963dc 12800004
	nop	! f00963e0 01000000
	jmpl %o7+8,%g0	! f00963e4 81c3e008
	or %g0,%g0,%o0	! f00963e8 90100000
Lf00963ec:
	sethi %hi(0x1c00800),%o1	! f00963ec 13007002
	or %o1,516,%o1	! f00963f0 92126204
	lda [%o1+%g0]2,%o2	! f00963f4 d4824040
	or %g0,8,%o3	! f00963f8 96102008
	andn %o3,%o2,%o2	! f00963fc 942ac00a
	or %g0,0,%o3	! f0096400 96102000
	lda [%o3+%g0]4,%o4	! f0096404 d882c080
	sethi %hi(0x1000),%o5	! f0096408 1b000004
	andn %o5,%o4,%o4	! f009640c 982b400c
	sta %o2,[%o1+%g0]2	! f0096410 d4a24040
	sta %o4,[%o3+%g0]4	! f0096414 d8a2c080
	jmpl %o7+8,%g0	! f0096418 81c3e008
	or %g0,1,%o0	! f009641c 90102001
_vik_mmu_flushctx:
	or %g0,768,%o0	! f0096420 90102300
	rd %psr,%o5	! f0096424 9b480000
	andn %o5,32,%o4	! f0096428 982b6020
	wr %o4,%g0,%psr	! f009642c 818b0000
	nop	! f0096430 01000000
	nop	! f0096434 01000000
	or %g0,256,%o4	! f0096438 98102100
	lda [%o4+%g0]4,%o4	! f009643c d8830080
	sll %o1,2,%o2	! f0096440 952a6002
	sll %o4,4,%o4	! f0096444 992b2004
	add %o4,%o2,%o4	! f0096448 9803000a
	sethi %hi(0x8000),%o2	! f009644c 15000020
	lda [%g0+%g0]4,%o3	! f0096450 d6800080
	or %o3,%o2,%o2	! f0096454 9412c00a
	sta %o2,[%g0+%g0]4	! f0096458 d4a00080
	lda [%o4+%g0]32,%o4	! f009645c d8830400
	sta %o3,[%g0+%g0]4	! f0096460 d6a00080
	and %o4,3,%o4	! f0096464 980b2003
	subcc %o4,1,%g0	! f0096468 80a32001
	or %g0,512,%o4	! f009646c 98102200
	bne Lf009647c	! f0096470 12800003
	lda [%o4+%g0]4,%o2	! f0096474 d4830080
	sta %o1,[%o4+%g0]4	! f0096478 d2a30080
Lf009647c:
	sta %g0,[%o0+%g0]3	! f009647c c0a20060
	sta %o2,[%o4+%g0]4	! f0096480 d4a30080
	wr %o5,%g0,%psr	! f0096484 818b4000
	nop	! f0096488 01000000
	jmpl %o7+8,%g0	! f009648c 81c3e008
	nop	! f0096490 01000000
_vik_mmu_flushrgn:
	ba Lf00964a8	! f0096494 10800005
	or %o0,512,%o0	! f0096498 90122200
_vik_mmu_flushseg:
	ba Lf00964a8	! f009649c 10800003
	or %o0,256,%o0	! f00964a0 90122100
_vik_mmu_flushpage:
	or %o0,0,%o0	! f00964a4 90122000
Lf00964a8:
	sta %g0,[%o0+%g0]3	! f00964a8 c0a20060
	jmpl %o7+8,%g0	! f00964ac 81c3e008
	nop	! f00964b0 01000000
_vik_mmu_flushpagectx:
	or %o0,0,%o0	! f00964b4 90122000
	rd %psr,%o5	! f00964b8 9b480000
	andn %o5,32,%o4	! f00964bc 982b6020
	wr %o4,%g0,%psr	! f00964c0 818b0000
	nop	! f00964c4 01000000
	nop	! f00964c8 01000000
	or %g0,256,%o4	! f00964cc 98102100
	lda [%o4+%g0]4,%o4	! f00964d0 d8830080
	sll %o1,2,%o2	! f00964d4 952a6002
	sll %o4,4,%o4	! f00964d8 992b2004
	add %o4,%o2,%o4	! f00964dc 9803000a
	sethi %hi(0x8000),%o2	! f00964e0 15000020
	lda [%g0+%g0]4,%o3	! f00964e4 d6800080
	or %o3,%o2,%o2	! f00964e8 9412c00a
	sta %o2,[%g0+%g0]4	! f00964ec d4a00080
	lda [%o4+%g0]32,%o4	! f00964f0 d8830400
	sta %o3,[%g0+%g0]4	! f00964f4 d6a00080
	and %o4,3,%o4	! f00964f8 980b2003
	subcc %o4,1,%g0	! f00964fc 80a32001
	or %g0,512,%o4	! f0096500 98102200
	bne Lf0096510	! f0096504 12800003
	lda [%o4+%g0]4,%o2	! f0096508 d4830080
	sta %o1,[%o4+%g0]4	! f009650c d2a30080
Lf0096510:
	sta %g0,[%o0+%g0]3	! f0096510 c0a20060
	sta %o2,[%o4+%g0]4	! f0096514 d4a30080
	wr %o5,%g0,%psr	! f0096518 818b4000
	nop	! f009651c 01000000
	jmpl %o7+8,%g0	! f0096520 81c3e008
	nop	! f0096524 01000000
_vik_1137125_wa:
	save %sp,-96,%sp	! f0096528 9de3bfa0
	rd %psr,%g1	! f009652c 83480000
	andn %g1,32,%g2	! f0096530 84286020
	wr %g2,%g0,%psr	! f0096534 81888000
	nop	! f0096538 01000000
	nop	! f009653c 01000000
	nop	! f0096540 01000000
	or %g0,%g0,%o0	! f0096544 90100000
	sethi %hi(_scb),%o1	! f0096548 133c0008
	or %o1,%lo(_scb),%o1	! f009654c 92126000
	sethi %hi(0x8000),%o3	! f0096550 17000020
	or %g0,%o1,%o2	! f0096554 94100009
Lf0096558:
	ld [%o2+%g0],%g0	! f0096558 c0028000
	add %o0,32,%o0	! f009655c 90022020
	subcc %o0,%o3,%g0	! f0096560 80a2000b
	ble Lf0096558	! f0096564 04bffffd
	add %o1,%o0,%o2	! f0096568 94024008
	sethi %hi(0x40000000),%i5	! f009656c 3b100000
	or %g0,0,%o0	! f0096570 90102000
	or %g0,14,%o1	! f0096574 9210200e
	sethi %hi(0x80000000),%i4	! f0096578 39200000
	or %g0,0,%i2	! f009657c b4102000
	or %i2,%i5,%l2	! f0096580 a416801d
Lf0096584:
	stda %o0,[%l2+%g0]14	! f0096584 d0bc81c0
	sethi %hi(0x4000000),%i0	! f0096588 31010000
	sethi %hi(0xc000000),%i3	! f009658c 37030000
	or %i0,%i4,%l2	! f0096590 a416001c
Lf0096594:
	or %i2,%l2,%l2	! f0096594 a4168012
	or %g0,0,%o2	! f0096598 94102000
	or %g0,0,%o3	! f009659c 96102000
	stda %o2,[%l2+%g0]14	! f00965a0 d4bc81c0
	or %g0,0,%l3	! f00965a4 a6102000
	or %i2,%i0,%i1	! f00965a8 b2168018
	sll %l3,3,%l2	! f00965ac a52ce003
Lf00965b0:
	or %i1,%l2,%l2	! f00965b0 a4164012
	or %g0,0,%o2	! f00965b4 94102000
	or %g0,0,%o3	! f00965b8 96102000
	stda %o2,[%l2+%g0]15	! f00965bc d4bc81e0
	add %l3,1,%l3	! f00965c0 a604e001
	subcc %l3,3,%g0	! f00965c4 80a4e003
	ble Lf00965b0	! f00965c8 04bffffa
	sll %l3,3,%l2	! f00965cc a52ce003
	sethi %hi(0x4000000),%l2	! f00965d0 25010000
	add %i0,%l2,%i0	! f00965d4 b0060012
	subcc %i0,%i3,%g0	! f00965d8 80a6001b
	ble,a Lf0096594	! f00965dc 24bfffee
	or %i0,%i4,%l2	! f00965e0 a416001c
	add %i2,32,%i2	! f00965e4 b406a020
	subcc %i2,4064,%g0	! f00965e8 80a6afe0
	ble Lf0096584	! f00965ec 04bfffe6
	or %i2,%i5,%l2	! f00965f0 a416801d
	wr %g1,%g0,%psr	! f00965f4 81884000
	nop	! f00965f8 01000000
	nop	! f00965fc 01000000
	nop	! f0096600 01000000
	jmpl %i7+8,%g0	! f0096604 81c7e008
	restore %g0,%g0,%g0	! f0096608 81e80000
_vik_pac_pageflush:
	or %g0,%o0,%o3	! f009660c 96100008
	sethi %hi(_etext),%g1	! f0096610 033c04f6
	or %g1,%lo(_etext),%g1	! f0096614 821061e0
	ld [%g1+%g0],%g1	! f0096618 c2004000
	andn %g1,4095,%g1	! f009661c 82286fff
	or %g0,%g0,%o1	! f0096620 92100000
	or %g0,%g0,%o2	! f0096624 94100000
Lf0096628:
	sethi %hi(0x80000000),%o0	! f0096628 11200000
	sll %o1,5,%o4	! f009662c 992a6005
	or %o4,%o0,%o0	! f0096630 90130008
	sll %o2,26,%o4	! f0096634 992aa01a
	or %o4,%o0,%o0	! f0096638 90130008
	ldda [%o0+%g0]14,%o4	! f009663c d89a01c0
	subcc %o5,%o3,%g0	! f0096640 80a3400b
	bne Lf00966a0	! f0096644 12800017
	nop	! f0096648 01000000
	sethi %hi(0x1000000),%o5	! f009664c 1b004000
	andcc %o5,%o4,%g0	! f0096650 808b400c
	be Lf00966a0	! f0096654 02800013
	nop	! f0096658 01000000
	sethi %hi(0x10000),%o5	! f009665c 1b000040
	andcc %o5,%o4,%g0	! f0096660 808b400c
	be Lf00966a0	! f0096664 0280000f
	nop	! f0096668 01000000
	sll %o2,26,%o4	! f009666c 992aa01a
	xor %o0,%o4,%o0	! f0096670 901a000c
	sll %o1,5,%o4	! f0096674 992a6005
	add %o4,%g1,%o4	! f0096678 98030001
	or %g0,%g0,%o2	! f009667c 94100000
Lf0096680:
	ld [%o4+%g0],%o5	! f0096680 da030000
	sethi %hi(0x1000),%o5	! f0096684 1b000004
	add %o4,%o5,%o4	! f0096688 9803000d
	subcc %o2,7,%g0	! f009668c 80a2a007
	bne,a Lf0096680	! f0096690 32bffffc
	add %o2,1,%o2	! f0096694 9402a001
	ba Lf00966ac	! f0096698 10800005
	nop	! f009669c 01000000
Lf00966a0:
	subcc %o2,3,%g0	! f00966a0 80a2a003
	bne,a Lf0096628	! f00966a4 32bfffe1
	add %o2,1,%o2	! f00966a8 9402a001
Lf00966ac:
	or %g0,%g0,%o2	! f00966ac 94100000
	subcc %o1,127,%g0	! f00966b0 80a2607f
	bne,a Lf0096628	! f00966b4 32bfffdd
	add %o1,1,%o1	! f00966b8 92026001
	jmpl %o7+8,%g0	! f00966bc 81c3e008
	nop	! f00966c0 01000000
_vik_mxcc_pageflush:
	sethi %hi(0x1c00000),%o4	! f00966c4 19007000
	or %o4,256,%o4	! f00966c8 98132100
	sethi %hi(0x1c00000),%o5	! f00966cc 1b007000
	or %o5,512,%o5	! f00966d0 9a136200
	or %g0,16,%o2	! f00966d4 94102010
	sll %o0,12,%o3	! f00966d8 972a200c
Lf00966dc:
	stda %o2,[%o4+%g0]2	! f00966dc d4bb0040
	stda %o2,[%o5+%g0]2	! f00966e0 d4bb4040
	add %o3,32,%o3	! f00966e4 9602e020
	andcc %o3,4095,%g0	! f00966e8 808aefff
	bne Lf00966dc	! f00966ec 12bffffc
	nop	! f00966f0 01000000
	jmpl %o7+8,%g0	! f00966f4 81c3e008
	or %g0,%g0,%o0	! f00966f8 90100000
_ocsum:
	or %g0,%g0,%o3	! f00966fc 96100000
	subcc %o1,31,%g0	! f0096700 80a2601f
	bl,a Lf0096790	! f0096704 26800023
	orcc %o1,%g0,%g0	! f0096708 80924000
	andcc %o0,31,%g0	! f009670c 808a201f
	be Lf0096730	! f0096710 02800008
	nop	! f0096714 01000000
Lf0096718:
	lduh [%o0+%g0],%g2	! f0096718 c4120000
	add %o0,2,%o0	! f009671c 90022002
	add %o3,%g2,%o3	! f0096720 9602c002
	andcc %o0,31,%g0	! f0096724 808a201f
	bne Lf0096718	! f0096728 12bffffc
	sub %o1,1,%o1	! f009672c 92226001
Lf0096730:
	sub %o1,16,%o1	! f0096730 92226010
Lf0096734:
	ldd [%o0+%g0],%g2	! f0096734 c41a0000
	ldd [%o0+8],%o4	! f0096738 d81a2008
	addcc %o3,%g2,%o3	! f009673c 9682c002
	addxcc %o3,%g3,%o3	! f0096740 96c2c003
	ldd [%o0+16],%g2	! f0096744 c41a2010
	addxcc %o3,%o4,%o3	! f0096748 96c2c00c
	addxcc %o3,%o5,%o3	! f009674c 96c2c00d
	ldd [%o0+24],%o4	! f0096750 d81a2018
	addxcc %o3,%g2,%o3	! f0096754 96c2c002
	addxcc %o3,%g3,%o3	! f0096758 96c2c003
	addxcc %o3,%o4,%o3	! f009675c 96c2c00c
	addxcc %o3,%o5,%o3	! f0096760 96c2c00d
	addxcc %o3,0,%o3	! f0096764 96c2e000
	subcc %o1,16,%o1	! f0096768 92a26010
	bge Lf0096734	! f009676c 16bffff2
	add %o0,32,%o0	! f0096770 90022020
	add %o1,16,%o1	! f0096774 92026010
	ba Lf0096790	! f0096778 10800006
	orcc %o1,%g0,%g0	! f009677c 80924000
Lf0096780:
	add %o0,2,%o0	! f0096780 90022002
	addcc %o3,%g2,%o3	! f0096784 9682c002
	addxcc %o3,0,%o3	! f0096788 96c2e000
	subcc %o1,1,%o1	! f009678c 92a26001
Lf0096790:
	bg,a Lf0096780	! f0096790 34bffffc
	lduh [%o0+%g0],%g2	! f0096794 c4120000
	sll %o3,16,%o4	! f0096798 992ae010
	addcc %o4,%o3,%o3	! f009679c 9683000b
	srl %o3,16,%o3	! f00967a0 9732e010
	jmpl %o7+8,%g0	! f00967a4 81c3e008
	addxcc %o3,0,%o0	! f00967a8 90c2e000
window_overflow:
	sethi %hi(_nwindows),%l6	! f00967ac 2d3c000c
	ld [%l6+%lo(_nwindows)],%l6	! f00967b0 ec05a03c
	sub %l6,1,%l6	! f00967b4 ac25a001
	rd %wim,%l3	! f00967b8 a7500000
	or %g0,%g1,%l7	! f00967bc ae100001
	or %g0,%g2,%l5	! f00967c0 aa100002
	srl %l3,1,%g1	! f00967c4 8334e001
	sll %l3,%l6,%l4	! f00967c8 a92cc016
	andcc %l0,64,%g0	! f00967cc 808c2040
	be Lf0096850	! f00967d0 02800020
	or %l4,%g1,%g1	! f00967d4 82150001
	sethi %hi(_active_pcb),%g2	! f00967d8 053c0428
	or %g2,%lo(_active_pcb),%g2	! f00967dc 8410a024
	ld [%g2+%g0],%g2	! f00967e0 c4008000
	ld [%g2+12],%l4	! f00967e4 e800a00c
	orcc %l4,%g0,%g0	! f00967e8 80950000
	bne,a Lf0096840	! f00967ec 32800015
	andn %l4,%g1,%l4	! f00967f0 a82d0001
	save %g0,%g0,%g0	! f00967f4 81e00000
	wr %g1,%g0,%wim	! f00967f8 81904000
	std %l0,[%sp+0]	! f00967fc e03ba000
	std %l2,[%sp+8]	! f0096800 e43ba008
	std %l4,[%sp+16]	! f0096804 e83ba010
	std %l6,[%sp+24]	! f0096808 ec3ba018
	std %i0,[%sp+32]	! f009680c f03ba020
	std %i2,[%sp+40]	! f0096810 f43ba028
	std %i4,[%sp+48]	! f0096814 f83ba030
	std %fp,[%sp+56]	! f0096818 fc3ba038
	restore %g0,%g0,%g0	! f009681c 81e80000
	or %g0,%l5,%g2	! f0096820 84100015
	wr %l0,%g0,%psr	! f0096824 818c0000
	nop	! f0096828 01000000
	nop	! f009682c 01000000
	nop	! f0096830 01000000
	or %g0,%l7,%g1	! f0096834 82100017
	jmpl %l1+%g0,%g0	! f0096838 81c44000
	rett %l2+%g0	! f009683c 81cc8000
Lf0096840:
	sethi %hi(_active_pcb),%g2	! f0096840 053c0428
	or %g2,%lo(_active_pcb),%g2	! f0096844 8410a024
	ld [%g2+%g0],%g2	! f0096848 c4008000
	st %l4,[%g2+12]	! f009684c e820a00c
Lf0096850:
	or %g0,%g3,%l4	! f0096850 a8100003
	save %g0,%g0,%g0	! f0096854 81e00000
	wr %g1,%g0,%wim	! f0096858 81904000
	andcc %sp,7,%g0	! f009685c 808ba007
	be Lf0096894	! f0096860 0280000d
	nop	! f0096864 01000000
	rd %psr,%g1	! f0096868 83480000
	andcc %g1,64,%g0	! f009686c 80886040
	bne Lf00969fc	! f0096870 12800063
	nop	! f0096874 01000000
	restore %g0,%g0,%g0	! f0096878 81e80000
	or %g0,%l4,%g3	! f009687c 86100014
	or %g0,%l5,%g2	! f0096880 84100015
	or %g0,%l7,%g1	! f0096884 82100017
	wr %l3,%g0,%wim	! f0096888 8194c000
	ba _sys_trap	! f009688c 10bdb239
	or %g0,7,%l4	! f0096890 a8102007
Lf0096894:
	sethi %hi(0xf0000000),%g1	! f0096894 033c0000
	subcc %g1,%sp,%g0	! f0096898 80a0400e
	or %g0,142,%g1	! f009689c 8210208e
	bleu Lf00968c4	! f00968a0 08800009
	or %g0,%sp,%g2	! f00968a4 8410000e
	sethi %hi(_v_mmu_wo),%g1	! f00968a8 033c045c
	ld [%g1+%lo(_v_mmu_wo)],%g1	! f00968ac c20062e8
	jmpl %g1+%g0,%g0	! f00968b0 81c04000
	nop	! f00968b4 01000000
wo_chk_flt:
Lf00968b8:
	andcc %g1,2,%g0	! f00968b8 80886002
	be Lf0096a90	! f00968bc 02800075
	nop	! f00968c0 01000000
Lf00968c4:
	rd %psr,%g3	! f00968c4 87480000
	andcc %g3,64,%g0	! f00968c8 8088e040
	bne Lf00969fc	! f00968cc 1280004c
	nop	! f00968d0 01000000
	sethi %hi(_active_pcb),%g3	! f00968d4 073c0428
	or %g3,%lo(_active_pcb),%g3	! f00968d8 8610e024
	ld [%g3+%g0],%g3	! f00968dc c600c000
	st %sp,[%g3+528]	! f00968e0 dc20e210
	std %l0,[%g3+16]	! f00968e4 e038e010
	std %l2,[%g3+24]	! f00968e8 e438e018
	std %l4,[%g3+32]	! f00968ec e838e020
	std %l6,[%g3+40]	! f00968f0 ec38e028
	std %i0,[%g3+48]	! f00968f4 f038e030
	std %i2,[%g3+56]	! f00968f8 f438e038
	std %i4,[%g3+64]	! f00968fc f838e040
	std %fp,[%g3+72]	! f0096900 fc38e048
	restore %g0,%g0,%g0	! f0096904 81e80000
	rd %wim,%g3	! f0096908 87500000
	or %g3,%l3,%g3	! f009690c 8610c013
	xnor %g3,%g0,%g3	! f0096910 8638c000
	or %g0,-2,%l3	! f0096914 a6103ffe
	sll %l3,%l6,%l3	! f0096918 a72cc016
	andn %g3,%l3,%g3	! f009691c 8628c013
	sethi %hi(_active_pcb),%l3	! f0096920 273c0428
	or %l3,%lo(_active_pcb),%l3	! f0096924 a614e024
	ld [%l3+%g0],%l3	! f0096928 e604c000
	st %g3,[%l3+12]	! f009692c c624e00c
	or %g0,1,%g3	! f0096930 86102001
	st %g3,[%l3+560]	! f0096934 c624e230
	ld [%l3+672],%sp	! f0096938 dc04e2a0
	or %g0,%l4,%g3	! f009693c 86100014
	or %g0,%g1,%l4	! f0096940 a8100001
	or %g0,%g2,%l6	! f0096944 ac100002
	or %g0,%l7,%g1	! f0096948 82100017
	or %g0,%l5,%g2	! f009694c 84100015
	andcc %l0,64,%g0	! f0096950 808c2040
	bne Lf009699c	! f0096954 12800012
	nop	! f0096958 01000000
	st %g1,[%l3+580]	! f009695c c224e244
	std %g2,[%l3+584]	! f0096960 c43ce248
	std %g4,[%l3+592]	! f0096964 c83ce250
	std %g6,[%l3+600]	! f0096968 cc3ce258
	rd %y,%g1	! f009696c 83400000
	st %g1,[%l3+576]	! f0096970 c224e240
	std %i0,[%l3+608]	! f0096974 f03ce260
	std %i2,[%l3+616]	! f0096978 f43ce268
	std %i4,[%l3+624]	! f009697c f83ce270
	std %fp,[%l3+632]	! f0096980 fc3ce278
	st %l0,[%l3+564]	! f0096984 e024e234
	st %l1,[%l3+568]	! f0096988 e224e238
	st %l2,[%l3+572]	! f009698c e424e23c
	st %l0,[%sp+92]	! f0096990 e023a05c
	ba Lf00969d4	! f0096994 10800010
	add %l3,564,%o1	! f0096998 9204e234
Lf009699c:
	st %g1,[%sp+108]	! f009699c c223a06c
	std %g2,[%sp+112]	! f00969a0 c43ba070
	std %g4,[%sp+120]	! f00969a4 c83ba078
	std %g6,[%sp+128]	! f00969a8 cc3ba080
	rd %y,%g1	! f00969ac 83400000
	st %g1,[%sp+104]	! f00969b0 c223a068
	std %i0,[%sp+136]	! f00969b4 f03ba088
	std %i2,[%sp+144]	! f00969b8 f43ba090
	std %i4,[%sp+152]	! f00969bc f83ba098
	std %fp,[%sp+160]	! f00969c0 fc3ba0a0
	st %l0,[%sp+92]	! f00969c4 e023a05c
	st %l1,[%sp+96]	! f00969c8 e223a060
	st %l2,[%sp+100]	! f00969cc e423a064
	add %sp,92,%o1	! f00969d0 9203a05c
Lf00969d4:
	wr %l0,32,%psr	! f00969d4 818c2020
	nop	! f00969d8 01000000
	nop	! f00969dc 01000000
	nop	! f00969e0 01000000
	or %g0,9,%o0	! f00969e4 90102009
	or %g0,%l6,%o2	! f00969e8 94100016
	or %g0,%l4,%o3	! f00969ec 96100014
	call _trap	! f00969f0 400047c8
	or %g0,2,%o4	! f00969f4 98102002
	ba,a sys_rtt	! f00969f8 30bdb2aa
Lf00969fc:
	sethi %hi(_active_pcb),%g2	! f00969fc 053c0428
	or %g2,%lo(_active_pcb),%g2	! f0096a00 8410a024
	ld [%g2+%g0],%g2	! f0096a04 c4008000
	ld [%g2+560],%g1	! f0096a08 c200a230
	sll %g1,2,%g1	! f0096a0c 83286002
	add %g1,%g2,%g1	! f0096a10 82004002
	st %sp,[%g1+528]	! f0096a14 dc206210
	sub %g1,%g2,%g1	! f0096a18 82204002
	sll %g1,4,%g1	! f0096a1c 83286004
	add %g2,16,%g2	! f0096a20 8400a010
	add %g1,%g2,%g1	! f0096a24 82004002
	std %l0,[%g1+0]	! f0096a28 e0386000
	std %l2,[%g1+8]	! f0096a2c e4386008
	std %l4,[%g1+16]	! f0096a30 e8386010
	std %l6,[%g1+24]	! f0096a34 ec386018
	std %i0,[%g1+32]	! f0096a38 f0386020
	std %i2,[%g1+40]	! f0096a3c f4386028
	std %i4,[%g1+48]	! f0096a40 f8386030
	std %fp,[%g1+56]	! f0096a44 fc386038
	sub %g1,%g2,%g1	! f0096a48 82204002
	sub %g2,16,%g2	! f0096a4c 8420a010
	srl %g1,6,%g1	! f0096a50 83306006
	add %g1,1,%g1	! f0096a54 82006001
	sethi %hi(_active_pcb),%g2	! f0096a58 053c0428
	or %g2,%lo(_active_pcb),%g2	! f0096a5c 8410a024
	ld [%g2+%g0],%g2	! f0096a60 c4008000
	st %g1,[%g2+560]	! f0096a64 c220a230
	restore %g0,%g0,%g0	! f0096a68 81e80000
	wr %l0,%g0,%psr	! f0096a6c 818c0000
	nop	! f0096a70 01000000
	nop	! f0096a74 01000000
	nop	! f0096a78 01000000
	or %g0,%l7,%g1	! f0096a7c 82100017
	or %g0,%l5,%g2	! f0096a80 84100015
	or %g0,%l4,%g3	! f0096a84 86100014
	jmpl %l1+%g0,%g0	! f0096a88 81c44000
	rett %l2+%g0	! f0096a8c 81cc8000
Lf0096a90:
	restore %g0,%g0,%g0	! f0096a90 81e80000
	sethi %hi(_active_pcb),%l3	! f0096a94 273c0428
	or %l3,%lo(_active_pcb),%l3	! f0096a98 a614e024
	ld [%l3+%g0],%l3	! f0096a9c e604c000
	or %g0,%l5,%g2	! f0096aa0 84100015
	ld [%l3+660],%l3	! f0096aa4 e604e294
	or %g0,%l7,%g1	! f0096aa8 82100017
	or %g0,%l4,%g3	! f0096aac 86100014
	andcc %l3,1,%g0	! f0096ab0 808ce001
	be Lf0096b10	! f0096ab4 02800017
	wr %l0,%g0,%psr	! f0096ab8 818c0000
	nop	! f0096abc 01000000
	nop	! f0096ac0 01000000
	nop	! f0096ac4 01000000
	or %g0,%l1,%sp	! f0096ac8 9c100011
	or %g0,%l2,%o7	! f0096acc 9e100012
	or %g0,%g0,%l0	! f0096ad0 a0100000
	or %g0,%g0,%l1	! f0096ad4 a2100000
	or %g0,%g0,%l2	! f0096ad8 a4100000
	or %g0,%g0,%l3	! f0096adc a6100000
	or %g0,%g0,%l4	! f0096ae0 a8100000
	or %g0,%g0,%l5	! f0096ae4 aa100000
	or %g0,%g0,%l6	! f0096ae8 ac100000
	or %g0,%g0,%l7	! f0096aec ae100000
	or %g0,%g0,%o0	! f0096af0 90100000
	or %g0,%g0,%o1	! f0096af4 92100000
	or %g0,%g0,%o2	! f0096af8 94100000
	or %g0,%g0,%o3	! f0096afc 96100000
	or %g0,%g0,%o4	! f0096b00 98100000
	or %g0,%g0,%o5	! f0096b04 9a100000
	jmpl %sp+%g0,%g0	! f0096b08 81c38000
	rett %o7+%g0	! f0096b0c 81cbc000
Lf0096b10:
	nop	! f0096b10 01000000
	jmpl %l1+%g0,%g0	! f0096b14 81c44000
	rett %l2+%g0	! f0096b18 81cc8000
	.long 0x0	! f0096b1c zero word
_spl8:
	rd %psr,%o0	! f0096b20 91480000
	andn %o0,3840,%g1	! f0096b24 822a2f00
	or %g1,3840,%g1	! f0096b28 82106f00
	wr %g1,%g0,%psr	! f0096b2c 81884000
	nop	! f0096b30 01000000
	jmpl %o7+8,%g0	! f0096b34 81c3e008
	nop	! f0096b38 01000000
_spl7:
_splaudio:
	rd %psr,%o0	! f0096b3c 91480000
	and %o0,3840,%g1	! f0096b40 820a2f00
	subcc %g1,3328,%g0	! f0096b44 80a06d00
	bl,a Lf0096b58	! f0096b48 26800004
	andn %o0,3840,%g1	! f0096b4c 822a2f00
	jmpl %o7+8,%g0	! f0096b50 81c3e008
	nop	! f0096b54 01000000
Lf0096b58:
	or %g1,3328,%g1	! f0096b58 82106d00
	wr %g1,%g0,%psr	! f0096b5c 81884000
	nop	! f0096b60 01000000
	jmpl %o7+8,%g0	! f0096b64 81c3e008
	nop	! f0096b68 01000000
_splzs:
	rd %psr,%o0	! f0096b6c 91480000
	andn %o0,3840,%g1	! f0096b70 822a2f00
	or %g1,3072,%g1	! f0096b74 82106c00
	wr %g1,%g0,%psr	! f0096b78 81884000
	nop	! f0096b7c 01000000
	jmpl %o7+8,%g0	! f0096b80 81c3e008
	nop	! f0096b84 01000000
_spl6:
_splhigh:
_splsched:
_splusclock:
	rd %psr,%o0	! f0096b88 91480000
	and %o0,3840,%g1	! f0096b8c 820a2f00
	subcc %g1,2560,%g0	! f0096b90 80a06a00
	bl,a Lf0096ba4	! f0096b94 26800004
	andn %o0,3840,%g1	! f0096b98 822a2f00
	jmpl %o7+8,%g0	! f0096b9c 81c3e008
	nop	! f0096ba0 01000000
Lf0096ba4:
	or %g1,2560,%g1	! f0096ba4 82106a00
	wr %g1,%g0,%psr	! f0096ba8 81884000
	nop	! f0096bac 01000000
	jmpl %o7+8,%g0	! f0096bb0 81c3e008
	nop	! f0096bb4 01000000
_spl5:
_splbio:
_splclock:
_spldevice:
_splimp:
_spltty:
	rd %psr,%o0	! f0096bb8 91480000
	and %o0,3840,%g1	! f0096bbc 820a2f00
	subcc %g1,2304,%g0	! f0096bc0 80a06900
	bl,a Lf0096bd4	! f0096bc4 26800004
	andn %o0,3840,%g1	! f0096bc8 822a2f00
	jmpl %o7+8,%g0	! f0096bcc 81c3e008
	nop	! f0096bd0 01000000
Lf0096bd4:
	or %g1,2304,%g1	! f0096bd4 82106900
	wr %g1,%g0,%psr	! f0096bd8 81884000
	nop	! f0096bdc 01000000
	jmpl %o7+8,%g0	! f0096be0 81c3e008
	nop	! f0096be4 01000000
_spl4:
	rd %psr,%o0	! f0096be8 91480000
	and %o0,3840,%g1	! f0096bec 820a2f00
	subcc %g1,2048,%g0	! f0096bf0 80a06800
	bl,a Lf0096c04	! f0096bf4 26800004
	andn %o0,3840,%g1	! f0096bf8 822a2f00
	jmpl %o7+8,%g0	! f0096bfc 81c3e008
	nop	! f0096c00 01000000
Lf0096c04:
	or %g1,2048,%g1	! f0096c04 82106800
	wr %g1,%g0,%psr	! f0096c08 81884000
	nop	! f0096c0c 01000000
	jmpl %o7+8,%g0	! f0096c10 81c3e008
	nop	! f0096c14 01000000
_spl3:
	rd %psr,%o0	! f0096c18 91480000
	and %o0,3840,%g1	! f0096c1c 820a2f00
	subcc %g1,1536,%g0	! f0096c20 80a06600
	bl,a Lf0096c34	! f0096c24 26800004
	andn %o0,3840,%g1	! f0096c28 822a2f00
	jmpl %o7+8,%g0	! f0096c2c 81c3e008
	nop	! f0096c30 01000000
Lf0096c34:
	or %g1,1536,%g1	! f0096c34 82106600
	wr %g1,%g0,%psr	! f0096c38 81884000
	nop	! f0096c3c 01000000
	jmpl %o7+8,%g0	! f0096c40 81c3e008
	nop	! f0096c44 01000000
_spl2:
	rd %psr,%o0	! f0096c48 91480000
	and %o0,3840,%g1	! f0096c4c 820a2f00
	subcc %g1,1024,%g0	! f0096c50 80a06400
	bl,a Lf0096c64	! f0096c54 26800004
	andn %o0,3840,%g1	! f0096c58 822a2f00
	jmpl %o7+8,%g0	! f0096c5c 81c3e008
	nop	! f0096c60 01000000
Lf0096c64:
	or %g1,1024,%g1	! f0096c64 82106400
	wr %g1,%g0,%psr	! f0096c68 81884000
	nop	! f0096c6c 01000000
	jmpl %o7+8,%g0	! f0096c70 81c3e008
	nop	! f0096c74 01000000
_spl1:
	rd %psr,%o0	! f0096c78 91480000
	andn %o0,3840,%g1	! f0096c7c 822a2f00
	or %g1,512,%g1	! f0096c80 82106200
	wr %g1,%g0,%psr	! f0096c84 81884000
	nop	! f0096c88 01000000
	jmpl %o7+8,%g0	! f0096c8c 81c3e008
	nop	! f0096c90 01000000
_splnet:
	rd %psr,%o0	! f0096c94 91480000
	and %o0,3840,%g1	! f0096c98 820a2f00
	subcc %g1,256,%g0	! f0096c9c 80a06100
	bl,a Lf0096cb0	! f0096ca0 26800004
	andn %o0,3840,%g1	! f0096ca4 822a2f00
	jmpl %o7+8,%g0	! f0096ca8 81c3e008
	nop	! f0096cac 01000000
Lf0096cb0:
	or %g1,256,%g1	! f0096cb0 82106100
	wr %g1,%g0,%psr	! f0096cb4 81884000
	nop	! f0096cb8 01000000
	jmpl %o7+8,%g0	! f0096cbc 81c3e008
	nop	! f0096cc0 01000000
_splsoftclock:
	rd %psr,%o0	! f0096cc4 91480000
	andn %o0,3840,%g1	! f0096cc8 822a2f00
	or %g1,256,%g1	! f0096ccc 82106100
	wr %g1,%g0,%psr	! f0096cd0 81884000
	nop	! f0096cd4 01000000
	jmpl %o7+8,%g0	! f0096cd8 81c3e008
	nop	! f0096cdc 01000000
_spl0:
	rd %psr,%o0	! f0096ce0 91480000
	andn %o0,3840,%g1	! f0096ce4 822a2f00
	or %g1,0,%g1	! f0096ce8 82106000
	wr %g1,%g0,%psr	! f0096cec 81884000
	nop	! f0096cf0 01000000
	jmpl %o7+8,%g0	! f0096cf4 81c3e008
	nop	! f0096cf8 01000000
_splvm:
	sethi %hi(_splvm_val),%o0	! f0096cfc 113c0471
	ld [%o0+%lo(_splvm_val)],%o0	! f0096d00 d0022018
_splr:
	rd %psr,%o1	! f0096d04 93480000
	and %o1,3840,%o3	! f0096d08 960a6f00
	and %o0,3840,%o0	! f0096d0c 900a2f00
	subcc %o3,%o0,%g0	! f0096d10 80a2c008
	bl Lf0096d30	! f0096d14 06800007
	andn %o1,3840,%o2	! f0096d18 942a6f00
	jmpl %o7+8,%g0	! f0096d1c 81c3e008
	or %g0,%o3,%o0	! f0096d20 9010000b
_spln:
_splx:
	rd %psr,%o1	! f0096d24 93480000
	andn %o1,3840,%o2	! f0096d28 942a6f00
	and %o0,3840,%o0	! f0096d2c 900a2f00
Lf0096d30:
	or %o2,%o0,%o2	! f0096d30 94128008
	wr %o2,%g0,%psr	! f0096d34 818a8000
	and %o1,3840,%o0	! f0096d38 900a6f00
	jmpl %o7+8,%g0	! f0096d3c 81c3e008
	nop	! f0096d40 01000000
_curipl:
	rd %psr,%o0	! f0096d44 91480000
	and %o0,3840,%o0	! f0096d48 900a2f00
	jmpl %o7+8,%g0	! f0096d4c 81c3e008
	srl %o0,8,%o0	! f0096d50 91322008
_setjmp:
	st %o7,[%o0+0]	! f0096d54 de222000
	st %sp,[%o0+4]	! f0096d58 dc222004
	jmpl %o7+8,%g0	! f0096d5c 81c3e008
	or %g0,%g0,%o0	! f0096d60 90100000
_longjmp:
	save %sp,-64,%sp	! f0096d64 9de3bfc0
	call _flush_windows	! f0096d68 7ffdb84c
	nop	! f0096d6c 01000000
	ld [%i0+0],%i7	! f0096d70 fe062000
	ld [%i0+4],%fp	! f0096d74 fc062004
	jmpl %i7+8,%g0	! f0096d78 81c7e008
	restore %g0,1,%o0	! f0096d7c 91e82001
_usec_delay:
	sethi %hi(_Cpudelay),%o5	! f0096d80 1b3c0464
	ld [%o5+%lo(_Cpudelay)],%o4	! f0096d84 d803631c
	orcc %o4,0,%o3	! f0096d88 96932000
Lf0096d8c:
	bne Lf0096d8c	! f0096d8c 12800000
	subcc %o3,1,%o3	! f0096d90 96a2e001
	subcc %o0,1,%o0	! f0096d94 90a22001
	bg Lf0096d8c	! f0096d98 14bffffd
	orcc %o4,0,%o3	! f0096d9c 96932000
	jmpl %o7+8,%g0	! f0096da0 81c3e008
	nop	! f0096da4 01000000
_movtuc:
	orcc %o0,%g0,%g0	! f0096da8 80920000
	ble Lf0096de0	! f0096dac 0480000d
	or %g0,%g0,%o4	! f0096db0 98100000
	ldub [%o1+%o4],%g1	! f0096db4 c20a400c
Lf0096db8:
	ldub [%o3+%g1],%g1	! f0096db8 c20ac001
	orcc %g1,%g0,%g0	! f0096dbc 80904000
	bne Lf0096dd0	! f0096dc0 12800004
	stb %g1,[%o2+%o4]	! f0096dc4 c22a800c
	jmpl %o7+8,%g0	! f0096dc8 81c3e008
	or %g0,%o4,%o0	! f0096dcc 9010000c
Lf0096dd0:
	add %o4,1,%o4	! f0096dd0 98032001
	subcc %o4,%o0,%g0	! f0096dd4 80a30008
	bl,a Lf0096db8	! f0096dd8 26bffff8
	ldub [%o1+%o4],%g1	! f0096ddc c20a400c
Lf0096de0:
	jmpl %o7+8,%g0	! f0096de0 81c3e008
	or %g0,%o4,%o0	! f0096de4 9010000c
_caller:
	jmpl %o7+8,%g0	! f0096de8 81c3e008
	or %g0,%i7,%o0	! f0096dec 9010001f
_callee:
	jmpl %o7+8,%g0	! f0096df0 81c3e008
	or %g0,%o7,%o0	! f0096df4 9010000f
_gettbr:
_getvbr:
	jmpl %o7+8,%g0	! f0096df8 81c3e008
	rd %tbr,%o0	! f0096dfc 91580000
_getpsr:
	jmpl %o7+8,%g0	! f0096e00 81c3e008
	rd %psr,%o0	! f0096e04 91480000
_getsp:
	jmpl %o7+8,%g0	! f0096e08 81c3e008
	or %g0,%sp,%o0	! f0096e0c 9010000e
__insque:
	ld [%o1+%g0],%g1	! f0096e10 c2024000
	st %o1,[%o0+4]	! f0096e14 d2222004
	st %g1,[%o0+%g0]	! f0096e18 c2220000
	st %o0,[%o1+%g0]	! f0096e1c d0224000
	jmpl %o7+8,%g0	! f0096e20 81c3e008
	st %o0,[%g1+4]	! f0096e24 d0206004
__remque:
	ld [%o0+%g0],%g1	! f0096e28 c2020000
	ld [%o0+4],%g2	! f0096e2c c4022004
	st %g1,[%g2+%g0]	! f0096e30 c2208000
	jmpl %o7+8,%g0	! f0096e34 81c3e008
	st %g2,[%g1+4]	! f0096e38 c4206004
_servicing_interrupt:
	or %g0,%g0,%o0	! f0096e3c 90100000
	sethi %hi(_eintstack),%g1	! f0096e40 033c0418
	or %g1,%lo(_eintstack),%g1	! f0096e44 82106000
	subcc %sp,%g1,%g0	! f0096e48 80a38001
	bleu,a Lf0096e54	! f0096e4c 28800002
	or %g0,1,%o0	! f0096e50 90102001
Lf0096e54:
	jmpl %o7+8,%g0	! f0096e54 81c3e008
	nop	! f0096e58 01000000
_siron:
	sethi %hi(0x20000),%o0	! f0096e5c 11000080
	ba Lf0096f04	! f0096e60 10800029
	or %g0,1,%o1	! f0096e64 92102001
_ldstub:
	or %g0,%o0,%o1	! f0096e68 92100008
	jmpl %o7+8,%g0	! f0096e6c 81c3e008
	ldstub [%o1+%g0],%o0	! f0096e70 d06a4000
_swapl:
Lf0096e74:
	swap [%o1+%g0],%o0	! f0096e74 d07a4000
	jmpl %o7+8,%g0	! f0096e78 81c3e008
	nop	! f0096e7c 01000000
_tas:
	or %g0,%o0,%o1	! f0096e80 92100008
	ba Lf0096e74	! f0096e84 10bffffc
	sub %g0,1,%o0	! f0096e88 90202001
_tac:
	or %g0,%o0,%o1	! f0096e8c 92100008
	ba Lf0096e74	! f0096e90 10bffff9
	or %g0,%g0,%o0	! f0096e94 90100000
_stackpointer:
	jmpl %o7+8,%g0	! f0096e98 81c3e008
	or %g0,%sp,%o0	! f0096e9c 9010000e
_framepointer:
	jmpl %o7+8,%g0	! f0096ea0 81c3e008
	or %g0,%fp,%o0	! f0096ea4 9010001e
_simple_lock_try:
	ldstub [%o0+%g0],%o1	! f0096ea8 d26a0000
	orcc %o1,%g0,%g0	! f0096eac 80924000
	bne Lf0096ebc	! f0096eb0 12800003
	or %g0,%g0,%o0	! f0096eb4 90100000
	or %g0,1,%o0	! f0096eb8 90102001
Lf0096ebc:
	jmpl %o7+8,%g0	! f0096ebc 81c3e008
	nop	! f0096ec0 01000000
_getidprom:
	sethi %hi(0xfefffc00),%o1	! f0096ec4 133fbfff
	or %o1,984,%o1	! f0096ec8 921263d8
	or %g0,32,%o2	! f0096ecc 94102020
Lf0096ed0:
	subcc %o2,1,%o2	! f0096ed0 94a2a001
	ldub [%o1+%o2],%o3	! f0096ed4 d60a400a
	bne Lf0096ed0	! f0096ed8 12bffffe
	stb %o3,[%o0+%o2]	! f0096edc d62a000a
	jmpl %o7+8,%g0	! f0096ee0 81c3e008
	nop	! f0096ee4 01000000
_set_intmask:
	orcc %o1,%g0,%g0	! f0096ee8 80924000
	sethi %hi(0xfeff8000),%o3	! f0096eec 173fbfe0
	or %o3,8,%o3	! f0096ef0 9612e008
	bne,a Lf0096efc	! f0096ef4 32800002
	add %o3,4,%o3	! f0096ef8 9602e004
Lf0096efc:
	jmpl %o7+8,%g0	! f0096efc 81c3e008
	st %o0,[%o3+%g0]	! f0096f00 d022c000
_set_intreg:
Lf0096f04:
	or %g0,%g0,%o2	! f0096f04 94100000
	and %o2,3,%o2	! f0096f08 940aa003
	sll %o2,12,%o2	! f0096f0c 952aa00c
	sethi %hi(0xfeff4000),%o3	! f0096f10 173fbfd0
	or %o3,4,%o3	! f0096f14 9612e004
	add %o3,%o2,%o3	! f0096f18 9602c00a
	orcc %o1,%g0,%g0	! f0096f1c 80924000
	bne,a Lf0096f28	! f0096f20 32800002
	add %o3,4,%o3	! f0096f24 9602e004
Lf0096f28:
	jmpl %o7+8,%g0	! f0096f28 81c3e008
	st %o0,[%o3+%g0]	! f0096f2c d022c000
_take_interrupt_target:
	or %g0,%g0,%o0	! f0096f30 90100000
	sethi %hi(0xfeff8000),%g1	! f0096f34 033fbfe0
	jmpl %o7+8,%g0	! f0096f38 81c3e008
	st %o0,[%g1+16]	! f0096f3c d0206010
_getprocessorid:
	or %g0,%g0,%o0	! f0096f40 90100000
	jmpl %o7+8,%g0	! f0096f44 81c3e008
	and %o0,3,%o0	! f0096f48 900a2003
_bad_cpuid:
_chk_cpuid:
	nop	! f0096f4c 01000000
	jmpl %o7+8,%g0	! f0096f50 81c3e008
	nop	! f0096f54 01000000
_ldphys:
	sethi %hi(_cache),%g1	! f0096f58 033c0464
	ld [%g1+%lo(_cache)],%g1	! f0096f5c c2006330
	subcc %g1,3,%g0	! f0096f60 80a06003
	bne,a Lf0096fac	! f0096f64 32800012
	lda [%o0+%g0]32,%o0	! f0096f68 d0820400
	rd %psr,%o5	! f0096f6c 9b480000
	andn %o5,32,%g1	! f0096f70 822b6020
	wr %g1,%g0,%psr	! f0096f74 81884000
	nop	! f0096f78 01000000
	nop	! f0096f7c 01000000
	nop	! f0096f80 01000000
	lda [%g0+%g0]4,%o4	! f0096f84 d8800080
	sethi %hi(0x8000),%g1	! f0096f88 03000020
	or %o4,%g1,%g1	! f0096f8c 82130001
	sta %g1,[%g0+%g0]4	! f0096f90 c2a00080
	lda [%o0+%g0]32,%o0	! f0096f94 d0820400
	sta %o4,[%g0+%g0]4	! f0096f98 d8a00080
	wr %o5,%g0,%psr	! f0096f9c 818b4000
	nop	! f0096fa0 01000000
	nop	! f0096fa4 01000000
	nop	! f0096fa8 01000000
Lf0096fac:
	jmpl %o7+8,%g0	! f0096fac 81c3e008
	nop	! f0096fb0 01000000
_stphys:
	sethi %hi(_cache),%g1	! f0096fb4 033c0464
	ld [%g1+%lo(_cache)],%g1	! f0096fb8 c2006330
	subcc %g1,3,%g0	! f0096fbc 80a06003
	bne,a Lf0097008	! f0096fc0 32800012
	sta %o1,[%o0+%g0]32	! f0096fc4 d2a20400
	rd %psr,%o5	! f0096fc8 9b480000
	andn %o5,32,%g1	! f0096fcc 822b6020
	wr %g1,%g0,%psr	! f0096fd0 81884000
	nop	! f0096fd4 01000000
	nop	! f0096fd8 01000000
	nop	! f0096fdc 01000000
	lda [%g0+%g0]4,%o4	! f0096fe0 d8800080
	sethi %hi(0x8000),%g1	! f0096fe4 03000020
	or %o4,%g1,%g1	! f0096fe8 82130001
	sta %g1,[%g0+%g0]4	! f0096fec c2a00080
	sta %o1,[%o0+%g0]32	! f0096ff0 d2a20400
	sta %o4,[%g0+%g0]4	! f0096ff4 d8a00080
	wr %o5,%g0,%psr	! f0096ff8 818b4000
	nop	! f0096ffc 01000000
	nop	! f0097000 01000000
	nop	! f0097004 01000000
Lf0097008:
	jmpl %o7+8,%g0	! f0097008 81c3e008
	nop	! f009700c 01000000
_swphys:
	sethi %hi(_cache),%g1	! f0097010 033c0464
	ld [%g1+%lo(_cache)],%g1	! f0097014 c2006330
	subcc %g1,3,%g0	! f0097018 80a06003
	bne,a Lf0097064	! f009701c 32800012
	swapa [%i1+%g0]32,%i0	! f0097020 f0fe4400
	rd %psr,%o5	! f0097024 9b480000
	andn %o5,32,%g1	! f0097028 822b6020
	wr %g1,%g0,%psr	! f009702c 81884000
	nop	! f0097030 01000000
	nop	! f0097034 01000000
	nop	! f0097038 01000000
	lda [%g0+%g0]4,%o4	! f009703c d8800080
	sethi %hi(0x8000),%g1	! f0097040 03000020
	or %o4,%g1,%g1	! f0097044 82130001
	sta %g1,[%g0+%g0]4	! f0097048 c2a00080
	swapa [%o1+%g0]32,%o0	! f009704c d0fa4400
	sta %o4,[%g0+%g0]4	! f0097050 d8a00080
	wr %o5,%g0,%psr	! f0097054 818b4000
	nop	! f0097058 01000000
	nop	! f009705c 01000000
	nop	! f0097060 01000000
Lf0097064:
	jmpl %o7+8,%g0	! f0097064 81c3e008
	nop	! f0097068 01000000
_iommu_set_ctl:
	sethi %hi(0xfefe0000),%o1	! f009706c 133fbf80
	jmpl %o7+8,%g0	! f0097070 81c3e008
	st %o0,[%o1+%g0]	! f0097074 d0224000
_iommu_set_base:
	sethi %hi(0xfefe0000),%o1	! f0097078 133fbf80
	or %o1,4,%o1	! f009707c 92126004
	jmpl %o7+8,%g0	! f0097080 81c3e008
	st %o0,[%o1+%g0]	! f0097084 d0224000
_iommu_flush_all:
	sethi %hi(0xfefe0000),%o1	! f0097088 133fbf80
	or %o1,20,%o1	! f009708c 92126014
	jmpl %o7+8,%g0	! f0097090 81c3e008
	st %g0,[%o1+%g0]	! f0097094 c0224000
_iommu_addr_flush:
	sethi %hi(0xfefe0000),%o1	! f0097098 133fbf80
	or %o1,24,%o1	! f009709c 92126018
	jmpl %o7+8,%g0	! f00970a0 81c3e008
	st %o0,[%o1+%g0]	! f00970a4 d0224000
_get_sfsr:
	or %g0,768,%o0	! f00970a8 90102300
	jmpl %o7+8,%g0	! f00970ac 81c3e008
	lda [%o0+%g0]4,%o0	! f00970b0 d0820080
_get_sysctl:
	sethi %hi(_v_get_sysctl),%o5	! f00970b4 1b3c044a
	ld [%o5+%lo(_v_get_sysctl)],%o5	! f00970b8 da0360d4
	jmpl %o5+%g0,%g0	! f00970bc 81c34000
	nop	! f00970c0 01000000
_set_sysctl:
	sethi %hi(_v_set_sysctl),%o5	! f00970c4 1b3c044a
	ld [%o5+%lo(_v_set_sysctl)],%o5	! f00970c8 da0360d8
	jmpl %o5+%g0,%g0	! f00970cc 81c34000
	nop	! f00970d0 01000000
_set_diagled:
	sethi %hi(_v_set_diagled),%o5	! f00970d4 1b3c044a
	ld [%o5+%lo(_v_set_diagled)],%o5	! f00970d8 da0360dc
	jmpl %o5+%g0,%g0	! f00970dc 81c34000
	nop	! f00970e0 01000000
_get_diagmesg:
	sethi %hi(_v_get_diagmesg),%o5	! f00970e4 1b3c044a
	ld [%o5+%lo(_v_get_diagmesg)],%o5	! f00970e8 da0360e0
	jmpl %o5+%g0,%g0	! f00970ec 81c34000
	nop	! f00970f0 01000000
_set_diagmesg:
	sethi %hi(_v_get_diagmesg),%o5	! f00970f4 1b3c044a
	ld [%o5+%lo(_v_get_diagmesg)],%o5	! f00970f8 da0360e0
	jmpl %o5+%g0,%g0	! f00970fc 81c34000
	nop	! f0097100 01000000
_enable_dvma:
	sethi %hi(_v_enable_dvma),%o5	! f0097104 1b3c044a
	ld [%o5+%lo(_v_enable_dvma)],%o5	! f0097108 da0360e8
	jmpl %o5+%g0,%g0	! f009710c 81c34000
	nop	! f0097110 01000000
_disable_dvma:
	sethi %hi(_v_disable_dvma),%o5	! f0097114 1b3c044a
	ld [%o5+%lo(_v_disable_dvma)],%o5	! f0097118 da0360ec
	jmpl %o5+%g0,%g0	! f009711c 81c34000
	nop	! f0097120 01000000
_l15_async_fault:
	sethi %hi(_v_l15_async_fault),%o5	! f0097124 1b3c044a
	ld [%o5+%lo(_v_l15_async_fault)],%o5	! f0097128 da0360f0
	jmpl %o5+%g0,%g0	! f009712c 81c34000
	nop	! f0097130 01000000
_ebe_handler:
	sethi %hi(_v_ebe_handler),%o5	! f0097134 1b3c044a
	ld [%o5+%lo(_v_ebe_handler)],%o5	! f0097138 da0360fc
	jmpl %o5+%g0,%g0	! f009713c 81c34000
	nop	! f0097140 01000000
_memerr_init:
	sethi %hi(_v_memerr_init),%o5	! f0097144 1b3c044a
	ld [%o5+%lo(_v_memerr_init)],%o5	! f0097148 da0360f4
	jmpl %o5+%g0,%g0	! f009714c 81c34000
	nop	! f0097150 01000000
_memerr_disable:
	sethi %hi(_v_memerr_disable),%o5	! f0097154 1b3c044a
	ld [%o5+%lo(_v_memerr_disable)],%o5	! f0097158 da0360f8
	jmpl %o5+%g0,%g0	! f009715c 81c34000
	nop	! f0097160 01000000
_flush_writebuffers:
	sethi %hi(_v_flush_writebuffers),%o5	! f0097164 1b3c044a
	ld [%o5+%lo(_v_flush_writebuffers)],%o5	! f0097168 da036100
	jmpl %o5+%g0,%g0	! f009716c 81c34000
	nop	! f0097170 01000000
_flush_poke_writebuffers:
_flush_writebuffers_to:
	sethi %hi(_v_flush_poke_writebuffers),%o5	! f0097174 1b3c044a
	ld [%o5+%lo(_v_flush_poke_writebuffers)],%o5	! f0097178 da036104
	jmpl %o5+%g0,%g0	! f009717c 81c34000
	nop	! f0097180 01000000
_init_all_fsr:
	sethi %hi(_v_init_all_fsr),%o5	! f0097184 1b3c044a
	ld [%o5+%lo(_v_init_all_fsr)],%o5	! f0097188 da036108
	jmpl %o5+%g0,%g0	! f009718c 81c34000
	nop	! f0097190 01000000
_p4m50_sys_setfunc:
	sethi %hi(_v_get_sysctl),%o0	! f0097194 113c044a
	or %o0,%lo(_v_get_sysctl),%o0	! f0097198 901220d4
	sethi %hi(Lf00971bc),%o5	! f009719c 1b3c025c
	or %o5,%lo(Lf00971bc),%o5	! f00971a0 9a1361bc
	st %o5,[%o0+8]	! f00971a4 da222008
	sethi %hi(Lf00971d4),%o5	! f00971a8 1b3c025c
	or %o5,%lo(Lf00971d4),%o5	! f00971ac 9a1361d4
	st %o5,[%o0+52]	! f00971b0 da222034
	jmpl %o7+8,%g0	! f00971b4 81c3e008
	nop	! f00971b8 01000000
_p4m50_set_diagled:
Lf00971bc:
	sethi %hi(0xf1800000),%o0	! f00971bc 113c6000
	ldsba [%o0+%g0]47,%o1	! f00971c0 d2ca05e0
	or %o1,193,%o1	! f00971c4 921260c1
	stba %o1,[%o0+%g0]47	! f00971c8 d2aa05e0
	jmpl %o7+8,%g0	! f00971cc 81c3e008
	nop	! f00971d0 01000000
_p4m50_init_all_fsr:
Lf00971d4:
	sethi %hi(0xe0001000),%o0	! f00971d4 11380004
	add %o0,4,%o1	! f00971d8 92022004
	lda [%o0+%g0]47,%g0	! f00971dc c08205e0
	lda [%o1+%g0]47,%g0	! f00971e0 c08245e0
	sta %g0,[%o0+%g0]47	! f00971e4 c0a205e0
	or %g0,8,%o0	! f00971e8 90102008
	lda [%o0+%g0]47,%g0	! f00971ec c08205e0
	sta %g0,[%o0+%g0]47	! f00971f0 c0a205e0
	or %g0,0,%o0	! f00971f4 90102000
	lda [%o0+%g0]47,%o1	! f00971f8 d28205e0
	or %o1,1,%o1	! f00971fc 92126001
	or %o1,2,%o1	! f0097200 92126002
	sta %o1,[%o0+%g0]47	! f0097204 d2a205e0
	sethi %hi(0xe0001000),%o0	! f0097208 11380004
	or %o0,8,%o0	! f009720c 90122008
	lda [%o0+%g0]47,%o1	! f0097210 d28205e0
	sethi %hi(0x80100000),%g1	! f0097214 03200400
	or %o1,%g1,%o1	! f0097218 92124001
	sta %o1,[%o0+%g0]47	! f009721c d2a205e0
	jmpl %o7+8,%g0	! f0097220 81c3e008
	nop	! f0097224 01000000
_p4m690_sys_setfunc:
	sethi %hi(_v_get_sysctl),%o0	! f0097228 113c044a
	or %o0,%lo(_v_get_sysctl),%o0	! f009722c 901220d4
	jmpl %o7+8,%g0	! f0097230 81c3e008
	nop	! f0097234 01000000
_sun4m_memerr_disable:
	jmpl %o7+8,%g0	! f0097238 81c3e008
	nop	! f009723c 01000000
_sun4m_get_sysctl:
	sethi %hi(0xf1f00000),%o1	! f0097240 133c7c00
	jmpl %o7+8,%g0	! f0097244 81c3e008
	lda [%o1+%g0]47,%o0	! f0097248 d08245e0
_sun4m_set_sysctl:
	sethi %hi(0xf1f00000),%o1	! f009724c 133c7c00
	jmpl %o7+8,%g0	! f0097250 81c3e008
	sta %o0,[%o1+%g0]47	! f0097254 d0a245e0
_sun4m_set_diagled:
	sub %g0,1,%o1	! f0097258 92202001
	xor %o0,%o1,%o0	! f009725c 901a0009
	sethi %hi(0xf1600000),%o1	! f0097260 133c5800
	stha %o0,[%o1+%g0]47	! f0097264 d0b245e0
	jmpl %o7+8,%g0	! f0097268 81c3e008
	nop	! f009726c 01000000
_sun4m_get_diagmesg:
	sethi %hi(0x1000),%o1	! f0097270 13000004
	jmpl %o7+8,%g0	! f0097274 81c3e008
	lda [%o1+%g0]47,%o0	! f0097278 d08245e0
_sun4m_set_diagmesg:
	sethi %hi(0x1000),%o1	! f009727c 13000004
	jmpl %o7+8,%g0	! f0097280 81c3e008
	sta %o0,[%o1+%g0]47	! f0097284 d0a245e0
_sun4m_enable_dvma:
	sethi %hi(0xe0001000),%o0	! f0097288 11380004
	or %o0,8,%o0	! f009728c 90122008
	or %g0,16,%o1	! f0097290 92102010
	jmpl %o7+8,%g0	! f0097294 81c3e008
	sta %o1,[%o0+%g0]47	! f0097298 d2a205e0
_sun4m_disable_dvma:
	sethi %hi(0xe0001000),%o0	! f009729c 11380004
	or %o0,8,%o0	! f00972a0 90122008
	jmpl %o7+8,%g0	! f00972a4 81c3e008
	sta %g0,[%o0+%g0]47	! f00972a8 c0a205e0
_sun4m_flush_writebuffers:
	sethi %hi(0xfefea000),%o0	! f00972ac 113fbfa8
	ld [%o0+%g0],%g0	! f00972b0 c0020000
	ld [%o0+%g0],%g0	! f00972b4 c0020000
	ld [%o0+%g0],%g0	! f00972b8 c0020000
	nop	! f00972bc 01000000
	nop	! f00972c0 01000000
	nop	! f00972c4 01000000
	nop	! f00972c8 01000000
	nop	! f00972cc 01000000
	nop	! f00972d0 01000000
	jmpl %o7+8,%g0	! f00972d4 81c3e008
	nop	! f00972d8 01000000
_sun4m_flush_poke_writebuffers:
	sethi %hi(0xfefea000),%o0	! f00972dc 113fbfa8
	ld [%o0+%g0],%g0	! f00972e0 c0020000
	ld [%o0+%g0],%g0	! f00972e4 c0020000
	ld [%o0+%g0],%g0	! f00972e8 c0020000
	nop	! f00972ec 01000000
	nop	! f00972f0 01000000
	nop	! f00972f4 01000000
	nop	! f00972f8 01000000
	nop	! f00972fc 01000000
	nop	! f0097300 01000000
	nop	! f0097304 01000000
	nop	! f0097308 01000000
	nop	! f009730c 01000000
	nop	! f0097310 01000000
	nop	! f0097314 01000000
	nop	! f0097318 01000000
	nop	! f009731c 01000000
	nop	! f0097320 01000000
	nop	! f0097324 01000000
	nop	! f0097328 01000000
	jmpl %o7+8,%g0	! f009732c 81c3e008
	nop	! f0097330 01000000
_sun4m_init_all_fsr:
	sethi %hi(0xe0001000),%o0	! f0097334 11380004
	add %o0,4,%o1	! f0097338 92022004
	lda [%o0+%g0]47,%g0	! f009733c c08205e0
	lda [%o1+%g0]47,%g0	! f0097340 c08245e0
	sta %g0,[%o0+%g0]47	! f0097344 c0a205e0
	or %g0,8,%o0	! f0097348 90102008
	add %o0,8,%o1	! f009734c 92022008
	add %o1,4,%o2	! f0097350 94026004
	lda [%o0+%g0]47,%g0	! f0097354 c08205e0
	lda [%o1+%g0]47,%g0	! f0097358 c08245e0
	lda [%o2+%g0]47,%g0	! f009735c c08285e0
	sta %g0,[%o0+%g0]47	! f0097360 c0a205e0
	or %g0,0,%o0	! f0097364 90102000
	lda [%o0+%g0]47,%o1	! f0097368 d28205e0
	or %o1,1,%o1	! f009736c 92126001
	sta %o1,[%o0+%g0]47	! f0097370 d2a205e0
	sethi %hi(0xe0001000),%o0	! f0097374 11380004
	or %o0,8,%o0	! f0097378 90122008
	lda [%o0+%g0]47,%o1	! f009737c d28205e0
	sethi %hi(0x80100000),%g1	! f0097380 03200400
	or %o1,%g1,%o1	! f0097384 92124001
	sta %o1,[%o0+%g0]47	! f0097388 d2a205e0
	jmpl %o7+8,%g0	! f009738c 81c3e008
	nop	! f0097390 01000000
_p4m35_sys_setfunc:
	sethi %hi(_v_get_sysctl),%o0	! f0097394 113c044a
	or %o0,%lo(_v_get_sysctl),%o0	! f0097398 901220d4
	sethi %hi(Lf00974d4),%o4	! f009739c 193c025d
	or %o4,%lo(Lf00974d4),%o4	! f00973a0 981320d4
	sethi %hi(Lf009742c),%o5	! f00973a4 1b3c025d
	or %o5,%lo(Lf009742c),%o5	! f00973a8 9a13602c
	st %o5,[%o0+0]	! f00973ac da222000
	sethi %hi(Lf0097438),%o5	! f00973b0 1b3c025d
	or %o5,%lo(Lf0097438),%o5	! f00973b4 9a136038
	st %o5,[%o0+4]	! f00973b8 da222004
	st %o4,[%o0+12]	! f00973bc d822200c
	st %o4,[%o0+16]	! f00973c0 d8222010
	st %o4,[%o0+8]	! f00973c4 d8222008
	sethi %hi(Lf0097444),%o5	! f00973c8 1b3c025d
	or %o5,%lo(Lf0097444),%o5	! f00973cc 9a136044
	st %o5,[%o0+20]	! f00973d0 da222014
	sethi %hi(Lf009745c),%o5	! f00973d4 1b3c025d
	or %o5,%lo(Lf009745c),%o5	! f00973d8 9a13605c
	st %o5,[%o0+24]	! f00973dc da222018
	sethi %hi(_p4m35_l15_async_fault),%o5	! f00973e0 1b3c0298
	or %o5,%lo(_p4m35_l15_async_fault),%o5	! f00973e4 9a136108
	st %o5,[%o0+28]	! f00973e8 da22201c
	sethi %hi(_p4m35_memerr_init),%o5	! f00973ec 1b3c029a
	or %o5,%lo(_p4m35_memerr_init),%o5	! f00973f0 9a1363ec
	st %o5,[%o0+32]	! f00973f4 da222020
	sethi %hi(_p4m35_memerr_disable),%o5	! f00973f8 1b3c029b
	or %o5,%lo(_p4m35_memerr_disable),%o5	! f00973fc 9a13601c
	st %o5,[%o0+36]	! f0097400 da222024
	sethi %hi(_p4m35_ebe_handler),%o5	! f0097404 1b3c029b
	or %o5,%lo(_p4m35_ebe_handler),%o5	! f0097408 9a136030
	st %o5,[%o0+40]	! f009740c da222028
	st %o4,[%o0+44]	! f0097410 d822202c
	st %o4,[%o0+48]	! f0097414 d8222030
	sethi %hi(Lf00974a4),%o5	! f0097418 1b3c025d
	or %o5,%lo(Lf00974a4),%o5	! f009741c 9a1360a4
	st %o5,[%o0+52]	! f0097420 da222034
	jmpl %o7+8,%g0	! f0097424 81c3e008
	nop	! f0097428 01000000
_p4m35_get_sysctl:
Lf009742c:
	sethi %hi(0x79f00000),%o1	! f009742c 131e7c00
	jmpl %o7+8,%g0	! f0097430 81c3e008
	lda [%o1+%g0]32,%o0	! f0097434 d0824400
_p4m35_set_sysctl:
Lf0097438:
	sethi %hi(0x79f00000),%o1	! f0097438 131e7c00
	jmpl %o7+8,%g0	! f009743c 81c3e008
	sta %o0,[%o1+%g0]32	! f0097440 d0a24400
_p4m35_enable_dvma:
Lf0097444:
	sethi %hi(0x10002000),%o1	! f0097444 13040008
	lda [%o1+%g0]32,%o0	! f0097448 d0824400
	sethi %hi(0x1f0000),%o2	! f009744c 150007c0
	or %o0,%o2,%o0	! f0097450 9012000a
	jmpl %o7+8,%g0	! f0097454 81c3e008
	sta %o0,[%o1+%g0]32	! f0097458 d0a24400
_p4m35_disable_dvma:
Lf009745c:
	sethi %hi(0x10002000),%o1	! f009745c 13040008
	lda [%o1+%g0]32,%o0	! f0097460 d0824400
	sethi %hi(0x1f0000),%o2	! f0097464 150007c0
	andn %o0,%o2,%o0	! f0097468 902a000a
	jmpl %o7+8,%g0	! f009746c 81c3e008
	sta %o0,[%o1+%g0]32	! f0097470 d0a24400
_p4m35_memerr_init_asm:
	sethi %hi(0x1000),%o2	! f0097474 15000004
	or %g0,0,%o0	! f0097478 90102000
	lda [%o0+%g0]4,%o1	! f009747c d2820080
	or %o1,%o2,%o1	! f0097480 9212400a
	jmpl %o7+8,%g0	! f0097484 81c3e008
	sta %o1,[%o0+%g0]4	! f0097488 d2a20080
_p4m35_memerr_disable_asm:
	sethi %hi(0x1000),%o2	! f009748c 15000004
	or %g0,0,%o0	! f0097490 90102000
	lda [%o0+%g0]4,%o1	! f0097494 d2820080
	andn %o1,%o2,%o1	! f0097498 922a400a
	jmpl %o7+8,%g0	! f009749c 81c3e008
	sta %o1,[%o0+%g0]4	! f00974a0 d2a20080
_p4m35_init_all_fsr:
Lf00974a4:
	sethi %hi(0x10001000),%o0	! f00974a4 11040004
	lda [%o0+%g0]32,%g0	! f00974a8 c0820400
	sethi %hi(0x10001000),%o0	! f00974ac 11040004
	or %o0,32,%o0	! f00974b0 90122020
	lda [%o0+%g0]32,%g0	! f00974b4 c0820400
	sethi %hi(0x10002000),%o0	! f00974b8 11040008
	lda [%o0+%g0]32,%o1	! f00974bc d2820400
	sethi %hi(0x80000),%g1	! f00974c0 03000200
	or %o1,%g1,%o1	! f00974c4 92124001
	sta %o1,[%o0+%g0]32	! f00974c8 d2a20400
	jmpl %o7+8,%g0	! f00974cc 81c3e008
	nop	! f00974d0 01000000
_p4m35_stub:
Lf00974d4:
	jmpl %o7+8,%g0	! f00974d4 81c3e008
	or %g0,%g0,%o0	! f00974d8 90100000
_get_efsr_vaddr:
	sethi %hi(0xfefef000),%o0	! f00974dc 113fbfbc
	jmpl %o7+8,%g0	! f00974e0 81c3e008
	ld [%o0+8],%o0	! f00974e4 d0022008
_get_efar0_vaddr:
	sethi %hi(0xfefef000),%o0	! f00974e8 113fbfbc
	jmpl %o7+8,%g0	! f00974ec 81c3e008
	ld [%o0+16],%o0	! f00974f0 d0022010
_get_efar1_vaddr:
	sethi %hi(0xfefef000),%o0	! f00974f4 113fbfbc
	jmpl %o7+8,%g0	! f00974f8 81c3e008
	ld [%o0+20],%o0	! f00974fc d0022014
_SMbuf_syncmode:
	sethi %hi(0xe0001000),%o0	! f0097500 11380004
	or %o0,8,%o0	! f0097504 90122008
	lda [%o0+%g0]47,%o1	! f0097508 d28205e0
	sethi %hi(0x80000000),%g1	! f009750c 03200000
	andn %o1,%g1,%o1	! f0097510 922a4001
	jmpl %o7+8,%g0	! f0097514 81c3e008
	sta %o1,[%o0+%g0]47	! f0097518 d2a205e0
window_underflow:
	sethi %hi(_nwindows),%l6	! f009751c 2d3c000c
	ld [%l6+%lo(_nwindows)],%l6	! f0097520 ec05a03c
	sub %l6,1,%l6	! f0097524 ac25a001
	rd %wim,%l3	! f0097528 a7500000
	sll %l3,1,%l4	! f009752c a92ce001
	srl %l3,%l6,%l5	! f0097530 ab34c016
	or %l5,%l4,%l5	! f0097534 aa154014
	wr %l5,%g0,%wim	! f0097538 81954000
	andcc %l0,64,%g0	! f009753c 808c2040
	be Lf009758c	! f0097540 02800013
	restore %g0,%g0,%g0	! f0097544 81e80000
	restore %g0,%g0,%g0	! f0097548 81e80000
	ldd [%sp+0],%l0	! f009754c e01ba000
	ldd [%sp+8],%l2	! f0097550 e41ba008
	ldd [%sp+16],%l4	! f0097554 e81ba010
	ldd [%sp+24],%l6	! f0097558 ec1ba018
	ldd [%sp+32],%i0	! f009755c f01ba020
	ldd [%sp+40],%i2	! f0097560 f41ba028
	ldd [%sp+48],%i4	! f0097564 f81ba030
	ldd [%sp+56],%fp	! f0097568 fc1ba038
	save %g0,%g0,%g0	! f009756c 81e00000
	save %g0,%g0,%g0	! f0097570 81e00000
	wr %l0,%g0,%psr	! f0097574 818c0000
	nop	! f0097578 01000000
	nop	! f009757c 01000000
	nop	! f0097580 01000000
	jmpl %l1+%g0,%g0	! f0097584 81c44000
	rett %l2+%g0	! f0097588 81cc8000
Lf009758c:
	restore %g0,%g0,%g0	! f009758c 81e80000
	andcc %sp,7,%g0	! f0097590 808ba007
	be Lf00975b0	! f0097594 02800007
	nop	! f0097598 01000000
	save %g0,%g0,%g0	! f009759c 81e00000
	save %g0,%g0,%g0	! f00975a0 81e00000
	wr %l3,%g0,%wim	! f00975a4 8194c000
	ba _sys_trap	! f00975a8 10bdaef2
	or %g0,7,%l4	! f00975ac a8102007
Lf00975b0:
	sethi %hi(0xf0000000),%l4	! f00975b0 293c0000
	subcc %l4,%sp,%g0	! f00975b4 80a5000e
	bleu Lf00975d0	! f00975b8 08800006
	nop	! f00975bc 01000000
	sethi %hi(_v_mmu_wu),%l4	! f00975c0 293c045c
	ld [%l4+%lo(_v_mmu_wu)],%l4	! f00975c4 e80522ec
	jmpl %l4+%g0,%g0	! f00975c8 81c50000
	nop	! f00975cc 01000000
Lf00975d0:
	save %g0,%g0,%g0	! f00975d0 81e00000
	save %g0,%g0,%g0	! f00975d4 81e00000
	or %g0,14,%l4	! f00975d8 a810200e
	ba Lf00975f0	! f00975dc 10800005
	or %g0,%sp,%l5	! f00975e0 aa10000e
wu_chk_flt:
Lf00975e4:
	andcc %l4,2,%g0	! f00975e4 808d2002
	be Lf0097688	! f00975e8 02800028
	nop	! f00975ec 01000000
Lf00975f0:
	sethi %hi(_active_pcb),%l6	! f00975f0 2d3c0428
	or %l6,%lo(_active_pcb),%l6	! f00975f4 ac15a024
	ld [%l6+%g0],%l6	! f00975f8 ec058000
	ld [%l6+672],%l7	! f00975fc ee05a2a0
	st %g1,[%l6+580]	! f0097600 c225a244
	std %g2,[%l6+584]	! f0097604 c43da248
	std %g4,[%l6+592]	! f0097608 c83da250
	std %g6,[%l6+600]	! f009760c cc3da258
	rd %y,%g1	! f0097610 83400000
	st %g1,[%l6+576]	! f0097614 c225a240
	restore %g0,%g0,%g0	! f0097618 81e80000
	rd %psr,%g4	! f009761c 89480000
	save %g0,%g0,%g0	! f0097620 81e00000
	or %g0,%l7,%sp	! f0097624 9c100017
	std %i0,[%l6+608]	! f0097628 f03da260
	std %i2,[%l6+616]	! f009762c f43da268
	std %i4,[%l6+624]	! f0097630 f83da270
	std %fp,[%l6+632]	! f0097634 fc3da278
	st %l0,[%l6+564]	! f0097638 e025a234
	st %l1,[%l6+568]	! f009763c e225a238
	st %l2,[%l6+572]	! f0097640 e425a23c
	wr %l3,%g0,%wim	! f0097644 8194c000
	or %g0,1,%g1	! f0097648 82102001
	sll %g1,%g4,%g1	! f009764c 83284004
	st %g1,[%l6+12]	! f0097650 c225a00c
	st %g0,[%l6+560]	! f0097654 c025a230
	wr %l0,32,%psr	! f0097658 818c2020
	nop	! f009765c 01000000
	nop	! f0097660 01000000
	nop	! f0097664 01000000
	or %g0,9,%o0	! f0097668 90102009
	add %l6,564,%o1	! f009766c 9205a234
	or %g0,%l5,%o2	! f0097670 94100015
	or %g0,%l4,%o3	! f0097674 96100014
	call _trap	! f0097678 400044a6
	or %g0,2,%o4	! f009767c 98102002
	st %l0,[%sp+92]	! f0097680 e023a05c
	ba,a sys_rtt	! f0097684 30bdaf87
Lf0097688:
	sethi %hi(_active_pcb),%l3	! f0097688 273c0428
	or %l3,%lo(_active_pcb),%l3	! f009768c a614e024
	ld [%l3+%g0],%l3	! f0097690 e604c000
	ld [%l3+660],%l3	! f0097694 e604e294
	or %g0,%g0,%l5	! f0097698 aa100000
	andcc %l3,1,%g0	! f009769c 808ce001
	be Lf00976d8	! f00976a0 0280000e
	wr %l0,%g0,%psr	! f00976a4 818c0000
	nop	! f00976a8 01000000
	nop	! f00976ac 01000000
	nop	! f00976b0 01000000
	or %g0,%l1,%sp	! f00976b4 9c100011
	or %g0,%l2,%o7	! f00976b8 9e100012
	or %g0,%g0,%l0	! f00976bc a0100000
	or %g0,%g0,%l1	! f00976c0 a2100000
	or %g0,%g0,%l2	! f00976c4 a4100000
	or %g0,%g0,%l3	! f00976c8 a6100000
	or %g0,%g0,%l4	! f00976cc a8100000
	jmpl %sp+%g0,%g0	! f00976d0 81c38000
	rett %o7+%g0	! f00976d4 81cbc000
Lf00976d8:
	nop	! f00976d8 01000000
	jmpl %l1+%g0,%g0	! f00976dc 81c44000
	rett %l2+%g0	! f00976e0 81cc8000

! data (plan 1085): __data [0xf01128b8, 0xf011290c) of the original, written from its bytes (D024).  The first 16 bytes are zero and nothing
! refers to them; that they belong here is inferred from the ends of the two neighbours.
	.data
	.align 3
	.space 16
	.globl _fpu_exists
_fpu_exists:
	.long 1
	.long 0
	.globl _fpu_version
_fpu_version:
	.long -1
	.globl _v_get_sysctl
_v_get_sysctl:
	.long _sun4m_get_sysctl
	.globl _v_set_sysctl
_v_set_sysctl:
	.long _sun4m_set_sysctl
	.globl _v_set_diagled
_v_set_diagled:
	.long _sun4m_set_diagled
	.globl _v_get_diagmesg
_v_get_diagmesg:
	.long _sun4m_get_diagmesg
	.globl _v_set_diagmesg
_v_set_diagmesg:
	.long _sun4m_set_diagmesg
	.globl _v_enable_dvma
_v_enable_dvma:
	.long _sun4m_enable_dvma
	.globl _v_disable_dvma
_v_disable_dvma:
	.long _sun4m_disable_dvma
	.globl _v_l15_async_fault
_v_l15_async_fault:
	.long _sun4m_l15_async_fault
	.globl _v_memerr_init
_v_memerr_init:
	.long _sun4m_memerr_init
	.globl _v_memerr_disable
_v_memerr_disable:
	.long _sun4m_memerr_disable
	.globl _v_ebe_handler
_v_ebe_handler:
	.long _sun4m_ebe_handler
	.globl _v_flush_writebuffers
_v_flush_writebuffers:
	.long _sun4m_flush_writebuffers
	.globl _v_flush_poke_writebuffers
_v_flush_poke_writebuffers:
	.long _sun4m_flush_poke_writebuffers
	.globl _v_init_all_fsr
_v_init_all_fsr:
	.long _sun4m_init_all_fsr
