/*
 * fillsysinfo.c -- SPARC well-known device mapping, machine and module
 * information from the PROM device tree, and the sun4m memory error
 * enable (OPENSTEP 4.2 SPARC kernel): text [0xf0098140, 0xf0098ab0),
 * __data [0xf0112910, 0xf0113478).
 *
 * Authored for this project (D024, D237; plans 1004 and 1005; D342,
 * D343): written from the original SPARC bytes; no reference text
 * defines these functions.  The file name follows the sccsid string,
 * which is the original __data bytes.  The entries at 0xf00981d0 and
 * 0xf0098348 have no symbol in the original; they are the file statics
 * map_tree() and map_dev() here.  sun4m_memerr_init() reads the device
 * table of this file.  The declarations before the sccsid are the head
 * shared with fpu.c, kept as probed.  The division into fillsysinfo.c
 * and fpu.c is the user choice (D343); the original file boundary is
 * not decided by the bytes.  Structure, field, static and variable names
 * and the file place are provisional.
 */

#import <sys/types.h>

#define	PGSHIFT		12
#define	NBPG		(1 << PGSHIFT)
#define	PSR_EF		0x1000

/* zero a buffer in line (the plan 999 memlist form) */
#define	FSI_ZERO(p, n) {					\
	char *cp = (char *)(p);					\
	int cnt = (n);						\
								\
	while (cnt-- > 0)					\
		*cp++ = 0;					\
}

/* well-known devices (wk_flags bits) */
#define	WK_REQUIRED	0x1
#define	WK_MAPPED	0x2
#define	WK_OPTIONAL	0x4

struct wkdev {
	char	*wk_name;		/* 0 */
	u_int	wk_vaddr;		/* 4 */
	u_short	wk_npages;		/* 8 */
	u_short	wk_flags;		/* 10 */
};

struct rangespec {
	u_int	rng_cbustype;		/* 0 */
	u_int	rng_coffset;		/* 4 */
	u_int	rng_bustype;		/* 8 */
	u_int	rng_offset;		/* 12 */
	u_int	rng_size;		/* 16 */
};

struct regspec {
	u_int	reg_bustype;		/* 0 */
	u_int	reg_addr;		/* 4 */
	u_int	reg_size;		/* 8 */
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
	char	*mi_name;		/* 4 */
	int	mi_nmods;		/* 8 */
	int	mi_niommu;		/* 12 */
	int	mi_w4;			/* 16 */
};

struct iommuinfo {
	int	io_coherent;		/* 0 */
	int	io_pagesize;		/* 4 */
};

struct mmcinfo {
	int	mc_type;		/* 0 */
	char	*mc_name;		/* 4 */
	int	mc_parity_width;	/* 8 */
	int	mc_ecc_width;		/* 12 */
};

struct modinfo {
	int	mi_type;		/* 0 */
	char	*mi_name;		/* 4 */
	int	mi_mid;			/* 8 */
	int	mi_w3;			/* 12 */
	int	mi_nmmus;		/* 16 */
	int	mi_mmu_splitid;		/* 20 */
	int	mi_ncaches;		/* 24 */
	int	mi_cache_splitid;	/* 28 */
	int	mi_cache_physical;	/* 32 */
	int	mi_cache_wthru;		/* 36 */
	int	mi_cache_linesize;	/* 40 */
	int	mi_cache_nlines;	/* 44 */
	int	mi_cache_assoc;		/* 48 */
	int	mi_coherent;		/* 52 */
	int	mi_mmu_nctx;		/* 56 */
	int	mi_w15;			/* 60 */
	int	mi_sparcversion;	/* 64 */
	int	mi_bcopy;		/* 68 */
	int	mi_bfill;		/* 72 */
	int	mi_icache_linesize;	/* 76 */
	int	mi_icache_nlines;	/* 80 */
	int	mi_icache_assoc;	/* 84 */
	int	mi_dcache_linesize;	/* 88 */
	int	mi_dcache_nlines;	/* 92 */
	int	mi_dcache_assoc;	/* 96 */
	int	mi_ecache_linesize;	/* 100 */
	int	mi_ecache_nlines;	/* 104 */
	int	mi_ecache_assoc;	/* 108 */
	int	mi_ecache_parity;	/* 112 */
};

/* property descriptors (pd_type 0: present or not, 1 and 2: the value) */
struct propdesc {
	char	*pd_name;		/* 0 */
	u_int	pd_type;		/* 4 */
	int	*pd_dst;		/* 8 */
};

