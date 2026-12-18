! dihelp.s -- the 64-bit integer helpers of the SPARC kernel [0xf000532c, 0xf0005ea4) and their 256-byte leading-zero table at
! 0xf00f4a98 (__TEXT,__const): a reconstruction generated from the original SPARC mach_kernel bytes by
! 10_tools/reconstruction/m4_sparc_dihs.py (plan 1020, D358, D247); project text, not recovered original source.  Canonical
! instruction forms; L<address> labels name the original addresses.
	.text
	.align 2
	.globl __negdi2
	.globl __lshldi3
	.globl __lshrdi3
	.globl __ashldi3
	.globl __ashrdi3
	.globl __ffsdi2
	.globl __muldi3
	.globl __udivmoddi4
	.globl __divdi3
	.globl __moddi3
	.globl __umoddi3
	.globl __udivdi3
	.globl __cmpdi2
	.globl __ucmpdi2
__negdi2:
Lf000532c:
	save %sp,-104,%sp	! f000532c 9de3bf98
	sub %g0,%i1,%g2	! f0005330 84200019
	or %g0,%g2,%i3	! f0005334 b6100002
	sub %g0,%i0,%i0	! f0005338 b0200018
	subcc %g0,%g2,%g0	! f000533c 80a00002
	subx %i0,0,%i2	! f0005340 b4662000
	or %g0,%i2,%i0	! f0005344 b010001a
	or %g0,%i3,%i1	! f0005348 b210001b
	jmpl %i7+8,%g0	! f000534c 81c7e008
	restore %g0,%g0,%g0	! f0005350 81e80000
__lshldi3:
	save %sp,-104,%sp	! f0005354 9de3bf98
	subcc %i2,0,%g0	! f0005358 80a6a000
	be Lf0005398	! f000535c 0280000f
	or %g0,32,%g2	! f0005360 84102020
	sub %g2,%i2,%g2	! f0005364 8420801a
	subcc %g2,0,%g0	! f0005368 80a0a000
	bg Lf0005384	! f000536c 14800006
	sll %i1,%i2,%i5	! f0005370 bb2e401a
	or %g0,0,%i5	! f0005374 ba102000
	sub %g0,%g2,%g2	! f0005378 84200002
	ba Lf0005390	! f000537c 10800005
	sll %i1,%g2,%i4	! f0005380 b92e4002
Lf0005384:
	srl %i1,%g2,%g3	! f0005384 87364002
	sll %i0,%i2,%g2	! f0005388 852e001a
	or %g2,%g3,%i4	! f000538c b8108003
Lf0005390:
	or %g0,%i4,%i0	! f0005390 b010001c
	or %g0,%i5,%i1	! f0005394 b210001d
Lf0005398:
	jmpl %i7+8,%g0	! f0005398 81c7e008
	restore %g0,%g0,%g0	! f000539c 81e80000
__lshrdi3:
	save %sp,-104,%sp	! f00053a0 9de3bf98
	subcc %i2,0,%g0	! f00053a4 80a6a000
	be Lf00053e4	! f00053a8 0280000f
	or %g0,32,%g2	! f00053ac 84102020
	sub %g2,%i2,%g2	! f00053b0 8420801a
	subcc %g2,0,%g0	! f00053b4 80a0a000
	bg Lf00053d0	! f00053b8 14800006
	srl %i0,%i2,%i4	! f00053bc b936001a
	or %g0,0,%i4	! f00053c0 b8102000
	sub %g0,%g2,%g2	! f00053c4 84200002
	ba Lf00053dc	! f00053c8 10800005
	srl %i0,%g2,%i5	! f00053cc bb360002
Lf00053d0:
	sll %i0,%g2,%g3	! f00053d0 872e0002
	srl %i1,%i2,%g2	! f00053d4 8536401a
	or %g2,%g3,%i5	! f00053d8 ba108003
Lf00053dc:
	or %g0,%i4,%i0	! f00053dc b010001c
	or %g0,%i5,%i1	! f00053e0 b210001d
Lf00053e4:
	jmpl %i7+8,%g0	! f00053e4 81c7e008
	restore %g0,%g0,%g0	! f00053e8 81e80000
__ashldi3:
	save %sp,-104,%sp	! f00053ec 9de3bf98
	subcc %i2,0,%g0	! f00053f0 80a6a000
	be Lf0005430	! f00053f4 0280000f
	or %g0,32,%g2	! f00053f8 84102020
	sub %g2,%i2,%g2	! f00053fc 8420801a
	subcc %g2,0,%g0	! f0005400 80a0a000
	bg Lf000541c	! f0005404 14800006
	sll %i1,%i2,%i5	! f0005408 bb2e401a
	or %g0,0,%i5	! f000540c ba102000
	sub %g0,%g2,%g2	! f0005410 84200002
	ba Lf0005428	! f0005414 10800005
	sll %i1,%g2,%i4	! f0005418 b92e4002
Lf000541c:
	srl %i1,%g2,%g3	! f000541c 87364002
	sll %i0,%i2,%g2	! f0005420 852e001a
	or %g2,%g3,%i4	! f0005424 b8108003
Lf0005428:
	or %g0,%i4,%i0	! f0005428 b010001c
	or %g0,%i5,%i1	! f000542c b210001d
Lf0005430:
	jmpl %i7+8,%g0	! f0005430 81c7e008
	restore %g0,%g0,%g0	! f0005434 81e80000
__ashrdi3:
	save %sp,-104,%sp	! f0005438 9de3bf98
	subcc %i2,0,%g0	! f000543c 80a6a000
	be Lf000547c	! f0005440 0280000f
	or %g0,32,%g2	! f0005444 84102020
	sub %g2,%i2,%g2	! f0005448 8420801a
	subcc %g2,0,%g0	! f000544c 80a0a000
	bg Lf0005468	! f0005450 14800006
	sra %i0,%i2,%i4	! f0005454 b93e001a
	sra %i0,31,%i4	! f0005458 b93e201f
	sub %g0,%g2,%g2	! f000545c 84200002
	ba Lf0005474	! f0005460 10800005
	sra %i0,%g2,%i5	! f0005464 bb3e0002
