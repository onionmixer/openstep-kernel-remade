/*
 * machdep/sparc/vik.c -- the viking (SuperSPARC) module, with and without
 * the MXCC: identify, setup, cache start, page table writes, error
 * messages and workarounds.
 *
 * Authored for this project (D024, D237; plans 1022 and 1023; D360,
 * D361): written from the original OPENSTEP 4.2 SPARC kernel bytes,
 * text [0xf009afe4, 0xf009b9d8),
 * __data [0xf01176d0, 0xf0117ad8).
 * Structure, field, macro, static and variable names and the file name
 * are provisional.  The division of [0xf009a0b0, 0xf009b9d8) into
 * ipltospl.c, mb_machdep.c, module.c, swift.c and vik.c is the user
 * choice (D361); ipltospl.c joined with mb_machdep.c, or module.c joined
 * with swift.c, gives the same bytes.
 */

#import <mach/mach_types.h>
#import <sys/types.h>
#import <kern/thread.h>

/* the register words the workaround reads (bytes) */
struct wa_regs {
	int	r_psr;			/* 0 */
	int	r_pc;			/* 4 */
	int	r_npc;			/* 8 */
};

#define	PTE_ETYPE(p)	((p) & 3)	/* 1 = table pointer, 2 = entry */

extern int	printf();
extern u_int	getpsr();
extern int	cache;
extern int	mod_info[];
extern char	*vac_mode;
extern int	nmod;
extern int	use_cache, use_ec, use_ic, use_dc, use_mxcc_prefetch;
extern int	use_multiple_cmd, use_rdref_only, use_table_walk;
extern int	use_store_buffer, use_page_coloring, do_pg_coloring;

extern u_int	mmu_probe();
extern void	srmmu_tlbflush(), swapl(), pac_pageflush();
extern int	fix_addr();

extern void	vik_mxcc_init_asm(), vik_vac_init_asm(), SMbuf_syncmode(), vik_1137125_wa();
extern void	vik_pac_pageflush(), vik_mxcc_pageflush(), vik_cache_on();
extern int	mxcc_vac_parity_chk_dis();
extern void	vik_mmu_getasyncflt(), vik_mmu_chk_wdreset(), vik_mmu_flushctx();
extern void	vik_mmu_flushrgn(), vik_mmu_flushseg(), vik_mmu_flushpage(), vik_mmu_flushpagectx();
extern int	get_vik_rev_level();
extern void	vik_mmu_log_module_err(), mxcc_mmu_log_module_err(), vik_mmu_print_sfsr();
extern void	vik_mmu_writepte(), vik_module_wkaround();

extern void	(*v_mmu_flushctx)(), (*v_mmu_flushrgn)();
extern void	(*v_mmu_flushseg)(), (*v_mmu_flushpage)(), (*v_mmu_flushpagectx)();
extern void	(*v_mmu_getasyncflt)(), (*v_mmu_chk_wdreset)();
extern void	(*v_mmu_log_module_err)(), (*v_mmu_print_sfsr)();
extern void	(*v_mmu_writepte)(), (*v_module_wkaround)();
extern void	(*v_vac_init)(), (*v_cache_on)();
extern int	(*v_vac_parity_chk_dis)();
extern void	(*v_pac_pageflush)();

int	viking = 0;
int	mxcc = 0;
int	vik_rev_level = 0;
int	do_work_arounds = 0;
int	enable_sm_wa = 1;
int	require_sm_wa = 0;
static u_int	vik_set = 0;
static u_int	vik_clr = 0;

void
vik_vac_init()
{
	register int ec_on;

	ec_on = 0;
	if (cache == 3) {
		if (use_cache && use_ec) {
			ec_on = 1;
			vik_set |= 0x4;
		}
		if (use_mxcc_prefetch)
			vik_set |= 0x20;
		else
			vik_clr |= 0x20;
		if (use_multiple_cmd) {
			if (nmod == 1 || use_multiple_cmd == 2)
				vik_set |= 0x10;
			else {
				use_multiple_cmd = 0;
				vik_clr |= 0x10;
			}
		} else
			vik_clr |= 0x10;
		if (use_rdref_only)
			vik_set |= 0x200;
		else
			vik_clr |= 0x200;
		vik_mxcc_init_asm(vik_clr, vik_set);
		vac_mode = "SuperSPARC/SuperCache";
	} else
		vac_mode = "SuperSPARC";
	vik_clr = 0;
	vik_set = 0x4000;
	if (use_cache) {
		if (use_ic)
			vik_set |= 0x200;
		if (use_dc)
			vik_set |= 0x100;
	}
	vik_clr |= 0x40000;
	if (use_table_walk && use_ec && cache == 3)
		vik_set |= 0x10000;
	else
		vik_clr |= 0x10000;
	if (use_store_buffer)
		vik_set |= 0x400;
	else
		vik_clr |= 0x400;
	vik_vac_init_asm(vik_clr, vik_set);
	if (vik_rev_level >= 1 && vik_rev_level <= 2) {
		do_work_arounds = 1;
		if (!ec_on)
			SMbuf_syncmode();
	}
	if ((vik_rev_level == 3 && enable_sm_wa) || require_sm_wa)
		vik_1137125_wa();
}

int
vik_module_identify(mcr)
	u_int mcr;
{
	register u_int psr;
	register int r;

	psr = getpsr() >> 24;
	if (psr == 0x40)
		r = 1;
	else {
		r = 0;
		if (psr == 0x41 && (mcr >> 24) == 0)
			r = 1;
	}
	return (r);
}

