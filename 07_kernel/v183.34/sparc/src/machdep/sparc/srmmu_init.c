/*
 * machdep/sparc/srmmu_init.c -- the start of the reference MMU: the
 * hardware tables, the memory lists of the boot program, the memory
 * regions, and the copy of the boot page tables.
 *
 * Authored for this project (D024, D237; plans 1027 and 1028; D365,
 * D366): written from the original OPENSTEP 4.2 SPARC kernel bytes,
 * text [0xf00a3e40, 0xf00a4de4),
 * __data [0xf0119380, 0xf0119858).
 * The file name and the structure, field, macro, static and variable
 * names are provisional.  The bytes do not decide whether TABLE_ALLOC was
 * a macro or six written loops, nor what the word before the static
 * pointer of insert_in_mem_regions() was (here an unused static).
 * The division of [0xf00a32fc, 0xf00a5308) into sparc_init.c,
 * srmmu_init.c and rmap.c is the user choice (D366); sparc_init.c joined
 * with srmmu_init.c, or srmmu_init.c joined with rmap.c, gives the same
 * bytes.
 */

#import <mach/mach_types.h>
#import <sys/param.h>
#import <vm/vm_page.h>
#import <vm/pmap.h>

#define	PG_SHIFT	12
#define	PG_SIZE		(1 << PG_SHIFT)
#define	PG_OFFSET	(PG_SIZE - 1)
#define	KERN_VA		0xf0000000		/* the kernel half of the address space */

/* a list of memory ranges as the boot program gives it (old interface) */
struct omemlist {
	u_int		om_address;		/* 0x0 */
	u_int		om_size;		/* 0x4 */
	struct omemlist	*om_next;		/* 0x8 */
};

/* a list of memory ranges */
struct memlist {
	unsigned long long	ml_address;	/* 0x0 */
	unsigned long long	ml_size;	/* 0x8 */
	struct memlist		*ml_next;	/* 0x10 */
	struct memlist		*ml_prev;	/* 0x14 */
};
#define	NMEMLIST	50

struct bootmem {
	struct memlist	*bm_installed;		/* 0x0 */
	struct memlist	*bm_phys_avail;		/* 0x4 */
	struct memlist	*bm_virt_avail;		/* 0x8 */
};

/* the services of the boot program */
struct bootops {
	int		bo_version;		/* 0x0 */
	int		bo_w1;			/* 0x4 */
	struct bootmem	*bo_mem;		/* 0x8 */
	int		bo_w3[4];		/* 0xc */
	caddr_t		(*bo_alloc)();		/* 0x1c */
	int		bo_w8[3];		/* 0x20 */
	int		(*bo_quiesce)();	/* 0x2c */
	int		(*bo_getproplen)();	/* 0x30 */
	int		(*bo_getprop)();	/* 0x34 */
	int		bo_w14;			/* 0x38 */
	struct kernboot	*bo_kernboot;		/* 0x3c */
	int		bo_symsize;		/* 0x40 */
};

/* the numbers the pmap module works with */
struct pmapinfo {
	int		pi_w0;			/* 0x0 */
	u_short		pi_h4;			/* 0x4 */
	u_short		pi_h6;			/* 0x6 */
	int		pi_w2;			/* 0x8 */
	u_int		pi_nentries;		/* 0xc */
	u_int		pi_npools;		/* 0x10 */
};

/* an entry of the reference MMU's page tables */
union ptentry {
	struct {
		u_int	pt_pfn:24,		/* physical page number */
			pt_c:1,			/* cacheable */
			pt_m:1,			/* modified */
			pt_r:1,			/* referenced */
			pt_acc:3,		/* access */
			pt_et:2;		/* entry type */
	}	pt_bits;
	u_int	pt_word;
};

extern struct bootops	*bootops;
extern struct pmapinfo	pmap_info;
extern char		*etext, *end;
extern u_int		mem_size;
extern int		afsrbuf[];
extern int		viking, mxcc;
extern u_int		econtig;
extern u_int		*contexts;
extern u_int		first_page;
extern u_int		ioptes, phys_iopte;
extern u_int		context_table;
extern u_int		*kernel_region;
extern u_int		kernel_seg_end;
extern u_int		kernel_seg_entries, kernel_seg_entries_end;
extern u_int		kernel_seg_pools;
extern u_int		kernel_seg_tables, kernel_seg_tables_end;
extern u_int		kernel_seg_tables_phys;

extern u_int		nctxs;
extern int		vac, iom;

extern u_int		mmu_probe();

