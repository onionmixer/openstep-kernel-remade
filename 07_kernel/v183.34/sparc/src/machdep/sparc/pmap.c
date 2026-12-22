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

/* Modified 2026-12-19: see 07_kernel/MODIFICATIONS.md */

/*
 * Copyright (c) 1992 NeXT Computer, Inc.
 *
 * Intel386 Family:	Hardware page mapping.
 *
 * HISTORY
 *
 * 9 April 1992 ? at NeXT
 *	Created.
 */

/*
 * pmap.c -- SPARC physical maps on the reference MMU: entering, removing,
 * protecting and looking up mappings, the list of the mappings of each
 * physical page, the modified and referenced bits, copying and clearing
 * physical pages, and the lists of table pools (OPENSTEP 4.2 SPARC
 * kernel): text [0xf009c0a8, 0xf00a14a8), __data [0xf0117b08, 0xf0118d78).
 * The functions that work on the tables themselves are in pmap_srmmu.c.
 *
 * Reconstructed for this project (D024, D237; plans 1031 and 1032; D369,
 * D370): the bodies are written to the original SPARC bytes.  The notices
 * above are kept because these functions have text like that of Darwin 0.1
 * machdep/i386/pmap.c:
 *	pmap_allocate_mapping(), pmap_destroy(), pmap_reference(),
 *	pmap_enter(), pmap_enter_shared_range(), pmap_page_protect(),
 *	pmap_extract(), pmap_clear_modify() and pmap_clear_reference(), and
 *	pmap_enter_range() (the loop of pmap_enter_shared_range()); and, in
 *	part, pmap_remove_all(), pmap_check_page_attrib(),
 *	pmap_is_modified(), pmap_is_referenced() and pmap_attribute().
 * For the other functions no such text was found (plans 1031, 1032).
 *
 * The bytes do not decide whether this was one file: the part from
 * pmap_attribute() on also matches as a file of its own; one file is the
 * user choice (D370).  The file name and the structure, field, macro and
 * variable names are provisional; most names of the counters in struct
 * pmap_info come from the strings and the functions of the original.
 */

#import <mach/mach_types.h>
#import <vm/pmap.h>
#import <vm/vm_kern.h>
#import <vm/vm_page.h>
#import <kern/queue.h>
#import <kern/thread.h>
#import <kern/task.h>
#import <kern/zalloc.h>
#import <sys/types.h>

#define	LEVEL_REGION	1		/* a region table: segment tables */
#define	LEVEL_SEG	2		/* a segment table: page tables */
#define	LEVEL_PAGE	3		/* a page table */

#define	KERN_VA		0xf0000000	/* the kernel half of the address space */
#define	REGION_MASK	0xff000000
#define	SEG_MASK	0xfffc0000
#define	PTE_SIZE	0x1000		/* what one page table entry maps */
#define	SEG_TBL_SIZE	256
#define	NOT_CACHED	0xfff		/* no address is kept */

/* an address as the reference MMU divides it */
struct vaddr {
	u_int	va_region:8,
		va_seg:6,
		va_page:6,
		va_off:12;
};
#define	VA(va)		((struct vaddr *)&(va))

/* an entry of the reference MMU's tables */
struct ptentry {
	u_int	pt_pfn:24,		/* physical page number */
		pt_c:1,			/* cacheable */
		pt_m:1,			/* modified */
		pt_r:1,			/* referenced */
		pt_acc:3,		/* access */
		pt_et:2;		/* entry type */
};
struct ptptr {
	u_int	ptp_base:30,		/* physical address of the table >> 6 */
		ptp_et:2;
};
union upte {
	struct ptentry	b;
	u_int		w;
};
#define	WORD(x)		(*(u_int *)&(x))
#define	ET_PTP		1
#define	ET_PTE		2

/* a page of tables and the descriptors of its tables */
struct pool {
	struct pgdesc	*pl_pgdesc;	/* 0x0 */
	u_int		pl_phys;	/* 0x4 */
	vm_offset_t	pl_va;		/* 0x8 */
	struct pool	*pl_next;	/* 0xc */
	struct pool	*pl_prev;	/* 0x10 */
	struct pool	*pl_link;	/* 0x14: the pools made together */
	struct segdesc	*pl_descs;	/* 0x18 */
	u_short		pl_total;	/* 0x1c */
	u_short		pl_free;	/* 0x1e */
};

struct poolhead {
	struct pool	*ph_next;	/* 0x0 */
	struct pool	*ph_prev;	/* 0x4 */
	int		ph_count;	/* 0x8 */
};

/* the descriptor of a segment table or a page table */
struct segdesc {
	u_int		*sd_table;	/* 0x0 */
	struct pool	*sd_pool;	/* 0x4 */
	struct pmap	*sd_pmap;	/* 0x8 */
	char		sd_pad;		/* 0xc */
	u_char		sd_level;	/* 0xd */
	u_char		sd_index;	/* 0xe: in the pool */
	u_char		sd_valid;	/* 0xf: valid entries */
	u_int		sd_wired[2];	/* 0x10 */
	u_int		sd_mapped[2];	/* 0x18 */
	struct segdesc	*sd_parent;	/* 0x20 */
	vm_offset_t	sd_va;		/* 0x24 */
};

/* what the functions that change an entry get (by value) */
struct tblref {
	struct segdesc	*desc;
};

/* the descriptor of a region table */
struct regdesc {
	u_int		*rd_table;	/* 0x0 */
	struct pool	*rd_pool;	/* 0x4 */
	struct pmap	*rd_pmap;	/* 0x8 */
	char		rd_pad;		/* 0xc */
	u_char		rd_level;	/* 0xd */
	u_char		rd_index;	/* 0xe */
	u_char		rd_valid;	/* 0xf */
	u_int		rd_wired[8];	/* 0x10 */
	u_int		rd_mapped[8];	/* 0x30 */
	int		rd_w20;		/* 0x50 */
};

/* one mapping of a physical page */
struct pv_entry {
	struct pv_entry	*pv_next;	/* 0x0 */
	struct pmap	*pv_pmap;	/* 0x4 */
	u_int		pv_vpn:24,	/* 0x8 */
			pv_flags:8;
};

/* what is known of a physical page: the first mapping is kept here */
struct pgdesc {
	struct pv_entry	pg_pv;		/* 0x0 */
	struct pool	*pg_pool;	/* 0xc */
	u_char		pg_attr;	/* 0x10 */
};
#define	PG_MOD		1
#define	PG_REF		2

/* the addresses the module uses to reach a physical page */
struct tmp_map {
	struct segdesc	*desc;		/* 0x0 */
	vm_offset_t	va;		/* 0x4 */
	simple_lock_data_t lock;	/* 0x8 */
};

struct context {
	queue_chain_t	cx_link;	/* 0x0 */
	struct pmap	*cx_pmap;	/* 0x8 */
};

/* descriptors that are no longer used */
struct garbage {
	queue_chain_t	gb_link;	/* 0x0 */
	struct pool	*gb_pools;	/* 0x8 */
};

/* the numbers the pmap module works with */
struct pmap_info {
	u_short		pi_nptes;	/* 0x0: entries for a vm page */
	u_short		pi_nregtbls;	/* 0x2: tables in a vm page */
	u_short		pi_nsegtbls;	/* 0x4 */
	u_short		pi_nregpools;	/* 0x6: pools whose descriptors fill a vm page */
	u_short		pi_nsegpools;	/* 0x8 */
	int		pi_tksegtbls;	/* 0xc */
	int		pi_tksegpools;	/* 0x10 */
	int		pi_nksegtbls_inuse;	/* 0x14 */
	int		pi_nusegtbls_inuse;	/* 0x18 */
	int		pi_nusegtbls_allocd;	/* 0x1c */
	int		pi_nusegpools;		/* 0x20 */
	int		pi_nuregtbls_inuse;	/* 0x24 */
	int		pi_nuregtbls_allocd;	/* 0x28 */
	int		pi_nuregpools;		/* 0x2c */
	/* how often each function was called */
	int		pi_pmap_vacflush;	/* 0x30 */
	int		pi_pmap_map;	/* 0x34 */
	int		pi_pmap_change_prot;	/* 0x38 */
	int		pi_pmap_create;	/* 0x3c */
	int		pi_pmap_destroy;	/* 0x40 */
	int		pi_pmap_reference;	/* 0x44 */
	int		pi_pmap_page_table_entry;	/* 0x48 */
	int		pi_pmap_page_table_entry_act;	/* 0x4c */
	int		pi_pmap_getpte;	/* 0x50 */
	int		pi_pmap_remove;	/* 0x54 */
	int		pi_pmap_remove_all;	/* 0x58 */
	int		pi_pmap_expand;	/* 0x5c */
	int		pi_pmap_enter_dev;	/* 0x60 */
	int		pi_pmap_enter_cache_spec;	/* 0x64 */
	int		pi_pmap_enter_shared_range;	/* 0x68 */
	int		pi_pmap_copy_on_write;	/* 0x6c */
	int		pi_pmap_move_page;	/* 0x70 */
	int		pi_pmap_protect;	/* 0x74 */
	int		pi_pmap_page_protect;	/* 0x78 */
	int		pi_pmap_change_wiring;	/* 0x7c */
	int		pi_pmap_resident_extract;	/* 0x80 */
	int		pi_pmap_extract;	/* 0x84 */
	int		pi_pmap_clear_page_attrib;	/* 0x88 */
	int		pi_pmap_check_page_attrib;	/* 0x8c */
	int		pi_pmap_collect;	/* 0x90 */
	int		pi_pmap_activate;	/* 0x94 */
	int		pi_pmap_activate_act;	/* 0x98 */
	int		pi_pmap_deactivate;	/* 0x9c */
	int		pi_pmap_kernel;	/* 0xa0 */
	int		pi_pmap_zero_page;	/* 0xa4 */
	int		pi_pmap_copy_page;	/* 0xa8 */
	int		pi_copy_to_phys;	/* 0xac */
	int		pi_copy_from_phys;	/* 0xb0 */
	int		pi_add_pool;	/* 0xb4 */
	int		pi_del_first_pool;	/* 0xb8 */
	int		pi_del_any_pool;	/* 0xbc */
	int		pi_vm_to_srmmu_prot;	/* 0xc0 */
	int		pi_srmmu_to_vm_prot;	/* 0xc4 */
	int		pi_set_invalidpte;	/* 0xc8 */
	int		pi_update_pte;		/* 0xcc */
	int		pi_set_pte;		/* 0xd0 */
	int		pi_set_pte_modref;	/* 0xd4 */
	int		pi_set_ptp;		/* 0xd8 */
	int		pi_set_invalidptp;	/* 0xdc */
	int		pi_pmap_alloc_reg_entry;	/* 0xe0 */
	int		pi_pmap_dealloc_reg_entry;	/* 0xe4 */
	int		pi_pmap_seg_entry;		/* 0xe8 */
	int		pi_pmap_alloc_kseg_entry;	/* 0xec */
	int		pi_pmap_dealloc_kseg_entry;	/* 0xf0 */
	int		pi_pmap_alloc_seg_entry;	/* 0xf4 */
	int		pi_pmap_dealloc_seg_entry;	/* 0xf8 */
	int		pi_pmap_alloc_context;		/* 0xfc */
	int		pi_garbage_collect;		/* 0x100 */
	int		pi_w65;				/* 0x104 */
};

