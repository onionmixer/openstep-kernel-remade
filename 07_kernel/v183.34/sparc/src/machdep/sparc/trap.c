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

/* Modified 2026-12-18: see 07_kernel/MODIFICATIONS.md */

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
 * trap.c -- SPARC trap, system call and Mach trap handling, register and
 * stack printing, unaligned access and integer multiply/divide simulation
 * (OPENSTEP 4.2 SPARC kernel): text [0xf00a7620, 0xf00aa288), __data
 * [0xf011b360, 0xf011bff8).
 *
 * Reconstructed for this project (D024, D237; plans 1010-1018; D349-D356):
 * the bodies are written to the original SPARC bytes.  The notices above
 * are kept because some parts have the text of these files:
 *	check_for_ast() and the T_AST loop and signal checks of
 *	user_trap(): Darwin 0.1 machdep/i386/trap.c check_for_ast();
 *	machcall(), trap number check and table lookup: the same file,
 *	mach_kernel_trap();
 *	syscall(), the setjmp part, unix_syscall_return(), the error switch
 *	and the NORMALRETURN arm, and the profiling ticks and csw_needed
 *	parts of user_trap() and machcall(): NeXTMach mk-108.1 next/trap.c
 *	trap() and unix_syscall().
 * For the other functions no common run of lines with these files was
 * found.
 *
 * The sccsid string and the file name are from the original data.  The
 * bytes do not decide whether the original was one file or two (the part
 * from fix_addr() on also matches as a file of its own), nor the text of
 * simulate_unimp() and fix_addr() around x, where several forms give the
 * same code (plan 1016).  spl7/splaudio and spln/splx have the same
 * addresses, so the bytes do not choose these names.  The structure,
 * field, macro and variable names and the names of the three static
 * functions are provisional.
 */

#import <mach/mach_types.h>
#import <sys/param.h>
#import <sys/systm.h>
#import <sys/user.h>
#import <sys/proc.h>
#import <sys/errno.h>
#import <sys/msgbuf.h>
#import <kern/thread.h>
#import <kern/task.h>
#import <kern/sched.h>
#import <kern/sched_prim.h>
#import <kern/ast.h>
#import <kern/processor.h>
#import <kern/syscall_sw.h>
#import <mach/exception.h>
#import <vm/vm_map.h>
#import <vm/vm_kern.h>
#import <vm/vm_fault.h>
#import <machine/reg.h>
#import <machine/psl.h>
#import <machine/spl.h>

/*
 * Trap types (provisional names; values from the bytes).
 */
#define	T_TEXT_FAULT	0x01
#define	T_UNIMP_INSTR	0x02
#define	T_PRIV_INSTR	0x03
#define	T_WIN_OVERFLOW	0x05
#define	T_ALIGNMENT	0x07
#define	T_FP_EXCEPTION	0x08
#define	T_DATA_FAULT	0x09
#define	T_TAG_OVERFLOW	0x0a
#define	T_TEXT_ERROR	0x21
#define	T_DATA_ERROR	0x29
#define	T_DIV0		0x2a
#define	T_DATA_STORE	0x2b
#define	T_SOFTWARE_TRAP	0x80
#define	T_BREAKPOINT	0x81
#define	T_ZERODIV	0x82
#define	T_FLUSHW	0x83
#define	T_SW_87		0x87
#define	T_KADB_BREAK	0x88
#define	T_SPURIOUS	0x110
#define	T_AST		0x400
#define	USER		0x10000

#define	S_OTHER		0		/* rw values (provisional) */
#define	S_WRITE		2

#define	X_FAULT_TYPE(fsr)	(((fsr) >> 2) & 7)	/* provisional */
#define	FT_INVALID	1
#define	FT_PROT		2
#define	FT_PRIV		3
#define	FT_TRANS	4

#define	SIMU_ILLEGAL	0		/* simulate_unimp/do_unaligned results */
#define	SIMU_SUCCESS	1
#define	SIMU_FAULT	(-1)
#define	SIMU_DZERO	(-2)

#define	P1011_DEBUG	0		/* debugging output compiled but never run */

/*
 * The pcb words used here (bytes; machdep/sparc/thread.h keeps its plan 810
 * placeholder pcb).
 */
struct p1011_pcb {
	int		pcb_p1011_w0[4];	/* +0 */
	struct rwindow	pcb_wbuf[8];		/* +16: user windows not yet on the user stack */
	char		*pcb_spbuf[8];		/* +528: their stack pointers */
	int		pcb_wbcnt;		/* +560: their number */
	int		pcb_p1011_w564[24];	/* +564 */
	int		pcb_p1011_flags;	/* +660 */
};

#define	P1011_PCB(thread)	((struct p1011_pcb *)(thread)->pcb)

/*
 * A register window save area on the stack (bytes).
 */
struct p1011_frame {
	int			fr_local[8];	/* +0 */
	int			fr_arg[6];	/* +32 */
	struct p1011_frame	*fr_savfp;	/* +56 */
	int			fr_savpc;	/* +60 */
};

extern int	cpuid;
extern int	cpu;
extern int	small_4m;

extern int	printf();
extern void	mmu_print_sfsr();
extern int	vac_parity_chk_dis();
extern void	pmap_getpte();
extern void	log_mem_err();
extern void	syncfpu();
extern void	module_wkaround();
extern int	ebe_handler();
extern void	flush_user_windows();
extern void	flush_user_windows_to_stack();
extern void	flush_windows();
extern int	copyout();
extern int	copyin();
extern void	addupc();
extern int	issig();
extern void	psig();
extern void	exception();
extern int	setjmp();
extern void	longjmp();
extern void	kdp_raise_exception();
extern int	kern_invalid();
extern void	vac_flush();
extern void	us_spin();
extern int	mmu_getctx();
extern int	fuword();
extern int	fubyte();
extern int	suword();
extern void	_fp_read_pfreg();
extern void	_fp_write_pfreg();
extern int	_ip_umul(), _ip_mul(), _ip_udiv(), _ip_div();
extern int	_ip_umulcc(), _ip_mulcc(), _ip_udivcc(), _ip_divcc();

extern void	badtrap();
extern void	showregs();
extern void	traceback();
extern int	do_unaligned();
extern int	simulate_unimp();
extern void	unix_syscall_return();

