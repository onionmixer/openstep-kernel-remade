/*
 * esp.c -- SPARC (provisional file name).
 *
 * plan 984 (authored, D024/D237): written from the original OPENSTEP 4.2
 * SPARC kernel text [0xf00b374c, 0xf00b805c) and its data
 * [0xf011e198, 0xf011f150).  The structure, field and static names are
 * provisional (the original keeps no local names).
 */

typedef unsigned char	u_char;
typedef unsigned short	u_short;
typedef unsigned int	u_int;

struct map;

struct dev_reg {			/* provisional */
	int	r_bustype;		/* +0 */
	int	r_addr;			/* +4 */
	int	r_size;			/* +8 */
};

struct dev_intr {			/* provisional */
	int	i_pri;			/* +0 */
};

struct dev_info {			/* provisional */
	struct dev_info	*d_parent;	/* +0 */
	int		d_4[2];		/* +4 */
	char		*d_name;	/* +12 */
	int		d_nreg;		/* +16 */
	struct dev_reg	*d_reg;		/* +20 */
	int		d_nintr;	/* +24 */
	struct dev_intr	*d_intr;	/* +28 */
	int		d_32[2];	/* +32 */
	int		d_nodeid;	/* +40 */
	int		d_unit;		/* +44 */
};

struct espreg {				/* provisional; one byte every 4 bytes */
	u_char	r_xcnt_lo, r_1[3];	/* +0 */
	u_char	r_xcnt_mid, r_5[3];	/* +4 */
	u_char	r_fifo, r_9[3];		/* +8 */
	u_char	r_cmd, r_13[3];		/* +12 */
	u_char	r_busid, r_17[3];	/* +16 */
	u_char	r_20, r_21[3];		/* +20 */
	u_char	r_sync_off, r_25[3];	/* +24 */
	u_char	r_sync_per, r_29[3];	/* +28 */
	u_char	r_conf1, r_33[3];	/* +32 */
	u_char	r_36, r_37[3];		/* +36 */
	u_char	r_40, r_41[3];		/* +40 */
	u_char	r_conf2, r_45[3];	/* +44 */
	u_char	r_conf3, r_49[3];	/* +48 */
	u_char	r_52, r_53[3];		/* +52 */
	u_char	r_xcnt_hi;		/* +56 */
};

struct dmaga {				/* provisional */
	u_int		g_csr;		/* +0 */
	u_int		g_addr;		/* +4 */
	u_int		g_count;	/* +8 */
};

struct esp_addr {			/* provisional */
	struct esp	*a_esp;		/* +0 */
	u_short		a_target;	/* +4 */
	u_char		a_lun;		/* +6 */
	u_char		a_7;		/* +7 */
};

struct esp_seg {			/* provisional, 12 bytes */
	int		s_addr;		/* +0 */
	int		s_len;		/* +4 */
	struct esp_seg	*s_next;	/* +8 */
};

struct esp_cmd {			/* provisional, 112 bytes */
	int		c_0;		/* +0 */
	struct esp_addr	c_addr;		/* +4 */
	int		c_12;		/* +12 */
	int		(*c_comp)();	/* +16 */
	int		c_flags;	/* +20 */
	int		c_24;		/* +24 */
	u_char		*c_scbp;	/* +28 */
	u_char		*c_cdb;		/* +32 */
	int		c_resid;	/* +36 */
	u_char		c_reason;	/* +40 */
	u_char		c_state;	/* +41 */
	u_char		c_42;		/* +42 */
	char		c_dkn;		/* +43 */
	u_char		*c_cdbp;	/* +44 */
	u_char		*c_scbcur;	/* +48 */
	u_int		c_curaddr;	/* +52 */
	u_int		c_savaddr;	/* +56 */
	int		c_60;		/* +60 */
	u_int		c_dmacount;	/* +64 */
	int		c_68;		/* +68 */
	struct esp_seg	c_seg;		/* +72 */
	struct esp_seg	*c_curseg;	/* +84 */
	int		c_88;		/* +88 */
	u_short		c_cflags;	/* +92 */
	char		c_94[2];	/* +94 */
	u_char		c_scbbuf[3];	/* +96 */
	u_char		c_cdblen;	/* +99 */
	u_char		c_cdbbuf[6];	/* +100 */
	u_char		c_106;		/* +106 */
	u_char		c_107;		/* +107 */
	u_char		c_msglen;	/* +108 */
	u_char		c_msg[3];	/* +109 */
};

struct esp_tran {			/* provisional, 40 bytes */
	int	t_spl;			/* +0 */
	int	(*t_start)();		/* +4 */
	int	(*t_reset)();		/* +8 */
	int	(*t_abort)();		/* +12 */
	int	(*t_getcap)();		/* +16 */
	int	(*t_setcap)();		/* +20 */
	int	(*t_pktalloc)();	/* +24 */
	int	(*t_dmaget)();		/* +28 */
	int	(*t_pktfree)();		/* +32 */
	int	(*t_dmafree)();		/* +36 */
};

struct esp {				/* provisional, 440 bytes */
	struct esp_tran	e_tran;		/* +0 */
	struct esp	*e_next;	/* +40 */
	struct dev_info	*e_dev;		/* +44 */
	u_char		e_48;		/* +48 */
	u_char		e_49;		/* +49 */
	u_char		e_conf1;	/* +50 */
	u_char		e_conf2;	/* +51 */
	u_char		e_conf3[8];	/* +52 */
	u_char		e_60;		/* +60 */
	u_char		e_ccf;		/* +61 */
	u_short		e_period;	/* +62 */
	u_char		e_64;		/* +64 */
	u_char		e_65;		/* +65 */
	u_char		e_66;		/* +66 */
	u_char		e_stat;		/* +67 */
	u_char		e_intr;		/* +68 */
	u_char		e_step;		/* +69 */
	u_char		e_70;		/* +70 */
	char		e_71;		/* +71 */
	int		e_72;		/* +72 */
	u_char		e_msgout[6];	/* +76 */
	u_char		e_82;		/* +82 */
	u_char		e_83;		/* +83 */
	u_char		e_84[8];	/* +84 */
	u_char		e_92;		/* +92 */
	u_char		e_93;		/* +93 */
	u_char		e_94[8];	/* +94 */
	u_char		e_102[8];	/* +102 */
	u_char		e_110[8];	/* +110 */
	u_char		e_118;		/* +118 */
	u_char		e_119;		/* +119 */
	u_char		e_120;		/* +120 */
	u_char		e_121;		/* +121 */
	u_char		e_122;		/* +122 */
	u_char		e_123;		/* +123 */
	u_char		e_burst;	/* +124 */
	char		e_125[3];	/* +125 */
	int		e_128;		/* +128 */
	u_int		e_ncmds;	/* +132 */
	u_int		e_ndisc;	/* +136 */
	int		e_140;		/* +140 */
	int		e_144;		/* +144 */
	int		e_148;		/* +148 */
	int		e_152;		/* +152 */
	struct espreg	*e_reg;		/* +156 */
	struct dmaga	*e_dma;		/* +160 */
	int		e_164;		/* +164 */
	u_int		e_168;		/* +168 */
	int		e_172;		/* +172 */
	short		e_176;		/* +176 */
	short		e_178;		/* +178 */
	int		e_spl;		/* +180 */
	struct esp_cmd	*e_slots[64];	/* +184 */
};

struct esp_devops {			/* provisional, 52 bytes */
	int	o_rev;			/* +0 */
	int	(*o_identify)();	/* +4 */
	int	(*o_attach)();		/* +8 */
	int	o_12[10];		/* +12 */
};

extern int strcmp(), printf(), getprop(), timeout(), splr(), spln();
extern int map_regs(), rmalloc(), ipltospl(), addintr(), adddma(), report_dev();
extern struct dmaga *dma_alloc();
extern char *kalloc();
extern void blkclr(), kfree(), dma_free(), bcopy();
extern int scsi_pollintr();
extern void esplog();
extern int esp_internal_reset(), scsi_config(), scsa_config();
extern int esp_poll(), esp_watch(), esp_reset_bus(), esp_dopoll(), esp_make_sdtr();
extern int esp_init_cmd(), esp_runpoll(), esp_makeproxy_cmd(), scsi_cookie();
extern void esp_printstate();
extern int esp_chip_disconnect(), us_spin(), panic();
extern int esp_finish_select(), esp_reconnect(), esp_reset_recovery(), esp_istart();
extern int esp_abort_curcmd(), esp_abort_allcmds(), esp_handle_selection();
extern int esp_handle_cmd_start(), esp_handle_cmd_done(), esp_handle_msg_out();
extern int esp_handle_msg_out_done(), esp_handle_msg_in(), esp_handle_more_msgin();
extern int esp_handle_msg_in_done(), esp_handle_clearing(), esp_handle_data();
extern int esp_handle_data_done(), esp_handle_c_cmplt();
extern int esp_sync_backoff(), scsi_chkdma(), esp_stat_int_print();
extern char *scsi_mname();
extern char *sprintf();
extern int strlen(), log(), scsi_reset_delay;
extern char *state_bits;
extern void eprintf();
int esp_hw_reset(), esp_dump_cmd(), esp_dump_datasegs();
char *esp_state_name();
extern int dvmasize;
extern int esp_twobyte_msg(), esp_multibyte_msg();
extern int scsi_std_pktalloc(), scsi_std_dmaget(), scsi_std_pktfree(), scsi_std_dmafree();
extern int hz, scsi_options;
extern struct dev_info *top_devinfo;
extern struct map *iopbmap;
extern char DVMA[];
extern char *scsi_capstrings[];
extern long dk_xfer[], dk_read[], dk_wds[];
extern int dk_busy;

#define DMA_DEVID(c)	(((c) & 0xf0000000) >> 28)
int esp_identify(), esp_attach(), esp_start(), esp_abort(), esp_reset();
int esp_commoncap(), esp_getcap(), esp_setcap(), esp_ustart(), esp_startcmd();
int esp_link_start(), esp_finish(), espsvc(), esp_phasemanage(), esp_handle_unknown();
int esp_nhardints, esp_nmultsvc;
int nscsi_devices;
struct sc_dev *sd_root;
int esp_handle_cmd_start(), esp_handle_cmd_done(), esp_handle_msg_out();
int esp_handle_msg_out_done(), esp_handle_clearing(), esp_handle_data();
int esp_handle_data_done(), esp_handle_c_cmplt(), esp_handle_msg_in();
int esp_handle_more_msgin(), esp_handle_msg_in_done(), esp_onebyte_msg();
int esp_twobyte_msg(), esp_multibyte_msg(), esp_finish_select(), esp_reconnect();
int esp_watchsubr(), esp_curcmd_timeout(), esp_disccmd_timeout();