void
vik_module_setup(mcr)
	int mcr;
{
	viking = 1;
	if (mcr & 0x800) {
		cache = 2;
		mod_info[0] = 0x40;
		v_mmu_log_module_err = vik_mmu_log_module_err;
		v_pac_pageflush = vik_pac_pageflush;
	} else {
		mxcc = 1;
		cache = 3;
		mod_info[0] = 0x41;
		v_mmu_log_module_err = mxcc_mmu_log_module_err;
		v_vac_parity_chk_dis = mxcc_vac_parity_chk_dis;
		v_pac_pageflush = vik_mxcc_pageflush;
	}
	v_vac_init = vik_vac_init;
	v_cache_on = vik_cache_on;
	v_mmu_getasyncflt = vik_mmu_getasyncflt;
	v_mmu_chk_wdreset = vik_mmu_chk_wdreset;
	v_mmu_print_sfsr = vik_mmu_print_sfsr;
	v_mmu_writepte = vik_mmu_writepte;
	v_module_wkaround = vik_module_wkaround;
	if (cache == 3) {
		v_mmu_flushctx = vik_mmu_flushctx;
		v_mmu_flushrgn = vik_mmu_flushrgn;
		v_mmu_flushseg = vik_mmu_flushseg;
		v_mmu_flushpage = vik_mmu_flushpage;
		v_mmu_flushpagectx = vik_mmu_flushpagectx;
		if (use_page_coloring)
			do_pg_coloring = 1;
	}
	vik_rev_level = get_vik_rev_level(mcr);
}

void
vik_mmu_log_module_err(sfsr, sfar)
	u_int sfsr, sfar;
{
	if (sfsr & 0x8000)
		printf("Store Buffer Error");
	printf("mfsr 0x%x\n", sfsr);
	if (sfsr & 2)
		printf("\tFault Virtual Address = 0x%x\n", sfar);
}

char	*mod_err_type[] = {
	"[err=0] ",
	"Uncorrectable Error ",
	"Timeout Error ",
	"Bus Error ",
	"Undefined Error ",
	"[err=5] ",
	"[err=6] ",
	"[err=7] ",
};

void
mxcc_mmu_log_module_err(sfsr, sfar, err, erraddr)
	u_int sfsr, sfar, err, erraddr;
{
	vik_mmu_print_sfsr(sfsr);
	if (sfsr & 2)
		printf("\tFault Virtual Address = 0x%x\n", sfar);
	printf("MXCC Error Register:\n");
	if (err & 0x80000000)
		printf("\tMultiple Errors\n");
	if (err & 0x04000000)
		printf("\tAsynchronous Error\n");
	if (err & 0x20000000)
		printf("\tCache Consistency Error\n");
	if (err & 0x08000000)
		printf("\tE$ Parity Error\n");
	if (err & 0x02000000) {
		printf("\tRequested transaction: %s CCOP %x at %x:%x\n",
		    (err & 0x40) ? "supv " : "user ", err & 0x1ff8000, err & 0xf, erraddr);
		printf("\tError type: %s\n", mod_err_type[(err & 0x7f80) >> 7]);
	}
}

void
vik_mmu_print_sfsr(sfsr)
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
			printf("\n\tM-Bus Bus Error");
		if (sfsr & 0x800)
			printf("\n\tM-Bus Timeout Error");
		if (sfsr & 0x1000)
			printf("\n\tM-Bus Uncorrectable Error");
		if (sfsr & 0x2000)
			printf("\n\tM-Bus Undefined Error");
		if (sfsr & 0x4000)
			printf("\n\tParity Error");
		if (sfsr & 0x10000)
			printf("\n\tControl Space Sccess Error");
		if (sfsr & 0x8000)
			printf("\n\tStore Buffer Error");
	}
	printf("\n");
}

void
vik_mmu_writepte(entry, ptr, addr, level, cxn)
	u_int entry, *ptr, addr;
	int level, cxn;
{
	register u_int old;

	old = *ptr;
	if (old != entry) {
		swapl(entry, ptr);
		if (PTE_ETYPE(old) && cxn != -1) {
			srmmu_tlbflush(level, addr, cxn);
			if ((old & 0xffffff00) == (entry & 0xffffff00) && (old & 0x80) && !(entry & 0x80))
				pac_pageflush((old & 0xffffff00) >> 8);
		}
	}
}

void
vik_module_wkaround(addrp, rp, type, sfsr)
	int *addrp;
	struct wa_regs *rp;
	u_int type, sfsr;
{
	u_int pte;
	register int ft, a;

	if (do_work_arounds) {
		if (vik_rev_level == 1 && type == 2) {
			pte = mmu_probe(*addrp);
			if ((*(u_int *)&pte & 0x47) == 0x42)
				pmap_clear_modify(current_task()->map->pmap, *addrp);
		}
		ft = (sfsr >> 2) & 7;
		if (ft == 2 || ft == 3) {
			if (*addrp == rp->r_npc || (rp->r_pc & 0xfff) > 0xfdf) {
				a = fix_addr(rp, sfsr);
				if (a != -1)
					*addrp = a;
			}
		}
	}
}

int
get_vik_rev_level(mcr)
	int mcr;
{
	register u_int mver, pver;

	pver = ((int)getpsr() >> 24) & 15;
	mver = (mcr >> 24) & 15;
	if (pver)
		return (2);
	if (mver > 7)
		return (8);
	if (mver > 1)
		return (4);
	if (mver == 0)
		return (1);
	return (3);
}
