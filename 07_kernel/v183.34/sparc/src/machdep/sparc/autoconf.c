/* 
 * Copyright (c) 1987, 1988 NeXT, Inc.
 *
 * HISTORY
 * 12-Jul-90  Gregg Kellogg (gk) at NeXT
 *	Changes to support using queue structure to bus_ctrl volume table.
 *
 *  5-Mar-90  John Seamons (jks) at NeXT
 *	Redefined cpu_type and cpu_subtype definitions to indicate processor
 *	architecture instead of product types for the MC680x0.
 *
 * 22-Jan-90  Gregg Kellogg (gk) at NeXT
 *	Added uninstall_polled_intr and uninstall_scanned_intr.
 *	ASCII'ized interfaces.
 *
 * 02-Jan-87  John Seamons (jks) at NeXT
 *	Ported to NeXT.
 */ 

/* Modified 2026-12-20: see 07_kernel/MODIFICATIONS.md */

/*
 * autoconf.c -- device autoconfiguration from the nodes of the boot PROM:
 * the tree of the devices, their drivers and registers, the disks with
 * statistics, the identification PROM and the SBus slots (OPENSTEP 4.2
 * SPARC kernel): text [0xf00b060c, 0xf00b1870), __data [0xf011c3d0,
 * 0xf011c7ac).
 *
 * Reconstructed for this project (D024, D237; plans 1036 and 1037; D374,
 * D375): written from the original SPARC bytes.  The notice above is that
 * of NeXTMach mk-108.1 next/autoconf.c: swapconf() has the one statement
 * it has there, configure() and dkn have the names they have there, and
 * pseudoconfig() goes through pseudo_inits[] (ps_count, ps_func) as
 * bus_find() does there, in another form.  The other functions were not
 * found to follow a reference text.
 *
 * Kept as the original has them: apply_range_to_reg() and
 * apply_range_to_range() stay on an entry that no range fits; map_regs()
 * counts its pages without the offset; unmap_regs() gives pmap_remove()
 * the offset where the end belongs, and gives kfree() the address with
 * its offset although the space is from map_alloc(); nothing calls
 * remove_slave().
 *
 * The nine COMMON symbols: no other file of the SPARC build so far has
 * them with the sizes of the original; the bytes do not show which object
 * did.  struct dev_info has 56 bytes here (kalloc()); the other SPARC
 * files describe its first 48 bytes or nothing of it.  One file is a
 * choice, not something the bytes decide; the file name and the
 * structure, field, macro, static and variable names are provisional;
 * fill_devinfo(), find_devops(), have_slave(), add_slave(),
 * remove_slave() and init_opslist() have no symbol in the original.
 */

#import <sys/types.h>

/* the properties of a device node */
struct regspec {
	u_int	reg_bustype;		/* 0 */
	u_int	reg_addr;		/* 4 */
	u_int	reg_size;		/* 8 */
};

struct intrspec {
	int	int_pri;		/* 0 */
	int	int_vec;		/* 4 */
};

struct rangespec {
	u_int	rng_cbustype;		/* 0 */
	u_int	rng_coffset;		/* 4 */
	u_int	rng_bustype;		/* 8 */
	u_int	rng_offset;		/* 12 */
	u_int	rng_size;		/* 16 */
};

/* a driver's operations; 13 words in the original data */
struct dev_ops {
	int	devo_rev;		/* 0 */
	int	(*devo_identify)();	/* 4 */
	int	(*devo_attach)();	/* 8 */
	int	(*devo_open)();		/* 12 */
	int	devo_spare[9];		/* 16 */
};

/* one entry of the driver table av_opstab[] */
struct dev_opslist {
	struct dev_opslist	*devl_next;	/* 0 */
	struct dev_ops		*devl_ops;	/* 4 */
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
	int		devi_nrng;	/* 48 */
	struct rangespec *devi_rng;	/* 52 */
};

struct idprom {
	u_char	id_format;		/* 0 */
	u_char	id_machine;		/* 1 */
	u_char	id_ether[6];		/* 2 */
	long	id_date;		/* 8 */
	u_int	id_serial:24;		/* 12 */
	u_char	id_xsum;		/* 15 */
	u_char	id_undef[16];		/* 16 */
};