int	esp_step567 = 0;
int	espconf = 0;
int	espconf2 = 0;
int	espconf3 = 0;
struct esp *esp_softc = 0;
char	*esp_stat_bits = "\020\010IPND\007GERR\006PERR\005XZERO\004XCMP\003MSG\002CD\001IO";
char	*esp_int_bits = "\020\010RST\007ILL\006DISC\005BUS\004FCMP\003RESEL\002SATN\001SEL";
char	*dmaga_bits = "\020\020ILACC\017TC\013RQPND\012EN\011IN\010RST\007DRAIN\006FLSH\005INTEN\002ERRPEND\001INTPND";
char	*msginperr = "SCSI bus MESSAGE IN phase parity error\n";
struct esp_devops esp_ops = { 1, esp_identify, esp_attach };

int	nesp;

int
esp_identify(name)
	char *name;
{
	if (strcmp(name, "esp") == 0 || strcmp(name, "SUNW,esp") == 0) {
		nesp++;
		return (1);
	}
	return (0);
}

static char	*prop_initiator_id = "initiator-id";
static char	*prop_scsi_initiator_id = "scsi-initiator-id";
static char	*prop_cfreq = "clock-frequency";
static char	*prop_burst_sizes = "burst-sizes";
static char	*prop_differential = "differential";

int
esp_attach(dev, a1, a2, a3, a4)
	struct dev_info *dev;
	int a1, a2, a3, a4;
{
	register struct esp *esp, *e;
	register struct espreg *regs;
	register struct dmaga *dma;
	register struct dev_info *d;
	register int i = 0;
	register int val, t;
	int unit = 0;
	u_char ccf;

	dev->d_unit = unit;
	if (unit >= nesp)
		return (-1);
	if (dev->d_nreg > 2)
		return (-1);
	if (dev->d_nintr == 0)
		return (-1);
	regs = (struct espreg *)map_regs(dev->d_reg->r_addr, dev->d_reg->r_size, dev->d_reg->r_bustype);
	if (regs == 0) {
		printf("esp%d: unable to map registers\n", unit);
		return (-1);
	}
	dma = dma_alloc(dev->d_reg->r_bustype, dev->d_reg->r_addr);
	if (dma == 0) {
		printf("esp%d: cannot find dma controller\n", unit);
		return (-1);
	}
	if ((dma->g_csr >> 28) == 4)
		dma->g_csr &= ~0x80;
	dma->g_csr &= ~0x100;
	esp = (struct esp *)kalloc(sizeof (struct esp));
	if (esp) {
		blkclr((char *)esp, sizeof (struct esp));
		esp->e_72 = rmalloc(iopbmap, 16);
	}
	if (esp == 0 || esp->e_72 == 0) {
		printf("esp%d: no space for %s\n", unit, esp->e_72 ? "cmd areas" : "data structures");
		if (esp)
			kfree((char *)esp, sizeof (struct esp));
		dma_free(dma);
		return (-1);
	}
	esp->e_48 = 0;
	esp->e_next = 0;
	if (esp_softc == 0) {
		esp_softc = esp;
		timeout(esp_watch, (char *)0, hz);
	} else {
		for (e = esp_softc; e->e_next; e = e->e_next)
			;
		e->e_next = esp;
	}

	for (d = dev; d; d = d->d_parent) {
		if ((val = getprop(d->d_nodeid, prop_cfreq, -1)) > 0)
			break;
		if (d == top_devinfo)
			break;
	}
	if (val > 5000000)
		ccf = (val + 4999999) / 5000000;
	else
		ccf = 0;
	if (ccf < 2 || ccf > 8) {
		esplog(esp, 3, "Bad clock frequency- setting 20mhz, asynchronous mode");
		esp->e_122 = 0xff;
		ccf = 4;
		val = 20000000;
	}
	esp->e_ccf = ccf;
	esp->e_period = 1000000000 / (val / 1000);
	t = esp->e_period * 7682;
	t = (int)(esp->e_ccf * (u_int)t) / 1000;
	esp->e_64 = (250000000U + t - 1) / t;

	esp->e_spl = ipltospl(dev->d_intr->i_pri);
	if (i < esp->e_spl)
		i = esp->e_spl;
	for (e = esp_softc; e; e = e->e_next)
		e->e_tran.t_spl = i;

	esp->e_tran.t_start = esp_start;
	esp->e_tran.t_abort = esp_abort;
	esp->e_tran.t_reset = esp_reset;
	esp->e_tran.t_getcap = esp_getcap;
	esp->e_tran.t_setcap = esp_setcap;
	esp->e_tran.t_pktalloc = scsi_std_pktalloc;
	esp->e_tran.t_dmaget = scsi_std_dmaget;
	esp->e_tran.t_pktfree = scsi_std_pktfree;
	esp->e_tran.t_dmafree = scsi_std_dmafree;
	esp->e_dev = dev;

	esp->e_conf1 = 7;
	for (d = dev; d; d = d->d_parent) {
		val = getprop(d->d_nodeid, prop_initiator_id, -1);
		if (val == -1)
			val = getprop(d->d_nodeid, prop_scsi_initiator_id, -1);
		if (val != 7 && val >= 0 && val <= 7) {
			esplog(esp, 6, "initiator SCSI Id now %d", val);
			esp->e_conf1 = val;
		}
		if (val > -1)
			break;
		if (d == top_devinfo)
			break;
	}
	if (scsi_options & 0x40)
		esp->e_conf1 |= 0x10;
	esp->e_reg = regs;
	esp->e_dma = dma;
	esp->e_conf1 |= (espconf & ~7) | 0x40;

	d = esp->e_dev;
	esp->e_burst = 0xff;
	do {
		if ((val = getprop(d->d_nodeid, prop_burst_sizes, -1)) != -1)
			esp->e_burst &= val;
		d = d->d_parent;
	} while (d != top_devinfo);
	val = esp->e_burst;
	if (val == 0xff || (val & 0x30) == 0)
		esp->e_burst = 0x1f;

	esp->e_172 = (int)DVMA;
	esp->e_178 = -1;
	esp->e_176 = -1;
	addintr(dev->d_intr->i_pri, esp_poll, dev->d_name, dev->d_unit, a3, a4);
	adddma(dev->d_intr->i_pri);
	report_dev(dev);

	regs->r_conf2 = 0xa;
	esp->e_118 = 45;
	if ((regs->r_conf2 & 0xf) == 0xa) {
		esp->e_conf2 = espconf2;
		regs->r_conf3 = 5;
		for (val = 0; val < 8; val++)
			esp->e_conf3[val] = espconf3;
		if (ccf > 5) {
			esp->e_conf2 |= 0x40;
			regs->r_conf2 = esp->e_conf2;
			esp->e_118 = 25;
			esp->e_49 = 5;
		} else {
			regs->r_conf2 = esp->e_conf2;
			esp->e_49 = 2;
		}
		regs->r_conf3 = espconf3;
	} else
		esp->e_49 = 0;
	if (getprop(dev->d_nodeid, prop_differential, -1) != -1)
		esp->e_60++;
	esp_internal_reset(esp, 0x1f);
	scsi_config(esp, dev);
	scsa_config(esp);
	return (0);
}

int
esp_start(sp)
	register struct esp_cmd *sp;
{
	register struct esp *esp = sp->c_addr.a_esp;
	register short slot = (sp->c_addr.a_target << 3) | sp->c_addr.a_lun;
	register int s;
	u_int rev, maxdma;

	if (sp->c_cflags & 1) {
		rev = esp->e_dma->g_csr >> 28;
		if (rev <= 9 || rev != 10)
			maxdma = 0x1000000;
		else
			maxdma = 0x40000000;
		if (sp->c_dmacount >= maxdma)
			return (-1);
	}
	s = splr(esp->e_tran.t_spl);
	if (esp->e_slots[slot]) {
		(void) spln(s);
		return (0);
	}
	esp->e_slots[slot] = sp;
	esp->e_ncmds++;
	esp_init_cmd(sp);
	if ((sp->c_flags & 1) == 0) {
		if (esp->e_128 == 0 && esp->e_65 == 0)
			esp_ustart(esp, slot);
	} else
		esp_runpoll(esp, slot);
	(void) spln(s);
	return (1);
}

int
esp_abort(ap, pkt)
	struct esp_addr *ap;
	register struct esp_cmd *pkt;
{
	register struct esp *esp = ap->a_esp;
	register short slot = (ap->a_target << 3) | ap->a_lun;
	register struct esp_cmd *sp;
	register int s, rval, wasdisc;
	struct esp_cmd proxy;

	s = splr(esp->e_tran.t_spl);
	if (esp->e_65 && esp->e_178 == slot) {
		(void) spln(s);
		return (0);
	}
	if (pkt == 0)
		pkt = esp->e_slots[slot];
	if (esp->e_slots[slot] == 0)
		pkt = 0;
	if (pkt && pkt == esp->e_slots[slot] && pkt->c_state == 0) {
		esp->e_slots[slot] = 0;
		pkt->c_reason = 5;
		esp->e_ncmds--;
		(*pkt->c_comp)(pkt);
		pkt = 0;
	}
	if (pkt == 0) {
		(void) spln(s);
		return (1);
	}
	esp->e_slots[slot] = 0;
	sp = pkt;
	if (sp->c_cflags & 0x10) {
		esp->e_ndisc--;
		wasdisc = 1;
	} else
		wasdisc = 0;
	esp->e_ncmds--;
	pkt = &proxy;
	esp_makeproxy_cmd(pkt, ap, 6);
	if (esp_start(pkt) == 1 && pkt->c_reason == 0 && pkt->c_107 == 1) {
		rval = 1;
		sp->c_reason = 5;
		(*sp->c_comp)(sp);
	} else {
		esp->e_ncmds++;
		if (wasdisc) {
			esp->e_ndisc++;
			sp->c_cflags |= 0x10;
		}
		esp->e_slots[slot] = sp;
		rval = 0;
	}
	if (esp->e_65 == 0)
		esp_ustart(esp, (slot + 1) & 0x3f);
	(void) spln(s);
	return (rval);
}

int
esp_reset(ap, level)
	struct esp_addr *ap;
	int level;
{
	register struct esp *esp = ap->a_esp;
	register int rval = 0, s;
	register short slot;
	struct esp_cmd proxy;

	s = splr(esp->e_tran.t_spl);
	if (level == 0) {
		esp_reset_bus(esp);
		esp->e_128++;
		if (esp_dopoll(esp, 180000000))
			esplog(esp, 3, "reset scsi bus failed");
		else
			rval = 1;
	} else {
		slot = (ap->a_target << 3) | ap->a_lun;
		if (esp->e_65 == 0 && esp->e_slots[slot] == 0 && esp->e_128 == 0) {
			esp_makeproxy_cmd(&proxy, ap, 12);
			if (esp_start(&proxy) == 1 && proxy.c_reason == 0 && proxy.c_107 == 1)
				rval = 1;
			else if (esp->e_slots[slot] == &proxy)
				esp->e_slots[slot] = 0;
		}
	}
	if (esp->e_65 == 0)
		esp_ustart(esp, 0);
	(void) spln(s);
	return (rval);
}

