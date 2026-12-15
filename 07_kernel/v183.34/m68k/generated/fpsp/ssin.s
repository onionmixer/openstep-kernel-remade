//
//	ssin.sa 3.3 7/29/91
//
//	The entry point sSIN computes the sine of an input argument
//	sCOS computes the cosine, and sSINCOS computes both. The
//	corresponding entry points with a "d" computes the same
//	corresponding function values for denormalized inputs.
//
//	Input: Double-extended number X in location pointed to
//		by address register a0.
//
//	Output: The funtion value sin(X) or cos(X) returned in Fp0 if SIN or
//		COS is requested. Otherwise, for SINCOS, sin(X) is returned
//		in Fp0, and cos(X) is returned in Fp1.
//
//	Modifies: Fp0 for SIN or COS; both Fp0 and Fp1 for SINCOS.
//
//	Accuracy and Monotonicity: The returned result is within 1 ulp in
//		64 significant bit, i.e. within 0.5001 ulp to 53 bits if the
//		result is subsequently rounded to double precision. The
//		result is provably monotonic in double precision.
//
//	Speed: The programs sSIN and sCOS take approximately 150 cycles for
//		input argument X such that |X| < 15Pi, which is the the usual
//		situation. The speed for sSINCOS is approximately 190 cycles.
//
//	Algorithm:
//
//	SIN and COS:
//	1. If SIN is invoked, set AdjN := 0; otherwise, set AdjN := 1.
//
//	2. If |X| >= 15Pi or |X| < 2**(-40), go to 7.
//
//	3. Decompose X as X = N(Pi/2) + r where |r| <= Pi/4. Let
//		k = N mod 4, so in particular, k = 0,1,2,or 3. Overwirte
//		k by k := k + AdjN.
//
//	4. If k is even, go to 6.
//
//	5. (k is odd) Set j := (k-1)/2, sgn := (-1)**j. Return sgn*cos(r)
//		where cos(r) is approximated by an even polynomial in r,
//		1 + r*r*(B1+s*(B2+ ... + s*B8)),	s = r*r.
//		Exit.
//
//	6. (k is even) Set j := k/2, sgn := (-1)**j. Return sgn*sin(r)
//		where sin(r) is approximated by an odd polynomial in r
//		r + r*s*(A1+s*(A2+ ... + s*A7)),	s = r*r.
//		Exit.
//
//	7. If |X| > 1, go to 9.
//
//	8. (|X|<2**(-40)) If SIN is invoked, return X; otherwise return 1.
//
//	9. Overwrite X by X := X rem 2Pi. Now that |X| <= Pi, go back to 3.
//
//	SINCOS:
//	1. If |X| >= 15Pi or |X| < 2**(-40), go to 6.
//
//	2. Decompose X as X = N(Pi/2) + r where |r| <= Pi/4. Let
//		k = N mod 4, so in particular, k = 0,1,2,or 3.
//
//	3. If k is even, go to 5.
//
//	4. (k is odd) Set j1 := (k-1)/2, j2 := j1 (EOR) (k mod 2), i.e.
//		j1 exclusive or with the l.s.b. of k.
//		sgn1 := (-1)**j1, sgn2 := (-1)**j2.
//		SIN(X) = sgn1 * cos(r) and COS(X) = sgn2*sin(r) where
//		sin(r) and cos(r) are computed as odd and even polynomials
//		in r, respectively. Exit
//
//	5. (k is even) Set j1 := k/2, sgn1 := (-1)**j1.
//		SIN(X) = sgn1 * sin(r) and COS(X) = sgn1*cos(r) where
//		sin(r) and cos(r) are computed as odd and even polynomials
//		in r, respectively. Exit
//
//	6. If |X| > 1, go to 8.
//
//	7. (|X|<2**(-40)) SIN(X) = X and COS(X) = 1. Exit.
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

