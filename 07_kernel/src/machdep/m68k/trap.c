/*
 * Copyright (c) 1999 Apple Computer, Inc. All rights reserved.
 *
 * @APPLE_LICENSE_HEADER_START@
 * 
 * "Portions Copyright (c) 1999 Apple Computer, Inc.  All Rights
 * Reserved.  This file contains Original Code and/or Modifications of
 * Original Code as defined in and that are subject to the Apple Public
 * Source License Version 1.0 (the 'License').  You may not use this file
 * except in compliance with the License.  Please obtain a copy of the
 * License at http://www.apple.com/publicsource and read it before using
 * this file.
 * 
 * The Original Code and all software distributed under the License are
 * distributed on an 'AS IS' basis, WITHOUT WARRANTY OF ANY KIND, EITHER
 * EXPRESS OR IMPLIED, AND APPLE HEREBY DISCLAIMS ALL SUCH WARRANTIES,
 * INCLUDING WITHOUT LIMITATION, ANY WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE OR NON-INFRINGEMENT.  Please see the
 * License for the specific language governing rights and limitations
 * under the License."
 * 
 * @APPLE_LICENSE_HEADER_END@
 */

/* Modified 2026-10-31: see 07_kernel/MODIFICATIONS.md */

/*
 * Copyright (c) 1992 NeXT Computer, Inc.
 *
 * Intel386 Family:	Trap handlers.
 *
 * HISTORY
 *
 * 13 April 1992 ? at NeXT
 *	Created.
 */

/*
 * NeXTMach next/trap.c:
 * Copyright (c) 1987, 1988 NeXT, Inc.
 */
/*
 * Copyright (c) 1982, 1986 Regents of the University of California.
 * All rights reserved.  The Berkeley software License Agreement
 * specifies the terms and conditions for redistribution.
 *
 *	@(#)trap.c	7.1 (Berkeley) 6/5/86
 */

/*
 * m68k: the trap handlers of the 1997 m68k kernel (plans 628-636, D024,
 * D103, D142, D144), the original range [0x40996b8, 0x409a8ba) (inventory
 * rows m68k-315 .. m68k-320; 9 functions in the original order).  Notices
 * above: Apple APSL 1.0 and NeXT 1992 of machdep/i386/trap.c (Darwin 0.1, the
 * frame of unix_syscall_return and check_for_ast), and NeXTMach mk-108.1
 * next/trap.c, whose trap_type (161-188), trap (196-561), INIT_VARS and
 * unix_syscall (851-1065), traceback (1113-1143) and do_writeback (1152-1258)
 * lines are used, with the vector numbers of NeXTMach next/trap.h (18-32,
 * 43-48, 50-55) and the TRACE_PENDING name of next/pcb.h:53.  The bodies are
 * written from the original bytes; the 1997 changes in trap() are the fifth
 * vm_fault argument (the kernel error), the copyoutstr .. fast_setjmp
 * recovery range with fault_error, the bmap parity check, the P_MON retry of
 * the 0x139 DMA chip, the move_space_fault result registers, the return of
 * the exception frame size by format (exframesize) instead of
 * TRAP_RERUN/TRAP_NORERUN, exception_with_continuation and
 * thread_halt_self_with_continuation, the deferred 68882 signal (AST_BLOCK),
 * gdb_from_trap, no USER bit, the saved u_ar0 and saved_regs through the
 * local pcb.  do_trace, move_space and bmap_parity_error are written from the
 * original bytes alone.  The constants in this file, the exframesize name,
 * the bmap_parity_error locals and the check_for_ast spl local are user
 * decisions (D144).  The marks give each function's source.
 */
#import <sys/param.h>
#import <sys/systm.h>
#import <sys/user.h>
#import <sys/proc.h>
#import <sys/errno.h>
#import <kern/thread.h>
#import <kern/task.h>
#import <kern/sched.h>
#import <kern/sched_prim.h>
#import <kern/ast.h>
#import <kern/processor.h>
#import <mach/exception.h>
#import <sys/ux_exception.h>
#import <mach/machine.h>
#import <mach/vm_param.h>
#import <m68k/psl.h>
#import <m68k/reg.h>
#import <m68k/mmu.h>
#import <m68k/cframe.h>
#import <machine/spl.h>
#import <m68k/cpu.h>
#import <m68k/bmap.h>
#import <vm/vm_map.h>
#import <vm/vm_kern.h>
#import <vm/vm_fault.h>
#import <mach/kern_return.h>