extern u_int		physmax;
extern int		physmaxpfn;
extern int		vac;

extern struct segdesc	*pmap_page_table_entry(), *pmap_scatter_pte();
extern struct segdesc	*pmap_seg_entry(), *pmap_alloc_seg_entry();
extern void		pmap_gather_pte(), pmap_expand(), pmap_enter_range(), pmap_enter_dev();
extern void		pmap_print_info(), pmap_vacflush(), pmap_dealloc_seg_entry();
extern vm_offset_t	pmap_resident_extract();
extern unsigned		vm_mem_ppi();

struct pmap_info	pmap_info;
struct tmp_map		tmp_maps[5];
struct pgdesc		*pg_desc_tbl;
struct poolhead		kseg_active, kseg_semi_active;
struct poolhead		reg_active, reg_semi_active, reg_free;
struct poolhead		seg_active, seg_semi_active, seg_free;
queue_head_t		garbage;
zone_t			garbage_zone, pool_zone, pmap_zone, pv_entry_zone;
pmap_t			active_pmap;
pmap_t			kernel_pmap;
struct context		*context_table;
u_int			wmap0, wmap1, mmap0, mmap1;

int		level3_only = 0;	/* 1: page tables are not gathered */

extern u_int	econtig;
extern u_int	*contexts;
extern int	pmap_initialized;
extern int	pmap_func_info0, pmap_func_info1, pmap_var_info, pmap_opt_info;
extern vm_offset_t vm_alloc_from_regions();

#define	PGDESC(pa)	(&pg_desc_tbl[vm_mem_ppi(pa)])
#define	PV_VA(pv)	((pv)->pv_vpn << 12)
#define	PFN_MASK	0xfffff
#define	SEG_SIZE	0x40000		/* what one segment table entry maps */
#define	REGION_SIZE	0x1000000
#define	VA_END		0xffffe000

/* the place of the entry for va in a table */
#define	PTE_OF(e, va)							\
	((struct ptentry *)						\
	((e)->sd_level == LEVEL_PAGE ?					\
		&(e)->sd_table[VA(va)->va_page] :			\
	 (e)->sd_level == LEVEL_SEG ?					\
		&(e)->sd_table[VA(va)->va_seg] :			\
		&(e)->sd_table[VA(va)->va_region]))

/* the bits of an address that choose the entry of one table */
#define	LEVEL_MASK(e)							\
	((e)->sd_level == LEVEL_PAGE ? ~page_mask :			\
	 (e)->sd_level == LEVEL_SEG ? SEG_MASK : REGION_MASK)

/* what one entry of a table of this level maps */
#define	LEVEL_SIZE(level)						\
	((level) == LEVEL_PAGE ? page_size :				\
	 (level) == LEVEL_SEG ? SEG_SIZE : REGION_SIZE)

/* the address after the entry for va */
#define	NEXT_VA(e, va)							\
	((e)->sd_level == LEVEL_PAGE ? ((va) & ~page_mask) + page_size : \
	 (e)->sd_level == LEVEL_SEG ? ((va) & SEG_MASK) + SEG_SIZE :	\
		((va) & REGION_MASK) + REGION_SIZE)

/* the physical address of va */
#define	PTE_PA(e, ptep, va)						\
	((e)->sd_level == LEVEL_PAGE ?					\
		((ptep)->pt_pfn << 12) + ((va) & 0xfff) :		\
		((ptep)->pt_pfn << 12) + ((va) & ~SEG_MASK))

/* the bit of va in one of the two bitmaps of a descriptor */
#define	TEST_BIT(e, va, sdmap, rdmap)					\
	((e)->sd_level == LEVEL_PAGE ?					\
		((e)->sdmap[(((va) >> 12) & 0x20) >> 5] &		\
		    (1 << (((va) >> 12) & 0x1e))) :			\
	 (e)->sd_level == LEVEL_SEG ?					\
		((e)->sdmap[(((va) >> 18) & 0x20) >> 5] &		\
		    (1 << (((va) >> 18) & 0x1f))) :			\
		(((struct regdesc *)(e))->rdmap[VA(va)->va_region >> 5] & \
		    (1 << (VA(va)->va_region & 0x1f))))
#define	TEST_WIRED(e, va)	TEST_BIT(e, va, sd_wired, rd_wired)
#define	TEST_MAPPED(e, va)	TEST_BIT(e, va, sd_mapped, rd_mapped)

#define	CHANGE_BIT(e, va, sdmap, rdmap, op)				\
	if ((e)->sd_level == LEVEL_PAGE) {				\
		u_int	n_ = (va) >> 12;				\
		(e)->sdmap[(n_ & 0x20) >> 5] op(1 << (n_ & 0x1e));	\
	} else if ((e)->sd_level == LEVEL_SEG) {			\
		u_int	n_ = (va) >> 18;				\
		(e)->sdmap[(n_ & 0x20) >> 5] op(1 << (n_ & 0x1f));	\
	} else {							\
		u_int	n_ = VA(va)->va_region;				\
		((struct regdesc *)(e))->rdmap[n_ >> 5] op(1 << (n_ & 0x1f)); \
	}
#define	OP_SET		|=
#define	OP_CLEAR	&= ~
#define	SET_WIRED(e, va)	CHANGE_BIT(e, va, sd_wired, rd_wired, OP_SET)
#define	CLEAR_WIRED(e, va)	CHANGE_BIT(e, va, sd_wired, rd_wired, OP_CLEAR)
#define	SET_MAPPED(e, va)	CHANGE_BIT(e, va, sd_mapped, rd_mapped, OP_SET)
#define	CLEAR_MAPPED(e, va)	CHANGE_BIT(e, va, sd_mapped, rd_mapped, OP_CLEAR)

#define	PMAP_LOCK(pmap)		simple_lock((simple_lock_t)&(pmap)->pm_lock)
#define	PMAP_UNLOCK(pmap)	simple_unlock((simple_lock_t)&(pmap)->pm_lock)

void
pmap_allocate_mapping(pmap, va, wired)
	pmap_t		pmap;
	vm_offset_t	va;
	int		wired;
{
	pmap->stats.resident_count++;
	if (wired)
		pmap->stats.wired_count++;
}

void
pmap_deallocate_mappings(pmap, va, count, wired)
	pmap_t		pmap;
	vm_offset_t	va;
	int		count, wired;
{
	pmap->stats.wired_count -= wired;
	pmap->stats.resident_count -= count;
	if (pmap->stats.wired_count < 0 || pmap->stats.resident_count < 0)
		panic("pmap_deallocate_mappings");
}

void
pmap_wire_mapping(pmap, va)
	pmap_t		pmap;
	vm_offset_t	va;
{
	pmap->stats.wired_count++;
}

void
pmap_unwire_mapping(pmap, va)
	pmap_t		pmap;
	vm_offset_t	va;
{
	pmap->stats.wired_count--;
}

