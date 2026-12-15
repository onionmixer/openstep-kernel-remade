//
//	stanh.sa 3.1 12/10/90
//
//	The entry point sTanh computes the hyperbolic tangent of
//	an input argument; sTanhd does the same except for denormalized
//	input.
//
//	Input: Double-extended number X in location pointed to
//		by address register a0.
//
//	Output: The value tanh(X) returned in floating-point register Fp0.
//
//	Accuracy and Monotonicity: The returned result is within 3 ulps in
//		64 significant bit, i.e. within 0.5001 ulp to 53 bits if the
//		result is subsequently rounded to double precision. The
//		result is provably monotonic in double precision.
//
//	Speed: The program stanh takes approximately 270 cycles.
//
//	Algorithm:
//
//	TANH
//	1. If |X| >= (5/2) log2 or |X| <= 2**(-40), go to 3.
//
//	2. (2**(-40) < |X| < (5/2) log2) Calculate tanh(X) by
//		sgn := sign(X), y := 2|X|, z := expm1(Y), and
//		tanh(X) = sgn*( z/(2+z) ).
//		Exit.
//
//	3. (|X| <= 2**(-40) or |X| >= (5/2) log2). If |X| < 1,
//		go to 7.
//
//	4. (|X| >= (5/2) log2) If |X| >= 50 log2, go to 6.
//
//	5. ((5/2) log2 <= |X| < 50 log2) Calculate tanh(X) by
//		sgn := sign(X), y := 2|X|, z := exp(Y),
//		tanh(X) = sgn - [ sgn*2/(1+z) ].
//		Exit.
//
//	6. (|X| >= 50 log2) Tanh(X) = +-1 (round to nearest). Thus, we
//		calculate Tanh(X) by
//		sgn := sign(X), Tiny := 2**(-126),
//		tanh(X) := sgn - sgn*Tiny.
//		Exit.
//
//	7. (|X| < 2**(-40)). Tanh(X) = X.	Exit.
//

//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text
	
	
#include "fpsp.h"

#define x fp_scr5
#define xdcare x+2
#define xfrac x+4

#define sgn l_scr3

#define v fp_scr6

bounds1: 	.int 0x3fd78000,0x3fffddce //  2^(-40), (5/2)log2

	
	
	
	

	.globl	stanhd
stanhd:
//--TANH(X) = X FOR DENORMALIZED X

	bra		t_extdnrm

	.globl	stanh
stanh:
	fmovex		a0@,fp0	// load input

	fmovex		fp0,a6@(x)
	movel		a0@,d0
	movew		a0@(4),d0
	movel		d0,a6@(x)
	andl		#0x7fffffff,d0
#if	NeXT
	cmp2l		bounds1,d0	// 2**(-40) < |x| < (5/2)log2 ?
#else	NeXT
	cmp2l		pc@(bounds1),d0	// 2**(-40) < |x| < (5/2)log2 ?
#endif	NeXT
	bcs		tanhbors

//--THIS IS THE USUAL CASE
//--Y = 2|X|, Z = EXPM1(Y), TANH(X) = SIGN(X) * Z / (Z+2).

	movel		a6@(x),d0
	movel		d0,a6@(sgn)
	andl		#0x7fff0000,d0
	addl		#0x00010000,d0	// exponent of 2|x|
	movel		d0,a6@(x)
	andl		#0x80000000,a6@(sgn)
	fmovex		a6@(x),fp0		// fp0 is y = 2|x|

	movel		d1,a7@-
	clrl		d1
	fmovemx	fp0-fp0,a0@
	bsr		setoxm1	 	// fp0 is z = expm1(y)
	movel		a7@+,d1

	fmovex		fp0,fp1
	fadds		#0b40000000,fp1	// z+2
	movel		a6@(sgn),d0
	fmovex		fp1,a6@(v)
	eorl		d0,a6@(v)

	fmovel		d1,fpcr		//restore users exceptions
	fdivx		a6@(v),fp0
	bra		t_frcinx

tanhbors:
	cmpl		#0x3fff8000,d0
	blt		tanhsm

	cmpl		#0x40048aa1,d0
	bgt		tanhhuge

//-- (5/2) LOG2 < |X| < 50 LOG2,
//--TANH(X) = 1 - (2/[EXP(2X)+1]). LET Y = 2|X|, SGN = SIGN(X),
//--TANH(X) = SGN -	SGN*2/[EXP(Y)+1].

	movel		a6@(x),d0
	movel		d0,a6@(sgn)
	andl		#0x7fff0000,d0
	addl		#0x00010000,d0	// expo of 2|x|
	movel		d0,a6@(x)		// y = 2|x|
	andl		#0x80000000,a6@(sgn)
	movel		a6@(sgn),d0
	fmovex		a6@(x),fp0		// y = 2|x|

	movel		d1,a7@-
	clrl		d1
	fmovemx	fp0-fp0,a0@
	bsr		setox		// fp0 is exp(y)
	movel		a7@+,d1
	movel		a6@(sgn),d0
	fadds		#0b3f800000,fp0	// exp(y)+1

	eorl		#0xc0000000,d0	// -sign(x)*2
	fmoves		d0,fp1		// -sign(x)*2 in sgl fmt
	fdivx		fp0,fp1	 	// -sign(x)2 / [exp(y)+1 ]

	movel		a6@(sgn),d0
	orl		#0x3f800000,d0	// sgn
	fmoves		d0,fp0		// sgn in sgl fmt

	fmovel		d1,fpcr		//restore users exceptions
	faddx		fp1,fp0

	bra		t_frcinx

tanhsm:
	movew		#0x0000,a6@(xdcare)

	fmovel		d1,fpcr		//restore users exceptions
	fmovex		a6@(x),fp0		//last inst - possible exception set

	bra		t_frcinx

tanhhuge:
//---RETURN SGN(X) - SGN(X)EPS
	movel		a6@(x),d0
	andl		#0x80000000,d0
	orl		#0x3f800000,d0
	fmoves		d0,fp0
	andl		#0x80000000,d0
	eorl		#0x80800000,d0	// -sign(x)*eps

	fmovel		d1,fpcr		//restore users exceptions
	fadds		d0,fp0

	bra		t_frcinx

	
