/*
 * fpu.c -- SPARC floating point context allocation, fork, trap dispatch,
 * disabled-unit and queue handling (OPENSTEP 4.2 SPARC kernel): text
 * [0xf0098ab0, 0xf0098e88), __data [0xf0113478, 0xf01134e3).
 *
 * Authored for this project (D024, D237; plans 1004 and 1005; D342,
 * D343): written from the original SPARC bytes; no reference text
 * defines these functions.  The declarations below are the head shared
 * with fillsysinfo.c, kept as probed.  The division into fillsysinfo.c
 * and fpu.c is the user choice (D343); the original file boundary is
 * not decided by the bytes.  The file name, structure, field and
 * variable names and the file place are provisional.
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

/* unreferenced here; counted in locore.s where that file names them */
int	fp_accrued_exceptions;
int	level1_spurious, level2_spurious, level3_spurious, level4_spurious,
	level5_spurious, level6_spurious, level7_spurious, level8_spurious,
	level9_spurious, level10_spurious, level11_spurious, level12_spurious,
	level13_spurious, level14_spurious, level15_spurious;
int	olvl1_spurious, olvl2_spurious, olvl3_spurious, olvl4_spurious,
	olvl5_spurious, olvl6_spurious, olvl7_spurious, olvl8_spurious,
	olvl9_spurious, olvl10_spurious, olvl11_spurious, olvl12_spurious,
	olvl13_spurious, olvl14_spurious, olvl15_spurious;
int	slvl1_spurious, slvl2_spurious, slvl3_spurious, slvl4_spurious,
	slvl5_spurious, slvl6_spurious, slvl7_spurious;
int	vlvl1_spurious, vlvl2_spurious, vlvl3_spurious, vlvl4_spurious,
	vlvl5_spurious, vlvl6_spurious, vlvl7_spurious;
int	xlvl1_spurious, xlvl2_spurious, xlvl3_spurious, xlvl4_spurious,
	xlvl5_spurious, xlvl6_spurious, xlvl7_spurious, xlvl8_spurious,
	xlvl9_spurious, xlvl10_spurious, xlvl11_spurious, xlvl12_spurious,
	xlvl13_spurious, xlvl14_spurious, xlvl15_spurious;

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

struct fpctx	*fp_ctxp = 0;

struct fpctx *
fpu_ctxalloc()
{
	register struct fpctx *fp;

	if ((fp = (struct fpctx *)kalloc(sizeof (struct fpctx))) == 0)
		panic("Can't allocate FPU context structure!");
	fp->fp_fsr = 0;
	fp->fp_regs[0] = -1;
	fp->fp_regs[1] = -1;
	fp->fp_regs[2] = -1;
	fp->fp_regs[3] = -1;
	fp->fp_regs[4] = -1;
	fp->fp_regs[5] = -1;
	fp->fp_regs[6] = -1;
	fp->fp_regs[7] = -1;
	fp->fp_regs[8] = -1;
	fp->fp_regs[9] = -1;
	fp->fp_regs[10] = -1;
	fp->fp_regs[11] = -1;
	fp->fp_regs[12] = -1;
	fp->fp_regs[13] = -1;
	fp->fp_regs[14] = -1;
	fp->fp_regs[15] = -1;
	fp->fp_regs[16] = -1;
	fp->fp_regs[17] = -1;
	fp->fp_regs[18] = -1;
	fp->fp_regs[19] = -1;
	fp->fp_regs[20] = -1;
	fp->fp_regs[21] = -1;
	fp->fp_regs[22] = -1;
	fp->fp_regs[23] = -1;
	fp->fp_regs[24] = -1;
	fp->fp_regs[25] = -1;
	fp->fp_regs[26] = -1;
	fp->fp_regs[27] = -1;
	fp->fp_regs[28] = -1;
	fp->fp_regs[29] = -1;
	fp->fp_regs[30] = -1;
	fp->fp_regs[31] = -1;
	return (fp);
}

void
fpu_ctxfree(struct fsi_pcb *pcb)
{
	if (pcb->pcb_fpctx) {
		if (fp_ctxp == pcb->pcb_fpctx)
			fp_ctxp = 0;
		kfree((caddr_t)pcb->pcb_fpctx, sizeof (struct fpctx));
		pcb->pcb_fpctx = 0;
	}
}

void
fpu_fork_context(struct fsi_pcb *ppcb, struct fsi_pcb *cpcb)
{
	register struct fsi_regs *rp = &current_thread()->pcb->pcb_regs;

	if (ppcb->pcb_fpctx == 0)
		return;
	if (fpu_exists && (rp->r_psr & PSR_EF))
		fp_dumpregs(ppcb->pcb_fpctx);
	cpcb->pcb_fpctx = fpu_ctxalloc();
	bcopy((caddr_t)ppcb->pcb_fpctx, (caddr_t)cpcb->pcb_fpctx, sizeof (struct fpctx));
	fp_ctxp = 0;
	rp->r_psr &= ~PSR_EF;
}

void
fp_traps(struct fsi_fpstate *fs, enum fsi_ftt ftt, struct fsi_regs *rp)
{
	struct fsi_regs *orp = fptraprp;

	if (orp) {
		rp = orp;
		fptraprp = 0;
	}
	switch (ftt) {
	case FTT_IEEE:
		trap(8, rp, fs->fs_pc, fs->fs_addr, 0);
		break;
	case FTT_FAULT:
		trap(9, rp, fs->fs_pc, beval, fs->fs_rw);
		break;
	case FTT_ALIGNMENT:
		trap(7, rp, fs->fs_pc, 0, 0);
		break;
	case FTT_UNIMPLEMENTED:
		trap(2, rp, fs->fs_pc, 0, 0);
		break;
	default:
		panic("fp_traps: bad ftt");
	}
	fptraprp = orp;
}

void
fp_is_disabled(struct fsi_regs *rp)
{
	register struct fpctx *fp;
	struct fsi_fpstate fs;
	int ftt;

	fp = current_thread()->pcb->pcb_fpctx;
	if (fp == 0) {
		fp = fpu_ctxalloc();
		current_thread()->pcb->pcb_fpctx = fp;
	}
	fp_ctxp = fp;
	if (fpu_exists) {
		if (rp->r_psr & PSR_EF)
			panic("fp_disabled: no FPU but EF bit set");
		else {
			rp->r_psr |= PSR_EF;
			fp_enable(fp);
		}
	} else {
		flush_user_windows_to_stack();
		ftt = fp_emulator(&fs, rp->r_pc, rp, rp->r_o[6], fp);
		if (ftt)
			fp_traps(&fs, ftt, rp);
	}
}

void
fp_runq(struct fsi_regs *rp)
{
	register struct fpctx *fp = current_thread()->pcb->pcb_fpctx;
	register struct fsi_fq *q;
	struct fsi_fpstate fs;
	register int ftt;
	register u_int i;

	q = fp->fp_q;
	while (fp->fp_qcnt != 0) {
		ftt = fpu_simulator(&fs, q->fq_addr, &fp->fp_fsr, q->fq_instr);
		if (ftt != 0) {
			if (fpu_exists)
				_fp_write_pfsr(&fp->fp_fsr);
			fp_traps(&fs, ftt, rp);
			break;
		}
		fp->fp_qcnt--;
		q++;
	}
	if (fpu_exists) {
		for (i = 0; i < 32; i++)
			_fp_read_pfreg(&fp->fp_regs[i], i);
		_fp_write_pfsr(&fp->fp_fsr);
	}
}
