/*
 * bsd/i386/psl.h -- for the reconstruction (plan 144).
 *
 * The OPENSTEP 4.2 SDK ships bsd/machine/psl.h, which includes
 * ARCH_INCLUDE(bsd/, psl.h), but not bsd/i386/psl.h (kernel-private).
 * The definitions below are the Darwin 0.1 kernel/bsd/i386/psl.h text (APSL
 * 1.0, 07_kernel/LICENSES/APSL-1.0.txt); objects that use them are checked
 * against the original bytes when they are adopted.  The notices of that
 * file follow this comment (plan 1131, AGENTS.md).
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
 * Copyright (c) 1992 NeXT Computer, Inc.
 */
/* Modified 2026-12-24: see 07_kernel/MODIFICATIONS.md */
#if	KERNEL_PRIVATE

#ifndef _BSD_I386_PSL_H_
#define _BSD_I386_PSL_H_
 
#import <architecture/i386/frame.h>

#define EFL_ALLCC	(		\
			    EFL_CF |	\
			    EFL_PF |	\
			    EFL_AF |	\
			    EFL_ZF |	\
			    EFL_SF |	\
			    EFL_OF	\
			)
#define EFL_USERSET	( EFL_IF | EFL_SET )
#define EFL_USERCLR	( EFL_VM | EFL_NT | EFL_IOPL | EFL_CLR )

#define PSL_ALLCC	EFL_ALLCC
#define PSL_T		EFL_TF

#endif	/* _BSD_I386_PSL_H_ */

#endif	/* KERNEL_PRIVATE */
