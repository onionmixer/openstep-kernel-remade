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

/*	@(#)ns_timer.c	1.0	12/8/87		(c) 1987 NeXT	*/
/* 
 * Copyright (c) 1992 NeXT, Inc.
 */ 
/*
 * Routines to optimize some forms of long-long math.
 *
 * Copyright (c) 1992 NeXT, Inc.
 *
 * HISTORY
 *
 *  1Nov92 Brian Pinkerton at NeXT
 *	Created.
 */

/*
 * kern/ns_timer.c -- nanosecond timer support (plan 234).
 *
 * ns_div and ns_div_val follow llp_div_l and ll_div_l of Darwin 0.1
 * kernel/machdep/i386/longlong.h; ns_sleep, ns_time_to_timeval and
 * timeval_to_ns_time follow kernel/kern/ns_timer.c (the notices above are
 * from these files).  Checked against the OPENSTEP 4.2 x86 kernel object
 * [0x160478, 0x160adc) (D024).  The function list follows the original
 * symbol order.
 */
/* plan 923 (SPARC) begin: notice for the lines marked "plan 923 (Darwin)" (D061 precedent) */
/*
 * The lines marked "plan 923 (Darwin)" follow Darwin 0.1 (kernel-1)
 * kernel/machdep/ppc/longlong.h:46,48,49,57 and kernel/kern/ns_timer.c:110,
 * whose notices are:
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
/*
 * kernel/machdep/ppc/longlong.h:28:
 * Copyright (c) 1992-1993 NeXT, Inc.
 */
/* kernel/kern/ns_timer.c:25,27-29: */
/*	@(#)ns_timer.c	1.0	12/8/87		(c) 1987 NeXT	*/
/* 
 * Copyright (c) 1992 NeXT, Inc.
 */ 
/* plan 923 (SPARC) end */

#import <sys/param.h>
#import <sys/kernel.h>
#import <kernserv/clock_timer.h>
#import <kernserv/ns_timer.h>
#import <kern/time_stamp.h>
#import <mach/time_value.h>

#define	NSEC_PER_SEC	1000000000
#define	NSEC_PER_USEC	1000

extern ns_time_t	clock_value();
extern void		set_clock();
extern void		hardclock_init();
extern void		calloutDispatchDelayed();
extern void		calloutRemove();

ns_time_t	ns_per_tick;

/*
 * Divide the 64-bit value *ll by divisor in place, one 32-bit word at
 * a time with divl, and return the remainder through *remain.
 */
#if	sparc	/* plan 923 (SPARC): the SPARC original divides with __udivdi3 and __umoddi3 */
static inline void
ns_div(ll, divisor, remain)
	ns_time_t	*ll;
	unsigned int	divisor;
	unsigned int	*remain;
{
	unsigned long long	copy = *ll;	/* plan 923 (Darwin): Darwin 0.1 machdep/ppc/longlong.h:46 */

	*ll = copy / divisor;	/* plan 923 (Darwin): longlong.h:48 */
	*remain = (unsigned int) (copy % divisor);	/* plan 923 (Darwin): longlong.h:49 */
}
#else	/* plan 923 (SPARC) */
static inline void
ns_div(ll, divisor, remain)
	ns_time_t	*ll;
	unsigned int	divisor;
	unsigned int	*remain;
{
	unsigned int	*msw, *lsw;
	unsigned int	quo, rem;

	lsw = &((unsigned int *)ll)[0];
	msw = &((unsigned int *)ll)[1];

	asm("divl %2"
	    : "=a" (quo), "=d" (rem)
	    : "rm" (divisor), "0" (*msw), "1" (0));
	*msw = quo;
	asm("divl %2"
	    : "=a" (quo), "=d" (*remain)
	    : "rm" (divisor), "0" (*lsw), "1" (rem));
	*lsw = quo;
}
#endif	/* plan 923 (SPARC) */

void
ns_hardclock_init()
{
	ns_per_tick = NSEC_PER_SEC / hz;
	hardclock_init(ns_per_tick);
}

/*
 * Arrange that proc is called with arg after time nanoseconds.
 */
void
ns_timeout(func proc, void *arg, ns_time_t time, int pri)
{
	time += clock_value(System);	/* plan 234.1: time read before the call (variant t1) */
	calloutDispatchDelayed(proc, arg, time);
}

/*
 * Arrange that proc is called with arg at deadline (system clock).
 */
void
ns_abstimeout(func proc, void *arg, ns_time_t deadline, int pri)
{
	calloutDispatchDelayed(proc, arg, deadline);
}

boolean_t
ns_untimeout(func proc, void *arg)
{
	calloutRemove(proc, arg);
	return (TRUE);
}

void
ns_sleep(ns_time_t delay)
{
	int	s;
	extern void	wakeup();

	s = splnet();
#if	sparc	/* plan 923 (SPARC): CALLOUT_PRI_SOFTINT1 (the SPARC original passes 1) */
	ns_timeout((func)wakeup, &delay, delay, CALLOUT_PRI_SOFTINT1);	/* plan 923 (Darwin): Darwin 0.1 kern/ns_timer.c:110 */
#else	/* plan 923 (SPARC) */
	ns_timeout((func)wakeup, &delay, delay, 0);
#endif	/* plan 923 (SPARC) */
	sleep((caddr_t)&delay, PZERO - 1);
	splx(s);
}

