/*
 * scsi_config.c -- SPARC (provisional file name).
 *
 * plan 978 (authored, D024/D237): written from the original OPENSTEP 4.2
 * SPARC kernel text [0xf00b805c, 0xf00b86a0) and its data
 * [0xf011f150, 0xf011f1b0).  The structure, field and static function
 * names are provisional (the original keeps no local names).
 */

#define MAX(a, b)	((a) > (b) ? (a) : (b))

struct map;

struct sc_tran {			/* provisional */
	int	t_level;		/* +0 */
	int	(*t_op[5])();		/* +4 */
	int	(*t_pktalloc)();	/* +24 */
};

struct sc_addr {			/* provisional */
	struct sc_tran	*a_tran;	/* +0 */
	unsigned short	a_target;	/* +4 */
	unsigned char	a_lun;		/* +6 */
	unsigned char	a_7;		/* +7 */
};

struct sc_driver {			/* provisional */
	int	(*d_0)();		/* +0 */
	int	(*d_probe)();		/* +4 */
	int	(*d_attach)();		/* +8 */
};

struct sc_cdriver;

struct sc_ctlr {			/* provisional, 56 bytes */
	struct sc_ctlr	*c_ctlr;	/* +0 */
	struct sc_ctlr	*c_next;	/* +4 */
	struct sc_ctlr	*c_devs;	/* +8 */
	char		*c_name;	/* +12 */
	int		c_16[3];	/* +16 */
	int		*c_intr;	/* +28 */
	struct sc_cdriver *c_driver;	/* +32 */
	int		c_36[2];	/* +36 */
	int		c_unit;		/* +44 */
	int		c_48[2];	/* +48 */
};

struct sc_dev {				/* provisional, 32 bytes */
	struct sc_dev	*d_next;	/* +0 */
	struct sc_addr	d_addr;		/* +4 */
	struct sc_ctlr	*d_dev;		/* +12 */
	char		*d_inq;		/* +16 */
	int		d_20[2];	/* +20 */
	unsigned char	d_present;	/* +28 */
};

struct sc_conf {			/* provisional, 24 bytes */
	struct sc_cdriver *s_cdriver;	/* +0 */
	struct sc_driver *s_driver;	/* +4 */
	char		*s_name;	/* +8 */
	char		*s_cname;	/* +12 */
	char		s_cunit;	/* +16 */
	char		s_target;	/* +17 */
	char		s_lun;		/* +18 */
	char		s_unit;		/* +19 */
	unsigned char	s_bus;		/* +20 */
};

struct sc_pkt {				/* provisional */
	int		p_0[7];		/* +0 */
	unsigned char	*p_scbp;	/* +28 */
	int		p_32;		/* +32 */
	int		p_resid;	/* +36 */
	unsigned char	p_reason;	/* +40 */
	unsigned char	p_state;	/* +41 */
};

struct sc_buf {				/* provisional, 68 bytes */
	int		b_flags;	/* +0 */
	int		b_4[4];		/* +4 */
	int		b_bcount;	/* +20 */
	int		b_24[2];	/* +24 */
	char		*b_addr;	/* +32 */
	int		b_36[8];	/* +36 */
};

int	scsi_ncmds_per_dev = 3;
int	scsi_reset_delay = 2000000;
int	scsi_options = 0x78;

struct sc_tran	*scsa_Transport;
int		scsi_ncmds;
int		scsi_spl;
struct sc_tran	*scsibuscookies[16];
struct sc_ctlr	*scsibusctlrs[16];

extern int		nscsi_devices;
extern struct sc_dev	*sd_root;
extern struct map	*iopbmap;
extern struct sc_conf	scsi_conf[];

extern int	splr(), spln(), strcmp(), printf(), scsi_rinit();
extern char	*kalloc();
extern int	kfree(), blkclr(), scsi_addcmds(), scsi_std_pktalloc();
extern long	rmalloc();
extern int	rmfree(), scsi_dmaget(), scsi_poll(), makecom_g0(), scsi_resfree();
extern struct sc_pkt *scsi_pktalloc(), *scsi_resalloc();

static int	scsi_make_device();

int
scsi_add_device(ap, driver, name, unit)
	struct sc_addr *ap;
	struct sc_driver *driver;
	char *name;
	int unit;
{
	int i, s;

	for (i = 0; i < 16; i++)
		if (ap->a_tran == scsibuscookies[i])
			break;
	if (i == 16)
		return (0);
	s = splr(scsi_spl);
	i = scsi_make_device(scsibuscookies[i], scsibusctlrs[i], driver, name, unit,
	    ap->a_target, ap->a_lun);
	spln(s);
	return (i);
}

void
scsa_config(tran)
	struct sc_tran *tran;
{
	scsa_Transport = tran;
}

void
scsi_config(tran, ctlr)
	struct sc_tran *tran;
	struct sc_ctlr *ctlr;
{
	struct sc_conf *cp;
	unsigned char bus;

	scsi_spl = MAX(scsi_spl, tran->t_level);
	scsi_rinit();
	for (cp = scsi_conf; cp->s_cdriver; cp++) {
		if (cp->s_cdriver != ctlr->c_driver)
			continue;
		if (strcmp(ctlr->c_name, cp->s_cname))
			continue;
		if (ctlr->c_unit != cp->s_cunit)
			continue;
		bus = cp->s_bus;
		if (bus > 15 || (scsibuscookies[bus] && scsibuscookies[bus] != tran)) {
			printf("%s%d: illegal SCSI bus\n", ctlr->c_name, ctlr->c_unit);
			return;
		}
		scsibuscookies[bus] = tran;
		scsibusctlrs[bus] = ctlr;
		if (scsi_make_device(tran, ctlr, cp->s_driver, cp->s_name, cp->s_unit,
		    cp->s_target, cp->s_lun))
			nscsi_devices++;
	}
}