/* plan 636 (D144): NeXTMach mk-108.1 next/trap.h:18-32, 43-48, 50-55 (the vectors used here) */
#define	T_BADTRAP	0x04
#define	T_BUSERR	0x08
#define	T_ADDRERR	0x0c
#define	T_ILLEGAL	0x10
#define	T_ZERODIV	0x14
#define	T_CHECK		0x18
#define	T_TRAPV		0x1c
#define	T_PRIVILEGE	0x20
#define	T_TRACE		0x24
#define	T_EMU1010	0x28
#define	T_EMU1111	0x2c
#define	T_COPROC	0x34		/* 030 only */
#define	T_FORMAT	0x38
#define	T_BADINTR	0x3c
#define	T_SPURIOUS	0x60
#define	T_USER_BPT	0xbc
#define	T_FPP		0xc0
#define	T_FP_UDT	0xdc		/* 040 only */
#define	T_MMU_CONFIG	0xe0		/* 030 only */
#define	T_MMU_ILL	0xe4		/* 851 only */
#define	T_MMU_ACCESS	0xe8		/* 851 only */
/* MMU psuedo vectors (determined from MMU status reg during T_BUSERR) */
#define	T_MMU_BUSERR	0x400		/* bus error during table walk */
#define	T_MMU_LIMIT	0x404		/* index exceeded limit during walk */
#define	T_MMU_SUPER	0x408		/* supervisor violation during walk */
#define	T_MMU_WRITE	0x40c		/* write protected during walk */
#define	T_MMU_INVALID	0x410		/* invalid descriptor during walk */

#define	TRACE_PENDING	0x08000000	/* plan 636 (D144): NeXTMach next/pcb.h:53 name; 1997 value (bit 3 of byte +0x54 of the int pcb_flags, D142) from the original bytes */

extern struct sysent	sysent[];
extern int		nsysent;
int	traptrace;
volatile int traceback_recursive;
label_t traceback_jb[2];

struct trap_type {
	short	tt_type;	/* processor vector number */
	char	*tt_name;
} trap_type[] = {
	T_BUSERR,	"bus error",
	T_ADDRERR,	"address error",
	T_ILLEGAL,	"illegal instruction",
	T_ZERODIV,	"zero divide",
	T_CHECK,	"CHK, CHK2 instruction",
	T_TRAPV,	"TRAPV, cpTRAPcc, TRAPcc instruction",
	T_PRIVILEGE,	"privilege violation",
	T_TRACE,	"trace trap",
	T_EMU1010,	"1010 emulator trap",
	T_EMU1111,	"1111 emulator trap",
	T_COPROC,	"coprocessor protocol error",
	T_FORMAT,	"stack format error",
	T_BADINTR,	"uninitialized interrupt",
	T_SPURIOUS,	"spurious interrupt",
	T_MMU_CONFIG,	"MMU configuration",
	T_MMU_ILL,	"MMU illegal operation",
	T_MMU_ACCESS,	"MMU access level violation",
	T_MMU_BUSERR,	"MMU bus error",
	T_MMU_LIMIT,	"MMU limit error",
	T_MMU_SUPER,	"MMU supervisor access error",
	T_MMU_WRITE,	"MMU write access error",
	T_MMU_INVALID,	"MMU invalid descriptor during table walk",
	0
};

/* plan 636 (D144): exception frame size by stack format, from the original bytes 0x40b2c9a (right after trap_type); the name is this project's */
static short exframesize[] = { 0, 0, 4, 4, -1, -1, -1, 52, -1, 12, 24, 84, -1, -1, -1, -1 };