struct machinfo {
	int	mi_type;		/* 0 */
};

struct pseudo_init {
	int	ps_count;		/* 0 */
	int	(*ps_func)();		/* 4 */
};

struct cdevsw {
	int	(*d_open)();		/* 0 */
	int	d_pad4[10];		/* 4 */
};

/* the disks that have statistics */
struct dk_ivec {
	char	*dk_name;		/* 0 */
	short	dk_unit;		/* 4 */
};

#define CPU_SUN4M_50	0x72		/* cpu */
#define CPU_SUN4M	0x80
#define DK_MAX		32		/* entries of dk_ivec[] */
#define MMU_PAGEOFFSET	0xfff

extern int			cpu;
extern struct machinfo		mach_info;
extern struct dev_opslist	av_opstab[];
extern struct pseudo_init	pseudo_inits[];
extern struct cdevsw		cdevsw[];
extern int			nchrdev;
extern long			dumplo;
extern int			sbus_numslots;
extern u_int			sbus_basepage[], sbus_slotsize[];
extern int			page_size;
extern struct pmap		*kernel_pmap;

extern caddr_t	kalloc(), map_alloc();
extern void	kfree(), blkclr(), panic(), splx();
extern int	printf(), strcmp(), splusclock(), ipltospl(), localetheraddr(), cninit();
extern void	pmap_enter_dev(), pmap_remove();
extern int	prom_nextnode(), prom_childnode(), prom_getproplen(), prom_getprop(), prom_getidprom();

/* COMMON symbols; the object that defined them is not known */
struct dev_info	*top_devinfo;
struct dk_ivec	dk_ivec[DK_MAX];
long		dk_read[DK_MAX];
int		dkn;
long		dk_bps[DK_MAX], dk_wds[DK_MAX], dk_xfer[DK_MAX], dk_seek[DK_MAX], dk_time[DK_MAX];

extern void	idprom(), sbus_config(), pseudoconfig(), attach_devs(), walk_layer(), decode_address();
extern char	*getlongprop();
static void	fill_devinfo(), add_slave(), init_opslist();
static struct dev_ops	*find_devops();

/* the drivers that are in the kernel */
struct dev_opslist	*dev_opslist = 0;

/* interrupt priority to SBus level */
int	svimap[16] = { 0, 0, 1, 2, 0, 3, 0, 4, 0, 5, 0, 6, 0, 7, 0, 0 };

int	SPLMB = 5;
int	splvm_val = 0xa00;

void
configure()
{
	idprom();
	sbus_config();
	pseudoconfig();
	cninit();
}

void
sbus_config()
{
	init_opslist();
	top_devinfo = (struct dev_info *)kalloc(sizeof (struct dev_info));
	blkclr(top_devinfo, sizeof (struct dev_info));
	top_devinfo->devi_nodeid = prom_nextnode(0);
	fill_devinfo(top_devinfo);
	attach_devs(top_devinfo);
}

static char	*range_warning = "Warning: Out of range %s specification in device node <%s>\n";

void
apply_range_to_reg(name, nrange, range, nreg, reg)
	char *name;
	int nrange;
	struct rangespec *range;
	int nreg;
	struct regspec *reg;
{
	struct rangespec *rp;
	int i;

	if (nrange <= 0)
		return;
	while (nreg-- > 0) {
		for (i = 0, rp = range; i < nrange; i++, rp++)
			if (reg->reg_bustype == rp->rng_cbustype)
				break;
		if (i == nrange) {
			printf(range_warning, "register", name);
			continue;
		}
		reg->reg_addr += rp->rng_offset;
		reg->reg_bustype = rp->rng_bustype;
		reg++;
	}
}

void
apply_range_to_range(name, nrange, range, nrng, rng)
	char *name;
	int nrange;
	struct rangespec *range;
	int nrng;
	struct rangespec *rng;
{
	struct rangespec *rp;
	int i;

	if (nrange <= 0)
		return;
	while (nrng-- > 0) {
		for (i = 0, rp = range; i < nrange; i++, rp++)
			if (rng->rng_bustype == rp->rng_cbustype)
				break;
		if (i == nrange) {
			printf(range_warning, "range", name);
			continue;
		}
		rng->rng_offset += rp->rng_offset;
		rng->rng_bustype = rp->rng_bustype;
		rng++;
	}
}

