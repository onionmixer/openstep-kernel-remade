//
//	x_fline.sa 3.3 1/10/91
//
//	fpsp_fline --- FPSP handler for fline exception
//
//	First determine if the exception is one of the unimplemented
//	floating point instructions.  If so, let fpsp_unimp handle it.
//	Next, determine if the instruction is an fmovecr with a non-zero
//	<ea> field.  If so, handle here and return.  Otherwise, it
//	must be a real F-line exception.
//

//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text

	
#include "fpsp.h"

	
	
	
	
	

	.globl	fpsp_fline
fpsp_fline:
//
//	check for unimplemented vector first.  Use EXC_VEC-4 because
//	the equate is valid only after a 'link a6' has pushed one more
//	long onto the stack.
//
	cmpw	#unimp_vec,a7@(exc_vec-4)
	beq	fpsp_unimp

//
//	fmovecr with non-zero <ea> handling here
//
	subl	#4,a7		//4 accounts for 2-word difference
//				;between six word frame (unimp) and
//				;four word frame
	link	a6,#-local_size
	fsave	a7@-
	moveml	d0-d1/a0-a1,a6@(user_da)
	moveal	a6@(exc_pc+4),a0	//get address of fline instruction
	lea	a6@(l_scr1),a1	//use l_scr1 as scratch
	movel	#4,d0
	addl	#4,a6		//to offset the subl #4,a7 above so that
//				;a6 can point correctly to the stack frame 
//				;before branching to mem_read
	bsr	mem_read
	subl	#4,a6
	movel	a6@(l_scr1),d0	//d0 contains the fline and command word
	bfextu	d0{#4:#3},d1	//extract coprocessor id
	cmpib	#1,d1		//check if cpid=1
	bne	not_mvcr	//exit if not
	bfextu	d0{#16:#6},d1
	cmpib	#0x17,d1		//check if it is an fmovecr encoding
	bne	not_mvcr	
//				;if an FMOVECR instruction, fix stack
//				;and go to FPSP_UNIMP
fix_stack:
	cmpib	#ver_40,a7@	//test for orig unimp frame
	bne	ck_rev
	subl	#unimp_40_size-4,a7 //emulate an orig fsave
	moveb	#ver_40,a7@
	moveb	#unimp_40_size-4,a7@(1)
	clrw	a7@(2)
	bra	fix_con
ck_rev:
	cmpib	#ver_41,a7@	//test for rev unimp frame
	bne	fpsp_fmt_error	//if not 0x40 or 0x41, exit with error
	subl	#unimp_41_size-4,a7 //emulate a rev fsave
	moveb	#ver_41,a7@
	moveb	#unimp_41_size-4,a7@(1)
	clrw	a7@(2)
fix_con:
	movew	a6@(exc_sr+4),a6@(exc_sr) //move stacked sr to new position
	movel	a6@(exc_pc+4),a6@(exc_pc) //move stacked pc to new position
	fmovel	a6@(exc_pc),fpi //point fpi to fline inst
	movel	#4,d1
	addl	d1,a6@(exc_pc)	//increment stacked pc value to next inst
	movew	#0x202c,a6@(exc_vec) //reformat vector to unimp
	clrl	a6@(exc_ea)	//clear the exc_ea field
	movew	d0,a6@(cmdreg1b) //move the lower word into cmdreg1b
	clrl	a6@(e_byte)
	bset	#uflag,a6@(t_byte)
	moveml	a6@(user_da),d0-d1/a0-a1 //restore data registers
	bra	uni_2

not_mvcr:
	moveml	a6@(user_da),d0-d1/a0-a1 //restore data registers
	frestore a7@+
	unlk	a6
	addl	#4,a7
	bra	real_fline

	
