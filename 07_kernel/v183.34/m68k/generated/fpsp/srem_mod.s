//
//	srem_mod.sa 3.1 12/10/90
//
//      The entry point sMOD computes the floating point MOD of the
//      input values X and Y. The entry point sREM computes the floating
//      point (IEEE) REM of the input values X and Y.
//
//      INPUT
//      -----
//      Double-extended value Y is pointed to by address in register
//      A0. Double-extended value X is located in -12(A0). The values
//      of X and Y are both nonzero and finite; although either or both
//      of them can be denormalized. The special cases of zeros, NaNs,
//      and infinities are handled elsewhere.
//
//      OUTPUT
//      ------
//      FREM(X,Y) or FMOD(X,Y), depending on entry point.
//
//       ALGORITHM
//       ---------
//
//       Step 1.  Save and strip signs of X and Y: signX := sign(X),
//                signY := sign(Y), X := |X|, Y := |Y|, 
//                signQ := signX EOR signY. Record whether MOD or REM
//                is requested.
//
//       Step 2.  Set L := expo(X)-expo(Y), k := 0, Q := 0.
//                If (L < 0) then
//                   R := X, go to Step 4.
//                else
//                   R := 2^(-L)X, j := L.
//                endif
//
//       Step 3.  Perform MOD(X,Y)
//            3.1 If R = Y, go to Step 9.
//            3.2 If R > Y, then { R := R - Y, Q := Q + 1}
//            3.3 If j = 0, go to Step 4.
//            3.4 k := k + 1, j := j - 1, Q := 2Q, R := 2R. Go to
//                Step 3.1.
//
//       Step 4.  At this point, R = X - QY = MOD(X,Y). Set
//                Last_Subtract := false (used in Step 7 below). If
//                MOD is requested, go to Step 6. 
//
//       Step 5.  R = MOD(X,Y), but REM(X,Y) is requested.
//            5.1 If R < Y/2, then R = MOD(X,Y) = REM(X,Y). Go to
//                Step 6.
//            5.2 If R > Y/2, then { set Last_Subtract := true,
//                Q := Q + 1, Y := signY*Y }. Go to Step 6.
//            5.3 This is the tricky case of R = Y/2. If Q is odd,
//                then { Q := Q + 1, signX := -signX }.
//
//       Step 6.  R := signX*R.
//
//       Step 7.  If Last_Subtract = true, R := R - Y.
//
//       Step 8.  Return signQ, last 7 bits of Q, and R as required.
//
//       Step 9.  At this point, R = 2^(-j)*X - Q Y = Y. Thus,
//                X = 2^(j)*(Q+1)Y. set Q := 2^(j)*(Q+1),
//                R := 0. Return signQ, last 7 bits of Q, and R.
//
//                
             
//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text

	
#include "fpsp.h"

#define mod_flag l_scr3
#define signy fp_scr3+4
#define signx fp_scr3+8
#define signq fp_scr3+12
#define sc_flag fp_scr4

#define y fp_scr1
#define y_hi y+4
#define y_lo y+8

#define r fp_scr2
#define r_hi r+4
#define r_lo r+8


scale:      .int	0x00010000,0x80000000,0x00000000,0x00000000

	

        .globl        smod
smod:

   movel               #0,a6@(mod_flag)
   bra                mod_rem

        .globl        srem
srem:

   movel               #1,a6@(mod_flag)

mod_rem:
//..Save sign of X and Y
   moveml              d2-d7,a7@-     // save data registers
   movew               a0@,d3
   movew               d3,a6@(signy)
   andil               #0x00007fff,d3   // y := |y|

//
   movel               a0@(4),d4
   movel               a0@(8),d5        // (d3,d4,d5) is |y|

   tstl                d3
   bne                y_normal

   movel               #0x00003ffe,d3	// 0x3ffd + 1
   tstl                d4
   bne                hiy_not0

