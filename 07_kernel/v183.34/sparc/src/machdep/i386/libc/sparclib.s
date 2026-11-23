! sparclib.s -- the SPARC kernel library leaves [0xf0005f48, 0xf000885c) and the 16-byte data item at 0xf010a7c0 of multiply_check:
! a reconstruction generated from the original SPARC mach_kernel bytes by 10_tools/reconstruction/m4_sparc_fronttail.py (plan 940,
! D024, D237, D252, D253); project text, not recovered original source.  Canonical instruction forms; L<address> labels name the
! original addresses.
	.text
	.align 2
	.globl _abs
	.globl _bcmp
	.globl _memcmp
	.globl _memset
	.globl .mul
	.globl .umul
	.globl .udiv
	.globl .div
	.globl .urem
	.globl .rem
	.globl .stret4
	.globl .stret8
	.globl .stret2
	.globl __ip_umul
	.globl __ip_mul
	.globl __ip_umulcc
	.globl __ip_mulcc
	.globl __ip_udiv
	.globl __ip_div
	.globl __ip_udivcc
	.globl __ip_divcc
	.globl multiply_check
	.globl _memcpy
	.globl _strlen
	.globl _strcpy
	.globl _strncpy
	.globl _ffs
	.globl _memmove
	.globl _strcmp
	.globl _strncmp
_abs:
	orcc %o0,%g0,%g0	! f0005f48 80920000
	bl,a Lf0005f54	! f0005f4c 26800002
	sub %g0,%o0,%o0	! f0005f50 90200008
Lf0005f54:
	jmpl %o7+8,%g0	! f0005f54 81c3e008
	nop	! f0005f58 01000000
_bcmp:
	subcc %o2,7,%g0	! f0005f5c 80a2a007
	ble,a Lf0005fe8	! f0005f60 24800022
	sub %o1,%o0,%o1	! f0005f64 92224008
	andcc %o0,3,%o3	! f0005f68 968a2003
	be,a Lf0006020	! f0005f6c 2280002d
	andcc %o1,3,%o4	! f0005f70 988a6003
	subcc %o3,2,%g0	! f0005f74 80a2e002
	be Lf0005fa8	! f0005f78 0280000c
	subcc %o3,3,%g0	! f0005f7c 80a2e003
	ldub [%o0+%g0],%o4	! f0005f80 d80a0000
	add %o0,1,%o0	! f0005f84 90022001
	ldub [%o1+%g0],%o5	! f0005f88 da0a4000
	add %o1,1,%o1	! f0005f8c 92026001
	sub %o2,1,%o2	! f0005f90 9422a001
	be Lf0005fdc	! f0005f94 02800012
	subcc %o4,%o5,%g0	! f0005f98 80a3000d
	be Lf0005fa8	! f0005f9c 02800003
	nop	! f0005fa0 01000000
	ba,a Lf0006018	! f0005fa4 3080001d
Lf0005fa8:
	lduh [%o0+%g0],%o4	! f0005fa8 d8120000
	add %o0,2,%o0	! f0005fac 90022002
	ldub [%o1+%g0],%o5	! f0005fb0 da0a4000
	add %o1,1,%o1	! f0005fb4 92026001
	srl %o4,8,%o3	! f0005fb8 97332008
	subcc %o3,%o5,%g0	! f0005fbc 80a2c00d
	be,a Lf0005fcc	! f0005fc0 22800003
	ldub [%o1+%g0],%o5	! f0005fc4 da0a4000
	ba,a Lf0006018	! f0005fc8 30800014
Lf0005fcc:
	add %o1,1,%o1	! f0005fcc 92026001
	sub %o2,2,%o2	! f0005fd0 9422a002
	and %o4,255,%o4	! f0005fd4 980b20ff
	subcc %o4,%o5,%g0	! f0005fd8 80a3000d
Lf0005fdc:
	be Lf0006020	! f0005fdc 02800011
	andcc %o1,3,%o4	! f0005fe0 988a6003
	ba,a Lf0006018	! f0005fe4 3080000d
Lf0005fe8:
	ba Lf0006008	! f0005fe8 10800008
	subcc %o2,1,%o2	! f0005fec 94a2a001
Lf0005ff0:
	ldub [%o0+%o1],%o5	! f0005ff0 da0a0009
	add %o0,1,%o0	! f0005ff4 90022001
	subcc %o4,%o5,%g0	! f0005ff8 80a3000d
	be,a Lf0006008	! f0005ffc 22800003
	subcc %o2,1,%o2	! f0006000 94a2a001
	ba,a Lf0006018	! f0006004 30800005
Lf0006008:
	bge,a Lf0005ff0	! f0006008 36bffffa
	ldub [%o0+%g0],%o4	! f000600c d80a0000
	jmpl %o7+8,%g0	! f0006010 81c3e008
	or %g0,%g0,%o0	! f0006014 90100000
Lf0006018:
	jmpl %o7+8,%g0	! f0006018 81c3e008
	or %g0,1,%o0	! f000601c 90102001
Lf0006020:
	andn %o2,3,%o3	! f0006020 962aa003
	and %o2,3,%o2	! f0006024 940aa003
	be Lf000610c	! f0006028 02800039
	subcc %o4,2,%g0	! f000602c 80a32002
	be Lf00060c8	! f0006030 02800026
	subcc %o4,1,%g0	! f0006034 80a32001
	ldub [%o1+%g0],%g1	! f0006038 c20a4000
	add %o1,1,%o1	! f000603c 92026001
	be Lf0006080	! f0006040 02800010
	sll %g1,24,%o5	! f0006044 9b286018
	sub %o1,%o0,%o1	! f0006048 92224008
Lf000604c:
	ld [%o0+%o1],%g1	! f000604c c2020009
	ld [%o0+%g0],%o4	! f0006050 d8020000
	add %o0,4,%o0	! f0006054 90022004
	srl %g1,8,%g2	! f0006058 85306008
	or %g2,%o5,%o5	! f000605c 9a10800d
	subcc %o4,%o5,%g0	! f0006060 80a3000d
	bne Lf0006018	! f0006064 12bfffed
	subcc %o3,4,%o3	! f0006068 96a2e004
	bne Lf000604c	! f000606c 12bffff8
	sll %g1,24,%o5	! f0006070 9b286018
	sub %o1,1,%o1	! f0006074 92226001
	ba Lf0006008	! f0006078 10bfffe4
	subcc %o2,1,%o2	! f000607c 94a2a001
Lf0006080:
	lduh [%o1+%g0],%g1	! f0006080 c2124000
	add %o1,2,%o1	! f0006084 92026002
	sll %g1,8,%g2	! f0006088 85286008
	or %o5,%g2,%o5	! f000608c 9a134002
	sub %o1,%o0,%o1	! f0006090 92224008
Lf0006094:
	ld [%o0+%o1],%g1	! f0006094 c2020009
	ld [%o0+%g0],%o4	! f0006098 d8020000
	add %o0,4,%o0	! f000609c 90022004
	srl %g1,24,%g2	! f00060a0 85306018
	or %g2,%o5,%o5	! f00060a4 9a10800d
	subcc %o4,%o5,%g0	! f00060a8 80a3000d
	bne Lf0006018	! f00060ac 12bfffdb
	subcc %o3,4,%o3	! f00060b0 96a2e004
	bne Lf0006094	! f00060b4 12bffff8
	sll %g1,8,%o5	! f00060b8 9b286008
	sub %o1,3,%o1	! f00060bc 92226003
	ba Lf0006008	! f00060c0 10bfffd2
	subcc %o2,1,%o2	! f00060c4 94a2a001
Lf00060c8:
	lduh [%o1+%g0],%g1	! f00060c8 c2124000
	add %o1,2,%o1	! f00060cc 92026002
	sll %g1,16,%o5	! f00060d0 9b286010
	sub %o1,%o0,%o1	! f00060d4 92224008
Lf00060d8:
	ld [%o0+%o1],%g1	! f00060d8 c2020009
	ld [%o0+%g0],%o4	! f00060dc d8020000
	add %o0,4,%o0	! f00060e0 90022004
	srl %g1,16,%g2	! f00060e4 85306010
	or %g2,%o5,%o5	! f00060e8 9a10800d
	subcc %o4,%o5,%g0	! f00060ec 80a3000d
	bne Lf0006018	! f00060f0 12bfffca
	subcc %o3,4,%o3	! f00060f4 96a2e004
	bne Lf00060d8	! f00060f8 12bffff8
	sll %g1,16,%o5	! f00060fc 9b286010
	sub %o1,2,%o1	! f0006100 92226002
	ba Lf0006008	! f0006104 10bfffc1
	subcc %o2,1,%o2	! f0006108 94a2a001
Lf000610c:
	sub %o1,%o0,%o1	! f000610c 92224008
	ld [%o0+%o1],%o5	! f0006110 da020009
Lf0006114:
	ld [%o0+%g0],%o4	! f0006114 d8020000
	add %o0,4,%o0	! f0006118 90022004
	subcc %o4,%o5,%g0	! f000611c 80a3000d
	bne Lf0006018	! f0006120 12bfffbe
	subcc %o3,4,%o3	! f0006124 96a2e004
	bne,a Lf0006114	! f0006128 32bffffb
	ld [%o0+%o1],%o5	! f000612c da020009
	ba Lf0006008	! f0006130 10bfffb6
	subcc %o2,1,%o2	! f0006134 94a2a001
_memcmp:
	subcc %o0,%o1,%g0	! f0006138 80a20009
	be Lf00061fc	! f000613c 02800030
	subcc %o2,7,%g0	! f0006140 80a2a007
	ble,a Lf00061d4	! f0006144 24800024
	sub %o1,%o0,%o1	! f0006148 92224008
	andcc %o0,3,%o3	! f000614c 968a2003
	be,a Lf0006264	! f0006150 22800045
	andcc %o1,3,%o4	! f0006154 988a6003
	subcc %o3,2,%g0	! f0006158 80a2e002
	be Lf000618c	! f000615c 0280000c
	subcc %o3,3,%g0	! f0006160 80a2e003
	ldsb [%o0+%g0],%o4	! f0006164 d84a0000
	add %o0,1,%o0	! f0006168 90022001
	ldsb [%o1+%g0],%o5	! f000616c da4a4000
	add %o1,1,%o1	! f0006170 92026001
	sub %o2,1,%o2	! f0006174 9422a001
	be Lf00061c8	! f0006178 02800014
	subcc %o4,%o5,%g0	! f000617c 80a3000d
	be Lf000618c	! f0006180 02800003
	nop	! f0006184 01000000
	ba,a Lf000625c	! f0006188 30800035
Lf000618c:
	ldsh [%o0+%g0],%o4	! f000618c d8520000
	add %o0,2,%o0	! f0006190 90022002
	ldsb [%o1+%g0],%o5	! f0006194 da4a4000
	add %o1,1,%o1	! f0006198 92026001
	sra %o4,8,%o3	! f000619c 973b2008
	subcc %o3,%o5,%g0	! f00061a0 80a2c00d
	be,a Lf00061b4	! f00061a4 22800004
	ldsb [%o1+%g0],%o5	! f00061a8 da4a4000
	ba Lf000625c	! f00061ac 1080002c
	or %g0,%o3,%o4	! f00061b0 9810000b
Lf00061b4:
	add %o1,1,%o1	! f00061b4 92026001
	sub %o2,2,%o2	! f00061b8 9422a002
	sll %o4,24,%o4	! f00061bc 992b2018
	sra %o4,24,%o4	! f00061c0 993b2018
	subcc %o4,%o5,%g0	! f00061c4 80a3000d
Lf00061c8:
	be,a Lf0006264	! f00061c8 22800027
	andcc %o1,3,%o4	! f00061cc 988a6003
	ba,a Lf000625c	! f00061d0 30800023
Lf00061d4:
	ba Lf00061f4	! f00061d4 10800008
	subcc %o2,1,%o2	! f00061d8 94a2a001
Lf00061dc:
	ldsb [%o0+%o1],%o5	! f00061dc da4a0009
	add %o0,1,%o0	! f00061e0 90022001
	subcc %o4,%o5,%g0	! f00061e4 80a3000d
	be,a Lf00061f4	! f00061e8 22800003
	subcc %o2,1,%o2	! f00061ec 94a2a001
	ba,a Lf000625c	! f00061f0 3080001b
Lf00061f4:
	bge,a Lf00061dc	! f00061f4 36bffffa
	ldsb [%o0+%g0],%o4	! f00061f8 d84a0000
Lf00061fc:
	jmpl %o7+8,%g0	! f00061fc 81c3e008
	or %g0,%g0,%o0	! f0006200 90100000
Lf0006204:
	sra %o4,24,%o1	! f0006204 933b2018
	sra %o5,24,%o2	! f0006208 953b6018
	subcc %o1,%o2,%g0	! f000620c 80a2400a
	bne Lf0006254	! f0006210 12800011
	sll %o4,8,%o4	! f0006214 992b2008
	sll %o5,8,%o5	! f0006218 9b2b6008
	sra %o4,24,%o1	! f000621c 933b2018
	sra %o5,24,%o2	! f0006220 953b6018
	subcc %o1,%o2,%g0	! f0006224 80a2400a
	bne Lf0006254	! f0006228 1280000b
	sll %o4,8,%o4	! f000622c 992b2008
	sll %o5,8,%o5	! f0006230 9b2b6008
	sra %o4,24,%o1	! f0006234 933b2018
	sra %o5,24,%o2	! f0006238 953b6018
	subcc %o1,%o2,%g0	! f000623c 80a2400a
	bne Lf0006254	! f0006240 12800005
	sll %o4,8,%o4	! f0006244 992b2008
	sll %o5,8,%o5	! f0006248 9b2b6008
	sra %o4,24,%o1	! f000624c 933b2018
	sra %o5,24,%o2	! f0006250 953b6018
Lf0006254:
	jmpl %o7+8,%g0	! f0006254 81c3e008
	sub %o1,%o2,%o0	! f0006258 9022400a
Lf000625c:
	jmpl %o7+8,%g0	! f000625c 81c3e008
	sub %o4,%o5,%o0	! f0006260 9023000d
Lf0006264:
	andn %o2,3,%o3	! f0006264 962aa003
	and %o2,3,%o2	! f0006268 940aa003
	be Lf0006350	! f000626c 02800039
	subcc %o4,2,%g0	! f0006270 80a32002
	be Lf000630c	! f0006274 02800026
	subcc %o4,1,%g0	! f0006278 80a32001
	ldub [%o1+%g0],%g1	! f000627c c20a4000
	add %o1,1,%o1	! f0006280 92026001
	be Lf00062c4	! f0006284 02800010
	sll %g1,24,%o5	! f0006288 9b286018
	sub %o1,%o0,%o1	! f000628c 92224008
Lf0006290:
	ld [%o0+%o1],%g1	! f0006290 c2020009
	ld [%o0+%g0],%o4	! f0006294 d8020000
	add %o0,4,%o0	! f0006298 90022004
	srl %g1,8,%g2	! f000629c 85306008
	or %g2,%o5,%o5	! f00062a0 9a10800d
	subcc %o4,%o5,%g0	! f00062a4 80a3000d
	bne Lf0006204	! f00062a8 12bfffd7
	subcc %o3,4,%o3	! f00062ac 96a2e004
	bne Lf0006290	! f00062b0 12bffff8
	sll %g1,24,%o5	! f00062b4 9b286018
	sub %o1,1,%o1	! f00062b8 92226001
	ba Lf00061f4	! f00062bc 10bfffce
	subcc %o2,1,%o2	! f00062c0 94a2a001
Lf00062c4:
	lduh [%o1+%g0],%g1	! f00062c4 c2124000
	add %o1,2,%o1	! f00062c8 92026002
	sll %g1,8,%g2	! f00062cc 85286008
	or %o5,%g2,%o5	! f00062d0 9a134002
	sub %o1,%o0,%o1	! f00062d4 92224008
Lf00062d8:
	ld [%o0+%o1],%g1	! f00062d8 c2020009
	ld [%o0+%g0],%o4	! f00062dc d8020000
	add %o0,4,%o0	! f00062e0 90022004
	srl %g1,24,%g2	! f00062e4 85306018
	or %g2,%o5,%o5	! f00062e8 9a10800d
	subcc %o4,%o5,%g0	! f00062ec 80a3000d
	bne Lf0006204	! f00062f0 12bfffc5
	subcc %o3,4,%o3	! f00062f4 96a2e004
	bne Lf00062d8	! f00062f8 12bffff8
	sll %g1,8,%o5	! f00062fc 9b286008
	sub %o1,3,%o1	! f0006300 92226003
	ba Lf00061f4	! f0006304 10bfffbc
	subcc %o2,1,%o2	! f0006308 94a2a001
Lf000630c:
	lduh [%o1+%g0],%g1	! f000630c c2124000
	add %o1,2,%o1	! f0006310 92026002
	sll %g1,16,%o5	! f0006314 9b286010
	sub %o1,%o0,%o1	! f0006318 92224008
Lf000631c:
	ld [%o0+%o1],%g1	! f000631c c2020009
	ld [%o0+%g0],%o4	! f0006320 d8020000
	add %o0,4,%o0	! f0006324 90022004
	srl %g1,16,%g2	! f0006328 85306010
	or %g2,%o5,%o5	! f000632c 9a10800d
	subcc %o4,%o5,%g0	! f0006330 80a3000d
	bne Lf0006204	! f0006334 12bfffb4
	subcc %o3,4,%o3	! f0006338 96a2e004
	bne Lf000631c	! f000633c 12bffff8
	sll %g1,16,%o5	! f0006340 9b286010
	sub %o1,2,%o1	! f0006344 92226002
	ba Lf00061f4	! f0006348 10bfffab
	subcc %o2,1,%o2	! f000634c 94a2a001
Lf0006350:
	sub %o1,%o0,%o1	! f0006350 92224008
	ld [%o0+%o1],%o5	! f0006354 da020009
Lf0006358:
	ld [%o0+%g0],%o4	! f0006358 d8020000
	add %o0,4,%o0	! f000635c 90022004
	subcc %o4,%o5,%g0	! f0006360 80a3000d
	bne Lf0006204	! f0006364 12bfffa8
	subcc %o3,4,%o3	! f0006368 96a2e004
	bne,a Lf0006358	! f000636c 32bffffb
	ld [%o0+%o1],%o5	! f0006370 da020009
	ba Lf00061f4	! f0006374 10bfffa0
	subcc %o2,1,%o2	! f0006378 94a2a001
_memset:
	or %g0,%o0,%o5	! f000637c 9a100008
	subcc %o2,7,%g0	! f0006380 80a2a007
	bl Lf00063cc	! f0006384 06800012
Lf0006388:
	andcc %o5,3,%g0	! f0006388 808b6003
	be Lf00063a4	! f000638c 02800006
	andn %o2,3,%o3	! f0006390 962aa003
	sub %o2,1,%o2	! f0006394 9422a001
	stb %o1,[%o5+%g0]	! f0006398 d22b4000
	ba Lf0006388	! f000639c 10bffffb
	add %o5,1,%o5	! f00063a0 9a036001
Lf00063a4:
	and %o1,255,%o1	! f00063a4 920a60ff
	sll %o1,8,%o4	! f00063a8 992a6008
	or %o1,%o4,%o1	! f00063ac 9212400c
	sll %o1,16,%o4	! f00063b0 992a6010
	or %o1,%o4,%o1	! f00063b4 9212400c
Lf00063b8:
	st %o1,[%o5+%g0]	! f00063b8 d2234000
	subcc %o3,4,%o3	! f00063bc 96a2e004
	bne Lf00063b8	! f00063c0 12bffffe
	add %o5,4,%o5	! f00063c4 9a036004
	and %o2,3,%o2	! f00063c8 940aa003
Lf00063cc:
	subcc %o2,1,%o2	! f00063cc 94a2a001
	add %o5,1,%o5	! f00063d0 9a036001
	bge,a Lf00063cc	! f00063d4 36bffffe
	stb %o1,[%o5-1]	! f00063d8 d22b7fff
	jmpl %o7+8,%g0	! f00063dc 81c3e008
	nop	! f00063e0 01000000