void
pmap_bootstrap(regions, nregions, first, last)
	mem_region_t	regions;
	int		nregions;
	vm_offset_t	*first, *last;
{
	mem_region_t	rp;
	int		pages, i;
	vm_size_t	size;

	reg_active.ph_count = 0;
	reg_semi_active.ph_count = 0;
	reg_free.ph_count = 0;
	seg_active.ph_count = 0;
	seg_semi_active.ph_count = 0;
	seg_free.ph_count = 0;
	queue_init((queue_t)&reg_active);
	queue_init((queue_t)&reg_semi_active);
	queue_init((queue_t)&reg_free);
	queue_init((queue_t)&seg_active);
	queue_init((queue_t)&seg_semi_active);
	queue_init((queue_t)&seg_free);
	queue_init(&garbage);

	/* a descriptor for every physical page */
	pages = 0;
	for (rp = regions; rp < &regions[nregions]; rp++)
		pages += atop(rp->last_phys_addr - rp->first_phys_addr);
	size = round_page(pages * sizeof (struct pgdesc));
	pg_desc_tbl = (struct pgdesc *)vm_alloc_from_regions(size, page_size);
	blkclr(pg_desc_tbl, size);

	for (i = 0; i < 5; i++) {
		econtig = round_page(econtig);
		tmp_maps[i].va = econtig;
		pmap_map(econtig, 0, 0, page_size, 7, 1);
		tmp_maps[i].desc = pmap_page_table_entry(kernel_pmap, econtig, LEVEL_PAGE);
		simple_lock_init(&tmp_maps[i].lock);
		econtig += page_size;
	}
	*first = VM_MIN_KERNEL_ADDRESS;
	*last = VM_MAX_KERNEL_ADDRESS;
}

vm_offset_t
pmap_map(va, pa, space, size, prot, cacheable)
	vm_offset_t	va, pa;
	u_int		space;
	vm_size_t	size;
	vm_prot_t	prot;
	int		cacheable;
{
	u_int		pfn;
	vm_offset_t	end;
	struct ptentry	*ptep;
	union upte	pte;
	struct tblref	ref;

	pmap_info.pi_pmap_map++;
	if (pmap_initialized)
		panic("pmap_map: pmap initialized");
	pfn = ((space & 0xf) << 20) | ((pa >> 12) & PFN_MASK);
	end = va + size;
	va &= ~0xfff;
	end = (end + 0xfff) & ~0xfff;
	for (; va < end; va += PTE_SIZE, pa += PTE_SIZE, pfn++) {
		while ((ref.desc = pmap_page_table_entry(kernel_pmap, va, 0)) == 0)
			pmap_expand(kernel_pmap, va, LEVEL_PAGE);
		ptep = PTE_OF(ref.desc, va);
		if (ptep->pt_et == ET_PTE) {
			if (ref.desc->sd_level == LEVEL_PAGE ? ptep->pt_pfn != pfn :
			    ref.desc->sd_level == LEVEL_SEG ?
				ptep->pt_pfn != (((pa & SEG_MASK) >> 12) & PFN_MASK) :
				ptep->pt_pfn != (((pa & REGION_MASK) >> 12) & PFN_MASK))
				panic("pmap_map: inconsistent mapping\n");
		} else {
			ptep = (struct ptentry *)&ref.desc->sd_table[VA(va)->va_page];
			pte.w = 0;
			pte.b.pt_pfn = pfn;
			pte.b.pt_acc = vm_to_srmmu_prot(kernel_pmap, prot);
			pte.b.pt_c = cacheable;
			pte.b.pt_et = ET_PTE;
			mmu_writepte(WORD(pte), ptep, va, LEVEL_PAGE, 0);
			if (va == round_page(va)) {
				u_int	n;

				ref.desc->sd_valid++;
				n = va >> 12;
				ref.desc->sd_wired[(n & 0x20) >> 5] |= 1 << (n & 0x1e);
				kernel_pmap->stats.resident_count++;
				kernel_pmap->stats.wired_count++;
			}
			if (level3_only == 0) {
				pmap_gather_pte(kernel_pmap, ref, va);
			}
		}
	}
	return (end);
}

void
pmap_change_prot(va, prot)
	vm_offset_t	va;
	vm_prot_t	prot;
{
	pmap_t		pmap = kernel_pmap;
	struct ptentry	*ptep;
	struct tblref	ref;
	u_int		acc;
	int		s;

	pmap_info.pi_pmap_change_prot++;
	if (prot == 0)
		return;
	s = splvm();
	PMAP_LOCK(pmap);
	ref.desc = pmap_page_table_entry(pmap, va, 0);
	va = va & LEVEL_MASK(ref.desc);
	ptep = PTE_OF(ref.desc, va);
	if (ptep->pt_et == ET_PTE) {
		acc = vm_to_srmmu_prot(pmap, prot);
		update_pte(ref, va, acc, ptep->pt_c);
		PMAP_UNLOCK(pmap);
	}
	splx(s);
}

void
pmap_init()
{
	int		pmaps = 1000, pools = 4000, garbages = 1500;

	pmap_zone = zinit(sizeof (struct pmap), pmaps << 4, 0, 0, "pmap");
	pv_entry_zone = zinit(sizeof (struct pv_entry), 10000 * sizeof (struct pv_entry), 0, 0, "pv_entry");
	pool_zone = zinit(sizeof (struct pool), pools << 4, 0, 0, "pool_zone");
	garbage_zone = zinit(sizeof (struct garbage), garbages << 4, 0, 0, "garbage_zone");
	pmap_initialized = TRUE;
}

pmap_t
pmap_create(size)
	vm_size_t	size;
{
	pmap_t		pmap;
	struct regdesc	*r, *kr;
	u_int		vpn;
	vm_offset_t	va;

	pmap_info.pi_pmap_create++;
	if (size)
		return (0);
	pmap = (pmap_t)zalloc(pmap_zone);
	if (pmap == 0)
		panic("pmap_create: pmap null");
	blkclr(pmap, sizeof (struct pmap));
	pmap->pm_seg_va = pmap->pm_page_va = NOT_CACHED;
	pmap_alloc_reg_entry(pmap);

	/* the kernel's half is the same in every region table */
	r = pmap->pm_region;
	kr = kernel_pmap->pm_region;
	for (vpn = KERN_VA >> 12; vpn <= PFN_MASK; vpn += REGION_SIZE >> 12) {
		va = vpn << 12;
		set_ptp(r, va,
		    ((struct ptptr *)&kr->rd_table[VA(va)->va_region])->ptp_base << 6);
	}
	pmap->pm_lock = 0;
	pmap->pm_context = 0;
	pmap->pm_ref_count = 1;
	return (pmap);
}

void
pmap_destroy(pmap)
	pmap_t		pmap;
{
	int		s, count;

	pmap_info.pi_pmap_destroy++;
	pmap_print_info();
	if (pmap == 0 || pmap == kernel_pmap)
		return;
	s = splvm();
	PMAP_LOCK(pmap);
	count = --pmap->pm_ref_count;
	PMAP_UNLOCK(pmap);
	splx(s);
	if (count == 0) {
		pmap_dealloc_reg_entry(pmap);
		zfree(pmap_zone, (vm_offset_t)pmap);
	}
}

void
pmap_reference(pmap)
	pmap_t		pmap;
{
	int		s;

	pmap_info.pi_pmap_reference++;
	if (pmap != 0) {
		s = splvm();
		PMAP_LOCK(pmap);
		pmap->pm_ref_count++;
		PMAP_UNLOCK(pmap);
		splx(s);
	}
}

/*
 * The descriptor of the table with the entry for va.  With a level: the
 * descriptor of the table of that level, 0 when it is not there.
 */
struct segdesc *
pmap_page_table_entry(pmap, va, level)
	pmap_t		pmap;
	vm_offset_t	va;
	int		level;
{
	struct regdesc	*r;
	struct segdesc	*seg, *page;
	u_int		*table, *stable;
	int		i, j;

	pmap_info.pi_pmap_page_table_entry++;
	if ((va & SEG_MASK) == pmap->pm_page_va)
		return (pmap->pm_page);
	pmap_info.pi_pmap_page_table_entry_act++;
	r = pmap->pm_region;
	table = r->rd_table;
	i = VA(va)->va_region;
	switch (((struct ptentry *)&table[i])->pt_et) {
	case ET_PTP:
		if (level == LEVEL_REGION)
			panic("pmap_page_table_entry: pte expected in region table");
		if ((va & REGION_MASK) == pmap->pm_seg_va)
			seg = pmap->pm_seg;
		else {
			seg = pmap_seg_entry(((struct ptptr *)&table[i])->ptp_base << 6);
			pmap->pm_seg = seg;
			pmap->pm_seg_va = va & REGION_MASK;
		}
		break;
	case ET_PTE:
		if (level == 0 || level == LEVEL_REGION)
			return ((struct segdesc *)r);
		panic("pmap_page_table_entry: pte in l1");
	case 0:
		return (level == LEVEL_REGION ? (struct segdesc *)r : 0);
	default:
		panic("pmap_page_table_entry: pte_reserved(l1)");
	}

	if (seg->sd_table == 0)
		panic("pmap_page_table_entry: seg_entry_t without ptbl");
	stable = seg->sd_table;
	j = VA(va)->va_seg;
	switch (((struct ptentry *)&stable[j])->pt_et) {
	case ET_PTP:
		if (level == LEVEL_SEG)
			panic("pmap_page_table_entry: pte expected in segment table");
		page = pmap_seg_entry(((struct ptptr *)&stable[j])->ptp_base << 6);
		pmap->pm_page = page;
		pmap->pm_page_va = va & SEG_MASK;
		break;
	case ET_PTE:
		if (level == LEVEL_SEG || level == 0)
			return (seg);
		panic("pmap_page_table_entry: pte in l2");
	case 0:
		return (level == LEVEL_SEG ? seg : 0);
	default:
		panic("pmap_page_table_entry: pte_reserved(l2)");
	}

	if (page->sd_table == 0)
		panic("pmap_page_table_entry: page_entry_t without ptbl");
	return (page);
}