hiy_0:
   movel               d5,d4
   clrl                d5
   subil               #32,d3
   clrl                d6
   bfffo                d4{#0:#0},d6
   lsll                d6,d4
   subl                d6,d3           // (d3,d4,d5) is normalized
//                                       ...with bias $7FFD
   bra                chk_x

hiy_not0:
   clrl                d6
   bfffo                d4{#0:#0},d6
   subl                d6,d3
   lsll                d6,d4
   movel               d5,d7           // a copy of d5
   lsll                d6,d5
   negl                d6
   addil               #32,d6
   lsrl                d6,d7
   orl                 d7,d4           // (d3,d4,d5) normalized
//                                       ...with bias $7FFD
   bra                chk_x

y_normal:
   addil               #0x00003ffe,d3   // (d3,d4,d5) normalized
//                                       ...with bias $7FFD

chk_x:
   movew               a0@(-12),d0
   movew               d0,a6@(signx)
   movew               a6@(signy),d1
   eorl                d0,d1
   andil               #0x00008000,d1
   movew               d1,a6@(signq)	// sign(q) obtained
   andil               #0x00007fff,d0
   movel               a0@(-8),d1
   movel               a0@(-4),d2       // (d0,d1,d2) is |x|
   tstl                d0
   bne                x_normal
   movel               #0x00003ffe,d0
   tstl                d1
   bne                hix_not0

hix_0:
   movel               d2,d1
   clrl                d2
   subil               #32,d0
   clrl                d6
   bfffo                d1{#0:#0},d6
   lsll                d6,d1
   subl                d6,d0           // (d0,d1,d2) is normalized
//                                       ...with bias $7FFD
   bra                init

hix_not0:
   clrl                d6
   bfffo                d1{#0:#0},d6
   subl                d6,d0
   lsll                d6,d1
   movel               d2,d7           // a copy of d2
   lsll                d6,d2
   negl                d6
   addil               #32,d6
   lsrl                d6,d7
   orl                 d7,d1           // (d0,d1,d2) normalized
//                                       ...with bias $7FFD
   bra                init

x_normal:
   addil               #0x00003ffe,d0   // (d0,d1,d2) normalized
//                                       ...with bias $7FFD

init:
//
   movel               d3,a6@(l_scr1)   // save biased expo(y)
   movel		d0,a6@(l_scr2)	//save d0
   subl                d3,d0           // l := expo(x)-expo(y)
//   Move.L               D0,L            ...D0 is j
   clrl                d6              // d6 := carry <- 0
   clrl                d3              // d3 is q
   moveal              #0,a1           // a1 is k// j+k=l, q=0

//..(Carry,D1,D2) is R
   tstl                d0
   bge                mod_loop

//..expo(X) < expo(Y). Thus X = mod(X,Y)
//
   movel		a6@(l_scr2),d0	//restore d0
   bra                get_mod

//..At this point  R = 2^(-L)X; Q = 0; k = 0; and  k+j = L


mod_loop:
   tstl                d6              // test carry bit
   bgt                r_gt_y

//..At this point carry = 0, R = (D1,D2), Y = (D4,D5)
   cmpl                d4,d1           // compare hi(r) and hi(y)
   bne                r_ne_y
   cmpl                d5,d2           // compare lo(r) and lo(y)
   bne                r_ne_y

//..At this point, R = Y
   bra                rem_is_0

r_ne_y:
//..use the borrow of the previous compare
   bcs                r_lt_y          // borrow is set iff r < y

r_gt_y:
//..If Carry is set, then Y < (Carry,D1,D2) < 2Y. Otherwise, Carry = 0
//..and Y < (D1,D2) < 2Y. Either way, perform R - Y
   subl                d5,d2           // lo(r) - lo(y)
   subxl               d4,d1           // hi(r) - hi(y)
   clrl                d6              // clear carry
   addql               #1,d3           // q := q + 1

r_lt_y:
//..At this point, Carry=0, R < Y. R = 2^(k-L)X - QY; k+j = L; j >= 0.
   tstl                d0              // see if j = 0
   beq                postloop

   addl                d3,d3           // q := 2q
   addl                d2,d2           // lo(r) = 2lo(r)
   roxll               #1,d1           // hi(r) = 2hi(r) + carry
   scs                  d6              // set carry if 2(r) overflows
   addql               #1,a1           // k := k+1
   subql               #1,d0           // j := j - 1
//..At this point, R=(Carry,D1,D2) = 2^(k-L)X - QY, j+k=L, j >= 0, R < 2Y.

   bra                mod_loop

postloop:
//..k = L, j = 0, Carry = 0, R = (D1,D2) = X - QY, R < Y.

//..normalize R.
   movel               a6@(l_scr1),d0           // new biased expo of r
   tstl                d1
   bne                hir_not0

hir_0:
   movel               d2,d1
   clrl                d2
   subil               #32,d0
   clrl                d6
   bfffo                d1{#0:#0},d6
   lsll                d6,d1
   subl                d6,d0           // (d0,d1,d2) is normalized
//                                       ...with bias $7FFD
   bra                get_mod

hir_not0:
   clrl                d6
   bfffo                d1{#0:#0},d6
   bmi                get_mod         // already normalized
   subl                d6,d0
   lsll                d6,d1
   movel               d2,d7           // a copy of d2
   lsll                d6,d2
   negl                d6
   addil               #32,d6
   lsrl                d6,d7
   orl                 d7,d1           // (d0,d1,d2) normalized

//
get_mod:
   cmpil		#0x000041fe,d0
   bge		no_scale
do_scale:
   movew		d0,a6@(r)
   clrw		a6@(r+2)
   movel		d1,a6@(r_hi)
   movel		d2,a6@(r_lo)
   movel		a6@(l_scr1),d6
   movew		d6,a6@(y)
   clrw		a6@(y+2)
   movel		d4,a6@(y_hi)
   movel		d5,a6@(y_lo)
   fmovex		a6@(r),fp0		// no exception
   movel		#1,a6@(sc_flag)
   bra		modorrem
no_scale:
   movel		d1,a6@(r_hi)
   movel		d2,a6@(r_lo)
   subil		#0x3ffe,d0
   movew		d0,a6@(r)
   clrw		a6@(r+2)
   movel		a6@(l_scr1),d6
   subil		#0x3ffe,d6
   movel		d6,a6@(l_scr1)
   fmovex		a6@(r),fp0
   movew		d6,a6@(y)
   movel		d4,a6@(y_hi)
   movel		d5,a6@(y_lo)
   movel		#0,a6@(sc_flag)

//


modorrem:
   movel               a6@(mod_flag),d6
   beq                fix_sign

   movel               a6@(l_scr1),d6           // new biased expo(y)
   subql               #1,d6           // biased expo(y/2)
   cmpl                d6,d0
   blt                fix_sign
   bgt                last_sub

   cmpl                d4,d1
   bne                not_eq
   cmpl                d5,d2
   bne                not_eq
   bra                tie_case

not_eq:
   bcs                fix_sign

last_sub:
//
   fsubx		a6@(y),fp0		// no exceptions
   addql               #1,d3           // q := q + 1

//

fix_sign:
//..Get sign of X
   movew               a6@(signx),d6
   bge		get_q
   fnegx		fp0

//..Get Q
//
get_q:
   clrl		d6		
   movew               a6@(signq),d6        // d6 is sign(q)
   movel               #8,d7
   lsrl                d7,d6           
   andil               #0x0000007f,d3   // 7 bits of q
   orl                 d6,d3           // sign and bits of q
   swap                 d3
   fmovel              fpsr,d6
   andil               #0xff00ffff,d6
   orl                 d3,d6
   fmovel              d6,fpsr         // put q in fpsr

//
restore:
   moveml              a7@+,d2-d7
   fmovel              a6@(user_fpcr),fpcr
   movel               a6@(sc_flag),d0
   beq                finish
#if	NeXT
   fmulx		scale,fp0	// may cause underflow
#else	NeXT
   fmulx		pc@(scale),fp0	// may cause underflow
#endif	NeXT
   bra			t_avoid_unsupp	//check for denorm as a
//					;result of the scaling

finish:
	fmovex		fp0,fp0		//capture exceptions & round
	rts

rem_is_0:
//..R = 2^(-j)X - Q Y = Y, thus R = 0 and quotient = 2^j (Q+1)
   addql               #1,d3
   cmpil               #8,d0           // d0 is j 
   bge                q_big

   lsll                d0,d3
   bra                set_r_0

q_big:
   clrl                d3

set_r_0:
   fmoves		#0b00000000,fp0
   movel		#0,a6@(sc_flag)
   bra                fix_sign

tie_case:
//..Check parity of Q
   movel               d3,d6
   andil               #0x00000001,d6
   tstl                d6
   beq                fix_sign	// q is even

//..Q is odd, Q := Q + 1, signX := -signX
   addql               #1,d3
   movew               a6@(signx),d6
   eoril               #0x00008000,d6
   movew               d6,a6@(signx)
   bra                fix_sign

   
