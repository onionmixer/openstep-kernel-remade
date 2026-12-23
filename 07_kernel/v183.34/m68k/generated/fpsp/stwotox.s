//
//	stwotox.sa 3.1 12/10/90
//
//	stwotox  --- 2**X
//	stwotoxd --- 2**X for denormalized X
//	stentox  --- 10**X
//	stentoxd --- 10**X for denormalized X
//
//	Input: Double-extended number X in location pointed to
//		by address register a0.
//
//	Output: The function values are returned in Fp0.
//
//	Accuracy and Monotonicity: The returned result is within 2 ulps in
//		64 significant bit, i.e. within 0.5001 ulp to 53 bits if the
//		result is subsequently rounded to double precision. The
//		result is provably monotonic in double precision.
//
//	Speed: The program stwotox takes approximately 190 cycles and the
//		program stentox takes approximately 200 cycles.
//
//	Algorithm:
//
//	twotox
//	1. If |X| > 16480, go to ExpBig.
//
//	2. If |X| < 2**(-70), go to ExpSm.
//
//	3. Decompose X as X = N/64 + r where |r| <= 1/128. Furthermore
//		decompose N as
//		 N = 64(M + M') + j,  j = 0,1,2,...,63.
//
//	4. Overwrite r := r * log2. Then
//		2**X = 2**(M') * 2**(M) * 2**(j/64) * exp(r).
//		Go to expr to compute that expression.
//
//	tentox
//	1. If |X| > 16480*log_10(2) (base 10 log of 2), go to ExpBig.
//
//	2. If |X| < 2**(-70), go to ExpSm.
//
//	3. Set y := X*log_2(10)*64 (base 2 log of 10). Set
//		N := round-to-int(y). Decompose N as
//		 N = 64(M + M') + j,  j = 0,1,2,...,63.
//
//	4. Define r as
//		r := ((X - N*L1)-N*L2) * L10
//		where L1, L2 are the leading and trailing parts of log_10(2)/64
//		and L10 is the natural log of 10. Then
//		10**X = 2**(M') * 2**(M) * 2**(j/64) * exp(r).
//		Go to expr to compute that expression.
//
//	expr
//	1. Fetch 2**(j/64) from table as Fact1 and Fact2.
//
//	2. Overwrite Fact1 and Fact2 by
//		Fact1 := 2**(M) * Fact1
//		Fact2 := 2**(M) * Fact2
//		Thus Fact1 + Fact2 = 2**(M) * 2**(j/64).
//
//	3. Calculate P where 1 + P approximates exp(r):
//		P = r + r*r*(A1+r*(A2+...+r*A5)).
//
//	4. Let AdjFact := 2**(M'). Return
//		AdjFact * ( Fact1 + ((Fact1*P) + Fact2) ).
//		Exit.
//
//	ExpBig
//	1. Generate overflow by Huge * Huge if X > 0; otherwise, generate
//		underflow by Tiny * Tiny.
//
//	ExpSm
//	1. Return 1 + X.
//

//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text

	
#include "fpsp.h"

bounds1: 	.int 0x3fb98000,0x400d80c0 //  2^(-70),16480
bounds2: 	.int 0x3fb98000,0x400b9b07 //  2^(-70),16480 log2/log10

l2ten64: 	.int 0x406a934f,0x0979a371 //  64log10/log2
l10two1: 	.int 0x3f734413,0x509f8000 //  log2/64log10

l10two2: 	.int 0xbfcd0000,0xc0219dc1,0xda994fd2,0x00000000

log10: 	.int 0x40000000,0x935d8ddd,0xaaa8ac17,0x00000000

log2: 	.int 0x3ffe0000,0xb17217f7,0xd1cf79ac,0x00000000

expa5: 	.int 0x3f56c16d,0x6f7bd0b2
expa4: 	.int 0x3f811112,0x302c712c
expa3: 	.int 0x3fa55555,0x55554cc1
expa2: 	.int 0x3fc55555,0x55554a54
expa1: 	.int 0x3fe00000,0x00000000,0x00000000,0x00000000

