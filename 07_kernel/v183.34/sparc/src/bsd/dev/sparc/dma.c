/*
 * plan 995 byte probe of the sparc-354 fragment (console configuration and
 * the SBus DMA channel): written from the original OPENSTEP 4.2 SPARC kernel
 * bytes (D024, D237).  The file, structure, field, macro and static names
 * are provisional (the original keeps no local names).
 */

#import <sys/param.h>
#import <sys/types.h>
#import <sys/systm.h>
#import <sys/ioctl.h>
#import <sys/tty.h>

/* a register specification (provisional) */
struct regspec {
	u_int	reg_bustype;		/* 0 */
	u_int	reg_addr;		/* 4 */
	u_int	reg_size;		/* 8 */
};

/* an interrupt specification (provisional) */
struct intrspec {
	int	int_pri;		/* 0 */
};

/* a device's configuration entry (provisional) */
struct dev_info {
	struct dev_info	*devi_parent;	/* 0 */
	struct dev_info	*devi_next;	/* 4 */
	struct dev_info	*devi_slaves;	/* 8 */
	char		*devi_name;	/* 12 */
	int		devi_nreg;	/* 16 */
	struct regspec	*devi_reg;	/* 20 */
	int		devi_nintr;	/* 24 */
	struct intrspec	*devi_intr;	/* 28 */
	struct dev_ops	*devi_driver;	/* 32 */
	caddr_t		devi_data;	/* 36 */
	int		devi_nodeid;	/* 40 */
	int		devi_unit;	/* 44 */
};

/* a driver's operations (provisional; 13 words in the original data) */
struct dev_ops {
	int	devo_rev;		/* 0 */
	int	(*devo_identify)();	/* 4 */
	int	(*devo_attach)();	/* 8 */
	int	devo_spare[10];		/* 12 */
};

extern int	strcmp();
extern int	printf();
/* end of the shared head */

/*
 * The SBus DMA channel (the original text [0xf00b20d4, 0xf00b2388) and its
 * data [0xf011d1d8, 0xf011d2a0)); the espdma.c form (plan 967).
 */

#define	DMA_SLOTSIZE	0x2000000	/* one SBus slot (provisional name) */

/* one DMA channel (provisional; as espdma.c) */
struct dma_map {
	caddr_t	dm_regs;		/* 0: the mapped registers */
	u_int	dm_bustype;		/* 4 */
	u_int	dm_addr;		/* 8 */
	char	dm_alive;		/* 12 */
};

int		ndma_map = 0;
struct dma_map	*dma_map;

extern char	*kalloc();
extern void	bzero();
extern caddr_t	map_regs();
extern int	addintr();
extern void	report_dev();
extern int	attach_devs();

int	dmaidentify(), dmaattach(), dmaintr();

struct dev_ops dma_ops = {
	1,
	dmaidentify,
	dmaattach,
};

int
dmaidentify(name)
	char *name;
{
	if (strcmp(name, "dma") == 0) {
		ndma_map++;
		return (1);
	}
	return (0);
}

int
dmaattach(devi)
	register struct dev_info *devi;
{
	static char dma_unit = 0;	/* 1 byte in the original data (provisional name) */
	register struct dma_map *dp;

	if (dma_map == 0) {
		dma_map = (struct dma_map *)kalloc(ndma_map * sizeof (struct dma_map));
		if (dma_map == 0) {
			printf("dma%d: No space for dma_map structure\n", devi->devi_unit);
			return (-1);
		}
		bzero((caddr_t)dma_map, sizeof (struct dma_map));
	}
	devi->devi_unit = dma_unit++;
	if (devi->devi_unit >= ndma_map) {
		printf("dma%d: bad unit number\n", devi->devi_unit);
		return (-1);
	}
	dp = &dma_map[devi->devi_unit];
	if (devi->devi_nreg > 2) {
		printf("dma%d: bad register specification\n", devi->devi_unit);
		return (-1);
	}
	if ((dp->dm_regs = map_regs(devi->devi_reg->reg_addr, devi->devi_reg->reg_size,
	    devi->devi_reg->reg_bustype)) == 0) {
		printf("dma%d: unable to map registers\n", devi->devi_unit);
		return (-1);
	}
	dp->dm_bustype = devi->devi_reg->reg_bustype;
	dp->dm_addr = devi->devi_reg->reg_addr;
	dp->dm_alive = 1;
	if (devi->devi_nintr)
		addintr(devi->devi_intr->int_pri, dmaintr, devi->devi_name, devi->devi_unit, 0, 0);
	report_dev(devi);
	attach_devs(devi);
	return (0);
}

caddr_t
dma_alloc(bustype, addr)
	int bustype, addr;
{
	register struct dma_map *dp;
	register int i;

	for (i = 0, dp = dma_map; i < ndma_map; dp++, i++) {
		if (dp->dm_alive && dp->dm_bustype == bustype
		    && (int)dp->dm_addr / DMA_SLOTSIZE == addr / DMA_SLOTSIZE) {
			dp->dm_alive = 0;
			return (dp->dm_regs);
		}
	}
	return (0);
}

void
dma_free(regs)
	caddr_t regs;
{
	register struct dma_map *dp;
	register int i;

	for (i = 0, dp = dma_map; i < ndma_map; dp++, i++) {
		if (dp->dm_alive == 0 && dp->dm_regs == regs) {
			dp->dm_alive = 1;
			return;
		}
	}
}

int
dmaintr()
{
	return (0);
}
