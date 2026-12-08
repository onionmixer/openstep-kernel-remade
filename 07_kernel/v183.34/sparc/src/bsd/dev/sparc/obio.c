/*
 * Plan 999 probe (scratch only): the sparc-356 fragment written from the original
 * kernel bytes; file, structure, field, static and variable names are provisional.
 */

#import <sys/param.h>
#import <sys/types.h>
#import <sys/systm.h>

struct regspec {
	u_int	reg_bustype;		/* 0 */
	u_int	reg_addr;		/* 4 */
	u_int	reg_size;		/* 8 */
};

struct intrspec {
	int	int_pri;		/* 0 */
};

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

struct dev_path_ops {
	char	*dp_name;		/* 0 */
	int	(*dp_decode)();		/* 4 */
	int	(*dp_encode)();		/* 8 */
	int	(*dp_match)();		/* 12 */
};

struct memlist {
	unsigned long long	address;	/* 0 */
	unsigned long long	size;		/* 8 */
	struct memlist		*next;		/* 16 */
};

struct pathargs {
	char		*pa_name;	/* 0 */
	char		*pa_addr;	/* 4 */
	int		pa_unit;	/* 8 */
	struct dev_info	*pa_dip;	/* 12 */
};

extern label_t			*nofault;
extern int			pokefault;
extern struct dev_info		*top_devinfo;
extern struct dev_path_ops	dev_path_opstab[];
extern char			*hex_unit_devices[];

extern int	setjmp();
extern int	printf();
extern int	sprintf();
extern int	strcmp();
extern int	strncmp();
extern int	strlen();
extern char	*strcpy();
extern int	prom_alloc();
extern int	prom_nextnode();
extern int	prom_childnode();
extern int	prom_getprop();
extern int	getproplen();
extern caddr_t	getlongprop();
extern int	walk_devs();
extern int	walk_layer();
extern u_int	atou();
extern int	obio_encode_reg();
extern int	obio_match();
/* end of the shared head */

static int	obio_debug = 0;

struct dev_path_ops dev_path_opstab[] = {
	{ "obio",	0,	obio_encode_reg,	obio_match },
	{ "sbus",	0,	obio_encode_reg,	obio_match },
	{ "lebuffer",	0,	obio_encode_reg,	obio_match },
	{ "dma",	0,	obio_encode_reg,	obio_match },
	{ "ledma",	0,	obio_encode_reg,	obio_match },
	{ "espdma",	0,	obio_encode_reg,	obio_match },
	{ 0 }
};

char *hex_unit_devices[] = {
	0
};

int
obio_encode_reg(dip, buf)
	struct dev_info *dip;
	char *buf;
{
	struct regspec *rp;
	int len;
	u_int bustype, addr;

	if (obio_debug)
		printf("obio_encode_reg(): encoding <%s> ", dip->devi_name);
	if (buf == 0)
		return (0);
	*buf = 0;
	if (dip == 0)
		return (0);
	if (dip->devi_parent == 0)
		return (-1);
	if (dip->devi_nodeid == 0 || dip->devi_nodeid == -1) {
		if (obio_debug)
			printf("obio_encode_reg(): Invalid nodeid in <%s>\n", dip->devi_name);
		return (0);
	}
	len = getproplen(dip->devi_nodeid, "reg");
	rp = (struct regspec *)getlongprop(dip->devi_nodeid, "reg");
	if (rp == 0) {
		if (obio_debug)
			printf("no addr qualifier (reg) for nodeid <%x>\n", dip->devi_nodeid);
		return (1);
	}
	bustype = rp->reg_bustype;
	addr = rp->reg_addr;
	kfree(rp, len);
	sprintf(buf, "%x,%x", bustype, addr);
	if (obio_debug)
		printf("addr %x, reg_addr %x returning <%s>\n", addr, rp->reg_addr, buf);
	return (1);
}

int
obio_match(dip, addrspec)
	struct dev_info *dip;
	char *addrspec;
{
	struct regspec *rp;
	int len, match;
	u_int bustype, addr;

	bustype = atou(addrspec);
	while (*addrspec && *addrspec++ != ',')
		;
	addr = atou(addrspec);
	len = getproplen(dip->devi_nodeid, "reg");
	rp = (struct regspec *)getlongprop(dip->devi_nodeid, "reg");
	if (rp == 0) {
		if (obio_debug)
			printf("no addr qualifier (reg) for nodeid <%x>\n", dip->devi_nodeid);
		return (0);
	}
	if (obio_debug)
		printf("\tbustype %d addr %x; reg %d %x\n", bustype, addr, dip->devi_reg->reg_bustype, dip->devi_reg->reg_addr);
	match = (bustype == rp->reg_bustype && addr == rp->reg_addr);
	kfree(rp, len);
	return (match);
}
