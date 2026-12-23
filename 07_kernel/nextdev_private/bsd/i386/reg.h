/*
 * bsd/i386/reg.h -- authored for the reconstruction (plan 144).
 *
 * The OPENSTEP 4.2 SDK ships bsd/machine/reg.h, which includes
 * ARCH_INCLUDE(bsd/, reg.h), but not bsd/i386/reg.h (a kernel-private
 * header).  The register-index macros below follow the structure of the
 * Darwin 0.1 bsd/i386/reg.h (offsets into thread_saved_state_t); objects that
 * use them are checked against the original bytes when they are adopted.
 */
/*
 * The KERNEL_PRIVATE body below is that of Darwin 0.1 kernel/bsd/i386/reg.h,
 * and the ___xxx_state declaration (plan 400 (Darwin)) is the same as
 * Darwin 0.1 kernel/machdep/i386/i386_init.c:103 (kernel-1); their notice is:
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

#ifdef	KERNEL_PRIVATE

#ifndef _BSD_I386_REG_H_
#define _BSD_I386_REG_H_

#import <machdep/i386/thread.h>

thread_saved_state_t	*___xxx_state;	/* plan 400 (Darwin): tentative definition (Darwin 0.1 i386_init.c:103 placeholder; was extern) */

#define ECX	(int)((int *)&___xxx_state->regs.ecx - (int *)___xxx_state)
#define EDX	(int)((int *)&___xxx_state->regs.edx - (int *)___xxx_state)
#define ESP	(int)((int *)&___xxx_state->frame.esp - (int *)___xxx_state)
#define	SP	ESP
#define EFL	\
	(int)((int *)&___xxx_state->frame.eflags - (int *)___xxx_state)
#define PS	EFL
#define EIP	(int)((int *)&___xxx_state->frame.eip - (int *)___xxx_state)
#define PC	EIP

#endif	/* _BSD_I386_REG_H_ */

#endif	/* KERNEL_PRIVATE */