/* make a page table of the segment table entry that maps va */
struct segdesc *
pmap_scatter_pte(pmap, ref, va)
	pmap_t		pmap;
	struct tblref	ref;
	vm_offset_t	va;
{
	struct segdesc	*e;
	struct ptentry	*table;
	struct ptentry	pte;
	int		i, s;

	e = pmap_alloc_seg_entry(pmap, va, LEVEL_PAGE);
	s = splvm();
	e->sd_parent = ref.desc;
	table = (struct ptentry *)e->sd_table;
	pte = ((struct ptentry *)ref.desc->sd_table)[VA(va)->va_seg];
	for (i = 0; i < 64; i++) {
		table[i] = pte;
		pte.pt_pfn++;
	}
	e->sd_valid = 64 / pmap_info.pi_nptes;
	e->sd_wired[0] = wmap0;
	e->sd_wired[1] = wmap1;
	if (TEST_MAPPED(ref.desc, va)) {
		e->sd_mapped[0] = mmap0;
		e->sd_mapped[1] = mmap1;
		CLEAR_MAPPED(ref.desc, va)
	}
	set_ptp(ref.desc, va, e->sd_pool->pl_phys + (e->sd_index << 8));
	ref.desc->sd_valid--;
	splx(s);
	return (e);
}

/* can the page table be replaced by one entry of the segment table? */
int
is_ptes_contiguous(ref, mod, refd)
	struct tblref	ref;
	int		*mod, *refd;
{
	struct segdesc	*e = ref.desc;
	struct ptentry	*ptep;
	u_int		pfn, c, acc;
	int		i;

	if (e->sd_valid != 64 / pmap_info.pi_nptes)
		return (0);
	if (e->sd_wired[0] != wmap0 || e->sd_wired[1] != wmap1)
		return (0);
	if (e->sd_mapped[0] != 0 || e->sd_mapped[1] != 0)
		return (0);
	ptep = (struct ptentry *)e->sd_table;
	pfn = ptep->pt_pfn;
	if (pfn & 0x3f)
		return (0);
	*mod = 0;
	*refd = 0;
	c = ptep->pt_c;
	acc = ptep->pt_acc;
	for (i = 0; i < 64; i++) {
		if (ptep->pt_pfn != pfn || ptep->pt_c != c || ptep->pt_acc != acc)
			return (0);
		if (ptep->pt_m)
			*mod = 1;
		if (ptep->pt_r)
			*refd = 1;
		ptep++;
		pfn++;
	}
	return (1);
}

/* replace a page table by one entry of the segment table when it can be done */
void
pmap_gather_pte(pmap, ref, va)
	pmap_t		pmap;
	struct tblref	ref;
	vm_offset_t	va;
{
	int		mod, refd;
	struct segdesc	*p;
	struct tblref	new;
	struct ptentry	*ptep;

	{
		if (is_ptes_contiguous(ref, &mod, &refd) == 0)
			return;
	}
	{
		p = ref.desc->sd_parent;
		va = va & LEVEL_MASK(p);
		ptep = (struct ptentry *)ref.desc->sd_table;
		new.desc = p;
		set_pte(new, va, ptep->pt_pfn, ptep->pt_acc, ptep->pt_c, mod, refd);
		p->sd_valid--;
		SET_WIRED(p, va)
		blkclr(ptep, SEG_TBL_SIZE);
		ref.desc->sd_valid = 0;
		ref.desc->sd_wired[0] = 0;
		ref.desc->sd_wired[1] = 0;
		ref.desc->sd_mapped[0] = 0;
		ref.desc->sd_mapped[1] = 0;
		ref.desc->sd_parent = 0;
		pmap_dealloc_seg_entry(ref.desc);
	}
}

void
pmap_getpte(pmap, va, pte)
	pmap_t		pmap;
	vm_offset_t	va;
	struct ptentry	*pte;
{
	struct segdesc	*e;

	pmap_info.pi_pmap_getpte++;
	WORD(*pte) = 0;
	e = pmap_page_table_entry(pmap, va, 0);
	if (e) {
		*pte = *PTE_OF(e, va);
		pte->pt_pfn |= (PTE_PA(e, pte, va) >> 12) & PFN_MASK;
	}
}

void
pmap_remove(pmap, start, end)
	pmap_t		pmap;
	vm_offset_t	start, end;
{
	vm_offset_t	va, next, v, vend;
	struct tblref	ref;
	struct ptentry	*ptep, *pend;
	struct pgdesc	*pd;
	struct pv_entry	*pv, *n;
	vm_offset_t	pa, p;
	unsigned	ppi;
	int		removed = 0, unwired = 0;
	int		mod, refd, s;

	if (pmap == 0)
		return;
	pmap_info.pi_pmap_remove++;
	s = splvm();
	va = trunc_page(start);
	while (va < end) {
		ref.desc = pmap_page_table_entry(pmap, va, 0);
		if (ref.desc == 0) {
			va = (va + SEG_SIZE) & SEG_MASK;
			continue;
		}
		if (ref.desc->sd_level == LEVEL_PAGE)
			next = (va + SEG_SIZE) & SEG_MASK;
		else if (ref.desc->sd_level == LEVEL_SEG)
			next = (va + REGION_SIZE) & REGION_MASK;
		else
			next = VA_END;
		if (next > end)
			next = end;
		while (va < next) {
			ptep = PTE_OF(ref.desc, va);
			if (ref.desc->sd_level == LEVEL_PAGE)
				pend = ptep + pmap_info.pi_nptes;
			else
				pend = ptep + 1;
			mod = 0;
			refd = 0;
			if (ptep->pt_et == ET_PTE) {
				removed++;
				if (TEST_WIRED(ref.desc, va)) {
					CLEAR_WIRED(ref.desc, va)
					unwired++;
				}
				if ((u_int)ptep->pt_pfn >= physmaxpfn || !vm_valid_page(ptep->pt_pfn << 12)) {
					set_invalidpte(ref, va);
					goto skip;
				}
				pa = PTE_PA(ref.desc, ptep, va);
				while (ptep < pend) {
					if (ptep->pt_m || TEST_MAPPED(ref.desc, va))
						mod = 1;
					if (ptep->pt_r)
						refd = 1;
					ptep++;
				}
				set_invalidpte(ref, va);
				vend = NEXT_VA(ref.desc, va);
				for (v = va, p = pa; v < vend; v += page_size, p += page_size) {
					ppi = vm_mem_ppi(pa);
					pd = &pg_desc_tbl[ppi];
					if (mod) {
						vm_phys_to_vm_page(p)->clean = FALSE;
						pd->pg_attr |= PG_MOD;
					}
					if (refd)
						pd->pg_attr |= PG_REF;
					pv = &pd->pg_pv;
					if (pv->pv_pmap == 0)
						panic("pmap_remove: pmap null in pg_desc");
					if (PV_VA(pv) == v && pv->pv_pmap == pmap) {
						n = pv->pv_next;
						if (n) {
							*pv = *n;
							zfree(pv_entry_zone, (vm_offset_t)n);
						} else
							pv->pv_pmap = 0;
					} else {
						n = pv->pv_next;
						while (n) {
							if (PV_VA(n) == v && n->pv_pmap == pmap)
								break;
							pv = n;
							n = n->pv_next;
						}
						if (n == 0)
							panic("pmap_remove: pmap not found in pv_list");
						pv->pv_next = n->pv_next;
						zfree(pv_entry_zone, (vm_offset_t)n);
					}
				}
			}
		skip:
			va = NEXT_VA(ref.desc, va);
		}
		if (ref.desc->sd_valid == 0)
			pmap_dealloc_seg_entry(ref.desc);
	}
	pmap_deallocate_mappings(pmap, start, removed, unwired);
	splx(s);
}

