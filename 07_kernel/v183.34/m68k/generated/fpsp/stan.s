//
//	stan.sa 3.3 7/29/91
//
//	The entry point stan computes the tangent of
//	an input argument;
//	stand does the same except for denormalized input.
//
//	Input: Double-extended number X in location pointed to
//		by address register a0.
//
//	Output: The value tan(X) returned in floating-point register Fp0.
//
//	Accuracy and Monotonicity: The returned result is within 3 ulp in
//		64 significant bit, i.e. within 0.5001 ulp to 53 bits if the
//		result is subsequently rounded to double precision. The
//		result is provably monotonic in double precision.
//
//	Speed: The program sTAN takes approximately 170 cycles for
//		input argument X such that |X| < 15Pi, which is the the usual
//		situation.
//
//	Algorithm:
//
//	1. If |X| >= 15Pi or |X| < 2**(-40), go to 6.
//
//	2. Decompose X as X = N(Pi/2) + r where |r| <= Pi/4. Let
//		k = N mod 2, so in particular, k = 0 or 1.
//
//	3. If k is odd, go to 5.
//
//	4. (k is even) Tan(X) = tan(r) and tan(r) is approximated by a
//		rational function U/V where
//		U = r + r*s*(P1 + s*(P2 + s*P3)), and
//		V = 1 + s*(Q1 + s*(Q2 + s*(Q3 + s*Q4))),  s = r*r.
//		Exit.
//
//	4. (k is odd) Tan(X) = -cot(r). Since tan(r) is approximated by a
//		rational function U/V where
//		U = r + r*s*(P1 + s*(P2 + s*P3)), and
//		V = 1 + s*(Q1 + s*(Q2 + s*(Q3 + s*Q4))), s = r*r,
//		-Cot(r) = -V/U. Exit.
//
//	6. If |X| > 1, go to 8.
//
//	7. (|X|<2**(-40)) Tan(X) = X. Exit.
//
//	8. Overwrite X by X := X rem 2Pi. Now that |X| <= Pi, go back to 2.
//

//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text

	
#include "fpsp.h"

bounds1: 	.int 0x3fd78000,0x4004bc7e
twobypi: 	.int 0x3fe45f30,0x6dc9c883

tanq4: 	.int 0x3ea0b759,0xf50f8688
tanp3: 	.int 0xbef2baa5,0xa8924f04

tanq3: 	.int 0xbf346f59,0xb39ba65f,0x00000000,0x00000000

tanp2: 	.int 0x3ff60000,0xe073d3fc,0x199c4a00,0x00000000

tanq2: 	.int 0x3ff90000,0xd23cd684,0x15d95fa1,0x00000000

tanp1: 	.int 0xbffc0000,0x8895a6c5,0xfb423bca,0x00000000

tanq1: 	.int 0xbffd0000,0xeef57e0d,0xa84bc8ce,0x00000000

invtwopi:  .int 0x3ffc0000,0xa2f9836e,0x4e44152a,0x00000000

twopi1: 	.int 0x40010000,0xc90fdaa2,0x00000000,0x00000000
twopi2: 	.int 0x3fdf0000,0x85a308d4,0x00000000,0x00000000

//--N*PI/2, -32 <= N <= 32, IN A LEADING TERM IN EXT. AND TRAILING
//--TERM IN SGL. NOTE THAT PI IS 64-BIT LONG, THUS N*PI/2 IS AT
//--MOST 69 BITS LONG.
	.globl	pitbl
