//
//	scosh.sa 3.1 12/10/90
//
//	The entry point sCosh computes the hyperbolic cosine of
//	an input argument; sCoshd does the same except for denormalized
//	input.
//
//	Input: Double-extended number X in location pointed to
//		by address register a0.
//
//	Output: The value cosh(X) returned in floating-point register Fp0.
//
//	Accuracy and Monotonicity: The returned result is within 3 ulps in
//		64 significant bit, i.e. within 0.5001 ulp to 53 bits if the
//		result is subsequently rounded to double precision. The
//		result is provably monotonic in double precision.
//
//	Speed: The program sCOSH takes approximately 250 cycles.
//
//	Algorithm:
//
//	COSH
//	1. If |X| > 16380 log2, go to 3.
//
//	2. (|X| <= 16380 log2) Cosh(X) is obtained by the formulae
//		y = |X|, z = exp(Y), and
//		cosh(X) = (1/2)*( z + 1/z ).
//		Exit.
//
//	3. (|X| > 16380 log2). If |X| > 16480 log2, go to 5.
//
//	4. (16380 log2 < |X| <= 16480 log2)
//		cosh(X) = sign(X) * exp(|X|)/2.
//		However, invoking exp(|X|) may cause premature overflow.
//		Thus, we calculate sinh(X) as follows:
//		Y	:= |X|
//		Fact	:=	2**(16380)
//		Y'	:= Y - 16381 log2
//		cosh(X) := Fact * exp(Y').
//		Exit.
//
//	5. (|X| > 16480 log2) sinh(X) must overflow. Return
//		Huge*Huge to generate overflow and an infinity with
//		the appropriate sign. Huge is the largest finite number in
//		extended format. Exit.
//
//

//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text

	
	
	

t1: 	.int 0x40c62d38,0xd3d64634 //  16381 log2 lead
t2: 	.int 0x3d6f90ae,0xb1e75cc7 //  16381 log2 trail

two16380:  .int 0x7ffb0000,0x80000000,0x00000000,0x00000000

	.globl	scoshd
scoshd:
//--COSH(X) = 1 FOR DENORMALIZED X

	fmoves		#0b3f800000,fp0

	fmovel		d1,fpcr
	fadds		#0b00800000,fp0
	bra		t_frcinx

	.globl	scosh
scosh:
	fmovex		a0@,fp0	// load input

	movel		a0@,d0
	movew		a0@(4),d0
	andil		#0x7fffffff,d0
	cmpil		#0x400cb167,d0
	bgt		coshbig

//--THIS IS THE USUAL CASE, |X| < 16380 LOG2
//--COSH(X) = (1/2) * ( EXP(X) + 1/EXP(X) )

	fabsx		fp0		// |x|

	movel		d1,sp@-
	clrl		d1
	fmovemx	fp0-fp0,a0@	//pass parameter to setox
	bsr		setox		// fp0 is exp(|x|)
	fmuls		#0b3f000000,fp0	// (1/2)exp(|x|)
	movel		sp@+,d1

	fmoves		#0b3e800000,fp1	// (1/4)
	fdivx		fp0,fp1	 	// 1/(2 exp(|x|))

	fmovel		d1,fpcr
	faddx		fp1,fp0

	bra		t_frcinx

coshbig:
	cmpil		#0x400cb2b3,d0
	bgt		coshhuge

	fabsx		fp0
#if	NeXT
	fsubd		t1,fp0			// (|x|-16381log2_lead)
	fsubd		t2,fp0			// |x| - 16381 log2, accurate
#else	NeXT
	fsubd		pc@(t1),fp0		// (|x|-16381log2_lead)
	fsubd		pc@(t2),fp0		// |x| - 16381 log2, accurate
#endif	NeXT

	movel		d1,sp@-
	clrl		d1
	fmovemx	fp0-fp0,a0@
	bsr		setox
	fmovel		sp@+,fpcr

#if	NeXT
	fmulx		two16380,fp0
#else	NeXT
	fmulx		pc@(two16380),fp0
#endif	NeXT
	bra		t_frcinx

coshhuge:
	fmovel		#0,fpsr		//clr n bit if set by source
	bclr		#7,a0@		//always return positive value
	fmovemx	a0@,fp0-fp0
	bra		t_ovfl

	