.mul:
Lf00063e4:
	wr %o0,%g0,%y	! f00063e4 81820000
	andncc %o0,4095,%g0	! f00063e8 80aa2fff
	be Lf00064a4	! f00063ec 0280002e
	andcc %g0,%g0,%o4	! f00063f0 98880000
	mulscc %o4,%o1,%o4	! f00063f4 99230009
	mulscc %o4,%o1,%o4	! f00063f8 99230009
	mulscc %o4,%o1,%o4	! f00063fc 99230009
	mulscc %o4,%o1,%o4	! f0006400 99230009
	mulscc %o4,%o1,%o4	! f0006404 99230009
	mulscc %o4,%o1,%o4	! f0006408 99230009
	mulscc %o4,%o1,%o4	! f000640c 99230009
	mulscc %o4,%o1,%o4	! f0006410 99230009
	mulscc %o4,%o1,%o4	! f0006414 99230009
	mulscc %o4,%o1,%o4	! f0006418 99230009
	mulscc %o4,%o1,%o4	! f000641c 99230009
	mulscc %o4,%o1,%o4	! f0006420 99230009
	mulscc %o4,%o1,%o4	! f0006424 99230009
	mulscc %o4,%o1,%o4	! f0006428 99230009
	mulscc %o4,%o1,%o4	! f000642c 99230009
	mulscc %o4,%o1,%o4	! f0006430 99230009
	mulscc %o4,%o1,%o4	! f0006434 99230009
	mulscc %o4,%o1,%o4	! f0006438 99230009
	mulscc %o4,%o1,%o4	! f000643c 99230009
	mulscc %o4,%o1,%o4	! f0006440 99230009
	mulscc %o4,%o1,%o4	! f0006444 99230009
	mulscc %o4,%o1,%o4	! f0006448 99230009
	mulscc %o4,%o1,%o4	! f000644c 99230009
	mulscc %o4,%o1,%o4	! f0006450 99230009
	mulscc %o4,%o1,%o4	! f0006454 99230009
	mulscc %o4,%o1,%o4	! f0006458 99230009
	mulscc %o4,%o1,%o4	! f000645c 99230009
	mulscc %o4,%o1,%o4	! f0006460 99230009
	mulscc %o4,%o1,%o4	! f0006464 99230009
	mulscc %o4,%o1,%o4	! f0006468 99230009
	mulscc %o4,%o1,%o4	! f000646c 99230009
	mulscc %o4,%o1,%o4	! f0006470 99230009
	mulscc %o4,%g0,%o4	! f0006474 99230000
	orcc %o0,%g0,%g0	! f0006478 80920000
	rd %y,%o0	! f000647c 91400000
	bge Lf000648c	! f0006480 16800003
	orcc %o0,%g0,%g0	! f0006484 80920000
	sub %o4,%o1,%o4	! f0006488 98230009
Lf000648c:
	bge Lf000649c	! f000648c 16800004
	addcc %o4,%g0,%o1	! f0006490 92830000
	jmpl %o7+8,%g0	! f0006494 81c3e008
	subcc %o4,-1,%g0	! f0006498 80a33fff
Lf000649c:
	jmpl %o7+8,%g0	! f000649c 81c3e008
	nop	! f00064a0 01000000
Lf00064a4:
	mulscc %o4,%o1,%o4	! f00064a4 99230009
	mulscc %o4,%o1,%o4	! f00064a8 99230009
	mulscc %o4,%o1,%o4	! f00064ac 99230009
	mulscc %o4,%o1,%o4	! f00064b0 99230009
	mulscc %o4,%o1,%o4	! f00064b4 99230009
	mulscc %o4,%o1,%o4	! f00064b8 99230009
	mulscc %o4,%o1,%o4	! f00064bc 99230009
	mulscc %o4,%o1,%o4	! f00064c0 99230009
	mulscc %o4,%o1,%o4	! f00064c4 99230009
	mulscc %o4,%o1,%o4	! f00064c8 99230009
	mulscc %o4,%o1,%o4	! f00064cc 99230009
	mulscc %o4,%o1,%o4	! f00064d0 99230009
	mulscc %o4,%g0,%o4	! f00064d4 99230000
	rd %y,%o5	! f00064d8 9b400000
	sll %o4,12,%o0	! f00064dc 912b200c
	srl %o5,20,%o5	! f00064e0 9b336014
	orcc %o5,%o0,%o0	! f00064e4 90934008
	bge Lf00064f8	! f00064e8 16800004
	sra %o4,20,%o1	! f00064ec 933b2014
	jmpl %o7+8,%g0	! f00064f0 81c3e008
	subcc %o1,-1,%g0	! f00064f4 80a27fff
Lf00064f8:
	jmpl %o7+8,%g0	! f00064f8 81c3e008
	addcc %o1,%g0,%g0	! f00064fc 80824000
.umul:
Lf0006500:
	or %o0,%o1,%o4	! f0006500 98120009
	wr %o0,%g0,%y	! f0006504 81820000
	andncc %o4,4095,%o5	! f0006508 9aab2fff
	be Lf00065b4	! f000650c 0280002a
	andcc %g0,%g0,%o4	! f0006510 98880000
	mulscc %o4,%o1,%o4	! f0006514 99230009
	mulscc %o4,%o1,%o4	! f0006518 99230009
	mulscc %o4,%o1,%o4	! f000651c 99230009
	mulscc %o4,%o1,%o4	! f0006520 99230009
	mulscc %o4,%o1,%o4	! f0006524 99230009
	mulscc %o4,%o1,%o4	! f0006528 99230009
	mulscc %o4,%o1,%o4	! f000652c 99230009
	mulscc %o4,%o1,%o4	! f0006530 99230009
	mulscc %o4,%o1,%o4	! f0006534 99230009
	mulscc %o4,%o1,%o4	! f0006538 99230009
	mulscc %o4,%o1,%o4	! f000653c 99230009
	mulscc %o4,%o1,%o4	! f0006540 99230009
	mulscc %o4,%o1,%o4	! f0006544 99230009
	mulscc %o4,%o1,%o4	! f0006548 99230009
	mulscc %o4,%o1,%o4	! f000654c 99230009
	mulscc %o4,%o1,%o4	! f0006550 99230009
	mulscc %o4,%o1,%o4	! f0006554 99230009
	mulscc %o4,%o1,%o4	! f0006558 99230009
	mulscc %o4,%o1,%o4	! f000655c 99230009
	mulscc %o4,%o1,%o4	! f0006560 99230009
	mulscc %o4,%o1,%o4	! f0006564 99230009
	mulscc %o4,%o1,%o4	! f0006568 99230009
	mulscc %o4,%o1,%o4	! f000656c 99230009
	mulscc %o4,%o1,%o4	! f0006570 99230009
	mulscc %o4,%o1,%o4	! f0006574 99230009
	mulscc %o4,%o1,%o4	! f0006578 99230009
	mulscc %o4,%o1,%o4	! f000657c 99230009
	mulscc %o4,%o1,%o4	! f0006580 99230009
	mulscc %o4,%o1,%o4	! f0006584 99230009
	mulscc %o4,%o1,%o4	! f0006588 99230009
	mulscc %o4,%o1,%o4	! f000658c 99230009
	mulscc %o4,%o1,%o4	! f0006590 99230009
	mulscc %o4,%g0,%o4	! f0006594 99230000
	orcc %o1,%g0,%g0	! f0006598 80924000
	bge Lf00065a8	! f000659c 16800003
	nop	! f00065a0 01000000
	add %o4,%o0,%o4	! f00065a4 98030008
Lf00065a8:
	rd %y,%o0	! f00065a8 91400000
	jmpl %o7+8,%g0	! f00065ac 81c3e008
	addcc %o4,%g0,%o1	! f00065b0 92830000
Lf00065b4:
	mulscc %o4,%o1,%o4	! f00065b4 99230009
	mulscc %o4,%o1,%o4	! f00065b8 99230009
	mulscc %o4,%o1,%o4	! f00065bc 99230009
	mulscc %o4,%o1,%o4	! f00065c0 99230009
	mulscc %o4,%o1,%o4	! f00065c4 99230009
	mulscc %o4,%o1,%o4	! f00065c8 99230009
	mulscc %o4,%o1,%o4	! f00065cc 99230009
	mulscc %o4,%o1,%o4	! f00065d0 99230009
	mulscc %o4,%o1,%o4	! f00065d4 99230009
	mulscc %o4,%o1,%o4	! f00065d8 99230009
	mulscc %o4,%o1,%o4	! f00065dc 99230009
	mulscc %o4,%o1,%o4	! f00065e0 99230009
	mulscc %o4,%g0,%o4	! f00065e4 99230000
	rd %y,%o5	! f00065e8 9b400000
	sll %o4,12,%o4	! f00065ec 992b200c
	srl %o5,20,%o5	! f00065f0 9b336014
	or %o5,%o4,%o0	! f00065f4 9013400c
	jmpl %o7+8,%g0	! f00065f8 81c3e008
	addcc %g0,%g0,%o1	! f00065fc 92800000
.udiv:
Lf0006600:
	ba Lf000662c	! f0006600 1080000b
	or %g0,0,%g1	! f0006604 82102000
.div:
	orcc %o1,%o0,%g0	! f0006608 80924008
	bge Lf000662c	! f000660c 16800008
	xor %o1,%o0,%g1	! f0006610 821a4008
	orcc %o1,%g0,%g0	! f0006614 80924000
	bge Lf0006628	! f0006618 16800004
	orcc %o0,%g0,%g0	! f000661c 80920000
	bge Lf000662c	! f0006620 16800003
	sub %g0,%o1,%o1	! f0006624 92200009
Lf0006628:
	sub %g0,%o0,%o0	! f0006628 90200008
Lf000662c:
	orcc %o1,%g0,%o5	! f000662c 9a924000
	te %g0+2	! f0006630 83d02002
	or %g0,%o0,%o3	! f0006634 96100008
	subcc %o3,%o5,%g0	! f0006638 80a2c00d
	bcs Lf000688c	! f000663c 0a800094
	or %g0,0,%o2	! f0006640 94102000
	sethi %hi(0x8000000),%g2	! f0006644 05020000
	subcc %o3,%g2,%g0	! f0006648 80a2c002
	bcs Lf00066e8	! f000664c 0a800027
	or %g0,0,%o4	! f0006650 98102000
Lf0006654:
	subcc %o5,%g2,%g0	! f0006654 80a34002
	bcc Lf000668c	! f0006658 1a80000d
	or %g0,1,%g3	! f000665c 86102001
	sll %o5,4,%o5	! f0006660 9b2b6004
	ba Lf0006654	! f0006664 10bffffc
	add %o4,1,%o4	! f0006668 98032001
Lf000666c:
	addcc %o5,%o5,%o5	! f000666c 9a83400d
	bcc Lf000668c	! f0006670 1a800007
	add %g3,1,%g3	! f0006674 8600e001
	sll %g2,4,%g2	! f0006678 8528a004
	srl %o5,1,%o5	! f000667c 9b336001
	add %o5,%g2,%o5	! f0006680 9a034002
	ba Lf00066a0	! f0006684 10800007
	sub %g3,1,%g3	! f0006688 8620e001
Lf000668c:
	subcc %o5,%o3,%g0	! f000668c 80a3400b
	bcs Lf000666c	! f0006690 0abffff7
	nop	! f0006694 01000000
	be Lf00066a0	! f0006698 02800002
	nop	! f000669c 01000000
Lf00066a0:
	subcc %g3,1,%g3	! f00066a0 86a0e001
	bl Lf0006878	! f00066a4 06800075
	nop	! f00066a8 01000000
	sub %o3,%o5,%o3	! f00066ac 9622c00d
	or %g0,1,%o2	! f00066b0 94102001
	ba,a Lf00066d8	! f00066b4 30800009
Lf00066b8:
	sll %o2,1,%o2	! f00066b8 952aa001
	bl Lf00066d0	! f00066bc 06800005
	srl %o5,1,%o5	! f00066c0 9b336001
	sub %o3,%o5,%o3	! f00066c4 9622c00d
	ba Lf00066d8	! f00066c8 10800004
	add %o2,1,%o2	! f00066cc 9402a001
Lf00066d0:
	add %o3,%o5,%o3	! f00066d0 9602c00d
	sub %o2,1,%o2	! f00066d4 9422a001
Lf00066d8:
	subcc %g3,1,%g3	! f00066d8 86a0e001
	bge Lf00066b8	! f00066dc 16bffff7
	orcc %o3,%g0,%g0	! f00066e0 8092c000
	ba,a Lf0006878	! f00066e4 30800065
Lf00066e8:
	sll %o5,4,%o5	! f00066e8 9b2b6004
	subcc %o5,%o3,%g0	! f00066ec 80a3400b
	bleu Lf00066e8	! f00066f0 08bffffe
	addcc %o4,1,%o4	! f00066f4 98832001
	be Lf000688c	! f00066f8 02800065
	sub %o4,1,%o4	! f00066fc 98232001
	orcc %o3,%g0,%g0	! f0006700 8092c000
Lf0006704:
	sll %o2,4,%o2	! f0006704 952aa004
	bl Lf00067c4	! f0006708 0680002f
	srl %o5,1,%o5	! f000670c 9b336001
	subcc %o3,%o5,%o3	! f0006710 96a2c00d
	bl Lf0006770	! f0006714 06800017
	srl %o5,1,%o5	! f0006718 9b336001
	subcc %o3,%o5,%o3	! f000671c 96a2c00d
	bl Lf000674c	! f0006720 0680000b
	srl %o5,1,%o5	! f0006724 9b336001
	subcc %o3,%o5,%o3	! f0006728 96a2c00d
	bl Lf0006740	! f000672c 06800005
	srl %o5,1,%o5	! f0006730 9b336001
	subcc %o3,%o5,%o3	! f0006734 96a2c00d
	ba Lf0006878	! f0006738 10800050
	add %o2,15,%o2	! f000673c 9402a00f
Lf0006740:
	addcc %o3,%o5,%o3	! f0006740 9682c00d
	ba Lf0006878	! f0006744 1080004d
	add %o2,13,%o2	! f0006748 9402a00d
Lf000674c:
	addcc %o3,%o5,%o3	! f000674c 9682c00d
	bl Lf0006764	! f0006750 06800005
	srl %o5,1,%o5	! f0006754 9b336001
	subcc %o3,%o5,%o3	! f0006758 96a2c00d
	ba Lf0006878	! f000675c 10800047
	add %o2,11,%o2	! f0006760 9402a00b
Lf0006764:
	addcc %o3,%o5,%o3	! f0006764 9682c00d
	ba Lf0006878	! f0006768 10800044
	add %o2,9,%o2	! f000676c 9402a009
Lf0006770:
	addcc %o3,%o5,%o3	! f0006770 9682c00d
	bl Lf00067a0	! f0006774 0680000b
	srl %o5,1,%o5	! f0006778 9b336001
	subcc %o3,%o5,%o3	! f000677c 96a2c00d
	bl Lf0006794	! f0006780 06800005
	srl %o5,1,%o5	! f0006784 9b336001
	subcc %o3,%o5,%o3	! f0006788 96a2c00d
	ba Lf0006878	! f000678c 1080003b
	add %o2,7,%o2	! f0006790 9402a007
Lf0006794:
	addcc %o3,%o5,%o3	! f0006794 9682c00d
	ba Lf0006878	! f0006798 10800038
	add %o2,5,%o2	! f000679c 9402a005
Lf00067a0:
	addcc %o3,%o5,%o3	! f00067a0 9682c00d
	bl Lf00067b8	! f00067a4 06800005
	srl %o5,1,%o5	! f00067a8 9b336001
	subcc %o3,%o5,%o3	! f00067ac 96a2c00d
	ba Lf0006878	! f00067b0 10800032
	add %o2,3,%o2	! f00067b4 9402a003
Lf00067b8:
	addcc %o3,%o5,%o3	! f00067b8 9682c00d
	ba Lf0006878	! f00067bc 1080002f
	add %o2,1,%o2	! f00067c0 9402a001
Lf00067c4:
	addcc %o3,%o5,%o3	! f00067c4 9682c00d
	bl Lf0006824	! f00067c8 06800017
	srl %o5,1,%o5	! f00067cc 9b336001
	subcc %o3,%o5,%o3	! f00067d0 96a2c00d
	bl Lf0006800	! f00067d4 0680000b
	srl %o5,1,%o5	! f00067d8 9b336001
	subcc %o3,%o5,%o3	! f00067dc 96a2c00d
	bl Lf00067f4	! f00067e0 06800005
	srl %o5,1,%o5	! f00067e4 9b336001
	subcc %o3,%o5,%o3	! f00067e8 96a2c00d
	ba Lf0006878	! f00067ec 10800023
	add %o2,-1,%o2	! f00067f0 9402bfff
Lf00067f4:
	addcc %o3,%o5,%o3	! f00067f4 9682c00d
	ba Lf0006878	! f00067f8 10800020
	add %o2,-3,%o2	! f00067fc 9402bffd
Lf0006800:
	addcc %o3,%o5,%o3	! f0006800 9682c00d
	bl Lf0006818	! f0006804 06800005
	srl %o5,1,%o5	! f0006808 9b336001
	subcc %o3,%o5,%o3	! f000680c 96a2c00d
	ba Lf0006878	! f0006810 1080001a
	add %o2,-5,%o2	! f0006814 9402bffb
Lf0006818:
	addcc %o3,%o5,%o3	! f0006818 9682c00d
	ba Lf0006878	! f000681c 10800017
	add %o2,-7,%o2	! f0006820 9402bff9
Lf0006824:
	addcc %o3,%o5,%o3	! f0006824 9682c00d
	bl Lf0006854	! f0006828 0680000b
	srl %o5,1,%o5	! f000682c 9b336001
	subcc %o3,%o5,%o3	! f0006830 96a2c00d
	bl Lf0006848	! f0006834 06800005
	srl %o5,1,%o5	! f0006838 9b336001
	subcc %o3,%o5,%o3	! f000683c 96a2c00d
	ba Lf0006878	! f0006840 1080000e
	add %o2,-9,%o2	! f0006844 9402bff7
Lf0006848:
	addcc %o3,%o5,%o3	! f0006848 9682c00d
	ba Lf0006878	! f000684c 1080000b
	add %o2,-11,%o2	! f0006850 9402bff5
Lf0006854:
	addcc %o3,%o5,%o3	! f0006854 9682c00d
	bl Lf000686c	! f0006858 06800005
	srl %o5,1,%o5	! f000685c 9b336001
	subcc %o3,%o5,%o3	! f0006860 96a2c00d
	ba Lf0006878	! f0006864 10800005
	add %o2,-13,%o2	! f0006868 9402bff3
Lf000686c:
	addcc %o3,%o5,%o3	! f000686c 9682c00d
	ba Lf0006878	! f0006870 10800002
	add %o2,-15,%o2	! f0006874 9402bff1
Lf0006878:
	subcc %o4,1,%o4	! f0006878 98a32001
	bge Lf0006704	! f000687c 16bfffa2
	orcc %o3,%g0,%g0	! f0006880 8092c000
	bl,a Lf000688c	! f0006884 26800002
	sub %o2,1,%o2	! f0006888 9422a001
Lf000688c:
	orcc %g1,%g0,%g0	! f000688c 80904000
	bl,a Lf0006898	! f0006890 26800002
	sub %g0,%o2,%o2	! f0006894 9420000a
Lf0006898:
	jmpl %o7+8,%g0	! f0006898 81c3e008
	or %g0,%o2,%o0	! f000689c 9010000a
.urem:
	ba Lf00068cc	! f00068a0 1080000b
	or %g0,0,%g1	! f00068a4 82102000
.rem:
	orcc %o1,%o0,%g0	! f00068a8 80924008
	bge Lf00068cc	! f00068ac 16800008
	or %g0,%o0,%g1	! f00068b0 82100008
	orcc %o1,%g0,%g0	! f00068b4 80924000
	bge Lf00068c8	! f00068b8 16800004
	orcc %o0,%g0,%g0	! f00068bc 80920000
	bge Lf00068cc	! f00068c0 16800003
	sub %g0,%o1,%o1	! f00068c4 92200009
Lf00068c8:
	sub %g0,%o0,%o0	! f00068c8 90200008
Lf00068cc:
	orcc %o1,%g0,%o5	! f00068cc 9a924000
	te %g0+2	! f00068d0 83d02002
	or %g0,%o0,%o3	! f00068d4 96100008
	subcc %o3,%o5,%g0	! f00068d8 80a2c00d
	bcs Lf0006b2c	! f00068dc 0a800094
	or %g0,0,%o2	! f00068e0 94102000
	sethi %hi(0x8000000),%g2	! f00068e4 05020000
	subcc %o3,%g2,%g0	! f00068e8 80a2c002
	bcs Lf0006988	! f00068ec 0a800027
	or %g0,0,%o4	! f00068f0 98102000
Lf00068f4:
	subcc %o5,%g2,%g0	! f00068f4 80a34002
	bcc Lf000692c	! f00068f8 1a80000d
	or %g0,1,%g3	! f00068fc 86102001
	sll %o5,4,%o5	! f0006900 9b2b6004
	ba Lf00068f4	! f0006904 10bffffc
	add %o4,1,%o4	! f0006908 98032001
Lf000690c:
	addcc %o5,%o5,%o5	! f000690c 9a83400d
	bcc Lf000692c	! f0006910 1a800007
	add %g3,1,%g3	! f0006914 8600e001
	sll %g2,4,%g2	! f0006918 8528a004
	srl %o5,1,%o5	! f000691c 9b336001
	add %o5,%g2,%o5	! f0006920 9a034002
	ba Lf0006940	! f0006924 10800007
	sub %g3,1,%g3	! f0006928 8620e001
Lf000692c:
	subcc %o5,%o3,%g0	! f000692c 80a3400b
	bcs Lf000690c	! f0006930 0abffff7
	nop	! f0006934 01000000
	be Lf0006940	! f0006938 02800002
	nop	! f000693c 01000000
Lf0006940:
	subcc %g3,1,%g3	! f0006940 86a0e001
	bl Lf0006b18	! f0006944 06800075
	nop	! f0006948 01000000
	sub %o3,%o5,%o3	! f000694c 9622c00d
	or %g0,1,%o2	! f0006950 94102001
	ba,a Lf0006978	! f0006954 30800009
Lf0006958:
	sll %o2,1,%o2	! f0006958 952aa001
	bl Lf0006970	! f000695c 06800005
	srl %o5,1,%o5	! f0006960 9b336001
	sub %o3,%o5,%o3	! f0006964 9622c00d
	ba Lf0006978	! f0006968 10800004
	add %o2,1,%o2	! f000696c 9402a001
Lf0006970:
	add %o3,%o5,%o3	! f0006970 9602c00d
	sub %o2,1,%o2	! f0006974 9422a001
