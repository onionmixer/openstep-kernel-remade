/*
 * bsd/dev/sparc/espdma.c -- the SPARC ESP DMA channel driver: identify
 * and attach (provisional file name).
 *
 * plan 967 (authored, D024/D237): written from the original OPENSTEP 4.2
 * SPARC kernel text [0xf00b94bc, 0xf00b9654) and its data
 * [0xf011f9f0, 0xf011facb).  The structure, field and static names are
 * provisional (the original keeps no local names).
 */

#import <sys/param.h>
#import <sys/types.h>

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
	int		devi_spare;	/* 40 */
	int		devi_unit;	/* 44 */
};

/* a driver's operations (provisional; 13 words in the original data) */
struct dev_ops {
	int	devo_rev;		/* 0 */
	int	(*devo_identify)();	/* 4 */
	int	(*devo_attach)();	/* 8 */
	int	devo_spare[10];		/* 12 */
};

/* one DMA channel (provisional) */
struct dma_map {
	caddr_t	dm_regs;		/* 0: the mapped registers */
	u_int	dm_bustype;		/* 4 */
	u_int	dm_addr;		/* 8 */
	char	dm_alive;		/* 12 */
};

extern int	ndma_map;
struct dma_map	*dma_map;

extern int	strcmp();
extern char	*kalloc();
extern void	blkclr();
extern caddr_t	map_regs();
extern int	printf();
extern int	addintr();
extern void	report_dev();
extern int	attach_devs();

int	espdmaidentify(), espdmaattach(), espdmaintr();

struct dev_ops espdma_ops = {
	1,
	espdmaidentify,
	espdmaattach,
};

int
espdmaidentify(name)
	char *name;
{
	if (strcmp(name, "espdma") == 0) {
		ndma_map++;
		return (1);
	}
	return (0);
}

int
espdmaattach(devi)
	register struct dev_info *devi;
{
	static char espdma_unit = 0;	/* 1 byte in the original data (provisional name) */
	register struct dma_map *dp;

	if (dma_map == 0) {
		dma_map = (struct dma_map *)kalloc(ndma_map * sizeof (struct dma_map));
		if (dma_map == 0) {
			printf("espdma%d: No space for dma_map structure\n", devi->devi_unit);
			return (-1);
		}
		blkclr((caddr_t)dma_map, sizeof (struct dma_map));
	}
	devi->devi_unit = espdma_unit++;
	if (devi->devi_unit >= ndma_map) {
		printf("espdma%d: bad unit number\n", devi->devi_unit);
		return (-1);
	}
	dp = &dma_map[devi->devi_unit];
	if (devi->devi_nreg > 2) {
		printf("espdma%d: bad register specification\n", devi->devi_unit);
		return (-1);
	}
	if ((dp->dm_regs = map_regs(devi->devi_reg->reg_addr, devi->devi_reg->reg_size,
	    devi->devi_reg->reg_bustype)) == 0) {
		printf("espdma%d: unable to map registers\n", devi->devi_unit);
		return (-1);
	}
	dp->dm_bustype = devi->devi_reg->reg_bustype;
	dp->dm_addr = devi->devi_reg->reg_addr;
	dp->dm_alive = 1;
	if (devi->devi_nintr)
		addintr(devi->devi_intr->int_pri, espdmaintr, devi->devi_name, devi->devi_unit, 0, 0);
	report_dev(devi);
	attach_devs(devi);
	return (0);
}

int
espdmaintr()
{
	return (0);
}
