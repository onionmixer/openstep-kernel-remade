//
//	get_op.sa 3.5 4/26/91
//
//  Description: This routine is called by the unsupported format/data
// type exception handler ('unsupp' - vector 55) and the unimplemented
// instruction exception handler ('unimp' - vector 11).  'get_op'
// determines the opclass (0, 2, or 3) and branches to the
// opclass handler routine.  See 68881/2 User's Manual table 4-11
// for a description of the opclasses.
//
// For UNSUPPORTED data/format (exception vector 55) and for
// UNIMPLEMENTED instructions (exception vector 11) the following
// applies:
//
// - For unnormormalized numbers (opclass 0, 2, or 3) the
// number(s) is normalized and the operand type tag is updated.
//		
// - For a packed number (opclass 2) the number is unpacked and the
// operand type tag is updated.
//
// - For denormalized numbers (opclass 0 or 2) the number(s) is not
// changed but passed to the next module.  The next module for
// unimp is do_func, the next module for unsupp is res_func.
//
// For UNSUPPORTED data/format (exception vector 55) only the
// following applies:
//
// - If there is a move out with a packed number (opclass 3) the
// number is packed and written to user memory.  For the other
// opclasses the number(s) are written back to the fsave stack
// and the instruction is then restored back into the '040.  The
// '040 is then able to complete the instruction.
//
// For example:
// fadd.x fpm,fpn where the fpm contains an unnormalized number.
// The '040 takes an unsupported data trap and gets to this
// routine.  The number is normalized, put back on the stack and
// then an frestore is done to restore the instruction back into
// the '040.  The '040 then re-executes the fadd.x fpm,fpn with
// a normalized number in the source and the instruction is
// successful.
//		
// Next consider if in the process of normalizing the un-
// normalized number it becomes a denormalized number.  The
// routine which converts the unnorm to a norm (called mk_norm)
// detects this and tags the number as a denorm.  The routine
// res_func sees the denorm tag and converts the denorm to a
// norm.  The instruction is then restored back into the '040
// which re_executess the instruction.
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

	.globl	pirn,pirzrm,pirp
	.globl	smalrn,smalrzrm,smalrp
	.globl	bigrn,bigrzrm,bigrp

pirn:
	.int 0x40000000,0xc90fdaa2,0x2168c235    //pi
pirzrm:
	.int 0x40000000,0xc90fdaa2,0x2168c234    //pi
pirp:
	.int 0x40000000,0xc90fdaa2,0x2168c235    //pi

//round to nearest
smalrn:
	.int 0x3ffd0000,0x9a209a84,0xfbcff798    //log10(2)
	.int 0x40000000,0xadf85458,0xa2bb4a9a    //e
	.int 0x3fff0000,0xb8aa3b29,0x5c17f0bc    //log2(e)
	.int 0x3ffd0000,0xde5bd8a9,0x37287195    //log10(e)
	.int 0x00000000,0x00000000,0x00000000    //00
// round to zero;round to negative infinity
smalrzrm:
	.int 0x3ffd0000,0x9a209a84,0xfbcff798    //log10(2)
	.int 0x40000000,0xadf85458,0xa2bb4a9a    //e
	.int 0x3fff0000,0xb8aa3b29,0x5c17f0bb    //log2(e)
	.int 0x3ffd0000,0xde5bd8a9,0x37287195    //log10(e)
	.int 0x00000000,0x00000000,0x00000000    //00
// round to positive infinity
smalrp:
	.int 0x3ffd0000,0x9a209a84,0xfbcff799    //log10(2)
	.int 0x40000000,0xadf85458,0xa2bb4a9b    //e
	.int 0x3fff0000,0xb8aa3b29,0x5c17f0bc    //log2(e)
	.int 0x3ffd0000,0xde5bd8a9,0x37287195    //log10(e)
	.int 0x00000000,0x00000000,0x00000000    //00

//round to nearest
bigrn:
	.int 0x3ffe0000,0xb17217f7,0xd1cf79ac    //ln(2)
	.int 0x40000000,0x935d8ddd,0xaaa8ac17    //ln(10)
	.int 0x3fff0000,0x80000000,0x00000000    //10 ^ 0

	.globl	ptenrn