Lf0005468:
	sll %i0,%g2,%g3	! f0005468 872e0002
	srl %i1,%i2,%g2	! f000546c 8536401a
	or %g2,%g3,%i5	! f0005470 ba108003
Lf0005474:
	or %g0,%i4,%i0	! f0005474 b010001c
	or %g0,%i5,%i1	! f0005478 b210001d
Lf000547c:
	jmpl %i7+8,%g0	! f000547c 81c7e008
	restore %g0,%g0,%g0	! f0005480 81e80000
__ffsdi2:
	save %sp,-104,%sp	! f0005484 9de3bf98
	or %g0,0,%l0	! f0005488 a0102000
	call _ffs	! f000548c 40000ac8
	or %g0,%i1,%o0	! f0005490 90100019
	orcc %o0,%g0,%l1	! f0005494 a2920000
	bne Lf00054b4	! f0005498 12800007
	nop	! f000549c 01000000
	call _ffs	! f00054a0 40000ac3
	or %g0,%i0,%o0	! f00054a4 90100018
	orcc %o0,%g0,%l1	! f00054a8 a2920000
	bne,a Lf00054b4	! f00054ac 32800002
	add %l1,32,%l1	! f00054b0 a2046020
Lf00054b4:
	or %g0,%l0,%i0	! f00054b4 b0100010
	or %g0,%l1,%i1	! f00054b8 b2100011
	jmpl %i7+8,%g0	! f00054bc 81c7e008
	restore %g0,%g0,%g0	! f00054c0 81e80000
__muldi3:
	save %sp,-104,%sp	! f00054c4 9de3bf98
	or %g0,%i0,%i4	! f00054c8 b8100018
	or %g0,%i1,%i5	! f00054cc ba100019
	or %g0,%i5,%l6	! f00054d0 ac10001d
	sethi %hi(0xfc00),%o0	! f00054d4 1100003f
	or %o0,1023,%i1	! f00054d8 b21223ff
	and %l6,%i1,%l0	! f00054dc a00d8019
	or %g0,%l0,%o0	! f00054e0 90100010
	or %g0,%i3,%l7	! f00054e4 ae10001b
	and %l7,%i1,%l1	! f00054e8 a20dc019
	call .umul	! f00054ec 40000405
	or %g0,%l1,%o1	! f00054f0 92100011
	or %g0,%o0,%l3	! f00054f4 a6100008
	or %g0,%l0,%o0	! f00054f8 90100010
	srl %l7,16,%l2	! f00054fc a535e010
	call .umul	! f0005500 40000400
	or %g0,%l2,%o1	! f0005504 92100012
	or %g0,%o0,%i0	! f0005508 b0100008
	srl %l6,16,%l0	! f000550c a135a010
	or %g0,%l0,%o0	! f0005510 90100010
	call .umul	! f0005514 400003fb
	or %g0,%l1,%o1	! f0005518 92100011
	or %g0,%o0,%l1	! f000551c a2100008
	or %g0,%l0,%o0	! f0005520 90100010
	call .umul	! f0005524 400003f7
	or %g0,%l2,%o1	! f0005528 92100012
	or %g0,%o0,%o1	! f000552c 92100008
	srl %l3,16,%o0	! f0005530 9134e010
	add %i0,%o0,%i0	! f0005534 b0060008
	add %i0,%l1,%i0	! f0005538 b0060011
	subcc %i0,%l1,%g0	! f000553c 80a60011
	bcc Lf000554c	! f0005540 1a800003
	sethi %hi(0x10000),%o0	! f0005544 11000040
	add %o1,%o0,%o1	! f0005548 92024008
Lf000554c:
	srl %i0,16,%o0	! f000554c 91362010
	add %o1,%o0,%l4	! f0005550 a8024008
	and %i0,%i1,%o0	! f0005554 900e0019
	sll %o0,16,%o0	! f0005558 912a2010
	and %l3,%i1,%o1	! f000555c 920cc019
	add %o0,%o1,%l5	! f0005560 aa020009
	or %g0,%l4,%i0	! f0005564 b0100014
	or %g0,%l5,%i1	! f0005568 b2100015
	or %g0,%l6,%o0	! f000556c 90100016
	call .umul	! f0005570 400003e4
	or %g0,%i2,%o1	! f0005574 9210001a
	or %g0,%o0,%l0	! f0005578 a0100008
	or %g0,%i4,%o0	! f000557c 9010001c
	call .umul	! f0005580 400003e0
	or %g0,%l7,%o1	! f0005584 92100017
	add %l0,%o0,%l0	! f0005588 a0040008
	add %l4,%l0,%i0	! f000558c b0050010
	jmpl %i7+8,%g0	! f0005590 81c7e008
	restore %g0,%g0,%g0	! f0005594 81e80000
__udivmoddi4:
Lf0005598:
	save %sp,-120,%sp	! f0005598 9de3bf88
	or %g0,%i4,%i5	! f000559c ba10001c
	or %g0,%i3,%l5	! f00055a0 aa10001b
	subcc %i2,0,%g0	! f00055a4 80a6a000
	bne Lf00059d4	! f00055a8 1280010b
	or %g0,%i1,%i3	! f00055ac b6100019
	subcc %l5,%i0,%g0	! f00055b0 80a54018
	bleu Lf000572c	! f00055b4 0880005e
	sethi %hi(0xfc00),%o0	! f00055b8 1100003f
	or %o0,1023,%o0	! f00055bc 901223ff
	subcc %l5,%o0,%g0	! f00055c0 80a54008
	bgu Lf00055dc	! f00055c4 18800006
	or %g0,%l5,%o1	! f00055c8 92100015
	subcc %l5,256,%g0	! f00055cc 80a56100
	addx %g0,-1,%o0	! f00055d0 90403fff
	ba Lf00055f4	! f00055d4 10800008
	and %o0,8,%o2	! f00055d8 940a2008
Lf00055dc:
	sethi %hi(0xfffc00),%o0	! f00055dc 11003fff
	or %o0,1023,%o0	! f00055e0 901223ff
	subcc %l5,%o0,%g0	! f00055e4 80a54008
	bgu Lf00055f4	! f00055e8 18800003
	or %g0,24,%o2	! f00055ec 94102018
	or %g0,16,%o2	! f00055f0 94102010
