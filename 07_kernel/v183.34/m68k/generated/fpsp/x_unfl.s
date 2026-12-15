//
//	x_unfl.sa 3.4 7/1/91
//
//	fpsp_unfl --- FPSP handler for underflow exception
//
// Trap disabled results
//	For 881/2 compatibility, sw must denormalize the intermediate 
// result, then store the result.  Denormalization is accomplished 
// by taking the intermediate result (which is always normalized) and 
// shifting the mantissa right while incrementing the exponent until 
// it is equal to the denormalized exponent for the destination 
// format.  After denormalizatoin, the result is rounded to the 
// destination format.
//		
// Trap enabled results
// 	All trap disabled code applies.	In addition the exceptional 
// operand needs to made available to the user with a bias of $6000 
// added to the exponent.
//

//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text

	
#include "fpsp.h"

	
	
	
	
	
	
	
	
	
	

	.globl	fpsp_unfl
fpsp_unfl:
	link		a6,#-local_size
	fsave		a7@-
	moveml		d0-d1/a0-a1,a6@(user_da)
	fmovemx	fp0-fp3,a6@(user_fp0)
	fmoveml	fpcr/fpsr/fpi,a6@(user_fpcr)

//
	bsr		unf_res	//denormalize, round & store interm op
//
// If underflow exceptions are not enabled, check for inexact
// exception
//
	btst		#unfl_bit,a6@(fpcr_enable)
	beq		ck_inex

	btst		#e3,a6@(e_byte)
	beq		no_e3_1