extern void	exception(), exception_with_continuation(), exception_from_kernel();	/* plan 636 (D144): kern; no header declares them */
extern void	thread_halt_self(), _return_with_state();	/* plan 636 (D144): thread_halt_self also kern/thread.h:310; _return_with_state locore */
extern int	_move_space(), issig();	/* plan 636 (D144): locore, bsd; no header declares them */
extern void	psig(), addupc();			/* plan 636 (D144): bsd; no header declares them */
extern int	slot_id, num_regions;		/* plan 636 (D144): num_regions also vm/pmap.h:210 */
extern void	tlb_update_read(), tlb_update_write(), gdb_from_trap();	/* plan 636 (D144): no header declares them */
extern void	thread_halt_self_with_continuation();	/* plan 636 (D144): kern/thread.c; no header declares it */
extern int	copyoutstr(), fast_setjmp();		/* plan 636 (D144): locore bounds of the copyin/copyout recovery range */
extern int	FAULT_ERROR, move_space_fault;		/* plan 636 (D144): locore labels, used by address */
extern int	fault_error;				/* plan 636 (D144): locore data; no header declares it */
extern vm_offset_t	probe_recover;			/* plan 636 (D144): locore data (NeXTMach next/trap.c:209 declares it in trap()) */
int	do_writeback();
void	bmap_parity_error();

void	do_trace();
void	unix_syscall_return();
void	check_for_ast();
int	move_space();

/*
 * Called from the trap handler when a processor trap occurs.
 */
/*ARGSUSED*/
int
trap (type, fcode, rw, faultaddr, regs)	/* plan 636 (D024, D144): NeXTMach next/trap.c:196-561, body from the original bytes 0x40996b8 */
	int type, fcode;
	int rw;				/* VM_PROT_{READ, READ|WRITE} */
	vm_offset_t faultaddr;		/* fault address */
	struct regs *regs;
{
	int		error;
	struct regs *r = regs;
	int i, save_error;
	struct proc *p;
	struct trap_type *tp;
	struct timeval syst;
	vm_offset_t	recover, va;
	kern_return_t	fault_result = KERN_SUCCESS;
	vm_map_t	map, second_map;
	thread_t	thread;
	struct pcb	*pcb;
	int		rerun = 0;
	int		fp_exc = 0;
	int		exc_type, exc_code, exc_subcode;
	struct regs	*saved_regs;
	int		*ar0;

