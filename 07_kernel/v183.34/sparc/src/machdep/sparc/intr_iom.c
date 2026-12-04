/*
 * machdep/sparc/intr_iom.c -- SPARC interrupt vector lists (addintr,
 * remintr), the bus check of a buffer and the IOMMU maps (provisional
 * file name).
 *
 * plan 965 (authored, D024/D237): written from the original OPENSTEP 4.2
 * SPARC kernel text [0xf0099020, 0xf0099a24) and its data
 * [0xf0113538, 0xf011704a).  The structure, field, macro and static
 * names are provisional (the original keeps no local names); the table
 * and vectorlist initializers are generated from the original bytes.
 */

#import <mach/mach_types.h>
#import <sys/param.h>
#import <sys/types.h>
#import <sys/buf.h>
#import <sys/proc.h>
#import <kern/task.h>
#import <vm/vm_map.h>
#import <vm/pmap.h>

#define	MMU_PAGESIZE	0x1000
#define	MMU_PAGEOFFSET	0xfff
#define	MMU_PAGESHIFT	12
#define	DVMA_BASE	0xff000000	/* the IOMMU page table covers [DVMA_BASE, 4G) */

/* a resource map (no sys/map.h here) */
struct map {
	struct mapent	*m_limit;
	char		*m_name;
};
struct mapent {
	int	m_size;
	int	m_addr;
};

struct autovec {
	int	(*av_vector)();		/* 0 */
	int	av_intcnt;		/* 4 */
	char	*av_name;		/* 8 */
	int	av_devcnt;		/* 12: -1 = trap vector busy */
	int	av_arg4;		/* 16 */
	int	av_arg5;		/* 20 */
};
#define	NAUTOVEC	10

/*
 * an IOMMU page table entry (provisional); a structure, not a bare u_int:
 * the original schedules loads of scalar globals ahead of the entry
 * stores (bp_iom_map, iom_pteunload), which GCC 2.7 does only for an
 * in-structure reference.
 */
struct iopte {
	u_int	iop_int;
};

#define	ALLOCMAP(m, n) {						\
	register int size = (n) * sizeof (struct mapent);		\
	(m) = (struct map *)kalloc(size);				\
	blkclr((caddr_t)(m), size);					\
}

extern int	softint(), process_aflt();
extern char	DVMA[];			/* absolute 0xfff00000 in the original */
extern vm_offset_t first_page;
extern int	cache, vac;
extern u_int	shm_alignment;
/*
 * module information (defined elsewhere; provisional layout: only the
 * word at offset 52 is read here).  Read through the array name as a
 * pointer: the original keeps the full address of mod_info in a register
 * and loads [reg+52].
 */
struct modinfo {
	int	mi_word[13];
	int	mi_coherent;		/* 52 */
};
extern struct modinfo mod_info[];

struct iopte	*ioptes;
vm_offset_t	phys_iopte;
struct map	*iopbmap, *sbusmap, *bigsbusmap, *mbutlmap, *dvmamap;

static void	addioname();
struct iopte	*iom_ptefind();
void		iom_dvma_pteload();

int
not_serviced(counter, level, bus)
	int *counter;
	int level;
	char *bus;
{
	if ((*counter)++ % 100 == 1)
		printf("Level %d %sinterrupt not serviced\n", level, bus);
	return (-1);
}

char	busname_ovec[] = "onboard ";
char	busname_svec[] = "SBus ";
char	busname_vvec[] = "VME ";
char	busname_vec[] = "";