static int	zs_unit = 0;

/* the properties of the node of a new device */
static void
fill_devinfo(dip)
	struct dev_info *dip;
{
	int node = dip->devi_nodeid;
	int len;

	dip->devi_name = getlongprop(node, "name");
	if (strcmp("zs", dip->devi_name) == 0)
		dip->devi_unit = zs_unit++;
	if ((len = getproplen(node, "intr")) > 0) {
		dip->devi_nintr = len / sizeof (struct intrspec);
		dip->devi_intr = (struct intrspec *)getlongprop(node, "intr");
	} else if ((len = getproplen(node, "interrupts")) > 0) {
		dip->devi_nintr = len / sizeof (struct intrspec);
		dip->devi_intr = (struct intrspec *)getlongprop(node, "interrupts");
	}
	if ((len = getproplen(node, "reg")) > 0) {
		dip->devi_nreg = len / sizeof (struct regspec);
		if (dip->devi_nreg > 0) {
			dip->devi_reg = (struct regspec *)getlongprop(node, "reg");
			if (dip->devi_parent && dip->devi_parent->devi_nrng > 0 && dip->devi_parent->devi_rng)
				apply_range_to_reg(dip->devi_name, dip->devi_parent->devi_nrng,
				    dip->devi_parent->devi_rng, dip->devi_nreg, dip->devi_reg);
		}
	}
	if ((len = getproplen(node, "ranges")) > 0) {
		dip->devi_nrng = len / sizeof (struct rangespec);
		if (dip->devi_nrng > 0) {
			dip->devi_rng = (struct rangespec *)getlongprop(node, "ranges");
			if (dip->devi_parent && dip->devi_parent->devi_nrng > 0 && dip->devi_parent->devi_rng)
				apply_range_to_range(dip->devi_name, dip->devi_parent->devi_nrng,
				    dip->devi_parent->devi_rng, dip->devi_nrng, dip->devi_rng);
		} else if (dip->devi_parent) {
			dip->devi_nrng = dip->devi_parent->devi_nrng;
			dip->devi_rng = dip->devi_parent->devi_rng;
		} else {
			dip->devi_nrng = 0;
			dip->devi_rng = 0;
		}
	} else if (dip->devi_parent) {
		dip->devi_nrng = dip->devi_parent->devi_nrng;
		dip->devi_rng = dip->devi_parent->devi_rng;
	} else {
		dip->devi_nrng = 0;
		dip->devi_rng = 0;
	}
}

/* the driver that knows the name of a device */
static struct dev_ops *
find_devops(name)
	char *name;
{
	struct dev_opslist *dol;

	for (dol = dev_opslist; dol->devl_ops; dol = dol->devl_next)
		if ((*dol->devl_ops->devo_identify)(name))
			return (dol->devl_ops);
	return (0);
}

static int
have_slave(dip, node)
	struct dev_info *dip;
	int node;
{
	struct dev_info *p;

	for (p = dip->devi_slaves; p; p = p->devi_next)
		if (p->devi_nodeid == node)
			return (1);
	return (0);
}

static void
add_slave(dip, slave)
	struct dev_info *dip, *slave;
{
	struct dev_info *p;

	if (dip->devi_slaves == 0)
		dip->devi_slaves = slave;
	else {
		for (p = dip->devi_slaves; p->devi_next; p = p->devi_next)
			;
		p->devi_next = slave;
	}
}

/* nothing calls this one */
static int
remove_slave(dip, slave)
	struct dev_info *dip, *slave;
{
	struct dev_info *p;

	if (dip->devi_slaves == slave) {
		dip->devi_slaves = slave->devi_next;
		return (0);
	}
	for (p = dip->devi_slaves; p; p = p->devi_next)
		if (p->devi_next == slave) {
			p->devi_next = p->devi_next->devi_next;
			return (0);
		}
	return (-1);
}

/* make the list of the drivers from the table */
static void
init_opslist()
{
	struct dev_opslist *dol, *next;

	for (dol = av_opstab, next = dol; dol->devl_ops; dol = next)
		dol->devl_next = ++next;
	dev_opslist = av_opstab;
}