extern char	*trap_type[];
extern int	tudebug, tudebugbpt, tudebugfpe, aligndebug, alignfaults;
extern int	log_user_alignment_traps, fix_user_alignment;

static char sccsid[] = "@(#)trap.c 2.69 93/06/30";

char	*trap_type[] = {
	"Zero",				/* 0x00 */
	"Instruction access exception",	/* 0x01 */
	"Illegal instruction",		/* 0x02 */
	"Privileged instruction",	/* 0x03 */
	"Floating point unit disabled",	/* 0x04 */
	"Window overflow",		/* 0x05 */
	"Window underflow",		/* 0x06 */
	"Memory address alignment",	/* 0x07 */
	"Floating point exception",	/* 0x08 */
	"Data access exception",	/* 0x09 */
	"Tag overflow",			/* 0x0a */
	"Trap 0x0B",			/* 0x0b */
	"Trap 0x0C",			/* 0x0c */
	"Trap 0x0D",			/* 0x0d */
	"Trap 0x0E",			/* 0x0e */
	"Trap 0x0F",			/* 0x0f */
	"Spurious interrupt",		/* 0x10 */
	"Interrupt level 1",		/* 0x11 */
	"Interrupt level 2",		/* 0x12 */
	"Interrupt level 3",		/* 0x13 */
	"Interrupt level 4",		/* 0x14 */
	"Interrupt level 5",		/* 0x15 */
	"Interrupt level 6",		/* 0x16 */
	"Interrupt level 7",		/* 0x17 */
	"Interrupt level 8",		/* 0x18 */
	"Interrupt level 9",		/* 0x19 */
	"Interrupt level A",		/* 0x1a */
	"Interrupt level B",		/* 0x1b */
	"Interrupt level C",		/* 0x1c */
	"Interrupt level D",		/* 0x1d */
	"Interrupt level E",		/* 0x1e */
	"Interrupt level F",		/* 0x1f */
	"Trap 0x20",			/* 0x20 */
	"Instruction access error",	/* 0x21 */
	"Trap 0x22",			/* 0x22 */
	"Trap 0x23",			/* 0x23 */
	"Coprocessor unit disabled",	/* 0x24 */
	"Unimplemented flush",		/* 0x25 */
	"Trap 0x26",			/* 0x26 */
	"Trap 0x27",			/* 0x27 */
	"Coprocessor exception",	/* 0x28 */
	"Data access error",		/* 0x29 */
	"Divide by zero",		/* 0x2a */
	"Data store error",		/* 0x2b */
};

int	tudebug = 0;
int	tudebugbpt = 0;
int	tudebugfpe = 0;
int	aligndebug = 0;
int	alignfaults = 0;
int	log_user_alignment_traps = 0;
int	fix_user_alignment = 0;
int	beval = 4;

/*
 * An unexpected trap: print what is known and panic.
 */
void
badtrap(type, rp, addr, mmu_fsr, rw)
	unsigned		type;
	register struct regs	*rp;
	caddr_t			addr;
	u_int			mmu_fsr;
	int			rw;
{
	(void) spl7();
	printf("BAD TRAP: cpu=%d type=%x rp=%x addr=%x mmu_fsr=%x rw=%x\n",
	    cpuid, type, rp, addr, mmu_fsr, rw);
	mmu_print_sfsr(mmu_fsr);
	printf("regs at %x:\n", rp);
	printf("\tpsr=%x pc=%x npc=%x\n", rp->r_psr, rp->r_pc, rp->r_npc);
	printf("\ty: %x g1: %x g2: %x g3: %x\n", rp->r_y, rp->r_g1, rp->r_g2, rp->r_g3);
	printf("\tg4: %x g5: %x g6: %x g7: %x\n", rp->r_g4, rp->r_g5, rp->r_g6, rp->r_g7);
	printf("\to0: %x o1: %x o2: %x o3: %x\n", rp->r_o0, rp->r_o1, rp->r_o2, rp->r_o3);
	printf("\to4: %x o5: %x sp: %x ra: %x\n", rp->r_o4, rp->r_o5, rp->r_sp, rp->r_o7);
	if (current_thread())
		showregs(type, rp, addr, mmu_fsr, rw);
	traceback((caddr_t)rp->r_sp);
	if (type < 44)
		panic(trap_type[type]);
	panic("trap");
}

int
get_faulttype(type, rp, addr, mmu_fsr, rw)
	unsigned		type;
	register struct regs	*rp;
	caddr_t			addr;
	u_int			mmu_fsr;
	int			rw;
{
	switch (X_FAULT_TYPE(mmu_fsr)) {

	default:
	case FT_TRANS:
	case 5:
	case 6:
		printf("Unexpected trap %d fault %x\n", type, X_FAULT_TYPE(mmu_fsr));
		badtrap(type, rp, addr, mmu_fsr, rw);
		/* FALLTHROUGH */

	case FT_INVALID:
		if (P1011_DEBUG)
			printf("FT_INV\n");
		return (0);

	case FT_PROT:
	case FT_PRIV:
		if (P1011_DEBUG)
			printf("FT_PROT\n");
		return (1);
	}
}

void
check_fsr(type, rp, addr, mmu_fsr, rw)
	unsigned		type;
	register struct regs	*rp;
	caddr_t			addr;
	u_int			mmu_fsr;
	int			rw;
{
	u_int	pte;

	if ((mmu_fsr & 0x3c00) && (mmu_fsr & 0x3000)) {
		(void) spl7();
		if (vac_parity_chk_dis(mmu_fsr, 0))
			printf("module parity error:\n");
		else
			printf("fatal system fault:\n");
		pmap_getpte(current_thread()->task->map->pmap, addr, &pte);
		if ((pte & 3) == 2)
			log_mem_err(mmu_fsr, 0, ((pte >> 8) << 12) | ((u_int)addr & 0xfff), 1);
		else
			printf("addr %x is not valid\n", addr);
		printf("Control Registers:\n");
		printf("\tsfsr = 0x%x, %s fault ", mmu_fsr, (rw == S_WRITE) ? "write" : "read");
		printf("at vaddr 0x%x\n", addr);
		panic("memory error");
	}
}

