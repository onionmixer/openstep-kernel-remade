| lshrdi3.s -- __lshrdi3 of the m68k kernel [0x4093146, 0x4093192), 76 bytes: a reconstruction generated from the original bytes
| (plans 1104, 1106, D419); project text, not recovered original source.  L<address> labels name the original addresses.
	.text
	.align 1
	.globl __lshrdi3
__lshrdi3:
	pea a6@	| 4093146 4856
	moveal sp,a6	| 4093148 2c4f
	moveml d2/d3/d4/d5/d6,sp@-	| 409314a 48e73e00
	movel a6@(8),d5	| 409314e 2a2e0008
	movel a6@(12),d6	| 4093152 2c2e000c
	movel a6@(20),d4	| 4093156 282e0014
	bne L4093162	| 409315a 6606
	movel d5,d0	| 409315c 2005
	movel d6,d1	| 409315e 2206
	bra L4093188	| 4093160 6026
L4093162:
	moveq #32,d0	| 4093162 7020
	subl d4,d0	| 4093164 9084
	tstl d0	| 4093166 4a80
	bgt L4093174	| 4093168 6e0a
	clrl d2	| 409316a 4282
	negl d0	| 409316c 4480
	movel d5,d3	| 409316e 2605
	lsrl d0,d3	| 4093170 e0ab
	bra L4093184	| 4093172 6010
L4093174:
	movel d5,d1	| 4093174 2205
	asll d0,d1	| 4093176 e1a1
	movel d5,d2	| 4093178 2405
	lsrl d4,d2	| 409317a e8aa
	movel d6,d0	| 409317c 2006
	lsrl d4,d0	| 409317e e8a8
	movel d0,d3	| 4093180 2600
	orl d1,d3	| 4093182 8681
L4093184:
	movel d2,d0	| 4093184 2002
	movel d3,d1	| 4093186 2203
L4093188:
	moveml a6@(-20),d2/d3/d4/d5/d6	| 4093188 4cee007cffec
	unlk a6	| 409318e 4e5e
	rts	| 4093190 4e75