Lf0006978:
	subcc %g3,1,%g3	! f0006978 86a0e001
	bge Lf0006958	! f000697c 16bffff7
	orcc %o3,%g0,%g0	! f0006980 8092c000
	ba,a Lf0006b18	! f0006984 30800065
Lf0006988:
	sll %o5,4,%o5	! f0006988 9b2b6004
	subcc %o5,%o3,%g0	! f000698c 80a3400b
	bleu Lf0006988	! f0006990 08bffffe
	addcc %o4,1,%o4	! f0006994 98832001
	be Lf0006b2c	! f0006998 02800065
	sub %o4,1,%o4	! f000699c 98232001
	orcc %o3,%g0,%g0	! f00069a0 8092c000
Lf00069a4:
	sll %o2,4,%o2	! f00069a4 952aa004
	bl Lf0006a64	! f00069a8 0680002f
	srl %o5,1,%o5	! f00069ac 9b336001
	subcc %o3,%o5,%o3	! f00069b0 96a2c00d
	bl Lf0006a10	! f00069b4 06800017
	srl %o5,1,%o5	! f00069b8 9b336001
	subcc %o3,%o5,%o3	! f00069bc 96a2c00d
	bl Lf00069ec	! f00069c0 0680000b
	srl %o5,1,%o5	! f00069c4 9b336001
	subcc %o3,%o5,%o3	! f00069c8 96a2c00d
	bl Lf00069e0	! f00069cc 06800005
	srl %o5,1,%o5	! f00069d0 9b336001
	subcc %o3,%o5,%o3	! f00069d4 96a2c00d
	ba Lf0006b18	! f00069d8 10800050
	add %o2,15,%o2	! f00069dc 9402a00f
Lf00069e0:
	addcc %o3,%o5,%o3	! f00069e0 9682c00d
	ba Lf0006b18	! f00069e4 1080004d
	add %o2,13,%o2	! f00069e8 9402a00d
Lf00069ec:
	addcc %o3,%o5,%o3	! f00069ec 9682c00d
	bl Lf0006a04	! f00069f0 06800005
	srl %o5,1,%o5	! f00069f4 9b336001
	subcc %o3,%o5,%o3	! f00069f8 96a2c00d
	ba Lf0006b18	! f00069fc 10800047
	add %o2,11,%o2	! f0006a00 9402a00b
Lf0006a04:
	addcc %o3,%o5,%o3	! f0006a04 9682c00d
	ba Lf0006b18	! f0006a08 10800044
	add %o2,9,%o2	! f0006a0c 9402a009
Lf0006a10:
	addcc %o3,%o5,%o3	! f0006a10 9682c00d
	bl Lf0006a40	! f0006a14 0680000b
	srl %o5,1,%o5	! f0006a18 9b336001
	subcc %o3,%o5,%o3	! f0006a1c 96a2c00d
	bl Lf0006a34	! f0006a20 06800005
	srl %o5,1,%o5	! f0006a24 9b336001
	subcc %o3,%o5,%o3	! f0006a28 96a2c00d
	ba Lf0006b18	! f0006a2c 1080003b
	add %o2,7,%o2	! f0006a30 9402a007
Lf0006a34:
	addcc %o3,%o5,%o3	! f0006a34 9682c00d
	ba Lf0006b18	! f0006a38 10800038
	add %o2,5,%o2	! f0006a3c 9402a005
Lf0006a40:
	addcc %o3,%o5,%o3	! f0006a40 9682c00d
	bl Lf0006a58	! f0006a44 06800005
	srl %o5,1,%o5	! f0006a48 9b336001
	subcc %o3,%o5,%o3	! f0006a4c 96a2c00d
	ba Lf0006b18	! f0006a50 10800032
	add %o2,3,%o2	! f0006a54 9402a003
Lf0006a58:
	addcc %o3,%o5,%o3	! f0006a58 9682c00d
	ba Lf0006b18	! f0006a5c 1080002f
	add %o2,1,%o2	! f0006a60 9402a001
Lf0006a64:
	addcc %o3,%o5,%o3	! f0006a64 9682c00d
	bl Lf0006ac4	! f0006a68 06800017
	srl %o5,1,%o5	! f0006a6c 9b336001
	subcc %o3,%o5,%o3	! f0006a70 96a2c00d
	bl Lf0006aa0	! f0006a74 0680000b
	srl %o5,1,%o5	! f0006a78 9b336001
	subcc %o3,%o5,%o3	! f0006a7c 96a2c00d
	bl Lf0006a94	! f0006a80 06800005
	srl %o5,1,%o5	! f0006a84 9b336001
	subcc %o3,%o5,%o3	! f0006a88 96a2c00d
	ba Lf0006b18	! f0006a8c 10800023
	add %o2,-1,%o2	! f0006a90 9402bfff
Lf0006a94:
	addcc %o3,%o5,%o3	! f0006a94 9682c00d
	ba Lf0006b18	! f0006a98 10800020
	add %o2,-3,%o2	! f0006a9c 9402bffd
Lf0006aa0:
	addcc %o3,%o5,%o3	! f0006aa0 9682c00d
	bl Lf0006ab8	! f0006aa4 06800005
	srl %o5,1,%o5	! f0006aa8 9b336001
	subcc %o3,%o5,%o3	! f0006aac 96a2c00d
	ba Lf0006b18	! f0006ab0 1080001a
	add %o2,-5,%o2	! f0006ab4 9402bffb
Lf0006ab8:
	addcc %o3,%o5,%o3	! f0006ab8 9682c00d
	ba Lf0006b18	! f0006abc 10800017
	add %o2,-7,%o2	! f0006ac0 9402bff9
Lf0006ac4:
	addcc %o3,%o5,%o3	! f0006ac4 9682c00d
	bl Lf0006af4	! f0006ac8 0680000b
	srl %o5,1,%o5	! f0006acc 9b336001
	subcc %o3,%o5,%o3	! f0006ad0 96a2c00d
	bl Lf0006ae8	! f0006ad4 06800005
	srl %o5,1,%o5	! f0006ad8 9b336001
	subcc %o3,%o5,%o3	! f0006adc 96a2c00d
	ba Lf0006b18	! f0006ae0 1080000e
	add %o2,-9,%o2	! f0006ae4 9402bff7
Lf0006ae8:
	addcc %o3,%o5,%o3	! f0006ae8 9682c00d
	ba Lf0006b18	! f0006aec 1080000b
	add %o2,-11,%o2	! f0006af0 9402bff5
Lf0006af4:
	addcc %o3,%o5,%o3	! f0006af4 9682c00d
	bl Lf0006b0c	! f0006af8 06800005
	srl %o5,1,%o5	! f0006afc 9b336001
	subcc %o3,%o5,%o3	! f0006b00 96a2c00d
	ba Lf0006b18	! f0006b04 10800005
	add %o2,-13,%o2	! f0006b08 9402bff3
Lf0006b0c:
	addcc %o3,%o5,%o3	! f0006b0c 9682c00d
	ba Lf0006b18	! f0006b10 10800002
	add %o2,-15,%o2	! f0006b14 9402bff1
Lf0006b18:
	subcc %o4,1,%o4	! f0006b18 98a32001
	bge Lf00069a4	! f0006b1c 16bfffa2
	orcc %o3,%g0,%g0	! f0006b20 8092c000
	bl,a Lf0006b2c	! f0006b24 26800002
	add %o3,%o1,%o3	! f0006b28 9602c009
Lf0006b2c:
	orcc %g1,%g0,%g0	! f0006b2c 80904000
	bl,a Lf0006b38	! f0006b30 26800002
	sub %g0,%o3,%o3	! f0006b34 9620000b
Lf0006b38:
	jmpl %o7+8,%g0	! f0006b38 81c3e008
	or %g0,%o3,%o0	! f0006b3c 9010000b
.stret4:
.stret8:
	ld [%i7+8],%o3	! f0006b40 d607e008
	and %o1,4095,%o4	! f0006b44 980a6fff
	sethi %hi(0x0),%o5	! f0006b48 1b000000
	or %o4,%o5,%o5	! f0006b4c 9a13000d
	subcc %o5,%o3,%g0	! f0006b50 80a3400b
	be,a Lf0006b64	! f0006b54 22800004
	ld [%fp+64],%i0	! f0006b58 f007a040
	jmpl %i7+8,%g0	! f0006b5c 81c7e008
	restore %g0,%g0,%g0	! f0006b60 81e80000
Lf0006b64:
	subcc %o1,4,%o1	! f0006b64 92a26004
	ld [%o0+%o1],%o4	! f0006b68 d8020009
	bg Lf0006b64	! f0006b6c 14bffffe
	st %o4,[%i0+%o1]	! f0006b70 d8260009
	add %i7,4,%i7	! f0006b74 be07e004
	jmpl %i7+8,%g0	! f0006b78 81c7e008
	restore %g0,%g0,%g0	! f0006b7c 81e80000
.stret2:
	ld [%i7+8],%o3	! f0006b80 d607e008
	and %o1,4095,%o4	! f0006b84 980a6fff
	sethi %hi(0x0),%o5	! f0006b88 1b000000
	or %o4,%o5,%o5	! f0006b8c 9a13000d
	subcc %o5,%o3,%g0	! f0006b90 80a3400b
	be,a Lf0006ba4	! f0006b94 22800004
	ld [%fp+64],%i0	! f0006b98 f007a040
	jmpl %i7+8,%g0	! f0006b9c 81c7e008
	restore %g0,%g0,%g0	! f0006ba0 81e80000
Lf0006ba4:
	subcc %o1,2,%o1	! f0006ba4 92a26002
	lduh [%o0+%o1],%o4	! f0006ba8 d8120009
	bg Lf0006ba4	! f0006bac 14bffffe
	sth %o4,[%i0+%o1]	! f0006bb0 d8360009
	add %i7,4,%i7	! f0006bb4 be07e004
	jmpl %i7+8,%g0	! f0006bb8 81c7e008
	restore %g0,%g0,%g0	! f0006bbc 81e80000
__ip_umul:
	save %sp,-96,%sp	! f0006bc0 9de3bfa0
	or %g0,%i0,%o0	! f0006bc4 90100018
	call Lf0006500	! f0006bc8 7ffffe4e
	or %g0,%i1,%o1	! f0006bcc 92100019
	st %o0,[%i2+%g0]	! f0006bd0 d0268000
	st %o1,[%i2+4]	! f0006bd4 d226a004
	or %g0,1,%i0	! f0006bd8 b0102001
	jmpl %i7+8,%g0	! f0006bdc 81c7e008
	restore %g0,%g0,%g0	! f0006be0 81e80000
__ip_mul:
	save %sp,-96,%sp	! f0006be4 9de3bfa0
	or %g0,%i0,%o0	! f0006be8 90100018
	call Lf00063e4	! f0006bec 7ffffdfe
	or %g0,%i1,%o1	! f0006bf0 92100019
	st %o0,[%i2+%g0]	! f0006bf4 d0268000
	st %o1,[%i2+4]	! f0006bf8 d226a004
	or %g0,1,%i0	! f0006bfc b0102001
	jmpl %i7+8,%g0	! f0006c00 81c7e008
	restore %g0,%g0,%g0	! f0006c04 81e80000
__ip_umulcc:
	save %sp,-96,%sp	! f0006c08 9de3bfa0
	or %g0,%i0,%o0	! f0006c0c 90100018
	call Lf0006500	! f0006c10 7ffffe3c
	or %g0,%i1,%o1	! f0006c14 92100019
	st %o0,[%i2+%g0]	! f0006c18 d0268000
	st %o1,[%i2+4]	! f0006c1c d226a004
	or %g0,0,%l0	! f0006c20 a0102000
	or %g0,0,%l2	! f0006c24 a4102000
Lf0006c28:
	srl %o0,31,%l1	! f0006c28 a332201f
	sll %l1,3,%l0	! f0006c2c a12c6003
	or %l2,%l0,%l0	! f0006c30 a0148010
	orcc %o0,%g0,%g0	! f0006c34 80920000
	be,a Lf0006c40	! f0006c38 22800002
	or %l0,4,%l0	! f0006c3c a0142004
Lf0006c40:
	ba Lf0006c84	! f0006c40 10800011
	sll %l0,20,%l0	! f0006c44 a12c2014
__ip_mulcc:
	save %sp,-96,%sp	! f0006c48 9de3bfa0
	or %g0,%i0,%o0	! f0006c4c 90100018
	call Lf00063e4	! f0006c50 7ffffde5
	or %g0,%i1,%o1	! f0006c54 92100019
	st %o0,[%i2+%g0]	! f0006c58 d0268000
	st %o1,[%i2+4]	! f0006c5c d226a004
	or %g0,0,%l0	! f0006c60 a0102000
	or %g0,0,%l2	! f0006c64 a4102000
Lf0006c68:
	srl %o0,31,%l1	! f0006c68 a332201f
	sll %l1,3,%l0	! f0006c6c a12c6003
	or %l2,%l0,%l0	! f0006c70 a0148010
	orcc %o0,%g0,%g0	! f0006c74 80920000
	be,a Lf0006c80	! f0006c78 22800002
	or %l0,4,%l0	! f0006c7c a0142004
Lf0006c80:
	sll %l0,20,%l0	! f0006c80 a12c2014
Lf0006c84:
	ld [%i4+%g0],%l1	! f0006c84 e2070000
	sethi %hi(0xf00000),%l2	! f0006c88 25003c00
	andn %l1,%l2,%l1	! f0006c8c a22c4012
	or %l1,%l0,%l1	! f0006c90 a2144010
	st %l1,[%i4+%g0]	! f0006c94 e2270000
	or %g0,1,%i0	! f0006c98 b0102001
	jmpl %i7+8,%g0	! f0006c9c 81c7e008
	restore %g0,%g0,%g0	! f0006ca0 81e80000
__ip_udiv:
	orcc %o1,%g0,%g0	! f0006ca4 80924000
	bne,a Lf0006cb4	! f0006ca8 32800003
	save %sp,-96,%sp	! f0006cac 9de3bfa0
	ba,a Lf0006e84	! f0006cb0 30800075
Lf0006cb4:
	or %g0,%i0,%o0	! f0006cb4 90100018
	ld [%i3+%g0],%o1	! f0006cb8 d206c000
	call Lf0006e8c	! f0006cbc 40000074
	or %g0,%i1,%o2	! f0006cc0 94100019
	orcc %o1,%g0,%g0	! f0006cc4 80924000
	be,a Lf0006d6c	! f0006cc8 22800029
	or %g0,%o1,%i1	! f0006ccc b2100009
	or %g0,%g0,%o0	! f0006cd0 90100000
	xnor %o0,%g0,%o0	! f0006cd4 903a0000
	ba Lf0006d6c	! f0006cd8 10800025
	or %g0,%o1,%i1	! f0006cdc b2100009
__ip_div:
	orcc %o1,%g0,%g0	! f0006ce0 80924000
	bne,a Lf0006cf0	! f0006ce4 32800003
	save %sp,-96,%sp	! f0006ce8 9de3bfa0
	ba,a Lf0006e84	! f0006cec 30800066
Lf0006cf0:
	or %g0,%i0,%o0	! f0006cf0 90100018
	ld [%i3+%g0],%o1	! f0006cf4 d206c000
	call Lf0006e98	! f0006cf8 40000068
	or %g0,%i1,%o2	! f0006cfc 94100019
	orcc %o1,%g0,%g0	! f0006d00 80924000
	bge,a Lf0006d3c	! f0006d04 3680000e
	nop	! f0006d08 01000000
	or %g0,-1,%l1	! f0006d0c a2103fff
	subcc %l1,%o1,%g0	! f0006d10 80a44009
	bne,a Lf0006d2c	! f0006d14 32800006
	nop	! f0006d18 01000000
	sethi %hi(0x80000000),%l1	! f0006d1c 23200000
	orcc %o0,%g0,%g0	! f0006d20 80920000
	bneg,a Lf0006d6c	! f0006d24 2c800012
	or %g0,%g0,%i1	! f0006d28 b2100000
Lf0006d2c:
	sethi %hi(0x80000000),%l1	! f0006d2c 23200000
	or %g0,%l1,%o0	! f0006d30 90100011
	ba Lf0006d6c	! f0006d34 1080000e
	or %g0,%g0,%i1	! f0006d38 b2100000
Lf0006d3c:
	orcc %o1,%g0,%g0	! f0006d3c 80924000
	bne Lf0006d5c	! f0006d40 12800007
	nop	! f0006d44 01000000
	sethi %hi(0x7ffffc00),%l1	! f0006d48 231fffff
	or %l1,1023,%l1	! f0006d4c a21463ff
	subcc %o0,%l1,%g0	! f0006d50 80a20011
	bleu,a Lf0006d6c	! f0006d54 28800006
	or %g0,%o1,%i1	! f0006d58 b2100009
Lf0006d5c:
	sethi %hi(0x7ffffc00),%o0	! f0006d5c 111fffff
	or %o0,1023,%o0	! f0006d60 901223ff
	ba Lf0006d6c	! f0006d64 10800002
	or %g0,%g0,%i1	! f0006d68 b2100000
Lf0006d6c:
	st %o0,[%i2+%g0]	! f0006d6c d0268000
	or %g0,1,%i0	! f0006d70 b0102001
	jmpl %i7+8,%g0	! f0006d74 81c7e008
	restore %g0,%g0,%g0	! f0006d78 81e80000
__ip_udivcc:
	orcc %o1,%g0,%g0	! f0006d7c 80924000
	bne,a Lf0006d8c	! f0006d80 32800003
	save %sp,-96,%sp	! f0006d84 9de3bfa0
	ba,a Lf0006e84	! f0006d88 3080003f
Lf0006d8c:
	or %g0,%i0,%o0	! f0006d8c 90100018
	ld [%i3+%g0],%o1	! f0006d90 d206c000
	call Lf0006e8c	! f0006d94 4000003e
	or %g0,%i1,%o2	! f0006d98 94100019
	or %g0,%g0,%l2	! f0006d9c a4100000
	orcc %o1,%g0,%g0	! f0006da0 80924000
	be,a Lf0006dbc	! f0006da4 22800006
	or %g0,%o1,%i1	! f0006da8 b2100009
	or %g0,%g0,%o0	! f0006dac 90100000
	xnor %o0,%g0,%o0	! f0006db0 903a0000
	or %l2,2,%l2	! f0006db4 a414a002
	or %g0,%o1,%i1	! f0006db8 b2100009
Lf0006dbc:
	st %o0,[%i2+%g0]	! f0006dbc d0268000
	or %g0,%o0,%l3	! f0006dc0 a6100008
	or %g0,%o0,%l4	! f0006dc4 a8100008
	or %g0,%l3,%o0	! f0006dc8 90100013
	ba Lf0006c28	! f0006dcc 10bfff97
	or %g0,1,%i0	! f0006dd0 b0102001
__ip_divcc:
	orcc %o1,%g0,%g0	! f0006dd4 80924000
	bne,a Lf0006de4	! f0006dd8 32800003
	save %sp,-96,%sp	! f0006ddc 9de3bfa0
	ba,a Lf0006e84	! f0006de0 30800029
Lf0006de4:
	or %g0,%i0,%o0	! f0006de4 90100018
	ld [%i3+%g0],%o1	! f0006de8 d206c000
	call Lf0006e98	! f0006dec 4000002b
	or %g0,%i1,%o2	! f0006df0 94100019
	or %g0,%g0,%l2	! f0006df4 a4100000
	orcc %o1,%g0,%g0	! f0006df8 80924000
	bge,a Lf0006e38	! f0006dfc 3680000f
	nop	! f0006e00 01000000
	or %g0,-1,%l1	! f0006e04 a2103fff
	subcc %l1,%o1,%g0	! f0006e08 80a44009
	bne,a Lf0006e24	! f0006e0c 32800006
	nop	! f0006e10 01000000
	sethi %hi(0x80000000),%l1	! f0006e14 23200000
	orcc %o0,%g0,%g0	! f0006e18 80920000
	bneg,a Lf0006e6c	! f0006e1c 2c800014
	or %g0,%g0,%i1	! f0006e20 b2100000
Lf0006e24:
	or %l2,2,%l2	! f0006e24 a414a002
	sethi %hi(0x80000000),%l1	! f0006e28 23200000
	or %g0,%l1,%o0	! f0006e2c 90100011
	ba Lf0006e6c	! f0006e30 1080000f
	or %g0,%g0,%i1	! f0006e34 b2100000
Lf0006e38:
	orcc %o1,%g0,%g0	! f0006e38 80924000
	bne Lf0006e58	! f0006e3c 12800007
	nop	! f0006e40 01000000
	sethi %hi(0x7ffffc00),%l1	! f0006e44 231fffff
	or %l1,1023,%l1	! f0006e48 a21463ff
	subcc %o0,%l1,%g0	! f0006e4c 80a20011
	bleu,a Lf0006e6c	! f0006e50 28800007
	or %g0,%o1,%i1	! f0006e54 b2100009
Lf0006e58:
	or %l2,2,%l2	! f0006e58 a414a002
	sethi %hi(0x7ffffc00),%o0	! f0006e5c 111fffff
	or %o0,1023,%o0	! f0006e60 901223ff
	ba Lf0006e6c	! f0006e64 10800002
	or %g0,%g0,%i1	! f0006e68 b2100000
