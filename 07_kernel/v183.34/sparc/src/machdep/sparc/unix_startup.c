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

/* Modified 2026-12-18: see 07_kernel/MODIFICATIONS.md */

/*
 * Copyright (c) 1992 NeXT Computer, Inc.
 *
 * Unix data structure initialization.
 *
 * HISTORY
 *
 * 26 May 1992 ? at NeXT
 *	Created from 68k version.
 */

/*
 * machdep/sparc/unix_startup.c -- SPARC: BSD data structures and the buffer pool at boot (plans 958-959, D272, D273;
 * notices and this comment plan 1020, D358).
 *
 * The body of startup follows the 07 x86 machdep/i386/unix_startup.c, which follows Darwin 0.1
 * kernel/machdep/i386/unix_startup.c (the notices above are from that file; machdep/ppc/unix_startup.c of Darwin 0.1
 * has a part of the same text), local names included; parts of startup_early follow buffer_map_sizer there (plan
 * 1019).  Lines marked plan 958 differ from the x86 file.  The text was checked against the original SPARC mach_kernel
 * bytes (D024, D237): startup_early [0xf00aa940, 0xf00aaaf4) and startup [0xf00aaaf4, 0xf00aaf0c), data [0xf011c058,
 * 0xf011c138).
 */

#import <mach/mach_types.h>

#import <vm/vm_kern.h>
#import <vm/vm_page.h>

#import <sys/param.h>
#import <sys/buf.h>
#import <sys/clist.h>
#import <sys/dnlc.h>
#import <sys/mbuf.h>
#import <sys/systm.h>
#import <sys/tty.h>

extern struct tty	cons;
extern struct tty	*cons_tp;
extern char		*mach_title;		/* plan 958: the SPARC original passes its value to kmpopup */
extern vm_offset_t	virtual_avail;		/* plan 958 */
extern int		iom;			/* plan 958 */

int		nbuf = 0;
int		nmfsbuf = 0;
int		bufpages = 0;
int		debug_init_done = 0;		/* plan 958: the SPARC original's __data at 0xf011c064 */
int		show_space = 0;

vm_map_t	buffer_map;

#define valloc(name, type, num)						\
    (name) = (type *)(v); (v) = (vm_offset_t)((name)+(num))

#define MEG	(1024*1024)

/*
 * plan 958: the SPARC startup_early -- the sizes first, then one wired
 * allocation for the clists, the name cache and the buffer headers.
 */
void
startup_early(void)
{
    vm_offset_t		v;
    vm_size_t		size;

    size = nclist * sizeof (struct cblock) + ncsize * sizeof (struct ncache);
    if (bufpages == 0)
	bufpages = atop(mem_size / 50);
    if (nbuf == 0) {
	if ((nbuf = bufpages) < 16)
	    nbuf = 16;
    }
    if (nbuf > 255)
	nbuf = 255;
    if (bufpages > nbuf * (MAXBSIZE / page_size))
	bufpages = nbuf * (MAXBSIZE / page_size);
    size += nbuf * sizeof (struct buf);
    if (nmfsbuf == 0)
	nmfsbuf = nbuf / 2;
    size = round_page(size);
    if (kmem_alloc_wired(kernel_map, &v, size) != KERN_SUCCESS)
	panic("startup_early: no memory");
    blkclr(v, size);
    valloc(cfree, struct cblock, nclist);
    valloc(ncache, struct ncache, ncsize);
    valloc(buf, struct buf, nbuf);
}

startup(
    vm_offset_t		firstaddr
)
{
    unsigned int	i;
    vm_offset_t		v, buffer_max;
    vm_size_t		size;
    int			base, residual;
    extern int		vm_page_free_count;

    cons_tp = &cons;
    cons.t_dev = makedev(12, 0);
    kminit();
    kmpopup(mach_title, 0, 0, 0, 0);	/* plan 958 */
    startup_early();			/* plan 958 */
    firstaddr = virtual_avail;		/* plan 958 */

    panic_init();
    printf(version);

    printf("physical memory = %d.%d%d megabytes.\n",
	mem_size/MEG,
	((mem_size%MEG)*10)/MEG,
	((mem_size%(MEG/10))*100)/MEG);

    /*
     * Find room for the buffer pool, then give it back so the
     * submap below gets the same addresses.
     */
    firstaddr = round_page(firstaddr);
    (void) vm_map_find(kernel_map, vm_object_allocate(0), (vm_offset_t) 0,
		&firstaddr, 8*1024*1024, TRUE);
    vm_map_remove(kernel_map, firstaddr, firstaddr + 8*1024*1024);

    v = firstaddr;
    valloc(buffers, char, MAXBSIZE * nbuf);
    base = bufpages / nbuf;
    residual = bufpages % nbuf;
    v = round_page(v);
    size = v - (vm_offset_t)buffers;

    buffer_map = kmem_suballoc(kernel_map, &firstaddr, &buffer_max,
				size, TRUE);
    (void) vm_map_find(buffer_map, vm_object_allocate(size),
		(vm_offset_t) 0, &firstaddr, size, FALSE);

    /*
     * The first residual buffers get base + 1 pages, the others base;
     * the rest of each buffer is virtual space only.
     */
    for (i = 0; i < nbuf; i++) {
	vm_size_t	thisbsize;
	vm_offset_t	curbuf;

	thisbsize = page_size * (i < residual ? base + 1 : base);
	curbuf = (vm_offset_t)buffers + i * MAXBSIZE;
	vm_map_pageable(buffer_map, curbuf, curbuf + thisbsize, FALSE);
    }

    {
	register int	nbytes;

	nbytes = ptoa(bufpages);
	printf("using %d buffers containing %d.%d%d megabytes of memory\n",
		nbuf,
		nbytes/MEG,
		((nbytes%MEG)*10)/MEG,
		((nbytes%(MEG/10))*100)/MEG);
	nbytes = ptoa(vm_page_free_count);
	printf("available memory = %d.%d%d megabytes. vm_page_free_count = %x\n",
		nbytes/MEG,
		((nbytes%MEG)*10)/MEG,
		((nbytes%(MEG/10))*100)/MEG,
		vm_page_free_count);
    }


    callout_init();			/* plan 958 */
    clock_timer_init();			/* plan 958 */
    mb_map = kmem_suballoc(kernel_map,
		(vm_offset_t *) &mbutl,
		(vm_offset_t *) &embutl,
		(vm_size_t) (nmbclusters * MCLBYTES),
		FALSE);
    debug_init_done = 1;		/* plan 958 */
    if (iom)				/* plan 958 */
	iom_init();
    configure();			/* plan 958 */
    spl0();				/* plan 958 */
}
