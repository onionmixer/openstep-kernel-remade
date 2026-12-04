! zsasm.s -- SPARC zs serial high-level interrupt, soft-interrupt set and clear, and zs register read and write [0xf00bb4d0, 0xf00bb570):
! a reconstruction generated from the original SPARC mach_kernel bytes by 10_tools/reconstruction/m4_sparc_c3.py (plan 960,
! D024, D237, D274); project text, not recovered original source.  Canonical instruction forms; L<address> labels name the
! original addresses.
	.text
	.align 2
	.globl _zsintr_hi
	.globl _setzssoft
	.globl _clrzssoft
	.globl _zszread
	.globl _zszwrite
_zsintr_hi:
	save %sp,-96,%sp	! f00bb4d0 9de3bfa0
	sethi %hi(_zscurr),%g1	! f00bb4d4 033c04fd
	or %g1,%lo(_zscurr),%g1	! f00bb4d8 821061f0
	ld [%g1+%g0],%l0	! f00bb4dc e0004000
	or %g0,2,%g2	! f00bb4e0 84102002
	ld [%l0+16],%l1	! f00bb4e4 e2042010
	stb %g2,[%l1+%g0]	! f00bb4e8 c42c4000
	ldub [%l1+%g0],%l2	! f00bb4ec e40c4000
	andcc %l2,8,%g0	! f00bb4f0 808ca008
	bne,a Lf00bb4fc	! f00bb4f4 32800002
	sub %l0,64,%l0	! f00bb4f8 a0242040
Lf00bb4fc:
	sethi %hi(_zsNcurr),%g1	! f00bb4fc 033c04fd
	or %g1,%lo(_zsNcurr),%g1	! f00bb500 821061e0
	st %l0,[%g1+%g0]	! f00bb504 e0204000
	and %l2,6,%l2	! f00bb508 a40ca006
	add %l2,%l2,%l2	! f00bb50c a4048012
	ld [%l0+%l2],%g1	! f00bb510 c2040012
	jmpl %g1+%g0,%o7	! f00bb514 9fc04000
	or %g0,%l0,%o0	! f00bb518 90100010
	sethi %hi(_zsNcurr),%g1	! f00bb51c 033c04fd
	or %g1,%lo(_zsNcurr),%g1	! f00bb520 821061e0
	ld [%g1+%g0],%l0	! f00bb524 e0004000
	ld [%l0+16],%l1	! f00bb528 e2042010
	or %g0,56,%g2	! f00bb52c 84102038
	stb %g2,[%l1+%g0]	! f00bb530 c42c4000
	add %g0,1,%i0	! f00bb534 b0002001
	jmpl %i7+8,%g0	! f00bb538 81c7e008
	restore %g0,%g0,%g0	! f00bb53c 81e80000
_setzssoft:
	sethi %hi(0x400000),%o0	! f00bb540 11001000
	ba _set_intreg	! f00bb544 10bf6e70
	or %g0,1,%o1	! f00bb548 92102001
_clrzssoft:
	sethi %hi(0x400000),%o0	! f00bb54c 11001000
	ba _set_intreg	! f00bb550 10bf6e6d
	or %g0,0,%o1	! f00bb554 92102000
_zszread:
	stb %o1,[%o0+%g0]	! f00bb558 d22a0000
	jmpl %o7+8,%g0	! f00bb55c 81c3e008
	ldub [%o0+%g0],%o0	! f00bb560 d00a0000
_zszwrite:
	stb %o1,[%o0+%g0]	! f00bb564 d22a0000
	jmpl %o7+8,%g0	! f00bb568 81c3e008
	stb %o2,[%o0+%g0]	! f00bb56c d42a0000