void
pmap_remove_all(pa)
	vm_offset_t	pa;
{
	vm_offset_t	va;
	struct tblref	ref;
	struct pgdesc	*pd;
	struct pv_entry	*pv, *n;
	pmap_t		pmap;
	struct ptentry	*ptep;
	int		i, mod, refd, s;

	if (pa >= physmax || !vm_valid_page(pa))
		return;
	pmap_info.pi_pmap_remove_all++;
	s = splvm();
	pd = PGDESC(pa);
	pv = &pd->pg_pv;
	while ((pmap = pv->pv_pmap) != 0) {
		mod = 0;
		refd = 0;
		va = PV_VA(pv);
		PMAP_LOCK(pmap);
		ref.desc = pmap_page_table_entry(pmap, va, 0);
		if (ref.desc == 0 || (ptep = PTE_OF(ref.desc, va))->pt_et != ET_PTE) {
			printf("pmap %x; va %x;\n", pmap, va);
			panic("pmap_remove_all: pte null");
		}
		if (PTE_PA(ref.desc, ptep, va) != pa)
			panic("pmap_remove_all: pa not the same");
		if (TEST_WIRED(ref.desc, va))
			panic("pmap_remove_all: remove_all wired page");
		n = pv->pv_next;
		if (n) {
			*pv = *n;
			zfree(pv_entry_zone, (vm_offset_t)n);
		} else
			pv->pv_pmap = 0;
		i = pmap_info.pi_nptes;
		while (i-- > 0) {
			if (ptep->pt_m || TEST_MAPPED(ref.desc, va))
				mod = 1;
			if (ptep->pt_r)
				refd = 1;
			ptep++;
		}
		set_invalidpte(ref, va);
		if (mod) {
			vm_phys_to_vm_page(pa)->clean = FALSE;
			pd->pg_attr |= PG_MOD;
		}
		if (refd)
			pd->pg_attr |= PG_REF;
		if (ref.desc->sd_valid == 0)
			pmap_dealloc_seg_entry(ref.desc);
		pmap_deallocate_mappings(pmap, va, 1, 0);
		PMAP_UNLOCK(pmap);
	}
	splx(s);
}

/* is a new table empty? */
int
check_ptbl(e)
	struct segdesc	*e;
{
	u_int		*table = e->sd_table;
	u_int		i;

	for (i = 0; i < 64; i++)
		if (table[i]) {
			printf("check_ptbl: ptbl at %x not initialized %d - %x\n", table, i, table[i]);
			return (1);
		}
	return (0);
}

void
check_pmap(e)
	struct segdesc	*e;
{
	if (e->sd_pmap == 0)
		printf("pmap is 0 in seg_e\n");
}

/* make the tables for va down to the level */
void
pmap_expand(pmap, va, level)
	pmap_t		pmap;
	vm_offset_t	va;
	int		level;
{
	struct regdesc	*r;
	struct segdesc	*seg, *page;
	struct ptentry	*ptep;
	int		s;

	if (level == LEVEL_REGION)
		return;
	pmap_info.pi_pmap_expand++;
	s = splvm();
	r = pmap->pm_region;
	ptep = (struct ptentry *)&r->rd_table[VA(va)->va_region];
	switch (ptep->pt_et) {
	case ET_PTP:
		if ((va & REGION_MASK) == pmap->pm_seg_va)
			seg = pmap->pm_seg;
		else {
			seg = pmap_seg_entry(((struct ptptr *)ptep)->ptp_base << 6);
			pmap->pm_seg = seg;
			pmap->pm_seg_va = va & REGION_MASK;
		}
		break;
	case ET_PTE:
		panic("pmap_expand: pte in l1");
	case 0:
		splx(s);
		seg = pmap_alloc_seg_entry(pmap, va, LEVEL_SEG);
		if (check_ptbl(seg))
			panic("pmap_expand: page_table non-zero\n");
		check_pmap(seg);
		s = splvm();
		if (ptep->pt_et != 0) {
			splx(s);
			pmap_dealloc_seg_entry(seg);
			return;
		}
		set_ptp(r, va, seg->sd_pool->pl_phys + (seg->sd_index << 8));
		seg->sd_parent = (struct segdesc *)r;
		pmap->pm_seg = seg;
		pmap->pm_seg_va = va & REGION_MASK;
		break;
	default:
		panic("pmap_expand: pte_reserved(l1)");
	}
	if (level == LEVEL_SEG)
		return;

	ptep = (struct ptentry *)&seg->sd_table[VA(va)->va_seg];
	switch (ptep->pt_et) {
	case ET_PTP:
		if ((va & SEG_MASK) != pmap->pm_page_va) {
			page = pmap_seg_entry(((struct ptptr *)ptep)->ptp_base << 6);
			pmap->pm_page = page;
			pmap->pm_page_va = va & SEG_MASK;
		}
		break;
	case ET_PTE:
		panic("pmap_expand: pte in l2");
		return;
	case 0:
		splx(s);
		page = pmap_alloc_seg_entry(pmap, va, LEVEL_PAGE);
		if (check_ptbl(page))
			panic("pmap_expand: page_table non-zero\n");
		check_pmap(page);
		s = splvm();
		if (ptep->pt_et != 0) {
			splx(s);
			pmap_dealloc_seg_entry(page);
			return;
		}
		set_ptp(seg, va, page->sd_pool->pl_phys + (page->sd_index << 8));
		page->sd_parent = seg;
		pmap->pm_page = page;
		pmap->pm_page_va = va & SEG_MASK;
		break;
	default:
		panic("pmap_expand: pte_reserved(l2)");
	}
	splx(s);
}

void
pmap_enter_dev(pmap, va, pa, space, prot, cacheable, wired)
	pmap_t		pmap;
	vm_offset_t	va, pa;
	u_int		space;
	vm_prot_t	prot;
	int		cacheable, wired;
{
	struct tblref	ref;
	struct ptentry	*ptep;
	struct pgdesc	*pd;
	struct pv_entry	*pv;
	u_int		pfn, acc, opfn;
	int		s, was;

	if (pmap == 0)
		return;
	pmap_info.pi_pmap_enter_dev++;
	if (prot == 0) {
		pmap_remove(pmap, va, va + page_size);
		return;
	}
	if (va & (page_size - 1))
		panic("pmap_enter_dev: virtual address not aligned\n");
	pv = 0;
again:
	pfn = ((space & 0xf) << 20) | (pa >> 12);
lookup:
	s = splvm();
	ref.desc = pmap_page_table_entry(pmap, va, 0);
	if (ref.desc == 0) {
		splx(s);
		pmap_expand(pmap, va, LEVEL_PAGE);
		goto lookup;
	}
	ptep = PTE_OF(ref.desc, va);
	opfn = ptep->pt_pfn;
	if (ptep->pt_et == ET_PTE && ref.desc->sd_level == LEVEL_PAGE && opfn == pfn) {
		was = TEST_WIRED(ref.desc, va);
		if (wired && was == 0) {
			SET_WIRED(ref.desc, va)
			pmap_wire_mapping(pmap, va);
		} else if (wired == 0 && was) {
			CLEAR_WIRED(ref.desc, va)
			pmap_unwire_mapping(pmap, va);
		}
		acc = vm_to_srmmu_prot(pmap, prot);
		update_pte(ref, va, acc, cacheable);
	} else {
		if (ptep->pt_et == ET_PTE) {
			splx(s);
			if (ref.desc->sd_level != LEVEL_PAGE) {
				pmap_scatter_pte(pmap, ref, va);
			}
			pmap_remove(pmap, va, va + page_size);
			goto again;
		}
		if (space == 0 && pa < physmax && vm_valid_page(pa)) {
			pd = PGDESC(pa);
			if (pd->pg_pv.pv_pmap == 0) {
				pd->pg_pv.pv_pmap = pmap;
				pd->pg_pv.pv_vpn = va >> 12;
				pd->pg_pv.pv_next = 0;
			} else {
				if (pv == 0) {
					splx(s);
					pv = (struct pv_entry *)zalloc(pv_entry_zone);
					goto again;
				}
				pv->pv_pmap = pmap;
				pv->pv_vpn = va >> 12;
				pv->pv_next = pd->pg_pv.pv_next;
				pd->pg_pv.pv_next = pv;
				pv = 0;
			}
			if ((pd->pg_pv.pv_pmap != pmap || PV_VA(&pd->pg_pv) != va) &&
			    (pd->pg_pv.pv_next->pv_pmap != pmap || PV_VA(pd->pg_pv.pv_next) != va))
				panic("pmap_enter_dev: wrong pg_desc entry1");
		}
		pmap_allocate_mapping(pmap, va, wired);
		set_pte(ref, va, pfn, vm_to_srmmu_prot(pmap, prot), cacheable, 0, 0);
		if (wired) {
			SET_WIRED(ref.desc, va)
		}
	}
	if (level3_only == 0) {
		pmap_gather_pte(pmap, ref, va);
	}
	splx(s);
	if (pv)
		zfree(pv_entry_zone, (vm_offset_t)pv);
}

void
pmap_enter_range(pmap, va, pa, space, size, prot, cacheable, wired)
	pmap_t		pmap;
	vm_offset_t	va, pa;
	u_int		space;
	vm_size_t	size;
	vm_prot_t	prot;
	int		cacheable, wired;
{
	vm_offset_t	end = va + size;

	while (va < end) {
		pmap_enter_dev(pmap, va, pa, space, prot, cacheable, wired);
		va += page_size;
		pa += page_size;
	}
}

void
pmap_enter(pmap, va, pa, prot, wired)
	pmap_t		pmap;
	vm_offset_t	va, pa;
	vm_prot_t	prot;
	boolean_t	wired;
{
	pmap_enter_dev(pmap, va, pa, 0, prot, 1, wired);
}

void
pmap_enter_cache_spec(pmap, va, pa, prot, wired, cache)
	pmap_t		pmap;
	vm_offset_t	va, pa;
	vm_prot_t	prot;
	boolean_t	wired;
	int		cache;
{
	pmap_info.pi_pmap_enter_cache_spec++;
	if (cache == 2)
		pmap_enter_dev(pmap, va, pa, 0, prot, 0, wired);
	else
		pmap_enter_dev(pmap, va, pa, 0, prot, 1, wired);
}

