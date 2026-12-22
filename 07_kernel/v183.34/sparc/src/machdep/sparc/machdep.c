/*
 * machdep/sparc/machdep.c -- SPARC shutdown, restart and mini-monitor
 * entry, profiling tick, callout dispatch.
 *
 * plan 963 (D024/D237): written from the original OPENSTEP 4.2
 * SPARC kernel text [0xf0099c0c, 0xf009a098), its data
 * [0xf01170a8, 0xf01171d7) and one __bss word at 0xf0131498, on the
 * skeleton of 07 machdep/i386/machdep.c (plan 241), which follows Darwin
 * 0.1 in large part (notices below; measured in plan 1108); lines
 * changed or added for the SPARC bytes are marked "plan 963".  addupc
 * follows NeXTMach next/machdep.c:1545-1568 (via the x86 file).  The
 * names callout_ready and prettyPrint are provisional (the original
 * keeps no local names).
 */
/* 
 * addupc:
 * Copyright (c) 1987, 1988, 1989 NeXT, Inc.
 */
/*
 * Copyright (c) 1982, 1986 Regents of the University of California.
 * All rights reserved.  The Berkeley software License Agreement
 * specifies the terms and conditions for redistribution.
 *
 *	@(#)machdep.c	7.1 (Berkeley) 6/5/86
 */

/*
 * The notices of Darwin 0.1 kernel/machdep/i386/machdep.c (kernel-1; the
 * line marked "plan 400 (Darwin)" is its lines 110-111):
 */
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

/* Modified 2026-12-23: see 07_kernel/MODIFICATIONS.md */

/*
 * Copyright (c) 1992 NeXT Computer, Inc.
 *
 * Machine dependent cruft.
 */
/*
 * The notice of Darwin 0.1 kernel/machdep/ppc/machdep.c, whose
 * md_do_shutdown and boot() call are nearer to the text here (same APSL header):
 */
/*
 * Copyright (c) 1997 Apple Computer, Inc.  All rights reserved.
 * Copyright (c) 1992 NeXT Computer, Inc.  All rights reserved.
 *
 * machdep/ppc/machdep.c
 *
 * Machine dependent cruft.
 *
 * 27-Apr-1997  A.Ramesh at Apple 
 *   Added machine dependant table calls
 *
 * March, 1997	Created.	Umesh Vaishampayan [umeshv@NeXT.com]
 *
 */

#import <mach/mach_types.h>
#import <sys/param.h>
#import <sys/systm.h>
#import <sys/reboot.h>
#import <sys/user.h>
#import <sys/tty.h>
#import <sys/callout.h>				/* plan 963 */
#import <kern/power.h>
#import <kern/task.h>
#import <kern/cpu_number.h>
#import <mach/machine.h>

#define	RB_POWERDOWN	0x10000		/* turn the power off */

extern struct tty	cons;
extern struct tty	*constty;

int	reboot_how;
short	prettyShutdown;
int	nmi_cont, nmi_gdb, nmi_mon, nmi_help, nmi_halt, nmi_msg, nmi_stay,
	nmi_reboot, nmi_big;	/* plan 400 (Darwin): Darwin 0.1 machdep/i386/machdep.c:110-111 (was nmi_stay only) */

static int callout_ready;		/* plan 963: __bss 0xf0131498 */

static void prettyPrint(char *);

void
halt_thread()
{
	boot(RB_BOOT, reboot_how, "");		/* plan 963 */
}

void
reboot_mach(how)
	int how;
{
	if (kernel_task) {
		reboot_how = how;
		calloutDispatch(halt_thread, 0);
	} else
		boot(RB_BOOT, how | RB_NOSYNC, "");	/* plan 963 */
}

void
mini_mon(prompt, title, locr0)
	char *prompt, *title;
	void *locr0;
{
	char restartMsg[] = "Restart or halt?  Type r to restart,\n"	/* plan 963: an array */
			   "or type h to halt.  Type n to cancel.\n";
	register int	saved = 0, s, restart, c, panic;

	s = splhigh();
	restart = strcmp(prompt, "restart") == 0;
	panic = strcmp(prompt, "panic") == 0;
	if (constty != &cons || TRUE) {
		saved = 1;
		if (restart) {
			DoAlert(title, restartMsg);
			restart = 1;
		} else
			DoAlert(title, "");
		if (panic)
			kmdumplog();
	} else {
		DoAlert(title, "\n");	/* plan 963: only the string "\n" is in the original data (unreferenced); the statement is not determined by the bytes */
	}
	if (restart) {
		for (;;) {
			c = kmtrygetc();
			if (c == 'r')
				reboot_mach(RB_AUTOBOOT);
			if (c == 'h')
				reboot_mach(RB_HALT);
			if (c != -1)
				break;
		}
		goto out;
	}
	do {
		miniMonLoop(prompt, panic, locr0);
	} while (panic);
out:
	if (saved && !nmi_stay)
		DoRestore();
	nmi_stay = 0;
	splx(s);
}

