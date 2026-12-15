//
//	res_func.sa 3.9 7/29/91
//
// Normalizes denormalized numbers if necessary and updates the
// stack frame.  The function is then restored back into the
// machine and the 040 completes the operation.  This routine
// is only used by the unsupported data type/format handler.
// (Exception vector 55).
//
// For packed move out (fmove.p fpm,<ea>) the operation is
// completed here; data is packed and moved to user memory. 
// The stack is restored to the 040 only in the case of a
// reportable exception in the conversion.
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

#if	NeXT
// floating point immediate constants (i.e. "op.d #:xxx") don't work in our assembler
nx_c1:		.int	0x41dfffff,0xffc00000
nx_c2:		.int	0xc1e00000,0x00000000
nx_c3:		.int	0x41dfffff,0xffe00000
nx_c4:		.int	0xc1e00000,0x00100000
#endif	NeXT

sp_bnds:	.word	0x3f81,0x407e
		.word	0x3f6a,0x0000
dp_bnds:	.word	0x3c01,0x43fe
		.word	0x3bcd,0x0000

	
	
	
	
	
	
	
	
	
	
	
	
	
	
	

	.globl	res_func
	.globl 	p_move

res_func:
	clrb	a6@(dnrm_flg)
	clrb	a6@(res_flg)
	clrb	a6@(cu_only)
	tstb	a6@(dy_mo_flg)
	beq	monadic
dyadic:
	btst	#7,a6@(dtag)	//if dop = norm=000, zero=001,
//				;inf=010 or nan=011
	beq	monadic		//then branch
