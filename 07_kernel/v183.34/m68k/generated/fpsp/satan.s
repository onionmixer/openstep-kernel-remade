//
//	satan.sa 3.3 12/19/90
//
//	The entry point satan computes the arctagent of an
//	input value. satand does the same except the input value is a
//	denormalized number.
//
//	Input: Double-extended value in memory location pointed to by address
//		register a0.
//
//	Output:	Arctan(X) returned in floating-point register Fp0.
//
//	Accuracy and Monotonicity: The returned result is within 2 ulps in
//		64 significant bit, i.e. within 0.5001 ulp to 53 bits if the
//		result is subsequently rounded to double precision. The
//		result is provably monotonic in double precision.
//
//	Speed: The program satan takes approximately 160 cycles for input
//		argument X such that 1/16 < |X| < 16. For the other arguments,
//		the program will run no worse than 10% slower.
//
//	Algorithm:
//	Step 1. If |X| >= 16 or |X| < 1/16, go to Step 5.
//
//	Step 2. Let X = sgn * 2**k * 1.xxxxxxxx...x. Note that k = -4, -3,..., or 3.
//		Define F = sgn * 2**k * 1.xxxx1, i.e. the first 5 significant bits
//		of X with a bit-1 attached at the 6-th bit position. Define u
//		to be u = (X-F) / (1 + X*F).
//
//	Step 3. Approximate arctan(u) by a polynomial poly.
//
//	Step 4. Return arctan(F) + poly, arctan(F) is fetched from a table of values
//		calculated beforehand. Exit.
//
//	Step 5. If |X| >= 16, go to Step 7.
//
//	Step 6. Approximate arctan(X) by an odd polynomial in X. Exit.
//
//	Step 7. Define X' = -1/X. Approximate arctan(X') by an odd polynomial in X'.
//		Arctan(X) = sign(X)*Pi/2 + arctan(X'). Exit.
//

//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text

	
#include "fpsp.h"
	
bounds1: 	.int 0x3ffb8000,0x4002ffff

one: 	.int 0x3f800000

	.int 0x00000000

atana3: 	.int 0xbff6687e,0x314987d8
atana2: 	.int 0x4002ac69,0x34a26db3

atana1: 	.int 0xbfc2476f,0x4e1da28e
atanb6: 	.int 0x3fb34444,0x7f876989

atanb5: 	.int 0xbfb744ee,0x7faf45db
atanb4: 	.int 0x3fbc71c6,0x46940220

atanb3: 	.int 0xbfc24924,0x921872f9
atanb2: 	.int 0x3fc99999,0x99998fa9

atanb1: 	.int 0xbfd55555,0x55555555
atanc5: 	.int 0xbfb70bf3,0x98539e6a

atanc4: 	.int 0x3fbc7187,0x962d1d7d
atanc3: 	.int 0xbfc24924,0x827107b8

atanc2: 	.int 0x3fc99999,0x9996263e
atanc1: 	.int 0xbfd55555,0x55555536

ppiby2: 	.int 0x3fff0000,0xc90fdaa2,0x2168c235,0x00000000
npiby2: 	.int 0xbfff0000,0xc90fdaa2,0x2168c235,0x00000000
ptiny: 	.int 0x00010000,0x80000000,0x00000000,0x00000000
ntiny: 	.int 0x80010000,0x80000000,0x00000000,0x00000000