/*
 * A trap from user mode.
 */
void
user_trap(type, rp, addr, mmu_fsr, rw)
	register unsigned	type;
	register struct regs	*rp;
	caddr_t			addr;
	register u_int		mmu_fsr;
	register int		rw;
{
	register thread_t	thread = current_thread();
	register struct proc	*p = u.u_procp;
	struct timeval		syst;
	register int		exc;
	register int		code = 0;
	int			subcode = 0;
	register int		sig = 0;
	register int		rv;
	register int		j;
	int			fault_type;
	register int		save_error;

	if (p)
		syst = u.u_ru.ru_stime;
	syncfpu(rp);

	switch (type) {

	default:
		if (tudebug)
			showregs(type, rp, (caddr_t)0, 0, S_OTHER);
		if ((type & ~USER) > 127 || (type & 32)) {
			code = type & ~USER;
			if (code > 127)
				exc = EXC_SOFTWARE;
			else
				exc = EXC_BAD_INSTRUCTION;
			subcode = rp->r_pc;
			break;
		}
		badtrap(type, rp, addr, mmu_fsr, rw);
		/* FALLTHROUGH */

	case T_DATA_STORE | USER:
		if (P1011_DEBUG)
			printf("T_DATA_STORE mmu_fsr %x ", mmu_fsr);
		if (!small_4m)
			check_fsr(type, rp, addr, mmu_fsr, rw);
		badtrap(type, rp, addr, mmu_fsr, rw);
		/* FALLTHROUGH */

	case T_DATA_FAULT | USER:
	case T_DATA_ERROR | USER:
		module_wkaround(&addr, rp, rw, mmu_fsr);
		/* FALLTHROUGH */

	case T_TEXT_FAULT | USER:
	case T_TEXT_ERROR | USER:
		if (cpu == 128 && ((mmu_fsr >> 10) & 0xff)) {
			if (ebe_handler(0, mmu_fsr, addr, type, rp) != -1)
				return;
		}
		if ((mmu_fsr & 1) && X_FAULT_TYPE(mmu_fsr) == FT_TRANS) {
			printf("cpu %d: Multiple faults occurred\n", cpuid);
			printf("\t first fault %s at pc %x \n", cpuid,
			    (type == (T_DATA_FAULT | USER)) ? "User Data " : "User text ");
			printf("\t second fault: translation error ");
			printf("at addr %x\n", addr);
		}
		if ((mmu_fsr & 0xc00) && !(mmu_fsr & 0x1000)) {
			exc = EXC_BAD_ACCESS;
			code = 777;
			subcode = (int)addr;
			break;
		}
		if (P1011_DEBUG) {
			printf("T_DATA_FAULT | USER mmu_fsr %x ", mmu_fsr);
			printf("X_FAULT_TYPE %x\n", X_FAULT_TYPE(mmu_fsr));
		}
		if (!small_4m)
			check_fsr(type, rp, addr, mmu_fsr, rw);
		fault_type = get_faulttype(type, rp, addr, mmu_fsr, rw);
		if (P1011_DEBUG) {
			char	*s;

			if (rw == 1)
				s = "read";
			else if (rw == S_WRITE)
				s = "write";
			else if (rw == 3)
				s = "exec";
			else
				s = "";
			printf("user %s fault:  addr=0x%x mmu_fsr=0x%x\n", s, addr, mmu_fsr);
		}
		save_error = u.u_error;
		u.u_error = 0;
		if (P1011_DEBUG) {
			printf("Calling pagefault: ");
			printf("addr %x rw %x fault_type %x\n", addr, rw, fault_type);
		}
		rv = vm_fault(thread->task->map, trunc_page(addr),
		    (rw == S_WRITE) ? VM_PROT_READ|VM_PROT_WRITE : VM_PROT_READ,
		    FALSE, 0);
		u.u_error = save_error;
		if (rv == KERN_SUCCESS)
			return;
		if (tudebug)
			showregs(type, rp, addr, mmu_fsr, rw);
		exc = EXC_BAD_ACCESS;
		code = rv;
		subcode = (int)addr;
		break;

	case T_ALIGNMENT | USER:
		if (tudebug)
			showregs(type, rp, (caddr_t)0, 0, S_OTHER);
		alignfaults++;
		if ((P1011_PCB(thread)->pcb_p1011_flags & 2) || fix_user_alignment) {
			if (log_user_alignment_traps) {
				register struct utask	*utask = u.utask;

				printf("user_trap(): corrected user alignment fault!\n");
				printf(" program \"%s\", pid %d pc 0x%x\n",
				    utask ? utask->uu_comm : "Unknown",
				    (utask && utask->uu_procp) ? utask->uu_procp->p_pid : -1,
				    rp->r_pc);
			}
			if (do_unaligned(rp, 1, (int *)0) == SIMU_SUCCESS) {
				rp->r_pc = rp->r_npc;
				rp->r_npc += 4;
				return;
			}
		}
		exc = EXC_BAD_ACCESS;
		code = 772;
		(void) do_unaligned(rp, 0, &subcode);
		break;

	case T_PRIV_INSTR | USER:
		if (tudebug)
			showregs(type, rp, (caddr_t)0, 0, S_OTHER);
		exc = EXC_BAD_INSTRUCTION;
		subcode = rp->r_pc;
		code = 3;
		break;

	case T_UNIMP_INSTR | USER:
		if (tudebug)
			showregs(type, rp, (caddr_t)0, 0, S_OTHER);
		switch (simulate_unimp(rp)) {

		case SIMU_SUCCESS:
			rp->r_pc = rp->r_npc;
			rp->r_npc += 4;
			return;

		case SIMU_DZERO:
			code = 0x606;
			break;

		case SIMU_FAULT:
			code = 0x502;
			break;

		case SIMU_ILLEGAL:
		default:
			code = 0x502;
			break;
		}
		subcode = rp->r_pc;
		exc = EXC_BAD_INSTRUCTION;
		break;

	case T_DIV0 | USER:
	case T_ZERODIV | USER:
		if (tudebug && tudebugfpe)
			showregs(type, rp, (caddr_t)0, 0, S_OTHER);
		exc = EXC_ARITHMETIC;
		code = 0x606;
		rp->r_pc = rp->r_npc;
		rp->r_npc += 4;
		subcode = rp->r_pc;
		break;

	case T_SW_87 | USER:
		if (tudebug && tudebugfpe)
			showregs(type, rp, (caddr_t)0, 0, S_OTHER);
		exc = EXC_ARITHMETIC;
		code = 0x604;
		rp->r_pc = rp->r_npc;
		rp->r_npc += 4;
		subcode = rp->r_pc;
		break;

	case T_FP_EXCEPTION | USER:
		if (tudebug && tudebugfpe)
			showregs(type, rp, addr, 0, S_OTHER);
		exc = EXC_ARITHMETIC;
		subcode = (int)addr;
		code = 8;
		break;

	case T_BREAKPOINT | USER:
		if (tudebug && tudebugbpt)
			showregs(type, rp, (caddr_t)0, 0, S_OTHER);
		exc = EXC_BREAKPOINT;
		code = 129;
		break;

	case T_TAG_OVERFLOW | USER:
		if (tudebug)
			showregs(type, rp, (caddr_t)0, 0, S_OTHER);
		exc = EXC_ARITHMETIC;
		subcode = rp->r_pc;
		code = 10;
		break;

	case T_WIN_OVERFLOW | USER:
		flush_user_windows();
		for (j = 0; j < P1011_PCB(thread)->pcb_wbcnt; j++) {
			register char	*sp = P1011_PCB(thread)->pcb_spbuf[j];

			if ((int)sp & 7) {
				exc = EXC_BAD_INSTRUCTION;
				code = 0x501;
				subcode = rp->r_pc;
				sig = 4;
				break;
			}
			if (copyout((caddr_t)&P1011_PCB(thread)->pcb_wbuf[j], sp,
			    sizeof (struct rwindow))) {
				exc = EXC_BAD_INSTRUCTION;
				code = 0x501;
				subcode = rp->r_pc;
				sig = 4;
				break;
			}
		}
		if (sig == 0) {
			P1011_PCB(thread)->pcb_wbcnt = 0;
			return;
		}
		if (tudebug)
			showregs(type, rp, (caddr_t)0, 0, S_OTHER);
		break;

	case T_AST | USER:
		while (TRUE) {
			ast_t	reasons;
			int	mycpu = cpu_number();

			reasons = ast_needed(mycpu);
			if (p) {
				if ((p->p_flag & SOWEUPC) && u.u_prof.pr_scale) {
					addupc(rp->r_pc, &u.u_prof, 1);
					p->p_flag &= ~SOWEUPC;
				}
				ast_off(mycpu, AST_UNIX);
				if (CHECK_SIGNALS(p, thread, thread->_uthread)) {
					if (p->p_cursig || issig(0))
						psig();
				}
			}
			ast_off(mycpu, reasons);
			if (thread_should_halt(thread))
				thread_halt_self();
			else if ((reasons & AST_BLOCK) ||
			    csw_needed(thread, current_processor())) {
				u.u_ru.ru_nivcsw++;
				thread_block_with_continuation(thread_exception_return);
			} else
				break;
		}
		break;
	}

	if (exc)
		exception(exc, code, subcode);
out:
	if (p) {
		if (CHECK_SIGNALS(p, thread, thread->_uthread)) {
			if (p->p_cursig || issig(0))
				psig();
		}
	}
	if (thread_should_halt(thread)) {
		thread_halt_self();
		goto out;
	}
	if (p && u.u_prof.pr_scale) {
		int		ticks;
		struct timeval	*tv = &u.u_ru.ru_stime;

		ticks = ((tv->tv_sec - syst.tv_sec) * 1000 +
		    (tv->tv_usec - syst.tv_usec) / 1000) / (tick / 1000);
		if (ticks)
			addupc(rp->r_pc, &u.u_prof, ticks);
	}
	if (csw_needed(thread, current_processor())) {
		u.u_ru.ru_nivcsw++;
		thread_block_with_continuation(thread_exception_return);
	}
}

