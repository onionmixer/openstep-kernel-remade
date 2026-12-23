//
//	skeleton.sa 3.2 4/26/91
//
//	This file contains code that is system dependent and will
//	need to be modified to install the FPSP.
//
//	Each entry point for exception 'xxxx' begins with a 'jmp fpsp_xxxx'.
//	Put any target system specific handling that must be done immediately
//	before the jump instruction.  If there no handling necessary, then
//	the 'fpsp_xxxx' handler entry point should be placed in the exception
//	table so that the 'jmp' can be eliminated. If the FPSP determines that the
//	exception is one that must be reported then there will be a
//	return from the package by a 'jmp real_xxxx'.  At that point
//	the machine state will be identical to the state before
//	the FPSP was entered.  In particular, whatever condition
//	that caused the exception will still be pending when the FPSP
//	package returns.  Thus, there will be system specific code
//	to handle the exception.
//
//	If the exception was completely handled by the package, then
//	the return will be via a 'jmp fpsp_done'.  Unless there is 
//	OS specific work to be done (such as handling a context switch or
//	interrupt) the user program can be resumed via 'rte'.
//
//	In the following skeleton code, some typical 'real_xxxx' handling
//	code is shown.  This code may need to be moved to an appropriate
//	place in the target system, or rewritten.
//	

//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.data
//
//	The following counters are used for standalone testing
//
sigunimp: 	.int	0
sigbsun: 		.int	0
siginex: 		.int	0
sigdz: 		.int	0
sigunfl: 		.int	0
sigovfl: 		.int	0
sigoperr: 	.int	0
sigsnan: 		.int	0
sigunsupp: 	.int	0

	.text

	
#include "fpsp.h"

	

#if	NeXT
//
//	For 68882, set bit 27 of BIU in FSAVE frame as required by
//	section 5.2.2 of 881/882 user's manual.
//
fp882_trap:
	movel		d0,sp@-
	fsave		sp@-
	moveb		sp@,d0
	beq		null
	clrl		d0
	moveb		sp@(1),d0
	bset		#3,sp@(d0)
null:
	frestore	sp@+
	movel		sp@+,d0
	jmp		std_trap
#endif	NeXT

//
//	Divide by Zero exception
//
//	All dz exceptions are 'real', hence no fpsp_dz entry point.
//
	.globl	dz
	.globl	real_dz
dz:
#if	NeXT
	cmpb		#0,_cpu_type
	bne		1f
	jmp		fp882_trap
1:
#endif	NeXT
real_dz:
	link		a6,#-local_size
	fsave		sp@-
	bclr		#e1,a6@(e_byte)
	frestore	sp@+
	unlk		a6

	addl	#1,sigdz		//for standalone testing

#if	NeXT
	jmp		std_trap
#else	NeXT
	rte
#endif	NeXT

//
//	Inexact exception
//
//	All inexact exceptions are real, but the 'real' handler
//	will probably want to clear the pending exception.
//	The provided code will clear the E3 exception (if pending), 
//	otherwise clear the E1 exception.  The frestore is not really
//	necessary for E1 exceptions.
//
// Code following the 'inex' label is to handle bug #1232.  In this
// bug, if an E1 snan, ovfl, or unfl occured, and the process was
// swapped out before taking the exception, the exception taken on
// return was inex, rather than the correct exception.  The snan, ovfl,
// and unfl exception to be taken must not have been enabled.  The
// fix is to check for E1, and the existence of one of snan, ovfl,
// or unfl bits set in the fpsr.  If any of these are set, branch
// to the appropriate  handler for the exception in the fpsr.  Note
// that this fix is only for d43b parts, and is skipped if the
// version number is not $40.
// 
//
	.globl	real_inex
	.globl	inex
inex:
#if	NeXT
	cmpb		#0,_cpu_type
	bne		1f
	jmp		fp882_trap
1:
#endif	NeXT
	link		a6,#-local_size
	fsave		sp@-
	cmpib		#ver_40,sp@		//test version number
	bne		not_fmt40
	fmovel		fpsr,sp@-
	btst		#e1,a6@(e_byte)		//test for e1 set
	beq		not_b1232
	btst		#snan_bit,sp@(2) //test for snan
	beq		inex_ckofl
	addl		#4,sp
	frestore	sp@+
	unlk		a6
	bra		snan
