//
//	ssinh.sa 3.1 12/10/90
//
//       The entry point sSinh computes the hyperbolic sine of
//       an input argument; sSinhd does the same except for denormalized
//       input.
//
//       Input: Double-extended number X in location pointed to 
//		by address register a0.
//
//       Output: The value sinh(X) returned in floating-point register Fp0.
//
//       Accuracy and Monotonicity: The returned result is within 3 ulps in
//               64 significant bit, i.e. within 0.5001 ulp to 53 bits if the
//               result is subsequently rounded to double precision. The
//               result is provably monotonic in double precision.
//
//       Speed: The program sSINH takes approximately 280 cycles.
//
//       Algorithm:
//
//       SINH
//       1. If |X| > 16380 log2, go to 3.
//
//       2. (|X| <= 16380 log2) Sinh(X) is obtained by the formulae
//               y = |X|, sgn = sign(X), and z = expm1(Y),
//               sinh(X) = sgn*(1/2)*( z + z/(1+z) ).
//          Exit.
//
//       3. If |X| > 16480 log2, go to 5.
//
//       4. (16380 log2 < |X| <= 16480 log2)
//               sinh(X) = sign(X) * exp(|X|)/2.
//          However, invoking exp(|X|) may cause premature overflow.
//          Thus, we calculate sinh(X) as follows:
//             Y       := |X|
//             sgn     := sign(X)
//             sgnFact := sgn * 2**(16380)
//             Y'      := Y - 16381 log2
//             sinh(X) := sgnFact * exp(Y').
//          Exit.
//
//       5. (|X| > 16480 log2) sinh(X) must overflow. Return
//          sign(X)*Huge*Huge to generate overflow and an infinity with
//          the appropriate sign. Huge is the largest finite number in
//          extended format. Exit.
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

	
	
	
	
	

	.globl	ssinhd
ssinhd:
//--SINH(X) = X FOR DENORMALIZED X

	bra	t_extdnrm

	.globl	ssinh
ssinh:
	fmovex	a0@,fp0	// load input

	movel	a0@,d0
	movew	a0@(4),d0
#if	NeXT
//	the assembler format converter (conv) gets totally confused by parenthesis
//	in the comment field, which is what the else case used to have..
	movel	d0,a1		//save a copy of original compacted operand
#else	NeXT
	movel	d0,a1		//save a copy of original compacted operand
#endif	NeXT
	andl	#0x7fffffff,d0
	cmpl	#0x400cb167,d0
	bgt	sinhbig

//--THIS IS THE USUAL CASE, |X| < 16380 LOG2
//--Y = |X|, Z = EXPM1(Y), SINH(X) = SIGN(X)*(1/2)*( Z + Z/(1+Z) )

	fabsx	fp0		// y = |x|

	moveml	a1/d1,sp@-
	fmovemx fp0-fp0,a0@
	clrl	d1
	bsr	setoxm1	 	// fp0 is z = expm1(y)
	fmovel	#0,fpcr
	moveml	sp@+,a1/d1

	fmovex	fp0,fp1
	fadds	#0b3f800000,fp1	// 1+z
	fmovex	fp0,sp@-
	fdivx	fp1,fp0		// z/(1+z)
	movel	a1,d0
	andl	#0x80000000,d0
	orl	#0x3f000000,d0
	faddx	sp@+,fp0
	movel	d0,sp@-

	fmovel	d1,fpcr
	fmuls	sp@+,fp0	//last fp inst - possible exceptions set

	bra	t_frcinx

sinhbig:
	cmpl	#0x400cb2b3,d0
	bgt	t_ovfl
	fabsx	fp0
#if	NeXT
	fsubd	t1,fp0		// (|x|-16381log2_lead)
#else	NeXT
	fsubd	pc@(t1),fp0	// (|x|-16381log2_lead)
#endif	NeXT
	movel	#0,sp@-
	movel	#0x80000000,sp@-
	movel	a1,d0
	andl	#0x80000000,d0
	orl	#0x7ffb0000,d0
	movel	d0,sp@-	// extended fmt
#if	NeXT
	fsubd	t2,fp0		// |x| - 16381 log2, accurate
#else	NeXT
	fsubd	pc@(t2),fp0	// |x| - 16381 log2, accurate
#endif	NeXT

	movel	d1,sp@-
	clrl	d1
	fmovemx fp0-fp0,a0@
	bsr	setox
	fmovel	sp@+,fpcr

	fmulx	sp@+,fp0	//possible exception
	bra	t_frcinx

	
