/*
 *	File:	next/reboot.h
 *	Author:	Avadis Tevanian, Jr.
 *
 *	NeXT specific reboot flags.
 *
 * HISTORY
 * 28-Feb-90  John Seamons (jks) at NeXT
 *	Added RB_COMMAND flag that allows a specific reboot command to be used.
 *
 * 06-Jul-88  Avadis Tevanian (avie) at NeXT, Inc.
 *	Created.
 */
 
#ifndef	_BSD_SPARC_REBOOT_H_
#define _BSD_SPARC_REBOOT_H_

/*
 * Empty file (publicly)
 */
 
#ifdef	KERNEL_PRIVATE

/*
 * Authored for the reconstruction (plan 925 (SPARC); the plan 132 form of bsd/i386/reboot.h): the OPENSTEP 4.2
 * SDK copy above is the public form of this header.  Only flags whose value is proven by the original kernel
 * bytes are restored here.
 */
#define RB_COMMAND	0x00100000	/* new boot command specified (name: SDK m68k reboot.h:23; SPARC original 0xf0013a78) */

#endif	/* KERNEL_PRIVATE */

#endif	_BSD_SPARC_REBOOT_H_