huge: 	.int 0x7ffe0000,0xffffffff,0xffffffff,0x00000000
tiny: 	.int 0x00010000,0xffffffff,0xffffffff,0x00000000

exptbl: 
	.int  0x3fff0000,0x80000000,0x00000000,0x3f738000
	.int  0x3fff0000,0x8164d1f3,0xbc030773,0x3fbef7ca
	.int  0x3fff0000,0x82cd8698,0xac2ba1d7,0x3fbdf8a9
	.int  0x3fff0000,0x843a28c3,0xacde4046,0x3fbcd7c9
	.int  0x3fff0000,0x85aac367,0xcc487b15,0xbfbde8da
	.int  0x3fff0000,0x871f6196,0x9e8d1010,0x3fbde85c
	.int  0x3fff0000,0x88980e80,0x92da8527,0x3fbebbf1
	.int  0x3fff0000,0x8a14d575,0x496efd9a,0x3fbb80ca
	.int  0x3fff0000,0x8b95c1e3,0xea8bd6e7,0xbfba8373
	.int  0x3fff0000,0x8d1adf5b,0x7e5ba9e6,0xbfbe9670
	.int  0x3fff0000,0x8ea4398b,0x45cd53c0,0x3fbdb700
	.int  0x3fff0000,0x9031dc43,0x1466b1dc,0x3fbeeeb0
	.int  0x3fff0000,0x91c3d373,0xab11c336,0x3fbbfd6d
	.int  0x3fff0000,0x935a2b2f,0x13e6e92c,0xbfbdb319
	.int  0x3fff0000,0x94f4efa8,0xfef70961,0x3fbdba2b
	.int  0x3fff0000,0x96942d37,0x20185a00,0x3fbe91d5
	.int  0x3fff0000,0x9837f051,0x8db8a96f,0x3fbe8d5a
	.int  0x3fff0000,0x99e04593,0x20b7fa65,0xbfbcde7b
	.int  0x3fff0000,0x9b8d39b9,0xd54e5539,0xbfbebaaf
	.int  0x3fff0000,0x9d3ed9a7,0x2cffb751,0xbfbd86da
	.int  0x3fff0000,0x9ef53260,0x91a111ae,0xbfbebedd
	.int  0x3fff0000,0xa0b0510f,0xb9714fc2,0x3fbcc96e
	.int  0x3fff0000,0xa2704303,0x0c496819,0xbfbec90b
	.int  0x3fff0000,0xa43515ae,0x09e6809e,0x3fbbd1db
	.int  0x3fff0000,0xa5fed6a9,0xb15138ea,0x3fbce5eb
	.int  0x3fff0000,0xa7cd93b4,0xe965356a,0xbfbec274
	.int  0x3fff0000,0xa9a15ab4,0xea7c0ef8,0x3fbea83c
	.int  0x3fff0000,0xab7a39b5,0xa93ed337,0x3fbecb00
	.int  0x3fff0000,0xad583eea,0x42a14ac6,0x3fbe9301
	.int  0x3fff0000,0xaf3b78ad,0x690a4375,0xbfbd8367
	.int  0x3fff0000,0xb123f581,0xd2ac2590,0xbfbef05f
	.int  0x3fff0000,0xb311c412,0xa9112489,0x3fbdfb3c
	.int  0x3fff0000,0xb504f333,0xf9de6484,0x3fbeb2fb
	.int  0x3fff0000,0xb6fd91e3,0x28d17791,0x3fbae2cb
	.int  0x3fff0000,0xb8fbaf47,0x62fb9ee9,0x3fbcdc3c
	.int  0x3fff0000,0xbaff5ab2,0x133e45fb,0x3fbee9aa
	.int  0x3fff0000,0xbd08a39f,0x580c36bf,0xbfbeaefd
	.int  0x3fff0000,0xbf1799b6,0x7a731083,0xbfbcbf51
	.int  0x3fff0000,0xc12c4cca,0x66709456,0x3fbef88a
	.int  0x3fff0000,0xc346ccda,0x24976407,0x3fbd83b2
	.int  0x3fff0000,0xc5672a11,0x5506dadd,0x3fbdf8ab
	.int  0x3fff0000,0xc78d74c8,0xabb9b15d,0xbfbdfb17
	.int  0x3fff0000,0xc9b9bd86,0x6e2f27a3,0xbfbefe3c
	.int  0x3fff0000,0xcbec14fe,0xf2727c5d,0xbfbbb6f8
	.int  0x3fff0000,0xce248c15,0x1f8480e4,0xbfbcee53
	.int  0x3fff0000,0xd06333da,0xef2b2595,0xbfbda4ae
	.int  0x3fff0000,0xd2a81d91,0xf12ae45a,0x3fbc9124
	.int  0x3fff0000,0xd4f35aab,0xcfedfa1f,0x3fbeb243
	.int  0x3fff0000,0xd744fcca,0xd69d6af4,0x3fbde69a
	.int  0x3fff0000,0xd99d15c2,0x78afd7b6,0xbfb8bc61
	.int  0x3fff0000,0xdbfbb797,0xdaf23755,0x3fbdf610
	.int  0x3fff0000,0xde60f482,0x5e0e9124,0xbfbd8be1
	.int  0x3fff0000,0xe0ccdeec,0x2a94e111,0x3fbacb12
	.int  0x3fff0000,0xe33f8972,0xbe8a5a51,0x3fbb9bfe
	.int  0x3fff0000,0xe5b906e7,0x7c8348a8,0x3fbcf2f4
	.int  0x3fff0000,0xe8396a50,0x3c4bdc68,0x3fbef22f
	.int  0x3fff0000,0xeac0c6e7,0xdd24392f,0xbfbdbf4a
	.int  0x3fff0000,0xed4f301e,0xd9942b84,0x3fbec01a
	.int  0x3fff0000,0xefe4b99b,0xdcdaf5cb,0x3fbe8cac
	.int  0x3fff0000,0xf281773c,0x59ffb13a,0xbfbcbb3f
	.int  0x3fff0000,0xf5257d15,0x2486cc2c,0x3fbef73a
	.int  0x3fff0000,0xf7d0df73,0x0ad13bb9,0xbfb8b795
	.int  0x3fff0000,0xfa83b2db,0x722a033a,0x3fbef84b
	.int  0x3fff0000,0xfd3e0c0c,0xf486c175,0xbfbef581