struct autovec olvl1[NAUTOVEC] = { 0 };
struct autovec olvl2[NAUTOVEC] = { 0 };
struct autovec olvl3[NAUTOVEC] = { 0 };
struct autovec olvl4[NAUTOVEC] = { 0 };
struct autovec olvl5[NAUTOVEC] = { 0 };
struct autovec olvl6[NAUTOVEC] = { 0 };
struct autovec olvl7[NAUTOVEC] = { 0 };
struct autovec olvl8[NAUTOVEC] = { 0 };
struct autovec olvl9[NAUTOVEC] = { 0 };
struct autovec olvl10[NAUTOVEC] = { 0 };
struct autovec olvl11[NAUTOVEC] = { 0 };
struct autovec olvl12[NAUTOVEC] = { 0 };
struct autovec olvl13[NAUTOVEC] = { 0 };
struct autovec olvl14[NAUTOVEC] = { 0 };
struct autovec olvl15[NAUTOVEC] = { 0 };
struct autovec slvl1[NAUTOVEC] = { 0 };
struct autovec slvl2[NAUTOVEC] = { 0 };
struct autovec slvl3[NAUTOVEC] = { 0 };
struct autovec slvl4[NAUTOVEC] = { 0 };
struct autovec slvl5[NAUTOVEC] = { 0 };
struct autovec slvl6[NAUTOVEC] = { 0 };
struct autovec slvl7[NAUTOVEC] = { 0 };
struct autovec vlvl1[NAUTOVEC] = { 0 };
struct autovec vlvl2[NAUTOVEC] = { 0 };
struct autovec vlvl3[NAUTOVEC] = { 0 };
struct autovec vlvl4[NAUTOVEC] = { 0 };
struct autovec vlvl5[NAUTOVEC] = { 0 };
struct autovec vlvl6[NAUTOVEC] = { 0 };
struct autovec vlvl7[NAUTOVEC] = { 0 };
struct autovec xlvl1[NAUTOVEC] = { { softint } };
struct autovec xlvl2[NAUTOVEC] = { 0 };
struct autovec xlvl3[NAUTOVEC] = { 0 };
struct autovec xlvl4[NAUTOVEC] = { 0 };
struct autovec xlvl5[NAUTOVEC] = { 0 };
struct autovec xlvl6[NAUTOVEC] = { 0 };
struct autovec xlvl7[NAUTOVEC] = { 0 };
struct autovec xlvl8[NAUTOVEC] = { 0 };
struct autovec xlvl9[NAUTOVEC] = { 0 };
struct autovec xlvl10[NAUTOVEC] = { 0 };
struct autovec xlvl11[NAUTOVEC] = { 0 };
struct autovec xlvl12[NAUTOVEC] = { { process_aflt } };
struct autovec xlvl13[NAUTOVEC] = { 0 };
struct autovec xlvl14[NAUTOVEC] = { 0 };
struct autovec xlvl15[NAUTOVEC] = { 0 };
struct autovec level1[NAUTOVEC] = { 0 };
struct autovec level2[NAUTOVEC] = { 0 };
struct autovec level3[NAUTOVEC] = { 0 };
struct autovec level4[NAUTOVEC] = { 0 };
struct autovec level5[NAUTOVEC] = { 0 };
struct autovec level6[NAUTOVEC] = { 0 };
struct autovec level7[NAUTOVEC] = { 0 };
struct autovec level8[NAUTOVEC] = { 0 };
struct autovec level9[NAUTOVEC] = { 0 };
struct autovec level10[NAUTOVEC] = { 0 };
struct autovec level11[NAUTOVEC] = { 0 };
struct autovec level12[NAUTOVEC] = { 0 };
struct autovec level13[NAUTOVEC] = { 0 };
struct autovec level14[NAUTOVEC] = { 0 };
struct autovec level15[NAUTOVEC] = { 0 };
struct autovec *vectorlist[80] = {
	0, level1, level2, level3, level4, level5, level6, level7,
	level8, level9, level10, level11, level12, level13, level14, level15,
	0, xlvl1, xlvl2, xlvl3, xlvl4, xlvl5, xlvl6, xlvl7,
	xlvl8, xlvl9, xlvl10, xlvl11, xlvl12, xlvl13, xlvl14, xlvl15,
	0, olvl1, olvl2, olvl3, olvl4, olvl5, olvl6, olvl7,
	olvl8, olvl9, olvl10, olvl11, olvl12, olvl13, olvl14, olvl15,
	0, 0, slvl1, slvl2, 0, slvl3, 0, slvl4,
	0, slvl5, 0, slvl6, 0, slvl7, 0, 0,
	0, 0, vlvl1, vlvl2, 0, vlvl3, 0, vlvl4,
	0, vlvl5, 0, vlvl6, 0, vlvl7, 0, 0,
};


void
addintr(vec, intr, name, unit, arg4, arg5)
	u_int vec;
	int (*intr)();
	char *name;
	int unit, arg4, arg5;
{
	register struct autovec *av;
	register int i;

	if (intr == 0)
		return;
	if (vec > 79)
		panic("addintr: vector number out of range");
	av = vectorlist[vec];
	if (av == 0)
		panic("addintr: specified vector can not be polled");
	if (av->av_devcnt == -1)
		panic("addintr: interrupt trap vector busy\n");
	for (i = 0; i < NAUTOVEC; av++, i++) {
		if (av->av_vector == 0) {
			blkclr((caddr_t)av, sizeof (struct autovec));
			av->av_vector = intr;
			av->av_arg4 = arg4;
			av->av_arg5 = arg5;
			addioname(av, name, unit);
			return;
		}
		if (av->av_vector == intr) {
			addioname(av, name, unit);
			return;
		}
	}
	panic("addintr: too many devices");
}

