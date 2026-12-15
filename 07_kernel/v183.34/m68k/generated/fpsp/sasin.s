//
//	sasin.sa 3.3 12/19/90
//
//	Description: The entry point sAsin computes the inverse sine of
//		an input argument; sAsind does the same except for denormalized
//		input.
//
//	Input: Double-extended number X in location pointed to
//		by address register a0.
//
//	Output: The value arcsin(X) returned in floating-point register Fp0.
//
//	Accuracy and Monotonicity: The returned result is within 3 ulps in
//		64 significant bit, i.e. within 0.5001 ulp to 53 bits if the
//		result is subsequently rounded to double precision. The 
//		result is provably monotonic in double precision.
//
//	Speed: The program sASIN takes approximately 310 cycles.
//
//	Algorithm:
//
//	ASIN
//	1. If |X| >= 1, go to 3.
//
//	2. (|X| < 1) Calculate asin(X) by
//		z := sqrt( [1-X][1+X] )
//		asin(X) = atan( x / z ).
//		Exit.
//
//	3. If |X| > 1, go to 5.
//
//	4. (|X| = 1) sgn := sign(X), return asin(X) := sgn * Pi/2. Exit.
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

piby2: 	.int 0x3fff0000,0xc90fdaa2,0x2168c235,0x00000000

	
	
	
	

	.globl	sasind
sasind:
//--ASIN(X) = X FOR DENORMALIZED X

	bra		t_extdnrm

	.globl	sasin
sasin:
	fmovex		a0@,fp0	// load input

	movel		a0@,d0
	movew		a0@(4),d0
	andil		#0x7fffffff,d0
	cmpil		#0x3fff8000,d0
	bge		asinbig

//--THIS IS THE USUAL CASE, |X| < 1
//--ASIN(X) = ATAN( X / SQRT( (1-X)(1+X) ) )

	fmoves		#0b3f800000,fp1
	fsubx		fp0,fp1		// 1-x
	fmovemx	fp2-fp2,a7@-
	fmoves		#0b3f800000,fp2
	faddx		fp0,fp2		// 1+x
	fmulx		fp2,fp1		// (1+x)(1-x)
	fmovemx	a7@+,fp2-fp2
	fsqrtx		fp1		// sqrt([1-x][1+x])
	fdivx		fp1,fp0	 	// x/sqrt([1-x][1+x])
	fmovemx	fp0-fp0,a0@
	bsr		satan
	bra		t_frcinx

asinbig:
	fabsx		fp0	 // |x|
	fcmps		#0b3f800000,fp0
#if	NeXT
	//  gnu //assembler generates bad floating pt branch to external symbols!
	fble	0f
	jmp		t_operr		//cause an operr exception
0:
#else	NeXT
	fbgt		t_operr		//cause an operr exception
#endif	NeXT

//--|X| = 1, ASIN(X) = +- PI/2.

	fmovex		piby2,fp0
	movel		a0@,d0
	andil		#0x80000000,d0	// sign bit of x
	oril		#0x3f800000,d0	// +-1 in sgl format
	movel		d0,sp@-	// push sign(x) in sgl-fmt
	fmovel		d1,fpcr		
	fmuls		sp@+,fp0
	bra		t_frcinx

	