atantbl:
	.int	0x3ffb0000,0x83d152c5,0x060b7a51,0x00000000
	.int	0x3ffb0000,0x8bc85445,0x65498b8b,0x00000000
	.int	0x3ffb0000,0x93be4060,0x17626b0d,0x00000000
	.int	0x3ffb0000,0x9bb3078d,0x35aec202,0x00000000
	.int	0x3ffb0000,0xa3a69a52,0x5ddce7de,0x00000000
	.int	0x3ffb0000,0xab98e943,0x62765619,0x00000000
	.int	0x3ffb0000,0xb389e502,0xf9c59862,0x00000000
	.int	0x3ffb0000,0xbb797e43,0x6b09e6fb,0x00000000
	.int	0x3ffb0000,0xc367a5c7,0x39e5f446,0x00000000
	.int	0x3ffb0000,0xcb544c61,0xcff7d5c6,0x00000000
	.int	0x3ffb0000,0xd33f62f8,0x2488533e,0x00000000
	.int	0x3ffb0000,0xdb28da81,0x62404c77,0x00000000
	.int	0x3ffb0000,0xe310a407,0x8ad34f18,0x00000000
	.int	0x3ffb0000,0xeaf6b0a8,0x188ee1eb,0x00000000
	.int	0x3ffb0000,0xf2daf194,0x9dbe79d5,0x00000000
	.int	0x3ffb0000,0xfabd5813,0x61d47e3e,0x00000000
	.int	0x3ffc0000,0x8346ac21,0x0959ecc4,0x00000000
	.int	0x3ffc0000,0x8b232a08,0x304282d8,0x00000000
	.int	0x3ffc0000,0x92fb70b8,0xd29ae2f9,0x00000000
	.int	0x3ffc0000,0x9acf476f,0x5ccd1cb4,0x00000000
	.int	0x3ffc0000,0xa29e7630,0x4954f23f,0x00000000
	.int	0x3ffc0000,0xaa68c5d0,0x8ab85230,0x00000000
	.int	0x3ffc0000,0xb22dfffd,0x9d539f83,0x00000000
	.int	0x3ffc0000,0xb9edef45,0x3e900ea5,0x00000000
	.int	0x3ffc0000,0xc1a85f1c,0xc75e3ea5,0x00000000
	.int	0x3ffc0000,0xc95d1be8,0x28138de6,0x00000000
	.int	0x3ffc0000,0xd10bf300,0x840d2de4,0x00000000
	.int	0x3ffc0000,0xd8b4b2ba,0x6bc05e7a,0x00000000
	.int	0x3ffc0000,0xe0572a6b,0xb42335f6,0x00000000
	.int	0x3ffc0000,0xe7f32a70,0xea9caa8f,0x00000000
	.int	0x3ffc0000,0xef888432,0x64ecefaa,0x00000000
	.int	0x3ffc0000,0xf7170a28,0xecc06666,0x00000000
	.int	0x3ffd0000,0x812fd288,0x332dad32,0x00000000
	.int	0x3ffd0000,0x88a8d1b1,0x218e4d64,0x00000000
	.int	0x3ffd0000,0x9012ab3f,0x23e4aee8,0x00000000
	.int	0x3ffd0000,0x976cc3d4,0x11e7f1b9,0x00000000
	.int	0x3ffd0000,0x9eb68949,0x3889a227,0x00000000
	.int	0x3ffd0000,0xa5ef72c3,0x4487361b,0x00000000
	.int	0x3ffd0000,0xad1700ba,0xf07a7227,0x00000000
	.int	0x3ffd0000,0xb42cbcfa,0xfd37efb7,0x00000000
	.int	0x3ffd0000,0xbb303a94,0x0ba80f89,0x00000000
	.int	0x3ffd0000,0xc22115c6,0xfcaebbaf,0x00000000
	.int	0x3ffd0000,0xc8fef3e6,0x86331221,0x00000000
	.int	0x3ffd0000,0xcfc98330,0xb4000c70,0x00000000
	.int	0x3ffd0000,0xd6807aa1,0x102c5bf9,0x00000000
	.int	0x3ffd0000,0xdd2399bc,0x31252aa3,0x00000000
	.int	0x3ffd0000,0xe3b2a855,0x6b8fc517,0x00000000
	.int	0x3ffd0000,0xea2d764f,0x64315989,0x00000000
	.int	0x3ffd0000,0xf3bf5bf8,0xbad1a21d,0x00000000
	.int	0x3ffe0000,0x801ce39e,0x0d205c9a,0x00000000
	.int	0x3ffe0000,0x8630a2da,0xda1ed066,0x00000000
	.int	0x3ffe0000,0x8c1ad445,0xf3e09b8c,0x00000000
	.int	0x3ffe0000,0x91db8f16,0x64f350e2,0x00000000
	.int	0x3ffe0000,0x97731420,0x365e538c,0x00000000
	.int	0x3ffe0000,0x9ce1c8e6,0xa0b8cdba,0x00000000
	.int	0x3ffe0000,0xa22832db,0xcadaae09,0x00000000
	.int	0x3ffe0000,0xa746f2dd,0xb7602294,0x00000000
	.int	0x3ffe0000,0xac3ec0fb,0x997dd6a2,0x00000000
	.int	0x3ffe0000,0xb110688a,0xebdc6f6a,0x00000000
	.int	0x3ffe0000,0xb5bcc490,0x59ecc4b0,0x00000000
	.int	0x3ffe0000,0xba44bc7d,0xd470782f,0x00000000
	.int	0x3ffe0000,0xbea94144,0xfd049aac,0x00000000
	.int	0x3ffe0000,0xc2eb4abb,0x661628b6,0x00000000
	.int	0x3ffe0000,0xc70bd54c,0xe602ee14,0x00000000
	.int	0x3ffe0000,0xcd000549,0xadec7159,0x00000000
	.int	0x3ffe0000,0xd48457d2,0xd8ea4ea3,0x00000000
	.int	0x3ffe0000,0xdb948da7,0x12dece3b,0x00000000
	.int	0x3ffe0000,0xe23855f9,0x69e8096a,0x00000000
	.int	0x3ffe0000,0xe8771129,0xc4353259,0x00000000
	.int	0x3ffe0000,0xee57c16e,0x0d379c0d,0x00000000
	.int	0x3ffe0000,0xf3e10211,0xa87c3779,0x00000000
	.int	0x3ffe0000,0xf919039d,0x758b8d41,0x00000000
	.int	0x3ffe0000,0xfe058b8f,0x64935fb3,0x00000000
	.int	0x3fff0000,0x8155fb49,0x7b685d04,0x00000000
	.int	0x3fff0000,0x83889e35,0x49d108e1,0x00000000
	.int	0x3fff0000,0x859cfa76,0x511d724b,0x00000000
	.int	0x3fff0000,0x87952ecf,0xff8131e7,0x00000000
	.int	0x3fff0000,0x89732fd1,0x9557641b,0x00000000
	.int	0x3fff0000,0x8b38cad1,0x01932a35,0x00000000
	.int	0x3fff0000,0x8ce7a8d8,0x301ee6b5,0x00000000
	.int	0x3fff0000,0x8f46a39e,0x2eae5281,0x00000000
	.int	0x3fff0000,0x922da7d7,0x91888487,0x00000000
	.int	0x3fff0000,0x94d19fcb,0xdedf5241,0x00000000
	.int	0x3fff0000,0x973ab944,0x19d2a08b,0x00000000
	.int	0x3fff0000,0x996ff00e,0x08e10b96,0x00000000
	.int	0x3fff0000,0x9b773f95,0x12321da7,0x00000000
	.int	0x3fff0000,0x9d55cc32,0x0f935624,0x00000000
	.int	0x3fff0000,0x9f100575,0x006cc571,0x00000000
	.int	0x3fff0000,0xa0a9c290,0xd97cc06c,0x00000000
	.int	0x3fff0000,0xa22659eb,0xebc0630a,0x00000000
	.int	0x3fff0000,0xa388b4af,0xf6ef0ec9,0x00000000
	.int	0x3fff0000,0xa4d35f10,0x61d292c4,0x00000000
	.int	0x3fff0000,0xa60895dc,0xfbe3187e,0x00000000
	.int	0x3fff0000,0xa72a51dc,0x7367beac,0x00000000
	.int	0x3fff0000,0xa83a5153,0x0956168f,0x00000000
	.int	0x3fff0000,0xa93a2007,0x7539546e,0x00000000
	.int	0x3fff0000,0xaa9e7245,0x023b2605,0x00000000
	.int	0x3fff0000,0xac4c84ba,0x6fe4d58f,0x00000000
	.int	0x3fff0000,0xadce4a4a,0x606b9712,0x00000000
	.int	0x3fff0000,0xaf2a2dcd,0x8d263c9c,0x00000000
	.int	0x3fff0000,0xb0656f81,0xf22265c7,0x00000000
	.int	0x3fff0000,0xb1846515,0x0f71496a,0x00000000
	.int	0x3fff0000,0xb28aaa15,0x6f9ada35,0x00000000
	.int	0x3fff0000,0xb37b44ff,0x3766b895,0x00000000
	.int	0x3fff0000,0xb458c3dc,0xe9630433,0x00000000
	.int	0x3fff0000,0xb525529d,0x562246bd,0x00000000
	.int	0x3fff0000,0xb5e2cca9,0x5f9d88cc,0x00000000
	.int	0x3fff0000,0xb692cada,0x7aca1ada,0x00000000
	.int	0x3fff0000,0xb736aea7,0xa6925838,0x00000000
	.int	0x3fff0000,0xb7cfab28,0x7e9f7b36,0x00000000
	.int	0x3fff0000,0xb85ecc66,0xcb219835,0x00000000
	.int	0x3fff0000,0xb8e4fd5a,0x20a593da,0x00000000
	.int	0x3fff0000,0xb99f41f6,0x4aff9bb5,0x00000000
	.int	0x3fff0000,0xba7f1e17,0x842bbe7b,0x00000000
	.int	0x3fff0000,0xbb471285,0x7637e17d,0x00000000
	.int	0x3fff0000,0xbbfabe8a,0x4788df6f,0x00000000
	.int	0x3fff0000,0xbc9d0fad,0x2b689d79,0x00000000
	.int	0x3fff0000,0xbd306a39,0x471ecd86,0x00000000
	.int	0x3fff0000,0xbdb6c731,0x856af18a,0x00000000
	.int	0x3fff0000,0xbe31cac5,0x02e80d70,0x00000000
	.int	0x3fff0000,0xbea2d55c,0xe33194e2,0x00000000
	.int	0x3fff0000,0xbf0b10b7,0xc03128f0,0x00000000
	.int	0x3fff0000,0xbf6b7a18,0xdacb778d,0x00000000
	.int	0x3fff0000,0xbfc4ea46,0x63fa18f6,0x00000000
	.int	0x3fff0000,0xc0181bde,0x8b89a454,0x00000000
	.int	0x3fff0000,0xc065b066,0xcfbf6439,0x00000000
	.int	0x3fff0000,0xc0ae345f,0x56340ae6,0x00000000
	.int	0x3fff0000,0xc0f22291,0x9cb9e6a7,0x00000000

