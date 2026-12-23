//
//	x_bsun.sa 3.3 7/1/91
//
//	fpsp_bsun --- FPSP handler for branch/set on unordered exception
//
//	Copy the PC to FPIAR to maintain 881/882 compatability
//
//	The real_bsun handler will need to perform further corrective
//	measures as outlined in the 040 User's Manual on pages
//	9-41f, section 9.8.3.
//

//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text

	
#include "fpsp.h"

	

	.globl	fpsp_bsun
fpsp_bsun:
//
	link		a6,#-local_size
	fsave		a7@-
	moveml		d0-d1/a0-a1,a6@(user_da)
	fmovemx	fp0-fp3,a6@(user_fp0)
	fmoveml	fpcr/fpsr/fpi,a6@(user_fpcr)

//
	movel		a6@(exc_pc),a6@(user_fpi)
//
	moveml		a6@(user_da),d0-d1/a0-a1
	fmovemx	a6@(user_fp0),fp0-fp3
	fmoveml	a6@(user_fpcr),fpcr/fpsr/fpi
	frestore	a7@+
	unlk		a6
	bra		real_bsun
//
	
