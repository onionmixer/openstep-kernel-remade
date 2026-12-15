//
//	x_ovfl.sa 3.5 7/1/91
//
//	fpsp_ovfl --- FPSP handler for overflow exception
//
//	Overflow occurs when a floating-point intermediate result is
//	too large to be represented in a floating-point data register,
//	or when storing to memory, the contents of a floating-point
//	data register are too large to be represented in the
//	destination format.
//		
// Trap disabled results
//
// If the instruction is move_out, then garbage is stored in the
// destination.  If the instruction is not move_out, then the
// destination is not affected.  For 68881 compatibility, the
// following values should be stored at the destination, based
// on the current rounding mode:
//
//  RN	Infinity with the sign of the intermediate result.
//  RZ	Largest magnitude number, with the sign of the
//	intermediate result.
//  RM   For pos overflow, the largest pos number. For neg overflow,
//	-infinity
//  RP   For pos overflow, +infinity. For neg overflow, the largest
//	neg number
//
// Trap enabled results
// All trap disabled code applies.  In addition the exceptional
// operand needs to be made available to the users exception handler
// with a bias of $6000 subtracted from the exponent.
//
//

//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text

	
#include "fpsp.h"

	
	
	
	
	
	
	
	

	.globl	fpsp_ovfl
fpsp_ovfl:
	link		a6,#-local_size
	fsave		a7@-
	moveml		d0-d1/a0-a1,a6@(user_da)
	fmovemx	fp0-fp3,a6@(user_fp0)
	fmoveml	fpcr/fpsr/fpi,a6@(user_fpcr)

//
//	The 040 doesn't set the AINEX bit in the FPSR, the following
//	line temporarily rectifies this error.
//
	bset	#ainex_bit,a6@(fpsr_aexcept)
//
	bsr	ovf_adj		//denormalize, round & store interm op
//
//	if overflow traps not enabled check for inexact exception
//
	btst	#ovfl_bit,a6@(fpcr_enable)
	beq	ck_inex	
//
	btst		#e3,a6@(e_byte)
	beq		no_e3_1
	bfextu		a6@(cmdreg3b){#6:#3},d0	//get dest reg no
	bclr		d0,a6@(fpr_dirty_bits)	//clr dest dirty bit
	bsr		b1238_fix
	movel		a6@(user_fpsr),a6@(fpsr_shadow)
	orl		#sx_mask,a6@(e_byte)
no_e3_1:
	moveml		a6@(user_da),d0-d1/a0-a1
	fmovemx	a6@(user_fp0),fp0-fp3
	fmoveml	a6@(user_fpcr),fpcr/fpsr/fpi
	frestore	a7@+
	unlk		a6
	bra		real_ovfl
//
// It is possible to have either inex2 or inex1 exceptions with the
// ovfl.  If the inex enable bit is set in the FPCR, and either
// inex2 or inex1 occured, we must clean up and branch to the
// real inex handler.
//
ck_inex:
//	move.b		FPCR_ENABLE(a6),d0
//	and.b		FPSR_EXCEPT(a6),d0
//	andi.b		#$3,d0
	btst		#inex2_bit,a6@(fpcr_enable)
	beq		ovfl_exit
//
// Inexact enabled and reported, and we must take an inexact exception.
//
take_inex:
	btst		#e3,a6@(e_byte)
	beq		no_e3_2
	bfextu		a6@(cmdreg3b){#6:#3},d0	//get dest reg no
	bclr		d0,a6@(fpr_dirty_bits)	//clr dest dirty bit
	bsr		b1238_fix
	movel		a6@(user_fpsr),a6@(fpsr_shadow)
	orl		#sx_mask,a6@(e_byte)
no_e3_2:
	moveb		#inex_vec,a6@(exc_vec+1)
	moveml		a6@(user_da),d0-d1/a0-a1
	fmovemx	a6@(user_fp0),fp0-fp3
	fmoveml	a6@(user_fpcr),fpcr/fpsr/fpi
	frestore	a7@+
	unlk		a6
	bra		real_inex
	
ovfl_exit:
	bclr	#e3,a6@(e_byte)	//test and clear e3 bit
	beq	e1_set
//
// Clear dirty bit on dest resister in the frame before branching
// to b1238_fix.
//
	bfextu		a6@(cmdreg3b){#6:#3},d0	//get dest reg no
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
//	ovf_adj
//
ovf_adj:
//
// Have a0 point to the correct operand. 
//
	btst	#e3,a6@(e_byte)	//test e3 bit
	beq	ovf_e1

	lea	a6@(wbtemp),a0
	bra	ovf_com
ovf_e1:
	lea	a6@(etemp),a0

ovf_com:
	bclr	#sign_bit,a0@(local_ex)
	sne	a0@(local_sgn)

	bsr	g_opcls		//returns opclass in d0
	cmpiw	#3,d0		//check for opclass3
	bne	not_opc011

//
// FPSR_CC is saved and restored because ovf_r_x3 affects it. The
// CCs are defined to be 'not affected' for the opclass3 instruction.
//
	moveb	a6@(fpsr_cc),a6@(l_scr1)
 	bsr	ovf_r_x3	//returns a0 pointing to result
	moveb	a6@(l_scr1),a6@(fpsr_cc)
	bra	store		//stores to memory or register
	
not_opc011:
	bsr	ovf_r_x2	//returns a0 pointing to result
	bra	store		//stores to memory or register

	