/*
 * A trap from kernel mode.
 */
void
kernel_trap(type, rp, addr, mmu_fsr, rw)
	register unsigned	type;
	register struct regs	*rp;
	caddr_t			addr;
	register u_int		mmu_fsr;
	register int		rw;
{
	register thread_t	thread = current_thread();
	struct timeval		syst;
	register int		exc, code, subcode;
	register int		rv;
	register int		save_error;

	if (thread == THREAD_NULL) {
		printf("kernel_trap() called with current_thread() == 0\n");
		badtrap(type, rp, addr, mmu_fsr, rw);
	}
	if (u.u_procp)
		syst = u.u_ru.ru_stime;

	switch (type) {

	default:
		badtrap(type, rp, addr, mmu_fsr, rw);
		/* FALLTHROUGH */

	case T_UNIMP_INSTR:
		exc = EXC_BAD_INSTRUCTION;
		subcode = rp->r_pc;
		code = 2;
		break;

	case T_ALIGNMENT:
		exc = EXC_BAD_ACCESS;
		subcode = rp->r_pc;
		code = 772;
		break;

	case T_DATA_STORE:
		if (P1011_DEBUG)
			printf("T_DATA_STORE mmu_fsr %x ", mmu_fsr);
		if (!small_4m)
			check_fsr(type, rp, addr, mmu_fsr, rw);
		exc = EXC_BAD_ACCESS;
		subcode = (int)addr;
		code = 774;
		break;

	case T_TEXT_FAULT:
	case T_TEXT_ERROR:
		if (!small_4m)
			check_fsr(type, rp, addr, mmu_fsr, rw);
		if (cpu == 128 && ((mmu_fsr >> 10) & 0xff)) {
			if (ebe_handler(0, mmu_fsr, addr, type, rp) != -1)
				return;
		}
		exc = EXC_BAD_ACCESS;
		subcode = (int)addr;
		code = 769;
		break;

	case T_DATA_FAULT:
	case T_DATA_ERROR:
		if (cpu == 128 && ((mmu_fsr >> 10) & 0xff)) {
			if (ebe_handler(0, mmu_fsr, addr, type, rp) != -1)
				return;
		}
		module_wkaround(&addr, rp, rw, mmu_fsr);
		if (!small_4m)
			check_fsr(type, rp, addr, mmu_fsr, rw);
		(void) get_faulttype(type, rp, addr, mmu_fsr, rw);
		if (thread) {
			save_error = u.u_error;
			u.u_error = 0;
		}
		if (P1011_DEBUG)
			printf("Setting user bit\n");
		if ((vm_offset_t)addr >= 0xf0000000)
			rv = vm_fault(kernel_map, trunc_page(addr),
			    (rw == S_WRITE) ? VM_PROT_READ|VM_PROT_WRITE : VM_PROT_READ,
			    FALSE, 0);
		else
			rv = vm_fault(thread->task->map, trunc_page(addr),
			    (rw == S_WRITE) ? VM_PROT_READ|VM_PROT_WRITE : VM_PROT_READ,
			    FALSE, 0);
		if (thread)
			u.u_error = save_error;
		if (rv == KERN_SUCCESS)
			return;
		if (thread->recover) {
			vm_offset_t	recover = thread->recover;

			thread->recover = 0;
			longjmp((label_t *)recover);
		}
		exc = EXC_BAD_ACCESS;
		subcode = (int)addr;
		code = rv;
		break;

	case T_FP_EXCEPTION:
		if (tudebug && tudebugfpe)
			showregs(type, rp, addr, 0, S_OTHER);
		exc = EXC_ARITHMETIC;
		subcode = (int)addr;
		code = 8;
		break;

	case T_BREAKPOINT:
		exc = EXC_BREAKPOINT;
		subcode = rp->r_pc;
		code = 129;
		break;

	case T_KADB_BREAK:
		subcode = rp->r_pc;
		exc = EXC_BREAKPOINT;
		code = 129;
		rp->r_pc = rp->r_npc;
		rp->r_npc += 4;
		break;
	}
	kdp_raise_exception(exc, code, subcode, rp);
}