extern void		init_mem_installed();
extern void		copy_memlist();
extern void		init_mem_regions();
extern u_int		get_from_mem_regions();
extern u_int		va_to_pa();
extern void		pac_flush();
extern void		copy_page_tables();

u_int		Nel1ptbls;
u_int		Nl1ptbl_addr;
u_int		Nl1ptbls;
u_int		cur_l2p;
struct memlist	*cur_memlist;
u_int		eioptes;
u_int		el2ptbls;
u_int		l2ptbl_addr;
u_int		l2ptbls;
struct memlist	memlists[NMEMLIST];
u_int		pcontexts;

int		old_memlist = 0;		/* the boot program gives the old form */
int		physinstalled = 0;
u_int		physmax = 0;
int		physmaxpfn = 0;
struct memlist	*phys_install = 0;
struct memlist	*phys_avail = 0;
struct memlist	*virt_avail = 0;

#define	SEGENT_SIZE	40		/* bytes of one kernel segment entry */

/*
 * Take one hardware table from the boot program at econtig, find its
 * physical address and step econtig over it.
 */
#define	TABLE_ALLOC(va, type, pa, size, align, step) do {		\
	(va) = (type)(*bootops->bo_alloc)(bootops, econtig, (size), (align)); \
	if ((u_int)(va) != econtig)					\
		panic("Cannot allocate memory for srmmu hw table");	\
	(pa) = va_to_pa(va);						\
	if ((pa) == -1)							\
		panic("Invalid physical address for srmmu hw table");	\
	if ((pa) & ((align) - 1))					\
		panic("Physical address not aligned as required");	\
	econtig += (step);						\
} while (0)

void
srmmu_init(limit)
	u_int	limit;
{
	u_int	align, nbytes, ntables, npools, npoolent, nentries, n, pa;

	mmu_getsyncflt();
	mmu_getasyncflt(afsrbuf);
	init_mem_installed();
	econtig = ((u_int)end + PG_OFFSET) & ~PG_OFFSET;
	fill_pmapinfo();

	/* the context table */
	if (viking)
		align = MAX(nctxs * sizeof (u_int), 0x4000);
	else
		align = 0x4000;
	TABLE_ALLOC(contexts, u_int *, pcontexts, nctxs * sizeof (u_int), align,
	    ((nctxs + 1023) >> 10) << PG_SHIFT);

	/* the segment tables */
	nbytes = mem_size / 200;
	if (nbytes > 0x400000)
		nbytes = 0x400000;
	nbytes = round_page(nbytes);
	ntables = nbytes >> 8;
	TABLE_ALLOC(kernel_seg_tables, u_int, kernel_seg_tables_phys, ntables << 8, page_size,
	    ((ntables + 15) >> 4) << PG_SHIFT);
	kernel_seg_end = kernel_seg_tables_phys + (ntables << 8);
	kernel_seg_tables_end = kernel_seg_tables + (ntables << 8);

	/* the region table */
	TABLE_ALLOC(kernel_region, u_int *, Nl1ptbl_addr, 0x2000, PG_SIZE, 0x2000);

	/* the pools */
	npools = nbytes / page_size;
	npoolent = round_page(npools * 32) >> 5;
	TABLE_ALLOC(kernel_seg_pools, u_int, pa, npoolent << 5, page_size,
	    ((npoolent + 127) >> 7) << PG_SHIFT);
	pmap_info.pi_npools = npools;

	/* the entries */
	nentries = npools * pmap_info.pi_h4;
	n = round_page(nentries * SEGENT_SIZE) / SEGENT_SIZE;
	TABLE_ALLOC(kernel_seg_entries, u_int, pa, n * SEGENT_SIZE, page_size,
	    (n * SEGENT_SIZE + PG_OFFSET) & ~PG_OFFSET);
	pmap_info.pi_nentries = nentries;
	kernel_seg_entries_end = kernel_seg_entries + n * SEGENT_SIZE;

	/* the contexts in use */
	TABLE_ALLOC(context_table, u_int, pa, nctxs * 12, page_size,
	    (nctxs * 12 + PG_OFFSET) & ~PG_OFFSET);

	init_kernel_page_tables(npools);
	init_context_table();
	if (viking && mxcc == 0)
		bpt_reg(0, 0x1000);

	if ((*bootops->bo_getproplen)(bootops, "memory-update") == 0)
		(*bootops->bo_getprop)(bootops, "memory-update", 0);
	phys_avail = cur_memlist;
	copy_memlist(bootops->bo_mem->bm_phys_avail, &cur_memlist, old_memlist);
	virt_avail = cur_memlist;
	copy_memlist(bootops->bo_mem->bm_virt_avail, &cur_memlist, old_memlist);
	(*bootops->bo_quiesce)(bootops);

	init_mem_regions(limit);
	copy_page_tables();

	if (iom) {
		first_page = get_from_mem_regions(0x2000, 4);
		phys_iopte = get_from_mem_regions(0x4000, 0x4000);
		ioptes = econtig;
		pmap_map(ioptes, phys_iopte, 0, 0x4000, 7, 0);
		eioptes = ioptes + 0x4000;
		econtig = eioptes;
		if (viking)
			pac_flush(ioptes, eioptes - ioptes);
	}
}