void
pmap_enter_shared_range(pmap, va, size, kva)
	pmap_t		pmap;
	vm_offset_t	va;
	vm_size_t	size;
	vm_offset_t	kva;
{
	vm_offset_t	end;

	pmap_info.pi_pmap_enter_shared_range++;
	end = round_page(va + size);
	while (va < end) {
		pmap_enter(pmap, va, pmap_resident_extract(kernel_pmap, kva), 3, 1);
		va += page_size;
		kva += page_size;
	}
}

void
pmap_copy_on_write(pa)
	vm_offset_t	pa;
{
	vm_offset_t	va;
	struct tblref	ref;
	struct pv_entry	*pv;
	pmap_t		pmap;
	struct ptentry	*ptep;
	u_int		acc;
	int		s;

	if (pa >= physmax || !vm_valid_page(pa))
		return;
	pmap_info.pi_pmap_copy_on_write++;
	s = splvm();
	pv = &PGDESC(pa)->pg_pv;
	if (pv->pv_pmap) {
		goto test;
	loop:
		{
			pmap = pv->pv_pmap;
			va = PV_VA(pv);
			PMAP_LOCK(pmap);
			ref.desc = pmap_page_table_entry(pmap, va, 0);
			if (ref.desc == 0 || (ptep = PTE_OF(ref.desc, va))->pt_et != ET_PTE)
				panic("pmap_copy_on_write: no pte or pte null");
			if (ptep->pt_acc == 1 || ptep->pt_acc == 3 || ptep->pt_acc == 7) {
				acc = vm_to_srmmu_prot(pmap, VM_PROT_READ);
				update_pte(ref, va, acc, ptep->pt_c);
			}
			PMAP_UNLOCK(pmap);
			pv = pv->pv_next;
		}
	test:
		if (pv)
			goto loop;
	}
	splx(s);
}

void
pmap_move_page(from, to, size)
	vm_offset_t	from, to;
	vm_size_t	size;
{
	vm_offset_t	end;
	struct segdesc	*e;
	struct ptentry	*ptep;
	int		level, wired;
	vm_prot_t	prot;

	pmap_info.pi_pmap_move_page++;
	if (size & page_mask)
		panic("pmap_move_page: partial machine independent page");
	end = from + size;
	while (from < end) {
		e = pmap_page_table_entry(kernel_pmap, from, 0);
		if (e == 0)
			panic("pmap_move_page: from not mapped");
		ptep = PTE_OF(e, from);
		if (ptep->pt_et != ET_PTE)
			panic("pmap_move_page: null pte");
		wired = TEST_WIRED(e, from);
		level = e->sd_level;
		prot = srmmu_to_vm_prot(ptep->pt_acc);
		pmap_remove(kernel_pmap, from, from + LEVEL_SIZE(level));
		pmap_enter_range(kernel_pmap, to, ptep->pt_pfn << 12, (ptep->pt_pfn >> 20) & 0xf,
		    LEVEL_SIZE(level), prot, ptep->pt_c, wired);
		from += LEVEL_SIZE(level);
		to += LEVEL_SIZE(level);
	}
}

void
pmap_protect(pmap, start, end, prot)
	pmap_t		pmap;
	vm_offset_t	start, end;
	vm_prot_t	prot;
{
	vm_offset_t	va, next;
	struct tblref	ref;
	struct ptentry	*ptep;
	u_int		acc;
	int		s;

	if (pmap == 0)
		return;
	pmap_info.pi_pmap_protect++;
	if (prot == 0) {
		pmap_remove(pmap, start, end);
		return;
	}
	s = splvm();
	PMAP_LOCK(pmap);
	va = start;
	while (va < end) {
		ref.desc = pmap_page_table_entry(pmap, va, 0);
		if (ref.desc == 0) {
			va = (va + SEG_SIZE) & SEG_MASK;
			continue;
		}
		if (ref.desc->sd_level == LEVEL_PAGE)
			next = (va + SEG_SIZE) & SEG_MASK;
		else if (ref.desc->sd_level == LEVEL_SEG)
			next = (va + REGION_SIZE) & REGION_MASK;
		else
			next = VA_END;
		if (next > end)
			next = end;
		while (va < next) {
			ptep = PTE_OF(ref.desc, va);
			if (ptep->pt_et == ET_PTE) {
				acc = vm_to_srmmu_prot(pmap, VM_PROT_READ);
				update_pte(ref, va, acc, ptep->pt_c);
			}
			va = NEXT_VA(ref.desc, va);
		}
	}
	PMAP_UNLOCK(pmap);
	splx(s);
}

void
pmap_page_protect(pa, prot)
	vm_offset_t	pa;
	vm_prot_t	prot;
{
	pmap_info.pi_pmap_page_protect++;
	switch (prot) {
	case VM_PROT_READ:
	case VM_PROT_READ|VM_PROT_EXECUTE:
		pmap_copy_on_write(pa);
		break;
	case VM_PROT_ALL:
		break;
	default:
		pmap_remove_all(pa);
		break;
	}
}

void
pmap_change_wiring(pmap, va, wired)
	pmap_t		pmap;
	vm_offset_t	va;
	boolean_t	wired;
{
	struct tblref	ref;
	int		s, was;

	pmap_info.pi_pmap_change_wiring++;
	s = splvm();
	ref.desc = pmap_page_table_entry(pmap, va, 0);
	if (ref.desc == 0)
		panic("pmap_change_wiring: null pte");
	if (ref.desc->sd_level != LEVEL_PAGE) {
		splx(s);
		ref.desc = pmap_scatter_pte(pmap, ref, va);
		s = splvm();
	}
	was = TEST_WIRED(ref.desc, va);
	if (wired && was == 0) {
		SET_WIRED(ref.desc, va)
		pmap_wire_mapping(pmap, va);
	} else if (wired == 0 && was) {
		CLEAR_WIRED(ref.desc, va)
		pmap_unwire_mapping(pmap, va);
	}
	splx(s);
}

vm_offset_t
pmap_resident_extract(pmap, va)
	pmap_t		pmap;
	vm_offset_t	va;
{
	struct segdesc	*e;
	struct ptentry	*ptep;

	pmap_info.pi_pmap_resident_extract++;
	e = pmap_page_table_entry(pmap, va, 0);
	if (e == 0)
		return (0);
	ptep = PTE_OF(e, va);
	if (ptep->pt_et != ET_PTE)
		return (0);
	return (PTE_PA(e, ptep, va));
}

vm_offset_t
pmap_extract(pmap, va)
	pmap_t		pmap;
	vm_offset_t	va;
{
	vm_offset_t	pa;
	int		s;

	pmap_info.pi_pmap_extract++;
	s = splvm();
	PMAP_LOCK(pmap);
	pa = pmap_resident_extract(pmap, va);
	PMAP_UNLOCK(pmap);
	splx(s);
	return (pa);
}

void
pmap_clear_page_attrib(pa, bits)
	vm_offset_t	pa;
	int		bits;
{
	vm_offset_t	va;
	struct tblref	ref;
	struct pgdesc	*pd;
	struct pv_entry	*pv;
	pmap_t		pmap;
	struct ptentry	*ptep;
	int		s, ret;

	pmap_info.pi_pmap_clear_page_attrib++;
	pd = PGDESC(pa);
	s = splvm();
	pd->pg_attr &= ~bits;
	pv = &pd->pg_pv;
	while ((pmap = pv->pv_pmap) != 0) {
		va = PV_VA(pv);
		PMAP_LOCK(pmap);
		ref.desc = pmap_page_table_entry(pmap, va, 0);
		if (ref.desc != 0 && (ptep = PTE_OF(ref.desc, va))->pt_et == ET_PTE) {
			ret = set_pte_modref(ref, va, bits & PG_MOD, bits & PG_REF);
			if (ret) {
				if (ret == 2) {
					SET_MAPPED(ref.desc, va)
				}
				if (ret == 1) {
					CLEAR_MAPPED(ref.desc, va)
				}
			}
		}
		PMAP_UNLOCK(pmap);
		pv = pv->pv_next;
		if (pv == 0)
			break;
	}
	splx(s);
}

boolean_t
pmap_check_page_attrib(pa, bits)
	vm_offset_t	pa;
	int		bits;
{
	vm_offset_t	va;
	struct pgdesc	*pd;
	struct pv_entry	*pv;
	pmap_t		pmap;
	struct segdesc	*e;
	struct ptentry	*ptep, *pend;
	int		s;

	pmap_info.pi_pmap_check_page_attrib++;
	pd = PGDESC(pa);
	if ((pd->pg_attr & bits) == bits)
		return (TRUE);
	s = splvm();
	pv = &pd->pg_pv;
	while ((pmap = pv->pv_pmap) != 0) {
		va = PV_VA(pv);
		PMAP_LOCK(pmap);
		e = pmap_page_table_entry(pmap, va, 0);
		if (e != 0 && (ptep = PTE_OF(e, va))->pt_et == ET_PTE) {
			if (e->sd_level == LEVEL_PAGE)
				pend = ptep + pmap_info.pi_nptes;
			else
				pend = ptep + 1;
			while (ptep < pend) {
				if (ptep->pt_m || TEST_MAPPED(e, va))
					pd->pg_attr |= PG_MOD;
				if (ptep->pt_r)
					pd->pg_attr |= PG_REF;
				ptep++;
			}
			if (e->sd_level != LEVEL_PAGE)
				panic("pmap_check_page_attrib: pte not in level-3\n");
			if ((pd->pg_attr & bits) == bits) {
				PMAP_UNLOCK(pmap);
				splx(s);
				return (TRUE);
			}
		}
		PMAP_UNLOCK(pmap);
		pv = pv->pv_next;
		if (pv == 0)
			break;
	}
	splx(s);
	return (FALSE);
}