int
esp_commoncap(ap, cap, val, tgtonly, doset)
	struct esp_addr *ap;
	char *cap;
	int val, tgtonly, doset;
{
	register struct esp *esp = ap->a_esp;
	register int cidx, rval = 0;
	register int ntbit, tbit;
	u_int rev;

	ntbit = ~(1 << ap->a_target);
	tbit = 1 << ap->a_target;
	if (tgtonly < 0 || tgtonly > 1 || cap == 0)
		return (rval);
	for (cidx = 0; scsi_capstrings[cidx]; cidx++)
		if (strcmp(cap, scsi_capstrings[cidx]) == 0)
			break;
	if (scsi_capstrings[cidx] == 0)
		return (-1);
	if (doset && val >= 0 && val <= 1) {
		switch (cidx) {
		case 0:
		case 1:
		case 5:
		case 6:
			break;
		case 2:
			if ((scsi_options & 0x8) == 0)
				break;
			if (tgtonly) {
				if (val)
					esp->e_121 &= ntbit;
				else
					esp->e_121 |= tbit;
			} else
				esp->e_121 = val ? 0 : 0xff;
			rval = 1;
			break;
		case 3:
			if ((scsi_options & 0x20) == 0)
				break;
			if (tgtonly) {
				if (val)
					esp->e_122 &= ntbit;
				else
					esp->e_122 |= tbit;
				esp->e_120 &= ntbit;
			} else {
				if (val)
					esp->e_122 = 0;
				else
					esp->e_122 = 0xff;
				esp->e_120 = 0;
			}
			rval = 1;
			break;
		case 4:
		case 7:
		case 8:
		default:
			rval = -1;
			break;
		}
	} else if (doset == 0) {
		switch (cidx) {
		case 0:
			rev = esp->e_dma->g_csr >> 28;
			if (rev <= 9 || rev != 10)
				rval = 0x1000000;
			else
				rval = 0x40000000;
			break;
		case 1:
			rval = 1;
			break;
		case 2:
			if ((scsi_options & 0x8) == 0)
				break;
			if (tgtonly == 0 || (esp->e_121 & tbit) == 0)
				rval = 1;
			break;
		case 3:
			if ((scsi_options & 0x20) == 0)
				break;
			if (tgtonly == 0 || esp->e_94[ap->a_target])
				rval = 1;
			break;
		case 5:
			if (scsi_options & 0x40)
				rval = 1;
			break;
		case 6:
			rval = esp->e_conf1 & 7;
			break;
		default:
			rval = -1;
			break;
		}
	}
	return (rval);
}

int
esp_getcap(ap, cap, tgtonly)
	struct esp_addr *ap;
	char *cap;
	int tgtonly;
{
	return (esp_commoncap(ap, cap, 0, tgtonly, 0));
}

int
esp_setcap(ap, cap, val, tgtonly)
	struct esp_addr *ap;
	char *cap;
	int val, tgtonly;
{
	return (esp_commoncap(ap, cap, val, tgtonly, 1));
}

int
esp_ustart(esp, slot)
	register struct esp *esp;
	short slot;
{
	register struct esp_cmd *sp;
	register int dk;
	short found = 0, start;

	{
		short s = slot;
		if (slot == -1)
			s = 0;
		slot = s;
	}
	if (esp->e_ncmds <= esp->e_ndisc)
		return (0);
	start = slot;
	do {
		sp = esp->e_slots[slot];
		if (sp && (sp->c_cflags & 0x10) == 0)
			found++;
		else
			slot = (slot + 1) & 0x3f;
	} while (found == 0 && slot != start);
	if (found == 0)
		return (0);
	esp->e_178 = slot;
	if ((dk = sp->c_dkn) >= 0) {
		dk_xfer[dk]++;
		dk_busy |= 1 << dk;
		if ((sp->c_cflags & 0x2) == 0)
			dk_read[dk]++;
		dk_wds[dk] += sp->c_dmacount >> 6;
	}
	return (esp_startcmd(esp));
}

int
esp_startcmd(esp)
	register struct esp *esp;
{
	register u_char *cp = (u_char *)esp->e_72;
	register struct espreg *regs = esp->e_reg;
	register struct dmaga *dma = esp->e_dma;
	register struct esp_cmd *sp = esp->e_slots[esp->e_178];
	register u_char target;
	register int i, nbytes, cmd, state;
	register u_char tbit;
	u_int csr;

	if (dma->g_csr & 3)
		goto bad;
	esp->e_83 = 0;
	esp->e_70 = 0;
	target = sp->c_addr.a_target;
	tbit = 1 << target;
	nbytes = sp->c_cdblen;
	switch (nbytes) {
	case 6:
	case 10:
	case 12:
		break;
	default:
		nbytes = 0;
		break;
	}
	if ((esp->e_123 & tbit) == 0 || (esp->e_121 & tbit) || (sp->c_flags & 0x2) || (scsi_options & 0x8) == 0) {
		cmd = 0x41;
		state = 0x80;
	} else {
		*cp++ = 0xc0 | sp->c_addr.a_lun;
		if (sp->c_cflags & 0x100) {
			esp->e_83 = sp->c_msglen;
			for (i = 0; i < esp->e_83; i++)
				esp->e_msgout[i] = sp->c_msg[i];
			sp->c_107 = 0;
			cmd = 0x43;
			state = 0x60;
			nbytes = 0;
		} else if ((esp->e_120 & tbit) || (scsi_options & 0x20) == 0) {
			if (nbytes) {
				cmd = 0x42;
				state = 0x20;
			} else {
				cmd = 0x43;
				state = 0x40;
			}
		} else {
			if (esp->e_122 & tbit)
				esp_make_sdtr(esp, 0, 0);
			else
				esp_make_sdtr(esp, esp->e_118, 15);
			nbytes = 0;
			cmd = 0x43;
			state = 0x60;
			esp->e_120 |= 1 << target;
		}
	}
	for (i = 0; i < nbytes; i++)
		*cp++ = sp->c_cdbp[i];
	esp->e_168 = (int)cp - esp->e_72;
	regs->r_busid = target;
	regs->r_sync_off = esp->e_102[target] & 0x1f;
	regs->r_sync_per = esp->e_94[target] | esp->e_119;
	if (esp->e_49 == 3 || esp->e_49 == 4)
		regs->r_conf3 = esp->e_conf3[target];
	if ((scsi_options & 0x40) && (sp->c_flags & 0x8))
		regs->r_conf1 = esp->e_conf1 & ~0x10;
	if (esp->e_conf2 & 0x40) {
		regs->r_xcnt_lo = esp->e_168;
		regs->r_xcnt_mid = esp->e_168 >> 8;
		regs->r_xcnt_hi = esp->e_168 >> 16;
	} else {
		regs->r_xcnt_lo = esp->e_168;
		regs->r_xcnt_mid = esp->e_168 >> 8;
	}
	if (DMA_DEVID(dma->g_csr) == 4)
		dma->g_count = esp->e_168;
	esp->e_164 = (esp->e_72 - (int)DVMA) | esp->e_172;
	dma->g_addr = esp->e_164;
	csr = dma->g_csr;
	if (DMA_DEVID(csr) == 4)
		dma->g_csr = csr | ((csr & ~0x100) | 0x210);
	else
		dma->g_csr = (csr & ~0x100) | 0x210;
	if (dma->g_csr & 3)
		goto bad;
	regs->r_cmd = (u_char)cmd | 0x80;
	esp->e_66 = esp->e_65;
	esp->e_65 = state;
	return (1);
bad:
	esp->e_66 = esp->e_65;
	esp->e_65 = 0;
	esp->e_176 = esp->e_178;
	esp->e_178 = -1;
	esp->e_140++;
	esp_poll();
	return (0);
}






int
esp_link_start(esp)
	register struct esp *esp;
{
	esp->e_148++;
	if ((esp->e_stat & 7) != 2)
		esp->e_stat = esp->e_reg->r_busid & 0x7f;
	if ((esp->e_stat & 7) != 2) {
		esp_printstate(esp, "Linked command not in command phase");
		return (6);
	}
	esp->e_66 = esp->e_65;
	esp->e_65 = 1;
	return (2);
}

int
esp_finish(esp)
	register struct esp *esp;
{
	register struct esp_cmd *sp = esp->e_slots[esp->e_178];
	register short slot;
	register int linked = 0;
	register struct esp_seg *seg;
	register int total, rval;

	if (sp->c_dkn >= 0)
		dk_busy &= ~(1 << sp->c_dkn);
	esp->e_176 = esp->e_178;
	slot = esp->e_176;
	esp->e_178 = -1;
	esp->e_ncmds--;
	if (esp->e_84[0] == 10 || esp->e_84[0] == 11)
		linked = 1;
	if (sp->c_state & 0x10) {
		if ((*sp->c_scbp & 0x2) && esp->e_94[sp->c_addr.a_target])
			esp->e_120 &= ~(1 << sp->c_addr.a_target);
	}
	if (sp->c_state & 0x8) {
		seg = sp->c_seg.s_next;
		if (seg && seg->s_len)
			panic("esp_finish: more than one segment with data");
		total = 0;
		for (seg = &sp->c_seg; seg; seg = seg->s_next)
			total += seg->s_len;
		sp->c_resid = sp->c_dmacount - total;
	}
	esp->e_66 = esp->e_65;
	esp->e_65 = 0;
	esp->e_slots[slot] = 0;
	if (sp->c_flags & 0x1) {
		esp->e_128--;
		(*sp->c_comp)(sp);
		rval = -1;
	} else if (linked > 0) {
		esp->e_65 = 30;
		(*sp->c_comp)(sp);
		esp->e_65 = 0;
		if (esp->e_slots[slot] == 0) {
			esplog(esp, 3, "linked command not started by driver");
			rval = 8;
		} else {
			esp->e_178 = slot;
			rval = esp_link_start(esp);
		}
	} else {
		(*sp->c_comp)(sp);
		rval = 5;
	}
	return (rval);
}

int
esp_dopoll(esp, limit)
	register struct esp *esp;
	register int limit;
{
	register int i;

	if (limit == 0)
		limit = 180000000;
	for (i = 0; i < limit; i += 100) {
		if (esp_poll() == 0)
			us_spin(100);
		if (esp->e_65 == 0)
			break;
	}
	if (i >= limit && esp->e_65) {
		esp_printstate(esp, "polled command timeout");
		return (-1);
	}
	return (0);
}

