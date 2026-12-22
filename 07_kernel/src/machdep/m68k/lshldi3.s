| lshldi3.s -- __lshldi3 of the m68k kernel [0x40930fa, 0x4093146), 76 bytes: a reconstruction generated from the original bytes
| (plans 1104, 1106, D419); project text, not recovered original source.  L<address> labels name the original addresses.
	.text
	.align 1
	.globl __lshldi3
__lshldi3:
	pea a6@	| 40930fa 4856
	moveal sp,a6	| 40930fc 2c4f
	moveml d2/d3/d4/d5/d6,sp@-	| 40930fe 48e73e00
	movel a6@(8),d5	| 4093102 2a2e0008
	movel a6@(12),d6	| 4093106 2c2e000c
	movel a6@(20),d4	| 409310a 282e0014
	bne L4093116	| 409310e 6606
	movel d5,d0	| 4093110 2005
	movel d6,d1	| 4093112 2206
	bra L409313c	| 4093114 6026
L4093116:
	moveq #32,d0	| 4093116 7020
	subl d4,d0	| 4093118 9084
	tstl d0	| 409311a 4a80
	bgt L4093128	| 409311c 6e0a
	clrl d3	| 409311e 4283
	negl d0	| 4093120 4480
	movel d6,d2	| 4093122 2406
	asll d0,d2	| 4093124 e1a2
	bra L4093138	| 4093126 6010
L4093128:
	movel d6,d1	| 4093128 2206
	lsrl d0,d1	| 409312a e0a9
	movel d6,d3	| 409312c 2606
	asll d4,d3	| 409312e e9a3
	movel d5,d0	| 4093130 2005
	asll d4,d0	| 4093132 e9a0
	movel d0,d2	| 4093134 2400
	orl d1,d2	| 4093136 8481
L4093138:
	movel d2,d0	| 4093138 2002
	movel d3,d1	| 409313a 2203
L409313c:
	moveml a6@(-20),d2/d3/d4/d5/d6	| 409313c 4cee007cffec
	unlk a6	| 4093142 4e5e
	rts	| 4093144 4e75