Lf0006e6c:
	or %g0,%o0,%l3	! f0006e6c a6100008
	st %o0,[%i2+%g0]	! f0006e70 d0268000
	or %g0,%o0,%l4	! f0006e74 a8100008
	or %g0,%l3,%o0	! f0006e78 90100013
	ba Lf0006c68	! f0006e7c 10bfff7b
	or %g0,1,%i0	! f0006e80 b0102001
Lf0006e84:
	jmpl %o7+8,%g0	! f0006e84 81c3e008
	or %g0,-2,%o0	! f0006e88 90103ffe
Lf0006e8c:
	save %sp,-256,%sp	! f0006e8c 9de3bf00
	ba Lf0006ec8	! f0006e90 1080000e
	or %g0,0,%l3	! f0006e94 a6102000
Lf0006e98:
	save %sp,-256,%sp	! f0006e98 9de3bf00
	orcc %i2,%i1,%g0	! f0006e9c 80968019
	bge Lf0006ec8	! f0006ea0 1680000a
	xor %i2,%i1,%l3	! f0006ea4 a61e8019
	orcc %i2,%g0,%g0	! f0006ea8 80968000
	bge Lf0006ebc	! f0006eac 16800004
	orcc %i1,%g0,%g0	! f0006eb0 80964000
	bge Lf0006ec8	! f0006eb4 16800005
	sub %g0,%i2,%i2	! f0006eb8 b420001a
Lf0006ebc:
	subcc %g0,%i0,%i0	! f0006ebc b0a00018
	ba Lf0006ec8	! f0006ec0 10800002
	subx %g0,%i1,%i1	! f0006ec4 b2600019
Lf0006ec8:
	subcc %i2,%i1,%g0	! f0006ec8 80a68019
	bgu,a Lf0006ef4	! f0006ecc 3880000a
	or %g0,0,%l1	! f0006ed0 a2102000
	or %g0,%i1,%o0	! f0006ed4 90100019
	call Lf0006600	! f0006ed8 7ffffdca
	or %g0,%i2,%o1	! f0006edc 9210001a
	or %g0,%o0,%l1	! f0006ee0 a2100008
	orcc %o3,%g0,%g0	! f0006ee4 8092c000
	bge,a Lf0006ef4	! f0006ee8 36800003
	or %g0,%o3,%i1	! f0006eec b210000b
	add %o3,%i2,%i1	! f0006ef0 b202c01a
Lf0006ef4:
	orcc %i1,%g0,%g0	! f0006ef4 80964000
	bne,a Lf0006f28	! f0006ef8 3280000c
	or %g0,0,%l0	! f0006efc a0102000
	or %g0,%i0,%o0	! f0006f00 90100018
	call Lf0006600	! f0006f04 7ffffdbf
	or %g0,%i2,%o1	! f0006f08 9210001a
	or %g0,%o0,%i0	! f0006f0c b0100008
	orcc %o3,%g0,%g0	! f0006f10 8092c000
	bge,a Lf0006f20	! f0006f14 36800003
	or %g0,%o3,%i2	! f0006f18 b410000b
	add %o3,%i2,%i2	! f0006f1c b402c01a
Lf0006f20:
	ba Lf0006f68	! f0006f20 10800012
	or %g0,%l1,%i1	! f0006f24 b2100011
Lf0006f28:
	or %g0,32,%l4	! f0006f28 a8102020
	addcc %i0,%i0,%i0	! f0006f2c b0860018
Lf0006f30:
	addxcc %i1,%i1,%i1	! f0006f30 b2c64019
	bcs Lf0006f48	! f0006f34 0a800005
	add %l0,%l0,%l0	! f0006f38 a0040010
	subcc %i1,%i2,%g0	! f0006f3c 80a6401a
	bcs,a Lf0006f54	! f0006f40 2a800005
	subcc %l4,1,%l4	! f0006f44 a8a52001
Lf0006f48:
	sub %i1,%i2,%i1	! f0006f48 b226401a
	add %l0,1,%l0	! f0006f4c a0042001
	subcc %l4,1,%l4	! f0006f50 a8a52001
Lf0006f54:
	bg,a Lf0006f30	! f0006f54 34bffff7
	addcc %i0,%i0,%i0	! f0006f58 b0860018
	or %g0,%i1,%i2	! f0006f5c b4100019
	or %g0,%l1,%i1	! f0006f60 b2100011
	or %g0,%l0,%i0	! f0006f64 b0100010
Lf0006f68:
	orcc %l3,%g0,%g0	! f0006f68 8094c000
	bge Lf0006f80	! f0006f6c 16800005
	nop	! f0006f70 01000000
	sub %g0,%i2,%i2	! f0006f74 b420001a
	subcc %g0,%i0,%i0	! f0006f78 b0a00018
	subx %g0,%i1,%i1	! f0006f7c b2600019
Lf0006f80:
	jmpl %i7+8,%g0	! f0006f80 81c7e008
	restore %g0,%g0,%g0	! f0006f84 81e80000
multiply_check:
	rd %wim,%l3	! f0006f88 a7500000
	or %g0,1,%l5	! f0006f8c aa102001
	sll %l5,%l0,%l5	! f0006f90 ab2d4010
	andcc %l5,%l3,%g0	! f0006f94 808d4013
	bne _sys_trap	! f0006f98 12bff076
	or %g0,2,%l4	! f0006f9c a8102002
	ld [%l1+%g0],%l4	! f0006fa0 e8044000
	srl %l4,30,%l7	! f0006fa4 af35201e
	subcc %l7,2,%g0	! f0006fa8 80a5e002
	bne,a _sys_trap	! f0006fac 32bff071
	or %g0,2,%l4	! f0006fb0 a8102002
	sethi %hi(Ldata),%l7	! f0006fb4 2f3c0429
	or %l7,%lo(Ldata),%l7	! f0006fb8 ae15e3c0
	std %g2,[%l7+%g0]	! f0006fbc c43dc000
	st %g1,[%l7+8]	! f0006fc0 c225e008
	srl %l4,13,%l3	! f0006fc4 a735200d
	andcc %l3,1,%l3	! f0006fc8 a68ce001
	be Lf0006fdc	! f0006fcc 02800004
	sll %l4,19,%o1	! f0006fd0 932d2013
	ba Lf0006fe8	! f0006fd4 10800005
	sra %o1,19,%o1	! f0006fd8 933a6013
Lf0006fdc:
	call Lf0007114	! f0006fdc 4000004e
	and %l4,31,%o0	! f0006fe0 900d201f
	or %g0,%o0,%o1	! f0006fe4 92100008
Lf0006fe8:
	srl %l4,14,%o0	! f0006fe8 9135200e
	call Lf0007114	! f0006fec 4000004a
	and %o0,31,%o0	! f0006ff0 900a201f
	srl %l4,19,%l5	! f0006ff4 ab352013
	and %l5,63,%l5	! f0006ff8 aa0d603f
	subcc %l5,10,%g0	! f0006ffc 80a5600a
	bne Lf0007024	! f0007000 12800009
	subcc %l5,11,%g0	! f0007004 80a5600b
	call Lf0006500	! f0007008 7ffffd3e
	nop	! f000700c 01000000
	wr %o1,%g0,%y	! f0007010 81824000
	srl %l4,25,%o2	! f0007014 95352019
	call Lf00071d8	! f0007018 40000070
	and %o2,31,%o2	! f000701c 940aa01f
	ba,a Lf00070f4	! f0007020 30800035
Lf0007024:
	bne Lf0007048	! f0007024 12800009
	subcc %l5,26,%g0	! f0007028 80a5601a
	call Lf00063e4	! f000702c 7ffffcee
	nop	! f0007030 01000000
	wr %o1,%g0,%y	! f0007034 81824000
	srl %l4,25,%o2	! f0007038 95352019
	call Lf00071d8	! f000703c 40000067
	and %o2,31,%o2	! f0007040 940aa01f
	ba,a Lf00070f4	! f0007044 3080002c
Lf0007048:
	bne Lf0007094	! f0007048 12800013
	subcc %l5,27,%g0	! f000704c 80a5601b
	call Lf0006500	! f0007050 7ffffd2c
	nop	! f0007054 01000000
	wr %o1,%g0,%y	! f0007058 81824000
	srl %l4,25,%o2	! f000705c 95352019
	call Lf00071d8	! f0007060 4000005e
	and %o2,31,%o2	! f0007064 940aa01f
	srl %o0,31,%o4	! f0007068 9932201f
	sll %o4,3,%o4	! f000706c 992b2003
	orcc %o0,%g0,%g0	! f0007070 80920000
	be,a Lf000707c	! f0007074 22800002
	or %o4,4,%o4	! f0007078 98132004
Lf000707c:
	orcc %o1,%g0,%g0	! f000707c 80924000
	sll %o4,20,%o4	! f0007080 992b2014
	sethi %hi(0xf00000),%o3	! f0007084 17003c00
	andn %l0,%o3,%l0	! f0007088 a02c000b
	or %l0,%o4,%l0	! f000708c a014000c
	ba,a Lf00070f4	! f0007090 30800019
Lf0007094:
	bne Lf00070dc	! f0007094 12800012
	orcc %o1,%g0,%g0	! f0007098 80924000
	call Lf00063e4	! f000709c 7ffffcd2
	nop	! f00070a0 01000000
	wr %o1,%g0,%y	! f00070a4 81824000
	srl %l4,25,%o2	! f00070a8 95352019
	call Lf00071d8	! f00070ac 4000004b
	and %o2,31,%o2	! f00070b0 940aa01f
	srl %o0,31,%o3	! f00070b4 9732201f
	sll %o3,3,%o4	! f00070b8 992ae003
	orcc %o0,%g0,%g0	! f00070bc 80920000
	be,a Lf00070c8	! f00070c0 22800002
	or %o4,4,%o4	! f00070c4 98132004
Lf00070c8:
	sll %o4,20,%o4	! f00070c8 992b2014
	sethi %hi(0xf00000),%o3	! f00070cc 17003c00
	andn %l0,%o3,%l0	! f00070d0 a02c000b
	or %l0,%o4,%l0	! f00070d4 a014000c
	ba,a Lf00070f4	! f00070d8 30800007
Lf00070dc:
	sethi %hi(Ldata),%l7	! f00070dc 2f3c0429
	or %l7,%lo(Ldata),%l7	! f00070e0 ae15e3c0
	ldd [%l7+%g0],%g2	! f00070e4 c41dc000
	ld [%l7+8],%g1	! f00070e8 c205e008
	ba _sys_trap	! f00070ec 10bff021
	or %g0,2,%l4	! f00070f0 a8102002
Lf00070f4:
	sethi %hi(Ldata),%l7	! f00070f4 2f3c0429
	or %l7,%lo(Ldata),%l7	! f00070f8 ae15e3c0
	ldd [%l7+%g0],%g2	! f00070fc c41dc000
	ld [%l7+8],%g1	! f0007100 c205e008
	wr %l0,%g0,%psr	! f0007104 818c0000
	nop	! f0007108 01000000
	jmpl %l2+%g0,%g0	! f000710c 81c48000
	rett %l2+4	! f0007110 81cca004
Lf0007114:
	subcc %o0,15,%g0	! f0007114 80a2200f
	sethi %hi(Lf0007158),%g1	! f0007118 033c001c
	or %g1,%lo(Lf0007158),%g1	! f000711c 82106158
	ble Lf0007144	! f0007120 04800009
	sll %o0,2,%g2	! f0007124 852a2002
	restore %g0,%g0,%g0	! f0007128 81e80000
	jmpl %g1+%g2,%g0	! f000712c 81c04002
	ba Lf0007138	! f0007130 10800002
	nop	! f0007134 01000000
Lf0007138:
	save %g0,%g0,%g0	! f0007138 81e00000
	jmpl %o7+8,%g0	! f000713c 81c3e008
	or %g0,%g1,%o0	! f0007140 90100001
Lf0007144:
	sethi %hi(Ldata),%l7	! f0007144 2f3c0429
	or %l7,%lo(Ldata),%l7	! f0007148 ae15e3c0
	jmpl %g1+%g2,%g0	! f000714c 81c04002
	jmpl %o7+8,%g0	! f0007150 81c3e008
	nop	! f0007154 01000000
Lf0007158:
	or %g0,%g0,%o0	! f0007158 90100000
	ld [%l7+8],%o0	! f000715c d005e008
	ld [%l7+%g0],%o0	! f0007160 d005c000
	or %g0,%g3,%o0	! f0007164 90100003
	or %g0,%g4,%o0	! f0007168 90100004
	or %g0,%g5,%o0	! f000716c 90100005
	or %g0,%g6,%o0	! f0007170 90100006
	or %g0,%g7,%o0	! f0007174 90100007
	or %g0,%i0,%o0	! f0007178 90100018
	or %g0,%i1,%o0	! f000717c 90100019
	or %g0,%i2,%o0	! f0007180 9010001a
	or %g0,%i3,%o0	! f0007184 9010001b
	or %g0,%i4,%o0	! f0007188 9010001c
	or %g0,%i5,%o0	! f000718c 9010001d
	or %g0,%fp,%o0	! f0007190 9010001e
	or %g0,%i7,%o0	! f0007194 9010001f
	or %g0,%l0,%g1	! f0007198 82100010
	or %g0,%l1,%g1	! f000719c 82100011
	or %g0,%l2,%g1	! f00071a0 82100012
	or %g0,%l3,%g1	! f00071a4 82100013
	or %g0,%l4,%g1	! f00071a8 82100014
	or %g0,%l5,%g1	! f00071ac 82100015
	or %g0,%l6,%g1	! f00071b0 82100016
	or %g0,%l7,%g1	! f00071b4 82100017
	or %g0,%i0,%g1	! f00071b8 82100018
	or %g0,%i1,%g1	! f00071bc 82100019
	or %g0,%i2,%g1	! f00071c0 8210001a
	or %g0,%i3,%g1	! f00071c4 8210001b
	or %g0,%i4,%g1	! f00071c8 8210001c
	or %g0,%i5,%g1	! f00071cc 8210001d
	or %g0,%fp,%g1	! f00071d0 8210001e
	or %g0,%i7,%g1	! f00071d4 8210001f
Lf00071d8:
	subcc %o2,15,%g0	! f00071d8 80a2a00f
	sethi %hi(Lf0007220),%g2	! f00071dc 053c001c
	or %g2,%lo(Lf0007220),%g2	! f00071e0 8410a220
	ble Lf000720c	! f00071e4 0480000a
	sll %o2,2,%g3	! f00071e8 872aa002
	or %g0,%o0,%g1	! f00071ec 82100008
	restore %g0,%g0,%g0	! f00071f0 81e80000
	jmpl %g2+%g3,%g0	! f00071f4 81c08003
	ba Lf0007200	! f00071f8 10800002
	nop	! f00071fc 01000000
Lf0007200:
	save %g0,%g0,%g0	! f0007200 81e00000
	jmpl %o7+8,%g0	! f0007204 81c3e008
	nop	! f0007208 01000000
Lf000720c:
	sethi %hi(Ldata),%l7	! f000720c 2f3c0429
	or %l7,%lo(Ldata),%l7	! f0007210 ae15e3c0
	jmpl %g2+%g3,%g0	! f0007214 81c08003
	jmpl %o7+8,%g0	! f0007218 81c3e008
	nop	! f000721c 01000000
Lf0007220:
	or %g0,%o0,%g0	! f0007220 80100008
	st %o0,[%l7+8]	! f0007224 d025e008
	st %o0,[%l7+%g0]	! f0007228 d025c000
	st %o0,[%l7+4]	! f000722c d025e004
	or %g0,%o0,%g4	! f0007230 88100008
	or %g0,%o0,%g5	! f0007234 8a100008
	or %g0,%o0,%g6	! f0007238 8c100008
	or %g0,%o0,%g7	! f000723c 8e100008
	or %g0,%o0,%i0	! f0007240 b0100008
	or %g0,%o0,%i1	! f0007244 b2100008
	or %g0,%o0,%i2	! f0007248 b4100008
	or %g0,%o0,%i3	! f000724c b6100008
	or %g0,%o0,%i4	! f0007250 b8100008
	or %g0,%o0,%i5	! f0007254 ba100008
	or %g0,%o0,%fp	! f0007258 bc100008
	or %g0,%o0,%i7	! f000725c be100008
	or %g0,%g1,%l0	! f0007260 a0100001
	or %g0,%g1,%l1	! f0007264 a2100001
	or %g0,%g1,%l2	! f0007268 a4100001
	or %g0,%g1,%l3	! f000726c a6100001
	or %g0,%g1,%l4	! f0007270 a8100001
	or %g0,%g1,%l5	! f0007274 aa100001
	or %g0,%g1,%l6	! f0007278 ac100001
	or %g0,%g1,%l7	! f000727c ae100001
	or %g0,%g1,%i0	! f0007280 b0100001
	or %g0,%g1,%i1	! f0007284 b2100001
	or %g0,%g1,%i2	! f0007288 b4100001
	or %g0,%g1,%i3	! f000728c b6100001
	or %g0,%g1,%i4	! f0007290 b8100001
	or %g0,%g1,%i5	! f0007294 ba100001
	or %g0,%g1,%fp	! f0007298 bc100001
	or %g0,%g1,%i7	! f000729c be100001
_memcpy:
	subcc %o2,9,%g0	! f00072a0 80a2a009
	ble Lf0007414	! f00072a4 0480005c
	or %g0,%o0,%g2	! f00072a8 84100008
	andcc %o1,3,%o5	! f00072ac 9a8a6003
	be Lf00072fc	! f00072b0 02800013
	subcc %o5,2,%g0	! f00072b4 80a36002
	be Lf00072e0	! f00072b8 0280000a
	subcc %o5,3,%g0	! f00072bc 80a36003
	ldub [%o1+%g0],%o3	! f00072c0 d60a4000
	add %o1,1,%o1	! f00072c4 92026001
	stb %o3,[%o0+%g0]	! f00072c8 d62a0000
	add %o0,1,%o0	! f00072cc 90022001
	bne Lf00072e0	! f00072d0 12800004
	sub %o2,1,%o2	! f00072d4 9422a001
	ba Lf0007300	! f00072d8 1080000a
	andcc %o0,3,%o5	! f00072dc 9a8a2003
Lf00072e0:
	lduh [%o1+%g0],%o3	! f00072e0 d6124000
	add %o1,2,%o1	! f00072e4 92026002
	srl %o3,8,%o4	! f00072e8 9932e008
	stb %o4,[%o0+%g0]	! f00072ec d82a0000
	stb %o3,[%o0+1]	! f00072f0 d62a2001
	add %o0,2,%o0	! f00072f4 90022002
	sub %o2,2,%o2	! f00072f8 9422a002
Lf00072fc:
	andcc %o0,3,%o5	! f00072fc 9a8a2003
Lf0007300:
	be Lf00073f0	! f0007300 0280003c
	subcc %o5,2,%g0	! f0007304 80a36002
	be Lf00073a4	! f0007308 02800027
	subcc %o5,3,%g0	! f000730c 80a36003
	ld [%o1+%g0],%o4	! f0007310 d8024000
	add %o1,4,%o1	! f0007314 92026004
	srl %o4,24,%o5	! f0007318 9b332018
	stb %o5,[%o0+%g0]	! f000731c da2a0000
	bne Lf0007360	! f0007320 12800010
	add %o0,1,%o0	! f0007324 90022001
	sub %o2,1,%o2	! f0007328 9422a001
	andn %o2,3,%o3	! f000732c 962aa003
	sub %o1,%o0,%o1	! f0007330 92224008
Lf0007334:
	sll %o4,8,%g1	! f0007334 832b2008
	ld [%o1+%o0],%o4	! f0007338 d8024008
	subcc %o3,4,%o3	! f000733c 96a2e004
	srl %o4,24,%o5	! f0007340 9b332018
	or %o5,%g1,%g1	! f0007344 82134001
	st %g1,[%o0+%g0]	! f0007348 c2220000
	bne Lf0007334	! f000734c 12bffffa
	add %o0,4,%o0	! f0007350 90022004
	sub %o1,3,%o1	! f0007354 92226003
	ba Lf0007424	! f0007358 10800033
	and %o2,3,%o2	! f000735c 940aa003
Lf0007360:
	srl %o4,8,%o5	! f0007360 9b332008
	sth %o5,[%o0+%g0]	! f0007364 da320000
	add %o0,2,%o0	! f0007368 90022002
	sub %o2,3,%o2	! f000736c 9422a003
	andn %o2,3,%o3	! f0007370 962aa003
	sub %o1,%o0,%o1	! f0007374 92224008
Lf0007378:
	sll %o4,24,%g1	! f0007378 832b2018
	ld [%o1+%o0],%o4	! f000737c d8024008
	subcc %o3,4,%o3	! f0007380 96a2e004
	srl %o4,8,%o5	! f0007384 9b332008
	or %o5,%g1,%g1	! f0007388 82134001
	st %g1,[%o0+%g0]	! f000738c c2220000
	bne Lf0007378	! f0007390 12bffffa
	add %o0,4,%o0	! f0007394 90022004
	sub %o1,1,%o1	! f0007398 92226001
	ba Lf0007424	! f000739c 10800022
	and %o2,3,%o2	! f00073a0 940aa003
Lf00073a4:
	ld [%o1+%g0],%o4	! f00073a4 d8024000
	add %o1,4,%o1	! f00073a8 92026004
	srl %o4,16,%o5	! f00073ac 9b332010
	sth %o5,[%o0+%g0]	! f00073b0 da320000
	add %o0,2,%o0	! f00073b4 90022002
	sub %o2,2,%o2	! f00073b8 9422a002
	andn %o2,3,%o3	! f00073bc 962aa003
	sub %o1,%o0,%o1	! f00073c0 92224008
