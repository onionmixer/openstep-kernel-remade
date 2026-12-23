//
//	x_snan.sa 3.3 7/1/91
//
// fpsp_snan --- FPSP handler for signalling NAN exception
//
// SNAN for float -> integer conversions (integer conversion of
// an SNAN) is a non-maskable run-time exception.
//
// For trap disabled the 040 does the following:
// If the dest data format is s, d, or x, then the SNAN bit in the NAN
// is set to one and the resulting non-signaling NAN (truncated if
// necessary) is transferred to the dest.  If the dest format is b, w,
// or l, then garbage is written to the dest (actually the upper 32 bits
// of the mantissa are sent to the integer unit).
//
// For trap enabled the 040 does the following:
// If the inst is move_out, then the results are the same as for trap 
// disabled with the exception posted.  If the instruction is not move_
// out, the dest. is not modified, and the exception is posted.
//

//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text

	
#include "fpsp.h"

	
	
	
	
	
	

	.globl	fpsp_snan
fpsp_snan:
	link		a6,#-local_size
	fsave		a7@-
	moveml		d0-d1/a0-a1,a6@(user_da)
	fmovemx	fp0-fp3,a6@(user_fp0)
	fmoveml	fpcr/fpsr/fpi,a6@(user_fpcr)

//
// Check if trap enabled
//
	btst		#snan_bit,a6@(fpcr_enable)
	bne		ena		//if enabled, then branch

	bsr		move_out	//else snan disabled
//
// It is possible to have an inex1 exception with the
// snan.  If the inex enable bit is set in the FPCR, and either
// inex2 or inex1 occured, we must clean up and branch to the
// real inex handler.
//
ck_inex:
	moveb	a6@(fpcr_enable),d0
	andb	a6@(fpsr_except),d0
	andib	#0x3,d0
	beq	end_snan
//
// Inexact enabled and reported, and we must take an inexact exception.
//
take_inex:
	moveb		#inex_vec,a6@(exc_vec+1)
	moveml		a6@(user_da),d0-d1/a0-a1
	fmovemx	a6@(user_fp0),fp0-fp3
	fmoveml	a6@(user_fpcr),fpcr/fpsr/fpi
	frestore	a7@+
	unlk		a6
	bra		real_inex
//
// SNAN is enabled.  Check if inst is move_out.
// Make any corrections to the 040 output as necessary.
//
ena:
	btst		#5,a6@(cmdreg1b) //if set, inst is move out
	beq		not_out

	bsr		move_out

report_snan:
	moveb		a7@,a6@(ver_tmp)
	cmpib		#ver_40,a7@	//test for orig unimp frame
	bne		ck_rev
	moveql		#13,d0		//need to zero 14 lwords
	bra		rep_con
ck_rev:
	moveql		#11,d0		//need to zero 12 lwords
rep_con:
	clrl		a7@
loop1:
	clrl		a7@-		//clear and dec a7
	dbra		d0,loop1
	moveb		a6@(ver_tmp),a7@ //format a busy frame
	moveb		#busy_size-4,a7@(1)
	movel		a6@(user_fpsr),a6@(fpsr_shadow)
	orl		#sx_mask,a6@(e_byte)
	moveml		a6@(user_da),d0-d1/a0-a1
	fmovemx	a6@(user_fp0),fp0-fp3
	fmoveml	a6@(user_fpcr),fpcr/fpsr/fpi
	frestore	a7@+
	unlk		a6
	bra		real_snan
//
// Exit snan handler by expanding the unimp frame into a busy frame
//
end_snan:
	bclr		#e1,a6@(e_byte)

	moveb		a7@,a6@(ver_tmp)
	cmpib		#ver_40,a7@	//test for orig unimp frame
	bne		ck_rev2
	moveql		#13,d0		//need to zero 14 lwords
	bra		rep_con2
ck_rev2:
	moveql		#11,d0		//need to zero 12 lwords
rep_con2:
	clrl		a7@
loop2:
	clrl		a7@-		//clear and dec a7
	dbra		d0,loop2
	moveb		a6@(ver_tmp),a7@ //format a busy frame
	moveb		#busy_size-4,a7@(1) //write busy size
	movel		a6@(user_fpsr),a6@(fpsr_shadow)
	orl		#sx_mask,a6@(e_byte)
	moveml		a6@(user_da),d0-d1/a0-a1
	fmovemx	a6@(user_fp0),fp0-fp3
	fmoveml	a6@(user_fpcr),fpcr/fpsr/fpi
	frestore	a7@+
	unlk		a6
	bra		fpsp_done

