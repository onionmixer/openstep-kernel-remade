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

/* Modified 2026-12-07: see 07_kernel/MODIFICATIONS.md */

/*
 * Copyright (c) 1997 Apple Computer, Inc.  All rights reserved.
 * Copyright (c) 1994 NeXT Computer, Inc.  All rights reserved.
 *
 * machdep/ppc/kdp_machdep.c
 *
 * Machine-dependent code for Remote Debugging Protocol
 *
 * History:
 * March, 1997	Umesh Vaishampayan [umeshv@NeXT.com]
 *		Created.
 * 03 Nov 1997	Herb Ruth [ruth1@apple.com]
 *	Added extern declarations for implicit function
 *	declarations. Changed dprintf macro to call kprintf()
 *	instead of kdp_printf() when KDP_TEST_HARNESS==1
 *	Added sync and isync ppc instructions to kdp_flush_cache().
 *
 */

/*
 * sparc: machine-dependent routines of the kernel debugging protocol (plans 993-994, D024, D237,
 * D329, D330).  Written against the original SPARC mach_kernel bytes: text [0xf0094288, 0xf00947cc)
 * (14 external functions and two statics at 0xf009444c and 0xf009450c), __data [0xf0112880,
 * 0xf01128a0), __TEXT,__const [0xf00f4e68, 0xf00f4fc8), __bss 0xf0131268 (512 B).  Where the bytes
 * agree, the functions follow the Darwin 0.1 machdep/ppc/kdp_machdep.c above (kdp_getstate and
 * kdp_setstate after its kdp_getintegerstate and kdp_setintegerstate) and the two wrappers
 * kdp_en_send_pkt and kdp_en_recv_pkt follow machdep/i386/kdp_machdep.c of this project (D016);
 * the SPARC register fields and flavors, the clearing in kdp_setstate, the spl, cache and ethernet
 * calls and the exception packet size are written from the bytes.  The names of the two statics and
 * of the buffer, and the file name and place, are provisional.
 */

#import <mach/mach_types.h>
#import <mach/machine.h>
#import <mach/sparc/thread_status.h>
#import <kern/kdp_internal.h>
#import <sys/reboot.h>
#import <stdarg.h>

void
kdp_printf(
    const char		*format,
    ...
)
{
    va_list		ap;
    static char		rdpPrintfBuf[512];
    char		*p = rdpPrintfBuf;

    va_start(ap, format);
    prf(format, ap, 0x8 /* TOSTR */, (struct tty *)&p);
    va_end(ap);
    *p++ = '\0';

    p = rdpPrintfBuf;
    while (*p)
	cnputc(*p++);
}

void
kdp_exception(
    unsigned char	*pkt,
    int			*len,
    unsigned short	*remote_port,
    unsigned int	exception,
    unsigned int	code,
    unsigned int	subcode
)
{
    kdp_exception_t	aligned_pkt;
    kdp_exception_t	*rq = (kdp_exception_t *)&aligned_pkt;

    bcopy(pkt, rq, sizeof (*rq));
    rq->hdr.request = KDP_EXCEPTION;
    rq->hdr.is_reply = 0;
    rq->hdr.seq = kdp.exception_seq;
    rq->hdr.key = 0;
    rq->hdr.len = sizeof (*rq);

    rq->n_exc_info = 1;
    rq->exc_info[0].cpu = 0;
    rq->exc_info[0].exception = exception;
    rq->exc_info[0].code = code;
    rq->exc_info[0].subcode = subcode;

    rq->hdr.len += rq->n_exc_info * sizeof (kdp_exc_info_t);

    bcopy(rq, pkt, rq->hdr.len);

    kdp.exception_ack_needed = TRUE;

    *remote_port = kdp.exception_port;
    *len = rq->hdr.len;
}

void
kdp_exception_ack(
    unsigned char	*pkt,
    int			len
)
{
    kdp_exception_ack_t	aligned_pkt;
    kdp_exception_ack_t	*rq = (kdp_exception_ack_t *)&aligned_pkt;

    if (len < sizeof (*rq))
	return;

    bcopy(pkt, rq, sizeof (*rq));

    if (!rq->hdr.is_reply ||
	(rq->hdr.request != KDP_EXCEPTION && rq->hdr.request != KDP_SUSPEND))
	return;

    if (rq->hdr.seq == kdp.exception_seq || rq->hdr.request == KDP_SUSPEND) {
	kdp.exception_ack_needed = FALSE;
	kdp.exception_seq++;
    }
}