//				;else denorm
// HANDLE DESTINATION DENORM HERE
//				;set dtag to norm
//				;write the tag & fpte15 to the fstack
	lea	a6@(fptemp),a0

	bclr	#sign_bit,a0@(local_ex)
	sne	a0@(local_sgn)

	bsr	nrm_set		//normalize number (exp will go negative)
	bclr	#sign_bit,a0@(local_ex) //get rid of false sign
	bfclr	a0@(local_sgn){#0:#8}	//change back to ieee ext format
	beq	dpos
	bset	#sign_bit,a0@(local_ex)
dpos:
	bfclr	a6@(dtag){#0:#4}	//set tag to normalized, fpte15 = 0
	bset	#4,a6@(dtag)	//set fpte15
	orb	#0x0f,a6@(dnrm_flg)
monadic:
	lea	a6@(etemp),a0
	btst	#direction_bit,a6@(cmdreg1b)	//check direction
	bne	opclass3			//it is a mv out
//
// At this point, only oplcass 0 and 2 possible
//
	btst	#7,a6@(stag)	//if sop = norm=000, zero=001,
//				;inf=010 or nan=011
	bne	mon_dnrm	//else denorm
	tstb	a6@(dy_mo_flg)	//all cases of dyadic instructions would
	bne	normal		//require normalization of denorm

// At this point:
//	monadic instructions:	fabs  = $18  fneg   = $1a  ftst   = $3a
//				fmove = $00  fsmove = $40  fdmove = $44
//				fsqrt = $05* fssqrt = $41  fdsqrt = $45
//				(*fsqrt reencoded to $05)
//
	movew	a6@(cmdreg1b),d0	//get command register
	andil	#0x7f,d0			//strip to only command word
//
// At this point, fabs, fneg, fsmove, fdmove, ftst, fsqrt, fssqrt, and 
// fdsqrt are possible.
// For cases fabs, fneg, fsmove, and fdmove goto spos (do not normalize)
// For cases fsqrt, fssqrt, and fdsqrt goto nrm_src (do normalize)
//
	btst	#0,d0
	bne	normal			//weed out fsqrt instructions
//
// cu_norm handles fmove in instructions with normalized inputs.
// The routine round is used to correctly round the input for the
// destination precision and mode.
//
cu_norm:
	st	a6@(cu_only)		//set cu-only inst flag
	movew	a6@(cmdreg1b),d0
	andib	#0x3b,d0		//isolate bits to select inst
	tstb	d0
	beq	cu_nmove	//if zero, it is an fmove
	cmpib	#0x18,d0
	beq	cu_nabs		//if 0x18, it is fabs
	cmpib	#0x1a,d0
	beq	cu_nneg		//if 0x1a, it is fneg
//
// Inst is ftst.  Check the source operand and set the cc's accordingly.
// No write is done, so simply rts.
//
cu_ntst:
	movew	a0@(local_ex),d0
	bclr	#15,d0
	sne	a0@(local_sgn)
	beq	cu_ntpo
	orl	#neg_mask,a6@(user_fpsr) //set n
cu_ntpo:
	cmpiw	#0x7fff,d0	//test for inf/nan
	bne	cu_ntcz
	tstl	a0@(local_hi)
	bne	cu_ntn
	tstl	a0@(local_lo)
	bne	cu_ntn
	orl	#inf_mask,a6@(user_fpsr)
	rts
cu_ntn:
	orl	#nan_mask,a6@(user_fpsr)
	movel	a6@(etemp_ex),a6@(fptemp_ex)	//set up fptemp sign for 
//						;snan handler

	rts
cu_ntcz:
	tstl	a0@(local_hi)
	bne	cu_ntsx
	tstl	a0@(local_lo)
	bne	cu_ntsx
	orl	#z_mask,a6@(user_fpsr)
cu_ntsx:
	rts
//
// Inst is fabs.  Execute the absolute value function on the input.
// Branch to the fmove code.  If the operand is NaN, do nothing.
//
cu_nabs:
	moveb	a6@(stag),d0
	btst	#5,d0			//test for nan or zero
	bne	wr_etemp		//if either, simply write it
	bclr	#7,a0@(local_ex)		//do abs
	bra	cu_nmove		//fmove code will finish
//
// Inst is fneg.  Execute the negate value function on the input.
// Fall though to the fmove code.  If the operand is NaN, do nothing.
//
cu_nneg:
	moveb	a6@(stag),d0
	btst	#5,d0			//test for nan or zero
	bne	wr_etemp		//if either, simply write it
	bchg	#7,a0@(local_ex)		//do neg
//
// Inst is fmove.  This code also handles all result writes.
// If bit 2 is set, round is forced to double.  If it is clear,
// and bit 6 is set, round is forced to single.  If both are clear,
// the round precision is found in the fpcr.  If the rounding precision
// is double or single, round the result before the write.
//
cu_nmove:
	moveb	a6@(stag),d0
	andib	#0xe0,d0			//isolate stag bits
	bne	wr_etemp		//if not norm, simply write it
	btst	#2,a6@(cmdreg1b+1)	//check for rd
	bne	cu_nmrd
	btst	#6,a6@(cmdreg1b+1)	//check for rs
	bne	cu_nmrs
//
// The move or operation is not with forced precision.  Test for
// nan or inf as the input; if so, simply write it to FPn.  Use the
// FPCR_MODE byte to get rounding on norms and zeros.
//
cu_nmnr:
	bfextu	a6@(fpcr_mode){#0:#2},d0
	tstb	d0			//check for extended
	beq	cu_wrexn		//if so, just write result
	cmpib	#1,d0			//check for single
	beq	cu_nmrs			//fall through to double
//
// The move is fdmove or round precision is double.
//
cu_nmrd:
	movel	#2,d0			//set up the size for denorm
	movew	a0@(local_ex),d1		//compare exponent to double threshold
	andw	#0x7fff,d1	
	cmpw	#0x3c01,d1
	bls	cu_nunfl
	bfextu	a6@(fpcr_mode){#2:#2},d1	//get rmode
	orl	#0x00020000,d1		//or in rprec (double)
	clrl	d0			//clear g,r,s for round
	bclr	#sign_bit,a0@(local_ex)	//convert to internal format
	sne	a0@(local_sgn)
	bsr	round
	bfclr	a0@(local_sgn){#0:#8}
	beq	cu_nmrdc
	bset	#sign_bit,a0@(local_ex)
cu_nmrdc:
	movew	a0@(local_ex),d1		//check for overflow
	andw	#0x7fff,d1
	cmpw	#0x43ff,d1
	bge	cu_novfl		//take care of overflow case
	bra	cu_wrexn
//
// The move is fsmove or round precision is single.
//
cu_nmrs:
	movel	#1,d0
	movew	a0@(local_ex),d1
	andw	#0x7fff,d1
	cmpw	#0x3f81,d1
	bls	cu_nunfl
	bfextu	a6@(fpcr_mode){#2:#2},d1
	orl	#0x00010000,d1
	clrl	d0
	bclr	#sign_bit,a0@(local_ex)
	sne	a0@(local_sgn)
	bsr	round
	bfclr	a0@(local_sgn){#0:#8}
	beq	cu_nmrsc
	bset	#sign_bit,a0@(local_ex)
cu_nmrsc:
	movew	a0@(local_ex),d1
	andw	#0x7fff,d1
	cmpw	#0x407f,d1
	blt	cu_wrexn
//
// The operand is above precision boundaries.  Use t_ovfl to
// generate the correct value.
//
cu_novfl:
	bsr	t_ovfl
	bra	cu_wrexn
//
// The operand is below precision boundaries.  Use denorm to
// generate the correct value.
//
cu_nunfl:
	bclr	#sign_bit,a0@(local_ex)
	sne	a0@(local_sgn)
	bsr	denorm
	bfclr	a0@(local_sgn){#0:#8}	//change back to ieee ext format
	beq	cu_nucont
	bset	#sign_bit,a0@(local_ex)
cu_nucont:
	bfextu	a6@(fpcr_mode){#2:#2},d1
	btst	#2,a6@(cmdreg1b+1)	//check for rd
	bne	inst_d
	btst	#6,a6@(cmdreg1b+1)	//check for rs
	bne	inst_s
	swap	d1
	moveb	a6@(fpcr_mode),d1
	lsrb	#6,d1
	swap	d1
	bra	inst_sd
inst_d:
	orl	#0x00020000,d1
	bra	inst_sd
inst_s:
	orl	#0x00010000,d1
inst_sd:
	bclr	#sign_bit,a0@(local_ex)
	sne	a0@(local_sgn)
	bsr	round
	bfclr	a0@(local_sgn){#0:#8}
	beq	cu_nuflp
	bset	#sign_bit,a0@(local_ex)
cu_nuflp:
	btst	#inex2_bit,a6@(fpsr_except)
	beq	cu_nuninx
	orl	#aunfl_mask,a6@(user_fpsr) //if the round was inex, set aunfl
cu_nuninx:
	tstl	a0@(local_hi)		//test for zero
	bne	cu_nunzro
	tstl	a0@(local_lo)
	bne	cu_nunzro
//
// The mantissa is zero from the denorm loop.  Check sign and rmode
// to see if rounding should have occured which would leave the lsb.
//
	movel	a6@(user_fpcr),d0
	andil	#0x30,d0		//isolate rmode
	cmpil	#0x20,d0
	blt	cu_nzro
	bne	cu_nrp
cu_nrm:
	tstw	a0@(local_ex)	//if positive, set lsb
	bge	cu_nzro
	btst	#7,a6@(fpcr_mode) //check for double
	beq	cu_nincs
	bra	cu_nincd
cu_nrp:
	tstw	a0@(local_ex)	//if positive, set lsb
	blt	cu_nzro
	btst	#7,a6@(fpcr_mode) //check for double
	beq	cu_nincs
cu_nincd:
	orl	#0x800,a0@(local_lo) //inc for double
	bra	cu_nunzro
cu_nincs:
	orl	#0x100,a0@(local_hi) //inc for single
	bra	cu_nunzro
cu_nzro:
	orl	#z_mask,a6@(user_fpsr)
	moveb	a6@(stag),d0
	andib	#0xe0,d0
	cmpib	#0x40,d0		//check if input was tagged zero
	beq	cu_numv
cu_nunzro:
	orl	#unfl_mask,a6@(user_fpsr) //set unfl
cu_numv:
	movel	a0@,a6@(etemp)
	movel	a0@(4),a6@(etemp_hi)
	movel	a0@(8),a6@(etemp_lo)
//
// Write the result to memory, setting the fpsr cc bits.  NaN and Inf
// bypass cu_wrexn.
//
cu_wrexn:
	tstw	a0@(local_ex)		//test for zero
	beq	cu_wrzero
	cmpw	#0x8000,a0@(local_ex)	//test for zero
	bne	cu_wreon
cu_wrzero:
	orl	#z_mask,a6@(user_fpsr)	//set z bit
cu_wreon:
	tstw	a0@(local_ex)
	bpl	wr_etemp
	orl	#neg_mask,a6@(user_fpsr)
	bra	wr_etemp

//
// HANDLE SOURCE DENORM HERE
//
//				;clear denorm stag to norm
//				;write the new tag & ete15 to the fstack
mon_dnrm:
//
// At this point, check for the cases in which normalizing the 
// denorm produces incorrect results.
//
	tstb	a6@(dy_mo_flg)	//all cases of dyadic instructions would
	bne	nrm_src		//require normalization of denorm

// At this point:
//	monadic instructions:	fabs  = $18  fneg   = $1a  ftst   = $3a
//				fmove = $00  fsmove = $40  fdmove = $44
//				fsqrt = $05* fssqrt = $41  fdsqrt = $45
//				(*fsqrt reencoded to $05)
//
	movew	a6@(cmdreg1b),d0	//get command register
	andil	#0x7f,d0			//strip to only command word
//
// At this point, fabs, fneg, fsmove, fdmove, ftst, fsqrt, fssqrt, and 
// fdsqrt are possible.
// For cases fabs, fneg, fsmove, and fdmove goto spos (do not normalize)
// For cases fsqrt, fssqrt, and fdsqrt goto nrm_src (do normalize)
//
	btst	#0,d0
	bne	nrm_src		//weed out fsqrt instructions
	st	a6@(cu_only)	//set cu-only inst flag
	bra	cu_dnrm		//fmove, fabs, fneg, ftst 
//				;cases go to cu_dnrm
nrm_src:
	bclr	#sign_bit,a0@(local_ex)
	sne	a0@(local_sgn)
	bsr	nrm_set		//normalize number (exponent will go 
//				; negative)
	bclr	#sign_bit,a0@(local_ex) //get rid of false sign

	bfclr	a0@(local_sgn){#0:#8}	//change back to ieee ext format
	beq	spos
	bset	#sign_bit,a0@(local_ex)
spos:
	bfclr	a6@(stag){#0:#4}	//set tag to normalized, fpte15 = 0
	bset	#4,a6@(stag)	//set ete15
	orb	#0xf0,a6@(dnrm_flg)
normal:
	tstb	a6@(dnrm_flg)	//check if any of the ops were denorms
	bne	ck_wrap		//if so, check if it is a potential
//				;wrap-around case
fix_stk:
	moveb	#0xfe,a6@(cu_savepc)
	bclr	#e1,a6@(e_byte)

	clrw	a6@(nmnexc)

	st	a6@(res_flg)	//indicate that a restore is needed
	rts

//
// cu_dnrm handles all cu-only instructions (fmove, fabs, fneg, and
// ftst) completly in software without an frestore to the 040. 
//
cu_dnrm:
	st	a6@(cu_only)
	movew	a6@(cmdreg1b),d0
	andib	#0x3b,d0		//isolate bits to select inst
	tstb	d0
	beq	cu_dmove	//if zero, it is an fmove
	cmpib	#0x18,d0
	beq	cu_dabs		//if 0x18, it is fabs
	cmpib	#0x1a,d0
	beq	cu_dneg		//if 0x1a, it is fneg
//
// Inst is ftst.  Check the source operand and set the cc's accordingly.
// No write is done, so simply rts.
//
cu_dtst:
	movew	a0@(local_ex),d0
	bclr	#15,d0
	sne	a0@(local_sgn)
	beq	cu_dtpo
	orl	#neg_mask,a6@(user_fpsr) //set n
cu_dtpo:
	cmpiw	#0x7fff,d0	//test for inf/nan
	bne	cu_dtcz
	tstl	a0@(local_hi)
	bne	cu_dtn
	tstl	a0@(local_lo)
	bne	cu_dtn
	orl	#inf_mask,a6@(user_fpsr)
	rts
cu_dtn:
	orl	#nan_mask,a6@(user_fpsr)
	movel	a6@(etemp_ex),a6@(fptemp_ex)	//set up fptemp sign for 
//						;snan handler
	rts
cu_dtcz:
	tstl	a0@(local_hi)
	bne	cu_dtsx
	tstl	a0@(local_lo)
	bne	cu_dtsx
	orl	#z_mask,a6@(user_fpsr)
cu_dtsx:
	rts
//
// Inst is fabs.  Execute the absolute value function on the input.
// Branch to the fmove code.
//
cu_dabs:
	bclr	#7,a0@(local_ex)		//do abs
	bra	cu_dmove		//fmove code will finish
//
// Inst is fneg.  Execute the negate value function on the input.
// Fall though to the fmove code.
//
cu_dneg:
	bchg	#7,a0@(local_ex)		//do neg
//
// Inst is fmove.  This code also handles all result writes.
// If bit 2 is set, round is forced to double.  If it is clear,
// and bit 6 is set, round is forced to single.  If both are clear,
// the round precision is found in the fpcr.  If the rounding precision
// is double or single, the result is zero, and the mode is checked
// to determine if the lsb of the result should be set.
//
cu_dmove:
	btst	#2,a6@(cmdreg1b+1)	//check for rd
	bne	cu_dmrd
	btst	#6,a6@(cmdreg1b+1)	//check for rs
	bne	cu_dmrs
//
// The move or operation is not with forced precision.  Use the
// FPCR_MODE byte to get rounding.
//
cu_dmnr:
	bfextu	a6@(fpcr_mode){#0:#2},d0
	tstb	d0			//check for extended
	beq	cu_wrexd		//if so, just write result
	cmpib	#1,d0			//check for single
	beq	cu_dmrs			//fall through to double
//
// The move is fdmove or round precision is double.  Result is zero.
// Check rmode for rp or rm and set lsb accordingly.
//
cu_dmrd:
	bfextu	a6@(fpcr_mode){#2:#2},d1	//get rmode
	tstw	a0@(local_ex)		//check sign
	blt	cu_dmdn
	cmpib	#3,d1			//check for rp
	bne	cu_dpd			//load double pos zero
	bra	cu_dpdr			//load double pos zero w/lsb
cu_dmdn:
	cmpib	#2,d1			//check for rm
	bne	cu_dnd			//load double neg zero
	bra	cu_dndr			//load double neg zero w/lsb
//
// The move is fsmove or round precision is single.  Result is zero.
// Check for rp or rm and set lsb accordingly.
//
cu_dmrs:
	bfextu	a6@(fpcr_mode){#2:#2},d1	//get rmode
	tstw	a0@(local_ex)		//check sign
	blt	cu_dmsn
	cmpib	#3,d1			//check for rp
	bne	cu_spd			//load single pos zero
	bra	cu_spdr			//load single pos zero w/lsb
cu_dmsn:
	cmpib	#2,d1			//check for rm
	bne	cu_snd			//load single neg zero
	bra	cu_sndr			//load single neg zero w/lsb
//
// The precision is extended, so the result in etemp is correct.
// Simply set unfl (not inex2 or aunfl) and write the result to 
// the correct fp register.
cu_wrexd:
	orl	#unfl_mask,a6@(user_fpsr)
	tstw	a0@(local_ex)
	beq	wr_etemp
	orl	#neg_mask,a6@(user_fpsr)
	bra	wr_etemp
//
// These routines write +/- zero in double format.  The routines
// cu_dpdr and cu_dndr set the double lsb.
//
cu_dpd:
	movel	#0x3c010000,a0@(local_ex)	//force pos double zero
	clrl	a0@(local_hi)
	clrl	a0@(local_lo)
	orl	#z_mask,a6@(user_fpsr)
	orl	#unfinx_mask,a6@(user_fpsr)
	bra	wr_etemp
cu_dpdr:
	movel	#0x3c010000,a0@(local_ex)	//force pos double zero
	clrl	a0@(local_hi)
	movel	#0x800,a0@(local_lo)	//with lsb set
	orl	#unfinx_mask,a6@(user_fpsr)
	bra	wr_etemp
cu_dnd:
	movel	#0xbc010000,a0@(local_ex)	//force pos double zero
	clrl	a0@(local_hi)
	clrl	a0@(local_lo)
	orl	#z_mask,a6@(user_fpsr)
	orl	#neg_mask,a6@(user_fpsr)
	orl	#unfinx_mask,a6@(user_fpsr)
	bra	wr_etemp
cu_dndr:
	movel	#0xbc010000,a0@(local_ex)	//force pos double zero
	clrl	a0@(local_hi)
	movel	#0x800,a0@(local_lo)	//with lsb set
	orl	#neg_mask,a6@(user_fpsr)
	orl	#unfinx_mask,a6@(user_fpsr)
	bra	wr_etemp
//
// These routines write +/- zero in single format.  The routines
// cu_dpdr and cu_dndr set the single lsb.
//
cu_spd:
	movel	#0x3f810000,a0@(local_ex)	//force pos single zero
	clrl	a0@(local_hi)
	clrl	a0@(local_lo)
	orl	#z_mask,a6@(user_fpsr)
	orl	#unfinx_mask,a6@(user_fpsr)
	bra	wr_etemp
cu_spdr:
	movel	#0x3f810000,a0@(local_ex)	//force pos single zero
	movel	#0x100,a0@(local_hi)	//with lsb set
	clrl	a0@(local_lo)
	orl	#unfinx_mask,a6@(user_fpsr)
	bra	wr_etemp
cu_snd:
	movel	#0xbf810000,a0@(local_ex)	//force pos single zero
	clrl	a0@(local_hi)
	clrl	a0@(local_lo)
	orl	#z_mask,a6@(user_fpsr)
	orl	#neg_mask,a6@(user_fpsr)
	orl	#unfinx_mask,a6@(user_fpsr)
	bra	wr_etemp
cu_sndr:
	movel	#0xbf810000,a0@(local_ex)	//force pos single zero
	movel	#0x100,a0@(local_hi)	//with lsb set
	clrl	a0@(local_lo)
	orl	#neg_mask,a6@(user_fpsr)
	orl	#unfinx_mask,a6@(user_fpsr)
	bra	wr_etemp
	
//
// This code checks for 16-bit overflow conditions on dyadic
// operations which are not restorable into the floating-point
// unit and must be completed in software.  Basically, this
// condition exists with a very large norm and a denorm.  One
// of the operands must be denormalized to enter this code.
//
// Flags used:
//	DY_MO_FLG contains 0 for monadic op, $ff for dyadic
//	DNRM_FLG contains $00 for neither op denormalized
//	                  $0f for the destination op denormalized
//	                  $f0 for the source op denormalized
//	                  $ff for both ops denormalzed
//
// The wrap-around condition occurs for add, sub, div, and cmp
// when 
//
//	abs(dest_exp - src_exp) >= $8000
//
// and for mul when
//
//	(dest_exp + src_exp) < $0
//
// we must process the operation here if this case is true.
//
// The rts following the frcfpn routine is the exit from res_func
// for this condition.  The restore flag (RES_FLG) is left clear.
// No frestore is done unless an exception is to be reported.
//
// For fadd: 
//	if(sign_of(dest) != sign_of(src))
//		replace exponent of src with $3fff (keep sign)
//		use fpu to perform dest+new_src (user's rmode and X)
//		clr sticky
//	else
//		set sticky
//	call round with user's precision and mode
//	move result to fpn and wbtemp
//
// For fsub:
//	if(sign_of(dest) == sign_of(src))
//		replace exponent of src with $3fff (keep sign)
//		use fpu to perform dest+new_src (user's rmode and X)
//		clr sticky
//	else
//		set sticky
//	call round with user's precision and mode
//	move result to fpn and wbtemp
//
// For fdiv/fsgldiv:
//	if(both operands are denorm)
//		restore_to_fpu;
//	if(dest is norm)
//		force_ovf;
//	else(dest is denorm)
//		force_unf:
//
// For fcmp:
//	if(dest is norm)
//		N = sign_of(dest);
//	else(dest is denorm)
//		N = sign_of(src);
//
// For fmul:
//	if(both operands are denorm)
//		force_unf;
//	if((dest_exp + src_exp) < 0)
//		force_unf:
//	else
//		restore_to_fpu;
//
// local equates:
#define addcode 0x22
#define subcode 0x28
#define mulcode 0x23
#define divcode 0x20
#define cmpcode 0x38
ck_wrap:
	tstb	a6@(dy_mo_flg)	//check for fsqrt
	beq	fix_stk		//if zero, it is fsqrt
	movew	a6@(cmdreg1b),d0
	andiw	#0x3b,d0		//strip to command bits
	cmpiw	#addcode,d0
	beq	wrap_add
	cmpiw	#subcode,d0
	beq	wrap_sub
	cmpiw	#mulcode,d0
	beq	wrap_mul
	cmpiw	#cmpcode,d0
	beq	wrap_cmp
//
// Inst is fdiv.  
//
wrap_div:
	cmpb	#0xff,a6@(dnrm_flg) //if both ops denorm, 
	beq	fix_stk		 //restore to fpu
//
// One of the ops is denormalized.  Test for wrap condition
// and force the result.
//
	cmpb	#0x0f,a6@(dnrm_flg) //check for dest denorm
	bne	div_srcd
div_destd:
	bsr	ckinf_ns
	bne	fix_stk
	bfextu	a6@(etemp_ex){#1:#15},d0	//get src exp (always pos)
	bfexts	a6@(fptemp_ex){#1:#15},d1	//get dest exp (always neg)
	subl	d1,d0			//subtract dest from src
	cmpl	#0x7fff,d0
	blt	fix_stk			//if less, not wrap case
	clrb	a6@(wbtemp_sgn)
	movew	a6@(etemp_ex),d0		//find the sign of the result
	movew	a6@(fptemp_ex),d1
	eorw	d1,d0
	andiw	#0x8000,d0
	beq	force_unf
	st	a6@(wbtemp_sgn)
	bra	force_unf

ckinf_ns:
	moveb	a6@(stag),d0		//check source tag for inf or nan
	bra	ck_in_com
ckinf_nd:
	moveb	a6@(dtag),d0		//check destination tag for inf or nan
ck_in_com:	
	andib	#0x60,d0			//isolate tag bits
	cmpb	#0x40,d0			//is it inf?
	beq	nan_or_inf		//not wrap case
	cmpb	#0x60,d0			//is it nan?
	beq	nan_or_inf		//yes, not wrap case?
	cmpb	#0x20,d0			//is it a zero?
	beq	nan_or_inf		//yes
	clrl	d0
	rts				//then //it is either a zero of norm,
//					;check wrap case
nan_or_inf:
	moveql	#-1,d0
	rts



div_srcd:
	bsr	ckinf_nd
	bne	fix_stk
	bfextu	a6@(fptemp_ex){#1:#15},d0	//get dest exp (always pos)
	bfexts	a6@(etemp_ex){#1:#15},d1	//get src exp (always neg)
	subl	d1,d0			//subtract src from dest
	cmpl	#0x8000,d0
	blt	fix_stk			//if less, not wrap case
	clrb	a6@(wbtemp_sgn)
	movew	a6@(etemp_ex),d0		//find the sign of the result
	movew	a6@(fptemp_ex),d1
	eorw	d1,d0
	andiw	#0x8000,d0
	beq	force_ovf
	st	a6@(wbtemp_sgn)
//
// This code handles the case of the instruction resulting in 
// an overflow condition.
//
force_ovf:
	bclr	#e1,a6@(e_byte)
	orl	#ovfl_inx_mask,a6@(user_fpsr)
	clrw	a6@(nmnexc)
	lea	a6@(wbtemp),a0		//point a0 to memory location
	movew	a6@(cmdreg1b),d0
	btst	#6,d0			//test for forced precision
	beq	frcovf_fpcr
	btst	#2,d0			//check for double
	bne	frcovf_dbl
	movel	#0x1,d0			//inst is forced single
	bra	frcovf_rnd
frcovf_dbl:
	movel	#0x2,d0			//inst is forced double
	bra	frcovf_rnd
frcovf_fpcr:
	bfextu	a6@(fpcr_mode){#0:#2},d0	//inst not forced - use fpcr prec
frcovf_rnd:

// The 881/882 does not set inex2 for the following case, so the 
// line is commented out to be compatible with 881/882
//	tst.b	d0
//	beq.b	frcovf_x
//	or.l	#inex2_mask,USER_FPSR(a6) ;if prec is s or d, set inex2

//frcovf_x:
	bsr	ovf_res			//get correct result based on
//					;round precision/mode.  This 
//					;sets FPSR_CC correctly
//					;returns in external format
	bfclr	a6@(wbtemp_sgn){#0:#8}
	beq	frcfpn
	bset	#sign_bit,a6@(wbtemp_ex)
	bra	frcfpn
//
// Inst is fadd.
//
wrap_add:
	cmpb	#0xff,a6@(dnrm_flg) //if both ops denorm, 
	beq	fix_stk		 //restore to fpu
//
// One of the ops is denormalized.  Test for wrap condition
// and complete the instruction.
//
	cmpb	#0x0f,a6@(dnrm_flg) //check for dest denorm
	bne	add_srcd
add_destd:
	bsr	ckinf_ns
	bne	fix_stk
	bfextu	a6@(etemp_ex){#1:#15},d0	//get src exp (always pos)
	bfexts	a6@(fptemp_ex){#1:#15},d1	//get dest exp (always neg)
	subl	d1,d0			//subtract dest from src
	cmpl	#0x8000,d0
	blt	fix_stk			//if less, not wrap case
	bra	add_wrap
add_srcd:
	bsr	ckinf_nd
	bne	fix_stk
	bfextu	a6@(fptemp_ex){#1:#15},d0	//get dest exp (always pos)
	bfexts	a6@(etemp_ex){#1:#15},d1	//get src exp (always neg)
	subl	d1,d0			//subtract src from dest
	cmpl	#0x8000,d0
	blt	fix_stk			//if less, not wrap case
//
// Check the signs of the operands.  If they are unlike, the fpu
// can be used to add the norm and 1.0 with the sign of the
// denorm and it will correctly generate the result in extended
// precision.  We can then call round with no sticky and the result
// will be correct for the user's rounding mode and precision.  If
// the signs are the same, we call round with the sticky bit set
// and the result will be correctfor the user's rounding mode and
// precision.
//
add_wrap:
	movew	a6@(etemp_ex),d0
	movew	a6@(fptemp_ex),d1
	eorw	d1,d0
	andiw	#0x8000,d0
	beq	add_same
//
// The signs are unlike.
//
	cmpb	#0x0f,a6@(dnrm_flg) //is dest the denorm?
	bne	add_u_srcd
	movew	a6@(fptemp_ex),d0
	andiw	#0x8000,d0
	orw	#0x3fff,d0	//force the exponent to +/- 1
	movew	d0,a6@(fptemp_ex) //in the denorm
	movel	a6@(user_fpcr),d0
	andil	#0x30,d0
	fmovel	d0,fpcr		//set up users rmode and x
	fmovex	a6@(etemp),fp0
	faddx	a6@(fptemp),fp0
	lea	a6@(wbtemp),a0	//point a0 to wbtemp in frame
	fmovel	fpsr,d1
	orl	d1,a6@(user_fpsr) //capture cc's and inex from fadd
	fmovex	fp0,a6@(wbtemp)	//write result to memory
	lsrl	#4,d0		//put rmode in lower 2 bits
	movel	a6@(user_fpcr),d1
	andil	#0xc0,d1
	lsrl	#6,d1		//put precision in upper word
	swap	d1
	orl	d0,d1		//set up for round call
	clrl	d0		//force sticky to zero
	bclr	#sign_bit,a6@(wbtemp_ex)
	sne	a6@(wbtemp_sgn)
	bsr	round		//round result to users rmode & prec
	bfclr	a6@(wbtemp_sgn){#0:#8}	//convert back to ieee ext format
	beq	frcfpnr
	bset	#sign_bit,a6@(wbtemp_ex)
	bra	frcfpnr
add_u_srcd:
	movew	a6@(etemp_ex),d0
	andiw	#0x8000,d0
	orw	#0x3fff,d0	//force the exponent to +/- 1
	movew	d0,a6@(etemp_ex) //in the denorm
	movel	a6@(user_fpcr),d0
	andil	#0x30,d0
	fmovel	d0,fpcr		//set up users rmode and x
	fmovex	a6@(etemp),fp0
	faddx	a6@(fptemp),fp0
	fmovel	fpsr,d1
	orl	d1,a6@(user_fpsr) //capture cc's and inex from fadd
	lea	a6@(wbtemp),a0	//point a0 to wbtemp in frame
	fmovex	fp0,a6@(wbtemp)	//write result to memory
	lsrl	#4,d0		//put rmode in lower 2 bits
	movel	a6@(user_fpcr),d1
	andil	#0xc0,d1
	lsrl	#6,d1		//put precision in upper word
	swap	d1
	orl	d0,d1		//set up for round call
	clrl	d0		//force sticky to zero
	bclr	#sign_bit,a6@(wbtemp_ex)
	sne	a6@(wbtemp_sgn)	//use internal format for round
	bsr	round		//round result to users rmode & prec
	bfclr	a6@(wbtemp_sgn){#0:#8}	//convert back to ieee ext format
	beq	frcfpnr
	bset	#sign_bit,a6@(wbtemp_ex)
	bra	frcfpnr
//
// Signs are alike:
//
add_same:
	cmpb	#0x0f,a6@(dnrm_flg) //is dest the denorm?
	bne	add_s_srcd
add_s_destd:
	lea	a6@(etemp),a0
	movel	a6@(user_fpcr),d0
	andil	#0x30,d0
	lsrl	#4,d0		//put rmode in lower 2 bits
	movel	a6@(user_fpcr),d1
	andil	#0xc0,d1
	lsrl	#6,d1		//put precision in upper word
	swap	d1
	orl	d0,d1		//set up for round call
	movel	#0x20000000,d0	//set sticky for round
	bclr	#sign_bit,a6@(etemp_ex)
	sne	a6@(etemp_sgn)
	bsr	round		//round result to users rmode & prec
	bfclr	a6@(etemp_sgn){#0:#8}	//convert back to ieee ext format
	beq	add_s_dclr
	bset	#sign_bit,a6@(etemp_ex)
add_s_dclr:
	lea	a6@(wbtemp),a0
	movel	a6@(etemp),a0@	//write result to wbtemp
	movel	a6@(etemp_hi),a0@(4)
	movel	a6@(etemp_lo),a0@(8)
	tstw	a6@(etemp_ex)
	bgt	add_ckovf
	orl	#neg_mask,a6@(user_fpsr)
	bra	add_ckovf
add_s_srcd:
	lea	a6@(fptemp),a0
	movel	a6@(user_fpcr),d0
	andil	#0x30,d0
	lsrl	#4,d0		//put rmode in lower 2 bits
	movel	a6@(user_fpcr),d1
	andil	#0xc0,d1
	lsrl	#6,d1		//put precision in upper word
	swap	d1
	orl	d0,d1		//set up for round call
	movel	#0x20000000,d0	//set sticky for round
	bclr	#sign_bit,a6@(fptemp_ex)
	sne	a6@(fptemp_sgn)
	bsr	round		//round result to users rmode & prec
	bfclr	a6@(fptemp_sgn){#0:#8}	//convert back to ieee ext format
	beq	add_s_sclr
	bset	#sign_bit,a6@(fptemp_ex)
add_s_sclr:
	lea	a6@(wbtemp),a0
	movel	a6@(fptemp),a0@	//write result to wbtemp
	movel	a6@(fptemp_hi),a0@(4)
	movel	a6@(fptemp_lo),a0@(8)
	tstw	a6@(fptemp_ex)
	bgt	add_ckovf
	orl	#neg_mask,a6@(user_fpsr)
add_ckovf:
	movew	a6@(wbtemp_ex),d0
	andiw	#0x7fff,d0
	cmpiw	#0x7fff,d0
	bne	frcfpnr
//
// The result has overflowed to $7fff exponent.  Set I, ovfl,
// and aovfl, and clr the mantissa (incorrectly set by the
// round routine.)
//
	orl	#inf_mask+ovfl_inx_mask,a6@(user_fpsr)	
	clrl	a0@(4)
	bra	frcfpnr
//
// Inst is fsub.
//
wrap_sub:
	cmpb	#0xff,a6@(dnrm_flg) //if both ops denorm, 
	beq	fix_stk		 //restore to fpu
//
// One of the ops is denormalized.  Test for wrap condition
// and complete the instruction.
//
	cmpb	#0x0f,a6@(dnrm_flg) //check for dest denorm
	bne	sub_srcd
sub_destd:
	bsr	ckinf_ns
	bne	fix_stk
	bfextu	a6@(etemp_ex){#1:#15},d0	//get src exp (always pos)
	bfexts	a6@(fptemp_ex){#1:#15},d1	//get dest exp (always neg)
	subl	d1,d0			//subtract src from dest
	cmpl	#0x8000,d0
	blt	fix_stk			//if less, not wrap case
	bra	sub_wrap
sub_srcd:
	bsr	ckinf_nd
	bne	fix_stk
	bfextu	a6@(fptemp_ex){#1:#15},d0	//get dest exp (always pos)
	bfexts	a6@(etemp_ex){#1:#15},d1	//get src exp (always neg)
	subl	d1,d0			//subtract dest from src
	cmpl	#0x8000,d0
	blt	fix_stk			//if less, not wrap case
//
// Check the signs of the operands.  If they are alike, the fpu
// can be used to subtract from the norm 1.0 with the sign of the
// denorm and it will correctly generate the result in extended
// precision.  We can then call round with no sticky and the result
// will be correct for the user's rounding mode and precision.  If
// the signs are unlike, we call round with the sticky bit set
// and the result will be correctfor the user's rounding mode and
// precision.
//
sub_wrap:
	movew	a6@(etemp_ex),d0
	movew	a6@(fptemp_ex),d1
	eorw	d1,d0
	andiw	#0x8000,d0
	bne	sub_diff
//
// The signs are alike.
//
	cmpb	#0x0f,a6@(dnrm_flg) //is dest the denorm?
	bne	sub_u_srcd
	movew	a6@(fptemp_ex),d0
	andiw	#0x8000,d0
	orw	#0x3fff,d0	//force the exponent to +/- 1
	movew	d0,a6@(fptemp_ex) //in the denorm
	movel	a6@(user_fpcr),d0
	andil	#0x30,d0
	fmovel	d0,fpcr		//set up users rmode and x
	fmovex	a6@(fptemp),fp0
	fsubx	a6@(etemp),fp0
	fmovel	fpsr,d1
	orl	d1,a6@(user_fpsr) //capture cc's and inex from fadd
	lea	a6@(wbtemp),a0	//point a0 to wbtemp in frame
	fmovex	fp0,a6@(wbtemp)	//write result to memory
	lsrl	#4,d0		//put rmode in lower 2 bits
	movel	a6@(user_fpcr),d1
	andil	#0xc0,d1
	lsrl	#6,d1		//put precision in upper word
	swap	d1
	orl	d0,d1		//set up for round call
	clrl	d0		//force sticky to zero
	bclr	#sign_bit,a6@(wbtemp_ex)
	sne	a6@(wbtemp_sgn)
	bsr	round		//round result to users rmode & prec
	bfclr	a6@(wbtemp_sgn){#0:#8}	//convert back to ieee ext format
	beq	frcfpnr
	bset	#sign_bit,a6@(wbtemp_ex)
	bra	frcfpnr
sub_u_srcd:
	movew	a6@(etemp_ex),d0
	andiw	#0x8000,d0
	orw	#0x3fff,d0	//force the exponent to +/- 1
	movew	d0,a6@(etemp_ex) //in the denorm
	movel	a6@(user_fpcr),d0
	andil	#0x30,d0
	fmovel	d0,fpcr		//set up users rmode and x
	fmovex	a6@(fptemp),fp0
	fsubx	a6@(etemp),fp0
	fmovel	fpsr,d1
	orl	d1,a6@(user_fpsr) //capture cc's and inex from fadd
	lea	a6@(wbtemp),a0	//point a0 to wbtemp in frame
	fmovex	fp0,a6@(wbtemp)	//write result to memory
	lsrl	#4,d0		//put rmode in lower 2 bits
	movel	a6@(user_fpcr),d1
	andil	#0xc0,d1
	lsrl	#6,d1		//put precision in upper word
	swap	d1
	orl	d0,d1		//set up for round call
	clrl	d0		//force sticky to zero
	bclr	#sign_bit,a6@(wbtemp_ex)
	sne	a6@(wbtemp_sgn)
	bsr	round		//round result to users rmode & prec
	bfclr	a6@(wbtemp_sgn){#0:#8}	//convert back to ieee ext format
	beq	frcfpnr
	bset	#sign_bit,a6@(wbtemp_ex)
	bra	frcfpnr
//
// Signs are unlike:
//
sub_diff:
	cmpb	#0x0f,a6@(dnrm_flg) //is dest the denorm?
	bne	sub_s_srcd
sub_s_destd:
	lea	a6@(etemp),a0
	movel	a6@(user_fpcr),d0
	andil	#0x30,d0
	lsrl	#4,d0		//put rmode in lower 2 bits
	movel	a6@(user_fpcr),d1
	andil	#0xc0,d1
	lsrl	#6,d1		//put precision in upper word
	swap	d1
	orl	d0,d1		//set up for round call
	movel	#0x20000000,d0	//set sticky for round
//
// Since the dest is the denorm, the sign is the opposite of the
// norm sign.
//
	eoriw	#0x8000,a6@(etemp_ex)	//flip sign on result
	tstw	a6@(etemp_ex)
	bgt	sub_s_dwr
	orl	#neg_mask,a6@(user_fpsr)
sub_s_dwr:
	bclr	#sign_bit,a6@(etemp_ex)
	sne	a6@(etemp_sgn)
	bsr	round		//round result to users rmode & prec
	bfclr	a6@(etemp_sgn){#0:#8}	//convert back to ieee ext format
	beq	sub_s_dclr
	bset	#sign_bit,a6@(etemp_ex)
sub_s_dclr:
	lea	a6@(wbtemp),a0
	movel	a6@(etemp),a0@	//write result to wbtemp
	movel	a6@(etemp_hi),a0@(4)
	movel	a6@(etemp_lo),a0@(8)
	bra	sub_ckovf
sub_s_srcd:
	lea	a6@(fptemp),a0
	movel	a6@(user_fpcr),d0
	andil	#0x30,d0
	lsrl	#4,d0		//put rmode in lower 2 bits
	movel	a6@(user_fpcr),d1
	andil	#0xc0,d1
	lsrl	#6,d1		//put precision in upper word
	swap	d1
	orl	d0,d1		//set up for round call
	movel	#0x20000000,d0	//set sticky for round
	bclr	#sign_bit,a6@(fptemp_ex)
	sne	a6@(fptemp_sgn)
	bsr	round		//round result to users rmode & prec
	bfclr	a6@(fptemp_sgn){#0:#8}	//convert back to ieee ext format
	beq	sub_s_sclr
	bset	#sign_bit,a6@(fptemp_ex)
sub_s_sclr:
	lea	a6@(wbtemp),a0
	movel	a6@(fptemp),a0@	//write result to wbtemp
	movel	a6@(fptemp_hi),a0@(4)
	movel	a6@(fptemp_lo),a0@(8)
	tstw	a6@(fptemp_ex)
	bgt	sub_ckovf
	orl	#neg_mask,a6@(user_fpsr)
sub_ckovf:
	movew	a6@(wbtemp_ex),d0
	andiw	#0x7fff,d0
	cmpiw	#0x7fff,d0
	bne	frcfpnr
//
// The result has overflowed to $7fff exponent.  Set I, ovfl,
// and aovfl, and clr the mantissa (incorrectly set by the
// round routine.)
//
	orl	#inf_mask+ovfl_inx_mask,a6@(user_fpsr)	
	clrl	a0@(4)
	bra	frcfpnr
//
// Inst is fcmp.
//
wrap_cmp:
	cmpb	#0xff,a6@(dnrm_flg) //if both ops denorm, 
	beq	fix_stk		 //restore to fpu
//
// One of the ops is denormalized.  Test for wrap condition
// and complete the instruction.
//
	cmpb	#0x0f,a6@(dnrm_flg) //check for dest denorm
	bne	cmp_srcd
cmp_destd:
	bsr	ckinf_ns
	bne	fix_stk
	bfextu	a6@(etemp_ex){#1:#15},d0	//get src exp (always pos)
	bfexts	a6@(fptemp_ex){#1:#15},d1	//get dest exp (always neg)
	subl	d1,d0			//subtract dest from src
	cmpl	#0x8000,d0
	blt	fix_stk			//if less, not wrap case
	tstw	a6@(etemp_ex)		//set n to ~sign_of(src)
	bge	cmp_setn
	rts
cmp_srcd:
	bsr	ckinf_nd
	bne	fix_stk
	bfextu	a6@(fptemp_ex){#1:#15},d0	//get dest exp (always pos)
	bfexts	a6@(etemp_ex){#1:#15},d1	//get src exp (always neg)
	subl	d1,d0			//subtract src from dest
	cmpl	#0x8000,d0
	blt	fix_stk			//if less, not wrap case
	tstw	a6@(fptemp_ex)		//set n to sign_of(dest)
	blt	cmp_setn
	rts
cmp_setn:
	orl	#neg_mask,a6@(user_fpsr)
	rts

//
// Inst is fmul.
//
wrap_mul:
	cmpb	#0xff,a6@(dnrm_flg) //if both ops denorm, 
	beq	force_unf	//force an underflow (really!)
//
// One of the ops is denormalized.  Test for wrap condition
// and complete the instruction.
//
	cmpb	#0x0f,a6@(dnrm_flg) //check for dest denorm
	bne	mul_srcd
mul_destd:
	bsr	ckinf_ns
	bne	fix_stk
	bfextu	a6@(etemp_ex){#1:#15},d0	//get src exp (always pos)
	bfexts	a6@(fptemp_ex){#1:#15},d1	//get dest exp (always neg)
	addl	d1,d0			//subtract dest from src
	bgt	fix_stk
	bra	force_unf
mul_srcd:
	bsr	ckinf_nd
	bne	fix_stk
	bfextu	a6@(fptemp_ex){#1:#15},d0	//get dest exp (always pos)
	bfexts	a6@(etemp_ex){#1:#15},d1	//get src exp (always neg)
	addl	d1,d0			//subtract src from dest
	bgt	fix_stk
	
//
// This code handles the case of the instruction resulting in 
// an underflow condition.
//
force_unf:
	bclr	#e1,a6@(e_byte)
	orl	#unfinx_mask,a6@(user_fpsr)
	clrw	a6@(nmnexc)
	clrb	a6@(wbtemp_sgn)
	movew	a6@(etemp_ex),d0		//find the sign of the result
	movew	a6@(fptemp_ex),d1
	eorw	d1,d0
	andiw	#0x8000,d0
	beq	frcunfcont
	st	a6@(wbtemp_sgn)
frcunfcont:
	lea	a6@(wbtemp),a0		//point a0 to memory location
	movew	a6@(cmdreg1b),d0
	btst	#6,d0			//test for forced precision
	beq	frcunf_fpcr
	btst	#2,d0			//check for double
	bne	frcunf_dbl
	movel	#0x1,d0			//inst is forced single
	bra	frcunf_rnd
frcunf_dbl:
	movel	#0x2,d0			//inst is forced double
	bra	frcunf_rnd
frcunf_fpcr:
	bfextu	a6@(fpcr_mode){#0:#2},d0	//inst not forced - use fpcr prec
frcunf_rnd:
	bsr	unf_sub			//get correct result based on
//					;round precision/mode.  This 
//					;sets FPSR_CC correctly
	bfclr	a6@(wbtemp_sgn){#0:#8}	//convert back to ieee ext format
	beq	frcfpn
	bset	#sign_bit,a6@(wbtemp_ex)
	bra	frcfpn

//
// Write the result to the user's fpn.  All results must be HUGE to be
// written; otherwise the results would have overflowed or underflowed.
// If the rounding precision is single or double, the ovf_res routine
// is needed to correctly supply the max value.
//
frcfpnr:
	movew	a6@(cmdreg1b),d0
	btst	#6,d0			//test for forced precision
	beq	frcfpn_fpcr
	btst	#2,d0			//check for double
	bne	frcfpn_dbl
	movel	#0x1,d0			//inst is forced single
	bra	frcfpn_rnd
frcfpn_dbl:
	movel	#0x2,d0			//inst is forced double
	bra	frcfpn_rnd
frcfpn_fpcr:
	bfextu	a6@(fpcr_mode){#0:#2},d0	//inst not forced - use fpcr prec
	tstb	d0
	beq	frcfpn			//if extended, write what you got
frcfpn_rnd:
	bclr	#sign_bit,a6@(wbtemp_ex)
	sne	a6@(wbtemp_sgn)
	bsr	ovf_res			//get correct result based on
//					;round precision/mode.  This 
//					;sets FPSR_CC correctly
	bfclr	a6@(wbtemp_sgn){#0:#8}	//convert back to ieee ext format
	beq	frcfpn_clr
	bset	#sign_bit,a6@(wbtemp_ex)
frcfpn_clr:
	orl	#ovfinx_mask,a6@(user_fpsr)
// 
// Perform the write.
//
frcfpn:
	bfextu	a6@(cmdreg1b){#6:#3},d0	//extract fp destination register
	cmpib	#3,d0
	ble	frc0123			//check if dest is fp0-fp3
	movel	#7,d1
	subl	d0,d1
	clrl	d0
	bset	d1,d0
	fmovemx a6@(wbtemp),d0
	rts
frc0123:
	cmpib	#0,d0
	beq	frc0_dst
	cmpib	#1,d0
	beq	frc1_dst 
	cmpib	#2,d0
	beq	frc2_dst 
frc3_dst:
	movel	a6@(wbtemp_ex),a6@(user_fp3)
	movel	a6@(wbtemp_hi),a6@(user_fp3+4)
	movel	a6@(wbtemp_lo),a6@(user_fp3+8)
	rts
frc2_dst:
	movel	a6@(wbtemp_ex),a6@(user_fp2)
	movel	a6@(wbtemp_hi),a6@(user_fp2+4)
	movel	a6@(wbtemp_lo),a6@(user_fp2+8)
	rts
frc1_dst:
	movel	a6@(wbtemp_ex),a6@(user_fp1)
	movel	a6@(wbtemp_hi),a6@(user_fp1+4)
	movel	a6@(wbtemp_lo),a6@(user_fp1+8)
	rts
frc0_dst:
	movel	a6@(wbtemp_ex),a6@(user_fp0)
	movel	a6@(wbtemp_hi),a6@(user_fp0+4)
	movel	a6@(wbtemp_lo),a6@(user_fp0+8)
	rts

//
// Write etemp to fpn.
// A check is made on enabled and signalled snan exceptions,
// and the destination is not overwritten if this condition exists.
// This code is designed to make fmoveins of unsupported data types
// faster.
//
wr_etemp:
	btst	#snan_bit,a6@(fpsr_except)	//if snan is set, and
	beq	fmoveinc		//enabled, force restore
	btst	#snan_bit,a6@(fpcr_enable) //and don't overwrite
	beq	fmoveinc		//the dest
	movel	a6@(etemp_ex),a6@(fptemp_ex)	//set up fptemp sign for 
//						;snan handler
	tstb	a6@(etemp)		//check for negative
	blt	snan_neg
	rts
snan_neg:
	orl	#neg_bit,a6@(user_fpsr)	//snan is negative// set n
	rts
fmoveinc:
	clrw	a6@(nmnexc)
	bclr	#e1,a6@(e_byte)
	moveb	a6@(stag),d0		//check if stag is inf
	andib	#0xe0,d0
	cmpib	#0x40,d0
	bne	fminc_cnan
	orl	#inf_mask,a6@(user_fpsr) //if inf, nothing yet has set i
	tstw	a0@(local_ex)		//check sign
	bge	fminc_con
	orl	#neg_mask,a6@(user_fpsr)
	bra	fminc_con
fminc_cnan:
	cmpib	#0x60,d0			//check if stag is nan
	bne	fminc_czero
	orl	#nan_mask,a6@(user_fpsr) //if nan, nothing yet has set nan
	movel	a6@(etemp_ex),a6@(fptemp_ex)	//set up fptemp sign for 
//						;snan handler
	tstw	a0@(local_ex)		//check sign
	bge	fminc_con
	orl	#neg_mask,a6@(user_fpsr)
	bra	fminc_con
fminc_czero:
	cmpib	#0x20,d0			//check if zero
	bne	fminc_con
	orl	#z_mask,a6@(user_fpsr)	//if zero, set z
	tstw	a0@(local_ex)		//check sign
	bge	fminc_con
	orl	#neg_mask,a6@(user_fpsr)
fminc_con:
	bfextu	a6@(cmdreg1b){#6:#3},d0	//extract fp destination register
	cmpib	#3,d0
	ble	fp0123			//check if dest is fp0-fp3
	movel	#7,d1
	subl	d0,d1
	clrl	d0
	bset	d1,d0
	fmovemx a6@(etemp),d0
	rts

fp0123:
	cmpib	#0,d0
	beq	fp0_dst
	cmpib	#1,d0
	beq	fp1_dst 
	cmpib	#2,d0
	beq	fp2_dst 
fp3_dst:
	movel	a6@(etemp_ex),a6@(user_fp3)
	movel	a6@(etemp_hi),a6@(user_fp3+4)
	movel	a6@(etemp_lo),a6@(user_fp3+8)
	rts
fp2_dst:
	movel	a6@(etemp_ex),a6@(user_fp2)
	movel	a6@(etemp_hi),a6@(user_fp2+4)
	movel	a6@(etemp_lo),a6@(user_fp2+8)
	rts
fp1_dst:
	movel	a6@(etemp_ex),a6@(user_fp1)
	movel	a6@(etemp_hi),a6@(user_fp1+4)
	movel	a6@(etemp_lo),a6@(user_fp1+8)
	rts
fp0_dst:
	movel	a6@(etemp_ex),a6@(user_fp0)
	movel	a6@(etemp_hi),a6@(user_fp0+4)
	movel	a6@(etemp_lo),a6@(user_fp0+8)
	rts

opclass3:
	st	a6@(cu_only)
	movew	a6@(cmdreg1b),d0	//check if packed moveout
	andiw	#0x0c00,d0	//isolate last 2 bits of size field
	cmpiw	#0x0c00,d0	//if size is 011 or 111, it is packed
	beq	pack_out	//else it is norm or denorm
	bra	mv_out

	
//
//	MOVE OUT
//

mv_tbl:
	.int	li
	.int 	sgp
	.int 	xp
	.int 	mvout_end	//should never be taken
	.int 	wi
	.int 	dp
	.int 	bi
	.int 	mvout_end	//should never be taken
mv_out:
	bfextu	a6@(cmdreg1b){#3:#3},d1	//put source specifier in d1
	lea	mv_tbl,a0
	movel	a0@(d1:l:4),a0
	jmp	a0@

//
// This exit is for move-out to memory.  The aunfl bit is 
// set if the result is inex and unfl is signalled.
//
mvout_end:
	btst	#inex2_bit,a6@(fpsr_except)
	beq	no_aufl
	btst	#unfl_bit,a6@(fpsr_except)
	beq	no_aufl
	bset	#aunfl_bit,a6@(fpsr_aexcept)
no_aufl:
	clrw	a6@(nmnexc)
	bclr	#e1,a6@(e_byte)
	fmovel	#0,fpsr			//clear any cc bits from res_func
//
// Return ETEMP to extended format from internal extended format so
// that gen_except will have a correctly signed value for ovfl/unfl
// handlers.
//
	bfclr	a6@(etemp_sgn){#0:#8}
	beq	mvout_con
	bset	#sign_bit,a6@(etemp_ex)
mvout_con:
	rts
//
// This exit is for move-out to int register.  The aunfl bit is 
// not set in any case for this move.
//
mvouti_end:
	clrw	a6@(nmnexc)
	bclr	#e1,a6@(e_byte)
	fmovel	#0,fpsr			//clear any cc bits from res_func
//
// Return ETEMP to extended format from internal extended format so
// that gen_except will have a correctly signed value for ovfl/unfl
// handlers.
//
	bfclr	a6@(etemp_sgn){#0:#8}
	beq	mvouti_con
	bset	#sign_bit,a6@(etemp_ex)
mvouti_con:
	rts
//
// li is used to handle a long integer source specifier
//

li:
	moveql	#4,d0		//set byte count

	btst	#7,a6@(stag)	//check for extended denorm
	bne	int_dnrm	//if so, branch

	fmovemx a6@(etemp),fp0-fp0
#if	NeXT
	fcmpd	nx_c1,fp0
#else	NeXT
	fcmpd	#0b41dfffffffc00000,fp0
// 41dfffffffc00000 in dbl prec = 401d0000fffffffe00000000 in ext prec
#endif	NeXT
	fbge	lo_plrg	
#if	NeXT
	fcmpd	nx_c2,fp0
#else	NeXT
	fcmpd	#0bc1e0000000000000,fp0
// c1e0000000000000 in dbl prec = c01e00008000000000000000 in ext prec
#endif	NeXT
	fble	lo_nlrg
//
// at this point, the answer is between the largest pos and neg values
//
	movel	a6@(user_fpcr),d1	//use user's rounding mode
	andil	#0x30,d1
	fmovel	d1,fpcr
	fmovel	fp0,a6@(l_scr1)	//let the 040 perform conversion
	fmovel fpsr,d1
	orl	d1,a6@(user_fpsr)	//capture inex2/ainex if set
	bra	int_wrt


lo_plrg:
	movel	#0x7fffffff,a6@(l_scr1)	//answer is largest positive int
	fbeq	int_wrt			//exact answer
#if	NeXT
	fcmpd	nx_c3,fp0
#else	NeXT
	fcmpd	#0b41dfffffffe00000,fp0
// 41dfffffffe00000 in dbl prec = 401d0000ffffffff00000000 in ext prec
#endif	NeXT
	fbge	int_operr		//set operr
	bra	int_inx			//set inexact

lo_nlrg:
	movel	#0x80000000,a6@(l_scr1)
	fbeq	int_wrt			//exact answer
#if	NeXT
	fcmpd	nx_c4,fp0
#else	NeXT
	fcmpd	#0bc1e0000000100000,fp0
// c1e0000000100000 in dbl prec = c01e00008000000080000000 in ext prec
#endif	NeXT
	fblt	int_operr		//set operr
	bra	int_inx			//set inexact

//
// wi is used to handle a word integer source specifier
//

wi:
	moveql	#2,d0		//set byte count

	btst	#7,a6@(stag)	//check for extended denorm
	bne	int_dnrm	//branch if so

	fmovemx a6@(etemp),fp0-fp0
	fcmps	#0b46fffe00,fp0
// 46fffe00 in sgl prec = 400d0000fffe000000000000 in ext prec
	fbge	wo_plrg	
	fcmps	#0bc7000000,fp0
// c7000000 in sgl prec = c00e00008000000000000000 in ext prec
	fble	wo_nlrg

//
// at this point, the answer is between the largest pos and neg values
//
	movel	a6@(user_fpcr),d1	//use user's rounding mode
	andil	#0x30,d1
	fmovel	d1,fpcr
	fmovew	fp0,a6@(l_scr1)	//let the 040 perform conversion
	fmovel fpsr,d1
	orl	d1,a6@(user_fpsr)	//capture inex2/ainex if set
	bra	int_wrt

wo_plrg:
	movew	#0x7fff,a6@(l_scr1)	//answer is largest positive int
	fbeq	int_wrt			//exact answer
	fcmps	#0b46ffff00,fp0
// 46ffff00 in sgl prec = 400d0000ffff000000000000 in ext prec
	fbge	int_operr		//set operr
	bra	int_inx			//set inexact

wo_nlrg:
	movew	#0x8000,a6@(l_scr1)
	fbeq	int_wrt			//exact answer
	fcmps	#0bc7000080,fp0
// c7000080 in sgl prec = c00e00008000800000000000 in ext prec
	fblt	int_operr		//set operr
	bra	int_inx			//set inexact

//
// bi is used to handle a byte integer source specifier
//

bi:
	moveql	#1,d0		//set byte count

	btst	#7,a6@(stag)	//check for extended denorm
	bne	int_dnrm	//branch if so

	fmovemx a6@(etemp),fp0-fp0
	fcmps	#0b42fe0000,fp0
// 42fe0000 in sgl prec = 40050000fe00000000000000 in ext prec
	fbge	by_plrg	
	fcmps	#0bc3000000,fp0
// c3000000 in sgl prec = c00600008000000000000000 in ext prec
	fble	by_nlrg

//
// at this point, the answer is between the largest pos and neg values
//
	movel	a6@(user_fpcr),d1	//use user's rounding mode
	andil	#0x30,d1
	fmovel	d1,fpcr
	fmoveb	fp0,a6@(l_scr1)	//let the 040 perform conversion
	fmovel fpsr,d1
	orl	d1,a6@(user_fpsr)	//capture inex2/ainex if set
	bra	int_wrt

by_plrg:
	moveb	#0x7f,a6@(l_scr1)		//answer is largest positive int
	fbeq	int_wrt			//exact answer
	fcmps	#0b42ff0000,fp0
// 42ff0000 in sgl prec = 40050000ff00000000000000 in ext prec
	fbge	int_operr		//set operr
	bra	int_inx			//set inexact

by_nlrg:
	moveb	#0x80,a6@(l_scr1)
	fbeq	int_wrt			//exact answer
	fcmps	#0bc3008000,fp0
// c3008000 in sgl prec = c00600008080000000000000 in ext prec
	fblt	int_operr		//set operr
	bra	int_inx			//set inexact

//
// Common integer routines
//
// int_drnrm---account for possible nonzero result for round up with positive
// operand and round down for negative answer.  In the first case (result = 1)
// byte-width (store in d0) of result must be honored.  In the second case,
// -1 in L_SCR1(a6) will cover all contingencies (FMOVE.B/W/L out).

int_dnrm:
	movel	#0,a6@(l_scr1)	// initialize result to 0
	bfextu	a6@(fpcr_mode){#2:#2},d1	// d1 is the rounding mode
	cmpb	#2,d1		
	bmi	int_inx		// if rn or rz, done
	bne	int_rp		// if rp, continue below
	tstw	a6@(etemp)	// rm: store -1 in l_scr1 if src is negative
	bpl	int_inx		// otherwise result is 0
	movel	#-1,a6@(l_scr1)
	bra	int_inx
int_rp:
	tstw	a6@(etemp)	// rp: store +1 of proper width in l_scr1 if
//				; source is greater than 0
	bmi	int_inx		// otherwise, result is 0
	lea	a6@(l_scr1),a1	// a1 is address of l_scr1
	addal	d0,a1		// offset by destination width -1
	subal	#1,a1		
	bset	#0,a1@		// set low bit at a1 address
int_inx:
	oril	#inx2a_mask,a6@(user_fpsr)
	bra	int_wrt
int_operr:
	fmovemx fp0-fp0,a6@(fptemp)	//fptemp must contain the extended
//				;precision source that needs to be
//				;converted to integer this is required
//				;if the operr exception is enabled.
//				;set operr/aiop (no inex2 on int ovfl)

	oril	#opaop_mask,a6@(user_fpsr)
//				;fall through to perform int_wrt
int_wrt: 
	movel	a6@(exc_ea),a1	//load destination address
	tstl	a1		//check to see if it is a dest register
	beq	wrt_dn		//write data register 
	lea	a6@(l_scr1),a0	//point to supervisor source address
	bsr	mem_write
	bra	mvouti_end

wrt_dn:
	movel	d0,sp@-	//d0 currently contains the size to write
	bsr	get_fline	//get_fline returns dn in d0
	andiw	#0x7,d0		//isolate register
	movel	sp@+,d1	//get size
	cmpil	#4,d1		//most frequent case
	beq	sz_long
	cmpil	#2,d1
	bne	sz_con
	orl	#8,d0		//add 'word' size to register#
	bra	sz_con
sz_long:
	orl	#0x10,d0		//add 'long' size to register#
sz_con:
	movel	d0,d1		//reg_dest expects size:reg in d1
	bsr	reg_dest	//load proper data register
	bra	mvouti_end 
xp:
	lea	a6@(etemp),a0
	bclr	#sign_bit,a0@(local_ex)
	sne	a0@(local_sgn)
	btst	#7,a6@(stag)	//check for extended denorm
	bne	xdnrm
	clrl	d0
	bra	do_fp		//do normal case
sgp:
	lea	a6@(etemp),a0
	bclr	#sign_bit,a0@(local_ex)
	sne	a0@(local_sgn)
	btst	#7,a6@(stag)	//check for extended denorm
	bne	sp_catas	//branch if so
	movew	a0@(local_ex),d0
	lea	sp_bnds,a1
	cmpw	a1@,d0
	blt	sp_under
	cmpw	a1@(2),d0
	bgt	sp_over
	movel	#1,d0		//set destination format to single
	bra	do_fp		//do normal case
dp:
	lea	a6@(etemp),a0
	bclr	#sign_bit,a0@(local_ex)
	sne	a0@(local_sgn)

	btst	#7,a6@(stag)	//check for extended denorm
	bne	dp_catas	//branch if so

	movew	a0@(local_ex),d0
	lea	dp_bnds,a1

	cmpw	a1@,d0
	blt	dp_under
	cmpw	a1@(2),d0
	bgt	dp_over
	
	movel	#2,d0		//set destination format to double
//				;fall through to do_fp
//
do_fp:
	bfextu	a6@(fpcr_mode){#2:#2},d1	//rnd mode in d1
	swap	d0			//rnd prec in upper word
	addl	d0,d1			//d1 has prec/mode info
	
	clrl	d0			//clear g,r,s 

	bsr	round			//round 

	movel	a0,a1
	movel	a6@(exc_ea),a0

	bfextu	a6@(cmdreg1b){#3:#3},d1	//extract destination format
//					;at this point only the dest
//					;formats sgl, dbl, ext are
//					;possible
	cmpb	#2,d1
	bgt	ddbl			//double=5, extended=2, single=1
	bne	dsgl
//					;fall through to dext
dext:
	bsr	dest_ext
	bra	mvout_end
dsgl:
	bsr	dest_sgl
	bra	mvout_end
ddbl:
	bsr	dest_dbl
	bra	mvout_end

//
// Handle possible denorm or catastrophic underflow cases here
//
xdnrm:
	bsr	set_xop		//initialize wbtemp
	bset	#wbtemp15_bit,a6@(wb_byte) //set wbtemp15

	movel	a0,a1
	movel	a6@(exc_ea),a0	//a0 has the destination pointer
	bsr	dest_ext	//store to memory
	bset	#unfl_bit,a6@(fpsr_except)
	bra	mvout_end
	
sp_under:
	bset	#etemp15_bit,a6@(stag)

	cmpw	a1@(4),d0
	blt	sp_catas	//catastrophic underflow case	

	movel	#1,d0		//load in round precision
	movel	#sgl_thresh,d1	//load in single denorm threshold
	bsr	dpspdnrm	//expects d1 to have the proper
//				;denorm threshold
	bsr	dest_sgl	//stores value to destination
	bset	#unfl_bit,a6@(fpsr_except)
	bra	mvout_end	//exit

dp_under:
	bset	#etemp15_bit,a6@(stag)

	cmpw	a1@(4),d0
	blt	dp_catas	//catastrophic underflow case
		
	movel	#dbl_thresh,d1	//load in double precision threshold
	movel	#2,d0		
	bsr	dpspdnrm	//expects d1 to have proper
//				;denorm threshold
//				;expects d0 to have round precision
	bsr	dest_dbl	//store value to destination
	bset	#unfl_bit,a6@(fpsr_except)
	bra	mvout_end	//exit

//
// Handle catastrophic underflow cases here
//
sp_catas:
// Temp fix for z bit set in unf_sub
	movel	a6@(user_fpsr),a7@-

	movel	#1,d0		//set round precision to sgl

	bsr	unf_sub		//a0 points to result

	movel	a7@+,a6@(user_fpsr)

	movel	#1,d0
	subw	d0,a0@(local_ex) //account for difference between
//				;denorm/norm bias

	movel	a0,a1		//a1 has the operand input
	movel	a6@(exc_ea),a0	//a0 has the destination pointer
	
	bsr	dest_sgl	//store the result
	oril	#unfinx_mask,a6@(user_fpsr)
	bra	mvout_end
	
dp_catas:
// Temp fix for z bit set in unf_sub
	movel	a6@(user_fpsr),a7@-

	movel	#2,d0		//set round precision to dbl
	bsr	unf_sub		//a0 points to result

	movel	a7@+,a6@(user_fpsr)

	movel	#1,d0
	subw	d0,a0@(local_ex) //account for difference between 
//				;denorm/norm bias

	movel	a0,a1		//a1 has the operand input
	movel	a6@(exc_ea),a0	//a0 has the destination pointer
	
	bsr	dest_dbl	//store the result
	oril	#unfinx_mask,a6@(user_fpsr)
	bra	mvout_end

//
// Handle catastrophic overflow cases here
//
sp_over:
// Temp fix for z bit set in unf_sub
	movel	a6@(user_fpsr),a7@-

	movel	#1,d0
	lea	a6@(fp_scr1),a0	//use fp_scr1 for creating result
	movel	a6@(etemp_ex),a0@
	movel	a6@(etemp_hi),a0@(4)
	movel	a6@(etemp_lo),a0@(8)
	bsr	ovf_res

	movel	a7@+,a6@(user_fpsr)

	movel	a0,a1
	movel	a6@(exc_ea),a0
	bsr	dest_sgl
	orl	#ovfinx_mask,a6@(user_fpsr)
	bra	mvout_end

dp_over:
// Temp fix for z bit set in ovf_res
	movel	a6@(user_fpsr),a7@-

	movel	#2,d0
	lea	a6@(fp_scr1),a0	//use fp_scr1 for creating result
	movel	a6@(etemp_ex),a0@
	movel	a6@(etemp_hi),a0@(4)
	movel	a6@(etemp_lo),a0@(8)
	bsr	ovf_res

	movel	a7@+,a6@(user_fpsr)

	movel	a0,a1
	movel	a6@(exc_ea),a0
	bsr	dest_dbl
	orl	#ovfinx_mask,a6@(user_fpsr)
	bra	mvout_end

//
// 	DPSPDNRM
//
// This subroutine takes an extended normalized number and denormalizes
// it to the given round precision. This subroutine also decrements
// the input operand's exponent by 1 to account for the fact that
// dest_sgl or dest_dbl expects a normalized number's bias.
//
// Input: a0  points to a normalized number in internal extended format
//	 d0  is the round precision (=1 for sgl; =2 for dbl)
//	 d1  is the the single precision or double precision
//	     denorm threshold
//
// Output: (In the format for dest_sgl or dest_dbl)
//	 a0   points to the destination
//   	 a1   points to the operand
//
// Exceptions: Reports inexact 2 exception by setting USER_FPSR bits
//
dpspdnrm:
	movel	d0,a7@-	//save round precision
	clrl	d0		//clear initial g,r,s
	bsr	dnrm_lp		//careful with d0, it's needed by round

	bfextu	a6@(fpcr_mode){#2:#2},d1 //get rounding mode
	swap	d1
	movew	a7@(2),d1	//set rounding precision 
	swap	d1		//at this point d1 has prec/mode info
	bsr	round		//round result, sets the inex bit in
//				;USER_FPSR if needed

	movew	#1,d0
	subw	d0,a0@(local_ex) //account for difference in denorm
//				;vs norm bias

	movel	a0,a1		//a1 has the operand input
	movel	a6@(exc_ea),a0	//a0 has the destination pointer
	addw	#4,a7		//pop stack
	rts
//
// SET_XOP initialized WBTEMP with the value pointed to by a0
// input: a0 points to input operand in the internal extended format
//
set_xop:
	movel	a0@(local_ex),a6@(wbtemp_ex)
	movel	a0@(local_hi),a6@(wbtemp_hi)
	movel	a0@(local_lo),a6@(wbtemp_lo)
	bfclr	a6@(wbtemp_sgn){#0:#8}
	beq	sxop
	bset	#sign_bit,a6@(wbtemp_ex)
sxop:
	bfclr	a6@(stag){#5:#4}	//clear wbtm66,wbtm1,wbtm0,sbit
	rts
//
//	P_MOVE
//
p_movet:
	.int	p_move
	.int	p_movez
	.int	p_movei
	.int	p_moven
	.int	p_move
p_regd:
	.int	p_dyd0
	.int	p_dyd1
	.int	p_dyd2
	.int	p_dyd3
	.int	p_dyd4
	.int	p_dyd5
	.int	p_dyd6
	.int	p_dyd7

pack_out:
 	lea	p_movet,a0	//load jmp table address
	movew	a6@(stag),d0	//get source tag
	bfextu	d0{#16:#3},d0	//isolate source bits
	movel	a0@(d0:w:4),a0	//load a0 with routine label for tag
	jmp	a0@		//go to the routine

p_write:
	movel	#0x0c,d0 	//get byte count
	movel	a6@(exc_ea),a1	//get the destination address
	bsr 	mem_write	//write the user's destination
	moveb	#0,a6@(cu_savepc) //set the cu save pc to all 0's

//
// Also note that the dtag must be set to norm here - this is because 
// the 040 uses the dtag to execute the correct microcode.
//
        bfclr    a6@(dtag){#0:#3}  //set dtag to norm

	rts

// Notes on handling of special case (zero, inf, and nan) inputs:
//	1. Operr is not signalled if the k-factor is greater than 18.
//	2. Per the manual, status bits are not set.
//

p_move:
	movew	a6@(cmdreg1b),d0
	btst	#kfact_bit,d0	//test for dynamic k-factor
	beq	statick		//if clear, k-factor is static
dynamick:
	bfextu	d0{#25:#3},d0	//isolate register for dynamic k-factor
	lea	p_regd,a0
	movel	a0@(d0:l:4),a0
	jmp	a0@
statick:
	andiw	#0x007f,d0	//get k-factor
	bfexts	d0{#25:#7},d0	//sign extend d0 for bindec
	lea	a6@(etemp),a0	//a0 will point to the packed decimal
	bsr	bindec		//perform the convert// data at a6
	lea	a6@(fp_scr1),a0	//load a0 with result address
	bra	p_write
p_movez:
	lea	a6@(etemp),a0	//a0 will point to the packed decimal
	clrw	a0@(2)		//clear lower word of exp
	clrl	a0@(4)		//load second lword of zero
	clrl	a0@(8)		//load third lword of zero
	bra	p_write		//go write results
p_movei:
	fmovel	#0,fpsr		//clear aiop
	lea	a6@(etemp),a0	//a0 will point to the packed decimal
	clrw	a0@(2)		//clear lower word of exp
	bra	p_write		//go write the result
p_moven:
	lea	a6@(etemp),a0	//a0 will point to the packed decimal
	clrw	a0@(2)		//clear lower word of exp
	bra	p_write		//go write the result

//
// Routines to read the dynamic k-factor from Dn.
//
p_dyd0:
	movel	a6@(user_d0),d0
	bra	statick
p_dyd1:
	movel	a6@(user_d1),d0
	bra	statick
p_dyd2:
	movel	d2,d0
	bra	statick
p_dyd3:
	movel	d3,d0
	bra	statick
p_dyd4:
	movel	d4,d0
	bra	statick
p_dyd5:
	movel	d5,d0
	bra	statick
p_dyd6:
	movel	d6,d0
	bra	statick
p_dyd7:
	movel	d7,d0
	bra	statick

	
