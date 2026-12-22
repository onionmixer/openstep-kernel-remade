| ashldi3.s -- __ashldi3 of the m68k kernel [0x4090d00, 0x4090d4c), 76 bytes: a reconstruction generated from the original bytes
| (plans 1104, 1106, D419); project text, not recovered original source.  L<address> labels name the original addresses.
	.text
	.align 1
	.globl __ashldi3
__ashldi3:
	pea a6@	| 4090d00 4856
	moveal sp,a6	| 4090d02 2c4f
	moveml d2/d3/d4/d5/d6,sp@-	| 4090d04 48e73e00
	movel a6@(8),d5	| 4090d08 2a2e0008
	movel a6@(12),d6	| 4090d0c 2c2e000c
	movel a6@(20),d4	| 4090d10 282e0014
	bne L4090d1c	| 4090d14 6606
	movel d5,d0	| 4090d16 2005
	movel d6,d1	| 4090d18 2206
	bra L4090d42	| 4090d1a 6026
L4090d1c:
	moveq #32,d0	| 4090d1c 7020
	subl d4,d0	| 4090d1e 9084
	tstl d0	| 4090d20 4a80
	bgt L4090d2e	| 4090d22 6e0a
	clrl d3	| 4090d24 4283
	negl d0	| 4090d26 4480
	movel d6,d2	| 4090d28 2406
	asll d0,d2	| 4090d2a e1a2
	bra L4090d3e	| 4090d2c 6010
L4090d2e:
	movel d6,d1	| 4090d2e 2206
	lsrl d0,d1	| 4090d30 e0a9
	movel d6,d3	| 4090d32 2606
	asll d4,d3	| 4090d34 e9a3
	movel d5,d0	| 4090d36 2005
	asll d4,d0	| 4090d38 e9a0
	movel d0,d2	| 4090d3a 2400
	orl d1,d2	| 4090d3c 8481
L4090d3e:
	movel d2,d0	| 4090d3e 2002
	movel d3,d1	| 4090d40 2203
L4090d42:
	moveml a6@(-20),d2/d3/d4/d5/d6	| 4090d42 4cee007cffec
	unlk a6	| 4090d48 4e5e
	rts	| 4090d4a 4e75