int
address_in_memlist(ml, addr, size)
	struct memlist	*ml;
	u_int		addr;
	u_int		size;
{
	while (ml) {
		if (ml->ml_address <= addr && ml->ml_address + ml->ml_size >= addr + size)
			return (1);
		ml = ml->ml_next;
	}
	return (0);
}

void
copy_memlist(from, top, old)
	struct memlist	*from;
	struct memlist	**top;
	int		old;
{
	struct memlist	*to = *top;
	struct memlist	*prev = to;

	if (old) {
		struct omemlist	*ofrom = (struct omemlist *)from;

		for (; ofrom; ofrom = ofrom->om_next) {
			to->ml_address = ofrom->om_address;
			to->ml_size = ofrom->om_size;
			to->ml_next = 0;
			if (prev == to) {
				to->ml_prev = 0;
				to++;
			} else {
				to->ml_prev = prev;
				prev->ml_next = to;
				to++;
				prev++;
			}
		}
	} else {
		for (; from; from = from->ml_next) {
			to->ml_address = from->ml_address;
			to->ml_size = from->ml_size;
			to->ml_next = 0;
			if (prev == to) {
				to->ml_prev = 0;
				to++;
			} else {
				to->ml_prev = prev;
				prev->ml_next = to;
				to++;
				prev++;
			}
		}
	}
	*top = to;
}

void
installed_top_size(ml, topp, sizep, old)
	struct memlist	*ml;
	int		*topp;
	int		*sizep;
	int		old;
{
	int	top = 0;
	int	pages = 0;
	int	n;

	for (; ml; ml = ml->ml_next) {
		n = (ml->ml_address + ml->ml_size - 1) >> PG_SHIFT;
		if (top < n)
			top = n;
		pages += (u_int)(ml->ml_size >> PG_SHIFT);
	}
	*topp = top;
	*sizep = pages;
}

int
check_boot_version(version)
	int	version;
{
	if (version == 4)
		return (0);
	if (version == 3) {
		prom_printf("NOTICE: using old boot memory list interface\n");
		return (1);
	}
	panic("Wrong boot interface - kernel needs v%d found v%d\n", 4, version);
}

void
init_mem_installed()
{
	old_memlist = check_boot_version(bootops->bo_version);
	if ((*bootops->bo_getproplen)(bootops, "memory-update") == 0)
		(*bootops->bo_getprop)(bootops, "memory-update", 0);
	cur_memlist = memlists;
	phys_install = cur_memlist;
	copy_memlist(bootops->bo_mem->bm_installed, &cur_memlist, old_memlist);
	installed_top_size(phys_install, &physmaxpfn, &physinstalled, old_memlist);
	physmax = physmaxpfn << PG_SHIFT;
	mem_size = physinstalled << PG_SHIFT;
}

void
insert_in_mem_regions(addr, size)
	u_int	addr;
	u_int	size;
{
	static int		unused = 0;
	static mem_region_t	next = 0;

	if (next == 0)
		next = mem_region;
	else if (next > &mem_region[64]) {
		printf("more than %d discontiguous memory chunks\n", 64);
		return;
	}
	next->base_phys_addr = addr;
	next->first_phys_addr = addr;
	next->last_phys_addr = addr + size;
	num_regions++;
	next++;
}

void
init_mem_regions(limit)
	u_int	limit;
{
	struct memlist	*ml;
	mem_region_t	rp;
	u_int		excess, size;

	for (ml = phys_avail; ml; ml = ml->ml_next)
		insert_in_mem_regions((u_int)ml->ml_address, (u_int)ml->ml_size);

	if (limit && limit < mem_size) {
		excess = mem_size - limit;
		mem_size = limit;
		for (rp = &mem_region[num_regions - 1]; excess && rp >= mem_region; rp--) {
			size = rp->last_phys_addr - rp->first_phys_addr;
			if (size <= excess) {
				excess -= size;
				rp->base_phys_addr = 0;
				rp->first_phys_addr = 0;
				rp->last_phys_addr = 0;
				num_regions--;
			} else {
				rp->last_phys_addr -= excess;
				excess = 0;
			}
		}
	}
}