#define x fp_scr1
#define xdcare x+2
#define xfrac x+4
#define xfraclo x+8

#define atanf fp_scr2
#define atanfhi atanf+4
#define atanflo atanf+8


	
	

	.globl	satand
satand:
//--ENTRY POINT FOR ATAN(X) FOR DENORMALIZED ARGUMENT

	bra		t_extdnrm

	.globl	satan
satan:
//--ENTRY POINT FOR ATAN(X), HERE X IS FINITE, NON-ZERO, AND NOT NAN'S

	fmovex		a0@,fp0	// load input

	movel		a0@,d0
	movew		a0@(4),d0
	fmovex		fp0,a6@(x)
	andil		#0x7fffffff,d0

	cmpil		#0x3ffb8000,d0		// |x| >= 1/16?
	bge		atanok1
	bra		atansm

atanok1:
	cmpil		#0x4002ffff,d0		// |x| < 16 ?
	ble		atanmain
	bra		atanbig


//--THE MOST LIKELY CASE, |X| IN [1/16, 16). WE USE TABLE TECHNIQUE
//--THE IDEA IS ATAN(X) = ATAN(F) + ATAN( [X-F] / [1+XF] ).
//--SO IF F IS CHOSEN TO BE CLOSE TO X AND ATAN(F) IS STORED IN
//--A TABLE, ALL WE NEED IS TO APPROXIMATE ATAN(U) WHERE
//--U = (X-F)/(1+XF) IS SMALL (REMEMBER F IS CLOSE TO X). IT IS
//--TRUE THAT A DIVIDE IS NOW NEEDED, BUT THE APPROXIMATION FOR
//--ATAN(U) IS A VERY SHORT POLYNOMIAL AND THE INDEXING TO
//--FETCH F AND SAVING OF REGISTERS CAN BE ALL HIDED UNDER THE
//--DIVIDE. IN THE END THIS METHOD IS MUCH FASTER THAN A TRADITIONAL
//--ONE. NOTE ALSO THAT THE TRADITIONAL SCHEME THAT APPROXIMATE
//--ATAN(X) DIRECTLY WILL NEED TO USE A RATIONAL APPROXIMATION
//--(DIVISION NEEDED) ANYWAY BECAUSE A POLYNOMIAL APPROXIMATION
//--WILL INVOLVE A VERY LONG POLYNOMIAL.