Lf00055f4:
	srl %o1,%o2,%o0	! f00055f4 9132400a
	sethi %hi(Lclz),%o1	! f00055f8 133c03d2
	or %o1,%lo(Lclz),%o1	! f00055fc 92126298
	ldub [%o0+%o1],%o0	! f0005600 d00a0009
	add %o0,%o2,%o0	! f0005604 9002000a
	or %g0,32,%o2	! f0005608 94102020
	subcc %o2,%o0,%l7	! f000560c aea28008
	be Lf000562c	! f0005610 02800007
	sub %o2,%l7,%o0	! f0005614 90228017
	sll %l5,%l7,%l5	! f0005618 ab2d4017
	sll %i0,%l7,%o1	! f000561c 932e0017
	srl %i3,%o0,%o0	! f0005620 9136c008
	or %o1,%o0,%i0	! f0005624 b0124008
	sll %i3,%l7,%i3	! f0005628 b72ec017
Lf000562c:
	or %g0,%i0,%o0	! f000562c 90100018
	srl %l5,16,%l3	! f0005630 a7356010
	or %g0,%l3,%o1	! f0005634 92100013
	sethi %hi(0xfc00),%o2	! f0005638 1500003f
	or %o2,1023,%o2	! f000563c 9412a3ff
	call .urem	! f0005640 40000498
	and %l5,%o2,%l4	! f0005644 a80d400a
	or %g0,%o0,%l0	! f0005648 a0100008
	or %g0,%i0,%o0	! f000564c 90100018
	call .udiv	! f0005650 400003ec
	or %g0,%l3,%o1	! f0005654 92100013
	or %g0,%o0,%l2	! f0005658 a4100008
	call .umul	! f000565c 400003a9
	or %g0,%l4,%o1	! f0005660 92100014
	or %g0,%o0,%o2	! f0005664 94100008
	sll %l0,16,%o1	! f0005668 932c2010
	srl %i3,16,%o0	! f000566c 9136e010
	or %o1,%o0,%l0	! f0005670 a0124008
	subcc %l0,%o2,%g0	! f0005674 80a4000a
	bcc,a Lf00056a8	! f0005678 3a80000c
	sub %l0,%o2,%l0	! f000567c a024000a
	add %l0,%l5,%l0	! f0005680 a0040015
	subcc %l0,%l5,%g0	! f0005684 80a40015
	bcs Lf00056a4	! f0005688 0a800007
	add %l2,-1,%l2	! f000568c a404bfff
	subcc %l0,%o2,%g0	! f0005690 80a4000a
	bcc,a Lf00056a8	! f0005694 3a800005
	sub %l0,%o2,%l0	! f0005698 a024000a
	add %l2,-1,%l2	! f000569c a404bfff
	add %l0,%l5,%l0	! f00056a0 a0040015
Lf00056a4:
	sub %l0,%o2,%l0	! f00056a4 a024000a
Lf00056a8:
	or %g0,%l0,%o0	! f00056a8 90100010
	call .urem	! f00056ac 4000047d
	or %g0,%l3,%o1	! f00056b0 92100013
	or %g0,%o0,%l1	! f00056b4 a2100008
	or %g0,%l0,%o0	! f00056b8 90100010
	call .udiv	! f00056bc 400003d1
	or %g0,%l3,%o1	! f00056c0 92100013
	or %g0,%o0,%l0	! f00056c4 a0100008
	call .umul	! f00056c8 4000038e
	or %g0,%l4,%o1	! f00056cc 92100014
	or %g0,%o0,%o2	! f00056d0 94100008
	sll %l1,16,%o1	! f00056d4 932c6010
	sethi %hi(0xfc00),%o0	! f00056d8 1100003f
	or %o0,1023,%o0	! f00056dc 901223ff
	and %i3,%o0,%o0	! f00056e0 900ec008
	or %o1,%o0,%l1	! f00056e4 a2124008
	subcc %l1,%o2,%g0	! f00056e8 80a4400a
	bcc,a Lf000571c	! f00056ec 3a80000c
	sll %l2,16,%o0	! f00056f0 912ca010
	add %l1,%l5,%l1	! f00056f4 a2044015
	subcc %l1,%l5,%g0	! f00056f8 80a44015
	bcs Lf0005718	! f00056fc 0a800007
	add %l0,-1,%l0	! f0005700 a0043fff
	subcc %l1,%o2,%g0	! f0005704 80a4400a
	bcc Lf000571c	! f0005708 1a800005
	sll %l2,16,%o0	! f000570c 912ca010
	add %l0,-1,%l0	! f0005710 a0043fff
	add %l1,%l5,%l1	! f0005714 a2044015
Lf0005718:
	sll %l2,16,%o0	! f0005718 912ca010
Lf000571c:
	or %o0,%l0,%i1	! f000571c b2120010
	sub %l1,%o2,%i3	! f0005720 b624400a
	ba Lf00059bc	! f0005724 108000a6
	or %g0,0,%l6	! f0005728 ac102000
Lf000572c:
	subcc %l5,0,%g0	! f000572c 80a56000
	bne Lf0005750	! f0005730 12800008
	or %o0,1023,%o0	! f0005734 901223ff
	or %g0,1,%o0	! f0005738 90102001
	call .udiv	! f000573c 400003b1
	or %g0,0,%o1	! f0005740 92102000
	or %g0,%o0,%l5	! f0005744 aa100008
	sethi %hi(0xfc00),%o0	! f0005748 1100003f
	or %o0,1023,%o0	! f000574c 901223ff
Lf0005750:
	subcc %l5,%o0,%g0	! f0005750 80a54008
	bgu Lf000576c	! f0005754 18800006
	or %g0,%l5,%o1	! f0005758 92100015
	subcc %l5,256,%g0	! f000575c 80a56100
	addx %g0,-1,%o0	! f0005760 90403fff
	ba Lf0005784	! f0005764 10800008
	and %o0,8,%o2	! f0005768 940a2008