int
remintr(vec, intr)
	u_int vec;
	int (*intr)();
{
	register struct autovec *av;
	register int i;

	if (intr == 0)
		return (0);
	if (vec > 79)
		panic("remintr: vector number out of range");
	av = vectorlist[vec];
	if (av == 0)
		panic("remintr: specified vector can not be polled");
	for (i = 0; i < NAUTOVEC; i++, av++) {
		if (av->av_vector == 0)
			break;
		if (av->av_vector == intr) {
			for (i++; i < NAUTOVEC; i++, av++)
				*av = *(av + 1);
			return (0);
		}
	}
	printf("remintr: driver not installed on level %d\n", vec);
	return (-1);
}

static void
addioname(av, name, unit)
	register struct autovec *av;
	char *name;
	int unit;
{
	if (av->av_name == 0)
		av->av_name = name;
	else if (strcmp(av->av_name, name) != 0) {
		printf("addioname: can't change %s to %s!\n", av->av_name, name);
		panic("addioname");
	}
	av->av_devcnt++;
}

int
buscheck(bp)
	register struct buf *bp;
{
	register pmap_t pmap;
	register caddr_t addr;
	register int npf, pf, bt, ret;
	register u_int *ptep;
	u_int pte;

	if (bp->b_flags & B_PHYS)
		pmap = vm_map_pmap(bp->b_proc->task->map);
	else
		pmap = kernel_pmap;
	ret = -1;
	pf = -1;
	bt = -1;
	ptep = &pte;
	npf = ((u_int)bp->b_bcount + ((int)bp->b_un.b_addr & MMU_PAGEOFFSET) + MMU_PAGEOFFSET) >> MMU_PAGESHIFT;
	for (addr = bp->b_un.b_addr; npf > 0; npf--, addr += MMU_PAGESIZE) {
		pmap_getpte(pmap, addr, ptep);
		if (bt != -1) {
			if ((*ptep & 3) != 2 || bt != bustype(*ptep >> 8))
				return (-1);
			if (bt != 2 && (*ptep >> 8) != pf)
				return (-1);
		} else {
			if ((*ptep & 3) != 2)
				return (-1);
			pf = *ptep >> 8;
			bt = bustype(pf);
			if (bt == 2)
				ret = 0;
			else
				ret = pf;
		}
		pf++;
	}
	return (ret);
}

int
bp_alloc(map, bp, size)
	struct map *map;
	register struct buf *bp;
	int size;
{
	register struct mapent *ep;
	register int addr, mask;
	int a, s;

	a = -1;
	if (vac && bp->b_un.b_addr)
		a = ((u_int)bp->b_un.b_addr & (shm_alignment - 1)) >> MMU_PAGESHIFT;
	if (a == -1) {
		s = spl6();
		a = rmalloc(map, size);
		(void) splx(s);
		return (a);
	}
	if (vac)
		mask = (shm_alignment >> MMU_PAGESHIFT) - 1;
	for (ep = (struct mapent *)(map + 1); ep->m_size; ep++) {
		if (ep->m_size < size)
			continue;
		addr = (ep->m_addr & ~mask) + a;
		if (addr < ep->m_addr)
			addr += mask + 1;
		if (addr + size <= ep->m_addr + ep->m_size)
			break;
	}
	if (ep->m_size == 0)
		return (0);
	s = spl6();
	a = rmget(map, size, addr);
	(void) splx(s);
	return (a);
}

static int	iom_unused = 0;		/* 4 zero bytes in the original data, no reference (provisional) */
int	dvma_incoherent = 0;

void
bp_iom_map(bp, map_addr, unused, map)
	register struct buf *bp;
	int map_addr, unused;
	struct map *map;
{
	register struct iopte *iopte;
	register pmap_t pmap;
	register caddr_t addr;
	register int npf;
	register u_int *ptep, v;
	u_int pte;

	if ((iopte = iom_ptefind(map_addr, map)) == 0)
		panic("bp_iom_map: bad iopfn");
	if (bp->b_flags & B_PHYS)
		pmap = vm_map_pmap(bp->b_proc->task->map);
	else
		pmap = kernel_pmap;
	ptep = &pte;
	npf = ((u_int)bp->b_bcount + ((int)bp->b_un.b_addr & MMU_PAGEOFFSET) + MMU_PAGEOFFSET) >> MMU_PAGESHIFT;
	for (addr = bp->b_un.b_addr; npf > 0; npf--, iopte++, addr += MMU_PAGESIZE) {
		pmap_getpte(pmap, addr, ptep);
		v = *ptep;
		iopte->iop_int = v;
		if (cache == 0)
			iopte->iop_int = v & ~0x80;
		if (vac && (mod_info->mi_coherent == 0 || dvma_incoherent) && (iopte->iop_int & 0x80)) {
			pmap_vacflush(*ptep >> 8);
			iopte->iop_int &= ~0x80;
		}
	}
	iopte->iop_int = 0;
}