sina7: 	.int 0xbd6aaa77,0xccc994f5
sina6: 	.int 0x3de61209,0x7aae8da1

sina5: 	.int 0xbe5ae645,0x2a118ae4
sina4: 	.int 0x3ec71de3,0xa5341531

sina3: 	.int 0xbf2a01a0,0x1a018b59,0x00000000,0x00000000

sina2: 	.int 0x3ff80000,0x88888888,0x888859af,0x00000000

sina1: 	.int 0xbffc0000,0xaaaaaaaa,0xaaaaaa99,0x00000000

cosb8: 	.int 0x3d2ac4d0,0xd6011ee3
cosb7: 	.int 0xbda9396f,0x9f45ac19

cosb6: 	.int 0x3e21eed9,0x0612c972
cosb5: 	.int 0xbe927e4f,0xb79d9fcf

cosb4: 	.int 0x3efa01a0,0x1a01d423,0x00000000,0x00000000

cosb3: 	.int 0xbff50000,0xb60b60b6,0x0b61d438,0x00000000

cosb2: 	.int 0x3ffa0000,0xaaaaaaaa,0xaaaaab5e
cosb1: 	.int 0xbf000000

invtwopi:  .int 0x3ffc0000,0xa2f9836e,0x4e44152a

twopi1: 	.int 0x40010000,0xc90fdaa2,0x00000000,0x00000000
twopi2: 	.int 0x3fdf0000,0x85a308d4,0x00000000,0x00000000

	

#define inarg fp_scr4

#define x fp_scr5
#define xdcare x+2
#define xfrac x+4

#define rprime fp_scr1
#define sprime fp_scr2

#define posneg1 l_scr1
#define twoto63 l_scr1

#define endflag l_scr2
#define n l_scr2

#define adjn l_scr3

	
	
	

	.globl	ssind
ssind:
//--SIN(X) = X FOR DENORMALIZED X
	bra		t_extdnrm

	.globl	scosd
scosd:
//--COS(X) = 1 FOR DENORMALIZED X

	fmoves		#0b3f800000,fp0
//
//	9D25B Fix: Sometimes the previous fmove.s sets fpsr bits
//
	fmovel		#0,fpsr
//
	bra		t_frcinx

	.globl	ssin
ssin:
//--SET ADJN TO 0
	movel		#0,a6@(adjn)
	bra		sinbgn

	.globl	scos
scos:
//--SET ADJN TO 1
	movel		#1,a6@(adjn)

sinbgn:
//--SAVE FPCR, FP1. CHECK IF |X| IS TOO SMALL OR LARGE

	fmovex		a0@,fp0	// load input

	movel		a0@,d0
	movew		a0@(4),d0
	fmovex		fp0,a6@(x)
	andil		#0x7fffffff,d0		// compactify x

	cmpil		#0x3fd78000,d0		// |x| >= 2**(-40)?
	bge		sok1
	bra		sinsm

sok1:
	cmpil		#0x4004bc7e,d0		// |x| < 15 pi?
	blt		sinmain
	bra		reducex

sinmain:
//--THIS IS THE USUAL CASE, |X| <= 15 PI.
//--THE ARGUMENT REDUCTION IS DONE BY TABLE LOOK UP.
	fmovex		fp0,fp1
	fmuld		twobypi,fp1	// x*2/pi

//--HIDE THE NEXT THREE INSTRUCTIONS
	lea		pitbl+0x200,a1 // table of n*pi/2, n = -32,// ,32
	

//--FP1 IS NOW READY
	fmovel		fp1,a6@(n)		// convert to integer

	movel		a6@(n),d0
	asll		#4,d0
	addal		d0,a1	// a1 is the address of n*piby2
//				...WHICH IS IN TWO PIECES Y1 & Y2

	fsubx		a1@+,fp0	// x-y1
//--HIDE THE NEXT ONE
	fsubs		a1@,fp0	// fp0 is r = (x-y1)-y2