//--NOW WE SEE X AS +-2^K * 1.BBBBBBB....B <- 1. + 63 BITS
//--WE CHOSE F TO BE +-2^K * 1.BBBB1
//--THAT IS IT MATCHES THE EXPONENT AND FIRST 5 BITS OF X, THE
//--SIXTH BITS IS SET TO BE 1. SINCE K = -4, -3, ..., 3, THERE
//--ARE ONLY 8 TIMES 16 = 2^7 = 128 |F|'S. SINCE ATAN(-|F|) IS
//-- -ATAN(|F|), WE NEED TO STORE ONLY ATAN(|F|).

atanmain:

	movew		#0x0000,a6@(xdcare)	// clean up x just in case
	andil		#0xf8000000,a6@(xfrac)	// first 5 bits
	oril		#0x04000000,a6@(xfrac)	// set 6-th bit to 1
	movel		#0x00000000,a6@(xfraclo)	// location of x is now f

	fmovex		fp0,fp1			// fp1 is x
	fmulx		a6@(x),fp1		// fp1 is x*f, note that x*f > 0
	fsubx		a6@(x),fp0		// fp0 is x-f
	fadds		#0b3f800000,fp1		// fp1 is 1 + x*f
	fdivx		fp1,fp0			// fp0 is u = (x-f)/(1+x*f)

