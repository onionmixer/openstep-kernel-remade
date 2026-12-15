//
//	smovecr.sa 3.1 12/10/90
//
//	The entry point sMOVECR returns the constant at the
//	offset given in the instruction field.
//
//	Input: An offset in the instruction word.
//
//	Output:	The constant rounded to the user's rounding
//		mode unchecked for overflow.
//
//	Modified: fp0.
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

	
	
	
	
	
	
	
	
	
	
	

fzero: 	.int	00000000
//
//	FMOVECR 
//
	.globl	smovcr
smovcr:
	bfextu	a6@(cmdreg1b){#9:#7},d0 //get offset
	bfextu	a6@(user_fpcr){#26:#2},d1 //get rmode
//
// check range of offset
//
	tstb	d0		//if zero, offset is to pi
	beq	pi_tbl		//it is pi
	cmpib	#0x0a,d0		//check range 0x01 - 0x0a
	ble	z_val		//if in this range, return zero
	cmpib	#0x0e,d0		//check range 0x0b - 0x0e
	ble	sm_tbl		//valid constants in this range
	cmpib	#0x2f,d0		//check range 0x10 - 0x2f
	ble	z_val		//if in this range, return zero 
	cmpib	#0x3f,d0		//check range 0x30 - 0x3f
	ble  	bg_tbl		//valid constants in this range
z_val:
	fmoves	fzero,fp0
	rts
pi_tbl:
	tstb	d1		//offset is zero, check for rmode
	beq	pi_rn		//if zero, rn mode
	cmpib	#0x3,d1		//check for rp
	beq	pi_rp		//if 3, rp mode
pi_rzrm:
	lea	pirzrm,a0	//rmode is rz or rm, load pirzrm in a0
	bra	set_finx
pi_rn:
	lea	pirn,a0		//rmode is rn, load pirn in a0
	bra	set_finx
pi_rp:
	lea	pirp,a0		//rmode is rp, load pirp in a0
	bra	set_finx
sm_tbl:
	subil	#0xb,d0		//make offset in 0 - 4 range
	tstb	d1		//check for rmode
	beq	sm_rn		//if zero, rn mode
	cmpib	#0x3,d1		//check for rp
	beq	sm_rp		//if 3, rp mode
sm_rzrm:
	lea	smalrzrm,a0	//rmode is rz or rm, load smrzrm in a0
	cmpib	#0x2,d0		//check if result is inex
	ble	set_finx	//if 0 - 2, it is inexact
	bra	no_finx		//if 3, it is exact
sm_rn:
	lea	smalrn,a0	//rmode is rn, load smrn in a0
	cmpib	#0x2,d0		//check if result is inex
	ble	set_finx	//if 0 - 2, it is inexact
	bra	no_finx		//if 3, it is exact
sm_rp:
	lea	smalrp,a0	//rmode is rp, load smrp in a0
	cmpib	#0x2,d0		//check if result is inex
	ble	set_finx	//if 0 - 2, it is inexact
	bra	no_finx		//if 3, it is exact
bg_tbl:
	subil	#0x30,d0		//make offset in 0 - f range
	tstb	d1		//check for rmode
	beq	bg_rn		//if zero, rn mode
	cmpib	#0x3,d1		//check for rp
	beq	bg_rp		//if 3, rp mode
bg_rzrm:
	lea	bigrzrm,a0	//rmode is rz or rm, load bgrzrm in a0
	cmpib	#0x1,d0		//check if result is inex
	ble	set_finx	//if 0 - 1, it is inexact
	cmpib	#0x7,d0		//second check
	ble	no_finx		//if 0 - 7, it is exact
	bra	set_finx	//if 8 - f, it is inexact
bg_rn:
	lea	bigrn,a0	//rmode is rn, load bgrn in a0
	cmpib	#0x1,d0		//check if result is inex
	ble	set_finx	//if 0 - 1, it is inexact
	cmpib	#0x7,d0		//second check
	ble	no_finx		//if 0 - 7, it is exact
	bra	set_finx	//if 8 - f, it is inexact
bg_rp:
	lea	bigrp,a0	//rmode is rp, load smrp in a0
	cmpib	#0x1,d0		//check if result is inex
	ble	set_finx	//if 0 - 1, it is inexact
	cmpib	#0x7,d0		//second check
	ble	no_finx		//if 0 - 7, it is exact
//	bra	set_finx	;if 8 - f, it is inexact
set_finx:
	orl	#inx2a_mask,a6@(user_fpsr) //set inex2/ainex
no_finx:
	mulul	#12,d0			//use offset to point into tables
	movel	d1,a6@(l_scr1)		//load mode for round call
	bfextu	a6@(user_fpcr){#24:#2},d1	//get precision
	tstl	d1			//check if extended precision
//
// Precision is extended
//
	bne	not_ext			//if extended, do not call round
	fmovemx a0@(d0),fp0-fp0		//return result in fp0
	rts
//
// Precision is single or double
//
not_ext:
	swap	d1			//rnd prec in upper word of d1
	addl	a6@(l_scr1),d1		//merge rmode in low word of d1
	movel	a0@(d0),a6@(fp_scr1)	//load first word to temp storage
	movel	a0@(4,d0),a6@(fp_scr1+4)	//load second word
	movel	a0@(8,d0),a6@(fp_scr1+8)	//load third word
	clrl	d0			//clear g,r,s
	lea	a6@(fp_scr1),a0
	btst	#sign_bit,a0@(local_ex)
	sne	a0@(local_sgn)		//convert to internal ext format
	
	bsr	round			//go round the mantissa

	bfclr	a0@(local_sgn){#0:#8}	//convert back to ieee ext format
	beq	fin_fcr
	bset	#sign_bit,a0@(local_ex)
fin_fcr:
	fmovemx a0@,fp0-fp0
	rts

	
