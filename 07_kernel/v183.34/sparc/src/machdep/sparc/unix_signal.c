/* 
 * Copyright (c) 1987, 1988, 1989 NeXT, Inc.
 */

/* Modified 2026-12-18: see 07_kernel/MODIFICATIONS.md */

/*
 * Copyright (c) 1982, 1986 Regents of the University of California.
 * All rights reserved.  The Berkeley software License Agreement
 * specifies the terms and conditions for redistribution.
 *
 *	@(#)machdep.c	7.1 (Berkeley) 6/5/86
 */

/*
 * machdep/sparc/unix_signal.c -- SPARC: BSD signal delivery (sendsig, sigreturn).
 *
 * Written for this project from the original SPARC mach_kernel bytes (plan 988, D024, D237, D323): sendsig
 * [0xf00aa484, 0xf00aa798) and sigreturn [0xf00aa798, 0xf00aa908), data [0xf011bff8, 0xf011c058).  The file
 * name and place, the structure and field names are provisional.  The layout of the pcb words used here and of
 * the signal frame are read from the bytes; machdep/sparc/thread.h keeps its plan 810 placeholder pcb.  The 07
 * x86 machdep/i386/unix_signal.c was consulted for the arrangement.  The signal-stack choice and the SIGILL reset
 * block of sendsig have the form of NeXTMach mk-108.1 next/machdep.c, which that x86 file follows (the notices above
 * are from next/machdep.c); whether that is common BSD text or the form the bytes require is not decided (plans
 * 1019-1020, D358).
 */

#import <mach/mach_types.h>
#import <sys/param.h>
#import <sys/proc.h>
#import <sys/user.h>
#import <sys/signal.h>
#import <machine/reg.h>
#import <machine/psl.h>

extern void	flush_user_windows_to_stack();
extern void	flush_user_windows();
extern int	setjmp();
extern void	psignal();
extern void	bcopy();
extern int	copyin();
extern u_int	nwindows;		/* the register window count (locore) */

/*
 * plan 988: the pcb words sendsig and sigreturn use (pcb+16, +528, +560;
 * the user registers follow at +0x234).
 */
struct p988_pcb {
	int		p988_w0[4];		/* +0: not used here */
	struct rwindow	p988_wbuf[8];		/* +16: user windows not yet on the user stack */
	char		*p988_spbuf[8];		/* +528: their stack pointers */
	int		p988_wbcnt;		/* +560: their number */
};

/*
 * plan 988: the frame sendsig builds on the user stack (2224 bytes).
 */
struct p988_sigframe {
	struct rwindow		sf_rwin;	/* +0: a register window save area */
	int			sf_signo;	/* +64 */
	int			sf_code;	/* +68 */
	struct sigcontext	*sf_scp;	/* +72 */
	int			sf_p988_76;	/* +76: not written by sendsig */
	struct sigcontext	sf_sc;		/* +80 */
};

/*
 * Send an interrupt to process.
 */