struct devdesc {
	char		*dd_name;	/* 0 */
	int		dd_len;		/* 4 */
	struct propdesc	*dd_start;	/* 8 */
	struct propdesc	*dd_end;	/* 12 */
	int		*dd_count;	/* 16 */
};

/* floating point */
struct fsi_fq {
	int	fq_addr;		/* 0 */
	int	fq_instr;		/* 4 */
};

struct fpctx {
	int		fp_regs[32];	/* 0 */
	int		fp_fsr;		/* 128 */
	int		fp_w33;		/* 132 */
	int		fp_w34;		/* 136 */
	int		fp_qcnt;	/* 140 */
	struct fsi_fq	fp_q[16];	/* 144 */
};


struct fsi_thread {
	char		th_pad[40];	/* 0 */
	struct fsi_pcb	*pcb;		/* 40 */
};

struct fsi_regs {
	int	r_psr;			/* 0 */
	int	r_pc;			/* 4 */
	int	r_npc;			/* 8 */
	int	r_y;			/* 12 */
	int	r_g[7];			/* 16 */
	int	r_o[8];			/* 44 */
};

struct fsi_pcb {
	char		pcb_pad[564];	/* 0 */
	struct fsi_regs	pcb_regs;	/* 564 */
	int		pcb_w160;	/* 640 */
	struct fpctx	*pcb_fpctx;	/* 644 */
};

struct fsi_fpstate {
	int	fs_w[7];		/* 0 */
	int	fs_addr;		/* 28 */
	int	fs_pc;			/* 32 */
	int	fs_w9;			/* 36 */
	int	fs_rw;			/* 40 */
	int	fs_w11;			/* 44 */
};

extern struct fsi_thread	*active_threads[];
#define	current_thread()	(active_threads[0])

extern caddr_t	utimersp;
extern int	hostid;
extern int	small_4m;
extern int	beval;
extern int	fpu_exists;
extern struct fsi_regs	*fptraprp;

extern int	prom_nextnode();
extern int	prom_childnode();
extern int	prom_getprop();
extern int	prom_getproplen();
extern int	prom_getidprom();
extern int	prom_map();
extern int	prom_printf();
extern int	apply_range_to_range();
extern int	apply_range_to_reg();
extern int	strcmp();
extern int	strncmp();
extern char	*strcpy();
extern u_int	getpsr();
extern caddr_t	kalloc();
extern void	kfree();
extern void	bcopy();
extern void	panic();
extern void	trap();
extern void	flush_user_windows_to_stack();
extern void	fp_dumpregs();
extern void	fp_enable();
extern int	fp_emulator();
extern int	fpu_simulator();
extern void	_fp_read_pfreg();
extern void	_fp_write_pfsr();

void	fill_node();
void	fill_nodeinfo();
void	fill_modinfo();
struct fpctx	*fpu_ctxalloc();
void	fp_traps();

/* floating point trap types */
enum fsi_ftt { FTT_NONE, FTT_IEEE, FTT_UNFINISHED, FTT_UNIMPLEMENTED, FTT_SEQUENCE, FTT_ALIGNMENT, FTT_FAULT };

static char sccsid[] = "@(#)fillsysinfo.c 1.60 94/01/03 SMI";

int		sbus_numslots = 0;
u_int		sbus_basepage[32] = { 0 };
u_int		sbus_slotsize[32] = { 0 };
struct machinfo	mach_info = { 0 };
struct iommuinfo	iommu_info = { 0 };
struct mmcinfo	mmc_info = { 0 };
struct modinfo	mod_info[4] = { 0 };
char		sysname[40] = { 0 };
char		modname[4][40] = { 0 };
char		mcname[40] = { 0 };
int		obpctx[3] = { 0 };
int		obp_mailbox[3] = { 0 };
int		debug_fillsysinfo = 0;

char	psname[] = "name";
char	psdevtype[] = "device_type";
char	psrange[] = "ranges";
char	psreg[] = "reg";
char	pspagesize[] = "page-size";
char	psccoher[] = "cache-coherence?";
char	psaddr[] = "address";
char	psmmc[] = "memory-controller";
char	psemmc[] = "eccmemctl";
char	pspmmc[] = "parmemctl";
char	psiommu[] = "iommu";
char	psproc[] = "processor";
char	pscpu[] = "cpu";

