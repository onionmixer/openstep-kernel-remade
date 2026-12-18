/*
 * machdep/sparc/module.c -- the module operation vectors, the module
 * table and setup, and the srmmu page table writes and error messages.
 *
 * Authored for this project (D024, D237; plans 1022 and 1023; D360,
 * D361): written from the original OPENSTEP 4.2 SPARC kernel bytes,
 * text [0xf009a684, 0xf009a9f4),
 * __data [0xf01172a0, 0xf0117560).
 * Structure, field, macro, static and variable names and the file name
 * are provisional.  The division of [0xf009a0b0, 0xf009b9d8) into
 * ipltospl.c, mb_machdep.c, module.c, swift.c and vik.c is the user
 * choice (D361); ipltospl.c joined with mb_machdep.c, or module.c joined
 * with swift.c, gives the same bytes.
 */

#import <sys/types.h>

struct module_ops {
	int	(*mo_identify)();	/* 0 */
	void	(*mo_setup)();		/* 4 */
};

#define	PTE_ETYPE(p)	((p) & 3)	/* 1 = table pointer, 2 = entry */

extern int	printf(), prom_printf();
extern void	prom_exit_to_mon();
extern int	vac;
extern void	srmmu_tlbflush(), srmmu_vacflush(), swapl();

extern u_int	srmmu_mmu_getcr(), srmmu_mmu_getctp(), srmmu_mmu_getctx(), srmmu_mmu_probe();
extern void	srmmu_mmu_setcr(), srmmu_mmu_setctp(), srmmu_mmu_setctx();
extern void	srmmu_mmu_flushall(), srmmu_mmu_flushctx(), srmmu_mmu_flushrgn();
extern void	srmmu_mmu_flushseg(), srmmu_mmu_flushpage(), srmmu_mmu_flushpagectx();
extern void	srmmu_mmu_getsyncflt(), srmmu_mmu_getasyncflt(), srmmu_mmu_chk_wdreset();
extern void	srmmu_mmu_sys_ovf(), srmmu_mmu_sys_unf(), srmmu_mmu_wo(), srmmu_mmu_wu();
extern void	vac_noop();
extern int	vac_inoop();

extern void	srmmu_mmu_log_module_err(), srmmu_mmu_print_sfsr();
extern void	module_no_wkaround(), srmmu_writepte(), srmmu_writeptp();

extern int	swift_module_identify(), vik_module_identify();
extern void	swift_module_setup(), vik_module_setup();

extern struct module_ops module_info[];
extern int	module_info_size;

u_int	(*v_mmu_getcr)() = srmmu_mmu_getcr;
u_int	(*v_mmu_getctp)() = srmmu_mmu_getctp;
u_int	(*v_mmu_getctx)() = srmmu_mmu_getctx;
u_int	(*v_mmu_probe)() = srmmu_mmu_probe;
void	(*v_mmu_setcr)() = srmmu_mmu_setcr;
void	(*v_mmu_setctp)() = srmmu_mmu_setctp;
void	(*v_mmu_setctx)() = srmmu_mmu_setctx;
void	(*v_mmu_flushall)() = srmmu_mmu_flushall;
void	(*v_mmu_flushctx)() = srmmu_mmu_flushctx;
void	(*v_mmu_flushrgn)() = srmmu_mmu_flushrgn;
void	(*v_mmu_flushseg)() = srmmu_mmu_flushseg;
void	(*v_mmu_flushpage)() = srmmu_mmu_flushpage;
void	(*v_mmu_flushpagectx)() = srmmu_mmu_flushpagectx;
void	(*v_mmu_getsyncflt)() = srmmu_mmu_getsyncflt;
void	(*v_mmu_getasyncflt)() = srmmu_mmu_getasyncflt;
void	(*v_mmu_chk_wdreset)() = srmmu_mmu_chk_wdreset;
void	(*v_mmu_sys_ovf)() = srmmu_mmu_sys_ovf;
void	(*v_mmu_sys_unf)() = srmmu_mmu_sys_unf;
void	(*v_mmu_wo)() = srmmu_mmu_wo;
void	(*v_mmu_wu)() = srmmu_mmu_wu;
void	(*v_mmu_log_module_err)() = srmmu_mmu_log_module_err;
void	(*v_mmu_print_sfsr)() = srmmu_mmu_print_sfsr;
void	(*v_mmu_writepte)() = srmmu_writepte;
void	(*v_mmu_writeptp)() = srmmu_writeptp;
void	(*v_module_wkaround)() = module_no_wkaround;
void	(*v_vac_init)() = vac_noop;
void	(*v_vac_flushall)() = vac_noop;
void	(*v_vac_usrflush)() = vac_noop;
void	(*v_vac_ctxflush)() = vac_noop;
void	(*v_vac_rgnflush)() = vac_noop;
void	(*v_vac_segflush)() = vac_noop;
void	(*v_vac_pageflush)() = vac_noop;
void	(*v_vac_pagectxflush)() = vac_noop;
void	(*v_vac_flush)() = vac_noop;
void	(*v_cache_on)() = vac_noop;
void	(*v_cache_sync)() = vac_noop;
int	(*v_vac_parity_chk_dis)() = vac_inoop;
void	(*v_pac_pageflush)() = vac_noop;

void
module_setup(mcr)
	int mcr;
{
	register struct module_ops *mo;
	register int i, found;

	found = 0;
	i = module_info_size;
	mo = module_info;
	while (i-- > 0) {
		if ((*mo->mo_identify)(mcr) == 1) {
			(*mo->mo_setup)(mcr);
			found = 1;
			break;
		}
		mo++;
	}
	if (!found) {
		prom_printf("Unsupported module type: IMPL=0x%x VERS=0x%x\n", mcr >> 28, (mcr >> 24) & 15);
		prom_exit_to_mon();
	}
}

void
srmmu_mmu_log_module_err(sfsr, sfar)
	u_int sfsr, sfar;
{
	if (sfsr & 0x400)
		printf("\tM-Bus Bus Error\n");
	if (sfsr & 0x800)
		printf("\tM-Bus Timeout Error\n");
	if (sfsr & 0x1000)
		printf("\tM-Bus Uncorrectable Error\n");
	if (sfsr & 1)
		printf("\tPhysical Address = (space %x) %x\n", (sfsr & 0xf0) >> 4, sfar);
}

void
srmmu_mmu_print_sfsr(sfsr)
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
	}
	printf("\n");
}

struct module_ops module_info[] = {
	{ vik_module_identify, vik_module_setup },
	{ swift_module_identify, swift_module_setup },
};
int	module_info_size = sizeof (module_info) / sizeof (module_info[0]);

void
module_no_wkaround()
{
}

void
srmmu_writepte(entry, ptr, addr, level, cxn)
	u_int entry, *ptr;
	caddr_t addr;
	int level, cxn;
{
	register u_int old;

	old = *ptr;
	if (old != entry) {
		swapl(entry, ptr);
		if (PTE_ETYPE(old) && cxn != -1) {
			srmmu_tlbflush(level, addr, cxn);
			if (vac)
				srmmu_vacflush(level, addr, cxn);
		}
	}
}

void
srmmu_writeptp(entry, ptr)
	u_int entry, *ptr;
{
	*ptr = entry;
}
