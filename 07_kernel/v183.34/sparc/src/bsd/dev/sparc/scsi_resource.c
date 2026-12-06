/*
 * scsi_resource.c -- SPARC (provisional file name).
 *
 * plan 980 (authored, D024/D237): written from the original OPENSTEP 4.2
 * SPARC kernel text [0xf00b872c, 0xf00b8f08), its data
 * [0xf011f1d8, 0xf011f4e8) and its bss [0xf013179c, 0xf0131808).  The
 * structure, field, static function and static variable names are
 * provisional (the original keeps no local names).
 */

typedef unsigned char	u_char;
typedef unsigned short	u_short;
typedef unsigned int	u_int;
typedef unsigned long	u_long;

#define ctob(x)		((x) << 12)
#define SLEEP_FUNC	((int (*)())1)
#define B_READ		0x1

#define PF_DMAVALID	0x01		/* provisional */
#define PF_DMAWRITE	0x02
#define PF_DVMA		0x04
#define PF_CDBALLOC	0x40
#define PF_SCBALLOC	0x80

struct map;

struct sc_buf {				/* provisional */
	int		b_flags;	/* +0 */
	int		b_4[4];		/* +4 */
	int		b_bcount;	/* +20 */
	int		b_24[2];	/* +24 */
	char		*b_addr;	/* +32 */
};

struct sc_tran;

struct sc_addr {			/* provisional */
	struct sc_tran	*a_tran;	/* +0 */
	unsigned short	a_target;	/* +4 */
	unsigned char	a_lun;		/* +6 */
	unsigned char	a_7;		/* +7 */
};

struct sc_pkt {				/* provisional, 112 bytes */
	struct sc_pkt	*p_next;	/* +0 */
	struct sc_addr	p_addr;		/* +4 */
	int		p_12[4];	/* +12 */
	u_char		*p_scbp;	/* +28 */
	u_char		*p_cdbp;	/* +32 */
	int		p_36[4];	/* +36 */
	u_long		p_dmaaddr;	/* +52 */
	int		p_56;		/* +56 */
	u_long		p_dmacookie;	/* +60 */
	u_long		p_dmacount;	/* +64 */
	int		p_68[6];	/* +68 */
	u_short		p_flags;	/* +92 */
	u_char		p_94;		/* +94 */
	u_char		p_scblen;	/* +95 */
	u_char		p_scb[3];	/* +96 */
	u_char		p_cdblen;	/* +99 */
	u_char		p_cdb[12];	/* +100 */
};

struct sc_tran {			/* provisional */
	int		t_0[6];		/* +0 */
	struct sc_pkt	*(*t_pktalloc)();	/* +24 */
	int		(*t_dmaget)();	/* +28 */
	void		(*t_pktfree)();	/* +32 */
	void		(*t_dmafree)();	/* +36 */
};

struct sc_cbq {				/* provisional, 52 bytes */
	u_int		q_count;	/* +0 */
	int		q_in;		/* +4 */
	int		q_out;		/* +8 */
	int		q_total;	/* +12 */
	int		q_busy;		/* +16 */
	int		(*q_func[8])();	/* +20 */
};

char	*sense_keys[] = {
	"No Additional Sense",
	"Soft Error",
	"Not Ready",
	"Media Error",
	"Hardware Error",
	"Illegal Request",
	"Unit Attention",
	"Write Protected",
	"Blank Check",
	"Vendor Unique",
	"Copy Aborted",
	"Aborted Command",
	"Equal Error",
	"Volume Overflow",
	"Miscompare Error",
	"Reserved",
	"fatal",
	"timeout",
	"EOF",
	"EOT",
	"length error",
	"BOT",
	"wrong tape media",
	0
};

char	*state_bits = "\020\005STS\004XFER\003CMD\002SEL\001ARB";

char	*scsi_capstrings[] = {
	"dma_max",
	"msg_out",
	"disconnect",
	"synchronous",
	"wide_xfer",
	"parity",
	"initiator-id",
	"untagged-qing",
	"tagged-qing",
	0
};

static struct sc_pkt	*scsi_pkt_freelist;
static struct sc_cbq	scsi_pkt_cbq;
static struct sc_cbq	scsi_dma_cbq;

extern int		scsi_spl, scsi_ncmds, scsi_ncmds_per_dev, dvmasize;
extern struct map	*dvmamap;
extern char		DVMA[];			/* absolute 0xfff00000 in the original */

extern int	splr(), spln(), servicing_interrupt(), sleep(), wakeup();
extern int	blkclr(), panic(), mb_mapalloc(), mb_mapfree();
extern char	*kalloc();

void		scsi_addcmds();
static int	scsi_dma_callback();
static void	scsi_cbq_add();
static int	(*scsi_cbq_remove())();