	error = 0;
	if ((thread = current_thread()) != THREAD_NULL)
		pcb = thread->pcb;
	else
		pcb = 0;
	exc_type = 0;
	exc_code = 0;
	exc_subcode = 0;
	if (!USERMODE(r->r_sr)) {
	/*
	 *	Trap in system mode.  Only page-faults are valid,
	 *	and then only in special circumstances.
	 */
	switch (type) {
	case T_TRACE:	/* happens when trap instruction is traced */
		if (pcb)
			pcb->pcb_flags |= TRACE_PENDING;
		return (0);
	case T_MMU_INVALID:
	case T_MMU_WRITE:
	case T_MMU_LIMIT:
		if (thread != THREAD_NULL) {
			save_error = u.u_error;
			u.u_error = 0;
		}
		/*
		 *	Determine which map to "fault" on.
		 *	We can get user space faults in kernel mode
		 *	from copyin, etc.
		 */
		second_map = VM_MAP_NULL;
		if ((fcode & ~(FC_SUPERI ^ FC_SUPERD)) == 0) {
			/*
			 *	User space:  just use the task's map.
			 */
			map = thread->task->map;
		} else {
			/*
			 *	Kernel space:  use kernel_map, except...
			 */
			if ((thread != THREAD_NULL) &&
			    thread->task->kernel_vm_space &&
			    (thread->task->map != kernel_map)) {
				map = thread->task->map;
				second_map = kernel_map;
			} else {
				map = kernel_map;
			}
		}
		va = faultaddr;
		fault_result = vm_fault (map, trunc_page (va), rw, FALSE, &error);
		if ((fault_result != KERN_SUCCESS) &&
		    (second_map != VM_MAP_NULL))
			fault_result = vm_fault (second_map, trunc_page (va), rw, FALSE, &error);
		if (thread != THREAD_NULL) {
			u.u_error = save_error;
		}
		if (fault_result == KERN_SUCCESS) {
			/*
			 *	Load new entry into ATC (TLB).
			 */
			if (rw == VM_PROT_READ)
				tlb_update_read (fcode, faultaddr);
			else
				tlb_update_write (fcode, faultaddr);
			if (cpu_type != MC68030) {
				fault_result = do_writeback (r);
				if (fault_result & 0x40000000)
					goto buserr;
				if (fault_result < 0)
					goto Default;
			}
			return (0);
		}
		exc_type = EXC_BAD_ACCESS;
		exc_code = fault_result;
		exc_subcode = va;
		/* fall through ... */
	case T_BUSERR:
	buserr:
		if (bmap_chip && bmap_chip->bm_paren && bmap_chip->bm_parck)
			bmap_parity_error (faultaddr);
		/*
		 *	Return control to the failure
		 *	return address that has been saved in
		 *	the thread table.
		 */
		if (thread != THREAD_NULL)
			recover = thread->recover;
		else
			recover = 0;
		/* catch faults in copyin/copyout */
		if (recover == 0 &&
		    (vm_offset_t)r->r_pc > (vm_offset_t)copyoutstr &&
		    (vm_offset_t)r->r_pc < (vm_offset_t)fast_setjmp) {
			recover = (vm_offset_t)&FAULT_ERROR;
			if (error)
				fault_error = error;
			else
				fault_error = EFAULT;
		}
		if (recover == 0 && probe_recover != 0) {
			recover = probe_recover;
		}
		if (recover) {
			r->r_pc = recover;
			if (thread != THREAD_NULL &&
			    thread->recover == (vm_offset_t)&move_space_fault) {
				int	flag;

				if (exc_type == 0) {
					exc_type = EXC_BAD_ACCESS;
					exc_code = KERN_INVALID_ADDRESS;
					flag = 0x40000000;
				} else
					flag = 0x80000000;
				r->r_dreg[0] = flag;
				r->r_dreg[1] = exc_type;
				r->r_areg[0] = exc_code;
				r->r_areg[1] = exc_subcode;
			}
			return (exframesize[r->r_format]);
		}
		/* get around bug in old DMA chip -- retry failed accesses to P_MON */
		if (dma_chip == 0x139 &&
		    ((faultaddr >= slot_id + 0x200e000 && faultaddr < slot_id + 0x200e00c) ||
		     (faultaddr >= slot_id + 0x200f000 && faultaddr < slot_id + 0x200f00c)))
			return (0);
		printf("unexpected kernel page fault failure\n");
		/*
		 * Unanticipated page-fault errors in kernel
		 * should not happen.  Fall through ...
		 */
	default:
	Default:
		spl7();
		gdb_from_trap (r, r->r_sr, r->r_pc, faultaddr);
		printf ("trap: type 0x%x fcode %d rw %d faultaddr 0x%x\n",
			type, fcode, rw, faultaddr);
		printf ("trap: pc 0x%x sp 0x%x sr 0x%x\n",
			r->r_pc, r->r_sp, r->r_sr);
		printf ("trap: cpu %d th 0x%x proc 0x%x pid %d pcb 0x%x\n",
			cpu_number(), thread, thread? (int)u.u_procp : -1,
			thread? u.u_procp->p_pid : -1, pcb);
		if (setjmp (&traceback_jb[traceback_recursive]) == 0)
			traceback (r->r_areg[6]);
		for (tp = trap_type; tp->tt_type; tp++)
			if (type == tp->tt_type)
				panic (tp->tt_name);
		printf ("trap: stray vector #%d (0x%x)\n", type >> 2, type);
		panic("trap");
	}
	}
	/*
	 *	Trap from user mode.
	 */
	p = u.u_procp;
	if (p) {
	    syst = u.u_ru.ru_stime;
	    ar0 = u.u_ar0;
	    u.u_ar0 = (int *)r;
	}
	saved_regs = pcb->saved_regs;
	pcb->saved_regs = r;
	switch (type) {
	case T_MMU_INVALID:
	case T_MMU_WRITE:
	case T_MMU_LIMIT:
		save_error = u.u_error;
		u.u_error = 0;
		map = thread->task->map;
		va = faultaddr;
		fault_result = vm_fault (map, trunc_page (va), rw, FALSE, 0);
		u.u_error = save_error;
		if (fault_result == KERN_SUCCESS) {
			/*
			 *	Load new entry into ATC (TLB).
			 */
			if (rw == VM_PROT_READ)
				tlb_update_read (fcode, faultaddr);
			else
				tlb_update_write (fcode, faultaddr);
			if (cpu_type != MC68030 && (fault_result = do_writeback (r)))
				goto out;
			goto restore;
		}
		if (cpu_type != MC68030) {
			do_writeback (r);
			if (rw != VM_PROT_READ)
				goto out;
		}
		exc_type = EXC_BAD_ACCESS;
		exc_code = fault_result;
		exc_subcode = va;
		break;
	case T_BUSERR:		/* SIGSEGV */
		if (bmap_chip && bmap_chip->bm_paren && bmap_chip->bm_parck)
			bmap_parity_error (faultaddr);
		/* get around bug in old DMA chip -- retry failed accesses to P_MON */
		if (dma_chip == 0x139 &&
		    faultaddr >= slot_id + 0x200e000 && faultaddr < slot_id + 0x200e00c)
			goto restore;
		exc_type = EXC_BAD_ACCESS;
		exc_code = KERN_INVALID_ADDRESS;
		break;
	case T_ADDRERR:		/* SIGBUS */
		exc_type = EXC_BAD_ACCESS;
		exc_code = KERN_PROTECTION_FAILURE;	/* not really.. */
		break;
	case T_PRIVILEGE:	/* SIGILL */
	case T_COPROC:
	case T_ILLEGAL:
	case T_BADTRAP:
	default:
		exc_type = EXC_BAD_INSTRUCTION;
		exc_code = r->r_vector;		/* FIXME: make mach indep? */
		break;
	case T_EMU1010:		/* SIGEMT */
	case T_EMU1111:
		exc_type = EXC_EMULATION;
		exc_code = r->r_vector;		/* FIXME: make mach indep? */
		break;
	case T_FPP:		/* SIGFPE */
	case T_FPP + 0x04:	/* plan 636 (D144): the other 68882 vectors, from the original bytes */
	case T_FPP + 0x08:
	case T_FPP + 0x0c:
	case T_FPP + 0x10:
	case T_FPP + 0x14:
	case T_FPP + 0x18:
	case T_FP_UDT:
		fp_exc = 1;
		/* fall through */
	case T_ZERODIV:
	case T_CHECK:
	case T_TRAPV:
		exc_type = EXC_ARITHMETIC;
		exc_code = r->r_vector;		/* FIXME: make mach indep? */
		break;
	case T_USER_BPT:	/* SIGTRAP */
		exc_type = EXC_BREAKPOINT;
		break;
	case T_TRACE:
		do_trace (r);
		goto out;
	}
	/*
	 *	Check for halt condition here, as both a trace trap and
	 *	a mem violation is reported as a mem violation.
	 */
	while (thread_should_halt(thread))
		thread_halt_self_with_continuation(0);
	exception_with_continuation(exc_type, exc_code, exc_subcode, 0);
out:
	if (p) {
	    if (CHECK_SIGNALS(p, thread, thread->_uthread)) {
		if (fp_exc)
		    ast_on(cpu_number(), AST_BLOCK);
		else {
		    if (p->p_cursig || issig(0))
			psig();
		    rerun = 1;
		}
	    }
	}
	if (thread_should_halt(thread)) {
	    thread_halt_self_with_continuation(0);
	    goto out;
	}
	if (USERMODE(r->r_sr)) {
		/*
		 *	If trapped from user mode, handle possible
		 *	rescheduling.
		 */
		if (csw_needed(thread, current_processor())) {
			u.u_ru.ru_nivcsw++;
			thread_block();
			if (p && CHECK_SIGNALS(p, thread, thread->_uthread))
			{
				/*
				 * A signal's come it since we blocked,
				 * go back and handle them again.
				 */
				goto out;
			}
		}
	}
	if (u.u_prof.pr_scale) {
	    int	ticks;
	    struct timeval *tv = &u.u_ru.ru_stime;

	    ticks = ((tv->tv_sec - syst.tv_sec) * 1000 +
			(tv->tv_usec - syst.tv_usec) / 1000) / (tick / 1000);
	    if (ticks)
		addupc(r->r_pc, &u.u_prof, ticks);
	}
restore:
	pcb->saved_regs = saved_regs;
	if (p)
	    u.u_ar0 = ar0;
	return (rerun ? exframesize[r->r_format] : 0);
}

