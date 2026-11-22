! asm_pp_sparc.s -- probe (plan 792): SPARC; KR_VAL is 5 in the code only when cc runs the
! C preprocessor on .s files.  Project-authored.
#define KR_VAL 5
	.text
	.globl	_kr_pp
_kr_pp:
	save	%sp,-96,%sp
	add	%i0,KR_VAL,%o0
	call	_kr_pp_ext
	nop
	sethi	%hi(_kr_pp_data),%o1
	ld	[%o1+%lo(_kr_pp_data)],%o2
	add	%o0,%o2,%i0
	ret
	restore
	.globl	_kr_pp_leaf
_kr_pp_leaf:
	mov	KR_VAL,%o1
	cmp	%o0,%o1
	retl
	add	%o0,%o1,%o0
	.data
	.globl	_kr_pp_data
_kr_pp_data:
	.long	KR_VAL
	.long	_kr_pp