struct sc_pkt *
scsi_resalloc(ap, cmdlen, statuslen, bp, callback)
	struct sc_addr *ap;
	int cmdlen, statuslen;
	struct sc_buf *bp;
	int (*callback)();
{
	struct sc_tran *tran = ap->a_tran;
	struct sc_pkt *pkt;

	pkt = (*tran->t_pktalloc)(ap, cmdlen, statuslen, callback);
	if (pkt == 0) {
		if (callback == SLEEP_FUNC)
			panic("scsi_resalloc: No packet after sleep");
	} else if (bp) {
		if ((*tran->t_dmaget)(pkt, bp, callback) == 0) {
			if (callback == SLEEP_FUNC)
				panic("scsi_resalloc: No dma after sleep");
			(*tran->t_pktfree)(pkt);
			pkt = 0;
		}
	}
	return (pkt);
}

struct sc_pkt *
scsi_pktalloc(ap, cmdlen, statuslen, callback)
	struct sc_addr *ap;
	int cmdlen, statuslen;
	int (*callback)();
{
	return ((*ap->a_tran->t_pktalloc)(ap, cmdlen, statuslen, callback));
}

int
scsi_dmaget(pkt, bp, callback)
	struct sc_pkt *pkt;
	struct sc_buf *bp;
	int (*callback)();
{
	if (bp == 0)
		return (0);
	return ((*pkt->p_addr.a_tran->t_dmaget)(pkt, bp, callback));
}

void
scsi_dmafree(pkt)
	struct sc_pkt *pkt;
{
	(*pkt->p_addr.a_tran->t_dmafree)(pkt);
}

void
scsi_resfree(pkt)
	struct sc_pkt *pkt;
{
	struct sc_tran *tran = pkt->p_addr.a_tran;

	(*tran->t_dmafree)(pkt);
	(*tran->t_pktfree)(pkt);
}

static int	scsi_pkt_wanted = 0;

void
scsi_rinit()
{
	if (scsi_pkt_freelist == 0) {
		scsi_addcmds(scsi_ncmds_per_dev * 2);
		if (scsi_pkt_freelist == 0)
			panic("No space for scsi command structures");
		scsi_dma_cbq.q_out = 7;
		scsi_pkt_cbq.q_out = 7;
		scsi_dma_cbq.q_busy = 0;
		scsi_pkt_cbq.q_busy = 0;
	}
}

void
scsi_addcmds(n)
	int n;
{
	struct sc_pkt *p;
	int i, s, size;

	size = n * sizeof (struct sc_pkt);
	if ((p = (struct sc_pkt *)kalloc(size)) == 0)
		return;
	blkclr((char *)p, size);
	scsi_ncmds += n;
	s = splr(scsi_spl);
	for (i = 0; i < n - 1; i++)
		p[i].p_next = &p[i + 1];
	p[n - 1].p_next = scsi_pkt_freelist;
	scsi_pkt_freelist = p;
	spln(s);
}

struct sc_pkt *
scsi_std_pktalloc(ap, cmdlen, statuslen, callback)
	struct sc_addr *ap;
	int cmdlen, statuslen;
	int (*callback)();
{
	struct sc_pkt *pkt;
	u_char *scbp = 0, *cdbp = 0;
	int s;

	s = splr(scsi_spl);
	pkt = scsi_pkt_freelist;
	for (;;) {
		if (pkt == 0) {
			if (callback == SLEEP_FUNC) {
				if (servicing_interrupt())
					panic("scsi_std_pktalloc");
				scsi_pkt_wanted++;
				sleep((char *)&scsi_pkt_freelist, 20);
				pkt = scsi_pkt_freelist;
				continue;
			}
			if (callback)
				scsi_cbq_add(&scsi_pkt_cbq, callback);
			break;
		}
		if (cmdlen > 12) {
			if ((cdbp = (u_char *)kalloc(cmdlen)) == 0) {
				pkt = 0;
				continue;
			}
			blkclr((char *)cdbp, cmdlen);
		}
		if (statuslen > 3) {
			if ((scbp = (u_char *)kalloc(statuslen)) == 0) {
				pkt = 0;
				continue;
			}
			blkclr((char *)scbp, statuslen);
		}
		scsi_pkt_freelist = pkt->p_next;
		break;
	}
	spln(s);
	if (pkt) {
		blkclr((char *)pkt, sizeof (struct sc_pkt));
		if (cdbp) {
			pkt->p_cdbp = cdbp;
			pkt->p_flags |= PF_CDBALLOC;
		} else
			pkt->p_cdbp = pkt->p_cdb;
		if (scbp) {
			pkt->p_scbp = scbp;
			pkt->p_flags |= PF_SCBALLOC;
		} else
			pkt->p_scbp = pkt->p_scb;
		pkt->p_cdblen = cmdlen;
		pkt->p_scblen = statuslen;
		pkt->p_addr = *ap;
	}
	return (pkt);
}

