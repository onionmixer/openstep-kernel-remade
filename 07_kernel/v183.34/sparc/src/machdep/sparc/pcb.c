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
 * Intel386 Family:	Machine dependent thread module.
 *
 * HISTORY
 *
 * 6 April 1992 ? at NeXT
 *	Created.
 */

/*
 * pcb.c -- SPARC thread machine state: the pcb zone, thread state set and
 * get, user stack and entry point, the fork state copy, kernel stack
 * attach, detach and handoff, the context switch and the return paths
 * (OPENSTEP 4.2 SPARC kernel): text [0xf009b9d8, 0xf009c0a8), __data
 * [0xf0117ad8, 0xf0117b08).
 *
 * Authored for this project (D024, D237; plans 1007-1009; D345-D347):
 * written from the original SPARC bytes; the function order of no
 * reference pcb.c is this one.  pcb_module_init, thread_setstatus,
 * pcb_init, thread_userstack, thread_entrypoint and stack_detach have
 * the form of Darwin 0.1 kernel/machdep/i386/pcb.c and
 * kernel/machdep/ppc/pcb.c (the notices above are from the i386 file;
 * the ppc file has the first one only); whether that is a common
 * ancestor or the form the bytes require is not decided (plans
 * 1019-1020, D358).  The types
 * are local to this file, as in fpu.c.  blkclr and bzero have the same
 * address in the original, so the bytes do not choose the name.
 * pcb_zone is a tentative definition here (a common symbol), the choice
 * of this text; whether an extern declaration gives the same placement
 * is decided by the link.  In set_thread_state the pcb and the
 * thread_start argument are read through volatile casts: with both reads
 * volatile the compiler fills the delay slots as in the original (plan
 * 1008); where the original had volatile (a cast, a pointer declaration
 * or a type) is not decided by the bytes.  One file is the probed form;
 * the original file division is not decided.  The file name, structure,
 * field, macro and variable names and the file place are provisional.
 */

#import <sys/types.h>

#define	KERN_SUCCESS		0
#define	KERN_INVALID_ARGUMENT	4

#define	THREAD_STATE_FLAVOR_LIST	0
#define	SPARC_THREAD_STATE		1
#define	SPARC_THREAD_FPSTATE		2
#define	SPARC_THREAD_STATE_COUNT	19
#define	SPARC_THREAD_FPSTATE_COUNT	68

#define	PSR_ICC		0x00f00000
#define	PSR_C		0x00100000
#define	PSR_EF		0x00001000
#define	USRSTACK	0xf0000000

typedef int	kern_return_t;
typedef int	*thread_state_t;

struct pcb_regs {
	int	r_psr;			/* 0 */
	int	r_pc;			/* 4 */
	int	r_npc;			/* 8 */
	int	r_y;			/* 12 */
	int	r_g[7];			/* 16 */
	int	r_o[8];			/* 44 */
};

struct pcb_fq {
	int	fq_addr;		/* 0 */
	int	fq_instr;		/* 4 */
};

struct pcb_fpctx {
	int		fp_regs[32];	/* 0 */
	int		fp_fsr;		/* 128 */
	int		fp_w33;		/* 132 */
	int		fp_w34;		/* 136 */
	int		fp_qcnt;	/* 140 */
	struct pcb_fq	fp_q[16];	/* 144 */
};

struct pcb {
	int			pcb_ret;	/* 0: continuation - 8 */
	int			pcb_sp;		/* 4 */
	int			pcb_psr;	/* 8 */
	char			pcb_pad[552];	/* 12 */
	struct pcb_regs		pcb_regs;	/* 564 */
	int			pcb_w160;	/* 640 */
	struct pcb_fpctx	*pcb_fpctx;	/* 644 */
	char			pcb_pad2[24];	/* 648 */
	int			pcb_ksp;	/* 672 */
};
typedef struct pcb	*pcb_t;

struct pcb_flavor {
	int	flavor;			/* 0 */
	int	count;			/* 4 */
};

struct pcb_proc {
	char	p_pad[48];		/* 0 */
	short	p_pid;			/* 48 */
};

struct pcb_map {
	char	m_pad[36];		/* 0 */
	int	m_pmap;			/* 36 */
};

struct pcb_task {
	char		t_pad[12];	/* 0 */
	struct pcb_map	*map;		/* 12 */
	char		t_pad2[44];	/* 16 */
	struct pcb_proc	*proc;		/* 60 */
	char		t_pad3[12];	/* 64 */
	int		t_w76;		/* 76 */
};

struct pcb_thread {
	char		th_pad[12];	/* 0 */
	struct pcb_task	*task;		/* 12 */
	char		th_pad2[24];	/* 16 */
	pcb_t		pcb;		/* 40 */
	int		kernel_stack;	/* 44 */
	int		th_w48;		/* 48 */
	void		(*swap_func)();	/* 52 */
};
typedef struct pcb_thread	*thread_t;

extern thread_t	active_threads[];
extern int	active_stacks[];
extern pcb_t	active_pcb;
#define	current_thread()	(active_threads[0])

int	pcb_zone;