int
esp_poll()
{
	register struct esp *esp;
	register int s, serviced;
	register int mask = 0;

	if (esp_softc == 0)
		return (0);
	do {
		serviced = 0;
		for (esp = esp_softc; esp; esp = esp->e_next) {
			if (esp->e_tran.t_start == 0)
				continue;
			s = splr(esp->e_tran.t_spl);
			if (s > esp->e_tran.t_spl || esp->e_128 || s == esp->e_spl) {
				if (esp->e_dma->g_csr & 3) {
					espsvc(esp);
					mask |= 1 << esp->e_48;
					serviced = 1;
				}
			}
			(void) spln(s);
		}
	} while (serviced == 1);
	if (mask) {
		if (mask & (mask - 1))
			esp_nmultsvc++;
		esp_nhardints++;
		mask = 1;
	}
	return (mask);
}

int
espsvc(esp)
	register struct esp *esp;
{
	int (*evec[10])() = {
		esp_finish_select, esp_reconnect, esp_phasemanage, esp_finish,
		esp_reset_recovery, esp_istart, esp_abort_curcmd, esp_abort_allcmds,
		esp_reset_bus, esp_handle_selection
	};
	register struct dmaga *dmar = esp->e_dma;
	register struct espreg *regs = esp->e_reg;
	register struct esp_cmd *sp;
	register u_char intr;
	register int action;

	if ((dmar->g_csr >> 28) == 8)
		dmar->g_csr &= ~0x10;
	esp->e_step = regs->r_sync_off & 7;
	esp->e_stat = regs->r_busid;
	esp->e_intr = intr = regs->r_20;
	if (esp->e_stat & 0x40) {
		esplog(esp, 3, "gross error in esp status (%x)", esp->e_stat);
		if (esp->e_178 == -1) {
			action = 7;
			goto run;
		}
		sp = esp->e_slots[esp->e_178];
		if (sp->c_reason == 0)
			sp->c_reason = 3;
	}
	if (esp->e_dma->g_csr & 0x2) {
		esplog(esp, 3, "Unrecoverable DMA error on dma");
		if (esp->e_178 != -1) {
			sp = esp->e_slots[esp->e_178];
			if (sp->c_reason == 0)
				sp->c_reason = 3;
			action = 8;
			goto run;
		}
	}
	if (esp->e_49 != 2)
		esp->e_stat &= 0x7f;
	if (intr & 0x80)
		action = 4;
	else if (intr & 0x40) {
		esp_printstate(esp, "ILLEGAL bit set");
		action = 6;
	} else if (intr & 0x3)
		action = 9;
	else if (intr & 0x4) {
		if (esp->e_65 & 0xe0)
			action = 0;
		else if (esp->e_65) {
			esp_printstate(esp, "illegal reselection");
			action = 8;
		} else
			action = 1;
	} else if (esp->e_65 & 0xe0)
		action = 0;
	else if (esp->e_65 & 0x1f)
		action = 2;
	else
		action = -1;
run:
	while (action != -1)
		action = (*evec[action])(esp);
	if ((dmar->g_csr >> 28) == 8)
		dmar->g_csr |= 0x10;
}

int
esp_phasemanage(esp)
	register struct esp *esp;
{
	int (*pvec[11])();
	register int action;

	pvec[0] = esp_handle_cmd_start;
	pvec[1] = esp_handle_cmd_done;
	pvec[2] = esp_handle_msg_out;
	pvec[3] = esp_handle_msg_out_done;
	pvec[4] = esp_handle_msg_in;
	pvec[5] = esp_handle_more_msgin;
	pvec[6] = esp_handle_msg_in_done;
	pvec[7] = esp_handle_clearing;
	pvec[8] = esp_handle_data;
	pvec[9] = esp_handle_data_done;
	pvec[10] = esp_handle_c_cmplt;
	do {
		if (esp->e_65 == 26)
			action = esp_handle_unknown(esp);
		else if (esp->e_65 == 0 || esp->e_65 > 11) {
			esplog(esp, 3, "lost state in phasemanage");
			action = 7;
		} else
			action = (*pvec[esp->e_65 - 1])(esp);
	} while (action == 2);
	return (action);
}

int
esp_handle_unknown(esp)
	register struct esp *esp;
{
	register int state;

	if (esp->e_intr & 0x20) {
		esp_chip_disconnect(esp);
		esp->e_slots[esp->e_178]->c_reason = 20;
		return (3);
	}
	switch (esp->e_stat & 7) {
	case 0:
	case 1:
		state = 9;
		break;
	case 6:
		state = 3;
		break;
	case 7:
		state = 5;
		break;
	case 3:
		esp->e_reg->r_cmd = 1;
		esp->e_reg->r_cmd = 0x11;
		esp->e_65 = 11;
		return (-1);
	case 2:
		state = 1;
		break;
	default:
		esp_printstate(esp, "Unknown bus phase");
		return (8);
	}
	esp->e_65 = state;
	return (2);
}




int
esp_handle_cmd_start(esp)
	register struct esp *esp;
{
	register struct esp_cmd *sp = esp->e_slots[esp->e_178];
	register struct espreg *regs = esp->e_reg;

	if ((u_int)(sp->c_cdbp - sp->c_cdb) > sp->c_cdblen) {
		sp->c_reason = 8;
		return (6);
	}
	regs->r_cmd = 1;
	if (esp->e_conf2 & 0x40) {
		regs->r_xcnt_lo = 1;
		regs->r_xcnt_mid = 0;
		regs->r_xcnt_hi = 0;
	} else {
		regs->r_xcnt_lo = 1;
		regs->r_xcnt_mid = 0;
	}
	regs->r_fifo = *sp->c_cdbp++;
	regs->r_cmd = 0x10;
	esp->e_66 = esp->e_65;
	esp->e_65 = 2;
	return (-1);
}

int
esp_handle_cmd_done(esp)
	register struct esp *esp;
{
	register struct esp_cmd *sp = esp->e_slots[esp->e_178];
	register u_char intr = esp->e_intr;

	esp->e_reg->r_cmd = 0;
	if ((intr & 0x10) == 0) {
		if ((intr & 0x20) == 0) {
			esp_printstate(esp, "cmd transmission error");
			return (6);
		}
	} else
		sp->c_state |= 4;
	esp->e_66 = esp->e_65;
	esp->e_65 = 26;
	return (2);
}

int
esp_handle_msg_out(esp)
	register struct esp *esp;
{
	register struct esp_cmd *sp = esp->e_slots[esp->e_178];
	register struct espreg *regs = esp->e_reg;
	register int i;

	if ((esp->e_stat & 7) != 6 && esp->e_66 == 4) {
		esplog(esp, 4, "Target %d refused message resend", sp->c_addr.a_target);
		sp->c_reason = 11;
		esp->e_66 = esp->e_65;
		esp->e_65 = 26;
		return (2);
	}
	regs->r_cmd = 1;
	if (esp->e_83 == 0) {
		esp->e_msgout[0] = 8;
		esp->e_83 = 1;
	}
	for (i = 0; i < esp->e_83; i++)
		regs->r_fifo = esp->e_msgout[i];
	regs->r_cmd = 0x10;
	esp->e_66 = esp->e_65;
	esp->e_65 = 4;
	return (-1);
}

int
esp_handle_msg_out_done(esp)
	register struct esp *esp;
{
	register struct esp_cmd *sp = esp->e_slots[esp->e_178];
	register struct espreg *regs = esp->e_reg;
	register u_char msgout = esp->e_msgout[0];
	register int target = sp->c_addr.a_target;
	register u_char phase;

	if (esp->e_intr == 0x20) {
		if (msgout == 12 || msgout == 6) {
			esp_chip_disconnect(esp);
			if (msgout == 12) {
				esp->e_94[target] = 0;
				esp->e_120 &= ~(1 << target);
			}
			sp->c_reason = 0;
			if (sp->c_cflags & 0x100)
				sp->c_107 = 1;
			return (3);
		}
	} else {
		phase = esp->e_stat & 7;
		regs->r_cmd = 0;
		if ((regs->r_sync_per & 0x1f) && (phase != 1 || esp->e_94[target] == 0))
			regs->r_cmd = 1;
		if ((esp->e_intr & 0x10) && phase == 6) {
			if (esp->e_83 > 1)
				regs->r_cmd = 26;
			esplog(esp, 3, "SCSI bus MESSAGE OUT phase parity error");
			sp->c_42 |= 4;
			esp->e_66 = esp->e_65;
			esp->e_65 = 3;
			return (2);
		}
		if (esp->e_83 == 5 && msgout == 1 && esp->e_msgout[2] == 1)
			esp->e_70++;
	}
	esp->e_82 = msgout;
	esp->e_83 = 0;
	esp->e_66 = esp->e_65;
	esp->e_65 = 26;
	return (2);
}

int
esp_handle_clearing(esp)
	register struct esp *esp;
{
	register struct esp_cmd *sp = esp->e_slots[esp->e_178];
	register u_char msgin = esp->e_84[0];
	register int rval;

	if (esp->e_intr != 0x20) {
		if (msgin != 10 && msgin != 11) {
			esplog(esp, 4, "Target %d didn't disconnect after sending %s",
			    sp->c_addr.a_target, scsi_mname(msgin));
			sp->c_reason = 3;
			return (6);
		}
		esp->e_82 = 0xff;
		esp->e_83 = 0;
		return (3);
	}
	esp_chip_disconnect(esp);
	rval = 3;
	if (msgin == 4) {
		sp->c_42 |= 1;
		sp->c_cflags |= 0x10;
		esp->e_144++;
		esp->e_ndisc++;
		rval = 5;
		esp->e_66 = esp->e_65;
		esp->e_65 = 0;
		esp->e_176 = esp->e_178;
		esp->e_178 = -1;
	}
	esp->e_82 = 0xff;
	esp->e_83 = 0;
	return (rval);
}