void
trap(type, rp, addr, mmu_fsr, rw)
	unsigned		type;
	register struct regs	*rp;
	caddr_t			addr;
	u_int			mmu_fsr;
	int			rw;
{
	if (USERMODE(rp->r_psr)) {
		u.u_ar0 = (int *)rp;
		user_trap(type | USER, rp, addr, mmu_fsr, rw);
	} else
		kernel_trap(type, rp, addr, mmu_fsr, rw);
}

/*
 * A BSD system call.
 */
void
syscall(rp)
	register struct regs	*rp;
{
	struct uthread		*uthread;
	int			error;
	struct proc		*p;
	unsigned		code;
	struct sysent		*callp;
	thread_t		thread;
	struct timeval		syst;

	thread = current_thread();
	if (!USERMODE(rp->r_psr))
		panic("syscall");
	uthread = thread->_uthread;
	code = rp->r_g1;
	p = u.u_procp;
	if (p)
		syst = u.u_ru.ru_stime;
	if (p == (struct proc *)0) {
		exception(EXC_SOFTWARE, 0x700, 0);
		return;
	}
	syncfpu(rp);
	uthread->uu_ar0 = (int *)rp;
	if (code >= nsysent)
		callp = &sysent[63];
	else
		callp = &sysent[code];
	u.u_error = 0;
	error = 0;
	if (callp->sy_narg > 6) {
		uthread->uu_arg[0] = rp->r_o0;
		uthread->uu_arg[1] = rp->r_o1;
		uthread->uu_arg[2] = rp->r_o2;
		uthread->uu_arg[3] = rp->r_o3;
		uthread->uu_arg[4] = rp->r_o4;
		uthread->uu_arg[5] = rp->r_o5;
		if (copyin((caddr_t)rp->r_sp + 92, (caddr_t)&uthread->uu_arg[6],
		    (callp->sy_narg - 6) * sizeof (int))) {
			u.u_error = EFAULT;
			unix_syscall_return(error);
		}
		uthread->uu_ap = &uthread->uu_arg[0];
	} else
		uthread->uu_ap = &rp->r_o0;
	uthread->uu_r.r_val1 = 0;
	uthread->uu_r.r_val2 = rp->r_o1;
	if (setjmp(&uthread->uu_qsave)) {
		if (error == 0 && uthread->uu_eosys != RESTARTSYS)
			error = EINTR;
	} else {
		uthread->uu_eosys = NORMALRETURN;
		(*callp->sy_call)(u.u_ap);
		error = uthread->uu_error;
	}
	unix_syscall_return(error);
}

void
unix_syscall_return(error)
	register int		error;
{
	register thread_t	thread = current_thread();
	register struct uthread	*uthread = thread->_uthread;
	register struct regs	*regs = (struct regs *)uthread->uu_ar0;
	register struct proc	*p = u.u_procp;

	if (error) switch (error) {

	case ENOSPC:
		if (fspause(0))
			u.u_eosys = RESTARTSYS;
		break;

	case EFAULT:
		goto err;

	case EAGAIN:
	case ENOMEM:
	case ENFILE:
		break;
	}

	if (uthread->uu_eosys == NORMALRETURN) {
		if (error) {
err:
			regs->r_o0 = error;
			regs->r_psr |= PSR_C;
		} else {
			regs->r_psr &= ~PSR_C;
			regs->r_o0 = u.u_r.r_val1;
			regs->r_o1 = u.u_r.r_val2;
		}
		regs->r_pc = regs->r_npc;
		regs->r_npc += 4;
	}

	while (TRUE) {
		if (CHECK_SIGNALS(p, thread, uthread)) {
			if (p->p_cursig || issig(0))
				psig();
		}
		if (thread_should_halt(thread))
			thread_halt_self();
		else if (csw_needed(thread, current_processor())) {
			u.u_ru.ru_nivcsw++;
			thread_block_with_continuation(thread_exception_return);
		} else
			break;
	}
	thread_exception_return();
}

/*
 * A Mach system call.
 */