extern int	zinit();
extern int	zalloc();
extern void	zfree();
extern void	blkclr();
extern int	ipltospl();
extern void	thread_start();
extern struct pcb_fpctx	*fpu_ctxalloc();
extern void	fpu_ctxfree();
extern void	fpu_fork_context();
extern void	fp_dumpregs();
extern void	flush_user_windows_to_stack();
extern void	flush_user_windows();
extern void	save_fpu_context();
extern thread_t	save_context();
extern void	load_context();
extern void	pmap_activate();
extern void	pmap_deactivate();
extern void	check_for_ast();
extern void	return_with_state();
extern void	panic();

kern_return_t	set_thread_state(), set_thread_fpstate();
kern_return_t	get_thread_state(), get_thread_fpstate(), get_thread_state_flavor_list();
thread_t	stack_detach();
void		stack_attach();
void		thread_exception_return();

void
pcb_module_init(void)
{
	pcb_zone = zinit(sizeof (struct pcb), 512 * sizeof (struct pcb),
			 64 * sizeof (struct pcb), 0, "pcb");
}

void
pcb_init(thread_t thread)
{
	register pcb_t pcb;

	pcb = (pcb_t) zalloc(pcb_zone);
	thread->pcb = pcb;
	blkclr((caddr_t) pcb, sizeof (struct pcb));
	pcb->pcb_psr = ipltospl(10) | 0xa0;
	pcb->pcb_regs.r_psr = 0x80;
}

kern_return_t
thread_setstatus(thread_t thread, int flavor, thread_state_t tstate,
		 unsigned int count)
{
	switch (flavor) {
	case SPARC_THREAD_STATE:
		return set_thread_state(thread, tstate, count);
	case SPARC_THREAD_FPSTATE:
		return set_thread_fpstate(thread, tstate, count);
	}
	return KERN_INVALID_ARGUMENT;
}

kern_return_t
set_thread_state(thread_t thread, thread_state_t tstate, unsigned int count)
{
	register struct pcb_regs *ts = (struct pcb_regs *) tstate;
	register pcb_t pcb;
	int psr;

	if (count < SPARC_THREAD_STATE_COUNT)
		return KERN_INVALID_ARGUMENT;
	pcb = *(volatile pcb_t *)&thread->pcb;
	if (thread->task->t_w76) {
		thread_start(thread, *(volatile int *)&ts->r_pc);
		return KERN_SUCCESS;
	}
	psr = pcb->pcb_regs.r_psr;
	pcb->pcb_regs = *ts;
	pcb->pcb_regs.r_psr = (psr & ~PSR_ICC) | (ts->r_psr & PSR_ICC);
	pcb->pcb_regs.r_npc = ts->r_pc + 4;
	return KERN_SUCCESS;
}

kern_return_t
set_thread_fpstate(thread_t thread, thread_state_t tstate, unsigned int count)
{
	if (count < SPARC_THREAD_FPSTATE_COUNT)
		return KERN_INVALID_ARGUMENT;
	if (thread->pcb->pcb_fpctx == 0)
		thread->pcb->pcb_fpctx = fpu_ctxalloc();
	*thread->pcb->pcb_fpctx = *(struct pcb_fpctx *) tstate;
	return KERN_SUCCESS;
}

kern_return_t
thread_getstatus(thread_t thread, int flavor, thread_state_t tstate,
		 unsigned int *count)
{
	switch (flavor) {
	case SPARC_THREAD_STATE:
		return get_thread_state(thread, tstate, count);
	case SPARC_THREAD_FPSTATE:
		return get_thread_fpstate(thread, tstate, count);
	case THREAD_STATE_FLAVOR_LIST:
		return get_thread_state_flavor_list(tstate, count);
	}
	return KERN_INVALID_ARGUMENT;
}

kern_return_t
get_thread_state(thread_t thread, thread_state_t tstate, unsigned int *count)
{
	if (*count < SPARC_THREAD_STATE_COUNT)
		return KERN_INVALID_ARGUMENT;
	*(struct pcb_regs *) tstate = thread->pcb->pcb_regs;
	*count = SPARC_THREAD_STATE_COUNT;
	return KERN_SUCCESS;
}

kern_return_t
get_thread_fpstate(thread_t thread, thread_state_t tstate, unsigned int *count)
{
	if (*count < SPARC_THREAD_FPSTATE_COUNT)
		return KERN_INVALID_ARGUMENT;
	if (thread->pcb->pcb_fpctx == 0)
		thread->pcb->pcb_fpctx = fpu_ctxalloc();
	*(struct pcb_fpctx *) tstate = *thread->pcb->pcb_fpctx;
	*count = SPARC_THREAD_FPSTATE_COUNT;
	return KERN_SUCCESS;
}

kern_return_t
get_thread_state_flavor_list(thread_state_t tstate, unsigned int *count)
{
	register struct pcb_flavor *fl = (struct pcb_flavor *) tstate;

	if (*count < 4)
		return KERN_INVALID_ARGUMENT;
	fl[0].flavor = SPARC_THREAD_STATE;
	fl[0].count = SPARC_THREAD_STATE_COUNT;
	fl[1].flavor = SPARC_THREAD_FPSTATE;
	fl[1].count = SPARC_THREAD_FPSTATE_COUNT;
	*count = 4;
	return KERN_SUCCESS;
}