int
esp_handle_data(esp)
	register struct esp *esp;
{
	register struct espreg *regs = esp->e_reg;
	register struct dmaga *dma = esp->e_dma;
	register struct esp_cmd *sp = esp->e_slots[esp->e_178];
	register int write, count;
	register struct esp_seg *seg;

	if (esp->e_49 == 0)
		regs->r_cmd = 0;
	if ((sp->c_cflags & 0x1) == 0) {
		esp_printstate(esp, "unexpected data phase");
		sp->c_reason = 3;
		return (6);
	}
	write = (sp->c_cflags & 0x2) != 0;
	if (sp->c_cflags & 0x1000) {
		seg = sp->c_curseg;
		if (sp->c_curaddr >= seg->s_addr && sp->c_curaddr < seg->s_addr + seg->s_len) {
			seg->s_len = sp->c_curaddr - seg->s_addr;
			sp->c_cflags ^= 0x1000;
		} else
			panic("need new seg in esp");
	}
	if ((count = scsi_chkdma(sp, 0x10000)) == 0) {
		esp_printstate(esp, "data transfer overrun");
		sp->c_reason = 7;
		esp_sync_backoff(esp, sp);
		return (6);
	}
	esp->e_168 = count;
	if (sp->c_cflags & 0x4) {
		register u_int addr = sp->c_curaddr;

		if ((addr >> 12) < dvmasize)
			addr |= esp->e_172;
		esp->e_164 = addr;
		dma->g_addr = addr;
	} else {
		register u_int addr = sp->c_curaddr;

		if ((addr >> 12) < 0x600)
			addr |= 0xff000000;
		esp->e_164 = addr;
		dma->g_addr = addr;
	}
	if (esp->e_conf2 & 0x40) {
		regs->r_xcnt_lo = count;
		regs->r_xcnt_mid = count >> 8;
		regs->r_xcnt_hi = count >> 16;
	} else {
		regs->r_xcnt_lo = count;
		regs->r_xcnt_mid = count >> 8;
	}
	if ((dma->g_csr >> 28) == 4)
		dma->g_count = count;
	if ((esp->e_stat & 7) == 0) {
		if (write == 0) {
			esplog(esp, 3, "unwanted data out for Target %d", sp->c_addr.a_target);
			sp->c_reason = 2;
			return (6);
		}
	} else {
		if (write) {
			esplog(esp, 3, "unwanted data in for Target %d", sp->c_addr.a_target);
			sp->c_reason = 2;
			return (6);
		}
		dma->g_csr |= 0x100;
	}
	dma->g_csr |= 0x210;
	regs->r_cmd = 0x90;
	esp->e_66 = esp->e_65;
	esp->e_65 = 10;
	return (-1);
}

int
esp_handle_data_done(esp)
	register struct esp *esp;
{
	register struct esp_cmd *sp = esp->e_slots[esp->e_178];
	register u_char stat = esp->e_stat;
	register struct dmaga *dma = esp->e_dma;
	register struct espreg *regs = esp->e_reg;
	register u_int i;
	register int amt, fifo;
	register int flush = 0;
	register char spurious = 0;
	register u_char target = sp->c_addr.a_target;
	register char write = (sp->c_cflags & 0x2) != 0;

	if (dma->g_csr & 0x2) {
		esplog(esp, 3, "Unrecoverable DMA error on dma %s",
		    write ? "send" : "receive");
		sp->c_reason = 3;
		return (8);
	}
	if (write == 0) {
		if (stat & 0x20) {
			esplog(esp, 3, "SCSI bus DATA IN phase parity error");
			esp->e_msgout[0] = 5;
			esp->e_83 = 1;
			sp->c_42 |= 4;
		}
		for (i = 0; (dma->g_csr & 0xc) && i < 100; i++) {
			if (((dma->g_csr & 0xf0000000) >> 28) != 4)
				dma->g_csr |= 0x40;
			us_spin(200);
		}
		if (i >= 100 && (dma->g_csr & 0xc)) {
			esplog(esp, 3, "DMA gate array won't drain");
			sp->c_reason = 3;
			return (6);
		}
	}
	dma->g_csr = (dma->g_csr | 0x20) & ~0x2300;
	if (esp->e_intr != 0x10) {
		esp->e_66 = esp->e_65;
		esp->e_65 = 26;
		return (2);
	}
	fifo = regs->r_sync_per & 0x1f;
	if (stat & 0x10)
		amt = esp->e_168;
	else {
		if (esp->e_conf2 & 0x40)
			amt = regs->r_xcnt_lo | (regs->r_xcnt_mid << 8) | (regs->r_xcnt_hi << 16);
		else
			amt = regs->r_xcnt_lo | (regs->r_xcnt_mid << 8);
		amt = esp->e_168 - amt;
	}
	if (write)
		amt -= fifo;
	if (esp->e_94[target] == 0)
		flush = 1;
	else {
		sp->c_42 |= 2;
		esp->e_152++;
		if (esp->e_49 == 0) {
			esp->e_stat = stat = regs->r_busid;
			if ((stat & 7) == 1) {
				if ((regs->r_sync_per & 0x1f) == 0)
					spurious = 1;
			} else if ((stat & 7) == 0) {
				if ((regs->r_sync_per & 0x20) == 0)
					spurious = -1;
			}
			if (spurious) {
				static char *spurmsg = "Spurious %s phase from target %d\n";

				regs->r_cmd = 0x12;
				esplog(esp, 3, spurmsg,
				    (spurious < 0) ? "data out" : "data in", target);
				esp->e_120 &= ~(1 << target);
			}
			if (spurious == 0 && write)
				flush = 1;
		} else if (write)
			flush = 1;
	}
	if (flush)
		regs->r_cmd = 1;
	sp->c_curaddr += amt;
	sp->c_curseg->s_len += amt;
	sp->c_state |= 0x8;
	esp->e_66 = esp->e_65;
	esp->e_65 = 26;
	if (spurious == 0) {
		if ((stat & 7) == 0 || (stat & 7) == 1)
			esp->e_65 = 9;
		return (2);
	}
	return (-1);
}

int
esp_handle_c_cmplt(esp)
	register struct esp *esp;
{
	register struct esp_cmd *sp = esp->e_slots[esp->e_178];
	register u_char intr = esp->e_intr;
	register struct espreg *regs = esp->e_reg;
	register u_char status;
	register int msgout;
	register u_char perr;
	register u_char msgin;

	if (intr == 0x20) {
		esp->e_66 = esp->e_65;
		esp->e_65 = 26;
		return (2);
	}
	if ((perr = esp->e_stat & 0x20) != 0)
		sp->c_42 |= 4;
	msgout = 0;
	msgin = 0xff;
	if (intr == 0x10) {
		status = regs->r_fifo;
		if (perr) {
			status = 2;
			esplog(esp, 3, "SCSI bus STATUS phase parity error");
			msgout = 5;
		}
	} else {
		msgin = regs->r_fifo;
		status = msgin;
		esp->e_84[0] = status;
		msgin = regs->r_fifo;
		esp->e_84[0] = msgin;
		printf("");
		msgin = 0;
		esp->e_84[0] = 0;
		if (perr) {
			esplog(esp, 3, msginperr);
			msgout = 9;
		}
	}
	if (status != 0xff) {
		sp->c_state |= 0x10;
		*sp->c_scbcur++ = status;
	}
	if (msgout == 0) {
		if (msgin == 0 || msgin == 10 || msgin == 11) {
			esp->e_66 = esp->e_65;
			esp->e_65 = 8;
		} else {
			esp->e_92 = 1;
			esp->e_93 = 1;
			esp->e_66 = esp->e_65;
			esp->e_65 = 7;
			return (esp_handle_msg_in_done(esp));
		}
	} else {
		esp->e_msgout[0] = msgout;
		esp->e_83 = 1;
		esp->e_66 = esp->e_65;
		esp->e_65 = 26;
	}
	if (intr != 0x10) {
		regs->r_cmd = 0x12;
		return (-1);
	}
	return (2);
}

int
esp_handle_msg_in(esp)
	register struct esp *esp;
{
	register struct espreg *regs = esp->e_reg;

	regs->r_cmd = 1;
	if (esp->e_49 == 0)
		regs->r_cmd = 0;
	regs->r_cmd = 0x10;
	esp->e_92 = 1;
	esp->e_93 = 0;
	esp->e_66 = esp->e_65;
	esp->e_65 = 7;
	return (-1);
}

int
esp_handle_more_msgin(esp)
	register struct esp *esp;
{
	if (esp->e_intr & 0x10) {
		if ((esp->e_stat & 7) == 7) {
			esp->e_reg->r_cmd = 0x10;
			esp->e_66 = esp->e_65;
			esp->e_65 = 7;
			return (-1);
		}
		if (esp->e_92)
			esplog(esp, 4, "Premature end of extended message");
	}
	esp->e_66 = esp->e_65;
	esp->e_65 = 26;
	return (2);
}

int
esp_handle_msg_in_done(esp)
	register struct esp *esp;
{
	register struct esp_cmd *sp = esp->e_slots[esp->e_178];
	register struct espreg *regs;
	register int rval = 0;
	register u_char c;

	regs = esp->e_reg;
	if (esp->e_66 != 11) {
		if (esp->e_intr & 0x20) {
			esplog(esp, 3, "premature end of input message");
			esp->e_66 = esp->e_65;
			esp->e_65 = 26;
			return (2);
		}
		if (esp->e_92 && (esp->e_stat & 0x20)) {
			esplog(esp, 3, msginperr);
			sp->c_42 |= 4;
			rval = 9;
			regs->r_cmd = 1;
		} else if ((c = regs->r_sync_per & 0x1f) != 1) {
			rval = 5;
			regs->r_cmd = 1;
			esplog(esp, 3, "input message botch");
		} else if (esp->e_92 == 0) {
			c = regs->r_fifo;
			esp->e_66 = esp->e_65;
			esp->e_65 = 6;
		} else
			esp->e_84[esp->e_93++] = c = regs->r_fifo;
	} else
		c = esp->e_84[0];
	if (rval == 0 && esp->e_92) {
		if (esp->e_93 < esp->e_92) {
			esp->e_66 = esp->e_65;
			esp->e_65 = 6;
		} else if (esp->e_92 == 1)
			rval = esp_onebyte_msg(esp);
		else if (esp->e_92 == 2) {
			if (esp->e_84[0] == 1) {
				if (c + 2 > 8) {
					static char *extlong = "Extended message 0x%x is too long";

					esplog(esp, 3, extlong, 1);
					rval = 7;
				} else {
					esp->e_92 = c + 2;
					esp->e_66 = esp->e_65;
					esp->e_65 = 6;
				}
			} else
				rval = esp_twobyte_msg(esp);
		} else
			rval = esp_multibyte_msg(esp);
	}
	if (rval < 0)
		return (-rval);
	if (rval > 0) {
		if (rval != 1 && ((rval & 0xf0) == 0 || (rval & 0x98) == 0x80))
			esp->e_83 = 1;
		esp->e_msgout[0] = rval;
		regs->r_cmd = 26;
		esp->e_92 = 0;
		esp->e_66 = esp->e_65;
		esp->e_65 = 6;
	}
	regs->r_cmd = 0x12;
	return (-1);
}