int
obio_identify(name)
	char *name;
{
	return (strcmp(name, "obio") == 0);
}

int
obio_attach(dip)
	struct dev_info *dip;
{
	attach_devs(dip);
	return (0);
}

struct dev_ops	obio_ops = { 1, obio_identify, obio_attach };

int
iommu_identify(name)
	char *name;
{
	return (strcmp(name, "iommu") == 0);
}

int
iommu_attach(dip)
	struct dev_info *dip;
{
	attach_devs(dip);
	return (0);
}

struct dev_ops	iommu_ops = { 1, iommu_identify, iommu_attach };

int
sbus_identify(name)
	char *name;
{
	return (strcmp(name, "sbus") == 0);
}

int
sbus_attach(dip)
	struct dev_info *dip;
{
	attach_devs(dip);
	return (0);
}

struct dev_ops	sbus_ops = { 1, sbus_identify, sbus_attach };

/* make the devices below dip and attach those that have a driver */
void
attach_devs(dip)
	struct dev_info *dip;
{
	struct dev_info *new, *next, *first = 0;
	int node;

	if ((node = prom_childnode(dip->devi_nodeid)) == 0)
		return;
	do {
		if (have_slave(dip, node))
			continue;
		new = (struct dev_info *)kalloc(sizeof (struct dev_info));
		blkclr(new, sizeof (struct dev_info));
		add_slave(dip, new);
		new->devi_nodeid = node;
		new->devi_parent = dip;
		fill_devinfo(new);
		new->devi_driver = find_devops(new->devi_name);
		if (first == 0)
			first = new;
	} while (node = prom_nextnode(node));
	for (new = first; new; new = first) {
		first = new->devi_next;
		if (new->devi_driver)
			(*new->devi_driver->devo_attach)(new);
	}
}

void
walk_devs(dip, func, arg)
	struct dev_info *dip;
	void (*func)();
	caddr_t arg;
{
	walk_layer(dip, func, arg);
	for (; dip; dip = dip->devi_next)
		if (dip->devi_slaves)
			walk_devs(dip->devi_slaves, func, arg);
}

void
walk_layer(dip, func, arg)
	struct dev_info *dip;
	void (*func)();
	caddr_t arg;
{
	for (; dip; dip = dip->devi_next)
		(*func)(dip, arg);
}

void
walk_slaves(dip, func, arg)
	struct dev_info *dip;
	void (*func)();
	caddr_t arg;
{
	for (; dip; dip = dip->devi_next)
		if (dip->devi_slaves)
			(*func)(dip->devi_slaves, arg);
}

/* the bus of a physical page */
int
bustype(page)
	int page;
{
	u_int space;

	space = page >> 20;
	switch (cpu) {
	case CPU_SUN4M_50:
		switch (space) {
		case 0:
			return (2);
		case 9:
			return (4);
		case 14:
			return (5);
		case 15:
			return (3);
		}
		return (1);
	case CPU_SUN4M:
		space = page >> 16;
		switch (space) {
		case 0:
			return (2);
		case 1:
			return (3);
		case 3:
		case 4:
		case 5:
		case 6:
		case 7:
			return (5);
		}
		return (1);
	}
	return (1);
}

void
report_dev(dip)
	struct dev_info *dip;
{
	int nreg = dip->devi_nreg;
	int nintr = dip->devi_nintr;
	int i;

	printf("%s%d", dip->devi_name, dip->devi_unit);
	for (i = 0; i < nreg; i++) {
		printf(i == 0 ? " at" : " and");
		decode_address(dip->devi_reg[i].reg_bustype, dip->devi_reg[i].reg_addr);
	}
	for (i = 0; i < nintr; i++) {
		if (i == 0)
			printf(" ");
		else
			printf(", ");
		printf("pri %d", dip->devi_intr[i].int_pri & 0xf);
		switch (dip->devi_intr[i].int_pri & ~0xf) {
		case 0x10:
			printf(" (soft)");
			break;
		case 0x20:
			printf(" (onboard)");
			break;
		case 0x30:
			printf(" (sbus level %d)", svimap[dip->devi_intr[i].int_pri & 0xf]);
			break;
		}
		if (dip->devi_intr[i].int_vec)
			printf(" vec 0x%x", dip->devi_intr[i].int_vec);
	}
	printf("\n");
}