Lf00073c4:
	sll %o4,16,%g1	! f00073c4 832b2010
	ld [%o1+%o0],%o4	! f00073c8 d8024008
	subcc %o3,4,%o3	! f00073cc 96a2e004
	srl %o4,16,%o5	! f00073d0 9b332010
	or %o5,%g1,%g1	! f00073d4 82134001
	st %g1,[%o0+%g0]	! f00073d8 c2220000
	bne Lf00073c4	! f00073dc 12bffffa
	add %o0,4,%o0	! f00073e0 90022004
	sub %o1,2,%o1	! f00073e4 92226002
	ba Lf0007424	! f00073e8 1080000f
	and %o2,3,%o2	! f00073ec 940aa003
Lf00073f0:
	andn %o2,3,%o3	! f00073f0 962aa003
	sub %o1,%o0,%o1	! f00073f4 92224008
Lf00073f8:
	ld [%o1+%o0],%o4	! f00073f8 d8024008
	subcc %o3,4,%o3	! f00073fc 96a2e004
	st %o4,[%o0+%g0]	! f0007400 d8220000
	bg Lf00073f8	! f0007404 14bffffd
	add %o0,4,%o0	! f0007408 90022004
	ba Lf0007424	! f000740c 10800006
	and %o2,3,%o2	! f0007410 940aa003
Lf0007414:
	ba Lf0007424	! f0007414 10800004
	sub %o1,%o0,%o1	! f0007418 92224008
Lf000741c:
	stb %o4,[%o0+%g0]	! f000741c d82a0000
	add %o0,1,%o0	! f0007420 90022001
Lf0007424:
	subcc %o2,1,%o2	! f0007424 94a2a001
	bge,a Lf000741c	! f0007428 36bffffd
	ldub [%o1+%o0],%o4	! f000742c d80a4008
	jmpl %o7+8,%g0	! f0007430 81c3e008
	or %g0,%g2,%o0	! f0007434 90100002
_strlen:
	or %g0,%o0,%o1	! f0007438 92100008
	andcc %o1,3,%o3	! f000743c 968a6003
	be Lf00074a8	! f0007440 0280001a
	or %g0,%g0,%o0	! f0007444 90100000
	subcc %o3,2,%g0	! f0007448 80a2e002
	be Lf0007470	! f000744c 02800009
	subcc %o3,3,%g0	! f0007450 80a2e003
	ldub [%o1+%g0],%o3	! f0007454 d60a4000
	add %o1,1,%o1	! f0007458 92026001
	be Lf000749c	! f000745c 02800010
	orcc %o3,%g0,%g0	! f0007460 8092c000
	bne,a Lf0007470	! f0007464 32800003
	add %o0,1,%o0	! f0007468 90022001
	ba,a Lf00074e8	! f000746c 3080001f
Lf0007470:
	lduh [%o1+%g0],%o3	! f0007470 d6124000
	add %o1,2,%o1	! f0007474 92026002
	srl %o3,8,%o4	! f0007478 9932e008
	orcc %o4,%g0,%g0	! f000747c 80930000
	bne,a Lf000748c	! f0007480 32800003
	add %o0,1,%o0	! f0007484 90022001
	ba,a Lf00074e8	! f0007488 30800018
Lf000748c:
	andcc %o3,255,%o3	! f000748c 968ae0ff
	bne,a Lf00074a8	! f0007490 32800006
	add %o0,1,%o0	! f0007494 90022001
	ba,a Lf00074e8	! f0007498 30800014
Lf000749c:
	bne,a Lf00074a8	! f000749c 32800003
	add %o0,1,%o0	! f00074a0 90022001
	ba,a Lf00074e8	! f00074a4 30800011
Lf00074a8:
	sethi %hi(0x7efefc00),%o3	! f00074a8 171fbfbf
	or %o3,767,%o3	! f00074ac 9612e2ff
	sethi %hi(0x81010000),%o4	! f00074b0 19204040
	or %o4,256,%o4	! f00074b4 98132100
Lf00074b8:
	ld [%o1+%g0],%o2	! f00074b8 d4024000
	add %o1,4,%o1	! f00074bc 92026004
	add %o2,%o3,%o5	! f00074c0 9a02800b
	xor %o5,%o2,%o5	! f00074c4 9a1b400a
	and %o5,%o4,%o5	! f00074c8 9a0b400c
	subcc %o5,%o4,%g0	! f00074cc 80a3400c
	be,a Lf00074b8	! f00074d0 22bffffa
	add %o0,4,%o0	! f00074d4 90022004
	sethi %hi(0xff000000),%o5	! f00074d8 1b3fc000
	andcc %o2,%o5,%g0	! f00074dc 808a800d
	bne Lf00074f0	! f00074e0 12800004
	srl %o5,8,%o5	! f00074e4 9b336008
Lf00074e8:
	jmpl %o7+8,%g0	! f00074e8 81c3e008
	nop	! f00074ec 01000000
Lf00074f0:
	andcc %o2,%o5,%g0	! f00074f0 808a800d
	bne Lf0007504	! f00074f4 12800004
	srl %o5,8,%o5	! f00074f8 9b336008
	jmpl %o7+8,%g0	! f00074fc 81c3e008
	add %o0,1,%o0	! f0007500 90022001
Lf0007504:
	andcc %o2,%o5,%g0	! f0007504 808a800d
	bne Lf0007518	! f0007508 12800004
	andcc %o2,255,%g0	! f000750c 808aa0ff
	jmpl %o7+8,%g0	! f0007510 81c3e008
	add %o0,2,%o0	! f0007514 90022002
Lf0007518:
	bne,a Lf00074b8	! f0007518 32bfffe8
	add %o0,4,%o0	! f000751c 90022004
	jmpl %o7+8,%g0	! f0007520 81c3e008
	add %o0,3,%o0	! f0007524 90022003
_strcpy:
	save %sp,-64,%sp	! f0007528 9de3bfc0
	andcc %i1,3,%i3	! f000752c b68e6003
	be Lf00075a0	! f0007530 0280001c
	or %g0,%i0,%i2	! f0007534 b4100018
	subcc %i3,2,%g0	! f0007538 80a6e002
	be Lf0007564	! f000753c 0280000a
	subcc %i3,3,%g0	! f0007540 80a6e003
	ldub [%i1+%g0],%i3	! f0007544 f60e4000
	add %i1,1,%i1	! f0007548 b2066001
	stb %i3,[%i0+%g0]	! f000754c f62e0000
	be Lf0007594	! f0007550 02800011
	orcc %i3,%g0,%g0	! f0007554 8096c000
	bne Lf0007564	! f0007558 12800003
	add %i0,1,%i0	! f000755c b0062001
	ba,a Lf00078c0	! f0007560 308000d8
Lf0007564:
	lduh [%i1+%g0],%i3	! f0007564 f6164000
	add %i1,2,%i1	! f0007568 b2066002
	srl %i3,8,%i4	! f000756c b936e008
	orcc %i4,%g0,%g0	! f0007570 80970000
	stb %i4,[%i0+%g0]	! f0007574 f82e0000
	bne,a Lf0007584	! f0007578 32800003
	stb %i3,[%i0+1]	! f000757c f62e2001
	ba,a Lf00078c0	! f0007580 308000d0
Lf0007584:
	andcc %i3,255,%i3	! f0007584 b68ee0ff
	bne Lf00075a0	! f0007588 12800006
	add %i0,2,%i0	! f000758c b0062002
	ba,a Lf00078c0	! f0007590 308000cc
Lf0007594:
	bne Lf00075a0	! f0007594 12800003
	add %i0,1,%i0	! f0007598 b0062001
	ba,a Lf00078c0	! f000759c 308000c9
Lf00075a0:
	sethi %hi(0x7efefc00),%l0	! f00075a0 211fbfbf
	or %l0,767,%l0	! f00075a4 a01422ff
	sethi %hi(0x81010000),%l1	! f00075a8 23204040
	or %l1,256,%l1	! f00075ac a2146100
	sethi %hi(0xff000000),%l2	! f00075b0 253fc000
	sethi %hi(0xff0000),%l3	! f00075b4 27003fc0
	andcc %i0,3,%i3	! f00075b8 b68e2003
	be Lf000786c	! f00075bc 028000ac
	srl %l3,8,%l4	! f00075c0 a934e008
	subcc %i3,2,%g0	! f00075c4 80a6e002
	be Lf00077a0	! f00075c8 02800076
	subcc %i3,3,%g0	! f00075cc 80a6e003
	ld [%i1+%g0],%i3	! f00075d0 f6064000
	add %i1,4,%i1	! f00075d4 b2066004
	be Lf00076c0	! f00075d8 0280003a
	andcc %i3,%l2,%g0	! f00075dc 808ec012
	bne Lf00075ec	! f00075e0 12800003
	andcc %i3,%l3,%g0	! f00075e4 808ec013
	ba,a Lf00078c8	! f00075e8 308000b8
Lf00075ec:
	bne Lf00075f8	! f00075ec 12800003
	andcc %i3,%l4,%g0	! f00075f0 808ec014
	ba,a Lf00076ac	! f00075f4 3080002e
Lf00075f8:
	bne Lf0007604	! f00075f8 12800003
	andcc %i3,255,%g0	! f00075fc 808ee0ff
	ba,a Lf00076a4	! f0007600 30800029
Lf0007604:
	be Lf00076a0	! f0007604 02800027
	srl %i3,24,%o3	! f0007608 9736e018
	stb %o3,[%i0+%g0]	! f000760c d62e0000
	srl %i3,8,%o3	! f0007610 9736e008
	sth %o3,[%i0+1]	! f0007614 d6362001
	add %i0,3,%i0	! f0007618 b0062003
	or %g0,%i3,%o3	! f000761c 9610001b
	or %g0,24,%o0	! f0007620 90102018
	ba Lf0007630	! f0007624 10800003
	or %g0,8,%o1	! f0007628 92102008
Lf000762c:
	add %i0,4,%i0	! f000762c b0062004
Lf0007630:
	sll %o3,%o0,%o2	! f0007630 952ac008
	andcc %o2,%l2,%g0	! f0007634 808a8012
	be,a Lf00078c8	! f0007638 228000a4
	andcc %o2,%l2,%g0	! f000763c 808a8012
	ld [%i1+%g0],%o3	! f0007640 d6064000
	add %i1,4,%i1	! f0007644 b2066004
	srl %o3,%o1,%i3	! f0007648 b732c009
	or %i3,%o2,%i3	! f000764c b616c00a
	add %i3,%l0,%l5	! f0007650 aa06c010
	xor %l5,%i3,%l5	! f0007654 aa1d401b
	and %l5,%l1,%l5	! f0007658 aa0d4011
	subcc %l5,%l1,%g0	! f000765c 80a54011
	be,a Lf000762c	! f0007660 22bffff3
	st %i3,[%i0+%g0]	! f0007664 f6260000
	andcc %i3,%l2,%g0	! f0007668 808ec012
	bne Lf0007678	! f000766c 12800003
	andcc %i3,%l3,%g0	! f0007670 808ec013
	ba,a Lf00078c8	! f0007674 30800095
Lf0007678:
	bne Lf0007684	! f0007678 12800003
	andcc %i3,%l4,%g0	! f000767c 808ec014
	ba,a Lf00076ac	! f0007680 3080000b
Lf0007684:
	bne Lf0007690	! f0007684 12800003
	andcc %i3,255,%g0	! f0007688 808ee0ff
	ba,a Lf00076a4	! f000768c 30800006
Lf0007690:
	st %i3,[%i0+%g0]	! f0007690 f6260000
	bne Lf0007630	! f0007694 12bfffe7
	add %i0,4,%i0	! f0007698 b0062004
	ba,a Lf00078c0	! f000769c 30800089
Lf00076a0:
	stb %i3,[%i0+3]	! f00076a0 f62e2003
Lf00076a4:
	srl %i3,8,%o3	! f00076a4 9736e008
	stb %o3,[%i0+2]	! f00076a8 d62e2002
Lf00076ac:
	srl %i3,24,%o3	! f00076ac 9736e018
	stb %o3,[%i0+%g0]	! f00076b0 d62e0000
	srl %i3,16,%o3	! f00076b4 9736e010
	ba Lf00078c0	! f00076b8 10800082
	stb %o3,[%i0+1]	! f00076bc d62e2001
Lf00076c0:
	bne Lf00076cc	! f00076c0 12800003
	andcc %i3,%l3,%g0	! f00076c4 808ec013
	ba,a Lf00078c8	! f00076c8 30800080
Lf00076cc:
	bne Lf00076d8	! f00076cc 12800003
	andcc %i3,%l4,%g0	! f00076d0 808ec014
	ba,a Lf00076ac	! f00076d4 30bffff6
Lf00076d8:
	bne Lf00076e4	! f00076d8 12800003
	andcc %i3,255,%g0	! f00076dc 808ee0ff
	ba,a Lf00076a4	! f00076e0 30bffff1
Lf00076e4:
	be Lf00076a0	! f00076e4 02bfffef
	srl %i3,24,%o3	! f00076e8 9736e018
	stb %o3,[%i0+%g0]	! f00076ec d62e0000
	add %i0,1,%i0	! f00076f0 b0062001
	or %g0,%i3,%o3	! f00076f4 9610001b
	or %g0,8,%o0	! f00076f8 90102008
	ba Lf0007708	! f00076fc 10800003
	or %g0,24,%o1	! f0007700 92102018
Lf0007704:
	add %i0,4,%i0	! f0007704 b0062004
Lf0007708:
	sll %o3,%o0,%o2	! f0007708 952ac008
	andcc %o2,%l2,%g0	! f000770c 808a8012
	bne Lf000771c	! f0007710 12800003
	andcc %o2,%l3,%g0	! f0007714 808a8013
	ba,a Lf00078c8	! f0007718 3080006c
Lf000771c:
	bne Lf0007728	! f000771c 12800003
	andcc %o2,%l4,%g0	! f0007720 808a8014
	ba,a Lf00078f8	! f0007724 30800075
Lf0007728:
	be,a Lf0007908	! f0007728 22800078
	andcc %i3,255,%g0	! f000772c 808ee0ff
	ld [%i1+%g0],%o3	! f0007730 d6064000
	add %i1,4,%i1	! f0007734 b2066004
	srl %o3,%o1,%i3	! f0007738 b732c009
	or %i3,%o2,%i3	! f000773c b616c00a
	add %i3,%l0,%l5	! f0007740 aa06c010
	xor %l5,%i3,%l5	! f0007744 aa1d401b
	and %l5,%l1,%l5	! f0007748 aa0d4011
	subcc %l5,%l1,%g0	! f000774c 80a54011
	be,a Lf0007704	! f0007750 22bfffed
	st %i3,[%i0+%g0]	! f0007754 f6260000
	andcc %i3,%l2,%g0	! f0007758 808ec012
	bne Lf0007768	! f000775c 12800003
	andcc %i3,%l3,%g0	! f0007760 808ec013
	ba,a Lf00078c8	! f0007764 30800059
Lf0007768:
	bne Lf0007774	! f0007768 12800003
	andcc %i3,%l4,%g0	! f000776c 808ec014
	ba,a Lf00076ac	! f0007770 30bfffcf
Lf0007774:
	bne Lf0007780	! f0007774 12800003
	andcc %i3,255,%g0	! f0007778 808ee0ff
	ba,a Lf00076a4	! f000777c 30bfffca
Lf0007780:
	st %i3,[%i0+%g0]	! f0007780 f6260000
	bne Lf0007708	! f0007784 12bfffe1
	add %i0,4,%i0	! f0007788 b0062004
	ba,a Lf00078c0	! f000778c 3080004d
Lf0007790:
	srl %i3,16,%o3	! f0007790 9736e010
	sth %o3,[%i0+%g0]	! f0007794 d6360000
	ba Lf00078c0	! f0007798 1080004a
	sth %i3,[%i0+2]	! f000779c f6362002
Lf00077a0:
	ld [%i1+%g0],%i3	! f00077a0 f6064000
	add %i1,4,%i1	! f00077a4 b2066004
	andcc %i3,%l2,%g0	! f00077a8 808ec012
	bne Lf00077b8	! f00077ac 12800003
	andcc %i3,%l3,%g0	! f00077b0 808ec013
	ba,a Lf00078c8	! f00077b4 30800045
Lf00077b8:
	bne Lf00077c4	! f00077b8 12800003
	andcc %i3,%l4,%g0	! f00077bc 808ec014
	ba,a Lf00078d4	! f00077c0 30800045
Lf00077c4:
	bne Lf00077d0	! f00077c4 12800003
	andcc %i3,255,%g0	! f00077c8 808ee0ff
	ba,a Lf00078e4	! f00077cc 30800046
Lf00077d0:
	be Lf0007790	! f00077d0 02bffff0
	srl %i3,16,%o3	! f00077d4 9736e010
	sth %o3,[%i0+%g0]	! f00077d8 d6360000
	add %i0,2,%i0	! f00077dc b0062002
	ba Lf00077ec	! f00077e0 10800003
	or %g0,%i3,%o3	! f00077e4 9610001b
Lf00077e8:
	add %i0,4,%i0	! f00077e8 b0062004
Lf00077ec:
	sll %o3,16,%o2	! f00077ec 952ae010
	andcc %o2,%l2,%g0	! f00077f0 808a8012
	bne Lf0007800	! f00077f4 12800003
	andcc %o2,%l3,%g0	! f00077f8 808a8013
	ba,a Lf00078c8	! f00077fc 30800033
Lf0007800:
	be,a Lf00078f8	! f0007800 2280003e
	andcc %o2,%l3,%g0	! f0007804 808a8013
	ld [%i1+%g0],%o3	! f0007808 d6064000
	add %i1,4,%i1	! f000780c b2066004
	srl %o3,16,%i3	! f0007810 b732e010
	or %i3,%o2,%i3	! f0007814 b616c00a
	add %i3,%l0,%l5	! f0007818 aa06c010
	xor %l5,%i3,%l5	! f000781c aa1d401b
	and %l5,%l1,%l5	! f0007820 aa0d4011
	subcc %l5,%l1,%g0	! f0007824 80a54011
	be,a Lf00077e8	! f0007828 22bffff0
	st %i3,[%i0+%g0]	! f000782c f6260000
	andcc %i3,%l2,%g0	! f0007830 808ec012
	bne Lf0007840	! f0007834 12800003
	andcc %i3,%l3,%g0	! f0007838 808ec013
	ba,a Lf00078c8	! f000783c 30800023
Lf0007840:
	bne Lf000784c	! f0007840 12800003
	andcc %i3,%l4,%g0	! f0007844 808ec014
	ba,a Lf00078d4	! f0007848 30800023
Lf000784c:
	bne Lf0007858	! f000784c 12800003
	andcc %i3,255,%g0	! f0007850 808ee0ff
	ba,a Lf00078e4	! f0007854 30800024
Lf0007858:
	st %i3,[%i0+%g0]	! f0007858 f6260000
	bne Lf00077ec	! f000785c 12bfffe4
	add %i0,4,%i0	! f0007860 b0062004
	ba,a Lf00078c0	! f0007864 30800017
Lf0007868:
	add %i0,4,%i0	! f0007868 b0062004
Lf000786c:
	ld [%i1+%g0],%i3	! f000786c f6064000
	add %i1,4,%i1	! f0007870 b2066004
	add %i3,%l0,%l5	! f0007874 aa06c010
	xor %l5,%i3,%l5	! f0007878 aa1d401b
	and %l5,%l1,%l5	! f000787c aa0d4011
	subcc %l5,%l1,%g0	! f0007880 80a54011
	be,a Lf0007868	! f0007884 22bffff9
	st %i3,[%i0+%g0]	! f0007888 f6260000
	andcc %i3,%l2,%g0	! f000788c 808ec012
	bne Lf000789c	! f0007890 12800003
	andcc %i3,%l3,%g0	! f0007894 808ec013
	ba,a Lf00078c8	! f0007898 3080000c
Lf000789c:
	bne Lf00078a8	! f000789c 12800003
	andcc %i3,%l4,%g0	! f00078a0 808ec014
	ba,a Lf00078d4	! f00078a4 3080000c
Lf00078a8:
	bne Lf00078b4	! f00078a8 12800003
	andcc %i3,255,%g0	! f00078ac 808ee0ff
	ba,a Lf00078e4	! f00078b0 3080000d
Lf00078b4:
	st %i3,[%i0+%g0]	! f00078b4 f6260000
	bne Lf000786c	! f00078b8 12bfffed
	add %i0,4,%i0	! f00078bc b0062004
Lf00078c0:
	jmpl %i7+8,%g0	! f00078c0 81c7e008
	restore %i2,%g0,%o0	! f00078c4 91ee8000
Lf00078c8:
	stb %g0,[%i0+%g0]	! f00078c8 c02e0000
	jmpl %i7+8,%g0	! f00078cc 81c7e008
	restore %i2,%g0,%o0	! f00078d0 91ee8000
Lf00078d4:
	srl %i3,16,%i4	! f00078d4 b936e010
	sth %i4,[%i0+%g0]	! f00078d8 f8360000
	jmpl %i7+8,%g0	! f00078dc 81c7e008
	restore %i2,%g0,%o0	! f00078e0 91ee8000
