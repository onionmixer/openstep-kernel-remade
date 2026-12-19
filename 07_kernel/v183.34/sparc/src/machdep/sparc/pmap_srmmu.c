/*
 * machdep/sparc/pmap_srmmu.c -- the page tables of the reference MMU: the
 * protection codes, the entries of the tables, the pools of region, segment
 * and page tables with their descriptors, the contexts, and the kernel's
 * first tables.
 *
 * Authored for this project (D024, D237; plans 1029 and 1030; D367,
 * D368): written from the original OPENSTEP 4.2 SPARC kernel bytes,
 * text [0xf00a14a8, 0xf00a32a0), __data [0xf0118d78, 0xf0119268).
 * The file name and the structure, field, macro, static and variable
 * names are provisional; most names of the counters in struct pmap_info
 * come from the strings and the functions of the original.  The
 * spelling errors in the panic strings are those of the original.
 * The division of [0xf00a14a8, 0xf00a32fc) into pmap_srmmu.c and
 * simple_lock.c is the user choice (D368); one file with the four lock file
 * functions written out after the others gives the same bytes.
 * Plan 1032 (D370): set_invalidpte(), update_pte(), set_pte() and
 * set_pte_modref() take their struct tblref by value, as pmap.c hands it
 * over; with a pointer to it they give the same bytes.
 */

#import <mach/mach_types.h>
#import <vm/pmap.h>
#import <vm/vm_kern.h>
#import <kern/queue.h>
#import <kern/zalloc.h>
#import <sys/types.h>

#define	LEVEL_REGION	1		/* a region table: segment tables */
#define	LEVEL_SEG	2		/* a segment table: page tables */
#define	LEVEL_PAGE	3		/* a page table */

#define	KERN_VA		0xf0000000	/* the kernel half of the address space */
#define	REGION_MASK	0xff000000
#define	SEG_MASK	0xfffc0000
#define	PTE_SIZE	0x1000		/* what one page table entry maps */
#define	REG_TBL_SIZE	1024
#define	SEG_TBL_SIZE	256
#define	NOT_CACHED	0xfff		/* no address is kept */
#define	MIN_REG_POOLS	10
#define	MIN_SEG_POOLS	100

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
#define	pool_init(h) \
	((h)->ph_next = (h)->ph_prev = (struct pool *)(h), (h)->ph_count = 0)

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