sincont:
//--continuation from REDUCEX

//--GET N+ADJN AND SEE IF SIN(R) OR COS(R) IS NEEDED
	movel		a6@(n),d0
	addl		a6@(adjn),d0	// see if d0 is odd or even
	rorl		#1,d0	// d0 was odd iff d0 is negative
	cmpil		#0,d0
	blt		cospoly

sinpoly:
//--LET J BE THE LEAST SIG. BIT OF D0, LET SGN := (-1)**J.
//--THEN WE RETURN	SGN*SIN(R). SGN*SIN(R) IS COMPUTED BY
//--R' + R'*S*(A1 + S(A2 + S(A3 + S(A4 + ... + SA7)))), WHERE
//--R' = SGN*R, S=R*R. THIS CAN BE REWRITTEN AS
//--R' + R'*S*( [A1+T(A3+T(A5+TA7))] + [S(A2+T(A4+TA6))])
//--WHERE T=S*S.
//--NOTE THAT A3 THROUGH A7 ARE STORED IN DOUBLE PRECISION
//--WHILE A1 AND A2 ARE IN DOUBLE-EXTENDED FORMAT.
	fmovex		fp0,a6@(x)	// x is r
	fmulx		fp0,fp0	// fp0 is s
//---HIDE THE NEXT TWO WHILE WAITING FOR FP0
	fmoved		sina7,fp3
	fmoved		sina6,fp2
//--FP0 IS NOW READY
	fmovex		fp0,fp1
	fmulx		fp1,fp1	// fp1 is t
//--HIDE THE NEXT TWO WHILE WAITING FOR FP1

	rorl		#1,d0
	andil		#0x80000000,d0
//				...LEAST SIG. BIT OF D0 IN SIGN POSITION
	eorl		d0,a6@(x)	// x is now r'= sgn*r

	fmulx		fp1,fp3	// ta7
	fmulx		fp1,fp2	// ta6

	faddd		sina5,fp3 // a5+ta7
	faddd		sina4,fp2 // a4+ta6

	fmulx		fp1,fp3	// t(a5+ta7)
	fmulx		fp1,fp2	// t(a4+ta6)

	faddd		sina3,fp3 // a3+t(a5+ta7)
	faddx		sina2,fp2 // a2+t(a4+ta6)

	fmulx		fp3,fp1	// t(a3+t(a5+ta7))

	fmulx		fp0,fp2	// s(a2+t(a4+ta6))
	faddx		sina1,fp1 // a1+t(a3+t(a5+ta7))
	fmulx		a6@(x),fp0	// r'*s

	faddx		fp2,fp1	// [a1+t(a3+t(a5+ta7))]+[s(a2+t(a4+ta6))]
//--FP3 RELEASED, RESTORE NOW AND TAKE SOME ADVANTAGE OF HIDING
//--FP2 RELEASED, RESTORE NOW AND TAKE FULL ADVANTAGE OF HIDING
	

	fmulx		fp1,fp0		// sin(r')-r'
//--FP1 RELEASED.

	fmovel		d1,fpcr		//restore users exceptions
	faddx		a6@(x),fp0		//last inst - possible exception set
	bra		t_frcinx


cospoly:
//--LET J BE THE LEAST SIG. BIT OF D0, LET SGN := (-1)**J.
//--THEN WE RETURN	SGN*COS(R). SGN*COS(R) IS COMPUTED BY
//--SGN + S'*(B1 + S(B2 + S(B3 + S(B4 + ... + SB8)))), WHERE
//--S=R*R AND S'=SGN*S. THIS CAN BE REWRITTEN AS
//--SGN + S'*([B1+T(B3+T(B5+TB7))] + [S(B2+T(B4+T(B6+TB8)))])
//--WHERE T=S*S.
//--NOTE THAT B4 THROUGH B8 ARE STORED IN DOUBLE PRECISION
//--WHILE B2 AND B3 ARE IN DOUBLE-EXTENDED FORMAT, B1 IS -1/2
//--AND IS THEREFORE STORED AS SINGLE PRECISION.

	fmulx		fp0,fp0	// fp0 is s