ptenrn:
	.int 0x40020000,0xa0000000,0x00000000    //10 ^ 1
	.int 0x40050000,0xc8000000,0x00000000    //10 ^ 2
	.int 0x400c0000,0x9c400000,0x00000000    //10 ^ 4
	.int 0x40190000,0xbebc2000,0x00000000    //10 ^ 8
	.int 0x40340000,0x8e1bc9bf,0x04000000    //10 ^ 16
	.int 0x40690000,0x9dc5ada8,0x2b70b59e    //10 ^ 32
	.int 0x40d30000,0xc2781f49,0xffcfa6d5    //10 ^ 64
	.int 0x41a80000,0x93ba47c9,0x80e98ce0    //10 ^ 128
	.int 0x43510000,0xaa7eebfb,0x9df9de8e    //10 ^ 256
	.int 0x46a30000,0xe319a0ae,0xa60e91c7    //10 ^ 512
	.int 0x4d480000,0xc9767586,0x81750c17    //10 ^ 1024
	.int 0x5a920000,0x9e8b3b5d,0xc53d5de5    //10 ^ 2048
	.int 0x75250000,0xc4605202,0x8a20979b    //10 ^ 4096
//round to minus infinity
bigrzrm:
	.int 0x3ffe0000,0xb17217f7,0xd1cf79ab    //ln(2)
	.int 0x40000000,0x935d8ddd,0xaaa8ac16    //ln(10)
	.int 0x3fff0000,0x80000000,0x00000000    //10 ^ 0

	.globl	ptenrm
ptenrm:
	.int 0x40020000,0xa0000000,0x00000000    //10 ^ 1
	.int 0x40050000,0xc8000000,0x00000000    //10 ^ 2
	.int 0x400c0000,0x9c400000,0x00000000    //10 ^ 4
	.int 0x40190000,0xbebc2000,0x00000000    //10 ^ 8
	.int 0x40340000,0x8e1bc9bf,0x04000000    //10 ^ 16
	.int 0x40690000,0x9dc5ada8,0x2b70b59d    //10 ^ 32
	.int 0x40d30000,0xc2781f49,0xffcfa6d5    //10 ^ 64
	.int 0x41a80000,0x93ba47c9,0x80e98cdf    //10 ^ 128
	.int 0x43510000,0xaa7eebfb,0x9df9de8d    //10 ^ 256
	.int 0x46a30000,0xe319a0ae,0xa60e91c6    //10 ^ 512
	.int 0x4d480000,0xc9767586,0x81750c17    //10 ^ 1024
	.int 0x5a920000,0x9e8b3b5d,0xc53d5de5    //10 ^ 2048
	.int 0x75250000,0xc4605202,0x8a20979a    //10 ^ 4096
//round to positive infinity
bigrp:
	.int 0x3ffe0000,0xb17217f7,0xd1cf79ac    //ln(2)
	.int 0x40000000,0x935d8ddd,0xaaa8ac17    //ln(10)
	.int 0x3fff0000,0x80000000,0x00000000    //10 ^ 0

	.globl	ptenrp
ptenrp:
	.int 0x40020000,0xa0000000,0x00000000    //10 ^ 1
	.int 0x40050000,0xc8000000,0x00000000    //10 ^ 2
	.int 0x400c0000,0x9c400000,0x00000000    //10 ^ 4
	.int 0x40190000,0xbebc2000,0x00000000    //10 ^ 8
	.int 0x40340000,0x8e1bc9bf,0x04000000    //10 ^ 16
	.int 0x40690000,0x9dc5ada8,0x2b70b59e    //10 ^ 32
	.int 0x40d30000,0xc2781f49,0xffcfa6d6    //10 ^ 64
	.int 0x41a80000,0x93ba47c9,0x80e98ce0    //10 ^ 128
	.int 0x43510000,0xaa7eebfb,0x9df9de8e    //10 ^ 256
	.int 0x46a30000,0xe319a0ae,0xa60e91c7    //10 ^ 512
	.int 0x4d480000,0xc9767586,0x81750c18    //10 ^ 1024
	.int 0x5a920000,0x9e8b3b5d,0xc53d5de6    //10 ^ 2048
	.int 0x75250000,0xc4605202,0x8a20979b    //10 ^ 4096

	
	
	

	.globl    get_op
	.globl    uns_getop
	.globl    uni_getop
