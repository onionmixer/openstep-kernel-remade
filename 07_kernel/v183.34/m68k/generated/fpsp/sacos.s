//
//	sacos.sa 3.3 12/19/90
//
//	Description: The entry point sAcos computes the inverse cosine of
//		an input argument; sAcosd does the same except for denormalized
//		input.
//
//	Input: Double-extended number X in location pointed to
//		by address register a0.
//
//	Output: The value arccos(X) returned in floating-point register Fp0.
//
//	Accuracy and Monotonicity: The returned result is within 3 ulps in
//		64 significant bit, i.e. within 0.5001 ulp to 53 bits if the
//		result is subsequently rounded to double precision. The 
//		result is provably monotonic in double precision.
//
//	Speed: The program sCOS takes approximately 310 cycles.
//
//	Algorithm:
//
//	ACOS
//	1. If |X| >= 1, go to 3.
//
//	2. (|X| < 1) Calculate acos(X) by
//		z := (1-X) / (1+X)
//		acos(X) = 2 * atan( sqrt(z) ).
//		Exit.
//
//	3. If |X| > 1, go to 5.
//
//	4. (|X| = 1) If X > 0, return 0. Otherwise, return Pi. Exit.
//
//	5. (|X| > 1) Generate an invalid operation by 0 * infinity.
//		Exit.
//

//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text

pi: 	.int 0x40000000,0xc90fdaa2,0x2168c235,0x00000000
piby2: 	.int 0x3fff0000,0xc90fdaa2,0x2168c235,0x00000000

	
	
	

	.globl	sacosd
sacosd:
//--ACOS(X) = PI/2 FOR DENORMALIZED X
	fmovel		d1,fpcr		// load user's rounding mode/precision
	fmovex		piby2,fp0
	bra		t_frcinx

	.globl	sacos
sacos:
	fmovex		a0@,fp0	// load input

	movel		a0@,d0		// pack exponent with upper 16 fraction
	movew		a0@(4),d0
	andil		#0x7fffffff,d0
	cmpil		#0x3fff8000,d0
	bge		acosbig

//--THIS IS THE USUAL CASE, |X| < 1
//--ACOS(X) = 2 * ATAN(	SQRT( (1-X)/(1+X) )	)

	fmoves		#0b3f800000,fp1
	faddx		fp0,fp1	 	// 1+x
	fnegx		fp0	 	//  -x
	fadds		#0b3f800000,fp0	// 1-x
	fdivx		fp1,fp0	 	// (1-x)/(1+x)
	fsqrtx		fp0		// sqrt((1-x)/(1+x))
	fmovemx	fp0-fp0,a0@	// overwrite input
	movel		d1,sp@-	//save original users fpcr
	clrl		d1
	bsr		satan		// atan(sqrt([1-x]/[1+x]))
	fmovel		sp@+,fpcr	//restore users exceptions
	faddx		fp0,fp0	 	// 2 * atan( stuff )
	bra		t_frcinx

acosbig:
	fabsx		fp0
	fcmps		#0b3f800000,fp0
#if	NeXT
	//  gnu //assembler generates bad floating pt branch to external symbols!
	fble	0f
	jmp		t_operr		//cause an operr exception
0:
#else	NeXT
	fbgt		t_operr		//cause an operr exception
#endif	NeXT

//--|X| = 1, ACOS(X) = 0 OR PI
	movel		a0@,d0		// pack exponent with upper 16 fraction
	movew		a0@(4),d0
	cmpl		#0,d0		//d0 has original exponent+fraction
	bgt		acosp1

//--X = -1
//Returns PI and inexact exception
	fmovex		pi,fp0
	fmovel		d1,fpcr
	fadds		#0b00800000,fp0	//cause an inexact exception to be put
//					;into the 040 - will not trap until next
//					;fp inst.
	bra		t_frcinx

acosp1:
	fmovel		d1,fpcr
	fmoves		#0b00000000,fp0
	rts				//facos //of +1 is exact	

	