#define INIT_VARS \
	r = regs; \
	thread = current_thread(); \
	uthread = thread->_uthread; \
	utask = thread->task->u_address; \
	syscode = r->r_dreg[0]; \
	if (syscode < 0) { \
		callp = &sysent[63]; /* XXX 172 -> 63 */ \
	} \
	else { \
		callp = (syscode >= nsysent) ? &sysent[63] : \
				&sysent[syscode]; \
	}

void
unix_syscall(regs)	/* plan 636 (D024, D144): NeXTMach next/trap.c:851-1065, body from the original bytes 0x409a044 */
	struct regs *regs;
{
	struct regs *r;
	caddr_t params;
	struct sysent *callp;
	int	error = 0;
	struct uthread	*uthread;
	struct utask	*utask;
	struct proc *p;
	int		s;
	thread_t	thread;
	int		opc;
	struct timeval syst;
	int		syscode;

	INIT_VARS;
	p = utask->uu_procp;
	if (p == (struct proc *)0)
	    exception(EXC_SOFTWARE, EXC_UNIX_BAD_SYSCALL, 0);
	syst = utask->uu_ru.ru_stime;
	uthread->uu_ar0 = &r->r_dreg[0];

	thread->pcb->saved_regs = r;
	uthread->uu_error = 0;