Lf000576c:
	sethi %hi(0xfffc00),%o0	! f000576c 11003fff
	or %o0,1023,%o0	! f0005770 901223ff
	subcc %l5,%o0,%g0	! f0005774 80a54008
	bgu Lf0005784	! f0005778 18800003
	or %g0,24,%o2	! f000577c 94102018
	or %g0,16,%o2	! f0005780 94102010
Lf0005784:
	srl %o1,%o2,%o0	! f0005784 9132400a
	sethi %hi(Lclz),%o1	! f0005788 133c03d2
	or %o1,%lo(Lclz),%o1	! f000578c 92126298
	ldub [%o0+%o1],%o0	! f0005790 d00a0009
	add %o0,%o2,%o0	! f0005794 9002000a
	or %g0,32,%o1	! f0005798 92102020
	subcc %o1,%o0,%l7	! f000579c aea24008
	bne Lf00057b4	! f00057a0 12800005
	sub %o1,%l7,%i4	! f00057a4 b8224017
	sub %i0,%l5,%i0	! f00057a8 b0260015
	ba Lf00058c4	! f00057ac 10800046
	or %g0,1,%l6	! f00057b0 ac102001
Lf00057b4:
	sll %l5,%l7,%l5	! f00057b4 ab2d4017
	srl %i0,%i4,%l2	! f00057b8 a536001c
	sll %i0,%l7,%o1	! f00057bc 932e0017
	srl %i3,%i4,%o0	! f00057c0 9136c01c
	or %o1,%o0,%i0	! f00057c4 b0124008
	sll %i3,%l7,%i3	! f00057c8 b72ec017
	srl %l5,16,%l3	! f00057cc a7356010
	or %g0,%l2,%o0	! f00057d0 90100012
	or %g0,%l3,%o1	! f00057d4 92100013
	sethi %hi(0xfc00),%o2	! f00057d8 1500003f
	or %o2,1023,%o2	! f00057dc 9412a3ff
	call .urem	! f00057e0 40000430
	and %l5,%o2,%l4	! f00057e4 a80d400a
	or %g0,%o0,%l1	! f00057e8 a2100008
	or %g0,%l2,%o0	! f00057ec 90100012
	call .udiv	! f00057f0 40000384
	or %g0,%l3,%o1	! f00057f4 92100013
	or %g0,%o0,%l2	! f00057f8 a4100008
	call .umul	! f00057fc 40000341
	or %g0,%l4,%o1	! f0005800 92100014
	or %g0,%o0,%o2	! f0005804 94100008
	sll %l1,16,%o1	! f0005808 932c6010
	srl %i0,16,%o0	! f000580c 91362010
	or %o1,%o0,%l1	! f0005810 a2124008
	subcc %l1,%o2,%g0	! f0005814 80a4400a
	bcc,a Lf0005848	! f0005818 3a80000c
	sub %l1,%o2,%l1	! f000581c a224400a
	add %l1,%l5,%l1	! f0005820 a2044015
	subcc %l1,%l5,%g0	! f0005824 80a44015
	bcs Lf0005844	! f0005828 0a800007
	add %l2,-1,%l2	! f000582c a404bfff
	subcc %l1,%o2,%g0	! f0005830 80a4400a
	bcc,a Lf0005848	! f0005834 3a800005
	sub %l1,%o2,%l1	! f0005838 a224400a
	add %l2,-1,%l2	! f000583c a404bfff
	add %l1,%l5,%l1	! f0005840 a2044015
Lf0005844:
	sub %l1,%o2,%l1	! f0005844 a224400a
Lf0005848:
	or %g0,%l1,%o0	! f0005848 90100011
	call .urem	! f000584c 40000415
	or %g0,%l3,%o1	! f0005850 92100013
	or %g0,%o0,%l0	! f0005854 a0100008
	or %g0,%l1,%o0	! f0005858 90100011
	call .udiv	! f000585c 40000369
	or %g0,%l3,%o1	! f0005860 92100013
	or %g0,%o0,%l1	! f0005864 a2100008
	call .umul	! f0005868 40000326
	or %g0,%l4,%o1	! f000586c 92100014
	or %g0,%o0,%o2	! f0005870 94100008
	sll %l0,16,%o1	! f0005874 932c2010
	sethi %hi(0xfc00),%o0	! f0005878 1100003f
	or %o0,1023,%o0	! f000587c 901223ff
	and %i0,%o0,%o0	! f0005880 900e0008
	or %o1,%o0,%l0	! f0005884 a0124008
	subcc %l0,%o2,%g0	! f0005888 80a4000a
	bcc,a Lf00058bc	! f000588c 3a80000c
	sll %l2,16,%o0	! f0005890 912ca010
	add %l0,%l5,%l0	! f0005894 a0040015
	subcc %l0,%l5,%g0	! f0005898 80a40015
	bcs Lf00058b8	! f000589c 0a800007
	add %l1,-1,%l1	! f00058a0 a2047fff
	subcc %l0,%o2,%g0	! f00058a4 80a4000a
	bcc Lf00058bc	! f00058a8 1a800005
	sll %l2,16,%o0	! f00058ac 912ca010
	add %l1,-1,%l1	! f00058b0 a2047fff
	add %l0,%l5,%l0	! f00058b4 a0040015
Lf00058b8:
	sll %l2,16,%o0	! f00058b8 912ca010
Lf00058bc:
	or %o0,%l1,%l6	! f00058bc ac120011
	sub %l0,%o2,%i0	! f00058c0 b024000a