static struct wkdev wkdevs[] = {
	{ "iommu",	0xfefe0000, 1, WK_REQUIRED },
	{ "eccmemctl",	0xfefef000, 1, WK_OPTIONAL },
	{ "counter",	0xfeff9000, 5, WK_REQUIRED },
	{ "interrupt",	0xfeff4000, 5, WK_REQUIRED },
	{ "eeprom",	0xfeffe000, 2, WK_REQUIRED },
	{ "sbus",	0xfefea000, 1, WK_REQUIRED },
	{ "auxio",	0xfeff0000, 1, WK_OPTIONAL },
	{ 0 },
};

static void	map_tree();
static void	map_dev();

void
map_wellknown_devices()
{
	register struct wkdev *dp;
	int missing = 0;

	map_tree(prom_nextnode(0), 0, 0);
	for (dp = wkdevs; dp->wk_name; dp++)
		if (!(dp->wk_flags & WK_MAPPED) && !(dp->wk_flags & WK_OPTIONAL)) {
			prom_printf("required device %s not mapped\n", dp->wk_name);
			missing++;
		}
	if (missing)
		panic("map_wellknown_devices");
	utimersp = (caddr_t)0xfeff9000;
}

static void
map_tree(int parent, int nrange, struct rangespec *range)
{
	int node;
	char name[40];
	struct rangespec rng[8];
	int n, i;

	for (node = prom_childnode(parent); node; node = prom_nextnode(node)) {
		FSI_ZERO(name, sizeof (name));
		if (prom_getprop(node, psname, name) != -1)
			map_dev(node, nrange, range, name);
		n = prom_getproplen(node, psrange) / sizeof (struct rangespec);
		if (n > 0 && n < 8) {
			prom_getprop(node, psrange, (caddr_t)rng);
			apply_range_to_range(name, nrange, range, n, rng);
			if (strcmp(name, "sbus") == 0) {
				sbus_numslots = n;
				for (i = 0; i < n; i++) {
					sbus_basepage[i] = (rng[i].rng_bustype << 20) | (rng[0].rng_offset >> 12);
					sbus_slotsize[i] = rng[i].rng_size;
				}
			}
			map_tree(node, n, rng);
		} else
			map_tree(node, nrange, range);
	}
}

static void
map_dev(int node, int nrange, struct rangespec *range, char *name)
{
	register struct wkdev *dp = wkdevs;
	struct regspec regs[32];
	register struct regspec *rp = regs;
	u_int nreg, npages, phys;
	int space, pg, first = 1;

	for (; dp->wk_name; dp++)
		if (strcmp(dp->wk_name, name) == 0)
			goto found;
	return;
found:
	nreg = prom_getproplen(node, psreg) / sizeof (struct regspec);
	if (debug_fillsysinfo)
		prom_printf("nreg for %s is %d\n", name, nreg);
	prom_getprop(node, psreg, (caddr_t)regs);
	apply_range_to_reg(name, nrange, range, nreg, regs);
	if (debug_fillsysinfo)
		prom_printf("mapping %s to %x\n", name, dp->wk_vaddr);
	pg = 0;
	for (; nreg != 0; nreg--, rp++) {
		phys = rp->reg_addr;
		space = rp->reg_bustype;
		npages = ((rp->reg_size - 1) >> PGSHIFT) + 1;
		if (small_4m && first && strcmp(dp->wk_name, "counter") == 0 && rp->reg_size != 0x4000)
			npages = 4;
		if (small_4m && first && strcmp(dp->wk_name, "interrupt") == 0 && rp->reg_size != 0x4000)
			npages = 4;
		first = 0;
		for (; npages != 0; npages--) {
			prom_map(dp->wk_vaddr + (pg << PGSHIFT), space, phys, NBPG);
			phys += NBPG;
			pg++;
		}
	}
	dp->wk_flags |= WK_MAPPED;
}

static int	fsi_w0 = 0;
static int	fsi_w1 = 0;
static int	cpu_mid = 0;
static int	cpu_nmmus = 1;
static int	cpu_mmu_splitid = 0;
static int	cpu_ncaches = 1;
static int	cpu_cache_splitid = 0;
static int	cpu_cache_physical = 0;
static int	cpu_cache_wthru = 0;
static int	cpu_cache_linesize = 32;
static int	cpu_cache_nlines = 2048;
static int	cpu_cache_assoc = 1;
static int	cpu_cache_coherence = 0;
static int	cpu_mmu_nctx = 8;
static int	cpu_sparcversion = 7;
static int	cpu_bcopy = 0;
static int	cpu_bfill = 0;
static int	cpu_icache_linesize = 0;
static int	cpu_icache_nlines = 0;
static int	cpu_icache_assoc = 1;
static int	cpu_dcache_linesize = 0;
static int	cpu_dcache_nlines = 0;
static int	cpu_dcache_assoc = 1;
static int	cpu_ecache_linesize = 0;
static int	cpu_ecache_nlines = 0;
static int	cpu_ecache_assoc = 1;
static int	cpu_ecache_parity = 0;
static int	cpu_impl = 0;
static int	cpu_version = 0;