	params = (caddr_t)&r->r_dreg[1];
	if (callp == sysent) {		/* indir */
		syscode = r->r_dreg[1];
		params = (caddr_t)&r->r_dreg[2];
		if (syscode < 0) {
			callp = &sysent[63];
		}
		else {
			callp = (syscode >= nsysent) ? &sysent[63] :
					&sysent[syscode];
		}
	}

	if (callp->sy_narg > 0)
		bcopy(params,
		      (caddr_t)uthread->uu_arg, callp->sy_narg*sizeof(int));
	uthread->uu_r.r_val1 = 0;
	if (setjmp(&uthread->uu_qsave)) {
		INIT_VARS;
		if (uthread->uu_error == 0 && uthread->uu_eosys != RESTARTSYS)
			error = EINTR;
	} else {
		uthread->uu_eosys = NORMALRETURN;
		uthread->uu_rpswhich = 0;	/* CS_RPAUSE */
		uthread->uu_rpsfs = 0;		/* CS_RPAUSE */
		(*(callp->sy_call))();
		error = uthread->uu_error;
	}

	unix_syscall_return(error);
}

void
unix_syscall_return(	/* plan 636 (D024, D144): i386 frame, body from the original bytes 0x409a216 */
    int				error
)
{
    thread_t			thread = current_thread();
    struct regs			*regs = USER_REGS(thread);
    struct uthread		*uthread = thread->_uthread;

/* BEGIN CS_RPAUSE */
    if (error) switch (error) {

    case ENOSPC:
	if (fspause(0))
	    uthread->uu_eosys = RESTARTSYS;
	error = uthread->uu_error;	/* can change in fspause */
	break;

    case EAGAIN:
    case ENOMEM:
    case ENFILE:
	break;
    }
/* END CS_RPAUSE */

    if (uthread->uu_eosys == NORMALRETURN) {
	if (error) {
	    regs->r_dreg[0] = error;
	    regs->r_sr |= SR_C;		/* carry bit */
	} else {
	    regs->r_dreg[0] = uthread->uu_r.r_val1;
	    regs->r_dreg[1] = uthread->uu_r.r_val2;
	    regs->r_sr &= ~SR_C;
	}
    }
    else if (uthread->uu_eosys == RESTARTSYS)
	regs->r_pc -= 2;

    uthread->uu_error = error;

    if (thread->pcb->pcb_flags & TRACE_PENDING)
	do_trace(regs);

    check_for_ast(regs);

    _return_with_state(regs);
    /* NOTREACHED */
}