#define n l_scr1

#define x fp_scr1
#define xdcare x+2
#define xfrac x+4

#define adjfact fp_scr2

#define fact1 fp_scr3
#define fact1hi fact1+4
#define fact1low fact1+8

#define fact2 fp_scr4
#define fact2hi fact2+4
#define fact2low fact2+8

	
	
	

	.globl	stwotoxd
stwotoxd:
//--ENTRY POINT FOR 2**(X) FOR DENORMALIZED ARGUMENT

	fmovel		d1,fpcr		// set user's rounding mode/precision
	fmoves		#0b3f800000,fp0  // return 1 + x
	movel		a0@,d0
	orl		#0x00800001,d0
	fadds		d0,fp0
	bra		t_frcinx

	.globl	stwotox
stwotox:
//--ENTRY POINT FOR 2**(X), HERE X IS FINITE, NON-ZERO, AND NOT NAN'S
	fmovemx	a0@,fp0-fp0	// load input, do not set cc's

	movel		a0@,d0
	movew		a0@(4),d0
	fmovex		fp0,a6@(x)
	andil		#0x7fffffff,d0

	cmpil		#0x3fb98000,d0		// |x| >= 2**(-70)?
	bge		twook1
	bra		expbors

twook1:
	cmpil		#0x400d80c0,d0		// |x| > 16480?
	ble		twomain
	bra		expbors
	

