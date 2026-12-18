/*
 * machdep/sparc/mb_machdep.c -- Mainbus DVMA map allocation, release
 * and the callback queue for waiting callers, and swab().
 *
 * Authored for this project (D024, D237; plans 1022 and 1023; D360,
 * D361): written from the original OPENSTEP 4.2 SPARC kernel bytes,
 * text [0xf009a0c4, 0xf009a684),
 * __data [0xf01171d8, 0xf01172a0), __bss [0xf013149c, 0xf013155c).
 * The file name is that of the original sccsid string.  mbq_store(),
 * mbq_retrieve() and mbq_run() (0xf009a388, 0xf009a4d4, 0xf009a5bc) have
 * no symbol in the original.  The two equal arms of the vac test in
 * mb_mapfree() stand for an address load that the original keeps; the
 * tested variable is not decided by the bytes.
 * Structure, field, macro, static and variable names
 * are provisional.  The division of [0xf009a0b0, 0xf009b9d8) into
 * ipltospl.c, mb_machdep.c, module.c, swift.c and vik.c is the user
 * choice (D361); ipltospl.c joined with mb_machdep.c, or module.c joined
 * with swift.c, gives the same bytes.
 */

#import <sys/param.h>
#import <sys/types.h>
#import <sys/buf.h>

#define	MMU_PAGEOFFSET	0xfff
#define	MMU_PAGESHIFT	12

/* a resource map (no sys/map.h here) */
struct map {
	int	m_limit;		/* 0 */
	int	m_want;			/* 4 */
};

struct iopte {
	u_int	iop_int;
};

struct iommuinfo {
	int	io_coherent;		/* 0 */
	int	io_pagesize;		/* 4 */
};

extern int	printf();
extern struct map	*dvmamap, *bigsbusmap, *mbutlmap;
extern struct iommuinfo	iommu_info;
extern int	iom, vac;

extern struct map	*map_addr_to_map();
extern struct iopte	*iom_ptefind();
extern void	pmap_vacflush();

static char	sccsid[] = "@(#)mb_machdep.c 1.37 93/08/04 SMI";

#define	MDR_NOWAIT	0x01
#define	MDR_BIGSBUS	0x40
#define	DVMA_CANTWAIT	(-1)

#define	SPLTOPRI(s)	(((s) >> 8) & 15)

struct mbq {
	struct mbq	*mbq_next;	/* 0 */
	int		(*mbq_func)();	/* 4 */
	int		mbq_arg;	/* 8 */
	int		mbq_pri;	/* 12 */
};
#define	NMBQ	10

struct mbqstat {
	int	ms_stored;		/* 0 */
	int	ms_dup;			/* 4 */
	int	ms_maxbytes;		/* 8 */
	int	ms_maxqueued;		/* 12 */
	int	ms_runs;		/* 16 */
};

static struct mbq	mbq_pool[NMBQ];
static struct mbqstat	mbq_stat;
static int		mbq_queued;
static struct mbq	*mbq_free;
static struct mbq	*mbq_wait;

static void	mbq_store(), mbq_retrieve(), mbq_run();

int
mb_mapalloc(map, bp, flags, func, arg)
	register struct map *map;
	register struct buf *bp;
	register int flags;
	int (*func)();
	int arg;
{
	register int o, npf, bt, s, pf;
	int a;

	o = (int)bp->b_un.b_addr & MMU_PAGEOFFSET;
	npf = ((u_int)bp->b_bcount + o + MMU_PAGEOFFSET) >> MMU_PAGESHIFT;
	bt = buscheck(bp);
	if (bt < 0)
		panic("mb_mapalloc buscheck fail");
	if (bt > 0) {
		switch (bustype(bt)) {
		case 1:
		case 3:
			return (0);
		case 4:
			break;
		case 5:
			if (map == mbutlmap)
				return (0);
			break;
		}
	}
	if (map == dvmamap && (flags & MDR_BIGSBUS))
		map = bigsbusmap;
	s = splvm();
	while ((pf = bp_alloc(map, bp, npf + 1)) == 0) {
		if (flags & MDR_NOWAIT) {
			if (func) {
				mbq_store(func, arg, SPLTOPRI(s));
				mbq_stat.ms_maxbytes = MAX(npf << MMU_PAGESHIFT, mbq_stat.ms_maxbytes);
			}
			(void) splx(s);
			return (0);
		}
		map->m_want++;
		sleep((caddr_t)map, 0);
	}
	(void) splx(s);
	if (iom)
		bp_iom_map(bp, pf, flags, map);
	a = (pf << MMU_PAGESHIFT) | o;
	return (*(int *)&a);
}