void
machcall(rp)
	register struct regs	*rp;
{
	register thread_t	thread = current_thread();
	register struct uthread	*uthread;
	register struct proc	*p;
	register mach_trap_t	*entry;
	register int		trapno, nargs;
	struct timeval		syst;

	if (!USERMODE(rp->r_psr))
		panic("machcall: not user mode");
	uthread = thread->_uthread;
	u.u_ar0 = (int *)rp;
	p = u.u_procp;
	if (p)
		syst = u.u_ru.ru_stime;
	rp->r_pc = rp->r_npc;
	rp->r_npc += 4;
	trapno = -rp->r_g1;
	if (trapno < 0 || trapno >= mach_trap_count) {
		rp->r_o0 = kern_invalid();
		goto out;
	}
	entry = &mach_trap_table[trapno];
	nargs = entry->mach_trap_arg_count;
	if (nargs > 6) {
		if (copyin((caddr_t)rp->r_sp + 92, (caddr_t)&uthread->uu_arg[0],
		    (nargs - 6) * sizeof (int))) {
			u.u_error = EFAULT;
			goto out;
		}
		if (nargs > 7)
			panic("mach_kernel_trap(): nargs = %d!\n", nargs);
		rp->r_o0 = (*entry->mach_trap_function)(rp->r_o0, rp->r_o1, rp->r_o2,
		    rp->r_o3, rp->r_o4, rp->r_o5, uthread->uu_arg[0]);
	} else
		rp->r_o0 = (*entry->mach_trap_function)(rp->r_o0, rp->r_o1, rp->r_o2,
		    rp->r_o3, rp->r_o4, rp->r_o5);
out:
	if (p) {
		if (CHECK_SIGNALS(p, thread, thread->_uthread)) {
			if (p->p_cursig || issig(0))
				psig();
		}
	}
	if (p && u.u_prof.pr_scale) {
		int		ticks;
		struct timeval	*tv = &u.u_ru.ru_stime;

		ticks = ((tv->tv_sec - syst.tv_sec) * 1000 +
		    (tv->tv_usec - syst.tv_usec) / 1000) / (tick / 1000);
		if (ticks)
			addupc(rp->r_pc, &u.u_prof, ticks);
	}
	if (csw_needed(thread, current_processor())) {
		u.u_ru.ru_nivcsw++;
		thread_block_with_continuation(thread_exception_return);
		goto out;
	}
	thread_exception_return();
}

/*
 * The indirect system call.
 */
void
indir()
{
	register unsigned	code;
	register struct sysent	*callp;
	register int		*argp, *ap;
	register int		narg;

	code = u.u_ap[0];
	if (code == 0 || code >= nsysent)
		callp = &sysent[63];
	else
		callp = &sysent[code];
	u.u_error = 0;
	narg = callp->sy_narg;
	if (narg > 5)
		narg = 5;
	for (argp = u.u_arg, ap = &u.u_ap[1]; ap <= &u.u_ap[narg]; )
		*argp++ = *ap++;
	if (callp->sy_narg > 5) {
		if (copyin((caddr_t)((struct regs *)u.u_ar0)->r_sp + 92,
		    (caddr_t)&u.u_arg[5], (callp->sy_narg - 5) * sizeof (int))) {
			u.u_error = EFAULT;
			return;
		}
	}
	u.u_ap = u.u_arg;
	(*callp->sy_call)(u.u_ap);
}

#define	P1011_PAGE(x)	(((u_int)(x) + (page_size - 1)) >> page_shift)

/*
 * Print the stack frames from sp while they stay in the page of sp.
 */
void
traceback(sp)
	caddr_t	sp;
{
	register u_int			tospage;
	register struct p1011_frame	*fp = (struct p1011_frame *)sp;
	static int			done = 0;

	if (panicstr && done++ > 0)
		return;
	if ((int)sp & 7) {
		printf("traceback: misaligned sp = %x\n", sp);
		return;
	}
	flush_windows();
	tospage = P1011_PAGE(sp);
	printf("Begin traceback... sp = %x\n", sp);
	while (P1011_PAGE(fp) == tospage) {
		if (fp == fp->fr_savfp) {
			printf("FP loop at %x", fp);
			break;
		}
		printf("Called from %x, fp=%x, args=%x %x %x %x %x %x\n",
		    fp->fr_savpc, fp->fr_savfp,
		    fp->fr_arg[0], fp->fr_arg[1], fp->fr_arg[2],
		    fp->fr_arg[3], fp->fr_arg[4], fp->fr_arg[5]);
		fp = fp->fr_savfp;
		if (fp == 0)
			break;
	}
	printf("End traceback...\n");
	vac_flush((caddr_t)pmsgbuf, sizeof (struct msgbuf));
	us_spin(2000000);
}

void
tracedump()
{
	label_t	l;

	(void) setjmp(&l);
	traceback((caddr_t)l.val[1]);
}

void
showregs(type, rp, addr, mmu_fsr, rw)
	register unsigned	type;
	register struct regs	*rp;
	caddr_t			addr;
	u_int			mmu_fsr;
	int			rw;
{
	register int	s;
	register int	pid;
	u_int		pte;

	pid = u.u_procp ? u.u_procp->p_pid : -1;
	s = spl7();
	type &= ~USER;
	if (pid == -1)
		printf("(unknown): ");
	else
		printf("pid %d, `%s': ", pid, u.u_comm);
	if (type <= T_DATA_STORE)
		printf("%s\n", trap_type[type]);
	else switch (type) {

	case T_SOFTWARE_TRAP:
		printf("syscall trap:\n");
		break;

	case T_BREAKPOINT:
		printf("breakpoint trap:\n");
		break;

	case T_ZERODIV:
		printf("zero divide trap:\n");
		break;

	case T_FLUSHW:
		printf("flush windows trap:\n");
		break;

	case T_SPURIOUS:
		printf("spurious interrupt:\n");
		break;

	case T_AST:
		printf("AST\n");
		break;

	default:
		if (type - T_SOFTWARE_TRAP < 0x80)
			printf("software trap 0x%x\n", type - T_SOFTWARE_TRAP);
		else
			printf("bad trap = %d\n", type);
		break;
	}
	if (type == T_DATA_FAULT || type == T_TEXT_FAULT) {
		pmap_getpte(current_thread()->task->map->pmap, addr, &pte);
		printf("%s %s fault at addr=0x%x, pme=0x%x\n",
		    USERMODE(rp->r_psr) ? "user" : "kernel",
		    (rw == S_WRITE) ? "write" : "read", addr, pte);
		mmu_print_sfsr(mmu_fsr);
	} else if (addr)
		printf("addr=0x%x\n", addr);
	printf("rp=0x%x, pc=0x%x, sp=0x%x, psr=0x%x, context=0x%x\n",
	    rp, rp->r_pc, rp->r_sp, rp->r_psr, mmu_getctx());
	if (USERMODE(rp->r_psr)) {
		printf("o0-o7: %x, %x, %x, %x, %x, %x, %x, %x\n",
		    rp->r_o0, rp->r_o1, rp->r_o2, rp->r_o3,
		    rp->r_o4, rp->r_o5, rp->r_o6, rp->r_o7);
	}
	printf("g1-g7: %x, %x, %x, %x, %x, %x, %x\n",
	    rp->r_g1, rp->r_g2, rp->r_g3, rp->r_g4, rp->r_g5, rp->r_g6, rp->r_g7);
	vac_flush((caddr_t)pmsgbuf, sizeof (struct msgbuf));
	(void) splx(s);
}