twomain:
//--USUAL CASE, 2^(-70) <= |X| <= 16480

	fmovex		fp0,fp1
	fmuls		#0b42800000,fp1  // 64 * x
	
	fmovel		fp1,a6@(n)		// n = round-to-int(64 x)
	movel		d2,sp@-
	lea		exptbl,a1 	// load address of table of 2^(j/64)
	fmovel		a6@(n),fp1		// n --> floating fmt
	movel		a6@(n),d0
	movel		d0,d2
	andil		#0x3f,d0		// d0 is j
	asll		#4,d0		// displacement for 2^(j/64)
	addal		d0,a1		// address for 2^(j/64)
	asrl		#6,d2		// d2 is l, n = 64l + j
	movel		d2,d0
	asrl		#1,d0		// d0 is m
	subl		d0,d2		// d2 is m', n = 64(m+m') + j
	addil		#0x3fff,d2
	movew		d2,a6@(adjfact) 	// adjfact is 2^(m')
	movel		sp@+,d2
//--SUMMARY: a1 IS ADDRESS FOR THE LEADING PORTION OF 2^(J/64),
//--D0 IS M WHERE N = 64(M+M') + J. NOTE THAT |M| <= 16140 BY DESIGN.
//--ADJFACT = 2^(M').
//--REGISTERS SAVED SO FAR ARE (IN ORDER) FPCR, D0, FP1, a1, AND FP2.

	fmuls		#0b3c800000,fp1  // (1/64)*n
	movel		a1@+,a6@(fact1)
	movel		a1@+,a6@(fact1hi)
	movel		a1@+,a6@(fact1low)
	movew		a1@+,a6@(fact2)
	clrw		a6@(fact2+2)

	fsubx		fp1,fp0	 	// x - (1/64)*int(64 x)

	movew		a1@+,a6@(fact2hi)
	clrw		a6@(fact2hi+2)
	clrl		a6@(fact2low)
	addw		d0,a6@(fact1)
	
	fmulx		log2,fp0	// fp0 is r
	addw		d0,a6@(fact2)

	bra		expr

expbors:
//--FPCR, D0 SAVED
	cmpil		#0x3fff8000,d0
	bgt		expbig

expsm:
//--|X| IS SMALL, RETURN 1 + X

	fmovel		d1,fpcr		//restore users exceptions
	fadds		#0b3f800000,fp0  // return 1 + x

	bra		t_frcinx

expbig:
//--|X| IS LARGE, GENERATE OVERFLOW IF X > 0; ELSE GENERATE UNDERFLOW
//--REGISTERS SAVE SO FAR ARE FPCR AND  D0
	movel		a6@(x),d0
	cmpil		#0,d0
	blt		expneg

	bclr		#7,a0@		//t_ovfl expects positive value
	bra		t_ovfl

expneg:
	bclr		#7,a0@		//t_unfl expects positive value
	bra		t_unfl

	.globl	stentoxd
stentoxd:
//--ENTRY POINT FOR 10**(X) FOR DENORMALIZED ARGUMENT

	fmovel		d1,fpcr		// set user's rounding mode/precision
	fmoves		#0b3f800000,fp0  // return 1 + x
	movel		a0@,d0
	orl		#0x00800001,d0
	fadds		d0,fp0
	bra		t_frcinx

	.globl	stentox
stentox:
//--ENTRY POINT FOR 10**(X), HERE X IS FINITE, NON-ZERO, AND NOT NAN'S
	fmovemx	a0@,fp0-fp0	// load input, do not set cc's

	movel		a0@,d0
	movew		a0@(4),d0
	fmovex		fp0,a6@(x)
	andil		#0x7fffffff,d0

	cmpil		#0x3fb98000,d0		// |x| >= 2**(-70)?
	bge		tenok1
	bra		expbors

tenok1:
	cmpil		#0x400b9b07,d0		// |x| <= 16480*log2/log10 ?
	ble		tenmain
	bra		expbors