/* what is known of a physical page */
struct pgdesc {
	struct pgdesc	*pg_next;	/* 0x0 */
	struct pmap	*pg_pmap;	/* 0x4 */
	u_int		pg_vpn:24,	/* 0x8 */
			pg_flags:8;
	struct pool	*pg_pool;	/* 0xc */
	int		pg_w4;		/* 0x10 */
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
	int		pi_calls0[36];		/* 0x30 */
	/* how often each function was called */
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

extern struct pmap_info	pmap_info;
extern struct pgdesc	*pg_desc_tbl;
extern struct poolhead	kseg_active, kseg_semi_active;
extern struct poolhead	reg_active, reg_semi_active, reg_free;
extern struct poolhead	seg_active, seg_semi_active, seg_free;
extern queue_head_t	garbage;
extern zone_t		garbage_zone, pool_zone;
extern pmap_t		active_pmap;
extern struct context	*context_table;
extern u_int		nctxs;
extern int		mxcc;
extern u_int		wmap0, wmap1, mmap0, mmap1;

extern struct pool	*del_first_pool();
extern void		add_pool(), del_any_pool();
extern vm_offset_t	pmap_resident_extract();
extern void		check_pmap();
extern void		pmap_dealloc_seg_entry();

int		pmap_func_info0 = 0;	/* print the calls since the last time */
int		pmap_func_info1 = 0;
int		pmap_var_info = 0;
int		pmap_opt_info = 0;
vm_offset_t	vm_first_phys = 0;
vm_offset_t	vm_last_phys = 0;
int		pmap_initialized = 0;

struct pmap	kernel_pmap_store;
struct regdesc	kernel_reg_entry;
u_int		*kernel_region;
u_int		kernel_seg_end;
struct segdesc	*kernel_seg_entries, *kernel_seg_entries_end;
struct pool	*kernel_seg_pools;
u_int		kernel_seg_tables, kernel_seg_tables_end;
u_int		kernel_seg_tables_phys;
queue_head_t	lru_context;

/* the place of the entry for va in a table */
#define	TABLE_ENTRY(e, va, ptep)					\
	if ((e)->sd_level == LEVEL_PAGE)				\
		(ptep) = &(e)->sd_table[VA(va)->va_page];		\
	else if ((e)->sd_level == LEVEL_SEG)				\
		(ptep) = &(e)->sd_table[VA(va)->va_seg];		\
	else								\
		(ptep) = &(e)->sd_table[VA(va)->va_region]

/* the end of the entries of one page */
#define	TABLE_END(e, ptep, end)						\
	if ((e)->sd_level == LEVEL_PAGE)				\
		(end) = (ptep) + pmap_info.pi_nptes;			\
	else								\
		(end) = (ptep) + 1

/* the bits of an address that choose the entry of one table */
#define	LEVEL_MASK(e)							\
	((e)->sd_level == LEVEL_PAGE ? ~page_mask :			\
	 (e)->sd_level == LEVEL_SEG ? SEG_MASK : REGION_MASK)

#define	SET_WIRED(e, va)						\
	if ((e)->sd_level == LEVEL_PAGE) {				\
		u_int	n_ = (va) >> 12;				\
		(e)->sd_wired[(n_ & 0x20) >> 5] |= 1 << (n_ & 0x1e);	\
	} else if ((e)->sd_level == LEVEL_SEG) {			\
		u_int	n_ = (va) >> 18;				\
		(e)->sd_wired[(n_ & 0x20) >> 5] |= 1 << (n_ & 0x1f);	\
	} else {							\
		u_int	n_ = VA(va)->va_region;				\
		((struct regdesc *)(e))->rd_wired[n_ >> 5] |= 1 << (n_ & 0x1f); \
	}

#define	SET_MAPPED(e, va)						\
	if ((e)->sd_level == LEVEL_PAGE) {				\
		u_int	n_ = (va) >> 12;				\
		(e)->sd_mapped[(n_ & 0x20) >> 5] |= 1 << (n_ & 0x1e);	\
	} else if ((e)->sd_level == LEVEL_SEG) {			\
		u_int	n_ = (va) >> 18;				\
		(e)->sd_mapped[(n_ & 0x20) >> 5] |= 1 << (n_ & 0x1f);	\
	} else {							\
		u_int	n_ = VA(va)->va_region;				\
		((struct regdesc *)(e))->rd_mapped[n_ >> 5] |= 1 << (n_ & 0x1f); \
	}

#define	CLEAR_MAPPED(e, va)						\
	if ((e)->sd_level == LEVEL_PAGE) {				\
		u_int	n_ = (va) >> 12;				\
		(e)->sd_mapped[(n_ & 0x20) >> 5] &= ~(1 << (n_ & 0x1e));	\
	} else if ((e)->sd_level == LEVEL_SEG) {			\
		u_int	n_ = (va) >> 18;				\
		(e)->sd_mapped[(n_ & 0x20) >> 5] &= ~(1 << (n_ & 0x1f));	\
	} else {							\
		u_int	n_ = VA(va)->va_region;				\
		((struct regdesc *)(e))->rd_mapped[n_ >> 5] &= ~(1 << (n_ & 0x1f)); \
	}

u_int
vm_to_srmmu_prot(pmap, prot)
	pmap_t		pmap;
	vm_prot_t	prot;
{
	static int	user_prot[8] = { -1, 0, 1, 1, 4, 2, 3, 3 };
	static int	kernel_prot[8] = { -1, 6, 7, 7, 6, 6, 7, 7 };

	pmap_info.pi_vm_to_srmmu_prot++;
	if (prot == VM_PROT_NONE)
		panic("vm_to_srmmu_prot: VM_PROT_NONE");
	if (pmap != kernel_pmap)
		return (user_prot[prot]);
	else
		return (kernel_prot[prot]);
}

vm_prot_t
srmmu_to_vm_prot(acc)
	u_int	acc;
{
	static int	vm_prot[8] = { 1, 3, 5, 7, 4, 1, 5, 7 };

	pmap_info.pi_srmmu_to_vm_prot++;
	return (vm_prot[acc & 7]);
}

void
set_invalidpte(entry, va)
	struct tblref	entry;
	vm_offset_t	va;
{
	u_int		*ptep, *end;
	int		ctx;
	struct ptentry	pte;

	pmap_info.pi_set_invalidpte++;
	if (va & (page_size - 1))
		panic("set_invalidpte: va not aligned\n");
	TABLE_ENTRY(entry.desc, va, ptep);
	TABLE_END(entry.desc, ptep, end);
	entry.desc->sd_valid--;
	ctx = get_context(entry.desc->sd_pmap);
	CLEAR_MAPPED(entry.desc, va)
	check_pmap(entry.desc);
	WORD(pte) = 0;
	while (ptep < end) {
		mmu_writepte(WORD(pte), ptep, va, entry.desc->sd_level, ctx);
		ptep++;
		if (entry.desc->sd_level == LEVEL_PAGE)
			va += PTE_SIZE;
	}
}

void
update_pte(entry, va, acc, cacheable)
	struct tblref	entry;
	vm_offset_t	va;
	u_int		acc;
	int		cacheable;
{
	u_int		*ptep, *end;
	int		ctx;
	struct ptentry	pte;

	pmap_info.pi_update_pte++;
	if (va & (page_size - 1))
		panic("update_pte: va not aligned\n");
	TABLE_ENTRY(entry.desc, va, ptep);
	TABLE_END(entry.desc, ptep, end);
	ctx = get_context(entry.desc->sd_pmap);
	check_pmap(entry.desc);
	while (ptep < end) {
		WORD(pte) = *ptep;
		pte.pt_acc = acc;
		pte.pt_c = cacheable;
		mmu_writepte(WORD(pte), ptep, va, entry.desc->sd_level, ctx);
		ptep++;
		if (entry.desc->sd_level == LEVEL_PAGE)
			va += PTE_SIZE;
	}
}

void
set_pte(entry, va, pfn, acc, cacheable, mod, ref)
	struct tblref	entry;
	vm_offset_t	va;
	u_int		pfn, acc;
	int		cacheable, mod, ref;
{
	u_int		*ptep, *end;
	int		ctx;
	union upte	pte;

	pmap_info.pi_set_pte++;
	if (va & (page_size - 1))
		panic("set_pte: va not aligned\n");
	TABLE_ENTRY(entry.desc, va, ptep);
	TABLE_END(entry.desc, ptep, end);
	entry.desc->sd_valid++;
	ctx = get_context(entry.desc->sd_pmap);
	check_pmap(entry.desc);
	pte.w = 0;
	pte.b.pt_pfn = pfn;
	pte.b.pt_acc = acc;
	pte.b.pt_c = cacheable;
	pte.b.pt_m = mod;
	pte.b.pt_r = ref;
	pte.b.pt_et = ET_PTE;
	while (ptep < end) {
		mmu_writepte(WORD(pte), ptep, va, entry.desc->sd_level, ctx);
		ptep++;
		if (entry.desc->sd_level == LEVEL_PAGE)
			va += PTE_SIZE;
		pte.b.pt_pfn++;
	}
}

/*
 * Clear the modified and the referenced bit; 1: cleared as asked,
 * 2: the page was modified and only the referenced bit was asked for.
 */
int
set_pte_modref(entry, va, mod, ref)
	struct tblref	entry;
	vm_offset_t	va;
	int		mod, ref;
{
	u_int		*ptep, *end;
	int		ctx, ret;
	struct ptentry	pte;

	pmap_info.pi_set_pte_modref++;
	if (va & (page_size - 1))
		panic("set_pte_modref: va not aligned\n");
	TABLE_ENTRY(entry.desc, va, ptep);
	TABLE_END(entry.desc, ptep, end);
	ctx = get_context(entry.desc->sd_pmap);
	ret = 0;
	check_pmap(entry.desc);
	while (ptep < end) {
		WORD(pte) = *ptep;
		if (mod && ref) {
			pte.pt_m = 0;
			pte.pt_r = 0;
			ret = 1;
		} else if (mod) {
			ret = 1;
			pte.pt_m = 0;
		} else if (ref) {
			pte.pt_r = 0;
			if (pte.pt_m) {
				ret = 2;
				pte.pt_m = 0;
			}
		}
		mmu_writepte(WORD(pte), ptep, va, entry.desc->sd_level, ctx);
		ptep++;
		if (entry.desc->sd_level == LEVEL_PAGE)
			va += PTE_SIZE;
	}
	return (ret);
}

void
set_ptp(e, va, pa)
	struct segdesc	*e;
	vm_offset_t	va;
	u_int		pa;
{
	u_int		*ptep;
	int		ctx;
	struct ptptr	ptp;

	pmap_info.pi_set_ptp++;
	TABLE_ENTRY(e, va, ptep);
	e->sd_valid++;
	ptp.ptp_base = pa >> 6;
	ptp.ptp_et = ET_PTP;
	va = va & LEVEL_MASK(e);
	ctx = get_context(e->sd_pmap);
	check_pmap(e);
	mmu_writeptp(WORD(ptp), ptep, va, e->sd_level, ctx);
}

void
set_invalidptp(entry, va)
	struct segdesc	*entry;
	vm_offset_t	va;
{
	struct segdesc	*e = entry;
	u_int		*ptep;
	int		ctx;
	struct ptptr	ptp;

	pmap_info.pi_set_invalidptp++;
	TABLE_ENTRY(e, va, ptep);
	entry->sd_valid--;
	va = va & LEVEL_MASK(e);
	ctx = get_context(e->sd_pmap);
	check_pmap(e);
	WORD(ptp) = 0;
	mmu_writeptp(WORD(ptp), ptep, va, e->sd_level, ctx);
}

void
fill_pmapinfo()
{
	pmap_info.pi_nptes = page_size >> 12;
	if (pmap_info.pi_nptes > 64)
		panic("fill_pmapinfo: virutal page size too big");
	pmap_info.pi_nregtbls = page_size / REG_TBL_SIZE;
	pmap_info.pi_nsegtbls = page_size / SEG_TBL_SIZE;
	pmap_info.pi_nregpools = page_size / (pmap_info.pi_nregtbls * sizeof (struct regdesc));
	pmap_info.pi_nsegpools = page_size / (pmap_info.pi_nsegtbls * sizeof (struct segdesc));
}

void
init_kernel_page_tables(npools)
	int	npools;
{
	int		i, j;
	struct pool	*pool;
	struct segdesc	*e;
	u_int		table, phys;
	struct segdesc	desc, *dp;
	vm_offset_t	va;

	pool_init(&kseg_active);
	pool_init(&kseg_semi_active);

	pool = kernel_seg_pools;
	e = kernel_seg_entries;
	table = kernel_seg_tables;
	phys = kernel_seg_tables_phys;
	for (i = 0; i < npools; i++, pool++) {
		blkclr(table, page_size);
		blkclr(pool, sizeof (struct pool));
		pool->pl_va = table;
		pool->pl_phys = phys;
		pool->pl_total = pmap_info.pi_nsegtbls;
		pool->pl_free = pmap_info.pi_nsegtbls;
		pool->pl_descs = e;
		for (j = 0; j < pmap_info.pi_nsegtbls; j++) {
			blkclr(e, sizeof (struct segdesc));
			e->sd_pool = pool;
			e->sd_level = 0;
			e->sd_index = j;
			e->sd_table = (u_int *)table;
			table += SEG_TBL_SIZE;
			phys += SEG_TBL_SIZE;
			e++;
		}
		add_pool(&kseg_semi_active, pool);
	}

	blkclr(&kernel_reg_entry, sizeof (struct regdesc));
	kernel_reg_entry.rd_level = LEVEL_REGION;
	kernel_pmap = &kernel_pmap_store;
	kernel_pmap->pm_region = &kernel_reg_entry;
	kernel_reg_entry.rd_pmap = kernel_pmap;
	active_pmap = kernel_pmap;
	kernel_reg_entry.rd_table = kernel_region;
	kernel_pmap->pm_context = context_table;
	context_table->cx_pmap = kernel_pmap;
	kernel_pmap->pm_ref_count = 1;
	kernel_pmap->stats.resident_count = kernel_pmap->stats.wired_count = 1;
	kernel_pmap->pm_lock = 0;

	/* the bitmaps of a full page table */
	dp = &desc;
	desc.sd_level = LEVEL_PAGE;
	desc.sd_wired[0] = 0;
	desc.sd_wired[1] = 0;
	desc.sd_mapped[0] = 0;
	desc.sd_mapped[1] = 0;
	va = 0;
	for (i = 0; i < 64; i++) {
		SET_WIRED(dp, va)
		SET_MAPPED(dp, va)
		va += PTE_SIZE;
	}
	wmap0 = desc.sd_wired[0];
	wmap1 = desc.sd_wired[1];
	mmap0 = desc.sd_mapped[0];
	mmap1 = desc.sd_mapped[1];
}

/* the descriptor of the physical page of a pool */
#define	POOL_PGDESC(pool, pd, msg)					\
	(pd) = &pg_desc_tbl[vm_mem_ppi((pool)->pl_phys)];		\
	if ((pd)->pg_pmap != kernel_pmap ||				\
	    (pd)->pg_vpn << 12 != (pool)->pl_va ||			\
	    (pd)->pg_next != 0)						\
		panic(msg)

void
pmap_alloc_reg_entry(pmap)
	pmap_t	pmap;
{
	struct pool	*pool, *prev;
	struct regdesc	*e;
	struct pgdesc	*pd;
	struct garbage	*g;
	vm_offset_t	va, table;
	int		i, j;

	pmap_info.pi_pmap_alloc_reg_entry++;
again:
	{
		if (reg_semi_active.ph_count) {
			pool = del_first_pool(&reg_semi_active);
			if (pool == 0 || pool->pl_free == 0)
				panic("pmap_alloc_reg_entry: reg_semi_active.count");
			e = (struct regdesc *)pool->pl_descs;
			pool->pl_free--;
			for (j = pool->pl_total; j--; e++) {
				if (e->rd_pmap == 0) {
					e->rd_pmap = pmap;
					e->rd_valid = 0;
					if (pool->pl_free == 0)
						add_pool(&reg_active, pool);
					else
						add_pool(&reg_semi_active, pool);
					pmap->pm_region = e;
					pmap_info.pi_nuregtbls_inuse++;
					return;
				}
			}
			return;
		}
		if (reg_free.ph_count) {
			pool = del_first_pool(&reg_free);
			if (pool == 0)
				panic("pmap_alloc_reg_entry: reg_free.count wrong");
			pool->pl_va = 0;
			if (kmem_alloc_wired(kernel_map, &pool->pl_va, page_size))
				panic("pmap_alloc_reg_entry: no memory");
			pool->pl_phys = pmap_resident_extract(kernel_pmap, pool->pl_va);
			if (mxcc == 0)
				pmap_enter_dev(kernel_pmap, pool->pl_va, pool->pl_phys, 0, 7, 0, 1);
			POOL_PGDESC(pool, pd, "pmap_alloc_reg_entry: wrong pg_desc entry");
			pool->pl_pgdesc = pd;
			pd->pg_pool = pool;
			pool->pl_free--;
			e = (struct regdesc *)pool->pl_descs;
			table = pool->pl_va;
			for (i = 0; i < pmap_info.pi_nregtbls; i++, e++) {
				e->rd_table = (u_int *)table;
				table += REG_TBL_SIZE;
			}
			pmap_info.pi_nuregtbls_allocd += pmap_info.pi_nregtbls;
			add_pool(&reg_semi_active, pool);
			goto again;
		} else {
			va = 0;
			if (kmem_alloc_wired(kernel_map, &va, page_size))
				panic("pmap_alloc_reg_entry: no memory");
			prev = 0;
			e = (struct regdesc *)va;
			for (j = 0; j < pmap_info.pi_nregpools; j++) {
				pool = (struct pool *)zalloc(pool_zone);
				blkclr(pool, sizeof (struct pool));
				pool->pl_descs = (struct segdesc *)e;
				pool->pl_total = pmap_info.pi_nregtbls;
				pool->pl_free = pmap_info.pi_nregtbls;
				for (i = 0; i < pmap_info.pi_nregtbls; i++) {
					blkclr(e, sizeof (struct regdesc));
					e->rd_pool = pool;
					e->rd_level = LEVEL_REGION;
					e->rd_index = i;
					e++;
				}
				pool->pl_link = prev;
				add_pool(&reg_free, pool);
				prev = pool;
			}
			pmap_info.pi_nuregpools += pmap_info.pi_nregpools;
			g = (struct garbage *)zalloc(garbage_zone);
			g->gb_pools = prev;
			queue_enter(&garbage, g, struct garbage *, gb_link);
			goto again;
		}
	}
}

void
pmap_dealloc_reg_entry(pmap)
	pmap_t	pmap;
{
	struct regdesc	*e;
	struct pool	*pool;
	struct pgdesc	*pd;

	pmap_info.pi_pmap_dealloc_reg_entry++;
	e = pmap->pm_region;
	if (pmap == kernel_pmap)
		return;
	if (((volatile struct regdesc *)e)->rd_valid > 16)
		panic("pmap_dealloc_reg_entry(valid_cnt %d)\n", e->rd_valid);
	e->rd_pmap = 0;
	pmap_info.pi_nuregtbls_inuse--;
	pool = e->rd_pool;
	if (pool->pl_free == 0) {
		pool->pl_free++;
		del_any_pool(&reg_active, pool);
		add_pool(&reg_semi_active, pool);
	} else
		pool->pl_free++;
	if (pool->pl_free == pool->pl_total && reg_semi_active.ph_count > MIN_REG_POOLS) {
		del_any_pool(&reg_semi_active, pool);
		POOL_PGDESC(pool, pd, "pmap_dealloc_reg_entry: wrong pg_desc entry");
		pd->pg_pool = 0;
		pool->pl_pgdesc = 0;
		kmem_free(pool->pl_va);
		pmap_info.pi_nuregtbls_allocd -= pmap_info.pi_nregtbls;
		pool->pl_va = 0;
		pool->pl_phys = 0;
		add_pool(&reg_free, pool);
	}
}

/* the descriptor of the table at physical address pa */
struct segdesc *
pmap_seg_entry(pa)
	u_int	pa;
{
	u_int		page;
	struct pool	*pool;
	struct pgdesc	*pd;

	pmap_info.pi_pmap_seg_entry++;
	page = pa & ~page_mask;
	if (pa >= kernel_seg_tables_phys && pa <= kernel_seg_end)
		pool = &kernel_seg_pools[(page - kernel_seg_tables_phys) / page_size];
	else {
		pd = &pg_desc_tbl[vm_mem_ppi(page)];
		pool = pd->pg_pool;
		if (pd->pg_pmap != kernel_pmap ||
		    pd->pg_vpn << 12 != pool->pl_va ||
		    pd->pg_next != 0)
			panic("pmap_seg_entry: wrong pg_desc entry");
	}
	return (&pool->pl_descs[(int)(pa - page) >> 8]);
}

struct segdesc *
pmap_alloc_kseg_entry(pmap, va, level)
	pmap_t		pmap;
	vm_offset_t	va;
	int		level;
{
	struct pool	*pool;
	struct segdesc	*e;
	int		i;

	pmap_info.pi_pmap_alloc_kseg_entry++;
	if (kseg_semi_active.ph_count) {
		pool = del_first_pool(&kseg_semi_active);
		if (pool == 0 || pool->pl_free == 0)
			panic("pmap_alloc_kseg_entry: zero kseg_semi_active.count");
		e = pool->pl_descs;
		pool->pl_free--;
		for (i = pool->pl_total; i--; e++) {
			if (e->sd_pmap == 0) {
				e->sd_pmap = pmap;
				e->sd_valid = 0;
				e->sd_wired[0] = 0;
				e->sd_wired[1] = 0;
				e->sd_mapped[0] = 0;
				e->sd_mapped[1] = 0;
				e->sd_parent = 0;
				e->sd_va = va;
				if (pool->pl_free == 0)
					add_pool(&kseg_active, pool);
				else
					add_pool(&kseg_semi_active, pool);
				e->sd_level = level;
				pmap_info.pi_nksegtbls_inuse++;
				return (e);
			}
		}
	}
	panic("pmap_alloc_kseg_entry: zero kseg_semi_active.count");
}

void
pmap_dealloc_kseg_entry(e)
	struct segdesc	*e;
{
	struct segdesc	*parent;
	struct pool	*pool;

