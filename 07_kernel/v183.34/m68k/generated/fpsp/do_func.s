//
//	do_func.sa 3.4 2/18/91
//
// Do_func performs the unimplemented operation.  The operation
// to be performed is determined from the lower 7 bits of the
// extension word (except in the case of fmovecr and fsincos).
// The opcode and tag bits form an index into a jump table in 
// tbldo.sa.  Cases of zero, infinity and NaN are handled in 
// do_func by forcing the default result.  Normalized and
// denormalized (there are no unnormalized numbers at this
// point) are passed onto the emulation code.  
//
// CMDREG1B and STAG are extracted from the fsave frame
// and combined to form the table index.  The function called
// will start with a0 pointing to the ETEMP operand.  Dyadic
// functions can find FPTEMP at -12(a0).
//
// Called functions return their result in fp0.  Sincos returns
// sin(x) in fp0 and cos(x) in fp1.
//

//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text

	
#include "fpsp.h"

	
	
	
	
	
	
	
	

	
	
	
	
	
	

pone: 	.int	0x3fff0000,0x80000000,0x00000000	//+1
mone: 	.int	0xbfff0000,0x80000000,0x00000000	//-1
pzero: 	.int	0x00000000,0x00000000,0x00000000	//+0
mzero: 	.int	0x80000000,0x00000000,0x00000000	//-0
pinf: 	.int	0x7fff0000,0x00000000,0x00000000	//+inf
minf: 	.int	0xffff0000,0x00000000,0x00000000	//-inf
qnan: 	.int	0x7fff0000,0xffffffff,0xffffffff	//non-signaling nan
ppiby2:   .int	0x3fff0000,0xc90fdaa2,0x2168c235	//+pi/2
mpiby2:   .int	0xbfff0000,0xc90fdaa2,0x2168c235	//-pi/2

	.globl	do_func
do_func:
	clrb	a6@(cu_only)