//---HIDE THE NEXT TWO WHILE WAITING FOR FP0
	fmoved		cosb8,fp2
	fmoved		cosb7,fp3
//--FP0 IS NOW READY
	fmovex		fp0,fp1
	fmulx		fp1,fp1	// fp1 is t
//--HIDE THE NEXT TWO WHILE WAITING FOR FP1
	fmovex		fp0,a6@(x)	// x is s
	rorl		#1,d0
	andil		#0x80000000,d0
//			...LEAST SIG. BIT OF D0 IN SIGN POSITION

	fmulx		fp1,fp2	// tb8
//--HIDE THE NEXT TWO WHILE WAITING FOR THE XU
	eorl		d0,a6@(x)	// x is now s'= sgn*s
	andil		#0x80000000,d0

	fmulx		fp1,fp3	// tb7
//--HIDE THE NEXT TWO WHILE WAITING FOR THE XU
	oril		#0x3f800000,d0	// d0 is sgn in single
	movel		d0,a6@(posneg1)

	faddd		cosb6,fp2 // b6+tb8
	faddd		cosb5,fp3 // b5+tb7

	fmulx		fp1,fp2	// t(b6+tb8)
	fmulx		fp1,fp3	// t(b5+tb7)

	faddd		cosb4,fp2 // b4+t(b6+tb8)
	faddx		cosb3,fp3 // b3+t(b5+tb7)

	fmulx		fp1,fp2	// t(b4+t(b6+tb8))
	fmulx		fp3,fp1	// t(b3+t(b5+tb7))

	faddx		cosb2,fp2 // b2+t(b4+t(b6+tb8))
	fadds		cosb1,fp1 // b1+t(b3+t(b5+tb7))

	fmulx		fp2,fp0	// s(b2+t(b4+t(b6+tb8)))
//--FP3 RELEASED, RESTORE NOW AND TAKE SOME ADVANTAGE OF HIDING
//--FP2 RELEASED.
	

	faddx		fp1,fp0
//--FP1 RELEASED

	fmulx		a6@(x),fp0

	fmovel		d1,fpcr		//restore users exceptions
	fadds		a6@(posneg1),fp0	//last inst - possible exception set
	bra		t_frcinx


sinbors:
//--IF |X| > 15PI, WE USE THE GENERAL ARGUMENT REDUCTION.
//--IF |X| < 2**(-40), RETURN X OR 1.
	cmpil		#0x3fff8000,d0
	bgt		reducex
        

sinsm:
	movel		a6@(adjn),d0
	cmpil		#0,d0
	bgt		costiny

sintiny:
	movew		#0x0000,a6@(xdcare)	// just in case
	fmovel		d1,fpcr		//restore users exceptions
	fmovex		a6@(x),fp0		//last inst - possible exception set
	bra		t_frcinx


costiny:
	fmoves		#0b3f800000,fp0

	fmovel		d1,fpcr		//restore users exceptions
	fsubs		#0b00800000,fp0	//last inst - possible exception set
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

	
	movel		a6@(adjn),d0
	cmpil		#4,d0

	blt		sincont
	bra		sccont

	.globl	ssincosd
ssincosd:
//--SIN AND COS OF X FOR DENORMALIZED X

	fmoves		#0b3f800000,fp1
	bsr		sto_cos		//store cosine result
	bra		t_extdnrm

	.globl	ssincos
ssincos:
//--SET ADJN TO 4
	movel		#4,a6@(adjn)

	fmovex		a0@,fp0	// load input

	movel		a0@,d0
	movew		a0@(4),d0
	fmovex		fp0,a6@(x)
	andil		#0x7fffffff,d0		// compactify x

	cmpil		#0x3fd78000,d0		// |x| >= 2**(-40)?
	bge		scok1
	bra		scsm