Lf00058c4:
	or %g0,%i0,%o0	! f00058c4 90100018
	srl %l5,16,%l3	! f00058c8 a7356010
	or %g0,%l3,%o1	! f00058cc 92100013
	sethi %hi(0xfc00),%o2	! f00058d0 1500003f
	or %o2,1023,%o2	! f00058d4 9412a3ff
	call .urem	! f00058d8 400003f2
	and %l5,%o2,%l4	! f00058dc a80d400a
	or %g0,%o0,%l0	! f00058e0 a0100008
	or %g0,%i0,%o0	! f00058e4 90100018
	call .udiv	! f00058e8 40000346
	or %g0,%l3,%o1	! f00058ec 92100013
	or %g0,%o0,%l2	! f00058f0 a4100008
	call .umul	! f00058f4 40000303
	or %g0,%l4,%o1	! f00058f8 92100014
	or %g0,%o0,%o2	! f00058fc 94100008
	sll %l0,16,%o1	! f0005900 932c2010
	srl %i3,16,%o0	! f0005904 9136e010
	or %o1,%o0,%l0	! f0005908 a0124008
	subcc %l0,%o2,%g0	! f000590c 80a4000a
	bcc,a Lf0005940	! f0005910 3a80000c
	sub %l0,%o2,%l0	! f0005914 a024000a
	add %l0,%l5,%l0	! f0005918 a0040015
	subcc %l0,%l5,%g0	! f000591c 80a40015
	bcs Lf000593c	! f0005920 0a800007
	add %l2,-1,%l2	! f0005924 a404bfff
	subcc %l0,%o2,%g0	! f0005928 80a4000a
	bcc,a Lf0005940	! f000592c 3a800005
	sub %l0,%o2,%l0	! f0005930 a024000a
	add %l2,-1,%l2	! f0005934 a404bfff
	add %l0,%l5,%l0	! f0005938 a0040015
Lf000593c:
	sub %l0,%o2,%l0	! f000593c a024000a
Lf0005940:
	or %g0,%l0,%o0	! f0005940 90100010
	call .urem	! f0005944 400003d7
	or %g0,%l3,%o1	! f0005948 92100013
	or %g0,%o0,%l1	! f000594c a2100008
	or %g0,%l0,%o0	! f0005950 90100010
	call .udiv	! f0005954 4000032b
	or %g0,%l3,%o1	! f0005958 92100013
	or %g0,%o0,%l0	! f000595c a0100008
	call .umul	! f0005960 400002e8
	or %g0,%l4,%o1	! f0005964 92100014
	or %g0,%o0,%o2	! f0005968 94100008
	sll %l1,16,%o1	! f000596c 932c6010
	sethi %hi(0xfc00),%o0	! f0005970 1100003f
	or %o0,1023,%o0	! f0005974 901223ff
	and %i3,%o0,%o0	! f0005978 900ec008
	or %o1,%o0,%l1	! f000597c a2124008
	subcc %l1,%o2,%g0	! f0005980 80a4400a
	bcc,a Lf00059b4	! f0005984 3a80000c
	sll %l2,16,%o0	! f0005988 912ca010
	add %l1,%l5,%l1	! f000598c a2044015
	subcc %l1,%l5,%g0	! f0005990 80a44015
	bcs Lf00059b0	! f0005994 0a800007
	add %l0,-1,%l0	! f0005998 a0043fff
	subcc %l1,%o2,%g0	! f000599c 80a4400a
	bcc Lf00059b4	! f00059a0 1a800005
	sll %l2,16,%o0	! f00059a4 912ca010
	add %l0,-1,%l0	! f00059a8 a0043fff
	add %l1,%l5,%l1	! f00059ac a2044015
Lf00059b0:
	sll %l2,16,%o0	! f00059b0 912ca010
Lf00059b4:
	or %o0,%l0,%i1	! f00059b4 b2120010
	sub %l1,%o2,%i3	! f00059b8 b624400a
Lf00059bc:
	subcc %i5,0,%g0	! f00059bc 80a76000
	be Lf0005ca4	! f00059c0 028000b9
	srl %i3,%l7,%i3	! f00059c4 b736c017
	st %i3,[%fp-20]	! f00059c8 f627bfec
	ba Lf0005c9c	! f00059cc 108000b4
	st %g0,[%fp-24]	! f00059d0 c027bfe8
Lf00059d4:
	subcc %i2,%i0,%g0	! f00059d4 80a68018
	bleu Lf00059f4	! f00059d8 08800007
	or %g0,0,%i1	! f00059dc b2102000
	subcc %i5,0,%g0	! f00059e0 80a76000
	be Lf0005ca4	! f00059e4 028000b0
	or %g0,0,%l6	! f00059e8 ac102000
	ba Lf0005c98	! f00059ec 108000ab
	st %i3,[%fp-20]	! f00059f0 f627bfec
Lf00059f4:
	sethi %hi(0xfc00),%o0	! f00059f4 1100003f
	or %o0,1023,%o0	! f00059f8 901223ff
	subcc %i2,%o0,%g0	! f00059fc 80a68008
	bgu Lf0005a18	! f0005a00 18800006
	or %g0,%i2,%o1	! f0005a04 9210001a
	subcc %i2,256,%g0	! f0005a08 80a6a100
	addx %g0,-1,%o0	! f0005a0c 90403fff
	ba Lf0005a30	! f0005a10 10800008
	and %o0,8,%o2	! f0005a14 940a2008
Lf0005a18:
	sethi %hi(0xfffc00),%o0	! f0005a18 11003fff
	or %o0,1023,%o0	! f0005a1c 901223ff
	subcc %i2,%o0,%g0	! f0005a20 80a68008
	bgu Lf0005a30	! f0005a24 18800003
	or %g0,24,%o2	! f0005a28 94102018
	or %g0,16,%o2	! f0005a2c 94102010
Lf0005a30:
	srl %o1,%o2,%o0	! f0005a30 9132400a
	sethi %hi(Lclz),%o1	! f0005a34 133c03d2
	or %o1,%lo(Lclz),%o1	! f0005a38 92126298
	ldub [%o0+%o1],%o0	! f0005a3c d00a0009
	add %o0,%o2,%o0	! f0005a40 9002000a
	or %g0,32,%o1	! f0005a44 92102020
	subcc %o1,%o0,%l7	! f0005a48 aea24008
	bne Lf0005a90	! f0005a4c 12800011
	sub %o1,%l7,%i4	! f0005a50 b8224017
	subcc %i0,%i2,%g0	! f0005a54 80a6001a
	bgu Lf0005a68	! f0005a58 18800004
	subcc %i3,%l5,%g0	! f0005a5c 80a6c015
	bcs Lf0005a7c	! f0005a60 0a800007
	or %g0,0,%i1	! f0005a64 b2102000