void
do_trace(	/* plan 636 (D024, D144): from the original bytes 0x409a2dc */
    struct regs		*regs
)
{
    regs->r_sr &= ~(SR_TSINGLE|SR_TFLOW);
    exception_with_continuation(EXC_BREAKPOINT, 0, 0, 0);
}

void
check_for_ast(	/* plan 636 (D024, D144): i386 frame, body from the original bytes 0x409a2fe */
    struct regs		*regs
)
{
    thread_t			thread = current_thread();
    struct proc			*p = u.u_procp;
    struct regs			*saved_regs = thread->pcb->saved_regs;

    thread->pcb->saved_regs = regs;

    while (TRUE) {
	ast_t			reasons;
	int			mycpu = cpu_number();
	int			s;

	s = splhigh();
	reasons = ast_needed(mycpu);
	splx(s);

	if (p) {
	    if ((p->p_flag & SOWEUPC) && u.u_prof.pr_scale) {
		addupc(regs->r_pc, &u.u_prof, 1);
		p->p_flag &= ~SOWEUPC;
	    }

	    ast_off(mycpu, AST_UNIX);

	    u.u_ar0 = (int *)regs;

	    if (CHECK_SIGNALS(p, thread, thread->_uthread)) {
		if (p->p_cursig || issig(0))
		    psig();
	    }
	}

	s = splhigh();
	ast_off(mycpu, reasons);
	splx(s);

	if (thread_should_halt(thread))
	    thread_halt_self();
	else
	if ((reasons & AST_BLOCK) ||
		csw_needed(thread, current_processor())) {
	    u.u_ru.ru_nivcsw++;
	    thread_block();
	}
	else
	    break;
    }

    thread->pcb->saved_regs = saved_regs;
}

traceback (fp)	/* plan 636 (D024, D144): NeXTMach next/trap.c:1113-1143, body from the original bytes 0x409a4aa */
register struct frame *fp;
{
	struct frame *stackbot, *stacktop;

	if (traceback_recursive) {
		printf ("traceback: recursive call!\n");
		longjmp (&traceback_jb[0]);
	} else
		traceback_recursive = 1;

	printf ("traceback: fp 0x%x\n", fp);
	stackbot = (struct frame *)interrupt_stack[cpu_number()];
	stacktop = (struct frame *)((char *)stackbot + INTSTACK_SIZE);
	while ( ((int)fp & 1) == 0
		&& (  (fp >= stackbot
		      && fp <= stacktop)
		   || (fp >= (struct frame *)VM_MIN_KERNEL_ADDRESS
		      && fp <= (struct frame *)VM_MAX_KERNEL_ADDRESS))
	) {
		printf ("called from pc 0x%08x fp 0x%08x 4-args"
		    " %08x %08x %08x %08x\n", fp->f_pc, fp->f_fp,
		    (&fp->f_arg)[0], (&fp->f_arg)[1], (&fp->f_arg)[2],
		    (&fp->f_arg)[3]);
		if (fp == fp->f_fp) {
			printf ("LOOPING fp\n");
			break;
		}
		fp = fp->f_fp;
	}
	printf ("last fp 0x%x\n", fp);
	traceback_recursive = 0;
}

int
do_writeback (r)	/* plan 636 (D024, D144): NeXTMach next/trap.c:1152-1258, body from the original bytes 0x409a574 */
	struct regs *r;
{
	struct excp_access *e = (struct excp_access*) (r + 1);
	u_int d;
	int result = 0, rv;

