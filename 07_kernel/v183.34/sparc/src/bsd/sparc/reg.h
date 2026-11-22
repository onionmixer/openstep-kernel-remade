/*
 * bsd/sparc/reg.h -- authored for the reconstruction (plan 810 test header, plan 811 in 07).
 *
 * The SDK ships bsd/machine/reg.h (ARCH_INCLUDE) but not bsd/sparc/reg.h.  u.u_ar0 is
 * pcb+0x234 (_init_task); _sigreturn stores at +0x238/+0x23c/+0x244/+0x260/+0x278 =
 * indexes 1/2/4/11/17, the PC/nPC/G1/O0/O6(SP) values of the SDK
 * architecture/sparc/reg.h, which this file takes.
 */
#ifdef	KERNEL_PRIVATE
#ifndef	_BSD_SPARC_REG_H_
#define	_BSD_SPARC_REG_H_

#import <architecture/sparc/reg.h>

#endif	/* _BSD_SPARC_REG_H_ */
#endif	/* KERNEL_PRIVATE */