//
// Move_out 
//
move_out:
	movel		a6@(exc_ea),a0	//get <ea> from exc frame

	bfextu		a6@(cmdreg1b){#3:#3},d0 //move rx field to d0{#2:#0}
	cmpil		#0,d0		//check for long
	beq		sto_long	//branch if move_out long
	
	cmpil		#4,d0		//check for word
	beq		sto_word	//branch if move_out word
	
	cmpil		#6,d0		//check for byte
	beq		sto_byte	//branch if move_out byte
	
//
// Not byte, word or long
//
	rts
//	
// Get the 32 most significant bits of etemp mantissa
//
sto_long:
	movel		a6@(etemp_hi),d1
	movel		#4,d0		//load byte count
//
// Set signalling nan bit
//
	bset		#30,d1			
//
// Store to the users destination address
//
	tstl		a0		//check if <ea> is 0
	beq		wrt_dn		//destination is a data register
	
	movel		d1,a7@-	//move the snan onto the stack
	movel		a0,a1		//load dest addr into a1
	movel		a7,a0		//load src addr of snan into a0
	bsr		mem_write	//write snan to user memory
	movel		a7@+,d1	//clear off stack
	rts
//
// Get the 16 most significant bits of etemp mantissa
//
sto_word:
	movel		a6@(etemp_hi),d1
	movel		#2,d0		//load byte count
//
// Set signalling nan bit
//
	bset		#30,d1			
//
// Store to the users destination address
//
	tstl		a0		//check if <ea> is 0
	beq		wrt_dn		//destination is a data register

	movel		d1,a7@-	//move the snan onto the stack
	movel		a0,a1		//load dest addr into a1
	movel		a7,a0		//point to low word
	bsr		mem_write	//write snan to user memory
	movel		a7@+,d1	//clear off stack
	rts
//
// Get the 8 most significant bits of etemp mantissa
//
sto_byte:
	movel		a6@(etemp_hi),d1
	movel		#1,d0		//load byte count
//
// Set signalling nan bit
//
	bset		#30,d1			
//
// Store to the users destination address
//
	tstl		a0		//check if <ea> is 0
	beq		wrt_dn		//destination is a data register
	movel		d1,a7@-	//move the snan onto the stack
	movel		a0,a1		//load dest addr into a1
	movel		a7,a0		//point to source byte
	bsr		mem_write	//write snan to user memory
	movel		a7@+,d1	//clear off stack
	rts

//
//	wrt_dn --- write to a data register
//
//	We get here with D1 containing the data to write and D0 the
//	number of bytes to write: 1=byte,2=word,4=long.
//
wrt_dn:
	movel		d1,a6@(l_scr1)	//data
	movel		d0,a7@-	//size
	bsr		get_fline	//returns fline word in d0
	movel		d0,d1
	andil		#0x7,d1		//d1 now holds register number
	movel		sp@+,d0	//get original size
	cmpil		#4,d0
	beq		wrt_long
	cmpil		#2,d0
	bne		wrt_byte
wrt_word:
	orl		#0x8,d1
	bra		reg_dest
wrt_long:
	orl		#0x10,d1
	bra		reg_dest
wrt_byte:
	bra		reg_dest
//
// Check if it is a src nan or dst nan
//
not_out:
	movel		a6@(dtag),d0	
	bfextu		d0{#0:#3},d0	//isolate dtag in lsbs

	cmpib		#3,d0		//check for nan in destination
	bne		issrc		//destination nan has priority
dst_nan:
	btst		#6,a6@(fptemp_hi) //check if dest nan is an snan
	bne		issrc		//no, so check source for snan
	movew		a6@(fptemp_ex),d0
	bra		cont
issrc:
	movew		a6@(etemp_ex),d0
cont:
	btst		#15,d0		//test for sign of snan
	beq		clr_neg
	bset		#neg_bit,a6@(fpsr_cc)
	bra		report_snan
clr_neg:
	bclr		#neg_bit,a6@(fpsr_cc)
	bra		report_snan

	