scok1:
	cmpil		#0x4004bc7e,d0		// |x| < 15 pi?
	blt		scmain
	bra		reducex


scmain:
//--THIS IS THE USUAL CASE, |X| <= 15 PI.
//--THE ARGUMENT REDUCTION IS DONE BY TABLE LOOK UP.
	fmovex		fp0,fp1
	fmuld		twobypi,fp1	// x*2/pi

//--HIDE THE NEXT THREE INSTRUCTIONS
	lea		pitbl+0x200,a1 // table of n*pi/2, n = -32,// ,32
	

//--FP1 IS NOW READY
	fmovel		fp1,a6@(n)		// convert to integer

	movel		a6@(n),d0
	asll		#4,d0
	addal		d0,a1		// address of n*piby2, in y1, y2

	fsubx		a1@+,fp0	// x-y1
        fsubs		a1@,fp0	// fp0 is r = (x-y1)-y2

sccont:
//--continuation point from REDUCEX

//--HIDE THE NEXT TWO
	movel		a6@(n),d0
	rorl		#1,d0
	
	cmpil		#0,d0		// d0 < 0 iff n is odd
	bge		neven

nodd:
//--REGISTERS SAVED SO FAR: D0, A0, FP2.

	fmovex		fp0,a6@(rprime)
	fmulx		fp0,fp0	 // fp0 is s = r*r
	fmoved		sina7,fp1	// a7
	fmoved		cosb8,fp2	// b8
	fmulx		fp0,fp1	 // sa7
	movel		d2,a7@-
	movel		d0,d2
	fmulx		fp0,fp2	 // sb8
	rorl		#1,d2
	andil		#0x80000000,d2

	faddd		sina6,fp1	// a6+sa7
	eorl		d0,d2
	andil		#0x80000000,d2
	faddd		cosb7,fp2	// b7+sb8

	fmulx		fp0,fp1	 // s(a6+sa7)
	eorl		d2,a6@(rprime)
	movel		a7@+,d2
	fmulx		fp0,fp2	 // s(b7+sb8)
	rorl		#1,d0
	andil		#0x80000000,d0

	faddd		sina5,fp1	// a5+s(a6+sa7)
	movel		#0x3f800000,a6@(posneg1)
	eorl		d0,a6@(posneg1)
	faddd		cosb6,fp2	// b6+s(b7+sb8)

	fmulx		fp0,fp1	 // s(a5+s(a6+sa7))
	fmulx		fp0,fp2	 // s(b6+s(b7+sb8))
	fmovex		fp0,a6@(sprime)

	faddd		sina4,fp1	// a4+s(a5+s(a6+sa7))
	eorl		d0,a6@(sprime)
	faddd		cosb5,fp2	// b5+s(b6+s(b7+sb8))

	fmulx		fp0,fp1	 // s(a4+// )
	fmulx		fp0,fp2	 // s(b5+// )

	faddd		sina3,fp1	// a3+s(a4+// )
	faddd		cosb4,fp2	// b4+s(b5+// )

	fmulx		fp0,fp1	 // s(a3+// )
	fmulx		fp0,fp2	 // s(b4+// )

	faddx		sina2,fp1	// a2+s(a3+// )
	faddx		cosb3,fp2	// b3+s(b4+// )

	fmulx		fp0,fp1	 // s(a2+// )
	fmulx		fp0,fp2	 // s(b3+// )

	faddx		sina1,fp1	// a1+s(a2+// )
	faddx		cosb2,fp2	// b2+s(b3+// )

	fmulx		fp0,fp1	 // s(a1+// )
	fmulx		fp2,fp0	 // s(b2+// )

	

	fmulx		a6@(rprime),fp1	// r's(a1+// )
	fadds		cosb1,fp0	// b1+s(b2// )
	fmulx		a6@(sprime),fp0	// s'(b1+s(b2+// ))

	movel		d1,sp@-	//restore users mode & precision
	andil		#0xff,d1		//mask off all exceptions
	fmovel		d1,fpcr
	faddx		a6@(rprime),fp1	// cos(x)
	bsr		sto_cos		//store cosine result
	fmovel		sp@+,fpcr	//restore users exceptions
	fadds		a6@(posneg1),fp0	// sin(x)

	bra		t_frcinx