pitbl:
  .int  0xc0040000,0xc90fdaa2,0x2168c235,0x21800000
  .int  0xc0040000,0xc2c75bcd,0x105d7c23,0xa0d00000
  .int  0xc0040000,0xbc7edcf7,0xff523611,0xa1e80000
  .int  0xc0040000,0xb6365e22,0xee46f000,0x21480000
  .int  0xc0040000,0xafeddf4d,0xdd3ba9ee,0xa1200000
  .int  0xc0040000,0xa9a56078,0xcc3063dd,0x21fc0000
  .int  0xc0040000,0xa35ce1a3,0xbb251dcb,0x21100000
  .int  0xc0040000,0x9d1462ce,0xaa19d7b9,0xa1580000
  .int  0xc0040000,0x96cbe3f9,0x990e91a8,0x21e00000
  .int  0xc0040000,0x90836524,0x88034b96,0x20b00000
  .int  0xc0040000,0x8a3ae64f,0x76f80584,0xa1880000
  .int  0xc0040000,0x83f2677a,0x65ecbf73,0x21c40000
  .int  0xc0030000,0xfb53d14a,0xa9c2f2c2,0x20000000
  .int  0xc0030000,0xeec2d3a0,0x87ac669f,0x21380000
  .int  0xc0030000,0xe231d5f6,0x6595da7b,0xa1300000
  .int  0xc0030000,0xd5a0d84c,0x437f4e58,0x9fc00000
  .int  0xc0030000,0xc90fdaa2,0x2168c235,0x21000000
  .int  0xc0030000,0xbc7edcf7,0xff523611,0xa1680000
  .int  0xc0030000,0xafeddf4d,0xdd3ba9ee,0xa0a00000
  .int  0xc0030000,0xa35ce1a3,0xbb251dcb,0x20900000
  .int  0xc0030000,0x96cbe3f9,0x990e91a8,0x21600000
  .int  0xc0030000,0x8a3ae64f,0x76f80584,0xa1080000
  .int  0xc0020000,0xfb53d14a,0xa9c2f2c2,0x1f800000
  .int  0xc0020000,0xe231d5f6,0x6595da7b,0xa0b00000
  .int  0xc0020000,0xc90fdaa2,0x2168c235,0x20800000
  .int  0xc0020000,0xafeddf4d,0xdd3ba9ee,0xa0200000
  .int  0xc0020000,0x96cbe3f9,0x990e91a8,0x20e00000
  .int  0xc0010000,0xfb53d14a,0xa9c2f2c2,0x1f000000
  .int  0xc0010000,0xc90fdaa2,0x2168c235,0x20000000
  .int  0xc0010000,0x96cbe3f9,0x990e91a8,0x20600000
  .int  0xc0000000,0xc90fdaa2,0x2168c235,0x1f800000
  .int  0xbfff0000,0xc90fdaa2,0x2168c235,0x1f000000
  .int  0x00000000,0x00000000,0x00000000,0x00000000
  .int  0x3fff0000,0xc90fdaa2,0x2168c235,0x9f000000
  .int  0x40000000,0xc90fdaa2,0x2168c235,0x9f800000
  .int  0x40010000,0x96cbe3f9,0x990e91a8,0xa0600000
  .int  0x40010000,0xc90fdaa2,0x2168c235,0xa0000000
  .int  0x40010000,0xfb53d14a,0xa9c2f2c2,0x9f000000
  .int  0x40020000,0x96cbe3f9,0x990e91a8,0xa0e00000
  .int  0x40020000,0xafeddf4d,0xdd3ba9ee,0x20200000
  .int  0x40020000,0xc90fdaa2,0x2168c235,0xa0800000
  .int  0x40020000,0xe231d5f6,0x6595da7b,0x20b00000
  .int  0x40020000,0xfb53d14a,0xa9c2f2c2,0x9f800000
  .int  0x40030000,0x8a3ae64f,0x76f80584,0x21080000
  .int  0x40030000,0x96cbe3f9,0x990e91a8,0xa1600000
  .int  0x40030000,0xa35ce1a3,0xbb251dcb,0xa0900000
  .int  0x40030000,0xafeddf4d,0xdd3ba9ee,0x20a00000
  .int  0x40030000,0xbc7edcf7,0xff523611,0x21680000
  .int  0x40030000,0xc90fdaa2,0x2168c235,0xa1000000
  .int  0x40030000,0xd5a0d84c,0x437f4e58,0x1fc00000
  .int  0x40030000,0xe231d5f6,0x6595da7b,0x21300000
  .int  0x40030000,0xeec2d3a0,0x87ac669f,0xa1380000
  .int  0x40030000,0xfb53d14a,0xa9c2f2c2,0xa0000000
  .int  0x40040000,0x83f2677a,0x65ecbf73,0xa1c40000
  .int  0x40040000,0x8a3ae64f,0x76f80584,0x21880000
  .int  0x40040000,0x90836524,0x88034b96,0xa0b00000
  .int  0x40040000,0x96cbe3f9,0x990e91a8,0xa1e00000
  .int  0x40040000,0x9d1462ce,0xaa19d7b9,0x21580000
  .int  0x40040000,0xa35ce1a3,0xbb251dcb,0xa1100000
  .int  0x40040000,0xa9a56078,0xcc3063dd,0xa1fc0000
  .int  0x40040000,0xafeddf4d,0xdd3ba9ee,0x21200000
  .int  0x40040000,0xb6365e22,0xee46f000,0xa1480000
  .int  0x40040000,0xbc7edcf7,0xff523611,0x21e80000
  .int  0x40040000,0xc2c75bcd,0x105d7c23,0x20d00000
  .int  0x40040000,0xc90fdaa2,0x2168c235,0xa1800000