//--WHILE THE DIVISION IS TAKING ITS TIME, WE FETCH ATAN(|F|)
//--CREATE ATAN(F) AND STORE IT IN ATANF, AND
//--SAVE REGISTERS FP2.

	movel		d2,a7@-	// save d2 temporarily
	movel		d0,d2		// the expo and 16 bits of x
	andil		#0x00007800,d0	// 4 varying bits of f's fraction
	andil		#0x7fff0000,d2	// exponent of f
	subil		#0x3ffb0000,d2	// k+4
	asrl		#1,d2
	addl		d2,d0		// the 7 bits identifying f
	asrl		#7,d0		// index into tbl of atan(|f|)
	lea		atantbl,a1
	addal		d0,a1		// address of atan(|f|)
	movel		a1@+,a6@(atanf)
	movel		a1@+,a6@(atanfhi)
	movel		a1@+,a6@(atanflo)	// atanf is now atan(|f|)
	movel		a6@(x),d0		// load sign and expo again
	andil		#0x80000000,d0	// sign(f)
	orl		d0,a6@(atanf)	// atanf is now sign(f)*atan(|f|)
	movel		a7@+,d2	// restore d2

//--THAT'S ALL I HAVE TO DO FOR NOW,
//--BUT ALAS, THE DIVIDE IS STILL CRANKING!

//--U IN FP0, WE ARE NOW READY TO COMPUTE ATAN(U) AS
//--U + A1*U*V*(A2 + V*(A3 + V)), V = U*U
//--THE POLYNOMIAL MAY LOOK STRANGE, BUT IS NEVERTHELESS CORRECT.
//--THE NATURAL FORM IS U + U*V*(A1 + V*(A2 + V*A3))
//--WHAT WE HAVE HERE IS MERELY	A1 = A3, A2 = A1/A3, A3 = A2/A3.
//--THE REASON FOR THIS REARRANGEMENT IS TO MAKE THE INDEPENDENT
//--PARTS A1*U*V AND (A2 + ... STUFF) MORE LOAD-BALANCED

	
	fmovex		fp0,fp1
	fmulx		fp1,fp1
	fmoved		atana3,fp2
	faddx		fp1,fp2		// a3+v
	fmulx		fp1,fp2		// v*(a3+v)
	fmulx		fp0,fp1		// u*v
	faddd		atana2,fp2	// a2+v*(a3+v)
	fmuld		atana1,fp1	// a1*u*v
	fmulx		fp2,fp1		// a1*u*v*(a2+v*(a3+v))
	
	faddx		fp1,fp0		// atan(u), fp1 released
	fmovel		d1,fpcr		//restore users exceptions
	faddx		a6@(atanf),fp0	// atan(x)
	bra		t_frcinx

atanbors:
//--|X| IS IN d0 IN COMPACT FORM. FP1, d0 SAVED.
//--FP0 IS X AND |X| <= 1/16 OR |X| >= 16.
	cmpil		#0x3fff8000,d0
	bgt		atanbig	// ie |x| >= 16

atansm:
//--|X| <= 1/16
//--IF |X| < 2^(-40), RETURN X AS ANSWER. OTHERWISE, APPROXIMATE
//--ATAN(X) BY X + X*Y*(B1+Y*(B2+Y*(B3+Y*(B4+Y*(B5+Y*B6)))))
//--WHICH IS X + X*Y*( [B1+Z*(B3+Z*B5)] + [Y*(B2+Z*(B4+Z*B6)] )
//--WHERE Y = X*X, AND Z = Y*Y.

	cmpil		#0x3fd78000,d0
	blt		atantiny