Lf0005a68:
	or %g0,1,%i1	! f0005a68 b2102001
	sub %i3,%l5,%o0	! f0005a6c 9026c015
	subcc %i3,%o0,%g0	! f0005a70 80a6c008
	subx %i0,%i2,%i0	! f0005a74 b066001a
	or %g0,%o0,%i3	! f0005a78 b6100008
Lf0005a7c:
	subcc %i5,0,%g0	! f0005a7c 80a76000
	be Lf0005ca4	! f0005a80 02800089
	or %g0,0,%l6	! f0005a84 ac102000
	ba Lf0005c98	! f0005a88 10800084
	st %i3,[%fp-20]	! f0005a8c f627bfec
Lf0005a90:
	sll %i2,%l7,%o1	! f0005a90 932e8017
	srl %l5,%i4,%o0	! f0005a94 9135401c
	or %o1,%o0,%i2	! f0005a98 b4124008
	sll %l5,%l7,%l5	! f0005a9c ab2d4017
	srl %i0,%i4,%l2	! f0005aa0 a536001c
	sll %i0,%l7,%o1	! f0005aa4 932e0017
	srl %i3,%i4,%o0	! f0005aa8 9136c01c
	or %o1,%o0,%i0	! f0005aac b0124008
	sll %i3,%l7,%i3	! f0005ab0 b72ec017
	srl %i2,16,%l3	! f0005ab4 a736a010
	or %g0,%l2,%o0	! f0005ab8 90100012
	or %g0,%l3,%o1	! f0005abc 92100013
	sethi %hi(0xfc00),%o2	! f0005ac0 1500003f
	or %o2,1023,%o2	! f0005ac4 9412a3ff
	call .urem	! f0005ac8 40000376
	and %i2,%o2,%l4	! f0005acc a80e800a
	or %g0,%o0,%l0	! f0005ad0 a0100008
	or %g0,%l2,%o0	! f0005ad4 90100012
	call .udiv	! f0005ad8 400002ca
	or %g0,%l3,%o1	! f0005adc 92100013
	or %g0,%o0,%l2	! f0005ae0 a4100008
	call .umul	! f0005ae4 40000287
	or %g0,%l4,%o1	! f0005ae8 92100014
	or %g0,%o0,%o2	! f0005aec 94100008
	sll %l0,16,%o1	! f0005af0 932c2010
	srl %i0,16,%o0	! f0005af4 91362010
	or %o1,%o0,%l0	! f0005af8 a0124008
	subcc %l0,%o2,%g0	! f0005afc 80a4000a
	bcc,a Lf0005b30	! f0005b00 3a80000c
	sub %l0,%o2,%l0	! f0005b04 a024000a
	add %l0,%i2,%l0	! f0005b08 a004001a
	subcc %l0,%i2,%g0	! f0005b0c 80a4001a
	bcs Lf0005b2c	! f0005b10 0a800007
	add %l2,-1,%l2	! f0005b14 a404bfff
	subcc %l0,%o2,%g0	! f0005b18 80a4000a
	bcc,a Lf0005b30	! f0005b1c 3a800005
	sub %l0,%o2,%l0	! f0005b20 a024000a
	add %l2,-1,%l2	! f0005b24 a404bfff
	add %l0,%i2,%l0	! f0005b28 a004001a
Lf0005b2c:
	sub %l0,%o2,%l0	! f0005b2c a024000a
Lf0005b30:
	or %g0,%l0,%o0	! f0005b30 90100010
	call .urem	! f0005b34 4000035b
	or %g0,%l3,%o1	! f0005b38 92100013
	or %g0,%o0,%l1	! f0005b3c a2100008
	or %g0,%l0,%o0	! f0005b40 90100010
	call .udiv	! f0005b44 400002af
	or %g0,%l3,%o1	! f0005b48 92100013
	or %g0,%o0,%l0	! f0005b4c a0100008
	call .umul	! f0005b50 4000026c
	or %g0,%l4,%o1	! f0005b54 92100014
	or %g0,%o0,%o2	! f0005b58 94100008
	sll %l1,16,%o1	! f0005b5c 932c6010
	sethi %hi(0xfc00),%o0	! f0005b60 1100003f
	or %o0,1023,%o0	! f0005b64 901223ff
	and %i0,%o0,%o0	! f0005b68 900e0008
	or %o1,%o0,%l1	! f0005b6c a2124008
	subcc %l1,%o2,%g0	! f0005b70 80a4400a
	bcc,a Lf0005ba4	! f0005b74 3a80000c
	sll %l2,16,%o0	! f0005b78 912ca010
	add %l1,%i2,%l1	! f0005b7c a204401a
	subcc %l1,%i2,%g0	! f0005b80 80a4401a
	bcs Lf0005ba0	! f0005b84 0a800007
	add %l0,-1,%l0	! f0005b88 a0043fff
	subcc %l1,%o2,%g0	! f0005b8c 80a4400a
	bcc Lf0005ba4	! f0005b90 1a800005
	sll %l2,16,%o0	! f0005b94 912ca010
	add %l0,-1,%l0	! f0005b98 a0043fff
	add %l1,%i2,%l1	! f0005b9c a204401a
Lf0005ba0:
	sll %l2,16,%o0	! f0005ba0 912ca010
Lf0005ba4:
	or %o0,%l0,%i1	! f0005ba4 b2120010
	sub %l1,%o2,%i0	! f0005ba8 b024400a
	sethi %hi(0xfc00),%o0	! f0005bac 1100003f
	or %o0,1023,%l6	! f0005bb0 ac1223ff
	and %i1,%l6,%l0	! f0005bb4 a00e4016
	or %g0,%l0,%o0	! f0005bb8 90100010
	and %l5,%l6,%l1	! f0005bbc a20d4016
	call .umul	! f0005bc0 40000250
	or %g0,%l1,%o1	! f0005bc4 92100011
	or %g0,%o0,%l3	! f0005bc8 a6100008
	or %g0,%l0,%o0	! f0005bcc 90100010
	srl %l5,16,%l2	! f0005bd0 a5356010
	call .umul	! f0005bd4 4000024b
	or %g0,%l2,%o1	! f0005bd8 92100012
	or %g0,%o0,%l4	! f0005bdc a8100008
	srl %i1,16,%l0	! f0005be0 a1366010
	or %g0,%l0,%o0	! f0005be4 90100010
	call .umul	! f0005be8 40000246
	or %g0,%l1,%o1	! f0005bec 92100011
	or %g0,%o0,%l1	! f0005bf0 a2100008
	or %g0,%l0,%o0	! f0005bf4 90100010
	call .umul	! f0005bf8 40000242
	or %g0,%l2,%o1	! f0005bfc 92100012
	or %g0,%o0,%o1	! f0005c00 92100008
	srl %l3,16,%o0	! f0005c04 9134e010
	add %l4,%o0,%l4	! f0005c08 a8050008
	add %l4,%l1,%l4	! f0005c0c a8050011
	subcc %l4,%l1,%g0	! f0005c10 80a50011
	bcc Lf0005c20	! f0005c14 1a800003
	sethi %hi(0x10000),%o0	! f0005c18 11000040
	add %o1,%o0,%o1	! f0005c1c 92024008