/*
 * Read a register for an unaligned access or a simulated instruction:
 * the globals and outs from the saved registers, the locals and ins from
 * the user stack.
 */
static int
ua_getreg(regs, sp, reg, val)
	int		*regs;
	caddr_t		sp;
	register u_int	reg;
	int		*val;
{
	if (reg == 0)
		*val = 0;
	else if (reg > 15) {
		register int	*addr = &((int *)sp)[reg - 16];

		if ((*val = fuword((caddr_t)addr)) == -1 &&
		    fubyte((caddr_t)addr) == -1)
			return (-1);
	} else
		*val = regs[reg];
	return (0);
}

static int
ua_putreg(val, regs, sp, reg)
	int		val;
	int		*regs;
	caddr_t		sp;
	register u_int	reg;
{
	if (reg == 0)
		return (0);
	if (reg > 15) {
		if (suword((caddr_t)&((int *)sp)[reg - 16], val) != 0)
			return (-1);
	} else
		regs[reg] = val;
	return (0);
}

int	dev_null = 0;

char	*sizestr[] = {
	"word",
	"byte",
	"halfword",
	"double",
};

int *
getregaddr(regs, sp, reg)
	int		*regs;
	caddr_t		sp;
	register u_int	reg;
{
	if (reg == 0)
		return (&dev_null);
	else if (reg < 16)
		return (&regs[reg]);
	else
		return (&((int *)sp)[reg - 16]);
}

/*
 * Handle an unaligned load or store; with do_it zero only compute the
 * address into *badaddr.
 */
int
do_unaligned(rp, do_it, badaddr)
	register struct regs	*rp;
	int			do_it;
	int			*badaddr;
{
	register u_int		inst;
	register u_int		rd, rs1, rs2;
	register int		floatflg, immflg, sz;
	register caddr_t	sp;
	register int		*regs;
	register int		addr;
	int			val;
	union {
		double		d;
		u_int		i[2];
		u_short		s[4];
		u_char		c[8];
	} data;

	inst = fuword((caddr_t)rp->r_pc);
	rd = (inst >> 25) & 31;
	rs1 = (inst >> 14) & 31;
	rs2 = inst & 31;
	floatflg = (inst >> 24) & 1;
	immflg = (inst >> 13) & 1;
	switch ((inst >> 19) & 3) {

	case 0:
		sz = 4;
		break;

	case 1:
		printf("alignment botch\n");
		return (0);

	case 2:
		sz = 2;
		break;

	case 3:
		sz = 8;
		break;
	}
	if (aligndebug) {
		printf("unaligned access at 0x%x, instruction: 0x%x\n", rp->r_pc, inst);
		printf("type %s %s %s\n",
		    ((inst >> 21) & 1) ? "st" : "ld",
		    ((inst >> 22) & 1) ? "signed" : "unsigned",
		    sizestr[(inst >> 19) & 3]);
		printf("rd = %d, rs1 = %d, rs2 = %d, imm13 = 0x%x\n", rd, rs1, rs2, inst & 0x1fff);
	}
	if ((inst >> 30) != 3)
		return (0);
	if (immflg == 0 && ((inst >> 5) & 0xff) != 0)
		return (0);
	flush_user_windows_to_stack();
	regs = (int *)&rp->r_y;
	sp = (caddr_t)rp->r_sp;
	if (ua_getreg(regs, sp, rs1, &val))
		return (-1);
	addr = val;
	if (immflg)
		addr += (int)(inst << 19) >> 19;
	else {
		if (ua_getreg(regs, sp, rs2, &val))
			return (-1);
		addr += val;
	}
	if (aligndebug)
		printf("addr = 0x%x\n", addr);
	if (badaddr)
		*badaddr = addr;
	if (do_it == 0)
		return (1);
	if ((inst >> 21) & 1) {
		if (floatflg) {
			_fp_read_pfreg(&data.i[0], rd);
			if (sz == 8)
				_fp_read_pfreg(&data.i[1], rd + 1);
		} else {
			if (ua_getreg(regs, sp, rd, &val))
				return (-1);
			data.i[0] = val;
			if (sz == 8) {
				if (ua_getreg(regs, sp, rd + 1, &val))
					return (-1);
				data.i[1] = val;
			}
		}
		if (aligndebug)
			printf("data %x %x %x %x %x %x %x %x\n",
			    data.c[0], data.c[1], data.c[2], data.c[3],
			    data.c[4], data.c[5], data.c[6], data.c[7]);
		if (sz == 2) {
			if (copyout((caddr_t)&data.s[1], (caddr_t)addr, 2) == -1)
				return (-1);
		} else {
			if (copyout((caddr_t)&data, (caddr_t)addr, sz) == -1)
				return (-1);
		}
	} else {
		if (sz == 2) {
			if (copyin((caddr_t)addr, (caddr_t)&data.s[1], 2) == -1)
				return (-1);
			if (((inst >> 22) & 1) && (data.s[1] >> 15))
				data.s[0] = 0xffff;
			else
				data.s[0] = 0;
		} else {
			if (copyin((caddr_t)addr, (caddr_t)&data, sz) == -1)
				return (-1);
		}
		if (aligndebug)
			printf("data %x %x %x %x %x %x %x %x\n",
			    data.c[0], data.c[1], data.c[2], data.c[3],
			    data.c[4], data.c[5], data.c[6], data.c[7]);
		if (floatflg) {
			_fp_write_pfreg(&data.i[0], rd);
			if (sz == 8)
				_fp_write_pfreg(&data.i[1], rd + 1);
			return (1);
		}
		if (ua_putreg(data.i[0], regs, sp, rd) == -1)
			return (-1);
		if (sz == 8 && ua_putreg(data.i[1], regs, sp, rd + 1) == -1)
			return (-1);
	}
	return (1);
}

