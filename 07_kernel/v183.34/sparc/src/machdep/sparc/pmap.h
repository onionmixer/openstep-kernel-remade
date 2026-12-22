/*
 * machdep/sparc/pmap.h -- SPARC pmap (plan 810 test header, plan 811 in 07, struct pmap completed by plan 1030; authored, D024).
 * Byte-determined: _task_info loads [map+0x24] then [pmap+0x20] (0xf0073c08-
 * 0xf0073c0c), so stats.resident_count is at +0x20.  The size is 40 bytes
 * (_pmap_create clears them, _pmap_init makes a zone of 40-byte elements).
 * The places and sizes of the eight fields before stats come from the code of
 * [0xf009c0a8, 0xf00a32a0) (plan 1029); their names, the types pointed to and
 * the three tags are provisional, and pm_lock may have been a
 * simple_lock_data_t.  _setup_main calls _pmap_activate(kernel_pmap,
 * first_thread, 0) (0xf006a618); _pmap_deactivate is a function (0xf009f728).
 */

/*
 * The lines marked "(Darwin)" are the same as machdep/i386/pmap.h:42,43,44,46,86,91,92,94,96,118 of Darwin 0.1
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
 * Copyright (c) 1992 NeXT Computer, Inc.
 *
 * Intel386 Family:	Definitions for pmap.
 *
 * HISTORY
 *
 * 15 December 1992 ? at NeXT
 *	Removed ldt from pmap.
 *
 * 22 August 1992 ? at NeXT
 *	Moved 'section' definition over to pmap_private.h.
 *
 * 9 April 1992 ? at NeXT
 *	Created.
 */

#ifndef	_MACHDEP_SPARC_PMAP_H_
#define	_MACHDEP_SPARC_PMAP_H_

#import <mach/vm_param.h>	/* (Darwin) */
#import <mach/vm_prot.h>	/* (Darwin) */
#import <mach/vm_statistics.h>	/* (Darwin) */

#import <kern/lock.h>	/* (Darwin) */

struct regdesc;			/* the three are complete in pmap_srmmu.c */
struct segdesc;
struct context;

typedef struct pmap {	/* (Darwin) */
    struct regdesc	*pm_region;	/* 0x0 */
    struct segdesc	*pm_seg;	/* 0x4: the last segment table */
    struct segdesc	*pm_page;	/* 0x8: the last page table */
    vm_offset_t	pm_seg_va;	/* 0xc */
    vm_offset_t	pm_page_va;	/* 0x10 */
    struct context	*pm_context;	/* 0x14 */
    int		pm_lock;	/* 0x18 */
    int		pm_ref_count;	/* 0x1c */
    struct pmap_statistics	/* (Darwin) */
    			stats;	/* (Darwin) */
} *pmap_t;	/* (Darwin) */

#define PMAP_NULL	((pmap_t) 0)	/* (Darwin) */

typedef enum {	/* plan 1063: the values the SPARC original passes to pmap_enter_cache_spec (0xf0090958-0xf0090964); names as i386 (Darwin) */
    cache_default,
    cache_writethrough,
    cache_disable
} cache_spec_t;

#define PMAP_ACTIVATE(pmap, thread, cpu)	pmap_activate((pmap), (thread), (cpu))
#define PMAP_DEACTIVATE(pmap, thread, cpu)	pmap_deactivate((pmap), (thread), (cpu))

#define pmap_resident_count(pmap)	((pmap)->stats.resident_count)	/* (Darwin) */

#endif	/* _MACHDEP_SPARC_PMAP_H_ */
