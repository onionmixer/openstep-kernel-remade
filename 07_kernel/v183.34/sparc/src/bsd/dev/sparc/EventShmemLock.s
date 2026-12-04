! EventShmemLock.s -- SPARC event-system shared memory locks (ev_lock, ev_unlock, ev_try_lock) [0xf00c2e30, 0xf00c2e6c):
! a reconstruction generated from the original SPARC mach_kernel bytes by 10_tools/reconstruction/m4_sparc_c3.py (plan 960,
! D024, D237, D274); project text, not recovered original source.  Canonical instruction forms; L<address> labels name the
! original addresses.
	.text
	.align 2
	.globl _ev_lock
	.globl _ev_unlock
	.globl _ev_try_lock
_ev_lock:
Lf00c2e30:
	ldstub [%o0+%g0],%o1	! f00c2e30 d26a0000
	orcc %o1,%g0,%g0	! f00c2e34 80924000
	bne Lf00c2e30	! f00c2e38 12bffffe
	nop	! f00c2e3c 01000000
	jmpl %o7+8,%g0	! f00c2e40 81c3e008
	nop	! f00c2e44 01000000
_ev_unlock:
	jmpl %o7+8,%g0	! f00c2e48 81c3e008
	st %g0,[%o0+%g0]	! f00c2e4c c0220000
_ev_try_lock:
	ldstub [%o0+%g0],%o1	! f00c2e50 d26a0000
	orcc %o1,%g0,%g0	! f00c2e54 80924000
	bne Lf00c2e64	! f00c2e58 12800003
	or %g0,%g0,%o0	! f00c2e5c 90100000
	or %g0,1,%o0	! f00c2e60 90102001
Lf00c2e64:
	jmpl %o7+8,%g0	! f00c2e64 81c3e008
	nop	! f00c2e68 01000000