/*
 * Simulate the integer multiply and divide instructions.
 */
int
simulate_unimp(rp)
	register struct regs	*rp;
{
	register u_int		inst;
	register int		do_y = 1;
	register int		*regs;
	register caddr_t	sp;
	register u_int		rd;
	register int		rs1, rs2, rv;
	register int		x;
	int			res[2];
	int			val;

	inst = fuword((caddr_t)rp->r_pc);
	if (inst == -1)
		return (SIMU_ILLEGAL);
	flush_user_windows_to_stack();
	if ((inst & 0xc1f80000) == 0x81d80000)
		return (SIMU_SUCCESS);
	if ((inst >> 30) == 2) {
	regs = (int *)&rp->r_y;
	sp = (caddr_t)rp->r_sp;
	rd = (inst >> 25) & 31;
	if (ua_getreg(regs, sp, (inst >> 14) & 31, &val))
		return (SIMU_FAULT);
	rs1 = val;
	x = (inst >> 13) & 1;
	if (x) {
		x = (int)(inst << 19);
		rs2 = x >> 19;
	} else {
		if (ua_getreg(regs, sp, inst & 31, &val))
			return (SIMU_FAULT);
		rs2 = val;
	}
	switch ((inst >> 19) & 63) {

	case 0x0a:
		rv = _ip_umul(rs1, rs2, res, &rp->r_y, rp);
		break;

	case 0x0b:
		rv = _ip_mul(rs1, rs2, res, &rp->r_y, rp);
		break;

	case 0x0e:
		rv = _ip_udiv(rs1, rs2, res, &rp->r_y, rp);
		do_y = 0;
		break;

	case 0x0f:
		rv = _ip_div(rs1, rs2, res, &rp->r_y, rp);
		do_y = 0;
		break;

	case 0x1a:
		rv = _ip_umulcc(rs1, rs2, res, &rp->r_y, rp);
		break;

	case 0x1b:
		rv = _ip_mulcc(rs1, rs2, res, &rp->r_y, rp);
		break;

	case 0x1e:
		rv = _ip_udivcc(rs1, rs2, res, &rp->r_y, rp);
		do_y = 0;
		break;

	case 0x1f:
		rv = _ip_divcc(rs1, rs2, res, &rp->r_y, rp);
		do_y = 0;
		break;

	default:
		return (SIMU_ILLEGAL);
	}
	if (rv != SIMU_SUCCESS)
		return (rv);
	if (ua_putreg(res[0], regs, sp, rd))
		return (SIMU_FAULT);
	if (do_y)
		rp->r_y = res[1];
	return (SIMU_SUCCESS);
	}
	return (SIMU_ILLEGAL);
}

static int	fa_getreg();

/*
 * The effective address of the load or store at rp->r_pc, or -1.
 */
int
fix_addr(rp)
	register struct regs	*rp;
{
	register u_int		inst;
	register int		iskernel;
	register int		*regs;
	register caddr_t	sp;
	register int		addr;
	register int		x;
	int			rs1val, rs2val;

	iskernel = (u_int)rp->r_pc > 0xf0000000;
	if (iskernel) {
		inst = *(u_int *)rp->r_pc;
		flush_windows();
	} else {
		inst = fuword((caddr_t)rp->r_pc);
		if (inst == -1)
			return (-1);
		flush_user_windows_to_stack();
	}
	if ((inst >> 30) != 3)
		return (-1);
	if (((inst >> 23) & 3) == 3)
		return (-1);
	regs = (int *)&rp->r_y;
	sp = (caddr_t)rp->r_sp;
	if (fa_getreg(regs, sp, (inst >> 14) & 31, &rs1val, iskernel))
		return (-1);
	x = (inst >> 13) & 1;
	if (x) {
		x = (int)(inst << 19);
		x >>= 19;
		addr = x + rs1val;
	} else {
		if (fa_getreg(regs, sp, inst & 31, &rs2val, iskernel))
			return (-1);
		addr = rs1val + rs2val;
	}
	return (addr);
}

static int
fa_getreg(regs, sp, reg, val, iskernel)
	int		*regs;
	caddr_t		sp;
	register u_int	reg;
	int		*val;
	int		iskernel;
{
	if (reg == 0)
		*val = 0;
	else if (reg < 16)
		*val = regs[reg];
	else if (!iskernel) {
		register int	*addr = &((int *)sp)[reg - 16];

		if ((*val = fuword((caddr_t)addr)) == -1 &&
		    fubyte((caddr_t)addr) == -1)
			return (-1);
	} else
		*val = ((int *)sp)[reg - 16];
	return (0);
}

/*
 * Handle asynchronous system traps for the current thread.
 */
void
check_for_ast(rp)
	register struct regs	*rp;
{
	register thread_t	thread = current_thread();
	register struct proc	*p = u.u_procp;

	while (TRUE) {
		ast_t	reasons;
		int	mycpu = cpu_number();

		reasons = ast_needed(mycpu);
		if (p) {
			if ((p->p_flag & SOWEUPC) && u.u_prof.pr_scale) {
				addupc(rp->r_pc, &u.u_prof, 1);
				p->p_flag &= ~SOWEUPC;
			}
			ast_off(mycpu, AST_UNIX);
			if (CHECK_SIGNALS(p, thread, thread->_uthread)) {
				if (p->p_cursig || issig(0))
					psig();
			}
		}
		ast_off(mycpu, reasons);
		if (thread_should_halt(thread))
			thread_halt_self();
		else if ((reasons & AST_BLOCK) ||
		    csw_needed(thread, current_processor())) {
			u.u_ru.ru_nivcsw++;
			thread_block_with_continuation(thread_exception_return);
		} else
			break;
	}
}
