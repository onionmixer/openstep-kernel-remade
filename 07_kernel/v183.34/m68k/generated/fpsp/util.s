//
//	util.sa 3.7 7/29/91
//
//	This file contains routines used by other programs.
//
//	ovf_res: used by overflow to force the correct
//		 result. ovf_r_k, ovf_r_x2, ovf_r_x3 are 
//		 derivatives of this routine.
//	get_fline: get user's opcode word
//	g_dfmtou: returns the destination format.
//	g_opcls: returns the opclass of the float instruction.
//	g_rndpr: returns the rounding precision. 
//	reg_dest: write byte, word, or long data to Dn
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

	

	.globl	g_dfmtou
	.globl	g_opcls
	.globl	g_rndpr
	.globl	get_fline
	.globl	reg_dest

//
// Final result table for ovf_res. Note that the negative counterparts
// are unnecessary as ovf_res always returns the sign separately from
// the exponent.
//					;+inf
ext_pinf: 	.int	0x7fff0000,0x00000000,0x00000000,0x00000000	
//					;largest +ext
ext_plrg: 	.int	0x7ffe0000,0xffffffff,0xffffffff,0x00000000	
//					;largest magnitude +sgl in ext
sgl_plrg: 	.int	0x407e0000,0xffffff00,0x00000000,0x00000000	
//					;largest magnitude +dbl in ext
dbl_plrg: 	.int	0x43fe0000,0xffffffff,0xfffff800,0x00000000	
//					;largest -ext

tblovfl:
	.int	ext_rn
	.int	ext_rz
	.int	ext_rm
	.int	ext_rp
	.int	sgl_rn
	.int	sgl_rz
	.int	sgl_rm
	.int	sgl_rp
	.int	dbl_rn
	.int	dbl_rz
	.int	dbl_rm
	.int	dbl_rp
	.int	error
	.int	error
	.int	error
	.int	error


//
//	ovf_r_k --- overflow result calculation
//
// This entry point is used by kernel_ex.  
//
// This forces the destination precision to be extended
//
// Input:	operand in ETEMP
// Output:	a result is in ETEMP (internal extended format)
//
	.globl	ovf_r_k
ovf_r_k:
	lea	a6@(etemp),a0	//a0 points to source operand	
	bclr	#sign_bit,a6@(etemp_ex)
	sne	a6@(etemp_sgn)	//convert to internal ieee format

//
//	ovf_r_x2 --- overflow result calculation
//
// This entry point used by x_ovfl.  (opclass 0 and 2)
//
// Input		a0  points to an operand in the internal extended format
// Output	a0  points to the result in the internal extended format
//
// This sets the round precision according to the user's FPCR unless the
// instruction is fsgldiv or fsglmul or fsadd, fdadd, fsub, fdsub, fsmul,
// fdmul, fsdiv, fddiv, fssqrt, fsmove, fdmove, fsabs, fdabs, fsneg, fdneg.
// If the instruction is fsgldiv of fsglmul, the rounding precision must be
// extended.  If the instruction is not fsgldiv or fsglmul but a force-
// precision instruction, the rounding precision is then set to the force
// precision.

	.globl	ovf_r_x2
ovf_r_x2:
	btst	#e3,a6@(e_byte)		//check for nu exception
	beq	ovf_e1_exc		//it is cu exception
ovf_e3_exc:
	movew	a6@(cmdreg3b),d0		//get the command word
	andiw	#0x00000060,d0		//clear all bits except 6 and 5
	cmpil	#0x00000040,d0
	beq	ovff_sgl		//force precision is single
	cmpil	#0x00000060,d0
	beq	ovff_dbl		//force precision is double
	movew	a6@(cmdreg3b),d0		//get the command word again
	andil	#0x7f,d0			//clear all except operation
	cmpil	#0x33,d0			
	beq	ovf_fsgl		//fsglmul or fsgldiv
	cmpil	#0x30,d0
	beq	ovf_fsgl		
	bra	ovf_fpcr		//instruction is none of the above
