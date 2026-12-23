//
//	scale.sa 3.3 7/30/91
//
//	The entry point sSCALE computes the destination operand
//	scaled by the source operand.  If the absoulute value of
//	the source operand is (>= 2^14) an overflow or underflow
//	is returned.
//
//	The entry point sscale is called from do_func to emulate
//	the fscale unimplemented instruction.
//
//	Input: Double-extended destination operand in FPTEMP, 
//		double-extended source operand in ETEMP.
//
//	Output: The function returns scale(X,Y) to fp0.
//
//	Modifies: fp0.
//
//	Algorithm:
//		
//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text

	
#include "fpsp.h"

	
	
	
	

src_bnds:  .word	0x3fff,0x400c

//
// This entry point is used by the unimplemented instruction exception
// handler.
//
//
//
//	FSCALE
//
	.globl	sscale
sscale:
	fmovel		#0,fpcr		//clr user enabled exc
	clrl		d1
	movew		a6@(fptemp),d1	//get dest exponent
	smi		a6@(l_scr1)	//use l_scr1 to hold sign
	andil		#0x7fff,d1	//strip sign
	movew		a6@(etemp),d0	//check src bounds
	andiw		#0x7fff,d0	//clr sign bit
	cmp2w		src_bnds,d0
	bcc		src_in
	cmpiw		#0x400c,d0	//test for too large
	bge		src_out
//
// The source input is below 1, so we check for denormalized numbers
// and set unfl.
//
src_small:
	moveb		a6@(dtag),d0
	andib		#0xe0,d0
	tstb		d0
	beq		no_denorm
	st		a6@(store_flg)	//dest already contains result
	orl		#unfl_mask,a6@(user_fpsr) //set unfl
den_done:
	lea		a6@(fptemp),a0
	bra		t_resdnrm
no_denorm:
	fmovel		a6@(user_fpcr),fpcr
	fmovex		a6@(fptemp),fp0	//simply return dest
	rts


//
// Source is within 2^14 range.  To perform the int operation,
// move it to d0.
//
src_in:
	fmovex		a6@(etemp),fp0	//move in src for int
	fmovel		#rz_mode,fpcr	//force rz for src conversion
	fmovel		fp0,d0		//int src to d0
	fmovel		#0,fpsr		//clr status from above
	tstw		a6@(etemp)	//check src sign
	blt		src_neg
//
// Source is positive.  Add the src to the dest exponent.
// The result can be denormalized, if src = 0, or overflow,
// if the result of the add sets a bit in the upper word.
//
src_pos:
	tstw		d1		//check for denorm
	beq		dst_dnrm
	addl		d0,d1		//add src to dest exp
	beq		denorm		//if zero, result is denorm
	cmpil		#0x7fff,d1	//test for overflow
	bge		ovfl
	tstb		a6@(l_scr1)
	beq		spos_pos
	orw		#0x8000,d1
spos_pos:
	movew		d1,a6@(fptemp)	//result in fptemp
	fmovel		a6@(user_fpcr),fpcr
	fmovex		a6@(fptemp),fp0	//write result to fp0
	rts
ovfl:
	tstb		a6@(l_scr1)
	beq		sovl_pos
	orw		#0x8000,d1
sovl_pos:
	movew		a6@(fptemp),a6@(etemp)	//result in etemp
	movel		a6@(fptemp_hi),a6@(etemp_hi)
	movel		a6@(fptemp_lo),a6@(etemp_lo)
	bra		t_ovfl2

denorm:
	tstb		a6@(l_scr1)
	beq		den_pos
	orw		#0x8000,d1
den_pos:
	tstl		a6@(fptemp_hi)	//check j bit
	blt		nden_exit	//if set, not denorm
	movew		d1,a6@(etemp)	//input expected in etemp
	movel		a6@(fptemp_hi),a6@(etemp_hi)
	movel		a6@(fptemp_lo),a6@(etemp_lo)
	orl		#unfl_bit,a6@(user_fpsr)	//set unfl
	lea		a6@(etemp),a0
	bra		t_resdnrm
nden_exit:
	movew		d1,a6@(fptemp)	//result in fptemp
	fmovel		a6@(user_fpcr),fpcr
	fmovex		a6@(fptemp),fp0	//write result to fp0
	rts

