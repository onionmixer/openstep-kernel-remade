//
//	x_unimp.sa 3.3 7/1/91
//
//	fpsp_unimp --- FPSP handler for unimplemented instruction	
//	exception.
//
// Invoked when the user program encounters a floating-point
// op-code that hardware does not support.  Trap vector# 11
// (See table 8-1 MC68030 User's Manual).
//
// 
// Note: An fsave for an unimplemented inst. will create a short
// fsave stack.
//
//  Input: 1. Six word stack frame for unimplemented inst, four word
//            for illegal
//            (See table 8-7 MC68030 User's Manual).
//         2. Unimp (short) fsave state frame created here by fsave
//            instruction.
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

	
	
	
	
	

	.globl	fpsp_unimp
	.globl	uni_2
fpsp_unimp:
	link		a6,#-local_size
	fsave		a7@-
uni_2:
	moveml		d0-d1/a0-a1,a6@(user_da)
	fmovemx	fp0-fp3,a6@(user_fp0)
	fmoveml	fpcr/fpsr/fpi,a6@(user_fpcr)
	moveb		a7@,d0		//test for valid version num
	andib		#0xf0,d0		//test for 0x4x
	cmpib		#ver_4,d0	//must be 0x4x or exit
	bne		fpsp_fmt_error
//
//	Temporary D25B Fix
//	The following lines are used to ensure that the FPSR
//	exception byte and condition codes are clear before proceeding
//
	movel		a6@(user_fpsr),d0
	andl		#0xff,d0	//clear all but accrued exceptions
	movel		d0,a6@(user_fpsr)
	fmovel		#0,fpsr //clear all user bits
	fmovel		#0,fpcr	//clear all user exceptions for fpsp

	clrb		a6@(uflg_tmp)	//clr flag for unsupp data

	bsr		get_op		//go get operand(s)
	clrb		a6@(store_flg)
	bsr		do_func		//do the function
	fsave		a7@-		//capture possible exc state
	tstb		a6@(store_flg)
	bne		no_store	//if store_flg is set, no store
	bsr		sto_res		//store the result in user space
no_store:
	bra		gen_except	//post any exceptions and return

	