void
mb_mapfree(map, mrp)
	struct map *map;
	int *mrp;
{
	register struct iopte *pte;
	register struct map *tmap;
	register int s, npf;
	register u_int pf;

	s = splvm();
	pf = *mrp;
	if (pf == 0) {
		printf("mb_mapfree: MR == 0!!!\n");
		(void) splx(s);
		return;
	}
	*mrp = 0;
	(void) splx(s);
	pf >>= MMU_PAGESHIFT;
	tmap = map_addr_to_map(pf, map);
	if (tmap) {
		pte = iom_ptefind(pf, tmap);
		if (pte == 0)
			panic("mb_mapfree: no iopte");
		npf = 0;
		while (get_iommu_entry(pte) & 2) {
			if ((pte->iop_int & 4) && iommu_info.io_coherent == 0) {
				if (vac)
					pmap_vacflush(pte->iop_int >> 8);
				else
					pmap_vacflush(pte->iop_int >> 8);
			}
			iom_pteunload(pte);
			pte++;
			npf++;
		}
		s = splvm();
		rmfree(tmap, npf + 1, pf);
		(void) splx(s);
	}
	s = splvm();
	if (mbq_wait)
		mbq_retrieve(SPLTOPRI(s));
	(void) splx(s);
}

static void
mbq_store(func, arg, pri)
	int (*func)();
	int arg, pri;
{
	register struct mbq *p, *tail;
	register int i;

	tail = 0;
	for (p = mbq_wait; p; p = p->mbq_next) {
		if (p->mbq_func == func) {
			mbq_stat.ms_dup++;
			return;
		}
		tail = p;
	}
	p = mbq_free;
	if (p == 0) {
		if (mbq_wait)
			panic("mbq_store: too many callers");
		for (i = 0; i < NMBQ - 1; i++)
			mbq_pool[i].mbq_next = &mbq_pool[i + 1];
		p = mbq_free = mbq_pool;
	}
	p->mbq_func = func;
	p->mbq_arg = arg;
	p->mbq_pri = pri;
	mbq_free = p->mbq_next;
	if (pri == 0)
		printf("Warning: MB callback stored at priority 0!\n");
	if (tail == 0) {
		p->mbq_next = mbq_wait;
		mbq_wait = p;
	} else {
		p->mbq_next = 0;
		tail->mbq_next = p;
	}
	mbq_stat.ms_stored++;
	mbq_queued++;
	mbq_stat.ms_maxqueued = MAX(mbq_queued, mbq_stat.ms_maxqueued);
}

static void
mbq_retrieve(pri)
	int pri;
{
	register struct mbq *p, *prev;
	register int (*func)();
	register int arg, r;

	p = mbq_wait;
	if (p == 0)
		return;
	prev = 0;
	r = 0;
	while (p) {
		if (p->mbq_pri >= pri) {
			func = p->mbq_func;
			arg = p->mbq_arg;
			if (prev) {
				prev->mbq_next = p->mbq_next;
				p->mbq_next = mbq_free;
				mbq_free = p;
				p = prev->mbq_next;
			} else {
				mbq_wait = p->mbq_next;
				p->mbq_next = mbq_free;
				mbq_free = p;
				p = mbq_wait;
			}
			mbq_queued--;
			r = (*func)(arg);
			if (r == DVMA_CANTWAIT)
				break;
		} else {
			prev = p;
			p = p->mbq_next;
		}
	}
	if (r != DVMA_CANTWAIT && mbq_wait)
		softcall(mbq_run, 0);
}

static void
mbq_run()
{
	register int s;

	s = splvm();
	mbq_stat.ms_runs++;
	mbq_retrieve(0);
	(void) splx(s);
}

void
swab(from, to, n)
	register char *from, *to;
	register int n;
{
	register char t;

	n = (n + 1) >> 1;
	while (--n >= 0) {
		t = *from++;
		*to++ = *from++;
		*to++ = t;
	}
}

int
mb_nbmapalloc(map, addr, count, flags, func, arg)
	struct map *map;
	caddr_t addr;
	int count, flags;
	int (*func)();
	int arg;
{
	struct buf buf;
	register struct buf *bp = &buf;

	bzero((caddr_t)bp, sizeof (struct buf));
	bp->b_un.b_addr = addr;
	bp->b_flags = B_BUSY;
	bp->b_bcount = count;
	return (mb_mapalloc(map, bp, flags, func, arg));
}
