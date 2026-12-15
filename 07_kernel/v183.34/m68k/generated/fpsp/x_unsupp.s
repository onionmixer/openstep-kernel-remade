//
//	x_unsupp.sa 3.3 7/1/91
//
//	fpsp_unsupp --- FPSP handler for unsupported data type exception
//
// Trap vector #55	(See table 8-1 Mc68030 User's manual).	
// Invoked when the user program encounters a data format (packed) that
// hardware does not support or a data type (denormalized numbers or un-
// normalized numbers).
// Normalizes denorms and unnorms, unpacks packed numbers then stores 
// them back into the machine to let the 040 finish the operation.  
//
// Unsupp calls two routines:
// 	1. get_op -  gets the operand(s)
// 	2. res_func - restore the function back into the 040 or
// 			if fmove.p fpm,<ea> then pack source (fpm)
// 			and store in users memory <ea>.
//
//  Input: Long fsave stack frame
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

	
	
	
	

	.globl	fpsp_unsupp
fpsp_unsupp:
//
	link		a6,#-local_size
	fsave		a7@-
	moveml		d0-d1/a0-a1,a6@(user_da)
	fmovemx	fp0-fp3,a6@(user_fp0)
	fmoveml	fpcr/fpsr/fpi,a6@(user_fpcr)


	moveb		a7@,a6@(ver_tmp) //save version number
	moveb		a7@,d0		//test for valid version num
	andib		#0xf0,d0		//test for 0x4x
	cmpib		#ver_4,d0	//must be 0x4x or exit
	bne		fpsp_fmt_error

	fmovel		#0,fpsr		//clear all user status bits
	fmovel		#0,fpcr		//clear all user control bits
//
//	The following lines are used to ensure that the FPSR
//	exception byte and condition codes are clear before proceeding,
//	except in the case of fmove, which leaves the cc's intact.
//
unsupp_con:
	movel		a6@(user_fpsr),d1
	btst		#5,a6@(cmdreg1b)	//looking for fmove out
	bne		fmove_con
	andl		#0xff00ff,d1	//clear all but aexcs and qbyte
	bra		end_fix
fmove_con:
	andl		#0x0fff40ff,d1	//clear all but cc's, snan bit, aexcs, and qbyte
end_fix:
	movel		d1,a6@(user_fpsr)

	st		a6@(uflg_tmp)	//set flag for unsupp data

	bsr		get_op		//everything okay, go get operand(s)
	bsr		res_func	//fix up stack frame so can restore it
	clrl		a7@-
	moveb		a6@(ver_tmp),a7@ //move idle fmt word to top of stack
	bra		gen_except
//
	