//					;use FPCR
ovf_e1_exc:
	movew	a6@(cmdreg1b),d0		//get command word
	andil	#0x00000044,d0		//clear all bits except 6 and 2
	cmpil	#0x00000040,d0
	beq	ovff_sgl		//the instruction is force single
	cmpil	#0x00000044,d0
	beq	ovff_dbl		//the instruction is force double
	movew	a6@(cmdreg1b),d0		//again get the command word
	andil	#0x0000007f,d0		//clear all except the op code
	cmpil	#0x00000027,d0
	beq	ovf_fsgl		//fsglmul
	cmpil 	#0x00000024,d0
	beq	ovf_fsgl		//fsgldiv
	bra	ovf_fpcr		//none of the above, use fpcr
// 
//
// Inst is either fsgldiv or fsglmul.  Force extended precision.
//
ovf_fsgl:
	clrl	d0
	bra	ovf_res

ovff_sgl:
	movel	#0x00000001,d0		//set single
	bra	ovf_res
ovff_dbl:
	movel	#0x00000002,d0		//set double
	bra	ovf_res
//
// The precision is in the fpcr.
//
ovf_fpcr:
	bfextu	a6@(fpcr_mode){#0:#2},d0 //set round precision
	bra	ovf_res
	
//
//
//	ovf_r_x3 --- overflow result calculation
//
// This entry point used by x_ovfl. (opclass 3 only)
//
// Input		a0  points to an operand in the internal extended format
// Output	a0  points to the result in the internal extended format
//
// This sets the round precision according to the destination size.
//
	.globl	ovf_r_x3
ovf_r_x3:
	bsr	g_dfmtou	//get dest fmt in d0{#1:#0}
//				;for fmovout, the destination format
//				;is the rounding precision

//
//	ovf_res --- overflow result calculation
//
// Input:
//	a0 	points to operand in internal extended format
// Output:
//	a0 	points to result in internal extended format
//
	.globl	ovf_res
ovf_res:
	lsll	#2,d0		//move round precision to d0{#3:#2}
	bfextu	a6@(fpcr_mode){#2:#2},d1 //set round mode
	orl	d1,d0		//index is fmt:mode in d0{#3:#0}
	lea	tblovfl,a1	//load a1 with table address
	movel	a1@(d0:l:4),a1	//use d0 as index to the table
	jmp	a1@		//go to the correct routine
//
//case DEST_FMT = EXT
//
ext_rn:
	lea	ext_pinf,a1	//answer is +/- infinity
	bset	#inf_bit,a6@(fpsr_cc)
	bra	set_sign	//now go set the sign	
ext_rz:
	lea	ext_plrg,a1	//answer is +/- large number
	bra	set_sign	//now go set the sign
ext_rm:
	tstb	a0@(local_sgn)	//if negative overflow
	beq	e_rm_pos
e_rm_neg:
	lea	ext_pinf,a1	//answer is negative infinity
	orl	#neginf_mask,a6@(user_fpsr)
	bra	end_ovfr
e_rm_pos:
	lea	ext_plrg,a1	//answer is large positive number
	bra	end_ovfr
ext_rp:
	tstb	a0@(local_sgn)	//if negative overflow
	beq	e_rp_pos
e_rp_neg:
	lea	ext_plrg,a1	//answer is large negative number
	bset	#neg_bit,a6@(fpsr_cc)
	bra	end_ovfr
e_rp_pos:
	lea	ext_pinf,a1	//answer is positive infinity
	bset	#inf_bit,a6@(fpsr_cc)
	bra	end_ovfr
//
//case DEST_FMT = DBL
//
dbl_rn:
	lea	ext_pinf,a1	//answer is +/- infinity
	bset	#inf_bit,a6@(fpsr_cc)
	bra	set_sign
dbl_rz:
	lea	dbl_plrg,a1	//answer is +/- large number
	bra	set_sign	//now go set the sign
dbl_rm:
	tstb	a0@(local_sgn)	//if negative overflow
	beq	d_rm_pos
d_rm_neg:
	lea	ext_pinf,a1	//answer is negative infinity
	orl	#neginf_mask,a6@(user_fpsr)
	bra	end_ovfr	//inf is same for all precisions (ext,dbl,sgl)
d_rm_pos:
	lea	dbl_plrg,a1	//answer is large positive number
	bra	end_ovfr
dbl_rp:
	tstb	a0@(local_sgn)	//if negative overflow
	beq	d_rp_pos
d_rp_neg:
	lea	dbl_plrg,a1	//answer is large negative number
	bset	#neg_bit,a6@(fpsr_cc)
	bra	end_ovfr
d_rp_pos:
	lea	ext_pinf,a1	//answer is positive infinity
	bset	#inf_bit,a6@(fpsr_cc)
	bra	end_ovfr
//
//case DEST_FMT = SGL
//
sgl_rn:
	lea	ext_pinf,a1	//answer is +/-  infinity
	bset	#inf_bit,a6@(fpsr_cc)
	bra	set_sign
sgl_rz:
	lea	sgl_plrg,a1	//anwer is +/- large number
	bra	set_sign
sgl_rm:
	tstb	a0@(local_sgn)	//if negative overflow
	beq	s_rm_pos
s_rm_neg:
	lea	ext_pinf,a1	//answer is negative infinity
	orl	#neginf_mask,a6@(user_fpsr)
	bra	end_ovfr
s_rm_pos:
	lea	sgl_plrg,a1	//answer is large positive number
	bra	end_ovfr
sgl_rp:
	tstb	a0@(local_sgn)	//if negative overflow
	beq	s_rp_pos
s_rp_neg:
	lea	sgl_plrg,a1	//answer is large negative number
	bset	#neg_bit,a6@(fpsr_cc)
	bra	end_ovfr
s_rp_pos:
	lea	ext_pinf,a1	//answer is postive infinity
	bset	#inf_bit,a6@(fpsr_cc)
	bra	end_ovfr

set_sign:
	tstb	a0@(local_sgn)	//if negative overflow
	beq	end_ovfr
neg_sign:
	bset	#neg_bit,a6@(fpsr_cc)

end_ovfr:
	movew	a1@(local_ex),a0@(local_ex) //do not overwrite sign
	movel	a1@(local_hi),a0@(local_hi)
	movel	a1@(local_lo),a0@(local_lo)
	rts


//
//	ERROR
//
error:
	rts
//
//	get_fline --- get f-line opcode of interrupted instruction
//
//	Returns opcode in the low word of d0.
//
get_fline:
	movel	a6@(user_fpi),a0	//opcode address
	movel	#0,a7@-	//reserve a word on the stack
	lea	a7@(2),a1	//point to low word of temporary
	movel	#2,d0		//count
	bsr	mem_read
	movel	a7@+,d0
	rts
//
// 	g_rndpr --- put rounding precision in d0{1:0}
//	
//	valid return codes are:
//		00 - extended 
//		01 - single
//		10 - double
//
// begin
// get rounding precision (cmdreg3b{6:5})
// begin
//  case	opclass = 011 (move out)
//	get destination format - this is the also the rounding precision
//
//  case	opclass = 0x0
//	if E3
//	    *case RndPr(from cmdreg3b{6:5} = 11  then RND_PREC = DBL
//	    *case RndPr(from cmdreg3b{6:5} = 10  then RND_PREC = SGL
//	     case RndPr(from cmdreg3b{6:5} = 00 | 01
//		use precision from FPCR{7:6}
//			case 00 then RND_PREC = EXT
//			case 01 then RND_PREC = SGL
//			case 10 then RND_PREC = DBL
//	else E1
//	     use precision in FPCR{7:6}
//	     case 00 then RND_PREC = EXT
//	     case 01 then RND_PREC = SGL
//	     case 10 then RND_PREC = DBL
// end
//
g_rndpr:
	bsr	g_opcls		//get opclass in d0{#2:#0}
	cmpw	#0x0003,d0	//check for opclass 011
	bne	op_0x0

//
// For move out instructions (opclass 011) the destination format
// is the same as the rounding precision.  Pass results from g_dfmtou.
//
	bsr 	g_dfmtou	
	rts
op_0x0:
	btst	#e3,a6@(e_byte)
	beq	unf_e1_exc	//branch to e1 underflow
unf_e3_exc:
	movel	a6@(cmdreg3b),d0	//rounding precision in d0{#10:#9}
	bfextu	d0{#9:#2},d0	//move the rounding prec bits to d0{#1:#0}
	cmpil	#0x2,d0
	beq	unff_sgl	//force precision is single
	cmpil	#0x3,d0		//force precision is double
	beq	unff_dbl
	movew	a6@(cmdreg3b),d0	//get the command word again
	andil	#0x7f,d0		//clear all except operation
	cmpil	#0x33,d0			
	beq	unf_fsgl	//fsglmul or fsgldiv
	cmpil	#0x30,d0
	beq	unf_fsgl	//fsgldiv or fsglmul
	bra	unf_fpcr
unf_e1_exc:
	movel	a6@(cmdreg1b),d0	//get 32 bits off the stack, 1st 16 bits
//				;are the command word
	andil	#0x00440000,d0	//clear all bits except bits 6 and 2
	cmpil	#0x00400000,d0
	beq	unff_sgl	//force single
	cmpil	#0x00440000,d0	//force double
	beq	unff_dbl
	movel	a6@(cmdreg1b),d0	//get the command word again
	andil	#0x007f0000,d0	//clear all bits except the operation
	cmpil	#0x00270000,d0
	beq	unf_fsgl	//fsglmul
	cmpil	#0x00240000,d0
	beq	unf_fsgl	//fsgldiv
	bra	unf_fpcr

//
// Convert to return format.  The values from cmdreg3b and the return
// values are:
//	cmdreg3b	return	     precision
//	--------	------	     ---------
//	  00,01		  0		ext
//	   10		  1		sgl
//	   11		  2		dbl
// Force single
//
unff_sgl:
	movel	#1,d0		//return 1
	rts
//
// Force double
//
unff_dbl:
	movel	#2,d0		//return 2
	rts
//
// Force extended
//
unf_fsgl:
	movel	#0,d0		
	rts
//
// Get rounding precision set in FPCR{7:6}.
//
unf_fpcr:
	movel	a6@(user_fpcr),d0 //rounding precision bits in d0{#7:#6}
	bfextu	d0{#24:#2},d0	//move the rounding prec bits to d0{#1:#0}
	rts
//
//	g_opcls --- put opclass in d0{2:0}
//
g_opcls:
	btst	#e3,a6@(e_byte)
	beq	opc_1b		//if set, go to cmdreg1b
opc_3b:
	clrl	d0		//if e3, only opclass 0x0 is possible
	rts
opc_1b:
	movel	a6@(cmdreg1b),d0
	bfextu	d0{#0:#3},d0	//shift opclass bits d0{#31:#29} to d0{#2:#0}
	rts
//
//	g_dfmtou --- put destination format in d0{1:0}
//
//	If E1, the format is from cmdreg1b{12:10}
//	If E3, the format is extended.
//
//	Dest. Fmt.	
//		extended  010 -> 00
//		single    001 -> 01
//		double    101 -> 10
//
g_dfmtou:
	btst	#e3,a6@(e_byte)
	beq	op011
	clrl	d0		//if e1, size is always ext
	rts
op011:
	movel	a6@(cmdreg1b),d0
	bfextu	d0{#3:#3},d0	//dest fmt from cmdreg1b{#12:#10}
	cmpb	#1,d0		//check for single
	bne	not_sgl
	movel	#1,d0
	rts
not_sgl:
	cmpb	#5,d0		//check for double
	bne	not_dbl
	movel	#2,d0
	rts
not_dbl:
	clrl	d0		//must be extended
	rts

//
//
// Final result table for unf_sub. Note that the negative counterparts
// are unnecessary as unf_sub always returns the sign separately from
// the exponent.
//					;+zero
ext_pzro: 	.int	0x00000000,0x00000000,0x00000000,0x00000000	
//					;+zero
sgl_pzro: 	.int	0x3f810000,0x00000000,0x00000000,0x00000000	
//					;+zero
dbl_pzro: 	.int	0x3c010000,0x00000000,0x00000000,0x00000000	
//					;smallest +ext denorm
ext_psml: 	.int	0x00000000,0x00000000,0x00000001,0x00000000	
//					;smallest +sgl denorm
sgl_psml: 	.int	0x3f810000,0x00000100,0x00000000,0x00000000	
//					;smallest +dbl denorm
dbl_psml: 	.int	0x3c010000,0x00000000,0x00000800,0x00000000	
//
//	UNF_SUB --- underflow result calculation
//
// Input:
//	d0 	contains round precision
//	a0	points to input operand in the internal extended format
//
// Output:
//	a0 	points to correct internal extended precision result.
//

tblunf:
	.int	uext_rn
	.int	uext_rz
	.int	uext_rm
	.int	uext_rp
	.int	usgl_rn
	.int	usgl_rz
	.int	usgl_rm
	.int	usgl_rp
	.int	udbl_rn
	.int	udbl_rz
	.int	udbl_rm
	.int	udbl_rp
	.int	udbl_rn
	.int	udbl_rz
	.int	udbl_rm
	.int	udbl_rp

	.globl	unf_sub
unf_sub:
	lsll	#2,d0		//move round precision to d0{#3:#2}
	bfextu	a6@(fpcr_mode){#2:#2},d1 //set round mode
	orl	d1,d0		//index is fmt:mode in d0{#3:#0}
	lea	tblunf,a1	//load a1 with table address
	movel	a1@(d0:l:4),a1	//use d0 as index to the table
	jmp	a1@		//go to the correct routine
//
//case DEST_FMT = EXT
//
uext_rn:
	lea	ext_pzro,a1	//answer is +/- zero
	bset	#z_bit,a6@(fpsr_cc)
	bra	uset_sign	//now go set the sign	
uext_rz:
	lea	ext_pzro,a1	//answer is +/- zero
	bset	#z_bit,a6@(fpsr_cc)
	bra	uset_sign	//now go set the sign
uext_rm:
	tstb	a0@(local_sgn)	//if negative underflow
	beq	ue_rm_pos
ue_rm_neg:
	lea	ext_psml,a1	//answer is negative smallest denorm
	bset	#neg_bit,a6@(fpsr_cc)
	bra	end_unfr
ue_rm_pos:
	lea	ext_pzro,a1	//answer is positive zero
	bset	#z_bit,a6@(fpsr_cc)
	bra	end_unfr
uext_rp:
	tstb	a0@(local_sgn)	//if negative underflow
	beq	ue_rp_pos
ue_rp_neg:
	lea	ext_pzro,a1	//answer is negative zero
	oril	#negz_mask,a6@(user_fpsr)
	bra	end_unfr
ue_rp_pos:
	lea	ext_psml,a1	//answer is positive smallest denorm
	bra	end_unfr
//
//case DEST_FMT = DBL
//
udbl_rn:
	lea	dbl_pzro,a1	//answer is +/- zero
	bset	#z_bit,a6@(fpsr_cc)
	bra	uset_sign
udbl_rz:
	lea	dbl_pzro,a1	//answer is +/- zero
	bset	#z_bit,a6@(fpsr_cc)
	bra	uset_sign	//now go set the sign
udbl_rm:
	tstb	a0@(local_sgn)	//if negative overflow
	beq	ud_rm_pos
ud_rm_neg:
	lea	dbl_psml,a1	//answer is smallest denormalized negative
	bset	#neg_bit,a6@(fpsr_cc)
	bra	end_unfr
ud_rm_pos:
	lea	dbl_pzro,a1	//answer is positive zero
	bset	#z_bit,a6@(fpsr_cc)
	bra	end_unfr
udbl_rp:
	tstb	a0@(local_sgn)	//if negative overflow
	beq	ud_rp_pos
ud_rp_neg:
	lea	dbl_pzro,a1	//answer is negative zero
	oril	#negz_mask,a6@(user_fpsr)
	bra	end_unfr
ud_rp_pos:
	lea	dbl_psml,a1	//answer is smallest denormalized negative
	bra	end_unfr
//
//case DEST_FMT = SGL
//
usgl_rn:
	lea	sgl_pzro,a1	//answer is +/- zero
	bset	#z_bit,a6@(fpsr_cc)
	bra	uset_sign
usgl_rz:
	lea	sgl_pzro,a1	//answer is +/- zero
	bset	#z_bit,a6@(fpsr_cc)
	bra	uset_sign
usgl_rm:
	tstb	a0@(local_sgn)	//if negative overflow
	beq	us_rm_pos
us_rm_neg:
	lea	sgl_psml,a1	//answer is smallest denormalized negative
	bset	#neg_bit,a6@(fpsr_cc)
	bra	end_unfr
us_rm_pos:
	lea	sgl_pzro,a1	//answer is positive zero
	bset	#z_bit,a6@(fpsr_cc)
	bra	end_unfr
usgl_rp:
	tstb	a0@(local_sgn)	//if negative overflow
	beq	us_rp_pos
us_rp_neg:
	lea	sgl_pzro,a1	//answer is negative zero
	oril	#negz_mask,a6@(user_fpsr)
	bra	end_unfr
us_rp_pos:
	lea	sgl_psml,a1	//answer is smallest denormalized positive
	bra	end_unfr

uset_sign:
	tstb	a0@(local_sgn)	//if negative overflow
	beq	end_unfr
uneg_sign:
	bset	#neg_bit,a6@(fpsr_cc)

end_unfr:
	movew	a1@(local_ex),a0@(local_ex) //be careful not to overwrite sign
	movel	a1@(local_hi),a0@(local_hi)
	movel	a1@(local_lo),a0@(local_lo)
	rts
//
//	reg_dest --- write byte, word, or long data to Dn
//
//
// Input:
//	L_SCR1: Data 
//	d1:     data size and dest register number formatted as:
//
//	32		5    4     3     2     1     0
//       -----------------------------------------------
//       |        0        |    Size   |  Dest Reg #   |
//       -----------------------------------------------
//
//	Size is:
//		0 - Byte
//		1 - Word
//		2 - Long/Single
//
pregdst:
	.int	byte_d0
	.int	byte_d1
	.int	byte_d2
	.int	byte_d3
	.int	byte_d4
	.int	byte_d5
	.int	byte_d6
	.int	byte_d7
	.int	word_d0
	.int	word_d1
	.int	word_d2
	.int	word_d3
	.int	word_d4
	.int	word_d5
	.int	word_d6
	.int	word_d7
	.int	long_d0
	.int	long_d1
	.int	long_d2
	.int	long_d3
	.int	long_d4
	.int	long_d5
	.int	long_d6
	.int	long_d7

reg_dest:
	lea	pregdst,a0
	movel	a0@(d1:l:4),a0
	jmp	a0@

byte_d0:
	moveb	a6@(l_scr1),a6@(user_d0+3)
	rts
byte_d1:
	moveb	a6@(l_scr1),a6@(user_d1+3)
	rts
byte_d2:
	moveb	a6@(l_scr1),d2
	rts
byte_d3:
	moveb	a6@(l_scr1),d3
	rts
byte_d4:
	moveb	a6@(l_scr1),d4
	rts
byte_d5:
	moveb	a6@(l_scr1),d5
	rts
byte_d6:
	moveb	a6@(l_scr1),d6
	rts
byte_d7:
	moveb	a6@(l_scr1),d7
	rts
word_d0:
	movew	a6@(l_scr1),a6@(user_d0+2)
	rts
word_d1:
	movew	a6@(l_scr1),a6@(user_d1+2)
	rts
word_d2:
	movew	a6@(l_scr1),d2
	rts
word_d3:
	movew	a6@(l_scr1),d3
	rts
word_d4:
	movew	a6@(l_scr1),d4
	rts
word_d5:
	movew	a6@(l_scr1),d5
	rts
word_d6:
	movew	a6@(l_scr1),d6
	rts
word_d7:
	movew	a6@(l_scr1),d7
	rts
long_d0:
	movel	a6@(l_scr1),a6@(user_d0)
	rts
long_d1:
	movel	a6@(l_scr1),a6@(user_d1)
	rts
long_d2:
	movel	a6@(l_scr1),d2
	rts
long_d3:
	movel	a6@(l_scr1),d3
	rts
long_d4:
	movel	a6@(l_scr1),d4
	rts
long_d5:
	movel	a6@(l_scr1),d5
	rts
long_d6:
	movel	a6@(l_scr1),d6
	rts
long_d7:
	movel	a6@(l_scr1),d7
	rts
	