#define inarg fp_scr4

#define twoto63 l_scr1
#define endflag l_scr2
#define n l_scr3

	
	

	.globl	stand
stand:
//--TAN(X) = X FOR DENORMALIZED X

	bra		t_extdnrm

	.globl	stan
stan:
	fmovex		a0@,fp0	// load input

	movel		a0@,d0
	movew		a0@(4),d0
	andil		#0x7fffffff,d0

	cmpil		#0x3fd78000,d0		// |x| >= 2**(-40)?
	bge		tanok1
	bra		tansm
tanok1:
	cmpil		#0x4004bc7e,d0		// |x| < 15 pi?
	blt		tanmain
	bra		reducex


tanmain:
//--THIS IS THE USUAL CASE, |X| <= 15 PI.
//--THE ARGUMENT REDUCTION IS DONE BY TABLE LOOK UP.
	fmovex		fp0,fp1
	fmuld		twobypi,fp1	// x*2/pi

//--HIDE THE NEXT TWO INSTRUCTIONS
	lea		pitbl+0x200,a1 // table of n*pi/2, n = -32,// ,32

//--FP1 IS NOW READY
	fmovel		fp1,d0		// convert to integer

	asll		#4,d0
	addal		d0,a1		// address n*piby2 in y1, y2

	fsubx		a1@+,fp0	// x-y1
//--HIDE THE NEXT ONE

	fsubs		a1@,fp0	// fp0 is r = (x-y1)-y2

	rorl		#5,d0
	andil		#0x80000000,d0	// d0 was odd iff d0 < 0

tancont:

	cmpil		#0,d0
	blt		nodd

	fmovex		fp0,fp1
	fmulx		fp1,fp1	 	// s = r*r

	fmoved		tanq4,fp3
	fmoved		tanp3,fp2

	fmulx		fp1,fp3	 	// sq4
	fmulx		fp1,fp2	 	// sp3

	faddd		tanq3,fp3	// q3+sq4
	faddx		tanp2,fp2	// p2+sp3

	fmulx		fp1,fp3	 	// s(q3+sq4)
	fmulx		fp1,fp2	 	// s(p2+sp3)

	faddx		tanq2,fp3	// q2+s(q3+sq4)
	faddx		tanp1,fp2	// p1+s(p2+sp3)

	fmulx		fp1,fp3	 	// s(q2+s(q3+sq4))
	fmulx		fp1,fp2	 	// s(p1+s(p2+sp3))

	faddx		tanq1,fp3	// q1+s(q2+s(q3+sq4))
	fmulx		fp0,fp2	 	// rs(p1+s(p2+sp3))

	fmulx		fp3,fp1	 	// s(q1+s(q2+s(q3+sq4)))
	

	faddx		fp2,fp0	 	// r+rs(p1+s(p2+sp3))
	

	fadds		#0b3f800000,fp1	// 1+s(q1+// )

	fmovel		d1,fpcr		//restore users exceptions
	fdivx		fp1,fp0		//last inst - possible exception set

	bra		t_frcinx

