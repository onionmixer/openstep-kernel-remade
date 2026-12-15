//
//	kernel_ex.sa 3.3 12/19/90 
//
// This file contains routines to force exception status in the 
// fpu for exceptional cases detected or reported within the
// transcendental functions.  Typically, the t_xx routine will
// set the appropriate bits in the USER_FPSR word on the stack.
// The bits are tested in gen_except.sa to determine if an exceptional
// situation needs to be created on return from the FPSP. 
//

//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text

	
#include "fpsp.h"

mns_inf:   .int 0xffff0000,0x00000000,0x00000000
pls_inf:   .int 0x7fff0000,0x00000000,0x00000000
nan:       .int 0x7fff0000,0xffffffff,0xffffffff
huge:      .int 0x7ffe0000,0xffffffff,0xffffffff

	
	
	

	.globl   	  t_dz
	.globl      t_dz2
	.globl      t_operr
	.globl      t_unfl
	.globl      t_ovfl
	.globl      t_ovfl2
	.globl      t_inx2
	.globl	  t_frcinx
	.globl	  t_extdnrm
	.globl	  t_resdnrm
	.globl	  dst_nan
	.globl	  src_nan
//
//	DZ exception
//
//
//	if dz trap disabled
//		store properly signed inf (use sign of etemp) into fp0
//		set FPSR exception status dz bit, condition code 
//		inf bit, and accrued dz bit
//		return
//		frestore the frame into the machine (done by unimp_hd)
//
//	else dz trap enabled
//		set exception status bit & accrued bits in FPSR
//		set flag to disable sto_res from corrupting fp register
//		return
//		frestore the frame into the machine (done by unimp_hd)
//
// t_dz2 is used by monadic functions such as flogn (from do_func).
// t_dz is used by monadic functions such as satanh (from the 
// transcendental function).
//
t_dz2:
	bset	#neg_bit,a6@(fpsr_cc)	//set neg bit in fpsr
	fmovel	#0,fpsr			//clr status bits (z set)
	btst	#dz_bit,a6@(fpcr_enable)	//test fpcr for dz exc enabled
	bne	dz_ena_end
	bra	m_inf			//flogx always returns -inf
t_dz:
	fmovel	#0,fpsr			//clr status bits (z set)
	btst	#dz_bit,a6@(fpcr_enable)	//test fpcr for dz exc enabled
	bne	dz_ena
//
//	dz disabled
//
	btst	#sign_bit,a6@(etemp_ex)	//check sign for neg or pos
	beq	p_inf			//branch if pos sign

m_inf:
	fmovemx mns_inf,fp0-fp0		//load -inf
	bset	#neg_bit,a6@(fpsr_cc)	//set neg bit in fpsr
	bra	set_fpsr
p_inf:
	fmovemx pls_inf,fp0-fp0		//load +inf
set_fpsr:
	orl	#dzinf_mask,a6@(user_fpsr) //set i,dz,adz
	rts
//
//	dz enabled
//
dz_ena:
	btst	#sign_bit,a6@(etemp_ex)	//check sign for neg or pos
	beq	dz_ena_end
	bset	#neg_bit,a6@(fpsr_cc)	//set neg bit in fpsr
dz_ena_end:
	orl	#dzinf_mask,a6@(user_fpsr) //set i,dz,adz
	st	a6@(store_flg)
	rts
//
//	OPERR exception
//
//	if (operr trap disabled)
//		set FPSR exception status operr bit, condition code 
//		nan bit; Store default NAN into fp0
//		frestore the frame into the machine (done by unimp_hd)
//	
//	else (operr trap enabled)
//		set FPSR exception status operr bit, accrued operr bit
//		set flag to disable sto_res from corrupting fp register
//		frestore the frame into the machine (done by unimp_hd)
//
t_operr:
	orl	#opnan_mask,a6@(user_fpsr) //set nan, operr, aiop

	btst	#operr_bit,a6@(fpcr_enable) //test fpcr for operr enabled
	bne	op_ena

	fmovemx nan,fp0-fp0		//load default nan
	rts
op_ena:
	st	a6@(store_flg)		//do not corrupt destination
	rts

//
//	t_unfl --- UNFL exception
//
// This entry point is used by all routines requiring unfl, inex2,
// aunfl, and ainex to be set on exit.
//
// On entry, a0 points to the exceptional operand.  The final exceptional
// operand is built in FP_SCR1 and only the sign from the original operand
// is used.
//
t_unfl:
	clrl	a6@(fp_scr1)		//set exceptional operand to zero
	clrl	a6@(fp_scr1+4)
	clrl	a6@(fp_scr1+8)
	tstb	a0@			//extract sign from caller's exop
	bpl	unfl_signok
	bset	#sign_bit,a6@(fp_scr1)