tenmain:
//--USUAL CASE, 2^(-70) <= |X| <= 16480 LOG 2 / LOG 10

	fmovex		fp0,fp1
	fmuld		l2ten64,fp1	// x*64*log10/log2
	
	fmovel		fp1,a6@(n)		// n=int(x*64*log10/log2)
	movel		d2,sp@-
	lea		exptbl,a1 	// load address of table of 2^(j/64)
	fmovel		a6@(n),fp1		// n --> floating fmt
	movel		a6@(n),d0
	movel		d0,d2
	andil		#0x3f,d0		// d0 is j
	asll		#4,d0		// displacement for 2^(j/64)
	addal		d0,a1		// address for 2^(j/64)
	asrl		#6,d2		// d2 is l, n = 64l + j
	movel		d2,d0
	asrl		#1,d0		// d0 is m
	subl		d0,d2		// d2 is m', n = 64(m+m') + j
	addil		#0x3fff,d2
	movew		d2,a6@(adjfact) 	// adjfact is 2^(m')
	movel		sp@+,d2

//--SUMMARY: a1 IS ADDRESS FOR THE LEADING PORTION OF 2^(J/64),
//--D0 IS M WHERE N = 64(M+M') + J. NOTE THAT |M| <= 16140 BY DESIGN.
//--ADJFACT = 2^(M').
//--REGISTERS SAVED SO FAR ARE (IN ORDER) FPCR, D0, FP1, a1, AND FP2.

	fmovex		fp1,fp2

	fmuld		l10two1,fp1	// n*(log2/64log10)_lead
	movel		a1@+,a6@(fact1)

	fmulx		l10two2,fp2	// n*(log2/64log10)_trail

	movel		a1@+,a6@(fact1hi)
	movel		a1@+,a6@(fact1low)
	fsubx		fp1,fp0		// x - n l_lead
	movew		a1@+,a6@(fact2)

	fsubx		fp2,fp0		// x - n l_trail

	clrw		a6@(fact2+2)
	movew		a1@+,a6@(fact2hi)
	clrw		a6@(fact2hi+2)
	clrl		a6@(fact2low)

	fmulx		log10,fp0	// fp0 is r
	
	addw		d0,a6@(fact1)
	addw		d0,a6@(fact2)

expr:
//--FPCR, FP2, FP3 ARE SAVED IN ORDER AS SHOWN.
//--ADJFACT CONTAINS 2**(M'), FACT1 + FACT2 = 2**(M) * 2**(J/64).
//--FP0 IS R. THE FOLLOWING CODE COMPUTES
//--	2**(M'+M) * 2**(J/64) * EXP(R)

	fmovex		fp0,fp1
	fmulx		fp1,fp1		// fp1 is s = r*r

	fmoved		expa5,fp2	// fp2 is a5
	fmoved		expa4,fp3	// fp3 is a4

	fmulx		fp1,fp2		// fp2 is s*a5
	fmulx		fp1,fp3		// fp3 is s*a4

	faddd		expa3,fp2	// fp2 is a3+s*a5
	faddd		expa2,fp3	// fp3 is a2+s*a4

	fmulx		fp1,fp2		// fp2 is s*(a3+s*a5)
	fmulx		fp1,fp3		// fp3 is s*(a2+s*a4)

	faddd		expa1,fp2	// fp2 is a1+s*(a3+s*a5)
	fmulx		fp0,fp3		// fp3 is r*s*(a2+s*a4)

	fmulx		fp1,fp2		// fp2 is s*(a1+s*(a3+s*a5))
	faddx		fp3,fp0		// fp0 is r+r*s*(a2+s*a4)
	
	faddx		fp2,fp0		// fp0 is exp(r) - 1
	

//--FINAL RECONSTRUCTION PROCESS
//--EXP(X) = 2^M*2^(J/64) + 2^M*2^(J/64)*(EXP(R)-1)  -  (1 OR 0)

	fmulx		a6@(fact1),fp0
	faddx		a6@(fact2),fp0
	faddx		a6@(fact1),fp0

	fmovel		d1,fpcr		//restore users exceptions
	clrw		a6@(adjfact+2)
	movel		#0x80000000,a6@(adjfact+4)
	clrl		a6@(adjfact+8)
	fmulx		a6@(adjfact),fp0	// final adjustment

	bra		t_frcinx

	