u_int
get_from_mem_regions(size, align)
	u_int	size;
	u_int	align;
{
	mem_region_t	rp;
	u_int		last, addr;

	for (rp = mem_region; rp < &mem_region[num_regions]; rp++) {
		last = rp->first_phys_addr - 1;
		addr = (last + align) & -align;
		if (addr + size <= rp->last_phys_addr) {
			rp->first_phys_addr = addr + size;
			return (addr);
		}
	}
	panic("get_from_mem_regions");
	return (0);
}

u_int
va_to_pfn(va)
	u_int	va;
{
	u_int	pte;

	pte = mmu_probe(va, 0);
	if (pte && (pte & 3))
		return (pte >> 8);
	return (-1);
}

u_int
va_to_pa(va)
	u_int	va;
{
	u_int	pfn;

	pfn = va_to_pfn(va);
	if (pfn != -1)
		return ((pfn << PG_SHIFT) | (va & PG_OFFSET));
	return (-1);
}

void
pac_flush(addr, size)
	u_int	addr;
	u_int	size;
{
	u_int	va, eva, pte;

	va = addr;
	eva = va + size;
	for (; va < eva; va += PG_SIZE) {
		pte = mmu_probe(addr, 0);	/* always the first page, as in the original */
		if (pte && (pte & 3))
			pac_pageflush(pte >> 8);
	}
}

void
srmmu_tlbflush(level, addr, ctx)
	int	level;
	u_int	addr;
	u_int	ctx;
{
	if (level == 3)
		mmu_flushpagectx(addr, ctx);
	else if (level == 2)
		mmu_flushseg(addr, ctx);
	else if (level == 1)
		mmu_flushrgn(addr, ctx);
	else if (level == 0)
		mmu_flushctx(ctx);
	else
		panic("srmmu_tlbflush: bad level %x", level);
}

void
srmmu_vacflush(level, addr, ctx)
	int	level;
	u_int	addr;
	u_int	ctx;
{
	if (level == 3)
		vac_pagectxflush(addr, ctx);
	else if (level == 2)
		vac_segflush(addr, ctx);
	else if (level == 1)
		vac_rgnflush(addr, ctx);
	else if (level == 0)
		vac_ctxflush(ctx);
	else
		panic("srmmu_vacflush: bad level %x", level);
}

int		srmmu_perms[8] = { 0x24, 0x36, 0x2d, 0x3f, 0x9, 0x34, 0x28, 0x38 };

int
is_cacheable(va)
	u_int	va;
{
	if (va >= econtig ||
	    (va >= (u_int)contexts && va <= kernel_seg_pools && mxcc == 0))
		return (0);
	else if (va >= KERN_VA && va <= econtig)
		return (1);
	else
		return (0);
}

void
copy_page_tables()
{
	u_int	i, va;
	u_int	*cp, ptp;
	int	pfn, prot, cacheable;
	union ptentry	pte;

	for (i = KERN_VA >> PG_SHIFT; i <= 0xffffe; i++) {
		va = i << PG_SHIFT;
		pte.pt_word = mmu_probe(va, 0);
		if (pte.pt_word && pte.pt_bits.pt_et == 2) {
			prot = 7;
			cacheable = pte.pt_bits.pt_c;
			if (va >= KERN_VA && va <= (u_int)etext)
				prot = 5;
			if (va >= KERN_VA && va <= econtig)
				cacheable = is_cacheable(va);
			pfn = pte.pt_bits.pt_pfn;
			pmap_map(va, pfn << PG_SHIFT, pfn >> 20, PG_SIZE, prot, cacheable);
			if (viking && pte.pt_bits.pt_c && cacheable == 0)
				pac_pageflush(pfn);
		}
	}

	for (i = KERN_VA >> PG_SHIFT; i <= 0xfffff; i += 0x1000) {
		u_int	rva = i << PG_SHIFT;

		if (kernel_region[*(u_char *)&rva] == 0)
			pmap_expand(kernel_pmap, rva, 2);
	}

	cp = contexts;
	ptp = ((Nl1ptbl_addr >> 6) << 2) | 1;
	for (i = 0; i < nctxs; i++)
		*cp++ = ptp;

	if (vac)
		vac_flush(contexts, econtig - (u_int)contexts);
	mmu_setctp((pcontexts >> 6) << 2);
	mmu_flushall();
	vac_flushall();
}