unfl_signok:
	lea	a6@(fp_scr1),a0
	orl	#unfinx_mask,a6@(user_fpsr)
//					;set UNFL, INEX2, AUNFL, AINEX
unfl_con:
	btst	#unfl_bit,a6@(fpcr_enable)
	beq	unfl_dis

unfl_ena:
	bfclr	a6@(stag){#5:#3}		//clear wbtm66,wbtm1,wbtm0
	bset	#wbtemp15_bit,a6@(wb_byte) //set wbtemp15
	bset	#sticky_bit,a6@(sticky)	//set sticky bit

	bclr	#e1,a6@(e_byte)

unfl_dis:
	bfextu	a6@(fpcr_mode){#0:#2},d0	//get round precision
	
	bclr	#sign_bit,a0@(local_ex)
	sne	a0@(local_sgn)		//convert to internal ext format

	bsr	unf_sub			//returns ieee result at a0
//					;and sets FPSR_CC accordingly
	
	bfclr	a0@(local_sgn){#0:#8}	//convert back to ieee ext format
	beq	unfl_fin

	bset	#sign_bit,a0@(local_ex)
	bset	#sign_bit,a6@(fp_scr1)	//set sign bit of exc operand

unfl_fin:
	fmovemx a0@,fp0-fp0		//store result in fp0
	rts
	

//
//	t_ovfl2 --- OVFL exception (without inex2 returned)
//
// This entry is used by scale to force catastrophic overflow.  The
// ovfl, aovfl, and ainex bits are set, but not the inex2 bit.
//
t_ovfl2:
	orl	#ovfl_inx_mask,a6@(user_fpsr)
	movel	a6@(etemp),a6@(fp_scr1)
	movel	a6@(etemp_hi),a6@(fp_scr1+4)
	movel	a6@(etemp_lo),a6@(fp_scr1+8)
//
// Check for single or double round precision.  If single, check if
// the lower 40 bits of ETEMP are zero; if not, set inex2.  If double,
// check if the lower 21 bits are zero; if not, set inex2.
//
	moveb	a6@(fpcr_mode),d0
	andib	#0xc0,d0
	beq	t_work		//if extended, finish ovfl processing
	cmpib	#0x40,d0		//test for single
	bne	t_dbl
t_sgl:
	tstb	a6@(etemp_lo)
	bne	t_setinx2
	movel	a6@(etemp_hi),d0
	andil	#0xff,d0		//look at only lower 8 bits
	bne	t_setinx2
	bra	t_work
t_dbl:
	movel	a6@(etemp_lo),d0
	andil	#0x7ff,d0	//look at only lower 11 bits
	beq	t_work
t_setinx2:
	orl	#inex2_mask,a6@(user_fpsr)
	bra	t_work
//
//	t_ovfl --- OVFL exception
//
//** Note: the exc operand is returned in ETEMP.
//
t_ovfl:
	orl	#ovfinx_mask,a6@(user_fpsr)
t_work:
	btst	#ovfl_bit,a6@(fpcr_enable) //test fpcr for ovfl enabled
	beq	ovf_dis

ovf_ena:
	clrl	a6@(fp_scr1)		//set exceptional operand
	clrl	a6@(fp_scr1+4)
	clrl	a6@(fp_scr1+8)

	bfclr	a6@(stag){#5:#3}		//clear wbtm66,wbtm1,wbtm0
	bclr	#wbtemp15_bit,a6@(wb_byte) //clear wbtemp15
	bset	#sticky_bit,a6@(sticky)	//set sticky bit

	bclr	#e1,a6@(e_byte)
//					;fall through to disabled case

// For disabled overflow call 'ovf_r_k'.  This routine loads the
// correct result based on the rounding precision, destination
// format, rounding mode and sign.
//
ovf_dis:
	bsr	ovf_r_k			//returns unsigned etemp_ex
//					;and sets FPSR_CC accordingly.
	bfclr	a6@(etemp_sgn){#0:#8}	//fix sign
	beq	ovf_pos
	bset	#sign_bit,a6@(etemp_ex)
	bset	#sign_bit,a6@(fp_scr1)	//set exceptional operand sign
ovf_pos:
	fmovemx a6@(etemp),fp0-fp0		//move the result to fp0
	rts


//
//	INEX2 exception
//
// The inex2 and ainex bits are set.
//
t_inx2:
	orl	#inx2a_mask,a6@(user_fpsr) //set inex2, ainex
	rts

//
//	Force Inex2
//
// This routine is called by the transcendental routines to force
// the inex2 exception bits set in the FPSR.  If the underflow bit
// is set, but the underflow trap was not taken, the aunfl bit in
// the FPSR must be set.
//
t_frcinx:
	orl	#inx2a_mask,a6@(user_fpsr) //set inex2, ainex
	btst	#unfl_bit,a6@(fpsr_except) //test for unfl bit set
	beq	no_uacc1		//if clear, do not set aunfl
	bset	#aunfl_bit,a6@(fpsr_aexcept)
no_uacc1:
	rts

//
//	DST_NAN
//
// Determine if the destination nan is signalling or non-signalling,
// and set the FPSR bits accordingly.  See the MC68040 User's Manual 
// section 3.2.2.5 NOT-A-NUMBERS.
//
dst_nan:
	btst	#sign_bit,a6@(fptemp_ex) //test sign of nan
	beq	dst_pos			//if clr, it was positive
	bset	#neg_bit,a6@(fpsr_cc)	//set n bit
dst_pos:
	btst	#signan_bit,a6@(fptemp_hi) //check if signalling 
	beq	dst_snan		//branch if signalling

	fmovel	d1,fpcr			//restore user's rmode/prec
	fmovex a6@(fptemp),fp0		//return the non-signalling nan
//
// Check the source nan.  If it is signalling, snan will be reported.
//
	moveb	a6@(stag),d0
	andib	#0xe0,d0
	cmpib	#0x60,d0
	bne	no_snan
	btst	#signan_bit,a6@(etemp_hi) //check if signalling 
	bne	no_snan
	orl	#snaniop_mask,a6@(user_fpsr) //set nan, snan, aiop
no_snan:
	rts	

dst_snan:
	btst	#snan_bit,a6@(fpcr_enable) //check if trap enabled 
	beq	dst_dis			//branch if disabled

	orb	#nan_tag,a6@(dtag)	//set up dtag for nan
	st	a6@(store_flg)		//do not store a result
	orl	#snaniop_mask,a6@(user_fpsr) //set nan, snan, aiop
	rts

dst_dis:
	bset	#signan_bit,a6@(fptemp_hi) //set snan bit in sop 
	fmovel	d1,fpcr			//restore user's rmode/prec
	fmovex a6@(fptemp),fp0		//load non-sign nan 
	orl	#snaniop_mask,a6@(user_fpsr) //set nan, snan, aiop
	rts

//
//	SRC_NAN
//
// Determine if the source nan is signalling or non-signalling,
// and set the FPSR bits accordingly.  See the MC68040 User's Manual 
// section 3.2.2.5 NOT-A-NUMBERS.
//
src_nan:
	btst	#sign_bit,a6@(etemp_ex) //test sign of nan
	beq	src_pos			//if clr, it was positive
	bset	#neg_bit,a6@(fpsr_cc)	//set n bit
src_pos:
	btst	#signan_bit,a6@(etemp_hi) //check if signalling 
	beq	src_snan		//branch if signalling
	fmovel	d1,fpcr			//restore user's rmode/prec
	fmovex a6@(etemp),fp0		//return the non-signalling nan
	rts	

src_snan:
	btst	#snan_bit,a6@(fpcr_enable) //check if trap enabled 
	beq	src_dis			//branch if disabled
	bset	#signan_bit,a6@(etemp_hi) //set snan bit in sop 
	orb	#norm_tag,a6@(dtag)	//set up dtag for norm
	orb	#nan_tag,a6@(stag)	//set up stag for nan
	st	a6@(store_flg)		//do not store a result
	orl	#snaniop_mask,a6@(user_fpsr) //set nan, snan, aiop
	rts

src_dis:
	bset	#signan_bit,a6@(etemp_hi) //set snan bit in sop 
	fmovel	d1,fpcr			//restore user's rmode/prec
	fmovex a6@(etemp),fp0		//load non-sign nan 
	orl	#snaniop_mask,a6@(user_fpsr) //set nan, snan, aiop
	rts

//
// For all functions that have a denormalized input and that f(x)=x,
// this is the entry point
//
t_extdnrm:
	orl	#unfinx_mask,a6@(user_fpsr)
//					;set UNFL, INEX2, AUNFL, AINEX
	bra	xdnrm_con
//
// Entry point for scale with extended denorm.  The function does
// not set inex2, aunfl, or ainex.  
//
t_resdnrm:
	orl	#unfl_mask,a6@(user_fpsr)

xdnrm_con:
	btst	#unfl_bit,a6@(fpcr_enable)
	beq	xdnrm_dis

//
// If exceptions are enabled, the additional task of setting up WBTEMP
// is needed so that when the underflow exception handler is entered,
// the user perceives no difference between what the 040 provides vs.
// what the FPSP provides.
//
xdnrm_ena:
	movel	a0,a7@-

	movel	a0@(local_ex),a6@(fp_scr1)
	movel	a0@(local_hi),a6@(fp_scr1+4)
	movel	a0@(local_lo),a6@(fp_scr1+8)

	lea	a6@(fp_scr1),a0

	bclr	#sign_bit,a0@(local_ex)
	sne	a0@(local_sgn)		//convert to internal ext format
	tstw	a0@(local_ex)		//check if input is denorm
	beq	xdnrm_dn		//if so, skip nrm_set
	bsr	nrm_set			//normalize the result (exponent
//					;will be negative
xdnrm_dn:
	bclr	#sign_bit,a0@(local_ex)	//take off false sign
	bfclr	a0@(local_sgn){#0:#8}	//change back to ieee ext format
	beq	xdep
	bset	#sign_bit,a0@(local_ex)
xdep:	
	bfclr	a6@(stag){#5:#3}		//clear wbtm66,wbtm1,wbtm0
	bset	#wbtemp15_bit,a6@(wb_byte) //set wbtemp15
	bclr	#sticky_bit,a6@(sticky)	//clear sticky bit
	bclr	#e1,a6@(e_byte)
	movel	a7@+,a0
xdnrm_dis:
	bfextu	a6@(fpcr_mode){#0:#2},d0	//get round precision
	bne	not_ext			//if not round extended, store
//					;IEEE defaults
is_ext:
	btst	#sign_bit,a0@(local_ex)
	beq	xdnrm_store

	bset	#neg_bit,a6@(fpsr_cc)	//set n bit in fpsr_cc

	bra	xdnrm_store

not_ext:
	bclr	#sign_bit,a0@(local_ex)
	sne	a0@(local_sgn)		//convert to internal ext format
	bsr	unf_sub			//returns ieee result pointed by
//					;a0; sets FPSR_CC accordingly
	bfclr	a0@(local_sgn){#0:#8}	//convert back to ieee ext format
	beq	xdnrm_store
	bset	#sign_bit,a0@(local_ex)
xdnrm_store:
	fmovemx a0@,fp0-fp0		//store result in fp0
	rts

//
// This subroutine is used for dyadic operations that use an extended
// denorm within the kernel. The approach used is to capture the frame,
// fix/restore.
//
	.globl	t_avoid_unsupp
t_avoid_unsupp:
	link	a2,#-local_size		//so that a2 fpsph negative 
//					;offsets may be used
	fsave	a7@-
	tstb	a7@(1)			//check if idle, exit if so
	beq	idle_end
	btst	#e1,a2@(e_byte)		//check for an e1 exception if
//					;enabled, there is an unsupp
	beq	end_avun		//else, exit
	btst	#7,a2@(dtag)		//check for denorm destination
	beq	src_den			//else, must be a source denorm
//
// handle destination denorm
//
	lea	a2@(fptemp),a0
	btst	#sign_bit,a0@(local_ex)
	sne	a0@(local_sgn)		//convert to internal ext format
	bclr	#7,a2@(dtag)		//set dtag to norm
	bsr	nrm_set			//normalize result, exponent
//					;will become negative
	bclr	#sign_bit,a0@(local_ex)	//get rid of fake sign
	bfclr	a0@(local_sgn){#0:#8}	//convert back to ieee ext format
	beq	ck_src_den		//check if source is also denorm
	bset	#sign_bit,a0@(local_ex)
ck_src_den:
	btst	#7,a2@(stag)
	beq	end_avun
src_den:
	lea	a2@(etemp),a0
	btst	#sign_bit,a0@(local_ex)
	sne	a0@(local_sgn)		//convert to internal ext format
	bclr	#7,a2@(stag)		//set stag to norm
	bsr	nrm_set			//normalize result, exponent
//					;will become negative
	bclr	#sign_bit,a0@(local_ex)	//get rid of fake sign
	bfclr	a0@(local_sgn){#0:#8}	//convert back to ieee ext format
	beq	den_com
	bset	#sign_bit,a0@(local_ex)
den_com:
	moveb	#0xfe,a2@(cu_savepc)	//set continue frame
	clrw	a2@(nmnexc)		//clear nmnexc
	bclr	#e1,a2@(e_byte)
//	fmove.l	FPSR,FPSR_SHADOW(a2)
//	bset.b	#SFLAG,E_BYTE(a2)
//	bset.b	#XFLAG,T_BYTE(a2)
end_avun:
	frestore a7@+
	unlk	a2
	rts
idle_end:
	addl	#4,a7
	unlk	a2
	rts
	