sendsig(p, sig, mask)
	int (*p)(), sig, mask;
{
	int				oonstack;
	register struct regs		*regs;
	register struct p988_sigframe	*fp;
	register struct p988_pcb	*pcb;
	label_t				jb;
	register int			i;

	pcb = (struct p988_pcb *)current_thread()->pcb;
	flush_user_windows_to_stack();
	regs = (struct regs *)USER_REGS(current_thread());
	oonstack = u.u_onstack;
	if (!u.u_onstack && (u.u_sigonstack & sigmask(sig))) {
		fp = (struct p988_sigframe *)u.u_sigsp - 1;
		u.u_onstack = 1;
	} else
		fp = (struct p988_sigframe *)regs->r_sp - 1;

	if (((int)fp & 7) || (u_int)fp > 0xefffffff || setjmp(&jb)) {
		printf("sendsig: bad signal stack pid=%d, sig=%d\n", u.u_procp->p_pid, sig);
		printf("sigsp = 0x%x, action = 0x%x, upc = 0x%x\n", fp, p, regs->r_pc);
		u.u_signal[SIGILL] = SIG_DFL;
		u.u_procp->p_sigignore &= ~sigmask(SIGILL);
		u.u_procp->p_sigcatch &= ~sigmask(SIGILL);
		u.u_procp->p_sigmask &= ~sigmask(SIGILL);
		sig = sigmask(SIGILL);
		psignal(u.u_procp, SIGILL);
		return;
	}
	current_thread()->recover = (vm_offset_t)&jb;

	fp->sf_sc.sc_onstack = oonstack;
	fp->sf_sc.sc_mask = mask;
	fp->sf_sc.sc_sp = regs->r_sp;
	fp->sf_sc.sc_pc = regs->r_pc;
	fp->sf_sc.sc_npc = regs->r_npc;
	fp->sf_sc.sc_psr = regs->r_psr;
	fp->sf_sc.sc_g1 = regs->r_g1;
	fp->sf_sc.sc_o0 = regs->r_o0;
	fp->sf_sc.sc_wbcnt = pcb->p988_wbcnt;
	for (i = 0; i < pcb->p988_wbcnt; i++) {
		fp->sf_sc.sc_spbuf[i] = pcb->p988_spbuf[i];
		bcopy((caddr_t)&pcb->p988_wbuf[i], (caddr_t)fp->sf_sc.sc_wbuf[i], sizeof (struct rwindow));
	}
	fp->sf_signo = sig;
	if (pcb->p988_wbcnt == 0)
		bcopy((caddr_t)regs->r_sp, (caddr_t)fp, sizeof (struct rwindow));

	switch (sig) {
	case SIGILL:
	case SIGEMT:
	case SIGFPE:
	case SIGBUS:
	case SIGSEGV:
		fp->sf_code = u.u_code;
		u.u_code = 0;
		break;
	default:
		fp->sf_code = 0;
		break;
	}
	fp->sf_scp = &fp->sf_sc;

	current_thread()->recover = 0;
	pcb->p988_wbcnt = 0;
	regs->r_sp = (int)fp;
	regs->r_pc = (int)p;
	regs->r_npc = (int)p + 4;
}

/*
 * System call to clean up after a signal handler: the context is
 * at the user's %o0.
 */
sigreturn()
{
	struct p988_pcb		*pcb;
	struct regs		*regs;
	struct sigcontext	*scp;
	int			i, j;

	pcb = (struct p988_pcb *)current_thread()->pcb;
	regs = (struct regs *)USER_REGS(current_thread());
	scp = (struct sigcontext *)regs->r_o0;
	if ((u_int)scp > 0xefffffff || ((int)scp & 3) || (scp->sc_pc & 3) || (scp->sc_npc & 3))
		return;
	flush_user_windows();

	u.u_onstack = scp->sc_onstack & 1;
	u.u_procp->p_sigmask = scp->sc_mask & ~(sigmask(SIGKILL)|sigmask(SIGSTOP));
	regs->r_sp = scp->sc_sp;
	regs->r_pc = scp->sc_pc;
	regs->r_npc = scp->sc_npc;
	regs->r_psr = (regs->r_psr & ~PSR_ICC) | (scp->sc_psr & PSR_ICC);
	regs->r_g1 = scp->sc_g1;
	regs->r_o0 = scp->sc_o0;

	if (scp->sc_wbcnt < nwindows) {
		j = pcb->p988_wbcnt;
		for (i = 0; i < scp->sc_wbcnt; i++) {
			pcb->p988_spbuf[j + i] = scp->sc_spbuf[i];
			copyin((caddr_t)scp->sc_wbuf[i], (caddr_t)&pcb->p988_wbuf[j + i], sizeof (struct rwindow));
		}
		pcb->p988_wbcnt += scp->sc_wbcnt;
	} else
		pcb->p988_wbcnt = 0;
	u.u_eosys = JUSTRETURN;
}