Lf00078e4:
	srl %i3,16,%i4	! f00078e4 b936e010
	sth %i4,[%i0+%g0]	! f00078e8 f8360000
	stb %g0,[%i0+2]	! f00078ec c02e2002
	jmpl %i7+8,%g0	! f00078f0 81c7e008
	restore %i2,%g0,%o0	! f00078f4 91ee8000
Lf00078f8:
	srl %o2,16,%i4	! f00078f8 b932a010
	sth %i4,[%i0+%g0]	! f00078fc f8360000
	jmpl %i7+8,%g0	! f0007900 81c7e008
	restore %i2,%g0,%o0	! f0007904 91ee8000
Lf0007908:
	srl %o2,16,%i4	! f0007908 b932a010
	sth %i4,[%i0+%g0]	! f000790c f8360000
	stb %g0,[%i0+2]	! f0007910 c02e2002
	jmpl %i7+8,%g0	! f0007914 81c7e008
	restore %i2,%g0,%o0	! f0007918 91ee8000
_strncpy:
	save %sp,-64,%sp	! f000791c 9de3bfc0
	subcc %i2,8,%g0	! f0007920 80a6a008
	ble Lf0007f6c	! f0007924 04800192
	or %g0,%i0,%i5	! f0007928 ba100018
	andcc %i1,3,%i3	! f000792c b68e6003
	be Lf00079ac	! f0007930 0280001f
	subcc %i3,2,%g0	! f0007934 80a6e002
	be Lf0007964	! f0007938 0280000b
	subcc %i3,3,%g0	! f000793c 80a6e003
	ldub [%i1+%g0],%i3	! f0007940 f60e4000
	add %i1,1,%i1	! f0007944 b2066001
	sub %i2,1,%i2	! f0007948 b426a001
	stb %i3,[%i0+%g0]	! f000794c f62e0000
	be Lf00079a0	! f0007950 02800014
	orcc %i3,%g0,%g0	! f0007954 8096c000
	bne Lf0007964	! f0007958 12800003
	add %i0,1,%i0	! f000795c b0062001
	ba,a Lf0007f90	! f0007960 3080018c
Lf0007964:
	lduh [%i1+%g0],%i3	! f0007964 f6164000
	add %i1,2,%i1	! f0007968 b2066002
	sub %i2,2,%i2	! f000796c b426a002
	srl %i3,8,%i4	! f0007970 b936e008
	orcc %i4,%g0,%g0	! f0007974 80970000
	stb %i4,[%i0+%g0]	! f0007978 f82e0000
	bne,a Lf0007990	! f000797c 32800005
	stb %i3,[%i0+1]	! f0007980 f62e2001
	add %i2,1,%i2	! f0007984 b406a001
	add %i0,1,%i0	! f0007988 b0062001
	ba,a Lf0007f90	! f000798c 30800181
Lf0007990:
	andcc %i3,255,%i3	! f0007990 b68ee0ff
	bne Lf00079ac	! f0007994 12800006
	add %i0,2,%i0	! f0007998 b0062002
	ba,a Lf0007f90	! f000799c 3080017d
Lf00079a0:
	bne Lf00079ac	! f00079a0 12800003
	add %i0,1,%i0	! f00079a4 b0062001
	ba,a Lf0007f90	! f00079a8 3080017a
Lf00079ac:
	sethi %hi(0x7efefc00),%l0	! f00079ac 211fbfbf
	or %l0,767,%l0	! f00079b0 a01422ff
	sethi %hi(0x81010000),%l1	! f00079b4 23204040
	or %l1,256,%l1	! f00079b8 a2146100
	sethi %hi(0xff000000),%l2	! f00079bc 253fc000
	sethi %hi(0xff0000),%l3	! f00079c0 27003fc0
	andcc %i0,3,%i3	! f00079c4 b68e2003
	be Lf0007ec4	! f00079c8 0280013f
	srl %l3,8,%l4	! f00079cc a934e008
	subcc %i3,2,%g0	! f00079d0 80a6e002
	be Lf0007d2c	! f00079d4 028000d6
	subcc %i3,3,%g0	! f00079d8 80a6e003
	ld [%i1+%g0],%i3	! f00079dc f6064000
	add %i1,4,%i1	! f00079e0 b2066004
	be Lf0007b70	! f00079e4 02800063
	andcc %i3,%l2,%g0	! f00079e8 808ec012
	bne Lf0007a08	! f00079ec 12800007
	andcc %i3,%l3,%g0	! f00079f0 808ec013
	stb %g0,[%i0+%g0]	! f00079f4 c02e0000
	add %i0,1,%i0	! f00079f8 b0062001
	sub %i2,1,%i2	! f00079fc b426a001
	ba Lf0007f90	! f0007a00 10800164
	sub %i1,3,%i1	! f0007a04 b2266003
Lf0007a08:
	bne Lf0007a2c	! f0007a08 12800009
	andcc %i3,%l4,%g0	! f0007a0c 808ec014
	sub %i2,2,%i2	! f0007a10 b426a002
	srl %i3,24,%o3	! f0007a14 9736e018
	stb %o3,[%i0+%g0]	! f0007a18 d62e0000
	stb %g0,[%i0+1]	! f0007a1c c02e2001
	add %i0,2,%i0	! f0007a20 b0062002
	ba Lf0007f90	! f0007a24 1080015b
	sub %i1,2,%i1	! f0007a28 b2266002
Lf0007a2c:
	bne Lf0007a54	! f0007a2c 1280000a
	andcc %i3,255,%g0	! f0007a30 808ee0ff
	srl %i3,8,%o3	! f0007a34 9736e008
	sth %o3,[%i0+1]	! f0007a38 d6362001
	srl %i3,24,%o3	! f0007a3c 9736e018
	stb %o3,[%i0+%g0]	! f0007a40 d62e0000
	sub %i2,3,%i2	! f0007a44 b426a003
	add %i0,3,%i0	! f0007a48 b0062003
	ba Lf0007f90	! f0007a4c 10800151
	sub %i1,1,%i1	! f0007a50 b2266001
Lf0007a54:
	be Lf0007a78	! f0007a54 02800009
	srl %i3,24,%o3	! f0007a58 9736e018
	stb %o3,[%i0+%g0]	! f0007a5c d62e0000
	srl %i3,8,%o3	! f0007a60 9736e008
	sth %o3,[%i0+1]	! f0007a64 d6362001
	add %i0,3,%i0	! f0007a68 b0062003
	sub %i2,3,%i2	! f0007a6c b426a003
	ba Lf0007a9c	! f0007a70 1080000b
	or %g0,%i3,%o3	! f0007a74 9610001b
Lf0007a78:
	srl %i3,24,%o3	! f0007a78 9736e018
	stb %o3,[%i0+%g0]	! f0007a7c d62e0000
	srl %i3,8,%o3	! f0007a80 9736e008
	sth %o3,[%i0+1]	! f0007a84 d6362001
	stb %g0,[%i0+3]	! f0007a88 c02e2003
	add %i0,4,%i0	! f0007a8c b0062004
	ba Lf0007f90	! f0007a90 10800140
	sub %i2,4,%i2	! f0007a94 b426a004
Lf0007a98:
	add %i0,4,%i0	! f0007a98 b0062004
Lf0007a9c:
	subcc %i2,4,%i2	! f0007a9c b4a6a004
	bge Lf0007ab4	! f0007aa0 16800005
	sll %o3,24,%o2	! f0007aa4 952ae018
	sub %i1,1,%i1	! f0007aa8 b2266001
	ba Lf0007f6c	! f0007aac 10800130
	add %i2,4,%i2	! f0007ab0 b406a004
Lf0007ab4:
	andcc %o2,%l2,%g0	! f0007ab4 808a8012
	bne,a Lf0007ad4	! f0007ab8 32800007
	andcc %o2,%l2,%g0	! f0007abc 808a8012
	stb %g0,[%i0+%g0]	! f0007ac0 c02e0000
	add %i0,1,%i0	! f0007ac4 b0062001
	add %i2,3,%i2	! f0007ac8 b406a003
	ba Lf0007f90	! f0007acc 10800131
	sub %i1,3,%i1	! f0007ad0 b2266003
Lf0007ad4:
	ld [%i1+%g0],%o3	! f0007ad4 d6064000
	add %i1,4,%i1	! f0007ad8 b2066004
	srl %o3,8,%i3	! f0007adc b732e008
	or %i3,%o2,%i3	! f0007ae0 b616c00a
	add %i3,%l0,%l5	! f0007ae4 aa06c010
	xor %l5,%i3,%l5	! f0007ae8 aa1d401b
	and %l5,%l1,%l5	! f0007aec aa0d4011
	subcc %l5,%l1,%g0	! f0007af0 80a54011
	be,a Lf0007a98	! f0007af4 22bfffe9
	st %i3,[%i0+%g0]	! f0007af8 f6260000
	andcc %i3,%l2,%g0	! f0007afc 808ec012
	bne Lf0007b1c	! f0007b00 12800007
	andcc %i3,%l3,%g0	! f0007b04 808ec013
	stb %g0,[%i0+%g0]	! f0007b08 c02e0000
	add %i0,1,%i0	! f0007b0c b0062001
	add %i2,3,%i2	! f0007b10 b406a003
	ba Lf0007f90	! f0007b14 1080011f
	sub %i1,3,%i1	! f0007b18 b2266003
Lf0007b1c:
	bne Lf0007b3c	! f0007b1c 12800008
	andcc %i3,%l4,%g0	! f0007b20 808ec014
	srl %i3,16,%o3	! f0007b24 9736e010
	sth %o3,[%i0+%g0]	! f0007b28 d6360000
	add %i0,2,%i0	! f0007b2c b0062002
	add %i2,2,%i2	! f0007b30 b406a002
	ba Lf0007f90	! f0007b34 10800117
	sub %i1,2,%i1	! f0007b38 b2266002
Lf0007b3c:
	bne Lf0007b60	! f0007b3c 12800009
	andcc %i3,255,%g0	! f0007b40 808ee0ff
	srl %i3,16,%o3	! f0007b44 9736e010
	sth %o3,[%i0+%g0]	! f0007b48 d6360000
	stb %g0,[%i0+2]	! f0007b4c c02e2002
	add %i0,3,%i0	! f0007b50 b0062003
	add %i2,1,%i2	! f0007b54 b406a001
	ba Lf0007f90	! f0007b58 1080010e
	sub %i1,1,%i1	! f0007b5c b2266001
Lf0007b60:
	st %i3,[%i0+%g0]	! f0007b60 f6260000
	bne Lf0007a9c	! f0007b64 12bfffce
	add %i0,4,%i0	! f0007b68 b0062004
	ba,a Lf0007f90	! f0007b6c 30800109
Lf0007b70:
	bne Lf0007b8c	! f0007b70 12800007
	andcc %i3,%l3,%g0	! f0007b74 808ec013
	stb %g0,[%i0+%g0]	! f0007b78 c02e0000
	add %i0,1,%i0	! f0007b7c b0062001
	sub %i2,1,%i2	! f0007b80 b426a001
	ba Lf0007f90	! f0007b84 10800103
	sub %i1,3,%i1	! f0007b88 b2266003
Lf0007b8c:
	bne Lf0007bb0	! f0007b8c 12800009
	andcc %i3,%l4,%g0	! f0007b90 808ec014
	sub %i2,2,%i2	! f0007b94 b426a002
	srl %i3,24,%o3	! f0007b98 9736e018
	stb %o3,[%i0+%g0]	! f0007b9c d62e0000
	stb %g0,[%i0+1]	! f0007ba0 c02e2001
	add %i0,2,%i0	! f0007ba4 b0062002
	ba Lf0007f90	! f0007ba8 108000fa
	sub %i1,2,%i1	! f0007bac b2266002
Lf0007bb0:
	bne Lf0007bd8	! f0007bb0 1280000a
	andcc %i3,255,%g0	! f0007bb4 808ee0ff
	srl %i3,8,%o3	! f0007bb8 9736e008
	sth %o3,[%i0+1]	! f0007bbc d6362001
	srl %i3,24,%o3	! f0007bc0 9736e018
	stb %o3,[%i0+%g0]	! f0007bc4 d62e0000
	sub %i2,3,%i2	! f0007bc8 b426a003
	add %i0,3,%i0	! f0007bcc b0062003
	ba Lf0007f90	! f0007bd0 108000f0
	sub %i1,1,%i1	! f0007bd4 b2266001
Lf0007bd8:
	be Lf0007bf4	! f0007bd8 02800007
	srl %i3,24,%o3	! f0007bdc 9736e018
	stb %o3,[%i0+%g0]	! f0007be0 d62e0000
	add %i0,1,%i0	! f0007be4 b0062001
	sub %i2,1,%i2	! f0007be8 b426a001
	ba Lf0007c14	! f0007bec 1080000a
	or %g0,%i3,%o3	! f0007bf0 9610001b
Lf0007bf4:
	stb %o3,[%i0+%g0]	! f0007bf4 d62e0000
	srl %i3,8,%o3	! f0007bf8 9736e008
	sth %o3,[%i0+1]	! f0007bfc d6362001
	stb %g0,[%i0+3]	! f0007c00 c02e2003
	add %i0,4,%i0	! f0007c04 b0062004
	ba Lf0007f90	! f0007c08 108000e2
	sub %i2,4,%i2	! f0007c0c b426a004
Lf0007c10:
	add %i0,4,%i0	! f0007c10 b0062004
Lf0007c14:
	subcc %i2,4,%i2	! f0007c14 b4a6a004
	bge Lf0007c2c	! f0007c18 16800005
	sll %o3,8,%o2	! f0007c1c 952ae008
	sub %i1,3,%i1	! f0007c20 b2266003
	ba Lf0007f6c	! f0007c24 108000d2
	add %i2,4,%i2	! f0007c28 b406a004
Lf0007c2c:
	andcc %o2,%l2,%g0	! f0007c2c 808a8012
	bne Lf0007c4c	! f0007c30 12800007
	andcc %o2,%l3,%g0	! f0007c34 808a8013
	stb %g0,[%i0+%g0]	! f0007c38 c02e0000
	add %i0,1,%i0	! f0007c3c b0062001
	add %i2,3,%i2	! f0007c40 b406a003
	ba Lf0007f90	! f0007c44 108000d3
	sub %i1,3,%i1	! f0007c48 b2266003
Lf0007c4c:
	bne Lf0007c6c	! f0007c4c 12800008
	andcc %o2,%l4,%g0	! f0007c50 808a8014
	srl %o2,16,%o3	! f0007c54 9732a010
	sth %o3,[%i0+%g0]	! f0007c58 d6360000
	add %i0,2,%i0	! f0007c5c b0062002
	add %i2,2,%i2	! f0007c60 b406a002
	ba Lf0007f90	! f0007c64 108000cb
	sub %i1,2,%i1	! f0007c68 b2266002
Lf0007c6c:
	bne,a Lf0007c90	! f0007c6c 32800009
	andcc %o2,%l4,%g0	! f0007c70 808a8014
	srl %o2,16,%o3	! f0007c74 9732a010
	sth %o3,[%i0+%g0]	! f0007c78 d6360000
	stb %g0,[%i0+2]	! f0007c7c c02e2002
	add %i0,3,%i0	! f0007c80 b0062003
	add %i2,1,%i2	! f0007c84 b406a001
	ba Lf0007f90	! f0007c88 108000c2
	sub %i1,1,%i1	! f0007c8c b2266001
Lf0007c90:
	ld [%i1+%g0],%o3	! f0007c90 d6064000
	add %i1,4,%i1	! f0007c94 b2066004
	srl %o3,24,%i3	! f0007c98 b732e018
	or %i3,%o2,%i3	! f0007c9c b616c00a
	add %i3,%l0,%l5	! f0007ca0 aa06c010
	xor %l5,%i3,%l5	! f0007ca4 aa1d401b
	and %l5,%l1,%l5	! f0007ca8 aa0d4011
	subcc %l5,%l1,%g0	! f0007cac 80a54011
	be,a Lf0007c10	! f0007cb0 22bfffd8
	st %i3,[%i0+%g0]	! f0007cb4 f6260000
	andcc %i3,%l2,%g0	! f0007cb8 808ec012
	bne Lf0007cd8	! f0007cbc 12800007
	andcc %i3,%l3,%g0	! f0007cc0 808ec013
	stb %g0,[%i0+%g0]	! f0007cc4 c02e0000
	add %i0,1,%i0	! f0007cc8 b0062001
	add %i2,3,%i2	! f0007ccc b406a003
	ba Lf0007f90	! f0007cd0 108000b0
	sub %i1,3,%i1	! f0007cd4 b2266003
Lf0007cd8:
	bne Lf0007cf8	! f0007cd8 12800008
	andcc %i3,%l4,%g0	! f0007cdc 808ec014
	srl %i3,16,%o3	! f0007ce0 9736e010
	sth %o3,[%i0+%g0]	! f0007ce4 d6360000
	add %i0,2,%i0	! f0007ce8 b0062002
	add %i2,2,%i2	! f0007cec b406a002
	ba Lf0007f90	! f0007cf0 108000a8
	sub %i1,2,%i1	! f0007cf4 b2266002
Lf0007cf8:
	bne Lf0007d1c	! f0007cf8 12800009
	andcc %i3,255,%g0	! f0007cfc 808ee0ff
	srl %i3,16,%o3	! f0007d00 9736e010
	sth %o3,[%i0+%g0]	! f0007d04 d6360000
	stb %g0,[%i0+2]	! f0007d08 c02e2002
	add %i0,3,%i0	! f0007d0c b0062003
	add %i2,1,%i2	! f0007d10 b406a001
	ba Lf0007f90	! f0007d14 1080009f
	sub %i1,1,%i1	! f0007d18 b2266001
Lf0007d1c:
	st %i3,[%i0+%g0]	! f0007d1c f6260000
	bne Lf0007c14	! f0007d20 12bfffbd
	add %i0,4,%i0	! f0007d24 b0062004
	ba,a Lf0007f90	! f0007d28 3080009a
Lf0007d2c:
	ld [%i1+%g0],%i3	! f0007d2c f6064000
	add %i1,4,%i1	! f0007d30 b2066004
	andcc %i3,%l2,%g0	! f0007d34 808ec012
	bne Lf0007d54	! f0007d38 12800007
	andcc %i3,%l3,%g0	! f0007d3c 808ec013
	stb %g0,[%i0+%g0]	! f0007d40 c02e0000
	add %i0,1,%i0	! f0007d44 b0062001
	sub %i2,1,%i2	! f0007d48 b426a001
	ba Lf0007f90	! f0007d4c 10800091
	sub %i1,3,%i1	! f0007d50 b2266003
Lf0007d54:
	bne Lf0007d74	! f0007d54 12800008
	andcc %i3,%l4,%g0	! f0007d58 808ec014
	srl %i3,16,%i4	! f0007d5c b936e010
	sth %i4,[%i0+%g0]	! f0007d60 f8360000
	add %i0,2,%i0	! f0007d64 b0062002
	sub %i2,2,%i2	! f0007d68 b426a002
	ba Lf0007f90	! f0007d6c 10800089
	sub %i1,2,%i1	! f0007d70 b2266002
Lf0007d74:
	bne Lf0007d98	! f0007d74 12800009
	andcc %i3,255,%g0	! f0007d78 808ee0ff
	srl %i3,16,%i4	! f0007d7c b936e010
	sth %i4,[%i0+%g0]	! f0007d80 f8360000
	stb %g0,[%i0+2]	! f0007d84 c02e2002
	add %i0,3,%i0	! f0007d88 b0062003
	sub %i2,3,%i2	! f0007d8c b426a003
	ba Lf0007f90	! f0007d90 10800080
	sub %i1,3,%i1	! f0007d94 b2266003
Lf0007d98:
	bne Lf0007db4	! f0007d98 12800007
	srl %i3,16,%o3	! f0007d9c 9736e010
	sth %o3,[%i0+%g0]	! f0007da0 d6360000
	sth %i3,[%i0+2]	! f0007da4 f6362002
	add %i0,4,%i0	! f0007da8 b0062004
	ba Lf0007f90	! f0007dac 10800079
	sub %i2,4,%i2	! f0007db0 b426a004
Lf0007db4:
	sth %o3,[%i0+%g0]	! f0007db4 d6360000
	add %i0,2,%i0	! f0007db8 b0062002
	sub %i2,2,%i2	! f0007dbc b426a002
	ba Lf0007dcc	! f0007dc0 10800003
	or %g0,%i3,%o3	! f0007dc4 9610001b
Lf0007dc8:
	add %i0,4,%i0	! f0007dc8 b0062004
Lf0007dcc:
	subcc %i2,4,%i2	! f0007dcc b4a6a004
	bge,a Lf0007de4	! f0007dd0 36800005
	sll %o3,16,%o2	! f0007dd4 952ae010
	sub %i1,2,%i1	! f0007dd8 b2266002
	ba Lf0007f6c	! f0007ddc 10800064
	add %i2,4,%i2	! f0007de0 b406a004
Lf0007de4:
	andcc %o2,%l2,%g0	! f0007de4 808a8012
	bne Lf0007e04	! f0007de8 12800007
	andcc %o2,%l3,%g0	! f0007dec 808a8013
	stb %g0,[%i0+%g0]	! f0007df0 c02e0000
	add %i0,1,%i0	! f0007df4 b0062001
	add %i2,3,%i2	! f0007df8 b406a003
	ba Lf0007f90	! f0007dfc 10800065
	sub %i1,3,%i1	! f0007e00 b2266003
