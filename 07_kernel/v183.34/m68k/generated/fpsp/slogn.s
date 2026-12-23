//
//	slogn.sa 3.1 12/10/90
//
//	slogn computes the natural logarithm of an
//	input value. slognd does the same except the input value is a
//	denormalized number. slognp1 computes log(1+X), and slognp1d
//	computes log(1+X) for denormalized X.
//
//	Input: Double-extended value in memory location pointed to by address
//		register a0.
//
//	Output:	log(X) or log(1+X) returned in floating-point register Fp0.
//
//	Accuracy and Monotonicity: The returned result is within 2 ulps in
//		64 significant bit, i.e. within 0.5001 ulp to 53 bits if the
//		result is subsequently rounded to double precision. The 
//		result is provably monotonic in double precision.
//
//	Speed: The program slogn takes approximately 190 cycles for input 
//		argument X such that |X-1| >= 1/16, which is the the usual 
//		situation. For those arguments, slognp1 takes approximately
//		 210 cycles. For the less common arguments, the program will
//		 run no worse than 10% slower.
//
//	Algorithm:
//	LOGN:
//	Step 1. If |X-1| < 1/16, approximate log(X) by an odd polynomial in
//		u, where u = 2(X-1)/(X+1). Otherwise, move on to Step 2.
//
//	Step 2. X = 2**k * Y where 1 <= Y < 2. Define F to be the first seven
//		significant bits of Y plus 2**(-7), i.e. F = 1.xxxxxx1 in base
//		2 where the six "x" match those of Y. Note that |Y-F| <= 2**(-7).
//
//	Step 3. Define u = (Y-F)/F. Approximate log(1+u) by a polynomial in u,
//		log(1+u) = poly.
//
//	Step 4. Reconstruct log(X) = log( 2**k * Y ) = k*log(2) + log(F) + log(1+u)
//		by k*log(2) + (log(F) + poly). The values of log(F) are calculated
//		beforehand and stored in the program.
//
//	lognp1:
//	Step 1: If |X| < 1/16, approximate log(1+X) by an odd polynomial in
//		u where u = 2X/(2+X). Otherwise, move on to Step 2.
//
//	Step 2: Let 1+X = 2**k * Y, where 1 <= Y < 2. Define F as done in Step 2
//		of the algorithm for LOGN and compute log(1+X) as
//		k*log(2) + log(F) + poly where poly approximates log(1+u),
//		u = (Y-F)/F. 
//
//	Implementation Notes:
//	Note 1. There are 64 different possible values for F, thus 64 log(F)'s
//		need to be tabulated. Moreover, the values of 1/F are also 
//		tabulated so that the division in (Y-F)/F can be performed by a
//		multiplication.
//
//	Note 2. In Step 2 of lognp1, in order to preserved accuracy, the value
//		Y-F has to be calculated carefully when 1/2 <= X < 3/2. 
//
//	Note 3. To fully exploit the pipeline, polynomials are usually separated
//		into two parts evaluated independently before being added up.
//	

//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text

	
#include "fpsp.h"

bounds1:   .int 0x3ffef07d,0x3fff8841
bounds2:   .int 0x3ffe8000,0x3fffc000

logof2: 	.int 0x3ffe0000,0xb17217f7,0xd1cf79ac,0x00000000

one: 	.int 0x3f800000
zero: 	.int 0x00000000
infty: 	.int 0x7f800000
negone: 	.int 0xbf800000

loga6: 	.int 0x3fc2499a,0xb5e4040b
loga5: 	.int 0xbfc555b5,0x848cb7db

loga4: 	.int 0x3fc99999,0x987d8730
loga3: 	.int 0xbfcfffff,0xff6f7e97

loga2: 	.int 0x3fd55555,0x555555a4
loga1: 	.int 0xbfe00000,0x00000008

logb5: 	.int 0x3f175496,0xadd7dad6
logb4: 	.int 0x3f3c71c2,0xfe80c7e0

