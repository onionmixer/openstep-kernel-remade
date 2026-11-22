/*
 * machdep/sparc/thread.h -- SPARC pcb (partial) (plan 810 test header, plan 811 in 07; authored, D024).
 * Byte-determined: _init_task stores [thread+0x28]+0x234 (0xf0009684-0xf000969c)
 * with no save-area test; _sigreturn writes pcb+0x234..+0x278 at the
 * architecture/sparc/reg.h indexes (PC 1, nPC 2, G1 4, O0 11, O6 17).  The first
 * 0x234 bytes and the array length are placeholders.  No pcb_common_init /
 * pcb_common_terminate call in _task_create / _task_deallocate, so both are empty.
 * pcb_synch is a function in the original (0xf009be0c), so it is not defined here.
 */

/*
 * The lines marked "(Darwin)" are the same as machdep/ppc/thread.h:97,98 of Darwin 0.1
 * (kernel-1), whose notices are:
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
 * Mach Operating System
 * Copyright (c) 1989 Carnegie-Mellon University
 * Copyright (c) 1988 Carnegie-Mellon University
 * Copyright (c) 1987 Carnegie-Mellon University
 * All rights reserved.  The CMU software License Agreement specifies
 * the terms and conditions for use and redistribution.
 */
/*
 *	File:	vax/thread.h
 *	Author:	Avadis Tevanian, Jr.
 *
 *	Copyright (C) 1987, Avadis Tevanian, Jr.
 *
 *	This file defines machine specific, thread related structures,
 *	variables and macros.
 */

#ifndef	_MACHDEP_SPARC_THREAD_H_
#define	_MACHDEP_SPARC_THREAD_H_

typedef struct pcb {
    char		pcb_p810_pad[0x234];		/* plan 810: size only */
    int			pcb_p810_user_regs[19];	/* plan 810: PSR..O7 */
} *pcb_t;

#define USER_REGS(thread)	(&(thread)->pcb->pcb_p810_user_regs[0])

#define pcb_common_init(task)	/* (Darwin) */
#define pcb_common_terminate(task)	/* (Darwin) */

#endif	/* _MACHDEP_SPARC_THREAD_H_ */