/* keep nmi messages out of the message log */
void
nmi_prf(fmt, x1)
	char *fmt;
	unsigned x1;
{
	prf(fmt, &x1, 1, 0);			/* plan 963: the result is not passed on */
}

/*
 * Charge a profiling tick to the profiling buffer that covers pc
 * (the first of the chained buffers that does), under the first
 * buffer's lock (plan 963).
 */
addupc(pc, pr, ticks)
	register int pc;
	register struct uuprof *pr;
{
	register struct uuprof *p;
	register short *cell;
	short count;
	long off;

	simple_lock(pr->pr_lock);		/* plan 963 */
	for (p = pr; p; p = p->pr_next) {
		off = (((pc - p->pr_off)&0xffff0000) >> 16)*p->pr_scale +
			((((pc - p->pr_off)&0xffff)*p->pr_scale)>>16);
		cell = p->pr_base + off / (sizeof *cell);
		if (cell >= p->pr_base &&
		    cell < (short*) (p->pr_size + (int) p->pr_base)) {
			if (copyin (cell, (caddr_t) &count, sizeof(count))) {
				pr->pr_scale = 0;
			} else {
				count += ticks;
				copyout((caddr_t) &count, cell, sizeof(count));
			}
			break;			/* plan 963 (was return) */
		}
	}
	simple_unlock(pr->pr_lock);		/* plan 963 */
}

/* plan 963: callout dispatch, from the SPARC bytes */
void
callout_init()
{
	callout_ready = 1;
}

void
callout_dispatch(level, proc, arg)
	int level;
	func proc;
	caddr_t arg;
{
	if (!callout_ready)
		return;
	switch (level) {
	case CALLOUT_PRI_SOFTINT0:
	case CALLOUT_PRI_SOFTINT1:
	case CALLOUT_PRI_THREAD:
		calloutDispatchUnique(proc, arg);
		break;
	case CALLOUT_PRI_NOW:
		(*proc)(arg);
		break;
	case CALLOUT_PRI_RETRACE:	/* plan 963 p02: the original jump table sends 2 and 3 to the default code */
	case CALLOUT_PRI_DSP:
	default:
		panic("callout_dispatch");
	}
}

void
callout_remove(proc, arg)
	func proc;
	caddr_t arg;
{
	if (callout_ready)
		calloutRemove(proc, arg);
}

void
halt_cpu()					/* plan 963: no argument, no language switch */
{
	prettyPrint("It's safe to turn off the computer.\n");
	kmDisableAnimation();
	machine_slot[cpu_number()].running = FALSE;
	prom_enter_mon();			/* plan 963 */
}

static void
prettyPrint(char *str)
{
	printf(str);
	if (prettyShutdown)
		kmGraphicPanelString(str);
}

void
md_prepare_for_shutdown(paniced, howto, command)
	int	paniced, howto;
	char	*command;
{
	if (howto & RB_POWERDOWN)		/* plan 963 (was RB_HALT, kmLocalizeString) */
		prettyPrint("Please wait until it's safe\n"
			    " to turn off the computer.\n");
}

void
md_shutdown_devices(paniced, howto, command)
	int	paniced, howto;
	char	*command;
{
}

/* plan 963 */
void
system_power_down()
{
	prettyPrint("System shutdown.\n"
		    " It's safe to turn off the computer.\n");
	for (;;)
		;
}

void
md_do_shutdown(paniced, howto, command)
	int	paniced, howto;
	char	*command;
{
	if (howto & RB_POWERDOWN)		/* plan 963 */
		system_power_down();
	if (howto & RB_HALT)
		halt_cpu();
	if (paniced == RB_PANIC)
		halt_cpu();
	prom_boot(command);			/* plan 963 */
}