logb3: 	.int 0x3f624924,0x928bccff
logb2: 	.int 0x3f899999,0x999995ec

logb1: 	.int 0x3fb55555,0x55555555
two: 	.int 0x40000000,0x00000000

lthold: 	.int 0x3f990000,0x80000000,0x00000000,0x00000000

logtbl:
	.int  0x3ffe0000,0xfe03f80f,0xe03f80fe,0x00000000
	.int  0x3ff70000,0xff015358,0x833c47e2,0x00000000
	.int  0x3ffe0000,0xfa232cf2,0x52138ac0,0x00000000
	.int  0x3ff90000,0xbdc8d83e,0xad88d549,0x00000000
	.int  0x3ffe0000,0xf6603d98,0x0f6603da,0x00000000
	.int  0x3ffa0000,0x9cf43dcf,0xf5eafd48,0x00000000
	.int  0x3ffe0000,0xf2b9d648,0x0f2b9d65,0x00000000
	.int  0x3ffa0000,0xda16eb88,0xcb8df614,0x00000000
	.int  0x3ffe0000,0xef2eb71f,0xc4345238,0x00000000
	.int  0x3ffb0000,0x8b29b775,0x1bd70743,0x00000000
	.int  0x3ffe0000,0xebbdb2a5,0xc1619c8c,0x00000000
	.int  0x3ffb0000,0xa8d839f8,0x30c1fb49,0x00000000
	.int  0x3ffe0000,0xe865ac7b,0x7603a197,0x00000000
	.int  0x3ffb0000,0xc61a2eb1,0x8cd907ad,0x00000000
	.int  0x3ffe0000,0xe525982a,0xf70c880e,0x00000000
	.int  0x3ffb0000,0xe2f2a47a,0xde3a18af,0x00000000
	.int  0x3ffe0000,0xe1fc780e,0x1fc780e2,0x00000000
	.int  0x3ffb0000,0xff64898e,0xdf55d551,0x00000000
	.int  0x3ffe0000,0xdee95c4c,0xa037ba57,0x00000000
	.int  0x3ffc0000,0x8db956a9,0x7b3d0148,0x00000000
	.int  0x3ffe0000,0xdbeb61ee,0xd19c5958,0x00000000
	.int  0x3ffc0000,0x9b8fe100,0xf47ba1de,0x00000000
	.int  0x3ffe0000,0xd901b203,0x6406c80e,0x00000000
	.int  0x3ffc0000,0xa9372f1d,0x0da1bd17,0x00000000
	.int  0x3ffe0000,0xd62b80d6,0x2b80d62c,0x00000000
	.int  0x3ffc0000,0xb6b07f38,0xce90e46b,0x00000000
	.int  0x3ffe0000,0xd3680d36,0x80d3680d,0x00000000
	.int  0x3ffc0000,0xc3fd0329,0x06488481,0x00000000
	.int  0x3ffe0000,0xd0b69fcb,0xd2580d0b,0x00000000
	.int  0x3ffc0000,0xd11de0ff,0x15ab18ca,0x00000000
	.int  0x3ffe0000,0xce168a77,0x25080ce1,0x00000000
	.int  0x3ffc0000,0xde1433a1,0x6c66b150,0x00000000
	.int  0x3ffe0000,0xcb8727c0,0x65c393e0,0x00000000
	.int  0x3ffc0000,0xeae10b5a,0x7ddc8add,0x00000000
	.int  0x3ffe0000,0xc907da4e,0x871146ad,0x00000000
	.int  0x3ffc0000,0xf7856e5e,0xe2c9b291,0x00000000
	.int  0x3ffe0000,0xc6980c69,0x80c6980c,0x00000000
	.int  0x3ffd0000,0x82012ca5,0xa68206d7,0x00000000
	.int  0x3ffe0000,0xc4372f85,0x5d824ca6,0x00000000
	.int  0x3ffd0000,0x882c5fcd,0x7256a8c5,0x00000000
	.int  0x3ffe0000,0xc1e4bbd5,0x95f6e947,0x00000000
	.int  0x3ffd0000,0x8e44c60b,0x4ccfd7de,0x00000000
	.int  0x3ffe0000,0xbfa02fe8,0x0bfa02ff,0x00000000
	.int  0x3ffd0000,0x944ad09e,0xf4351af6,0x00000000
	.int  0x3ffe0000,0xbd691047,0x07661aa3,0x00000000
	.int  0x3ffd0000,0x9a3eecd4,0xc3eaa6b2,0x00000000
	.int  0x3ffe0000,0xbb3ee721,0xa54d880c,0x00000000
	.int  0x3ffd0000,0xa0218434,0x353f1de8,0x00000000
	.int  0x3ffe0000,0xb92143fa,0x36f5e02e,0x00000000
	.int  0x3ffd0000,0xa5f2fcab,0xbbc506da,0x00000000
	.int  0x3ffe0000,0xb70fbb5a,0x19be3659,0x00000000
	.int  0x3ffd0000,0xabb3b8ba,0x2ad362a5,0x00000000
	.int  0x3ffe0000,0xb509e68a,0x9b94821f,0x00000000
	.int  0x3ffd0000,0xb1641795,0xce3ca97b,0x00000000
	.int  0x3ffe0000,0xb30f6352,0x8917c80b,0x00000000
	.int  0x3ffd0000,0xb7047551,0x5d0f1c61,0x00000000
	.int  0x3ffe0000,0xb11fd3b8,0x0b11fd3c,0x00000000
	.int  0x3ffd0000,0xbc952afe,0xea3d13e1,0x00000000
	.int  0x3ffe0000,0xaf3addc6,0x80af3ade,0x00000000
	.int  0x3ffd0000,0xc2168ed0,0xf458ba4a,0x00000000
	.int  0x3ffe0000,0xad602b58,0x0ad602b6,0x00000000
	.int  0x3ffd0000,0xc788f439,0xb3163bf1,0x00000000
	.int  0x3ffe0000,0xab8f69e2,0x8359cd11,0x00000000
	.int  0x3ffd0000,0xccecac08,0xbf04565d,0x00000000
	.int  0x3ffe0000,0xa9c84a47,0xa07f5638,0x00000000
	.int  0x3ffd0000,0xd2420487,0x2dd85160,0x00000000
	.int  0x3ffe0000,0xa80a80a8,0x0a80a80b,0x00000000
	.int  0x3ffd0000,0xd7894992,0x3bc3588a,0x00000000
	.int  0x3ffe0000,0xa655c439,0x2d7b73a8,0x00000000
	.int  0x3ffd0000,0xdcc2c4b4,0x9887dacc,0x00000000
	.int  0x3ffe0000,0xa4a9cf1d,0x96833751,0x00000000
	.int  0x3ffd0000,0xe1eebd3e,0x6d6a6b9e,0x00000000
	.int  0x3ffe0000,0xa3065e3f,0xae7cd0e0,0x00000000
	.int  0x3ffd0000,0xe70d785c,0x2f9f5bdc,0x00000000
	.int  0x3ffe0000,0xa16b312e,0xa8fc377d,0x00000000
	.int  0x3ffd0000,0xec1f392c,0x5179f283,0x00000000
	.int  0x3ffe0000,0x9fd809fd,0x809fd80a,0x00000000
	.int  0x3ffd0000,0xf12440d3,0xe36130e6,0x00000000
	.int  0x3ffe0000,0x9e4cad23,0xdd5f3a20,0x00000000
	.int  0x3ffd0000,0xf61cce92,0x346600bb,0x00000000
	.int  0x3ffe0000,0x9cc8e160,0xc3fb19b9,0x00000000
	.int  0x3ffd0000,0xfb091fd3,0x8145630a,0x00000000
	.int  0x3ffe0000,0x9b4c6f9e,0xf03a3caa,0x00000000
	.int  0x3ffd0000,0xffe97042,0xbfa4c2ad,0x00000000
	.int  0x3ffe0000,0x99d722da,0xbde58f06,0x00000000
	.int  0x3ffe0000,0x825efced,0x49369330,0x00000000
	.int  0x3ffe0000,0x9868c809,0x868c8098,0x00000000
	.int  0x3ffe0000,0x84c37a7a,0xb9a905c9,0x00000000
	.int  0x3ffe0000,0x97012e02,0x5c04b809,0x00000000
	.int  0x3ffe0000,0x87224c2e,0x8e645fb7,0x00000000
	.int  0x3ffe0000,0x95a02568,0x095a0257,0x00000000
	.int  0x3ffe0000,0x897b8cac,0x9f7de298,0x00000000
	.int  0x3ffe0000,0x94458094,0x45809446,0x00000000
	.int  0x3ffe0000,0x8bcf55de,0xc4cd05fe,0x00000000
	.int  0x3ffe0000,0x92f11384,0x0497889c,0x00000000
	.int  0x3ffe0000,0x8e1dc0fb,0x89e125e5,0x00000000
	.int  0x3ffe0000,0x91a2b3c4,0xd5e6f809,0x00000000
	.int  0x3ffe0000,0x9066e68c,0x955b6c9b,0x00000000
	.int  0x3ffe0000,0x905a3863,0x3e06c43b,0x00000000
	.int  0x3ffe0000,0x92aade74,0xc7be59e0,0x00000000
	.int  0x3ffe0000,0x8f1779d9,0xfdc3a219,0x00000000
	.int  0x3ffe0000,0x94e9bff6,0x15845643,0x00000000
	.int  0x3ffe0000,0x8dda5202,0x37694809,0x00000000
	.int  0x3ffe0000,0x9723a1b7,0x20134203,0x00000000
	.int  0x3ffe0000,0x8ca29c04,0x6514e023,0x00000000
	.int  0x3ffe0000,0x995899c8,0x90eb8990,0x00000000
	.int  0x3ffe0000,0x8b70344a,0x139bc75a,0x00000000
	.int  0x3ffe0000,0x9b88bdaa,0x3a3dae2f,0x00000000
	.int  0x3ffe0000,0x8a42f870,0x5669db46,0x00000000
	.int  0x3ffe0000,0x9db4224f,0xffe1157c,0x00000000
	.int  0x3ffe0000,0x891ac73a,0xe9819b50,0x00000000
	.int  0x3ffe0000,0x9fdadc26,0x8b7a12da,0x00000000
	.int  0x3ffe0000,0x87f78087,0xf78087f8,0x00000000
	.int  0x3ffe0000,0xa1fcff17,0xce733bd4,0x00000000
	.int  0x3ffe0000,0x86d90544,0x7a34acc6,0x00000000
	.int  0x3ffe0000,0xa41a9e8f,0x5446fb9f,0x00000000
	.int  0x3ffe0000,0x85bf3761,0x2cee3c9b,0x00000000
	.int  0x3ffe0000,0xa633cd7e,0x6771cd8b,0x00000000
	.int  0x3ffe0000,0x84a9f9c8,0x084a9f9d,0x00000000
	.int  0x3ffe0000,0xa8489e60,0x0b435a5e,0x00000000
	.int  0x3ffe0000,0x83993052,0x3fbe3368,0x00000000
	.int  0x3ffe0000,0xaa59233c,0xcca4bd49,0x00000000
	.int  0x3ffe0000,0x828cbfbe,0xb9a020a3,0x00000000
	.int  0x3ffe0000,0xac656dae,0x6bcc4985,0x00000000
	.int  0x3ffe0000,0x81848da8,0xfaf0d277,0x00000000
	.int  0x3ffe0000,0xae6d8ee3,0x60bb2468,0x00000000
	.int  0x3ffe0000,0x80808080,0x80808081,0x00000000
	.int  0x3ffe0000,0xb07197a2,0x3c46c654,0x00000000