	pmap_info.pi_pmap_dealloc_kseg_entry++;
	if (e->sd_valid)
		panic("pmap_dealloc_kseg_entry(valid)");
	if (e->sd_wired[0] || e->sd_wired[1])
		panic("pamp_dealloc_kseg_entry(wired)");
	if (check_ptbl(e))
		panic("pmap_dealloc_kseg_entry: page_table non-zero\n");
	if (e->sd_level == LEVEL_PAGE) {
		e->sd_pmap->pm_page_va = NOT_CACHED;
		e->sd_pmap->pm_page = 0;
		parent = e->sd_parent;
		if (parent) {
			set_invalidptp(parent, e->sd_va & SEG_MASK);
			if (parent->sd_valid == 0)
				pmap_dealloc_seg_entry(parent);
		}
	} else if (e->sd_level == LEVEL_SEG) {
		if (e->sd_va >= KERN_VA)
			return;
		e->sd_pmap->pm_seg_va = NOT_CACHED;
		e->sd_pmap->pm_seg = 0;
		if (e->sd_parent)
			set_invalidptp(e->sd_parent, e->sd_va & REGION_MASK);
	}
	e->sd_pmap = 0;
	pmap_info.pi_nksegtbls_inuse--;
	pool = e->sd_pool;
	if (pool->pl_free == 0) {
		pool->pl_free++;
		del_any_pool(&kseg_active, pool);
		add_pool(&kseg_semi_active, pool);
	} else
		pool->pl_free++;
}

struct segdesc *
pmap_alloc_seg_entry(pmap, va, level)
	pmap_t		pmap;
	vm_offset_t	va;
	int		level;
{
	struct pool	*pool, *prev;
	struct segdesc	*e;
	struct pgdesc	*pd;
	struct garbage	*g;
	vm_offset_t	addr, table;
	int		i, j;

	pmap_info.pi_pmap_alloc_seg_entry++;
	if (pmap == kernel_pmap || va >= KERN_VA)
		return (pmap_alloc_kseg_entry(pmap, va, level));
again:
	{
		if (seg_semi_active.ph_count) {
			pool = del_first_pool(&seg_semi_active);
			if (pool == 0 || pool->pl_free == 0)
				panic("pmap_alloc_seg_entry: seg_semi_active.count");
			e = pool->pl_descs;
			pool->pl_free--;
			for (j = pool->pl_total; j--; e++) {
				if (e->sd_pmap == 0) {
					e->sd_pmap = pmap;
					e->sd_valid = 0;
					e->sd_wired[0] = 0;
					e->sd_wired[1] = 0;
					e->sd_mapped[0] = 0;
					e->sd_mapped[1] = 0;
					e->sd_parent = 0;
					e->sd_va = va;
					if (pool->pl_free == 0)
						add_pool(&seg_active, pool);
					else
						add_pool(&seg_semi_active, pool);
					e->sd_level = level;
					pmap_info.pi_nusegtbls_inuse++;
					return (e);
				}
			}
			return (e);
		}
		if (seg_free.ph_count) {
			pool = del_first_pool(&seg_free);
			if (pool == 0)
				panic("pmap_alloc_seg_entry: seg_free.count wrong");
			pool->pl_va = 0;
			if (kmem_alloc_wired(kernel_map, &pool->pl_va, page_size))
				panic("pmap_alloc_seg_entry: no memory");
			pool->pl_phys = pmap_resident_extract(kernel_pmap, pool->pl_va);
			if (mxcc == 0)
				pmap_enter_dev(kernel_pmap, pool->pl_va, pool->pl_phys, 0, 7, 0, 1);
			POOL_PGDESC(pool, pd, "pmap_alloc_seg_entry: wrong pg_desc entry");
			pool->pl_pgdesc = pd;
			pd->pg_pool = pool;
			pool->pl_free--;
			e = pool->pl_descs;
			table = pool->pl_va;
			for (i = 0; i < pmap_info.pi_nsegtbls; i++, e++) {
				e->sd_table = (u_int *)table;
				table += SEG_TBL_SIZE;
			}
			pmap_info.pi_nusegtbls_allocd += pmap_info.pi_nsegtbls;
			add_pool(&seg_semi_active, pool);
			goto again;
		} else {
			addr = 0;
			if (kmem_alloc_wired(kernel_map, &addr, page_size))
				panic("pmap_alloc_seg_entry: no memory");
			prev = 0;
			e = (struct segdesc *)addr;
			for (j = 0; j < pmap_info.pi_nsegpools; j++) {
				pool = (struct pool *)zalloc(pool_zone);
				blkclr(pool, sizeof (struct pool));
				pool->pl_descs = e;
				pool->pl_total = pmap_info.pi_nsegtbls;
				pool->pl_free = pmap_info.pi_nsegtbls;
				for (i = 0; i < pmap_info.pi_nsegtbls; i++) {
					blkclr(e, sizeof (struct segdesc));
					e->sd_pool = pool;
					e->sd_level = 0;
					e->sd_index = i;
					e++;
				}
				pool->pl_link = prev;
				add_pool(&seg_free, pool);
				prev = pool;
			}
			pmap_info.pi_nusegpools += pmap_info.pi_nsegpools;
			g = (struct garbage *)zalloc(garbage_zone);
			g->gb_pools = prev;
			queue_enter(&garbage, g, struct garbage *, gb_link);
			goto again;
		}
	}
}

void
pmap_dealloc_seg_entry(e)
	struct segdesc	*e;
{
	struct segdesc	*parent;
	struct pool	*pool;
	struct pgdesc	*pd;

