//
//	x_operr.sa 3.5 7/1/91
//
//	fpsp_operr --- FPSP handler for operand error exception
//
//	See 68040 User's Manual pp. 9-44f
//
// Note 1: For trap disabled 040 does the following:
// If the dest is a fp reg, then an extended precision non_signaling
// NAN is stored in the dest reg.  If the dest format is b, w, or l and
// the source op is a NAN, then garbage is stored as the result (actually
// the upper 32 bits of the mantissa are sent to the integer unit). If
// the dest format is integer (b, w, l) and the operr is caused by
// integer overflow, or the source op is inf, then the result stored is
// garbage.
// There are three cases in which operr is incorrectly signaled on the 
// 040.  This occurs for move_out of format b, w, or l for the largest 
// negative integer (-2^7 for b, -2^15 for w, -2^31 for l).
//
//	  On opclass = 011 fmove.(b,w,l) that causes a conversion
//	  overflow -> OPERR, the exponent in wbte (and fpte) is:
//		byte    56 - (62 - exp)
//		word    48 - (62 - exp)
//		long    32 - (62 - exp)
//
//			where exp = (true exp) - 1
//
//  So, wbtemp and fptemp will contain the following on erroneoulsy
//	  signalled operr:
//			fpts = 1
//			fpte = $4000  (15 bit externally)
//		byte	fptm = $ffffffff ffffff80
//		word	fptm = $ffffffff ffff8000
//		long	fptm = $ffffffff 80000000
//
// Note 2: For trap enabled 040 does the following:
// If the inst is move_out, then same as Note 1.
// If the inst is not move_out, the dest is not modified.
// The exceptional operand is not defined for integer overflow 
// during a move_out.
//

//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text

	
#include "fpsp.h"

	
	
	
	
	
	

	.globl	fpsp_operr
fpsp_operr:
//
	link		a6,#-local_size
	fsave		a7@-
	moveml		d0-d1/a0-a1,a6@(user_da)
	fmovemx	fp0-fp3,a6@(user_fp0)
	fmoveml	fpcr/fpsr/fpi,a6@(user_fpcr)

//
// Check if this is an opclass 3 instruction.
//  If so, fall through, else branch to operr_end
//
	btst	#tflag,a6@(t_byte)
	beq	operr_end