static int
scsi_make_device(tran, ctlr, driver, name, unit, target, lun)
	struct sc_tran *tran;
	struct sc_ctlr *ctlr;
	struct sc_driver *driver;
	char *name;
	int unit, target, lun;
{
	struct sc_dev *devp, *dp;

	if (scsi_options & 2)
		printf("make device %s%d\n", name, unit);
	devp = (struct sc_dev *)kalloc(sizeof (struct sc_dev));
	if (devp == 0)
		return (0);
	blkclr((char *)devp, sizeof (struct sc_dev));
	devp->d_addr.a_tran = tran;
	devp->d_addr.a_target = target;
	devp->d_addr.a_lun = lun;
	if ((devp->d_dev = (struct sc_ctlr *)kalloc(sizeof (struct sc_ctlr))) == 0) {
		kfree((char *)devp, sizeof (struct sc_dev));
		return (0);
	}
	blkclr((char *)devp->d_dev, sizeof (struct sc_ctlr));
	devp->d_dev->c_intr = (int *)kalloc(8);
	if (devp->d_dev->c_intr == 0) {
		kfree((char *)devp->d_dev, sizeof (struct sc_ctlr));
		kfree((char *)devp, sizeof (struct sc_dev));
		return (0);
	}
	blkclr((char *)devp->d_dev->c_intr, 8);
	devp->d_dev->c_ctlr = ctlr;
	if (ctlr->c_devs)
		devp->d_dev->c_next = ctlr->c_devs;
	ctlr->c_devs = devp->d_dev;
	devp->d_dev->c_name = name;
	devp->d_dev->c_unit = unit;
	*devp->d_dev->c_intr = (tran->t_level >> 8) & 0xf;
	if ((*driver->d_probe)(devp) < 0) {
		ctlr->c_devs = devp->d_dev->c_next;
		kfree((char *)devp->d_dev->c_intr, 8);
		kfree((char *)devp->d_dev, sizeof (struct sc_ctlr));
		kfree((char *)devp, sizeof (struct sc_dev));
		return (0);
	}
	if (devp->d_present) {
		printf("%s%d at %s%d target %d lun %d\n", name, unit, ctlr->c_name,
		    ctlr->c_unit, target, lun);
		(*driver->d_attach)(devp);
	}
	if ((dp = sd_root) != 0) {
		while (dp->d_next)
			dp = dp->d_next;
		dp->d_next = devp;
	} else
		sd_root = devp;
	if (tran->t_pktalloc == scsi_std_pktalloc &&
	    (nscsi_devices + 1) * scsi_ncmds_per_dev > scsi_ncmds)
		scsi_addcmds(scsi_ncmds_per_dev);
	return (1);
}

int
scsi_slave(devp, canwait)
	struct sc_dev *devp;
	int canwait;
{
	struct sc_pkt *pkt = 0, *rqpkt = 0;
	char *sense = 0;
	struct sc_buf lbuf;
	char rval = 3;

	canwait = (canwait != 0);
	if (devp->d_inq == 0) {
		devp->d_inq = (char *)rmalloc(iopbmap, 36);
		if (devp->d_inq == 0)
			goto out;
	}
	pkt = scsi_pktalloc(&devp->d_addr, 6, 1, canwait);
	if (pkt == 0)
		goto out;
	makecom_g0(pkt, devp, 9, 0, 0, 0);
	if (scsi_poll(pkt) < 0) {
		if (pkt->p_reason == 1)
			rval = 2;
		else
			rval = 4;
		goto out;
	}
	if ((sense = (char *)rmalloc(iopbmap, 20)) == 0)
		goto out;
	blkclr((char *)&lbuf, sizeof (lbuf));
	lbuf.b_addr = sense;
	lbuf.b_bcount = 20;
	lbuf.b_flags = 1;
	rqpkt = scsi_resalloc(&devp->d_addr, 6, 1, &lbuf, canwait);
	if (rqpkt == 0)
		goto out;
	makecom_g0(rqpkt, devp, 9, 3, 0, 20);
	if (*pkt->p_scbp & 2) {
		if (scsi_poll(rqpkt) < 0) {
			rval = 4;
			goto out;
		}
	}
	blkclr((char *)&lbuf, sizeof (lbuf));
	lbuf.b_addr = devp->d_inq;
	lbuf.b_bcount = 36;
	lbuf.b_flags = 1;
	if (scsi_dmaget(pkt, &lbuf, canwait) == 0)
		goto out;
	blkclr(devp->d_inq, 36);
	makecom_g0(pkt, devp, 9, 0x12, 0, 36);
	if (scsi_poll(pkt) < 0) {
		rval = 4;
		goto out;
	}
	if (*pkt->p_scbp & 2)
		scsi_poll(rqpkt);
	if (!(pkt->p_state & 8) || (unsigned)(36 - pkt->p_resid) <= 3)
		rval = 1;
	else
		rval = 0;
out:
	if (rqpkt)
		scsi_resfree(rqpkt);
	if (pkt)
		scsi_resfree(pkt);
	if (sense)
		rmfree(iopbmap, 20, sense);
	return (rval);
}
