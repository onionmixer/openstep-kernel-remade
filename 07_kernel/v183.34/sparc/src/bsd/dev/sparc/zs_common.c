/*
 * bsd/dev/sparc/zs_common.c -- the SPARC Zilog 8530 serial driver, the
 * part shared by the line protocols: identify, attach, the level 6 and
 * soft interrupt dispatch and the null protocol (provisional file name).
 *
 * plans 969-971 (authored, D024/D237, D287-D290): written from the
 * original OPENSTEP 4.2 SPARC kernel text [0xf00bac54, 0xf00bb4d0) and
 * its data [0xf011fb10, 0xf011fc40).  The structure, field, macro and
 * static names are provisional (the original keeps no local names).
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

/* one 8530 channel's registers (provisional) */
struct zscc_device {
	volatile u_char	zscc_control;	/* 0 */
	volatile u_char	zscc_pad;	/* 1 */
	volatile u_char	zscc_data;	/* 2 */
};

/* a line protocol's entry points (provisional; the six callbacks) */
struct zsops {
	int	(*zsop_attach)();	/* 0 */
	int	(*zsop_txint)();	/* 4 */
	int	(*zsop_xsint)();	/* 8 */
	int	(*zsop_rxint)();	/* 12 */
	int	(*zsop_srint)();	/* 16 */
	int	(*zsop_softint)();	/* 20 */
};

/* one channel (provisional; 64 bytes) */
struct zscom {
	int	(*zs_txint)();		/* 0 */
	int	(*zs_xsint)();		/* 4 */
	int	(*zs_rxint)();		/* 8 */
	int	(*zs_srint)();		/* 12 */
	struct zscc_device *zs_addr;	/* 16 */
	short	zs_unit;		/* 20 */
	short	zs_pad;			/* 22 */
	int	zs_priv;		/* 24 */
	struct zsops *zs_ops;		/* 28 */
	u_char	zs_wreg[16];		/* 32 */
	char	zs_flags;		/* 48: bit 0 = soft interrupt pending */
	int	zs_arg0;		/* 52 */
	int	zs_arg1;		/* 56 */
	int	zs_arg2;		/* 60 */
};

#define	NZSLINE		4
#define	ZSA(a)		((struct zscc_device *)((int)(a) | 4))
#define	ZSB(a)		((struct zscc_device *)((int)(a) & ~4))
#define	ZWRITE(n, v)	zszwrite(zs->zs_addr, n, zs->zs_wreg[n] = (v))

extern int	nzs;
extern char	*zssoftCAR;
extern int	zssoftpend;
struct zscom	*zscom;
struct zscom	*zscurr;
struct zscom	*zslast;
struct zscom	*zsNcurr;
struct dev_info	**zsinfo;

extern int	strcmp();
extern char	*kalloc();
extern void	blkclr();
extern caddr_t	map_regs();
extern int	printf();
extern int	addintr();
extern void	report_dev();
extern int	getprop();
extern void	us_spin();
extern void	stop_mon_clock(), start_mon_clock();
extern int	zszread();
extern void	zszwrite();
extern int	clrzssoft();
extern int	zsintr_hi();
extern struct zsops zsops_async;
extern struct zsops *zs_proto[];

int	zsidentify(), zsattach(), zsintr();
void	zsopinit();
int	zsnull_attach(), zsnull_intr(), zsnull_softint();

static int	zsunit = 0;		/* the next unit (provisional name) */

struct dev_ops zs_ops = {
	1,
	zsidentify,
	zsattach,
};

int
zsidentify(name)
	char *name;
{
	if (strcmp(name, "zs") == 0) {
		nzs += 2;
		return (1);
	}
	return (0);
}

int	debug_flag = 0;

int
zsattach(devi)
	register struct dev_info *devi;
{
	register struct zscom *zs;
	register struct zscc_device *addr;
	register int i, j, loops;
	register int vec = 0;
	short speeds[2];

	devi->devi_unit = zsunit;
	if (zscom == 0) {
		register int size = nzs * 2 * sizeof (struct zscom);

		zscom = (struct zscom *)kalloc(size);
		blkclr((caddr_t)zscom, size);
		zssoftCAR = kalloc(NZSLINE);
		blkclr(zssoftCAR, NZSLINE);
		zsinfo = (struct dev_info **)kalloc(NZSLINE * sizeof (struct dev_info *));
		blkclr((caddr_t)zsinfo, NZSLINE * sizeof (struct dev_info *));
		zscurr = &zscom[1];
		zslast = &zscom[0];
		if (zscom == 0 || zssoftCAR == 0 || zsinfo == 0) {
			printf("zs: no space for structures\n");
			return (-1);
		}
	}
	zs = &zscom[devi->devi_unit * 2];
	stop_mon_clock();
	if (devi->devi_nreg < 1 || devi->devi_nreg > 2) {
		printf("zs%d: warning: bad register specification\n", zsunit);
		return (-1);
	}
	loops = 0;
	zs->zs_addr = addr = (struct zscc_device *)map_regs(devi->devi_reg->reg_addr,
	    devi->devi_reg->reg_size, devi->devi_reg->reg_bustype);
	do {
		if ((zszread(ZSA(zs->zs_addr), 1) & 1) && (zszread(ZSB(zs->zs_addr), 1) & 1) &&
		    (zszread(ZSA(zs->zs_addr), 0) & 4) && (zszread(ZSB(zs->zs_addr), 0) & 4))
			break;
		us_spin(1000);
	} while (loops++ <= 500);
	speeds[0] = zszread(ZSA(zs->zs_addr), 12);
	speeds[0] |= zszread(ZSA(zs->zs_addr), 13) << 8;
	speeds[1] = zszread(ZSB(zs->zs_addr), 12);
	speeds[1] |= zszread(ZSB(zs->zs_addr), 13) << 8;
	ZWRITE(9, 0xc0);
	us_spin(10);
	zs->zs_wreg[9] = 0;
	for (i = 0; i < 2; i++) {
		if (i == 0)
			zs->zs_addr = ZSA(addr);
		else {
			zs++;
			zs->zs_addr = ZSB(addr);
			zscurr = zs;
		}
		zs->zs_unit = devi->devi_unit * 2 + i;
		zsinfo[zs->zs_unit] = devi;
		zssoftCAR[zs->zs_unit] = getprop(devi->devi_nodeid,
		    i ? "port-b-ignore-cd" : "port-a-ignore-cd", 0);
		for (j = 0; zs_proto[j] != 0; j++)
			(*zs_proto[j]->zsop_attach)(zs, speeds[i]);
	}
	ZWRITE(9, 9);
	if (vec)
		ZWRITE(2, vec);
	us_spin(4000);
	start_mon_clock();
	zslast = zs;
	if (devi->devi_nintr) {
		addintr(devi->devi_intr->int_pri, zsintr_hi, devi->devi_name, zsunit);
		addintr(22, zsintr, devi->devi_name, zsunit);
	}
	report_dev(devi);
	zsunit++;
	return (0);
}