void
iom_init()
{
	register u_int i;

	blkclr((caddr_t)ioptes, 0x4000);
	pmap_enter_dev(kernel_pmap, DVMA, first_page, 0, 3, 0, 1);
	ALLOCMAP(iopbmap, 64);
	ALLOCMAP(sbusmap, 254);
	ALLOCMAP(bigsbusmap, 1536);
	ALLOCMAP(mbutlmap, 512);
	rminit(iopbmap, 0x2000, DVMA, "IOPB space", 64);
	rminit(sbusmap, 254, 2, "sbus map space", 84);
	rminit(bigsbusmap, 1536, 0xff000, "bigsbus map space", 512);
	rminit(mbutlmap, 512, 0xff600, "mbutl map space", 170);
	dvmamap = sbusmap;
	iommu_set_base((phys_iopte >> 14) << 10);
	iommu_set_ctl(1);
	iommu_flush_all();
	for (i = 0; i < 2; i++)
		iom_dvma_pteload((first_page >> MMU_PAGESHIFT) + i, (caddr_t)(0xfff00000 + i * MMU_PAGESIZE), 1);
}

void
iom_dvma_pteload(pfn, addr, flags)
	int pfn;
	caddr_t addr;
	int flags;
{
	register struct iopte *iopte;

	pfn <<= 8;
	pfn |= 2;
	iopte = &ioptes[((u_int)addr - DVMA_BASE) >> MMU_PAGESHIFT];
	if (flags & 1)
		pfn |= 4;
	if (cache == 2 || cache == 3 || (vac && (flags & 2)))
		pfn |= 0x80;
	iopte->iop_int = pfn;
}

void
iom_pteload(pfn, map_addr, flags, map)
	int pfn, map_addr, flags;
	struct map *map;
{
	register struct iopte *iopte;

	if ((iopte = iom_ptefind(map_addr, map)) == 0)
		panic("iom_pteload: bad map addr");
	pfn <<= 8;
	pfn |= 2;
	if (flags & 1)
		pfn |= 4;
	if (cache == 2 || cache == 3 || (vac && (flags & 2)))
		pfn |= 0x80;
	iopte->iop_int = pfn;
}

void
iom_dvma_unload(addr)
	caddr_t addr;
{
	register struct iopte *iopte;

	iopte = &ioptes[((u_int)addr - DVMA_BASE) >> MMU_PAGESHIFT];
	iopte->iop_int = 0;
	iommu_addr_flush((u_int)addr & ~MMU_PAGEOFFSET);
}

void
iom_pteunload(iopte)
	struct iopte *iopte;
{
	iopte->iop_int = 0;
	iommu_addr_flush(((iopte - ioptes) << MMU_PAGESHIFT) + DVMA_BASE);
}

struct iopte *
iom_ptefind(map_addr, map)
	int map_addr;
	struct map *map;
{
	return (&ioptes[map_addr_to_dvma_pfn(map_addr, map)]);
}

int
map_addr_to_dvma_pfn(pfn, map)
	register int pfn;
	struct map *map;
{
	if (map == sbusmap || map == bigsbusmap || map == mbutlmap) {
		if (pfn >= 2 && pfn < 256)
			return (pfn + 3840);
		if (pfn >= 0xff000 && pfn < 0xff600)
			return (pfn - 0xff000);
		if (pfn >= 0xff600 && pfn < 0xff800)
			return (pfn - 0xff000);
		panic("map_addr_to_dvma_pfn: bad sbus map_addr");
	}
	panic("map_addr_to_dvma_pfn: unknown map");
}

struct map *
map_addr_to_map(pfn, map)
	register int pfn;
	struct map *map;
{
	if (map == sbusmap || map == bigsbusmap || map == mbutlmap) {
		if (pfn >= 2 && pfn < 256)
			return (sbusmap);
		if (pfn >= 0xff000 && pfn < 0xff600)
			return (bigsbusmap);
		if (pfn >= 0xff600 && pfn < 0xff800)
			return (mbutlmap);
	}
	return (0);
}
