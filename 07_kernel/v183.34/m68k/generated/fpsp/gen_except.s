//
//	gen_except.sa 3.6 7/31/91
//
//	gen_except --- FPSP routine to detect reportable exceptions
//	
//	This routine compares the exception enable byte of the
//	user_fpcr on the stack with the exception status byte
//	of the user_fpsr. 
//
//	Any routine which may report an exceptions must load
//	the stack frame in memory with the exceptional operand(s).
//
//	Priority for exceptions is:
//
//	Highest:	bsun
//			snan
//			operr
//			ovfl
//			unfl
//			dz
//			inex2
//	Lowest:		inex1
//
//	Note: The IEEE standard specifies that inex2 is to be
//	reported if ovfl occurs and the ovfl enable bit is not
//	set but the inex2 enable bit is.  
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

	
	
	

exc_tbl:
	.int	bsun_exc
	.int	commone1
	.int	commone1
	.int	ovfl_unfl
	.int	ovfl_unfl
	.int	commone1
	.int	commone3
	.int	commone3
	.int	no_match

	.globl	gen_except
gen_except:
	cmpib	#idle_size-4,a7@(1)	//test for idle frame
	beq	do_check		//go handle idle frame
	cmpib	#unimp_40_size-4,a7@(1)	//test for orig unimp frame
	beq	unimp_x			//go handle unimp frame
	cmpib	#unimp_41_size-4,a7@(1)	//test for rev unimp frame
	beq	unimp_x			//go handle unimp frame
	cmpib	#busy_size-4,a7@(1)	//if size <> 0x60, fmt error
	bne	fpsp_fmt_error
	lea	a7@(busy_size+local_size),a1 //init a1 so fpsph