kern_return_t
thread_userstack(thread_t thread, int flavor, thread_state_t tstate,
		 unsigned int count, int *user_stack)
{
	register struct pcb_regs *state;
	register int sp;

	if (*user_stack == 0)
		*user_stack = USRSTACK;
	switch (flavor) {
	case SPARC_THREAD_STATE:
		if (count < SPARC_THREAD_STATE_COUNT)
			return KERN_INVALID_ARGUMENT;
		state = (struct pcb_regs *) tstate;
		sp = USRSTACK;
		if (state->r_o[6])
			sp = state->r_o[6];
		*user_stack = sp;
		break;
	}
	return KERN_SUCCESS;
}

kern_return_t
thread_entrypoint(thread_t thread, int flavor, thread_state_t tstate,
		  unsigned int count, int *entry_point)
{
	register struct pcb_regs *state;

	if (*entry_point == 0)
		*entry_point = 0;
	switch (flavor) {
	case SPARC_THREAD_STATE:
		if (count < SPARC_THREAD_STATE_COUNT)
			return KERN_INVALID_ARGUMENT;
		state = (struct pcb_regs *) tstate;
		*entry_point = state->r_pc;
		break;
	}
	return KERN_SUCCESS;
}

void
thread_dup(thread_t parent, thread_t child)
{
	register struct pcb_regs *child_state;

	fpu_fork_context(parent->pcb, child->pcb);
	child_state = &child->pcb->pcb_regs;
	*child_state = parent->pcb->pcb_regs;
	child_state->r_g[6] = 0;
	child_state->r_pc = child_state->r_npc;
	child_state->r_npc += 4;
	child_state->r_psr &= ~PSR_C;
	child_state->r_o[0] = child->task->proc->p_pid;
	child_state->r_o[1] = 1;
}

void
pcb_terminate(thread_t thread)
{
	register pcb_t pcb = thread->pcb;

	fpu_ctxfree(pcb);
	thread->pcb = 0;
	zfree(pcb_zone, pcb);
}

void
pcb_synch(thread_t thread)
{
	register pcb_t pcb = thread->pcb;

	if (thread == current_thread()) {
		flush_user_windows_to_stack();
		if (pcb->pcb_regs.r_psr & PSR_EF)
			fp_dumpregs(thread->pcb->pcb_fpctx);
	}
}

void
stack_attach(thread_t thread, int stack, void (*continuation)())
{
	register pcb_t pcb;
	register int sp;

	thread->kernel_stack = stack;
	pcb = thread->pcb;
	if (continuation)
		pcb->pcb_ret = (int) continuation - 8;
	sp = (stack + 0x3f4b) & ~7;
	pcb->pcb_sp = sp;
	pcb->pcb_ksp = sp;
}

thread_t
stack_detach(thread_t thread)
{
	register int stack;

	stack = thread->kernel_stack;
	thread->kernel_stack = 0;
	return (thread_t) stack;
}

void
stack_handoff(thread_t old, thread_t new)
{
	register int stack;

	stack = (int) stack_detach(old);
	stack_attach(new, stack, 0);
	flush_user_windows();
	save_fpu_context(old);
	current_thread() = new;
	active_pcb = new->pcb;
	if (new->task != old->task) {
		pmap_deactivate(old->task->map->m_pmap, old, 0);
		pmap_activate(new->task->map->m_pmap, new, 0);
	}
}

thread_t
switch_context(thread_t old, void (*continuation)(), thread_t new)
{
	register thread_t retval;

	old->swap_func = continuation;
	if ((retval = save_context(old)) != 0)
		return retval;
	current_thread() = new;
	active_stacks[0] = new->kernel_stack;
	active_pcb = new->pcb;
	if (new->task != old->task) {
		pmap_deactivate(old->task->map->m_pmap, old, 0);
		pmap_activate(new->task->map->m_pmap, new, 0);
	}
	if (old == 0)
		panic("switch_context(), old == THREAD_NULL\n");
	load_context(new, old);
}

void
thread_bootstrap_return(void)
{
	thread_exception_return();
}

void
thread_exception_return(void)
{
	check_for_ast(&current_thread()->pcb->pcb_regs);
	return_with_state();
}

void
thread_syscall_return(int ret)
{
	register struct pcb_regs *rp = &current_thread()->pcb->pcb_regs;

	rp->r_o[0] = ret;
	check_for_ast(rp);
	return_with_state();
}

void
thread_set_syscall_return(thread_t thread, int ret)
{
	thread->pcb->pcb_regs.r_o[0] = ret;
}

void
start_initial_context(thread_t thread)
{
	pmap_activate(thread->task->map->m_pmap, thread, 0);
	current_thread() = thread;
	active_stacks[0] = thread->kernel_stack;
	active_pcb = thread->pcb;
	load_context(thread, 0);
}

kern_return_t
task_map_io_ports()
{
	return KERN_SUCCESS;
}