Lf0007e04:
	bne,a Lf0007e24	! f0007e04 32800008
	andcc %o2,%l3,%g0	! f0007e08 808a8013
	srl %o2,16,%i4	! f0007e0c b932a010
	sth %i4,[%i0+%g0]	! f0007e10 f8360000
	add %i0,2,%i0	! f0007e14 b0062002
	add %i2,2,%i2	! f0007e18 b406a002
	ba Lf0007f90	! f0007e1c 1080005d
	sub %i1,2,%i1	! f0007e20 b2266002
Lf0007e24:
	ld [%i1+%g0],%o3	! f0007e24 d6064000
	add %i1,4,%i1	! f0007e28 b2066004
	srl %o3,16,%i3	! f0007e2c b732e010
	or %i3,%o2,%i3	! f0007e30 b616c00a
	add %i3,%l0,%l5	! f0007e34 aa06c010
	xor %l5,%i3,%l5	! f0007e38 aa1d401b
	and %l5,%l1,%l5	! f0007e3c aa0d4011
	subcc %l5,%l1,%g0	! f0007e40 80a54011
	be,a Lf0007dc8	! f0007e44 22bfffe1
	st %i3,[%i0+%g0]	! f0007e48 f6260000
	andcc %i3,%l2,%g0	! f0007e4c 808ec012
	bne Lf0007e6c	! f0007e50 12800007
	andcc %i3,%l3,%g0	! f0007e54 808ec013
	stb %g0,[%i0+%g0]	! f0007e58 c02e0000
	add %i0,1,%i0	! f0007e5c b0062001
	add %i2,3,%i2	! f0007e60 b406a003
	ba Lf0007f90	! f0007e64 1080004b
	sub %i1,3,%i1	! f0007e68 b2266003
Lf0007e6c:
	bne Lf0007e8c	! f0007e6c 12800008
	andcc %i3,%l4,%g0	! f0007e70 808ec014
	srl %i3,16,%i4	! f0007e74 b936e010
	sth %i4,[%i0+%g0]	! f0007e78 f8360000
	add %i0,2,%i0	! f0007e7c b0062002
	add %i2,2,%i2	! f0007e80 b406a002
	ba Lf0007f90	! f0007e84 10800043
	sub %i1,2,%i1	! f0007e88 b2266002
Lf0007e8c:
	bne Lf0007eb0	! f0007e8c 12800009
	andcc %i3,255,%g0	! f0007e90 808ee0ff
	srl %i3,16,%i4	! f0007e94 b936e010
	sth %i4,[%i0+%g0]	! f0007e98 f8360000
	stb %g0,[%i0+2]	! f0007e9c c02e2002
	add %i0,3,%i0	! f0007ea0 b0062003
	add %i2,1,%i2	! f0007ea4 b406a001
	ba Lf0007f90	! f0007ea8 1080003a
	sub %i1,1,%i1	! f0007eac b2266001
Lf0007eb0:
	st %i3,[%i0+%g0]	! f0007eb0 f6260000
	bne Lf0007dcc	! f0007eb4 12bfffc6
	add %i0,4,%i0	! f0007eb8 b0062004
	ba,a Lf0007f90	! f0007ebc 30800035
Lf0007ec0:
	add %i0,4,%i0	! f0007ec0 b0062004
Lf0007ec4:
	subcc %i2,4,%i2	! f0007ec4 b4a6a004
	ble,a Lf0007f6c	! f0007ec8 24800029
	add %i2,4,%i2	! f0007ecc b406a004
	ld [%i1+%g0],%i3	! f0007ed0 f6064000
	add %i1,4,%i1	! f0007ed4 b2066004
	add %i3,%l0,%l5	! f0007ed8 aa06c010
	xor %l5,%i3,%l5	! f0007edc aa1d401b
	and %l5,%l1,%l5	! f0007ee0 aa0d4011
	subcc %l5,%l1,%g0	! f0007ee4 80a54011
	be,a Lf0007ec0	! f0007ee8 22bffff6
	st %i3,[%i0+%g0]	! f0007eec f6260000
	andcc %i3,%l2,%g0	! f0007ef0 808ec012
	bne Lf0007f10	! f0007ef4 12800007
	andcc %i3,%l3,%g0	! f0007ef8 808ec013
	stb %g0,[%i0+%g0]	! f0007efc c02e0000
	add %i0,1,%i0	! f0007f00 b0062001
	add %i2,3,%i2	! f0007f04 b406a003
	ba Lf0007f90	! f0007f08 10800022
	sub %i1,3,%i1	! f0007f0c b2266003
Lf0007f10:
	bne Lf0007f30	! f0007f10 12800008
	andcc %i3,%l4,%g0	! f0007f14 808ec014
	srl %i3,16,%i4	! f0007f18 b936e010
	sth %i4,[%i0+%g0]	! f0007f1c f8360000
	add %i0,2,%i0	! f0007f20 b0062002
	add %i2,2,%i2	! f0007f24 b406a002
	ba Lf0007f90	! f0007f28 1080001a
	sub %i1,2,%i1	! f0007f2c b2266002
Lf0007f30:
	bne Lf0007f54	! f0007f30 12800009
	andcc %i3,255,%g0	! f0007f34 808ee0ff
	srl %i3,16,%i4	! f0007f38 b936e010
	sth %i4,[%i0+%g0]	! f0007f3c f8360000
	stb %g0,[%i0+2]	! f0007f40 c02e2002
	add %i0,3,%i0	! f0007f44 b0062003
	add %i2,1,%i2	! f0007f48 b406a001
	ba Lf0007f90	! f0007f4c 10800011
	sub %i1,1,%i1	! f0007f50 b2266001
Lf0007f54:
	st %i3,[%i0+%g0]	! f0007f54 f6260000
	bne Lf0007ec4	! f0007f58 12bfffdb
	add %i0,4,%i0	! f0007f5c b0062004
	ba,a Lf0007f90	! f0007f60 3080000c
	jmpl %i7+8,%g0	! f0007f64 81c7e008
	restore %i5,%g0,%o0	! f0007f68 91ef4000
Lf0007f6c:
	subcc %i2,1,%i2	! f0007f6c b4a6a001
	bneg,a Lf0007fa8	! f0007f70 2c80000e
	jmpl %i7+8,%g0	! f0007f74 81c7e008
	ldub [%i1+%g0],%i3	! f0007f78 f60e4000
	add %i1,1,%i1	! f0007f7c b2066001
	stb %i3,[%i0+%g0]	! f0007f80 f62e0000
	orcc %i3,%g0,%g0	! f0007f84 8096c000
	bne Lf0007f6c	! f0007f88 12bffff9
	add %i0,1,%i0	! f0007f8c b0062001
Lf0007f90:
	subcc %i2,1,%i2	! f0007f90 b4a6a001
	bneg,a Lf0007fa8	! f0007f94 2c800005
	jmpl %i7+8,%g0	! f0007f98 81c7e008
	stb %g0,[%i0+%g0]	! f0007f9c c02e0000
	ba Lf0007f90	! f0007fa0 10bffffc
	add %i0,1,%i0	! f0007fa4 b0062001
Lf0007fa8:
	restore %i5,%g0,%o0	! f0007fa8 91ef4000
_ffs:
	orcc %o0,%g0,%g0	! f0007fac 80920000
	be Lf0007fc8	! f0007fb0 02800006
	or %g0,%g0,%o1	! f0007fb4 92100000
Lf0007fb8:
	add %o1,1,%o1	! f0007fb8 92026001
	andcc %o0,1,%g0	! f0007fbc 808a2001
	be Lf0007fb8	! f0007fc0 02bffffe
	srl %o0,1,%o0	! f0007fc4 91322001
Lf0007fc8:
	jmpl %o7+8,%g0	! f0007fc8 81c3e008
	or %g0,%o1,%o0	! f0007fcc 90100009
_memmove:
	subcc %o1,%o0,%g0	! f0007fd0 80a24008
	bg Lf0007ff4	! f0007fd4 14800008
	subcc %o2,9,%g0	! f0007fd8 80a2a009
	subcc %o1,%o0,%o4	! f0007fdc 98a24008
	bneg,a Lf0007fe8	! f0007fe0 2c800002
	sub %g0,%o4,%o4	! f0007fe4 9820000c
Lf0007fe8:
	subcc %o2,%o4,%g0	! f0007fe8 80a2800c
	bg Lf0008184	! f0007fec 14800066
	subcc %o2,9,%g0	! f0007ff0 80a2a009
Lf0007ff4:
	ble Lf0008160	! f0007ff4 0480005b
	andcc %o1,3,%o5	! f0007ff8 9a8a6003
	be Lf0008048	! f0007ffc 02800013
	subcc %o5,2,%g0	! f0008000 80a36002
	be Lf000802c	! f0008004 0280000a
	subcc %o5,3,%g0	! f0008008 80a36003
	ldub [%o1+%g0],%o3	! f000800c d60a4000
	add %o1,1,%o1	! f0008010 92026001
	stb %o3,[%o0+%g0]	! f0008014 d62a0000
	add %o0,1,%o0	! f0008018 90022001
	bne Lf000802c	! f000801c 12800004
	sub %o2,1,%o2	! f0008020 9422a001
	ba Lf000804c	! f0008024 1080000a
	andcc %o0,3,%o5	! f0008028 9a8a2003
Lf000802c:
	lduh [%o1+%g0],%o3	! f000802c d6124000
	add %o1,2,%o1	! f0008030 92026002
	srl %o3,8,%o4	! f0008034 9932e008
	stb %o4,[%o0+%g0]	! f0008038 d82a0000
	stb %o3,[%o0+1]	! f000803c d62a2001
	add %o0,2,%o0	! f0008040 90022002
	sub %o2,2,%o2	! f0008044 9422a002
Lf0008048:
	andcc %o0,3,%o5	! f0008048 9a8a2003
Lf000804c:
	be Lf000813c	! f000804c 0280003c
	subcc %o5,2,%g0	! f0008050 80a36002
	be Lf00080f0	! f0008054 02800027
	subcc %o5,3,%g0	! f0008058 80a36003
	ld [%o1+%g0],%o4	! f000805c d8024000
	add %o1,4,%o1	! f0008060 92026004
	srl %o4,24,%o5	! f0008064 9b332018
	stb %o5,[%o0+%g0]	! f0008068 da2a0000
	bne Lf00080ac	! f000806c 12800010
	add %o0,1,%o0	! f0008070 90022001
	sub %o2,1,%o2	! f0008074 9422a001
	andn %o2,3,%o3	! f0008078 962aa003
	sub %o1,%o0,%o1	! f000807c 92224008
Lf0008080:
	sll %o4,8,%g1	! f0008080 832b2008
	ld [%o1+%o0],%o4	! f0008084 d8024008
	subcc %o3,4,%o3	! f0008088 96a2e004
	srl %o4,24,%o5	! f000808c 9b332018
	or %o5,%g1,%g1	! f0008090 82134001
	st %g1,[%o0+%g0]	! f0008094 c2220000
	bne Lf0008080	! f0008098 12bffffa
	add %o0,4,%o0	! f000809c 90022004
	sub %o1,3,%o1	! f00080a0 92226003
	ba Lf0008170	! f00080a4 10800033
	and %o2,3,%o2	! f00080a8 940aa003
Lf00080ac:
	srl %o4,8,%o5	! f00080ac 9b332008
	sth %o5,[%o0+%g0]	! f00080b0 da320000
	add %o0,2,%o0	! f00080b4 90022002
	sub %o2,3,%o2	! f00080b8 9422a003
	andn %o2,3,%o3	! f00080bc 962aa003
	sub %o1,%o0,%o1	! f00080c0 92224008
Lf00080c4:
	sll %o4,24,%g1	! f00080c4 832b2018
	ld [%o1+%o0],%o4	! f00080c8 d8024008
	subcc %o3,4,%o3	! f00080cc 96a2e004
	srl %o4,8,%o5	! f00080d0 9b332008
	or %o5,%g1,%g1	! f00080d4 82134001
	st %g1,[%o0+%g0]	! f00080d8 c2220000
	bne Lf00080c4	! f00080dc 12bffffa
	add %o0,4,%o0	! f00080e0 90022004
	sub %o1,1,%o1	! f00080e4 92226001
	ba Lf0008170	! f00080e8 10800022
	and %o2,3,%o2	! f00080ec 940aa003
Lf00080f0:
	ld [%o1+%g0],%o4	! f00080f0 d8024000
	add %o1,4,%o1	! f00080f4 92026004
	srl %o4,16,%o5	! f00080f8 9b332010
	sth %o5,[%o0+%g0]	! f00080fc da320000
	add %o0,2,%o0	! f0008100 90022002
	sub %o2,2,%o2	! f0008104 9422a002
	andn %o2,3,%o3	! f0008108 962aa003
	sub %o1,%o0,%o1	! f000810c 92224008
Lf0008110:
	sll %o4,16,%g1	! f0008110 832b2010
	ld [%o1+%o0],%o4	! f0008114 d8024008
	subcc %o3,4,%o3	! f0008118 96a2e004
	srl %o4,16,%o5	! f000811c 9b332010
	or %o5,%g1,%g1	! f0008120 82134001
	st %g1,[%o0+%g0]	! f0008124 c2220000
	bne Lf0008110	! f0008128 12bffffa
	add %o0,4,%o0	! f000812c 90022004
	sub %o1,2,%o1	! f0008130 92226002
	ba Lf0008170	! f0008134 1080000f
	and %o2,3,%o2	! f0008138 940aa003
Lf000813c:
	andn %o2,3,%o3	! f000813c 962aa003
	sub %o1,%o0,%o1	! f0008140 92224008
Lf0008144:
	ld [%o1+%o0],%o4	! f0008144 d8024008
	subcc %o3,4,%o3	! f0008148 96a2e004
	st %o4,[%o0+%g0]	! f000814c d8220000
	bg Lf0008144	! f0008150 14bffffd
	add %o0,4,%o0	! f0008154 90022004
	ba Lf0008170	! f0008158 10800006
	and %o2,3,%o2	! f000815c 940aa003
Lf0008160:
	ba Lf0008170	! f0008160 10800004
	sub %o1,%o0,%o1	! f0008164 92224008
Lf0008168:
	stb %o4,[%o0+%g0]	! f0008168 d82a0000
	add %o0,1,%o0	! f000816c 90022001
Lf0008170:
	subcc %o2,1,%o2	! f0008170 94a2a001
	bge,a Lf0008168	! f0008174 36bffffd
	ldub [%o1+%o0],%o4	! f0008178 d80a4008
	jmpl %o7+8,%g0	! f000817c 81c3e008
	or %g0,0,%o1	! f0008180 92102000
Lf0008184:
	add %o1,%o2,%o1	! f0008184 9202400a
	add %o0,%o2,%o0	! f0008188 9002000a
	sub %o1,%o0,%o1	! f000818c 92224008
Lf0008190:
	sub %o0,1,%o0	! f0008190 90222001
	ldub [%o1+%o0],%o3	! f0008194 d60a4008
	subcc %o2,1,%o2	! f0008198 94a2a001
	bg Lf0008190	! f000819c 14bffffd
	stb %o3,[%o0+%g0]	! f00081a0 d62a0000
	jmpl %o7+8,%g0	! f00081a4 81c3e008
	or %g0,0,%o1	! f00081a8 92102000
_strcmp:
	save %sp,-64,%sp	! f00081ac 9de3bfc0
	andcc %i0,3,%g0	! f00081b0 808e2003
Lf00081b4:
	be Lf00081e8	! f00081b4 0280000d
	andcc %i1,3,%i3	! f00081b8 b68e6003
	ldsb [%i0+%g0],%i4	! f00081bc f84e0000
	ldsb [%i1+%g0],%i5	! f00081c0 fa4e4000
	add %i0,1,%i0	! f00081c4 b0062001
	subcc %i4,%i5,%g0	! f00081c8 80a7001d
	bne Lf00084cc	! f00081cc 128000c0
	add %i1,1,%i1	! f00081d0 b2066001
	orcc %i4,%g0,%g0	! f00081d4 80970000
	bne Lf00081b4	! f00081d8 12bffff7
	andcc %i0,3,%g0	! f00081dc 808e2003
	ba Lf0008468	! f00081e0 108000a2
	or %g0,0,%i0	! f00081e4 b0102000
Lf00081e8:
	sethi %hi(0x7efefc00),%l6	! f00081e8 2d1fbfbf
	or %l6,767,%l6	! f00081ec ac15a2ff
	sethi %hi(0x81010000),%l7	! f00081f0 2f204040
	or %l7,256,%l7	! f00081f4 ae15e100
	sethi %hi(0xff000000),%l0	! f00081f8 213fc000
	sethi %hi(0xff0000),%l1	! f00081fc 23003fc0
	srl %l1,8,%l2	! f0008200 a5346008
	be Lf0008400	! f0008204 0280007f
	subcc %i3,2,%g0	! f0008208 80a6e002
	be Lf0008360	! f000820c 02800055
	subcc %i3,1,%g0	! f0008210 80a6e001
	ldub [%i1+%g0],%i5	! f0008214 fa0e4000
	or %g0,-256,%i3	! f0008218 b6103f00
	or %i5,%i3,%i3	! f000821c b617401b
	add %i1,1,%i1	! f0008220 b2066001
	be Lf00082b8	! f0008224 02800025
	sll %i5,24,%i5	! f0008228 bb2f6018
	sub %i0,%i1,%i0	! f000822c b0260019
Lf0008230:
	add %i3,%l6,%g1	! f0008230 8206c016
	xor %g1,%i3,%g1	! f0008234 8218401b
	and %g1,%l7,%g1	! f0008238 82084017
	subcc %g1,%l7,%g0	! f000823c 80a04017
	bne,a Lf000824c	! f0008240 32800003
	or %g0,%g0,%i3	! f0008244 b6100000
	ld [%i1+%g0],%i3	! f0008248 f6064000
Lf000824c:
	ld [%i0+%i1],%i4	! f000824c f8060019
	add %i1,4,%i1	! f0008250 b2066004
	srl %i3,8,%l4	! f0008254 a936e008
	or %l4,%i5,%i5	! f0008258 ba15001d
	subcc %i4,%i5,%g0	! f000825c 80a7001d
	be Lf000826c	! f0008260 02800003
	add %i4,%l6,%l3	! f0008264 a6070016
	ba,a Lf0008470	! f0008268 30800082
Lf000826c:
	xor %l3,%i4,%l3	! f000826c a61cc01c
	and %l3,%l7,%l3	! f0008270 a60cc017
	subcc %l3,%l7,%g0	! f0008274 80a4c017
	be,a Lf0008230	! f0008278 22bfffee
	sll %i3,24,%i5	! f000827c bb2ee018
	andcc %i4,%l0,%g0	! f0008280 808f0010
	ba,a Lf0008470	! f0008284 3080007b
	bne Lf0008294	! f0008288 12800003
	andcc %i4,%l1,%g0	! f000828c 808f0011
	ba,a Lf0008468	! f0008290 30800076
Lf0008294:
	bne Lf00082a0	! f0008294 12800003
	andcc %i4,%l2,%g0	! f0008298 808f0012
	ba,a Lf0008468	! f000829c 30800073
Lf00082a0:
	bne Lf00082ac	! f00082a0 12800003
	andcc %i4,255,%g0	! f00082a4 808f20ff
	ba,a Lf0008468	! f00082a8 30800070
Lf00082ac:
	bne Lf0008230	! f00082ac 12bfffe1
	sll %i3,24,%i5	! f00082b0 bb2ee018
	ba,a Lf0008468	! f00082b4 3080006d
Lf00082b8:
	or %g0,%g0,%l4	! f00082b8 a8100000
	lduh [%i1+%g0],%l4	! f00082bc e8164000
	sll %i3,16,%i3	! f00082c0 b72ee010
	or %l4,%i3,%i3	! f00082c4 b615001b
	add %i1,2,%i1	! f00082c8 b2066002
	sll %l4,8,%l4	! f00082cc a92d2008
	or %i5,%l4,%i5	! f00082d0 ba174014
	sub %i0,%i1,%i0	! f00082d4 b0260019
Lf00082d8:
	add %i3,%l6,%g1	! f00082d8 8206c016
	xor %g1,%i3,%g1	! f00082dc 8218401b
	and %g1,%l7,%g1	! f00082e0 82084017
	subcc %g1,%l7,%g0	! f00082e4 80a04017
	bne,a Lf00082f4	! f00082e8 32800003
	or %g0,%g0,%i3	! f00082ec b6100000
	ld [%i1+%g0],%i3	! f00082f0 f6064000
Lf00082f4:
	ld [%i0+%i1],%i4	! f00082f4 f8060019
	add %i1,4,%i1	! f00082f8 b2066004
	srl %i3,24,%l4	! f00082fc a936e018
	or %l4,%i5,%i5	! f0008300 ba15001d
	subcc %i4,%i5,%g0	! f0008304 80a7001d
	be Lf0008314	! f0008308 02800003
	add %i4,%l6,%l3	! f000830c a6070016
	ba,a Lf0008470	! f0008310 30800058
Lf0008314:
	xor %l3,%i4,%l3	! f0008314 a61cc01c
	and %l3,%l7,%l3	! f0008318 a60cc017
	subcc %l3,%l7,%g0	! f000831c 80a4c017
	be,a Lf00082d8	! f0008320 22bfffee
	sll %i3,8,%i5	! f0008324 bb2ee008
	andcc %i4,%l0,%g0	! f0008328 808f0010
	ba,a Lf0008470	! f000832c 30800051
	bne Lf000833c	! f0008330 12800003
	andcc %i4,%l1,%g0	! f0008334 808f0011
	ba,a Lf0008468	! f0008338 3080004c