static void
kdp_getstate(
    struct sparc_thread_state_regs	*state
)
{
    struct regs		*saved_state;

    saved_state = (struct regs *)kdp.saved_state;

    *state = (struct sparc_thread_state_regs) { { 0 } };

    state->regs.r_psr = saved_state->r_psr;
    state->regs.r_pc = saved_state->r_pc;
    state->regs.r_npc = saved_state->r_npc;
    state->regs.r_y = saved_state->r_y;
    state->regs.r_g1 = saved_state->r_g1;
    state->regs.r_g2 = saved_state->r_g2;
    state->regs.r_g3 = saved_state->r_g3;
    state->regs.r_g4 = saved_state->r_g4;
    state->regs.r_g5 = saved_state->r_g5;
    state->regs.r_g6 = saved_state->r_g6;
    state->regs.r_g7 = saved_state->r_g7;
    state->regs.r_o0 = saved_state->r_o0;
    state->regs.r_o1 = saved_state->r_o1;
    state->regs.r_o2 = saved_state->r_o2;
    state->regs.r_o3 = saved_state->r_o3;
    state->regs.r_o4 = saved_state->r_o4;
    state->regs.r_o5 = saved_state->r_o5;
    state->regs.r_o6 = saved_state->r_o6;
    state->regs.r_o7 = saved_state->r_o7;
}

static void
kdp_setstate(
    struct sparc_thread_state_regs	*state
)
{
    struct regs		*saved_state;

    saved_state = (struct regs *)kdp.saved_state;

    *state = (struct sparc_thread_state_regs) { { 0 } };	/* plan 993: as in the original bytes */

    saved_state->r_psr = state->regs.r_psr;
    saved_state->r_pc = state->regs.r_pc;
    saved_state->r_npc = state->regs.r_npc;
    saved_state->r_y = state->regs.r_y;
    saved_state->r_g1 = state->regs.r_g1;
    saved_state->r_g2 = state->regs.r_g2;
    saved_state->r_g3 = state->regs.r_g3;
    saved_state->r_g4 = state->regs.r_g4;
    saved_state->r_g5 = state->regs.r_g5;
    saved_state->r_g6 = state->regs.r_g6;
    saved_state->r_g7 = state->regs.r_g7;
    saved_state->r_o0 = state->regs.r_o0;
    saved_state->r_o1 = state->regs.r_o1;
    saved_state->r_o2 = state->regs.r_o2;
    saved_state->r_o3 = state->regs.r_o3;
    saved_state->r_o4 = state->regs.r_o4;
    saved_state->r_o5 = state->regs.r_o5;
    saved_state->r_o6 = state->regs.r_o6;
    saved_state->r_o7 = state->regs.r_o7;
}

kdp_error_t
kdp_machine_read_regs(
    unsigned int cpu,
    unsigned int flavor,
    char *data,
    int *size
)
{
    switch (flavor) {

    case SPARC_THREAD_STATE_REGS:
	kdp_getstate((struct sparc_thread_state_regs *)data);
	*size = sizeof (struct sparc_thread_state_regs);
	return KDPERR_NO_ERROR;

    case SPARC_THREAD_STATE_FPU:
	*(struct sparc_thread_state_fpu *)data = (struct sparc_thread_state_fpu) { { { { 0 } } } };
	*size = sizeof (struct sparc_thread_state_fpu);
	return KDPERR_NO_ERROR;

    default:
	return KDPERR_BADFLAVOR;
    }
}

kdp_error_t
kdp_machine_write_regs(
    unsigned int cpu,
    unsigned int flavor,
    char *data,
    int *size
)
{
    switch (flavor) {

    case SPARC_THREAD_STATE_REGS:
	kdp_setstate((struct sparc_thread_state_regs *)data);
	return KDPERR_NO_ERROR;

    case SPARC_THREAD_STATE_FPU:
	return KDPERR_NO_ERROR;

    default:
	return KDPERR_BADFLAVOR;
    }
}

void
kdp_machine_hostinfo(
    kdp_hostinfo_t *hostinfo
)
{
    machine_slot_t	m;
    int			i;

    hostinfo->cpus_mask = 0;

    for (i = 0; i < machine_info.max_cpus; i++) {
	m = &machine_slot[i];
	if (!m->is_cpu)
	    continue;

	hostinfo->cpus_mask |= (1 << i);
	if (hostinfo->cpu_type == 0) {
	    hostinfo->cpu_type = m->cpu_type;
	    hostinfo->cpu_subtype = m->cpu_subtype;
	}
    }
}

void
kdp_panic(
    const char		*msg
)
{
    safe_prf("kdp panic: %s\n", msg);
    boot(RB_BOOT, RB_HALT | RB_NOSYNC, "");
}

void
kdp_reboot(void)
{
    boot(RB_BOOT, RB_AUTOBOOT | RB_NOSYNC, "");
}

int
kdp_intr_disbl(void)
{
    int		s;

    s = splusclock();
    vac_flushall();
    return s;
}

void
kdp_intr_enbl(int s)
{
    en_reset(1);
    debugger_le_init();
    vac_flushall();
    splx(s);
}

void
kdp_en_send_pkt(void *pkt, unsigned int pkt_len)
{
    en_send_pkt(pkt, pkt_len);
}

void
kdp_en_recv_pkt(void *pkt, unsigned int *pkt_len, unsigned int timeout)
{
    en_recv_pkt(pkt, pkt_len, timeout);
}

void
kdp_us_spin(int usec)
{
    us_spin(usec);
}

void
kdp_flush_cache(void)
{
    vac_flushall();
}