//
// Source is negative.  Add the src to the dest exponent.
// (The result exponent will be reduced).  The result can be
// denormalized.
//
src_neg:
	addl		d0,d1		//add src to dest
	beq		denorm		//if zero, result is denorm
	blt		fix_dnrm	//if negative, result is 
//					;needing denormalization
	tstb		a6@(l_scr1)
	beq		sneg_pos
	orw		#0x8000,d1
sneg_pos:
	movew		d1,a6@(fptemp)	//result in fptemp
	fmovel		a6@(user_fpcr),fpcr
	fmovex		a6@(fptemp),fp0	//write result to fp0
	rts


//
// The result exponent is below denorm value.  Test for catastrophic
// underflow and force zero if true.  If not, try to shift the 
// mantissa right until a zero exponent exists.
//
fix_dnrm:
	cmpiw		#0xffc0,d1	//lower bound for normalization
	blt		fix_unfl	//if lower, catastrophic unfl
	movew		d1,d0		//use d0 for exp
	movel		d2,a7@-	//free d2 for norm
	movel		a6@(fptemp_hi),d1
	movel		a6@(fptemp_lo),d2
	clrl		a6@(l_scr2)
fix_loop:
	addw		#1,d0		//drive d0 to 0
	lsrl		#1,d1		//while shifting the
	roxrl		#1,d2		//mantissa to the right
	bcc		no_carry
	st		a6@(l_scr2)	//use l_scr2 to capture inex
no_carry:
	tstw		d0		//it is finished when
	blt		fix_loop	//d0 is zero or the mantissa
	tstb		a6@(l_scr2)
	beq		tst_zero
	orl		#unfl_inx_mask,a6@(user_fpsr)
//					;set unfl, aunfl, ainex
//
// Test for zero. If zero, simply use fmove to return +/- zero
// to the fpu.
//
tst_zero:
	clrw		a6@(fptemp_ex)
	tstb		a6@(l_scr1)	//test for sign
	beq		tst_con
	orw		#0x8000,a6@(fptemp_ex) //set sign bit
tst_con:
	movel		d1,a6@(fptemp_hi)
	movel		d2,a6@(fptemp_lo)
	movel		a7@+,d2
	tstl		d1
	bne		not_zero
	tstl		a6@(fptemp_lo)
	bne		not_zero
//
// Result is zero.  Check for rounding mode to set lsb.  If the
// mode is rp, and the zero is positive, return smallest denorm.
// If the mode is rm, and the zero is negative, return smallest
// negative denorm.
//
	btst		#5,a6@(fpcr_mode) //test if rm or rp
	beq		no_dir
	btst		#4,a6@(fpcr_mode) //check which one
	beq		zer_rm
zer_rp:
	tstb		a6@(l_scr1)	//check sign
	bne		no_dir		//if set, neg op, no inc
	movel		#1,a6@(fptemp_lo) //set lsb
	bra		sm_dnrm
zer_rm:
	tstb		a6@(l_scr1)	//check sign
	beq		no_dir		//if clr, neg op, no inc
	movel		#1,a6@(fptemp_lo) //set lsb
	orl		#neg_mask,a6@(user_fpsr) //set n
	bra		sm_dnrm
no_dir:
	fmovel		a6@(user_fpcr),fpcr
	fmovex		a6@(fptemp),fp0	//use fmove to set cc's
	rts

//
// The rounding mode changed the zero to a smallest denorm. Call 
// t_resdnrm with exceptional operand in ETEMP.
//
sm_dnrm:
	movel		a6@(fptemp_ex),a6@(etemp_ex)
	movel		a6@(fptemp_hi),a6@(etemp_hi)
	movel		a6@(fptemp_lo),a6@(etemp_lo)
	lea		a6@(etemp),a0
	bra		t_resdnrm

//
// Result is still denormalized.
//
not_zero:
	orl		#unfl_mask,a6@(user_fpsr) //set unfl
	tstb		a6@(l_scr1)	//check for sign
	beq		fix_exit
	orl		#neg_mask,a6@(user_fpsr) //set n
fix_exit:
	bra		sm_dnrm

	
