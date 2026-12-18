/*
 * machdep/sparc/swift.c -- the swift module: identify, setup, cache
 * start, page table writes and the fault status message.
 *
 * Authored for this project (D024, D237; plans 1022 and 1023; D360,
 * D361): written from the original OPENSTEP 4.2 SPARC kernel bytes,
 * text [0xf009a9f4, 0xf009afe4),
 * __data [0xf0117560, 0xf01176d0).
 * Structure, field, macro, static and variable names and the file name
 * are provisional.  The division of [0xf009a0b0, 0xf009b9d8) into
 * ipltospl.c, mb_machdep.c, module.c, swift.c and vik.c is the user
 * choice (D361); ipltospl.c joined with mb_machdep.c, or module.c joined
 * with swift.c, gives the same bytes.
 */

#import <sys/types.h>
#import <vm/pmap.h>

/* a virtual address and its page table indices */
struct va_index {
	u_int	va_l1:8,
		va_l2:6,
		va_l3:6,
		va_off:12;
};
#define	VA_INDEX(a)	((struct va_index *)&(a))

/* a page table entry; a structure, as struct iopte (see intr_iom.c) */
struct ptentry {
	u_int	pte_int;
};

/* what pmap_page_table_entry() returns (bytes) */
struct ptinfo {
	struct ptentry	*pt_table;	/* 0 */
	int	pt_w1[2];		/* 4 */
	u_char	pt_b12;			/* 12 */
	u_char	pt_level;		/* 13 */
};

#define	PTE_ETYPE(p)	((p) & 3)	/* 1 = table pointer, 2 = entry */

extern int	printf();
extern u_int	getpsr();
extern int	cache;
extern u_int	etext;
extern char	*vac_mode;
extern int	small_4m, no_vme, no_mix, hat_cachesync_bug;

extern struct ptinfo	*pmap_page_table_entry();
extern u_int	swift_getversion();
extern void	srmmu_tlbflush(), srmmu_vacflush(), mmu_flushall(), swapl();
extern void	srmmu_mmu_flushall();

extern void	swift_vac_init_asm(), swift_mmu_chk_wdreset(), swift_mmu_getasyncflt();
extern void	swift_cache_on(), swift_vac_flushall(), swift_vac_usrflush();
extern void	swift_vac_ctxflush(), swift_vac_rgnflush(), swift_vac_segflush();
extern void	swift_vac_pageflush(), swift_vac_pagectxflush(), swift_vac_flush();
extern void	swift_mmu_writepte(), swift_mmu_print_sfsr(), swift_mmu_writeptp();

extern void	(*v_mmu_flushctx)(), (*v_mmu_flushrgn)(), (*v_mmu_flushseg)();
extern void	(*v_mmu_getasyncflt)(), (*v_mmu_chk_wdreset)(), (*v_mmu_print_sfsr)();
extern void	(*v_mmu_writepte)(), (*v_mmu_writeptp)();
extern void	(*v_vac_init)(), (*v_vac_flushall)(), (*v_vac_usrflush)(), (*v_vac_ctxflush)();
extern void	(*v_vac_rgnflush)(), (*v_vac_segflush)(), (*v_vac_pageflush)();
extern void	(*v_vac_pagectxflush)(), (*v_vac_flush)(), (*v_cache_on)(), (*v_cache_sync)();

int	swift_kdnc = -1;
int	swift_kdnx = 1;
static u_int	swift_version = 0;
int	swift = 0;

#define	SWIFT_PTE_ACC(va) {							\
	ptp = pmap_page_table_entry(kernel_pmap, (va), 0);			\
	a = (va);								\
	if (ptp->pt_level == 3)							\
		pte = &ptp->pt_table[VA_INDEX(a)->va_l3];				\
	else if (ptp->pt_level == 2)						\
		pte = &ptp->pt_table[VA_INDEX(a)->va_l2];				\
	else									\
		pte = &ptp->pt_table[VA_INDEX(a)->va_l1];				\
	pte->pte_int = (pte->pte_int & ~0x1c) | 0x14;				\
}

void
swift_vac_init()
{
	register struct ptinfo *ptp;
	register struct ptentry *pte;
	u_int a;

	swift_vac_init_asm();
	vac_mode = "WRITETHRU";
	if (swift_kdnx == 1) {
		SWIFT_PTE_ACC(0xfefe0000);
		SWIFT_PTE_ACC(0xfefea000);
		mmu_flushall();
	}
}