//--COMPUTE POLYNOMIAL
	fmulx		fp0,fp0	// fp0 is y = x*x

	
	movew		#0x0000,a6@(xdcare)

	fmovex		fp0,fp1
	fmulx		fp1,fp1		// fp1 is z = y*y

	fmoved		atanb6,fp2
	fmoved		atanb5,fp3

	fmulx		fp1,fp2		// z*b6
	fmulx		fp1,fp3		// z*b5

	faddd		atanb4,fp2	// b4+z*b6
	faddd		atanb3,fp3	// b3+z*b5

	fmulx		fp1,fp2		// z*(b4+z*b6)
	fmulx		fp3,fp1		// z*(b3+z*b5)

	faddd		atanb2,fp2	// b2+z*(b4+z*b6)
	faddd		atanb1,fp1	// b1+z*(b3+z*b5)

	fmulx		fp0,fp2		// y*(b2+z*(b4+z*b6))
	fmulx		a6@(x),fp0		// x*y

	faddx		fp2,fp1		// [b1+z*(b3+z*b5)]+[y*(b2+z*(b4+z*b6))]
	

	fmulx		fp1,fp0	// x*y*([b1+z*(b3+z*b5)]+[y*(b2+z*(b4+z*b6))])

	fmovel		d1,fpcr		//restore users exceptions
	faddx		a6@(x),fp0

	bra		t_frcinx

atantiny:
//--|X| < 2^(-40), ATAN(X) = X
	movew		#0x0000,a6@(xdcare)

	fmovel		d1,fpcr		//restore users exceptions
	fmovex		a6@(x),fp0	//last inst - possible exception set

	bra		t_frcinx

atanbig:
//--IF |X| > 2^(100), RETURN	SIGN(X)*(PI/2 - TINY). OTHERWISE,
//--RETURN SIGN(X)*PI/2 + ATAN(-1/X).
	cmpil		#0x40638000,d0
	bgt		atanhuge

//--APPROXIMATE ATAN(-1/X) BY
//--X'+X'*Y*(C1+Y*(C2+Y*(C3+Y*(C4+Y*C5)))), X' = -1/X, Y = X'*X'
//--THIS CAN BE RE-WRITTEN AS
//--X'+X'*Y*( [C1+Z*(C3+Z*C5)] + [Y*(C2+Z*C4)] ), Z = Y*Y.

	fmoves		#0bbf800000,fp1	// load -1
	fdivx		fp0,fp1		// fp1 is -1/x

	
//--DIVIDE IS STILL CRANKING

	fmovex		fp1,fp0		// fp0 is x'
	fmulx		fp0,fp0		// fp0 is y = x'*x'
	fmovex		fp1,a6@(x)		// x is really x'

	fmovex		fp0,fp1
	fmulx		fp1,fp1		// fp1 is z = y*y

	fmoved		atanc5,fp3
	fmoved		atanc4,fp2

	fmulx		fp1,fp3		// z*c5
	fmulx		fp1,fp2		// z*b4

	faddd		atanc3,fp3	// c3+z*c5
	faddd		atanc2,fp2	// c2+z*c4

	fmulx		fp3,fp1		// z*(c3+z*c5), fp3 released
	fmulx		fp0,fp2		// y*(c2+z*c4)

	faddd		atanc1,fp1	// c1+z*(c3+z*c5)
	fmulx		a6@(x),fp0		// x'*y

	faddx		fp2,fp1		// [y*(c2+z*c4)]+[c1+z*(c3+z*c5)]
	

	fmulx		fp1,fp0		// x'*y*([b1+z*(b3+z*b5)]
//					...	+[Y*(B2+Z*(B4+Z*B6))])
	faddx		a6@(x),fp0

	fmovel		d1,fpcr		//restore users exceptions
	
	btst		#7,a0@
	beq		pos_big

neg_big:
	faddx		npiby2,fp0
	bra		t_frcinx

pos_big:
	faddx		ppiby2,fp0
	bra		t_frcinx

atanhuge:
//--RETURN SIGN(X)*(PIBY2 - TINY) = SIGN(X)*PIBY2 - SIGN(X)*TINY
	btst		#7,a0@
	beq		pos_huge

neg_huge:
	fmovex		npiby2,fp0
	fmovel		d1,fpcr
	fsubx		ntiny,fp0
	bra		t_frcinx

pos_huge:
	fmovex		ppiby2,fp0
	fmovel		d1,fpcr
	fsubx		ptiny,fp0
	bra		t_frcinx
	
	
