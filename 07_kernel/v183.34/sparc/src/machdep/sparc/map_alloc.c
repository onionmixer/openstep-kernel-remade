/* 
 * Mach Operating System
 * Copyright (c) 1987 Carnegie-Mellon University
 * All rights reserved.  The CMU software License Agreement specifies
 * the terms and conditions for use and redistribution.
 */
/*
 *	File:	vm/vm_kern.c
 *	Author:	Avadis Tevanian, Jr., Michael Wayne Young
 *
 *	Copyright (C) 1985, Avadis Tevanian, Jr., Michael Wayne Young
 *
 *	Kernel memory management.
 *
 * HISTORY
 * $Log:	vm_kern.c,v $
 * Revision 2.7  88/10/18  03:44:37  mwyoung
 * 	Give up in kmem_alloc_wait if the request is larger than the
 * 	(sub)map can ever accomodate.
 * 	[88/09/13            mwyoung]
 * 
 * Revision 2.6  88/10/11  10:26:37  rpd
 * 	Added special check for zero size to vm_move.
 * 	[88/10/07  14:26:34  rpd]
 * 
 * Revision 2.5  88/10/01  21:59:58  rpd
 * 	Changed FAST_PAGER_DATA to MACH_XP_FPD.
 * 	[88/09/29  01:11:09  rpd]
 * 
 * Revision 2.4  88/09/25  22:17:08  rpd
 * 	Changed vm_move; dst_map can no longer be VM_MAP_NULL.
 * 	[88/09/24  18:16:39  rpd]
 * 	
 * 	Changed vm_move to return an explicit error indication,
 * 	and pass back the destination address in an argument.
 * 	[88/09/20  16:14:13  rpd]
 * 
 * Revision 2.3  88/08/25  18:27:05  mwyoung
 * 	Include files for FAST_PAGER_DATA.
 * 	[88/08/16  00:36:39  mwyoung]
 * 
 * 06-Aug-88  Avadis Tevanian (avie) at NeXT
 *	Call vm_page_wire for pages in kmem_mb_alloc.  (Keeps total
 *	page count sane).
 *
 * 16-Apr-88  Michael Young (mwyoung) at Carnegie-Mellon University
 *	FAST_PAGER_DATA: De-linted.
 *
 * 28-Jan-88  David Golub (dbg) at Carnegie-Mellon University
 *	In kmem_alloc, preallocate pages for non-XP configurations as
 *	well, to prevent getting non-zero pages that had previously been
 *	paged out.
 *
 * 23-Jan-88  Michael Young (mwyoung) at Carnegie-Mellon University
 *	Make v_to_p_zone non-pageable, as it is commonly used by the
 *	inode pager.
 *
 * 11-Jan-88  Michael Young (mwyoung) at Carnegie-Mellon University
 *	Moved copy_user_to_physical here.  Eliminated old history.
 *
 * 30-Dec-87  David Golub (dbg) at Carnegie-Mellon University
 *	Changed kmem_free to use vm_offset_t for address.
 *
 */

/* Modified 2026-12-20: see 07_kernel/MODIFICATIONS.md */

/*
 * map_alloc.c -- kernel map addresses on a boundary for the SPARC device
 * code (OPENSTEP 4.2 SPARC kernel): text [0xf00aaf0c, 0xf00ab068), no data.
 *
 * Reconstructed for this project (D024, D237; plans 1039 and 1041; D377,
 * D379): written from the original SPARC bytes.  The notice above is that
 * of NeXTMach mk-108.1 vm/vm_kern.c: map_alloc() has the steps of
 * kmem_alloc() there through the insertion of kernel_object and the
 * unlock, for kernel_map only, from address 0 and with an alignment;
 * map_free() is the one statement of kmem_free() there, for kernel_map.
 *
 * Kept as the original has them: no page is allocated or wired here; the
 * results of vm_map_remove(), vm_map_delete() and vm_map_insert() are not
 * looked at; between giving up the first range and asking for the aligned
 * one the map is not locked.
 *
 * The bytes do not show which file these two functions were in; this file,
 * its name and the variable names are provisional.
 */

#import <mach/vm_param.h>
#import <vm/vm_kern.h>

/*
 * Get "size" bytes of kernel addresses on an "align" boundary (a power of 2, or 0).
 */
vm_offset_t
map_alloc(size, align)
	vm_size_t size;
	unsigned int align;
{
	vm_offset_t addr = 0;
	vm_offset_t offset;

	size = round_page(size);
	if (align & (align - 1))
		return (0);
	if (vm_map_find(kernel_map, VM_OBJECT_NULL, (vm_offset_t)0, &addr, size, TRUE) != KERN_SUCCESS)
		return (0);
	if (align && (addr & (align - 1))) {
		vm_map_remove(kernel_map, addr, addr + size);
		addr = (addr + (align - 1)) & ~(align - 1);
		if (vm_map_find(kernel_map, VM_OBJECT_NULL, (vm_offset_t)0, &addr, size, FALSE) != KERN_SUCCESS)
			return (0);
	}
	offset = addr - VM_MIN_KERNEL_ADDRESS;
	vm_object_reference(kernel_object);
	vm_map_lock(kernel_map);
	vm_map_delete(kernel_map, addr, addr + size);
	vm_map_insert(kernel_map, kernel_object, offset, addr, addr + size);
	vm_map_unlock(kernel_map);
	return (addr);
}

void
map_free(addr, size)
	vm_offset_t addr;
	vm_size_t size;
{
	vm_map_remove(kernel_map, trunc_page(addr), round_page(addr + size));
}