int
swift_module_identify(mcr)
	int mcr;
{
	return ((getpsr() >> 24) == 4);
}

void
swift_module_setup(mcr)
	int mcr;
{
	register int kdnc, kdnx;

	kdnc = 0;
	kdnx = 0;
	swift_version = swift_getversion() >> 24;
	swift = 0;
	small_4m = 1;
	no_vme = 0;
	no_mix = 0;
	hat_cachesync_bug = 0;
	v_mmu_writeptp = swift_mmu_writeptp;
	v_mmu_print_sfsr = swift_mmu_print_sfsr;
	v_mmu_writepte = swift_mmu_writepte;
	v_mmu_chk_wdreset = swift_mmu_chk_wdreset;
	v_mmu_getasyncflt = swift_mmu_getasyncflt;
	v_vac_init = swift_vac_init;
	v_cache_on = swift_cache_on;
	v_cache_sync = swift_vac_flushall;
	v_vac_flushall = swift_vac_flushall;
	v_vac_usrflush = swift_vac_usrflush;
	v_vac_ctxflush = swift_vac_ctxflush;
	v_vac_rgnflush = swift_vac_rgnflush;
	v_vac_segflush = swift_vac_segflush;
	v_vac_pageflush = swift_vac_pageflush;
	v_vac_pagectxflush = swift_vac_pagectxflush;
	v_vac_flush = swift_vac_flush;
	cache |= 1;
	switch (swift_version) {
	case 0:
		v_mmu_flushseg = srmmu_mmu_flushall;
		v_mmu_flushrgn = srmmu_mmu_flushall;
		v_mmu_flushctx = srmmu_mmu_flushall;
		/* FALLTHROUGH */
	case 17:
	case 32:
		kdnc = 1;
		kdnx = 1;
		break;
	}
	if (swift_kdnc == -1)
		swift_kdnc = kdnc;
	if (swift_kdnx == -1)
		swift_kdnx = kdnx;
}

void
swift_mmu_writepte(entry, ptr, addr, level, cxn)
	u_int entry, *ptr, addr;
	int level, cxn;
{
	register u_int old;

	if (swift_kdnc == 1 && addr > etext)
		entry &= ~0x80;
	old = *ptr;
	if (old != entry) {
		if (swift_kdnx == 1 && PTE_ETYPE(entry) == 2 && (entry & 0xf000000) && (entry & 0x1c) == 0x1c)
			entry = (entry & ~0x1c) | 0x14;
		swapl(entry, ptr);
		if (PTE_ETYPE(old) && cxn != -1) {
			srmmu_tlbflush(level, addr, cxn);
			srmmu_vacflush(level, addr, cxn);
		}
	}
}

void
swift_mmu_print_sfsr(sfsr)
	u_int sfsr;
{
	printf("MMU sfsr=%x:", sfsr);
	switch (sfsr & 0x1c) {
	case 0x00:
		printf(" No Error");
		break;
	case 0x04:
		printf(" Invalid Address");
		break;
	case 0x08:
		printf(" Protection Error");
		break;
	case 0x0c:
		printf(" Privilege Violation");
		break;
	case 0x10:
		printf(" Translation Error");
		break;
	case 0x14:
		printf(" Bus Access Error");
		break;
	case 0x18:
		printf(" Internal Error");
		break;
	case 0x1c:
		printf(" Reserved Error");
		break;
	default:
		printf(" Unknown Error");
		break;
	}
	if (sfsr) {
		printf(" on %s %s %s at level %d",
		    (sfsr & 0x20) ? "supv" : "user",
		    (sfsr & 0x40) ? "instr" : "data",
		    (sfsr & 0x80) ? "store" : "fetch",
		    (sfsr & 0x300) >> 8);
		if (sfsr & 0x400)
			printf("\n\tBus Error");
		if (sfsr & 0x800)
			printf("\n\tTimeout Error");
		if (sfsr & 0x6000)
			printf("\n\tParity Error");
	}
	printf("\n");
}

void
swift_mmu_writeptp(entry, ptr, addr, level, cxn)
	u_int entry, *ptr, addr;
	int level, cxn;
{
	register u_int old;

	old = *ptr;
	swapl(entry, ptr);
	if (PTE_ETYPE(old) == 1 && cxn != -1)
		srmmu_tlbflush(level, addr, cxn);
}