static struct propdesc emmc_props[] = {
	{ "mc-type",		2, (int *)mcname },
	{ "width",		1, &mmc_info.mc_ecc_width },
	{ "ecc-width",		1, &mmc_info.mc_ecc_width },
	{ "parity-width",	1, &mmc_info.mc_parity_width },
};

static struct propdesc pmmc_props[] = {
	{ "mc-type",		2, (int *)mcname },
	{ "width",		1, &mmc_info.mc_parity_width },
	{ "ecc-width",		1, &mmc_info.mc_ecc_width },
	{ "parity-width",	1, &mmc_info.mc_parity_width },
};

static struct propdesc mmc_props[] = {
	{ "mc-type",		2, (int *)mcname },
	{ "ecc-width",		1, &mmc_info.mc_ecc_width },
	{ "parity-width",	1, &mmc_info.mc_parity_width },
};

static struct propdesc iommu_props[] = {
	{ psccoher,		0, &iommu_info.io_coherent },
	{ pspagesize,		1, &iommu_info.io_pagesize },
};

static struct propdesc cpu_props[] = {
	{ "sparcversion",		1, &cpu_sparcversion },
	{ "mid",			1, &cpu_mid },
	{ "bcopy?",			0, &cpu_bcopy },
	{ "bfill?",			0, &cpu_bfill },
	{ "nmmus",			1, &cpu_nmmus },
	{ "mmu-splitid?",		0, &cpu_mmu_splitid },
	{ "mmu-nctx",			1, &cpu_mmu_nctx },
	{ "ncaches",			1, &cpu_ncaches },
	{ "cache-splitid?",		0, &cpu_cache_splitid },
	{ "cache-physical?",		0, &cpu_cache_physical },
	{ "cache-wthru?",		0, &cpu_cache_wthru },
	{ "cache-coherence?",		0, &cpu_cache_coherence },
	{ "cache-associativity",	1, &cpu_cache_assoc },
	{ "cache-nlines",		1, &cpu_cache_nlines },
	{ "cache-line-size",		1, &cpu_cache_linesize },
	{ "icache-line-size",		1, &cpu_icache_linesize },
	{ "icache-nlines",		1, &cpu_icache_nlines },
	{ "icache-associativity",	1, &cpu_icache_assoc },
	{ "dcache-line-size",		1, &cpu_dcache_linesize },
	{ "dcache-nlines",		1, &cpu_dcache_nlines },
	{ "dcache-associativity",	1, &cpu_dcache_assoc },
	{ "ecache-line-size",		1, &cpu_ecache_linesize },
	{ "ecache-nlines",		1, &cpu_ecache_nlines },
	{ "ecache-associativity",	1, &cpu_ecache_assoc },
	{ "ecache-parity?",		0, &cpu_ecache_parity },
	{ "implementation",		1, &cpu_impl },
	{ "version",			1, &cpu_version },
	{ "context-table",		2, obpctx },
	{ "mailbox",			2, obp_mailbox },
};

static struct devdesc name_devs[] = {
	{ psmmc,	sizeof (psmmc),		mmc_props,	&mmc_props[3],		0 },
	{ psemmc,	sizeof (psemmc),	emmc_props,	&emmc_props[4],		0 },
	{ pspmmc,	sizeof (pspmmc),	pmmc_props,	&pmmc_props[4],		0 },
	{ psiommu,	sizeof (psiommu),	iommu_props,	&iommu_props[2],	&mach_info.mi_niommu },
};

static struct devdesc type_devs[] = {
	{ pscpu,	sizeof (pscpu),		cpu_props,	&cpu_props[29],		0 },
	{ psproc,	sizeof (psproc),	cpu_props,	&cpu_props[29],		0 },
};

void
fill_machinfo()
{
	register struct machinfo *mip = &mach_info;
	int node;
	u_int i;

	mip->mi_name = sysname;
	mip->mi_type = 0x71;
	mmc_info.mc_name = mcname;
	mcname[0] = 0;
	mmc_info.mc_type = -1;
	for (i = 0; i < 4; i++)
		mod_info[i].mi_name = modname[i];
	node = prom_nextnode(0);
	FSI_ZERO(sysname, sizeof (sysname));
	prom_getprop(node, psname, mip->mi_name);
	fill_node(node);
}