int
esp_onebyte_msg(esp)
	register struct esp *esp;
{
	register struct esp_cmd *sp = esp->e_slots[esp->e_178];
	register u_char msg = esp->e_84[0];
	register int rval = 0;
	register int target = sp->c_addr.a_target;
	register char garbled;
	register int reason;
	register u_char lastmsg;

	if (msg & 0x80) {
		garbled = (msg & 0x58) != 0;
		esplog(esp, 3, "%s message 0x%x from Target %d",
		    garbled ? "Garbled" : "Identify", msg, target);
		if (garbled)
			return (5);
		esp->e_66 = esp->e_65;
		esp->e_65 = 26;
		return (rval);
	}
	if ((msg & 0xf0) == 0x20 || msg == 1) {
		esp->e_92 = 2;
		esp->e_66 = esp->e_65;
		esp->e_65 = 6;
		return (0);
	}
	esp->e_66 = esp->e_65;
	esp->e_65 = 26;
	switch (msg) {
	case 4:
		if (sp->c_flags & 0x2) {
			rval = 7;
			break;
		}
		/* FALLTHROUGH */
	case 0:
	case 10:
	case 11:
		esp->e_65 = 8;
		break;
	case 7:
		reason = 0;
		lastmsg = esp->e_82;
		rval = 6;
		switch (lastmsg) {
		case 1:
			esp->e_70 = 0;
			esp->e_94[target] = 0;
			rval = 0;
			esp->e_120 |= 1 << target;
			break;
		case 8:
			reason = 16;
			break;
		case 5:
			reason = 13;
			break;
		case 9:
			reason = 17;
			break;
		case 7:
			reason = 15;
			break;
		case 6:
			reason = 14;
			rval = -6;
			break;
		default:
			if ((lastmsg & 0x98) == 0x80 ||
			    (lastmsg == 0xff && esp->e_83 == 0))
				rval = 0;
			else {
				reason = 3;
				rval = -6;
			}
			break;
		}
		if (rval) {
			esplog(esp, 4, "Target %d rejects our message '%s'",
			    target, scsi_mname(lastmsg));
			if (sp->c_reason == 0)
				sp->c_reason = reason;
		}
		break;
	case 3:
		sp->c_cdbp = sp->c_cdb;
		sp->c_scbcur = sp->c_scbp;
		if (sp->c_curaddr != sp->c_savaddr) {
			sp->c_curaddr = sp->c_savaddr;
			sp->c_cflags |= 0x1000;
		}
		break;
	case 2:
		sp->c_savaddr = sp->c_curaddr;
		break;
	case 8:
		break;
	default:
		rval = 7;
		esplog(esp, 5, "Rejecting message '%s' from Target %d",
		    scsi_mname(msg), target);
		break;
	}
	return (rval);
}



int
esp_twobyte_msg(esp)
	register struct esp *esp;
{
	esplog(esp, 4, "Two byte message '%s' 0x%x rejected",
	    scsi_mname(esp->e_84[0]), esp->e_84[1]);
	return (7);
}

#define ESPMINF(esp)	(((esp)->e_49 == 3 || (esp)->e_49 == 4) ? 4 : ((esp)->e_conf1 & 0x80) ? 6 : 5)

int
esp_multibyte_msg(esp)
	register struct esp *esp;
{
	register struct esp_cmd *sp = esp->e_slots[esp->e_178];
	register struct espreg *regs = esp->e_reg;
	register u_char code = esp->e_84[2];
	register int rval = 0;
	register int target = sp->c_addr.a_target;

	if (code == 1) {
		register u_int period = esp->e_84[3];
		register u_int offset = esp->e_84[4];
		register int minp, maxp;
		register u_int xx;

		minp = (esp->e_period * ESPMINF(esp) / 1000 + 3) >> 2;
		maxp = (esp->e_period * 35 / 1000 + 3) >> 2;
		if (++esp->e_70 & 1) {
			rval = 1;
			if (((esp->e_122 >> target) & 1) == 0 && (scsi_options & 0x20))
				goto check;
			if (esp->e_49 == 3 || esp->e_49 == 4) {
				if (period < 100)
					period = 100;
			} else if (period < 180)
				period = 180;
			goto sdtr0;
		}
check:
		xx = 0;
		if (offset > 15)
			offset = 15;
		if (offset != 0 && period > maxp) {
			rval = 1;
			goto sdtr0;
		}
		if (offset != 0 && period < minp) {
			period = minp;
			xx = ESPMINF(esp);
		} else if (offset != 0) {
			register u_int clk = esp->e_period / 1000;

			if (esp->e_110[target])
				period = period * 120 / 100;
			xx = (period * 4 + clk - 1) / clk;
			if (xx > 35) {
				rval = 1;
sdtr0:
				esp_make_sdtr(esp, period, 0);
				goto out;
			}
		}
		if (offset != 0) {
			esp->e_102[target] = xx;
			regs->r_sync_off = xx & 0x1f;
			regs->r_sync_per = esp->e_94[target] = esp->e_119 | offset;
			if (esp->e_49 == 3 || esp->e_49 == 4) {
				if (period <= 49)
					esp->e_conf3[target] |= (esp->e_49 == 3) ? 0x10 : 0x2;
				regs->r_conf3 = esp->e_conf3[target];
			}
			{
				static char *sync1 = "Target %d now Synchronous at %d.%d MB/s max transmit rate\n";
				static char *sync2 = "Target %d now Synchronous at %d.0%d MB/s max transmit rate\n";
				static char *sync3 = "Target %d now Synchronous at %d.00%d MB/s max transmit rate\n";
				register u_int rate, frac;
				register char *fmt;

				rate = (1000000000 / (xx * esp->e_period / 1000) + 999) / 1000;
				frac = rate % 1000;
				if (frac >= 100)
					fmt = sync1;
				else if (frac >= 10)
					fmt = sync2;
				else
					fmt = sync3;
			}
		} else if (esp->e_94[target]) {
			esp->e_102[target] = 0;
			regs->r_sync_off = 0;
			esp->e_94[target] = 0;
			regs->r_sync_per = 0;
		}
		if (rval)
			esp_make_sdtr(esp, period, offset);
		esp->e_120 |= 1 << target;
		goto out;
	} else if (code == 0) {
		if ((sp->c_cflags & 0x1) == 0)
			rval = 7;
		else {
			register u_int arg = (esp->e_84[3] << 24) | (esp->e_84[4] << 16) |
			    (esp->e_84[5] << 8) | esp->e_84[6];

			sp->c_curaddr += arg;
			if (sp->c_curaddr < sp->c_60 ||
			    sp->c_curaddr >= sp->c_60 + sp->c_dmacount) {
				sp->c_curaddr -= arg;
				rval = 7;
			} else if (sp->c_curseg->s_len &&
			    (sp->c_curaddr < sp->c_curseg->s_addr ||
			    sp->c_curaddr >= sp->c_curseg->s_addr + sp->c_curseg->s_len))
				sp->c_cflags |= 0x1000;
		}
	} else {
		esplog(esp, 5, "Rejecting message %s 0x%x from Target %d",
		    scsi_mname(1), code, target);
		rval = 7;
	}
out:
	esp->e_66 = esp->e_65;
	esp->e_65 = 26;
	return (rval);
}

int
esp_finish_select(esp)
	register struct esp *esp;
{
	register struct esp_cmd *sp = esp->e_slots[esp->e_178];
	register struct espreg *regs = esp->e_reg;
	register struct dmaga *dma = esp->e_dma;
	register u_char intr = esp->e_intr;
	register u_char step = esp->e_step;
	register u_char state = esp->e_65;
	register int target = sp->c_addr.a_target;
	register u_int csr = dma->g_csr;
	register int cnt, fifo;
	register u_int x;

	if (csr & 0x2) {
		esplog(esp, 3, "Unrecoverable DMA error during selection");
		sp->c_reason = 3;
		return (8);
	}
	cnt = dma->g_addr - esp->e_164;
	fifo = regs->r_sync_per & 0x1f;
	if (DMA_DEVID(csr) == 8 && (x = (csr >> 11) & 3) != 0)
		cnt -= 4 - x;
	cnt -= fifo;
	dma->g_csr = (dma->g_csr | 0x20) & ~0x2300;
	if (cnt < 0 || cnt > 16)
		cnt = 0;
	if (intr == 0x20) {
		esp_chip_disconnect(esp);
		if (step != 0 && ((esp->e_123 >> target) & 1) &&
		    (state == 0x60 || state == 0x40)) {
			if (state == 0x60 && esp->e_msgout[0] == 1)
				esp->e_120 |= 1 << target;
			if ((sp->c_cflags & 0x100) == 0) {
				esp->e_66 = esp->e_65;
				esp->e_65 = 0;
				return (5);
			}
		}
		sp->c_reason = 1;
		sp->c_state |= 1;
		return (3);
	}
	if (intr == 0x0c) {
		if ((scsi_options & 0x40) && (sp->c_flags & 0x8))
			regs->r_conf1 = esp->e_conf1;
		esp->e_66 = esp->e_65;
		esp->e_65 = 0;
		esp->e_176 = esp->e_178;
		esp->e_178 = -1;
		esp->e_140++;
		return (1);
	}
	if (intr != 0x18) {
		esplog(esp, 3, "undetermined selection failure");
		esp_stat_int_print(esp);
		return (8);
	}
	esp->e_123 |= 1 << target;
	switch (step) {
	case 0:
	case 1:
	case 2:
		cnt = 0;
		break;
	case 3:
	case 4:
	step34:
		if (state == 0x20)
			cnt--;
		break;
	case 5:
	case 6:
	case 7:
		if (esp->e_49 == 4 || esp->e_49 == 1) {
			esp_step567++;
			goto step34;
		}
		/* FALLTHROUGH */
	default:
		esplog(esp, 3, "bad sequence step (0x%x) in selection", step);
		return (8);
	}
	regs->r_cmd = 0;
	if (fifo && ((esp->e_stat & 7) != 1 || esp->e_94[target] == 0))
		regs->r_cmd = 1;
	sp->c_state |= 3;
	if (cnt > 0) {
		sp->c_state |= 4;
		sp->c_cdbp += cnt;
	}
	if (sp->c_curaddr != sp->c_savaddr) {
		sp->c_curaddr = sp->c_savaddr;
		sp->c_cflags |= 0x1000;
	}
	esp->e_66 = esp->e_65;
	esp->e_65 = 26;
	return (2);
}