void
pmap_clear_modify(pa)
	vm_offset_t	pa;
{
	if (pa < physmax && vm_valid_page(pa))
		pmap_clear_page_attrib(pa, PG_MOD);
}

boolean_t
pmap_is_modified(pa)
	vm_offset_t	pa;
{
	return (pa < physmax && vm_valid_page(pa) && pmap_check_page_attrib(pa, PG_MOD));
}

void
pmap_clear_reference(pa)
	vm_offset_t	pa;
{
	if (pa < physmax && vm_valid_page(pa))
		pmap_clear_page_attrib(pa, PG_REF);
}

boolean_t
pmap_is_referenced(pa)
	vm_offset_t	pa;
{
	return (pa < physmax && vm_valid_page(pa) && pmap_check_page_attrib(pa, PG_REF));
}

void
pmap_collect(pmap)
	pmap_t		pmap;
{
	struct garbage	*g;

	pmap_info.pi_pmap_collect++;
	g = (struct garbage *)queue_first(&garbage);
	while (!queue_end(&garbage, (queue_entry_t)g)) {
		garbage_collect(g);
		g = (struct garbage *)queue_next(&g->gb_link);
	}
}

void
pmap_activate(pmap, thread, cpu)
	pmap_t		pmap;
	thread_t	thread;
	int		cpu;
{
	int		ctx;

	pmap_info.pi_pmap_activate++;
	if (active_pmap == pmap && pmap->pm_context && pmap->pm_context->cx_pmap == pmap)
		return;
	pmap_info.pi_pmap_activate_act++;
	PMAP_LOCK(pmap);
	if (pmap == kernel_pmap || thread->task->kernel_privilege) {
		pmap->pm_context = context_table;
		ctx = 0;
	} else {
		ctx = pmap_alloc_context(pmap);
		contexts[ctx] = (((pmap->pm_region->rd_pool->pl_phys +
		    (pmap->pm_region->rd_index << 10)) >> 6) << 2) | ET_PTP;
	}
	mmu_flushctx(ctx);
	vac_ctxflush(ctx);
	mmu_setctx(ctx);
	active_pmap = pmap;
	PMAP_UNLOCK(pmap);
}

void
pmap_deactivate(pmap, thread, cpu)
	pmap_t		pmap;
	thread_t	thread;
	int		cpu;
{
}

pmap_t
pmap_kernel()
{
	pmap_info.pi_pmap_kernel++;
	return (kernel_pmap);
}

void
pmap_zero_page(pa)
	vm_offset_t	pa;
{
	struct tblref	ref;
	vm_offset_t	va;
	int		s;

	s = splvm();
	pmap_info.pi_pmap_zero_page++;
	simple_lock(&tmp_maps[2].lock);
	va = tmp_maps[2].va;
	ref.desc = tmp_maps[2].desc;
	set_pte(ref, va, (trunc_page(pa) >> 12) & PFN_MASK, 7, 1, 0, 0);
	blkclr(va, page_size);
	pmap_vacflush((trunc_page(pa) >> 12) & PFN_MASK);
	simple_unlock(&tmp_maps[2].lock);
	splx(s);
}

void
pmap_copy_page(src, dst)
	vm_offset_t	src, dst;
{
	struct tblref	ref;
	struct segdesc	*sdesc, *ddesc;
	vm_offset_t	sva, dva;
	int		s;

	s = splvm();
	pmap_info.pi_pmap_copy_page++;
	simple_lock(&tmp_maps[1].lock);
	sva = tmp_maps[0].va;
	sdesc = tmp_maps[0].desc;
	dva = tmp_maps[1].va;
	ddesc = tmp_maps[1].desc;
	ref.desc = sdesc;
	set_pte(ref, sva, (trunc_page(src) >> 12) & PFN_MASK, 7, 1, 0, 0);
	ref.desc = ddesc;
	set_pte(ref, dva, (trunc_page(dst) >> 12) & PFN_MASK, 7, 1, 0, 0);
	bcopy(sva, dva, page_size);
	pmap_vacflush((trunc_page(dst) >> 12) & PFN_MASK);
	simple_unlock(&tmp_maps[1].lock);
	splx(s);
}

void
copy_to_phys(src, dst, count)
	vm_offset_t	src, dst;
	vm_size_t	count;
{
	struct tblref	ref;
	struct segdesc	*desc;
	vm_offset_t	va;
	vm_size_t	n;
	int		s;

	s = splvm();
	pmap_info.pi_copy_to_phys++;
	simple_lock(&tmp_maps[3].lock);
	desc = tmp_maps[3].desc;
	va = tmp_maps[3].va;
	while (count) {
		n = page_size - dst % page_size;
		if (count < n)
			n = count;
		ref.desc = desc;
		set_pte(ref, va, (trunc_page(dst) >> 12) & PFN_MASK, 7, 1, 0, 0);
		pmap_vacflush((trunc_page(dst) >> 12) & PFN_MASK);
		bcopy(src, va + dst % page_size, n);
		src += n;
		dst += n;
		count -= n;
	}
	simple_unlock(&tmp_maps[3].lock);
	splx(s);
}

void
copy_from_phys(src, dst, count)
	vm_offset_t	src, dst;
	vm_size_t	count;
{
	struct tblref	ref;
	struct segdesc	*desc;
	vm_offset_t	va;
	vm_size_t	n;
	int		s;

	s = splvm();
	pmap_info.pi_copy_from_phys++;
	simple_lock(&tmp_maps[4].lock);
	desc = tmp_maps[4].desc;
	va = tmp_maps[4].va;
	while (count) {
		n = page_size - src % page_size;
		if (count < n)
			n = count;
		ref.desc = desc;
		set_pte(ref, va, (trunc_page(src) >> 12) & PFN_MASK, 7, 1, 0, 0);
		bcopy(va + src % page_size, dst, n);
		src += n;
		dst += n;
		count -= n;
	}
	simple_unlock(&tmp_maps[4].lock);
	splx(s);
}

void
pmap_update_interrupt()
{
	panic("pmap_update_interrupt: never be called");
}

void
pmap_copy(dst_pmap, src_pmap, dst_addr, len, src_addr)
	pmap_t		dst_pmap, src_pmap;
	vm_offset_t	dst_addr;
	vm_size_t	len;
	vm_offset_t	src_addr;
{
}

void
pmap_update()
{
}

void
pmap_pageable(pmap, start, end, pageable)
	pmap_t		pmap;
	vm_offset_t	start, end;
	boolean_t	pageable;
{
}

#define	PRINT_CALLS(name, n)						\
	if ((n) == 0 && pmap_func_info0)				\
		printf(name " \t=\t%d\n", (n));				\
	else if ((n) && pmap_func_info1)				\
		printf(name " \t=\t%d\n", (n))