char	ukbuf[] = "space #";

/* print the address space and the address of a register */
void
decode_address(space, addr)
	u_int space, addr;
{
	char *name;

	if (space == -1)
		name = "virtual";
	else {
		ukbuf[6] = "0123456789ABCDEF"[space & 0xf];
		name = ukbuf;
		if (cpu == CPU_SUN4M_50)
			switch (space) {
			case 0:
				name = "obmem";
			case 14:
				name = "SBus slot #";
				name[10] = "0123456789abcdef"[addr >> 28];
				addr &= 0x0fffffff;
				break;
			case 15:
				if (addr <= 0xf0ffffff)
					name = "sys";
				else {
					name = "obio";
					addr -= 0xf1000000;
				}
				break;
			}
	}
	printf(" %s 0x%x", name, addr);
}

/* an integer property; 1 when it has no value */
int
getprop(node, name, def)
	int node;
	char *name;
	int def;
{
	int val;

	switch (getproplen(node, name)) {
	case 0:
		return (1);
	case sizeof (int):
		prom_getprop(node, name, &val);
		return (val);
	case -1:
	default:
		return (def);
	}
}

int
getproplen(node, name)
	int node;
	char *name;
{
	return (prom_getproplen(node, name));
}

char *
getlongprop(node, name)
	int node;
	char *name;
{
	int len;
	char *buf;

	if ((len = getproplen(node, name)) <= 0)
		return (0);
	buf = kalloc(len);
	blkclr(buf, len);
	if (buf == 0)
		panic("getlongprop: kalloc failed");
	prom_getprop(node, name, buf);
	return (buf);
}

/* a statistics entry for a disk */
int
newdk(name, unit)
	char *name;
	int unit;
{
	int i, slot = -1;

	for (i = 0; i < dkn; i++)
		if (dk_ivec[i].dk_name == 0 || *dk_ivec[i].dk_name == 0) {
			slot = i;
			break;
		}
	if (slot < 0) {
		if (dkn >= DK_MAX)
			return (-1);
		slot = dkn++;
	}
	dk_ivec[slot].dk_name = name;
	dk_ivec[slot].dk_unit = unit;
	return (slot);
}

int
remdk(slot)
	int slot;
{
	if (slot >= dkn)
		return (-1);
	if (slot < 0)
		return (-1);
	dk_ivec[slot].dk_name = "";
	dk_ivec[slot].dk_unit = 0;
	dk_time[slot] = dk_seek[slot] = dk_xfer[slot] = dk_wds[slot] = dk_bps[slot] = dk_read[slot] = 0;
	if (slot + 1 == dkn)
		dkn = slot;
	return (0);
}

void
swapconf()
{
	dumplo = 0;
}

/* the device number of a device */
int
finddev(type, dip)
	int type;
	struct dev_info *dip;
{
	int (*open)();
	int i;
	struct cdevsw *cdp;

	if (dip == 0 || dip->devi_driver == 0 || (open = dip->devi_driver->devo_open) == 0)
		return (-1);
	if (type != 'b')
		for (cdp = cdevsw, i = 0; i < nchrdev; cdp++, i++)
			if (cdp->d_open == open)
				return ((dev_t)((i << 8) | dip->devi_unit));
	return (-1);
}

/* check the identification PROM and take the Ethernet address */
void
idprom()
{
	struct idprom id;
	u_char *cp, xsum = 0;
	int i;

	prom_getidprom(&id, sizeof (id));
	cp = (u_char *)&id;
	for (i = 0; i < 16; i++)
		xsum ^= *cp++;
	if (xsum != 0)
		printf("Warning: NVRAM checksum error [%x]\n", xsum);
	if (id.id_format == 1)
		localetheraddr(id.id_ether, 0);
	else
		printf("Invalid format code (%d) in NVRAM\n", id.id_format);
}