	if (e->e_wb1s.wbs_v && e->e_wb1s.wbs_tt == TT_NORM) {
		d = e->e_wb1d_pd0;
		switch (e->e_wb1s.wbs_size) {

		case SIZE_BYTE:
			switch (e->e_wb1a & 0x3) {
			case 0:  d = d >> 24;  break;
			case 1:  d = d >> 16;  break;
			case 2:  d = d >> 8;  break;
			case 3:  d = d;  break;
			}
			asm ("nop");	/* flush pipeline */
			result = move_space (e->e_wb1a, e->e_wb1s.wbs_tm, SIZE_BYTE, d, r);
			break;

		case SIZE_WORD:
			switch (e->e_wb1a & 0x3) {
			case 0:  d = d >> 16;  break;
			case 1:  d = d >> 8;  break;
			case 2:  d = d;  break;
			case 3:  d = (d << 8) | (d >> 24);  break;
			}
			asm ("nop");	/* flush pipeline */
			result = move_space (e->e_wb1a, e->e_wb1s.wbs_tm, SIZE_WORD, d, r);
			break;

		case SIZE_LONG:
			switch (e->e_wb1a & 0x3) {
			case 0:  d = d;  break;
			case 1:  d = (d << 8) | (d >> 24);  break;
			case 2:  d = (d << 16) | (d >> 16);  break;
			case 3:  d = (d << 24) | (d >> 8);  break;
			}
			asm ("nop");	/* flush pipeline */
			result = move_space (e->e_wb1a, e->e_wb1s.wbs_tm, SIZE_LONG, d, r);
			break;
		}
	}

	/* writeback data #2 */
	if (e->e_wb2s.wbs_v && e->e_wb2s.wbs_tt == TT_NORM) {
		asm ("nop");	/* flush pipeline */
		rv = move_space (e->e_wb2a, e->e_wb2s.wbs_tm,
			e->e_wb2s.wbs_size, e->e_wb2d, r);
		if (result == 0)
			result = rv;
	}

	/* writeback data #3 */
	if (e->e_wb3s.wbs_v && e->e_wb3s.wbs_tt == TT_NORM) {
		asm ("nop");	/* flush pipeline */
		rv = move_space (e->e_wb3a, e->e_wb3s.wbs_tm,
			e->e_wb3s.wbs_size, e->e_wb3d, r);
		if (result == 0)
			result = rv;
	}
	return (result);
}

int
move_space(	/* plan 636 (D024, D144): from the original bytes 0x409a6fa */
    vm_offset_t		addr,
    int			fc,
    int			size,
    int			data,
    struct regs		*regs
)
{
    int				pc = regs->r_pc;
    thread_t			thread = current_thread();
    struct proc			*p = u.u_procp;
    int				*ar0;
    struct regs			*saved_regs;
    int				result;
    int				_exception, code, subcode;

    if (p) {
	ar0 = u.u_ar0;
	u.u_ar0 = (int *)regs;
    }
    saved_regs = thread->pcb->saved_regs;
    thread->pcb->saved_regs = regs;

    while (result = _move_space(addr, fc, size, data, &_exception, &code, &subcode)) {
	if (fc & ~3)
	    break;
	exception_from_kernel(_exception, code, subcode);
	if (thread_should_halt(current_thread()) || pc != regs->r_pc ||
		(p && CHECK_SIGNALS(p, thread, thread->_uthread)))
	    break;
    }

    thread->pcb->saved_regs = saved_regs;
    if (p)
	u.u_ar0 = ar0;

    return (result);
}

void
bmap_parity_error(	/* plan 636 (D024, D144): from the original bytes 0x409a7ea */
    int			addr
)
{
    int			offset, bank, socket, membase;

    bmap_chip->bm_paren = 1;
    membase = slot_id;
    membase += 0x04000000;
    offset = addr - membase;
    bank = offset / (((dma_chip == 0x139) ? ((machine_type == 3) ? 0x2000000 : 0x4000000) : 0x8000000) / num_regions);
    if (machine_type == 3 && bank)
	socket = 2;
    else
	socket = 4;
    printf("parity error at address 0x%x, SIMM memory sockets %d%s%d\n",
	addr, socket, (machine_type == 3) ? " and " : "-",
	(machine_type == 3) ? socket + 1 : socket + 3);
    panic("parity error");
}
