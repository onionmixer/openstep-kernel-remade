/*
 * bsd/i386/psl.h -- for the reconstruction (plan 144).
 *
 * The OPENSTEP 4.2 SDK ships bsd/machine/psl.h, which includes
 * ARCH_INCLUDE(bsd/, psl.h), but not bsd/i386/psl.h (kernel-private).
 * The definitions below are the Darwin 0.1 kernel/bsd/i386/psl.h text
 * (APSL 1.0, 07_kernel/LICENSES/APSL-1.0.txt); objects that use them are
 * checked against the original bytes when they are adopted.
 */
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
