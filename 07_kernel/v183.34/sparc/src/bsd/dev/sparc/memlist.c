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

static int	memlist_debug = 0;
static char	*memlistbuf = 0;
static u_int	memlistsize;

int searchpromtree();

struct memlist *
getmemlist(name, prop)
	char *name, *prop;
{
	int node, len, n, i, j, k;
	struct memlist *ml;
	struct regspec *rp;

	if (memlistbuf == 0) {
		memlistbuf = (char *)prom_alloc(0, 0x1000);
		memlistsize = 0x1000;
	}
	node = searchpromtree(prom_nextnode(0), name, memlistbuf);
	if (node == 0)
		return (0);
	if (memlist_debug)
		printf("Found %s:%s at node %x\n", name, prop, node);
	len = getproplen(node, prop);
	n = len / sizeof (struct regspec);
	if (n == 0)
		return (0);
	if (memlistsize < n * sizeof (struct memlist))
		panic("memlists too big");
	ml = (struct memlist *)memlistbuf;
	{
		char *cp = (char *)ml;
		int cnt = n * sizeof (struct memlist);

		while (cnt-- > 0)
			*cp++ = 0;
	}
	memlistsize -= n * sizeof (struct memlist);
	memlistbuf += n * sizeof (struct memlist);
	if (memlistsize < len)
		panic("memlists too big");
	rp = (struct regspec *)memlistbuf;
	{
		char *cp = (char *)rp;
		int cnt = len;

		while (cnt-- > 0)
			*cp++ = 0;
	}
	memlistsize -= len;
	memlistbuf += len;
	prom_getprop(node, prop, (caddr_t)rp);
	for (i = 0; i < n; i++) {
		if (memlist_debug)
			printf("Chunk %d: addr %x bustype %x size %x\n", i, rp[i].reg_addr, rp[i].reg_bustype, rp[i].reg_size);
		if (rp[i].reg_bustype != 0)
			continue;
		for (j = 0; j < i; j++)
			if (ml[j].address > rp[i].reg_addr)
				break;
		for (k = i; k > j; k--)
			ml[k] = ml[k - 1];
		ml[j].address = rp[i].reg_addr;
		ml[j].size = rp[i].reg_size;
	}
	for (i = 1; i < n; i++)
		if (ml[i].address)
			ml[i - 1].next = &ml[i];
	return (ml);
}

int
searchpromtree(node, name, buf)
	int node;
	char *name, *buf;
{
	int n;

	*buf = 0;
	prom_getprop(node, "name", buf);
	if (strcmp(buf, name) == 0)
		return (node);
	if ((n = prom_nextnode(node)) != 0 && (n = searchpromtree(n, name, buf)) != 0)
		return (n);
	if ((n = prom_childnode(node)) != 0 && (n = searchpromtree(n, name, buf)) != 0)
		return (n);
	return (0);
}