zslevel6intr()
{
	register struct zscom *zs = zscurr;
	register short n;
	register short v;

	n = 0;
	for (;;) {
		if (zs->zs_addr != 0 && zszread(ZSA(zs->zs_addr), 3) != 0)
			break;
		zs += 2;
		if (zs > zslast)
			zs = &zscom[1];
		if (++n > 1)
			return;
	}
	zscurr = zs;
	if ((v = zszread(zs->zs_addr, 2)) & 8)
		zs = zscurr - 1;
	else
		zs = zscurr;
	switch (v & 6) {
	case 0:
		(*zs->zs_ops->zsop_txint)(zs);
		break;
	case 2:
		(*zs->zs_ops->zsop_xsint)(zs);
		break;
	case 4:
		(*zs->zs_ops->zsop_rxint)(zs);
		break;
	case 6:
		(*zs->zs_ops->zsop_srint)(zs);
		break;
	}
	zsNcurr = zs;
}

void
zsopinit(zs, ops)
	register struct zscom *zs;
	register struct zsops *ops;
{
	zs->zs_txint = ops->zsop_txint;
	zs->zs_xsint = ops->zsop_xsint;
	zs->zs_rxint = ops->zsop_rxint;
	zs->zs_srint = zslevel6intr;
	zs->zs_ops = ops;
}

int
zsintr(arg0, arg1, arg2)
	int arg0, arg1, arg2;
{
	register struct zscom *zs;

	if (!clrzssoft())
		return (0);
	zssoftpend = 0;
	for (zs = zscom; zs <= zslast; zs++) {
		if (zs->zs_flags & 1) {
			zs->zs_arg0 = arg0;
			zs->zs_arg1 = arg1;
			zs->zs_arg2 = arg2;
			zs->zs_flags &= ~1;
			(*zs->zs_ops->zsop_softint)(zs);
		}
	}
	return (0);
}

struct zsops zsops_null = {
	zsnull_attach,
	zsnull_intr,
	zsnull_intr,
	zsnull_intr,
	zsnull_intr,
	zsnull_softint,
};

int
zsnull_attach(zs, speed)
	register struct zscom *zs;
	u_int speed;
{
	register int rtsoff = 0;

	zsopinit(zs, &zsops_null);
	if (zs->zs_unit == 0 && getprop(zsinfo[0]->devi_nodeid, "port-a-rts-dtr-off", 0))
		rtsoff = 1;
	else if (zs->zs_unit == 1 && getprop(zsinfo[1]->devi_nodeid, "port-b-rts-dtr-off", 0))
		rtsoff = 1;
	ZWRITE(4, 0x46);
	ZWRITE(3, 0xc0);
	ZWRITE(11, 0x50);
	ZWRITE(12, speed);
	ZWRITE(13, speed >> 8);
	ZWRITE(14, 2);
	ZWRITE(3, 0xc1);
	if (rtsoff)
		ZWRITE(5, 0x68);
	else
		ZWRITE(5, 0xea);
	ZWRITE(14, 3);
	if (zs->zs_unit == 2 || zs->zs_unit == 3)
		ZWRITE(15, 0xe8);
	zs->zs_addr->zscc_control = 0x40;
}

int
zsnull_intr(zs)
	register struct zscom *zs;
{
	register struct zscc_device *zsaddr = zs->zs_addr;
	register int c;

	zsaddr->zscc_control = 0x28;
	us_spin(2);
	zsaddr->zscc_control = 0x10;
	us_spin(2);
	c = zsaddr->zscc_data;
	us_spin(2);
	zsaddr->zscc_control = 0x30;
}

int
zsnull_softint(zs)
	register struct zscom *zs;
{
	printf("zs%d: unexpected soft int\n", zs->zs_unit);
}

struct zsops *zs_proto[] = {
	&zsops_null,
	&zsops_async,
	0,
};

int
zsstealkey()
{
	register struct zscc_device *zsaddr = zscom[2].zs_addr;
	register int c;

	zsaddr->zscc_control = 0x28;
	us_spin(2);
	zsaddr->zscc_control = 0x10;
	us_spin(2);
	c = zsaddr->zscc_data;
	us_spin(2);
	zsaddr->zscc_control = 0x30;
	return (c);
}