void
ns_time_to_timeval(ns_time_t nano_time, struct timeval *tvp)
{
	ns_div(&nano_time, NSEC_PER_SEC, (unsigned int *)&tvp->tv_usec);
	tvp->tv_sec = (unsigned int)nano_time;
	tvp->tv_usec /= NSEC_PER_USEC;
}

ns_time_t
timeval_to_ns_time(struct timeval *tvp)
{
	ns_time_t	a_time;

	a_time = (ns_time_t)tvp->tv_sec * 1000000 + tvp->tv_usec;
	a_time *= NSEC_PER_USEC;
	return (a_time);
}

void
ns_time_to_tsval(ns_time_t nano_time, struct tsval *tsp)
{
	unsigned int	remain;

	ns_div(&nano_time, NSEC_PER_USEC, &remain);
	tsp->low_val = (unsigned int)nano_time;
	tsp->high_val = (unsigned int)(nano_time >> 32);
}

ns_time_t
ticks_to_ns_time(unsigned int ticks)
{
	return (ticks * ns_per_tick);
}

/*
 * Divide the 64-bit value ll by divisor and return the low word of
 * the quotient.
 */
#if	sparc	/* plan 923 (SPARC): the SPARC original divides with __udivdi3 */
static inline unsigned int
ns_div_val(ll, divisor)
	ns_time_t	ll;
	unsigned int	divisor;
{
	return (unsigned int) (ll / divisor);	/* plan 923 (Darwin): Darwin 0.1 machdep/ppc/longlong.h:57 */
}
#else	/* plan 923 (SPARC) */
static inline unsigned int
ns_div_val(ll, divisor)
	ns_time_t	ll;
	unsigned int	divisor;
{
	unsigned int	*msw, *lsw;
	unsigned int	quo, rem;

	lsw = &((unsigned int *)&ll)[0];
	msw = &((unsigned int *)&ll)[1];

	asm("divl %2"
	    : "=a" (quo), "=d" (rem)
	    : "rm" (divisor), "0" (*msw), "1" (0));
	asm("divl %1"
	    : "=a" (quo)
	    : "rm" (divisor), "0" (*lsw), "d" (rem));
	return (quo);
}
#endif	/* plan 923 (SPARC) */

/*
 * Microseconds since the previous call (system clock).
 */
unsigned int
sched_usec_elapsed()
{
	static ns_time_t	last;
	ns_time_t		now;
	unsigned int		usec;

	now = clock_value(System);
	if (last == 0)
		last = now;
	usec = ns_div_val(now - last, NSEC_PER_USEC);
	last = now;
	return (usec);
}

void
get_calendar_time_value(time_value_t *tvp)
{
	ns_time_t	now = clock_value(Calendar);	/* plan 234.1 (variant g1) */

	ns_div(&now, NSEC_PER_SEC, (unsigned int *)&tvp->microseconds);
	tvp->seconds = (unsigned int)now;
	tvp->microseconds /= NSEC_PER_USEC;
}

void
set_calendar_time_value(time_value_t *tvp)
{
	set_clock(Calendar, (ns_time_t)tvp->seconds * NSEC_PER_SEC +
		  (ns_time_t)tvp->microseconds * NSEC_PER_USEC);
}

/*
 * The calendar time as a timeval; never earlier than the previous
 * answer by less than a second.
 */
void
microtime(struct timeval *tvp)
{
	static ns_time_t	last_time = 0;
	ns_time_t		now;
	int			s;

	s = splusclock();
	now = clock_value(Calendar);
	if (now < last_time && last_time - now < NSEC_PER_SEC)	/* plan 469 (D088): as the m68k original */
		now = last_time;
	last_time = now;
	splx(s);
	ns_time_to_timeval(now, tvp);
}

/*
 * Time since boot as a timeval.
 */
void
microboot(struct timeval *tvp)
{
	ns_time_t	now;

	now = clock_value(System);	/* plan 469 (D088): called before the outer call, as the m68k original */
	ns_time_to_timeval(now, tvp);
}

void
us_timeout(func proc, void *arg, struct timeval *tvp, int pri)
{
	ns_time_t	time;

	time = timeval_to_ns_time(tvp);	/* plan 469 (D088): called before the outer call, as the m68k original */
	ns_timeout(proc, arg, time, pri);
}

void
us_abstimeout(func proc, void *arg, struct timeval *tvp, int pri)
{
	ns_time_t	time;

	time = timeval_to_ns_time(tvp);	/* plan 469 (D088): called before the outer call, as the m68k original */
	ns_abstimeout(proc, arg, time, pri);
}

boolean_t
us_untimeout(func proc, void *arg)
{
	return (ns_untimeout(proc, arg));
}