	pmap_info.pi_pmap_dealloc_seg_entry++;
	if (e->sd_pmap == kernel_pmap ||
	    (e >= kernel_seg_entries && e <= kernel_seg_entries_end)) {
		pmap_dealloc_kseg_entry(e);
		return;
	}
	if (check_ptbl(e))
		panic("pmap_dealloc_seg_entry: page_table non-zero\n");
	if (e->sd_valid)
		panic("pmap_dealloc_seg_entry(valid)");
	if (e->sd_wired[0] || e->sd_wired[1])
		panic("pamp_dealloc_seg_entry: (wired)");
	if (e->sd_level == LEVEL_PAGE) {
		e->sd_pmap->pm_page_va = NOT_CACHED;
		e->sd_pmap->pm_page = 0;
		parent = e->sd_parent;
		if (parent) {
			set_invalidptp(parent, e->sd_va & SEG_MASK);
			if (parent->sd_valid == 0)
				pmap_dealloc_seg_entry(parent);
		}
	} else if (e->sd_level == LEVEL_SEG) {
		e->sd_pmap->pm_seg_va = NOT_CACHED;
		e->sd_pmap->pm_seg = 0;
		if (e->sd_parent)
			set_invalidptp(e->sd_parent, e->sd_va & REGION_MASK);
	}
	e->sd_pmap = 0;
	pmap_info.pi_nusegtbls_inuse--;
	pool = e->sd_pool;
	if (pool->pl_free == 0) {
		pool->pl_free++;
		del_any_pool(&seg_active, pool);
		add_pool(&seg_semi_active, pool);
	} else
		pool->pl_free++;
	if (pool->pl_free == pool->pl_total && seg_semi_active.ph_count > MIN_SEG_POOLS) {
		del_any_pool(&seg_semi_active, pool);
		POOL_PGDESC(pool, pd, "pmap_dealloc_seg_entry: wrong pg_desc entry");
		pd->pg_pool = 0;
		pool->pl_pgdesc = 0;
		kmem_free(pool->pl_va);
		pmap_info.pi_nusegtbls_allocd -= pmap_info.pi_nsegtbls;
		pool->pl_va = 0;
		pool->pl_phys = 0;
		add_pool(&seg_free, pool);
	}
}

void
init_context_table()
{
	u_int		i;
	struct context	*ctx;

	queue_init(&lru_context);
	for (i = 1; i < nctxs; i++) {
		ctx = &context_table[i];
		ctx->cx_pmap = 0;
		queue_enter_first(&lru_context, ctx, struct context *, cx_link);
	}
}

/* put elt at the front of a queue, in two steps: the old first one, then the head */
#define	LINK_AFTER_HEAD(head, elt)					\
	{								\
		queue_entry_t	next_ = (head)->next;			\
		next_->prev = (elt);					\
		(elt)->next = next_;					\
	}
#define	LINK_HEAD(head, elt)						\
	do {								\
		(elt)->prev = (head);					\
		(head)->next = (elt);					\
	} while (0)

int
pmap_alloc_context(pmap)
	pmap_t	pmap;
{
	struct context	*ctx;

	pmap_info.pi_pmap_alloc_context++;
	ctx = pmap->pm_context;
	if (ctx && ctx->cx_pmap == pmap) {
		remque(&ctx->cx_link);
		LINK_AFTER_HEAD(&lru_context, &ctx->cx_link)
	} else {
		queue_entry_t	prev;

		ctx = (struct context *)lru_context.prev;
		prev = ctx->cx_link.prev;
		if (prev == &lru_context)
			lru_context.next = prev;
		else
			prev->next = &lru_context;
		lru_context.prev = prev;
		pmap->pm_context = ctx;
		ctx->cx_pmap = pmap;
		LINK_AFTER_HEAD(&lru_context, &ctx->cx_link)
	}
	LINK_HEAD(&lru_context, &ctx->cx_link);
	return (ctx - context_table);
}

void
garbage_collect(g)
	struct garbage	*g;
{
	struct pool	*pool, *pools;
	struct segdesc	*descs;

	pmap_info.pi_garbage_collect++;
	pools = g->gb_pools;
	for (pool = pools; pool; pool = pool->pl_link)
		if (pool->pl_va)
			break;
	if (pool)
		return;
	pool = pools;
	while (pool) {
		if (pool->pl_descs->sd_level == LEVEL_REGION) {
			del_any_pool(&reg_free, pool);
			pmap_info.pi_nuregpools--;
		} else if (pool->pl_descs->sd_level >= LEVEL_SEG &&
		    pool->pl_descs->sd_level <= LEVEL_PAGE) {
			del_any_pool(&seg_free, pool);
			pmap_info.pi_nusegpools--;
		}
		zfree(pool_zone, (vm_offset_t)pool);
		descs = pool->pl_descs;
		pool = pool->pl_link;
	}
	remque(&g->gb_link);
	zfree(garbage_zone, (vm_offset_t)g);
	kmem_free(descs);
}