int
esp_reconnect(esp)
	register struct esp *esp;
{
	register struct espreg *regs = esp->e_reg;
	register struct esp_cmd *sp, *osp;
	register int target, lun;
	register short slot;
	register int id = 1 << (esp->e_conf1 & 7);
	register u_char c, i;
	struct esp_addr ap;
	struct esp_cmd proxy;
	static char *rparerr = "unrecoverable SCSI bus parity error (IDENTIFY msg)";

	esp->e_66 = esp->e_65;
	esp->e_65 = 27;
	if ((regs->r_sync_per & 0x1f) != 2)
		goto bad;
	c = regs->r_fifo;
	if ((c & id) == 0)
		goto bad;
	c ^= id;
	target = 0;
	if (c == 0)
		goto bad;
	for (; target <= 7; target++) {
		if ((c >> target) & 1) {
			c ^= 1 << target;
			break;
		}
	}
	if (c != 0)
		goto bad;
	if ((esp->e_stat & 7) != 7)
		goto bad;
	c = esp->e_84[0] = regs->r_fifo;
	if (esp->e_stat & 0x20)
		c = 0x80;
	if ((c & 0xd8) != 0x80)
		goto bad;
	lun = c & 7;
	while (regs->r_sync_per & 0x1f)
		;
	regs->r_cmd = 0;
	regs->r_sync_off = esp->e_102[target] & 0x1f;
	regs->r_sync_per = esp->e_94[target] | esp->e_119;
	if (esp->e_49 == 3 || esp->e_49 == 4)
		regs->r_conf3 = esp->e_conf3[target];
	slot = (target << 3) | lun;
	sp = esp->e_slots[slot];
	if (esp->e_stat & 0x20) {
		c = 0;
		for (lun = 0; lun <= 7; lun++) {
			register struct esp_cmd *tsp = esp->e_slots[slot + lun];

			if (tsp) {
				c++;
				if (sp == 0)
					sp = tsp;
			}
		}
		if (c == 1) {
			lun = sp->c_addr.a_lun;
			slot += lun;
		} else if (c > 1) {
			esplog(esp, 3, rparerr);
			goto bad;
		}
	}
	if (sp == 0 || (sp->c_cflags & 0x110) == 0) {
		if (sp)
			osp = sp;
		else
			osp = 0;
		sp = &proxy;
		ap.a_esp = (struct esp *)scsi_cookie(esp);
		ap.a_target = target;
		ap.a_lun = lun;
		ap.a_7 = 0;
		esp_makeproxy_cmd(sp, &ap, 6);
		esp_init_cmd(sp);
		esp->e_128++;
		esp->e_ncmds++;
		esplog(esp, 4, "No command for reconnect of Target %d Lun %d",
		    target, lun);
		esp->e_msgout[0] = 6;
		esp->e_83 = 1;
		regs->r_cmd = 0x12;
		esp->e_178 = slot;
		esp->e_slots[slot] = sp;
		esp->e_66 = esp->e_65;
		esp->e_65 = 26;
		while (esp->e_128) {
			if (esp_dopoll(esp, 180000000)) {
				if (esp->e_slots[slot] == &proxy)
					esp->e_slots[slot] = 0;
				return (8);
			}
		}
		esplog(esp, 6, "Proxy abort %s for Target %d Lun %d",
		    (sp->c_reason == 0) ? "succeeded" : "failed", target, lun);
		if (osp)
			esp->e_slots[slot] = osp;
		else if (esp->e_slots[slot] == &proxy)
			esp->e_slots[slot] = 0;
		if (sp->c_reason == 0 && sp->c_107 == 1)
			return (5);
		return (8);
	}
	if (sp->c_cflags & 0x100) {
		esp->e_ndisc++;
		regs->r_cmd = 0x1a;
		esp->e_83 = sp->c_msglen;
		for (i = 0; i < esp->e_83; i++)
			esp->e_msgout[i] = sp->c_msg[i];
		sp->c_107 = 0;
	} else if (scsi_options & 0x40) {
		if (sp->c_flags & 0x8)
			regs->r_conf1 = esp->e_conf1 & ~0x10;
		else if (esp->e_stat & 0x20) {
			esp->e_msgout[0] = 9;
			esp->e_83 = 1;
		}
	}
	regs->r_cmd = 0x12;
	esp->e_178 = slot;
	if (esp->e_ndisc)
		esp->e_ndisc--;
	esp->e_66 = esp->e_65;
	esp->e_65 = 26;
	sp->c_cflags &= ~0x10;
	sp->c_cdbp = sp->c_cdb;
	sp->c_scbcur = sp->c_scbp;
	sp->c_curaddr = sp->c_savaddr;
	esp->e_70 = 0;
	return (-1);
bad:
	esp_printstate(esp, "failed reselection");
	return (8);
}

int
esp_istart(esp)
	register struct esp *esp;
{
	if (esp->e_65 == 0 && esp->e_128 == 0 && esp->e_ncmds > esp->e_ndisc)
		esp_ustart(esp, esp->e_176);
	return (-1);
}

int
esp_runpoll(esp, slot)
	register struct esp *esp;
	register short slot;
{
	register struct esp_cmd *sp = esp->e_slots[slot];
	register int timeout = sp->c_24 * 1000000;

	esp->e_128++;
	while (esp->e_128) {
		if (esp->e_65 != 0 && esp_dopoll(esp, 180000000)) {
			printf("runpoll: timeout on draining\n");
			esp_abort_curcmd(esp);
			return;
		}
		if (esp->e_128 == 0)
			break;
		if (esp_ustart(esp, slot) == 1) {
			while (esp->e_128) {
				if (esp_dopoll(esp, timeout)) {
					printf("runpoll: timeout on polling\n");
					esp_abort_curcmd(esp);
					return;
				}
				if (sp->c_state == 0)
					break;
			}
		}
	}
	if (esp->e_65 == 0)
		esp_ustart(esp, (slot + 1) & 0x3f);
}

int
esp_reset_bus(esp)
	register struct esp *esp;
{
	esp->e_66 = esp->e_65;
	esp->e_65 = 28;
	esp_internal_reset(esp, 7);
	return (-1);
}

int
esp_reset_recovery(esp)
	register struct esp *esp;
{
	register struct esp_cmd *sp;
	register short slot, start;
	register u_char npoll;
	register u_char reason;
	struct esp_cmd *slots[64];

	if ((slot = esp->e_178) == -1)
		slot = 0;
	npoll = esp->e_128;
	bcopy((char *)esp->e_slots, (char *)slots, sizeof (slots));
	reason = 4;
	if (esp->e_65 != 28 && esp->e_65 != 29) {
		esp_internal_reset(esp, 3);
		esplog(esp, 5, "unexpected SCSI bus reset");
	}
	esp_internal_reset(esp, 16);
	start = slot;
	esp->e_66 = esp->e_65;
	esp->e_65 = 31;
	do {
		if ((sp = slots[slot]) != 0) {
			if (sp->c_reason == 0)
				sp->c_reason = reason;
			sp->c_resid = sp->c_dmacount;
			if (sp->c_comp)
				(*sp->c_comp)(sp);
		}
		slot = (slot + 1) & 0x3f;
	} while (slot != start);
	esp->e_66 = esp->e_65;
	esp->e_65 = 0;
	if (esp->e_ncmds && npoll == 0)
		return (5);
	return (-1);
}

int
esp_handle_selection(esp)
	register struct esp *esp;
{
	esplog(esp, 5, "Unexpected Selection Attempt");
	return (8);
}

int
esp_init_cmd(sp)
	register struct esp_cmd *sp;
{
	sp->c_reason = 0;
	sp->c_resid = 0;
	sp->c_42 = 0;
	sp->c_state = 0;
	sp->c_cdbp = sp->c_cdb;
	sp->c_scbcur = sp->c_scbp;
	*sp->c_scbcur = 0;
	sp->c_cflags &= ~0x1030;
	sp->c_88 = sp->c_24;
	if (sp->c_88)
		sp->c_cflags |= 0x20;
	if (sp->c_cflags & 0x1) {
		sp->c_curseg = &sp->c_seg;
		sp->c_seg.s_len = 0;
		sp->c_seg.s_next = 0;
		sp->c_curaddr = sp->c_savaddr = sp->c_60;
		sp->c_seg.s_addr = sp->c_60;
	}
}

int
esp_makeproxy_cmd(sp, ap, cmd)
	register struct esp_cmd *sp;
	register struct esp_addr *ap;
	register int cmd;
{
	blkclr((char *)sp, sizeof (struct esp_cmd));
	sp->c_addr = *ap;
	sp->c_comp = scsi_pollintr;
	sp->c_flags = 9;
	sp->c_scbp = sp->c_scbbuf;
	sp->c_cdb = sp->c_cdbbuf;
	sp->c_dkn = -1;
	sp->c_cflags = 0x100;
	sp->c_106 = 1;
	sp->c_107 = 0;
	sp->c_msglen = 1;
	sp->c_msg[0] = cmd;
}

int
esp_chip_disconnect(esp)
	register struct esp *esp;
{
	register struct espreg *regs = esp->e_reg;
	register struct esp_cmd *sp;

	regs->r_cmd = 0x44;
	if (esp->e_178 != -1 && (sp = esp->e_slots[esp->e_178]) != 0 &&
	    (scsi_options & 0x40) && (sp->c_flags & 0x8))
		regs->r_conf1 = esp->e_conf1;
	esp->e_70 = 0;
}

int
esp_make_sdtr(esp, period, offset)
	register struct esp *esp;
	register int period, offset;
{
	esp->e_msgout[0] = 1;
	esp->e_msgout[1] = 3;
	esp->e_msgout[2] = 1;
	esp->e_msgout[3] = period;
	esp->e_msgout[4] = offset;
	esp->e_83 = 5;
}

int
esp_watch(arg)
	char *arg;
{
	register struct esp *esp;
	register int s;

	for (esp = esp_softc; esp; esp = esp->e_next) {
		if (esp == 0)
			break;
		if (esp->e_tran.t_start == 0)
			continue;
		s = splr(esp->e_tran.t_spl);
		if (esp->e_ncmds)
			esp_watchsubr(esp);
		(void) spln(s);
	}
	timeout(esp_watch, (char *)0, hz);
}

int
esp_watchsubr(esp)
	register struct esp *esp;
{
	register short slot;
	register struct esp_cmd *sp;

	for (slot = 0; slot < 64; slot++) {
		if ((sp = esp->e_slots[slot]) == 0)
			continue;
		if (sp->c_state == 0 && esp->e_178 != -1 &&
		    sp != esp->e_slots[esp->e_178])
			continue;
		if ((sp->c_cflags & 0x20) == 0)
			continue;
		if (sp->c_88) {
			sp->c_88--;
			continue;
		}
		if (esp->e_dma->g_csr & 3) {
			sp->c_88 = 1;
			espsvc(esp);
		} else if (sp->c_cflags & 0x10)
			esp_disccmd_timeout(esp, slot);
		else
			esp_curcmd_timeout(esp, sp);
		return;
	}
}

int
esp_curcmd_timeout(esp, sp)
	register struct esp *esp;
	register struct esp_cmd *sp;
{
	esplog(esp, 3, "Current command timeout for Target %d Lun %d",
	    sp->c_addr.a_target, sp->c_addr.a_lun);
	esp_sync_backoff(esp, sp);
	if (esp_abort_allcmds(esp) == 5)
		esp_ustart(esp, 0);
}