nodd:
	fmovex		fp0,fp1
	fmulx		fp0,fp0	 	// s = r*r

	fmoved		tanq4,fp3
	fmoved		tanp3,fp2

	fmulx		fp0,fp3	 	// sq4
	fmulx		fp0,fp2	 	// sp3

	faddd		tanq3,fp3	// q3+sq4
	faddx		tanp2,fp2	// p2+sp3

	fmulx		fp0,fp3	 	// s(q3+sq4)
	fmulx		fp0,fp2	 	// s(p2+sp3)

	faddx		tanq2,fp3	// q2+s(q3+sq4)
	faddx		tanp1,fp2	// p1+s(p2+sp3)

	fmulx		fp0,fp3	 	// s(q2+s(q3+sq4))
	fmulx		fp0,fp2	 	// s(p1+s(p2+sp3))

	faddx		tanq1,fp3	// q1+s(q2+s(q3+sq4))
	fmulx		fp1,fp2	 	// rs(p1+s(p2+sp3))

	fmulx		fp3,fp0	 	// s(q1+s(q2+s(q3+sq4)))
	

	faddx		fp2,fp1	 	// r+rs(p1+s(p2+sp3))
	fadds		#0b3f800000,fp0	// 1+s(q1+// )
	

	fmovex		fp1,sp@-
	eoril		#0x80000000,sp@

	fmovel		d1,fpcr	 	//restore users exceptions
	fdivx		sp@+,fp0	//last inst - possible exception set

	bra		t_frcinx

tanbors:
//--IF |X| > 15PI, WE USE THE GENERAL ARGUMENT REDUCTION.
//--IF |X| < 2**(-40), RETURN X OR 1.
	cmpil		#0x3fff8000,d0
	bgt		reducex

tansm:

	fmovex		fp0,sp@-
	fmovel		d1,fpcr		 //restore users exceptions
	fmovex		sp@+,fp0	//last inst - posibble exception set

	bra		t_frcinx


reducex:
//--WHEN REDUCEX IS USED, THE CODE WILL INEVITABLY BE SLOW.
//--THIS REDUCTION METHOD, HOWEVER, IS MUCH FASTER THAN USING
//--THE REMAINDER INSTRUCTION WHICH IS NOW IN SOFTWARE.

	fmovemx	fp2-fp5,a7@-	// save fp2 through fp5
	movel		d2,a7@-
        fmoves         #0b00000000,fp1

//--If compact form of abs(arg) in d0=$7ffeffff, argument is so large that
//--there is a danger of unwanted overflow in first LOOP iteration.  In this
//--case, reduce argument by one remainder step to make subsequent reduction
//--safe.
	cmpil	#0x7ffeffff,d0		//is argument dangerously large?
	bne	loop
	movel	#0x7ffe0000,a6@(fp_scr2)	//yes
//					;create 2**16383*PI/2
	movel	#0xc90fdaa2,a6@(fp_scr2+4)
	clrl	a6@(fp_scr2+8)
	ftstx	fp0			//test sign of argument
	movel	#0x7fdc0000,a6@(fp_scr3)	//create low half of 2**16383*
//					;PI/2 at FP_SCR3
	movel	#0x85a308d3,a6@(fp_scr3+4)
	clrl   a6@(fp_scr3+8)
	fblt	red_neg
	orw	#0x8000,a6@(fp_scr2)	//positive arg
	orw	#0x8000,a6@(fp_scr3)
red_neg:
	faddx  a6@(fp_scr2),fp0		//high part of reduction is exact
	fmovex  fp0,fp1		//save high result in fp1
	faddx  a6@(fp_scr3),fp0		//low part of reduction
	fsubx  fp0,fp1			//determine low component of result
	faddx  a6@(fp_scr3),fp1		//fp0/fp1 are reduced argument

//--ON ENTRY, FP0 IS X, ON RETURN, FP0 IS X REM PI/2, |X| <= PI/4.
//--integer quotient will be stored in N
//--Intermeditate remainder is 66-bit long; (R,r) in (FP0,FP1)

loop:
	fmovex		fp0,a6@(inarg)	// +-2**k * f, 1 <= f < 2
	movew		a6@(inarg),d0
        movel          d0,a1		// save a copy of d0
	andil		#0x00007fff,d0
	subil		#0x00003fff,d0	// d0 is k
	cmpil		#28,d0
	ble		lastloop
contloop:
	subil		#27,d0	 // d0 is l := k-27
	movel		#0,a6@(endflag)
	bra		work
lastloop:
	clrl		d0		// d0 is l := 0
	movel		#1,a6@(endflag)