//					;equates will work
// Fix up the new busy frame with entries from the unimp frame
//
	movel	a6@(etemp_ex),a1@(etemp_ex) //copy etemp from unimp
	movel	a6@(etemp_hi),a1@(etemp_hi) //frame to busy frame
	movel	a6@(etemp_lo),a1@(etemp_lo) 
	movel	a6@(cmdreg1b),a1@(cmdreg1b) //set inst in frame to unimp
	movel	a6@(cmdreg1b),d0		//fix cmd1b to make it
	andl	#0x03c30000,d0		//work for cmd3b
	bfextu	a6@(cmdreg1b){#13:#1},d1	//extract bit 2
	lsll	#5,d1			
	swap	d1
	orl	d1,d0			//put it in the right place
	bfextu	a6@(cmdreg1b){#10:#3},d1	//extract bit 3,4,5
	lsll	#2,d1
	swap	d1
	orl	d1,d0			//put them in the right place
	movel	d0,a1@(cmdreg3b)		//in the busy frame
//
// Or in the FPSR from the emulation with the USER_FPSR on the stack.
//
	fmovel	fpsr,d0		
	orl	d0,a6@(user_fpsr)
	movel	a6@(user_fpsr),a1@(fpsr_shadow) //set exc bits
	orl	#sx_mask,a1@(e_byte)
	bra	do_clean

//
// Frame is an unimp frame possible resulting from an fmove <ea>,fp0
// that caused an exception
//
// a1 is modified to point into the new frame allowing fpsp equates
// to be valid.
//
unimp_x:
	cmpib	#unimp_40_size-4,a7@(1)	//test for orig unimp frame
	bne	test_rev
	lea	a7@(unimp_40_size+local_size),a1
	bra	unimp_con
test_rev:
	cmpib	#unimp_41_size-4,a7@(1)	//test for rev unimp frame
	bne	fpsp_fmt_error		//if not 0x28 or 0x30
	lea	a7@(unimp_41_size+local_size),a1
	
unimp_con:
//
// Fix up the new unimp frame with entries from the old unimp frame
//
	movel	a6@(cmdreg1b),a1@(cmdreg1b) //set inst in frame to unimp
//
// Or in the FPSR from the emulation with the USER_FPSR on the stack.
//
	fmovel	fpsr,d0		
	orl	d0,a6@(user_fpsr)
	bra	do_clean

//
// Frame is idle, so check for exceptions reported through
// USER_FPSR and set the unimp frame accordingly.  
// A7 must be incremented to the point before the
// idle fsave vector to the unimp vector.
//
	
do_check:
	addl	#4,a7			//point a7 back to unimp frame
//
// Or in the FPSR from the emulation with the USER_FPSR on the stack.
//
	fmovel	fpsr,d0		
	orl	d0,a6@(user_fpsr)
//
// On a busy frame, we must clear the nmnexc bits.
//
	cmpib	#busy_size-4,a7@(1)	//check frame type
	bne	check_fr		//if busy, clr nmnexc
	clrw	a6@(nmnexc)		//clr nmnexc & nmcexc
	btst	#5,a6@(cmdreg1b)		//test for fmove out
	bne	frame_com
	movel	a6@(user_fpsr),a6@(fpsr_shadow) //set exc bits
	orl	#sx_mask,a6@(e_byte)
	bra	frame_com
check_fr:
	cmpb	#unimp_40_size-4,a7@(1)
	beq	frame_com
	clrw	a6@(nmnexc)
frame_com:
	moveb	a6@(fpcr_enable),d0	//get fpcr enable byte
	andb	a6@(fpsr_except),d0	//and in the fpsr exc byte
	bfffo	d0{#24:#8},d1		//test for first set bit
	lea	exc_tbl,a0		//load jmp table address
	subib	#24,d1			//normalize bit offset to 0-8
	movel	a0@(d1:w:4),a0		//load routine address based
//					;based on first enabled exc
	jmp	a0@			//jump to routine
//
// Bsun is not possible in unimp or unsupp
//
bsun_exc:
	bra	do_clean
//
// The typical work to be done to the unimp frame to report an 
// exception is to set the E1/E3 byte and clr the U flag.
// commonE1 does this for E1 exceptions, which are snan, 
// operr, and dz.  commonE3 does this for E3 exceptions, which 
// are inex2 and inex1, and also clears the E1 exception bit
// left over from the unimp exception.
//
commone1:
	bset	#e1,a6@(e_byte)		//set e1 flag
	bra	commone			//go clean and exit

commone3:
	tstb	a6@(uflg_tmp)		//test flag for unsup/unimp state
	bne	unse3
unie3:
	bset	#e3,a6@(e_byte)		//set e3 flag
	bclr	#e1,a6@(e_byte)		//clr e1 from unimp
	bra	commone

unse3:
	tstb	a6@(res_flg)
	bne	unse3_0	
unse3_1:
	bset	#e3,a6@(e_byte)		//set e3 flag
unse3_0:
	bclr	#e1,a6@(e_byte)		//clr e1 flag
	movel	a6@(cmdreg1b),d0
	andl	#0x03c30000,d0		//work for cmd3b
	bfextu	a6@(cmdreg1b){#13:#1},d1	//extract bit 2
	lsll	#5,d1			
	swap	d1
	orl	d1,d0			//put it in the right place
	bfextu	a6@(cmdreg1b){#10:#3},d1	//extract bit 3,4,5
	lsll	#2,d1
	swap	d1
	orl	d1,d0			//put them in the right place
	movel	d0,a6@(cmdreg3b)		//in the busy frame

commone:
	bclr	#uflag,a6@(t_byte)	//clr u flag from unimp
	bra	do_clean		//go clean and exit
//
// No bits in the enable byte match existing exceptions.  Check for
// the case of the ovfl exc without the ovfl enabled, but with
// inex2 enabled.
//
no_match:
	btst	#inex2_bit,a6@(fpcr_enable) //check for ovfl/inex2 case
	beq	no_exc			//if clear, exit
	btst	#ovfl_bit,a6@(fpsr_except) //now check ovfl
	beq	no_exc			//if clear, exit
	bra	ovfl_unfl		//go to unfl_ovfl to determine if
//					;it is an unsupp or unimp exc
	
// No exceptions are to be reported.  If the instruction was 
// unimplemented, no FPU restore is necessary.  If it was
// unsupported, we must perform the restore.
no_exc:
	tstb	a6@(uflg_tmp)	//test flag for unsupp/unimp state
	beq	uni_no_exc
uns_no_exc:
	tstb	a6@(res_flg)	//check if frestore is needed
	bne	do_clean 	//if clear, no frestore needed
uni_no_exc:
	moveml	a6@(user_da),d0-d1/a0-a1
	fmovemx a6@(user_fp0),fp0-fp3
	fmoveml a6@(user_fpcr),fpcr/fpsr/fpi
	unlk	a6
	bra	finish_up
//
// Unsupported Data Type Handler:
// Ovfl:
//   An fmoveout that results in an overflow is reported this way.
// Unfl:
//   An fmoveout that results in an underflow is reported this way.
//
// Unimplemented Instruction Handler:
// Ovfl:
//   Only scosh, setox, ssinh, stwotox, and scale can set overflow in 
//   this manner.
// Unfl:
//   Stwotox, setox, and scale can set underflow in this manner.
//   Any of the other Library Routines such that f(x)=x in which
//   x is an extended denorm can report an underflow exception. 
//   It is the responsibility of the exception-causing exception 
//   to make sure that WBTEMP is correct.
//
//   The exceptional operand is in FP_SCR1.
//
ovfl_unfl:
	tstb	a6@(uflg_tmp)	//test flag for unsupp/unimp state
	beq	ofuf_con
//
// The caller was from an unsupported data type trap.  Test if the
// caller set CU_ONLY.  If so, the exceptional operand is expected in
// FPTEMP, rather than WBTEMP.
//
	tstb	a6@(cu_only)		//test if inst is cu-only
	beq	unse3
//	move.w	#$fe,CU_SAVEPC(a6)
	clrb	a6@(cu_savepc)
	bset	#e1,a6@(e_byte)		//set e1 exception flag
	movew	a6@(etemp_ex),a6@(fptemp_ex)
	movel	a6@(etemp_hi),a6@(fptemp_hi)
	movel	a6@(etemp_lo),a6@(fptemp_lo)
	bset	#fptemp15_bit,a6@(dtag)	//set fpte15
	bclr	#uflag,a6@(t_byte)	//clr u flag from unimp
	bra	do_clean		//go clean and exit

ofuf_con:
	moveb	a7@,a6@(ver_tmp)	//save version number
	cmpib	#busy_size-4,a7@(1)	//check for busy frame
	beq	busy_fr			//if unimp, grow to busy
	cmpib	#ver_40,a7@		//test for orig unimp frame
	bne	try_41			//if not, test for rev frame
	moveql	#13,d0			//need to zero 14 lwords
	bra	ofuf_fin
try_41:
	cmpib	#ver_41,a7@		//test for rev unimp frame
	bne	fpsp_fmt_error		//if neither, exit with error
	moveql	#11,d0			//need to zero 12 lwords

ofuf_fin:
	clrl	a7@
loop1:
	clrl	a7@-			//clear and dec a7
	dbra	d0,loop1
	moveb	a6@(ver_tmp),a7@
	moveb	#busy_size-4,a7@(1)		//write busy fmt word
busy_fr:
	movel	a6@(fp_scr1),a6@(wbtemp_ex)	//write
	movel	a6@(fp_scr1+4),a6@(wbtemp_hi)	//execptional op to
	movel	a6@(fp_scr1+8),a6@(wbtemp_lo)	//wbtemp
	bset	#e3,a6@(e_byte)			//set e3 flag
	bclr	#e1,a6@(e_byte)			//make sure e1 is clear
	bclr	#uflag,a6@(t_byte)		//clr u flag
	movel	a6@(user_fpsr),a6@(fpsr_shadow)
	orl	#sx_mask,a6@(e_byte)
	movel	a6@(cmdreg1b),d0		//fix cmd1b to make it
	andl	#0x03c30000,d0		//work for cmd3b
	bfextu	a6@(cmdreg1b){#13:#1},d1	//extract bit 2
	lsll	#5,d1			
	swap	d1
	orl	d1,d0			//put it in the right place
	bfextu	a6@(cmdreg1b){#10:#3},d1	//extract bit 3,4,5
	lsll	#2,d1
	swap	d1
	orl	d1,d0			//put them in the right place
	movel	d0,a6@(cmdreg3b)		//in the busy frame

//
// Check if the frame to be restored is busy or unimp.
//** NOTE *** Bug fix for errata (0d43b #3)
// If the frame is unimp, we must create a busy frame to 
// fix the bug with the nmnexc bits in cases in which they
// are set by a previous instruction and not cleared by
// the save. The frame will be unimp only if the final 
// instruction in an emulation routine caused the exception
// by doing an fmove <ea>,fp0.  The exception operand, in
// internal format, is in fptemp.
//
do_clean:
	cmpib	#unimp_40_size-4,a7@(1)
	bne	do_con
	moveql	#13,d0			//in orig, need to zero 14 lwords
	bra	do_build
do_con:
	cmpib	#unimp_41_size-4,a7@(1)
	bne	do_restore		//frame must be busy
	moveql	#11,d0			//in rev, need to zero 12 lwords

do_build:
	moveb	a7@,a6@(ver_tmp)
	clrl	a7@
loop2:
	clrl	a7@-			//clear and dec a7
	dbra	d0,loop2
//
// Use a1 as pointer into new frame.  a6 is not correct if an unimp or
// busy frame was created as the result of an exception on the final
// instruction of an emulation routine.
//
// We need to set the nmcexc bits if the exception is E1. Otherwise,
// the exc taken will be inex2.
//
	lea	a7@(busy_size+local_size),a1	//init a1 for new frame
	moveb	a6@(ver_tmp),a7@	//write busy fmt word
	moveb	#busy_size-4,a7@(1)
	movel	a6@(fp_scr1),a1@(wbtemp_ex) 	//write
	movel	a6@(fp_scr1+4),a1@(wbtemp_hi)	//exceptional op to
	movel	a6@(fp_scr1+8),a1@(wbtemp_lo)	//wbtemp
//	btst.b	#E1,E_BYTE(a1)
//	beq.b	do_restore
	bfextu	a6@(user_fpsr){#17:#4},d0	//get snan/operr/ovfl/unfl bits
	bfins	d0,a1@(nmcexc){#4:#4}	//and insert them in nmcexc
	movel	a6@(user_fpsr),a1@(fpsr_shadow) //set exc bits
	orl	#sx_mask,a1@(e_byte)
	
do_restore:
	moveml	a6@(user_da),d0-d1/a0-a1
	fmovemx a6@(user_fp0),fp0-fp3
	fmoveml a6@(user_fpcr),fpcr/fpsr/fpi
	frestore a7@+
	unlk	a6
//
// If trace mode enabled, then go to trace handler.  This handler 
// cannot have any fp instructions.  If there are fp inst's and an 
// exception has been restored into the machine then the exception 
// will occur upon execution of the fp inst.  This is not desirable 
// in the kernel (supervisor mode).  See MC68040 manual Section 9.3.8.
//
finish_up:
	btst	#7,a7@		//test t1 in sr
	bne	g_trace
	btst	#6,a7@		//test t0 in sr
	bne	g_trace
	bra	fpsp_done
//
// Change integer stack to look like trace stack
// The address of the instruction that caused the
// exception is already in the integer stack (is
// the same as the saved friar)
//
// If the current frame is already a 6-word stack then all
// that needs to be done is to change the vector# to TRACE.
// If the frame is only a 4-word stack (meaning we got here
// on an Unsupported data type exception), then we need to grow
// the stack an extra 2 words and get the FPIAR from the FPU.
//
g_trace:
	bftst	sp@(exc_vec-4){#0:#4}
	bne	g_easy

	subw	#4,sp		//make room
	movel	sp@(4),sp@
	movel	sp@(8),sp@(4)
	subw	#busy_size,sp
	fsave	sp@
#if	NeXT
//	our assembler gets confused without the ".l" spec
	fmovel	fpi,sp@(busy_size+exc_ea-4)
#else	NeXT
	fmove	fpi,sp@(busy_size+exc_ea-4)
#endif	NeXT
	frestore sp@
	addw	#busy_size,sp

g_easy:
	movew	#trace_vec,a7@(exc_vec-4)
	bra	real_trace
//
	