get_op:
	clrb	a6@(dy_mo_flg)
	tstb	a6@(uflg_tmp)	//test flag for unsupp/unimp state
	beq	uni_getop

uns_getop:
	btst	#direction_bit,a6@(cmdreg1b)
	bne	opclass3	//branch if a fmove out (any kind)
	btst	#6,a6@(cmdreg1b)
	beq	uns_notpacked

	bfextu	a6@(cmdreg1b){#3:#3},d0
	cmpb	#3,d0
	beq	pack_source	//check for a packed src op, branch if so
uns_notpacked:
	bsr	chk_dy_mo	//set the dyadic/monadic flag
	tstb	a6@(dy_mo_flg)
	beq	src_op_ck	//if monadic, go check src op
//				;else, check dst op (fall through)

	btst	#7,a6@(dtag)
	beq	src_op_ck	//if dst op is norm, check src op
	bra	dst_ex_dnrm	//else, handle destination unnorm/dnrm

uni_getop:
	bfextu	a6@(cmdreg1b){#0:#6},d0 //get opclass and src fields
	cmpil	#0x17,d0		//if op class and size fields are 0x17, 
//				;it is FMOVECR; if not, continue
//
// If the instruction is fmovecr, exit get_op.  It is handled
// in do_func and smovecr.sa.
//
	bne	not_fmovecr	//handle fmovecr as an unimplemented inst
	rts

not_fmovecr:
	btst	#e1,a6@(e_byte)	//if set, there is a packed operand
	bne	pack_source	//check for packed src op, branch if so

// The following lines of are coded to optimize on normalized operands
	moveb	a6@(stag),d0
	orb	a6@(dtag),d0	//check if either of stag/dtag msb set
	bmi	dest_op_ck	//if so, some op needs to be fixed
	rts

dest_op_ck:
	btst	#7,a6@(dtag)	//check for unsupported data types in
	beq	src_op_ck	//the destination, if not, check src op
	bsr	chk_dy_mo	//set dyadic/monadic flag
	tstb	a6@(dy_mo_flg)	//
	beq	src_op_ck	//if monadic, check src op
//
// At this point, destination has an extended denorm or unnorm.
//
dst_ex_dnrm:
	movew	a6@(fptemp_ex),d0 //get destination exponent
	andiw	#0x7fff,d0	//mask sign, check if exp = 0000
	beq	src_op_ck	//if denorm then check source op
//				;denorms are taken care of in res_func 
//				;(unsupp) or do_func (unimp)
//				;else unnorm fall through
	lea	a6@(fptemp),a0	//point a0 to dop - used in mk_norm
	bsr	mk_norm		//go normalize - mk_norm returns:
//				;L_SCR1{7:5} = operand tag 
//				;	(000 = norm, 100 = denorm)
//				;L_SCR1{4} = fpte15 or ete15 
//				;	0 = exp >  $3fff
//				;	1 = exp <= $3fff
//				;and puts the normalized num back 
//				;on the fsave stack
//
	moveb a6@(l_scr1),a6@(dtag) //write the new tag & fpte15 
//				;to the fsave stack and fall 
//				;through to check source operand
//
src_op_ck:
	btst	#7,a6@(stag)
	beq	end_getop	//check for unsupported data types on the
//				;source operand
	btst	#5,a6@(stag)
	bne	src_sd_dnrm	//if bit 5 set, handle sgl/dbl denorms
//
// At this point only unnorms or extended denorms are possible.
//
src_ex_dnrm:
	movew	a6@(etemp_ex),d0 //get source exponent
	andiw	#0x7fff,d0	//mask sign, check if exp = 0000
	beq	end_getop	//if denorm then exit, denorms are 
//				;handled in do_func
	lea	a6@(etemp),a0	//point a0 to sop - used in mk_norm
	bsr	mk_norm		//go normalize - mk_norm returns:
//				;L_SCR1{7:5} = operand tag 
//				;	(000 = norm, 100 = denorm)
//				;L_SCR1{4} = fpte15 or ete15 
//				;	0 = exp >  $3fff
//				;	1 = exp <= $3fff
//				;and puts the normalized num back 
//				;on the fsave stack
//
	moveb	a6@(l_scr1),a6@(stag) //write the new tag & ete15 
	rts			//end_getop

//
// At this point, only single or double denorms are possible.
// If the inst is not fmove, normalize the source.  If it is,
// do nothing to the input.
//
src_sd_dnrm:
	btst	#4,a6@(cmdreg1b)	//differentiate between sgl/dbl denorm
	bne	is_double
is_single:
	movew	#0x3f81,d1	//write bias for sgl denorm
	bra	common		//goto the common code
is_double:
	movew	#0x3c01,d1	//write the bias for a dbl denorm
common:
	btst	#sign_bit,a6@(etemp_ex) //grab sign bit of mantissa
	beq	pos	
	bset	#15,d1		//set sign bit because it is negative
pos:
	movew	d1,a6@(etemp_ex)
//				;put exponent on stack

	movew	a6@(cmdreg1b),d1
	andw	#0xe3ff,d1	//clear out source specifier
	orw	#0x0800,d1	//set source specifier to extended prec
	movew	d1,a6@(cmdreg1b)	//write back to the command word in stack
//				;this is needed to fix unsupp data stack
	lea	a6@(etemp),a0	//point a0 to sop
	
	bsr	mk_norm		//convert sgl/dbl denorm to norm
	moveb	a6@(l_scr1),a6@(stag) //put tag into source tag reg - d0
	rts			//end_getop
//
// At this point, the source is definitely packed, whether
// instruction is dyadic or monadic is still unknown
//
pack_source:
	movel	a6@(fptemp_lo),a6@(etemp)	//write ms part of packed 
//				;number to etemp slot
	bsr	chk_dy_mo	//set dyadic/monadic flag
	bsr	unpack

	tstb	a6@(dy_mo_flg)
	beq	end_getop	//if monadic, exit
//				;else, fix FPTEMP
pack_dya:
	bfextu	a6@(cmdreg1b){#6:#3},d0 //extract dest fp reg
	movel	#7,d1
	subl	d0,d1
	clrl	d0
	bset	d1,d0		//set up d0 as a dynamic register mask
	fmovemx d0,a6@(fptemp)	//write to fptemp

	btst	#7,a6@(dtag)	//check dest tag for unnorm or denorm
	bne	dst_ex_dnrm	//else, handle the unnorm or ext denorm
//
// Dest is not denormalized.  Check for norm, and set fpte15 
// accordingly.
//
	moveb	a6@(dtag),d0
	andib	#0xf0,d0		//strip to only dtag:fpte15
	tstb	d0		//check for normalized value
	bne	end_getop	//if inf/nan/zero leave get_op
	movew	a6@(fptemp_ex),d0
	andiw	#0x7fff,d0
	cmpiw	#0x3fff,d0	//check if fpte15 needs setting
	bge	end_getop	//if >= 0x3fff, leave fpte15=0
	orb	#0x10,a6@(dtag)
	bra	end_getop

//
// At this point, it is either an fmoveout packed, unnorm or denorm
//
opclass3:
	clrb	a6@(dy_mo_flg)	//set dyadic/monadic flag to monadic
	bfextu	a6@(cmdreg1b){#4:#2},d0
	cmpib	#3,d0
	bne	src_ex_dnrm	//if not equal, must be unnorm or denorm
//				;else it is a packed move out
//				;exit
end_getop:
	rts

//
// Sets the DY_MO_FLG correctly. This is used only on if it is an
// unuspported data type exception.  Set if dyadic.
//
chk_dy_mo:
	movew	a6@(cmdreg1b),d0	
	btst	#5,d0		//testing extension command word
	beq	set_mon		//if bit 5 = 0 then monadic
	btst	#4,d0		//know that bit 5 = 1
	beq	set_dya		//if bit 4 = 0 then dyadic
	andiw	#0x007f,d0	//get rid of all but extension bits {#6:#0}
	cmpiw 	#0x0038,d0	//if extension = 0x38 then fcmp (dyadic)
	bne	set_mon
set_dya:
	st	a6@(dy_mo_flg)	//set the inst flag type to dyadic
	rts
set_mon:
	clrb	a6@(dy_mo_flg)	//set the inst flag type to monadic
	rts
//
//	MK_NORM
//
// Normalizes unnormalized numbers, sets tag to norm or denorm, sets unfl
// exception if denorm.
//
// CASE opclass 0x0 unsupp
//	mk_norm till msb set
//	set tag = norm
//
// CASE opclass 0x0 unimp
//	mk_norm till msb set or exp = 0
//	if integer bit = 0
//	   tag = denorm
//	else
//	   tag = norm
//
// CASE opclass 011 unsupp
//	mk_norm till msb set or exp = 0
//	if integer bit = 0
//	   tag = denorm
//	   set unfl_nmcexe = 1
//	else
//	   tag = norm
//
// if exp <= $3fff
//   set ete15 or fpte15 = 1
// else set ete15 or fpte15 = 0

// input:
//	a0 = points to operand to be normalized
// output:
//	L_SCR1{7:5} = operand tag (000 = norm, 100 = denorm)
//	L_SCR1{4}   = fpte15 or ete15 (0 = exp > $3fff, 1 = exp <=$3fff)
//	the normalized operand is placed back on the fsave stack
mk_norm:	
	clrl	a6@(l_scr1)
	bclr	#sign_bit,a0@(local_ex)
	sne	a0@(local_sgn)	//transform into internal extended format

	cmpib	#0x2c,a6@(1+exc_vec) //check if unimp
	bne	uns_data	//branch if unsupp
	bsr	uni_inst	//call if unimp (opclass 0x0)
	bra	reload
uns_data:
	btst	#direction_bit,a6@(cmdreg1b) //check transfer direction
	bne	bit_set		//branch if set (opclass 011)
	bsr	uns_opx		//call if opclass 0x0
	bra	reload
bit_set:
	bsr	uns_op3		//opclass 011
reload:
	cmpw	#0x3fff,a0@(local_ex) //if exp > 0x3fff
	bgt	end_mk		//   fpte15/ete15 already set to 0
	bset	#4,a6@(l_scr1)	//else set fpte15/ete15 to 1
//				;calling routine actually sets the 
//				;value on the stack (along with the 
//				;tag), since this routine doesn't 
//				;know if it should set ete15 or fpte15
//				;ie, it doesn't know if this is the 
//				;src op or dest op.
end_mk:
	bfclr	a0@(local_sgn){#0:#8}
	beq	end_mk_pos
	bset	#sign_bit,a0@(local_ex) //convert back to ieee format
end_mk_pos:
	rts
//
//     CASE opclass 011 unsupp
//
uns_op3:
	bsr	nrm_zero	//normalize till msb = 1 or exp = zero
	btst	#7,a0@(local_hi)	//if msb = 1
	bne	no_unfl		//then branch
set_unfl:
	orw	#dnrm_tag,a6@(l_scr1) //set denorm tag
	bset	#unfl_bit,a6@(fpsr_except) //set unfl exception bit
no_unfl:
	rts
//
//     CASE opclass 0x0 unsupp
//
uns_opx:
	bsr	nrm_zero	//normalize the number
	btst	#7,a0@(local_hi)	//check if integer bit (j-bit) is set 
	beq	uns_den		//if clear then now have a denorm
uns_nrm:
	orb	#norm_tag,a6@(l_scr1) //set tag to norm
	rts
uns_den:
	orb	#dnrm_tag,a6@(l_scr1) //set tag to denorm
	rts
//
//     CASE opclass 0x0 unimp
//
uni_inst:
	bsr	nrm_zero
	btst	#7,a0@(local_hi)	//check if integer bit (j-bit) is set 
	beq	uni_den		//if clear then now have a denorm
uni_nrm:
	orb	#norm_tag,a6@(l_scr1) //set tag to norm
	rts
uni_den:
	orb	#dnrm_tag,a6@(l_scr1) //set tag to denorm
	rts

//
//	Decimal to binary conversion
//
// Special cases of inf and NaNs are completed outside of decbin.  
// If the input is an snan, the snan bit is not set.
// 
// input:
//	ETEMP(a6)	- points to packed decimal string in memory
// output:
//	fp0	- contains packed string converted to extended precision
//	ETEMP	- same as fp0
unpack:
	movew	a6@(cmdreg1b),d0	//examine command word, looking for fmove's
	andw	#0x3b,d0
	beq	move_unpack	//special handling for fmove: must set fpsr_cc

	movew	a6@(etemp),d0	//get word with inf information
	bfextu	d0{#20:#12},d1	//get exponent into d1
	cmpiw	#0x0fff,d1	//test for inf or nan
	bne	try_zero	//if not equal, it is not special
	bfextu	d0{#17:#3},d1	//get se and y bits into d1
	cmpiw	#7,d1		//se and y bits must be on for special
	bne	try_zero	//if not on, it is not special
//input is of the special cases of inf and NaN
	tstl	a6@(etemp_hi)	//check ms mantissa
	bne	fix_nan		//if non-zero, it is a nan
	tstl	a6@(etemp_lo)	//check ls mantissa
	bne	fix_nan		//if non-zero, it is a nan
	bra	finish		//special already on stack
fix_nan:
	btst	#signan_bit,a6@(etemp_hi) //test for snan
	bne	finish
	orl	#snaniop_mask,a6@(user_fpsr) //always set snan if it is so
	bra	finish
try_zero:
	movew	a6@(etemp_ex+2),d0 //get word 4
	andiw	#0x000f,d0	//clear all but last ni(y)bble
	tstw	d0		//check for zero
	bne	not_spec
	tstl	a6@(etemp_hi)	//check words 3 and 2
	bne	not_spec
	tstl	a6@(etemp_lo)	//check words 1 and 0
	bne	not_spec
	tstl	a6@(etemp)	//test sign of the zero
	bge	pos_zero
	movel	#0x80000000,a6@(etemp) //write neg zero to etemp
	clrl	a6@(etemp_hi)
	clrl	a6@(etemp_lo)
	bra	finish
pos_zero:
	clrl	a6@(etemp)
	clrl	a6@(etemp_hi)
	clrl	a6@(etemp_lo)
	bra	finish

not_spec:
	fmovemx fp0-fp0,a7@-	//save fp0 - decbin returns in it
	bsr	decbin
	fmovex fp0,a6@(etemp)	//put the unpacked sop in the fsave stack
	fmovemx a7@+,fp0-fp0
	fmovel	#0,fpsr		//clr fpsr from decbin
	bra	finish

//
// Special handling for packed move in:  Same results as all other
// packed cases, but we must set the FPSR condition codes properly.
//
move_unpack:
	movew	a6@(etemp),d0	//get word with inf information
	bfextu	d0{#20:#12},d1	//get exponent into d1
	cmpiw	#0x0fff,d1	//test for inf or nan
	bne	mtry_zero	//if not equal, it is not special
	bfextu	d0{#17:#3},d1	//get se and y bits into d1
	cmpiw	#7,d1		//se and y bits must be on for special
	bne	mtry_zero	//if not on, it is not special
//input is of the special cases of inf and NaN
	tstl	a6@(etemp_hi)	//check ms mantissa
	bne	mfix_nan		//if non-zero, it is a nan
	tstl	a6@(etemp_lo)	//check ls mantissa
	bne	mfix_nan		//if non-zero, it is a nan
//input is inf
	orl	#inf_mask,a6@(user_fpsr) //set i bit
	tstl	a6@(etemp)	//check sign
	bge	finish
	orl	#neg_mask,a6@(user_fpsr) //set n bit
	bra	finish		//special already on stack
mfix_nan:
	orl	#nan_mask,a6@(user_fpsr) //set nan bit
	moveb	#nan_tag,a6@(stag)	//set stag to nan
	btst	#signan_bit,a6@(etemp_hi) //test for snan
	bne	mn_snan
	orl	#snaniop_mask,a6@(user_fpsr) //set snan bit
	btst	#snan_bit,a6@(fpcr_enable) //test for snan enabled
	bne	mn_snan
	bset	#signan_bit,a6@(etemp_hi) //force snans to qnans
mn_snan:
	tstl	a6@(etemp)	//check for sign
	bge	finish		//if clr, go on
	orl	#neg_mask,a6@(user_fpsr) //set n bit
	bra	finish

mtry_zero:
	movew	a6@(etemp_ex+2),d0 //get word 4
	andiw	#0x000f,d0	//clear all but last ni(y)bble
	tstw	d0		//check for zero
	bne	mnot_spec
	tstl	a6@(etemp_hi)	//check words 3 and 2
	bne	mnot_spec
	tstl	a6@(etemp_lo)	//check words 1 and 0
	bne	mnot_spec
	tstl	a6@(etemp)	//test sign of the zero
	bge	mpos_zero
	orl	#neg_mask+z_mask,a6@(user_fpsr) //set n and z
	movel	#0x80000000,a6@(etemp) //write neg zero to etemp
	clrl	a6@(etemp_hi)
	clrl	a6@(etemp_lo)
	bra	finish
mpos_zero:
	orl	#z_mask,a6@(user_fpsr) //set z
	clrl	a6@(etemp)
	clrl	a6@(etemp_hi)
	clrl	a6@(etemp_lo)
	bra	finish

mnot_spec:
	fmovemx fp0-fp0,a7@-	//save fp0 - decbin returns in it
	bsr	decbin
	fmovex fp0,a6@(etemp)
//				;put the unpacked sop in the fsave stack
	fmovemx a7@+,fp0-fp0

finish:
	movew	a6@(cmdreg1b),d0	//get the command word
	andw	#0xfbff,d0	//change the source specifier field to 
//				;extended (was packed).
	movew	d0,a6@(cmdreg1b)	//write command word back to fsave stack
//				;we need to do this so the 040 will 
//				;re-execute the inst. without taking 
//				;another packed trap.

fix_stag:
//Converted result is now in etemp on fsave stack, now set the source 
//tag (stag) 
//	if (ete =$7fff) then INF or NAN
//		if (etemp = $x.0----0) then
//			stag = INF
//		else
//			stag = NAN
//	else
//		if (ete = $0000) then
//			stag = ZERO
//		else
//			stag = NORM
//
// Note also that the etemp_15 bit (just right of the stag) must
// be set accordingly.  
//
	movew		a6@(etemp_ex),d1
	andiw		#0x7fff,d1   //strip sign
	cmpw  		#0x7fff,d1
	bne  		z_or_nrm
	movel		a6@(etemp_hi),d1
	bne		is_nan
	movel		a6@(etemp_lo),d1
	bne		is_nan
is_inf:
	moveb		#0x40,a6@(stag)
	movel		#0x40,d0
	rts
is_nan:
	moveb		#0x60,a6@(stag)
	movel		#0x60,d0
	rts
z_or_nrm:
	tstw		d1  
	bne		is_nrm
is_zro:
// For a zero, set etemp_15
	moveb		#0x30,a6@(stag)
	movel		#0x20,d0
	rts
is_nrm:
// For a norm, check if the exp <= $3fff; if so, set etemp_15
	cmpiw		#0x3fff,d1
	ble		set_bit15
	moveb		#0,a6@(stag)
	bra		end_is_nrm
set_bit15:
	moveb		#0x10,a6@(stag)
end_is_nrm:
	movel		#0,d0
end_fix:
	rts
 
end_get:
	rts
	