//
// The result has underflowed to zero. Return zero and set
// unfl, aunfl, and ainex.
//
fix_unfl:
	orl		#unfl_inx_mask,a6@(user_fpsr)
	btst		#5,a6@(fpcr_mode) //test if rm or rp
	beq		no_dir2
	btst		#4,a6@(fpcr_mode) //check which one
	beq		zer_rm2
zer_rp2:
	tstb		a6@(l_scr1)	//check sign
	bne		no_dir2		//if set, neg op, no inc
	clrl		a6@(fptemp_ex)
	clrl		a6@(fptemp_hi)
	movel		#1,a6@(fptemp_lo) //set lsb
	bra		sm_dnrm		//return smallest denorm
zer_rm2:
	tstb		a6@(l_scr1)	//check sign
	beq		no_dir2		//if clr, neg op, no inc
	movew		#0x8000,a6@(fptemp_ex)
	clrl		a6@(fptemp_hi)
	movel		#1,a6@(fptemp_lo) //set lsb
	orl		#neg_mask,a6@(user_fpsr) //set n
	bra		sm_dnrm		//return smallest denorm

no_dir2:
	tstb		a6@(l_scr1)
	bge		pos_zero
neg_zero:
	clrl		a6@(fp_scr1)	//clear the exceptional operand
	clrl		a6@(fp_scr1+4)	//for gen_except
	clrl		a6@(fp_scr1+8)
	fmoves		#0b80000000,fp0	
	rts
pos_zero:
	clrl		a6@(fp_scr1)	//clear the exceptional operand
	clrl		a6@(fp_scr1+4)	//for gen_except
	clrl		a6@(fp_scr1+8)
	fmoves		#0b00000000,fp0
	rts

//
// The destination is a denormalized number.  It must be handled
// by first shifting the bits in the mantissa until it is normalized,
// then adding the remainder of the source to the exponent.
//
dst_dnrm:
	moveml		d2/d3,a7@-	
	movew		a6@(fptemp_ex),d1
	movel		a6@(fptemp_hi),d2
	movel		a6@(fptemp_lo),d3
dst_loop:
	tstl		d2		//test for normalized result
	blt		dst_norm	//exit loop if so
	tstl		d0		//otherwise, test shift count
	beq		dst_fin		//if zero, shifting is done
	subil		#1,d0		//dec src
	lsll		#1,d3
	roxll		#1,d2
	bra		dst_loop
//
// Destination became normalized.  Simply add the remaining 
// portion of the src to the exponent.
//
dst_norm:
	addw		d0,d1		//dst is normalized// add src
	tstb		a6@(l_scr1)
	beq		dnrm_pos
	orl		#0x8000,d1
dnrm_pos:
	movemw		d1,a6@(fptemp_ex)
	moveml		d2,a6@(fptemp_hi)
	moveml		d3,a6@(fptemp_lo)
	fmovel		a6@(user_fpcr),fpcr
	fmovex		a6@(fptemp),fp0
	moveml		a7@+,d2/d3
	rts

//
// Destination remained denormalized.  Call t_excdnrm with
// exceptional operand in ETEMP.
//
dst_fin:
	tstb		a6@(l_scr1)	//check for sign
	beq		dst_exit
	orl		#neg_mask,a6@(user_fpsr) //set n
	orl		#0x8000,d1
dst_exit:
	movemw		d1,a6@(etemp_ex)
	moveml		d2,a6@(etemp_hi)
	moveml		d3,a6@(etemp_lo)
	orl		#unfl_mask,a6@(user_fpsr) //set unfl
	moveml		a7@+,d2/d3
	lea		a6@(etemp),a0
	bra		t_resdnrm

//
// Source is outside of 2^14 range.  Test the sign and branch
// to the appropriate exception handler.
//
src_out:
	tstb		a6@(l_scr1)
	beq		scro_pos
	orl		#0x8000,d1
scro_pos:
	movel		a6@(fptemp_hi),a6@(etemp_hi)
	movel		a6@(fptemp_lo),a6@(etemp_lo)
	tstw		a6@(etemp)
	blt		res_neg
res_pos:
	movew		d1,a6@(etemp)	//result in etemp
	bra		t_ovfl2
res_neg:
	movew		d1,a6@(etemp)	//result in etemp
	lea		a6@(etemp),a0
	bra		t_unfl
	