//
// Clear dirty bit on dest resister in the frame before branching
// to b1238_fix.
//
	bfextu		a6@(cmdreg3b){#6:#3},d0	//get dest reg no
	bclr		d0,a6@(fpr_dirty_bits)	//clr dest dirty bit
	bsr		b1238_fix		//test for bug1238 case
	movel		a6@(user_fpsr),a6@(fpsr_shadow)
	orl		#sx_mask,a6@(e_byte)
no_e3_1:
	moveml		a6@(user_da),d0-d1/a0-a1
	fmovemx	a6@(user_fp0),fp0-fp3
	fmoveml	a6@(user_fpcr),fpcr/fpsr/fpi
	frestore	a7@+
	unlk		a6
	bra		real_unfl
//
// It is possible to have either inex2 or inex1 exceptions with the
// unfl.  If the inex enable bit is set in the FPCR, and either
// inex2 or inex1 occured, we must clean up and branch to the
// real inex handler.
//
ck_inex:
	moveb		a6@(fpcr_enable),d0
	andb		a6@(fpsr_except),d0
	andib		#0x3,d0
	beq		unfl_done

//
// Inexact enabled and reported, and we must take an inexact exception
//	
take_inex:
	btst		#e3,a6@(e_byte)
	beq		no_e3_2
//
// Clear dirty bit on dest resister in the frame before branching
// to b1238_fix.
//
	bfextu		a6@(cmdreg3b){#6:#3},d0	//get dest reg no
	bclr		d0,a6@(fpr_dirty_bits)	//clr dest dirty bit
	bsr		b1238_fix		//test for bug1238 case
	movel		a6@(user_fpsr),a6@(fpsr_shadow)
	orl		#sx_mask,a6@(e_byte)
no_e3_2:
	moveb		#inex_vec,a6@(exc_vec+1)
	moveml         a6@(user_da),d0-d1/a0-a1
	fmovemx        a6@(user_fp0),fp0-fp3
	fmoveml        a6@(user_fpcr),fpcr/fpsr/fpi
	frestore        a7@+
	unlk            a6
	bra		real_inex

unfl_done:
	bclr		#e3,a6@(e_byte)
	beq		e1_set		//if set then branch
//
// Clear dirty bit on dest resister in the frame before branching
// to b1238_fix.
//
	bfextu		a6@(cmdreg3b){#6:#3},d0		//get dest reg no
	bclr		d0,a6@(fpr_dirty_bits)	//clr dest dirty bit
	bsr		b1238_fix		//test for bug1238 case
	movel		a6@(user_fpsr),a6@(fpsr_shadow)
	orl		#sx_mask,a6@(e_byte)
	moveml		a6@(user_da),d0-d1/a0-a1
	fmovemx	a6@(user_fp0),fp0-fp3
	fmoveml	a6@(user_fpcr),fpcr/fpsr/fpi
	frestore	a7@+
	unlk		a6
	bra		fpsp_done
e1_set:
	moveml		a6@(user_da),d0-d1/a0-a1
	fmovemx	a6@(user_fp0),fp0-fp3
	fmoveml	a6@(user_fpcr),fpcr/fpsr/fpi
	unlk		a6
	bra		fpsp_done
//
//	unf_res --- underflow result calculation
//
unf_res:
	bsr		g_rndpr		//returns rnd_prec in d0 0=ext,
//					;1=sgl, 2=dbl
//					;we need the RND_PREC in the
//					;upper word for round
	movew		#0,a7@-	
	movew		d0,a7@-	//copy rnd_prec to stack
//
//
// If the exception bit set is E3, the exceptional operand from the
// fpu is in WBTEMP; else it is in FPTEMP.
//
	btst		#e3,a6@(e_byte)
	beq		unf_e1
unf_e3:
	lea		a6@(wbtemp),a0	//a0 now points to operand
//
// Test for fsgldiv and fsglmul.  If the inst was one of these, then
// force the precision to extended for the denorm routine.  Use
// the user's precision for the round routine.
//
	movew		a6@(cmdreg3b),d1	//check for fsgldiv or fsglmul
	andiw		#0x7f,d1
	cmpiw		#0x30,d1		//check for sgldiv
	beq		unf_sgl
	cmpiw		#0x33,d1		//check for sglmul
	bne		unf_cont	//if not, use fpcr prec in round
unf_sgl:
	clrl		d0
	movew		#0x1,a7@	//override g_rndpr precision
//					;force single
	bra		unf_cont
unf_e1:
	lea		a6@(fptemp),a0	//a0 now points to operand
unf_cont:
	bclr		#sign_bit,a0@(local_ex)	//clear sign bit
	sne		a0@(local_sgn)		//store sign

	bsr		denorm		//returns denorm, a0 points to it
//
// WARNING:
//				;d0 has guard,round sticky bit
//				;make sure that it is not corrupted
//				;before it reaches the round subroutine
//				;also ensure that a0 isn't corrupted

//
// Set up d1 for round subroutine d1 contains the PREC/MODE
// information respectively on upper/lower register halves.
//
	bfextu		a6@(fpcr_mode){#2:#2},d1	//get mode from fpcr
//						;mode in lower d1
	addl		a7@+,d1		//merge prec/mode
//
// WARNING: a0 and d0 are assumed to be intact between the denorm and
// round subroutines. All code between these two subroutines
// must not corrupt a0 and d0.
//
//
// Perform Round	
//	Input:		a0 points to input operand
//			d0{31:29} has guard, round, sticky
//			d1{01:00} has rounding mode
//			d1{17:16} has rounding precision
//	Output:		a0 points to rounded operand
//

	bsr		round		//returns rounded denorm at (a0)
//
// Differentiate between store to memory vs. store to register
//
unf_store:
	bsr		g_opcls		//returns opclass in d0{#2:#0}
	cmpib		#0x3,d0
	bne		not_opc011
//
// At this point, a store to memory is pending
//
opc011:
	bsr		g_dfmtou
	tstb		d0
	beq		ext_opc011	//if extended, do not subtract
// 				;If destination format is sgl/dbl, 
	tstb		a0@(local_hi)	//if rounded result is normal,don't
//					;subtract
	bmi		ext_opc011
	subqw		#1,a0@(local_ex)	//account for denorm bias vs
//				;normalized bias
//				;          normalized   denormalized
//				;single       $7f           $7e
//				;double       $3ff          $3fe
//
ext_opc011:
	bsr		store		//stores to memory
	bra		unf_done	//finish up

//
// At this point, a store to a float register is pending
//
not_opc011:
	bsr		store	//stores to float register
//				;a0 is not corrupted on a store to a
//				;float register.
//
// Set the condition codes according to result
//
	tstl		a0@(local_hi)	//check upper mantissa
	bne		ck_sgn
	tstl		a0@(local_lo)	//check lower mantissa
	bne		ck_sgn
	bset		#z_bit,a6@(fpsr_cc) //set condition codes if zero
ck_sgn:
	btst 		#sign_bit,a0@(local_ex)	//check the sign bit
	beq		unf_done
	bset		#neg_bit,a6@(fpsr_cc)

//
// Finish.  
//
unf_done:
	btst		#inex2_bit,a6@(fpsr_except)
	beq		no_aunfl
	bset		#aunfl_bit,a6@(fpsr_aexcept)
no_aunfl:
	rts

	