void
fill_hostidinfo()
{
	struct idprom id;

	prom_getidprom((caddr_t)&id, sizeof (id));
	if (id.id_format == 1)
		hostid = (id.id_machine << 24) | id.id_serial;
	else
		hostid = 0;
}

void
fill_node(int node)
{
	int child;
	char buf[40];
	register struct devdesc *dd;

	for (child = prom_childnode(node); child; child = prom_nextnode(child))
		fill_node(child);
	FSI_ZERO(buf, sizeof (buf));
	if (prom_getprop(node, psname, buf) == -1)
		return;
	for (dd = name_devs; dd < &name_devs[4]; dd++)
		if (strncmp(dd->dd_name, buf, dd->dd_len) == 0) {
			fill_nodeinfo(node, dd);
			return;
		}
	FSI_ZERO(buf, sizeof (buf));
	if (prom_getprop(node, psdevtype, buf) == -1)
		return;
	for (dd = type_devs; dd < &type_devs[2]; dd++)
		if (strncmp(dd->dd_name, buf, dd->dd_len) == 0) {
			fill_modinfo(node, dd);
			return;
		}
}

void
fill_nodeinfo(int node, struct devdesc *dd)
{
	register struct propdesc *pd;

	if (dd->dd_count)
		(*dd->dd_count)++;
	for (pd = dd->dd_start; pd < dd->dd_end; pd++) {
		switch (pd->pd_type) {
		case 1:
			prom_getprop(node, pd->pd_name, (caddr_t)pd->pd_dst);
			break;
		case 2:
			prom_getprop(node, pd->pd_name, (caddr_t)pd->pd_dst);
			break;
		case 0:
			if (prom_getproplen(node, pd->pd_name) == -1)
				*pd->pd_dst = 0;
			else
				*pd->pd_dst = 1;
			break;
		}
	}
}

void
fill_modinfo(int node, struct devdesc *dd)
{
	register struct modinfo *mi;
	char buf[40];
	int t;

	mi = &mod_info[mach_info.mi_nmods++];
	FSI_ZERO(buf, sizeof (buf));
	if (prom_getprop(node, psname, buf) == -1)
		return;
	strcpy(mi->mi_name, buf);
	fill_nodeinfo(node, dd);
	mi->mi_sparcversion = cpu_sparcversion;
	mi->mi_mid = cpu_mid;
	mi->mi_bcopy = cpu_bcopy;
	mi->mi_bfill = cpu_bfill;
	mi->mi_nmmus = cpu_nmmus;
	mi->mi_mmu_splitid = cpu_mmu_splitid;
	mi->mi_mmu_nctx = cpu_mmu_nctx;
	mi->mi_ncaches = cpu_ncaches;
	mi->mi_cache_splitid = cpu_cache_splitid;
	mi->mi_cache_physical = cpu_cache_physical;
	mi->mi_cache_wthru = cpu_cache_wthru;
	mi->mi_coherent = cpu_cache_coherence;
	mi->mi_cache_assoc = cpu_cache_assoc;
	mi->mi_cache_nlines = cpu_cache_nlines;
	mi->mi_cache_linesize = cpu_cache_linesize;
	mi->mi_icache_linesize = cpu_icache_linesize;
	mi->mi_icache_nlines = cpu_icache_nlines;
	mi->mi_icache_assoc = cpu_icache_assoc;
	mi->mi_dcache_linesize = cpu_dcache_linesize;
	mi->mi_dcache_nlines = cpu_dcache_nlines;
	mi->mi_dcache_assoc = cpu_dcache_assoc;
	mi->mi_ecache_linesize = cpu_ecache_linesize;
	mi->mi_ecache_nlines = cpu_ecache_nlines;
	mi->mi_ecache_assoc = cpu_ecache_assoc;
	mi->mi_ecache_parity = cpu_ecache_parity;
	if (cpu_impl == 0) {
		t = getpsr() >> 24;
		if (t == 4)
			mi->mi_type = t;
		else if (cpu_ecache_nlines)
			mi->mi_type = 0x41;
		else
			mi->mi_type = 0x40;
	}
}

int	report_ce = 1;
int	efervalue = 0x101;

void
sun4m_memerr_init()
{
	if (wkdevs[1].wk_flags & WK_MAPPED) {
		if (report_ce)
			efervalue |= 3;
		else
			efervalue |= 1;
		*(u_int *)0xfefef000 |= efervalue;
	}
}

void
sun4m_ebe_handler()
{
}