neven:
//--REGISTERS SAVED SO FAR: FP2.

	fmovex		fp0,a6@(rprime)
	fmulx		fp0,fp0	 // fp0 is s = r*r
	fmoved		cosb8,fp1			// b8
	fmoved		sina7,fp2			// a7
	fmulx		fp0,fp1	 // sb8
	fmovex		fp0,a6@(sprime)
	fmulx		fp0,fp2	 // sa7
	rorl		#1,d0
	andil		#0x80000000,d0
	faddd		cosb7,fp1	// b7+sb8
	faddd		sina6,fp2	// a6+sa7
	eorl		d0,a6@(rprime)
	eorl		d0,a6@(sprime)
	fmulx		fp0,fp1	 // s(b7+sb8)
	oril		#0x3f800000,d0
	movel		d0,a6@(posneg1)
	fmulx		fp0,fp2	 // s(a6+sa7)

	faddd		cosb6,fp1	// b6+s(b7+sb8)
	faddd		sina5,fp2	// a5+s(a6+sa7)

	fmulx		fp0,fp1	 // s(b6+s(b7+sb8))
	fmulx		fp0,fp2	 // s(a5+s(a6+sa7))

	faddd		cosb5,fp1	// b5+s(b6+s(b7+sb8))
	faddd		sina4,fp2	// a4+s(a5+s(a6+sa7))

	fmulx		fp0,fp1	 // s(b5+// )
	fmulx		fp0,fp2	 // s(a4+// )

	faddd		cosb4,fp1	// b4+s(b5+// )
	faddd		sina3,fp2	// a3+s(a4+// )

	fmulx		fp0,fp1	 // s(b4+// )
	fmulx		fp0,fp2	 // s(a3+// )

	faddx		cosb3,fp1	// b3+s(b4+// )
	faddx		sina2,fp2	// a2+s(a3+// )

	fmulx		fp0,fp1	 // s(b3+// )
	fmulx		fp0,fp2	 // s(a2+// )

	faddx		cosb2,fp1	// b2+s(b3+// )
	faddx		sina1,fp2	// a1+s(a2+// )

	fmulx		fp0,fp1	 // s(b2+// )
	fmulx		fp2,fp0	 // s(a1+// )

	

	fadds		cosb1,fp1	// b1+s(b2// )
	fmulx		a6@(rprime),fp0	// r's(a1+// )
	fmulx		a6@(sprime),fp1	// s'(b1+s(b2+// ))

	movel		d1,sp@-	//save users mode & precision
	andil		#0xff,d1		//mask off all exceptions
	fmovel		d1,fpcr
	fadds		a6@(posneg1),fp1	// cos(x)
	bsr		sto_cos		//store cosine result
	fmovel		sp@+,fpcr	//restore users exceptions
	faddx		a6@(rprime),fp0	// sin(x)

	bra		t_frcinx

scbors:
	cmpil		#0x3fff8000,d0
	bgt		reducex
        

scsm:
	movew		#0x0000,a6@(xdcare)
	fmoves		#0b3f800000,fp1

	movel		d1,sp@-	//save users mode & precision
	andil		#0xff,d1		//mask off all exceptions
	fmovel		d1,fpcr
	fsubs		#0b00800000,fp1
	bsr		sto_cos		//store cosine result
	fmovel		sp@+,fpcr	//restore users exceptions
	fmovex		a6@(x),fp0
	bra		t_frcinx

	
