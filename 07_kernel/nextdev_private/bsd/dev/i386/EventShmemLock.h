/*
 * bsd/dev/i386/EventShmemLock.h - kernel-private header (plan 363, D032).
 *
 * Not in the OPENSTEP 4.2 SDK; holds the assembler bodies of ev_lock,
 * ev_unlock and ev_try_lock for bsd/dev/i386/EventShmemLock.s, whose
 * object matches the original kernel bytes.  The text is nearly the same
 * as Darwin 0.1 kernel/bsd/dev/i386/EventShmemLock.h (body verbatim, head
 * comment replaced); kept as project-authored under D030/D032, without
 * Darwin's notices (license judgement: D017).
 */

#ifdef DRIVER_PRIVATE

#include <architecture/i386/asm_help.h>
/* 
 * void
 * ev_lock(p)
 *	int *p;
 *
 * Lock the lock pointed to by p.  Spin (possibly forever) until the next
 * lock is available.
 */
	TEXT

LEAF(_ev_lock, 0)
	push 	%eax
	push	%ecx
	movl	$1, %ecx
	movl	12(%esp), %eax	
_spin:
	xchgl	%ecx,0(%eax)
	cmp	$0, %ecx
	jne	_spin
	pop	%ecx
	pop	%eax
END(_ev_lock)
	

/*
 * void
 * ev_unlock(p)
 *	int *p;
 *
 * Unlock the lock pointed to by p.
 */
LEAF(_ev_unlock, 0)
	push	%eax
	movl	8(%esp),%eax
	movl	$0,0(%eax)
	pop	%eax
END(_ev_unlock)



/*
 * int
 * ev_try_lock(p)
 *	int *p;
 *
 * Try to lock p.  Return zero if not successful.
 */

LEAF(_ev_try_lock, 0)
	movl	4(%esp), %eax
   lock;bts	$0, 0(%eax)
	jb	1f
	movl	$1, %eax		/* yes */
	ret
1:
	xorl	%eax, %eax		/* no */
END(_ev_try_lock)

#endif /* DRIVER_PRIVATE */