//
// Check for fmovecr.  It does not follow the format of fp gen
// unimplemented instructions.  The test is on the upper 6 bits;
// if they are $17, the inst is fmovecr.  Call entry smovcr
// directly.
//
	bfextu	a6@(cmdreg1b){#0:#6},d0 //get opclass and src fields
	cmpil	#0x17,d0		//if op class and size fields are 0x17, 
//				;it is FMOVECR; if not, continue
	bne	not_fmovecr
	jmp	smovcr		//fmovecr// jmp directly to emulation

not_fmovecr:
	movew	a6@(cmdreg1b),d0
	andl	#0x7f,d0
	cmpil	#0x38,d0		//if the extension is >= 0x38, 
	bge	serror		//it is illegal
	bfextu	a6@(stag){#0:#3},d1
	lsll	#3,d0		//make room for stag
	addl	d1,d0		//combine for final index into table
	lea	tblpre,a1	//start of monster jump table
	movel	a1@(d0:w:4),a1	//real target address
	lea	a6@(etemp),a0	//a0 is pointer to src op
	movel	a6@(user_fpcr),d1
	andl	#0xff,d1		// discard all but rounding mode/prec
	fmovel	#0,fpcr
	jmp	a1@
//
//	ERROR
//
	.globl	serror
serror:
	st	a6@(store_flg)
	rts
//
// These routines load forced values into fp0.  They are called
// by index into tbldo.
//
// Load a signed zero to fp0 and set inex2/ainex
//
	.globl	snzrinx
snzrinx:
	btst	#sign_bit,a0@(local_ex)	//get sign of source operand
	bne	ld_mzinx	//if negative, branch
	bsr	ld_pzero	//bsr so we can return and set inx
	bra	t_inx2		//now, set the inx for the next inst
ld_mzinx:
	bsr	ld_mzero	//if neg, load neg zero, return here
	bra	t_inx2		//now, set the inx for the next inst
//
// Load a signed zero to fp0; do not set inex2/ainex 
//
	.globl	szero
szero:
	btst	#sign_bit,a0@(local_ex) //get sign of source operand
	bne	ld_mzero	//if neg, load neg zero
	bra	ld_pzero	//load positive zero
//
// Load a signed infinity to fp0; do not set inex2/ainex 
//
	.globl	sinf
sinf:
	btst	#sign_bit,a0@(local_ex)	//get sign of source operand
	bne	ld_minf			//if negative branch
	bra	ld_pinf
//
// Load a signed one to fp0; do not set inex2/ainex 
//
	.globl	sone
sone:
	btst	#sign_bit,a0@(local_ex)	//check sign of source
	bne	ld_mone
	bra	ld_pone
//
// Load a signed pi/2 to fp0; do not set inex2/ainex 
//
	.globl	spi_2
spi_2:
	btst	#sign_bit,a0@(local_ex)	//check sign of source
	bne	ld_mpi2
	bra	ld_ppi2
//
// Load either a +0 or +inf for plus/minus operand
//
	.globl	szr_inf
szr_inf:
	btst	#sign_bit,a0@(local_ex)	//check sign of source
	bne	ld_pzero
	bra	ld_pinf
//
// Result is either an operr or +inf for plus/minus operand
// [Used by slogn, slognp1, slog10, and slog2]
//
	.globl	sopr_inf
sopr_inf:
	btst	#sign_bit,a0@(local_ex)	//check sign of source
	bne	t_operr
	bra	ld_pinf
//
//	FLOGNP1 
//
	.globl	sslognp1
sslognp1:
	fmovemx a0@,fp0-fp0
	fcmpb	#-1,fp0
#if	NeXT
	//  gnu //assembler generates bad floating pt branch to external symbols!
	fble	0f
	jmp	slognp1
0:
	fbne	1f
	jmp	t_dz2		//if = -1, divide by zero exception
1:
#else	NeXT
	fbgt	slognp1		
	fbeq	t_dz2		//if = -1, divide by zero exception
#endif	NeXT
	fmovel	#0,fpsr		//clr n flag
	bra	t_operr		//take care of operands < -1
//
//	FETOXM1
//
	.globl	setoxm1i
setoxm1i:
	btst	#sign_bit,a0@(local_ex)	//check sign of source
	bne	ld_mone
	bra	ld_pinf
//
//	FLOGN
//
// Test for 1.0 as an input argument, returning +zero.  Also check
// the sign and return operr if negative.
//
	.globl	sslogn
sslogn:
	btst	#sign_bit,a0@(local_ex) 
	bne	t_operr		//take care of operands < 0
	cmpiw	#0x3fff,a0@(local_ex) //test for 10 input
	bne	slogn
	cmpil	#0x80000000,a0@(local_hi)
	bne	slogn
	tstl	a0@(local_lo)
	bne	slogn
	fmovex	pzero,fp0
	rts

	.globl	sslognd
sslognd:
	btst	#sign_bit,a0@(local_ex) 
	beq	slognd
	bra	t_operr		//take care of operands < 0

//
//	FLOG10
//
	.globl	sslog10
sslog10:
	btst	#sign_bit,a0@(local_ex)
	bne	t_operr		//take care of operands < 0
	cmpiw	#0x3fff,a0@(local_ex) //test for 10 input
	bne	slog10
	cmpil	#0x80000000,a0@(local_hi)
	bne	slog10
	tstl	a0@(local_lo)
	bne	slog10
	fmovex	pzero,fp0
	rts

	.globl	sslog10d
sslog10d:
	btst	#sign_bit,a0@(local_ex) 
	beq	slog10d
	bra	t_operr		//take care of operands < 0

//
//	FLOG2
//
	.globl	sslog2
sslog2:
	btst	#sign_bit,a0@(local_ex)
	bne	t_operr		//take care of operands < 0
	cmpiw	#0x3fff,a0@(local_ex) //test for 10 input
	bne	slog2
	cmpil	#0x80000000,a0@(local_hi)
	bne	slog2
	tstl	a0@(local_lo)
	bne	slog2
	fmovex	pzero,fp0
	rts

	.globl	sslog2d
sslog2d:
	btst	#sign_bit,a0@(local_ex) 
	beq	slog2d
	bra	t_operr		//take care of operands < 0

//
//	FMOD
//
pmodt:
//				;$21 fmod
//				;dtag,stag
	.int	smod		//  00,00  norm,norm = normal
	.int	smod_oper	//  00,01  norm,zero = nan with operr
	.int	smod_fpn	//  00,10  norm,inf  = fpn
	.int	smod_snan	//  00,11  norm,nan  = nan
	.int	smod_zro	//  01,00  zero,norm = +-zero
	.int	smod_oper	//  01,01  zero,zero = nan with operr
	.int	smod_zro	//  01,10  zero,inf  = +-zero
	.int	smod_snan	//  01,11  zero,nan  = nan
	.int	smod_oper	//  10,00  inf,norm  = nan with operr
	.int	smod_oper	//  10,01  inf,zero  = nan with operr
	.int	smod_oper	//  10,10  inf,inf   = nan with operr
	.int	smod_snan	//  10,11  inf,nan   = nan
	.int	smod_dnan	//  11,00  nan,norm  = nan
	.int	smod_dnan	//  11,01  nan,zero  = nan
	.int	smod_dnan	//  11,10  nan,inf   = nan
	.int	smod_dnan	//  11,11  nan,nan   = nan

	.globl	pmod
pmod:
	bfextu	a6@(stag){#0:#3},d0 //stag = d0
	bfextu	a6@(dtag){#0:#3},d1 //dtag = d1

//
// Alias extended denorms to norms for the jump table.
//
	bclr	#2,d0
	bclr	#2,d1

	lslb	#2,d1
	orb	d0,d1		//d1{#3:#2} = dtag, d1{#1:#0} = stag
//				;Tag values:
//				;00 = norm or denorm
//				;01 = zero
//				;10 = inf
//				;11 = nan
	lea	pmodt,a1
	movel	a1@(d1:w:4),a1
	jmp	a1@

smod_snan:
	bra	src_nan
smod_dnan:
	bra	dst_nan
smod_oper:
	bra	t_operr
smod_zro:
	moveb	a6@(etemp),d1	//get sign of src op
	moveb	a6@(fptemp),d0	//get sign of dst op
	eorb	d0,d1		//get exor of sign bits
	btst	#7,d1		//test for sign
	beq	smod_zsn	//if clr, do not set sign big
	bset	#q_sn_bit,a6@(fpsr_qbyte) //set q-byte sign bit
smod_zsn:
	btst	#7,d0		//test if + or -
	beq	ld_pzero	//if pos then load +0
	bra	ld_mzero	//else neg load -0
	
smod_fpn:
	moveb	a6@(etemp),d1	//get sign of src op
	moveb	a6@(fptemp),d0	//get sign of dst op
	eorb	d0,d1		//get exor of sign bits
	btst	#7,d1		//test for sign
	beq	smod_fsn	//if clr, do not set sign big
	bset	#q_sn_bit,a6@(fpsr_qbyte) //set q-byte sign bit
smod_fsn:
	tstb	a6@(dtag)	//filter out denormal destination case
	bpl	smod_nrm	//
	lea	a6@(fptemp),a0	//a0<- addr(fptemp)
	bra	t_resdnrm	//force unfl(but exact) result
smod_nrm:
	fmovel a6@(user_fpcr),fpcr //use user's rmode and precision
	fmovex a6@(fptemp),fp0	//return dest to fp0
	rts
		
//
//	FREM
//
premt:
//				;$25 frem
//				;dtag,stag
	.int	srem		//  00,00  norm,norm = normal
	.int	srem_oper	//  00,01  norm,zero = nan with operr
	.int	srem_fpn	//  00,10  norm,inf  = fpn
	.int	srem_snan	//  00,11  norm,nan  = nan
	.int	srem_zro	//  01,00  zero,norm = +-zero
	.int	srem_oper	//  01,01  zero,zero = nan with operr
	.int	srem_zro	//  01,10  zero,inf  = +-zero
	.int	srem_snan	//  01,11  zero,nan  = nan
	.int	srem_oper	//  10,00  inf,norm  = nan with operr
	.int	srem_oper	//  10,01  inf,zero  = nan with operr
	.int	srem_oper	//  10,10  inf,inf   = nan with operr
	.int	srem_snan	//  10,11  inf,nan   = nan
	.int	srem_dnan	//  11,00  nan,norm  = nan
	.int	srem_dnan	//  11,01  nan,zero  = nan
	.int	srem_dnan	//  11,10  nan,inf   = nan
	.int	srem_dnan	//  11,11  nan,nan   = nan

	.globl	prem
prem:

	bfextu	a6@(stag){#0:#3},d0 //stag = d0
	bfextu	a6@(dtag){#0:#3},d1 //dtag = d1
//
// Alias extended denorms to norms for the jump table.
//
	bclr	#2,d0
	bclr	#2,d1

	lslb	#2,d1
	orb	d0,d1		//d1{#3:#2} = dtag, d1{#1:#0} = stag
//				;Tag values:
//				;00 = norm or denorm
//				;01 = zero
//				;10 = inf
//				;11 = nan
	lea	premt,a1
	movel	a1@(d1:w:4),a1
	jmp	a1@
	
srem_snan:
	bra	src_nan
srem_dnan:
	bra	dst_nan
srem_oper:
	bra	t_operr
srem_zro:
	moveb	a6@(etemp),d1	//get sign of src op
	moveb	a6@(fptemp),d0	//get sign of dst op
	eorb	d0,d1		//get exor of sign bits
	btst	#7,d1		//test for sign
	beq	srem_zsn	//if clr, do not set sign big
	bset	#q_sn_bit,a6@(fpsr_qbyte) //set q-byte sign bit
srem_zsn:
	btst	#7,d0		//test if + or -
	beq	ld_pzero	//if pos then load +0
	bra	ld_mzero	//else neg load -0
	
srem_fpn:
	moveb	a6@(etemp),d1	//get sign of src op
	moveb	a6@(fptemp),d0	//get sign of dst op
	eorb	d0,d1		//get exor of sign bits
	btst	#7,d1		//test for sign
	beq	srem_fsn	//if clr, do not set sign big
	bset	#q_sn_bit,a6@(fpsr_qbyte) //set q-byte sign bit
srem_fsn:
	tstb	a6@(dtag)	//filter out denormal destination case
	bpl	srem_nrm	//
	lea	a6@(fptemp),a0	//a0<- addr(fptemp)
	bra	t_resdnrm	//force unfl(but exact) result
srem_nrm:
	fmovel a6@(user_fpcr),fpcr //use user's rmode and precision
	fmovex a6@(fptemp),fp0	//return dest to fp0
	rts
//
//	FSCALE
//
pscalet:
//				;$26 fscale
//				;dtag,stag
	.int	sscale		//  00,00  norm,norm = result
	.int	sscale		//  00,01  norm,zero = fpn
	.int	scl_opr		//  00,10  norm,inf  = nan with operr
	.int	scl_snan	//  00,11  norm,nan  = nan
	.int	scl_zro		//  01,00  zero,norm = +-zero
	.int	scl_zro		//  01,01  zero,zero = +-zero
	.int	scl_opr		//  01,10  zero,inf  = nan with operr
	.int	scl_snan	//  01,11  zero,nan  = nan
	.int	scl_inf		//  10,00  inf,norm  = +-inf
	.int	scl_inf		//  10,01  inf,zero  = +-inf
	.int	scl_opr		//  10,10  inf,inf   = nan with operr
 	.int	scl_snan	//  10,11  inf,nan   = nan
 	.int	scl_dnan	//  11,00  nan,norm  = nan
 	.int	scl_dnan	//  11,01  nan,zero  = nan
 	.int	scl_dnan	//  11,10  nan,inf   = nan
	.int	scl_dnan	//  11,11  nan,nan   = nan

	.globl	pscale
pscale:
	bfextu	a6@(stag){#0:#3},d0 //stag in d0
	bfextu	a6@(dtag){#0:#3},d1 //dtag in d1
	bclr	#2,d0		//alias  denorm into norm
	bclr	#2,d1		//alias  denorm into norm
	lslb	#2,d1
	orb	d0,d1		//d1{#4:#2} = dtag, d1{#1:#0} = stag
//				;dtag values     stag values:
//				;000 = norm      00 = norm
//				;001 = zero	 01 = zero
//				;010 = inf	 10 = inf
//				;011 = nan	 11 = nan
//				;100 = dnrm
//
//
	lea	pscalet,a1	//load start of jump table
	movel	a1@(d1:w:4),a1	//load a1 with label depending on tag
	jmp	a1@		//go to the routine

scl_opr:
	bra	t_operr

scl_dnan:
	bra	dst_nan

scl_zro:
	btst	#sign_bit,a6@(fptemp_ex)	//test if + or -
	beq	ld_pzero		//if pos then load +0
	bra	ld_mzero		//if neg then load -0
scl_inf:
	btst	#sign_bit,a6@(fptemp_ex)	//test if + or -
	beq	ld_pinf			//if pos then load +inf
	bra	ld_minf			//else neg load -inf
scl_snan:
	bra	src_nan
//
//	FSINCOS
//
	.globl	ssincosz
ssincosz:
	btst	#sign_bit,a6@(etemp)	//get sign
	beq	sincosp
	fmovex	mzero,fp0
	bra	sincoscom
sincosp:
	fmovex pzero,fp0
sincoscom:
  	fmovemx pone,fp1-fp1	//do not allow fpsr to be affected
	bra	sto_cos		//store cosine result

	.globl	ssincosi
ssincosi:
	fmovex qnan,fp1	//load nan
	bsr	sto_cos		//store cosine result
	fmovex qnan,fp0	//load nan
	bra	t_operr

	.globl	ssincosnan
ssincosnan:
	movel	a6@(etemp_ex),a6@(fp_scr1)
	movel	a6@(etemp_hi),a6@(fp_scr1+4)
	movel	a6@(etemp_lo),a6@(fp_scr1+8)
	bset	#signan_bit,a6@(fp_scr1+4)
	fmovemx a6@(fp_scr1),fp1-fp1
	bsr	sto_cos
	bra	src_nan
//
// This code forces default values for the zero, inf, and nan cases 
// in the transcendentals code.  The CC bits must be set in the
// stacked FPSR to be correctly reported.
//
//**Returns +PI/2
	.globl	ld_ppi2
ld_ppi2:
	fmovex ppiby2,fp0		//load +pi/2
	bra	t_inx2			//set inex2 exc

//**Returns -PI/2
	.globl	ld_mpi2
ld_mpi2:
	fmovex mpiby2,fp0		//load -pi/2
	orl	#neg_mask,a6@(user_fpsr)	//set n bit
	bra	t_inx2			//set inex2 exc

//**Returns +inf
	.globl	ld_pinf
ld_pinf:
	fmovex pinf,fp0		//load +inf
	orl	#inf_mask,a6@(user_fpsr)	//set i bit
	rts

//**Returns -inf
	.globl	ld_minf
ld_minf:
	fmovex minf,fp0		//load -inf
	orl	#neg_mask+inf_mask,a6@(user_fpsr)	//set n and i bits
	rts

//**Returns +1
	.globl	ld_pone
ld_pone:
	fmovex pone,fp0		//load +1
	rts

//**Returns -1
	.globl	ld_mone
ld_mone:
	fmovex mone,fp0		//load -1
	orl	#neg_mask,a6@(user_fpsr)	//set n bit
	rts

//**Returns +0
	.globl	ld_pzero
ld_pzero:
	fmovex pzero,fp0		//load +0
	orl	#z_mask,a6@(user_fpsr)	//set z bit
	rts

//**Returns -0
	.globl	ld_mzero
ld_mzero:
	fmovex mzero,fp0		//load -0
	orl	#neg_mask+z_mask,a6@(user_fpsr)	//set n and z bits
	rts

	