void
setcputype()
{
	struct idprom id;

	cpu = -1;
	prom_getidprom(&id, sizeof (id));
	if (id.id_format == 1)
		cpu = id.id_machine;
	else if (id.id_format == 0x80)
		cpu = 0x80;
	else
		printf("Invalid format type (%d) in NVRAM\n", id.id_format);
	switch (cpu) {
	case CPU_SUN4M_50:
	case CPU_SUN4M:
		break;
	case -1:
	default:
		printf("machine type 0x%x in NVRAM\n", cpu);
		panic("No known machine types configured in!\n");
	}
	mach_info.mi_type = cpu;
}

int
machineid()
{
	struct idprom id;
	int m;

	prom_getidprom(&id, sizeof (id));
	m = id.id_machine << 24;
	m += id.id_serial;
	return (m);
}

void
pseudoconfig()
{
	struct pseudo_init *ps;
	int i;

	for (ps = pseudo_inits; ps->ps_count > 0; ps++)
		for (i = 0; i < ps->ps_count; i++)
			(*ps->ps_func)(i);
}

/* the SBus slot of a physical address */
int
sbusslot(addr)
	u_int addr;
{
	u_int i;

	for (i = 0; i < sbus_numslots; i++)
		if (addr - (sbus_basepage[i] << 12) <= sbus_slotsize[i] - 1)
			return (i);
	return (-1);
}

/* the SBus slot of a physical address if it is a slave-only slot */
int
slaveslot(addr)
	u_int addr;
{
	int mask, slot, bit;

	if (mask = getprop(0, "slave-only", 0)) {
		slot = sbusslot(addr);
		if (slot != -1) {
			bit = 1 << slot;
			return ((mask & bit) ? slot : -1);
		}
	}
	return (-1);
}

/* map the registers of a device */
caddr_t
map_regs(addr, size, space)
	caddr_t addr;
	u_int size;
	int space;
{
	caddr_t base, va, kva;
	u_int off, len;
	int s, i, npages, bus;

	off = (u_int)addr & MMU_PAGEOFFSET;
	if (space == -1)
		return (addr);
	len = size + off;
	bus = space;
	s = splusclock();
	base = map_alloc(len, 0);
	splx(s);
	if (base == 0)
		panic("out of kernel_map for devices");
	kva = (caddr_t)((u_int)base | off);
	npages = size / page_size;
	if (size % page_size)
		npages++;
	for (i = 0, va = kva; i < npages; i++) {
		pmap_enter_dev(kernel_pmap, (u_int)va & ~MMU_PAGEOFFSET, addr, bus, 3, 0, 1);
		va += page_size;
		addr += page_size;
	}
	return (kva);
}

void
unmap_regs(addr, size)
	caddr_t addr;
	u_int size;
{
	u_int off;
	int s;

	off = (u_int)addr & MMU_PAGEOFFSET;
	size += off;
	pmap_remove(kernel_pmap, (u_int)addr & ~MMU_PAGEOFFSET, off);
	s = splusclock();
	kfree(addr, size);
	splx(s);
}

/* a device that does DMA at this priority: raise splvm() */
void
adddma(pri)
	int pri;
{
	int s;

	s = ipltospl(pri & 0xf);
	if (s > splvm_val) {
		splvm_val = s;
		SPLMB = ((s + 0x100) >> 9) & 0xf;
	}
}

int	devdesc_found = 0;

/* the unit-th device of this name in one layer */
struct dev_info *
find_slave_devinfo(dip, name, unit)
	struct dev_info *dip;
	char *name;
	int unit;
{
	for (; dip; dip = dip->devi_next)
		if (strcmp(dip->devi_name, name) == 0 && devdesc_found++ == unit)
			return (dip);
	return (0);
}

struct dev_info *
find_devinfo(dip, name, unit)
	struct dev_info *dip;
	char *name;
	int unit;
{
	struct dev_info *p;

	if (p = find_slave_devinfo(dip, name, unit))
		return (p);
	for (; dip; dip = dip->devi_next)
		if (dip->devi_slaves && (p = find_devinfo(dip->devi_slaves, name, unit)))
			return (p);
	return (0);
}

struct dev_info *
findDeviceinfoForDevice(name, unit)
	char *name;
	int unit;
{
	devdesc_found = 0;
	return (find_devinfo(top_devinfo, name, unit));
}