void
pmap_print_info()
{
	if (pmap_var_info) {
		printf("----  %d reg tbls/vm page ; %d seg tbls/vm page ----\n",
		    pmap_info.pi_nregtbls, pmap_info.pi_nsegtbls);
		printf("----  %d reg pools/vm page ; %d seg pools/vm page ----\n",
		    pmap_info.pi_nregpools, pmap_info.pi_nsegpools);
		printf("tksegtbls\t\t= %d\n", pmap_info.pi_tksegtbls);
		printf("nksegtbls_inuse\t\t= %d\n", pmap_info.pi_nksegtbls_inuse);
		printf("tksegpools\t\t= %d\n", pmap_info.pi_tksegpools);
		printf("kseg_active.count\t= %d\n", kseg_active.ph_count);
		printf("kseg_semi_active.count\t= %d\n", kseg_semi_active.ph_count);
		printf("nuregtbls_allocd\t= %d\n", pmap_info.pi_nuregtbls_allocd);
		printf("nuregtbls_inuse\t\t= %d\n", pmap_info.pi_nuregtbls_inuse);
		printf("nuregpools\t\t= %d\n", pmap_info.pi_nuregpools);
		printf("reg_free.count\t\t= %d\n", reg_free.ph_count);
		printf("reg_semi_active.count\t= %d\n", reg_semi_active.ph_count);
		printf("reg_active.count\t= %d\n", reg_active.ph_count);
		printf("nusegtbls_allocd\t= %d\n", pmap_info.pi_nusegtbls_allocd);
		printf("nusegtbls_inuse\t\t= %d\n", pmap_info.pi_nusegtbls_inuse);
		printf("nusegpools\t\t= %d\n", pmap_info.pi_nusegpools);
		printf("seg_free.count\t\t= %d\n", seg_free.ph_count);
		printf("seg_semi_active.count\t= %d\n", seg_semi_active.ph_count);
		printf("seg_active.count\t= %d\n", seg_active.ph_count);
	}
	PRINT_CALLS("pmap_vacflush", pmap_info.pi_pmap_vacflush);
	PRINT_CALLS("pmap_map", pmap_info.pi_pmap_map);
	PRINT_CALLS("pmap_change_prot", pmap_info.pi_pmap_change_prot);
	PRINT_CALLS("pmap_create", pmap_info.pi_pmap_create);
	PRINT_CALLS("pmap_destroy", pmap_info.pi_pmap_destroy);
	PRINT_CALLS("pmap_reference", pmap_info.pi_pmap_reference);
	PRINT_CALLS("pmap_page_table_entry", pmap_info.pi_pmap_page_table_entry);
	if (pmap_opt_info) {
		printf("pmap_page_table_entry \t=\t%d\n", pmap_info.pi_pmap_page_table_entry);
		printf("pmap_page_table_entry_act \t=\t%d\n", pmap_info.pi_pmap_page_table_entry_act);
	}
	PRINT_CALLS("pmap_getpte", pmap_info.pi_pmap_getpte);
	PRINT_CALLS("pmap_remove", pmap_info.pi_pmap_remove);
	PRINT_CALLS("pmap_remove_all", pmap_info.pi_pmap_remove_all);
	PRINT_CALLS("pmap_expand", pmap_info.pi_pmap_expand);
	PRINT_CALLS("pmap_enter_dev", pmap_info.pi_pmap_enter_dev);
	PRINT_CALLS("pmap_enter_cache_spec", pmap_info.pi_pmap_enter_cache_spec);
	PRINT_CALLS("pmap_enter_shared_range", pmap_info.pi_pmap_enter_shared_range);
	PRINT_CALLS("pmap_copy_on_write", pmap_info.pi_pmap_copy_on_write);
	PRINT_CALLS("pmap_move_page", pmap_info.pi_pmap_move_page);
	PRINT_CALLS("pmap_protect", pmap_info.pi_pmap_protect);
	PRINT_CALLS("pmap_page_protect", pmap_info.pi_pmap_page_protect);
	PRINT_CALLS("pmap_change_wiring", pmap_info.pi_pmap_change_wiring);
	PRINT_CALLS("pmap_resident_extract", pmap_info.pi_pmap_resident_extract);
	PRINT_CALLS("pmap_extract", pmap_info.pi_pmap_extract);
	PRINT_CALLS("pmap_clear_page_attrib", pmap_info.pi_pmap_clear_page_attrib);
	PRINT_CALLS("pmap_check_page_attrib", pmap_info.pi_pmap_check_page_attrib);
	PRINT_CALLS("pmap_collect", pmap_info.pi_pmap_collect);
	PRINT_CALLS("pmap_activate", pmap_info.pi_pmap_activate);
	if (pmap_opt_info) {
		printf("pmap_activate \t=\t%d\n", pmap_info.pi_pmap_activate);
		printf("pmap_activate_act \t=\t%d\n", pmap_info.pi_pmap_activate_act);
	}
	PRINT_CALLS("pmap_deactivate", pmap_info.pi_pmap_deactivate);
	PRINT_CALLS("pmap_kernel", pmap_info.pi_pmap_kernel);
	PRINT_CALLS("pmap_zero_page", pmap_info.pi_pmap_zero_page);
	PRINT_CALLS("pmap_copy_page", pmap_info.pi_pmap_copy_page);
	PRINT_CALLS("copy_to_phys", pmap_info.pi_copy_to_phys);
	PRINT_CALLS("copy_from_phys", pmap_info.pi_copy_from_phys);
	PRINT_CALLS("add_pool", pmap_info.pi_add_pool);
	PRINT_CALLS("del_first_pool", pmap_info.pi_del_first_pool);
	PRINT_CALLS("del_any_pool", pmap_info.pi_del_any_pool);
	PRINT_CALLS("vm_to_srmmu_prot", pmap_info.pi_vm_to_srmmu_prot);
	PRINT_CALLS("srmmu_to_vm_prot", pmap_info.pi_srmmu_to_vm_prot);
	PRINT_CALLS("set_invalidpte", pmap_info.pi_set_invalidpte);
	PRINT_CALLS("update_pte", pmap_info.pi_update_pte);
	PRINT_CALLS("set_pte", pmap_info.pi_set_pte);
	PRINT_CALLS("set_pte_modref", pmap_info.pi_set_pte_modref);
	PRINT_CALLS("set_ptp", pmap_info.pi_set_ptp);
	PRINT_CALLS("set_invalidptp", pmap_info.pi_set_invalidptp);
	PRINT_CALLS("pmap_alloc_reg_entry", pmap_info.pi_pmap_alloc_reg_entry);
	PRINT_CALLS("pmap_dealloc_reg_entry", pmap_info.pi_pmap_dealloc_reg_entry);
	PRINT_CALLS("pmap_seg_entry", pmap_info.pi_pmap_seg_entry);
	PRINT_CALLS("pmap_alloc_kseg_entry", pmap_info.pi_pmap_alloc_kseg_entry);
	PRINT_CALLS("pmap_dealloc_kseg_entry", pmap_info.pi_pmap_dealloc_kseg_entry);
	PRINT_CALLS("pmap_alloc_seg_entry", pmap_info.pi_pmap_alloc_seg_entry);
	PRINT_CALLS("pmap_dealloc_seg_entry", pmap_info.pi_pmap_dealloc_seg_entry);
	PRINT_CALLS("pmap_alloc_context", pmap_info.pi_pmap_alloc_context);
	PRINT_CALLS("garbage_collect", pmap_info.pi_garbage_collect);
}

kern_return_t
pmap_attribute(pmap, va, size, attribute, value)
	pmap_t		pmap;
	vm_offset_t	va;
	vm_size_t	size;
	vm_machine_attribute_t	attribute;
	vm_machine_attribute_val_t *value;
{
	kern_return_t	ret;
	vm_offset_t	end;
	int		ctx, s;

	if (attribute != MATTR_CACHE)
		return (KERN_INVALID_ARGUMENT);
	if (pmap == 0)
		return (KERN_SUCCESS);
	ret = KERN_SUCCESS;
	va = trunc_page(va);
	s = splvm();
	simple_lock((simple_lock_t)&pmap->pm_lock);
	switch (*value) {
	case MATTR_VAL_CACHE_FLUSH:
	case MATTR_VAL_DCACHE_FLUSH:
	case MATTR_VAL_ICACHE_FLUSH:
		ctx = get_context(pmap);
		if (ctx != -1) {
			end = va + size;
			while (va < end) {
				vac_pagectxflush(va, ctx);
				va += PTE_SIZE;
			}
		}
		break;
	default:
		ret = KERN_INVALID_ARGUMENT;
		break;
	}
	simple_unlock((simple_lock_t)&pmap->pm_lock);
	splx(s);
	return (ret);
}

/* the number of the context of the pmap, -1: it has none */
int
get_context(pmap)
	pmap_t		pmap;
{
	if (pmap->pm_context == 0)
		return (-1);
	if (pmap->pm_context->cx_pmap != pmap)
		return (-1);
	return (pmap->pm_context - context_table);
}

void
pmap_vacflush(pfn)
	u_int		pfn;
{
	vm_offset_t	pa, va;
	struct pv_entry	*pv;
	int		ctx, i, s;

	pmap_info.pi_pmap_vacflush++;
	if (vac && pfn < physmaxpfn) {
		pa = pfn << 12;
		if (vm_valid_page(pa)) {
			s = splvm();
			pv = &pg_desc_tbl[vm_mem_ppi(pa)].pg_pv;
			if (pv->pv_pmap)
				while (pv) {
					va = pv->pv_vpn << 12;
					ctx = get_context(pv->pv_pmap);
					for (i = 0; ctx != -1 && i < pmap_info.pi_nptes; i++) {
						vac_pagectxflush(va, ctx);
						va += PTE_SIZE;
					}
					pv = pv->pv_next;
				}
			splx(s);
		}
	}
}

void
add_pool(head, pool)
	struct poolhead	*head;
	struct pool	*pool;
{
	struct pool	*next;

	pmap_info.pi_add_pool++;
	do {
		next = head->ph_next;
		if (head == (struct poolhead *)next)
			head->ph_prev = pool;
		else
			next->pl_prev = pool;
		pool->pl_next = next;
		pool->pl_prev = (struct pool *)head;
		head->ph_next = pool;
	} while (0);
	head->ph_count++;
}

struct pool *
del_first_pool(head)
	struct poolhead	*head;
{
	struct pool	*pool, *next;

	pmap_info.pi_del_first_pool++;
	do {
		pool = head->ph_next;
		next = pool->pl_next;
		if (head == (struct poolhead *)next)
			head->ph_prev = (struct pool *)head;
		else
			next->pl_prev = (struct pool *)head;
		head->ph_next = next;
	} while (0);
	head->ph_count--;
	return (pool);
}

void
del_any_pool(head, pool)
	struct poolhead	*head;
	struct pool	*pool;
{
	struct pool	*next, *prev;

	pmap_info.pi_del_any_pool++;
	next = pool->pl_next;
	prev = pool->pl_prev;
	if (head == (struct poolhead *)next)
		head->ph_prev = prev;
	else
		next->pl_prev = prev;
	if (head == (struct poolhead *)prev)
		head->ph_next = next;
	else
		prev->pl_next = next;
	head->ph_count--;
}