int
esp_sync_backoff(esp, sp)
	register struct esp *esp;
	register struct esp_cmd *sp;
{
	register u_char tgt = sp->c_addr.a_target;

	if (esp->e_94[tgt]) {
		if (esp->e_110[tgt]) {
			esp->e_102[tgt] = 0;
			esp->e_94[tgt] = 0;
			esp->e_122 |= 1 << tgt;
			esplog(esp, 3, "Target %d.%d reverting to async. mode",
			    tgt, sp->c_addr.a_lun);
		} else {
			esp->e_110[tgt]++;
			esplog(esp, 3, "Target %d.%d reducing sync. transfer rate",
			    tgt, sp->c_addr.a_lun);
		}
		esp->e_120 &= ~(1 << tgt);
	}
	if (esp->e_49 != 3 && esp->e_49 != 4 && (esp->e_conf1 & 0x80) == 0) {
		esp->e_conf1 |= 0x80;
		esp->e_reg->r_conf1 |= 0x80;
		esplog(esp, 3, "Reverting to slow SCSI cable mode");
	}
}

int
esp_disccmd_timeout(esp, slot)
	register struct esp *esp;
	register short slot;
{
	register struct esp_cmd *sp = esp->e_slots[slot];

	esplog(esp, 3, "Disconnected command timeout for Target %d Lun %d",
	    sp->c_addr.a_target, sp->c_addr.a_lun);
	sp->c_reason = 6;
	esp->e_slots[slot] = 0;
	esp->e_ndisc--;
	esp->e_ncmds--;
	(*sp->c_comp)(sp);
}

int
esp_abort_curcmd(esp)
	register struct esp *esp;
{
	if (esp->e_65 != 0)
		return (esp_abort_allcmds(esp));
	return (-1);
}

int
esp_abort_allcmds(esp)
	register struct esp *esp;
{
	esp->e_66 = esp->e_65;
	esp->e_65 = 29;
	esp_internal_reset(esp, 7);
	return (-1);
}

int
esp_internal_reset(esp, action)
	register struct esp *esp;
	register int action;
{
	if (action & 0x20)
		esp_printstate(esp, "Reset");
	if (action & 0xf)
		esp_hw_reset(esp, action);
	if (action & 0x10) {
		esp->e_176 = esp->e_178;
		esp->e_178 = -1;
		blkclr((char *)esp->e_slots, sizeof (esp->e_slots));
		blkclr((char *)esp->e_94, 8);
		blkclr((char *)esp->e_102, 8);
		esp->e_120 = 0;
		esp->e_ndisc = 0;
		esp->e_128 = 0;
		esp->e_ncmds = 0;
		esp->e_83 = 0;
		esp->e_msgout[0] = 0xff;
		esp->e_82 = 0xff;
		esp->e_84[0] = 0xff;
		esp->e_66 = esp->e_65;
		esp->e_65 = 0;
	}
}

int
esp_hw_reset(esp, action)
	register struct esp *esp;
	register int action;
{
	register struct espreg *regs = esp->e_reg;
	register struct dmaga *dma = esp->e_dma;
	register u_char i;

	if (action & 2) {
		if (action & 0x20)
			eprintf(esp, "resetting DMA engine\n");
		dma->g_csr &= ~0x80;
		switch (DMA_DEVID(dma->g_csr)) {
		case 4:
			if ((esp->e_burst & 0x20) == 0)
				dma->g_csr |= 0x800;
			dma->g_csr |= 0x40000;
			break;
		case 10:
			if (esp->e_49 == 4 || esp->e_49 == 5)
				dma->g_csr = (dma->g_csr & ~0x400000) | 0x200000;
			if (esp->e_burst & 0x20)
				dma->g_csr = (dma->g_csr & ~0xc0000) | 0x40000;
			break;
		case 9:
			if (esp->e_49)
				dma->g_csr |= 0x400000;
			break;
		}
		dma->g_csr |= 0x10;
	}
	if (action & 1) {
		if (action & 0x20)
			eprintf(esp, "resetting ESP chip\n");
		regs->r_cmd = 0x80;
		regs->r_36 = esp->e_ccf & 7;
		regs->r_20 = esp->e_64;
		regs->r_sync_off = 0;
		regs->r_sync_per = 0;
		regs->r_conf1 = esp->e_conf1;
		if (esp->e_49 == 5)
			if ((regs->r_xcnt_hi >> 3) == 2)
				esp->e_49 = 3;
			else
				esp->e_49 = 4;
		switch (esp->e_49) {
		case 2:
			regs->r_conf2 = esp->e_conf2;
			regs->r_conf3 = esp->e_conf3[0];
			break;
		case 3:
			for (i = 0; i < 8; i++)
				esp->e_conf3[i] |= 8;
			regs->r_conf2 = esp->e_conf2;
			if (esp->e_60)
				esp->e_119 = 0;
			else
				esp->e_119 = 0x60;
			break;
		case 4:
			for (i = 0; i < 8; i++)
				esp->e_conf3[i] |= 1;
			regs->r_conf2 = esp->e_conf2;
			esp->e_119 = 0x20;
			break;
		case 1:
			regs->r_conf2 = esp->e_conf2;
			break;
		case 5:
			break;
		}
	}
	if (action & 0xc) {
		if (action & 0x20)
			eprintf(esp, "resetting SCSI bus (%s)\n",
			    (action & 8) ? "ignored" : "not ignored");
		if (action & 8) {
			regs->r_conf1 = esp->e_conf1 | 0x40;
			regs->r_cmd = 3;
			regs->r_conf1 = esp->e_conf1;
		} else
			regs->r_cmd = 3;
		us_spin(scsi_reset_delay);
	}
}

void
esplog(esp, level, fmt, a, b, c, d, e, f, g, h, i)
	struct esp *esp;
	int level;
	char *fmt;
	int a, b, c, d, e, f, g, h, i;
{
	char buf[64];
	register int len;

	(void) sprintf(buf, "esp%d: ", esp->e_48);
	(void) sprintf(&buf[strlen(buf)], fmt, a, b, c, d, e, f, g, h, i);
	len = strlen(buf);
	buf[len++] = '\n';
	buf[len] = 0;
	log(level, buf);
}

void
eprintf(esp, fmt, a, b, c, d, e, f, g, h, i)
	struct esp *esp;
	char *fmt;
	int a, b, c, d, e, f, g, h, i;
{
	printf("esp%d:\t", esp->e_48);
	printf(fmt, a, b, c, d, e, f, g, h, i);
}

int
esp_stat_int_print(esp)
	register struct esp *esp;
{
	printf("\tStat=0x%b, Intr=0x%b\n", esp->e_stat, esp_stat_bits,
	    esp->e_intr, esp_int_bits);
}

void
esp_printstate(esp, msg)
	register struct esp *esp;
	char *msg;
{
	register struct espreg *regs = esp->e_reg;
	register struct dmaga *dma = esp->e_dma;
	register u_char fifo;

	eprintf(esp, "%s\n", msg);
	printf("\tState=%s Last State=%s\n", esp_state_name(esp->e_65),
	    esp_state_name(esp->e_66));
	if (dma->g_csr & 0x200) {
		dma->g_csr &= ~0x200;
		fifo = regs->r_sync_per;
		dma->g_csr |= 0x200;
	} else
		fifo = regs->r_sync_per;
	printf("\tLatched stat=0x%b intr=0x%b fifo 0x%x\n", esp->e_stat,
	    esp_stat_bits, esp->e_intr, esp_int_bits, fifo);
	printf("\tlast msg out: %s; last msg in: %s\n",
	    scsi_mname(esp->e_82), scsi_mname(esp->e_84[0]));
	printf("\tDMA csr=0x%b\n\taddr=%x last=%x last_count=%x\n",
	    esp->e_dma->g_csr, dmaga_bits, esp->e_dma->g_addr,
	    esp->e_164, esp->e_168);
	if (esp->e_178 != -1 && esp->e_slots[esp->e_178])
		esp_dump_cmd(esp->e_slots[esp->e_178]);
}

int
esp_dump_cmd(sp)
	register struct esp_cmd *sp;
{
	register u_char *cp = sp->c_cdb;
	register int i;

	printf("\tCmd dump for Target %d Lun %d:\n", sp->c_addr.a_target,
	    sp->c_addr.a_lun);
	printf("\tcdb=[");
	for (i = 0; i < sp->c_cdblen; i++)
		printf(" 0x%x", *cp++);
	if (sp->c_state & 0x10)
		printf(" ]; Status=0x%x\n", *(char *)sp->c_scbp);
	else
		printf(" ]\n");
	printf("\tpkt_state 0x%b pkt_flags 0x%x pkt_statistics 0x%x\n",
	    sp->c_state, state_bits, sp->c_flags, sp->c_42);
	printf("\tcmd_flags=0x%x cmd_timeout %d\n", sp->c_cflags, sp->c_88);
	esp_dump_datasegs(sp);
}

int
esp_dump_datasegs(sp)
	register struct esp_cmd *sp;
{
	register struct esp_seg *seg;

	printf("\tMapped Dma Space:\n");
	for (seg = (struct esp_seg *)&sp->c_60; seg; seg = seg->s_next)
		printf("\t\tBase = 0x%x Count = 0x%x\n", seg->s_addr, seg->s_len);
	printf("\tTransfer History:\n");
	for (seg = &sp->c_seg; seg; seg = seg->s_next)
		printf("\t\tBase = 0x%x Count = 0x%x\n", seg->s_addr, seg->s_len);
}

char *
esp_state_name(state)
	u_char state;
{
	if (state == 0)
		return ("FREE");
	else if ((state & 0xe0) && (state & 0xf) == 0) {
		if (state == 0x20)
			return ("SELECT");
		else if (state == 0x40)
			return ("SEL&STOP");
		else if (state == 0x60)
			return ("SELECT_SNDMSG");
		else
			return ("SEL_NO_ATN");
	} else {
		static struct esp_state_ent {	/* provisional */
			char	*s_name;
			char	s_state;
		} esp_states[] = {
			"CMD_START", 1, "CMD_DONE", 2, "MSG_OUT", 3,
			"MSG_OUT_DONE", 4, "MSG_IN", 5, "MSG_IN_MORE", 6,
			"MSG_IN_DONE", 7, "CLEARING", 8, "DATA", 9,
			"DATA_DONE", 10, "CMD_CMPLT", 11, "UNKNOWN", 26,
			"RESEL", 27, "RESET", 28, "ABORTING", 29,
			"SPANNING", 30, "FROZEN", 31, "PREEMPTED", 33,
			"PROXY", 34, "SYNCHOUT", 35, "CMD_LOST", 36,
			"DATAOUT", 37, "DATAIN", 38, "STATUS", 39,
			"DISCONNECT", 40, "NOP", 41, "REJECT", 42,
			"RESTOREDP", 43, "SAVEDP", 44, "BAD_RESEL", 45,
			0, 0
		};
		register int i;

		for (i = 0; esp_states[i].s_name; i++)
			if (esp_states[i].s_state == state)
				return (esp_states[i].s_name);
		return ("<BAD>");
	}
}
