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

/* Modified 2026-12-11: see 07_kernel/MODIFICATIONS.md */

/*
 * Copyright (c) 1997 Apple Computer, Inc.  All rights reserved.
 * Copyright (c) 1994 NeXT Computer, Inc.  All rights reserved.
 *
 * machdep/ppc/fault_copy.c
 *
 * Machine dependent code for kernel user copy
 *
 * History :
 * 22-Jul-1998 Umesh Vaishampayan      (umeshv@apple.com)
 *     Added safe_bzero().
 *
 * 30-Mar-1998	Umesh Vaishampayan  (umeshv@apple.com)
 *	Made the copy routines more robust.
 *
 * 22-Sep-1997  Umesh Vaishampayan  (umeshv@apple.com)
 *	Fixed error return from ENOENT to ENAMETOOLONG.
 *
 * March, 1997	Umesh Vaishampayan [umeshv@NeXT.com]
 *	Created from sparc.
 *
 */

/*
 * SPARC fault_copy.c (OPENSTEP 4.2 SPARC kernel): text [0xf0097cdc,
 * 0xf0098140); reconstructed for this project (plans 1002 and 1003; D340,
 * D341).  lbcopytoz() has the body of the Darwin 0.1 ppc function above
 * (ANSI form); copyinstr() and copyoutstr() follow its do/while loops and
 * local names where the original bytes agree, without the tmpbuf recover
 * restore, the cioseg() mapping, the DIAGNOSTIC check and ENAMETOOLONG
 * (the SPARC bytes return ENOENT and copy in page_size pieces).
 * copyin(), copyout(), copyinmsg(), copyoutmsg(), copywithin() and
 * copystr() are written from the original SPARC bytes (D024, D237).
 * Local names are provisional.
 */

#import <mach/mach_types.h>
#import <mach/vm_param.h>
#import <sys/param.h>
#import <sys/types.h>
#import <sys/errno.h>
#import <sys/time.h>
#import <sys/kernel.h>
#import <kern/thread.h>
#import <kern/time_stamp.h>
#import <kernserv/clock_timer.h>
#import <kernserv/ns_timer.h>
#import <kernserv/sparc/spl.h>

/*
 * fault_copy -- copies between the kernel and user space with fault
 * recovery: text [0xf0097cdc, 0xf0098140).
 */

extern int		setjmp();
extern void		bcopy();
extern void		pmap_change_prot();
extern vm_offset_t	etext;

int
lbcopytoz(caddr_t from, caddr_t to, unsigned maxlen)
{
	unsigned	l;

	for (l = 0; l < maxlen; l++) {
		if (*from == '\0')
			return (l);
		*to++ = *from++;
	}
	return (maxlen);
}

int
copyinstr(caddr_t from, caddr_t to, unsigned maxlen, unsigned *lencopied)
{
	label_t		jmpbuf;
	unsigned	segroom, room = maxlen;
	caddr_t		oto = to;
	unsigned	l;
	caddr_t		mapped;		/* not used; its stack slot is in the original */
	int		error = 0;

	if (setjmp(&jmpbuf)) {
		error = EFAULT;
	} else {
		current_thread()->recover = (vm_offset_t)&jmpbuf;
		do {
			segroom = MIN(room, page_size - ((vm_offset_t)from & (page_size - 1)));
			l = lbcopytoz(from, to, segroom);
			room -= l;
			from += l;
			to += l;
		} while (l == segroom && room > 0);
		current_thread()->recover = 0;
	}
	if (room == 0)
		error = ENOENT;
	if (error == 0)
		*to++ = '\0';
	if (lencopied)
		*lencopied = to - oto;
	return (error);
}

int
copywithin(caddr_t src, caddr_t dst, unsigned count)
{
	if ((vm_offset_t)dst >= KERNELBASE && (vm_offset_t)dst <= etext) {
		pmap_change_prot(dst, VM_PROT_ALL);
		bcopy(src, dst, count);
		pmap_change_prot(dst, VM_PROT_READ);
	} else
		bcopy(src, dst, count);
	return (0);
}

int
copystr(caddr_t from, caddr_t to, unsigned maxlen, unsigned *lencopied)
{
	unsigned	l;

	for (l = 0; l < maxlen; l++) {
		if ((*to++ = *from++) == '\0') {
			if (lencopied)
				*lencopied = l + 1;
			return (0);
		}
	}
	if (lencopied)
		*lencopied = maxlen;
	return (ENOENT);
}

int
copyoutstr(caddr_t from, caddr_t to, unsigned maxlen, unsigned *lencopied)
{
	label_t		jmpbuf;
	unsigned	segroom, room = maxlen;
	caddr_t		oto = to;
	unsigned	l;
	caddr_t		mapped;		/* not used; its stack slot is in the original */
	int		error = 0;

	if (setjmp(&jmpbuf)) {
		error = EFAULT;
	} else {
		current_thread()->recover = (vm_offset_t)&jmpbuf;
		do {
			segroom = MIN(room, page_size - ((vm_offset_t)to & (page_size - 1)));
			l = lbcopytoz(from, to, segroom);
			room -= l;
			from += l;
			to += l;
		} while (l == segroom && room > 0);
		*to++ = '\0';
		current_thread()->recover = 0;
	}
	if (room == 0)
		error = ENOENT;
	if (lencopied)
		*lencopied = to - oto;
	return (error);
}

int
copyin(caddr_t from, caddr_t to, unsigned len)
{
	label_t	jmpbuf;

	if (setjmp(&jmpbuf))
		return (EFAULT);
	current_thread()->recover = (vm_offset_t)&jmpbuf;
	bcopy(from, to, len);
	current_thread()->recover = 0;
	return (0);
}

int
copyinmsg(caddr_t from, caddr_t to, unsigned len)
{
	return (copyin(from, to, len));
}

int
copyout(caddr_t from, caddr_t to, unsigned len)
{
	label_t	jmpbuf;

	if (setjmp(&jmpbuf))
		return (EFAULT);
	current_thread()->recover = (vm_offset_t)&jmpbuf;
	bcopy(from, to, len);
	current_thread()->recover = 0;
	return (0);
}

int
copyoutmsg(caddr_t from, caddr_t to, unsigned len)
{
	return (copyout(from, to, len));
}