void
scsi_std_pktfree(pkt)
	struct sc_pkt *pkt;
{
	int s;

	s = splr(scsi_spl);
	pkt->p_next = scsi_pkt_freelist;
	scsi_pkt_freelist = pkt;
	if (scsi_pkt_wanted) {
		scsi_pkt_wanted = 0;
		wakeup((char *)&scsi_pkt_freelist);
	}
	while (scsi_pkt_cbq.q_count) {
		if ((*scsi_cbq_remove(&scsi_pkt_cbq))() == 0)
			break;
	}
	spln(s);
}

struct sc_pkt *
scsi_std_dmaget(pkt, bp, callback)
	struct sc_pkt *pkt;
	struct sc_buf *bp;
	int (*callback)();
{
	u_long addr;
	int s;

	pkt->p_flags &= ~(PF_DMAVALID | PF_DMAWRITE | PF_DVMA);
	addr = (u_long)bp->b_addr;
	if (addr >= (u_long)DVMA && addr < (u_long)DVMA + ctob(dvmasize) &&
	    addr + bp->b_bcount >= (u_long)DVMA && addr + bp->b_bcount - 1 < (u_long)DVMA + ctob(dvmasize)) {
		pkt->p_dmacookie = addr - (u_long)DVMA;
		pkt->p_flags |= PF_DVMA;
		goto done;
	}
	if (callback == SLEEP_FUNC) {
		pkt->p_dmacookie = mb_mapalloc(dvmamap, bp, 64, 0, 0);
		goto done;
	}
	s = splr(scsi_spl);
	if (scsi_dma_cbq.q_busy || scsi_dma_cbq.q_count == 0) {
		pkt->p_dmacookie = mb_mapalloc(dvmamap, bp, 65, callback ? scsi_dma_callback : 0, 0);
		if (pkt->p_dmacookie == 0) {
			if (callback)
				scsi_cbq_add(&scsi_dma_cbq, callback);
			spln(s);
			return (0);
		}
	} else {
		if (callback)
			scsi_cbq_add(&scsi_dma_cbq, callback);
		spln(s);
		return (0);
	}
	spln(s);
done:
	pkt->p_dmacount = bp->b_bcount;
	if ((bp->b_flags & B_READ) == 0)
		pkt->p_flags |= PF_DMAWRITE;
	pkt->p_flags |= PF_DMAVALID;
	return (pkt);
}

static int
scsi_dma_callback()
{
	u_int n;
	int s;

	s = splr(scsi_spl);
	scsi_dma_cbq.q_busy = 1;
	while (scsi_dma_cbq.q_count) {
		n = scsi_dma_cbq.q_count;
		if ((*scsi_cbq_remove(&scsi_dma_cbq))() == 0 && n <= scsi_dma_cbq.q_count) {
			scsi_dma_cbq.q_busy = 0;
			spln(s);
			return (-1);
		}
	}
	scsi_dma_cbq.q_busy = 0;
	spln(s);
	return (0);
}

void
scsi_std_dmafree(apkt)
	struct sc_pkt *apkt;
{
	struct sc_pkt *pkt = apkt;

	if (pkt->p_flags & PF_DMAVALID) {
		if ((pkt->p_flags & PF_DVMA) == 0)
			mb_mapfree(dvmamap, &pkt->p_dmacookie);
		pkt->p_dmacount = 0;
		pkt->p_dmacookie = 0;
		pkt->p_flags &= ~PF_DMAVALID;
	}
}

static void
scsi_cbq_add(q, func)
	struct sc_cbq *q;
	int (*func)();
{
	int i;

	for (i = 0; i < 8; i++)
		if (q->q_func[i] == func)
			return;
	q->q_total++;
	q->q_count++;
	q->q_func[q->q_in] = func;
	q->q_in = (q->q_in + 1) & 7;
}

static int
(*scsi_cbq_remove(q))()
	struct sc_cbq *q;
{
	int (*func)();

	q->q_count--;
	q->q_out = (q->q_out + 1) & 7;
	func = q->q_func[q->q_out];
	q->q_func[q->q_out] = 0;
	return (func);
}

int
scsi_chkdma(pkt, n)
	struct sc_pkt *pkt;
	u_long n;
{
	u_long a = pkt->p_dmaaddr, base = pkt->p_dmacookie, end;

	if (a < base)
		return (0);
	end = base + pkt->p_dmacount;
	if (a >= end)
		return (0);
	if (a + n >= end)
		return (end - a);
	return (n);
}