work:
//--FIND THE REMAINDER OF (R,r) W.R.T.	2**L * (PI/2). L IS SO CHOSEN
//--THAT	INT( X * (2/PI) / 2**(L) ) < 2**29.

//--CREATE 2**(-L) * (2/PI), SIGN(INARG)*2**(63),
//--2**L * (PIby2_1), 2**L * (PIby2_2)

	movel		#0x00003ffe,d2	// biased expo of 2/pi
	subl		d0,d2		// biased expo of 2**(-l)*(2/pi)

	movel		#0xa2f9836e,a6@(fp_scr1+4)
	movel		#0x4e44152a,a6@(fp_scr1+8)
	movew		d2,a6@(fp_scr1)	// fp_scr1 is 2**(-l)*(2/pi)

	fmovex		fp0,fp2
	fmulx		a6@(fp_scr1),fp2
//--WE MUST NOW FIND INT(FP2). SINCE WE NEED THIS VALUE IN
//--FLOATING POINT FORMAT, THE TWO FMOVE'S	FMOVE.L FP <--> N
//--WILL BE TOO INEFFICIENT. THE WAY AROUND IT IS THAT
//--(SIGN(INARG)*2**63	+	FP2) - SIGN(INARG)*2**63 WILL GIVE
//--US THE DESIRED VALUE IN FLOATING POINT.

//--HIDE SIX CYCLES OF INSTRUCTION
        movel		a1,d2
        swap		d2
	andil		#0x80000000,d2
	oril		#0x5f000000,d2	// d2 is sign(inarg)*2**63 in sgl
	movel		d2,a6@(twoto63)

	movel		d0,d2
	addil		#0x00003fff,d2	// biased expo of 2**l * (pi/2)

//--FP2 IS READY
	fadds		a6@(twoto63),fp2	// the fractional part of fp1 is rounded

//--HIDE 4 CYCLES OF INSTRUCTION; creating 2**(L)*Piby2_1  and  2**(L)*Piby2_2
        movew		d2,a6@(fp_scr2)
	clrw           a6@(fp_scr2+2)
	movel		#0xc90fdaa2,a6@(fp_scr2+4)
	clrl		a6@(fp_scr2+8)		// fp_scr2 is  2**(l) * piby2_1	

//--FP2 IS READY
	fsubs		a6@(twoto63),fp2		// fp2 is n

	addil		#0x00003fdd,d0
        movew		d0,a6@(fp_scr3)
	clrw           a6@(fp_scr3+2)
	movel		#0x85a308d3,a6@(fp_scr3+4)
	clrl		a6@(fp_scr3+8)		// fp_scr3 is 2**(l) * piby2_2

	movel		a6@(endflag),d0

//--We are now ready to perform (R+r) - N*P1 - N*P2, P1 = 2**(L) * Piby2_1 and
//--P2 = 2**(L) * Piby2_2
	fmovex		fp2,fp4
	fmulx		a6@(fp_scr2),fp4		// w = n*p1
	fmovex		fp2,fp5
	fmulx		a6@(fp_scr3),fp5		// w = n*p2
	fmovex		fp4,fp3
//--we want P+p = W+w  but  |p| <= half ulp of P
//--Then, we need to compute  A := R-P   and  a := r-p
	faddx		fp5,fp3			// fp3 is p
	fsubx		fp3,fp4			// w-p

	fsubx		fp3,fp0			// fp0 is a := r - p
        faddx		fp5,fp4			// fp4 is p = (w-p)+w

	fmovex		fp0,fp3			// fp3 a
	fsubx		fp4,fp1			// fp1 is a := r - p

//--Now we need to normalize (A,a) to  "new (R,r)" where R+r = A+a but
//--|r| <= half ulp of R.
	faddx		fp1,fp0			// fp0 is r := a+a
//--No need to calculate r if this is the last loop
	cmpil		#0,d0
	bgt		restore

//--Need to calculate r
	fsubx		fp0,fp3			// a-r
	faddx		fp3,fp1			// fp1 is r := (a-r)+a
	bra		loop

restore:
        fmovel		fp2,a6@(n)
	movel		a7@+,d2
	fmovemx	a7@+,fp2-fp5

	
	movel		a6@(n),d0
        rorl		#1,d0


	bra		tancont

	