//
// If the destination size is B,W,or L, the operr must be 
// handled here.
//
	movel	a6@(cmdreg1b),d0
	bfextu	d0{#3:#3},d0	//0=long, 4=word, 6=byte
	cmpib	#0,d0		//determine size// check long
	beq	operr_long
	cmpib	#4,d0		//check word
	beq	operr_word
	cmpib	#6,d0		//check byte
	beq	operr_byte

//
// The size is not B,W,or L, so the operr is handled by the 
// kernel handler.  Set the operr bits and clean up, leaving
// only the integer exception frame on the stack, and the 
// fpu in the original exceptional state.
//
operr_end:
	bset		#operr_bit,a6@(fpsr_except)
	bset		#aiop_bit,a6@(fpsr_aexcept)

	moveml		a6@(user_da),d0-d1/a0-a1
	fmovemx	a6@(user_fp0),fp0-fp3
	fmoveml	a6@(user_fpcr),fpcr/fpsr/fpi
	frestore	a7@+
	unlk		a6
	bra		real_operr

operr_long:
	moveql	#4,d1		//write size to d1
	moveb	a6@(stag),d0	//test stag for nan
	andib	#0xe0,d0		//clr all but tag
	cmpib	#0x60,d0		//check for nan
	beq	operr_nan	
	cmpil	#0x80000000,a6@(fptemp_lo) //test if ls lword is special
	bne	chklerr		//if not equal, check for incorrect operr
	bsr	check_upper	//check if exp and ms mant are special
	tstl	d0
	bne	chklerr		//if d0 is true, check for incorrect operr
	movel	#0x80000000,d0	//store special case result
	bsr	operr_store
	bra	not_enabled	//clean and exit
//
//	CHECK FOR INCORRECTLY GENERATED OPERR EXCEPTION HERE
//
chklerr:
	movew	a6@(fptemp_ex),d0
	andw	#0x7fff,d0	//ignore sign bit
	cmpw	#0x3ffe,d0	//this is the only possible exponent value
	bne	chklerr2
fixlong:
	movel	a6@(fptemp_lo),d0
	bsr	operr_store
	bra	not_enabled
chklerr2:
	movew	a6@(fptemp_ex),d0
	andw	#0x7fff,d0	//ignore sign bit
	cmpw	#0x4000,d0
#if	NeXT
	bhi	store_max	//exponent out of range
	beq	store_max	//exponent out of range
#else	NeXT
	bhsw	store_max	//exponent out of range
#endif	NeXT

	movel	a6@(fptemp_lo),d0
	andl	#0x7fff0000,d0	//look for all 1's on bits 30-16
	cmpl	#0x7fff0000,d0
	beq	fixlong

	tstl	a6@(fptemp_lo)
	bpl	chklepos
	cmpl	#0xffffffff,a6@(fptemp_hi)
	beq	fixlong
	bra	store_max
chklepos:
	tstl	a6@(fptemp_hi)
	beq	fixlong
	bra	store_max

operr_word:
	moveql	#2,d1		//write size to d1
	moveb	a6@(stag),d0	//test stag for nan
	andib	#0xe0,d0		//clr all but tag
	cmpib	#0x60,d0		//check for nan
	beq	operr_nan	
	cmpil	#0xffff8000,a6@(fptemp_lo) //test if ls lword is special
	bne	chkwerr		//if not equal, check for incorrect operr
	bsr	check_upper	//check if exp and ms mant are special
	tstl	d0
	bne	chkwerr		//if d0 is true, check for incorrect operr
	movel	#0x80000000,d0	//store special case result
	bsr	operr_store
	bra	not_enabled	//clean and exit
//
//	CHECK FOR INCORRECTLY GENERATED OPERR EXCEPTION HERE
//
chkwerr:
	movew	a6@(fptemp_ex),d0
	andw	#0x7fff,d0	//ignore sign bit
	cmpw	#0x3ffe,d0	//this is the only possible exponent value
	bne	store_max
	movel	a6@(fptemp_lo),d0
	swap	d0
	bsr	operr_store
	bra	not_enabled

operr_byte:
	moveql	#1,d1		//write size to d1
	moveb	a6@(stag),d0	//test stag for nan
	andib	#0xe0,d0		//clr all but tag
	cmpib	#0x60,d0		//check for nan
	beq	operr_nan	
	cmpil	#0xffffff80,a6@(fptemp_lo) //test if ls lword is special
	bne	chkberr		//if not equal, check for incorrect operr
	bsr	check_upper	//check if exp and ms mant are special
	tstl	d0
	bne	chkberr		//if d0 is true, check for incorrect operr
	movel	#0x80000000,d0	//store special case result
	bsr	operr_store
	bra	not_enabled	//clean and exit
//
//	CHECK FOR INCORRECTLY GENERATED OPERR EXCEPTION HERE
//
chkberr:
	movew	a6@(fptemp_ex),d0
	andw	#0x7fff,d0	//ignore sign bit
	cmpw	#0x3ffe,d0	//this is the only possible exponent value
	bne	store_max
	movel	a6@(fptemp_lo),d0
	asll	#8,d0
	swap	d0
	bsr	operr_store
	bra	not_enabled

//
// This operr condition is not of the special case.  Set operr
// and aiop and write the portion of the nan to memory for the
// given size.
//
operr_nan:
	orl	#opaop_mask,a6@(user_fpsr) //set operr & aiop

	movel	a6@(etemp_hi),d0	//output will be from upper 32 bits
	bsr	operr_store
	bra	end_operr
//
// Store_max loads the max pos or negative for the size, sets
// the operr and aiop bits, and clears inex and ainex, incorrectly
// set by the 040.
//
store_max:
	orl	#opaop_mask,a6@(user_fpsr) //set operr & aiop
	bclr	#inex2_bit,a6@(fpsr_except)
	bclr	#ainex_bit,a6@(fpsr_aexcept)
	fmovel	#0,fpsr
	
	tstw	a6@(fptemp_ex)	//check sign
	blt	load_neg
	movel	#0x7fffffff,d0
	bsr	operr_store
	bra	end_operr
load_neg:
	movel	#0x80000000,d0
	bsr	operr_store
	bra	end_operr

//
// This routine stores the data in d0, for the given size in d1,
// to memory or data register as required.  A read of the fline
// is required to determine the destination.
//
operr_store:
	movel	d0,a6@(l_scr1)	//move write data to l_scr1
	movel	d1,a7@-	//save register size
	bsr	get_fline	//fline returned in d0
	movel	a7@+,d1
	bftst	d0{#26:#3}		//if mode is zero, dest is dn
	bne	dest_mem
//
// Destination is Dn.  Get register number from d0. Data is on
// the stack at (a7). D1 has size: 1=byte,2=word,4=long/single
//
	andil	#7,d0		//isolate register number
	cmpil	#4,d1
	beq	op_long		//the most frequent case
	cmpil	#2,d1
	bne	op_con
	orl	#8,d0
	bra	op_con
op_long:
	orl	#0x10,d0
op_con:
	movel	d0,d1		//format size:reg for reg_dest
	bra	reg_dest	//call to reg_dest returns to caller
//				;of operr_store
//
// Destination is memory.  Get <ea> from integer exception frame
// and call mem_write.
//
dest_mem:
	lea	a6@(l_scr1),a0	//put ptr to write data in a0
	movel	a6@(exc_ea),a1	//put user destination address in a1
	movel	d1,d0		//put size in d0
	bsr	mem_write
	rts
//
// Check the exponent for $c000 and the upper 32 bits of the 
// mantissa for $ffffffff.  If both are true, return d0 clr
// and store the lower n bits of the least lword of FPTEMP
// to d0 for write out.  If not, it is a real operr, and set d0.
//
check_upper:
	cmpil	#0xffffffff,a6@(fptemp_hi) //check if first byte is all 1's
	bne	true_operr	//if not all 1's then was true operr
	cmpiw	#0xc000,a6@(fptemp_ex) //check if incorrectly signalled
	beq	not_true_operr	//branch if not true operr
	cmpiw	#0xbfff,a6@(fptemp_ex) //check if incorrectly signalled
	beq	not_true_operr	//branch if not true operr
true_operr:
	movel	#1,d0		//signal real operr
	rts
not_true_operr:
	clrl	d0		//signal no real operr
	rts

//
// End_operr tests for operr enabled.  If not, it cleans up the stack
// and does an rte.  If enabled, it cleans up the stack and branches
// to the kernel operr handler with only the integer exception
// frame on the stack and the fpu in the original exceptional state
// with correct data written to the destination.
//
end_operr:
	btst		#operr_bit,a6@(fpcr_enable)
	beq		not_enabled
enabled:
	moveml		a6@(user_da),d0-d1/a0-a1
	fmovemx	a6@(user_fp0),fp0-fp3
	fmoveml	a6@(user_fpcr),fpcr/fpsr/fpi
	frestore	a7@+
	unlk		a6
	bra		real_operr

not_enabled:
//
// It is possible to have either inex2 or inex1 exceptions with the
// operr.  If the inex enable bit is set in the FPCR, and either
// inex2 or inex1 occured, we must clean up and branch to the
// real inex handler.
//
ck_inex:
	moveb	a6@(fpcr_enable),d0
	andb	a6@(fpsr_except),d0
	andib	#0x3,d0
	beq	operr_exit
//
// Inexact enabled and reported, and we must take an inexact exception.
//
take_inex:
	moveb		#inex_vec,a6@(exc_vec+1)
	movel		a6@(user_fpsr),a6@(fpsr_shadow)
	orl		#sx_mask,a6@(e_byte)
	moveml		a6@(user_da),d0-d1/a0-a1
	fmovemx	a6@(user_fp0),fp0-fp3
	fmoveml	a6@(user_fpcr),fpcr/fpsr/fpi
	frestore	a7@+
	unlk		a6
	bra		real_inex
//
// Since operr is only an E1 exception, there is no need to frestore
// any state back to the fpu.
//
operr_exit:
	moveml		a6@(user_da),d0-d1/a0-a1
	fmovemx	a6@(user_fp0),fp0-fp3
	fmoveml	a6@(user_fpcr),fpcr/fpsr/fpi
	unlk		a6
	bra		fpsp_done

	