inex_ckofl:
	btst		#ovfl_bit,sp@(2) //test for ovfl
	beq		inex_ckufl 
	addl		#4,sp
	frestore	sp@+
	unlk		a6
	bra		ovfl
inex_ckufl:
	btst		#unfl_bit,sp@(2) //test for unfl
	beq		not_b1232
	addl		#4,sp
	frestore	sp@+
	unlk		a6
	bra		unfl

//
// We do not have the bug 1232 case.  Clean up the stack and call
// real_inex.
//
not_b1232:
	addl		#4,sp
	frestore	sp@+
	unlk		a6

real_inex:

	addl		#1,siginex		//for standalone testing

	link		a6,#-local_size
	fsave		sp@-
not_fmt40:
	bclr		#e3,a6@(e_byte)		//clear and test e3 flag
	beq		inex_cke1
//
// Clear dirty bit on dest resister in the frame before branching
// to b1238_fix.
//
	moveml		d0/d1,a6@(user_da)
	bfextu		a6@(cmdreg1b){#6:#3},d0		//get dest reg no
	bclr		d0,a6@(fpr_dirty_bits)	//clr dest dirty bit
	bsr		b1238_fix		//test for bug1238 case
	moveml		a6@(user_da),d0/d1
	bra		inex_done
inex_cke1:
	bclr		#e1,a6@(e_byte)
inex_done:
	frestore	sp@+
	unlk		a6
#if	NeXT
	jmp		std_trap
#else	NeXT
	rte
#endif	NeXT
	
//
//	Overflow exception
//
	
	.globl	real_ovfl
	.globl	ovfl
ovfl:
#if	NeXT
	cmpb		#0,_cpu_type
	bne		1f
	jmp		fp882_trap
1:
#endif	NeXT
	jmp	fpsp_ovfl
real_ovfl:

	addl		#1,sigovfl		//for standalone testing

	link		a6,#-local_size
	fsave		sp@-
	bclr		#e3,a6@(e_byte)		//clear and test e3 flag
	bne		ovfl_done
	bclr		#e1,a6@(e_byte)
ovfl_done:
	frestore	sp@+
	unlk		a6
#if	NeXT
	jmp		std_trap
#else	NeXT
	rte
#endif	NeXT
	
//
//	Underflow exception
//
	
	.globl	real_unfl
	.globl	unfl
unfl:
#if	NeXT
	cmpb		#0,_cpu_type
	bne		1f
	jmp		fp882_trap
1:
#endif	NeXT
	jmp	fpsp_unfl
real_unfl:

	addl		#1,sigunfl		//for standalone testing

	link		a6,#-local_size
	fsave		sp@-
	bclr		#e3,a6@(e_byte)		//clear and test e3 flag
	bne		unfl_done
	bclr		#e1,a6@(e_byte)
unfl_done:
	frestore	sp@+
	unlk		a6
#if	NeXT
	jmp		std_trap
#else	NeXT
	rte
#endif	NeXT
	
//
//	Signalling NAN exception
//
	
	.globl	real_snan
	.globl	snan
snan:
#if	NeXT
	cmpb		#0,_cpu_type
	bne		1f
	jmp		fp882_trap
1:
#endif	NeXT
	jmp	fpsp_snan
real_snan:
	link		a6,#-local_size
	fsave		sp@-
	bclr		#e1,a6@(e_byte)	//snan is always an e1 exception
	frestore	sp@+
	unlk		a6

	addl		#1,sigsnan		//for standalone testing
#if	NeXT
	jmp		std_trap
#else	NeXT
	rte
#endif	NeXT
	
//
//	Operand Error exception
//
	
	.globl	real_operr
	.globl	operr
operr:
#if	NeXT
	cmpb		#0,_cpu_type
	bne		1f
	jmp		fp882_trap
1:
#endif	NeXT
	jmp	fpsp_operr
real_operr:
	link		a6,#-local_size
	fsave		sp@-
	bclr		#e1,a6@(e_byte)	//operr is always an e1 exception
	frestore	sp@+
	unlk		a6

	addl		#1,sigoperr		//for standalone testing

#if	NeXT
	jmp		std_trap
#else	NeXT
	rte
#endif	NeXT
	
//
//	BSUN exception
//
//	This sample handler simply clears the nan bit in the FPSR.
//
	
	.globl	real_bsun
	.globl	bsun
bsun:
#if	NeXT
	cmpb		#0,_cpu_type
	bne		1f
	movel		d0,sp@-
	fsave		sp@-
	moveb		sp@,d0
	beq		bsun_null
	clrl		d0
	moveb		sp@(1),d0
	bset		#3,sp@(d0)
	fmovel		fpsr,sp@-
	bclr		#nan_bit,sp@
	fmovel		sp@+,fpsr
bsun_null:
	frestore	sp@+
	movel		sp@+,d0
	jmp		std_trap
1:
#endif	NeXT
	jmp		fpsp_bsun
real_bsun:
	link		a6,#-local_size
	fsave		sp@-
	bclr		#e1,a6@(e_byte)	//bsun is always an e1 exception
	fmovel		fpsr,sp@-
	bclr		#nan_bit,sp@
	fmovel		sp@+,fpsr
	frestore	sp@+
	unlk		a6

	addl		#1,sigbsun		//for standalone testing

#if	NeXT
	jmp		std_trap
#else	NeXT
	rte
#endif	NeXT

//
//	F-line exception
//
//	A 'real' F-line exception is one that the FPSP isn't supposed to 
//	handle. E.g. an instruction with a co-processor ID that is not 1.
//
//
	
	.globl	real_fline
	.globl	fline
fline:
#if	NeXT
	cmpb	#0,_cpu_type
	bne	1f
real_fline:
	jmp	std_trap
1:
	jmp	fpsp_fline
#else	NeXT
	jmp	fpsp_fline
real_fline:

	addl		#1,sigunimp		//for standalone testing

	rte
#endif	NeXT

//
//	Unsupported data type exception
//
	
#if	NeXT
#else	NeXT
	.globl	real_unsupp
#endif	NeXT
	.globl	unsupp
unsupp:
#if	NeXT
	cmpb		#0,_cpu_type
	bne		1f
	jmp		std_trap
1:
#endif	NeXT
	jmp	fpsp_unsupp
#if	NeXT
#else	NeXT
real_unsupp:
	link		a6,#-local_size
	fsave		sp@-
	bclr		#e1,a6@(e_byte)	//unsupp is always an e1 exception
	frestore	sp@+
	unlk		a6

	addl		#1,sigunsupp		//for standalone testing

	rte
#endif	NeXT

//
//	Trace exception
//
	.globl	real_trace
real_trace:
#if	NeXT
//	Actually call trace handler via vector table
	subl	 #8,a7			//allocate work space
	movel	 a0,a7@		//save a0
	movec	 vbr,a0			//get current exception table base addr
	movel	 a0@(0x24),a7@(4)		//get trace handler addr & put on stack
	moveal	 a7@+,a0		//restore a0
	rts				//go //to trap handler (trust me)
#else	NeXT
	rte
#endif	NeXT

//
//	fpsp_fmt_error --- exit point for frame format error
//
//	The fpu stack frame does not match the frames existing
//	or planned at the time of this writing.  The fpsp is
//	unable to handle frame sizes not in the following
//	version:size pairs:
//
//	{4060, 4160} - busy frame
//	{4028, 4130} - unimp frame
//	{4000, 4100} - idle frame
//
//	This entry point simply holds an f-line illegal value.  
//	Replace this with a call to your kernel panic code or
//	code to handle future revisions of the fpu.
//
	.globl	fpsp_fmt_error
fpsp_fmt_error:

#if	NeXT
	jmp	fpsp_frame_err
#else	NeXT
	.int	0xf27f0000	//f-line illegal 
#endif	NeXT

#if	NeXT
//
//	See next/locore.s for this routine.
//
#else	NeXT
//
//	fpsp_done --- FPSP exit point
//
//	The exception has been handled by the package and we are ready
//	to return to user mode, but there may be OS specific code
//	to execute before we do.  If there is, do it now.
//
//
	.globl	fpsp_done
fpsp_done:
	rte
#endif	NeXT

//
//	mem_write --- write to user or supervisor address space
//
// Writes to memory while in supervisor mode.  copyout accomplishes
// this via a 'moves' instruction.  copyout is a UNIX SVR3 (and later) function.
// If you don't have copyout, use the local copy of the function below.
//
//	a0 - supervisor source address
//	a1 - user destination address
//	d0 - number of bytes to write (maximum count is 12)
//
// The supervisor source address is guaranteed to point into the supervisor
// stack.  The result is that a UNIX
// process is allowed to sleep as a consequence of a page fault during
// copyout.  The probability of a page fault is exceedingly small because
// the 68040 always reads the destination address and thus the page
// faults should have already been handled.
//
// If the EXC_SR shows that the exception was from supervisor space,
// then just do a dumb (and slow) memory move.  In a UNIX environment
// there shouldn't be any supervisor mode floating point exceptions.
//
	.globl	mem_write
mem_write:
	btst	#5,a6@(exc_sr)	//check for supervisor state
	beq	user_write
super_write:
	moveb	a0@+,a1@+
	subql	#1,d0
	bne	super_write
	rts
user_write:
	movel	d1,sp@-	//preserve d1 just in case
	movel	d0,sp@-
	movel	a1,sp@-
	movel	a0,sp@-
	jsr		_copyout	//plan 1128: the kernel's copyout
	addw	#12,sp
	movel	sp@+,d1
	rts
//
//	mem_read --- read from user or supervisor address space
//
// Reads from memory while in supervisor mode.  copyin accomplishes
// this via a 'moves' instruction.  copyin is a UNIX SVR3 (and later) function.
// If you don't have copyin, use the local copy of the function below.
//
// The FPSP calls mem_read to read the original F-line instruction in order
// to extract the data register number when the 'Dn' addressing mode is
// used.
//
//Input:
//	a0 - user source address
//	a1 - supervisor destination address
//	d0 - number of bytes to read (maximum count is 12)
//
// Like mem_write, mem_read always reads with a supervisor 
// destination address on the supervisor stack.  Also like mem_write,
// the EXC_SR is checked and a simple memory copy is done if reading
// from supervisor space is indicated.
//
	.globl	mem_read
mem_read:
	btst	#5,a6@(exc_sr)	//check for supervisor state
	beq	user_read
super_read:
	moveb	a0@+,a1@+
	subql	#1,d0
	bne	super_read
	rts
user_read:
	movel	d1,sp@-	//preserve d1 just in case
	movel	d0,sp@-
	movel	a1,sp@-
	movel	a0,sp@-
	jsr		_copyin	//plan 1128: the kernel's copyin
	addw	#12,sp
	movel	sp@+,d1
	rts

//
// Use these routines if your kernel doesn't have copyout/copyin equivalents.
// Assumes that D0/D1/A0/A1 are scratch registers. copyout overwrites DFC,
// and copyin overwrites SFC.
//
#if 0	/* plan 1128 (4.2): the local copies are not in the 4.2 kernel */
copyout:
	movel	sp@(4),a0	// source
	movel	sp@(8),a1	// destination
	movel	sp@(12),d0	// count
	subl	#1,d0		// dec count by 1 for dbra
	movel	#1,d1
	movec	d1,dfc		// set dfc for user data space
moreout:
	moveb	a0@+,d1	// fetch supervisor byte
	movesb	d1,a1@+	// write user byte
	dbf	d0,moreout
	rts

copyin:
	movel	sp@(4),a0	// source
	movel	sp@(8),a1	// destination
	movel	sp@(12),d0	// count
	subl	#1,d0		// dec count by 1 for dbra
	movel	#1,d1
	movec	d1,sfc		// set sfc for user space
morein:
	movesb	a0@+,d1	// fetch user byte
	moveb	d1,a1@+	// write supervisor byte
	dbf	d0,morein
	rts
#endif	/* plan 1128 */

	