#define adjk l_scr1

#define x fp_scr1
#define xdcare x+2
#define xfrac x+4

#define f fp_scr2
#define ffrac f+4

#define klog2 fp_scr3

#define saveu fp_scr4

	
	
	
	

	.globl	slognd
slognd:
//--ENTRY POINT FOR LOG(X) FOR DENORMALIZED INPUT

	movel		#-100,a6@(adjk)	// input = 2^(adjk) * fp0

//----normalize the input value by left shifting k bits (k to be determined
//----below), adjusting exponent and storing -k to  ADJK
//----the value TWOTO100 is no longer needed.
//----Note that this code assumes the denormalized input is NON-ZERO.

     moveml	d2-d7,a7@-		// save some registers 
     movel	#0x00000000,d3		// d3 is exponent of smallest norm #
     movel	a0@(4),d4
     movel	a0@(8),d5		// (d4,d5) is (hi_x,lo_x)
     clrl	d2			// d2 used for holding k

     tstl	d4
     bne	hix_not0

hix_0:
     movel	d5,d4
     clrl	d5
     movel	#32,d2
     clrl	d6
     bfffo      d4{#0:#0},d6
     lsll      d6,d4
     addl	d6,d2			// (d3,d4,d5) is normalized

     movel	d3,a6@(x)
     movel	d4,a6@(xfrac)
     movel	d5,a6@(xfrac+4)
     negl	d2
     movel	d2,a6@(adjk)
     fmovex	a6@(x),fp0
     moveml	a7@+,d2-d7		// restore registers
     lea	a6@(x),a0
     bra	logbgn			// begin regular log(x)


hix_not0:
     clrl	d6
     bfffo	d4{#0:#0},d6		// find first 1
     movel	d6,d2			// get k
     lsll	d6,d4
     movel	d5,d7			// a copy of d5
     lsll	d6,d5
     negl	d6
     addil	#32,d6
     lsrl	d6,d7
     orl	d7,d4			// (d3,d4,d5) normalized

     movel	d3,a6@(x)
     movel	d4,a6@(xfrac)
     movel	d5,a6@(xfrac+4)
     negl	d2
     movel	d2,a6@(adjk)
     fmovex	a6@(x),fp0
     moveml	a7@+,d2-d7		// restore registers
     lea	a6@(x),a0
     bra	logbgn			// begin regular log(x)


	.globl	slogn
slogn:
//--ENTRY POINT FOR LOG(X) FOR X FINITE, NON-ZERO, NOT NAN'S

	fmovex		a0@,fp0	// load input
	movel		#0x00000000,a6@(adjk)

logbgn:
//--FPCR SAVED AND CLEARED, INPUT IS 2^(ADJK)*FP0, FP0 CONTAINS
//--A FINITE, NON-ZERO, NORMALIZED NUMBER.

	movel	a0@,d0
	movew	a0@(4),d0

	movel	a0@,a6@(x)
	movel	a0@(4),a6@(x+4)
	movel	a0@(8),a6@(x+8)

	cmpil	#0,d0		// check if x is negative
	blt	logneg		// log of negative argument is invalid
	cmp2l	bounds1,d0	// x is positive, check if x is near 1
	bcc	lognear1	// bounds is roughly [15/16, 17/16]

logmain:
//--THIS SHOULD BE THE USUAL CASE, X NOT VERY CLOSE TO 1

//--X = 2^(K) * Y, 1 <= Y < 2. THUS, Y = 1.XXXXXXXX....XX IN BINARY.
//--WE DEFINE F = 1.XXXXXX1, I.E. FIRST 7 BITS OF Y AND ATTACH A 1.
//--THE IDEA IS THAT LOG(X) = K*LOG2 + LOG(Y)
//--			 = K*LOG2 + LOG(F) + LOG(1 + (Y-F)/F).
//--NOTE THAT U = (Y-F)/F IS VERY SMALL AND THUS APPROXIMATING
//--LOG(1+U) CAN BE VERY EFFICIENT.
//--ALSO NOTE THAT THE VALUE 1/F IS STORED IN A TABLE SO THAT NO
//--DIVISION IS NEEDED TO CALCULATE (Y-F)/F. 

//--GET K, Y, F, AND ADDRESS OF 1/F.
	asrl	#8,d0
	asrl	#8,d0		// shifted 16 bits, biased expo of x
	subil	#0x3fff,d0 	// this is k
	addl	a6@(adjk),d0	// adjust k, original input may be  denorm
	lea	logtbl,a0 	// base address of 1/f and log(f)
	fmovel	d0,fp1		// convert k to floating-point format

//--WHILE THE CONVERSION IS GOING ON, WE GET F AND ADDRESS OF 1/F
	movel	#0x3fff0000,a6@(x)	// x is now y, ie 2^(-k)*x
	movel	a6@(xfrac),a6@(ffrac)
	andil	#0xfe000000,a6@(ffrac) // first 7 bits of y
	oril	#0x01000000,a6@(ffrac) // get f: attach a 1 at the eighth bit
	movel	a6@(ffrac),d0	// ready to get address of 1/f
	andil	#0x7e000000,d0	
	asrl	#8,d0
	asrl	#8,d0
	asrl	#4,d0		// shifted 20, d0 is the displacement
	addal	d0,a0		// a0 is the address for 1/f

	fmovex	a6@(x),fp0
	movel	#0x3fff0000,a6@(f)
	clrl	a6@(f+8)
	fsubx	a6@(f),fp0		// y-f
	fmovemx fp2/fp3,sp@-	// save fp2 while fp0 is not ready
//--SUMMARY: FP0 IS Y-F, A0 IS ADDRESS OF 1/F, FP1 IS K
//--REGISTERS SAVED: FPCR, FP1, FP2

lp1cont1:
//--AN RE-ENTRY POINT FOR LOGNP1
	fmulx	a0@,fp0	// fp0 is u = (y-f)/f
	fmulx	logof2,fp1	// get k*log2 while fp0 is not ready
	fmovex	fp0,fp2
	fmulx	fp2,fp2		// fp2 is v=u*u
	fmovex	fp1,a6@(klog2)	// put k*log2 in memeory, free fp1

//--LOG(1+U) IS APPROXIMATED BY
//--U + V*(A1+U*(A2+U*(A3+U*(A4+U*(A5+U*A6))))) WHICH IS
//--[U + V*(A1+V*(A3+V*A5))]  +  [U*V*(A2+V*(A4+V*A6))]

	fmovex	fp2,fp3
	fmovex	fp2,fp1	

	fmuld	loga6,fp1	// v*a6
	fmuld	loga5,fp2	// v*a5

	faddd	loga4,fp1	// a4+v*a6
	faddd	loga3,fp2	// a3+v*a5

	fmulx	fp3,fp1		// v*(a4+v*a6)
	fmulx	fp3,fp2		// v*(a3+v*a5)

	faddd	loga2,fp1	// a2+v*(a4+v*a6)
	faddd	loga1,fp2	// a1+v*(a3+v*a5)

	fmulx	fp3,fp1		// v*(a2+v*(a4+v*a6))
	addal	#16,a0		// address of log(f)
	fmulx	fp3,fp2		// v*(a1+v*(a3+v*a5)), fp3 released

	fmulx	fp0,fp1		// u*v*(a2+v*(a4+v*a6))
	faddx	fp2,fp0		// u+v*(a1+v*(a3+v*a5)), fp2 released

	faddx	a0@,fp1	// log(f)+u*v*(a2+v*(a4+v*a6))
	fmovemx  sp@+,fp2/fp3	// restore fp2
	faddx	fp1,fp0		// fp0 is log(f) + log(1+u)

	fmovel	d1,fpcr
	faddx	a6@(klog2),fp0	// final add
	bra	t_frcinx


lognear1:
//--REGISTERS SAVED: FPCR, FP1. FP0 CONTAINS THE INPUT.
	fmovex	fp0,fp1
	fsubs	one,fp1		// fp1 is x-1
	fadds	one,fp0		// fp0 is x+1
	faddx	fp1,fp1		// fp1 is 2(x-1)
//--LOG(X) = LOG(1+U/2)-LOG(1-U/2) WHICH IS AN ODD POLYNOMIAL
//--IN U, U = 2(X-1)/(X+1) = FP1/FP0

lp1cont2:
//--THIS IS AN RE-ENTRY POINT FOR LOGNP1
	fdivx	fp0,fp1		// fp1 is u
	fmovemx fp2/fp3,sp@-	 // save fp2
//--REGISTERS SAVED ARE NOW FPCR,FP1,FP2,FP3
//--LET V=U*U, W=V*V, CALCULATE
//--U + U*V*(B1 + V*(B2 + V*(B3 + V*(B4 + V*B5)))) BY
//--U + U*V*(  [B1 + W*(B3 + W*B5)]  +  [V*(B2 + W*B4)]  )
	fmovex	fp1,fp0
	fmulx	fp0,fp0	// fp0 is v
	fmovex	fp1,a6@(saveu) // store u in memory, free fp1
	fmovex	fp0,fp1	
	fmulx	fp1,fp1	// fp1 is w

	fmoved	logb5,fp3
	fmoved	logb4,fp2

	fmulx	fp1,fp3	// w*b5
	fmulx	fp1,fp2	// w*b4

	faddd	logb3,fp3 // b3+w*b5
	faddd	logb2,fp2 // b2+w*b4

	fmulx	fp3,fp1	// w*(b3+w*b5), fp3 released

	fmulx	fp0,fp2	// v*(b2+w*b4)

	faddd	logb1,fp1 // b1+w*(b3+w*b5)
	fmulx	a6@(saveu),fp0 // fp0 is u*v

	faddx	fp2,fp1	// b1+w*(b3+w*b5) + v*(b2+w*b4), fp2 released
	fmovemx sp@+,fp2/fp3 // fp2 restored

	fmulx	fp1,fp0	// u*v*( [b1+w*(b3+w*b5)] + [v*(b2+w*b4)] )

	fmovel	d1,fpcr
	faddx	a6@(saveu),fp0		
	bra	t_frcinx
	rts

logneg:
//--REGISTERS SAVED FPCR. LOG(-VE) IS INVALID
	bra	t_operr

	.globl	slognp1d
slognp1d:
//--ENTRY POINT FOR LOG(1+Z) FOR DENORMALIZED INPUT
// Simply return the denorm

	bra	t_extdnrm

	.globl	slognp1
slognp1:
//--ENTRY POINT FOR LOG(1+X) FOR X FINITE, NON-ZERO, NOT NAN'S

	fmovex	a0@,fp0	// load input
	fabsx	fp0		//test magnitude
	fcmpx	lthold,fp0	//compare with min threshold
	fbgt	lp1real		//if greater, continue
	fmovel	#0,fpsr		//clr n flag from compare
	fmovel	d1,fpcr
	fmovex	a0@,fp0	//return signed argument
	bra	t_frcinx

lp1real:
	fmovex	a0@,fp0	// load input
	movel	#0x00000000,a6@(adjk)
	fmovex	fp0,fp1	// fp1 is input z
	fadds	one,fp0	// x := round(1+z)
	fmovex	fp0,a6@(x)
	movew	a6@(xfrac),a6@(xdcare)
	movel	a6@(x),d0
	cmpil	#0,d0
	ble	lp1neg0	// log of zero or -ve
	cmp2l	bounds2,d0
	bcs	logmain	// bounds2 is [1/2,3/2]
//--IF 1+Z > 3/2 OR 1+Z < 1/2, THEN X, WHICH IS ROUNDING 1+Z,
//--CONTAINS AT LEAST 63 BITS OF INFORMATION OF Z. IN THAT CASE,
//--SIMPLY INVOKE LOG(X) FOR LOG(1+Z).

lp1near1:
//--NEXT SEE IF EXP(-1/16) < X < EXP(1/16)
	cmp2l	bounds1,d0
	bcs	lp1care

lp1one16:
//--EXP(-1/16) < X < EXP(1/16). LOG(1+Z) = LOG(1+U/2) - LOG(1-U/2)
//--WHERE U = 2Z/(2+Z) = 2Z/(1+X).
	faddx	fp1,fp1	// fp1 is 2z
	fadds	one,fp0	// fp0 is 1+x
//--U = FP1/FP0
	bra	lp1cont2

lp1care:
//--HERE WE USE THE USUAL TABLE DRIVEN APPROACH. CARE HAS TO BE
//--TAKEN BECAUSE 1+Z CAN HAVE 67 BITS OF INFORMATION AND WE MUST
//--PRESERVE ALL THE INFORMATION. BECAUSE 1+Z IS IN [1/2,3/2],
//--THERE ARE ONLY TWO CASES.
//--CASE 1: 1+Z < 1, THEN K = -1 AND Y-F = (2-F) + 2Z
//--CASE 2: 1+Z > 1, THEN K = 0  AND Y-F = (1-F) + Z
//--ON RETURNING TO LP1CONT1, WE MUST HAVE K IN FP1, ADDRESS OF
//--(1/F) IN A0, Y-F IN FP0, AND FP2 SAVED.

	movel	a6@(xfrac),a6@(ffrac)
	andil	#0xfe000000,a6@(ffrac)
	oril	#0x01000000,a6@(ffrac)	// f obtained
	cmpil	#0x3fff8000,d0	// see if 1+z > 1
	bge	kiszero

kisneg1:
	fmoves	two,fp0
	movel	#0x3fff0000,a6@(f)
	clrl	a6@(f+8)
	fsubx	a6@(f),fp0	// 2-f
	movel	a6@(ffrac),d0
	andil	#0x7e000000,d0
	asrl	#8,d0
	asrl	#8,d0
	asrl	#4,d0		// d0 contains displacement for 1/f
	faddx	fp1,fp1		// get 2z
	fmovemx fp2/fp3,sp@-	// save fp2 
	faddx	fp1,fp0		// fp0 is y-f = (2-f)+2z
	lea	logtbl,a0	// a0 is address of 1/f
	addal	d0,a0
	fmoves	negone,fp1	// fp1 is k = -1
	bra	lp1cont1

kiszero:
	fmoves	one,fp0
	movel	#0x3fff0000,a6@(f)
	clrl	a6@(f+8)
	fsubx	a6@(f),fp0		// 1-f
	movel	a6@(ffrac),d0
	andil	#0x7e000000,d0
	asrl	#8,d0
	asrl	#8,d0
	asrl	#4,d0
	faddx	fp1,fp0		// fp0 is y-f
	fmovemx fp2/fp3,sp@-	// fp2 saved
	lea	logtbl,a0
	addal	d0,a0	 	// a0 is address of 1/f
	fmoves	zero,fp1	// fp1 is k = 0
	bra	lp1cont1

lp1neg0:
//--FPCR SAVED. D0 IS X IN COMPACT FORM.
	cmpil	#0,d0
	blt	lp1neg
lp1zero:
	fmoves	negone,fp0

	fmovel	d1,fpcr
	bra t_dz

lp1neg:
	fmoves	zero,fp0

	fmovel	d1,fpcr
	bra	t_operr

	