Lf000833c:
	bne Lf0008348	! f000833c 12800003
	andcc %i4,%l2,%g0	! f0008340 808f0012
	ba,a Lf0008468	! f0008344 30800049
Lf0008348:
	bne Lf0008354	! f0008348 12800003
	andcc %i4,255,%g0	! f000834c 808f20ff
	ba,a Lf0008468	! f0008350 30800046
Lf0008354:
	bne Lf00082d8	! f0008354 12bfffe1
	sll %i3,8,%i5	! f0008358 bb2ee008
	ba,a Lf0008468	! f000835c 30800043
Lf0008360:
	lduh [%i1+%g0],%i5	! f0008360 fa164000
	sethi %hi(0xffff0000),%i3	! f0008364 373fffc0
	or %i5,%i3,%i3	! f0008368 b617401b
	add %i1,2,%i1	! f000836c b2066002
	sll %i5,16,%i5	! f0008370 bb2f6010
	sub %i0,%i1,%i0	! f0008374 b0260019
Lf0008378:
	add %i3,%l6,%g1	! f0008378 8206c016
	xor %g1,%i3,%g1	! f000837c 8218401b
	and %g1,%l7,%g1	! f0008380 82084017
	subcc %g1,%l7,%g0	! f0008384 80a04017
	bne,a Lf0008394	! f0008388 32800003
	or %g0,%g0,%i3	! f000838c b6100000
	ld [%i1+%g0],%i3	! f0008390 f6064000
Lf0008394:
	ld [%i1+%i0],%i4	! f0008394 f8064018
	add %i1,4,%i1	! f0008398 b2066004
	srl %i3,16,%l4	! f000839c a936e010
	or %l4,%i5,%i5	! f00083a0 ba15001d
	subcc %i4,%i5,%g0	! f00083a4 80a7001d
	be Lf00083b4	! f00083a8 02800003
	add %i4,%l6,%l3	! f00083ac a6070016
	ba,a Lf0008470	! f00083b0 30800030
Lf00083b4:
	xor %l3,%i4,%l3	! f00083b4 a61cc01c
	and %l3,%l7,%l3	! f00083b8 a60cc017
	subcc %l3,%l7,%g0	! f00083bc 80a4c017
	be,a Lf0008378	! f00083c0 22bfffee
	sll %i3,16,%i5	! f00083c4 bb2ee010
	andcc %i4,%l0,%g0	! f00083c8 808f0010
	ba,a Lf0008470	! f00083cc 30800029
	bne Lf00083dc	! f00083d0 12800003
	andcc %i4,%l1,%g0	! f00083d4 808f0011
	ba,a Lf0008468	! f00083d8 30800024
Lf00083dc:
	bne Lf00083e8	! f00083dc 12800003
	andcc %i4,%l2,%g0	! f00083e0 808f0012
	ba,a Lf0008468	! f00083e4 30800021
Lf00083e8:
	bne Lf00083f4	! f00083e8 12800003
	andcc %i4,255,%g0	! f00083ec 808f20ff
	ba,a Lf0008468	! f00083f0 3080001e
Lf00083f4:
	bne Lf0008378	! f00083f4 12bfffe1
	sll %i3,16,%i5	! f00083f8 bb2ee010
	ba,a Lf0008468	! f00083fc 3080001b
Lf0008400:
	sub %i0,%i1,%i0	! f0008400 b0260019
	ld [%i1+%g0],%i5	! f0008404 fa064000
Lf0008408:
	ld [%i1+%i0],%i4	! f0008408 f8064018
	subcc %i4,%i5,%g0	! f000840c 80a7001d
	add %i1,4,%i1	! f0008410 b2066004
	be Lf0008420	! f0008414 02800003
	add %i4,%l6,%l3	! f0008418 a6070016
	ba,a Lf0008470	! f000841c 30800015
Lf0008420:
	xor %l3,%i4,%l3	! f0008420 a61cc01c
	and %l3,%l7,%l3	! f0008424 a60cc017
	subcc %l3,%l7,%g0	! f0008428 80a4c017
	be,a Lf0008408	! f000842c 22bffff7
	ld [%i1+%g0],%i5	! f0008430 fa064000
	andcc %i4,%l0,%g0	! f0008434 808f0010
	ba,a Lf0008470	! f0008438 3080000e
	bne Lf0008448	! f000843c 12800003
	andcc %i4,%l1,%g0	! f0008440 808f0011
	ba,a Lf0008468	! f0008444 30800009
Lf0008448:
	bne Lf0008454	! f0008448 12800003
	andcc %i4,%l2,%g0	! f000844c 808f0012
	ba,a Lf0008468	! f0008450 30800006
Lf0008454:
	bne Lf0008460	! f0008454 12800003
	andcc %i4,255,%g0	! f0008458 808f20ff
	ba,a Lf0008468	! f000845c 30800003
Lf0008460:
	bne,a Lf0008408	! f0008460 32bfffea
	ld [%i1+%g0],%i5	! f0008464 fa064000
Lf0008468:
	jmpl %i7+8,%g0	! f0008468 81c7e008
	restore %g0,%g0,%o0	! f000846c 91e80000
Lf0008470:
	sra %i4,24,%l4	! f0008470 a93f2018
	sra %i5,24,%l5	! f0008474 ab3f6018
	subcc %l4,%l5,%i0	! f0008478 b0a50015
	bne Lf00084e0	! f000847c 12800019
	andcc %l4,255,%g0	! f0008480 808d20ff
	be Lf0008468	! f0008484 02bffff9
	sll %i4,8,%l4	! f0008488 a92f2008
	sll %i5,8,%l5	! f000848c ab2f6008
	sra %l4,24,%l4	! f0008490 a93d2018
	sra %l5,24,%l5	! f0008494 ab3d6018
	subcc %l4,%l5,%i0	! f0008498 b0a50015
	bne Lf00084e0	! f000849c 12800011
	andcc %l4,255,%g0	! f00084a0 808d20ff
	be Lf0008468	! f00084a4 02bffff1
	sll %i4,16,%l4	! f00084a8 a92f2010
	sll %i5,16,%l5	! f00084ac ab2f6010
	sra %l4,24,%l4	! f00084b0 a93d2018
	sra %l5,24,%l5	! f00084b4 ab3d6018
	subcc %l4,%l5,%i0	! f00084b8 b0a50015
	bne Lf00084e0	! f00084bc 12800009
	andcc %l4,255,%g0	! f00084c0 808d20ff
	be Lf0008468	! f00084c4 02bfffe9
	nop	! f00084c8 01000000
Lf00084cc:
	sll %i4,24,%l4	! f00084cc a92f2018
	sll %i5,24,%l5	! f00084d0 ab2f6018
	sra %l4,24,%l4	! f00084d4 a93d2018
	sra %l5,24,%l5	! f00084d8 ab3d6018
	sub %l4,%l5,%i0	! f00084dc b0250015
Lf00084e0:
	jmpl %i7+8,%g0	! f00084e0 81c7e008
	restore %i0,%g0,%o0	! f00084e4 91ee0000
_strncmp:
	save %sp,-64,%sp	! f00084e8 9de3bfc0
	subcc %i2,8,%g0	! f00084ec 80a6a008
	bl,a Lf000882c	! f00084f0 268000cf
	sub %i0,%i1,%i0	! f00084f4 b0260019
	andcc %i0,3,%g0	! f00084f8 808e2003
Lf00084fc:
	be Lf0008538	! f00084fc 0280000f
	andcc %i1,3,%i3	! f0008500 b68e6003
	subcc %i2,1,%i2	! f0008504 b4a6a001
	bneg Lf00087ac	! f0008508 0c8000a9
	nop	! f000850c 01000000
	ldsb [%i0+%g0],%i4	! f0008510 f84e0000
	ldsb [%i1+%g0],%i5	! f0008514 fa4e4000
	add %i0,1,%i0	! f0008518 b0062001
	subcc %i4,%i5,%g0	! f000851c 80a7001d
	bne Lf0008810	! f0008520 128000bc
	add %i1,1,%i1	! f0008524 b2066001
	orcc %i4,%g0,%g0	! f0008528 80970000
	bne Lf00084fc	! f000852c 12bffff4
	andcc %i0,3,%g0	! f0008530 808e2003
	ba,a Lf00087ac	! f0008534 3080009e
Lf0008538:
	sethi %hi(0x7efefc00),%l6	! f0008538 2d1fbfbf
	or %l6,767,%l6	! f000853c ac15a2ff
	sethi %hi(0x81010000),%l7	! f0008540 2f204040
	or %l7,256,%l7	! f0008544 ae15e100
	sethi %hi(0xff000000),%l0	! f0008548 213fc000
	sethi %hi(0xff0000),%l1	! f000854c 23003fc0
	srl %l1,8,%l2	! f0008550 a5346008
	be Lf0008738	! f0008554 02800079
	subcc %i3,2,%g0	! f0008558 80a6e002
	be Lf00086a0	! f000855c 02800051
	subcc %i3,1,%g0	! f0008560 80a6e001
	ldub [%i1+%g0],%i5	! f0008564 fa0e4000
	add %i1,1,%i1	! f0008568 b2066001
	be Lf0008600	! f000856c 02800025
	sll %i5,24,%i5	! f0008570 bb2f6018
	sub %i0,%i1,%i0	! f0008574 b0260019
Lf0008578:
	subcc %i2,4,%i2	! f0008578 b4a6a004
	bge Lf0008594	! f000857c 16800006
	ld [%i1+%g0],%i3	! f0008580 f6064000
	sub %i1,1,%i1	! f0008584 b2266001
	add %i0,1,%i0	! f0008588 b0062001
	ba Lf000882c	! f000858c 108000a8
	add %i2,4,%i2	! f0008590 b406a004
Lf0008594:
	ld [%i0+%i1],%i4	! f0008594 f8060019
	add %i1,4,%i1	! f0008598 b2066004
	srl %i3,8,%l4	! f000859c a936e008
	or %l4,%i5,%i5	! f00085a0 ba15001d
	subcc %i4,%i5,%g0	! f00085a4 80a7001d
	be Lf00085b4	! f00085a8 02800003
	add %i4,%l6,%l3	! f00085ac a6070016
	ba,a Lf00087b4	! f00085b0 30800081
Lf00085b4:
	xor %l3,%i4,%l3	! f00085b4 a61cc01c
	and %l3,%l7,%l3	! f00085b8 a60cc017
	subcc %l3,%l7,%g0	! f00085bc 80a4c017
	be,a Lf0008578	! f00085c0 22bfffee
	sll %i3,24,%i5	! f00085c4 bb2ee018
	andcc %i4,%l0,%g0	! f00085c8 808f0010
	ba,a Lf00087b4	! f00085cc 3080007a
	bne Lf00085dc	! f00085d0 12800003
	andcc %i4,%l1,%g0	! f00085d4 808f0011
	ba,a Lf00087ac	! f00085d8 30800075
Lf00085dc:
	bne Lf00085e8	! f00085dc 12800003
	andcc %i4,%l2,%g0	! f00085e0 808f0012
	ba,a Lf00087ac	! f00085e4 30800072
Lf00085e8:
	bne Lf00085f4	! f00085e8 12800003
	andcc %i4,255,%g0	! f00085ec 808f20ff
	ba,a Lf00087ac	! f00085f0 3080006f
Lf00085f4:
	bne Lf0008578	! f00085f4 12bfffe1
	sll %i3,24,%i5	! f00085f8 bb2ee018
	ba,a Lf00087ac	! f00085fc 3080006c
Lf0008600:
	or %g0,%g0,%l4	! f0008600 a8100000
	lduh [%i1+%g0],%l4	! f0008604 e8164000
	add %i1,2,%i1	! f0008608 b2066002
	sll %l4,8,%l4	! f000860c a92d2008
	or %i5,%l4,%i5	! f0008610 ba174014
	sub %i0,%i1,%i0	! f0008614 b0260019
Lf0008618:
	subcc %i2,4,%i2	! f0008618 b4a6a004
	bge Lf0008634	! f000861c 16800006
	ld [%i1+%g0],%i3	! f0008620 f6064000
	sub %i1,3,%i1	! f0008624 b2266003
	add %i0,3,%i0	! f0008628 b0062003
	ba Lf000882c	! f000862c 10800080
	add %i2,4,%i2	! f0008630 b406a004
Lf0008634:
	ld [%i0+%i1],%i4	! f0008634 f8060019
	add %i1,4,%i1	! f0008638 b2066004
	srl %i3,24,%l4	! f000863c a936e018
	or %l4,%i5,%i5	! f0008640 ba15001d
	subcc %i4,%i5,%g0	! f0008644 80a7001d
	be Lf0008654	! f0008648 02800003
	add %i4,%l6,%l3	! f000864c a6070016
	ba,a Lf00087b4	! f0008650 30800059
Lf0008654:
	xor %l3,%i4,%l3	! f0008654 a61cc01c
	and %l3,%l7,%l3	! f0008658 a60cc017
	subcc %l3,%l7,%g0	! f000865c 80a4c017
	be,a Lf0008618	! f0008660 22bfffee
	sll %i3,8,%i5	! f0008664 bb2ee008
	andcc %i4,%l0,%g0	! f0008668 808f0010
	ba,a Lf00087b4	! f000866c 30800052
	bne Lf000867c	! f0008670 12800003
	andcc %i4,%l1,%g0	! f0008674 808f0011
	ba,a Lf00087ac	! f0008678 3080004d
Lf000867c:
	bne Lf0008688	! f000867c 12800003
	andcc %i4,%l2,%g0	! f0008680 808f0012
	ba,a Lf00087ac	! f0008684 3080004a
Lf0008688:
	bne Lf0008694	! f0008688 12800003
	andcc %i4,255,%g0	! f000868c 808f20ff
	ba,a Lf00087ac	! f0008690 30800047
Lf0008694:
	bne Lf0008618	! f0008694 12bfffe1
	sll %i3,8,%i5	! f0008698 bb2ee008
	ba,a Lf00087ac	! f000869c 30800044
Lf00086a0:
	lduh [%i1+%g0],%i5	! f00086a0 fa164000
	add %i1,2,%i1	! f00086a4 b2066002
	sll %i5,16,%i5	! f00086a8 bb2f6010
	sub %i0,%i1,%i0	! f00086ac b0260019
Lf00086b0:
	subcc %i2,4,%i2	! f00086b0 b4a6a004
	bge Lf00086cc	! f00086b4 16800006
	ld [%i1+%g0],%i3	! f00086b8 f6064000
	sub %i1,2,%i1	! f00086bc b2266002
	add %i0,2,%i0	! f00086c0 b0062002
	ba Lf000882c	! f00086c4 1080005a
	add %i2,4,%i2	! f00086c8 b406a004
Lf00086cc:
	ld [%i1+%i0],%i4	! f00086cc f8064018
	add %i1,4,%i1	! f00086d0 b2066004
	srl %i3,16,%l4	! f00086d4 a936e010
	or %l4,%i5,%i5	! f00086d8 ba15001d
	subcc %i4,%i5,%g0	! f00086dc 80a7001d
	be Lf00086ec	! f00086e0 02800003
	add %i4,%l6,%l3	! f00086e4 a6070016
	ba,a Lf00087b4	! f00086e8 30800033
Lf00086ec:
	xor %l3,%i4,%l3	! f00086ec a61cc01c
	and %l3,%l7,%l3	! f00086f0 a60cc017
	subcc %l3,%l7,%g0	! f00086f4 80a4c017
	be,a Lf00086b0	! f00086f8 22bfffee
	sll %i3,16,%i5	! f00086fc bb2ee010
	andcc %i4,%l0,%g0	! f0008700 808f0010
	ba,a Lf00087b4	! f0008704 3080002c
	bne Lf0008714	! f0008708 12800003
	andcc %i4,%l1,%g0	! f000870c 808f0011
	ba,a Lf00087ac	! f0008710 30800027
Lf0008714:
	bne Lf0008720	! f0008714 12800003
	andcc %i4,%l2,%g0	! f0008718 808f0012
	ba,a Lf00087ac	! f000871c 30800024
Lf0008720:
	bne Lf000872c	! f0008720 12800003
	andcc %i4,255,%g0	! f0008724 808f20ff
	ba,a Lf00087ac	! f0008728 30800021
Lf000872c:
	bne Lf00086b0	! f000872c 12bfffe1
	sll %i3,16,%i5	! f0008730 bb2ee010
	ba,a Lf00087ac	! f0008734 3080001e
Lf0008738:
	sub %i0,%i1,%i0	! f0008738 b0260019
	ld [%i1+%g0],%i5	! f000873c fa064000
Lf0008740:
	subcc %i2,4,%i2	! f0008740 b4a6a004
	bneg,a Lf000882c	! f0008744 2c80003a
	add %i2,4,%i2	! f0008748 b406a004
	ld [%i1+%i0],%i4	! f000874c f8064018
	subcc %i4,%i5,%g0	! f0008750 80a7001d
	add %i1,4,%i1	! f0008754 b2066004
	be Lf0008764	! f0008758 02800003
	add %i4,%l6,%l3	! f000875c a6070016
	ba,a Lf00087b4	! f0008760 30800015
Lf0008764:
	xor %l3,%i4,%l3	! f0008764 a61cc01c
	and %l3,%l7,%l3	! f0008768 a60cc017
	subcc %l3,%l7,%g0	! f000876c 80a4c017
	be,a Lf0008740	! f0008770 22bffff4
	ld [%i1+%g0],%i5	! f0008774 fa064000
	andcc %i4,%l0,%g0	! f0008778 808f0010
	ba,a Lf00087b4	! f000877c 3080000e
	bne Lf000878c	! f0008780 12800003
	andcc %i4,%l1,%g0	! f0008784 808f0011
	ba,a Lf00087ac	! f0008788 30800009
Lf000878c:
	bne Lf0008798	! f000878c 12800003
	andcc %i4,%l2,%g0	! f0008790 808f0012
	ba,a Lf00087ac	! f0008794 30800006
Lf0008798:
	bne Lf00087a4	! f0008798 12800003
	andcc %i4,255,%g0	! f000879c 808f20ff
	ba,a Lf00087ac	! f00087a0 30800003
Lf00087a4:
	bne,a Lf0008740	! f00087a4 32bfffe7
	ld [%i1+%g0],%i5	! f00087a8 fa064000
Lf00087ac:
	jmpl %i7+8,%g0	! f00087ac 81c7e008
	restore %g0,%g0,%o0	! f00087b0 91e80000
Lf00087b4:
	sra %i4,24,%l4	! f00087b4 a93f2018
	sra %i5,24,%l5	! f00087b8 ab3f6018
	subcc %l4,%l5,%i0	! f00087bc b0a50015
	bne Lf0008824	! f00087c0 12800019
	andcc %l4,255,%g0	! f00087c4 808d20ff
	be Lf00087ac	! f00087c8 02bffff9
	sll %i4,8,%l4	! f00087cc a92f2008
	sll %i5,8,%l5	! f00087d0 ab2f6008
	sra %l4,24,%l4	! f00087d4 a93d2018
	sra %l5,24,%l5	! f00087d8 ab3d6018
	subcc %l4,%l5,%i0	! f00087dc b0a50015
	bne Lf0008824	! f00087e0 12800011
	andcc %l4,255,%g0	! f00087e4 808d20ff
	be Lf00087ac	! f00087e8 02bffff1
	sll %i4,16,%l4	! f00087ec a92f2010
	sll %i5,16,%l5	! f00087f0 ab2f6010
	sra %l4,24,%l4	! f00087f4 a93d2018
	sra %l5,24,%l5	! f00087f8 ab3d6018
	subcc %l4,%l5,%i0	! f00087fc b0a50015
	bne Lf0008824	! f0008800 12800009
	andcc %l4,255,%g0	! f0008804 808d20ff
	be Lf00087ac	! f0008808 02bfffe9
	nop	! f000880c 01000000
Lf0008810:
	sll %i4,24,%l4	! f0008810 a92f2018
	sll %i5,24,%l5	! f0008814 ab2f6018
	sra %l4,24,%l4	! f0008818 a93d2018
	sra %l5,24,%l5	! f000881c ab3d6018
	subcc %l4,%l5,%i0	! f0008820 b0a50015
Lf0008824:
	jmpl %i7+8,%g0	! f0008824 81c7e008
	restore %i0,%g0,%o0	! f0008828 91ee0000
Lf000882c:
	subcc %i2,1,%i2	! f000882c b4a6a001
Lf0008830:
	bneg Lf00087ac	! f0008830 0cbfffdf
	nop	! f0008834 01000000
	ldsb [%i1+%i0],%i4	! f0008838 f84e4018
	ldsb [%i1+%g0],%i5	! f000883c fa4e4000
	add %i1,1,%i1	! f0008840 b2066001
	subcc %i4,%i5,%g0	! f0008844 80a7001d
	bne Lf0008810	! f0008848 12bffff2
	orcc %i4,%g0,%g0	! f000884c 80970000
	bne Lf0008830	! f0008850 12bffff8
	subcc %i2,1,%i2	! f0008854 b4a6a001
	ba,a Lf00087ac	! f0008858 30bfffd5
	.data
	.align 3
Ldata:	! 0xf010a7c0, used by multiply_check
	.long 0
	.long 0
	.long 0
	.long 0