Lf0005c20:
	srl %l4,16,%o0	! f0005c20 91352010
	add %o1,%o0,%o2	! f0005c24 94024008
	and %l4,%l6,%o0	! f0005c28 900d0016
	sll %o0,16,%o0	! f0005c2c 912a2010
	and %l3,%l6,%o1	! f0005c30 920cc016
	subcc %o2,%i0,%g0	! f0005c34 80a28018
	bgu Lf0005c58	! f0005c38 18800008
	add %o0,%o1,%o1	! f0005c3c 92020009
	subcc %o2,%i0,%g0	! f0005c40 80a28018
	bne Lf0005c70	! f0005c44 1280000b
	subcc %i5,0,%g0	! f0005c48 80a76000
	subcc %o1,%i3,%g0	! f0005c4c 80a2401b
	bleu Lf0005c70	! f0005c50 08800008
	subcc %i5,0,%g0	! f0005c54 80a76000
Lf0005c58:
	add %i1,-1,%i1	! f0005c58 b2067fff
	sub %o1,%l5,%o0	! f0005c5c 90224015
	subcc %o1,%o0,%g0	! f0005c60 80a24008
	subx %o2,%i2,%o2	! f0005c64 9462801a
	or %g0,%o0,%o1	! f0005c68 92100008
	subcc %i5,0,%g0	! f0005c6c 80a76000
Lf0005c70:
	be Lf0005ca4	! f0005c70 0280000d
	or %g0,0,%l6	! f0005c74 ac102000
	sub %i3,%o1,%o0	! f0005c78 9026c009
	subcc %i3,%o0,%g0	! f0005c7c 80a6c008
	subx %i0,%o2,%i0	! f0005c80 b066000a
	sll %i0,%i4,%o1	! f0005c84 932e001c
	srl %o0,%l7,%o0	! f0005c88 91320017
	or %o1,%o0,%o1	! f0005c8c 92124008
	st %o1,[%fp-20]	! f0005c90 d227bfec
	srl %i0,%l7,%i0	! f0005c94 b1360017
Lf0005c98:
	st %i0,[%fp-24]	! f0005c98 f027bfe8
Lf0005c9c:
	ldd [%fp-24],%o4	! f0005c9c d81fbfe8
	std %o4,[%i5+%g0]	! f0005ca0 d83f4000
Lf0005ca4:
	st %i1,[%fp-12]	! f0005ca4 f227bff4
	st %l6,[%fp-16]	! f0005ca8 ec27bff0
	ldd [%fp-16],%i0	! f0005cac f01fbff0
	jmpl %i7+8,%g0	! f0005cb0 81c7e008
	restore %g0,%g0,%g0	! f0005cb4 81e80000
__divdi3:
	save %sp,-104,%sp	! f0005cb8 9de3bf98
	subcc %i0,0,%g0	! f0005cbc 80a62000
	bge Lf0005ce0	! f0005cc0 16800008
	or %g0,0,%l0	! f0005cc4 a0102000
	or %g0,%i0,%o0	! f0005cc8 90100018
	or %g0,%i1,%o1	! f0005ccc 92100019
	call Lf000532c	! f0005cd0 7ffffd97
	or %g0,-1,%l0	! f0005cd4 a0103fff
	or %g0,%o0,%i0	! f0005cd8 b0100008
	or %g0,%o1,%i1	! f0005cdc b2100009
Lf0005ce0:
	subcc %i2,0,%g0	! f0005ce0 80a6a000
	bge Lf0005d04	! f0005ce4 16800008
	nop	! f0005ce8 01000000
	or %g0,%i2,%o0	! f0005cec 9010001a
	or %g0,%i3,%o1	! f0005cf0 9210001b
	call Lf000532c	! f0005cf4 7ffffd8e
	xnor %g0,%l0,%l0	! f0005cf8 a0380010
	or %g0,%o0,%i2	! f0005cfc b4100008
	or %g0,%o1,%i3	! f0005d00 b6100009
Lf0005d04:
	or %g0,%i0,%o0	! f0005d04 90100018
	or %g0,%i1,%o1	! f0005d08 92100019
	or %g0,%i2,%o2	! f0005d0c 9410001a
	or %g0,%i3,%o3	! f0005d10 9610001b
	call Lf0005598	! f0005d14 7ffffe21
	or %g0,0,%o4	! f0005d18 98102000
	subcc %l0,0,%g0	! f0005d1c 80a42000
	be Lf0005d30	! f0005d20 02800004
	nop	! f0005d24 01000000
	call Lf000532c	! f0005d28 7ffffd81
	nop	! f0005d2c 01000000
Lf0005d30:
	or %g0,%o0,%i0	! f0005d30 b0100008
	or %g0,%o1,%i1	! f0005d34 b2100009
	jmpl %i7+8,%g0	! f0005d38 81c7e008
	restore %g0,%g0,%g0	! f0005d3c 81e80000
__moddi3:
	save %sp,-112,%sp	! f0005d40 9de3bf90
	subcc %i0,0,%g0	! f0005d44 80a62000
	bge Lf0005d68	! f0005d48 16800008
	or %g0,0,%l0	! f0005d4c a0102000
	or %g0,%i0,%o0	! f0005d50 90100018
	or %g0,%i1,%o1	! f0005d54 92100019
	call Lf000532c	! f0005d58 7ffffd75
	or %g0,-1,%l0	! f0005d5c a0103fff
	or %g0,%o0,%i0	! f0005d60 b0100008
	or %g0,%o1,%i1	! f0005d64 b2100009
Lf0005d68:
	subcc %i2,0,%g0	! f0005d68 80a6a000
	bge Lf0005d8c	! f0005d6c 16800008
	nop	! f0005d70 01000000
	or %g0,%i2,%o0	! f0005d74 9010001a
	or %g0,%i3,%o1	! f0005d78 9210001b
	call Lf000532c	! f0005d7c 7ffffd6c
	nop	! f0005d80 01000000
	or %g0,%o0,%i2	! f0005d84 b4100008
	or %g0,%o1,%i3	! f0005d88 b6100009
Lf0005d8c:
	or %g0,%i0,%o0	! f0005d8c 90100018
	or %g0,%i1,%o1	! f0005d90 92100019
	or %g0,%i2,%o2	! f0005d94 9410001a
	or %g0,%i3,%o3	! f0005d98 9610001b
	call Lf0005598	! f0005d9c 7ffffdff
	add %fp,-16,%o4	! f0005da0 9807bff0
	subcc %l0,0,%g0	! f0005da4 80a42000
	be Lf0005dc0	! f0005da8 02800006
	ldd [%fp-16],%i0	! f0005dac f01fbff0
	call Lf000532c	! f0005db0 7ffffd5f
	ldd [%fp-16],%o0	! f0005db4 d01fbff0
	std %o0,[%fp-16]	! f0005db8 d03fbff0
	ldd [%fp-16],%i0	! f0005dbc f01fbff0
Lf0005dc0:
	jmpl %i7+8,%g0	! f0005dc0 81c7e008
	restore %g0,%g0,%g0	! f0005dc4 81e80000
__umoddi3:
	save %sp,-112,%sp	! f0005dc8 9de3bf90
	or %g0,%i0,%o0	! f0005dcc 90100018
	or %g0,%i1,%o1	! f0005dd0 92100019
	or %g0,%i2,%o2	! f0005dd4 9410001a
	or %g0,%i3,%o3	! f0005dd8 9610001b
	call Lf0005598	! f0005ddc 7ffffdef
	add %fp,-16,%o4	! f0005de0 9807bff0
	ldd [%fp-16],%i0	! f0005de4 f01fbff0
	jmpl %i7+8,%g0	! f0005de8 81c7e008
	restore %g0,%g0,%g0	! f0005dec 81e80000
__udivdi3:
	save %sp,-104,%sp	! f0005df0 9de3bf98
	or %g0,%i0,%o0	! f0005df4 90100018
	or %g0,%i1,%o1	! f0005df8 92100019
	or %g0,%i2,%o2	! f0005dfc 9410001a
	or %g0,%i3,%o3	! f0005e00 9610001b
	call Lf0005598	! f0005e04 7ffffde5
	or %g0,0,%o4	! f0005e08 98102000
	or %g0,%o0,%i0	! f0005e0c b0100008
	or %g0,%o1,%i1	! f0005e10 b2100009
	jmpl %i7+8,%g0	! f0005e14 81c7e008
	restore %g0,%g0,%g0	! f0005e18 81e80000
__cmpdi2:
	save %sp,-104,%sp	! f0005e1c 9de3bf98
	subcc %i0,%i2,%g0	! f0005e20 80a6001a
	bl,a Lf0005e58	! f0005e24 2680000d
	or %g0,0,%i0	! f0005e28 b0102000
	ble Lf0005e3c	! f0005e2c 04800004
	subcc %i1,%i3,%g0	! f0005e30 80a6401b
	ba Lf0005e58	! f0005e34 10800009
	or %g0,2,%i0	! f0005e38 b0102002
Lf0005e3c:
	bcc Lf0005e4c	! f0005e3c 1a800004
	subcc %i1,%i3,%g0	! f0005e40 80a6401b
	ba Lf0005e58	! f0005e44 10800005
	or %g0,0,%i0	! f0005e48 b0102000
Lf0005e4c:
	bgu Lf0005e58	! f0005e4c 18800003
	or %g0,2,%i0	! f0005e50 b0102002
	or %g0,1,%i0	! f0005e54 b0102001
Lf0005e58:
	jmpl %i7+8,%g0	! f0005e58 81c7e008
	restore %g0,%g0,%g0	! f0005e5c 81e80000
__ucmpdi2:
	save %sp,-104,%sp	! f0005e60 9de3bf98
	subcc %i0,%i2,%g0	! f0005e64 80a6001a
	bcs,a Lf0005e9c	! f0005e68 2a80000d
	or %g0,0,%i0	! f0005e6c b0102000
	bleu Lf0005e80	! f0005e70 08800004
	subcc %i1,%i3,%g0	! f0005e74 80a6401b
	ba Lf0005e9c	! f0005e78 10800009
	or %g0,2,%i0	! f0005e7c b0102002
Lf0005e80:
	bcc Lf0005e90	! f0005e80 1a800004
	subcc %i1,%i3,%g0	! f0005e84 80a6401b
	ba Lf0005e9c	! f0005e88 10800005
	or %g0,0,%i0	! f0005e8c b0102000
Lf0005e90:
	bgu Lf0005e9c	! f0005e90 18800003
	or %g0,2,%i0	! f0005e94 b0102002
	or %g0,1,%i0	! f0005e98 b0102001
Lf0005e9c:
	jmpl %i7+8,%g0	! f0005e9c 81c7e008
	restore %g0,%g0,%g0	! f0005ea0 81e80000
	.const
	.align 3
Lclz:	! 0xf00f4a98
	.byte 0,1,2,2,3,3,3,3,4,4,4,4,4,4,4,4
	.byte 5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5
	.byte 6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6
	.byte 6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6
	.byte 7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7
	.byte 7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7
	.byte 7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7
	.byte 7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7
	.byte 8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8
	.byte 8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8
	.byte 8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8
	.byte 8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8
	.byte 8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8
	.byte 8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8
	.byte 8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8
	.byte 8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8
